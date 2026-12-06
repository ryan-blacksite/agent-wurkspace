# layout/

Floor 1 of Agent Wurkspace, laid out from Kori's miami-hq set (comms repo `concepts/office-service/miami-hq`, image 07, the full-floor cutaway) and refined.

![Floor 1](floor1.jpg)

| File | What it is |
| --- | --- |
| `floor1.json` | The floor: rooms (with Unreal actor names), walls (solid, glass, window, core) and every placed piece. Bridget builds the Unreal level from this. |
| `make_layout.py` | Writes `floor1.json`. Change the layout here, not by hand. `python make_layout.py floor1.json` |
| `build_floor.py` | Builds and renders the floor in Blender from `floor1.json` with Katrina's photoreal pieces. `python build_floor.py OUT.png 1600 64 ../blender/katrina floor1.json ../blender/katrina/hq` (run with Blender's Python or the `bpy` module). |
| `make_minimap.py` / `minimap.svg` | A flat corner map drawn from the same file, as a reference for Max's minimap. Each room is a `<g id="map_<room id>">` with its actor name in `data-actor`. |

## The floor

Units are metres, Z up. The front (elevators, entrance) is -Y; the ocean side is +Y. The floor runs x -10..10, y -24..22.

- **Main floor:** a wide walnut-floored corridor down the middle (x -3.5..3.5), from reception at the front to the ocean window at the back.
- **Agent offices:** 4 m wide, 6.25 m deep, each with a glass front and door onto the main floor and solid walnut side and back walls. Left wing, front to back: Katrina, Trinity, Alex, Zane, Quinn, Max, Derek. Right wing: Eli, Taylor, Grady, Bridget, Kori.
- **Ryan's corner office:** front right, two window walls, built-in shelves, sofa corner by the glass.
- **Board room** and **huddle room:** back left. **Recharge Lounge:** back right.
- **Elevators** (front centre), **glass stairwell** (front left) and **reception** (two sofas facing each other).

Actor names follow `_shared/agent-wurkspace.md`: `office_<agent_id>`, `room_<id>`, `elevator`, `stairs`. Pieces use Katrina's catalog ids (`kt.furn.*`, `kt.decor.*`); `@conf_table` is a table sized per room.
