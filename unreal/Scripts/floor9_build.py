"""Floor 9: a startup floor (Ryan, Dec 8: "build out floor 9 ... a startup feel: part of the floor an open desk area,
some offices along one wall like floor 10, a little code shop (read as a small coffee bar, or a coding nook if that fits
better), and restrooms ... keep his palette: whites, greys, glass, metal, dark grays and blacks, no browns, and
real-looking props").

Run after tower_build.py and tower_elevator.py (it builds inside their floor-9 shell):
    set F9_FBX_DIR=<folder with the SM_f9_*.fbx from blender/bridget/floor9_props_build.py>   (only to (re)import them)
    py "Scripts/floor9_build.py"
Safe to run again: it clears every f9_* actor first. Everything is labelled f9_* and filed under Floor9/. No contract
actor is touched or added (no office_/room_/light_/person_/floor_ names). tower_build.py clears only tower_* actors, so
re-running it leaves this floor alone.

Floor 9 is at z -320 (ceiling 285 above it). Plan (street side is -x, the elevator is in the south-west corner):
- Restrooms: two all-gender restrooms in the west strip north of the stairwell (x -1470..-1060, y 338..1318), behind
  white walls that hide the curtain glass. Each has two toilet stalls with dark-grey partitions along the outer wall, a
  white floating vanity with two vessel basins under a full-width mirror, a grey tile floor, a white tiled back wall, and a propped-open black
  door off the corridor with a RESTROOM plate beside it.
- Offices: five glass offices along the north wall (x -900..1494, front at y 960), glazed like floor 10's partitions
  (clear glass, a frosted band, aluminium-grey frames); each has floor 10's desk, task chair, monitor, two guest chairs,
  shelf, bin and a planter.
- Open desks: eight benching pods of four (desks facing in pairs across a dark screen), task chairs and monitors.
- Code shop: a coffee bar on the south glass east of the elevator: a black back counter with an espresso machine, two
  grinders, cups and a fridge; a black bar with a white top and eight stools (laptops on it: it doubles as a coding
  nook); dome pendants; the "{ code shop }" sign hung above; two cafe tables.
- Lounge: floor 10's sofa and armchairs on a grey rug in the south-east corner.
- Light: ceiling downlights over the open floor, one per office, two per restroom, warm pendants over the bar.
"""
import os

import unreal

Z = -320.0
CEIL = 285.0
FOLDER = "Floor9"
P = "f9_"
CUBE, CYL, PLANE = "/Engine/BasicShapes/Cube", "/Engine/BasicShapes/Cylinder", "/Engine/BasicShapes/Plane"
PROPS = "/Game/FurnitureHQ/bsl_floor9"
MATS = "/Game/Materials/Floor9"
SIGNS = "/Game/Signs"
GX, GY = 1494.0, 1344.0
WALL_T = 12.0

# restrooms (west strip; the stairwell's north wall is at y 322..338)
RW, RE = -1470.0, -1060.0          # interior west face (a wall hides the glass) / east wall's corridor face
RS, RN = 338.0, 1318.0             # south (stairwell wall) / interior north face
RDIV = 835.0                       # divider's south face (12 thick)
# offices along the north wall
OX0, OFRONT = -900.0, 960.0
OW = (GX - OX0) / 5
# open desks: pod centres
PODS_X = (-480.0, 90.0, 660.0, 1230.0)
PODS_Y = (-330.0, 330.0)

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
L = []
touched = []
removed = set()


# ------------------------------------------------------------------ helpers
def tag(a, label, folder):
    a.set_actor_label(label)
    a.set_folder_path(f"{FOLDER}/{folder}")
    a.tags = []
    touched.append(a)
    return a


def box(label, x0, x1, y0, y1, z0, z1, mat, folder):
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    a = ea.spawn_actor_from_object(unreal.load_asset(CUBE), unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, Z + (z0 + z1) / 2))
    a.set_actor_scale3d(unreal.Vector((x1 - x0) / 100, (y1 - y0) / 100, (z1 - z0) / 100))
    a.static_mesh_component.set_material(0, mat)
    return tag(a, P + label, folder)


def cyl(label, x, y, z0, z1, r, mat, folder):
    a = ea.spawn_actor_from_object(unreal.load_asset(CYL), unreal.Vector(x, y, Z + (z0 + z1) / 2))
    a.set_actor_scale3d(unreal.Vector(r / 50, r / 50, (z1 - z0) / 100))
    a.static_mesh_component.set_material(0, mat)
    return tag(a, P + label, folder)


