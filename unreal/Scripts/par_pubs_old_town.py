"""par_pubs_old_town: old-world pubs in Old Town (job 960 of the office swarm).

SWARM.md job table, row 960, word for word:
"| 960 | `par_pubs_old_town` | Old-world pubs: wood-and-brass pubs with snugs, a long bar, dart boards and
sidewalk benches | `ppotx_` | `City/Paradise/PubsOldTown` |  | open |"

Rules that bind this job (SWARM.md hangout/utopia layer and RULES.md city build-out, word for word in spirit):
additions only; destroy only your own prefix at the start; never move, hide or re-material another job's actor
(this job lists no hide-not-delete actors, so nothing is hidden); every spot checked with
city_clear.Clearance(own_prefix="ppotx_") and claimed after; stand on clear.ground(); stay inside the job's
area; invented names only, no real brands, no people. Ryan (Dec 13): the city is a utopia loaded with places
to hang out - pubs included - added on top of what is built, never replacing it.

Old Town look (r2_oldtown.py / hang_oldtown.py): stone and cream-render buildings, dark metal, warm lit
windows, cobbled squares. This job matches it: cream-render walls with pale stone trim, charcoal timber posts
and studs (the "wood" of the brief, read as dark timber against cream render, no brown facades), brass rails,
handles and lanterns, a pitched slate roof, and warm lamplight inside.

What it builds (label prefix ppotx_, folder City/Paradise/PubsOldTown): up to 6 old-world pubs, at most one
per Old Town block (A-D x S7-S8, district_plan theme "oldtown", centre (-30000, -85500)), each found at run
time and skipped (logged) when the spot is blocked, steep, wet or has no ground. A pub is a freestanding
open-front pavilion, 13.0 m wide x 9.0 m deep with a 4.0 m front terrace (checked footprint 13.4 m x 13.4 m,
ridge about 5.5 m up):
- cream-render walls built as pieces round the openings (never a solid core): back and side walls full height,
  front wall as sill, header and piers round a glazed double door and two glazed windows with dark mullion
  frames; gable triangles at both ends under a pitched slate roof with overhanging eaves and a ridge cap.
- charcoal timber: front posts, a header beam, studs and rails on the side and back faces.
- a lit name board on the header beam (invented pub names), two wall lanterns flanking the door, a striped
  awning (green, cream or red) over each front window.
- inside, open to walk into through the glazed door: an interior stone floor, a long bar (900 cm) with a dark
  timber panelled front, pale stone top and brass foot rail, six bar stools; a back-bar against the back wall
  with three pale shelves of bottles and a warm glow strip; three pendant lanterns over the bar; two snug
  booths (high-backed timber benches with fabric cushions, a stone-topped table and a chair) along the left
  wall; two dartboards on the right wall over a pale oche line, with a high table and stools beside them; two
  round dining tables with chairs, candles, bottles and goblets in the middle.
- on the front terrace: two sidewalk benches facing the street, a round cafe table with chairs, long stone
  planters, square planters by the door, two barrels, an olive tree planter, festoon posts with sagging
  bulb spans across the terrace front, and warm point lights (three per pub, no shadows).
Ground candidates follow hang_oldtown.py's Old Town logic (the square round its fountain, the clock tower
plaza, wine-bar and bistro courts, the park plaza, forecourt bands, then block quarters), turned to face the
district centre or the square. Every footprint stays inside its block, stands on clear.ground() (deck top
2 cm above the highest sampled ground, stone skirt closing the low side), is checked with is_clear() up to
full ridge height and claimed after. A block with no clear spot is logged and left exactly as built.

Meshes are built here at run time in memory (the MD/chamfered-box recipe of city_rooftops.py, street_life.py
and hang_oldtown.py; assets SM_Ppotx_* in /Game/City/Paradise/PubsOldTown) and placed by instancing, one
InstancedStaticMeshComponent actor per part across the district. The only engine shape is the 1 cm festoon
wire cylinder between two bulb points. Materials are existing assets only, loaded before anything is
destroyed, so a missing material stops the run with the old ppotx_ build intact.

Run in the live editor (PC session only):
    py "Scripts/par_pubs_old_town.py"
Log: par_pubs_old_town.txt next to this script. Model: Muse Ember 1.1 Free.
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
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

P = "ppotx_"
FOLDER = "City/Paradise/PubsOldTown"
ASSETS = "/Game/City/Paradise/PubsOldTown"
THEME = "oldtown"
MAX_PUBS = 6
PER_BLOCK = 1

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"

# Existing materials only. Every path was checked against unreal/Content on this branch. A key with nothing
# loadable stops the run before anything is destroyed (RULES checklist item 8).
MATS = {
    "stone": [SF + "MI_SF_Stone"],
    "pale": [SF + "MI_SF_PaleStone"],
    "cream": [SF + "MI_SF_PaintCream", SF + "MI_SF_PaleStone"],
    "slate": ["/Game/Bay/PromenadeDetail/MI_Prom_HouseRoof_slate", "/Game/Materials/CEO/M_CEO_Slate"],
    "timber": [LX + "M_Lifex_WoodDark"],
    "bench_wood": [LX + "M_Lifex_BenchWood", LX + "M_Lifex_BrushedSteel"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel"],
    "brass": [SF + "MI_SF_BrassGold"],
    "glass": [SF + "MI_SF_Glass"],
    "pavers": [LX + "M_Lifex_PaverField"],
    "int_floor": [SF + "MI_SF_Paving", "/Game/City/RealBuildings/M_RB_PathGranite"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "fabric_grey": ["/Game/Floors89/V2/M_F89V2_FabricGrey"],
    "sofa_grey": ["/Game/Materials/Lobby/M_Lobby_SofaGrey"],
    "cream_cloth": [LX + "M_Lifex_UmbCream"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "soil": [LX + "M_Lifex_Soil"],
    "leaf_shrub": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a"],
    "leaf_vine": [LX + "MI_Lifex_Leaf_shrub_c"],
    "bark": [LX + "MI_Lifex_BarkDark"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "wire": [LX + "M_Lifex_Wire"],
    "lantern": ["/Game/City/RealBuildings/M_RB_Lantern"],
    "bottle": [SF + "MI_SF_Bottle"],
    "awning_green": [SF + "MI_SF_AwningGreen", LX + "M_Lifex_AwningTeal"],
    "awning_cream": [SF + "MI_SF_AwningCream"],
    "awning_red": [SF + "MI_SF_AwningRed"],
}

PUB_NAMES = [
    "The Marbeck Arms", "The Gilded Hart", "Ironbell Tavern", "The Velvet Stag",
    "Marlow & Thistle Inn", "The Stonebridge Arms", "The Copper Lantern", "Haverly's Rest",
    "The Brindle Bell", "Ashdown & Oak", "The Lantern Room", "Wexford & Pine Inn",
]
AWNINGS = ["awning_green", "awning_cream", "awning_red"]
_NAME_I = [0]


def next_name():
    i = _NAME_I[0]
    _NAME_I[0] += 1
    if i < len(PUB_NAMES):
        return PUB_NAMES[i]
    return "%s No. %d" % (PUB_NAMES[i % len(PUB_NAMES)], i // len(PUB_NAMES) + 1)


# ================================================================== shared kit
LOG = []
COUNT = {}
SKIPPED = []
PLACES = []
M = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()

CYL = "/Engine/BasicShapes/Cylinder"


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
    """Raw mesh data (the city_rooftops.py recipe): every triangle keeps how it should face."""

    def __init__(self):
        self.v, self.uv, self.t = [], [], []

    def _vert(self, p, uv=(0.0, 0.0)):
        self.v.append(tuple(float(c) for c in p))
        self.uv.append(uv)
        return len(self.v) - 1

    def quad(self, ps, face):
        i = [self._vert(p, u) for p, u in zip(ps, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)))]
        self.t += [(i[0], i[1], i[2], face), (i[0], i[2], i[3], face)]

    def tri(self, ps, face):
        i = [self._vert(p) for p in ps]
        self.t.append((i[0], i[1], i[2], face))
        return self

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
            if mode in ("out", "in") and (abs(pitch) > 1e-6 or abs(roll) > 1e-6):
                mode = "away" if mode == "out" else mode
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
        """A straight bar of w x h section from p0 to p1 (a strut, a rail, a leg)."""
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
        """A smooth round wall through prof [(z, r)] bottom to top; top/bottom caps on request."""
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

    def cyl(self, cx, cy, z0, z1, r, n=24, top=True, bottom=False):
        return self.lathe(cx, cy, [(z0, r), (z1, r)], n, top, bottom)

    def disc(self, cx, cy, z, r, n=24, up=1.0):
        c = self._vert((cx, cy, z))
        rim = [self._vert((cx + r * math.cos(2 * math.pi * j / n), cy + r * math.sin(2 * math.pi * j / n), z))
               for j in range(n)]
        for j in range(n):
            self.t.append((c, rim[j], rim[(j + 1) % n], ("dir", (0.0, 0.0, up))))
        return self

    def ring_bars(self, cx, cy, z, r, w, n=24):
        """A wire ring of n straight bars (a stool foot ring)."""
        for j in range(n):
            a0, a1 = 2 * math.pi * j / n, 2 * math.pi * (j + 1.04) / n
            self.bar((cx + r * math.cos(a0), cy + r * math.sin(a0), z),
                     (cx + r * math.cos(a1), cy + r * math.sin(a1), z), w)
        return self


def _spheroid(md, cx, cy, cz, rx, rz, n=14, steps=6):
    """A squashed sphere (a shrub blob, a cushion mass) round a vertical axis, closed top and bottom."""
    prof = []
    for i in range(steps + 1):
        t = -1.0 + 2.0 * i / steps
        prof.append((cz + rz * t, max(0.8, rx * math.sqrt(max(0.0, 1.0 - t * t)))))
    return md.lathe(cx, cy, prof, n, top=True, bottom=True)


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


MESHES = {}            # key -> (static mesh asset, material key)


def mesh_asset(key, md, mk):
    """The static mesh asset ASSETS/SM_Ppotx_<key> from an MD (one material slot)."""
    name = "SM_Ppotx_" + key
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


def _box(md, x0, x1, y0, y1, z0, z1, e=1.5):
    return md.box(x0, x1, y0, y1, z0, z1, e)


def _olive_crown_md(variant):
    md = MD()
    blobs = ([(0, 0, 318, 88, 56), (58, 26, 288, 56, 40), (-52, -22, 292, 60, 42), (16, -56, 278, 52, 38),
              (-28, 52, 284, 54, 40), (72, -38, 302, 34, 26), (-70, 30, 306, 32, 24), (34, 66, 298, 30, 22)]
             if variant == 0 else
             [(6, -8, 312, 82, 52), (-56, 30, 290, 58, 42), (48, -34, 284, 54, 38), (-18, -52, 276, 50, 36),
              (34, 48, 280, 52, 38), (-66, -30, 304, 30, 22), (60, 40, 308, 28, 22), (-20, 68, 296, 30, 22)])
    for (x, y, z, rx, rz) in blobs:
        _spheroid(md, x, y, z, rx, rz)
    return md


def _gable(md, y_out, y_in):
    """One gable triangle at a pub end wall: outer face at y_out, inner face at y_in, base z 356 under the
    side wall top, apex at the ridge height the roof slabs meet at."""
    sgn = 1.0 if y_out > 0 else -1.0
    for yy, ref in ((y_out, (0.0, y_out - 10.0 * sgn, 400.0)), (y_in, (0.0, y_in + 10.0 * sgn, 400.0))):
        md.tri([(-450.0, yy, 366.0), (450.0, yy, 366.0), (0.0, yy, 538.0)], ("away", ref))
    return md


def build_meshes():
    """Every pub mesh, built once (SM_Ppotx_*). Pub-frame meshes are in the building's own frame: origin at
    the building centre on the deck top, +x toward the front door, +y left, z up. Furniture meshes face +x
    with their base at z 0."""
    # --- deck: structural slab, 1 m flags and a stone skirt strip (stacked like hang_oldtown's deck)
    t = MD()
    t.box(-50, 50, -50, 50, -12, -2, 0.8)
    mesh_asset("deck_base", t, "stone")
    t = MD()
    t.box(-48, 48, -48, 48, -3, 0, 0.8)
    mesh_asset("flag", t, "pavers")
    t = MD()
    t.box(-5, 5, -50, 50, -50, 17, 1.0)
    mesh_asset("skirt", t, "stone")
    # --- the pub shell, in the pub frame
    t = MD()
    _box(t, -450, -420, -650, 650, -4, 372, 2)                      # back wall (top meets the roof underside)
    _box(t, -420, 450, 620, 650, -4, 372, 2)                        # side walls (butt into the back wall)
    _box(t, -420, 450, -650, -620, -4, 372, 2)
    _box(t, 420, 450, -650, 650, -4, 95, 2)                         # front sill, full width
    _box(t, 420, 450, -650, 650, 265, 372, 2)                       # front header, full width
    for y0, y1 in ((-650, -520), (-260, -170), (170, 260), (520, 650)):   # front piers between the openings
        _box(t, 420, 450, y0, y1, 95, 265, 2)
    mesh_asset("walls_cream", t, "cream")
    t = MD()
    _gable(t, 650.0, 620.0)
    _gable(t, -650.0, -620.0)
    mesh_asset("gables_cream", t, "cream")
    t = MD()
    t.prism((525, 0, 348), (0, 0, 545), (0, 700, 0), (1.4, 0, 3.7))       # front roof slope, eave overhang
    t.prism((-525, 0, 348), (0, 0, 545), (0, 700, 0), (-1.4, 0, 3.7))     # back roof slope
    t.prism((0, -700, 549), (0, 700, 549), (9, 0, 0), (0, 0, 5))          # ridge cap
    mesh_asset("roof_slate", t, "slate")
    t = MD()
    for py in (-650, -192, 170, 628):                                     # front timber posts (door posts at +-170)
        _box(t, 448, 472, py, py + 22, -2, 372, 1.5)
    _box(t, 450, 472, -650, 650, 318, 342, 1.5)                           # header beam (the sign sits on its face)
    for sy in (-1.0, 1.0):                                                # side studs and rails, proud of the walls
        yo = sy * 650
        _box(t, -450, 450, min(yo, yo + sy * 18), max(yo, yo + sy * 18), 296, 322, 1.2)
        for sx in (-320, -60, 200):
            _box(t, sx, sx + 20, min(yo, yo + sy * 18), max(yo, yo + sy * 18), -2, 322, 1.2)
    for bx in (-320, -60, 200):                                           # back studs
        _box(t, -468, -450, bx, bx + 20, -2, 322, 1.2)
    mesh_asset("timber_trim", t, "timber")
    t = MD()
    _box(t, 432, 438, -520, -260, 95, 265, 0.4)                           # front window glass, recessed in the wall
    _box(t, 432, 438, 260, 520, 95, 265, 0.4)
    mesh_asset("front_glass", t, "glass")
    t = MD()
    for yc in (-390, 390):                                                # window frames on the outer face: perimeter + cross
        _box(t, 446, 455, yc - 138, yc - 124, 88, 272, 0.8)
        _box(t, 446, 455, yc + 124, yc + 138, 88, 272, 0.8)
        _box(t, 446, 455, yc - 138, yc + 138, 258, 272, 0.8)
        _box(t, 446, 455, yc - 138, yc + 138, 88, 102, 0.8)
        _box(t, 446, 455, yc - 5, yc + 5, 95, 265, 0.6)
        _box(t, 446, 455, yc - 138, yc + 138, 174, 184, 0.6)
    _box(t, 446, 455, -182, -168, 0, 268, 0.8)                            # door frame
    _box(t, 446, 455, 168, 182, 0, 268, 0.8)
    _box(t, 446, 455, -182, 182, 254, 268, 0.8)
    mesh_asset("front_mullions", t, "dark_metal")
    t = MD()
    _box(t, 430, 436, -170, -8, 118, 252, 0.4)                            # glazed door leaves (closed)
    _box(t, 430, 436, 8, 170, 118, 252, 0.4)
    mesh_asset("door_glass", t, "glass")
    t = MD()
    _box(t, 428, 440, -170, 170, -2, 16, 1.0)                             # door bottom rail and kicked panels
    _box(t, 428, 440, -170, 170, 104, 118, 1.0)
    _box(t, 428, 440, -10, 10, 104, 254, 1.0)                             # centre meeting stile between the glass leaves
    _box(t, 428, 440, -170, -8, 16, 104, 1.0)
    _box(t, 428, 440, 8, 170, 16, 104, 1.0)
    mesh_asset("door_timber", t, "timber")
    t = MD()
    _box(t, 425, 435, -22, -12, 96, 128, 0.8)                             # brass pull handles at the meeting stiles
    _box(t, 425, 435, 12, 22, 96, 128, 0.8)
    mesh_asset("door_brass", t, "brass")
    for key, mk in (("awning_green", "awning_green"), ("awning_cream", "awning_cream"),
                    ("awning_red", "awning_red")):
        t = MD()
        for yc in (-390, 390):
            t.prism((448, yc, 262), (642, yc, 226), (0, 152, 0), (0.4, 0, 2.5))
            _box(t, 634, 642, yc - 152, yc + 152, 208, 228, 0.8)          # front valance bar
        mesh_asset(key, t, mk)
    t = MD()
    t.box(-450, 450, -620, 620, -4, 0, 0.8)
    mesh_asset("int_floor", t, "int_floor")
    # --- the long bar and back-bar, in the pub frame (along the back wall, guest side toward +x)
    t = MD()
    _box(t, -334, -259, -450, 450, 8, 100, 1.5)                           # timber counter body (60 cm work aisle behind it)
    y = -380
    while y <= 380:
        _box(t, -259, -250, y - 4, y + 4, 18, 92, 0.8)                    # panel battens on the guest face
        y += 95.0
    mesh_asset("counter_timber", t, "timber")
    t = MD()
    _box(t, -349, -244, -466, 466, 100, 109, 1.5)
    mesh_asset("counter_top", t, "pale")
    t = MD()
    _box(t, -336, -261, -450, 450, 0, 10, 0.8)                            # dark plinth
    mesh_asset("counter_dark", t, "dark_metal")
    t = MD()
    t.bar((-205, -420, 26), (-205, 420, 26), 3.5)                         # brass foot rail on the guest side
    for yy in (-300, 0, 300):
        t.bar((-259, yy, 26), (-205, yy, 26), 2.5)
    mesh_asset("counter_brass", t, "brass")
    t = MD()
    for sy in (-1.0, 1.0):
        yy = sy * 425
        _box(t, -420, -396, yy - 7, yy + 7, 0, 238, 1.2)
    _box(t, -422, -418, -450, 450, 30, 238, 0.8)                          # dark back panel against the wall
    _box(t, -424, -392, -458, 458, 232, 244, 1.5)                         # cornice
    mesh_asset("backbar_dark", t, "dark_metal")
    t = MD()
    for z in (66, 112, 158):
        _box(t, -420, -394, -418, 418, z, z + 5, 0.8)
    mesh_asset("backbar_shelf", t, "pale")
    t = MD()
    t.box(-5, 5, -400, 400, -3, 3, 0.4)
    mesh_asset("backbar_glow", t, "bulb_warm")
    # dart oche line on the floor in front of the dartboards (pub frame)
    t = MD()
    t.box(-170, 170, 452, 474, 0, 1.5, 0.4)
    mesh_asset("dart_oche", t, "pale")
    # --- name sign: black board with a brass bottom edge (centred on its origin), hung on the header beam
    t = MD()
    t.box(-4, 4, -400, 400, -34, 34, 2)
    mesh_asset("sign_board", t, "black")
    t = MD()
    t.box(-4.6, 4.6, -400, 400, -34, -24, 1.0)
    mesh_asset("sign_brass", t, "brass")
    # --- wall lanterns flanking the door and pendants over the bar (origin at the rod top / wall bracket)
    t = MD()
    _box(t, 13, 19, -3, 3, -30, 0, 0.6)
    _box(t, -1, 33, -17, 17, -40, -30, 1.0)
    t.bar((0, 0, 0), (16, 0, -3), 3.0)
    mesh_asset("wall_lantern_dark", t, "dark_metal")
    t = MD()
    t.box(4, 28, -12, 12, -66, -40, 1.5)
    mesh_asset("wall_lantern_glass", t, "lantern")
    t = MD()
    t.cyl(0, 0, -188, 0, 1.5, 10, top=True, bottom=True)
    t.lathe(0, 0, [(-212, 21), (-200, 17), (-190, 4)], 16, top=True, bottom=False)
    mesh_asset("pendant_dark", t, "dark_metal")
    t = MD()
    t.box(-13, 13, -13, 13, -240, -208, 1.5)
    mesh_asset("pendant_glass", t, "lantern")
    # --- bar stool (faces +x, low back at -x), placed scaled up so its seat meets the 109 cm counter
    t = MD()
    t.lathe(0, 0, [(44, 20), (54, 21), (60, 17)], 20, top=True, bottom=True)
    mesh_asset("stool_seat", t, "fabric_grey")
    t = MD()
    for sx, sy in ((-14, -14), (-14, 14), (14, -14), (14, 14)):
        t.bar((sx * 19 / 14.0, sy * 19 / 14.0, 0), (sx, sy, 47), 3.0)
    t.ring_bars(0, 0, 20, 18, 2.0, 20)
    for sy in (-14.0, 14.0):
        t.bar((-16, sy, 44), (-20, sy * 13 / 14.0, 92), 2.8)
    _box(t, -23, -19, -16, 16, 82, 94, 1.5)
    mesh_asset("stool_frame", t, "dark_metal")
    # --- snug bench (faces +x): timber high back and wings, fabric seat and back pads
    t = MD()
    _box(t, -40, 40, -105, 105, 16, 40, 2)
    _box(t, -48, -34, -105, 105, 16, 138, 2)
    _box(t, -52, -30, -108, 108, 126, 144, 3)
    _box(t, -46, 10, -105, -93, 38, 118, 2)
    _box(t, -46, 10, 93, 105, 38, 118, 2)
    _box(t, -38, 38, -100, 100, 0, 16, 1.0)
    mesh_asset("snug_body", t, "timber")
    t = MD()
    _box(t, -36, 38, -102, 102, 38, 50, 3)
    _box(t, -34, -22, -100, 100, 50, 116, 3)
    mesh_asset("snug_cush", t, "sofa_grey")
    # snug table: pale stone top on two dark panel legs (long axis x)
    t = MD()
    _box(t, -78, 78, -36, 36, 70, 76, 2)
    mesh_asset("snug_top", t, "table_top")
    t = MD()
    _box(t, -70, -60, -30, 30, 0, 70, 1.2)
    _box(t, 60, 70, -30, 30, 0, 70, 1.2)
    mesh_asset("snug_legs", t, "dark_metal")
    # --- round dining table and bistro chair (faces +x)
    t = MD()
    t.lathe(0, 0, [(62, 44), (68, 57), (73, 58)], 28, top=True, bottom=True)
    mesh_asset("dining_top", t, "table_top")
    t = MD()
    t.lathe(0, 0, [(0, 30), (5, 30), (10, 12), (58, 9), (64, 20)], 20, top=True, bottom=True)
    mesh_asset("dining_base", t, "dark_metal")
    t = MD()
    _box(t, -22, 22, -21, 21, 44, 48, 1.5)
    for sx, sy in ((-19, -17), (-19, 17), (19, -17), (19, 17)):
        top = (-21, sy * 16 / 17.0, 88) if sx < 0 else (17, sy * 16 / 17.0, 46)
        t.bar((sx, sy, 0), top, 3.0)
    _box(t, -24, -21, -19, 19, 66, 75, 1.0)
    _box(t, -24, -21, -19, 19, 80, 89, 1.0)
    mesh_asset("chair_frame", t, "dark_metal")
    t = MD()
    _box(t, -19, 19, -18, 18, 47, 52, 2)
    mesh_asset("chair_pad", t, "fabric_grey")
    # --- sidewalk bench (faces +x): timber slats on dark iron ends
    t = MD()
    for x0, x1 in ((-21, -7), (-4, 10), (13, 27)):
        _box(t, x0, x1, -100, 100, 44, 47, 1.2)
    _box(t, -28, -24, -100, 100, 62, 74, 1.2)
    _box(t, -30, -26, -100, 100, 82, 94, 1.2)
    mesh_asset("bench_slats", t, "bench_wood")
    t = MD()
    for sy in (-100, 92):
        _box(t, 14, 20, sy, sy + 8, 0, 46, 1.2)
        _box(t, -26, -18, sy, sy + 8, 0, 96, 1.5)
        _box(t, -26, 20, sy, sy + 8, 68, 73, 1.0)
    mesh_asset("bench_iron", t, "dark_metal")
    # --- barrels: bulged timber stave body with three dark bands
    t = MD()
    t.lathe(0, 0, [(0, 25), (30, 31), (70, 34), (110, 31), (138, 25)], 20, top=True, bottom=True)
    mesh_asset("barrel_body", t, "timber")
    t = MD()
    for z, r in ((16, 29.5), (69, 34.5), (120, 29.5)):
        t.lathe(0, 0, [(z, r), (z + 7, r)], 20, top=False, bottom=False)
    mesh_asset("barrel_bands", t, "dark_metal")
    # --- dartboard (faces -y): timber surround, dark board, cream ring, dark inner, red bull
    t = MD()
    _box(t, -56, 56, 0, 14, -56, 56, 2)
    mesh_asset("dart_surround", t, "timber")

    def _disc_facing(r, yoff):
        d = MD()
        d.disc(0, 0, 0, r, 28, up=1.0)
        out = MD()
        out.add(d, (0, yoff, 0), roll=90.0)
        return out
    mesh_asset("dart_dark", _disc_facing(25, -2), "black")
    mesh_asset("dart_cream", _disc_facing(18.5, -4), "pale")
    mesh_asset("dart_inner", _disc_facing(12, -6), "dark_metal")
    mesh_asset("dart_red", _disc_facing(5.5, -8), "awning_red")
    # --- planters: square with shrub and flowers, long with a shrub row, olive tree
    t = MD()
    t.box(-45, 45, -45, 45, 0, 52, 2)
    t.box(-50, 50, -50, 50, 50, 60, 2)
    mesh_asset("planter_sq_stone", t, "planter")
    t = MD()
    t.box(-40, 40, -40, 40, 52, 57, 1)
    mesh_asset("planter_sq_soil", t, "soil")
    t = MD()
    _spheroid(t, 0, 0, 84, 34, 30)
    _spheroid(t, 18, 14, 74, 24, 22)
    _spheroid(t, -18, -14, 74, 24, 22)
    _spheroid(t, 12, -20, 86, 18, 16, n=10, steps=4)
    _spheroid(t, -14, 22, 88, 16, 14, n=10, steps=4)
    mesh_asset("planter_sq_shrub", t, "leaf_shrub")
    for key, mk, offs in (("flower_w", "flower_white", [(24, 20, 104), (-20, 14, 108), (6, -26, 106)]),
                          ("flower_r", "flower_red", [(-24, -16, 102), (20, -14, 108), (-6, 26, 104)])):
        t = MD()
        for (x, y, z) in offs:
            _spheroid(t, x, y, z, 8, 7, n=10, steps=4)
        mesh_asset(key, t, mk)
    t = MD()
    t.box(-35, 35, -120, 120, 0, 48, 2)
    t.box(-40, 40, -126, 126, 46, 56, 2)
    mesh_asset("planter_long_stone", t, "planter")
    t = MD()
    t.box(-30, 30, -114, 114, 48, 53, 1)
    mesh_asset("planter_long_soil", t, "soil")
    t = MD()
    for yy in (-80, -28, 28, 80):
        _spheroid(t, 0, yy, 78, 30, 26)
    for yy in (-54, 0, 54):
        _spheroid(t, 6, yy, 94, 20, 16, n=12, steps=4)
    mesh_asset("planter_long_shrub", t, "leaf_shrub")
    t = MD()
    t.box(-55, 55, -55, 55, 0, 58, 2)
    t.box(-60, 60, -60, 60, 56, 66, 2)
    mesh_asset("olive_planter_stone", t, "planter")
    t = MD()
    t.box(-49, 49, -49, 49, 58, 63, 1)
    mesh_asset("olive_planter_soil", t, "soil")
    t = MD()
    t.lathe(0, 0, [(56, 15), (95, 11), (150, 8), (215, 6)], 16, top=True, bottom=True)
    t.bar((0, 0, 200), (55, 20, 265), 7)
    t.bar((0, 0, 205), (-45, -25, 258), 6)
    t.bar((0, 0, 210), (10, -55, 272), 6)
    t.bar((0, 0, 208), (-20, 45, 282), 5)
    t.bar((40, 14, 250), (78, 34, 288), 3.5)
    t.bar((-34, -18, 245), (-66, -34, 278), 3.5)
    mesh_asset("olive_trunk", t, "bark")
    mesh_asset("olive_crown_a", _olive_crown_md(0), "leaf_shrub")
    mesh_asset("olive_crown_b", _olive_crown_md(1), "leaf_shrub")
    # --- festoon posts, bulbs and tabletop dressing
    t = MD()
    t.lathe(0, 0, [(0, 14), (5, 14), (9, 6), (408, 4.5), (416, 7)], 14, top=True, bottom=True)
    mesh_asset("festoon_post", t, "dark_metal")
    t = MD()
    t.lathe(0, 0, [(-17, 1), (-13, 3.8), (-6, 4.2), (0, 2.2)], 12, top=True, bottom=True)
    mesh_asset("bulb", t, "bulb_warm")
    t = MD()
    t.lathe(0, 0, [(0, 1.5), (6, 4.5), (12, 4.0), (16, 1.5)], 12, top=True, bottom=True)
    mesh_asset("finial_bulb", t, "bulb_warm")
    t = MD()
    t.cyl(0, 0, -4, 2, 1.7, 10, top=True, bottom=True)
    mesh_asset("bulb_holder", t, "dark_metal")
    t = MD()
    t.lathe(0, 0, [(0, 4.3), (15, 4.3), (19, 3.6), (26, 1.5), (29, 1.5), (31, 2.0)], 14, top=True, bottom=True)
    mesh_asset("bottle", t, "bottle")
    t = MD()
    t.lathe(0, 0, [(0, 5.2), (10, 5.2), (14, 4.4), (22, 3.0), (26, 2.4), (28, 1.4)], 14, top=True, bottom=True)
    mesh_asset("bottle2", t, "bottle")
    t = MD()
    t.lathe(0, 0, [(0, 3.6), (2, 3.6), (4, 1.2), (10, 1.2), (13, 2.2), (24, 4.8)], 14, top=True, bottom=True)
    mesh_asset("goblet", t, "glass")
    t = MD()
    t.lathe(0, 0, [(2, 10), (3, 14), (5, 14), (5, 11), (3.5, 11)], 20, top=True, bottom=True)
    mesh_asset("plate", t, "pale")
    t = MD()
    t.lathe(0, 0, [(0, 6), (3, 6), (5, 4)], 14, top=True, bottom=True)
    mesh_asset("candle_dish", t, "dark_metal")
    t = MD()
    t.lathe(0, 0, [(4, 3.6), (10, 3.2)], 12, top=True, bottom=True)
    mesh_asset("candle", t, "bulb_amber")
    log(f"meshes: {len(MESHES)} built in {ASSETS} (SM_Ppotx_*)")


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


NO_SHADOW = ("glow", "glass", "bulb", "lantern", "wire", "candle", "flower", "dart_")


class Batch:
    """Queues instances of the generated meshes plus festoon wires, text signs and point lights."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def mesh(self, key, x, y, z, yaw=0.0, sx=1.0, sy=1.0, sz=1.0):
        if key not in MESHES:
            raise KeyError(f"mesh key {key!r} was not built")
        sm, mk = MESHES[key]
        self.q.setdefault((key, sm, mk), []).append(xform(x, y, z, yaw, 0.0, 0.0, sx, sy, sz))

    def seg(self, label, mk, p0, p1, r):
        """A 1 cm festoon wire: a thin engine cylinder stretched between two world points."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1e-6 or r < 0.2:
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self.q.setdefault((label, CYL, mk), []).append(
            xform((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0,
                  yaw, pitch, 0.0, r / 50.0, r / 50.0, ln / 100.0))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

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
    """A small warm point light, no shadows."""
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
    """A local frame: lx forward (toward the pub front), ly left, z up from oz (the deck top)."""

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
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


# ------------------------------------------------------------------ small pieces (all in a Frame)
def put_all(f, keys, lx=0.0, ly=0.0, z=0.0, yaw=0.0, sx=1.0, sy=1.0, sz=1.0):
    for k in keys:
        f.mesh(k, lx, ly, z, yaw, sx, sy, sz)


def chair_set(f, lx, ly, yaw):
    cf = f.sub(lx, ly, yaw)
    put_all(cf, ("chair_frame", "chair_pad"))
    bump("bistro chairs")


def dining_set(f, lx, ly, yaw, rng):
    """A round dining table with a candle, a bottle and goblets, and three chairs facing it."""
    tf = f.sub(lx, ly, yaw)
    put_all(tf, ("dining_top", "dining_base"))
    put_all(tf, ("candle_dish", "candle"), 18, 12, 73)
    tf.mesh("bottle", -14, -18, 73, yaw=rng.uniform(0, 360))
    tf.mesh("goblet", 16, -20, 73)
    tf.mesh("goblet", -6, 22, 73)
    for a in (90.0, 210.0, 330.0):
        px, py = rel(0, 0, a, 40, 0)
        tf.mesh("plate", px, py, 73)
    for a in (90.0, 210.0, 330.0):
        aa = a + rng.uniform(-8, 8)
        cx, cy = rel(0, 0, aa, 82, 0)
        chair_set(tf, cx, cy, aa + 180.0)
    bump("dining tables")
    return tf


def stool_set(f, lx, ly, yaw, sz=1.3):
    sf = f.sub(lx, ly, yaw)
    put_all(sf, ("stool_seat", "stool_frame"), 0, 0, 0, sz=sz)
    bump("bar stools")


def snug_set(f, lx, ly, rng):
    """A snug booth against the left wall: bench facing into the room (+y in the pub frame), its stone
    table in front and one chair opposite."""
    bf = f.sub(lx, ly, 90.0)
    put_all(bf, ("snug_body", "snug_cush"))
    tf = f.sub(lx, ly + 95, 0.0)
    put_all(tf, ("snug_top", "snug_legs"))
    tf.mesh("bottle2", -20, 0, 76, yaw=rng.uniform(0, 360))
    tf.mesh("goblet", 24, -12, 76)
    chair_set(f, lx, ly + 185, -90.0)
    bump("snug booths")


def planter_set(f, lx, ly, yaw, kind, rng):
    pf = f.sub(lx, ly, yaw + rng.uniform(-8, 8))
    if kind == "square":
        put_all(pf, ("planter_sq_stone", "planter_sq_soil", "planter_sq_shrub", "flower_w", "flower_r"))
    elif kind == "long":
        put_all(pf, ("planter_long_stone", "planter_long_soil", "planter_long_shrub"))
    else:
        crown = "olive_crown_a" if rng.random() < 0.5 else "olive_crown_b"
        s = rng.uniform(0.92, 1.08)
        put_all(pf, ("olive_planter_stone", "olive_planter_soil"))
        put_all(pf, ("olive_trunk", crown), 0, 0, 0, sx=s, sy=s, sz=s)
    bump("planters")


def festoon_post_set(f, lx, ly):
    pf = f.sub(lx, ly, 0.0)
    put_all(pf, ("festoon_post",))
    pf.mesh("finial_bulb", 0, 0, 414)
    bump("festoon posts")
    return lx, ly, 420.0


def festoon(b, f, x0, y0, wz0, x1, y1, wz1, sag=60.0, step=240.0):
    """A sagging wire with warm bulbs between two local points of f at WORLD heights wz0/wz1. The span hangs
    inside a pub footprint already checked and claimed as a whole."""
    ln = math.hypot(x1 - x0, y1 - y0)
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                    wz0 + (wz1 - wz0) * t - sag * 4.0 * t * (1.0 - t)))
    wpts = [f.world(px, py) + (pz,) for px, py, pz in pts]
    for a, c in zip(wpts, wpts[1:]):
        b.seg("festoon_wire", "wire", a, c, 0.5)
    yaw = math.degrees(math.atan2(wpts[-1][1] - wpts[0][1], wpts[-1][0] - wpts[0][0]))
    for p in wpts[1:-1]:
        b.mesh("bulb_holder", p[0], p[1], p[2], yaw)
        b.mesh("bulb", p[0], p[1], p[2] - 2, yaw)
    bump("festoon spans")


def deck_set(f):
    """The pub terrace deck (top at f's z 0): a structural slab under the whole checked footprint, 1 m stone
    flags on the terrace strip, and a stone skirt round the edge closing the gap to lower ground. The
    interior stone floor is a pub-frame mesh placed separately."""
    f.mesh("deck_base", 200, 0, 0, sx=13.0, sy=13.0)
    for fx in (500, 600, 700, 800):
        for fy in range(-600, 601, 100):
            f.mesh("flag", fx, fy)
    f.mesh("skirt", 846, 0, -24, sy=13.0)
    f.mesh("skirt", -446, 0, -24, sy=13.0)
    f.mesh("skirt", 200, 646, -24, yaw=90.0, sy=13.0)
    f.mesh("skirt", 200, -646, -24, yaw=90.0, sy=13.0)
    bump("decks")


# ------------------------------------------------------------------ the pub
def pub_build(f, name, awning_key, rng):
    """One old-world pub in frame f (origin at the building centre, +x out of the front door)."""
    deck_set(f)
    put_all(f, ("walls_cream", "gables_cream", "roof_slate", "timber_trim", "front_glass",
                "front_mullions", "door_glass", "door_timber", "door_brass", awning_key, "int_floor"))
    # lit name board on the header beam, lettering just proud of its front face
    put_all(f, ("sign_board", "sign_brass"), 476, 0, 310)
    f.text("pub_name", name, 486, 0, 310, 32, (255, 224, 182))
    # the long bar: counter, brass foot rail, stools, bottles and goblets on top
    put_all(f, ("counter_timber", "counter_top", "counter_dark", "counter_brass"))
    for i in range(6):
        sy = -375 + i * 150
        stool_set(f, -192, sy, 180.0 + rng.uniform(-6, 6))
    put_all(f, ("bottle",), -300, -150, 109, yaw=rng.uniform(0, 360))
    put_all(f, ("bottle2",), -300, 180, 109, yaw=rng.uniform(0, 360))
    f.mesh("goblet", -280, -60, 109)
    f.mesh("goblet", -280, 90, 109)
    # back-bar with bottles on its three shelves and a glow strip under the cornice
    put_all(f, ("backbar_dark", "backbar_shelf"))
    f.mesh("backbar_glow", -400, 0, 226)
    for shelf_top in (71, 117, 163):
        for i in range(9):
            by = -360 + i * 90 + rng.uniform(-10, 10)
            f.mesh("bottle2" if i % 3 == 1 else "bottle", -407, by, shelf_top, yaw=rng.uniform(0, 360))
    # pendant lanterns over the bar (rod tops meet the roof underside over the counter)
    for py in (-280, 0, 280):
        put_all(f, ("pendant_dark", "pendant_glass"), -296, py, 436)
    # two snug booths on the left wall
    snug_set(f, -120, -565, rng)
    snug_set(f, 210, -565, rng)
    # dartboards on the right wall, the oche line, and a high table with stools beside them
    put_all(f, ("dart_oche",))
    for dx in (-150, 150):
        df = f.sub(dx, 606, 0.0)
        put_all(df, ("dart_surround", "dart_dark", "dart_cream", "dart_inner", "dart_red"), 0, 0, 173)
    put_all(f, ("dining_top", "dining_base"), -20, 520, 0, sx=0.85, sy=0.85, sz=0.9)
    stool_set(f, -105, 520, 0.0, sz=1.15)
    stool_set(f, 65, 520, 180.0, sz=1.15)
    # two dining tables in the middle of the room
    dining_set(f, 60, -140, rng.uniform(0, 360), rng)
    dining_set(f, 40, 250, rng.uniform(0, 360), rng)
    # barrels inside flanking the door
    for by in (-540, 540):
        bf = f.sub(360, by, rng.uniform(0, 360))
        put_all(bf, ("barrel_body", "barrel_bands"))
    # wall lanterns flanking the door, outside
    for ly in (-235, 235):
        lf = f.sub(450, ly, 0.0, z=312)
        put_all(lf, ("wall_lantern_dark", "wall_lantern_glass"))
    # front terrace: sidewalk benches facing the street, a cafe table, planters, an olive, barrels by the door
    for by in (-260, 260):
        bf = f.sub(770, by, 0.0)
        put_all(bf, ("bench_slats", "bench_iron"))
        bump("sidewalk benches")
    dining_set(f, 640, 0, rng.uniform(0, 360), rng)
    planter_set(f, 640, -600, 90.0, "long", rng)
    planter_set(f, 640, 600, 90.0, "long", rng)
    planter_set(f, 520, -300, 0, "square", rng)
    planter_set(f, 520, 300, 0, "square", rng)
    planter_set(f, 660, -520, 0, "olive", rng)
    for by in (-215, 215):
        bf = f.sub(505, by, rng.uniform(0, 360))
        put_all(bf, ("barrel_body", "barrel_bands"))
    # festoon posts at the terrace front corners and sagging spans to the pub corners
    p_s = festoon_post_set(f, 820, -470)
    p_n = festoon_post_set(f, 820, 470)
    festoon(f.b, f, p_s[0], p_s[1], f.oz + p_s[2], p_n[0], p_n[1], f.oz + p_n[2], sag=85)
    festoon(f.b, f, p_s[0], p_s[1], f.oz + p_s[2], 468, -638, f.oz + 335, sag=55)
    festoon(f.b, f, p_n[0], p_n[1], f.oz + p_n[2], 468, 638, f.oz + 335, sag=55)
    f.light(-290, 0, 300, 260, 780)
    f.light(80, 0, 280, 300, 920)
    f.light(640, 0, 260, 220, 700)
    bump("pubs")


# ------------------------------------------------------------------ ground, lots
FOOT_H = 570.0       # ridge top over the deck


def block_inner(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def front_yaw(block):
    """The direction from the block centre toward the district centre (0 east, 90 north, 180 west, -90 south)."""
    cx, cy = block_inner(block)
    tx, ty = DP.DISTRICTS[THEME]["centre"]
    dx, dy = tx - cx, ty - cy
    if abs(dx) >= abs(dy):
        return 0.0 if dx > 0 else 180.0
    return 90.0 if dy > 0 else -90.0


def oldtown_uses(blocks, centre):
    """The same whole-block use split r2_oldtown.py makes (same seeds), so this script knows which block is open."""
    mix = DP.THEMES[THEME]
    n = len(blocks)
    exact = {k: v * n for k, v in mix.items() if v > 0}
    counts = {k: max(1, int(math.floor(x))) for k, x in exact.items()}
    while sum(counts.values()) > n:
        k = max((k for k in counts if counts[k] > 1), key=lambda k: counts[k] - exact[k])
        counts[k] -= 1
    while sum(counts.values()) < n:
        k = max(counts, key=lambda k: exact[k] - counts[k])
        counts[k] += 1
    uses = []
    for k in mix:
        uses += [k] * counts.get(k, 0)
    random.Random(OP.seed(THEME + "-uses")).shuffle(uses)
    out = dict(zip(sorted(blocks, key=OP.seed), uses))
    clock = min(blocks, key=lambda bl: math.hypot(block_inner(bl)[0] - centre[0], block_inner(bl)[1] - centre[1]))
    if out.get(clock) != "clock_tower":
        other = next(bl for bl in out if out[bl] == "clock_tower")
        out[clock], out[other] = out[other], out[clock]
    return out


def in_block(x0, x1, y0, y1, block, keep=40.0):
    bx0, bx1, by0, by1 = OP.block(block)
    return x0 >= bx0 + keep and x1 <= bx1 - keep and y0 >= by0 + keep and y1 <= by1 - keep


def try_pub(b, clear, wx, wy, yaw, block, what, rng, pub_index):
    """One pub at (wx, wy) turned yaw, when the ground across its footprint varies by no more than 55 cm, the
    footprint sits inside its block, and Clearance says it is clear up to the ridge. Returns True when placed.
    The pub frame is asymmetric (building centre origin, terrace in front), so the checked footprint is the
    local rectangle x -470..870, y -670..670, taken corner by corner."""
    zs = []
    for ox, oy in ((200.0, 0.0), (-320, -520), (720, -520), (720, 520), (-320, 520)):
        x, y = rel(wx, wy, yaw, ox, oy)
        z = clear.ground(x, y)
        if z is None:
            log(f"skip {what}: no ground")
            SKIPPED.append(what)
            return False
        zs.append(z)
    span = max(zs) - min(zs)
    if span > 55.0:
        log(f"skip {what}: ground varies {span:.0f} cm")
        SKIPPED.append(what)
        return False
    zt = max(zs)
    corners = [rel(wx, wy, yaw, ox, oy) for ox, oy in ((-470, -670), (870, -670), (870, 670), (-470, 670))]
    x0, x1 = min(c[0] for c in corners), max(c[0] for c in corners)
    y0, y1 = min(c[1] for c in corners), max(c[1] for c in corners)
    if not in_block(x0, x1, y0, y1, block):
        log(f"skip {what}: footprint leaves block {block}")
        SKIPPED.append(what)
        return False
    if not clear.is_clear(x0, x1, y0, y1, zt - 45.0, zt + 2.0 + FOOT_H, margin=50.0, what=what):
        SKIPPED.append(what)
        return False
    clear.claim(x0, x1, y0, y1, zt - 45.0, zt + 2.0 + FOOT_H)
    name = next_name()
    awning_key = AWNINGS[pub_index % len(AWNINGS)]
    local = Batch()
    try:
        pub_build(Frame(local, wx, wy, zt + 2.0, yaw), name, awning_key, rng)
    except Exception as e:  # noqa: BLE001
        log(f"FAILED building {what} ({name}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        SKIPPED.append(what)
        return False
    b.merge(local)
    PLACES.append(f"pub '{name}' ({awning_key}) on {block} at ({wx:.0f}, {wy:.0f}) yaw {yaw:.0f}")
    log(f"placed pub '{name}' on {block} at ({wx:.0f}, {wy:.0f}) yaw {yaw:.0f}, ground {min(zs):.0f}..{zt:.0f}")
    bump("places")
    return True


# ------------------------------------------------------------------ candidates
def ground_candidates(block, use):
    """Fixed candidate spots for one block, in the order they are tried: (x, y, yaw). Fronts face the
    district centre (or, on the square and clock tower rings, the square's middle)."""
    cx, cy = block_inner(block)
    fy = front_yaw(block)
    tx, ty = DP.DISTRICTS[THEME]["centre"]
    spots = []

    def ring(radius, angles):
        for a in angles:
            x, y = rel(cx, cy, a, radius, 0)
            spots.append((x, y, a + 180.0))

    def toward(x, y):
        spots.append((x, y, math.degrees(math.atan2(ty - y, tx - x))))

    if use == "square":
        ring(1950, (0, 90, 180, 270, 45, 135, 225, 315))
    elif use == "clock_tower":
        ring(2150, (45, 135, 225, 315, 0, 90, 180, 270))
    elif use in ("wine_bar_row", "bistro_court"):
        for lx, ly in ((0, 0), (1100, 1100), (-1100, -1100), (1100, -1100), (-1100, 1100)):
            x, y = rel(cx, cy, fy, lx, ly)
            toward(x, y)
    elif use == "park":
        for sx, sy in ((1500, 1500), (-1500, -1500), (1500, -1500), (-1500, 1500), (0, 0)):
            toward(cx + sx, cy + sy)
    else:
        toward(cx, cy)
        for sx, sy in ((1600, 1600), (-1600, -1600), (1600, -1600), (-1600, 1600)):
            toward(cx + sx, cy + sy)
    if use in ("wine_bar_row", "bistro_court", "boutique_hotel", "parking"):
        for u in (-1600, 1600):
            x, y = rel(cx, cy, fy, 3800, u)
            spots.append((x, y, fy))
    for sx, sy in ((-1700, 1700), (1700, -1700), (-1700, -1700), (1700, 1700)):
        toward(cx + sx, cy + sy)
    out = []
    for s in spots:
        if any(math.hypot(s[0] - o[0], s[1] - o[1]) < 150.0 for o in out):
            continue
        out.append(s)
    return out


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run with the old build intact
    build_meshes()
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    blocks = DP.theme_blocks(THEME)
    clear = CC.Clearance(own_prefix=P, log=log)
    uses = oldtown_uses(blocks, DP.DISTRICTS[THEME]["centre"])
    log("uses: " + ", ".join(f"{bl}={uses[bl]}" for bl in sorted(blocks, key=OP.seed)))

    batch = Batch()
    for block in sorted(blocks, key=OP.seed):
        if len(PLACES) >= MAX_PUBS:
            break
        rng = random.Random(OP.seed(block) + 960)
        n_here = 0
        for wx, wy, yaw in ground_candidates(block, uses[block]):
            if len(PLACES) >= MAX_PUBS or n_here >= PER_BLOCK:
                break
            if try_pub(batch, clear, wx, wy, yaw, block,
                       f"pub on {block} at ({wx:.0f}, {wy:.0f})", rng, len(PLACES)):
                n_here += 1

    batch.flush()
    log("places: " + ("; ".join(PLACES) if PLACES else "none - no clear spot in Old Town, district left as built"))
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())) or "nothing"))
    log("skipped spots: " + (", ".join(SKIPPED[:40]) or "none") + f" ({len(SKIPPED)} total)"
        f"; spots not clear: {clear.skipped}")


def write_log():
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-2000:]}")
try:
    write_log()
except Exception:  # noqa: BLE001
    pass
