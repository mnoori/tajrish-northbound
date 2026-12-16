#include "CedarPhysics.h"
#include <cstdio>
#include <cmath>
#include <cstdlib>
using namespace Cedar;
int main(int argc,char** argv)
{
    const double dt=1./120.;
    FDrive d;
    FControls c;
    FSurface surf;
    TArray<FObstacle> o;
    const auto arg=[&](int i,double def=0.){return i<argc?std::atof(argv[i]):def;};
    d.Reset(FVector::ZeroVector,0.,arg(1));
    c.Gas=arg(2);c.Brake=arg(3);c.Steer=arg(4);c.Handbrake=arg(5);c.Reverse=arg(6)>0.;c.Wet=arg(7);
    const double Count=arg(8,7.),Cruise=arg(9);
    surf.GradeWorld.X=arg(10);
    std::printf("t x y yaw U V yawRate steer gear rpm w0 w2 slip0 slip2 lat0 lat2 ax ay ABS TCS roll pitch load0 load2\n");
    for(int i=0;i<Count*120;++i)
    {
        auto& s=d.State;
        if(Cruise>0.)c.Gas=std::max(0.,std::min(1.,(Cruise-s.ForwardSpeed)*1.3));
        d.Step(dt,c,surf,o);
        if((i+1)%12==0||i==0)
        std::printf("%.2f %.3f %.3f %.2f %.3f %.3f %.3f %.2f %d %.0f %.2f %.2f %.3f %.3f %.3f %.3f %.2f %.2f %d %d %.2f %.2f %.0f %.0f\n",
            dt*(i+1),s.Position.X,s.Position.Y,s.Yaw*57.29578,s.ForwardSpeed,s.SideSpeed,s.YawRate,s.Steer*57.29578,s.Gear,s.RPM,s.WheelOmega[0],s.WheelOmega[2],s.SlipRatio[0],s.SlipRatio[2],s.SlipAngle[0],s.SlipAngle[2],s.Accel,s.Lat,s.ABS,s.TCS,s.Roll*57.29578,s.Pitch*57.29578,s.Load[0],s.Load[2]);
    }
}
