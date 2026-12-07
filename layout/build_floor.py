"""Builds and renders floor 1 of Agent Wurkspace from floor1.json.

Each catalog piece is built once (with the same photoreal builders as the
gallery renders) into a hidden source collection, then placed as collection
instances. Walls come from the layout: walnut-panelled solid walls, black
steel glass fronts with doors, a glass curtain wall on the window sides, and
the elevator core.

usage: python build_floor.py OUT.png RES_X SPP SPECS_DIR floor1.json HQ_DIR [cam]
"""
import sys, os, json, math, random
OUT_PNG, RESX, SPP = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
SPECS, LAYOUT, HQ = sys.argv[4], sys.argv[5], sys.argv[6]
CAM = sys.argv[7] if len(sys.argv) > 7 else "front"
sys.argv = [sys.argv[0], os.path.dirname(OUT_PNG) or ".", str(RESX), str(SPP), SPECS]
sys.path.insert(0, HQ)
import bpy, bmesh
from mathutils import Vector, Euler
import hq_pieces as H
import hq_all as A
S = A.S

L = json.load(open(LAYOUT))
sc = H.reset()
sc.render.resolution_x = RESX
sc.render.resolution_y = int(RESX * 0.625)
sc.cycles.max_bounces = 8
sc.cycles.adaptive_threshold = 0.03

# ------------------------------------------------------------- collections
src_root = bpy.data.collections.new("sources")
sc.collection.children.link(src_root)
bpy.context.view_layer.layer_collection.children["sources"].exclude = True

BUILDERS = {pid: fn for pid, (fn, _m, _g) in H.PIECES.items()}
BUILDERS.update(A.CUSTOM)
SPEC = {p["id"]: p for p in list(S.PIECES) + list(S._build_per_agent())}
SRC = {}
CUT = 2.6   # cutaway wall height, like the concept


def conf_table(w, l):
    W = H.wood("walnut", "Y"); D = A.mat_for("black_steel")
    H.box("top", (w, l, 0.05), (0, 0, 0.725), W, bevel=0.006)
    for s in (-1, 1):
        H.box(f"leg{s}", (w * 0.55, 0.06, 0.70), (0, s * (l / 2 - 0.45), 0.35), D, bevel=0.004)
        H.box(f"foot{s}", (w * 0.75, 0.08, 0.02), (0, s * (l / 2 - 0.45), 0.01), D, bevel=0.004)
    H.box("spine", (0.05, l - 0.9, 0.06), (0, 0, 0.55), D, bevel=0.004)


def counter(w, l, h):
    W = H.wood("walnut", "X")
    top = A._noise_color("quartz", (0.86, 0.85, 0.81), var=0.08, scale=2, rough=0.25, bump=0.02, coat=0.3)
    H.box("base", (w - 0.04, l - 0.06, h - 0.14), (0, 0, (h - 0.14) / 2 + 0.1), W, bevel=0.004)
    H.box("kick", (w - 0.12, l - 0.14, 0.1), (0, 0, 0.05), CAP, bevel=0)
    H.box("top", (w, l, 0.04), (0, 0, h - 0.02), top, bevel=0.004)


def source(key, make):
    if key in SRC: return SRC[key]
    before = set(bpy.data.objects)
    make()
    col = bpy.data.collections.new("src_" + key); src_root.children.link(col)
    for ob in set(bpy.data.objects) - before:
        for c in list(ob.users_collection): c.objects.unlink(ob)
        col.objects.link(ob)
    SRC[key] = col
    return col


def make_piece(pid):
    if pid in BUILDERS:
        return lambda: BUILDERS[pid]()
    pc = SPEC[pid]
    def mk():
        glow = A.build(pc)
        A.add_glow_lights(glow, 0.0)
    return mk


def place(it):
    pid = it["piece"]
    if pid == "@conf_table":
        w, l = it["size"]; key = f"conf_{w}_{l}"
        col = source(key, lambda: conf_table(w, l))
    elif pid == "@counter":
        w, l, h = it["size"]; key = f"counter_{w}_{l}_{h}"
        col = source(key, lambda: counter(w, l, h))
    else:
        col = source(pid, make_piece(pid))
    e = bpy.data.objects.new(pid, None)
    e.instance_type = "COLLECTION"; e.instance_collection = col
    e.location = it["pos"]; e.rotation_euler = (0, 0, math.radians(it["rot"]))
    sc.collection.objects.link(e)


