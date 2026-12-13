"""Job 327, wonder_skybridges: glass sky bridges between the downtown towers, each one a lounge bar with views.
Photoreal pass (job 460): same prefix wsbx_, same folder City/Wonders/SkyBridges, edits this script in place.

SWARM.md job 327, word for word:
"Downtown: 3 to 5 glass sky bridges between neighbouring towers, each with a lounge bar and views (Dubai look)"

SWARM.md job 460 (this pass), word for word:
"Photoreal pass on wonder_skybridges.py (job 327) by a different AI family from its author (SubQ Savant), edits
that script"

The pass rule that binds this job (SWARM.md, "Detail and props (94-111)"):
"These edit the named script in place (same prefix, same folder): real meshes instead of engine cubes, real
thickness and materials, lit glass, no browns, no people. Keep what it places where it places it unless something is
plainly wrong; log any move."

What it builds and where (label prefix wsbx_, folder City/Wonders/SkyBridges):
- 3 to 5 enclosed sky bridges between neighbouring towers of the business district (the downtown grid of
  city_plan). A pair qualifies when the two facing walls are 25 to 60 m apart at bridge height and both towers are
  taller than 120 m. The bridge sits at 60 to 75 percent of the shorter tower's height. Only when fewer than three
  pairs pass that exact test (towers set back with height, so their walls at bridge height are further apart than
  their plan) the 25-60 m is measured at the street instead, and the log says so.
- Each bridge is a steel truss under a glass tube: a stone deck, a continuous elliptical glass shell on steel ribs
  and spines, a dark portal frame at each tower wall (flush, no gap), a lounge with sofas, lounge chairs, coffee
  tables and rugs, a backlit quartz bar with stools, a mirrored back bar with lit shelves and bottles,
  planters with real shrubs, warm emissive edge lines, pendants and warm, shadowless point lights. Invented names
  only, no people, no brands, no browns.
- Towers are found at run time from the actors already in the level (towx_ generated towers, hqk_ / bldk_ real
  buildings, entx_ enterable towers), grouped by city_plan block. Wall positions come from line traces at bridge
  height, never from a guess, so the tube meets the real facade at every height it spans.
- Additions only: the only actors destroyed are its own wsbx_ ones at the start (idempotent re-run). Every bridge
  corridor is checked with city_clear.Clearance before anything is placed; a blocked corridor is skipped and
  logged. Nothing existing is moved, hidden, re-materialed or deleted.

Dec 13 photoreal pass (job 460). What changed:
- No engine primitives left: every cube, cylinder and sphere is now a real generated mesh with a real section and
  thickness (glass 2.4 cm, HSS mullions, I-beam chords, tube truss webs, chamfered stone and quartz slabs, lathed
  bottles, pendants, stools and tables). The meshes are made in /Game/City/Wonders/SkyBridges and instanced; the
  materials are made there too (whites, pale stone, greys, black metal, brushed steel, ivory and charcoal fabric,
  black leather, green planting, warm and white light; no browns).
- The faceted arch (12 flat glass boxes with gaps between the facets) is one continuous swept elliptical glass
  shell with a real 2.4 cm wall, inner and outer surfaces and capped ends; a curved rib at every bay, seven
  longitudinal spines, and a deeper portal rib at each tower make the structure read.
- The glass is lit and framed: a stone sill under every glass run, HSS mullions and a mid transom, a steel eave, a
  ridge beam under the crown with a cove light strip, and a ridge cap that sits on the glass (it floated 12 cm
  above the crown before).
- The deck is a real floor: a steel box girder with a shadow-gap fascia and an LED reveal, a setting bed and
  individual large-format stone pavers with open joints (instead of one slab with raised joint strips), brushed
  steel thresholds at the towers, and a proper Warren truss with I-beam chords, tube diagonals, gusset plates and
  I-beam cross beams.
- The lounge bar is a real fit-out: fluted stone bar front, 6 cm quartz top with an overhang, under-counter light,
  footrail on brackets, a mirrored back bar against the glass, two lit shelves with lathed bottles, a tap tower,
  pendants with lathed shades and glow discs, and leather-topped stools. Its glow strip no longer shares a face
  with the bar body (it flickered).
- The furniture is real furniture: channel-tufted sofas and lounge chairs with arms, cushions, throw pillows and
  tapered legs, a marble coffee table on a sculptural base, lathed side tables with a lit candle, a bordered rug,
  and planters with real SM_ext_shrub planting (soil only if it is missing).
- The lights now use CANDELAS units (they were unitless), cast no shadows, and there are six per bridge instead of
  four, so both the bar and the lounge read at night.
- Kept where it was: the tower pairing, the bridge heights, the span, the tube section, the bar side, the seating
  group count and every clearance check and claim. Only interior offsets moved: the stools 2 cm toward the bar,
  and the back bar 32 cm toward the glass, so the bartender aisle is 95 cm (it was 50) and the shelves have a
  real depth. The log says so.

Units are centimetres, z up. Run in the live editor (PC session only):
    py "Scripts/wonder_skybridges.py"
Log: wonder_skybridges.txt next to this script.
"""
import math
import os
import re
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import city_plan as CP  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "wsbx_"
FOLDER = "City/Wonders/SkyBridges"
ASSETS = "/Game/City/Wonders/SkyBridges"

G = CP.G

# ------------------------------------------------------------------ the bridge section (cm, local to the deck)
HW = 450.0                 # half width of the tube (9 m across inside)
FLOOR_T = 30.0             # deck slab
TRUSS_H = 190.0            # steel truss depth under the deck
SIDE_H = 250.0             # glass side wall top (above the deck)
ARCH_H = 290.0             # elliptical arch rise above the springing
SPRING_Z = SIDE_H + 8.0    # 258: where the glass shell springs off the eave
TOP_H = SPRING_Z + ARCH_H  # 548: the crown of the glass at the ridge
BAY = 260.0                # bay spacing along the bridge
ARCH_SEGS = 18            # segments in the swept arch profile
GLASS_T = 2.4             # real glass thickness
FZ = 2.0                  # walking surface: the paving top above the deck datum

# ------------------------------------------------------------------ pair search
MAX_BRIDGES = 5
MIN_BRIDGES = 3
MIN_BASE_GAP = 1200.0       # the plan gap between the towers' bounds must leave a corridor to check
MAX_BASE_GAP = 9000.0
MIN_LAT = 2200.0           # lateral overlap of the two towers at the bridge line
MIN_GAP = 2500.0           # facing walls at bridge height: 25 m ...
MAX_GAP = 6000.0           # ... to 60 m
MAX_SPAN = 9000.0          # the widest span still accepted when towers set back with height (see choose_pairs)
MIN_TOWER_H = 12000.0      # both towers taller than 120 m
PROBE_Z0, PROBE_Z1, PROBE_STEP = -185.0, 545.0, 40.0   # wall probes through the whole bridge section
EMBED = 30.0              # the tube ends run this far into each tower, so no gap can open at any height

TOWER_PREFIXES = ("towx_", "hqk_", "bldk_", "entx_")

NAMES = ("AURORA WALK", "HALCYON SPAN", "SOLSTICE LINK", "MERIDIAN CROSSING", "VANTAGE WAY")

SHRUB = "/Game/Exterior/Props/SM_ext_shrub"

# The palette, made in ASSETS on the first run and reused after (no browns: neutral stone, metal, ivory,
# charcoal, black leather, green planting, warm and white light).
MAT_SPEC = {
    "stone": ("M_Wsbx_Stone", (0.72, 0.71, 0.68), 0.55, 0.0, None),
    "stone_dark": ("M_Wsbx_StoneDark", (0.10, 0.10, 0.11), 0.45, 0.0, None),
    "quartz": ("M_Wsbx_Quartz", (0.86, 0.85, 0.82), 0.16, 0.0, None),
    "steel": ("M_Wsbx_Steel", (0.56, 0.56, 0.58), 0.30, 1.0, None),
    "dark": ("M_Wsbx_DarkMetal", (0.035, 0.035, 0.040), 0.38, 0.85, None),
    "black": ("M_Wsbx_Black", (0.012, 0.012, 0.014), 0.50, 0.30, None),
    "fabric": ("M_Wsbx_FabricIvory", (0.80, 0.78, 0.74), 0.95, 0.0, None),
    "velvet": ("M_Wsbx_VelvetCharcoal", (0.055, 0.055, 0.060), 0.90, 0.0, None),
    "leather": ("M_Wsbx_LeatherBlack", (0.022, 0.022, 0.024), 0.45, 0.0, None),
    "green": ("M_Wsbx_Leaf", (0.045, 0.15, 0.06), 0.80, 0.0, None),
    "soil": ("M_Wsbx_Soil", (0.028, 0.026, 0.024), 0.95, 0.0, None),
    "glow": ("M_Wsbx_GlowWarm", (1.00, 0.62, 0.30), 0.40, 0.0, 3.2),
    "glow_w": ("M_Wsbx_GlowWhite", (0.85, 0.90, 1.00), 0.40, 0.0, 2.4),
    "bottle_green": ("M_Wsbx_BottleGreen", (0.05, 0.20, 0.08), 0.15, 0.0, 0.3),
    "bottle_clear": ("M_Wsbx_BottleClear", (0.55, 0.60, 0.60), 0.10, 0.0, 0.2),
    "bottle_blue": ("M_Wsbx_BottleBlue", (0.06, 0.15, 0.30), 0.15, 0.0, 0.3),
}
NO_SHADOW = {"glass", "mirror", "glow", "glow_w", "bottle_green", "bottle_clear", "bottle_blue"}

MAT = {}
SHRUB_OK = [False]

L = []
COUNT = {}


