#include "Performance.h"
#include "Tresses.h"
#include "Tehran.h"
#include "Misc/Paths.h"
#include "Sound/SoundWave.h"
#include "Components/AudioComponent.h"
#include "Components/PointLightComponent.h"
using namespace TJ;

USoundWave* FPerformance::Wave(const FString& Key,bool bLoop){
    if(Key.Len()==3&&Key.StartsWith(TEXT("PA"))){
        if(const auto* Line=Script.Find(Key);Line&&Line->SampleRate&&Line->Samples.Num()){
            extern USoundWave* LocalPerformance(FTehran& City,const FSpeech& Take);
            return LocalPerformance(*City,*Line);
        }
    }
    if(auto* W=Sounds.Find(Key))return *W;
    FString Path=TEXT("/Game/Tehran/Audio/")+Key+TEXT(".")+Key;
    auto* S=LoadObject<USoundWave>(nullptr,*Path);
    if(S){
        S->bLooping=bLoop;
        City->D->Keep.Add(S);
    }else UE_LOG(LogTemp,Warning,TEXT("TJ :: missing sound %s"),*Key);
    Sounds.Add(Key,S);
    return S;
}
UAudioComponent* FPerformance::Audio(bool Music){
    UAudioComponent* C=City->Part<UAudioComponent>();
    C->bAutoActivate=false;
    C->bAllowSpatialization=false;
    C->bIsUISound=true;
    C->bAutoDestroy=false;
    C->RegisterComponent();
    return C;
}
void FPerformance::Init(FTehran& Host){
    City=&Host;
    bPlay=!Flag(TEXT("nosound"));
    FString Shared=FPaths::ConvertRelativePathToFull(FPaths::Combine(FPaths::ProjectDir(),TEXT(".."),TEXT("Voice")));
    FString Personal=FPaths::Combine(FPaths::ProjectSavedDir(),TEXT("Voice"));
    if(City->bTesting)Personal=Option(TEXT("TJVoices="),Personal);
    int32 Changed=0;
    for(const auto& R:City->Rows(TEXT("lines.tsv"))){
        TArray<FString> V;
        if(R.ParseIntoArrayWS(V)<4)continue;
        FSpeech& L=Script.FindOrAdd(V[0]);
        L.Actor=V[1];L.Duration=FCString::Atod(*V[2]);
        const FString& T=V[3];
        auto Hex=[](TCHAR C){return int32(C>='a'?C-'a'+10:C-'0');};
        const bool HasPressure=V.Num()>4&&V[4].Len()*2==T.Len();
        for(int32 J=0;J+3<T.Len();J+=4){
            const int P=J/2;
            const float Jaw=(16*Hex(T[J])+Hex(T[J+1]))/255.f;
            const float Press=HasPressure?(16*Hex(V[4][P])+Hex(V[4][P+1]))/255.f:0.f;
            L.Motion.Emplace(Jaw-Press,(16*Hex(T[J+2])+Hex(T[J+3]))/127.f-1.f);
        }
        const FString Filename=V[0]+TEXT(".wav");
        if(Replacement(L,FPaths::Combine(Personal,Filename))||Replacement(L,FPaths::Combine(Shared,Filename)))++Changed;
        else if(bPlay)Wave(TEXT("VO_")+V[0]);
    }
    for(int32 N=0;N<7;++N){
        const FString Key=FString::Printf(TEXT("PA%d"),N),Filename=Key+TEXT(".wav");
        FSpeech Take;
        if(Replacement(Take,FPaths::Combine(Personal,Filename))||Replacement(Take,FPaths::Combine(Shared,Filename))){
            Script.Add(Key,MoveTemp(Take));++Changed;
        }
    }
    UE_LOG(LogTemp,Display,TEXT("TJ :: Applied %d alternate recordings"),Changed);
    ReadFaces();
    if(bPlay)Voice=Audio();
    Passenger=City->Object(TEXT("RohamSeat"),FVector(-1.001,.157,.535),FRotator(0,-11.,0),FVector(1.),false,City->Player.Cabin.Root);
    Passenger->SetCastShadow(true);
    Tresses::Fit(Passenger,TEXT("RohamSeat"));
    Passenger->SetVisibility(false,true);
    Warmth=City->Part<UPointLightComponent>(City->Player.Cabin.Root);
    Warmth->SetRelativeLocation(FVector(-56.,-9.,141.));
    Warmth->SetIntensityUnits(ELightUnits::Candelas);
    Warmth->SetLightColor(TJ::Hex(TEXT("fff0e1")));
    Warmth->SetSourceRadius(27.);
    Warmth->SetSoftSourceRadius(18.);
    Warmth->SetVolumetricScatteringIntensity(0.);
    Warmth->SetAttenuationRadius(113.);
    Warmth->SetCastShadows(false);
    Warmth->SetIntensity(.0f);
    Warmth->RegisterComponent();
    UE_LOG(LogTemp,Display,TEXT("TJ :: %d recorded lines loaded, audio %d"),Script.Num(),int(bPlay));
}
void FPerformance::Seat(double Dt){
    if(!Passenger)return;
    const bool On=bSeated&&City->Player.Cabin.bOn;
    Passenger->SetVisibility(On,true);
    Warmth->SetIntensity(On?float(Number(TEXT("TJBackFill="),.442)):0.f);
    if(!On)return;
    const double S=City->Clock;
    double B=FMath::Fmod(S+1.,3.97);
    const float Blink=float(Ease(1.-FMath::Abs(B-.115)/.098));
    const bool Speak=Current&&Current->Actor==TEXT("R");
    const float Motion=Speak?float(.016*FMath::Cos(8.67*S)+.021*FMath::Sin(4.82*S)):0.f;
    const bool Greeting=Speak&&Active.Key==TEXT("hi");
    const bool Playful=Speak&&(Active.Key==TEXT("three")||Active.Key==TEXT("melon"));
    const float Nod=Greeting?float(.039*FMath::Sin(6.42*FMath::Min(1.,Progress()*1.42))):0.f;
    const float HeadYaw=.015f+float(.034*FMath::Sin(1.07*S));
    const float LookX=-.106f-4.37f*HeadYaw+float(.083*FMath::Sin(3.1*S));
    const float LookZ=.042f-3.15f*(Motion+Nod)+float(.059*FMath::Sin(2.7*S));
    const float Smile=Greeting?.562f:Playful?.63f:.192f+float(.102*FMath::Cos(S*1.617));
    const float V[]={0.f,0.f,float(FMath::Cos(1.9*S)),HeadYaw,
        -.046f+Motion+Nod,0.f,Blink,Speak?Acting.X:0.f,Speak?Acting.Y:0.f,Smile,LookX,LookZ};
    Passenger->SetCustomPrimitiveDataFloatArray(0,MakeArrayView(V));
    Tresses::Update(Passenger,V);
}
void FPerformance::EndCurrent(){
    ReleaseFace();
    if(Voice)Voice->Stop();
    if(City&&City->People.IsValidIndex(Active.Person)){
        auto& N=City->People[Active.Person];
        N.Talk=0.;N.Lips=FVector2f::ZeroVector;
    }
    Current=nullptr;
    Active=FTake();
    Time=End=.0;
    Acting=FVector2f::ZeroVector;
}
void FPerformance::Reset(){
    EndCurrent();
    Queue.Reset();
}
void FPerformance::Add(FString Key,int32 Person,double Wait,bool Radio){
    if(!Script.Contains(Key)){
        UE_LOG(LogTemp,Error,TEXT("TJ :: missing dialogue %s"),*Key);return;
    }
    Queue.Add({Key,Person,Wait,Radio});
}
void FPerformance::Hold(bool Stop){
    if(Stop==bHold)return;
    bHold=Stop;
    if(Voice&&Current)Voice->SetPaused(bHold);
}
void FPerformance::Play(double Dt){
    if(bHold)return;
    if(Current&&Time>=End)EndCurrent();
    if(!Current&&!Queue.IsEmpty()){
        Queue[0].Wait-=Dt;
        if(Queue[0].Wait>0.)return;
        Active=Queue[0];Queue.RemoveAt(0);
        Current=Script.Find(Active.Key);
        if(!Current)return;
        Time=0;
        End=FMath::Max(1.62,Current->Duration+.16);
        CueFace();
        if(Voice){
            Voice->SetSound(Speakable());
            Voice->SetVolumeMultiplier(float(VoiceLevel*.99));
            Voice->SetLowPassFilterEnabled(Active.Radio);
            if(Active.Radio)Voice->SetLowPassFilterFrequency(5350.f);
            Voice->Play();
        }
        if(City->bTesting&&!City->Demo.IsEmpty())
            UE_LOG(LogTemp,Display,TEXT("TJ :: VO %.3f %s %.3f"),City->Clock,*Active.Key,Current->Duration);
    }
    if(Current){
        StepFace();
        const double F=Time*50.;
        int32 I=FMath::FloorToInt32(F);
        const auto& Track=Current->Motion;
        Acting=Track.IsValidIndex(I+1)?FMath::Lerp(Track[I],Track[I+1],float(F-I)):FVector2f::ZeroVector;
        if(City->People.IsValidIndex(Active.Person)){
            auto& A=City->People[Active.Person];
            A.Talk=FMath::Max(.0,Current->Duration-Time);A.Lips=Acting;
        }
        Time+=Dt;
    }
}
