// Purpose: module rules for the Wurkit minimap plugin. Lists the engine modules the map needs.
// Owns: dependency declarations only. No code belongs in this file.
// Notes: UMG and Slate for the corner widget, Json for reading the live-state contract payloads.

using UnrealBuildTool;

public class WurkitMinimap : ModuleRules
{
	public WurkitMinimap(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;

		PublicDependencyModuleNames.AddRange(new string[]
		{
			"Core",
			"CoreUObject",
			"Engine",
			"UMG",
			"Slate",
			"SlateCore",
			"Json"
		});

		PrivateDependencyModuleNames.AddRange(new string[]
		{
			"InputCore",
			"Projects"
		});
	}
}
