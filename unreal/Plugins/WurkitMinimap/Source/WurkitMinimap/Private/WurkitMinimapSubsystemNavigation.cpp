// Purpose: the minimap's link to the level and to the camera: reads actor positions, picks a floor,
// opens and closes the map and turns a click into a jump request.
// Owns: geometry caches, the camera marker position, visibility and jump requests.
// Notes: it never moves the camera; Bridget's controller listens to OnJumpRequested. Split from the
// state code so each file stays small.

#include "WurkitMinimapSubsystem.h"

#include "Blueprint/UserWidget.h"
#include "Camera/PlayerCameraManager.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "WurkitMinimapLog.h"
#include "WurkitMinimapWidget.h"

namespace
{
	/** Seconds for a same-floor glide, and for each floor the elevator crosses. */
	constexpr float SameFloorTravelSeconds = 1.2f;
	constexpr float ElevatorSecondsPerFloor = 2.1f;

	/** Corner map size in pixels, and its gap from the screen edge. */
	constexpr float CornerWidgetWidth = 360.0f;
	constexpr float CornerWidgetHeight = 310.0f;
	constexpr float CornerWidgetMargin = 16.0f;

	/** The contract name an actor answers to. Floor 1 names its actors by editor label, and
	 *  Scripts/tag_contract_actors.py copies that label into a tag so packaged builds can find
	 *  them too. The object name (Cube_12 and so on) is the last resort. */
	FName ContractNameOf(const AActor* Actor, const TSet<FName>& Wanted)
	{
		for (const FName& Tag : Actor->Tags)
		{
			if (Wanted.Contains(Tag))
			{
				return Tag;
			}
		}
#if WITH_EDITOR
		const FName Label(*Actor->GetActorLabel());
		if (Wanted.Contains(Label))
		{
			return Label;
		}
#endif
		return Wanted.Contains(Actor->GetFName()) ? Actor->GetFName() : NAME_None;
	}
} // namespace

// _______________________________________________
//              GEOMETRY FROM THE LEVEL
// _______________________________________________
// One pass over the level, only for the actors the feed named. Positions are read from actors, so
// the map matches whatever Bridget built rather than a copy that can go stale.

void UWurkitMinimapSubsystem::EnsureGeometryReady()
{
	if (bGeometryDirty || FloorFootprints.Num() == 0)
	{
		RefreshWorldGeometry();
	}
}

void UWurkitMinimapSubsystem::MarkGeometryDirty()
{
	bGeometryDirty = true;
	OnStateChanged.Broadcast();
}

void UWurkitMinimapSubsystem::RefreshWorldGeometry()
{
	bGeometryDirty = false;
	ActorRects.Reset();
	FloorFootprints.Reset();
	MissingActors.Reset();

	UWorld* World = GetWorld();
	if (World == nullptr)
	{
		ReportProblem(TEXT("The minimap has no world yet, so it cannot find the floor."));
		return;
	}

	// Collect the names we care about instead of caching every actor in the building.
	TSet<FName> WantedActors;
	for (const FWurkitMinimapFloor& Floor : Snapshot.Floors)
	{
		WantedActors.Add(FName(*FString::Printf(TEXT("floor_%d"), Floor.Floor)));
		for (const FWurkitMinimapOffice& Office : Floor.Offices)
		{
			WantedActors.Add(Office.OfficeActorName);
		}
		for (const FWurkitMinimapRoom& Room : Floor.Rooms)
		{
			WantedActors.Add(Room.ActorName);
		}
	}

	if (WantedActors.Num() > 0)
	{
		for (TActorIterator<AActor> It(World); It; ++It)
		{
			const FName ActorName = ContractNameOf(*It, WantedActors);
			if (ActorName.IsNone())
			{
				continue;
			}
			FVector Origin = FVector::ZeroVector;
			FVector Extent = FVector::ZeroVector;
			It->GetActorBounds(false, Origin, Extent);
			ActorRects.Add(ActorName, FBox2D(
				FVector2D(Origin.X - Extent.X, Origin.Y - Extent.Y),
				FVector2D(Origin.X + Extent.X, Origin.Y + Extent.Y)));
		}
	}

	for (const FWurkitMinimapFloor& Floor : Snapshot.Floors)
	{
		// TBox2 has no IsValid member in UE 5.8, so track whether anything was added ourselves.
		FBox2D Footprint(ForceInit);
		bool bHasFootprint = false;
		const FName FloorActorName(*FString::Printf(TEXT("floor_%d"), Floor.Floor));
		if (const FBox2D* FloorRect = ActorRects.Find(FloorActorName))
		{
			Footprint = *FloorRect;
			bHasFootprint = true;
		}
		else
		{
			// No floor_<n> actor: fall back to the union of what this floor actually contains.
			for (const FWurkitMinimapOffice& Office : Floor.Offices)
			{
				if (const FBox2D* Rect = ActorRects.Find(Office.OfficeActorName))
				{
					Footprint += *Rect;
					bHasFootprint = true;
				}
			}
			for (const FWurkitMinimapRoom& Room : Floor.Rooms)
			{
				if (const FBox2D* Rect = ActorRects.Find(Room.ActorName))
				{
					Footprint += *Rect;
					bHasFootprint = true;
				}
			}
		}

		if (bHasFootprint && Footprint.GetSize().X > 1.0f && Footprint.GetSize().Y > 1.0f)
		{
			FloorFootprints.Add(Floor.Floor, Footprint);
		}
		else
		{
			MissingActors.Add(FloorActorName.ToString());
		}

		for (const FWurkitMinimapOffice& Office : Floor.Offices)
		{
			if (!ActorRects.Contains(Office.OfficeActorName))
			{
				MissingActors.Add(Office.OfficeActorName.ToString());
			}
		}
		for (const FWurkitMinimapRoom& Room : Floor.Rooms)
		{
			if (!ActorRects.Contains(Room.ActorName))
			{
				MissingActors.Add(Room.ActorName.ToString());
			}
		}
	}

	if (MissingActors.Num() > 0)
	{
		ReportProblem(FString::Printf(
			TEXT("The minimap cannot find %d actor(s) the feed lists: %s. They will be left off the map until the level has them."),
			MissingActors.Num(), *FString::Join(MissingActors, TEXT(", "))));
	}
}

