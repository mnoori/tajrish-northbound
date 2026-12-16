#pragma once
#include "CoreMinimal.h"
#include "InputCoreTypes.h"
class UStaticMeshComponent;
class UPointLightComponent;

namespace TJ
{
enum class ERun : uint8 { Title, Story, Explore, Sprint, Inspect };
enum class EBeat : uint8 {
 Lobby, Hello, Follow, Sunrise, Mirror, Meet, Fork,
 PullIn, Find, Evidence, Scan, Chase, Stop, Kiosk, Chime, Download,
 Return, Square, Family, Confirm, Close, Record, Flight, Ending,
 Open, Countdown, Race, Result
};
enum class EPage : uint8 { Hidden, Home, Pause, Options, Guide, Notes, Results, Map, Quit };
struct FJourney
{
    ERun Mode=ERun::Inspect;
    EBeat Beat=EBeat::Open;
    double Time=0.,Start=0.,ActTime=0.,RoadTime=0.,Receipt=0.,SunTime=-1.,Hint=0.,Bad=0.;
    double Fade=0.,Streak=0.,Pulse=0.,Lockout=0.,Arrival=0.,TargetS=-10.,Cruise=15.3;
    double Countdown=0.,Timer=0.,Lap=0.,Prior=0.,Missed=0.,RunDistance=0.;
    double PhotoAlpha=0.,Drift=0.,LastShot=-10.,Spark=0.;
    int32 Path=0,Fork=0,Captured=0,Gates=0,Passed=0,Stage=0,Talker=-1;
    int32 Notes=0,Series=0,Key=-1,Strike=0,Rounds=0,LastChime=-1,CourseMark=-1;
    int32 Subject=-1,Closest=-1,MarkerType=0,Milestone=-1,ImageCount=0;
    double ChimeClock=0.,BestAim=1.,Distance=0.;
    bool bReplay=false,bPress=false,bCockpit=false,bLook=false,bSkip=false,bWrap=false,bAutostop=false,bDone=false,bSeatPending=false;
    bool bWarm=false,bRole=false,bPoint=false,bTap=false,bHint=false,bSnapshot=false,bFocus=false;
    bool bChoice=false,bMovie=false,bShown=false,bKeyHeld=false,bShotPending=false,bNew=false,bRoadOpen=false;
    FString Action,Goal,Help,Detail,Pop;
    FVector Marker=FVector::ZeroVector;
    FVector Rooz=FVector::ZeroVector;
    FVector Witness[3]={};
    FVector LookAt=FVector::ZeroVector;
    static constexpr double Launch=3.,Alarm=95.,Halt=137.,Shop=191.,Cafe=512.,Gate=1122.;
    static constexpr double GateS[3]={223.,349.,454.};
    static constexpr int Melody[4]={1,3,4,2};
    static constexpr int Altered[4]={1,3,4,1};
    bool Story()const{return Mode==ERun::Story;}
    bool Sprint()const{return Mode==ERun::Sprint;}
    bool Main()const{return Mode==ERun::Title;}
    bool Free()const{return Mode==ERun::Explore;}
    bool Test()const{return Mode==ERun::Inspect;}
    bool Has(int Bit)const{return (Captured & (1<<Bit))!=0;}
    bool Contact()const{return Beat==EBeat::Find||Beat==EBeat::Stop||Beat==EBeat::Square;}
    bool Finish()const{return Beat==EBeat::Ending||Beat==EBeat::Result;}
};
struct FPreferences
{
    int32 Language=0,Done=0,Bookmark=0,BookPath=0,Quality=2,Motion=1,Clock=0,Lens=0,LastPath=0,Subtitles=1,Photos=0;
    double Best=0.,Sense=1.,Music=.72,Voice=1.,Effects=.88;
    bool Guide=true,Mirror=true,Radio=true;
};
struct FControl
{
    EPage Page=EPage::Hidden,From=EPage::Home;
    int32 Row=0,Hot=-1,Prior=-1,Sub=0,Listed=0,Motion=0;
    FVector2D Cursor=FVector2D(-1.,-1.);
    double In=0.,Tween=0.,Flash=0.,After=0.,Moved=0.;
    bool bMouse=false,bPad=false,bHalted=false,bStick=false,bShow=true,bScreen=false;
    TArray<FString> Rows;
    TSet<FKey> Pressed,Held;
    bool bAssist=false;
};
struct FCinema
{
    struct FPrint{FVector Center;double Yaw;};
    TArray<FPrint> Prints;
    FVector Base=FVector::ZeroVector,E1=FVector::ForwardVector,E2=FVector::RightVector;
    double Heading=0.,ShowTime=-1.,Before=0.;
    int32 Hover=-1,Guide=-1;
    bool Inside=false,Seen=false;
    bool Showing()const{return ShowTime>=0.;}
    FVector At(double X,double Y,double Z)const{return Base+E1*X+E2*Y+FVector(0.,0.,Z);}
    FVector Local(FVector P)const{P-=Base;return FVector(P|E1,P|E2,P.Z);}
    bool Contains(FVector P)const{
        if(Prints.Num()!=6)return false;
        const FVector Q=Local(P);
        return Q.X>=10.2&&Q.X<202.&&FMath::Abs(Q.Y)<15.4;
    }
    double Shade(FVector P)const{
        if(Prints.Num()!=6)return 0.;
        const FVector Q=Local(P);
        return EaseIn((Q.X-4.)/23.)*EaseIn((208.-Q.X)/9.)*EaseIn((22.-FMath::Abs(Q.Y))/8.);
    }
    static double EaseIn(double X){X=FMath::Clamp(X,0.,1.);return X*X*(3.-2.*X);}
};
struct FCameraWalk
{
    FVector Start=FVector::ZeroVector,Pos=FVector::ZeroVector;
    FRotator Rot=FRotator::ZeroRotator;
    double Focal=66.,Exposure=0.,Focus=0.,Roll=0.,Base=0.,Message=0.;
    int32 Subject=-1,Exposed=-1;
    bool bHUD=true,bArmed=false,bFiled=false,bNovel=false;
    FString File;
};
}
