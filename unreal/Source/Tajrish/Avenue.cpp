#include "Tehran.h"
#include "Components/PointLightComponent.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
using namespace TJ;

// The same market and first blocks remain loaded in both variants. Only the
// garden turn and the extension change. The scenario, traffic and sidewalks
// see one active centre line and one matching set of obstacle rectangles.
void FTehran::SelectRoad(bool Extended){
    if(Road.Long()==Extended||!ExtendedSet.Set||!LocalSet.Set)return;
    const double Difference=OtherRoad.Extra-Road.Extra;
    auto& Chosen=Extended?ExtendedSet:LocalSet;
    auto& Off=Extended?LocalSet:ExtendedSet;
    Off.Set->SetVisibility(false,true);
    Chosen.Set->SetVisibility(true,true);
    Obstacles.SetNum(BaseBlockCount,EAllowShrinking::No);
    Obstacles.Append(Chosen.Blocks);
    Lamps.SetNum(BaseLightCount,EAllowShrinking::No);
    Lamps.Append(Chosen.Bulbs);
    for(auto& I:InUse)I=-1;
    for(auto* Light:Luminaries)if(Light)Light->SetIntensity(0.f);
    Swap(Road,OtherRoad);
    for(int I=0;I<People.Num();++I){
        auto& A=People[I];
        if(I>=ExtraFirst&&I<ExtraLast){
            A.Show(Extended);
            A.Clock=0.;
            if(Extended)A.Pose(Clock);
            continue;
        }
        if(A.Role!=0)continue;
        const bool Footway=A.Speed>.01&&A.Stroll.IsEmpty();
        // An individual retains their side of the promenade through the
        // turnaround. Keep the whole range together during each change.
        const double Marker=Footway?A.From:A.S;
        const bool Return=Marker>541.+.5*FMath::Abs(Difference)*(!Extended);
        const auto Anchor=OtherRoad.Walk(A.S,A.Lane,.004);
        const bool AtCurb=A.Stroll.IsEmpty()&&FVector::Dist(Anchor,A.P)<.026;
        if(Return){
            A.S+=Difference;
            if(Footway){A.From+=Difference;A.To+=Difference;}
        }
        if(AtCurb||Footway){
            A.P=Road.Walk(A.S,A.Lane,.004);
            A.Yaw=Road.Yaw(A.S)+A.Heading+A.Twist;
            A.Pose(Clock);
        }
    }
    UE_LOG(LogTemp,Display,TEXT("TJ :: route %.2f m. Obstacles %d. Lights %d. Garden %d."),Road.L,Obstacles.Num(),Lamps.Num(),int(Extended));
}

void FTehran::MorePeople(){
    if(!OtherRoad.Long()||Flag(TEXT("TJFitting"))||Flag(TEXT("TJCast"))||bBare)return;
    Swap(Road,OtherRoad);
    ExtraFirst=People.Num();
    FRandomStream Dice(35806145);
    int Counter=0;
    auto Add=[&](double S,double Lane,double Yaw)->FNeighbor&{
        const int Pick=(Counter*7+(Counter/12)*2)%12;
        auto& A=Person(FString::Printf(TEXT("Local%02d"),Pick),S,Lane,Yaw,0,Dice.FRandRange(.934f,1.059f));
        ++Counter;
        const FLinearColor Color=FLinearColor::MakeFromHSV8(uint8(Dice.RandRange(0,254)),uint8(Dice.RandRange(38,153)),uint8(Dice.RandRange(65,167)));
        const float Tint[]={Color.R,Color.G,Color.B,Dice.FRandRange(.169f,.69f)};
        A.Body->SetCustomPrimitiveDataFloatArray(12,MakeArrayView(Tint));
        A.Phase=Dice.FRand();return A;
    };
    for(double S=557.;S<549.+Road.Extra;S+=67.7){
        if(Road.Survey){
            // All 58.4 m of the pedestrian's path must fit on a connected
            // sidewalk. The ramp and the grade crossing interrupt both.
            if((S>2303.&&S<3452.)||(S>10595.&&S<10694.))continue;
            if(FMath::Abs(S-Road.Vanak)<168.)continue;
            if(S>1420.&&S<Road.Museum-748.&&FMath::Abs(S-Road.ParkwayNorth)>200.&&
               FMath::Abs(S-Road.ParkwaySouth)>220.&&int32(S/67.7)%3!=0)continue;
        }
        const int Number=FMath::Abs(S-Road.Museum)<122.?4:2;
        for(int I=0;I<Number;I++){
            const bool Out=(I%2)==1;
            const double Lane=(Out?8.488:7.268)+Dice.FRandRange(-.137f,.137f);
            auto& A=Add(S+(I+.193)*59./Number,Lane,Out?0.:180.);
            A.Speed=Dice.FRandRange(.961f,1.51f);
            A.From=S;A.To=S+58.4;A.Dir=Out?1.:-1.;A.Walk=1.;
        }
    }
    if(!Flag(TEXT("TJWalkCheck"))){
        auto Loop=ReadWalk(TEXT("FerdowsTour"));
        if(Loop.Num()>=5){
            for(int I=0;I<15;++I){
                int Station=I*(Loop.Num()-1)/15;
                auto Position=Loop[Station];
                auto Site=Road.Project(Position,0,Road.L*.5);
                auto& A=Add(Site.X,Site.Y,0.);
                A.P=Position;A.P.Z+=.009;
                A.Stroll=Loop;A.StrollNext=Station+1;
                A.Yaw=A.FollowYaw=(Loop[A.StrollNext]-Position).Rotation().Yaw;
                A.Speed=A.Pace=Dice.FRandRange(.91f,1.28f);A.Walk=1.;
                A.RestAfter=Dice.FRandRange(7.5f,31.f);
            }
        }
    }
    TArray<FString> V;
    for(auto& Row:Rows(TEXT("Orchard.residents"))){
        if(Row.ParseIntoArrayWS(V)!=4)continue;
        auto Val=[&](int I){return FCString::Atod(*V[I]);};
        auto P=FVector(Val(0),Val(1),Val(2)+.006);
        auto Site=Road.Project(P,0.,Road.L*.5);
        auto& A=Add(Site.X,Site.Y,Val(3)-Road.Yaw(Site.X));
        A.P=P;A.Yaw=Val(3);
    }
    ExtraLast=People.Num();
    for(int I=ExtraFirst;I<ExtraLast;I++)People[I].Show(false);
    Swap(Road,OtherRoad);
}

