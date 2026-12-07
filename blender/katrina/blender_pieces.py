#!/usr/bin/env python3
"""Build decor pieces at real size inside Blender and export them.

This is the Blender counterpart to ``generate_assets.py``. It reads the same
single source of truth (``piece_specs.py``), builds each requested piece as a
real Blender mesh with PBR materials, then writes:

* ``assets/<id>.glb`` - the handoff model (Y-up glTF, metres).
* ``assets/<id>.obj`` + ``assets/<id>.mtl`` - Z-up text fallback.
* ``renders/blender/<id>.png`` - a framed Eevee/Cycles preview.

It does not add geometry of its own. Every part, material and pivot comes from
``piece_specs.py`` so the Blender build and the catalog can never disagree.

Run one brief inside Blender (the per-brief scripts do this for you):

    blender --background --python-exit-code 1 --python scripts/eli.py

Or a single piece directly:

    blender --background --python-exit-code 1 --python blender_pieces.py -- kt.decor.eli.baton
"""

import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import generate_assets as exporter  # noqa: E402
import piece_specs  # noqa: E402

ASSETS = os.path.join(HERE, "assets")
RENDER_DIR = os.path.join(HERE, "renders", "blender")


# ----------------------------------------------------------------- materials
def _set_input(node, names, value):
    for name in names:
        if name in node.inputs:
            node.inputs[name].default_value = value
            return True
    return False


def _material(name):
    spec = piece_specs.MATERIALS[name]
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
    mat.use_nodes = True

    nodes = mat.node_tree.nodes
    bsdf = nodes.get("Principled BSDF")
    if bsdf is None:
        for node in nodes:
            if node.type == "BSDF_PRINCIPLED":
                bsdf = node
                break
    if bsdf is None:
        raise RuntimeError(f"no Principled BSDF in material {name!r}")

    r, g, b = spec["color"]
    _set_input(bsdf, ("Base Color",), (r, g, b, 1.0))
    _set_input(bsdf, ("Metallic",), spec["metallic"])
    _set_input(bsdf, ("Roughness",), spec["roughness"])

    emissive = spec.get("emissive")
    if emissive:
        _set_input(bsdf, ("Emission Color", "Emission"),
                   (emissive[0], emissive[1], emissive[2], 1.0))
        _set_input(bsdf, ("Emission Strength",), 1.0)

    mat.diffuse_color = (r, g, b, 1.0)
    return mat


# ------------------------------------------------------------------- geometry
def build_piece(piece):
    """Build one piece from piece_specs and link it into the scene."""
    groups = exporter.piece_tris(piece)
    material_names = list(groups)
    slot_of = {name: index for index, name in enumerate(material_names)}

    verts = []
    faces = []
    face_materials = []
    for name, tris in groups.items():
        for tri, _normal in tris:
            base = len(verts)
            verts.extend((tri[0], tri[1], tri[2]))
            faces.append((base, base + 1, base + 2))
            face_materials.append(slot_of[name])

    mesh = bpy.data.meshes.new(piece["id"])
    mesh.from_pydata(verts, [], faces)
    if len(mesh.polygons) != len(face_materials):
        raise RuntimeError(
            f"{piece['id']}: {len(mesh.polygons)} polygons for "
            f"{len(face_materials)} triangles")
    for name in material_names:
        mesh.materials.append(_material(name))
    for poly, slot in zip(mesh.polygons, face_materials):
        poly.material_index = slot
        poly.use_smooth = False
    mesh.update()

    obj = bpy.data.objects.new(piece["id"], mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


# ---------------------------------------------------------------- scene setup
def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    return scene


def setup_render(scene):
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
    except (TypeError, ValueError):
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


def add_camera(scene):
    data = bpy.data.cameras.new("PreviewCam")
    data.lens = 55
    camera = bpy.data.objects.new("PreviewCam", data)
    scene.collection.objects.link(camera)
    scene.camera = camera

    target = bpy.data.objects.new("PreviewTarget", None)
    scene.collection.objects.link(target)
    constraint = camera.constraints.new("TRACK_TO")
    constraint.target = target
    constraint.track_axis = "TRACK_NEGATIVE_Z"
    constraint.up_axis = "UP_Y"
    return camera, target


def frame_camera(camera, target, piece):
    lo, hi = exporter.piece_bounds(piece)
    centre = Vector(((lo[0] + hi[0]) / 2.0,
                     (lo[1] + hi[1]) / 2.0,
                     (lo[2] + hi[2]) / 2.0))
    radius = max((Vector(hi) - Vector(lo)).length / 2.0, 0.5)
    if piece.get("slot") == "wall":
        direction = Vector((0.55, -1.45, 0.35))
    else:
        direction = Vector((1.0, -1.15, 0.75))
    target.location = centre
    camera.location = centre + direction.normalized() * (radius * 3.4)


# -------------------------------------------------------------------- export
def _select_only(obj):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj


def export_glb(obj, path):
    _select_only(obj)
    try:
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB",
                                  use_selection=True, export_apply=True)
    except TypeError:
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB",
                                  use_selection=True)


def export_obj(obj, path):
    _select_only(obj)
    try:
        bpy.ops.wm.obj_export(filepath=path, export_selected_objects=True,
                              export_materials=True, export_normals=True)
    except (AttributeError, TypeError):
        bpy.ops.export_scene.obj(filepath=path, use_selection=True,
                                 use_materials=True)


# ---------------------------------------------------------------------- main
def build_and_export(piece_id):
    piece = next((p for p in piece_specs.PIECES if p["id"] == piece_id), None)
    if piece is None:
        print(f"blender: unknown piece id {piece_id!r}")
        return 1

    scene = reset_scene()
    setup_render(scene)
    add_lights(scene)
    camera, target = add_camera(scene)

    obj = build_piece(piece)
    frame_camera(camera, target, piece)

    os.makedirs(ASSETS, exist_ok=True)
    os.makedirs(RENDER_DIR, exist_ok=True)
    glb = os.path.join(ASSETS, f"{piece_id}.glb")
    obj_path = os.path.join(ASSETS, f"{piece_id}.obj")
    png = os.path.join(RENDER_DIR, f"{piece_id}.png")

    export_glb(obj, glb)
    export_obj(obj, obj_path)
    scene.render.filepath = png
    bpy.ops.render.render(write_still=True)

    print(f"blender: built {piece_id} ({piece['name']}) -> "
          f"{glb}, {obj_path}, {png}")
    return 0


def main(argv=None):
    if argv is None:
        argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    argv = list(argv)
    if not argv or "-h" in argv or "--help" in argv:
        print("usage: blender --background --python blender_pieces.py -- "
              "<piece-id> [piece-id ...]")
        return 0 if argv else 1

    code = 0
    for piece_id in argv:
        code |= build_and_export(piece_id)
    return code


if __name__ == "__main__":
    sys.exit(main())
