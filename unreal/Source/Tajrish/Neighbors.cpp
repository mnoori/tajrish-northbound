#include "Neighbors.h"
#include "Tehran.h"
#include "Local.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Tresses.h"
using namespace TJ;
namespace {
// Sample the surface in the walker's coordinates. Do not rotate the whole
// body into the grade. Only the planted ankles and the shadow use this plane.
void MatchPavement(FTehran& City,FNeighbor& A){
    if(!A.Body||!A.AO)return;
    const FVector2D P(A.P),Axis(Forward(A.Yaw)),Side(-Axis.Y,Axis.X);
    double At=0.;
    const bool Found=City.Sidewalk(P,At)&&FMath::Abs(A.P.Z-At)<.065;
    auto Gradient=[&](FVector2D V){
        const FVector2D L=P-V*.367,R=P+V*.367;
        double Down=0.,Up=0.;
        if(Found&&City.Sidewalk(L,Down)&&City.Sidewalk(R,Up)
           &&FMath::Abs(Up-At)<.034&&FMath::Abs(Down-At)<.034)
            return FMath::Clamp((Up-Down)/.734,-.064,.064);
        return (City.Road.Grade(R)-City.Road.Grade(L))/.734;
    };
    const float G[]={float(Gradient(Axis)),float(Gradient(Side))};
    // The yellow ceramic strip is 12 mm above the paving, with 7 mm
    // longitudinal ribs. Mark the strip only on the continuous Valiasr
    // walk. The bazaar, museum and garden have their own floor sections.
    const bool Kerb=A.Lane>=6.71&&A.Lane<9.68&&FVector::DistSquared(A.P,City.Road.Walk(A.S,A.Lane,.004))<.0018;
    float Distance=0.f,Bearing=0.f;
    if(Kerb){
        const auto Station=City.Road.Sample(A.S);
        FVector2D Lateral(-Station.T.Y,Station.T.X);
        double D=Lateral|(P-Station.P);
        const double Theta=FMath::Atan2(Lateral|Axis,Lateral|Side);
        Distance=float(FMath::RoundToInt(FMath::Clamp((D-6.)*2048.,1.,8191.)));
        Bearing=float(FMath::RoundToInt(Theta*(4096./UE_DOUBLE_PI))&8191);
        // Raise above the tallest surface covered by the shadow polygon.
        float Rise=FMath::Abs(D-7.933)<.78?1.79f:FMath::Abs(D-7.146)<.67?.91f:.61f;
        A.AO->SetCustomPrimitiveDataFloat(2,Rise);
    }else A.AO->SetCustomPrimitiveDataFloat(2,.35f);
    // Two exact 24-bit integers. Low 11 bits store local slopes with a
    // 1/8192 resolution. Upper bits are lateral distance and bearing.
    const auto Field=[](float Value){return FMath::Clamp(FMath::RoundToFloat(Value*8192.f+1024.f),1.f,2047.f);};
    const float Codes[]={Field(G[0])+2048.f*Bearing,Field(G[1])+2048.f*Distance};
    A.Body->SetCustomPrimitiveDataFloatArray(22,MakeArrayView(Codes));
    A.AO->SetCustomPrimitiveDataFloatArray(22,MakeArrayView(G));
}
// Smoothly spaced fixations. Most of the movement is concentrated in a short
// shift. A held fixation contains much less drift than the head carrying it.
FVector2D Glance(double Seconds,double Offset){
    const double C=(Seconds+.43*Offset)*(.887+.152*FMath::Cos(Offset*5.33));
    const double Slot=FMath::FloorToDouble(C);
    auto Sample=[&](double K){
        return FVector2D(FMath::Sin(7.384*K+Offset+1.267*FMath::Sin(K*.745+Offset)),
                         FMath::Cos(3.128*K-.273*Offset+.943*FMath::Cos(K*1.921)));
    };
    const double Change=.071+.039*FMath::Cos(.951*Slot+Offset);
    auto V=FMath::Lerp(Sample(Slot-1.),Sample(Slot),Ease((C-Slot)/Change));
    const double Dart=Ease((.134-FMath::Abs(C-Slot-.712))/.053);
    return V+FVector2D(.121*Dart+.019*FMath::Sin(5.17*C),-.077*Dart+.034*FMath::Cos(3.417*C));
}
}
void FNeighbor::Show(bool Visible){
    if(Visible==!bHidden)return;
    bHidden=!Visible;
    if(Body)Body->SetVisibility(Visible,true);
    if(AO)AO->SetVisibility(Visible);
}
void FNeighbor::Pose(double Seconds){
    if(!Body||bHidden)return;
    Body->SetWorldLocationAndRotation(P*100.,FRotator(0,Yaw,0));
    const double B=FMath::Fmod(Seconds+.726*Offset+1.127,10.53+1.871*FMath::Cos(Offset*1.284));
    auto Close=[&](double Start){
        const double T=B-Start;
        return Ease(T/.073)*Ease((.204-T)/.109);
    };
    const float Blink=float(FMath::Max(Close(.22),FMath::Max(Close(3.317+.79*FMath::Cos(Offset)),Close(7.552+.716*FMath::Sin(Offset)))));
    const float Mouth=Talk>0.?Lips.X:0.f;
    const float Joy=Role>0?float(.389+.069*FMath::Sin(Seconds*2.3+Offset)+.08*FMath::Sin(Seconds*1.483+.07*Offset)):
        float(.22+.132*FMath::Cos(Offset)+.254*FMath::Min(1.,Signal*1.5)+.086*FMath::Sin(1.365*Seconds+Offset));
    const auto Focus=Glance(Seconds,Offset);
    const float LookX=float(.368*Focus.X);
    const float LookZ=float(.195*Focus.Y);
    const float V[]={float(Phase),float(Walk),float(FMath::Sin(Seconds*1.96+Offset)),float(Gaze),float(Nod),float(Signal),Blink,Mouth,Lips.Y,Joy,LookX,LookZ};
    Body->SetCustomPrimitiveDataFloatArray(0,MakeArrayView(V));
    if(Role>0)Tresses::Update(Body,V);
    if(Role==0){
        // Handheld props are attached to the same arm pivots as the skin.
        // Vary how a person waits and which hand is occupied throughout the trip.
        const bool Reading=!Body->ComponentHasTag(TEXT("BargHost"))&&FMath::Sin(Offset*3.37)>.713&&Speed<.1;
        const bool Bags=Offset!=0.&&!Reading&&FMath::Cos(Offset*1.29)>.483;
        const float Idle=float(.61*FMath::Sin(Offset*.86)+.381*FMath::Sin(Seconds*.906+Offset));
        const float Elbow=Reading?0.f:float(.719*Ease(.75*FMath::Cos(Offset*.63+Seconds*.615)+.254)*Ease(FMath::Cos(Offset*1.37)));
        const float Actions[]={Idle,Reading?1.f:0.f,Bags?1.f:0.f,Elbow};
        Body->SetCustomPrimitiveDataFloatArray(16,MakeArrayView(Actions));
        if(Body->GetAttachChildren().Num()>0)Tresses::Update(Body,V);
    }
    if(AO){
        AO->SetCustomPrimitiveDataFloatArray(0,MakeArrayView(V,2));
        AO->SetWorldLocationAndRotation(P*100.,FRotator(0,Yaw,0));
    }
}
FNeighbor& FTehran::Person(FString ModelName,double S,double Lane,double Yaw,int32 Role,double Size){
    auto& A=People.AddDefaulted_GetRef();
    A.Name=ModelName;A.S=S;A.BaseD=A.Lane=Lane;A.P=Road.Walk(S,Lane,.004);
    A.Heading=Yaw;A.Yaw=Road.Yaw(S)+Yaw;A.Role=Role;A.Size=Size;
    A.Offset=People.Num()*2.183;
    A.Body=Object(ModelName,A.P,FRotator(0,A.Yaw,0),FVector(Size));
    A.Body->SetBoundsScale(1.4f);
    // A stable iris tint and each fitted eye height, in metres from shoe sole.
    const int32 Resident=ModelName.StartsWith(TEXT("Local"))?FCString::Atoi(*ModelName.Right(2)):-1;
    constexpr float Iris[]={.221f,.414f,.287f,.165f,.364f,.468f,.587f,.224f,.306f,.748f,.159f,.466f};
    const float Brown=Resident>=0&&Resident<12?Iris[Resident]:Role==1?.637f:.417f;
    A.Body->SetCustomPrimitiveDataFloat(21,Brown);
    if(ModelName==TEXT("Laleh")||ModelName==TEXT("Roham"))Tresses::Fit(A.Body,ModelName);
    A.Body->SetCullDistance(10200.f);
    A.AO=Object(TEXT("SoleContact"),A.P,FRotator(0,A.Yaw,0),FVector(Size),false);
    A.AO->SetCullDistance(5460.f);
    MatchPavement(*this,A);
    A.Pose(0.);
    return A;
}
void FTehran::Populate(){
    if(Flag(TEXT("TJFitting"))){
        for(int32 I=0;I<12;++I){
            auto& A=Person(FString::Printf(TEXT("Local%02d"),I),49.+I*3.,8.26,-71.,8);
            A.bFrozen=false;A.Pose(1.+I*.53);
        }
        return;
    }
    if(Flag(TEXT("TJCast"))){
        Person(TEXT("Laleh"),52.,7.95,183.,1);
        Person(TEXT("Roham"),52.,8.92,164.,2).Pose(1.7);
        auto& A=Person(TEXT("Roham"),72.,7.95,-87.,3);
        A.Phase=.71;A.Walk=1.;A.Pose(1.);
        return;
    }
    FRandomStream R(217045);
    // Keep the whole path free of doubles, even when two walkers reverse at a stop.
    struct FReservation {int32 Id,Tint;FVector At;double Reach;};
    TArray<FReservation> Pool;
    // Fixed cast around the terrace. Avoid their doubles when assigning
    // the crowds in front of the stands and along the garden path.
    const auto Covers=Rows(TEXT("Covers.tsv"));
    for(const auto& Row:Covers){
        TArray<FString> F;
        if(Row.ParseIntoArrayWS(F)==7)Pool.Add({FCString::Atoi(*F[0]),-1,FVector(FCString::Atod(*F[1]),FCString::Atod(*F[2]),FCString::Atod(*F[3])),4.7});
    }
    const auto Hosts=Rows(TEXT("Barg.residents"));
    if(Hosts.Num()){
        TArray<FString> F;
        if(Hosts[0].ParseIntoArrayWS(F)==4)Pool.Add({5,-1,FVector(FCString::Atod(*F[0]),FCString::Atod(*F[1]),FCString::Atod(*F[2])),11.});
    }
    const auto Choose=[&](FVector Here,double Range){
        int32 Pick=0;
        int32 Tint=-1;
        double High=-1000.;
        for(int32 J=0;J<12;++J){
            double Cost=174.;
            for(const auto& Used:Pool){
                if(Used.Id!=J)continue;
                const double Separation=FVector::Dist2D(Here,Used.At);
                Cost=FMath::Min(Cost,Separation-Range-Used.Reach+.171*Separation);
            }
            Cost+=R.FRandRange(-.56f,.56f);
            if(Cost>High){Pick=J;High=Cost;}
        }
        double Best=-1.;
        for(int32 T=0;T<12;++T){
            double Away=90.;
            for(const auto& Used:Pool)if(T==Used.Tint)
                Away=FMath::Min(Away,FVector::Dist2D(Here,Used.At)*(Pick==Used.Id?.041:1.));
            Away+=R.FRandRange(.0f,5.8f);
            if(Away>Best){Tint=T;Best=Away;}
        }
        Pool.Add({Pick,Tint,Here,Range});
        return Pick;
    };
    auto Dress=[&](FNeighbor& A){
        const uint32 Shades[]={0x81ACA6,0xFCDEC1,0xB6562B,0x475B89,0x526254,0xF2BD74,0x5B2347,0xE3DDD1,0x33373F,0x53908E,0x9E3F47,0xC3A997};
        const uint32 S=Shades[Pool.Last().Tint];
        auto Swatch=FLinearColor::FromSRGBColor(FColor((S>>16)&255,(S>>8)&255,S&255));
        const float Dye[]={Swatch.R,Swatch.G,Swatch.B,R.FRandRange(.16f,.84f)};
        A.Body->SetCustomPrimitiveDataFloatArray(12,MakeArrayView(Dye));
    };
    auto Local=[&](double S,double Lane,double Heading,double Scale,double Range=0.,double Median=0.)->FNeighbor&{
        int32 Pick=Choose(Road.Walk(Range>.01?Median:S,Lane),Range);
        auto& A=Person(FString::Printf(TEXT("Local%02d"),Pick),S,Lane,Heading,0,Scale);
        Dress(A);return A;
    };
    // At side streets leave a gap for turning vehicles. Sidewalk arcs end at each ramp.
    for(double Origin:{1.,15.,66.,119.,171.,225.,276.,326.,376.,428.,483.,511.,548.,576.,624.,670.,722.,779.,831.,882.,937.,998.,1080.,1121.,1219.}){
        const bool Busy=Origin<79.||Origin>1046.||(Origin>490.&&Origin<575.);
        if(Origin<=1.)continue;
        const int32 N=Busy?6:3;
        const double Span=Origin==1219.?16.:Origin==1121.?30.:Busy&&Origin>100.?33.:43.;
        for(int32 J=0;J<N;++J){
            const double Start=Origin+J*(Span/N)+R.FRandRange(0.f,2.8f);
            const double Side=J%2?1.:-1.;
            const double Lane=(J%3==2?9.27:Side>0?8.38:7.29)+R.FRandRange(-.085f,.085f);
            const bool Idle=Lane>9.||J==5;
            if(((Start>509.&&Start<558.)||FMath::Abs(Start-191.)<2.)&&Idle)continue;
            const double Size=R.FRandRange(.963f,1.036f);
            auto& A=Local(Start,Lane,Idle?(J==5?-78.:86.)+R.FRandRange(-27.f,25.f):(Side>0?0.:180.),Size,Idle?0.:Span*.53,Origin+Span*.5);
            if(!Idle){
                A.From=Origin;A.To=Origin+Span;A.Dir=Side;A.Speed=R.FRandRange(1.03f,1.48f);
                A.Phase=R.FRand();
                A.Walk=1.;
            }
        }
    }
    for(double S:{6.,12.,28.,37.,51.,59.,71.,122.,146.,219.,259.,311.,367.,426.,489.,563.,654.,718.,795.,819.,932.,1004.,1084.,1106.,1128.,1147.,1197.,1226.,1251.}){
        if(S==12.)continue;
        // Small conversations among the windows, with a clear route down the tactile pavers.
        if(S>15.&&S<1280.&&R.FRand()<.42f)continue;
        Local(S,9.26,-13.,R.FRandRange(.94f,1.045f));
        Local(S+1.32,9.13,191.,R.FRandRange(.96f,1.04f));
    }
    TArray<FString> Fields;
    for(auto& Tag:Rows(TEXT("districts.txt"))){
        if(Tag.IsEmpty()||Tag==TEXT("Civil"))continue;
        int32 ShopIndex=0;
        for(const auto& Line:Rows(Tag+TEXT(".residents"))){
            if(Line.ParseIntoArrayWS(Fields)<4)continue;
            auto Val=[&](int Index){return FCString::Atod(*Fields[Index]);};
            const FVector Here(Val(0),Val(1),Val(2)+.003);
            auto Site=Road.Project(Here,0.,Road.L*.5);
            const bool Service=Tag==TEXT("Barg")&&ShopIndex++==0;
            int32 Pick=Choose(Here,0.);
            if(Service)Pick=Pool.Last().Id=5;
            const double Size=R.FRandRange(.936f,1.047f);
            auto& A=Person(Service?FString(TEXT("Barista05")):FString::Printf(TEXT("Local%02d"),Pick),
                Site.X,Site.Y,Val(3)-Road.Yaw(Site.X),0,Service?1.041:Size);
            if(Service){
                A.Name=TEXT("Local05");
                A.Body->ComponentTags.Add(TEXT("BargHost"));
                A.Body->SetCustomPrimitiveDataFloat(21,.468f);
                Pool.Last().Tint=0;
            }
            A.P=Here;A.Pose(1.);Dress(A);
        }
    }
    MarketRoute=ReadWalk(TEXT("MarketWalk"));
    if(!Flag(TEXT("TJWalkCheck"))){
        auto Tour=[&](const FString& File,int32 Count,bool Back){
            auto Path=ReadWalk(File);
            if(Path.Num()<3)return;
            if(Back)for(int32 I=Path.Num()-2;I>=0;--I)Path.Add(FVector(Path[I]));
            TArray<double> Meter;
            double Total=0.;
            for(int32 I=0;I<Path.Num()-1;I++){
                Total+=FVector::Dist2D(Path[I],Path[I+1]);
                Meter.Add(Total);
            }
            for(int J=0;J<Count;J++){
                double Start=Total*(J+.359)/Count;
                int32 Index=0;
                while(Index+1<Meter.Num()&&Meter[Index]<Start)Index++;
                double Left=Index?Meter[Index-1]:0.;
                FVector Pos=FMath::Lerp(Path[Index],Path[Index+1],(Start-Left)/FMath::Max(.01,Meter[Index]-Left));
                Pos.Z+=.022;
                if(FVector::Dist2D(Pos,FVector(-102.,87.463,.0))<9.4)continue;
                const auto Site=Road.Project(Pos,0.,Road.L*.5);
                const int32 Pick=Choose(Pos,.78);
                auto& A=Person(FString::Printf(TEXT("Local%02d"),Pick),Site.X,Site.Y,0.,0,R.FRandRange(.941f,1.043f));
                A.P=Pos;A.Speed=R.FRandRange(.913f,1.382f);A.Walk=1.;
                A.Stroll=Path;A.StrollNext=Index+1;
                A.FollowYaw=(Path[Index+1]-Pos).Rotation().Yaw;
                A.Yaw=A.FollowYaw;A.Phase=R.FRand();A.Pace=A.Speed;
                A.RestAfter=R.FRandRange(6.f,24.f);
                Dress(A);A.Pose(0.);
            }
        };
        Tour(TEXT("BuyFruit"),8,false);
        Tour(TEXT("BuySpice"),3,false);
        Tour(TEXT("SquareWalk"),9,true);
        Tour(TEXT("ReadAndWalk"),4,false);
        Tour(TEXT("SlowWater"),5,false);
        Tour(TEXT("SouthGarden"),7,false);
    }
    UE_LOG(LogTemp,Display,TEXT("TJ :: %d pedestrians"),People.Num());
}
void FTehran::Neighbors(double Dt){
    if(Flag(TEXT("TJCast"))||Flag(TEXT("TJFitting")))return;
    auto& P=Player;
    const FVector Visitor=P.bOnFoot?P.Foot:P.Motion.Center(Road);
    for(int32 Ix=0;Ix<People.Num();++Ix){
        auto& A=People[Ix];
        if(A.bHidden||A.bFrozen)continue;
        A.Clock+=Dt;
        const double ViewRange=FVector::Dist2D(Eye,A.P);
        if(A.Role==0&&A.Clock<(ViewRange<27.?0.:ViewRange<65.?.026:ViewRange<103.?.09:.55))continue;
        const double Elapsed=A.Clock;A.Clock=0.;
        A.Talk=FMath::Max(0.,A.Talk-Elapsed);
        A.Relax=FMath::Max(0.,A.Relax-Elapsed);
        const double Dist=FVector::Dist2D(Visitor,A.P);
        const bool Addressed=StreetTalk&&StreetTalk->Watching(Ix);
        const bool Face=Addressed||A.Talk>0.||(Ix==Shop.Baker&&P.bOnFoot&&Dist<4.7&&Shop.Inside(Visitor)>.65)||(P.bOnFoot&&Dist<(A.Role>0?2.3:1.26)&&A.Role!=2&&A.Stroll.IsEmpty()&&FMath::Cos(A.Offset)>-.32);
        double Move=0.;
        if(!A.Stroll.IsEmpty())Move=Pedestrian(Ix,Elapsed,Visitor,Face);
        else if(A.Speed>0.){
            if(A.Relax<=0.&&((A.Dir>0&&A.S>=A.To)||(A.Dir<0&&A.S<=A.From))){
                A.Dir*=-1;A.Relax=1.3+1.5*FMath::Abs(FMath::Cos(A.Offset+Clock));
                A.Twist=A.Dir>0?180.:-180.;
            }
            if(A.Relax<1.)A.Heading=A.Dir>0?0.:180.;
            const double Scale=FMath::Max(.58,1.-Road.Sample(A.S).K*A.Lane);
            double Pace=(A.Relax>0.||Face)?0.:A.Speed;
            double Lane=A.BaseD;
            // Local steering and yielding. The lane on the right has priority.
            auto Watch=[&](double S,double Dst,bool Still){
                double Delta=(S-A.S)*A.Dir*Scale;
                if(Delta<-.21||Delta>2.24||FMath::Abs(Dst-A.Lane)>.78)return;
                if(Still||A.Dir<0.){
                    const double Pass=A.BaseD>7.9?7.38:8.38;
                    Lane=FMath::Lerp(Lane,Pass,Ease((2.24-Delta)/1.37));
                }
                if(FMath::Abs(Dst-A.Lane)<.55)Pace=FMath::Min(Pace,FMath::Max(0.,(Delta-.66)*2.4));
            };
            if(ViewRange<103.){
                for(int32 J=0;J<People.Num();++J){
                    const auto& B=People[J];
                    if(J==Ix||B.bHidden||FMath::Abs(B.S-A.S)>4.)continue;
                    Watch(B.S,B.Lane,B.Speed==0.||B.Relax>.0);
                }
                if(P.bOnFoot&&Dist<3.)Watch(P.SD.X,P.SD.Y,true);
            }
            // Route walkers between the inspector and the book table, or just inside the canal kerb.
            for(double Stop:{FJourney::Shop+.42,FJourney::Cafe+.33}){
                const double Gap=FMath::Abs(Stop-A.S);
                if(Gap>=5.1)continue;
                const double Intended=A.Dir>0.?(Stop<250.?9.463:9.752):6.976;
                Lane=FMath::Lerp(Lane,Intended,Ease((5.1-Gap)/3.56));
                if(!Story.Test()&&Story.Rooz.SizeSquared()>1.&&FVector::DistSquared2D(Story.Rooz,A.P)<2.21&&
                   (Stop-A.S)*A.Dir>.01&&FMath::Abs(A.Lane-8.79)<.77)
                    Pace=FMath::Min(Pace,FMath::Max(.0,(Gap-.79)*2.12));
            }
            const double dLane=Face?0.:FMath::Clamp(Lane-A.Lane,-.61*Elapsed,.61*Elapsed);
            A.Lane+=dLane;A.S+=Pace*Elapsed*A.Dir/Scale;
            A.P=Road.Walk(A.S,A.Lane,.004);
            Move=FMath::Sqrt(Pace*Pace+FMath::Square(dLane/Elapsed));
            A.Phase=FMath::Fmod(A.Phase+Move*Elapsed/(1.24*A.Size),1.);
            A.Twist=FMath::Lerp(A.Twist,Deg(FMath::Atan2(dLane*A.Dir,FMath::Max(.4,Pace)*Elapsed)),Follow(7.,Elapsed));
        }
        A.Walk=FMath::Lerp(A.Walk,Clamp01(Move/.91),Follow(14.,Elapsed));
        const double ToPlayer=(Visitor-A.P).Rotation().Yaw;
        const double IdleTurn=A.Speed<.1&&A.Role==0?4.5*FMath::Sin(.437*Clock+A.Offset)+2.9*FMath::Sin(.681*Clock+A.Offset*1.32):0.;
        // Residents turn their eyes more than their shoulders. Keeping the
        // stance at a slight angle also leaves a clear line around shopping bags.
        const double Stance=Addressed?14.5*FMath::Sin(A.Offset*2.71)+4.3*FMath::Sin(.97*Clock+A.Offset):.0;
        const double Desired=Face?ToPlayer+Stance:A.Stroll.IsEmpty()?Road.Yaw(A.S)+A.Heading+A.Twist+IdleTurn:A.FollowYaw;
        A.Yaw+=FMath::Clamp(FRotator::NormalizeAxis(Desired-A.Yaw),-195.*Elapsed,195.*Elapsed);
        const double T=Clock*1.4+A.Offset;
        const double Ambient=.136*FMath::Sin(T*.516)+.067*FMath::Cos(T*1.524);
        const double Turn=Rad(FRotator::NormalizeAxis(ToPlayer-A.Yaw));
        const double Notice=Face?1.:Ease((4.75-Dist)/2.39)*Ease((1.47-FMath::Abs(Turn))/.645)*
            Ease(.51+FMath::Cos(.671*Clock+A.Offset*1.871));
        double Look=FMath::Lerp(Ambient,FMath::Clamp(.796*Turn,-.642,.642),Notice);
        const bool Reading=A.Role==0&&FMath::Sin(A.Offset*3.37)>.713&&A.Speed<.1;
        const double Attention=Reading&&!Face?Ease((Dist-2.55)/.97)*Ease(1.059+.75*FMath::Sin(T*.44)):0.;
        Look=FMath::Lerp(Look,.297,Attention);
        double Recall=.0,Point=.0;
        if(Addressed&&Cast.Current&&Cast.Active.Person==Ix){
            const double Word=Cast.Progress();
            if(Cast.Active.Key.StartsWith(TEXT("memory")))
                Recall=Ease(Word/.28)*Ease((.84-Word)/.31);
            if(StreetTalk->Scene.Answered&&Compass>=0&&Trail.Num()>1){
                const auto& First=Trail[FMath::Min(19,Trail.Num()-1)].P;
                Point=FMath::Clamp(Rad(FRotator::NormalizeAxis((First-A.P).Rotation().Yaw-A.Yaw)),-1.,1.)*
                    Ease((Word-.149)/.23)*Ease((.82-Word)/.29);
            }
        }
        Look+=.126*Recall+.32*Point;
        A.Gaze=FMath::Lerp(A.Gaze,Look,Follow(7.,Elapsed));
        constexpr double Eyes[]={1.650,1.596,1.706,1.540,1.661,1.550,1.734,1.592,1.632,1.573,1.752,1.560};
        const int32 Model=A.Role==0&&ViewRange<9.5?FCString::Atoi(*A.Name.Right(2)):-1;
        const double Level=Model>=0&&Model<12?Eyes[Model]:A.Role==1?1.604:1.678;
        const double ToEyes=(P.bOnFoot&&ViewRange<9.5?Eye.Z:Visitor.Z+1.18)-(A.P.Z+Level*A.Size);
        const double Elevation=FMath::Atan2(ToEyes,FMath::Max(.74,Dist));
        double Tilt=FMath::Lerp(-.042,FMath::Clamp(.579*Elevation,-.277,.309),Notice);
        Tilt=FMath::Lerp(Tilt,-.423,Attention)+.041*Recall-.066*Point;
        A.Nod=FMath::Lerp(A.Nod,Tilt+.021*FMath::Sin(T*1.73)+(A.Talk>0.?.023*FMath::Sin(T*4.42):0.),Follow(10.,Elapsed));
        const double Talk=A.Talk>0.0?.48+.29*FMath::Cos(3.*T)+.15*FMath::Sin(4.*T):0.;
        A.Signal=FMath::Lerp(A.Signal,Talk+(A.Speed==0.?.38*Ease(FMath::Cos(T*.58)):0.),Follow(5.,Elapsed));
        if(ViewRange<56.||A.Role!=0)MatchPavement(*this,A);
        if(ViewRange<115.||A.Role!=0)A.Pose(Clock);
        if(ViewRange<9.5&&A.Body){
            const auto FocusTarget=Glance(Clock,A.Offset);
            const double XEye=FMath::Lerp(.373*FocusTarget.X,4.39*FMath::Clamp(Turn-A.Gaze+.219*Recall+.574*Point,-.376,.376)+.078*FocusTarget.X,Notice);
            const double ZEye=FMath::Lerp(.208*FocusTarget.Y,5.46*FMath::Clamp(Elevation-A.Nod+.087*Recall-.095*Point,-.223,.233)+.093*FocusTarget.Y,Notice);
            A.Body->SetCustomPrimitiveDataFloat(10,float(FMath::Lerp(XEye,.214+.137*FocusTarget.X,Attention)));
            A.Body->SetCustomPrimitiveDataFloat(11,float(FMath::Lerp(ZEye,-1.103+.101*FocusTarget.Y,Attention)));
        }
    }
}

