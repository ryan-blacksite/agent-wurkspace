"""wonder_speakeasies: six hidden bars behind plain doors (job 330 of the office swarm).

SWARM.md job row 330, word for word:
"| 330 | `wonder_speakeasies` | Six hidden bars behind plain doors in Old Town and downtown back streets:
lit doorway, small sign, a glimpse of a warm bar inside | `wspx_` | `City/Wonders/Speakeasies` |  | open |"

SWARM.md "Wonders and night lights (327-338, Dec 13): add-only", the parts that bind this job, word for word:
"These jobs add the landmark pieces people would travel to see, and the light that makes the hangout spots feel
alive after dark. Same rules as every city job: add only (never tear out, move or re-material a built piece), every
spot checked with `Scripts/city_clear.py`, real-looking pieces only, no real brands, the self-review passes and a
cross-check from another AI family. No final pass."
"- **330 `wonder_speakeasies`:** in `oldtown` and `business` side streets, on building walls that face a pavement.
A plain door with a small lit sign, a peephole, and behind a half-open door a warm bar room (bar, stools, bottles,
low light). Never cut into another job's building: place the room as a shallow box against the outside wall."

What it builds (label prefix wspx_, folder City/Wonders/Speakeasies): up to six speakeasies, three in Old Town
(blocks A-S7, C-S7, B-S8 of outskirts_plan.DISTRICTS_RING2, centre (-30000, -85500)) and three downtown in the
business district's side streets (blocks A-N1, A-S1, D-N1 of city_plan, none of which holds a REAL_BUILDINGS
tower). Each site is fully its own geometry, so nothing is cut into another job's building: a plain stone
street-wall segment with a single door opening reads as part of the street wall, the door leaf stands half open,
and the warm bar room is a shallow box behind it. Each site: stone facade with door opening, half-open dark door
leaf with a brass peephole, small lit name board with an invented name plus a glow strip, a wall lantern, a stone
stoop and two planted pots flanking the door; inside, a wood-free bar counter with a pale top, brass foot rail
and four stools, a back-bar with four lit bottle shelves, two round tables with chairs, three pendant bulbs, a rug,
and one warm shadowless point light. Every spot is found at run time with city_clear.Clearance: five ground
samples must hit, stay within a 250 cm spread, sit inside the block (1200 cm inset from the edges so the facade
faces the pavement across the sidewalk), pass is_clear over the whole footprint, and is claimed after. A block
with no clear candidate logs that and ends cleanly.

Rules kept: additions only (destroys only wspx_ actors first; hides nothing; never moves or re-materials another
job's actors); every mesh is generated here at run time (the chamfered-box MD recipe of city_rooftops.py and
hang_oldtown.py, assets SM_Wspx_* in /Game/City/Wonders/Speakeasies) placed by instancing (one ISM actor per part
across all sites); materials are existing assets only, loaded before anything is destroyed; no people, no real
brands, invented names only, no browns; at most one shadowless light per site plus emissive bulbs, strips and
lantern glass.

Photoreal pass (pass_wonder_speakeasies, job 549, Dec 13, by a different model family from the author): edits this
script in place, same wspx_ prefix, same folder, same six sites and footprints, nothing hidden, nothing destroyed
but wspx_*. Bug fixes: the peephole was buried in the middle of the door leaf (now on its street face); the sign's
glow strip was turned 90 degrees and ran into the wall (now a thin underlight along the board, and the board is
mounted flush); the wall lantern's bracket floated 10 cm off the wall (now on it); the pendant shade flared
upward like a cup and its bulb hung below it (now a hollow shade opening down with the bulb raised inside); the
four bar stools stood a metre out from the counter (now at it, logged at run time). Look: a dark metal jamb lining
the door reveal, a brass lever handle, and a warm lit-glass transom over the door; inside, dark baseboard, chair
rail and crown, a pair of brass sconces with warm glass, two framed navy prints, and a leather bar mat. Text signs
are smaller so long names fit their boards.

Run in the live editor (PC session only):
    py "Scripts/wonder_speakeasies.py"
Log: wonder_speakeasies.txt next to this script.
"""
import math
import os
import random
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import outskirts_plan as OP  # noqa: E402

P = "wspx_"
FOLDER = "City/Wonders/Speakeasies"
ASSETS = "/Game/City/Wonders/Speakeasies"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"

