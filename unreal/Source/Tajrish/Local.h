#pragma once
#include "CoreMinimal.h"
struct FTehran;

// Published from the same surface heights, kerbs and street furniture as walking.
struct FWayfield {
    int32 X=0,Y=0,Rate=0,W=0,H=0;
    TArray<int32> Stops;
    TArray<int16> Z;
    TArray<uint8> Lanes;
    void Load(const TCHAR* File);
    FVector Point(int32 N) const;
    int32 Locate(const FVector& P,int32 Lane=0,double Radius=2.74) const;
    bool Route(FTehran& City,int32 Id) const;
};
struct FStreetTalk {
    FWayfield City,Park;
    struct FConversation {
        int32 Who=-1,Person=-1;
        TArray<int32,TInlineAllocator<3>> Choices;
        FString Actor;
        double Time=0.,Wait=0.,EaseIn=0.,Leave=0.;
        bool Answered=false;
    } Scene;
    struct FHistory {int32 Topics=0,Hours=0;};
    TMap<int32,FHistory> Met;
    FVector Previous=FVector(0,0,1.e8);
    double OffRoute=0.,Found=0.,TurnTime=0.,Open=0.;
    int32 Goal=-1;
    bool Active()const{return Scene.Who>=0;}
    bool Watching(int32 I)const{return Active()&&Scene.Who==I;}
    bool CanAnswer()const{return Active()&&!Scene.Answered&&Scene.Wait>0.;}
    const FWayfield& District(int32 Id)const{return (Id==7||Id==8)?Park:City;}
    void Greet(FTehran& Tehran,int32 Index);
    void Offer(FTehran& Tehran);
    void Part(FTehran& Tehran,bool StopVoice);
    void Frame(FTehran& Tehran,double Dt);
};