def log(msg):
    L.append(str(msg))
    print(str(msg))


def count(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def hash01(text):
    """Stable 0..1 hash (FNV-1a), so every run makes the same choices for the same pair."""
    h = 2166136261
    for ch in text:
        h = ((h ^ ord(ch)) * 16777619) & 0xFFFFFFFF
    return h / 0xFFFFFFFF


def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


# ------------------------------------------------------------------ raw mesh data (city_rooftops.py's machinery)
FLIP = True


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _norm(a):
    ln = math.sqrt(_dot(a, a)) or 1.0
    return (a[0] / ln, a[1] / ln, a[2] / ln)


def _rot(yaw=0.0, pitch=0.0, roll=0.0):
    """3x3 rotation (roll about x, then pitch about y, then yaw about z), degrees."""
    cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    cr, sr = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    rz = ((cy, -sy, 0.0), (sy, cy, 0.0), (0.0, 0.0, 1.0))
    ry = ((cp, 0.0, sp), (0.0, 1.0, 0.0), (-sp, 0.0, cp))
    rx = ((1.0, 0.0, 0.0), (0.0, cr, -sr), (0.0, sr, cr))

    def mul(a, b):
        return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)) for i in range(3))
    return mul(rz, mul(ry, rx))


def _apply(m, p):
    return (m[0][0] * p[0] + m[0][1] * p[1] + m[0][2] * p[2],
            m[1][0] * p[0] + m[1][1] * p[1] + m[1][2] * p[2],
            m[2][0] * p[0] + m[2][1] * p[1] + m[2][2] * p[2])


