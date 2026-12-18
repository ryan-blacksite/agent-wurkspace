#include "WurkitRideSubsystem.h"

#include "CollisionQueryParams.h"
#include "Components/SceneComponent.h"
#include "Engine/Engine.h"
#include "Engine/EngineTypes.h"
#include "Engine/World.h"
#include "EngineGlobals.h"
#include "EngineUtils.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

DEFINE_LOG_CATEGORY_STATIC(LogWurkitRides, Log, All);

namespace WurkitRides
{
	constexpr float Gravity = 980.f;       // cm/s^2 pulled along the path grade
	constexpr float DragTrack = 0.012f;    // proportional drag on dry track
	constexpr float DragSlide = 0.055f;    // water drag on slide types
	constexpr float Rolling = 18.f;        // constant drag, cm/s^2
	constexpr float LiftSpeed = 260.f;     // chain lift climb, cm/s
	constexpr float BrakeSpeed = 170.f;    // trim/end brake target, cm/s
	constexpr float BrakeDecel = 950.f;    // service brake, cm/s^2
	constexpr float MinCruise = 130.f;     // a designed ride never stalls below this
	constexpr float MaxTrack = 6000.f;     // ~215 km/h cap
	constexpr float MaxSlide = 2600.f;
	constexpr float LaunchMax = 6000.f;    // clamps wild launch:<km/h> tags
	constexpr float BoardDwell = 6.f;      // station stop, seconds
	constexpr float EndDwell = 6.f;        // terminus stop, seconds
	constexpr float TowerTopDwell = 2.2f;  // pause at the top (not a stop)
	constexpr float TowerBottomDwell = 6.f;
	constexpr float WheelRimSpeed = 150.f; // cabins' rim speed, cm/s
	constexpr float CableSpeed = 550.f;    // gondola loop speed, cm/s
	constexpr float ZipSpeed = 1500.f;     // steep open cable line, cm/s
	constexpr float BalloonSpeed = 280.f;  // drift speed, cm/s
	constexpr float TowerLiftSpeed = 320.f;
	constexpr float BoardReach = 500.f;    // legacy cabin boarding radius
}

bool UWurkitRideSubsystem::DoesSupportWorldType(const EWorldType::Type WorldType) const
{
	return WorldType == EWorldType::Game || WorldType == EWorldType::PIE;
}

TStatId UWurkitRideSubsystem::GetStatId() const
{
	RETURN_QUICK_DECLARE_CYCLE_STAT(UWurkitRideSubsystem, STATGROUP_Tickables);
}

bool UWurkitRideSubsystem::IsRiding() const
{
	return Sessions.Num() > 0;
}

FString UWurkitRideSubsystem::CurrentRideId() const
{
	if (Sessions.IsValidIndex(0) && Rides.IsValidIndex(Sessions[0].RideIdx))
	{
		return Rides[Sessions[0].RideIdx].Id;
	}
	return FString();
}

void UWurkitRideSubsystem::PressUse()
{
	bUiUse = true;
}

const TCHAR* UWurkitRideSubsystem::TypeTag(ERideType Type)
{
	switch (Type)
	{
	case ERideType::Wheel: return TEXT("wheel");
	case ERideType::Tower: return TEXT("tower");
	case ERideType::Cable: return TEXT("cable");
	case ERideType::Balloon: return TEXT("balloon");
	case ERideType::Track:
	default: return TEXT("track");
	}
}

bool UWurkitRideSubsystem::TagValue(const AActor* Actor, const TCHAR* Prefix, FString& Out)
{
	if (Actor == nullptr)
	{
		return false;
	}
	const int32 Len = FCString::Strlen(Prefix);
	for (const FName& Tag : Actor->Tags)
	{
		const FString S = Tag.ToString();
		if (S.StartsWith(Prefix))
		{
			Out = S.RightChop(Len);
			return true;
		}
	}
	return false;
}

bool UWurkitRideSubsystem::HasExactTag(const AActor* Actor, const TCHAR* Tag)
{
	return Actor != nullptr && Actor->ActorHasTag(FName(Tag));
}

void UWurkitRideSubsystem::OnWorldBeginPlay(UWorld& InWorld)
{
	Super::OnWorldBeginPlay(InWorld);
	FindRides(InWorld);

	int32 Counts[5] = { 0, 0, 0, 0, 0 };
	for (const FRide& Ride : Rides)
	{
		Counts[static_cast<int32>(Ride.Type)]++;
	}
	UE_LOG(LogWurkitRides, Log, TEXT("WurkitRides ready: %d rides (track %d, wheel %d, tower %d, cable %d, balloon %d)."),
		Rides.Num(), Counts[0], Counts[1], Counts[2], Counts[3], Counts[4]);
}

void UWurkitRideSubsystem::Deinitialize()
{
	if (UWorld* World = GetWorld())
	{
		for (int32 i = Sessions.Num() - 1; i >= 0; --i)
		{
			EndSession(World, i, true);
		}
	}
	Sessions.Reset();
	Rides.Reset();
	PrevE.Reset();
	LastPrompt.Reset();
	Super::Deinitialize();
}

void UWurkitRideSubsystem::FindRides(UWorld& World)
{
	Rides.Reset();
	Sessions.Reset();

	static const FName RideTag(TEXT("WurkRide"));

	TMap<FString, TArray<AActor*>> ByRide;
	TMap<FString, TArray<AActor*>> LegacyWheels;
	TMap<FString, TArray<AActor*>> LegacyCables;

	for (TActorIterator<AActor> It(&World); It; ++It)
	{
		AActor* Actor = *It;
		if (Actor == nullptr || Actor->IsPendingKillPending())
		{
			continue;
		}
		FString RideId;
		const bool bNew = TagValue(Actor, TEXT("ride:"), RideId) && !RideId.IsEmpty();
		if (bNew)
		{
			ByRide.FindOrAdd(RideId).Add(Actor);
			continue;
		}
		// Legacy pickups: cabins without a ride: id group by label; lone WurkRide
		// markers become slide rides from their Content/Rides centreline.
		if (HasExactTag(Actor, TEXT("WurkFerrisCabin")))
		{
			FString Label = Actor->GetActorLabel().ToLower();
			int32 Cut = Label.Find(TEXT("cabin_"));
			FString Group = (Cut == INDEX_NONE) ? Label : Label.Left(Cut);
			if (Group.IsEmpty())
			{
				Group = TEXT("wheel");
			}
			LegacyWheels.FindOrAdd(Group).Add(Actor);
		}
		else if (HasExactTag(Actor, TEXT("WurkCableCabin")) || HasExactTag(Actor, TEXT("WurkSkyGondolaCabin")))
		{
			FString Label = Actor->GetActorLabel().ToLower();
			int32 Cut = Label.Find(TEXT("cabin_"));
			FString Group = (Cut == INDEX_NONE) ? Label : Label.Left(Cut);
			if (Group.IsEmpty())
			{
				Group = TEXT("cable");
			}
			LegacyCables.FindOrAdd(Group).Add(Actor);
		}
		else if (Actor->ActorHasTag(RideTag))
		{
			AddLegacySlide(World, Actor);
		}
	}

	TArray<FString> Ids;
	ByRide.GetKeys(Ids);
	Ids.Sort();
	for (const FString& Id : Ids)
	{
		AddContractRide(&World, Id, ByRide[Id]);
	}

	TArray<FString> Groups;
	LegacyWheels.GetKeys(Groups);
	Groups.Sort();
	for (const FString& Group : Groups)
	{
		AddLegacyWheel(&World, Group, LegacyWheels[Group]);
	}
	LegacyCables.GetKeys(Groups);
	Groups.Sort();
	for (const FString& Group : Groups)
	{
		AddLegacyCable(&World, Group, LegacyCables[Group]);
	}
}

