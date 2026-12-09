"""Floor 1: Ryan's office walls (2026-12-08).

Ryan: "you made the CEO wall that connects to Taylors office frosted. I want that one solid. What might be nice is
some light wood panels on that wall on Taylors side to spice up the entry to the CEO's office. A Chief Executive
Officer plate on the door? On the inside of the CEO's office, it would be awesome to have grey Wainsboard on the
bottom 3 feet of the solid walls."

1. The Taylor/Ryan glass walls (wall_glass_14, the diagonal run with the door, and wall_glass_15, its straight run to
   the windows) become solid painted walls. The door posts stay as the door frame, with a black head over the opening.
2. The open glass door leaf becomes a solid walnut door with bar pulls, still standing open into Ryan's office.
3. Taylor's side of both walls gets oak slat panels floor to ceiling, with a warm LED channel each side of the door
   and a slat panel over it.
4. A black-and-brass "CHIEF EXECUTIVE OFFICER" plate on the door's outer face (SourceArt/Signs/make_signs.py).
5. Grey shaker wainscoting, 3 ft (91.4 cm), on every solid wall inside Ryan's office; the two wall shelves and the
   corner planter move off the wall by its depth.

Meshes come from blender/bridget/ceo_walls_build.py; set CEO_FBX to the folder holding its .fbx files.
Run inside the editor:  py "Scripts/floor1_ceo_walls.py"   Safe to run again.
Heights updated Dec 9 for the 3.8 m storeys (walls to 380, ceiling items and lights +25).
"""
import math
import os

import unreal

FBX = os.environ.get("CEO_FBX", "")
DEST = "/Game/FurnitureHQ/kt_furn_ceo"
MATS = "/Game/Materials/CEO"
SIGNS = "/Game/Signs"
CUBE, PLANE = "/Engine/BasicShapes/Cube", "/Engine/BasicShapes/Plane"
PAINT, FRAME = "/Game/Materials/M_Wall_Paint", "/Game/Materials/M_Frame"
WALNUT = "/Game/Materials/Kitchen/M_Kitchen_Walnut"
WOOD_TEX = "/Game/Fab/Megascans/Surfaces/Wooden_Floor_wdipfjw"
WALL_FOLDER, FOLDER = "Floor1/Walls/Solid", "Floor1/Rooms/CEO"
P = "ceo_"                         # every actor this script places

# wall_glass_14 runs from A to B (UE cm); door posts at t = 100 and 220 along it
A = (1050.0, 550.0)
YAW14 = 47.49
U = (math.cos(math.radians(YAW14)), math.sin(math.radians(YAW14)))
N_TAYLOR = (U[1], -U[0])           # Taylor's side of the diagonal
N_RYAN = (-U[1], U[0])
LEN14, T0, T1 = 325.6, 100.0, 220.0
HALF = 7.5                         # half the wall thickness
X15_0, X15_1, Y15 = 1262.0, 1481.5, 790.0   # wall_glass_15 rebuilt solid, from the diagonal to the window frame
# Dec 9 height change (tower_levels.py): storeys 320 -> 380, walls run up into the roof slab to 380
WALL_TOP = 380.0                   # was 320
RAISE = 60.0                       # pieces reaching the old ceiling keep their bottom and grow this much
SLAT_H, HEAD_H = 318.0, 75.0       # slat panel heights as built (ceo_walls_build.py PANELS)

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
L = []


# ------------------------------------------------------------------ materials
def material(name, folder=MATS):
    m = unreal.load_asset(f"{folder}/{name}") or tools.create_asset(name, folder, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    return m


def const(m, v, x, y):
    n = mel.create_material_expression(m, unreal.MaterialExpressionConstant, x, y)
    n.set_editor_property("r", v)
    return n


def vec(m, rgb, x, y):
    n = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, x, y)
    n.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    return n


def finish(m):
    mel.recompile_material(m)
    unreal.EditorAssetLibrary.save_loaded_asset(m, False)
    return m


def flat(name, rgb, rough, metal=0.0, emissive=0.0):
    m = material(name)
    c = vec(m, rgb, -400, 0)
    mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    mel.connect_material_property(const(m, rough, -400, 150), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(const(m, metal, -400, 250), "", MP.MP_METALLIC)
    if emissive:
        e = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -200, 350)
        mel.connect_material_expressions(c, "", e, "A")
        mel.connect_material_expressions(const(m, emissive, -400, 400), "", e, "B")
        mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    return finish(m)