def plane(label, center, normal, xaxis, w, h, mat, folder):
    a = ea.spawn_actor_from_object(unreal.load_asset(PLANE), center, unreal.MathLibrary.make_rot_from_zx(normal, xaxis))
    a.set_actor_scale3d(unreal.Vector(w / 100, h / 100, 1.0))
    a.static_mesh_component.set_material(0, mat)
    return tag(a, P + label, folder)


def light(label, x, y, z, cd, radius, folder, color=(255, 244, 230)):
    lamp = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, Z + z))
    c = lamp.point_light_component
    c.set_editor_property("intensity", cd)
    c.set_editor_property("attenuation_radius", radius)
    c.set_editor_property("light_color", unreal.Color(*color, 255))
    return tag(lamp, P + label, folder)


def downlight(label, x, y, m, folder, cd=12.0, radius=650.0):
    a = ea.spawn_actor_from_object(unreal.load_asset(CYL), unreal.Vector(x, y, Z + CEIL - 1.5))
    a.set_actor_scale3d(unreal.Vector(0.16, 0.16, 0.02))
    a.static_mesh_component.set_material(0, m["glow"])
    tag(a, f"{P}{label}_disc", folder)
    light(label, x, y, CEIL - 40, cd, radius, folder)


def bottom_to(a, z):
    """Move an actor up or down so the bottom of its bounds sits at floor-relative height z."""
    o, e = a.get_actor_bounds(False)
    p = a.get_actor_location()
    a.set_actor_location(unreal.Vector(p.x, p.y, p.z + (Z + z) - (o.z - e.z)), False, False)
    return a


def top_of(a):
    o, e = a.get_actor_bounds(False)
    return o.z + e.z - Z


# furniture from floor 10 (Katrina's FurnitureHQ pieces, Modern finishes) and the kitchen. Their fronts face local +y.
SRC = {"desk": "furn_004_kt.furn.desk.standard", "chair": "furn_005_kt.furn.chair.task",
       "monitor": "furn_006_kt.furn.monitor.office", "guest": "furn_008_kt.furn.chair.guest",
       "shelf": "furn_000_kt.furn.shelf.builtin", "sofa": "furn_290_kt.furn.sofa.lounge",
       "armchair": "furn_303_kt.furn.armchair.lounge", "side": "furn_182_kt.furn.table.side",
       "bin": "furn_181_kt.furn.bin.waste", "fridge": "kitchen_fridge", "ktable": "kitchen_table",
       "kchair": "kitchen_chair_2", "laptop": "tayo_laptop"}
src = {}


def find_sources():
    by = {a.get_actor_label(): a for a in ea.get_all_level_actors()}
    for k, label in SRC.items():
        src[k] = by.get(label)
    src["planter"] = next((a for a in by.values() if "kt.furn.planter.floor" in a.get_actor_label()
                           and isinstance(a, unreal.StaticMeshActor) and not a.get_actor_label().startswith(("tower_", P))), None)
    missing = [k for k, v in src.items() if v is None]
    if missing:
        raise RuntimeError(f"floor-10 furniture missing: {missing}")


def put(kind, label, x, y, yaw, folder, z=0.0):
    """A copy of a floor-10 piece at (x, y), floor-relative height z, turned to yaw. Static meshes are respawned with
    their materials; anything else is duplicated."""
    s = src[kind]
    if isinstance(s, unreal.StaticMeshActor):
        b = ea.spawn_actor_from_object(s.static_mesh_component.static_mesh, unreal.Vector(x, y, Z + z), unreal.Rotator(0.0, 0.0, yaw))
        b.set_actor_scale3d(s.get_actor_scale3d())
        for i, mat in enumerate(s.static_mesh_component.get_materials()):
            b.static_mesh_component.set_material(i, mat)
    else:
        b = ea.duplicate_actor(s, None, unreal.Vector(0, 0, 0))
        b.set_actor_location(unreal.Vector(x, y, Z + z), False, False)
        b.set_actor_rotation(unreal.Rotator(0.0, 0.0, yaw), False)
    return tag(b, P + label, folder)


def prop(name, label, x, y, yaw, folder, z=0.0):
    """One of the SM_f9_* props (front faces +x at yaw 0)."""
    b = ea.spawn_actor_from_object(unreal.load_asset(f"{PROPS}/{name}"), unreal.Vector(x, y, Z + z), unreal.Rotator(0.0, 0.0, yaw))
    return tag(b, P + label, folder)


