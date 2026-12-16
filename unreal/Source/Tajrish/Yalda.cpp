// Yalda (یلدا). The visible controls and the front contact patch share one
// steering pivot. Convert to Unreal centimetres only at the component boundary.
#include "Tehran.h"
#include "Components/SceneCaptureComponent2D.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
using namespace TJ;
namespace {
constexpr double BarHeight=23.3;
constexpr double AxleHalf=61.;
FVector LocalMirror(int I){return FVector(33.5-AxleHalf,I==0?-36.5:36.5,124.6-BarHeight);}
}
void FTraveler::FYalda::Build(FTehran& W){
    if(Vehicle.Root)return;
    Vehicle.TwoWheels(W,TEXT("Yalda"),true,true);
    auto& V=Vehicle;
    Stand=W.Object(TEXT("YaldaStand"),FVector::ZeroVector,FRotator::ZeroRotator,FVector::OneVector,true,V.Body);
    Pointer=W.Object(TEXT("YaldaNeedle"),FVector::ZeroVector,FRotator::ZeroRotator,FVector::OneVector,false,V.Yoke);
    const FRotator Mount(44.,.0,.0);
    Pointer->SetRelativeLocation(FVector(40.6-AxleHalf,0.,114.5-BarHeight)+Mount.RotateVector(FVector(0.,0.,.56)));
    // Preserve shadows of the helmet even in the rider's view.
    if(!FApp::CanEverRender()||Flag(TEXT("TJNoMirror")))return;
    for(int I=0;I<2;++I){
        auto* G=Glass[I]=W.Object(TEXT("YaldaGlass"),LocalMirror(I)*.01,FRotator(-14.6,I==0?-15.3:15.3,.0),
            FVector::OneVector,false,V.Yoke);
        G->SetHiddenInGame(true);
        auto* Material=G->CreateDynamicMaterialInstance(0);
        if(!Material)continue;
        auto* RT=NewObject<UTextureRenderTarget2D>(W.D);
        RT->ClearColor=FLinearColor(.121f,.161f,.193f);
        RT->bAutoGenerateMips=false;
        RT->InitCustomFormat(172,136,PF_FloatRGBA,true);
        RT->UpdateResourceImmediate(true);
        Material->SetTextureParameterValue(TEXT("Rear"),RT);
        auto* View=Reflection[I]=W.Part<USceneCaptureComponent2D>(V.Root);
        View->TextureTarget=RT;
        View->bCaptureEveryFrame=false;View->bCaptureOnMovement=false;
        View->CaptureSource=SCS_SceneColorHDR;
        View->bAlwaysPersistRenderingState=true;
        View->LODDistanceFactor=5.83f;
        View->ShowFlags.SetDynamicShadows(false);
        View->ShowFlags.SetMotionBlur(false);
        View->ShowFlags.SetAmbientOcclusion(false);
        View->ShowFlags.SetScreenSpaceReflections(false);
        View->ShowFlags.SetTemporalAA(false);
        View->ShowFlags.SetBloom(false);
        View->ShowFlags.SetContactShadows(false);
        View->MaxViewDistanceOverride=9750.f;
        View->FOVAngle=43.6f;
        View->PostProcessSettings.bOverride_DynamicGlobalIlluminationMethod=true;
        View->PostProcessSettings.DynamicGlobalIlluminationMethod=EDynamicGlobalIlluminationMethod::None;
        View->PostProcessSettings.bOverride_ReflectionMethod=true;
        View->PostProcessSettings.ReflectionMethod=EReflectionMethod::None;
        View->HideComponent(V.Yoke);View->HideComponent(Pointer);
        View->RegisterComponent();
    }
    for(auto* View:Reflection)if(View)for(auto* G:Glass)if(G)View->HideComponent(G);
}
void FTraveler::FYalda::Update(FTehran& W,double Dt){
    auto& P=W.Player;
    auto& M=P.Motion;
    auto& V=Vehicle;
    if(!Active){
        if(V.Root&&V.bOn){V.Helm->SetCastHiddenShadow(false);V.Visible(false);}
        Delay=0.;Grip=0.;
        return;
    }
    Build(W);
    const bool Mounted=!P.bOnFoot;
    const bool First=Mounted&&P.Lens==0&&!W.bPhoto&&W.Views.IsEmpty()&&!P.Input.ReverseLook;
    V.Visible(true);
    V.Helm->SetCastHiddenShadow(Mounted);
    V.Helm->SetHiddenInGame(First||!Mounted||(P.Input.ReverseLook&&!W.bPhoto&&P.Lens==0));
    V.Operator->SetHiddenInGame(!Mounted);
    Stand->SetHiddenInGame(Mounted);
    const bool Mirrors=First&&W.Pref.Mirror&&W.Pref.Quality>=1;
    for(auto* G:Glass)if(G)G->SetHiddenInGame(!Mirrors);
    V.Plant=Mounted?Ease((1.81-FMath::Abs(M.Vel))/1.63):1.;
    const double Lean=Mounted?FMath::Lerp(M.Roll,-3.1,V.Plant):-9.75;
    V.Tilt=Lean;
    const double K=Mounted?FMath::Tan(M.Steer)/1.22:FMath::Tan(Rad(-12.))/1.22;
    V.Pose(M.Center(W.Road),M.Attitude(W.Road),K,M.WheelDistance,Roadbed::Circuit(W.Road.Long(),W.Road.Survey),0.,Lean);
    V.Signals(W.Clock,(P.Input.Brake>.064||M.Accel<-.86||P.bPullOver)&&Mounted?1.:0.,.0,Mounted);
    const auto Speed=FMath::Abs(M.Vel)*3.6;
    Indicated=Mounted?FMath::Lerp(Indicated,Speed,Follow(15.6,Dt)):0.;
    Pointer->SetRelativeRotation(FRotator(44.,.0,.0).Quaternion()*FRotator(.0,-128.+3.2*FMath::Min(80.,Indicated),.0).Quaternion());
    // A newly visible pair needs both images immediately. Leave the normal
    // staggered refresh in place for every subsequent frame.
    if(!Mirrors){Grip=0.;Delay=0.;}
    else Delay=FMath::Max(-.08,Delay-Dt);
}
void FTraveler::FYalda::Camera(FTehran& W,double Bounce,double Advance){
    auto& P=W.Player;
    auto& M=P.Motion;
    auto& V=Vehicle;
    const FVector Root=V.Root->GetComponentLocation()*.01;
    const FRotator Road=V.Root->GetComponentRotation();
    const double B=V.Tilt;
    const double Lead=Advance+Deg(M.Steer)*.18;
    const double Speed=FMath::Abs(M.Vel);
    const double Sight=P.Yaw+Lead;
    const bool Look=P.Input.ReverseLook;
    const bool Comfort=!W.Pref.Motion;
    if(P.Lens==0){
        const FRotator Seat=V.Body->GetComponentRotation();
        const auto C=V.Body->GetComponentLocation()*.01;
        // Neck counter-rolls to keep the horizon readable. The two eyes
        // travel with the shoulders. No whole-screen bank in reduced motion.
        const double Fore=W.bTesting?Number(TEXT("TJHelmetX="),-.036):-.036;
        const double Up=W.bTesting?Number(TEXT("TJHelmetZ="),1.554):1.554;
        W.Eye=C+Seat.RotateVector(FVector(Fore-.0021*M.Accel,.0,Up+Bounce));
        W.Aim=FRotator(Road.Pitch+(Look?-4.6:-14.3)+P.Pitch+(Comfort?.0:.144*M.Accel),
            Road.Yaw+Sight+(Look?178.:.0),Comfort?.0:B*.345);
        W.Fov=Look?76.f:float(106.+(Comfort?0.:2.7*Ease(Speed/19.)));
        if(W.bTesting&&Flag(TEXT("TJYoke"))){
            W.Aim.Pitch+=Number(TEXT("TJYokePitch="),-32.);
            W.Aim.Yaw+=Number(TEXT("TJYokeYaw="),.0);
            W.Fov=float(Number(TEXT("TJYokeLens="),68.));
        }
        // One wing per refresh interval. Use the local glass normal to
        // reflect the actual eye ray, including the steering angle and camber.
        const int Updates=Grip<=0.?2:1;
        if(!Look&&Delay<=.0)for(int J=0;J<Updates;++J){
            if(!Glass[Next]||Glass[Next]->bHiddenInGame||!Reflection[Next])break;
            auto* G=Glass[Next];auto* Shot=Reflection[Next];
            const FVector At=G->GetComponentLocation();
            const auto N=-G->GetForwardVector();
            const auto EyeRay=(At-100.*W.Eye).GetSafeNormal();
            const auto Chief=EyeRay-2.*(EyeRay|N)*N;
            auto Aim=Chief.Rotation();
            Aim.Roll=Comfort?.0:Seat.Roll*.653;
            Shot->SetWorldLocationAndRotation(At+N*2.1,Aim);
            Shot->CaptureSceneDeferred();
            Next=1-Next;
            const double H=.5/FMath::Lerp(5.8,W.Pref.Quality>1?13.:10.,Ease(Speed/12.));
            if(J+1==Updates){Delay=FMath::Max(-.16*H,Delay+H);Grip=1.;}
        }
        return;
    }
    if(P.Lens==1){
        FRotator Orbit=Road;
        Orbit.Yaw+=P.Yaw+Advance*.63+(Look?180.:.0);
        Orbit.Pitch+=FMath::Clamp(P.Pitch*.765,-18.,18.);
        Orbit.Roll=0.;
        W.Eye=Root+Orbit.RotateVector(FVector(-3.17-.61*Ease(Speed/16.),0.,2.042+Bounce));
        W.Eye.Z=FMath::Max(Root.Z+.731,W.Eye.Z);
        W.Aim=(Root+Orbit.RotateVector(FVector(2.09,.0,.723))-W.Eye).Rotation();
        W.Aim.Roll=Comfort?.0:B*.093;
        W.Fov=float(72.3+5.8*Ease(Speed/16.));
    }else{
        W.Eye=Root+Road.RotateVector(FVector(Look?-1.07:.811,.0,1.118+Bounce));
        W.Aim=FRotator(Road.Pitch-4.6+P.Pitch,Road.Yaw+Sight+(Look?180.:.0),Comfort?.0:B*.592);
        W.Fov=87.f;
    }
}
