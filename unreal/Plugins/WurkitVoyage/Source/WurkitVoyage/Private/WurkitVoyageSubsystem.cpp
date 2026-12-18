#include "WurkitVoyageSubsystem.h"

#include "Components/PrimitiveComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/EngineTypes.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/Character.h"
#include "Stats/Stats.h"

namespace Voyage
{
	// 1 knot = 1852 m/h = 51.4444 cm/s. 20 knots ~= 1028.9 cm/s.
	constexpr float CmPerSecondPerKnot = 51.4444f;
	constexpr float DefaultKnots = 20.f;
	constexpr float DefaultDwellSeconds = 120.f;
	constexpr float SlowRadiusCm = 30000.f;   // ease off within 300 m of the berth
	constexpr float MinSpeedFactor = 0.05f;
	constexpr float TurnRateDeg = 6.f;        // ships swing slowly
	constexpr float BerthMatchCm = 25000.f;   // route end to berth
	constexpr float BoardRefreshSeconds = 0.5f;
	constexpr float ArriveShowSeconds = 60.f; // boards show the arrival a minute out
	constexpr float StowPitchDeg = -55.f;     // ship-attached gangway plank, local Y
}

void UWurkitVoyageSubsystem::OnWorldBeginPlay(UWorld& InWorld)
{
	Super::OnWorldBeginPlay(InWorld);
	FindActors(InWorld);

	const float Now = InWorld.GetTimeSeconds();
	for (FShip& Ship : Ships)
	{
		if (!Ship.Actor.IsValid() || Ship.RouteLen < 1.f)
		{
			continue;
		}
		PinLoaded(Ship.Actor.Get());
		// Start docked at whichever end the ship was built at; it leaves on the timetable.
		const FVector At = Ship.Actor->GetActorLocation();
		const float ToA = FVector::Dist2D(At, Ship.Points[0]);
		const float ToB = FVector::Dist2D(At, Ship.Points.Last());
		if (ToB < ToA)
		{
			Ship.DistanceAlong = Ship.RouteLen;
			Ship.Direction = -1;
		}
		else
		{
			Ship.DistanceAlong = 0.f;
			Ship.Direction = +1;
		}
		Ship.State = ESailState::Docked;
		Ship.DepartAt = Now + Ship.DwellSeconds;
		FVector Pos, Dir;
		Locate(Ship, Ship.DistanceAlong, Pos, Dir);
		Ship.DockYaw = FMath::RadiansToDegrees(FMath::Atan2(Dir.Y, Dir.X));
		Ship.Actor->SetActorLocationAndRotation(Pos, FRotator(0.f, Ship.DockYaw, 0.f),
			false, nullptr, ETeleportType::TeleportPhysics);
	}

	UpdateBoards(0.f, Now);
}

void UWurkitVoyageSubsystem::Deinitialize()
{
	Ships.Reset();
	Gangways.Reset();
	Boards.Reset();
	Berths.Reset();
	Super::Deinitialize();
}

bool UWurkitVoyageSubsystem::DoesSupportWorldType(const EWorldType::Type WorldType) const
{
	return WorldType == EWorldType::Game || WorldType == EWorldType::PIE;
}

bool UWurkitVoyageSubsystem::IsTickable() const
{
	return Ships.Num() > 0 || Gangways.Num() > 0 || Boards.Num() > 0;
}

TStatId UWurkitVoyageSubsystem::GetStatId() const
{
	RETURN_QUICK_DECLARE_CYCLE_STAT(UWurkitVoyageSubsystem, STATGROUP_Tickables);
}

void UWurkitVoyageSubsystem::Tick(float DeltaTime)
{
	UWorld* World = GetWorld();
	if (!World || DeltaTime <= 0.f)
	{
		return;
	}
	const float Now = World->GetTimeSeconds();
	for (FShip& Ship : Ships)
	{
		UpdateShip(Ship, DeltaTime, Now);
	}
	UpdateGangways(DeltaTime);
	UpdateBoards(DeltaTime, Now);
}

FString UWurkitVoyageSubsystem::GetShipStatus(int32 ShipIndex) const
{
	if (!Ships.IsValidIndex(ShipIndex) || !Ships[ShipIndex].Actor.IsValid())
	{
		return TEXT("No ship");
	}
	const UWorld* World = GetWorld();
	const float Now = World ? World->GetTimeSeconds() : 0.f;
	return ShipStatusText(Ships[ShipIndex], Now).Replace(TEXT("\n"), TEXT(" / "));
}

