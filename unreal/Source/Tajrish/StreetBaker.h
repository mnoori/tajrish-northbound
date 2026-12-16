#pragma once
#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "StreetBaker.generated.h"

/** Editor bridge for the open, metric mesh library. */
UCLASS()
class TAJRISH_API UStreetBaker : public UBlueprintFunctionLibrary
{
    GENERATED_BODY()
public:
#if WITH_EDITOR
    UFUNCTION(BlueprintCallable, Category="Tajrish|Build")
    static bool ImportStreetMesh(const FString& FileName, const FString& AssetName);
    UFUNCTION(BlueprintCallable, Category="Tajrish|Build")
    static bool MakeCoiffure(const FString& FileName,const FString& Character,const FString& Shade);
#endif
};
