// Purpose: the implementation behind the minimap hooks: applies feed state, finds office actors in
// Bridget's level and turns a click into a jump request.
// Owns: state application, actor lookup by contract name, floor selection, open/close and jump
// requests. It never moves the camera and never draws.
// Notes: a missing actor or a bad payload is logged and broadcast as a problem, never papered over
// (EH-1, EH-3). Positions come from the level so the map cannot disagree with the floor plan.

#include "WurkitMinimapSubsystem.h"

#include "Engine/GameInstance.h"
#include "Kismet/GameplayStatics.h"
#include "WurkitMinimapJson.h"
#include "WurkitMinimapLog.h"

DEFINE_LOG_CATEGORY(LogWurkitMinimap);

namespace
{
	constexpr int32 MaxSupportedFloor = 5;
}

void UWurkitMinimapSubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
}

void UWurkitMinimapSubsystem::Deinitialize()
{
	CloseMinimap();
	Super::Deinitialize();
}

UWurkitMinimapSubsystem* UWurkitMinimapSubsystem::Get(const UObject* WorldContextObject)
{
	if (WorldContextObject == nullptr)
	{
		return nullptr;
	}
	UGameInstance* GameInstance = UGameplayStatics::GetGameInstance(WorldContextObject);
	return GameInstance != nullptr ? GameInstance->GetSubsystem<UWurkitMinimapSubsystem>() : nullptr;
}

// _______________________________________________
//                 FEED INPUT
// _______________________________________________
// The feed owns the data. We validate it, keep it, and shout when it does not fit the contract.

bool UWurkitMinimapSubsystem::ApplyFloorCollectionJson(const FString& Json)
{
	FWurkitMinimapSnapshot ParsedSnapshot;
	TArray<FWurkitMinimapError> Errors;
	if (!UWurkitMinimapJson::ParseFloorCollection(Json, ParsedSnapshot, Errors))
	{
		ReportProblem(FString::Printf(TEXT("The floor feed was rejected:\n%s"), *UWurkitMinimapJson::DescribeErrors(Errors)));
		return false;
	}
	ApplySnapshot(ParsedSnapshot);
	return true;
}

void UWurkitMinimapSubsystem::ApplySnapshot(const FWurkitMinimapSnapshot& InSnapshot)
{
	Snapshot = InSnapshot;
	bGeometryDirty = true;

	// Keep the picked floor if the new snapshot still has it; otherwise open on the first floor.
	const TArray<int32> Floors = GetFloorNumbers();
	int32 NextFloor = CurrentFloor;
	if (!Floors.Contains(NextFloor))
	{
		NextFloor = Floors.Num() > 0 ? Floors[0] : 1;
	}
	const bool bFloorChanged = NextFloor != CurrentFloor;
	CurrentFloor = NextFloor;

	int32 NextCameraFloor = CameraFloor;
	if (!Floors.Contains(NextCameraFloor))
	{
		NextCameraFloor = Floors.Num() > 0 ? Floors[0] : 1;
	}
	CameraFloor = NextCameraFloor;

	EnsureGeometryReady();

	OnStateChanged.Broadcast();
	if (bFloorChanged)
	{
		OnFloorChanged.Broadcast(CurrentFloor);
	}
}

bool UWurkitMinimapSubsystem::ApplyOfficeUpdate(const FWurkitMinimapOffice& Office)
{
	if (Office.AgentId.IsEmpty() || Office.Floor < 1 || Office.Floor > MaxSupportedFloor)
	{
		ReportProblem(FString::Printf(TEXT("Ignored an office update for '%s': floor %d is not usable."), *Office.AgentId, Office.Floor));
		return false;
	}

	for (FWurkitMinimapFloor& Floor : Snapshot.Floors)
	{
		for (FWurkitMinimapOffice& Existing : Floor.Offices)
		{
			if (Existing.AgentId == Office.AgentId)
			{
				Existing = Office;
				OnStateChanged.Broadcast();
				return true;
			}
		}
	}

	// An update for an office we have not seen yet: add it to its floor rather than dropping it.
	bGeometryDirty = true;
	FWurkitMinimapFloor* TargetFloor = nullptr;
	for (FWurkitMinimapFloor& Floor : Snapshot.Floors)
	{
		if (Floor.Floor == Office.Floor)
		{
			TargetFloor = &Floor;
			break;
		}
	}
	if (TargetFloor == nullptr)
	{
		FWurkitMinimapFloor& NewFloor = Snapshot.Floors.AddDefaulted_GetRef();
		NewFloor.Floor = Office.Floor;
		TargetFloor = &NewFloor;
	}
	TargetFloor->Offices.Add(Office);
	OnStateChanged.Broadcast();
	return true;
}

