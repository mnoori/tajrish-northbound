#pragma once

#include "CoreMinimal.h"
class UGroomComponent;

namespace SecondSun
{
    STRANDMOTION_API bool ReadyToComb(UGroomComponent* Component,bool NewHost);
    // Accept one long style per world. Short and tied styles stay rigid.
    STRANDMOTION_API void TrackGroom(UGroomComponent* Component);
}