bool UWurkitVoyageSubsystem::HasTag(const AActor* Actor, const FString& Tag)
{
	if (!Actor)
	{
		return false;
	}
	const FName Want(*Tag);
	return Actor->Tags.Contains(Want);
}

bool UWurkitVoyageSubsystem::TagValue(const AActor* Actor, const FString& Prefix, FString& OutValue)
{
	if (!Actor)
	{
		return false;
	}
	for (const FName& Tag : Actor->Tags)
	{
		const FString S = Tag.ToString();
		if (S.StartsWith(Prefix))
		{
			OutValue = S.RightChop(Prefix.Len());
			return true;
		}
	}
	return false;
}

int32 UWurkitVoyageSubsystem::RouteOrder(const AActor* Actor)
{
	FString V;
	if (TagValue(Actor, TEXT("i:"), V))
	{
		return FCString::Atoi(*V);
	}
	return MAX_int32;
}

void UWurkitVoyageSubsystem::FindActors(UWorld& World)
{
	TArray<AActor*> ShipActors;
	TArray<AActor*> PointActors;
	TArray<AActor*> BoardActors;
	Berths.Reset();

	for (TActorIterator<AActor> It(&World); It; ++It)
	{
		AActor* A = *It;
		if (!IsValid(A))
		{
			continue;
		}
		if (HasTag(A, TEXT("WurkShip")))
		{
			ShipActors.Add(A);
		}
		else if (HasTag(A, TEXT("WurkShipRoute")))
		{
			PointActors.Add(A);
		}
		else if (HasTag(A, TEXT("WurkShipBerth")))
		{
			Berths.Add(A);
		}
		else if (HasTag(A, TEXT("WurkShipBoard")))
		{
			BoardActors.Add(A);
		}
		else if (HasTag(A, TEXT("WurkGangway")))
		{
			FGangway G;
			G.Actor = A;
			if (USceneComponent* Root = A->GetRootComponent())
			{
				G.Home = Root->GetRelativeTransform();
			}
			Gangways.Add(G);
		}
	}

	for (AActor* ShipActor : ShipActors)
	{
		FShip Ship;
		Ship.Actor = ShipActor;
		TagValue(ShipActor, TEXT("route:"), Ship.RouteName);

		FString V;
		float Knots = Voyage::DefaultKnots;
		if (TagValue(ShipActor, TEXT("speed:"), V))
		{
			Knots = FMath::Max(1.f, FCString::Atof(*V));
		}
		Ship.CruiseSpeed = Knots * Voyage::CmPerSecondPerKnot;
		if (TagValue(ShipActor, TEXT("dwell:"), V))
		{
			Ship.DwellSeconds = FMath::Max(10.f, FCString::Atof(*V));
		}

		TArray<AActor*> Mine;
		for (AActor* P : PointActors)
		{
			FString PR;
			TagValue(P, TEXT("route:"), PR);
			if (!Ship.RouteName.IsEmpty())
			{
				if (PR == Ship.RouteName)
				{
					Mine.Add(P);
				}
			}
			else if (PR.IsEmpty())
			{
				Mine.Add(P);
			}
		}
		if (Mine.Num() == 0)
		{
			Mine = PointActors; // one shared voyage: every ship sails the whole route
		}
		BuildRoute(Ship, Mine);

		// Berths at each end: nearest berth on this route (or any) within range.
		for (AActor* B : Berths)
		{
			FString BR;
			TagValue(B, TEXT("route:"), BR);
			if (!Ship.RouteName.IsEmpty() && !BR.IsEmpty() && BR != Ship.RouteName)
			{
				continue;
			}
			const float DA = Ship.Points.Num() > 0 ? FVector::Dist(B->GetActorLocation(), Ship.Points[0]) : FLT_MAX;
			const float DB = Ship.Points.Num() > 0 ? FVector::Dist(B->GetActorLocation(), Ship.Points.Last()) : FLT_MAX;
			FString BName;
			if (!TagValue(B, TEXT("name:"), BName))
			{
				BName = B->GetActorLabel();
			}
			if (DA < Voyage::BerthMatchCm && (DA <= DB || !Ship.EndA.Actor.IsValid()))
			{
				if (!Ship.EndA.Actor.IsValid() || DA < FVector::Dist(Ship.EndA.Actor->GetActorLocation(), Ship.Points[0]))
				{
					Ship.EndA.Actor = B;
					Ship.EndA.Name = BName;
				}
			}
			if (DB < Voyage::BerthMatchCm && (DB < DA || !Ship.EndB.Actor.IsValid()))
			{
				if (!Ship.EndB.Actor.IsValid() || DB < FVector::Dist(Ship.EndB.Actor->GetActorLocation(), Ship.Points.Last()))
				{
					Ship.EndB.Actor = B;
					Ship.EndB.Name = BName;
				}
			}
		}
		if (Ship.EndA.Name.IsEmpty())
		{
			Ship.EndA.Name = TEXT("Terminal");
		}
		if (Ship.EndB.Name.IsEmpty())
		{
			Ship.EndB.Name = TEXT("Island Pier");
		}

		// Carry radius: everything attached to the ship, plus a margin.
		TArray<AActor*> Attached;
		ShipActor->GetAttachedActors(Attached, true, true);
		float R = 3000.f;
		for (const AActor* A : Attached)
		{
			if (IsValid(A))
			{
				R = FMath::Max(R, FVector::Dist2D(ShipActor->GetActorLocation(), A->GetActorLocation()));
			}
		}
		Ship.Radius = R + 1500.f;

		Ships.Add(MoveTemp(Ship));
	}

	// Gangway owners: ship-attached gangways belong to that ship; shore ones watch a berth.
	for (FGangway& G : Gangways)
	{
		if (!G.Actor.IsValid())
		{
			continue;
		}
		AActor* GA = G.Actor.Get();
		for (int32 i = 0; i < Ships.Num(); ++i)
		{
			if (Ships[i].Actor.IsValid() && ActorInShipHierarchy(GA, Ships[i].Actor.Get()))
			{
				G.ShipIndex = i;
				break;
			}
		}
		if (G.ShipIndex == INDEX_NONE)
		{
			float Best = FLT_MAX;
			for (TWeakObjectPtr<AActor> B : Berths)
			{
				if (B.IsValid())
				{
					const float D = FVector::Dist(GA->GetActorLocation(), B->GetActorLocation());
					if (D < Best)
					{
						Best = D;
						G.Berth = B;
					}
				}
			}
		}
	}

	for (AActor* BA : BoardActors)
	{
		FBoard Board;
		Board.Actor = BA;
		TagValue(BA, TEXT("route:"), Board.RouteName);
		TArray<UTextRenderComponent*> Found;
		BA->GetComponents(Found);
		for (UTextRenderComponent* T : Found)
		{
			if (IsValid(T))
			{
				Board.Lines.Add(T);
			}
		}
		Boards.Add(Board);
	}
}

