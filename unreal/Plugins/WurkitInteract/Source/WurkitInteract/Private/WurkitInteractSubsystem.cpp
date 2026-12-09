#include "WurkitInteractSubsystem.h"

#include "CollisionQueryParams.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/GameViewportClient.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "Materials/MaterialInterface.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Text/STextBlock.h"
#include "Widgets/SBoxPanel.h"

DEFINE_LOG_CATEGORY_STATIC(LogWurkitInteract, Log, All);

#define LOCTEXT_NAMESPACE "WurkitInteract"

namespace WurkitInteract
{
	static const FName ChairTag(TEXT("WurkitChair"));
	static const FName PickupTag(TEXT("WurkitPickup"));
	static const TCHAR* GhostMaterialPath = TEXT("/Game/Interact/M_PlaceGhost.M_PlaceGhost");

	// Chairs
	constexpr float MaxChairTravel = 220.f;     // cm from home a chair may be pushed
	constexpr float ChairLift = 12.f;           // footprint test starts this far above the chair's base
	constexpr float TurnPerCm = 1.2f;           // degrees a chair turns per cm pushed off-centre
	constexpr float MaxTurnPerTick = 6.f;
	constexpr float ReturnDelay = 3.f;          // seconds alone before a chair heads home
	constexpr float ReturnSpeed = 90.f;         // cm/s
	constexpr float ReturnTurnSpeed = 70.f;     // deg/s
	constexpr float LeaveDistance = 150.f;      // the visitor counts as gone past this extra gap

	// Small items
	constexpr float Reach = 230.f;              // cm from the eye to pick something up
	constexpr float PlaceReach = 300.f;         // cm from the eye to the outline
	constexpr float HoldForward = 65.f;
	constexpr float HoldDown = 20.f;
	constexpr float SettleSeconds = 0.35f;
	constexpr float MinFlatNormalZ = 0.85f;     // about 30 degrees
	constexpr float MinDropBelow = 12.f;        // a surface must stand at least this high above what's under it
	constexpr float MaxDropBelow = 250.f;       // ...and something must be under it within this (so not a floor slab)
	constexpr float TurnStep = 45.f;
}

using namespace WurkitInteract;

bool UWurkitInteractSubsystem::DoesSupportWorldType(const EWorldType::Type WorldType) const
{
	return WorldType == EWorldType::Game || WorldType == EWorldType::PIE;
}

TStatId UWurkitInteractSubsystem::GetStatId() const
{
	RETURN_QUICK_DECLARE_CYCLE_STAT(UWurkitInteractSubsystem, STATGROUP_Tickables);
}

void UWurkitInteractSubsystem::OnWorldBeginPlay(UWorld& InWorld)
{
	Super::OnWorldBeginPlay(InWorld);

	GhostMaterial = LoadObject<UMaterialInterface>(nullptr, GhostMaterialPath);
	if (GhostMaterial == nullptr)
	{
		UE_LOG(LogWurkitInteract, Warning, TEXT("No %s, so set-down spots won't show an outline."), GhostMaterialPath);
	}

	FindActors(InWorld);
	AddHintWidget();
	UE_LOG(LogWurkitInteract, Log, TEXT("WurkitInteract ready: %d chairs, %d pickups."), Chairs.Num(), Pickups.Num());
}

void UWurkitInteractSubsystem::Deinitialize()
{
	RemoveHintWidget();
	Chairs.Reset();
	Pickups.Reset();
	Super::Deinitialize();
}

