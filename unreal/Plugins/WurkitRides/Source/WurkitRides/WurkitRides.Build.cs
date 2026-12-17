// Module rules for the ride system: Engine for actors and traces, InputCore for the E key.
using UnrealBuildTool;

public class WurkitRides : ModuleRules
{
	public WurkitRides(ReadOnlyTargetRules Target) : base(Target)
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
			"InputCore"
		});
	}
}
