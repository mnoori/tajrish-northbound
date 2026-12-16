#include "Tehran.h"
#include "Tresses.h"
#include "Components/StaticMeshComponent.h"
#include "InputCoreTypes.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

using namespace TJ;

// Buying fruit is a free-walk activity. Like the book, all the action plays in
// the same world under the clock and weather that the player arrived with.
void FTehran::OpenMarket(){
    auto& B=Market;
    auto Lots=Rows(TEXT("Orders.tsv"));
    auto Track=Rows(TEXT("Transfer.tsv"));
    TArray<FString> C;
    if(Lots.Num()!=9||Track.Num()!=960||Lots[0].ParseIntoArrayWS(C)!=4)return;
    auto V=[&C](int I){return FCString::Atod(*C[I]);};
    auto Pos=[&V](int I){return FVector(V(I),V(I+1),V(I+2));};
    B.Stall=Pos(0);
    const FRotator Orientation(0.,V(3),0.);
    B.Basis=Orientation.Quaternion();
    for(int I=0;I<8;++I){
        if(Lots[I+1].ParseIntoArrayWS(C)!=10||V(0)!=I)return;
        auto& F=B.Goods[I];
        F.Grams=int32(V(1));F.Kind=int32(V(2));
        F.Home=Pos(3)*.01;F.Pan=Pos(6)*.01;F.Radius=V(9)*.01;
    }
    B.Keys.Reserve(960);
    for(const auto& Entry:Track){
        if(Entry.ParseIntoArrayWS(C)!=7)return;
        auto& Key=B.Keys.AddDefaulted_GetRef();
        Key.Pos=Pos(0)*.01;
        Key.Rot=FRotator(V(4),V(3),0.).Quaternion();
        Key.Reach=V(6);
    }
    B.Ready=true;
    if(!FApp::CanEverRender()||Flag(TEXT("NullRHI")))return;
    B.Keeper=Object(TEXT("OrchardKeeper"),B.Stall,Orientation);
    B.Keeper->SetCullDistance(3900.f);B.Keeper->SetBoundsScale(1.31f);
    B.Keeper->SetCustomPrimitiveDataFloat(21,.31f);
    for(int32 I=0;I<8;++I){
        auto& G=B.Goods[I];
        G.Mesh=Object(FString::Printf(TEXT("BaghFruit%02d"),I),B.Here(G.Home),Orientation,FVector(1.,I<4?1.:-1.,1.));
        G.Mesh->SetCullDistance(2600.f);
    }
    // Populate the ten glyphs just once. No object loads or garbage
    // collection are needed while the reading is changing.
    FQuat Panel=FRotator(28.,0.,0.).Quaternion();
    for(int32 J=0;J<4;++J)for(int32 I=0;I<10;++I){
        FVector Here=FVector(.614,0.,1.018)+Panel.RotateVector(FVector(.0214,.150-.0493*J,.0));
        auto* M=Object(FString::Printf(TEXT("BaghNum%d"),I),B.Here(Here),(B.Basis*Panel).Rotator(),FVector::OneVector,false);
        M->SetCullDistance(1400.f);M->SetHiddenInGame(true);
        B.LED[J][I]=M;
    }
    B.Pose(*this);
}
int32 FTehran::FMarket::Grams(int32 Mask)const{
    int32 Value=0;
    for(int32 I=0;I<8;++I)if(Mask&(1<<I))Value+=Goods[I].Grams;
    return Value;
}
void FTehran::FMarket::Close(bool Reset){
    Trading=false;Lean=Time=Praise=0.;
    Aiming=false;Hover=Queued=-1;Stick=false;
    if(Reset){
        Bits=Load=Count=Round=Choice=Orders=0;Swap=-1;
        Reading=Velocity=Phase=Focus=0.;
        Won=Pull=Latched=false;
    }
}
void FTehran::FMarket::Start(int32 I){
    if(I<0||I>=8||Won)return;
    if(Swap>=0){Queued=I;return;}
    Choice=I;Swap=I;Phase=0.;Queued=-1;
    Pull=At(I);Latched=false;
}
void FTehran::FMarket::Step(FTehran& City,double Dt){
    Time+=Dt;Praise=FMath::Max(0.,Praise-Dt);
    if(Swap>=0){
        // Travel across key 83 is the point where support changes from
        // the fingers to the scale pan. Reverse travel lifts the same load.
        Phase=FMath::Min(1.,Phase+Dt/2.023);
        const double T=119.*(Pull?1.-Phase:Phase);
        if(!Latched&&(Pull?T<83.:T>=83.)){
            Latched=true;
            Bits^=1<<Swap;Load=Grams(Bits);++Count;
            City.Sound(Pull?TEXT("PickUp"):TEXT("OnScale"),.84,1.14-.0014*Goods[Swap].Grams);
        }
        if(Phase>=1.){Swap=-1;Phase=0.;}
    }
    // Exact underdamped response to a step. A calibrated load cell reads
    // force / local g, hence grams in this display. No frame rate dependence.
    const double Omega=27.2,Zeta=.666;
    const double Beta=Zeta*Omega,W=Omega*FMath::Sqrt(1.-Zeta*Zeta);
    const double E=FMath::Exp(-Beta*Dt),C=FMath::Cos(W*Dt),S=FMath::Sin(W*Dt)/W;
    const double Offset=Reading-double(Load);
    Reading=Load+E*(C*Offset+S*(Velocity+Beta*Offset));
    Velocity=E*(C*Velocity-S*(Beta*Velocity+Omega*Omega*Offset));
    if(FMath::Abs(Reading-Load)<.017&&FMath::Abs(Velocity)<.51){
        Reading=double(Load);Velocity=0.;
    }
    if(!Won&&Swap<0&&Load==Goal()&&FMath::Abs(Reading-Load)<.5){
        Won=true;Queued=-1;Orders|=1<<Round;Praise=2.41;
        City.Sound(TEXT("Bingo"),.82,1.+.094*Round);
    }
    if(Swap<0&&Queued>=0&&!Won)Start(Queued);
}
void FTehran::FMarket::Pose(FTehran& City){
    if(!Keeper||!Ready)return;
    if(!City.bTesting&&!Busy()&&FVector::DistSquared2D(City.Eye,Stall)>44.*44.)return;
    const double Now=City.Clock;
    int32 I0=Swap,Mask=Bits;
    double T=Swap<0?0.:119.*(Pull?1.-Phase:Phase);
    double Measure=Reading;
    if(City.bTesting&&City.Views.IsValidIndex(City.ViewIdx)){
        TArray<FString> C;
        if(City.Views[City.ViewIdx].ParseIntoArrayWS(C)>10&&C[8]==TEXT("WEIGH")){
            const double Timecode=FCString::Atod(*C[9]);
            if(Timecode>=0.){
                I0=FMath::Clamp(int32(Timecode/120.),0,7);
                T=FMath::Clamp(Timecode-120.*I0,0.,119.);
                Mask=FCString::Atoi(*C[10]);Measure=double(Grams(Mask));
            }
        }
    }
    const double Sample=I0>=0?I0*120.+T:0.;
    const int32 I=FMath::FloorToInt(Sample);
    const auto& K=Keys[I];const auto& L=Keys[I%120==119?I:I+1];
    const double U=Sample-I;
    const FVector SpotNow=FMath::Lerp(K.Pos,L.Pos,U);
    const FQuat Rotation=FQuat::Slerp(K.Rot,L.Rot,U).GetNormalized();
    const double Interact=I0<0?0.:FMath::Lerp(K.Reach,L.Reach,U);
    const double BlinkPhase=FMath::Fmod(Now+.118*FMath::Sin(Now*1.612),4.225);
    const FVector Customer=Local(City.Eye);
    const double Near=Ease((4.24-Customer.Size2D())/2.27)*Ease((Customer.X-.47)*1.56);
    const double Target=.13*FMath::Sin(Now*.716)+.047*FMath::Cos(Now*2.62);
    const double AimAt=FMath::Lerp(Target,FMath::Clamp(.54*FMath::Atan2(Customer.Y,Customer.X),-.57,.57),Near);
    const double GazeAt=FMath::Lerp(AimAt,.586*FMath::Atan2(SpotNow.Y,SpotNow.X),Interact);
    const double NodAt=FMath::Lerp(-.045+.033*FMath::Sin(Now*1.34),-.427+.114*(SpotNow.Z-1.)+.043*SpotNow.X,Interact);
    const double Nod=FMath::Sin(Praise*10.6)*.051*Ease(Praise)*Ease((2.41-Praise)*3.7);
    const double Blink=FMath::Exp(-FMath::Square((BlinkPhase-.339)*17.));
    const double Joy=.051+.133*Near-.125*Interact+Ease(Praise*2.)*.54;
    const float PoseData[]={.5f,.0f,float(.45*FMath::Sin(1.925*Now)),float(GazeAt),float(NodAt+Nod),.0f,
           float(Blink),.0f,.0f,float(Joy),float(.65*GazeAt+.032*FMath::Sin(4.74*Now)),float(-.41*Interact)};
    const auto& Values=Keeper->GetCustomPrimitiveData().Data;
    const float Code=-float(Sample);
    const bool Fresh=Values.Num()<36||FMath::Abs(Values[22]-Code)>9.f;
    const float TimeKeys[]={Code,Fresh?Code:Values[22]};
    float Prev[12];FMemory::Memcpy(Prev,Fresh?PoseData:Values.GetData(),sizeof(Prev));
    Keeper->SetCustomPrimitiveDataFloatArray(24,MakeArrayView(Prev));
    Keeper->SetCustomPrimitiveDataFloatArray(0,MakeArrayView(PoseData));
    Keeper->SetCustomPrimitiveDataFloatArray(22,MakeArrayView(TimeKeys));
    if(Keeper->GetAttachChildren().Num()>0)Tresses::Update(Keeper,PoseData);
    for(int32 J=0;J<8;++J){
        const bool Hold=J==I0;
        const bool There=(Mask&(1<<J))!=0;
        // Keep the final orientation from the release. The next pick begins
        // in precisely that pose so the fruit cannot pop as the grip closes.
        const auto& Last=Keys[J*120+(There?119:0)];
        Goods[J].Mesh->SetWorldLocationAndRotation(Here(Hold?SpotNow:Last.Pos)*100.,Basis*(Hold?Rotation:Last.Rot));
    }
    int32 Value=FMath::Clamp(FMath::RoundToInt(Measure),0,9999);
    for(int32 J=3;J>=0;--J){
        const int32 Glyph=(Value==0&&J!=3)?-1:Value%10;Value/=10;
        if(Glyph==Lit[J])continue;
        if(Lit[J]>=0)LED[J][Lit[J]]->SetHiddenInGame(true);
        if(Glyph>=0)LED[J][Glyph]->SetHiddenInGame(false);
        Lit[J]=Glyph;
    }
}

