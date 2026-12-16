#include "Ride.h"
#include "Tehran.h"
using namespace TJ;

void FRide::TwoWheels(FTehran& City,const FString& Id,bool Small,bool Rider){
    Root=City.Pivot();
    const FString Pattern=Small?TEXT("Sadaf"):TEXT("Peyk");
    Axles=Small?Roadbed::FAxles{.610,.021,.233,0.}:Roadbed::FAxles{.647,.019,.298,0.};
    const auto Hub=FVector(Axles.A,0.,Axles.R);
    auto Part=[&](const FString& Mesh,FVector Origin,USceneComponent* Parent,bool Cast=true){
        return City.Object(Mesh,Origin,FRotator::ZeroRotator,FVector::OneVector,Cast,Parent);
    };
    Body=Part(Id+TEXT("Body"),FVector::ZeroVector,Root);
    Shadow=Part(Pattern+TEXT("Base"),FVector::ZeroVector,Root,false);
    Yoke=Part(Id+TEXT("Fork"),Hub,Body);
    Wheels[0]=Part(Pattern+TEXT("Axle"),FVector::ZeroVector,Yoke);
    Wheels[1]=Part(Pattern+TEXT("Axle"),FVector(-Axles.A,.0,Axles.R),Body);
    OperatorSeed=(City.Traffic.Num()+1)*1.847;
    if(Rider){
        Operator=Part(Id+TEXT("Rider"),FVector::ZeroVector,Body);
        Helm=Part(Id+TEXT("Helmet"),FVector(-.069,0.,Small?1.464:1.442),Body);
    }
}
void FRide::TwoWheelPose(FVector Origin,FRotator Attitude,double Curve,double Meters,Roadbed::ERoute Route,double Lean){
    const auto Bed=Roadbed::Fit(Route,Origin,Attitude,Axles);
    const auto Q=Bed.Orientation.Quaternion();
    Root->SetWorldTransform(FTransform(Q,Bed.Center*100.));
    const double Delta=Meters-Travel;
    const double K=.5*(Curve+LastCurvature);
    LastCurvature=Curve;Travel=Meters;
    const double L=2.*Axles.A;
    const double Rear=Delta/FMath::Sqrt(1.+FMath::Square(Axles.A*K));
    const double Front=Rear*FMath::Sqrt(1.+FMath::Square(L*K));
    // Start from the centre of the curved contact profile. This keeps
    // the inside shoulder in contact as the tread rolls onto its edge.
    const double Crown=Axles.R>.25?.036:.041;
    const double Bank=FMath::Clamp(Lean-Bed.Orientation.Roll*(1.-Plant),-24.,24.);
    const FRotator Roll(.0,.0,Bank);
    const auto Pivot=FVector(0.,0.,Crown);
    const FVector Shift=Pivot-Roll.RotateVector(Pivot)-FVector(0.,0.,.0027);
    Body->SetRelativeLocationAndRotation(100.*Shift,Roll);
    Tiller=FMath::Atan(L*Curve*FMath::Cos(Rad(Bank)));
    Yoke->SetRelativeRotation(FRotator(.0,Deg(Tiller),.0));
    for(int I=0;I<2;++I){
        const double Effective=Crown+(Axles.R-Crown)*FMath::Cos(Rad(Bank));
        Spin[I]=FMath::Fmod(Spin[I]+(I?Rear:Front)/Effective,UE_DOUBLE_TWO_PI);
        Wheels[I]->SetRelativeRotation(FRotator(-Deg(Spin[I]),.0,.0));
    }
}
void FRide::TwoWheelLights(const float* Strip,double Time){
    Yoke->SetCustomPrimitiveDataFloatArray(3,MakeArrayView(Strip,3));
    if(!Operator||!Helm)return;
    const double Scan=FMath::Sin(Time*.764+OperatorSeed)*FMath::Sin(Time*.429+OperatorSeed);
    const double Yaw=FMath::Clamp(Scan*(5.+18.*Plant)+Deg(Tiller)*1.85,-31.,31.);
    Helm->SetRelativeRotation(FRotator(-4.2+1.34*FMath::Sin(Time*1.45+OperatorSeed),Yaw,-.52*Tilt));
    const float Params[]={float(Plant),float(Tiller),float(LastPlant),float(LastBar),Axles.R<.25?1.f:0.f};
    Operator->SetCustomPrimitiveDataFloatArray(0,MakeArrayView(Params));
    LastPlant=Plant;
    LastBar=Tiller;
}
