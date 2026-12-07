// Purpose: reads contract JSON into the minimap's structs, one office, room and floor at a time.
// Owns: the shape of a floor, an office and a room, cross-checks between them, and the public parse
// entry points. Field reading and error recording are in WurkitMinimapJsonFields.
// Notes: errors carry a JSON path (floors[0].offices[2].status) so a bad payload can be fixed
// without guessing. Actor names fall back to the contract's naming rule when the feed omits them.

#include "WurkitMinimapJson.h"

#include "Dom/JsonObject.h"
#include "Dom/JsonValue.h"
#include "WurkitMinimapJsonFields.h"

using namespace WurkitMinimapJsonFields;

namespace
{
	// _______________________________________________
	//              OFFICE AND ROOM PARSE
	// _______________________________________________
	// One office object: identity, live state and the actor names a jump needs.

	bool ParseLocation(const TSharedPtr<FJsonObject>& OfficeObject, const FString& Path, FWurkitMinimapOffice& OutOffice, FErrors& Errors)
	{
		TSharedPtr<FJsonObject> Location;
		if (!ReadObject(OfficeObject, TEXT("location"), Path, Location, Errors))
		{
			return false;
		}
		const FString LocationPath = ChildPath(Path, TEXT("location"));
		CheckAllowedFields(Location, LocationPath, { TEXT("kind"), TEXT("location_id") }, Errors);

		FString KindValue;
		const bool bHasKind = ReadString(Location, TEXT("kind"), LocationPath, KindValue, Errors);
		const bool bKindOk = bHasKind && ParseLocationKind(KindValue, ChildPath(LocationPath, TEXT("kind")), OutOffice.LocationKind, Errors);

		FString LocationId;
		const bool bHasId = ReadStringOrNull(Location, TEXT("location_id"), LocationPath, LocationId, Errors);

		// The contract ties a room location to a room id and every other location to null.
		const bool bNeedsRoomId = OutOffice.LocationKind == EWurkitOfficeLocationKind::MeetingRoom
			|| OutOffice.LocationKind == EWurkitOfficeLocationKind::Lounge;
		if (bHasId && bKindOk)
		{
			if (bNeedsRoomId && LocationId.IsEmpty())
			{
				AddError(Errors, EWurkitMinimapErrorCode::BadValue, ChildPath(LocationPath, TEXT("location_id")),
					TEXT("a room location needs a room id."));
				return false;
			}
			if (!bNeedsRoomId && !LocationId.IsEmpty())
			{
				AddError(Errors, EWurkitMinimapErrorCode::BadValue, ChildPath(LocationPath, TEXT("location_id")),
					TEXT("location_id must be null unless the agent is in a room."));
				return false;
			}
		}
		OutOffice.LocationId = LocationId;
		return bKindOk && bHasId;
	}