double FTehran::Pedestrian(int32 Index,double Dt,const FVector& Visitor,bool Attending){
    if(Dt>.135){
        const int32 Steps=FMath::CeilToInt(Dt/.123);
        double WalkerSpeed=0.;
        for(int32 Step=0;Step<Steps;Step++)WalkerSpeed=Pedestrian(Index,Dt/Steps,Visitor,Attending);
        return WalkerSpeed;
    }
    auto& A=People[Index];
    const auto& Poly=A.Stroll;
    bool InHall=A.P.X<-119.&&A.P.Y>61.;
    auto Position=Poly[A.StrollNext];
    const FVector AxisPoint=A.P-A.Deviation;
    auto Vector=Position-AxisPoint;
    auto Heading=Vector.GetSafeNormal2D();
    double Gap=Vector.Size2D();
    // Use a bounded look-ahead to turn the shoulders into the next aisle before reaching its centre.
    int32 Next=A.StrollNext+1;
    if(Next>=Poly.Num())Next=1;
    auto After=(Poly[Next]-Position).GetSafeNormal2D();
    double Forecast=Ease(1.-Gap/.81);
    auto WalkDirection=Heading+After*(Forecast*.824);
    if(!WalkDirection.IsNearlyZero())A.FollowYaw=WalkDirection.Rotation().Yaw;
    double Goal=A.Speed*(1.-.21*Forecast);
    const FVector SideDir(-Heading.Y,Heading.X,0.);
    FVector Avoid=FVector::ZeroVector;
    // The path is a reference for longitudinal progress. Personal space is
    // solved separately, so a test against another shoulder cannot reject a
    // clear pavement cell and instantly snap the walker back to the centre.
    TArray<int32,TInlineAllocator<12>> NearIds;
    double Priority=1.e6;
    auto Steer=[&](double Desired,double Distance,double Weight){
        if(Weight>Priority)return false;
        const double Here=A.Deviation|SideDir;
        auto Place=[&](double Scale){
            const FVector Check=AxisPoint+SideDir*Scale;
            if(!Walkable(Check,A.S,&A)||!Walkable(Check+Heading*.39,A.S,&A))return false;
            if((Check-A.P).Size2D()>.52&&!Walkable(.5*(Check+A.P),A.S,&A))return false;
            const double t=Ease((2.63-Distance)/1.13);
            Avoid=SideDir*FMath::Lerp(Here,Scale,t);
            Priority=Weight;
            return true;
        };
        return Place(Desired)||Place(Desired*.796)||Place(-Desired)||Place(Desired*.548);
    };
    for(int J=0;J<People.Num();J++){
        if(J==Index)continue;
        const auto& B=People[J];
        if(B.bHidden||FMath::Abs(B.P.Z-A.P.Z)>1.24)continue;
        const auto Delta=B.P-A.P;
        const double R2=Delta.SizeSquared2D();
        if(R2>9.417)continue;
        NearIds.Add(J);
        const double X=Delta|Heading;
        if(X<-.821||X>2.64)continue;
        const double Across=(B.P-AxisPoint)|SideDir;
        const double Prox=FMath::Abs(Delta|SideDir);
        if(FMath::Abs(Across)>1.27&&Prox>.83)continue;
        const double Along=(Heading|Forward(B.Stroll.IsEmpty()?B.Yaw:B.FollowYaw));
        const bool Waiting=B.Speed<.02||B.Relax>.17||B.Talk>.01;
        const double Miss=FMath::Abs(Across);
        const double Range=FMath::Sqrt(R2);
        if(Waiting){
            if(Miss<.756){
                double Away=Across>0.?-1.:1.;
                if(FMath::Abs(A.Deviation|SideDir)>.29&&Miss<.16)Away=(A.Deviation|SideDir)<0.?-1.:1.;
                Steer(Away*(.799-.66*Miss),X,Range);
            }
            if(X>.0&&X<1.44&&Prox<.642)Goal=FMath::Min(Goal,FMath::Max(.0,(X-.632)*1.82));
        }else if(Along<-.538){
            // Opposing travellers both choose their own right. Begin before
            // contact and hold the passing line until shoulders have cleared.
            if((Miss<.851||Prox<.67)&&Across<.37){
                const double Side=FMath::Clamp(.609+Across*.385,.395,.759);
                Steer(Side,X,Range);
            }else if(Prox<.69)Steer(-.586,X,Range);
            if(X>.0&&X<1.74&&Prox<.603)Goal=FMath::Min(Goal,FMath::Max(.0,(X-.519)*(Index>J?1.19:1.64)));
        }else if(Along>.578){
            if(X>0.&&Prox<.65)Goal=FMath::Min(Goal,FMath::Max(.0,(X-.728)*1.57));
        }else{
            // Right of way at crossing paths. Slow the trailing arrival.
            const FVector V=Heading*Goal-Forward(B.FollowYaw)*B.Pace;
            const double Time=FMath::Clamp((Delta|V)/(V.SizeSquared2D()+.036),.0,2.);
            if((Delta-V*Time).SizeSquared2D()<.68*.68&&Index>J&&X>-.01)
                Goal=FMath::Min(Goal,FMath::Max(.0,(X-.761)*1.27));
            if(Range<1.07&&X>-.34&&Prox<.663)Steer(Across>.0?-.59:.59,X,Range);
        }
    }
    const bool WithPlayer=Player.bOnFoot&&FVector::DistSquared2D(A.P,Visitor)<3.4*3.4&&FMath::Abs(A.P.Z-Visitor.Z)<1.37;
    if(WithPlayer){
        const auto Offset=Visitor-A.P;
        const double X=Offset|Heading;
        const double Across=(Visitor-AxisPoint)|SideDir;
        if(X>-.82&&X<3.06&&FMath::Abs(Across)<.89){
            Steer(Across>0.?-.879:.879,X,Offset.Size2D()-.18);
            if(X>-.02&&FMath::Abs(Offset|SideDir)<.727)Goal=FMath::Min(Goal,FMath::Max(.0,(X-1.168)*1.42));
        }
    }
    if(A.RestAfter<=Clock&&A.Relax<=0.){
        A.RestAfter=Clock+18.+7.*FMath::Sin(Clock+A.Offset*2.);
        A.Relax=1.621+1.186*FMath::Cos(A.Offset+Clock);
    }
    // When two predicted paths both yield, let one pedestrian edge into
    // an actual opening. The swept clearance and ground checks below
    // still reject every step which would cross a person or obstacle.
    if(!WithPlayer&&Goal<.12&&A.Speed>.24&&!NearIds.IsEmpty()){
        const double Phase=FMath::Fmod(Clock+Index*.973,3.91);
        if(Phase<1.53)Goal=FMath::Min(A.Speed,.33);
    }
    if(Attending||A.Relax>0.)Goal=.0;
    A.Pace=FMath::Lerp(A.Pace,Goal,Follow(Goal>A.Pace?4.3:11.,Dt));
    double ToGo=Dt*A.Pace;
    const int32 PriorIndex=A.StrollNext;
    const FVector Prev=A.P;
    A.P=AxisPoint;
    for(int I=0;I<6&&ToGo>.00001;I++){
        auto Q=Poly[A.StrollNext]-A.P;
        const double Step=Q.Size2D();
        if(Step>ToGo){
            A.P+=Q.GetSafeNormal2D()*ToGo;
            break;
        }
        A.P.X=Poly[A.StrollNext].X;A.P.Y=Poly[A.StrollNext].Y;
        if(++A.StrollNext>=Poly.Num())A.StrollNext=1;
        ToGo-=Step;
    }
    auto Shift=(Avoid-A.Deviation).GetClampedToMaxSize(.942*Dt);
    auto Result=A.P+A.Deviation+Shift;
    auto Clear=[&](FVector Target){
        // Swept discs prevent two walkers exchanging sides in one frame.
        const auto U=Target-Prev;
        auto Unblocked=[&](const FVector& Other,double Radius){
            const auto D=Other-Prev;
            const double t=FMath::Clamp((D|U)/FMath::Max(U.SizeSquared2D(),1.e-9),0.,1.);
            return (D-t*U).SizeSquared2D()+1.e-9>=FMath::Min(D.SizeSquared2D(),Radius*Radius);
        };
        if(WithPlayer&&!Unblocked(Visitor,.551))return false;
        for(int32 K:NearIds)if(!Unblocked(People[K].P,.522))return false;
        return true;
    };
    if((A.Deviation.SizeSquared()>.0001||Avoid.SizeSquared()>.0001)&&!Walkable(Result,A.S,&A)){
        Result=A.P+A.Deviation.GetClampedToMaxSize(FMath::Max(.0,A.Deviation.Size()-.91*Dt));
        if(!Walkable(Result,A.S,&A))Result=A.P;
    }
    if(!Clear(Result)){
        // Wait for the gap without progressing invisibly along the route.
        A.StrollNext=PriorIndex;
        A.P=AxisPoint;
        A.Pace=0.;
        Result=Prev;
        if(!Attending&&A.Relax<=0.){
            FVector Away=FVector::ZeroVector;
            for(auto K:NearIds){
                const auto Delta=Prev-People[K].P;
                if(Delta.SizeSquared2D()<.88*.88)Away+=Delta.GetSafeNormal2D();
            }
            const double Step=Dt*.821;
            const auto Push=SideDir*((Away|SideDir)>=.0?Step:-Step);
            const FVector Moves[]={Shift,Push,-Push};
            for(const auto& N:Moves){
                const auto End=Prev+N;
                if(N.SizeSquared2D()<1.e-9||(End-A.P).SizeSquared2D()>.91*.91||!Clear(End))continue;
                if(Walkable(End,A.S,&A)){Result=End;break;}
            }
        }
    }
    A.Deviation=Result-A.P;
    A.P=Result;
    FVector Moved=(Result-Prev).GetSafeNormal2D();
    if(!Moved.IsNearlyZero()&&A.Deviation.SizeSquared()>.001)
        A.FollowYaw+=FMath::Clamp(FRotator::NormalizeAxis(Moved.Rotation().Yaw-A.FollowYaw),-26.,26.);
    double Z;
    if(Sidewalk(FVector2D(A.P),Z))A.P.Z=FMath::Lerp(A.P.Z,Z+(InHall?.022:.004),Follow(23.,Dt));
    A.Phase=FMath::Fmod(A.Phase+FVector::Dist2D(Prev,A.P)/(1.24*A.Size),1.);
    return A.Pace;
}

