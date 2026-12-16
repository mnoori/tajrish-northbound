#pragma once
#include "CoreMinimal.h"

// Positions use the same metric world as FValiasr. All angles are radians.
// X is forward and Y right in a local frame. Wheel order follows Roadbed.
namespace Cedar
{
    inline constexpr double MassKg = 1375.;
    inline constexpr double InertiaKgM2 = 2200.;
    inline constexpr double Axle = 1.327;
    inline constexpr double TrackHalf = .743;
    inline constexpr double Radius = .302;
    inline constexpr double COMForward = .21232;
    inline constexpr double COMHeight = .54;
    inline constexpr double CarHalfLength = 2.22;
    inline constexpr double CarHalfWidth = .883;

    enum class ESide : uint8 { Front, Right, Rear, Left };
    struct FContact
    {
        int32 OtherId = -1;
        FVector2D Point = FVector2D::ZeroVector;   // world
        FVector2D Local = FVector2D::ZeroVector;   // relative to this car's geometric center
        FVector2D Normal = FVector2D::ZeroVector;  // impulse direction on this car
        double Impulse = 0.;                       // normal, N s
        double Closing = 0.;                       // normal approach speed, m/s
        double DeltaV = 0.;                        // impulse / this body's mass
        double Scuff = 0.;                         // paint rubbed by sliding contact, [0,.12]
        double Depth = 0.;                         // penetration before correction, m
        ESide Side = ESide::Front;
        bool Touching = false;
    };
    struct FObstacle
    {
        int32 Id = -1;
        FVector2D Center = FVector2D::ZeroVector;
        FVector2D Fwd = FVector2D(1.,0.);          // unit vector
        FVector2D Velocity = FVector2D::ZeroVector; // world velocity of center of mass
        double HalfLength = CarHalfLength;
        double HalfWidth = CarHalfWidth;
        double Mass = 0.;                          // zero gives infinite mass
        double Inertia = 0.;                       // yaw, kg m^2, zero derives it from dimensions
        double YawRate = 0.;
        double COMOffset = 0.;                     // meters forward from geometric center
        double Friction = .42;
        double Restitution = .12;
        FContact Contact;                          // largest impulse on this body this tick
    };

    // Resolve already advanced poses in place. Returns the contact on A.
    // Reuse the same arrays for chained impacts. Clear Contact once per fixed tick.
    FContact ResolvePair(FObstacle& A, FObstacle& B);
    double Clearance(const FObstacle& A, const FObstacle& B);  // negative if overlapping
    double SteeringLimit(double SpeedMps);                     // tire angle at axle midpoint
    bool RunTests(const FString& OutputPath);                  // one TSV file, true on all checks

    struct FControls
    {
        double Gas = 0., Brake = 0., Steer = 0., Handbrake = 0.;
        bool Reverse = false;   // negative driveline torque, Brake always opposes motion
        double Wet = 0.;        // road water fraction, [0,1]
    };
    struct FSurface
    {
        FVector GradeWorld = FVector::ZeroVector;  // X = dz/dx, Y = dz/dy
        double Height = 0.;                          // road elevation under center
        double Grip = 1.;
        double WheelGrip[4] = {1.,1.,1.,1.};        // surface multiplier per contact patch
        double Bump[4] = {};                         // optional residual heights off fitted plane
    };

    struct FState
    {
        FVector Position = FVector::ZeroVector;      // at the ground below geometric center
        double Yaw = 0.;
        FVector Velocity = FVector::ZeroVector;      // world velocity at center of mass
        double ForwardSpeed = 0., SideSpeed = 0., YawRate = 0.;
        double Steer = 0., RPM = 825.;
        int32 Gear = 1;
        double Accel = 0., Lat = 0.;                 // filtered longitudinal and lateral m/s^2
        double Roll = 0., Pitch = 0.;                // sprung body motion, road attitude excluded
        double WheelAngle[4] = {}, WheelSteer[4] = {}, Suspension[4] = {};
        double WheelOmega[4] = {}, Load[4] = {}, SlipRatio[4] = {}, SlipAngle[4] = {};
        double Travel = 0., WheelDistance = 0.;      // absolute travel and signed wheel travel
        double Damage = 0., Alignment = 0., Hit = 0.;
        double Panel[4] = {};                        // normalized, indexed by ESide
        double EngineDamage = 0., SteeringDamage = 0.;
        double Skid = 0.;
        bool ABS = false, TCS = false;
        FContact Contact;                            // strongest contact this tick
    };

    class FDrive
    {
    public:
        FState State;
        void Reset(FVector GroundXYZ, double YawRadians, double SpeedMps = 0.);
        void Repair();
        FObstacle Body() const;
        // Obstacles are at their END-of-tick locations. Only collision deltas are
        // committed to them. Obstacles never replace the route or the ground query.
        void Step(double Dt, const FControls& Controls, const FSurface& Surface, TArray<FObstacle>& Obstacles);
    private:
        double RollRate = 0., PitchRate = 0., Throttle = 0., BrakePressure = 0.;
        double ShiftTime = 0., ShiftLock = 0., TireScrub = 0.;
        double LongLoad = 0., CrossLoad = 0.;
        double WheelCompressionRate[4] = {}, LongSlip[4] = {}, SideSlip[4] = {};
        double LastBump[4] = {}, ABSFactor[4] = {1.,1.,1.,1.};
        double Traction = 1.;
        void Forces(double H, const FControls& Controls, const FSurface& Surface);
        void Impact(const FContact& Contact);
    };
}
