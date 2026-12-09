"""Taylor's office waiting chairs and small coffee table (2026-12-09).

Ryan: "The two chairs that are in there need to be replaced with nicer waiting chairs by the couch, and there needs
to be a small coffee table between them all."

- lounge_chair: a single velvet club chair from the same family as the charcoal velvet sofa (ceo_office_build.sofa):
  black plinth, rolled velvet base, arms and back frame, one seat cushion, one back cushion and a small gold lumbar
  pillow like the sofa's gold pillow. 0.86 x 0.86 m, seat 0.46 m, back 0.86 m.
- round_table: a small round coffee table, black-and-gold marble top on a chrome pedestal, 0.80 m across, 0.40 m tall
  (the same height as the sofa's chrome-and-glass coffee table).

Uses the helpers and materials in ceo_office_build.py. Front -Y, origin at the base centre.
Usage:  blender --background --factory-startup --python taylor_lounge_build.py -- <work folder>
Writes lounge_chair.fbx, round_table.fbx and r_lounge.png (both next to the sofa, guest chair and coffee table).
"""
import os, sys

_here = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(_here, "ceo_office_build.py"), encoding="utf-8-sig").read()
exec(compile(_src[:_src.index("pieces = {")], "ceo_office_build.py", "exec"))     # helpers, materials, builders
_e = _src.index("def export(")
exec(compile(_src[_e:_src.index("\n\n\n", _e)], "ceo_office_build.py", "exec"))      # its FBX export


def lounge_chair():
    W, D = 0.43, 0.43
    p = [box("plinth", -W + 0.07, W - 0.07, -D + 0.07, D - 0.07, 0.0, 0.06, BLACK),
         cushion("base", -W, W, -D, D, 0.06, 0.32, VELVET, 0.03),
         cushion("arm_l", -W - 0.01, -W + 0.15, -D, D, 0.06, 0.60, VELVET, 0.04),
         cushion("arm_r", W - 0.15, W + 0.01, -D, D, 0.06, 0.60, VELVET, 0.04),
         cushion("backframe", -W, W, 0.25, D, 0.06, 0.78, VELVET, 0.04),
         cushion("seat", -W + 0.155, W - 0.155, -D + 0.01, 0.25, 0.32, 0.46, VELVET, 0.04)]
    bc = cushion("backc", -W + 0.165, W - 0.165, 0.08, 0.26, 0.46, 0.86, VELVET, 0.06)
    p.append(rotate(bc, "X", -8, (0, 0.26, 0.46)))
    pl = cushion("pillow", -0.17, 0.17, -0.01, 0.10, 0.47, 0.74, GOLDF, 0.06)
    p.append(rotate(pl, "X", -14, (0, 0.10, 0.47)))
    return join("lounge_chair", p)


def round_table():
    top = lathe("top", [(0.0, 0.37), (0.395, 0.37), (0.40, 0.375), (0.40, 0.395), (0.395, 0.40), (0.0, 0.40)], MARBLE,
                segs=128, smooth_profile=False)
    base = lathe("base", [(0.0, 0.0), (0.22, 0.0), (0.22, 0.012), (0.20, 0.022), (0.0, 0.022)], CHROME, segs=96,
                 smooth_profile=False)
    col = lathe("column", [(0.035, 0.02), (0.035, 0.37)], CHROME, segs=48, smooth_profile=False)
    return join("round_table", [top, base, col])


chair, table = lounge_chair(), round_table()
export(chair, "lounge_chair")
export(table, "round_table")

# ---------------------------------------------------------------- compare with the sofa family
ref = {"sofa": sofa(), "guest_chair": guest_chair(), "coffee_table": coffee_table()}
scene.render.engine = "CYCLES"
scene.cycles.samples = 48
scene.render.resolution_x, scene.render.resolution_y = 1400, 800
world = bpy.data.worlds.new("w"); scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.35
bpy.ops.mesh.primitive_plane_add(size=30)
bpy.context.active_object.data.materials.append(mat("floor", (0.3, 0.3, 0.3), 0.3))
bpy.ops.object.light_add(type="AREA", location=(0.5, -4.0, 3.0))
key = bpy.context.active_object; key.data.energy = 900; key.data.size = 5
key.rotation_euler = (math.radians(50), 0, 0)
for o, loc in ((ref["sofa"], (-1.6, 0.4, 0)), (ref["coffee_table"], (-1.6, -0.75, 0)), (chair, (0.4, 0.2, 0)),
               (table, (1.45, -0.4, 0)), (ref["guest_chair"], (2.4, 0.2, 0))):
    o.location = loc
cam_data = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cam_data)
scene.collection.objects.link(cam); scene.camera = cam
cam_data.lens = 28
cam.location = (0.2, -4.6, 1.6)
cam.rotation_euler = (Vector((0.2, 0, 0.4)) - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.render.filepath = OUT + "r_lounge.png"
bpy.ops.render.render(write_still=True)
print("TAYLOUNGE done")
