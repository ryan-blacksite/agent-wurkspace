#include "WurkitGolfSubsystem.h"

#include "Components/StaticMeshComponent.h"
#include "DrawDebugHelpers.h"
#include "Engine/GameViewportClient.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/Text/STextBlock.h"

DEFINE_LOG_CATEGORY_STATIC(LogWurkitGolf, Log, All);

namespace WurkitGolf
{
	static const FName TeeTag(TEXT("WurkGolfTee"));
	static const FName CupTag(TEXT("WurkGolfCup"));
	static const FName FairwayTag(TEXT("WurkFairway"));
	static const FName RoughTag(TEXT("WurkRough"));
	static const FName SandTag(TEXT("WurkSand"));
	static const FName GreenTag(TEXT("WurkGreen"));
	static const FName WaterTag(TEXT("WurkWater"));
	static const FName MiniTag(TEXT("mini"));

	static const TCHAR* BallMeshPath = TEXT("/Engine/BasicShapes/Sphere.Sphere");

	constexpr float Gravity = 980.f;          // cm/s^2
	constexpr float BallRadius = 2.2f;        // a real ball is 4.27 cm across
	constexpr float BallScale = 0.044f;       // engine sphere is 100 cm across at scale 1
	constexpr float TeeStartRadius = 500.f;   // how close to stand to a tee to start its hole
	constexpr float CupRadius = 7.f;          // capture radius around the cup centre
	constexpr float CupSlowRadius = 16.f;     // fast balls rattle the rim inside this
	constexpr float CupMaxSpeed = 520.f;      // horizontal cm/s that still drops
	constexpr float StopSpeed = 10.f;         // below this the ball is at rest
	constexpr float MaxFlightTime = 14.f;
	constexpr float MiniHoleMaxCm = 4000.f;   // tee-to-cup under 40 m plays with the putter
	constexpr float MeterRate = 1.5f;         // power bar sweeps per second
	constexpr float AimKeyRate = 1.0f;        // radians per second on A/D
	constexpr float MouseAimRate = 0.0018f;   // radians per mouse pixel
	constexpr float WindPush = 0.25f;         // how much of the wind gets into the ball
	constexpr float SlopeGain = 0.5f;         // downhill pull while rolling

	struct FClub
	{
		const TCHAR* Name;
		float CarryCm;     // full-power carry in cm
		float LoftDeg;
		float LiftAccel;   // backspin lift, cm/s^2 at full speed
		float DragK;
		float SliceDeg;    // lateral error per unit of missed accuracy
		float SpinGrip;    // 0-1: how much backspin kills the first bounce
	};

	static const FClub Clubs[] = {
		{ TEXT("Driver"),         23000.f, 12.f, 260.f, 0.10f, 9.f, 0.10f },
		{ TEXT("3 Wood"),         20500.f, 15.f, 240.f, 0.10f, 8.f, 0.15f },
		{ TEXT("5 Iron"),         17500.f, 21.f, 220.f, 0.09f, 6.f, 0.25f },
		{ TEXT("7 Iron"),         15000.f, 26.f, 200.f, 0.09f, 5.f, 0.35f },
		{ TEXT("9 Iron"),         12500.f, 34.f, 180.f, 0.08f, 4.f, 0.50f },
		{ TEXT("Pitching Wedge"),  9500.f, 46.f, 160.f, 0.07f, 3.f, 0.65f },
		{ TEXT("Sand Wedge"),      7000.f, 56.f, 140.f, 0.07f, 3.f, 0.75f },
		{ TEXT("Putter"),              0.f,  2.5f,  0.f, 0.02f, 1.f, 0.00f },
	};
	static constexpr int32 NumClubs = UE_ARRAY_COUNT(Clubs);
	static constexpr int32 PutterIndex = NumClubs - 1;

	static bool TagValue(const AActor* Actor, const FString& Prefix, FString& Out)
	{
		if (Actor == nullptr)
		{
			return false;
		}
		for (const FName& Tag : Actor->Tags)
		{
			const FString S = Tag.ToString();
			if (S.StartsWith(Prefix))
			{
				Out = S.Mid(Prefix.Len());
				return true;
			}
		}
		return false;
	}

	static int32 TagInt(const AActor* Actor, const TCHAR* Prefix, int32 DefaultValue)
	{
		FString Raw;
		if (TagValue(Actor, FString(Prefix), Raw))
		{
			return FCString::Atoi(*Raw);
		}
		return DefaultValue;
	}
}

using namespace WurkitGolf;

UWurkitGolfSubsystem::FGround UWurkitGolfSubsystem::GroundFor(ELie Lie)
{
	switch (Lie)
	{
	case ELie::Green:   return FGround{ 0.35f, 0.82f, 0.50f };
	case ELie::Sand:    return FGround{ 0.12f, 0.25f, 7.00f };
	case ELie::Rough:   return FGround{ 0.25f, 0.45f, 3.40f };
	case ELie::Water:   return FGround{ 0.00f, 0.00f, 99.f };
	case ELie::Fairway:
	default:            return FGround{ 0.42f, 0.78f, 1.50f };
	}
}

bool UWurkitGolfSubsystem::DoesSupportWorldType(const EWorldType::Type WorldType) const
{
	return WorldType == EWorldType::Game || WorldType == EWorldType::PIE;
}

TStatId UWurkitGolfSubsystem::GetStatId() const
{
	RETURN_QUICK_DECLARE_CYCLE_STAT(UWurkitGolfSubsystem, STATGROUP_Tickables);
}

void UWurkitGolfSubsystem::OnWorldBeginPlay(UWorld& InWorld)
{
	Super::OnWorldBeginPlay(InWorld);
	FindCourse(InWorld);
	EnsureBall();
	AddWidgets();
	UE_LOG(LogWurkitGolf, Log, TEXT("WurkitGolf ready: %d holes."), HoleOrder.Num());
}

void UWurkitGolfSubsystem::Deinitialize()
{
	RemoveWidgets();
	if (AStaticMeshActor* BallActor = Ball.Get())
	{
		BallActor->Destroy();
	}
	Ball.Reset();
	Tees.Reset();
	Cups.Reset();
	HoleOrder.Reset();
	Scores.Reset();
	Super::Deinitialize();
}

