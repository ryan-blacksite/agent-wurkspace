"""Package Katrina's generated pieces into a Blender set and render previews.

The geometry source of truth is ``piece_specs.py`` -> ``generate_assets.py``
(.glb/.obj). This script only runs *inside Blender*: it imports each .glb,
lays the set out on a grid, saves one owner set .blend, and renders a PNG per
piece with Eevee so Bridget and Ryan have a real viewport render, not only the
isometric blockout SVG.

Run (Blender 4.x):
    blender --background --python build_in_blender.py

It writes:
    assets/blend/katrina_set.blend
    renders/blender/<id>.png
"""

import glob
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")
BLEND_DIR = os.path.join(ASSETS, "blend")
RENDER_DIR = os.path.join(HERE, "renders", "blender")
GRID = 3.0


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    return scene


def world_and_render(scene):
    world = bpy.data.worlds.new("KatrinaWorld")
    world.use_nodes = True
    background = world.node_tree.nodes["Background"]
    background.inputs[0].default_value = (0.045, 0.055, 0.07, 1.0)
    background.inputs[1].default_value = 0.6
    scene.world = world

    engines = {item.identifier for item in
               bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items}
    if "BLENDER_EEVEE_NEXT" in engines:
        scene.render.engine = "BLENDER_EEVEE_NEXT"
    elif "BLENDER_EEVEE" in engines:
        scene.render.engine = "BLENDER_EEVEE"
    else:
        scene.render.engine = "CYCLES"
    scene.render.resolution_x = 900
    scene.render.resolution_y = 900
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = False
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    try:
        scene.view_settings.view_transform = "AgX"
    except TypeError:
        pass


def add_lights(scene):
    specs = [
        ("Key", (2.2, -2.0, 3.0), 900.0, 0.9),
        ("Fill", (-2.5, -1.2, 2.0), 350.0, 0.7),
        ("Rim", (0.5, 2.6, 2.6), 500.0, 0.8),
    ]
    for name, location, power, size in specs:
        data = bpy.data.lights.new(name, type="AREA")
        data.energy = power
        data.size = size
        obj = bpy.data.objects.new(name, data)
        obj.location = location
        scene.collection.objects.link(obj)
        direction = Vector((0, 0, 0.6)) - obj.location
        obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def import_glb(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    return [obj for obj in bpy.data.objects if obj not in before]


def bounds(objects):
    low = Vector((math.inf,) * 3)
    high = Vector((-math.inf,) * 3)
    for obj in objects:
        if obj.type != "MESH":
            continue
        for corner in obj.bound_box:
            point = obj.matrix_world @ Vector(corner)
            low = Vector((min(low[i], point[i]) for i in range(3)))
            high = Vector((max(high[i], point[i]) for i in range(3)))
    if low[0] == math.inf:
        return Vector((0, 0, 0)), Vector((1, 1, 1))
    return low, high


def main():
    os.makedirs(BLEND_DIR, exist_ok=True)
    os.makedirs(RENDER_DIR, exist_ok=True)
    paths = sorted(glob.glob(os.path.join(ASSETS, "*.glb")))
    if not paths:
        print("No .glb files. Run generate_assets.py first.")
        return 1

    scene = reset_scene()
    world_and_render(scene)
    add_lights(scene)

    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_data.lens = 55
    camera = bpy.data.objects.new("PreviewCam", cam_data)
    scene.collection.objects.link(camera)
    scene.camera = camera
    target = bpy.data.objects.new("PreviewTarget", None)
    scene.collection.objects.link(target)
    constraint = camera.constraints.new("TRACK_TO")
    constraint.target = target
    constraint.track_axis = "TRACK_NEGATIVE_Z"
    constraint.up_axis = "UP_Y"

    placed = []
    columns = math.ceil(math.sqrt(len(paths)))
    for index, path in enumerate(paths):
        piece_id = os.path.splitext(os.path.basename(path))[0]
        column = index % columns
        row = index // columns
        offset = Vector(((column - (columns - 1) / 2.0) * GRID,
                         (row - (columns - 1) / 2.0) * GRID, 0))
        objects = import_glb(path)
        for obj in objects:
            if obj.parent is None:
                obj.location += offset
        placed.append((piece_id, objects))

    for piece_id, objects in placed:
        for other_id, other_objects in placed:
            if other_id == piece_id:
                continue
            for obj in other_objects:
                obj.hide_render = True
        low, high = bounds(objects)
        centre = (low + high) / 2.0
        radius = max((high - low).length / 2.0, 0.5)
        target.location = centre
        camera.location = centre + Vector((1.0, -1.15, 0.75)).normalized() * (radius * 3.4)
        scene.render.filepath = os.path.join(RENDER_DIR, f"{piece_id}.png")
        bpy.ops.render.render(write_still=True)
        for other_id, other_objects in placed:
            for obj in other_objects:
                obj.hide_render = False
        print(f"rendered {piece_id}")

    for obj in scene.objects:
        obj.hide_render = False
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BLEND_DIR, "katrina_set.blend"))
    print(f"saved {os.path.join(BLEND_DIR, 'katrina_set.blend')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
