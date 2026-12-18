// Elevators: run a WurkElevatorCar between its stop:<n> floors, with E for the call
// and 0-9 (or a looked-at WurkElevatorButton) for the floor.

#include "WurkitMoversSubsystem.h"

#include "WurkitMoversTypes.h"
#include "CollisionQueryParams.h"
#include "Components/SceneComponent.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"

DEFINE_LOG_CATEGORY_STATIC(LogWurkitMoversLift, Log, All);

#define LOCTEXT_NAMESPACE "WurkitMovers"

namespace
{
	constexpr float GroupRadius = 800.f;      // a shaft, its stops and its car sit within this
	constexpr float CallRadius = 500.f;        // how close the visitor must be to call a lift
	constexpr float ButtonReach = 300.f;       // how far the visitor can press a button from
	constexpr float DoorOpenSeconds = 4.f;     // how long the doors stay open at a floor
	constexpr float ArriveDistance = 1.f;      // close enough to call it arrived
	constexpr float SlowRadius = 150.f;        // start easing this far from the floor

	int32 PressedDigit(APlayerController& PC)
	{
		const FKey Digits[10] = { EKeys::Zero, EKeys::One, EKeys::Two, EKeys::Three, EKeys::Four,
			EKeys::Five, EKeys::Six, EKeys::Seven, EKeys::Eight, EKeys::Nine };

		for (int32 Digit = 0; Digit < 10; ++Digit)
		{
			if (PC.WasInputKeyJustPressed(Digits[Digit]))
			{
				return Digit;
			}
		}
		return INDEX_NONE;
	}
}

