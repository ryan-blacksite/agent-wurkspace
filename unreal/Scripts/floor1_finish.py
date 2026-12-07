"""Make Floor 1 read like the glass office it is: glass, open doors, lit rooms (AWK-12).

Run inside the Unreal editor on the PC, with WurkitOffice open, after floor1_stairs.py:
    Output Log, Python:  py "Scripts/floor1_finish.py"
or through the Unreal MCP plugin's run-Python tool with the same path.

Every Floor1 actor is a BasicShapes cube with the white BasicShapeMaterial, so the glass
walls, the windows and the glass doors all render as solid white walls, and the office
doors sit closed in their frames. This script:
  1. makes two materials if they're missing: /Game/Materials/M_Glass (clear, slightly
     blue) and /Game/Materials/M_Frame (dark metal),
  2. puts M_Glass on every glass pane, transom, door leaf and window pane, with shadows off
     so light passes through, and M_Frame on their posts, heads, sills and ends,
  3. slides every glass door open over its own side panel, so each office has a doorway,
  4. adds ceiling lights to every room without one (boardroom, reception, kitchen, lounge,
     stairs, lift lobby, the open office and the corridors), copying light_kori's brightness,
  5. saves the level.
Safe to run again: materials are reused, doors already open stay open, and the room lights
it made before are replaced.

Layout metres to Unreal: UE X = layout y * 100, UE Y = layout x * 100, UE Z = z * 100.
"""
import json
import math
import os
import re

import unreal

LEVEL = "/Game/Maps/Floor1"
MAT_DIR = "/Game/Materials"
LIGHT_FOLDER = "Floor1/RoomLights"
LIGHT_PREFIX = "room_light_"
OPEN_TAG = "door_open"
LIGHT_SPACING = 5.0      # metres between ceiling lights in big rooms
CEILING = 2.9            # metres, just under the 3.2 m walls

GLASS = re.compile(r"^wall_(glass|window)_\d+_(pane(_[ab])?|transom|door)$")
FRAME = re.compile(r"^wall_(glass|window)_\d+_(post\d*|dpost\d|head|sill(_[ab])?|end\d)$")
DOOR = re.compile(r"^wall_glass_(\d+)_door$")

actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
assets = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary


def ue(x, y, z=0.0):
    return unreal.Vector(y * 100.0, x * 100.0, z * 100.0)


def layout():
    here = os.path.normpath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),
                                         "..", "layout", "floor1.json"))
    with open(here) as f:
        return json.load(f)


def constant(mat, value, prop, y):
    node = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -300, y)
    node.set_editor_property("r", value)
    mel.connect_material_property(node, "", prop)


def make_material(name, colour, translucent, opacity=1.0, metallic=0.0, roughness=0.5):
    path = f"{MAT_DIR}/{name}"
    if assets.does_asset_exist(path):
        return assets.load_asset(path)
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    mat = tools.create_asset(name, MAT_DIR, unreal.Material, unreal.MaterialFactoryNew())
    if translucent:
        mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
        mat.set_editor_property("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE)
        mat.set_editor_property("two_sided", True)
    base = mel.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, -300, -200)
    base.set_editor_property("constant", unreal.LinearColor(*colour, 1.0))
    mel.connect_material_property(base, "", unreal.MaterialProperty.MP_BASE_COLOR)
    constant(mat, metallic, unreal.MaterialProperty.MP_METALLIC, 0)
    constant(mat, roughness, unreal.MaterialProperty.MP_ROUGHNESS, 100)
    if translucent:
        constant(mat, opacity, unreal.MaterialProperty.MP_OPACITY, 200)
    mel.recompile_material(mat)
    assets.save_loaded_asset(mat)
    return mat


def dress(actor, mat, shadows):
    comp = getattr(actor, "static_mesh_component", None)
    if comp is None:
        return
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", shadows)


