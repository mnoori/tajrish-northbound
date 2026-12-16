#include "CedarPhysics.h"
#include <algorithm>
#include <cmath>
#if defined(CEDAR_STANDALONE)
#include <cstdio>
#else
#include "Misc/FileHelper.h"
#endif

namespace Cedar
{
    namespace
    {
        constexpr double H=1./120.;
        constexpr double Eighty=80./3.6;
        constexpr double Deg=57.29577951308232;
        struct FReport
        {
            FString Lines;
            int32 Failed=0;
            FReport()
            {
#if defined(CEDAR_STANDALONE)
                Lines="case\tmetric\tvalue\tminimum\tmaximum\tstatus\tpowertrain\n";
#else
                Lines=TEXT("case\tmetric\tvalue\tminimum\tmaximum\tstatus\tpowertrain\n");
#endif
            }
            void Measure(const char* Name,const char* Metric,double Value,double Min,double Max)
            {
                const bool Good=std::isfinite(Value)&&Value>=Min&&Value<=Max;
                if(!Good)++Failed;
#if defined(CEDAR_STANDALONE)
                char Row[512];
                std::snprintf(Row,sizeof(Row),"%s\t%s\t%.7f\t%.7f\t%.7f\t%s\tbench_curve\n",
                    Name,Metric,Value,Min,Max,Good?"pass":"FAIL");
                Lines+=Row;
#else
                Lines+=FString::Printf(TEXT("%s\t%s\t%.7f\t%.7f\t%.7f\t%s\tChaosVehiclesCore\n"),
                    UTF8_TO_TCHAR(Name),UTF8_TO_TCHAR(Metric),Value,Min,Max,Good?TEXT("pass"):TEXT("FAIL"));
#endif
            }
            bool Write(const FString& Path) const
            {
#if defined(CEDAR_STANDALONE)
                FILE* Output=nullptr;
                if(fopen_s(&Output,Path.c_str(),"wb")||!Output)return false;
                const auto Count=std::fwrite(Lines.data(),1,Lines.size(),Output);
                const int Result=std::fclose(Output);
                return Count==Lines.size()&&Result==0;
#else
                return FFileHelper::SaveStringToFile(Lines,*Path,FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
#endif
            }
        };

