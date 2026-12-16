#include "Roadbed.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

namespace Roadbed
{
    namespace Detail
    {
        // The index needs no actor collision or traces. The asphalt triangles
        // are a copy of the drawn mesh before the conversion to centimetres.
        struct FFace{FVector3f A,B,C;};
        struct FGround
        {
            TArray<FFace> Faces;
            TMap<FIntPoint,TArray<int32>> Cells;
            static FIntPoint Cell(double X,double Y){
                return FIntPoint(FMath::FloorToInt32(X*.679),FMath::FloorToInt32(Y*.679));
            }
            explicit FGround(const TCHAR* File){
                TArray<uint8> Bytes;
                if(!FFileHelper::LoadFileToArray(Bytes,*FPaths::Combine(FPaths::ProjectContentDir(),TEXT("Drive"),File))||Bytes.Num()<8){
                    UE_LOG(LogTemp,Warning,TEXT("TJ :: no surface %s"),File);return;
                }
                uint32 Header[2];
                FMemory::Memcpy(Header,Bytes.GetData(),8);
                static_assert(sizeof(FFace)==36);
                if(Header[0]!=0x31475254u||8+int64(Header[1])*36!=Bytes.Num())return;
                Faces.SetNumUninitialized(int32(Header[1]));
                FMemory::Memcpy(Faces.GetData(),Bytes.GetData()+8,Bytes.Num()-8);
                Cells.Reserve(Faces.Num()/14+1);
                for(int32 I=0;I<Faces.Num();++I){
                    const auto& F=Faces[I];
                    const FIntPoint L=Cell(FMath::Min3(F.A.X,F.B.X,F.C.X),FMath::Min3(F.A.Y,F.B.Y,F.C.Y));
                    const FIntPoint H=Cell(FMath::Max3(F.A.X,F.B.X,F.C.X),FMath::Max3(F.A.Y,F.B.Y,F.C.Y));
                    for(int32 X=L.X;X<=H.X;++X)for(int32 Y=L.Y;Y<=H.Y;++Y)
                        Cells.FindOrAdd(FIntPoint(X,Y)).Add(I);
                }
            }
            bool Query(const FVector2D P,double& Out)const{
                const auto* Bin=Cells.Find(Cell(P.X,P.Y));
                if(!Bin)return false;
                for(const int32 I:*Bin){
                    const auto& F=Faces[I];
                    const double X=P.X-F.A.X,Y=P.Y-F.A.Y;
                    const double U=double(F.B.X)-F.A.X,V=double(F.B.Y)-F.A.Y;
                    const double S=double(F.C.X)-F.A.X,T=double(F.C.Y)-F.A.Y;
                    const double Det=U*T-S*V;
                    if(FMath::Abs(Det)<1.e-10)continue;
                    const double B=(X*T-Y*S)/Det;
                    if(B<-.000001||B>1.000001)continue;
                    const double C=(Y*U-X*V)/Det;
                    if(C<-.000001||B+C>1.000001)continue;
                    Out=F.A.Z+B*(double(F.B.Z)-F.A.Z)+C*(double(F.C.Z)-F.A.Z);
                    return true;
                }
                return false;
            }
        };
    }
    double Height(ERoute Route,FVector2D P,double IfMissing,bool& Found){
        double Z=IfMissing;
        if(Route==ERoute::Side){
            static const Detail::FGround Side(TEXT("Junctions.road"));
            Found=Side.Query(P,Z);
        }else{
            static const Detail::FGround Common(TEXT("Shared.road"));
            Found=Common.Query(P,Z);
            if(!Found){
                if(Route==ERoute::Survey){
                    static const Detail::FGround Extension(TEXT("Corridor/Survey.road"));
                    Found=Extension.Query(P,Z);
                }else if(Route==ERoute::Long){
                    static const Detail::FGround Southern(TEXT("DriveSouth.road"));
                    Found=Southern.Query(P,Z);
                }else{
                    static const Detail::FGround Return(TEXT("SquareTurn.road"));
                    Found=Return.Query(P,Z);
                }
            }
        }
        return Z;
    }
    FBed Fit(ERoute Route,FVector P,FRotator Attitude,const FAxles& Car){
        FBed Bed;
        Bed.Center=P;Bed.Orientation=Attitude;
        double H[4]={},Front=0.,Right=0.;
        // Solve the two slopes and intercept by least squares. The fourth
        // component (diagonal twist) is taken up by independent wheel travel.
        // Refine horizontal samples after projecting the rigid wheelbase.
        for(int Iter=0;Iter<3;++Iter){
            const auto Q=Bed.Orientation.Quaternion();
            Bed.Missing=0;
            for(int I=0;I<4;++I){
                const auto Probe=Bed.Center+Q.RotateVector(Car.Local(I));
                bool Ok=false;
                H[I]=Height(Route,FVector2D(Probe),Probe.Z,Ok);
                if(!Ok)++Bed.Missing;
            }
            Front=FMath::Clamp((H[0]+H[1]-H[2]-H[3])/(4.*Car.A),-.216,.216);
            Right=FMath::Clamp((H[0]+H[2]-H[1]-H[3])/(4.*Car.W),-.216,.216);
            Bed.Center.Z=.25*(H[0]+H[1]+H[2]+H[3])-Car.X*Front;
            const double CP=FMath::Sqrt(1.-Front*Front);
            const double NewPitch=FMath::RadiansToDegrees(FMath::Asin(Front));
            const double NewRoll=-FMath::RadiansToDegrees(FMath::Asin(Right/CP));
            const double Correction=FMath::Abs(Bed.Orientation.Pitch-NewPitch)+FMath::Abs(Bed.Orientation.Roll-NewRoll);
            Bed.Orientation=FRotator(NewPitch,Attitude.Yaw,NewRoll);
            if(Correction<.006)break;
        }
        const double Cosine=FMath::Sqrt(FMath::Max(.01,1.-Front*Front-Right*Right));
        for(int I=0;I<4;++I){
            const auto P0=Car.Local(I);
            Bed.Bump[I]=FMath::Clamp((H[I]-Bed.Center.Z-P0.X*Front-P0.Y*Right)*Cosine,-.049,.049);
        }
        return Bed;
    }
    FVector FBed::ForParking(const FAxles& Car)const{
        const double Twist=FMath::Min(FMath::Min(Bump[0],Bump[1]),FMath::Min(Bump[2],Bump[3]));
        // The parked fleet is one rigid mesh per car. Seat the low diagonal.
        return Center+Orientation.Quaternion().GetUpVector()*(Twist-Car.Load());
    }
    double Steering(const FAxles& Car,int32 I,double K){
        if(I>=2)return 0.;
        return FMath::Atan2(2.*Car.A*K,1.-Car.Local(I).Y*K);
    }
    double PathFactor(const FAxles& Car,int32 I,double K){
        // The velocity is measured at the model origin. Both rear hubs run
        // tangent to the rear axle arc. The pickup bed shifts that origin.
        const auto Wheel=Car.Local(I);
        const double Longitudinal=1.-K*Wheel.Y;
        const double Across=I<2?2.*Car.A*K:0.;
        return FMath::Sqrt((Longitudinal*Longitudinal+Across*Across)/(1.+FMath::Square(K*(Car.A-Car.X))));
    }
}
