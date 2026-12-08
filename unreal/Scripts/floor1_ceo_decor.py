"""Floor 1: Ryan's office decor (2026-12-08).

Ryan: "Maybe a wet bar with some glasses and fancy beverages in the CEO's? Maybe a nice waffletree [hall tree] ...
Maybe one of those electric fireplaces with the blue lighting strips in the CEO's?" and "a little zen like waterfall
... Nice lights on it with plants on each side of it." Modern look, dark accents with warm in-wall lighting.

- Zen waterfall on the north wall (centre x 825), a floor planter each side (furn_247 and furn_246, moved), a warm
  spotlight washing it from the ceiling.
- Wet bar on the wall shared with Taylor (y 797.5): walnut and black quartz back bar with a bar sink, a tray with a
  whisky decanter, gin and red wine, champagne in an ice bucket, rocks and wine glasses. The canvas that hung on the
  north wall moves above it.
- Hall tree on the diagonal wall just inside the door, between the doorway and the wet bar.
- Linear electric fireplace with blue LED ember strips, set in a black stone feature wall on the west wall under the
  FLY logo (which moves forward onto it), with warm LED lines down both edges of the feature wall.

Meshes come from blender/bridget/ceo_decor_build.py; set CEO_DECOR_FBX to its output folder. Run after
floor1_ceo_walls.py:  py "Scripts/floor1_ceo_decor.py"   Safe to run again.
"""
import math
import os

import unreal

FBX = os.environ.get("CEO_DECOR_FBX", "")
DEST = "/Game/FurnitureHQ/kt_furn_ceo"
MATS = "/Game/Materials/CEO"
CUBE = "/Engine/BasicShapes/Cube"
FOLDER = "Floor1/Rooms/CEO"
P = "ceod_"
PLASTER = "/Game/Fab/Megascans/Surfaces/Painted_Plaster_pjBoU0"

A, YAW14 = (1050.0, 550.0), 47.49
U = (math.cos(math.radians(YAW14)), math.sin(math.radians(YAW14)))
N_RYAN = (-U[1], U[0])
WAINS = 4.5                        # wainscoting depth off the wall

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
L = []


# ------------------------------------------------------------------ materials
def material(name):
    m = unreal.load_asset(f"{MATS}/{name}") or tools.create_asset(name, MATS, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    return m


def node(m, cls, x, y, **props):
    n = mel.create_material_expression(m, cls, x, y)
    for k, v in props.items():
        n.set_editor_property(k, v)
    return n


def const(m, v, x, y):
    return node(m, unreal.MaterialExpressionConstant, x, y, r=v)


def vec(m, rgb, x, y):
    return node(m, unreal.MaterialExpressionConstant3Vector, x, y, constant=unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))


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
        e = node(m, unreal.MaterialExpressionMultiply, -200, 350)
        mel.connect_material_expressions(c, "", e, "A")
        mel.connect_material_expressions(const(m, emissive, -400, 400), "", e, "B")
        mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    return finish(m)


def tex(folder, suffix):
    for p in unreal.EditorAssetLibrary.list_assets(folder, recursive=True):
        if p.rsplit(".", 1)[-1].endswith(suffix):
            return unreal.load_asset(p)
    raise RuntimeError(f"ceo decor: no {suffix} texture in {folder}")


def panned(m, t, speed, tiling, x, y, kind=None):
    tc = node(m, unreal.MaterialExpressionTextureCoordinate, x - 500, y, u_tiling=tiling[0], v_tiling=tiling[1])
    pn = node(m, unreal.MaterialExpressionPanner, x - 300, y, speed_x=speed[0], speed_y=speed[1])
    mel.connect_material_expressions(tc, "", pn, "Coordinate")
    s = node(m, unreal.MaterialExpressionTextureSample, x, y, texture=t)
    if kind:
        s.set_editor_property("sampler_type", kind)
    mel.connect_material_expressions(pn, "", s, "UVs")
    return s


