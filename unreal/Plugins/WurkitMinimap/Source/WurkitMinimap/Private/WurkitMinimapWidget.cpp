// Purpose: the minimap widget's input side: hover, clicks, the floor chips, typing and painting.
// Owns: which hook a click calls and when the layout is rebuilt. Layout and colours live in
// WurkitMinimapWidgetLayout.cpp.
// Notes: the widget is meant to sit in the bottom-right corner and be given anchors by the subsystem
// (see OpenMinimap), so it never covers the building with an invisible full-screen layer.

#include "WurkitMinimapWidget.h"

#include "Blueprint/WidgetTree.h"
#include "Components/CanvasPanel.h"
#include "InputCoreTypes.h"
#include "WurkitMinimapSubsystem.h"

namespace
{
	bool RectContains(const FBox2D& Rect, const FVector2D& Point)
	{
		return Point.X >= Rect.Min.X && Point.X <= Rect.Max.X && Point.Y >= Rect.Min.Y && Point.Y <= Rect.Max.Y;
	}
} // namespace

UWurkitMinimapWidget::UWurkitMinimapWidget(const FObjectInitializer& ObjectInitializer)
	: Super(ObjectInitializer)
{
}

TSharedRef<SWidget> UWurkitMinimapWidget::RebuildWidget()
{
	// A Blueprint subclass can supply its own tree. Without one, give the widget a canvas so it can
	// be created straight from this class during early testing.
	if (WidgetTree != nullptr && WidgetTree->RootWidget == nullptr)
	{
		UCanvasPanel* Root = WidgetTree->ConstructWidget<UCanvasPanel>(UCanvasPanel::StaticClass(), TEXT("MinimapRoot"));
		WidgetTree->RootWidget = Root;
	}
	return Super::RebuildWidget();
}

void UWurkitMinimapWidget::SetSubsystem(UWurkitMinimapSubsystem* InSubsystem)
{
	if (Minimap != InSubsystem)
	{
		if (Minimap != nullptr)
		{
			Minimap->OnStateChanged.RemoveDynamic(this, &UWurkitMinimapWidget::HandleStateChanged);
			Minimap->OnFloorChanged.RemoveDynamic(this, &UWurkitMinimapWidget::HandleFloorChanged);
		}
		Minimap = InSubsystem;
		bHasLayoutCache = false;
	}
	// Reopened widgets keep the same subsystem pointer but lost delegates in NativeDestruct.
	Subscribe(Minimap);
	bViewDirty = true;
}

void UWurkitMinimapWidget::Subscribe(UWurkitMinimapSubsystem* InMinimap)
{
	if (InMinimap == nullptr)
	{
		return;
	}
	InMinimap->OnStateChanged.AddUniqueDynamic(this, &UWurkitMinimapWidget::HandleStateChanged);
	InMinimap->OnFloorChanged.AddUniqueDynamic(this, &UWurkitMinimapWidget::HandleFloorChanged);
}

void UWurkitMinimapWidget::NativeConstruct()
{
	Super::NativeConstruct();
	// Visible, not the UMG default, so the corner actually takes clicks; focusable so names can be typed.
	SetVisibility(ESlateVisibility::Visible);
	SetIsFocusable(true);
	SetSubsystem(GetMinimap());
}

void UWurkitMinimapWidget::NativeDestruct()
{
	if (Minimap != nullptr)
	{
		Minimap->OnStateChanged.RemoveDynamic(this, &UWurkitMinimapWidget::HandleStateChanged);
		Minimap->OnFloorChanged.RemoveDynamic(this, &UWurkitMinimapWidget::HandleFloorChanged);
	}
	Super::NativeDestruct();
}

void UWurkitMinimapWidget::HandleStateChanged()
{
	bViewDirty = true;
}

void UWurkitMinimapWidget::HandleFloorChanged(int32 Floor)
{
	bViewDirty = true;
}

UWurkitMinimapSubsystem* UWurkitMinimapWidget::GetMinimap()
{
	if (Minimap == nullptr)
	{
		Minimap = UWurkitMinimapSubsystem::Get(this);
	}
	return Minimap;
}

// _______________________________________________
//              INPUT AND PAINTING
// _______________________________________________

bool UWurkitMinimapWidget::HandleClickAt(const FVector2D& LocalPosition)
{
	UWurkitMinimapSubsystem* InMinimap = GetMinimap();
	if (InMinimap == nullptr)
	{
		return false;
	}

	for (const FWurkitMinimapFloorChip& Chip : View.Chips)
	{
		if (RectContains(Chip.Rect, LocalPosition))
		{
			InMinimap->RequestFloor(Chip.Floor);
			return true;
		}
	}
	for (const FWurkitMinimapMatchRow& Row : View.MatchRows)
	{
		if (RectContains(Row.Rect, LocalPosition))
		{
			if (!Row.AgentId.IsEmpty())
			{
				InMinimap->RequestJumpToOffice(Row.AgentId);
			}
			else if (!Row.RoomId.IsEmpty())
			{
				InMinimap->RequestJumpToRoom(Row.RoomId);
			}
			return true;
		}
	}
	// Tiles are drawn rooms first, offices on top, so hit test from the top down.
	for (int32 Index = View.Tiles.Num() - 1; Index >= 0; --Index)
	{
		const FWurkitMinimapTile& Tile = View.Tiles[Index];
		if (!RectContains(Tile.Rect, LocalPosition))
		{
			continue;
		}
		if (Tile.bIsRoom)
		{
			InMinimap->RequestJumpToRoom(Tile.RoomId);
		}
		else
		{
			InMinimap->RequestJumpToOffice(Tile.AgentId);
		}
		return true;
	}
	return false;
}

