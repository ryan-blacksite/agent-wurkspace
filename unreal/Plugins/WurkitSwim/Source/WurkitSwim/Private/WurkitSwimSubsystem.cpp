// Purpose: the code behind swimming: finds the water the city scripts tagged, puts the visitor
// into a swim when they are in it, floats, dives, carries them on currents, lifts them with waves,
// holds them on a surf wave with a board, and puts everything back when they climb out.
// Owns: the swim state of the local visitor and the surf board; it changes only the visitor's own
// movement component, and only while they are in water.
// Notes: WurkSwim is a hidden, no-collision box from the surface down to the floor, so the top of
// its bounds is the waterline. Nothing is saved: leaving the water restores the pawn.

#include "WurkitSwimSubsystem.h"

#include "CollisionQueryParams.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/Actor.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"

DEFINE_LOG_CATEGORY_STATIC(LogWurkitSwim, Log, All);

namespace
{
	const FName SwimTag(TEXT("WurkSwim"));
	const FName CurrentTag(TEXT("WurkCurrent"));
	const FName WavesTag(TEXT("WurkWaves"));
	const FName SurfTag(TEXT("WurkSurf"));
	const FName LadderTag(TEXT("WurkLadder"));

	// Re-read the level when the visitor has moved far (streaming) or after this long.
	constexpr float RescanSeconds = 60.f;
	constexpr float RescanDistance = 5000.f;

	// Floating: the waterline sits a little above the middle of the capsule.
	constexpr float FloatFraction = 0.35f;
	constexpr float MinFloatDepth = 25.f;
	constexpr float MaxFloatDepth = 80.f;
	constexpr float BuoyancyStiffness = 9.f;
	constexpr float BuoyancyDamping = 3.5f;
	constexpr float MaxVerticalSpeed = 520.f;
	constexpr float DiveAccel = 320.f;

	// Getting in and out.
	constexpr float EnterDepth = 45.f;
	constexpr float ShallowExitDepth = 95.f;
	constexpr float EdgeExitBand = 170.f;
	constexpr float EdgeExitNudge = 260.f;
	constexpr float EdgeExitLift = 380.f;
	constexpr float ExitCooldownSeconds = 0.8f;

	// Currents, waves, surf and ladders.
	constexpr float CurrentRadius = 700.f;
	constexpr float CurrentDefaultSpeed = 120.f;
	constexpr float MaxCurrentPointGap = 3000.f;
	constexpr float WaveDefaultAmplitude = 50.f;
	constexpr float WaveDefaultPeriod = 8.f;
	constexpr float WaveDefaultWavelength = 1500.f;
	constexpr float SurfCenterPull = 1.6f;
	constexpr float BoardThickness = 5.f;
	constexpr float LadderClimbSpeed = 220.f;

	bool ParseTagValue(const TArray<FName>& Tags, const TCHAR* Prefix, FString& OutValue)
	{
		const FString PrefixText(Prefix);
		for (const FName& Tag : Tags)
		{
			const FString Text = Tag.ToString();
			if (Text.StartsWith(PrefixText, ESearchCase::IgnoreCase))
			{
				OutValue = Text.RightChop(PrefixText.Len());
				return true;
			}
		}
		return false;
	}

	bool ParseIndexTag(const TArray<FName>& Tags, int32& OutIndex)
	{
		FString Value;
		if (!ParseTagValue(Tags, TEXT("i:"), Value))
		{
			return false;
		}
		OutIndex = FCString::Atoi(*Value);
		return true;
	}

	float ParseFloatTag(const TArray<FName>& Tags, const TCHAR* Prefix, float Fallback)
	{
		FString Value;
		return ParseTagValue(Tags, Prefix, Value) ? FCString::Atof(*Value) : Fallback;
	}

