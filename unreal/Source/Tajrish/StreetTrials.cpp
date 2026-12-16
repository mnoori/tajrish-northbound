#include "Tehran.h"
#include "Chenar.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "HAL/FileManager.h"

using namespace TJ;
namespace Cedar {
void FStreet::Probe(FTehran& C){
    auto& U=C.Menu;
    auto Hold=[&](FKey K){U.Held.Add(K);};
    auto Tap=[&](FKey K){U.Pressed.Add(K);};
    const FString Test=Option(TEXT("TJCase="),TEXT("turn"));
    const auto& M=C.Player.Motion;
    const double T=C.Clock-Number(TEXT("TJLead="),.0);
    if(T<0.){Hold(EKeys::SpaceBar);return;}
    if(Test==TEXT("sprint")){
        Hold(EKeys::W);
    }else if(Test==TEXT("practice")){
        if(T>Number(TEXT("TJDelay="),1.25))Hold(EKeys::A);
    }else if(Test==TEXT("cruise")){
        if(!C.bAuto&&Impacts==0)Tap(EKeys::B);
    }else if(Test==TEXT("uturn")||Test==TEXT("turn")){
        const double Speed=Number(TEXT("TJSpeed="),3.38);
        if(M.Vel<Speed)Hold(EKeys::W);
        if(M.Vel>Speed+.3)Hold(EKeys::S);
        const double Entry=Number(TEXT("TJLock="),727.2);
        if(!LeftHeld&&M.S>=Entry&&M.S<820.&&Swaps==0){
            LeftHeld=true;
            CarTurn=Drive.State.Yaw;
        }
        if(LeftHeld&&(Drive.State.Yaw-CarTurn)>-Rad(Number(TEXT("TJRelease="),171.)))Hold(EKeys::A);
        else if(LeftHeld)LeftHeld=false;
    }else if(Test==TEXT("reverse")){
        if(T<1.75)Hold(EKeys::S);
        else if(T<3.5)Hold(EKeys::W);
        else Hold(EKeys::SpaceBar);
    }else if(Test==TEXT("impact")){
        if(T<3.15&&Impacts==0){Hold(EKeys::W);}
        else if(T<5.2)Hold(EKeys::SpaceBar);
        else if(T<6.9)Hold(EKeys::S);
        else if(T<7.85)Hold(EKeys::SpaceBar);
        else if(RepairAt<0.)Tap(EKeys::R);
    }else if(Test==TEXT("show")){
        if(T<1.4){Hold(EKeys::SpaceBar);}
        else if(T<3.6){Hold(EKeys::W);}
        else if(T<4.6){Hold(EKeys::A);Hold(EKeys::SpaceBar);}
        else if(T<6.9)Hold(EKeys::SpaceBar);
        else if(RepairAt<0.)Tap(EKeys::R);
        else if(T<7.35&&C.Player.Lens==1)Tap(EKeys::C);
        else if(T>7.5&&T<8.25&&C.Player.Lens==2)Tap(EKeys::C);
        else if(T>8.5&&T<10.&&C.Player.Lens==0)Tap(EKeys::C);
        else if(T>10.&&T<11.&&!C.Player.bOnFoot)Tap(EKeys::E);
        else if(T>11.&&T<12.6)Hold(EKeys::W);
        else if(T>13.&&T<13.7&&C.Player.bOnFoot)Tap(EKeys::R);
        else if(T>14.&&Arrival<0.)Tap(EKeys::F2);
    }else if(Test==TEXT("tune")){
        if(C.Frame==20||C.Frame==40)Tap(EKeys::K);
        if(C.Frame==32||C.Frame==53)Tap(EKeys::Period);
        if(C.Frame==72||C.Frame==100)Tap(EKeys::N);
        if(C.Frame==132||C.Frame==206)Tap(EKeys::E);
        if(C.Frame==155)Tap(EKeys::U);
        if(C.Frame==230)Tap(EKeys::R);
    }
}
void FStreet::Trace(FTehran& C){
    if(C.Frame>C.ShotAt)return;
    const auto& M=C.Player.Motion;
    const auto& S=Drive.State;
    // Optional local traffic trace for replaying merge and queue failures.
    // The contact surface remains live, even for deliberately unsafe inputs.
    if(Flag(TEXT("TJNearby"))){
        FString Rows;
        if(C.Frame<=1)Rows=TEXT("frame\ttime\tstation\tlane\tv\tid\ts\td\tother\tgap\tlength\tbase\tbus\tparked\tloose\tcycle\timpact\n");
        for(int32 I=0;I<C.Traffic.Num();I++){
            const auto& O=C.Traffic[I];
            const double Gap=C.Road.Delta(M.S,O.S);
            if(Gap>44.||Gap< -17.)continue;
            Rows+=FString::Printf(TEXT("%d\t%.3f\t%.3f\t%.3f\t%.3f\t%d\t%.3f\t%.3f\t%.3f\t%.3f\t%.2f\t%.3f\t%d\t%d\t%d\t%d\t%d\n"),
             C.Frame,C.Clock,M.S,M.D,M.Vel,I,O.S,O.Lane,O.Speed,Gap,O.Length,O.Home,int32(O.bBus),int32(O.bStatic),int32(O.Loose),int32(O.bCycle),Impacts);
        }
        if(!Rows.IsEmpty())FFileHelper::SaveStringToFile(Rows,*FPaths::Combine(C.ShotPath,C.ShotName+TEXT(".nearby.tsv")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM,&IFileManager::Get(),C.Frame<=1?0:FILEWRITE_Append);
    }
    int32 Count=0;
    double MinGap=20.,Travel=0.,MinWall=20.;
    if(Initialized){
        const auto A=Drive.Body();
        for(const auto& O:Near){
            if(O.Id>=0)MinGap=FMath::Min(MinGap,Clearance(A,O));
            if(O.Id<=-100)MinWall=FMath::Min(MinWall,Clearance(A,O));
        }
        for(const auto& O:Others)if(O.Active){Count++;Travel+=O.Body.Velocity.Size();}
    }
    FString Record;
    if(C.Frame<=1)Record=TEXT("frame\ttime\tstation\tlane\tX\tY\tz\tyaw\tpsi\tv\tsteer\tlat\tgear\timpacts\tothers\totherSpeed\tcarGap\twallGap\tdamage\talignment\tWAE\tcrossed\ttune\tsec\tfoot\tlens\trpm\ttrip\twheelDamage\tabs\thandbrake\n");
    double Missing=.0;
    if(Initialized&&M.WorldPose){
        const auto B=Roadbed::Fit(Roadbed::Circuit(true,C.Road.Survey),S.Position,M.RoadRotation,C.Player.Ride.Axles);
        Missing=double(B.Missing);
    }
    Record+=FString::Printf(TEXT("%d\t%.4f\t%.3f\t%.4f\t%.4f\t%.4f\t%.5f\t%.2f\t%.2f\t%.3f\t%.3f\t%.3f\t%d\t%d\t%d\t%.3f\t%.4f\t%.4f\t%.3f\t%.4f\t%.0f\t%d\t%d\t%.3f\t%d\t%d\t%.2f\t%.3f\t%.4f\t%d\t%d\n"),
        C.Frame,C.Clock,M.S,M.D,S.Position.X,S.Position.Y,S.Position.Z,Deg(S.Yaw),Deg(M.Psi),M.Vel,Deg(M.Steer),M.Lat,M.Gear,Impacts,Count,Travel,MinGap,MinWall,S.Damage,Deg(S.Alignment),Missing,Swaps,TJ::RadioTrack(C),TJ::RadioTime(C),int32(C.Player.bOnFoot),C.Player.Lens,M.RPM,M.Trip,S.SteeringDamage,int32(S.ABS),int32(C.Player.Input.Parking));
    FFileHelper::SaveStringToFile(Record,*FPaths::Combine(C.ShotPath,C.ShotName+TEXT(".street.tsv")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM,&IFileManager::Get(),C.Frame<=1?0:FILEWRITE_Append);
}
}