void UWurkitMoversSubsystem::BuildElevators(const TArray<AActor*>& Actors, const TArray<AActor*>& Cars, const TArray<AActor*>& Stops, const TArray<AActor*>& Buttons)
{
	for (AActor* Actor : Actors)
	{
		if (Actor == nullptr)
		{
			continue;
		}
		FElevator Lift;
		Lift.Actor = Actor;
		WurkitMovers::TagValue(Actor->Tags, WurkitMovers::PrefixElevatorId, Lift.Id);
		int32 Speed = 0;
		if (WurkitMovers::TagInt(Actor->Tags, WurkitMovers::PrefixSpeed, Speed) && Speed > 0)
		{
			Lift.Speed = static_cast<float>(Speed);
		}
		Elevators.Add(MoveTemp(Lift));
	}

	// A car with no shaft actor is still an elevator of its own.
	if (Elevators.Num() == 0)
	{
		for (AActor* Car : Cars)
		{
			if (Car == nullptr)
			{
				continue;
			}
			FElevator Lift;
			Lift.Actor = Car;
			Lift.Car = Car;
			WurkitMovers::TagValue(Car->Tags, WurkitMovers::PrefixElevatorId, Lift.Id);
			Elevators.Add(MoveTemp(Lift));
		}
	}

	// The shared id wins; without one, the nearest shaft in plan does.
	auto FindLift = [this](const FVector& At, const FString& Id) -> int32
	{
		if (!Id.IsEmpty())
		{
			for (int32 Index = 0; Index < Elevators.Num(); ++Index)
			{
				if (Elevators[Index].Id == Id)
				{
					return Index;
				}
			}
		}

		int32 Best = INDEX_NONE;
		float BestDistance = GroupRadius * GroupRadius;
		for (int32 Index = 0; Index < Elevators.Num(); ++Index)
		{
			const AActor* Shaft = Elevators[Index].Actor.Get();
			if (Shaft == nullptr)
			{
				continue;
			}
			const float Distance = static_cast<float>(FVector::DistSquared2D(At, Shaft->GetActorLocation()));
			if (Distance < BestDistance)
			{
				BestDistance = Distance;
				Best = Index;
			}
		}
		return Best;
	};

	for (AActor* StopActor : Stops)
	{
		if (StopActor == nullptr)
		{
			continue;
		}
		int32 Floor = 0;
		if (!WurkitMovers::TagInt(StopActor->Tags, WurkitMovers::PrefixStop, Floor))
		{
			UE_LOG(LogWurkitMoversLift, Warning, TEXT("%s is tagged WurkElevatorStop but has no stop:<n> tag."), *StopActor->GetName());
			continue;
		}
		FString Id;
		WurkitMovers::TagValue(StopActor->Tags, WurkitMovers::PrefixElevatorId, Id);
		const int32 Lift = FindLift(StopActor->GetActorLocation(), Id);
		if (Lift == INDEX_NONE)
		{
			UE_LOG(LogWurkitMoversLift, Warning, TEXT("%s (stop:%d) is not near any WurkElevator."), *StopActor->GetName(), Floor);
			continue;
		}
		FElevatorStop Stop;
		Stop.Floor = Floor;
		Stop.Location = StopActor->GetActorLocation();
		Stop.Actor = StopActor;
		Elevators[Lift].Stops.Add(Stop);
	}

	for (AActor* Car : Cars)
	{
		if (Car == nullptr)
		{
			continue;
		}
		FString Id;
		WurkitMovers::TagValue(Car->Tags, WurkitMovers::PrefixElevatorId, Id);
		const int32 Lift = FindLift(Car->GetActorLocation(), Id);
		if (Lift != INDEX_NONE && !Elevators[Lift].Car.IsValid())
		{
			Elevators[Lift].Car = Car;
		}
	}

	for (AActor* Button : Buttons)
	{
		if (Button == nullptr)
		{
			continue;
		}
		int32 Floor = 0;
		if (!WurkitMovers::TagInt(Button->Tags, WurkitMovers::PrefixStop, Floor))
		{
			UE_LOG(LogWurkitMoversLift, Warning, TEXT("%s is tagged WurkElevatorButton but has no stop:<n> tag."), *Button->GetName());
			continue;
		}
		FString Id;
		WurkitMovers::TagValue(Button->Tags, WurkitMovers::PrefixElevatorId, Id);
		const int32 Lift = FindLift(Button->GetActorLocation(), Id);
		if (Lift != INDEX_NONE)
		{
			Elevators[Lift].Buttons.Add(Button);
		}
	}

	for (FElevator& Lift : Elevators)
	{
		if (!Lift.Car.IsValid())
		{
			Lift.Car = Lift.Actor;
		}
		AActor* Car = Lift.Car.Get();
		if (Car == nullptr)
		{
			continue;
		}

		MakeMovable(Car);
		if (Lift.Actor.IsValid() && Lift.Actor.Get() != Car)
		{
			MakeMovable(Lift.Actor.Get());
		}

		Lift.Stops.Sort([](const FElevatorStop& A, const FElevatorStop& B) { return A.Floor < B.Floor; });

		FVector Origin, Extent;
		Car->GetActorBounds(false, Origin, Extent);
		Lift.BottomOffset = static_cast<float>((Origin.Z - Extent.Z) - Car->GetActorLocation().Z);

		int32 Best = INDEX_NONE;
		float BestDistance = TNumericLimits<float>::Max();
		for (int32 Index = 0; Index < Lift.Stops.Num(); ++Index)
		{
			const float Distance = static_cast<float>(FMath::Abs(Car->GetActorLocation().Z - (Lift.Stops[Index].Location.Z - Lift.BottomOffset)));
			if (Distance < BestDistance)
			{
				BestDistance = Distance;
				Best = Index;
			}
		}
		Lift.AtStop = Best;
	}
}

FVector UWurkitMoversSubsystem::StopLocation(const FElevatorStop& Stop) const
{
	const AActor* Actor = Stop.Actor.Get();
	return Actor ? Actor->GetActorLocation() : Stop.Location;
}

bool UWurkitMoversSubsystem::IsInsideCar(const FElevator& Lift, const APawn& Pawn) const
{
	const AActor* Car = Lift.Car.Get();
	if (Car == nullptr)
	{
		return false;
	}
	FBox Box = Car->GetComponentsBoundingBox(true);
	if (Box.GetSize().IsNearlyZero())
	{
		return false;
	}
	Box = Box.ExpandBy(FVector(30.f, 30.f, 0.f));
	Box.Min.Z -= 80.f;
	Box.Max.Z += 260.f;
	return Box.IsInside(Pawn.GetActorLocation());
}

