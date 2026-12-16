#include "Tehran.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
using namespace TJ;

void FTehran::ReadCharts(){
    TArray<FString> V;
    auto N=[&](int32 I){return FCString::Atod(*V[I]);};
    auto Image=[&](const TCHAR* Name,int Index){
        const FString Path=FString::Printf(TEXT("/Game/Tehran/Textures/T_%s%d.T_%s%d"),Name,Index,Name,Index);
        UTexture2D* Texture=LoadObject<UTexture2D>(nullptr,*Path);
        if(Texture)D->Keep.Add(Texture);
        return Texture;
    };
    for(auto& S:Rows(TEXT("MapFrame.tsv"))){
        if(S.ParseIntoArrayWS(V)!=3||N(2)<=0.)return;
        auto* T=Image(TEXT("Chart"),Charts.Num());
        if(!T)return;
        Charts.Add(FChart{FVector2D(N(0),N(1)),N(2),T});
    }
    if(Charts.Num()!=3)return;
    for(auto& S:Rows(TEXT("Stops.tsv"))){
        if(S.ParseIntoArrayWS(V)!=9||int(N(0))!=Places.Num()||!Charts.IsValidIndex(int(N(1)))){Places.Reset();return;}
        Places.Add(FPlace{int(N(1)),FVector(N(2),N(3),N(4)),N(5),N(6),N(7),N(8)>.5,nullptr});
    }
    if(Places.Num()!=13){Places.Reset();return;}
    if(const int Count=Rows(TEXT("Postcards.tsv")).Num()){
        for(int I=0;I<FMath::Min(Count,Places.Num());++I)Places[I].Print=Image(TEXT("Postcard"),I);
    }
}
int32 FTehran::NearestPlace()const{
    if(!Story.Free())return 0;
    const FVector P=Player.bOnFoot?Player.Foot:Player.Motion.Center(Road);
    int32 Nearest=0;double Best=1.e9;
    for(int32 I=0;I<Places.Num();++I){
        const auto& Stop=Places[I];
        double C=FVector::Dist2D(P,Stop.Location);
        if(Stop.Drive&&Player.bOnFoot)C+=45.;
        if(!Stop.Drive&&!Player.bOnFoot&&C>58.)C+=245.;
        if(C<Best){Best=C;Nearest=I;}
    }
    return Nearest;
}
void FTehran::TurnPage(int32 Sheet){
    if(Menu.Page!=EPage::Map||!Charts.IsValidIndex(Sheet))return;
    for(int I=0;I<Places.Num();I++){
        if(Places[I].Sheet!=Sheet)continue;
        Menu.Prior=-1;Menu.Moved=0.;Menu.Hot=-1;
        Menu.Row=I;Region=Sheet;Menu.Tween=0.;
        Sound(TEXT("Tick"),.55);
        return;
    }
}
void FTehran::Travel(int32 Index){
    if(!Places.IsValidIndex(Index)||(!Story.Main()&&!Story.Free()))return;
    const auto& Stop=Places[Index];
    const bool Scooter=Stop.Drive&&Player.Bike.Choice;
    Begin(ERun::Explore);
    if(!Road.Long())return;
    auto& P=Player;
    P.Bike.Active=Scooter;
    if(Scooter){P.Lens=0;P.Bike.Indicated=0.;P.Bike.Grip=0.;P.Bike.Delay=0.;P.bGuided=true;Sound(TEXT("YaldaOn"),.7);}
    P.Motion.Place(Stop.Parking,Stop.Drive?0.:3.436);
    ClearTraffic();TrafficInit();
    if(!Stop.Drive){
        FVector Q=Stop.Location;
        const double Landing=Road.Project(Q,0.,Road.L*.5).X;
        // Test the authored point first. A passing visitor may have occupied the landing.
        bool Landed=false;
        for(int Ring=0;Ring<=10&&!Landed;++Ring){
            const int Count=FMath::Max(1,6*Ring);
            for(int J=0;J<Count;++J){
                Q=Stop.Location+Forward(360.*J/Count)*(.21*Ring);
                if(!Walkable(Q,Landing))continue;
                const auto SD=GroundNear(Q,Landing);
                double Z;
                if(Bridge.Project(Q,Z)!=FBridge::EFloor::Deck&&
                    (SD.Y<10.05||!Sidewalk(FVector2D(Q),Z)))Z=Ground(SD.X,SD.Y);
                if(FMath::Abs(Z-Stop.Location.Z)>.54)continue;
                Q.Z=Z;P.SD=SD;Landed=true;break;
            }
        }
        if(Landed){
            P.bOnFoot=true;P.Foot=Q;P.FootVel=FVector::ZeroVector;P.Yaw=Stop.Heading;P.Pitch=Stop.Pitch;
            P.Bob=P.Bounce=0.;
        }
    }
    P.bCameraSeed=true;TrafficPause=.42;EntryLock=.24;
    UpdateRide(.0);TrafficDraw(.0);Viewpoint(.0);
    if(PC->PlayerCameraManager)PC->PlayerCameraManager->SetGameCameraCutThisFrame();
    const bool OK=P.bOnFoot!=Stop.Drive&&(!P.bOnFoot||Walkable(P.Foot,P.SD.X));
    if(bTesting){
        UE_LOG(LogTemp,Display,TEXT("TJ :: stop %d %s on foot %d %s"),Index,OK?TEXT("pass"):TEXT("FAIL"),int(P.bOnFoot),P.bOnFoot?*P.Foot.ToString():*P.Motion.Center(Road).ToString());
    }
}
void FTehran::TestChart(){
    const int32 Span=FMath::Max(50,int(Number(TEXT("TJStay="),90.)));
    const int32 First=int(Number(TEXT("TJAt="),60.));
    if(Frame<First)return;
    int32 Step=(Frame-First)/Span+int(Number(TEXT("TJStop="),0.)),K=(Frame-First)%Span;
    auto Tap=[&](const FKey& Key){Menu.Pressed.Add(Key);};
    if(Step>=Places.Num()){
        if(K==0)Tap(EKeys::Escape);
        if(K==13)Tap(EKeys::Down);
        if(K==21)Tap(EKeys::Enter);
        if(K==34)Tap(EKeys::Left);
        if(K==44)Tap(EKeys::Right);
        if(K==57)Tap(EKeys::Escape);
        if(K==71)Tap(EKeys::Escape);
        return;
    }
    if(K==0)Tap(Step%2?EKeys::Gamepad_RightThumbstick:EKeys::M);
    if(K>=6&&K<19&&Menu.Page==EPage::Map&&Menu.Row!=Step)Tap(EKeys::Down);
    if(K==26&&Step==5&&Flag(TEXT("TJMapBike")))Tap(EKeys::X);
    if(K==26&&Step==6&&Flag(TEXT("TJMapBike")))Tap(EKeys::Gamepad_FaceButton_Left);
    if(K==17&&Flag(TEXT("TJFlip")))Tap(EKeys::L);
    if(K==33)Tap(Step%2?EKeys::Gamepad_FaceButton_Bottom:EKeys::Enter);
    if(K==Span-2){
        const auto& S=Places[Step];
        bool Safe=Story.Free()&&Menu.Page==EPage::Hidden&&Player.bOnFoot!=S.Drive;
        auto At=Player.bOnFoot?Player.Foot:Player.Motion.Center(Road);
        Safe=Safe&&FVector::Dist(At,S.Location)<2.55;
        if(Flag(TEXT("TJMapBike")))Safe=Safe&&Player.Bike.Active==(Step==5);
        FString Row=FString::Printf(TEXT("%d\t%s\t%.2f\t%.2f\t%.2f\t%d\n"),Step,Safe?TEXT("pass"):TEXT("fail"),At.X,At.Y,At.Z,Pref.Language);
        FFileHelper::SaveStringToFile(Row,*FPaths::Combine(ShotPath,ShotName+TEXT(".stops.tsv")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM,
            &IFileManager::Get(),Step>0?FILEWRITE_Append:0);
    }
}
