"""Build standalone traffic probes from the current runtime sources. No UE build."""
from pathlib import Path
from hashlib import sha256
import re
import sys
signal='--signal' in sys.argv
folder=Path(__file__).resolve().parent
src=folder.parents[1]/'Source'/'Tajrish'
def load(name):
    snapshot=folder/Path(name).with_suffix('.signal' if signal else '.snapshot')
    if signal and name in ('Flow.cpp','StreetDrive.cpp','Parkway.h'):
        snapshot.write_bytes((src/name).read_bytes())
    p=snapshot if snapshot.exists() else src/name
    data=p.read_bytes()
    print(name,sha256(data).hexdigest()[:12])
    return data.decode('utf-8-sig').replace('\r\n','\n')
flow=load('Flow.cpp')
ride=load('Ride.h')
road=load('Valiasr.cpp')
defs=load('Valiasr.h')
street=load('StreetDrive.cpp')
probe=(folder/'Probe.in').read_text(encoding='utf8')
def block(text,start,end):
    i=text.index(start)
    return text[i:text.index(end,i)]
agent=block(ride,'struct FTrafficAgent','struct FTraveler')
basis=block(road,'FValiasr::FStation FValiasr::Sample','double FValiasr::Elevation')
initial=block(flow,'void FTehran::TrafficInit()', 'void FTehran::ResetTaxi')
step=block(flow,'void FTehran::TrafficStep(double Dt)','void FTehran::TrafficDraw')
speed=block(flow,'static double GapSpeed','\n}')
vehicle=block(street,'    FObstacle OtherVehicle(','\n}')
weight=block(street,'    double Weight(','    void ApplySurface')
for head,tail in [
    ('    if(bBare','    FRandomStream Rng'),
    ('    const TCHAR* Names','    auto AddBike'),
    ('        const FString Id=Bikes','        FTrafficAgent& A='),
    ('        if(Parked){','    };'),
    ('    if(Flag(TEXT("TJTwo"))','    int32 InMotion'),
    ('            auto R=Road.Pose(S,Lane);A.Offset','    };'),
    ('    if(Flag(TEXT("TJLot"))','    // Two through lanes.'),
    ('        B.Parked=Object','    }\n}')
]:
    section=block(initial,head,tail)
    replacement='            A.Offset=Rng.FRandRange(-1.05f,1.05f);\n        }\n' if 'A.Offset' in head else ''
    initial=initial.replace(section,replacement,1)
initial=initial.replace('    if(!Road.Survey)FTransit::Start(*this);','')
initial=initial.replace('        if(Transit&&Transit->Reserved(*this,S))continue;','')
initial=initial.replace('            if(Transit&&Transit->Reserved(*this,At))continue;','')
initial=initial.replace('for(const FString& Row:Rows(Road.Survey?TEXT("Corridor/Bays.tsv"):TEXT("Bays.tsv"))){','for(double At:Bays){')
initial=initial.replace('            const double At=FCString::Atod(*Row);','')
initial=initial.replace('    if(Transit)return;','')
step=step.replace('    MotorCourt::Step(*this,Dt);','').replace('    if(Transit)Transit->Step(*this,Dt);','')
step=step.replace('if(Player.bOnFoot&&(!Transit||!Transit->Riding()))','if(Player.bOnFoot)')
step=step.replace(block(step,'            if(B.bBus&&Transit){','FollowCar(B.S,B.Lane,'),'            ')
step=step.replace('void FTehran::TrafficStep(double Dt){','template<bool Bins,bool Count> void FTehran::TrafficStep(double Dt){')
step=step.replace('    Window.Build(Traffic,Road.L,Dt);','    if constexpr(Bins)Window.Build(Traffic,Road.L,Dt);')
step=step.replace('        Window.Find(A.S);','        if constexpr(Count)++Stats.Movers;\n        if constexpr(Bins)Window.Find(A.S);')
def each(key,label):
    global step
    before=r'for\(int32 Id:Window.Hits\)\{\s+const auto& '+key+r'=Traffic\[Id\];'
    after='for(int q=0;q<(Bins?Window.Hits.Num():Traffic.Num());++q){\n                const auto& '+key+'=Traffic[Bins?Window.Hits[q]:q];\n                if constexpr(Count)++Stats.'+label+';'
    step,n=re.subn(before,after,step,count=1)
    assert n==1
each('O','Incident')
each('O','Clear')
each('B','Lead')
assert 'Transit' not in step and 'Transit' not in initial
probe=probe.replace('@Agent@',agent).replace('@Sample@','__declspec(noinline) '+basis)
probe=probe.replace('@Init@',initial).replace('@Advance@',step).replace('@Safe@',speed)
probe=probe.replace('@Vehicles@',weight+vehicle)
fields=['bool Long','double At','double Wrap','double Delta','double Ahead','double K(']
for field in fields:
    line=next(row for row in defs.splitlines() if row.strip().startswith(field))
    probe=probe.replace('@'+field+'@',line)
if signal:
    header=probe[:probe.index('struct FRide')]
    header=header.replace('struct FVector2D {','''struct FVector2D {
    FVector2D operator-()const{return {-X,-Y};}
    FVector2D& operator+=(FVector2D b){X+=b.X;Y+=b.Y;return *this;}
    FVector2D& operator-=(FVector2D b){X-=b.X;Y-=b.Y;return *this;}
    static double DistSquared(FVector2D a,FVector2D b){return (a-b).Dot(a-b);}''')
    header=header.replace('const FVector2D FVector2D::ZeroVector','inline const FVector2D FVector2D::ZeroVector')
    header=header.replace('const FVector FVector::ZeroVector','inline const FVector FVector::ZeroVector')
    header=header.replace('FVector2D operator*(double a,FVector2D v)','inline FVector2D operator*(double a,FVector2D v)')
    header=header.replace('    void Add(T v){this->push_back(v);}','    int Add(T v){this->push_back(v);return Num()-1;}\\n    template<class F> bool ContainsByPredicate(F fn)const{return std::any_of(this->begin(),this->end(),fn);}'.replace('\\n','\n'))
    (folder/'CoreMinimal.h').write_text('#pragma once\n'+header+'\nusing uint8=std::uint8_t;\nusing FString=std::string;\n',encoding='utf8')
    probe='#include "CedarPhysics.h"\nusing Cedar::FObstacle;\n'+load('Parkway.h').replace('#pragma once','')+probe[probe.index('struct FRide'):]
    probe=re.sub(r'struct FObstacle \{int Id;.*?\};','',probe).replace('struct UStaticMeshComponent;','class UStaticMeshComponent;')
    probe=probe.replace('    FValiasr Road;','    FValiasr Road;\n    FParkwaySignals Parkway;')
    probe=probe[:probe.index('static bool pairOverlap')]+(folder/'Signal.in').read_text(encoding='utf8')
    near=block(street,'        if(!A.Loose&&Focus.Num()==1','        Near.Add(B);')
    probe=probe.replace('@Near@',near+'        Near.Add(B);')
assert '@' not in probe
(folder/('Signal.cpp' if signal else 'Probe.cpp')).write_text(probe,encoding='utf8')
