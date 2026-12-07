// Purpose: the corner map as a widget: lays it out in the bottom-right corner, turns clicks into
// floor changes and jump requests, and takes typed names for quick-jump.
// Owns: layout, hover, search and click routing. Drawing is in the painter, game state in the
// subsystem, and the camera glide in Bridget's controller.
// Notes: keyboard focus is taken on click so typing filters the map. The widget works without a
// Blueprint: it gives itself a canvas root if it has none.
#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "WurkitMinimapPainter.h"
#include "WurkitMinimapWidget.generated.h"

class UWurkitMinimapSubsystem;

UCLASS()
class WURKITMINIMAP_API UWurkitMinimapWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	UWurkitMinimapWidget(const FObjectInitializer& ObjectInitializer);

	/** Called by the subsystem when it creates the widget. */
	void SetSubsystem(UWurkitMinimapSubsystem* InSubsystem);

	/** Filters the map and the jump list by agent name, office name or room name. */
	UFUNCTION(BlueprintCallable, Category = "Wurkit Minimap")
	void SetSearchQuery(const FString& Query);

	UFUNCTION(BlueprintPure, Category = "Wurkit Minimap")
	FString GetSearchQuery() const { return SearchQuery; }

	/** Jumps to the first search match, if there is one. */
	UFUNCTION(BlueprintCallable, Category = "Wurkit Minimap")
	bool JumpToFirstMatch();

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual void NativeConstruct() override;
	virtual void NativeDestruct() override;
	virtual void NativeTick(const FGeometry& AllottedGeometry, float InDeltaTime) override;
	virtual int32 NativePaint(const FPaintArgs& Args, const FGeometry& AllottedGeometry,
		const FSlateRect& MyCullingRect, FSlateWindowElementList& OutDrawElements, int32 LayerId,
		const FWidgetStyle& InWidgetStyle, bool bParentEnabled) const override;
	virtual FReply NativeOnMouseMove(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent) override;
	virtual FReply NativeOnMouseButtonDown(const FGeometry& InGeometry, const FPointerEvent& InMouseEvent) override;
	virtual FReply NativeOnKeyChar(const FGeometry& InGeometry, const FCharacterEvent& InCharacterEvent) override;
	virtual FReply NativeOnKeyDown(const FGeometry& InGeometry, const FKeyEvent& InKeyEvent) override;

	UFUNCTION()
	void HandleStateChanged();

	UFUNCTION()
	void HandleFloorChanged(int32 Floor);

private:
	/** Works out the panel, the map, every tile and every floor chip for the current state. */
	void BuildView(const FVector2D& WidgetSize);

	/** Status colours, with unlit offices dimmed. Matches the contract's status presentation. */
	FLinearColor ColourForOffice(const FWurkitMinimapOffice& Office) const;

	TArray<FWurkitMinimapMatchRow> FindMatches();
	bool HandleClickAt(const FVector2D& LocalPosition);
	bool UpdateHover(const FVector2D& LocalPosition);
	void UpdateCameraMarker();
	UWurkitMinimapSubsystem* GetMinimap();
	void Subscribe(UWurkitMinimapSubsystem* Minimap);

	UPROPERTY(Transient)
	TObjectPtr<UWurkitMinimapSubsystem> Minimap;

	FWurkitMinimapView View;
	FString SearchQuery;
	FString HoveredAgentId;
	FString HoveredRoomId;
	FVector2D LastWidgetSize = FVector2D::ZeroVector;
	bool bViewDirty = true;

	bool bHasLayoutCache = false;
	FVector2D CachedFootprintMin = FVector2D::ZeroVector;
	FVector2D CachedFootprintMax = FVector2D::ZeroVector;
	FBox2D CachedMapRect;
	FVector2D LastCameraWorld = FVector2D(FLT_MAX, FLT_MAX);
};
