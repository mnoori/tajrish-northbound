#include "CedarPhysics.h"
using Cedar::FObstacle;

#include "CoreMinimal.h"

class UStaticMesh;
class UStaticMeshComponent;

// Two non-adjacent sections of the Valiasr survey share one junction at
// grade. The bridge above it is scenery. Distances here are metres and
// timing is a designed game sequence, independent of rendering or audio.
struct FParkwaySignals
{
    static constexpr double East=2380.49637;
    static constexpr double North=10672.799492;
    static constexpr double StopAt=16.6;
    static constexpr int32 Red=0,Amber=1,Green=2;
    UStaticMeshComponent* Pole[2]={nullptr,nullptr};
    UStaticMesh* Signal[3]={nullptr,nullptr,nullptr};
    int32 Phase[2]={Red,Red};
    bool Inside[2]={false,false};

    static int32 Approach(double S){
        if(S>=East-88.&&S<=East+14.)return 0;
        if(S>=North-88.&&S<=North+14.)return 1;
        return -1;
    }
    static double Offset(int32 Arm,double S){return (Arm==0?East:North)-S;}
    static bool Intersects(double S,double T){
        return (FMath::Abs(S-East)<27.&&FMath::Abs(T-North)<27.)||
               (FMath::Abs(S-North)<27.&&FMath::Abs(T-East)<27.);
    }
    static bool Reserve(double S){
        return FMath::Abs(S-East)<13.||FMath::Abs(S-North)<13.;
    }
    void Reset(){Inside[0]=Inside[1]=false;}
    void Occupy(double S){
        if(FMath::Abs(S-East)<10.8)Inside[0]=true;
        if(FMath::Abs(S-North)<10.8)Inside[1]=true;
    }
    void Sequence(double Time){
        // 18 s green, 3 s amber and 3 s all-red. Wait past the
        // intergreen if a vehicle has not yet cleared the other approach.
        double U=FMath::Fmod(Time+8.,48.);
        for(int32 I=0;I<2;++I){
            double T=U-24.*I;
            if(T<0.)T+=48.;
            Phase[I]=Inside[1-I]||T>=21.?Red:T>=18.?Amber:Green;
        }
    }
    double Limit(double S,double V,double Target) const{
        const int32 I=Approach(S);
        if(I<0||Phase[I]==Green)return Target;
        const double Gap=Offset(I,S)-StopAt;
        if(Gap< -2.1)return Target;
        // Clear when already committed at the transition to amber.
        if(Phase[I]==Amber&&V>.48&&Gap<.17*V+V*V/7.6)return Target;
        if(Gap<=.14)return 0.;
        return FMath::Min(Target,FMath::Min(Gap*.94,FMath::Sqrt(5.2*Gap)));
    }
};
struct FRide {double Layout[27]{};};
class UStaticMeshComponent;
struct FTrafficAgent
{
    bool Loose=false;
    FVector Shifted=FVector::ZeroVector;
    double Heading=0.;
    FRide Car;
    double S=0,Lane=0,Speed=0,Target=0,Length=4.4,Home=0,Distance=0,Scale=1.;
    bool bTaxi=false,bCompact=false,bStatic=false,bBus=false,bCycle=false;
    double GuideWidth(double Default) const {return bCycle?(bStatic?.49:.515):Default;}
    double Envelope(double Default) const {
        if(!bCycle)return Default;
        if(!bStatic)return .63;
        const double K=FMath::DegreesToRadians(Offset);
        return Length*.5*FMath::Abs(FMath::Sin(K))+.441*FMath::Abs(FMath::Cos(K));
    }
    UStaticMeshComponent* Parked=nullptr;
    double Throttle=0,Headway=0.,BrakeGlow=0.,Offset=0.;
};