void UWurkitRideSubsystem::AddContractRide(UWorld& World, const FString& Id, const TArray<AActor*>& Members)
{
	(void)World;
	FRide Ride;
	Ride.Id = Id;

	struct FPointRec
	{
		AActor* Actor = nullptr;
		int32 Index = 0;
	};
	TArray<FPointRec> Points;
	struct FCarRec
	{
		AActor* Actor = nullptr;
		int32 Slot = INDEX_NONE;
		float Seat = -1.f;
	};
	TArray<FCarRec> CarRecs;
	AActor* Station = nullptr;
	AActor* Hub = nullptr;
	FString TypeFromStation;
	FString TypeFromOther;

	bool bWheelCabins = false;
	bool bCableCabins = false;

	auto ParseType = [](const FString& T, ERideType& Out) -> bool
	{
		if (T == TEXT("wheel"))
		{
			Out = ERideType::Wheel;
		}
		else if (T == TEXT("tower"))
		{
			Out = ERideType::Tower;
		}
		else if (T == TEXT("cable"))
		{
			Out = ERideType::Cable;
		}
		else if (T == TEXT("balloon"))
		{
			Out = ERideType::Balloon;
		}
		else if (T == TEXT("track") || T == TEXT("slide"))
		{
			Out = ERideType::Track;
		}
		else
		{
			return false;
		}
		return true;
	};

	for (AActor* Actor : Members)
	{
		if (Actor == nullptr)
		{
			continue;
		}
		FString TypeStr;
		if (TagValue(Actor, TEXT("type:"), TypeStr))
		{
			// The station names the ride kind; other members only fill the gap.
			if (HasExactTag(Actor, TEXT("WurkRideStation")))
			{
				TypeFromStation = TypeStr;
			}
			else if (TypeFromOther.IsEmpty())
			{
				TypeFromOther = TypeStr;
			}
		}
		if (HasExactTag(Actor, TEXT("slide")))
		{
			Ride.bSlide = true;
		}
		if (HasExactTag(Actor, TEXT("WurkRideStation")))
		{
			Station = Actor;
		}
		if (HasExactTag(Actor, TEXT("WurkRideHub")))
		{
			Hub = Actor;
		}
		FString Val;
		if (TagValue(Actor, TEXT("i:"), Val) && HasExactTag(Actor, TEXT("WurkRidePoint")))
		{
			FPointRec Rec;
			Rec.Actor = Actor;
			Rec.Index = FCString::Atoi(*Val);
			Points.Add(Rec);
		}
		if (HasExactTag(Actor, TEXT("WurkRideCar"))
			|| HasExactTag(Actor, TEXT("WurkFerrisCabin"))
			|| HasExactTag(Actor, TEXT("WurkCableCabin")))
		{
			FCarRec Rec;
			Rec.Actor = Actor;
			if (TagValue(Actor, TEXT("car:"), Val))
			{
				Rec.Slot = FCString::Atoi(*Val);
			}
			if (TagValue(Actor, TEXT("seat:"), Val))
			{
				Rec.Seat = FCString::Atof(*Val);
			}
			CarRecs.Add(Rec);
		}
		if (HasExactTag(Actor, TEXT("WurkFerrisCabin")))
		{
			bWheelCabins = true;
		}
		if (HasExactTag(Actor, TEXT("WurkCableCabin")))
		{
			bCableCabins = true;
		}
	}

	// The station names the ride kind; other members only fill the gap; legacy
	// cabin tags alone still name a wheel or a cable ride.
	if (!TypeFromStation.IsEmpty())
	{
		ParseType(TypeFromStation, Ride.Type);
	}
	else if (!TypeFromOther.IsEmpty())
	{
		ParseType(TypeFromOther, Ride.Type);
	}
	else if (bWheelCabins && !bCableCabins)
	{
		Ride.Type = ERideType::Wheel;
	}
	else if (bCableCabins && !bWheelCabins)
	{
		Ride.Type = ERideType::Cable;
	}

	Points.Sort([](const FPointRec& A, const FPointRec& B) { return A.Index < B.Index; });
	int32 LastIndex = INDEX_NONE;
	for (const FPointRec& Rec : Points)
	{
		if (Rec.Index == LastIndex || !IsValid(Rec.Actor))
		{
			continue;
		}
		LastIndex = Rec.Index;
		Ride.Pts.Add(Rec.Actor->GetActorLocation());
		Ride.BankDeg.Add(Rec.Actor->GetActorRotation().Roll);
		FString Val;
		float Launch = 0.f;
		if (TagValue(Rec.Actor, TEXT("launch:"), Val))
		{
			Launch = FMath::Clamp(FCString::Atof(*Val) * 27.7778f, 0.f, WurkitRides::LaunchMax);
		}
		Ride.LaunchCms.Add(Launch);
		Ride.bLiftSeg.Add(HasExactTag(Rec.Actor, TEXT("lift")));
		Ride.bBrakeSeg.Add(HasExactTag(Rec.Actor, TEXT("brake")));
	}

	CarRecs.Sort([](const FCarRec& A, const FCarRec& B) { return A.Slot < B.Slot; });
	int32 NextSlot = 0;
	for (const FCarRec& Rec : CarRecs)
	{
		if (!IsValid(Rec.Actor))
		{
			continue;
		}
		FCar Car;
		Car.Actor = Rec.Actor;
		Car.Slot = (Rec.Slot == INDEX_NONE) ? NextSlot : Rec.Slot;
		NextSlot = FMath::Max(NextSlot, Car.Slot + 1);
		Car.InitPos = Rec.Actor->GetActorLocation();
		Car.InitQuat = FQuat(Rec.Actor->GetActorRotation());
		FVector Origin, Extent;
		Rec.Actor->GetActorBounds(false, Origin, Extent);
		const float Drop = Car.InitPos.Z - (Origin.Z - Extent.Z);
		const float SeatCm = (Rec.Seat > 0.f) ? Rec.Seat : (120.f - Drop);
		Car.SeatLocal = FVector(60.f, 0.f, SeatCm);
		Ride.Cars.Add(Car);
	}

	if (Station != nullptr && IsValid(Station))
	{
		Ride.bHasStation = true;
		FVector Origin, Extent;
		Station->GetActorBounds(false, Origin, Extent);
		Ride.StationPos = Station->GetActorLocation();
		Ride.StationRadius = FMath::Clamp((Extent.X + Extent.Y) * 0.5f + 250.f, 350.f, 1500.f);
	}

	// Wheels need a hub or at least three cabins to find the turning plane.
	// Geometry first: FinishRideSetup places the boarding point from it.
	if (Ride.Type == ERideType::Wheel)
	{
		FVector HubPos = FVector::ZeroVector;
		if (Hub != nullptr && IsValid(Hub))
		{
			HubPos = Hub->GetActorLocation();
		}
		ComputeWheelGeometry(Ride, HubPos, Hub != nullptr && IsValid(Hub));
		if (Ride.WheelRadius < 50.0)
		{
			UE_LOG(LogWurkitRides, Warning, TEXT("Ride %s: wheel without usable cabins, skipped."), *Id);
			return;
		}
	}

	FinishRideSetup(Ride);

	if (!Ride.bValid)
	{
		UE_LOG(LogWurkitRides, Warning, TEXT("Ride %s: no path and no wheel, skipped."), *Id);
		return;
	}

	// Animated cars must move.
	for (FCar& Car : Ride.Cars)
	{
		if (AActor* A = Car.Actor.Get())
		{
			if (USceneComponent* Root = Cast<USceneComponent>(A->GetRootComponent()))
			{
				Root->SetMobility(EComponentMobility::Movable);
			}
		}
	}

	Rides.Add(MoveTemp(Ride));
	UE_LOG(LogWurkitRides, Log, TEXT("Ride %s: type %s%s, %d points, %d cars%s."), *Id,
		TypeTag(Rides.Last().Type), Rides.Last().bSlide ? TEXT(" slide") : TEXT(""),
		Rides.Last().Pts.Num(), Rides.Last().Cars.Num(),
		Rides.Last().bHasStation ? TEXT(", station") : TEXT(", no station"));
}

