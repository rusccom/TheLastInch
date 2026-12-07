using UnrealBuildTool;

// Editor-only tooling driven by the map build scripts in Scripts/.
public class TheLastInchEditor : ModuleRules
{
	public TheLastInchEditor(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		PrivateIncludePaths.Add(ModuleDirectory);
		PublicDependencyModuleNames.AddRange(new[] { "Core", "CoreUObject", "Engine" });
		PrivateDependencyModuleNames.AddRange(new[] { "Landscape", "UnrealEd" });
	}
}