void UWurkitMoversSubsystem::CarryRiders(const FElevator& Lift, const FVector& Delta)
{
	UWorld* World = GetWorld();
	const AActor* Car = Lift.Car.Get();
	if (World == nullptr || Car == nullptr || Delta.IsNearlyZero())
	{
		return;
	}

	FBox Box = Car->GetComponentsBoundingBox(true);
	if (Box.GetSize().IsNearlyZero())
	{
		return;
	}
	Box = Box.ExpandBy(FVector(30.f, 30.f, 0.f));
	Box.Min.Z -= 80.f;
	Box.Max.Z += 260.f;

	for (TActorIterator<APawn> It(World); It; ++It)
	{
		APawn* Rider = *It;
		if (Rider != nullptr && Box.IsInside(Rider->GetActorLocation()))
		{
			Rider->AddActorWorldOffset(Delta, false);
		}
	}
}

int32 UWurkitMoversSubsystem::FindStopIndex(const FElevator& Lift, int32 Floor) const
{
	for (int32 Index = 0; Index < Lift.Stops.Num(); ++Index)
	{
		if (Lift.Stops[Index].Floor == Floor)
		{
			return Index;
		}
	}
	return INDEX_NONE;
}

int32 UWurkitMoversSubsystem::FindNearestElevator(const FVector& At, float MaxDistance) const
{
	int32 Best = INDEX_NONE;
	float BestDistance = MaxDistance * MaxDistance;
	for (int32 Index = 0; Index < Elevators.Num(); ++Index)
	{
		const FElevator& Lift = Elevators[Index];
		for (const FElevatorStop& Stop : Lift.Stops)
		{
			const float Distance = static_cast<float>(FVector::DistSquared(At, StopLocation(Stop)));
			if (Distance < BestDistance)
			{
				BestDistance = Distance;
				Best = Index;
			}
		}
		if (const AActor* Car = Lift.Car.Get())
		{
			const float Distance = static_cast<float>(FVector::DistSquared(At, Car->GetActorLocation()));
			if (Distance < BestDistance)
			{
				BestDistance = Distance;
				Best = Index;
			}
		}
	}
	return Best;
}

int32 UWurkitMoversSubsystem::FindLookedAtButton(APlayerController& PC, const APawn& Pawn, int32& OutFloor) const
{
	OutFloor = INDEX_NONE;
	UWorld* World = GetWorld();
	if (World == nullptr)
	{
		return INDEX_NONE;
	}

	FVector Eye;
	FRotator View;
	PC.GetPlayerViewPoint(Eye, View);

	FCollisionQueryParams Params(SCENE_QUERY_STAT(WurkitLiftButton), false, &Pawn);
	FHitResult Hit;
	if (!World->LineTraceSingleByChannel(Hit, Eye, Eye + View.Vector() * ButtonReach, ECC_Visibility, Params))
	{
		return INDEX_NONE;
	}

	const AActor* HitActor = Hit.GetActor();
	for (int32 Index = 0; Index < Elevators.Num(); ++Index)
	{
		for (const TWeakObjectPtr<AActor>& Button : Elevators[Index].Buttons)
		{
			const AActor* ButtonActor = Button.Get();
			if (ButtonActor != nullptr && BelongsTo(HitActor, ButtonActor))
			{
				WurkitMovers::TagInt(ButtonActor->Tags, WurkitMovers::PrefixStop, OutFloor);
				return Index;
			}
		}
	}
	return INDEX_NONE;
}

