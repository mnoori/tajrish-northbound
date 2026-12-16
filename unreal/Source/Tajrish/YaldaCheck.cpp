#include "Tehran.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
using namespace TJ;
namespace {
struct FInstrument{
    int Total=0,Missing=0,High=0,Low=0;
    double Lo=3.,Hi=-3.,Where=-1.,Deep=-1.;
    void Examine(const FValiasr& Road,const FCarMotion& M){
        using namespace Roadbed;
        // Independent check against the radii of all 15 rings from the lathed
        // 56-sided tire. Test actual bank, steering and terrain at each contact.
        const auto CircuitId=Circuit(Road.Long());
        const FAxles Shape={.61,.021,.233,.0};
        const auto B=Fit(CircuitId,M.Center(Road),M.Attitude(Road),Shape);
        const auto Q=B.Orientation.Quaternion();
        const double Foot=Ease((1.81-FMath::Abs(M.Vel))/1.63);
        const double Roll=FMath::Clamp(FMath::Lerp(M.Roll,-3.1,Foot)-B.Orientation.Roll*(1.-Foot),-24.,24.);
        const double Steer=FMath::Atan(FMath::Tan(M.Steer)*FMath::Cos(Rad(Roll)));
        const FQuat Bank=FRotator(0.,.0,Roll).Quaternion();
        const auto Pivot=FVector(.0,.0,.041);
        const auto Offset=Pivot-Bank.RotateVector(Pivot)-FVector(0.,0.,.0027);
        const FVector Up(0.,0.,1.);
        const double W[]={.0,.15,.39,.64,.95,1.};
        const double H[]={.0,.0,.003,.011,.025,.037};
        for(int End:{-1,1}){
            const FVector Center=Offset+Bank.RotateVector(FVector(End*.61,0.,.233));
            const double A=End<0?.0:Steer;
            const auto N=Bank.RotateVector(FVector(-FMath::Sin(A),FMath::Cos(A),.0));
            const auto Down=(N*(Up|N)-Up).GetSafeNormal();
            double Worst=9.;bool All=true;
            for(int I=-5;I<=5;++I){
                const int J=FMath::Abs(I);
                const FVector P0=Center+Down*(.233-H[J])+N*((I<0?-1.:1.)*.049*W[J]);
                const auto At=B.Center+Q.RotateVector(P0);
                bool Good=false;
                const double Z=Height(CircuitId,FVector2D(At),At.Z,Good);
                if(!Good){All=false;break;}
                Worst=FMath::Min(Worst,At.Z-Z);
            }
            if(!All){++Missing;continue;}
            ++Total;
            if(Worst<Lo){Lo=Worst;Deep=M.S;}
            if(Worst>Hi){Hi=Worst;Where=M.S;}
            if(Worst<-.009)++Low;
            if(Worst+.233*(1.-FMath::Cos(UE_DOUBLE_PI/56.))>.0004)++High;
        }
    }
};
}
void CheckYalda(FTehran& W){
    FString Sheet=TEXT("scenario\tmetres\tseconds\tpeak_mps\tmax_turn_mps2\tbank_deg\tmax_accel\tclearance\ttrack_deflection\tpatches\tmissing\tair\tdeep\tgap_low_mm\tgap_high_mm\tlow_s\thigh_s\tflash\tresidual\n");
    const auto& R=W.Road;
    for(int Run=0;Run<6;Run++){
        const bool Wet=(Run%2)!=0;
        const bool Stop=Run>=4;
        FCarMotion M;
        M.Place(Stop?193.:153.,.0);
        if(Stop)M.Vel=13.888889;
        constexpr double H=1./120.;
        FInstrument Probe;
        double Speed=0.,Acc=0.,Lat=0.,Bank=0.,Clearance=99.,Off=0.,Time=.0,ForceError=0.;
        int Knock=0;
        for(int I=0;I<120*600&&M.Trip<R.L+21.;++I){
            FDriveInput D;
            D.Assist=true;
            D.Gas=Stop?0.:Run<2?Clamp01((13.5-M.Vel)*.96):1.;
            if(Stop)D.Brake=1.;
            const double Old=M.Vel;
            M.Physics(H,R,D,36.,true,Wet?1.:.0);
            const double B=FMath::Atan(.5*FMath::Tan(M.Steer));
            const double A=Old*Old*FMath::Cos(B)*FMath::Tan(M.Steer)/1.22;
            const double Resultant=FMath::Sqrt(M.Push*M.Push+A*A);
            ForceError=FMath::Max(ForceError,Resultant-(Wet?.56:.77)*9.80665);
            Lat=FMath::Max(Lat,FMath::Abs(A));
            Bank=FMath::Max(Bank,FMath::Abs(M.Roll));
            Speed=FMath::Max(Speed,FMath::Abs(M.Vel));
            Acc=FMath::Max(Acc,FMath::Abs(M.Push));
            Off=FMath::Max(Off,FMath::Abs(M.D));
            auto Point=R.Sample(M.S);
            double Outer=.551+.946*FMath::Abs(FMath::Sin(M.Psi))+.99*FMath::Abs(FMath::Sin(Rad(M.Roll)));
            Clearance=FMath::Min(Clearance,FMath::Min(Point.Inside+M.D,Point.Outside-M.D)-Outer);
            if(M.StopImpulse>.01)++Knock;
            if((I&1)==0||Stop)Probe.Examine(R,M);
            Time+=H;
            if(Stop&&M.Vel<=.10)break;
        }
        const FString Tag=FString(Stop?TEXT("brake50"):Run<2?TEXT("auto"):TEXT("power"))+(Wet?TEXT("Wet"):TEXT("Dry"));
        Sheet+=FString::Printf(TEXT("%s\t%.3f\t%.3f\t%.4f\t%.4f\t%.4f\t%.3f\t%.3f\t%.3f\t%d\t%d\t%d\t%d\t%.4f\t%.4f\t%.2f\t%.2f\t%d\t%.7g\n"),
            *Tag,M.Trip,Time,Speed,Lat,Bank,Acc,Clearance,Off,Probe.Total,Probe.Missing,Probe.High,Probe.Low,Probe.Lo*1000.,Probe.Hi*1000.,Probe.Deep,Probe.Where,Knock,ForceError);
    }
    FFileHelper::SaveStringToFile(Sheet,*FPaths::Combine(W.ShotPath,W.ShotName+TEXT(".scooter.tsv")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
}