	FVector OutwardDirection(const FVector& At, const FBox& Box)
	{
		const float ToMinX = At.X - Box.Min.X;
		const float ToMaxX = Box.Max.X - At.X;
		const float ToMinY = At.Y - Box.Min.Y;
		const float ToMaxY = Box.Max.Y - At.Y;
		const float Nearest = FMath::Min(FMath::Min(ToMinX, ToMaxX), FMath::Min(ToMinY, ToMaxY));
		if (Nearest == ToMinX) { return FVector(-1.f, 0.f, 0.f); }
		if (Nearest == ToMaxX) { return FVector(1.f, 0.f, 0.f); }
		if (Nearest == ToMinY) { return FVector(0.f, -1.f, 0.f); }
		return FVector(0.f, 1.f, 0.f);
	}

	float DistanceToEdgeXY(const FVector& At, const FBox& Box)
	{
		const float ToMinX = At.X - Box.Min.X;
		const float ToMaxX = Box.Max.X - At.X;
		const float ToMinY = At.Y - Box.Min.Y;
		const float ToMaxY = Box.Max.Y - At.Y;
		return FMath::Max(0.f, FMath::Min(FMath::Min(ToMinX, ToMaxX), FMath::Min(ToMinY, ToMaxY)));
	}

	/** One WurkCurrent point while the chains are being built. */
	struct FCurrentPoint
	{
		FVector Location = FVector::ZeroVector;
		int32 Index = 0;
		float Speed = CurrentDefaultSpeed;
		bool bUsed = false;
	};
}

bool UWurkitSwimSubsystem::DoesSupportWorldType(const EWorldType::Type WorldType) const
{
	return WorldType == EWorldType::Game || WorldType == EWorldType::PIE;
}

TStatId UWurkitSwimSubsystem::GetStatId() const
{
	RETURN_QUICK_DECLARE_CYCLE_STAT(UWurkitSwimSubsystem, STATGROUP_Tickables);
}

void UWurkitSwimSubsystem::OnWorldBeginPlay(UWorld& InWorld)
{
	Super::OnWorldBeginPlay(InWorld);

	RefreshWorld();
	UE_LOG(LogWurkitSwim, Log, TEXT("WurkitSwim ready: %d water volumes, %d wave zones, %d current chains, %d surf waves."),
		Volumes.Num(), WaveZones.Num(), CurrentChains.Num(), SurfWaves.Num());
}

void UWurkitSwimSubsystem::Deinitialize()
{
	if (bSwimming)
	{
		if (APawn* Old = Swimmer.Get())
		{
			LeaveWater(*Old);
		}
	}

	Volumes.Reset();
	WaveZones.Reset();
	CurrentChains.Reset();
	SurfWaves.Reset();
	Ladders.Reset();
	Super::Deinitialize();
}

void UWurkitSwimSubsystem::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);

	UWorld* World = GetWorld();
	if (World == nullptr)
	{
		return;
	}

	APlayerController* PC = World->GetFirstPlayerController();
	APawn* Pawn = PC ? PC->GetPawn() : nullptr;

	// Water actors can stream in and out, so the lists are re-read after a long walk or a while.
	RescanTimer += DeltaTime;
	const bool bMovedFar = Pawn != nullptr
		&& FVector::DistSquared2D(Pawn->GetActorLocation(), LastScanAt) > FMath::Square(RescanDistance);
	if (bMovedFar || RescanTimer >= RescanSeconds)
	{
		RescanTimer = 0.f;
		if (Pawn != nullptr)
		{
			LastScanAt = Pawn->GetActorLocation();
		}
		RefreshWorld();
	}

	if (Pawn == nullptr)
	{
		if (APawn* Old = Swimmer.Get())
		{
			LeaveWater(*Old);
			Board = nullptr;
		}
		bSwimming = false;
		bSurfing = false;
		return;
	}

	UpdateSwimmer(*Pawn, *PC, DeltaTime);
}

// _______________________________________________
//                 READING THE LEVEL
// _______________________________________________
// Only reads the tags the water scripts set: nothing in the level is moved or changed.

