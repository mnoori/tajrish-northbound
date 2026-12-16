#include "Tehran.h"
#include "Camera/PlayerCameraManager.h"
#include "Engine/StaticMesh.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Misc/PackageName.h"
#include "HAL/FileManager.h"
using namespace TJ;

TArray<FString> FTehran::Rows(const FString& Name) const{
    TArray<FString> Lines;
    FFileHelper::LoadFileToStringArray(Lines,*FPaths::Combine(FPaths::ProjectContentDir(),TEXT("Drive"),Name));
    return Lines;
}
UStaticMesh* FTehran::Model(const FString& Name){
    if(auto P=Library.Find(Name))return *P;
    const FString Path=TEXT("/Game/Tehran/Objects/")+Name+TEXT(".")+Name;
    auto* Asset=LoadObject<UStaticMesh>(nullptr,*Path);
    if(!Asset)UE_LOG(LogTemp,Warning,TEXT("TJ :: Could not load model %s"),*Name);
    // Traffic components are replaced when choosing another route. The
    // lookup table is outside reflection, so hold each model on the actor
    // for the entire lifetime of the cache, including between routes.
    if(Asset)D->Keep.Add(Asset);
    Library.Add(Name,Asset);
    return Asset;
}
USceneComponent* FTehran::Pivot(USceneComponent* Under){
    auto* P=Part<USceneComponent>(Under);
    P->RegisterComponent();
    return P;
}
UStaticMeshComponent* FTehran::Object(const FString& Name,FVector P,FRotator R,FVector S,bool Shadow,USceneComponent* Parent){
    auto* M=Part<UStaticMeshComponent>(Parent);
    M->SetStaticMesh(Model(Name));
    M->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    M->SetGenerateOverlapEvents(false);
    M->SetCanEverAffectNavigation(false);
    M->SetCastShadow(Shadow);
    M->SetRelativeTransform(FTransform(R,P*100.,S));
    M->RegisterComponent();
    return M;
}
void FTehran::LoadSet(const FString& Name,TMap<FString,UInstancedStaticMeshComponent*>& Kits,USceneComponent* Under){
    const bool bScatter=Flag(TEXT("TJScatter"));
    TArray<FString> V;
    auto v=[&](int Id){return FCString::Atod(*V[Id]);};
    auto xyz=[&](int Id){return FVector(v(Id),v(Id+1),v(Id+2));};
    for(const auto& Line:Rows(Name+TEXT(".plan"))){
        Line.ParseIntoArray(V,TEXT("\t"));
        if(V.Num()<13)continue;
        const auto& Label=V[0];const auto& Group=V[11];
        if(bBare&&Group!=TEXT("city"))continue;
        const FRotator Rot(v(5),v(4),v(6));
        const int32 Flags=FCString::Atoi(*V[12]);
        auto P=xyz(1),S=xyz(7);
        float MaxD=v(10)*100.;
        bool Shadow=!(Flags&1);
        if(Label==TEXT("AvenueSignal")&&Name==TEXT("Corridor/Survey")){
            const int32 I=FMath::Abs(P.X+1803.003783)<.05&&FMath::Abs(P.Y+1103.389577)<.05?0:
                FMath::Abs(P.X+1813.02201)<.05&&FMath::Abs(P.Y+1093.490118)<.05?1:-1;
            if(I>=0){
                Parkway.Signal[FParkwaySignals::Red]=Model(TEXT("ParkwayStop"));
                Parkway.Signal[FParkwaySignals::Amber]=Model(TEXT("ParkwaySlow"));
                Parkway.Signal[FParkwaySignals::Green]=Model(Label);
                auto* Head=Object(I?TEXT("ParkwayStop"):TEXT("AvenueSignal"),P,Rot,S,Shadow,Under);
                if(MaxD>0.)Head->SetCullDistance(MaxD);
                Parkway.Pole[I]=Head;
                continue;
            }
        }
        if(Flags&2){
            auto* M=Object(Label,P,Rot,S,Shadow,Under);
            if(MaxD>0)M->SetCullDistance(MaxD);
        }else{
            // Keep one instance buffer for each shared kit. Sites in a dozen
            // districts authored their own draw distance for identical trees.
            // Use a common outer distance. Instance culling remains per tree.
            if(!bScatter&&MaxD>0.f){
                if(Label.StartsWith(TEXT("Chenar")))MaxD=29600.f;
                else if(Label.StartsWith(TEXT("Shrub")))MaxD=14500.f;
                else if(Label.StartsWith(TEXT("Cypress")))MaxD=22000.f;
                else if(Label==TEXT("Pearl")||Label==TEXT("Citrus")||Label==TEXT("Dena")||
                    Label==TEXT("Slate")||Label==TEXT("SkyBlue")||Label==TEXT("Oxblood")||
                    Label==TEXT("Zard")||Label==TEXT("Cedar"))MaxD=20400.f;
            }
            FString Key=FString::Printf(TEXT("%s/%d/%d"),*Label,FMath::RoundToInt(MaxD),Flags);
            if(bScatter)Key+=Name;
            auto*& Kit=Kits.FindOrAdd(Key);
            if(!Kit){
                Kit=Part<UInstancedStaticMeshComponent>(Under);
                // Only far bands differ. Keep the original draw range,
                // instance keys and near geometry for an identical A/B.
                const FString Alt=TEXT("Horizon")+Label;
                const bool Swap=(Label.StartsWith(TEXT("Dokan"))||Label.StartsWith(TEXT("Imarat")))&&
                    Flag(TEXT("TJHorizon"))&&FPackageName::DoesPackageExist(TEXT("/Game/Tehran/Objects/")+Alt);
                Kit->SetStaticMesh(Model(Swap?Alt:Label));
                Kit->SetCollisionEnabled(ECollisionEnabled::NoCollision);
                Kit->SetGenerateOverlapEvents(false);
                Kit->SetCanEverAffectNavigation(false);
                Kit->SetCastShadow(Shadow);
                if(MaxD>0)Kit->SetCullDistances(FMath::RoundToInt(MaxD*.87),FMath::RoundToInt(MaxD));
            }
            Kit->AddInstance(FTransform(Rot,P*100.,S),false);
        }
    }
    for(const auto& Line:Rows(Name+TEXT(".obstacles"))){
        Line.ParseIntoArray(V,TEXT("\t"));if(V.Num()!=5)continue;
        Obstacles.Add({FVector2D(v(0),v(1)),FVector2D(v(2),v(3)),FVector2D(Forward(v(4)))});
    }
    for(const auto& Line:Rows(Name+TEXT(".lights"))){
        Line.ParseIntoArray(V,TEXT("\t"));if(V.Num()!=8)continue;
        Lamps.Add({xyz(0),FLinearColor::FromSRGBColor(FColor(uint8(v(3)),uint8(v(4)),uint8(v(5)))),float(v(6)),float(v(7))});
    }
}
void FTehran::ReadCity(){
    FootGrid.Load();
    Bridge.Load(ReadWalk(TEXT("Shahrdari")));
    TMap<FString,UInstancedStaticMeshComponent*> Kits;
    int32 Sets=0;
    auto Seal=[&](){
        for(auto& K:Kits)K.Value->RegisterComponent();
        Sets+=Kits.Num();Kits.Reset();
    };
    if(Flag(TEXT("TJSurvey"))){
        OtherRoad.Init(Rows(TEXT("Corridor/Survey.tsv")),Rows(TEXT("Corridor/Survey.txt")));
        bool Ready=OtherRoad.Survey&&OtherRoad.Samples.Num()>25000&&OtherRoad.LoadGrade();
        for(const TCHAR* File:{TEXT("Survey.plan"),TEXT("Shared.plan"),TEXT("Survey.road"),TEXT("Curbs.tsv"),TEXT("Bays.tsv")}){
            FString FileName=FPaths::Combine(FPaths::ProjectContentDir(),TEXT("Drive/Corridor"),File);
            if(IFileManager::Get().FileSize(*FileName)<4)Ready=false;
        }
        if(!Ready){
            UE_LOG(LogTemp,Error,TEXT("TJ :: incomplete corridor, loading local route"));
            OtherRoad=FValiasr();
        }
    }
    if(!OtherRoad.Survey)OtherRoad.Init(Rows(TEXT("avenue.tsv")),Rows(TEXT("avenue.txt")));
    if(!OtherRoad.Long()||Rows(TEXT("Shared.plan")).IsEmpty()){
        OtherRoad=FValiasr();
        for(const FString& Tag:Rows(TEXT("districts.txt")))if(!Tag.IsEmpty())LoadSet(Tag,Kits);
        Seal();
    }else{
        Orchard.Load(TEXT("Drive/ferdows.bin"));OrchardWalk=ReadWalk(TEXT("Ferdows"));
        LoadSet(OtherRoad.Survey?TEXT("Corridor/Shared"):TEXT("Shared"),Kits);
        if(!Flag(TEXT("TJPlain"))&&!Rows(TEXT("Northbound.plan")).IsEmpty())LoadSet(TEXT("Northbound"),Kits);
        Seal();
        BaseBlockCount=Obstacles.Num();BaseLightCount=Lamps.Num();
        auto AddLayer=[&](const TCHAR* Id,FVariants& Layer){
            Layer.Set=Pivot();
            LoadSet(Id,Kits,Layer.Set);
            if(OtherRoad.Survey&&FCString::Strcmp(Id,TEXT("Corridor/Survey"))==0&&
                !Rows(TEXT("Corridor/Corners.plan")).IsEmpty())LoadSet(TEXT("Corridor/Corners"),Kits,Layer.Set);
            Seal();
            if(Obstacles.Num()>BaseBlockCount)Layer.Blocks.Append(Obstacles.GetData()+BaseBlockCount,Obstacles.Num()-BaseBlockCount);
            if(Lamps.Num()>BaseLightCount)Layer.Bulbs.Append(Lamps.GetData()+BaseLightCount,Lamps.Num()-BaseLightCount);
        };
        AddLayer(OtherRoad.Survey?TEXT("Corridor/Survey"):TEXT("DriveSouth"),ExtendedSet);
        ExtendedSet.Set->SetVisibility(false,true);
        Obstacles.SetNum(BaseBlockCount);Lamps.SetNum(BaseLightCount);
        AddLayer(TEXT("SquareTurn"),LocalSet);
    }
    UE_LOG(LogTemp,Display,TEXT("TJ :: city batches %d"),Sets);
}

