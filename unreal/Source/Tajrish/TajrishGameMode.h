#pragma once
#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/HUD.h"
#include "TajrishGameMode.generated.h"

struct FTehran;
UCLASS()
class TAJRISH_API ATajrishDirector : public AActor
{
    GENERATED_BODY()
public:
    ATajrishDirector();
    virtual void BeginPlay() override;
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;
    virtual void Tick(float DeltaSeconds) override;
    virtual void CalcCamera(float DeltaTime,FMinimalViewInfo& Out) override;
    UPROPERTY() TArray<TObjectPtr<UObject>> Keep;
    FTehran* City=nullptr;
};

UCLASS()
class TAJRISH_API ATajrishHUD : public AHUD
{
    GENERATED_BODY()
public:
    virtual void DrawHUD() override;
};

UCLASS()
class TAJRISH_API ATajrishGameMode : public AGameModeBase
{
    GENERATED_BODY()
public:
    ATajrishGameMode();
    virtual void StartPlay() override;
    UPROPERTY() TObjectPtr<ATajrishDirector> Director;
};
