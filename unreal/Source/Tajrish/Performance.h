#pragma once
#include "CoreMinimal.h"
class USoundWave;
class UMaterialInstanceDynamic;
class UAudioComponent;
class UStaticMeshComponent;
class UPointLightComponent;
struct FTehran;

struct FSpeech
{
    FString Actor;
    FName FaceMaterial;
    int32 FrameStart=0,FrameCount=0;
    double Duration=0.;
    TArray<FVector2f> Motion;
    TArray<uint8> Samples;
    int32 SampleRate=0;
};
struct FTake
{
    FString Key;
    int32 Person=-1;
    double Wait=.16;
    bool Radio=false;
};
struct FPerformance
{
    FTehran* City=nullptr;
    TMap<FString,FSpeech> Script;
    TMap<FString,USoundWave*> Sounds;
    TArray<FTake> Queue;
    FTake Active;
    double Time=0.,End=0.,VoiceLevel=1.,MusicLevel=.75,FXLevel=.86;
    UAudioComponent* Voice=nullptr;
    UStaticMeshComponent* Passenger=nullptr;
    UPointLightComponent* Warmth=nullptr;
    bool bSeated=false,bPlay=true,bHold=false;
    int32 Laleh=-1,Roham=-1;
    FSpeech* Current=nullptr;
    FVector2f Acting=FVector2f::ZeroVector;
    float LastStamp=.0f;
    TArray<TWeakObjectPtr<UMaterialInstanceDynamic>> FaceInstances;
    void ReadFaces();
    void AttachFace(UStaticMeshComponent* Body);
    void ShowFace(float Frame);
    void CueFace();
    void StepFace();
    void ReleaseFace();
    void Init(FTehran& Host);
    bool Replacement(FSpeech& Line,const FString& Path);
    USoundWave* Speakable();
    USoundWave* Wave(const FString& Key,bool bLoop=false);
    UAudioComponent* Audio(bool Music=false);
    void Add(FString Key,int32 Person=-1,double Wait=.14,bool Radio=false);
    void Hold(bool Hold);
    void EndCurrent();
    void Reset();
    void Play(double Dt);
    void Seat(double Dt);
    bool Talking()const{return Current||!Queue.IsEmpty();}
    double Progress()const{return Current?Time/End:0.;}
};