bool UWurkitMinimapWidget::UpdateHover(const FVector2D& LocalPosition)
{
	FString NextAgentId;
	FString NextRoomId;
	for (int32 Index = View.Tiles.Num() - 1; Index >= 0; --Index)
	{
		const FWurkitMinimapTile& Tile = View.Tiles[Index];
		if (RectContains(Tile.Rect, LocalPosition))
		{
			if (Tile.bIsRoom)
			{
				NextRoomId = Tile.RoomId;
			}
			else
			{
				NextAgentId = Tile.AgentId;
			}
			break;
		}
	}
	if (NextAgentId == HoveredAgentId && NextRoomId == HoveredRoomId)
	{
		return false;
	}
	HoveredAgentId = NextAgentId;
	HoveredRoomId = NextRoomId;
	bViewDirty = true;
	return true;
}

FReply UWurkitMinimapWidget::NativeOnMouseMove(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent)
{
	UpdateHover(InGeometry.AbsoluteToLocal(InMouseEvent.GetScreenSpacePosition()));
	return FReply::Unhandled();
}

FReply UWurkitMinimapWidget::NativeOnMouseButtonDown(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent)
{
	// Clicking the map is also how the search field gets keyboard focus.
	SetKeyboardFocus();
	if (HandleClickAt(InGeometry.AbsoluteToLocal(InMouseEvent.GetScreenSpacePosition())))
	{
		return FReply::Handled();
	}
	return FReply::Unhandled();
}

FReply UWurkitMinimapWidget::NativeOnKeyChar(const FGeometry& InGeometry, const FCharacterEvent& InCharacterEvent)
{
	const TCHAR Character = InCharacterEvent.GetCharacter();
	if (FChar::IsPrint(Character))
	{
		SearchQuery.AppendChar(Character);
		bViewDirty = true;
		return FReply::Handled();
	}
	return FReply::Unhandled();
}

FReply UWurkitMinimapWidget::NativeOnKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent)
{
	const FKey Key = InKeyEvent.GetKey();
	if (Key == EKeys::BackSpace)
	{
		if (!SearchQuery.IsEmpty())
		{
			SearchQuery.LeftChopInline(1);
			bViewDirty = true;
		}
		return FReply::Handled();
	}
	if (Key == EKeys::Escape)
	{
		SetSearchQuery(FString());
		return FReply::Handled();
	}
	if (Key == EKeys::Enter)
	{
		return JumpToFirstMatch() ? FReply::Handled() : FReply::Unhandled();
	}
	return FReply::Unhandled();
}

void UWurkitMinimapWidget::SetSearchQuery(const FString& Query)
{
	SearchQuery = Query;
	bViewDirty = true;
}

bool UWurkitMinimapWidget::JumpToFirstMatch()
{
	UWurkitMinimapSubsystem* InMinimap = GetMinimap();
	const TArray<FWurkitMinimapMatchRow> Matches = FindMatches();
	if (InMinimap == nullptr || Matches.Num() == 0)
	{
		return false;
	}
	if (!Matches[0].AgentId.IsEmpty())
	{
		InMinimap->RequestJumpToOffice(Matches[0].AgentId);
		return true;
	}
	if (!Matches[0].RoomId.IsEmpty())
	{
		InMinimap->RequestJumpToRoom(Matches[0].RoomId);
		return true;
	}
	return false;
}

void UWurkitMinimapWidget::NativeTick(const FGeometry& AllottedGeometry, float InDeltaTime)
{
	Super::NativeTick(AllottedGeometry, InDeltaTime);
	const FVector2D Size = AllottedGeometry.GetLocalSize();
	if (bViewDirty || !Size.Equals(LastWidgetSize, 0.5f))
	{
		BuildView(Size);
	}
	else
	{
		UpdateCameraMarker();
	}
}

int32 UWurkitMinimapWidget::NativePaint(const FPaintArgs& Args, const FGeometry& AllottedGeometry,
	const FSlateRect& MyCullingRect, FSlateWindowElementList& OutDrawElements, int32 LayerId,
	const FWidgetStyle& InWidgetStyle, bool bParentEnabled) const
{
	const int32 MaxLayer = Super::NativePaint(Args, AllottedGeometry, MyCullingRect, OutDrawElements, LayerId, InWidgetStyle, bParentEnabled);
	return FWurkitMinimapPainter::Paint(View, AllottedGeometry, OutDrawElements, MaxLayer + 1);
}
