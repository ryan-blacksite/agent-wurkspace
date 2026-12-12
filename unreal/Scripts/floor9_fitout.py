"""Floor 9 fit-out, second pass fit-out (prefix f9x_): offices, desk pods, meeting rooms, huddle space, curved wall, shelving wall.

Second pass (Dec 12, Bridget's #174 cleanup list): furnishes the four existing f9b_office_* rooms instead of building
new office shells over them; moves the desk pods clear of the office fronts; keeps the glass rooms under the ducts
(ROOM_TOP) and relays meet_1/meet_2 beside the boardroom; clads the warm-tan f9b_* fit-out walls in white
(f9x_clad_*); charcoal divider fabric; real task chairs, monitors and planters from /Game/FurnitureHQ and /Game/Furniture.

Eli (Dec 12): Ryan wants floors 8 and 9 built out for the first time, upscale tech-startup vibe. This is Quinn's
piece -- floor 9 only, prefix f9x_. It NEVER saves the level and NEVER touches Floor1; the PC Claude session runs it:

    py "Scripts/floor9_fitout.py"

Log: Scripts/floor9_fitout.txt (overwritten every run).

Units are Unreal cm, world coordinates. Floor 9 walking surface z -380, ceiling z -35 (tower_levels.py: zf(9), ceiling(9)).
Every actor is a StaticMeshActor spawned from /Engine/BasicShapes (a Static root), filed under Floor9/Fitout, labelled
f9x_*, and its material slot 0 is set on every generated mesh. Safe to re-run: it destroys every f9x_* actor first and
rebuilds only that prefix. Nothing else in the level is moved, replaced or deleted.

Clearance (city_clear-style, scoped to floor 9). city_clear.py's PROTECTED list covers the whole tower, so importing it
directly would report every spot inside the tower as blocked. This script therefore carries its own scan in the same
style: it collects one obstacle box per visible static-mesh component on floor 9 (the z -380..-35 band), leaves out its
own f9x_ prefix, leaves out the building shell / bones it builds among (SHELL_PREFIX below), and treats anything thinner
than SURFACE_H (40 cm) as ground, not an obstacle. Before each piece it checks the spot is free of obstacles AND that
there is floor 9 under it (a downward trace that must land near z -380, so nothing is built over the atrium void). A
blocked spot is skipped and logged, never forced.

What it builds (each piece is gated by the clearance check and skipped, with a log line, when its spot is not free):
  1  glass-front private offices along the -y (east) outer wall, thin black frames, white desk + grey chair inside
  2  open desk pods down the middle: white desks on black frames, dark-grey fabric divider screens, planters
  3  glass meeting rooms (black grid frame) and a boardroom with a long oak table
  4  a round huddle space: curved wall, whiteboards, a round table and stools
  5  a curved meeting wall with oak fins
  6  a black steel mesh shelving wall full of plants

Palette (Eli): whites, greys, glass, black metal and dark greys, oak as accents only -- no browns beyond the oak.
Plants need a foliage green, which is the one non-palette colour and is used only for plant leaves (flagged for review).

ASSUMPTIONS / EDGE CASES for Bridget + Kori to confirm against the live level (the clearance check keeps this safe to
run even if they are wrong -- blocked spots are skipped, not forced):
  * Floor 9 plan taken from f89_bones.py: atrium void x 100..1459 / y 149..1309, elevator core x -1090..-700 /
    y -1360..-1100, stair core x -1560..-980 / y 40..370, and the f9b_ office / cafe / store bones. Candidate zones
    avoid those. If the bones were never run (floor is an empty shell), the same zones still build -- the ground trace
    and the obstacle scan adapt to whatever is actually there.
  * SHELL_PREFIX lists the structure this fits out among (slab, skin, ceiling, facade / curtain wall, shaft, atrium
    stair + rail). Existing fit-out furniture (f9_ coffee shop, f9b_ office / cafe / store walls) is treated as an
    OBSTACLE, so no f9x_ piece is dropped on top of it. Confirm the facade / curtain-wall label if it differs.
  * The -y (east) outer-wall office run sits next to the elevator approach f89_bones left untouched (x < 0). Confirm
    whether that approach must stay clear; if so, drop the x < 0 office bays.
"""

import math
import os
import traceback

import unreal

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

CUBE, CYL = "/Engine/BasicShapes/Cube", "/Engine/BasicShapes/Cylinder"
PREFIX = "f9x_"
FOLDER = "Floor9/Fitout"