void UWurkitInteractSubsystem::FindActors(UWorld& World)
{
	Chairs.Reset();
	Pickups.Reset();

	for (TActorIterator<AStaticMeshActor> It(&World); It; ++It)
	{
		AStaticMeshActor* Actor = *It;
		UStaticMeshComponent* Comp = Actor ? Actor->GetStaticMeshComponent() : nullptr;
		if (Comp == nullptr || Comp->GetStaticMesh() == nullptr)
		{
			continue;
		}

		const bool bChair = Actor->ActorHasTag(ChairTag);
		const bool bPickup = !bChair && Actor->ActorHasTag(PickupTag);
		if (!bChair && !bPickup)
		{
			continue;
		}

		if (Comp->Mobility != EComponentMobility::Movable)
		{
			Comp->SetMobility(EComponentMobility::Movable);
		}

		FVector Origin, Extent;
		Actor->GetActorBounds(false, Origin, Extent);
		const FVector Location = Actor->GetActorLocation();
		const FRotator Rotation = Actor->GetActorRotation();

		if (bChair)
		{
			FChair Chair;
			Chair.Actor = Actor;
			Chair.HomeLocation = Location;
			Chair.HomeRotation = Rotation;
			Chair.LocalCenter = Rotation.UnrotateVector(Origin - Location);
			Chair.Radius = 0.5f * (FMath::Min(Extent.X, Extent.Y) + FMath::Max(Extent.X, Extent.Y));
			Chair.SweepRadius = FMath::Min(Extent.X, Extent.Y) * 0.8f;
			Chair.BandBottom = Origin.Z - Extent.Z;
			Chair.BandTop = Origin.Z + Extent.Z;
			// The visitor never collides with a chair directly; the chair is moved out of the way
			// instead, and the visitor is held back only when the chair itself is stopped.
			Comp->SetCollisionResponseToChannel(ECC_Pawn, ECR_Overlap);
			Chairs.Add(Chair);
		}
		else
		{
			const FBoxSphereBounds MeshBounds = Comp->GetStaticMesh()->GetBounds();
			const FVector Scale = Actor->GetActorScale3D();
			FPickup Item;
			Item.Actor = Actor;
			Item.LocalCenter = MeshBounds.Origin * Scale;
			Item.LocalExtent = (MeshBounds.BoxExtent * Scale).GetAbs();
			Item.BottomOffset = Location.Z - (Origin.Z - Extent.Z);
			Pickups.Add(Item);
		}
	}
}

void UWurkitInteractSubsystem::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);

	UWorld* World = GetWorld();
	APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
	APawn* Pawn = PC ? PC->GetPawn() : nullptr;
	if (Pawn == nullptr)
	{
		return;
	}

	ReadKeys(*PC);
	UpdateChairs(DeltaTime, *Pawn);
	UpdateHand(DeltaTime, *PC, *Pawn);
}

void UWurkitInteractSubsystem::ReadKeys(APlayerController& PC)
{
	if (PC.WasInputKeyJustPressed(EKeys::F) || PC.WasInputKeyJustPressed(EKeys::LeftMouseButton))
	{
		bUsePressed = true;
	}
	if (PC.WasInputKeyJustPressed(EKeys::X) || PC.WasInputKeyJustPressed(EKeys::RightMouseButton))
	{
		bPutBackPressed = true;
	}
	if (PC.WasInputKeyJustPressed(EKeys::R))
	{
		bTurnPressed = true;
	}
}

void UWurkitInteractSubsystem::PressUse() { bUsePressed = true; }
void UWurkitInteractSubsystem::PressPutBack() { bPutBackPressed = true; }
void UWurkitInteractSubsystem::PressTurn() { bTurnPressed = true; }

// ---------------------------------------------------------------- chairs

FVector UWurkitInteractSubsystem::ChairCenter(const FChair& Chair) const
{
	const AActor* Actor = Chair.Actor.Get();
	return Actor->GetActorLocation() + Actor->GetActorRotation().RotateVector(Chair.LocalCenter);
}

float UWurkitInteractSubsystem::ChairSweep(const FChair& Chair, const FVector& Center, const FVector& Move, bool bIgnoreChairs, const APawn* Pawn) const
{
	const float MoveSize = Move.Size();
	if (MoveSize < KINDA_SMALL_NUMBER)
	{
		return 0.f;
	}

	const float HalfHeight = FMath::Max((Chair.BandTop - Chair.BandBottom - ChairLift) * 0.5f, 5.f);
	const float Radius = FMath::Min(Chair.SweepRadius, HalfHeight);
	const FVector Start(Center.X, Center.Y, Chair.BandBottom + ChairLift + HalfHeight);

	FCollisionQueryParams Params(SCENE_QUERY_STAT(WurkitChairSweep), false, Chair.Actor.Get());
	Params.AddIgnoredActor(Pawn);
	FCollisionObjectQueryParams Objects;
	Objects.AddObjectTypesToQuery(ECC_WorldStatic);
	Objects.AddObjectTypesToQuery(ECC_WorldDynamic);

	TArray<FHitResult> Hits;
	GetWorld()->SweepMultiByObjectType(Hits, Start, Start + Move, FQuat::Identity, Objects,
		FCollisionShape::MakeCapsule(Radius, HalfHeight), Params);

	float Allowed = 1.f;
	for (const FHitResult& Hit : Hits)
	{
		const AActor* Other = Hit.GetActor();
		if (Other == nullptr || Other->ActorHasTag(PickupTag) || (bIgnoreChairs && Other->ActorHasTag(ChairTag)))
		{
			continue;
		}
		if (Hit.bStartPenetrating)
		{
			// Already touching (a chair tucked under a desk): it may slide along or away, not further in.
			if (FVector::DotProduct(Move, Hit.Normal) < -0.1f * MoveSize)
			{
				return 0.f;
			}
			continue;
		}
		Allowed = FMath::Min(Allowed, Hit.Time);
	}

	// Stop half a centimetre short of whatever it would touch.
	return FMath::Max(0.f, Allowed - 0.5f / MoveSize);
}

