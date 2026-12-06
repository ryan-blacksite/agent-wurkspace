// Purpose: draws one frame of the corner map: the panel, the floor picker, every office and room,
// the search results and the dot for where the camera is.
// Owns: the view description (rectangles, labels, colours) and the drawing. It does not read state
// from the game, does not handle input and does not decide where a click goes.
// Notes: the widget builds the view each tick; this file only paints what it is handed, which keeps
// drawing cheap and makes the layout testable by eye.
#pragma once

#include "CoreMinimal.h"

struct FGeometry;
class FSlateWindowElementList;

/** One office or room on the map. */
struct FWurkitMinimapTile
{
	FBox2D Rect = FBox2D(ForceInit);
	FString Label;
	FLinearColor Colour = FLinearColor::White;
	FName ActorName;
	FString AgentId;
	FString RoomId;
	int32 Floor = 1;
	bool bIsRoom = false;
	bool bHovered = false;
	bool bShowLabel = false;
};

/** One number in the floor picker. */
struct FWurkitMinimapFloorChip
{
	FBox2D Rect = FBox2D(ForceInit);
	int32 Floor = 1;
	bool bIsCurrent = false;
	bool bHovered = false;
	bool bHasGeometry = true;
};

/** One clickable row in the search results. */
struct FWurkitMinimapMatchRow
{
	FBox2D Rect = FBox2D(ForceInit);
	FString Label;
	FString AgentId;
	FString RoomId;
	int32 Floor = 1;
};

/** Everything the painter needs for one frame, in widget-local pixels. */
struct FWurkitMinimapView
{
	FBox2D Panel = FBox2D(ForceInit);
	FBox2D Map = FBox2D(ForceInit);
	TArray<FWurkitMinimapTile> Tiles;
	TArray<FWurkitMinimapFloorChip> Chips;
	TArray<FWurkitMinimapMatchRow> MatchRows;
	FVector2D CameraPoint = FVector2D::ZeroVector;
	bool bHasCamera = false;
	FString FloorTitle;
	FString SearchText;
	/** Shown in place of the map when there is nothing to draw, for example "waiting for the feed". */
	FString Note;
};

namespace FWurkitMinimapPainter
{
	/** Draws the whole minimap and returns the highest layer it used. */
	int32 Paint(const FWurkitMinimapView& View, const FGeometry& AllottedGeometry,
		FSlateWindowElementList& OutDrawElements, int32 LayerId);
}
