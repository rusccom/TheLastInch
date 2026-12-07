using UnrealBuildTool;

public class TheLastInchTarget : TargetRules
{
	public TheLastInchTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Game;
		DefaultBuildSettings = BuildSettingsVersion.V7;
		IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_8;
		ExtraModuleNames.Add("TheLastInch");
	}
}