struct FValiasr {
    struct FStation { FVector2D P,T; double K,Outside,Inside; };
    TArray<FStation> Samples;
    bool Survey=false;
    double Extra=0,L=1,Step=1,ParkwaySouth=0,ParkwayNorth=0;
    bool Long()const{return Extra>100.;}
    double At(double Old)const{return Old>541.?Old+Extra:Old;}
    double Wrap(double S) const {S=FMath::Fmod(S,L);return S<0?S+L:S;}
    double Delta(double A,double B) const {return Wrap(B-A+L*.5)-L*.5;}
    double Ahead(double A,double B) const {return Wrap(B-A);}
    double K(double S,double D=0.)const{const auto C=Sample(S).K;return C/FMath::Max(.17,1.-D*C);}
    FStation Sample(double S) const;
    void Load(std::string base){
        double dummy;
        std::ifstream marker(base+".txt");
        marker>>L;
        for(int i=1;i<8;i++)marker>>dummy;
        marker>>Extra>>dummy;
        if(marker>>dummy>>ParkwaySouth>>ParkwayNorth)Survey=true;
        std::ifstream table(base+".tsv");
        FStation r;
        while(table>>dummy>>r.P.X>>r.P.Y>>r.K>>r.Outside>>r.Inside)Samples.push_back(r);
        assert(Samples.Num()>1000);
        Samples.pop_back();
        int n=Samples.Num();
        Step=L/n;
        for(int i=0;i<n;++i)Samples[i].T=(Samples[(i+1)%n].P-Samples[(i+n-1)%n].P).GetSafeNormal();
    }
};
__declspec(noinline) FValiasr::FStation FValiasr::Sample(double S)const{
    if(Samples.IsEmpty())return {FVector2D::ZeroVector,FVector2D(1,0),0.,4.82,4.6};
    const double F=Wrap(S)/Step;
    const int32 I=FMath::Min(FMath::FloorToInt32(F),Samples.Num()-1);
    const double U=F-I;
    const auto& A=Samples[I];
    const auto& B=Samples[(I+1)%Samples.Num()];
    FStation Result;
    Result.P=FMath::CubicInterp(A.P,Step*A.T,B.P,Step*B.T,U);
    Result.T=FMath::Lerp(A.T,B.T,U).GetSafeNormal();
    Result.K=FMath::Lerp(A.K,B.K,U);
    Result.Outside=FMath::Lerp(A.Outside,B.Outside,U);
    Result.Inside=FMath::Lerp(A.Inside,B.Inside,U);
    return Result;
}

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
double Rad(double x){return x*.017453292519943295;}
FVector2D Across(FVector2D p){return {-p.Y,p.X};}

    double Weight(const FTrafficAgent& A){
        return A.bBus?10600.:A.bCycle?210.:A.Length>4.6?1720.:A.bCompact?1080.:1385.;
    }
    FObstacle OtherVehicle(const FValiasr& R,const FTrafficAgent& A,int32 Index){
        FObstacle V;
        V.Id=Index;
        // Contact is planar. Use the same interpolated tangent for all
        // quantities and avoid sampling terrain just to discard its height.
        const auto Row=R.Sample(A.S);
        const auto Side=Across(Row.T);
        V.Center=Row.P+A.Lane*Side;
        V.Fwd=Row.T;
        if(A.Offset!=0.){
            const double Angle=Rad(A.Offset);
            V.Fwd=FMath::Cos(Angle)*Row.T+FMath::Sin(Angle)*Side;
        }
        V.Velocity=Row.T*A.Speed;
        V.HalfLength=.499*A.Length;
        V.HalfWidth=A.bBus?1.247:A.bCycle?.338:A.bCompact?.836:.895;
        V.Mass=Weight(A);
        V.YawRate=A.Speed*(Row.K/FMath::Max(.17,1.-A.Lane*Row.K));
        return V;
    }
