// Module rules for ship voyages: world queries, characters and text boards. Runtime only.
using UnrealBuildTool;

public class WurkitVoyage : ModuleRules
{
	public WurkitVoyage(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;

		PublicDependencyModuleNames.AddRange(new string[]
		{
			"Core",
			"CoreUObject",
			"Engine"
		});
	}
}
