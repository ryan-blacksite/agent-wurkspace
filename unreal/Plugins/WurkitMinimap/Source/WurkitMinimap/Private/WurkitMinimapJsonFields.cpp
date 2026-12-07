// Purpose: the implementation of the shared field readers: strings, numbers, arrays, objects, enum
// values and the closed-object check.
// Owns: reading one field at a time and recording a typed error with its JSON path.
// Notes: each reader is deliberately strict; a wrong type is an error, not a converted value.

#include "WurkitMinimapJsonFields.h"

#include "Dom/JsonObject.h"
#include "Dom/JsonValue.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

namespace WurkitMinimapJsonFields
{
	void AddError(FErrors& Errors, EWurkitMinimapErrorCode Code, const FString& Path, const FString& Message)
	{
		FWurkitMinimapError& Error = Errors.AddDefaulted_GetRef();
		Error.Code = Code;
		Error.Path = Path;
		Error.Message = Message;
	}

	FString ChildPath(const FString& Parent, const FString& Field)
	{
		return Parent.IsEmpty() ? Field : Parent + TEXT(".") + Field;
	}

	FString IndexPath(const FString& Parent, int32 Index)
	{
		return FString::Printf(TEXT("%s[%d]"), *Parent, Index);
	}

	void CheckAllowedFields(const TSharedPtr<FJsonObject>& Object, const FString& Path, const TArray<FString>& Allowed, FErrors& Errors)
	{
		for (const TPair<FString, TSharedPtr<FJsonValue>>& Pair : Object->Values)
		{
			if (!Allowed.Contains(Pair.Key))
			{
				AddError(Errors, EWurkitMinimapErrorCode::UnknownField, ChildPath(Path, Pair.Key),
					FString::Printf(TEXT("'%s' is not in the live-state contract."), *Pair.Key));
			}
		}
	}

	bool ReadString(const TSharedPtr<FJsonObject>& Object, const FString& Field, const FString& Path, FString& OutValue, FErrors& Errors)
	{
		if (!Object->TryGetStringField(Field, OutValue))
		{
			AddError(Errors, EWurkitMinimapErrorCode::MissingField, ChildPath(Path, Field),
				FString::Printf(TEXT("'%s' must be a string."), *Field));
			return false;
		}
		return true;
	}

	bool ReadStringOrNull(const TSharedPtr<FJsonObject>& Object, const FString& Field, const FString& Path, FString& OutValue, FErrors& Errors)
	{
		const TSharedPtr<FJsonValue> Value = Object->TryGetField(Field);
		if (!Value.IsValid())
		{
			AddError(Errors, EWurkitMinimapErrorCode::MissingField, ChildPath(Path, Field),
				FString::Printf(TEXT("'%s' is missing."), *Field));
			return false;
		}
		if (Value->IsNull())
		{
			OutValue.Reset();
			return true;
		}
		if (!Value->TryGetString(OutValue))
		{
			AddError(Errors, EWurkitMinimapErrorCode::WrongType, ChildPath(Path, Field),
				FString::Printf(TEXT("'%s' must be a string or null."), *Field));
			return false;
		}
		return true;
	}

	bool ReadInt(const TSharedPtr<FJsonObject>& Object, const FString& Field, const FString& Path, int32& OutValue, FErrors& Errors)
	{
		if (!Object->TryGetNumberField(Field, OutValue))
		{
			AddError(Errors, EWurkitMinimapErrorCode::MissingField, ChildPath(Path, Field),
				FString::Printf(TEXT("'%s' must be an integer."), *Field));
			return false;
		}
		return true;
	}

	bool ReadBool(const TSharedPtr<FJsonObject>& Object, const FString& Field, const FString& Path, bool& bOutValue, FErrors& Errors)
	{
		if (!Object->TryGetBoolField(Field, bOutValue))
		{
			AddError(Errors, EWurkitMinimapErrorCode::MissingField, ChildPath(Path, Field),
				FString::Printf(TEXT("'%s' must be true or false."), *Field));
			return false;
		}
		return true;
	}

	bool ReadObject(const TSharedPtr<FJsonObject>& Object, const FString& Field, const FString& Path, TSharedPtr<FJsonObject>& OutObject, FErrors& Errors)
	{
		const TSharedPtr<FJsonObject>* Found = nullptr;
		if (!Object->TryGetObjectField(Field, Found) || Found == nullptr || !Found->IsValid())
		{
			AddError(Errors, EWurkitMinimapErrorCode::MissingField, ChildPath(Path, Field),
				FString::Printf(TEXT("'%s' must be an object."), *Field));
			return false;
		}
		OutObject = *Found;
		return true;
	}