void UWurkitMoversSubsystem::CallNearestStop(FElevator& Lift, const APawn& Pawn)
{
	int32 Best = INDEX_NONE;
	float BestDistance = TNumericLimits<float>::Max();
	for (int32 Index = 0; Index < Lift.Stops.Num(); ++Index)
	{
		const float Distance = static_cast<float>(FVector::DistSquared(Pawn.GetActorLocation(), StopLocation(Lift.Stops[Index])));
		if (Distance < BestDistance)
		{
			BestDistance = Distance;
			Best = Index;
		}
	}
	if (Best == INDEX_NONE)
	{
		return;
	}
	if (Lift.AtStop == Best && Lift.TargetStop == INDEX_NONE)
	{
		Lift.DoorHold = DoorOpenSeconds;
	}
	else
	{
		Lift.TargetStop = Best;
	}
}

void UWurkitMoversSubsystem::TickElevators(float DeltaTime, APawn& Pawn, APlayerController& PC)
{
	for (FElevator& Lift : Elevators)
	{
		AActor* Car = Lift.Car.Get();
		if (Car == nullptr || Lift.Stops.Num() == 0)
		{
			continue;
		}

		if (Lift.TargetStop != INDEX_NONE && Lift.Stops.IsValidIndex(Lift.TargetStop))
		{
			const float TargetZ = static_cast<float>(StopLocation(Lift.Stops[Lift.TargetStop]).Z - Lift.BottomOffset);
			const float Remaining = static_cast<float>(TargetZ - Car->GetActorLocation().Z);
			if (FMath::Abs(Remaining) <= ArriveDistance)
			{
				const FVector Delta(0.f, 0.f, Remaining);
				Car->AddActorWorldOffset(Delta, false);
				CarryRiders(Lift, Delta);
				Lift.AtStop = Lift.TargetStop;
				Lift.TargetStop = INDEX_NONE;
				Lift.DoorHold = DoorOpenSeconds;
			}
			else
			{
				const float Slow = FMath::Clamp(FMath::Abs(Remaining) / SlowRadius, 0.12f, 1.f);
				const float Step = FMath::Min(FMath::Abs(Remaining), Lift.Speed * Slow * DeltaTime);
				const FVector Delta(0.f, 0.f, FMath::Sign(Remaining) * Step);
				Car->AddActorWorldOffset(Delta, false);
				CarryRiders(Lift, Delta);
			}
		}
		else if (Lift.DoorHold > 0.f)
		{
			Lift.DoorHold = FMath::Max(0.f, Lift.DoorHold - DeltaTime);
		}
	}

	const bool bUse = PC.WasInputKeyJustPressed(EKeys::E);

	int32 ButtonFloor = INDEX_NONE;
	const int32 ButtonLift = bUse ? FindLookedAtButton(PC, Pawn, ButtonFloor) : INDEX_NONE;
	if (ButtonLift != INDEX_NONE && ButtonFloor != INDEX_NONE && Elevators.IsValidIndex(ButtonLift))
	{
		const int32 Stop = FindStopIndex(Elevators[ButtonLift], ButtonFloor);
		if (Stop != INDEX_NONE)
		{
			Elevators[ButtonLift].TargetStop = Stop;
		}
	}

	const int32 Nearest = FindNearestElevator(Pawn.GetActorLocation(), CallRadius);
	if (Nearest == INDEX_NONE)
	{
		ShowHint(FText::GetEmpty());
		return;
	}

	FElevator& Lift = Elevators[Nearest];
	if (IsInsideCar(Lift, Pawn))
	{
		const int32 Digit = PressedDigit(PC);
		if (Digit != INDEX_NONE)
		{
			const int32 Stop = FindStopIndex(Lift, Digit);
			if (Stop != INDEX_NONE)
			{
				Lift.TargetStop = Stop;
			}
		}
		if (bUse && ButtonLift == INDEX_NONE)
		{
			Lift.DoorHold = Lift.DoorHold > 0.f ? 0.f : DoorOpenSeconds;
		}
		ShowHint(LOCTEXT("InsideLift", "0-9  Floor    E  Doors"));
	}
	else
	{
		if (bUse && ButtonLift == INDEX_NONE)
		{
			CallNearestStop(Lift, Pawn);
		}
		ShowHint(LOCTEXT("CallLift", "E  Call the lift"));
	}
}

#undef LOCTEXT_NAMESPACE