void UWurkitSwimSubsystem::RefreshWorld()
{
	Volumes.Reset();
	WaveZones.Reset();
	CurrentChains.Reset();
	SurfWaves.Reset();
	Ladders.Reset();

	UWorld* World = GetWorld();
	if (World == nullptr)
	{
		return;
	}

	TArray<FCurrentPoint> CurrentPoints;

	for (TActorIterator<AActor> It(World); It; ++It)
	{
		AActor* Actor = *It;
		if (Actor == nullptr)
		{
			continue;
		}

		if (Actor->ActorHasTag(SwimTag))
		{
			FVector Origin, Extent;
			Actor->GetActorBounds(false, Origin, Extent);
			if (Extent.X > 1.f && Extent.Y > 1.f && Extent.Z > 1.f)
			{
				FWurkitSwimVolume Volume;
				Volume.Actor = Actor;
				Volume.Bounds = FBox(Origin - Extent, Origin + Extent);
				Volume.SurfaceZ = Volume.Bounds.Max.Z;
				Volume.FloorZ = Volume.Bounds.Min.Z;
				Volumes.Add(Volume);
			}
		}

		if (Actor->ActorHasTag(WavesTag))
		{
			FVector Origin, Extent;
			Actor->GetActorBounds(false, Origin, Extent);

			FWurkitWaveZone Zone;
			Zone.Actor = Actor;
			Zone.Area = FBox2D(
				FVector2D(Origin.X - Extent.X, Origin.Y - Extent.Y),
				FVector2D(Origin.X + Extent.X, Origin.Y + Extent.Y));

			const FVector Forward = Actor->GetActorForwardVector();
			Zone.Direction = FVector2D(Forward.X, Forward.Y).GetSafeNormal();
			if (Zone.Direction.IsNearlyZero())
			{
				Zone.Direction = FVector2D(1.f, 0.f);
			}

			Zone.Amplitude = FMath::Clamp(ParseFloatTag(Actor->Tags, TEXT("amp:"), WaveDefaultAmplitude), 0.f, 400.f);
			Zone.Period = FMath::Max(1.f, ParseFloatTag(Actor->Tags, TEXT("period:"), WaveDefaultPeriod));
			Zone.Wavelength = FMath::Max(100.f, ParseFloatTag(Actor->Tags, TEXT("wavelength:"), WaveDefaultWavelength));
			Zone.Phase = FMath::DegreesToRadians(ParseFloatTag(Actor->Tags, TEXT("phase:"), 0.f));
			WaveZones.Add(Zone);
		}

		if (Actor->ActorHasTag(SurfTag))
		{
			FVector Origin, Extent;
			Actor->GetActorBounds(false, Origin, Extent);

			FWurkitSurfWave Surf;
			Surf.Actor = Actor;
			Surf.Bounds = FBox(Origin - Extent, Origin + Extent);
			Surf.CrestZ = Surf.Bounds.Max.Z;

			const FVector Forward = Actor->GetActorForwardVector();
			Surf.RideDirection = FVector2D(Forward.X, Forward.Y).GetSafeNormal();
			if (Surf.RideDirection.IsNearlyZero())
			{
				Surf.RideDirection = FVector2D(1.f, 0.f);
			}
			Surf.Speed = ParseFloatTag(Actor->Tags, TEXT("speed:"), 350.f);
			SurfWaves.Add(Surf);
		}

		if (Actor->ActorHasTag(LadderTag))
		{
			FVector Origin, Extent;
			Actor->GetActorBounds(false, Origin, Extent);
			if (Extent.GetMax() > 1.f)
			{
				Ladders.Add(FBox(Origin - Extent, Origin + Extent));
			}
		}

		if (Actor->ActorHasTag(CurrentTag))
		{
			int32 Index = 0;
			if (ParseIndexTag(Actor->Tags, Index))
			{
				FCurrentPoint Point;
				Point.Location = Actor->GetActorLocation();
				Point.Index = Index;
				Point.Speed = ParseFloatTag(Actor->Tags, TEXT("speed:"), CurrentDefaultSpeed);
				CurrentPoints.Add(Point);
			}
		}
	}

	// Walk each river in i: order, always taking the nearest point of the next index, so two
	// rivers that both number from zero stay separate chains.
	auto NearestOfIndex = [&CurrentPoints](const FVector& From, int32 Index) -> int32
	{
		int32 Best = INDEX_NONE;
		float BestDistSq = MaxCurrentPointGap * MaxCurrentPointGap;
		for (int32 i = 0; i < CurrentPoints.Num(); ++i)
		{
			const FCurrentPoint& Point = CurrentPoints[i];
			if (Point.bUsed || Point.Index != Index)
			{
				continue;
			}
			const float DistSq = FVector::DistSquared(From, Point.Location);
			if (DistSq < BestDistSq)
			{
				BestDistSq = DistSq;
				Best = i;
			}
		}
		return Best;
	};

	auto BuildChain = [&](int32 Seed)
	{
		FWurkitCurrentChain Chain;
		CurrentPoints[Seed].bUsed = true;
		Chain.Points.Add(CurrentPoints[Seed].Location);
		Chain.Speed = CurrentPoints[Seed].Speed;

		int32 NextIndex = CurrentPoints[Seed].Index + 1;
		while (true)
		{
			const int32 Found = NearestOfIndex(Chain.Points.Last(), NextIndex);
			if (Found == INDEX_NONE)
			{
				break;
			}
			CurrentPoints[Found].bUsed = true;
			Chain.Points.Add(CurrentPoints[Found].Location);
			++NextIndex;
		}

		if (Chain.Points.Num() >= 2)
		{
			Chain.bLoop = FVector::DistSquared(Chain.Points[0], Chain.Points.Last()) <= MaxCurrentPointGap * MaxCurrentPointGap;
			CurrentChains.Add(Chain);
		}
	};

	for (int32 i = 0; i < CurrentPoints.Num(); ++i)
	{
		if (!CurrentPoints[i].bUsed && CurrentPoints[i].Index == 0)
		{
			BuildChain(i);
		}
	}
	// A chain that starts at another index (a missing i:0) is still a chain.
	for (int32 i = 0; i < CurrentPoints.Num(); ++i)
	{
		if (!CurrentPoints[i].bUsed)
		{
			BuildChain(i);
		}
	}
}

