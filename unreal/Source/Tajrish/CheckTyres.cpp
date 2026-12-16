#include "Tehran.h"
#include "Roadbed.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
using namespace TJ;

namespace
{
    using namespace Roadbed;
    struct FAudit
    {
        double Low=9.,High=-9.,OldHigh=-9.,Bump=0.,Where=0.,LowAt=0.,SpeedResidual=0.,HighestMissing=-1.;
        int32 N=0,Missed=0,Air=0,Sunk=0;
        void Examine(ERoute Route,const FAxles& Car,double S,FVector Center,FRotator Ang,double K){
            const auto B=Fit(Route,Center,Ang,Car);
            const auto Q=B.Orientation.Quaternion();
            const FRotator Old=Ang+FRotator(-1.02,.0,FMath::Clamp(-30.*K,-1.9,1.9));
            for(int I=0;I<4;++I){
                const double Yaw=Steering(Car,I,K);
                const double Factor=PathFactor(Car,I,K);
                const auto Off=Car.Local(I);
                const double Rear=1.-K*Off.Y;
                const double Reference=Factor*FMath::Sqrt(1.+FMath::Square(K*(Car.A-Car.X)));
                SpeedResidual=FMath::Max(SpeedResidual,FMath::Abs(Reference*FMath::Cos(Yaw)-Rear));
                SpeedResidual=FMath::Max(SpeedResidual,FMath::Abs(Reference*FMath::Sin(Yaw)-(I<2?K*2.*Car.A:0.)));
                FVector Across(-FMath::Sin(Yaw),FMath::Cos(Yaw),0.);
                double Gap=999.,OldGap=999.;bool Valid=true;
                for(double Edge:{-.066,.0,.066}){
                    bool Found=false;
                    const auto P0=Car.Local(I,B.Bump[I]-Car.Load())+Across*Edge;
                    const auto P=B.Center+Q.RotateVector(P0);
                    const auto Prev=Center+Old.RotateVector(Off+Across*Edge);
                    const double Z=Height(Route,FVector2D(P),P.Z,Found);
                    if(!Found){Valid=false;break;}
                    Gap=FMath::Min(Gap,P.Z-Z);
                    OldGap=FMath::Min(OldGap,Prev.Z-Height(Route,FVector2D(Prev),Prev.Z,Found));
                }
                if(!Valid){Missed++;HighestMissing=S;continue;}
                if(Gap<Low){Low=Gap;LowAt=S;}
                if(Gap>High){High=Gap;Where=S;}
                OldHigh=FMath::Max(OldHigh,OldGap);
                Bump=FMath::Max(Bump,FMath::Abs(B.Bump[I]));
                // Sagitta is an upper bound on extra separation as the
                // polygonal tread rotates from a vertex to an edge midpoint.
                const int32 Facets=Car.R>.34?44:32;
                if(Gap+Car.R*(1.-FMath::Cos(UE_DOUBLE_PI/Facets))>.0006)Air++;
                if(Gap<-.011)Sunk++;
                N++;
            }
        }
        FString Row(const FString& Label) const{
            FString V=FString::Printf(TEXT("%s\t%d\t%d\t%.3f\t%.3f\t%.3f\t%.3f\t%.3f\t%.3f\t%.3f\t%d\t%d\t%.3g\t%.2f\n"),*Label,N,Missed,Low*1000.,LowAt,High*1000.,Where,OldHigh*1000.,Bump*1000.,(High-Low)*1000.,Air,Sunk,SpeedResidual,HighestMissing);
            UE_LOG(LogTemp,Display,TEXT("TJ :: tyre audit %s"),*V);
            return V;
        }
    };
}
void CheckTyres(FTehran& W){
    using namespace Roadbed;
    const FString File=FPaths::Combine(W.ShotPath,W.ShotName+TEXT(".wheels.tsv"));
    FString Out=TEXT("route\tpatches\tmissing\tlow_mm\tlow_s\thigh_mm\thigh_s\tprevious_high_mm\tstroke_mm\tspan_mm\tair\tdeep\tslip\tlast_miss\n");
    const auto Small=FAxles::Model(true,false),Saloon=FAxles::Model(false,false),Hauler=FAxles::Model(false,true);
    for(const auto* R:{&W.Road,&W.OtherRoad}){
        if(R->Samples.Num()<100)continue;
        const auto CircuitType=Circuit(R->Long());
        int32 LaneNo=0;
        for(double D:{-4.12,-1.72,.0,1.92,3.686}){
            const auto Car=LaneNo%3==0?Hauler:LaneNo%3==1?Small:Saloon;
            FAudit Trial;
            for(double S=0.;S<R->L;S+=.213){
                const auto A=R->Sample(S);
                const double Y=FMath::Clamp(D,-A.Inside+1.14,A.Outside-1.095);
                auto Rot=R->Pose(S,Y);
                Rot.Yaw+=FMath::Sin(S*.0361)*2.69;
                Trial.Examine(CircuitType,Car,S,R->P(S,Y,.0075),Rot,R->K(S,Y));
            }
            Out+=Trial.Row(FString::Printf(TEXT("%s-%d"),R->Long()?TEXT("Long"):TEXT("Short"),LaneNo++));
        }
    }
    for(const auto* Link:{TEXT("JafariRun"),TEXT("RankRun"),TEXT("QodsRun")}){
        const auto Path=W.ReadWalk(Link);
        FAudit Trial;
        for(int32 J=0;J<Path.Num();++J){
            const FRotator Dir=(Path[FMath::Min(J+2,Path.Num()-1)]-Path[FMath::Max(J-2,0)]).Rotation();
            for(auto D:{Small,Saloon,Hauler})Trial.Examine(ERoute::Side,D,J,Path[J],Dir,.1);
        }
        Out+=Trial.Row(Link);
    }
    auto Stress=[&](FRide& Rig,const TCHAR* Tag){
        // A second test exercises the actual scene-component hierarchy.
        double Gap=0.,MaxSwing=0.,Fender=10.,RootMotion=0.;
        Rig.Visible(true);
        auto& Road=W.Road;
        constexpr int32 Count=811;
        for(int J=0;J<Count;++J){
            const double S=J*Road.L/Count;
            const auto P=Road.P(S,1.4,.008);
            const auto Rot=Road.Pose(S,1.4);
            const auto Model=Rig.Axles;
            const auto Route=Circuit(Road.Long());
            const double K=.17*FMath::Sin(J*.172);
            Rig.Pose(P,Rot,K,J*.206,Route,0.,0.);
            const FVector AtRest=Rig.Wheels[0]->GetComponentLocation();
            Rig.Pose(P,Rot,K,J*.206,Route,(J%2?1.412:-1.412),(J%4<2?-2.116:2.116));
            RootMotion=FMath::Max(RootMotion,FVector::Distance(AtRest,Rig.Wheels[0]->GetComponentLocation()));
            MaxSwing=FMath::Max(MaxSwing,FMath::Abs(Rig.Body->GetRelativeRotation().Roll));
            for(int32 I=0;I<4;++I){
                const FVector Hub=Rig.Wheels[I]->GetComponentLocation();
                bool Ok=false;
                const auto Bottom=Hub*.01-Rig.Root->GetUpVector()*(Model.R-Model.Load());
                Gap=FMath::Max(Gap,FMath::Abs(Bottom.Z-Height(Route,FVector2D(Bottom),Bottom.Z,Ok)));
                const auto Local=Rig.Body->GetComponentTransform().InverseTransformPosition(Hub)*.01;
                const bool Truck=Model.R>.34;
                // The opening is a half-circle with straight, open returns
                // below the spring line. Test a bounding sphere that includes
                // the tyre shoulders, independent of the front-wheel yaw.
                const auto Off=Model.Local(I);
                const double Z=FMath::Max(.0,Local.Z-(Truck?.377:.305));
                const double Radial=FVector2D(Local.X-Off.X,Z).Size();
                if(Truck&&I>=2)Fender=FMath::Min(Fender,.755-Local.Z-.375);
                else Fender=FMath::Min(Fender,(Truck?.417:.356)*FMath::Cos(UE_DOUBLE_PI/44.)-.021-(Truck?.385:.314)-Radial);
            }
        }
        const FString MS=FString::Printf(TEXT("%s\t%d\tmax_height_error_mm\t%.5f\tmax_shift_under_load_mm\t%.5f\tmax_roll_deg\t%.3f\tside_arch_margin_mm\t%.3f\n"),Tag,4*Count,Gap*1.e3,RootMotion*10.,MaxSwing,Fender*1.e3);
        UE_LOG(LogTemp,Display,TEXT("TJ :: wheel frames %s"),*MS);
        Out+=MS;
    };
    Stress(W.Player.Ride,TEXT("saloon"));
    FRide Compact,Truck;
    Compact.Assemble(W,TEXT("Pearl"),true);
    Truck.Assemble(W,TEXT("Barbar"));
    Stress(Compact,TEXT("compact"));
    Stress(Truck,TEXT("pickup"));
    FFileHelper::SaveStringToFile(Out,*File,FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
}
