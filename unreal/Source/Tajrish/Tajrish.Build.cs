using UnrealBuildTool;
public class Tajrish : ModuleRules
{
    public Tajrish(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        bUseUnity = false;
        PrivateDependencyModuleNames.AddRange(new string[] { "ChaosVehiclesCore", "Chaos" });
        PublicDependencyModuleNames.AddRange(new string[] { "Core","CoreUObject","Engine","InputCore","Slate","SlateCore","Json","ImageWrapper","ImageCore","RenderCore","RHI","AudioMixer","Projects","ApplicationCore","DeveloperSettings","HairStrandsCore","StrandMotion" });
        if (Target.bBuildEditor) {
            PrivateDependencyModuleNames.AddRange(new string[] { "UnrealEd","MeshDescription","StaticMeshDescription","AssetRegistry","MeshUtilitiesCommon" });
        }
    }
}
