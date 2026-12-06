"""Headless fallback preview: import the first exported model in OUTPUT_DIR and render PNG.

Invoked by the CI runner when the author script did not write PREVIEW_PATH.

usage: blender -b -P render_preview.py -- <output_dir> <preview_png>
"""

import glob
import os
import sys

import bpy
from mathutils import Vector

MODEL_GLOBS = (
    "*.glb",
    "*.gltf",
    "*.obj",
    "*.fbx",
    "*.stl",
    "*.blend",
    "*.usd",
    "*.usdz",
)


def parse_args():
    if "--" in sys.argv:
        rest = sys.argv[sys.argv.index("--") + 1 :]
    else:
        rest = [a for a in sys.argv[1:] if not a.startswith("-")]
    if len(rest) < 2:
        raise SystemExit("usage: render_preview.py OUTPUT_DIR PREVIEW_PNG")
    return rest[0], rest[1]


def find_model(output_dir):
    for pattern in MODEL_GLOBS:
        matches = sorted(glob.glob(os.path.join(output_dir, pattern)))
        if matches:
            return matches[0]
    raise SystemExit(f"no model file in {output_dir}")


def import_model(path):
    ext = os.path.splitext(path)[1].lower()
    if ext == ".glb" or ext == ".gltf":
        bpy.ops.import_scene.gltf(filepath=path)
    elif ext == ".obj":
        if hasattr(bpy.ops.wm, "obj_import"):
            bpy.ops.wm.obj_import(filepath=path)
        else:
            bpy.ops.import_scene.obj(filepath=path)
    elif ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=path)
    elif ext == ".stl":
        if hasattr(bpy.ops.wm, "stl_import"):
            bpy.ops.wm.stl_import(filepath=path)
        else:
            bpy.ops.import_mesh.stl(filepath=path)
    elif ext == ".blend":
        imported = []
        with bpy.data.libraries.load(path, link=False) as (data_from, data_to):
            data_to.objects = data_from.objects
            imported = list(data_to.objects)
        for ob in imported:
            if ob is not None:
                bpy.context.scene.collection.objects.link(ob)
    else:
        raise SystemExit(f"unsupported model type: {path}")
    return [o for o in bpy.context.scene.objects if o.type == "MESH"]


def bounds_meshes(meshes):
    mins = Vector((1e9, 1e9, 1e9))
    maxs = Vector((-1e9, -1e9, -1e9))
    for ob in meshes:
        for corner in ob.bound_box:
            world = ob.matrix_world @ Vector(corner)
            mins.x = min(mins.x, world.x)
            mins.y = min(mins.y, world.y)
            mins.z = min(mins.z, world.z)
            maxs.x = max(maxs.x, world.x)
            maxs.y = max(maxs.y, world.y)
            maxs.z = max(maxs.z, world.z)
    return mins, maxs


def setup_scene(scene, preview_path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    engines = {
        item.identifier
        for item in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items
    }
    if "BLENDER_EEVEE_NEXT" in engines:
        scene.render.engine = "BLENDER_EEVEE_NEXT"
    elif "BLENDER_EEVEE" in engines:
        scene.render.engine = "BLENDER_EEVEE"
    else:
        scene.render.engine = "CYCLES"
        scene.cycles.device = "CPU"
        scene.cycles.samples = 32
    scene.render.resolution_x = 512
    scene.render.resolution_y = 512
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = preview_path

    world = bpy.data.worlds.new("PreviewWorld")
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.12, 0.13, 0.15, 1.0)
    bg.inputs[1].default_value = 0.85
    scene.world = world

    key = bpy.data.lights.new("Key", type="AREA")
    key.energy = 400
    key.size = 1.5
    key_obj = bpy.data.objects.new("Key", key)
    scene.collection.objects.link(key_obj)
    key_obj.location = (2.0, -2.0, 3.0)

    fill = bpy.data.lights.new("Fill", type="AREA")
    fill.energy = 120
    fill.size = 2.0
    fill_obj = bpy.data.objects.new("Fill", fill)
    scene.collection.objects.link(fill_obj)
    fill_obj.location = (-2.5, -1.0, 1.5)

    cam_data = bpy.data.cameras.new("Cam")
    cam = bpy.data.objects.new("Cam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    return scene, cam


def frame_camera(cam, meshes):
    low, high = bounds_meshes(meshes)
    center = (low + high) / 2
    size = high - low
    radius = max(size.length / 2, 0.05)
    cam.location = center + Vector((radius * 1.8, -radius * 2.2, radius * 1.1))
    direction = center - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def main():
    output_dir, preview_path = parse_args()
    os.makedirs(os.path.dirname(os.path.abspath(preview_path)), exist_ok=True)
    model = find_model(output_dir)
    scene, cam = setup_scene(bpy.context.scene, os.path.abspath(preview_path))
    meshes = import_model(model)
    if not meshes:
        raise SystemExit(f"no mesh objects after importing {model}")
    frame_camera(cam, meshes)
    bpy.ops.render.render(write_still=True)
    print(f"preview written {preview_path}")


if __name__ == "__main__":
    main()