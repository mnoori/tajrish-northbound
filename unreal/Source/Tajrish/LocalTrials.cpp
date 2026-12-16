#include "Tehran.h"
#include "Local.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
using namespace TJ;
namespace {
FVector GuidePoint(const FTehran& City,double Reach){
    const auto& Path=City.Trail;
    FVector Next=City.Player.Foot;
    for(auto& A:Path){
        Next=A.P;
        if(FVector::Dist2D(City.Player.Foot,Next)>Reach)break;
    }
    return Next;
}
}
void FTehran::TalkTest(){
    if(!bTesting||!StreetTalk)return;
    auto& P=Player;
    if(Flag(TEXT("TJPaths"))){
        FString Sheet=TEXT("from\tto\tstatus\tinitial_m\twalked_m\tleft_m\tx\ty\tz\tnextX\tnextY\tstart_ms\tseconds\n");
        const auto Path=FPaths::Combine(ShotPath,ShotName+TEXT(".guide.tsv"));
        const bool Live=Flag(TEXT("TJLiveWalk"));
        const int OnlyFrom=int(Number(TEXT("TJOrigin="),-1)),OnlyTo=int(Number(TEXT("TJDest="),-1));
        int Passed=0,Total=0;
        for(int A=0;A<Places.Num();++A)for(int B=0;B<Places.Num();++B){
            if(A==B||Places[A].Drive||Places[B].Drive||Places[A].Sheet!=Places[B].Sheet)continue;
            if((OnlyFrom>=0&&OnlyFrom!=A)||(OnlyTo>=0&&OnlyTo!=B))continue;
            Begin(ERun::Explore);
            if(!Live)for(auto& N:People)if(N.Role==0)N.bHidden=true;
            Travel(A);
            if(!Live){ClearTraffic();SideTraffic.Reset();}
            const double Start=FPlatformTime::Seconds();
            BeginDirection(B);
            const double Timing=1.e3*(FPlatformTime::Seconds()-Start);
            const double Original=Remaining;
            double Travelled=0.,Stuck=0.,Elapsed=0.;
            FVector Next=P.Foot,After=P.Foot;
            double Flat=0.;
            for(int J=0;J<4400&&P.bOnFoot&&Compass>=0&&!Trail.IsEmpty();++J){
                constexpr double Dt=1./120.;
                Next=GuidePoint(*this,.739);
                const auto Before=P.Foot;
                FVector Dir=Next-Before;
                if(Stuck>.44){
                    const double Sgn=FMath::Sin(Stuck*4.53)>.0?1.:-1.;
                    Dir+=Right(Dir.Rotation().Yaw)*(.436*Sgn);
                }
                P.Yaw=Dir.Rotation().Yaw;P.Input={};P.Input.Gas=1.;
                for(int Sub=0;Sub<6;Sub++){
                    if(Live){SimTime+=Dt;TrafficStep(Dt);}
                    OnFoot(Dt);
                }
                Elapsed+=.05;Clock+=.05;
                if(Live)Neighbors(.05);
                const double Dist=FVector::Dist2D(P.Foot,Before);
                Travelled+=Dist;
                Stuck=Dist<.033?Stuck+.05:0.;
                Flat+=.05;
                if(FVector::DistSquared2D(P.Foot,After)>1.061){After=P.Foot;Flat=0.;}
                if(Flat>4.2||Stuck>2.96)break;
                TraceDirection();
            }
            bool OK=Original>1.72&&Compass<0&&StreetTalk->Found>0.&&P.bOnFoot;
            if(!OK){
                for(const auto& Car:Traffic)if(FMath::Abs(Road.Delta(P.SD.X,Car.S))<15.)
                    UE_LOG(LogTemp,Display,TEXT("TJ :: crossing %d to %d at %.2f / %.2f car %.2f / %.2f v %.2f parked %d bus %d"),A,B,P.SD.X,P.SD.Y,Car.S,Car.Lane,Car.Speed,Car.bStatic?1:0,Car.bBus?1:0);
                for(const auto& C:People)if(!C.bHidden&&FVector::Dist2D(C.P,P.Foot)<2.3)
                    UE_LOG(LogTemp,Display,TEXT("TJ :: blocker %d to %d %s speed %.2f dist %.3f location %s"),A,B,*C.Name,C.Speed,FVector::Dist2D(C.P,P.Foot),*C.P.ToString());
            }
            Total++;if(OK)Passed++;
            const FString Row=FString::Printf(TEXT("%d\t%d\t%s\t%.2f\t%.2f\t%.2f\t%.2f\t%.2f\t%.3f\t%.2f\t%.2f\t%.4f\t%.2f\n"),
                A,B,OK?TEXT("pass"):TEXT("FAIL"),Original,Travelled,Remaining,P.Foot.X,P.Foot.Y,P.Foot.Z,Next.X,Next.Y,Timing,Elapsed);
            Sheet+=Row;
            FFileHelper::SaveStringToFile(Sheet,*Path,FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
            UE_LOG(LogTemp,Display,TEXT("TJ :: guide %s"),*Row);
        }
        UE_LOG(LogTemp,Display,TEXT("TJ :: field walks %d / %d"),Passed,Total);
        return;
    }
    const int32 At=int32(Number(TEXT("TJAt="),65.));
    auto Tap=[&](FKey K){Menu.Pressed.Add(K);};
    auto& T=*StreetTalk;
    if(Frame==At){
        int Id=int32(Number(TEXT("TJOrigin="),3.));
        int Member=int32(Number(TEXT("TJModel="),-1.));
        bool Scripted=Flag(TEXT("TJFollowGuide"));
        const bool Guest=Flag(TEXT("TJGuest"));
        if(Guest)Id=9;
        Travel(Id);
        if(Flag(TEXT("TJFa")))Pref.Language=1;
        if(Scripted){BeginDirection(int32(Number(TEXT("TJDest="),4.)));return;}
        double Best=1.e8;
        FVector AtFeet=P.Foot;double Yaw=P.Yaw,Pitch=P.Pitch;
        for(const auto& N:People){
            if(N.Role!=0||N.bFrozen||N.bHidden||Guest)continue;
            if(Member>=0&&Member!=FCString::Atoi(*N.Name.Right(2)))continue;
            const int32 Stall=int32(Number(TEXT("TJStall="),-1));
            const FVector Marker=Stall==0?FVector(-38.645536,-33.996634,.761721):FVector(-35.931124,-32.663775,.713637);
            const bool Host=Id==12&&Member==5;
            if(Host&&FVector::Dist2D(N.P,FVector(-63.613293,76.990493,0.))>.39)continue;
            const auto Delta=FVector::Dist(N.P,Stall<0?P.Foot:Marker);
            if(Stall>=0&&Delta>.25)continue;
            if(Delta>(Member>=0?130.:25.))continue;
            for(double Y:{0.,48.,-48.,94.,-94.,154.,-154.,180.}){
                FVector Approach=N.P+Forward(N.Yaw+Y)*(Stall>=0?2.228:1.679);
                if(Host)Approach=N.P+Forward(N.Yaw+Y)*2.361;
                if(Stall==0)Approach=N.P+Forward(86.65+Y)*2.222;
                if(!Walkable(Approach,N.S))continue;
                double Z;
                const auto SD=GroundNear(Approach,N.S);
                if(Bridge.Project(Approach,Z)!=FBridge::EFloor::Deck&&(SD.Y<10.05||!Sidewalk(FVector2D(Approach),Z)))Z=Ground(SD.X,SD.Y);
                if(FMath::Abs(N.P.Z-Z)>.344)continue;
                Approach.Z=Z;
                if(T.District(Id).Locate(Approach)<0)continue;
                const double Cost=Delta+FMath::Abs(Y)*.039+(N.Speed>.1?16.:0.);
                if(Cost>=Best)continue;
                Best=Cost;AtFeet=Approach;
                auto Look=(N.P+FVector(.0,.0,1.471*N.Size)-Approach-FVector(0,0,P.FootHeight)).Rotation();
                Yaw=Look.Yaw;Pitch=Look.Pitch;
            }
        }
        P.Foot=AtFeet;P.SD=GroundNear(AtFeet,P.SD.X);P.Yaw=Yaw;P.Pitch=Pitch;
        P.bCameraSeed=true;P.FootVel=FVector::ZeroVector;EntryLock=.031;
        UE_LOG(LogTemp,Display,TEXT("TJ :: approach %d %.2f feet %s"),Id,Best,*P.Foot.ToString());
    }
    if(Flag(TEXT("TJGuest"))){
        // Come in from the square. The test uses ordinary WASD, on-foot
        // physics, input lockout, focus detection and conversation controls.
        if(Frame<=At)return;
        const auto Local=Shop.Local(P.Foot);
        const int32 K=Frame-At;
        FVector Target=Shop.Spot(-4.397,.12,1.62);
        if(K<135&&Local.X>-4.31)Menu.Held.Add(EKeys::W);
        else Target=Shop.Counter+FVector(0.,0.,1.55);
        if(K>360){
            Target=Shop.Spot(-3.775,1.825,.853);
            if(K<367)Menu.Held.Add(EKeys::S);
            if(K>=401&&K<439&&FVector::Dist2D(P.Foot,Target)>1.41)
                Menu.Held.Add(EKeys::W);
        }
        const auto Gaze=(Target-P.Foot-FVector(0.,0.,P.FootHeight)).Rotation();
        P.Yaw+=FMath::Clamp(FRotator::NormalizeAxis(Gaze.Yaw-P.Yaw)*.178,-4.5,4.5);
        P.Pitch=FMath::Lerp(P.Pitch,Gaze.Pitch,.139);
        if(K==136)Tap(EKeys::F);
        if(K==449||K==656)Tap(EKeys::F);
        if(K>=511&&K<=569&&Tea.Sitting)Tea.Pitch+=.442;
        if(K==585&&Tea.Sitting)Tap(EKeys::T);
        if(K==451||K==502||K==650||K==699)
            UE_LOG(LogTemp,Display,TEXT("TJ :: tea %d %d %.3f"),K,Tea.Sitting,Tea.Depth);
        if(K==135||K==244||K==380||K==419)
            UE_LOG(LogTemp,Display,TEXT("TJ :: guest %d local %s open %.1f voice %d clerk %d course %d"),K,*Local.ToString(),Shop.OpenAngle(),T.Active(),Shop.Baker,Shop.Treat);
    }else if(Frame==At+5&&!Flag(TEXT("TJFollowGuide")))Tap(EKeys::F);
    if(T.CanAnswer()&&T.Scene.Wait>Number(TEXT("TJDelay="),1.22)){
        int32 Which=int32(Number(TEXT("TJOption="),0));
        if(Flag(TEXT("TJMemory"))&&T.Scene.Choices.Contains(-1))Which=T.Scene.Choices.IndexOfByKey(-1);
        if(Flag(TEXT("TJPad")))Tap(Which==0?EKeys::Gamepad_LeftShoulder:Which==1?EKeys::Gamepad_RightShoulder:EKeys::Gamepad_FaceButton_Bottom);
        else Tap(Which==0?EKeys::One:Which==1?EKeys::Two:EKeys::Three);
    }
    const int32 MapAt=int32(Number(TEXT("TJAtlas="),-150));
    if(Frame==MapAt||Frame==MapAt+92)Tap(EKeys::M);
    if(Compass>=0&&!T.Active()&&!Trail.IsEmpty()&&Menu.Page==EPage::Hidden&&T.Open>.24){
        const auto To=GuidePoint(*this,.908)-P.Foot;
        const double Difference=FRotator::NormalizeAxis(To.Rotation().Yaw-P.Yaw);
        P.Yaw+=FMath::Clamp(Difference,-4.33,4.33);
        P.Pitch=FMath::Lerp(P.Pitch,-7.8,.106);
        if(FMath::Abs(Difference)<36.)Menu.Held.Add(EKeys::W);
    }
}
