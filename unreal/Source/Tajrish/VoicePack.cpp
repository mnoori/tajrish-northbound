#include "Tehran.h"
#include "Performance.h"
#include "Audio.h"
#include "Misc/Paths.h"
#include "Sound/SoundWaveProcedural.h"
#include "Misc/FileHelper.h"
#include "HAL/FileManager.h"
using namespace TJ;
namespace
{
// 50 Hz control tracks, as for the studio import. A local take can also supply a hand-animated
// .mouth file (one pair, 0..1 open and -1..1 rounding, per 20 ms). No network service.
void Curve(FSpeech& Line,const int16* Wave,int32 Count){
    int Samples=Line.SampleRate;
    int N=FMath::CeilToInt32(50.*Count/Samples);
    TArray<FVector3d> Bands;
    Bands.Reserve(N);
    double Low=0.,Mid=0.;
    const double K1=1.-FMath::Exp(-2.*UE_DOUBLE_PI*620./Samples);
    const double K2=1.-FMath::Exp(-2.*UE_DOUBLE_PI*2080./Samples);
    double Peak=.0005;
    for(int32 I=0;I<N;I++){
        int32 A=(I*Samples)/50,Z=FMath::Min(Count,((I+1)*Samples)/50);
        FVector3d E=FVector3d::ZeroVector;
        for(int32 J=A;J<Z;J++){
            const double V=Wave[J]/32768.;
            Low+=K1*(V-Low);Mid+=K2*(V-Mid);
            E.X+=Low*Low;E.Y+=FMath::Square(Mid-Low);E.Z+=FMath::Square(V-Mid);
        }
        E/=FMath::Max(1,Z-A);
        Peak=FMath::Max(Peak,E.X+2.31*E.Y);
        Bands.Add(E);
    }
    Line.Motion.Reset(N);
    for(int32 I=0;I<N;I++){
        FVector3d E=FVector3d::ZeroVector;
        for(int32 J=-2;J<=2;J++)E+=Bands[FMath::Clamp(I+J+1,0,N-1)]*((3.-FMath::Abs(J))/9.);
        double Voice=E.X+E.Y*2.31;
        double Loud=Ease(FMath::Sqrt(Voice/Peak)*1.85);
        double Round=FMath::Clamp((E.X-2.09*E.Y-.28*E.Z)/(E.X+E.Y*2.67+E.Z+.000001),-.73,.91);
        double Jaw=FMath::Pow(Loud,.64)*(.97-.38*Round-.41*Clamp01((E.Z-E.Y)/(.0001+E.Z+E.X)));
        Line.Motion.Emplace(float(Clamp01(Jaw)),float(Loud*Round));
    }
}
}
bool FPerformance::Replacement(FSpeech& L,const FString& Path){
    const int64 Size=IFileManager::Get().FileSize(*Path);
    if(Size<44||Size>8*1024*1024)return false;
    TArray<uint8> Buffer;
    if(!FFileHelper::LoadFileToArray(Buffer,*Path))return false;
    FWaveModInfo Info;
    if(!Info.ReadWaveInfo(Buffer.GetData(),Buffer.Num())||*Info.pBitsPerSample!=16||*Info.pFormatTag!=1||
        (*Info.pChannels!=1&&*Info.pChannels!=2)||*Info.pSamplesPerSec<8000||*Info.pSamplesPerSec>96000||
        Info.SampleDataStart<Buffer.GetData()||Info.SampleDataEnd>Buffer.GetData()+Buffer.Num())return false;
    const int32 Rate=*Info.pSamplesPerSec;
    const int32 Channels=*Info.pChannels;
    const int32 Count=Info.SampleDataSize/(2*Channels);
    if(Count<Rate*.08||Count>Rate*30)return false;
    L.SampleRate=Rate;L.Duration=double(Count)/Rate;L.Samples.SetNumUninitialized(Count*2);
    auto* PCM=reinterpret_cast<int16*>(L.Samples.GetData());
    const auto* Source=reinterpret_cast<const int16*>(Info.SampleDataStart);
    if(Channels==1)FMemory::Memcpy(PCM,Source,Count*2);
    else for(int32 T=0;T<Count;T++)PCM[T]=int16((int(Source[T*2])+int(Source[T*2+1]))/2);
    Curve(L,PCM,Count);
    FString Sidecar=FPaths::ChangeExtension(Path,TEXT("mouth"));
    const int64 DataSize=IFileManager::Get().FileSize(*Sidecar);
    if(DataSize>0&&DataSize<100000){
        TArray<FString> Rows;
        FFileHelper::LoadFileToStringArray(Rows,*Sidecar);
        if(FMath::Abs(Rows.Num()-L.Motion.Num())<=1){
            for(int32 J=0;J<FMath::Min(Rows.Num(),L.Motion.Num());J++){
                TArray<FString> V;
                if(Rows[J].ParseIntoArrayWS(V)==2){
                    float A=FCString::Atof(*V[0]),B=FCString::Atof(*V[1]);
                    if(FMath::IsFinite(A)&&FMath::IsFinite(B))L.Motion[J]=FVector2f(FMath::Clamp(A,0.f,1.f),FMath::Clamp(B,-1.f,1.f));
                }
            }
        }
    }
    if(City->bTesting)UE_LOG(LogTemp,Display,TEXT("TJ :: voice file %s duration %.3f rate %d motion %d"),*FPaths::GetBaseFilename(Path),L.Duration,Rate,L.Motion.Num());
    return true;
}
USoundWave* FPerformance::Speakable(){
    if(!Current->SampleRate||!Current->Samples.Num())return Wave(TEXT("VO_")+Active.Key);
    extern USoundWave* LocalPerformance(FTehran& City,const FSpeech& Take);
    return LocalPerformance(*City,*Current);
}
USoundWave* LocalPerformance(FTehran& World,const FSpeech& Take){
    // One queue per play. The audio component references the current wave for its lifetime.
    USoundWaveProcedural* AudioWave=NewObject<USoundWaveProcedural>(World.D);
    AudioWave->SetSampleRate(Take.SampleRate);
    AudioWave->NumChannels=1;
    AudioWave->Duration=Take.Duration;
    AudioWave->bLooping=false;
    AudioWave->QueueAudio(Take.Samples.GetData(),Take.Samples.Num());
    return AudioWave;
}
