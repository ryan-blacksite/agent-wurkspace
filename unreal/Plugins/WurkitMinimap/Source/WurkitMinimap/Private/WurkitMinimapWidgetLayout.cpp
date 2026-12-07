// Purpose: the minimap's layout and colours: panel, chips, floor plan, search rows, status colours.
// Owns: where everything sits inside the widget and how a status turns into a colour.
// Notes: split from the widget's input code so each file stays small; it defines methods of
// UWurkitMinimapWidget declared in WurkitMinimapWidget.h.

#include "WurkitMinimapWidget.h"

#include "WurkitMinimapProjection.h"
#include "WurkitMinimapSubsystem.h"

namespace
{
	// Contract status presentation: offline dark, idle dim, working full, waiting desk lamp.
	const FLinearColor OfflineColour(0.16f, 0.17f, 0.19f, 1.0f);
	const FLinearColor IdleColour(0.40f, 0.42f, 0.46f, 1.0f);
	const FLinearColor WorkingColour(0.93f, 0.90f, 0.78f, 1.0f);
	const FLinearColor WaitingColour(0.88f, 0.63f, 0.26f, 1.0f);
	const FLinearColor MeetingRoomColour(0.28f, 0.34f, 0.44f, 1.0f);
	const FLinearColor LoungeColour(0.25f, 0.40f, 0.32f, 1.0f);
	const FLinearColor UnlitScale(0.45f, 0.45f, 0.45f, 1.0f);

	constexpr float PanelPadding = 8.0f;
	constexpr float ChipWidth = 24.0f;
	constexpr float ChipHeight = 16.0f;
	constexpr float ChipGap = 5.0f;
	constexpr float RowHeight = 17.0f;
	constexpr int32 MaxSearchRows = 5;

	FBox2D ShiftRect(const FBox2D& Rect, const FVector2D& Offset)
	{
		return FBox2D(Rect.Min + Offset, Rect.Max + Offset);
	}
} // namespace

FLinearColor UWurkitMinimapWidget::ColourForOffice(const FWurkitMinimapOffice& Office) const
{
	FLinearColor Colour = OfflineColour;
	switch (Office.Status)
	{
	case EWurkitOfficeStatus::Idle:
		Colour = IdleColour;
		break;
	case EWurkitOfficeStatus::Working:
		Colour = WorkingColour;
		break;
	case EWurkitOfficeStatus::Waiting:
		Colour = WaitingColour;
		break;
	case EWurkitOfficeStatus::Offline:
	default:
		Colour = OfflineColour;
		break;
	}
	// A stale heartbeat means the room is dark whatever the last status said.
	if (!Office.bLit)
	{
		Colour = FLinearColor(Colour.R * UnlitScale.R, Colour.G * UnlitScale.G, Colour.B * UnlitScale.B, 1.0f);
	}
	return Colour;
}

// _______________________________________________
//                    LAYOUT
// _______________________________________________
// Chips across the top, the floor plan under them, the search line at the bottom.

void UWurkitMinimapWidget::UpdateCameraMarker()
{
	if (!bHasLayoutCache)
	{
		return;
	}
	UWurkitMinimapSubsystem* InMinimap = GetMinimap();
	if (InMinimap == nullptr)
	{
		return;
	}
	FVector2D CameraWorld;
	if (!InMinimap->GetCameraWorldLocation(CameraWorld))
	{
		return;
	}
	if (CameraWorld.Equals(LastCameraWorld, 0.5f))
	{
		return;
	}
	LastCameraWorld = CameraWorld;

	FWurkitMinimapProjection Projection;
	Projection.SetWorldBounds(CachedFootprintMin, CachedFootprintMax);
	Projection.SetMapSize(CachedMapRect.GetSize());
	FVector2D CameraPoint;
	if (Projection.TryWorldToMap(CameraWorld, CameraPoint))
	{
		View.CameraPoint = CameraPoint + CachedMapRect.Min;
		View.bHasCamera = true;
	}
	else
	{
		View.bHasCamera = false;
	}
	Invalidate(EInvalidateWidgetReason::Paint);
}

