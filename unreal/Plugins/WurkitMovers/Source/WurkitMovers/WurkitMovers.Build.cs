// Module rules for the movers: Engine for the world, actors and collision queries,
// Slate for the lift hint line. Runtime only, no editor modules.
using UnrealBuildTool;

public class WurkitMovers : ModuleRules
{
	public WurkitMovers(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;

		PublicDependencyModuleNames.AddRange(new string[]
		{
			"Core",
			"CoreUObject",
			"Engine"
		});

		PrivateDependencyModuleNames.AddRange(new string[]
		{
			"InputCore",
			"Slate",
			"SlateCore"
		});
	}
}
