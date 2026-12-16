#include "CedarPhysics.h"
#include <algorithm>
#include <cmath>
#if !defined(CEDAR_STANDALONE)
#include "EngineSystem.h"
#include "TransmissionSystem.h"
#endif

namespace Cedar
{
    namespace
    {
        using V=FVector2D;
        constexpr double Gravity=9.80665;
        constexpr double OmegaToRPM=9.54929658551372;
        constexpr double WheelInertia=1.14; // kg m^2
        constexpr double Base=2.*Axle;
        constexpr double FrontShare=(Axle+COMForward)/Base;
        constexpr double RearShare=1.-FrontShare;
        constexpr double PeakTorque=167.;
        constexpr double GearRatios[]={3.31,1.92,1.27,.96,.76};
        constexpr double FinalDrive=4.06;
        constexpr double ReverseRatio=3.1;
        constexpr double Efficiency=.898;
        constexpr double Redline=6500.;
        // Normalized every 650 RPM for a naturally aspirated four-cylinder.
        constexpr double TorqueCurve[]={.46,.64,.745,.84,.908,.972,1.,.982,.929,.847,.718};

        double Dot(V A,V B){return A.X*B.X+A.Y*B.Y;}
        V RightOf(V A){return V(-A.Y,A.X);}
        V Facing(double A){return V(std::cos(A),std::sin(A));}
        V Flat(const FVector& A){return V(A.X,A.Y);}
        double Magnitude(V A){return std::sqrt(Dot(A,A));}
        double Sat(double A){return std::clamp(A,0.,1.);}
        double Lerp(double A,double B,double T){return A+(B-A)*T;}
        double Filter(double A,double B,double Hz,double H){return Lerp(A,B,1.-std::exp(-Hz*H));}
        double Remove(double Value,double Amount)
        {
            return std::copysign(std::max(0.,std::abs(Value)-Amount),Value);
        }
        void Relax(double& X,double& Speed,double Target,double Omega,double Damping,double H)
        {
            Speed+=H*(Omega*Omega*(Target-X)-2.*Damping*Omega*Speed);
            X+=H*Speed;
        }

#if !defined(CEDAR_STANDALONE)
        struct FPowerSpec
        {
            Chaos::FSimpleEngineConfig Engine;
            Chaos::FSimpleTransmissionConfig Box;
            FPowerSpec()
            {
                Engine.MaxRPM=6500;
                Engine.EngineIdleRPM=825;
                Engine.MaxTorque=float(PeakTorque);
                for(double Sample:TorqueCurve)Engine.TorqueCurve.AddNormalized(float(Sample));
                for(double Ratio:GearRatios)Box.ForwardRatios.Add(float(Ratio));
                Box.ReverseRatios.Add(float(ReverseRatio));
                Box.FinalDriveRatio=float(FinalDrive);
                Box.TransmissionEfficiency=float(Efficiency);
                Box.TransmissionType=Chaos::ETransmissionType::Manual;
                Box.AutoReverse=false;
            }
        };
        const FPowerSpec& PowerSpec()
        {
            static const FPowerSpec Config;
            return Config;
        }
#endif

        // Keep the actual physics modules at the SI boundary. The same engine
        // speed state is restored for each microstep, including checkpoint starts.
        double Powertrain(int32 Gear,double TargetRPM,double Throttle,double H,double& RPM)
        {
#if defined(CEDAR_STANDALONE)
            // The compiler-only harness interpolates the calibration table. In-game
            // acceptance always exercises the Chaos engine and gearbox below.
            RPM=std::max(825.,Lerp(RPM,TargetRPM,H*4.));
            const double X=std::clamp(RPM*10./Redline,0.,9.99999);
            const int32 K=int32(X);
            const double Ratio=Gear<0?-ReverseRatio:GearRatios[Gear-1];
            return Throttle*PeakTorque*Lerp(TorqueCurve[K],TorqueCurve[K+1],X-K)*Ratio*FinalDrive*Efficiency;
#else
            const FPowerSpec& Spec=PowerSpec();
            Chaos::FSimpleEngineSim Motor(&Spec.Engine);
            Motor.SetEngineOmega(float(RPM/OmegaToRPM));
            Motor.SetEngineRPM(false,float(TargetRPM));
            Motor.SetThrottle(float(Throttle));
            Motor.Simulate(float(H));
            RPM=Motor.GetEngineRPM();
            Chaos::FSimpleTransmissionSim Transmission(&Spec.Box);
            Transmission.SetGear(Gear,true);
            return Transmission.GetTransmissionTorque(Motor.GetEngineTorque());
#endif
        }

