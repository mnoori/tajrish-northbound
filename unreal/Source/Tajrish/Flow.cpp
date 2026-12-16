#include "Tehran.h"
#include "MotorCourt.h"
#include "Transit.h"
using namespace TJ;

namespace
{
    constexpr double HalfLength=2.21;
    constexpr double HalfWidth=.92;
    static double GapSpeed(double Gap,double Leader,double Decel){
        return FMath::Sqrt(FMath::Max(0.,Leader*Leader+2.*Decel*FMath::Max(0.,Gap)));
    }
    // Stations wrap around the complete drive. Group by station only for the
    // lane planner. Vehicles crossing the same world point can be kilometres
    // apart here and still need separate junction and collision checks.
    struct FTrafficWindow {
        TArray<int32,TInlineAllocator<576>> First,Next;
        TArray<int32,TInlineAllocator<32>> Hits;
        double Scale=0.,Back=24.,ForwardRange=71.;
        int32 Bucket(int32 I)const{
            const int32 N=First.Num();
            if(I>=0&&I<N)return I;
            I%=N;
            return I<0?I+N:I;
        }
        void Build(const TArray<FTrafficAgent>& Cars,double Length,double Dt){
            const int32 Count=FMath::Max(1,FMath::FloorToInt32(Length/24.));
            Scale=Count/FMath::Max(.001,Length);
            First.Init(INDEX_NONE,Count);
            Next.SetNumUninitialized(Cars.Num());
            double Fastest=18.;
            for(int32 I=Cars.Num()-1;I>=0;--I){
                const auto& A=Cars[I];
                const int32 K=Bucket(FMath::FloorToInt32(A.S*Scale));
                Next[I]=First[K];First[K]=I;
                Fastest=FMath::Max(Fastest,FMath::Abs(A.Speed));
            }
            // Earlier cars in the iteration may have moved since Build.
            // Include one entire tick at the tightest permitted bend.
            const double Travel=Fastest*Dt/.35+.001;
            Back=FMath::Max(24.,7.+.78*Fastest+Travel);
            ForwardRange=FMath::Max(71.,70.+Travel);
        }
        void Find(double S){
            Hits.Reset();
            const int32 Low=FMath::FloorToInt32((S-Back)*Scale);
            const int32 High=FMath::Min(Low+First.Num()-1,FMath::FloorToInt32((S+ForwardRange)*Scale));
            for(int32 K=Low;K<=High;++K)
                for(int32 I=First[Bucket(K)];I!=INDEX_NONE;I=Next[I])Hits.Add(I);
            // Preserve original tie breaks and the moving/parked boundary.
            Hits.Sort();
        }
    };
}
void FTehran::ClearTraffic(){
    if(Street.Initialized)Street.Clear(*this);
    MotorCourt::End(*this);
    Transit.Reset();
    for(auto& A:Traffic){
        if(A.Parked){
            if(A.bBus){
                TArray<USceneComponent*> Children;
                A.Parked->GetChildrenComponents(true,Children);
                for(auto* C:Children)C->DestroyComponent();
            }
            A.Parked->DestroyComponent();
        }
        if(A.Car.Root){
            TArray<USceneComponent*> Children;
            A.Car.Root->GetChildrenComponents(true,Children);
            for(auto* C:Children)C->DestroyComponent();
            A.Car.Root->DestroyComponent();
        }
    }
    Traffic.Reset();
}
void FTehran::TrafficInit(){
    if(bBare||Flag(TEXT("TJNoTraffic")))return;
    FRandomStream Rng(14052017);
    const TCHAR* Names[]={TEXT("Aftab"),TEXT("Pearl"),TEXT("Dena"),TEXT("Cedar"),TEXT("Citrus"),TEXT("SkyBlue"),TEXT("Oxblood"),TEXT("Slate"),TEXT("Barbar")};
    const TCHAR* Bikes[]={TEXT("Peyk"),TEXT("Sadaf"),TEXT("Karaj"),TEXT("Anar"),TEXT("Simin"),TEXT("Sabz")};
    auto AddBike=[&](double S,double Lane,int Key,double Target,bool Parked,double Angle){
        const bool Small=Key%2==1;
        const FString Id=Bikes[Key];
        FTrafficAgent& A=Traffic.AddDefaulted_GetRef();
        A.bCycle=true;
        A.bStatic=Parked;
        A.S=Road.Wrap(S);A.Lane=A.Home=Lane;A.Target=Target;
        A.Offset=Angle;
        A.Length=Small?1.835:1.998;
        A.Speed=FMath::Min(8.,Target*.8);
        if(Road.Survey)A.Speed=FMath::Min(A.Speed,FParkwaySignals{}.Limit(A.S,0.,A.Speed));
        if(Parked){
            auto R=Road.Pose(S,Lane);R.Yaw+=Angle;
            const auto Wheel=Small?Roadbed::FAxles{.61,.021,.233,0.}:Roadbed::FAxles{.647,.019,.298,0.};
            const auto Bed=Roadbed::Fit(Roadbed::Circuit(Road.Long(),Road.Survey),Road.P(S,Lane),R,Wheel);
            A.Parked=Object(Id+TEXT("Still"),Bed.ForParking(Wheel),Bed.Orientation);
            A.Parked->SetCullDistance(9160.f);
        }else{
            A.Car.TwoWheels(*this,Id,Small,!Flag(TEXT("TJFramesOnly")));
            A.Car.Pose(Road.P(S,Lane),Road.Pose(S,Lane),.0,.0,Roadbed::Circuit(Road.Long(),Road.Survey));
        }
    };
    if(Flag(TEXT("TJTwo"))){
        for(int I=0;I<4;++I)AddBike(56.+I*10.,0.,I,.0,false,.0);
        for(int I=0;I<6;++I)AddBike(96.+I*6.,0.,I,.0,true,0.);
        for(int I=0;I<3;++I)AddBike(135.+I*1.45,3.59,I+2,0.,true,46.+3.*I);
        return;
    }
    // Keep the random stream that selects shops' parked neighbours and
    // the initial gaps between vehicles identical across the fleet.
    int32 InMotion=0,BayIndex=0;
    auto Add=[&](double S,double Lane,int Id,double Target,bool Static,bool Taxi=false){
        if(!Taxi&&!Flag(TEXT("TJLot"))&&!Flag(TEXT("TJNoBikes"))){
            if(!Static&&Id!=8&&S>75.){
                const int32 N=InMotion++;
                if(N%5==0){AddBike(S,Lane,(N/5)%4,Target,false,0.);return;}
            }
            if(Static&&Id!=8){
                const int32 N=BayIndex++;
                if(N%7==1){
                    const double Angle=Rng.FRandRange(-1.05f,1.05f);
                    const int32 K=(N/7)%6;
                    AddBike(S-1.02,3.47,K,0.,true,41.+Angle*4.);
                    AddBike(S+.94,3.48,(K+3)%6,0.,true,47.+Angle*6.);
                    return;
                }
            }
        }
        FTrafficAgent& A=Traffic.AddDefaulted_GetRef();
        A.bCompact=Id==1||Id==5||Id==6;
        A.bTaxi=Taxi;
        A.Length=Id==8?4.69:A.bCompact?3.9:4.48;
        A.S=Road.Wrap(S);A.Lane=A.Home=Lane;A.Target=Target;A.bStatic=Static;
        A.Speed=Taxi?0.:FMath::Min(8.,Target*.8);
        if(Road.Survey)A.Speed=FMath::Min(A.Speed,FParkwaySignals{}.Limit(A.S,0.,A.Speed));
        if(Static){
            auto R=Road.Pose(S,Lane);A.Offset=Rng.FRandRange(-1.05f,1.05f);R.Yaw+=A.Offset;
            const auto Car=Roadbed::FAxles::Model(A.bCompact,Id==8);
            const auto Rest=Roadbed::Fit(Roadbed::Circuit(Road.Long(),Road.Survey),Road.P(S,Lane),R,Car);
            A.Parked=Object(Names[Id],Rest.ForParking(Car),Rest.Orientation);
            A.Parked->SetCullDistance(15100.f);
        }else{
            A.Car.Assemble(*this,Names[Id],A.bCompact,Taxi);
            A.Car.Pose(Road.P(S,Lane),Road.Pose(S,Lane),0.,0.,Roadbed::Circuit(Road.Long(),Road.Survey));
        }
    };
    if(Flag(TEXT("TJLot"))){
        for(int32 J=0;J<8;J++)Add(53.+10.*J,.0,J,.0,false,J==0);
        Add(134.,0.,8,0.,false);
        Add(118.,3.46,2,0.,true);
        return;
    }
    if(Story.Sprint())return;
    MotorCourt::Start(*this);
    // Two through lanes. The outer lane becomes parking between access bridges.
    Add(Player.Motion.S+13.8,-.10,0,12.9,false,true);
    Add(35.,-2.93,1,10.25,false);
    Add(51.,-2.93,8,8.95,false);
    for(double S=93.;S<Road.L-15;S+=Rng.FRandRange(49.f,91.f)){
        int Id=Rng.RandRange(1,8);
        if(Id==8&&S<390.)Id=2;
        if(Street.IsActive(*this)&&FMath::Abs(Road.Delta(S,Player.Motion.S))<14.)continue;
        if(Road.Survey&&FParkwaySignals::Reserve(S))continue;
        Add(S,-2.94,Id,Rng.FRandRange(9.f,13.8f),false);
    }
    // Sparse moving cars in the middle lane. Keep the first scene clear.
    for(double S=275.;S<Road.L-49;S+=Rng.FRandRange(127.f,174.f)){
        if(Road.Survey&&FParkwaySignals::Reserve(S))continue;
        if(FMath::Abs(Road.Delta(S,Player.Motion.S))<24)continue;
        Add(S,.13,Rng.RandRange(1,7),Rng.FRandRange(10.2f,14.35f),false);
    }
    if(!Road.Survey)FTransit::Start(*this);
    const double Spots[]={28,35.7,44.2,65.,72.,98.,110.,117.,133.,148.,202.,224.,229.9,238.1,249.,264.,285.,298.,324.,337.,354.,376.,381.9,406.,428.,453.,463.,490.,
        607.,615.,640.,646.,682.,695.,718.,754.,798.,807.,812.9,828.,849.,869.,899.,905.,939.,948.,976.,1000.,1024.,1040.,1137.,1199.,1222.,1250.};
    for(double Old:Spots){
        const double S=Road.At(Old);
        if(FMath::Abs(Road.Delta(S,Player.Motion.S))<7)continue;
        if(Transit&&Transit->Reserved(*this,S))continue;
        int32 Id=Rng.RandRange(1,7);
        if(Rng.FRand()<.43f)Id=Rng.RandRange(1,2);
        if(Old==148.||Old==428.||Old==754.||Old==1137.)Id=8;
        if(S<50.)Id=S<30?1:S<39?7:2;
        Add(S,Rng.FRandRange(3.34f,3.63f),Id,0.,true);
    }
    // The two BRT berths are upstream of the inspection point and clear of the crossings.
    if(Road.Long()){
        for(const FString& Row:Rows(Road.Survey?TEXT("Corridor/Bays.tsv"):TEXT("Bays.tsv"))){
            const double At=FCString::Atod(*Row);
            if(Transit&&Transit->Reserved(*this,At))continue;
            if(At<545.||At>Road.At(541.1)||FMath::Abs(Road.Delta(At,Player.Motion.S))<8.)continue;
            const int32 Id=Rng.FRand()<.082f?8:Rng.RandRange(1,7);
            Add(At,Rng.FRandRange(3.33f,3.61f),Id,0.,true);
        }
    }
    if(Transit)return;
    for(double Old:{1084.14,1107.5}){
        const double S=Road.At(Old);
        if(FMath::Abs(Road.Delta(S,Player.Motion.S))<9.5)continue;
        auto& B=Traffic.AddDefaulted_GetRef();
        B.bStatic=B.bBus=true;B.Length=11.96;
        B.S=S;B.Home=B.Lane=3.29;
        B.Parked=Object(Old<1090.?TEXT("ShemiBus"):TEXT("ShahrBus"),Road.P(S,B.Lane,.01),Road.Pose(S,B.Lane));
        B.Parked->SetCullDistance(24600.f);
    }
}
void FTehran::ResetTaxi(){
    if(Traffic.IsEmpty())return;
    auto& T=Traffic[0];
    T.S=Road.Wrap(Player.Motion.S+13.8);T.Speed=0.;T.Lane=T.Home=-.10;T.Distance=0.;
    TaxiClock=0.;
}
void FTehran::TrafficStep(double Dt){
    MotorCourt::Step(*this,Dt);
    if(Traffic.IsEmpty())return;
    auto& M=Player.Motion;
    TrafficPause=FMath::Max(.0,TrafficPause-Dt);
    TaxiClock+=Dt;
    if(Flag(TEXT("TJLot"))||Flag(TEXT("TJTwo")))return;
    if(Transit)Transit->Step(*this,Dt);
    if(Road.Survey){
        Parkway.Reset();
        Parkway.Occupy(M.S);
        for(const auto& Car:Traffic){
            if(!Car.bStatic||Car.Loose)Parkway.Occupy(Car.S);
        }
        Parkway.Sequence(TaxiClock);
    }
    FTrafficWindow Window;
    Window.Build(Traffic,Road.L,Dt);
    for(auto& A:Traffic){
        if(A.bStatic)break;
        if(A.bBus||A.Loose)continue;
        Window.Find(A.S);
        auto Row=Road.Sample(A.S);
        double Target=A.Target;
        double Plan=FMath::Max(-Row.Inside+1.18,A.Home);
        if(A.bTaxi&&bChase){
            double Ahead=Road.Delta(M.S,A.S);
            // The driver keeps contact during the investigation. No teleporting to the next waypoint.
            Target=FMath::Clamp(M.Vel+1.05*(ChaseTarget-Ahead),0.,17.4);
            if(M.Trip<.8&&FMath::Abs(M.Vel)<.38)Target=0.;
            if(bTaxiPark)Target=.0;
        }
        // An incident occupies real space. Signal and choose an adjacent
        // lane if the person arriving from behind can safely leave a gap.
        // Keep queued cars in their lanes while right of way is reserved.
        if(Street.Initialized&&A.Speed<8.6&&(!Road.Survey||FParkwaySignals::Approach(A.S)<0)){
            const double GapToDriver=Road.Ahead(A.S,M.S);
            const bool Waits=GapToDriver<20.&&FMath::Abs(M.D-A.Home)<1.93&&
                (Player.bOnFoot||FMath::Abs(M.Vel)<.65||FMath::Abs(M.Psi)>1.);
            bool Blocked=Waits;
            for(int32 Id:Window.Hits){
                const auto& O=Traffic[Id];
                if(!O.Loose)continue;
                const double Dist=Road.Delta(A.S,O.S);
                if(Dist>-6.&&Dist<23.&&FMath::Abs(O.Lane-A.Home)<2.24)Blocked=true;
            }
            // Keep clear until the rear wheels have passed.
            if(A.Headway>0.)A.Headway=FMath::Max(.0,A.Headway-Dt);
            if(Blocked||A.Headway>0.){
                double Side=A.Home< -1.2?.075:-2.78;
                bool Clear=Side>-Row.Inside+1.15&&FMath::Abs(Side-M.D)>2.06;
                if(GapToDriver>30.)Clear=Side>-Row.Inside+1.15;
                for(int32 Id:Window.Hits){
                    const auto& O=Traffic[Id];
                    if(&O==&A)continue;
                    const double Dx=Road.Delta(A.S,O.S);
                    if(Dx>-7.-O.Speed*.78&&Dx<14.&&FMath::Abs(Side-O.Lane)<2.01)Clear=false;
                }
                if(Clear){
                    Plan=Side;Target=FMath::Min(Target,7.12);
                    if(Blocked)A.Headway=2.06;
                }
            }
        }
        A.Lane=FMath::Lerp(A.Lane,Plan,Follow(Street.Initialized?1.33:3.6,Dt));
        for(int I=0;I<=5;++I){
            double X=I*4.;
            const double K=FMath::Abs(Road.K(A.S+X,A.Lane));
            Target=FMath::Min(Target,FMath::Sqrt(3.25/FMath::Max(.001,K)+2*3.8*X));
        }
        double Closest=1.e5,Leader=0.,Comfort=1.57;
        auto FollowCar=[&](double OtherS,double OtherD,double Speed,double Length,double Width){
            if(FMath::Abs(OtherD-A.Lane)>Width+A.Envelope(.94))return;
            double Gap=Road.Ahead(A.S,OtherS);
            if(Gap>70.)return;
            Gap*=FMath::Max(.5,1.-Row.K*A.Lane);
            Gap-=(A.Length+Length)*.5;
            if(Gap<Closest){Closest=Gap;Leader=Speed;}
        };
        // The adjacent carriageway has its own forward station. A
        // committed driver may pass. Others give the turning car a gap.
        if(Street.Turning()){
            const double ToOpening=Road.CrossNorth()-A.S;
            if(ToOpening>10.+A.Speed*.18+A.Speed*A.Speed/10.5&&ToOpening<66.)
                FollowCar(Road.CrossNorth()-9.,A.Lane,0.,2.6,1.);
        }
        const double Broad=M.WorldPose?FMath::Abs(FMath::Sin(M.Psi)):.0;
        FollowCar(M.S,M.D,FMath::Max(0.,M.Vel*FMath::Cos(M.Psi)),Player.Bike.Active?1.94:4.5,Player.Bike.Active?.81:.99+1.37*Broad);
        // Reserve the plaza crosswalk before the player reaches it. Cars already over
        // the stop line continue through. Others queue behind the painted approach.
        const bool Arriving=Story.Beat==EBeat::Return && M.S>FJourney::Gate-83.;
        const bool Crossing=Story.Beat==EBeat::Square && (!Player.bOnFoot||Player.SD.Y>-6.);
        if((Arriving||Crossing)&&A.Lane<-1.25&&A.S<FJourney::Gate-6.7)
            FollowCar(FJourney::Gate-5.2,A.Lane,0.,.25,1.);
        if(Player.bOnFoot&&(!Transit||!Transit->Riding())){
            const double Ahead=Road.Delta(A.S,Player.SD.X);
            // Don't trap a walker alongside a door. Yield well before reaching them.
            if(Ahead>A.Length*.52+.48)FollowCar(Player.SD.X,Player.SD.Y,0.,.87,1.16);
        }
        for(int32 Id:Window.Hits){
            const auto& B=Traffic[Id];
            if(&A==&B)continue;
            if(B.bStatic&&!Street.Initialized)break;
            if(B.bStatic&&!B.Loose)continue;
            if(B.bBus&&Transit){
                const bool Merge=Transit->Wants(*this,B,A.S,A.Lane,A.Speed);
                FollowCar(B.S,Merge?A.Lane:B.Lane,B.Speed,B.Length,1.41);
            }else FollowCar(B.S,B.Lane,B.Speed,B.Length,B.Envelope(.98));
        }
        if(Road.Survey){
            const int32 Arm=FParkwaySignals::Approach(A.S);
            if(Arm>=0&&Parkway.Limit(A.S,A.Speed,100.)<99.){
                const double Gap=FParkwaySignals::Offset(Arm,A.S)-FParkwaySignals::StopAt;
                // Reserve the stop line as a stationary leader. The
                // normal headway controller starts deceleration early.
                if(Gap+Comfort<Closest){Closest=Gap+Comfort;Leader=0.;}
                Target=Parkway.Limit(A.S,A.Speed,Target);
            }
        }
        const double Speed0=A.Speed;
        double Thrust=FMath::Clamp((Target-A.Speed)*1.61,-5.15,A.bTaxi?4.66:2.37);
        if(Closest<70.){
            double Safe=Comfort+.78*A.Speed+FMath::Max(0.,.14*A.Speed*(A.Speed-Leader));
            double Limit=GapSpeed(Closest-Comfort,Leader,3.8);
            if(Closest<Safe)Limit=FMath::Min(Limit,FMath::Max(0.,Leader+(Closest-Safe)*1.46));
            Thrust=FMath::Min(Thrust,FMath::Max(-7.6,(Limit-A.Speed)*3.25));
        }
        if(TrafficPause>0)Thrust=-6.;
        A.Speed=FMath::Clamp(A.Speed+Thrust*Dt,0.,18.);
        if(Closest<.57)A.Speed=FMath::Min(A.Speed,Leader);
        const double Meters=(A.Speed+Speed0)*.5*Dt;
        A.Distance+=Meters;
        A.S=Road.Wrap(A.S+Meters/FMath::Max(.35,1.-Row.K*A.Lane));
        A.Throttle=Thrust;
        A.BrakeGlow=FMath::Lerp(A.BrakeGlow,Thrust<-1.?1.:0.,Follow(9.,Dt));
    }
}
void FTehran::TrafficDraw(double Dt){
    if(Road.Survey){
        for(int32 I=0;I<2;++I)if(auto* Pole=Parkway.Pole[I]){
            auto* Target=Parkway.Signal[Parkway.Phase[I]];
            if(Target&&Pole->GetStaticMesh()!=Target)Pole->SetStaticMesh(Target);
        }
    }
    if(Street.Initialized)Street.DrawTraffic(*this);
    const bool TyreStudy=bTesting&&Flag(TEXT("TJLot"))&&Flag(TEXT("TJCompression"));
    MotorCourt::Draw(*this);
    if(Transit)Transit->Draw(*this,Dt);
    for(auto& A:Traffic){
        if(A.bStatic)break;
        if(A.bBus||A.Loose)continue;
        const auto P=Road.P(A.S,A.Lane,.0075);
        bool Visible=FVector::DistSquared(P,Player.bOnFoot?Player.Foot:Player.Motion.Center(Road))<FMath::Square(172.);
        if(!Views.IsEmpty())Visible=true;
        A.Car.Visible(Visible);
        if(!Visible)continue;
        const bool PairTest=A.bCycle&&bTesting&&Flag(TEXT("TJTwo"));
        const double Curve=TyreStudy?.169:PairTest?Number(TEXT("TJBend="),.0):Road.K(A.S,A.Lane);
        auto R=Road.Pose(A.S,A.Lane);
        double Roll=TyreStudy?-2.136:FMath::Clamp(-.18*A.Speed*A.Speed*Curve,-2.,2.);
        if(A.bCycle){
            // v^2 k = g tan(theta). Ease into the curve, keep the body
            // balanced on the camber and lower the left foot at rest.
            const double Speed=PairTest?Number(TEXT("TJCruise="),7.1):A.Speed;
            const double Support=Ease((1.61-Speed)/1.48);
            A.Car.Plant=FMath::Lerp(A.Car.Plant,Support,Follow(9.4,Dt));
            const double Lateral=FMath::Clamp(Speed*Speed*Curve,-3.91,3.91);
            const double Bank=FMath::Lerp(Deg(FMath::Atan2(Lateral,9.80665)),-3.1,A.Car.Plant);
            Roll=A.Car.Tilt=FMath::Lerp(A.Car.Tilt,Bank,Follow(6.7,Dt));
        }
        A.Car.Pose(P,R,Curve,A.Distance,Roadbed::Circuit(Road.Long(),Road.Survey),TyreStudy?-1.122:.13*A.Throttle,Roll);
        const double Signal=A.bTaxi&&bTaxiPark?1.:FMath::Clamp((A.Home-A.Lane)*3.6,-1.,1.);
        A.Car.Signals(Clock,(Flag(TEXT("TJLot"))||PairTest)?1.:A.BrakeGlow,Signal);
    }
}
double FTehran::CheckTraffic(double Dt){
    auto& M=Player.Motion;
    const bool Cruise=Street.Initialized&&bAuto&&Street.IsActive(*this);
    double V=32.;
    for(const auto& A:Traffic){
        double Sep=FMath::Abs(A.Lane-M.D);
        if(Cruise&&A.bBus&&Transit&&!A.bStatic&&Transit->Wants(*this,A,M.S,M.D,M.Vel))Sep=0.;
        const double Reach=Player.Bike.Active?.612+.93*FMath::Abs(FMath::Sin(Rad(M.Roll))):.94;
        if(Sep>(A.bBus?1.276:A.Envelope(.93))+Reach+(Player.Bike.Active?.8:1.60)*FMath::Abs(FMath::Sin(M.Psi)))continue;
        double Gap=Road.Delta(M.S,A.S);
        if(Gap<=0||Gap>65)continue;
        Gap*=FMath::Max(.5,1.-Road.Sample(M.S).K*M.D);
        Gap-=A.Length*.5+(Player.Bike.Active?1.02:2.28);
        double Margin=A.bStatic?.81:1.75;
        double Safe=GapSpeed(Gap-Margin,A.Speed,4.08);
        if(Cruise){
            // A fixed bumper margin shrinks to a fraction of a second
            // at speed. Allow room to follow a braking lead car. Do not
            // intervene in manual driving, including contact or skids.
            const double Speed=FMath::Max(.0,M.Vel);
            const double Closing=FMath::Max(.0,Speed-A.Speed);
            const double TimeGap=1.08+.32*Rain.RoadFilm;
            const double Space=Margin+TimeGap*Speed+.06*Closing*Closing;
            const double FollowLimit=FMath::Max(.0,A.Speed+.78*(Gap-Space));
            Safe=FMath::Min(Safe,FollowLimit);
        }
        if(Gap<Margin+.56*FMath::Abs(M.Vel))Safe=FMath::Min(Safe,FMath::Max(.0,A.Speed+(Gap-Margin)*.82));
        if(Gap<Margin&&A.bStatic){
            Player.Input.Parking=true;
            if(Player.Input.Brake>.1)Player.Input.Parking=false;
        }
        V=FMath::Min(V,Safe);
    }
    return V;
}
void FTehran::SeparateCars(double Dt){
    auto& M=Player.Motion;
    for(const auto& A:Traffic){
        double Delta=Road.Delta(M.S,A.S);
        if(FMath::Abs(Delta)>11)continue;
        double LatGap=M.D-A.Lane;
        double Width=(Player.Bike.Active?.55+.93*FMath::Abs(FMath::Sin(Rad(M.Roll))):HalfWidth)+(A.bBus?1.29:A.Envelope(.945))+
            (Player.Bike.Active?.8:1.53)*FMath::Abs(FMath::Sin(M.Psi));
        if(FMath::Abs(LatGap)>Width)continue;
        double Factor=FMath::Max(.45,1.-Road.Sample(M.S).K*M.D);
        double Long=Delta*Factor;
        double Min=(Player.Bike.Active?.948:HalfLength)+A.Length*.5+.17;
        if(FMath::Abs(Long)>=Min)continue;
        const double Move=Width-FMath::Abs(LatGap);
        if(Move<Min-FMath::Abs(Long)&&FMath::Abs(LatGap)>.37){
            M.D+=FMath::Sign(LatGap)*Move;M.GuidedD=M.D;
            M.Psi=FMath::Lerp(M.Psi,0.,Follow(23.,Dt));
        }else{
            M.S=Road.Wrap(A.S-(Long>=0.?Min:-Min)/Factor);
            M.Impact(FMath::Abs(M.Vel-A.Speed)*.05);
            if(Long>0.)M.Vel=FMath::Min(M.Vel,A.Speed);
            else M.Vel=FMath::Max(.0,M.Vel);
        }
    }
}
