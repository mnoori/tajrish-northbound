#pragma once
#include <algorithm>
#include <cmath>

class UStaticMeshComponent;

namespace Cedar
{
    // Hand angles are offsets from the two neutral grips, in degrees.
    // The wheel itself always renders the actual steering rack rotation.
    struct FSteeringFeed
    {
        struct FGrip
        {
            double Hold=0.,Release=0.,Start=0.,Target=0.,StartOpen=0.,Time=0.,Duration=0.;
        };
        FGrip Hands[2];
        double Previous=0.,Speed=0.;
        int Airborne=-1;
        bool Seated=false;

        void Advance(double Wheel,double Dt)
        {
            const double Travel=Wheel-Previous;
            Previous=Wheel;
            // Camera changes, paused time and recovery can all jump from
            // lock to centre without corresponding live steering input.
            if(!Seated||Dt<=0.||Dt>.16||std::abs(Travel)>50.+Dt*1260.)
            {
                Seated=true;
                Airborne=-1;
                Speed=0.;
                for(auto& Grip:Hands)
                {
                    Grip=FGrip();
                    Grip.Hold=std::abs(Wheel)<15.?Wheel:0.;
                }
                return;
            }
            const int Steps=std::clamp(int(std::ceil(Dt*180.)),1,32);
            const double H=Dt/Steps;
            const double Delta=Travel/Steps;
            for(int Step=0;Step<Steps;++Step)
            {
                const double Angle=Wheel-Delta*(Steps-1-Step);
                Speed+=(std::abs(Delta/H)-Speed)*(1.-std::exp(-39.*H));
                const double Fast=std::clamp((Speed-135.)/540.,0.,1.);
                const double Limit=(360.+70.*Fast)*H;
                int Next=-1;
                double Best=0.;
                for(int I=0;I<2;++I)
                {
                    auto& Grip=Hands[I];
                    const double Sign=I?1.:-1.;
                    if(I==Airborne)
                    {
                        Grip.Time+=H;
                        const double T=std::min(1.,Grip.Time/Grip.Duration);
                        const double K=T*T*(3.-2.*T);
                        Grip.Hold=Grip.Start+(Grip.Target-Grip.Start)*K;
                        const double Rise=std::sin(3.141592653589793*T);
                        Grip.Release=Rise*Rise+(1.-Rise*Rise)*Grip.StartOpen*(1.-K);
                        if(T>=1.)Airborne=-1;
                        continue;
                    }
                    // For quick key input the rack can rotate faster than
                    // the hand can sweep. Let it slide under a loose grip
                    // while the supporting palm guides the rim.
                    const double Move=std::clamp(Delta,-Limit,Limit);
                    const double Start=Grip.Hold;
                    Grip.Hold=Sign*std::clamp(Sign*(Grip.Hold+Move),-31.,43.);
                    const double Slip=std::abs(Delta-(Grip.Hold-Start))/H;
                    const double Loose=.184*std::clamp(Slip/285.,0.,1.);
                    Grip.Release+=(Loose-Grip.Release)*(1.-std::exp(-41.*H));
                    const bool Home=Speed<41.&&std::abs(Angle)<7.&&std::abs(Grip.Hold-Angle)>2.;
                    const bool Down=Sign*Grip.Hold>0.;
                    const double Reach=std::abs(Grip.Hold)-(Down?24.:28.);
                    const bool Pull=Delta*Grip.Hold>0.&&std::abs(Delta/H)>8.;
                    const double Score=Home?std::abs(Grip.Hold-Angle):Pull?Reach:0.;
                    if(Score>Best){Best=Score;Next=I;}
                }
                if(Airborne!=-1||Next<0)continue;
                auto& Grip=Hands[Next];
                Airborne=Next;
                Grip.Start=Grip.Hold;
                Grip.StartOpen=Grip.Release;
                Grip.Time=0.;
                const bool Home=Speed<41.&&std::abs(Angle)<7.;
                const double Sign=Next?1.:-1.;
                const bool Drop=Grip.Hold*Sign<0.;
                Grip.Target=Home?Angle:Sign*(Drop?24.:-19.);
                Grip.Duration=Home?.223:.265-.099*Fast;
            }
        }
    };

    bool FeedStreetHands(UStaticMeshComponent* Wheel,double Angle,double Dt,double* Holds,double* Releases);
}
