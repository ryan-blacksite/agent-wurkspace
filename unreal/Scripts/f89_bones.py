"""Floors 8 and 9: rebuild the bones (job f89_bones).

Run in the live editor (Bridget runs it; this script NEVER saves):
    py "Scripts/f89_bones.py"
Log: Scripts/f89_bones.txt (overwritten every run).

Units are Unreal cm, world coordinates. Floor 9 walking surface z -380, ceiling z -35; floor 8 walking surface
z -760, ceiling z -415. Plan orientation: TOP = -x, LEFT = +y, RIGHT = -y, BOTTOM = +x.

Steps (each wrapped in try/except, so one failure does not stop the rest):
  0  read the dimensions and materials of the original slab / skin / floor-8 ceiling (or of the pieces a former run
     built, or the hard-coded probe numbers), then destroy every f9b_* and f8b_* actor
  1  clear floor 9 (not Floor9/Ceiling, not the kept shell pieces) and Exterior/WarmFloors/Floor8; list leftovers
  2  cut the atrium opening x 100..1459, y 149..1309 (35 cm ledges stay behind the facade glass): destroy the slab,
     skin and floor-8 ceiling, respawn them as boxes minus the opening (f9b_slab_*, f9b_skin_*, f8b_ceil_*), plus a
     ~45 cm slab-edge fascia (f9b_opening_edge_*)
  2b atrium ceiling: a flush white ceiling over the opening and its two facade ledges (f9b_atrium_ceil_*), dropped
     just below the exposed services so no beam, duct or pipe hangs over the void, with six slim flush linear lights
     (f9b_atrium_strip_*, 5 cm lenses); white bulkheads close it on the two balcony sides
  3  open steel stair floor 8 -> 9 (22 risers; the lower 6 are the oak base): black plate stringers, open oak treads, thin black rails
  4  black guardrail with 9 horizontal rods round the opening (f9b_rail_*); the 35 cm left facade ledge is closed off
     with two short returns instead of a long rail along it
  4b seating against the west (+y) wall beside the stair (Ryan's top-down sketch, Dec 11): three deep oak seat tiers
     (f9b_bleach_tier_*) on the wall, an aisle of six oak steps (f9b_bleach_step_*) between them and the stair,
     both climbing north toward floor 9; a fascia closes the floor-9 slab edge above the top tier
  4c oak base (f9b_base_*) at the south end, on floor 8: one big block in front of the tiers and aisle, wrapped on
     its east (stair) and south sides by two L-shaped steps down to the floor
  5  four offices along the -y wall, bottom half
  6  coffee shop shell, top-left
  7  store shell, top-right
  8  plain lights on both floors; over the atrium, one long thin RectLight per linear strip (f9b_light_atrium_*)
  9  clash check
"""

import math
import os
import traceback

import unreal

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
CUBE = "/Engine/BasicShapes/Cube"
L = []
made = []          # (actor, part) for every f9b_/f8b_ actor created this run
MATS = {}

# ----------------------------------------------------------------------------- numbers
Z9, C9 = -380.0, -35.0       # floor 9: walking surface, ceiling
Z8, C8 = -760.0, -415.0      # floor 8: walking surface, ceiling
SLAB_Z0, SLAB_Z1 = -415.0, -380.0

# fallbacks from the probe, used only if neither the originals nor an earlier run's pieces are in the level
FALLBACK = {
    "slab": (-725.0, 1530.0, -1380.0, 1380.0, -415.0, -380.0, "M_Floor_Stone"),
    "skin": (-1060.0, 1494.0, -1122.0, 1344.0, -380.0, -379.5, "M_F9_Concrete"),
    "ceil": (-725.0, 1494.0, -1344.0, 1344.0, -416.0, -415.0, "M_Break_White"),
}
ORIGINALS = {"slab": "tower_f9_slab_6", "skin": "f9_floor_concrete0", "ceil": "tower_f8_ceiling_5"}
PIECE_PREFIX = {"slab": "f9b_slab_", "skin": "f9b_skin_", "ceil": "f8b_ceil_"}
PIECE_FOLDER = {"slab": "Floor9/Bones/Slab", "skin": "Floor9/Bones/Slab", "ceil": "Floor8/Bones"}

# atrium opening (x, y): 35 cm slab ledges stay behind the facade glass (x 1494, y 1344)
OX0, OX1 = 100.0, 1459.0
# open side (-y) stops at the second facade post out from the stair (posts every 297 cm at y 446, 149, ...),
# so the rest of floor 9 stays usable floor (Ryan, Dec 9)
OY0, OY1 = 149.0, 1309.0

# open stair: climbs toward -x along the wall, inboard of the bleachers
NRISE = 22
RISE = 380.0 / NRISE         # 17.27 cm
GOING = 28.0
XT = 100.0                   # x of the balcony edge = where the pitch line meets floor 9
Y_R0, Y_R1 = 700.0, 701.5    # right (-y, open side) steel stringer
Y_W0, Y_W1 = 701.5, 1001.5   # 300 cm clear between the stringers
Y_L0, Y_L1 = 1001.5, 1003.0  # left (bleacher side) steel stringer
HAND_H = 90.0
# bleachers: built-in seating against the +y wall, same run as the stair
BY0, BY1 = 1010.0, 1305.0
# seating (Ryan's top-down sketch, Dec 11; plan north = -x, west = +y). Sketch 270 x 270 units at 3.5 cm per unit,
# sketch y 28 = the floor-9 edge x 100. West to east: seat tiers on the wall, the aisle steps, the steel stair.
# North to south: tiers and aisle x 100..520, then the base block, wrapped by two L steps, on floor 8.
BASE_N = 6                                   # block height in stair risers (103.6 cm): level with the stair at x 520
BASE_X0 = 520.0                              # tiers/aisle end and the block starts (sketch y 148)
BASE_X1 = 698.5                              # block south edge (sketch y 199)
L1_X1, L2_X1 = 754.5, 814.0                  # south edges of the two L steps (sketch y 215, 232)
L2_W, L1_W = 59.5, 56.0                      # east legs: L2 against the stair stringer, then L1, then the block
SEAT_Y0 = 1154.0                             # tiers y 1154..1305 on the wall; aisle y Y_L1..1154 beside the stair
NTIER, TIER_RISE = 3, 46.0                   # 3 tiers of 140 cm deep, 46 cm each; aisle 6 steps of 70 x 23 cm
NSTEP = 6
Y_E = Y_L1 + 1.5                             # aisle and L steps stand 1.5 cm off the stair stringer (posts clear)
# atrium ceiling: flush white ceiling over the opening and the two facade ledges, just below the services
# (the floor-9 ducts hang to z -105, the beams to z -65), closed by white bulkheads on the two balcony sides
ACZ0, ACZ1 = -110.0, -108.0                  # ceiling panel underside / top
ACX0, ACX1 = 86.0, 1493.5                    # x 84..86 bulkhead, to 0.5 cm short of the facade glass
ACY0, ACY1 = OY0 - 14.0, 1343.5               # bulkhead 14 cm behind the open-side edge, to 0.5 cm short of the facade glass
BULK_T = 2.0
CEIL9_HIDE = -35.5                           # bulkhead tops stop inside the floor-9 ceiling board (z -36..-35.2)
NSTRIP = 4
STRIP_LEN, STRIP_W = 1000.0, 5.0
STRIP_CD = 260.0                             # per strip: floor 8 under the opening reads about as bright as the rest
COFFER_RECT = (ACX0 - BULK_T, ACX1, ACY0 - BULK_T, ACY1)
# kept shell pieces on floor 9 (not destroyed)
KEEP_LABELS = {"f9_floor_concrete1", "f9_floor_concrete2", "f9_floor_concrete3", "f9_ceiling0", "f9_ceiling1",
               "f9_ceiling2", "f9_ceiling3", "f9_shaft_clad"}

