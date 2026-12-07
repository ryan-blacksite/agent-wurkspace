// The contract's light rule in one place (contract/README "Lights"):
// offline dark, idle dim, working full, waiting desk lamp. An office that is not lit
// (no heartbeat in the last 5 minutes) is dark whatever its status says.
#pragma once

#include "CoreMinimal.h"

struct FWurkitOfficeLightLevel
{
	/** Share of the light's own intensity, as set in the editor. 0 is off. */
	float Brightness = 0.0f;

	/** Colour temperature in kelvin: cool office light, or a warm desk lamp. */
	float Kelvin = 4000.0f;

	bool operator==(const FWurkitOfficeLightLevel& Other) const
	{
		return FMath::IsNearlyEqual(Brightness, Other.Brightness) && FMath::IsNearlyEqual(Kelvin, Other.Kelvin);
	}
};

namespace WurkitOfficeLighting
{
	inline FWurkitOfficeLightLevel ForState(const FString& Status, bool bLit)
	{
		FWurkitOfficeLightLevel Level;
		if (!bLit)
		{
			return Level;   // stale or never seen: dark
		}
		if (Status == TEXT("working"))
		{
			Level.Brightness = 1.0f;
			Level.Kelvin = 4000.0f;
		}
		else if (Status == TEXT("idle"))
		{
			Level.Brightness = 0.25f;
			Level.Kelvin = 4000.0f;
		}
		else if (Status == TEXT("waiting"))
		{
			Level.Brightness = 0.35f;
			Level.Kelvin = 2700.0f;
		}
		return Level;   // offline or anything unknown: dark
	}
}
