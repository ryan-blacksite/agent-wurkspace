"""par_rooftop_greenhouses: rooftop greenhouse restaurants (job 757 of the office swarm).

SWARM.md job table, row 757, word for word:
"| 757 | `par_rooftop_greenhouses` | Rooftop greenhouse restaurants: glass greenhouses on the rooftops with dining tables among plants | `prghx_` | `City/Paradise/RooftopGreenhouses` |  | open |"

SWARM.md, "### Passes on 662-711 and paradise layer 6 (717-758, Dec 13)" (the section that governs this job),
word for word: "739-758 are add-only hangouts for every family, with the same rules as 697-716: own prefix and
folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where that finds
nothing, invented names, no people, no real brands, no browns on furniture, never Ryan's tower, clear of every
earlier job's pieces. ... Anything in the bay stays clear of every boat lane. Every RULES.md pass holds.
No final pass."

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of places to hang out
like clubs, bars, pubs, lounges rooftop views (like Athens!)..."

What it builds (label prefix prghx_, folder City/Paradise/RooftopGreenhouses, own meshes and materials in
/Game/City/Paradise/RooftopGreenhouses, glass from the storefronts kit, shrubs/palms from the exterior props):
- Roofs are found downtown the way hang_rooftops.py (job 265) does: a 6 m lattice of downward traces past
  World Partition HLOD stand-ins and hidden actors, keeping flat points on the real buildings' own "_rooftop"
  slab (hqk_/bldk_/entx_) and on generated downtown towers (towx_, one mesh per block, accepted only where the
  trace hits that tower's own actor), at least 15 m over street datum G, clustered by (host actor, height).
  Ryan's tower is outside the scanned grid and is a protected area to Clearance anyway, so it can never be chosen.
- A roof plane another job has already dressed is skipped whole: if any piece from the hangout layer (hrtx_),
  downtown amenities (amdtx_), sky pools (pskx_), skybridges (wsbx_), rooftop cinemas (prcx_), night lights
  (nl332x_), the observation deck (obsx_), pool clubs (pprcx_), rooftop yoga (pyogx_), rooftop hot tubs (prhtx_),
  rooftop tennis (prtnx_), rooftop tracks (prkx_), rooftop DJ decks (pdjx_), skybridge lounges (pgsbx_),
  sky lounges (pobsx_), sky observatories (psobx_), gallery rooftops (pglrx_), pool cinemas (prcpx_),
  sky-crane bars (pskcx_) or the rooftop gardens (prgx_) sits on that roof plane, the roof is dropped and logged.
  One restaurant per roof plane and per host building, restaurants at least 80 m apart, up to five.
  Largest traced roofs first.
- A restaurant spot (23x17 m or 20x15 m, either orientation) is searched centre-out inside the traced flat area
  and must pass all of: city_clear.Clearance over its footprint with a 4 m margin (for real buildings a literal
  is_clear(); for towx_ towers only the host tower's own whole-tower bounding box may block, the exception
  hang_rooftops.py and obs_deck.py make, because that box covers its own roof - every other actor, rtopx_ plant
  included, still blocks at the full margin); no dressed-roof piece within 4 m of the footprint; and a dense trace
  grid over the whole deck (plus a 2 m ring outside it on towx_ towers) landing on the host roof at the one
  height, so parapet tops, penthouses and slab edges reject the spot. The validated box is then claimed.
  Everything not validated is skipped and logged.
- Each restaurant, on a pale paver deck with a dark border and a glass balustrade round the edge: a glass
  greenhouse (white aluminium frame, segmented glass walls, pitched glass roof with rafters, gable glass, a
  glazed door, two planting benches inside carrying stone pots with shrubs); dining tables among plants (round
  stone tables with chairs, plates and an olive bowl, one shaded by an umbrella, planter boxes with shrubs
  between the tables, palms in the corners); a bar along the south edge (finned dark counter with a stone top,
  a stocked back-bar with lit bottles, stools, a lit invented-name sign on posts); festoon poles with
  sagging string-light wires and warm bulbs over the dining zone; two low warm point lights. Every restaurant
  has a greenhouse, dining tables among plants, and a bar. All meshes are generated here at run time (the
  city_rooftops.py / hang_rooftops.py raw-mesh machinery copied in, nothing imported across jobs), plus the
  project's real shrub and palm meshes; no engine primitives, no people, no real brands, no browns.
- Additions only. Destroys only its own prghx_ actors at the start (re-running is safe). Removes: nothing, hides
  nothing. Instanced: one actor per part across the whole job.

Run in the live editor (PC session only):
    py "Scripts/par_rooftop_greenhouses.py"
Log: par_rooftop_greenhouses.txt next to this script.
Model: Muse Spark 1.3
"""
import math
import os
import random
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

P = "prghx_"
FOLDER = "City/Paradise/RooftopGreenhouses"
ASSETS = "/Game/City/Paradise/RooftopGreenhouses"

# Existing project assets. Every path was checked under unreal/Content on this branch. The glass, shrub and
# palm are upgrades/comforts (the run goes on without the plants); a missing glass stops nothing either, the
# built dark glass below is used instead.
GLASS_EXISTING = "/Game/City/Storefronts/MI/MI_SF_Glass"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"
PALM = "/Game/Exterior/Props/SM_ext_palm"

# ------------------------------------------------------------------ constants
STEP = 600.0             # scan lattice (6 m)
ROOF_MIN = 1500.0        # a roof must be at least this far above street datum G (15 m)
FLAT_TOL = 60.0          # neighbours / support samples count as the same roof within this (cm)
FLAT_R = 320.0           # neighbour sampling radius for the flat test
FLAT_NEED = 6            # of the 8 neighbours
MARGIN = 400.0           # keep 4 m clear of rooftop plant, parapets, cores and hatches
CHECK_H = 450.0          # clearance height over the deck (sign top is deck + ~320)
MAX_HOUSES = 5
MAX_LIGHTS = 24          # two per restaurant
MIN_SEP = 8000.0         # restaurants at least 80 m apart
SEED = 75731

ROOF_SURFACE = re.compile(r"_rooftop(_\d+)?$")   # the real buildings' own roof slab (city_rooftops.py's rule)
REAL_PREFIXES = ("hqk_", "bldk_", "entx_")
# jobs that dress downtown roofs: a roof plane carrying any of their pieces is already dressed and is skipped whole
DRESSED_PREFIXES = ("hrtx_", "amdtx_", "pskx_", "wsbx_", "prcx_", "nl332x_", "obsx_", "pobx_", "pprcx_",
                    "pyogx_", "prhtx_", "prtnx_", "prkx_", "pdjx_", "pgsbx_", "pobsx_", "psobx_", "pglrx_",
                    "prcpx_", "pskcx_", "prgx_")
DressedBox = []          # filled in run(): [(box, label)] for those prefixes, from the Clearance scan

SIZES = [(2300.0, 1700.0), (2000.0, 1500.0)]   # deck (w along x, d along y)
NAMES = ["THE GLASSHOUSE TABLE", "VERDANT ROOF KITCHEN", "SOLSTICE GREENHOUSE", "THE FERN AND FORK",
         "AERIA SKY KITCHEN"]

GH_W, GH_D = 1300.0, 600.0   # greenhouse footprint (x by y)

L = []
placed = {}
LIGHTS = [0]


def log(msg):
    L.append(str(msg))
    print(str(msg))


def count(key, n=1):
    placed[key] = placed.get(key, 0) + n


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def local(x, y, yaw, lx, ly):
    r = math.radians(yaw)
    return x + math.cos(r) * lx - math.sin(r) * ly, y + math.sin(r) * lx + math.cos(r) * ly


# ------------------------------------------------------------------ materials
def make_mat(name, rgb, rough=0.5, metal=0.0, emit=None, two_sided=False):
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
    col = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    col.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 150)
    r.set_editor_property("r", float(rough))
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mt = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 250)
    mt.set_editor_property("r", float(metal))
    mel.connect_material_property(mt, "", MP.MP_METALLIC)
    try:
        m.set_editor_property("two_sided", bool(two_sided))
    except Exception as e:  # noqa: BLE001
        log(f"  note: {name}: two_sided not set ({e})")
    if emit:
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 350)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * emit, rgb[1] * emit, rgb[2] * emit, 1.0))
        mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


