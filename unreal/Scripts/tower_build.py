"""Tower step 2: build the building under the main floor (Ryan, Dec 8: "We need to move the main floor up to the tenth
floor and build the building. The first floor will just be a hallway with locked doors to other offices (which will be
businesses that can advertise through this to eventually) and the elevator.").

Run tower_drop_ground.py first (it puts the ground 9 storeys down), then floor1_stairs_floor9.py, then this:
    py "Scripts/tower_build.py"
Safe to run again: it clears every tower_* actor first. Everything it makes is labelled tower_* and filed under Tower/.
No contract actor is touched or added: the main floor keeps floor_1 and its room_* names (contract/ caps floors at 5;
renumbering it is Kori's and Bridget's call).

Unreal cm. Storeys are 320 cm. Floor n's floor level is z -(10 - n) * 320: floor 10 (the main floor) at 0, floor 9 at
-320, floor 1 (the ground floor) at -2880, where the plaza is. Footprint as the main floor: slab x -1530..1530,
y -1380..1380, glass at x +-1494, y +-1344. Street side is -x.

Every floor 1 to 9 gets:
- a stone slab with a white ceiling under the slab above; holes for the stairwell (x -1475..-1170, y 142..322; not on
  floor 1, the bottom) and the elevator shaft (x -1060..-725, y -1344..-1147; floors 2 and up);
- the main floor's curtain wall (glass panes and frame mullions) copied down a storey at a time;
- the stair flights, shaft walls and lights copied from the floor 10 to 9 flights (floors 1 to 8), and the floor-9
  stair door copied with that floor's sign;
- the elevator front wall, doors and frame copied from the main floor, solid shaft side walls, and the floor-selector
  panel. The shaft's back is glass on the glass line (tower_elevator.py glazes it and makes the elevator rideable;
  run it after this).
Floors 2 to 9 are empty shells. The panel (and one beside the main floor's elevator) lights 1, 9 and 10; 2 to 8 stay dark.

Floor 1 is the business entry of a downtown tower (Ryan: "Wide hallway with a couple doors on each side. Maybe windows
as well. Think of a tower down town. Also needs a concierge."): a 4.5 m glass entrance with double doors under a canopy on
the street side, a vestibule with the concierge desk against a black feature wall, then an 8 m wide hall (y -400..400) to
the ocean-side glass. Two offices each side behind frosted-glass storefronts with black mullions; each has a locked black
door with a blank brushed-steel nameplate and a keypad with a red light, for outside businesses later. The elevator lobby
runs off the hall (x -1060..-725) to the elevator doors; the stair door opens off the hall too.
Stair doors carry a keypad on the stair side: green on floors 1 and 9 (open), red on 2 to 8 (locked), like the dark
elevator buttons. Floor 10 has no stair door; the flight opens straight onto it.
Look: whites, greys, blacks, glass and chrome only.
"""
import os

import unreal

STOREY = 320.0
SLAB = 35.0
FOLDER = "Tower"
T = "tower_"
CUBE, CYL, PLANE = "/Engine/BasicShapes/Cube", "/Engine/BasicShapes/Cylinder", "/Engine/BasicShapes/Plane"
STONE, PAINT, FRAME = "/Game/Materials/M_Floor_Stone", "/Game/Materials/M_Wall_Paint", "/Game/Materials/M_Frame"
CHROME, BLACK, WHITE = "/Game/Materials/CEO/M_CEO_Chrome", "/Game/Materials/Eli/M_Eli_MatteBlack", "/Game/Materials/CEO/M_Break_White"
GLASS = "/Game/Materials/M_Glass_Exterior"
STEEL = "/Game/Materials/Kitchen/M_Kitchen_Stainless"
SIGNS = "/Game/Signs"

X0, X1, Y0, Y1 = -1530.0, 1530.0, -1380.0, 1380.0      # slab
GX, GY = 1494.0, 1344.0                                 # glass line
STAIR_HOLE = (-1475.0, -1170.0, 142.0, 322.0)
SHAFT = (-1060.0, -725.0, -1344.0, -1147.0)
HALL_Y0, HALL_Y1 = -400.0, 400.0                        # hall; west of x -1060 it stops at the stairwell (y 128)
ENT_Y0, ENT_Y1 = -360.0, 90.0                           # entrance opening; the double doors are in its middle
FROSTED = "/Game/Materials/M_Glass_Frosted"
WALL_T = 12.0
CEIL = STOREY - SLAB                                    # ceiling height above a floor

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
L = []
touched = []
removed = set()