# ------------------------------------------------------------------ materials and meshes
def flat(name, rgb, rough, metal=0.0, glow=0.0):
    path = f"{MATS}/{name}"
    m = unreal.load_asset(path) or tools.create_asset(name, MATS, unreal.Material, unreal.MaterialFactoryNew())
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
    for val, prop_, y in ((rough, MP.MP_ROUGHNESS, 400), (metal, MP.MP_METALLIC, 500)):
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -250, y)
        k.set_editor_property("r", val)
        mel.connect_material_property(k, "", prop_)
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
    src_ = s
    if emissive_pow:      # only the brightest pixels (the lettering) glow
        p = mel.create_material_expression(m, unreal.MaterialExpressionPower, -450, 250)
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 300)
        e.set_editor_property("r", emissive_pow)
        mel.connect_material_expressions(s, "RGB", p, "Base")
        mel.connect_material_expressions(e, "", p, "Exp")
        src_ = p
    k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -450, 400)
    k.set_editor_property("r", emissive)
    mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -250, 300)
    mel.connect_material_expressions(src_, "RGB" if src_ is s else "", mul, "A")
    mel.connect_material_expressions(k, "", mul, "B")
    mel.connect_material_property(mul, "", MP.MP_EMISSIVE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -250, 550)
    r.set_editor_property("r", 0.4)
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mel.recompile_material(m)
    unreal.EditorAssetLibrary.save_loaded_asset(m, False)
    return m


def materials():
    ld = unreal.load_asset
    m = {"stone": ld("/Game/Materials/M_Floor_Stone"), "paint": ld("/Game/Materials/M_Wall_Paint"),
         "frame": ld("/Game/Materials/M_Frame"), "glass": ld("/Game/Materials/M_Glass"),
         "frosted": ld("/Game/Materials/M_Glass_Frosted"), "chrome": ld("/Game/Materials/CEO/M_CEO_Chrome"),
         "black": ld("/Game/Materials/Eli/M_Eli_MatteBlack"), "white": ld("/Game/Materials/CEO/M_Break_White"),
         "steel": ld("/Game/Materials/Kitchen/M_Kitchen_Stainless"), "glow": ld("/Game/Materials/Tower/M_Tower_Downlight")}
    missing = [k for k, v in m.items() if v is None]
    if missing:
        raise RuntimeError(f"materials missing: {missing}")
    # a neutral black: the project's matte black (Eli's) has a warm cast that reads brown in direct sun
    m["black"] = flat("M_F9_Black", (0.018, 0.018, 0.019), 0.5)
    m["porcelain"] = flat("M_F9_Porcelain", (0.88, 0.88, 0.86), 0.1)
    m["tile"] = flat("M_F9_Tile_Grey", (0.11, 0.11, 0.115), 0.3)
    m["tile_white"] = flat("M_F9_Tile_White", (0.82, 0.82, 0.8), 0.15)
    m["partition"] = flat("M_F9_Partition", (0.035, 0.035, 0.038), 0.4)
    m["rug"] = flat("M_F9_Rug", (0.15, 0.15, 0.16), 0.95)
    m["mirror"] = flat("M_F9_Mirror", (0.62, 0.63, 0.65), 0.06, metal=0.6)
    m["glasses"] = flat("M_F9_DarkGlass", (0.1, 0.1, 0.11), 0.05)
    m["pendant_glow"] = flat("M_F9_PendantGlow", (1.0, 0.92, 0.8), 0.5, glow=10.0)
    m["restroom"] = tex_material("restroom.png", "T_Sign_Restroom", "M_Sign_Restroom")
    m["codeshop"] = tex_material("codeshop.png", "T_Sign_CodeShop", "M_Sign_CodeShop", emissive_pow=4.0, emissive=3.0)
    return m


PROP_NAMES = ("SM_f9_toilet", "SM_f9_basin", "SM_f9_espresso", "SM_f9_grinder", "SM_f9_stool", "SM_f9_pendant")


def meshes(m):
    """Import the props (when F9_FBX_DIR is set) and give each material slot, by name, a project material."""
    slot = {"porcelain": m["porcelain"], "chrome": m["chrome"], "steel": m["steel"], "black": m["black"],
            "glass": m["glasses"], "glow": m["pendant_glow"]}
    d = os.environ.get("F9_FBX_DIR")
    out = []
    for name in PROP_NAMES:
        if d:
            t = unreal.AssetImportTask()
            t.filename, t.destination_path, t.destination_name = os.path.join(d, name + ".fbx"), PROPS, name
            t.automated, t.replace_existing, t.save = True, True, False
            o = unreal.FbxImportUI()
            o.import_materials = o.import_textures = False
            o.static_mesh_import_data.combine_meshes = True
            o.static_mesh_import_data.auto_generate_collision = True
            t.options = o
            tools.import_asset_tasks([t])
        sm = unreal.load_asset(f"{PROPS}/{name}")
        if sm is None:
            raise RuntimeError(f"{PROPS}/{name} is missing: run with F9_FBX_DIR set")
        names = []
        for i, sm_mat in enumerate(sm.static_materials):
            n = str(sm_mat.material_slot_name).lower()
            key = next((k for k in slot if n.startswith(k)), None)
            if key is None:
                raise RuntimeError(f"{name}: no material for slot {n}")
            sm.set_material(i, slot[key])
            names.append(n)
        unreal.EditorAssetLibrary.save_loaded_asset(sm, False)
        b = sm.get_bounding_box()
        out.append(f"{name} {names} {b.max.x - b.min.x:.0f}x{b.max.y - b.min.y:.0f}x{b.max.z - b.min.z:.0f}")
    L.append("props: " + "; ".join(out))


