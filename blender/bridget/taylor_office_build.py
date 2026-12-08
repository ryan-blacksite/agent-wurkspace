"""Taylor's office / CEO waiting room, Floor 1 (2026-12-08), after office-reference/concept3.png in
ryan-blacksite/blacksite-comms: dark slat walls with warm LED lines, a lit display niche over walnut base cabinets,
a tray ceiling with a glossy black recess and linear lights, polished marble floor.

Reuses the helpers, materials and tray-ceiling builder from ceo_office_build.py so both rooms match.

Pieces:
  - taylor_wall: the west wall built-in (x 1057, y -23..545), 5.68 m long, back on y = 0, front -y, origin at the
    south end. From the south: 0-2.45 slats (the sofa sits against these), 2.45-4.45 the lit niche over closed walnut
    cabinets, 4.45-5.68 slats beside Taylor's desk. Slats: 3 cm battens on 2.5 cm gaps over a black back, with
    vertical LED lines; a walnut fascia across the top.
  - taylor_ceiling / taylor_downlights: world space, like the CEO ceiling.
Usage:  blender --background --factory-startup --python taylor_office_build.py -- <work folder>
"""
import os
import sys

_ceo = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ceo_office_build.py")
_src = open(_ceo, encoding="utf-8-sig").read()
exec(compile(_src[:_src.index("pieces = {")], _ceo, "exec"))      # helpers, materials, ceiling() - no export

SLAT = mat("slat", (0.028, 0.028, 0.03), 0.55)
LW, LH, LTOP = 5.68, 3.18, 2.92          # length, height, fascia bottom
NICHE = (2.45, 4.45)
BASE_TOP, ND = 0.80, 0.45                # base cabinet top, niche / cabinet depth


