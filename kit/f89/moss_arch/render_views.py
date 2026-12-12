"""Review renders for the moss arch (raking side light, oblique depth check, close-up, warm 'magazine' view).
usage: bpyenv/bin/python render_views.py in.glb outdir [views...]   views: rake oblique close mag top
The glb's own materials are used unchanged."""
import sys, math, os, bpy
from mathutils import Vector

src, outdir = sys.argv[1], sys.argv[2]
views = sys.argv[3:] or ["rake", "oblique", "close", "mag"]
SAMPLES = int(os.environ.get("SAMPLES", "64"))
RESF = float(os.environ.get("RESF", "1.0"))

def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=src)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = SAMPLES
    try:
        sc.cycles.use_denoising = True; sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    # floor + side return walls so the piece sits in a room
    def plane(name, size, loc, rot, col, rough=0.6):
        bpy.ops.mesh.primitive_plane_add(size=size, location=loc, rotation=rot)
        o = bpy.context.object; o.name = name
        m = bpy.data.materials.new(name); m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = col; b.inputs["Roughness"].default_value = rough
        o.data.materials.append(m); return o
    plane("floor", 30, (0, -5, 0), (0, 0, 0), (0.42, 0.30, 0.20, 1), 0.45)
    plane("ceiling", 30, (0, -5, 4.0), (math.pi, 0, 0), (0.7, 0.68, 0.64, 1))
    return sc, bg

def cam(sc, loc, look, lens, rx, ry):
    c = bpy.data.objects.get("C")
    if c is None:
        c = bpy.data.objects.new("C", bpy.data.cameras.new("C")); sc.collection.objects.link(c)
    sc.camera = c; c.data.lens = lens; c.location = loc
    c.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    sc.render.resolution_x, sc.render.resolution_y = int(rx * RESF), int(ry * RESF)

def clear_lights():
    for o in list(bpy.data.objects):
        if o.type == "LIGHT": bpy.data.objects.remove(o)

def sun(sc, direction, e, col=(1, 0.93, 0.82), ang=1.5):
    d = bpy.data.lights.new("S", "SUN"); d.energy = e; d.color = col; d.angle = math.radians(ang)
    o = bpy.data.objects.new("S", d); sc.collection.objects.link(o)
    o.rotation_euler = Vector(direction).to_track_quat("-Z", "Y").to_euler()

def point(sc, loc, w, col=(1, 0.78, 0.55), r=0.25):
    d = bpy.data.lights.new("P", "POINT"); d.energy = w; d.color = col; d.shadow_soft_size = r
    o = bpy.data.objects.new("P", d); sc.collection.objects.link(o); o.location = loc

def area(sc, loc, look, e, size, col=(1, 0.9, 0.8)):
    d = bpy.data.lights.new("A", "AREA"); d.energy = e; d.size = size; d.color = col
    o = bpy.data.objects.new("A", d); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()

sc, bg = setup()
for v in views:
    clear_lights()
    if v in ("rake", "oblique", "close", "top"):
        bg.inputs[0].default_value = (0.55, 0.55, 0.55, 1); bg.inputs[1].default_value = 0.18
        sun(sc, (1.0, 0.30, -0.42), 6.5)                 # grazing light from the left
        area(sc, (0, -6, 2.5), (0, 0, 1.8), 260, 4, (0.85, 0.9, 1.0))   # weak cool fill
    if v == "rake":
        cam(sc, (0, -9.6, 2.0), (0, 0, 2.0), 62, 1000, 1000)
    elif v == "oblique":
        cam(sc, (-3.3, -4.4, 1.55), (0.25, -0.25, 1.75), 32, 1000, 1000)
    elif v == "close":
        cam(sc, (0.75, -2.05, 1.55), (0.55, -0.15, 1.45), 45, 1000, 1000)
    elif v == "top":
        cam(sc, (-1.2, -2.3, 3.2), (-0.9, -0.2, 2.6), 40, 1000, 1000)
    elif v == "mag":
        bg.inputs[0].default_value = (0.9, 0.75, 0.6, 1); bg.inputs[1].default_value = 0.035
        for (x, y, z, w) in [(-0.9, -1.1, 3.0, 55), (0.1, -1.4, 3.2, 55), (0.9, -1.0, 2.7, 55), (-0.3, -1.6, 2.4, 45),
                             (1.4, -1.5, 3.4, 45), (-0.2, -0.9, 2.9, 40)]:
            point(sc, (x, y, z), w * 0.5)
        area(sc, (0, -3.5, 3.9), (0, -0.5, 1.5), 110, 3.0, (1, 0.82, 0.62))
        area(sc, (-4, -2.5, 3.0), (0, 0, 2.0), 70, 2.0, (1, 0.85, 0.7))
        cam(sc, (0, -8.2, 1.55), (0, 0, 1.95), 44, 900, 900)
    sc.render.filepath = os.path.join(outdir, f"view_{v}.png")
    bpy.ops.render.render(write_still=True)
    print("rendered", sc.render.filepath)