        struct FTire
        {
            double Fx=0.,Fy=0.,Omega=0.,Slip=0.;
        };

        // Implicit integration of wheel spin and tire deflection. Brake torque
        // stops at zero angular speed, so a held brake cannot drive backwards.
        // Both tangential components share the same load-sensitive grip budget.
        FTire Tire(double H,double U,double Alpha,double Omega,double DriveTorque,
            double StopTorque,double OldSlip,double Load,double Grip,double Cornering)
        {
            const double RadiusStep=H*Radius/WheelInertia;
            const double Unbraked=Omega+H*DriveTorque/WheelInertia;
            const double Stop=H*StopTorque/WheelInertia;
            const double Available=std::max(.1,Load*Grip);
            const double Stiff=Load*18.8;
            const double Side=Load*Cornering*Alpha;
            const double Other=Available*Available+Side*Side;
            const double VRef=std::sqrt(U*U+2.25);
            const double Rate=H/(H+.092*std::abs(U)/(U*U+5.));
            auto Sample=[&](double Trial)
            {
                FTire T;
                T.Omega=Remove(Unbraked-RadiusStep*Trial,Stop);
                const double Kappa=std::clamp((Radius*T.Omega-U)/VRef,-1.8,1.8);
                T.Slip=Lerp(OldSlip,Kappa,Rate);
                const double Demand=Stiff*T.Slip;
                const double Scale=Available/std::sqrt(Other+Demand*Demand);
                T.Fx=Demand*Scale;
                T.Fy=Side*Scale;
                return T;
            };
            // Fx(omega(Fx))-Fx is monotone. Bracket then interpolate the final
            // crossing to keep both torque and energy continuous down to rest.
            double Low=-Available,High=Available;
            double AtLow=Sample(Low).Fx-Low,AtHigh=Sample(High).Fx-High;
            for(int32 J=0;J<13;++J)
            {
                const double Mid=.5*(Low+High);
                const double Residual=Sample(Mid).Fx-Mid;
                if(Residual>0.){Low=Mid;AtLow=Residual;}
                else{High=Mid;AtHigh=Residual;}
            }
            return Sample(Lerp(Low,High,AtLow/(AtLow-AtHigh)));
        }

        // Move a dynamic contact proxy around its physical COM. Motion outside
        // of a contact is owned by the host traffic controller.
        void Predict(FObstacle& A,double Dt)
        {
            if(A.Mass<=0.||Dt==0.)return;
            A.Center+=A.Velocity*Dt;
            const V Old=A.Fwd;
            const V Angle=Facing(Dt*A.YawRate);
            A.Fwd=Old*Angle.X+RightOf(Old)*Angle.Y;
            A.Center+=(Old-A.Fwd)*A.COMOffset;
        }
    }

    double SteeringLimit(double SpeedMps)
    {
        const double X=std::max(0.,std::abs(SpeedMps)-3.1);
        return .585/(1.+.021*X*X);
    }

    void FDrive::Reset(FVector GroundXYZ,double YawRadians,double SpeedMps)
    {
        *this=FDrive{};
        State.Position=GroundXYZ;
        State.Yaw=YawRadians;
        const V Velocity=Facing(YawRadians)*SpeedMps;
        State.Velocity=FVector(Velocity.X,Velocity.Y,0.);
        State.ForwardSpeed=SpeedMps;
        State.Gear=SpeedMps<0.?-1:1;
        const double MotorScale=std::abs(SpeedMps)/Radius*OmegaToRPM*FinalDrive;
        while(State.Gear>0&&State.Gear<5&&MotorScale*GearRatios[State.Gear-1]>4250.)++State.Gear;
        State.RPM=std::clamp(MotorScale*(State.Gear<0?ReverseRatio:GearRatios[State.Gear-1]),825.,Redline-1.);
        for(int32 I=0;I<4;++I)
        {
            State.WheelOmega[I]=SpeedMps/Radius;
            State.Load[I]=MassKg*Gravity*.5*(I<2?FrontShare:RearShare);
        }
    }

