// Purpose: the one piece of maths the minimap needs: turning a spot on Bridget's floor into a spot
// on the little map, keeping the building's shape (no stretching) and keeping north up.
// Owns: world-to-map projection and the map's aspect fit. No actors, no drawing, no state beyond
// the bounds and the pixel size it was given.
// Notes: Unreal's +Y is north here, so map Y counts downward from the top. If the bounds are
// empty the projection says it is invalid instead of drawing everything at zero.
#pragma once

#include "CoreMinimal.h"

struct FWurkitMinimapProjection
{
	/** Returns false until both a real footprint and a real map size have been set. */
	bool IsValid() const
	{
		return bValid;
	}

	/** Bridget's floor footprint in world X/Y, normally the bounds of the floor_<n> actor. */
	void SetWorldBounds(const FVector2D& InMin, const FVector2D& InMax)
	{
		WorldMin = FVector2D(FMath::Min(InMin.X, InMax.X), FMath::Min(InMin.Y, InMax.Y));
		WorldMax = FVector2D(FMath::Max(InMin.X, InMax.X), FMath::Max(InMin.Y, InMax.Y));
		Refresh();
	}

	/** Size of the square of screen the map is allowed to fill. */
	void SetMapSize(const FVector2D& InSize)
	{
		MapSize = FVector2D(FMath::Max(InSize.X, 0.0f), FMath::Max(InSize.Y, 0.0f));
		Refresh();
	}

	/** Uniform scale, so a long thin floor stays long and thin. */
	float GetScale() const
	{
		return Scale;
	}

	/** World point to map point. Y is flipped so north is up. */
	FVector2D WorldToMap(const FVector2D& World) const
	{
		if (!bValid)
		{
			return FVector2D::ZeroVector;
		}
		return FVector2D(
			Offset.X + (World.X - WorldMin.X) * Scale,
			Offset.Y + (WorldMax.Y - World.Y) * Scale);
	}

	/** World footprint to map rectangle, useful for an office or a room. */
	FBox2D WorldToMapRect(const FBox2D& World) const
	{
		const FVector2D A = WorldToMap(FVector2D(World.Min.X, World.Max.Y)); // north-west corner
		const FVector2D B = WorldToMap(FVector2D(World.Max.X, World.Min.Y)); // south-east corner
		return FBox2D(FVector2D(FMath::Min(A.X, B.X), FMath::Min(A.Y, B.Y)),
			FVector2D(FMath::Max(A.X, B.X), FMath::Max(A.Y, B.Y)));
	}

	/**
	 * Where the camera sits on this floor. A camera above the roof still projects by X/Y; one that
	 * has wandered outside the footprint is reported as outside, so the dot is not drawn somewhere
	 * misleading.
	 */
	bool TryWorldToMap(const FVector2D& World, FVector2D& OutMapPoint) const
	{
		if (!bValid)
		{
			return false;
		}
		OutMapPoint = WorldToMap(World);
		return World.X >= WorldMin.X && World.X <= WorldMax.X && World.Y >= WorldMin.Y && World.Y <= WorldMax.Y;
	}

private:
	/** Recomputes the scale and the centring offset after either bound changes. */
	void Refresh()
	{
		const FVector2D Size = WorldMax - WorldMin;
		bValid = Size.X > 1.0f && Size.Y > 1.0f && MapSize.X > 1.0f && MapSize.Y > 1.0f;
		if (!bValid)
		{
			Scale = 0.0f;
			Offset = FVector2D::ZeroVector;
			return;
		}
		Scale = FMath::Min(MapSize.X / Size.X, MapSize.Y / Size.Y);
		Offset = (MapSize - Size * Scale) * 0.5f;
	}

	FVector2D WorldMin = FVector2D::ZeroVector;
	FVector2D WorldMax = FVector2D::ZeroVector;
	FVector2D MapSize = FVector2D::ZeroVector;
	FVector2D Offset = FVector2D::ZeroVector;
	float Scale = 0.0f;
	bool bValid = false;
};