void UWurkitInteractSubsystem::UpdateChairs(float DeltaTime, APawn& Pawn)
{
	float PawnRadius = 0.f, PawnHalfHeight = 0.f;
	Pawn.GetSimpleCollisionCylinder(PawnRadius, PawnHalfHeight);
	const FVector PawnAt = Pawn.GetActorLocation();
	const FVector PawnVelocity = Pawn.GetVelocity();
	const FVector2D PawnDir = FVector2D(PawnVelocity.X, PawnVelocity.Y).GetSafeNormal();

	for (FChair& Chair : Chairs)
	{
		AActor* Actor = Chair.Actor.Get();
		if (Actor == nullptr)
		{
			continue;
		}

		const FVector Center = ChairCenter(Chair);
		const bool bSameHeight = PawnAt.Z - PawnHalfHeight < Chair.BandTop && PawnAt.Z + PawnHalfHeight > Chair.BandBottom;
		const FVector2D Away(Center.X - PawnAt.X, Center.Y - PawnAt.Y);
		const float Gap = Away.Size();
		const float Need = Chair.Radius + PawnRadius;

		if (bSameHeight && Gap < Need)
		{
			// Push the chair straight away from the visitor by the overlap.
			const FVector2D Dir = Gap > 1.f ? Away / Gap : (PawnDir.IsNearlyZero() ? FVector2D(1.f, 0.f) : PawnDir);
			FVector Move(Dir * (Need - Gap), 0.f);

			// Never further than MaxChairTravel from home.
			const FVector HomeCenter = Chair.HomeLocation + Chair.HomeRotation.RotateVector(Chair.LocalCenter);
			FVector2D Next(Center.X + Move.X - HomeCenter.X, Center.Y + Move.Y - HomeCenter.Y);
			if (Next.Size() > MaxChairTravel)
			{
				Next = Next.GetSafeNormal() * MaxChairTravel;
				Move = FVector(HomeCenter.X + Next.X - Center.X, HomeCenter.Y + Next.Y - Center.Y, 0.f);
			}

			const float Fraction = ChairSweep(Chair, Center, Move, false, &Pawn);
			const FVector Applied = Move * Fraction;

			// A push that lands off-centre turns the chair a little. Yaw only: it can't tip.
			const float OffCentre = Dir.X * PawnDir.Y - Dir.Y * PawnDir.X;
			const float Turn = FMath::Clamp(-TurnPerCm * OffCentre * Applied.Size(), -MaxTurnPerTick, MaxTurnPerTick);
			FRotator Rotation = Actor->GetActorRotation();
			Rotation.Yaw += Turn;

			Actor->SetActorLocationAndRotation(Actor->GetActorLocation() + Applied, Rotation, false, nullptr, ETeleportType::TeleportPhysics);

			if (Fraction < 0.999f)
			{
				// The chair is stopped by a wall or desk, so the visitor stops too.
				const FVector NewCenter = ChairCenter(Chair);
				const FVector2D Hold = FVector2D(NewCenter.X, NewCenter.Y) - Dir * Need;
				Pawn.SetActorLocation(FVector(Hold.X, Hold.Y, PawnAt.Z), true);
			}

			Chair.bAway = true;
			Chair.IdleSeconds = 0.f;
			continue;
		}

		if (!Chair.bAway)
		{
			continue;
		}

		// Head home once the visitor has left it alone for a few seconds.
		if (bSameHeight && Gap < Need + LeaveDistance)
		{
			Chair.IdleSeconds = 0.f;
			continue;
		}
		Chair.IdleSeconds += DeltaTime;
		if (Chair.IdleSeconds < ReturnDelay)
		{
			continue;
		}

		const FVector HomeCenter = Chair.HomeLocation + Chair.HomeRotation.RotateVector(Chair.LocalCenter);
		const FVector ToHome(HomeCenter.X - Center.X, HomeCenter.Y - Center.Y, 0.f);
		const float Distance = ToHome.Size();
		FRotator Rotation = Actor->GetActorRotation();
		const float YawLeft = FMath::Abs(FRotator::NormalizeAxis(Chair.HomeRotation.Yaw - Rotation.Yaw));

		if (Distance < 0.5f && YawLeft < 0.5f)
		{
			Actor->SetActorLocationAndRotation(Chair.HomeLocation, Chair.HomeRotation, false, nullptr, ETeleportType::TeleportPhysics);
			Chair.bAway = false;
			continue;
		}

		const FVector Step = Distance > KINDA_SMALL_NUMBER ? ToHome * (FMath::Min(Distance, ReturnSpeed * DeltaTime) / Distance) : FVector::ZeroVector;
		const float Fraction = Step.IsNearlyZero() ? 1.f : ChairSweep(Chair, Center, Step, true, &Pawn);
		Rotation.Yaw = FMath::FixedTurn(Rotation.Yaw, Chair.HomeRotation.Yaw, ReturnTurnSpeed * DeltaTime);
		Actor->SetActorLocationAndRotation(Actor->GetActorLocation() + Step * Fraction, Rotation, false, nullptr, ETeleportType::TeleportPhysics);
	}
}