def zf(n):
    return -(10 - n) * STOREY


def tag(a, label, folder=FOLDER):
    a.set_actor_label(label)
    a.set_folder_path(folder)
    touched.append(a)
    return a


def box(label, x0, x1, y0, y1, z0, z1, mat, folder=FOLDER):
    a = ea.spawn_actor_from_object(unreal.load_asset(CUBE), unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    a.set_actor_scale3d(unreal.Vector((x1 - x0) / 100, (y1 - y0) / 100, (z1 - z0) / 100))
    a.static_mesh_component.set_material(0, mat)
    return tag(a, label, folder)


def plane(label, center, normal, xaxis, w, h, mat, folder=FOLDER):
    a = ea.spawn_actor_from_object(unreal.load_asset(PLANE), center, unreal.MathLibrary.make_rot_from_zx(normal, xaxis))
    a.set_actor_scale3d(unreal.Vector(w / 100, h / 100, 1.0))
    a.static_mesh_component.set_material(0, mat)
    return tag(a, label, folder)


def copy(a, label, dz, folder):
    b = ea.duplicate_actor(a, None, unreal.Vector(0, 0, dz))
    b.tags = [t for t in b.tags if str(t) not in ("elevator", "stairs", "floor_1")]   # the app finds the main floor's only
    return tag(b, label, folder)


def flat(name, rgb, rough, metal=0.0, glow=0.0):
    path = f"/Game/Materials/Tower/{name}"
    m = unreal.load_asset(path) or tools.create_asset(name, "/Game/Materials/Tower", unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -500, 0)
    c.set_editor_property("constant", unreal.LinearColor(*rgb, 1.0))
    mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    if glow:
        g = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -250, 200)
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -500, 250)
        k.set_editor_property("r", glow)
        mel.connect_material_expressions(c, "", g, "A")
        mel.connect_material_expressions(k, "", g, "B")
        mel.connect_material_property(g, "", MP.MP_EMISSIVE_COLOR)
    for val, prop, y in ((rough, MP.MP_ROUGHNESS, 400), (metal, MP.MP_METALLIC, 500)):
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -250, y)
        k.set_editor_property("r", val)
        mel.connect_material_property(k, "", prop)
    mel.recompile_material(m)
    unreal.EditorAssetLibrary.save_loaded_asset(m, False)
    return m


def tex_material(png, tname, mname, emissive_pow=None, emissive=0.06):
    t = unreal.AssetImportTask()
    project = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
    t.filename = os.path.join(project, "SourceArt", "Signs", png)
    t.destination_path, t.destination_name = SIGNS, tname
    t.automated, t.replace_existing, t.save = True, True, True
    tools.import_asset_tasks([t])
    tex = unreal.load_asset(f"{SIGNS}/{tname}")
    tex.set_editor_property("srgb", True)
    tex.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI)
    unreal.EditorAssetLibrary.save_loaded_asset(tex)
    m = unreal.load_asset(f"{SIGNS}/{mname}") or tools.create_asset(mname, SIGNS, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    s = mel.create_material_expression(m, unreal.MaterialExpressionTextureSample, -700, 0)
    s.set_editor_property("texture", tex)
    mel.connect_material_property(s, "RGB", MP.MP_BASE_COLOR)
    src = s
    if emissive_pow:      # only the brightest pixels (lit buttons) glow
        p = mel.create_material_expression(m, unreal.MaterialExpressionPower, -450, 250)
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 300)
        e.set_editor_property("r", emissive_pow)
        mel.connect_material_expressions(s, "RGB", p, "Base")
        mel.connect_material_expressions(e, "", p, "Exp")
        src = p
    k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -450, 400)
    k.set_editor_property("r", emissive)
    mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -250, 300)
    mel.connect_material_expressions(src, "RGB" if src is s else "", mul, "A")
    mel.connect_material_expressions(k, "", mul, "B")
    mel.connect_material_property(mul, "", MP.MP_EMISSIVE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -250, 550)
    r.set_editor_property("r", 0.4)
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mel.recompile_material(m)
    unreal.EditorAssetLibrary.save_loaded_asset(m, False)
    return m


