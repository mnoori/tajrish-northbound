#include "Tehran.h"
#include "Audio.h"
#include "RenderTimer.h"
#include "DynamicRHI.h"
#include "RHIStats.h"
#include "AudioDevice.h"
#include "AudioDeviceManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "HAL/PlatformMemory.h"

using namespace TJ;

// Instrumented playthroughs have to opt in twice. Never capture the desktop, a
// microphone, or a realtime endpoint. Only the offline mix of this game world.
struct FFieldTest {
    bool bTiming=false,bSound=false;
    double Last=0.;
    uint64 Private=0,Physical=0;
    FString Base,Table;
    int32 Head=1;
};
void FTehran::Measure(){
    if(!bTesting||!FieldTest)return;
    auto& M=*FieldTest;
    const double Now=FPlatformTime::Seconds();
    const double Gap=Now-M.Last;
    M.Last=Now;
    if(M.bTiming){
        if(Frame==1||Frame%32==0){
            auto Mem=FPlatformMemory::GetStats();M.Private=Mem.UsedVirtual;M.Physical=Mem.UsedPhysical;
        }
        M.Table+=FString::Printf(TEXT("%d\t%d\t%d\t%.6f\t%.6f\t%.3f\t%.3f\t%.3f\t%.3f\t%d\t%d\t%.3f\t%.3f\t%.3f\t%.3f\t%d\t%d\t%s\n"),
            Frame,int32(Story.Beat),int32(Menu.Page),Clock,Story.Time,Player.Motion.S,Player.Motion.Vel,
            (Now-WallStart)*1000.,Gap*1000.,int(M.Physical/1048576),int(M.Private/1048576),
            FPlatformTime::ToMilliseconds(GGameThreadTime),FPlatformTime::ToMilliseconds(GRenderThreadTime),
            FPlatformTime::ToMilliseconds(GRHIThreadTime),FPlatformTime::ToMilliseconds(RHIGetGPUFrameCycles()),
            GNumDrawCallsRHI[0],GNumPrimitivesDrawnRHI[0],*Cast.Active.Key);
    }
    if(M.bSound&&Frame==M.Head){
        auto Device=World->GetAudioDevice();
        if(Device.IsValid()&&Device->IsNonRealtime())Device->StartRecording(nullptr,10.f);
        else M.bSound=false;
    }
}
void FTehran::Watch(){
    if(!bTesting||(!Flag(TEXT("TJTiming"))&&!Flag(TEXT("TJMix"))))return;
    FieldTest=MakeShared<FFieldTest>();
    auto& M=*FieldTest;
    M.bTiming=Flag(TEXT("TJTiming"));
    M.bSound=Flag(TEXT("TJMix"))&&Flag(TEXT("DeterministicAudio"));
    M.Base=FPaths::Combine(ShotPath,ShotName);
    M.Head=FMath::Max(1,int32(Number(TEXT("TJMixStart="),1)));
    M.Last=FPlatformTime::Seconds();
    M.Table=TEXT("frame\tbeat\tpage\tclock\ttime\tstation\tvelocity\telapsed_ms\twall_ms\tresident_MiB\tcommit_MiB\tgame_ms\trender_ms\trhi_ms\tgpu_ms\tdraws\ttriangles\tline\n");
    if(M.bTiming)M.Table.Reserve(262144);
}
void FTehran::Report(){
    if(!FieldTest)return;
    auto& M=*FieldTest;
    if(M.bTiming)FFileHelper::SaveStringToFile(M.Table,*(M.Base+TEXT(".timing.tsv")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
    if(M.bSound&&Frame>M.Head){
        auto Device=World->GetAudioDevice();
        if(Device.IsValid()&&Device->IsNonRealtime()){
            float Channels=0,Hz=0;
            const auto& Samples=Device->StopRecording(nullptr,Channels,Hz);
            if(Samples.Num()>0&&Channels>=1&&Hz>=8000){
                TArray<int16> PCM;PCM.SetNumUninitialized(Samples.Num());
                double Peak=0.;int32 Clip=0;
                for(int32 I=0;I<Samples.Num();++I){
                    float V=Samples[I];
                    if(!FMath::IsFinite(V))V=0.f;
                    if(FMath::Abs(V)>1.f)++Clip;
                    Peak=FMath::Max(Peak,FMath::Abs(double(V)));
                    PCM[I]=int16(FMath::RoundToInt(32767.f*FMath::Clamp(V,-1.f,1.f)));
                }
                TArray<uint8> Data;
                SerializeWaveFile(Data,reinterpret_cast<const uint8*>(PCM.GetData()),PCM.Num()*sizeof(int16),int32(Channels),int32(Hz));
                FFileHelper::SaveArrayToFile(Data,*(M.Base+TEXT(".wav")));
                const FString Stats=FString::Printf(TEXT("First frame %d\nRate %.0f\nChannels %.0f\nSeconds %.5f\nPeak %.5f\nClipped samples %d\n"),
                    M.Head,Hz,Channels,double(Samples.Num())/(Channels*Hz),Peak,Clip);
                FFileHelper::SaveStringToFile(Stats,*(M.Base+TEXT(".mix.txt")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
            }
        }
    }
    FieldTest.Reset();
}
