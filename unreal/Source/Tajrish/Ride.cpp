#include "Ride.h"
#include "CedarGrip.h"
#include "Tehran.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Components/PointLightComponent.h"
#include "Components/SceneCaptureComponent2D.h"
#include "Materials/MaterialInstanceDynamic.h"
using namespace TJ;
namespace
{
    FTransform Local(FVector P,FRotator R=FRotator::ZeroRotator){return FTransform(R,P*100.);}
}
void FRide::Assemble(FTehran& City,const FString& Id,bool Compact,bool Hero){
    Root=City.Pivot();
    const bool Truck=Id==TEXT("Barbar");
    Axles=Roadbed::FAxles::Model(Compact,Truck);
    const int32 Drivers[]={3,6,11,9,0,2,4,7};
    const int32 Index=(int32(GetTypeHash(Id)&0x7FFFu)+City.Traffic.Num()*5)%8;
    const int32 Driver=Hero?(Id==TEXT("Aftab")?0:2):Drivers[Index];
    OperatorSeed=Driver*2.4486;
    const auto Name=FString::Printf(TEXT("Driver%02d"),Driver);
    Body=City.Object(Id+TEXT("Body"),FVector::ZeroVector,FRotator::ZeroRotator,FVector::OneVector,true,Root);
    Operator=City.Object(Name,Truck?FVector(.273,-.358,1.355):FVector(-.121,-.358,1.167),FRotator::ZeroRotator,FVector::OneVector,false,Body);
    Operator->SetCullDistance(5550.f);
    Shadow=City.Object(Truck?TEXT("HaulerBase"):Compact?TEXT("Contact1"):TEXT("Contact0"),FVector::ZeroVector,FRotator::ZeroRotator,FVector::OneVector,false,Root);
    FString WheelName=Hero?TEXT("Alloy"):TEXT("Radial"); WheelName+=Compact?TEXT("1"):TEXT("0");
    if(Truck)WheelName=TEXT("HaulerTyre");
    for(int32 I=0;I<4;++I){
        double Sign=I%2==0?1.:-1.;
        Wheels[I]=City.Object(WheelName,Axles.Local(I,Axles.R),
           FRotator(0.,Sign>0?0.:180.,0.),FVector::OneVector,true,Root);
    }
}
void FRide::Visible(bool On){
    if(bOn==On)return;
    bOn=On;Root->SetVisibility(On,true);
}
void FRide::Pose(FVector Origin,FRotator Rot,double Curvature,double Meters,Roadbed::ERoute Route,double Nose,double Lean){
    if(Yoke){TwoWheelPose(Origin,Rot,Curvature,Meters,Route,Lean);return;}
    // Integrate four paths around one instantaneous centre. Using the angle
    // at the midpoint avoids changing total wheel travel at a steering step.
    const double K=.5*(LastCurvature+Curvature);
    const double Advance=Meters-Travel;
    LastCurvature=Curvature;Travel=Meters;
    for(int32 I=0;I<4;++I){
        Spin[I]=FMath::Fmod(Spin[I]+Advance*Roadbed::PathFactor(Axles,I,K)/Axles.R,UE_DOUBLE_TWO_PI);
    }
    if(!bOn)return;
    const auto Bed=Roadbed::Fit(Route,Origin,Rot,Axles);
    Root->SetWorldTransform(Local(Bed.Center,Bed.Orientation));
    // Limit bump against the actual wheel arches. Roll is about a centre
    // above the tyre contact plane, separate from the unsprung masses.
    // The saloon has a 356 mm arch with a 21 mm rolled lip, and a
    // tread envelope of 314 mm including the shoulder and grooves.
    // Under a full load leave a few millimetres for the steer sweep.
    const bool Hauler=Axles.R>.34;
    double Clearance=Hauler?.031:.026;
    for(double V:Bed.Bump)Clearance=FMath::Min(Clearance,(Hauler?.032:.027)-FMath::Max(.0,V));
    Clearance=FMath::Max(0.,Clearance);
    const double Stroke=Rad(FMath::Abs(Nose)*(Axles.A+Axles.X)+FMath::Abs(Lean)*Axles.W);
    const double Limit=FMath::Min(1.,Clearance/FMath::Max(.0001,Stroke));
    const FRotator Load(Nose*Limit,.0,Lean*Limit);
    const FVector Pivot(0.,0.,Axles.R+.105);
    const FVector Shift=Pivot-Load.RotateVector(Pivot)+FVector(.0,.0,Hauler?.029:.004);
    Body->SetRelativeLocationAndRotation(Shift*100.,Load);
    for(int32 I=0;I<4;++I){
        const double Sign=I%2==0?1.:-1.;
        const double Angle=Deg(Roadbed::Steering(Axles,I,Curvature));
        const double H=Axles.R-Axles.Load()+Bed.Bump[I];
        Wheels[I]->SetRelativeLocationAndRotation(Axles.Local(I,H)*100.,FRotator(-Sign*Deg(Spin[I]),Angle+(Sign<0?180.:0.),0.));
    }
}
void FRide::Signals(double Time,double Brake,double Turn,bool Occupied){
    if(!bOn)return;
    const float Pulse=FMath::Fmod(Time+.059*OperatorSeed,.75)<.392?1.f:0.f;
    const float Strip[]={float(FMath::Clamp(Brake,0.,1.)),Turn<-.5?Pulse:0.f,Turn>.5?Pulse:0.f};
    Body->SetCustomPrimitiveDataFloatArray(3,MakeArrayView(Strip));
    if(Yoke){TwoWheelLights(Strip,Time);return;}
    if(!Operator)return;
    if(Occupied!=Operator->IsVisible())Operator->SetVisibility(Occupied);
    if(!Occupied)return;
    const float Yaw=.066f*FMath::Sin(Time*.831+OperatorSeed)+.115f*FMath::Sin(Time*.312-OperatorSeed);
    const float Blink=float(Ease(1.-FMath::Abs(FMath::Fmod(Time+OperatorSeed,4.136)-.154)/.129));
    const float PoseData[]={float(FMath::Sin(Time*1.49+OperatorSeed)*.348),Yaw,.006f,0.f,Blink};
    Operator->SetCustomPrimitiveDataFloatArray(2,MakeArrayView(PoseData));
}
void FInterior::Assemble(FTehran& City){
    Root=City.Pivot();
    auto Spawn=[&](const TCHAR* Id,FVector P){
        return City.Object(Id,P,FRotator::ZeroRotator,FVector::OneVector,false,Root);
    };
    Cabin=Spawn(TEXT("Cabin"),FVector::ZeroVector);
    Cabin->SetCastShadow(true);
    Steering=Spawn(TEXT("Steering"),FVector(.285,-.361,Number(TEXT("TJHub="),.726)));
    bTestGloves=City.bTesting&&Flag(TEXT("TJHands"));
    if(!Flag(TEXT("TJNoHands"))){
        Hand[0]=Spawn(TEXT("LeftGrip"),Steering->GetRelativeLocation()*.01);
        Hand[1]=Spawn(TEXT("RightGrip"),Steering->GetRelativeLocation()*.01);
        for(auto* H:Hand)H->SetBoundsScale(1.63f);
    }
    for(int32 I=0;I<2;++I)Needles[I]=Spawn(TEXT("DialNeedle"),FVector(.503,I==0?-.461:-.261,.826));
    Charm=Spawn(TEXT("Chime"),FVector(.339,-.110,1.272));
    Charm->SetRelativeScale3D(FVector(.781));
    Glass=Spawn(TEXT("Rearview"),FVector(.343,-.110,1.304));
    Bounce=City.Part<UPointLightComponent>(Root);
    Bounce->SetIntensityUnits(ELightUnits::Candelas);
    Bounce->SetLightColor(Hex(TEXT("ffdeb0")));
    Bounce->SetIntensity(float(Number(TEXT("TJBounce="),.52)));
    Bounce->SetAttenuationRadius(116.f);
    Bounce->SetCastShadows(false);
    Bounce->SetSourceRadius(26.);
    Bounce->SetRelativeLocation(FVector(8.,-27.,112.));
    Bounce->RegisterComponent();
    for(int32 I=0;I<2;I++){
        double S=I==0?-1.:1.;
        SideGlass[I]=Spawn(TEXT("WingGlass"),FVector(.573,.855*S,.974));
        SideGlass[I]->SetRelativeRotation(FRotator(.0,-9.*S,.0));
        SideGlass[I]->SetCastShadow(false);
    }
    if(Flag(TEXT("TJNoMirror")))return;
    auto Reflection=[&](UStaticMeshComponent* Surface,int32 W,int32 H,bool Outside)->USceneCaptureComponent2D*{
        auto* Material=Surface->CreateDynamicMaterialInstance(0);
        if(!Material)return nullptr;
        auto* RT=NewObject<UTextureRenderTarget2D>(City.D);
        RT->ClearColor=FLinearColor(.045f,.068f,.082f);
        RT->bAutoGenerateMips=false;
        RT->InitCustomFormat(W,H,PF_FloatRGBA,true);
        RT->UpdateResourceImmediate(true);
        Material->SetTextureParameterValue(TEXT("Rear"),RT);
        auto* View=City.Part<USceneCaptureComponent2D>(Root);
        View->TextureTarget=RT;
        // Capture linear, resolved HDR so subsurface profiles are evaluated before
        // the mirror is sampled by the main view. It receives the film curve once.
        View->CaptureSource=Outside||Flag(TEXT("TJRawMirror"))?SCS_SceneColorHDR:SCS_FinalColorHDR;
        View->bCaptureEveryFrame=false;View->bCaptureOnMovement=false;
        View->bAlwaysPersistRenderingState=true;
        View->LODDistanceFactor=Outside?4.36f:2.53f;
        View->ShowFlags.SetMotionBlur(false);
        View->ShowFlags.SetAmbientOcclusion(false);
        View->ShowFlags.SetDynamicShadows(false);
        View->ShowFlags.SetScreenSpaceReflections(false);
        // A mirror updates less often than the main view. Between updates
        // a moving background has no corresponding temporal samples.
        View->ShowFlags.SetTemporalAA(!Outside&&Flag(TEXT("TJMirrorTAA")));
        View->ShowFlags.SetBloom(false);
        View->ShowFlags.SetContactShadows(false);
        View->PostProcessSettings.bOverride_AutoExposureMethod=true;
        View->PostProcessSettings.AutoExposureMethod=AEM_Manual;
        View->PostProcessSettings.bOverride_AutoExposureApplyPhysicalCameraExposure=true;
        View->PostProcessSettings.AutoExposureApplyPhysicalCameraExposure=false;
        View->PostProcessSettings.bOverride_AutoExposureBias=true;
        View->PostProcessSettings.AutoExposureBias=0.f;
        View->PostProcessSettings.bOverride_DynamicGlobalIlluminationMethod=true;
        View->PostProcessSettings.DynamicGlobalIlluminationMethod=EDynamicGlobalIlluminationMethod::None;
        View->PostProcessSettings.bOverride_ReflectionMethod=true;
        View->PostProcessSettings.ReflectionMethod=EReflectionMethod::None;
        for(auto* Limb:Hand)if(Limb)View->HideComponent(Limb);
        View->HideComponent(Glass);View->HideComponent(Charm);
        for(auto* G:SideGlass)View->HideComponent(G);
        return View;
    };
    Capture=Reflection(Glass,704,192,false);
    if(Capture){
        Capture->SetRelativeLocationAndRotation(FVector(-13.,-4.,121.6),FRotator(4.7,174.,0.));
        Capture->FOVAngle=74.f;
        Capture->MaxViewDistanceOverride=21500.f;
        Capture->RegisterComponent();
    }
    if(Flag(TEXT("TJNoWing")))return;
    for(int32 I=0;I<2;I++){
        const float S=I==0?-1.f:1.f;
        Wing[I]=Reflection(SideGlass[I],220,112,true);
        if(!Wing[I])continue;
        Wing[I]->SetRelativeLocationAndRotation(FVector(48.,89.6*S,98.),FRotator(-3.1,180.-15.6*S,.0));
        Wing[I]->FOVAngle=42.8f;
        Wing[I]->MaxViewDistanceOverride=12000.f;
        Wing[I]->RegisterComponent();
    }
}