# ------------------------------------------------------------------ restrooms
def wall_y(label, x0, x1, y0, y1, doors, mat, folder):
    """A wall running along y (thin in x) with door openings (centre y, width) 220 high, up to the ceiling."""
    ys, parts = y0, []
    for cy, w in sorted(doors):
        parts.append((ys, cy - w / 2))
        box(f"{label}_head_{int(cy)}", x0, x1, cy - w / 2, cy + w / 2, 220, CEIL, mat, folder)
        ys = cy + w / 2
    parts.append((ys, y1))
    for i, (a, b) in enumerate(parts):
        if b - a > 1:
            box(f"{label}_{i}", x0, x1, a, b, 0, CEIL, mat, folder)


def stall(label, y0, y1, m, folder, door_open=False):
    """A toilet stall against the outer wall: dark partition on its far side, a front with a door, the toilet."""
    fx = RW + 170                    # front line
    box(f"{label}_front_l", fx, fx + 2.5, y0, y0 + 15, 15, 200, m["partition"], folder)
    box(f"{label}_front_r", fx, fx + 2.5, y1 - 15, y1, 15, 200, m["partition"], folder)
    if door_open:                    # swung in against the partition, hinged on the y0 pilaster
        box(f"{label}_door", fx - 72, fx - 1, y0 + 16, y0 + 18.5, 15, 200, m["partition"], folder)
        box(f"{label}_latch", fx - 66, fx - 60, y0 + 18.5, y0 + 20, 104, 110, m["chrome"], folder)
    else:
        box(f"{label}_door", fx - 1, fx + 1.5, y0 + 16, y1 - 16, 15, 200, m["partition"], folder)
        box(f"{label}_latch", fx + 2.5, fx + 4, (y0 + y1) / 2 + 22, (y0 + y1) / 2 + 30, 104, 110, m["chrome"], folder)
    box(f"{label}_rail", fx, fx + 2.5, y0, y1, 200, 204, m["chrome"], folder)
    for ty in (y0, y1):
        box(f"{label}_foot_{int(ty)}", fx, fx + 3, ty - 2, ty + 2, 0, 15, m["chrome"], folder)
    prop("SM_f9_toilet", f"{label}_toilet", RW, (y0 + y1) / 2, 0.0, folder)
    downlight(f"{label}_light", RW + 95, (y0 + y1) / 2, m, folder, cd=7.0, radius=260.0)
    box(f"{label}_paper", RW + 75, RW + 90, y1 - 4.5, y1 - 1.25, 68, 80, m["chrome"], folder)