bool UWurkitSwimSubsystem::FindWaterAt(const FVector& At, float HalfHeight, float SurfaceSlack, float& OutSurfaceZ, float& OutFloorZ, FBox& OutBounds) const
{
	bool bFound = false;
	for (const FWurkitSwimVolume& Volume : Volumes)
	{
		if (At.X < Volume.Bounds.Min.X || At.X > Volume.Bounds.Max.X)
		{
			continue;
		}
		if (At.Y < Volume.Bounds.Min.Y || At.Y > Volume.Bounds.Max.Y)
		{
			continue;
		}
		// The slack lets a swimmer riding a wave crest stay in the water it came from.
		if (At.Z - HalfHeight > Volume.SurfaceZ + SurfaceSlack)
		{
			continue;
		}
		if (At.Z + HalfHeight < Volume.FloorZ)
		{
			continue;
		}

		// Stacked water (a pool above a pool): the highest surface wins.
		if (!bFound || Volume.SurfaceZ > OutSurfaceZ)
		{
			OutSurfaceZ = Volume.SurfaceZ;
			OutFloorZ = Volume.FloorZ;
			OutBounds = Volume.Bounds;
			bFound = true;
		}
	}
	return bFound;
}

float UWurkitSwimSubsystem::WaveOffsetAt(const FVector2D& XY, float Time) const
{
	float Offset = 0.f;
	for (const FWurkitWaveZone& Zone : WaveZones)
	{
		if (!Zone.Area.IsInside(XY))
		{
			continue;
		}

		const float Travel = FVector2D::DotProduct(XY, Zone.Direction);
		const float Angle = Zone.Phase + (Time / Zone.Period) * 2.f * PI - (Travel / Zone.Wavelength) * 2.f * PI;
		Offset += Zone.Amplitude * FMath::Sin(Angle);
	}
	return Offset;
}