def tex(folder, suffix):
    for p in unreal.EditorAssetLibrary.list_assets(folder, recursive=True):
        if p.rsplit(".", 1)[-1].endswith(suffix):
            return unreal.load_asset(p)
    raise RuntimeError(f"ceo: no {suffix} texture in {folder}")


def oak():
    """Light white-oak from the Megascans wooden-floor scan; the slats are unwrapped with U up the grain, in metres."""
    m = material("M_CEO_Oak")
    tc = mel.create_material_expression(m, unreal.MaterialExpressionTextureCoordinate, -1200, 0)
    tc.set_editor_property("u_tiling", 0.5)
    tc.set_editor_property("v_tiling", 0.5)
    s = mel.create_material_expression(m, unreal.MaterialExpressionTextureSample, -900, -200)
    s.set_editor_property("texture", tex(WOOD_TEX, "_B"))
    mel.connect_material_expressions(tc, "", s, "UVs")
    d = mel.create_material_expression(m, unreal.MaterialExpressionDesaturation, -650, -200)
    mel.connect_material_expressions(s, "RGB", d, "")
    mel.connect_material_expressions(const(m, 0.75, -850, -60), "", d, "Fraction")
    t = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -450, -200)
    mel.connect_material_expressions(d, "", t, "A")
    mel.connect_material_expressions(vec(m, OAK_TINT, -650, -320), "", t, "B")
    mel.connect_material_property(t, "", MP.MP_BASE_COLOR)
    mel.connect_material_property(const(m, 0.6, -450, 150), "", MP.MP_ROUGHNESS)
    n = mel.create_material_expression(m, unreal.MaterialExpressionTextureSample, -900, 300)
    n.set_editor_property("texture", tex(WOOD_TEX, "_N"))
    n.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    mel.connect_material_expressions(tc, "", n, "UVs")
    mel.connect_material_property(n, "RGB", MP.MP_NORMAL)
    return finish(m)


OAK_TINT = (2.5, 1.95, 1.4)


def nameplate():
    t = unreal.AssetImportTask()
    project = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
    t.filename = os.path.join(project, "SourceArt", "Signs", "ceo_nameplate.png")
    t.destination_path, t.destination_name = SIGNS, "T_Sign_CEONameplate"
    t.automated, t.replace_existing, t.save = True, True, True
    tools.import_asset_tasks([t])
    tx = unreal.load_asset(f"{SIGNS}/T_Sign_CEONameplate")
    tx.set_editor_property("srgb", True)
    tx.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI)
    unreal.EditorAssetLibrary.save_loaded_asset(tx)
    m = material("M_Sign_CEONameplate", SIGNS)
    s = mel.create_material_expression(m, unreal.MaterialExpressionTextureSample, -600, 0)
    s.set_editor_property("texture", tx)
    mel.connect_material_property(s, "RGB", MP.MP_BASE_COLOR)
    # brass letters read as metal, the black plate as satin paint
    mel.connect_material_property(s, "R", MP.MP_METALLIC)
    mel.connect_material_property(const(m, 0.35, -300, 300), "", MP.MP_ROUGHNESS)
    return finish(m)


# ------------------------------------------------------------------ meshes
def import_mesh(name, slots):
    t = unreal.AssetImportTask()
    t.filename = os.path.join(FBX, f"{name}.fbx")
    t.destination_path, t.destination_name = DEST, f"kt_furn_ceo_{name}"
    t.automated, t.replace_existing, t.save = True, True, True
    ui = unreal.FbxImportUI()
    ui.import_mesh, ui.import_materials, ui.import_textures, ui.import_animations = True, False, False, False
    ui.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH
    ui.static_mesh_import_data.combine_meshes = True
    ui.static_mesh_import_data.auto_generate_collision = True
    t.options = ui
    tools.import_asset_tasks([t])
    mesh = unreal.load_asset(f"{DEST}/kt_furn_ceo_{name}")
    if mesh is None:
        raise RuntimeError(f"ceo: {name}.fbx did not import")
    for i, sm in enumerate(mesh.get_editor_property("static_materials")):
        slot = str(sm.get_editor_property("material_slot_name"))
        for key, mat in slots.items():
            if slot.startswith(key):
                mesh.set_material(i, mat)
    unreal.EditorAssetLibrary.save_loaded_asset(mesh)
    return mesh