void FTehran::Atmosphere(){
    Firmament=Object(TEXT("Sky"),FVector::ZeroVector,FRotator::ZeroRotator,FVector(4900.),false);
    SkyMaterial=Firmament->CreateDynamicMaterialInstance(0);
    if(SkyMaterial){
        SkyMaterial->SetScalarParameterValue(TEXT("Gain"),float(Number(TEXT("TJGain="),.76)));
        SkyMaterial->SetScalarParameterValue(TEXT("Spin"),float(Rad(-53.9648-Number(TEXT("TJAz="),-76.5))));
        SkyMaterial->SetScalarParameterValue(TEXT("Altitude"),float(Rad(Number(TEXT("TJAlt="),17.8))));
        SkyMaterial->SetScalarParameterValue(TEXT("CloudCover"),float(Number(TEXT("TJClouds="),.884)));
    }
    Sun=Part<UDirectionalLightComponent>();
    Sun->SetRelativeRotation(FRotator(-Number(TEXT("TJAlt="),17.8),Number(TEXT("TJAz="),-76.5)+180.,0.));
    Sun->SetLightColor(Hex(TEXT("ffdab0")));
    Sun->SetIntensity(float(Number(TEXT("TJSun="),7.32)));
    Sun->SetLightSourceAngle(1.0f);
    Sun->SetCastShadows(true);
    Sun->SetDynamicShadowDistanceMovableLight(11900);
    Sun->SetDynamicShadowCascades(4);
    Sun->SetCascadeDistributionExponent(2.55f);
    Sun->SetCascadeTransitionFraction(.16f);
    Sun->SetShadowBias(.38f);
    Sun->SetShadowSlopeBias(.44f);
    Sun->ContactShadowLengthInWS=true;
    Sun->ContactShadowLength=float(Number(TEXT("TJRay="),6.5));
    Sun->ContactShadowCastingIntensity=float(Number(TEXT("TJRayWeight="),.56));
    Sun->ContactShadowNonCastingIntensity=0.f;
    Sun->SetAtmosphereSunLight(false);
    Sun->RegisterComponent();
    Skylight=Part<USkyLightComponent>();
    Skylight->SkyDistanceThreshold=Number(TEXT("TJReflect="),1092.f);
    Skylight->SetRelativeLocation(FVector(-865.,-4321.,412.));
    Skylight->SetLowerHemisphereColor(FLinearColor(.17f,.148f,.121f));
    Skylight->SetIntensity(float(Number(TEXT("TJFill="),7.44)));
    Skylight->SetRealTimeCaptureEnabled(false);
    Skylight->RegisterComponent();
    Air=Part<UExponentialHeightFogComponent>();
    Air->SetFogDensity(float(Number(TEXT("TJHaze="),.0071)));
    Air->SetFogCutoffDistance(2270000.f);
    Air->SetFogHeightFalloff(.055f);
    Air->SetStartDistance(950.);
    Air->SetFogInscatteringColor(FLinearColor(.48f,.53f,.69f));
    Air->SetFogMaxOpacity(.93f);
    Air->RegisterComponent();
    auto& P=View.PostProcessSettings;
#define TJ_POST(Key,Data) P.bOverride_##Key=true;P.Key=Data
    TJ_POST(AutoExposureMethod,AEM_Manual);
    TJ_POST(AutoExposureApplyPhysicalCameraExposure,false);
    TJ_POST(AutoExposureBias,float(Number(TEXT("TJEV="),0.0)));
    TJ_POST(BloomIntensity,.237f);
    TJ_POST(IndirectLightingIntensity,float(Number(TEXT("TJIndirect="),1.126)));
    TJ_POST(LumenSkylightLeaking,float(Number(TEXT("TJLeak="),.213)));
    TJ_POST(LumenSkylightLeakingTint,FLinearColor(.985f,.962f,.915f));
    TJ_POST(LumenFullSkylightLeakingDistance,float(Number(TEXT("TJLeakDepth="),177.)));
    TJ_POST(LumenAmbientOcclusionIntensity,.887f);
    TJ_POST(ColorGammaShadows,FVector4(1.006,1.001,.984,Number(TEXT("TJShadows="),1.093)));
    TJ_POST(FilmToe,float(Number(TEXT("TJToe="),.505)));
    TJ_POST(BloomThreshold,1.2f);
    TJ_POST(VignetteIntensity,.26f);
    TJ_POST(MotionBlurAmount,0.0);
    TJ_POST(ChromaticAberrationStartOffset,.95f);
    TJ_POST(ColorSaturation,FVector4(1.,1.,1.,1.014));
    TJ_POST(ColorContrast,FVector4(1.,1.,1.,1.014));
    TJ_POST(ColorGain,FVector4(1.03,1.,1.0,1.));
    TJ_POST(AmbientOcclusionIntensity,float(Number(TEXT("TJAO="),.729)));
    TJ_POST(AmbientOcclusionQuality,82.);
    TJ_POST(AmbientOcclusionRadiusInWS,true);
    TJ_POST(AmbientOcclusionRadius,float(Number(TEXT("TJRadius="),25.)));
    TJ_POST(AmbientOcclusionPower,1.1f);
    TJ_POST(DepthOfFieldFocalDistance,0.);
    TJ_POST(DepthOfFieldFstop,2.8f);
    TJ_POST(DepthOfFieldMinFstop,1.5f);
    TJ_POST(DepthOfFieldBladeCount,7);
    TJ_POST(DepthOfFieldSensorWidth,36.f);
    TJ_POST(ScreenSpaceReflectionIntensity,86.);
    TJ_POST(ScreenSpaceReflectionQuality,74.);
    TJ_POST(ScreenSpaceReflectionMaxRoughness,.62f);
    TJ_POST(LensFlareIntensity,0.0);
#undef TJ_POST
    const float Shade=FMath::Clamp(float(Number(TEXT("TJClose="),1.831)),0.f,6.f);
    if(Shade>0.f&&FApp::CanEverRender()){
        auto* Surface=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Tehran/Materials/M_CloseShade.M_CloseShade"));
        if(Surface){
            auto* Detail=UMaterialInstanceDynamic::Create(Surface,D);
            D->Keep.Add(Detail);
            Detail->SetScalarParameterValue(TEXT("Weight"),Shade);
            P.WeightedBlendables.Array.Add(FWeightedBlendable(1.f,Detail));
            UE_LOG(LogTemp,Display,TEXT("TJ :: detail shade %.3f"),Shade);
        }
    }
    View.PostProcessBlendWeight=1.f;
    View.bConstrainAspectRatio=false;
    Lights();StartSky();
}
void FTehran::UpdateSky(){
    Daylight();
    if(SkyMaterial){
        SkyMaterial->SetScalarParameterValue(TEXT("Wonder"),Wonder);
        double Glow=Story.Beat==EBeat::Ending?1.:Story.Beat==EBeat::Flight?Ease((Story.Time-4.89)/1.966):.0;
        if((Story.Free()&&Pref.Done)||(bTesting&&Flag(TEXT("TJStage"))))Glow=Wonder;
        if(Garden.Showing())Glow=Wonder*Ease((Garden.ShowTime-4.5)/2.9);
        SkyMaterial->SetScalarParameterValue(TEXT("Flight"),float(Glow));
        const double Sec=Flag(TEXT("TJHoldSky"))?0.:Clock;
        SkyMaterial->SetScalarParameterValue(TEXT("WindTime"),float(685.*FMath::Sin(Sec/685.)));
    }
    if(Frame==4)Skylight->RecaptureSky();
    Lighting();
}
void FTehran::UpdateView(){
    if(PC&&PC->PlayerCameraManager&&
       (FVector::DistSquared(View.Location,Eye*100.)>FMath::Square(164.)||
        FMath::Abs(FRotator::NormalizeAxis(View.Rotation.Yaw-Aim.Yaw))>38.||
        FMath::Abs(View.Rotation.Pitch-Aim.Pitch)>29.||FMath::Abs(View.FOV-Fov)>14.))
        PC->PlayerCameraManager->SetGameCameraCutThisFrame();
    View.Location=Eye*100.;
    View.Rotation=Aim;
    View.FOV=Fov;
}