// ---------------------------------------------------------------- small items

FBox UWurkitInteractSubsystem::ItemBoxAt(int32 Index, const FTransform& At) const
{
	const FPickup& Item = Pickups[Index];
	const FBox Local(Item.LocalCenter - Item.LocalExtent, Item.LocalCenter + Item.LocalExtent);
	return Local.TransformBy(FTransform(At.GetRotation(), At.GetLocation()));
}

bool UWurkitInteractSubsystem::SomethingRestsOn(int32 Index) const
{
	const AActor* Actor = Pickups[Index].Actor.Get();
	if (Actor == nullptr)
	{
		return false;
	}
	const FBox Box = ItemBoxAt(Index, Actor->GetActorTransform());
	for (int32 Other = 0; Other < Pickups.Num(); ++Other)
	{
		const AActor* OtherActor = Pickups[Other].Actor.Get();
		if (Other == Index || OtherActor == nullptr)
		{
			continue;
		}
		const FBox OtherBox = ItemBoxAt(Other, OtherActor->GetActorTransform());
		const bool bOnTop = OtherBox.Min.Z > Box.Max.Z - 2.f && OtherBox.Min.Z < Box.Max.Z + 3.f;
		const bool bOver = OtherBox.Min.X < Box.Max.X && OtherBox.Max.X > Box.Min.X && OtherBox.Min.Y < Box.Max.Y && OtherBox.Max.Y > Box.Min.Y;
		if (bOnTop && bOver)
		{
			return true;
		}
	}
	return false;
}

