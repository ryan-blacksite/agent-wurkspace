// Purpose: swimming and water play in the city. WurkSwim volumes become water the visitor can
// swim, float and dive in, and climb out of at ladders, steps and beach edges; WurkCurrent point
// chains carry swimmers along lazy rivers; WurkWaves raises and lowers a wave pool's surface and
// the swimmers on it; WurkSurf is a standing wave ridden on a board.
// Owns: the water/wave/current/surf read from the level, the visitor's swim state (enter, float,
// dive, climb out) and the surf board. It changes only the visitor's own movement component, and
// only while they are in the water.
// Notes: the water scripts set the tags; nothing here is saved, and leaving the water restores
// the pawn exactly as it was.

#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "WurkitSwimTypes.h"
#include "WurkitSwimSubsystem.generated.h"

class APawn;
class APlayerController;
class UCharacterMovementComponent;
class UStaticMeshComponent;

UCLASS()
class WURKITSWIM_API UWurkitSwimSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual void OnWorldBeginPlay(UWorld& InWorld) override;
	virtual void Deinitialize() override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

	/** True while the visitor is swimming. */
	UFUNCTION(BlueprintPure, Category = "Wurkit Swim")
	bool IsSwimming() const { return bSwimming; }

	/** True while the visitor is riding a WurkSurf standing wave. */
	UFUNCTION(BlueprintPure, Category = "Wurkit Swim")
	bool IsSurfing() const { return bSurfing; }

	/** The water surface (with any wave on it) the visitor last swam in. */
	UFUNCTION(BlueprintPure, Category = "Wurkit Swim")
	float GetSurfaceZ() const { return SurfaceZ; }

	/** How many WurkSwim volumes the level has, for tests and the log. */
	UFUNCTION(BlueprintPure, Category = "Wurkit Swim")
	int32 NumWaterVolumes() const { return Volumes.Num(); }

protected:
	virtual bool DoesSupportWorldType(const EWorldType::Type WorldType) const override;

private:
	void RefreshWorld();
	void UpdateSwimmer(APawn& Pawn, APlayerController& PC, float DeltaTime);
	void EnterWater(APawn& Pawn);
	void LeaveWater(APawn& Pawn);

	bool FindWaterAt(const FVector& At, float HalfHeight, float SurfaceSlack, float& OutSurfaceZ, float& OutFloorZ, FBox& OutBounds) const;
	float WaveOffsetAt(const FVector2D& XY, float Time) const;
	bool CurrentVelocityAt(const FVector& At, FVector& OutVelocity) const;
	const FWurkitSurfWave* FindSurfAt(const FVector& At) const;
	bool IsNearLadder(const FVector& At) const;
	bool HasGroundBeyond(const FVector& At, const FBox& Water, float SurfaceZ, const AActor* Ignore) const;

	void UpdateSurf(APawn& Pawn, UCharacterMovementComponent& Move, const FWurkitSurfWave& Surf, float Now, float DeltaTime);
	void ShowBoard(APawn& Pawn, bool bShow, const FRotator& Sway);

	TArray<FWurkitSwimVolume> Volumes;
	TArray<FWurkitWaveZone> WaveZones;
	TArray<FWurkitCurrentChain> CurrentChains;
	TArray<FWurkitSurfWave> SurfWaves;
	TArray<FBox> Ladders;

	bool bSwimming = false;
	bool bSurfing = false;
	TWeakObjectPtr<APawn> Swimmer;
	uint8 SavedMovementMode = 0;
	float SavedGravityScale = 1.f;
	float SavedMaxSwimSpeed = 300.f;
	float SurfaceZ = 0.f;
	float RescanTimer = 0.f;
	FVector LastScanAt = FVector::ZeroVector;
	float ExitCooldown = 0.f;

	UPROPERTY(Transient)
	TObjectPtr<UStaticMeshComponent> Board = nullptr;
};