# exclusion rectangles for the light grid (x0, x1, y0, y1)
ELEV_RECT = (-1090.0, -700.0, -1360.0, -1100.0)
STAIR_CORE_RECT = (-1560.0, -980.0, 40.0, 370.0)
OFFICE_RECT = (-10.0, 1490.0, -1344.0, -890.0)
OPEN_RECT = (OX0, OX1, OY0, OY1)
wall_boxes = []              # (x0, x1, y0, y1) of new walls, used to keep lights out of them


def log(s):
    L.append(str(s))
    try:
        unreal.log("f89_bones: " + str(s))
    except Exception:  # noqa: BLE001
        pass


def write_log():
    path = os.path.splitext(__file__)[0] + ".txt"
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")


def section(name, fn):
    log("")
    log(f"=== {name}")
    try:
        fn()
    except Exception:  # noqa: BLE001
        log(f"ERROR: section '{name}' failed\n" + traceback.format_exc())


# ----------------------------------------------------------------------------- materials
_asset_index = None


def _index():
    global _asset_index
    if _asset_index is None:
        _asset_index = {}
        for p in unreal.EditorAssetLibrary.list_assets("/Game", recursive=True):
            base = p.rsplit("/", 1)[-1].split(".")[0]
            if base.startswith("M_"):
                _asset_index.setdefault(base, p.split(".")[0])
    return _asset_index


def make_flat(name, rgb, rough=0.6, glow=0.0):
    folder = "/Game/Floors89"
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    mel = unreal.MaterialEditingLibrary
    m = unreal.load_asset(f"{folder}/{name}") or tools.create_asset(name, folder, unreal.Material,
                                                                     unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    c.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR)
    if glow:
        g = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -200, 100)
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 120)
        k.set_editor_property("r", glow)
        mel.connect_material_expressions(c, "", g, "A")
        mel.connect_material_expressions(k, "", g, "B")
        mel.connect_material_property(g, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 200)
    r.set_editor_property("r", rough)
    mel.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.recompile_material(m)
    return m


FLAT_FALLBACK = {"M_Wall_Paint": (0.82, 0.81, 0.78), "M_Frame": (0.05, 0.05, 0.055), "M_Door_Steel": (0.35, 0.36, 0.38),
                 "M_F9_White": (0.8, 0.8, 0.79), "M_F9_Concrete": (0.36, 0.36, 0.37),
                 "M_Floor_Stone": (0.5, 0.5, 0.5), "M_Break_White": (0.85, 0.85, 0.85)}


def mat(name):
    if name in MATS:
        return MATS[name]
    m = None
    for base in ("/Game/Materials/", "/Game/Materials/Floor9/", "/Game/Materials/CEO/", "/Game/Materials/Kitchen/"):
        m = unreal.load_asset(base + name)
        if m:
            break
    if m is None:
        p = _index().get(name)
        if p:
            m = unreal.load_asset(p)
    if m is None:
        if name in FLAT_FALLBACK:
            m = make_flat("M_F89_" + name[2:], FLAT_FALLBACK[name])
            log(f"WARNING material {name} not found in /Game, created /Game/Floors89/M_F89_{name[2:]}")
        else:
            log(f"WARNING material {name} not found and no fallback")
    else:
        log(f"material {name}: {m.get_path_name()}")
    MATS[name] = m
    return m


# ----------------------------------------------------------------------------- geometry helpers
def bounds(a):
    o, e = a.get_actor_bounds(False)[:2]
    return (o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, o.z - e.z, o.z + e.z)


def fmt(b):
    return f"x {b[0]:.1f}..{b[1]:.1f}, y {b[2]:.1f}..{b[3]:.1f}, z {b[4]:.1f}..{b[5]:.1f}"


def _register(a, label, folder, part, material, note=""):
    a.set_actor_label(label)
    a.set_folder_path(folder)
    if material is not None:
        a.static_mesh_component.set_material(0, material)
    made.append((a, part))
    log(f"created {label} [{folder}] {fmt(bounds(a))}{note}")
    return a


def box(label, x0, x1, y0, y1, z0, z1, material, folder, part):
    if x1 - x0 < 0.01 or y1 - y0 < 0.01 or z1 - z0 < 0.01:
        log(f"skipped degenerate {label}: x {x0}..{x1} y {y0}..{y1} z {z0}..{z1}")
        return None
    a = eas.spawn_actor_from_object(unreal.load_asset(CUBE),
                                    unreal.Vector((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0))
    a.set_actor_scale3d(unreal.Vector((x1 - x0) / 100.0, (y1 - y0) / 100.0, (z1 - z0) / 100.0))
    if wall_flag[0]:
        wall_boxes.append((x0, x1, y0, y1))
    return _register(a, label, folder, part, material)


wall_flag = [False]


def rbox(label, c, size, pitch, yaw, material, folder, part):
    """Box of size (sx, sy, sz) centred on c, rotated by pitch and yaw (degrees)."""
    a = eas.spawn_actor_from_object(unreal.load_asset(CUBE), unreal.Vector(c[0], c[1], c[2]))
    a.set_actor_scale3d(unreal.Vector(size[0] / 100.0, size[1] / 100.0, size[2] / 100.0))
    a.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw), False)
    return _register(a, label, folder, part, material)


def abox(label, axis, fixed, c0, c1, a0, a1, z0, z1, material, folder, part):
    """Box that runs a0..a1 along axis ('x' or 'y') and fixed+c0..fixed+c1 across it."""
    if axis == "x":
        return box(label, a0, a1, fixed + c0, fixed + c1, z0, z1, material, folder, part)
    return box(label, fixed + c0, fixed + c1, a0, a1, z0, z1, material, folder, part)