	bool ParseOffice(const TSharedPtr<FJsonObject>& OfficeObject, const FString& Path, FWurkitMinimapOffice& OutOffice, FErrors& Errors)
	{
		if (!OfficeObject.IsValid())
		{
			AddError(Errors, EWurkitMinimapErrorCode::WrongType, Path, TEXT("an office must be an object."));
			return false;
		}

		CheckAllowedFields(OfficeObject, Path, {
			TEXT("agent_id"), TEXT("name"), TEXT("role"), TEXT("status"), TEXT("lit"), TEXT("floor"),
			TEXT("location"), TEXT("current_task"), TEXT("unread_mail"), TEXT("last_seen"),
			TEXT("decor_id"), TEXT("avatar_id"), TEXT("actor_names")
		}, Errors);

		bool bOk = true;
		bOk &= ReadString(OfficeObject, TEXT("agent_id"), Path, OutOffice.AgentId, Errors);
		bOk &= ReadString(OfficeObject, TEXT("name"), Path, OutOffice.Name, Errors);
		bOk &= ReadString(OfficeObject, TEXT("role"), Path, OutOffice.Role, Errors);
		bOk &= ReadBool(OfficeObject, TEXT("lit"), Path, OutOffice.bLit, Errors);
		bOk &= ReadInt(OfficeObject, TEXT("floor"), Path, OutOffice.Floor, Errors);
		bOk &= CheckFloorNumber(OutOffice.Floor, ChildPath(Path, TEXT("floor")), Errors);
		bOk &= ReadInt(OfficeObject, TEXT("unread_mail"), Path, OutOffice.UnreadMail, Errors);
		if (OutOffice.UnreadMail < 0)
		{
			AddError(Errors, EWurkitMinimapErrorCode::BadValue, ChildPath(Path, TEXT("unread_mail")), TEXT("unread_mail cannot be negative."));
			bOk = false;
		}

		FString StatusValue;
		if (ReadString(OfficeObject, TEXT("status"), Path, StatusValue, Errors))
		{
			bOk &= ParseStatus(StatusValue, ChildPath(Path, TEXT("status")), OutOffice.Status, Errors);
		}
		else
		{
			bOk = false;
		}

		bOk &= ParseLocation(OfficeObject, Path, OutOffice, Errors);

		// current_task is an object or null. The map only shows the title, but the shape is checked.
		const TSharedPtr<FJsonValue> TaskValue = OfficeObject->TryGetField(TEXT("current_task"));
		if (!TaskValue.IsValid())
		{
			AddError(Errors, EWurkitMinimapErrorCode::MissingField, ChildPath(Path, TEXT("current_task")), TEXT("'current_task' is missing."));
			bOk = false;
		}
		else if (!TaskValue->IsNull())
		{
			const TSharedPtr<FJsonObject> TaskObject = TaskValue->AsObject();
			if (!TaskObject.IsValid())
			{
				AddError(Errors, EWurkitMinimapErrorCode::WrongType, ChildPath(Path, TEXT("current_task")), TEXT("'current_task' must be an object or null."));
				bOk = false;
			}
			else
			{
				const FString TaskPath = ChildPath(Path, TEXT("current_task"));
				CheckAllowedFields(TaskObject, TaskPath, { TEXT("title"), TEXT("link") }, Errors);
				bOk &= ReadString(TaskObject, TEXT("title"), TaskPath, OutOffice.CurrentTaskTitle, Errors);
				bOk &= ReadStringOrNull(TaskObject, TEXT("link"), TaskPath, OutOffice.CurrentTaskLink, Errors);
			}
		}

		// Read and type-checked, but not drawn: the map does not use these three.
		FString IgnoredLastSeen;
		FString IgnoredDecorId;
		FString IgnoredAvatarId;
		bOk &= ReadStringOrNull(OfficeObject, TEXT("last_seen"), Path, IgnoredLastSeen, Errors);
		bOk &= ReadStringOrNull(OfficeObject, TEXT("decor_id"), Path, IgnoredDecorId, Errors);
		bOk &= ReadStringOrNull(OfficeObject, TEXT("avatar_id"), Path, IgnoredAvatarId, Errors);

		// Actor names are optional in the contract, and the contract gives the naming rule, so we
		// derive them from agent_id rather than leaving a jump with nothing to look for.
		if (OfficeObject->HasField(TEXT("actor_names")))
		{
			TSharedPtr<FJsonObject> ActorNames;
			if (ReadObject(OfficeObject, TEXT("actor_names"), Path, ActorNames, Errors))
			{
				const FString ActorPath = ChildPath(Path, TEXT("actor_names"));
				CheckAllowedFields(ActorNames, ActorPath, { TEXT("office"), TEXT("light"), TEXT("person") }, Errors);
				FString OfficeName;
				FString LightName;
				FString PersonName;
				bOk &= ReadString(ActorNames, TEXT("office"), ActorPath, OfficeName, Errors);
				bOk &= ReadString(ActorNames, TEXT("light"), ActorPath, LightName, Errors);
				bOk &= ReadString(ActorNames, TEXT("person"), ActorPath, PersonName, Errors);
				bOk &= MatchesContractPrefix(OfficeName, TEXT("office_"), ChildPath(ActorPath, TEXT("office")), Errors);
				bOk &= MatchesContractPrefix(LightName, TEXT("light_"), ChildPath(ActorPath, TEXT("light")), Errors);
				bOk &= MatchesContractPrefix(PersonName, TEXT("person_"), ChildPath(ActorPath, TEXT("person")), Errors);
				OutOffice.OfficeActorName = FName(*OfficeName);
				OutOffice.LightActorName = FName(*LightName);
				OutOffice.PersonActorName = FName(*PersonName);
			}
			else
			{
				bOk = false;
			}
		}
		if (OutOffice.OfficeActorName.IsNone() && !OutOffice.AgentId.IsEmpty())
		{
			OutOffice.OfficeActorName = FName(*FString::Printf(TEXT("office_%s"), *OutOffice.AgentId));
			OutOffice.LightActorName = FName(*FString::Printf(TEXT("light_%s"), *OutOffice.AgentId));
			OutOffice.PersonActorName = FName(*FString::Printf(TEXT("person_%s"), *OutOffice.AgentId));
		}

		return bOk;
	}