def light(label, x, y, z, cd, radius, folder):
    lamp = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = lamp.point_light_component
    c.set_editor_property("intensity", cd)
    c.set_editor_property("attenuation_radius", radius)
    c.set_editor_property("light_color", unreal.Color(255, 244, 230, 255))
    return tag(lamp, label, folder)


def rect_minus(x0, x1, y0, y1, holes):
    """Split a rectangle into boxes that leave the (axis-aligned, non-overlapping) holes open."""
    xs = sorted({x0, x1} | {v for h in holes for v in (h[0], h[1]) if x0 < v < x1})
    out = []
    for a, b in zip(xs, xs[1:]):
        cut = sorted((h[2], h[3]) for h in holes if h[0] <= a and h[1] >= b)
        y = y0
        for c0, c1 in cut:
            if c0 > y:
                out.append((a, b, y, c0))
            y = max(y, c1)
        if y < y1:
            out.append((a, b, y, y1))
    return out


def wall_x(label, x0, x1, y0, y1, z0, doors, mat, folder, h=CEIL):
    """A wall running along x (thin in y) with door openings (centre x, width): 220 cm doors, wall to the ceiling."""
    xs, parts = x0, []
    for cx, w in sorted(doors):
        parts.append((xs, cx - w / 2))
        box(f"{label}_head_{int(cx)}", cx - w / 2, cx + w / 2, y0, y1, z0 + 220, z0 + h, mat, folder)
        xs = cx + w / 2
    parts.append((xs, x1))
    for i, (a, b) in enumerate(parts):
        if b - a > 1:
            box(f"{label}_{i}", a, b, y0, y1, z0, z0 + h, mat, folder)


# ------------------------------------------------------------------ the floors
def floors(m):
    for n in range(1, 10):
        z, f = zf(n), f"{FOLDER}/F{n}"
        holes = ([STAIR_HOLE] if n > 1 else []) + ([SHAFT] if n > 1 else [])
        for i, r in enumerate(rect_minus(X0, X1, Y0, Y1, holes)):
            # floor 1's top sits 8 mm proud of the plaza (the landscape is at -2880 under it too)
            box(f"{T}f{n}_slab_{i}", *r, z - SLAB, z + (0.8 if n == 1 else 0.0), m["stone"], f)
        # ceiling under the slab above (floor 10's floor_1 has the same stair hole; the shaft runs up to floor 10)
        for i, r in enumerate(rect_minus(-GX, GX, -GY, GY, [STAIR_HOLE, SHAFT])):
            box(f"{T}f{n}_ceiling_{i}", *r, z + CEIL - 1, z + CEIL, m["white"], f)


def facade(every):
    panes = [a for a in every if a.get_actor_label().startswith("wall_window")]
    n_made = 0
    for n in range(1, 10):
        dz, f = zf(n), f"{FOLDER}/F{n}/Facade"
        for a in panes:
            o, e = a.get_actor_bounds(False)
            west = o.x < -GX + 10
            if n == 1 and west and (o.y + e.y > ENT_Y0 - 5 and o.y - e.y < ENT_Y1 + 5):
                if e.y > 20:            # a pane or a rail across the doorway: rebuilt either side of it
                    entrance_glass(a, o, e)
                continue                # posts in the doorway go
            copy(a, f"{T}f{n}_{a.get_actor_label()}", dz, f)
            n_made += 1
    L.append(f"facade {n_made} pieces")


def entrance_glass(a, o, e):
    z, f = zf(1), f"{FOLDER}/F1/Lobby"
    gx0, gx1 = o.x - e.x, o.x + e.x
    mat = a.static_mesh_component.get_material(0)
    name = a.get_actor_label()
    if o.y - e.y < ENT_Y0 - 6:
        box(f"{T}f1_entry_{name}_s", gx0, gx1, o.y - e.y, ENT_Y0 - 6, z + o.z - e.z, z + o.z + e.z, mat, f)
    if o.y + e.y > ENT_Y1 + 6:
        box(f"{T}f1_entry_{name}_n", gx0, gx1, ENT_Y1 + 6, o.y + e.y, z + o.z - e.z, z + o.z + e.z, mat, f)