def subtract_rect(b, h):
    """Box b = (x0, x1, y0, y1) minus hole h, as up to four boxes."""
    hx0, hx1 = max(h[0], b[0]), min(h[1], b[1])
    hy0, hy1 = max(h[2], b[2]), min(h[3], b[3])
    if hx0 >= hx1 or hy0 >= hy1:
        return [b]
    out = [(b[0], hx0, b[2], b[3]), (hx1, b[1], b[2], b[3]), (hx0, hx1, b[2], hy0), (hx0, hx1, hy1, b[3])]
    return [p for p in out if p[1] - p[0] > 0.01 and p[3] - p[2] > 0.01]


def glass_front(prefix, axis, fixed, a0, a1, d0, d1, into, folder, part, hinge_side=0, ajar=25.0):
    """Glass shop-front in the style of wall_glass_17_*: sill, panes, transom, head, door jambs, door head, door leaf.
    The front runs a0..a1 along axis at 'fixed'; the door opening is d0..d1; 'into' is the unit vector (x, y) pointing
    into the room the door swings into."""
    frame, glass, door = mat("M_Frame"), mat("M_Glass"), mat("M_Door_Steel")
    DT = 4.0                                   # frame depth / 2
    ZP0, ZP1 = Z9 + 5.0, -164.0                # panes
    DOOR_TOP = -172.0
    abox(f"{prefix}_sill_a", axis, fixed, -DT, DT, a0, d0 - 5.0, Z9, Z9 + 5.0, frame, folder, part)
    abox(f"{prefix}_sill_b", axis, fixed, -DT, DT, d1 + 5.0, a1, Z9, Z9 + 5.0, frame, folder, part)
    abox(f"{prefix}_pane_a", axis, fixed, -1.0, 1.0, a0, d0 - 5.0, ZP0, ZP1, glass, folder, part)
    abox(f"{prefix}_pane_b", axis, fixed, -1.0, 1.0, d1 + 5.0, a1, ZP0, ZP1, glass, folder, part)
    abox(f"{prefix}_transom", axis, fixed, -1.0, 1.0, a0, a1, ZP1, C9 - 5.0, glass, folder, part)
    abox(f"{prefix}_head", axis, fixed, -DT, DT, a0, a1, C9 - 5.0, C9, frame, folder, part)
    abox(f"{prefix}_door_head", axis, fixed, -DT, DT, d0 - 5.0, d1 + 5.0, DOOR_TOP, ZP1, frame, folder, part)
    abox(f"{prefix}_jamb_a", axis, fixed, -DT, DT, d0 - 5.0, d0, Z9, DOOR_TOP, frame, folder, part)
    abox(f"{prefix}_jamb_b", axis, fixed, -DT, DT, d1, d1 + 5.0, Z9, DOOR_TOP, frame, folder, part)
    # door leaf, hinged on the d0 jamb, swung 'ajar' degrees into the room
    u = (1.0, 0.0) if axis == "x" else (0.0, 1.0)
    w = (d1 - d0) - 6.0
    th = math.radians(ajar)
    dirv = (math.cos(th) * u[0] + math.sin(th) * into[0], math.cos(th) * u[1] + math.sin(th) * into[1])
    hx, hy = ((d0 + 3.0, fixed) if axis == "x" else (fixed, d0 + 3.0))
    cx, cy = hx + dirv[0] * w / 2.0, hy + dirv[1] * w / 2.0
    yaw = math.degrees(math.atan2(dirv[1], dirv[0]))
    zc = (Z9 + 2.0 + DOOR_TOP - 2.0) / 2.0
    rbox(f"{prefix}_door", (cx, cy, zc), (w, 4.0, (DOOR_TOP - 2.0) - (Z9 + 2.0)), 0.0, yaw, door, folder, part)


# ----------------------------------------------------------------------------- step 0: dimensions, destroy f9b/f8b
DIMS = {}


def folder_of(a):
    try:
        return str(a.get_folder_path())
    except Exception:  # noqa: BLE001
        return ""


def label_of(a):
    return a.get_actor_label()


def read_dims(acts):
    """acts: dict label -> actor. Fill DIMS[kind] = (x0, x1, y0, y1, z0, z1, material, source)."""
    for kind, orig in ORIGINALS.items():
        a = acts.get(orig)
        pieces = [x for k, x in acts.items() if k.startswith(PIECE_PREFIX[kind]) and not k.startswith("f9b_opening")]
        if a is not None:
            b = bounds(a)
            m = a.static_mesh_component.get_material(0)
            DIMS[kind] = (*b, m, f"original {orig}")
        elif pieces:
            bs = [bounds(p) for p in pieces]
            b = (min(q[0] for q in bs), max(q[1] for q in bs), min(q[2] for q in bs), max(q[3] for q in bs),
                 min(q[4] for q in bs), max(q[5] for q in bs))
            m = pieces[0].static_mesh_component.get_material(0)
            DIMS[kind] = (*b, m, f"union of {len(pieces)} pieces from an earlier run")
        else:
            f = FALLBACK[kind]
            DIMS[kind] = (*f[:6], None, "hard-coded probe fallback (material looked up by name)")
        d = DIMS[kind]
        mname = d[6].get_name() if d[6] is not None else FALLBACK[kind][6]
        log(f"dims {kind}: x {d[0]:.2f}..{d[1]:.2f} y {d[2]:.2f}..{d[3]:.2f} z {d[4]:.3f}..{d[5]:.3f} "
            f"thickness {d[5] - d[4]:.3f} material {mname} <- {d[7]}")


def step0():
    acts = {label_of(a): a for a in eas.get_all_level_actors()}
    try:
        read_dims(acts)
    except Exception:  # noqa: BLE001
        log("ERROR: reading dims\n" + traceback.format_exc())
        for kind, f in FALLBACK.items():
            if kind not in DIMS:
                DIMS[kind] = (*f[:6], None, "hard-coded probe fallback after error")
    # walk every actor, not the label dict: two actors with one label (a stray copy) would leave one behind
    old = [a for a in eas.get_all_level_actors() if label_of(a).startswith(("f9b_", "f8b_"))]
    for a in old:
        log(f"destroyed (earlier run) {label_of(a)}")
        eas.destroy_actor(a)
    log(f"destroyed {len(old)} earlier f9b_*/f8b_* actors")


