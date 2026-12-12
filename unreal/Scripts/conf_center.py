"""Job 63, conf_center.

Ryan's request (SWARM.md): "On the front two thirds of CONF_CENTER_BLOCK (a downtown growth pad; job 24's garage takes its back third and serves the venue): a conference center for real summits. A long low glass hall with a deep canopy over a front plaza, a main hall (column-free, a stage, rows of seats, two big screens), four breakout rooms, a pre-function foyer with a café, and banner frames on the facade for whatever event is on (job 66's frames). Exteriors fully detailed; the main hall and foyer enterable."

Builds an enterable glass conference hall, plaza and canopy, main hall seating/stage/screens, four breakout rooms, foyer cafe and empty event banner frames on growth block D-S2. Uses engine cube geometry and generated materials in /Game/City/ConfCenter. Prefix confx_; folder City/ConfCenter. The back third remains for the garage.
Run in the live editor (PC session only): py "Scripts/conf_center.py"
"""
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

P, FOLDER, ASSETS = "confx_", "City/ConfCenter", "/Game/City/ConfCenter"
CUBE = "/Engine/BasicShapes/Cube"
BLOCK = DP.CONF_CENTER_BLOCK
G = CP.G
EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
TOOLS = unreal.AssetToolsHelpers.get_asset_tools()
MEL, MP = unreal.MaterialEditingLibrary, unreal.MaterialProperty
LOG, QUEUES, MATS = [], {}, {}
BX0, BX1, BY0, BY1 = CP.block(BLOCK)
GARAGE_EDGE = BX0 + (BX1 - BX0) / 3.0
X0, X1 = GARAGE_EDGE + 250.0, BX1 - 1400.0
Y0, Y1 = BY0 + 350.0, BY1 - 350.0
HX0, HX1 = X0 + 200.0, X1 - 250.0
HY0, HY1 = Y0 + 250.0, Y1 - 250.0
WALL_H = 820.0


def log(s):
    LOG.append(str(s))
    unreal.log("conf_center: " + str(s))


def material(name, rgb, rough, metal=0.0, glow=None):
    path = f"{ASSETS}/{name}"
    mat = unreal.load_asset(path) or TOOLS.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if mat is None:
        raise RuntimeError(f"Could not create {path}")
    MEL.delete_all_material_expressions(mat)
    if name.endswith("_Glass"):
        mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    color = MEL.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, -500, 0)
    color.set_editor_property("constant", unreal.LinearColor(*rgb, 1.0))
    MEL.connect_material_property(color, "", MP.MP_BASE_COLOR)
    if name.endswith("_Glass"):
        opacity = MEL.create_material_expression(mat, unreal.MaterialExpressionConstant, -500, 500)
        opacity.set_editor_property("r", 0.16)
        MEL.connect_material_property(opacity, "", MP.MP_OPACITY)
    for value, prop, y in ((rough, MP.MP_ROUGHNESS, 200), (metal, MP.MP_METALLIC, 300)):
        c = MEL.create_material_expression(mat, unreal.MaterialExpressionConstant, -500, y)
        c.set_editor_property("r", value)
        MEL.connect_material_property(c, "", prop)
    if glow:
        c = MEL.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, -500, 450)
        c.set_editor_property("constant", unreal.LinearColor(*glow, 1.0))
        MEL.connect_material_property(c, "", MP.MP_EMISSIVE_COLOR)
    MEL.recompile_material(mat)
    return mat


def init_materials():
    specs = {
        "stone": ("M_CC_Stone", (0.73, 0.76, 0.78), 0.6, 0.0, None),
        "dark": ("M_CC_DarkMetal", (0.05, 0.065, 0.08), 0.3, 0.75, None),
        "metal": ("M_CC_BrushedMetal", (0.42, 0.47, 0.51), 0.28, 0.8, None),
        "glass": ("M_CC_Glass", (0.12, 0.24, 0.31), 0.17, 0.4, None),
        "floor": ("M_CC_InteriorStone", (0.55, 0.59, 0.62), 0.5, 0.0, None),
        "screen": ("M_CC_Screen", (0.02, 0.06, 0.08), 0.24, 0.0, (0.02, 0.13, 0.17)),
        "light": ("M_CC_WarmLight", (0.85, 0.68, 0.38), 0.4, 0.0, (0.38, 0.2, 0.05)),
        "seat": ("M_CC_Seat", (0.13, 0.17, 0.21), 0.72, 0.0, None),
    }
    for key, spec in specs.items():
        MATS[key] = material(*spec)