FVector2D FTehran::FMarket::Spot(const FTehran& City,int32 I)const{
    FVector AimPoint=Place(I);
    if(I==Swap){
        const double T=119.*(Pull?1.-Phase:Phase);
        const int32 Key=FMath::Clamp(int32(T),0,118);
        AimPoint=FMath::Lerp(Keys[120*I+Key].Pos,Keys[120*I+Key+1].Pos,T-Key);
    }
    FVector2D Projected;
    int32 W=0,H=0;
    if(City.PC){
        City.PC->GetViewportSize(W,H);
        if(W>0&&H>0&&City.PC->ProjectWorldLocationToScreen(Here(AimPoint)*100.,Projected,false))
            return FVector2D(Projected.X*Panel.X/W,Projected.Y*Panel.Y/H);
    }
    const FVector Screen=City.Aim.UnrotateVector(Here(AimPoint)-City.Eye);
    const double Zoom=.5*Panel.X/(FMath::Tan(Rad(City.Fov*.5))*FMath::Max(Screen.X,.15));
    return .5*Panel+FVector2D(Screen.Y,-Screen.Z)*Zoom;
}
namespace {
    const FKey& BasketDigit(int32 I){
        static const FKey Digits[]{EKeys::One,EKeys::Two,EKeys::Three,EKeys::Four,EKeys::Five,EKeys::Six,EKeys::Seven,EKeys::Eight};
        return Digits[FMath::Clamp(I,0,7)];
    }
}
bool FTehran::Weigh(double Dt){
    auto& B=Market;auto& P=Player;
    if(!B.Ready)return false;
    if(!P.bOnFoot){if(B.Busy())B.Close(true);return false;}
    if(!B.Busy()){
        if(!Story.Action.IsEmpty()||EntryLock>.0||Cast.Talking())return false;
        auto Pos=B.Local(P.Foot);
        if(Pos.X<1.128||Pos.X>3.172||FMath::Abs(Pos.Y)>1.784||FMath::Abs(Pos.Z)>.811||
            !Focus(B.Here(FVector(.416,.0,1.237)),54.))return false;
        Story.Action=TEXT("weigh");
        if(!Interact())return true;
        B.Yaw=P.Yaw;B.Pitch=P.Pitch;B.Time=.0;B.Trading=true;
        B.Pointer=.5*B.Panel;B.Aiming=false;B.Focus=0.;
        P.FootVel=FVector::ZeroVector;Sound(TEXT("Paper"),.545);
    }
    const bool Look=Down(EKeys::RightMouseButton)||Down(EKeys::Gamepad_LeftTrigger);
    const bool Leave=Hit(EKeys::F)||Hit(EKeys::Escape)||Hit(EKeys::Gamepad_FaceButton_Right)||Hit(EKeys::Gamepad_Special_Right);
    if(B.Trading&&B.Time>.19&&Leave){
        B.Trading=false;B.Queued=-1;EntryLock=1.041;Sound(TEXT("Paper"),.583,.874);
    }else if(B.Trading&&B.Lean>.77&&B.Time>.19){
        if(B.Won){
            if(Select()||Hit(EKeys::LeftMouseButton)){
                B.Round=(B.Round+1)%3;B.Won=false;B.Praise=0.;B.Count=0;
                if(B.Round==0)B.Orders=0;
                Sound(TEXT("Paper"),.71,1.12);
            }
        }else{
            int32 Choose=-1;
            for(int32 I=0;I<8;++I)if(Hit(BasketDigit(I)))Choose=I;
            const bool Left=Hit(EKeys::A)||Hit(EKeys::Left)||Hit(EKeys::Gamepad_DPad_Left)||Hit(EKeys::MouseScrollDown);
            const bool RightKey=Hit(EKeys::D)||Hit(EKeys::Right)||Hit(EKeys::Gamepad_DPad_Right)||Hit(EKeys::MouseScrollUp);
            const bool Top=Hit(EKeys::W)||Hit(EKeys::Up)||Hit(EKeys::Gamepad_DPad_Up);
            const bool Bottom=Hit(EKeys::S)||Hit(EKeys::Down)||Hit(EKeys::Gamepad_DPad_Down);
            const double Axis=PC->GetInputAnalogKeyState(EKeys::Gamepad_LeftX);
            const int32 Stick=FMath::Abs(Axis)>.59&&!B.Stick?(Axis>.0?1:-1):0;
            B.Stick=FMath::Abs(Axis)>.39;
            if((FMath::Abs(P.Input.MouseX)+FMath::Abs(P.Input.MouseY)>.001)&&!Menu.bPad){
                B.Aiming=true;
                B.Pointer+=FVector2D(P.Input.MouseX,-P.Input.MouseY)*14.36;
                B.Pointer.X=FMath::Clamp(B.Pointer.X,.5*B.Panel.X-876.,.5*B.Panel.X+876.);
                B.Pointer.Y=FMath::Clamp(B.Pointer.Y,.5*B.Panel.Y-432.,.5*B.Panel.Y+432.);
            }
            if(Stick||Left||RightKey||Top||Bottom||Choose>=0||Select())B.Aiming=false;
            int32 Prior=B.Choice;
            if(Left!=RightKey||Stick)B.Choice=(B.Choice+8+(Stick?Stick:(Left?-1:1)))%8;
            if(Top!=Bottom)B.Choice^=1;
            B.Hover=-1;
            if(B.Aiming){
                double Radius=81.;
                for(int32 I=0;I<8;++I){
                    auto Centre=B.Spot(*this,I);
                    const double Separation2=FVector2D::DistSquared(Centre,B.Pointer);
                    if(Separation2<Radius*Radius){Radius=FMath::Sqrt(Separation2);B.Hover=I;}
                }
                if(B.Hover>=0)B.Choice=B.Hover;
            }
            if(Prior!=B.Choice)Sound(TEXT("Tick"),.385,1.13);
            if(Select()||Hit(EKeys::SpaceBar))Choose=B.Choice;
            if(Hit(EKeys::LeftMouseButton))Choose=B.Hover>=0?B.Hover:(!B.Aiming?B.Choice:-1);
            if(Choose>=0){
                B.Choice=Choose;B.Start(Choose);Sound(TEXT("Tick"),.64,.93);
            }
        }
    }
    B.Step(*this,Dt);
    B.Lean=Pref.Motion?Clamp01(B.Lean+Dt*(B.Trading?1.273:-1.575)):(B.Trading?1.:0.);
    B.Focus=Pref.Motion?FMath::Lerp(B.Focus,Look?1.:0.,Follow(8.1,Dt)):(Look?1.:0.);
    P.Yaw=B.Yaw;P.Pitch=B.Pitch;P.Bounce=0.;P.Input={};
    if(!B.Busy())B.Close(false);
    return true;
}
void FTehran::MarketView(){
    const auto& B=Market;
    const double Blend=Ease(B.Lean),T=Ease(B.Focus);
    const double Praise=Pref.Motion?Ease(B.Praise*1.53)*Ease((2.41-B.Praise)*1.75):0.;
    auto Viewer=B.Here(FVector(1.478-.312*T,.0,1.817-.121*T));
    auto Target=B.Here(FVector(.337,.0,1.302+.096*Praise-.145*T));
    const auto Look=(Target-Viewer).Rotation();
    Eye=FMath::Lerp(Eye,Viewer,Blend);Eye.Z+=.051*FMath::Sin(PI*Blend);
    Aim.Yaw=B.Yaw+FRotator::NormalizeAxis(Look.Yaw-B.Yaw)*Blend;
    Aim.Pitch=FMath::Lerp(B.Pitch,Look.Pitch,Blend);
    Fov=FMath::Lerp(Fov,float(68.+3.24*Praise-4.*T),float(Blend));
}