        struct FRig
        {
            FDrive Car;
            FControls Input;
            FSurface Ground;
            TArray<FObstacle> Traffic;
            explicit FRig(double Initial=0.){Car.Reset(FVector::ZeroVector,0.,Initial);}
            void Tick(){Car.Step(H,Input,Ground,Traffic);}
            void Run(int32 Ticks){for(int32 I=0;I<Ticks;++I)Tick();}
            void Box(int32 Id,double X,double Y,double Length,double Width,double Mass=0.)
            {
                FObstacle B;
                B.Id=Id;B.Center=FVector2D(X,Y);B.HalfLength=Length;B.HalfWidth=Width;B.Mass=Mass;
                Traffic.Add(B);
            }
        };
        double Stop(FReport& Log,bool Wet)
        {
            const char* Name=Wet?"wet_80_0":"dry_80_0";
            FRig T(Eighty);
            T.Input.Brake=1.;
            T.Input.Wet=Wet?1.:0.;
            const auto& S=T.Car.State;
            int32 ABS=0,StopStep=0;
            double Peak=0.,Front=0.,Rear=1.e6,Slip=0.;
            for(int32 I=1;I<=720;++I)
            {
                T.Tick();
                if(S.ABS)++ABS;
                if(!StopStep&&std::abs(S.ForwardSpeed)<.01)StopStep=I;
                Peak=std::max(Peak,-S.Accel);
                Front=std::max(Front,S.Load[0]+S.Load[1]);
                Rear=std::min(Rear,S.Load[2]+S.Load[3]);
                if(S.ForwardSpeed>4.)
                    for(double Ratio:S.SlipRatio)Slip=std::max(Slip,std::abs(Ratio));
            }
            Log.Measure(Name,"distance_m",S.Position.X,Wet?40.:30.,Wet?50.:35.);
            Log.Measure(Name,"duration_s",StopStep*H,Wet?3.4:2.3,Wet?4.9:3.4);
            Log.Measure(Name,"abs_ticks",ABS,3.,570.);
            Log.Measure(Name,"peak_deceleration_mps2",Peak,Wet?5.:7.4,Wet?7.:9.7);
            Log.Measure(Name,"max_front_load_n",Front,8900.,11300.);
            Log.Measure(Name,"min_rear_load_n",Rear,2100.,4800.);
            Log.Measure(Name,"peak_abs_slip_above_4mps",Slip,.1,.52);
            Log.Measure(Name,"held_speed",std::abs(S.ForwardSpeed),0.,.0001);
            Log.Measure(Name,"lateral_drift_m",std::abs(S.Position.Y),0.,.004);
            return S.Position.X;
        }
        void Power(FReport& Log)
        {
            FRig T;
            const auto& S=T.Car.State;
            const double Front=S.Load[0]+S.Load[1],Rear=S.Load[2]+S.Load[3];
            Log.Measure("static","weight_n",Front+Rear,13465.,13505.);
            Log.Measure("static","front_share",Front/(Front+Rear),.579,.581);
            T.Input.Gas=1.;
            int32 Ticks=0;
            double High=0.;
            for(;Ticks<1440&&S.ForwardSpeed<Eighty;++Ticks)
            {
                T.Tick();
                High=std::max(High,S.RPM);
            }
            Log.Measure("launch","0_80_s",Ticks*H,7.,9.25);
            Log.Measure("launch","peak_rpm",High,4400.,6350.);
            Log.Measure("launch","gear_at_80",S.Gear,3.,4.);
            Log.Measure("launch","drift_m",std::abs(S.Position.Y),0.,.004);
            FRig Back;
            Back.Input.Reverse=true;
            Back.Input.Gas=1.;
            Back.Input.Steer=.6;
            Back.Run(240);
            Log.Measure("reverse","forward_mps",Back.Car.State.ForwardSpeed,-6.9,-4.);
            Log.Measure("reverse","yaw_deg",Back.Car.State.Yaw*Deg,-65.,-23.);
            Back.Input.Gas=0.;Back.Input.Brake=1.;
            Back.Run(240);
            Log.Measure("reverse","held_speed",std::abs(Back.Car.State.ForwardSpeed),0.,.001);
            FRig Hill;
            Hill.Ground.GradeWorld.X=.066;
            Hill.Input.Handbrake=1.;
            Hill.Run(300);
            Log.Measure("slope","parking_drift_m",std::abs(Hill.Car.State.Position.X),0.,.003);
            Hill.Input.Handbrake=0.;
            Hill.Input.Gas=1.;
            Hill.Run(240);
            Log.Measure("slope","uphill_speed_mps",Hill.Car.State.ForwardSpeed,4.,7.);
        }

        // Local frame at the authored opening. Start in the inside southbound
        // lane, turn over the cut median, unwind on the opposite carriageway.
        void Turn(FReport& Log,int32 Side,double Speed)
        {
            const char* Name=Side>0?"left_turn":"mirrored_turn";
            FRig T;
            T.Car.Reset(FVector(-1.5,Side*2.164,0.),0.,Speed);
            T.Box(10,-34.,0.,25.,.537);
            T.Box(11,34.,0.,25.,.537);
            T.Box(12,0.,9.954,60.,.10);
            T.Box(13,0.,-9.954,60.,.10);
            const auto& S=T.Car.State;
            bool Turning=true;
            int32 After=0;
            double ClearanceM=1.e5,RadiusM=0.,MaxSteer=0.;
            for(int32 I=0;I<1080&&After<96;++I)
            {
                if(std::abs(S.Yaw)*Deg>=175.)Turning=false;
                if(!Turning)++After;
                T.Input.Steer=Turning?-double(Side):0.;
                T.Input.Gas=std::clamp((Speed-S.ForwardSpeed)*1.3,0.,1.);
                T.Tick();
                for(const auto& B:T.Traffic)ClearanceM=std::min(ClearanceM,Clearance(T.Car.Body(),B));
                if(std::abs(S.Yaw)*Deg<90.&&std::abs(S.YawRate)>.3)RadiusM=std::abs(S.ForwardSpeed/S.YawRate);
                MaxSteer=std::max(MaxSteer,std::max(std::abs(S.WheelSteer[0]),std::abs(S.WheelSteer[1])));
            }
            Log.Measure(Name,"target_kmh",3.6*Speed,9.,15.);
            Log.Measure(Name,"heading_deg",-Side*S.Yaw*Deg,174.,186.);
            Log.Measure(Name,"clearance_m",ClearanceM,.35,2.);
            Log.Measure(Name,"rear_axle_radius_m",RadiusM,3.9,4.65);
            Log.Measure(Name,"inner_wheel_deg",MaxSteer*Deg,34.,41.);
            Log.Measure(Name,"exit_offset_m",-Side*S.Position.Y-5.034,-.75,2.55);
            Log.Measure(Name,"damage",S.Damage,0.,.0001);
        }

