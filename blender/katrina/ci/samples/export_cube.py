"""Minimal CI sample: export a 1 m cube and an optional preview PNG.

Run headless (same as GitHub Actions):
    OUTPUT_DIR=/tmp/out PREVIEW_PATH=/tmp/out/preview.png \\
      blender -b -P blender/katrina/ci/samples/export_cube.py
"""

import os

import bpy

output_dir = os.environ["OUTPUT_DIR"]
os.makedirs(output_dir, exist_ok=True)

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.5))

glb_path = os.path.join(output_dir, "ci_sample_cube.glb")
bpy.ops.export_scene.gltf(filepath=glb_path, export_format="GLB")
print(f"exported {glb_path}")

preview_path = os.environ.get("PREVIEW_PATH")
if preview_path:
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
        scene.cycles.samples = 16
    scene.render.resolution_x = 256
    scene.render.resolution_y = 256
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = preview_path

    cam_data = bpy.data.cameras.new("Cam")
    cam = bpy.data.objects.new("Cam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.location = (2.5, -2.5, 1.8)
    cam.rotation_euler = (1.1, 0.0, 0.78)

    bpy.ops.object.light_add(type="SUN", location=(3, -3, 5))
    bpy.context.active_object.data.energy = 2.0

    bpy.ops.render.render(write_still=True)
    print(f"preview {preview_path}")