void UWurkitGolfSubsystem::EnsureBall()
{
	UWorld* World = GetWorld();
	if (World == nullptr || Ball.IsValid())
	{
		return;
	}
	AStaticMeshActor* BallActor = World->SpawnActor<AStaticMeshActor>(
		AStaticMeshActor::StaticClass(), FTransform::Identity);
	if (BallActor == nullptr)
	{
		return;
	}
	if (UStaticMesh* Mesh = LoadObject<UStaticMesh>(nullptr, BallMeshPath))
	{
		BallActor->GetStaticMeshComponent()->SetStaticMesh(Mesh);
	}
	BallActor->GetStaticMeshComponent()->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	BallActor->GetStaticMeshComponent()->SetMobility(EComponentMobility::Movable);
	BallActor->GetStaticMeshComponent()->SetCastShadow(false);
	BallActor->SetActorScale3D(FVector(BallScale));
	BallActor->SetActorEnableCollision(false);
	BallActor->SetActorHiddenInGame(true);
	Ball = BallActor;
}

void UWurkitGolfSubsystem::PlaceBall(const FVector& At)
{
	BallPos = At;
	BallVel = FVector::ZeroVector;
	if (AStaticMeshActor* BallActor = Ball.Get())
	{
		BallActor->SetActorLocation(At);
		BallActor->SetActorHiddenInGame(false);
	}
}

void UWurkitGolfSubsystem::HideBall()
{
	BallVel = FVector::ZeroVector;
	if (AStaticMeshActor* BallActor = Ball.Get())
	{
		BallActor->SetActorHiddenInGame(true);
	}
}

void UWurkitGolfSubsystem::FindCourse(UWorld& World)
{
	Tees.Reset();
	Cups.Reset();
	HoleOrder.Reset();
	Scores.Reset();
	State = EState::Idle;
	HoleOrderIndex = 0;
	CurrentHole = 0;
	bRoundStarted = false;
	HideBall();

	for (TActorIterator<AActor> It(&World); It; ++It)
	{
		AActor* Actor = *It;
		if (Actor == nullptr || Actor == Ball.Get())
		{
			continue;
		}
		if (Actor->ActorHasTag(TeeTag))
		{
			FTee Tee;
			Tee.Actor = Actor;
			Tee.Hole = TagInt(Actor, TEXT("hole:"), 0);
			Tee.Par = FMath::Max(2, TagInt(Actor, TEXT("par:"), 4));
			Tee.bMini = Actor->ActorHasTag(MiniTag);
			if (Tee.Hole > 0)
			{
				Tees.Add(Tee);
			}
		}
		else if (Actor->ActorHasTag(CupTag))
		{
			FCup Cup;
			Cup.Actor = Actor;
			Cup.Hole = TagInt(Actor, TEXT("hole:"), 0);
			if (Cup.Hole > 0)
			{
				Cups.Add(Cup);
			}
		}
	}

	Tees.Sort([](const FTee& A, const FTee& B) { return A.Hole < B.Hole; });

	for (const FTee& Tee : Tees)
	{
		const FCup* Cup = FindCup(Tee.Hole);
		if (Cup == nullptr || !Cup->Actor.IsValid() || !Tee.Actor.IsValid())
		{
			UE_LOG(LogWurkitGolf, Warning, TEXT("Hole %d has a tee but no cup, skipping it."), Tee.Hole);
			continue;
		}
		HoleOrder.Add(Tee.Hole);
		FScore Score;
		Score.Par = Tee.Par;
		Scores.Add(Tee.Hole, Score);
	}

	if (HoleOrder.Num() == 0 && Tees.Num() > 0)
	{
		UE_LOG(LogWurkitGolf, Warning, TEXT("Found %d tees but no matching cups."), Tees.Num());
	}
}

const UWurkitGolfSubsystem::FTee* UWurkitGolfSubsystem::FindTee(int32 Hole) const
{
	for (const FTee& Tee : Tees)
	{
		if (Tee.Hole == Hole)
		{
			return &Tee;
		}
	}
	return nullptr;
}

const UWurkitGolfSubsystem::FCup* UWurkitGolfSubsystem::FindCup(int32 Hole) const
{
	for (const FCup& Cup : Cups)
	{
		if (Cup.Hole == Hole)
		{
			return &Cup;
		}
	}
	return nullptr;
}

// ---------------------------------------------------------------- state machine

void UWurkitGolfSubsystem::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);

	UWorld* World = GetWorld();
	APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
	APawn* Pawn = PC ? PC->GetPawn() : nullptr;
	if (PC == nullptr || Pawn == nullptr)
	{
		return;
	}

	if (PC->WasInputKeyJustPressed(EKeys::E))
	{
		bUsePressed = true;
	}
	if (PC->WasInputKeyJustPressed(EKeys::X))
	{
		bCancelPressed = true;
	}
	if (PC->WasInputKeyJustPressed(EKeys::C))
	{
		ToggleScorecard();
	}
	if (PC->WasInputKeyJustPressed(EKeys::N))
	{
		SkipHole();
	}
	static const FKey ClubKeys[NumClubs] = {
		EKeys::One, EKeys::Two, EKeys::Three, EKeys::Four,
		EKeys::Five, EKeys::Six, EKeys::Seven, EKeys::Eight
	};
	for (int32 Key = 0; Key < NumClubs; ++Key)
	{
		if (PC->WasInputKeyJustPressed(ClubKeys[Key]))
		{
			SelectClub(Key);
		}
	}

	if (CardTimer > 0.f)
	{
		CardTimer -= DeltaTime;
		if (CardTimer <= 0.f && State != EState::RoundDone)
		{
			bCardVisible = false;
		}
	}

	if (bUsePressed && State == EState::Idle)
	{
		TryStartHole(*Pawn);
	}
	else if (bUsePressed && State == EState::Holed)
	{
		AdvanceHole(true);
	}

	switch (State)
	{
	case EState::Aiming:
	case EState::MeterPower:
	case EState::MeterAim:
		UpdateAim(DeltaTime, *PC);
		break;
	case EState::Flight:
		SimulateFlight(DeltaTime);
		break;
	case EState::Roll:
		SimulateRoll(DeltaTime);
		break;
	default:
		break;
	}

	if (State == EState::Aiming || State == EState::MeterPower || State == EState::MeterAim)
	{
		DrawAim();
	}

	UpdateHint(*PC);

	bUsePressed = false;
	bCancelPressed = false;
}