enum class EBeat{Free,Return,Square};
struct FJourney {static constexpr double Gate=100.;};
struct FTehran {
    FValiasr Road;
    FParkwaySignals Parkway;
    TArray<FTrafficAgent> Traffic;
    std::vector<double> Bays;
    struct {bool Initialized=true;bool IsActive(const FTehran&)const{return Initialized;}} Street;
    struct {
        struct {double S=3.,D=0.,Psi=.0,Vel=11.,Trip=0;bool WorldPose=true;} Motion;
        struct {bool Active=false;} Bike;
        bool bOnFoot=false;
        FVector2D SD;
    } Player;
    struct {EBeat Beat=EBeat::Free;} Story;
    bool bChase=false,bTaxiPark=false;
    double TrafficPause=0,TaxiClock=0,ChaseTarget=0;
    bool Flag(const char*)const{return false;}
    struct {int64_t Movers=0,Lead=0,Incident=0,Clear=0;} Stats;
    void Load(bool survey){
        std::string base="../../Content/Drive/";
        if(survey)base+="Corridor/";
        Road.Load(base+(survey?"Survey":"Avenue"));
        std::ifstream bays(base+"Bays.tsv");
        double s;
        while(bays>>s)Bays.push_back(s);
        TrafficInit();
        assert(Traffic.Num()>70);
    }
    void TrafficInit();
    template<bool Bins,bool Count> void TrafficStep(double Dt);
    template<bool Bins,bool Count> void Advance(){
        Player.Motion.S=Road.Wrap(Player.Motion.S+Player.Motion.Vel/120.);
        TrafficStep<Bins,Count>(1./120.);
    }
};
void FTehran::TrafficInit(){
    FRandomStream Rng(14052017);
    auto AddBike=[&](double S,double Lane,int Key,double Target,bool Parked,double Angle){
        const bool Small=Key%2==1;
        FTrafficAgent& A=Traffic.AddDefaulted_GetRef();
        A.bCycle=true;
        A.bStatic=Parked;
        A.S=Road.Wrap(S);A.Lane=A.Home=Lane;A.Target=Target;
        A.Offset=Angle;
        A.Length=Small?1.835:1.998;
        A.Speed=FMath::Min(8.,Target*.8);
        if(Road.Survey)A.Speed=FMath::Min(A.Speed,FParkwaySignals{}.Limit(A.S,0.,A.Speed));
    };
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
            A.Offset=Rng.FRandRange(-1.05f,1.05f);
        }
    };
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

    const double Spots[]={28,35.7,44.2,65.,72.,98.,110.,117.,133.,148.,202.,224.,229.9,238.1,249.,264.,285.,298.,324.,337.,354.,376.,381.9,406.,428.,453.,463.,490.,
        607.,615.,640.,646.,682.,695.,718.,754.,798.,807.,812.9,828.,849.,869.,899.,905.,939.,948.,976.,1000.,1024.,1040.,1137.,1199.,1222.,1250.};
    for(double Old:Spots){
        const double S=Road.At(Old);
        if(FMath::Abs(Road.Delta(S,Player.Motion.S))<7)continue;

        int32 Id=Rng.RandRange(1,7);
        if(Rng.FRand()<.43f)Id=Rng.RandRange(1,2);
        if(Old==148.||Old==428.||Old==754.||Old==1137.)Id=8;
        if(S<50.)Id=S<30?1:S<39?7:2;
        Add(S,Rng.FRandRange(3.34f,3.63f),Id,0.,true);
    }
    // The two BRT berths are upstream of the inspection point and clear of the crossings.
    if(Road.Long()){
        for(double At:Bays){


            if(At<545.||At>Road.At(541.1)||FMath::Abs(Road.Delta(At,Player.Motion.S))<8.)continue;
            const int32 Id=Rng.FRand()<.082f?8:Rng.RandRange(1,7);
            Add(At,Rng.FRandRange(3.33f,3.61f),Id,0.,true);
        }
    }

    for(double Old:{1084.14,1107.5}){
        const double S=Road.At(Old);
        if(FMath::Abs(Road.Delta(S,Player.Motion.S))<9.5)continue;
        auto& B=Traffic.AddDefaulted_GetRef();
        B.bStatic=B.bBus=true;B.Length=11.96;
        B.S=S;B.Home=B.Lane=3.29;
    }
}

