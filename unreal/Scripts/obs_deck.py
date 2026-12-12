"""Job 62, obs_deck: a glass sky lounge and observation terrace on the landmark supertall.

Ryan (Dec 12): "the stupid-tall building in the middle of the city ... with a hangout area at the top."
Adds a two-storey, enterable sky lounge, walk-round terrace, lit spire and a street-level arrival pavilion at
city_plan.OBS_TOWER_BLOCK (C-N1). The existing 600 m tower is never moved or rebuilt; the measured crown tip is
logged, and the new lounge is set above it. Run: py "Scripts/obs_deck.py"
"""
import importlib
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_plan as CP  # noqa: E402
import district_plan as DP  # noqa: E402
import city_clear as CC  # noqa: E402

for _module in (CP, DP, CC):
    importlib.reload(_module)

P = "obsx_"
FOLDER = "City/ObsDeck"
LOG = []
EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
CUBE = "/Engine/BasicShapes/Cube"
MATERIALS = {
    "glass": "/Game/City/RealBuildings/M_RB_Glass",
    "stone": "/Game/City/RealBuildings/M_RB_DarkStone",
    "metal": "/Game/City/RealBuildings/M_RB_LightMetal",
    "glow": "/Game/City/RealBuildings/M_RB_CrownGlow",
    "lobby_glass": "/Game/City/RealBuildings/M_RB_LobbyGlass",
    "lantern": "/Game/City/RealBuildings/M_RB_Lantern",
    "pavers": "/Game/City/RealBuildings/M_RB_Pavers",
}


def log(message):
    LOG.append(str(message))
    unreal.log("obs_deck: " + str(message))


def tag(actor, label):
    actor.set_actor_label(P + label)
    actor.set_folder_path(FOLDER)
    return actor


def box(label, x0, x1, y0, y1, z0, z1, material, glass=False):
    """Place a centred engine cube from world-space bounds; all dimensions are checked before this call."""
    x0, x1 = sorted((float(x0), float(x1)))
    y0, y1 = sorted((float(y0), float(y1)))
    z0, z1 = sorted((float(z0), float(z1)))
    if min(x1 - x0, y1 - y0, z1 - z0) <= 0.0:
        raise ValueError(f"degenerate box {label}: {(x0, x1, y0, y1, z0, z1)}")
    actor = EA.spawn_actor_from_object(unreal.load_asset(CUBE),
        unreal.Vector((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0), unreal.Rotator())
    if actor is None:
        raise RuntimeError(f"could not spawn box {label}")
    actor.set_actor_scale3d(unreal.Vector((x1 - x0) / 100.0, (y1 - y0) / 100.0, (z1 - z0) / 100.0))
    component = actor.static_mesh_component
    component.set_material(0, material)
    component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION if glass else unreal.CollisionEnabled.QUERY_AND_PHYSICS)
    if glass:
        component.set_editor_property("cast_shadow", False)
    tag(actor, label)
    return actor


def text(label, words, x, y, z, yaw, size, color):
    actor = EA.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                      unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    if actor is None:
        raise RuntimeError(f"could not spawn sign {label}")
    comp = actor.text_render
    comp.set_editor_property("text", words)
    comp.set_editor_property("world_size", size)
    comp.set_editor_property("text_render_color", color)
    try:
        comp.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        comp.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as exc:  # noqa: BLE001
        log(f"{label}: text alignment unavailable: {exc}")
    tag(actor, label)


