// WurkitRides: the ride system for the Dec 17 "Everything works" contract (SWARM 1163).
//
// Every ride built to the contract becomes rideable: walk up to its WurkRideStation,
// press E to ride, seated first-person in the car, cabin or basket. The ride runs and
// lets you off at the station; E gets you off early only at a stop.
//
// Contract tags (on actors):
// - Every actor of one ride carries `ride:<id>`. One WurkRideStation box, tagged
//   `type:track`, `type:wheel`, `type:tower`, `type:cable` or `type:balloon` (`slide`
//   on water slides).
// - Path: point actors tagged WurkRidePoint and `i:<n>` every 2-5 m (the point's
//   roll is the track's bank), with `lift`, `launch:<km/h>` or `brake` on the point
//   where that segment starts.
// - Cars, cabins and baskets: tagged WurkRideCar and `car:<n>`, `seat:<cm>` for the
//   seat (eye) height above the car origin.
// - Wheels: a WurkRideHub actor and WurkFerrisCabin cabins with their origin at the
//   hang point.
//
// Types:
// - `track`: coasters, flumes, raft slides. Speed from gravity plus lift, launch
//   and brake segments; loops and inversions come from the path. Cars tagged
//   `car:<n>` run as one train.
// - `wheel`: the hub turns, cabins stay upright. Boards at the station angle.
// - `tower`: drop and swing rides. Cars shuttle up slowly and come down fast along
//   the path; the bottom is the stop.
// - `cable`: gondolas, cable cars, ziplines. Cabins circulate on closed loops and
//   shuttle there and back on open lines; the ends (and the station) are stops.
// - `balloon`: baskets rise, drift the point route and land back at the start.
//
// Legacy pickups (older scripts): lone WurkRide slide markers (centreline read from
// Content/Rides when the script wrote one), WurkFerrisCabin cabins grouped by label
// into a wheel, WurkCableCabin cabins grouped by label into a cable shuttle.
//
// Unreal's own components only. No input bindings: the E key is polled, so any pawn
// with a first-person view works. Nothing is saved.
#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "WurkitRideSubsystem.generated.h"

class AActor;
class APawn;
class APlayerController;

UCLASS()
class WURKITRIDES_API UWurkitRideSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual void OnWorldBeginPlay(UWorld& InWorld) override;
	virtual void Deinitialize() override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

	/** How many contract rides (including legacy pickups) this world has. */
	UFUNCTION(BlueprintPure, Category = "Wurkit Rides")
	int32 NumRides() const { return Rides.Num(); }

	/** How many visitors are currently riding. */
	UFUNCTION(BlueprintPure, Category = "Wurkit Rides")
	int32 NumRiding() const { return Sessions.Num(); }

	/** True while the first local visitor is riding. */
	UFUNCTION(BlueprintPure, Category = "Wurkit Rides")
	bool IsRiding() const;

	/** The ride id the first local visitor is on, or empty. */
	UFUNCTION(BlueprintPure, Category = "Wurkit Rides")
	FString CurrentRideId() const;

	/** The same action the E key does, so tests and other UI can drive it. */
	UFUNCTION(BlueprintCallable, Category = "Wurkit Rides")
	void PressUse();

protected:
	virtual bool DoesSupportWorldType(const EWorldType::Type WorldType) const override;

