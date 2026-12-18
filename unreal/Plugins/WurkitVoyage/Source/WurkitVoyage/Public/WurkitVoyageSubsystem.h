// Ship voyages for the city (sys_voyage).
//
// Contract (SWARM.md, "Everything works"):
// - An actor tagged WurkShip, and everything attached to it, sails along WurkShipRoute
//   point actors in `i:<n>` order at about 20 knots, docks at each end at a WurkShipBerth,
//   waits, and sails back on a timetable shown on WurkShipBoard boards.
// - Visitors walk freely on board while it moves and are carried along with the decks;
//   they board and leave over WurkGangway gangways.
// - The ship and everyone on it stay loaded the whole way.
// - Boards show the arrival a minute before docking.
//
// Optional tags (all others use these defaults):
// - On the ship: `route:<name>` picks which route points/berths/boards belong to it
//   (default: every untagged one), `speed:<knots>` (default 20), `dwell:<seconds>`
//   how long it waits at each berth (default 120).
// - On a berth: `name:<text>` for the timetable (default: the actor label).
// - Ship-attached gangways are modelled with the plank along local X, deployed pose as
//   built in the editor (the ship starts docked); they pitch up while sailing and settle
//   back to exactly the built pose for docking. Shore-side gangways are left alone.
#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "WurkitVoyageSubsystem.generated.h"

class AActor;
class ACharacter;
class UTextRenderComponent;

UCLASS()
class WURKITVOYAGE_API UWurkitVoyageSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual void OnWorldBeginPlay(UWorld& InWorld) override;
	virtual void Deinitialize() override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

	/** How many ships this world is sailing, for tests and the log. */
	UFUNCTION(BlueprintPure, Category = "Wurkit Voyage")
	int32 NumShips() const { return Ships.Num(); }

	/** One-line status for a ship (docked/sailing, destination, countdown). */
	UFUNCTION(BlueprintPure, Category = "Wurkit Voyage")
	FString GetShipStatus(int32 ShipIndex) const;

protected:
	virtual bool DoesSupportWorldType(const EWorldType::Type WorldType) const override;
	virtual bool IsTickable() const override;

private:
	struct FRouteStop
	{
		TWeakObjectPtr<AActor> Actor;
		FString Name;
	};

	enum class ESailState : uint8 { Docked, Sailing };

	struct FShip
	{
		TWeakObjectPtr<AActor> Actor;
		FString RouteName;
		TArray<FVector> Points;
		TArray<float> CumLen;
		float RouteLen = 0.f;
		float CruiseSpeed = 1028.9f; // cm/s, about 20 knots
		float DwellSeconds = 120.f;
		ESailState State = ESailState::Docked;
		float DistanceAlong = 0.f; // cm from Points[0]
		int32 Direction = +1;      // +1 towards the last point, -1 towards the first
		float DepartAt = 0.f;      // world time when a docked ship leaves
		float DockYaw = 0.f;
		float Radius = 3000.f; // horizontal carry/trace radius round the ship
		FRouteStop EndA;
		FRouteStop EndB;
		bool bWarnedNoRoute = false;
	};

	struct FGangway
	{
		TWeakObjectPtr<AActor> Actor;
		FTransform Home;
		int32 ShipIndex = INDEX_NONE; // owning ship when ship-attached, else INDEX_NONE
		TWeakObjectPtr<AActor> Berth; // nearest berth for shore-side gangways
		float PitchBlend = 0.f; // 0 deployed (home), 1 stowed (pitched up)
	};

	struct FBoard
	{
		TWeakObjectPtr<AActor> Actor;
		FString RouteName;
		TArray<TWeakObjectPtr<UTextRenderComponent>> Lines;
	};

	static bool HasTag(const AActor* Actor, const FString& Tag);
	static bool TagValue(const AActor* Actor, const FString& Prefix, FString& OutValue);
	static int32 RouteOrder(const AActor* Actor);

	void FindActors(UWorld& World);
	void BuildRoute(FShip& Ship, const TArray<AActor*>& Points);
	void PinLoaded(AActor* Ship) const;
	void UpdateShip(FShip& Ship, float DeltaTime, float Now);
	void Locate(const FShip& Ship, float Distance, FVector& OutPos, FVector& OutDir) const;
	void CarryPassengers(const FShip& Ship, const FVector& PrevLoc, float PrevYaw, const FVector& NewLoc, float NewYaw);
	bool IsOnShip(const ACharacter* Character, const FShip& Ship) const;
	bool ActorInShipHierarchy(const AActor* Actor, const AActor* ShipRoot) const;
	void UpdateGangways(float DeltaTime);
	void UpdateBoards(float DeltaTime, float Now);
	FString ShipStatusText(const FShip& Ship, float Now) const;
	static FString ClockIn(const FDateTime& Base, float SecondsAhead);
	static FString Countdown(float Seconds);

	TArray<FShip> Ships;
	TArray<FGangway> Gangways;
	TArray<FBoard> Boards;
	TArray<TWeakObjectPtr<AActor>> Berths;
	float BoardTimer = 0.f;
};
