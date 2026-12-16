#include "Tehran.h"
#include "Transit.h"
#include "Misc/Paths.h"
#include "Misc/FileHelper.h"
#include "UnrealClient.h"
#include "Engine/Engine.h"
using namespace TJ;
using B=EBeat;
void FTehran::Trial(float Dt){
    if(!bTesting||Demo.IsEmpty())return;
    if(Flag(TEXT("TJRouteLifetime"))){
        if((Frame==25||Frame==76||Frame==125||Frame==164)&&GEngine)GEngine->ForceGarbageCollection(true);
        if(Frame==46||Frame==146)Begin(ERun::Title);
        if(Frame==96)Begin(ERun::Explore);
        if(Frame==184)Begin(ERun::Story);
    }
    auto& U=Menu;auto& J=Story;auto& P=Player;
    auto Tap=[&](FKey Key){U.Pressed.Add(Key);};
    auto Hold=[&](FKey Key){U.Held.Add(Key);};
    if(Frame%95==0)UE_LOG(LogTemp,Display,TEXT("TJ :: clock %.1f beat %d t %.1f s %.2f d %.2f v %.1f foot %.2f %.2f goal %.1f"),Clock,int32(J.Beat),J.Time,P.Motion.S,P.Motion.D,P.Motion.Vel,P.SD.X,P.SD.Y,J.Distance);
    if(Flag(TEXT("TJJournal"))&&J.Time>.91&&LastTrial!=int32(J.Beat)&&!FScreenshotRequest::IsScreenshotRequested()){
        LastTrial=int32(J.Beat);
        FString Path=FPaths::Combine(ShotPath,ShotName+FString::Printf(TEXT("_%02d.png"),LastTrial));
        FScreenshotRequest::RequestScreenshot(Path,false,false);
    }
    const int32 Stride=int32(Number(TEXT("TJEvery="),.0));
    const int32 Start=int32(Number(TEXT("TJFrom="),1.));
    if(Stride>0&&Frame>=Start&&(Frame-Start)%Stride==0&&Frame<ShotAt&&!FScreenshotRequest::IsScreenshotRequested()){
        FString Path=FPaths::Combine(ShotPath,ShotName+FString::Printf(TEXT("_f%06d.png"),Frame));
        FScreenshotRequest::RequestScreenshot(Path,false,false);
        UE_LOG(LogTemp,Display,TEXT("TJ :: still %d %f %d %s %.2f %.2f"),Frame,Clock,int32(J.Beat),*Cast.Active.Key,Cast.Acting.X,Cast.Acting.Y);
    }
    if(Flag(TEXT("TJStreetTest"))){Street.Probe(*this);return;}
    if(Flag(TEXT("TJWeigh"))){TestMarket();return;}
    if(Flag(TEXT("TJFolio"))){CheckBook();return;}
    if(Flag(TEXT("TJViewTest"))){
        const int32 Mark=Frame-70;
        if(Mark==0){Open(EPage::Options);U.Row=U.Rows.IndexOfByKey(TEXT("detail"));}
        if(Mark==24||Mark==80||Mark==145||Mark==198)Tap(EKeys::Right);
        if(Mark==44||Mark==169)Tap(EKeys::L);
        if(Mark==244)Tap(EKeys::Escape);
        if(Mark>=0&&Mark%20==0&&Mark<245)UE_LOG(LogTemp,Display,TEXT("TJ :: view choice %d %d %d"),Mark,Pref.Quality,Pref.Language);
        return;
    }
    if(Flag(TEXT("TJHold")))return;
    if(Flag(TEXT("TJBikeStory"))&&J.Free()&&P.Bike.Active){
        const int K=Frame-int32(Number(TEXT("TJAt="),73.));
        if(K==8||K==385)Tap(EKeys::B);
        if(K>68&&K<=82)Hold(EKeys::A);
        if(K>114&&K<=128)Hold(EKeys::D);
        if(K==122||K==204||K==230)Tap(EKeys::C);
        if(K>177&&K<195)Hold(EKeys::V);
        if(K==245)Tap(EKeys::E);
        if(K>264&&K<288&&!P.bOnFoot)Hold(EKeys::SpaceBar);
        if(K>302&&K<328&&P.bOnFoot)Hold(EKeys::S);
        if(K==348)Tap(EKeys::R);
        if(K==398)Tap(EKeys::U);
        if(K==430)Tap(EKeys::T);
        if(K==451)Tap(EKeys::C);
        if(K==265||K==317||K==361||K==488||K==516){
            const bool Expected=K==317;
            const auto& V=P.Bike.Vehicle;
            const bool OK=P.bOnFoot==Expected&&V.Root&&V.bOn&&!P.Ride.bOn&&
               !P.Cabin.bOn&&V.Operator->bHiddenInGame==P.bOnFoot&&P.Bike.Stand->bHiddenInGame!=P.bOnFoot;
            const auto Line=FString::Printf(TEXT("%d\t%s\t%.3f\t%.3f\t%.3f\t%.3f\t%.3f\t%d\t%d\n"),
                K,OK?TEXT("pass"):TEXT("fail"),P.Motion.S,P.Motion.D,P.Motion.Vel,V.Tilt,V.Plant,P.Lens,int32(P.bOnFoot));
            FFileHelper::SaveStringToFile(Line,*FPaths::Combine(ShotPath,ShotName+TEXT(".bike.tsv")),
              FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM,&IFileManager::Get(),K>265?FILEWRITE_Append:0);
        }
        return;
    }
    if(Flag(TEXT("TJStormTest"))){Rain.Trial(*this);return;}
    if(Flag(TEXT("TJPostcard"))){Mail.Trial(*this);return;}
    if(Flag(TEXT("TJShuttle"))){FTransit::Trial(*this);return;}
    if(Flag(TEXT("TJTalk"))){TalkTest();return;}
    if(Flag(TEXT("TJSolar"))){TestHour();return;}
    if(Flag(TEXT("TJMapTest"))){TestChart();return;}
    if(Flag(TEXT("TJSix"))){SixTest();return;}
    if(Demo==TEXT("menu"))return;
    if(J.Main()){
        if(J.Time>1.1&&U.Page==EPage::Home&&Frame>=int32(Number(TEXT("TJReady="),0.)))Tap(EKeys::Enter);return;
    }
    if(J.Finish()){
        if(J.Time>1.75&&ShotAt>Frame+2)ShotAt=Frame+2;
        return;
    }
    if(U.Page!=EPage::Hidden)return;
    if(Flag(TEXT("TJSkip"))&&J.bMovie&&J.Time>.58)Tap(EKeys::Enter);
    if(J.Beat==B::Open){
        if(Flag(TEXT("TJAuto")))Hold(EKeys::W);
        if(Flag(TEXT("TJCruise"))&&!bAuto&&!P.bOnFoot&&J.Time>.5)Tap(EKeys::B);
        return;
    }
    if(J.Beat==B::Race)Hold(EKeys::W);
    if(J.TargetS>.0&&J.Time>.7&&!P.bOnFoot&&!bAuto)Tap(EKeys::B);
    if(J.Beat==B::Mirror&&J.bShown&&!Cast.Talking()&&J.Time>7.)Tap(EKeys::V);
    if(J.Beat==B::Fork&&J.Time>1.7)Tap(Demo==TEXT("b")?EKeys::Two:EKeys::One);
    if(J.Contact()&&J.Time>1.3&&!Cast.Talking()){
        if(!P.bOnFoot){if(EntryLock<=0)Tap(EKeys::E);}
        else{
            const FVector F=(J.Beat==B::Square?People[Cast.Laleh].P:J.Rooz)-P.Foot;
            const double Dist=F.Size2D();
            P.Yaw=F.Rotation().Yaw;P.Pitch=J.Beat==B::Square?-1.2:-12.;
            if(Dist>2.07)Hold(EKeys::W);
            if(Dist<2.31&&EntryLock<=0)Tap(EKeys::F);
        }
    }
    if(J.Beat==B::Scan&&J.Time>.5){
        for(int32 I=0;I<3;++I)if(!J.Has(I)){
            const auto R=(J.Witness[I]-Eye).Rotation();
            P.Yaw=R.Yaw;P.Pitch=R.Pitch;
            if(!Cast.Talking()&&J.Lockout<=0.&&J.Time>1.6&&J.Subject==I)Tap(EKeys::LeftMouseButton);
            break;
        }
    }
    if(J.Beat==B::Chime&&J.Series==0&&J.Notes<4&&J.Time-J.LastShot>.69){
        if(Flag(TEXT("TJMiss"))&&J.Rounds==0)Tap(EKeys::Two);
        else{
            FKey K[]={EKeys::One,EKeys::Two,EKeys::Three,EKeys::Four};Tap(K[FJourney::Altered[J.Notes]-1]);
        }
    }
    if(J.Beat==B::Download&&!Cast.Talking()&&J.Time>1.)Tap(EKeys::R);
    if((J.Beat==B::Confirm||J.Beat==B::Record)&&J.Time>1.48)Tap(EKeys::F);
}