FVector UWurkitGolfSubsystem::CupLocation() const
{
	const FCup* Cup = FindCup(CurrentHole);
	const AActor* Actor = Cup ? Cup->Actor.Get() : nullptr;
	return Actor ? Actor->GetActorLocation() : BallPos;
}

float UWurkitGolfSubsystem::DistanceToPin() const
{
	return FVector::DistXY(BallPos, CupLocation());
}

FVector UWurkitGolfSubsystem::AimDirFlat() const
{
	return FVector(FMath::Cos(AimYaw), FMath::Sin(AimYaw), 0.f);
}

bool UWurkitGolfSubsystem::IsPutterOnly() const
{
	return bMiniHole || Lie == ELie::Green;
}

void UWurkitGolfSubsystem::UpdateAim(float DeltaTime, APlayerController& PC)
{
	float MouseX = 0.f, MouseY = 0.f;
	PC.GetInputMouseDelta(MouseX, MouseY);
	if (!FMath::IsNearlyZero(MouseX))
	{
		AimYaw += MouseX * MouseAimRate;
	}
	if (PC.IsInputKeyDown(EKeys::A) || PC.IsInputKeyDown(EKeys::Left))
	{
		AimYaw -= AimKeyRate * DeltaTime;
	}
	if (PC.IsInputKeyDown(EKeys::D) || PC.IsInputKeyDown(EKeys::Right))
	{
		AimYaw += AimKeyRate * DeltaTime;
	}

	if (bCancelPressed && (State == EState::MeterPower || State == EState::MeterAim))
	{
		State = EState::Aiming;
		return;
	}

	if (State == EState::MeterPower)
	{
		MeterT += DeltaTime * MeterRate;
		if (bUsePressed)
		{
			const float Phase = FMath::Fmod(MeterT, 2.f);
			LockedPower = Phase < 1.f ? Phase : 2.f - Phase;
			AccT = 0.f;
			State = EState::MeterAim;
		}
		return;
	}

	if (State == EState::MeterAim)
	{
		AccT += DeltaTime;
		if (bUsePressed)
		{
			Strike();
		}
		return;
	}

	// Aiming.
	if (bUsePressed)
	{
		MeterT = 0.f;
		State = EState::MeterPower;
	}
}

void UWurkitGolfSubsystem::StartHole(const FTee& Tee)
{
	AActor* TeeActor = Tee.Actor.Get();
	if (TeeActor == nullptr)
	{
		return;
	}
	CurrentHole = Tee.Hole;
	CurrentPar = Tee.Par;
	bMiniHole = Tee.bMini;
	TeePos = TeeActor->GetActorLocation();

	const FCup* Cup = FindCup(CurrentHole);
	FVector CupAt = Cup && Cup->Actor.IsValid() ? Cup->Actor->GetActorLocation() : TeePos;
	if (!bMiniHole && FVector::DistXY(TeePos, CupAt) < MiniHoleMaxCm)
	{
		bMiniHole = true; // short course: the mini golf courses play with the putter
	}

	// Wind is fixed per hole so every visitor plays the same conditions.
	const float Seed = static_cast<float>(CurrentHole * 37 + 11);
	WindAngle = FMath::DegreesToRadians(FMath::Fmod(Seed * 91.7f, 360.f));
	WindSpeed = 90.f + 55.f * FMath::Fmod(Seed * 53.3f, 5.f);
	WindVec = FVector(FMath::Cos(WindAngle), FMath::Sin(WindAngle), 0.f) * WindSpeed;

	KillZ = FMath::Min(TeePos.Z, CupAt.Z) - 1500.f;

	FHitResult Hit;
	FVector BallAt = TeePos + FVector(0.f, 0.f, 20.f);
	if (TraceGround(TeePos, 100.f, 500.f, Hit))
	{
		BallAt = Hit.Location + FVector(0.f, 0.f, BallRadius + 1.f);
		Lie = ClassifyLie(Hit.GetActor());
		if (Lie == ELie::Water || Lie == ELie::Unknown)
		{
			Lie = ELie::Fairway;
		}
	}
	else
	{
		Lie = ELie::Fairway;
	}
	PlaceBall(BallAt);
	PreShotPos = BallAt;
	LastDryPos = BallAt;

	const FVector ToCup = CupAt - TeePos;
	AimYaw = FMath::Atan2(ToCup.Y, ToCup.X);
	ClubIndex = bMiniHole ? PutterIndex : 0;
	MeterT = 0.f;
	AccT = 0.f;
	bLipped = false;
	bRoundStarted = true;
	State = EState::Aiming;

	if (FScore* Score = Scores.Find(CurrentHole))
	{
		Score->Par = CurrentPar;
		Score->Strokes = 0;
		Score->bHoled = false;
		Score->bPlayed = false;
	}
	RefreshCard();
}

