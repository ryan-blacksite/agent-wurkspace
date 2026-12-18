// Doors: a WurkDoor leaf slides or swings open as the visitor comes near and closes
// again a moment after they leave.

#include "WurkitMoversSubsystem.h"

#include "WurkitMoversTypes.h"
#include "Components/SceneComponent.h"
#include "GameFramework/Actor.h"
#include "GameFramework/Pawn.h"

DEFINE_LOG_CATEGORY_STATIC(LogWurkitMoversDoor, Log, All);

namespace
{
	constexpr float DoorRange = 220.f;        // cm from the leaf that opens it
	constexpr float LiftDoorRange = 400.f;     // cm from an open lift's stop
	constexpr float DoorHoldSeconds = 2.f;     // stay open this long after the visitor leaves
	constexpr float DoorOpenRate = 2.5f;       // alpha per second, so about 0.4 s to open
	constexpr float SwingDegrees = 90.f;

	/** The point of the box closest to Point, so distance to a box is distance to this. */
	FVector ClosestPointOn(const FBox& Box, const FVector& Point)
	{
		return FVector(
			FMath::Clamp(Point.X, Box.Min.X, Box.Max.X),
			FMath::Clamp(Point.Y, Box.Min.Y, Box.Max.Y),
			FMath::Clamp(Point.Z, Box.Min.Z, Box.Max.Z));
	}

	/** The world box, moved into the space of ToLocal, as a box around its eight corners. */
	FBox ToLocalBox(const FBox& World, const FTransform& ToLocal)
	{
		FBox Local(ForceInit);
		for (int32 Corner = 0; Corner < 8; ++Corner)
		{
			const FVector Point(
				(Corner & 1) ? World.Max.X : World.Min.X,
				(Corner & 2) ? World.Max.Y : World.Min.Y,
				(Corner & 4) ? World.Max.Z : World.Min.Z);
			Local += ToLocal.InverseTransformPosition(Point);
		}
		return Local;
	}
}

void UWurkitMoversSubsystem::BuildDoors(const TArray<AActor*>& Actors)
{
	for (AActor* Actor : Actors)
	{
		if (Actor == nullptr || Actor->GetRootComponent() == nullptr)
		{
			continue;
		}

		const FBox WorldBox = Actor->GetComponentsBoundingBox(true);
		if (WorldBox.GetSize().IsNearlyZero())
		{
			UE_LOG(LogWurkitMoversDoor, Warning, TEXT("%s is tagged WurkDoor but has no bounds."), *Actor->GetName());
			continue;
		}

		MakeMovable(Actor);

		FDoor Door;
		Door.Actor = Actor;

		USceneComponent* Root = Actor->GetRootComponent();
		USceneComponent* ParentComponent = Root->GetAttachParent();
		Door.Parent = ParentComponent;
		Door.ClosedLocal = ParentComponent ? Root->GetRelativeTransform() : Actor->GetActorTransform();
		// The box is kept in the leaf's own space, so it works whether or not the leaf is attached.
		Door.LocalBox = ToLocalBox(WorldBox, Actor->GetActorTransform());

		// A door leaf is thin: its wide side is the width it slides or swings across.
		const FVector Extent = Door.LocalBox.GetExtent();
		FVector WidthDir(0.f, 1.f, 0.f);
		float HalfWidth = static_cast<float>(Extent.Y);
		if (Extent.X > Extent.Y)
		{
			WidthDir = FVector(1.f, 0.f, 0.f);
			HalfWidth = static_cast<float>(Extent.X);
		}
		HalfWidth = FMath::Max(HalfWidth, 1.f);

		const bool bSlide = Actor->ActorHasTag(WurkitMovers::TagDoorSlide) || Actor->ActorHasTag(WurkitMovers::TagDoorSlideBack);
		const bool bMirrored = Actor->ActorHasTag(WurkitMovers::TagDoorSlideBack) || Actor->ActorHasTag(WurkitMovers::TagDoorHingeBack);
		const float Side = bMirrored ? -1.f : 1.f;

		const FVector ClosedLocation = Door.ClosedLocal.GetLocation();
		const FRotator ClosedRotation = Door.ClosedLocal.Rotator();
		Door.OpenLocal = Door.ClosedLocal;

		if (bSlide)
		{
			const FVector Offset = WidthDir * (2.f * HalfWidth) * Side;
			Door.OpenLocal.SetLocation(ClosedLocation + ClosedRotation.RotateVector(Offset));
		}
		else
		{
			// Swing around the hinge edge so that edge stays put.
			const FRotator OpenRotation = ClosedRotation + FRotator(0.f, SwingDegrees * Side, 0.f);
			const FVector Hinge = WidthDir * (HalfWidth * Side);
			const FVector HingeWorld = ClosedLocation + ClosedRotation.RotateVector(Hinge);
			const FVector OpenLocation = HingeWorld - OpenRotation.RotateVector(Hinge);
			Door.OpenLocal = FTransform(OpenRotation, OpenLocation, Door.ClosedLocal.GetScale3D());
		}

		Doors.Add(Door);
	}
}

void UWurkitMoversSubsystem::TickDoors(float DeltaTime, APawn& Pawn)
{
	const FVector At = Pawn.GetActorLocation();

	for (FDoor& Door : Doors)
	{
		AActor* Actor = Door.Actor.Get();
		if (Actor == nullptr)
		{
			continue;
		}

		// Attached leaves follow their parent (a lift car, a ship deck) every tick.
		USceneComponent* Parent = Door.Parent.Get();
		const FTransform ParentTransform = Parent ? Parent->GetComponentTransform() : FTransform::Identity;
		const FTransform Closed = Parent ? ParentTransform * Door.ClosedLocal : Door.ClosedLocal;
		const FTransform Open = Parent ? ParentTransform * Door.OpenLocal : Door.OpenLocal;

		const FBox Box = Door.LocalBox.TransformBy(Closed);
		const bool bNear = FVector::DistSquared(ClosestPointOn(Box, At), At) < DoorRange * DoorRange;

		bool bLiftCall = false;
		if (!bNear)
		{
			for (const FElevator& Lift : Elevators)
			{
				if (Lift.DoorHold <= 0.f)
				{
					continue;
				}
				for (const FElevatorStop& Stop : Lift.Stops)
				{
					const FVector DoorAt = StopLocation(Stop);
					if (FVector::DistSquared(ClosestPointOn(Box, DoorAt), DoorAt) < LiftDoorRange * LiftDoorRange)
					{
						bLiftCall = true;
						break;
					}
				}
				if (bLiftCall)
				{
					break;
				}
			}
		}

		if (bNear || bLiftCall)
		{
			Door.Hold = DoorHoldSeconds;
		}
		else
		{
			Door.Hold = FMath::Max(0.f, Door.Hold - DeltaTime);
		}

		const float Target = Door.Hold > 0.f ? 1.f : 0.f;
		if (FMath::IsNearlyEqual(Door.Alpha, Target) && Parent == nullptr)
		{
			continue;
		}

		Door.Alpha = FMath::FInterpConstantTo(Door.Alpha, Target, DeltaTime, DoorOpenRate);
		const float Eased = FMath::SmoothStep(0.f, 1.f, Door.Alpha);
		FTransform Final;
		Final.Blend(Closed, Open, Eased);
		Actor->SetActorTransform(Final, false, nullptr, ETeleportType::TeleportPhysics);
	}
}