Z9, C9 = -380.0, -35.0                 # floor 9 walking surface, ceiling
SURFACE_H = 40.0                       # boxes thinner than this are ground, not obstacles
MARGIN = 50.0                         # clearance margin, cm
L = []
made = []                              # actors created this run
MATS = {}

# ----------------------------------------------------------------------------- floor 9 plan (from f89_bones.py)
ATRIUM = (100.0, 1459.0, 149.0, 1309.0)        # double-height void: no floor 9 here
ELEV = (-1090.0, -700.0, -1360.0, -1100.0)     # elevator core
STAIR = (-1560.0, -980.0, 40.0, 370.0)         # stair core
# structure / bones this fits out among -- NOT furniture obstacles (thin slabs are auto-excluded anyway)
SHELL_PREFIX = ("tower_", "f9_floor", "f9_ceiling", "f9_shaft", "wall_glass", "f9b_slab", "f9b_skin", "f8b_ceil",
                "f9b_atrium", "f9b_opening", "f9b_rail", "f9b_stair", "f9b_bleach", "f9b_base", "f9b_light",
                "f8b_light", "f9_light", "f9_bones")

# candidate zones (x0, x1, y0, y1) on usable floor 9, chosen to avoid the void, cores and existing shells
ZONE_OFFICE = (-680.0, 1440.0, -1320.0, -920.0)    # along the -y (east) outer wall
ZONE_DESKS = (-660.0, 1420.0, -830.0, 100.0)       # the middle strip, south of the atrium (clear of the office fronts)
ZONE_MEET = (-680.0, 80.0, 170.0, 1280.0)          # west of the atrium void
ROOM_TOP = -110.0                                  # glass rooms stop just under the ducts (bottom z -105)


def log(s):
    L.append(str(s))
    try:
        unreal.log("floor9_fitout: " + str(s))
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
def make_flat(name, rgb, rough=0.6, glow=0.0):
    folder = "/Game/Floors89"
    m = unreal.load_asset(f"{folder}/{name}") or tools.create_asset(name, folder, unreal.Material,
                                                                   unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    c.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    if glow:
        g = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -200, 100)
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 120)
        k.set_editor_property("r", glow)
        mel.connect_material_expressions(c, "", g, "A")
        mel.connect_material_expressions(k, "", g, "B")
        mel.connect_material_property(g, "", MP.MP_EMISSIVE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 200)
    r.set_editor_property("r", rough)
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mel.recompile_material(m)
    return m


# palette: logical name -> (real floor-9 material to try, fallback flat rgb, roughness)
PALETTE = {
    "white":     ("M_F9_White",     (0.82, 0.82, 0.80), 0.55),
    "board":     ("M_F9_White",     (0.90, 0.90, 0.89), 0.35),
    "deskwhite": ("M_F9_DeskWhite", (0.85, 0.85, 0.84), 0.45),
    "black":     ("M_F9_Black",     (0.06, 0.06, 0.065), 0.40),
    "frame":     ("M_Frame",        (0.05, 0.05, 0.055), 0.40),
    "steel":     ("M_F9_Black",     (0.10, 0.10, 0.11), 0.35),
    "glass":     ("M_Glass",        (0.74, 0.78, 0.80), 0.08),
    "carpet":    ("M_F9_Carpet",    (0.45, 0.45, 0.47), 0.90),
    "fabric":    ("M_F9X_FabricGrey", (0.05, 0.05, 0.055), 0.95),  # own charcoal: M_F9_Fabric reads brown
    "felt":      ("M_F9_Felt",      (0.35, 0.36, 0.38), 0.95),
    "concrete":  ("M_F9_Concrete",  (0.50, 0.50, 0.50), 0.70),
    "pot":       ("M_F9_Black",     (0.20, 0.20, 0.21), 0.60),
    "oak":       ("M_F9X_Oak",      (0.72, 0.58, 0.40), 0.55),   # accent wood only
    "plant":     ("M_F9X_Plant",    (0.30, 0.45, 0.30), 0.80),   # foliage green (non-palette, plants only)
}


