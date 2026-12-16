#pragma once
#include "CoreMinimal.h"
struct FTehran;
namespace TJ {
struct FRainRig;
struct FPassingRain
{
    bool bSelected=false,bUnderCover=false;
    double Intensity=.0,Notice=.0,SoundCover=.0,RoadFilm=.0;
    TSharedPtr<FRainRig> Rig;
    void Switch(FTehran& W);
    void Update(FTehran& W);
    void Trial(FTehran& W);
};
}
