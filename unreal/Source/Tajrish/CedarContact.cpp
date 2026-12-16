#include "CedarPhysics.h"
#include <algorithm>
#include <cmath>

namespace Cedar
{
    namespace
    {
        using V = FVector2D;
        double Scalar(V A,V B){return A.X*B.X+A.Y*B.Y;}
        double Wedge(V A,V B){return A.X*B.Y-A.Y*B.X;}
        V Lateral(V A){return V(-A.Y,A.X);}
        double Reach(const FObstacle& A,V N)
        {
            return A.HalfLength*std::abs(Scalar(N,A.Fwd))+A.HalfWidth*std::abs(Wedge(A.Fwd,N));
        }

        // Normal points out of B. The reference box is chosen by the least
        // overlap of the four separating axes. Keep the first tie at rest.
        struct FPlane
        {
            double Gap = -1.e20;
            V N = V::ZeroVector;
            bool FromA = true;
        };
        FPlane FindPlane(const FObstacle& A,const FObstacle& B)
        {
            FPlane Best;
            const V D = A.Center-B.Center;
            auto Axis = [&](V N,bool First)
            {
                const double Projection = Scalar(D,N);
                const double Gap = std::abs(Projection)-Reach(A,N)-Reach(B,N);
                if(Gap>Best.Gap+1.e-9)
                {
                    Best.Gap=Gap;
                    Best.N=Projection>=0.?N:-N;
                    Best.FromA=First;
                }
            };
            Axis(A.Fwd,true);
            Axis(Lateral(A.Fwd),true);
            Axis(B.Fwd,false);
            Axis(Lateral(B.Fwd),false);
            return Best;
        }

        // Clip the incident face against the reference face and use its center
        // of pressure. An edge-to-edge hit then has no arbitrary corner lever.
        V Patch(const FObstacle& A,const FObstacle& B,const FPlane& P)
        {
            const FObstacle& Ref=P.FromA?A:B;
            const FObstacle& Inc=P.FromA?B:A;
            const V N=P.FromA?-P.N:P.N;
            const V T=Lateral(N);
            const V Origin=Ref.Center+N*Reach(Ref,N);
            const double Span=Reach(Ref,T);
            const V Right=Lateral(Inc.Fwd);
            const V Face=std::abs(Scalar(Inc.Fwd,N))>std::abs(Scalar(Right,N))?Inc.Fwd:Right;
            const V C=Inc.Center+Face*std::copysign(Reach(Inc,Face),-Scalar(N,Face));
            const V Edge=Lateral(Face)*Reach(Inc,Lateral(Face));
            double Low=-1.,High=1.;
            auto Clip=[&](V Axis,double Limit)
            {
                const double Num=Limit-Scalar(C-Origin,Axis);
                const double Den=Scalar(Edge,Axis);
                if(Den>1.e-9)High=std::min(High,Num/Den);
                else if(Den< -1.e-9)Low=std::max(Low,Num/Den);
            };
            Clip(T,Span);Clip(-T,Span);Clip(N,.0001);
            const V Q=C+Edge*std::clamp(.5*(Low+High),-1.,1.);
            return Q-N*(.5*Scalar(Q-Origin,N));
        }
        double InvMass(const FObstacle& A){return A.Mass>0.?1./A.Mass:0.;}
        double InvYaw(const FObstacle& A)
        {
            if(A.Mass<=0.)return 0.;
            const double Derived=A.Mass*(A.HalfLength*A.HalfLength+A.HalfWidth*A.HalfWidth)/3.;
            return 1./std::max(1.,A.Inertia>0.?A.Inertia:Derived);
        }
        FContact Record(FObstacle& A,int32 OtherId,V Point,V N,double Depth,double Closing,double J,double Scuff)
        {
            FContact Hit;
            Hit.OtherId=OtherId;
            Hit.Point=Point;
            Hit.Local=V(Scalar(Point-A.Center,A.Fwd),Wedge(A.Fwd,Point-A.Center));
            Hit.Normal=N;
            Hit.Depth=Depth;
            Hit.Closing=Closing;
            Hit.Impulse=J;
            Hit.DeltaV=J*InvMass(A);
            Hit.Scuff=Scuff;
            Hit.Touching=true;
            const double Fx=-Scalar(N,A.Fwd),Fy=-Wedge(A.Fwd,N);
            Hit.Side=std::abs(Fx)>=std::abs(Fy)?(Fx>0.?ESide::Front:ESide::Rear):(Fy>0.?ESide::Right:ESide::Left);
            if(!A.Contact.Touching||Hit.Impulse>A.Contact.Impulse)A.Contact=Hit;
            return Hit;
        }
    }

