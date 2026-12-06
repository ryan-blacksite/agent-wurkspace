// Purpose: the data the minimap shows: floors, offices, rooms and the errors that come back
// when a feed payload does not match contract/office-state.schema.json.
// Owns: the plain USTRUCT payloads and error codes. No drawing, no networking, no actor lookups.
// Notes: field names mirror the live-state contract exactly, so a reader can diff this against
// the schema. Wire values stay closed: parsing rejects values the contract does not allow.
#pragma once

#include "CoreMinimal.h"
#include "WurkitMinimapTypes.generated.h"

/** How an agent is presenting right now, per contract status. */
UENUM(BlueprintType)
enum class EWurkitOfficeStatus : uint8
{
	Offline UMETA(DisplayName = "Offline"),
	Idle UMETA(DisplayName = "Idle"),
	Working UMETA(DisplayName = "Working"),
	Waiting UMETA(DisplayName = "Waiting")
};

/** Where an agent is sitting, per contract location.kind. */
UENUM(BlueprintType)
enum class EWurkitOfficeLocationKind : uint8
{
	OwnOffice UMETA(DisplayName = "Own office"),
	MeetingRoom UMETA(DisplayName = "Meeting room"),
	Lounge UMETA(DisplayName = "Lounge"),
	Away UMETA(DisplayName = "Away")
};

/** What kind of shared room this is. */
UENUM(BlueprintType)
enum class EWurkitRoomKind : uint8
{
	MeetingRoom UMETA(DisplayName = "Meeting room"),
	Lounge UMETA(DisplayName = "Lounge")
};

/** Why a payload was rejected. Callers show this, they never guess at a cause. */
UENUM(BlueprintType)
enum class EWurkitMinimapErrorCode : uint8
{
	None UMETA(DisplayName = "None"),
	NotJson UMETA(DisplayName = "Not JSON"),
	MissingField UMETA(DisplayName = "Missing field"),
	WrongType UMETA(DisplayName = "Wrong type"),
	BadValue UMETA(DisplayName = "Value outside the contract"),
	UnknownField UMETA(DisplayName = "Field not in the contract"),
	EmptyPayload UMETA(DisplayName = "No offices or rooms")
};

/** One parse problem, with the path that produced it (for example floors[0].offices[2].lit). */
USTRUCT(BlueprintType)
struct FWurkitMinimapError
{
	GENERATED_BODY()

	UPROPERTY(BlueprintReadOnly, Category = "Wurkit Minimap")
	EWurkitMinimapErrorCode Code = EWurkitMinimapErrorCode::None;

	UPROPERTY(BlueprintReadOnly, Category = "Wurkit Minimap")
	FString Message;

	UPROPERTY(BlueprintReadOnly, Category = "Wurkit Minimap")
	FString Path;
};

/** One agent's office, as the corner map needs it. */
USTRUCT(BlueprintType)
struct FWurkitMinimapOffice
{
	GENERATED_BODY()

	UPROPERTY(BlueprintReadOnly, Category = "Wurkit Minimap")
	FString AgentId;

	UPROPERTY(BlueprintReadOnly, Category = "Wurkit Minimap")
	FString Name;

	UPROPERTY(BlueprintReadOnly, Category = "Wurkit Minimap")
	FString Role;

	UPROPERTY(BlueprintReadOnly, Category = "Wurkit Minimap")
	EWurkitOfficeStatus Status = EWurkitOfficeStatus::Offline;

	UPROPERTY(BlueprintReadOnly, Category = "Wurkit Minimap")
	bool bLit = false;

	/** 0 until the parser has read it, so a missing floor cannot be mistaken for floor 1. */
	UPROPERTY(BlueprintReadOnly, Category = "Wurkit Minimap")
	int32 Floor = 0;

	UPROPERTY(BlueprintReadOnly, Category = "Wurkit Minimap")
	EWurkitOfficeLocationKind LocationKind = EWurkitOfficeLocationKind::OwnOffice;

