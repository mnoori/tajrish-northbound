#include "StreetDrive.h"
#include "CedarPanels.h"
#include "Tehran.h"
#include "Chenar.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
using namespace TJ;

namespace Cedar {
namespace {
    constexpr double South=729.08,North=2591.2964;
    constexpr double Mouth=9.;
    const FVector2D Opening(-263.609101,-631.992043);
    const FVector2D Axis(-.85914135,-.51173835);
    FIntPoint Tile(FVector2D Q){
        return {FMath::FloorToInt32(Q.X*.08),FMath::FloorToInt32(Q.Y*.08)};
    }
    double HeadingOf(FVector2D V){return FMath::Atan2(V.Y,V.X);}
    FVector2D Tangent(double R){return FVector2D(FMath::Cos(R),FMath::Sin(R));}
    FVector2D Across(FVector2D T){return FVector2D(-T.Y,T.X);}
    double Weight(const FTrafficAgent& A){
        return A.bBus?10600.:A.bCycle?210.:A.Length>4.6?1720.:A.bCompact?1080.:1385.;
    }
    void ApplySurface(UStaticMeshComponent* Body,const double* Panels,const FVector2D* P){
        if(!Body)return;
        SetPanelDamage(Body,Panels[0]>.005||Panels[1]>.005||Panels[2]>.005||Panels[3]>.005);
        const float Def[]={float(Panels[0]),float(Panels[1]),float(Panels[2]),float(Panels[3]),
            float(P[0].Y),float(P[1].X),float(P[2].Y),float(P[3].X)};
        Body->SetCustomPrimitiveDataFloatArray(8,MakeArrayView(Def));
    }
    FObstacle OtherVehicle(const FValiasr& R,const FTrafficAgent& A,int32 Index){
        FObstacle V;
        V.Id=Index;
        // Contact is planar. Use the same interpolated tangent for all
        // quantities and avoid sampling terrain just to discard its height.
        const auto Row=R.Sample(A.S);
        const auto Side=Across(Row.T);
        V.Center=Row.P+A.Lane*Side;
        V.Fwd=Row.T;
        if(A.Offset!=0.){
            const double Angle=Rad(A.Offset);
            V.Fwd=FMath::Cos(Angle)*Row.T+FMath::Sin(Angle)*Side;
        }
        V.Velocity=Row.T*A.Speed;
        V.HalfLength=.499*A.Length;
        V.HalfWidth=A.bBus?1.247:A.bCycle?.338:A.bCompact?.836:.895;
        V.Mass=Weight(A);
        V.YawRate=A.Speed*(Row.K/FMath::Max(.17,1.-A.Lane*Row.K));
        return V;
    }
}

bool FStreet::IsActive(const FTehran& C)const{
    return Enabled&&C.Story.Free()&&C.Road.Long()&&!C.Player.Bike.Active;
}
void FStreet::Clear(FTehran& C){
    if(Initialized){
        const double D[4]={};
        ApplySurface(C.Player.Ride.Body,D,Strike);
        RestoreStreetCar(C);
    }
    const bool Active=Enabled;
    *this=FStreet();
    Enabled=Active;
}
void FStreet::BuildWalls(const FTehran& C){
    const auto& R=C.Road;
    Walls.Reset();Bins.Reset();
    auto Emit=[&](FVector2D V,FVector2D T,double L,double W){
        if(L<.004||W<=.0)return;
        FObstacle Wall;
        Wall.Id=-100-Walls.Num();Wall.Center=V;Wall.Fwd=T;
        Wall.HalfLength=L;Wall.HalfWidth=W;Wall.Restitution=.075;Wall.Friction=.29;
        const int32 Index=Walls.Add(Wall);
        const double Pad=FMath::Sqrt(L*L+W*W)+5.32;
        const FIntPoint A=Tile(V-FVector2D(Pad,Pad)),B=Tile(V+FVector2D(Pad,Pad));
        for(int32 X=A.X;X<=B.X;++X)for(int32 Y=A.Y;Y<=B.Y;++Y)
            Bins.FindOrAdd(FIntPoint(X,Y)).Add(Index);
    };
    if(R.Survey){
        TArray<FString> Fields;
        for(const FString& Row:C.Rows(TEXT("Corridor/Curbs.tsv"))){
            if(Row.ParseIntoArrayWS(Fields)!=5)continue;
            const FVector2D U(FCString::Atod(*Fields[0]),FCString::Atod(*Fields[1]));
            const FVector2D V(FCString::Atod(*Fields[2]),FCString::Atod(*Fields[3]));
            const double Side=FCString::Atod(*Fields[4]);
            const auto T=(V-U).GetSafeNormal();
            Emit((U+V)*.5+Side*.116*Across(T),T,.5*(V-U).Size()+.012,.116);
        }
        UE_LOG(LogTemp,Display,TEXT("TJ :: %d corridor curb faces"),Walls.Num());
    }else{
    const int32 N=FMath::CeilToInt32(R.L/1.26);
    // Follow both curb faces. The only missing section of the inside edge
    // is the actual paved opening. Clip in the same frame as the stonework.
    for(double Side:{-1.,1.}){
        auto Edge=[&](double S){
            const auto A=R.Sample(S);
            return A.P+Across(A.T)*(Side<0?-A.Inside:A.Outside);
        };
        FVector2D Q=Edge(0.);
        for(int32 I=0;I<N;++I){
            const double S=R.L*(I+1)/N;
            FVector2D A=Q,B=Edge(S);
            Q=B;
            if(Side<0&&(FMath::Abs(S-South)<20.||FMath::Abs(S-North)<20.)){
                const double U=(A-Opening)|Axis,V=(B-Opening)|Axis;
                if(FMath::Abs(U)<Mouth&&FMath::Abs(V)<Mouth)continue;
                if(FMath::Abs(U)<Mouth)A+=((FMath::Sign(V)*Mouth-U)/(V-U))*(B-A);
                else if(FMath::Abs(V)<Mouth)B=A+((FMath::Sign(U)*Mouth-U)/(V-U))*(B-A);
            }
            const FVector2D T=(B-A).GetSafeNormal();
            Emit(.5*(A+B)+Side*.116*Across(T),T,.5*(B-A).Size()+.012,.116);
        }
    }
    for(double Sign:{-1.,1.}){
        const auto T=Sign*Axis;
        Emit(Opening+T*(Mouth+.174),Across(T),.386,.174);
    }
    }
    // Lamp columns, individual plane trees, planters, street furniture.
    for(const auto& B:C.Obstacles){
        if(B.Extent.X>1.1||B.Extent.Y>1.1)continue;
        Emit(B.Center,B.Axis,B.Extent.X,B.Extent.Y);
    }
}

FVector2D FStreet::Where(const FValiasr& R,const FVector& P,double S)const{
    auto Here=R.Project(P,S,3.5);
    if(Here.Y<-4.65&&FVector2D::DistSquared(FVector2D(P),Opening)<21.*21.){
        const double Other=Here.X<R.TurnA?R.CrossNorth():South;
        const auto AcrossRoad=R.Project(P,Other,22.);
        // Small hysteresis only affects the lane tag, never the transform.
        if(FMath::Abs(AcrossRoad.Y)+.045<FMath::Abs(Here.Y))Here=AcrossRoad;
    }
    return Here;
}
void FStreet::StartDrive(FTehran& C){
    auto& M=C.Player.Motion;
    if(Walls.IsEmpty()){BuildWalls(C);PrimePanelDamage(C);}
    if(Others.Num()!=C.Traffic.Num()){
        Others.Reset();
        Others.SetNum(C.Traffic.Num());
    }
    Initialized=true;
    Practice=EPractice::Off;
    Reverse=false;Reversing=0.;Wheel=.0;
    Start=C.SimTime;
    Drive.Reset(M.Center(C.Road),Rad(M.Heading(C.Road)),M.Vel);
    M.WorldPose=true;
    LastPose=M.RoadRotation=C.Road.Pose(M.S,M.D);
    LastPose.Yaw=M.RoadRotation.Yaw=Deg(Drive.State.Yaw);
    M.GroundPosition=Drive.State.Position;
    C.Player.bCameraSeed=true;
    ApplySurface(C.Player.Ride.Body,Drive.State.Panel,Strike);
}
void FStreet::Recover(FTehran& C,bool Doorway,double StartAt){
    if(!IsActive(C))return;
    auto& P=C.Player;
    auto& M=P.Motion;
    auto& R=C.Road;
    // Find a *vacant* lane near the vehicle, keeping the clock, weather and
    // all the other cars exactly as they were. The near-turn shortcut uses
    // the median lane in advance of its northbound crossover.
    double S0=Doorway?712.5:StartAt>=0.?StartAt:M.S;
    for(int32 I=0;I<66;++I){
        double S=R.Wrap(S0+(Doorway?-double(I):((I%2)?-1.:1.)*FMath::FloorToDouble((I+1)*.5))*5.75);
        for(double Lane:{Doorway?-2.82:0.,Doorway?0.:-2.71}){
            if(Doorway&&Lane> -2.)continue;
            if(R.Survey&&FParkwaySignals::Reserve(S))continue;
            if(Lane<-R.Sample(S).Inside+1.3)continue;
            const FVector Center=R.P(S,Lane);
            bool Occupied=false;
            FObstacle Try;
            Try.Center=FVector2D(Center);
            Try.Fwd=R.Sample(S).T;Try.HalfLength=2.88;Try.HalfWidth=1.017;
            for(int32 Id=0;Id<C.Traffic.Num();++Id){
                const auto& A=C.Traffic[Id];
                const double Relative=R.Delta(S,A.S);
                if(FMath::Abs(Relative)>58.&&!(R.Survey&&FParkwaySignals::Intersects(S,A.S)))continue;
                // A vacant space must also leave the following driver room
                // to stop. Never spawn the player inside a braking path.
                if(Relative<0.&&FMath::Abs(A.Lane-Lane)<(A.bBus?2.42:1.98)&&
                   -Relative<.5*A.Length+3.67+.24*A.Speed+A.Speed*A.Speed/10.6){Occupied=true;break;}
                const auto Car=(A.Loose&&Others.IsValidIndex(Id))?Others[Id].Body:OtherVehicle(R,A,Id);
                if(Clearance(Try,Car)<.10||(Doorway&&FMath::Abs(A.Lane-Lane)<1.95&&
                    FMath::Abs(R.Delta(S,A.S))<11.)){Occupied=true;break;}
            }
            if(Occupied)continue;
            M.Place(S,Lane);
            P.Yaw=P.Pitch=0.;P.bGuided=false;P.bPullOver=false;
            C.bAuto=false;P.Input={};
            StartDrive(C);
            if(Doorway){Practice=EPractice::Ready;EntrySwaps=Swaps;RunOut=.0;}
            if(Doorway||StartAt>=0.)Arrival=C.Clock;
            else RepairAt=C.Clock;
            return;
        }
    }
}
void FStreet::PauseCar(FTehran& C){
    auto& A=Drive.State;
    A.ForwardSpeed=A.SideSpeed=A.YawRate=A.Roll=A.Pitch=A.Lat=A.Accel=0.;
    A.Velocity=FVector::ZeroVector;
    for(auto& V:A.WheelOmega)V=0.;
    C.bAuto=false;
    Reverse=false;Reversing=.0;
}

void FStreet::TickTraffic(FTehran& C,double H,bool Parked){
    Near.Reset();
    auto& R=C.Road;
    const auto Player=Drive.Body();
    const auto Origin=Player.Center;
    const auto QueryWalls=[&](FVector2D Pos){
        const auto* Indices=Bins.Find(Tile(Pos));
        if(!Indices)return;
        for(int32 Id:*Indices){
            const auto& W=Walls[Id];
            if(FVector2D::DistSquared(Pos,W.Center)>FMath::Square(3.59+W.HalfLength+W.HalfWidth))continue;
            if(!Near.ContainsByPredicate([&](const FObstacle& X){return X.Id==W.Id;}))Near.Add(W);
        }
    };
    QueryWalls(Origin);
    TArray<FVector2D,TInlineAllocator<8>> Focus;
    Focus.Add(Origin);
    for(int32 Id=0;Id<Others.Num();++Id){
        auto& B=Others[Id];
        if(!B.Active)continue;
        auto& A=C.Traffic[Id];
        auto& X=B.Body;
        B.Time+=H;
        X.Contact={};
        // Resolve rolling and sideways slip in the *rotating* frame.
        const FVector2D F=X.Fwd,T=Across(F);
        const double Long=X.Velocity|F,Side=X.Velocity|T;
        const double Brakes=A.bStatic?5.34:B.Time<.32?.91:5.55;
        const double Grip=FMath::Lerp(1.,.76,C.Rain.RoadFilm);
        const double Long2=FMath::Sign(Long)*FMath::Max(0.,FMath::Abs(Long)-H*Grip*Brakes);
        const double Side2=FMath::Sign(Side)*FMath::Max(0.,FMath::Abs(Side)-H*Grip*7.85);
        const FVector2D V=Long2*F+Side2*T;
        X.Center+=.5*H*(V+X.Velocity);
        X.Velocity=V;
        X.Fwd=Tangent(HeadingOf(X.Fwd)+X.YawRate*H);
        X.YawRate=FMath::Sign(X.YawRate)*FMath::Max(.0,FMath::Abs(X.YawRate)-H*(.49+1.18*FMath::Abs(X.YawRate)));
        A.Distance+=Long2*H;
        A.BrakeGlow=1.;
        if(X.Velocity.SizeSquared()>.001||FMath::Abs(X.YawRate)>.001||B.Time<1.2||FVector2D::DistSquared(X.Center,Origin)<20.*20.){
            QueryWalls(X.Center);
            Focus.Add(X.Center);
        }
    }
    for(int32 Id=0;Id<C.Traffic.Num();++Id){
        const auto& A=C.Traffic[Id];
        if(!A.Loose&&Focus.Num()==1&&FMath::Abs(R.Delta(A.S,C.Player.Motion.S))>18.&&
           !(R.Survey&&FParkwaySignals::Intersects(A.S,C.Player.Motion.S))&&
           FVector2D::DistSquared(Origin,Opening)>26.*26.)continue;
        FObstacle B=A.Loose?Others[Id].Body:OtherVehicle(R,A,Id);
        const double Threshold=6.25+B.HalfLength;
        if(!Focus.ContainsByPredicate([&](const FVector2D& P){return FVector2D::DistSquared(B.Center,P)<Threshold*Threshold;}))continue;
        B.Contact={};
        Near.Add(B);
    }
    if(Parked){
        auto Fixed=Player;
        Fixed.Id=-75;Fixed.Mass=0.;Fixed.Velocity=FVector2D::ZeroVector;
        Fixed.Contact={};Near.Add(Fixed);
    }
}
void FStreet::FinishTraffic(FTehran& C,double H){
    // Only solve pairs involving a displaced or newly struck body. Distant
    // cars stay on the lane planner, including the time-tabled Line 7 bus.
    auto Awake=[&](const FObstacle& O){return O.Id>=0&&(Others[O.Id].Active||O.Contact.Impulse>5.||O.Contact.Depth>.001);};
    for(int Pass=0;Pass<3;++Pass){
        for(int32 I=0;I<Near.Num();++I){
            auto& A=Near[I];
            if(!Awake(A))continue;
            for(int32 J=0;J<Near.Num();++J){
                if(J==I)continue;
                auto& B=Near[J];
                if(J<I&&Awake(B))continue;
                if(FVector2D::DistSquared(A.Center,B.Center)>FMath::Square(A.HalfLength+B.HalfLength+1.64))continue;
                ResolvePair(A,B);
            }
        }
    }
    for(const auto& X:Near){
        if(X.Id<0)continue;
        auto& A=C.Traffic[X.Id];
        auto& B=Others[X.Id];
        if(!Awake(X))continue;
        const auto& Hit=X.Contact;
        if(A.bBus){
            // This vehicle also has an interior and boarding passengers.
            const double Long=X.Velocity|X.Fwd;
            A.Speed=FMath::Max(0.,Long);
            A.BrakeGlow=1.;
            const auto SD=C.Road.Project(FVector(X.Center,0.),A.S,3.);
            A.S=SD.X;
            continue;
        }
        B.Active=A.Loose=true;B.Body=X;
        const auto SD=Where(C.Road,FVector(X.Center,0.),A.S);
        A.S=SD.X;A.Lane=SD.Y;
        A.Speed=FMath::Max(.0,X.Velocity|C.Road.Sample(A.S).T);
        A.Shifted=FVector(X.Center,C.Road.Grade(X.Center)+FValiasr::Crown(A.Lane));
        A.Heading=Deg(HeadingOf(X.Fwd));
        if((Hit.Impulse>115.||Hit.Scuff>.0)&&!A.bCycle){
            const int32 I=int32(Hit.Side);
            if(B.Crush[I]<1.){
                B.Strike[I]=Hit.Local;
                B.Crush[I]=FMath::Max(Hit.Scuff,Clamp01(B.Crush[I]+FMath::Max(.0,Hit.DeltaV-.18)*.185));
                ApplySurface(A.bStatic?A.Parked:A.Car.Body,B.Crush,B.Strike);
            }
        }
        if(Hit.Impulse>345.){B.Quiet=0.;B.Time=0.;}
        if(X.Velocity.SizeSquared()<.01&&FMath::Abs(X.YawRate)<.01)B.Quiet+=H;
        else B.Quiet=0.;
        // Once the player has gone, a driver able to continue may rejoin
        // from the actual resting position. Badly damaged cars stay put.
        if(!A.bStatic&&B.Quiet>3.&&FMath::Abs(A.Lane-A.Home)<.65&&
            FMath::Abs(FMath::UnwindDegrees(A.Heading-C.Road.Yaw(A.S)))<4.&&B.Crush[0]+B.Crush[2]<.55&&
            FVector::DistSquared2D(A.Shifted,C.Player.Motion.Center(C.Road))>82.*82.){
            B.Active=A.Loose=false;A.Speed=0.;
        }
    }
}
void FStreet::ContinueTraffic(FTehran& C,double H){
    if(!IsActive(C)||Others.Num()!=C.Traffic.Num())return;
    TickTraffic(C,H,true);FinishTraffic(C,H);
}

void FStreet::Advance(FTehran& C,double H){
    auto& R=C.Road;
    auto& P=C.Player;
    auto& M=P.Motion;
    const auto& I=P.Input;
    if(!Initialized||!M.WorldPose||Others.Num()!=C.Traffic.Num())StartDrive(C);
    FControls U;
    U.Wet=Clamp01(C.Rain.RoadFilm);
    U.Handbrake=I.Parking?1.:0.;
    auto& A=Drive.State;
    // A held brake comes to rest before the clutch can engage reverse.
    // A short press never selects a direction on the driver's behalf.
    if(I.Brake>.08&&!I.Parking&&!P.bPullOver&&I.Gas<.03){
        if(A.ForwardSpeed<.31)Reversing+=H;
        else Reversing=0.;
        if(Reversing>.31)Reverse=true;
    }else{
        Reversing=.0;
        if((I.Gas>.05&&A.ForwardSpeed>-.32)||I.Parking)Reverse=false;
    }
    U.Reverse=Reverse;
    U.Gas=Reverse?I.Brake:I.Gas;
    U.Brake=Reverse?I.Gas:I.Brake;
    if(P.bPullOver){U.Brake=1.;U.Gas=.0;U.Reverse=false;}
    U.Steer=I.Turn;
    if(P.bGuided&&!Reverse&&!I.Parking&&FMath::Abs(I.Turn)<.025&&FMath::Abs(M.Psi)<.62){
        // Pursuit runs entirely through the physical controls. At no point
        // does the centre line overwrite the body position or contact forces.
        const double Reach=FMath::Clamp(2.86+.405*FMath::Abs(M.Vel),3.7,9.75);
        const auto Front=Tangent(A.Yaw);
        const FVector2D Rear=FVector2D(A.Position)-Front*Axle;
        const auto Point=FVector2D(R.P(M.S+Reach-Axle,0.));
        const FVector2D Toward=Point-Rear;
        const double Steer=FMath::Atan(4.*Axle*(Toward|Across(Front))/FMath::Max(1.,Toward.SizeSquared()));
        U.Steer=FMath::Clamp(Steer/SteeringLimit(A.ForwardSpeed),-1.,1.);
    }
    if(Practice!=EPractice::Off){
        // Same steering and pedal inputs as a manual turn. No warp,
        // heading override, special traction or collision exemptions.
        const bool Left=I.Turn<-.15;
        if(C.bAuto||P.bOnFoot||I.Parking||I.Gas>.035||I.Brake>.035||I.Turn>.1||P.bPullOver){
            Practice=EPractice::Off;
        }else{
            if(Left&&Practice==EPractice::Ready)Practice=EPractice::Approach;
            if(Practice==EPractice::Approach&&M.S>=727.2&&M.S<755.){
                Practice=EPractice::Arc;HeadingAtGap=A.Yaw;
            }
            if(Practice==EPractice::Arc&&Swaps>EntrySwaps&&A.Yaw-HeadingAtGap<=-Rad(171.)){
                Practice=EPractice::Exit;RunOut=.0;
            }
            double Goal=Left?3.38:0.;
            U.Steer=.0;
            if(Practice==EPractice::Approach){
                const auto Front=Tangent(A.Yaw);
                const FVector2D Rear=FVector2D(A.Position)-Front*Axle;
                const auto Target=FVector2D(R.P(M.S+3.7-Axle,-2.82))-Rear;
                U.Steer=FMath::Clamp(FMath::Atan(4.*Axle*(Target|Across(Front))/FMath::Max(1.,Target.SizeSquared()))/SteeringLimit(A.ForwardSpeed),-.27,.27);
                for(const auto& Other:C.Traffic){
                    const double Gap=R.Delta(M.S,Other.S);
                    if(Gap>0.&&Gap<17.&&FMath::Abs(Other.Lane-M.D)<1.96)
                        Goal=FMath::Min(Goal,FMath::Max(.0,Other.Speed+(Gap-6.75)*.52));
                }
            }else if(Practice==EPractice::Arc)U.Steer=-1.;
            else if(Practice==EPractice::Exit){
                RunOut+=H*FMath::Max(.0,A.ForwardSpeed);
                if(RunOut>2.9)Practice=EPractice::Done;
            }
            if(Practice==EPractice::Done||Practice==EPractice::Ready)Goal=0.;
            U.Gas=Goal>.06&&A.ForwardSpeed<Goal?1.:.0;
            U.Brake=Goal<.06||A.ForwardSpeed>Goal+.3?1.:.0;
            if(Practice==EPractice::Done&&!Left&&FMath::Abs(A.ForwardSpeed)<.1)Practice=EPractice::Off;
        }
    }
    if(C.bAuto){
        double Limit=13.48;
        for(double Ahead=0.;Ahead<38.;Ahead+=2.35){
            const double Curve=FMath::Max(.001,FMath::Abs(R.K(M.S+Ahead)));
            Limit=FMath::Min(Limit,FMath::Sqrt(2.88/Curve+6.24*FMath::Max(.0,Ahead-4.)));
        }
        // Only an expressly engaged cruise controller may use headway.
        const auto Saved=P.Input;
        Limit=FMath::Min(Limit,C.CheckTraffic(H));
        if(R.Survey)Limit=C.Parkway.Limit(M.S,A.ForwardSpeed,Limit);
        P.Input=Saved;
        U.Gas=Clamp01(.68*(Limit-A.ForwardSpeed));
        U.Brake=Clamp01(.36*(A.ForwardSpeed-Limit));
        if(Limit<.12&&A.ForwardSpeed<.48){U.Gas=.0;U.Brake=1.;}
    }
    // The hill holder closes the service brakes at rest. A slope should
    // never put a stationary car into motion while reading the controls.
    if(U.Gas<.01&&FMath::Abs(A.ForwardSpeed)<.11&&FMath::Abs(A.SideSpeed)<.09)
        U.Brake=FMath::Max(.67,U.Brake);
    const auto Bed=Roadbed::Fit(Roadbed::Circuit(true,C.Road.Survey),A.Position,FRotator(LastPose.Pitch,Deg(A.Yaw),LastPose.Roll),P.Ride.Axles);
    LastPose=Bed.Orientation;
    FSurface Surface;
    Surface.Height=Bed.Center.Z;
    Surface.GradeWorld=Forward(LastPose.Yaw)*FMath::Tan(Rad(LastPose.Pitch))-Right(LastPose.Yaw)*FMath::Tan(Rad(LastPose.Roll));
    for(int Iw=0;Iw<4;++Iw)Surface.Bump[Iw]=Bed.Bump[Iw];
    TickTraffic(C,H,false);
    Drive.Step(H,U,Surface,Near);
    FinishTraffic(C,H);
    const auto SD=Where(R,A.Position,M.S);
    if(FMath::Abs(R.Delta(M.S,SD.X))>90.)++Swaps;
    M.S=SD.X;M.D=SD.Y;
    M.Psi=FMath::UnwindRadians(A.Yaw-Rad(R.Yaw(M.S)));
    M.Vel=A.ForwardSpeed;M.Steer=A.Steer;M.RPM=A.RPM;M.Gear=A.Gear;
    M.Lat=A.Lat;M.Accel=A.Accel;M.Nose=Deg(A.Pitch);M.Roll=Deg(A.Roll);
    M.Trip=A.Travel;M.WheelDistance=A.WheelDistance;M.StopImpulse=A.Hit;
    M.GroundPosition=A.Position;M.RoadRotation=LastPose;M.RoadRotation.Yaw=Deg(A.Yaw);
    const auto& Hit=A.Contact;
    if(Hit.Impulse>95.||Hit.Scuff>.0){
        const int32 Side=int32(Hit.Side);
        if(Hit.DeltaV>.38||Strike[Side].IsNearlyZero())Strike[Side]=Hit.Local;
        ApplySurface(P.Ride.Body,A.Panel,Strike);
        if(Hit.DeltaV>.72){DamageAt=C.Clock;C.bAuto=false;}
    }
    if(Hit.Touching&&C.SimTime-LastCrash>.095){
        const double Scrape=FMath::Abs(FVector2D(A.Velocity)|Across(Hit.Normal));
        if(Hit.Impulse>215.||Scrape>2.4){
            const FVector Here(Hit.Point,A.Position.Z+.49);
            TJ::CrashSound(C,Here,Hit.DeltaV,Scrape);
            LastCrash=C.SimTime;
            if(Hit.DeltaV>.44){++Impacts;Practice=EPractice::Off;}
        }
    }
}

void FStreet::DrawTraffic(FTehran& C){
    const auto WhereNow=C.Player.bOnFoot?C.Player.Foot:C.Player.Motion.Center(C.Road);
    for(auto& A:C.Traffic){
        if(!A.Loose||A.bBus)continue;
        const bool InSight=FVector::DistSquared(A.Shifted,WhereNow)<172.*172.;
        auto R=C.Road.Pose(A.S,A.Lane);R.Yaw=A.Heading;
        if(A.bStatic){
            if(!A.Parked||!InSight)continue;
            const auto Ax=A.bCycle?Roadbed::FAxles{.647,.019,.298,0.}:Roadbed::FAxles::Model(A.bCompact,A.Length>4.6);
            const auto Bed=Roadbed::Fit(Roadbed::Circuit(true,C.Road.Survey),A.Shifted,R,Ax);
            A.Parked->SetWorldLocationAndRotation(Bed.ForParking(Ax)*100.,Bed.Orientation);
        }else{
            A.Car.Visible(InSight);
            if(!InSight)continue;
            A.Car.Pose(A.Shifted,R,0.,A.Distance,Roadbed::Circuit(true,C.Road.Survey));
            A.Car.Signals(C.Clock,1.,0.);
        }
    }
}
void FStreet::Display(FTehran& C,double Dt){
    if(!IsActive(C))return;
    PoseStreetCars(C);
    const int32 Current=TJ::RadioTrack(C);
    if(Current!=Track){Track=Current;LastRadio=C.Clock;}
}
void FStreet::View(FTehran& C,double Dt,double Bounce){
    auto& P=C.Player;
    const auto& M=P.Motion;
    const auto& A=Drive.State;
    const FVector Pos=M.Center(C.Road);
    const auto R=M.Attitude(C.Road);
    const double Speed=FMath::Abs(M.Vel);
    const double Fast=Ease((Speed-3.)/21.);
    // Use a critically damped angular spring. Never pan the camera toward
    // the old centre line when a driver is turning back across the avenue.
    const double Target=R.Yaw+FMath::Clamp(Deg(A.YawRate)*.103,-9.,9.);
    const double Height=R.Pitch*.84;
    if(P.bCameraSeed||Dt<.0001){
        CamYaw=Target;CamSpeed=0.;CamHeight=Height;CamReach=6.28;P.bCameraSeed=false;
    }
    const double Gain=FMath::Lerp(11.6,15.7,Fast);
    const double Dif=FMath::UnwindDegrees(CamYaw-Target);
    const double V0=CamSpeed+Dif*Gain;
    const double Decay=FMath::Exp(-Gain*Dt);
    CamYaw=Target+(Dif+V0*Dt)*Decay;
    CamSpeed=(CamSpeed-Gain*V0*Dt)*Decay;
    CamHeight=FMath::Lerp(CamHeight,Height,Follow(5.6,Dt));
    const FRotator Orbit(CamHeight+FMath::Clamp(P.Pitch*.74,-16.,20.),CamYaw+P.Yaw+(P.Input.ReverseLook?180.:0.),0.);
    const FVector Pivot=Pos+FVector(0.,0.,1.04);
    const FVector Desired=Pos+Orbit.RotateVector(FVector(-6.28-.61*Fast,.0,2.44+Bounce+.11*Fast));
    const FVector Direction=(Desired-Pivot).GetSafeNormal();
    double NewReach=(Desired-Pivot).Size();
    // Only high objects retract the boom. A kerb shouldn't collapse a shot.
    for(const auto& B:C.Obstacles){
        const auto To=B.Center-FVector2D(Pivot);
        if(To.SizeSquared()>FMath::Square(8.+B.Extent.Size()))continue;
        const FVector2D LocalY=Across(B.Axis);
        double Min=.0,Max=NewReach;
        auto Clip=[&](FVector2D T,double Span){
            const double D=T|FVector2D(Direction),U=T|To;
            if(FMath::Abs(D)<.0001)return FMath::Abs(U)<Span;
            const double StartD=U/D-Span/FMath::Abs(D);
            Min=FMath::Max(Min,StartD);Max=FMath::Min(Max,StartD+2.*Span/FMath::Abs(D));
            return Min<Max;
        };
        if(Clip(B.Axis,B.Extent.X+.147)&&Clip(LocalY,B.Extent.Y+.147)&&Min>1.73)
            NewReach=FMath::Min(NewReach,FMath::Max(2.77,Min-.17));
    }
    CamReach=FMath::Min(NewReach,FMath::Lerp(CamReach,NewReach,Follow(6.7,Dt)));
    C.Eye=Pivot+Direction*CamReach;
    C.Eye.Z=FMath::Max(C.Eye.Z,Pos.Z+1.235);
    const FVector Look=Pos+Orbit.RotateVector(FVector(3.44+.47*Fast,.0,1.055));
    C.Aim=(Look-C.Eye).Rotation();
    C.Aim.Roll=FMath::Clamp(R.Roll*.19+M.Roll*.151,-1.45,1.45);
    C.Fov=float(72.6+8.7*Fast);
}
} // namespace Cedar

