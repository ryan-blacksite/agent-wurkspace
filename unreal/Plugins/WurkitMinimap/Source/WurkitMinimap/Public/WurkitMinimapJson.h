// Purpose: turns contract JSON (GET /v1/floor and the office.updated payload) into the minimap's
// structs, and reports every contract violation instead of guessing at a value.
// Owns: parsing and validation only. No HTTP, no retries, no silent defaults.
// Notes: the contract is closed (additionalProperties: false), so an unknown field is an error.
// Actor names fall back to the contract naming rule office_<agent_id> when the feed omits them.
#pragma once

#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "WurkitMinimapTypes.h"
#include "WurkitMinimapJson.generated.h"

UCLASS()
class WURKITMINIMAP_API UWurkitMinimapJson : public UBlueprintFunctionLibrary
{
	GENERATED_BODY()

public:
	/**
	 * Parses the body of GET /v1/floor. Accepts both shapes the contract allows: a floor collection
	 * ({"floors": [...]}) and a single floor ({"floor": N, "rooms": [], "offices": []}).
	 * Returns false and fills OutErrors when the payload does not match the contract.
	 */
	UFUNCTION(BlueprintCallable, Category = "Wurkit Minimap")
	static bool ParseFloorCollection(const FString& Json, FWurkitMinimapSnapshot& OutSnapshot, TArray<FWurkitMinimapError>& OutErrors);

	/** Parses one office object, for example the "office" field of an office.updated event. */
	UFUNCTION(BlueprintCallable, Category = "Wurkit Minimap")
	static bool ParseOfficeObject(const FString& Json, FWurkitMinimapOffice& OutOffice, TArray<FWurkitMinimapError>& OutErrors);

	/** Parses one room object, for example the "room" field of a room.updated event. */
	UFUNCTION(BlueprintCallable, Category = "Wurkit Minimap")
	static bool ParseRoomObject(const FString& Json, FWurkitMinimapRoom& OutRoom, TArray<FWurkitMinimapError>& OutErrors);

	/** One line per problem, safe to show on screen or log. */
	UFUNCTION(BlueprintCallable, Category = "Wurkit Minimap")
	static FString DescribeErrors(const TArray<FWurkitMinimapError>& Errors);
};
