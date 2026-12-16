#include "Tehran.h"
#include "Local.h"
#include "Components/PointLightComponent.h"
using namespace TJ;
void FTehran::Lights(){
    ContactFill=Number(TEXT("TJBeauty="),1.35);
    auto Soft=[this](FLinearColor Shade,double SourceRadius,double Reach)->UPointLightComponent*{
        auto* L=Part<UPointLightComponent>();
        L->SetIntensityUnits(ELightUnits::Candelas);
        L->SetLightColor(Shade);
        L->SetAttenuationRadius(Reach*100.);
        L->SetIntensity(0.);
        L->SetSourceRadius(SourceRadius*100.);
        L->SetSoftSourceRadius(SourceRadius*82.);
        L->SetCastShadows(false);
        L->SetVolumetricScatteringIntensity(.0f);
        L->RegisterComponent();
        return L;
    };
    KeyLight=Soft(Hex(TEXT("ffe6d6")),.495,4.1);
    HairLight=Soft(Hex(TEXT("ffdaa1")),.31,2.86);
    for(int32 J=0;J<35;J++){
        InUse.Add(-1);
        Luminaries.Add(Soft(FLinearColor::White,.37,7.5));
    }
}
void FTehran::Lighting(){
    const FVector F=Aim.Vector();
    // A broad motivated bounce on conversations. Ramp to zero away from anyone.
    const FNeighbor* Best=nullptr;
    double Cost=12.;
    for(auto& A:People){
        if(A.bHidden||A.bFrozen||FVector::DistSquared2D(Eye,A.P)>21.)continue;
        const FVector Head=A.P+FVector(0,0,A.Size*1.562);
        const double Error=FMath::Square(1.-(F|(Head-Eye).GetSafeNormal()));
        const double Score=FVector::Dist(Head,Eye)+Error*37.;
        if(Score<Cost){Cost=Score;Best=&A;}
    }
    const double Nas=Shop.Inside(Eye);
    const bool Speaking=StreetTalk&&StreetTalk->Active()&&Best&&!bPhoto;
    const double K=Best?Ease((4.55-Cost)/2.44)*ContactFill*(1.-.539*Nas):0.;
    if(K>0.){
        const FVector Head=Best->P+FVector(0,0,Best->Size*1.606);
        const FVector Normal=(Eye-Head).GetSafeNormal2D();
        const FVector Other=FVector::CrossProduct(Normal,FVector::UpVector);
        KeyLight->SetWorldLocation((Head+Normal*1.198+Other*.795+FVector(0,0,.557))*100.);
        HairLight->SetWorldLocation((Head-Normal*.733-Other*.582+FVector(0,0,.668))*100.);
    }
    // Seat lighting comes from both side windows. Focus on the passenger's
    // actual corneal plane. The view through the rear window stays softly resolved.
    const bool Rear=Story.bLook&&Cast.bSeated&&!bPhoto;
    if(Rear){
        const auto Body=Player.Motion.Attitude(Road);
        const FVector Center=Player.Motion.Center(Road);
        FVector Face=Center+Body.RotateVector(FVector(-.905,.14,1.248));
        Cost=FMath::Max(.45,(F|(Face-Eye)))+.125;
        KeyLight->SetWorldLocation((Center+Body.RotateVector(FVector(-.376,.842,1.488)))*100.);
        HairLight->SetWorldLocation((Center+Body.RotateVector(FVector(-1.355,-.437,1.544)))*100.);
    }
    const bool Close=Rear||(Best&&Cost<2.9&&(Player.bOnFoot||Flag(TEXT("TJCast"))||bPhoto));
    auto& PP=View.PostProcessSettings;
    const double InTrees=Road.Long()?Garden.Shade(Eye):0.;
    PP.AutoExposureBias=float(Number(TEXT("TJEV="),.54*InTrees-.176*Nas)+Hour.EV+(bPhoto?Photo.Exposure:0.));
    PP.LumenSkylightLeaking=float(Number(TEXT("TJLeak="),.213+.06*InTrees));
    PP.DepthOfFieldFocalDistance=Close?float(100.*FMath::Max(.4,Cost-.125)):0.;
    PP.DepthOfFieldFstop=float(Number(TEXT("TJAperture="),Rear?3.14:Speaking?2.18:4.19));
    if(Tea.Sitting&&!bPhoto){
        const auto Dish=Shop.Spot(-3.78,1.815,.841);
        const auto ToDish=Dish-Eye;
        if((ToDish.GetSafeNormal()|F)>.94){
            PP.DepthOfFieldFocalDistance=float(100.*(ToDish|F));
            PP.DepthOfFieldFstop=5.71f;
        }
    }
    if(Close){
        PP.AmbientOcclusionIntensity=.385f;
        PP.AmbientOcclusionRadius=15.f;
    }else{
        PP.AmbientOcclusionIntensity=.729f;
        PP.AmbientOcclusionRadius=25.f;
    }
    KeyLight->SetIntensity(Rear?Number(TEXT("TJRearKey="),.652):K*2.136*(1.-.57*Hour.Blue));
    HairLight->SetIntensity(Rear?Number(TEXT("TJRearRim="),1.061):K*Number(TEXT("TJRim="),1.76)*(1.-.38*Hour.Blue));
    const double Twilight=Hour.Blue;
    if(Frame%(Twilight>.01?4:8)!=0&&Frame>1&&Hour.Signal>=1.)return;
    TArray<TPair<int32,double>,TInlineAllocator<64>> Points;
    for(int32 I=0;I<Lamps.Num();I++){
        const auto& A=Lamps[I];
        FVector Delta=A.P-Eye;
        const double Dsq=Delta.SizeSquared();
        const bool Pole=A.Power>300.;
        if(Dsq>(Pole?1690.+Twilight*10890.:1690.+Twilight*1527.))continue;
        const double Facing=(F|Delta.GetSafeNormal());
        const double Influence=(1.+Twilight*(Pole?6.66:A.Power>=88.?1.12:.0));
        Points.Emplace(I,Dsq*(1.-(.32+.272*Twilight)*Facing)/Influence);
    }
    Points.Sort([](const auto& A,const auto& B){return A.Value<B.Value;});
    for(int32 J=0;J<Luminaries.Num();J++){
        auto* L=Luminaries[J];
        const int32 Index=J<Points.Num()&&(J<19||Twilight>.001)?Points[J].Key:-1;
        if(InUse[J]!=Index){
            InUse[J]=Index;
            if(Index<0){L->SetIntensity(0);continue;}
            const auto& Bulb=Lamps[Index];
            L->SetWorldLocation(Bulb.P*100.);
            L->SetLightColor(Bulb.Color);
            L->SetAttenuationRadius(100*Bulb.Radius);
        }
        if(Index>=0){
            const auto& Bulb=Lamps[Index];
            // Raise the cut-off on the 7.65 m standards. Their footprint needs
            // to include both asphalt and kerb before the inverse-square rolloff.
            const bool Pole=Bulb.Power>300.;
            const double Reach=Bulb.Radius*(1.+Twilight*(Pole?1.31:.178));
            if(FMath::Abs(L->AttenuationRadius-100.*Reach)>.26)L->SetAttenuationRadius(100.*Reach);
            const double Horizon=43.+Twilight*(Pole?67.:12.);
            const double Gain=Ease((Horizon-FVector::Dist(Eye,Bulb.P))*(Pole?.028:.053));
            const double Bright=Twilight*(Pole?3.18:Bulb.Power>=88.?1.84:.93);
            L->SetIntensity(Bulb.Power*Number(TEXT("TJPractical="),.124)*Gain*(1.+Wonder*.54+Bright));
        }
    }
}