bool UWurkitSwimSubsystem::CurrentVelocityAt(const FVector& At, FVector& OutVelocity) const
{
	const FVector2D At2D(At.X, At.Y);
	float BestDistSq = MAX_flt;
	FVector BestVelocity = FVector::ZeroVector;
	bool bFound = false;

	for (const FWurkitCurrentChain& Chain : CurrentChains)
	{
		const int32 Count = Chain.Points.Num();
		const int32 Segments = Chain.bLoop ? Count : Count - 1;
		for (int32 i = 0; i < Segments; ++i)
		{
			const FVector& A = Chain.Points[i];
			const FVector& B = Chain.Points[(i + 1) % Count];
			const FVector2D A2D(A.X, A.Y);
			const FVector2D Segment = FVector2D(B.X, B.Y) - A2D;
			const float LengthSq = Segment.SizeSquared();
			if (LengthSq < 1.f)
			{
				continue;
			}

			const float T = FMath::Clamp(FVector2D::DotProduct(At2D - A2D, Segment) / LengthSq, 0.f, 1.f);
			const float DistSq = FVector2D::DistSquared(At2D, A2D + Segment * T);
			if (DistSq < BestDistSq)
			{
				BestDistSq = DistSq;
				BestVelocity = (B - A).GetSafeNormal2D() * Chain.Speed;
				bFound = true;
			}
		}
	}

	if (bFound && BestDistSq <= CurrentRadius * CurrentRadius)
	{
		OutVelocity = BestVelocity;
		return true;
	}
	return false;
}

const FWurkitSurfWave* UWurkitSwimSubsystem::FindSurfAt(const FVector& At) const
{
	for (const FWurkitSurfWave& Surf : SurfWaves)
	{
		if (At.X < Surf.Bounds.Min.X || At.X > Surf.Bounds.Max.X)
		{
			continue;
		}
		if (At.Y < Surf.Bounds.Min.Y || At.Y > Surf.Bounds.Max.Y)
		{
			continue;
		}
		if (FMath::Abs(At.Z - Surf.CrestZ) > 500.f)
		{
			continue;
		}
		return &Surf;
	}
	return nullptr;
}

bool UWurkitSwimSubsystem::IsNearLadder(const FVector& At) const
{
	for (const FBox& Ladder : Ladders)
	{
		if (Ladder.ExpandBy(60.f).IsInside(At))
		{
			return true;
		}
	}
	return false;
}

bool UWurkitSwimSubsystem::HasGroundBeyond(const FVector& At, const FBox& Water, float SurfaceZ, const AActor* Ignore) const
{
	UWorld* World = GetWorld();
	if (World == nullptr)
	{
		return false;
	}

	const FVector Out = OutwardDirection(At, Water);
	const FVector Start(At.X + Out.X * 120.f, At.Y + Out.Y * 120.f, SurfaceZ + 40.f);
	const FVector End = Start - FVector(0.f, 0.f, 200.f);

	FCollisionQueryParams Params(SCENE_QUERY_STAT(WurkitSwimExit), false, Ignore);
	FHitResult Hit;
	if (World->LineTraceSingleByChannel(Hit, Start, End, ECC_Visibility, Params) && Hit.bBlockingHit)
	{
		return Hit.ImpactNormal.Z > 0.7f;
	}
	return false;
}

// _______________________________________________
//                 SWIMMING
// _______________________________________________

