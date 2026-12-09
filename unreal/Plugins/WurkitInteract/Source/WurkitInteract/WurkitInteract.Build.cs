// Module rules for office interaction: Engine for the world and collision queries, Slate for the hint line.
using UnrealBuildTool;

public class WurkitInteract : ModuleRules
{
	public WurkitInteract(ReadOnlyTargetRules Target) : base(Target)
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
