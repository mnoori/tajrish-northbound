#include "StreetBaker.h"
#if WITH_EDITOR
#include "Engine/StaticMesh.h"
#include "StaticMeshAttributes.h"
#include "StaticMeshCompiler.h"
#include "Materials/MaterialInterface.h"
#include "AssetRegistry/AssetRegistryModule.h"
#include "UObject/SavePackage.h"
#include "Misc/PackageName.h"
#include "Misc/FileHelper.h"
#include "Serialization/MemoryReader.h"

namespace
{
struct FCityPoint
{
    FVector3f P;
    FVector3f N;
    FVector2f UV;
    uint8 R,G,B,A;
};
static_assert(sizeof(FCityPoint)==36);
}
bool UStreetBaker::ImportStreetMesh(const FString& FileName, const FString& AssetName)
{
    TArray<uint8> File;
    if(!FFileHelper::LoadFileToArray(File, *FileName))return false;
    FMemoryReader Ar(File);
    uint32 Magic=0, NumSections=0;
    Ar << Magic << NumSections;
    const bool bScreenBands=Magic==0x34344a54;
    const bool bStack=bScreenBands || Magic==0x34334a54;
    const int32 Levels=bStack?int32(NumSections):1;
    if(Levels<1||Levels>4)return false;
    float Threshold[]={1.f,.231f,.080f,.031f};
    if(bScreenBands)for(int32 Idx=0;Idx<Levels;++Idx){
        Ar << Threshold[Idx];
        if(!FMath::IsFinite(Threshold[Idx])||Threshold[Idx]<=0.f||Threshold[Idx]>1.f||
           (Idx>0&&Threshold[Idx]>=Threshold[Idx-1]))return false;
    }
    if(bStack)Ar << Magic << NumSections;
    const bool bRigged=Magic==0x34324a54;
    if((!bRigged && Magic!=0x34314a54) || NumSections<1 || NumSections>128)return false;
    const FString Target=TEXT("/Game/Tehran/Objects/")+AssetName;
    UPackage* Package=CreatePackage(*Target);
    Package->FullyLoad();
    UStaticMesh* Mesh=FindObject<UStaticMesh>(Package,*AssetName);
    const bool Fresh=!Mesh;
    if(!Mesh)Mesh=NewObject<UStaticMesh>(Package,*AssetName, RF_Public|RF_Standalone|RF_Transactional);
    if(!Mesh)return false;
    if(Mesh->IsCompiling())FStaticMeshCompilingManager::Get().FinishCompilation({ Mesh });
    Mesh->PreEditChange(nullptr);
    Mesh->SetNumSourceModels(Levels);
    Mesh->SetAutoComputeLODScreenSize(!bStack);
    Mesh->GetStaticMaterials().Reset();
    Mesh->GetSectionInfoMap().Clear();
    Mesh->GetOriginalSectionInfoMap().Clear();
    Mesh->SetLightMapCoordinateIndex(0);
    for(int32 Level=0;Level<Levels;++Level){
    if(Level>0){
        Ar << Magic << NumSections;
        if(Magic!=(bRigged?0x34324a54u:0x34314a54u)||NumSections<1||NumSections>128)return false;
    }
    if(bStack){
        auto& LOD=Mesh->GetSourceModel(Level);
        LOD.ScreenSize.Default=Threshold[Level];
        // SetNumSourceModels installs automatic reduction from level zero. Keep the
        // independently fitted motion, texture coordinates and hair for each distance.
        LOD.ReductionSettings=FMeshReductionSettings();
        LOD.ReductionSettings.BaseLODModel=Level;
    }
    FMeshBuildSettings& Settings=Mesh->GetSourceModel(Level).BuildSettings;
    Settings.bGenerateLightmapUVs=false;
    Settings.bRecomputeNormals=false;
    Settings.bRecomputeTangents=false;
    Settings.bUseFullPrecisionUVs=true;
    Settings.bRemoveDegenerates=true;
    Settings.bUseMikkTSpace=false;
    // Sky, distant massing and tiny transparent animation have no local Lumen surface.
    // Avoid a full distance-field volume for a tile that can be several hundred metres wide.
    const bool Distant=AssetName.StartsWith(TEXT("Mahalle"))||AssetName.StartsWith(TEXT("Foothill"))
        ||AssetName.StartsWith(TEXT("Shemiran"))||AssetName.StartsWith(TEXT("Alborz"))
        ||AssetName.StartsWith(TEXT("CourtyardTree"))||AssetName==TEXT("OuterPlan")
        ||AssetName==TEXT("Sky")||AssetName==TEXT("ArgCrescent")||AssetName==TEXT("Saleh")
        ||AssetName.StartsWith(TEXT("RemoteRoof"));
    Settings.DistanceFieldResolutionScale=Distant||bRigged?0.0f:
        (AssetName.StartsWith(TEXT("Block"))||AssetName.StartsWith(TEXT("Ward"))
         ||AssetName.StartsWith(TEXT("Arcade"))||AssetName.StartsWith(TEXT("Shahrdari"))?.156f:1.f);
    FMeshDescription Desc;
    FStaticMeshAttributes Fields(Desc);
    Fields.Register();
    auto Pos=Fields.GetVertexPositions();
    auto UV=Fields.GetVertexInstanceUVs();
    UV.SetNumChannels(bRigged ? 8 : 1);
    auto Norm=Fields.GetVertexInstanceNormals();
    auto Tan=Fields.GetVertexInstanceTangents();
    auto Sign=Fields.GetVertexInstanceBinormalSigns();
    auto Col=Fields.GetVertexInstanceColors();
    auto Slots=Fields.GetPolygonGroupMaterialSlotNames();
    for(uint32 S=0;S<NumSections;++S)
    {
        uint32 NN=0,NV=0,NI=0;
        Ar << NN << NV << NI;
        if(NN>200 || NV==0 || NI==0 || NI%3 || NV>4000000 || NI>24000000 || static_cast<int64>(NN+(bRigged?92:36)*NV+4*NI)>Ar.TotalSize()-Ar.Tell())return false;
        char MatName[202]={0}; Ar.Serialize(MatName,NN);
        const FString Label=UTF8_TO_TCHAR(MatName);
        const FString MatPath=TEXT("/Game/Tehran/Materials/M_")+Label+TEXT(".M_")+Label;
        UMaterialInterface* Mat=LoadObject<UMaterialInterface>(nullptr,*MatPath);
        if(!Mat){UE_LOG(LogTemp, Error, TEXT("Unknown Street material %s"), *MatPath);return false;}
        const FName Slot(*Label);
        int32 SlotIndex=bStack?Mesh->GetStaticMaterials().IndexOfByPredicate([Slot](const FStaticMaterial& Item){ return Item.MaterialSlotName==Slot; }):INDEX_NONE;
        if(SlotIndex<0)SlotIndex=Mesh->GetStaticMaterials().Add(FStaticMaterial(Mat,Slot,Slot));
        const auto Group=Desc.CreatePolygonGroup();
        Slots[Group]=Slot;
        TArray<FCityPoint> V;
        V.SetNumUninitialized(NV);
        Ar.Serialize(V.GetData(),36*NV);
        TArray<FVector2f> Rig;
        if(bRigged){
            Rig.SetNumUninitialized(7*NV);
            Ar.Serialize(Rig.GetData(),56*NV);
        }
        TArray<uint32> I;
        I.SetNumUninitialized(NI);
        Ar.Serialize(I.GetData(),4*NI);
        if(Ar.IsError())return false;
        Desc.ReserveNewVertices(NV);
        Desc.ReserveNewVertexInstances(NV);
        Desc.ReserveNewTriangles(NI/3);
        Desc.ReserveNewPolygons(NI/3);
        Desc.ReserveNewEdges(NI);
        TArray<FVector3f> Tangents,Bitangents;
        Tangents.SetNumZeroed(NV); Bitangents.SetNumZeroed(NV);
        for(uint32 J=0;J<NI;J+=3){
            const uint32 A=I[J], B=I[J+1], C=I[J+2];
            if(FMath::Max3(A,B,C)>=NV)return false;
            const FVector3f DP=V[B].P-V[A].P,DQ=V[C].P-V[A].P;
            const FVector2f U=V[B].UV-V[A].UV,W=V[C].UV-V[A].UV;
            const float Det=U.X*W.Y-U.Y*W.X;
            if(FMath::Abs(Det)>1.e-10f){
                const FVector3f T=((DP*W.Y-DQ*U.Y)/Det).GetSafeNormal();
                const FVector3f K=((DQ*U.X-DP*W.X)/Det).GetSafeNormal();
                for(uint32 Id : {A,B,C}){Tangents[Id]+=T;Bitangents[Id]+=K;}
            }
        }
        TArray<FVertexInstanceID> IDs;
        IDs.Reserve(NV);
        for(uint32 J=0;J<NV;++J){
            const FCityPoint& Pt=V[J];
            const FVertexID ID=Desc.CreateVertex();
            Pos[ID]=Pt.P*100.f;
            const FVertexInstanceID Corner=Desc.CreateVertexInstance(ID);
            IDs.Add(Corner);
            const FVector3f N=Pt.N.GetSafeNormal(1.e-10f,FVector3f::UpVector);
            FVector3f T=Tangents[J]-N*(N|Tangents[J]);
            if(!T.Normalize())T=(N^(FMath::Abs(N.Z)>.96f ? FVector3f::RightVector : FVector3f::UpVector)).GetSafeNormal();
            Norm[Corner]=N;Tan[Corner]=T;
            Sign[Corner]=((N^T)|Bitangents[J])<0?-1.f:1.f;
            UV.Set(Corner,0,Pt.UV);
            if(bRigged)for(int32 Id=1;Id<8;++Id)UV.Set(Corner,Id,Rig[7*J+Id-1]);
            Col[Corner]=FVector4f(FLinearColor(FColor(Pt.R,Pt.G,Pt.B,Pt.A)));
        }
        for(uint32 J=0;J<NI;J+=3){
            // Artist tools use conventional positive cross products. Unreal uses clockwise front faces.
            FVertexInstanceID Tri[3]={IDs[I[J]],IDs[I[J+2]],IDs[I[J+1]]};
            Desc.CreateTriangle(Group,MakeArrayView(Tri));
        }
        FMeshSectionInfo Info(SlotIndex);
        Info.bEnableCollision=false;
        Mesh->GetSectionInfoMap().Set(Level,S,Info);
        Mesh->GetOriginalSectionInfoMap().Set(Level,S,Info);
    }
    Mesh->CreateMeshDescription(Level,MoveTemp(Desc));
    UStaticMesh::FCommitMeshDescriptionParams CP;
    CP.bUseHashAsGuid=true;
    Mesh->CommitMeshDescription(Level,CP);
    }
    if(Ar.Tell()!=Ar.TotalSize())return false;
    Mesh->Build(true);
    FStaticMeshCompilingManager::Get().FinishCompilation({Mesh});
    if(bStack){
        for(int32 Idx=0;Idx<Levels;Idx++)UE_LOG(LogTemp,Display,TEXT("TJ >> %s detail %d triangles %d"),*AssetName,Idx,Mesh->GetNumTriangles(Idx));
    }
    if(Fresh)FAssetRegistryModule::AssetCreated(Mesh);
    Package->MarkPackageDirty();
    const FString Out=FPackageName::LongPackageNameToFilename(Target,FPackageName::GetAssetPackageExtension());
    FSavePackageArgs Args;
    Args.TopLevelFlags=RF_Public|RF_Standalone;
    Args.SaveFlags=SAVE_NoError;
    const bool OK=UPackage::SavePackage(Package,Mesh,*Out,Args);
    Mesh->ClearMeshDescriptions();
    return OK;
}
#endif
