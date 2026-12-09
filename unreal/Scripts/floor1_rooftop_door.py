"""Floor 1 stairs (2026-12-08, Ryan: "Anything at the top of these stairs needs to be a locked door that says rooftop
access"): a top landing, a stair bulkhead on top of the stairwell walls, and a locked steel door with a Rooftop Access
sign, a lever, a keyed deadbolt and a keypad.

Run inside the editor with WurkitOffice open:  py "Scripts/floor1_rooftop_door.py"
Safe to run again: it clears every stairs_roof_* actor first. The sign art is SourceArt/Signs/rooftop_access.png
(make_signs.py draws it).

The up flight (floor1_stairs_floor9.py) ends at z 380 at x -1170, over the ground-floor entry. The landing fills
x -1170..-1075, y 142..322; the door is in the bulkhead's east wall (x -1075..-1060), facing the landing (-X).
Heights updated Dec 9 for the 3.8 m storeys (walls to 380, ceiling items and lights +25). This whole housing sits on
the roof deck, which went from 320 to 380, so all of it (its light too) is 60 higher than before.
"""
import os

import unreal

FOLDER = "Floor1/Stairs"
P = "stairs_roof_"
CUBE, CYL, PLANE = "/Engine/BasicShapes/Cube", "/Engine/BasicShapes/Cylinder", "/Engine/BasicShapes/Plane"
WALL, FLOOR, FRAME = "/Game/Materials/M_Wall_Paint", "/Game/Materials/M_Floor_Stone", "/Game/Materials/M_Frame"
STEEL = "/Game/Materials/Kitchen/M_Kitchen_Stainless"
SIGNS = "/Game/Signs"

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
L = []

# Dec 9 height change (tower_levels.py ROOF): the roof deck went from 320 to 380, so everything here rose 60
Z0 = 380.0                 # top of the up flight, the roof deck (was 320)
TOP = 620.0                # bulkhead wall top (was 560)
DOOR_Y0, DOOR_Y1, DOOR_H = 187.0, 277.0, 210.0
WX0, WX1 = -1075.0, -1060.0   # door wall


def flat(name, rgb, rough, emissive=0.0, metal=0.0):
    path = f"{SIGNS}/{name}"
    m = unreal.load_asset(path) or tools.create_asset(name, SIGNS, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    c.set_editor_property("constant", unreal.LinearColor(*rgb, 1.0))
    mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    for prop, v, y in ((MP.MP_ROUGHNESS, rough, 150), (MP.MP_METALLIC, metal, 250)):
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, y)
        k.set_editor_property("r", v)
        mel.connect_material_property(k, "", prop)
    if emissive:
        e = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -200, 350)
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 400)
        k.set_editor_property("r", emissive)
        mel.connect_material_expressions(c, "", e, "A")
        mel.connect_material_expressions(k, "", e, "B")
        mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    unreal.EditorAssetLibrary.save_loaded_asset(m, False)
    return m


def sign_material():
    t = unreal.AssetImportTask()
    project = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
    t.filename = os.path.join(project, "SourceArt", "Signs", "rooftop_access.png")
    t.destination_path, t.destination_name = SIGNS, "T_Sign_RooftopAccess"
    t.automated, t.replace_existing, t.save = True, True, True
    tools.import_asset_tasks([t])
    tex = unreal.load_asset(f"{SIGNS}/T_Sign_RooftopAccess")
    tex.set_editor_property("srgb", True)
    tex.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI)
    unreal.EditorAssetLibrary.save_loaded_asset(tex)
    path = f"{SIGNS}/M_Sign_RooftopAccess"
    m = unreal.load_asset(path) or tools.create_asset("M_Sign_RooftopAccess", SIGNS, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    s = mel.create_material_expression(m, unreal.MaterialExpressionTextureSample, -600, 0)
    s.set_editor_property("texture", tex)
    mel.connect_material_property(s, "RGB", MP.MP_BASE_COLOR)
    k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -600, 250)
    k.set_editor_property("r", 0.06)
    e = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -300, 250)
    mel.connect_material_expressions(s, "RGB", e, "A")
    mel.connect_material_expressions(k, "", e, "B")
    mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -300, 450)
    r.set_editor_property("r", 0.45)
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mel.recompile_material(m)
    unreal.EditorAssetLibrary.save_loaded_asset(m, False)
    return m


