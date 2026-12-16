// Standalone traffic solver probe. No Unreal editor, renderer, platform input or vehicle posing.
#include <vector>
#include <array>
#include <cstdio>
#include <cassert>
#include <algorithm>
#include <chrono>
#include <cmath>
#include <fstream>
#include <string>
#include <sstream>
#include <utility>
#include <cstdint>
using int32=int;
#define TEXT(x) x
constexpr int INDEX_NONE=-1;
struct FMath {
    static double Max(double a,double b){return std::max(a,b);}
    static int Max(int a,int b){return std::max(a,b);}
    template<class T> static T Min(T a,T b){return std::min(a,b);}
    static double Abs(double a){return fabs(a);}
    static double Sqrt(double a){return sqrt(a);}
    static double Cos(double a){return cos(a);}
    static double Sin(double a){return sin(a);}
    static double DegreesToRadians(double a){return a*.017453292519943295;}
    static double Clamp(double a,double b,double c){return std::clamp(a,b,c);}
    static double Fmod(double a,double b){return fmod(a,b);}
    static int FloorToInt32(double a){return int(floor(a));}
    template<class T> static T Lerp(T a,T b,double u){return a+(b-a)*u;}
    template<class T> static T CubicInterp(T a,T m,T b,T n,double u){
        double uu=u*u,uuu=uu*u;
        return a*(2*uuu-3*uu+1)+m*(uuu-2*uu+u)+b*(3*uu-2*uuu)+n*(uuu-uu);
    }
};
inline double Follow(double Speed,double Dt){return 1.-std::exp(-Speed*Dt);}
struct FRandomStream {
    uint32_t seed;
    FRandomStream(uint32_t x):seed(x){}
    float FRand(){seed=seed*196314165u+907633515u;return float(seed>>9)*(1.f/8388608.f);}
    double FRandRange(double a,double b){return a+(b-a)*FRand();}
    int RandRange(int a,int b){return a+int(float(b-a+1)*FRand());}
};
template<int N> struct TInlineAllocator {};
template<class T,class A=void> struct TArray:std::vector<T> {
    bool IsEmpty()const{return this->empty();}
    int Num()const{return int(this->size());}
    T& AddDefaulted_GetRef(){return this->emplace_back();}
    void Reset(){this->clear();}
    void SetNumUninitialized(size_t n){this->resize(n);}
    void Init(T v,size_t n){this->assign(n,v);}
    void Add(T v){this->push_back(v);}
    void Sort(){std::sort(this->begin(),this->end());}
};
struct FVector2D {
    double X=0,Y=0;
    FVector2D(double x=0,double y=0):X(x),Y(y){}
    FVector2D operator+(FVector2D b)const{return {X+b.X,Y+b.Y};}
    FVector2D operator-(FVector2D b)const{return {X-b.X,Y-b.Y};}
    FVector2D operator*(double b)const{return {X*b,Y*b};}
    double Dot(FVector2D b)const{return X*b.X+Y*b.Y;}
    FVector2D GetSafeNormal()const{double d=sqrt(Dot(*this));return d>1e-10?*this*(1./d):FVector2D();}
    static const FVector2D ZeroVector;
};
const FVector2D FVector2D::ZeroVector{};
FVector2D operator*(double a,FVector2D v){return v*a;}
struct FVector {double X,Y,Z;static const FVector ZeroVector;};
const FVector FVector::ZeroVector{};
struct FRide {double Layout[27]{};};
struct UStaticMeshComponent;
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
struct FObstacle {int Id;FVector2D Center,Fwd,Velocity;double HalfLength,HalfWidth,Mass,YawRate;};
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
        Add(S,-2.94,Id,Rng.FRandRange(9.f,13.8f),false);
    }
    // Sparse moving cars in the middle lane. Keep the first scene clear.
    for(double S=275.;S<Road.L-49;S+=Rng.FRandRange(127.f,174.f)){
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
        if(Street.Initialized&&A.Speed<8.6){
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

static bool pairOverlap(FTehran& world){
    struct Body {FVector2D center,axis,right;double length,width;};
    std::vector<Body> east,north;
    for(const auto& a:world.Traffic){
        if(a.bStatic)continue;
        double dx=a.S-world.Road.ParkwaySouth,dy=a.S-world.Road.ParkwayNorth;
        if(std::abs(dx)>10.&&std::abs(dy)>10.)continue;
        auto st=world.Road.Sample(a.S);
        auto right=FVector2D(-st.T.Y,st.T.X);
        (std::abs(dx)<10.?east:north).push_back({st.P+right*a.Lane,st.T,right,a.Length*.499,a.bCycle?.338:a.bCompact?.836:.895});
    }
    auto radius=[](const Body& b,FVector2D u){return fabs(b.axis.Dot(u))*b.length+fabs(b.right.Dot(u))*b.width;};
    for(auto a:east)for(auto b:north){
        bool hit=true;
        for(auto u:{a.axis,a.right,b.axis,b.right})if(fabs((a.center-b.center).Dot(u))>radius(a,u)+radius(b,u))hit=false;
        if(hit)return true;
    }
    return false;
}
static void sameState(const FTehran& a,const FTehran& b){
    assert(a.Traffic.Num()==b.Traffic.Num());
    for(int i=0;i<a.Traffic.Num();i++){
        const auto& x=a.Traffic[i];const auto& y=b.Traffic[i];
        for(auto d:{x.S-y.S,x.Lane-y.Lane,x.Speed-y.Speed,x.Distance-y.Distance,x.BrakeGlow-y.BrakeGlow,x.Throttle-y.Throttle,x.Headway-y.Headway}){
            if(fabs(d)>1.e-10){printf("Probe mismatch index %d at %.7f / %.7f, error %.12g\n",i,x.S,y.S,d);std::abort();}
        }
    }
}
using Timer=std::chrono::steady_clock;
static double timed(FTehran& w,bool bins,int n){
    auto t=Timer::now();
    if(bins){for(int i=0;i<n;++i)w.Advance<true,false>();}
    else {for(int i=0;i<n;++i)w.Advance<false,false>();}
    return std::chrono::duration<double,std::micro>(Timer::now()-t).count()/n;
}
static double median(std::vector<double> q){
    std::sort(q.begin(),q.end());
    return q[q.size()/2];
}
static void checkWindow(){
    FRandomStream rnd(8151530);
    int64_t comparisons=0;
    for(double length:{18.,24.,48.,119.,130.,3530.287312,13227.770293,18042.7}){
        FValiasr road;road.L=length;
        TArray<FTrafficAgent> traffic;
        for(int i=0;i<620;i++){
            auto &car=traffic.AddDefaulted_GetRef();
            car.S=i<6?road.Wrap(std::array<double,6>{0.,.001,-.001,70.,-21.04,71.}[i]):rnd.FRand()*length;
            car.Speed=i==7?53.:18.*rnd.FRand();
        }
        for(double dt:{1./120.,1./30.}){
            FTrafficWindow window;
            window.Build(traffic,road.L,dt);
            for(int j=0;j<310;j++){
                double S=j<5?traffic[j].S:rnd.FRand()*length;
                window.Find(S);
                assert(std::is_sorted(window.Hits.begin(),window.Hits.end()));
                assert(std::adjacent_find(window.Hits.begin(),window.Hits.end())==window.Hits.end());
                for(int i=0;i<traffic.Num();i++){
                    auto& car=traffic[i];
                    double updated=road.Wrap(car.S+(j&1?1.:-1.)*car.Speed*dt/.35);
                    double dx=road.Delta(S,updated);
                    if(road.Ahead(S,updated)<=70. || (dx>-7.-.78*car.Speed&&dx<23.)){
                        assert(std::binary_search(window.Hits.begin(),window.Hits.end(),i));
                    }
                    ++comparisons;
                }
            }
        }
    }
    printf("Station lookup assertions %lld including seam, 620 cars and short loops\n",comparisons);
}
static void checkVehicles(FTehran& city){
    FRandomStream rng(86100111);
    double largest=0;
    for(int test=0;test<25000;test++){
        auto a=city.Traffic[test%city.Traffic.Num()];
        a.S=city.Road.Wrap(test<3?std::array<double,3>{0,.001,-.001}[test]:rng.FRand()*city.Road.L);
        if(test%3==0)a.Offset=rng.FRandRange(-170.,170.);
        auto v=OtherVehicle(city.Road,a,test);
        auto row=city.Road.Sample(a.S);
        const auto xy=row.P+a.Lane*Across(row.T);
        const auto theta=Rad(atan2(row.T.Y,row.T.X)*(180./3.141592653589793)+a.Offset);
        const auto yaw=a.Speed*city.Road.K(a.S,a.Lane);
        for(double d:{v.Center.X-xy.X,v.Center.Y-xy.Y,v.Velocity.X-row.T.X*a.Speed,v.Velocity.Y-row.T.Y*a.Speed,
                        v.Fwd.X-cos(theta),v.Fwd.Y-sin(theta),v.YawRate-yaw})largest=std::max(largest,std::abs(d));
        assert(v.Id==test&&largest<1e-12);
    }
    printf("Obstacle equivalence 25000 samples, max error %.3g\n",largest);
}
static void probe(bool survey){
    FTehran a;
    a.Load(survey);
    checkVehicles(a);
    FTehran b=a;
    printf("%s = %d agents incl %d mobile, stride %zu bytes\n",survey?"Survey":"Avenue",a.Traffic.Num(),int(std::count_if(a.Traffic.begin(),a.Traffic.end(),[](auto& l){return !l.bStatic;})),sizeof(FTrafficAgent));
    for(auto label:{"initial","steady","blocked"}){
        if(std::string(label)=="blocked"){
            a.Traffic[4].Loose=b.Traffic[4].Loose=true;
            a.Traffic[4].Speed=b.Traffic[4].Speed=0.;
            a.Player.Motion.Vel=b.Player.Motion.Vel=0.;
        }
        a.Stats={};b.Stats={};
        int n=std::string(label)=="initial"?30:240;
        for(int i=0;i<n;i++){
            a.Advance<false,true>();b.Advance<true,true>();
            sameState(a,b);
        }
        auto visits=[](const FTehran& w){return w.Stats.Incident+w.Stats.Lead+w.Stats.Clear;};
        std::vector<double> orig,fast;
        for(int rep=0;rep<11;rep++){
            if(rep%2==0){orig.push_back(timed(a,false,60));fast.push_back(timed(b,true,60));}
            else{fast.push_back(timed(b,true,60));orig.push_back(timed(a,false,60));}
            sameState(a,b);
        }
        printf("%s visits/tick %lld (leader=%lld incident=%lld side=%lld) -> %lld. Median us/tick %.2f -> %.2f\n",label,visits(a)/n,a.Stats.Lead/n,a.Stats.Incident/n,a.Stats.Clear/n,visits(b)/n,median(orig),median(fast));
        fflush(stdout);
    }
    if(survey){
        FTehran conflict;
        conflict.Load(true);
        int collisions=0,total=0;
        bool before=false;
        for(int frame=0;frame<120*180;frame++){
            conflict.Advance<true,false>();
            bool hit=pairOverlap(conflict);
            if(hit&&!before){collisions++;if(collisions<=4)printf("Parkway initial overlap %.3f s\n",(frame+1)/120.);}
            if(hit)total++;
            before=hit;
        }
        printf("Crossing overlaps %d, occupied %.3f s in 180 s\n",collisions,total/120.);
    }
}
int main(){checkWindow();probe(false);probe(true);return 0;}
