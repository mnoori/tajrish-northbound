using UnrealBuildTool;
public class TajrishEditorTarget : TargetRules
{
    public TajrishEditorTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Editor;
        DefaultBuildSettings = BuildSettingsVersion.V8;
        IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_9;
        ExtraModuleNames.Add("Tajrish");
    }
}