def slats(tag, x0, x1, leds, p):
    p.append(box(f"{tag}_back", x0, x1, -0.012, 0, 0, LTOP, BLACK))
    pitch, bw = 0.055, 0.03
    n = int((x1 - x0) // pitch)
    off = x0 + ((x1 - x0) - (n * pitch - (pitch - bw))) / 2
    for i in range(n):
        a = off + i * pitch
        if any(abs(a + bw / 2 - l) < pitch * 0.6 for l in leds):
            continue                                       # leave the batten out where an LED line runs
        p.append(box(f"{tag}_b{i}", a, a + bw, -0.04, -0.012, 0, LTOP, SLAT, 0.002))
    for j, l in enumerate(leds):
        p.append(box(f"{tag}_led{j}", l - 0.004, l + 0.004, -0.03, -0.012, 0.03, LTOP - 0.03, LED))


def taylor_wall():
    p = []
    a, b = NICHE
    slats("s", 0.0, a, (0.80, 1.62), p)
    slats("n", b, LW, (5.06,), p)
    # closed walnut base cabinets, black plinth, three doors with slim black pulls
    p.append(box("plinth", a + 0.01, b - 0.01, -ND + 0.05, 0, 0, 0.08, BLACK))
    p.append(box("carc", a, b, -ND + 0.02, -0.01, 0.08, BASE_TOP - 0.03, BLACK))
    p.append(box("ctop", a - 0.01, b + 0.01, -ND - 0.015, -0.01, BASE_TOP - 0.03, BASE_TOP, WALNUT, 0.002))
    dw = (b - a) / 3
    for i in range(3):
        x = a + i * dw + 0.002
        p.append(box(f"door{i}", x, x + dw - 0.004, -ND - 0.002, -ND + 0.02, 0.085, BASE_TOP - 0.035, WALNUT, 0.002))
        px = x + dw / 2
        p.append(box(f"pull{i}", px - 0.12, px + 0.12, -ND - 0.016, -ND - 0.002, BASE_TOP - 0.07, BASE_TOP - 0.06, BLACK))
    # the niche: walnut-lined box from the cabinet top to 2.60 m, black back, LED under each shelf
    nz1 = 2.60
    p.append(box("n_back", a, b, -0.02, 0, BASE_TOP, nz1, BLACK))
    p.append(box("n_sl", a, a + T, -ND + 0.04, 0, BASE_TOP, nz1, WALNUT, 0.002))
    p.append(box("n_sr", b - T, b, -ND + 0.04, 0, BASE_TOP, nz1, WALNUT, 0.002))
    p.append(box("n_top", a, b, -ND + 0.04, 0, nz1 - T, nz1, WALNUT, 0.002))
    for z in (1.25, 1.70, 2.15):
        p.append(box(f"n_sh{z}", a + T, b - T, -ND + 0.05, -0.02, z - 0.035, z, WALNUT, 0.002))
        p.append(box(f"n_led{z}", a + T + 0.01, b - T - 0.01, -ND + 0.065, -ND + 0.08, z - 0.038, z - 0.035, LED))
    p.append(box("n_ledtop", a + T + 0.01, b - T - 0.01, -ND + 0.065, -ND + 0.08, nz1 - T - 0.003, nz1 - T, LED))
    # slat infill above the niche, up to the fascia
    p.append(box("n_above", a, b, -0.012, 0, nz1, LTOP, BLACK))
    for i in range(int((b - a) // 0.055)):
        x = a + 0.012 + i * 0.055
        p.append(box(f"na_b{i}", x, x + 0.03, -0.04, -0.012, nz1, LTOP, SLAT, 0.002))
    # walnut fascia across the top with an LED line under it washing the slats
    p.append(box("fascia", 0, LW, -0.10, 0, LTOP, LH, WALNUT))
    p.append(box("fascia_led", 0.02, LW - 0.02, -0.095, -0.085, LTOP - 0.004, LTOP, LED))
    return join("taylor_wall", p)


# tray ceiling over Taylor's room (Unreal x / y in cm). The diagonal is the CEO-door wall, its slats on this side.
OUTER = [(1057, -23), (1482, -23), (1482, 780), (1277, 780), (1057, 540)]
INNER = [(1150, 37), (1422, 37), (1422, 720), (1304, 720), (1150, 552)]
CCW = 1.0 if _area(INNER) > 0 else -1.0
STRIPS = [(x, 110.0, 560.0 if x < 1300 else 690.0) for x in (1225.0, 1290.0, 1355.0)]   # linear lights in the recess


def strips():
    p = []
    for k, (x, y0, y1) in enumerate(STRIPS):
        bm = bmesh.new()
        vs = [bm.verts.new(w(q, RECESS_Z - 0.003)) for q in ((x - 1.2, y0), (x + 1.2, y0), (x + 1.2, y1), (x - 1.2, y1))]
        f = bm.faces.new(vs)
        f.normal_update()
        if f.normal.z > 0:
            f.normal_flip()
        p.append(new_obj(f"strip{k}", bm, DOWN))
    return p


def taylor_downlights():
    spots = [(1104, y) for y in (60, 200, 340, 480)] + [(x, 7) for x in (1220, 1360)] + \
            [(1452, y) for y in (150, 400, 650)] + [(1380, 750)]
    p = []
    for k, (x, y) in enumerate(spots):
        bm = bmesh.new()
        ring = [bm.verts.new(w((x + 4.0 * math.cos(t), y + 4.0 * math.sin(t)), SOFFIT_Z - 0.002))
                for t in (2 * math.pi * j / 32 for j in range(32))]
        f = bm.faces.new(ring)
        f.normal_update()
        if f.normal.z > 0:
            f.normal_flip()
        p.append(new_obj(f"tdl{k}", bm, DOWN))
    return join("taylor_downlights", p), spots


pieces = {"taylor_wall": taylor_wall()}
s, f, r, c = ceiling()
pieces["taylor_ceiling"] = join("taylor_ceiling", [s, f, r, c] + strips())
pieces["taylor_downlights"], SPOTS = taylor_downlights()

for name, o in pieces.items():
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.fbx(filepath=OUT + name + ".fbx", use_selection=True, apply_unit_scale=True,
                             mesh_smooth_type="FACE", use_tspace=True, add_leaf_bones=False, bake_anim=False)
    print(f"TAYLOR {name}: {len(o.data.polygons)} faces, dims {tuple(round(d, 3) for d in o.dimensions)}, "
          f"materials {[m.name for m in o.data.materials]}")

# preview of the built-in
scene.render.engine = "CYCLES"
scene.cycles.samples = 48
scene.render.resolution_x, scene.render.resolution_y = 1400, 800
world = bpy.data.worlds.new("w"); scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.15
for k in ("taylor_ceiling", "taylor_downlights"):
    pieces[k].hide_render = True
bpy.ops.mesh.primitive_plane_add(size=30)
bpy.context.active_object.data.materials.append(mat("floor", (0.4, 0.4, 0.4), 0.2))
bpy.ops.object.light_add(type="AREA", location=(2.8, -4.0, 2.6))
key = bpy.context.active_object; key.data.energy = 500; key.data.size = 4
key.rotation_euler = (math.radians(65), 0, 0)
cam_data = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cam_data)
scene.collection.objects.link(cam); scene.camera = cam
cam_data.lens = 22
cam.location = (2.84, -5.2, 1.6)
cam.rotation_euler = (Vector((2.84, 0, 1.4)) - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.render.filepath = OUT + "r_taylor.png"
bpy.ops.render.render(write_still=True)
print("TAYLOR done")