void UWurkitVoyageSubsystem::BuildRoute(FShip& Ship, const TArray<AActor*>& Points)
{
	struct FWay { int32 Order; FVector Loc; };
	TArray<FWay> Ways;
	for (AActor* P : Points)
	{
		if (IsValid(P))
		{
			Ways.Add({ RouteOrder(P), P->GetActorLocation() });
		}
	}
	Ways.Sort([](const FWay& A, const FWay& B) { return A.Order < B.Order; });
	Ship.Points.Reset();
	Ship.CumLen.Reset();
	float L = 0.f;
	for (int32 i = 0; i < Ways.Num(); ++i)
	{
		if (i > 0)
		{
			L += FVector::Dist(Ways[i].Loc, Ways[i - 1].Loc);
		}
		Ship.Points.Add(Ways[i].Loc);
		Ship.CumLen.Add(L);
	}
	Ship.RouteLen = L;
}

void UWurkitVoyageSubsystem::PinLoaded(AActor* Ship) const
{
	if (!IsValid(Ship))
	{
		return;
	}
	// World Partition streams far actors out; the liner sails kilometres, so pin the
	// ship and everything attached to it (and riders are carried, never re-seated).
	Ship->SetIsSpatiallyLoaded(false);
	TArray<AActor*> Attached;
	Ship->GetAttachedActors(Attached, true, true);
	for (AActor* A : Attached)
	{
		if (IsValid(A))
		{
			A->SetIsSpatiallyLoaded(false);
		}
	}
}

