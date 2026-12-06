// Purpose: the plugin's log category, shared by the files that report problems.
// Owns: the declaration only; the category itself is defined once in WurkitMinimapSubsystem.cpp.
// Notes: every problem the map reports is an error, never a quiet warning (EH-1).
#pragma once

#include "CoreMinimal.h"
#include "Logging/LogMacros.h"

DECLARE_LOG_CATEGORY_EXTERN(LogWurkitMinimap, Log, All);