void UWurkitRideSubsystem::FinishRideSetup(FRide& Ride)
{
	Ride.Cum.Reset();
	Ride.TotalLen = 0.0;
	const int32 N = Ride.Pts.Num();
	if (N >= 2)
	{
		Ride.Cum.Add(0.0);
		for (int32 i = 1; i < N; ++i)
		{
			Ride.TotalLen += static_cast<double>(FVector::Dist(Ride.Pts[i - 1], Ride.Pts[i]));
			Ride.Cum.Add(Ride.TotalLen);
		}
		Ride.bClosed = FVector::Dist(Ride.Pts[0], Ride.Pts[N - 1]) < 250.0;
		if (Ride.bClosed)
		{
			Ride.TotalLen += static_cast<double>(FVector::Dist(Ride.Pts[N - 1], Ride.Pts[0]));
		}
	}

	if (Ride.bHasStation && Ride.TotalLen > 1.0)
	{
		Ride.StationDist = NearestOnPath(Ride, Ride.StationPos);
	}

	// Car placement mode and formation.
	switch (Ride.Type)
	{
	case ERideType::Wheel:
		Ride.CarMode = ECarMode::Wheel;
		break;
	case ERideType::Tower:
	case ERideType::Balloon:
		Ride.CarMode = ECarMode::Convoy;
		break;
	case ERideType::Cable:
		Ride.CarMode = (Ride.bClosed && Ride.TotalLen > 1.0) ? ECarMode::Train : ECarMode::Convoy;
		break;
	case ERideType::Track:
	default:
		Ride.CarMode = (Ride.TotalLen > 1.0) ? ECarMode::Train : ECarMode::None;
		break;
	}

	if (Ride.CarMode == ECarMode::Train && Ride.Cars.Num() > 0 && Ride.TotalLen > 1.0)
	{
		const double Lead = NearestOnPath(Ride, Ride.Cars[0].InitPos);
		for (FCar& Car : Ride.Cars)
		{
			double D = NearestOnPath(Ride, Car.InitPos);
			double Off = Lead - D;
			if (Ride.bClosed)
			{
				Off = FMath::Fmod(Off, Ride.TotalLen);
				if (Off < 0.0)
				{
					Off += Ride.TotalLen;
				}
			}
			Car.TrainOffset = FMath::Max(0.0, Off);
		}
	}
	else if (Ride.CarMode == ECarMode::Convoy && Ride.Cars.Num() > 0 && Ride.Pts.Num() > 0)
	{
		FVector StartLoc;
		FQuat StartQuat;
		SamplePath(Ride, 0.0, 1, StartLoc, StartQuat);
		const FQuat Inv = StartQuat.Inverse();
		for (FCar& Car : Ride.Cars)
		{
			Car.FormLocal = Inv.RotateVector(Car.InitPos - Ride.Pts[0]);
			Car.FormRel = Inv * Car.InitQuat;
		}
	}

	Ride.bValid = (Ride.TotalLen > 1.0) || (Ride.Type == ERideType::Wheel);

	// Boarding point for station-less rides: the bottom of the wheel, or the
	// path start for legacy slides and shuttles.
	if (!Ride.bHasStation)
	{
		if (Ride.Type == ERideType::Wheel && Ride.WheelRadius > 50.0)
		{
			// Boarding defaults to the lowest point of the wheel: down with the
			// axle component removed, projected into the wheel plane.
			FVector B = -FVector::UpVector + Ride.WheelAxis * FVector::UpVector.Dot(Ride.WheelAxis);
			if (B.SizeSquared() > 1.f)
			{
				B.Normalize();
				Ride.StopAngle = FMath::Atan2(B.Dot(Ride.WheelW), B.Dot(Ride.WheelU));
			}
			else
			{
				Ride.StopAngle = 0.0;
			}
			Ride.StopPos = Ride.WheelCenter + (Ride.WheelU * FMath::Cos(Ride.StopAngle)
				+ Ride.WheelW * FMath::Sin(Ride.StopAngle)) * Ride.WheelRadius;
		}
		else if (Ride.Pts.Num() > 0)
		{
			Ride.StopPos = Ride.Pts[0];
		}
	}
	else if (Ride.Type == ERideType::Wheel)
	{
		FVector Rel = Ride.StationPos - Ride.WheelCenter;
		Rel -= Ride.WheelAxis * Rel.Dot(Ride.WheelAxis);
		if (Rel.SizeSquared() > 100.0)
		{
			Rel.Normalize();
			Ride.StopAngle = FMath::Atan2(Rel.Dot(Ride.WheelW), Rel.Dot(Ride.WheelU));
		}
		Ride.StopPos = Ride.StationPos;
	}
	else
	{
		Ride.StopPos = Ride.StationPos;
	}
}

void UWurkitRideSubsystem::ComputeWheelGeometry(FRide& Ride, const FVector& HubPos, bool bHasHub)
{
	TArray<FVector> Spots;
	for (const FCar& Car : Ride.Cars)
	{
		Spots.Add(Car.InitPos);
	}
	if (Spots.Num() < 3)
	{
		Ride.WheelRadius = 0.0;
		return;
	}
	FVector Center = FVector::ZeroVector;
	for (const FVector& S : Spots)
	{
		Center += S;
	}
	Center /= static_cast<float>(Spots.Num());
	if (bHasHub)
	{
		Center = HubPos;
	}
	FVector U = (Spots[0] - Center);
	if (U.SizeSquared() < 1.0)
	{
		Ride.WheelRadius = 0.0;
		return;
	}
	U.Normalize();
	// The in-plane direction most perpendicular to U sets the axle.
	int32 Best = 1;
	float BestCross = -1.f;
	for (int32 i = 1; i < Spots.Num(); ++i)
	{
		const FVector D = Spots[i] - Center;
		if (D.SizeSquared() < 1.0)
		{
			continue;
		}
		const float C = U.Cross(D).Size() / FMath::Max(1.f, D.Size());
		if (C > BestCross)
		{
			BestCross = C;
			Best = i;
		}
	}
	FVector V = Spots[Best] - Center;
	V -= U * U.Dot(V);
	if (V.SizeSquared() < 1.0)
	{
		Ride.WheelRadius = 0.0;
		return;
	}
	V.Normalize();
	const FVector Axis = U.Cross(V).GetSafeNormal();
	if (Axis.IsNearlyZero())
	{
		Ride.WheelRadius = 0.0;
		return;
	}
	Ride.WheelCenter = Center;
	Ride.WheelU = U;
	Ride.WheelW = Axis.Cross(U).GetSafeNormal();
	Ride.WheelAxis = Axis;
	double Radius = 0.0;
	for (const FVector& S : Spots)
	{
		Radius += static_cast<double>((S - Center).Size());
	}
	Ride.WheelRadius = Radius / static_cast<double>(Spots.Num());
	for (FCar& Car : Ride.Cars)
	{
		const FVector D = Car.InitPos - Center;
		Car.CabinAngle = FMath::Atan2(D.Dot(Ride.WheelW), D.Dot(Ride.WheelU));
	}
}

double UWurkitRideSubsystem::NearestOnPath(const FRide& Ride, const FVector& Pos) const
{
	const int32 N = Ride.Pts.Num();
	if (N == 0)
	{
		return 0.0;
	}
	if (N == 1)
	{
		return 0.0;
	}
	double Best = 0.0;
	double BestSq = TNumericLimits<double>::Max();
	const int32 Segs = Ride.bClosed ? N : (N - 1);
	for (int32 s = 0; s < Segs; ++s)
	{
		const FVector A = Ride.Pts[s];
		const FVector B = Ride.Pts[(s + 1) % N];
		const FVector AB = B - A;
		const double LenSq = static_cast<double>(AB.SizeSquared());
		double T = 0.0;
		if (LenSq > 1.0)
		{
			T = FMath::Clamp(static_cast<double>((Pos - A).Dot(AB)) / LenSq, 0.0, 1.0);
		}
		const double Sq = static_cast<double>((A + AB * static_cast<float>(T) - Pos).SizeSquared());
		if (Sq < BestSq)
		{
			BestSq = Sq;
			const double Base = (s < Ride.Cum.Num()) ? Ride.Cum[s] : 0.0;
			const double SegLen = FMath::Sqrt(LenSq);
			Best = Base + T * SegLen;
		}
	}
	return Best;
}