void UWurkitSwimSubsystem::UpdateSwimmer(APawn& Pawn, APlayerController& PC, float DeltaTime)
{
	const FVector PawnAt = Pawn.GetActorLocation();

	float Radius = 0.f, HalfHeight = 0.f;
	Pawn.GetSimpleCollisionCylinder(Radius, HalfHeight);
	if (HalfHeight <= 1.f)
	{
		HalfHeight = 88.f;
	}

	// A new pawn (a possession) starts clean: put the old one back first.
	if (bSwimming && Swimmer.IsValid() && Swimmer.Get() != &Pawn)
	{
		LeaveWater(*Swimmer.Get());
		Board = nullptr;
	}

	// A pawn carried by another system (a ride, a ship) is not ours while it is attached.
	if (Pawn.GetAttachParentActor() != nullptr)
	{
		return;
	}

	UCharacterMovementComponent* Move = Cast<UCharacterMovementComponent>(Pawn.GetMovementComponent());
	const float Now = GetWorld() ? GetWorld()->GetTimeSeconds() : 0.f;
	ExitCooldown = FMath::Max(0.f, ExitCooldown - DeltaTime);

	FBox Water;
	float BaseSurface = 0.f, Floor = 0.f;
	const float SurfaceSlack = bSwimming ? 450.f : 10.f;
	const bool bInWater = FindWaterAt(PawnAt, HalfHeight, SurfaceSlack, BaseSurface, Floor, Water);
	const float Wave = bInWater ? WaveOffsetAt(FVector2D(PawnAt.X, PawnAt.Y), Now) : 0.f;
	const float Surface = bInWater ? FMath::Max(BaseSurface + Wave, Floor + 10.f) : 0.f;
	if (bInWater)
	{
		SurfaceZ = Surface;
	}

	const float FeetZ = PawnAt.Z - HalfHeight;
	const bool bGrounded = Move != nullptr && Move->IsMovingOnGround();

	if (bInWater && !bSwimming && ExitCooldown <= 0.f)
	{
		// Wading in the shallows stays walking; deep water starts the swim.
		const float DepthAtFeet = Surface - FeetZ;
		const bool bWading = bGrounded && DepthAtFeet < ShallowExitDepth;
		if (DepthAtFeet > EnterDepth && !bWading)
		{
			EnterWater(Pawn);
		}
	}

	if (!bSwimming)
	{
		bSurfing = false;
		return;
	}

	if (!bInWater)
	{
		LeaveWater(Pawn);
		return;
	}

	const FWurkitSurfWave* Surf = FindSurfAt(PawnAt);
	bSurfing = Surf != nullptr;

	const FRotator View = PC.GetControlRotation();
	const bool bJump = PC.WasInputKeyJustPressed(EKeys::SpaceBar);
	const bool bDive = PC.IsInputKeyDown(EKeys::LeftControl) || View.Pitch < -30.f;
	const bool bRise = PC.IsInputKeyDown(EKeys::SpaceBar) || View.Pitch > 30.f;
	const bool bLadder = IsNearLadder(PawnAt);
	const bool bNearSurface = (Surface - PawnAt.Z) < HalfHeight * 0.8f;
	const bool bAtEdge = DistanceToEdgeXY(PawnAt, Water) < EdgeExitBand;

	// Steps and beach edges: the water is shallow enough to stand in.
	if ((BaseSurface - Floor) < ShallowExitDepth && bNearSurface)
	{
		LeaveWater(Pawn);
		ExitCooldown = ExitCooldownSeconds;
		return;
	}

	// Climbing out: jump at the edge, or walk up the steps just past it, or a ladder.
	const bool bGroundBeyond = bAtEdge && bNearSurface && HasGroundBeyond(PawnAt, Water, Surface, &Pawn);
	if ((bAtEdge && bNearSurface && (bJump || bGroundBeyond)) || (bLadder && bJump))
	{
		LeaveWater(Pawn);
		if (Move != nullptr)
		{
			Move->Velocity += FVector(0.f, 0.f, EdgeExitLift);
			if (bAtEdge)
			{
				Move->Velocity += OutwardDirection(PawnAt, Water) * EdgeExitNudge;
			}
		}
		ExitCooldown = ExitCooldownSeconds;
		return;
	}

	if (Move != nullptr)
	{
		if (Surf != nullptr)
		{
			UpdateSurf(Pawn, *Move, *Surf, Now, DeltaTime);
		}
		else
		{
			// Float at the waterline, dive under it, or swim up.
			const float FloatDepth = FMath::Clamp(HalfHeight * FloatFraction, MinFloatDepth, MaxFloatDepth);
			const float TargetZ = Surface - FloatDepth;
			if (bDive && !bRise)
			{
				Move->Velocity.Z = FMath::Clamp(Move->Velocity.Z - DiveAccel * DeltaTime, -MaxVerticalSpeed, MaxVerticalSpeed);
			}
			else if (bRise && !bDive)
			{
				Move->Velocity.Z = FMath::Clamp(Move->Velocity.Z + DiveAccel * DeltaTime, -MaxVerticalSpeed, MaxVerticalSpeed);
			}
			else
			{
				const float Error = TargetZ - PawnAt.Z;
				const float Accel = Error * BuoyancyStiffness - Move->Velocity.Z * BuoyancyDamping;
				Move->Velocity.Z = FMath::Clamp(Move->Velocity.Z + Accel * DeltaTime, -MaxVerticalSpeed, MaxVerticalSpeed);
			}
		}

		// A ladder wins over floating while the visitor climbs it.
		if (bLadder)
		{
			if (PC.IsInputKeyDown(EKeys::W) || PC.IsInputKeyDown(EKeys::SpaceBar))
			{
				Move->Velocity.Z = FMath::Max(Move->Velocity.Z, LadderClimbSpeed);
			}
			if (FeetZ > Surface + 10.f)
			{
				LeaveWater(Pawn);
				ExitCooldown = ExitCooldownSeconds;
				return;
			}
		}

		// The current carries the swimmer along the river.
		FVector Current;
		if (CurrentVelocityAt(PawnAt, Current))
		{
			const FVector Flat(Move->Velocity.X, Move->Velocity.Y, 0.f);
			const FVector Push = (FVector(Current.X, Current.Y, 0.f) - Flat) * FMath::Clamp(DeltaTime * 2.f, 0.f, 1.f);
			Move->Velocity.X += Push.X;
			Move->Velocity.Y += Push.Y;
		}
	}
	else
	{
		// A pawn without character movement still floats and drifts.
		const float FloatDepth = FMath::Clamp(HalfHeight * FloatFraction, MinFloatDepth, MaxFloatDepth);
		const float TargetZ = Surf != nullptr ? (Surf->CrestZ + HalfHeight - BoardThickness) : (Surface - FloatDepth);
		FVector Next = PawnAt;
		Next.Z = FMath::FInterpTo(PawnAt.Z, TargetZ, DeltaTime, 3.f);

		FVector Current;
		if (CurrentVelocityAt(PawnAt, Current))
		{
			Next += Current * DeltaTime;
		}
		Pawn.SetActorLocation(Next, true);
	}

	const FRotator Sway(
		bSurfing ? FMath::Sin(Now * 2.3f) * 5.f : 0.f,
		0.f,
		bSurfing ? FMath::Sin(Now * 1.7f) * 8.f : 0.f);
	ShowBoard(Pawn, bSurfing, Sway);
}

