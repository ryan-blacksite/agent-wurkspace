# Wurkit Swim

Swimming and water play for the city. The city scripts build the water and set tags; this plugin
reads the tags and makes the water work for the visitor. It changes nothing in the level and saves
nothing: leaving the water puts the pawn back exactly as it was.

## Tags it reads

| Tag on an actor | What it means |
|---|---|
| `WurkSwim` | A hidden, no-collision box from the water surface (its top) down to the floor (its bottom). The visitor swims, floats and dives in it. |
| `WurkCurrent` + `i:<n>` | One point of a river's current chain, in order. Optional `speed:<cm/s>` (default 120). Chains are built by following `i:` order to the nearest next point, so two rivers that both number from 0 stay apart. A chain whose ends are close is a loop. |
| `WurkWaves` | A wave zone: the water surface over its footprint rises and falls, and swimmers with it. Optional `amp:<cm>` (default 50), `period:<s>` (8), `wavelength:<cm>` (1500), `phase:<deg>` (0). The actor's forward axis is the wave travel direction. |
| `WurkSurf` | A standing wave: a swimmer inside it rides on a board at its crest. Optional `speed:<cm/s>` (350); the actor's forward axis is the ride direction. |
| `WurkLadder` | Optional: a ladder the swimmer can climb out on (W or Space climbs, leaving the water at the top). |

## How it plays

- Walking into water deeper than a wade starts a swim; walking in the shallows stays walking.
- In the water the visitor floats at the waterline, dives with Ctrl or by looking down and swimming
  forward, and rises with Space or by looking up.
- At a beach edge, steps or a ladder they climb straight out; at any edge, jumping gets them out.
- A current carries them along its chain; a wave lifts and lowers them with the surface; a surf
  wave holds them on its crest on a board.

## Layout

- `WurkitSwim.uplugin` - plugin description, one runtime module, enabled by default.
- `Source/WurkitSwim/WurkitSwim.Build.cs` - module rules.
- `Source/WurkitSwim/Public/WurkitSwimTypes.h` - the water/wave/current/surf structs.
- `Source/WurkitSwim/Public/WurkitSwimSubsystem.h` - the world subsystem's interface.
- `Source/WurkitSwim/Private/WurkitSwimSubsystem.cpp` - finding the water and the swim logic.
- `Source/WurkitSwim/Private/WurkitSwimModule.cpp` - the module entry.