void UWurkitGolfSubsystem::Strike()
{
	const bool bPutter = IsPutterOnly() || ClubIndex == PutterIndex;
	if (IsPutterOnly())
	{
		ClubIndex = PutterIndex;
	}
	const FClub& Club = Clubs[ClubIndex];
	const float Needle = FMath::Sin(AccT * 7.f);

	PreShotPos = BallPos;
	LastDryPos = BallPos;

	if (bPutter)
	{
		const float Speed = 150.f + 1350.f * LockedPower;
		FVector Flat = AimDirFlat().RotateAngleAxis(Needle * Club.SliceDeg, FVector::UpVector);
		const float Loft = FMath::DegreesToRadians(Club.LoftDeg);
		BallVel = (Flat * FMath::Cos(Loft) + FVector::UpVector * FMath::Sin(Loft)) * Speed;
		ClubLift = 0.f;
		ClubDrag = Club.DragK;
	}
	else
	{
		const float Loft = FMath::DegreesToRadians(Club.LoftDeg);
		const float Full = FMath::Sqrt(Club.CarryCm * Gravity / FMath::Max(0.2f, FMath::Sin(2.f * Loft)));
		float Speed = Full * (0.3f + 0.7f * LockedPower) * 1.18f;
		Speed *= 1.f - 0.12f * FMath::Abs(Needle);
		FVector Flat = AimDirFlat().RotateAngleAxis(Needle * Club.SliceDeg, FVector::UpVector);
		BallVel = (Flat * FMath::Cos(Loft) + FVector::UpVector * FMath::Sin(Loft)) * Speed;
		ClubLift = Club.LiftAccel;
		ClubDrag = Club.DragK;
	}

	if (FScore* Score = Scores.Find(CurrentHole))
	{
		Score->Strokes += 1;
		Score->bPlayed = true;
	}
	FlightTime = 0.f;
	bLipped = false;
	State = EState::Flight;
	RefreshCard();
}

// ---------------------------------------------------------------- ball physics

bool UWurkitGolfSubsystem::TraceGround(const FVector& At, float UpCm, float DownCm, FHitResult& OutHit) const
{
	UWorld* World = GetWorld();
	if (World == nullptr)
	{
		return false;
	}
	const FVector Start = At + FVector(0.f, 0.f, UpCm);
	const FVector End = At - FVector(0.f, 0.f, DownCm);
	FCollisionQueryParams Params(TEXT("WurkitGolfGround"), true);
	return World->LineTraceSingleByChannel(OutHit, Start, End, ECC_WorldStatic, Params);
}

UWurkitGolfSubsystem::ELie UWurkitGolfSubsystem::ClassifyLie(const AActor* Actor) const
{
	if (Actor == nullptr)
	{
		return ELie::Unknown;
	}
	if (Actor->ActorHasTag(GreenTag))
	{
		return ELie::Green;
	}
	if (Actor->ActorHasTag(SandTag))
	{
		return ELie::Sand;
	}
	if (Actor->ActorHasTag(WaterTag))
	{
		return ELie::Water;
	}
	if (Actor->ActorHasTag(FairwayTag) || Actor->ActorHasTag(TeeTag))
	{
		return ELie::Fairway;
	}
	if (Actor->ActorHasTag(RoughTag))
	{
		return ELie::Rough;
	}
	return ELie::Unknown;
}

void UWurkitGolfSubsystem::CheckCup()
{
	const FVector CupAt = CupLocation();
	const float Dist = FVector::DistXY(BallPos, CupAt);
	if (Dist > CupSlowRadius)
	{
		bLipped = false;
		return;
	}
	const float FlatSpeed = FVector(BallVel.X, BallVel.Y, 0.f).Size();
	if (Dist <= CupRadius && FlatSpeed <= CupMaxSpeed)
	{
		HoledOut();
		return;
	}
	if (Dist < CupSlowRadius && FlatSpeed > CupMaxSpeed && !bLipped)
	{
		// Too hot: rattle the rim, lose pace, stay out.
		bLipped = true;
		FVector Outward = BallPos - CupAt;
		Outward.Z = 0.f;
		Outward.Normalize();
		BallVel *= 0.55f;
		BallVel += Outward * FlatSpeed * 0.15f;
	}
}

void UWurkitGolfSubsystem::SimulateFlight(float DeltaTime)
{
	int32 Steps = FMath::Max(1, FMath::CeilToInt(DeltaTime / 0.008f));
	const float H = DeltaTime / static_cast<float>(Steps);
	for (int32 Step = 0; Step < Steps; ++Step)
	{
		FVector V = BallVel;
		const float Speed = V.Size();
		V.Z -= Gravity * H;
		const float Lift = ClubLift * FMath::Clamp(Speed / 3000.f, 0.f, 1.f);
		V.Z += Lift * H;
		V -= V * (ClubDrag * H);
		V += WindVec * (WindPush * H);
		BallVel = V;
		BallPos += V * H;
		FlightTime += H;

		if (FlightTime > MaxFlightTime || BallPos.Z < KillZ)
		{
			LostBall();
			return;
		}

		const FVector CupAt = CupLocation();
		if (FVector::DistXY(BallPos, CupAt) < CupSlowRadius + 4.f
			&& FMath::Abs(BallPos.Z - CupAt.Z) < 120.f)
		{
			CheckCup();
			if (State != EState::Flight)
			{
				return;
			}
		}

		FHitResult Hit;
		if (TraceGround(BallPos, 40.f, 120.f, Hit)
			&& BallPos.Z <= Hit.Location.Z + BallRadius)
		{
			Touchdown(Hit);
			return;
		}
	}
	if (AStaticMeshActor* BallActor = Ball.Get())
	{
		BallActor->SetActorLocation(BallPos);
	}
}

void UWurkitGolfSubsystem::Touchdown(const FHitResult& Hit)
{
	const ELie Ground = ClassifyLie(Hit.GetActor());
	if (Ground == ELie::Water)
	{
		WaterDrop();
		return;
	}
	Lie = Ground == ELie::Unknown ? ELie::Rough : Ground;
	const FGround G = GroundFor(Lie);

	const FVector N = Hit.Normal.GetSafeNormal();
	const float IntoGround = FVector::DotProduct(BallVel, N);
	FVector Vn = N * IntoGround;
	FVector Vt = BallVel - Vn;

	// Backspin bites: the first bounce keeps less run with a spinny club.
	const float Grip = (FlightTime < 0.25f) ? 0.f : Clubs[ClubIndex].SpinGrip;
	Vt *= G.TangentKeep * (1.f - 0.5f * Grip);

	if (-IntoGround < 70.f)
	{
		BallVel = Vt;
		BallVel.Z = 0.f;
		BallPos = Hit.Location + FVector(0.f, 0.f, BallRadius + 1.f);
		State = EState::Roll;
		if (Vt.Size() < StopSpeed)
		{
			AtRest();
		}
	}
	else
	{
		BallVel = Vt + (-Vn) * G.Restitution;
		BallPos = Hit.Location + N * (BallRadius + 1.f);
	}
	if (AStaticMeshActor* BallActor = Ball.Get())
	{
		BallActor->SetActorLocation(BallPos);
	}
}

