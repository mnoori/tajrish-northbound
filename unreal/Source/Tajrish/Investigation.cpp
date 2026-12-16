#include "Tehran.h"
#include "Transit.h"
#include "Local.h"
#include "Misc/Paths.h"
#include "Misc/FileHelper.h"
#include "Camera/PlayerCameraManager.h"
using namespace TJ;
using B=EBeat;
using Q=FJourney;
namespace
{
    bool StopAtEnd(EBeat Beat){
        return Beat==B::Sunrise||Beat==B::PullIn||Beat==B::Chase||Beat==B::Return;
    }
}
bool FTehran::Focus(const FVector& P,double Degrees)const{
    return (Aim.Vector()|(P-Eye).GetSafeNormal())>=FMath::Cos(Rad(Degrees));
}
bool FTehran::Interact()const{
    return Hit(EKeys::F)||Hit(EKeys::Gamepad_FaceButton_Right)||Hit(EKeys::LeftMouseButton);
}
bool FTehran::Select()const{
    return Hit(EKeys::Enter)||Hit(EKeys::Gamepad_FaceButton_Bottom);
}
void FTehran::Mark(FVector P,const TCHAR* Hint,int Style){
    auto& J=Story;
    J.bPoint=true;J.Marker=P;J.MarkerType=Style;
    J.Distance=FVector::Dist2D(Player.bOnFoot?Player.Foot:Player.Motion.Center(Road),P);
    if(Hint)J.Action=Hint;
}
void FTehran::Guide(double H,double Station){
    auto& P=Player;auto& A=P.Motion;
    const double Dist=Road.Delta(A.S,Station);
    if(Dist<-.75||Dist>115.)return;
    // Gentle approach. A 15 m/s vehicle needs 24.2 m at 4.65 m/s², plus control lag.
    double BrakeSpeed=FMath::Sqrt(2*4.25*FMath::Max(0.,Dist-.3));
    const double Fall=FMath::Min(BrakeSpeed,FMath::Max(.0,Dist*1.4));
    if(A.Vel>Fall-.54)P.Input.Gas=0.;
    if(A.Vel>Fall){
        P.Input.Brake=FMath::Max(P.Input.Brake,Clamp01(.62+.54*(A.Vel-Fall)));
    }
    if(Dist<.74&&A.Vel<2.){P.Input.Gas=0.;P.Input.Brake=0.;P.Input.Parking=true;}
}
void FTehran::StoryStep(double H){
    auto& P=Player;auto& J=Story;auto& A=P.Motion;
    if(J.Test())return;
    if(J.Beat==B::Race){
        J.Timer+=H;
        J.RunDistance+=Road.Delta(J.Prior,A.S);
        J.Prior=A.S;
    }
    if(P.bOnFoot)return;
    if(J.Main()||J.bMovie||J.bChoice||J.Contact()||J.Beat==B::Countdown||J.Beat==B::Mirror||J.Finish()){
        P.Input.Gas=P.Input.Brake=P.Input.Turn=0.;
        P.Input.Parking=true;
    }else if(J.Story()){
        // Only forward travel is required in the case. Limit rollback at the start of a beat.
        if(P.Input.Brake>.04&&A.Vel<.24){P.Input.Brake=0.;P.Input.Parking=true;}
        if(A.Vel<-.04)A.Vel=0.;
        if(J.TargetS>=0.)Guide(H,J.TargetS);
    }
}
void FTehran::Scene(double Dt){
    auto& J=Story;auto& P=Player;
    if(J.Test())return;
    J.Time+=Dt;J.ActTime+=Dt;
    J.Pulse=FMath::Max(0.,J.Pulse-Dt*1.91);J.Bad=FMath::Max(.0,J.Bad-Dt);
    J.Lockout=FMath::Max(.0,J.Lockout-Dt);J.Hint=FMath::Max(.0,J.Hint-Dt);
    J.Spark=FMath::Max(.0,J.Spark-Dt);
    J.Fade=FMath::Max(.0,J.Fade-Dt*2.69);
    J.Action.Empty();J.Talker=-1;J.bPoint=false;J.Subject=-1;
    if(J.Main())return;
    if(J.SunTime>=0.){
        J.SunTime+=Dt;
        Wonder=Ease(J.SunTime*.32);
    }
    if(J.Story())Script(Dt);
    else if(J.Sprint()){
        if(J.Beat==B::Countdown){
            J.Countdown-=Dt;
            int32 K=FMath::CeilToInt32(J.Countdown);
            if(K>0&&K!=J.Stage){Sound(TEXT("Tick"));J.Stage=K;}
            if(J.Countdown<=0)Jump(B::Race);
        }else if(J.Beat==B::Race){
            if(J.RunDistance>=Road.L){Jump(B::Result);return;}
            double Next=Road.L+Q::Launch;
            int32 Complete=0;
            for(double S:{146.,312.,476.,590.,758.,942.,1096.,1205.}){
                if(S-Q::Launch>J.RunDistance){Next=S;break;}
                Complete++;
            }
            if(Complete>J.Passed){J.Passed=Complete;J.Pulse=1.;Sound(TEXT("Gate"));}
            Mark(Road.P(Next,0.,2.55),nullptr,4);
            J.Distance=Next-Q::Launch-J.RunDistance;
        }
    }else if(J.Free()){
        if(Market.Busy()){
            if(Hit(EKeys::T))ChangeLight(false);
            Weigh(Dt);return;
        }
        if(Book.Busy()){
            if(Hit(EKeys::T))ChangeLight(false);
            ReadBook(Dt);return;
        }
        const bool WasTalking=StreetTalk&&StreetTalk->Active();
        StreetBeat(Dt);
        if(WasTalking)return;
        PhotoWalk(Dt);
        if(bPhoto||Garden.Showing())return;
        if(Hit(EKeys::T)||Hit(EKeys::Gamepad_DPad_Up))ChangeLight(false);
        if(Hit(EKeys::U))Rain.Switch(*this);
        if(Pref.Clock!=1)Wonder=FMath::Max(.0,Wonder-Dt*.32);
        if(Transit&&!Tea.Busy()&&Transit->Use(*this,Dt))return;
        HaveTea(Dt);
        if(Tea.Busy())return;
        if(Mail.Approach(*this,Dt)||ReadBook(Dt)||Weigh(Dt))return;
    }
    if(!J.bMovie&&!J.bChoice&&P.bOnFoot)Conversation();
}
void FTehran::Script(double Dt){
    auto& J=Story;auto& P=Player;auto& A=P.Motion;
    auto& V=Cast;
    bool Action=Interact()||Select();
    const bool Next=Hit(EKeys::SpaceBar)||Hit(EKeys::Enter)||Hit(EKeys::Gamepad_FaceButton_Bottom);
    if(J.bMovie&&J.Time>.31&&Next&&J.Beat!=B::Confirm&&J.Beat!=B::Record){
        V.Reset();J.bSkip=true;
    }
    const double S=A.S;const double T=J.Time;
    const double Left=J.TargetS-S;
    const bool Ready=!V.Talking();
    if(J.Receipt>0)J.Receipt+=Dt;
    if(StopAtEnd(J.Beat)&&Left<1.16&&FMath::Abs(A.Vel)<.24){
        A.Vel=0.;J.Arrival+=Dt;
        if(J.Arrival>.12){
            J.Arrival=0.;P.Input.Gas=0.;P.Input.Parking=true;
            switch(J.Beat){
                case B::Sunrise:Jump(B::Mirror);break;
                case B::PullIn:Jump(B::Find);break;
                case B::Chase:Jump(B::Stop);break;
                case B::Return:Jump(B::Square);break;
                default:break;
            }
            return;
        }
    }else J.Arrival=0.;
    if(J.TargetS>=.0){
        J.bAutostop=Left<FMath::Max(6.,.52*A.Vel*A.Vel/4.25+2.75);
        if(J.bAutostop)J.Action=TEXT("braking");
        else if(P.bOnFoot)J.Action=TEXT("recall");
        if(A.Vel>.73)J.RoadTime+=Dt;
    }else J.bAutostop=false;
    auto TagTaxi=[&](){
        if(Traffic.Num()){
            auto& Tax=Traffic[0];
            Mark(Road.P(Tax.S,Tax.Lane,2.06),nullptr,2);
        }
    };
    switch(J.Beat){
    case B::Hello:
        if(Ready){J.Fade=1.;Jump(B::Follow);}
        break;
    case B::Follow:
        TagTaxi();
        if(S>24.&&J.Stage==0){
            J.Receipt=.01;J.Stage=1;
            Sound(TEXT("Paper"));Tune(true);V.Add(TEXT("ticket"),-1,1.35);
            V.Add(TEXT("future"));V.Add(TEXT("meter"));
        }
        if(S>55.)J.Help=TEXT("view");
        if(S>=Q::Alarm)Jump(B::Sunrise);
        break;
    case B::Sunrise:
        if(J.Rooz.Z>0.&&Left<28.)Mark(J.Rooz+FVector(0,0,1.45),nullptr,3);
        break;
    case B::Mirror:{
        P.Lens=0;P.Yaw=P.Pitch=0.;P.Input.ReverseLook=false;
        if(V.Active.Key==TEXT("mirror")||Ready){
            J.Goal=TEXT("mirror");
            if(!J.bShown){
                Sound(TEXT("Blink"));J.Pulse=1.;J.bShown=true;Tune(false);V.bSeated=true;
            }
            J.Action=TEXT("rear");
            if(Down(EKeys::V)||Hit(EKeys::Gamepad_RightShoulder)||Action){
                V.Reset();J.Fade=.26;Jump(B::Meet);
            }
        }
        break;}
    case B::Meet:
        if(Ready)Jump(B::Fork);
        break;
    case B::Fork:{
        if(Hit(EKeys::Left)||Hit(EKeys::A)||Hit(EKeys::Gamepad_DPad_Left))J.Fork=0;
        if(Hit(EKeys::Right)||Hit(EKeys::D)||Hit(EKeys::Gamepad_DPad_Right))J.Fork=1;
        if(T>.15){
            const bool First=Hit(EKeys::One)||Hit(EKeys::NumPadOne)||Hit(EKeys::Gamepad_LeftShoulder);
            const bool Other=Hit(EKeys::Two)||Hit(EKeys::NumPadTwo)||Hit(EKeys::Gamepad_RightShoulder);
            if(First||Other||Action){
                const int32 Branch=First?0:Other?1:J.Fork;
                J.Fade=.38;Sound(TEXT("Go"));
                P.Input.ReverseLook=false;
                Jump(Branch?B::Chase:B::PullIn);
            }
        }
        break;}
    case B::PullIn:
        Mark(J.Rooz+FVector(0,0,1.42),nullptr,3);break;
    case B::Chase:
        if(J.Gates<3){
            const double Spot=Q::GateS[J.Gates];
            Mark(Road.P(Spot,.0,2.26),nullptr,4);
            if(S>=Spot){
                if(J.Gates==0){V.Add(TEXT("repeat"),-1,1.45);Tune(true);}
                if(J.Gates==1){V.Add(TEXT("wrong"),-1,1.47);Tune(false);}
                if(J.Gates==2){Sound(TEXT("Gate"));Tune(false);}
                J.Gates++;J.Pulse=1.;
            }
        }else TagTaxi();
        break;
    case B::Find:case B::Stop:case B::Square:{
        const bool Family=J.Beat==B::Square;
        const FVector Objective=Family?People[V.Laleh].P:J.Rooz;
        Mark(Objective+FVector(0,0,Family?1.966:1.54),nullptr,3);
        if(P.bOnFoot){
            if(Family&&V.bSeated){
                V.bSeated=false;
                People[V.Roham].Show(true);
            }
            J.Help=TEXT("walk");
            if(!J.bShown){
                const FVector F=Objective-P.Foot;
                P.Yaw=F.Rotation().Yaw;P.Pitch=Family?-2.:-8.;
                J.bShown=true;
            }
            const double Dist=FVector::Dist2D(P.Foot,Objective);
            if(Dist<(Family?3.33:3.17)){
                J.Action=Family?TEXT("talkLaleh"):TEXT("talkRooz");
                if(Action&&EntryLock<=0.){
                    V.Reset();Sound(TEXT("Open"));J.Fade=.24;
                    Jump(Family?B::Family:J.Beat==B::Find?B::Evidence:B::Kiosk);
                }
            }
        }else J.Action=TEXT("out");
        break;}
    case B::Evidence:
        if(Ready){
            P.Yaw=Road.Yaw(Q::Shop)-102.;P.Pitch=23.;
            Jump(B::Scan);
        }
        break;
    case B::Kiosk:
        if(Ready)Jump(B::Chime);
        break;
    case B::Scan:case B::Chime:Clues(Dt);break;
    case B::Download:
        Mark(A.Center(Road)+FVector(0,0,1.91),TEXT("recall"));
        if(!P.bOnFoot)Jump(B::Return);
        break;
    case B::Return:{
        const double Progress=1.-Left/(Q::Gate-(J.Path==1?Q::Shop:Q::Cafe));
        if(Progress>.055&&J.Stage==0){
            J.Stage=1;V.Add(TEXT("call"),-1,.16,true);
            V.Add(TEXT("melon"));V.Add(TEXT("two"),-1,.31,true);V.Add(TEXT("three"));
        }
        if(Progress>.55&&J.Stage==1){J.Stage++;V.Add(TEXT("swifts"),-1,.2,true);}
        if(Left<80.&&J.Stage==2){J.Stage++;V.Add(TEXT("waiting"),-1,.1,true);}
        // The arrow points to the next bend, but the distance is measured along the boulevard.
        Mark(Road.P(FMath::Min(S+53.,J.TargetS),0.,2.7),nullptr,5);
        J.Distance=FMath::Max(.0,Left);
        break;}
    case B::Family:
        if(Ready)Jump(B::Confirm);break;
    case B::Confirm:
        J.Action=J.Path==1?TEXT("pay"):TEXT("stop");
        if(T>.16&&Action)Jump(B::Close);break;
    case B::Close:
        if(Ready)Jump(B::Record);break;
    case B::Record:
        J.Action=TEXT("record");
        if(T>.16&&Action)Jump(B::Flight);break;
    case B::Flight:
        if(T>3.51&&J.Stage==0){J.Stage=1;Sound(TEXT("Surge"));J.Pulse=.81;}
        if(Ready&&(T>18.8||J.bSkip&&T>.6))Jump(B::Ending);
        break;
    default:break;
    }
    J.bSkip=false;
}
void FTehran::Conversation(){
    auto& J=Story;
    if(!Player.bOnFoot||J.Beat==B::Scan||J.Beat==B::Chime||(J.Contact()||J.Free())&&!J.Action.IsEmpty())return;
    if(Cast.Talking()||EntryLock>0.)return;
    double Score=5.;
    for(int32 I=0;I<People.Num();I++){
        const auto& A=People[I];
        if(A.bHidden||A.bFrozen||FMath::Abs(A.P.Z-Player.Foot.Z)>1.046)continue;
        const FVector Head=A.P+FVector(0,0,A.Size*1.57);
        const double Dist=FVector::Distance(Head,Eye);
        if(Dist>(I==Shop.Baker?3.47:2.79))continue;
        if(I==Shop.Baker&&Shop.Inside(Player.Foot)<.91)continue;
        const double F=(Aim.Vector()|(Head-Eye).GetSafeNormal());
        if(F<.68)continue;
        const double Weight=Dist+6.53*(1.-F);
        if(Weight<Score){Score=Weight;J.Talker=I;}
    }
    if(J.Talker<0)return;
    J.Action=TEXT("talk");
    if(Interact()){
        auto& A=People[J.Talker];
        if(A.Role==0){
            if(J.Free()&&StreetTalk&&Menu.bShow){StreetTalk->Greet(*this,J.Talker);return;}
            const int32 N=FCString::Atoi(*A.Name.Right(2));
            Cast.Add(FString::Printf(TEXT("%s%d"),Wonder>.38?TEXT("glow"):TEXT("local"),N),J.Talker,.12);
        }else if(A.Role==1)Cast.Add(Wonder>.38?TEXT("sun"):TEXT("return"),J.Talker);
        else Cast.Add(Wonder>.38?TEXT("suns"):TEXT("melon"),J.Talker);
        A.Spoken++;A.Talk=.4;
    }
}
