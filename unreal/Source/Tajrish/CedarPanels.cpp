#include "CedarPanels.h"
#include "CedarTyre.h"
#include "CedarGrip.h"
#include "Chenar.h"
#include "Tehran.h"
#include "Engine/StaticMesh.h"
#include "PSOPrecache.h"
#if WITH_EDITOR
#include "Materials/MaterialInterface.h"
#include "Misc/App.h"
#endif
#include "Misc/PackageName.h"

namespace Cedar
{
    namespace
    {
        struct FPanelVariant
        {
            TWeakObjectPtr<UStaticMesh> Alternate;
            bool Deformed=false;
            float Profile=0.f;
        };

        // Weak references never retain a previous play session. This table
        // is populated and queried only on the game thread.
        TMap<FName,FPanelVariant> PanelVariants;
        using FPanelHandle=TWeakObjectPtr<UStaticMeshComponent>;
        TMap<FPanelHandle,TWeakObjectPtr<UStaticMesh>> CloseUp;
        TMap<FName,FPanelHandle> Warming;
        TMap<FPanelHandle,bool> Pending;
        FPanelHandle StreetWheel;
        FSteeringFeed GripFeed;

        void ClearWarmup()
        {
            for(auto& Pair:Warming)
                if(auto* Probe=Pair.Value.Get())Probe->DestroyComponent();
            Warming.Reset();
            Pending.Reset();
            CloseUp.Reset();
            PanelVariants.Reset();
            StreetWheel.Reset();
            GripFeed=FSteeringFeed();
        }

        void WarmMeshes(FTehran& City)
        {
#if UE_WITH_PSO_PRECACHING
            if(!IsComponentPSOPrecachingEnabled())return;
            int32 Requested=0;
            for(const auto& Pair:PanelVariants)
            {
                auto* Mesh=Pair.Value.Alternate.Get();
                if(!Mesh)continue;
                const auto Name=Mesh->GetName();
                if(!Name.StartsWith(TEXT("Crush"))&&Name!=TEXT("CedarRoadBody")&&Name!=TEXT("CedarCabin"))
                    continue;
                // SetStaticMesh submits the same material, WPO, vertex
                // factory and shadow requests as the live movable hull.
                // These temporary components never enter the scene.
                auto* Probe=City.Part<UStaticMeshComponent>();
                Probe->SetVisibility(false);
                Probe->SetCollisionEnabled(ECollisionEnabled::NoCollision);
                Probe->SetCanEverAffectNavigation(false);
                Probe->SetCastShadow(true);
                Probe->SetStaticMesh(Mesh);
                ++Requested;
                if(Probe->CheckPSOPrecachingAndBoostPriority())
                    Warming.Add(Mesh->GetFName(),FPanelHandle(Probe));
                else Probe->DestroyComponent();
            }
            UE_LOG(LogTemp,Display,TEXT("TJ :: Vehicle PSOs queued %d, pending %d"),Requested,Warming.Num());
#endif
        }

        void PollWarmup()
        {
            if(Warming.IsEmpty()&&Pending.IsEmpty())return;
            const bool Busy=!Warming.IsEmpty();
            for(auto It=Warming.CreateIterator();It;++It)
            {
                auto* Probe=It.Value().Get();
                if(Probe&&Probe->IsPSOPrecaching())continue;
                if(Probe)Probe->DestroyComponent();
                It.RemoveCurrent();
            }
            if(Busy&&Warming.IsEmpty())UE_LOG(LogTemp,Display,TEXT("TJ :: Vehicle PSOs ready"));
            if(Pending.IsEmpty())return;
            // Re-evaluate the most recent request only. In particular a
            // repair before completion must cancel a queued dent.
            auto Retry=MoveTemp(Pending);
            Pending.Reset();
            for(const auto& Pair:Retry)
                if(auto* Body=Pair.Key.Get())SetPanelDamage(Body,Pair.Value);
        }

