#include "TajrishGameMode.h"
#include "Tehran.h"
#include "Tresses.h"
#include "Engine/World.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "UnrealClient.h"
#include "Misc/App.h"
#include "Misc/Paths.h"
#include "Components/SceneComponent.h"
#if WITH_EDITOR
#include "AssetCompilingManager.h"
#include "ShaderCompiler.h"
#endif

using namespace TJ;
ATajrishGameMode::ATajrishGameMode(){
    DefaultPawnClass=nullptr;
    HUDClass=ATajrishHUD::StaticClass();
    bStartPlayersAsSpectators=false;
}
void ATajrishGameMode::StartPlay(){
    Super::StartPlay();
    if(!IsRunningCommandlet())Director=GetWorld()->SpawnActor<ATajrishDirector>();
}
ATajrishDirector::ATajrishDirector(){
    PrimaryActorTick.bCanEverTick=true;
    PrimaryActorTick.TickGroup=TG_PrePhysics;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Tehran")));
    GetRootComponent()->SetMobility(EComponentMobility::Movable);
}
void ATajrishDirector::BeginPlay(){
    Super::BeginPlay();
    City=new FTehran(this);
    if(City->PC)City->Create();
}
void ATajrishDirector::EndPlay(const EEndPlayReason::Type Reason){
    if(City){City->Release();delete City;City=nullptr;}
    Super::EndPlay(Reason);
}
void ATajrishDirector::Tick(float DeltaSeconds){
    Super::Tick(DeltaSeconds);
    if(City&&City->PC)City->Step(DeltaSeconds);
}
void ATajrishDirector::CalcCamera(float DeltaTime,FMinimalViewInfo& Out){
    if(City)Out=City->View;
}
void ATajrishHUD::DrawHUD(){
    Super::DrawHUD();
    ATajrishGameMode* Game=GetWorld()->GetAuthGameMode<ATajrishGameMode>();
    if(Game&&Game->Director&&Game->Director->City&&Canvas)Game->Director->City->Paint(this,Canvas);
}