def entrance(m):
    z, f = zf(1), f"{FOLDER}/F1/Lobby"
    x0, x1 = -GX - 3, -GX + 3
    mid = (ENT_Y0 + ENT_Y1) / 2
    d0, d1 = mid - 112, mid + 112
    for y in (ENT_Y0, d0, d1, ENT_Y1):
        box(f"{T}f1_entry_post_{int(y)}", x0 - 2, x1 + 2, y - 3, y + 3, z, z + STOREY, m["chrome"], f)
    box(f"{T}f1_entry_head", x0 - 2, x1 + 2, ENT_Y0, ENT_Y1, z + 240, z + 246, m["chrome"], f)
    box(f"{T}f1_entry_transom", x0, x1, ENT_Y0 + 3, ENT_Y1 - 3, z + 246, z + STOREY, m["glass"], f)
    box(f"{T}f1_entry_side_s", x0, x1, ENT_Y0 + 3, d0 - 3, z, z + 240, m["glass"], f)
    box(f"{T}f1_entry_side_n", x0, x1, d1 + 3, ENT_Y1 - 3, z, z + 240, m["glass"], f)
    for side, (a, b) in (("s", (d0 + 3, mid - 1)), ("n", (mid + 1, d1 - 3))):
        box(f"{T}f1_entry_door_{side}", x0 + 1, x1 - 1, a, b, z + 1, z + 240, m["glass"], f)
        box(f"{T}f1_entry_door_{side}_rail_b", x0, x1, a, b, z + 1, z + 12, m["chrome"], f)
        hy = mid - 10 if side == "s" else mid + 10
        for xi, xx in (("in", x1 + 6), ("out", x0 - 6)):
            box(f"{T}f1_entry_pull_{side}_{xi}", xx - 1.5, xx + 1.5, hy - 1.5, hy + 1.5, z + 60, z + 200, m["chrome"], f)
    box(f"{T}f1_canopy", -1790, -GX + 4, ENT_Y0 - 100, ENT_Y1 + 100, z + 300, z + 312, m["white"], f)
    box(f"{T}f1_canopy_edge", -1794, -1786, ENT_Y0 - 100, ENT_Y1 + 100, z + 296, z + 312, m["chrome"], f)
    box(f"{T}f1_mat", -GX + 6, -GX + 206, d0, d1, z, z + 0.6, m["black"], f)


# ------------------------------------------------------------------ stairs and elevator
def stairs(every, m):
    by = {a.get_actor_label(): a for a in every}
    skip = ("stairs_down_floor", "stairs_down_ceiling", "stairs_down_wall_w")   # the slabs and ceilings cover these
    flights = [a for a in every if a.get_actor_label().startswith("stairs_down_") and a.get_actor_label() not in skip]
    door = [a for a in every if a.get_actor_label().startswith("stairs_f9_")]
    if not flights or not door:
        raise RuntimeError("run floor1_stairs_floor9.py first: no stairs_down_* / stairs_f9_* actors")
    for n in range(1, 9):
        dz, f = zf(n) - zf(9), f"{FOLDER}/F{n}/Stairs"
        for a in flights:
            copy(a, f"{T}f{n}_{a.get_actor_label()}", dz, f)
        sign = m["signs"][n]
        for a in door:
            b = copy(a, f"{T}f{n}_{a.get_actor_label().replace('stairs_f9_', 'stairdoor_')}", dz, f)
            if a.get_actor_label() == "stairs_f9_sign":
                b.static_mesh_component.set_material(0, sign)
    for n in range(1, 10):     # the lock is on the stair side, by the door's latch edge
        z, f = zf(n), f"{FOLDER}/F{n}/Stairs"
        box(f"{T}f{n}_stair_keypad", -1076.6, -1075.0, 288.0, 298.0, z + 115, z + 129, m["black"], f)
        box(f"{T}f{n}_stair_keypad_led", -1077.0, -1076.6, 292.0, 294.0, z + 125.5, z + 127, m["green" if n in (1, 9) else "red"], f)
    L.append(f"stairs: {len(flights)} flight pieces and {len(door)} door pieces a floor, floors 1-8; keypads 1-9")