# ----------------------------------------------------------------------------- step 1: clear
def step1():
    groups = {}
    keep_other = []
    for a in eas.get_all_level_actors():
        lab, fol = label_of(a), folder_of(a)
        kill = False
        if fol.startswith("Floor9/") and not fol.startswith("Floor9/Ceiling") and not fol.startswith("Floor9/Bones"):
            if lab not in KEEP_LABELS and lab != "f9_floor_concrete0":
                kill = True
        elif fol.startswith("Exterior/WarmFloors/Floor8"):
            kill = True
        if kill:
            groups.setdefault(fol, []).append(lab)
            eas.destroy_actor(a)
    total = 0
    for fol in sorted(groups):
        labs = sorted(groups[fol])
        total += len(labs)
        log(f"destroyed {len(labs):3d} in {fol}: {', '.join(labs)}")
    log(f"destroyed {total} actors in total (clear step)")

    # leftovers inside floors 8/9 that were not touched
    log("--- other actors whose bounds overlap z -760..-35 (NOT destroyed, for Ryan to decide):")
    n = 0
    for a in eas.get_all_level_actors():
        lab, fol = label_of(a), folder_of(a)
        if fol.startswith(("Tower/", "Floor9/", "Floor1/Stairs", "Exterior/")):
            continue
        if lab.startswith(("stairs_", "tower_", "lift_", "ext_", "f9b_", "f8b_")):
            continue
        try:
            b = bounds(a)
        except Exception:  # noqa: BLE001
            continue
        if b[5] < Z8 + 5.0 or b[4] > C9 - 5.0 or (b[5] - b[4]) > 3000.0:
            continue
        hidden = "?"
        try:
            hidden = a.is_hidden_ed()
        except Exception:  # noqa: BLE001
            try:
                hidden = a.get_editor_property("hidden")
            except Exception:  # noqa: BLE001
                pass
        tag = "PARKED(kept)" if fol.startswith("Floor1/Parked") else "OTHER"
        log(f"  {tag} {lab} [{fol or '-'}] {a.get_class().get_name()} hidden={hidden} {fmt(b)}")
        n += 1
    log(f"  {n} leftover actor(s) listed")


# ----------------------------------------------------------------------------- step 2: opening
HOLE = (OX0, OX1, OY0, OY1)


def respawn(kind, hole_z_label):
    d = DIMS[kind]
    x0, x1, y0, y1, z0, z1, m, src = d
    if m is None:
        m = mat(FALLBACK[kind][6])
    orig = ORIGINALS[kind]
    for a in eas.get_all_level_actors():
        if label_of(a) == orig:
            log(f"destroyed original {orig}")
            eas.destroy_actor(a)
    if z1 - z0 < 0.1:
        log(f"  {kind}: thickness {z1 - z0:.3f} cm, using 0.5 cm")
        z1 = z0 + 0.5
    pieces = subtract_rect((x0, x1, y0, y1), HOLE)
    for i, p in enumerate(pieces):
        box(f"{PIECE_PREFIX[kind]}{i}", p[0], p[1], p[2], p[3], z0, z1, m, PIECE_FOLDER[kind], hole_z_label)
    log(f"{kind}: {len(pieces)} pieces cover x {x0:.0f}..{x1:.0f}, y {y0:.0f}..{y1:.0f} minus the opening")


def step2():
    respawn("slab", "slab")
    respawn("skin", "slab")
    respawn("ceil", "ceil")
    white, black = mat("M_F9_White"), mat("M_Frame")
    folder = "Floor9/Bones/Slab"
    t = 3.0
    fz0, fz1 = -420.0, -375.0          # 45 cm band: slab thickness plus a 5 cm upstand
    # top edge: skipped where the stair and bleachers arrive (y 700 and up)
    runs = [("top", OX0, OX0 + t, OY0, 700.0), ("right", OX0 + t, OX1 - t, OY0, OY0 + t),
            ("bottom", OX1 - t, OX1, OY0, OY1), ("left", OX0 + t, OX1 - t, OY1 - t, OY1)]
    for name, x0, x1, y0, y1 in runs:
        box(f"f9b_opening_edge_{name}", x0, x1, y0, y1, fz0, fz1, white, folder, "edge")
        box(f"f9b_opening_edge_{name}_cap", x0, x1, y0, y1, fz1, fz1 + 1.0, black, folder, "edge")
    log(f"OPENING: x {OX0:.0f}..{OX1:.0f}, y {OY0:.0f}..{OY1:.0f} ({OX1 - OX0:.0f} x {OY1 - OY0:.0f} cm) in slab, skin and "
        f"floor-8 ceiling; ledges {1494 - OX1:.0f} cm (x) and {1344 - OY1:.0f} cm (y) stay behind the glass")
    log(f"OPENING: edge fascia z -420..-375 (45 cm) on the top edge y {OY0:.0f}..700, the right edge, the bottom edge and "
        "the left edge; none where the stair and bleachers arrive on the top edge (y 700..1309)")


# ----------------------------------------------------------------------------- step 2b: atrium ceiling
def atrium_mats():
    if "atrium_ceil" not in MATS:
        # clean white with a faint self-light, so the bounce off the oak below does not turn it brown
        MATS["atrium_ceil"] = make_flat("M_F89_AtriumCeiling", (0.86, 0.86, 0.85), 0.9, glow=0.25)
        MATS["atrium_strip"] = make_flat("M_F89_AtriumStrip", (1.0, 0.97, 0.92), 0.5, glow=5.0)
        log("materials: /Game/Floors89/M_F89_AtriumCeiling (white, faint glow 0.25), "
            "/Game/Floors89/M_F89_AtriumStrip (lens, glow 5)")
    return MATS["atrium_ceil"], MATS["atrium_strip"]


def strip_ys():
    pitch = (ACY1 - ACY0) / NSTRIP
    return [ACY0 + pitch * (i + 0.5) for i in range(NSTRIP)]


def step2b():
    ceil, lens = atrium_mats()
    folder = "Floor9/Bones/AtriumCeiling"
    box("f9b_atrium_ceil_panel", ACX0, ACX1, ACY0, ACY1, ACZ0, ACZ1, ceil, folder, "atrium")
    box("f9b_atrium_ceil_bulkhead_top", ACX0 - BULK_T, ACX0, ACY0 - BULK_T, ACY1, ACZ0, CEIL9_HIDE, ceil, folder,
        "atrium")
    box("f9b_atrium_ceil_bulkhead_right", ACX0, ACX1, ACY0 - BULK_T, ACY0, ACZ0, CEIL9_HIDE, ceil, folder, "atrium")
    xc = (ACX0 + ACX1) / 2.0
    for i, y in enumerate(strip_ys()):
        # 5 cm lens, its face 6 mm below the ceiling: reads flush, no coplanar faces
        box(f"f9b_atrium_strip_{i}", xc - STRIP_LEN / 2.0, xc + STRIP_LEN / 2.0, y - STRIP_W / 2.0, y + STRIP_W / 2.0,
            ACZ0 - 0.6, ACZ0 + 0.4, lens, folder, "atrium")
    log(f"ATRIUM CEILING: flush white ceiling x {ACX0:.0f}..{ACX1:.1f}, y {ACY0:.0f}..{ACY1:.1f}, underside z {ACZ0:.0f} "
        f"({ACZ0 - Z9:.0f} cm above floor 9, {ACZ0 - Z8:.0f} cm above floor 8), just below the services (ducts to "
        f"z -105); {BULK_T:.0f} cm white bulkheads up to the floor-9 ceiling on the two balcony sides (x {ACX0 - BULK_T:.0f}, "
        f"y {ACY0 - BULK_T:.0f})")
    log(f"ATRIUM CEILING: {NSTRIP} flush linear lights {STRIP_LEN:.0f} x {STRIP_W:.0f} cm along x at y "
        f"{', '.join(f'{y:.0f}' for y in strip_ys())}")