MAT = {}
MAT_OK = {}
NO_SHADOW_MATS = ("glass", "glow", "bottle_amber", "bottle_green", "bottle_clear")


def build_materials():
    specs = {
        "stone": ("M_Prghx_StonePale", (0.62, 0.61, 0.58), 0.65, 0.0, None),
        "stone_mid": ("M_Prghx_StoneMid", (0.47, 0.47, 0.46), 0.70, 0.0, None),
        "dark_stone": ("M_Prghx_DarkStone", (0.07, 0.07, 0.075), 0.35, 0.0, None),
        "white": ("M_Prghx_White", (0.80, 0.80, 0.79), 0.45, 0.0, None),
        "black_metal": ("M_Prghx_BlackMetal", (0.030, 0.030, 0.035), 0.40, 0.85, None),
        "steel": ("M_Prghx_Steel", (0.56, 0.56, 0.57), 0.32, 1.0, None),
        "fabric": ("M_Prghx_FabricLight", (0.62, 0.62, 0.60), 0.92, 0.0, None),
        "fabric_white": ("M_Prghx_FabricWhite", (0.82, 0.82, 0.80), 0.85, 0.0, None, True),
        "slate": ("M_Prghx_FabricSlate", (0.24, 0.27, 0.31), 0.90, 0.0, None),
        "soil": ("M_Prghx_Soil", (0.030, 0.030, 0.030), 0.95, 0.0, None),
        "glow": ("M_Prghx_GlowWarm", (1.00, 0.62, 0.28), 0.40, 0.0, 3.0, True),
        "bottle_amber": ("M_Prghx_BottleAmber", (0.35, 0.16, 0.03), 0.15, 0.0, 0.4),
        "bottle_green": ("M_Prghx_BottleGreen", (0.05, 0.20, 0.08), 0.15, 0.0, 0.4),
        "bottle_clear": ("M_Prghx_BottleClear", (0.50, 0.55, 0.55), 0.10, 0.0, 0.3),
    }
    for key, spec in specs.items():
        name, rgb, rough, metal, emit = spec[:5]
        ts = spec[5] if len(spec) > 5 else False
        MAT[key] = make_mat(name, rgb, rough, metal, emit, ts)
        MAT_OK[key] = True
    if unreal.EditorAssetLibrary.does_asset_exist(GLASS_EXISTING):
        MAT["glass"] = unreal.load_asset(GLASS_EXISTING)
        log(f"greenhouse/rail glass: existing {GLASS_EXISTING}")
    else:
        MAT["glass"] = make_mat("M_Prghx_Glass", (0.03, 0.045, 0.06), 0.03, 0.4)
        log("greenhouse/rail glass: own dark glass (storefront glass not found)")
    MAT_OK["glass"] = True
    MAT_OK["shrub"] = unreal.EditorAssetLibrary.does_asset_exist(SHRUB)
    MAT_OK["palm"] = unreal.EditorAssetLibrary.does_asset_exist(PALM)
    if not MAT_OK["shrub"]:
        log(f"{SHRUB} not found: planters get soil only")
    if not MAT_OK["palm"]:
        log(f"{PALM} not found: no corner palms")


