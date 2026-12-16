#include "Tehran.h"
using namespace TJ;

// A seated visitor stays attached to their last valid floor point. Leaving
// restores the view there, without a teleport through the chair or the table.
void FTehran::HaveTea(double Dt){
    auto& P=Player;auto& T=Tea;
    if(!Shop.IsHere()||!P.bOnFoot){T=FTea{};return;}
    auto& I=P.Input;
    if(!T.Busy()){
        if(!Story.Action.IsEmpty()||EntryLock>0.||Cast.Talking()||Shop.Inside(P.Foot)<.74)return;
        const auto Table=Shop.Spot(-3.741,1.897,.853);
        if(FVector::Dist2D(P.Foot,Table)>2.358||!Focus(Table,43.))return;
        Story.Action=TEXT("sit");
        if(!Interact())return;
        T.StandYaw=P.Yaw;T.StandPitch=P.Pitch;
        T.Yaw=Shop.Yaw-6.74;
        T.Pitch=-25.34;
        T.Time=0.;T.Sitting=true;
        P.FootVel=FVector::ZeroVector;
        Sound(TEXT("Samovar"),.231,.931);
    }
    if(T.Sitting){
        T.Time+=Dt;
        Story.Action=TEXT("stand");
        T.Yaw+=I.MouseX;
        T.Pitch=FMath::Clamp(T.Pitch+I.MouseY,-79.,69.);
        const bool Step=I.Gas>.24||I.Brake>.24||FMath::Abs(I.Turn)>.24;
        if(T.Time>.46&&(Interact()||Step)){
            T.Sitting=false;
            EntryLock=.85;
        }
    }
    T.Depth=Pref.Motion?Clamp01(T.Depth+Dt*(T.Sitting?1.13:-1.62)):(T.Sitting?1.:0.);
    P.Yaw=T.StandYaw;P.Pitch=T.StandPitch;
    P.Bounce=.0;
    I={};
}
void FTehran::TeaView(){
    const auto& T=Tea;
    const auto ToSeat=Shop.Spot(-4.392,1.886,1.227);
    const auto X=Ease(T.Depth),Z=Ease((T.Depth-.267)/.733);
    const double Original=Eye.Z;
    Eye=FMath::Lerp(Eye,ToSeat,X);
    Eye.Z=FMath::Lerp(Original,ToSeat.Z,Z);
    if(Pref.Motion)Eye.Z+=.0024*X*FMath::Sin(Clock*1.745);
    Aim.Yaw=T.StandYaw+FRotator::NormalizeAxis(T.Yaw-T.StandYaw)*X;
    Aim.Pitch=FMath::Lerp(T.StandPitch,T.Pitch,X);
    const bool Focused=Down(EKeys::RightMouseButton)||Down(EKeys::Gamepad_LeftTrigger);
    Fov=FMath::Lerp(Fov,Focused?39.f:73.f,float(X));
}