void UWurkitGolfSubsystem::SimulateRoll(float DeltaTime)
{
	FHitResult Hit;
	if (!TraceGround(BallPos, 60.f, 200.f, Hit))
	{
		// Ran off the built ground: keep rolling straight, lost if it falls away.
		BallPos += BallVel * DeltaTime;
		if (BallPos.Z < KillZ)
		{
			LostBall();
			return;
		}
		if (AStaticMeshActor* BallActor = Ball.Get())
		{
			BallActor->SetActorLocation(BallPos);
		}
		return;
	}

	const ELie Ground = ClassifyLie(Hit.GetActor());
	if (Ground == ELie::Water)
	{
		WaterDrop();
		return;
	}
	Lie = Ground == ELie::Unknown ? ELie::Rough : Ground;
	if (Lie != ELie::Water)
	{
		LastDryPos = BallPos;
	}
	const FGround G = GroundFor(Lie);

	const FVector N = Hit.Normal.GetSafeNormal();
	const FVector Downhill = FVector(-N.X, -N.Y, 0.f) * (Gravity * SlopeGain);
	BallVel += Downhill * DeltaTime;

	FVector Flat = BallVel;
	Flat.Z = 0.f;
	Flat *= FMath::Max(0.f, 1.f - G.RollFriction * DeltaTime);
	BallVel.X = Flat.X;
	BallVel.Y = Flat.Y;
	BallVel.Z = 0.f;

	BallPos.X += BallVel.X * DeltaTime;
	BallPos.Y += BallVel.Y * DeltaTime;
	BallPos.Z = Hit.Location.Z + BallRadius + 1.f;

	CheckCup();
	if (State != EState::Roll)
	{
		return;
	}
	if (FVector(BallVel.X, BallVel.Y, 0.f).Size() < StopSpeed)
	{
		AtRest();
		return;
	}
	if (AStaticMeshActor* BallActor = Ball.Get())
	{
		BallActor->SetActorLocation(BallPos);
	}
}

void UWurkitGolfSubsystem::AtRest()
{
	BallVel = FVector::ZeroVector;
	Lie = Lie == ELie::Unknown ? ELie::Rough : Lie;
	State = EState::Aiming;
	MeterT = 0.f;
	AccT = 0.f;
	if (AStaticMeshActor* BallActor = Ball.Get())
	{
		BallActor->SetActorLocation(BallPos);
	}
}

void UWurkitGolfSubsystem::WaterDrop()
{
	// A drop at the last dry lie with a one-stroke penalty, played on with a wedge.
	if (FScore* Score = Scores.Find(CurrentHole))
	{
		Score->Strokes += 1;
		Score->bPlayed = true;
	}
	if (!bMiniHole && ClubIndex != PutterIndex)
	{
		ClubIndex = 6; // Sand Wedge
	}
	PlaceBall(LastDryPos + FVector(0.f, 0.f, 30.f));
	FHitResult Hit;
	if (TraceGround(BallPos, 60.f, 400.f, Hit))
	{
		BallPos = Hit.Location + FVector(0.f, 0.f, BallRadius + 1.f);
		Lie = ClassifyLie(Hit.GetActor());
		if (Lie == ELie::Water || Lie == ELie::Unknown)
		{
			Lie = ELie::Fairway;
		}
		if (AStaticMeshActor* BallActor = Ball.Get())
		{
			BallActor->SetActorLocation(BallPos);
		}
	}
	State = EState::Aiming;
	MeterT = 0.f;
	AccT = 0.f;
	RefreshCard();
}

void UWurkitGolfSubsystem::LostBall()
{
	// Out of the world: a penalty stroke and replay from the previous lie.
	if (FScore* Score = Scores.Find(CurrentHole))
	{
		Score->Strokes += 1;
		Score->bPlayed = true;
	}
	PlaceBall(PreShotPos + FVector(0.f, 0.f, 30.f));
	State = EState::Aiming;
	MeterT = 0.f;
	AccT = 0.f;
	RefreshCard();
}

void UWurkitGolfSubsystem::HoledOut()
{
	if (FScore* Score = Scores.Find(CurrentHole))
	{
		Score->bHoled = true;
		Score->bPlayed = true;
	}
	const FVector CupAt = CupLocation();
	BallPos = CupAt + FVector(0.f, 0.f, BallRadius);
	BallVel = FVector::ZeroVector;
	if (AStaticMeshActor* BallActor = Ball.Get())
	{
		BallActor->SetActorLocation(BallPos);
	}
	State = EState::Holed;
	bCardVisible = true;
	CardTimer = 6.f;
	RefreshCard();
}

void UWurkitGolfSubsystem::AdvanceHole(bool bCounted)
{
	if (FScore* Score = Scores.Find(CurrentHole))
	{
		Score->bPlayed = Score->bPlayed || bCounted;
	}
	HoleOrderIndex += 1;
	if (HoleOrderIndex >= HoleOrder.Num())
	{
		State = EState::RoundDone;
		CurrentHole = 0;
		bCardVisible = true;
		CardTimer = 0.f;
		HideBall();
		RefreshCard();
		return;
	}
	CurrentHole = 0;
	bCardVisible = false;
	CardTimer = 0.f;
	HideBall();
	State = EState::Idle;
	RefreshCard();
}

// ---------------------------------------------------------------- round flow

void UWurkitGolfSubsystem::TryStartHole(APawn& Pawn)
{
	if (!HoleOrder.IsValidIndex(HoleOrderIndex))
	{
		return;
	}
	const int32 Expected = HoleOrder[HoleOrderIndex];
	const FVector PawnAt = Pawn.GetActorLocation();
	const FTee* Nearest = nullptr;
	float Best = TeeStartRadius;
	for (const FTee& Tee : Tees)
	{
		const AActor* Actor = Tee.Actor.Get();
		if (Actor == nullptr)
		{
			continue;
		}
		const float D = FVector::DistXY(PawnAt, Actor->GetActorLocation());
		if (D < Best)
		{
			Best = D;
			Nearest = &Tee;
		}
	}
	if (Nearest != nullptr && Nearest->Hole == Expected)
	{
		StartHole(*Nearest);
	}
}