class MD:
    """Raw mesh data. Each triangle keeps how it should face: ("away", point) for convex parts, ("out" / "in",
    axis point) for the walls of round parts round a vertical axis, ("dir", vector) for flat faces. oriented()
    turns every triangle to match, so the builders below need not care about winding."""

    def __init__(self):
        self.v, self.uv, self.t = [], [], []

    def _vert(self, p, uv=(0.0, 0.0)):
        self.v.append(tuple(float(c) for c in p))
        self.uv.append(uv)
        return len(self.v) - 1

    def quad(self, ps, face):
        i = [self._vert(p, u) for p, u in zip(ps, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)))]
        self.t += [(i[0], i[1], i[2], face), (i[0], i[2], i[3], face)]

    def add(self, other, off=(0.0, 0.0, 0.0), yaw=0.0, pitch=0.0, roll=0.0):
        """Copy another MD in, rotated (degrees) and moved."""
        m = _rot(yaw, pitch, roll)
        base = len(self.v)
        for p, u in zip(other.v, other.uv):
            q = _apply(m, p)
            self._vert((q[0] + off[0], q[1] + off[1], q[2] + off[2]), u)
        for a, b, c, (mode, ref) in other.t:
            if mode == "dir":
                ref2 = _apply(m, ref)
            else:
                q = _apply(m, ref)
                ref2 = (q[0] + off[0], q[1] + off[1], q[2] + off[2])
            if mode in ("out", "in") and (abs(pitch) > 1e-6 or abs(roll) > 1e-6):
                mode = "away" if mode == "out" else mode
            self.t.append((a + base, b + base, c + base, (mode, ref2)))
        return self

    def box(self, x0, x1, y0, y1, z0, z1, e=1.0):
        """A box with every edge chamfered by e (hard edges: each face, strip and corner has its own vertices)."""
        sx, sy, sz = x1 - x0, y1 - y0, z1 - z0
        e = max(0.0, min(e, sx / 2.2, sy / 2.2, sz / 2.2))
        a, b, c = sx / 2.0, sy / 2.0, sz / 2.0
        A, B, C = a - e, b - e, c - e
        o = ((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0)
        face = ("away", o)

        def Pp(x, y, z):
            return (o[0] + x, o[1] + y, o[2] + z)
        for s in (-1.0, 1.0):
            self.quad([Pp(s * a, -B, -C), Pp(s * a, B, -C), Pp(s * a, B, C), Pp(s * a, -B, C)], face)
            self.quad([Pp(-A, s * b, -C), Pp(A, s * b, -C), Pp(A, s * b, C), Pp(-A, s * b, C)], face)
            self.quad([Pp(-A, -B, s * c), Pp(A, -B, s * c), Pp(A, B, s * c), Pp(-A, B, s * c)], face)
        if e <= 0.0:
            return self
        for s1 in (-1.0, 1.0):
            for s2 in (-1.0, 1.0):
                self.quad([Pp(s1 * a, s2 * B, -C), Pp(s1 * A, s2 * b, -C),
                           Pp(s1 * A, s2 * b, C), Pp(s1 * a, s2 * B, C)], face)
                self.quad([Pp(s1 * a, -B, s2 * C), Pp(s1 * A, -B, s2 * c),
                           Pp(s1 * A, B, s2 * c), Pp(s1 * a, B, s2 * C)], face)
                self.quad([Pp(-A, s1 * b, s2 * C), Pp(-A, s1 * B, s2 * c),
                           Pp(A, s1 * B, s2 * c), Pp(A, s1 * b, s2 * C)], face)
        for s1 in (-1.0, 1.0):
            for s2 in (-1.0, 1.0):
                for s3 in (-1.0, 1.0):
                    i = [self._vert(Pp(s1 * a, s2 * B, s3 * C)), self._vert(Pp(s1 * A, s2 * b, s3 * C)),
                         self._vert(Pp(s1 * A, s2 * B, s3 * c))]
                    self.t.append((i[0], i[1], i[2], face))
        return self

    def bar(self, p0, p1, w, h=None, up=(0.0, 0.0, 1.0)):
        """A straight bar of w x h section from p0 to p1 (a strut, a rail, a rung, a cable)."""
        h = w if h is None else h
        d = _norm(_sub(p1, p0))
        s = _cross(d, up)
        if _dot(s, s) < 1e-6:
            s = _cross(d, (1.0, 0.0, 0.0))
        s = _norm(s)
        t = _cross(s, d)
        return self.prism(p0, p1, (s[0] * w / 2, s[1] * w / 2, s[2] * w / 2),
                          (t[0] * h / 2, t[1] * h / 2, t[2] * h / 2))

    def prism(self, p0, p1, sv, tv):
        """A four-sided prism along p0 -> p1 whose section has half-axes sv and tv."""
        mid = ((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0)
        face = ("away", mid)

        def corner(p, i, j):
            return (p[0] + i * sv[0] + j * tv[0], p[1] + i * sv[1] + j * tv[1], p[2] + i * sv[2] + j * tv[2])
        ring = ((-1, -1), (1, -1), (1, 1), (-1, 1))
        for k in range(4):
            i0, j0 = ring[k]
            i1, j1 = ring[(k + 1) % 4]
            self.quad([corner(p0, i0, j0), corner(p0, i1, j1), corner(p1, i1, j1), corner(p1, i0, j0)], face)
        self.quad([corner(p0, i, j) for i, j in ring], face)
        self.quad([corner(p1, i, j) for i, j in ring], face)
        return self

    def lathe(self, cx, cy, prof, n=24, top=True, bottom=False, inner=False):
        """A smooth round wall through prof [(z, r)] bottom to top; top/bottom caps on request. inner: the wall
        faces the axis."""
        rows = []
        for (z, r) in prof:
            rows.append([self._vert((cx + r * math.cos(2 * math.pi * j / n),
                                     cy + r * math.sin(2 * math.pi * j / n), z),
                                    (j / float(n), z / 100.0)) for j in range(n + 1)])
        face = ("in" if inner else "out", (cx, cy, 0.0))
        for i in range(len(rows) - 1):
            for j in range(n):
                a, b, c, d = rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]
                self.t += [(a, b, c, face), (a, c, d, face)]
        for cap, (z, r), up in ((top, prof[-1], 1.0), (bottom, prof[0], -1.0)):
            if cap and r > 0.01:
                self.disc(cx, cy, z, r, n, up)
        return self

    def cyl(self, cx, cy, z0, z1, r, n=24, top=True, bottom=False):
        return self.lathe(cx, cy, [(z0, r), (z1, r)], n, top, bottom)

    def disc(self, cx, cy, z, r, n=24, up=1.0):
        c = self._vert((cx, cy, z))
        rim = [self._vert((cx + r * math.cos(2 * math.pi * j / n), cy + r * math.sin(2 * math.pi * j / n), z))
               for j in range(n)]
        for j in range(n):
            self.t.append((c, rim[j], rim[(j + 1) % n], ("dir", (0.0, 0.0, up))))
        return self

    def tube(self, cx, cy, z0, z1, ro, ri, n=24):
        """A hollow round wall (a stool footring, a light housing): outside, inside, top and bottom rims."""
        self.lathe(cx, cy, [(z0, ro), (z1, ro)], n, top=False)
        self.lathe(cx, cy, [(z0, ri), (z1, ri)], n, top=False, inner=True)
        for j in range(n):
            a0, a1 = 2 * math.pi * j / n, 2 * math.pi * (j + 1) / n
            c0, s0, c1, s1 = math.cos(a0), math.sin(a0), math.cos(a1), math.sin(a1)
            self.quad([(cx + ri * c0, cy + ri * s0, z1), (cx + ro * c0, cy + ro * s0, z1),
                       (cx + ro * c1, cy + ro * s1, z1), (cx + ri * c1, cy + ri * s1, z1)],
                      ("dir", (0.0, 0.0, 1.0)))
            self.quad([(cx + ri * c0, cy + ri * s0, z0), (cx + ro * c0, cy + ro * s0, z0),
                       (cx + ro * c1, cy + ro * s1, z0), (cx + ri * c1, cy + ri * s1, z0)],
                      ("dir", (0.0, 0.0, -1.0)))
        return self


def oriented(md):
    """Every triangle of md as (a, b, c) with cross(b - a, c - a) pointing the way its facing rule says."""
    out = []
    for a, b, c, (mode, ref) in md.t:
        pa, pb, pc = md.v[a], md.v[b], md.v[c]
        n = _cross(_sub(pb, pa), _sub(pc, pa))
        cen = ((pa[0] + pb[0] + pc[0]) / 3.0, (pa[1] + pb[1] + pc[1]) / 3.0, (pa[2] + pb[2] + pc[2]) / 3.0)
        if mode == "dir":
            want = ref
        elif mode in ("out", "in"):
            want = (cen[0] - ref[0], cen[1] - ref[1], 0.0)
            if mode == "in":
                want = (-want[0], -want[1], 0.0)
        else:
            want = _sub(cen, ref)
        out.append((a, b, c) if _dot(n, want) >= 0.0 else (a, c, b))
    return out


MESHES = {}
MESH_BUILDERS = {}


def mesh_def(name):
    """Register a piece builder under its asset name."""
    def wrap(fn):
        MESH_BUILDERS[name] = fn
        return fn
    return wrap


def mesh_asset(name, md):
    """A static mesh asset ASSETS/name from an MD (city_rooftops.py's recipe with MD's facing rule)."""
    path = f"{ASSETS}/{name}"
    sm = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if sm is None:
        sm = tools.create_asset(name, ASSETS, unreal.StaticMesh, None)
    if sm is None:
        raise RuntimeError(f"could not create mesh {path}")
    d = unreal.StaticMesh.create_static_mesh_description(sm)
    d.reserve_new_vertices(len(md.v))
    d.reserve_new_vertex_instances(len(md.v))
    d.reserve_new_triangles(len(md.t))
    vi = []
    for (x, y, z), (u, v) in zip(md.v, md.uv):
        vid = d.create_vertex()
        d.set_vertex_position(vid, unreal.Vector(x, y, z))
        ins = d.create_vertex_instance(vid)
        d.set_vertex_instance_uv(ins, unreal.Vector2D(u, v), 0)
        vi.append(ins)
    pg = d.create_polygon_group()
    d.set_polygon_group_material_slot_name(pg, "m")
    for a, b, c in oriented(md):
        d.create_triangle(pg, [vi[a], vi[c], vi[b]] if FLIP else [vi[a], vi[b], vi[c]])
    sm.build_from_static_mesh_descriptions([d], False, False)
    for _ in range(max(1, sm.get_num_sections(0)) - len(sm.static_materials)):
        sm.add_material(unreal.load_asset("/Engine/EngineMaterials/DefaultMaterial"))
    MESHES[name] = sm
    return sm


def mesh_of(name):
    if name not in MESHES:
        mesh_asset(name, MESH_BUILDERS[name]())
    return MESHES[name]


# ------------------------------------------------------------------ instancing
_sds = [None]


def ism_actor(label, sm, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    if sm is None:
        raise RuntimeError(f"mesh for {label} did not load")
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                                            new_class=unreal.InstancedStaticMeshComponent,
                                                            blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    if mat is not None:
        comp.set_material(0, mat)
        mel.set_base_material_usage(mat.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    try:
        comp.set_editor_property("cast_shadow", shadow)
    except Exception as e:  # noqa: BLE001
        log(f"  note: {label}: cast_shadow not set ({e})")
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Queues instances by (part, mesh, material); flush turns each queue into one ISM actor."""

    def __init__(self):
        self.q = {}

    def mesh(self, key, mesh_name, mat_key, t):
        self.q.setdefault((key, mesh_name, mat_key), []).append(t)

    def flush(self):
        n = 0
        seen = set()
        for (key, mesh_name, mat_key), ts in sorted(self.q.items(), key=lambda kv: str(kv[0])):
            if mesh_name.startswith("/"):
                sm = unreal.load_asset(mesh_name) if unreal.EditorAssetLibrary.does_asset_exist(mesh_name) else None
                mat = None
            else:
                sm = mesh_of(mesh_name)
                mat = MAT[mat_key]
            label, k = key, 1
            while label in seen:            # the same part with two materials: one actor each
                label = f"{key}_{k}"
                k += 1
            seen.add(label)
            ism_actor(label, sm, mat, ts, shadow=mat_key not in NO_SHADOW)
            n += len(ts)
        log(f"instanced {n} pieces in {len(self.q)} ISM actors")
        count("instances", n)
        count("ism_actors", len(self.q))
        self.q = {}


def place(b, key, mesh_name, mat_key, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
    if not mesh_name.startswith("/") and mesh_name not in MESH_BUILDERS:
        raise KeyError(f"unknown mesh {mesh_name}")
    if mat_key is not None and mat_key not in MAT:
        raise KeyError(f"unknown material {mat_key}")
    tag = mesh_name.split("/")[-1] if mesh_name.startswith("/") else mesh_name
    b.mesh(f"{key}_{tag}", mesh_name, mat_key, xform(x, y, z, yaw, pitch, roll, sx, sy, sz))


class Frame:
    """A local frame: +x forward along the bridge, +y to its left, z up from oz; yaw is its world heading."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw
        r = math.radians(yaw)
        self.c, self.s = math.cos(r), math.sin(r)

    def w(self, lx, ly):
        return self.ox + self.c * lx - self.s * ly, self.oy + self.s * lx + self.c * ly

    def sub(self, lx, ly, yaw=0.0, dz=0.0):
        x, y = self.w(lx, ly)
        return Frame(self.b, x, y, self.oz + dz, self.yaw + yaw)

    def place(self, key, mesh_name, mat_key, lx, ly, lz, yaw=0.0, pitch=0.0, roll=0.0,
              sx=1.0, sy=1.0, sz=1.0):
        x, y = self.w(lx, ly)
        place(self.b, key, mesh_name, mat_key, x, y, self.oz + lz, self.yaw + yaw, pitch, roll, sx, sy, sz)


# ------------------------------------------------------------------ materials
def _mat_asset(name):
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log(f"  note: {name}: used_with_instanced_static_meshes not set ({e})")
    return m


def make_mat(name, rgb, rough=0.5, metal=0.0, emit=None):
    """Flat PBR material (city_rooftops.py's recipe): neutral colours only, no browns."""
    m = _mat_asset(name)
    col = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    col.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 150)
    r.set_editor_property("r", float(rough))
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mt = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 250)
    mt.set_editor_property("r", float(metal))
    mel.connect_material_property(mt, "", MP.MP_METALLIC)
    if emit:
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 350)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * emit, rgb[1] * emit, rgb[2] * emit, 1.0))
        mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def make_glass(name, rgb, lo, hi, rough=0.03):
    """Two-sided translucent glass, Fresnel-weighted opacity (bayx_east_towers.py's house recipe)."""
    m = _mat_asset(name)
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property("two_sided", True)
    for prop, val in (("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING),
                      ("screen_space_reflections", False), ("allow_front_layer_translucency", False)):
        try:
            m.set_editor_property(prop, val)
        except Exception as e:  # noqa: BLE001
            log(f"  note: {name}: {prop} not set ({e})")
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -700, 0)
    c.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    fr = mel.create_material_expression(m, unreal.MaterialExpressionFresnel, -700, 300)
    fr.set_editor_property("exponent", 3.0)
    a = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 450)
    a.set_editor_property("r", float(lo))
    bb = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 520)
    bb.set_editor_property("r", float(hi))
    lerp = mel.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -450, 400)
    mel.connect_material_expressions(a, "", lerp, "A")
    mel.connect_material_expressions(bb, "", lerp, "B")
    mel.connect_material_expressions(fr, "", lerp, "Alpha")
    mel.connect_material_property(lerp, "", MP.MP_OPACITY)
    for val, prop, y in ((rough, MP.MP_ROUGHNESS, 200), (0.0, MP.MP_METALLIC, 300), (0.9, MP.MP_SPECULAR, 100)):
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -450, y)
        k.set_editor_property("r", float(val))
        mel.connect_material_property(k, "", prop)
    mel.recompile_material(m)
    return m


def build_materials():
    for key, (name, rgb, rough, metal, emit) in MAT_SPEC.items():
        MAT[key] = make_mat(name, rgb, rough, metal, emit)
    MAT["glass"] = make_glass("M_Wsbx_Glass", (0.55, 0.65, 0.65), 0.10, 0.76)
    MAT["mirror"] = make_mat("M_Wsbx_Mirror", (0.55, 0.56, 0.58), 0.06, 1.0)
    SHRUB_OK[0] = unreal.EditorAssetLibrary.does_asset_exist(SHRUB)
    if not SHRUB_OK[0]:
        log(f"{SHRUB} not found: planters get soil only")
    log(f"materials: {len(MAT)} in {ASSETS}")


# ------------------------------------------------------------------ the arch profile
def _arch_pt(a, dr=0.0):
    """A point on the elliptical arch at parameter a (0..pi), moved dr along its outward normal."""
    y = HW * math.cos(a)
    z = SPRING_Z + ARCH_H * math.sin(a)
    ny, nz = math.cos(a) / HW, math.sin(a) / ARCH_H
    ln = math.hypot(ny, nz) or 1.0
    ny, nz = ny / ln, nz / ln
    return y + ny * dr, z + nz * dr, ny, nz