        void PrimeCloseUp(FTehran& City)
        {
            UStaticMeshComponent* Hull=City.Player.Ride.Body;
            if(!Hull||TJ::Flag(TEXT("TJStockCoach")))return;
            const FString Road=TEXT("CedarRoadBody"),Bent=TEXT("CrushCedarRoadBody");
            if(!FPackageName::DoesPackageExist(TEXT("/Game/Tehran/Objects/")+Road)||
               !FPackageName::DoesPackageExist(TEXT("/Game/Tehran/Objects/")+Bent))return;
            UStaticMesh* Original=City.Model(Road);
            UStaticMesh* Damaged=City.Model(Bent);
            if(!Original||!Damaged)return;
            PanelVariants.Add(Original->GetFName(),FPanelVariant{Damaged,false,0.f});
            PanelVariants.Add(Damaged->GetFName(),FPanelVariant{Original,true,0.f});
            if(Hull->GetStaticMesh()==City.Model(TEXT("CedarBody")))
                CloseUp.Add(FPanelHandle(Hull),TWeakObjectPtr<UStaticMesh>(Original));
            UE_LOG(LogTemp,Display,TEXT("TJ :: Cedar close-up body %s"),*GetNameSafe(Original));
            if(City.Player.Cabin.Cabin&&FPackageName::DoesPackageExist(TEXT("/Game/Tehran/Objects/CedarCabin"))&&
                FPackageName::DoesPackageExist(TEXT("/Game/Tehran/Objects/CrushCedarCabin")))
            {
                auto* Cabin=City.Model(TEXT("CedarCabin"));
                auto* BentCabin=City.Model(TEXT("CrushCedarCabin"));
                if(Cabin&&BentCabin)
                {
                    PanelVariants.Add(Cabin->GetFName(),FPanelVariant{BentCabin,false,0.f});
                    PanelVariants.Add(BentCabin->GetFName(),FPanelVariant{Cabin,true,0.f});
                    CloseUp.Add(FPanelHandle(City.Player.Cabin.Cabin),TWeakObjectPtr<UStaticMesh>(Cabin));
                    UE_LOG(LogTemp,Display,TEXT("TJ :: Cedar cockpit impact shell ready"));
                }
            }
        }

        void AnimateCockpit(FTehran& City)
        {
            const auto& Player=City.Player;
            auto* Cabin=Player.Cabin.Cabin;
            if(!Cabin||!Player.Cabin.bOn||!Player.Ride.Body)return;
            // Display may hide the exterior. Its primitive data remains
            // authoritative for the smaller hood and laminated glass.
            const auto& D=Player.Ride.Body->GetCustomPrimitiveData().Data;
            const bool Damaged=D.Num()>=16&&(D[8]>.005f||D[9]>.367f||D[10]>.367f||D[11]>.367f);
            const float Preset=float(TJ::RadioTrack(City)+1);
            const auto& CPD=Cabin->GetCustomPrimitiveData().Data;
            if(CPD.Num()<=18||CPD[18]!=Preset)Cabin->SetCustomPrimitiveDataFloat(18,Preset);
            if(SetPanelDamage(Cabin,Damaged)&&Damaged)
            {
                const auto& Old=Cabin->GetCustomPrimitiveData().Data;
                if(Old.Num()<16||FMemory::Memcmp(Old.GetData()+8,D.GetData()+8,8*sizeof(float)))
                    Cabin->SetCustomPrimitiveDataFloatArray(8,MakeArrayView(D.GetData()+8,8));
            }
        }

        // Soft bump stops prevent a hard discontinuity when a wing has
        // little room left above a steered tyre. Angles remain in radians.
        double StopGain(double Demand,double Limit)
        {
            if(Limit<=0.)return 0.;
            if(Demand<=.71*Limit)return 1.;
            return Limit*(.71+.29*FMath::Tanh((Demand/Limit-.71)/.29))/Demand;
        }

        void SprungPose(FRide& Ride,double Pitch,double Roll,double Heave,double Room)
        {
            const auto& Ax=Ride.Axles;
            const double Travel=FMath::Abs(Pitch)*(Ax.A+FMath::Abs(Ax.X))+FMath::Abs(Roll)*Ax.W;
            const double Scale=StopGain(Travel,Room+FMath::Min(0.,Heave));
            const FRotator Turn(TJ::Deg(Pitch*Scale),0.,TJ::Deg(Roll*Scale));
            const FVector Pivot(0.,0.,Ax.R+.105);
            const double StaticHeight=Ax.R>.34?.029:.004;
            const FVector Shift=Pivot-Turn.RotateVector(Pivot)+FVector(0.,0.,StaticHeight+Heave);
            Ride.Body->SetRelativeLocationAndRotation(Shift*100.,Turn);
        }

