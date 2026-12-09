"""Floor 9, v2: Taylor's floor-9 concept (references/floor9/concepts/taylor: overview, open desks, coffee shop), built at
Ryan's ask via Eli (Dec 8): "Coffee counter and restroom on the left, glass offices along the right wall, rows of white
desks down the middle, espresso bar with stools by a glass meeting room ... It's a coffee shop, so take down the
"{ code shop }" sign. Keep his palette: whites, greys, blacks, glass, metal, no browns." Ryan's seven photos
(references/floor9/floor9-ref1..7.jpg) filled in detail. v1 (the startup floor with the code shop) is replaced.

Run after tower_build.py and tower_elevator.py (it builds inside their floor-9 shell):
    set F9_FBX_DIR=<folder with the SM_f9_*.fbx from blender/bridget/floor9_props_build.py>   (only to (re)import them)
    py "Scripts/floor9_build.py"
Safe to run again: it clears every f9_* actor first. Everything is labelled f9_* and filed under Floor9/. No contract
actor is touched or added (no office_/room_/light_/person_/floor_ names). tower_build.py clears only tower_* actors.

Floor 9 is at z -380 (ceiling 345 above it; tower_levels.py); the elevator is in the south-west corner, its doors facing north.
(Positions below are in world coordinates; the code writes them with y negated, see the note under the constants.)
- The aisle: grey carpet along the whole floor (y 720..960). Walking it east from the west glass (Taylor's overview),
  the coffee counter and the restrooms are on the left and the glass offices on the right.
- Offices: five along the north glass (x -718..1494, fronts at y 960): black-framed floor-to-ceiling glass with black
  glass doors; inside a white table, grey chairs, a monitor, two black dome pendants and a grey felt panel.
- Coffee counter: on a white block south of the aisle (x -1000..-200, y 200..490): a back counter with the espresso
  machine and grinders under the black COFFEE / ESPRESSO / PASTRY board, a grey front counter with a pastry case on
  the aisle, black dome pendants and a linear light, and a ledge with two stools.
- Restrooms: two single rooms in the same block, black-framed glass doors on the aisle, grey tile inside.
- Open desks: four double rows of white desks on black O-frames down the middle (x 50..1310), task chairs, monitors,
  desk lamps, black cylinder pendants over each row, on polished grey concrete.
- Espresso bar: in the south-west, north of the elevator, a white counter trimmed in black against a white wall, glass shelves on a black
  steel frame with white cups, globe pendants, three black stools, a grey mosaic floor and the FLOOR 9 plate, beside a
  glass meeting room with a black grid frame.
- A lounge (floor 10's sofa and armchairs) between the coffee block and the espresso bar; exposed white ducts, pipes
  and beams under a white ceiling.
"""
import importlib
import os
import sys

import unreal

sys.path.insert(0, os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "Scripts"))
import tower_levels as TL  # noqa: E402
importlib.reload(TL)

Z = TL.zf(9)          # -380 (storeys are 380 cm since Dec 9)
CEIL = TL.CEIL        # 345
FOLDER = "Floor9"
P = "f9_"
CUBE, CYL, PLANE = "/Engine/BasicShapes/Cube", "/Engine/BasicShapes/Cylinder", "/Engine/BasicShapes/Plane"
PROPS = "/Game/FurnitureHQ/bsl_floor9"
MATS = "/Game/Materials/Floor9"
SIGNS = "/Game/Signs"
GX, GY = 1494.0, 1344.0
WALL_T = 12.0
LIGHT_GAIN = 2.5
# Layout coordinates below are written with the offices on the south side; every helper flips y (y -> -y, yaw -> -yaw)
# as it spawns, so the floor is built mirrored: offices along the NORTH glass and the coffee block south of the aisle.
# That puts the coffee counter on the left and the offices on the right walking east from the west end, as in Taylor's
# overview (Unreal's +y is to the right when facing +x). Pieces tied to the tower's own shaft and stairwell use raw=True.

# offices along the south glass, east of the elevator shaft (its east wall is x -732..-718)
OX0, OFRONT = -718.0, -960.0
OW = (GX - OX0) / 5
AISLE_N = -720.0
# the coffee/restroom block north of the aisle
BX0, BX1, BS, BN = -1000.0, -200.0, -490.0, -200.0
RA, RB = (-560.0, -380.0), (-380.0, -200.0)        # restroom rooms (x ranges)
# open desks: row centre lines and desk centres along each row
ROWS = (-520.0, -80.0, 360.0, 800.0)
DESK_X = tuple(120.0 + 140.0 * i for i in range(9))
# espresso bar and meeting room
MX0, MX1, MY0, MY1 = -940.0, -620.0, 380.0, 760.0
WALL_Y = 760.0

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


def box(label, x0, x1, y0, y1, z0, z1, mat, folder, raw=False):
    if not raw:
        y0, y1 = -y0, -y1
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    a = ea.spawn_actor_from_object(unreal.load_asset(CUBE), unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, Z + (z0 + z1) / 2))
    a.set_actor_scale3d(unreal.Vector((x1 - x0) / 100, (y1 - y0) / 100, (z1 - z0) / 100))
    a.static_mesh_component.set_material(0, mat)
    return tag(a, P + label, folder)


def cyl(label, x, y, z0, z1, r, mat, folder):
    y = -y
    a = ea.spawn_actor_from_object(unreal.load_asset(CYL), unreal.Vector(x, y, Z + (z0 + z1) / 2))
    a.set_actor_scale3d(unreal.Vector(r / 50, r / 50, (z1 - z0) / 100))
    a.static_mesh_component.set_material(0, mat)
    return tag(a, P + label, folder)