def flame():
    """Electric-fire flames: two rising, drifting plaster-noise layers multiplied, fading out towards the top."""
    m = material("M_CEO_Flame")
    t = tex(PLASTER, "_B")
    a = panned(m, t, (0.02, 0.45), (5.0, 0.6), -900, -200)
    b = panned(m, t, (-0.03, 0.7), (9.0, 0.9), -900, 150)
    mul = node(m, unreal.MaterialExpressionMultiply, -600, 0)
    mel.connect_material_expressions(a, "R", mul, "A")
    mel.connect_material_expressions(b, "G", mul, "B")
    pw = node(m, unreal.MaterialExpressionPower, -450, 0)
    mel.connect_material_expressions(mul, "", pw, "Base")
    mel.connect_material_expressions(const(m, 2.5, -600, 120), "", pw, "Exp")
    # height mask: strong at the bed (V = 1 at the bottom of the plane), gone by the top
    tc = node(m, unreal.MaterialExpressionTextureCoordinate, -900, 400)
    mask = node(m, unreal.MaterialExpressionComponentMask, -700, 400, r=False, g=True, b=False, a=False)
    mel.connect_material_expressions(tc, "", mask, "")
    sq = node(m, unreal.MaterialExpressionPower, -550, 400)
    mel.connect_material_expressions(mask, "", sq, "Base")
    mel.connect_material_expressions(const(m, 2.0, -700, 520), "", sq, "Exp")
    shaped = node(m, unreal.MaterialExpressionMultiply, -300, 100)
    mel.connect_material_expressions(pw, "", shaped, "A")
    mel.connect_material_expressions(sq, "", shaped, "B")
    col = node(m, unreal.MaterialExpressionMultiply, -150, 100)
    mel.connect_material_expressions(shaped, "", col, "A")
    mel.connect_material_expressions(vec(m, (60.0, 22.0, 4.0), -300, 250), "", col, "B")
    mel.connect_material_property(col, "", MP.MP_EMISSIVE_COLOR)
    mel.connect_material_property(vec(m, (0.0, 0.0, 0.0), -150, -100), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(const(m, 1.0, -150, 300), "", MP.MP_ROUGHNESS)
    return finish(m)


def water():
    """A thin sheet of water running down dark slate: glossy, with a ripple normal sliding down the face."""
    m = material("M_CEO_Water")
    n = panned(m, tex(PLASTER, "_N"), (0.0, 0.55), (2.0, 5.0), -600, 200, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    mel.connect_material_property(n, "RGB", MP.MP_NORMAL)
    mel.connect_material_property(vec(m, (0.025, 0.032, 0.04), -400, -100), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(const(m, 0.04, -400, 0), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(const(m, 1.0, -400, 80), "", MP.MP_SPECULAR)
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
    ui.static_mesh_import_data.normal_import_method = unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS   # keep Blender's smooth normals
    t.options = ui
    tools.import_asset_tasks([t])
    mesh = unreal.load_asset(f"{DEST}/kt_furn_ceo_{name}")
    if mesh is None:
        raise RuntimeError(f"ceo decor: {name}.fbx did not import")
    for i, sm in enumerate(mesh.get_editor_property("static_materials")):
        slot = str(sm.get_editor_property("material_slot_name"))
        hit = [mat for key, mat in slots.items() if slot.startswith(key)]
        if hit:
            mesh.set_material(i, hit[0])
        else:
            L.append(f"{name}: slot {slot} unmapped")
    unreal.EditorAssetLibrary.save_loaded_asset(mesh)
    return mesh


def yaw_for(front):
    return math.degrees(math.atan2(-front[0], front[1]))


def place(mesh, label, x, y, z, front, folder=FOLDER):
    a = ea.spawn_actor_from_object(mesh, unreal.Vector(x, y, z), unreal.Rotator(0.0, 0.0, yaw_for(front)))
    a.set_actor_label(label)
    a.set_folder_path(folder)
    return a


def cube(label, x0, x1, y0, y1, z0, z1, mat):
    a = ea.spawn_actor_from_object(unreal.load_asset(CUBE), unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    a.set_actor_scale3d(unreal.Vector((x1 - x0) / 100, (y1 - y0) / 100, (z1 - z0) / 100))
    a.static_mesh_component.set_material(0, mat)
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    return a


def move_once(a, x=None, y=None, dx=0.0, dy=0.0, dz=0.0, tag="ceod_moved"):
    """Move an existing actor to an absolute x/y (or by a delta) the first time this script runs."""
    if unreal.Name(tag) in list(a.tags):
        return False
    a.modify()
    p = a.get_actor_location()
    c, _ = a.get_actor_bounds(False)       # x / y place the footprint centre, whatever the pivot
    if x is not None:
        dx = x - c.x
    if y is not None:
        dy = y - c.y
    a.set_actor_location(unreal.Vector(p.x + dx, p.y + dy, p.z + dz), False, False)
    a.set_editor_property("tags", list(a.tags) + [unreal.Name(tag)])
    return True


def spot(label, x, y, z, target, cd, angle):
    rot = unreal.MathLibrary.find_look_at_rotation(unreal.Vector(x, y, z), unreal.Vector(*target))
    a = ea.spawn_actor_from_class(unreal.SpotLight, unreal.Vector(x, y, z), rot)
    c = a.spot_light_component
    c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    c.set_editor_property("intensity", cd)
    c.set_editor_property("outer_cone_angle", angle)
    c.set_editor_property("inner_cone_angle", angle * 0.6)
    c.set_editor_property("attenuation_radius", 500.0)
    c.set_editor_property("use_temperature", True)
    c.set_editor_property("temperature", 2900.0)
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    return a


def run():
    if not FBX or not os.path.isdir(FBX):
        raise RuntimeError("ceo decor: set CEO_DECOR_FBX to the folder with ceo_decor_build's .fbx files")
    ld = unreal.load_asset
    black, walnut, steel = ld("/Game/Materials/M_Frame"), ld("/Game/Materials/Kitchen/M_Kitchen_Walnut"), ld("/Game/Materials/Kitchen/M_Kitchen_Stainless")
    glass, led = ld("/Game/Materials/M_Glass"), ld(f"{MATS}/M_CEO_LED")
    stone = flat("M_CEO_BlackQuartz", (0.018, 0.018, 0.02), 0.12)
    mats = {"black": black, "walnut": walnut, "steel": steel, "glass_green": flat("M_CEO_GreenGlass", (0.015, 0.07, 0.03), 0.05),
            "glass": glass, "led": led, "stone": stone,
            "liq_amber": flat("M_CEO_Whisky", (0.33, 0.11, 0.015), 0.05), "liq_red": flat("M_CEO_RedWine", (0.08, 0.0, 0.012), 0.05),
            "gold": flat("M_CEO_Gold", (0.85, 0.62, 0.3), 0.3, 1.0), "label": flat("M_CEO_Label", (0.78, 0.75, 0.66), 0.6),
            "flame": flame(), "blue": flat("M_CEO_BlueLED", (0.08, 0.3, 1.0), 0.5, emissive=30.0),
            "slate": flat("M_CEO_Slate", (0.03, 0.032, 0.035), 0.75), "water": water(),
            "pebble": flat("M_CEO_Pebble", (0.3, 0.29, 0.27), 0.55)}
    names = ("wetbar", "bottle_wine", "bottle_champagne", "decanter", "bottle_gin", "glass_rocks", "glass_wine",
             "ice_bucket", "tray", "hall_tree", "fireplace", "waterfall")
    mesh = {n: import_mesh(n, mats) for n in names}

    acts = {a.get_actor_label(): a for a in ea.get_all_level_actors()}
    gone = [k for k in acts if k.startswith(P)]
    for k in gone:
        ea.destroy_actor(acts[k])

    # waterfall on the north wall, a planter each side
    wy = 472.5 + WAINS
    place(mesh["waterfall"], P + "waterfall", 825.0, wy, 0.0, (0.0, 1.0))
    moved = 0
    moved += move_once(acts["furn_247_kt.furn.planter.floor"], x=725.0, y=wy + 46.0)
    moved += move_once(acts["furn_246_kt.furn.planter.floor"], x=925.0, y=wy + 46.0)
    spot(P + "light_waterfall", 825.0, 620.0, 305.0, (825.0, wy, 110.0), 40.0, 32.0)

    # wet bar on the Taylor wall, art above it
    by = 797.5 + WAINS + 25.0
    bx = 1375.0
    place(mesh["wetbar"], P + "wetbar", bx, by, 0.0, (0.0, 1.0))
    top = 92.0
    items = [("tray", -45, 10, 0.0), ("decanter", -55, 12, 0.6), ("bottle_wine", -62, 17, 0.6), ("bottle_gin", -38, 14, 0.6),
             ("ice_bucket", 12, 8, 0.0), ("bottle_champagne", 12, 8, 3.0), ("glass_rocks", -40, -6, 0.6),
             ("glass_rocks", -50, -9, 0.6), ("glass_wine", -8, -4, 0.0), ("glass_wine", 2, -8, 0.0)]
    for i, (k, x, y, dz) in enumerate(items):
        place(mesh[k], f"{P}bar_{k}_{i}", bx + x, by - y, top + dz, (0.0, 1.0))
    moved += move_once(acts["art_office_ryan_0_canvas_field"], dx=bx - 845.0, dy=797.5 - 472.5, dz=30.0)

    # hall tree inside the door, on the diagonal wall between the doorway and the wet bar (clear of the open leaf)
    t = 274.0
    off = 7.5 + WAINS + 19.5
    place(mesh["hall_tree"], P + "hall_tree", A[0] + U[0] * t + N_RYAN[0] * off, A[1] + U[1] * t + N_RYAN[1] * off, 0.0, N_RYAN)

    # fireplace feature wall on the west wall: black quartz round a 152 x 46 opening at z 38..84, centre y 1130
    fx0, fx1 = 607.5, 621.5
    y0, y1, oy0, oy1, oz0, oz1 = 1020.0, 1240.0, 1054.0, 1206.0, 38.0, 84.0
    cube(P + "feature_l", fx0, fx1, y0, oy0, 0, 320, stone)
    cube(P + "feature_r", fx0, fx1, oy1, y1, 0, 320, stone)
    cube(P + "feature_b", fx0, fx1, oy0, oy1, 0, oz0, stone)
    cube(P + "feature_t", fx0, fx1, oy0, oy1, oz1, 320, stone)
    for i, y in enumerate((y0 - 0.8, y1 + 0.8)):
        cube(f"{P}feature_led{i}", fx0, fx1 + 0.4, y - 0.6, y + 0.6, 2, 318, led)
    place(mesh["fireplace"], P + "fireplace", fx1, (oy0 + oy1) / 2, oz0, (1.0, 0.0))
    for k in ("brand_FLY_0_panel", "brand_FLY_0_logo"):
        if k in acts:
            moved += move_once(acts[k], dx=fx1 - 608.0)
    L.append(f"placed waterfall, wet bar ({len(items)} pieces), hall tree, fireplace wall; moved {moved}")
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    L.append("saved")


try:
    run()
except Exception:
    import traceback
    L.append(traceback.format_exc())
unreal.log("MCPCEOD " + " | ".join(L))
