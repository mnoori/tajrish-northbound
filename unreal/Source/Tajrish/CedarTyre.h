#pragma once
#include "CedarPhysics.h"
#include <algorithm>
#include <cmath>

namespace Cedar
{
    struct FHubTravel
    {
        double Up,Across,CamberDegrees;
    };

    // The wheel meshes have a 304 mm outer tread on a 302 mm reference
    // radius. A loaded wheel sinks a few mm into the ground to suggest a
    // flat contact patch. Keep roll around the upright, not the spinning rim.
    inline FHubTravel HubTravel(const FState& S,int32 I,bool Occupied)
    {
        const bool Front=I<2;
        const double Level=Occupied?1.:0.;
        const double Sign=I%2?-1.:1.;
        const double Rest=MassKg*9.80665*(Front?.29:.21);
        const double Delta=S.Load[I]-Rest;
        const double Compression=S.Suspension[I];
        const double Equilibrium=std::clamp(Delta/(Front?25900.:21400.),-.08,.065);
        const double Rebound=Compression-Equilibrium;
        const double Bias=std::clamp(S.Alignment/.021,-1.,1.);
        const double Bent=Front?S.SteeringDamage*(.55+.45*Sign*Bias):0.;
        const double Camber=-.28-Level*(10.4*Compression+2.2*Rebound)
            -Bent*(1.82+.22*std::sin(S.WheelAngle[I]));
        // A tilted tyre sits on one shoulder. Raise its hub by the extra
        // projected radius, preserving the normal static camber target.
        const double Angle=Camber*.017453292519943295;
        const double Shoulder=std::clamp(.067*std::abs(std::sin(Angle))-.304*(1.-std::cos(Angle))-.0003,0.,.0035);
        const double Deflect=Level*std::clamp(-Delta/279000.+.031*Rebound,-.0038,.0017);
        return {std::min(.0017,Deflect+Shoulder),
                Sign*Level*std::clamp(-.041*Compression,-.0024,.0024),Camber};
    }
}