def plane(label, center, normal, xaxis, w, h, mat, folder):
    center = unreal.Vector(center.x, -center.y, center.z)
    if abs(normal.z) < 0.5:     # a wall sign: mirror its facing and keep its lettering the right way round
        normal = unreal.Vector(normal.x, -normal.y, 0)
        xaxis = unreal.Vector(normal.y, -normal.x, 0)
    a = ea.spawn_actor_from_object(unreal.load_asset(PLANE), center, unreal.MathLibrary.make_rot_from_zx(normal, xaxis))
    a.set_actor_scale3d(unreal.Vector(w / 100, h / 100, 1.0))
    a.static_mesh_component.set_material(0, mat)
    return tag(a, P + label, folder)


def light(label, x, y, z, cd, radius, folder, color=(255, 244, 230)):
    lamp = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, -y, Z + z))
    c = lamp.point_light_component
    c.set_editor_property("intensity", cd * LIGHT_GAIN)
    c.set_editor_property("attenuation_radius", radius * 2.2)   # a wide reach: no hard rim on the ceiling
    c.set_editor_property("light_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255))
    c.set_editor_property("cast_shadows", False)   # dozens of fixtures: their shadows piled up into clutter
    return tag(lamp, P + label, folder)


def downlight(label, x, y, m, folder, cd=12.0, radius=650.0):
    a = ea.spawn_actor_from_object(unreal.load_asset(CYL), unreal.Vector(x, -y, Z + CEIL - 1.5))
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
    y, yaw = -y, -yaw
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
    y, yaw = -y, -yaw
    b = ea.spawn_actor_from_object(unreal.load_asset(f"{PROPS}/{name}"), unreal.Vector(x, y, Z + z), unreal.Rotator(0.0, 0.0, yaw))
    return tag(b, P + label, folder)


KIT_CHAIR = "/Game/FurnitureHQ/kt_furn_chair_task/kt_furn_chair_task/StaticMeshes/kt_furn_chair_task"


def kit_chair(label, x, y, yaw, folder):
    """The real kit task chair (chrome five-star base, black ribbed leather), placed like prop().
    It faces +y at yaw 0, so it turns 90 less than an SM_f9_* prop. Replaced SM_f9_task_chair on Dec 8:
    that primitive build had a scrambled base (see floor9_chairs_kit.py)."""
    b = ea.spawn_actor_from_object(unreal.load_asset(KIT_CHAIR), unreal.Vector(x, -y, Z), unreal.Rotator(0.0, 0.0, -yaw - 90.0))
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


def tiled_material(png, tname, mname, tiles_u, tiles_v, rough=0.35):
    """A floor material from a SourceArt/Signs texture, repeated tiles_u x tiles_v times over a plane."""
    t = unreal.AssetImportTask()
    project = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
    t.filename = os.path.join(project, "SourceArt", "Signs", png)
    t.destination_path, t.destination_name = SIGNS, tname
    t.automated, t.replace_existing, t.save = True, True, True
    tools.import_asset_tasks([t])
    tex = unreal.load_asset(f"{SIGNS}/{tname}")
    tex.set_editor_property("srgb", True)
    unreal.EditorAssetLibrary.save_loaded_asset(tex)
    m = unreal.load_asset(f"{MATS}/{mname}") or tools.create_asset(mname, MATS, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    uv = mel.create_material_expression(m, unreal.MaterialExpressionTextureCoordinate, -900, 0)
    uv.set_editor_property("u_tiling", tiles_u)
    uv.set_editor_property("v_tiling", tiles_v)
    s = mel.create_material_expression(m, unreal.MaterialExpressionTextureSample, -600, 0)
    s.set_editor_property("texture", tex)
    mel.connect_material_expressions(uv, "", s, "UVs")
    mel.connect_material_property(s, "RGB", MP.MP_BASE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -300, 300)
    r.set_editor_property("r", rough)
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mel.recompile_material(m)
    unreal.EditorAssetLibrary.save_loaded_asset(m, False)
    return m


MOSAIC = (-620.0, -100.0, 440.0, WALL_Y)          # the espresso bar's tile floor (x0, x1, y0, y1)


def materials():
    ld = unreal.load_asset
    m = {"frame": ld("/Game/Materials/M_Frame"), "glass": ld("/Game/Materials/M_Glass"),
         "chrome": ld("/Game/Materials/CEO/M_CEO_Chrome"), "steel": ld("/Game/Materials/Kitchen/M_Kitchen_Stainless"),
         "glow": ld("/Game/Materials/Tower/M_Tower_Downlight")}
    missing = [k for k, v in m.items() if v is None]
    if missing:
        raise RuntimeError(f"materials missing: {missing}")
    # a neutral black: the project's matte black (Eli's) has a warm cast that reads brown in direct sun
    m["black"] = flat("M_F9_Black", (0.018, 0.018, 0.019), 0.5)
    m["white"] = flat("M_F9_White", (0.8, 0.8, 0.79), 0.6)
    m["desk_white"] = flat("M_F9_DeskWhite", (0.82, 0.82, 0.81), 0.35)
    m["grey"] = flat("M_F9_Fabric", (0.2, 0.2, 0.21), 0.9)
    m["felt"] = flat("M_F9_Felt", (0.42, 0.42, 0.43), 0.95)
    m["counter"] = flat("M_F9_CounterGrey", (0.36, 0.36, 0.37), 0.55)
    m["stone"] = flat("M_F9_Stone", (0.6, 0.6, 0.6), 0.3)
    m["carpet"] = flat("M_F9_Carpet", (0.17, 0.17, 0.18), 0.95)
    m["concrete"] = flat("M_F9_Concrete", (0.36, 0.36, 0.37), 0.4)
    m["ceiling"] = flat("M_F9_Ceiling", (0.78, 0.78, 0.78), 0.85)
    m["porcelain"] = flat("M_F9_Porcelain", (0.88, 0.88, 0.86), 0.1)
    m["tile"] = flat("M_F9_Tile_Grey", (0.3, 0.3, 0.31), 0.25)
    m["rug"] = flat("M_F9_Rug", (0.15, 0.15, 0.16), 0.95)
    m["mirror"] = flat("M_F9_Mirror", (0.62, 0.63, 0.65), 0.06, metal=0.6)
    m["screen"] = flat("M_F9_Screen", (0.012, 0.014, 0.018), 0.12)
    m["pendant_glow"] = flat("M_F9_PendantGlow", (1.0, 0.92, 0.8), 0.5, glow=10.0)
    m["globe"] = flat("M_F9_Globe", (1.0, 0.93, 0.84), 0.5, glow=6.0)
    m["strip"] = flat("M_F9_Strip", (1.0, 0.98, 0.95), 0.5, glow=14.0)
    m["restroom"] = tex_material("restroom.png", "T_Sign_Restroom", "M_Sign_Restroom")
    m["menu"] = tex_material("coffee_menu.png", "T_Sign_CoffeeMenu", "M_Sign_CoffeeMenu", emissive_pow=4.0, emissive=0.5)
    m["plate"] = tex_material("floor9_coffee.png", "T_Sign_Floor9Coffee", "M_Sign_Floor9Coffee")
    x0, x1, y0, y1 = MOSAIC
    m["mosaic"] = tiled_material("floor9_mosaic.png", "T_F9_Mosaic", "M_F9_Mosaic", (x1 - x0) / 320.0, (y1 - y0) / 320.0)
    # v1's code-shop sign is gone
    for old in (f"{SIGNS}/M_Sign_CodeShop", f"{SIGNS}/T_Sign_CodeShop"):
        if unreal.EditorAssetLibrary.does_asset_exist(old):
            unreal.EditorAssetLibrary.delete_asset(old)
            L.append(f"deleted {old}")
    return m


PROP_NAMES = ("SM_f9_toilet", "SM_f9_basin", "SM_f9_espresso", "SM_f9_grinder", "SM_f9_pendant", "SM_f9_desk_white",
              "SM_f9_task_chair", "SM_f9_monitor", "SM_f9_desklamp", "SM_f9_stool_back", "SM_f9_globe",
              "SM_f9_cylinder", "SM_f9_pastry_case", "SM_f9_side_chair")


def meshes(m):
    """Import the props (when F9_FBX_DIR is set) and give each material slot, by name, a project material."""
    slot = {"porcelain": m["porcelain"], "chrome": m["chrome"], "steel": m["steel"], "black": m["black"],
            "glass": m["glass"], "globe": m["globe"], "glow": m["pendant_glow"], "white": m["desk_white"],
            "grey": m["grey"], "screen": m["screen"]}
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
        out.append(f"{name} {b.max.x - b.min.x:.0f}x{b.max.y - b.min.y:.0f}x{b.max.z - b.min.z:.0f}")
    L.append("props: " + "; ".join(out))


# ------------------------------------------------------------------ shared pieces
def pipe(label, a0, a1, c, z, r, mat, folder, along="x"):
    """A horizontal cylinder (duct or pipe) from a0 to a1 along x (at y = c) or along y (at x = c)."""
    mid = (a0 + a1) / 2
    if along == "x":
        c = -c
    else:
        a0, a1 = -a0, -a1
        mid = -mid
    loc = unreal.Vector(mid, c, Z + z) if along == "x" else unreal.Vector(c, mid, Z + z)
    rot = unreal.Rotator(roll=0.0, pitch=90.0, yaw=0.0) if along == "x" else unreal.Rotator(roll=90.0, pitch=0.0, yaw=0.0)
    a = ea.spawn_actor_from_object(unreal.load_asset(CYL), loc, rot)
    a.set_actor_scale3d(unreal.Vector(r / 50, r / 50, abs(a1 - a0) / 100))
    a.static_mesh_component.set_material(0, mat)
    return tag(a, P + label, folder)


def wall_x(label, x0, x1, y0, y1, doors, mat, folder, top=CEIL):
    """A wall running along x (thin in y) with door openings (centre x, width) 220 high."""
    xs, parts = x0, []
    for cx, w in sorted(doors):
        parts.append((xs, cx - w / 2))
        box(f"{label}_head_{int(cx)}", cx - w / 2, cx + w / 2, y0, y1, 220, top, mat, folder)
        xs = cx + w / 2
    parts.append((xs, x1))
    for i, (a, b) in enumerate(parts):
        if b - a > 1:
            box(f"{label}_{i}", a, b, y0, y1, 0, top, mat, folder)


def glass_door(label, x0, x1, y, m, folder, axis="x"):
    """A black-framed clear glass door filling x0..x1 (or y0..y1 when axis='y') at the line y (or x), 220 high."""
    def b(lbl, a0, a1, t0, t1, z0, z1, mat):
        if axis == "x":
            box(lbl, a0, a1, y + t0, y + t1, z0, z1, mat, folder)
        else:
            box(lbl, y + t0, y + t1, a0, a1, z0, z1, mat, folder)
    b(f"{label}_glass", x0 + 5, x1 - 5, -0.8, 0.8, 8, 214, m["glass"])
    b(f"{label}_stile_a", x0, x0 + 5, -2, 2, 0, 220, m["black"])
    b(f"{label}_stile_b", x1 - 5, x1, -2, 2, 0, 220, m["black"])
    b(f"{label}_rail_top", x0 + 5, x1 - 5, -2, 2, 214, 220, m["black"])
    b(f"{label}_rail_bot", x0 + 5, x1 - 5, -2, 2, 0, 8, m["black"])
    b(f"{label}_handle_s", x1 - 14, x1 - 11, -6, -2, 85, 125, m["black"])
    b(f"{label}_handle_n", x1 - 14, x1 - 11, 2, 6, 85, 125, m["black"])


def glass_wall(label, a0, a1, c, m, folder, axis="x", door=None, rails=(), post=110.0):
    """Floor-to-ceiling glass in a black frame along x at y = c (or along y at x = c): sill, head, posts no more
    than `post` apart, horizontal rails at the heights given; door = (centre, width) leaves a black-framed glass door."""
    def b(lbl, p0, p1, t0, t1, z0, z1, mat):
        if axis == "x":
            box(lbl, p0, p1, c + t0, c + t1, z0, z1, mat, folder)
        else:
            box(lbl, c + t0, c + t1, p0, p1, z0, z1, mat, folder)
    runs = [(a0, a1)]
    if door:
        dc, dw = door
        runs = [(a0, dc - dw / 2), (dc + dw / 2, a1)]
        b(f"{label}_door_head", dc - dw / 2, dc + dw / 2, -3, 3, 220, CEIL, m["black"])
        b(f"{label}_door_transom", dc - dw / 2, dc + dw / 2, -0.8, 0.8, 226, CEIL - 4, m["glass"])
        b(f"{label}_door_bar", dc - dw / 2, dc + dw / 2, -3, 3, 220, 226, m["black"])
        glass_door(f"{label}_door", dc - dw / 2 + 2, dc + dw / 2 - 2, c, m, folder, axis)
    for r, (p0, p1) in enumerate(runs):
        if p1 - p0 < 2:
            continue
        b(f"{label}_{r}_sill", p0, p1, -3, 3, 0, 4, m["black"])
        b(f"{label}_{r}_head", p0, p1, -3, 3, CEIL - 4, CEIL, m["black"])
        b(f"{label}_{r}_glass", p0, p1, -0.8, 0.8, 4, CEIL - 4, m["glass"])
        for h in rails:
            b(f"{label}_{r}_rail{int(h)}", p0, p1, -2.5, 2.5, h - 2, h + 2, m["black"])
        k = max(1, int(round((p1 - p0) / post)))
        for j in range(k + 1):
            p = p0 + (p1 - p0) * j / k
            b(f"{label}_{r}_post{j}", max(p0, p - 2.5), min(p1, p + 2.5), -3, 3, 0, CEIL, m["black"])


def hung(name, label, x, y, folder, light_cd=0.0, radius=400.0, drop=110.0, color=(255, 240, 222), yaw=0.0):
    """A pendant prop (pivot at the ceiling) with an optional light just under it."""
    prop(name, label, x, y, yaw, folder, z=CEIL)
    if light_cd:
        light(f"{label}_light", x, y, CEIL - drop, light_cd, radius, folder, color=color)


def strip_light(label, x0, x1, y, z, m, folder, cd=0.0, every=320.0, radius=520.0, axis="x"):
    """A slim black linear fixture with a glowing underside, hung at z; point lights along it when cd is set."""
    if axis == "x":
        box(f"{label}_body", x0, x1, y - 3, y + 3, z, z + 5, m["black"], folder)
        box(f"{label}_lens", x0 + 1, x1 - 1, y - 2, y + 2, z - 0.4, z, m["strip"], folder)
    else:
        box(f"{label}_body", y - 3, y + 3, x0, x1, z, z + 5, m["black"], folder)
        box(f"{label}_lens", y - 2, y + 2, x0 + 1, x1 - 1, z - 0.4, z, m["strip"], folder)
    for k, a in enumerate((x0, x1)):
        if axis == "x":
            box(f"{label}_rod{k}", a + 9, a + 10, y - 0.5, y + 0.5, z + 5, CEIL, m["black"], folder) if a == x0 else \
                box(f"{label}_rod{k}", a - 10, a - 9, y - 0.5, y + 0.5, z + 5, CEIL, m["black"], folder)
        else:
            box(f"{label}_rod{k}", y - 0.5, y + 0.5, a + 9, a + 10, z + 5, CEIL, m["black"], folder) if a == x0 else \
                box(f"{label}_rod{k}", y - 0.5, y + 0.5, a - 10, a - 9, z + 5, CEIL, m["black"], folder)
    if cd:
        n = max(1, int((x1 - x0) // every))
        for i in range(n):
            a = x0 + (x1 - x0) * (i + 0.5) / n
            p = (a, y) if axis == "x" else (y, a)
            light(f"{label}_light{i}", p[0], p[1], z - 30, cd, radius, folder)


# ------------------------------------------------------------------ floor, ceiling, services
def shell(m):
    f = "Shell"
    # floors: concrete everywhere but the shaft and the stairwell, carpet on the aisle and in the offices
    for i, (x0, x1, y0, y1) in enumerate([(-1060, GX, -1122, GY), (-718, GX, -GY, -1122),
                                          (-GX, -1060, -GY, 128), (-GX, -1060, 338, GY)]):
        box(f"floor_concrete{i}", x0, x1, y0, y1, 0, 0.4, m["concrete"], f, raw=True)
        box(f"ceiling{i}", x0, x1, y0, y1, CEIL - 1.0, CEIL - 0.2, m["ceiling"], f, raw=True)
    box("carpet_aisle", -GX, GX, OFRONT, AISLE_N, 0.4, 0.9, m["carpet"], f)
    box("carpet_offices", OX0, GX, -GY, OFRONT, 0.4, 0.9, m["carpet"], f)
    x0, x1, y0, y1 = MOSAIC
    plane("mosaic", unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, Z + 1.0), unreal.Vector(0, 0, 1), unreal.Vector(1, 0, 0),
          x1 - x0, y1 - y0, m["mosaic"], f)
    # the elevator shaft's east side catches the low sun (dark finishes read brown there): clad it white
    box("shaft_clad", -718.0, -716.8, -1340.0, -1147.0, 0, CEIL, m["white"], f, raw=True)


def services(m):
    """Taylor's exposed ceiling: white beams across, a main duct and pipe runs along the floor, white."""
    f = "Ceiling"
    w = m["white"]
    for i, x in enumerate((-470.0, 100.0, 680.0, 1260.0)):
        box(f"beam{i}", x - 15, x + 15, -GY, GY, CEIL - 30, CEIL - 1, w, f)
    pipe("duct_aisle", -GX, GX, -800.0, CEIL - 50, 20.0, w, f)
    pipe("duct_mid", -1060, GX, 140.0, CEIL - 48, 22.0, w, f)
    pipe("duct_north", -600, GX, 1000.0, CEIL - 48, 22.0, w, f)
    for i, (y, r) in enumerate([(-900.0, 5.0), (-884.0, 4.0), (-300.0, 6.0), (-284.0, 4.0), (580.0, 6.0), (596.0, 4.0)]):
        x0 = -600.0 if y > 400 else (-190.0 if y > -400 else -GX)
        pipe(f"pipe{i}", x0, GX, y, CEIL - 14, r, w, f)
    for i, x in enumerate((260.0, 860.0, 1420.0)):
        pipe(f"pipe_cross{i}", OFRONT, GY - 20, x, CEIL - 22, 5.0, w, f, along="y")
    for i, x in enumerate(range(-1400, 1494, 300)):           # hangers on the aisle duct
        box(f"duct_hanger{i}", x - 1, x + 1, -822, -778, CEIL - 32, CEIL - 1, m["steel"], f)


# ------------------------------------------------------------------ offices
def offices(m):
    for i in range(5):
        f = f"Offices/Office{i + 1}"
        x0 = OX0 + OW * i
        x1 = x0 + OW
        cx = (x0 + x1) / 2
        n = f"office{i + 1}"
        glass_wall(f"{n}_front", x0 + (0 if i == 0 else 6), x1 - (6 if i < 4 else 0), OFRONT - 3, m, f,
                   door=(x1 - 75, 96), post=74.0)
        if i < 4:
            box(f"{n}_partition", x1 - 6, x1 + 6, -GY + 14, OFRONT - 6, 0, CEIL, m["white"], f)
        # a meeting table of two white desks, grey side chairs, a monitor, a felt panel
        ty = -1150.0
        for k, dx in enumerate((-35.0, 35.0)):
            prop("SM_f9_desk_white", f"{n}_table{k}", cx + dx, ty, 0.0, f)
        for k, (dx, dy, yaw) in enumerate([(-112, -40, 0.0), (-112, 40, 0.0), (112, -40, 180.0), (112, 40, 180.0),
                                           (0, 120, -90.0)]):
            prop("SM_f9_side_chair", f"{n}_chair{k}", cx + dx, ty + dy, yaw, f)
        prop("SM_f9_monitor", f"{n}_monitor", cx, ty - 55, 90.0, f, z=75.0)
        if i % 2 == 0:
            bottom_to(put("laptop", f"{n}_laptop", cx - 25, ty + 25, 180.0, f), 75.0)
        cyl(f"{n}_bottle", cx + 30, ty + 20, 75, 97, 3.5, m["glass"], f)
        panel_x = x1 - 7 if i < 4 else x1 - 0.5
        box(f"{n}_felt", panel_x - 3, panel_x, -1290, -1070, 90, 230, m["felt"], f)
        for k, dy in enumerate((-45.0, 45.0)):
            hung("SM_f9_pendant", f"{n}_pendant{k}", cx, ty + dy, f, light_cd=9.0, radius=420.0, drop=95.0)
        put("planter", f"{n}_planter", x0 + 45, -1300, 0.0, f)
    L.append(f"offices: 5 x {OW:.0f} cm along the north glass")


# ------------------------------------------------------------------ coffee counter and restrooms
def coffee_block(m):
    f = "CoffeeCounter"
    w = m["white"]
    # the block: storage behind the counter (solid), then the two restrooms
    box("block_storage", BX0, RA[0], BS, BN, 0, CEIL, w, f)
    wall_x("block_wall_s", RA[0], BX1, BS, BS + WALL_T, [((RA[0] + RA[1]) / 2 + 20, 92), ((RB[0] + RB[1]) / 2 + 20, 92)], w, f)
    box("block_wall_n", RA[0], BX1, BN - WALL_T, BN, 0, CEIL, w, f)
    box("block_wall_e", BX1 - WALL_T, BX1, BS, BN, 0, CEIL, w, f)
    box("block_divider", RB[0] - 6, RB[0] + 6, BS + WALL_T, BN - WALL_T, 0, CEIL, w, f)
    box("block_skirting", BX0, BX1, BS - 1, BS, 0, 8, m["black"], f)
    # back counter on the block: espresso machine, grinders, cups, milk; the black menu board above it
    bx0, bx1, by0 = -985.0, -600.0, BS - 62
    box("back_body", bx0, bx1, by0, BS, 8, 90, m["counter"], f)
    box("back_kick", bx0 + 4, bx1 - 4, by0 + 6, BS, 0, 8, m["black"], f)
    box("back_top", bx0, bx1, by0 - 2, BS, 90, 94, m["stone"], f)
    prop("SM_f9_espresso", "espresso", -830, BS - 30, -90.0, f, z=94.0)
    prop("SM_f9_grinder", "grinder_a", -935, BS - 28, -90.0, f, z=94.0)
    prop("SM_f9_grinder", "grinder_b", -720, BS - 28, -90.0, f, z=94.0)
    for i, x in enumerate((-905.0, -893.0, -881.0)):
        box(f"milk{i}", x - 5, x + 5, BS - 18, BS - 8, 94, 118, m["porcelain"], f)
    for i, (x, y) in enumerate([(-790, -470), (-780, -470), (-770, -470), (-785, -480)]):
        cyl(f"cup{i}", x, BS - 20 - (i == 3) * 10, 94 + 9 * (i == 3), 103 + 9 * (i == 3), 4.2, m["porcelain"], f)
    for i, x in enumerate((-670.0, -650.0)):
        cyl(f"bottle{i}", x, BS - 20, 94, 124, 3.6, m["glass"], f)
    box("menu_back", -952, -888, BS - 1.2, BS, 158, 242, m["black"], f)
    plane("menu", unreal.Vector(-920, BS - 1.4, Z + 200), unreal.Vector(0, -1, 0), unreal.Vector(-1, 0, 0), 60.0, 80.0,
          m["menu"], f)
    # front counter on the aisle with the pastry case at its west end
    fy0, fy1 = AISLE_N, AISLE_N + 60
    box("front_body", -900, -640, fy0 + 2, fy1, 8, 92, m["counter"], f)
    box("front_kick", -896, -644, fy0 + 6, fy1, 0, 8, m["black"], f)
    box("front_top", -902, -638, fy0, fy1 + 2, 92, 96, m["stone"], f)
    box("front_edge", -902, -900, fy0, fy1 + 2, 8, 96, m["black"], f)
    prop("SM_f9_pastry_case", "pastry_case", -950, (fy0 + fy1) / 2, -90.0, f)
    for i, x in enumerate((-880.0, -868.0)):
        cyl(f"glass_cup{i}", x, fy0 + 20, 96, 106, 3.8, m["glass"], f)
    for i in range(3):
        cyl(f"bowl{i}", -840, fy0 + 25, 96 + 5 * i, 101 + 5 * i, 9 - i * 0.3, m["tile"], f)
    box("napkins", -812, -796, fy0 + 15, fy0 + 31, 96, 99, m["porcelain"], f)
    for i, x in enumerate((-880.0, -800.0)):
        hung("SM_f9_pendant", f"pendant{i}", x, fy0 + 30, f, light_cd=10.0, radius=380.0, drop=100.0)
    strip_light("counter_strip", -760, -640, fy0 + 30, 205, m, f, cd=6.0, every=200, radius=300)
    # the ledge with two stools by restroom A
    box("ledge", -598, -512, BS - 26, BS, 100, 104, m["stone"], f)
    for i, x in enumerate((-572.0, -536.0)):
        prop("SM_f9_stool_back", f"stool{i}", x, BS - 58, 90.0, f)
    L.append("coffee counter: back counter, espresso, 2 grinders, menu board, front counter, pastry case, ledge + 2 stools")


def restroom(name, x0, x1, door_x, m):
    f = f"Restrooms/{name}"
    xi0, xi1 = x0 + (6 if x0 != RA[0] else 0), x1 - 6 if x1 != BX1 else x1 - WALL_T
    yi0, yi1 = BS + WALL_T, BN - WALL_T
    box(f"{name}_floor", xi0, xi1, yi0, yi1, 0.4, 1.0, m["tile"], f)
    box(f"{name}_tile_n", xi0, xi1, yi1 - 1, yi1, 1.0, CEIL, m["tile"], f)
    box(f"{name}_tile_w", xi0, xi0 + 1, yi0, yi1, 1.0, CEIL, m["tile"], f)
    box(f"{name}_tile_e", xi1 - 1, xi1, yi0, yi1, 1.0, CEIL, m["tile"], f)
    prop("SM_f9_toilet", f"{name}_toilet", xi0 + 50, yi1 - 1, -90.0, f)
    box(f"{name}_vanity", xi1 - 80, xi1 - 1, yi1 - 48, yi1 - 1, 72, 86, m["desk_white"], f)
    prop("SM_f9_basin", f"{name}_basin", xi1 - 40, yi1 - 24, -90.0, f, z=86.0)
    box(f"{name}_mirror", xi1 - 76, xi1 - 5, yi1 - 2.2, yi1 - 1, 105, 195, m["mirror"], f)
    box(f"{name}_mirror_edge", xi1 - 77, xi1 - 4, yi1 - 2.0, yi1 - 1, 104, 196, m["black"], f)
    box(f"{name}_paper", xi0 + 1, xi0 + 4, yi1 - 95, yi1 - 80, 68, 80, m["chrome"], f)
    downlight(f"{name}_light", (xi0 + xi1) / 2, (yi0 + yi1) / 2, m, f, cd=10.0, radius=300.0)
    glass_door(f"{name}_door", door_x - 44, door_x + 44, BS + WALL_T / 2, m, f)
    for k, (a, b) in enumerate([(door_x - 46, door_x - 44), (door_x + 44, door_x + 46)]):
        box(f"{name}_jamb{k}", a, b, BS - 0.5, BS + WALL_T + 0.5, 0, 222, m["black"], f)
    box(f"{name}_jamb_head", door_x - 46, door_x + 46, BS - 0.5, BS + WALL_T + 0.5, 220, 222, m["black"], f)
    # the RESTROOM plate on the door glass
    plane(f"{name}_sign", unreal.Vector(door_x, BS + WALL_T / 2 - 1.2, Z + 150), unreal.Vector(0, -1, 0),
          unreal.Vector(-1, 0, 0), 24.0, 24.0, m["restroom"], f)


def restrooms(m):
    restroom("restroom_a", RA[0], RA[1], (RA[0] + RA[1]) / 2 + 20, m)
    restroom("restroom_b", RB[0], RB[1], (RB[0] + RB[1]) / 2 + 20, m)
    L.append("restrooms: 2 single rooms")


# ------------------------------------------------------------------ open desks
def desks(m):
    n = 0
    for r, yr in enumerate(ROWS):
        f = f"OpenDesks/Row{r + 1}"
        for s in (-1, 1):
            for i, x in enumerate(DESK_X):
                k = f"row{r + 1}_{'n' if s > 0 else 's'}{i}"
                y = yr + s * 35
                prop("SM_f9_desk_white", f"{k}_desk", x, y, 90.0, f)
                yaw_user = -90.0 if s > 0 else 90.0        # the user faces the row's centre line
                skew = ((i * 7 + r * 3 + (s > 0)) % 5 - 2) * 6.0
                kit_chair(f"{k}_chair", x + skew, yr + s * 102, yaw_user + skew, f)
                prop("SM_f9_monitor", f"{k}_monitor", x + 8, yr + s * 12, -yaw_user, f, z=75.0)
                if (i + r + (s > 0)) % 3 == 0:
                    prop("SM_f9_desklamp", f"{k}_lamp", x - 50, yr + s * 14, -yaw_user, f, z=75.0)
                if (i + 2 * r + (s < 0)) % 4 == 1:
                    bottom_to(put("laptop", f"{k}_laptop", x - 20, yr + s * 42, -yaw_user - 90.0, f), 75.0)
                if (i + r) % 3 == 1:
                    cyl(f"{k}_bottle", x + 52, yr + s * 22, 75, 97, 3.5, m["glass"], f)
                n += 1
        for j, x in enumerate(DESK_X[::2]):
            hung("SM_f9_cylinder", f"row{r + 1}_pendant{j}", x + 70, yr, f, light_cd=7.0, radius=480.0, drop=115.0)
    L.append(f"open desks: {n} in {len(ROWS)} double rows")


# ------------------------------------------------------------------ espresso bar and meeting room
def espresso_bar(m):
    f = "EspressoBar"
    box("wall", -620, -100, WALL_Y, WALL_Y + 24, 0, CEIL, m["white"], f)
    box("wall_end_skirt", -620, -100, WALL_Y - 1, WALL_Y, 0, 8, m["black"], f)
    # the counter: white panels in a black frame, a white top
    cx0, cx1, cy0 = -600.0, -230.0, WALL_Y - 62
    box("counter_body", cx0, cx1, cy0, WALL_Y, 6, 92, m["desk_white"], f)
    for i, x in enumerate((cx0, cx0 + 123, cx0 + 246, cx1 - 4)):
        box(f"counter_post{i}", x, x + 4, cy0 - 1, cy0 + 3, 0, 92, m["black"], f)
    box("counter_rail_top", cx0, cx1, cy0 - 1, cy0 + 3, 86, 90, m["black"], f)
    box("counter_rail_bot", cx0, cx1, cy0 - 1, cy0 + 3, 0, 8, m["black"], f)
    box("counter_side_post", cx0, cx0 + 4, cy0, WALL_Y, 0, 92, m["black"], f)
    box("counter_top", cx0 - 3, cx1 + 3, cy0 - 5, WALL_Y, 92, 96, m["porcelain"], f)
    prop("SM_f9_espresso", "espresso", -330, WALL_Y - 30, -90.0, f, z=96.0)
    prop("SM_f9_grinder", "grinder", -415, WALL_Y - 26, -90.0, f, z=96.0)
    for i, x in enumerate((-262.0, -250.0)):
        box(f"holder{i}", x - 6, x + 6, WALL_Y - 40, WALL_Y - 28, 96, 110, m["black"], f)
    box("pitcher", -480, -472, WALL_Y - 40, WALL_Y - 32, 96, 108, m["steel"], f)
    box("tamper_mat", -505, -490, WALL_Y - 45, WALL_Y - 30, 96, 97, m["black"], f)
    # glass shelves on a black steel frame, hung from the ceiling, with white cups and glasses
    sx0, sx1 = -580.0, -240.0
    for i, x in enumerate((sx0, sx1 - 4)):
        box(f"shelf_post{i}", x, x + 4, WALL_Y - 28, WALL_Y - 24, 140, CEIL, m["black"], f)
        box(f"shelf_arm{i}", x, x + 4, WALL_Y - 28, WALL_Y, 140, 144, m["black"], f)
    for j, z in enumerate((150.0, 190.0, 230.0)):
        box(f"shelf{j}", sx0 + 4, sx1 - 4, WALL_Y - 26, WALL_Y, z, z + 1.2, m["glass"], f)
        box(f"shelf{j}_rail", sx0, sx1, WALL_Y - 28, WALL_Y - 25, z - 2, z, m["black"], f)
        for k in range(10):
            x = sx0 + 24 + k * 31
            if j == 0 and k % 3 == 2:
                cyl(f"shelf{j}_glass{k}", x, WALL_Y - 12, z + 1.2, z + 11, 3.5, m["glass"], f)
            else:
                cyl(f"shelf{j}_saucer{k}", x, WALL_Y - 12, z + 1.2, z + 2, 6.5, m["porcelain"], f)
                cyl(f"shelf{j}_cup{k}", x, WALL_Y - 12, z + 2, z + 9, 4.2, m["porcelain"], f)
    for i, x in enumerate((-555.0, -470.0)):
        hung("SM_f9_globe", f"globe{i}", x, WALL_Y - 75, f, light_cd=8.0, radius=360.0, drop=105.0,
             color=(255, 226, 190))
    for i, x in enumerate((-540.0, -455.0, -370.0)):
        prop("SM_f9_stool_back", f"stool{i}", x, cy0 - 48, 90.0, f)
    # the FLOOR 9 plate on the wall's open end
    box("plate_back", -178, -122, WALL_Y - 1.2, WALL_Y, 108, 212, m["black"], f)
    plane("plate", unreal.Vector(-150, WALL_Y - 1.4, Z + 160), unreal.Vector(0, -1, 0), unreal.Vector(-1, 0, 0),
          50.0, 100.0, m["plate"], f)
    L.append("espresso bar: counter, espresso, grinder, glass shelves with cups, 2 globes, 3 stools, FLOOR 9 plate")


def meeting_room(m):
    f = "MeetingRoom"
    rails = (75.0, 150.0, 220.0)
    glass_wall("meet_s", MX0, MX1, MY0, m, f, door=(MX1 - 60, 92), rails=rails, post=95.0)
    glass_wall("meet_n", MX0, MX1, MY1, m, f, rails=rails, post=95.0)
    glass_wall("meet_w", MY0, MY1, MX0, m, f, axis="y", rails=rails, post=95.0)
    glass_wall("meet_e", MY0, MY1, MX1, m, f, axis="y", rails=rails, post=95.0)
    cx, cy = (MX0 + MX1) / 2, (MY0 + MY1) / 2
    for k, dy in enumerate((-35.0, 35.0)):
        prop("SM_f9_desk_white", f"meet_table{k}", cx, cy + dy, 90.0, f)
    for k, (dx, dy, yaw) in enumerate([(-112, -40, 0.0), (-112, 40, 0.0), (112, -40, 180.0), (112, 40, 180.0)]):
        prop("SM_f9_side_chair", f"meet_chair{k}", cx + dx, cy + dy, yaw, f)
    prop("SM_f9_monitor", "meet_monitor", cx, cy + 50, -90.0, f, z=75.0)
    strip_light("meet_strip", cy - 90, cy + 90, cx, 215, m, f, cd=9.0, every=200, radius=360, axis="y")
    box("meet_felt", MX0 + 3, MX0 + 6, cy - 100, cy + 100, 90, 210, m["felt"], f)
    L.append("meeting room: black grid glass, table, 4 chairs, monitor")


# ------------------------------------------------------------------ lounge, plants, lights
def lounge(m):
    f = "Lounge"
    box("lounge_rug", -900, -420, -120, 250, 0.4, 1.2, m["rug"], f)
    put("sofa", "lounge_sofa", -660, 205, 180.0, f)
    put("armchair", "lounge_armchair_a", -780, -60, 0.0, f)
    put("armchair", "lounge_armchair_b", -540, -60, 0.0, f)
    put("side", "lounge_side", -870, 205, 0.0, f)
    for i, (x, y) in enumerate([(-880.0, -150.0), (-150.0, -160.0), (1440.0, 1280.0),
                                (-80.0, 1260.0), (1440.0, -660.0), (-960.0, 1280.0)]):
        put("planter", f"planter{i}", x, y, 0.0, "Plants")
    for i, (x, y) in enumerate([(-780.0, 60.0), (-540.0, 60.0)]):
        downlight(f"lounge_light{i}", x, y, m, f, cd=8.0, radius=420.0)


def lights(m):
    f = "Lights"
    strip_light("aisle_strip", -1040, GX - 30, -840.0, 262, m, f, cd=10.0, every=340, radius=560)
    for r, yr in enumerate(ROWS):                       # long strips between the pendants, like the concept
        strip_light(f"row{r + 1}_strip", 60, 1300, yr + (150 if r < 3 else -150), 268, m, f, cd=6.0, every=420,
                    radius=520)
    for i, (x, y) in enumerate([(-380.0, 600.0), (-200.0, 600.0), (-380.0, 1000.0), (-800.0, 1000.0), (-800.0, -900.0),
                                (-1300.0, -800.0), (-1300.0, 800.0), (-1300.0, -300.0)]):
        downlight(f"downlight{i}", x, y, m, f, cd=9.0, radius=560.0)
    L.append("lights: aisle strip, row pendants and strips, downlights")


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
    shell(m)
    services(m)
    offices(m)
    coffee_block(m)
    restrooms(m)
    desks(m)
    espresso_bar(m)
    meeting_room(m)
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