        void AnimatePlayer(FTehran& City)
        {
            auto& Player=City.Player;
            auto& Ride=Player.Ride;
            if(!Ride.Body||!Ride.bOn||!Player.Motion.WorldPose||Ride.Yoke)return;
            const auto& State=City.Street.Drive.State;
            const bool Reverse=!Player.bOnFoot&&State.Gear<0;
            Ride.Body->SetCustomPrimitiveDataFloat(17,Reverse?1.f:0.f);
            if(Reverse)
            {
                const bool Braking=Player.Input.Gas>.05||State.Accel>1.25;
                Ride.Body->SetCustomPrimitiveDataFloat(3,Braking?1.f:0.f);
            }
            const auto& Ax=Ride.Axles;
            const double H0=Ax.R-Ax.Load();
            const double* Spring=State.Suspension;
            const double Level=Player.bOnFoot?0.:1.;
            double Room=.026;
            for(int32 I=0;I<4;++I)
            {
                auto* Wheel=Ride.Wheels[I];
                if(!Wheel)continue;
                const double Sign=I%2?-1.:1.;
                const FHubTravel Travel=HubTravel(State,I,!Player.bOnFoot);
                FVector Hub=Wheel->GetRelativeLocation()*.01;
                Hub.Z+=Travel.Up;
                Hub.Y+=Travel.Across;
                const double Lock=FMath::Abs(State.WheelSteer[I]);
                Room=FMath::Min(Room,.026-.005*Lock-FMath::Max(.0,Hub.Z-H0));
                // Camber belongs to the upright. Applying it after wheel
                // spin would visibly precess the axle at highway speed.
                const FQuat Upright=FRotator(0.,TJ::Deg(State.WheelSteer[I])+(I%2?180.:0.),Travel.CamberDegrees).Quaternion();
                const FQuat Spin=FRotator(-Sign*TJ::Deg(State.WheelAngle[I]),0.,0.).Quaternion();
                Wheel->SetRelativeLocationAndRotation(Hub*100.,Upright*Spin);
            }
            const double Dive=(Spring[2]+Spring[3]-Spring[0]-Spring[1])/(4.*Ax.A);
            const double Lean=(Spring[0]+Spring[2]-Spring[1]-Spring[3])/(4.*Ax.W);
            const double Heave=FMath::Clamp(-.079*(Spring[0]+Spring[1]+Spring[2]+Spring[3]),-.004,.004);
            SprungPose(Ride,Level*(.78*State.Pitch+.22*Dive),Level*(.78*State.Roll+.22*Lean),
                       Level*Heave,Room);
        }

        void AnimateTraffic(FTehran& City)
        {
            const auto& Others=City.Street.Others;
            const FVector Eye=City.Player.bOnFoot?City.Player.Foot:City.Player.Motion.Center(City.Road);
            const int32 Count=FMath::Min(City.Traffic.Num(),Others.Num());
            for(int32 I=0;I<Count;++I)
            {
                const auto& Impact=Others[I];
                if(!Impact.Active||Impact.Time>1.22)continue;
                auto& Agent=City.Traffic[I];
                if(!Agent.Loose||Agent.bCycle||Agent.bBus||FVector::DistSquared(Agent.Shifted,Eye)>70.*70.)continue;
                const double T=Impact.Time;
                const double* Damage=Impact.Crush;
                const double Pulse=FMath::Exp(-5.63*T)*FMath::Sin(11.93*T);
                const double Pitch=(Damage[2]-Damage[0])*.042*Pulse;
                const double Roll=(Damage[1]-Damage[3])*.062*Pulse;
                if(!Agent.bStatic&&Agent.Car.Body&&Agent.Car.bOn)
                {
                    const double Heave=-.005*FMath::Abs(Pulse)*FMath::Min(1.,Damage[0]+Damage[1]+Damage[2]+Damage[3]);
                    SprungPose(Agent.Car,Pitch,Roll,Heave,.022);
                }
                else if(Agent.bStatic&&Agent.Parked)
                {
                    // A parked car is a single mesh. Limit elastic motion
                    // at the tyre contacts to its static deflection.
                    const double Gain=StopGain(1.61*FMath::Abs(Pitch)+.75*FMath::Abs(Roll),.0026);
                    const FQuat Q=FRotator(TJ::Deg(Pitch*Gain),0.,TJ::Deg(Roll*Gain)).Quaternion();
                    Agent.Parked->SetWorldRotation(Agent.Parked->GetComponentQuat()*Q);
                }
            }
        }
    }

    bool FeedStreetHands(UStaticMeshComponent* Wheel,double Angle,double Dt,double* Holds,double* Releases)
    {
        if(!Wheel||StreetWheel.Get()!=Wheel)return false;
        GripFeed.Advance(Angle,Dt);
        for(int I=0;I<2;++I)
        {
            Holds[I]=GripFeed.Hands[I].Hold;
            Releases[I]=GripFeed.Hands[I].Release;
        }
        return true;
    }