@mesh_def("arch_glass")
def m_arch_glass():
    """The continuous elliptical glass shell, 100 long, 2.4 cm thick: outer and inner surfaces, end caps and the
    two springing caps. Scale x only (the profile is constant along the bridge)."""
    md = MD()
    t, x0, x1 = GLASS_T / 2.0, -50.0, 50.0
    for k in range(ARCH_SEGS):
        a0, a1 = math.pi * k / ARCH_SEGS, math.pi * (k + 1) / ARCH_SEGS
        yo0, zo0, ny0, nz0 = _arch_pt(a0, t)
        yo1, zo1, ny1, nz1 = _arch_pt(a1, t)
        yi0, zi0, _, _ = _arch_pt(a0, -t)
        yi1, zi1, _, _ = _arch_pt(a1, -t)
        nm = (0.0, ny0 + ny1, nz0 + nz1)
        md.quad([(x0, yo0, zo0), (x1, yo0, zo0), (x1, yo1, zo1), (x0, yo1, zo1)], ("dir", nm))
        md.quad([(x0, yi0, zi0), (x1, yi0, zi0), (x1, yi1, zi1), (x0, yi1, zi1)],
                ("dir", (-nm[0], -nm[1], -nm[2])))
        for xx, sgn in ((x0, -1.0), (x1, 1.0)):
            md.quad([(xx, yo0, zo0), (xx, yo1, zo1), (xx, yi1, zi1), (xx, yi0, zi0)],
                    ("dir", (sgn, 0.0, 0.0)))
    for a in (0.0, math.pi):
        yo, zo, _, _ = _arch_pt(a, t)
        yi, zi, _, _ = _arch_pt(a, -t)
        md.quad([(x0, yo, zo), (x1, yo, zo), (x1, yi, zi), (x0, yi, zi)], ("dir", (0.0, 0.0, -1.0)))
    return md


def _rib_md(w, d0, d1, n=24):
    """A curved rib along the arch from radial d0 to d1, w wide along the bridge."""
    md = MD()
    for k in range(n):
        a0, a1 = math.pi * k / n, math.pi * (k + 1) / n
        y0, z0, ny0, nz0 = _arch_pt(a0, (d0 + d1) / 2.0)
        y1, z1, _, _ = _arch_pt(a1, (d0 + d1) / 2.0)
        md.prism((0.0, y0, z0), (0.0, y1, z1), (w / 2.0, 0.0, 0.0),
                 (0.0, ny0 * (d1 - d0) / 2.0, nz0 * (d1 - d0) / 2.0))
    return md


@mesh_def("arch_rib")
def m_arch_rib():
    return _rib_md(5.0, -9.5, -1.5)


@mesh_def("portal_rib")
def m_portal_rib():
    return _rib_md(14.0, -16.0, -2.0)


@mesh_def("portal_glow")
def m_portal_glow():
    return _rib_md(2.4, -17.0, -15.6)


@mesh_def("arch_spines")
def m_arch_spines():
    """Seven longitudinal ribs on the arch, 100 long. Scale x only."""
    md = MD()
    for k in range(7):
        a = math.pi * k / 6.0
        y, z, ny, nz = _arch_pt(a, -5.5)
        md.prism((-50.0, y, z), (50.0, y, z), (0.0, ny * 4.0, nz * 4.0), (0.0, -nz * 2.5, ny * 2.5))
    return md


# ------------------------------------------------------------------ architectural sections
@mesh_def("glass_wall")
def m_glass_wall():
    """A vertical glass pane 100 long, 1.2 cm thick, 100 tall. Scale x (run) and z (height)."""
    return MD().box(-50, 50, -0.6, 0.6, 0, 100, 0.25)


@mesh_def("hss")
def m_hss():
    """HSS 100 long, 8 x 10 cm. Scale x (or pitch it upright)."""
    return MD().box(-50, 50, -4, 4, -5, 5, 1.4)


@mesh_def("hss_big")
def m_hss_big():
    """HSS 100 long, 16 x 16 cm."""
    return MD().box(-50, 50, -8, 8, -8, 8, 2.0)


@mesh_def("tube")
def m_tube():
    """Round-ish tube 100 long, 12 cm across (a chamfered square reads round at this size)."""
    return MD().box(-50, 50, -6, 6, -6, 6, 4.2)


@mesh_def("i_beam")
def m_i_beam():
    """I-beam 100 long, 18 wide, 32 deep. Scale x only."""
    md = MD()
    md.box(-50, 50, -9, 9, -16, -13, 0.6)
    md.box(-50, 50, -9, 9, 13, 16, 0.6)
    md.box(-50, 50, -1.5, 1.5, -13, 13, 0.5)
    return md


@mesh_def("plate")
def m_plate():
    """Flat plate 100 x 100, 1.5 thick. Scale x and y."""
    return MD().box(-50, 50, -50, 50, -0.75, 0.75, 0.2)


@mesh_def("led")
def m_led():
    """LED strip 100 long, 2.4 x 2.4. Scale x."""
    return MD().box(-50, 50, -1.2, 1.2, -1.2, 1.2, 0.35)


@mesh_def("rail")
def m_rail():
    return MD().box(-50, 50, -2.5, 2.5, -2.5, 2.5, 0.9)


@mesh_def("block")
def m_block():
    """A plain 100 cm box: scale to any slab. No chamfer to distort."""
    return MD().box(-50, 50, -50, 50, -50, 50, 0.0)


@mesh_def("paving")
def m_paving():
    """A paving slab 100 x 100, 4 thick. Scale x and y."""
    return MD().box(-50, 50, -50, 50, -2, 2, 0.45)


@mesh_def("threshold")
def m_threshold():
    """A brushed steel threshold 100 x 100, 3 thick. Scale x and y."""
    return MD().box(-50, 50, -50, 50, -1.5, 1.5, 0.35)


@mesh_def("ridge")
def m_ridge():
    return MD().box(-50, 50, -7, 7, -5, 5, 1.6)


# ------------------------------------------------------------------ furniture
def _pillow(sx=34.0, sy=44.0, sz=11.0):
    return MD().box(-sx / 2.0, sx / 2.0, -sy / 2.0, sy / 2.0, 0.0, sz, 2.5)


@mesh_def("sofa_body")
def m_sofa_body():
    """Three-seat sofa facing +x, origin at the floor centre of its footprint."""
    md = MD()
    md.box(-50, 40, -100, 100, 12, 20, 0.8)
    md.box(-52, 46, -106, 106, 20, 44, 1.2)
    for k in range(10):                       # channel-tufted back
        y0 = -106 + 212.0 * k / 10
        y1 = -106 + 212.0 * (k + 1) / 10
        md.box(-58, -38, y0 + 0.4, y1 - 0.4, 44, 86, 2.5)
    for s in (-1.0, 1.0):
        md.box(-57.6, 46, s * 96.0, s * 110.0, 20, 60, 1.2)
        md.box(-57.6, 46, s * 96.0, s * 110.0, 60, 64, 1.2)
    for k in range(3):                       # seat cushions
        y0 = -100 + 200.0 * k / 3
        y1 = -100 + 200.0 * (k + 1) / 3
        md.box(-42, 42, y0 + 1.0, y1 - 1.0, 44, 57, 3.0)
    md.add(_pillow(), off=(-30, -70, 58), yaw=15, pitch=-12)
    md.add(_pillow(30, 38, 10), off=(-30, 72, 58), yaw=-12, pitch=-12)
    return md


@mesh_def("sofa_legs")
def m_sofa_legs():
    md = MD()
    for x in (-46, 36):
        for y in (-96, 96):
            md.lathe(x, y, [(0, 2.6), (2, 3.2), (12, 2.2)], n=12, top=False)
    return md


@mesh_def("chair_body")
def m_chair_body():
    """Lounge chair facing +x, 88 cm wide."""
    md = MD()
    md.box(-46, 38, -40, 40, 12, 20, 0.8)
    md.box(-48, 44, -44, 44, 20, 44, 1.2)
    for k in range(4):
        y0 = -44 + 88.0 * k / 4
        y1 = -44 + 88.0 * (k + 1) / 4
        md.box(-54, -36, y0 + 0.4, y1 - 0.4, 44, 84, 2.0)
    for s in (-1.0, 1.0):
        md.box(-53.6, 44, s * 36.0, s * 44.0, 20, 58, 1.0)
        md.box(-53.6, 44, s * 36.0, s * 44.0, 58, 62, 1.0)
    md.box(-38, 38, -38, 38, 44, 56, 2.8)
    md.add(_pillow(28, 34, 9), off=(-26, 0, 57), pitch=-12)
    return md


@mesh_def("chair_legs")
def m_chair_legs():
    md = MD()
    for x in (-40, 34):
        for y in (-36, 36):
            md.lathe(x, y, [(0, 2.2), (2, 2.8), (12, 1.9)], n=12, top=False)
    return md


@mesh_def("coffee_top")
def m_coffee_top():
    """Marble top 140 x 100, 6 thick, origin at the floor."""
    return MD().box(-70, 70, -50, 50, 34, 40, 1.0)


@mesh_def("coffee_base")
def m_coffee_base():
    md = MD()
    md.lathe(0, 0, [(0, 26), (2, 28), (4, 24)], n=32, top=False)
    md.lathe(0, 0, [(4, 8), (32, 5)], n=24, top=False)
    md.box(-26, 26, -6, 6, 32, 34, 0.6)
    md.box(-6, 6, -24, 24, 32, 34, 0.6)
    return md


@mesh_def("side_table")
def m_side_table():
    md = MD()
    md.lathe(0, 0, [(0, 20), (2, 22), (4, 8)], n=28, top=False)
    md.lathe(0, 0, [(4, 3.4), (50, 3.0)], n=16, top=False)
    md.lathe(0, 0, [(50, 26), (53, 28), (55, 26)], n=32, top=True)
    return md


