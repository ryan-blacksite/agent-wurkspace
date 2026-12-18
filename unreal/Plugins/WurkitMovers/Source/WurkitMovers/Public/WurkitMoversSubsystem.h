// Movers for the city (job 1165): escalators, elevators and doors.
//
// Escalators: an actor tagged WurkEscalator carries any pawn standing on it between
// its two end points. The ends are WurkEscalatorPoint actors tagged i:0 and i:1 (tied to
// their escalator with esc:<id>, by being attached to it, or by being near it); without
// points they come from the escalator's own bounds. speed:<cm/s> sets the speed.
//
// Elevators: an actor tagged WurkElevator is the shaft, WurkElevatorCar the car and
// WurkElevatorStop the floors, tagged stop:<n> with the floor number. The car's underside
// rests at a stop's Z. E calls the car from outside, opens and closes its doors from
// inside, and pressing 0-9 (or looking at a WurkElevatorButton and pressing E) picks a
// floor. lift:<id> ties a bank's cars, stops and buttons to the right elevator; without
// it they are grouped by distance.
//
// Doors: each actor tagged WurkDoor is one leaf. It opens as the visitor comes near and
// closes again a moment after they leave. door:slide slides it along its width (door:slide-
// the other way); otherwise it swings, with door:hinge+ / door:hinge- picking the hinge edge.
//
// Nothing is saved: every load starts from the level as built.
#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "WurkitMoversSubsystem.generated.h"

class AActor;
class APawn;
class APlayerController;
class SWidget;
class STextBlock;
class USceneComponent;

UCLASS()
class WURKITMOVERS_API UWurkitMoversSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual void OnWorldBeginPlay(UWorld& InWorld) override;
	virtual void Deinitialize() override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

	/** How many movers this world found, for tests and the log. */
	UFUNCTION(BlueprintPure, Category = "Wurkit Movers")
	int32 NumEscalators() const { return Escalators.Num(); }

	UFUNCTION(BlueprintPure, Category = "Wurkit Movers")
	int32 NumElevators() const { return Elevators.Num(); }

	UFUNCTION(BlueprintPure, Category = "Wurkit Movers")
	int32 NumDoors() const { return Doors.Num(); }

protected:
	virtual bool DoesSupportWorldType(const EWorldType::Type WorldType) const override;

private:
	struct FEscalator
	{
		TWeakObjectPtr<AActor> Actor;
		FVector EndA = FVector::ZeroVector;
		FVector EndB = FVector::ZeroVector;
		FVector Direction = FVector::UpVector;   // A to B, unit length
		float Length = 0.f;
		float Speed = 120.f;                    // cm/s
	};

	struct FElevatorStop
	{
		int32 Floor = 0;
		FVector Location = FVector::ZeroVector;
		TWeakObjectPtr<AActor> Actor;
	};

	struct FElevator
	{
		TWeakObjectPtr<AActor> Actor;
		TWeakObjectPtr<AActor> Car;
		TArray<FElevatorStop> Stops;
		TArray<TWeakObjectPtr<AActor>> Buttons;
		FString Id;
		float Speed = 260.f;                   // cm/s
		float BottomOffset = 0.f;              // car origin above its underside
		int32 AtStop = INDEX_NONE;
		int32 TargetStop = INDEX_NONE;
		float DoorHold = 0.f;                  // seconds the doors stay open
	};

	struct FDoor
	{
		TWeakObjectPtr<AActor> Actor;
		TWeakObjectPtr<USceneComponent> Parent;  // the component it is attached to, if any
		FTransform ClosedLocal;                 // relative to Parent, or world when unattached
		FTransform OpenLocal;
		FBox LocalBox = FBox(ForceInit);         // in the door's own space
		float Alpha = 0.f;                      // 0 closed, 1 open
		float Hold = 0.f;                       // seconds until it starts closing
	};

	void FindMovers(UWorld& World);
	void BuildEscalators(const TArray<AActor*>& Actors, const TArray<AActor*>& Points);
	void BuildElevators(const TArray<AActor*>& Actors, const TArray<AActor*>& Cars, const TArray<AActor*>& Stops, const TArray<AActor*>& Buttons);
	void BuildDoors(const TArray<AActor*>& Actors);

	void TickEscalators(float DeltaTime);
	void TickElevators(float DeltaTime, APawn& Pawn, APlayerController& PC);
	void TickDoors(float DeltaTime, APawn& Pawn);

	bool IsStandingOn(const APawn& Pawn, const FEscalator& Escalator) const;
	void CarryPawn(APawn& Pawn, const FVector& Delta, const FVector& Direction, float Speed) const;

	/** Where a stop is now: its actor may ride a moving deck. */
	FVector StopLocation(const FElevatorStop& Stop) const;
	bool IsInsideCar(const FElevator& Lift, const APawn& Pawn) const;
	void CarryRiders(const FElevator& Lift, const FVector& Delta);
	void CallNearestStop(FElevator& Lift, const APawn& Pawn);
	int32 FindStopIndex(const FElevator& Lift, int32 Floor) const;
	int32 FindNearestElevator(const FVector& At, float MaxDistance) const;
	int32 FindLookedAtButton(APlayerController& PC, const APawn& Pawn, int32& OutFloor) const;

	void AddHintWidget();
	void RemoveHintWidget();
	void ShowHint(const FText& Text);

	static bool BelongsTo(const AActor* Actor, const AActor* Owner);
	static void MakeMovable(AActor* Actor);

	TArray<FEscalator> Escalators;
	TArray<FElevator> Elevators;
	TArray<FDoor> Doors;

	TSharedPtr<SWidget> HintWidget;
	TSharedPtr<STextBlock> HintText;
	FText HintShown;
};
