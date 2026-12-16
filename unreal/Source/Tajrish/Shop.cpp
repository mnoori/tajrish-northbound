#include "Tehran.h"
using namespace TJ;

FVector FTehran::FPastryShop::Local(FVector P)const{
    P-=Origin;
    return FVector(P|X,P|Y,P.Z);
}
FVector FTehran::FPastryShop::Spot(double A,double B,double H)const{
    return Origin+X*A+Y*B+FVector(0.,0.,H);
}
double FTehran::FPastryShop::Inside(FVector P)const{
    if(!IsHere()||FVector::DistSquared2D(P,Origin)>86.)return .0;
    const FVector Q=Local(P);
    // The two shopfronts splay apart as one crosses the mat.
    const double Wall=FMath::Min(FMath::Min(1.46-.451*Q.X,2.78)-FMath::Abs(Q.Y),Q.X+7.67);
    return Ease((.35-Q.X)/1.54)*Ease(Wall/.37)*Ease((3.9-Q.Z)/.43);
}
double FTehran::FPastryShop::OpenAngle()const{
    return 90.5*Ease(Travel);
}
void FTehran::FPastryShop::Stock(FTehran& City){
    if(Flag(TEXT("TJCast"))||Flag(TEXT("TJFitting")))return;
    auto Lines=City.Rows(TEXT("Corner.tsv"));
    TArray<FString> V;
    if(Lines.Num()<3||Lines[0].ParseIntoArrayWS(V)!=7)return;
    auto N=[&](int I){return FCString::Atod(*V[I]);};
    Origin=FVector(N(0),N(1),N(6));
    Yaw=N(3);X=Forward(Yaw);Y=Right(Yaw);
    const double Half=N(5);
    if(Lines[1].ParseIntoArrayWS(V)!=3||Half<.61||Half>2.)return;
    Counter=FVector(N(0),N(1),N(2));
    Pivot=Half;
    for(int Index=0;Index<2;Index++){
        Leaf[Index]=City.Object(Index?TEXT("RightLeaf"):TEXT("LeftLeaf"),Spot(.032,Index?-Pivot:Pivot),FRotator(0,Yaw,0));
        Leaf[Index]->SetCullDistance(11900.f);
    }
    Baker=City.People.Num();
    auto& A=City.Person(TEXT("Local00"),15.,13.,Yaw-City.Road.Yaw(15.),0,1.);
    A.Body->SetStaticMesh(City.Model(TEXT("Masoud")));
    A.P=Counter;A.Yaw=Yaw;A.Offset=0.;
    const float Dye[]={.807f,.803f,.762f,.666f};
    A.Body->SetCustomPrimitiveDataFloatArray(12,MakeArrayView(Dye));
    A.Pose(0.);
    Serve(City,2);
}
void FTehran::FPastryShop::Serve(FTehran& City,int32 Index){
    if(!IsHere()||Index<0||Index>3)return;
    Treat=Index;
    const auto Name=FString::Printf(TEXT("Shirini%d"),Index);
    if(!Tray){
        const FVector P=Spot(-3.741,1.897,.782)-.077*Forward(Yaw-14.)-.063*Right(Yaw-14.);
        Tray=City.Object(Name,P,FRotator(0,Yaw-21.,0),FVector(.438));
        Tray->SetCullDistance(2200.f);
    }else{
        Tray->SetStaticMesh(City.Model(Name));
        City.Sound(TEXT("Samovar"),.62);
    }
}
void FTehran::FPastryShop::Step(FTehran& City,double Dt){
    if(!IsHere())return;
    Ring=FMath::Max(.0,Ring-Dt);
    const bool Visitor=City.Player.bOnFoot;
    // A walking visitor trips two beams. A quick approach trips the outer beam
    // first, allowing the door to open before a runner would reach the swing.
    bool Approach=false;
    if(Visitor){
        const auto Q=Local(City.Player.Foot);
        const double V=City.Player.FootVel|X;
        const bool Near=Q.X>=-1.72&&Q.X<=1.28&&FMath::Abs(Q.Y)<1.86;
        const bool Enter=Q.X>=0.&&Q.X<2.09+.498*FMath::Max(.0,-V)&&FMath::Abs(Q.Y)<1.25;
        const bool Leave=Q.X<.0&&Q.X>-2.08-.613*FMath::Max(.0,V)&&FMath::Abs(Q.Y)<1.48;
        Approach=Near||Enter||Leave;
    }
    Wait=Approach?1.49:FMath::Max(.0,Wait-Dt);
    const double Was=Travel;
    Travel=Clamp01(Travel+Dt*(Wait>0.?1./.886:-1./1.328));
    if(Was<.26&&Travel>=.26&&Ring<=0.){
        Ring=2.6;
        City.Sound(TEXT("Chandelier"),.54,.99+.027*FMath::Cos(City.Clock*3.27));
    }
}
void FTehran::FPastryShop::Render(){
    if(!IsHere()||Travel==Previous)return;
    Previous=Travel;
    const double Beta=OpenAngle();
    for(int Index=0;Index<2;Index++)
        Leaf[Index]->SetWorldRotation(FRotator(0.,Yaw+(Index?Beta:-Beta),0.));
}
bool FTehran::FPastryShop::Blocks(FVector P)const{
    if(!IsHere()||FVector::DistSquared2D(Origin,P)>4.2)return false;
    const auto Q=Local(P);
    if(FMath::Abs(Q.Z)>1.43)return false;
    // Capsule vs. the closest point on each moving stile. The pivot, clear
    // opening, travel angle and sign are identical to the rendered brasswork.
    const double A=Rad(OpenAngle());
    const double U=-FMath::Sin(A),V=-FMath::Cos(A);
    const double Dx=Q.X-.032,Dy=FMath::Abs(Q.Y)-Pivot;
    const double Along=FMath::Clamp(Dx*U+Dy*V,.0,Pivot);
    return FMath::Square(Dx-Along*U)+FMath::Square(Dy-Along*V)<.29*.29;
}
