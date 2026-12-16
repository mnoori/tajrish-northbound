#include "Tehran.h"
#include "Camera/PlayerCameraManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Kismet/KismetSystemLibrary.h"
#include "HAL/FileManager.h"
#include "Engine/GameViewportClient.h"
using namespace TJ;
using B=EBeat;
using M=ERun;

void FTehran::Boot(){
    if(!Flag(TEXT("TJFitting"))&&!Flag(TEXT("TJCast"))){
        Cast.Laleh=People.Num();
        Person(TEXT("Laleh"),10.92,7.93,-147.,1).Show(false);
        Cast.Roham=People.Num();
        Person(TEXT("Roham"),11.2,7.86,151.,2).Show(false);
    }
    Load();
    LoadCinema();
    InitAudio();
    InitArt();
    Atlas();
    ReadCharts();ResetDialogue();
    if(bTesting&&Demo.IsEmpty()&&!Flag(TEXT("TJMenu"))){
        Story.Mode=M::Inspect;Story.Beat=B::Open;
        if(Flag(TEXT("TJFerdows"))){SelectRoad(true);ClearTraffic();TrafficInit();}
        return;
    }
    Sync();
    if(Flag(TEXT("TJLegacy")))Street.Enabled=false;
    if(Demo==TEXT("market")||(!bTesting&&Flag(TEXT("TJBazaar"))))Bazaar();
    else if(Demo==TEXT("garden")||(!bTesting&&Flag(TEXT("TJGarden"))))WalkFerdows();
    else if(Demo==TEXT("open")||Demo==TEXT("ferdows")||Flag(TEXT("TJFreeDrive"))){
        Begin(M::Explore);
        if(Flag(TEXT("TJFromTurn")))Street.Recover(*this,true);
        if(bTesting&&Flag(TEXT("TJYalda")))Player.Bike.Active=true;
        if(bTesting&&!Option(TEXT("TJStart=")).IsEmpty()){
            Player.Motion.Place(Road.Wrap(Number(TEXT("TJStart="),3.)),Number(TEXT("TJD="),0.));
            Player.Motion.Vel=Number(TEXT("TJV="),0.);
            Player.Lens=FMath::RoundToInt32(Number(TEXT("TJLens="),0));
            ClearTraffic();TrafficInit();
        }
    }
    else if(Demo==TEXT("sprint"))Begin(M::Sprint);
    else if(Demo==TEXT("a")||Demo==TEXT("b")||Demo==TEXT("story")){
        Pref.BookPath=Demo==TEXT("b")?2:1;
        if(Number(TEXT("TJReady="),0)>0)Begin(M::Title);
        else Begin(M::Story,int32(Number(TEXT("TJChapter="),0)));
    }else Begin(M::Title);
}
void FTehran::Hero(int32 Index,FVector Where,double Heading,bool Visible){
    if(!People.IsValidIndex(Index))return;
    FNeighbor& A=People[Index];
    auto Near=Road.Project(Where,0.,Road.L*.5);
    A.S=Near.X;A.Lane=Near.Y;A.P=Where;
    A.Heading=Heading-Road.Yaw(A.S);A.Yaw=Heading;
    A.Nod=A.Gaze=A.Signal=A.Walk=0;
    A.Show(Visible);A.Pose(Clock);
}
void FTehran::Begin(ERun Mode,int Chapter){
    Street.Clear(*this);
    const auto Prev=Story.Mode;
    Cast.Reset();ResetDialogue();Tea=FTea{};CloseBook();Market.Close(true);
    Cast.bSeated=false;
    Menu.bShow=true;
    const bool WasLong=Road.Long();
    SelectRoad(Mode==M::Explore&&!Flag(TEXT("TJShort")));
    Story=FJourney();Story.Mode=Mode;
    Hour.Camera=-1;Hour.Notice=0.;
    Clock=SimTime=Remainder=EntryLock=TrafficPause=TaxiClock=0.;
    bAuto=bPhoto=bPaused=false;
    Garden.ShowTime=-1.;Garden.Hover=Garden.Guide=-1;Garden.Inside=Garden.Seen=false;
    bChase=Story.Story()||Story.Main();
    bTaxiPark=false;ChaseTarget=18.9;
    Player.Bike.Active=false;
    Player.Motion.Place(FJourney::Launch,0.);
    if(Road.Survey&&Mode==M::Explore){
        if(Flag(TEXT("TJParkway")))Player.Motion.Place(Road.ParkwaySouth-152.,0.);
        if(Flag(TEXT("TJVanak")))Player.Motion.Place(Road.Vanak-186.,0.);
        if(Flag(TEXT("TJParkwayNorth")))Player.Motion.Place(Road.ParkwayNorth-163.,0.);
    }
    Player.bOnFoot=false;Player.bPullOver=false;
    Player.Input={};Player.Yaw=Player.Pitch=Player.Bob=Player.Bounce=0.;
    Player.Lens=Story.Story()?0:Pref.Lens;
    Player.bGuided=Pref.Guide;
    if(Mode==M::Explore&&Street.IsActive(*this)){
        Player.bGuided=false;
        Player.Lens=1;
        Player.bCameraSeed=true;
    }
    Wonder=.0;
    Cast.Hold(false);
    Open(EPage::Hidden);
    if(Cast.Laleh>=0)People[Cast.Laleh].Show(false);
    if(Cast.Roham>=0)People[Cast.Roham].Show(false);
    if(Story.Story()&&Chapter>=2){
        Player.Motion.Place(FJourney::Halt,0.);
        Story.Stage=2;Story.SunTime=36.;Wonder=1.;
        Cast.bSeated=true;
        if(Chapter>=3){
            Story.Path=FMath::Clamp(Pref.BookPath,1,2);
            if(Chapter==4)Player.Motion.Place(Story.Path==1?FJourney::Shop:FJourney::Cafe,0.);
            if(Chapter==5)Player.Motion.Place(FJourney::Gate,0.);
        }
    }
    if(Prev!=M::Inspect||Chapter>0||Story.Sprint()||WasLong!=Road.Long()){
        ClearTraffic();TrafficInit();
    }
    if(Story.Main()){
        Player.Lens=1;
        Story.Beat=B::Lobby;
        if(!Traffic.IsEmpty()){
            Traffic[0].S=8.56;Traffic[0].Lane=Traffic[0].Home=.32;
        }
        Hero(Cast.Laleh,Road.Walk(10.92,7.93,.004),Road.Yaw(10.9)-147.);
        Open(EPage::Home);
    }else if(Story.Story()){
        switch(Chapter){
            case 1:Jump(B::Follow);break;
            case 2:Jump(B::Fork);break;
            case 3:Jump(Story.Path==1?B::PullIn:B::Chase);break;
            case 4:Jump(B::Return);break;
            case 5:Jump(B::Square);break;
            default:Jump(B::Hello);break;
        }
    }else if(Story.Sprint())Jump(B::Countdown);
    else {
        Hero(Cast.Laleh,Road.Walk(10.92,7.93,.004),Road.Yaw(10.9)-147.);
        Hero(Cast.Roham,Road.Walk(9.42,8.24,.004),Road.Yaw(9.42)-21.);
        Wonder=Pref.Clock==1?1.:0.;
        Jump(B::Open);
    }
    UpdateRide(.0);TrafficDraw(.0);Viewpoint(.0);Direction(.0);
}
void FTehran::Jump(EBeat Beat){
    auto& J=Story;auto& P=Player;
    J.Time=0.;J.Beat=Beat;
    J.bMovie=false;J.bChoice=false;J.Stage=0;J.Hint=.0;J.Strike=0;J.bShown=false;
    J.TargetS=-1.;J.Pulse=0.;J.bLook=false;J.Goal.Empty();J.Help.Empty();J.bPoint=false;
    J.Action.Empty();J.Detail.Empty();J.Talker=-1;J.bHint=false;
    if(bTesting)UE_LOG(LogTemp,Display,TEXT("TJ :: beat %d at %.2fs S %.1f D %.1f"),int32(Beat),Clock,P.Motion.S,P.Motion.D);
    using Q=FJourney;
    auto& V=Cast;
    auto Say=[&](const TCHAR* Key,int32 Index=-1,double Pause=.175,bool Radio=false){V.Add(Key,Index,Pause,Radio);};
    auto PlaceAtSquare=[&](){
        Hero(V.Laleh,FVector(-6.53,41.38,.127),174.);
        Hero(V.Roham,FVector(-6.73,42.88,.127),207.);
        J.Rooz=FVector(-7.63,43.67,.125);
    };
    switch(Beat){
    case B::Hello:{
        J.bMovie=true;P.Lens=1;
        FVector A=Road.Walk(10.92,7.93,.004);
        const double Az=Road.Yaw(10.92)-147.;
        Hero(V.Laleh,A,Az);
        P.Foot=A+Forward(Az)*1.38;P.SD=GroundNear(P.Foot,10.9);
        P.Foot.Z=Ground(P.SD.X,P.SD.Y);
        P.bOnFoot=true;P.Yaw=Az+180.;P.Pitch=-4.;
        J.bReplay=Pref.Done!=0;
        if(J.bReplay){
            Say(TEXT("return"),V.Laleh,.75);
            Say(Pref.LastPath==1?TEXT("knowA"):TEXT("knowB"));
            Say(TEXT("follow"),V.Laleh);
        }else{
            Say(TEXT("hello"),V.Laleh,4.04);
            Say(TEXT("brother"),V.Laleh,.24);
            Say(TEXT("follow"),V.Laleh);
            Say(TEXT("wait"));
            Say(TEXT("radio"),V.Laleh,.11);
        }
        break;}
    case B::Follow:
        P.bOnFoot=false;P.Lens=0;P.Yaw=P.Pitch=0.;
        J.TargetS=Q::Halt;J.Cruise=11.9;
        J.Goal=TEXT("follow");J.Help=TEXT("start");
        Save(1);break;
    case B::Sunrise:
        J.TargetS=Q::Halt;J.Cruise=10.5;J.Goal=TEXT("light");
        J.SunTime=0.;
        J.Rooz=Road.Walk(Q::Halt+5.39,7.436,-.003);
        if(V.Laleh>=0)People[V.Laleh].Show(false);
        Say(TEXT("sun"),-1,1.9,true);
        Sound(TEXT("Surge"));break;
    case B::Mirror:
        bAuto=false;P.Lens=0;P.Yaw=P.Pitch=0.;
        P.bPullOver=false;P.bOnFoot=false;J.Goal=TEXT("rooz");
        Say(TEXT("incoming"),-1,.22);
        Say(TEXT("mirror"),-1,.36);
        break;
    case B::Meet:
        J.bMovie=true;J.bLook=true;V.bSeated=true;
        Say(TEXT("hi"),-1,.44);Say(TEXT("what"));Say(TEXT("back"));Say(TEXT("fake"),-1,.41);Say(TEXT("clone"));Say(TEXT("choice"));
        break;
    case B::Fork:
        J.bLook=true;J.bChoice=true;V.bSeated=true;
        J.Fork=(Pref.Done==1)?1:0;Save(2);Sound(TEXT("Open"));break;
    case B::PullIn:
        J.TargetS=Q::Shop;J.Path=1;J.Cruise=10.7;
        J.Rooz=Road.Walk(Q::Shop+.42,8.71,-.002);
        J.Goal=TEXT("pull");J.Help=TEXT("start");
        bChase=false;Say(TEXT("pull"));Save(3);break;
    case B::Chase:
        J.TargetS=Q::Cafe;J.Path=2;J.Cruise=14.3;J.Gates=0;
        J.Goal=TEXT("tail");J.Help=TEXT("pace");
        J.Rooz=Road.Walk(Q::Cafe+.33,8.84,-.002);
        Say(TEXT("tail"));Save(3);break;
    case B::Find: case B::Stop:
        bAuto=false;P.bPullOver=false;
        J.Goal=TEXT("meetRooz");J.Help=TEXT("exit");
        if(Beat==B::Stop){bTaxiPark=true;Say(TEXT("found"));}
        break;
    case B::Evidence:
        J.Goal=TEXT("talking");J.bMovie=true;
        Say(TEXT("rooz"));Say(TEXT("birds"));Say(TEXT("focus"),-1,.18,true);break;
    case B::Scan:
        J.Goal=TEXT("scan");J.Help=TEXT("snap");J.Captured=0;break;
    case B::Kiosk:
        J.Goal=TEXT("talking");J.bMovie=true;Say(TEXT("kiosk"));Say(TEXT("puzzle"));break;
    case B::Chime:
        J.bChoice=true;J.Notes=0;J.Series=1;J.ChimeClock=-.58;
        J.Key=0;J.LastChime=-1;J.Goal=TEXT("chime");break;
    case B::Download:
        J.Goal=TEXT("car");J.Help=TEXT("return");
        J.Pulse=1.;Sound(TEXT("Proof"));
        if(J.Path==1){Say(TEXT("ledger"),-1,.34,true);Say(TEXT("refund"));}
        else{Say(TEXT("crack"));Say(TEXT("halt"),-1,.24,true);}
        bChase=false;bTaxiPark=false;
        break;
    case B::Return:
        J.TargetS=Q::Gate;J.Goal=TEXT("home");J.Help=TEXT("drive");
        J.Cruise=15.87;
        bChase=bTaxiPark=false;V.bSeated=true;
        PlaceAtSquare();
        People[V.Roham].Show(false);
        Save(4);
        break;
    case B::Square:
        J.Goal=TEXT("fountain");J.Help=TEXT("exit");bAuto=false;
        PlaceAtSquare();V.bSeated=true;
        People[V.Roham].Show(false);Save(5);break;
    case B::Family:
        J.bMovie=true;V.bSeated=false;
        PlaceAtSquare();
        Say(TEXT("reunion"),V.Laleh,.15);Say(TEXT("suns"),V.Roham,.21);
        Say(J.Path==1?TEXT("readyA"):TEXT("readyB"),-1,.31);
        break;
    case B::Confirm:
        J.Goal=J.Path==1?TEXT("confirmA"):TEXT("confirmB");
        J.bMovie=true;
        break;
    case B::Close:
        J.bMovie=true;
        Say(J.Path==1?TEXT("money"):TEXT("stopped"));
        if(Pref.Done&(J.Path==1?2:1))Say(TEXT("both"));
        Say(TEXT("message"),-1,.41);
        Sound(TEXT("Proof"));break;
    case B::Record:
        J.bMovie=true;J.Goal=TEXT("leave");break;
    case B::Flight:
        J.bMovie=true;
        Say(TEXT("leave"),-1,.25);Say(TEXT("sky"),V.Laleh,.45);
        Say(TEXT("birthday"),V.Laleh,5.64);Say(TEXT("wish"),V.Roham,.22);
        Sound(TEXT("Resolve"));
        break;
    case B::Ending:
        J.bMovie=true;Pref.Done|=J.Path;Pref.LastPath=J.Path;
        Save(0);Open(EPage::Results);break;
    case B::Countdown:
        J.Countdown=3.6;J.Stage=4;J.Prior=P.Motion.S;
        J.Goal=TEXT("sprint");J.Help=TEXT("start");break;
    case B::Race:
        J.Goal=TEXT("sprint");J.Help=TEXT("steer");
        J.Prior=P.Motion.S;J.Timer=0.;J.RunDistance=0.;Sound(TEXT("Go"));break;
    case B::Result:
        J.bNew=Pref.Best<.01||J.Timer<Pref.Best;
        if(J.bNew){Pref.Best=J.Timer;Save();}
        bAuto=false;Open(EPage::Results);Sound(TEXT("Resolve"));break;
    case B::Open:
        J.Help=TEXT("explore");break;
    default:break;
    }
}