void UWurkitSwimSubsystem::UpdateSurf(APawn& Pawn, UCharacterMovementComponent& Move, const FWurkitSurfWave& Surf, float Now, float DeltaTime)
{
	float Radius = 0.f, HalfHeight = 0.f;
	Pawn.GetSimpleCollisionCylinder(Radius, HalfHeight);
	const FVector At = Pawn.GetActorLocation();

	// Stand on the board at the crest, with a little bob so the wave feels alive.
	const float TargetZ = Surf.CrestZ + HalfHeight - BoardThickness + FMath::Sin(Now * 2.2f) * 6.f;
	Move.Velocity.Z = FMath::Clamp((TargetZ - At.Z) * 6.f, -MaxVerticalSpeed, MaxVerticalSpeed);

	// The wave holds the rider on its crest.
	const FVector Center(
		(Surf.Bounds.Min.X + Surf.Bounds.Max.X) * 0.5f,
		(Surf.Bounds.Min.Y + Surf.Bounds.Max.Y) * 0.5f,
		Surf.CrestZ);
	Move.Velocity.X += (Center.X - At.X) * SurfCenterPull * DeltaTime;
	Move.Velocity.Y += (Center.Y - At.Y) * SurfCenterPull * DeltaTime;

	// Lean with the flow so the ride reads as moving water under the board.
	Move.Velocity.X += Surf.RideDirection.X * Surf.Speed * 0.15f * DeltaTime;
	Move.Velocity.Y += Surf.RideDirection.Y * Surf.Speed * 0.15f * DeltaTime;
}