# ------------------------------------------------------------- materials
GLASS = H.simple("glass", (0.92, 0.96, 0.97), rough=0.0, transmission=1.0, ior=1.45)
EXT_GLASS = H.simple("ext_glass", (0.80, 0.90, 0.93), rough=0.02, transmission=1.0, ior=1.3)
STEEL = A.mat_for("black_steel")
PANEL = H.wood("walnut", "Z")
CORE = A._noise_color("core_stone", (0.09, 0.085, 0.08), var=0.12, scale=3, rough=0.45, bump=0.1, coat=0.2)
DOOR = H.brushed("elevator_steel", (0.62, 0.60, 0.57), 0.2, "Z")
CAP = H.simple("cap", (0.02, 0.02, 0.022), metallic=0.6, rough=0.35)


def seg_box(name, a, b, t, z0, z1, mat, along0=0.0, along1=None, bevel=0.002):
    a = Vector((*a, 0)); b = Vector((*b, 0)); d = b - a; ln = d.length
    along1 = ln if along1 is None else along1
    u = d.normalized()
    c = a + u * (along0 + along1) / 2
    ob = H.box(name, (along1 - along0, t, z1 - z0), (c.x, c.y, (z0 + z1) / 2), mat, bevel=bevel)
    ob.rotation_euler = (0, 0, math.atan2(u.y, u.x))
    return ob


def build_wall(i, w):
    a, b, t, h, kind = w["a"], w["b"], w["thick"], min(w["height"], CUT), w["kind"]
    ln = (Vector(b) - Vector(a)).length
    nm = f"wall{i}"
    if kind == "solid":
        door = w.get("door")
        spans = [(0, door[0]), (door[0] + door[1], ln)] if door else [(0, ln)]
        for k, (s0, s1) in enumerate(spans):
            seg_box(f"{nm}_{k}", a, b, t, 0, h, PANEL, s0, s1, bevel=0.003)
            seg_box(f"{nm}_{k}_base", a, b, t + 0.012, 0, 0.08, CAP, s0, s1)
        if door:   # doorway: header above a 2.2 m opening
            seg_box(nm + "_header", a, b, t, 2.2, h, PANEL, door[0], door[0] + door[1], bevel=0.003)
        seg_box(nm + "_cap", a, b, t + 0.004, h - 0.01, h + 0.01, CAP)
    elif kind == "core":
        seg_box(nm, a, b, t, 0, h, CORE)
        u = (Vector(b) - Vector(a)).normalized()
        for off in ((ln / 2,) if ln < 4.5 else (ln / 2 - 1.45, ln / 2 + 1.45)):
            seg_box(nm + f"_frame{off:.1f}", a, b, t + 0.06, 0, 2.5, STEEL, off - 0.65, off + 0.65)
            seg_box(nm + f"_door{off:.1f}", a, b, t + 0.08, 0, 2.38, DOOR, off - 0.55, off + 0.55, bevel=0.003)
            seg_box(nm + f"_seam{off:.1f}", a, b, t + 0.085, 0, 2.38, STEEL, off - 0.004, off + 0.004, bevel=0)
    else:   # glass fronts and curtain wall
        pane = GLASS if kind == "glass" else EXT_GLASS
        step = 1.35 if kind == "glass" else 1.5
        mt = 0.05 if kind == "glass" else 0.08
        door = w.get("door")
        n = max(1, round(ln / step))
        posts = [ln * k / n for k in range(n + 1)]
        if door:
            d0, dw = door
            posts = [p for p in posts if not (d0 - 0.25 < p < d0 + dw + 0.25)] + [d0, d0 + dw]
            posts.sort()
        for p in posts:
            seg_box(f"{nm}_post{p:.2f}", a, b, mt, 0, h, STEEL, p - mt / 2, p + mt / 2)
        seg_box(nm + "_head", a, b, mt, h - 0.06, h, STEEL)
        seg_box(nm + "_sill", a, b, mt, 0, 0.05, STEEL)
        if kind == "window":
            seg_box(nm + "_spandrel", a, b, mt * 0.9, 1.05, 1.1, STEEL)
        seg_box(nm + "_glass", a, b, 0.012, 0.05, h - 0.06, pane, bevel=0)
        if door:
            d0, dw = door
            seg_box(nm + "_handle", a, b, 0.07, 0.95, 1.95, H.brushed("handle", (0.05, 0.05, 0.05), 0.3),
                    d0 + dw - 0.12, d0 + dw - 0.09, bevel=0.004)


def stairs():
    """The enclosed stairwell's switchback, from the boxes make_layout.py puts on the stairs room."""
    W = H.wood("walnut", "X")
    for r in L["rooms"]:
        for bx in r.get("boxes", []):
            H.box(bx["name"], tuple(bx["size"]), tuple(bx["center"]), GLASS if bx["kind"] == "glass" else W,
                  bevel=0 if bx["kind"] == "glass" else 0.004)


