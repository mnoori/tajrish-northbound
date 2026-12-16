using UnrealBuildTool;

public class StrandMotion : ModuleRules
{
    public StrandMotion(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(new string[]{"Core","CoreUObject","Engine","HairStrandsCore"});
        PrivateDependencyModuleNames.AddRange(new string[]{"RHI","RenderCore","Renderer"});
    }
}
