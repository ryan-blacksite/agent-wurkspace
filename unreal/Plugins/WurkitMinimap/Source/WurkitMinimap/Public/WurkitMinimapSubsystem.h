// Purpose: holds the minimap's live state (who is where, on which floor), finds each office in
// Bridget's level by its contract actor name, and asks her camera to glide to a target.
// Owns: the state cache, the world-to-map geometry cache and the open/close/jump requests.
// Notes: this is the whole hook surface Bridget needs. She feeds it snapshots and listens to
// OnJumpRequested; the minimap never moves the camera itself. See unreal/Content/Minimap/README.md.
#pragma once

#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "WurkitMinimapTypes.h"
#include "WurkitMinimapSubsystem.generated.h"

class UWurkitMinimapWidget;

/** Fired when the state or the selected floor changed and the map should repaint. */
DECLARE_DYNAMIC_MULTICAST_DELEGATE(FWurkitMinimapStateChanged);

/** Fired when the floor picker changed the floor. */
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FWurkitMinimapFloorChanged, int32, Floor);

/** Fired when the user asked to go somewhere. Bridget's camera controller does the glide. */
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FWurkitMinimapJumpRequested, const FWurkitMinimapJumpRequest&, Request);

/** Fired when the minimap wants the HUD to show or hide it. */
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FWurkitMinimapVisibilityChanged, bool, bIsOpen);

/** Fired with plain-English text when a payload is rejected or the level is missing actors. */
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FWurkitMinimapProblem, const FString&, ProblemText);

