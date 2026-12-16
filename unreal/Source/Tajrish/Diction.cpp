#include "Tehran.h"
#include "Performance.h"
#include "Misc/PackageName.h"
#include "Materials/Material.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Components/StaticMeshComponent.h"

using namespace TJ;
namespace
{
const FName PhraseName(TEXT("DialogueFrame"));
}
void FPerformance::ReadFaces(){
    if(Flag(TEXT("TJFaceLegacy"))||Flag(TEXT("NullRHI")))return;
    // The public cast uses the audio-driven fallback.
    if(!FPackageName::DoesPackageExist(TEXT("/Game/Tehran/Textures/T_Cadence")))return;
    int32 Count=0;
    for(const auto& Line:City->Rows(TEXT("Diction.tsv"))){
        TArray<FString> Fields;
        if(Line.ParseIntoArrayWS(Fields)!=5)continue;
        FSpeech* Take=Script.Find(Fields[0]);
        // A local replacement is a different performance. Use the motion file
        // shipped with that recording or the small audio-based fallback.
        if(!Take||Take->SampleRate>0||FMath::Abs(Take->Duration-FCString::Atod(*Fields[4]))>.001)continue;
        const int32 Base=FCString::Atoi(*Fields[2]),Length=FCString::Atoi(*Fields[3]);
        if(Base<1||Length<3||Length>=32766||Base>=32767-Length)continue;
        Take->FaceMaterial=FName(*(TEXT("M_Portraiture")+Fields[1]));
        Take->FrameStart=Base;Take->FrameCount=Length;
        ++Count;
    }
    UE_LOG(LogTemp,Display,TEXT("TJ :: facial performance bindings %d"),Count);
}
void FPerformance::AttachFace(UStaticMeshComponent* Body){
    if(!Body||!Current||!Current->FrameStart)return;
    // A character can be seen standing or in the rear-view mirror. Match the
    // physical actor against the rig ID so one person's vertices cannot index
    // the motion of someone else, even during a mid-conversation scene change.
    TArray<int32,TInlineAllocator<6>> Slots;
    bool Found=false;
    for(int32 I=0;I<Body->GetNumMaterials();I++){
        UMaterialInterface* Material=Body->GetMaterial(I);
        if(!Material||!Material->GetMaterial())continue;
        const FName Name=Material->GetMaterial()->GetFName();
        if(Name==Current->FaceMaterial){Found=true;Slots.Add(I);}
        else if(Name==TEXT("M_Dentine")||Name==TEXT("M_Silhouette"))Slots.Add(I);
    }
    if(!Found){
        if(City->bTesting)UE_LOG(LogTemp,Display,TEXT("TJ :: expression mismatch %s %s"),*Active.Key,*Body->GetName());
        return;
    }
    for(int32 Slot:Slots){
        auto* Instance=Cast<UMaterialInstanceDynamic>(Body->GetMaterial(Slot));
        if(!Instance)Instance=Body->CreateDynamicMaterialInstance(Slot);
        if(Instance)FaceInstances.AddUnique(TWeakObjectPtr<UMaterialInstanceDynamic>(Instance));
    }
    if(City->bTesting)UE_LOG(LogTemp,Display,TEXT("TJ :: performance %s start=%d count=%d slots=%d"),
        *Active.Key,Current->FrameStart,Current->FrameCount,Slots.Num());
}
void FPerformance::ShowFace(float Frame){
    // The previous sample is a separate shader input for motion vectors. A pause,
    // frame drop or speech replacement must never address the next recording.
    const FLinearColor Stamp(Frame,LastStamp,0.f,0.f);
    for(const auto& Ptr:FaceInstances)if(auto* MID=Ptr.Get())MID->SetVectorParameterValue(PhraseName,Stamp);
    LastStamp=Frame;
}
void FPerformance::CueFace(){
    LastStamp=0.f;FaceInstances.Reset();
    if(!Current||!Current->FrameStart)return;
    if(City->People.IsValidIndex(Active.Person))AttachFace(City->People[Active.Person].Body);
    if(Current->Actor==TEXT("R")||Current->Actor==TEXT("X"))AttachFace(Passenger);
}
void FPerformance::StepFace(){
    if(FaceInstances.IsEmpty())return;
    const float ProgressFrames=float(Time*30.);
    const float Sample=ProgressFrames<Current->FrameCount?Current->FrameStart+ProgressFrames:0.f;
    ShowFace(Sample);
}
void FPerformance::ReleaseFace(){
    // The material remains on the component, therefore it can be reused on
    // another line without duplicating a mesh, texture, or shader.
    for(const auto& Ptr:FaceInstances)if(auto* MID=Ptr.Get())MID->SetVectorParameterValue(PhraseName,FLinearColor::Transparent);
    FaceInstances.Reset();LastStamp=0.f;
}
