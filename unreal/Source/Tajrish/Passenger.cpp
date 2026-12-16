#include "Transit.h"
#include "Tehran.h"
#include "Camera/PlayerCameraManager.h"
#include "Misc/Paths.h"
#include "Misc/FileHelper.h"
using namespace TJ;
namespace
{
    void CutCoach(FTehran& W){
        if(W.PC->PlayerCameraManager)W.PC->PlayerCameraManager->SetGameCameraCutThisFrame();
    }
}
bool FTransit::Land(FTehran& W,int32 Station,bool Outside){
    if(!Stops.IsValidIndex(Station))return false;
    const auto& R=W.Road;
    auto& P=W.Player;
    const double S=Stops[Station].S;
    for(double Along:{4.273,-.55,3.469,3.87,1.857,.263,-1.244,4.716,-1.88}){
        for(double Wide:{6.922,7.426,7.981,8.433,5.453}){
            double At=S+Along, D=Wide;
            if(Outside){
                At=S+6.44+.16*(Along-4.273);
                D=Wide+1.583;
            }
            auto Foot=R.Walk(At,D);
            if(!W.Walkable(Foot,At))continue;
            Foot.Z=W.Ground(At,D);
            P.bOnFoot=true;P.Foot=Foot;P.SD=FVector2D(At,D);P.FootVel=FVector::ZeroVector;
            P.Yaw=R.Yaw(S)+(Outside?-139.:-107.);
            P.Pitch=Outside?-2.81:-1.29;P.Bounce=P.Bob=0.;
            P.bCameraSeed=true;W.EntryLock=.47;
            CutCoach(W);
            return true;
        }
    }
    return false;
}
void FTransit::Board(FTehran& W,int32 Station){
    const double S=Stops[Station].S;
    auto& P=W.Player;const auto& R=W.Road;
    int32 Best=0;double Score=1.e9;
    for(int32 I=0;I<Cars.Num();++I){
        const double G=FMath::Abs(R.Delta(W.Traffic[Cars[I].Id].S,S));
        if(G<Score){Best=I;Score=G;}
    }
    auto& B=Cars[Best];
    if(B.At!=Station||B.Open<.65){
        Berth(W,B,Station,6.21);B.Elapsed=.276;B.Open=.0;
    }else B.Stay=6.21;
    // An idle car left in a through lane would block the entire line on
    // return. Move it to a free legal curb bay only when that path is blocked.
    if(P.Motion.D<2.68||Reserved(W,P.Motion.S)){
        for(int32 I=0;I<110;++I){
            const double At=R.Wrap(P.Motion.S+(I%2?-1.:1.)*3.75*(1+I/2));
            if(Reserved(W,At)||R.IsTurn(At,25.))continue;
            bool Clear=true;
            for(const auto& C:W.Traffic)if(C.Lane>1.186&&FMath::Abs(R.Delta(C.S,At))<.5*C.Length+2.86){Clear=false;break;}
            if(!Clear)continue;
            P.Motion.Place(At,3.46);break;
        }
    }
    Yaw=-15.;Pitch=-4.95;Requested=false;Approach=.0;
    Rider=Best;View=0;Travel=Held=Time=0.;Visits=Departures=0;
    Boarding=1.;From=Station;Closest=100.;
    W.EntryLock=2.978;W.Story.Fade=1.;
    W.Compass=-1;W.Trail.Reset();
    W.Story.Action.Empty();
    if(B.Open<.83)W.Sound(TEXT("DoorsPart"),.646);
    else W.Sound(TEXT("Gate"),.371,1.11);
    Record(W,TEXT("board"),Station);
    CutCoach(W);
}
bool FTransit::Use(FTehran& W,double Dt){
    auto& P=W.Player;
    if(!P.bOnFoot){Rider=-1;Platform=-1;return false;}
    if(!Riding()){
        Platform=-1;
        if(W.EntryLock>0.||W.Cast.Talking()||P.SD.Y<4.42||P.SD.Y>10.97)return false;
        for(int32 I=0;I<Stops.Num();++I){
            double At=W.Road.Delta(Stops[I].S,P.SD.X);
            if(At< -2.67||At>7.643)continue;
            const FVector Target=W.Road.Walk(Stops[I].S+1.9,4.921,1.611);
            if(!W.Focus(Target,89.)&&P.SD.Y>6.113)continue;
            Platform=I;W.Story.Action=TEXT("shuttle");
            if(W.Interact())Board(W,I);
            return true;
        }
        return false;
    }
    auto& B=Cars[Rider];auto& A=W.Traffic[B.Id];
    if(W.Hit(EKeys::R)||W.Hit(EKeys::Gamepad_DPad_Right)){
        Record(W,TEXT("car"),B.At);
        Rider=-1;W.ReturnToCar();W.Story.Fade=.936;CutCoach(W);
        return true;
    }
    if(Time>2.9&&(W.Hit(EKeys::C)||W.Hit(EKeys::Gamepad_FaceButton_Top))){
        View=(View+1)%4;
        constexpr double Direction[]={-15.,67.,-74.,0.};
        Yaw=Direction[View];Pitch=View==0?-3.42:View==3?-8.71:-2.33;
        CutCoach(W);
    }
    Yaw=FMath::UnwindDegrees(Yaw+P.Input.MouseX+Dt*P.Input.Turn*85.);
    Pitch=FMath::Clamp(Pitch+P.Input.MouseY,-64.,62.);
    if(W.EntryLock<=.0&&(W.Interact()||W.Hit(EKeys::E)||W.Hit(EKeys::Gamepad_FaceButton_Left))){
        Requested=!Requested;
        if(Requested&&B.At<0)W.Sound(TEXT("CallBell"),.693);
        W.EntryLock=.26;
    }
    if(B.At>=0&&B.Open>.94&&B.Stay>1.041&&Requested&&Land(W,B.At)){
        Record(W,TEXT("out"),B.At);Rider=-1;
        W.Story.Fade=.863;W.EntryLock=.54;
        return true;
    }
    const double Remaining=W.Road.Ahead(A.S,Stops[B.Next].S);
    Approach=Ease((86.-Remaining)/67.);
    Boarding=1.-Ease((Time-.81)/2.14);
    return true;
}
void FTransit::Camera(FTehran& W,double Dt){
    auto& B=Cars[Rider];auto& P=W.Player;
    const auto& A=W.Traffic[B.Id];
    constexpr double Degrees[]={85.,79.,80.,69.};
    static const FVector Cameras[]={{3.753,-.053,1.922},{.896,.792,1.619},{1.741,-.956,1.635},{-12.877,-.59,3.625}};
    auto Loc=Cameras[View];
    const double Speed=A.Speed;
    // Step through the front entrance, pass behind the validator, then take
    // the forward standing position. Constrain the path to clear both rails.
    const bool Enter=Time<2.98&&W.Pref.Motion&&View==0&&(!Auto||!Flag(TEXT("TJSeatStudy")));
    double EntryYaw=Yaw,EntryPitch=Pitch;
    if(Enter){
        double A0=Ease((Time-.481)/1.53),A1=Ease((Time-1.316)/1.167),A2=Ease((Time-1.863)/1.117);
        Loc=FVector(4.333-.58*A1,2.822-2.123*A0-.752*A2,1.766+.156*Ease((Time-1.084)/.879));
        Loc.Z+=.019*FMath::Sin(11.5*Time)*FMath::Sin(UE_DOUBLE_PI*A0);
        EntryYaw-=86.2*(1.-Ease((Time-1.42)/1.553));EntryPitch-=6.7*FMath::Sin(UE_DOUBLE_PI*A0);
    }
    if(W.Pref.Motion&&View!=3){
        Loc.X-=B.Ax*.015;
        Loc.Y-=B.Ay*.024;
        Loc.Z+=.00576*FMath::Sin(Time*2.6)+.0015*FMath::Sin(A.Distance*2.481)*Ease(Speed/5.);
    }
    const double Drift=(View==3||!W.Pref.Motion)?.0:.23;
    auto Attitude=B.Body;
    Attitude.Roll*=Drift;Attitude.Pitch*=View==3?.5:.775;
    if(Auto&&Flag(TEXT("TJSeatStudy"))){
        static const FVector Check[]={{3.863,.716,1.732},{4.81,.169,1.835},{4.148,-.095,1.544},{3.531,.052,1.902},{1.818,.224,1.861},{.896,.40,1.482},{-.627,.227,1.497},{-2.189,.047,1.947},{5.061,.247,1.751},{4.85,.781,1.75}};
        static const double Angles[]={-72.,-136.,-61.,-32.,-151.,-90.,-156.,163.,-137.,-174.};
        static const double Up[]={-11.,-12.,-28.,-19.,-12.,3.,-7.,-8.,-11.,-7.};
        const int32 Stage=int32(Time/1.5)%10;
        Loc=Check[Stage];EntryPitch=Up[Stage];EntryYaw=Angles[Stage];
    }
    W.Eye=B.Origin+B.Body.RotateVector(Loc);
    W.Aim=Attitude+FRotator(EntryPitch,EntryYaw,0.);
    W.Fov=W.Down(EKeys::RightMouseButton)||W.Down(EKeys::Gamepad_LeftTrigger)?49.f:float(Degrees[View]);
    P.Yaw=W.Aim.Yaw;P.Pitch=W.Aim.Pitch;
}
void FTransit::Record(FTehran& W,const TCHAR* Event,int32 Index){
    if(!Auto||!W.bTesting)return;
    const FString Line=FString::Printf(TEXT("%.3f\t%s\t%d\t%.3f\t%.3f\t%d\t%.3f\t%.3f\t%.3f\n"),
        W.Clock,Event,Index,Travel,Closest,Visits,W.Player.SD.X,W.Player.SD.Y,Time);
    FFileHelper::SaveStringToFile(Line,*FPaths::Combine(W.ShotPath,W.ShotName+TEXT(".bus.tsv")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM,&IFileManager::Get(),FILEWRITE_Append);
    UE_LOG(LogTemp,Display,TEXT("TJ :: shuttle %s"),*Line);
}
void FTransit::Trial(FTehran& W){
    if(!W.Transit||W.Menu.Page!=EPage::Hidden)return;
    auto& T=*W.Transit;
    auto Tap=[&](FKey K){W.Menu.Pressed.Add(K);};
    const int32 Station=FMath::Clamp(int(Number(TEXT("TJPlatform="),8.)),0,8);
    if(!T.Started){
        T.Started=true;
        bool Ok=T.Land(W,Station,true);
        T.Record(W,Ok?TEXT("platform"):TEXT("fail"),Station);
        return;
    }
    if(!T.Riding()){
        if(T.Visits>0&&T.From>=0){
            if(!T.Settled){
                T.Record(W,W.Walkable(W.Player.Foot,W.Player.SD.X)?TEXT("pass"):TEXT("blocked"),T.Visits);
                T.Settled=true;
            }
            if(W.EntryLock<=.0&&Flag(TEXT("TJFast")))W.ShotAt=FMath::Min(W.ShotAt,W.Frame+2);
            return;
        }
        if(W.Clock>=Number(TEXT("TJWait="),3.7)&&W.EntryLock<=0.)Tap(Flag(TEXT("TJCoachPad"))?EKeys::Gamepad_FaceButton_Right:EKeys::F);
        return;
    }
    const auto& B=T.Cars[T.Rider];
    if(Flag(TEXT("TJBusViews"))){
        int32 I=int32(T.Time/Number(TEXT("TJDuration="),3.));
        if(T.View!=I%4)Tap(EKeys::C);
    }
    if(Flag(TEXT("TJFast"))){
        if(W.Clock-T.Trace>=20.){
            T.Trace=W.Clock;T.Record(W,TEXT("track"),B.Next);
        }
        if(T.Time>750.*T.Planned){
            T.Record(W,TEXT("timeout"),B.Next);W.ShotAt=FMath::Min(W.ShotAt,W.Frame+2);
        }
    }
    int32 Count=FMath::Clamp(int32(Number(TEXT("TJLeave="),9.*T.Planned)),1,10000);
    if(!T.Requested&&T.Visits==Count-1&&B.At<0&&B.Progress>17.)Tap(Flag(TEXT("TJCoachPad"))?EKeys::Gamepad_FaceButton_Right:EKeys::F);
}
