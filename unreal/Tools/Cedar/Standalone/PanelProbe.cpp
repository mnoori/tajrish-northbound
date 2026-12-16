// Compile the same scalar deformation field that the UE material uses
// for numerical checks on the authored meshes. Arrays are SI float3.
#include <algorithm>
#include <cmath>
#include <cstddef>
#include "CedarTyre.h"
#include "CedarGrip.h"
namespace
{
    struct float3
    {
        float x,y,z;
        float3()=default;
        float3(float a,float b,float c):x(a),y(b),z(c){}
    };
    float3 operator*(float a,float3 b){return float3(a*b.x,a*b.y,a*b.z);}
    float3 operator*(float3 a,float b){return b*a;}
    float saturate(double a){return float(std::clamp(a,0.,1.));}
    float clamp(double a,double lo,double hi){return float(std::clamp(a,lo,hi));}
    float lerp(double a,double b,double t){return float(a+(b-a)*t);}
    float min(double a,double b){return float(std::min(a,b));}
    float max(double a,double b){return float(std::max(a,b));}
    float smoothstep(double a,double b,double x)
    {
        const float q=saturate((x-a)/(b-a));
        return q*q*(3.f-2.f*q);
    }
    using std::abs;
    using std::sin;
    using std::sqrt;
    using std::exp2;
    // HLSL has unsuffixed 32-bit literals.
#pragma warning(push)
#pragma warning(disable: 4244 4305)
    float3 Panel(float3 P,float CrushFront,float CrushRight,float CrushRear,float CrushLeft,
                 float StrikeFront,float StrikeRight,float StrikeRear,float StrikeLeft,float Profile)
    {
#include "../PanelBend.ush"
    }
#pragma warning(pop)
}

extern "C" __declspec(dllexport) void PanelMoves(std::size_t Count,const float3* Input,
                                                 const float* D,float3* Output)
{
    static_assert(sizeof(float3)==3*sizeof(float));
    for(std::size_t i=0;i<Count;++i)
        Output[i]=.01f*Panel(100.f*Input[i],D[0],D[1],D[2],D[3],D[4],D[5],D[6],D[7],D[8]);
}

extern "C" __declspec(dllexport) void HubPose(int32 Wheel,double Delta,double Compression,double Damage,
                                               double Alignment,int32 Occupied,std::size_t Count,
                                               const double* Angles,double* Output)
{
    Cedar::FState S;
    S.Load[Wheel]=Cedar::MassKg*9.80665*(Wheel<2?.29:.21)+Delta;
    S.Suspension[Wheel]=Compression;
    S.SteeringDamage=Damage;
    S.Alignment=Alignment;
    for(std::size_t i=0;i<Count;++i)
    {
        S.WheelAngle[Wheel]=Angles[i];
        const auto Pose=Cedar::HubTravel(S,Wheel,Occupied!=0);
        Output[3*i]=Pose.Up;
        Output[3*i+1]=Pose.Across;
        Output[3*i+2]=Pose.CamberDegrees;
    }
}

extern "C" __declspec(dllexport) void FeedWheel(std::size_t Count,const double* Angles,double Dt,double* Output)
{
    Cedar::FSteeringFeed Feed;
    for(std::size_t i=0;i<Count;++i)
    {
        Feed.Advance(Angles[i],Dt);
        Output[i*4]=Feed.Hands[0].Hold;
        Output[i*4+1]=Feed.Hands[1].Hold;
        Output[i*4+2]=Feed.Hands[0].Release;
        Output[i*4+3]=Feed.Hands[1].Release;
    }
}