int32 UWurkitInteractSubsystem::FindFocus(const FVector& Eye, const FVector& Forward, const APawn* Pawn) const
{
	struct FCandidate { int32 Index; float Score; float Distance; };
	TArray<FCandidate> Candidates;

	for (int32 Index = 0; Index < Pickups.Num(); ++Index)
	{
		const AActor* Actor = Pickups[Index].Actor.Get();
		if (Actor == nullptr)
		{
			continue;
		}
		const FVector Center = Actor->GetActorLocation() + Actor->GetActorRotation().RotateVector(Pickups[Index].LocalCenter);
		const FVector ToItem = Center - Eye;
		const float Distance = ToItem.Size();
		if (Distance > Reach || Distance < 1.f)
		{
			continue;
		}
		// Accept a look that lands on the item, with a few degrees of slack.
		const float Size = Pickups[Index].LocalExtent.GetMax();
		const float Allowed = FMath::Atan(Size / Distance) + FMath::DegreesToRadians(3.f);
		const float Cos = FVector::DotProduct(ToItem / Distance, Forward);
		if (Cos < FMath::Cos(Allowed))
		{
			continue;
		}
		Candidates.Add({ Index, Cos, Distance });
	}

	Candidates.Sort([](const FCandidate& A, const FCandidate& B) { return A.Score > B.Score; });

	for (int32 Try = 0; Try < FMath::Min(Candidates.Num(), 4); ++Try)
	{
		const FCandidate& C = Candidates[Try];
		const AActor* Actor = Pickups[C.Index].Actor.Get();
		const FVector Center = Actor->GetActorLocation() + Actor->GetActorRotation().RotateVector(Pickups[C.Index].LocalCenter);

		FCollisionQueryParams Params(SCENE_QUERY_STAT(WurkitFocus), true, Pawn);
		Params.AddIgnoredActor(Actor);
		if (Ghost.IsValid())
		{
			Params.AddIgnoredActor(Ghost.Get());
		}
		FHitResult Hit;
		const bool bBlocked = GetWorld()->LineTraceSingleByChannel(Hit, Eye, Center, ECC_Visibility, Params)
			&& Hit.Distance < C.Distance - Pickups[C.Index].LocalExtent.GetMax();
		if (!bBlocked)
		{
			return C.Index;
		}
	}
	return INDEX_NONE;
}

bool UWurkitInteractSubsystem::FindPlacement(const FVector& Eye, const FVector& Forward, const APawn* Pawn, FTransform& Out) const
{
	const AActor* Item = Pickups[Held].Actor.Get();
	if (Item == nullptr)
	{
		return false;
	}

	FCollisionQueryParams Params(SCENE_QUERY_STAT(WurkitPlace), true, Pawn);
	Params.AddIgnoredActor(Item);
	if (Ghost.IsValid())
	{
		Params.AddIgnoredActor(Ghost.Get());
	}

	FHitResult Hit;
	if (!GetWorld()->LineTraceSingleByChannel(Hit, Eye, Eye + Forward * PlaceReach, ECC_Visibility, Params))
	{
		return false;
	}
	const AActor* Surface = Hit.GetActor();
	if (Surface == nullptr || Surface->ActorHasTag(ChairTag) || Surface->ActorHasTag(PickupTag) || Hit.ImpactNormal.Z < MinFlatNormalZ)
	{
		return false;
	}

	// A desk or shelf stands above something; a floor or rug doesn't.
	FCollisionQueryParams Below = Params;
	Below.AddIgnoredActor(Surface);
	FHitResult Under;
	const FVector From = Hit.ImpactPoint - FVector(0.f, 0.f, 1.f);
	if (!GetWorld()->LineTraceSingleByChannel(Under, From, From - FVector(0.f, 0.f, MaxDropBelow), ECC_Visibility, Below)
		|| Under.Distance < MinDropBelow)
	{
		return false;
	}

	FRotator Rotation = Item->GetActorRotation();
	Rotation.Yaw = Forward.Rotation().Yaw + HeldYawOffset;
	const FVector CenterOffset = Rotation.RotateVector(Pickups[Held].LocalCenter);
	const FVector Location(Hit.ImpactPoint.X - CenterOffset.X, Hit.ImpactPoint.Y - CenterOffset.Y, Hit.ImpactPoint.Z + Pickups[Held].BottomOffset + 0.2f);

	Out = FTransform(Rotation, Location, Item->GetActorScale3D());
	return IsSpotClear(Held, Out, Pawn);
}

