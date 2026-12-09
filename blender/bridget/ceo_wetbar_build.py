"""Ryan's CEO office: a TV over the fireplace and a dressed-up wet bar (2026-12-09).

Ryan: "Did I tell you to add a TV above my fireplace? If not, can you? Might as well get some entertainment in
there. And spice up my wetbar! Something like this... ish" (with a reference photo).

The reference, as described to me: a dark walnut back wall with thin light inlay lines in a chevron pattern, three
floating walnut shelves lit underneath holding bottles and glassware, three brass-and-glass tube lights across the
top, a black marble waterfall island with the same walnut inlay on its front and a light under the counter lip, an
undermount sink with a tall chrome faucet in the back counter, and three tan leather bar stools with walnut frames
and brass trim. "Something like this... ish": the feel, not a copy.

Pieces (front -Y; materials named for the Unreal slots):
- tv: 65-inch flat screen, 1.45 x 0.83 m, 3 cm thick on a 1 cm wall plate. Origin at the back, bottom centre.
- bar_wall: a walnut panel 2.06 x 3.20 m, 2 cm thick, with raised light inlay strips in nested chevrons. Origin at
  the back, bottom centre (the back sits on the wall).
- bar_shelves: three floating walnut shelves, 1.70 m x 0.26 m, at 1.35 / 1.75 / 2.15 m, with an LED strip under
  each front edge. Origin at the back, floor level, centre.
- bar_back: the back counter, 2.02 x 0.55 m, 0.92 m high. Walnut doors, a black marble top, a black undermount
  sink and a tall chrome gooseneck faucet. Origin at the back, bottom centre.
- bar_island: a black marble waterfall island, 1.80 x 0.75 m, 1.05 m high. The marble top runs down both ends to
  the floor. The stool side has a 0.22 m overhang, a walnut front with the same chevron inlay, and an LED under
  the lip. Origin at the base centre; the stool side is -Y.
- bar_stool: tan leather seat with a low back on a walnut four-leg frame, a brass foot ring and brass trim on the
  seat edge, seat 0.76 m. Origin at the base centre; the sitter faces -Y.
- bar_pendant / bar_pendant_s: a clear glass tube with brass caps and a warm filament, on a brass rod, 0.95 m
  drop (from the 3.40 m tray ceiling) or 0.75 m (from the 3.20 m soffit), so both hang to 2.45 m. Origin at the
  ceiling mount.
Usage:  blender --background --factory-startup --python ceo_wetbar_build.py -- <work folder>
"""
import os, sys

_here = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(_here, "ceo_office_build.py"), encoding="utf-8-sig").read()
exec(compile(_src[:_src.index("pieces = {")], "ceo_office_build.py", "exec"))     # helpers, materials, builders
_e = _src.index("def export(")
exec(compile(_src[_e:_src.index("\n\n\n", _e)], "ceo_office_build.py", "exec"))      # its FBX export

INLAY = mat("inlay", (0.62, 0.47, 0.30), 0.45)          # light maple line
COGNAC = mat("cognac", (0.36, 0.17, 0.07), 0.45)        # tan / cognac leather
SCREEN = mat("screen", (0.005, 0.005, 0.006), 0.05)
SINK = mat("sink", (0.015, 0.015, 0.017), 0.25)


def clip(p, q, x0, x1, z0, z1):
    """Liang-Barsky: clip segment p-q (x, z) to the rectangle, or None."""
    t0, t1 = 0.0, 1.0
    dx, dz = q[0] - p[0], q[1] - p[1]
    for pp, qq in ((-dx, p[0] - x0), (dx, x1 - p[0]), (-dz, p[1] - z0), (dz, z1 - p[1])):
        if abs(pp) < 1e-12:
            if qq < 0:
                return None
            continue
        t = qq / pp
        if pp < 0:
            t0 = max(t0, t)
        else:
            t1 = min(t1, t)
    if t0 >= t1:
        return None
    return (p[0] + t0 * dx, p[1] + t0 * dz), (p[0] + t1 * dx, p[1] + t1 * dz)