void UWurkitRideSubsystem::SamplePath(const FRide& Ride, double Dist, int32 Direction, FVector& OutLoc, FQuat& OutQuat) const
{
	const int32 N = Ride.Pts.Num();
	if (N == 0)
	{
		OutLoc = FVector::ZeroVector;
		OutQuat = FQuat::Identity;
		return;
	}
	if (N == 1 || Ride.TotalLen < 1.0)
	{
		OutLoc = Ride.Pts[0];
		OutQuat = FQuat::Identity;
		return;
	}
	double D = Dist;
	if (Ride.bClosed)
	{
		D = FMath::Fmod(D, Ride.TotalLen);
		if (D < 0.0)
		{
			D += Ride.TotalLen;
		}
	}
	else
	{
		D = FMath::Clamp(D, 0.0, Ride.TotalLen - 0.01);
	}
	const int32 Segs = Ride.bClosed ? N : (N - 1);
	int32 Seg = 0;
	for (int32 s = 0; s < Segs; ++s)
	{
		const double Next = (s + 1 < Ride.Cum.Num()) ? Ride.Cum[s + 1] : Ride.TotalLen;
		if (D < Next || s == Segs - 1)
		{
			Seg = s;
			break;
		}
	}
	const FVector A = Ride.Pts[Seg];
	const FVector B = Ride.Pts[(Seg + 1) % N];
	const double CumA = (Seg < Ride.Cum.Num()) ? Ride.Cum[Seg] : 0.0;
	const double SegLen = static_cast<double>(FVector::Dist(A, B));
	double Alpha = (SegLen > 0.01) ? (D - CumA) / SegLen : 0.0;
	Alpha = FMath::Clamp(Alpha, 0.0, 1.0);
	OutLoc = A + (B - A) * static_cast<float>(Alpha);

	FVector Tangent = (B - A).GetSafeNormal();
	if (Tangent.IsNearlyZero())
	{
		Tangent = FVector::ForwardVector;
	}
	if (Direction < 0)
	{
		Tangent = -Tangent;
	}
	const float BankA = Ride.BankDeg.IsValidIndex(Seg) ? Ride.BankDeg[Seg] : 0.f;
	const float BankB = Ride.BankDeg.IsValidIndex((Seg + 1) % N) ? Ride.BankDeg[(Seg + 1) % N] : 0.f;
	float Bank = FMath::Lerp(BankA, BankB, static_cast<float>(Alpha));
	if (Ride.Type != ERideType::Track)
	{
		Bank = 0.f; // only coasters bank; cabins, baskets and cars stay level
	}
	const FRotator Facing = Tangent.Rotation();
	OutQuat = FQuat(FRotator(Facing.Pitch, Facing.Yaw, Bank));
}

void UWurkitRideSubsystem::AddLegacyWheel(UWorld& World, const FString& Group, const TArray<AActor*>& Cabins)
{
	(void)&World;
	if (Cabins.Num() < 3)
	{
		return;
	}
	FRide Ride;
	Ride.Id = Group;
	Ride.Type = ERideType::Wheel;
	int32 Slot = 0;
	for (AActor* Actor : Cabins)
	{
		if (!IsValid(Actor))
		{
			continue;
		}
		FCar Car;
		Car.Actor = Actor;
		Car.Slot = Slot++;
		Car.InitPos = Actor->GetActorLocation();
		Car.InitQuat = FQuat(Actor->GetActorRotation());
		FVector Origin, Extent;
		Actor->GetActorBounds(false, Origin, Extent);
		const float Drop = Car.InitPos.Z - (Origin.Z - Extent.Z);
		Car.SeatLocal = FVector(0.f, 0.f, 120.f - Drop);
		Ride.Cars.Add(Car);
	}
	ComputeWheelGeometry(Ride, FVector::ZeroVector, false);
	if (Ride.WheelRadius < 50.0)
	{
		return;
	}
	FinishRideSetup(Ride);
	if (!Ride.bValid)
	{
		return;
	}
	for (FCar& Car : Ride.Cars)
	{
		if (AActor* A = Car.Actor.Get())
		{
			if (USceneComponent* Root = Cast<USceneComponent>(A->GetRootComponent()))
			{
				Root->SetMobility(EComponentMobility::Movable);
			}
		}
	}
	Rides.Add(MoveTemp(Ride));
	UE_LOG(LogWurkitRides, Log, TEXT("Legacy wheel %s: %d cabins picked up."), *Group, Rides.Last().Cars.Num());
}

void UWurkitRideSubsystem::AddLegacyCable(UWorld& World, const FString& Group, const TArray<AActor*>& Cabins)
{
	(void)&World;
	struct FNumbered
	{
		AActor* Actor = nullptr;
		int32 N = 0;
	};
	TArray<FNumbered> Ordered;
	for (AActor* Actor : Cabins)
	{
		if (!IsValid(Actor))
		{
			continue;
		}
		FNumbered Rec;
		Rec.Actor = Actor;
		const FString Label = Actor->GetActorLabel().ToLower();
		int32 Cut = Label.Find(TEXT("cabin_"));
		Rec.N = (Cut == INDEX_NONE) ? 0 : FCString::Atoi(*Label.RightChop(Cut + 6));
		Ordered.Add(Rec);
	}
	if (Ordered.Num() < 2)
	{
		return;
	}
	Ordered.Sort([](const FNumbered& A, const FNumbered& B) { return A.N < B.N; });
	FRide Ride;
	Ride.Id = Group;
	Ride.Type = ERideType::Cable;
	int32 Slot = 0;
	for (const FNumbered& Rec : Ordered)
	{
		Ride.Pts.Add(Rec.Actor->GetActorLocation());
		Ride.BankDeg.Add(0.f);
		Ride.LaunchCms.Add(0.f);
		Ride.bLiftSeg.Add(false);
		Ride.bBrakeSeg.Add(false);
		FCar Car;
		Car.Actor = Rec.Actor;
		Car.Slot = Slot++;
		Car.InitPos = Rec.Actor->GetActorLocation();
		Car.InitQuat = FQuat(Rec.Actor->GetActorRotation());
		FVector Origin, Extent;
		Rec.Actor->GetActorBounds(false, Origin, Extent);
		const float Drop = Car.InitPos.Z - (Origin.Z - Extent.Z);
		Car.SeatLocal = FVector(0.f, 0.f, 120.f - Drop);
		Ride.Cars.Add(Car);
	}
	FinishRideSetup(Ride);
	if (!Ride.bValid)
	{
		return;
	}
	for (FCar& Car : Ride.Cars)
	{
		if (AActor* A = Car.Actor.Get())
		{
			if (USceneComponent* Root = Cast<USceneComponent>(A->GetRootComponent()))
			{
				Root->SetMobility(EComponentMobility::Movable);
			}
		}
	}
	Rides.Add(MoveTemp(Ride));
	UE_LOG(LogWurkitRides, Log, TEXT("Legacy cable %s: %d cabins picked up."), *Group, Rides.Last().Cars.Num());
}

void UWurkitRideSubsystem::AddLegacySlide(UWorld& World, AActor* Marker)
{
	(void)World;
	if (!IsValid(Marker))
	{
		return;
	}
	TArray<FVector> Pts;
	if (!LoadLegacyPoints(Marker->GetActorLabel(), Pts) || Pts.Num() < 2)
	{
		return;
	}
	FRide Ride;
	Ride.Id = Marker->GetActorLabel().ToLower();
	Ride.Type = ERideType::Track;
	Ride.bSlide = true;
	for (const FVector& P : Pts)
	{
		Ride.Pts.Add(P);
		Ride.BankDeg.Add(0.f);
		Ride.LaunchCms.Add(0.f);
		Ride.bLiftSeg.Add(false);
		Ride.bBrakeSeg.Add(false);
	}
	Ride.bHasStation = true;
	Ride.StationPos = Marker->GetActorLocation();
	FVector Origin, Extent;
	Marker->GetActorBounds(false, Origin, Extent);
	Ride.StationRadius = FMath::Clamp((Extent.X + Extent.Y) * 0.5f + 300.f, 350.f, 1200.f);
	FinishRideSetup(Ride);
	if (!Ride.bValid)
	{
		return;
	}
	Rides.Add(MoveTemp(Ride));
	UE_LOG(LogWurkitRides, Log, TEXT("Legacy slide %s: %d centreline points picked up."), *Ride.Id, Ride.Pts.Num());
}

