# layout/

Floor 1 of Agent Wurkspace, laid out from Ryan's own floor sketch (Dec 6). Grady sits in the bigger east office next to Trinity; the smaller east office is open for the next hire.

![Floor 1](floor1.jpg)

| File | What it is |
| --- | --- |
| `floor1.json` | The floor: rooms (with Unreal actor names), walls (solid, glass, window, core) and every placed piece. Bridget builds the Unreal level from this. |
| `make_layout.py` | Writes `floor1.json`. Change the layout here, not by hand. `python make_layout.py floor1.json` |
| `build_floor.py` | Builds and renders the floor in Blender from `floor1.json` with Katrina's photoreal pieces. `python build_floor.py OUT.png 1600 64 ../blender/katrina floor1.json ../blender/katrina/hq` (run with Blender's Python or the `bpy` module). |
| `make_minimap.py` / `minimap.svg` | A flat corner map drawn from the same file, as a reference for Max's minimap. Entrance at the top, ocean at the bottom, like Ryan's sketch. Each room is a `<g id="map_<room id>">` with its actor name in `data-actor`. |

## The floor

Units are metres, Z up. The street side (entrance) is -Y; the ocean side is +Y. The floor runs x -13.5..13.5, y -15..15.

- **Street side, left to right:** board room, reception (entrance from the street, reception counter), kitchen (counter and island), lounge.
- **Lift:** one lift on the left, opening onto the front hall. The hall in front of it stays open.
- **Stairs:** an enclosed switchback stairwell in the break room's left corner (the kitchen's reception side), entered from the kitchen by a doorway at the hall end. The stairs room carries its treads as `boxes`, so Blender and Unreal build the same thing.
- **Main floor:** a corridor down the middle (x -6.85..-1.9) from the front hall to an ocean-view seating nook at the back.
- **Agent offices:** about 6.6 m deep and 4.4 m wide, glass front and door onto the corridor, solid walnut side and back walls.
  - Left column, street to ocean: Kori, Alex, Quinn, Katrina.
  - Middle column: Bridget, Max, Zane, Derek.
  - East side: an open office (smaller, by the lounge), then Trinity and Grady side by side off the east hall.
- **Ocean side:** Eli's executive office (bottom left, two window walls, angled glass front), Taylor's exec assistant office (bottom middle), and Ryan's CEO corner office (bottom right, east and ocean window walls). Ryan's office is reached through Taylor's.

Rooms that aren't rectangles (Eli, Taylor, Ryan) carry a `poly` outline; `rect` is their bounding box. Actor names follow `_shared/agent-wurkspace.md`: `office_<agent_id>`, `office_open`, `room_<id>`, `elevator`. Pieces use Katrina's catalog ids (`kt.furn.*`, `kt.decor.*`); `@conf_table` and `@counter` are sized per room.
