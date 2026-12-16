#pragma once
// Minimal value types for the isolated compiler harness. This directory is
// never on the Unreal module's include path.
#include <cstdint>
#include <string>
#include <vector>
using uint8=std::uint8_t;
using int32=std::int32_t;
using FString=std::string;
struct FVector2D
{
    double X=0.,Y=0.;
    static const FVector2D ZeroVector;
    FVector2D()=default;
    FVector2D(double x,double y):X(x),Y(y){}
    FVector2D operator+(FVector2D b)const{return {X+b.X,Y+b.Y};}
    FVector2D operator-(FVector2D b)const{return {X-b.X,Y-b.Y};}
    FVector2D operator-()const{return {-X,-Y};}
    FVector2D operator*(double s)const{return {X*s,Y*s};}
    FVector2D& operator+=(FVector2D b){X+=b.X;Y+=b.Y;return *this;}
    FVector2D& operator-=(FVector2D b){X-=b.X;Y-=b.Y;return *this;}
};
inline const FVector2D FVector2D::ZeroVector{0.,0.};
struct FVector
{
    double X=0.,Y=0.,Z=0.;
    static const FVector ZeroVector;
    FVector()=default;
    FVector(double x,double y,double z):X(x),Y(y),Z(z){}
};
inline const FVector FVector::ZeroVector{0.,0.,0.};
template<typename T>struct TArray:std::vector<T>
{
    int32 Add(const T& Item){this->push_back(Item);return int32(this->size()-1);}
    int32 Num()const{return int32(this->size());}
    void Reset(){this->clear();}
};
