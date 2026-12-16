#pragma once
#include "CoreMinimal.h"

struct FTehran;

namespace TJ
{
    // Zero toggles reception. Positive and negative detents tune forward/back.
    void RadioStep(FTehran& City, int32 Delta);
    int32 RadioTrack(const FTehran& City);    // zero based, -1 when off
    double RadioTime(const FTehran& City);    // elapsed seconds in the current selection
    double RadioDuration(const FTehran& City);
    const TCHAR* RadioTitle(int32 Track);
    int32 RadioCount();

    // Contact in world metres. Normal and tangential speeds in metres per second.
    void CrashSound(FTehran& City, FVector Where, double Speed, double Scrape=0.);
}
