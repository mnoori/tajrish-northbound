#include "Tresses.h"
#include "Tehran.h"
#include "Components/StaticMeshComponent.h"
#include "GroomAsset.h"
#include "GroomComponent.h"
#include "StrandMotion/StrandMotion.h"
#include "DataDrivenShaderPlatformInfo.h"
#include "HAL/IConsoleManager.h"
#include "Engine/StaticMesh.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Misc/PackageName.h"
#include "Materials/MaterialInterface.h"
#if WITH_EDITOR
#include "StreetBaker.h"
#include "AssetRegistry/AssetRegistryModule.h"
#include "UObject/SavePackage.h"
#include "HairDescription.h"
#include "HairAttributes.h"
#include "AssetCompilingManager.h"
#include "Serialization/MemoryReader.h"
#endif

namespace Tresses {
static const FName Key=TEXT("Tehran Hair");
// The public figures have hair geometry in the body mesh itself.
static bool SeparateHair(){
    static const bool Found=FPackageName::DoesPackageExist(TEXT("/Game/Tehran/Hair/G_Laleh"));
    return Found;
}
static bool Strands(){
    if(!FApp::CanEverRender()||TJ::Flag(TEXT("TJNoStrands")))return false;
    static const auto* C=IConsoleManager::Get().FindConsoleVariable(TEXT("r.HairStrands.Strands"));
    static const auto* H=IConsoleManager::Get().FindConsoleVariable(TEXT("r.HairStrands.Enable"));
    return (!C||C->GetInt()!=0)&&(!H||H->GetInt()!=0)&&FDataDrivenShaderPlatformInfo::GetSupportsHairStrandGeometry(GMaxRHIShaderPlatform);
}
// Loading these synchronously the first time a walker came close could interrupt a
// camera move. Hold each asset once, at startup. Only the nearest four get simulated.
void Prepare(FTehran& City){
    if(!SeparateHair()||!Strands())return;
    TSet<FString> Names;
    for(const auto& P:City.People)if(P.Name.StartsWith(TEXT("Local")))Names.Add(P.Name);
    for(auto& Tag:Names){
        const FString P=TEXT("/Game/Tehran/Hair/G_")+Tag;
        if(auto* Hair=LoadObject<UGroomAsset>(nullptr,*(P+TEXT(".G_")+Tag)))City.D->Keep.Add(Hair);
    }
}
void Fit(UStaticMeshComponent* Body,const FString& ModelName){
    if(!Body||!FApp::CanEverRender()||!SeparateHair())return;
    const FString Tag=ModelName.StartsWith(TEXT("Roham"))?TEXT("Roham"):
        ModelName.StartsWith(TEXT("Seated"))?FString(TEXT("Local"))+ModelName.Right(2):ModelName;
    const FString P=TEXT("/Game/Tehran/Hair/G_")+Tag;
    TArray<FString> Lines,Values;
    const auto File=FPaths::Combine(FPaths::ProjectContentDir(),TEXT("Drive"),ModelName+TEXT(".scalp"));
    if(!FFileHelper::LoadFileToStringArray(Lines,*File)||!Lines.Num()||Lines[0].ParseIntoArrayWS(Values)!=4)return;
    auto* Hair=Strands()?LoadObject<UGroomAsset>(nullptr,*(P+TEXT(".G_")+Tag),nullptr,LOAD_NoWarn):nullptr;
    if(!Hair){
        if(Tag.StartsWith(TEXT("Local")))return; // already carries its own fitted cards
        auto Number=[&](int I){return FCString::Atod(*Values[I]);};
        const FString Path=TEXT("/Game/Tehran/Objects/")+Tag+TEXT("Cut.")+Tag+TEXT("Cut");
        auto* Surface=LoadObject<UStaticMesh>(nullptr,*Path);
        if(!Surface)return;
        auto* Piece=NewObject<UStaticMeshComponent>(Body->GetOwner());
        Piece->SetupAttachment(Body);
        Piece->ComponentTags.Add(Key);
        Piece->SetMobility(EComponentMobility::Movable);
        Piece->SetStaticMesh(Surface);
        Piece->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Piece->SetCanEverAffectNavigation(false);
        Piece->SetRelativeScale3D(FVector(Number(3)));
        Piece->SetRelativeLocation(FVector(Number(0),Number(1),Number(2)));
        Piece->SetCustomPrimitiveDataVector3(0,Piece->GetRelativeLocation());
        Piece->SetCastShadow(true);
        Body->GetOwner()->AddInstanceComponent(Piece);
        Piece->RegisterComponent();
        UE_LOG(LogTemp,Display,TEXT("TJ :: fallback cut %s"),*ModelName);
        return;
    }
    auto* Groom=NewObject<UGroomComponent>(Body->GetOwner());
    Groom->SetupAttachment(Body);
    Groom->ComponentTags.Add(Key);
    Groom->SetMobility(EComponentMobility::Movable);
    const bool bLong=Tag==TEXT("Laleh")&&!TJ::Flag(TEXT("TJStillHair"));
    if(bLong)Groom->SetGroomSolver(Body);
    Groom->SetGroomAsset(Hair);
    Groom->SetCastShadow(true);
    Body->GetOwner()->AddInstanceComponent(Groom);
    Groom->SetCullDistance(6200.f);
    Groom->SetBoundsScale(1.5f);
    auto Number=[&](int I){return FCString::Atod(*Values[I]);};
    Groom->SetRelativeScale3D(FVector(Number(3)));
    Groom->SetRelativeLocation(FVector(Number(0),Number(1),Number(2)));
    Groom->SetCustomPrimitiveDataVector3(0,Groom->GetRelativeLocation());
    Groom->RegisterComponent();
    if(bLong)SecondSun::TrackGroom(Groom);
    UE_LOG(LogTemp,Display,TEXT("TJ :: hair %s %d group(s)"),*ModelName,Hair->GetNumHairGroups());
}
void Update(UStaticMeshComponent* Body,const float* Pose){
    if(!Body)return;
    for(USceneComponent* Child:Body->GetAttachChildren()){
        if(!Child||!Child->ComponentHasTag(Key))continue;
        const double F=Pose[0]*UE_TWO_PI,W=Pose[1],B=Pose[2];
        auto const& Cue=Body->GetCustomPrimitiveData().Data;
        double Lean=Cue.Num()>16?Cue[16]*(1.-W):0.;
        double Reading=Cue.Num()>17?Cue[17]:0.;
        const FVector NewDelta(.65*FMath::Sin(F*2.)*W+.42*B+2.3*FMath::Abs(Lean)+Reading*2.13,
            -2.36*FMath::Sin(F-.128)*W+.32*B+3.8*Lean,(-6.28-2.655*FMath::Cos(F*2.+.123))*W+.18*B);
        // A common pivot for the strand asset and the facial material.
        const FVector Pivot=Child->GetRelativeLocation();
        auto* Groom=CastChecked<UPrimitiveComponent>(Child);
        const auto& Parameters=Groom->GetCustomPrimitiveData().Data;
        const FVector Origin=Parameters.Num()>=3?FVector(Parameters[0],Parameters[1],Parameters[2]):Pivot;
        const FRotator Rotation(FMath::RadiansToDegrees(double(Pose[4])),FMath::RadiansToDegrees(double(Pose[3])),0.);
        Groom->SetRelativeLocationAndRotation(Origin+NewDelta,Rotation);
    }
}
// One groom per resident type. Reassign a pooled component to the closest copy.
// A different, independent surface is available at every distance and on lower settings.
void Select(FTehran& City){
    if(!Strands())return;
    if(City.Frame>2&&City.Frame%4!=0&&!City.bTesting)return;
    struct FChoice { UStaticMeshComponent* Body; FString Name; double Cost; };
    TArray<FChoice,TInlineAllocator<16>> Choices;
    const bool Fitting=TJ::Flag(TEXT("TJFitting"));
    const double Far=TJ::Number(TEXT("TJBarber="),5.36);
    const auto Look=City.Aim.Vector();
    auto Consider=[&](UStaticMeshComponent* Body,const FString& Name,const FVector& Head){
        const FVector Delta=Head-City.Eye;
        const double Length=Delta.Size();
        if(Length>Far+.79)return;
        const double Facing=(Delta|Look)/FMath::Max(.01,Length);
        if(Facing<.14&&Length>.85)return;
        auto* Prior=City.LocalHair.Find(Name);
        const bool Pinned=Prior&&*Prior&&(*Prior)->IsVisible()&&(*Prior)->GetAttachParent()==Body;
        if(!Pinned&&Length>Far)return;
        Choices.Add(FChoice{Body,Name,Length*(1.36-.36*Facing)*(Pinned?.73:1.)});
    };
    for(const auto& P:City.People){
        if(P.bHidden||!P.Body||!P.Name.StartsWith(TEXT("Local")))continue;
        Consider(P.Body,P.Name,P.P+FVector(0,0,P.Size*1.573));
    }
    if(City.Market.Keeper&&City.Market.Ready)
        Consider(City.Market.Keeper,TEXT("Local06"),City.Market.Stall+FVector(0.,0.,1.628));
    // Seated geometry is hip-relative, whereas standing geometry is foot-relative.
    // Independent keys let the same strand asset use both bind pivots in one scene.
    for(const auto& P:City.Book.Visitors){
        if(!P.Body||FVector::DistSquared2D(P.Hip,City.Eye)>FMath::Square(Far+1.))continue;
        if(UStaticMesh* Mesh=P.Body->GetStaticMesh()){
            // The articulated terrace jacket shares the original seated scalp.
            FString Name=Mesh->GetName();
            if(Name.StartsWith(TEXT("Patio")))Name=TEXT("Seated")+Name.Right(2);
            Consider(P.Body,Name,P.Hip+FVector(0,0,P.Gain*.693));
        }
    }
    Choices.Sort([](const auto& A,const auto& B){return A.Cost<B.Cost;});
    TMap<FString,UStaticMeshComponent*> Near;
    for(const auto& P:Choices){
        if(Near.Contains(P.Name))continue;
        Near.Add(P.Name,P.Body);
        if(!City.LocalHair.Contains(P.Name)){
            Fit(P.Body,P.Name);
            USceneComponent* Added=nullptr;
            for(USceneComponent* C:P.Body->GetAttachChildren())if(C&&C->ComponentHasTag(Key))Added=C;
            City.LocalHair.Add(P.Name,Added);
        }
        if(Near.Num()>=(Fitting?1:4))break;
    }
    for(auto& Pair:City.LocalHair){
        auto* Groom=Pair.Value;
        if(!Groom)continue;
        auto* Dest=Near.FindRef(Pair.Key);
        auto* Present=Cast<UStaticMeshComponent>(Groom->GetAttachParent());
        auto SelectCut=[&](UStaticMeshComponent* Host,bool Changed){
            const bool Ready=SecondSun::ReadyToComb(Cast<UGroomComponent>(Groom),Changed);
            const auto& Old=Host->GetCustomPrimitiveData().Data;
            if(City.bTesting&&Ready&&(Old.Num()<=20||Old[20]<.5f))
                UE_LOG(LogTemp,Display,TEXT("TJ :: strands live %s at %d"),*Pair.Key,City.Frame);
            Host->SetCustomPrimitiveDataFloat(20,Ready?1.f:0.f);
        };
        if(Dest==Present&&Groom->IsVisible()){
            if(Present)SelectCut(Present,false);
            continue;
        }
        if(!Dest&&!Present&&!Groom->IsVisible())continue;
        if(Present)Present->SetCustomPrimitiveDataFloat(20,0.f);
        if(!Dest){
            if(Present)Groom->DetachFromComponent(FDetachmentTransformRules::KeepRelativeTransform);
            Groom->SetVisibility(false);
            continue;
        }
        if(Dest!=Present)Groom->AttachToComponent(Dest,FAttachmentTransformRules::KeepRelativeTransform);
        Groom->SetVisibility(true);
        SelectCut(Dest,true);
        const auto& Motion=Dest->GetCustomPrimitiveData().Data;
        if(Motion.Num()>=12)Update(Dest,Motion.GetData());
    }
}
}
#if WITH_EDITOR
bool UStreetBaker::MakeCoiffure(const FString& FileName,const FString& Character,const FString& Shade){
    TArray<uint8> Bytes;
    if(!FFileHelper::LoadFileToArray(Bytes,*FileName)||Bytes.Num()<16)return false;
    FMemoryReader In(Bytes);
    int32 Magic=0,Strands=0,Points=0;
    float Width=.0;
    In<<Magic<<Strands<<Points<<Width;
    if(Magic!=0x31435254||Strands<1||Strands>350000||Points<2||Points>9000000||In.TotalSize()!=16+12*Strands+16*Points)return false;
    TArray<int32> Counts;Counts.SetNumUninitialized(Strands);
    TArray<FVector2f> Roots;Roots.SetNumUninitialized(Strands);
    TArray<FVector4f> Samples;Samples.SetNumUninitialized(Points);
    In.Serialize(Counts.GetData(),Strands*4);
    In.Serialize(Roots.GetData(),Strands*8);
    In.Serialize(Samples.GetData(),Points*16);
    FHairDescription D;
    D.InitializeStrands(Strands);D.InitializeVertices(Points);
    int32 Sum=0;
    for(int32 I=0;I<Strands;++I){
        if(Counts[I]<2||Counts[I]>255)return false;
        Sum+=Counts[I];
        SetHairStrandAttribute(D,FStrandID(I),HairAttribute::Strand::VertexCount,Counts[I]);
        SetHairStrandAttribute(D,FStrandID(I),HairAttribute::Strand::RootUV,Roots[I]);
    }
    if(Sum!=Points)return false;
    for(int32 I=0;I<Points;++I){
        const auto V=Samples[I];
        SetHairVertexAttribute(D,FVertexID(I),HairAttribute::Vertex::Position,FVector3f(V.X,V.Y,V.Z));
        SetHairVertexAttribute(D,FVertexID(I),HairAttribute::Vertex::Width,FMath::Max(.0001f,V.W));
    }
    if(!D.IsValid())return false;
    const FString Name=TEXT("G_")+Character;
    const FString Target=TEXT("/Game/Tehran/Hair/")+Name;
    const FString M=TEXT("/Game/Tehran/Materials/M_")+Shade;
    auto* Material=LoadObject<UMaterialInterface>(nullptr,*(M+TEXT(".M_")+Shade));
    if(!Material)return false;
    UPackage* P=CreatePackage(*Target);P->FullyLoad();
    auto* Hair=FindObject<UGroomAsset>(P,*Name);
    const bool New=Hair==nullptr;
    if(New)Hair=NewObject<UGroomAsset>(P,*Name,RF_Public|RF_Standalone|RF_Transactional);
    else FAssetCompilingManager::Get().FinishAllCompilation();
    Hair->SetNumGroup(1);
    auto& Slots=Hair->GetHairGroupsMaterials();
    Slots.SetNum(1);Slots[0].SlotName=TEXT("Silk");Slots[0].Material=Material;
    auto& Render=Hair->GetHairGroupsRendering()[0];
    Render.MaterialSlotName=Slots[0].SlotName;
    Render.GeometrySettings.HairWidth=Width;
    Render.GeometrySettings.HairRootScale=1.f;
    Render.GeometrySettings.HairTipScale=.73f;
    Render.ShadowSettings.HairShadowDensity=.81f;
    Render.AdvancedSettings.bUseStableRasterization=false;
    auto& Lods=Hair->GetHairGroupsLOD()[0].LODs;
    Lods.SetNum(1);
    Lods[0].BindingType=EGroomBindingType::Rigid;
    Lods[0].GeometryType=EGroomGeometryType::Strands;
    Hair->CommitHairDescription(MoveTemp(D),EHairDescriptionType::Source);
    if(!Hair->CacheDerivedDatas())return false;
    Hair->SetHairWidth(Width);
    FAssetCompilingManager::Get().FinishAllCompilation();
    if(New)FAssetRegistryModule::AssetCreated(Hair);
    P->MarkPackageDirty();
    FSavePackageArgs Args;
    Args.TopLevelFlags=RF_Public|RF_Standalone;
    const FString Destination=FPackageName::LongPackageNameToFilename(Target,FPackageName::GetAssetPackageExtension());
    UE_LOG(LogTemp,Display,TEXT("TJ >> Hair %s with %d strands, %d points"),*Character,Strands,Points);
    return UPackage::SavePackage(P,Hair,*Destination,Args);
}
#endif
