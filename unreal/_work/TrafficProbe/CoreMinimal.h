#pragma once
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
    int Add(T v){this->push_back(v);return Num()-1;}
    template<class F> bool ContainsByPredicate(F fn)const{return std::any_of(this->begin(),this->end(),fn);}
    void Sort(){std::sort(this->begin(),this->end());}
};
struct FVector2D {
    FVector2D operator-()const{return {-X,-Y};}
    FVector2D& operator+=(FVector2D b){X+=b.X;Y+=b.Y;return *this;}
    FVector2D& operator-=(FVector2D b){X-=b.X;Y-=b.Y;return *this;}
    static double DistSquared(FVector2D a,FVector2D b){return (a-b).Dot(a-b);}
    double X=0,Y=0;
    FVector2D(double x=0,double y=0):X(x),Y(y){}
    FVector2D operator+(FVector2D b)const{return {X+b.X,Y+b.Y};}
    FVector2D operator-(FVector2D b)const{return {X-b.X,Y-b.Y};}
    FVector2D operator*(double b)const{return {X*b,Y*b};}
    double Dot(FVector2D b)const{return X*b.X+Y*b.Y;}
    FVector2D GetSafeNormal()const{double d=sqrt(Dot(*this));return d>1e-10?*this*(1./d):FVector2D();}
    static const FVector2D ZeroVector;
};
inline const FVector2D FVector2D::ZeroVector{};
inline FVector2D operator*(double a,FVector2D v){return v*a;}
struct FVector {double X,Y,Z;static const FVector ZeroVector;};
inline const FVector FVector::ZeroVector{};

using uint8=std::uint8_t;
using FString=std::string;
