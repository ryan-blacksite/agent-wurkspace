// Purpose: the small plain structs the swim subsystem keeps for the water it found in the level.
// Owns: data only: water boxes, wave zones, current chains and surf waves.
// Notes: the actors are weak pointers: the water belongs to the level, and this plugin never
// changes, moves or deletes it.

#pragma once

#include "CoreMinimal.h"
#include "Math/Box2D.h"

/** One hidden, no-collision box actor tagged WurkSwim: its top is the surface, its bottom the floor. */
struct FWurkitSwimVolume
{
	TWeakObjectPtr<AActor> Actor;
	FBox Bounds = FBox(FVector::ZeroVector, FVector::ZeroVector);
	float SurfaceZ = 0.f;
	float FloorZ = 0.f;
};

/** One actor tagged WurkWaves: the water over its footprint rises and falls. */
struct FWurkitWaveZone
{
	TWeakObjectPtr<AActor> Actor;
	FBox2D Area = FBox2D(FVector2D::ZeroVector, FVector2D::ZeroVector);
	FVector2D Direction = FVector2D(1.f, 0.f);
	float Amplitude = 50.f;
	float Period = 8.f;
	float Wavelength = 1500.f;
	float Phase = 0.f;
};

/** One river's WurkCurrent points in i: order. A loop joins its last point back to its first. */
struct FWurkitCurrentChain
{
	TArray<FVector> Points;
	bool bLoop = false;
	float Speed = 120.f;
};

/** One actor tagged WurkSurf: a standing wave the visitor rides on a board. */
struct FWurkitSurfWave
{
	TWeakObjectPtr<AActor> Actor;
	FBox Bounds = FBox(FVector::ZeroVector, FVector::ZeroVector);
	FVector2D RideDirection = FVector2D(1.f, 0.f);
	float CrestZ = 0.f;
	float Speed = 350.f;
};