// Exercise the same movement code used on screen in a headless packaged game.
// Sample the pavement independently from the polygonal path, and measure the
// separation from the actual residents and obstruction boxes in the simulation.
void CheckTerraces(FTehran& W){
    struct FEntry {
        int32 Id=0;
        double Metres=0.,Stalled=0.,StallMax=0.,MaxRise=0.,MaxError=0.,Separation=10.,Clearance=10.;
        int32 Missing=0,Inside=0,Overlap=0,Count=0;
        FVector Worst=FVector::ZeroVector,Near=FVector::ZeroVector;
    };
    TArray<FEntry> Agents;
    for(int I=0;I<W.People.Num();I++){
        auto& P=W.People[I];
        if(P.Stroll.Num()<4||P.bHidden)continue;
        const auto Start=P.Stroll[0];
        if(Start.X<-185.||Start.X>-36.||Start.Y>81.||Start.Y<-25.)continue;
        auto& E=Agents.AddDefaulted_GetRef();
        E.Id=I;
    }
    W.Eye=FVector(-107.,36.,2.);
    W.Player.bOnFoot=false;
    const int Rate=20;
    constexpr double Dt=1./Rate;
    const int End=int(Number(TEXT("TJFieldTime="),352.))*Rate;
    for(int N=0;N<End;N++){
        W.Clock+=Dt;
        for(auto& E:Agents){
            auto& P=W.People[E.Id];
            P.Relax=FMath::Max(.0,P.Relax-Dt);
            const auto Old=P.P;
            W.Pedestrian(E.Id,Dt,W.Eye,false);
            E.Metres+=FVector::Dist2D(Old,P.P);
            E.Stalled=P.Pace>.083?.0:E.Stalled+Dt;
            E.StallMax=FMath::Max(E.Stalled,E.StallMax);
            if(N>3)E.MaxRise=FMath::Max(E.MaxRise,FMath::Abs(Old.Z-P.P.Z));
            if(N%3!=0)continue;
            E.Count++;
            const auto At=FVector2D(P.P);
            double Z=0.;
            if(!W.Sidewalk(At,Z))E.Missing++;
            else E.MaxError=FMath::Max(E.MaxError,FMath::Abs(Z-P.P.Z));
            for(const auto& B:W.Obstacles){
                auto D=At-B.Center;
                if(FMath::Abs(D.X)+FMath::Abs(D.Y)>2.*(B.Extent.X+B.Extent.Y+1.))continue;
                const double A=FMath::Max(.0,FMath::Abs(D|B.Axis)-B.Extent.X);
                const double C=FMath::Max(.0,FMath::Abs(D.X*B.Axis.Y-D.Y*B.Axis.X)-B.Extent.Y);
                const double Gap=FMath::Sqrt(A*A+C*C);
                if(Gap<E.Clearance){E.Clearance=Gap;E.Worst=P.P;}
                if(Gap<.24)E.Inside++;
            }
            for(const auto& Q:W.People){
                if(&P==&Q||Q.bHidden||FMath::Abs(P.P.Z-Q.P.Z)>1.16)continue;
                const double Dist2=FVector::DistSquared2D(P.P,Q.P);
                if(Dist2<E.Separation*E.Separation){E.Separation=FMath::Sqrt(Dist2);E.Near=P.P;}
                if(Dist2<.447*.447)E.Overlap++;
            }
        }
    }
    FString Text=TEXT("id\tpath\tcount\tmetres\triseMm\terrorMm\tmissing\tinside\tclearance\twallNorth\twallEast\tnpcHit\tseparation\tnpcNorth\tnpcEast\tmaxIdle\n");
    for(const auto& E:Agents){
        Text+=FString::Printf(TEXT("%d\t%d\t%d\t%.3f\t%.2f\t%.2f\t%d\t%d\t%.3f\t%.3f\t%.3f\t%d\t%.3f\t%.3f\t%.3f\t%.2f\n"),
            E.Id,W.People[E.Id].Stroll.Num(),E.Count,E.Metres,1000.*E.MaxRise,1000.*E.MaxError,E.Missing,E.Inside,
            E.Clearance,E.Worst.X,E.Worst.Y,E.Overlap,E.Separation,E.Near.X,E.Near.Y,E.StallMax);
    }
    FFileHelper::SaveStringToFile(Text,*FPaths::Combine(W.ShotPath,W.ShotName+TEXT(".agents.tsv")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
    UE_LOG(LogTemp,Display,TEXT("TJ :: %d walkers over %.1f s"),Agents.Num(),End*Dt);
}