    double Clearance(const FObstacle& A,const FObstacle& B){return FindPlane(A,B).Gap;}

    FContact ResolvePair(FObstacle& A,FObstacle& B)
    {
        const double MA=InvMass(A), MB=InvMass(B);
        if(MA+MB<=0.)return {};
        const V D=A.Center-B.Center;
        const double Broad=A.HalfLength+A.HalfWidth+B.HalfLength+B.HalfWidth;
        if(std::abs(D.X)>Broad||std::abs(D.Y)>Broad)return {};
        const FPlane P=FindPlane(A,B);
        if(P.Gap>0.)return {};
        const V Point=Patch(A,B,P);
        const V RA=Point-A.Center-A.Fwd*A.COMOffset;
        const V RB=Point-B.Center-B.Fwd*B.COMOffset;
        const double IA=InvYaw(A), IB=InvYaw(B);
        auto Relative=[&](){return A.Velocity-B.Velocity+Lateral(RA)*A.YawRate-Lateral(RB)*B.YawRate;};
        auto Effective=[&](V Direction)
        {
            const double U=Wedge(RA,Direction),W=Wedge(RB,Direction);
            return MA+MB+U*U*IA+W*W*IB;
        };
        auto Apply=[&](V Impulse)
        {
            A.Velocity+=Impulse*MA;
            B.Velocity-=Impulse*MB;
            A.YawRate+=Wedge(RA,Impulse)*IA;
            B.YawRate-=Wedge(RB,Impulse)*IB;
        };
        const double Speed=std::max(0.,-Scalar(Relative(),P.N));
        double J=0.,Scuff=0.;
        if(Speed>.00001)
        {
            const double Bounce=std::clamp(std::min(A.Restitution,B.Restitution),0.,.85)*std::clamp((Speed-.45)/1.5,0.,1.);
            J=(1.+Bounce)*Speed/Effective(P.N);
            Apply(P.N*J);
            const V T=Lateral(P.N);
            const double Friction=std::sqrt(std::max(0.,A.Friction*B.Friction))*J;
            const double Slide=Scalar(Relative(),T);
            const double Drag=std::clamp(-Slide/Effective(T),-Friction,Friction);
            Apply(T*Drag);
            // Integrate dissipated sliding work through the tangential
            // impulse. The paint can rub through without crushing a rail.
            const double Work=std::abs(Drag*.5*(Slide+Scalar(Relative(),T)));
            if(J>95.&&std::abs(Slide)>1.35)
                Scuff=.12*(1.-std::exp(-std::max(0.,Work-37.)*.00092));
        }
        const FContact Result=Record(A,B.Id,Point,P.N,-P.Gap,Speed,J,Scuff);
        Record(B,A.Id,Point,-P.N,-P.Gap,Speed,J,Scuff);
        // Never feed overlap correction into velocity. This keeps a stopped car
        // against a wall from gaining energy from tiny tire or grade inputs.
        const V Separation=P.N*((-P.Gap+.00002)/(MA+MB));
        A.Center+=Separation*MA;
        B.Center-=Separation*MB;
        return Result;
    }
}
