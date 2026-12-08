"""Floor 1 kitchen (2026-12-07, Ryan's list): a fridge, a sink in the window counter, and a round nook table with four
brown chairs in place of the stone island and the three office guest chairs that stood at it.

The meshes come from blender/bridget/kitchen_build.py (fridge.fbx, sink.fbx, table.fbx, chair.fbx); set KITCHEN_FBX to
the folder holding them. Run inside the editor with WurkitOffice open:  py "Scripts/floor1_kitchen.py"
Safe to run again: it re-imports the meshes and rebuilds what it placed.

Layout (UE cm): the counter runs along the street-side window at x -1474..-1410. The fridge stands at its stairwell end
(y 340..431) with its back to the window; the counter now starts at y 436 and is rebuilt from five boxes round an
undermount sink cutout centred at y 600. The table sits at (-1240, 615) with a chair on each side.
"""
import math
import os

import unreal

FBX = os.environ.get("KITCHEN_FBX", "")
DEST = "/Game/FurnitureHQ/kt_furn_kitchen"
MATS = "/Game/Materials/Kitchen"
FOLDER = "Floor1/Furniture"
CUBE = "/Engine/BasicShapes/Cube"
COUNTER_MAT = "/Game/Materials/M_Floor_Wood"
DARK = "/Game/Materials/M_Frame"
WOOD_TEX = "/Game/Fab/Megascans/Surfaces/Wooden_Floor_wdipfjw"

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
L = []


