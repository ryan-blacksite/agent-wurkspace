// Purpose: draws the corner map — panel, floor chips, office and room tiles, search rows, camera dot.
// Owns: stroke and text drawing only, in widget pixels. Input and game state live in the widget.
// Notes: colours come in on the view, so status colour rules stay in one place (the widget). Every
// rectangle is clamped by the map's own geometry; nothing is drawn outside the panel.

#include "WurkitMinimapPainter.h"

#include "Fonts/SlateFontInfo.h"
#include "Layout/Geometry.h"
#include "Rendering/DrawElements.h"
#include "Styling/CoreStyle.h"
#include "Styling/SlateBrush.h"

namespace
{
	const FLinearColor PanelColour(0.043f, 0.047f, 0.055f, 0.93f);
	const FLinearColor PanelBorderColour(0.17f, 0.19f, 0.22f, 0.95f);
	const FLinearColor MapColour(0.075f, 0.082f, 0.095f, 1.0f);
	const FLinearColor ChipColour(0.13f, 0.145f, 0.17f, 1.0f);
	const FLinearColor ChipCurrentColour(0.86f, 0.82f, 0.68f, 1.0f);
	const FLinearColor TextColour(0.82f, 0.85f, 0.89f, 1.0f);
	const FLinearColor MutedTextColour(0.55f, 0.58f, 0.63f, 1.0f);
	const FLinearColor HoverColour(1.0f, 1.0f, 1.0f, 0.95f);
	const FLinearColor CameraColour(0.45f, 0.85f, 1.0f, 1.0f);

	/** A plain white brush we tint per rectangle; no asset or editor style needed. */
	const FSlateBrush* SolidBrush()
	{
		static const FSlateColorBrush Brush(FLinearColor::White);
		return &Brush;
	}

	const FSlateFontInfo& SmallFont()
	{
		static const FSlateFontInfo Font = FCoreStyle::GetDefaultFontStyle(TEXT("Regular"), 8);
		return Font;
	}

	void DrawRect(FSlateWindowElementList& OutDrawElements, int32 Layer, const FGeometry& Geometry,
		const FBox2D& Rect, const FLinearColor& Colour)
	{
		const FVector2D Size = Rect.GetSize();
		if (Size.X < 0.5f || Size.Y < 0.5f)
		{
			return;
		}
		FSlateDrawElement::MakeBox(OutDrawElements, Layer,
			Geometry.ToPaintGeometry(Size, FSlateLayoutTransform(Rect.Min)),
			SolidBrush(), ESlateDrawEffect::None, Colour);
	}

	void DrawBorderedRect(FSlateWindowElementList& OutDrawElements, int32 Layer, const FGeometry& Geometry,
		const FBox2D& Rect, const FLinearColor& Fill, const FLinearColor& Border, float BorderWidth = 1.0f)
	{
		DrawRect(OutDrawElements, Layer, Geometry, Rect, Border);
		const FBox2D Inner(
			Rect.Min + FVector2D(BorderWidth, BorderWidth),
			Rect.Max - FVector2D(BorderWidth, BorderWidth));
		DrawRect(OutDrawElements, Layer + 1, Geometry, Inner, Fill);
	}

	void DrawText(FSlateWindowElementList& OutDrawElements, int32 Layer, const FGeometry& Geometry,
		const FVector2D& At, const FString& Text, const FSlateFontInfo& Font, const FLinearColor& Colour)
	{
		if (Text.IsEmpty())
		{
			return;
		}
		FSlateDrawElement::MakeText(OutDrawElements, Layer,
			Geometry.ToPaintGeometry(FVector2D(1.0f, 1.0f), FSlateLayoutTransform(At)),
			Text, Font, ESlateDrawEffect::None, Colour);
	}
} // namespace