void UWurkitVoyageSubsystem::Locate(const FShip& Ship, float Distance, FVector& OutPos, FVector& OutDir) const
{
	if (Ship.Points.Num() == 0)
	{
		OutPos = FVector::ZeroVector;
		OutDir = FVector::ForwardVector;
		return;
	}
	if (Ship.Points.Num() == 1 || Distance <= 0.f)
	{
		OutPos = Ship.Points[0];
		OutDir = Ship.Points.Num() > 1 ? (Ship.Points[1] - Ship.Points[0]).GetSafeNormal() : FVector::ForwardVector;
		return;
	}
	if (Distance >= Ship.RouteLen)
	{
		const int32 N = Ship.Points.Num();
		OutPos = Ship.Points[N - 1];
		OutDir = (Ship.Points[N - 1] - Ship.Points[N - 2]).GetSafeNormal();
		return;
	}
	int32 Seg = 0;
	while (Seg + 2 < Ship.Points.Num() && Ship.CumLen[Seg + 1] < Distance)
	{
		++Seg;
	}
	const float A = Ship.CumLen[Seg];
	const float B = Ship.CumLen[Seg + 1];
	const float T = (B > A) ? (Distance - A) / (B - A) : 0.f;
	OutPos = FMath::Lerp(Ship.Points[Seg], Ship.Points[Seg + 1], T);
	OutDir = (Ship.Points[Seg + 1] - Ship.Points[Seg]).GetSafeNormal();
}

void UWurkitVoyageSubsystem::UpdateShip(FShip& Ship, float DeltaTime, float Now)
{
	AActor* S = Ship.Actor.Get();
	if (!IsValid(S))
	{
		return;
	}
	if (Ship.Points.Num() < 2 || Ship.RouteLen < 1.f)
	{
		if (!Ship.bWarnedNoRoute)
		{
			Ship.bWarnedNoRoute = true;
			UE_LOG(LogTemp, Warning, TEXT("WurkitVoyage: ship %s has no WurkShipRoute points; it stays berthed."),
				*S->GetActorLabel());
		}
		return;
	}

	if (Ship.State == ESailState::Docked)
	{
		// Swing towards the departure heading while alongside, so the ship leaves bow-first.
		FVector Pos, Dir;
		Locate(Ship, Ship.DistanceAlong, Pos, Dir);
		if (Ship.DistanceAlong >= Ship.RouteLen)
		{
			// Heading back towards the first point: reverse of the final segment.
			Dir = -((Ship.Points.Last() - Ship.Points[Ship.Points.Num() - 2]).GetSafeNormal());
		}
		else if (Ship.DistanceAlong > 0.f)
		{
			Dir = (Ship.Points[1] - Ship.Points[0]).GetSafeNormal();
		}
		const float Want = FMath::RadiansToDegrees(FMath::Atan2(Dir.Y, Dir.X));
		float Delta = FRotator::NormalizeAxis(Want - Ship.DockYaw);
		const float Step = Voyage::TurnRateDeg * DeltaTime;
		Ship.DockYaw += FMath::Clamp(Delta, -Step, Step);
		S->SetActorLocationAndRotation(Pos, FRotator(0.f, Ship.DockYaw, 0.f),
			false, nullptr, ETeleportType::TeleportPhysics);
		if (Now >= Ship.DepartAt)
		{
			Ship.State = ESailState::Sailing;
		}
		return;
	}

	// Sailing.
	float DistToEnd = (Ship.Direction > 0) ? (Ship.RouteLen - Ship.DistanceAlong) : Ship.DistanceAlong;
	const float Speed = Ship.CruiseSpeed * FMath::Clamp(DistToEnd / Voyage::SlowRadiusCm,
		Voyage::MinSpeedFactor, 1.f);
	float Step = Speed * DeltaTime;

	const FVector PrevLoc = S->GetActorLocation();
	const float PrevYaw = S->GetActorRotation().Yaw;

	if (Step >= DistToEnd)
	{
		Ship.DistanceAlong = (Ship.Direction > 0) ? Ship.RouteLen : 0.f;
		Ship.State = ESailState::Docked;
		Ship.DepartAt = Now + Ship.DwellSeconds;
		Ship.Direction = -Ship.Direction;
		FVector Pos, Dir;
		Locate(Ship, Ship.DistanceAlong, Pos, Dir);
		Ship.DockYaw = FMath::RadiansToDegrees(FMath::Atan2(Dir.Y, Dir.X));
		S->SetActorLocationAndRotation(Pos, FRotator(0.f, Ship.DockYaw, 0.f),
			false, nullptr, ETeleportType::TeleportPhysics);
		CarryPassengers(Ship, PrevLoc, PrevYaw, Pos, Ship.DockYaw);
		return;
	}

	Ship.DistanceAlong += (Ship.Direction > 0) ? Step : -Step;
	FVector Pos, Dir;
	Locate(Ship, Ship.DistanceAlong, Pos, Dir);
	const float Want = FMath::RadiansToDegrees(FMath::Atan2(Dir.Y, Dir.X));
	float Delta = FRotator::NormalizeAxis(Want - PrevYaw);
	const float MaxTurn = Voyage::TurnRateDeg * DeltaTime;
	const float NewYaw = PrevYaw + FMath::Clamp(Delta, -MaxTurn, MaxTurn);
	S->SetActorLocationAndRotation(Pos, FRotator(0.f, NewYaw, 0.f),
		false, nullptr, ETeleportType::TeleportPhysics);
	CarryPassengers(Ship, PrevLoc, PrevYaw, Pos, NewYaw);
}