void UWurkitMinimapWidget::BuildView(const FVector2D& WidgetSize)
{
	View = FWurkitMinimapView();
	LastWidgetSize = WidgetSize;
	bViewDirty = false;
	bHasLayoutCache = false;
	View.SearchText = SearchQuery;

	if (WidgetSize.X < 140.0f || WidgetSize.Y < 120.0f)
	{
		View.Note = TEXT("Too small to draw");
		return;
	}
	View.Panel = FBox2D(FVector2D::ZeroVector, WidgetSize);

	UWurkitMinimapSubsystem* InMinimap = GetMinimap();
	if (InMinimap == nullptr)
	{
		View.Note = TEXT("Minimap is not connected");
		return;
	}
	InMinimap->EnsureGeometryReady();

	const int32 Floor = InMinimap->GetCurrentFloor();
	View.FloorTitle = FString::Printf(TEXT("Floor %d"), Floor);

	// Floor picker chips.
	const float ChipY = View.Panel.Min.Y + 7.0f;
	float ChipX = View.Panel.Min.X + PanelPadding;
	for (const int32 FloorNumber : InMinimap->GetFloorNumbers())
	{
		FWurkitMinimapFloorChip Chip;
		Chip.Rect = FBox2D(FVector2D(ChipX, ChipY), FVector2D(ChipX + ChipWidth, ChipY + ChipHeight));
		Chip.Floor = FloorNumber;
		Chip.bIsCurrent = FloorNumber == Floor;
		Chip.bHasGeometry = InMinimap->HasFloorGeometry(FloorNumber);
		View.Chips.Add(Chip);
		ChipX += ChipWidth + ChipGap;
	}

	const float MapTop = ChipY + ChipHeight + 14.0f;
	const float MapBottom = View.Panel.Max.Y - 22.0f;
	View.Map = FBox2D(
		FVector2D(View.Panel.Min.X + PanelPadding, MapTop),
		FVector2D(View.Panel.Max.X - PanelPadding, MapBottom));
	if (View.Map.GetSize().X < 20.0f || View.Map.GetSize().Y < 20.0f)
	{
		View.Note = TEXT("Too small to draw");
		return;
	}

	FVector2D FootprintMin = FVector2D::ZeroVector;
	FVector2D FootprintMax = FVector2D::ZeroVector;
	if (!InMinimap->GetFloorFootprint(Floor, FootprintMin, FootprintMax))
	{
		View.Note = FString::Printf(TEXT("Floor %d is still loading"), Floor);
		return;
	}

	FWurkitMinimapProjection Projection;
	Projection.SetWorldBounds(FootprintMin, FootprintMax);
	Projection.SetMapSize(View.Map.GetSize());
	if (!Projection.IsValid())
	{
		View.Note = TEXT("This floor has no size yet");
		return;
	}

	FWurkitMinimapFloor FloorData;
	if (!InMinimap->GetFloor(Floor, FloorData))
	{
		View.Note = TEXT("Waiting for the office feed");
		return;
	}

	const FVector2D MapOrigin = View.Map.Min;
	const TArray<FWurkitMinimapMatchRow> Matches = FindMatches();
	TSet<FString> MatchedAgents;
	TSet<FString> MatchedRooms;
	for (const FWurkitMinimapMatchRow& Match : Matches)
	{
		MatchedAgents.Add(Match.AgentId);
		MatchedRooms.Add(Match.RoomId);
	}

	// Rooms first, so an office drawn over an adjacent room edge stays readable.
	for (const FWurkitMinimapRoom& Room : FloorData.Rooms)
	{
		FBox2D WorldRect;
		if (!InMinimap->GetRoomWorldRect(Room.RoomId, WorldRect))
		{
			continue;
		}
		FWurkitMinimapTile Tile;
		Tile.Rect = ShiftRect(Projection.WorldToMapRect(WorldRect), MapOrigin);
		Tile.Colour = Room.Kind == EWurkitRoomKind::Lounge ? LoungeColour : MeetingRoomColour;
		Tile.Label = Room.Name;
		Tile.RoomId = Room.RoomId;
		Tile.Floor = Room.Floor;
		Tile.bIsRoom = true;
		Tile.bHovered = HoveredRoomId == Room.RoomId;
		Tile.bShowLabel = Tile.Rect.GetSize().X > 36.0f;
		if (!SearchQuery.IsEmpty() && !MatchedRooms.Contains(Room.RoomId))
		{
			Tile.Colour = FLinearColor(Tile.Colour.R * 0.35f, Tile.Colour.G * 0.35f, Tile.Colour.B * 0.35f, 1.0f);
		}
		View.Tiles.Add(Tile);
	}

	for (const FWurkitMinimapOffice& Office : FloorData.Offices)
	{
		FBox2D WorldRect;
		if (!InMinimap->GetOfficeWorldRect(Office.AgentId, WorldRect))
		{
			continue;
		}
		FWurkitMinimapTile Tile;
		Tile.Rect = ShiftRect(Projection.WorldToMapRect(WorldRect), MapOrigin);
		Tile.Colour = ColourForOffice(Office);
		Tile.Label = Office.Name;
		Tile.ActorName = Office.OfficeActorName;
		Tile.AgentId = Office.AgentId;
		Tile.Floor = Office.Floor;
		Tile.bHovered = HoveredAgentId == Office.AgentId;
		Tile.bShowLabel = Tile.Rect.GetSize().X > 30.0f && Tile.Rect.GetSize().Y > 11.0f;
		if (!SearchQuery.IsEmpty() && !MatchedAgents.Contains(Office.AgentId))
		{
			Tile.Colour = FLinearColor(Tile.Colour.R * 0.35f, Tile.Colour.G * 0.35f, Tile.Colour.B * 0.35f, 1.0f);
		}
		View.Tiles.Add(Tile);
	}

	FVector2D CameraWorld;
	FVector2D CameraPoint;
	if (InMinimap->GetCameraWorldLocation(CameraWorld) && Projection.TryWorldToMap(CameraWorld, CameraPoint))
	{
		View.CameraPoint = CameraPoint + MapOrigin;
		View.bHasCamera = true;
		LastCameraWorld = CameraWorld;
	}
	else
	{
		LastCameraWorld = FVector2D(FLT_MAX, FLT_MAX);
	}
	CachedFootprintMin = FootprintMin;
	CachedFootprintMax = FootprintMax;
	CachedMapRect = View.Map;
	bHasLayoutCache = true;

	// Search rows sit over the bottom of the map, newest match first.
	const int32 RowCount = FMath::Min(Matches.Num(), MaxSearchRows);
	float RowY = View.Map.Max.Y - RowHeight * RowCount - 3.0f;
	for (int32 Index = 0; Index < RowCount; ++Index)
	{
		FWurkitMinimapMatchRow Row = Matches[Index];
		Row.Rect = FBox2D(
			FVector2D(View.Map.Min.X + 3.0f, RowY),
			FVector2D(View.Map.Max.X - 3.0f, RowY + RowHeight - 2.0f));
		View.MatchRows.Add(Row);
		RowY += RowHeight;
	}
}

