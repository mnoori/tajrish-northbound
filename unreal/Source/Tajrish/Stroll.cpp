#include "Tehran.h"
#include "MotorCourt.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
using namespace TJ;
namespace
{
bool InsideRect(FVector2D Point,FVector2D Center,FVector2D Axis,double W,double H,double Radius){
    FVector2D Q=Point-Center;
    const double U=FMath::Max(.0,FMath::Abs(Q.X*Axis.X+Q.Y*Axis.Y)-W);
    const double V=FMath::Max(.0,FMath::Abs(Q.X*Axis.Y-Q.Y*Axis.X)-H);
    return U*U+V*V<Radius*Radius;
}
}
void FTehran::FBridge::Load(const TArray<FVector>& Survey){
    if(Survey.Num()!=4||Survey[2].Z<=0.||Survey[1].Y<3.||Survey[1].Z<.35)return;
    Center=Survey[0];
    T=FVector2D(Forward(Survey[1].X));
    HalfSpan=Survey[1].Y;HalfStair=Survey[1].Z;
    HalfDeck=Survey[2].X;Landing=Survey[2].Y;Flight=Survey[2].Z;
    Base=Survey[3].X;Rise=Survey[3].Y;Start=Survey[3].Z;
}
FTehran::FBridge::EFloor FTehran::FBridge::Project(FVector Point,double& Surface)const{
    if(HalfSpan<=0.||FMath::Abs(Point.X-Center.X)>25.||FMath::Abs(Point.Y-Center.Y)>25.)return EFloor::Outside;
    const FVector2D Q(Point-Center);
    const double X=FVector2D::DotProduct(Q,T),Y=FMath::Abs(Q.Y*T.X-Q.X*T.Y);
    const double Side=FMath::Abs(Y-HalfSpan);
    constexpr double Margin=.295;
    const double DeckZ=Base+Rise*2.;
    // A rounded turn at the open end keeps the movement continuous from ramp to deck.
    if(Point.Z>DeckZ-.89 && X>=-HalfDeck+Margin&&X<=HalfDeck-Margin&&Y<=HalfSpan+HalfStair-Margin){
        Surface=DeckZ;return EFloor::Deck;
    }
    const double First=FMath::Clamp((X-Start)/Flight,0.,1.);
    const double Second=FMath::Clamp((X-Start-Flight-Landing)/Flight,0.,1.);
    const double Z=Base+Rise*(First+Second);
    if(Side<=HalfStair-Margin&&X>=Start-.024&&X<=HalfDeck-Margin&&FMath::Abs(Z-Point.Z)<.447){
        Surface=Z;return EFloor::Deck;
    }
    if(Point.Z>Base+.29&&Y<=HalfSpan+HalfStair+.836&&X>=Start-.53&&X<=HalfDeck+.782)return EFloor::Blocked;
    // The stair stringers and end columns obstruct the sidewalk, not the lanes beneath the deck.
    if(Side<=HalfStair+.253&&X>=Start&&X<=HalfDeck+.213)return EFloor::Blocked;
    return EFloor::Outside;
}
void FTehran::FFootGrid::Load(const TCHAR* Source){
    TArray<uint8> Bytes;
    if(!FFileHelper::LoadFileToArray(Bytes,*FPaths::Combine(FPaths::ProjectContentDir(),Source))||Bytes.Num()<24)return;
    int32 Header[6];
    FMemory::Memcpy(Header,Bytes.GetData(),sizeof(Header));
    const int32 W=Header[4],H=Header[5];
    if(Header[0]!=0x35574a54||W<2||H<2||W>8192||H>8192||Header[3]<1||Header[3]>64||Bytes.Num()!=24+W*H*2)return;
    X=Header[1];Y=Header[2];Rate=Header[3];Cols=W;Rows=H;
    Height.SetNumUninitialized(W*H);
    FMemory::Memcpy(Height.GetData(),Bytes.GetData()+24,W*H*2);
    UE_LOG(LogTemp,Display,TEXT("TJ :: outdoor grid %d x %d, %.2f cm"),W,H,100./Rate);
}
bool FTehran::FFootGrid::Query(FVector2D XY,double& Z) const{
    if(Height.IsEmpty())return false;
    const double U=(XY.X-X)*Rate,V=(XY.Y-Y)*Rate;
    const int32 Col=FMath::FloorToInt32(U),Row=FMath::FloorToInt32(V);
    if(Col<0||Row<0||Col>=Cols-1||Row>=Rows-1)return false;
    const int32 K=Col+Row*Cols;
    const double A=Height[K],B=Height[K+1],C=Height[K+Cols],End=Height[K+1+Cols];
    if(FMath::Min(FMath::Min(A,B),FMath::Min(C,End))< -32767.)return false;
    Z=.001*FMath::Lerp(FMath::Lerp(A,B,U-Col),FMath::Lerp(C,End,U-Col),V-Row);
    return true;
}
FVector2D FTehran::GroundNear(FVector Point,double S)const{
    auto G=Road.Project(Point,S,11.);
    if(G.Y<-3.25||G.Y>9.7){
        // Street, opposite curb and the plaza share the same walking surface.
        auto Other=Road.Project(Point,0,Road.L*.5);
        const double Current=FVector2D::DistSquared(FVector2D(Point),Road.Sample(G.X).P);
        const double Remote=FVector2D::DistSquared(FVector2D(Point),Road.Sample(Other.X).P);
        if(Remote+.06<Current)G=Other;
    }
    return G;
}
double FTehran::Ground(double S,double Dst)const{
    auto C=Road.Sample(S);
    FVector2D XY=C.P+FVector2D(-C.T.Y,C.T.X)*Dst;
    double AtPavement=0.;
    if(Dst>C.Outside+.26&&Sidewalk(XY,AtPavement))return AtPavement;
    double Z=Road.Grade(XY);
    if(Road.Long()&&Dst< -3.6&&FMath::Abs(Road.Delta(S,Road.Crossover(S)))<13.){
        bool Found=false;
        const auto Layer=Roadbed::Circuit(true,Road.Survey);
        const double Paved=Roadbed::Height(Layer,XY,Z,Found);
        if(Found)return Paved;
    }
    if(Dst<-C.Inside+.11)return Z+FMath::Lerp(.12,FValiasr::Crown(Dst),Ease((Dst+C.Inside+.15)/.26));
    if(Dst>C.Outside-.16)return Z+FMath::Lerp(FValiasr::Crown(FMath::Min(Dst,C.Outside)),.158+FValiasr::Crown(4.82),Ease((Dst-C.Outside+.16)/.33));
    return Z+FValiasr::Crown(Dst);
}
bool FTehran::Walkable(FVector Point,double S,const FNeighbor* Ignore) const{
    FVector2D Q=GroundNear(Point,S);
    double SideZ=0.;
    const auto Crossing=Bridge.Project(Point,SideZ);
    if(Crossing==FBridge::EFloor::Blocked)return false;
    if(Crossing==FBridge::EFloor::Deck)return true;
    if(Q.Y>10.05&&!Sidewalk(FVector2D(Point),SideZ))return false;
    if(Shop.Blocks(Point))return false;
    if(Q.Y>4.84&&MotorCourt::Blocks(*this,Point))return false;
    if(Q.Y<-6.35 && Q.X<Road.At(1037.) && !Road.IsTurn(Q.X,45.))return false;
    const auto XY=FVector2D(Point);
    constexpr double Radius=.246;
    // The pedestrian solver handles swept personal space. It needs a
    // separate test of fixed objects while evaluating a possible sidestep.
    if(!Ignore)for(const auto& A:People)if(!A.bHidden&&FVector::DistSquared2D(A.P,Point)<FMath::Square(.485))return false;
    for(const auto& B:Obstacles){
        if(FMath::Abs(XY.X-B.Center.X)+FMath::Abs(XY.Y-B.Center.Y)>2*(B.Extent.X+B.Extent.Y+.65))continue;
        if(InsideRect(XY,B.Center,B.Axis,B.Extent.X,B.Extent.Y,Radius))return false;
    }
    if(!Story.Test()&&Story.Rooz.SizeSquared()>1.&&Story.Beat!=EBeat::Return&&FVector::DistSquared2D(Point,Story.Rooz)<.695*.695)return false;
    const auto& M=Player.Motion;
    if(InsideRect(XY,FVector2D(M.Center(Road)),FVector2D(Forward(M.Heading(Road))),Player.Bike.Active?.984:2.265,Player.Bike.Active?.562:.941,Radius))return false;
    for(const auto& A:Traffic){
        if(FMath::Abs(Road.Delta(Q.X,A.S))>12.)continue;
        if(A.Loose){
            if(InsideRect(XY,FVector2D(A.Shifted),FVector2D(Forward(A.Heading)),A.Length*.5,A.GuideWidth(.928),Radius))return false;
        }else if(InsideRect(XY,FVector2D(Road.P(A.S,A.Lane)),(A.bBus||A.bCycle)?FVector2D(Forward(Road.Yaw(A.S)+A.Offset)):Road.Sample(A.S).T,A.Length*.5,A.bBus?1.283:A.GuideWidth(.928),Radius))return false;
    }
    return true;
}
void FTehran::SwitchMode(){
    if(EntryLock>0.)return;
    auto& P=Player;auto& M=P.Motion;
    if(P.bOnFoot){
        if(FVector::Dist2D(P.Foot,M.Center(Road))<4.55)ReturnToCar();
        return;
    }
    if(FMath::Abs(M.Vel)>.35){P.bPullOver=!P.bPullOver;return;}
    P.bPullOver=false;
    M.Vel=0;M.Accel=M.Roll=M.Nose=M.Lat=0;
    P.FootVel=FVector::ZeroVector;
    bool Found=false;
    for(double Long:{.15,-.65,-1.35,1.2,-2.92,2.97}){
        for(double ExitSign:{1.,-1.}){
            double Dir=Story.Beat==EBeat::Square?-ExitSign:ExitSign;
            double Side=(P.Bike.Active?1.039:1.53)*Dir;
            FVector Q=M.Center(Road)+Right(M.Heading(Road))*Side+Forward(M.Heading(Road))*Long;
            if(!Walkable(Q,M.S))continue;
            if(Story.Beat==EBeat::Square&&Dir>0.&&Long>-2.)continue;
            P.Foot=Q;P.SD=GroundNear(Q,M.S);P.Foot.Z=Ground(P.SD.X,P.SD.Y);
            P.Yaw=M.Heading(Road)+16.*Dir;
            Found=true;break;
        }
        if(Found)break;
    }
    if(!Found)return;
    if(M.WorldPose)Street.PauseCar(*this);
    bAuto=false;
    P.Pitch=-3.;P.Bounce=0.;P.bOnFoot=true;P.bCameraSeed=true;
    TrafficPause=.52;EntryLock=.32;
}
void FTehran::ReturnToCar(){
    auto& P=Player;auto& M=P.Motion;
    P.bOnFoot=false;P.bPullOver=false;P.bCameraSeed=true;
    P.Yaw=P.Pitch=0.;
    if(!M.WorldPose&&!P.bGuided&&FMath::Abs(M.Psi)>.46)M.Psi=0;
    M.Steer=0;M.Vel=0.;M.GuidedD=M.D;
    EntryLock=.24;
}
void FTehran::OnFoot(double Dt){
    Shop.Step(*this,Dt);
    auto& P=Player;auto& I=P.Input;
    double Pace=I.Run?4.83:2.46;
    FVector InputDir=Forward(P.Yaw)*(I.Gas-I.Brake)+Right(P.Yaw)*I.Turn;
    InputDir=InputDir.GetClampedToMaxSize(1.);
    P.FootVel=FMath::Lerp(P.FootVel,InputDir*Pace,Follow(13.,Dt));
    const auto Old=P.Foot;
    FVector Next=Old+P.FootVel*Dt;
    if(Walkable(Next,P.SD.X))P.Foot=Next;
    else{
        // Slide parallel to the obstruction. Separate passes let the walker slip round a tree naturally.
        FVector A(Next.X,Old.Y,Old.Z);
        if(Walkable(A,P.SD.X))P.Foot=A;
        FVector B(P.Foot.X,Next.Y,Old.Z);
        if(Walkable(B,P.SD.X))P.Foot=B;
    }
    P.SD=GroundNear(P.Foot,P.SD.X);
    double Terrain=0.;
    if(Bridge.Project(P.Foot,Terrain)!=FBridge::EFloor::Deck){
        if(P.SD.Y<10.05||!Sidewalk(FVector2D(P.Foot),Terrain))Terrain=Ground(P.SD.X,P.SD.Y);
    }
    P.Foot.Z=FMath::Lerp(P.Foot.Z,Terrain,Follow(27.,Dt));
    double Dst=FVector::Dist2D(P.Foot,Old);
    P.Bob+=Dst*(I.Run?2.94:3.67);P.Bounce=FMath::Lerp(P.Bounce,Clamp01(Dst/(2.43*Dt)),Follow(9.,Dt));
}
