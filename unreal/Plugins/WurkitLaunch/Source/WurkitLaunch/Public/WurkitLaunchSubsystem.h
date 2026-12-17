// Start the visitor at a named spot when the office is opened from a link.
//
// The chat dashboard's "Enter the 3D office" button opens wurkitoffice://enter?spawn=ceo-desk.
// Scripts/register_launch_link.ps1 tells Windows to hand that link to the game, which ends up on
// the command line either as the link itself or as -Spawn=ceo-desk. On begin play this subsystem
// reads the spot's name, finds the actor tagged WurkitSpawn and that name (Scripts/launch_spawn_points.py
// places them), and moves player 0 there, facing the way the spot faces.
//
// With no spot on the command line nothing changes: the level's normal player start is used.
// For testing in the editor: the console command  Wurkit.GoTo ceo-desk
#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "WurkitLaunchSubsystem.generated.h"

UCLASS()
class WURKITLAUNCH_API UWurkitLaunchSubsystem : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual void OnWorldBeginPlay(UWorld& InWorld) override;
	virtual void Deinitialize() override;

	/** Moves player 0 to the spot with this name. False if there is no such spot or no player yet. */
	UFUNCTION(BlueprintCallable, Category = "Wurkit Launch")
	bool GoToSpot(const FString& SpotName);

	/** The spot named on the command line, or empty. Only letters, digits and dashes are kept. */
	UFUNCTION(BlueprintPure, Category = "Wurkit Launch")
	static FString SpotFromCommandLine();

	/** The tag every spot carries next to its own name. */
	static const FName SpawnTag;

protected:
	virtual bool DoesSupportWorldType(const EWorldType::Type WorldType) const override;

private:
	void TryPending();

	FString Pending;
	int32 TriesLeft = 0;
	FTimerHandle RetryTimer;
};