def run():
    removed = 0
    for actor in EA.get_all_level_actors():
        if actor.get_actor_label().startswith(P):
            EA.destroy_actor(actor)
            removed += 1
    log(f"destroyed {removed} previous {P} actors")

    loaded = {}
    for key, path in MATERIALS.items():
        material = unreal.load_asset(path)
        if material is None:
            raise RuntimeError(f"required material missing: {path}")
        loaded[key] = material
    if unreal.load_asset(CUBE) is None:
        raise RuntimeError(f"required engine mesh missing: {CUBE}")

    block = DP.OBS_TOWER_BLOCK
    x0, x1, y0, y1 = CP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    log(f"{block} block {x0:.0f}..{x1:.0f}, {y0:.0f}..{y1:.0f}; landmark centre {cx:.0f}, {cy:.0f}")
    clear = CC.Clearance(own_prefix=P, log=log)
    roof_z = clear.ground(cx, cy, CP.G + 61000.0)
    if roof_z is None:
        raise RuntimeError(f"could not measure the existing landmark roof at {cx:.0f}, {cy:.0f}")
    log(f"existing landmark crown tip trace z={roof_z:.1f} cm (plan roof {CP.G + 60000.0:.1f} cm; no existing actors changed)")

    # Keep the deck above the measured tip so the old spire, beacon and crown remain intact.
    deck_z = max(roof_z + 80.0, CP.G + 60080.0)
    terrace_w = 4800.0
    terrace_box = (cx - terrace_w / 2.0, cx + terrace_w / 2.0, cy - terrace_w / 2.0,
                   cy + terrace_w / 2.0, deck_z - 40.0, deck_z + 3910.0)
    if clear.is_clear(*terrace_box, what="two-storey sky lounge and observation terrace"):
        clear.claim(*terrace_box)
        # Terrace deck, recessed pavilion and two full-height glazed storeys, each 3.8 m floor to floor.
        box("terrace_deck", cx - 2400, cx + 2400, cy - 2400, cy + 2400, deck_z - 40, deck_z,
            loaded["stone"])
        box("lounge_floor_lower", cx - 1550, cx + 1550, cy - 1550, cy + 1550, deck_z + 0.5, deck_z + 20,
            loaded["pavers"])
        box("lounge_floor_upper", cx - 1550, cx + 1550, cy - 1550, cy + 1550, deck_z + 380.5, deck_z + 400,
            loaded["pavers"])
        box("lounge_roof", cx - 1550, cx + 1550, cy - 1550, cy + 1550, deck_z + 760, deck_z + 800,
            loaded["metal"])
        # Clear 4 m doorway on the south face of each floor; transparent panels are non-blocking for walking.
        for floor, base in (("lower", deck_z + 20), ("upper", deck_z + 400)):
            top = base + 360
            for side, xa, xb in (("west", cx - 1550, cx - 205), ("east", cx + 205, cx + 1550)):
                box(f"glass_{floor}_south_{side}", xa, xb, cy - 1550, cy - 1490, base, top,
                    loaded["glass"], glass=True)
            box(f"glass_{floor}_north", cx - 1490, cx + 1490, cy + 1490, cy + 1550, base, top,
                loaded["glass"], glass=True)
            for side, xa, xb in (("west", cx - 1550, cx - 1490), ("east", cx + 1490, cx + 1550)):
                box(f"glass_{floor}_{side}", xa, xb, cy - 1490, cy + 1490, base, top,
                    loaded["glass"], glass=True)
        # A continuous clear glass wind screen protects the walk-round terrace while preserving the view.
        for side, bounds in (("south", (cx - 2400, cx + 2400, cy - 2400, cy - 2340)),
                             ("north", (cx - 2400, cx + 2400, cy + 2340, cy + 2400)),
                             ("west", (cx - 2400, cx - 2340, cy - 2340, cy + 2340)),
                             ("east", (cx + 2340, cx + 2400, cy - 2340, cy + 2340))):
            box("terrace_glass_" + side, *bounds, deck_z, deck_z + 180, loaded["glass"], glass=True)
        # Dark brushed-metal mullions, a slim coping and two lit reveal bands articulate the curtain wall.
        for floor, base in (("lower", deck_z + 20), ("upper", deck_z + 400)):
            for side in (-1, 1):
                for i in range(7):
                    offset = -1500 + i * 500
                    x = cx + offset
                    y = cy + side * 1520
                    if side != -1 or i != 3:  # keep the south-facing doorway fully open
                        box(f"mullion_{floor}_n_{side}_{i}", x - 4, x + 4, y - 25, y + 25,
                            base, base + 360, loaded["metal"])
                    x = cx + side * 1520
                    y = cy + offset
                    if i not in (0, 6):
                        box(f"mullion_{floor}_e_{side}_{i}", x - 25, x + 25, y - 4, y + 4,
                            base, base + 360, loaded["metal"])
            for side, xa, xb, ya, yb in (
                    ("south_west", cx - 1550, cx - 205, cy - 1560, cy - 1480),
                    ("south_east", cx + 205, cx + 1550, cy - 1560, cy - 1480),
                    ("north", cx - 1490, cx + 1490, cy + 1480, cy + 1560),
                    ("west", cx - 1560, cx - 1480, cy - 1490, cy + 1490),
                    ("east", cx + 1480, cx + 1560, cy - 1490, cy + 1490)):
                box(f"reveal_{floor}_{side}", xa, xb, ya, yb, base + 330, base + 340, loaded["glow"])
        box("roof_coping", cx - 1600, cx + 1600, cy - 1600, cy + 1600, deck_z + 800, deck_z + 830,
            loaded["metal"])
        # A real bar, standing-height counter, back counter, and six intimate conversation groups.
        box("sky_bar_front", cx - 850, cx + 850, cy + 720, cy + 790, deck_z + 100, deck_z + 210,
            loaded["stone"])
        box("sky_bar_counter", cx - 900, cx + 900, cy + 690, cy + 820, deck_z + 210, deck_z + 225,
            loaded["metal"])
        box("sky_bar_back", cx - 820, cx + 820, cy + 1050, cy + 1110, deck_z + 100, deck_z + 270,
            loaded["metal"])
        for idx, (dx, dy) in enumerate(((-900, -760), (0, -760), (900, -760), (-900, 200), (0, 200), (900, 200))):
            sx, sy = cx + dx, cy + dy
            box(f"seating_{idx}_sofa", sx - 135, sx + 135, sy - 55, sy + 55, deck_z + 20, deck_z + 105,
                loaded["stone"])
            box(f"seating_{idx}_table", sx - 80, sx + 80, sy + 95, sy + 195, deck_z + 20, deck_z + 65,
                loaded["metal"])
        # A compact stair core connects the lounge floors; the 2 m south opening stays unobstructed.
        box("stair_core_west", cx - 1320, cx - 1250, cy - 1000, cy + 1000, deck_z + 20, deck_z + 365,
            loaded["metal"])
        box("stair_core_east", cx - 970, cx - 900, cy - 1000, cy + 1000, deck_z + 20, deck_z + 365,
            loaded["metal"])
        for i in range(18):
            z = deck_z + 25 + i * 19
            y = cy - 900 + i * 105
            x = cx - 1110 + (i % 2) * 350
            box(f"stair_tread_{i:02d}", x - 165, x + 165, y - 55, y + 55, z, z + 8, loaded["pavers"])
        # Spire rises 32 m above the new roof, with a bright aviation beacon and restrained luminous collars.
        box("spire_base", cx - 150, cx + 150, cy - 150, cy + 150, deck_z + 830, deck_z + 900, loaded["metal"])
        box("spire_lower", cx - 65, cx + 65, cy - 65, cy + 65, deck_z + 900, deck_z + 2400, loaded["metal"])
        box("spire_upper", cx - 25, cx + 25, cy - 25, cy + 25, deck_z + 2400, deck_z + 3800, loaded["metal"])
        for idx, z in enumerate((deck_z + 1250, deck_z + 2300, deck_z + 3600)):
            box(f"spire_light_{idx}", cx - 150, cx + 150, cy - 150, cy + 150, z, z + 28, loaded["glow"])
        box("spire_beacon", cx - 60, cx + 60, cy - 60, cy + 60, deck_z + 3800, deck_z + 3910,
            loaded["glow"])
        text("sky_lounge_sign", "OBSERVATION LOUNGE", cx, cy - 1570, deck_z + 570, 270.0, 88,
             unreal.Color(r=240, g=246, b=255, a=255))
        log(f"rooftop: two enterable storeys, 48 m terrace, bar, six seating groups, stair and 39 m lit spire; floor z {deck_z:.1f}")
    else:
        log("rooftop: skipped because its complete placement volume is occupied")

    # Arrival pavilion on the south street frontage. If the built podium occupies this, leave it untouched.
    lobby_x = (cx - 1500, cx + 1500)
    lx = (lobby_x[0] + lobby_x[1]) / 2.0
    lobby_y = (y0, y0 + 900.0)
    ly = (lobby_y[0] + lobby_y[1]) / 2.0
    lobby_z = clear.ground(lx, ly, CP.G + 500.0)
    if lobby_z is None or not CP.G - 40.0 <= lobby_z <= CP.G + 60.0:
        log(f"arrival: skipped; street-level ground trace at {lx:.0f},{ly:.0f} returned {lobby_z}")
    else:
        lobby = (lobby_x[0], lobby_x[1], lobby_y[0], lobby_y[1], lobby_z, lobby_z + 640)
        if clear.is_clear(*lobby, what="street-level observation deck arrival pavilion"):
            clear.claim(*lobby)
            box("arrival_floor", lobby[0], lobby[1], lobby[2], lobby[3], lobby_z, lobby_z + 25, loaded["pavers"])
            box("arrival_roof", lobby[0], lobby[1], lobby[2], lobby[3], lobby_z + 590, lobby_z + 640,
                loaded["metal"])
            for label, xx in (("west", lobby[0]), ("east", lobby[1])):
                for yy in (lobby[2], lobby[3]):
                    box(f"arrival_pier_{label}_{int(yy)}", xx - 35, xx + 35, yy - 35, yy + 35, lobby_z + 25,
                        lobby_z + 590, loaded["metal"])
            for label, bounds in (("north", (lobby[0] + 35, lobby[1] - 35, lobby[3] - 35, lobby[3])),
                                  ("west", (lobby[0], lobby[0] + 35, lobby[2] + 35, lobby[3] - 35)),
                                  ("east", (lobby[1] - 35, lobby[1], lobby[2] + 35, lobby[3] - 35))):
                box("arrival_glass_" + label, *bounds, lobby_z + 25, lobby_z + 590, loaded["lobby_glass"], glass=True)
            box("arrival_sign_plate", lx - 1100, lx + 1100, lobby[3] - 90, lobby[3] - 35, lobby_z + 400,
                lobby_z + 520, loaded["lantern"])
            text("arrival_name", "THE SKY DECK", lx, lobby[3] - 105, lobby_z + 460, 270.0, 105,
                 unreal.Color(r=244, g=248, b=255, a=255))
            log(f"arrival: 30 x 9 m glass pavilion at street level, centred {lx:.0f},{ly:.0f}; named THE SKY DECK")
        else:
            log("arrival: skipped; existing city actors occupy the proposed street-front pavilion")

    log(f"done: removed {removed} prior actors; made {sum(1 for a in EA.get_all_level_actors() if a.get_actor_label().startswith(P))} own-prefix actors; clearance skips {clear.skipped}")


try:
    run()
except Exception as exc:  # noqa: BLE001
    log(f"FAILED: {exc}\n{traceback.format_exc()}")
finally:
    try:
        with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as out:
            out.write("\n".join(LOG) + "\n")
    except Exception as log_exc:  # noqa: BLE001
        unreal.log_error(f"obs_deck: could not write log: {log_exc}")