bool UWurkitMinimapSubsystem::GetFloorFootprint(int32 Floor, FVector2D& OutMin, FVector2D& OutMax) const
{
	const FBox2D* Footprint = FloorFootprints.Find(Floor);
	if (Footprint == nullptr)
	{
		return false;
	}
	OutMin = Footprint->Min;
	OutMax = Footprint->Max;
	return true;
}

bool UWurkitMinimapSubsystem::GetOfficeWorldRect(const FString& AgentId, FBox2D& OutRect) const
{
	FWurkitMinimapOffice Office;
	if (!FindOffice(AgentId, Office))
	{
		return false;
	}
	const FBox2D* Rect = ActorRects.Find(Office.OfficeActorName);
	if (Rect == nullptr)
	{
		return false;
	}
	OutRect = *Rect;
	return true;
}

bool UWurkitMinimapSubsystem::GetRoomWorldRect(const FString& RoomId, FBox2D& OutRect) const
{
	FWurkitMinimapRoom Room;
	if (!FindRoom(RoomId, Room))
	{
		return false;
	}
	const FBox2D* Rect = ActorRects.Find(Room.ActorName);
	if (Rect == nullptr)
	{
		return false;
	}
	OutRect = *Rect;
	return true;
}

bool UWurkitMinimapSubsystem::GetCameraWorldLocation(FVector2D& OutWorldLocation) const
{
	const UWorld* World = GetWorld();
	if (World == nullptr)
	{
		return false;
	}
	const APlayerController* PlayerController = World->GetFirstPlayerController();
	if (PlayerController == nullptr || PlayerController->PlayerCameraManager == nullptr)
	{
		return false;
	}
	const FVector Location = PlayerController->PlayerCameraManager->GetCameraLocation();
	OutWorldLocation = FVector2D(Location.X, Location.Y);
	return true;
}

// _______________________________________________
//             FLOORS, OPEN/CLOSE, JUMPS
// _______________________________________________
// Jumps are requests. The camera glide belongs to Bridget's controller, which listens to
// OnJumpRequested; a cross-floor jump carries bUseElevator so she can ride the lift.

void UWurkitMinimapSubsystem::NotifyCameraFloor(int32 Floor)
{
	const TArray<int32> Floors = GetFloorNumbers();
	if (!Floors.Contains(Floor))
	{
		ReportProblem(FString::Printf(TEXT("Floor %d is not in the feed, so the camera floor cannot be recorded."), Floor));
		return;
	}
	if (CameraFloor == Floor)
	{
		return;
	}
	CameraFloor = Floor;
	OnStateChanged.Broadcast();
}

