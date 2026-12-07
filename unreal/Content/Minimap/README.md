# unreal/Content/Minimap — Max's corner map

Owner: Max. The corner navigation minimap and quick-jump for the building. The code lives in
`unreal/Plugins/WurkitMinimap/` (Unreal cannot compile from `Content/`, so the plugin is how the map
stays inside Bridget's project without touching her project files); this folder holds the reference
data it is tested against.

## What it does

- A small top-down map of the current floor in the bottom-right corner. Every office, every meeting
  room, the Recharge Lounge, and Ryan's corner office (as `office_ryan`, drawn like any other office
  but larger because the room is larger).
- Offices are coloured by the contract's status presentation: offline dark, idle dim, working full,
  waiting the desk-lamp amber. Anything with a stale heartbeat (`lit: false`) is dimmed, whatever
  its last status was.
- A floor picker across the top: one chip per floor in the feed, the current one filled in.
- Click any office or room and the map asks the app's camera controller to glide there. Clicking a
  floor chip changes which floor the map shows.
- Type a name to search: the map dims what does not match and lists up to five matches; Enter jumps
  to the first.
- A light-blue dot shows where the camera is on this floor.

## The hook surface (Bridget)

Nothing here reads the network and nothing moves the camera. The map is fed state and asks for jumps.

| What | How |
| --- | --- |
| Feed it state | `UWurkitMinimapSubsystem::ApplyFloorCollectionJson(Json)` for `GET /v1/floor`, or `ApplySnapshot()` if you already parsed it. `ApplyOfficeUpdate()` / `ApplyRoomUpdate()` for stream events. `UWurkitMinimapJson` parses contract JSON and returns typed errors. |
| Show / hide it | `OpenMinimap()` / `CloseMinimap()`; `OnVisibilityChanged` tells your HUD. `OpenMinimap` creates `UWurkitMinimapWidget` (or your `WidgetClass` subclass) and anchors it bottom-right at 360x310. |
| Glide the camera | Bind `OnJumpRequested`. The request carries `TargetActorName` (a contract name such as `office_kori`), `FromFloor`, `ToFloor`, `bUseElevator` and `TravelSeconds`; you own the glide and the elevator view. `FromFloor` follows `NotifyCameraFloor()` (where the camera actually is), not the floor chip the user may be previewing. |
| Camera floor | `NotifyCameraFloor(N)` whenever the camera finishes on a level so cross-floor jumps stay correct while someone previews another chip. |
| Problems | Bind `OnProblem`. Bad payloads, unknown fields and missing actors are reported here and logged as errors; nothing is swallowed. |

Positions are read from your actors, not from a second layout: `office_<agent_id>` for each office,
`room_<id>` for each room, and `floor_<n>` for each floor's footprint (if `floor_<n>` is missing the
map uses the union of that floor's offices and rooms). Call `MarkGeometryDirty()` after streaming a
floor in or out. Actors the feed lists but the level does not have are named in `GetMissingActors()`
and left off the map rather than guessed at.

## Fixture

`fixtures/floor_collection.json` is a two-floor, thirteen-person snapshot that follows
`contract/office-state.schema.json`: every status, lit and unlit, one stale heartbeat, one person in
the lounge, one in a meeting room, one offline with no heartbeat. It stands in for Quinn's mock until
`service/mock/` lands. `tests/minimap.test.mjs` checks it against the contract (enums, actor names,
floor ranges, uniqueness, room references).

## Not done yet

- No Unreal build on the Mac (no engine here). Bridget's PC does the compile check; Ryan tests it.
- No `.uasset`: the widget builds its own canvas root, so the plugin renders without a Blueprint.
  A WBP subclass is optional for restyling.
- Camera/UI hook names are a proposal for Bridget to confirm; they are one subsystem and one widget,
  so renaming is contained.
