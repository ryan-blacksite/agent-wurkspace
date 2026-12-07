// Module rules for the live feed: HTTP for the Office Service, Json for its payloads.
using UnrealBuildTool;

public class WurkitLiveFeed : ModuleRules
{
	public WurkitLiveFeed(ReadOnlyTargetRules Target) : base(Target)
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
			"HTTP",
			"Json"
		});
	}
}
