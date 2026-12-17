// Setup, actor discovery, the tick order and the hint line shared by the movers.

#include "WurkitMoversSubsystem.h"

#include "WurkitMoversTypes.h"
#include "Components/ActorComponent.h"
#include "Components/PrimitiveComponent.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Text/STextBlock.h"

DEFINE_LOG_CATEGORY_STATIC(LogWurkitMoversSetup, Log, All);

#define LOCTEXT_NAMESPACE "WurkitMovers"

bool UWurkitMoversSubsystem::DoesSupportWorldType(const EWorldType::Type WorldType) const
{
	return WorldType == EWorldType::Game || WorldType == EWorldType::PIE;
}

TStatId UWurkitMoversSubsystem::GetStatId() const
{
	RETURN_QUICK_DECLARE_CYCLE_STAT(UWurkitMoversSubsystem, STATGROUP_Tickables);
}

void UWurkitMoversSubsystem::OnWorldBeginPlay(UWorld& InWorld)
{
	Super::OnWorldBeginPlay(InWorld);

	FindMovers(InWorld);
	AddHintWidget();
	UE_LOG(LogWurkitMoversSetup, Log, TEXT("WurkitMovers ready: %d escalators, %d elevators, %d doors."),
		Escalators.Num(), Elevators.Num(), Doors.Num());
}

void UWurkitMoversSubsystem::Deinitialize()
{
	RemoveHintWidget();
	Escalators.Reset();
	Elevators.Reset();
	Doors.Reset();
	Super::Deinitialize();
}

void UWurkitMoversSubsystem::FindMovers(UWorld& World)
{
	Escalators.Reset();
	Elevators.Reset();
	Doors.Reset();

	TArray<AActor*> EscalatorActors;
	TArray<AActor*> EscalatorPoints;
	TArray<AActor*> ElevatorActors;
	TArray<AActor*> ElevatorCars;
	TArray<AActor*> ElevatorStops;
	TArray<AActor*> ElevatorButtons;
	TArray<AActor*> DoorActors;

	for (TActorIterator<AActor> It(&World); It; ++It)
	{
		AActor* Actor = *It;
		if (Actor == nullptr)
		{
			continue;
		}
		if (Actor->ActorHasTag(WurkitMovers::TagEscalator))
		{
			EscalatorActors.Add(Actor);
		}
		if (Actor->ActorHasTag(WurkitMovers::TagEscalatorPoint))
		{
			EscalatorPoints.Add(Actor);
		}
		if (Actor->ActorHasTag(WurkitMovers::TagElevator))
		{
			ElevatorActors.Add(Actor);
		}
		if (Actor->ActorHasTag(WurkitMovers::TagElevatorCar))
		{
			ElevatorCars.Add(Actor);
		}
		// The contract only names stop:<n> points, so a bare stop:<n> tag counts as a stop too.
		bool bStopTag = false;
		for (const FName& Tag : Actor->Tags)
		{
			if (Tag.ToString().StartsWith(TEXT("stop:"), ESearchCase::IgnoreCase))
			{
				bStopTag = true;
				break;
			}
		}
		if (Actor->ActorHasTag(WurkitMovers::TagElevatorButton))
		{
			ElevatorButtons.Add(Actor);
		}
		else if (Actor->ActorHasTag(WurkitMovers::TagElevatorStop) || bStopTag)
		{
			ElevatorStops.Add(Actor);
		}
		if (Actor->ActorHasTag(WurkitMovers::TagDoor))
		{
			DoorActors.Add(Actor);
		}
	}

	BuildEscalators(EscalatorActors, EscalatorPoints);
	BuildElevators(ElevatorActors, ElevatorCars, ElevatorStops, ElevatorButtons);
	BuildDoors(DoorActors);
}

void UWurkitMoversSubsystem::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);

	UWorld* World = GetWorld();
	APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
	APawn* Pawn = PC ? PC->GetPawn() : nullptr;
	if (Pawn == nullptr)
	{
		ShowHint(FText::GetEmpty());
		return;
	}

	TickEscalators(DeltaTime);
	TickElevators(DeltaTime, *Pawn, *PC);
	TickDoors(DeltaTime, *Pawn);
}

bool UWurkitMoversSubsystem::BelongsTo(const AActor* Actor, const AActor* Owner)
{
	if (Actor == nullptr || Owner == nullptr)
	{
		return false;
	}
	for (const AActor* It = Actor; It != nullptr; It = It->GetAttachParentActor())
	{
		if (It == Owner)
		{
			return true;
		}
	}
	return false;
}

void UWurkitMoversSubsystem::MakeMovable(AActor* Actor)
{
	if (Actor == nullptr)
	{
		return;
	}
	TInlineComponentArray<UPrimitiveComponent*> Components(Actor);
	for (UPrimitiveComponent* Component : Components)
	{
		if (Component != nullptr && Component->Mobility != EComponentMobility::Movable)
		{
			Component->SetMobility(EComponentMobility::Movable);
		}
	}
}

// ---------------------------------------------------------------- hint line

void UWurkitMoversSubsystem::AddHintWidget()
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

void UWurkitMoversSubsystem::RemoveHintWidget()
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

void UWurkitMoversSubsystem::ShowHint(const FText& Text)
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