void UWurkitMinimapSubsystem::RequestFloor(int32 Floor)
{
	const TArray<int32> Floors = GetFloorNumbers();
	if (!Floors.Contains(Floor))
	{
		ReportProblem(FString::Printf(TEXT("Floor %d is not in the feed, so the map cannot show it."), Floor));
		return;
	}
	if (Floor == CurrentFloor)
	{
		return;
	}
	CurrentFloor = Floor;
	EnsureGeometryReady();
	OnFloorChanged.Broadcast(CurrentFloor);
	OnStateChanged.Broadcast();
}

UWurkitMinimapWidget* UWurkitMinimapSubsystem::OpenMinimap()
{
	if (MinimapWidget != nullptr)
	{
		if (!bMinimapOpen)
		{
			MinimapWidget->AddToViewport(50);
			bMinimapOpen = true;
			OnVisibilityChanged.Broadcast(true);
		}
		return MinimapWidget;
	}

	UWorld* World = GetWorld();
	APlayerController* PlayerController = World != nullptr ? UGameplayStatics::GetPlayerController(World, 0) : nullptr;
	if (PlayerController == nullptr)
	{
		ReportProblem(TEXT("The minimap needs a local player to draw for, and there is none."));
		return nullptr;
	}

	const TSubclassOf<UWurkitMinimapWidget> ClassToUse = WidgetClass != nullptr
		? WidgetClass
		: TSubclassOf<UWurkitMinimapWidget>(UWurkitMinimapWidget::StaticClass());

	MinimapWidget = CreateWidget<UWurkitMinimapWidget>(PlayerController, ClassToUse);
	if (MinimapWidget == nullptr)
	{
		ReportProblem(TEXT("The minimap widget could not be created."));
		return nullptr;
	}
	MinimapWidget->SetSubsystem(this);
	MinimapWidget->AddToViewport(50);

	// Sit in the bottom-right corner and occupy only that box, so the building stays clickable.
	MinimapWidget->SetAnchorsInViewport(FAnchors(1.0f, 1.0f));
	// UUserWidget has no SetOffsets; size it and pin its bottom-right corner to the anchor instead.
	MinimapWidget->SetAlignmentInViewport(FVector2D(1.0f, 1.0f));
	MinimapWidget->SetDesiredSizeInViewport(FVector2D(CornerWidgetWidth, CornerWidgetHeight));
	MinimapWidget->SetPositionInViewport(FVector2D(-CornerWidgetMargin, -CornerWidgetMargin), false);

	bMinimapOpen = true;
	OnVisibilityChanged.Broadcast(true);
	return MinimapWidget;
}

void UWurkitMinimapSubsystem::CloseMinimap()
{
	if (MinimapWidget != nullptr)
	{
		MinimapWidget->RemoveFromParent();
	}
	if (bMinimapOpen)
	{
		bMinimapOpen = false;
		OnVisibilityChanged.Broadcast(false);
	}
}

void UWurkitMinimapSubsystem::RequestJumpToOffice(const FString& AgentId)
{
	FWurkitMinimapOffice Office;
	if (!FindOffice(AgentId, Office))
	{
		ReportProblem(FString::Printf(TEXT("There is no office called '%s' in the feed."), *AgentId));
		return;
	}

	FWurkitMinimapJumpRequest Request;
	Request.TargetActorName = Office.OfficeActorName;
	Request.AgentId = Office.AgentId;
	Request.FromFloor = CameraFloor;
	Request.ToFloor = Office.Floor;
	Request.bUseElevator = Office.Floor != CameraFloor;
	Request.TravelSeconds = Request.bUseElevator
		? FMath::Abs(Office.Floor - CameraFloor) * ElevatorSecondsPerFloor
		: SameFloorTravelSeconds;

	RequestFloor(Office.Floor);
	OnJumpRequested.Broadcast(Request);
}

void UWurkitMinimapSubsystem::RequestJumpToRoom(const FString& RoomId)
{
	FWurkitMinimapRoom Room;
	if (!FindRoom(RoomId, Room))
	{
		ReportProblem(FString::Printf(TEXT("There is no room called '%s' in the feed."), *RoomId));
		return;
	}

	FWurkitMinimapJumpRequest Request;
	Request.TargetActorName = Room.ActorName;
	Request.RoomId = Room.RoomId;
	Request.FromFloor = CameraFloor;
	Request.ToFloor = Room.Floor;
	Request.bUseElevator = Room.Floor != CameraFloor;
	Request.TravelSeconds = Request.bUseElevator
		? FMath::Abs(Room.Floor - CameraFloor) * ElevatorSecondsPerFloor
		: SameFloorTravelSeconds;

	RequestFloor(Room.Floor);
	OnJumpRequested.Broadcast(Request);
}

