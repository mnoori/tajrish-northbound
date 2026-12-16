#include "Shower.h"
#include "Components/StaticMeshComponent.h"
#include "Tehran.h"
#include "Transit.h"
#include "Engine/Texture2D.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialParameterCollectionInstance.h"
#include "Misc/Paths.h"
#include "Misc/FileHelper.h"
#include "RHI.h"

namespace TJ {
struct FRainRig
{
    static constexpr int32 Pitch=6,Block=32,Cells=Block*Pitch,Window=48*Pitch;
    TArray<uint8> Source;
    TMap<FIntPoint,int32> Origin;
    FIntPoint Base=FIntPoint::ZeroValue;
    UTexture2D* Profile=nullptr;
    UStaticMeshComponent *Drops=nullptr,*Rings=nullptr,*Pane=nullptr,*Arm[2]={};
    UMaterialInstanceDynamic *Air=nullptr,*Ripple=nullptr,*Glass=nullptr;
    double Time=.0,Last=-1.,Wipe=1.619,Spill=.0;
    FVector Prev=FVector::ZeroVector,Velocity=FVector::ZeroVector;
    bool bOK=false,bInitial=false,bOn=false;
    bool Load(){
        const auto Path=FPaths::Combine(FPaths::ProjectContentDir(),TEXT("Drive/Panaah.roof"));
        if(!FFileHelper::LoadFileToArray(Source,*Path)||Source.Num()<16)return false;
        const int32* Header=reinterpret_cast<const int32*>(Source.GetData());
        if(Header[0]!=0x31484e50||Header[1]!=Pitch||Header[2]!=Block||Header[3]<1||Header[3]>2048||
           Source.Num()!=16+Header[3]*(8+2*Cells*Cells))return false;
        int32 Cursor=16;
        for(int32 I=0;I<Header[3];++I){
            const int32* Tile=reinterpret_cast<const int32*>(Source.GetData()+Cursor);
            Origin.Add(FIntPoint(Tile[0],Tile[1]),Cursor+8);
            Cursor+=8+Cells*Cells*2;
        }
        return true;
    }
    static int32 Region(int32 K){return K>=0?K/Cells:-1-((-1-K)/Cells);}
    uint16 Height(int32 X,int32 Y)const{
        int32 I=Region(X),J=Region(Y);
        const auto* At=Origin.Find(FIntPoint(I,J));
        if(!At)return 0;
        return reinterpret_cast<const uint16*>(Source.GetData()+*At)[(Y-J*Cells)*Cells+X-I*Cells];
    }
    double Sample(double X,double Y)const{
        return .002*Height(FMath::FloorToInt(X*Pitch),FMath::FloorToInt(Y*Pitch))-32.;
    }
    double Shelter(const FVector& At)const{
        double Total=.0;
        for(int32 I=-1;I<2;++I)for(int32 J=-1;J<2;++J){
            const double K=Sample(At.X+I*.265,At.Y+J*.265);
            Total+=Ease((K-At.Z+.041)/.19);
        }
        return Total/9.;
    }
    #include "Chatr.inl"
    void Scroll(const FVector& Eye){
        const FIntPoint XY(FMath::FloorToInt(Eye.X*Pitch),FMath::FloorToInt(Eye.Y*Pitch));
        // 48 m window, 34 m diameter of fall. Refresh only after five metres,
        // while the last 2 m around the perimeter are still hidden by the fade.
        if(bInitial&&FMath::Max(FMath::Abs(XY.X-Base.X),FMath::Abs(XY.Y-Base.Y))<5*Pitch)return;
        Base=XY;
        auto* Pixels=new FColor[Window*Window];
        for(int32 J=0;J<Window;++J){
            const int32 WY=J+Base.Y-Window/2;
            const int32 CellY=Region(WY);
            int32 I=0;
            while(I<Window){
                int32 WX=I+Base.X-Window/2;
                int32 CellX=Region(WX);
                const int32 End=FMath::Min(Window,I+(CellX+1)*Cells-WX);
                const int32* At=Origin.Find(FIntPoint(CellX,CellY));
                const uint16* Data=At?reinterpret_cast<const uint16*>(Source.GetData()+*At)+
                    (WY-CellY*Cells)*Cells+WX-CellX*Cells:nullptr;
                for(;I<End;++I){
                    const uint16 Value=Data?*Data++:0;
                    Pixels[J*Window+I]=FColor(uint8(Value>>8),uint8(Value&255),0,255);
                }
            }
        }
        auto* RegionToWrite=new FUpdateTextureRegion2D(0,0,0,0,Window,Window);
        Profile->UpdateTextureRegions(0,1,RegionToWrite,Window*sizeof(FColor),sizeof(FColor),reinterpret_cast<uint8*>(Pixels),
          [](uint8* Data,const FUpdateTextureRegion2D* Info){delete[] reinterpret_cast<FColor*>(Data);delete Info;});
        const auto Center=FLinearColor(float(Base.X)/Pitch,float(Base.Y)/Pitch,0.f,0.f);
        for(auto* Mat:{Air,Ripple})Mat->SetVectorParameterValue(TEXT("Hood"),Center);
        bInitial=true;
    }
    void Show(bool Visible){
        if(bOn==Visible)return;
        bOn=Visible;
        for(auto* M:{Drops,Rings,Pane,Arm[0],Arm[1]})if(M)M->SetHiddenInGame(!Visible);
    }
    void Open(FTehran& W){
        if(!Load()){UE_LOG(LogTemp,Warning,TEXT("TJ :: rain exposure data unavailable"));return;}
        Profile=UTexture2D::CreateTransient(Window,Window,PF_B8G8R8A8);
        if(!Profile)return;
        W.D->Keep.Add(Profile);
        Profile->NeverStream=true;
        Profile->SRGB=false;
        Profile->Filter=TF_Nearest;
        Profile->AddressX=Profile->AddressY=TA_Clamp;
        Profile->UpdateResource();
        auto Spawn=[&](const TCHAR* Id,FVector Pos,bool Cabin){
            auto* M=W.Object(Id,Pos,FRotator::ZeroRotator,FVector::OneVector,false,Cabin?W.Player.Cabin.Root:nullptr);
            M->SetHiddenInGame(true);
            M->SetVisibleInRayTracing(false);M->bVisibleInReflectionCaptures=false;
            M->SetReceivesDecals(false);
            M->SetBoundsScale(Cabin?1.16f:2.05f);
            return M;
        };
        Drops=Spawn(TEXT("Baran"),W.Eye,false);
        Rings=Spawn(TEXT("Katreh"),W.Eye,false);
        Pane=Spawn(TEXT("Parabris"),FVector::ZeroVector,true);
        Pane->SetTranslucentSortPriority(5);
        for(int32 I=0;I<2;++I)Arm[I]=Spawn(TEXT("Rafteh"),FVector(.946,I?.657:-.061,.872),true);
        Air=Drops->CreateDynamicMaterialInstance(0);
        Ripple=Rings->CreateDynamicMaterialInstance(0);
        Glass=Pane->CreateDynamicMaterialInstance(0);
        if(!Air||!Ripple||!Glass){UE_LOG(LogTemp,Warning,TEXT("TJ :: missing shower materials"));return;}
        for(auto* Mat:{Air,Ripple})Mat->SetTextureParameterValue(TEXT("Catchment"),Profile);
        bOK=true;
        if(W.bTesting)UE_LOG(LogTemp,Display,TEXT("TJ :: rain ready %d canopy %.3f pavement %.3f"),Origin.Num(),Sample(-42.48,-37.09),Sample(-51.749,-29.663));
    }
    void Render(FTehran& W,double Dt,double Blend,double Cover){
        const auto& P=W.Player;
        const auto& At=W.Eye;
        const bool Bus=W.Transit&&W.Transit->Riding();
        const bool Seat=P.Cabin.bOn&&!Bus&&!W.bPhoto;
        Show(true);
        Scroll(At);
        auto Tint=[](const FVector& A){return FLinearColor(float(A.X),float(A.Y),float(A.Z),0.f);};
        FVector Pos=P.Motion.Center(W.Road)+FVector(0.,0.,.854);
        FVector Size(2.14,.822,.719);
        auto ForwardAxis=Forward(P.Motion.Heading(W.Road));
        if(Bus){
            const auto& Vehicle=W.Transit->Cars[W.Transit->Rider];
            ForwardAxis=Forward(Vehicle.Body.Yaw);
            Pos=Vehicle.Origin+FVector(.0,.0,1.55);
            Size=FVector(5.97,1.226,1.567);
        }
        const auto Diff=At-Prev;
        const auto Drift=Dt>.0001&&Diff.Size()<35.*Dt?Diff/Dt:FVector::ZeroVector;
        Velocity=FMath::Lerp(Velocity,Drift,Diff.Size()>2.21?1.:Follow(8.,Dt));
        Prev=At;
        Time+=Dt;
        Air->SetVectorParameterValue(TEXT("Basis"),Tint(ForwardAxis));
        Air->SetVectorParameterValue(TEXT("Half"),Tint(Size));
        Air->SetVectorParameterValue(TEXT("Cabin"),Tint(Pos));
        Air->SetVectorParameterValue(TEXT("Through"),Tint(Velocity));
        Drops->SetWorldLocation(At*100.);Rings->SetWorldLocation(At*100.);
        for(auto* Mat:{Air,Ripple}){
            Mat->SetScalarParameterValue(TEXT("DropTime"),float(Time));
            Mat->SetScalarParameterValue(TEXT("Intensity"),float(Blend));
            Mat->SetVectorParameterValue(TEXT("Observer"),Tint(At));
        }
        double Now=FMath::Fmod(Time,1.62);
        if(W.bTesting&&Flag(TEXT("TJHoldWiper")))Now=FMath::Clamp(Number(TEXT("TJPhase="),1.335),0.,1.619);
        if(Seat&&Now<Wipe&&Dt>0.&&Blend>.097&&!W.bPaused)W.Sound(TEXT("Barfpakkon"),Blend*.772);
        Wipe=Now;
        const auto Normal=FVector(.521,0.,.606).GetSafeNormal();
        const double Lift=.5-.5*FMath::Cos(2.*PI*FMath::Min(1.,Now/1.12));
        const FQuat Turn(Normal,-Rad(4.+80.5*Lift));
        for(auto* Blade:Arm){
            Blade->SetHiddenInGame(!Seat);
            Blade->SetRelativeRotation(Turn);
        }
        Pane->SetHiddenInGame(!Seat);
        const double WetGoal=Seat?Blend*(1.-.935*Cover):.0;
        Spill=FMath::Lerp(Spill,WetGoal,Follow(WetGoal>Spill?5.4:1.52,Dt));
        Glass->SetScalarParameterValue(TEXT("Intensity"),float(Spill));
        Glass->SetScalarParameterValue(TEXT("Flow"),float(FMath::Min(1.,FMath::Abs(P.Motion.Vel)/22.)));
        Glass->SetScalarParameterValue(TEXT("DropTime"),float(Time));
        Glass->SetScalarParameterValue(TEXT("WipeClock"),float(Now));
    }
};
void FPassingRain::Switch(FTehran& W){
    if(!W.Story.Free()||W.Story.bMovie)return;
    bSelected=!bSelected;
    Notice=2.39;
    W.Hour.Notice=0.;
    W.Save();
    if(W.bTesting)UE_LOG(LogTemp,Display,TEXT("TJ :: weather %d at %d"),int(bSelected),W.Frame);
}
void FPassingRain::Update(FTehran& W){
    if(W.bTesting&&W.Frame==1&&Flag(TEXT("TJRain")))bSelected=true;
    if((!bSelected&&!Rig)||W.Frame<9||!FApp::CanEverRender())return;
    const bool Enabled=bSelected&&(W.Story.Free()||(W.bTesting&&Flag(TEXT("TJRain"))));
    if(!Rig){
        if(!Enabled)return;
        Rig=MakeShared<FRainRig>();
        Rig->Open(W);
    }
    auto& R=*Rig;
    if(!R.bOK)return;
    const bool First=R.Last<0.;
    const double Dt=First?.033:FMath::Clamp(W.Age-R.Last,.0,.098);
    R.Last=W.Age;
    const bool Weathering=W.Story.Free()||(W.bTesting&&Flag(TEXT("TJRain")));
    Notice=Weathering?FMath::Max(.0,Notice-Dt):.0;
    const double Live=(!W.bPaused&&!W.bPhoto)?Dt:.0;
    if(Weathering){
        Intensity=FMath::Lerp(Intensity,Enabled?1.:.0,Follow(Enabled?1.76:2.94,Live));
        RoadFilm=FMath::Lerp(RoadFilm,Enabled?1.:.0,Follow(Enabled?.86:.329,Live));
    }else{Intensity=RoadFilm=.0;}
    if(First&&Flag(TEXT("TJRain"))&&W.bTesting)Intensity=RoadFilm=1.;
    if(W.Hour.Airlight)W.Hour.Airlight->SetScalarParameterValue(TEXT("Wetness"),float(FMath::Max(W.Hour.Blue,RoadFilm)));
    R.Equipment(W,Live,Intensity);
    if(Intensity<.001){
        R.Show(false);bUnderCover=false;SoundCover=.0;return;
    }
    const double Cover=R.Shelter(W.Eye);
    bUnderCover=Cover>.5;
    SoundCover=FMath::Lerp(SoundCover,Cover,Follow(7.31,Live));
    R.Render(W,Live,Intensity,Cover);
    if(W.bTesting&&Flag(TEXT("TJStormTest"))&&W.Frame%30==0)
        UE_LOG(LogTemp,Display,TEXT("TJ :: shower %d wet %.3f roof %.3f arm %.3f position %s"),W.Frame,Intensity,Cover,R.Wipe,*W.Eye.ToString());
}
void FPassingRain::Trial(FTehran& W){
    auto Tap=[&](const FKey& K){W.Menu.Pressed.Add(K);};
    const int I=W.Frame;
    if(I==65){Tap(EKeys::U);return;}
    if(I==115)Tap(EKeys::B);
    if(I==299)Tap(EKeys::C);
    if(I==382)Tap(EKeys::T);
    if(I==426)Tap(EKeys::T);
    if(I==503)Tap(EKeys::C);
    if(I==567)Tap(EKeys::C);
    if(I==706)Tap(EKeys::U);
    if(I==794)Tap(EKeys::T);
}
}
