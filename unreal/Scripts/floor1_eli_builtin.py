"""Floor 1: Eli's feature wall (2026-12-08). Ryan: "Make a solid wall behind Elis desk with something like this behind
his wall."

Eli sits on the south side of his desk facing the glass front, so the wall behind him is the south window wall
(wall_window_4, y -1338). The exterior glass, frame and sill stay as they are, so the facade does not change; a
painted solid wall goes in just inside the glass. On it, from blender/bridget/eli_builtin_build.py:
- a built-in after Ryan's photo (office-reference/eli-wall.png in blacksite-comms), x 1064-1385: open shelves with walnut
  backs, matte black uprights and shelves and a warm LED strip under each, closed black upper cabinets, base cabinets
  with a walnut pair in the middle, and a full-height walnut column,
- a vertical warm LED strip, then a tall dark marble slab (charcoal, diagonal bronze streaks, fine gold veins;
  procedural M_Eli_Marble), x 1385-1478,
- decor on the shelves: his books (moved off the old bookshelf), ceramic vases, a black-bronze horse statue, his bowl and a
  small plant. The old bookshelf (furn_187) goes; the side table and its decanter set move 16 cm off the wall.

Set ELI_FBX to the folder with eli_builtin_build's .fbx files, then:  py "Scripts/floor1_eli_builtin.py"
Safe to run again.
Heights updated Dec 9 for the 3.8 m storeys (walls to 380, ceiling items and lights +25).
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
SHELF_Z = (95.0, 138.0, 183.0, 228.0)          # counter top, then the three shelves (upper cabinets from 270)
BAYS = ((3, 89), (92, 178), (181, 267))        # bay interiors, cm along the built-in
# Dec 9 height change (tower_levels.py): storeys 320 -> 380, walls run up into the roof slab to 380
WALL_TOP = 380.0                    # was 320
RAISE = 60.0                        # pieces reaching the old ceiling keep their bottom and grow this much
LIGHT_SHIFT = 25.0                  # lights at 240+ moved up this much
BUILTIN_H = 318.0                   # eli_builtin's height as built (eli_builtin_build.py H); stretched by RAISE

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


def noise(m, x, y, scale, levels, lo, hi, turb, pos=None):
    n = node(m, unreal.MaterialExpressionNoise, x, y, scale=scale, levels=levels, output_min=lo, output_max=hi,
             turbulence=turb, quality=2, noise_function=unreal.NoiseFunction.NOISEFUNCTION_GRADIENT_ALU)
    if pos is not None:
        # the pin is named "World Position"; "Position" connects nothing and fails silently (fixed Dec 9)
        if not mel.connect_material_expressions(pos, "", n, "World Position"):
            raise RuntimeError("noise: position input not connected")
    return n


def ridge(m, src, k, p, x, y):
    """1 - |n| * k, clamped, to the power p: a thin bright line where the noise crosses zero."""
    ab = node(m, unreal.MaterialExpressionAbs, x, y)
    mel.connect_material_expressions(src, "", ab, "")
    mul = node(m, unreal.MaterialExpressionMultiply, x + 120, y)
    mel.connect_material_expressions(ab, "", mul, "A")
    mel.connect_material_expressions(const(m, k, x, y + 80), "", mul, "B")
    inv = node(m, unreal.MaterialExpressionOneMinus, x + 240, y)
    mel.connect_material_expressions(mul, "", inv, "")
    sat = node(m, unreal.MaterialExpressionSaturate, x + 360, y)
    mel.connect_material_expressions(inv, "", sat, "")
    pw = node(m, unreal.MaterialExpressionPower, x + 480, y)
    mel.connect_material_expressions(sat, "", pw, "Base")
    mel.connect_material_expressions(const(m, p, x + 360, y + 80), "", pw, "Exp")
    return pw


def lerp(m, a, b, alpha, x, y):
    n = node(m, unreal.MaterialExpressionLinearInterpolate, x, y)
    for src, pin in ((a, "A"), (b, "B"), (alpha, "Alpha")):
        mel.connect_material_expressions(src, "", n, pin)
    return n


def marble():
    """Dark charcoal slab with broad diagonal bronze-brown streaks and fine gold veins (eli-wall.png). The noise
    is fed a sheared world position, (x + z, y, (z - x) / 4), so the veining runs on the diagonal."""
    m = material("M_Eli_Marble")
    wp = node(m, unreal.MaterialExpressionWorldPosition, -2400, 0)
    mx, my, mz = (node(m, unreal.MaterialExpressionComponentMask, -2200, 120 * i, r=i == 0, g=i == 1, b=i == 2)
                  for i in range(3))
    for c in (mx, my, mz):
        mel.connect_material_expressions(wp, "", c, "")
    u = node(m, unreal.MaterialExpressionAdd, -2000, 0)
    mel.connect_material_expressions(mx, "", u, "A")
    mel.connect_material_expressions(mz, "", u, "B")
    d = node(m, unreal.MaterialExpressionSubtract, -2000, 240)
    mel.connect_material_expressions(mz, "", d, "A")
    mel.connect_material_expressions(mx, "", d, "B")
    v = node(m, unreal.MaterialExpressionMultiply, -1880, 240)
    mel.connect_material_expressions(d, "", v, "A")
    mel.connect_material_expressions(const(m, 0.15, -2000, 320), "", v, "B")
    uv = node(m, unreal.MaterialExpressionAppendVector, -1760, 60)
    mel.connect_material_expressions(u, "", uv, "A")
    mel.connect_material_expressions(my, "", uv, "B")
    pos = node(m, unreal.MaterialExpressionAppendVector, -1640, 120)
    mel.connect_material_expressions(uv, "", pos, "A")
    mel.connect_material_expressions(v, "", pos, "B")

    # 2026-12-08: toned down after Ryan/Eli found it too orange. eli-wall.png is a near-black charcoal with broad
    # grey-taupe diagonal bands and thin pale veins, mostly neutral; the old brown cloud/streaks and metallic gold
    # veins under the warm spot read orange. Neutral greys now, a hint of warmth only in the bands, veins not metal.
    cloud = noise(m, -1400, -500, 0.008, 3, 0.0, 1.0, True, pos)
    base = lerp(m, vec(m, (0.013, 0.013, 0.014), -1200, -620), vec(m, (0.030, 0.029, 0.028), -1200, -560), cloud,
                -1000, -500)
    streak = ridge(m, noise(m, -1400, -200, 0.006, 3, -1.0, 1.0, False, pos), 3.0, 1.6, -1250, -200)
    streak_a = node(m, unreal.MaterialExpressionMultiply, -650, -200)
    mel.connect_material_expressions(streak, "", streak_a, "A")
    mel.connect_material_expressions(const(m, 0.75, -760, -120), "", streak_a, "B")
    body = lerp(m, base, vec(m, (0.105, 0.098, 0.090), -760, -300), streak_a, -500, -350)
    vein = ridge(m, noise(m, -1400, 150, 0.02, 4, -1.0, 1.0, False, pos), 60.0, 4.0, -1250, 150)
    col = lerp(m, body, vec(m, (0.36, 0.34, 0.31), -650, 60), vein, -300, -150)
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    # explicit 0: leaving Metallic unwired kept a stale link to the old vein node and broke the compile
    mel.connect_material_property(const(m, 0.0, -500, 180), "", MP.MP_METALLIC)
    rough = lerp(m, const(m, 0.2, -500, 250), const(m, 0.35, -500, 320), vein, -300, 250)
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
    ui.static_mesh_import_data.normal_import_method = unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS   # keep Blender's smooth normals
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
    if unreal.EditorAssetLibrary.does_asset_exist(f"{MATS}/M_Eli_Bronze"):      # the first horse's material
        unreal.EditorAssetLibrary.delete_asset(f"{MATS}/M_Eli_Bronze")
    meshes = {
        "eli_builtin": import_mesh("eli_builtin", {"walnut": walnut, "black": black, "led": led}),
        "vase_tall": import_mesh("vase_tall", {"ceramic": flat("M_Eli_Ceramic", (0.70, 0.67, 0.61), 0.14)}),   # glazed white
        "vase_round": import_mesh("vase_round", {"ceramic": flat("M_Eli_CeramicDark", (0.018, 0.018, 0.02), 0.22)}),   # glazed black
        "horse": import_mesh("horse", {"black": black, "horse": flat("M_Eli_HorseBronze", (0.09, 0.065, 0.04), 0.28, 1.0)}),
    }
    acts = {a.get_actor_label(): a for a in ea.get_all_level_actors()}
    for k in [k for k in acts if k.startswith(P)]:
        ea.destroy_actor(acts[k])

    # the solid wall, just inside the exterior glass (the pane's inner face is y -1336)
    slab(P + "wall", X0, X1, -1335.5, WALL_Y, 0.0, WALL_TOP, paint)
    bi = place(meshes["eli_builtin"], P + "builtin", BI_X, WALL_Y, 0.0)
    bi.set_actor_scale3d(unreal.Vector(1.0, 1.0, (BUILTIN_H + RAISE) / BUILTIN_H))   # bottom at 0 stays put
    bi_end = BI_X + 321.0                    # 270 shelving + 50 walnut column, bevels
    slab(P + "led_strip", bi_end + 1.0, bi_end + 3.0, WALL_Y, WALL_Y + 1.5, 0.0, 318.0 + RAISE, led)
    slab(P + "marble", bi_end + 4.0, 1478.0, WALL_Y, WALL_Y + 3.0, 0.0, 318.0 + RAISE, stone)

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
    on_shelf(place(meshes["horse"], P + "horse", 0, 0, 0, 90.0), 1, 1, 0.5, 18.0)   # side-on
    on_shelf(place(meshes["vase_round"], P + "vase_round_0", 0, 0, 0), 2, 1, 0.35)
    on_shelf(place(meshes["vase_round"], P + "vase_round_1", 0, 0, 0, 0.0, 0.7), 0, 3, 0.7)
    on_shelf(place(meshes["vase_tall"], P + "vase_tall_0", 0, 0, 0), 0, 2, 0.5)
    on_shelf(place(meshes["vase_tall"], P + "vase_tall_1", 0, 0, 0, 0.0, 0.8), 2, 3, 0.3)
    plant = unreal.load_asset("/Game/FurnitureHQ/kt_decor_plant_small/kt_decor_plant_small/StaticMeshes/kt_decor_plant_small")
    if plant:
        a = place(plant, P + "plant", 0, 0, 0)
        h = a.get_actor_bounds(False)[1].z * 2
        if h > 34.0:
            a.set_actor_scale3d(unreal.Vector(34.0 / h, 34.0 / h, 34.0 / h))
        on_shelf(a, 1, 3, 0.5, 18.0)
    on_shelf(place(meshes["vase_round"], P + "vase_round_2", 0, 0, 0, 0.0, 0.8), 2, 0, 0.75, 20.0)

    # side table and decanter set off the new cabinets
    for k in ("furn_200_kt.furn.table.side", "eli_tray", "eli_decanter", "eli_rocks_0", "eli_rocks_1"):
        if k in acts:
            moved += move_once(acts[k], dy=16.0)

    # moved up with the ceiling on Dec 9 without turning: the aim points move up with them
    spot(P + "light_marble", 1433.0, -1240.0, 305.0 + LIGHT_SHIFT, (1433.0, WALL_Y, 120.0 + LIGHT_SHIFT), 14.0, 28.0)
    spot(P + "light_builtin", 1199.0, -1200.0, 305.0 + LIGHT_SHIFT, (1199.0, WALL_Y, 110.0 + LIGHT_SHIFT), 8.0, 45.0)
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