void UWurkitGolfSubsystem::PressUse()
{
	bUsePressed = true;
}

void UWurkitGolfSubsystem::PressCancel()
{
	bCancelPressed = true;
}

void UWurkitGolfSubsystem::SelectClub(int32 ClubIndexIn)
{
	if (IsPutterOnly())
	{
		ClubIndex = PutterIndex;
		return;
	}
	ClubIndex = FMath::Clamp(ClubIndexIn, 0, NumClubs - 1);
}

void UWurkitGolfSubsystem::ToggleScorecard()
{
	bCardVisible = !bCardVisible;
	CardTimer = 0.f;
}

void UWurkitGolfSubsystem::SkipHole()
{
	if (State == EState::Aiming || State == EState::MeterPower || State == EState::MeterAim
		|| State == EState::Flight || State == EState::Roll || State == EState::Holed)
	{
		AdvanceHole(false);
	}
}

// ---------------------------------------------------------------- accessors

int32 UWurkitGolfSubsystem::HoleNumber(int32 OrderIndex) const
{
	return HoleOrder.IsValidIndex(OrderIndex) ? HoleOrder[OrderIndex] : 0;
}

int32 UWurkitGolfSubsystem::HolePar(int32 OrderIndex) const
{
	if (!HoleOrder.IsValidIndex(OrderIndex))
	{
		return 0;
	}
	if (const FScore* Score = Scores.Find(HoleOrder[OrderIndex]))
	{
		return Score->Par;
	}
	return 0;
}

int32 UWurkitGolfSubsystem::HoleStrokes(int32 OrderIndex) const
{
	if (!HoleOrder.IsValidIndex(OrderIndex))
	{
		return 0;
	}
	if (const FScore* Score = Scores.Find(HoleOrder[OrderIndex]))
	{
		return Score->Strokes;
	}
	return 0;
}

bool UWurkitGolfSubsystem::HoleFinished(int32 OrderIndex) const
{
	if (!HoleOrder.IsValidIndex(OrderIndex))
	{
		return false;
	}
	if (const FScore* Score = Scores.Find(HoleOrder[OrderIndex]))
	{
		return Score->bHoled;
	}
	return false;
}

int32 UWurkitGolfSubsystem::TotalPar() const
{
	int32 Total = 0;
	for (const int32 Hole : HoleOrder)
	{
		if (const FScore* Score = Scores.Find(Hole))
		{
			if (Score->bPlayed)
			{
				Total += Score->Par;
			}
		}
	}
	return Total;
}

int32 UWurkitGolfSubsystem::TotalStrokes() const
{
	int32 Total = 0;
	for (const int32 Hole : HoleOrder)
	{
		if (const FScore* Score = Scores.Find(Hole))
		{
			if (Score->bPlayed)
			{
				Total += Score->Strokes;
			}
		}
	}
	return Total;
}

int32 UWurkitGolfSubsystem::ScoreToPar() const
{
	int32 Total = 0;
	for (const int32 Hole : HoleOrder)
	{
		if (const FScore* Score = Scores.Find(Hole))
		{
			if (Score->bPlayed)
			{
				Total += Score->Strokes - Score->Par;
			}
		}
	}
	return Total;
}

bool UWurkitGolfSubsystem::IsRoundActive() const
{
	return bRoundStarted && State != EState::RoundDone && HoleOrder.Num() > 0;
}

bool UWurkitGolfSubsystem::IsBallInPlay() const
{
	return State == EState::Aiming || State == EState::MeterPower
		|| State == EState::MeterAim || State == EState::Flight || State == EState::Roll;
}

FString UWurkitGolfSubsystem::ClubName(int32 Index) const
{
	return FString(Clubs[FMath::Clamp(Index, 0, NumClubs - 1)].Name);
}

FString UWurkitGolfSubsystem::CurrentClubName() const
{
	return ClubName(ClubIndex);
}

FString UWurkitGolfSubsystem::LieName() const
{
	switch (Lie)
	{
	case ELie::Green:   return TEXT("Green");
	case ELie::Sand:    return TEXT("Sand");
	case ELie::Rough:   return TEXT("Rough");
	case ELie::Water:   return TEXT("Water");
	case ELie::Fairway:
	default:            return TEXT("Fairway");
	}
}

FString UWurkitGolfSubsystem::WindText() const
{
	const float Metres = WindSpeed / 100.f;
	const FVector Aim = AimDirFlat();
	const FVector W = WindVec.GetSafeNormal();
	const float Along = FVector::DotProduct(W, Aim);
	const float Cross = W.X * Aim.Y - W.Y * Aim.X;
	FString Where;
	if (Along > 0.7f)
	{
		Where = TEXT("with you");
	}
	else if (Along < -0.7f)
	{
		Where = TEXT("into you");
	}
	else if (Cross > 0.f)
	{
		Where = TEXT("from your left");
	}
	else
	{
		Where = TEXT("from your right");
	}
	return FString::Printf(TEXT("%.1f m/s %s"), Metres, *Where);
}

// ---------------------------------------------------------------- aim visuals, hint, widgets

void UWurkitGolfSubsystem::DrawAim() const
{
	UWorld* World = GetWorld();
	if (World == nullptr)
	{
		return;
	}
	DrawDebugLine(World, BallPos, BallPos + AimDirFlat() * 2000.f,
		FColor::White, false, -1.f, 0, 1.5f);

	const FVector CupAt = CupLocation();
	const FVector ToCup = CupAt - BallPos;
	if (ToCup.Size() > KINDA_SMALL_NUMBER)
	{
		DrawDebugLine(World, BallPos, BallPos + ToCup.GetSafeNormal() * 600.f,
			FColor::Cyan, false, -1.f, 0, 1.5f);
	}
	DrawDebugLine(World, CupAt, CupAt + FVector(0.f, 0.f, 150.f),
		FColor::Yellow, false, -1.f, 0, 2.f);

	if (IsPutterOnly())
	{
		// Read line: follow the ground along the aim so breaks show.
		FVector Prev = BallPos;
		for (int32 Step = 1; Step <= 14; ++Step)
		{
			const FVector Probe = BallPos + AimDirFlat() * (70.f * static_cast<float>(Step));
			FHitResult Hit;
			FVector Drawn = Probe + FVector(0.f, 0.f, 40.f);
			if (TraceGround(Probe, 120.f, 300.f, Hit))
			{
				Drawn = Hit.Location + FVector(0.f, 0.f, 4.f);
			}
			DrawDebugLine(World, Prev, Drawn, FColor::Green, false, -1.f, 0, 2.f);
			Prev = Drawn;
		}
	}
}

