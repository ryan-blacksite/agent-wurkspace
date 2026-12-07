"""Put the official FLY and Wurkit logos up on Floor 1.

Run in the Unreal editor on the PC, after dress_offices.py:
    py "C:/Projects/wurkit/bridget/agent-wurkspace/unreal/Scripts/floor1_branding.py"

What it does, and it is safe to run again:
- Imports unreal/SourceArt/Branding/*.png (the official files, see the README there) into /Game/Branding.
- Builds a sign material per logo: the logo's own colours, masked by its alpha, with a soft glow, like a
  backlit acrylic sign.
- Mounts the FLY logo on a slim matte-black panel standing 2 cm off the wall in Ryan's office (where
  the made-up FLY print hung), and the Wurkit plaque on the wall in Reception and in the Board room.
- Removes the made-up pieces Ryan asked to go: the FLY "shield print" and the pin display on his desk.

Axes: UE X = layout y * 100, UE Y = layout x * 100 (same as the other floor1 scripts).
"""
import math
import os

import unreal

LEVEL = "/Game/Maps/Floor1"
DEST = "/Game/Branding"
FOLDER = "Floor1/Branding"
LABEL = "brand_"
PLANE = "/Engine/BasicShapes/Plane"
CUBE = "/Engine/BasicShapes/Cube"
BLACK = "/Game/Branding/M_Sign_Black"
GONE = ("kt.decor.ryan.shieldprint", "kt.decor.ryan.pindisplay")

# name, texture file, glow, width (m), backer panel, signs: (centre UE x, y, z in cm, facing yaw in degrees).
# The Wurkit lockup is already a rounded black plaque, so it goes straight on the wall with no backer.
LOGOS = [
    ("FLY", "fly_logo.png", 0.35, 1.5, True, [((606.0, 1130.0, 165.0), 0.0)]),
    ("Wurkit", "wurkit_lockup_dark.png", 0.15, 1.2, False, [((-1270.0, -517.5, 165.0), 90.0),     # Reception side
                                                     ((-1270.0, -532.5, 165.0), -90.0)]),  # Board room side
]

actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
assets = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary


def open_level():
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if not world or world.get_path_name().split(".")[0] != LEVEL:
        levels.load_level(LEVEL)


def save_all():
    # Floor1 keeps one file per actor, so save every dirty package, not just the level.
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)


def source_dir():
    project = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
    return os.path.join(project, "SourceArt", "Branding")


def import_texture(fname, name):
    path = f"{DEST}/T_Logo_{name}"
    task = unreal.AssetImportTask()
    task.filename = os.path.join(source_dir(), fname)
    task.destination_path = DEST
    task.destination_name = f"T_Logo_{name}"
    task.automated = True
    task.replace_existing = True
    task.save = True
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    tex = unreal.load_asset(path)
    tex.set_editor_property("srgb", True)
    tex.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI)   # keep full res, no streaming blur
    assets.save_loaded_asset(tex)
    return tex


def fresh_material(path):
    if assets.does_asset_exist(path):
        assets.delete_asset(path)
    folder, name = path.rsplit("/", 1)
    return unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, folder, unreal.Material,
                                                                   unreal.MaterialFactoryNew())


def sign_material(name, tex, glow):
    m = fresh_material(f"{DEST}/M_Logo_{name}")
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
    s = mel.create_material_expression(m, unreal.MaterialExpressionTextureSample, -600, 0)
    s.set_editor_property("texture", tex)
    mel.connect_material_property(s, "RGB", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(s, "A", unreal.MaterialProperty.MP_OPACITY_MASK)
    k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -600, 300)
    k.set_editor_property("r", glow)
    mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -300, 250)
    mel.connect_material_expressions(s, "RGB", mul, "A")
    mel.connect_material_expressions(k, "", mul, "B")
    mel.connect_material_property(mul, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -300, 450)
    r.set_editor_property("r", 0.3)
    mel.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.recompile_material(m)
    assets.save_loaded_asset(m)
    return m


def black_material():
    m = fresh_material(BLACK)
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    c.set_editor_property("constant", unreal.LinearColor(0.012, 0.012, 0.013, 1.0))
    mel.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 200)
    r.set_editor_property("r", 0.55)
    mel.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.recompile_material(m)
    assets.save_loaded_asset(m)
    return m


def clear_previous():
    removed = []
    for a in actors.get_all_level_actors():
        label = a.get_actor_label()
        if label.startswith(LABEL) or any(g in label for g in GONE):
            removed.append(label)
            actors.destroy_actor(a)
    return removed


def spawn(obj, loc, rot, scale, mat, label):
    a = actors.spawn_actor_from_object(obj, loc, rot)
    a.set_actor_scale3d(scale)
    a.static_mesh_component.set_material(0, mat)
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    return a


def mount(name, i, centre, facing, width, aspect, mat, black, plane, cube):
    yaw = unreal.Rotator(0.0, 0.0, facing)
    out = yaw.get_forward_vector()
    c = unreal.Vector(*centre)
    pad = 0.12
    height = width * aspect
    front = 1.5
    if black:
        # Backer: 3 cm thick, standing 2 cm off the wall.
        spawn(cube, c + out * 3.5, yaw, unreal.Vector(0.03, width + pad, height + pad), black, f"{LABEL}{name}_{i}_panel")
        front = 5.1
    # Logo: the engine plane faces +Z with the image's U along +X. Aim +Z into the room and +X to the viewer's
    # right, so the image reads upright.
    right = unreal.Vector(math.sin(math.radians(facing)), -math.cos(math.radians(facing)), 0.0)
    rot = unreal.MathLibrary.make_rot_from_zx(out, right)
    spawn(plane, c + out * front, rot, unreal.Vector(width, height, 1.0), mat, f"{LABEL}{name}_{i}_logo")


def main():
    open_level()
    removed = clear_previous()
    plane, cube = unreal.load_asset(PLANE), unreal.load_asset(CUBE)
    black = black_material()
    placed = 0
    for name, fname, glow, width, backer, signs in LOGOS:
        tex = import_texture(fname, name)
        aspect = tex.blueprint_get_size_y() / float(tex.blueprint_get_size_x())
        mat = sign_material(name, tex, glow)
        for i, (centre, facing) in enumerate(signs):
            mount(name, i, centre, facing, width, aspect, mat, black if backer else None, plane, cube)
            placed += 1
    save_all()
    unreal.log(f"floor1_branding: {placed} signs up, removed {sorted(removed)}")


main()
