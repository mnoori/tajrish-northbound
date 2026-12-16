#pragma once
#include "CoreMinimal.h"

class UTexture2D;
class UStaticMeshComponent;
class UMaterialInstanceDynamic;
struct FTehran;
namespace TJ {
struct FGraphics;
struct FPostage
{
    FVector Pillar=FVector::ZeroVector;
    double Heading=0.,Timer=0.;
    FString Folder,Latest,Pinned,CardNote;
    UTexture2D* Print=nullptr;
    UTexture2D* Stamp=nullptr;
    UStaticMeshComponent* Stock=nullptr;
    UStaticMeshComponent* Paper=nullptr;
    UMaterialInstanceDynamic* Ink=nullptr;
    bool bReady=false;
    void Open(FTehran& W);
    void Photograph(const FString& Path);
    void Draw(FGraphics& G)const;
    bool Approach(FTehran& W,double Dt);
    void Trial(FTehran& W);

private:
    bool Display(FTehran& W,const FString& Leaf,bool bSave=false);
    bool Remember(const FString& Leaf);
    bool CanUse(const FString& Leaf)const;
};
}