// Feed one hand at a time around the wheel. A locked grip inherits the true
// steering increment. A hand crossing its comfortable span uncurls, floats off
// the rim, and returns to the other end of the arc as its partner takes load.
void FInterior::Grasp(double Angle,double Dt){
    if(!Hand[0]||!Hand[1])return;
    const double Delta=Angle-LastWheel;
    LastWheel=Angle;
    double Loose[2]{};
    const bool FreeHands=!bTestGloves&&Cedar::FeedStreetHands(Steering,Angle,Dt,HoldAt,Loose);
    if(FreeHands)Lift[0]=Lift[1]=0.;
    else if(FMath::Abs(Delta)>108.){HoldAt[0]=HoldAt[1]=0.;Lift[0]=Lift[1]=0.;}
    for(int I=0;I<2;I++){
        const int S=I?1:-1;
        const bool DrivingDown=Delta*S>0.;
        const double Neutral=Number(TEXT("TJNeutral="),34.);
        double Release=0.;
        if(FreeHands)Release=Loose[I];
        else if(Lift[I]>0.){
            Lift[I]=FMath::Max(0.,Lift[I]-Dt);
            const double Step=Ease(1.-Lift[I]/.289);
            HoldAt[I]=FMath::Lerp(TakeOff[I],Catch[I],Step);
            Release=FMath::Square(FMath::Sin(Step*UE_DOUBLE_PI));
        }else{
            HoldAt[I]=FMath::Clamp(HoldAt[I]+Delta,-33.,33.);
            if(Lift[1-I]<=0.){
                const bool End=FMath::Abs(HoldAt[I])>(DrivingDown?21.:29.);
                const bool Straight=FMath::Abs(Angle)<11.&&FMath::Abs(HoldAt[I]-Angle)>9.;
                if(End||Straight){
                    Lift[I]=.289;
                    TakeOff[I]=HoldAt[I];
                    Catch[I]=Straight?Angle:-FMath::Sign(HoldAt[I])*13.5;
                }
            }
        }
        const FRotator R(-21.,0.,HoldAt[I]-S*Neutral);
        const FVector Hub=Steering->GetRelativeLocation();
        const FVector Offset=R.RotateVector(FVector(-1.4,3.1*S,.0)*Release);
        const FTransform Pose(R,Hub+Offset);
        Hand[I]->SetRelativeTransform(Pose);
        // Analytic two-link solve in the cabin frame, centimetres.
        const FVector Shoulder(-20.2,-36.1+18.95*S,97.2);
        const FVector Wrist=Pose.TransformPosition(FVector(-9.6,S*21.0,-.55));
        const FVector Direction=(Wrist-Shoulder).GetSafeNormal();
        constexpr double Upper=31.81, Lower=27.6;
        const double Span=FMath::Clamp(FVector::Distance(Wrist,Shoulder),Upper-Lower+.1,Upper+Lower-.1);
        const double Along=(Upper*Upper+Span*Span-Lower*Lower)/(2.*Span);
        const double Drop=FMath::Sqrt(FMath::Max(0.,Upper*Upper-Along*Along));
        const FVector Bend=FVector::VectorPlaneProject(FVector(.0,S*.32,-1.),Direction).GetSafeNormal();
        const FVector Elbow=Shoulder+Direction*Along+Bend*Drop;
        const FVector P=Pose.InverseTransformPosition(Elbow)-FVector(-32.9,S*17.239,-14.025);
        const float Flex[]={float(P.X),float(P.Y),float(P.Z),float(Release),float(S)};
        Hand[I]->SetCustomPrimitiveDataFloatArray(0,MakeArrayView(Flex));
    }
}
void FInterior::Visible(bool On){
    if(bOn==On)return;
    bOn=On;
    Root->SetVisibility(On,true);
    Delay=0;WingDelay[0]=0.;WingDelay[1]=.043;
}
void FInterior::Pose(FVector Origin,FRotator Rot,double SteeringAngle,double Speed,double RPM,double ForwardG,double LateralG,double Dt,bool RenderMirror){
    if(!bOn)return;
    Root->SetWorldTransform(Local(Origin,Rot));
    double SteeringDegrees=Deg(SteeringAngle)*10.3;
    if(bTestGloves){
        BenchTime+=Dt;
        SteeringDegrees=BenchTime<3.?0.:111.*FMath::Sin((BenchTime-3.)*1.621);
    }
    Steering->SetRelativeRotation(FRotator(-21.,0.,SteeringDegrees));
    Grasp(SteeringDegrees,Dt);
    Needles[0]->SetRelativeRotation(FRotator(-18.,0.,141.+FMath::Clamp(RPM/10000.,0.,1.)*258.));
    Needles[1]->SetRelativeRotation(FRotator(-18.,0.,141.+FMath::Clamp(FMath::Abs(Speed)*.018,0.,1.)*258.));
    for(double T=Dt;T>1.e-6;T-=1./120.){
        const double H=FMath::Min(T,1./120.);
        TiltRate+=H*(-64.*Tilt-4.52*TiltRate-6.1*LateralG);
        PitchRate+=H*(-63.*Pitch-4.3*PitchRate-4.75*ForwardG);
        Tilt+=TiltRate*H;
        Pitch+=PitchRate*H;
    }
    Charm->SetRelativeRotation(FRotator(FMath::Clamp(Deg(Pitch),-40.,40.),.0,FMath::Clamp(-Deg(Tilt),-40.,40.)));
    if(bPassenger||!RenderMirror)return;
    ScheduleMirrors(Dt,Speed);
}
void FInterior::ScheduleMirrors(double Dt,double Speed){
    // Close-ups get a full view and no time slicing. During driving the centre
    // and wing mirrors take turns. Use interpolated intervals in actual seconds.
    static const bool Baseline=Flag(TEXT("TJFullMirror"));
    static const bool Raw=Flag(TEXT("TJRawMirror"));
    const bool Full=Baseline||bClose||Detail>=3;
    const double Moving=Clamp01(FMath::Abs(Speed)*.108);
    const double MainRate=FMath::Lerp(7.,Detail<=0?12.:Detail==1?14.:16.,Moving);
    const double WingRate=FMath::Lerp(4.,Detail==1?7.5:10.,Moving);
    const double C=1./(Full?16.:Number(TEXT("TJCenterRate="),MainRate));
    const double W=1./(Full?10.:Number(TEXT("TJWingRate="),WingRate));
    const int32 I=ViewYaw>9.?1:0;
    const bool Side=!bClose&&bSide&&Wing[I]&&FMath::Abs(ViewYaw)<109.;
    const bool Center=Capture&&(bClose||(ViewYaw>-38.&&ViewYaw<69.));
    Delay=Center?FMath::Max(-2.*C,Delay-Dt):0.;
    WingDelay[I]=Side?FMath::Max(-2.*W,WingDelay[I]-Dt):0.;
    WingDelay[1-I]=0.;
    const bool Due=Center&&(bClose||Delay<=0.);
    const bool Outside=Side&&WingDelay[I]<=0.;
    // The exterior render is viewed through a few hundred pixels of glass.
    // Distant small details and a second post stack add little at this scale.
    auto Grade=[&](USceneCaptureComponent2D* Mirror,bool Lateral){
        const bool ColorPass=!Lateral&&!Raw&&(Full||bOccupied);
        Mirror->CaptureSource=ColorPass?SCS_FinalColorHDR:SCS_SceneColorHDR;
        const double Factor=Number(TEXT("TJMirrorLOD="),Detail==0?6.7:Detail==1?5.31:4.21);
        Mirror->LODDistanceFactor=Full?(Lateral?4.36f:2.53f):float((Lateral?1.37:1.)*Factor);
        const double Limit=Number(TEXT("TJRearRange="),Detail==0?89.:Detail==1?116.:151.);
        Mirror->MaxViewDistanceOverride=Full?(Lateral?12000.f:21500.f):float((Lateral?.7:1.)*Limit*100.);
    };
    if(Due&&(!Outside||Delay/C<=WingDelay[I]/W)){
        Grade(Capture,false);
        Capture->FOVAngle=bClose?64.28f:74.f;
        Capture->SetRelativeRotation(FRotator(bClose?4.24:4.7,bClose?169.7:174.,0.));
        Capture->CaptureSceneDeferred();
        Delay=bClose?0.:FMath::Max(-.35*C,Delay+C);
    }else if(Outside){
        Grade(Wing[I],true);
        Wing[I]->CaptureSceneDeferred();
        WingDelay[I]=FMath::Max(-.35*W,WingDelay[I]+W);
    }
}
void FCarMotion::Place(double Station,double Lane){
    *this=FCarMotion();
    S=Station;D=GuidedD=Lane;
}
void FCarMotion::Impact(double Amount){
    StopImpulse=FMath::Max(StopImpulse,FMath::Clamp(Amount,0.,1.));
}
void FCarMotion::Physics(double H,const FValiasr& R,const FDriveInput& In,double TrafficLimit,bool Small,double Wet){
    constexpr double G=9.80665;
    const auto Road=R.Sample(S);
    const double K=Road.K;
    const double Span=Small?1.22:Axle;
    // Limit the acceleration ellipse by surface conditions. The scooter
    // has 24 degrees of lean travel and is set up for seated street riding.
    const double Grip=Small?FMath::Lerp(.77,.56,Clamp01(Wet)):.91;
    const double TurnLimit=Small?FMath::Lerp(3.96,3.21,Clamp01(Wet)):8.;
    double V=FMath::Abs(Vel);
    const double Input=FMath::Clamp(In.Turn,-1.,1.);
    const double Deflection=FMath::Atan(Span*R.K(S,D));
    const double Sign=Vel<-.02?-1.:1.;
    const double DesiredOffset=FMath::Clamp(D+Input*2.2,-Road.Inside+1.22,Road.Outside-1.23);
    const double Response=Follow(6.8,H);
    double TargetSteer;
    if(In.Assist){
        // Let go to follow the current line. Steering moves that line to either side.
        GuidedD=FMath::Clamp(GuidedD+Input*H*FMath::Min(V*.51,4.3)*Sign,-Road.Inside+1.14,Road.Outside-1.14);
        GuidedD=FMath::Clamp(GuidedD,D-2.4,D+2.4);
        double Look=FMath::Max(3.3,V*.55);
        const double Planned=FMath::Atan(Span*R.K(S+Sign*1.25,GuidedD));
        const double DesiredHeading=FMath::Atan((GuidedD-D)*1.45/Look)-Deflection*.46;
        TargetSteer=Planned+(DesiredHeading-Psi)*FMath::Min(1.52,7.2/Look)*Sign*(Span/Axle);
    }else{
        GuidedD=DesiredOffset;
        TargetSteer=Input*((Small?.316:.55)/(1.+V*V*(Small?.017:.013)));
    }
    // Tire lateral acceleration bound. The controller anticipates curvature, especially at the two returns.
    double Allowed=FMath::Atan(Span*TurnLimit/FMath::Max(1.,V*V));
    TargetSteer=FMath::Clamp(TargetSteer,-Allowed,Allowed);
    const double MaxSteer=Small?.341:.568;
    TargetSteer=FMath::Clamp(TargetSteer,-MaxSteer,MaxSteer);
    const double Rate=FMath::Min(1.6*H,FMath::Abs(TargetSteer-Steer)*Response);
    Steer+=FMath::Sign(TargetSteer-Steer)*Rate;
    Limit=Small?18.4:23.8;SpeedHint=25.;
    for(int I=0;I<14;++I){
        double Sample=I*3.25;
        double KC=FMath::Abs(R.K(S+Sample*Sign,D*.85));
        double CurveLimit=FMath::Sqrt((Small?TurnLimit*.89:4.6)/FMath::Max(.0002,KC));
        SpeedHint=FMath::Min(SpeedHint,FMath::Sqrt(CurveLimit*CurveLimit+2.*(Small?3.35:4.8)*Sample));
    }
    Limit=FMath::Min(Limit,SpeedHint);
    if(Vel>-.15)Limit=FMath::Min(Limit,TrafficLimit);
    const double Beta=FMath::Atan(.5*FMath::Tan(Steer));
    const double Slope=Rad(R.Pitch(S,D));
    bool Reverse=In.Brake>.05 && In.Gas<.05 && !In.Parking;
    BrakeTime=Reverse&&Vel<.18?BrakeTime+H:0.;
    double Force=0.;
    if(In.Gas>.04)Force+=In.Gas*(Vel<-.12?7.9:FMath::Max(1.9,4.65-.097*V));
    if(In.Brake>.04)Force-=In.Brake*(Vel>.10?7.65:BrakeTime>.28?3.05:0.);
    if(Small){
        // Design load 198 kg including rider. 720 N off the line,
        // 6.6 kW available at the contact patch, CdA 0.58 m².
        Force=In.Gas*FMath::Min(720./198.,6600./(198.*FMath::Max(1.,V)));
        if(Vel<-.12&&In.Gas>.05)Force=5.7;
        if(In.Brake>.04)Force-=In.Brake*(Vel>.10?6.8:BrakeTime>.28?1.4:0.);
        if(In.Gas<.04&&Vel>.25)Force-=.63*Ease((V-.25)/2.18);
    }
    const double Grad=-G*FMath::Sin(Slope)*FMath::Cos(Psi+Beta);
    const double Resistance=(Small?.019:.015)*G*FMath::Cos(Slope)+(Small?.5*1.057*.58/198.:.00046)*Vel*Vel;
    double Long=Grad+Force-Sign*Resistance;
    bool Stopped=V<.13 && In.Gas<.03 && (!Reverse||BrakeTime<.28);
    if((In.Parking||bStopped)&&V<.17)Stopped=true;
    if(In.Parking||bStopped)Long=-Sign*8.35;
    if(V>Limit-.3 && Sign*Long>0.)Long*=Clamp01((Limit-V)/.3);
    if(V>Limit)Long=Sign*FMath::Min(Long*Sign,-FMath::Min(8.3,1.85+4.25*(V-Limit)));
    double LatA=Vel*Vel*FMath::Cos(Beta)*FMath::Tan(Steer)/Span;
    const double MaxLong=FMath::Sqrt(FMath::Max(1.,FMath::Square(Grip*G)-LatA*LatA));
    Long=FMath::Clamp(Long,-MaxLong,MaxLong);
    const double Last=Vel;
    if(Stopped)Vel=0.;
    else Vel=FMath::Clamp(Vel+H*Long,Small?-1.14:-5.4,25.4);
    if(In.Parking && Last*Vel<0)Vel=0.;
    const double Vmid=.5*(Vel+Last);
    const double ds=H*Vmid*FMath::Cos(Psi+Beta)/FMath::Max(.23,1.-K*D);
    S=R.Wrap(S+ds);
    D+=H*Vmid*FMath::Sin(Psi+Beta);
    Psi+=H*Vmid*FMath::Cos(Beta)*FMath::Tan(Steer)/Span-ds*K;
    Psi=FMath::UnwindRadians(Psi);
    const double Margin=Small?.551*FMath::Abs(FMath::Cos(Psi))+.946*FMath::Abs(FMath::Sin(Psi))+.124+.99*FMath::Abs(FMath::Sin(Rad(Roll)))
        :.91*FMath::Abs(FMath::Cos(Psi))+2.19*FMath::Abs(FMath::Sin(Psi))+.064;
    const double SafeD=FMath::Clamp(D,-Road.Inside+Margin,Road.Outside-Margin);
    if(SafeD!=D){
        const double Slide=FMath::Abs(Vel*FMath::Sin(Psi+Beta));
        if(Slide>1.4)Impact(Slide*.077);
        D=SafeD;
        GuidedD=FMath::Clamp(GuidedD,-Road.Inside+1.28,Road.Outside-1.28);
        Vel*=1.-H*FMath::Min(9.,.7+Slide);
        Psi=FMath::Lerp(Psi,-Beta*.78,Follow(13.,H));
    }
    Push=Long;
    Lat=FMath::Lerp(Lat,LatA,Follow(7.,H));
    Accel=FMath::Lerp(Accel,Stopped?0.:Long,Follow(8.,H));
    Nose=FMath::Lerp(Nose,Accel*.163,Follow(8.,H));
    Roll=FMath::Lerp(Roll,Small?Deg(FMath::Atan2(Lat,G)):-Lat*.26,Follow(Small?11.6:9.,H));
    Trip+=FMath::Abs(Vmid*H);
    WheelDistance+=Vmid*H;
    StopImpulse*=FMath::Exp(-H*6.);
    if(Small){
        // 2:1 reduction to a compact rear motor. Match the tire model used for animation.
        const double RadiusAtAngle=.041+(.233-.041)*FMath::Cos(Rad(Roll));
        RPM=120.*FMath::Abs(Vel)*FMath::Cos(Beta)/(UE_DOUBLE_TWO_PI*RadiusAtAngle);
        Gear=1;
        return;
    }
    static constexpr double Ratios[5]={3.31,1.92,1.27,.96,.76};
    int Id=Gear-1;
    double rpm0=V/(2.*UE_DOUBLE_PI*Radius)*60.*4.06;
    if(rpm0*Ratios[Id]>4820 && Id<4)++Id;
    else if(Id>0 && rpm0*Ratios[Id]<1880)--Id;
    Gear=Id+1;
    RPM=FMath::Lerp(RPM,FMath::Max(829.+In.Gas*526.,rpm0*Ratios[Id]),Follow(9.7,H));
}
FVector FCarMotion::Center(const FValiasr& R)const{return WorldPose?GroundPosition:R.P(S,D,.008);}
double FCarMotion::Heading(const FValiasr& R)const{return WorldPose?RoadRotation.Yaw:R.Yaw(S)+Deg(Psi);}
FRotator FCarMotion::Attitude(const FValiasr& R)const{
    if(WorldPose)return RoadRotation;
    const auto At=R.Pose(S,D);
    return FRotator(At.Pitch,At.Yaw+Deg(Psi),At.Roll);
}
