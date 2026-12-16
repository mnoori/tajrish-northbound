#pragma once
#include "CoreMinimal.h"
struct FTehran;
struct FTrafficAgent;
class UStaticMeshComponent;
struct FTransit
{
    struct FCourse
    {
        double Lane=.1,Metric=1.,Slip=0.,Curvature=0.,Steering=0.,Limit=0.;
    };
    struct FStop{ double S; int32 Name; };
    struct FCoach
    {
        int32 Id=0,Next=0,At=-1;
        double Stay=0.,Elapsed=0.,Open=0.,Progress=0.,Remaining=0.,Last=0.,SpeedUp=0.;
        double Tire[4]={},Ax=0.,Ay=0.,Turn=0.,Near=100.;
        UStaticMeshComponent* Mirror=nullptr;
        class USceneCaptureComponent2D* Back=nullptr;
        double Delay=0.;
        UStaticMeshComponent* Steering=nullptr;
        UStaticMeshComponent* Wheels[4]={};
        UStaticMeshComponent* Doors[4]={};
        UStaticMeshComponent* Cast[5]={};
        FVector Origin=FVector::ZeroVector;
        FRotator Body=FRotator::ZeroRotator;
        bool Visible=true;
    };
    TArray<FCourse> Path;
    TArray<FStop> Stops;
    TArray<FCoach> Cars;
    int32 Rider=-1,View=0,From=-1,Departures=0,Platform=-1,AuditNext=-1;
    double Pitch=0.,Yaw=0.,Travel=0.,Held=0.,Boarding=0.,Approach=0.,Time=0.;
    int32 Visits=0,Planned=0;
    bool Requested=false,Started=false,Auto=false,Settled=false;
    double Trace=0.,Closest=1.e5;
    bool Riding()const{return Cars.IsValidIndex(Rider);}
    static void Start(FTehran& City);
    static void Trial(FTehran& City);
    void Deploy(FTehran& City,int32 Index);
    void Berth(FTehran& City,FCoach& Coach,int32 Index,double Dwell);
    FCourse Sample(const FTehran& City,double S)const;
    bool Reserved(const FTehran& City,double S)const;
    void Step(FTehran& City,double Dt);
    void Draw(FTehran& City,double Dt);
    bool Use(FTehran& City,double Dt);
    void Board(FTehran& City,int32 Station);
    bool Land(FTehran& City,int32 Station,bool Outside=false);
    void Camera(FTehran& City,double Dt);
    void Record(FTehran& City,const TCHAR* Event,int32 Index);
    bool Wants(FTehran& City,const FTrafficAgent& Bus,double BehindS,double BehindD,double Speed)const;
};