# Existing materials only. Every path was checked against unreal/Content on this branch. A key with nothing
# loadable stops the run before anything is destroyed (RULES checklist item 8).
MATS = {
    "stone": [SF + "MI_SF_Stone"],
    "pale": [SF + "MI_SF_PaleStone"],
    "table_top": [LX + "M_Lifex_TableTop"],
    "black": [LX + "M_Lifex_Black"],
    "dark_metal": [SF + "MI_SF_BlackMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "glass": [SF + "MI_SF_Glass"],
    "fabric": ["/Game/Floors89/V2/M_F89V2_FabricGrey"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "soil": [LX + "M_Lifex_Soil"],
    "leaf": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a"],
    "flower_w": [LX + "M_Lifex_FlowerWhite"],
    "flower_r": [LX + "M_Lifex_FlowerRed"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "lantern": ["/Game/City/RealBuildings/M_RB_Lantern"],
    "bottle": [SF + "MI_SF_Bottle"],
    "art": [LX + "M_Lifex_UmbNavy"],
}

NAMES = [
    "The Blind Sparrow",
    "Velvet & Ash",
    "The Copper Fox",
    "Lowlight",
    "The Gilded Key",
    "Half Past Midnight",
]

# (block, name): three Old Town back streets, three downtown business side streets.
SITES = [
    ("A-S7", NAMES[0]),
    ("C-S7", NAMES[1]),
    ("B-S8", NAMES[2]),
    ("A-N1", NAMES[3]),
    ("A-S1", NAMES[4]),
    ("D-N1", NAMES[5]),
]

INSET = 1200.0       # facade centre this far inside the block edge, facing the street across the sidewalk
MAX_SLOPE = 250.0    # ground samples across one site must lie within this, or the candidate is skipped
ROOM_TOP = 470.0     # clearance height above the deck (facade 420 + sign glow margin)

LOG = []
COUNT = {}
SKIPPED = []
PLACES = []
M = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only. A key with nothing loadable stops the run before anything is destroyed."""
    for key, paths in MATS.items():
        for i, path in enumerate(paths):
            if not eal.does_asset_exist(path):
                continue
            mat = unreal.load_asset(path)
            if mat is not None:
                M[key] = mat
                if i:
                    log(f"material {key}: first choice missing, using {path}")
                break
        else:
            raise RuntimeError(f"no existing material for '{key}' (tried {', '.join(paths)})")
    log(f"materials: {len(M)} existing assets loaded, none created")


# ------------------------------------------------------------------ generated meshes (city_rooftops MD recipe)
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
    cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    cr, sr = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    rz = ((cy, -sy, 0.0), (sy, cy, 0.0), (0.0, 0.0, 1.0))
    ry = ((cp, 0.0, sp), (0.0, 1.0, 0.0), (-sp, 0.0, cp))
    rx = ((1.0, 0.0, 0.0), (0.0, cr, -sr), (0.0, sr, 0.0))

    def mul(a, b):
        return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)) for i in range(3))
    return mul(rz, mul(ry, rx))


def _apply(m, p):
    return (m[0][0] * p[0] + m[0][1] * p[1] + m[0][2] * p[2],
            m[1][0] * p[0] + m[1][1] * p[1] + m[1][2] * p[2],
            m[2][0] * p[0] + m[2][1] * p[1] + m[2][2] * p[2])


class MD:
    """Raw mesh data (copied from city_rooftops.py): every triangle keeps how it should face."""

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
            self.t.append((a + base, b + base, c + base, (mode, ref2)))
        return self

    def box(self, x0, x1, y0, y1, z0, z1, e=1.0):
        """A box with every edge chamfered by e (hard edges catch a thin line of light)."""
        sx, sy, sz = x1 - x0, y1 - y0, z1 - z0
        e = max(0.0, min(e, sx / 2.2, sy / 2.2, sz / 2.2))
        a, b, c = sx / 2.0, sy / 2.0, sz / 2.0
        A, B, C = a - e, b - e, c - e
        o = ((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0)
        face = ("away", o)

        def P(x, y, z):
            return (o[0] + x, o[1] + y, o[2] + z)
        for s in (-1.0, 1.0):
            self.quad([P(s * a, -B, -C), P(s * a, B, -C), P(s * a, B, C), P(s * a, -B, C)], face)
            self.quad([P(-A, s * b, -C), P(A, s * b, -C), P(A, s * b, C), P(-A, s * b, C)], face)
            self.quad([P(-A, -B, s * c), P(A, -B, s * c), P(A, B, s * c), P(-A, B, s * c)], face)
        if e <= 0.0:
            return self
        for s1 in (-1.0, 1.0):
            for s2 in (-1.0, 1.0):
                self.quad([P(s1 * a, s2 * B, -C), P(s1 * A, s2 * b, -C),
                           P(s1 * A, s2 * b, C), P(s1 * a, s2 * B, C)], face)
                self.quad([P(s1 * a, -B, s2 * C), P(s1 * A, -B, s2 * c),
                           P(s1 * A, B, s2 * c), P(s1 * a, B, s2 * C)], face)
                self.quad([P(-A, s1 * b, s2 * C), P(-A, s1 * B, s2 * c),
                           P(A, s1 * B, s2 * c), P(A, s1 * b, s2 * C)], face)
        for s1 in (-1.0, 1.0):
            for s2 in (-1.0, 1.0):
                for s3 in (-1.0, 1.0):
                    i = [self._vert(P(s1 * a, s2 * B, s3 * C)), self._vert(P(s1 * A, s2 * b, s3 * C)),
                         self._vert(P(s1 * A, s2 * B, s3 * c))]
                    self.t.append((i[0], i[1], i[2], face))
        return self

    def bar(self, p0, p1, w, h=None, up=(0.0, 0.0, 1.0)):
        """A straight bar of w x h section from p0 to p1 (a strut, a rail, a cord)."""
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
        """A smooth round wall through prof [(z, r)] bottom to top; inner: the wall faces the axis."""
        rows = []
        for (z, r) in prof:
            rows.append([self._vert((cx + r * math.cos(2 * math.pi * j / n), cy + r * math.sin(2 * math.pi * j / n), z),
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

    def annulus(self, cx, cy, z, ro, ri, n=24, up=1.0):
        for j in range(n):
            a0, a1 = 2 * math.pi * j / n, 2 * math.pi * (j + 1) / n
            c0, s0, c1, s1 = math.cos(a0), math.sin(a0), math.cos(a1), math.sin(a1)
            self.quad([(cx + ri * c0, cy + ri * s0, z), (cx + ro * c0, cy + ro * s0, z),
                       (cx + ro * c1, cy + ro * s1, z), (cx + ri * c1, cy + ri * s1, z)], ("dir", (0.0, 0.0, up)))
        return self

    def cyl(self, cx, cy, z0, z1, r, n=16, top=True, bottom=False):
        return self.lathe(cx, cy, [(z0, r), (z1, r)], n, top, bottom)

    def disc(self, cx, cy, z, r, n=24, up=1.0):
        c = self._vert((cx, cy, z))
        rim = [self._vert((cx + r * math.cos(2 * math.pi * j / n), cy + r * math.sin(2 * math.pi * j / n), z))
               for j in range(n)]
        for j in range(n):
            self.t.append((c, rim[j], rim[(j + 1) % n], ("dir", (0.0, 0.0, up))))
        return self


def _spheroid(md, cx, cy, cz, rx, rz, n=14, steps=6):
    prof = []
    for i in range(steps + 1):
        t = -1.0 + 2.0 * i / steps
        prof.append((cz + rz * t, max(0.8, rx * math.sqrt(max(0.0, 1.0 - t * t)))))
    return md.lathe(cx, cy, prof, n, top=True, bottom=True)


def oriented(md):
    """Every triangle of md as (a, b, c) with cross(b - a, c - a) pointing the way its rule says."""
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


def mesh_asset(key, md, mk):
    """The static mesh asset ASSETS/SM_Wspx_<key> from an MD (one material slot)."""
    name = "SM_Wspx_" + key
    path = f"{ASSETS}/{name}"
    sm = unreal.load_asset(path) if eal.does_asset_exist(path) else None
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
    MESHES[key] = (sm, mk)
    return sm


def build_meshes():
    """Every speakeasy mesh, built once (SM_Wspx_*). Local frame: +x faces the street, base at z 0."""
    # foundation slab: 1140 x 1240, top at z 0, 72 deep so it closes to lower ground
    t = MD()
    t.box(-800, 340, -620, 620, -72, 0, 2)
    mesh_asset("slab", t, "stone")
    # facade wall pieces round a 110 x 230 door opening (wall x -40..0, z 0..420)
    t = MD()
    t.box(-40, 0, 55, 600, 0, 420, 2)
    mesh_asset("facade_l", t, "stone")
    t = MD()
    t.box(-40, 0, -600, -55, 0, 420, 2)
    mesh_asset("facade_r", t, "stone")
    t = MD()
    t.box(-40, 0, -55, 55, 230, 420, 2)
    mesh_asset("facade_head", t, "stone")
    # facade coping: pale cap over the street wall, overlapping the wall tops so no seam shows
    t = MD()
    t.box(-48, 8, -608, 608, 418, 432, 2)
    mesh_asset("facade_coping", t, "pale")
    # door leaf, hinged at local y 0, spans y 0..100, half open at +35 degrees (swings inward, -x)
    t = MD()
    t.box(-3, 3, 0, 100, 0, 228, 1)
    mesh_asset("door_leaf", t, "black")
    t = MD()
    t.box(3.5, 5.5, 12, 88, 40, 190, 0.8)
    t.box(3.5, 5.5, 12, 88, 14, 26, 0.8)
    mesh_asset("door_molding", t, "dark_metal")
    t = MD()
    t.box(3, 7, 20, 80, 8, 20, 0.6)
    mesh_asset("door_kick", t, "brass")
    # peephole: brass ring with a dark glass eye, axis along x, on the leaf
    t = MD()
    t.box(-2, 2, -6, 6, -6, 6, 0.8)
    mesh_asset("peephole_brass", t, "brass")
    t = MD()
    t.box(-2.6, 2.6, -3.5, 3.5, -3.5, 3.5, 0.5)
    mesh_asset("peephole_glass", t, "black")
    # name board over the door (170 x 45) with a brass bottom edge, centred on its origin
    t = MD()
    t.box(-3, 3, -85, 85, -22, 22, 1.5)
    mesh_asset("sign_board", t, "black")
    t = MD()
    t.box(-3.4, 3.4, -85, 85, -22, -15, 0.8)
    mesh_asset("sign_brass", t, "brass")
    # glow strip: 100 cm along y, scaled by instances
    t = MD()
    t.box(-2, 2, -50, 50, -1, 1, 0.4)
    mesh_asset("strip_glow", t, "bulb_warm")
    # wall lantern: dark bracket arm, framed emissive glass box, cap
    t = MD()
    t.bar((0, 0, 18), (16, 0, 18), 4)
    t.box(12, 20, -4, 4, 0, 36, 1.0)
    t.box(8, 24, -10, 10, 36, 42, 1.0)
    mesh_asset("lantern_dark", t, "dark_metal")
    t = MD()
    t.box(12, 20, -7, 7, 4, 32, 1.0)
    mesh_asset("lantern_glass", t, "lantern")
    # room shell: side walls, back wall, ceiling slab (interior x -740..-40, y -560..560, z 0..380)
    t = MD()
    t.box(-780, -40, 560, 600, 0, 380, 2)
    mesh_asset("wall_side_p", t, "pale")
    t = MD()
    t.box(-780, -40, -600, -560, 0, 380, 2)
    mesh_asset("wall_side_m", t, "pale")
    t = MD()
    t.box(-780, -740, -600, 600, 0, 380, 2)
    mesh_asset("wall_back", t, "pale")
    t = MD()
    t.box(-780, 20, -600, 600, 380, 392, 2)
    mesh_asset("ceiling", t, "black")
    # bar counter: stone body, pale top, dark panelled front, brass foot rail (420 long)
    t = MD()
    t.box(-40, 40, -210, 210, 0, 100, 2)
    mesh_asset("counter_stone", t, "stone")
    t = MD()
    t.box(-52, 52, -225, 225, 99, 107, 2)
    mesh_asset("counter_top", t, "table_top")
    t = MD()
    t.box(34, 40, -190, 190, 0, 12, 1.0)
    y = -140.0
    while y <= 145.0:
        t.box(36, 40.5, y - 3, y + 3, 18, 92, 0.8)
        y += 95.0
    mesh_asset("counter_dark", t, "dark_metal")
    t = MD()
    t.bar((56, -180, 22), (56, 180, 22), 3.5)
    for yy in (-90.0, 0.0, 90.0):
        t.bar((40, yy, 22), (56, yy, 22), 2.5)
    mesh_asset("counter_brass", t, "brass")
    # back-bar: dark uprights, pale shelves (tops at 64/124/184/244), brass cornice
    t = MD()
    for sy in (-215.0, 215.0):
        t.box(-18, 18, sy - 6, sy + 6, 0, 286, 1.5)
    t.box(-20, -16, -221, 221, 20, 286, 1.0)
    t.box(-24, 24, -229, 229, 282, 294, 2)
    mesh_asset("backbar_dark", t, "dark_metal")
    t = MD()
    for z in (60, 120, 180, 240):
        t.box(-16, 18, -205, 205, z, z + 4, 1.0)
    mesh_asset("backbar_shelf", t, "table_top")
    # bottle: small dark bottle with a lit amber neck dot (two meshes, placed together)
    t = MD()
    t.lathe(0, 0, [(0, 4.2), (15, 4.2), (19, 3.4), (25, 1.4), (28, 1.4)], 12, top=True, bottom=True)
    mesh_asset("bottle", t, "bottle")
    # backless counter stool: round fabric seat, splayed dark legs, foot ring
    t = MD()
    t.lathe(0, 0, [(58, 20), (64, 21), (68, 18)], 18, top=True, bottom=True)
    mesh_asset("stool_seat", t, "fabric")
    t = MD()
    for sx, sy in ((-13, -13), (-13, 13), (13, -13), (13, 13)):
        t.bar((sx * 1.45, sy * 1.45, 0), (sx, sy, 60), 3.0)
    for yy in (-15, 0, 15):
        t.bar((-19, yy, 24), (19, yy, 24), 2.0)
    mesh_asset("stool_frame", t, "dark_metal")
    # round dining table: stone disc top on a turned dark pedestal
    t = MD()
    t.lathe(0, 0, [(62, 44), (68, 47), (72, 48)], 24, top=True, bottom=True)
    mesh_asset("table_top_r", t, "table_top")
    t = MD()
    t.lathe(0, 0, [(0, 26), (5, 26), (10, 10), (58, 8), (63, 16)], 18, top=True, bottom=True)
    mesh_asset("table_base", t, "dark_metal")
    # dining chair, faces +x: dark frame, grey seat pad and back pad
    t = MD()
    t.box(-20, 20, -19, 19, 44, 48, 1.5)
    for sx, sy in ((-17, -16), (-17, 16), (17, -16), (17, 16)):
        top = (-19, sy, 86) if sx < 0 else (15, sy, 46)
        t.bar((sx, sy, 0), top, 3.0)
    t.box(-22, -19, -17, 17, 62, 72, 1.0)
    t.box(-22, -19, -17, 17, 76, 86, 1.0)
    mesh_asset("chair_frame", t, "dark_metal")
    t = MD()
    t.box(-17, 17, -16, 16, 47, 51, 1.5)
    t.box(-19, -15, -14, 14, 60, 78, 2)
    mesh_asset("chair_pad", t, "fabric")
    # pendant: dark cord, small cap shade, warm bulb
    t = MD()
    t.bar((0, 0, 0), (0, 0, 74), 1.6)
    mesh_asset("pendant_cord", t, "dark_metal")
    t = MD()
    prof = [(74, 16), (88, 11), (92, 3)]
    t.lathe(0, 0, prof, 20, top=False, bottom=False)
    t.lathe(0, 0, [(z, r - 1.4) for (z, r) in reversed(prof)], 20, top=False, bottom=False, inner=True)
    t.annulus(0, 0, 74, 16, 14.6, 20, -1.0)
    t.annulus(0, 0, 92, 3, 1.6, 20, 1.0)
    mesh_asset("pendant_shade", t, "dark_metal")
    t = MD()
    t.lathe(0, 0, [(68, 5.5), (74, 5.0)], 12, top=True, bottom=True)
    mesh_asset("pendant_bulb", t, "bulb_warm")
    # rug: thin, 400 x 700, top 0.6 above the floor so nothing is coplanar
    t = MD()
    t.box(-200, 200, -350, 350, 0, 0.6, 0.3)
    mesh_asset("rug", t, "fabric")
    # stoop: stone step in front of the door, its top 1 cm proud of the slab so nothing is coplanar
    t = MD()
    t.box(0, 320, -160, 160, -4, 1, 1.5)
    mesh_asset("stoop", t, "pale")
    # street pot: stone cube, soil, clipped shrub with flowers
    t = MD()
    t.box(-45, 45, -45, 45, 0, 52, 2)
    t.box(-50, 50, -50, 50, 50, 60, 2)
    mesh_asset("pot_stone", t, "planter")
    t = MD()
    t.box(-40, 40, -40, 40, 52, 57, 1)
    mesh_asset("pot_soil", t, "soil")
    t = MD()
    _spheroid(t, 0, 0, 84, 34, 30)
    _spheroid(t, 18, 14, 74, 24, 22)
    _spheroid(t, -18, -14, 74, 24, 22)
    mesh_asset("pot_shrub", t, "leaf")
    t = MD()
    for (x, y, z) in ((24, 20, 104), (-20, 14, 108), (6, -26, 106)):
        _spheroid(t, x, y, z, 8, 7, n=10, steps=4)
    mesh_asset("pot_flower_w", t, "flower_w")
    t = MD()
    for (x, y, z) in ((-24, -16, 102), (20, -14, 108), (-6, 26, 104)):
        _spheroid(t, x, y, z, 8, 7, n=10, steps=4)
    mesh_asset("pot_flower_r", t, "flower_r")
    # table dressing: bottle and two goblets on the tables
    t = MD()
    t.lathe(0, 0, [(0, 4.3), (15, 4.3), (19, 3.6), (26, 1.5), (29, 1.5), (31, 2.0)], 14, top=True, bottom=True)
    mesh_asset("table_bottle", t, "bottle")
    t = MD()
    t.lathe(0, 0, [(0, 3.6), (2, 3.6), (4, 1.2), (10, 1.2), (13, 2.2), (24, 4.8)], 14, top=True, bottom=True)
    mesh_asset("goblet", t, "glass")
    # -------------------------------------------------- photoreal pass additions (job 549)
    # door jamb lining the reveal (dark metal), clear of the swinging leaf
    t = MD()
    t.box(-36, -4, -55, -54, 0, 229, 0.8)
    t.box(-36, -4, 54, 55, 0, 229, 0.8)
    t.box(-36, -4, -55, 55, 229, 230, 0.8)
    mesh_asset("door_jamb", t, "dark_metal")
    # lever handle on the leaf's street face: a brass rose and a bar
    t = MD()
    t.box(0, 2.4, -5, 5, -5, 5, 0.8)
    t.bar((2.4, 0, 0), (4.0, -14, 0), 2.6)
    mesh_asset("door_handle", t, "brass")
    # transom over the door: dark frame with two muntins and a warm glass pane behind them
    t = MD()
    t.box(-0.6, 3.2, -47, 47, 237, 241, 0.8)
    t.box(-0.6, 3.2, -47, 47, 269, 273, 0.8)
    t.box(-0.6, 3.2, -47, -44, 241, 269, 0.8)
    t.box(-0.6, 3.2, 44, 47, 241, 269, 0.8)
    t.box(-0.6, 3.2, -1.5, 1.5, 241, 269, 0.6)
    t.box(-0.6, 3.2, -44, 44, 254, 256, 0.6)
    mesh_asset("transom_frame", t, "dark_metal")
    t = MD()
    t.box(0.4, 2.0, -43, 43, 242, 268, 0.4)
    mesh_asset("transom_glass", t, "bulb_amber")
    # interior trim: baseboard, chair rail and crown along both side walls
    t = MD()
    t.box(-739, -41, 552, 560.5, -0.5, 14, 0.6)
    t.box(-739, -41, -560.5, -552, -0.5, 14, 0.6)
    mesh_asset("baseboard", t, "dark_metal")
    t = MD()
    t.box(-739, -41, 553, 560.5, 86, 92, 0.6)
    t.box(-739, -41, -560.5, -553, 86, 92, 0.6)
    mesh_asset("chair_rail", t, "dark_metal")
    t = MD()
    t.box(-739, -41, 553, 560.5, 366, 379.5, 0.6)
    t.box(-739, -41, -560.5, -553, 366, 379.5, 0.6)
    mesh_asset("crown", t, "dark_metal")
    # wall sconces, one on each side wall: brass plate and arm, warm glass shade, dark cap
    t = MD()
    for s in (-1.0, 1.0):
        y0, y1 = sorted((s * 557, s * 560.5))
        t.box(-302, -298, y0, y1, 200, 230, 0.5)
        t.bar((-300, s * 558, 215), (-300, s * 550, 215), 2.0)
        y0, y1 = sorted((s * 545, s * 552))
        t.box(-305, -295, y0, y1, 222, 225, 0.5)
    mesh_asset("sconce_brass", t, "brass")
    t = MD()
    for s in (-1.0, 1.0):
        y0, y1 = sorted((s * 546, s * 552))
        t.box(-304, -296, y0, y1, 210, 222, 0.8)
    mesh_asset("sconce_glass", t, "bulb_warm")
    # framed prints on the side walls: brass frame round a recessed navy panel
    t = MD()
    for s in (-1.0, 1.0):
        y0, y1 = sorted((s * 555.5, s * 560.5))
        for (x0, x1, z0, z1) in ((-590, -530, 256, 262), (-590, -530, 198, 204),
                                (-590, -584, 204, 256), (-536, -530, 204, 256)):
            t.box(x0, x1, y0, y1, z0, z1, 0.5)
    mesh_asset("art_frame", t, "brass")
    t = MD()
    for s in (-1.0, 1.0):
        y0, y1 = sorted((s * 556.5, s * 558.5))
        t.box(-585, -535, y0, y1, 203, 257, 0.3)
    mesh_asset("art_panel", t, "art")
    # leather bar mat on the counter top, 1 cm thick
    t = MD()
    t.box(-34, 34, -170, 170, 107.0, 108.0, 0.4)
    mesh_asset("bar_mat", t, "black")
    log(f"meshes: {len(MESHES)} built in {ASSETS} (SM_Wspx_*)")


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh) if isinstance(mesh, str) else mesh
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
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glow", "glass", "bulb", "lantern", "flower")


class Batch:
    """Queues instances of the generated meshes, plus the text signs and point lights. flush() makes one ISM
    actor per part across all six sites."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def mesh(self, key, x, y, z, yaw=0.0, sx=1.0, sy=1.0, sz=1.0):
        if key not in MESHES:
            raise KeyError(f"mesh key {key!r} was not built")
        sm, mk = MESHES[key]
        self.q.setdefault((key, sm, mk), []).append(xform(x, y, z, yaw, 0.0, 0.0, sx, sy, sz))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def count(self):
        return sum(len(ts) for ts in self.q.values())

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items(), key=lambda kv: kv[0][0]):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor(label, mesh, M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []
        return n


_TEXT_N = [0]
_LIGHT_N = [0]


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (its front is local +x)."""
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", text)
    except Exception:  # noqa: BLE001
        c.set_text(text)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log(f"  text alignment not set for {label}: {e}")
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward, ly left, z up from oz (the deck top). Parts are placed by mesh origin."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def mesh(self, key, lx, ly, z=0.0, yaw=0.0, sx=1.0, sy=1.0, sz=1.0):
        x, y = self.world(lx, ly)
        self.b.mesh(key, x, y, self.oz + z, self.yaw + yaw, sx, sy, sz)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        _TEXT_N[0] += 1
        self.b.text(f"sign_{_TEXT_N[0]}_{label}", text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        _LIGHT_N[0] += 1
        self.b.light(f"light_{_LIGHT_N[0]}", x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        """A frame at a local spot, turned yaw degrees more."""
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


def put_all(f, keys, lx=0.0, ly=0.0, z=0.0, yaw=0.0):
    """Place every mesh of a multi-material piece at one spot."""
    for k in keys:
        f.mesh(k, lx, ly, z, yaw)


DOOR_OPEN = 35.0  # the leaf stands this far off closed, swinging inward


def build_site(b, fx, fy, yaw, deck, name, rng):
    """One speakeasy: plain street wall with a half-open door, warm bar room behind it. Frame +x faces the
    pavement; the room runs back to local x -780."""
    f = Frame(b, fx, fy, deck, yaw)
    put_all(f, ("slab",))
    put_all(f, ("facade_l", "facade_r", "facade_head", "facade_coping"))
    put_all(f, ("wall_side_p", "wall_side_m", "wall_back", "ceiling"))
    put_all(f, ("stoop",), 0, 0, 0)
    put_all(f, ("door_jamb",))
    put_all(f, ("transom_frame", "transom_glass"))
    put_all(f, ("baseboard", "chair_rail", "crown"))
    put_all(f, ("sconce_brass", "sconce_glass"))
    put_all(f, ("art_frame", "art_panel"))
    # door leaf half open on its hinge, with molding, kick plate, handle and peephole riding on it
    hinge = f.sub(-6, -52, DOOR_OPEN, 0)
    put_all(hinge, ("door_leaf", "door_molding", "door_kick"))
    hinge.mesh("door_handle", 5.6, 78, 108)
    px, py = hinge.world(5.0, 50)
    b.mesh("peephole_brass", px, py, deck + 150, yaw + DOOR_OPEN)
    b.mesh("peephole_glass", px, py, deck + 150, yaw + DOOR_OPEN)
    bump("doors")
    # small lit sign over the door: board flush on the wall, brass edge, underlight, warm lettering
    put_all(f, ("sign_board", "sign_brass"), 3.2, 0, 300)
    f.mesh("strip_glow", 6.9, 0, 276.5, yaw=0.0, sx=0.35, sy=1.7)
    f.text("door_name", name, 7.0, 0, 300, 15, (255, 222, 178))
    # wall lantern beside the door
    put_all(f, ("lantern_dark", "lantern_glass"), 0.0, 190, 250)
    # pots flanking the door
    for sy in (-260.0, 260.0):
        pf = f.sub(150, sy, rng.uniform(-8, 8))
        put_all(pf, ("pot_stone", "pot_soil", "pot_shrub", "pot_flower_w", "pot_flower_r"))
    bump("pots", 2)
    # bar counter across the room (its length runs along local y) with four stools facing it
    bf = f.sub(-620, 0, 0.0)
    put_all(bf, ("counter_stone", "counter_top", "counter_dark", "counter_brass"))
    put_all(bf, ("bar_mat",))
    for sy in (-150.0, -50.0, 50.0, 150.0):
        sf = f.sub(-535, sy, 180.0 + rng.uniform(-6, 6))
        put_all(sf, ("stool_seat", "stool_frame"))
    bump("stools", 4)
    # back-bar with four lit shelves of bottles
    bb = f.sub(-717, 0, 0.0)
    put_all(bb, ("backbar_dark", "backbar_shelf"))
    for shelf_top in (64, 124, 184, 244):
        for i in range(9):
            by = -180 + 45 * i + rng.uniform(-8, 8)
            bb.mesh("bottle", 0, by, shelf_top, yaw=rng.uniform(0, 360))
        bb.mesh("strip_glow", -2, 0, shelf_top - 7, yaw=0.0, sy=4.0)
    bump("bottles", 36)
    # two round tables with chairs, bottle and goblets on each
    for ty in (-330.0, 330.0):
        tf = f.sub(-380, ty, rng.uniform(0, 360))
        put_all(tf, ("table_top_r", "table_base"))
        tf.mesh("table_bottle", 14, -12, 72, yaw=rng.uniform(0, 360))
        tf.mesh("goblet", -16, 14, 72)
        tf.mesh("goblet", 20, 16, 72)
        for a in (30.0, 210.0):
            cf = tf.sub(78 * math.cos(math.radians(a)), 78 * math.sin(math.radians(a)), a + 180.0)
            put_all(cf, ("chair_frame", "chair_pad"))
        bump("tables")
    # pendants over the bar, rug under the tables, one warm light over the room
    for py in (-120.0, 0.0, 120.0):
        put_all(f, ("pendant_cord",), -620, py, 306)
        put_all(f, ("pendant_shade",), -620, py, 218)
        put_all(f, ("pendant_bulb",), -620, py, 226)
    bump("pendants", 3)
    f.mesh("rug", -380, 0, 0)
    f.light(-400, 0, 300, 150, 950)
    bump("sites")


def candidates_for(rect):
    """Six facade spots inside a block, each facing the street across the sidewalk: the middle of every edge
    plus an offset spare on the long sides."""
    x0, x1, y0, y1 = rect
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    return [
        (cx, y0 + INSET, -90.0),
        (cx, y1 - INSET, 90.0),
        (x1 - INSET, cy, 0.0),
        (x0 + INSET, cy, 180.0),
        (cx - 2200.0, y0 + INSET, -90.0),
        (cx + 2200.0, y1 - INSET, 90.0),
    ]


FOOT = (-800.0, 420.0, -650.0, 650.0)  # local (lx0, lx1, ly0, ly1) covered by one site


def footprint_world(fx, fy, yaw):
    corners = [rel(fx, fy, yaw, lx, ly) for lx, ly in
               ((FOOT[0], FOOT[2]), (FOOT[1], FOOT[2]), (FOOT[1], FOOT[3]), (FOOT[0], FOOT[3]))]
    return min(p[0] for p in corners), max(p[0] for p in corners), \
        min(p[1] for p in corners), max(p[1] for p in corners)


def sample_points(fx, fy, yaw):
    """Five ground probes across one site: both facade corners, the centre and both back corners."""
    return [rel(fx, fy, yaw, lx, ly) for lx, ly in
            ((0.0, -600.0), (0.0, 600.0), (-400.0, 0.0), (-780.0, -600.0), (-780.0, 600.0))]


def run():
    load_materials()
    # destroy only our own prefix, then build again (idempotent re-run)
    own = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in own:
        ea.destroy_actor(a)
    log(f"removed {len(own)} existing {P}* actors")
    build_meshes()
    clear = CC.Clearance(own_prefix=P, log=log)
    log("photoreal pass: bar stools moved from local x -470 to -535 (they stood 1 m off the counter)")
    b = Batch()
    rng = random.Random(330)
    for block, name in SITES:
        try:
            rect = OP.block(block)
        except Exception as e:  # noqa: BLE001
            SKIPPED.append(f"{block} ({name}): no block rect ({e})")
            log(f"skip {block} ({name}): no block rect ({e})")
            continue
        done = False
        for i, (fx, fy, yaw) in enumerate(candidates_for(rect)):
            tag = f"{block} cand {i} ({name})"
            grounds = [clear.ground(x, y) for x, y in sample_points(fx, fy, yaw)]
            if any(g is None for g in grounds):
                SKIPPED.append(f"{tag}: no ground")
                log(f"skip {tag}: no ground")
                continue
            if max(grounds) - min(grounds) > MAX_SLOPE:
                SKIPPED.append(f"{tag}: slope {max(grounds) - min(grounds):.0f} cm")
                log(f"skip {tag}: slope {max(grounds) - min(grounds):.0f} cm")
                continue
            deck = max(grounds) + 2.0
            x0, x1, y0, y1 = footprint_world(fx, fy, yaw)
            if not clear.is_clear(x0, x1, y0, y1, min(grounds) - 60.0, deck + ROOM_TOP, what=tag):
                continue
            build_site(b, fx, fy, yaw, deck, name, rng)
            clear.claim(x0, x1, y0, y1, min(grounds) - 60.0, deck + ROOM_TOP)
            PLACES.append(f"{name} on {block} at ({fx:.0f}, {fy:.0f}) yaw {yaw:.0f}")
            log(f"placed {name} on {block} at ({fx:.0f}, {fy:.0f}) yaw {yaw:.0f}")
            done = True
            break
        if not done:
            SKIPPED.append(f"{block} ({name}): no clear candidate")
            log(f"skip {block} ({name}): no clear candidate")
    n = b.flush()
    log(f"sites: {len(PLACES)} placed, {len(SKIPPED)} skipped; {n} instanced pieces")
    for p in PLACES:
        log(f"  place: {p}")
    for s in SKIPPED:
        log(f"  skipped: {s}")


def main():
    try:
        run()
    except Exception:  # noqa: BLE001
        LOG.append(traceback.format_exc())
        print(traceback.format_exc())
    finally:
        path = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
        with open(path, "w") as fh:
            fh.write("\n".join(LOG) + "\n")
            fh.write(f"counts: {COUNT}\n")


if __name__ == "__main__":
    main()