# ------------------------------------------------------------------ level helpers
def on14(t, side, off=HALF):
    """Point t cm along the diagonal wall, off cm out from its centre line on one side."""
    return A[0] + U[0] * t + side[0] * off, A[1] + U[1] * t + side[1] * off


def cube(label, x, y, z0, z1, length, depth, yaw, mat, folder=WALL_FOLDER):
    a = ea.spawn_actor_from_object(unreal.load_asset(CUBE), unreal.Vector(x, y, (z0 + z1) / 2), unreal.Rotator(0.0, 0.0, yaw))
    a.set_actor_scale3d(unreal.Vector(length / 100, depth / 100, (z1 - z0) / 100))
    a.static_mesh_component.set_material(0, unreal.load_asset(mat))
    a.set_actor_label(label)
    a.set_folder_path(folder)
    return a


def on_wall(mesh, label, x, y, z, front, sx=1.0, sz=1.0):
    """A wall piece from ceo_walls_build: it runs along local +X from its origin and faces local +Y."""
    yaw = math.degrees(math.atan2(-front[0], front[1]))
    a = ea.spawn_actor_from_object(mesh, unreal.Vector(x, y, z), unreal.Rotator(0.0, 0.0, yaw))
    a.set_actor_scale3d(unreal.Vector(sx, 1.0, sz))
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    return a


def nudge(prefixes, dx, dy):
    """Move the matching actors standing against Ryan's west and north walls (labels repeat between rooms)."""
    moved = 0
    for a in ea.get_all_level_actors():
        p = a.get_actor_location()
        if not (600 < p.x < 720 and 465 < p.y < 1000):
            continue
        if a.get_actor_label().startswith(prefixes) and unreal.Name("ceo_nudged") not in list(a.tags):
            a.modify()
            p = a.get_actor_location()
            a.set_actor_location(unreal.Vector(p.x + dx, p.y + dy, p.z), False, False)
            a.set_editor_property("tags", list(a.tags) + [unreal.Name("ceo_nudged")])
            moved += 1
    return moved