def mat(key):
    if key in MATS:
        return MATS[key]
    name, rgb, rough = PALETTE[key]
    m = None
    for base in ("/Game/Materials/Floor9/", "/Game/Materials/", "/Game/Materials/CEO/", "/Game/Materials/Kitchen/"):
        m = unreal.load_asset(base + name)
        if m:
            break
    if m is None:
        m = make_flat("M_F9X_" + key.capitalize(), rgb, rough)
        log(f"material {key}: {name} not found, created /Game/Floors89/M_F9X_{key.capitalize()}")
    else:
        log(f"material {key}: {m.get_path_name()}")
    MATS[key] = m
    return m


# ----------------------------------------------------------------------------- geometry helpers (Static root + slot 0)
def _register(a, label, material, part):
    a.set_actor_label(PREFIX + label)
    a.set_folder_path(FOLDER)
    comp = a.static_mesh_component
    if material is not None:
        comp.set_material(0, material)          # material slot set on every generated mesh
    made.append(a)
    return a


def box(label, x0, x1, y0, y1, z0, z1, material, part="prop"):
    if x1 - x0 < 0.5 or y1 - y0 < 0.5 or z1 - z0 < 0.5:
        log(f"skipped degenerate {label}")
        return None
    a = eas.spawn_actor_from_object(unreal.load_asset(CUBE),
                                    unreal.Vector((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0))
    a.set_actor_scale3d(unreal.Vector((x1 - x0) / 100.0, (y1 - y0) / 100.0, (z1 - z0) / 100.0))
    return _register(a, label, material, part)


def cyl(label, x, y, z0, z1, r, material, part="prop"):
    a = eas.spawn_actor_from_object(unreal.load_asset(CYL), unreal.Vector(x, y, (z0 + z1) / 2.0))
    a.set_actor_scale3d(unreal.Vector(r / 50.0, r / 50.0, (z1 - z0) / 100.0))
    return _register(a, label, material, part)


def rbox(label, cx, cy, cz, sx, sy, sz, yaw, material, part="prop"):
    """Box of size (sx, sy, sz) centred on (cx, cy, cz), rotated about z by yaw degrees."""
    a = eas.spawn_actor_from_object(unreal.load_asset(CUBE), unreal.Vector(cx, cy, cz))
    a.set_actor_scale3d(unreal.Vector(sx / 100.0, sy / 100.0, sz / 100.0))
    a.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw), False)
    return _register(a, label, material, part)


def arc(label, cx, cy, radius, a0, a1, nseg, z0, z1, thick, material, part="prop"):
    """A curved wall: nseg short box segments approximating an arc from a0 to a1 degrees about (cx, cy)."""
    out = []
    for i in range(nseg):
        t0 = a0 + (a1 - a0) * i / nseg
        t1 = a0 + (a1 - a0) * (i + 1) / nseg
        tm = math.radians((t0 + t1) / 2.0)
        seg = math.radians(t1 - t0) * radius
        x = cx + radius * math.cos(tm)
        y = cy + radius * math.sin(tm)
        yaw = math.degrees(tm) + 90.0
        out.append(rbox(f"{label}_{i:02d}", x, y, (z0 + z1) / 2.0, seg + 2.0, thick, z1 - z0, yaw, material, part))
    return out