    void PrimePanelDamage(FTehran& City)
    {
        ClearWarmup();
        StreetWheel=City.Player.Cabin.Steering;
        static const TCHAR* const Models[]={
            TEXT("Aftab"),TEXT("Pearl"),TEXT("Dena"),TEXT("Cedar"),TEXT("Citrus"),
            TEXT("SkyBlue"),TEXT("Oxblood"),TEXT("Slate"),TEXT("Barbar")
        };
        int32 Loaded=0;
        for(const TCHAR* Model:Models)
        {
            for(bool Moving:{false,true})
            {
                const FString Name=FString(Model)+(Moving?TEXT("Body"):TEXT(""));
                const FString Bent=TEXT("Crush")+Name;
                if(!FPackageName::DoesPackageExist(TEXT("/Game/Tehran/Objects/")+Bent))
                    continue;
                UStaticMesh* Original=City.Model(Name);
                UStaticMesh* Damaged=City.Model(Bent);
                if(!Original||!Damaged)continue;
                const FString Id(Model);
                const bool Compact=Id==TEXT("Pearl")||Id==TEXT("SkyBlue")||Id==TEXT("Oxblood");
                const float Profile=Compact?-1.f:(Id==TEXT("Barbar")?1.f:0.f);
                PanelVariants.Add(Original->GetFName(),FPanelVariant{Damaged,false,Profile});
                PanelVariants.Add(Damaged->GetFName(),FPanelVariant{Original,true,0.f});
                ++Loaded;
            }
        }
        UE_LOG(LogTemp,Display,TEXT("TJ :: Primed %d/18 deformable vehicle hulls"),Loaded);
        PrimeCloseUp(City);
#if WITH_EDITOR
        // A cold editor cache may otherwise display the fallback grid for
        // several frames on the first collision. Only wait here at load,
        // for these shaders, never on impact or in cooked gameplay.
        if(FApp::CanEverRender())
        {
            TSet<UMaterialInterface*> Materials;
            for(const auto& Entry:PanelVariants)
            {
                auto* Mesh=Entry.Value.Alternate.Get();
                if(!Mesh)continue;
                for(const auto& Slot:Mesh->GetStaticMaterials())
                {
                    UMaterialInterface* Material=Slot.MaterialInterface;
                    if(!Material)continue;
                    const auto Name=Material->GetName();
                    if(Name.StartsWith(TEXT("M_Crush"))||Name.StartsWith(TEXT("M_Cedar")))
                        Materials.Add(Material);
                }
            }
            for(auto* Material:Materials)Material->EnsureIsComplete();
            UE_LOG(LogTemp,Display,TEXT("TJ :: Checked %d impact and coach materials"),Materials.Num());
        }
#endif
        WarmMeshes(City);
        SetPanelDamage(City.Player.Ride.Body,false);
        SetPanelDamage(City.Player.Cabin.Cabin,false);
    }

    bool SetPanelDamage(UStaticMeshComponent* Body,bool Damage)
    {
        UStaticMesh* Current=Body?Body->GetStaticMesh():nullptr;
        if(!Current)return false;
        const FPanelHandle Key(Body);
        Pending.Remove(Key);
        const auto* Preferred=CloseUp.Find(Key);
        auto* Base=Preferred&&Preferred->IsValid()?Preferred->Get():Current;
        const auto* Variant=PanelVariants.Find(Base->GetFName());
        if(!Variant)return false;
        auto* Mesh=Variant->Deformed==Damage?Base:Variant->Alternate.Get();
        if(!Mesh)return false;
        if(Mesh==Current)return true;
        if(Warming.Contains(Mesh->GetFName()))
        {
            Pending.Add(Key,Damage);
            return true;
        }
        if(!Body->SetStaticMesh(Mesh))return false;
        // CPD 16 selects axle centres, clearances and lamp positions.
        Body->SetCustomPrimitiveDataFloat(16,Damage?Variant->Profile:0.f);
        return true;
    }

    void PoseStreetCars(FTehran& City)
    {
        PollWarmup();
        AnimatePlayer(City);
        AnimateCockpit(City);
        AnimateTraffic(City);
    }

    void RestoreStreetCar(FTehran& City)
    {
        ClearWarmup();
        if(auto* Cabin=City.Player.Cabin.Cabin)
        {
            Cabin->SetCustomPrimitiveDataFloat(18,0.f);
            if(Cabin->GetStaticMesh()&&Cabin->GetStaticMesh()->GetName().Contains(TEXT("CedarCabin")))
                if(auto* Standard=City.Model(TEXT("Cabin")))Cabin->SetStaticMesh(Standard);
        }
        auto* Hull=City.Player.Ride.Body;
        if(!Hull||!Hull->GetStaticMesh())return;
        Hull->SetCustomPrimitiveDataFloat(17,0.f);
        const FString Name=Hull->GetStaticMesh()->GetName();
        if(Name==TEXT("CedarRoadBody")||Name==TEXT("CrushCedarRoadBody"))
            if(auto* Standard=City.Model(TEXT("CedarBody")))Hull->SetStaticMesh(Standard);
    }
}