// Player input replay. Travel, turn and walk under the normal crowd solver.
// Every order changes the previous basket by reversible reach movements.
void FTehran::TestMarket(){
    auto& B=Market;auto& P=Player;
    auto Tap=[&](FKey Key){Menu.Pressed.Add(Key);};
    const int32 K=Frame-int32(Number(TEXT("TJMarketReady="),56.));
    if(K<0||!B.Ready)return;
    if(K==0){
        Travel(4);
        B.Travel=P.Yaw;
        B.Glide=(B.Here(FVector(1.986,.0,.0))-P.Foot).Rotation().Yaw;
    }
    if(K>=14&&K<=44)P.Yaw=B.Travel+FRotator::NormalizeAxis(B.Glide-B.Travel)*Ease((K-14.)/30.);
    if(K>44&&K<=96)Menu.Held.Add(EKeys::W);
    if(K>96&&K<=120){
        auto Q=(B.Here(FVector(.414,.0,1.211))-P.Foot-FVector(0,0,1.613)).Rotation();
        P.Yaw=B.Glide+FRotator::NormalizeAxis(Q.Yaw-B.Glide)*Ease((K-96.)/24.);P.Pitch=Q.Pitch*Ease((K-96.)/24.);
    }
    if(K==133)Tap(EKeys::F);
    if(K==183||K==361)Tap(EKeys::L);
    if(K==268||K==288)Tap(EKeys::P);
    if(K>160&&B.Trading&&B.Swap<0&&!bPhoto){
        if(B.Won){
            if(B.Praise<1.33){
                if(B.Round==2)Tap(EKeys::F);
                else Tap(EKeys::Gamepad_FaceButton_Bottom);
            }
        }else{
            const int32 Selections[3]={207,58,197};
            int32 Different=B.Bits^Selections[B.Round];
            if(Different){
                int32 Which=0;while((Different&(1<<Which))==0)++Which;
                if(B.Choice==Which)Tap(EKeys::Enter);
                else if(B.Count==1&&B.Round==0&&Which==B.Choice+1)Tap(EKeys::Gamepad_DPad_Right);
                else Tap(BasketDigit(Which));
            }
        }
    }
    if(K>=0&&(K%8==0||K==134||(B.Won&&B.Praise>2.38))){
        FVector Off=B.Local(P.Foot);
        FString S=FString::Printf(TEXT("%d\t%.3f\t%.3f\t%.3f\t%d\t%d\t%d\t%d\t%d\t%d\t%.3f\t%d\t%d\t%d\t%s\n"),
            K,Off.X,Off.Y,Off.Z,int(B.Trading),B.Round,B.Choice,B.Swap,B.Bits,B.Load,B.Reading,int(B.Won),B.Orders,int(B.Busy()),*Story.Action);
        auto Path=FPaths::Combine(ShotPath,ShotName+TEXT(".market.tsv"));
        if(K==0)FFileHelper::SaveStringToFile(TEXT("k\tx\ty\tz\tactive\tround\thighlight\ttransfer\tmask\tgrams\tdisplay\tsolved\tscore\tbusy\taction\n"),*Path,FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
        FFileHelper::SaveStringToFile(S,*Path,FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM,&IFileManager::Get(),FILEWRITE_Append);
    }
}
