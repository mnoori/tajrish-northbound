#include "Tehran.h"
#include "Transit.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
using namespace TJ;
namespace
{
    struct FBox2
    {
        FVector Axis,Side,Center;
        double Half,Width;
        FBox2(FVector P,double Yaw,double X,double Y):Axis(Forward(Yaw)),Side(Right(Yaw)),Center(P),Half(X),Width(Y){}
        double R(FVector N)const{return FMath::Abs(N|Axis)*Half+FMath::Abs(N|Side)*Width;}
        double Space(const FBox2& B)const{
            const FVector D=B.Center-Center;
            double Best=-999.;
            for(const auto& N:{Axis,Side,B.Axis,B.Side})Best=FMath::Max(Best,FMath::Abs(D|N)-R(N)-B.R(N));
            return Best;
        }
    };
}
void CheckLineSeven(FTehran& W){
    const auto Output=FPaths::Combine(W.ShotPath,W.ShotName+TEXT(".sweep.tsv"));
    FString Result=TEXT("from\ttarget\tvia\tseconds\tmeters\tclearance_m\tbus_s\tother_s\tother_d\tdoor_v\tlandings\tstatus\n");
    auto& R=W.Road;auto& P=W.Player;
    const int32 First=int(Number(TEXT("TJFirst="),0.)),N=int(Number(TEXT("TJCount="),9.));
    const int32 Desired=FMath::Clamp(int(Number(TEXT("TJCountStops="),1.)),1,27);
    constexpr double Dt=1./120.;
    for(int32 Ix=First;Ix<First+N;++Ix){
        W.Begin(ERun::Explore);
        if(!W.Transit)break;
        auto& T=*W.Transit;
        int Start=Ix%T.Stops.Num();
        if(!T.Land(W,Start,true))break;
        // Pass some time to vary the relative phase of ordinary traffic.
        for(int J=0;J<((Ix*371)%1583);++J){W.TrafficStep(Dt);W.Clock+=Dt;W.SimTime+=Dt;}
        W.EntryLock=.0;T.Board(W,Start);W.EntryLock=.0;
        double Gap=99.,O=0.,S=0.,D=0.,Door=0.;
        double End=T.Time;
        int Landings=0,Riding=T.Rider;
        int Frames=0;
        int32 OldAt=Start;
        auto& C=T.Cars[Riding];
        bool HasLeft=false;
        while(T.Time<Desired*104.+65.&&T.Riding()){
            W.TrafficStep(Dt);W.Clock+=Dt;W.SimTime+=Dt;
            if(C.At<0)HasLeft=true;
            if(++Frames%5)continue;
            auto& A=W.Traffic[C.Id];
            if(C.Open>.016)Door=FMath::Max(Door,A.Speed);
            // Project both axes of both oriented footprints. Positive separation
            // along any one is sufficient to rule out overlap.
            for(int I=0;I<W.Traffic.Num();++I){
                const auto& B=W.Traffic[I];if(&B==&A||FMath::Abs(R.Delta(A.S,B.S))>17.)continue;
                FBox2 Bus(R.P(A.S,A.Lane),R.Yaw(A.S)+A.Offset,5.389,1.271);
                FBox2 Other(R.P(B.S,B.Lane),R.Yaw(B.S)+B.Offset,B.Length*.5,B.bBus?1.271:B.GuideWidth(.945));
                double G=Bus.Space(Other);
                if(G<Gap){Gap=G;S=A.S;O=B.S;D=B.Lane;}
            }
            if(FMath::Abs(R.Delta(A.S,P.Motion.S))<14.){
                FBox2 Bus(R.P(A.S,A.Lane),R.Yaw(A.S)+A.Offset,5.389,1.271);
                FBox2 Car(P.Motion.Center(R),P.Motion.Heading(R),2.25,.945);
                double G=Bus.Space(Car);
                if(G<Gap){Gap=G;S=A.S;O=P.Motion.S;D=P.Motion.D;}
            }
            End=T.Time;
            if(HasLeft&&C.At>=0&&C.Open>.941){
                HasLeft=false;
                if(C.At!=(OldAt+1)%T.Stops.Num())break;
                OldAt=C.At;
                if(!T.Land(W,C.At))break;
                if(!W.Walkable(P.Foot,P.SD.X))break;
                ++Landings;
                if(Landings>=Desired)break;
            }
        }
        const bool Good=Landings==Desired&&Gap>.0&&Door<.001;
        FString Row=FString::Printf(TEXT("%d\t%d\t%d\t%.3f\t%.3f\t%.4f\t%.2f\t%.2f\t%.2f\t%.3f\t%d\t%s\n"),
            Start,(Start+Desired)%T.Stops.Num(),OldAt,End,T.Travel,Gap,S,O,D,Door,Landings,Good?TEXT("pass"):TEXT("FAIL"));
        UE_LOG(LogTemp,Display,TEXT("TJ :: bus sweep %s"),*Row);
        Result+=Row;
        FFileHelper::SaveStringToFile(Result,*Output,FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
    }
}