def restroom(name, y0, y1, door_y, vanity_side, m):
    """vanity_side: +1 if the vanity is on the room's +y wall."""
    f = f"Restrooms/{name}"
    box(f"{name}_floor", RW, RE - WALL_T, y0, y1, 0, 0.6, m["tile"], f)
    box(f"{name}_tilewall", RW, RW + 1, y0, y1, 0.6, CEIL, m["tile_white"], f)
    # two stalls at the far end from the vanity, one partition between them and one closing them off
    s0 = y0 if vanity_side > 0 else y1 - 210
    for i in range(2):
        stall(f"{name}_stall{i + 1}", s0 + 105 * i, s0 + 105 * (i + 1), m, f, door_open=(i == (1 if vanity_side > 0 else 0)))
    edge = s0 + 210 if vanity_side > 0 else s0
    for k, py in enumerate((s0 + 105, edge)):
        box(f"{name}_partition{k}", RW + 1, RW + 170, py - 1.25, py + 1.25, 15, 200, m["partition"], f)
    # vanity on the side wall: a white floating top with two vessel basins, a mirror over it
    wall = y1 if vanity_side > 0 else y0
    inner = wall - vanity_side * 55
    box(f"{name}_vanity", -1290, -1090, inner, wall, 70, 86, m["white"], f)
    box(f"{name}_vanity_reveal", -1288, -1092, inner + vanity_side * 2, wall, 66, 70, m["black"], f)
    for i, bx in enumerate((-1240.0, -1140.0)):
        prop("SM_f9_basin", f"{name}_basin{i + 1}", bx, (wall + inner) / 2, 90.0 if vanity_side < 0 else -90.0, f, z=86.0)
    box(f"{name}_mirror", -1285, -1095, wall - vanity_side * 1.2, wall, 100, 205, m["mirror"], f)
    box(f"{name}_mirror_edge", -1286, -1094, wall - vanity_side * 1.0, wall, 99, 206, m["chrome"], f)
    box(f"{name}_mirror_glow", -1280, -1100, wall - vanity_side * 1.5, wall - vanity_side * 1.2, 203, 204.5, m["pendant_glow"], f)
    # the door, propped open against the inside of the east wall, hinged on the vanity side
    hinge = door_y + vanity_side * 50
    box(f"{name}_door", RE - WALL_T - 98, RE - WALL_T, hinge - vanity_side * 4, hinge, 1, 219, m["black"], f)
    box(f"{name}_door_pull", RE - WALL_T - 92, RE - WALL_T - 89, hinge - vanity_side * 6, hinge - vanity_side * 4, 85, 125, m["chrome"], f)
    for k, (a, b, h0, h1) in {"a": (door_y - 52, door_y - 50, 0, 222), "b": (door_y + 50, door_y + 52, 0, 222),
                              "h": (door_y - 52, door_y + 52, 219, 222)}.items():
        box(f"{name}_jamb_{k}", RE - WALL_T, RE + 0.5, a, b, h0, h1, m["chrome"], f)
    # sign on the corridor side, on the latch side of the doorway
    sy = door_y - vanity_side * 85
    box(f"{name}_sign_back", RE, RE + 0.6, sy - 13, sy + 13, 139, 165, m["black"], f)
    plane(f"{name}_sign", unreal.Vector(RE + 0.8, sy, Z + 152), unreal.Vector(1, 0, 0), unreal.Vector(0, -1, 0),
          25.0, 25.0, m["restroom"], f)
    for i, ly in enumerate(((y0 + y1) / 2 - 120, (y0 + y1) / 2 + 120)):
        downlight(f"{name}_light{i}", -1265, ly, m, f, cd=18.0, radius=450.0)


def restrooms(m):
    f = "Restrooms"
    box("restrooms_wall_w", RW - WALL_T, RW, RS, RN + WALL_T, 0, CEIL, m["white"], f)        # hides the west glass
    box("restrooms_wall_n", RW, RE, RN, RN + WALL_T, 0, CEIL, m["white"], f)                 # hides the north glass
    box("restrooms_divider", RW, RE - WALL_T, RDIV, RDIV + WALL_T, 0, CEIL, m["white"], f)
    door_a, door_b = 640.0, 1040.0
    wall_y("restrooms_wall_e", RE - WALL_T, RE, RS, RN + WALL_T, [(door_a, 104), (door_b, 104)], m["white"], f)
    restroom("restroom_a", RS, RDIV, door_a, +1, m)
    restroom("restroom_b", RDIV + WALL_T, RN, door_b, -1, m)
    L.append("restrooms: 2 rooms x 2 stalls, 2 basins")


