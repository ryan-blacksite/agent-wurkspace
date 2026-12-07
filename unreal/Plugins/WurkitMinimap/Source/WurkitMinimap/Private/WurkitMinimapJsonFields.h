// Purpose: the small field readers the minimap parser shares: strings, numbers, arrays, objects,
// enum values and the closed-object check.
// Owns: reading one field at a time and recording a typed error with a JSON path. Private to the
// plugin; nothing outside the parser should call these.
// Notes: every reader returns false and records why. Nothing is defaulted quietly (EH-1, EH-3).
#pragma once

#include "CoreMinimal.h"
#include "WurkitMinimapTypes.h"

class FJsonObject;
class FJsonValue;

namespace WurkitMinimapJsonFields
{
	using FErrors = TArray<FWurkitMinimapError>;

	constexpr int32 MaxFloors = 5;
	constexpr int32 MaxOffices = 70;

	void AddError(FErrors& Errors, EWurkitMinimapErrorCode Code, const FString& Path, const FString& Message);
	FString ChildPath(const FString& Parent, const FString& Field);
	FString IndexPath(const FString& Parent, int32 Index);

	/** The contract sets additionalProperties: false, so an unknown field is an error. */
	void CheckAllowedFields(const TSharedPtr<FJsonObject>& Object, const FString& Path, const TArray<FString>& Allowed, FErrors& Errors);

	bool ReadString(const TSharedPtr<FJsonObject>& Object, const FString& Field, const FString& Path, FString& OutValue, FErrors& Errors);
	bool ReadStringOrNull(const TSharedPtr<FJsonObject>& Object, const FString& Field, const FString& Path, FString& OutValue, FErrors& Errors);
	bool ReadInt(const TSharedPtr<FJsonObject>& Object, const FString& Field, const FString& Path, int32& OutValue, FErrors& Errors);
	bool ReadBool(const TSharedPtr<FJsonObject>& Object, const FString& Field, const FString& Path, bool& bOutValue, FErrors& Errors);
	bool ReadObject(const TSharedPtr<FJsonObject>& Object, const FString& Field, const FString& Path, TSharedPtr<FJsonObject>& OutObject, FErrors& Errors);
	bool ReadArray(const TSharedPtr<FJsonObject>& Object, const FString& Field, const FString& Path, const TArray<TSharedPtr<FJsonValue>>*& OutArray, FErrors& Errors);

	bool CheckFloorNumber(int32 Floor, const FString& Path, FErrors& Errors);
	bool MatchesContractPrefix(const FString& ActorName, const FString& Prefix, const FString& Path, FErrors& Errors);

	bool ParseStatus(const FString& Value, const FString& Path, EWurkitOfficeStatus& OutStatus, FErrors& Errors);
	bool ParseLocationKind(const FString& Value, const FString& Path, EWurkitOfficeLocationKind& OutKind, FErrors& Errors);
	bool ParseRoomKind(const FString& Value, const FString& Path, EWurkitRoomKind& OutKind, FErrors& Errors);

	/** Reads a JSON object from text; records NotJson with the reason when that fails. */
	bool DeserializeObject(const FString& Json, TSharedPtr<FJsonObject>& OutRoot, FErrors& Errors);
}