def run():
    if not FBX or not os.path.isdir(FBX):
        raise RuntimeError("ceo: set CEO_FBX to the folder with ceo_walls_build's .fbx files")
    oak_m, felt = oak(), flat("M_CEO_Felt", (0.012, 0.012, 0.013), 0.95)
    led = flat("M_CEO_LED", (1.0, 0.62, 0.32), 0.5, emissive=40.0)
    grey = flat("M_CEO_Wainscot", (0.16, 0.16, 0.155), 0.42)
    black = unreal.load_asset(FRAME)
    walnut = unreal.load_asset(WALNUT)
    plate = nameplate()
    panel = {"oak": oak_m, "felt": felt, "black": black, "led": led}
    meshes = {k: import_mesh(k, panel) for k in ("slats_d14a", "slats_d14b", "slats_w15", "slats_head")}
    for k in ("wains_w14", "wains_w10", "wains_w16", "wains_d14a", "wains_d14b", "wains_w15"):
        meshes[k] = import_mesh(k, {"paint": grey})
    meshes["door"] = import_mesh("door", {"walnut": walnut, "black": black})

    acts = {a.get_actor_label(): a for a in ea.get_all_level_actors()}
    gone = [k for k in acts if k.startswith(P)
            or (k.startswith("wall_glass_14_") and "dpost" not in k) or k.startswith("wall_glass_15_")]
    for k in gone:
        ea.destroy_actor(acts[k])
    L.append(f"cleared {len(gone)}")

    # 1. solid walls
    for name, t0, t1, z0, z1 in (("wall_a", 0.0, T0, 0, WALL_TOP), ("wall_b", T1, LEN14, 0, WALL_TOP),
                                 ("wall_header", T0, T1, 243.5, WALL_TOP)):
        x, y = on14((t0 + t1) / 2, N_TAYLOR, 0.0)
        cube(P + name, x, y, z0, z1, t1 - t0, 2 * HALF, YAW14, PAINT)
    x, y = on14((T0 + T1) / 2, N_TAYLOR, 0.0)
    cube(P + "door_head", x, y, 240, 243.5, T1 - T0, 17, YAW14, FRAME)
    cube(P + "wall_15", (X15_0 + X15_1) / 2, Y15, 0, WALL_TOP, X15_1 - X15_0, 2 * HALF, 0.0, PAINT)

    # 2. walnut door, open into Ryan's office where the glass leaf hung (hinge on the t = 100 post)
    hinge = on14(T0 + 5.0, N_RYAN, 2.0)
    cx, cy = hinge[0] + N_RYAN[0] * 54.0, hinge[1] + N_RYAN[1] * 54.0
    door_yaw = math.degrees(math.atan2(N_RYAN[1], N_RYAN[0]))
    d = ea.spawn_actor_from_object(meshes["door"], unreal.Vector(cx, cy, 4.0), unreal.Rotator(0.0, 0.0, door_yaw))
    d.set_actor_label(P + "door")
    d.set_folder_path(FOLDER)
    d.set_editor_property("tags", [unreal.Name("door_open")])

    # 4. nameplate on the face that faces Taylor's office when the door is shut (+U while it stands open)
    out = unreal.Vector(U[0], U[1], 0.0)
    right = unreal.Vector(U[1], -U[0], 0.0)              # the right hand of someone reading it (looking along -U)
    cube(P + "nameplate_back", cx + U[0] * 2.4, cy + U[1] * 2.4, 146.0, 154.6, 33.0, 0.3, door_yaw, FRAME, FOLDER)
    a = ea.spawn_actor_from_object(unreal.load_asset(PLANE), unreal.Vector(cx + U[0] * 2.6, cy + U[1] * 2.6, 150.3),
                                   unreal.MathLibrary.make_rot_from_zx(out, right))
    a.set_actor_scale3d(unreal.Vector(0.32, 0.08, 1.0))
    a.static_mesh_component.set_material(0, plate)
    a.set_actor_label(P + "nameplate")
    a.set_folder_path(FOLDER)

    # 3. oak slats on Taylor's side (run along -U there); LED channels sit on the door side of each panel
    # stretched by RAISE (bottoms kept) since Dec 9, so they still run floor to ceiling
    for key, t_start, z, h in (("slats_d14a", 96.5, 0.0, SLAT_H), ("slats_head", 217.0, 241.0, HEAD_H),
                               ("slats_d14b", 319.0, 0.0, SLAT_H)):
        x, y = on14(t_start, N_TAYLOR)
        on_wall(meshes[key], P + key, x, y, z, N_TAYLOR, sz=(h + RAISE) / h)
    on_wall(meshes["slats_w15"], P + "slats_w15", 1481.5, Y15 - HALF, 0.0, (0.0, -1.0), sz=(SLAT_H + RAISE) / SLAT_H)
    # black felt filler where the two slat runs meet in the corner
    cube(P + "slats_corner", 1272.5, Y15 - HALF - 1.1, 0.0, 318.0 + RAISE, 9.0, 2.2, 0.0, "/Game/Materials/CEO/M_CEO_Felt",
         FOLDER)

    # 5. wainscoting inside Ryan's office
    for key, x, y, front in (("wains_w14", 607.5, 1331.5, (1.0, 0.0)), ("wains_w10", 607.5, 472.5, (0.0, 1.0)),
                             ("wains_w16", 1042.5, 472.5, (-1.0, 0.0)), ("wains_w15", 1268.0, Y15 + HALF, (0.0, 1.0))):
        on_wall(meshes[key], P + key, x, y, 0.0, front)
    for key, t_start in (("wains_d14a", 0.0), ("wains_d14b", 223.5)):
        x, y = on14(t_start, N_RYAN)
        on_wall(meshes[key], P + key, x, y, 0.0, N_RYAN)
    n = nudge(("furn_222_", "furn_224_", "book_13_", "book_14_"), 4.5, 0.0)
    n += nudge(("furn_247_",), 0.0, 4.5)
    L.append(f"walls, door, plate, slats, wainscoting placed; {n} shelf/planter/book actors moved off the wall")
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    L.append("saved")


try:
    run()
except Exception:
    import traceback
    L.append(traceback.format_exc())
unreal.log("MCPCEO " + " | ".join(L))
