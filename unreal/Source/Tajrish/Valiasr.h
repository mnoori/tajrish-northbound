#pragma once
#include "CoreMinimal.h"

/** All public distances in metres. Curvature in radians per metre, yaw in degrees. */
struct FValiasr
{
    struct FStation { FVector2D P,T; double K,Outside,Inside; };
    TArray<FStation> Samples;
    double Extra=0.,Museum=0.;
    // Optional corridor starts on the same centre line. An extension is
    // activated only as a complete set of route tables and matching tiles.
    bool Survey=false;
    double Added=0.,ParkwaySouth=0.,ParkwayNorth=0.,Vanak=0.;
    int32 GridW=0,GridH=0;
    float GridX=0.f,GridY=0.f,GridStep=0.f;
    TArray<float> GradeGrid;
    double CrossNorth()const{return 2591.2964+Added;}
    double Crossover(double S)const{return S>TurnA?CrossNorth():729.08;}
    double Pair(double S)const{return S<1500.?S:S+Added;}
    bool LoadGrade();
    bool Long()const{return Extra>100.;}
    double At(double Old)const{return Old>541.?Old+Extra:Old;}
    double Grade(FVector2D XY)const;
    double L=1,Step=1,TurnA=0,TurnB=0,Plaza=0,Canopy=0;
    void Init(const TArray<FString>& Rows,const TArray<FString>& Markers);
    double Wrap(double S) const {S=FMath::Fmod(S,L);return S<0?S+L:S;}
    double Delta(double A,double B) const {return Wrap(B-A+L*.5)-L*.5;}
    double Ahead(double A,double B) const {return Wrap(B-A);}
    FStation Sample(double S) const;
    static double Elevation(double Y);
    static double Crown(double Y);
    FVector P(double S,double D=0,double Z=0,bool Pavement=false) const;
    FVector Walk(double S,double D=8.25,double Z=0.)const{return P(S,D,Z,true);}
    double Yaw(double S)const;
    double Pitch(double S,double D=0.)const;
    FRotator Pose(double S,double D=0.)const;
    FVector2D Project(FVector P,double Near,double Search=12.)const;
    double K(double S,double D=0.)const{const auto C=Sample(S).K;return C/FMath::Max(.17,1.-D*C);}
    bool IsTurn(double S,double Range=8.)const{S=Wrap(S);return (S>TurnA-Range&&S<TurnB+Range)||S>Plaza-Range||S<Range;}
};