TArray<FWurkitMinimapMatchRow> UWurkitMinimapWidget::FindMatches()
{
	TArray<FWurkitMinimapMatchRow> Matches;
	UWurkitMinimapSubsystem* InMinimap = GetMinimap();
	const FString Query = SearchQuery.TrimStartAndEnd();
	if (InMinimap == nullptr || Query.IsEmpty())
	{
		return Matches;
	}

	for (const FWurkitMinimapOffice& Office : InMinimap->GetAllOffices())
	{
		if (Matches.Num() >= MaxSearchRows)
		{
			break;
		}
		if (Office.Name.Contains(Query, ESearchCase::IgnoreCase) || Office.AgentId.Contains(Query, ESearchCase::IgnoreCase))
		{
			FWurkitMinimapMatchRow& Row = Matches.AddDefaulted_GetRef();
			Row.Label = FString::Printf(TEXT("%s  ·  floor %d"), *Office.Name, Office.Floor);
			Row.AgentId = Office.AgentId;
			Row.Floor = Office.Floor;
		}
	}
	for (const FWurkitMinimapRoom& Room : InMinimap->GetAllRooms())
	{
		if (Matches.Num() >= MaxSearchRows)
		{
			break;
		}
		if (Room.Name.Contains(Query, ESearchCase::IgnoreCase))
		{
			FWurkitMinimapMatchRow& Row = Matches.AddDefaulted_GetRef();
			Row.Label = FString::Printf(TEXT("%s  ·  floor %d"), *Room.Name, Room.Floor);
			Row.RoomId = Room.RoomId;
			Row.Floor = Room.Floor;
		}
	}
	return Matches;
}

