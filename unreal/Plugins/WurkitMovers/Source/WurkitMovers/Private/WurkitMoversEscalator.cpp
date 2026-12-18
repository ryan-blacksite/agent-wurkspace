// Escalators: carry any pawn standing on a WurkEscalator between its two end points.

#include "WurkitMoversSubsystem.h"

#include "WurkitMoversTypes.h"
#include "CollisionQueryParams.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/Pawn.h"

void UWurkitMoversSubsystem::BuildEscalators(const TArray<AActor*>& Actors, const TArray<AActor*>& Points)
{
	struct FEndCandidate
	{
		int32 Order = TNumericLimits<int32>::Max();
		FVector Location = FVector::ZeroVector;
	};

	for (AActor* Actor : Actors)
	{
		if (Actor == nullptr)
		{
			continue;
		}

		FVector Origin, Extent;
		Actor->GetActorBounds(false, Origin, Extent);

		FString EscalatorId;
		WurkitMovers::TagValue(Actor->Tags, WurkitMovers::PrefixEscalatorId, EscalatorId);

		TArray<FEndCandidate> Ends;
		for (AActor* Point : Points)
		{
			if (Point == nullptr)
			{
				continue;
			}

			FString PointId;
			const bool bHasId = WurkitMovers::TagValue(Point->Tags, WurkitMovers::PrefixEscalatorId, PointId);
			const bool bIdMatch = bHasId && !EscalatorId.IsEmpty() && PointId == EscalatorId;
			const bool bAttached = BelongsTo(Point, Actor);
			const bool bNear = FVector::Dist(Point->GetActorLocation(), Origin) <= 3000.f;
			if (!bIdMatch && !bAttached && !bNear)
			{
				continue;
			}

			FEndCandidate End;
			End.Location = Point->GetActorLocation();
			WurkitMovers::TagInt(Point->Tags, WurkitMovers::PrefixIndex, End.Order);
			Ends.Add(End);
		}

		Ends.Sort([](const FEndCandidate& A, const FEndCandidate& B) { return A.Order < B.Order; });

		FEscalator Escalator;
		Escalator.Actor = Actor;
		if (Ends.Num() >= 2)
		{
			Escalator.EndA = Ends[0].Location;
			Escalator.EndB = Ends[1].Location;
		}
		else
		{
			// No points: run from the bottom of the bounds to the top along the long side.
			const FVector Axis = Extent.X >= Extent.Y ? FVector::ForwardVector : FVector::RightVector;
			const float HalfRun = static_cast<float>(FMath::Max(Extent.X, Extent.Y));
			Escalator.EndA = Origin - Axis * HalfRun - FVector(0.f, 0.f, Extent.Z);
			Escalator.EndB = Origin + Axis * HalfRun + FVector(0.f, 0.f, Extent.Z);
		}

		const FVector Span = Escalator.EndB - Escalator.EndA;
		Escalator.Length = static_cast<float>(Span.Size());
		if (Escalator.Length < 10.f)
		{
			continue;
		}
		Escalator.Direction = Span / Escalator.Length;

		int32 Speed = 0;
		if (WurkitMovers::TagInt(Actor->Tags, WurkitMovers::PrefixSpeed, Speed) && Speed > 0)
		{
			Escalator.Speed = static_cast<float>(Speed);
		}

		Escalators.Add(Escalator);
	}
}

bool UWurkitMoversSubsystem::IsStandingOn(const APawn& Pawn, const FEscalator& Escalator) const
{
	UWorld* World = GetWorld();
	const AActor* Surface = Escalator.Actor.Get();
	if (World == nullptr || Surface == nullptr)
	{
		return false;
	}

	const FVector Start = Pawn.GetActorLocation();
	const FVector End = Start - FVector(0.f, 0.f, 160.f);
	FCollisionQueryParams Params(SCENE_QUERY_STAT(WurkitEscalatorStand), false, &Pawn);
	FHitResult Hit;
	if (World->LineTraceSingleByChannel(Hit, Start, End, ECC_Visibility, Params))
	{
		return BelongsTo(Hit.GetActor(), Surface);
	}

	// Nothing underfoot at all (the steps may have no collision): ride when over the ramp line.
	const FVector Span = Escalator.EndB - Escalator.EndA;
	const double LengthSquared = Span.SizeSquared();
	if (LengthSquared < 1.0)
	{
		return false;
	}
	const double Along = FMath::Clamp(FVector::DotProduct(Start - Escalator.EndA, Span) / LengthSquared, 0.0, 1.0);
	const FVector Closest = Escalator.EndA + Span * Along;
	return FVector::DistSquared(Start, Closest) <= 150.0 * 150.0;
}

void UWurkitMoversSubsystem::CarryPawn(APawn& Pawn, const FVector& Delta, const FVector& Direction, float Speed) const
{
	// A locally controlled character walks the steps itself, so floors and walls still work.
	if (UCharacterMovementComponent* Movement = Pawn.FindComponentByClass<UCharacterMovementComponent>())
	{
		const float MaxSpeed = Movement->GetMaxSpeed();
		if (Pawn.IsLocallyControlled() && MaxSpeed > 1.f)
		{
			Pawn.AddMovementInput(Direction, FMath::Clamp(Speed / MaxSpeed, 0.f, 1.f));
			return;
		}
	}
	Pawn.AddActorWorldOffset(Delta, true);
}

void UWurkitMoversSubsystem::TickEscalators(float DeltaTime)
{
	UWorld* World = GetWorld();
	if (World == nullptr)
	{
		return;
	}

	for (FEscalator& Escalator : Escalators)
	{
		AActor* Actor = Escalator.Actor.Get();
		if (Actor == nullptr || Escalator.Length < 1.f)
		{
			continue;
		}

		for (TActorIterator<APawn> It(World); It; ++It)
		{
			APawn* Pawn = *It;
			if (Pawn == nullptr || !IsStandingOn(*Pawn, Escalator))
			{
				continue;
			}

			// Ride the way the pawn is heading; standing still, ride the way it faces.
			const FVector Axis = Escalator.Direction;
			float Along = static_cast<float>(FVector::DotProduct(Pawn->GetVelocity(), Axis));
			if (FMath::Abs(Along) < 1.f)
			{
				Along = static_cast<float>(FVector::DotProduct(Pawn->GetActorForwardVector(), Axis));
			}
			const float Sign = Along >= 0.f ? 1.f : -1.f;

			const float FromA = static_cast<float>(FVector::DotProduct(Pawn->GetActorLocation() - Escalator.EndA, Axis));
			float Move = Escalator.Speed * DeltaTime;
			Move = FMath::Min(Move, Sign > 0.f ? FMath::Max(0.f, Escalator.Length - FromA) : FMath::Max(0.f, FromA));
			if (Move <= KINDA_SMALL_NUMBER)
			{
				continue;
			}

			CarryPawn(*Pawn, Axis * (Move * Sign), Axis * Sign, Escalator.Speed);
		}
	}
}
