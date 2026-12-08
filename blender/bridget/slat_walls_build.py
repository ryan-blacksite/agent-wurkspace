"""Walnut slat accent panels for the offices that are not glass on all four sides (2026-12-08).

Ryan: "That brown panel wall in Elis office in the few offices that don't have windows on all 4 sides... only
thinking on the wall behind the chairs if is not glass."

Same panel as Eli's (#74): felt backing, 27 mm slats on a 40 mm pitch, a warm LED channel at the ends. The slat
material is named "oak" here and stained walnut in Unreal, exactly like slats_eli. Lengths are measured on the level
between the glass posts (see unreal/Scripts/floor1_slat_walls.py).

    blender --background --factory-startup --python blender/bridget/slat_walls_build.py -- <outdir>
"""
import os

_src_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ceo_walls_build.py")
_src = open(_src_path, encoding="utf-8").read()
exec(compile(_src[:_src.index("# lengths measured on the level")], _src_path, "exec"))

H = 3.18
PANELS = {
    "slats_bridget": (4.31, H, ("start", "end")),
    "slats_max": (4.36, H, ("start", "end")),
    "slats_zane": (4.31, H, ("start", "end")),
    "slats_derek": (4.37, H, ("start", "end")),
    "slats_trinity": (4.22, H, ("start", "end")),
    "slats_grady": (4.25, H, ("start", "end")),
    "slats_taylor": (1.99, H, ("end",)),          # LED only on the glass end; the other end meets her slat wall
}


def export(o, name):
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    saved = o.location.copy()
    o.location = (0, 0, 0)
    bpy.ops.export_scene.fbx(filepath=OUT + name + ".fbx", use_selection=True, apply_unit_scale=True,
                             mesh_smooth_type="FACE", use_tspace=True, add_leaf_bones=False, bake_anim=False)
    o.location = saved
    print(f"SLATWALLS {name}: {len(o.data.polygons)} faces, dims {tuple(round(d, 3) for d in o.dimensions)}, "
          f"materials {[m.name for m in o.data.materials]}")


for k, (l, h, leds) in PANELS.items():
    export(slats(k, l, h, leds), k)
