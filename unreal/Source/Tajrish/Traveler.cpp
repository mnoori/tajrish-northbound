#include "Tehran.h"
#include "Local.h"
#include "InputCoreTypes.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Transit.h"
#include "Chenar.h"
using namespace TJ;
void FTehran::Input(double Dt){
    FTraveler& P=Player;
    P.Input={};
    EntryLock=FMath::Max(0.,EntryLock-Dt);
    auto& J=Story;
    if(J.bMovie||J.bChoice||J.Main()||J.Finish()||J.Beat==EBeat::Mirror){
        P.Input.Parking=true;
        return;
    }
    if(J.Free()&&Hit(EKeys::H)){
        Menu.bShow=!Menu.bShow;
        if(!Menu.bShow&&StreetTalk)StreetTalk->Part(*this,true);
    }
    const bool Sedan=Street.IsActive(*this);
    if(J.Free()&&!P.Bike.Active){
        const int Key=Hit(EKeys::Period)?1:Hit(EKeys::Comma)?-1:0;
        if(Key||Hit(EKeys::N)){
            TJ::RadioStep(*this,Key);
            Street.LastRadio=Clock;
            Save();
        }
        if(Sedan&&!P.bOnFoot&&Hit(EKeys::F2))Street.Recover(*this,true);
        if(Sedan&&Road.Survey&&!P.bOnFoot){
            if(Hit(EKeys::F3))Street.Recover(*this,false,Road.ParkwaySouth-152.);
            if(Hit(EKeys::F4))Street.Recover(*this,false,Road.Vanak-186.);
            if(Hit(EKeys::F5))Street.Recover(*this,false,Road.ParkwayNorth-163.);
            if(Hit(EKeys::F6))Street.Recover(*this,false,FJourney::Launch);
        }
    }
    if(Hit(EKeys::C)||Hit(EKeys::Gamepad_FaceButton_Top)){
        if(!P.bOnFoot){
            P.Lens=(P.Lens+1)%3;P.bCameraSeed=true;P.Yaw=0;P.Pitch=0;
            if(!J.Test()&&!P.Bike.Active){Pref.Lens=P.Lens;Save();}
        }
    }
    const bool Stay=Market.Busy()||Book.Busy()||J.Beat==EBeat::Scan||J.Sprint()||(Transit&&Transit->Riding());
    if(!Stay&&(Hit(EKeys::E)||Hit(EKeys::Gamepad_FaceButton_Left)))SwitchMode();
    if(!Stay&&(Hit(EKeys::R)||Hit(EKeys::Gamepad_DPad_Right))){
        if(P.bOnFoot)ReturnToCar();
        else if(Sedan)Street.Recover(*this);
        else if(!J.Contact()){
            P.Motion.Steer=P.Motion.Psi=0.;P.Motion.GuidedD=0.;P.bGuided=true;
            P.Yaw=P.Pitch=0.;P.bPullOver=false;
            if(FMath::Abs(P.Motion.Vel)<.34){
                bool Clear=true;
                for(auto& T:Traffic)if(FMath::Abs(Road.Delta(T.S,P.Motion.S))<4.9&&FMath::Abs(T.Lane)<1.96)Clear=false;
                if(Clear)P.Motion.D=0.;
            }
        }
    }
    if((Hit(EKeys::G)||Hit(EKeys::Gamepad_DPad_Left))&&!P.bOnFoot){
        P.bGuided=!P.bGuided;
        if(!J.Test()&&!Sedan){Pref.Guide=P.bGuided;Save();}
    }
    if((Hit(EKeys::B)||Hit(EKeys::Gamepad_LeftShoulder))&&!P.bOnFoot&&!J.Sprint()&&!J.Contact()){
        bAuto=!bAuto;
        if(bAuto){P.bGuided=true;P.Motion.GuidedD=0.;}
        else if(Sedan)P.bGuided=false;
    }
    float X=0,Y=0;
    PC->GetInputMouseDelta(X,Y);
    FDriveInput& I=P.Input;
    if(bTesting)X=Y=0;
    const auto Axis=[&](FKey A){
        const double v=PC->GetInputAnalogKeyState(A);
        return FMath::Sign(v)*Clamp01((FMath::Abs(v)-.16)/.84);
    };
    I.LookX=Axis(EKeys::Gamepad_RightX);
    I.LookY=Axis(EKeys::Gamepad_RightY);
    I.MouseX=X*P.Sensitivity*.124+I.LookX*127.*Dt;
    I.MouseY=Y*P.Sensitivity*.124+I.LookY*92.*Dt;
    I.Turn=FMath::Clamp(double(Down(EKeys::D)||Down(EKeys::Right))-double(Down(EKeys::A)||Down(EKeys::Left))+Axis(EKeys::Gamepad_LeftX),-1.,1.);
    I.Gas=FMath::Max(double(Down(EKeys::W)||Down(EKeys::Up)),Axis(EKeys::Gamepad_RightTriggerAxis));
    I.Brake=FMath::Max(double(Down(EKeys::S)||Down(EKeys::Down)),Axis(EKeys::Gamepad_LeftTriggerAxis));
    if(P.bOnFoot){
        I.Gas=FMath::Max(I.Gas,Axis(EKeys::Gamepad_LeftY));
        I.Brake=FMath::Max(I.Brake,-Axis(EKeys::Gamepad_LeftY));
    }
    I.Run=Down(EKeys::LeftShift)||Down(EKeys::Gamepad_LeftThumbstick);
    I.ReverseLook=Flag(TEXT("TJBack"))||Down(EKeys::V)||Down(EKeys::Gamepad_RightShoulder);
    I.Parking=Down(EKeys::SpaceBar)||Down(EKeys::Gamepad_FaceButton_Bottom);
    I.Assist=P.bGuided;
    if(Sedan&&bAuto&&(I.Brake>.05||I.Parking||FMath::Abs(I.Turn)>.09||I.Gas>.12)){bAuto=false;P.bGuided=false;}
    if(I.Brake>.05||I.Parking)bAuto=false;
    if(bAuto&&!P.bOnFoot)I.Gas=FMath::Max(I.Gas,Clamp01(((J.Story()?J.Cruise:13.5)-P.Motion.Vel)*.96));
    if(bAuto&&FMath::Abs(I.Turn)<.075)P.Motion.GuidedD=FMath::Lerp(P.Motion.GuidedD,0.,Follow(2.35,Dt));
    if(P.bPullOver){I.Gas=0.;I.Parking=true;I.Brake=1.;}
    if(Transit&&Transit->Riding())return;
    if(P.bOnFoot){
        if(Down(EKeys::RightMouseButton)||Down(EKeys::Gamepad_LeftTrigger)){
            I.MouseX*=.56;I.MouseY*=.56;
        }
        P.Yaw=FMath::UnwindDegrees(P.Yaw+I.MouseX);
        P.Pitch=FMath::Clamp(P.Pitch+I.MouseY,-82.,79.);
    }else{
        if(FMath::Abs(I.MouseX)+FMath::Abs(I.MouseY)>.025)P.AssistHold=1.18;
        else P.AssistHold-=Dt;
        P.Yaw=FMath::Clamp(P.Yaw+I.MouseX,-159.,159.);
        P.Pitch=FMath::Clamp(P.Pitch+I.MouseY,-33.,48.);
        if(P.AssistHold<=0&&!Down(EKeys::RightMouseButton)){
            P.Yaw=FMath::Lerp(P.Yaw,0.,Follow(4.8,Dt));P.Pitch=FMath::Lerp(P.Pitch,0.,Follow(4.8,Dt));
        }
    }
}
void FTehran::RoadStep(double H){
    auto& P=Player;
    StoryStep(H);
    if(Street.IsActive(*this)){
        Street.Advance(*this,H);
        if(P.bPullOver&&FMath::Abs(P.Motion.Vel)<.35)SwitchMode();
        return;
    }
    double V=CheckTraffic(H);
    if(Story.Story()&&Story.Beat==EBeat::Follow)V=FMath::Min(V,13.5);
    P.Motion.Physics(H,Road,P.Input,V,P.Bike.Active,Rain.RoadFilm);
    SeparateCars(H);
    if(P.bPullOver && FMath::Abs(P.Motion.Vel)<.35)SwitchMode();
}
void FTehran::UpdateRide(double Dt){
    auto& P=Player;
    auto& M=P.Motion;
    const FVector Pos=M.Center(Road);const auto R=M.Attitude(Road);
    P.Bike.Update(*this,Dt);
    if(P.Bike.Active){
        P.Ride.Visible(false);P.Cabin.Visible(false);
        Cast.Seat(Dt);P.bMirror=Pref.Mirror;
        return;
    }
    bool Inside=!P.bOnFoot && P.Lens==0 && !bPhoto&&Views.IsEmpty();
    P.Ride.Visible(!Inside && (P.Lens!=2||P.bOnFoot||bPhoto||!Views.IsEmpty()));
    P.Ride.Pose(Pos,R,FMath::Tan(M.Steer)/FCarMotion::Axle,M.WheelDistance,Roadbed::Circuit(Road.Long(),Road.Survey),M.Nose,M.Roll);
    P.Ride.Signals(Clock,P.bOnFoot?0.:(P.Input.Brake>.05||M.Accel<-1.25?1.:0.),P.bPullOver?1.:0.,!P.bOnFoot);
    P.Cabin.Visible(Inside);
    Cast.Seat(Dt);P.bMirror=Pref.Mirror||Story.Beat==EBeat::Mirror;
    if(Inside){
        FRotator Offset(M.Nose*.33,.0,M.Roll*.54);
        P.Cabin.bClose=Story.Beat==EBeat::Mirror;
        P.Cabin.bPassenger=Story.bLook||P.Input.ReverseLook;
        P.Cabin.bSide=Pref.Quality>0;
        P.Cabin.Detail=Pref.Quality;P.Cabin.bOccupied=Cast.bSeated;
        P.Cabin.ViewYaw=P.Yaw;
        P.Cabin.Pose(Pos,R+Offset,M.Steer,M.Vel,M.RPM,M.Accel,M.Lat,Dt,P.bMirror);
    }
}
void FTehran::Viewpoint(double Dt){
    auto& P=Player;
    auto& M=P.Motion;
    const FVector Pos=M.Center(Road);const auto R=M.Attitude(Road);
    double S=FMath::Abs(M.Vel);
    double Bounce=(FMath::Sin(M.Trip*2.33)+FMath::Sin(M.Trip*1.42)*.53+FMath::Sin(M.Trip*7.14)*.32)*.0028*Clamp01(S/7.);
    Bounce+=M.StopImpulse*.026*FMath::Sin(Clock*44.);
    if(!Pref.Motion)Bounce=0.;
    if(Transit&&Transit->Riding()){Transit->Camera(*this,Dt);return;}
    if(P.bOnFoot){
        const double BobScale=Pref.Motion?P.Bounce:0.;
        Eye=P.Foot+FVector(0,0,P.FootHeight+.026*FMath::Sin(P.Bob*2)*BobScale)+Right(P.Yaw)*(.031*FMath::Cos(P.Bob)*BobScale);
        Aim=FRotator(P.Pitch,P.Yaw,.5*BobScale*FMath::Cos(P.Bob));
        Fov=Down(EKeys::RightMouseButton)||Down(EKeys::Gamepad_LeftTrigger)?48.f:85.f;
        if(Market.Busy())MarketView();
        else if(Book.Busy())ReadingView();
        else if(Tea.Busy())TeaView();
        return;
    }
    const double Anticipation=FMath::Clamp(FMath::UnwindDegrees(Road.Yaw(M.S+FMath::Max(3.,M.Vel*.69))-R.Yaw),-29.,29.);
    double TurnLead=Anticipation*.28;
    if(M.WorldPose)TurnLead=FMath::Clamp(Deg(Street.Drive.State.YawRate)*.11,-6.,6.);
    if(P.Bike.Active){P.Bike.Camera(*this,Bounce,TurnLead);return;}
    if(P.Lens==0){
        FRotator Body=R+FRotator(M.Nose*.33,0,M.Roll*.54);
        Eye=Pos+Body.RotateVector(FVector(Number(TEXT("TJLean="),-.135)-M.Accel*.0042,-.359-M.Lat*.0039,1.164+Bounce));
        Aim=Body+FRotator(-2.84+P.Pitch+M.Nose*.19,P.Yaw+1.46+TurnLead,.04*M.Lat);
        Fov=82.f+float(3.*Ease((S-10.)/12.));
        if(bTesting&&P.Cabin.bTestGloves){
            Aim=Body+FRotator(Number(TEXT("TJHandPitch="),-25.),Number(TEXT("TJHandYaw="),.0),0.);
            Fov=float(Number(TEXT("TJHandLens="),70.));
        }
        if(P.Input.ReverseLook){
            Eye=Pos+Body.RotateVector(FVector(-.015,-.043,1.234+Bounce));
            Aim=Body+FRotator(-4.7,169.6,.0);Fov=55.f;
        }
    }else if(P.Lens==1){
        if(M.WorldPose){Street.View(*this,Dt,Bounce);return;}
        FRotator Orbit=R;
        Orbit.Yaw+=P.Yaw+TurnLead*.77+(P.Input.ReverseLook?180.:0.);
        const double Ext=.26*Ease((S-3.)/14.);
        const double Pitch=FMath::Clamp(P.Pitch*.76,-21.,18.);
        Orbit.Pitch+=Pitch;
        Eye=Pos+Orbit.RotateVector(FVector(-6.1-Ext,0,2.63+Bounce));
        Eye.Z=FMath::Max(Pos.Z+1.18,Eye.Z);
        const FVector Target=Pos+Orbit.RotateVector(FVector(3.85,0,1.01));
        Aim=(Target-Eye).Rotation();
        Aim.Roll=R.Roll*.36+M.Roll*.24;
        Fov=74.f+float(7.*Ease((S-8.)/12.));
    }else{
        Eye=Pos+R.RotateVector(FVector(.97,.0,1.03+Bounce));
        Aim=FRotator(R.Pitch-2.+P.Pitch,R.Yaw+P.Yaw+TurnLead+(P.Input.ReverseLook?180:0),R.Roll*.57);
        Fov=80.f;
    }
}
void FTehran::DriveCheck(){
    FString Report=TEXT("Hz\tTime\tStation\tLane\tMinClear_m\tPeakLat\tDistance_m\tPilot\tHits\n");
    for(int Kind:{0,1,2})for(int Hz:{30,60,120}){
        FCarMotion Test;
        Test.Place(0.,0.);
        double Left=0.,T=0.,Clearance=100.,Peak=0.;
        int Hits=0;
        for(int F=0;F<260*Hz;++F){
            Left+=1./Hz;
            while(Left+1.e-8>=1./120.){
                constexpr double H=1./120.;
                FDriveInput I;
                I.Gas=Kind==0?1.:Clamp01(13.5-Test.Vel);
                if(Kind==2)I.Turn=.58*FMath::Sin(.96*T);
                Test.Physics(H,Road,I,26.);
                const auto St=Road.Sample(Test.S);
                double Width=FMath::Abs(.92*FMath::Cos(Test.Psi))+FMath::Abs(2.2*FMath::Sin(Test.Psi));
                const double Gap=FMath::Min(St.Outside-Test.D,St.Inside+Test.D)-Width;
                if(Gap<.0)++Hits;
                Clearance=FMath::Min(Clearance,Gap);Peak=FMath::Max(Peak,FMath::Abs(Test.Lat));
                T+=H;Left-=H;
            }
            if(Test.Trip>Road.L*1.025)break;
        }
        Report+=FString::Printf(TEXT("%d\t%.5f\t%.6f\t%.6f\t%.3f\t%.3f\t%.6f\t%d\t%d\n"),Hz,T,Test.S,Test.D,Clearance,Peak,Test.Trip,Kind,Hits);
    }
    FFileHelper::SaveStringToFile(Report,*FPaths::Combine(ShotPath,TEXT("drive-check.tsv")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
}
