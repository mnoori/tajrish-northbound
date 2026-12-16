#pragma once
#include "CoreMinimal.h"
class UStaticMeshComponent;
struct FNeighbor
{
    UStaticMeshComponent* Body=nullptr;
    UStaticMeshComponent* AO=nullptr;
    FVector P=FVector::ZeroVector,Deviation=FVector::ZeroVector;
    FString Name;
    double S=0,Lane=0,BaseD=0,Heading=0,Dir=0,From=0,To=0,Speed=0,Twist=0,Offset=0,Yaw=0,Gaze=0,Nod=0;
    double Phase=0,Walk=0,Signal=0,Talk=0,Clock=0,Relax=0,Size=1;
    FVector2f Lips=FVector2f::ZeroVector;
    int32 Role=0,Spoken=0;
    TArray<FVector> Stroll;
    int32 StrollNext=1;
    double Pace=0.,RestAfter=0.,FollowYaw=0.;
    bool bReturn=false;
    bool bFrozen=false,bHidden=false;
    void Show(bool Show);
    void Pose(double Seconds);
};