bool UWurkitVoyageSubsystem::ActorInShipHierarchy(const AActor* Actor, const AActor* ShipRoot) const
{
	for (const AActor* A = Actor; IsValid(A); A = A->GetAttachParentActor())
	{
		if (A == ShipRoot)
		{
			return true;
		}
	}
	return false;
}

bool UWurkitVoyageSubsystem::IsOnShip(const ACharacter* Character, const FShip& Ship) const
{
	const AActor* ShipRoot = Ship.Actor.Get();
	if (!IsValid(Character) || !IsValid(ShipRoot))
	{
		return false;
	}
	const FVector Feet = Character->GetActorLocation();
	if (FVector::Dist2D(Feet, ShipRoot->GetActorLocation()) > Ship.Radius)
	{
		return false;
	}
	if (const UPrimitiveComponent* Base = Character->GetMovementBase())
	{
		if (ActorInShipHierarchy(Base->GetOwner(), ShipRoot))
		{
			return true;
		}
	}
	// Feet just above a deck but the base hasn't registered yet: trace down.
	UWorld* World = GetWorld();
	if (!World)
	{
		return false;
	}
	FHitResult Hit;
	FCollisionQueryParams Params(NAME_None, false);
	Params.AddIgnoredActor(Character);
	const FVector From = Feet + FVector(0.f, 0.f, 50.f);
	const FVector To = Feet - FVector(0.f, 0.f, 250.f);
	if (World->LineTraceSingleByChannel(Hit, From, To, ECC_Visibility, Params))
	{
		if (ActorInShipHierarchy(Hit.GetActor(), ShipRoot))
		{
			return true;
		}
	}
	return false;
}

void UWurkitVoyageSubsystem::CarryPassengers(const FShip& Ship, const FVector& PrevLoc, float PrevYaw,
	const FVector& NewLoc, float NewYaw)
{
	const AActor* ShipRoot = Ship.Actor.Get();
	if (!IsValid(ShipRoot))
	{
		return;
	}
	const float DeltaYaw = FRotator::NormalizeAxis(NewYaw - PrevYaw);
	if (PrevLoc.Equals(NewLoc, 0.01f) && FMath::IsNearlyZero(DeltaYaw, 0.001f))
	{
		return;
	}
	UWorld* World = GetWorld();
	if (!World)
	{
		return;
	}
	for (TActorIterator<ACharacter> It(World); It; ++It)
	{
		ACharacter* C = *It;
		if (!IsValid(C) || !IsOnShip(C, Ship))
		{
			continue;
		}
		const FVector Old = C->GetActorLocation();
		FVector Offset = Old - PrevLoc;
		Offset = Offset.RotateAngleAxis(DeltaYaw, FVector::UpVector);
		const FVector Want = NewLoc + Offset;
		C->AddActorWorldOffset(Want - Old, false);
		if (!FMath::IsNearlyZero(DeltaYaw, 0.001f))
		{
			C->AddActorWorldRotation(FRotator(0.f, DeltaYaw, 0.f), false);
		}
	}
}