bool UWurkitRideSubsystem::LoadLegacyPoints(const FString& Label, TArray<FVector>& OutPts) const
{
	OutPts.Reset();
	const FString Lower = Label.ToLower();
	int32 Cut = Lower.Find(TEXT("ride_"));
	if (Cut == INDEX_NONE)
	{
		return false;
	}
	const FString Prefix = Lower.Left(Cut);
	const FString N = Lower.RightChop(Cut + 5);
	const FString Base = FPaths::ProjectContentDir() + TEXT("Rides/");
	const FString Cands[3] = {
		Base + Prefix + N + TEXT(".json"),
		Base + Prefix + TEXT("ride_") + N + TEXT(".json"),
		Base + Prefix + TEXT("slide_") + N + TEXT(".json"),
	};
	FString Content;
	FString Used;
	for (const FString& Path : Cands)
	{
		if (FFileHelper::LoadFileToString(Content, *Path))
		{
			Used = Path;
			break;
		}
	}
	if (Content.IsEmpty())
	{
		return false;
	}
	// Tolerant parse: numbers after the "points" key, grouped into triplets.
	int32 At = Content.Find(TEXT("\"points\""));
	if (At == INDEX_NONE)
	{
		At = Content.Find(TEXT("points"));
	}
	if (At == INDEX_NONE)
	{
		return false;
	}
	int32 Open = Content.Find(TEXT("["), ESearchCase::CaseSensitive, ESearchDir::FromStart, At);
	if (Open == INDEX_NONE)
	{
		return false;
	}
	TArray<double> Nums;
	FString Cur;
	int32 Depth = 0;
	for (int32 i = Open; i < Content.Len(); ++i)
	{
		const TCHAR C = Content[i];
		if (C == TEXT('['))
		{
			Depth++;
		}
		else if (C == TEXT(']'))
		{
			if (!Cur.IsEmpty())
			{
				Nums.Add(FCString::Atod(*Cur));
				Cur.Empty();
			}
			Depth--;
			if (Depth <= 0)
			{
				break;
			}
		}
		else if ((C >= TEXT('0') && C <= TEXT('9')) || C == TEXT('-') || C == TEXT('+')
			|| C == TEXT('.') || C == TEXT('e') || C == TEXT('E'))
		{
			Cur.AppendChar(C);
		}
		else if (!Cur.IsEmpty())
		{
			Nums.Add(FCString::Atod(*Cur));
			Cur.Empty();
		}
	}
	for (int32 i = 0; i + 2 < Nums.Num(); i += 3)
	{
		OutPts.Add(FVector(static_cast<float>(Nums[i]), static_cast<float>(Nums[i + 1]), static_cast<float>(Nums[i + 2])));
	}
	UE_LOG(LogWurkitRides, Log, TEXT("Legacy slide %s: %d points from %s."), *Label, OutPts.Num(), *Used);
	return OutPts.Num() >= 2;
}

void UWurkitRideSubsystem::PlaceCars(UWorld& World, FRide& Ride)
{
	(void)&World;
	if (Ride.CarMode == ECarMode::Wheel)
	{
		for (FCar& Car : Ride.Cars)
		{
			AActor* Actor = Car.Actor.Get();
			if (Actor == nullptr)
			{
				continue;
			}
			const double A = Car.CabinAngle + Ride.Angle;
			const FVector Pos = Ride.WheelCenter
				+ (Ride.WheelU * FMath::Cos(A) + Ride.WheelW * FMath::Sin(A)) * static_cast<float>(Ride.WheelRadius);
			// Cabins hang: they move round the rim but keep their upright pose.
			Actor->SetActorLocationAndRotation(Pos, Car.InitQuat, false, nullptr, ETeleportType::TeleportPhysics);
		}
		return;
	}
	if (Ride.CarMode == ECarMode::Train)
	{
		for (FCar& Car : Ride.Cars)
		{
			AActor* Actor = Car.Actor.Get();
			if (Actor == nullptr)
			{
				continue;
			}
			double D = Ride.Distance - Car.TrainOffset;
			if (Ride.bClosed)
			{
				D = FMath::Fmod(D, Ride.TotalLen);
				if (D < 0.0)
				{
					D += Ride.TotalLen;
				}
			}
			else
			{
				D = FMath::Clamp(D, 0.0, Ride.TotalLen - 0.01);
			}
			FVector Loc;
			FQuat Quat;
			if (Ride.Type == ERideType::Cable)
			{
				// Gondolas hang level and yaw with the line; they never bank.
				SamplePath(Ride, D, Ride.Direction, Loc, Quat);
				const FRotator R = Quat.Rotator();
				Quat = FQuat(FRotator(0.f, R.Yaw, 0.f));
			}
			else
			{
				SamplePath(Ride, D, Ride.Direction, Loc, Quat);
			}
			Actor->SetActorLocationAndRotation(Loc, Quat, false, nullptr, ETeleportType::TeleportPhysics);
		}
		return;
	}
	if (Ride.CarMode == ECarMode::Convoy)
	{
		FVector Loc;
		FQuat Quat;
		SamplePath(Ride, Ride.Distance, Ride.Direction, Loc, Quat);
		for (FCar& Car : Ride.Cars)
		{
			AActor* Actor = Car.Actor.Get();
			if (Actor == nullptr)
			{
				continue;
			}
			const FVector Pos = Loc + Quat.RotateVector(Car.FormLocal);
			const FQuat Rot = Quat * Car.FormRel;
			Actor->SetActorLocationAndRotation(Pos, Rot, false, nullptr, ETeleportType::TeleportPhysics);
		}
		return;
	}
}

void UWurkitRideSubsystem::Tick(float DeltaTime)
{
	UWorld* World = GetWorld();
	if (World == nullptr || DeltaTime <= 0.f)
	{
		return;
	}

	struct FVisitor
	{
		APlayerController* PC = nullptr;
		APawn* Pawn = nullptr;
	};
	TArray<FVisitor> Visitors;
	for (FConstPlayerControllerIterator It = World->GetPlayerControllerIterator(); It; ++It)
	{
		APlayerController* PC = It->Get();
		if (PC != nullptr && PC->GetPawn() != nullptr)
		{
			FVisitor V;
			V.PC = PC;
			V.Pawn = PC->GetPawn();
			Visitors.Add(V);
		}
	}

	// Waiter flags: a visitor on foot near a ride's boarding point.
	TArray<char> Waiter;
	Waiter.Init(0, Rides.Num());
	for (const FVisitor& V : Visitors)
	{
		if (FindSession(V.Pawn) >= 0)
		{
			continue;
		}
		const FVector L = V.Pawn->GetActorLocation();
		for (int32 i = 0; i < Rides.Num(); ++i)
		{
			const FRide& Ride = Rides[i];
			const float R = Ride.bHasStation ? Ride.StationRadius : WurkitRides::BoardReach;
			if (FVector::DistSquared(L, Ride.StopPos) <= R * R)
			{
				Waiter[i] = 1;
			}
		}
	}

	// E edges: alight first, then board.
	for (const FVisitor& V : Visitors)
	{
		const int32 Si = FindSession(V.Pawn);
		if (Si >= 0)
		{
			if (EdgeEaten(V.PC))
			{
				TryAlight(World, V.PC, Si);
			}
		}
		else if (EdgeEaten(V.PC))
		{
			TryBoard(World, V.PC, V.Pawn);
		}
	}

	// Advance every ride, then move its cars.
	TArray<char> HasRider;
	HasRider.Init(0, Rides.Num());
	for (const FSession& S : Sessions)
	{
		if (Rides.IsValidIndex(S.RideIdx))
		{
			HasRider[S.RideIdx] = 1;
		}
	}
	for (int32 i = 0; i < Rides.Num(); ++i)
	{
		TickRide(World, Rides[i], static_cast<float>(DeltaTime), HasRider[i] != 0, Waiter[i] != 0);
		PlaceCars(World, Rides[i]);
	}

	// Seat the riders and update prompts.
	for (int32 Vi = 0; Vi < Visitors.Num(); ++Vi)
	{
		const FVisitor& V = Visitors[Vi];
		const int32 Key = 9100 + Vi;
		const int32 Si = FindSession(V.Pawn);
		if (Si >= 0 && Rides.IsValidIndex(Sessions[Si].RideIdx))
		{
			const FRide& Ride = Rides[Sessions[Si].RideIdx];
			PlaceRider(World, Ride, Sessions[Si]);
			if (Ride.Dwell > 0.0 && Ride.bDwellStop)
			{
				Say(V.PC, Key, FString::Printf(TEXT("Press E to get off %s"), *Ride.Id));
			}
			else
			{
				Say(V.PC, Key, TEXT(""));
			}
		}
		else
		{
			const FVector L = V.Pawn->GetActorLocation();
			FString Near;
			for (const FRide& Ride : Rides)
			{
				const float R = Ride.bHasStation ? Ride.StationRadius : WurkitRides::BoardReach;
				if (FVector::DistSquared(L, Ride.StopPos) <= R * R)
				{
					Near = Ride.Id;
					break;
				}
			}
			if (Near.IsEmpty())
			{
				Say(V.PC, Key, TEXT(""));
			}
			else
			{
				Say(V.PC, Key, FString::Printf(TEXT("Press E to ride %s"), *Near));
			}
		}
	}
}