void FTehran::CheckBoulevard(){
    Demo=TEXT("ferdows");Begin(ERun::Explore);
    const double Length=Road.L;
    double Drift=0.,ElevationMismatch=0.,Steepest=0.,Advance=0.,PeakSpeed=0.,Blocked=0.,Wait=0.,Impulse=0.;
    const double Start=Player.Motion.S;
    constexpr double H=1./120.;
    const double FrameStep=1./20.;
    bAuto=true;Player.bGuided=true;
    auto& M=Player.Motion;
    int Count=0;
    FString ReportText=TEXT("time\tstation\tspeed\tlateral\timpulse\theight\ttravel\n");
    for(int FrameIndex=0;FrameIndex<10800&&Road.Long()&&Advance<Length+.9;++FrameIndex){
        if(FrameIndex%100==0){
            ReportText+=FString::Printf(TEXT("%.2f\t%.2f\t%.2f\t%.3f\t%.5f\t%.3f\t%.3f\n"),Clock,M.S,M.Vel,M.D,M.StopImpulse,Road.P(M.S,M.D).Z,Advance);
        }
        Player.Input={};
        Player.Input.Assist=true;
        Player.Input.Gas=Clamp01((13.5-M.Vel)*.96);
        for(int Sub=0;Sub<6;++Sub){
            const auto Before=M.Center(Road);
            const double OldS=M.S;
            SimTime+=H;
            TrafficStep(H);RoadStep(H);
            const auto After=M.Center(Road);
            const double Ds=FVector::Dist2D(After,Before);
            if(Ds>.02)Steepest=FMath::Max(Steepest,FMath::Abs(After.Z-Before.Z)/Ds);
            Drift=FMath::Max(Drift,FMath::Abs(M.D));
            PeakSpeed=FMath::Max(PeakSpeed,M.Vel);
            Advance+=Road.Delta(OldS,M.S);
            if(M.Vel<.25)Wait+=H;else Wait=0.;
            Blocked=FMath::Max(Wait,Blocked);
            Impulse=FMath::Max(Impulse,M.StopImpulse);
            Count++;
        }
        Clock+=FrameStep;
        if(Wait>12.)break;
    }
    const auto Original=M.Center(Road);
    const double S=M.S;
    for(int I=0;I<3;I++){SelectRoad(false);SelectRoad(true);}
    ElevationMismatch=FVector::Dist(Original,M.Center(Road));
    const bool OK=Road.Long()&&Length>3500.&&Advance>=Length&&Drift<1.2&&Blocked<8.&&ElevationMismatch<.001&&Steepest<.106;
    auto Line=FString::Printf(TEXT("%s length %.2f substeps %d start %.1f end %.1f travel %.2f drift %.3f grade %.4f peak %.1f wait %.1f impact %.3f reload %.6f"),
        OK?TEXT("pass"):TEXT("fail"),Length,Count,Start,S,Advance,Drift,Steepest,PeakSpeed,Blocked,Impulse,ElevationMismatch);
    UE_LOG(LogTemp,Display,TEXT("TJ :: boulevard check %s"),*Line);
    FFileHelper::SaveStringToFile(ReportText+Line+TEXT("\n"),*FPaths::Combine(ShotPath,ShotName+TEXT(".tsv")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
}