def context():
    fb = L["bounds"]
    w = fb["x1"] - fb["x0"]; d = fb["y1"] - fb["y0"]; cy = (fb["y0"] + fb["y1"]) / 2
    H.box("slab", (w + 0.6, d + 0.6, 0.35), (0, cy, -0.18), STEEL, bevel=0.01)
    floor = H.floor_mat()
    H.box("floor", (w - 0.1, d - 0.1, 0.02), (0, cy, -0.01), floor, bevel=0)
    # the tower below, dark glass with spandrels
    facade = A._noise_color("facade", (0.03, 0.045, 0.06), var=0.25, scale=0.4, rough=0.08, metallic=0.6, bump=0)
    H.box("tower", (w + 0.5, d + 0.5, 36), (0, cy, -18.4), facade, bevel=0)
    for z in range(-1, -36, -4):
        H.box(f"band{z}", (w + 0.62, d + 0.62, 0.25), (0, cy, z), A.mat_for("brass"), bevel=0)
    sea = H.simple("sea", (0.02, 0.09, 0.13), rough=0.08, coat=0.3)
    H.box("sea", (3000, 3000, 1), (0, 900, -45), sea, bevel=0)
    land = A._noise_color("land", (0.12, 0.13, 0.10), var=0.3, scale=0.05, rough=0.9, bump=0)
    H.box("land", (900, 520, 1), (0, -230, -44.6), land, bevel=0)
    rnd = random.Random(7)
    tw = [A._noise_color(f"tw{k}", c, var=0.2, scale=0.3, rough=r, metallic=m, bump=0) for k, (c, r, m) in enumerate([
        ((0.05, 0.07, 0.09), 0.06, 0.7), ((0.55, 0.55, 0.52), 0.6, 0.0), ((0.12, 0.16, 0.18), 0.1, 0.5),
        ((0.75, 0.73, 0.68), 0.5, 0.0)])]
    for k in range(110):
        ang = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(55, 260)
        x, y = math.cos(ang) * r, math.sin(ang) * r - 30
        if y > 25 or y < -200: continue
        if x > 0 and y < -20 and r < 150: continue      # keep the camera's sight line clear
        hgt = rnd.uniform(25, 75)
        H.box(f"tower{k}", (rnd.uniform(12, 24), rnd.uniform(12, 24), hgt), (x, y, -44 + hgt / 2), rnd.choice(tw), bevel=0)


def lights():
    w = bpy.data.worlds.new("sky"); w.use_nodes = True
    nt = w.node_tree; bg = nt.nodes["Background"]
    try:
        sky = nt.nodes.new("ShaderNodeTexSky")
        sky.sun_elevation = math.radians(14); sky.sun_rotation = math.radians(225)
        try: sky.sun_disc = False
        except Exception: pass
        nt.links.new(sky.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 0.35
    except Exception:
        bg.inputs["Color"].default_value = (0.5, 0.62, 0.8, 1); bg.inputs["Strength"].default_value = 0.6
    sc.world = w
    sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 3.2; sun.angle = math.radians(1.5)
    sun.color = (1.0, 0.80, 0.58)
    so = H.link(bpy.data.objects.new("sun", sun)); so.rotation_euler = Euler((math.radians(68), 0, math.radians(-135)))
    for r in L["rooms"]:
        x0, y0, x1, y1 = r["rect"]
        a = bpy.data.lights.new("ceil_" + r["id"], "AREA"); a.shape = "RECTANGLE"
        a.size = (x1 - x0) * 0.7; a.size_y = (y1 - y0) * 0.7
        a.energy = (x1 - x0) * (y1 - y0) * 9; a.color = (1.0, 0.86, 0.68)
        o = H.link(bpy.data.objects.new("ceil_" + r["id"], a)); o.location = ((x0 + x1) / 2, (y0 + y1) / 2, 3.15)


def camera():
    cam = bpy.data.cameras.new("cam")
    co = H.link(bpy.data.objects.new("cam", cam)); sc.camera = co
    if CAM == "top":
        cam.type = "ORTHO"; cam.ortho_scale = 34
        co.location = (0, 0, 80); co.rotation_euler = (0, 0, 0)
        return
    cam.lens = 30
    target = Vector((0.0, 0.8, 0.0))
    co.location = Vector((19.5, -26, 33))
    co.rotation_euler = (target - co.location).to_track_quat("-Z", "Y").to_euler()


for i, wl in enumerate(L["walls"]):
    build_wall(i, wl)
if any(r['id'] == 'stairs' for r in L['rooms']): stairs()
for it in L["items"]:
    place(it)
context(); lights(); camera()
sc.render.filepath = OUT_PNG
bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT_PNG[:-4] + ".blend")
print("rendered floor", len(SRC), "sources", flush=True)
