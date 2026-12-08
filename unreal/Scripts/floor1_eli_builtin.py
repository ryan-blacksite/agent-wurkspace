"""Floor 1: Eli's feature wall (2026-12-08). Ryan: "Make a solid wall behind Elis desk with something like this behind
his wall."

Eli sits on the south side of his desk facing the glass front, so the wall behind him is the south window wall
(wall_window_4, y -1338). The exterior glass, frame and sill stay as they are, so the facade does not change; a
painted solid wall goes in just inside the glass. On it, from blender/bridget/eli_builtin_build.py:
- a 3.18 m walnut and matte-black built-in (open shelves with warm LED strips over closed cabinets), x 1064-1382,
- a tall dark marble panel (black-brown with gold veins, procedural) edged by a vertical warm LED strip, x 1384-1478,
- decor on the shelves: his books (moved off the old bookshelf), ceramic vases, a bronze horse head, his bowl and a
  small plant. The old bookshelf (furn_187) goes; the side table and its decanter set move 16 cm off the wall.

Set ELI_FBX to the folder with eli_builtin_build's .fbx files, then:  py "Scripts/floor1_eli_builtin.py"
Safe to run again.
"""
import os

import unreal

FBX = os.environ.get("ELI_FBX", "")
DEST = "/Game/FurnitureHQ/kt_furn_eli"
MATS = "/Game/Materials/Eli"
CUBE = "/Engine/BasicShapes/Cube"
FOLDER = "Floor1/Rooms/Eli"
P = "elib_"
WALL_Y = -1331.5                    # inner face of the new solid wall
X0, X1 = 1058.0, 1480.0             # between the window frame posts
BI_X = 1064.0                       # built-in back-left corner
SHELF_Z = (95.0, 142.0, 188.0, 234.0, 280.0)   # counter top, then the four shelves
BAYS = ((3, 105), (108, 210), (213, 315))      # bay interiors, cm along the built-in

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
L = []


# ------------------------------------------------------------------ materials
def material(name):
    if not unreal.EditorAssetLibrary.does_directory_exist(MATS):
        unreal.EditorAssetLibrary.make_directory(MATS)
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