def box(label, x0, x1, y0, y1, z0, z1, mat):
    a = ea.spawn_actor_from_object(unreal.load_asset(CUBE), unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    a.set_actor_scale3d(unreal.Vector((x1 - x0) / 100, (y1 - y0) / 100, (z1 - z0) / 100))
    a.static_mesh_component.set_material(0, mat)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


def disc(label, x0, x1, y, z, r, mat):
    """A cylinder lying along X (the engine cylinder stands on Z, 100 cm across and tall, pivot at its centre)."""
    a = ea.spawn_actor_from_object(unreal.load_asset(CYL), unreal.Vector((x0 + x1) / 2, y, z), unreal.Rotator(0.0, 90.0, 0.0))
    a.set_actor_scale3d(unreal.Vector(2 * r / 100, 2 * r / 100, (x1 - x0) / 100))
    a.static_mesh_component.set_material(0, mat)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


def run():
    gone = [a.get_actor_label() for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]:
        ea.destroy_actor(a)
    if gone:
        L.append(f"cleared {len(gone)}")
    wall, floor, frame, steel = (unreal.load_asset(p) for p in (WALL, FLOOR, FRAME, STEEL))
    door_mat = flat("M_Door_Steel", (0.16, 0.17, 0.18), 0.5, metal=0.3)
    black = flat("M_Keypad_Black", (0.015, 0.015, 0.016), 0.35)
    led = flat("M_Keypad_LED", (1.0, 0.05, 0.03), 0.3, emissive=8.0)
    sign = sign_material()

    # landing at the top of the up flight, with a guard along its open edge over the ground-floor entry
    box("landing", -1170, WX0, 142, 322, Z0 - 20, Z0, floor)
    box("guard", -1171, -1169, 142, 232, Z0, Z0 + 107, frame)

    # bulkhead on the stairwell walls: four walls and a roof, the door in the east wall
    box("wall_s", -1500, -1060, 128, 142, Z0, TOP, wall)
    box("wall_n", -1500, -1060, 322, 338, Z0, TOP, wall)
    box("wall_w", -1500, -1475, 142, 322, Z0, TOP, wall)
    box("wall_e_0", WX0, WX1, 142, DOOR_Y0, Z0, TOP, wall)
    box("wall_e_1", WX0, WX1, DOOR_Y1, 322, Z0, TOP, wall)
    box("wall_e_head", WX0, WX1, DOOR_Y0, DOOR_Y1, Z0 + DOOR_H, TOP, wall)
    box("roof", -1505, -1055, 123, 343, TOP, TOP + 15, wall)

    # door: frame trim on the landing side, a steel leaf with 5 mm gaps, closed
    box("frame_s", WX0 - 2, WX0, DOOR_Y0 - 5, DOOR_Y0, Z0, Z0 + DOOR_H + 5, frame)
    box("frame_n", WX0 - 2, WX0, DOOR_Y1, DOOR_Y1 + 5, Z0, Z0 + DOOR_H + 5, frame)
    box("frame_head", WX0 - 2, WX0, DOOR_Y0, DOOR_Y1, Z0 + DOOR_H, Z0 + DOOR_H + 5, frame)
    LX = -1071.0                                     # leaf face on the landing side
    box("door", LX, LX + 5, DOOR_Y0 + 0.5, DOOR_Y1 - 0.5, Z0 + 0.5, Z0 + DOOR_H - 0.5, door_mat)

    # hardware on the latch side (north): lever, keyed deadbolt, keypad with a red light
    hy = DOOR_Y1 - 12
    disc("rose", LX - 1.5, LX, hy, Z0 + 105, 3.5, steel)
    box("lever", LX - 6, LX - 1.5, hy - 14, hy + 1, Z0 + 104, Z0 + 106, steel)
    disc("deadbolt", LX - 2, LX, hy, Z0 + 135, 3.2, steel)
    disc("keyway", LX - 2.2, LX - 2, hy, Z0 + 135, 0.6, black)
    box("keypad", LX - 3, LX, hy - 6, hy + 6, Z0 + 148, Z0 + 166, black)
    box("keypad_led", LX - 3.3, LX - 3, hy - 1, hy + 1, Z0 + 162, Z0 + 164, led)

    # sign on the door at eye height, 50 x 35 cm, facing the landing
    a = ea.spawn_actor_from_object(unreal.load_asset(PLANE), unreal.Vector(LX - 0.3, (DOOR_Y0 + DOOR_Y1) / 2 - 8, Z0 + 152),
                                   unreal.MathLibrary.make_rot_from_zx(unreal.Vector(-1, 0, 0), unreal.Vector(0, 1, 0)))
    a.set_actor_scale3d(unreal.Vector(0.5, 0.35, 1.0))
    a.static_mesh_component.set_material(0, sign)
    a.set_actor_label(P + "sign")
    a.set_folder_path(FOLDER)

    # a light over the landing so the door reads
    lamp = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(-1120, 232, TOP - 30))
    lamp.set_actor_label(P + "light")
    lamp.set_folder_path(FOLDER)
    c = lamp.point_light_component
    c.set_editor_property("intensity", 6.0)       # candelas, like the room lights (8)
    c.set_editor_property("attenuation_radius", 450.0)
    c.set_editor_property("light_color", unreal.Color(255, 236, 214, 255))

    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    L.append("landing, bulkhead, locked door with sign | saved")


try:
    run()
except Exception as e:   # noqa: BLE001 - report into the log the MCP reads
    L.append(f"FAILED: {e}")
    raise
finally:
    unreal.log("MCPROOF " + " | ".join(L))
