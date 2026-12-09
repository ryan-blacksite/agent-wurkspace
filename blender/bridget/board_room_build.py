"""Walnut slat walls for the floor-10 executive board room (2026-12-09).

Ryan: "This wall in the top conference room needs to be the nice wood walls like Eli's office, and it needs to have
a large TV screen on it. The opposite wall (which is currently glass) needs to also have that wood, along with the
portion of the wall where the elevator is."

Same panel as Eli's (#74) and slat_walls_build.py: felt backing, 27 mm slats on a 40 mm pitch, warm LED channel at
the open ends. Lengths measured on the level (see unreal/Scripts/floor1_board_room.py).

    blender --background --factory-startup --python blender/bridget/board_room_build.py -- <outdir>
"""
import os

_src_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ceo_walls_build.py")
_src = open(_src_path, encoding="utf-8").read()
exec(compile(_src[:_src.index("# lengths measured on the level")], _src_path, "exec"))

H = 3.18
PANELS = {
    "slats_board_n": (4.17, H, ("start", "end")),   # end wall behind the TV, glass door post to the window
    "slats_board_s": (4.13, H, ("start",)),         # over the south window; the other end meets the elevator wall
    "slats_board_e": (4.12, H, ("end",)),           # elevator wall and the glass in front of the lift, LED at the door post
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
    print(f"BOARDWALLS {name}: {len(o.data.polygons)} faces, dims {tuple(round(d, 3) for d in o.dimensions)}, "
          f"materials {[m.name for m in o.data.materials]}")


for k, (l, h, leds) in PANELS.items():
    export(slats(k, l, h, leds), k)