void FTehran::Sweep(){
    const int32 N=FMath::Clamp(int32(Number(TEXT("TJRuns="),6)),1,36);
    FString Results=TEXT("pass\tstep\tmode\tchapter\tseconds\tbeat\tstation\tfootS\tfootD\tstatus\n");
    int32 Passed=0;
    for(int32 I=0;I<N;I++){
        static constexpr double Hz[]={11.49,12.,30.,17.6,21.,60.,11.24,15.,43.,29.,16.,10.};
        const float Dt=float(1./Hz[I%12]);
        Demo=I%2==0?TEXT("b"):TEXT("a");
        Pref.BookPath=Demo==TEXT("b")?2:1;
        const int32 Entry=I>=12?((I-12)/2)%6:0;
        Begin(ERun::Story,Entry);
        double Deadline=235.;
        int32 Prior=-1;
        LastTrial=0;
        for(int Step=0;Step<int32(310./Dt)&&!Story.Finish();Step++){
            ++Frame;Age+=Dt;
            Drive(Dt);
            if(Prior!=int32(Story.Beat)){
                Prior=int32(Story.Beat);
                Deadline=Clock+(Story.Beat==B::Return?140.:49.);
            }
            if(Clock>Deadline)break;
        }
        bool OK=Story.Beat==B::Ending&&Story.Path==(Demo==TEXT("b")?2:1);
        if(OK)++Passed;
        FString Row=FString::Printf(TEXT("%d\t%.6f\t%s\t%d\t%.2f\t%d\t%.2f\t%.2f\t%.2f\t%s\n"),
            I,Dt,*Demo,Entry,Clock,int32(Story.Beat),Player.Motion.S,Player.SD.X,Player.SD.Y,OK?TEXT("pass"):TEXT("fail"));
        UE_LOG(LogTemp,Display,TEXT("TJ :: sweep %s"),*Row);
        Results+=Row;
        FFileHelper::SaveStringToFile(Results,*FPaths::Combine(ShotPath,ShotName+TEXT(".tsv")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
    }
    UE_LOG(LogTemp,Display,TEXT("TJ :: sweep finished %d / %d"),Passed,N);
}