def elevator(every, m):
    names = ("elevator", "elevator_door_a", "elevator_door_b", "elevator_door_frame", "wall_solid_0")
    src = {a.get_actor_label(): a for a in every if a.get_actor_label() in names}
    missing = [n for n in names if n not in src]
    if missing:
        raise RuntimeError(f"main-floor elevator pieces missing: {missing}")
    sx0, sx1, sy0, sy1 = SHAFT
    for n in range(1, 10):
        z, f = zf(n), f"{FOLDER}/F{n}/Elevator"
        for k, a in src.items():
            copy(a, f"{T}f{n}_{'shaft_e' if k == 'wall_solid_0' else k}", z, f)
        box(f"{T}f{n}_shaft_w", sx0 - WALL_T, sx0, sy0, sy1, z, z + STOREY - SLAB, m["paint"], f)
    for n in list(range(1, 10)) + [10]:
        z, f = zf(n), (f"{FOLDER}/F{n}/Elevator" if n < 10 else f"{FOLDER}/F10")
        plane(f"{T}f{n}_elevator_panel", unreal.Vector(-776.0, -1121.6, z + 128), unreal.Vector(0, 1, 0),
              unreal.Vector(1, 0, 0), 18.0, 40.5, m["panel"], f)
        box(f"{T}f{n}_elevator_panel_trim", -786.0, -766.0, -1122.0, -1121.8, z + 106.5, z + 149.5, m["chrome"], f)
    L.append("elevator: front, doors, frame and shaft side walls on floors 1-9; panels on 1-10 (lit 1, 9, 10)")


# ------------------------------------------------------------------ the lobby (floor 1)
OFFICES_N = [(-500.0,), (870.0,)]       # door centre x; the partition between them is at x 250
OFFICES_S = [(0.0,), (950.0,)]          # partition at x 390


def office_door(name, cx, wall_y, facing, m, f):
    """A locked office door in a storefront: matte-black leaf, chrome lever, and on the black pier beside it a blank
    brushed-steel nameplate and a keypad with a red light. facing is +1 if the hall is on the +y side of the wall."""
    z = zf(1)
    face = wall_y + facing * WALL_T / 2
    box(f"{T}f1_{name}_door", cx - 49, cx + 49, face - facing * 8 - 2.5, face - facing * 8 + 2.5, z + 1, z + 219, m["black"], f)
    for k, (a, b, h0, h1) in {"l": (cx - 52, cx - 49, 0, 222), "r": (cx + 49, cx + 52, 0, 222), "h": (cx - 52, cx + 52, 219, 222)}.items():
        box(f"{T}f1_{name}_jamb_{k}", a, b, *sorted((face, face - facing * WALL_T)), z + h0, z + h1, m["chrome"], f)
    ly = face - facing * 5.5
    box(f"{T}f1_{name}_lever", cx + 26, cx + 42, *sorted((ly, ly + facing * 5)), z + 104, z + 107, m["chrome"], f)
    box(f"{T}f1_{name}_rose", cx + 38, cx + 44, *sorted((ly, ly + facing * 1)), z + 100, z + 111, m["chrome"], f)
    box(f"{T}f1_{name}_nameplate", cx + 64, cx + 98, *sorted((face, face + facing * 0.8)), z + 150, z + 162, m["steel"], f)
    box(f"{T}f1_{name}_keypad", cx + 76, cx + 86, *sorted((face, face + facing * 1.6)), z + 115, z + 129, m["steel"], f)
    box(f"{T}f1_{name}_keypad_led", cx + 80, cx + 82, *sorted((face, face + facing * 2.0)), z + 125.5, z + 127, m["red"], f)