    void FDrive::Repair()
    {
        State.EngineDamage=State.SteeringDamage=State.Damage=State.Hit=State.Alignment=0.;
        for(double& Panel:State.Panel)Panel=0.;
        State.Contact={};
    }

    FObstacle FDrive::Body() const
    {
        FObstacle Car;
        Car.Id=-2;
        Car.Center=Flat(State.Position);
        Car.Fwd=Facing(State.Yaw);
        Car.Velocity=Flat(State.Velocity);
        Car.YawRate=State.YawRate;
        Car.Mass=MassKg;
        Car.Inertia=InertiaKgM2;
        Car.COMOffset=COMForward;
        return Car;
    }

    void FDrive::Impact(const FContact& Contact)
    {
        auto& S=State;
        if(!S.Contact.Touching||Contact.Impulse>S.Contact.Impulse)S.Contact=Contact;
        S.Hit=std::max(S.Hit,Sat(Contact.DeltaV*.133));
        double& Panel=S.Panel[int32(Contact.Side)];
        Panel=std::max(Panel,Contact.Scuff);
        // Body damage depends on change of speed of our mass, not closing
        // speed alone. A light tap or steady pressure cannot wear the car out.
        const double DV=std::max(0.,Contact.DeltaV-.84);
        if(DV<=0.)return;
        const double Severity=1.-std::exp(-DV*(.022+.0103*DV));
        auto Push=[](double& Level,double Amount){Level=1.-(1.-Level)*(1.-Sat(Amount));};
        Push(Panel,Severity*1.18);
        Push(S.Damage,Severity);
        const double Nose=Sat((Contact.Local.X-.23)/1.24);
        const double Offset=std::clamp(Contact.Local.Y/CarHalfWidth,-1.,1.);
        const double Side=std::abs(Offset);
        Push(S.EngineDamage,Severity*Nose*(1.-.39*Side));
        Push(S.SteeringDamage,Severity*Nose*(.22+.78*Side));
        S.Alignment=std::clamp(S.Alignment+Offset*Nose*Severity*.033,-.037,.037);
        // Bumper loads enter below the sprung centre of mass. In the UE
        // frame positive pitch is nose-up and positive roll is right-down.
        PitchRate+=std::clamp(Dot(Contact.Normal,Facing(S.Yaw))*DV*.045,-.46,.46);
        RollRate+=std::clamp(-Dot(Contact.Normal,RightOf(Facing(S.Yaw)))*DV*.043,-.52,.52);
    }
    void FDrive::Forces(double H,const FControls& C,const FSurface& Surface)
    {
        auto& S=State;
        const V F=Facing(S.Yaw),R=RightOf(F);
        const V Ground=Flat(Surface.GradeWorld);
        const double G=Gravity/std::sqrt(1.+Dot(Ground,Ground));
        const V Previous=Flat(S.Velocity);
        const double U=Dot(Previous,F),Side=Dot(Previous,R),Speed=std::abs(U);
        const double Wet=Sat(C.Wet),Park=Sat(C.Handbrake);
        const double Direction=C.Reverse?-1.:1.;
        const bool Opposed=U*Direction<-.24&&C.Gas>.01;
        const double Brake=std::max(Sat(C.Brake),Opposed?Sat(C.Gas):0.);
        const double Gas=Opposed?0.:Sat(C.Gas)*(1.-Sat(Brake*2.));
        Throttle=Filter(Throttle,Gas,Gas>Throttle?13.:24.,H);
        BrakePressure=Filter(BrakePressure,Brake,Brake>BrakePressure?29.:45.,H);

        const double Lock=SteeringLimit(Speed)*(1.-.18*S.SteeringDamage);
        const double Target=std::clamp(C.Steer,-1.,1.)*Lock+S.Alignment;
        const double Rate=(1.99-.58*S.SteeringDamage)/(1.+.0017*Speed*Speed);
        const double SpeedFactor=std::abs(Target)<std::abs(S.Steer)?15.5:12.;
        S.Steer+=std::clamp((Target-S.Steer)*(1.-std::exp(-SpeedFactor*H)),-Rate*H,Rate*H);
        const double K=std::tan(S.Steer)/Base;

        // Shift on the driven-wheel rate. A short torque interruption and
        // clutch pick-up prevent instantaneous acceleration changes at shifts.
        const double Driven=std::abs(.5*(S.WheelOmega[0]+S.WheelOmega[1]))*OmegaToRPM;
        const double ShiftRPM=Driven*FinalDrive;
        ShiftTime=std::max(0.,ShiftTime-H);
        ShiftLock=std::max(0.,ShiftLock-H);
        if(Speed<.42&&((C.Reverse&&S.Gear>0)||(!C.Reverse&&S.Gear<0)))
        {
            S.Gear=C.Reverse?-1:1;
            ShiftTime=0.;ShiftLock=.18;
        }
        if(S.Gear>0&&ShiftLock<=0.)
        {
            const double CoupledRPM=ShiftRPM*GearRatios[S.Gear-1];
            const int32 Last=S.Gear;
            if(CoupledRPM>2990.+2460.*Throttle&&S.Gear<5&&Speed>3.&&Traction>.78)++S.Gear;
            else if(S.Gear>1&&CoupledRPM<1180.+782.*Throttle)--S.Gear;
            if(Last!=S.Gear){ShiftTime=.196;ShiftLock=.46;}
        }
        const double Ratio=S.Gear<0?ReverseRatio:GearRatios[S.Gear-1];
        const double Rev=ShiftRPM*Ratio;
        const double TargetRPM=std::clamp(std::max(825.+Throttle*778.,Rev),825.,Redline);
        const double Clutch=Sat(1.-ShiftTime/.184);
        const double Governor=Sat((Redline-Rev)/375.)*Sat((C.Reverse?6.85-Speed:42.-Speed)/1.35);
        const double Motor=Throttle*Clutch*Governor*Traction*(1.-.59*S.EngineDamage);
        const double AxleTorque=Powertrain(S.Gear,TargetRPM,Motor,H,S.RPM);
        const double EngineDrag=(1.-Throttle)*Sat((S.RPM-900.)/1270.)*(10.+.003*S.RPM)*Ratio*FinalDrive*Clutch;
        const double Normal=MassKg*G;
        const double Transfer=MassKg*COMHeight*LongLoad/Base;
        const double Front=std::clamp(Normal*FrontShare-Transfer,.15*Normal,.87*Normal);
        const double LateralTransfer=MassKg*COMHeight*CrossLoad/(2.*TrackHalf);
        double Fx=0.,Fy=0.,Moment=0.,MaxSlip=0.,Noise=0.;
        for(int32 I=0;I<4;++I)
        {
            const bool FrontAxle=I<2;
            const double X=(FrontAxle?Axle:-Axle)-COMForward;
            const double Sign=(I%2==0?1.:-1.);
            const double Y=Sign*TrackHalf;
            const double Spring=FrontAxle?25900.:21400.;
            const double Damper=FrontAxle?2330.:1890.;
            const double Bump=std::clamp(Surface.Bump[I],-.08,.08);
            const double BumpRate=std::clamp((Bump-LastBump[I])/H,-.66,.66);
            LastBump[I]=Bump;
            const double Load0=.5*Normal*(FrontAxle?FrontShare:RearShare);
            const double Weight=.5*(FrontAxle?Front:Normal-Front)-Sign*LateralTransfer*(FrontAxle?.59:.41);
            const double Load=std::clamp(Weight+Spring*Bump+Damper*BumpRate,0.,Normal*.72);
            S.Load[I]=Load;
            const double Compression=std::clamp((Load-Load0)/Spring,-.08,.065);
            Relax(S.Suspension[I],WheelCompressionRate[I],Compression,18.4,.79,H);
            const double Angle=FrontAxle?std::atan2(Base*K,1.-Y*K)+Sign*.009*S.SteeringDamage:0.;
            S.WheelSteer[I]=Angle;
            const double Cos=std::cos(Angle),Sin=std::sin(Angle);
            const double PatchX=U-Y*S.YawRate,PatchY=Side+X*S.YawRate;
            const double LongV=Cos*PatchX+Sin*PatchY;
            const double CrossV=Cos*PatchY-Sin*PatchX;
            const double AV=std::abs(LongV);
            const double Alpha=-std::atan2(CrossV,std::sqrt(LongV*LongV+2.56));
            const double Relaxation=(FrontAxle?.176:.186)*AV/(LongV*LongV+5.);
            SideSlip[I]=Lerp(SideSlip[I],Alpha,H/(H+Relaxation));
            S.SlipAngle[I]=SideSlip[I];

            const double Loaded=std::clamp(1.-.079*(Load/3340.-1.),.82,1.10);
            const double Sliding=1.-.143*Sat((std::abs(LongSlip[I])-.18)/.62);
            const double Grip=(.943-.292*Wet)*Loaded*Sliding*std::max(0.,Surface.Grip*Surface.WheelGrip[I]);
            const double Drive=FrontAxle?.5*AxleTorque:0.;
            const double SignedSlip=LongSlip[I]*std::copysign(1.,LongV);
            if(FrontAxle)MaxSlip=std::max(MaxSlip,SignedSlip);
            const double Demand=BrakePressure*(FrontAxle?1740.:826.);
            const bool Modulate=AV>1.64&&BrakePressure>.075&&(FrontAxle||Park<.1);
            if(Modulate&&SignedSlip<-.149)
            {
                ABSFactor[I]=std::max(.17,ABSFactor[I]-H*11.3);
                S.ABS=true;
            }
            else
            {
                const double Rise=Modulate?(SignedSlip<-.105?.14:2.95):14.;
                ABSFactor[I]=std::min(1.,ABSFactor[I]+H*Rise);
            }
            const double Rolling=(.0145+.0017*Wet+S.Damage*.008)*Load*Radius;
            const double Stop=Demand*ABSFactor[I]+Rolling+(FrontAxle?.5*EngineDrag:Park*1860.);
            const FTire T=Tire(H,LongV,SideSlip[I],S.WheelOmega[I],Drive,Stop,LongSlip[I],Load,Grip,FrontAxle?15.8:19.2);
            const double LongForce=T.Fx*Cos-T.Fy*Sin;
            const double SideForce=T.Fx*Sin+T.Fy*Cos;
            Fx+=LongForce;Fy+=SideForce;
            Moment+=X*SideForce-Y*LongForce;
            S.WheelAngle[I]=std::remainder(S.WheelAngle[I]+.5*H*(T.Omega+S.WheelOmega[I]),6.283185307179586);
            S.WheelOmega[I]=T.Omega;
            LongSlip[I]=S.SlipRatio[I]=T.Slip;
            const double Scrub=std::abs(T.Fx*(T.Omega*Radius-LongV))+std::abs(T.Fy*CrossV);
            Noise=std::max(Noise,Sat((Scrub-305.)/6460.));
        }
        if(MaxSlip>.131&&Throttle>.1)
        {
            Traction=std::max(.19,Traction-H*(MaxSlip>.28?11.2:4.57));
            S.TCS=true;
        }
        else Traction=std::min(1.,Traction+H*(MaxSlip>.085?.45:1.87));
        TireScrub=Filter(TireScrub,Noise,Noise>TireScrub?25.:5.4,H);
        S.Skid=TireScrub;
        // Specific force drives weight transfer. Gravity on a grade changes
        // acceleration but is not a fictitious force at the tire contact patch.
        Fx-=.5*1.225*.665*U*Speed;
        Fy-=.5*1.225*1.53*Side*std::abs(Side);
        LongLoad=Filter(LongLoad,Fx/MassKg,12.8,H);
        CrossLoad=Filter(CrossLoad,Fy/MassKg,14.4,H);
        const V A=F*(Fx/MassKg)+R*(Fy/MassKg)-Ground*G;
        V Next=Previous+A*H;
        double NewRate=S.YawRate+H*Moment/InertiaKgM2;

        const bool Holding=BrakePressure>.025||Park>.05;
        const bool Rest=Gas<.01&&(Holding||Magnitude(Ground)<.0135)&&
            Magnitude(Next)<(Holding?.075:.021)&&std::abs(NewRate)<.062;
        if(Rest)
        {
            Next=V::ZeroVector;
            NewRate=0.;
            for(int32 I=0;I<4;++I)
            {
                S.WheelOmega[I]=0.;
                LongSlip[I]=S.SlipRatio[I]=0.;
                SideSlip[I]=S.SlipAngle[I]=0.;
            }
        }
        const double NewYaw=S.Yaw+.5*(NewRate+S.YawRate)*H;
        const V Turn=Facing(NewYaw);
        const V StepXY=(Previous+Next)*(.5*H)+(F-Turn)*COMForward;
        S.Position.X+=StepXY.X;
        S.Position.Y+=StepXY.Y;
        S.Velocity=FVector(Next.X,Next.Y,Dot(Next,Ground));
        S.Yaw=NewYaw;
        S.YawRate=NewRate;
        S.Travel+=Magnitude(StepXY);
        S.WheelDistance+=.5*H*Radius*(S.WheelOmega[2]+S.WheelOmega[3]);
        S.Accel=Filter(S.Accel,Rest?0.:Dot(A,F),11.,H);
        S.Lat=Filter(S.Lat,Rest?0.:Dot(A,R),12.,H);
        Relax(S.Roll,RollRate,-.0068*CrossLoad,9.58,.62,H);
        Relax(S.Pitch,PitchRate,.00478*LongLoad,10.2,.67,H);
        S.Roll=std::clamp(S.Roll,-.107,.107);
        S.Pitch=std::clamp(S.Pitch,-.084,.084);
    }

