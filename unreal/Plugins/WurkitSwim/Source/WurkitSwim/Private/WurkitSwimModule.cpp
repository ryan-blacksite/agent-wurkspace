// Purpose: the plugin's module entry: nothing loads or unloads beyond the default module.
// Owns: the module registration only. All behaviour lives in UWurkitSwimSubsystem.

#include "Modules/ModuleManager.h"

IMPLEMENT_MODULE(FDefaultModuleImpl, WurkitSwim)