# ----------------------------------------------------------------------------- step 3: open stair
def z_line(x):
    """Pitch line through the nosings."""
    return Z9 - (x - XT) * RISE / GOING


def oak():
    if "oak" in MATS:
        return MATS["oak"]
    m = None
    for key in ("oak", "wood"):
        for name in sorted(_index()):
            n = name.lower()
            if key in n and not any(w in n for w in ("dark", "walnut", "ebony", "wenge")):
                m = unreal.load_asset(_index()[name])
                log(f"material oak-tone: {name}")
                break
        if m:
            break
    if m is None:
        m = make_flat("M_F89_Oak", (0.55, 0.40, 0.24), 0.55)
        log("no oak/wood material in /Game, created /Game/Floors89/M_F89_Oak")
    MATS["oak"] = m
    return m


def sloped_bar(label, x0, x1, yc, dz, w, h, material, folder, part):
    """Bar of section w x h running along the pitch line from x0 to x1, dz above the line, centred at y yc."""
    p0 = (x0, z_line(x0) + dz)
    p1 = (x1, z_line(x1) + dz)
    length = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    ang = math.degrees(math.atan2(p0[1] - p1[1], p1[0] - p0[0]))      # slopes down toward +x
    return rbox(label, ((p0[0] + p1[0]) / 2.0, yc, (p0[1] + p1[1]) / 2.0), (length, w, h), -ang, 0.0, material,
                folder, part)


def step3():
    wood, frame = oak(), mat("M_Frame")
    folder = "Floor9/Bones/Stair"
    tops = {}
    for i in range(1, NRISE):            # 21 open treads; the 22nd riser steps onto floor 8
        x0 = XT + (i - 1) * GOING
        x1 = x0 + GOING
        top = Z9 - i * RISE
        tops[i] = (x0, x1, top)
        box(f"f9b_stair_tread_{i:02d}", x0, x1, Y_W0, Y_W1, top - 5.0, top, wood, folder, "stair")
    # plate stringers: the top edge runs 0.5 cm under the pitch line (just below the nosings), from the slab edge at
    # floor 9 down to floor 8; both ends are cut square to the slope, so the top end tucks into the floor-9 slab and
    # the bottom end into the floor-8 slab, leaving a level foot cut on the floor
    ang = math.atan(RISE / GOING)
    depth = 29.0                                             # 29 cm: the bottom edge stays inside the slab at x 100
    zt0 = Z9 - 0.5
    xs0, xs1 = XT, XT + (zt0 - Z8) * GOING / RISE            # top edge meets floor 8 at x ~715
    plate_len = (xs1 - xs0) / math.cos(ang)
    mx, mz = (xs0 + xs1) / 2.0, (zt0 + Z8) / 2.0
    cx, cz = mx - depth / 2.0 * math.sin(ang), mz - depth / 2.0 * math.cos(ang)
    for side, y0, y1 in (("r", Y_R0, Y_R1), ("l", Y_L0, Y_L1)):
        rbox(f"f9b_stair_stringer_{side}", (cx, (y0 + y1) / 2.0, cz), (plate_len, y1 - y0, depth),
             -math.degrees(ang), 0.0, frame, folder, "stair")
    # black steel header across the stair head, over the raw slab edge (and the slot to the bleachers)
    skin_top = DIMS["skin"][5] if "skin" in DIMS else Z9 + 0.4
    box("f9b_stair_header", XT, XT + 1.5, Y_R0, BY0, -416.0, skin_top, frame, folder, "stair")

    def snap(xn):
        """Post position in the back 8 cm of a tread, so the post foot stays above that tread's top."""
        return XT + GOING * math.floor((xn - XT) / GOING) + 8.0

    posts = [snap(x) for x in (108.0, 228.0, 348.0, 468.0, 588.0, 668.0)]    # last post on tread 21, at the foot
    xa, xb = posts[0], posts[-1]
    rods = [12.0 + 9.0 * k for k in range(9)]               # 12..84 above the pitch line
    for side, yc in (("r", (Y_R0 + Y_R1) / 2.0), ("l", (Y_L0 + Y_L1) / 2.0)):
        sloped_bar(f"f9b_stair_handrail_{side}", xa, xb, yc, HAND_H, 4.0, 4.0, frame, folder, "stair")
        for k, xp in enumerate(posts):
            box(f"f9b_stair_post_{side}_{k}", xp - 1.5, xp + 1.5, yc - 1.5, yc + 1.5, z_line(xp) - 6.0,
                z_line(xp) + HAND_H - 2.0, frame, folder, "stair")
        if side == "r":                                      # rods and bottom rail on the open side only
            sloped_bar("f9b_stair_rail_r_bottom", xa, xb, yc, 6.0, 3.0, 2.0, frame, folder, "stair")
            for k, h in enumerate(rods):
                sloped_bar(f"f9b_stair_rod_r_{k}", xa, xb, yc, h, 1.2, 1.2, frame, folder, "stair")
    last = tops[NRISE - 1]
    xs_foot = last[1]
    log(f"STAIR: {NRISE} risers of {RISE:.2f} cm, going {GOING:.1f} cm, total rise {NRISE * RISE:.1f} cm; no risers, "
        f"nothing under the treads")
    log(f"STAIR: first tread x {tops[1][0]:.1f}..{tops[1][1]:.1f} top z {tops[1][2]:.2f}; last tread "
        f"x {last[0]:.1f}..{last[1]:.1f} top z {last[2]:.2f}; foot on floor 8 at x {xs_foot:.1f}; top arrives at the "
        f"balcony edge x {XT:.0f}")
    log(f"STAIR: y {Y_R0:.1f}..{Y_L1:.1f} overall, {Y_W1 - Y_W0:.0f} cm clear between the 1.5 cm x {depth:.0f} cm black "
        f"plate stringers; 5 cm oak treads; handrails both sides, 9 rods + bottom rail on the open (-y) side")
    log(f"STAIR: stringer top edge 0.5 cm below the nosing line, x {xs0:.0f} (z {zt0:.1f}) to x {xs1:.1f} (z {Z8:.0f}); "
        f"ends tucked into the slabs; black header x {XT:.0f}..{XT + 1.5:.1f}, y {Y_R0:.0f}..{BY0:.0f}, z -416..{skin_top:.1f} "
        f"over the slab edge; posts at x {', '.join(f'{p:.0f}' for p in posts)}")


