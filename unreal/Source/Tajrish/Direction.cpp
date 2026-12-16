#include "Tehran.h"
#include "Local.h"
#include "Camera/PlayerCameraManager.h"
#include "Misc/Paths.h"
#include "HAL/FileManager.h"
#include "UnrealClient.h"
#include "HighResScreenshot.h"
using namespace TJ;
using B=EBeat;
namespace
{
FRotator LevelAim(FVector From,FVector To){return (To-From).Rotation();}
}
void FTehran::Direction(double Dt){
    auto& J=Story;
    if(J.Test()||bPhoto)return;
    if(Garden.Showing()){SeventhFrame();return;}
    if(J.Free()&&StreetTalk)StreetTalk->Frame(*this,Dt);
    const double T=J.Time;
    auto Shot=[&](FVector From,FVector Target,double Angle,double Bank=0.){
        Eye=From;Aim=LevelAim(From,Target);Aim.Roll=Bank;Fov=Angle;
    };
    if(J.Main()){
        const double X=.5+.5*FMath::Sin(Clock*.146);
        const double Y=.5+.5*FMath::Cos(Clock*.114);
        const auto Car=Road.P(8.56,.32,.86);
        Shot(Road.P(13.6+.84*X,-3.29+.49*Y,1.24+.39*X),Car+Right(Road.Yaw(8.56))*2.51+FVector(0,0,.72),63.);
        if(Flag(TEXT("TJTitlePreview"))){
            Shot(Road.P(Number(TEXT("TJTS="),13.6),Number(TEXT("TJTD="),-3.29),Number(TEXT("TJTZ="),1.25)),Car+Right(Road.Yaw(8.56))*Number(TEXT("TJX="),2.51)+FVector(0,0,Number(TEXT("TJY="),.72)),Number(TEXT("TJA="),63.));
        }
        return;
    }
    const auto Z=FVector::UpVector;
    if(J.Beat==B::Hello){
        auto& L=People[Cast.Laleh];
        const auto Face=L.P+Z*1.591;
        const auto Out=Forward(Road.Yaw(10.92)-147.);
        const auto Side=Right(Road.Yaw(10.92)-147.);
        const double Lead=J.bReplay?.0:3.26;
        const double Time=FMath::Max(.0,T-Lead);
        const double Push=Ease(Time/7.6);
        const double Drift=FMath::Sin(T*.53)*.017;
        const bool Close=Time>8.56&&!J.bReplay;
        if(Close){
            const double In=Ease((Time-8.7)/4.82);
            Shot(Face+Out*(1.32-.162*In)+Side*(.568-.149*In)+Z*(.072+Drift),
                 Face+Side*(.061-.048*In)-Z*.047,34.7-.8*In);
        }else{
            const double Slide=Number(TEXT("TJSlide="),-.681);
            Shot(Face+Out*(1.421-.258*Push)+Side*(Slide+.278*Push)+Z*(.057+Drift),
                Face+Side*(-.106+.094*Push)-Z*(.083+.035*(1.-Push))+Z*(FMath::Sin(Clock*1.37)*.004),39.9-4.42*Push);
        }
        // Eyes lead the glance and the neck follows. Follow the actual lens as it moves.
        const bool Ask=Cast.Active.Key==TEXT("hello");
        const bool Family=Cast.Active.Key==TEXT("brother");
        const double Word=Cast.Progress();
        const double SeeTaxi=Ask?Ease((Word-.27)*8.2)*Ease((.91-Word)*5.1):0.;
        const double Track=Ask?Ease((Word-.33)*4.6)*Ease((.98-Word)*4.6):0.;
        const double Recall=Family?Ease((Word-.42)*7.)*Ease((.91-Word)*5.2):0.;
        // Put the stress on the taxi, the number of minutes, and the
        // little joke as she gives her name. Plant the feet and let the
        // ribcage settle over the other hip as the player's reply lands.
        const bool Pursue=Cast.Active.Key==TEXT("follow");
        const bool Name=Cast.Active.Key==TEXT("radio");
        auto Accent=[&](double Center,double Width){
            return Ease(1.-FMath::Abs(Word-Center)/Width);
        };
        const double Please=Pursue?Accent(.324,.32):0.;
        const double SmileBack=Name?Ease((Word-.48)*3.18):0.;
        const double Beat=Ask?.038*Accent(.113,.105):Family?-.048*Accent(.318,.171):
            Pursue?.044*Accent(.412,.21)-.052*Accent(.844,.147):
            Name?-.068*Accent(.267,.172)+.037*Accent(.619,.11)-.037*Accent(.822,.138):.0;
        const double Weight=-.33+.171*FMath::Sin(1.061*Time)+.44*Track+.41*Please+.549*Ease((Time-8.66)/1.2);
        L.Body->SetCustomPrimitiveDataFloat(16,float(Weight));
        L.Signal=.063+.599*Track+.26*Please+.233*(Name?Accent(.43,.286):.0);
        const auto ToEye=Eye-(L.P+Z*1.609+Out*(.096+.023*FMath::Abs(Weight))+Side*.038*Weight);
        const double Angle=FMath::DegreesToRadians(FRotator::NormalizeAxis(ToEye.Rotation().Yaw-L.Yaw));
        const double LookUp=FMath::Atan2(ToEye.Z,ToEye.Size2D());
        L.Gaze=FMath::Clamp(.687*Angle+.367*Track-.052*Recall+.028*FMath::Cos(T*1.67)+.035*SmileBack,-.56,.52);
        L.Nod=.59*LookUp+.018*FMath::Sin(T*2.04)-.069*Recall-.039*Track+Beat;
        L.Pose(Clock);
        const float Scan=float(4.34*(Angle-L.Gaze+.437*SeeTaxi)+.061*FMath::Sin(6.61*T));
        const float Height=float(5.93*(LookUp-L.Nod-.101*Recall)-.029*FMath::Cos(T*4.72));
        L.Body->SetCustomPrimitiveDataFloat(10,FMath::Clamp(Scan,-2.15f,2.15f));
        L.Body->SetCustomPrimitiveDataFloat(11,FMath::Clamp(Height,-1.72f,1.72f));
        // A short, courteous smile as she catches the driver's eye. It fades
        // while she checks the street, then returns on the joke about her name.
        // Tie the beats to the recording so longer voice takes can breathe.
        const double Salute=.545+.153*Ease((Time-.21)/.53);
        const double Greeting=Ask?.698-.449*Ease((Word-.15)/.49):Salute;
        const double Thought=Family?.249-.123*Accent(.419,.376)+.075*Ease((Word-.58)/.31):.249;
        const double Appeal=.324+.279*Please+.141*Ease((Word-.57)/.31);
        const double Parting=.482+.096*Accent(.143,.11)+.474*SmileBack;
        const double Warmth=Name?Parting:Pursue?Appeal:Ask?Greeting:Family?Thought:
            Close?.482:Time<1.?Salute:J.bReplay?.471:.27;
        const double Smiling=FMath::Clamp(Warmth+.039*FMath::Sin(T*2.32),.0,1.);
        // A single blink at the end of the thought rather than an unrelated
        // cyclic blink on the syllable where she asks for help.
        auto Lid=[](double V){return Ease(V/.061)*Ease((.168-V)/.088);};
        const double Shut=Ask?Lid(Cast.Time-1.835):Family?Lid(Cast.Time-1.784):
            Pursue?Lid(Cast.Time-1.079):Name?Lid(Cast.Time-1.238):0.;
        if(Ask||Family||Pursue||Name)L.Body->SetCustomPrimitiveDataFloat(6,float(Shut));
        L.Body->SetCustomPrimitiveDataFloat(9,float(Smiling));
        if(T<Lead){
            // Approach the nameplate across the island. Both the traffic and the light
            // stay live as the film cuts to the west corner of the same intersection.
            double P=T/Lead;
            Eye=FVector(-18.49+1.067*P,77.681-1.031*P,1.431+.265*P);
            Aim=FRotator(6.49-1.57*P,7.842+1.465*P,.0);
            Fov=55.3-3.57*P;
        }else if(Cast.Active.Key==TEXT("wait")||(!J.bReplay&&Time>=8.37&&Time<9.96)){
            Shot(Road.P(5.36,4.043,1.375),Road.P(17.6,.0,1.091),45.2);
        }
    }else if(J.Beat==B::Sunrise){
        // Widen the driver's gaze so that both lights enter the frame above the windscreen.
        if(Player.Lens==0){
            Aim.Pitch+=4.6*Ease(T/1.14);
            Aim.Yaw+=3.42*Ease(T/1.6);
        }
    }else if(J.Beat==B::Mirror){
        double A=FMath::Max(.0,T-2.96);
        const double Close=Ease(A/1.95);
        FRotator Body=Player.Motion.Attitude(Road);
        const auto Center=Player.Motion.Center(Road);
        auto Glass=Center+Body.RotateVector(FVector(.324,-.110,1.304));
        auto Goal=LevelAim(Eye,Glass);
        Aim.Pitch=FMath::Lerp(Aim.Pitch,Goal.Pitch,Close);
        Aim.Yaw+=FRotator::NormalizeAxis(Goal.Yaw-Aim.Yaw)*Close;
        Fov=FMath::Lerp(double(Fov),31.6,Close);
    }else if(J.bLook){
        auto R=Player.Motion.Attitude(Road);
        const double Slide=Ease(T/1.65);
        auto C=Player.Motion.Center(Road);
        Eye=C+R.RotateVector(FVector(-.015-.043*Slide,-.043,1.247));
        Aim=R+FRotator((J.bChoice?-11.56:-9.46)+.49*Slide,169.75+.52*FMath::Sin(.56*T),0.);
        Fov=J.bChoice?57.:48.6-2.7*Slide;
    }else if(J.Beat==B::Evidence||J.Beat==B::Kiosk||J.Beat==B::Chime){
        const auto Face=J.Rooz+.986*Z;
        double S=J.Path==1?FJourney::Shop:FJourney::Cafe;
        const auto Body=Road.Walk(S-.52,7.404,1.279+FMath::Sin(T*.62)*.032);
        Shot(Body,Face-Z*.156,59.8);
    }else if(J.Beat==B::Family||J.Beat==B::Confirm||J.Beat==B::Close||J.Beat==B::Record){
        const auto& L=People[Cast.Laleh];
        const auto& R=People[Cast.Roham];
        FVector Mid=(L.P+R.P)*.5+Z*1.501;
        if(Cast.Active.Key==TEXT("reunion")||Cast.Active.Key==TEXT("suns")){
            const bool Brother=Cast.Active.Person==Cast.Roham;
            auto Face=(Brother?R.P:L.P)+Z*(Brother?1.619:1.51);
            FVector From=Face+FVector(-1.36,Brother?-.43:.39,.112);
            Shot(From,Face+FVector(0,Brother?-.194:.194,0.),40.6);
        }else{
            Shot(Mid+FVector(-2.73+.145*FMath::Sin(.36*T),.43,.124),Mid+FVector(0,.363,-.143),59.);
        }
    }else if(J.Beat==B::Flight){
        if(T<4.1){
            Shot(FVector(-9.62,42.87,1.53),FVector(-6.84,42.42,1.54),64.);
        }else if(T<6.03){
            const auto Face=People[Cast.Laleh].P+Z*1.606;
            Shot(Face+FVector(-1.25,.35,-.12),Face+FVector(0,.1,-.01),36.6);
        }else if(T<12.49){
            const double Rise=Ease((T-6.1)/6.);
            Shot(FVector(-11.1-9.7*Rise,38.9+1.22*Rise,1.1+4.25*Rise),FVector(3.,42.,6.2+4.1*Rise),79.-Rise*7.,-2.*(1.-Rise));
        }else if(T<15.7){
            const auto L=People[Cast.Laleh].P;const auto R=People[Cast.Roham].P;
            Shot(FVector(-9.18,42.64,1.392),.51*L+.49*R+Z*1.595,56.);
        }else{
            const double Rise=Ease((T-15.7)/4.);
            Shot(FVector(-17.,43.8+5.8*Rise,4.6+6.2*Rise),FVector(5.,42.,7.1),68.);
        }
    }else if(J.Beat==B::Ending){
        const double W=T*.121;
        Shot(FVector(-18.67,44.+FMath::Sin(W)*5.,8.9+1.4*FMath::Cos(.67*W)),FVector(4.,37.4,6.65),68.);
    }else if(J.Beat==B::Result){
        const auto Car=Player.Motion.Center(Road);
        const auto Rot=Forward(Player.Motion.Heading(Road)+32.+18.*FMath::Cos(.395*T));
        Shot(Car+Rot*5.7+Z*1.04,Car+Z*1.56+Right(Rot.Rotation().Yaw)*1.6,66.);
    }
}
void FTehran::SetShot(double Dt){
    auto& A=Photo;
    if(A.Message>0)A.Message-=Dt;
    float X=0,Y=0;
    PC->GetInputMouseDelta(X,Y);
    if(bTesting)X=Y=0.;
    auto Axis=[&](FKey Key){
        double V=PC->GetInputAnalogKeyState(Key);
        return FMath::Sign(V)*Clamp01((FMath::Abs(V)-.17)/.83);
    };
    auto Pair=[&](FKey Pos,FKey Neg){return double(Down(Pos))-double(Down(Neg));};
    double Speed=Down(EKeys::LeftShift)?9.5:Down(EKeys::LeftControl)?1.15:4.27;
    const double Sens=Pref.Sense*.10*(A.Focal/71.);
    A.Rot.Yaw+=Sens*X+Dt*(Axis(EKeys::Gamepad_RightX)*82.);
    A.Rot.Pitch=FMath::Clamp(A.Rot.Pitch+Sens*Y+Dt*Axis(EKeys::Gamepad_RightY)*72.,-88.,88.);
    A.Roll=FMath::Clamp(A.Roll+Dt*21.*Pair(EKeys::X,EKeys::Z),-30.,30.);
    A.Rot.Roll=A.Roll;
    A.Focal=FMath::Clamp(A.Focal+Dt*44.*(Pair(EKeys::Down,EKeys::Up)+Axis(EKeys::Gamepad_LeftTriggerAxis)-Axis(EKeys::Gamepad_RightTriggerAxis))
        +3.*(Hit(EKeys::MouseScrollDown)-Hit(EKeys::MouseScrollUp)),18.,109.);
    A.Exposure=FMath::Clamp(A.Exposure+Dt*.88*Pair(EKeys::Right,EKeys::Left),-1.89,1.89);
    FVector Move=A.Rot.Vector()*(Pair(EKeys::W,EKeys::S)+Axis(EKeys::Gamepad_LeftY))+
       Right(A.Rot.Yaw)*(Pair(EKeys::D,EKeys::A)+Axis(EKeys::Gamepad_LeftX))+
       FVector::UpVector*(Pair(EKeys::E,EKeys::Q)+Pair(EKeys::Gamepad_RightShoulder,EKeys::Gamepad_LeftShoulder));
    FVector Next=A.Pos+Move.GetClampedToMaxSize(1.)*(Speed*Dt);
    A.Pos=A.Start+(Next-A.Start).GetClampedToMaxSize(29.);
    double Floor=0.;
    // In the market the pedestrian floor sits below the sloping avenue.
    // Use the local walk surface to keep P at eye level on entry.
    if(!Sidewalk(FVector2D(A.Pos),Floor))Floor=Road.Grade(FVector2D(A.Pos));
    A.Pos.Z=FMath::Max(A.Pos.Z,Floor+.29);
    if(Hit(EKeys::H)||Hit(EKeys::Gamepad_FaceButton_Top))A.bHUD=!A.bHUD;
    if(Hit(EKeys::T)||Hit(EKeys::Gamepad_DPad_Up))ChangeLight(true);
    Eye=A.Pos;Aim=A.Rot;Fov=A.Focal;
    A.Subject=InView(false);
    if(Select()||Hit(EKeys::LeftMouseButton))Picture();
    View.PostProcessSettings.AutoExposureBias=A.Exposure;
}
void FTehran::Picture(){
    if(Photo.bArmed||Photo.Message>1.)return;
    const FString Folder=bTesting?(Flag(TEXT("TJPostcard"))&&Mail.bReady?Mail.Folder:ShotPath):FPaths::Combine(FPaths::ProjectSavedDir(),TEXT("Photos"));
    IFileManager::Get().MakeDirectory(*Folder,true);
    Photo.File=FPaths::Combine(Folder,TEXT("Tehran-")+FDateTime::Now().ToString(TEXT("%Y%m%d-%H%M%S-%s"))+TEXT(".png"));
    Photo.bArmed=true;Photo.Message=0.;Photo.Exposed=Photo.Subject;Photo.bFiled=Photo.bNovel=false;
    FScreenshotRequest::RequestScreenshot(Photo.File,false,false);
    Sound(TEXT("Shutter"));
}
