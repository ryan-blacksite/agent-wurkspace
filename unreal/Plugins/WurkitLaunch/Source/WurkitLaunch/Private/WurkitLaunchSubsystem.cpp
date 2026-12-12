#include "WurkitLaunchSubsystem.h"

#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "TimerManager.h"

DEFINE_LOG_CATEGORY_STATIC(LogWurkitLaunch, Log, All);

const FName UWurkitLaunchSubsystem::SpawnTag(TEXT("WurkitSpawn"));

namespace
{
	// Keep only what a spot name can hold, so nothing odd from a link reaches the game.
	FString Clean(const FString& In)
	{
		FString Out;
		for (const TCHAR C : In.ToLower())
		{
			if (FChar::IsAlnum(C) || C == TEXT('-')) { Out.AppendChar(C); }
			if (Out.Len() >= 40) { break; }
		}
		return Out;
	}

	// How the pawn may arrive a little after begin play: try every 0.1 s for up to 5 s.
	constexpr float RetryEvery = 0.1f;
	constexpr int32 MaxTries = 50;
}

bool UWurkitLaunchSubsystem::DoesSupportWorldType(const EWorldType::Type WorldType) const
{
	return WorldType == EWorldType::Game || WorldType == EWorldType::PIE;
}

FString UWurkitLaunchSubsystem::SpotFromCommandLine()
{
	const TCHAR* Cmd = FCommandLine::Get();

	FString Value;
	if (FParse::Value(Cmd, TEXT("Spawn="), Value))
	{
		return Clean(Value);
	}

	// Windows passes the whole link: wurkitoffice://enter?spawn=ceo-desk
	const FString Line(Cmd);
	const int32 At = Line.Find(TEXT("wurkitoffice://"), ESearchCase::IgnoreCase);
	if (At != INDEX_NONE)
	{
		const int32 Key = Line.Find(TEXT("spawn="), ESearchCase::IgnoreCase, ESearchDir::FromStart, At);
		if (Key != INDEX_NONE)
		{
			FString Rest = Line.Mid(Key + 6);
			int32 End = INDEX_NONE;
			for (int32 i = 0; i < Rest.Len(); ++i)
			{
				const TCHAR C = Rest[i];
				if (C == TEXT('&') || C == TEXT('"') || C == TEXT(' ') || C == TEXT('#')) { End = i; break; }
			}
			return Clean(End == INDEX_NONE ? Rest : Rest.Left(End));
		}
	}
	return FString();
}

void UWurkitLaunchSubsystem::OnWorldBeginPlay(UWorld& InWorld)
{
	Super::OnWorldBeginPlay(InWorld);

	Pending = SpotFromCommandLine();
	if (Pending.IsEmpty())
	{
		return;
	}
	UE_LOG(LogWurkitLaunch, Log, TEXT("Opened from a link: starting at spot '%s'"), *Pending);
	TriesLeft = MaxTries;
	TryPending();
}

void UWurkitLaunchSubsystem::TryPending()
{
	if (Pending.IsEmpty())
	{
		return;
	}
	if (GoToSpot(Pending))
	{
		Pending.Reset();
		return;
	}
	if (--TriesLeft <= 0)
	{
		UE_LOG(LogWurkitLaunch, Warning, TEXT("Spot '%s' not reached: no player, or no actor tagged %s + %s"),
			*Pending, *SpawnTag.ToString(), *Pending);
		Pending.Reset();
		return;
	}
	if (UWorld* World = GetWorld())
	{
		World->GetTimerManager().SetTimer(RetryTimer, this, &UWurkitLaunchSubsystem::TryPending, RetryEvery, false);
	}
}

bool UWurkitLaunchSubsystem::GoToSpot(const FString& SpotName)
{
	UWorld* World = GetWorld();
	const FString Name = Clean(SpotName);
	if (!World || Name.IsEmpty())
	{
		return false;
	}

	APlayerController* PC = World->GetFirstPlayerController();
	APawn* Pawn = PC ? PC->GetPawn() : nullptr;
	if (!Pawn)
	{
		return false;
	}

	const FName NameTag(*Name);
	for (TActorIterator<AActor> It(World); It; ++It)
	{
		AActor* Spot = *It;
		if (!Spot->ActorHasTag(SpawnTag) || !Spot->ActorHasTag(NameTag))
		{
			continue;
		}
		const FRotator Facing(0.f, Spot->GetActorRotation().Yaw, 0.f);
		// TeleportTo nudges the pawn to the nearest clear spot if a chair or desk is in the way.
		if (!Pawn->TeleportTo(Spot->GetActorLocation(), Facing))
		{
			UE_LOG(LogWurkitLaunch, Warning, TEXT("Spot '%s' is blocked; staying at the normal start"), *Name);
			return true;   // don't keep retrying a blocked spot
		}
		PC->SetControlRotation(Facing);
		UE_LOG(LogWurkitLaunch, Log, TEXT("Started at spot '%s' (%s)"), *Name, *Spot->GetActorLocation().ToString());
		return true;
	}
	return false;
}

void UWurkitLaunchSubsystem::Deinitialize()
{
	if (UWorld* World = GetWorld())
	{
		World->GetTimerManager().ClearTimer(RetryTimer);
	}
	Super::Deinitialize();
}

// Wurkit.GoTo ceo-desk  (for testing in Play In Editor or the packaged game's console)
static FAutoConsoleCommandWithWorldAndArgs GWurkitGoTo(
	TEXT("Wurkit.GoTo"),
	TEXT("Move the visitor to a named spot, for example: Wurkit.GoTo ceo-desk"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (!World || Args.Num() == 0) { return; }
		if (UWurkitLaunchSubsystem* Sub = World->GetSubsystem<UWurkitLaunchSubsystem>())
		{
			if (!Sub->GoToSpot(Args[0]))
			{
				UE_LOG(LogWurkitLaunch, Warning, TEXT("No spot named '%s' (or no player yet)"), *Args[0]);
			}
		}
	}));
