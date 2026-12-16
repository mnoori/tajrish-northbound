#pragma once
#include "CoreMinimal.h"
#include "Valiasr.h"
#include "Roadbed.h"
class UStaticMeshComponent;
class USceneComponent;
class USceneCaptureComponent2D;
class UPointLightComponent;
struct FTehran;

struct FDriveInput
{
    double Gas=0.,Brake=0.,Turn=0.,MouseX=0.,MouseY=0.,LookX=0.,LookY=0.;
    bool Parking=false,ReverseLook=false,Run=false,Assist=true;
};
struct FRide
{
    USceneComponent* Root=nullptr;
    UStaticMeshComponent* Body=nullptr;
    UStaticMeshComponent* Shadow=nullptr;
    UStaticMeshComponent* Operator=nullptr;
    UStaticMeshComponent* Wheels[4]={};
    Roadbed::FAxles Axles=Roadbed::FAxles::Model(false,false);
    double Travel=0.,Spin[4]{},LastCurvature=0.,OperatorSeed=.0;
    // A single-track vehicle has a steering yoke, two independent
    // rolling hubs and a helmet. Empty for the saloons.
    UStaticMeshComponent *Yoke=nullptr,*Helm=nullptr;
    double Plant=0.,LastPlant=0.,LastBar=0.,Tilt=0.,Tiller=0.;
    bool bOn=true;
    void TwoWheels(FTehran& City,const FString& Id,bool Small,bool Rider=true);
    void TwoWheelPose(FVector Origin,FRotator Attitude,double Curve,double Meters,Roadbed::ERoute Route,double Lean);
    void TwoWheelLights(const float* Strip,double Time);
    void Assemble(FTehran& City,const FString& Id,bool Compact=false,bool Hero=false);
    void Pose(FVector Origin,FRotator Rot,double Curvature,double Meters,Roadbed::ERoute Route,double Nose=0.,double Lean=0.);
    void Signals(double Time,double Brake,double Turn,bool Occupied=true);
    void Visible(bool On);
};
struct FInterior
{
    USceneComponent* Root=nullptr;
    UStaticMeshComponent *Cabin=nullptr,*Steering=nullptr,*Needles[2]={},*Charm=nullptr,*Glass=nullptr;
    UStaticMeshComponent* Hand[2]={};
    double HoldAt[2]={},Lift[2]={},TakeOff[2]={},Catch[2]={},LastWheel=0.,BenchTime=0.;
    bool bTestGloves=false;
    void Grasp(double Angle,double Dt);
    USceneCaptureComponent2D* Capture=nullptr;
    USceneCaptureComponent2D* Wing[2]={};
    UStaticMeshComponent* SideGlass[2]={};
    double WingDelay[2]={};
    bool bClose=false,bPassenger=false,bSide=true,bOccupied=false;
    int32 Detail=2;
    void ScheduleMirrors(double Dt,double Speed);
    double ViewYaw=0.;
    UPointLightComponent* Bounce=nullptr;
    bool bOn=true;
    double Delay=0,Tilt=0,TiltRate=0,Pitch=0,PitchRate=0,LastSpeed=0,LastSteer=0;
    void Assemble(FTehran& City);
    void Pose(FVector Origin,FRotator Rot,double SteeringAngle,double Speed,double RPM,double ForwardG,double LateralG,double Dt,bool RenderMirror);
    void Visible(bool On);
};
/** Kinematic single track model. Metres, seconds, radians internally except angles used by FRotator. */
struct FCarMotion
{
    // The long road is a navigation aid for the free-drive sedan.
    // Its world transform remains continuous through the central crossover.
    bool WorldPose=false;
    FVector GroundPosition=FVector::ZeroVector;
    FRotator RoadRotation=FRotator::ZeroRotator;
    double S=0,D=0,Vel=0,Psi=0,Steer=0,RPM=825,Lat=0,Accel=0;
    double Roll=0,Nose=0,Trip=0,WheelDistance=0,BrakeTime=0,StopImpulse=0;
    double GuidedD=.0,Limit=24.,Push=0.,SpeedHint=50.;
    int32 Gear=1;
    bool bStopped=false,bAssist=true;
    static constexpr double Axle=2.654;
    static constexpr double Radius=.302;
    void Place(double Station,double Lane);
    void Physics(double Dt,const FValiasr& Track,const FDriveInput& Input,double TrafficLimit,bool Small=false,double Wet=0.);
    FRotator Attitude(const FValiasr& Track)const;
    FVector Center(const FValiasr& Track)const;
    double Heading(const FValiasr& Track)const;
    void Impact(double Amount);
};
struct FTrafficAgent
{
    bool Loose=false;
    FVector Shifted=FVector::ZeroVector;
    double Heading=0.;
    FRide Car;
    double S=0,Lane=0,Speed=0,Target=0,Length=4.4,Home=0,Distance=0,Scale=1.;
    bool bTaxi=false,bCompact=false,bStatic=false,bBus=false,bCycle=false;
    double GuideWidth(double Default) const {return bCycle?(bStatic?.49:.515):Default;}
    double Envelope(double Default) const {
        if(!bCycle)return Default;
        if(!bStatic)return .63;
        const double K=FMath::DegreesToRadians(Offset);
        return Length*.5*FMath::Abs(FMath::Sin(K))+.441*FMath::Abs(FMath::Cos(K));
    }
    UStaticMeshComponent* Parked=nullptr;
    double Throttle=0,Headway=0.,BrakeGlow=0.,Offset=0.;
};
struct FTraveler
{
    FCarMotion Motion;
    FRide Ride;
    FInterior Cabin;
    FDriveInput Input;
    FVector Foot=FVector::ZeroVector,FootVel=FVector::ZeroVector,FollowPos=FVector::ZeroVector;
    FVector2D SD=FVector2D::ZeroVector;
    int32 Lens=0;
    double Yaw=0,Pitch=0,Bob=0,Bounce=0,Brake=0,Sensitivity=1.,FootHeight=1.658;
    double LookBack=0,RearTimer=0,AssistHold=0;
    bool bOnFoot=false,bGuided=true,bPullOver=false,bAssist=false,bCameraSeed=true;
    bool bMirror=true;
    // A journey always returns to the saloon. The red electric is selected
    // separately at either end of the boulevard in exploration mode.
    struct FYalda{
        FRide Vehicle;
        UStaticMeshComponent *Stand=nullptr,*Pointer=nullptr,*Glass[2]={};
        USceneCaptureComponent2D* Reflection[2]={};
        bool Active=false,Choice=false;
        int Next=0;
        double Delay=0.,Grip=0.,Indicated=0.,Kick=0.;
        void Build(FTehran&);
        void Update(FTehran&,double Dt);
        void Camera(FTehran&,double Bounce,double Advance);
    } Bike;
};