static FString GolfBar(float Frac, TCHAR FillChar, TCHAR MarkChar, float MarkAt)
{
	FString S;
	S += TEXT("[");
	for (int32 Slot = 0; Slot < 20; ++Slot)
	{
		const float SlotAt = (static_cast<float>(Slot) + 0.5f) / 20.f;
		if (FMath::Abs(SlotAt - MarkAt) < 0.025f)
		{
			S += FString::Chr(MarkChar);
		}
		else
		{
			S += FString::Chr(SlotAt < Frac ? FillChar : TCHAR('-'));
		}
	}
	S += TEXT("]");
	return S;
}

static FString GolfScoreName(int32 Strokes, int32 Par)
{
	const int32 Diff = Strokes - Par;
	if (Diff <= -3)
	{
		return TEXT("Albatross!");
	}
	if (Diff == -2)
	{
		return TEXT("Eagle!");
	}
	if (Diff == -1)
	{
		return TEXT("Birdie!");
	}
	if (Diff == 0)
	{
		return TEXT("Par.");
	}
	if (Diff == 1)
	{
		return TEXT("Bogey.");
	}
	if (Diff == 2)
	{
		return TEXT("Double bogey.");
	}
	return FString::Printf(TEXT("+%d."), Diff);
}

void UWurkitGolfSubsystem::UpdateHint(APlayerController& PC)
{
	FString Hint;
	APawn* Pawn = PC.GetPawn();

	if (HoleOrder.Num() == 0)
	{
		Hint = TEXT("No golf course built here yet.");
		ShowHint(FText::FromString(Hint));
		return;
	}

	if (State == EState::Idle)
	{
		const int32 Expected = HoleOrder.IsValidIndex(HoleOrderIndex) ? HoleOrder[HoleOrderIndex] : 0;
		const FTee* ExpectedTee = FindTee(Expected);
		const int32 ExpectedPar = ExpectedTee ? ExpectedTee->Par : 4;
		const FTee* Nearest = nullptr;
		float Best = TeeStartRadius;
		if (Pawn != nullptr)
		{
			const FVector PawnAt = Pawn->GetActorLocation();
			for (const FTee& Tee : Tees)
			{
				const AActor* Actor = Tee.Actor.Get();
				if (Actor == nullptr)
				{
					continue;
				}
				const float D = FVector::DistXY(PawnAt, Actor->GetActorLocation());
				if (D < Best)
				{
					Best = D;
					Nearest = &Tee;
				}
			}
		}
		if (Nearest != nullptr && Nearest->Hole == Expected)
		{
			Hint = FString::Printf(TEXT("Hole %d  -  Par %d  -  Press E to tee off (%s).  C: card."),
				Expected, ExpectedPar, *ClubName(bMiniHoleFor(Nearest) ? PutterIndex : 0));
		}
		else if (Nearest != nullptr)
		{
			Hint = FString::Printf(TEXT("This is the tee for hole %d  -  the round continues at hole %d.  C: card."),
				Nearest->Hole, Expected);
		}
		else
		{
			Hint = FString::Printf(TEXT("Walk to the tee for hole %d (par %d) and press E.  C: scorecard."),
				Expected, ExpectedPar);
		}
	}
	else if (State == EState::Holed)
	{
		const FScore* Score = Scores.Find(CurrentHole);
		const int32 Strokes = Score ? Score->Strokes : 0;
		const FString Name = GolfScoreName(Strokes, CurrentPar);
		if (HoleOrder.IsValidIndex(HoleOrderIndex))
		{
			const int32 Next = HoleOrder[HoleOrderIndex];
			const FTee* NextTee = FindTee(Next);
			Hint = FString::Printf(TEXT("Holed in %d  -  %s  Press E for hole %d (par %d)."),
				Strokes, *Name, Next, NextTee ? NextTee->Par : 4);
		}
		else
		{
			Hint = FString::Printf(TEXT("Holed in %d  -  %s"), Strokes, *Name);
		}
	}
	else if (State == EState::RoundDone)
	{
		const int32 Diff = ScoreToPar();
		Hint = FString::Printf(TEXT("Round complete: %d strokes (%s%d).  C: scorecard."),
			TotalStrokes(), Diff >= 0 ? TEXT("+") : TEXT(""), Diff);
	}
	else if (State == EState::Flight)
	{
		Hint = FString::Printf(TEXT("Ball away...  %.0f m to the pin."),
			DistanceToPin() / 100.f);
	}
	else if (State == EState::Roll)
	{
		Hint = FString::Printf(TEXT("Rolling on the %s...  %.0f m to the pin."),
			*LieName(), DistanceToPin() / 100.f);
	}
	else
	{
		const FScore* Score = Scores.Find(CurrentHole);
		const int32 Shot = (Score ? Score->Strokes : 0) + 1;
		const FString ClubsLine = IsPutterOnly()
			? TEXT("Putter only")
			: FString::Printf(TEXT("Club %d/%d: %s"), ClubIndex + 1, NumClubs, *ClubName(ClubIndex));
		Hint = FString::Printf(TEXT("Hole %d  -  Shot %d  -  %s  -  Lie: %s  -  %.0f m to pin\n%s  -  Wind %s  -  E swing  X cancel  C card"),
			CurrentHole, Shot, *ClubsLine, *LieName(), DistanceToPin() / 100.f,
			IsPutterOnly() ? TEXT("Putter") : TEXT("1-8 club, mouse/A-D aim"),
			*WindText());
		if (State == EState::MeterPower)
		{
			const float Phase = FMath::Fmod(MeterT, 2.f);
			const float Power = Phase < 1.f ? Phase : 2.f - Phase;
			Hint += FString::Printf(TEXT("\nPower! Press E to lock  %s %d%%"),
				*GolfBar(Power, TCHAR('#'), TCHAR('|'), Power), FMath::RoundToInt(Power * 100.f));
		}
		else if (State == EState::MeterAim)
		{
			const float Needle = FMath::Sin(AccT * 7.f);
			Hint += FString::Printf(TEXT("\nAccuracy! Press E to strike  %s"),
				*GolfBar(0.5f + Needle * 0.5f, TCHAR('='), TCHAR('o'), 0.5f + Needle * 0.5f));
		}
	}

	ShowHint(FText::FromString(Hint));
}

