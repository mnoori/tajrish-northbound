#include "Tehran.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/SpotLightComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialParameterCollection.h"
#include "Materials/MaterialParameterCollectionInstance.h"
#include "Engine/World.h"

using namespace TJ;
void FTehran::StartSky(){
    auto& H=Hour;
    H.SunStrength=Number(TEXT("TJSun="),7.32);
    H.Ambient=Number(TEXT("TJFill="),7.44);
    H.Haze=Number(TEXT("TJHaze="),.0071);
    H.Bearing=Number(TEXT("TJAz="),-76.5);
    H.Altitude=Number(TEXT("TJAlt="),17.8);
    if(!ShotName.IsEmpty())H.Override=FMath::Clamp(int32(Number(TEXT("TJHour="),-1)),-1,3);
    auto* Values=LoadObject<UMaterialParameterCollection>(nullptr,TEXT("/Game/Tehran/Materials/TehranLight.TehranLight"),nullptr,LOAD_NoWarn);
    if(Values){
        D->Keep.Add(Values);
        H.Airlight=World->GetParameterCollectionInstance(Values);
    }
    for(auto& Bulb:H.Lights){
        auto* L=Part<USpotLightComponent>();
        L->SetIntensityUnits(ELightUnits::Candelas);
        L->SetLightColor(Hex(TEXT("fff0cd")));
        L->SetAttenuationRadius(2640.f);
        L->SetSourceRadius(6.2f);
        L->SetInnerConeAngle(7.2f);L->SetOuterConeAngle(21.7f);
        L->SetCastShadows(false);L->SetVolumetricScatteringIntensity(0.f);
        L->SetIntensity(.0f);
        L->RegisterComponent();Bulb=L;
    }
}
void FTehran::ChangeLight(bool PhotoMode){
    auto& H=Hour;
    const int32 Old=PhotoMode?(H.Camera>=0?H.Camera:(Story.Free()?Pref.Clock:Wonder>.5?1:0)):Pref.Clock;
    const int32 To=(Old+1)%4;
    H.Override=-1;H.Notice=2.91;Rain.Notice=0.;
    if(PhotoMode){
        H.Camera=To;
        Wonder=To==1?1.:0.;
    }else{
        Pref.Clock=To;Save();
        Story.SunTime=To==1?0.:-1.;
    }
    Sound(To==1?TEXT("Surge"):TEXT("Open"));
}
void FTehran::Daylight(){
    if(Frame<9||bLab)return; // Give the diffuse base probe time to finish its single capture.
    auto& H=Hour;
    const double Dt=FMath::Clamp(Age-H.Stamp,.0,.105);
    const bool First=H.Stamp<.0;
    H.Stamp=Age;
    H.Notice=FMath::Max(.0,H.Notice-Dt);
    const int32 Want=H.Override>=0?H.Override:bPhoto&&H.Camera>=0?H.Camera:Story.Free()?Pref.Clock:0;
    const bool RealAfternoon=(Story.Free()||bPhoto&&H.Camera>=0||H.Override==0)&&Want==0;
    if(Player.Cabin.Cabin)Player.Cabin.Cabin->SetCustomPrimitiveDataFloat(6,Want==0&&!RealAfternoon?1.f:float(Want));
    const bool NewLight=First||H.Index!=Want;
    if(NewLight){
        H.FromBlue=H.Blue;H.FromDawn=H.Dawn;
        H.Signal=First||H.Override>=0||!Story.Free()&&!bPhoto?1.:0.;
        H.Index=Want;
        if(bTesting)UE_LOG(LogTemp,Display,TEXT("TJ :: sky %d frame %d photo %d global %d collection %d"),Want,Frame,int32(bPhoto),Pref.Clock,int32(H.Airlight!=nullptr));
    }
    if(NewLight||H.Signal<1.){
        H.Signal=FMath::Min(1.,H.Signal+Dt*(bPhoto?1.46:.658));
        const double Blend=Ease(H.Signal);
        const double B=H.Blue=FMath::Lerp(H.FromBlue,Want==2?1.:0.,Blend);
        const double R=H.Dawn=FMath::Lerp(H.FromDawn,Want==3?1.:0.,Blend);
        const double A=Clamp01(1.-B-R);
        // Tools/SunStudy.py. NEU frame at Tajrish Square. The story sky is a deliberate anomaly.
        // The sun is below the horizon at 20:17. Only the horizon glow follows its bearing.
        const double Az=(RealAfternoon?-73.53645:H.Bearing)*A-51.47454*B+70.41532*R;
        const double Elev=(RealAfternoon?17.83754:H.Altitude)*A+13.16503*R+4.2*B;
        const double Key=H.SunStrength*(A+.912*R+.058*B);
        Sun->SetWorldRotation(FRotator(-Elev-B*20.,Az+180.,0.));
        Sun->SetLightColor(Hex(TEXT("ffdab0"))*float(A)+Hex(TEXT("a3c6ff"))*float(B)+Hex(TEXT("ffce99"))*float(R));
        Sun->SetIntensity(Key);
        Skylight->SetIntensity(H.Ambient*(A+.224*B+.914*R));
        Skylight->SetLightColor(FLinearColor::White*float(A)+Hex(TEXT("accbff"))*float(B)+Hex(TEXT("ffeaf0"))*float(R));
        Air->SetFogDensity(H.Haze*(1.+.45*B+.38*R));
        Air->SetFogInscatteringColor(FLinearColor(.48f,.53f,.69f)*float(A)+FLinearColor(.071f,.151f,.314f)*float(B)+FLinearColor(.72f,.593f,.57f)*float(R));
        View.PostProcessSettings.BloomIntensity=.237f+.094f*float(B)+.072f*float(R);
        H.EV=.206*B+.05*R;
        if(SkyMaterial){
            SkyMaterial->SetScalarParameterValue(TEXT("Spin"),float(Rad(-53.9648-Az)));
            SkyMaterial->SetScalarParameterValue(TEXT("Altitude"),float(Rad(Elev)));
            SkyMaterial->SetScalarParameterValue(TEXT("Blue"),float(B));
            SkyMaterial->SetScalarParameterValue(TEXT("Dawn"),float(R));
        }
        if(H.Airlight){
            H.Airlight->SetScalarParameterValue(TEXT("BlueHour"),float(B));
            H.Airlight->SetScalarParameterValue(TEXT("Wetness"),float(B));
            H.Airlight->SetScalarParameterValue(TEXT("Sunrise"),float(R));
        }
    }
    if(H.Override==1)Wonder=1.;
    const double Level=H.Blue>0.&&!Player.bOnFoot?H.Blue:0.;
    for(int32 I=0;I<2;I++){
        auto* Beam=H.Lights[I];
        if(Level>0.){
            const auto Rot=Player.Motion.Attitude(Road);
            const double Side=I?1.:-1.;
            const FVector Socket(2.318,Side*.62,.648);
            const FVector Pos=Player.Motion.Center(Road)+Rot.RotateVector(Socket);
            Beam->SetWorldLocationAndRotation(Pos*100.,Rot.Quaternion()*FRotator(-5.72,Side*4.25,0.).Quaternion());
        }
        Beam->SetIntensity(float(178.*Level));
    }
}
void FGraphics::LampClock(){
    const auto& H=World.Hour;
    const auto& R=World.Rain;
    if(R.Notice>.0&&J.Free()){
        const double Fade=Ease(R.Notice/.412);
        const double X=Width-X0-391.,Y=World.bPhoto?151.:73.;
        const Color Tint=A1(R.bSelected?Mint:Amber,Fade);
        Quad(X,Y-34.,337.,68.,A1(Ink,.891*Fade));
        const double Anchor=X+(Fa?297.:38.);
        if(R.bSelected){
            for(int I=0;I<3;++I){
                const double PX=Anchor+12.*(I-1),PY=Y+6.*(I%2)-11.;
                Line(PX,PY,PX-6.,PY+14.,Tint,2.41);
                Dot(PX-6.,PY+19.,1.63,Tint);
            }
        }else Ray(Anchor,Y,15.,Tint,World.Age*12.);
        Label(R.bSelected?TEXT("rain.on"):TEXT("rain.off"),X+(Fa?267.:66.),Y,Fa?29.:25.,A1(Paper,Fade),Fa?1.:0.,235.);
        return;
    }
    if(H.Notice<=0.)return;
    const int32 I=FMath::Clamp(H.Index,0,3);
    const double Op=Ease(H.Notice/.397);
    const double Y=World.bPhoto?151.:72.;
    const double X=Width-394.+(1.-Op)*8.;
    const Color Tone=A1(I==2?Mint:Amber,Op);
    Quad(X,Y-34.,341.,68.,A1(Ink,.864*Op));
    const double IX=X+(Fa?308.:31.);
    if(I==2){
        Circle(IX,Y,11.62,Tone,2.4,58.,304.,24);Circle(IX+7.4,Y-1.1,10.3,Tone,2.4,92.,260.,18);
        Star(IX+9.2,Y-9.,5.,Tone);
    }else{
        Ray(IX,Y,15.6,Tone,World.Age*12.);
        if(I==1)Dot(IX+11.,Y-9.,5.,Tone);
    }
    const TCHAR* ClockText[]={TEXT("17:43"),TEXT("20:17"),TEXT("20:17"),TEXT("06:04")};
    Label(FString::Printf(TEXT("hour.%d"),I),X+(Fa?283.:56.),Y,Fa?29.:24.,A1(Paper,Op),Fa?1.:0.,163.);
    Counter(ClockText[I],X+(Fa?21.:320.),Y,28.,Tone,Fa?0.:1.);
}
void FTehran::TestHour(){
    const int32 Hold=FMath::Max(60,int32(Number(TEXT("TJStay="),108.)));
    const int32 N=Frame-int32(Number(TEXT("TJAt="),52.));
    if(N<0||N%Hold!=0)return;
    const int32 K=N/Hold;
    Menu.Pressed.Add((K==4||K==7)?EKeys::P:K%2==0?EKeys::T:EKeys::Gamepad_DPad_Up);
}