int32 FWurkitMinimapPainter::Paint(const FWurkitMinimapView& View, const FGeometry& AllottedGeometry,
	FSlateWindowElementList& OutDrawElements, int32 LayerId)
{
	const FGeometry& Geometry = AllottedGeometry;
	int32 Layer = LayerId;

	// Panel.
	DrawBorderedRect(OutDrawElements, Layer, Geometry, View.Panel, PanelColour, PanelBorderColour);
	Layer += 2;

	// Floor picker.
	for (const FWurkitMinimapFloorChip& Chip : View.Chips)
	{
		const FLinearColor Fill = Chip.bIsCurrent ? ChipCurrentColour : (Chip.bHovered ? ChipColour * 1.6f : ChipColour);
		DrawBorderedRect(OutDrawElements, Layer, Geometry, Chip.Rect, Fill, PanelBorderColour);
		const FLinearColor NumberColour = Chip.bIsCurrent ? FLinearColor(0.06f, 0.07f, 0.08f) : (Chip.bHasGeometry ? TextColour : MutedTextColour);
		DrawText(OutDrawElements, Layer + 2, Geometry,
			Chip.Rect.Min + FVector2D(6.0f, 3.0f), FString::FromInt(Chip.Floor), SmallFont(), NumberColour);
	}
	Layer += 3;

	DrawText(OutDrawElements, Layer, Geometry,
		FVector2D(View.Map.Min.X, View.Map.Min.Y - 12.0f), View.FloorTitle, SmallFont(), MutedTextColour);
	Layer += 1;

	// Map floor and the tiles on it.
	DrawRect(OutDrawElements, Layer, Geometry, View.Map, MapColour);
	Layer += 1;

	for (const FWurkitMinimapTile& Tile : View.Tiles)
	{
		const FLinearColor Border = Tile.bHovered ? HoverColour : FLinearColor(0.02f, 0.02f, 0.02f, 0.9f);
		DrawBorderedRect(OutDrawElements, Layer, Geometry, Tile.Rect, Tile.Colour, Border, Tile.bHovered ? 2.0f : 1.0f);
		if (Tile.bShowLabel)
		{
			const FLinearColor LabelColour = Tile.Colour.GetLuminance() > 0.5f
				? FLinearColor(0.06f, 0.07f, 0.08f)
				: MutedTextColour;
			DrawText(OutDrawElements, Layer + 2, Geometry,
				Tile.Rect.Min + FVector2D(2.0f, 1.0f), Tile.Label, SmallFont(), LabelColour);
		}
	}
	Layer += 3;

	// Where the camera is.
	if (View.bHasCamera)
	{
		const FBox2D Dot(View.CameraPoint - FVector2D(4.0f, 4.0f), View.CameraPoint + FVector2D(4.0f, 4.0f));
		DrawBorderedRect(OutDrawElements, Layer, Geometry, Dot, CameraColour, FLinearColor(0.02f, 0.03f, 0.04f));
	}
	Layer += 2;

	// Search results.
	for (const FWurkitMinimapMatchRow& Row : View.MatchRows)
	{
		DrawBorderedRect(OutDrawElements, Layer, Geometry, Row.Rect, ChipColour, PanelBorderColour);
		DrawText(OutDrawElements, Layer + 2, Geometry,
			Row.Rect.Min + FVector2D(4.0f, 2.0f), Row.Label, SmallFont(), TextColour);
	}
	if (View.MatchRows.Num() > 0)
	{
		Layer += 3;
	}

	// Search line or a plain hint, and any note about missing data.
	const FString FooterText = View.SearchText.IsEmpty()
		? FString(TEXT("Click a room or office to go there"))
		: FString::Printf(TEXT("Search: %s"), *View.SearchText);
	DrawText(OutDrawElements, Layer, Geometry,
		FVector2D(View.Panel.Min.X + 10.0f, View.Panel.Max.Y - 16.0f), FooterText, SmallFont(),
		View.SearchText.IsEmpty() ? MutedTextColour : TextColour);
	Layer += 1;

	if (!View.Note.IsEmpty())
	{
		DrawText(OutDrawElements, Layer, Geometry,
			View.Map.Min + FVector2D(6.0f, 6.0f), View.Note, SmallFont(), FLinearColor(1.0f, 0.62f, 0.45f));
		Layer += 1;
	}

	return Layer + 1;
}
