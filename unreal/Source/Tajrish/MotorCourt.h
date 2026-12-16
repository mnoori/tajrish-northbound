#pragma once
#include "CoreMinimal.h"

struct FTehran;
namespace MotorCourt
{
    void Start(FTehran& City);
    void End(FTehran& City);
    void Step(FTehran& City,double Dt);
    void Draw(FTehran& City);
    bool Blocks(const FTehran& City,FVector P);
    void Test(FTehran& City);
}
