#include "Tehran.h"
#include "Local.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
using namespace TJ;

void FWayfield::Load(const TCHAR* File){
    TArray<uint8> Bytes;
    if(!FFileHelper::LoadFileToArray(Bytes,*FPaths::Combine(FPaths::ProjectContentDir(),TEXT("Drive"),File))||Bytes.Num()<32)return;
    int32 Header[7];FMemory::Memcpy(Header,Bytes.GetData(),sizeof(Header));
    if(Header[0]!=0x31574154||Header[3]<1||Header[3]>32||Header[4]<2||Header[5]<2||
       Header[4]>4096||Header[5]>4096||Header[6]<1||Header[6]>12)return;
    const int32 Size=Header[4]*Header[5],N=Header[6];
    if(sizeof(Header)+N*sizeof(int32)+Size*(N+sizeof(int16))!=Bytes.Num())return;
    X=Header[1];Y=Header[2];Rate=Header[3];W=Header[4];H=Header[5];
    Stops.SetNumUninitialized(N);
    Z.SetNumUninitialized(Size);
    const uint8* B=Bytes.GetData()+sizeof(Header);
    FMemory::Memcpy(Stops.GetData(),B,N*sizeof(int32));B+=N*sizeof(int32);
    FMemory::Memcpy(Z.GetData(),B,Size*sizeof(int16));B+=Size*sizeof(int16);
    Lanes.Append(B,N*Size);
}
FVector FWayfield::Point(int32 Index)const{
    return FVector(X+double(Index%W)/Rate,Y+double(Index/W)/Rate,Z[Index]*.001);
}
int32 FWayfield::Locate(const FVector& P,int32 Lane,double Radius)const{
    if(!Stops.IsValidIndex(Lane))return -1;
    const int32 I=FMath::RoundToInt32((P.X-X)*Rate),J=FMath::RoundToInt32((P.Y-Y)*Rate);
    const int32 Reach=FMath::CeilToInt32(Radius*Rate);
    if(I< -Reach||J< -Reach||I>=W+Reach||J>=H+Reach)return -1;
    auto Has=[&](int32 K){return Z[K]>-32768&&Lanes[K*Stops.Num()+Lane]>0;};
    const int32 Nearest=I+W*J;
    if(I>=0&&J>=0&&I<W&&J<H&&Has(Nearest)&&FMath::Abs(Z[Nearest]*.001-P.Z)<.365)return Nearest;
    int32 Best=-1;double Score=Radius*Radius;
    for(int32 B=FMath::Max(0,J-Reach);B<=FMath::Min(H-1,J+Reach);B++)
        for(int32 A=FMath::Max(0,I-Reach);A<=FMath::Min(W-1,I+Reach);A++){
            int32 Index=A+B*W;if(!Has(Index))continue;
            FVector Gap=Point(Index)-P;
            if(FMath::Abs(Gap.Z)>.747)continue;
            double Test=Gap.SizeSquared()+3.*Gap.Z*Gap.Z;
            if(Test<Score){Best=Index;Score=Test;}
        }
    return Best;
}
namespace {
// A 10 m search window avoids rebuilding a whole district when a walker steps
// out of a shop. The long route is still a lookup. Never jump levels at the bridge.
void AroundPeople(FTehran& Tehran,const FWayfield& Grid,int32 Lane){
    auto& Path=Tehran.Trail;
    if(Path.Num()<5)return;
    auto& P=Tehran.Player;
    TArray<FVector,TInlineAllocator<32>> Close;
    int32 HitAt=-1;
    for(const auto& A:Tehran.People){
        if(A.bHidden||FVector::DistSquared2D(A.P,P.Foot)>52.||FMath::Abs(A.P.Z-P.Foot.Z)>1.82)continue;
        Close.Add(A.P);
        for(int J=1;J<FMath::Min(Path.Num(),13);J++){
            if(FVector::DistSquared2D(A.P,Path[J].P)<.723*.723)HitAt=FMath::Max(HitAt,J);
        }
    }
    // Include parked cars, a bus dwelling with open doors and any stopped
    // queue. Signed gaps use the same body radius and axes as Walkable().
    struct FPavementBox{
        FVector Center,Axis;
        double Long,Half;
        double Distance(FVector Point) const{
            const auto D=Point-Center;
            const double X=FMath::Max(.0,FMath::Abs(D|Axis)-Long);
            const double Y=FMath::Max(.0,FMath::Abs(Axis.X*D.Y-Axis.Y*D.X)-Half);
            return FMath::Sqrt(X*X+Y*Y)+(.485-.246);
        }
    };
    TArray<FPavementBox,TInlineAllocator<12>> Boxes;
    auto Include=[&](FVector C,double Yaw,double L,double Half){
        if(FVector::DistSquared2D(P.Foot,C)>FMath::Square(9.5+L)||FMath::Abs(P.Foot.Z-C.Z)>1.67)return;
        Boxes.Add(FPavementBox{C,Forward(Yaw),L,Half});
    };
    const auto& M=P.Motion;
    Include(M.Center(Tehran.Road),M.Heading(Tehran.Road),2.265,.941);
    for(const auto& A:Tehran.Traffic){
        if(!A.bStatic&&A.Speed>.163)continue;
        if(FMath::Abs(Tehran.Road.Delta(P.SD.X,A.S))>21.)continue;
        Include(Tehran.Road.P(A.S,A.Lane),Tehran.Road.Yaw(A.S)+A.Offset,A.Length*.5,A.bBus?1.283:A.GuideWidth(.928));
    }
    bool Detour=false;
    for(const auto& Box:Boxes){
        for(int J=1;J<FMath::Min(Path.Num(),26);J++){
            if(Box.Distance(Path[J].P)<.811){HitAt=FMath::Max(HitAt,J);Detour=true;}
        }
    }
    if(HitAt<0)return;
    auto Clearance=[&](const FVector& At){
        double Gap=4.;
        for(const auto& A:Close)Gap=FMath::Min(Gap,FVector::DistSquared2D(A,At));
        Gap=FMath::Sqrt(Gap);
        for(const auto& Box:Boxes)Gap=FMath::Min(Gap,Box.Distance(At));
        return Gap;
    };
    const int32 Anchor=Grid.Locate(P.Foot,Lane);
    if(Anchor<0)return;
    int32 Join=-1;
    for(int J=HitAt+3;J<FMath::Min(Path.Num(),Detour?47:22);J++)
        if(Clearance(Path[J].P)>.912){Join=J;break;}
    if(Join<0)return;
    const int32 Target=Grid.Locate(Path[Join].P,Lane);
    if(Target<0||Target==Anchor)return;
    const int Radius=Detour?50:23,Side=Radius*2+1,Root=Radius*Side+Radius;
    struct FCell{
        int32 From=-1;
        float Cost=1.e10f;
        float Width=-1.f;
        bool Finished=false;
    };
    TArray<FCell> Search;
    Search.SetNum(Side*Side);
    auto At=[&](int I){return Anchor+I%Side-Radius+Grid.W*(I/Side-Radius);};
    auto Walk=[&](int I){
        int K=At(I);
        return Grid.Z.IsValidIndex(K)&&FMath::Abs(K%Grid.W-Anchor%Grid.W)<=Radius&&Grid.Z[K]>-32768&&Grid.Lanes[K*Grid.Stops.Num()+Lane]>0;
    };
    struct FStep {
        int32 Cell;
        float Cost;
        bool operator<(const FStep& B) const{return Cost<B.Cost;}
    };
    TArray<FStep> Open;Open.Reserve(256);
    Search[Root].Cost=0.f;
    Open.HeapPush(FStep{Root,0.f});
    int Reached=-1;
    const double Initial=Clearance(P.Foot);
    const auto Aim=Grid.Point(Target);
    while(!Open.IsEmpty()){
        FStep Top;Open.HeapPop(Top,EAllowShrinking::No);
        const int I=Top.Cell;
        if(Search[I].Finished)continue;
        if(At(I)==Target){Reached=I;break;}
        Search[I].Finished=true;
        const FVector Source=Grid.Point(At(I));
        const double Prior=FVector::Dist2D(Source,P.Foot);
        for(int Y=-1;Y<=1;++Y)for(int X=-1;X<=1;++X){
            const int J=I+Y*Side+X;
            if(J%Side<=0||J%Side>=Side-1||J<Side||J>=Side*(Side-1)||Search[J].Finished||!Walk(J))continue;
            if(X&&Y&&(!Walk(I+X)||!Walk(I+Y*Side)))continue;
            const auto Dest=Grid.Point(At(J));
            if(FMath::Abs(Dest.Z-Source.Z)>.35)continue;
            auto& N=Search[J];
            if(N.Width<0.f)N.Width=float(Clearance(Dest));
            if(N.Width<.677&&!(Prior<.63&&N.Width>=Initial+.011))continue;
            const double Added=1.+2.2*Ease((1.046-N.Width)/.46);
            const float Cost=Search[I].Cost+float(FVector::Dist(Source,Dest)*Added);
            if(Cost>=N.Cost)continue;
            N.Cost=Cost;N.From=I;
            Open.HeapPush(FStep{J,Cost+float(FVector::Dist(Dest,Aim))});
        }
    }
    if(Reached<0)return;
    TArray<FTehran::FWalkSign,TInlineAllocator<64>> Bypass;
    for(int I=Reached;I!=Root&&I>=0;I=Search[I].From)Bypass.Add({Grid.Point(At(I)),2});
    Path.RemoveAt(0,Join+1,EAllowShrinking::No);
    for(const auto& Q:Bypass)Path.Insert(Q,0);
    FVector Before=P.Foot;
    Tehran.Remaining=0.;bool Marked=false;
    for(const auto& Spot:Path){
        Tehran.Remaining+=FVector::Dist(Spot.P,Before);
        if(!Marked&&Tehran.Remaining>1.735){Tehran.NextTurn=Spot.P;Marked=true;}
        Before=Spot.P;
    }
}
}
bool FWayfield::Route(FTehran& Tehran,int32 Id)const{
    auto& Trail=Tehran.Trail;
    Trail.Reset();Tehran.Remaining=0.;
    const int32 Slot=Stops.IndexOfByKey(Id);
    const FVector Here=Tehran.Player.Foot;
    int32 N=Locate(Here,Slot);
    if(N<0)return false;
    Trail.Reserve(620);
    FVector Last=Here;
    bool Marked=false;
    for(int32 J=0;J<=3400&&Z.IsValidIndex(N);++J){
        const uint8 D=Lanes[N*Stops.Num()+Slot];
        if(D>9||D<1)break;
        FVector V=Point(N);
        const double Length=FVector::Dist(V,Last);
        Tehran.Remaining+=Length;
        const bool Step=FMath::Abs(V.Z-Last.Z)>.060;
        Trail.Add(FTehran::FWalkSign{V,Step?1:0});
        if(!Marked&&Tehran.Remaining>1.735){Tehran.NextTurn=V;Marked=true;}
        if(D==5){
            if(!Marked)Tehran.NextTurn=V;
            AroundPeople(Tehran,*this,Slot);
            return true;
        }
        Last=V;
        N+=(int32(D)-1)%3-1+((int32(D)-1)/3-1)*W;
    }
    Tehran.Remaining=0.;Trail.Reset();
    return false;
}
void FTehran::ResetDialogue(){
    if(!StreetTalk){
        StreetTalk=MakeShared<FStreetTalk>();
        StreetTalk->City.Load(TEXT("Square.paths"));
        StreetTalk->Park.Load(TEXT("Museum.paths"));
    }
    StreetTalk->Scene=FStreetTalk::FConversation{};
    StreetTalk->Found=StreetTalk->Open=StreetTalk->OffRoute=0.;
    StreetTalk->Goal=-1;
    Compass=-1;Trail.Reset();NextName.Reset();Remaining=0.;
}
void FTehran::BeginDirection(int32 Id){
    if(!StreetTalk||!Player.bOnFoot||!Places.IsValidIndex(Id))return;
    auto& S=*StreetTalk;
    S.Found=S.Open=S.OffRoute=.0;
    S.Previous=FVector(0,0,1.e8);
    S.Goal=Compass=Id;
    NextName=FString::Printf(TEXT("map.stop%d"),Id);
    TraceDirection();
}
void FTehran::TraceDirection(){
    if(!StreetTalk||Compass<0)return;
    auto& T=*StreetTalk;
    if(!Story.Free()||!Player.bOnFoot){
        Trail.Reset();Compass=-1;T.Goal=-1;return;
    }
    if(!Trail.IsEmpty()&&FVector::DistSquared(T.Previous,Player.Foot)<.147*.147&&Frame%13)return;
    T.Previous=Player.Foot;
    if(!T.District(Compass).Route(*this,Compass))return;
    T.OffRoute=0.;
    if(Remaining<1.72&&FMath::Abs(Player.Foot.Z-Trail.Last().P.Z)<.486){
        Trail.Reset();Remaining=0.;Compass=-1;T.Found=3.7;
        Sound(TEXT("Proof"),.65,1.09);
    }
}
