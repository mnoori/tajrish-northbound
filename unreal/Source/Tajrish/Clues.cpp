#include "Tehran.h"
using namespace TJ;
using B=EBeat;
using Q=FJourney;
void FTehran::Tune(bool Good){
    Story.ChimeClock=-.15;Story.LastChime=-1;
    Story.Series=Good?2:1;
}
void FTehran::Clues(double Dt){
    auto& J=Story;
    auto& P=Player;
    if(J.Beat==B::Scan){
        // The birds move in world space, with a mild 5.3 degree tolerance for a handheld lens.
        int32 Count=0;double Angle=2.,Nearest=-2.;
        J.Subject=-1;J.Closest=-1;
        for(int32 I=0;I<3;I++){
            if(J.Has(I)){++Count;continue;}
            const auto Dir=(J.Witness[I]-Eye).GetSafeNormal();
            const double Sight=FVector::DotProduct(Aim.Vector(),Dir);
            if(Sight>Nearest){
                J.Closest=I;Nearest=Sight;
                Mark(J.Witness[I],nullptr,6);
            }
            if(Sight>FMath::Cos(Rad(Menu.bPad?7.8:5.3)) && 1.-Sight<Angle){
                Angle=1.-Sight;J.Subject=I;
            }
        }
        J.BestAim=Nearest;
        J.Action=J.Subject<0?TEXT("frame"):TEXT("capture");
        const bool Flash=Interact()||Hit(EKeys::SpaceBar)||Hit(EKeys::Gamepad_RightTrigger);
        if(J.Lockout<=0&&Flash&&P.bOnFoot){
            Sound(TEXT("Shutter"));
            J.Lockout=.31;
            if(J.Subject>=0){
                J.Captured|=(1<<J.Subject);J.Pulse=1.;
                Cast.Add(FString::Printf(TEXT("bird%d"),++Count));
                Sound(TEXT("Gate"),.86,1.+.09*Count);
                J.Closest=J.Subject=-1;
            }else{J.Bad=.71;J.Pulse=.27;}
        }
        if(Count==3)Jump(B::Download);
        return;
    }
    int32 Press=0;
    if(J.Notes>=4){if(J.Time-J.LastShot>.46)Jump(B::Download);return;}
    if(J.Series!=0||J.Bad>0.)return;
    if(Hit(EKeys::One)||Hit(EKeys::NumPadOne))Press=1;
    if(Hit(EKeys::Two)||Hit(EKeys::NumPadTwo))Press=2;
    if(Hit(EKeys::Three)||Hit(EKeys::NumPadThree))Press=3;
    if(Hit(EKeys::Four)||Hit(EKeys::NumPadFour))Press=4;
    if(Hit(EKeys::Left)||Hit(EKeys::A)||Hit(EKeys::Gamepad_DPad_Left))J.Key=(J.Key+3)%4;
    if(Hit(EKeys::Right)||Hit(EKeys::D)||Hit(EKeys::Gamepad_DPad_Right))J.Key=(J.Key+1)%4;
    if(Select()||Interact())Press=J.Key+1;
    if(Hit(EKeys::R)||Hit(EKeys::Gamepad_FaceButton_Top)){
        J.Series=1;J.ChimeClock=-.16;J.Notes=0;J.LastChime=-1;return;
    }
    if(Press>0){
        J.Key=Press-1;
        const TCHAR* Tones[]={TEXT("N1"),TEXT("N2"),TEXT("N3"),TEXT("N4")};
        Sound(Tones[J.Key]);
        J.LastShot=J.Time;
        if(Press==Q::Altered[J.Notes]){
            J.Notes++;J.Pulse=.71;
        }else{
            J.Bad=1.02;J.Notes=0;J.Rounds++;J.Series=1;J.ChimeClock=-1.2;J.LastChime=-1;
            if(J.Rounds==1){Cast.Add(TEXT("again"),-1,.06);J.ChimeClock=-2.31;}
        }
    }
}