template<bool Bins,bool Count> void FTehran::TrafficStep(double Dt){

    if(Traffic.IsEmpty())return;
    auto& M=Player.Motion;
    TrafficPause=FMath::Max(.0,TrafficPause-Dt);
    TaxiClock+=Dt;
    if(Flag(TEXT("TJLot"))||Flag(TEXT("TJTwo")))return;

    if(Road.Survey){
        Parkway.Reset();
        Parkway.Occupy(M.S);
        for(const auto& Car:Traffic){
            if(!Car.bStatic||Car.Loose)Parkway.Occupy(Car.S);
        }
        Parkway.Sequence(TaxiClock);
    }
    FTrafficWindow Window;
    if constexpr(Bins)Window.Build(Traffic,Road.L,Dt);
    for(auto& A:Traffic){
        if(A.bStatic)break;
        if(A.bBus||A.Loose)continue;
        if constexpr(Count)++Stats.Movers;
        if constexpr(Bins)Window.Find(A.S);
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
            for(int q=0;q<(Bins?Window.Hits.Num():Traffic.Num());++q){
                const auto& O=Traffic[Bins?Window.Hits[q]:q];
                if constexpr(Count)++Stats.Incident;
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
                for(int q=0;q<(Bins?Window.Hits.Num():Traffic.Num());++q){
                const auto& O=Traffic[Bins?Window.Hits[q]:q];
                if constexpr(Count)++Stats.Clear;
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
        const double Broad=M.WorldPose?FMath::Abs(FMath::Sin(M.Psi)):.0;
        FollowCar(M.S,M.D,FMath::Max(0.,M.Vel*FMath::Cos(M.Psi)),Player.Bike.Active?1.94:4.5,Player.Bike.Active?.81:.99+1.37*Broad);
        // Reserve the plaza crosswalk before the player reaches it. Cars already over
        // the stop line continue through. Others queue behind the painted approach.
        const bool Arriving=Story.Beat==EBeat::Return && M.S>FJourney::Gate-83.;
        const bool Crossing=Story.Beat==EBeat::Square && (!Player.bOnFoot||Player.SD.Y>-6.);
        if((Arriving||Crossing)&&A.Lane<-1.25&&A.S<FJourney::Gate-6.7)
            FollowCar(FJourney::Gate-5.2,A.Lane,0.,.25,1.);
        if(Player.bOnFoot){
            const double Ahead=Road.Delta(A.S,Player.SD.X);
            // Don't trap a walker alongside a door. Yield well before reaching them.
            if(Ahead>A.Length*.52+.48)FollowCar(Player.SD.X,Player.SD.Y,0.,.87,1.16);
        }
        for(int q=0;q<(Bins?Window.Hits.Num():Traffic.Num());++q){
                const auto& B=Traffic[Bins?Window.Hits[q]:q];
                if constexpr(Count)++Stats.Lead;
            if(&A==&B)continue;
            if(B.bStatic&&!Street.Initialized)break;
            if(B.bStatic&&!B.Loose)continue;
            FollowCar(B.S,B.Lane,B.Speed,B.Length,B.Envelope(.98));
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

constexpr double H=1./120.;
using Signals=FParkwaySignals;
constexpr double Arms[]{Signals::East,Signals::North};
struct Trial {
    int crossOverlap=0,sameOverlap=0,playerConflict=0,seen[2]={},ranRed=0,held=0;
    double worst=0;
};
static FObstacle PlayerProxy(const FTehran& C){
    FTrafficAgent a;a.S=C.Player.Motion.S;a.Lane=C.Player.Motion.D;a.Speed=C.Player.Motion.Vel;
    return OtherVehicle(C.Road,a,-1);
}
static TArray<FObstacle> Nearby(const FTehran& C,FVector2D Origin){
    const auto& R=C.Road;
    const FVector2D Opening(-263.609101,-631.992043);
    TArray<FVector2D> Focus;Focus.Add(Origin);
    struct Other {FObstacle Body;};
    std::array<Other,1> Others{};
    TArray<FObstacle> Near;
    for(int32 Id=0;Id<C.Traffic.Num();++Id){
        const auto& A=C.Traffic[Id];
        if(!A.Loose&&Focus.Num()==1&&FMath::Abs(R.Delta(A.S,C.Player.Motion.S))>18.&&
           !(R.Survey&&FParkwaySignals::Intersects(A.S,C.Player.Motion.S))&&
           FVector2D::DistSquared(Origin,Opening)>26.*26.)continue;
        FObstacle B=A.Loose?Others[Id].Body:OtherVehicle(R,A,Id);
        const double Threshold=6.25+B.HalfLength;
        if(!Focus.ContainsByPredicate([&](const FVector2D& P){return FVector2D::DistSquared(B.Center,P)<Threshold*Threshold;}))continue;
        B.Contact={};
        Near.Add(B);
    }
    return Near;
}
static void manual(const FTehran& templateWorld,int arm,double lane,double opposing){
    FTehran w=templateWorld;
    w.Traffic.clear();
    auto& other=w.Traffic.emplace_back();
    other.Lane=other.Home=opposing;other.Speed=other.Target=10.;
    auto& m=w.Player.Motion;
    m.S=Arms[arm]-18.1;m.D=lane;m.Vel=16.5;
    w.TaxiClock=arm==0?19.75:3.5;
    auto initial=PlayerProxy(w);
    // The two inner lanes meet 3.29 m away from the centreline crossing.
    // Aim both cars at their actual lane intersection, with matched arrival.
    auto cross=[](FVector2D a,FVector2D b){return a.X*b.Y-a.Y*b.X;};
    auto location=[&](int i,double d){auto at=w.Road.Sample(Arms[i]);return at.P+d*Across(at.T);};
    auto heading=w.Road.Sample(Arms[arm]).T;
    auto second=w.Road.Sample(Arms[1-arm]).T;
    auto p=location(arm,lane),otherOrigin=location(1-arm,opposing);
    auto contact=p+heading*(cross(otherOrigin-p,second)/cross(heading,second));
    auto delta=contact-initial.Center;
    double when=sqrt(delta.Dot(delta))/m.Vel;
    other.S=Arms[1-arm]+(contact-otherOrigin).Dot(second)-when*other.Speed;
    Cedar::FDrive drive;
    drive.Reset({initial.Center.X,initial.Center.Y,0.},atan2(delta.Y,delta.X),m.Vel);
    Cedar::FControls inputs;inputs.Gas=.38;
    Cedar::FSurface surface;
    bool seen=false,hit=false;
    for(int step=0;step<250;step++){
        w.TrafficStep<true,false>(H);
        const auto initialBody=drive.Body();
        auto near=Nearby(w,initialBody.Center);
        if(near.Num()>0)seen=true;
        auto& sig=w.Parkway;
        assert(sig.Phase[arm]==Signals::Red);
        assert(fabs(w.Road.Delta(m.S,other.S))>4000.);
        drive.Step(H,inputs,surface,near);
        auto state=drive.State;
        if(state.Contact.Impulse>100.){
            assert(near.Num()==1&&near[0].Contact.Touching);
            assert(state.Contact.OtherId==0&&state.Damage>0);
            printf("Manual arm%d %+5.2f x %+5.2f, red impact t=%.3f s J=%.0f damage=%.3f\n",arm,lane,opposing,(step+1)*H,state.Contact.Impulse,state.Damage);
            hit=true;
            break;
        }
        auto pose=w.Road.Sample(m.S);
        auto diff=drive.Body().Center-pose.P;
        m.S+=diff.Dot(pose.T);m.D=diff.Dot(Across(pose.T));m.Vel=state.ForwardSpeed;
    }
    if(!seen||!hit){printf("MISSED MANUAL arm%d %f x %f seen %d hit %d\n",arm,lane,opposing,seen,hit);fflush(stdout);}
    assert(seen&&hit);
}
static double leadDistance=91.;
static bool detail=false;
static void setArmTraffic(FTehran& w){
    w.Traffic.clear();
    for(int arm:{0,1})for(double lane:{-2.94,.13})for(int i=0;i<14;i++){
        auto& c=w.Traffic.emplace_back();
        c.Lane=c.Home=lane;c.S=Arms[arm]-leadDistance-i*47.-(lane>0?8.:0.);
        c.Speed=12.7;c.Target=13.2;
        if(leadDistance<40.)c.Speed=std::min(8.,Signals{}.Limit(c.S,0.,8.));
        c.Length=4.48;
    }
}
static Trial simulation(const FTehran& source,double origin,int seconds,int stopped=-1,bool dense=false){
    FTehran w=source;
    if(dense)setArmTraffic(w);
    w.TaxiClock=origin;
    auto& m=w.Player.Motion;
    const int release=(seconds-27)*120;
    if(stopped>=0){m.S=Arms[stopped];m.D=.13;m.Vel=0.;}
    Trial result;
    std::vector<int> lastArm(w.Traffic.Num(),-1);
    std::vector<double> prev(w.Traffic.Num());
    for(int i=0;i<w.Traffic.Num();++i)prev[i]=w.Traffic[i].S;
    std::vector<std::pair<int,FObstacle>> in;
    bool cross=false,same=false,driver=false;
    for(int step=0;step<seconds*120;step++){
        if(stopped>=0&&step==release){m.S=Arms[stopped]+500.;m.Vel=11.;}
        w.Advance<true,false>();
        assert(w.Parkway.Phase[0]!=Signals::Green||w.Parkway.Phase[1]!=Signals::Green);
        if(stopped>=0&&step<release){
            assert(w.Parkway.Phase[1-stopped]==Signals::Red);
            result.held++;
        }
        in.clear();
        for(int i=0;i<w.Traffic.Num();i++){
            const auto& car=w.Traffic[i];
            if(car.bStatic)continue;
            int arm=fabs(car.S-Arms[0])<24.?0:fabs(car.S-Arms[1])<24.?1:-1;
            if(arm>=0){
                if(car.S>=Arms[arm]&&prev[i]<Arms[arm])result.seen[arm]++;
                double line=Arms[arm]-Signals::StopAt;
                if(prev[i]<line&&car.S>=line&&w.Parkway.Phase[arm]==Signals::Red){
                    result.ranRed++;
                    if(result.ranRed==1)printf("  first stop-line overshoot at %.3f s speed %.3f arm %d\n",origin+(step+1)*H,car.Speed,arm);
                }
                if(fabs(car.S-Arms[arm])<13.)in.push_back({arm,OtherVehicle(w.Road,car,i)});
            }
            prev[i]=car.S;
            lastArm[i]=arm;
        }
        bool badCross=false,badSame=false,badDriver=false;
        for(size_t i=0;i<in.size();i++){
            const auto& a=in[i];
            if(stopped>=0&&step<release&&Cedar::Clearance(a.second,PlayerProxy(w))<-.001){
                if(!driver&&detail)printf("  parked driver contact arm %d with %d at t=%.3f\n",a.first,a.second.Id,step*H);
                badDriver=true;
            }
            for(size_t j=i+1;j<in.size();j++){
                const auto& b=in[j];
                double gap=Cedar::Clearance(a.second,b.second);
                if(gap>=-.001)continue;
                result.worst=std::min(result.worst,gap);
                if(a.first!=b.first)badCross=true;
                else{
                    badSame=true;
                    if(!same&&detail){
                        const auto& A=w.Traffic[a.second.Id];const auto& B=w.Traffic[b.second.Id];
                        printf("  t%.3f IDs %d/%d arm%d S %.3f/%.3f Lane %.3f/%.3f Home %.3f/%.3f speeds %.3f/%.3f Headway %.3f/%.3f\n",
                               step*H,a.second.Id,b.second.Id,a.first,A.S-Arms[a.first],B.S-Arms[b.first],A.Lane,B.Lane,A.Home,B.Home,A.Speed,B.Speed,A.Headway,B.Headway);
                    }
                }
            }
        }
        if(badCross&&!cross){
            result.crossOverlap++;
            if(result.crossOverlap<3)printf("  cross overlap at %.3f s\n",origin+(step+1)*H);
        }
        if(badSame&&!same)result.sameOverlap++;
        if(badDriver&&!driver)result.playerConflict++;
        cross=badCross;same=badSame;driver=badDriver;
    }
    printf("Clock %6.2f duration %d s stop%d dense%d crossed %d/%d overlaps cross/same/stopped %d/%d/%d depth %.3f line %d\n",
           origin,seconds,stopped,dense,result.seen[0],result.seen[1],result.crossOverlap,result.sameOverlap,result.playerConflict,result.worst,result.ranRed);
    fflush(stdout);
    return result;
}
int main(int argc,char** argv){
    if(argc>1)leadDistance=atof(argv[1]);
    detail=true;
    printf("Synthetic approach length %.1f m\n",leadDistance);
    FTehran source;source.Load(true);
    for(int arm:{0,1})for(double lane:{-2.94,.13})for(double other:{-2.94,.13})manual(source,arm,lane,other);
    fflush(stdout);
    Trial total;
    auto run=[&](double clock,int seconds,int stopped=-1,bool dense=false){
        auto t=simulation(source,clock,seconds,stopped,dense);
        total.crossOverlap+=t.crossOverlap;
        total.sameOverlap+=t.sameOverlap;
        total.playerConflict+=t.playerConflict;
        total.held+=t.held;
        total.ranRed+=t.ranRed;
        for(int k=0;k<2;k++)total.seen[k]+=t.seen[k];
    };
    if(argc>2){
        for(int arm:{0,1})for(double clock:{.015,14.49,24.21,38.48})run(clock,80,arm,true);
        printf("Quick total entered %d/%d held %.3fs overlaps %d/%d/%d stop-line crossings %d\n",total.seen[0],total.seen[1],total.held*H,total.crossOverlap,total.sameOverlap,total.playerConflict,total.ranRed);
        return 0;
    }
    run(.0,180);
    for(double clock:{.01,9.999,12.99,16.04,27.2,33.999,36.99,40.05,47.99})run(clock,76,-1,true);
    for(int arm:{0,1})for(double clock:{.015,14.49,24.21,38.48})run(clock,80,arm,true);
    for(double clock:{10.05,24.33,37.3})run(clock,96);
    for(int arm:{0,1})run(.0,110,arm);
    leadDistance=27.;
    puts("Closer spawn 27 m using traffic entry speed cap");
    for(double clock:{.01,9.999,12.99,16.04,27.2,33.999,36.99,40.05,47.99})run(clock,76,-1,true);
    for(int arm:{0,1})for(double clock:{.015,14.49,24.21,38.48})run(clock,80,arm,true);
    printf("Total entered %d/%d held %.3fs overlaps %d/%d/%d stop-line crossings %d\n",total.seen[0],total.seen[1],total.held*H,total.crossOverlap,total.sameOverlap,total.playerConflict,total.ranRed);
    return total.crossOverlap+total.sameOverlap+total.playerConflict?1:0;
}