void UWurkitRideSubsystem::TickRide(UWorld& World, FRide& Ride, float DeltaTime, bool bHasRider, bool bHasWaiter)
{
	const double Dt = static_cast<double>(DeltaTime);
	if (Dt <= 0.0 || !Ride.bValid)
	{
		return;
	}
	if (Ride.Cars.Num() == 0 && !bHasRider)
	{
		return; // a car-less slide only moves while ridden
	}
	if (Ride.Dwell > 0.0)
	{
		Ride.Dwell -= Dt;
		Ride.Speed = 0.0;
		if (Ride.Dwell <= 0.0)
		{
			Ride.Dwell = 0.0;
			Ride.bDwellStop = false;
		}
		if (Ride.Type == ERideType::Track && !Ride.bClosed)
		{
			Ride.Direction = 1;
		}
		return;
	}

	const int32 MyIdx = static_cast<int32>(&Ride - Rides.GetData());

	if (Ride.Type == ERideType::Wheel)
	{
		const double Omega = (Ride.WheelRadius > 1.0)
			? static_cast<double>(WurkitRides::WheelRimSpeed) / Ride.WheelRadius
			: 0.0;
		// Stop when the watched cabin reaches the boarding point.
		int32 WatchSlot = 0;
		double WatchAngle = 0.0;
		bool bHaveWatch = false;
		for (const FSession& S : Sessions)
		{
			if (S.RideIdx == MyIdx)
			{
				for (const FCar& Car : Ride.Cars)
				{
					if (Car.Slot == S.Slot)
					{
						WatchSlot = S.Slot;
						WatchAngle = Car.CabinAngle;
						bHaveWatch = true;
						break;
					}
				}
				break;
			}
		}
		if (!bHaveWatch && Ride.Cars.Num() > 0)
		{
			double Best = UE_BIG_NUMBER;
			for (const FCar& Car : Ride.Cars)
			{
				double Da = Ride.StopAngle - (Car.CabinAngle + Ride.Angle);
				while (Da > PI)
				{
					Da -= 2.0 * PI;
				}
				while (Da < -PI)
				{
					Da += 2.0 * PI;
				}
				if (FMath::Abs(Da) < Best)
				{
					Best = FMath::Abs(Da);
					WatchAngle = Car.CabinAngle;
					WatchSlot = Car.Slot;
				}
			}
			bHaveWatch = true;
		}
		(void)WatchSlot;
		if (bHaveWatch && (bHasRider || bHasWaiter))
		{
			double Da = Ride.StopAngle - (WatchAngle + Ride.Angle);
			while (Da > PI)
			{
				Da -= 2.0 * PI;
			}
			while (Da < -PI)
			{
				Da += 2.0 * PI;
			}
			if (FMath::Abs(Da) < 0.10)
			{
				Ride.Dwell = WurkitRides::BoardDwell;
				Ride.bDwellStop = true;
				return;
			}
		}
		Ride.Angle += Omega * Dt;
		return;
	}

	if (Ride.TotalLen < 1.0)
	{
		return;
	}

	// Segment lookup at the lead position.
	auto SegAt = [&](double D) -> int32
	{
		const int32 N = Ride.Pts.Num();
		const int32 Segs = Ride.bClosed ? N : (N - 1);
		double Clamped = D;
		if (Ride.bClosed)
		{
			Clamped = FMath::Fmod(Clamped, Ride.TotalLen);
			if (Clamped < 0.0)
			{
				Clamped += Ride.TotalLen;
			}
		}
		else
		{
			Clamped = FMath::Clamp(Clamped, 0.0, Ride.TotalLen - 0.01);
		}
		for (int32 s = 0; s < Segs; ++s)
		{
			const double Next = (s + 1 < Ride.Cum.Num()) ? Ride.Cum[s + 1] : Ride.TotalLen;
			if (Clamped < Next || s == Segs - 1)
			{
				return s;
			}
		}
		return 0;
	};

	const double Drag = Ride.bSlide ? WurkitRides::DragSlide : WurkitRides::DragTrack;

	if (Ride.Type == ERideType::Tower)
	{
		if (Ride.Direction > 0)
		{
			// Climb slowly to the top.
			Ride.Speed += FMath::Clamp(static_cast<double>(WurkitRides::TowerLiftSpeed) - Ride.Speed,
				-WurkitRides::BrakeDecel * Dt, WurkitRides::BrakeDecel * Dt);
			Ride.PrevDistance = Ride.Distance;
			Ride.Distance += Ride.Speed * Dt;
			if (Ride.Distance >= Ride.TotalLen - 2.0)
			{
				Ride.Distance = Ride.TotalLen - 0.5;
				Ride.Speed = 0.0;
				Ride.Direction = -1;
				Ride.Dwell = WurkitRides::TowerTopDwell;
				Ride.bDwellStop = false; // the top is not a stop
			}
		}
		else
		{
			// Drop: gravity along the path, brakes near the bottom.
			const int32 Seg = SegAt(Ride.Distance);
			const FVector A = Ride.Pts[Seg];
			const FVector B = Ride.Pts[(Seg + 1) % Ride.Pts.Num()];
			FVector Tangent = (B - A).GetSafeNormal() * -1.f;
			const double Accel = static_cast<double>(WurkitRides::Gravity) * -static_cast<double>(Tangent.Z);
			Ride.Speed += (Accel - Drag * Ride.Speed) * Dt;
			if (Ride.Distance < Ride.TotalLen * 0.18)
			{
				Ride.Speed += FMath::Clamp(140.0 - Ride.Speed, -WurkitRides::BrakeDecel * Dt, WurkitRides::BrakeDecel * Dt);
			}
			Ride.Speed = FMath::Clamp(Ride.Speed, 0.0, 4000.0);
			Ride.PrevDistance = Ride.Distance;
			Ride.Distance -= Ride.Speed * Dt;
			if (Ride.Distance <= 2.0)
			{
				Ride.Distance = 0.0;
				Ride.Speed = 0.0;
				Ride.Direction = 1;
				Ride.Dwell = WurkitRides::TowerBottomDwell;
				Ride.bDwellStop = true;
			}
		}
		return;
	}

	if (Ride.Type == ERideType::Cable || Ride.Type == ERideType::Balloon)
	{
		const bool bBalloon = (Ride.Type == ERideType::Balloon);
		double Cruise = bBalloon ? WurkitRides::BalloonSpeed : WurkitRides::CableSpeed;
		if (!bBalloon && !Ride.bClosed && Ride.Pts.Num() >= 2)
		{
			const double Drop = static_cast<double>(Ride.Pts[0].Z - Ride.Pts.Last().Z);
			if (Drop / FMath::Max(1.0, Ride.TotalLen) > 0.4)
			{
				Cruise = WurkitRides::ZipSpeed; // a steep open line is a zipline
			}
		}
		const double StopDwell = bBalloon ? 10.0 : WurkitRides::EndDwell;
		if (Ride.bClosed)
		{
			Ride.Direction = 1;
			bool bWantStop = (bHasRider || bHasWaiter) && Ride.bHasStation;
			double Ahead = Ride.StationDist - Ride.Distance;
			Ahead = FMath::Fmod(Ahead, Ride.TotalLen);
			if (Ahead < 0.0)
			{
				Ahead += Ride.TotalLen;
			}
			if (bWantStop && Ahead < FMath::Max(250.0, Ride.Speed * Ride.Speed / (2.0 * WurkitRides::BrakeDecel) + 150.0))
			{
				Ride.Speed = FMath::Max(0.0, Ride.Speed - WurkitRides::BrakeDecel * Dt);
				Ride.PrevDistance = Ride.Distance;
				Ride.Distance += Ride.Speed * Dt;
				if (Ahead < 70.0)
				{
					Ride.Distance = Ride.StationDist;
					Ride.Speed = 0.0;
					Ride.Dwell = WurkitRides::BoardDwell;
					Ride.bDwellStop = true;
				}
				return;
			}
			Ride.Speed += FMath::Clamp(Cruise - Ride.Speed, -WurkitRides::BrakeDecel * Dt, 300.0 * Dt);
			Ride.PrevDistance = Ride.Distance;
			Ride.Distance += Ride.Speed * Dt;
			if (Ride.Distance >= Ride.TotalLen)
			{
				Ride.Distance -= Ride.TotalLen;
			}
			return;
		}
		// Open line: shuttle between the ends; the ends are always stops.
		Ride.Speed += FMath::Clamp(Cruise - Ride.Speed, -WurkitRides::BrakeDecel * Dt, 300.0 * Dt);
		Ride.PrevDistance = Ride.Distance;
		Ride.Distance += static_cast<double>(Ride.Direction) * Ride.Speed * Dt;
		if (Ride.Direction > 0 && Ride.Distance >= Ride.TotalLen - 2.0)
		{
			Ride.Distance = Ride.TotalLen - 0.5;
			Ride.Speed = 0.0;
			Ride.Direction = -1;
			Ride.Dwell = StopDwell;
			Ride.bDwellStop = true;
		}
		else if (Ride.Direction < 0 && Ride.Distance <= 2.0)
		{
			Ride.Distance = 0.0;
			Ride.Speed = 0.0;
			Ride.Direction = 1;
			Ride.Dwell = StopDwell;
			Ride.bDwellStop = true;
		}
		// A mid-line station also stops the ride when someone wants it.
		if (Ride.bHasStation && Ride.Dwell <= 0.0 && (bHasRider || bHasWaiter))
		{
			const double Ahead = (Ride.Direction > 0)
				? (Ride.StationDist - Ride.Distance)
				: (Ride.Distance - Ride.StationDist);
			if (Ahead > 0.0 && Ahead < FMath::Max(250.0, Ride.Speed * Ride.Speed / (2.0 * WurkitRides::BrakeDecel) + 150.0))
			{
				Ride.Speed = FMath::Max(0.0, Ride.Speed - WurkitRides::BrakeDecel * Dt);
				if (Ahead < 70.0)
				{
					Ride.Distance = Ride.StationDist;
					Ride.Speed = 0.0;
					Ride.Dwell = WurkitRides::BoardDwell;
					Ride.bDwellStop = true;
				}
			}
		}
		return;
	}

	// Track: gravity plus lift, launch and brake segments.
	{
		const bool bWantStop = (bHasRider || bHasWaiter) && Ride.bHasStation;
		double Ahead = -1.0;
		if (Ride.bHasStation)
		{
			if (Ride.bClosed)
			{
				Ahead = FMath::Fmod(Ride.StationDist - Ride.Distance, Ride.TotalLen);
				if (Ahead < 0.0)
				{
					Ahead += Ride.TotalLen;
				}
			}
			else
			{
				Ahead = Ride.StationDist - Ride.Distance;
			}
		}
		const int32 Seg = SegAt(Ride.Distance);
		const bool bLift = Ride.bLiftSeg.IsValidIndex(Seg) && Ride.bLiftSeg[Seg];
		const bool bBrake = Ride.bBrakeSeg.IsValidIndex(Seg) && Ride.bBrakeSeg[Seg];
		const bool bStopping = bWantStop && Ahead >= 0.0
			&& Ahead < FMath::Max(250.0, Ride.Speed * Ride.Speed / (2.0 * WurkitRides::BrakeDecel) + 150.0);
		if (bStopping)
		{
			Ride.Speed = FMath::Max(0.0, Ride.Speed - WurkitRides::BrakeDecel * Dt);
			if (Ahead < 70.0)
			{
				Ride.PrevDistance = Ride.Distance;
				Ride.Distance = Ride.StationDist;
				Ride.Speed = 0.0;
				Ride.Dwell = WurkitRides::BoardDwell;
				Ride.bDwellStop = true;
				return;
			}
		}
		else if (bLift)
		{
			Ride.Speed += FMath::Clamp(static_cast<double>(WurkitRides::LiftSpeed) - Ride.Speed,
				-WurkitRides::BrakeDecel * Dt, 400.0 * Dt);
		}
		else if (bBrake)
		{
			Ride.Speed += FMath::Clamp(static_cast<double>(WurkitRides::BrakeSpeed) - Ride.Speed,
				-WurkitRides::BrakeDecel * Dt, 400.0 * Dt);
		}
		else
		{
			FVector Tangent = FVector::ForwardVector;
			const int32 N = Ride.Pts.Num();
			if (N >= 2)
			{
				const FVector A = Ride.Pts[Seg];
				const FVector B = Ride.Pts[(Seg + 1) % N];
				Tangent = (B - A).GetSafeNormal();
			}
			const double Accel = static_cast<double>(WurkitRides::Gravity) * -static_cast<double>(Tangent.Z);
			Ride.Speed += (Accel - Drag * Ride.Speed - static_cast<double>(WurkitRides::Rolling)) * Dt;
			if (!bWantStop || Ahead < 0.0 || Ahead > 500.0)
			{
				Ride.Speed = FMath::Max(Ride.Speed, static_cast<double>(WurkitRides::MinCruise));
			}
			else
			{
				Ride.Speed = FMath::Max(Ride.Speed, 0.0);
			}
		}
		const double Max = Ride.bSlide ? WurkitRides::MaxSlide : WurkitRides::MaxTrack;
		Ride.Speed = FMath::Clamp(Ride.Speed, 0.0, Max);
		Ride.PrevDistance = Ride.Distance;
		Ride.Distance += Ride.Speed * Dt;

		// Launch segments crossed since the last tick.
		for (int32 i = 0; i < Ride.Pts.Num(); ++i)
		{
			const float L = Ride.LaunchCms.IsValidIndex(i) ? Ride.LaunchCms[i] : 0.f;
			if (L <= 0.f || i >= Ride.Cum.Num())
			{
				continue;
			}
			const double C = Ride.Cum[i];
			bool bCrossed = (Ride.PrevDistance < C && Ride.Distance >= C);
			if (Ride.bClosed && Ride.Distance >= Ride.TotalLen)
			{
				bCrossed = bCrossed || (C >= Ride.PrevDistance || C < FMath::Fmod(Ride.Distance, Ride.TotalLen));
			}
			if (bCrossed)
			{
				Ride.Speed = FMath::Max(Ride.Speed, static_cast<double>(L));
			}
		}

		if (Ride.bClosed)
		{
			if (Ride.Distance >= Ride.TotalLen)
			{
				Ride.Distance -= Ride.TotalLen;
				Ride.PrevDistance -= Ride.TotalLen;
			}
		}
		else if (Ride.Distance >= Ride.TotalLen - 5.0)
		{
			// End of the line: riders get off here, then the cars reset.
			for (int32 i = Sessions.Num() - 1; i >= 0; --i)
			{
				if (Sessions[i].RideIdx == MyIdx)
				{
					EndSession(World, i, true);
				}
			}
			Ride.Distance = 0.0;
			Ride.PrevDistance = 0.0;
			Ride.Speed = 0.0;
		}
	}
}

