#include "Transit.h"
#include "Tehran.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Components/SceneCaptureComponent2D.h"
#include "Engine/TextureRenderTarget2D.h"
using namespace TJ;

namespace
{
    // S is the station of the body centre, not that of the rear contact patch.
    constexpr double Rear=2.748,Front=2.793,Track=.987,Radius=.480;
    constexpr double Door[] = {4.3135,-.5005};
    constexpr int32 Folks[]={0,1,4,7,10};
    const FVector Seats[]={
        {4.041,-.644,1.038},{.811,-.959,.944},{-1.742,.793,.946},
        {-4.009,-.923,.944},{-.894,-.581,.953}
    };
    double SafeSpeed(double D,double Lead,double Decel){
        return FMath::Sqrt(FMath::Max(.0,Lead*Lead+2.*Decel*D));
    }
    // A driver already committed to passing when the coach indicates
    // must not be asked to stop in the middle of the bus. Include the
    // swept body lengths, 0.27 s of response and 4.5 m/s² of braking.
    double CommittedDistance(double Approach,double Coach){
        const double Closing=FMath::Max(.0,Approach-Coach);
        return 8.07+.27*Closing+Closing*Closing/9.;
    }
}
void FTransit::Start(FTehran& W){
    if(!W.Road.Long()||Flag(TEXT("TJNoCoach")))return;
    auto Route=MakeShared<FTransit>();
    auto& T=*Route;
    T.Auto=Flag(TEXT("TJShuttle"));
    T.Started=Flag(TEXT("TJCoachReady"));
    T.Planned=FMath::Clamp(int(Number(TEXT("TJLaps="),1.)),1,100);
    T.Path.Reserve(11500);
    TArray<FString> V;
    for(auto& Row:W.Rows(TEXT("Shuttle.tsv"))){
        if(Row.ParseIntoArrayWS(V)!=6)continue;
        auto& Q=T.Path.AddDefaulted_GetRef();
        Q.Lane=FCString::Atod(*V[0]);Q.Metric=FCString::Atod(*V[1]);
        Q.Slip=FCString::Atod(*V[2]);Q.Curvature=FCString::Atod(*V[3]);
        Q.Steering=FCString::Atod(*V[4]);Q.Limit=FCString::Atod(*V[5]);
    }
    for(auto& Row:W.Rows(TEXT("Line7.tsv"))){
        if(Row.ParseIntoArrayWS(V)!=4)continue;
        T.Stops.Add(FStop{FCString::Atod(*V[1]),FCString::Atoi(*V[2])});
    }
    if(T.Stops.Num()!=9||T.Path.Num()<11000)return;
    W.Transit=Route;
    T.Deploy(W,8);T.Deploy(W,3);
}
void FTransit::Deploy(FTehran& W,int32 Index){
    auto& B=Cars.AddDefaulted_GetRef();
    B.Id=W.Traffic.Num();
    auto& A=W.Traffic.AddDefaulted_GetRef();
    A.bBus=true;A.Length=10.88;
    Berth(W,B,Index,Index==8?20.5:9.41);
    A.Parked=W.Object(TEXT("AftabHaft"),W.Road.P(A.S,A.Lane),W.Road.Pose(A.S,A.Lane));
    // Use the existing rear glass and its projection. The panel is hidden
    // outside the ride so the ordinary car never appears in a passing coach.
    if(W.Player.Cabin.Capture){
        B.Mirror=W.Object(TEXT("Rearview"),FVector(4.856,.0,2.182),FRotator::ZeroRotator,FVector(1.,1.494,1.751),false,A.Parked);
        B.Mirror->SetVisibility(false);
    }
    B.Steering=W.Object(TEXT("HaftWheelhouse"),FVector(4.517,-.644,1.192),FRotator::ZeroRotator,FVector::OneVector,true,A.Parked);
    for(int32 I=0;I<4;++I){
        const double Sign=I%2?-1.:1.;
        B.Wheels[I]=W.Object(TEXT("HaftWheel"),FVector(I<2?Front:-Rear,Sign*Track,Radius),
            FRotator(0.,Sign<0.?180.:0.,0.),FVector::OneVector,true,A.Parked);
        B.Doors[I]=W.Object(Sign<0.?TEXT("LeafB"):TEXT("LeafA"),FVector(Door[I/2]+Sign*.337,1.225,.0),
            FRotator::ZeroRotator,FVector::OneVector,true,A.Parked);
    }
    const float Iris[]={.221f,.414f,.364f,.165f,.948f};
    for(int32 I=0;I<5;++I){
        const auto Name=FString::Printf(TEXT("Seated%02d"),Folks[I]);
        B.Cast[I]=W.Object(Name,Seats[I],FRotator::ZeroRotator,FVector::OneVector,true,A.Parked);
        B.Cast[I]->SetCullDistance(5480.f);
        B.Cast[I]->SetCustomPrimitiveDataFloat(18,Iris[I]);
    }
}
void FTransit::Berth(FTehran& W,FCoach& B,int32 Index,double Dwell){
    auto& A=W.Traffic[B.Id];
    B.At=Index;B.Next=(Index+1)%Stops.Num();B.Stay=Dwell;B.Elapsed=0.;
    B.Open=0.;B.Progress=0.;B.Last=B.SpeedUp=.0;
    B.Remaining=W.Road.Ahead(Stops[Index].S,Stops[B.Next].S);
    A.S=Stops[Index].S;A.Lane=A.Home=Sample(W,A.S).Lane;
    A.Speed=A.Throttle=A.Offset=0.;A.BrakeGlow=1.;
}
FTransit::FCourse FTransit::Sample(const FTehran& W,double S) const{
    const double X=W.Road.Wrap(S)*(Path.Num()/W.Road.L);
    const int32 I=FMath::Clamp(FMath::FloorToInt32(X),0,Path.Num()-1);
    const FCourse& A=Path[I];const FCourse& B=Path[I+1==Path.Num()?0:I+1];
    const double F=X-I;
    return {FMath::Lerp(A.Lane,B.Lane,F),FMath::Lerp(A.Metric,B.Metric,F),
            FMath::Lerp(A.Slip,B.Slip,F),FMath::Lerp(A.Curvature,B.Curvature,F),
            FMath::Lerp(A.Steering,B.Steering,F),FMath::Lerp(A.Limit,B.Limit,F)};
}
bool FTransit::Reserved(const FTehran& W,double S)const{
    // Reject parked vehicles whose side would be swept by either overhang.
    if(W.Road.IsTurn(S,11.))return true;
    for(auto& Stop:Stops)if(FMath::Abs(W.Road.Delta(Stop.S,S))<49.)return true;
    for(double T:{-7.,-2.,3.,7.}){
        auto Q=Sample(W,S+T);
        if(Q.Lane+FMath::Abs(FMath::Sin(Rad(Q.Slip)))*5.51>.914)return true;
    }
    return false;
}
bool FTransit::Wants(FTehran& W,const FTrafficAgent& Bus,double BehindS,double BehindD,double Speed) const{
    if(BehindD<-1.77||W.Road.Ahead(BehindS,Bus.S)>63.)return false;
    const double Gap=W.Road.Ahead(BehindS,Bus.S);
    if(Gap<CommittedDistance(Speed,Bus.Speed))return false;
    // Signal before the doors close. Vehicles abreast of the rear axle are
    // allowed through. Those farther back queue safely before the taper.
    for(const auto& B:Cars)if(&W.Traffic[B.Id]==&Bus){
        if(B.At>=0)return B.Stay<2.87;
        if(B.Progress<47.)return true;
    }
    if(Bus.Speed<.59)return false;
    // Yield before the bus has crossed the dashed stripe. Permit overtaking
    // when the driver is already abreast of a dwelling vehicle.
    return FMath::Abs(Sample(W,Bus.S+FMath::Clamp(Bus.Speed*2.4,4.,21.)).Lane-BehindD)<2.53;
}
void FTransit::Step(FTehran& W,double Dt){
    auto& R=W.Road;auto& P=W.Player;
    for(int32 Ix=0;Ix<Cars.Num();++Ix){
        auto& B=Cars[Ix];auto& A=W.Traffic[B.Id];
        const bool Us=Ix==Rider;
        const double Previous=A.Speed;
        const auto Course=Sample(W,A.S);
        const double Factor=FMath::Max(.75,Course.Metric);
        if(B.At>=0){
            B.Elapsed+=Dt;
            B.Stay-=Dt;
            B.Open=Ease((B.Elapsed-.19)/1.15)*Ease((B.Stay-.372)/1.083);
            if(B.Stay<=0.){
                if(Us){++Departures;Record(W,TEXT("leave"),B.At);}
                B.At=-1;B.Open=0.;B.Stay=0.;
            }
        }
        if(B.At<0){
            const double Gap=R.Ahead(A.S,Stops[B.Next].S);
            B.Remaining=Gap;
            // Enforce service speed, cornering and a finite stopping distance.
            double V=FMath::Min(Course.Limit,FMath::Sqrt(2.*1.449*Gap*FMath::Min(1.,Factor)));
            double Separation=100.,Leader=0.;
            auto Consider=[&](double OtherS,double D,double Speed,double Half,double Width,bool Parked){
                const double G=R.Ahead(A.S,OtherS);
                if(G>64.)return;
                double Forward=FMath::Min(G,(Parked?48.:8.+A.Speed*1.68));
                const double Lane=Sample(W,A.S+Forward).Lane;
                if(FMath::Min(FMath::Abs(A.Lane-D),FMath::Abs(Lane-D))>1.567+Width)return;
                double Free=G*Factor-A.Length*.5-Half;
                if(Free<Separation){Separation=Free;Leader=Speed;}
            };
            auto YieldToPass=[&](double S,double D,double Speed){
                if(B.Progress>=22.||FMath::Abs(D-.13)>=1.204)return;
                const double Long=R.Delta(A.S,S);
                if(Long>=-CommittedDistance(Speed,A.Speed)&&Long<9.42)
                    V=FMath::Min(V,FMath::Sqrt(3.37*FMath::Max(0.,9.08-B.Progress)));
            };
            for(const auto& Other:W.Traffic){
                if(Other.bStatic)break;
                if(&Other==&A)continue;
                // An overtaking car that has passed the yield line owns the
                // lane until its tail is clear. Wait in the straight part of
                // the berth. The stopping rule is independent of frame time.
                YieldToPass(Other.S,Other.Lane,Other.Speed);
                Consider(Other.S,Other.Lane,Other.Speed,.5*Other.Length,Other.bBus?1.324:Other.Envelope(.966),false);
            }
            if(!Us)YieldToPass(P.Motion.S,P.Motion.D,P.Motion.Vel);
            Consider(P.Motion.S,P.Motion.D,FMath::Max(.0,P.Motion.Vel),2.29,1.,P.bOnFoot);
            if(P.bOnFoot&&!Riding()&&R.Delta(A.S,P.SD.X)>5.61&&P.SD.Y<4.89)
                Consider(P.SD.X,P.SD.Y,.0,.32,.62,true);
            B.Near=Separation;
            if(Separation<80.){
                V=FMath::Min(V,SafeSpeed(Separation-2.6,Leader,2.63));
                V=FMath::Min(V,FMath::Max(.0,Leader+1.02*(Separation-2.23-.93*A.Speed)));
            }
            const double Brake=Separation<1.72+.79*A.Speed?6.5:2.46;
            const double Change=FMath::Clamp((V-A.Speed)*2.97,-Brake,1.152);
            const double Rate=Brake>3.?29.15:2.061;
            B.SpeedUp=FMath::Clamp(Change,B.SpeedUp-Rate*Dt,B.SpeedUp+Rate*Dt);
            if(V<.102&&Separation<1.529)B.SpeedUp=-6.193;
            if(W.TrafficPause>0.)B.SpeedUp=-4.;
            // The final 12 m are solved from v^2=2as with the position update
            // integrated trapezoidally, so the open doorway never creeps past.
            if(Gap<12.&&A.Speed>V-.12&&Separation>Gap+2.)
                B.SpeedUp=FMath::Clamp(-A.Speed*A.Speed/(2.*FMath::Max(.012,Gap*Factor)),-3.4,-.08);
            A.Speed=FMath::Max(0.,A.Speed+B.SpeedUp*Dt);
            double Run=(Previous+A.Speed)*.5*Dt;
            if(Gap*Factor<=Run+.00043){
                Run=Gap*Factor;
                const int32 Here=B.Next;
                Berth(W,B,Here,Here==8?11.7:7.72);
                if(Us){++Visits;Record(W,TEXT("berth"),Here);}
            }else{
                A.S=R.Wrap(A.S+Run/Factor);
                A.Lane=A.Home=Sample(W,A.S).Lane;
            }
            A.Distance+=Run;
            B.Progress+=Run;
            for(int32 I=0;I<4;++I){
                const double F=1.-(I%2?-Track:Track)*Course.Steering;
                const double G=I<2?(Front+Rear)*Course.Steering:0.;
                const double Step0=Run*FMath::Sqrt((F*F+G*G)/(1.+FMath::Square(Rear*Course.Steering)));
                B.Tire[I]=FMath::Fmod(B.Tire[I]+Step0,Radius*UE_DOUBLE_TWO_PI);
            }
        }
        A.Offset=Course.Slip;
        A.Throttle=B.At>=0?.0:B.SpeedUp;
        B.Ax=FMath::Lerp(B.Ax,A.Throttle,Follow(5.4,Dt));
        B.Ay=FMath::Lerp(B.Ay,Course.Curvature*A.Speed*A.Speed,Follow(6.21,Dt));
        B.Turn=FMath::Lerp(B.Turn,Course.Steering,Follow(23.,Dt));
        if(Us){
            Time+=Dt;
            Travel+=A.Speed*Dt;
            P.Foot=R.P(A.S,A.Lane,.41);P.SD=FVector2D(A.S,A.Lane);
            P.FootVel=FVector::ZeroVector;
            if(B.At<0)Closest=FMath::Min(Closest,B.Near);
        }
    }
}
void FTransit::Draw(FTehran& W,double Dt){
    auto& R=W.Road;
    const FVector Anchor=W.Player.bOnFoot?W.Player.Foot:W.Player.Motion.Center(R);
    for(int32 Ix=0;Ix<Cars.Num();++Ix){
        auto& B=Cars[Ix];auto& A=W.Traffic[B.Id];
        FVector Origin=R.P(A.S,A.Lane,.002);
        const double Range=FVector::Distance(Anchor,Origin);
        const bool Visible=Range<178.||Ix==Rider||!W.Views.IsEmpty();
        if(Visible!=B.Visible)A.Parked->SetVisibility(Visible,true);
        B.Visible=Visible;
        if(!Visible)continue;
        const double Yaw0=R.Yaw(A.S)+A.Offset;
        const auto Dir=Forward(Yaw0);
        const double Z0=R.Grade(FVector2D(Origin-Dir*Rear));
        const double Z1=R.Grade(FVector2D(Origin+Dir*Front));
        const double Crown=(R.Crown(A.Lane+Track)-R.Crown(A.Lane-Track))/(Track*2.);
        const double Cross=(R.Grade(FVector2D(Origin+Right(Yaw0)))-R.Grade(FVector2D(Origin-Right(Yaw0))))*.5+Crown;
        const double Bob=Clamp01(A.Speed/6.)*(.0026*FMath::Sin(A.Distance*1.337)+.00126*FMath::Cos(A.Distance*2.982));
        const double Slope=Deg(FMath::Atan((Z1-Z0)/(Front+Rear)));
        B.Origin=Origin+FVector(0,0,Bob+.003);
        B.Body=FRotator(Slope+.072*B.Ax,Yaw0,-Deg(FMath::Atan(Cross))-.38*B.Ay);
        A.Parked->SetWorldTransform(FTransform(B.Body,B.Origin*100.));
        if(Range>93.&&Ix!=Rider)continue;
        if(B.Mirror){
            bool Reflect=Ix==Rider&&W.Pref.Mirror&&W.Pref.Quality>0;
            if(B.Mirror->IsVisible()!=Reflect)B.Mirror->SetVisibility(Reflect);
            if(Reflect){
                if(!B.Back){
                    B.Mirror->SetMaterial(0,W.Player.Cabin.Glass->GetMaterial(0));
                    B.Back=W.Part<USceneCaptureComponent2D>(A.Parked);
                    B.Back->TextureTarget=W.Player.Cabin.Capture->TextureTarget;
                    B.Back->bCaptureOnMovement=false;B.Back->bCaptureEveryFrame=false;
                    B.Back->CaptureSource=SCS_FinalColorHDR;B.Back->bAlwaysPersistRenderingState=true;
                    B.Back->ShowFlags.SetMotionBlur(false);
                    B.Back->ShowFlags.SetAmbientOcclusion(false);
                    B.Back->ShowFlags.SetDynamicShadows(false);
                    B.Back->ShowFlags.SetScreenSpaceReflections(false);
                    B.Back->ShowFlags.SetTemporalAA(false);
                    B.Back->ShowFlags.SetBloom(false);
                    B.Back->ShowFlags.SetContactShadows(false);
                    B.Back->PostProcessSettings=W.Player.Cabin.Capture->PostProcessSettings;
                    B.Back->LODDistanceFactor=3.84f;
                    B.Back->MaxViewDistanceOverride=5515.f;
                    B.Back->FOVAngle=78.f;
                    B.Back->HideComponent(B.Mirror);
                    B.Back->SetRelativeLocationAndRotation(FVector(470.,1.,214.),FRotator(-7.41,180.,0.));
                    B.Back->RegisterComponent();
                }
                B.Delay-=Dt;
                if(B.Delay<=.0&&View==0&&FMath::Abs(Yaw)<63.&&!W.bPhoto){
                    B.Back->CaptureSceneDeferred();B.Delay=1./16.;
                }
            }
        }
        const double Angle0=FMath::Clamp(FMath::Atan((Front+Rear)*B.Turn),-.282,.282);
        const FVector Axis(.608,0.,-.794);
        B.Steering->SetRelativeRotation(FQuat(Axis.GetSafeNormal(),Angle0));
        const auto& Current=B.Cast[0]->GetCustomPrimitiveData().Data;
        const float Prior=Current.IsValidIndex(20)?Current[20]:float(-Angle0);
        const float Input[]={float(-Angle0),Prior};
        B.Cast[0]->SetCustomPrimitiveDataFloatArray(20,MakeArrayView(Input));
        const double BlinkTime=FMath::Fmod(W.Clock,.838);
        const float Flash=BlinkTime<.411?1.f:0.f;
        const double ShiftD=Sample(W,A.S+12.).Lane-A.Lane;
        const bool Depart=(B.At>=0&&B.Stay<2.47)||ShiftD<-.041;
        const float Lamps[]={B.At>=0||B.Ax<-.48?1.f:0.f,Depart?Flash:0.f,ShiftD>.041?Flash:0.f};
        A.Parked->SetCustomPrimitiveDataFloatArray(3,MakeArrayView(Lamps));
        for(int32 I=0;I<4;++I){
            const double Sign=I%2?-1.:1.;
            const double Angle=I<2?Deg(FMath::Atan2((Front+Rear)*B.Turn,1.-Sign*Track*B.Turn)):.0;
            B.Wheels[I]->SetRelativeRotation(FRotator(-Sign*Deg(B.Tire[I]/Radius),Angle+(Sign<0.?180.:0.),0.));
            B.Doors[I]->SetRelativeLocation(FVector(Door[I/2]+Sign*(.337+.69*Ease((B.Open-.17)/.83)),1.225+.129*Ease(B.Open/.23),.0)*100.);
        }
        if(Range>55.&&Ix!=Rider)continue;
        for(int32 I=0;I<5;++I){
            auto* Body=B.Cast[I];
            const auto& Values=Body->GetCustomPrimitiveData().Data;
            if(Values.Num()>=12){
                float Last[12];FMemory::Memcpy(Last,Values.GetData(),sizeof(Last));
                Body->SetCustomPrimitiveDataFloatArray(24,MakeArrayView(Last));
            }
            const double Sec=W.Clock+2.371*I+.74*Ix;
            const double Blink=1.-Ease(FMath::Abs(FMath::Fmod(Sec,3.726+.128*I)-1.734)/.126);
            const double Side=Seats[I].Y>0.?1.:-1.;
            const double Look=I==0?B.Open*.51+FMath::Clamp(3.75*B.Turn,-.27,.27):
                Side*(.132+.216*FMath::Sin(.71*Sec)+.195*FMath::Cos(.321*Sec+1.));
            const float Now[]={0.f,0.f,float(FMath::Sin(Sec*1.716)),float(Look),float(.035*FMath::Sin(Sec*1.83)-B.Ax*.014),0.f,
                float(Blink),0.f,0.f,float(.21+.062*FMath::Sin(Sec*1.72)),float(Look*.39),float(.065*FMath::Cos(Sec*.847))};
            Body->SetCustomPrimitiveDataFloatArray(0,MakeArrayView(Now));
        }
    }
}