bool UWurkitInteractSubsystem::IsSpotClear(int32 Index, const FTransform& At, const APawn* Pawn) const
{
	const FPickup& Item = Pickups[Index];
	const FBox Box = ItemBoxAt(Index, At);

	// Not into another small item.
	const FBox Shrunk = Box.ExpandBy(-0.5f);
	for (int32 Other = 0; Other < Pickups.Num(); ++Other)
	{
		const AActor* OtherActor = Pickups[Other].Actor.Get();
		if (Other == Index || OtherActor == nullptr)
		{
			continue;
		}
		if (Shrunk.Intersect(ItemBoxAt(Other, OtherActor->GetActorTransform())))
		{
			return false;
		}
	}

	// Not into a wall, the shelf above, a monitor or anything else, just above the surface.
	const FVector Extent(Item.LocalExtent.X * 0.85f, Item.LocalExtent.Y * 0.85f, FMath::Max(Item.LocalExtent.Z * 0.85f - 1.f, 0.5f));
	const FVector Center = At.GetLocation() + At.GetRotation().RotateVector(Item.LocalCenter) + FVector(0.f, 0.f, 2.5f);
	FCollisionQueryParams Params(SCENE_QUERY_STAT(WurkitClear), true, Pawn);
	Params.AddIgnoredActor(Item.Actor.Get());
	if (Ghost.IsValid())
	{
		Params.AddIgnoredActor(Ghost.Get());
	}
	FCollisionObjectQueryParams Objects;
	Objects.AddObjectTypesToQuery(ECC_WorldStatic);
	Objects.AddObjectTypesToQuery(ECC_WorldDynamic);
	return !GetWorld()->OverlapAnyTestByObjectType(Center, At.GetRotation(), Objects, FCollisionShape::MakeBox(Extent), Params);
}

void UWurkitInteractSubsystem::UpdateHand(float DeltaTime, APlayerController& PC, APawn& Pawn)
{
	FVector Eye;
	FRotator View;
	PC.GetPlayerViewPoint(Eye, View);
	const FVector Forward = View.Vector();

	const bool bUse = bUsePressed;
	const bool bPutBack = bPutBackPressed;
	const bool bTurn = bTurnPressed;
	bUsePressed = bPutBackPressed = bTurnPressed = false;
	NoSpotHintSeconds = FMath::Max(0.f, NoSpotHintSeconds - DeltaTime);

	if (Held != INDEX_NONE && !Pickups[Held].Actor.IsValid())
	{
		Held = INDEX_NONE;
		Hand = EHand::Empty;
		HideGhost();
	}

	switch (Hand)
	{
	case EHand::Empty:
	{
		Focus = FindFocus(Eye, Forward, &Pawn);
		if (Focus == INDEX_NONE)
		{
			ShowHint(FText::GetEmpty());
			break;
		}
		if (SomethingRestsOn(Focus))
		{
			ShowHint(LOCTEXT("Blocked", "Something is sitting on that"));
			break;
		}
		ShowHint(LOCTEXT("PickUp", "F  Pick up"));
		if (bUse)
		{
			AStaticMeshActor* Item = Pickups[Focus].Actor.Get();
			Held = Focus;
			Hand = EHand::Holding;
			PickedFrom = Item->GetActorTransform();
			HeldYawOffset = FRotator::NormalizeAxis(Item->GetActorRotation().Yaw - View.Yaw);
			Item->SetActorEnableCollision(false);
			EnsureGhost(Held);
		}
		break;
	}

	case EHand::Holding:
	{
		AStaticMeshActor* Item = Pickups[Held].Actor.Get();
		if (bTurn)
		{
			HeldYawOffset = FRotator::NormalizeAxis(HeldYawOffset + TurnStep);
		}

		// Carried upright in front of the visitor, a little below eye level.
		FRotator Rotation = PickedFrom.Rotator();
		Rotation.Yaw = View.Yaw + HeldYawOffset;
		const FVector HoldCenter = Eye + Forward * HoldForward - FVector(0.f, 0.f, HoldDown);
		const FVector Target = HoldCenter - Rotation.RotateVector(Pickups[Held].LocalCenter);
		const FVector NewLocation = FMath::VInterpTo(Item->GetActorLocation(), Target, DeltaTime, 16.f);
		const FRotator NewRotation = FMath::RInterpTo(Item->GetActorRotation(), Rotation, DeltaTime, 14.f);
		Item->SetActorLocationAndRotation(NewLocation, NewRotation, false, nullptr, ETeleportType::TeleportPhysics);

		bGhostValid = FindPlacement(Eye, Forward, &Pawn, GhostTransform);
		if (AStaticMeshActor* GhostActor = Ghost.Get())
		{
			GhostActor->SetActorHiddenInGame(!bGhostValid);
			if (bGhostValid)
			{
				GhostActor->SetActorTransform(GhostTransform, false, nullptr, ETeleportType::TeleportPhysics);
			}
		}

		if (bPutBack)
		{
			BeginSettle(PickedFrom);
		}
		else if (bUse && bGhostValid)
		{
			BeginSettle(GhostTransform);
		}
		else if (bUse)
		{
			NoSpotHintSeconds = 2.f;
		}

		if (Hand == EHand::Holding)
		{
			if (NoSpotHintSeconds > 0.f && !bGhostValid)
			{
				ShowHint(LOCTEXT("NoSpot", "Look at a clear spot on a desk or shelf    X  Put it back"));
			}
			else if (bGhostValid)
			{
				ShowHint(LOCTEXT("SetDown", "F  Set it down    R  Turn    X  Put it back"));
			}
			else
			{
				ShowHint(LOCTEXT("Carrying", "Look at a desk or shelf to set it down    R  Turn    X  Put it back"));
			}
		}
		break;
	}

	case EHand::Settling:
	{
		AStaticMeshActor* Item = Pickups[Held].Actor.Get();
		SettleAlpha = FMath::Min(1.f, SettleAlpha + DeltaTime / SettleSeconds);
		const float Eased = FMath::SmoothStep(0.f, 1.f, SettleAlpha);
		FTransform Now;
		Now.Blend(SettleFrom, SettleTo, Eased);
		Item->SetActorTransform(Now, false, nullptr, ETeleportType::TeleportPhysics);
		if (SettleAlpha >= 1.f)
		{
			Item->SetActorTransform(SettleTo, false, nullptr, ETeleportType::TeleportPhysics);
			Item->SetActorEnableCollision(true);
			Held = INDEX_NONE;
			Hand = EHand::Empty;
		}
		ShowHint(FText::GetEmpty());
		break;
	}
	}
}

