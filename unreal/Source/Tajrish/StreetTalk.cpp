#include "Tehran.h"
#include "Local.h"
using namespace TJ;

namespace {
FString Cue(int32 Destination,int32 Resident){
    const TCHAR* Tag=TEXT("memory");
    switch(Destination){
    case -2:return TEXT("puffs");
    case -3:return TEXT("walnuts");
    case -4:return TEXT("roses");
    case 9:Tag=TEXT("pastry");break;
    case 0:Tag=TEXT("pool");break;
    case 1:Tag=TEXT("water");break;
    case 2:Tag=TEXT("deck");break;
    case 4:Tag=TEXT("great");break;
    case 7:Tag=TEXT("gate");break;
    case 8:Tag=TEXT("upstairs");break;
    }
    return FString::Printf(TEXT("%s%d"),Tag,Resident);
}
const TCHAR* Weather(int32 Id){
    return Id==1?TEXT("glow"):Id==2?TEXT("evening"):Id==3?TEXT("early"):TEXT("local");
}
}
void FStreetTalk::Greet(FTehran& Tehran,int32 Index){
    if(Active()||!Tehran.People.IsValidIndex(Index)||Tehran.Cast.Talking())return;
    auto& Person=Tehran.People[Index];
    if(Person.Role!=0)return;
    auto& MetHere=Met.FindOrAdd(Index);
    Scene=FConversation{};
    Scene.Who=Index;
    Scene.Person=FCString::Atoi(*Person.Name.Right(2));
    auto& Cast=Tehran.Cast;
    const auto Sky=Tehran.Hour.Index;
    auto Talk=FString::Printf(TEXT("%s%d"),Weather(Sky),Scene.Person);
    if(!Cast.Script.Contains(Talk))Talk=FString::Printf(TEXT("local%d"),Scene.Person);
    if(Index==Tehran.Shop.Baker)Talk=TEXT("counter");
    const auto* Item=Cast.Script.Find(Talk);
    if(!Item){Scene=FConversation{};return;}
    Scene.Actor=Item->Actor;
    const int32 Bit=1<<Sky;
    if(Index==Tehran.Shop.Baker||!(MetHere.Hours&Bit)){
        Cast.Add(Talk,Index,.171);
        MetHere.Hours|=Bit;
    }
    ++Person.Spoken;
    Person.Talk=.28;
    Offer(Tehran);
    if(!Cast.Talking()&&Scene.Choices.IsEmpty())Cast.Add(Talk,Index,.06);
    if(Tehran.bTesting)UE_LOG(LogTemp,Display,TEXT("TJ :: resident %d %s hour %d options %d"),Index,*Person.Name,Sky,Scene.Choices.Num());
}
void FStreetTalk::Offer(FTehran& Tehran){
    auto& Visited=Met.FindOrAdd(Scene.Who);
    Scene.Choices.Reset();
    if(Scene.Who==Tehran.Shop.Baker){
        for(int Id:{-2,-3,-4})if(Tehran.Cast.Script.Contains(Cue(Id,0)))Scene.Choices.Add(Id);
        return;
    }
    auto& P=Tehran.Player;
    auto Possible=[&](int32 Dest){
        if(!Tehran.Cast.Script.Contains(Cue(Dest,Scene.Person)))return false;
        if(Dest<0)return !(Visited.Topics&1);
        return Tehran.Places.IsValidIndex(Dest)&&Dest!=Tehran.Compass&&FVector::Dist(P.Foot,Tehran.Places[Dest].Location)>9.6;
    };
    if(Park.Locate(P.Foot)>=0){
        for(int32 GoalId:{8,7})if(Possible(GoalId))Scene.Choices.Add(GoalId);
    }else if(City.Locate(P.Foot)>=0){
        TArray<int32,TInlineAllocator<4>> Visit;
        const bool AfterRain=Tehran.Hour.Index==2;
        const bool Bazaar=P.Foot.X< -87.&&P.Foot.Y>70.;
        if(Bazaar)Visit={2,0,1,4};
        else if(P.Foot.X>27.&&P.Foot.Y>44.)Visit={0,4,2,1};
        else if(AfterRain)Visit={2,0,4,1};
        else if(Tehran.Hour.Index==3)Visit={1,2,4,0};
        else if(P.Foot.Y>108.)Visit={4,1,0,2};
        else Visit={4,2,1,0};
        Visit.Insert(9,Bazaar||Tehran.Hour.Index==3||P.Foot.Y<39.?1:2);
        // Residents remember places they have recommended during this visit.
        // Asking a second time surfaces another suggestion when one is available.
        for(int I=0;I<2;I++)for(int32 Id:Visit){
            bool Told=(Visited.Topics&(2<<Id))!=0;
            if((I==1)!=Told||!Possible(Id)||Scene.Choices.Num()>=2)continue;
            Scene.Choices.Add(Id);
        }
    }
    if(Possible(-1))Scene.Choices.Add(-1);
}
void FStreetTalk::Part(FTehran& Tehran,bool StopVoice){
    if(!Active())return;
    if(StopVoice)Tehran.Cast.Reset();
    if(Tehran.People.IsValidIndex(Scene.Who)){
        auto& A=Tehran.People[Scene.Who];
        A.Talk=.0;A.Lips=FVector2f::ZeroVector;
        A.Relax=FMath::Max(A.Relax,.53);
    }
    Scene=FConversation{};
    Tehran.EntryLock=FMath::Max(Tehran.EntryLock,.317);
}
bool FTehran::StreetChoice(){
    if(!StreetTalk||!StreetTalk->Active())return false;
    auto& S=*StreetTalk;auto& Q=S.Scene;
    if(Q.Time>.28&&(Hit(EKeys::F)||Hit(EKeys::Gamepad_FaceButton_Right))){
        S.Part(*this,true);return true;
    }
    if(!S.CanAnswer())return true;
    const FKey Num[]={EKeys::One,EKeys::Two,EKeys::Three};
    const FKey Pad[]={EKeys::Gamepad_LeftShoulder,EKeys::Gamepad_RightShoulder,EKeys::Gamepad_FaceButton_Bottom};
    for(int N=0;N<Q.Choices.Num();N++){
        const bool Controller=Hit(Pad[N]);
        if(!Hit(Num[N])&&!Controller)continue;
        Menu.bPad=Controller;
        const int Id=Q.Choices[N];
        auto& Past=S.Met.FindOrAdd(Q.Who);
        if(Id< -1)Shop.Serve(*this,-Id-2);
        else Past.Topics|=Id<0?1:2<<Id;
        Q.Answered=true;Q.Wait=0.;
        if(Id>=0)BeginDirection(Id);
        const FString Key=Cue(Id,Q.Person);
        Cast.Add(Key,Q.Who,.181);
        const bool Continue=Id==-1&&Q.Choices.Num()>1;
        if(Continue){Q.Answered=false;S.Offer(*this);}
        if(bTesting)UE_LOG(LogTemp,Display,TEXT("TJ :: ask %d %s destination %d %.2f m"),Q.Who,*Key,Id,Remaining);
        break;
    }
    return true;
}
void FTehran::StreetBeat(double Dt){
    if(!StreetTalk)return;
    auto& S=*StreetTalk;
    auto& Q=S.Scene;
    S.Found=FMath::Max(.0,S.Found-Dt);
    if(!Player.bOnFoot){
        S.Part(*this,true);
        if(Compass>=0||S.Found>0.)ResetDialogue();
        return;
    }
    if(Compass>=0){
        if(Hit(EKeys::Q)||Hit(EKeys::Gamepad_DPad_Left)){
            Compass=-1;Trail.Reset();Sound(TEXT("Tick"),.52);
        }else{
            S.Open+=Dt;
            TraceDirection();
            if(Trail.IsEmpty()&&Compass>=0){
                S.OffRoute+=Dt;
                if(S.OffRoute>5.3){Compass=-1;Trail.Reset();}
            }
        }
    }
    if(!S.Active())return;
    Q.Time+=Dt;
    auto& Person=People[Q.Who];
    const auto Position=Person.P+FVector(0.,0.,1.55*Person.Size);
    const double Dist=FVector::Dist(Eye,Position);
    if(Person.bHidden||Dist>4.11||FMath::Abs(Player.Foot.Z-Person.P.Z)>.94||
       (Q.Time>.49&&!Focus(Position,68.))){
        S.Part(*this,true);return;
    }
    if(!Cast.Talking()){
        if(Q.Answered||Q.Choices.IsEmpty()){
            Q.Leave+=Dt;
            if(Q.Leave>.689)S.Part(*this,false);
            return;
        }
        Q.Wait+=Dt;
    }
    if(Q.Wait>29.7){S.Part(*this,false);return;}
    StreetChoice();
}
void FStreetTalk::Frame(FTehran& Tehran,double Dt){
    // Keep first-person control and physical eye height. A gentle lens change
    // brings the resident forward without moving the player through scenery.
    const bool Look=Active()&&Tehran.Player.bOnFoot;
    double Target=Look&&Tehran.Pref.Motion&&Tehran.Menu.bShow?1.:.0;
    if(Look){
        const auto& P=Tehran.People[Scene.Who];
        const FVector At=P.P+FVector(.0,.0,P.Size*1.514);
        const FVector Delta=At-Tehran.Eye;
        const double Facing=Delta.GetSafeNormal()|Tehran.Aim.Vector();
        Target*=Ease((Facing-.774)/.185)*Ease((Delta.Size()-.687)/.581);
        Target*=1.-Ease(Scene.Leave/.649);
    }
    TurnTime=FMath::Lerp(TurnTime,Target,Follow(Look?5.45:10.6,Dt));
    if(Tehran.Player.bOnFoot&&Tehran.Fov>62.f){
        const double Tighten=Look&&Scene.Who==Tehran.Shop.Baker?38.:29.;
        Tehran.Fov-=float(Tighten*TurnTime);
    }
}