	bool ParseRoom(const TSharedPtr<FJsonObject>& RoomObject, const FString& Path, FWurkitMinimapRoom& OutRoom, FErrors& Errors)
	{
		if (!RoomObject.IsValid())
		{
			AddError(Errors, EWurkitMinimapErrorCode::WrongType, Path, TEXT("a room must be an object."));
			return false;
		}

		CheckAllowedFields(RoomObject, Path, { TEXT("id"), TEXT("name"), TEXT("kind"), TEXT("floor"), TEXT("actor_name") }, Errors);

		bool bOk = true;
		bOk &= ReadString(RoomObject, TEXT("id"), Path, OutRoom.RoomId, Errors);
		bOk &= ReadString(RoomObject, TEXT("name"), Path, OutRoom.Name, Errors);

		FString KindValue;
		if (ReadString(RoomObject, TEXT("kind"), Path, KindValue, Errors))
		{
			bOk &= ParseRoomKind(KindValue, ChildPath(Path, TEXT("kind")), OutRoom.Kind, Errors);
		}
		else
		{
			bOk = false;
		}

		FString ActorName;
		if (RoomObject->HasField(TEXT("actor_name")))
		{
			if (ReadString(RoomObject, TEXT("actor_name"), Path, ActorName, Errors))
			{
				bOk &= MatchesContractPrefix(ActorName, TEXT("room_"), ChildPath(Path, TEXT("actor_name")), Errors);
			}
			else
			{
				bOk = false;
			}
		}
		if (ActorName.IsEmpty() && !OutRoom.RoomId.IsEmpty())
		{
			ActorName = FString::Printf(TEXT("room_%s"), *OutRoom.RoomId);
		}
		OutRoom.ActorName = FName(*ActorName);

		// Standalone room.updated payloads carry floor here; nested rooms inherit in ParseFloor when omitted.
		if (RoomObject->HasField(TEXT("floor")))
		{
			bOk &= ReadInt(RoomObject, TEXT("floor"), Path, OutRoom.Floor, Errors);
			bOk &= CheckFloorNumber(OutRoom.Floor, ChildPath(Path, TEXT("floor")), Errors);
		}

		return bOk;
	}

	// _______________________________________________
	//                  FLOORS
	// _______________________________________________
	// A floor owns its rooms and offices. Floor numbers on children must agree with the floor they
	// sit under, otherwise a jump would land on the wrong level.