	bool ReadArray(const TSharedPtr<FJsonObject>& Object, const FString& Field, const FString& Path, const TArray<TSharedPtr<FJsonValue>>*& OutArray, FErrors& Errors)
	{
		OutArray = nullptr;
		if (!Object->TryGetArrayField(Field, OutArray) || OutArray == nullptr)
		{
			AddError(Errors, EWurkitMinimapErrorCode::MissingField, ChildPath(Path, Field),
				FString::Printf(TEXT("'%s' must be an array."), *Field));
			return false;
		}
		return true;
	}

	bool CheckFloorNumber(int32 Floor, const FString& Path, FErrors& Errors)
	{
		if (Floor < 1 || Floor > MaxFloors)
		{
			AddError(Errors, EWurkitMinimapErrorCode::BadValue, Path,
				FString::Printf(TEXT("floor %d is outside 1..%d."), Floor, MaxFloors));
			return false;
		}
		return true;
	}

	bool MatchesContractPrefix(const FString& ActorName, const FString& Prefix, const FString& Path, FErrors& Errors)
	{
		if (!ActorName.StartsWith(Prefix) || ActorName.Len() <= Prefix.Len())
		{
			AddError(Errors, EWurkitMinimapErrorCode::BadValue, Path,
				FString::Printf(TEXT("'%s' must look like %s<id>."), *ActorName, *Prefix));
			return false;
		}
		return true;
	}

	bool ParseStatus(const FString& Value, const FString& Path, EWurkitOfficeStatus& OutStatus, FErrors& Errors)
	{
		if (Value == TEXT("offline")) { OutStatus = EWurkitOfficeStatus::Offline; return true; }
		if (Value == TEXT("idle")) { OutStatus = EWurkitOfficeStatus::Idle; return true; }
		if (Value == TEXT("working")) { OutStatus = EWurkitOfficeStatus::Working; return true; }
		if (Value == TEXT("waiting")) { OutStatus = EWurkitOfficeStatus::Waiting; return true; }
		AddError(Errors, EWurkitMinimapErrorCode::BadValue, Path,
			FString::Printf(TEXT("'%s' is not one of offline, idle, working, waiting."), *Value));
		return false;
	}

	bool ParseLocationKind(const FString& Value, const FString& Path, EWurkitOfficeLocationKind& OutKind, FErrors& Errors)
	{
		if (Value == TEXT("own_office")) { OutKind = EWurkitOfficeLocationKind::OwnOffice; return true; }
		if (Value == TEXT("meeting_room")) { OutKind = EWurkitOfficeLocationKind::MeetingRoom; return true; }
		if (Value == TEXT("lounge")) { OutKind = EWurkitOfficeLocationKind::Lounge; return true; }
		if (Value == TEXT("away")) { OutKind = EWurkitOfficeLocationKind::Away; return true; }
		AddError(Errors, EWurkitMinimapErrorCode::BadValue, Path,
			FString::Printf(TEXT("'%s' is not one of own_office, meeting_room, lounge, away."), *Value));
		return false;
	}

	bool ParseRoomKind(const FString& Value, const FString& Path, EWurkitRoomKind& OutKind, FErrors& Errors)
	{
		if (Value == TEXT("meeting_room")) { OutKind = EWurkitRoomKind::MeetingRoom; return true; }
		if (Value == TEXT("lounge")) { OutKind = EWurkitRoomKind::Lounge; return true; }
		AddError(Errors, EWurkitMinimapErrorCode::BadValue, Path,
			FString::Printf(TEXT("'%s' is not one of meeting_room, lounge."), *Value));
		return false;
	}

	bool DeserializeObject(const FString& Json, TSharedPtr<FJsonObject>& OutRoot, FErrors& Errors)
	{
		const TSharedRef<TJsonReader<>> Reader = TJsonReaderFactory<>::Create(Json);
		if (!FJsonSerializer::Deserialize(Reader, OutRoot) || !OutRoot.IsValid())
		{
			AddError(Errors, EWurkitMinimapErrorCode::NotJson, TEXT("$"), TEXT("the payload is not a JSON object."));
			return false;
		}
		return true;
	}
}
