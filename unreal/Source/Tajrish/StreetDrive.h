#pragma once
#include "CedarPhysics.h"

struct FTehran;
struct FValiasr;

namespace Cedar
{
    // Rigid bodies and the centre-line AI share an ID throughout an outing.
    // A contact wakes a parked or driven car, preserving its linear and yaw
    // momentum. Any later impacts in that queue use the same rigid bodies.
    struct FOther
    {
        FObstacle Body;
        double Quiet=0.,Time=0.,Scrape=0.,Crush[4]={};
        FVector2D Strike[4]={};
        bool Active=false;
    };
    struct FStreet
    {
        FDrive Drive;
        TArray<FOther> Others;
        TArray<FObstacle> Walls,Near;
        TMap<FIntPoint,TArray<int32>> Bins;
        double LastCrash=-20.,LastRadio=-20.,Reversing=0.,Arrival=-20.,Start=0.,Wheel=0.;
        double CamYaw=0.,CamHeight=0.,CamReach=0.,LastTune=-2.,DamageAt=-20.,CarTurn=.0;
        double CamSpeed=0.,RepairAt=-20.,Autopilot=0.;
        int32 Track=-2,Impacts=0,Swaps=0;
        bool Initialized=false,Reverse=false,Enabled=true,LeftHeld=false;
        // F2 only. Left asks for a slow practice turn. Either pedal takes over.
        enum class EPractice : uint8 { Off,Ready,Approach,Arc,Exit,Done };
        EPractice Practice=EPractice::Off;
        double HeadingAtGap=0.,RunOut=0.;
        int32 EntrySwaps=0;
        bool Turning()const{return Practice==EPractice::Approach||Practice==EPractice::Arc;}
        FVector2D Strike[4]={};
        FRotator LastPose=FRotator::ZeroRotator;
        bool IsActive(const FTehran& C)const;
        void Clear(FTehran& C);
        void StartDrive(FTehran& C);
        void Recover(FTehran& C,bool Doorway=false,double StartAt=-1.);
        void Advance(FTehran& C,double H);
        void ContinueTraffic(FTehran& C,double H);
        void DrawTraffic(FTehran& C);
        void Display(FTehran& C,double Dt);
        void View(FTehran& C,double Dt,double Bounce);
        void PauseCar(FTehran& C);
        void BuildWalls(const FTehran& C);
        void TickTraffic(FTehran& C,double Dt,bool Parked);
        void FinishTraffic(FTehran& C,double H);
        FVector2D Where(const FValiasr& Road,const FVector& P,double S) const;
        void Probe(FTehran& C);
        void Trace(FTehran& C);
    };
}