	bool ParseFloor(const TSharedPtr<FJsonObject>& FloorObject, const FString& Path, FWurkitMinimapFloor& OutFloor, FErrors& Errors)
	{
		if (!FloorObject.IsValid())
		{
			AddError(Errors, EWurkitMinimapErrorCode::WrongType, Path, TEXT("a floor must be an object."));
			return false;
		}

		CheckAllowedFields(FloorObject, Path, { TEXT("floor"), TEXT("rooms"), TEXT("offices") }, Errors);

		bool bOk = true;
		bOk &= ReadInt(FloorObject, TEXT("floor"), Path, OutFloor.Floor, Errors);
		bOk &= CheckFloorNumber(OutFloor.Floor, ChildPath(Path, TEXT("floor")), Errors);

		const TArray<TSharedPtr<FJsonValue>>* Offices = nullptr;
		if (ReadArray(FloorObject, TEXT("offices"), Path, Offices, Errors))
		{
			if (Offices->Num() > MaxOffices)
			{
				AddError(Errors, EWurkitMinimapErrorCode::BadValue, ChildPath(Path, TEXT("offices")),
					FString::Printf(TEXT("a floor holds at most %d offices."), MaxOffices));
				bOk = false;
			}
			for (int32 Index = 0; Index < Offices->Num(); ++Index)
			{
				const FString OfficePath = IndexPath(ChildPath(Path, TEXT("offices")), Index);
				FWurkitMinimapOffice& Office = OutFloor.Offices.AddDefaulted_GetRef();
				if (!ParseOffice((*Offices)[Index]->AsObject(), OfficePath, Office, Errors))
				{
					bOk = false;
				}
				if (Office.Floor != 0 && Office.Floor != OutFloor.Floor)
				{
					AddError(Errors, EWurkitMinimapErrorCode::BadValue, ChildPath(OfficePath, TEXT("floor")),
						FString::Printf(TEXT("office says floor %d but sits under floor %d."), Office.Floor, OutFloor.Floor));
					bOk = false;
				}
			}
		}
		else
		{
			bOk = false;
		}

		const TArray<TSharedPtr<FJsonValue>>* Rooms = nullptr;
		if (ReadArray(FloorObject, TEXT("rooms"), Path, Rooms, Errors))
		{
			for (int32 Index = 0; Index < Rooms->Num(); ++Index)
			{
				const FString RoomPath = IndexPath(ChildPath(Path, TEXT("rooms")), Index);
				const TSharedPtr<FJsonObject> RoomObject = (*Rooms)[Index]->AsObject();
				FWurkitMinimapRoom& Room = OutFloor.Rooms.AddDefaulted_GetRef();
				if (!ParseRoom(RoomObject, RoomPath, Room, Errors))
				{
					bOk = false;
				}

				// room.floor is optional; when present it must match the floor it sits in.
				int32 DeclaredFloor = 0;
				if (RoomObject.IsValid() && RoomObject->HasField(TEXT("floor")))
				{
					if (RoomObject->TryGetNumberField(TEXT("floor"), DeclaredFloor))
					{
						Room.Floor = DeclaredFloor;
						if (DeclaredFloor != OutFloor.Floor)
						{
							AddError(Errors, EWurkitMinimapErrorCode::BadValue, ChildPath(RoomPath, TEXT("floor")),
								FString::Printf(TEXT("room says floor %d but sits under floor %d."), DeclaredFloor, OutFloor.Floor));
							bOk = false;
						}
					}
					else
					{
						AddError(Errors, EWurkitMinimapErrorCode::WrongType, ChildPath(RoomPath, TEXT("floor")), TEXT("'floor' must be an integer."));
						bOk = false;
					}
				}
				else
				{
					Room.Floor = OutFloor.Floor;
				}
			}
		}
		else
		{
			bOk = false;
		}

		return bOk;
	}
} // namespace

