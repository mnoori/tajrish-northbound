#include "MotorCourt.h"
#include "Tehran.h"

using namespace TJ;
// The car coordinate in each link is measured on the centerline of its own lane.
// Link ends are beyond the visible junction. Traffic re-enters on the approach.
struct FMotorCourt
{
    struct FSample {
        FVector P=FVector::ZeroVector;
        double Angle=0.,K=0.,Limit=12.,Pitch=0.,Blink=0.;
    };
    struct FAuto {
        FRide Model;
        FVector At=FVector::ZeroVector,Heading=FVector::ForwardVector;
        double Station=0.,Speed=0.,Cruise=10.,Odometer=0.,Half=2.27,Brake=0.,Decel=0.;
        bool Wrapped=false;
    };
    struct FLink {
        TArray<FSample> Samples;
        TArray<FAuto> Cars;
        double Length=0.,Spacing=1.,BaseLimit=11.;
        void Read(TArray<FVector> Points){
            if(Points.Num()<8)return;
            for(int32 I=1;I<Points.Num();++I)Length+=FVector::Distance(Points[I-1],Points[I]);
            Spacing=Length/(Points.Num()-1);
            auto Pt=[&](int32 J){return Points[FMath::Clamp(J,0,Points.Num()-1)];};
            for(int32 I=0;I<Points.Num();++I){
                auto& V=Samples.AddDefaulted_GetRef();
                V.P=Points[I];
                FVector D=Pt(I+2)-Pt(I-2);
                V.Pitch=D.Rotation().Pitch;
                V.Angle=D.Rotation().Yaw;
                const double A=(Pt(I)-Pt(I-2)).Rotation().Yaw,B=(Pt(I+2)-Pt(I)).Rotation().Yaw;
                if(I>=2&&I+2<Points.Num())V.K=Rad(FMath::FindDeltaAngleDegrees(A,B))/(Spacing*2.);
                V.Limit=FMath::Min(BaseLimit,FMath::Sqrt(2.91/FMath::Max(.000001,FMath::Abs(V.K))));
            }
            // A backwards braking envelope keeps tyre loads below the lateral budget.
            for(int32 I=Samples.Num()-2;I>=0;--I){
                double V=Samples[I+1].Limit;
                Samples[I].Limit=FMath::Min(Samples[I].Limit,FMath::Sqrt(V*V+2.*Spacing*2.32));
                for(int32 J=I;J<Samples.Num()&&J<I+23;++J){
                    const double K=Samples[J].K;
                    if(FMath::Abs(K)>.043){Samples[I].Blink=FMath::Sign(K);break;}
                }
            }
        }
        FSample Sample(double S)const{
            double J=S/Spacing;
            int32 I=FMath::Clamp(FMath::FloorToInt32(J),0,Samples.Num()-2);
            double T=Clamp01(J-I);
            FSample V=Samples[I];const auto& B=Samples[I+1];
            V.Angle+=T*FMath::FindDeltaAngleDegrees(V.Angle,B.Angle);
            V.P=FMath::Lerp(V.P,B.P,T);V.Pitch=FMath::Lerp(V.Pitch,B.Pitch,T);
            V.Limit=FMath::Lerp(V.Limit,B.Limit,T);V.K=FMath::Lerp(V.K,B.K,T);
            return V;
        }
        void Locate(FAuto& A)const{
            const auto V=Sample(A.Station);
            A.At=V.P;A.Heading=Forward(V.Angle);
        }
        double Gap(int32 I)const{
            const auto& A=Cars[I];
            const auto& B=Cars[(I+1)%Cars.Num()];
            const double G=B.Station-A.Station;
            return G+(G<0?Length:0.)-A.Half-B.Half;
        }
    };
    TArray<FLink> Links;
    double WorldTime=0.;
};
using FLink=FMotorCourt::FLink;
namespace MotorCourt
{
    void End(FTehran& City){
        if(!City.SideTraffic)return;
        for(auto& L:City.SideTraffic->Links)for(auto& A:L.Cars){
            auto* Root=A.Model.Root;
            if(!Root)continue;
            TArray<USceneComponent*> Pieces;
            Root->GetChildrenComponents(true,Pieces);
            for(auto* P:Pieces)P->DestroyComponent();
            Root->DestroyComponent();
        }
        City.SideTraffic.Reset();
    }
    void Start(FTehran& City){
        if(Flag(TEXT("TJNoSideCars")))return;
        End(City);
        City.SideTraffic=MakeShared<FMotorCourt>();
        FRandomStream Dice(21619);
        auto Make=[&](const TCHAR* Name,int32 N,double Limit,bool Cabs=false){
            FLink& Line=City.SideTraffic->Links.AddDefaulted_GetRef();
            Line.BaseLimit=Limit;Line.Read(City.ReadWalk(FString(Name)+TEXT("Run")));
            if(Line.Length<90.)return;
            constexpr const TCHAR* Fleet[]={TEXT("Pearl"),TEXT("Cedar"),TEXT("Dena"),TEXT("Slate"),TEXT("Oxblood"),TEXT("Citrus"),TEXT("SkyBlue"),TEXT("Barbar")};
            for(int32 I=0;I<N;++I){
                const int32 J=Cabs?5:(I%9==2?7:Dice.RandRange(0,6));
                auto& A=Line.Cars.AddDefaulted_GetRef();
                A.Half=(J==7?2.345:(J==0||J==4||J==6)?1.965:2.249);
                A.Station=Line.Length*(I+Dice.FRandRange(.14f,.816f))/N;
                Line.Locate(A);
                A.Cruise=Dice.FRandRange(.79f,1.f)*Limit;
                A.Speed=FMath::Min(Line.Sample(A.Station).Limit,A.Cruise)*.843;
                A.Model.Assemble(City,Fleet[J],A.Half<2.);
                A.Model.Visible(false);
            }
            UE_LOG(LogTemp,Display,TEXT("TJ :: %s %.2fm %d vehicles"),Name,Line.Length,Line.Cars.Num());
        };
        Make(TEXT("Jafari"),14,9.7);
        Make(TEXT("Qods"),16,11.1);
        Make(TEXT("Rank"),7,6.7,true);
        Draw(City);
    }
    void Step(FTehran& City,double Dt){
        if(!City.SideTraffic)return;
        City.SideTraffic->WorldTime+=Dt;
        const auto& Walker=City.Player;
        for(FLink& L:City.SideTraffic->Links){
            for(int32 I=0;I<L.Cars.Num();I++){
                auto& A=L.Cars[I];const auto& B=L.Cars[(I+1)%L.Cars.Num()];
                const auto V=L.Sample(A.Station);
                double Desired=FMath::Min(V.Limit,A.Cruise);
                const double Front=L.Gap(I);
                const double Margin=1.64+.958*A.Speed;
                const double Safe=FMath::Sqrt(FMath::Max(0.,B.Speed*B.Speed+2.*3.1*(Front-1.69)));
                Desired=FMath::Min(Desired,Safe);
                if(Front<Margin)Desired=FMath::Min(Desired,FMath::Max(0.,B.Speed+(Front-Margin)*1.151));
                double Available=Front-.91;
                bool Yield=false;
                if(Walker.bOnFoot&&FVector::DistSquared(Walker.Foot,A.At)<841.&&FMath::Abs(Walker.Foot.Z-A.At.Z)<1.65){
                    const FVector D=Walker.Foot-A.At;
                    double Ahead=FVector::DotProduct(D,A.Heading);
                    if(Ahead>A.Half-.29){
                        const double S=A.Station+Ahead;
                        const auto Target=L.Sample(S);
                        const double Offset=FVector::Dist2D(Target.P,Walker.Foot);
                        const FVector Future=Walker.Foot+Walker.FootVel*FMath::Clamp((Ahead-A.Half)/FMath::Max(1.,A.Speed),.0,.938);
                        if(Offset<1.81||FVector::Dist2D(Target.P,Future)<2.4){
                            Yield=true;
                            const double Stop=Ahead-A.Half-.51;
                            Available=FMath::Min(Available,Stop);
                            Desired=FMath::Min(Desired,FMath::Sqrt(FMath::Max(0.,7.12*(Stop-1.355))));
                            if(Stop<1.774)Desired=0.;
                        }
                    }
                }
                const double Accel=FMath::Clamp((Desired-A.Speed)*(Yield?4.7:2.781),-6.81,2.17);
                double Speed=FMath::Max(.0,A.Speed+Accel*Dt);
                const double Travel=FMath::Clamp(Dt*(A.Speed+Speed)*.5,.0,FMath::Max(0.,Available));
                if(Travel<=.000001)Speed=0.;
                A.Station+=Travel;A.Odometer+=Travel;
                A.Wrapped=A.Station>=L.Length;
                if(A.Wrapped)A.Station-=L.Length;
                A.Speed=Speed;A.Decel=FMath::Lerp(A.Decel,Accel,Follow(6.,Dt));
                const bool Stopping=Yield||Speed<.33||Accel<-.784;
                A.Brake=FMath::Lerp(A.Brake,Stopping?1.:.0,Follow(11.,Dt));
                L.Locate(A);
            }
        }
    }
    bool Blocks(const FTehran& City,FVector P){
        if(!City.SideTraffic)return false;
        for(const FLink& L:City.SideTraffic->Links)for(const auto& A:L.Cars){
            const FVector D=P-A.At;
            if(D.SizeSquared()>11.||FMath::Abs(D.Z)>1.42)continue;
            const double Along=FMath::Abs(FVector::DotProduct(D,A.Heading));
            if(Along>A.Half+.292)continue;
            if(FMath::Abs(D.X*A.Heading.Y-D.Y*A.Heading.X)<1.185)return true;
        }
        return false;
    }
    void Draw(FTehran& City){
        if(!City.SideTraffic)return;
        const FVector Eye=City.Views.IsEmpty()?(City.Player.bOnFoot?City.Player.Foot:City.Player.Motion.Center(City.Road)):City.Eye;
        for(FLink& L:City.SideTraffic->Links)for(auto& A:L.Cars){
            const bool Show=FVector::DistSquared(Eye,A.At)<FMath::Square(146.);
            A.Model.Visible(Show);if(!Show)continue;
            auto V=L.Sample(A.Station);
            const FRotator R(V.Pitch,V.Angle,.0);
            const double Roll=-FMath::Clamp(.183*A.Speed*A.Speed*V.K,-1.55,1.55);
            A.Model.Pose(A.At,R,V.K,A.Odometer,Roadbed::ERoute::Side,A.Decel*.093,Roll);
            A.Model.Signals(City.Clock,A.Brake,V.Blink);
        }
    }
    void Test(FTehran& City){
        if(!City.SideTraffic)return;
        const auto Old=City.Player.Foot;
        const bool WasOnFoot=City.Player.bOnFoot;
        double Gap=1.e7,Overrun=0.,Moving=0.,GapToVisitor=1.e5;
        int32 Arrived=0,Wraps=0;
        for(int32 Test=0;Test<City.SideTraffic->Links.Num();++Test){
            auto& Link=City.SideTraffic->Links[Test];
            if(Link.Cars.IsEmpty())continue;
            const double At=.515*Link.Length;
            City.Player.Foot=Link.Sample(At).P;City.Player.bOnFoot=false;
            for(int32 Tick=0;Tick<150*120;++Tick){
                if(Tick<15*120&&!City.Player.bOnFoot){
                    bool Clear=true;
                    for(const auto& A:Link.Cars)if(FMath::Abs(At-A.Station)<15.)Clear=false;
                    if(Clear)City.Player.bOnFoot=true;
                }
                if(Tick==37*120)City.Player.bOnFoot=false;
                Step(City,1./120.);
                for(int J=0;J<Link.Cars.Num();++J){
                    const auto& A=Link.Cars[J];
                    Gap=FMath::Min(Gap,Link.Gap(J));
                    if(A.Wrapped)++Wraps;
                    if(City.Player.bOnFoot){
                        const double G=FMath::Abs(At-A.Station)-A.Half;
                        GapToVisitor=FMath::Min(GapToVisitor,G);
                        if(G<3.&&A.Speed<.045)++Arrived;
                        if(Blocks(City,City.Player.Foot))Overrun+=1.;
                    }
                    if(Tick==149*120)Moving+=A.Speed;
                }
            }
        }
        City.Player.bOnFoot=WasOnFoot;City.Player.Foot=Old;
        UE_LOG(LogTemp,Display,TEXT("TJ :: Junction test min spacing %.3f pedestrian gap %.3f hold steps %d overrun %.0f trips %d speed sum %.1f"),Gap,GapToVisitor,Arrived,Overrun,Wraps,Moving);
    }
}