void UWurkitVoyageSubsystem::UpdateGangways(float DeltaTime)
{
	for (FGangway& G : Gangways)
	{
		AActor* A = G.Actor.Get();
		USceneComponent* Root = A ? A->GetRootComponent() : nullptr;
		if (!A || !Root)
		{
			continue;
		}
		bool bDeployed = true;
		if (G.ShipIndex != INDEX_NONE && Ships.IsValidIndex(G.ShipIndex))
		{
			const FShip& Ship = Ships[G.ShipIndex];
			bDeployed = !Ship.Actor.IsValid() || Ship.State == ESailState::Docked;
		}
		else if (G.Berth.IsValid())
		{
			// Shore-side bridge: deployed while any ship lies at its berth.
			bDeployed = false;
			for (const FShip& Ship : Ships)
			{
				const AActor* S = Ship.Actor.Get();
				const bool bAtThisBerth =
					(Ship.EndA.Actor == G.Berth && Ship.DistanceAlong <= 1.f) ||
					(Ship.EndB.Actor == G.Berth && Ship.DistanceAlong >= Ship.RouteLen - 1.f);
				if (IsValid(S) && bAtThisBerth && Ship.State == ESailState::Docked)
				{
					bDeployed = true;
					break;
				}
			}
		}
		const float Want = bDeployed ? 0.f : 1.f;
		G.PitchBlend = FMath::FInterpConstantTo(G.PitchBlend, Want, DeltaTime, 1.f / 1.5f);
		if (G.ShipIndex != INDEX_NONE)
		{
			const FTransform Local(FRotator(0.f, Voyage::StowPitchDeg * G.PitchBlend, 0.f));
			Root->SetRelativeTransform(G.Home * Local);
		}
	}
}

FString UWurkitVoyageSubsystem::ClockIn(const FDateTime& Base, float SecondsAhead)
{
	return (Base + FTimespan::FromSeconds(FMath::Max(0.f, SecondsAhead))).ToString(TEXT("%H:%M"));
}

FString UWurkitVoyageSubsystem::Countdown(float Seconds)
{
	const int32 S = FMath::Max(0, FMath::CeilToInt(Seconds));
	return FString::Printf(TEXT("%d:%02d"), S / 60, S % 60);
}

FString UWurkitVoyageSubsystem::ShipStatusText(const FShip& Ship, float Now) const
{
	const AActor* S = Ship.Actor.Get();
	const FString ShipName = IsValid(S) ? S->GetActorLabel() : TEXT("Ship");
	if (Ship.Points.Num() < 2 || Ship.RouteLen < 1.f)
	{
		return ShipName + TEXT("\nNo route");
	}
	const FDateTime Base = FDateTime::Now();
	if (Ship.State == ESailState::Docked)
	{
		const bool bAtA = Ship.DistanceAlong < Ship.RouteLen * 0.5f;
		const FString Dest = bAtA ? Ship.EndB.Name : Ship.EndA.Name;
		return FString::Printf(TEXT("%s to %s\nBOARDING dep %s (in %s)"),
			*ShipName, *Dest, *ClockIn(Base, Ship.DepartAt - Now), *Countdown(Ship.DepartAt - Now));
	}
	const bool bToB = Ship.Direction > 0;
	const FString Dest = bToB ? Ship.EndB.Name : Ship.EndA.Name;
	const float DistToEnd = bToB ? (Ship.RouteLen - Ship.DistanceAlong) : Ship.DistanceAlong;
	const float Eta = DistToEnd / FMath::Max(1.f, Ship.CruiseSpeed);
	if (Eta <= Voyage::ArriveShowSeconds)
	{
		return FString::Printf(TEXT("%s to %s\nARRIVING (in %s)"), *ShipName, *Dest, *Countdown(Eta));
	}
	return FString::Printf(TEXT("%s to %s\narr %s (in %s)"),
		*ShipName, *Dest, *ClockIn(Base, Eta), *Countdown(Eta));
}

void UWurkitVoyageSubsystem::UpdateBoards(float DeltaTime, float Now)
{
	BoardTimer -= DeltaTime;
	if (BoardTimer > 0.f)
	{
		return;
	}
	BoardTimer = Voyage::BoardRefreshSeconds;

	for (FBoard& Board : Boards)
	{
		if (!Board.Actor.IsValid())
		{
			continue;
		}
		TArray<const FShip*> Show;
		for (const FShip& Ship : Ships)
		{
			if (!Ship.Actor.IsValid())
			{
				continue;
			}
			if (!Board.RouteName.IsEmpty() && Ship.RouteName != Board.RouteName)
			{
				continue;
			}
			Show.Add(&Ship);
		}
		FString Text = TEXT("WURK VOYAGES");
		for (const FShip* Ship : Show)
		{
			Text += TEXT("\n") + ShipStatusText(*Ship, Now);
		}
		const FText Value = FText::FromString(Text);
		for (TWeakObjectPtr<UTextRenderComponent> T : Board.Lines)
		{
			if (T.IsValid())
			{
				T->SetText(Value);
			}
		}
	}
}
