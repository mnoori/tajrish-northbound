#pragma once
#include "CoreMinimal.h"

class UStaticMesh;
class UStaticMeshComponent;

// Two non-adjacent sections of the Valiasr survey share one junction at
// grade. The bridge above it is scenery. Distances here are metres and
// timing is a designed game sequence, independent of rendering or audio.
struct FParkwaySignals
{
    static constexpr double East=2380.49637;
    static constexpr double North=10672.799492;
    static constexpr double StopAt=16.6;
    static constexpr int32 Red=0,Amber=1,Green=2;
    UStaticMeshComponent* Pole[2]={nullptr,nullptr};
    UStaticMesh* Signal[3]={nullptr,nullptr,nullptr};
    int32 Phase[2]={Red,Red};
    bool Inside[2]={false,false};

    static int32 Approach(double S){
        if(S>=East-88.&&S<=East+14.)return 0;
        if(S>=North-88.&&S<=North+14.)return 1;
        return -1;
    }
    static double Offset(int32 Arm,double S){return (Arm==0?East:North)-S;}
    static bool Intersects(double S,double T){
        return (FMath::Abs(S-East)<27.&&FMath::Abs(T-North)<27.)||
               (FMath::Abs(S-North)<27.&&FMath::Abs(T-East)<27.);
    }
    static bool Reserve(double S){
        return FMath::Abs(S-East)<13.||FMath::Abs(S-North)<13.;
    }
    void Reset(){Inside[0]=Inside[1]=false;}
    void Occupy(double S){
        if(FMath::Abs(S-East)<10.8)Inside[0]=true;
        if(FMath::Abs(S-North)<10.8)Inside[1]=true;
    }
    void Sequence(double Time){
        // 18 s green, 3 s amber and 3 s all-red. Wait past the
        // intergreen if a vehicle has not yet cleared the other approach.
        double U=FMath::Fmod(Time+8.,48.);
        for(int32 I=0;I<2;++I){
            double T=U-24.*I;
            if(T<0.)T+=48.;
            Phase[I]=Inside[1-I]||T>=21.?Red:T>=18.?Amber:Green;
        }
    }
    double Limit(double S,double V,double Target) const{
        const int32 I=Approach(S);
        if(I<0||Phase[I]==Green)return Target;
        const double Gap=Offset(I,S)-StopAt;
        if(Gap< -2.1)return Target;
        // Clear when already committed at the transition to amber.
        if(Phase[I]==Amber&&V>.48&&Gap<.17*V+V*V/7.6)return Target;
        if(Gap<=.14)return 0.;
        return FMath::Min(Target,FMath::Min(Gap*.94,FMath::Sqrt(5.2*Gap)));
    }
};
