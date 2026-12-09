// Office interaction with no loose physics (AWK-29).
//
// Chairs (actors tagged WurkitChair) slide and turn along the floor when the visitor walks into
// them. They never tip, never leave their floor, stop at walls and desks, stay within a couple of
// metres of their spot, and drift back home a few seconds after the visitor walks away.
//
// Small decor (actors tagged WurkitPickup) can be picked up with F or the left mouse button.
// While it's held, a faint outline shows where it will land when you look at a flat, clear spot
// on a desk or shelf; F or the left mouse button again eases it down there. X or the right
// mouse button puts it back where it came from, and R turns it. Nothing is dropped or thrown.
//
// Big furniture is never touched. Nothing is saved, so every load starts from the room as built.
// Scripts/interact_tags.py sets the tags.
#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "WurkitInteractSubsystem.generated.h"

class APawn;
class APlayerController;
class AStaticMeshActor;
class STextBlock;
class SWidget;
class UMaterialInterface;

UCLASS()
class WURKITINTERACT_API UWurkitInteractSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual void OnWorldBeginPlay(UWorld& InWorld) override;
	virtual void Deinitialize() override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

	/** How many chairs and pickups this world found, for tests and the log. */
	UFUNCTION(BlueprintPure, Category = "Wurkit Interact")
	int32 NumChairs() const { return Chairs.Num(); }

	UFUNCTION(BlueprintPure, Category = "Wurkit Interact")
	int32 NumPickups() const { return Pickups.Num(); }

	/** True while an item is in the visitor's hand. */
	UFUNCTION(BlueprintPure, Category = "Wurkit Interact")
	bool IsHolding() const { return Held != INDEX_NONE; }

	/** The same actions the keys do, so tests and other UI can drive them. */
	UFUNCTION(BlueprintCallable, Category = "Wurkit Interact")
	void PressUse();

	UFUNCTION(BlueprintCallable, Category = "Wurkit Interact")
	void PressPutBack();

	UFUNCTION(BlueprintCallable, Category = "Wurkit Interact")
	void PressTurn();

	/** Where the outline currently is, and whether a set-down there would be accepted. */
	UFUNCTION(BlueprintPure, Category = "Wurkit Interact")
	bool GetPlacement(FTransform& OutTransform) const { OutTransform = GhostTransform; return bGhostValid; }

protected:
	virtual bool DoesSupportWorldType(const EWorldType::Type WorldType) const override;

private:
	struct FChair
	{
		TWeakObjectPtr<AActor> Actor;
		FVector HomeLocation = FVector::ZeroVector;
		FRotator HomeRotation = FRotator::ZeroRotator;
		FVector LocalCenter = FVector::ZeroVector;   // bounds centre relative to the pivot, unrotated
		float Radius = 30.f;        // how close the visitor's edge can come to the centre
		float SweepRadius = 25.f;   // footprint used to test walls and desks
		float BandBottom = 0.f;     // world Z range the chair occupies
		float BandTop = 100.f;
		float IdleSeconds = 0.f;
		bool bAway = false;
	};

	struct FPickup
	{
		TWeakObjectPtr<AStaticMeshActor> Actor;
		FVector LocalCenter = FVector::ZeroVector;   // mesh bounds centre, scaled, unrotated
		FVector LocalExtent = FVector(5.f);           // mesh bounds half size, scaled
		float BottomOffset = 0.f;                     // pivot height above the item's base, upright
	};

	enum class EHand : uint8 { Empty, Holding, Settling };

	void FindActors(UWorld& World);
	void UpdateChairs(float DeltaTime, APawn& Pawn);
	void UpdateHand(float DeltaTime, APlayerController& PC, APawn& Pawn);
	void ReadKeys(APlayerController& PC);

	FVector ChairCenter(const FChair& Chair) const;
	float ChairSweep(const FChair& Chair, const FVector& Center, const FVector& Move, bool bIgnoreChairs, const APawn* Pawn) const;

	int32 FindFocus(const FVector& Eye, const FVector& Forward, const APawn* Pawn) const;
	bool SomethingRestsOn(int32 Index) const;
	bool FindPlacement(const FVector& Eye, const FVector& Forward, const APawn* Pawn, FTransform& Out) const;
	bool IsSpotClear(int32 Index, const FTransform& At, const APawn* Pawn) const;
	FBox ItemBoxAt(int32 Index, const FTransform& At) const;

	void BeginSettle(const FTransform& To);
	void EnsureGhost(int32 Index);
	void HideGhost();

	void ShowHint(const FText& Text);
	void AddHintWidget();
	void RemoveHintWidget();

	TArray<FChair> Chairs;
	TArray<FPickup> Pickups;

	EHand Hand = EHand::Empty;
	int32 Held = INDEX_NONE;
	int32 Focus = INDEX_NONE;
	FTransform PickedFrom;
	float HeldYawOffset = 0.f;          // item yaw minus camera yaw, kept while carrying
	FTransform SettleFrom;
	FTransform SettleTo;
	float SettleAlpha = 0.f;

	TWeakObjectPtr<AStaticMeshActor> Ghost;
	FTransform GhostTransform;
	bool bGhostValid = false;

	UPROPERTY(Transient)
	TObjectPtr<UMaterialInterface> GhostMaterial = nullptr;

	bool bUsePressed = false;
	bool bPutBackPressed = false;
	bool bTurnPressed = false;
	float NoSpotHintSeconds = 0.f;

	TSharedPtr<SWidget> HintWidget;
	TSharedPtr<STextBlock> HintText;
	FText HintShown;
};