def slide_open(door, panel):
    """Slide a door leaf along its wall until it sits over its side panel."""
    if OPEN_TAG in [str(t) for t in door.tags]:
        return False
    s = door.get_actor_scale3d()
    here, there = door.get_actor_location(), panel.get_actor_location()
    if s.x >= s.y:   # wall runs along UE X
        step = unreal.Vector(math.copysign(s.x * 100.0 * 0.95, there.x - here.x), 0.0, 0.0)
    else:            # wall runs along UE Y
        step = unreal.Vector(0.0, math.copysign(s.y * 100.0 * 0.95, there.y - here.y), 0.0)
    door.set_actor_location(here + step, False, False)
    # nudge it off the wall line so it doesn't z-fight with the panel it slides over
    off = unreal.Vector(0.0, 4.0, 0.0) if s.x >= s.y else unreal.Vector(4.0, 0.0, 0.0)
    door.set_actor_location(door.get_actor_location() + off, False, False)
    door.set_editor_property("tags", list(door.tags) + [unreal.Name(OPEN_TAG)])
    return True


def room_lights(L, by_label, every):
    for a in every:
        if a.get_actor_label().startswith(LIGHT_PREFIX):
            actors.destroy_actor(a)
    ref = by_label.get("light_kori")
    ref_comp = ref.get_component_by_class(unreal.PointLightComponent) if ref else None
    made = 0
    for room in L["rooms"]:
        # offices have their own light_<agent>, driven by the live feed; the open office has none
        if room["id"].startswith("office_") and f"light_{room['id'][len('office_'):]}" in by_label:
            continue
        x0, y0, x1, y1 = room["rect"]
        nx = max(1, math.ceil((x1 - x0) / LIGHT_SPACING))
        ny = max(1, math.ceil((y1 - y0) / LIGHT_SPACING))
        radius = 100.0 * max(4.0, 1.2 * math.hypot((x1 - x0) / nx, (y1 - y0) / ny))
        for i in range(nx):
            for j in range(ny):
                cx = x0 + (i + 0.5) * (x1 - x0) / nx
                cy = y0 + (j + 0.5) * (y1 - y0) / ny
                light = actors.spawn_actor_from_class(unreal.PointLight, ue(cx, cy, CEILING), unreal.Rotator(0, 0, 0))
                light.set_actor_label(f"{LIGHT_PREFIX}{room['id']}_{i}_{j}")
                light.set_folder_path(LIGHT_FOLDER)
                comp = light.get_component_by_class(unreal.PointLightComponent)
                comp.set_mobility(unreal.ComponentMobility.MOVABLE)
                if ref_comp is not None:
                    comp.set_editor_property("intensity_units", ref_comp.get_editor_property("intensity_units"))
                    comp.set_editor_property("intensity", ref_comp.get_editor_property("intensity"))
                comp.set_editor_property("attenuation_radius", radius)
                made += 1
    return made, ref_comp is not None


def main():
    levels.load_level(LEVEL)
    L = layout()
    glass = make_material("M_Glass", (0.80, 0.88, 0.92), True, opacity=0.18, roughness=0.05)
    frame = make_material("M_Frame", (0.06, 0.06, 0.07), False, metallic=0.8, roughness=0.35)

    every = actors.get_all_level_actors()
    by_label = {a.get_actor_label(): a for a in every}
    n_glass = n_frame = n_open = 0
    for label, a in by_label.items():
        if GLASS.match(label):
            dress(a, glass, False)
            n_glass += 1
        elif FRAME.match(label):
            dress(a, frame, True)
            n_frame += 1
        m = DOOR.match(label)
        if m:
            sides = [by_label.get(f"wall_glass_{m.group(1)}_pane_{k}") for k in "ab"]
            sides = [p for p in sides if p is not None]
            # slide over the longer panel, so the open door stays inside the wall
            panel = max(sides, key=lambda p: max(p.get_actor_scale3d().x, p.get_actor_scale3d().y), default=None)
            if panel is None:
                unreal.log_warning(f"floor1_finish: {label} has no side panel, left closed")
            elif slide_open(a, panel):
                n_open += 1

    n_lights, copied = room_lights(L, by_label, every)
    if not copied:
        unreal.log_warning("floor1_finish: light_kori not found, room lights use the engine's default brightness")

    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    unreal.log(f"floor1_finish: {n_glass} glass pieces, {n_frame} frame pieces, {n_open} doors opened, "
               f"{n_lights} room lights, level saved")


main()