void FTehran::Create(){
    WallStart=FPlatformTime::Seconds();
    ShotName=Option(TEXT("TJShot="));
    ShotPath=Option(TEXT("TJOut="),FPaths::ProjectSavedDir());
    ShotAt=FMath::RoundToInt(Number(TEXT("TJFrames="),60));
    FString Shots=Option(TEXT("TJBook="));
    if(!Shots.IsEmpty())Views=Rows(Shots+TEXT(".cameras"));
    bLab=Flag(TEXT("TJLab"));bBare=Flag(TEXT("TJBare"));
    Wonder=Number(TEXT("TJMagic="),0.);
    PC->bAutoManageActiveCameraTarget=false;
    PC->bShowMouseCursor=false;
    PC->SetInputMode(FInputModeGameOnly());
    PC->SetViewTarget(D);
    Atmosphere();
    if(bLab)Object(TEXT("Calibration"));
    else{
        Road.Init(Rows(TEXT("circuit.tsv")),Rows(TEXT("route.txt")));
        ReadCity();Ready();
        Tresses::Prepare(*this);
    }
    UpdateSky();
    UpdateView();
    Watch();
    UE_LOG(LogTemp,Display,TEXT("TJ :: entered, %d models, %d footprints, %d lights, %.2f s"),Library.Num(),Obstacles.Num(),Lamps.Num(),FPlatformTime::Seconds()-WallStart);
#if WITH_EDITOR
    if(!ShotName.IsEmpty()){
        FAssetCompilingManager::Get().FinishAllCompilation();
        if(GShaderCompilingManager)GShaderCompilingManager->FinishAllCompilation();
    }
#endif
}
void FTehran::Step(float Dt){
    ++Frame;
    Age+=Dt;
    if(!bLab&&Frame==2&&bTesting&&Flag(TEXT("TJCedarTest"))){
        const bool OK=Cedar::RunTests(FPaths::Combine(ShotPath,ShotName+TEXT(".cedar.tsv")));
        UE_LOG(LogTemp,Display,TEXT("TJ :: Cedar %s"),OK?TEXT("pass"):TEXT("fail"));
        FPlatformMisc::RequestExit(false,TEXT("Cedar tests complete"));return;
    }
    if(!bLab&&Frame==2&&bTesting&&Flag(TEXT("TJScanBike"))){
        extern void CheckYalda(FTehran& W);
        CheckYalda(*this);FPlatformMisc::RequestExit(false,TEXT("Yalda audit done"));return;
    }
    if(!bLab&&Frame==2&&bTesting&&Flag(TEXT("TJTyres"))){
        extern void CheckTyres(FTehran& W);
        CheckTyres(*this);FPlatformMisc::RequestExit(false,TEXT("Axle check complete"));return;
    }
    if(!bLab&&Frame==2&&bTesting&&Flag(TEXT("TJCoachCheck"))){
        extern void CheckLineSeven(FTehran& W);
        CheckLineSeven(*this);FPlatformMisc::RequestExit(false,TEXT("Passenger trial complete"));return;
    }
    if(!bLab&&Frame==2&&bTesting&&Flag(TEXT("TJTerraces"))){
        extern void CheckTerraces(FTehran& W);
        CheckTerraces(*this);FPlatformMisc::RequestExit(false,TEXT("Field survey complete"));return;
    }
    if(!bLab&&Frame==2&&bTesting&&Flag(TEXT("TJPaths"))){TalkTest();FPlatformMisc::RequestExit(false,TEXT("Walk guide check done"));return;}
    if(!bLab&&Frame==2&&bTesting&&Flag(TEXT("TJWalkCheck"))){CheckAisles();FPlatformMisc::RequestExit(false,TEXT("Bazaar check done"));return;}
    if(!bLab&&Frame==2&&bTesting&&Flag(TEXT("TJLongCheck"))){CheckBoulevard();FPlatformMisc::RequestExit(false,TEXT("Valiasr check done"));return;}
    if(!bLab&&Frame==2&&bTesting&&Flag(TEXT("TJLogic"))){Sweep();FPlatformMisc::RequestExit(false,TEXT("Route sweep done"));return;}
    if(!bLab)Drive(FMath::Min(.1f,Dt));
    if(bLab&&!Views.IsEmpty())SetInspection();
    if(!bLab)Tresses::Select(*this);
    UpdateSky();
    if(!bLab)Rain.Update(*this);
    UpdateView();
    if(!ShotName.IsEmpty()){
        Measure();
        if(Frame>=ShotAt&&Flag(TEXT("NullRHI"))){
            Report();FPlatformMisc::RequestExit(false,TEXT("Tajrish headless check finished"));return;
        }
        if(Frame==ShotAt){
            const FString Suffix=Views.IsValidIndex(ViewIdx)?FString::Printf(TEXT("_%02d"),ViewIdx):FString();
            const FString File=FPaths::Combine(ShotPath,ShotName+Suffix+TEXT(".png"));
            FScreenshotRequest::RequestScreenshot(File,false,false);
            PendingAt=Frame;
            UE_LOG(LogTemp,Display,TEXT("TJ :: Requested %s frame %d %s %s"), *File,Frame,*Eye.ToString(),*Aim.ToString());
        }
        if(PendingAt>=0 && Frame>PendingAt+4 && !FScreenshotRequest::IsScreenshotRequested()){
            if(Views.IsValidIndex(ViewIdx+1)){
                PendingAt=-1; ++ViewIdx;
                ShotAt=Frame+FMath::RoundToInt(Number(TEXT("TJWait="),28));
                return;
            }
            Report();
            UE_LOG(LogTemp,Display,TEXT("TJ :: DONE %.2fs real time, %.1f s engine"),FPlatformTime::Seconds()-WallStart,Age);
            FPlatformMisc::RequestExit(false,TEXT("Tajrish Render Finished"));
        }
    }
}
void FTehran::SetInspection(){
    TArray<FString> V;
    if(!Views.IsValidIndex(ViewIdx) || Views[ViewIdx].ParseIntoArrayWS(V)<7)return;
    auto Val=[&](int I){return FCString::Atod(*V[I]);};
    double Station=Val(0),Lane=Val(1);
    Eye=Road.P(Station,Lane,Val(2),Lane>4.8);
    Aim=FRotator(Val(4),Road.Yaw(Station)+Val(3),0.);
    if(V.Num()>7&&V[7]==TEXT("XYZ")){
        Eye=FVector(Station,Lane,Val(2));
        Aim=FRotator(Val(4),Val(3),0.);
    }
    Fov=Val(5); Wonder=Val(6);
    if((Flag(TEXT("TJFitting"))||Flag(TEXT("TJSeam")))&&V.Num()>=10&&People.IsValidIndex(int(Val(0)))){
        auto& A=People[int(Val(0))];
        // Same eye height and working distance for each mark. The setting,
        // animations, skin shader and hair budget are shared with the game.
        const double T=Age+2.47*Val(0);
        A.Role=0;
        A.Talk=.0;A.Gaze=.084*FMath::Sin(T*1.6)+.005*Val(3);
        A.Nod=.049*FMath::Cos(T*1.397);
        A.Phase=V.Num()>12?Val(12):.613;A.Walk=Val(7);
        A.Signal=Val(8)*(.75+.27*FMath::Sin(T*3.12));
        A.Offset=Val(9);
        if(V.Num()>11){A.Talk=1.;A.Lips={float(Val(10)),float(Val(11))};}
        A.Pose(T);
        if(FMath::Abs(Val(3))<15.){
            A.Body->SetCustomPrimitiveDataFloat(10,float((Rad(Val(3))-A.Gaze)*4.31));
            A.Body->SetCustomPrimitiveDataFloat(11,float((FMath::Atan2(Val(2)-Val(4)-.027,Val(1))-A.Nod)*5.51));
        }
        Eye=A.P+Forward(A.Yaw+Val(3))*Val(1)+FVector(0.,0.,Val(2));
        const auto Target=A.P+Forward(A.Yaw)*.072+FVector(0.,0.,Val(4));
        Aim=(Target-Eye).Rotation();
    }
    if(V.Num()>=14&&Flag(TEXT("TJOrbit"))&&Flag(TEXT("TJCast"))&&People.IsValidIndex(int(Val(0)))){
        auto& A=People[int(Val(0))];
        const double T=Age;
        const double FramePeriod=FMath::Clamp(double(FApp::GetDeltaTime()),.001,.044);
        A.Gaze=FMath::Lerp(A.Gaze,Rad(Val(10)),1.-FMath::Exp(-10.*FramePeriod));
        A.Nod=FMath::Lerp(A.Nod,Rad(Val(11)),1.-FMath::Exp(-9.*FramePeriod));
        A.Talk=1.; A.Lips=FVector2f(Val(7),Val(8)); A.Pose(T);
        A.Body->SetCustomPrimitiveDataFloat(6,float(Val(9)));
        A.Body->SetCustomPrimitiveDataFloat(9,V.Num()>14?float(Val(14)):.38f);
        A.Body->SetCustomPrimitiveDataFloat(10,float(Val(12)));
        A.Body->SetCustomPrimitiveDataFloat(11,float(Val(13)));
        Eye=A.P+Forward(A.Yaw+Val(3))*Val(1)+FVector(0.,0.,Val(2));
        const FVector Target=A.P+Forward(A.Yaw)*.088+FVector(0.,0.,Val(4));
        Aim=(Target-Eye).Rotation();
        return;
    }
    if(V.Num()>=9&&Flag(TEXT("TJCast"))){
        for(auto& Face:People){
            Face.Talk=1.;Face.Lips=FVector2f(Val(7),Val(8));Face.Pose(2.);
            Face.Body->SetCustomPrimitiveDataFloat(6,V.Num()>9?float(Val(9)):0.f);
        }
    }
}

