// The plugin's only module. Without this line Unreal loads the DLL but can't find the module's entry
// point and reports "module 'WurkitMinimap' could not be initialized successfully after it was loaded".
#include "Modules/ModuleManager.h"

IMPLEMENT_MODULE(FDefaultModuleImpl, WurkitMinimap)