def strip(name, a, b, y0, y1, w, material):
    """A flat strip w wide from a to b (x, z), from y0 to y1."""
    d = Vector((b[0] - a[0], b[1] - a[1]))
    n = Vector((-d.y, d.x)).normalized() * (w / 2)
    bm = bmesh.new()
    vs = []
    for y in (y0, y1):
        for c in ((a[0] + n.x, a[1] + n.y), (b[0] + n.x, b[1] + n.y), (b[0] - n.x, b[1] - n.y), (a[0] - n.x, a[1] - n.y)):
            vs.append(bm.verts.new((c[0], y, c[1])))
    for f in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
        bm.faces.new([vs[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return new_obj(name, bm, material)


def chevrons(tag, x0, x1, z0, z1, y, a=0.22, w=0.006, proud=0.003):
    """Nested chevrons on the plane y (facing -Y): rows of V's, a wide and a tall, clipped to the rectangle."""
    out = []
    xs = [x0 - a + i * a for i in range(int((x1 - x0) / a) + 3)]
    zr = z0 - a
    k = 0
    while zr < z1 + a:
        for i in range(len(xs) - 1):
            p = (xs[i], zr + (a if i % 2 else 0.0))
            q = (xs[i + 1], zr + (0.0 if i % 2 else a))
            c = clip(p, q, x0, x1, z0, z1)
            if c and (Vector(c[1]) - Vector(c[0])).length > 0.01:
                out.append(strip(f"{tag}{k}", c[0], c[1], y - proud, y, w, INLAY))
                k += 1
        zr += a
    return out


# ---------------------------------------------------------------- TV
def tv():
    W, H, T = 1.45, 0.83, 0.03
    p = [box("plate", -0.20, 0.20, -0.01, 0.0, 0.25, 0.58, BLACK),
         box("body", -W / 2, W / 2, -0.01 - T, -0.01, 0.0, H, BLACK, 0.003),
         box("screen", -W / 2 + 0.008, W / 2 - 0.008, -0.0415, -0.0405, 0.008, H - 0.008, SCREEN)]
    return join("tv", p)


# ---------------------------------------------------------------- back wall, shelves, back counter
WW, WH = 2.06, 3.20


def bar_wall():
    p = [box("panel", -WW / 2, WW / 2, -0.02, 0.0, 0.0, WH, WALNUT)]
    p += chevrons("ch", -WW / 2, WW / 2, 0.0, WH, -0.02)
    return join("bar_wall", p)


SHELVES = (1.35, 1.75, 2.15)
SL, SD, ST = 1.70, 0.26, 0.04


def bar_shelves():
    p = []
    for i, z in enumerate(SHELVES):
        p.append(box(f"shelf{i}", -SL / 2, SL / 2, -SD, 0.0, z - ST, z, WALNUT, 0.002))
        p.append(box(f"led{i}", -SL / 2 + 0.02, SL / 2 - 0.02, -SD + 0.015, -SD + 0.03, z - ST - 0.003, z - ST, LED))
    return join("bar_shelves", p)


def bar_back():
    W, D, H = 2.02, 0.55, 0.92
    hw = W / 2
    p = [box("carcass", -hw, hw, -D + 0.02, 0.0, 0.08, H - 0.03, BLACK),
         box("plinth", -hw + 0.02, hw - 0.02, -D + 0.06, 0.0, 0.0, 0.08, BLACK),
         box("kick_led", -hw + 0.03, hw - 0.03, -D + 0.055, -D + 0.06, 0.01, 0.015, LED)]
    sx, sw, sd = 0.45, 0.20, 0.17                     # undermount sink, right of centre
    # marble top with a hole for the sink: four pieces around the opening
    t0, t1 = H - 0.03, H
    yf = -D - 0.015
    p += [box("top_l", -hw - 0.01, sx - sw, yf, 0.0, t0, t1, MARBLE),
          box("top_r", sx + sw, hw + 0.01, yf, 0.0, t0, t1, MARBLE),
          box("top_f", sx - sw, sx + sw, yf, -0.30 - sd, t0, t1, MARBLE),
          box("top_b", sx - sw, sx + sw, -0.30 + sd, 0.0, t0, t1, MARBLE)]
    cy = -0.30
    p += [box("sink_floor", sx - sw, sx + sw, cy - sd, cy + sd, t0 - 0.16, t0 - 0.15, SINK),
          box("sink_wl", sx - sw - 0.01, sx - sw, cy - sd, cy + sd, t0 - 0.16, t0, SINK),
          box("sink_wr", sx + sw, sx + sw + 0.01, cy - sd, cy + sd, t0 - 0.16, t0, SINK),
          box("sink_wf", sx - sw, sx + sw, cy - sd - 0.01, cy - sd, t0 - 0.16, t0, SINK),
          box("sink_wb", sx - sw, sx + sw, cy + sd, cy + sd + 0.01, t0 - 0.16, t0, SINK),
          lathe("drain", [(0.0, 0.0), (0.03, 0.0), (0.03, 0.003), (0.0, 0.003)], CHROME, at=(sx, cy, t0 - 0.15))]
    # tall chrome gooseneck faucet behind the sink, spout over the drain
    base = Vector((sx, -0.07, H))
    pts = [base, base + Vector((0, 0, 0.34))]
    r = 0.115
    for k in range(1, 11):
        a = math.pi * k / 10
        pts.append(base + Vector((0, -r + r * math.cos(a), 0.34 + r * math.sin(a))))
    pts.append(pts[-1] + Vector((0, 0, -0.06)))
    p.append(tube("faucet", pts, 0.013, CHROME))
    p.append(lathe("faucet_base", [(0.0, 0.0), (0.03, 0.0), (0.03, 0.03), (0.022, 0.04), (0.0, 0.04)], CHROME,
                   at=(sx, -0.07, H)))
    p.append(tube("lever", [base + Vector((0.03, 0, 0.12)), base + Vector((0.10, 0, 0.15))], 0.006, CHROME))
    # walnut doors: four, handle-less with a finger groove at the top
    n, dw = 4, W / 4
    for i in range(n):
        x0 = -hw + i * dw + 0.003
        p.append(box(f"door{i}", x0, x0 + dw - 0.006, -D, -D + 0.02, 0.085, H - 0.065, WALNUT, 0.002))
    p.append(box("groove", -hw, hw, -D + 0.005, -D + 0.02, H - 0.065, H - 0.03, BLACK))
    return join("bar_back", p)


# ---------------------------------------------------------------- island
def bar_island():
    L, D, H, T = 1.80, 0.75, 1.05, 0.05
    hl = L / 2
    over = 0.22                                      # knee room on the stool side (-Y)
    yf, yb = -D / 2, D / 2
    p = [box("top", -hl, hl, yf, yb, H - T, H, MARBLE, 0.003),
         box("end_l", -hl, -hl + T, yf, yb, 0.0, H - T, MARBLE, 0.003),
         box("end_r", hl - T, hl, yf, yb, 0.0, H - T, MARBLE, 0.003)]
    cf = yf + over                                   # cabinet front face (stool side)
    p.append(box("body", -hl + T, hl - T, cf, yb - 0.02, 0.0, H - T, BLACK))
    p.append(box("front", -hl + T, hl - T, cf - 0.02, cf, 0.0, H - T, WALNUT))
    p += chevrons("ich", -hl + T, hl - T, 0.0, H - T, cf - 0.02, a=0.18)
    p.append(box("lip_led", -hl + T + 0.02, hl - T - 0.02, yf + 0.02, yf + 0.035, H - T - 0.004, H - T, LED))
    p.append(box("foot_rail_back", -hl + T, hl - T, yb - 0.02, yb, 0.0, 0.08, BLACK))   # bartender side kick
    # brass foot rail along the stool side
    p.append(tube("foot_rail", [Vector((-hl + 0.12, cf - 0.10, 0.22)), Vector((hl - 0.12, cf - 0.10, 0.22))], 0.014, GOLD))
    for x in (-hl + 0.18, 0.0, hl - 0.18):
        p.append(tube(f"rail_post{x:.2f}", [Vector((x, cf - 0.10, 0.22)), Vector((x, cf - 0.10, 0.12)),
                                            Vector((x, cf - 0.02, 0.12))], 0.008, GOLD, rad=0.03))
    return join("bar_island", p)


# ---------------------------------------------------------------- stool
def bar_stool():
    S = 0.20                                         # leg spread half-width at the floor
    seat = 0.76
    p = []
    for sx_ in (-1, 1):
        for sy in (-1, 1):
            p.append(tube(f"leg{sx_}{sy}", [Vector((sx_ * S, sy * S, 0.0)), Vector((sx_ * 0.16, sy * 0.16, seat - 0.06))],
                          0.016, WALNUT, segs=12))
    ring = torus("ring", 0.185, 0.009, GOLD)
    ring.location = (0, 0, 0.28)
    apply_mods(ring)
    for v in ring.data.vertices:
        v.co.z += 0.28
    ring.location = (0, 0, 0)
    p.append(ring)
    for k, a in enumerate((0, 90, 180, 270)):          # walnut stretchers above the ring
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        p.append(tube(f"str{k}", [Vector((0.17 * c - 0.17 * s, 0.17 * s + 0.17 * c, 0.5)),
                                  Vector((0.17 * c + 0.17 * s, 0.17 * s - 0.17 * c, 0.5))], 0.01, WALNUT, segs=10))
    p.append(box("seat_frame", -0.21, 0.21, -0.20, 0.20, seat - 0.07, seat - 0.04, WALNUT, 0.004))
    p.append(cushion("seat", -0.215, 0.215, -0.205, 0.205, seat - 0.045, seat + 0.03, COGNAC, 0.02))
    p.append(box("trim", -0.216, 0.216, -0.206, 0.206, seat - 0.048, seat - 0.04, GOLD))
    # low back, leaning back a little, on two walnut posts (the back is on +Y, the sitter faces -Y)
    for sx_ in (-1, 1):
        p.append(tube(f"bpost{sx_}", [Vector((sx_ * 0.15, 0.19, seat - 0.05)), Vector((sx_ * 0.15, 0.215, seat + 0.20))],
                      0.012, WALNUT, segs=10))
    bk = cushion("back", -0.20, 0.20, 0.17, 0.215, seat + 0.10, seat + 0.27, COGNAC, 0.015)
    p.append(rotate(bk, "X", -8, (0, 0.19, seat + 0.10)))
    return join("bar_stool", p)


# ---------------------------------------------------------------- pendant
def bar_pendant(name="bar_pendant", DROP=0.95):
    p = [lathe("canopy", [(0.0, 0.0), (0.06, 0.0), (0.06, -0.012), (0.045, -0.025), (0.0, -0.025)], GOLD),
         lathe("rod", [(0.005, -0.02), (0.005, -(DROP - 0.36))], GOLD, segs=16, smooth_profile=False)]
    t = -(DROP - 0.36)
    p.append(lathe("cap_top", [(0.0, t), (0.05, t), (0.05, t - 0.03), (0.0, t - 0.03)], GOLD, smooth_profile=False))
    p.append(lathe("tube", [(0.042, t - 0.03), (0.042, t - 0.33)], GLASS, smooth_profile=False))
    p.append(lathe("cap_bot", [(0.0, t - 0.33), (0.05, t - 0.33), (0.05, t - 0.36), (0.0, t - 0.36)], GOLD,
                   smooth_profile=False))
    p.append(lathe("filament", [(0.008, t - 0.06), (0.008, t - 0.30)], LED, segs=16, smooth_profile=False))
    return join(name, p)


pieces = {"tv": tv(), "bar_wall": bar_wall(), "bar_shelves": bar_shelves(), "bar_back": bar_back(),
          "bar_island": bar_island(), "bar_stool": bar_stool(), "bar_pendant": bar_pendant(),
          "bar_pendant_s": bar_pendant("bar_pendant_s", 0.75)}
for name, o in pieces.items():
    export(o, name)

# ---------------------------------------------------------------- preview: the bar as it will stand, and the TV
scene.render.engine = "CYCLES"
scene.cycles.samples = 48
scene.render.resolution_x, scene.render.resolution_y = 1400, 900
world = bpy.data.worlds.new("w"); scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.3
bpy.ops.mesh.primitive_plane_add(size=30)
bpy.context.active_object.data.materials.append(mat("floor", (0.3, 0.3, 0.3), 0.3))
bpy.ops.object.light_add(type="AREA", location=(0.0, -4.5, 2.8))
key = bpy.context.active_object; key.data.energy = 700; key.data.size = 4
key.rotation_euler = (math.radians(60), 0, 0)
# bar wall on y = 0 facing -Y, everything in front of it, as in the office
pieces["bar_wall"].location = (0, 0, 0)
pieces["bar_shelves"].location = (0, -0.02, 0)
pieces["bar_back"].location = (0, -0.02, 0)
pieces["bar_pendant_s"].hide_render = True
pieces["bar_island"].location = (0, -0.57 - 1.0 - 0.375, 0)
st = pieces["bar_stool"]
st.location = (-0.55, -2.6, 0)
st.rotation_euler = (0, 0, math.pi)                            # sitter faces the bar
for k, x in enumerate((0.0, 0.55)):
    c = st.copy(); c.data = st.data; scene.collection.objects.link(c)
    c.location = (x, -2.6, 0)
pd = pieces["bar_pendant"]
pd.location = (-0.6, -1.95, 3.2)
for x in (0.0, 0.6):
    c = pd.copy(); c.data = pd.data; scene.collection.objects.link(c)
    c.location = (x, -1.95, 3.2)
pieces["tv"].location = (3.2, 0.0, 1.42)
cam_data = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cam_data)
scene.collection.objects.link(cam); scene.camera = cam
cam_data.lens = 24
cam.location = (1.6, -5.6, 1.9)
cam.rotation_euler = (Vector((0.6, -0.8, 1.3)) - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.render.filepath = OUT + "r_wetbar.png"
bpy.ops.render.render(write_still=True)
print("CEOWETBAR done")
