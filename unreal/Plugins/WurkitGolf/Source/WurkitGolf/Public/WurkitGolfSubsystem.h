// Playable golf for the city courses (sys_golf).
//
// Course contract (built by the golf_course row, row 1182):
//   - Tees: actors tagged WurkGolfTee with `hole:<n>` and `par:<p>` (optional `mini`).
//   - Cups: actors tagged WurkGolfCup with `hole:<n>`.
//   - Surfaces: actors tagged WurkFairway, WurkRough, WurkSand, WurkGreen or WurkWater.
// Holes with a `mini` tee, or a tee-to-cup distance under 40 m, play with the putter only,
// so the city's mini golf courses just work.
//
// How a round plays:
//   - Walk to the next tee and press E to start the hole. The ball is placed on the tee.
//   - Pick a club with 1-8, aim with the mouse (or A/D), press E to start the swing meter,
//     E again to lock power, E a third time to strike at the accuracy needle.
//   - The ball flies with loft, backspin lift, drag and wind, then bounces and rolls
//     according to the surface it lands on. Water costs a penalty stroke and a drop
//     at the last dry lie. A lost ball replays from the previous lie.
//   - On the green (or any mini hole) only the putter is used, and a read line shows
//     how the ground falls away along the aim. Get the ball in the cup to finish.
//   - C toggles the scorecard, X cancels the meter, N skips to the next tee.
#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "WurkitGolfSubsystem.generated.h"

class APawn;
class APlayerController;
class AStaticMeshActor;
class STextBlock;
class SWidget;

UCLASS()
class WURKITGOLF_API UWurkitGolfSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual void OnWorldBeginPlay(UWorld& InWorld) override;
	virtual void Deinitialize() override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

	/** Holes found on the course, in playing order. */
	UFUNCTION(BlueprintPure, Category = "Wurkit Golf")
	int32 NumHoles() const { return HoleOrder.Num(); }

	/** The hole number currently played (the `hole:<n>` value), or 0 between rounds. */
	UFUNCTION(BlueprintPure, Category = "Wurkit Golf")
	int32 CurrentHoleNumber() const { return CurrentHole; }

	UFUNCTION(BlueprintPure, Category = "Wurkit Golf")
	int32 HoleNumber(int32 OrderIndex) const;

	UFUNCTION(BlueprintPure, Category = "Wurkit Golf")
	int32 HolePar(int32 OrderIndex) const;

	UFUNCTION(BlueprintPure, Category = "Wurkit Golf")
	int32 HoleStrokes(int32 OrderIndex) const;

	UFUNCTION(BlueprintPure, Category = "Wurkit Golf")
	bool HoleFinished(int32 OrderIndex) const;

	UFUNCTION(BlueprintPure, Category = "Wurkit Golf")
	int32 TotalPar() const;

	UFUNCTION(BlueprintPure, Category = "Wurkit Golf")
	int32 TotalStrokes() const;

	/** Strokes over/under par across finished holes. */
	UFUNCTION(BlueprintPure, Category = "Wurkit Golf")
	int32 ScoreToPar() const;

	UFUNCTION(BlueprintPure, Category = "Wurkit Golf")
	bool IsRoundActive() const;

	UFUNCTION(BlueprintPure, Category = "Wurkit Golf")
	bool IsBallInPlay() const;

	UFUNCTION(BlueprintPure, Category = "Wurkit Golf")
	FString CurrentClubName() const;

	UFUNCTION(BlueprintPure, Category = "Wurkit Golf")
	FString LieName() const;

	UFUNCTION(BlueprintPure, Category = "Wurkit Golf")
	FString WindText() const;

	UFUNCTION(BlueprintPure, Category = "Wurkit Golf")
	FString ScorecardText() const;

	/** The same actions the keys do, so tests and other UI can drive them. */
	UFUNCTION(BlueprintCallable, Category = "Wurkit Golf")
	void PressUse();

	UFUNCTION(BlueprintCallable, Category = "Wurkit Golf")
	void PressCancel();

	UFUNCTION(BlueprintCallable, Category = "Wurkit Golf")
	void SelectClub(int32 ClubIndex);

	UFUNCTION(BlueprintCallable, Category = "Wurkit Golf")
	void ToggleScorecard();

	UFUNCTION(BlueprintCallable, Category = "Wurkit Golf")
	void SkipHole();

protected:
	virtual bool DoesSupportWorldType(const EWorldType::Type WorldType) const override;