bool UWurkitMinimapSubsystem::ApplyRoomUpdate(const FWurkitMinimapRoom& Room)
{
	if (Room.RoomId.IsEmpty())
	{
		ReportProblem(TEXT("Ignored a room update with no room id."));
		return false;
	}

	for (FWurkitMinimapFloor& Floor : Snapshot.Floors)
	{
		for (FWurkitMinimapRoom& Existing : Floor.Rooms)
		{
			if (Existing.RoomId == Room.RoomId)
			{
				Existing = Room;
				OnStateChanged.Broadcast();
				return true;
			}
		}
	}

	FWurkitMinimapFloor* TargetFloor = nullptr;
	for (FWurkitMinimapFloor& Floor : Snapshot.Floors)
	{
		if (Floor.Floor == Room.Floor)
		{
			TargetFloor = &Floor;
			break;
		}
	}
	if (TargetFloor == nullptr)
	{
		FWurkitMinimapFloor& NewFloor = Snapshot.Floors.AddDefaulted_GetRef();
		NewFloor.Floor = Room.Floor;
		TargetFloor = &NewFloor;
	}
	TargetFloor->Rooms.Add(Room);
	bGeometryDirty = true;
	OnStateChanged.Broadcast();
	return true;
}

// _______________________________________________
//                  LOOKUPS
// _______________________________________________

TArray<int32> UWurkitMinimapSubsystem::GetFloorNumbers() const
{
	TArray<int32> Floors;
	for (const FWurkitMinimapFloor& Floor : Snapshot.Floors)
	{
		if (Floor.Offices.Num() > 0 || Floor.Rooms.Num() > 0)
		{
			Floors.AddUnique(Floor.Floor);
		}
	}
	Floors.Sort();
	return Floors;
}

bool UWurkitMinimapSubsystem::GetFloor(int32 Floor, FWurkitMinimapFloor& OutFloor) const
{
	for (const FWurkitMinimapFloor& Existing : Snapshot.Floors)
	{
		if (Existing.Floor == Floor)
		{
			OutFloor = Existing;
			return true;
		}
	}
	return false;
}

bool UWurkitMinimapSubsystem::FindOffice(const FString& AgentId, FWurkitMinimapOffice& OutOffice) const
{
	for (const FWurkitMinimapFloor& Floor : Snapshot.Floors)
	{
		for (const FWurkitMinimapOffice& Office : Floor.Offices)
		{
			if (Office.AgentId == AgentId)
			{
				OutOffice = Office;
				return true;
			}
		}
	}
	return false;
}

bool UWurkitMinimapSubsystem::FindRoom(const FString& RoomId, FWurkitMinimapRoom& OutRoom) const
{
	for (const FWurkitMinimapFloor& Floor : Snapshot.Floors)
	{
		for (const FWurkitMinimapRoom& Room : Floor.Rooms)
		{
			if (Room.RoomId == RoomId)
			{
				OutRoom = Room;
				return true;
			}
		}
	}
	return false;
}

TArray<FWurkitMinimapOffice> UWurkitMinimapSubsystem::GetAllOffices() const
{
	TArray<FWurkitMinimapOffice> Offices;
	for (const FWurkitMinimapFloor& Floor : Snapshot.Floors)
	{
		Offices.Append(Floor.Offices);
	}
	return Offices;
}

TArray<FWurkitMinimapRoom> UWurkitMinimapSubsystem::GetAllRooms() const
{
	TArray<FWurkitMinimapRoom> Rooms;
	for (const FWurkitMinimapFloor& Floor : Snapshot.Floors)
	{
		Rooms.Append(Floor.Rooms);
	}
	return Rooms;
}

void UWurkitMinimapSubsystem::ReportProblem(const FString& ProblemText)
{
	UE_LOG(LogWurkitMinimap, Error, TEXT("%s"), *ProblemText);
	OnProblem.Broadcast(ProblemText);
}