def flat(name, rgb, rough, metal=0.0):
    m = material(name)
    mel.connect_material_property(vec(m, rgb, -400, 0), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(const(m, rough, -400, 150), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(const(m, metal, -400, 250), "", MP.MP_METALLIC)
    mel.recompile_material(m)
    unreal.EditorAssetLibrary.save_loaded_asset(m)
    return m


def noise(m, x, y, scale, levels, lo, hi, turb):
    return node(m, unreal.MaterialExpressionNoise, x, y, scale=scale, levels=levels, output_min=lo, output_max=hi,
                turbulence=turb, quality=2, noise_function=unreal.NoiseFunction.NOISEFUNCTION_GRADIENT_ALU)


def marble():
    """Black and brown cloud, thin gold veins (1 - |noise| sharpened); the veins are metallic."""
    m = material("M_Eli_Marble")
    cloud = noise(m, -1400, -300, 0.012, 3, 0.0, 1.0, True)
    base = node(m, unreal.MaterialExpressionLinearInterpolate, -1000, -300)
    mel.connect_material_expressions(vec(m, (0.010, 0.009, 0.009), -1200, -420), "", base, "A")
    mel.connect_material_expressions(vec(m, (0.035, 0.018, 0.009), -1200, -360), "", base, "B")
    mel.connect_material_expressions(cloud, "", base, "Alpha")
    vein = noise(m, -1400, 0, 0.045, 5, -1.0, 1.0, False)
    ab = node(m, unreal.MaterialExpressionAbs, -1200, 0)
    mel.connect_material_expressions(vein, "", ab, "")
    sharp = node(m, unreal.MaterialExpressionMultiply, -1050, 0)
    mel.connect_material_expressions(ab, "", sharp, "A")
    mel.connect_material_expressions(const(m, 45.0, -1200, 80), "", sharp, "B")
    inv = node(m, unreal.MaterialExpressionOneMinus, -900, 0)
    mel.connect_material_expressions(sharp, "", inv, "")
    sat = node(m, unreal.MaterialExpressionSaturate, -780, 0)
    mel.connect_material_expressions(inv, "", sat, "")
    pw = node(m, unreal.MaterialExpressionPower, -650, 0)
    mel.connect_material_expressions(sat, "", pw, "Base")
    mel.connect_material_expressions(const(m, 3.0, -780, 80), "", pw, "Exp")
    col = node(m, unreal.MaterialExpressionLinearInterpolate, -450, -200)
    mel.connect_material_expressions(base, "", col, "A")
    mel.connect_material_expressions(vec(m, (0.75, 0.52, 0.22), -650, -120), "", col, "B")
    mel.connect_material_expressions(pw, "", col, "Alpha")
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    mel.connect_material_property(pw, "", MP.MP_METALLIC)
    rough = node(m, unreal.MaterialExpressionLinearInterpolate, -450, 150)
    mel.connect_material_expressions(const(m, 0.08, -650, 150), "", rough, "A")
    mel.connect_material_expressions(const(m, 0.3, -650, 220), "", rough, "B")
    mel.connect_material_expressions(pw, "", rough, "Alpha")
    mel.connect_material_property(rough, "", MP.MP_ROUGHNESS)
    mel.recompile_material(m)
    unreal.EditorAssetLibrary.save_loaded_asset(m)
    return m


# ------------------------------------------------------------------ meshes
def import_mesh(name, slots):
    t = unreal.AssetImportTask()
    t.filename = os.path.join(FBX, name + ".fbx")
    t.destination_path, t.destination_name = DEST, "kt_furn_eli_" + name
    t.automated, t.replace_existing, t.save = True, True, True
    ui = unreal.FbxImportUI()
    ui.import_mesh, ui.import_materials, ui.import_textures, ui.import_animations = True, False, False, False
    ui.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH
    ui.static_mesh_import_data.combine_meshes = True
    ui.static_mesh_import_data.auto_generate_collision = True
    t.options = ui
    tools.import_asset_tasks([t])
    mesh = unreal.load_asset(f"{DEST}/kt_furn_eli_{name}")
    if mesh is None:
        raise RuntimeError(f"elib: {name}.fbx did not import")
    for i, sm in enumerate(mesh.get_editor_property("static_materials")):
        slot = str(sm.get_editor_property("material_slot_name"))
        for key, mat in slots.items():
            if slot.startswith(key):
                mesh.set_material(i, mat)
    unreal.EditorAssetLibrary.save_loaded_asset(mesh)
    return mesh


def place(mesh, label, x, y, z, yaw=0.0, scale=1.0):
    a = ea.spawn_actor_from_object(mesh, unreal.Vector(x, y, z), unreal.Rotator(0.0, 0.0, yaw))
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    if scale != 1.0:
        a.set_actor_scale3d(unreal.Vector(scale, scale, scale))
    return a


def slab(label, x0, x1, y0, y1, z0, z1, mat):
    a = place(unreal.load_asset(CUBE), label, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)   # cube pivot is central
    a.set_actor_scale3d(unreal.Vector((x1 - x0) / 100, (y1 - y0) / 100, (z1 - z0) / 100))
    a.static_mesh_component.set_material(0, mat)
    return a


def spot(label, x, y, z, target, cd, angle):
    rot = unreal.MathLibrary.find_look_at_rotation(unreal.Vector(x, y, z), unreal.Vector(*target))
    a = ea.spawn_actor_from_class(unreal.SpotLight, unreal.Vector(x, y, z), rot)
    c = a.spot_light_component
    c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    c.set_editor_property("intensity", cd)
    c.set_editor_property("outer_cone_angle", angle)
    c.set_editor_property("inner_cone_angle", angle * 0.6)
    c.set_editor_property("attenuation_radius", 450.0)
    c.set_editor_property("use_temperature", True)
    c.set_editor_property("temperature", 2900.0)
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)


def move_once(a, dx=0.0, dy=0.0, dz=0.0):
    if unreal.Name("elib_moved") in list(a.tags):
        return 0
    a.modify()
    p = a.get_actor_location()
    a.set_actor_location(unreal.Vector(p.x + dx, p.y + dy, p.z + dz), False, False)
    a.set_editor_property("tags", list(a.tags) + [unreal.Name("elib_moved")])
    return 1


def on_shelf(a, bay, level, frac=0.5, depth=16.0):
    """Stand an actor on a shelf: bounds-centred in x at frac of the bay, depth cm off the wall, base on the shelf."""
    c, e = a.get_actor_bounds(False)
    p = a.get_actor_location()
    b0, b1 = BAYS[bay]
    tx = BI_X + b0 + (b1 - b0) * frac
    a.set_actor_location(unreal.Vector(p.x + tx - c.x, p.y + (WALL_Y + depth) - c.y, p.z + SHELF_Z[level] - (c.z - e.z)),
                         False, False)


def run():
    if not FBX or not os.path.isdir(FBX):
        raise RuntimeError("elib: set ELI_FBX to the folder with eli_builtin_build's .fbx files")
    walnut = unreal.load_asset("/Game/Materials/Kitchen/M_Kitchen_Walnut")
    led = unreal.load_asset("/Game/Materials/CEO/M_CEO_LED")
    paint = unreal.load_asset("/Game/Materials/M_Wall_Paint")
    black = flat("M_Eli_MatteBlack", (0.012, 0.012, 0.013), 0.65)
    stone = marble()
    meshes = {
        "eli_builtin": import_mesh("eli_builtin", {"walnut": walnut, "black": black, "led": led}),
        "vase_tall": import_mesh("vase_tall", {"ceramic": flat("M_Eli_Ceramic", (0.62, 0.58, 0.52), 0.35)}),
        "vase_round": import_mesh("vase_round", {"ceramic": flat("M_Eli_CeramicDark", (0.03, 0.03, 0.032), 0.4)}),
        "horse": import_mesh("horse", {"black": black, "bronze": flat("M_Eli_Bronze", (0.42, 0.26, 0.11), 0.35, 1.0)}),
    }
    acts = {a.get_actor_label(): a for a in ea.get_all_level_actors()}
    for k in [k for k in acts if k.startswith(P)]:
        ea.destroy_actor(acts[k])

    # the solid wall, just inside the exterior glass (the pane's inner face is y -1336)
    slab(P + "wall", X0, X1, -1335.5, WALL_Y, 0.0, 320.0, paint)
    place(meshes["eli_builtin"], P + "builtin", BI_X, WALL_Y, 0.0)
    bi_end = BI_X + 318.0
    slab(P + "led_strip", bi_end + 2.0, bi_end + 4.0, WALL_Y, WALL_Y + 1.5, 0.0, 318.0, led)
    slab(P + "marble", bi_end + 6.0, 1478.0, WALL_Y, WALL_Y + 3.0, 0.0, 318.0, stone)

    # old bookshelf out; its books, plus the bowl, onto the new shelves
    old = acts.get("furn_187_kt.furn.shelf.builtin")
    moved = 0
    # two sets share the labels book_11_00..10, so take every actor and split them by internal name
    books = sorted([a for a in ea.get_all_level_actors() if a.get_actor_label().startswith("book_11_")],
                   key=lambda b: b.get_name())
    if old:
        ea.destroy_actor(old)
    low, high = books[:len(books) // 2], books[len(books) // 2:]

    def put(b, cx, z):
        c, e = b.get_actor_bounds(False)
        p = b.get_actor_location()
        b.set_actor_location(unreal.Vector(p.x + cx - c.x, p.y + (WALL_Y + 16.0) - c.y, p.z + z - (c.z - e.z)), False, False)

    for group, bay, level in ((low, 0, 1), (high, 2, 2)):
        upright = [b for b in group if b.get_actor_bounds(False)[1].z >= b.get_actor_bounds(False)[1].x]
        flat_ = [b for b in group if b not in upright]
        b0, b1 = BAYS[bay]
        x = BI_X + b0 + 8.0
        for b in upright:                     # a row of spines
            b.modify()
            ex = b.get_actor_bounds(False)[1].x
            put(b, x + ex, SHELF_Z[level])
            x += 2 * ex + 0.2
            moved += 1
        z = SHELF_Z[level]
        for b in flat_:                       # a small stack after the row
            b.modify()
            e = b.get_actor_bounds(False)[1]
            put(b, x + 4.0 + 12.0, z)
            z += 2 * e.z
            moved += 1
        if bay == 2:                          # right-align the second set in its bay
            shift = (BI_X + b1 - 8.0) - (x + 4.0 + 24.0 if flat_ else x)
            for b in group:
                p = b.get_actor_location()
                b.set_actor_location(unreal.Vector(p.x + shift, p.y, p.z), False, False)
    bowl = acts.get("prop_25_table")
    if bowl:
        bowl.modify()
        on_shelf(bowl, 1, 2)
        moved += 1

    # decor
    on_shelf(place(meshes["horse"], P + "horse", 0, 0, 0, 25.0), 1, 1, 0.5, 18.0)
    on_shelf(place(meshes["vase_round"], P + "vase_round_0", 0, 0, 0), 2, 1, 0.35)
    on_shelf(place(meshes["vase_round"], P + "vase_round_1", 0, 0, 0, 0.0, 0.7), 0, 3, 0.7)
    on_shelf(place(meshes["vase_tall"], P + "vase_tall_0", 0, 0, 0), 0, 2, 0.5)
    on_shelf(place(meshes["vase_tall"], P + "vase_tall_1", 0, 0, 0, 0.0, 0.8), 2, 3, 0.3)
    plant = unreal.load_asset("/Game/FurnitureHQ/kt_decor_plant_small/kt_decor_plant_small/StaticMeshes/kt_decor_plant_small")
    if plant:
        a = place(plant, P + "plant", 0, 0, 0)
        h = a.get_actor_bounds(False)[1].z * 2
        if h > 40.0:
            a.set_actor_scale3d(unreal.Vector(40.0 / h, 40.0 / h, 40.0 / h))
        on_shelf(a, 1, 3, 0.5, 18.0)
    on_shelf(place(meshes["vase_round"], P + "vase_round_2", 0, 0, 0, 0.0, 0.8), 2, 0, 0.75, 20.0)

    # side table and decanter set off the new cabinets
    for k in ("furn_200_kt.furn.table.side", "eli_tray", "eli_decanter", "eli_rocks_0", "eli_rocks_1"):
        if k in acts:
            moved += move_once(acts[k], dy=16.0)

    spot(P + "light_marble", 1433.0, -1240.0, 305.0, (1433.0, WALL_Y, 120.0), 14.0, 28.0)
    spot(P + "light_builtin", 1223.0, -1215.0, 305.0, (1223.0, WALL_Y, 150.0), 18.0, 50.0)
    L.append(f"wall, built-in, marble, LED, decor placed; moved {moved}; books {len(low)}+{len(high)}")
    if len(books) != 17:                      # the old bookshelf held 6 + 11
        L.append(f"WARNING expected 17 books, found {len(books)}")
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    L.append("saved")


try:
    run()
except Exception:
    import traceback
    L.append(traceback.format_exc())
unreal.log("MCPELIB " + " | ".join(L))