# ------------------------------------------------------------------ generated meshes (no engine primitives)
# The raw-mesh machinery of city_rooftops.py / hang_rooftops.py, copied here (nothing is imported across jobs):
# every furniture piece is a real mesh built once from raw triangles, each carrying one material. Local frame:
# base at z 0, centred on x 0, y 0 unless a builder says otherwise.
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
    axis point) for the walls of round parts round a vertical axis, ("dir", vector) for flat faces."""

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
        i = [self._vert(p, u) for p, u in zip(ps, ((0.0, 0.0), (1.0, 0.0), (0.5, 1.0)))]
        self.t.append((i[0], i[1], i[2], face))
        return self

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
        """A box with every edge chamfered by e."""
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
        """A straight bar of w x h section from p0 to p1."""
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

    def tube(self, cx, cy, z0, z1, ro, ri, n=24):
        """A hollow round wall: outside, inside, top and bottom rims."""
        self.lathe(cx, cy, [(z0, ro), (z1, ro)], n, top=False)
        self.lathe(cx, cy, [(z0, ri), (z1, ri)], n, top=False, inner=True)
        for j in range(n):
            a0, a1 = 2 * math.pi * j / n, 2 * math.pi * (j + 1) / n
            c0, s0, c1, s1 = math.cos(a0), math.sin(a0), math.cos(a1), math.sin(a1)
            self.quad([(cx + ri * c0, cy + ri * s0, z1), (cx + ro * c0, cy + ro * s0, z1),
                       (cx + ro * c1, cy + ro * s1, z1), (cx + ri * c1, cy + ri * s1, z1)], ("dir", (0.0, 0.0, 1.0)))
            self.quad([(cx + ri * c0, cy + ri * s0, z0), (cx + ro * c0, cy + ro * s0, z0),
                       (cx + ro * c1, cy + ro * s1, z0), (cx + ri * c1, cy + ri * s1, z0)], ("dir", (0.0, 0.0, -1.0)))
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


MESH_TRIS = {}
MESHES = {}


def mesh_asset(name, md):
    """A static mesh asset ASSETS/name from an MD (city_rooftops.mesh_asset, with MD's facing rule)."""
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
    MESH_TRIS[name] = len(md.t)
    return sm


def mesh_of(key, md):
    """The cached SM_Prghx_<Key> asset for a part key."""
    name = "SM_Prghx_" + "".join(w.capitalize() for w in key.split("_"))
    if name not in MESHES:
        MESHES[name] = mesh_asset(name, md)
    return MESHES[name]


# ---- furniture meshes (local frame: base z 0, centred x/y)
def tilted_box(sx, sy, sz):
    """A box centred on the origin, size sx x sy x sz (pitched by the caller via MD.add)."""
    return MD().box(-sx / 2, sx / 2, -sy / 2, sy / 2, -sz / 2, sz / 2, min(2.0, sx / 4.0))


def m_dining_table():
    top = MD().cyl(0.0, 0.0, 72, 78, 58, 32)
    ped = MD().lathe(0.0, 0.0, [(0.0, 27.0), (5.0, 27.0), (8.0, 12.0), (62.0, 9.0), (70.0, 14.0)], 24, top=True)
    return [("dtable_top", top, "white"), ("dtable_ped", ped, "black_metal")]


def m_dining_chair():
    fabric = MD()
    fabric.box(-22, 22, -22, 22, 44, 50, 2.5)                       # seat
    fabric.add(tilted_box(8, 42, 50), (-25, 0, 72), pitch=-10.0)    # backrest
    steel = MD()
    for sx in (-18.0, 18.0):
        for sy in (-18.0, 18.0):
            steel.box(sx - 2, sx + 2, sy - 2, sy + 2, 0, 44, 0.4)
    return [("dchair_fabric", fabric, "slate"), ("dchair_steel", steel, "steel")]


def m_stool():
    metal = MD()
    metal.cyl(0.0, 0.0, 7, 76, 4.5, 16)                              # stem, base to seat underside
    metal.cyl(0.0, 0.0, 0, 7, 24, 24)                                 # base disc
    metal.tube(0.0, 0.0, 27, 31, 18, 15.5, 24)                         # footring
    for a in (0.0, 90.0, 180.0, 270.0):                               # spokes tying the ring to the stem
        r = math.radians(a)
        metal.bar((0.0, 0.0, 29.0), (16 * math.cos(r), 16 * math.sin(r), 29.0), 3.0)
    seat = MD().cyl(0.0, 0.0, 76, 84, 21, 24)
    back = MD()
    back.add(tilted_box(6, 40, 24), (-20, 0, 95), pitch=-8.0)         # low backrest on the -x side
    back.bar((-19.0, -14.0, 84.0), (-21.0, -12.0, 92.0), 3.0)         # its two supports from the seat edge
    back.bar((-19.0, 14.0, 84.0), (-21.0, 12.0, 92.0), 3.0)
    return [("stool_metal", metal, "black_metal"), ("stool_seat", seat, "fabric"), ("stool_back", back, "black_metal")]


def m_bar_counter(ln=700):
    """Bar counter, length along local x, front facing +y: dark-metal body, fins, footrail, stone top."""
    body = MD()
    body.box(-ln / 2, ln / 2, -35, 35, 8, 104, 2.0)
    body.box(-ln / 2 + 12, ln / 2 - 12, -28, 28, 0, 8, 0.8)          # kick recess
    fins = MD()
    x = -ln / 2 + 20
    while x <= ln / 2 - 20:                                          # vertical fins proud of the front (+y)
        fins.box(x - 3, x + 3, 35, 40, 10, 100, 0.6)
        x += 18.0
    fins.box(-ln / 2 + 10, ln / 2 - 10, 38, 44, 22, 27, 0.8)         # footrail
    top = MD().box(-ln / 2 - 6, ln / 2 + 6, -46, 46, 104, 111, 1.5)  # stone top, overhang both faces
    return [(f"bar_body{int(ln)}", body, "black_metal"), (f"bar_fins{int(ln)}", fins, "steel"),
            (f"bar_top{int(ln)}", top, "stone")]


def m_back_bar(ln=700):
    """Back-bar unit, length along local x, front facing +y: end panels, back panel, three shelves, warm strips."""
    frame = MD()
    for sx in (-1.0, 1.0):                                           # end panels
        frame.box(sx * (ln / 2 - 5) - 5, sx * (ln / 2 - 5) + 5, -20, 20, 0, 212, 1.5)
    frame.box(-ln / 2, ln / 2, -20, -16, 0, 212, 0.8)                # back panel
    frame.box(-ln / 2, ln / 2, -20, 20, 206, 214, 1.2)                # top
    shelves = MD()
    for z in (58, 108, 158):                                         # three bottle shelves
        shelves.box(-ln / 2 + 6, ln / 2 - 6, -15, 17, z, z + 4, 0.6)
    strip = MD().box(-ln / 2 + 10, ln / 2 - 10, 14, 17, 196, 199, 0.5)  # warm strip under the top
    return [(f"back_frame{int(ln)}", frame, "black_metal"), (f"back_shelf{int(ln)}", shelves, "dark_stone"),
            (f"back_strip{int(ln)}", strip, "glow")]


def m_bottle():
    prof = [(0.0, 4.2), (20.0, 4.2), (24.0, 3.4), (29.0, 1.5), (32.0, 1.3)]
    return [("bottle", MD().lathe(0.0, 0.0, prof, 12, top=True), None)]


def m_umbrella():
    base = MD().cyl(0.0, 0.0, 0, 10, 27, 24)
    pole = MD().cyl(0.0, 0.0, 8, 240, 3.2, 12)
    canopy = MD().lathe(0.0, 0.0, [(230.0, 176.0), (242.0, 122.0), (252.0, 62.0), (260.0, 10.0)], 12, top=True)
    canopy.cyl(0.0, 0.0, 258, 270, 2.2, 8)
    return [("umb_base", base, "dark_stone"), ("umb_pole", pole, "steel"), ("umb_canopy", canopy, "fabric_white")]


def m_planter_box(s=95):
    stone = MD().box(-s / 2, s / 2, -s / 2, s / 2, 0, 52, 2.0)
    cope = MD()
    cope.box(-s / 2 - 3, s / 2 + 3, -s / 2 - 3, -s / 2 + 3, 52, 58, 0.8)
    cope.box(-s / 2 - 3, s / 2 + 3, s / 2 - 3, s / 2 + 3, 52, 58, 0.8)
    cope.box(-s / 2 - 3, -s / 2 + 3, -s / 2 + 3, s / 2 - 3, 52, 58, 0.8)
    cope.box(s / 2 - 3, s / 2 + 3, -s / 2 + 3, s / 2 - 3, 52, 58, 0.8)
    soil = MD().box(-s / 2 + 5, s / 2 - 5, -s / 2 + 5, s / 2 - 5, 48, 54, 0.5)
    return [("pbox_stone", stone, "stone_mid"), ("pbox_cope", cope, "stone"), ("pbox_soil", soil, "soil")]


def m_sign_panel(ln=700):
    return [(f"sign{int(ln)}", MD().box(-ln / 2, ln / 2, -3, 3, -32, 64, 0.8), "dark_stone")]


def m_festoon_pole():
    return [("fpole", MD().cyl(0.0, 0.0, 0, 6, 16, 16).cyl(0.0, 0.0, 6, 312, 3.6, 12).cyl(0.0, 0.0, 306, 318, 6, 12),
             "black_metal")]


def m_bulb():
    bulb = MD().lathe(0.0, 0.0, [(0.0, 1.2), (3.0, 4.4), (7.0, 4.8), (11.0, 2.6), (13.0, 1.2)], 10, top=False)
    return [("bulb", bulb, "glow")]


def m_deck(w, d):
    """Pavers (110 cm module, 2 cm joints, 5 cm thick) and a dark border strip, for a w x d restaurant deck."""
    pave = MD()
    nx = max(1, int(round(w / 110.0)))
    ny = max(1, int(round(d / 110.0)))
    pw, pd = w / nx, d / ny
    for i in range(nx):
        for j in range(ny):
            x0, y0 = -w / 2 + i * pw, -d / 2 + j * pd
            pave.box(x0 + 1, x0 + pw - 1, y0 + 1, y0 + pd - 1, 0, 5, 0.4)
    border = MD()
    bw = 22.0
    border.box(-w / 2, w / 2, -d / 2, -d / 2 + bw, 0, 6, 0.5)
    border.box(-w / 2, w / 2, d / 2 - bw, d / 2, 0, 6, 0.5)
    border.box(-w / 2, -w / 2 + bw, -d / 2 + bw, d / 2 - bw, 0, 6, 0.5)
    border.box(w / 2 - bw, w / 2, -d / 2 + bw, d / 2 - bw, 0, 6, 0.5)
    return [(f"deck_pave{int(w)}x{int(d)}", pave, "stone"), (f"deck_bord{int(w)}x{int(d)}", border, "dark_stone")]


def m_rail(w, d):
    """Glass rail round a w x d deck, inset 12 cm from the deck edge: posts, glass panes, shoe and top rail.
    Built from z 0 (placed on the paver tops). Corner posts are placed once."""
    inset = 12.0
    hw, hd = w / 2 - inset, d / 2 - inset
    corners = [(-hw, -hd), (hw, -hd), (hw, hd), (-hw, hd)]
    sides = []
    for k in range(4):
        p0, p1 = corners[k], corners[(k + 1) % 4]
        ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        n = max(2, int(round(ln / 145.0)) + 1)
        pts = [(p0[0] + (p1[0] - p0[0]) * i / (n - 1), p0[1] + (p1[1] - p0[1]) * i / (n - 1)) for i in range(n - 1)]
        sides.append((p0, p1, pts))
    posts, shoe, top_rail = MD(), MD(), MD()
    glass = MD()
    placed_posts = set()
    for p0, p1, pts in sides:
        allpts = pts + [p1]
        for (x, y) in allpts:
            key = (round(x), round(y))
            if key not in placed_posts:
                posts.box(x - 3, x + 3, y - 3, y + 3, 0, 112, 0.6)
                placed_posts.add(key)
        for a, b in zip(allpts[:-1], allpts[1:]):
            # shoe + top rail + glass between consecutive posts (butt edge to edge, 1 cm gaps at the posts)
            horiz = abs(b[0] - a[0]) > abs(b[1] - a[1])
            if horiz:
                x0, x1 = min(a[0], b[0]) + 4, max(a[0], b[0]) - 4
                shoe.box(x0, x1, a[1] - 4, a[1] + 4, 0, 13, 0.5)
                top_rail.box(x0, x1, a[1] - 4.5, a[1] + 4.5, 106, 113, 0.8)
                glass.box(x0, x1, a[1] - 0.7, a[1] + 0.7, 13, 106, 0.3)
            else:
                y0, y1 = min(a[1], b[1]) + 4, max(a[1], b[1]) - 4
                shoe.box(a[0] - 4, a[0] + 4, y0, y1, 0, 13, 0.5)
                top_rail.box(a[0] - 4.5, a[0] + 4.5, y0, y1, 106, 113, 0.8)
                glass.box(a[0] - 0.7, a[0] + 0.7, y0, y1, 13, 106, 0.3)
    for (qx, qy) in corners:                                            # corner caps butt the rail segments edge to edge
        top_rail.box(qx - 4, qx + 4, qy - 4, qy + 4, 106, 113, 0.8)
    return [(f"rail_post{int(w)}x{int(d)}", posts, "black_metal"), (f"rail_glass{int(w)}x{int(d)}", glass, "glass"),
            (f"rail_shoe{int(w)}x{int(d)}", shoe, "black_metal"), (f"rail_top{int(w)}x{int(d)}", top_rail, "steel")]


def m_greenhouse(gw=GH_W, gd=GH_D):
    """Glass greenhouse gw (x) by gd (y): white aluminium curb, corner posts and wall mullions, eave and ridge
    beams, a pitched glass roof with rafters and a ridge cap, gutters and downspouts, a glazed door in the
    south wall with its posts, header and pull handle, and two planting benches inside carrying solid stone
    pots with soil discs (the shrubs stand on the soil discs, placed by the caller). Eaves at 210, ridge at
    318 along x. Placed with its base on the deck pavers."""
    hx, hy = gw / 2, gd / 2
    frame = MD()
    # curb, perimeter strips butted at the corners (the long strips stop at the end strips)
    frame.box(-hx + 8, hx - 8, -hy, -hy + 8, 0, 18, 0.8)
    frame.box(-hx + 8, hx - 8, hy - 8, hy, 0, 18, 0.8)
    frame.box(-hx, -hx + 8, -hy, hy, 0, 18, 0.8)
    frame.box(hx - 8, hx, -hy, hy, 0, 18, 0.8)
    for sx in (-1.0, 1.0):                                          # corner posts
        for sy in (-1.0, 1.0):
            frame.box(sx * (hx - 4) - 4, sx * (hx - 4) + 4, sy * (hy - 4) - 4, sy * (hy - 4) + 4, 18, 210, 0.8)
    for mx in (-520.0, -325.0, -130.0, 130.0, 325.0, 520.0):        # north wall mullions
        frame.box(mx - 3, mx + 3, hy - 6, hy, 18, 210, 0.5)
    for mx in (-520.0, -325.0, -130.0, 130.0, 325.0, 520.0):        # south wall mullions
        frame.box(mx - 3, mx + 3, -hy, -hy + 6, 18, 210, 0.5)
    frame.box(-hx, -hx + 6, -3, 3, 18, 210, 0.5)                    # west end-wall mullion
    frame.box(hx - 6, hx, -3, 3, 18, 210, 0.5)                      # east end-wall mullion
    for sy in (-1.0, 1.0):                                          # eave beams
        frame.box(-hx, hx, sy * hy - 4, sy * hy + 4, 210, 218, 0.8)
    frame.box(-hx, hx, -4, 4, 310, 318, 0.8)                        # ridge beam
    frame.box(-hx, hx, -8, 8, 318, 324, 0.5)                        # ridge cap over the glass
    for sy in (-1.0, 1.0):                                          # gutters and downspouts at the eaves
        frame.box(-hx, hx, sy * (hy + 6) - 3, sy * (hy + 6) + 3, 202, 208, 0.4)
        for sx in (-1.0, 1.0):
            frame.box(sx * (hx - 4) - 2, sx * (hx - 4) + 2, sy * (hy + 6) - 2, sy * (hy + 6) + 2, 18, 202, 0.4)
    for rx in (-520.0, -325.0, -130.0, 0.0, 130.0, 325.0, 520.0):   # rafters up both slopes
        frame.bar((rx, -hy + 2.0, 212.0), (rx, 0.0, 316.0), 5.0)
        frame.bar((rx, hy - 2.0, 212.0), (rx, 0.0, 316.0), 5.0)
    # door in the south wall: posts at x +-48, header above the glazed door, a pull handle proud of the face
    for dx in (-48.0, 48.0):
        frame.box(dx - 3, dx + 3, -hy, -hy + 6, 18, 210, 0.5)
    frame.box(-42, 42, -hy, -hy + 6, 196, 210, 0.5)
    frame.bar((36.0, -hy - 4.0, 92.0), (36.0, -hy - 4.0, 128.0), 2.5)
    glass = MD()
    for (x0, x1) in [(-hx + 8, -523.0), (-517.0, -328.0), (-322.0, -133.0), (-127.0, -51.0),
                     (51.0, 127.0), (133.0, 322.0), (328.0, 517.0), (523.0, hx - 8)]:
        glass.box(x0, x1, -hy + 0.6, -hy + 1.8, 18, 196, 0.3)        # south panes (door opening left clear)
    glass.box(-42, 42, -hy + 1.4, -hy + 2.6, 24, 196, 0.3)          # the glazed door itself, set in the frame
    frame.box(-42, 42, -hy, -hy + 6, 18, 24, 0.5)                   # door bottom rail
    frame.box(-42, 42, -hy, -hy + 6, 96, 102, 0.5)                  # door mid rail
    for (x0, x1) in [(-hx + 8, -523.0), (-517.0, -328.0), (-322.0, -133.0), (-127.0, 127.0),
                     (133.0, 322.0), (328.0, 517.0), (523.0, hx - 8)]:
        glass.box(x0, x1, hy - 1.8, hy - 0.6, 18, 210, 0.3)         # north panes
    for sx in (-1.0, 1.0):                                          # east/west end panes
        xa, xb = (hx - 5.2, hx - 4.0) if sx > 0 else (-hx + 4.0, -hx + 5.2)
        glass.box(xa, xb, -hy + 8, -3, 18, 210, 0.3)
        glass.box(xa, xb, 3, hy - 8, 18, 210, 0.3)
    slope = math.degrees(math.atan2(106.0, hy))                     # ~10 degrees
    panel = tilted_box(gw - 8.0, math.hypot(hy, 106.0) + 4.0, 1.2)
    glass.add(panel, (0.0, -hy / 2.0, 265.0), roll=slope)           # south roof pane, eave to ridge
    glass.add(panel, (0.0, hy / 2.0, 265.0), roll=-slope)          # north roof pane
    for sx in (-1.0, 1.0):                                          # gable glass triangles, inset inside the end frames
        gx = sx * (hx - 2.0)
        pts = [(gx, -hy + 4.0, 214.0), (gx, hy - 4.0, 214.0), (gx, 0.0, 312.0)]
        glass.tri(pts, ("away", (0.0, 0.0, 140.0)))
        glass.tri([(p[0] - sx * 0.2, p[1], p[2]) for p in pts], ("dir", (-sx, 0.0, 0.0)))
    bench = MD()
    for by in (180.0, -180.0):                                      # planting benches inside, the south one split
        runs = [(-450.0, 450.0)] if by > 0 else [(-450.0, -80.0), (80.0, 450.0)]
        for (rx0, rx1) in runs:
            for ly in (by - 28.0, by + 28.0):
                for lx in (rx0 + 20.0, rx1 - 20.0):
                    bench.box(lx - 3, lx + 3, ly - 3, ly + 3, 0, 68, 0.5)
                bench.box(rx0, rx1, ly - 3, ly + 3, 52, 66, 0.5)
            bench.box(rx0, rx0 + 6, by - 28, by + 28, 54, 68, 0.5)
            bench.box(rx1 - 6, rx1, by - 28, by + 28, 54, 68, 0.5)
    benchtop = MD()
    for by in (180.0, -180.0):
        runs = [(-450.0, 450.0)] if by > 0 else [(-450.0, -80.0), (80.0, 450.0)]
        for (rx0, rx1) in runs:
            for off in (-21.0, -7.0, 7.0, 21.0):
                benchtop.box(rx0, rx1, by + off - 5, by + off + 5, 68, 72, 0.4)
    pots, soil = MD(), MD()
    for by in (180.0, -180.0):
        runs = [(-450.0, 450.0)] if by > 0 else [(-450.0, -80.0), (80.0, 450.0)]
        for (rx0, rx1) in runs:
            n = max(2, int((rx1 - rx0) / 150.0))
            for i in range(n):
                px = rx0 + (rx1 - rx0) * (i + 0.5) / n
                pots.lathe(px, by, [(72.0, 16.0), (90.0, 19.0), (96.0, 21.0)], 18, top=True)
                soil.cyl(px, by, 92.5, 95.5, 17.0, 18)
    for i, (r, z0) in enumerate(((18.0, 0.0), (14.0, 4.0), (10.0, 8.0))):   # nested spare pots by the east wall
        pots.lathe(hx - 50.0, -200.0, [(z0, r), (z0 + 4.0, r + 2.0), (z0 + 18.0, r + 3.0)], 16, top=True)
    can = MD()                                                     # watering can in the aisle
    can.cyl(0.0, 0.0, 0, 14, 8, 12)
    can.cyl(0.0, 0.0, 14, 16, 3, 10)
    can.bar((0.0, 0.0, 12.0), (0.0, -36.0, 24.0), 2.0)
    can.bar((0.0, -8.0, 14.0), (0.0, 22.0, 14.0), 1.6)
    can2 = MD()
    can2.add(can, (hx - 50.0, 180.0, 0.0))
    pend = MD()                                                    # pendant over the aisle
    pend.cyl(0.0, 0.0, 252, 318, 1.0, 6)
    pend.cyl(0.0, 0.0, 246, 252, 5.0, 10)
    pend.lathe(0.0, 0.0, [(232, 15.0), (240, 6.0), (246, 5.0)], 12, top=False)
    bulb = MD().lathe(0.0, 0.0, [(226, 1.0), (229, 4.0), (233, 4.0), (236, 1.5)], 10, top=False)
    bulb.disc(0.0, 0.0, 226, 1.0, 10, up=-1.0)
    return [("gh_frame", frame, "white"), ("gh_glass", glass, "glass"), ("gh_bench", bench, "black_metal"),
            ("gh_benchtop", benchtop, "steel"), ("gh_pot", pots, "stone_mid"), ("gh_soil", soil, "soil"),
            ("gh_can", can2, "steel"), ("gh_pend", pend, "white"), ("gh_bulb", bulb, "glow")]


PARTS = {}


def build_pieces():
    """Every piece's meshes, as {piece: [(part key, mesh, material key)]}; bottle parts carry no material here
    (they are queued per colour at the back bars)."""
    specs = {
        "dining_table": m_dining_table(), "dining_chair": m_dining_chair(), "stool": m_stool(),
        "umbrella": m_umbrella(), "planter_box": m_planter_box(), "festoon_pole": m_festoon_pole(),
        "bulb": m_bulb(), "greenhouse": m_greenhouse(),
    }
    specs["bar700"] = m_bar_counter(700)
    specs["backbar700"] = m_back_bar(700)
    specs["sign700"] = m_sign_panel(700)
    bottle_md = m_bottle()[0][1]
    specs["bottle"] = [("bottle", bottle_md, None)]
    for piece, parts in specs.items():
        PARTS[piece] = []
        for key, md, mk in parts:
            sm = mesh_of(key, md)
            PARTS[piece].append((key, sm, mk))
    log("meshes: " + ", ".join(f"{k} {v}" for k, v in sorted(MESH_TRIS.items())))
    return PARTS


def deck_meshes(w, d):
    out = []
    for key, md, mk in m_deck(w, d):
        out.append((key, mesh_of(key, md), mk))
    return out


def rail_meshes(w, d):
    out = []
    for key, md, mk in m_rail(w, d):
        out.append((key, mesh_of(key, md), mk))
    return out


# ------------------------------------------------------------------ instancing
_sds = [None]
_flagged = set()          # base materials already flagged for ISM use


def ism_actor(label, sm, mat_list, transforms, no_shadow=False):
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a prghx_ actor to clean up next run
    a.set_folder_path(FOLDER)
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
    for i, m_ in enumerate(mat_list):
        if m_ is not None:
            comp.set_material(i, m_)
    if no_shadow:
        try:
            comp.set_editor_property("cast_shadow", False)
        except Exception as e:  # noqa: BLE001
            log(f"  note: {label}: cast_shadow not set ({e})")
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts
    for _m in comp.get_materials():                                   # Map Check: ISM use flagged, or it warns
        if _m is not None:
            base = _m.get_base_material()
            if base is not None and base.get_path_name() not in _flagged:
                _flagged.add(base.get_path_name())
                try:
                    unreal.MaterialEditingLibrary.set_base_material_usage(
                        base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                except Exception as e:  # noqa: BLE001
                    log(f"  note: ISM usage not flagged on {_m.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


class Batch:
    """One InstancedStaticMeshComponent actor per (part, mesh): transforms queued, flushed once at the end."""

    def __init__(self):
        self.q = {}

    def mesh(self, key, sm, mat, x, y, z, yaw=0.0, s=1.0, no_shadow=False):
        ent = self.q.setdefault((key, sm, no_shadow), (mat, []))
        ent[1].append(xform(x, y, z, yaw, s))

    def flush(self):
        n = 0
        for (key, sm, no_shadow), (mat, ts) in self.q.items():
            ism_actor(key, sm, [mat], ts, no_shadow)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        log(f"instanced {n} pieces in {k} actors")
        return n


def place(b, piece, x, y, z, yaw=0.0, s=1.0):
    """Queue every part of a piece at (x, y, z) with the piece's yaw. Bottle colour is handled separately."""
    for key, sm, mk in PARTS[piece]:
        mat = MAT[mk] if mk else None
        b.mesh(key, sm, mat, x, y, z, yaw, s, no_shadow=(mk in NO_SHADOW_MATS if mk else False))
    count(piece)


def place_shrub(b, x, y, z, s):
    if MAT_OK.get("shrub"):
        b.mesh("shrub", SHRUB, None, x, y, z, random.Random(int(x * 3 + y * 7 + z) & 0x7FFFFFFF).uniform(0, 360), s)
        count("shrub")


def place_palm(b, x, y, z, s):
    if MAT_OK.get("palm"):
        b.mesh("palm", PALM, None, x, y, z, random.Random(int(x * 5 + y * 11) & 0x7FFFFFFF).uniform(0, 360), s)
        count("palm")


BOTTLE_MATS = ("bottle_amber", "bottle_green", "bottle_clear")


def bottles_on_shelf(b, cx, cy, z, yaw, ln, shelf_z, rng):
    """A row of lit bottles on one back-bar shelf. The shelf runs along local x; front faces local +y."""
    n = max(4, int(ln // 55))
    sm = PARTS["bottle"][0][1]
    for i in range(n):
        lx = -ln / 2 + 40 + (ln - 80) * (i + 0.5) / n + rng.uniform(-6, 6)
        wx, wy = local(cx, cy, yaw, lx, 2)
        mk = BOTTLE_MATS[rng.randrange(3)]
        b.mesh("bottle", sm, MAT[mk], wx, wy, z + shelf_z + 4, yaw, rng.uniform(0.9, 1.1), no_shadow=True)
    count("bottle_row", n)


# ------------------------------------------------------------------ lights and text
def point_light(label, x, y, z, cd, radius, temp=2700.0):
    if LIGHTS[0] >= MAX_LIGHTS:
        log(f"  light budget used up: {label} skipped")
        return
    try:
        a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
        c = a.point_light_component
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
        c.set_editor_property("intensity", float(cd))
        c.set_editor_property("attenuation_radius", float(radius))
        c.set_editor_property("use_temperature", True)
        c.set_editor_property("temperature", float(temp))
        c.set_editor_property("cast_shadows", False)
        a.set_actor_label(P + label)
        a.set_folder_path(FOLDER + "/Lights")
        LIGHTS[0] += 1
        count("light")
    except Exception as e:  # noqa: BLE001
        log(f"light {label} not made: {e}")


def spawn_text(label, text, x, y, z, yaw, size):
    """Lit name lettering just off a sign panel's face (yaw = the way the text faces, its outward normal)."""
    try:
        a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                      unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
        c = a.text_render
        try:
            c.set_editor_property("text", text)
        except Exception:  # noqa: BLE001
            c.set_text(text)
        c.set_editor_property("world_size", float(size))
        c.set_editor_property("text_render_color", unreal.Color(r=255, g=214, b=160, a=255))
        try:
            c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
            c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
        except Exception as e:  # noqa: BLE001
            log(f"  text alignment not set for {label}: {e}")
        a.set_actor_label(P + label)
        a.set_folder_path(FOLDER + "/Text")
        count("sign_text")
    except Exception as e:  # noqa: BLE001
        log(f"text {label} not made: {e}")


def flush_wire(b, wires, cx, cy, z, idx):
    if not wires.t:
        return
    key = f"wire{idx}"
    sm = mesh_asset("SM_Prghx_Wire%d" % idx, wires)
    MESHES["SM_Prghx_Wire%d" % idx] = sm
    b.mesh(key, sm, MAT["black_metal"], cx, cy, z, 0.0, 1.0, no_shadow=True)
    count("wire_run")


# ------------------------------------------------------------------ restaurant layout
# Venue frame: rect centred on (0, 0), w along x, d along y. Deck top is z+5 (pavers 0..5 over the roof);
# furniture stands on the paver tops. The greenhouse stands along the north edge, the bar along the south
# edge facing into the venue (+y), dining tables among planters in the middle.
def put(b, piece, cx, cy, z, lx, ly, yaw=0.0, s=1.0):
    place(b, piece, cx + lx, cy + ly, z, yaw, s)


def dining_set(b, cx, cy, z, lx, ly, rng):
    """A round stone table, four chairs facing it, plates and an olive bowl."""
    put(b, "dining_table", cx, cy, z, lx, ly, 0.0)
    for a in (40.0, 140.0, 220.0, 320.0):
        chx, chy = local(lx, ly, 0.0, 108 * math.cos(math.radians(a)), 108 * math.sin(math.radians(a)))
        put(b, "dining_chair", cx, cy, z, chx, chy, a + 180.0)
    for (px, py) in ((38.0, 0.0), (-38.0, 0.0), (0.0, 38.0), (0.0, -38.0)):
        b.mesh("plate", mesh_of("plate", MD().cyl(0.0, 0.0, 78, 80.5, 11, 12)), MAT["white"],
               cx + lx + px, cy + ly + py, z, 0.0, 1.0)
        count("plate")
    b.mesh("bowl", mesh_of("bowl", MD().cyl(0.0, 0.0, 78, 85, 13, 16)), MAT["dark_stone"],
           cx + lx, cy + ly, z, 0.0, 1.0)
    count("bowl")
    count("dining_set")


def planter_with_shrubs(b, cx, cy, z, lx, ly, rng):
    """A stone planter box with soil recessed under the rim and a multi-cluster shrub."""
    put(b, "planter_box", cx, cy, z, lx, ly, 0.0)
    place_shrub(b, cx + lx - 12, cy + ly + 8, z + 54, rng.uniform(0.42, 0.52))
    place_shrub(b, cx + lx + 16, cy + ly - 12, z + 54, rng.uniform(0.34, 0.44))


def build_house(b, cx, cy, zroof, w, d, idx, name):
    z = zroof + 5
    rng = random.Random(SEED + idx * 131)
    for key, sm, mk in deck_meshes(w, d):
        b.mesh(key, sm, MAT[mk], cx, cy, zroof, 0.0, 1.0, no_shadow=(mk in NO_SHADOW_MATS))
    count("deck")
    for key, sm, mk in rail_meshes(w, d):
        b.mesh(key, sm, MAT[mk], cx, cy, z, 0.0, 1.0, no_shadow=(mk in NO_SHADOW_MATS))
    count("rail")
    # greenhouse along the north edge, door in the south wall facing the dining zone
    gh_y = d / 2 - 120 - GH_D / 2
    put(b, "greenhouse", cx, cy, z, 0, gh_y, 0.0)
    for by in (180.0, -180.0):                                      # shrubs on the bench pots inside
        runs = [(-450.0, 450.0)] if by > 0 else [(-450.0, -80.0), (80.0, 450.0)]
        for (rx0, rx1) in runs:
            n = max(2, int((rx1 - rx0) / 150.0))
            for i in range(n):
                px = rx0 + (rx1 - rx0) * (i + 0.5) / n
                place_shrub(b, cx + px, cy + gh_y + by, z + 95, rng.uniform(0.30, 0.38))
    # bar along the south edge: back-bar against the rail, counter in front, stools facing the counter (-y)
    bar_y = -d / 2 + 120
    put(b, "backbar700", cx, cy, z, 0, bar_y, 0.0)
    put(b, "bar700", cx, cy, z, 0, bar_y + 145, 0.0)
    for i in range(4):
        put(b, "stool", cx, cy, z, -225 + i * 150, bar_y + 250, -90.0)
    for sz_ in (62, 112, 162):
        bottles_on_shelf(b, cx, cy + bar_y, z, 0.0, 700.0, sz_, rng)
    # sign on two posts over the bar, facing into the venue (+y)
    for sx in (-380.0, 380.0):
        b.mesh("signpost", mesh_of("signpost", MD().box(-4, 4, -4, 4, 0, 264, 0.8)), MAT["black_metal"],
               cx + sx, cy + bar_y, z, 0.0, 1.0)
        count("signpost")
    put(b, "sign700", cx, cy, z + 232, 0, bar_y, 0.0)
    spawn_text(f"sign{idx}", name, cx, cy + bar_y + 6, z + 248, 90.0, 52.0)
    point_light(f"bar{idx}", cx, cy + bar_y + 185, z + 245, 90.0, 850.0, 2700.0)
    # dining tables among plants in the middle zone; the west table gets an umbrella on its
    # south-west side (clear of the greenhouse, the bar stools and both rails on either deck size).
    # A planted box stands between the two tables so the dining zone reads as tables among plants.
    ty = -d / 2 + 600
    for tx_ in (-w / 4, w / 4):
        dining_set(b, cx, cy, z, tx_, ty, rng)
    planter_with_shrubs(b, cx, cy, z, 0, ty, rng)
    put(b, "umbrella", cx, cy, z, -w / 4 - 170, ty - 170, 0.0)
    if w >= 2200:                                                   # third table on the big deck
        dining_set(b, cx, cy, z, w / 2 - 320, 100, rng)
    # planter boxes with shrubs: east rail run (skipping the third table's chairs on the big deck),
    # and the north rail west of the greenhouse
    ey = -d / 2 + 330
    while ey <= d / 2 - 330:
        if w < 2200 or math.hypot(160.0, ey - 100.0) > 260.0:
            planter_with_shrubs(b, cx, cy, z, w / 2 - 160, ey, rng)
        ey += 330.0
    nx_ = -w / 2 + 220
    while nx_ < -GH_W / 2 - 150:
        planter_with_shrubs(b, cx, cy, z, nx_, d / 2 - 160, rng)
        nx_ += 330.0
    # palms in the free corners
    place_palm(b, cx + w / 2 - 330, cy - d / 2 + 260, z + 52, 0.55)
    if w / 2 - 330 > 780:                                           # NE corner only when clear of the greenhouse
        place_palm(b, cx + w / 2 - 330, cy + d / 2 - 260, z + 52, 0.55)
        put(b, "planter_box", cx, cy, z, w / 2 - 330, d / 2 - 260, 0.0)
    put(b, "planter_box", cx, cy, z, w / 2 - 330, -d / 2 + 260, 0.0)
    # string lights: festoon poles at the four corners, runs along both long sides and across the dining zone
    for (px_, py_) in ((-w / 2 + 200, -d / 2 + 200), (w / 2 - 200, -d / 2 + 200),
                       (-w / 2 + 200, d / 2 - 200), (w / 2 - 200, d / 2 - 200)):
        put(b, "festoon_pole", cx, cy, z, px_, py_, 0.0)
    wires = MD()
    sw = (-w / 2 + 200, -d / 2 + 200, 5 + 312)
    se = (w / 2 - 200, -d / 2 + 200, 5 + 312)
    nw = (-w / 2 + 200, d / 2 - 200, 5 + 312)
    ne = (w / 2 - 200, d / 2 - 200, 5 + 312)
    for p0, p1 in ((sw, nw), (se, ne), (sw, se), (nw, ne)):
        steps = max(4, int(math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / 60.0))
        prev = p0
        for i in range(1, steps + 1):
            t = i / float(steps)
            p = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
                 p0[2] + (p1[2] - p0[2]) * t - 55 * 4 * t * (1 - t))
            wires.bar(prev, p, 1.1)
            if i < steps:
                b.mesh("bulb", PARTS["bulb"][0][1], MAT["glow"], cx + p[0], cy + p[1], zroof + p[2] - 13,
                       0.0, 1.0, no_shadow=True)
                count("bulb")
            prev = p
    flush_wire(b, wires, cx, cy, zroof, idx)
    point_light(f"dine{idx}", cx, cy + ty, z + 260, 60.0, 900.0, 2700.0)


# ------------------------------------------------------------------ roof finding (hang_rooftops.py / city_rooftops.py's method)
_IGN = []


def hidden_actors():
    """Actors the roof traces look through: every actor whose meshes are all hidden (jobs hide old buildings and
    keep their collision on). Our own are all destroyed before the scan."""
    out = []
    for a in ea.get_all_level_actors():
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            out.append(a)
    return out


def roof_at(clear, x, y):
    """(top z, label of the actor hit) under (x, y): the same downward complex trace as Clearance.ground(), past
    World Partition HLOD stand-ins and hidden actors; this job's own pieces are all destroyed at the start."""
    ignore = list(_IGN)
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(clear.world, unreal.Vector(x, y, 60000.0),
                                                   unreal.Vector(x, y, -20000.0),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                                   True, ignore, unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None, ""
        t = h.to_tuple()
        if not t[0]:
            return None, ""
        actor = t[9] if len(t) > 9 and isinstance(t[9], unreal.Actor) else next(
            (v for v in t if isinstance(v, unreal.Actor)), None)
        if actor is not None and ("HLOD" in actor.get_actor_label() or "HLOD" in actor.get_class().get_name()):
            ignore.append(actor)
            continue
        return t[5].z, (actor.get_actor_label() if actor is not None else "")
    return None, ""


def roof_class(label):
    """'real' for a real building's rooftop slab, 'towx' for a generated tower's own mesh, else None."""
    if label.startswith(REAL_PREFIXES) and ROOF_SURFACE.search(label):
        return "real"
    if label.startswith("towx_") and "beacon" not in label:
        return "towx"
    return None


def block_tag(label):
    """towx_B_N2_p0 -> B_N2 (the block tag inside a generated tower's label)."""
    rest = label[5:]
    return rest.split("_p")[0] if "_p" in rest else rest


def host_key(cluster):
    """One restaurant per host building (and per roof plane: the cluster key already holds the height)."""
    if cluster["kind"] == "real":
        return ("real", cluster["label"])
    return ("towx", cluster["tag"])


def host_match(who, cluster):
    """True when a trace hit on `who` is the cluster host's own roof surface. towx_ matches need the "_" boundary
    (block B_N2 must not match B_N20_*); real buildings match their own rooftop slab label exactly, so a trace on a
    neighbour's same-height roof never counts as the host's."""
    if cluster["kind"] == "real":
        return who == cluster["label"]
    tag = "towx_" + cluster["tag"]
    return who == tag or who.startswith(tag + "_")


def scan(clear):
    """Flat roof points on the downtown grid, clustered by (host actor, height). Returns roof clusters with a
    bounding box (expanded by one lattice step: a flat point's roof extends past the sample)."""
    x0, x1 = -55330.0, -7330.0
    y0, y1 = -37500.0, 25500.0
    clusters = {}
    nx = int((x1 - x0) / STEP)
    ny = int((y1 - y0) / STEP)
    for i in range(nx):
        x = x0 + (i + 0.5) * STEP
        for j in range(ny):
            y = y0 + (j + 0.5) * STEP
            z, who = roof_at(clear, x, y)
            if z is None or z < CP.G + ROOF_MIN:
                continue
            kind = roof_class(who)
            if kind is None:
                continue
            probe = {"kind": kind, "label": who, "tag": block_tag(who) if kind == "towx" else ""}
            good = 0
            for k in range(8):
                a = math.radians(k * 45.0)
                zn, wn = roof_at(clear, x + FLAT_R * math.cos(a), y + FLAT_R * math.sin(a))
                if zn is not None and abs(zn - z) <= FLAT_TOL and host_match(wn, probe):
                    good += 1
            if good < FLAT_NEED:
                continue
            ckey = (who, kind, int(round(z / 100.0)))
            c = clusters.setdefault(ckey, {"label": who, "kind": kind,
                                            "tag": probe["tag"], "zs": [], "pts": []})
            c["zs"].append(z)
            c["pts"].append((x, y))
    out = []
    for c in clusters.values():
        xs = [p[0] for p in c["pts"]]
        ys = [p[1] for p in c["pts"]]
        zs = sorted(c["zs"])
        c["z"] = zs[len(zs) // 2]
        c["bbox"] = (min(xs) - STEP, max(xs) + STEP, min(ys) - STEP, max(ys) + STEP)
        c["npts"] = len(c["pts"])
        out.append(c)
    out.sort(key=lambda c: (-c["z"], c["label"]))
    log(f"roof clusters: {len(out)} flat roof planes (real slabs and tower roofs, >=15 m up)")
    for c in out[:40]:
        bb = c["bbox"]
        log(f"  roof {c['label']} [{c['kind']}] z {c['z']:.0f} ({(c['z'] - CP.G) / 100:.0f} m up), "
            f"{(bb[1] - bb[0]) / 100:.0f} x {(bb[3] - bb[2]) / 100:.0f} m traced, {c['npts']} flat points")
    return out


def dressed_on_roof(cluster):
    """A piece another job dressed this roof plane with (its box within the traced roof bbox, grown 12 m, at
    roof level), or None. Such a roof is already dressed, so the whole plane is skipped."""
    bb = cluster["bbox"]
    x0, x1, y0, y1 = bb[0] - 1200.0, bb[1] + 1200.0, bb[2] - 1200.0, bb[3] + 1200.0
    z0, z1 = cluster["z"] - 100.0, cluster["z"] + 900.0
    for (box, label) in DressedBox:
        if box[0] < x1 and x0 < box[1] and box[2] < y1 and y0 < box[3] and box[4] < z1 and z0 < box[5]:
            return label
    return None


def dressed_near(x0, x1, y0, y1, z):
    """A dressed-roof piece within 4 m of the restaurant footprint (at deck height), or None."""
    for (box, label) in DressedBox:
        if box[0] < x1 + MARGIN and x0 - MARGIN < box[1] and box[2] < y1 + MARGIN and y0 - MARGIN < box[3] \
                and box[4] < z + CHECK_H and z < box[5]:
            return label
    return None


def clearance_ok(clear, cluster, cx, cy, z, w, d):
    """The 4 m clearance check over the restaurant box. For a real building's slab this is a literal
    Clearance.is_clear(). For a generated tower, only the host tower's own pieces may block (its whole-tower
    bounding box covers its own roof; hang_rooftops.py and obs_deck.py make the same exception) - every other
    actor still blocks, and the protected areas / bay water always block."""
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2
    if cluster["kind"] == "real":
        return clear.is_clear(x0, x1, y0, y1, z + 1, z + CHECK_H, margin=MARGIN, what=""), ""
    why = clear.blocked_by(x0, x1, y0, y1, z + 1, z + CHECK_H, margin=MARGIN)
    if why is None:
        return True, ""
    if why.startswith("protected"):
        return False, why
    accepted = ("towx_" + cluster["tag"], "towx_beacons")
    try:
        hits = clear._hits((x0, x1, y0, y1, z + 1, z + CHECK_H), MARGIN)  # noqa: SLF001 - see hang_rooftops precedent
        labels = {clear.boxes[i][1] for i in hits if clear.boxes[i][0] is not None}
    except Exception as e:  # noqa: BLE001
        return False, f"towx exception unavailable ({e}); first blocker {why}"
    bad = sorted(lb for lb in labels if not any(lb.startswith(a) for a in accepted))
    if bad:
        return False, bad[0]
    return True, ""


def support_ok(clear, cluster, cx, cy, z, w, d):
    """Dense trace grid over the restaurant: every sample must land on the host roof at the one height. For towx_
    towers a ring 2 m outside the deck is sampled too, so same-mesh clutter (penthouse, parapet, crane base)
    just outside the rail also rejects the spot (the 4 m margin cannot see inside one mesh)."""
    pts = []
    xs = []
    x = cx - w / 2 + 75
    while x <= cx + w / 2 - 74:
        xs.append(x)
        x += 150.0
    ys = []
    y = cy - d / 2 + 75
    while y <= cy + d / 2 - 74:
        ys.append(y)
        y += 150.0
    for gx in xs:
        for gy in ys:
            pts.append((gx, gy))
    # dense perimeter, inset 20 cm inside the deck edge (the glass rail line)
    per = []
    nxx = max(2, int(w / 150.0))
    nyy = max(2, int(d / 150.0))
    for i in range(nxx + 1):
        per.append((cx - w / 2 + 20 + (w - 40) * i / nxx, cy - d / 2 + 20))
        per.append((cx - w / 2 + 20 + (w - 40) * i / nxx, cy + d / 2 - 20))
    for j in range(nyy + 1):
        per.append((cx - w / 2 + 20, cy - d / 2 + 20 + (d - 40) * j / nyy))
        per.append((cx + w / 2 - 20, cy - d / 2 + 20 + (d - 40) * j / nyy))
    pts += per
    if cluster["kind"] == "towx":
        ap = 200.0
        for i in range(9):
            t = i / 8.0
            pts.append((cx - w / 2 - ap + (w + 2 * ap) * t, cy - d / 2 - ap))
            pts.append((cx - w / 2 - ap + (w + 2 * ap) * t, cy + d / 2 + ap))
            pts.append((cx - w / 2 - ap, cy - d / 2 - ap + (d + 2 * ap) * t))
            pts.append((cx + w / 2 + ap, cy - d / 2 - ap + (d + 2 * ap) * t))
    for (gx, gy) in pts:
        zn, who = roof_at(clear, gx, gy)
        if zn is None or abs(zn - z) > FLAT_TOL or not host_match(who, cluster):
            return False, (gx, gy, zn, who)
    return True, None


def try_spot(clear, cluster, w, d, tries=18):
    """Search centre-out inside the traced flat area for one validated restaurant spot. Returns (cx, cy) or None."""
    bb = cluster["bbox"]
    cx0, cx1 = bb[0] + w / 2, bb[1] - w / 2
    cy0, cy1 = bb[2] + d / 2, bb[3] - d / 2
    if cx1 < cx0 or cy1 < cy0:
        return None
    mx, my = (bb[0] + bb[1]) / 2, (bb[2] + bb[3]) / 2
    cands = []
    gx = cx0
    while gx <= cx1 + 1:
        gy = cy0
        while gy <= cy1 + 1:
            cands.append((math.hypot(gx - mx, gy - my), gx, gy))
            gy += 250.0
        gx += 250.0
    cands.sort()
    tried = 0
    for _dist, gx, gy in cands:
        if tried >= tries:
            break
        tried += 1
        ok, _why = clearance_ok(clear, cluster, gx, gy, cluster["z"], w, d)
        if not ok:
            continue
        if dressed_near(gx - w / 2, gx + w / 2, gy - d / 2, gy + d / 2, cluster["z"]) is not None:
            continue
        ok, _bad = support_ok(clear, cluster, gx, gy, cluster["z"], w, d)
        if not ok:
            continue
        return gx, gy
    return None


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    # Existing project assets first: the run needs nothing it cannot build itself, but the glass/shrub/palm
    # upgrades are checked before anything is destroyed.
    for path in (GLASS_EXISTING, SHRUB, PALM):
        log(f"existing asset {'OK' if unreal.EditorAssetLibrary.does_asset_exist(path) else 'MISSING'}: {path}")
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")

    clear = CC.Clearance(own_prefix=P, log=log)
    _IGN[:] = hidden_actors()
    log(f"roof traces look through {len(_IGN)} hidden actors (and HLOD stand-ins)")
    DressedBox.clear()
    DressedBox.extend((box, who) for (box, who) in clear.boxes
                      if box is not None and who.startswith(DRESSED_PREFIXES))
    log(f"dressed-roof pieces to keep clear of: {len(DressedBox)}")
    build_materials()
    build_pieces()
    clusters = scan(clear)

    # drop roof planes another job has already dressed, and planes too small for the smallest restaurant
    free = []
    dressed_skip = 0
    for c in clusters:
        bb = c["bbox"]
        bw, bh = bb[1] - bb[0], bb[3] - bb[2]
        if max(bw, bh) < 2000.0 or min(bw, bh) < 1500.0:
            continue
        on = dressed_on_roof(c)
        if on is not None:
            dressed_skip += 1
            log(f"  roof {c['label']} at z {c['z']:.0f} already dressed ({on}): skipped whole")
            continue
        free.append(c)
    log(f"roof planes kept for restaurants: {len(free)} ({dressed_skip} already dressed, skipped whole)")

    b = Batch()
    houses = 0
    used_hosts = set()
    centres = []
    for cluster in free:
        if houses >= MAX_HOUSES:
            break
        hk = host_key(cluster)
        if hk in used_hosts:
            continue
        bb = cluster["bbox"]
        bmx, bmy = (bb[0] + bb[1]) / 2, (bb[2] + bb[3]) / 2
        if any(math.hypot(bmx - px, bmy - py) < MIN_SEP for (px, py) in centres):
            log(f"  roof {cluster['label']} at z {cluster['z']:.0f}: within {MIN_SEP / 100:.0f} m of a built house, skipped")
            continue
        found = None
        for (w, d) in SIZES:
            for (ww, dd) in ((w, d), (d, w)):
                spot = try_spot(clear, cluster, ww, dd)
                if spot:
                    found = (ww, dd, spot[0], spot[1])
                    break
            if found:
                break
        if not found:
            log(f"no validated spot on roof {cluster['label']} at z {cluster['z']:.0f}: skipped")
            continue
        w_used, d_used, gx, gy = found
        # claim the restaurant box before building, so a later house (another cluster on the same roof) cannot overlap it
        clear.claim(gx - w_used / 2, gx + w_used / 2, gy - d_used / 2, gy + d_used / 2,
                    cluster["z"] + 1, cluster["z"] + CHECK_H)
        name = NAMES[houses % len(NAMES)]
        build_house(b, gx, gy, cluster["z"], w_used, d_used, houses, name)
        count("house")
        used_hosts.add(hk)
        centres.append((gx, gy))
        houses += 1
        log(f"house {houses}: '{name}' ({w_used / 100:.0f} x {d_used / 100:.0f} m) on {cluster['label']} "
            f"roof at ({gx:.0f},{gy:.0f},{cluster['z']:.0f}), {(cluster['z'] - CP.G) / 100:.0f} m over the street")

    b.flush()
    log("placed counts: " + (", ".join(f"{k} {v}" for k, v in sorted(placed.items())) or "nothing"))
    log(f"houses built: {houses} (target up to {MAX_HOUSES}, each on its own downtown roof)")
    if not houses:
        log("WARNING: no roof passed every check this run; nothing was built")


try:
    run()
except Exception:
    log("ERROR")
    log(traceback.format_exc())
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
        fh.write("\n".join(L) + "\n")
except Exception:  # noqa: BLE001
    pass
print("PAR_ROOFTOP_GREENHOUSES DONE")