private:
	enum class EState : uint8
	{
		Idle,        // between holes: walk to the next tee, E starts it
		Aiming,      // ball placed: pick a club, aim, E starts the meter
		MeterPower,  // bar sweeps 0-100: E locks power
		MeterAim,    // needle sweeps: E strikes at the needle
		Flight,      // ball in the air
		Roll,        // ball on the ground and moving
		Holed,       // ball in the cup: E moves to the next tee
		RoundDone    // card stays up
	};

	enum class ELie : uint8
	{
		Unknown,
		Fairway,
		Rough,
		Sand,
		Green,
		Water
	};

	struct FTee
	{
		TWeakObjectPtr<AActor> Actor;
		int32 Hole = 0;
		int32 Par = 4;
		bool bMini = false;
	};

	struct FCup
	{
		TWeakObjectPtr<AActor> Actor;
		int32 Hole = 0;
	};

	struct FScore
	{
		int32 Par = 4;
		int32 Strokes = 0;
		bool bHoled = false;
		bool bPlayed = false;
	};

	struct FGround
	{
		float Restitution = 0.4f;   // bounce kept on the surface normal
		float TangentKeep = 0.8f;   // bounce kept along the surface
		float RollFriction = 1.5f;  // rolling slowdown per second
	};

	void FindCourse(UWorld& World);
	const FTee* FindTee(int32 Hole) const;
	const FCup* FindCup(int32 Hole) const;
	void TryStartHole(APawn& Pawn);
	void StartHole(const FTee& Tee);
	static FGround GroundFor(ELie Lie);
	void Strike();
	void SimulateFlight(float DeltaTime);
	void SimulateRoll(float DeltaTime);
	void Touchdown(const FHitResult& Hit);
	void CheckCup();
	void AtRest();
	void WaterDrop();
	void LostBall();
	void HoledOut();
	void AdvanceHole(bool bCounted);
	void UpdateAim(float DeltaTime, APlayerController& PC);
	void UpdateHint(APlayerController& PC);
	void DrawAim() const;
	bool TraceGround(const FVector& At, float UpCm, float DownCm, FHitResult& OutHit) const;
	ELie ClassifyLie(const AActor* Actor) const;
	FVector AimDirFlat() const;
	FVector CupLocation() const;
	float DistanceToPin() const;
	bool IsPutterOnly() const;
	bool bMiniHoleFor(const FTee* Tee) const;
	FString ClubName(int32 Index) const;
	FString BuildScorecard() const;

	void PlaceBall(const FVector& At);
	void EnsureBall();
	void HideBall();

	void AddWidgets();
	void RemoveWidgets();
	void ShowHint(const FText& Text);
	void RefreshCard();

	TArray<FTee> Tees;
	TArray<FCup> Cups;
	TArray<int32> HoleOrder;
	TMap<int32, FScore> Scores;

	TWeakObjectPtr<AStaticMeshActor> Ball;

	EState State = EState::Idle;
	int32 HoleOrderIndex = INDEX_NONE;
	int32 CurrentHole = 0;
	int32 CurrentPar = 4;
	bool bMiniHole = false;
	bool bRoundStarted = false;

	FVector BallPos = FVector::ZeroVector;
	FVector BallVel = FVector::ZeroVector;
	ELie Lie = ELie::Unknown;

	FVector TeePos = FVector::ZeroVector;
	FVector PreShotPos = FVector::ZeroVector;   // lie the current shot started from (lost-ball replay)
	FVector LastDryPos = FVector::ZeroVector;   // last non-water rest (water drop)
	float KillZ = -100000.f;

	float AimYaw = 0.f;
	int32 ClubIndex = 0;
	float MeterT = 0.f;
	float LockedPower = 0.f;
	float AccT = 0.f;
	float FlightTime = 0.f;
	float ClubLift = 0.f;
	float ClubDrag = 0.1f;
	bool bLipped = false;

	float WindAngle = 0.f;
	float WindSpeed = 0.f;
	FVector WindVec = FVector::ZeroVector;

	bool bUsePressed = false;
	bool bCancelPressed = false;
	bool bCardVisible = false;
	float CardTimer = 0.f;

	TSharedPtr<SWidget> HintWidget;
	TSharedPtr<STextBlock> HintText;
	FText HintShown;
	TSharedPtr<SWidget> CardWidget;
	TSharedPtr<STextBlock> CardText;
	FString CardShown;
};