int32 UWurkitRideSubsystem::FindSession(APawn* Pawn) const
{
	for (int32 i = 0; i < Sessions.Num(); ++i)
	{
		if (Sessions[i].Pawn.Get() == Pawn)
		{
			return i;
		}
	}
	return INDEX_NONE;
}

int32 UWurkitRideSubsystem::FindFreeSlot(const FRide& Ride) const
{
	const int32 MyIdx = static_cast<int32>(&Ride - Rides.GetData());
	for (const FCar& Car : Ride.Cars)
	{
		bool bTaken = false;
		for (const FSession& S : Sessions)
		{
			if (S.RideIdx == MyIdx && S.Slot == Car.Slot)
			{
				bTaken = true;
				break;
			}
		}
		if (!bTaken)
		{
			return Car.Slot;
		}
	}
	return INDEX_NONE;
}

bool UWurkitRideSubsystem::EdgeEaten(APlayerController* PC)
{
	if (PC == nullptr)
	{
		return false;
	}
	bool bEdge = false;
	if (bUiUse)
	{
		bUiUse = false;
		bEdge = true;
	}
	const bool bDown = PC->IsInputKeyDown(EKeys::E);
	bool& Prev = PrevE.FindOrAdd(PC);
	bEdge = bEdge || (bDown && !Prev);
	Prev = bDown;
	return bEdge;
}

