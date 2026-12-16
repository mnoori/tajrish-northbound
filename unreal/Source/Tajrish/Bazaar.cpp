#include "Tehran.h"
#include "MotorCourt.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
using namespace TJ;

TArray<FVector> FTehran::ReadWalk(const FString& Name)const{
    TArray<FVector> Result;
    for(const auto& Line:Rows(Name+TEXT(".walk"))){
        TArray<FString> Words;
        if(Line.ParseIntoArrayWS(Words)!=3)continue;
        Result.Emplace(FCString::Atod(*Words[0]),FCString::Atod(*Words[1]),FCString::Atod(*Words[2]));
    }
    return Result;
}
void FTehran::Bazaar(){
    // Keep the car parked in the outer lane. Recall works here as in the rest of free drive.
    Begin(ERun::Explore);
    auto& P=Player;
    FVector Start(-102.,87.463,0.);
    if(!FootGrid.Query(FVector2D(Start),Start.Z))return;
    const double Station=Road.At(1167.675);
    P.Motion.Place(Station,3.436);
    ClearTraffic();TrafficInit();
    P.bOnFoot=true;P.bCameraSeed=true;P.Foot=Start;
    P.SD=GroundNear(Start,Station);
    P.FootVel=FVector::ZeroVector;
    P.Yaw=168.5;P.Pitch=6.9;P.Bob=P.Bounce=0.;
    TrafficPause=.42;EntryLock=.24;
    UpdateRide(.0);TrafficDraw(.0);Viewpoint(.0);
    if(bTesting)UE_LOG(LogTemp,Display,TEXT("TJ :: Bazaar opened %s walkable %d"),*Start.ToString(),int(Walkable(Start,P.SD.X)));
}
void FTehran::CheckAisles(){
    Bazaar();
    auto& P=Player;
    const bool Crossing=Flag(TEXT("TJCrossCheck"));
    if(Flag(TEXT("TJSideCheck")))MotorCourt::Test(*this);
    const auto RouteName=Option(TEXT("TJWalkPath="),Crossing?TEXT("CrossBridge"):TEXT("MarketWalk"));
    const auto Path=ReadWalk(RouteName);
    double Expected=0.;
    for(int I=1;I<Path.Num();++I)Expected+=FVector::Dist2D(Path[I-1],Path[I]);
    const bool GardenCheck=RouteName==TEXT("Ferdows");
    const bool Pastry=RouteName==TEXT("Nastaran");
    const double LowerBound=Pastry?19.:GardenCheck?172.:RouteName==TEXT("DarbandStroll")?168.:(Crossing?103.:397.);
    if((Pastry||GardenCheck)&&Path.Num()>0){
        P.Foot=Path[0];P.SD=GroundNear(P.Foot,Pastry?13.4:Road.Museum);
    }
    UE_LOG(LogTemp,Display,TEXT("TJ :: Walking %s, %.3f m, %d waypoints"),*RouteName,Expected,Path.Num());
    if(Crossing){
        double Z=0.;
        auto GroundLevel=Bridge.Project(Bridge.Center,Z);
        auto Deck=Bridge.Project(Bridge.Center+FVector(0.,0.,Bridge.Base+Bridge.Rise*2),Z);
        UE_LOG(LogTemp,Display,TEXT("TJ :: bridge street open %d deck walkable %d deck height %.3f"),int(GroundLevel==FBridge::EFloor::Outside),int(Deck==FBridge::EFloor::Deck),Z);
    }
    const bool Entry=P.bOnFoot&&Walkable(P.Foot,P.SD.X);
    int Count=0;
    FString Data=TEXT("pace\ttargets\tmetres\tmaxFrameRiseCM\tresult\n");
    // Use the production controller and its movement substep. Never warp between waypoints.
    for(int Pace=0;Pace<=1;Pace++){
        if(Path.Num()<5)break;
        P.Foot=Path[0];P.FootVel=FVector::ZeroVector;P.SD=GroundNear(P.Foot,Pastry?13.4:GardenCheck?Road.Museum:Road.At(1155.));
        double Distance=0.,MaxJump=0.,LastStep=0.,Top=0.;
        int32 AimPoint=1;
        P.Input={};P.Input.Run=Pace>0;
        constexpr double H=1./120.;
        for(int I=0;I<120*300&&AimPoint<Path.Num();I++){
            FVector From=P.Foot;
            const FVector Target=Path[AimPoint];
            const double Dst=FVector::Dist2D(From,Target);
            if(Dst<.072){AimPoint++;LastStep=I;continue;}
            P.Yaw=(Target-From-P.FootVel*.067).Rotation().Yaw;
            // Feather the analogue stick while slowing for a corner.
            P.Input.Gas=FMath::Min(1.,Dst*(Pace?1.62:3.0));
            MotorCourt::Step(*this,H);
            OnFoot(H);
            MaxJump=FMath::Max(MaxJump,FMath::Abs(P.Foot.Z-From.Z)*100.);
            Top=FMath::Max(Top,P.Foot.Z);
            const double Progress=FVector::Dist2D(From,P.Foot);
            if(Progress>.003)LastStep=I;
            Distance+=Progress;
            if(I-LastStep>180)break;
        }
        const bool OK=Entry&&AimPoint==Path.Num()&&Distance>LowerBound&&Distance>=.976*Expected&&Distance<=1.08*Expected&&MaxJump<6.&&(!Crossing||(Top>6.1&&P.Foot.Z<.16));
        if(Crossing)UE_LOG(LogTemp,Display,TEXT("TJ :: crossing peak %.3fm, descent ends %.3fm"),Top,P.Foot.Z);
        if(OK)Count++;
        const FString Line=FString::Printf(TEXT("%d\t%d\t%.2f\t%.3f\t%s\n"),Pace,AimPoint,Distance,MaxJump,OK?TEXT("pass"):TEXT("fail"));
        Data+=Line;
        UE_LOG(LogTemp,Display,TEXT("TJ :: market walk %s ended %s"),*Line.TrimEnd(),*P.Foot.ToString());
    }
    ReturnToCar();
    UE_LOG(LogTemp,Display,TEXT("TJ :: aisle checks %d / 2, recalled car %d"),Count,int(!P.bOnFoot));
    FFileHelper::SaveStringToFile(Data,*FPaths::Combine(ShotPath,ShotName+TEXT(".tsv")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
}
