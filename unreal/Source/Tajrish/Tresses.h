#pragma once
#include "CoreMinimal.h"
class UStaticMeshComponent;
struct FTehran;
namespace Tresses {
    void Prepare(FTehran& City);
    void Fit(UStaticMeshComponent* Body,const FString& ModelName);
    void Select(FTehran& City);
    void Update(UStaticMeshComponent* Body,const float* Pose);
}