bool UWurkitGolfSubsystem::bMiniHoleFor(const FTee* Tee) const
{
	if (Tee == nullptr || !Tee->Actor.IsValid())
	{
		return false;
	}
	if (Tee->bMini)
	{
		return true;
	}
	const FCup* Cup = FindCup(Tee->Hole);
	const AActor* CupActor = Cup ? Cup->Actor.Get() : nullptr;
	if (CupActor == nullptr)
	{
		return false;
	}
	return FVector::DistXY(Tee->Actor->GetActorLocation(), CupActor->GetActorLocation()) < MiniHoleMaxCm;
}

FString UWurkitGolfSubsystem::BuildScorecard() const
{
	FString Card = TEXT("WURKIT GOLF\n");
	for (int32 Index = 0; Index < HoleOrder.Num(); ++Index)
	{
		const int32 Hole = HoleOrder[Index];
		const FScore* Score = Scores.Find(Hole);
		const int32 Par = Score ? Score->Par : 4;
		if (Score != nullptr && Score->bPlayed)
		{
			const int32 Diff = Score->Strokes - Par;
			FString Mark;
			if (Score->bHoled)
			{
				Mark = Diff == 0 ? TEXT(" (par)")
					: FString::Printf(TEXT(" (%s%d)"), Diff > 0 ? TEXT("+") : TEXT(""), Diff);
			}
			else
			{
				Mark = TEXT(" (unfinished)");
			}
			Card += FString::Printf(TEXT("Hole %d  Par %d  -  %d%s\n"), Hole, Par, Score->Strokes, *Mark);
		}
		else
		{
			Card += FString::Printf(TEXT("Hole %d  Par %d  -  ...\n"), Hole, Par);
		}
	}
	const int32 Diff = ScoreToPar();
	Card += FString::Printf(TEXT("Total: %d (%s%d)"), TotalStrokes(),
		Diff >= 0 ? TEXT("+") : TEXT(""), Diff);
	return Card;
}

FString UWurkitGolfSubsystem::ScorecardText() const
{
	return BuildScorecard();
}

void UWurkitGolfSubsystem::AddWidgets()
{
	UWorld* World = GetWorld();
	UGameViewportClient* Viewport = World ? World->GetGameViewport() : nullptr;
	if (Viewport == nullptr || HintWidget.IsValid())
	{
		return;
	}

	SAssignNew(HintWidget, SBox)
		.HAlign(HAlign_Center)
		.VAlign(VAlign_Bottom)
		.Padding(FMargin(0.f, 0.f, 0.f, 64.f))
		.Visibility(EVisibility::HitTestInvisible)
		[
			SNew(SBorder)
			.BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush"))
			.BorderBackgroundColor(FLinearColor(0.f, 0.f, 0.f, 0.45f))
			.Padding(FMargin(14.f, 6.f))
			.Visibility_Lambda([this]() { return HintShown.IsEmpty() ? EVisibility::Collapsed : EVisibility::HitTestInvisible; })
			[
				SAssignNew(HintText, STextBlock)
				.Font(FCoreStyle::GetDefaultFontStyle("Regular", 15))
				.ColorAndOpacity(FLinearColor(1.f, 1.f, 1.f, 0.92f))
			]
		];

	Viewport->AddViewportWidgetContent(HintWidget.ToSharedRef(), 20);

	SAssignNew(CardWidget, SBox)
		.HAlign(HAlign_Right)
		.VAlign(VAlign_Top)
		.Padding(FMargin(0.f, 24.f, 24.f, 0.f))
		.Visibility(EVisibility::HitTestInvisible)
		[
			SNew(SBorder)
			.BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush"))
			.BorderBackgroundColor(FLinearColor(0.f, 0.f, 0.f, 0.55f))
			.Padding(FMargin(12.f, 8.f))
			.Visibility_Lambda([this]() { return bCardVisible ? EVisibility::HitTestInvisible : EVisibility::Collapsed; })
			[
				SAssignNew(CardText, STextBlock)
				.Font(FCoreStyle::GetDefaultFontStyle("Regular", 13))
				.ColorAndOpacity(FLinearColor(1.f, 1.f, 1.f, 0.95f))
			]
		];

	Viewport->AddViewportWidgetContent(CardWidget.ToSharedRef(), 21);
	RefreshCard();
}

void UWurkitGolfSubsystem::RemoveWidgets()
{
	UWorld* World = GetWorld();
	UGameViewportClient* Viewport = World ? World->GetGameViewport() : nullptr;
	if (HintWidget.IsValid() && Viewport != nullptr)
	{
		Viewport->RemoveViewportWidgetContent(HintWidget.ToSharedRef());
	}
	HintWidget.Reset();
	HintText.Reset();
	if (CardWidget.IsValid() && Viewport != nullptr)
	{
		Viewport->RemoveViewportWidgetContent(CardWidget.ToSharedRef());
	}
	CardWidget.Reset();
	CardText.Reset();
}

void UWurkitGolfSubsystem::ShowHint(const FText& Text)
{
	if (Text.EqualTo(HintShown))
	{
		return;
	}
	HintShown = Text;
	if (HintText.IsValid())
	{
		HintText->SetText(Text);
	}
}

void UWurkitGolfSubsystem::RefreshCard()
{
	CardShown = BuildScorecard();
	if (CardText.IsValid())
	{
		CardText->SetText(FText::FromString(CardShown));
	}
}


