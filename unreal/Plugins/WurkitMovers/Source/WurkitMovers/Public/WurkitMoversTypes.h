// The actor tags the movers plugin reads, and small helpers for reading them.
//
// The tags come from the "Everything works" contract in Jobs/SWARM.md:
//   Movers: WurkEscalator with two end points, WurkElevator with a car and stop:<n>
//   points, WurkDoor on doors.
//
// One tag per line is read as "<prefix><value>":
//   i:<n>        which escalator end this point is (0 first).
//   stop:<n>     the floor number of a lift stop, button or floor.
//   speed:<n>    how fast, in cm/s, an escalator or lift moves.
//   esc:<id>     ties escalator points to their escalator.
//   lift:<id>    ties a car, its stops and its buttons to their elevator.
#pragma once

#include "CoreMinimal.h"

namespace WurkitMovers
{
	inline const FName TagEscalator(TEXT("WurkEscalator"));
	inline const FName TagEscalatorPoint(TEXT("WurkEscalatorPoint"));
	inline const FName TagElevator(TEXT("WurkElevator"));
	inline const FName TagElevatorCar(TEXT("WurkElevatorCar"));
	inline const FName TagElevatorStop(TEXT("WurkElevatorStop"));
	inline const FName TagElevatorButton(TEXT("WurkElevatorButton"));
	inline const FName TagDoor(TEXT("WurkDoor"));

	inline const FName TagDoorSlide(TEXT("door:slide"));
	inline const FName TagDoorSlideBack(TEXT("door:slide-"));
	inline const FName TagDoorHingeBack(TEXT("door:hinge-"));
	inline const FName TagDoorHingeFront(TEXT("door:hinge+"));

	inline const TCHAR* PrefixIndex = TEXT("i:");
	inline const TCHAR* PrefixStop = TEXT("stop:");
	inline const TCHAR* PrefixSpeed = TEXT("speed:");
	inline const TCHAR* PrefixEscalatorId = TEXT("esc:");
	inline const TCHAR* PrefixElevatorId = TEXT("lift:");

	/** The value after a "<prefix><value>" tag, or false when no tag starts with the prefix. */
	inline bool TagValue(const TArray<FName>& Tags, const TCHAR* Prefix, FString& Out)
	{
		const FString PrefixString(Prefix);
		for (const FName& Tag : Tags)
		{
			const FString TagText = Tag.ToString();
			if (TagText.StartsWith(PrefixString, ESearchCase::IgnoreCase))
			{
				Out = TagText.Mid(PrefixString.Len());
				return !Out.IsEmpty();
			}
		}
		return false;
	}

	/** The number after a "<prefix><n>" tag, or false when there is none or it isn't a number. */
	inline bool TagInt(const TArray<FName>& Tags, const TCHAR* Prefix, int32& Out)
	{
		FString Value;
		if (!TagValue(Tags, Prefix, Value) || !Value.IsNumeric())
		{
			return false;
		}
		Out = FCString::Atoi(*Value);
		return true;
	}
}