# ----------------------------------------------------------------------------- step 4: guardrail
def step4():
    frame = mat("M_Frame")
    folder = "Floor9/Bones/Rail"
    ZT0, ZT1 = Z9 + 102.5, Z9 + 105.0          # 5 cm flat top rail, 2.5 cm thick
    rods = [15.0 + 10.0 * k for k in range(9)]  # 9 rods, 15..95 cm

    def run(prefix, axis, fixed, a0, a1, join0=False, join1=False):
        """join0/join1: that end meets a post of another run at a corner. It gets no post of its own and its bars
        butt against the other run's post and top rail, so no two pieces share a face (no flicker)."""
        n = max(1, int(math.ceil((a1 - a0) / 150.0)))
        step = (a1 - a0) / n
        t0, t1 = (a0 + 2.5 if join0 else a0 - 2.5), (a1 - 2.5 if join1 else a1 + 2.5)
        b0, b1 = (a0 + 2.0 if join0 else a0), (a1 - 2.0 if join1 else a1)
        abox(f"{prefix}_top", axis, fixed, -2.5, 2.5, t0, t1, ZT0, ZT1, frame, folder, "rail")
        abox(f"{prefix}_bottom", axis, fixed, -1.5, 1.5, b0, b1, Z9 + 8.0, Z9 + 10.0, frame, folder, "rail")
        for k, h in enumerate(rods):
            abox(f"{prefix}_rod_{k}", axis, fixed, -0.6, 0.6, b0, b1, Z9 + h - 0.6, Z9 + h + 0.6, frame, folder, "rail")
        np_ = 0
        for k in range(n + 1):
            if (k == 0 and join0) or (k == n and join1):
                continue
            p = a0 + k * step
            abox(f"{prefix}_post_{k}", axis, fixed, -2.0, 2.0, p - 2.0, p + 2.0, Z9, ZT0, frame, folder, "rail")
            np_ += 1
        log(f"RAIL: {prefix} runs {axis} {a0:.0f}..{a1:.0f} at {'y' if axis == 'x' else 'x'} {fixed:.0f}: "
            f"{np_} posts every {step:.0f} cm, 9 rods, top rail 5 cm" + (" (corner ends share the other run's post)"
                                                                         if join0 or join1 else ""))

    e = 6.0                                    # rails stand 6 cm in from the cut edge, on the slab side
    run("f9b_rail_top", "y", OX0 - e, OY0 - e, 700.0)
    run("f9b_rail_right", "x", OY0 - e, OX0 - e, OX1 + e, join0=True, join1=True)
    run("f9b_rail_bottom", "y", OX1 + e, OY0 - e, OY1 + e)      # along the 35 cm bottom facade ledge
    # the 35 cm left facade ledge (y 1309..1344) runs along the top of the bleachers: no long rail along it (it doubled
    # the bleacher edge and stood off the slab edge); it is closed off instead, by a short return at the walkway end
    # and one from the bottom rail's corner post to the glass, so nobody walks out onto it
    # the seat tiers stop 138 cm below floor 9, so the top edge beside the stair is railed to the glass (this also
    # closes off the 35 cm left facade ledge, so that ledge needs no return of its own at this end)
    run("f9b_rail_top_seat", "y", OX0 - e, Y_L1 + 3.0, 1330.0)     # stops short of the facade glass
    run("f9b_rail_ledge_b", "x", OY1 + e, OX1 + e, 1490.0, join0=True)
    log("RAIL: no rail on the top edge for y 700..1003 (the stair arrives there and keeps its own rails); railed "
        "y 1006..1330 above the seat tiers. The left facade ledge has no long rail; a short return closes its far end.")


# ----------------------------------------------------------------------------- step 4b: seat tiers and aisle
def step4b():
    wood, white, black = oak(), mat("M_F9_White"), mat("M_Frame")
    folder = "Floor9/Bones/Bleachers"
    zb = Z8 + BASE_N * RISE                     # the block top: tiers and aisle climb north from here
    d = (BASE_X0 - XT) / NTIER                  # 140 cm
    for k in range(1, NTIER + 1):               # k = 1 is the south (lowest) tier
        x1 = BASE_X0 - (k - 1) * d
        top = zb + k * TIER_RISE
        box(f"f9b_bleach_tier_{k}", x1 - d, x1, SEAT_Y0, BY1, Z8, top - 5.0, wood, folder, "bleach")
        box(f"f9b_bleach_tier_{k}_top", x1 - d, x1, SEAT_Y0, BY1, top - 5.0, top, wood, folder, "bleach")
    ds, hs = (BASE_X0 - XT) / NSTEP, NTIER * TIER_RISE / NSTEP     # 70 x 23 cm: two steps per tier
    for j in range(1, NSTEP + 1):
        x1 = BASE_X0 - (j - 1) * ds
        top = zb + j * hs
        box(f"f9b_bleach_step_{j}", x1 - ds, x1, Y_E, SEAT_Y0, Z8, top - 5.0, wood, folder, "bleach")
        box(f"f9b_bleach_step_{j}_top", x1 - ds, x1, Y_E, SEAT_Y0, top - 5.0, top, wood, folder, "bleach")
    # the tiers stop below floor 9: close the slab edge above them like the rest of the opening edge
    box("f9b_opening_edge_top_seat", OX0, OX0 + 3.0, BY0, OY1, -420.0, -375.0, white, folder, "edge")
    box("f9b_opening_edge_top_seat_cap", OX0, OX0 + 3.0, BY0, OY1, -375.0, -374.0, black, folder, "edge")
    log(f"SEATS: {NTIER} tiers {d:.0f} cm deep x {TIER_RISE:.0f} cm, y {SEAT_Y0:.0f}..{BY1:.0f}, x {XT:.0f}..{BASE_X0:.0f}, "
        f"tops z {zb + TIER_RISE:.1f}..{zb + NTIER * TIER_RISE:.1f}; aisle {NSTEP} steps {ds:.0f} x {hs:.0f} cm, "
        f"y {Y_L1:.0f}..{SEAT_Y0:.0f}; top tier {Z9 - (zb + NTIER * TIER_RISE):.0f} cm below floor 9 (railed, fascia)")