UCLASS()
class WURKITMINIMAP_API UWurkitMinimapSubsystem : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;

	/** The minimap subsystem for this game instance. Null only if the plugin is not loaded. */
	UFUNCTION(BlueprintPure, Category = "Wurkit Minimap", meta = (WorldContext = "WorldContextObject"))
	static UWurkitMinimapSubsystem* Get(const UObject* WorldContextObject);

	// _______________________________________________
	//                 FEED INPUT
	// _______________________________________________
	// Bridget's live feed hands state in. Parsing failures are logged and broadcast, never hidden.

	/** Applies the body of GET /v1/floor (collection or single floor). */
	UFUNCTION(BlueprintCallable, Category = "Wurkit Minimap")
	bool ApplyFloorCollectionJson(const FString& Json);

	UFUNCTION(BlueprintCallable, Category = "Wurkit Minimap")
	void ApplySnapshot(const FWurkitMinimapSnapshot& Snapshot);

	/** Applies one office, for example from an office.updated event. */
	UFUNCTION(BlueprintCallable, Category = "Wurkit Minimap")
	bool ApplyOfficeUpdate(const FWurkitMinimapOffice& Office);

	/** Applies one room, for example from a room.updated event. */
	UFUNCTION(BlueprintCallable, Category = "Wurkit Minimap")
	bool ApplyRoomUpdate(const FWurkitMinimapRoom& Room);

	// _______________________________________________
	//                  LOOKUPS
	// _______________________________________________

	UFUNCTION(BlueprintPure, Category = "Wurkit Minimap")
	bool HasState() const { return Snapshot.Floors.Num() > 0; }

	/** Floors that have any office, ascending, for the floor picker. */
	UFUNCTION(BlueprintCallable, Category = "Wurkit Minimap")
	TArray<int32> GetFloorNumbers() const;

	UFUNCTION(BlueprintCallable, Category = "Wurkit Minimap")
	bool GetFloor(int32 Floor, FWurkitMinimapFloor& OutFloor) const;

	UFUNCTION(BlueprintCallable, Category = "Wurkit Minimap")
	bool FindOffice(const FString& AgentId, FWurkitMinimapOffice& OutOffice) const;

	UFUNCTION(BlueprintCallable, Category = "Wurkit Minimap")
	bool FindRoom(const FString& RoomId, FWurkitMinimapRoom& OutRoom) const;

	/** Every office in the building, for search by agent name. */
	UFUNCTION(BlueprintCallable, Category = "Wurkit Minimap")
	TArray<FWurkitMinimapOffice> GetAllOffices() const;

	/** Every shared room in the building, for search. */
	UFUNCTION(BlueprintCallable, Category = "Wurkit Minimap")
	TArray<FWurkitMinimapRoom> GetAllRooms() const;

	UFUNCTION(BlueprintPure, Category = "Wurkit Minimap")
	int32 GetCurrentFloor() const { return CurrentFloor; }

	/** Floor the camera is on; can differ from GetCurrentFloor while the user previews another level. */
	UFUNCTION(BlueprintPure, Category = "Wurkit Minimap")
	int32 GetCameraFloor() const { return CameraFloor; }

	/** Call when the camera finishes a floor change so jumps use the real source floor. */
	UFUNCTION(BlueprintCallable, Category = "Wurkit Minimap")
	void NotifyCameraFloor(int32 Floor);

	// _______________________________________________
	//              GEOMETRY FROM THE LEVEL
	// _______________________________________________
	// Positions come from Bridget's own actors (office_<agent_id>, room_<id>, floor_<n>), so the map
	// cannot drift from the floor plan. Nothing is guessed: a missing actor is reported.

	/** Call after streaming a floor in or out, or after moving office actors. */
	UFUNCTION(BlueprintCallable, Category = "Wurkit Minimap")
	void MarkGeometryDirty();

	/** Reads actor positions from the level if they are not cached yet. Cheap when nothing changed. */
	UFUNCTION(BlueprintCallable, Category = "Wurkit Minimap")
	void EnsureGeometryReady();

	/** Footprint of one floor in world X/Y, from floor_<n> or the union of its rooms and offices. */
	bool GetFloorFootprint(int32 Floor, FVector2D& OutMin, FVector2D& OutMax) const;

	/** True when the level has given us a footprint for this floor. */
	bool HasFloorGeometry(int32 Floor) const { return FloorFootprints.Contains(Floor); }

	/** World footprint of an office or room actor. False when the actor is not in the level. */
	bool GetOfficeWorldRect(const FString& AgentId, FBox2D& OutRect) const;
	bool GetRoomWorldRect(const FString& RoomId, FBox2D& OutRect) const;

	/** Contract actor names that the feed lists but the level does not contain. */
	UFUNCTION(BlueprintCallable, Category = "Wurkit Minimap")
	TArray<FString> GetMissingActors() const { return MissingActors; }

	/** Where to draw the "you are here" dot. */
	bool GetCameraWorldLocation(FVector2D& OutWorldLocation) const;

	// _______________________________________________
	//             FLOORS, OPEN/CLOSE, JUMPS
	// _______________________________________________

	UFUNCTION(BlueprintCallable, Category = "Wurkit Minimap")
	void RequestFloor(int32 Floor);

	/** Brings the minimap on screen, creating it from WidgetClass when set. */
	UFUNCTION(BlueprintCallable, Category = "Wurkit Minimap")
	UWurkitMinimapWidget* OpenMinimap();

	UFUNCTION(BlueprintCallable, Category = "Wurkit Minimap")
	void CloseMinimap();

	UFUNCTION(BlueprintCallable, Category = "Wurkit Minimap")
	bool IsMinimapOpen() const { return bMinimapOpen; }

	UFUNCTION(BlueprintCallable, Category = "Wurkit Minimap")
	void RequestJumpToOffice(const FString& AgentId);

	UFUNCTION(BlueprintCallable, Category = "Wurkit Minimap")
	void RequestJumpToRoom(const FString& RoomId);

	/** Widget subclass used by OpenMinimap. Leave unset to use the plugin's own class. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Wurkit Minimap")
	TSubclassOf<UWurkitMinimapWidget> WidgetClass;

	UPROPERTY(BlueprintAssignable, Category = "Wurkit Minimap")
	FWurkitMinimapStateChanged OnStateChanged;

	UPROPERTY(BlueprintAssignable, Category = "Wurkit Minimap")
	FWurkitMinimapFloorChanged OnFloorChanged;

	UPROPERTY(BlueprintAssignable, Category = "Wurkit Minimap")
	FWurkitMinimapJumpRequested OnJumpRequested;

	UPROPERTY(BlueprintAssignable, Category = "Wurkit Minimap")
	FWurkitMinimapVisibilityChanged OnVisibilityChanged;

	UPROPERTY(BlueprintAssignable, Category = "Wurkit Minimap")
	FWurkitMinimapProblem OnProblem;

private:
	/** Rebuilds the actor geometry caches from the live level. */
	void RefreshWorldGeometry();

	void ReportProblem(const FString& ProblemText);

	FWurkitMinimapSnapshot Snapshot;
	int32 CurrentFloor = 1;
	int32 CameraFloor = 1;

	/** Contract actor name to world footprint, for offices, rooms and floor_<n>. */
	TMap<FName, FBox2D> ActorRects;
	TMap<int32, FBox2D> FloorFootprints;

	TArray<FString> MissingActors;
	bool bGeometryDirty = true;

	bool bMinimapOpen = false;

	UPROPERTY(Transient)
	TObjectPtr<UWurkitMinimapWidget> MinimapWidget;
};