    void FDrive::Step(double Dt,const FControls& Controls,const FSurface& Surface,TArray<FObstacle>& Obstacles)
    {
        if(!(Dt>0.)||!std::isfinite(Dt))return;
        auto& S=State;
        S.Contact={};
        S.Hit*=std::exp(-7.9*Dt);
        S.ABS=S.TCS=false;
        const V Begin=Flat(S.Position);
        const V Motion=Flat(S.Velocity);
        // Bound per-contact displacement, including angular motion. Rewind
        // end-of-tick traffic proxies for intermediate times without touching
        // the state of a car that never actually collided.
        double Speed=Magnitude(Motion)+std::abs(S.YawRate)*2.6;
        for(const auto& B:Obstacles)
        {
            Speed=std::max(Speed,Magnitude(Motion-B.Velocity)+
                std::abs(S.YawRate)*2.6+std::abs(B.YawRate)*(B.HalfWidth+B.HalfLength));
        }
        const double Count=std::max(Dt*240.,Speed*Dt/.141);
        const int32 N=std::clamp(int32(std::ceil(Count-1.e-9)),1,96);
        const double H=Dt/N;
        for(int32 I=0;I<N;++I)
        {
            Forces(H,Controls,Surface);
            const double Remain=(N-1-I)*H;
            FObstacle Car=Body();
            for(int32 Pass=0;Pass<4;++Pass)
            {
                bool Moved=false;
                for(auto& Endpoint:Obstacles)
                {
                    FObstacle Other=Endpoint;
                    Predict(Other,-Remain);
                    const FContact Hit=ResolvePair(Car,Other);
                    if(!Hit.Touching)continue;
                    Impact(Hit);
                    Predict(Other,Remain);
                    Endpoint=Other;
                    Moved|=Hit.Depth>.0001;
                }
                if(!Moved)break;
            }
            S.Position.X=Car.Center.X;S.Position.Y=Car.Center.Y;
            S.Velocity.X=Car.Velocity.X;S.Velocity.Y=Car.Velocity.Y;
            S.YawRate=Car.YawRate;
        }
        const V F=Facing(S.Yaw);
        S.ForwardSpeed=Dot(Flat(S.Velocity),F);
        S.SideSpeed=Dot(Flat(S.Velocity),RightOf(F));
        S.Position.Z=Surface.Height+Dot(Flat(S.Position)-Begin,Flat(Surface.GradeWorld));
    }
}
