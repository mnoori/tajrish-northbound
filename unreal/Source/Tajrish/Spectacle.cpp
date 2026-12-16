#include "Tehran.h"
#include "Components/PointLightComponent.h"

using namespace TJ;
using B=EBeat;
using Q=FJourney;

namespace {
void Show(USceneComponent* Stage,bool Visible){
    if(Stage->IsVisible()!=Visible)Stage->SetVisibility(Visible,true);
}
struct FOrbitBird {
    USceneComponent* Hull=nullptr;
    USceneComponent* Arm[2]={};
    USceneComponent* Flight[2]={};
    USceneComponent* Rotor[2]={};
    double Gone=0.;
    void Build(FTehran& City){
        Hull=City.Object(TEXT("Gonjeshk"));
        for(int J=0;J<2;++J){
            double S=J?1.:-1.;
            const FVector One(1.);
            Arm[J]=City.Object(J?TEXT("CarpalR"):TEXT("CarpalL"),FVector(.03,.13*S,.01),FRotator::ZeroRotator,One,true,Hull);
            Flight[J]=City.Object(J?TEXT("FlightR"):TEXT("FlightL"),FVector(.016,.197*S,0),FRotator::ZeroRotator,One,true,Arm[J]);
            Rotor[J]=City.Object(TEXT("Venturi"),FVector(-.162,.146*S,-.076),FRotator::ZeroRotator,One,true,Hull);
        }
        Show(Hull,false);
    }
    void Fly(FTehran& City,int I,double Dt,bool Visible,bool Collected,double Time){
        // Sweep a shallow figure eight above the lane. Keep targets apart, well clear of buses and the tree trunks.
        const double D=Time*.73+2.21*I;
        const double S=Q::Shop-.82+4.055*(I-1)+.64*FMath::Sin(D);
        const double Across=1.34-.82*I+.58*FMath::Cos(1.34*D);
        const double Deck=4.48+.427*FMath::Cos(1.83*D)+(I==1?.97:I==2?-.371:.0);
        const FVector Track=City.Road.P(S,Across,Deck);
        City.Story.Witness[I]=Track;
        Gone=Collected?Gone+Dt:0.;
        const bool Active=Visible&&Gone<1.24;
        Show(Hull,Active);
        if(!Active)return;
        const double A=D+Time*12.4;
        const double K=Ease(Gone/1.26);
        const double Power=31.+10.*FMath::Sin(1.3*D);
        const FVector P=Track+FVector(.0,.0,6.8*K)+Forward(City.Road.Yaw(S))*(5.1*K*(I==0?-1.:1.));
        const double Yaw=City.Road.Yaw(S)+90.+(I-1)*19.+32.*FMath::Sin(.91*D)+K*96.;
        const FRotator R(-6.9+4.5*FMath::Sin(.36*A)+36.*K,Yaw,-13.*FMath::Cos(D));
        Hull->SetRelativeTransform(FTransform(R,P*100.,FVector((1.05+.093*I)*(1.-.994*Ease((Gone-.67)/.58)))));
        for(int J=0;J<2;++J){
            const double Side=J?1.:-1.;
            const double W=A+Side*.086*FMath::Sin(.38*D);
            Arm[J]->SetRelativeRotation(FRotator(.0,Side*4.*FMath::Cos(W),-Side*(7.+Power*FMath::Sin(W))));
            Flight[J]->SetRelativeRotation(FRotator(16.*FMath::Cos(W+.4),Side*(7.+6.*FMath::Sin(W)),Side*(4.+28.*FMath::Cos(W))));
            Rotor[J]->SetRelativeRotation(FRotator(.0,FMath::Fmod(Time*1890.*Side,360.),.0));
        }
    }
};
}
struct FFlight {
    UStaticMeshComponent* Chest=nullptr;
    UStaticMeshComponent* Head=nullptr;
    UStaticMeshComponent* Arm[2]={};
    UStaticMeshComponent* Palm[2]={};
    UStaticMeshComponent* Train[9]={};
    UStaticMeshComponent* Dew=nullptr;
    UPointLightComponent* Radiance=nullptr;
    UPointLightComponent* Reflection=nullptr;
    bool Stage=false;
    static constexpr double Duration=19.8;
    void Assemble(FTehran& City){
        auto Link=[&](const FString& Name,FVector Pos=FVector::ZeroVector,USceneComponent* Parent=nullptr){
            return City.Object(Name,Pos,FRotator::ZeroRotator,FVector::OneVector,false,Parent);
        };
        Dew=Link(TEXT("RisingDew"),FVector(3.22,41.80,.52));
        Dew->SetBoundsScale(540.f);
        Show(Dew,false);
        Chest=Link(TEXT("Simorgh"));
        Head=Link(TEXT("SimorghBrow"),FVector(1.606,0.,1.71),Chest);
        for(int S=0;S<2;S++){
            double Side=S?1.:-1.;
            Arm[S]=Link(S?TEXT("SimorghWingR"):TEXT("SimorghWingL"),FVector(.327,.64*Side,.267),Chest);
            Palm[S]=Link(S?TEXT("SimorghPalmR"):TEXT("SimorghPalmL"),FVector(.546,2.683*Side,0.),Arm[S]);
        }
        for(int J=0;J<9;J++){
            Train[J]=Link(FString::Printf(TEXT("SimorghTrain%d"),FMath::Abs(J-4)),FVector(-1.812,.087*(J-4),-.083-FMath::Abs(J-4)*.032),Chest);
        }
        auto Lamp=[&](double R,const TCHAR* Tint){
            auto* L=City.Part<UPointLightComponent>();
            L->SetIntensityUnits(ELightUnits::Candelas);
            L->SetLightColor(Hex(Tint));
            L->SetAttenuationRadius(R*100.);
            L->SetIntensity(0.f);
            L->SetSourceRadius(161.f);
            L->SetSoftSourceRadius(133.f);
            L->SetVolumetricScatteringIntensity(.3f);
            L->SetCastShadows(false);
            L->RegisterComponent();
            return L;
        };
        Radiance=Lamp(17.,TEXT("ffcb68"));
        Reflection=Lamp(9.1,TEXT("49edff"));
        Show(Chest,false);
        Stage=City.bTesting&&Flag(TEXT("TJStage"));
    }
    void Rise(FTehran& City,double Dt){
        const auto& J=City.Story;
        const auto EyeDist=FVector::Dist2D(City.Eye,FVector(3.22,41.80,.121));
        const bool Roam=J.Free()&&City.Pref.Done&&City.Wonder>.1&&EyeDist<175.;
        bool On=J.Story()&&(J.Beat==B::Flight||J.Beat==B::Ending);
        double T=J.Beat==B::Ending?J.Time+Duration:J.Time;
        if(Roam){T=City.Clock+Duration;On=true;}
        const auto& G=City.Garden;
        const bool Garden=G.Showing();
        if(Garden){T=G.ShowTime;On=true;}
        if(Stage){
            static constexpr double Acts[]={6.29,6.84,7.52,8.4,9.63,10.46,11.62,12.46,15.72,16.68,17.73,18.859,19.77,21.91,24.694,12.39,14.17,22.31};
            T=Acts[City.ViewIdx%UE_ARRAY_COUNT(Acts)];On=true;
        }
        if(!On||T<4.63){
            if(Chest->IsVisible())Show(Chest,false);
            Show(Dew,false);
            if(Radiance->Intensity>.0f||Reflection->Intensity>.0f){Radiance->SetIntensity(0.f);Reflection->SetIntensity(0.f);}
            return;
        }
        const double Bloom=Ease((T-4.76)/2.32);
        const double Reveal=Ease((T-5.98)/1.94);
        const double Lift=Ease((T-6.27)/4.03);
        const double Pivot=Ease((T-10.68)/5.643);
        const double Landing=Ease((T-15.03)/3.54);
        const double Flare=Ease((T-6.23)/.68)-Ease((T-6.92)/.82);
        const double Glance=Ease((T-8.52)/1.71)-Ease((T-11.369)/2.191);
        const double Drum=(T-6.24)*2.492+.693*FMath::Sin(.823*(T-6.57));
        // The small heave follows the force on the wing. The head stabilises against roll and pitch.
        const double Bank=11.24*FMath::Sin(.781*(T-7.88))-14.6*FMath::Sin(Pivot*UE_DOUBLE_PI);
        const double LiftPitch=12.34+12.23*(1.-Pivot)+2.82*FMath::Cos(.686*Drum);
        double Yaw=218.-84.*Pivot+23.*Landing+10.43*FMath::Sin(.65*T);
        const double Sway=4.1*FMath::Sin(.562*(T-7.63));
        FVector P(3.22+Lift*(1.88*FMath::Cos(.623*T)-1.1),
                  41.80+Lift*(Sway-3.611*Landing),
                  3.6+4.24*Reveal+2.36*Lift-1.684*Landing-.477*FMath::Sin(Drum-.462));
        double Scale=FMath::Max(.008,Reveal)*(Roam?Ease(City.Wonder)*Ease((175.-EyeDist)/69.):1.);
        if(Garden){
            const double Depart=Ease((T-14.8)/7.79);
            Yaw=G.Heading-176.+171.4*Pivot+13.2*FMath::Sin(T*.821)+48.*Depart;
            P=G.At(173.874+1.826*Pivot-1.06*Depart,1.236*Lift*FMath::Sin(.606*T),1.711+2.68*Reveal+2.031*Lift+8.822*Depart-.312*FMath::Sin(Drum-.27));
            Scale*=.732*(1.-Ease((T-21.45)/1.32));
        }
        Radiance->SetWorldLocation(100.*(P+FVector(-2.481,-1.192,-1.713)));
        Reflection->SetWorldLocation(Garden?G.At(173.874,0.,1.76)*100.:FVector(322.,4180.,331.));
        Radiance->SetIntensity(float((26.+213.*Flare+17.*Reveal)*Bloom*(Roam?Scale:1.)));
        Reflection->SetIntensity(float((37.113+31.*Flare+16.*FMath::Sin(Drum))*Bloom*(Roam?Scale:1.)));
        Show(Dew,T>5.22&&!Garden);
        Dew->SetCustomPrimitiveDataFloat(0,float(T));
        Show(Chest,Scale>.012);
        Chest->SetRelativeTransform(FTransform(FRotator(LiftPitch,Yaw,Bank),P*100.,FVector(Scale)));
        Head->SetRelativeRotation(FRotator(-LiftPitch-5.107+14.1*Glance-6.71*FMath::Cos(Drum*.411),
                23.*FMath::Cos(1.306*(T-8.73))-12.*Landing, -Bank*.654+4.75*FMath::Sin(T*.497)));
        for(int I=0;I<2;I++){
            const double D=I?1.:-1.;
            const double A=Drum+D*.105;
            const double Main=14.8+23.26*FMath::Sin(A)+27.*(1.-Reveal);
            // Drag on the longer primaries delays them through each reversal of the elbow.
            const double Tip=-4.7-19.84*FMath::Cos(A-.225)+14.6*FMath::Sin(.461*A);
            Arm[I]->SetRelativeRotation(FRotator(-3.8+7.13*FMath::Cos(A)-.54*LiftPitch,D*(3.6-4.5*FMath::Cos(A)),-D*Main));
            Palm[I]->SetRelativeRotation(FRotator(7.*FMath::Sin(A-.921),D*(2.94+12.27*FMath::Cos(A-.34)),-D*Tip));
        }
        for(int Jx=0;Jx<9;Jx++){
            const double K=Jx-4.;
            const double Lag=Drum*.56-.39*K;
            Train[Jx]->SetRelativeRotation(FRotator(7.6+5.44*FMath::Sin(Lag)-1.162*FMath::Abs(K)+2.136*FMath::Sin(.93*T+K),
                 K*(6.93+.724*FMath::Cos(.61*T))+19.41*FMath::Sin(.841*T+K*.13),K*-7.73+21.84*FMath::Cos(.79*Lag)));
        }
    }
};
struct FCityFestival {
    FFlight Simorgh;
    USceneComponent* Frame=nullptr;
    UStaticMeshComponent *Sensor=nullptr,*Base=nullptr;
    FOrbitBird Witness[3];
    FRotator Prev=FRotator::ZeroRotator;
    double Blink=0.;
    bool Rehearse=false;
    void Build(FTehran& City){
        Rehearse=City.bTesting&&Flag(TEXT("TJRooz"));
        Simorgh.Assemble(City);
        Frame=City.Pivot();
        const FVector Zero=FVector::ZeroVector;
        Base=City.Object(TEXT("RoozBot"),Zero,FRotator::ZeroRotator,FVector(1.),true,Frame);
        Sensor=City.Object(TEXT("RoozEye"),FVector(0.,0.,1.092),FRotator::ZeroRotator,FVector(1.),true,Frame);
        City.Object(TEXT("RoozShadow"),Zero,FRotator::ZeroRotator,FVector(1.),false,Frame);
        Show(Frame,false);
        for(auto& Bird:Witness)Bird.Build(City);
    }
    void Rooz(FTehran& City,double Dt){
        auto& J=City.Story;
        bool Active=J.Story()&&J.Rooz.SizeSquared()>1.&&J.Beat!=B::Return;
        bool Horizon=J.Beat>=B::Sunrise&&J.Beat<=B::Fork;
        bool Home=J.Beat>=B::Square&&J.Beat<=B::Ending;
        bool Cafe=J.Path==2;
        bool Inspect=J.Beat==B::Evidence||J.Beat==B::Kiosk||J.Beat==B::Chime;
        if(J.Free()){Cafe=true;J.Rooz=City.Road.Walk(Q::Cafe+.33,8.84,-.002);Active=true;}
        if(Rehearse){
            Cafe=City.ViewIdx>=3&&City.ViewIdx<=5;
            Horizon=City.ViewIdx==6;
            Home=City.ViewIdx==7;
            J.Rooz=Home?FVector(-7.63,43.67,.125):Horizon?City.Road.Walk(Q::Halt+5.39,7.436,-.003):
                  Cafe?City.Road.Walk(Q::Cafe+.33,8.84,-.002):City.Road.Walk(Q::Shop+.42,8.71,-.002);
            Active=true;Inspect=!Home&&!Horizon;
        }
        Show(Frame,Active);
        if(!Active)return;
        const double S=Horizon?Q::Halt+5.39:Cafe?Q::Cafe:Q::Shop;
        const auto& Cast=City.Cast;
        const double T=City.Clock;
        double Speak=Rehearse?.75:.0;
        if(Cast.Current&&Cast.Current->Actor==TEXT("D"))Speak=FMath::Clamp(.34+Cast.Acting.X*2.8,.2,1.);
        if(J.Beat==B::Chime){
            Speak=J.Series>0?.63+.37*FMath::Cos(8.*J.ChimeClock):Ease(1.-(J.Time-J.LastShot)/.29);
        }
        Blink=FMath::Lerp(Blink,Speak,Follow(14.,Dt));
        const double Yaw=Home?204.:City.Road.Yaw(S)-(Horizon?145.:113.);
        // Fit a tangent plane through the four contact points on sloping pavements.
        auto At=[&](const FVector& D){return FValiasr::Elevation(J.Rooz.Y+D.Y*.36)-FValiasr::Elevation(J.Rooz.Y-D.Y*.36);};
        const double Grade=Home?.0:Deg(FMath::Atan(At(Forward(Yaw))/.72));
        const double Roll=Home?.0:-Deg(FMath::Atan(At(Right(Yaw))/.72));
        Frame->SetRelativeLocationAndRotation(J.Rooz*100.,FRotator(Grade,Yaw,Roll));
        const FVector Target=Inspect?City.Road.Walk(S-.52,7.404,1.279):City.Eye;
        const FVector Delta=Target-(J.Rooz+FVector(0.,0.,1.092));
        const double Attentive=Inspect?1.:1.-Ease((Delta.Size()-3.5)/12.);
        const auto Look=Delta.Rotation();
        double Turn=FMath::Clamp(FRotator::NormalizeAxis(Look.Yaw-Yaw),-63.,63.)*Attentive;
        double Nod=FMath::Clamp(Look.Pitch-Grade,-14.,36.)*Attentive;
        if(J.Beat==B::Flight||J.Beat==B::Ending){Turn=83.;Nod=38.;}
        if(J.Beat==B::Scan){Turn=18.*FMath::Sin(T*1.13);Nod=19.;}
        const double Rest=1.-Attentive*.93;
        Turn+=FMath::Sin(1.39*T)*(3.4+22.*Rest)+FMath::Sin(T*3.26)*1.43*Blink;
        Nod+=(2.23*Blink+1.)*FMath::Sin(1.13+4.13*T)+Blink*FMath::Cos(10.6*T)*3.26;
        const FRotator Pose(Nod,Turn,-5.39*FMath::Cos(.93*T)-1.5*Blink);
        Prev=FMath::RInterpTo(Prev,Pose,float(Dt),9.2f);
        Sensor->SetRelativeRotation(Prev);
        Base->SetCustomPrimitiveDataFloat(0,float(T));
        Base->SetCustomPrimitiveDataFloat(1,float(Blink));
    }
};
void FTehran::InitArt(){
    Festival=MakeShared<FCityFestival>();
    Festival->Build(*this);
}
void FTehran::Animate(double Dt){
    Shop.Render();
    Festival->Rooz(*this,Dt);
    Festival->Simorgh.Rise(*this,Dt);
    const bool Record=Story.Story()&&Story.Path==1&&Story.Beat>=B::PullIn&&Story.Beat<=B::Download;
    const bool High=Story.Free()&&Wonder>.22;
    for(int I=0;I<3;++I){
        const bool Rehearse=Festival->Rehearse;
        Festival->Witness[I].Fly(*this,I,Dt,Record||High||Rehearse,Record&&Story.Has(I),Rehearse?3.15:Clock);
    }
}
