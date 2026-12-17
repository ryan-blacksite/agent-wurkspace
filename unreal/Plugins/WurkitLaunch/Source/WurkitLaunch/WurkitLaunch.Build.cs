// Module rules for the launch spot: Core and Engine only.
using UnrealBuildTool;

public class WurkitLaunch : ModuleRules
{
	public WurkitLaunch(ReadOnlyTargetRules Target) : base(Target)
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