# ----------------------------------------------------------------------------- step 4c: base block and L steps
def step4c():
    wood = oak()
    folder = "Floor9/Bones/Base"
    zb = Z8 + BASE_N * RISE
    zs = [Z8 + 2 * RISE, Z8 + 4 * RISE]          # L2 (outer) and L1 (inner) tops: 34.5 and 69.1 cm
    yl2, yl1 = Y_E + L2_W, Y_E + L2_W + L1_W   # east legs: L2 y 1003..1062.5, L1 ..1118.5, block from there
    pieces = [("block", BASE_X0, BASE_X1, yl1, BY1, zb),
              ("l1_east", BASE_X0, BASE_X1, yl2, yl1, zs[1]), ("l1_south", BASE_X1, L1_X1, yl2, BY1, zs[1]),
              ("l2_east", BASE_X0, L1_X1, Y_E, yl2, zs[0]), ("l2_south", L1_X1, L2_X1, Y_E, BY1, zs[0])]
    for name, x0, x1, y0, y1, top in pieces:
        box(f"f9b_base_{name}", x0, x1, y0, y1, Z8, top - 5.0, wood, folder, "base")
        box(f"f9b_base_{name}_top", x0, x1, y0, y1, top - 5.0, top, wood, folder, "base")
    log(f"BASE: block x {BASE_X0:.0f}..{BASE_X1:.0f}, y {yl1:.1f}..{BY1:.0f}, top {zb - Z8:.1f} cm; L1 (top "
        f"{zs[1] - Z8:.1f} cm) and L2 (top {zs[0] - Z8:.1f} cm) wrap its east side (y {Y_L1:.0f}..{yl1:.1f}) and south "
        f"side (to x {L1_X1:.1f} / {L2_X1:.0f}); the steel stair lands on floor 8 beside L2")


# ----------------------------------------------------------------------------- step 5: offices
def step5():
    paint = mat("M_Wall_Paint")
    folder = "Floor9/Bones/Offices"
    YB, YF = -1330.0, -900.0
    bnds = [0.0, 370.0, 740.0, 1110.0, 1480.0]
    wall_flag[0] = True
    wx = []
    for k, b in enumerate(bnds):
        if k == 0:
            x0, x1 = b, b + 12.0
        elif k == len(bnds) - 1:
            x0, x1 = b - 12.0, b
        else:
            x0, x1 = b - 6.0, b + 6.0
        wx.append((x0, x1))
        box(f"f9b_office_wall_{k}", x0, x1, YB, YF, Z9, C9, paint, folder + "", "office")
    wall_flag[0] = False
    for i in range(4):
        xa, xb = wx[i][1], wx[i + 1][0]
        d0 = xa + (xb - xa - 100.0) / 2.0
        d1 = d0 + 100.0
        glass_front(f"f9b_office_{i + 1}_front", "x", YF, xa, xb, d0, d1, (0.0, -1.0), folder, "office")
        log(f"office {i + 1}: clear x {xa:.0f}..{xb:.0f} ({xb - xa:.0f} wide), y {YB:.0f}..{YF:.0f}, door x {d0:.0f}..{d1:.0f}")
    log("offices: nearest to the elevator starts at x 0; elevator approach (x < 0) is untouched")


# ----------------------------------------------------------------------------- step 6: cafe
def step6():
    paint, white = mat("M_Wall_Paint"), mat("M_F9_White")
    folder = "Floor9/Bones/Cafe"
    wall_flag[0] = True
    box("f9b_cafe_wall_side", -1475.0, -760.0, 400.0, 412.0, Z9, C9, paint, folder, "cafe")
    box("f9b_cafe_pier_a", -772.0, -754.0, 412.0, 470.0, Z9, C9, paint, folder, "cafe")
    box("f9b_cafe_pier_b", -772.0, -754.0, 1272.0, 1330.0, Z9, C9, paint, folder, "cafe")
    box("f9b_cafe_header", -772.0, -754.0, 470.0, 1272.0, -130.0, C9, white, folder, "cafe")
    wall_flag[0] = False
    log("cafe: footprint x -1475..-760, y 400..1330; side wall at y 400, front open between the piers "
        "(y 470..1272, 295 cm clear under the header)")


# ----------------------------------------------------------------------------- step 7: store
def step7():
    paint = mat("M_Wall_Paint")
    folder = "Floor9/Bones/Store"
    wall_flag[0] = True
    box("f9b_store_wall_n", -1475.0, -1090.0, 28.0, 40.0, Z9, C9, paint, folder, "store")       # stair-core side
    box("f9b_store_wall_s", -1475.0, -1090.0, -1090.0, -1078.0, Z9, C9, paint, folder, "store")  # elevator side
    wall_flag[0] = False
    glass_front("f9b_store_front", "y", -1090.0, -1078.0, 28.0, -585.0, -465.0, (-1.0, 0.0), folder, "store")
    log("store: x -1475..-1090, y -1090..40; front glass at x -1090 with a 120 cm door opening y -585..-465")


# ----------------------------------------------------------------------------- step 8: lights
def inside(x, y, r, m=0.0):
    return r[0] - m <= x <= r[1] + m and r[2] - m <= y <= r[3] + m


LIGHT_CD = 60.0              # rect light intensity, candelas (about 2x the earlier 30 cd points)
LIGHT_SIZE = 60.0            # source width and height, cm


def rlight(label, x, y, z, folder, cd=None, reach=700.0, width=LIGHT_SIZE, height=LIGHT_SIZE, shadows=False):
    """RectLight facing straight down, soft and flat on the ceiling. Facing down with yaw 0, the source width runs
    along world y and the source height along world x."""
    a = eas.spawn_actor_from_class(unreal.RectLight, unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=-90.0, yaw=0.0))
    c = a.get_component_by_class(unreal.RectLightComponent)
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    c.set_editor_property("intensity", LIGHT_CD if cd is None else cd)
    c.set_editor_property("source_width", width)
    c.set_editor_property("source_height", height)
    c.set_editor_property("attenuation_radius", reach)
    c.set_editor_property("use_temperature", True)
    c.set_editor_property("temperature", 4000.0)
    c.set_editor_property("cast_shadows", shadows)
    a.set_actor_label(label)
    a.set_folder_path(folder)
    made.append((a, "light"))
    return a


