#include "Valiasr.h"
#include "Tehran.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
using namespace TJ;

void FValiasr::Init(const TArray<FString>& Rows,const TArray<FString>& Markers){
    TArray<FString> V;
    const auto a=[&](int32 I){return FCString::Atod(*V[I]);};
    if(Markers.IsEmpty() || Markers[0].ParseIntoArray(V,TEXT("\t"))<6)return;
    L=a(0);Step=a(1);TurnA=a(2);TurnB=a(3);Plaza=a(4);Canopy=a(5);
    Extra=V.Num()>=10?a(8):0.;Museum=V.Num()>=10?a(9):0.;
    Survey=false;Added=ParkwaySouth=ParkwayNorth=Vanak=.0;
    if(V.Num()>=14){
        Added=a(10);ParkwaySouth=a(11);ParkwayNorth=a(12);Vanak=a(13);
        Survey=L>12000.&&Added>9000.&&FMath::Abs(Added+3530.287312-L)<.01&&
            ParkwaySouth>1000.&&ParkwaySouth<Vanak&&Vanak<ParkwayNorth&&ParkwayNorth<L;
    }
    Samples.Reset();
    for(auto& Row:Rows){
        if(Row.ParseIntoArray(V,TEXT("\t"))<6)continue;
        Samples.Add({FVector2D(a(1),a(2)),FVector2D::ZeroVector,a(3),a(4),a(5)});
    }
    if(!Samples.IsEmpty())Samples.Pop();
    const int32 N=Samples.Num();
    if(N==0)return;
    Step=L/N;
    for(int32 I=0;I<N;++I)Samples[I].T=(Samples[(I+1)%N].P-Samples[(I+N-1)%N].P).GetSafeNormal();
}
FValiasr::FStation FValiasr::Sample(double S)const{
    if(Samples.IsEmpty())return {FVector2D::ZeroVector,FVector2D(1,0),0.,4.82,4.6};
    const double F=Wrap(S)/Step;
    const int32 I=FMath::Min(FMath::FloorToInt32(F),Samples.Num()-1);
    const double U=F-I;
    const auto& A=Samples[I];
    const auto& B=Samples[(I+1)%Samples.Num()];
    FStation Result;
    Result.P=FMath::CubicInterp(A.P,Step*A.T,B.P,Step*B.T,U);
    Result.T=FMath::Lerp(A.T,B.T,U).GetSafeNormal();
    Result.K=FMath::Lerp(A.K,B.K,U);
    Result.Outside=FMath::Lerp(A.Outside,B.Outside,U);
    Result.Inside=FMath::Lerp(A.Inside,B.Inside,U);
    return Result;
}
double FValiasr::Elevation(double Y){
    const double T=-Y;
    return 14.9*Ease(T/269.)-2.25*Ease((T-253.)/100.)+3.18*Ease((T-343.)/113.)-2.45*Ease((T-443.)/110.);
}
bool FValiasr::LoadGrade(){
    TArray<uint8> Bytes;
    const auto File=FPaths::Combine(FPaths::ProjectContentDir(),TEXT("Drive/Corridor/Grade.bin"));
    if(!Survey||!FFileHelper::LoadFileToArray(Bytes,*File)||Bytes.Num()<20)return false;
    FMemory::Memcpy(&GridW,Bytes.GetData(),4);
    FMemory::Memcpy(&GridH,Bytes.GetData()+4,4);
    FMemory::Memcpy(&GridX,Bytes.GetData()+8,4);
    FMemory::Memcpy(&GridY,Bytes.GetData()+12,4);
    FMemory::Memcpy(&GridStep,Bytes.GetData()+16,4);
    if(GridW<2||GridH<2||GridW>12000||GridH>12000||GridStep<=0.f||
        !FMath::IsFinite(GridStep)||!FMath::IsFinite(GridX)||!FMath::IsFinite(GridY)||
        int64(GridW)*GridH*4+20!=Bytes.Num())return false;
    GradeGrid.SetNumUninitialized(GridW*GridH);
    FMemory::Memcpy(GradeGrid.GetData(),Bytes.GetData()+20,Bytes.Num()-20);
    for(float Z:GradeGrid)if(!FMath::IsFinite(Z)){GradeGrid.Reset();return false;}
    return true;
}
double FValiasr::Grade(FVector2D XY)const{
    if(Survey&&XY.X< -960.&&!GradeGrid.IsEmpty()){
        const double Fx=(XY.X-GridX)/GridStep,Fy=(XY.Y-GridY)/GridStep;
        const int32 I=FMath::FloorToInt32(Fx),J=FMath::FloorToInt32(Fy);
        if(I>=0&&J>=0&&I+1<GridW&&J+1<GridH){
            const int32 A=I*GridH+J,B=A+GridH;
            const double Z0=GradeGrid[A]+(Fy-J)*(GradeGrid[A+1]-GradeGrid[A]);
            const double Z1=GradeGrid[B]+(Fy-J)*(GradeGrid[B+1]-GradeGrid[B]);
            return Z0+(Fx-I)*(Z1-Z0);
        }
    }
    const double Z=Elevation(XY.Y);
    if(!Long()||XY.Y>=-351.||XY.X>=-92.)return Z;
    // Integrated linear grade transitions. Synchronized with FerdowsRoute.height.
    auto Ramp=[](double X,double W){
        const double T=FMath::Clamp(X,0.,W);
        return .5*T*T/W+FMath::Max(0.,X-W);
    };
    const double U=-XY.X;
    const double Fall=3.65*Ease((U-92.)/144.)-.037*Ramp(U-182.,85.)+.0098*Ramp(U-403.,175.);
    return Z+Ease((-XY.Y-351.)/145.)*Fall;
}
double FValiasr::Crown(double D){return -.012*(FMath::Sqrt(D*D+.36)-.6);}
FVector FValiasr::P(double S,double D,double Z,bool Pavement)const{
    const auto A=Sample(S);
    const auto Q=A.P+D*FVector2D(-A.T.Y,A.T.X);
    return FVector(Q,Grade(Q)+Z+(Pavement?.158+Crown(4.82):Crown(D)));
}
double FValiasr::Yaw(double S)const{
    const auto A=Sample(S);
    return Deg(FMath::Atan2(A.T.Y,A.T.X));
}
double FValiasr::Pitch(double S,double D)const{
    return (P(S+.10,D)-P(S-.10,D)).Rotation().Pitch;
}
FRotator FValiasr::Pose(double S,double D)const{
    return FRotator(Pitch(S,D),Yaw(S),-Deg(FMath::Atan((P(S,D+.25).Z-P(S,D-.25).Z)*2.)));
}
FVector2D FValiasr::Project(FVector Point,double Near,double Search)const{
    const FVector2D X(Point);
    const int32 N=Samples.Num();
    if(N==0)return FVector2D(0,0);
    int32 Mid=FMath::RoundToInt32(Wrap(Near)/Step);
    const int32 Limit=FMath::Min(N/2+1,FMath::CeilToInt32(Search/Step)+1);
    double S=Near,Best=DBL_MAX;
    for(int32 I=Mid-Limit;I<=Mid+Limit;++I){
        const int32 J=(I+N)%N;
        const double D=FVector2D::DistSquared(Samples[J].P,X);
        if(D<Best){Best=D;S=J*Step;}
    }
    for(int32 I=0;I<3;++I){
        const auto A=Sample(S);
        S+=FMath::Clamp(FVector2D::DotProduct(X-A.P,A.T),-1.,1.);
    }
    const auto A=Sample(S);
    return FVector2D(Wrap(S),FVector2D::DotProduct(X-A.P,FVector2D(-A.T.Y,A.T.X)));
}