        void Evasive(FReport& Log)
        {
            FRig T(15.);
            T.Input.Handbrake=1.;
            T.Input.Steer=.42;
            T.Run(108);
            const auto& S=T.Car.State;
            Log.Measure("handbrake","rear_rads",std::abs(S.WheelOmega[2]),0.,.05);
            Log.Measure("handbrake","front_rads",std::abs(S.WheelOmega[0]),20.,55.);
            Log.Measure("handbrake","rotation_deg",S.Yaw*Deg,25.,72.);
            Log.Measure("handbrake","side_mps",std::abs(S.SideSpeed),2.,7.5);
            T.Input={};T.Input.Brake=1.;
            T.Run(800);
            Log.Measure("handbrake","settled_mps",std::hypot(S.SideSpeed,S.ForwardSpeed),0.,.02);
            FRig Change(18.);
            double Peak=0.;
            for(int32 I=0;I<360;++I)
            {
                Change.Input.Steer=I<216?.6*std::sin(I*6.283185307179586/216.):0.;
                Change.Tick();
                Peak=std::max(Peak,std::abs(Change.Car.State.Lat));
            }
            const auto& A=Change.Car.State;
            Log.Measure("lane_change","lateral_m",A.Position.Y,2.4,3.5);
            Log.Measure("lane_change","peak_lateral_mps2",Peak,1.5,6.8);
            Log.Measure("lane_change","settled_yaw_rate",std::abs(A.YawRate),0.,.02);
        }
        void Crash(FReport& Log)
        {
            FObstacle A,B;
            A.Id=4;B.Id=5;
            A.Mass=B.Mass=MassKg;
            A.Center=FVector2D(-2.2,0.);
            B.Center=FVector2D(2.2,0.);
            B.Fwd=FVector2D(-1.,0.);
            A.Velocity=FVector2D(14.,0.);B.Velocity=FVector2D(-9.,0.);
            const FContact Front=ResolvePair(A,B);
            Log.Measure("head_on","impulse_ns",Front.Impulse,16000.,19200.);
            Log.Measure("head_on","momentum_error",std::abs(A.Velocity.X+B.Velocity.X-5.),0.,.00001);
            Log.Measure("head_on","outgoing_relative_mps",B.Velocity.X-A.Velocity.X,1.,4.);
            Log.Measure("head_on","post_clearance_m",Clearance(A,B),0.,.003);
            Log.Measure("head_on","front_panels",Front.Side==ESide::Front&&B.Contact.Side==ESide::Front?2.:0.,2.,2.);
            Log.Measure("head_on","symmetric_contacts",A.Contact.OtherId==5&&B.Contact.OtherId==4?1.:0.,1.,1.);
            FObstacle Rear,Lead,Tail;
            Rear.Id=1;Lead.Id=2;Tail.Id=3;
            Rear.Mass=Lead.Mass=Tail.Mass=MassKg;
            Rear.Velocity.X=15.;
            Lead.Center.X=4.42;Tail.Center.X=8.86;
            ResolvePair(Rear,Lead);ResolvePair(Lead,Tail);
            Log.Measure("chain","third_car_mps",Tail.Velocity.X,3.,7.);
            Log.Measure("chain","momentum_error",std::abs(Rear.Velocity.X+Lead.Velocity.X+Tail.Velocity.X-15.),0.,.00001);
            Log.Measure("chain","lead_panel",Lead.Contact.Side==ESide::Rear?1.:0.,1.,1.);
            FRig Wall(32.);
            Wall.Box(13,6.,0.,.041,3.);
            double Worst=0.,Impulse=0.,Dive=0.;
            for(int32 I=0;I<90;++I)
            {
                Wall.Tick();
                Worst=std::max(Worst,Wall.Car.State.Position.X);
                Impulse=std::max(Impulse,Wall.Car.State.Contact.Impulse);
                Dive=std::min(Dive,Wall.Car.State.Pitch*Deg);
            }
            Log.Measure("thin_wall","furthest_center_m",Worst,3.4,3.75);
            Log.Measure("thin_wall","impulse_ns",Impulse,39600.,55500.);
            Log.Measure("thin_wall","engine_damage",Wall.Car.State.EngineDamage,.72,1.);
            Log.Measure("thin_wall","centered_alignment",std::abs(Wall.Car.State.Alignment),0.,.0005);
            Log.Measure("thin_wall","nose_dip_deg",Dive,-4.82,-.28);
            Wall.Input.Brake=1.;
            Wall.Run(230);
            Log.Measure("thin_wall","resting_pitch_deg",std::abs(Wall.Car.State.Pitch*Deg),0.,.03);
            FRig Corner(13.);
            Corner.Box(20,7.2,.871,.21,.21);
            double Spin=0.;
            for(int32 I=0;I<180;++I)
            {
                Corner.Tick();
                Spin=std::max(Spin,std::abs(Corner.Car.State.YawRate));
            }
            const auto& S=Corner.Car.State;
            Log.Measure("corner","peak_yaw_rate",Spin,.45,8.);
            Log.Measure("corner","alignment_rad",std::abs(S.Alignment),.004,.038);
            Log.Measure("corner","steering_damage",S.SteeringDamage,.08,1.);
            Corner.Car.Repair();
            Log.Measure("repair","remaining",S.Damage+S.SteeringDamage+std::abs(S.Alignment)+S.EngineDamage,0.,.000001);
            FRig Light(.55);
            Light.Box(10,2.31,0.,.085,3.);
            Light.Input.Gas=.14;
            Light.Run(240);
            Log.Measure("park_tap","damage",Light.Car.State.Damage,0.,.000001);
            Log.Measure("park_tap","paint",Light.Car.State.Panel[0],0.,.000001);
            for(int32 Direction:{1,-1})
            {
                FRig Graze(14.);
                Graze.Car.State.Velocity.Y=.45*Direction;
                Graze.Box(11,0.,.976*Direction,8.,.094);
                Graze.Tick();
                const auto& Rub=Graze.Car.State;
                const char* Name=Direction>0?"right_rub":"left_rub";
                const int32 Side=Direction>0?1:3;
                Log.Measure(Name,"abrasion",Rub.Panel[Side],.045,.12);
                Log.Measure(Name,"other_panels",Rub.Panel[0]+Rub.Panel[2]+Rub.Panel[4-Side],0.,.000001);
                Log.Measure(Name,"mechanical_damage",Rub.Damage+Rub.EngineDamage+Rub.SteeringDamage,0.,.000001);
                Log.Measure(Name,"still_moving_mps",Rub.ForwardSpeed,13.,14.);
                Graze.Car.Repair();
                Log.Measure(Name,"paint_after_repair",Rub.Panel[Side],0.,.000001);
            }
            FRig Lateral(0.);
            Lateral.Box(6,0.,2.33,1.48,.7,MassKg);
            Lateral.Traffic[0].Velocity.Y=-9.;
            double Lean=0.;
            for(int32 I=0;I<50;++I)
            {
                auto& Other=Lateral.Traffic[0];
                Other.Center+=Other.Velocity*H;
                Lateral.Tick();
                Lean=std::max(Lean,Lateral.Car.State.Roll*Deg);
            }
            Log.Measure("side_hit","roll_toward_contact_deg",Lean,.08,6.15);
            Log.Measure("side_hit","right_dent",Lateral.Car.State.Panel[1],.09,1.);
            Lateral.Input.Brake=1.;
            Lateral.Run(370);
            Log.Measure("side_hit","resting_roll_deg",std::abs(Lateral.Car.State.Roll*Deg),0.,.03);
        }
    }

    bool RunTests(const FString& OutputPath)
    {
        FReport Log;
        Power(Log);
        const double Dry=Stop(Log,false);
        const double Wet=Stop(Log,true);
        Log.Measure("braking","wet_over_dry",Wet/Dry,1.22,1.65);
        Turn(Log,1,3.4);Turn(Log,-1,3.4);
        Evasive(Log);
        Crash(Log);
        return Log.Write(OutputPath)&&Log.Failed==0;
    }
}