# ----------------------------------------------------------------------------- clearance (city_clear-style, floor 9)
class Clearance:
    def __init__(self, log=log):
        self.log = log
        self.boxes = []
        self.world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
        n = 0
        for a in eas.get_all_level_actors():
            label = a.get_actor_label()
            if label.startswith(PREFIX) or label.startswith(SHELL_PREFIX):
                continue
            cls = a.get_class().get_name()
            if cls.startswith(("Landscape", "WorldPartitionHLOD")) or "HLOD" in label:
                continue
            for c in a.get_components_by_class(unreal.StaticMeshComponent):
                if not c.is_visible() or isinstance(c, unreal.InstancedStaticMeshComponent):
                    continue
                o, e = unreal.SystemLibrary.get_component_bounds(c)[:2]
                b = (o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, o.z - e.z, o.z + e.z)
                if e.x > 10000.0 and e.y > 10000.0:        # sky sphere, terrain: encloses the floor, not an obstacle
                    continue
                if b[5] - b[4] < SURFACE_H:                 # thin: ground / finish, not an obstacle
                    continue
                if b[5] < Z9 - 5.0 or b[4] > C9 + 5.0:      # not on floor 9 (floor 8 below, floor 10 above)
                    continue
                self.boxes.append((b, label))
                n += 1
        self.log(f"clearance: {n} floor-9 obstacle boxes (own {PREFIX} and shell excluded; thin pieces are ground)")

    def blocked(self, x0, x1, y0, y1, z0, z1, margin=MARGIN):
        for b, who in self.boxes:
            if (x0 - margin < b[1] and b[0] - margin < x1 and y0 - margin < b[3] and b[2] - margin < y1
                    and z0 < b[5] and b[4] < z1):
                return who
        return None

    def ground(self, x, y):
        # from 10 cm above floor 9 (a trace from the sky stops on the roof and upper floors, and one from higher up
        # lands on furniture this run just placed); over the atrium void it reaches floor 8, which free() rejects
        r = unreal.SystemLibrary.line_trace_single(self.world, unreal.Vector(x, y, Z9 + 10.0),
                                                   unreal.Vector(x, y, Z9 - 600.0),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [],
                                                   unreal.DrawDebugTrace.NONE, True)
        h = r if isinstance(r, unreal.HitResult) else (r[0] if isinstance(r, (tuple, list)) and r else None)
        if h is None:
            return None
        t = h.to_tuple()
        return t[5].z if t[0] else None

    def free(self, x0, x1, y0, y1, z0, z1, what):
        """True (and logs) only if the box is free of obstacles AND has floor 9 under its centre."""
        why = self.blocked(x0, x1, y0, y1, z0, z1)
        if why is not None:
            self.log(f"skip {what}: blocked by {why}")
            return False
        g = self.ground((x0 + x1) / 2.0, (y0 + y1) / 2.0)
        if g is None or abs(g - Z9) > 30.0:
            self.log(f"skip {what}: no floor 9 under it (ground z {g})")
            return False
        return True


# ----------------------------------------------------------------------------- furniture primitives
def desk(label, x, y, w, d, facing, clear):
    """A desk: white top on a black frame, at (x, y), w along x, d along y. facing: +1/-1 which side the user sits."""
    if not clear.free(x - w / 2, x + w / 2, y - d / 2, y + d / 2, Z9, Z9 + 80.0, label):
        return False
    top = box(f"{label}_top", x - w / 2, x + w / 2, y - d / 2, y + d / 2, Z9 + 72.0, Z9 + 76.0, mat("deskwhite"), "desk")
    for sx in (-1, 1):
        box(f"{label}_leg{sx:+d}", x + sx * (w / 2 - 6) - 3, x + sx * (w / 2 - 6) + 3, y - d / 2 + 6, y + d / 2 - 6,
            Z9, Z9 + 72.0, mat("black"), "desk")
    chair(label + "_chair", x, y - facing * (d / 2 + 34.0), clear, face=(0.0, float(facing)))
    prop(PROPS + "SM_f9_monitor", label + "_monitor", x, y + facing * (d / 2 - 18.0), Z9 + 76.0,
         math.degrees(math.atan2(-facing, 0.0)), "desk")   # the monitor mesh faces +x at yaw 0
    return top is not None


PROPS = "/Game/FurnitureHQ/bsl_floor9/"
PLANTER = "/Game/Furniture/kt_furn_planter_floor/kt_furn_planter_floor/StaticMeshes/kt_furn_planter_floor"
PLANT_SMALL = "/Game/Furniture/kt_decor_plant_small/kt_decor_plant_small/StaticMeshes/kt_decor_plant_small"
PROP_SLOTS = {"porcelain": "white", "steel": "steel", "black": "black", "glass": "glass", "white": "deskwhite",
              "grey": "fabric", "screen": "black", "terra": "pot", "walnut": "pot", "ceramic": "white"}