// _______________________________________________
//                 GETTING IN AND OUT
// _______________________________________________

void UWurkitSwimSubsystem::EnterWater(APawn& Pawn)
{
	bSwimming = true;
	Swimmer = &Pawn;

	UCharacterMovementComponent* Move = Cast<UCharacterMovementComponent>(Pawn.GetMovementComponent());
	if (Move == nullptr)
	{
		return;
	}

	SavedMovementMode = static_cast<uint8>(Move->IsMovingOnGround() ? MOVE_Walking : MOVE_Falling);
	SavedGravityScale = Move->GravityScale;
	SavedMaxSwimSpeed = Move->MaxSwimSpeed;

	// No gravity in the water: the swim logic above sets the vertical speed instead.
	Move->GravityScale = 0.f;
	Move->MaxSwimSpeed = FMath::Max(Move->MaxSwimSpeed, 450.f);
	Move->SetMovementMode(MOVE_Swimming);
}

void UWurkitSwimSubsystem::LeaveWater(APawn& Pawn)
{
	ShowBoard(Pawn, false, FRotator::ZeroRotator);
	bSwimming = false;
	bSurfing = false;
	Swimmer.Reset();

	UCharacterMovementComponent* Move = Cast<UCharacterMovementComponent>(Pawn.GetMovementComponent());
	if (Move == nullptr)
	{
		return;
	}

	Move->GravityScale = SavedGravityScale;
	Move->MaxSwimSpeed = SavedMaxSwimSpeed;

	EMovementMode Restore = static_cast<EMovementMode>(SavedMovementMode);
	if (Restore == MOVE_None)
	{
		Restore = MOVE_Falling;
	}
	Move->SetMovementMode(Restore);
}

// _______________________________________________
//                 THE SURF BOARD
// _______________________________________________

void UWurkitSwimSubsystem::ShowBoard(APawn& Pawn, bool bShow, const FRotator& Sway)
{
	UStaticMeshComponent* Comp = Board;
	if (!bShow && Comp == nullptr)
	{
		return;
	}

	if (Comp == nullptr)
	{
		UStaticMesh* Mesh = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"));
		if (Mesh == nullptr || Pawn.GetRootComponent() == nullptr)
		{
			return;
		}

		Comp = NewObject<UStaticMeshComponent>(&Pawn);
		Comp->SetStaticMesh(Mesh);
		Comp->SetMobility(EComponentMobility::Movable);
		Comp->SetupAttachment(Pawn.GetRootComponent());
		Comp->RegisterComponent();
		Pawn.AddInstanceComponent(Comp);
		Comp->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Comp->SetCastShadow(false);
		Board = Comp;
	}

	float Radius = 0.f, HalfHeight = 0.f;
	Pawn.GetSimpleCollisionCylinder(Radius, HalfHeight);
	if (HalfHeight <= 1.f)
	{
		HalfHeight = 88.f;
	}

	Comp->SetRelativeScale3D(FVector(1.5f, 0.45f, 0.05f));
	Comp->SetRelativeLocation(FVector(15.f, 0.f, -HalfHeight + BoardThickness));
	Comp->SetRelativeRotation(Sway);
	Comp->SetVisibility(bShow, true);
	Comp->SetHiddenInGame(!bShow);
}