private:
	enum class ERideType : uint8 { Track, Wheel, Tower, Cable, Balloon };
	enum class ECarMode : uint8 { None, Train, Convoy, Wheel };

	struct FCar
	{
		TWeakObjectPtr<AActor> Actor;
		int32 Slot = 0;                       // car:<n>, or order found
		FVector SeatLocal = FVector(60.f, 0.f, 120.f); // eye offset in car space
		FVector InitPos = FVector::ZeroVector;
		FQuat InitQuat = FQuat::Identity;
		FVector FormLocal = FVector::ZeroVector; // convoy: offset in start-frame space
		FQuat FormRel = FQuat::Identity;         // convoy: rotation relative to start frame
		double TrainOffset = 0.0;             // train: cm behind the lead car
		double CabinAngle = 0.0;              // wheel: rest angle in the wheel plane
	};

	struct FRide
	{
		FString Id;
		ERideType Type = ERideType::Track;
		ECarMode CarMode = ECarMode::None;
		bool bSlide = false;
		// Path (track, tower, cable, balloon; empty for pure wheels).
		TArray<FVector> Pts;
		TArray<float> BankDeg;
		TArray<float> LaunchCms;   // per point, 0 = none
		TArray<bool> bLiftSeg;     // segment starting at this point is a lift
		TArray<bool> bBrakeSeg;    // segment starting at this point is a brake
		TArray<double> Cum;        // cumulative length at each point
		double TotalLen = 0.0;
		bool bClosed = false;
		TArray<FCar> Cars;
		// Station.
		bool bHasStation = false;
		FVector StationPos = FVector::ZeroVector;
		float StationRadius = 500.f;
		double StationDist = 0.0;  // path distance nearest the station
		// Wheel geometry (also used for legacy wheels without a hub).
		FVector WheelCenter = FVector::ZeroVector;
		FVector WheelU = FVector::ForwardVector;
		FVector WheelW = FVector::RightVector;
		FVector WheelAxis = FVector::UpVector;
		double WheelRadius = 0.0;
		double StopAngle = 0.0;    // wheel angle that sits at the boarding point
		FVector StopPos = FVector::ZeroVector; // world boarding point for wheels/legacy
		// Sim state.
		double Distance = 0.0;
		double PrevDistance = 0.0;
		int32 Direction = 1;
		double Speed = 0.0;
		double Dwell = 0.0;
		bool bDwellStop = false;   // this dwell is a stop (E gets you off)
		double Angle = 0.0;        // wheel rotation offset, radians
		bool bValid = false;
	};

	struct FSession
	{
		TWeakObjectPtr<APawn> Pawn;
		int32 RideIdx = INDEX_NONE;
		int32 Slot = 0;
	};

	void FindRides(UWorld& World);
	void AddContractRide(UWorld& World, const FString& Id, const TArray<AActor*>& Members);
	void AddLegacyWheel(UWorld& World, const FString& Group, const TArray<AActor*>& Cabins);
	void AddLegacyCable(UWorld& World, const FString& Group, const TArray<AActor*>& Cabins);
	void AddLegacySlide(UWorld& World, AActor* Marker);
	bool LoadLegacyPoints(const FString& Label, TArray<FVector>& OutPts) const;

	void FinishRideSetup(FRide& Ride);
	void ComputeWheelGeometry(FRide& Ride, const FVector& HubPos, bool bHasHub);
	double NearestOnPath(const FRide& Ride, const FVector& Pos) const;
	void SamplePath(const FRide& Ride, double Dist, int32 Direction, FVector& OutLoc, FQuat& OutQuat) const;
	void PlaceCars(UWorld& World, FRide& Ride);
	void TickRide(UWorld& World, FRide& Ride, float DeltaTime, bool bHasRider, bool bHasWaiter);

	bool EdgeEaten(APlayerController* PC);
	void TryBoard(UWorld& World, APlayerController* PC, APawn* Pawn);
	void TryAlight(UWorld& World, APlayerController* PC, int32 SessionIdx);
	void PlaceRider(UWorld& World, const FRide& Ride, const FSession& Session) const;
	void EndSession(UWorld& World, int32 SessionIdx, bool bPlaceAtExit);
	bool FindExitGround(UWorld& World, const FVector& At, FVector& Out) const;
	void Say(APlayerController* PC, int32 Key, const FString& Text);

	int32 FindSession(APawn* Pawn) const;
	int32 FindFreeSlot(const FRide& Ride) const;

	static bool TagValue(const AActor* Actor, const TCHAR* Prefix, FString& Out);
	static bool HasExactTag(const AActor* Actor, const TCHAR* Tag);
	static const TCHAR* TypeTag(ERideType Type);

	TArray<FRide> Rides;
	TArray<FSession> Sessions;
	TMap<APlayerController*, bool> PrevE;
	TMap<APlayerController*, FString> LastPrompt;
	bool bUiUse = false;
};