	/** Room id when the agent is in a meeting room or the lounge, otherwise empty. */
	UPROPERTY(BlueprintReadOnly, Category = "Wurkit Minimap")
	FString LocationId;

	UPROPERTY(BlueprintReadOnly, Category = "Wurkit Minimap")
	FString CurrentTaskTitle;

	UPROPERTY(BlueprintReadOnly, Category = "Wurkit Minimap")
	FString CurrentTaskLink;

	UPROPERTY(BlueprintReadOnly, Category = "Wurkit Minimap")
	int32 UnreadMail = 0;

	/** Contract actor names. These are how a jump finds the right office in Bridget's level. */
	UPROPERTY(BlueprintReadOnly, Category = "Wurkit Minimap")
	FName OfficeActorName;

	UPROPERTY(BlueprintReadOnly, Category = "Wurkit Minimap")
	FName LightActorName;

	UPROPERTY(BlueprintReadOnly, Category = "Wurkit Minimap")
	FName PersonActorName;
};

/** One shared room (meeting room or the Recharge Lounge). */
USTRUCT(BlueprintType)
struct FWurkitMinimapRoom
{
	GENERATED_BODY()

	UPROPERTY(BlueprintReadOnly, Category = "Wurkit Minimap")
	FString RoomId;

	UPROPERTY(BlueprintReadOnly, Category = "Wurkit Minimap")
	FString Name;

	UPROPERTY(BlueprintReadOnly, Category = "Wurkit Minimap")
	EWurkitRoomKind Kind = EWurkitRoomKind::MeetingRoom;

	UPROPERTY(BlueprintReadOnly, Category = "Wurkit Minimap")
	int32 Floor = 1;

	UPROPERTY(BlueprintReadOnly, Category = "Wurkit Minimap")
	FName ActorName;
};

/** One floor of the building. */
USTRUCT(BlueprintType)
struct FWurkitMinimapFloor
{
	GENERATED_BODY()

	UPROPERTY(BlueprintReadOnly, Category = "Wurkit Minimap")
	int32 Floor = 1;

	UPROPERTY(BlueprintReadOnly, Category = "Wurkit Minimap")
	TArray<FWurkitMinimapRoom> Rooms;

	UPROPERTY(BlueprintReadOnly, Category = "Wurkit Minimap")
	TArray<FWurkitMinimapOffice> Offices;
};

/** Everything GET /v1/floor returns without a floor query, ready for the map. */
USTRUCT(BlueprintType)
struct FWurkitMinimapSnapshot
{
	GENERATED_BODY()

	UPROPERTY(BlueprintReadOnly, Category = "Wurkit Minimap")
	TArray<FWurkitMinimapFloor> Floors;
};

/** What the map asks Bridget's camera controller to do. She owns the glide. */
USTRUCT(BlueprintType)
struct FWurkitMinimapJumpRequest
{
	GENERATED_BODY()

	/** Contract actor name of the destination, for example office_kori or room_harbor. */
	UPROPERTY(BlueprintReadOnly, Category = "Wurkit Minimap")
	FName TargetActorName;

	/** The clicked office or room, so a panel can open after the glide. */
	UPROPERTY(BlueprintReadOnly, Category = "Wurkit Minimap")
	FString AgentId;

	UPROPERTY(BlueprintReadOnly, Category = "Wurkit Minimap")
	FString RoomId;

	UPROPERTY(BlueprintReadOnly, Category = "Wurkit Minimap")
	int32 FromFloor = 1;

	UPROPERTY(BlueprintReadOnly, Category = "Wurkit Minimap")
	int32 ToFloor = 1;

	/** True when the camera should ride the elevator instead of cutting straight up. */
	UPROPERTY(BlueprintReadOnly, Category = "Wurkit Minimap")
	bool bUseElevator = false;

	UPROPERTY(BlueprintReadOnly, Category = "Wurkit Minimap")
	float TravelSeconds = 1.2f;
};
