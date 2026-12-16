#pragma once

struct FTehran;
class UStaticMeshComponent;

namespace Cedar
{
    // Call when starting free drive. Meshes stay pinned by the director.
    void PrimePanelDamage(FTehran& City);
    // Call before writing CPD 8..15. Returns false for unsupported hulls
    // or a development build where the panel meshes have not been baked.
    bool SetPanelDamage(UStaticMeshComponent* Body,bool Damage);
    // Run once after the frame's FRide::Pose and TrafficDraw calls.
    // Reads the fresh roadbed fit before adding unsprung motion.
    void PoseStreetCars(FTehran& City);
    // Restore the stock body when leaving free drive for another mode.
    void RestoreStreetCar(FTehran& City);
}