# ------------------------------------------------------------------ materials
def material(name):
    path = f"{MATS}/{name}"
    m = unreal.load_asset(path)
    if m is None:
        m = tools.create_asset(name, MATS, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    return m


def node(m, cls, x, y):
    return mel.create_material_expression(m, cls, x, y)


def const(m, v, x, y):
    n = node(m, unreal.MaterialExpressionConstant, x, y)
    n.set_editor_property("r", v)
    return n


def vec(m, rgb, x, y):
    n = node(m, unreal.MaterialExpressionConstant3Vector, x, y)
    n.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    return n


def tex(folder, suffix):
    for p in unreal.EditorAssetLibrary.list_assets(folder, recursive=True):
        if p.rsplit(".", 1)[-1].endswith(suffix):
            return unreal.load_asset(p)
    raise RuntimeError(f"kitchen: no {suffix} texture in {folder}")


def sample(m, t, uv, x, y, kind=None):
    s = node(m, unreal.MaterialExpressionTextureSample, x, y)
    s.set_editor_property("texture", t)
    if kind:
        s.set_editor_property("sampler_type", kind)
    mel.connect_material_expressions(uv, "", s, "UVs")
    return s


def walnut():
    """Walnut from the Megascans wooden-floor scan: the meshes are unwrapped with U along the grain, in metres."""
    m = material("M_Kitchen_Walnut")
    tc = node(m, unreal.MaterialExpressionTextureCoordinate, -1200, 0)
    tc.set_editor_property("u_tiling", 0.5)
    tc.set_editor_property("v_tiling", 0.5)
    base = sample(m, tex(WOOD_TEX, "_B"), tc, -900, -200)
    d = node(m, unreal.MaterialExpressionDesaturation, -650, -200)
    mel.connect_material_expressions(base, "RGB", d, "")
    mel.connect_material_expressions(const(m, 0.55, -850, -60), "", d, "Fraction")
    tint = node(m, unreal.MaterialExpressionMultiply, -450, -200)
    mel.connect_material_expressions(d, "", tint, "A")
    mel.connect_material_expressions(vec(m, WALNUT_TINT, -650, -320), "", tint, "B")
    mel.connect_material_property(tint, "", MP.MP_BASE_COLOR)
    orm = sample(m, tex(WOOD_TEX, "_ORM"), tc, -900, 150, unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
    r = node(m, unreal.MaterialExpressionMultiply, -450, 150)
    mel.connect_material_expressions(orm, "G", r, "A")
    mel.connect_material_expressions(const(m, 1.0, -650, 260), "", r, "B")
    floor_ = node(m, unreal.MaterialExpressionMax, -300, 150)       # an oiled finish, not a lacquer gloss
    mel.connect_material_expressions(r, "", floor_, "A")
    mel.connect_material_expressions(const(m, 0.5, -450, 300), "", floor_, "B")
    mel.connect_material_property(floor_, "", MP.MP_ROUGHNESS)
    nrm = sample(m, tex(WOOD_TEX, "_N"), tc, -900, 400, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    mel.connect_material_property(nrm, "RGB", MP.MP_NORMAL)
    mel.recompile_material(m)
    unreal.EditorAssetLibrary.save_loaded_asset(m, False)
    return m


def stainless():
    """Appliance stainless: M_Steel's world-mapped aluminium scan reads as speckled stone at fridge size, so a plain
    satin metal instead."""
    m = material("M_Kitchen_Stainless")
    mel.connect_material_property(vec(m, (0.80, 0.80, 0.79), -400, -150), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(const(m, 1.0, -400, -50), "", MP.MP_METALLIC)
    mel.connect_material_property(const(m, 0.36, -400, 50), "", MP.MP_ROUGHNESS)
    mel.recompile_material(m)
    unreal.EditorAssetLibrary.save_loaded_asset(m, False)
    return m


def leather():
    m = material("M_Kitchen_Leather")
    mel.connect_material_property(vec(m, LEATHER_RGB, -400, -100), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(const(m, 0.48, -400, 50), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(const(m, 0.45, -400, 150), "", MP.MP_SPECULAR)
    mel.recompile_material(m)
    unreal.EditorAssetLibrary.save_loaded_asset(m, False)
    return m


WALNUT_TINT = (0.42, 0.24, 0.14)
LEATHER_RGB = (0.20, 0.085, 0.034)


# ------------------------------------------------------------------ meshes
def import_mesh(name, slots):
    t = unreal.AssetImportTask()
    t.filename = os.path.join(FBX, f"{name}.fbx")
    t.destination_path, t.destination_name = DEST, f"kt_furn_kitchen_{name}"
    t.automated, t.replace_existing, t.save = True, True, True
    ui = unreal.FbxImportUI()
    ui.import_mesh, ui.import_materials, ui.import_textures, ui.import_animations = True, False, False, False
    ui.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH
    ui.static_mesh_import_data.combine_meshes = True
    ui.static_mesh_import_data.auto_generate_collision = True
    t.options = ui
    tools.import_asset_tasks([t])
    mesh = unreal.load_asset(f"{DEST}/kt_furn_kitchen_{name}")
    if mesh is None:
        raise RuntimeError(f"kitchen: {name}.fbx did not import")
    # slots by the Blender material names
    for i, sm in enumerate(mesh.get_editor_property("static_materials")):
        slot = str(sm.get_editor_property("material_slot_name"))
        for key, mat in slots.items():
            if slot.startswith(key):
                mesh.set_material(i, mat)
    unreal.EditorAssetLibrary.save_loaded_asset(mesh)
    b = mesh.get_bounding_box()
    L.append(f"{name} {b.max.x - b.min.x:.0f}x{b.max.y - b.min.y:.0f}x{b.max.z - b.min.z:.0f} y {b.min.y:.0f}..{b.max.y:.0f}")
    return mesh, b


def front_sign(b):
    """Where Blender's -Y front lands in Unreal: +1 for local +Y, -1 for -Y. Read off the fridge, whose bar handles
    make its front stick out furthest; the other pieces came through the same export, so they share it."""
    return 1.0 if b.max.y > -b.min.y else -1.0


def yaw_facing(sign, dx, dy):
    """Yaw that turns a front along local sign*Y to point along world (dx, dy)."""
    return math.degrees(math.atan2(-dx * sign, dy * sign))


# ------------------------------------------------------------------ level
def by_label():
    return {a.get_actor_label(): a for a in ea.get_all_level_actors()}


def cube(label, x0, x1, y0, y1, z0, z1, mat):
    a = ea.spawn_actor_from_object(unreal.load_asset(CUBE), unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    a.set_actor_label(label)
    a.set_actor_scale3d(unreal.Vector((x1 - x0) / 100, (y1 - y0) / 100, (z1 - z0) / 100))
    a.static_mesh_component.set_material(0, unreal.load_asset(mat))
    a.set_folder_path(FOLDER)
    return a


def place(mesh, label, x, y, z, yaw):
    a = ea.spawn_actor_from_object(mesh, unreal.Vector(x, y, z), unreal.Rotator(0.0, 0.0, yaw))
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    return a


def run():
    if not FBX or not os.path.isdir(FBX):
        raise RuntimeError("kitchen: set KITCHEN_FBX to the folder with fridge/sink/table/chair .fbx")
    wood, hide = walnut(), leather()
    steel, dark = stainless(), unreal.load_asset(DARK)
    fridge, fb = import_mesh("fridge", {"steel": steel, "black": dark})
    sink, sb = import_mesh("sink", {"steel": steel, "black": dark})
    table, tb = import_mesh("table", {"wood": wood, "black": dark})
    chair, cb = import_mesh("chair", {"wood": wood, "leather": hide})

    acts = by_label()
    gone = [n for n in ("furn_272_counter", "furn_273_counter", "furn_274_kt.furn.chair.guest",
                        "furn_275_kt.furn.chair.guest", "furn_276_kt.furn.chair.guest") if n in acts]
    gone += [n for n in acts if n.startswith("kitchen_")]
    for n in gone:
        ea.destroy_actor(acts[n])
    L.append("removed " + ", ".join(gone))

    # counter: five boxes round the sink cutout (bowl 76 x 45 cm, centred y 600, 23 cm deep)
    X0, X1, Z = -1474.0, -1410.0, 92.0
    cx0, cx1, cy0, cy1 = -1465.0, -1420.0, 562.0, 638.0
    for i, box in enumerate(((X0, X1, 436, cy0, 0, Z), (X0, X1, cy1, 760, 0, Z), (X0, cx0, cy0, cy1, 0, Z),
                             (cx1, X1, cy0, cy1, 0, Z), (cx0, cx1, cy0, cy1, 0, Z - 24))):
        cube(f"kitchen_counter_{i}", *box, COUNTER_MAT)
    flip = front_sign(fb)
    L.append(f"front is local {'+' if flip > 0 else '-'}Y")
    s = flip                  # the spout points to the sink's front: turn it to the room (+X), faucet to the window
    place(sink, "kitchen_sink", (cx0 + cx1) / 2, (cy0 + cy1) / 2, Z, yaw_facing(s, 1, 0))

    # fridge at the stairwell end, back against the window, doors to the room
    s = flip
    back = -fb.min.y if s > 0 else fb.max.y            # back face distance from the origin
    place(fridge, "kitchen_fridge", X0 + back, 340 + (fb.max.x - fb.min.x) / 2, 0.0, yaw_facing(s, 1, 0))

    # the small plant that stood where the fridge is now moves along the counter
    plant = acts.get("furn_277_kt.decor.plant.small")
    if plant:
        plant.modify()
        plant.set_actor_location(unreal.Vector(-1446.0, 470.0, Z), False, False)

    # the small plant that sat on the island goes to the middle of the table
    sprig = acts.get("furn_278_kt.decor.plant.small")

    # round table with a chair on each side, all facing the table
    TX, TY, R = -1240.0, 615.0, 62.0
    place(table, "kitchen_table", TX, TY, 0.0, 0.0)
    if sprig:
        sprig.modify()
        sprig.set_actor_location(unreal.Vector(TX, TY, tb.max.z), False, False)
    s = flip
    for i, (dx, dy) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))):
        place(chair, f"kitchen_chair_{i}", TX + dx * R, TY + dy * R, 0.0, yaw_facing(s, -dx, -dy))

    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    L.append("saved")


try:
    run()
except Exception as e:   # noqa: BLE001 - report into the log the MCP reads
    L.append(f"FAILED: {e}")
    raise
finally:
    unreal.log("MCPKITCHEN " + " | ".join(L))