void UWurkitRideSubsystem::TryBoard(UWorld& World, APlayerController* PC, APawn* Pawn)
{
	(void)World;
	if (PC == nullptr || Pawn == nullptr || FindSession(Pawn) >= 0)
	{
		return;
	}
	const FVector L = Pawn->GetActorLocation();
	for (int32 i = 0; i < Rides.Num(); ++i)
	{
		FRide& Ride = Rides[i];
		const float R = Ride.bHasStation ? Ride.StationRadius : WurkitRides::BoardReach;
		if (FVector::DistSquared(L, Ride.StopPos) > R * R)
		{
			continue;
		}
		int32 Slot = INDEX_NONE;
		if (Ride.Type == ERideType::Wheel)
		{
			// Board the free cabin nearest the boarding point, while stopped.
			if (Ride.Dwell <= 0.0)
			{
				continue;
			}
			double Best = UE_BIG_NUMBER;
			for (const FCar& Car : Ride.Cars)
			{
				bool bTaken = false;
				for (const FSession& S : Sessions)
				{
					if (S.RideIdx == i && S.Slot == Car.Slot)
					{
						bTaken = true;
						break;
					}
				}
				if (bTaken)
				{
					continue;
				}
				const double A = Car.CabinAngle + Ride.Angle;
				const FVector Pos = Ride.WheelCenter
					+ (Ride.WheelU * FMath::Cos(A) + Ride.WheelW * FMath::Sin(A)) * static_cast<float>(Ride.WheelRadius);
				const double D2 = static_cast<double>(FVector::DistSquared(Pos, Ride.StopPos));
				if (D2 < Best)
				{
					Best = D2;
					Slot = Car.Slot;
				}
			}
			if (Slot == INDEX_NONE || Best > 1200.0 * 1200.0)
			{
				continue;
			}
		}
		else if (Ride.Cars.Num() > 0)
		{
			// Train, convoy and cable cabins: board while stopped at the stop.
			if (Ride.Dwell <= 0.0 || !Ride.bDwellStop)
			{
				continue;
			}
			Slot = FindFreeSlot(Ride);
			if (Slot == INDEX_NONE)
			{
				continue;
			}
		}
		else
		{
			// A car-less legacy slide: board at the top while it waits.
			if (Ride.Distance > 50.0 || Ride.Speed > 50.0)
			{
				continue;
			}
			Slot = INDEX_NONE;
		}

		FSession S;
		S.Pawn = Pawn;
		S.RideIdx = i;
		S.Slot = Slot;
		Sessions.Add(S);

		Pawn->SetActorEnableCollision(false);
		Pawn->SetActorHiddenInGame(true);
		if (ACharacter* Ch = Cast<ACharacter>(Pawn))
		{
			if (UCharacterMovementComponent* Move = Ch->GetCharacterMovement())
			{
				Move->StopMovementImmediately();
				Move->DisableMovement();
				Move->Velocity = FVector::ZeroVector;
			}
		}
		UE_LOG(LogWurkitRides, Log, TEXT("Boarded %s slot %d on ride %s."), *Pawn->GetActorLabel(), Slot, *Ride.Id);
		return;
	}
}

void UWurkitRideSubsystem::TryAlight(UWorld& World, APlayerController* PC, int32 SessionIdx)
{
	(void)PC;
	if (!Sessions.IsValidIndex(SessionIdx) || !Rides.IsValidIndex(Sessions[SessionIdx].RideIdx))
	{
		return;
	}
	const FRide& Ride = Rides[Sessions[SessionIdx].RideIdx];
	// E gets you off early only at a stop.
	if (Ride.Dwell <= 0.0 || !Ride.bDwellStop)
	{
		return;
	}
	EndSession(World, SessionIdx, true);
}

void UWurkitRideSubsystem::PlaceRider(UWorld& World, const FRide& Ride, const FSession& Session) const
{
	(void)World;
	APawn* Pawn = Session.Pawn.Get();
	if (Pawn == nullptr)
	{
		return;
	}
	FVector Eye = Pawn->GetActorLocation();
	FRotator Face = Pawn->GetActorRotation();
	if (Ride.Cars.Num() > 0)
	{
		for (const FCar& Car : Ride.Cars)
		{
			if (Car.Slot != Session.Slot)
			{
				continue;
			}
			if (const AActor* A = Car.Actor.Get())
			{
				const FQuat Q = A->GetActorQuat();
				Eye = A->GetActorLocation() + Q.RotateVector(Car.SeatLocal);
				Face = Q.Rotator();
			}
			break;
		}
	}
	else
	{
		FVector Loc;
		FQuat Quat;
		SamplePath(Ride, Ride.Distance, Ride.Direction, Loc, Quat);
		Eye = Loc + Quat.GetUpVector() * 140.f + Quat.GetForwardVector() * 60.f;
		Face = Quat.Rotator();
	}
	Pawn->SetActorLocationAndRotation(Eye, Face, false, nullptr, ETeleportType::TeleportPhysics);
}

bool UWurkitRideSubsystem::FindExitGround(UWorld& World, const FVector& At, FVector& Out) const
{
	FCollisionQueryParams Params(FName(TEXT("WurkitRideExit")), true);
	FHitResult Hit;
	const FVector Top = At + FVector(0.f, 0.f, 300.f);
	const FVector Bottom = At - FVector(0.f, 0.f, 3000.f);
	if (World.LineTraceSingleByChannel(Hit, Top, Bottom, ECC_WorldStatic, Params))
	{
		Out = Hit.Location + FVector(0.f, 0.f, 100.f);
		return true;
	}
	Out = At;
	return false;
}

void UWurkitRideSubsystem::EndSession(UWorld& World, int32 SessionIdx, bool bPlaceAtExit)
{
	if (!Sessions.IsValidIndex(SessionIdx))
	{
		return;
	}
	FSession S = Sessions[SessionIdx];
	Sessions.RemoveAt(SessionIdx);
	APawn* Pawn = S.Pawn.Get();
	if (Pawn == nullptr || World == nullptr)
	{
		return;
	}
	Pawn->SetActorHiddenInGame(false);
	Pawn->SetActorEnableCollision(true);
	if (bPlaceAtExit)
	{
		FVector Exit;
		FindExitGround(World, Pawn->GetActorLocation(), Exit);
		Pawn->SetActorLocationAndRotation(Exit, Pawn->GetActorRotation(), false, nullptr, ETeleportType::TeleportPhysics);
	}
	if (ACharacter* Ch = Cast<ACharacter>(Pawn))
	{
		if (UCharacterMovementComponent* Move = Ch->GetCharacterMovement())
		{
			Move->Velocity = FVector::ZeroVector;
			Move->SetMovementMode(MOVE_Walking);
		}
	}
	UE_LOG(LogWurkitRides, Log, TEXT("Ride %s: visitor got off."),
		Rides.IsValidIndex(S.RideIdx) ? *Rides[S.RideIdx].Id : TEXT("?"));
}

void UWurkitRideSubsystem::Say(APlayerController* PC, int32 Key, const FString& Text)
{
	if (PC == nullptr || GEngine == nullptr)
	{
		return;
	}
	if (const FString* Prev = LastPrompt.Find(PC))
	{
		if (*Prev == Text)
		{
			return;
		}
	}
	LastPrompt.Add(PC, Text);
	if (Text.IsEmpty())
	{
		GEngine->AddOnScreenDebugMessage(Key, 0.05f, FColor::White, TEXT(""));
	}
	else
	{
		GEngine->AddOnScreenDebugMessage(Key, 3.f, FColor::Yellow, Text);
	}
}