def storefront(label, x0, x1, y0, y1, doors, facing, m, f):
    """A frosted-glass office front along x: black mullions at most 150 cm apart, a black kick, a white bulkhead from 260 cm
    to the ceiling, and for each door (centre x) a 104 cm opening with a 58 cm black pier on its latch side."""
    z = zf(1)
    box(f"{label}_bulkhead", x0, x1, y0, y1, z + 260, z + CEIL, m["white"], f)
    cuts = sorted((cx - 52, cx + 110) for cx in doors)
    spans, xs = [], x0
    for a, b in cuts:
        spans.append((xs, a))
        box(f"{label}_head_{int(a)}", a, a + 104, y0, y1, z + 222, z + 260, m["black"], f)
        box(f"{label}_pier_{int(a)}", a + 104, b, y0, y1, z, z + 260, m["black"], f)
        xs = b
    spans.append((xs, x1))
    for i, (a, b) in enumerate(spans):
        if b - a < 1:
            continue
        box(f"{label}_glass_{i}", a, b, y0 + 4, y1 - 4, z + 10, z + 260, m["frosted"], f)
        box(f"{label}_kick_{i}", a, b, y0, y1, z, z + 10, m["black"], f)
        k = max(1, int((b - a) // 150) + 1)
        for j in range(k + 1):
            x = a + (b - a) * j / k
            box(f"{label}_mullion_{i}_{j}", max(a, x - 3), min(b, x + 3), y0, y1, z, z + 260, m["black"], f)
    for i, cx in enumerate(doors):
        office_door(f"{label[len(T) + 3:]}_door{i + 1}", cx, (y0 + y1) / 2, facing, m, f)


def mesh_like(label_part):
    """The static mesh of the first main-floor actor whose label contains label_part (Katrina's furniture)."""
    for a in ea.get_all_level_actors():
        if label_part in a.get_actor_label() and isinstance(a, unreal.StaticMeshActor) and not a.get_actor_label().startswith(T):
            return a
    return None


def place_like(src, label, x, y, z, yaw, f):
    b = ea.spawn_actor_from_object(src.static_mesh_component.static_mesh, unreal.Vector(x, y, z), unreal.Rotator(0.0, 0.0, yaw))
    b.set_actor_scale3d(src.get_actor_scale3d())
    for i, mat in enumerate(src.static_mesh_component.get_materials()):
        b.static_mesh_component.set_material(i, mat)
    return tag(b, label, f)


def concierge(m):
    z, f = zf(1), f"{FOLDER}/F1/Concierge"
    # black feature wall behind the desk (the back-of-house room behind it has no door to the lobby)
    box(f"{T}f1_concierge_wall", -GX, SHAFT[0] - WALL_T, HALL_Y0 - WALL_T, HALL_Y0, z, z + CEIL, m["black"], f)
    box(f"{T}f1_concierge_reveal", -GX, SHAFT[0] - WALL_T, HALL_Y0, HALL_Y0 + 0.6, z + 228, z + 232, m["chrome"], f)
    # desk: white body, black stone top, chrome kick, facing the entrance and the hall (+y)
    box(f"{T}f1_concierge_desk", -1340, -1100, -300, -236, z + 8, z + 104, m["white"], f)
    box(f"{T}f1_concierge_desk_kick", -1334, -1106, -294, -242, z, z + 8, m["chrome"], f)
    box(f"{T}f1_concierge_desk_top", -1350, -1090, -306, -226, z + 104, z + 108, m["black"], f)
    box(f"{T}f1_concierge_desk_rail", -1350, -1090, -227, -226, z + 98, z + 104, m["chrome"], f)
    made = []
    chair, mon, plant = mesh_like("kt.furn.chair.task"), mesh_like("kt.furn.monitor.office"), mesh_like("kt.furn.planter.floor")
    if chair:
        made.append(place_like(chair, f"{T}f1_concierge_chair", -1220, -345, z, 90.0, f))
    if mon:
        made.append(place_like(mon, f"{T}f1_concierge_monitor", -1220, -285, z + 108, 90.0, f))
    if plant:
        for i, (x, y) in enumerate([(-1440, -330), (-1440, 60)]):
            made.append(place_like(plant, f"{T}f1_lobby_planter_{i}", x, y, z, 0.0, f))
    L.append(f"concierge desk; props {[a.get_actor_label() for a in made]}; no concierge figure yet (no person asset)")


def lobby(m):
    z, f = zf(1), f"{FOLDER}/F1/Lobby"
    sx0, sx1, _, _ = SHAFT
    storefront(f"{T}f1_front_n", -1060.0, GX, HALL_Y1, HALL_Y1 + WALL_T, [d[0] for d in OFFICES_N], -1, m, f)
    storefront(f"{T}f1_front_s", sx1 + WALL_T, GX, HALL_Y0 - WALL_T, HALL_Y0, [d[0] for d in OFFICES_S], 1, m, f)
    box(f"{T}f1_lobby_w", sx0 - WALL_T, sx0, -1147.0, HALL_Y0, z, z + CEIL, m["white"], f)      # elevator lobby sides
    box(f"{T}f1_lobby_e", sx1, sx1 + WALL_T, -1147.0, HALL_Y0, z, z + CEIL, m["white"], f)
    box(f"{T}f1_part_n", 250 - WALL_T / 2, 250 + WALL_T / 2, HALL_Y1 + WALL_T, GY, z, z + CEIL, m["white"], f)
    box(f"{T}f1_part_s", 390 - WALL_T / 2, 390 + WALL_T / 2, -GY, HALL_Y0 - WALL_T, z, z + CEIL, m["white"], f)
    box(f"{T}f1_part_n_w", -1500.0, -1060.0, 338.0, 352.0, z, z + CEIL, m["white"], f)          # behind the stairwell
    box(f"{T}f1_stair_return", -1060.0 - WALL_T, -1060.0, 338.0, HALL_Y1, z, z + CEIL, m["white"], f)
    concierge(m)
    # downlights: a glowing disc on the ceiling and a light under each
    pts = [(x, y) for x in (-1380.0, -1180.0) for y in (-180.0, -20.0)] + \
          [(x, y) for x in range(-950, 1450, 300) for y in (-200.0, 200.0)] + \
          [((sx0 + sx1) / 2, y) for y in (-620.0, -880.0, -1060.0)]
    for i, (x, y) in enumerate(pts):
        cyl = ea.spawn_actor_from_object(unreal.load_asset(CYL), unreal.Vector(x, y, z + CEIL - 1.5))
        cyl.set_actor_scale3d(unreal.Vector(0.16, 0.16, 0.02))
        cyl.static_mesh_component.set_material(0, m["glow"])
        tag(cyl, f"{T}f1_downlight_{i}", f)
        light(f"{T}f1_light_{i}", x, y, z + CEIL - 40, 16.0, 600.0, f)
    L.append(f"lobby: {len(OFFICES_N) + len(OFFICES_S)} locked offices behind storefronts, {len(pts)} downlights")


# ------------------------------------------------------------------ run
def materials():
    ld = unreal.load_asset
    m = {"stone": ld(STONE), "paint": ld(PAINT), "frame": ld(FRAME), "chrome": ld(CHROME), "black": ld(BLACK),
         "white": ld(WHITE), "glass": ld(GLASS), "steel": ld(STEEL)}
    missing = [k for k, v in m.items() if v is None]
    if missing:
        raise RuntimeError(f"materials missing: {missing}")
    m["red"] = flat("M_Tower_LED_Red", (0.9, 0.02, 0.02), 0.3, glow=30.0)
    m["green"] = flat("M_Tower_LED_Green", (0.05, 0.9, 0.2), 0.3, glow=30.0)
    m["frosted"] = unreal.load_asset(FROSTED)
    m["glow"] = flat("M_Tower_Downlight", (1.0, 0.97, 0.92), 0.5, glow=12.0)
    m["panel"] = tex_material("elevator_panel.png", "T_Elevator_Panel", "M_Elevator_Panel", emissive_pow=6.0, emissive=4.0)
    m["signs"] = {n: tex_material(f"floor{n}.png", f"T_Sign_F{n}", f"M_Sign_F{n}") for n in range(1, 9)}
    return m


def save():
    pkgs, seen = [], set()
    for a in touched:
        n = a.get_outermost().get_name()
        if n not in seen:
            seen.add(n)
            pkgs.append(a.get_outermost())
    skipped = []
    for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
        n = p.get_name()
        if n in seen:
            continue
        if n in removed or n == "/Game/Maps/Floor1":
            pkgs.append(p)
        else:
            skipped.append(n)
    ok = unreal.EditorLoadingAndSavingUtils.save_packages(pkgs, True)
    L.append(f"saved {len(pkgs)}: {ok}" + (f" | NOT saved (not ours): {len(skipped)}" if skipped else ""))


def run():
    land = next(a for a in ea.get_all_level_actors() if isinstance(a, unreal.Landscape))
    if land.get_actor_location().z > -1000:
        raise RuntimeError("run tower_drop_ground.py first: the ground is still at the main floor")
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(T)]
    for a in gone:
        removed.add(a.get_outermost().get_name())
        ea.destroy_actor(a)
    if gone:
        L.append(f"cleared {len(gone)}")
    m = materials()
    every = ea.get_all_level_actors()
    floors(m)
    facade(every)
    entrance(m)
    stairs(every, m)
    elevator(every, m)
    lobby(m)
    L.append(f"made {len(touched)} actors")
    save()


try:
    run()
except Exception as e:   # noqa: BLE001 - report into the log the MCP reads
    import traceback
    L.append(f"FAILED: {e} {traceback.format_exc()[-600:]}")
unreal.log("MCPTOWER " + " | ".join(L))