@mesh_def("table_glass")
def m_table_glass():
    md = MD()
    md.lathe(0, 0, [(0, 6.8), (10, 6.8)], n=24, top=False)
    md.lathe(0, 0, [(0, 6.1), (10, 6.1)], n=24, top=False, inner=True)
    return md


@mesh_def("shrub_leaf")
def m_shrub_leaf():
    """A clipped shrub dome (three lathed lobes), the fallback when SM_ext_shrub is missing."""
    md = MD()
    for dx, dy, h, r in ((-18, 0, 22, 18), (14, 6, 26, 17), (30, -6, 16, 13)):
        md.lathe(dx, dy, [(0, r), (h * 0.5, r * 0.92), (h, r * 0.3)], n=16, top=True)
    return md


@mesh_def("table_flame")
def m_table_flame():
    md = MD()
    md.lathe(0, 0, [(1, 3.0), (6, 2.8), (7.5, 1.2)], n=16, top=True)
    return md


@mesh_def("stool_frame")
def m_stool_frame():
    md = MD()
    md.lathe(0, 0, [(0, 18), (1.5, 19), (3, 14)], n=32, top=False)
    md.lathe(0, 0, [(3, 3.6), (64, 2.8)], n=16, top=False)
    md.tube(0, 0, 26, 29, 16, 13.5, n=32)
    for k in range(4):
        a = math.pi / 2.0 * k
        md.prism((3.0 * math.cos(a), 3.0 * math.sin(a), 27.5),
                 (14.5 * math.cos(a), 14.5 * math.sin(a), 27.5),
                 (-1.5 * math.sin(a), 1.5 * math.cos(a), 0.0), (0.0, 0.0, 1.5))
    return md


@mesh_def("stool_seat")
def m_stool_seat():
    md = MD()
    md.lathe(0, 0, [(64, 18), (66, 20), (75, 19.5), (76, 17)], n=32, top=True)
    return md


@mesh_def("pendant_shade")
def m_pendant_shade():
    """A lathed metal shade, origin at its top: it hangs from z 0 down to -12."""
    md = MD()
    md.lathe(0, 0, [(0, 5), (-2, 6), (-8, 15), (-12, 16)], n=32, top=False)
    md.lathe(0, 0, [(0, 4.4), (-2, 5.4), (-8, 14.4), (-12, 15.4)], n=32, top=False, inner=True)
    return md


@mesh_def("pendant_glow")
def m_pendant_glow():
    md = MD()
    md.lathe(0, 0, [(-4, 3.0), (-8, 3.6)], n=16, top=True)
    md.disc(0, 0, -11.2, 13.5, 24, up=-1.0)
    return md


@mesh_def("bottle")
def m_bottle():
    """A lathed spirit bottle, 29 tall, base at z 0."""
    return MD().lathe(0, 0, [(0, 3.4), (1.0, 3.8), (18, 3.8), (21, 3.2), (23, 1.4), (27, 1.2), (29, 1.5)],
                      n=14, top=True)


@mesh_def("tumbler")
def m_tumbler():
    md = MD()
    md.lathe(0, 0, [(0, 2.6), (8, 3.2)], n=18, top=False)
    md.lathe(0, 0, [(0, 2.2), (8, 2.8)], n=18, top=False, inner=True)
    md.disc(0, 0, 0.4, 2.2, 18, up=1.0)
    return md


@mesh_def("planter_body")
def m_planter_body():
    """A stone planter 90 x 60 x 52, hollow, with a coping ring."""
    md = MD()
    w, d, h, t = 90.0, 60.0, 52.0, 6.0
    md.box(-w / 2, w / 2, -d / 2, -d / 2 + t, 0, h - 3, 0.8)
    md.box(-w / 2, w / 2, d / 2 - t, d / 2, 0, h - 3, 0.8)
    md.box(-w / 2, -w / 2 + t, -d / 2 + t, d / 2 - t, 0, h - 3, 0.8)
    md.box(w / 2 - t, w / 2, -d / 2 + t, d / 2 - t, 0, h - 3, 0.8)
    md.box(-w / 2 - 3, w / 2 + 3, -d / 2 - 3, -d / 2 + 2, h - 3, h, 1.0)
    md.box(-w / 2 - 3, w / 2 + 3, d / 2 - 2, d / 2 + 3, h - 3, h, 1.0)
    md.box(-w / 2 - 3, -w / 2 + 2, -d / 2 + 2, d / 2 - 2, h - 3, h, 1.0)
    md.box(w / 2 - 2, w / 2 + 3, -d / 2 + 2, d / 2 - 2, h - 3, h, 1.0)
    return md


@mesh_def("planter_soil")
def m_planter_soil():
    return MD().box(-39, 39, -24, 24, 0, 2, 0.0)


@mesh_def("rug")
def m_rug():
    md = MD()
    md.box(-130, 130, -160, 160, 0, 1.2, 0.0)
    md.box(-122, 122, -152, 152, 1.2, 1.8, 0.0)
    return md


@mesh_def("floor_lamp_pole")
def m_floor_lamp_pole():
    md = MD()
    md.lathe(0, 0, [(0, 14), (2, 15), (4, 6)], n=24, top=False)
    md.lathe(0, 0, [(4, 2.2), (140, 2.0)], n=12, top=False)
    md.lathe(0, 0, [(140, 10), (142, 12)], n=24, top=False)
    return md


@mesh_def("floor_lamp_shade")
def m_floor_lamp_shade():
    md = MD()
    md.lathe(0, 0, [(130, 16), (150, 10)], n=28, top=False)
    md.lathe(0, 0, [(130, 15.4), (150, 9.4)], n=28, top=False, inner=True)
    md.disc(0, 0, 150.0, 10.0, 28, up=1.0)
    return md


# ------------------------------------------------------------------ the bar (100 cm modules, repeated)
@mesh_def("bar_module")
def m_bar_module():
    """One metre of bar body: the fluted stone front faces -y (turn it for the other side)."""
    md = MD()
    md.box(-50, 50, -40, 40, 0, 100, 1.0)
    md.box(-50, 50, -42.5, -40, 6, 96, 0.4)
    for k in range(9):
        xx = -48 + k * 11
        md.box(xx, xx + 5, -44.5, -42.5, 4, 98, 0.8)
    return md


@mesh_def("bar_top_module")
def m_bar_top_module():
    return MD().box(-50, 50, -48, 48, 0, 6, 1.0)


@mesh_def("backbar_module")
def m_backbar_module():
    md = MD()
    md.box(-50, 50, -11, 11, 0, 92, 0.8)
    md.box(-50, 50, -13, 13, 92, 96, 0.5)
    return md


@mesh_def("backbar_top_module")
def m_backbar_top_module():
    return MD().box(-50, 50, -16, 16, 0, 6, 0.8)


@mesh_def("backbar_mirror_module")
def m_backbar_mirror_module():
    return MD().box(-50, 50, -0.6, 0.6, 0, 100, 0.2)


@mesh_def("backbar_shelf_module")
def m_backbar_shelf_module():
    return MD().box(-50, 50, -8, 8, 0, 3, 0.3)


@mesh_def("tap_tower")
def m_tap_tower():
    md = MD()
    md.lathe(0, 0, [(0, 5), (2, 6), (20, 4)], n=16, top=True)
    for k in range(3):
        a = -30.0 + 30.0 * k
        yaw = math.radians(a)
        px, py = 3.0 * math.sin(yaw), 3.0 * math.cos(yaw)
        md.bar((0, 0, 16), (px, py, 16), 1.6)
        md.bar((px, py, 16), (px, py, 10), 2.2)
    return md


