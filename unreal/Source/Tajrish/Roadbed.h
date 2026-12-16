#pragma once
#include "CoreMinimal.h"

// SI throughout. The road surface, the sprung body and the hubs each have
// independent reference frames. Changing look, load or braking cannot take
// a contact patch off the road. All input yaw angles are in degrees.
namespace Roadbed
{
    enum class ERoute : uint8 { Short, Long, Side, Survey };
    inline ERoute Circuit(bool Long,bool Survey=false){return !Long?ERoute::Short:Survey?ERoute::Survey:ERoute::Long;}
    struct FAxles
    {
        double A,W,R,X;
        FVector Local(int32 I,double H=0.)const{return FVector(X+((I<2)?A:-A),(I%2)?-W:W,H);}
        double Load()const{return R>.34?.0042:.0031;}
        static FAxles Model(bool Small,bool Truck){
            if(Truck)return {1.4325,.704,.371,.1525};
            if(Small)return {1.22,.721,.302,0.};
            return {1.327,.743,.302,0.};
        }
    };
    struct FBed
    {
        FVector Center;
        FRotator Orientation;
        double Bump[4]{};
        int32 Missing=0;
        FVector ForParking(const FAxles& Car)const;
    };
    FBed Fit(ERoute Route,FVector P,FRotator Attitude,const FAxles& Car);
    // Step in metres along the chassis centre. Positive advances forward.
    double PathFactor(const FAxles& Car,int32 I,double Curvature);
    double Steering(const FAxles& Car,int32 I,double Curvature);
    double Height(ERoute Route,FVector2D P,double IfMissing,bool& Found);
}
