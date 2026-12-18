// Module rules for swimming: Engine for the world, the pawn and its movement component,
// InputCore for reading the visitor's keys. No editor-only modules in the runtime module.
using UnrealBuildTool;

public class WurkitSwim : ModuleRules
{
	public WurkitSwim(ReadOnlyTargetRules Target) : base(Target)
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