# ------------------------------------------------------------------ the bridge
def build_bridge(b, pair, name, idx):
    axis = pair["axis"]
    yaw = 0.0 if axis == "x" else 90.0
    wall_lo, wall_hi = pair["wall_lo"], pair["wall_hi"]
    span = wall_hi - wall_lo
    f = Frame(b, wall_lo, pair["lat"], pair["deck"], yaw)
    n_bays = max(2, int(round(span / BAY)))
    bay = span / n_bays
    rx = span / 100.0
    mid = span / 2.0

    # ---- deck: box girder, setting bed, individual pavers, edge band, lit fascia, thresholds
    f.place("deck", "block", "dark", mid, 0.0, -17.5, sx=rx, sy=8.60, sz=0.25)
    f.place("set_bed", "block", "black", mid, 0.0, -3.5, sx=rx, sy=8.50, sz=0.03)
    n_rows = 9
    row_p = 840.0 / n_rows
    n_cols = max(1, int(math.ceil((span - 80.0) / 201.0)))
    col_p = (span - 80.0) / n_cols
    for i in range(n_cols):
        for j in range(n_rows):
            f.place("paver", "paving", "stone", 40.0 + (i + 0.5) * col_p,
                    -420.0 + (j + 0.5) * row_p, 0.0, sx=(col_p - 1.0) / 100.0, sy=(row_p - 1.0) / 100.0)
    for s in (-1.0, 1.0):
        f.place("edge_band", "block", "stone_dark", mid, s * 430.0, 0.1, sx=rx, sy=0.20, sz=0.042)
        f.place("edge_beam", "block", "steel", mid, s * 440.0, -25.0, sx=rx, sy=0.20, sz=0.50)
        f.place("fascia_led", "led", "glow", mid, s * 450.6, -6.0, sx=rx)
        f.place("edge_glow", "led", "glow", mid, s * 438.6, 15.2, sx=rx)
    f.place("threshold", "threshold", "steel", 20.0, 0.0, 0.6, sx=0.4, sy=8.4)
    f.place("threshold", "threshold", "steel", span - 20.0, 0.0, 0.6, sx=0.4, sy=8.4)

    # ---- side walls: sill, framed glass in two tiers, mullions, transom, eave
    for s in (-1.0, 1.0):
        f.place("sill", "block", "stone_dark", mid, s * 444.0, 7.0, sx=rx, sy=0.12, sz=0.14)
        f.place("eave", "hss", "steel", mid, s * 452.0, 255.0, sx=rx)
        f.place("transom", "hss", "steel", mid, s * 444.0, 129.0, sx=rx)
        for i in range(n_bays):
            x0 = i * bay + 4.0
            x1 = (i + 1) * bay - 4.0
            for z0, z1 in ((14.0, 126.0), (132.0, SIDE_H)):
                f.place("side_glass", "glass_wall", "glass", (x0 + x1) / 2.0, s * 444.0, z0,
                        sx=(x1 - x0) / 100.0, sz=(z1 - z0) / 100.0)
        for i in range(n_bays + 1):
            x = min(span, max(0.0, i * bay))
            f.place("mullion", "hss", "steel", x, s * 446.0, (14.0 + SIDE_H) / 2.0, pitch=90.0,
                    sx=(SIDE_H - 14.0) / 100.0)

    # ---- the swept glass shell: continuous, 2.4 cm, with curved ribs and spines
    f.place("arch_glass", "arch_glass", "glass", mid, 0.0, 0.0, sx=rx)
    f.place("arch_spines", "arch_spines", "steel", mid, 0.0, 0.0, sx=rx)
    for i in range(1, n_bays):
        f.place("arch_rib", "arch_rib", "steel", i * bay, 0.0, 0.0)
    f.place("ridge_beam", "ridge", "steel", mid, 0.0, TOP_H - 7.0, sx=rx)
    f.place("ridge_led", "led", "glow", mid, 0.0, TOP_H - 13.2, sx=rx)
    f.place("ridge_cap", "ridge", "steel", mid, 0.0, TOP_H + 6.3, sx=rx, sy=0.8)

    # ---- portals: a deep dark frame flush in each tower wall, with a warm cove line and a threshold
    for end, sgn in ((0.0, 1.0), (span, -1.0)):
        for s in (-1.0, 1.0):
            f.place("portal_jamb", "hss_big", "dark", end + sgn * 10.0, s * (HW - 10.0), SIDE_H / 2.0,
                    pitch=90.0, sx=SIDE_H / 100.0)
        f.place("portal_rib", "portal_rib", "dark", end + sgn * 10.0, 0.0, 0.0)
        f.place("portal_glow", "portal_glow", "glow", end + sgn * 10.0, 0.0, 0.0)
        f.place("portal_sill", "threshold", "steel", end + sgn * 10.0, 0.0, 0.6, sx=0.2, sy=8.4)

    # ---- the steel truss under the deck
    for s in (-1.0, 1.0):
        f.place("truss_chord", "i_beam", "steel", mid, s * 422.0, -175.0, sx=rx)
        f.place("truss_glow", "led", "glow", mid, s * 422.0, -193.0, sx=rx)
        for i in range(n_bays + 1):
            x = min(span - 8.0, max(8.0, i * bay))
            f.place("truss_post", "tube", "steel", x, s * 422.0, -105.0, pitch=90.0, sx=1.10)
            if i % 2 == 0:
                f.place("truss_gusset", "plate", "steel", x, s * 421.0, -160.0, roll=90.0,
                        sx=0.36, sy=0.36)
        for k in range(0, n_bays, 2):
            x0, x1 = k * bay, min(span, (k + 2) * bay)
            run = x1 - x0
            pitch = math.degrees(math.atan2(110.0, run))
            ln = math.hypot(run, 110.0) / 100.0
            for sgn in (1.0, -1.0):
                f.place("truss_diag", "tube", "steel", (x0 + x1) / 2.0, s * 422.0, -105.0,
                        pitch=sgn * pitch, sx=ln)
    for i in range(n_bays + 1):
        x = min(span - 7.0, max(7.0, i * bay))
        f.place("cross_beam", "i_beam", "steel", x, 0.0, -46.0, yaw=90.0, sx=8.44)
        if i % 2 == 0:
            for s in (-1.0, 1.0):
                f.place("cross_gusset", "plate", "steel", x, s * 421.0, -175.0, pitch=90.0,
                        sx=0.40, sy=0.40)

    # ---- the lounge bar
    side = 1.0 if hash01(name) < 0.5 else -1.0
    bar_fitout(f.sub(mid, 0.0), span, side)

    # ---- lounge groups opposite the bar
    lounge_side = -side
    face = side * 90.0
    n_groups = 2 if span < 3500.0 else (3 if span < 6000.0 else 4)
    for k in range(n_groups):
        gx = span * (0.18 + 0.64 * k / max(1, n_groups - 1))
        g = f.sub(gx, lounge_side * (HW - 170.0), face)
        if k % 2 == 0:
            sofa(g, 0.0, 0.0)
            coffee_table(g, 125.0, 0.0)
            side_table(g, 80.0, 110.0)
        else:
            for s in (-1.0, 1.0):
                lounge_chair(g, 10.0, s * 80.0, -s * 90.0)
            side_table(g, 10.0, 0.0)
        floor_lamp(g, 150.0, -110.0)
    for ex in (190.0, span - 190.0):
        for py in (-HW + 90.0, HW - 90.0):
            planter(f, ex, py)

    # ---- a blade sign hanging from the arch, lit, with its name
    sign_x, sign_y = mid, side * (HW - 100.0)
    f.place("sign_frame", "block", "dark", sign_x, sign_y, 330.0, sx=5.0, sy=0.07, sz=0.72)
    f.place("sign_face", "block", "glow_w", sign_x, sign_y - side * 4.5, 330.0, sx=4.7, sy=0.015,
            sz=0.56)
    arch_z = SPRING_Z + ARCH_H * math.sqrt(max(0.0, 1.0 - (sign_y / HW) ** 2)) - 2.5
    for dx in (-230.0, 230.0):
        f.place("sign_hanger", "hss", "steel", sign_x + dx, sign_y, (364.0 + arch_z) / 2.0,
                pitch=90.0, sx=(arch_z - 364.0) / 100.0)
    tx, ty = f.w(sign_x, sign_y - side * 6.0)
    text_actor(f"name_{idx}", name, tx, ty, pair["deck"] + 330.0, f.yaw - 90.0 * side, 34.0,
               unreal.Color(r=255, g=232, b=196, a=255))
    count("bridge")
    count("bay", n_bays)
    log(f"bridge {name}: {pair['left']['block']} to {pair['right']['block']} ({axis}), span {span / 100.0:.1f} m, "
        f"deck z {pair['deck']:.0f} ({pair['frac'] * 100.0:.0f}% of the shorter tower), walls "
        f"{wall_lo:.0f}..{wall_hi:.0f} (facade gap {pair['gap'] / 100.0:.1f} m, probe spread "
        f"{pair['spread'][0]:.0f}/{pair['spread'][1]:.0f} cm), {n_bays} bays")


def sofa(f, lx, ly, face=0.0):
    g = f.sub(lx, ly, face)
    g.place("sofa", "rug", "velvet", 0.0, 0.0, FZ)
    g.place("sofa", "sofa_body", "fabric", 0.0, 0.0, FZ)
    g.place("sofa", "sofa_legs", "steel", 0.0, 0.0, FZ)


def lounge_chair(f, lx, ly, face=0.0):
    g = f.sub(lx, ly, face)
    g.place("chair", "chair_body", "velvet", 0.0, 0.0, FZ)
    g.place("chair", "chair_legs", "steel", 0.0, 0.0, FZ)


def coffee_table(f, lx, ly):
    g = f.sub(lx, ly)
    g.place("coffee", "coffee_top", "quartz", 0.0, 0.0, FZ)
    g.place("coffee", "coffee_base", "dark", 0.0, 0.0, FZ)
    g.place("coffee", "tumbler", "glass", -20.0, 22.0, FZ + 40.0)
    g.place("coffee", "tumbler", "glass", 18.0, -14.0, FZ + 40.0)


def side_table(f, lx, ly):
    g = f.sub(lx, ly)
    g.place("side", "side_table", "steel", 0.0, 0.0, FZ)
    g.place("side", "table_glass", "glass", 0.0, 0.0, FZ + 55.0)
    g.place("side", "table_flame", "glow", 0.0, 0.0, FZ + 55.0)


def planter(f, lx, ly):
    g = f.sub(lx, ly)
    g.place("planter", "planter_body", "stone", 0.0, 0.0, FZ)
    g.place("planter", "planter_soil", "soil", 0.0, 0.0, FZ + 48.0)
    if SHRUB_OK[0]:
        for dx, dy, s in ((-22.0, -6.0, 0.52), (14.0, 8.0, 0.58), (30.0, -8.0, 0.44)):
            g.place("planter_shrub", SHRUB, None, dx, dy, FZ + 50.0, yaw=37.0 * dx, sx=s, sy=s, sz=s)
    else:
        for dx, dy, s in ((-20.0, 0.0, 0.8), (16.0, 6.0, 0.7), (30.0, -6.0, 0.55)):
            g.place("planter_leaf", "shrub_leaf", "green", dx, dy, FZ + 48.0, yaw=37.0 * dx,
                    sx=s, sy=s, sz=s)