void UWurkitInteractSubsystem::BeginSettle(const FTransform& To)
{
	AStaticMeshActor* Item = Pickups[Held].Actor.Get();
	SettleFrom = Item->GetActorTransform();
	SettleTo = To;
	SettleAlpha = 0.f;
	Hand = EHand::Settling;
	bGhostValid = false;
	HideGhost();
}

void UWurkitInteractSubsystem::EnsureGhost(int32 Index)
{
	if (GhostMaterial == nullptr)
	{
		return;
	}
	UWorld* World = GetWorld();
	AStaticMeshActor* GhostActor = Ghost.Get();
	if (GhostActor == nullptr)
	{
		FActorSpawnParameters Spawn;
		Spawn.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		Spawn.ObjectFlags |= RF_Transient;
		GhostActor = World->SpawnActor<AStaticMeshActor>(AStaticMeshActor::StaticClass(), FTransform::Identity, Spawn);
		if (GhostActor == nullptr)
		{
			return;
		}
		GhostActor->SetMobility(EComponentMobility::Movable);
		GhostActor->SetActorEnableCollision(false);
		UStaticMeshComponent* Comp = GhostActor->GetStaticMeshComponent();
		Comp->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Comp->SetCastShadow(false);
		Ghost = GhostActor;
	}

	const AStaticMeshActor* Item = Pickups[Index].Actor.Get();
	UStaticMeshComponent* Comp = GhostActor->GetStaticMeshComponent();
	Comp->SetStaticMesh(Item->GetStaticMeshComponent()->GetStaticMesh());
	for (int32 Slot = 0; Slot < Comp->GetNumMaterials(); ++Slot)
	{
		Comp->SetMaterial(Slot, GhostMaterial);
	}
	GhostActor->SetActorScale3D(Item->GetActorScale3D());
	GhostActor->SetActorHiddenInGame(true);
}

void UWurkitInteractSubsystem::HideGhost()
{
	if (AStaticMeshActor* GhostActor = Ghost.Get())
	{
		GhostActor->SetActorHiddenInGame(true);
	}
}

// ---------------------------------------------------------------- hint line

void UWurkitInteractSubsystem::AddHintWidget()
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
}

void UWurkitInteractSubsystem::RemoveHintWidget()
{
	if (!HintWidget.IsValid())
	{
		return;
	}
	UWorld* World = GetWorld();
	if (UGameViewportClient* Viewport = World ? World->GetGameViewport() : nullptr)
	{
		Viewport->RemoveViewportWidgetContent(HintWidget.ToSharedRef());
	}
	HintWidget.Reset();
	HintText.Reset();
}

void UWurkitInteractSubsystem::ShowHint(const FText& Text)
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

#undef LOCTEXT_NAMESPACE