def add(key, bounds, mat, yaw=0.0):
    x0, x1, y0, y1, z0, z1 = bounds
    if min(x1 - x0, y1 - y0, z1 - z0) < 1.0:
        raise ValueError(f"Degenerate part {key}: {bounds}")
    if not CLEAR.is_clear(*bounds, what=key):
        return False
    if not CLEAR.commit():    # this piece is built: trees and shrubs in its box go first
        return False
    QUEUES.setdefault(mat, []).append((bounds, yaw))
    return True


def box(key, x, y, z, sx, sy, sz, mat):
    return add(key, (x-sx/2, x+sx/2, y-sy/2, y+sy/2, z-sz/2, z+sz/2), mat)


def flush():
    pieces = 0
    for key, parts in QUEUES.items():
        actor = EA.spawn_actor_from_class(unreal.Actor, unreal.Vector(0, 0, 0))
        comp = actor.add_component_by_class(unreal.InstancedStaticMeshComponent, False,
            unreal.Transform(unreal.Vector(0, 0, 0), unreal.Rotator(roll=0, pitch=0, yaw=0), unreal.Vector(1, 1, 1)), False)
        mesh = unreal.load_asset(CUBE)
        if mesh is None:
            raise RuntimeError(f"Missing engine mesh {CUBE}")
        comp.set_static_mesh(mesh)
        comp.set_material(0, MATS[key])
        MEL.set_base_material_usage(MATS[key].get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        actor.root_component.set_mobility(unreal.ComponentMobility.STATIC)
        comp.set_mobility(unreal.ComponentMobility.STATIC)
        transforms = []
        for (x0, x1, y0, y1, z0, z1), yaw in parts:
            transforms.append(unreal.Transform(unreal.Vector((x0+x1)/2, (y0+y1)/2, (z0+z1)/2),
                unreal.Rotator(roll=0, pitch=0, yaw=yaw),
                unreal.Vector((x1-x0)/100, (y1-y0)/100, (z1-z0)/100)))
        comp.add_instances(transforms, False, True)
        actor.set_actor_label(P + key)
        actor.set_folder_path(FOLDER)
        pieces += len(parts)
    return pieces, len(QUEUES)


def mid_y():
    return (HY0 + HY1) / 2


def build_shell(z):
    # Column-free hall, about 40 m x 78 m, with segmented glass elevations and an open east entrance.
    add("hall floor", (HX0, HX1, HY0, HY1, z, z+20), "floor")
    add("roof", (HX0, HX1, HY0, HY1, z+WALL_H-35, z+WALL_H), "stone")
    # West end (behind the stage): glass on a stone sill with mullions; the east end is the vestibule below.
    add("west sill", (HX0, HX0+55, HY0, HY1, z+20, z+80), "stone")
    add("west glazed end", (HX0, HX0+55, HY0+65, HY1-65, z+80, z+WALL_H-35), "glass")
    for y in range(int(HY0+950), int(HY1-500), 950):
        add("west mullion", (HX0-8, HX0+63, y, y+25, z+20, z+WALL_H-35), "metal")
    # Long sides: low continuous sill, glass bays and slender metal mullions.
    for y in (HY0, HY1-65):
        add("side sill", (HX0, HX1, y, y+65, z+20, z+100), "stone")
        for x in range(int(HX0+350), int(HX1-900), 950):
            add("glass bay", (x, x+820, y, y+65, z+100, z+WALL_H-110), "glass")
            add("vertical mullion", (x+820, x+845, y-8, y+73, z+20, z+WALL_H-35), "metal")
    # East vestibule is open under canopy, with narrow glass wings.
    door = 900.0
    m = mid_y()
    add("east glass north wing", (HX1-65, HX1, m+door/2, HY1-55, z+80, z+WALL_H-35), "glass")
    add("east glass south wing", (HX1-65, HX1, HY0+55, m-door/2, z+80, z+WALL_H-35), "glass")
    for y in (m-door/2, m+door/2):
        add("door jamb", (HX1-95, HX1+5, y-45, y+45, z+20, z+440), "metal")
    add("door transom", (HX1-95, HX1+5, m-door/2, m+door/2, z+440, z+WALL_H-35), "glass")


def build_plaza(z):
    px0, px1 = HX1+100, BX1-80
    py0, py1 = mid_y()-3100, mid_y()+3100
    if not CLEAR.is_clear(px0, px1, py0, py1, z, z+500, what="front plaza envelope"):
        log("front plaza obstructed; skipped")
        return False
    add("paved forecourt", (px0, px1, py0, py1, z, z+18), "stone")
    add("deep canopy", (HX1-300, HX1+1300, mid_y()-2200, mid_y()+2200, z+760, z+825), "dark")
    for y in (mid_y()-1950, mid_y()+1950):
        add("canopy column", (HX1+1050, HX1+1180, y-65, y+65, z+18, z+760), "metal")
    for y in range(int(py0+500), int(py1-300), 1650):
        box("plaza light blade", px0+350, y, z+220, 35, 45, 400, "light")
    CLEAR.claim(px0, px1, py0, py1, z, z+500)
    return True


def build_inside(z):
    # Stage, two displays and realistic spaced seating, leaving the north/south bands for breakout suites.
    left, right, cy = HX0+250, HX1-250, mid_y()
    add("stage", (left+150, left+900, cy-1000, cy+1000, z+20, z+55), "dark")
    add("stage fascia", (left+125, left+165, cy-1000, cy+1000, z+55, z+250), "stone")
    for y in (cy-750, cy+750):
        add("large event screen", (left+170, left+230, y-700, y+700, z+300, z+780), "screen")
    for row in range(8):
        x = left+1250+row*95
        for bank_y in (cy-1450, cy+130):
            for seat_i in range(24):
                y = bank_y+seat_i*60
                add("auditorium seat cushion", (x, x+55, y, y+50, z+65, z+72), "seat")
                add("seat back", (x+42, x+55, y, y+50, z+72, z+145), "seat")
                for dx in (5, 46):
                    for dy in (5, 41):
                        add("auditorium seat leg", (x+dx, x+dx+4, y+dy, y+dy+4, z+20, z+65), "metal")
    # Four glazed meeting suites in two side bands, entirely outside the main seating banks.
    mid_x = (HX0+HX1)/2
    room_defs = ((HX0+250, mid_x-100, HY0+200, HY0+1750),
                 (mid_x+100, HX1-250, HY0+200, HY0+1750),
                 (HX0+250, mid_x-100, HY1-1750, HY1-200),
                 (mid_x+100, HX1-250, HY1-1750, HY1-200))
    for i, (rx0, rx1, y0, y1) in enumerate(room_defs):
        add(f"breakout {i+1} floor", (rx0, rx1, y0, y1, z+20, z+32), "floor")
        for x in (rx0, rx1-35):
            add(f"breakout {i+1} glazed end", (x, x+35, y0, y1, z+40, z+670), "glass")
        # Keep a full-height doorway in the side facing the central hall.
        center = (rx0+rx1)/2
        side_y = y1-35 if y0 < (HY0+HY1)/2 else y0
        far_y = y0 if side_y != y0 else y1-35
        add(f"breakout {i+1} outer glazed wall", (rx0, rx1, far_y, far_y+35, z+40, z+670), "glass")
        side_spans = ((rx0, center-55), (center+55, rx1))
        for a, b in side_spans:
            add(f"breakout {i+1} glazed entrance wall", (a, b, side_y, side_y+35, z+40, z+670), "glass")
        cx, cy_room = (rx0+rx1)/2, (y0+y1)/2
        add(f"breakout {i+1} meeting table top", (cx-130, cx+130, cy_room-55, cy_room+55, z+105, z+111), "stone")
        for dx in (-105, 105):
            for dy in (-38, 38):
                add(f"breakout {i+1} table leg", (cx+dx-3, cx+dx+3, cy_room+dy-3, cy_room+dy+3, z+32, z+105), "metal")
        for xx in (cx-190, cx+140):
            for yy in (cy_room-155, cy_room-25, cy_room+105):
                add(f"breakout {i+1} chair cushion", (xx, xx+50, yy, yy+50, z+77, z+83), "seat")
                add(f"breakout {i+1} chair back", (xx+38, xx+50, yy, yy+50, z+83, z+130), "seat")
                for dx in (4, 42):
                    for dy in (4, 42):
                        add(f"breakout {i+1} chair leg", (xx+dx, xx+dx+4, yy+dy, yy+dy+4, z+32, z+77), "metal")
    # Foyer and cafe beside entrance. Furniture leaves a direct central approach from the doors.
    fx0, fx1 = right-1400, right-150
    add("foyer cove lighting", (fx0, fx1, HY0+1950, HY1-1950, z+755, z+775), "light")
    add("cafe counter", (fx0+150, fx0+500, cy+950, cy+1200, z+20, z+110), "dark")
    for yy in (cy-1750, cy-800, cy+800, cy+1750):
        xx = fx0+850
        add("cafe table top", (xx, xx+80, yy, yy+80, z+92, z+98), "stone")
        for dx in (8, 72):
            for dy in (8, 72):
                add("cafe table leg", (xx+dx-3, xx+dx+3, yy+dy-3, yy+dy+3, z+20, z+92), "metal")
        for dx, dy in ((-55, 15), (85, 15), (15, -55)):
            add("cafe chair cushion", (xx+dx, xx+dx+50, yy+dy, yy+dy+50, z+65, z+71), "seat")
            add("cafe chair back", (xx+dx+38, xx+dx+50, yy+dy, yy+dy+50, z+71, z+120), "seat")
            for lx in (4, 42):
                for ly in (4, 42):
                    add("cafe chair leg", (xx+dx+lx, xx+dx+lx+4, yy+dy+ly, yy+dy+ly+4, z+20, z+65), "metal")


def build_banners(z):
    # Four empty 8 m x 5.8 m frames on the south facade; job 66 supplies rentable faces.
    y0 = HY0-70
    for i, x in enumerate((HX0+500, HX0+1450, HX0+2400, HX0+3350)):
        add(f"event banner frame {i+1} left upright", (x-400, x-385, y0-8, y0+8, z+180, z+760), "metal")
        add(f"event banner frame {i+1} right upright", (x+385, x+400, y0-8, y0+8, z+180, z+760), "metal")
        add(f"event banner frame {i+1} top rail", (x-400, x+400, y0-8, y0+8, z+745, z+760), "metal")
        add(f"event banner frame {i+1} bottom rail", (x-400, x+400, y0-8, y0+8, z+180, z+195), "metal")


def run():
    global CLEAR
    old = [a for a in EA.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in old:
        EA.destroy_actor(a)
    log(f"removed {len(old)} prior {P} actors")
    log(f"block {BLOCK} {CP.block(BLOCK)}; garage rear third reserved x={BX0:.0f}..{GARAGE_EDGE:.0f}")
    CLEAR = CC.Clearance(own_prefix=P, log=log, clear_vegetation=True)
    init_materials()
    z = CLEAR.ground((X0+X1)/2, mid_y(), z_top=G+700.0)
    if z is None or not G-100.0 <= z <= G+300.0:
        log(f"skip venue: ground trace {z}; expected pad near {G:.0f}")
        return
    west_z = CLEAR.ground(HX0+500, mid_y(), z_top=G+700.0)
    if west_z is None or abs(west_z-z) > 100:
        log(f"skip venue: west hall ground differs (centre {z}, west {west_z})")
        return
    envelope = (HX0, HX1+1600, HY0, HY1, z, z+WALL_H+100)
    if not CLEAR.is_clear(*envelope, what="conference center hall envelope"):
        log("venue skipped: hall envelope obstructed")
        return
    build_shell(z)
    plaza_built = build_plaza(z)
    build_inside(z)
    build_banners(z)
    CLEAR.claim(*envelope)
    pieces, actors = flush()
    log(f"built {pieces} pieces in {actors} instanced actors; hall {HX0:.0f}..{HX1:.0f} x {HY0:.0f}..{HY1:.0f}, ground z={z:.1f}")
    log(f"column-free main hall, 4 breakout rooms, enterable foyer; plaza {'built' if plaza_built else 'skipped'}; garage third untouched; clearance skips={CLEAR.skipped}, trees/shrubs cleared={CLEAR.cleared}")


try:
    run()
except Exception as exc:  # noqa: BLE001
    log(f"FAILED: {exc}\n{traceback.format_exc()}")
finally:
    try:
        with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as f:
            f.write("\n".join(LOG))
    except Exception:  # noqa: BLE001
        pass