def bar_fitout(f, span, side):
    """A backlit bar along one glass wall: fluted stone front, quartz top, lit niche, back bar with a mirror,
    lit shelves and bottles, pendants, stools. Stools sit 42 cm off the bar front (was 60)."""
    bar_len = 100.0 * max(3, int(round(min(700.0, span * 0.34) / 100.0)))
    n = int(bar_len // 100.0)
    y_front = side * 230.0          # bar body front face
    y_body = side * 270.0           # bar body centre (80 deep)
    y_back = side * 416.0           # back-bar cabinet centre
    yaw = 0.0 if side > 0 else 180.0
    for k in range(n):
        x = -bar_len / 2.0 + 50.0 + k * 100.0
        f.place("bar", "bar_module", "stone", x, y_body, FZ, yaw=yaw)
        f.place("bar", "bar_top_module", "quartz", x, y_body, FZ + 100.0, yaw=yaw)
        f.place("backbar", "backbar_module", "dark", x, y_back, FZ, yaw=yaw)
        f.place("backbar", "backbar_top_module", "quartz", x, y_back, FZ + 96.0, yaw=yaw)
        f.place("backbar", "backbar_mirror_module", "mirror", x, side * 431.4, FZ + 102.0, sz=0.98)
        for zs in (128.0, 172.0):
            f.place("backbar", "backbar_shelf_module", "steel", x, y_back + side * 6.0, FZ + zs)
            f.place("shelf_led", "led", "glow", x, y_back + side * 6.0, FZ + zs - 1.6)
            for bx in (-30.0, 0.0, 30.0):
                mk = ("bottle_green", "bottle_clear", "bottle_blue")[(k + int(zs / 4) + int(bx / 30)) % 3]
                f.place("bottle", "bottle", mk, x + bx, y_back + side * 6.0, FZ + zs + 3.0)
    f.place("bar_panel", "block", "dark", 0.0, side * 434.0, FZ + 116.0, sx=bar_len / 100.0, sy=0.04,
            sz=2.32)
    f.place("bar_led", "led", "glow", 0.0, y_front - side * 6.0, FZ + 98.5, sx=bar_len / 100.0)
    for k in range(n):
        x = -bar_len / 2.0 + 50.0 + k * 100.0
        f.place("footrail", "rail", "steel", x, y_front - side * 30.0, FZ + 24.0)
        if k % 2 == 0:
            f.place("footrail_bracket", "hss", "steel", x, y_front - side * 15.0, FZ + 23.5, yaw=90.0,
                    sx=0.30)
    f.place("tap_tower", "tap_tower", "steel", 150.0, y_body + side * 20.0, FZ + 106.0,
            yaw=0.0 if side > 0 else 180.0)
    for k in range(4):
        x = -bar_len / 2.0 + 90.0 + k * (bar_len - 180.0) / 3.0
        stool(f, x, side * 188.0)
        arch_z = SPRING_Z + ARCH_H * math.sqrt(max(0.0, 1.0 - ((y_body + side * 10.0) / HW) ** 2))
        f.place("pendant_cord", "led", "dark", x, y_body, (246.0 + arch_z) / 2.0, sy=0.6, sz=0.6,
                sx=(arch_z - 246.0) / 100.0, pitch=90.0)
        f.place("pendant", "pendant_shade", "dark", x, y_body, 246.0)
        f.place("pendant", "pendant_glow", "glow", x, y_body, 246.0)


def stool(f, lx, ly):
    g = f.sub(lx, ly)
    g.place("stool", "stool_frame", "steel", 0.0, 0.0, FZ)
    g.place("stool", "stool_seat", "leather", 0.0, 0.0, FZ)


def floor_lamp(f, lx, ly):
    g = f.sub(lx, ly)
    g.place("lamp", "floor_lamp_pole", "steel", 0.0, 0.0, FZ)
    g.place("lamp", "floor_lamp_shade", "fabric", 0.0, 0.0, FZ)
    g.place("lamp", "led", "glow", 0.0, 0.0, FZ + 138.0, sx=0.05, sy=2.0, sz=2.0)


# ------------------------------------------------------------------ towers already in the level
def block_patterns():
    out = {}
    for b in CP.blocks():
        forms = sorted({b.lower(), b.lower().replace("-", ""), b.lower().replace("-", "_")})
        out[b] = [re.compile(r"(?<![a-z0-9])" + re.escape(fm) + r"(?![a-z0-9])") for fm in forms]
    return out


def scan_towers():
    """One entry per city_plan block that carries a tower: every part's world bounds, the union box and the labels.
    trust_traces: city_towers' towx_ meshes are the facade itself and have collision; building_kit's entx_/hqk_/
    bldk_ outer skin actors have no collision, so for those the facade comes from the parts present at that height."""
    pats = block_patterns()
    groups = {}
    for a in ea.get_all_level_actors():
        label = a.get_actor_label()
        if not label.startswith(TOWER_PREFIXES):
            continue
        low = label.lower()
        block = None
        for b, ps in pats.items():
            if any(p.search(low) for p in ps):
                block = b
                break
        if block is None:            # e.g. towx_beacons (instanced across the whole city)
            continue
        try:
            org, ext = a.get_actor_bounds(False)
        except Exception as ex:      # noqa: BLE001
            log(f"tower scan: bounds failed for {label}: {ex}")
            continue
        box = (org.x - ext.x, org.x + ext.x, org.y - ext.y, org.y + ext.y, org.z - ext.z, org.z + ext.z)
        g = groups.setdefault(block, {"parts": [], "labels": set()})
        g["parts"].append((label, box))
        g["labels"].add(label)
    towers = []
    for block in sorted(groups):
        g = groups[block]
        box = (min(p[1][0] for p in g["parts"]), max(p[1][1] for p in g["parts"]),
               min(p[1][2] for p in g["parts"]), max(p[1][3] for p in g["parts"]),
               min(p[1][4] for p in g["parts"]), max(p[1][5] for p in g["parts"]))
        towers.append({"block": block, "box": box, "labels": g["labels"], "parts": g["parts"],
                       "trust_traces": any(lab.startswith("towx_") for lab in g["labels"])})
    return towers


def facing_candidate(t1, t2):
    """(gap, axis, left, right, lat0, lat1) when the two towers face each other across a street, else None."""
    x0, x1, y0, y1 = t1["box"][:4]
    X0, X1, Y0, Y1 = t2["box"][:4]
    best = None
    ov = min(y1, Y1) - max(y0, Y0)
    if ov >= MIN_LAT:
        if x1 <= X0:
            gap, left, right = X0 - x1, t1, t2
        elif X1 <= x0:
            gap, left, right = x0 - X1, t2, t1
        else:
            gap = None
        if gap is not None and MIN_BASE_GAP <= gap <= MAX_BASE_GAP:
            best = (gap, "x", left, right, max(y0, Y0), min(y1, Y1))
    ov = min(x1, X1) - max(x0, X0)
    if ov >= MIN_LAT:
        if y1 <= Y0:
            gap, left, right = Y0 - y1, t1, t2
        elif Y1 <= y0:
            gap, right, left = y0 - Y1, t1, t2
        else:
            gap = None
        if gap is not None and MIN_BASE_GAP <= gap <= MAX_BASE_GAP:
            if best is None or gap < best[0]:
                best = (gap, "y", left, right, max(x0, X0), min(x1, X1))
    return best


def own_actors():
    return [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]


def trace_wall(clear, x, y, z, dx, dy, dist, ignore):
    """First hit from (x, y, z) along (dx, dy): (point, actor label) or None."""
    r = unreal.SystemLibrary.line_trace_single(clear.world, unreal.Vector(x, y, z),
                                               unreal.Vector(x + dx * dist, y + dy * dist, z),
                                               unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
                                               unreal.DrawDebugTrace.NONE, True)
    h = CC.hit_of(r)
    if h is None:
        return None
    t = h.to_tuple()
    if not t[0]:
        return None
    a = t[9] if len(t) > 9 else None
    return t[5], (a.get_actor_label() if a is not None else "")


def tower_wall(clear, tower, z, axis, lower, gx, gy, ignore):
    """The tower's outermost wall at height z: the outer edge of every part present at z (its facade), refined by a
    line trace for the generated towx_ towers, whose skin has collision. lower: the tower on the lower side."""
    idx = 0 if axis == "x" else 2
    wall = None
    for _, box in tower["parts"]:
        if box[4] <= z <= box[5]:
            v = box[idx + 1] if lower else box[idx]
            wall = v if wall is None else (max(wall, v) if lower else min(wall, v))
    if wall is None:
        wall = tower["box"][idx + 1] if lower else tower["box"][idx]
    if tower["trust_traces"]:
        dx, dy = (-1.0, 0.0) if axis == "x" else (0.0, -1.0)
        if not lower:
            dx, dy = -dx, -dy
        hit = trace_wall(clear, gx, gy, z, dx, dy, 15000.0, ignore)
        if hit is not None and hit[1] in tower["labels"]:
            return hit[0].x if axis == "x" else hit[0].y
    return wall


def tower_lateral(tower, z, axis):
    """The tower's lateral extent (across the bridge) at height z, from the parts present there."""
    li = 2 if axis == "x" else 0
    lo = hi = None
    for _, box in tower["parts"]:
        if box[4] <= z <= box[5]:
            lo = box[li] if lo is None else min(lo, box[li])
            hi = box[li + 1] if hi is None else max(hi, box[li + 1])
    if lo is None:
        lo, hi = tower["box"][li], tower["box"][li + 1]
    return lo, hi


def probe_at(clear, axis, left, right, deck, ignore):
    """Walls of the two towers over the whole bridge section at this deck height:
    (facade gap, wall_lo, wall_hi, (left spread, right spread), lateral centre) or None."""
    l_lo, l_hi = tower_lateral(left, deck, axis)
    r_lo, r_hi = tower_lateral(right, deck, axis)
    ov0, ov1 = max(l_lo, r_lo), min(l_hi, r_hi)
    if ov1 - ov0 < 1100.0:
        return None            # the two towers do not overlap enough across the bridge at this height
    lat = (ov0 + ov1) / 2.0
    if axis == "x":
        gx, gy = (left["box"][1] + right["box"][0]) / 2.0, lat
    else:
        gx, gy = lat, (left["box"][3] + right["box"][1]) / 2.0
    wls, wrs = [], []
    dz = PROBE_Z0
    while dz <= PROBE_Z1 + 0.1:
        z = deck + dz
        for t in (left, right):
            lo, hi = tower_lateral(t, z, axis)
            if not (lo + 50.0 <= lat - HW and lat + HW <= hi - 50.0):
                return None      # the tube's full width would not land on this tower at this height
        wls.append(tower_wall(clear, left, z, axis, True, gx, gy, ignore))
        wrs.append(tower_wall(clear, right, z, axis, False, gx, gy, ignore))
        dz += PROBE_STEP
    lf, rf = max(wls), min(wrs)
    return rf - lf, lf - EMBED, rf + EMBED, (max(wls) - min(wls), max(wrs) - min(wrs)), lat


def probe_pair(clear, cand):
    """Wall positions at bridge height from real traces. None when the pair can never carry a bridge; a dict with
    `strict` True when the walls at bridge height are the 25 to 60 m the job asks for. It tries the 60, 67.5 and
    75 percent heights and keeps the first one inside 25-60 m, else the tightest span."""
    base_gap, axis, left, right, lat0, lat1 = cand
    lat = (lat0 + lat1) / 2.0
    lb, rb = left["box"], right["box"]
    gx, gy = ((lb[1] + rb[0]) / 2.0, lat) if axis == "x" else (lat, (lb[3] + rb[1]) / 2.0)
    gz = clear.ground(gx, gy, z_top=G + 500.0)
    if gz is None or not (G - 100.0 <= gz <= G + 100.0):
        gz = G
    h_lo = lb[5] - gz
    h_hi = rb[5] - gz
    if h_lo <= MIN_TOWER_H or h_hi <= MIN_TOWER_H:
        return None
    ignore = own_actors()
    base = 0.60 + 0.15 * hash01(left["block"] + "|" + right["block"])
    best = None
    for frac in (base, 0.60, 0.675, 0.75):
        deck = gz + frac * min(h_lo, h_hi)
        got = probe_at(clear, axis, left, right, deck, ignore)
        if got is None:
            continue
        gap, wall_lo, wall_hi, spread, lat = got
        if gap < MIN_GAP or gap > MAX_SPAN:
            continue       # too narrow to fit the tube, or long enough that it is no longer a neighbouring pair
        cand_ = {"axis": axis, "left": left, "right": right, "lat": lat, "ground": gz, "deck": deck,
                 "wall_lo": wall_lo, "wall_hi": wall_hi, "gap": gap, "frac": frac, "h_lo": h_lo, "h_hi": h_hi,
                 "base_gap": base_gap, "strict": gap <= MAX_GAP, "spread": spread}
        if cand_["strict"]:
            return cand_
        if best is None or gap < best["gap"]:
            best = cand_
    return best


def boxes_overlap(a, b, margin=0.0):
    return (a[0] - margin < b[1] and b[0] - margin < a[1] and a[2] - margin < b[3] and b[2] - margin < a[3]
            and a[4] < b[5] and b[4] < a[5])


def choose_pairs(clear, towers, allow_wide=False):
    """Best non-overlapping tower pairs. Strict pass: walls 25-60 m apart at bridge height. With allow_wide (only
    when the strict pass finds fewer than MIN_BRIDGES) a pair whose plan gaps are 25-60 m counts too, even when the
    towers set back with height: the span at bridge height is then longer than the gap at the street."""
    cands = []
    for i, t1 in enumerate(towers):
        for t2 in towers[i + 1:]:
            cand = facing_candidate(t1, t2)
            if cand is None:
                continue
            if allow_wide and not (MIN_GAP <= cand[0] <= MAX_GAP):
                continue
            probed = probe_pair(clear, cand)
            if probed is not None and (probed["strict"] or allow_wide):
                cands.append(probed)
    cands.sort(key=lambda c: (not c["strict"], abs(c["gap"] - 4200.0), -min(c["h_lo"], c["h_hi"]),
                              c["left"]["block"], c["right"]["block"]))
    chosen = []
    used = set()
    boxes = []
    for c in cands:
        if len(chosen) >= MAX_BRIDGES:
            break
        if c["left"]["block"] in used or c["right"]["block"] in used:
            continue
        box = (c["wall_lo"] - 100.0, c["wall_hi"] + 100.0,
               c["lat"] - HW - 100.0, c["lat"] + HW + 100.0, c["deck"] - TRUSS_H - 60.0, c["deck"] + TOP_H + 60.0)
        if c["axis"] == "y":
            box = (c["lat"] - HW - 100.0, c["lat"] + HW + 100.0,
                   c["wall_lo"] - 100.0, c["wall_hi"] + 100.0, c["deck"] - TRUSS_H - 60.0, c["deck"] + TOP_H + 60.0)
        if any(boxes_overlap(box, other) for other in boxes):
            continue
        chosen.append(c)
        used.add(c["left"]["block"])
        used.add(c["right"]["block"])
        boxes.append(box)
    return chosen


# ------------------------------------------------------------------ lights and text
def point_light(label, x, y, z, cd, radius, color=(255, 214, 170)):
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception as e:  # noqa: BLE001
        log(f"  note: {label}: intensity units not set ({e})")
    c.set_editor_property("intensity", cd)
    c.set_editor_property("attenuation_radius", radius)
    c.set_editor_property("light_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Lights")
    count("light")


def text_actor(label, text, x, y, z, yaw, size, color):
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", text)
    except Exception:  # noqa: BLE001
        c.set_text(text)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", color)
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log(f"  text alignment not set for {label}: {e}")
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception as e:  # noqa: BLE001
        log(f"  text shadow not set for {label}: {e}")
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Signs")
    count("text")


# ------------------------------------------------------------------ run
def corridor_box(pair):
    """The clear-air corridor strictly between the two towers' bounds, through the bridge's height."""
    axis, lat = pair["axis"], pair["lat"]
    lo, hi = pair["left"]["box"], pair["right"]["box"]
    if axis == "x":
        return (lo[1] + 300.0, hi[0] - 300.0, lat - HW - 100.0, lat + HW + 100.0,
                pair["deck"] - TRUSS_H - 60.0, pair["deck"] + TOP_H + 60.0)
    return (lat - HW - 100.0, lat + HW + 100.0, lo[3] + 300.0, hi[1] - 300.0,
            pair["deck"] - TRUSS_H - 60.0, pair["deck"] + TOP_H + 60.0)


def run():
    gone = 0
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            gone += 1
    log(f"removed {gone} old {P}* actors")

    clear = CC.Clearance(own_prefix=P, log=log)
    towers = scan_towers()
    tall = 0
    for t in towers:
        h = t["box"][5] - G
        if h >= MIN_TOWER_H:
            tall += 1
    log(f"towers found: {len(towers)} in the downtown grid ({tall} taller than {MIN_TOWER_H / 100.0:.0f} m)")

    pairs = choose_pairs(clear, towers)
    if len(pairs) < MIN_BRIDGES:
        log(f"strict pair search found {len(pairs)} (job wants {MIN_BRIDGES} to {MAX_BRIDGES}): retrying with the "
            f"25-60 m measured at the street, because these towers set back with height")
        pairs = choose_pairs(clear, towers, allow_wide=True)
    if len(pairs) < MIN_BRIDGES:
        log(f"only {len(pairs)} bridge pairs qualify (job wants {MIN_BRIDGES} to {MAX_BRIDGES})")
    if not pairs:
        log("no tower pair qualifies: nothing built")
        return

    build_materials()
    log("interior moves: stools 42 cm off the bar front (was 60), back bar 32 cm nearer the glass "
        "(bartender aisle 95 cm, was 50); every other placement is where it was")
    b = Batch()
    built = 0
    for i, pair in enumerate(pairs):
        name = NAMES[i % len(NAMES)]
        cb = corridor_box(pair)
        if not clear.is_clear(cb[0], cb[1], cb[2], cb[3], cb[4], cb[5],
                              what=f"bridge {name} ({pair['left']['block']}-{pair['right']['block']})"):
            continue
        build_bridge(b, pair, name, i)
        clear.claim(pair["wall_lo"] - 100.0, pair["wall_hi"] + 100.0,
                    pair["lat"] - HW - 100.0, pair["lat"] + HW + 100.0,
                    pair["deck"] - TRUSS_H - 60.0, pair["deck"] + TOP_H + 60.0)
        for k in range(6):
            along = (pair["wall_lo"] + pair["wall_hi"]) / 2.0 + (k % 3 - 1) * min(700.0, pair["gap"] * 0.25)
            across = (1.0 if k // 3 else -1.0) * (HW - 230.0)
            x, y = (along, pair["lat"] + across) if pair["axis"] == "x" else (pair["lat"] + across, along)
            point_light(f"light_{i}_{k}", x, y, pair["deck"] + 300.0, 600.0, 1500.0)
        built += 1
    b.flush()
    log(f"built {built} sky bridges, {COUNT.get('instances', 0)} instanced pieces, {COUNT.get('light', 0)} lights")


def main():
    try:
        run()
    except Exception as e:  # noqa: BLE001
        log(f"FAILED: {e}\n{traceback.format_exc()}")
    try:
        with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as fh:
            fh.write("\n".join(L) + "\n")
    except Exception:  # noqa: BLE001
        pass
    unreal.log("WONDERSKYBRIDGES " + " | ".join(L)[-1500:])


main()