# ------------------------------------------------------------------ offices
def glass_run(label, x0, x1, m, folder):
    """A stretch of office front between posts: clear glass, a frosted band, clear above, aluminium posts <=120 apart."""
    y0, y1 = OFRONT, OFRONT + WALL_T
    gy0, gy1 = OFRONT + 5, OFRONT + 7
    box(f"{label}_sill", x0, x1, y0 + 2, y1 - 2, 0, 5, m["frame"], folder)
    box(f"{label}_head", x0, x1, y0 + 2, y1 - 2, CEIL - 5, CEIL, m["frame"], folder)
    box(f"{label}_low", x0, x1, gy0, gy1, 5, 91, m["glass"], folder)
    box(f"{label}_frost", x0, x1, gy0, gy1, 91, 213, m["frosted"], folder)
    box(f"{label}_high", x0, x1, gy0, gy1, 213, CEIL - 5, m["glass"], folder)
    k = max(1, int((x1 - x0) // 120) + 1)
    for j in range(k + 1):
        x = x0 + (x1 - x0) * j / k
        box(f"{label}_post{j}", max(x0, x - 2.5), min(x1, x + 2.5), y0 + 1, y1 - 1, 0, CEIL, m["frame"], folder)


def office(i, m, door_open):
    f = f"Offices/Office{i + 1}"
    x0 = OX0 + OW * i
    x1 = x0 + OW
    cx = (x0 + x1) / 2
    dx = x0 + 85                                       # door centre, near the west end
    glass_run(f"office{i + 1}_front_a", x0 + (6 if i else 0), dx - 50, m, f)
    glass_run(f"office{i + 1}_front_b", dx + 50, x1 - 6 if i < 4 else x1, m, f)
    box(f"office{i + 1}_door_head", dx - 50, dx + 50, OFRONT + 1, OFRONT + WALL_T - 1, 220, 226, m["frame"], f)
    box(f"office{i + 1}_door_transom", dx - 50, dx + 50, OFRONT + 5, OFRONT + 7, 226, CEIL - 5, m["glass"], f)
    box(f"office{i + 1}_door_head_top", dx - 50, dx + 50, OFRONT + 2, OFRONT + WALL_T - 2, CEIL - 5, CEIL, m["frame"], f)
    if door_open:      # swung in against the front, hinged at the west jamb
        lx0, lx1, ly0, ly1 = dx - 50, dx - 46, OFRONT + WALL_T, OFRONT + WALL_T + 96
        box(f"office{i + 1}_door", lx0, lx1, ly0, ly1, 1, 219, m["glass"], f)
        box(f"office{i + 1}_door_stile", lx0 - 0.5, lx1 + 0.5, ly1 - 4, ly1, 1, 219, m["frame"], f)
        box(f"office{i + 1}_door_pull", lx1, lx1 + 3, ly1 - 12, ly1 - 9, 70, 150, m["chrome"], f)
    else:
        box(f"office{i + 1}_door", dx - 48, dx + 48, OFRONT + 5, OFRONT + 7, 1, 219, m["glass"], f)
        box(f"office{i + 1}_door_frost", dx - 48, dx + 48, OFRONT + 4.8, OFRONT + 7.2, 91, 213, m["frosted"], f)
        for s, xs in (("l", dx - 48), ("r", dx + 44)):
            box(f"office{i + 1}_door_stile_{s}", xs, xs + 4, OFRONT + 4, OFRONT + 8, 1, 219, m["frame"], f)
        box(f"office{i + 1}_door_pull", dx + 30, dx + 33, OFRONT + 8, OFRONT + 11, 70, 150, m["chrome"], f)
    if i < 4:
        box(f"office{i + 1}_partition", x1 - WALL_T / 2, x1 + WALL_T / 2, OFRONT, GY - 14, 0, CEIL, m["white"], f)
    # the floor-10 office set: desk facing the door with the window behind
    desk = put("desk", f"office{i + 1}_desk", cx, 1140, 0.0, f)
    top = top_of(desk)
    put("chair", f"office{i + 1}_chair", cx, 1205, 180.0, f)
    bottom_to(put("monitor", f"office{i + 1}_monitor", cx + 15, 1120, 0.0, f), top)
    put("guest", f"office{i + 1}_guest_a", cx - 50, 1035, 0.0, f)
    put("guest", f"office{i + 1}_guest_b", cx + 50, 1035, 0.0, f)
    put("shelf", f"office{i + 1}_shelf", cx - 150, 1318, 180.0, f)
    put("bin", f"office{i + 1}_bin", cx + 105, 1200, 0.0, f)
    put("planter", f"office{i + 1}_planter", x1 - 45, 1290, 0.0, f)
    downlight(f"office{i + 1}_light", cx, 1150, m, f, cd=20.0, radius=480.0)


def offices(m):
    box("offices_wall_w", OX0 - WALL_T, OX0, OFRONT, GY - 14, 0, CEIL, m["white"], "Offices")
    for i in range(5):
        office(i, m, door_open=i in (0, 2, 3))
    L.append(f"offices: 5 x {OW:.0f} cm along the north glass")


# ------------------------------------------------------------------ open desks
def pods(m):
    n = 0
    for px in PODS_X:
        for py in PODS_Y:
            f = f"OpenDesks/Pod_{int(px)}_{int(py)}"
            tag_ = f"pod_{int(px)}_{int(py)}"
            for side, yaw, dy in (("s", 180.0, -40.0), ("n", 0.0, 40.0)):
                for k, dx in enumerate((-80.0, 80.0)):
                    x, y = px + dx, py + dy
                    d = put("desk", f"{tag_}_{side}{k}_desk", x, y, yaw, f)
                    top = top_of(d)
                    away = 1 if side == "n" else -1                  # the user sits on the outside of the pod
                    put("chair", f"{tag_}_{side}{k}_chair", x, y + away * 65, yaw + 180.0, f)
                    bottom_to(put("monitor", f"{tag_}_{side}{k}_monitor", x + 15, y - away * 20, yaw, f), top)
                    if (k + (side == "n") + int(px) // 100) % 3 == 0:
                        bottom_to(put("laptop", f"{tag_}_{side}{k}_laptop", x - 45, y + away * 8, yaw, f), top)
                    n += 1
            box(f"{tag_}_screen", px - 158, px + 158, py - 1, py + 1, 76, 118, m["partition"], f)
            box(f"{tag_}_screen_cap", px - 158, px + 158, py - 1.2, py + 1.2, 118, 119, m["chrome"], f)
    L.append(f"open desks: {n} in {len(PODS_X) * len(PODS_Y)} pods")


# ------------------------------------------------------------------ code shop
def code_shop(m):
    f = "CodeShop"
    # the elevator shaft's east side (the shop's west wall) catches the low sun, which turns dark finishes brown:
    # clad it white on this floor
    box("cs_shaft_clad", -718.0, -716.8, -1340.0, -1133.8, 0, CEIL, m["white"], f)
    box("cs_shaft_clad_end", -733.0, -716.8, -1135.0, -1133.8, 0, CEIL, m["white"], f)
    # back counter on the south glass: black body, white top; the barista works between it and the bar
    bx0, bx1, by0, by1 = -650.0, 160.0, -1338.0, -1255.0
    box("cs_back_body", bx0, bx1, by0, by1 - 2, 8, 90, m["black"], f)
    box("cs_back_kick", bx0 + 4, bx1 - 4, by0, by1 - 8, 0, 8, m["partition"], f)
    box("cs_back_top", bx0, bx1, by0, by1, 90, 94, m["white"], f)
    for i, x in enumerate((-450.0, -250.0, -50.0)):
        box(f"cs_back_seam{i}", x - 0.4, x + 0.4, by1 - 2.2, by1 - 1.8, 10, 88, m["partition"], f)
    prop("SM_f9_espresso", "cs_espresso", -300, -1306, 90.0, f, z=94.0)
    prop("SM_f9_grinder", "cs_grinder_a", -150, -1305, 90.0, f, z=94.0)
    prop("SM_f9_grinder", "cs_grinder_b", -100, -1305, 90.0, f, z=94.0)
    for i, (x, y) in enumerate([(-372, -1290), (-364, -1278), (-380, -1278), (-228, -1290), (-236, -1278)]):
        cyl(f"cs_cup{i}", x, y, 94, 103, 4.0, m["porcelain"], f)
    for i, x in enumerate((-560, -530, -500)):
        cyl(f"cs_jar{i}", x, -1310, 94, 116, 6.5, m["glasses"], f)
        cyl(f"cs_jar{i}_lid", x, -1310, 116, 118, 6.7, m["steel"], f)
    box("cs_knockbox", -30, -12, -1310, -1292, 94, 106, m["black"], f)
    put("fridge", "cs_fridge", 222, -1296, 0.0, f)
    # the bar: black, white overhanging top, stools on the floor side; laptops make it a coding counter too
    ax0, ax1, ay0, ay1 = -600.0, 120.0, -1120.0, -1062.0
    box("cs_bar_body", ax0, ax1, ay0, ay1, 8, 100, m["black"], f)
    box("cs_bar_kick", ax0 + 5, ax1 - 5, ay0 + 5, ay1 - 5, 0, 8, m["partition"], f)
    box("cs_bar_top", ax0 - 6, ax1 + 6, ay0 - 4, ay1 + 22, 100, 105, m["white"], f)
    box("cs_bar_footrail", ax0 + 10, ax1 - 10, ay1 + 10, ay1 + 14, 20, 24, m["chrome"], f)
    for i, x in enumerate(range(int(ax0) + 60, int(ax1), 92)):
        prop("SM_f9_stool", f"cs_stool{i}", x, -1010, 0.0, f)
        if i in (1, 4, 6):
            bottom_to(put("laptop", f"cs_laptop{i}", x, -1058, 0.0, f), 105.0)
        if i in (2, 5):
            cyl(f"cs_bar_cup{i}", x + 18, -1072, 105, 114, 4.0, m["porcelain"], f)
    # dome pendants over the bar
    for i, x in enumerate((-460.0, -240.0, -20.0)):
        prop("SM_f9_pendant", f"cs_pendant{i}", x, -1090, 0.0, f, z=CEIL)
        light(f"cs_pendant{i}_light", x, -1090, CEIL - 100, 9.0, 380.0, f, color=(255, 232, 205))
    # the sign, hung from the ceiling over the barista aisle, facing the floor
    sx, sy = -240.0, -1188.0
    box("cs_sign_back", sx - 101, sx + 101, sy - 2.5, sy - 0.4, 219, 271, m["black"], f)
    plane("cs_sign", unreal.Vector(sx, sy, Z + 245), unreal.Vector(0, 1, 0), unreal.Vector(1, 0, 0), 200.0, 50.0, m["codeshop"], f)
    for k, x in enumerate((sx - 85, sx + 85)):
        box(f"cs_sign_rod{k}", x - 0.6, x + 0.6, sy - 2, sy - 0.8, 271, CEIL, m["chrome"], f)
    # two cafe tables out on the floor
    for t, (tx, ty) in enumerate([(-380.0, -760.0), (60.0, -760.0)]):
        ft = f"{f}/Table{t + 1}"
        put("ktable", f"cs_table{t + 1}", tx, ty, 0.0, ft)
        for k, (dx, dy, yaw) in enumerate([(63, 0, 90.0), (-62, 0, -90.0), (0, 63, 180.0), (0, -62, 0.0)]):
            put("kchair", f"cs_table{t + 1}_chair{k}", tx + dx, ty + dy, yaw, ft)
    put("planter", "cs_planter", -665, -870, 0.0, f)
    L.append("code shop: back counter, espresso, 2 grinders, fridge, bar with 8 stools, 3 pendants, sign, 2 cafe tables")


# ------------------------------------------------------------------ lounge, plants, lights
def lounge(m):
    f = "Lounge"
    box("lounge_rug", 1150, 1470, -1290, -900, 0, 0.8, m["rug"], f)
    put("sofa", "lounge_sofa", 1438, -1095, 90.0, f)
    put("armchair", "lounge_armchair_a", 1239, -1153, -90.0, f)
    put("armchair", "lounge_armchair_b", 1239, -1037, -90.0, f)
    put("side", "lounge_side", 1440, -1230, 0.0, f)
    put("planter", "lounge_planter", 1440, -860, 0.0, f)
    for i, (x, y) in enumerate([(-980.0, 1290.0), (1440.0, 780.0), (-760.0, -560.0), (1440.0, -40.0)]):
        put("planter", f"planter{i}", x, y, 0.0, "Plants")


def lights(m):
    n = 0
    for x in (-800.0, -450.0, -100.0, 250.0, 600.0, 950.0, 1300.0):
        for y in (-1150.0, -800.0, -450.0, -100.0, 250.0, 600.0):
            if -1080 < x < -700 and y < -1100:          # the shaft
                continue
            if -520 < x < 160 and y < -1100:            # the bar has its pendants
                continue
            downlight(f"light{n}", x, y, m, "Lights")
            n += 1
    for i, y in enumerate((500.0, 900.0, 1250.0)):       # the corridor to the restrooms
        downlight(f"corridor_light{i}", -980, y, m, "Lights", cd=10.0, radius=420.0)
    L.append(f"lights: {n} downlights on the open floor + 3 in the corridor")


# ------------------------------------------------------------------ run
def save():
    pkgs, seen = [], set()
    for a in touched:
        try:
            p = a.get_outermost()
        except Exception:   # noqa: BLE001 - destroyed since
            continue
        if p.get_name() not in seen:
            seen.add(p.get_name())
            pkgs.append(p)
    skipped = []
    for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
        n = p.get_name()
        if n in seen:
            continue
        if n in removed or n == "/Game/Maps/Floor1" or "/__ExternalObjects__/Maps/Floor1/" in n:
            pkgs.append(p)
        else:
            skipped.append(n)
    ok = unreal.EditorLoadingAndSavingUtils.save_packages(pkgs, True)
    L.append(f"saved {len(pkgs)}: {ok}" + (f" | NOT saved (not ours): {len(skipped)}" if skipped else ""))


def run():
    if not any(a.get_actor_label().startswith("tower_f9_ceiling") for a in ea.get_all_level_actors()):
        raise RuntimeError("run tower_build.py first: there is no floor-9 shell")
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        removed.add(a.get_outermost().get_name())
        ea.destroy_actor(a)
    if gone:
        L.append(f"cleared {len(gone)}")
    m = materials()
    meshes(m)
    find_sources()
    restrooms(m)
    offices(m)
    pods(m)
    code_shop(m)
    lounge(m)
    lights(m)
    L.append(f"made {len(touched)} actors")
    save()


try:
    run()
except Exception as e:   # noqa: BLE001 - report into the log the MCP reads
    import traceback
    L.append(f"FAILED: {e} {traceback.format_exc()[-800:]}")
unreal.log("MCPF9 " + " | ".join(L))