def step8():
    Z9L, Z8L = -38.0, -418.0      # 2 cm under the ceiling underside (-36 / -416)
    xs = [-1400.0 + 400.0 * k for k in range(8)]
    ys = [-1200.0 + 400.0 * k for k in range(7)]
    n9 = n8 = 0
    for x in xs:
        for y in ys:
            if inside(x, y, ELEV_RECT) or inside(x, y, STAIR_CORE_RECT):
                continue
            if not inside(x, y, OFFICE_RECT) and not inside(x, y, COFFER_RECT, 30.0):
                if not any(inside(x, y, w, 30.0) for w in wall_boxes):
                    # the aisle duct (y 780..820) hangs below the ceiling: move that row clear of it on floor 9
                    y9 = 700.0 if abs(y - 800.0) < 1.0 else y
                    rlight(f"f9b_light_{n9:02d}", x, y9, Z9L, "Floor9/Bones/Lights")
                    n9 += 1
            if not inside(x, y, OPEN_RECT):
                rlight(f"f8b_light_{n8:02d}", x, y, Z8L, "Floor8/Bones/Lights")
                n8 += 1
    # two lights per office (clear of the beams at x 85..115, 665..695, 1245..1275 and the north duct)
    k = 0
    for cx in (185.0, 555.0, 925.0, 1330.0):
        for y in (-1240.0, -1100.0):
            rlight(f"f9b_light_office_{k:02d}", cx, y, Z9L, "Floor9/Bones/Lights")
            n9 += 1
            k += 1
    # atrium: one long thin RectLight under each flush linear strip in the atrium ceiling. They reach floor 8 (650 cm
    # down) with a long attenuation radius, and cast soft shadows so the stair and bleachers sit on the floor.
    na = 0
    xc = (ACX0 + ACX1) / 2.0
    for y in strip_ys():
        rlight(f"f9b_light_atrium_{na:02d}", xc, y, ACZ0 - 1.6, "Floor9/Bones/Lights", cd=STRIP_CD, reach=1600.0,
               width=STRIP_W, height=STRIP_LEN, shadows=True)
        na += 1
    log(f"lights: {na} f9b_light_atrium_* RectLights, {STRIP_LEN:.0f} x {STRIP_W:.0f} cm, one under each atrium strip "
        f"(z {ACZ0 - 1.6:.1f}), {STRIP_CD:.0f} cd each, reach 1600 cm, soft shadows (floor 8 under the opening about "
        f"as bright as the rest of floor 8); floor 9 grid points under the atrium ceiling and floor 8 grid points "
        f"inside the opening are dropped")
    log(f"lights: {n9} RectLights on floor 9 (z {Z9L:.0f}), {n8} on floor 8 (z {Z8L:.0f}); {LIGHT_SIZE:.0f}x{LIGHT_SIZE:.0f} cm, "
        f"facing down, {LIGHT_CD:.0f} cd, 4000 K, no shadows, grid every 400 cm")


# ----------------------------------------------------------------------------- step 9: clash check
def overlap(a, b, eps=0.1):
    return all(a[i] < b[i + 1] - eps and b[i] < a[i + 1] - eps for i in (0, 2, 4))


def step9():
    refs = []
    for a in eas.get_all_level_actors():
        lab, fol = label_of(a), folder_of(a)
        kind = None
        if fol in ("Tower/F9/Elevator", "Tower/Lift/F9", "Tower/F8/Elevator", "Tower/Lift/F8"):
            kind = "elevator"
        elif lab.startswith("stairs_"):
            kind = "stairs"
        elif lab.startswith("tower_f9_shaft"):
            kind = "shaft"
        elif fol.startswith(("Tower/F9/Facade", "Tower/F8/Facade")):
            kind = "facade"
        elif fol.startswith("Floor9/") and not fol.startswith("Floor9/Bones"):
            kind = "kept"
        if kind:
            try:
                refs.append((kind, lab, bounds(a)))
            except Exception:  # noqa: BLE001
                pass
    news = []
    for a, part in made:
        if part == "light":
            continue
        news.append((label_of(a), part, bounds(a)))
    clashes = notes = 0
    for lab, part, b in news:
        for kind, rlab, rb in refs:
            if not overlap(b, rb):
                continue
            if kind == "kept":
                notes += 1
                if notes <= 60:
                    log(f"NOTE {lab} overlaps kept {rlab} (ceiling/shell)")
            else:
                clashes += 1
                log(f"CLASH {lab} with {kind} {rlab}")
        if b[0] < -1494.0 or b[1] > 1494.0 or b[2] < -1344.0 or b[3] > 1344.0:
            if not (part == "slab" and lab.startswith(("f9b_slab_", "f8b_ceil_"))):
                clashes += 1
                log(f"CLASH {lab} outside the facade inner line x +-1494 / y +-1344: {fmt(b)}")
    # new against new, different parts
    self_n = 0
    for i in range(len(news)):
        for j in range(i + 1, len(news)):
            if news[i][1] == news[j][1]:
                continue
            if {news[i][1], news[j][1]} <= {"slab", "edge", "ceil"}:
                continue
            if overlap(news[i][2], news[j][2]):
                self_n += 1
                if self_n <= 60:
                    log(f"CLASH(new/new) {news[i][0]} [{news[i][1]}] with {news[j][0]} [{news[j][1]}]")
    # nothing from the offices, cafe or store may hang over the opening
    hang = 0
    for lab, part, b in news:
        if part in ("office", "cafe", "store") and b[0] < OX1 and b[1] > OX0 and b[2] < OY1 and b[3] > OY0:
            hang += 1
            log(f"CLASH {lab} [{part}] hangs over the opening")
    log(f"check: {hang} office/cafe/store pieces over the opening")
    for kind, rlab, rb in refs:
        if kind in ("elevator", "stairs", "shaft") and rb[0] < OX1 and rb[1] > OX0 and rb[2] < OY1 and rb[3] > OY0:
            clashes += 1
            log(f"CLASH opening overlaps {kind} {rlab}")
    ea = (-965.0, -820.0, -1113.0, -900.0)
    on_hole = ea[0] < OX1 and ea[1] > OX0 and ea[2] < OY1 and ea[3] > OY0
    log(f"check: elevator door approach x -965..-820, y > -1113 on solid floor: {'NO, CLASH' if on_hole else 'yes'}")
    log(f"clash check: {clashes} CLASH vs elevator/stairs_*/tower_f9_shaft*/facade, {self_n} new/new overlaps, "
        f"{notes} notes vs kept ceiling and shell pieces; {len(news)} non-light new actors, "
        f"{len(made) - len(news)} lights")


# ----------------------------------------------------------------------------- run
def main():
    log("f89_bones: floors 8 and 9 bones (never saves)")
    section("0 read dims, destroy f9b_/f8b_", step0)
    section("1 clear floors 8 and 9", step1)
    section("2 atrium opening in slab, skin, floor-8 ceiling", step2)
    section("2b atrium ceiling and linear lights", step2b)
    section("3 open stair", step3)
    section("4 guardrail", step4)
    section("4b bleachers", step4b)
    section("4c seating base", step4c)
    section("5 offices", step5)
    section("6 cafe", step6)
    section("7 store", step7)
    section("8 lights", step8)
    section("9 clash check", step9)
    log("")
    log(f"done: {len(made)} f9b_/f8b_ actors created. NOT saved: save the level yourself.")


try:
    main()
except Exception:  # noqa: BLE001
    log("ERROR: main failed\n" + traceback.format_exc())
finally:
    write_log()