def prop(path, label, x, y, z, yaw, part, scale=1.0):
    """A real mesh (furniture prop or plant), every material slot set from the palette by its slot name."""
    sm = unreal.load_asset(path)
    if sm is None:
        log(f"missing mesh {path}: {label} not placed")
        return None
    a = eas.spawn_actor_from_object(sm, unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_scale3d(unreal.Vector(scale, scale, scale))
    comp = a.static_mesh_component
    for i, slot in enumerate(sm.get_editor_property("static_materials")):
        n = str(slot.get_editor_property("material_slot_name")).lower()
        key = next((v for k, v in PROP_SLOTS.items() if n.startswith(k)), None)
        if key:
            comp.set_material(i, mat(key))
    a.set_actor_label(PREFIX + label)
    a.set_folder_path(FOLDER)
    made.append(a)
    return a


def chair(label, x, y, clear, face=(0.0, -1.0)):
    """Task chair (real prop) at (x, y), turned to face direction face=(dx, dy)."""
    if not clear.free(x - 30, x + 30, y - 30, y + 30, Z9, Z9 + 95.0, label):
        return False
    prop(PROPS + "SM_f9_task_chair", label, x, y, Z9, math.degrees(math.atan2(face[1], face[0])), "chair")
    return True


def planter(label, x, y, clear, r=22.0, z0=None):
    """A real potted plant in a black pot. z0: a small plant standing on a shelf at that height instead."""
    if z0 is not None:
        prop(PLANT_SMALL, label, x, y, z0, 0.0, "plant", scale=max(1.0, r / 9.0))
        return True
    if not clear.free(x - r, x + r, y - r, y + r, Z9, Z9 + 120.0, label):
        return False
    prop(PLANTER, label, x, y, Z9, 0.0, "planter", scale=max(0.45, r / 36.0))
    return True


def screen(label, x0, x1, y, clear, h=150.0):
    """A fabric divider screen along x at y."""
    if not clear.free(x0, x1, y - 4, y + 4, Z9, Z9 + h, label):
        return False
    box(f"{label}_panel", x0, x1, y - 3, y + 3, Z9 + 6.0, Z9 + h, mat("fabric"), "screen")
    box(f"{label}_foot", x0, x1, y - 12, y + 12, Z9, Z9 + 6.0, mat("black"), "screen")
    return True


# ----------------------------------------------------------------------------- piece 1: glass-front offices along the -y wall
OFFICE_BAYS = ((12.0, 364.0), (376.0, 734.0), (746.0, 1104.0), (1116.0, 1468.0))   # f9b_office_1..4 (f89_bones)
OFFICE_BACK, OFFICE_FRONT = -1330.0, -900.0


def offices(clear):
    """Furnish the four glass-front offices f89_bones already built along the -y wall (their walls, glass fronts and
    doors stay theirs): a desk facing the door, a task chair, two guest chairs, a planter in the back corner. The
    first pass tried to build its own office shells here, which collided with these and with the north duct."""
    for i, (xa, xb) in enumerate(OFFICE_BAYS):
        lab = f"office_{i+1}"
        cx = (xa + xb) / 2
        desk(f"{lab}_desk", cx, -1170.0, 160.0, 70.0, +1, clear)       # seated on the back-wall side, facing the door
        for k, dx in enumerate((-45.0, 45.0)):
            gx = cx + dx
            if clear.free(gx - 26, gx + 26, -1080.0, -1030.0, Z9, Z9 + 90.0, f"{lab}_guest_{k}"):
                prop(PROPS + "SM_f9_side_chair", f"{lab}_guest_{k}", gx, -1055.0, Z9, -90.0, "office")
        planter(f"{lab}_plant", xb - 70.0, OFFICE_BACK + 80.0, clear, r=18.0)


def clad_walls():
    """White finish panels (1 cm proud, f9x_) over every face of floor 9's own fit-out walls that use the warm
    M_Wall_Paint (f89_bones' office, cafe and store walls), so the floor keeps to Ryan's palette (no browns) without
    touching another script's actors. Shared tower / stair-core walls are left alone."""
    n = 0
    for a in eas.get_all_level_actors():
        label = a.get_actor_label()
        if not label.startswith("f9b_") or not isinstance(a, unreal.StaticMeshActor):
            continue
        c = a.static_mesh_component
        if not any(c.get_material(i) and c.get_material(i).get_name() == "M_Wall_Paint"
                   for i in range(c.get_num_materials())):
            continue
        o, e = a.get_actor_bounds(False)
        x0, x1, y0, y1 = o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y
        z0, z1 = max(o.z - e.z, Z9), min(o.z + e.z, C9)
        if z1 - z0 < 10.0:
            continue
        w = mat("white")
        box(f"clad_{label}_xa", x0 - 1.0, x0, y0, y1, z0, z1, w, "clad")
        box(f"clad_{label}_xb", x1, x1 + 1.0, y0, y1, z0, z1, w, "clad")
        box(f"clad_{label}_ya", x0 - 1.0, x1 + 1.0, y0 - 1.0, y0, z0, z1, w, "clad")
        box(f"clad_{label}_yb", x0 - 1.0, x1 + 1.0, y1, y1 + 1.0, z0, z1, w, "clad")
        n += 1
    log(f"clad {n} f9b walls in white")


# ----------------------------------------------------------------------------- piece 2: open desk pods in the middle
def desk_pods(clear):
    x0, x1, y0, y1 = ZONE_DESKS
    pod_w, pod_d = 280.0, 150.0
    gap_x, gap_y = 60.0, 220.0
    ny = int((y1 - y0) // (pod_d + gap_y))
    nx = int((x1 - x0) // (pod_w + gap_x))
    for iy in range(ny):
        for ix in range(nx):
            px = x0 + ix * (pod_w + gap_x)
            py = y0 + iy * (pod_d + gap_y)
            lab = f"pod_{iy*nx+ix+1:02d}"
            # two desks back to back, a fabric screen between, planters at the ends
            desk(f"{lab}_desk_a", px + pod_w / 2, py + pod_d / 4, pod_w - 40, 66.0, -1, clear)
            desk(f"{lab}_desk_b", px + pod_w / 2, py + 3 * pod_d / 4, pod_w - 40, 66.0, +1, clear)
            screen(f"{lab}_screen", px + 20, px + pod_w - 20, py + pod_d / 2, clear)
            planter(f"{lab}_planter_a", px + 14, py + pod_d / 2, clear, r=15.0)
            planter(f"{lab}_planter_b", px + pod_w - 14, py + pod_d / 2, clear, r=15.0)


# ----------------------------------------------------------------------------- piece 3: glass meeting rooms + boardroom
def meeting_room(label, x0, x1, y0, y1, clear, door_side="x"):
    """A glass meeting room: black grid frame, glass panes, a table and chairs inside."""
    frame, glass = mat("frame"), mat("glass")
    top = ROOM_TOP
    if not clear.free(x0, x1, y0, y1, Z9, top, label):
        return False
    # glass walls on all four sides with a grid frame (sill, head, corner posts). Panes are inset along the wall's
    # length and thin across it (the first pass inset both ways, so the 5 cm side walls came out degenerate).
    for w, (wx0, wx1, wy0, wy1, along_x) in enumerate(((x0, x1, y0, y0 + 5, True), (x0, x1, y1 - 5, y1, True),
                                                       (x0, x0 + 5, y0, y1, False), (x1 - 5, x1, y0, y1, False))):
        box(f"{label}_sill_{w}", wx0, wx1, wy0, wy1, Z9, Z9 + 6, frame, "meet")
        box(f"{label}_head_{w}", wx0, wx1, wy0, wy1, top - 6, top, frame, "meet")
        if along_x:
            box(f"{label}_pane_{w}", wx0 + 4, wx1 - 4, wy0 + 1.5, wy1 - 1.5, Z9 + 6, top - 6, glass, "meet")
        else:
            box(f"{label}_pane_{w}", wx0 + 1.5, wx1 - 1.5, wy0 + 4, wy1 - 4, Z9 + 6, top - 6, glass, "meet")
    for k, (px, py) in enumerate(((x0, y0), (x1 - 5, y0), (x0, y1 - 5), (x1 - 5, y1 - 5))):
        box(f"{label}_post_{k}", px, px + 5, py, py + 5, Z9, top, frame, "meet")
    # mullions along the long walls
    span = (x1 - x0) if door_side == "x" else (y1 - y0)
    for k in range(1, int(span // 120)):
        t = x0 + k * 120 if door_side == "x" else y0 + k * 120
        if door_side == "x":
            box(f"{label}_mul_y0_{k}", t - 2, t + 2, y0, y0 + 5, Z9 + 6, top - 6, frame, "meet")
            box(f"{label}_mul_y1_{k}", t - 2, t + 2, y1 - 5, y1, Z9 + 6, top - 6, frame, "meet")
        else:
            box(f"{label}_mul_x0_{k}", x0, x0 + 5, t - 2, t + 2, Z9 + 6, top - 6, frame, "meet")
            box(f"{label}_mul_x1_{k}", x1 - 5, x1, t - 2, t + 2, Z9 + 6, top - 6, frame, "meet")
    # table + chairs inside
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    tw, td = min(240.0, (x1 - x0) - 120), min(110.0, (y1 - y0) - 120)
    box(f"{label}_table", cx - tw / 2, cx + tw / 2, cy - td / 2, cy + td / 2, Z9 + 72, Z9 + 76, mat("deskwhite"),
        "meet")
    for sx in (-1, 1):
        box(f"{label}_tableleg{sx:+d}", cx + sx * (tw / 2 - 20) - 4, cx + sx * (tw / 2 - 20) + 4, cy - td / 2 + 10,
            cy + td / 2 - 10, Z9, Z9 + 72, mat("black"), "meet")
    for k in range(3):
        chair(f"{label}_chair_a{k}", cx - tw / 2 + 40 + k * (tw - 80) / 2, cy - td / 2 - 34, clear, face=(0.0, 1.0))
        chair(f"{label}_chair_b{k}", cx - tw / 2 + 40 + k * (tw - 80) / 2, cy + td / 2 + 34, clear, face=(0.0, -1.0))
    return True


def boardroom(clear):
    """The boardroom: a long oak table, many chairs, a screen on the wall."""
    x0, x1, y0, y1 = ZONE_MEET[0] + 20, ZONE_MEET[0] + 480, ZONE_MEET[2] + 20, ZONE_MEET[2] + 380
    if not clear.free(x0, x1, y0, y1, Z9, C9, "boardroom"):
        return False
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    tw, td = 360.0, 130.0
    box("boardroom_table", cx - tw / 2, cx + tw / 2, cy - td / 2, cy + td / 2, Z9 + 72, Z9 + 78, mat("oak"),
        "boardroom")
    for sx in (-1, 1):
        box(f"boardroom_tableleg{sx:+d}", cx + sx * (tw / 2 - 40) - 6, cx + sx * (tw / 2 - 40) + 6, cy - td / 2 + 14,
            cy + td / 2 - 14, Z9, Z9 + 72, mat("black"), "boardroom")
    for k in range(5):
        chair(f"boardroom_chair_a{k}", cx - tw / 2 + 40 + k * (tw - 80) / 4, cy - td / 2 - 36, clear, face=(0.0, 1.0))
        chair(f"boardroom_chair_b{k}", cx - tw / 2 + 40 + k * (tw - 80) / 4, cy + td / 2 + 36, clear, face=(0.0, -1.0))
    chair("boardroom_chair_head_w", cx - tw / 2 - 36, cy, clear, face=(1.0, 0.0))
    chair("boardroom_chair_head_e", cx + tw / 2 + 36, cy, clear, face=(-1.0, 0.0))
    # a dark screen panel on the north wall
    box("boardroom_screen", cx - 90, cx + 90, y1 - 12, y1 - 6, Z9 + 90, Z9 + 180, mat("black"), "boardroom")


def meeting_rooms(clear):
    # the boardroom takes the south end of the zone; the two glass rooms sit side by side north of it, under the
    # aisle duct (they stop at ROOM_TOP, below it). The first pass stacked meet_1 on the boardroom.
    x0, _, y0, _ = ZONE_MEET
    boardroom(clear)
    meeting_room("meet_1", x0 + 20, x0 + 330, y0 + 440, y0 + 740, clear, door_side="x")
    meeting_room("meet_2", x0 + 370, x0 + 680, y0 + 440, y0 + 740, clear, door_side="x")


# ----------------------------------------------------------------------------- piece 4: round huddle space
def huddle(clear):
    """Round huddle space: a curved wall, whiteboards, a round table and stools."""
    cx, cy = ZONE_MEET[1] - 130, ZONE_MEET[3] - 150       # north-west of the meet zone
    r = 170.0
    arc("huddle_wall", cx, cy, r, 200.0, 340.0, 9, Z9, Z9 + 240.0, 10.0, mat("white"), "huddle")
    # whiteboards on the inside of the curve
    for k, a in enumerate((225.0, 280.0, 330.0)):
        tm = math.radians(a)
        wx, wy = cx + (r - 14) * math.cos(tm), cy + (r - 14) * math.sin(tm)
        rbox(f"huddle_board_{k}", wx, wy, Z9 + 150.0, 90.0, 6.0, 110.0, math.degrees(tm) + 90.0, mat("board"),
             "huddle")
    # round table + stools
    if clear.free(cx - 70, cx + 70, cy - 70, cy + 70, Z9, Z9 + 80.0, "huddle_table"):
        cyl("huddle_table", cx, cy, Z9 + 72, Z9 + 76, 66.0, mat("oak"), "huddle")
        cyl("huddle_table_post", cx, cy, Z9, Z9 + 72, 8.0, mat("black"), "huddle")
        for k in range(4):
            a = math.radians(90.0 * k)
            sx, sy = cx + 100 * math.cos(a), cy + 100 * math.sin(a)
            if clear.free(sx - 20, sx + 20, sy - 20, sy + 20, Z9, Z9 + 50.0, f"huddle_stool_{k}"):
                cyl(f"huddle_stool_{k}", sx, sy, Z9, Z9 + 45.0, 18.0, mat("fabric"), "huddle")


# ----------------------------------------------------------------------------- piece 5: curved meeting wall with oak fins
def curved_wall(clear):
    """A curved meeting wall with vertical oak fins, against the west edge of the desk zone."""
    cx, cy = ZONE_DESKS[0] + 40, (ZONE_DESKS[2] + ZONE_DESKS[3]) / 2
    r = 260.0
    arc("curve_wall", cx, cy, r, 110.0, 250.0, 11, Z9, Z9 + 260.0, 12.0, mat("white"), "curvewall")
    # oak fins standing proud of the curve
    for k in range(12):
        a = math.radians(112.0 + k * (250.0 - 112.0) / 11.0)
        fx, fy = cx + (r + 8) * math.cos(a), cy + (r + 8) * math.sin(a)
        rbox(f"curve_fin_{k:02d}", fx, fy, Z9 + 130.0, 8.0, 26.0, 250.0, math.degrees(a), mat("oak"), "curvewall")


# ----------------------------------------------------------------------------- piece 6: black steel mesh shelving wall with plants
def shelving_wall(clear):
    """A black steel mesh shelving wall, full of plants, along the north edge of the desk zone."""
    x0, x1 = ZONE_DESKS[0] + 60, ZONE_DESKS[0] + 620
    y = ZONE_DESKS[3] - 20
    if not clear.free(x0, x1, y - 20, y + 20, Z9, Z9 + 210.0, "shelving"):
        return False
    frame, steel = mat("frame"), mat("steel")
    # uprights and shelves (black steel), mesh infill suggested by thin verticals
    for k in range(5):
        ux = x0 + k * (x1 - x0) / 4.0
        box(f"shelving_upright_{k}", ux - 3, ux + 3, y - 16, y + 16, Z9, Z9 + 200.0, frame, "shelving")
    for level in range(4):
        z = Z9 + 30.0 + level * 55.0
        box(f"shelving_shelf_{level}", x0, x1, y - 18, y + 18, z, z + 4.0, steel, "shelving")
        for k in range(6):
            px = x0 + 30 + k * (x1 - x0 - 60) / 5.0
            if (k + level) % 2 == 0:
                planter(f"shelving_plant_{level}_{k}", px, y, clear, r=11.0, z0=z + 4.0)   # on this shelf
    # a few mesh verticals between the shelves
    for k in range(10):
        mx = x0 + 20 + k * (x1 - x0 - 40) / 9.0
        box(f"shelving_mesh_{k}", mx - 1, mx + 1, y - 1, y + 1, Z9 + 30.0, Z9 + 195.0, frame, "shelving")


# ----------------------------------------------------------------------------- run
def destroy_own():
    removed = 0
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith(PREFIX):
            try:
                eas.destroy_actor(a)
                removed += 1
            except Exception:  # noqa: BLE001
                log(f"could not destroy {a.get_actor_label()}")
    log(f"destroyed {removed} {PREFIX}* actors")


def run():
    log("floor9_fitout: floor 9 first-pass fit-out (prefix f9x_). Never saves; run with py \"Scripts/floor9_fitout.py\".")
    destroy_own()
    clear = Clearance()
    section("0 white finish on the fit-out walls", clad_walls)
    section("1 glass-front offices (-y wall)", lambda: offices(clear))
    section("2 open desk pods (middle)", lambda: desk_pods(clear))
    section("3 glass meeting rooms + boardroom", lambda: meeting_rooms(clear))
    section("4 round huddle space", lambda: huddle(clear))
    section("5 curved meeting wall with oak fins", lambda: curved_wall(clear))
    section("6 black steel mesh shelving wall", lambda: shelving_wall(clear))
    log("")
    log(f"created {len(made)} f9x_ actors this run")
    write_log()
    log("wrote " + os.path.splitext(__file__)[0] + ".txt")


run()