bool UWurkitMinimapJson::ParseFloorCollection(const FString& Json, FWurkitMinimapSnapshot& OutSnapshot, TArray<FWurkitMinimapError>& OutErrors)
{
	OutSnapshot = FWurkitMinimapSnapshot();
	OutErrors.Reset();

	TSharedPtr<FJsonObject> Root;
	if (!DeserializeObject(Json, Root, OutErrors))
	{
		return false;
	}

	bool bOk = true;
	const TArray<TSharedPtr<FJsonValue>>* FloorValues = nullptr;

	if (Root->HasField(TEXT("floors")))
	{
		CheckAllowedFields(Root, TEXT("$"), { TEXT("floors") }, OutErrors);
		if (!ReadArray(Root, TEXT("floors"), TEXT("$"), FloorValues, OutErrors))
		{
			return false;
		}
		if (FloorValues->Num() > MaxFloors)
		{
			AddError(OutErrors, EWurkitMinimapErrorCode::BadValue, TEXT("$.floors"),
				FString::Printf(TEXT("the building holds at most %d floors."), MaxFloors));
			bOk = false;
		}
		for (int32 Index = 0; Index < FloorValues->Num(); ++Index)
		{
			FWurkitMinimapFloor& Floor = OutSnapshot.Floors.AddDefaulted_GetRef();
			if (!ParseFloor((*FloorValues)[Index]->AsObject(), IndexPath(TEXT("$.floors"), Index), Floor, OutErrors))
			{
				bOk = false;
			}
		}
	}
	else if (Root->HasField(TEXT("offices")))
	{
		// A single floor: GET /v1/floor?floor=N. Same rules, one level up.
		FWurkitMinimapFloor& Floor = OutSnapshot.Floors.AddDefaulted_GetRef();
		if (!ParseFloor(Root, TEXT("$"), Floor, OutErrors))
		{
			bOk = false;
		}
	}
	else
	{
		AddError(OutErrors, EWurkitMinimapErrorCode::EmptyPayload, TEXT("$"),
			TEXT("expected a floor collection ('floors') or a single floor ('offices')."));
		return false;
	}

	// Two offices with the same agent id would draw over each other, so reject the whole payload.
	TSet<FString> SeenAgentIds;
	for (const FWurkitMinimapFloor& Floor : OutSnapshot.Floors)
	{
		for (const FWurkitMinimapOffice& Office : Floor.Offices)
		{
			if (!Office.AgentId.IsEmpty() && SeenAgentIds.Contains(Office.AgentId))
			{
				AddError(OutErrors, EWurkitMinimapErrorCode::BadValue, TEXT("$.floors"),
					FString::Printf(TEXT("agent_id '%s' appears more than once."), *Office.AgentId));
				bOk = false;
			}
			SeenAgentIds.Add(Office.AgentId);
		}
	}

	return bOk;
}

bool UWurkitMinimapJson::ParseOfficeObject(const FString& Json, FWurkitMinimapOffice& OutOffice, TArray<FWurkitMinimapError>& OutErrors)
{
	OutOffice = FWurkitMinimapOffice();
	OutErrors.Reset();

	TSharedPtr<FJsonObject> Root;
	if (!DeserializeObject(Json, Root, OutErrors))
	{
		return false;
	}
	return ParseOffice(Root, TEXT("$"), OutOffice, OutErrors);
}

bool UWurkitMinimapJson::ParseRoomObject(const FString& Json, FWurkitMinimapRoom& OutRoom, TArray<FWurkitMinimapError>& OutErrors)
{
	OutRoom = FWurkitMinimapRoom();
	OutErrors.Reset();

	TSharedPtr<FJsonObject> Root;
	if (!DeserializeObject(Json, Root, OutErrors))
	{
		return false;
	}
	return ParseRoom(Root, TEXT("$"), OutRoom, OutErrors);
}

FString UWurkitMinimapJson::DescribeErrors(const TArray<FWurkitMinimapError>& Errors)
{
	TArray<FString> Lines;
	for (const FWurkitMinimapError& Error : Errors)
	{
		Lines.Add(FString::Printf(TEXT("%s: %s"), *Error.Path, *Error.Message));
	}
	return FString::Join(Lines, TEXT("\n"));
}
