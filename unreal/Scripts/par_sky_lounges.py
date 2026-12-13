"""par_sky_lounges: sky lounges on the top floors of the tallest towers on the Strip and downtown (job 655).

SWARM.md job 655, word for word:
"Sky lounges on the top floors of the tallest towers on the Strip and downtown: glass walls, a bar, lounge
sofas, a telescope deck, warm lights"
Label prefix pobsx_, folder City/Paradise/SkyLounges.

SWARM.md governing text for jobs 650-669 (Dec 13), word for word (the parts that bind this job):
"Same rules as 630-649: your own prefix and folder, `city_clear.Clearance` before every piece, stand on
`clear.ground(x, y)`, skip and log where that finds nothing, invented names, no people, no real brands, no
browns on furniture, never Ryan's tower, clear of every earlier job's pieces. ... 655 adds the lounge inside
an existing tower's top floor only (never a new tower)."

What it builds and where (nothing guessed, no new tower):
- A sky lounge is a glass-walled top-floor lounge seated wholly on the traced flat roof slab of an existing
  tower: a stone paver deck with a dark border on a dark sub-slab, a glass balustrade round the deck edge
  (west gate gap aligned with the lounge's west door), and on the west/centre of the deck a floor-to-ceiling
  glass pavilion (sill and head channels, mullions, a stone roof slab with fascia, coping and a low plant
  box on it, a warm cove line inside) with sliding doors west and east. Inside: a north-wall bar (finned
  counter with a stone top and footrail, a stocked back-bar with three lit shelves and bottles, three stools
  facing it, globe pendants over it, a lit invented-name sign hung from the pavilion roof), a south lounge
  group on a teal rug (a two-seat sofa facing the view, a coffee table, two lounge chairs facing back to it,
  a side table between the chairs, cushions and pillows in cream, slate and teal), and two big pots with
  shrubs flanking the arrival side inside the west door. East of the glass doors, on the same deck, is the
  telescope deck: two tripod telescopes tilted up to the east sky, a stone bench along the east rail facing
  out, a side table between the telescopes, and long planters with shrubs along the north and south edges.
  Three warm shadowless point lights per lounge (bar, lounge, telescope deck). No people, no real brands,
  no browns (soil is black, bottle glass is teal/green/clear, cushions are cream/slate/teal).
- The lounge footprint is 15-18 m by 11-13 m with its long axis east-west (the view/bar axis: bar north,
  telescopes east), tried largest first. A roof that cannot take the smallest size in that axis is skipped
  and logged; the lounge is never rotated onto a roof it would overhang, never shrunk below a real room,
  and never built as a shaft or a new tower: it sits on the host tower's own roof slab and nowhere else.

Where the roofs are found (the city_rooftops.py method, as par_sky_gardens.py and hang_rooftops.py do it):
- Downtown (city_plan grid, x -55330..-7330, y -37500..25500): a downward complex-trace lattice past World
  Partition HLOD stand-ins and hidden actors, keeping flat points at least 60 m over street datum G on a
  real building's own "_rooftop" slab (hqk_/bldk_/entx_) or on a generated tower's own mesh (towx_, beacon
  actors excluded), clustered by (host actor, height). Clusters are taken tallest first.
- The Strip (outskirts_plan south district, columns A-D, rows S4/S5): the same trace lattice over the two
  hotel rows, keeping flat points at least 75 m over datum G on osoux_/stix_ pieces, clustered by
  (south-district block, height) because those jobs flush one district-wide ISM actor per part, so an actor
  label alone cannot tell two hotels apart. Clusters are taken tallest first.
- Up to four downtown lounges and up to two Strip lounges (six in all), one per host building and at least
  50 m between lounge centres. A roof plane another job has already dressed (hrtx_, amdtx_, pskx_, wsbx_,
  prcx_, prgx_, nl332x_, obsx_, psgdx_, prhtx_, phpx_, pinfx_, hstx_, pdjx_, nl334x_, pgsbx_) is skipped
  whole and logged. A spot inside a kept roof plane must pass all of: city_clear.Clearance over the lounge
  footprint with a 3 m margin (a literal is_clear() for real buildings and Strip hotels; for towx_ towers
  only the host tower's own pieces may block, the exception hang_rooftops.py, obs_deck.py and
  par_sky_gardens.py make because a generated tower is one mesh whose bounding box covers its own roof -
  every other actor, rtopx_ plant included, still blocks at the full margin, and the protected areas and
  bay water always block); no dressed-roof piece within 3 m of the footprint; and a dense trace grid over
  the whole deck (plus, on towx_ towers, a ring 2 m outside it) landing on the one host roof at the one
  height, so parapet tops, penthouses, crowns, crane bases and slab edges reject the spot. The validated
  box is then claimed, so nothing piles up. Heights come from traces, never a guess: roof_at() is
  Clearance.ground()'s own downward trace past HLOD stand-ins and hidden actors, kept here because it also
  reports which actor was hit, which the host/dressed checks need. Ryan's tower is never a candidate: it is
  outside both scan areas and is a protected area to Clearance.

Safety: additions only. The only actors destroyed are this job's own pobsx_* actors at the start
(idempotent re-run). Materials and meshes are built before that destroy, and the two existing assets used
(storefront glass, pack shrub) are checked first (glass falls back to a dark glass of our own, shrubs are
optional), so a missing asset cannot abort the run. Nothing existing is moved, hidden, re-materialed or
deleted; no level or asset is saved. Every furniture piece is a mesh generated here at run time (the
city_rooftops.py / hang_rooftops.py raw-mesh machinery copied in, nothing imported across jobs); repeated
parts are instanced, one ISM actor per part and material.

Run in the live editor (PC session only):
    py "Scripts/par_sky_lounges.py"
Log: par_sky_lounges.txt next to this script.
Model: Muse Ember 1.1 Free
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
import outskirts_plan as OP  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "pobsx_"
FOLDER = "City/Paradise/SkyLounges"
ASSETS = "/Game/City/Paradise/SkyLounges"

SHRUB = "/Game/Exterior/Props/SM_ext_shrub"            # on main: unreal/Content/Exterior/Props/SM_ext_shrub.uasset
GLASS_EXISTING = "/Game/City/Storefronts/MI/MI_SF_Glass"  # on main: unreal/Content/City/Storefronts/MI/MI_SF_Glass.uasset

# ------------------------------------------------------------------ roof finding (city_rooftops.py's method)
STEP_DT = 800.0              # downtown scan lattice (8 m)
STEP_STRIP = 1000.0          # Strip scan lattice (10 m)
ROOF_MIN_DT = 6000.0         # downtown: at least 60 m over street datum G (tall towers, not podiums)
ROOF_MIN_STRIP = 7500.0      # Strip: at least 75 m over datum G (the hotel towers run 115-150 m)
FLAT_TOL = 60.0              # neighbours / support samples count as the same roof within this (cm)
FLAT_R = 320.0               # neighbour sampling radius for the flat test
FLAT_NEED = 6                # of the 8 neighbours
MARGIN = 300.0               # keep 3 m clear of rooftop plant, parapets, cores, crowns and hatches
CHECK_H = 480.0              # clearance height over the deck (pavilion roof plant tops out near deck+420)
DECK_TOP = 12.0              # paver tops over the roof slab
PAV_ROOF_TOP = 362.0         # pavilion roof slab top, over the deck (glasshouse builder)
MAX_DT = 4                   # downtown lounges
MAX_STRIP = 2                # Strip lounges
MAX_LIGHTS = 18              # three per lounge, six lounges
MIN_SEP = 5000.0             # lounge centres at least 50 m apart
SEED = 65513

ROOF_SURFACE = re.compile(r"_rooftop(_\d+)?$")   # the real buildings' own roof slab (city_rooftops.py's rule)
REAL_PREFIXES = ("hqk_", "bldk_", "entx_")
STRIP_PREFIXES = ("osoux_", "stix_")
# jobs that dress downtown/Strip roofs: a roof plane carrying any of their pieces is already dressed and is
# skipped whole (see the docstring)
DRESSED_PREFIXES = ("hrtx_", "amdtx_", "pskx_", "wsbx_", "prcx_", "prgx_", "nl332x_", "obsx_", "psgdx_",
                    "prhtx_", "phpx_", "pinfx_", "hstx_", "pdjx_", "nl334x_", "pgsbx_")
DressedBox = []              # filled in run(): [(box, label)] for those prefixes, from the Clearance scan

SIZES = [(1800.0, 1300.0), (1700.0, 1200.0), (1600.0, 1200.0), (1500.0, 1100.0)]   # deck (w along x, d along y)
DT_NAMES = ["STRATOS SKY LOUNGE", "AETHER GLASS BAR", "MERIDIAN HIGH LOUNGE", "SOLSTICE SKY BAR"]
STRIP_NAMES = ["CELESTIA SKY LOUNGE", "ORO ALTITUDE BAR"]

L = []
placed = {}
LIGHTS = [0]
SKIPPED = [0]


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
NO_SHADOW_MATS = ("glass", "glow", "bottle_teal", "bottle_green", "bottle_clear")


def build_materials():
    specs = {
        "deck": ("M_Pobsx_DeckStone", (0.62, 0.61, 0.58), 0.62, 0.0, None),
        "deck_dark": ("M_Pobsx_DeckDark", (0.08, 0.08, 0.09), 0.55, 0.15, None),
        "stone": ("M_Pobsx_WhiteStone", (0.80, 0.80, 0.78), 0.35, 0.0, None),
        "stone_mid": ("M_Pobsx_StoneMid", (0.50, 0.50, 0.49), 0.70, 0.0, None),
        "dark_stone": ("M_Pobsx_DarkStone", (0.08, 0.08, 0.09), 0.45, 0.0, None),
        "plant": ("M_Pobsx_PlantGrey", (0.58, 0.59, 0.60), 0.50, 0.30, None),
        "steel": ("M_Pobsx_Steel", (0.56, 0.56, 0.58), 0.32, 1.0, None),
        "black": ("M_Pobsx_BlackMetal", (0.035, 0.035, 0.040), 0.40, 0.85, None),
        "fabric": ("M_Pobsx_FabricCream", (0.78, 0.77, 0.73), 0.92, 0.0, None),
        "slate": ("M_Pobsx_FabricSlate", (0.22, 0.26, 0.31), 0.92, 0.0, None),
        "teal": ("M_Pobsx_FabricTeal", (0.10, 0.34, 0.37), 0.90, 0.0, None),
        "rug": ("M_Pobsx_RugTeal", (0.13, 0.27, 0.30), 0.95, 0.0, None),
        "soil": ("M_Pobsx_Soil", (0.030, 0.030, 0.030), 0.95, 0.0, None),
        "glow": ("M_Pobsx_GlowWarm", (1.00, 0.62, 0.30), 0.40, 0.0, 3.0),
        "bottle_teal": ("M_Pobsx_BottleTeal", (0.05, 0.28, 0.30), 0.15, 0.0, 0.4),
        "bottle_green": ("M_Pobsx_BottleGreen", (0.05, 0.20, 0.08), 0.15, 0.0, 0.4),
        "bottle_clear": ("M_Pobsx_BottleClear", (0.50, 0.55, 0.55), 0.10, 0.0, 0.3),
    }
    for key, (name, rgb, rough, metal, emit) in specs.items():
        MAT[key] = make_mat(name, rgb, rough, metal, emit)
        MAT_OK[key] = True
    if unreal.EditorAssetLibrary.does_asset_exist(GLASS_EXISTING):
        MAT["glass"] = unreal.load_asset(GLASS_EXISTING)
        log(f"glass walls: existing {GLASS_EXISTING}")
    else:
        MAT["glass"] = make_mat("M_Pobsx_Glass", (0.03, 0.045, 0.06), 0.03, 0.4)
        log("glass walls: own dark glass (storefront glass not found)")
    MAT_OK["glass"] = True
    MAT_OK["shrub"] = unreal.EditorAssetLibrary.does_asset_exist(SHRUB)
    if not MAT_OK["shrub"]:
        log(f"{SHRUB} not found: pots and planters get soil only")


# ------------------------------------------------------------------ generated meshes (no engine primitives)
# The raw-mesh machinery of city_rooftops.py / hang_rooftops.py, copied here (nothing is imported across jobs):
# every piece is a real mesh built once from raw triangles, each carrying one material. Local frame: base at
# z 0, centred on x 0, y 0 unless a builder says otherwise.
FLIP = True      # triangle winding of the generated meshes (as city_rooftops.py / street_life.py)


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
    """Raw mesh data with a facing rule per triangle (city_rooftops.py's MD, copied)."""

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
        """A hollow round wall (a stool footring): outside, inside, top and bottom rims."""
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
    """The cached SM_Pobsx_<Key> asset for a part key."""
    name = "SM_Pobsx_" + "".join(w.capitalize() for w in key.split("_") if w)
    if name not in MESHES:
        MESHES[name] = mesh_asset(name, md)
    return MESHES[name]


def tilted_box(sx, sy, sz):
    """A box centred on the origin, size sx x sy x sz (tilted by the caller via MD.add, for back cushions)."""
    return MD().box(-sx / 2, sx / 2, -sy / 2, sy / 2, -sz / 2, sz / 2, min(2.0, sx / 4.0))


# ------------------------------------------------------------------ instancing
_sds = [None]


def ism_actor(label, sm, mat_list, transforms, no_shadow=False):
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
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
    for i, m_ in enumerate(mat_list):
        if m_ is not None:
            comp.set_material(i, m_)
    if no_shadow:
        try:
            comp.set_editor_property("cast_shadow", False)
        except Exception as e:  # noqa: BLE001
            log(f"  note: {label}: cast_shadow not set ({e})")
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts the attach
    for _m in mat_list:
        if _m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(_m.get_base_material(),
                                                                   unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """One InstancedStaticMeshComponent actor per (part, mesh, material): transforms queued, flushed once.

    The material is part of the queue key, so the same mesh in two bottle colours becomes two actors and
    neither colour is silently dropped (hang_rooftops.py's Batch keeps only the first material per key).
    """

    def __init__(self):
        self.q = {}

    def mesh(self, key, sm, mat, x, y, z, yaw=0.0, s=1.0, no_shadow=False):
        ent = self.q.setdefault((key, sm, mat, no_shadow), (mat, []))
        ent[1].append(xform(x, y, z, yaw, s))

    def merge(self, other):
        for k, (mat, ts) in other.q.items():
            self.q.setdefault(k, (mat, []))[1].extend(ts)

    def flush(self):
        n = 0
        for (key, sm, mat, no_shadow), (_m, ts) in self.q.items():
            ism_actor(key, sm, [mat], ts, no_shadow)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        log(f"instanced {n} pieces in {k} actors")
        return n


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


# ------------------------------------------------------------------ piece meshes
# Local frames: base at z 0, centred on x 0, y 0. Seating faces local +x (backrest on the -x side), except
# the bar counter/back-bar, whose length runs along local x and whose front faces local +y.
def m_sofa():
    """Two-seat lounge sofa, 210 long (y) x 84 deep (x), facing +x: black frame and arms, steel legs, cream
    seat and back cushions, teal throw pillows against the back."""
    frame = MD()
    frame.box(-42, 40, -105, 105, 14, 36, 2.0)                       # base
    frame.box(-42, -28, -105, 105, 36, 80, 2.0)                       # back frame
    for sy in (-1.0, 1.0):
        frame.box(-42, 42, (95 if sy > 0 else -105), (105 if sy > 0 else -95), 36, 64, 1.5)   # arms
    steel = MD()
    for sx in (-34.0, 32.0):
        for sy in (-92.0, 92.0):
            steel.box(sx - 3, sx + 3, sy - 3, sy + 3, 0, 14, 0.6)
    fabric = MD()
    for sy in (-51.5, 51.5):                                          # two seat cushions
        fabric.box(-28, 38, sy - 48, sy + 48, 36, 51, 3.0)
        fabric.add(tilted_box(14, 92, 42), (-23, sy, 60), pitch=-12.0)   # back cushions, leaning back
    pillow = MD()
    for sy in (-55.0, 55.0):
        pillow.add(tilted_box(10, 44, 34), (-14, sy, 58), pitch=-14.0)
    return [("sofa_frame", frame, "black"), ("sofa_steel", steel, "steel"),
            ("sofa_fabric", fabric, "fabric"), ("sofa_pillow", pillow, "teal")]


def m_lounge_chair():
    """Lounge chair facing +x: black frame with arms and a tilted back shell, steel legs, a slate seat and
    back cushion and a cream pillow."""
    frame = MD()
    frame.box(-45, 45, -42, 42, 16, 34, 2.0)
    for sy in (-42.0, 42.0):
        frame.box(-32, 30, sy - 3, sy + 3, 34, 58, 1.2)
    frame.add(MD().box(-4, 4, -42, 42, -33, 33, 1.5), (-36, 0, 62), pitch=-38.0)
    steel = MD()
    for sx in (-36.0, 36.0):
        for sy in (-34.0, 34.0):
            steel.box(sx - 3, sx + 3, sy - 3, sy + 3, 0, 16, 0.6)
    fabric = MD()
    fabric.box(-18, 44, -38, 38, 34, 48, 3.0)
    fabric.add(tilted_box(11, 76, 56), (-27, 0, 63), pitch=-38.0)
    pillow = MD()
    pillow.add(tilted_box(9, 50, 26), (-15, 0, 74), pitch=-38.0)
    return [("lounge_frame", frame, "black"), ("lounge_steel", steel, "steel"),
            ("lounge_fabric", fabric, "slate"), ("lounge_pillow", pillow, "fabric")]


def m_coffee_table():
    """Coffee table 124 x 62: pale stone top, a lower shelf, black legs."""
    top = MD().box(-62, 62, -31, 31, 40, 46, 1.5)
    legs = MD()
    legs.box(-54, 54, -24, 24, 12, 16, 0.6)
    for sx in (-50.0, 50.0):
        for sy in (-20.0, 20.0):
            legs.box(sx - 2.5, sx + 2.5, sy - 2.5, sy + 2.5, 0, 40, 0.4)
    return [("ctable_top", top, "stone"), ("ctable_frame", legs, "black")]


def m_side_table():
    """Round side table: stone top on a black stem and disc foot."""
    top = MD().cyl(0.0, 0.0, 52, 57, 30, 24)
    stem = MD().cyl(0.0, 0.0, 6, 52, 4, 16).cyl(0.0, 0.0, 0, 6, 19, 24)
    return [("stable_top", top, "stone"), ("stable_stem", stem, "black")]


def m_bar_counter(ln=560.0):
    """Bar counter, length along local x, front facing +y: dark finned body, kick recess, steel footrail,
    pale stone top overhanging both faces. Placed turned 180 so the front faces the stools (south here)."""
    body = MD()
    body.box(-ln / 2, ln / 2, -35, 35, 8, 104, 2.0)
    body.box(-ln / 2 + 12, ln / 2 - 12, -28, 28, 0, 8, 0.8)         # kick recess
    fins = MD()
    x = -ln / 2 + 24
    while x <= ln / 2 - 24:                                           # vertical fins proud of the front (+y)
        fins.box(x - 3, x + 3, 35, 40, 10, 100, 0.6)
        x += 18.0
    fins.box(-ln / 2 + 10, ln / 2 - 10, 38, 44, 22, 27, 0.8)           # footrail
    top = MD().box(-ln / 2 - 12, ln / 2 + 12, -46, 46, 104, 111, 1.5)
    return [(f"bar_body{int(ln)}", body, "black"), (f"bar_fins{int(ln)}", fins, "steel"),
            (f"bar_top{int(ln)}", top, "stone")]


def m_back_bar(ln=520.0):
    """Back-bar unit, length along local x, front facing +y: end panels, back panel, three shelves, a warm
    strip under the top. Placed turned 180 so the shelves face the counter (south here), back panel north."""
    frame = MD()
    frame.box(-ln / 2, -ln / 2 + 10, -20, 20, 0, 212, 1.5)
    frame.box(ln / 2 - 10, ln / 2, -20, 20, 0, 212, 1.5)
    frame.box(-ln / 2, ln / 2, -20, -16, 0, 212, 0.8)
    frame.box(-ln / 2, ln / 2, -20, 20, 206, 214, 1.2)
    shelves = MD()
    for z in (58, 108, 158):                                          # three bottle shelves
        shelves.box(-ln / 2 + 6, ln / 2 - 6, -16, 17, z, z + 4, 0.6)
    strip = MD().box(-ln / 2 + 10, ln / 2 + 10, 14, 17, 196, 199, 0.5)   # warm strip under the top
    return [(f"back_frame{int(ln)}", frame, "black"), (f"back_shelf{int(ln)}", shelves, "dark_stone"),
            (f"back_strip{int(ln)}", strip, "glow")]


def m_bottle():
    prof = [(0.0, 4.2), (20.0, 4.2), (24.0, 3.4), (29.0, 1.5), (32.0, 1.3)]
    return [("bottle", MD().lathe(0.0, 0.0, prof, 12, top=True), None)]   # material set per placement


def m_stool():
    """Bar stool; the seat faces local +x (backrest on the -x side). Placed turned to face the counter."""
    metal = MD()
    metal.cyl(0.0, 0.0, 7, 76, 4.5, 16)
    metal.cyl(0.0, 0.0, 0, 7, 24, 24)
    metal.tube(0.0, 0.0, 27, 31, 18, 15.5, 24)                        # footring
    for a in (0.0, 90.0, 180.0, 270.0):                               # spokes tying the ring to the stem
        r = math.radians(a)
        metal.bar((0.0, 0.0, 29.0), (16 * math.cos(r), 16 * math.sin(r), 29.0), 3.0)
    seat = MD().cyl(0.0, 0.0, 76, 84, 21, 24)
    back = MD()
    back.box(-22, -18, -14, 14, 90, 106, 1.2)
    back.bar((-19.0, -12.0, 84.0), (-20.0, -12.0, 92.0), 3.0)
    back.bar((-19.0, 12.0, 84.0), (-20.0, 12.0, 92.0), 3.0)
    return [("stool_metal", metal, "steel"), ("stool_seat", seat, "slate"), ("stool_back", back, "black")]


def m_pot_big():
    """Big stone pot for a shrub: lathed body 88 tall, rim to r 72, soil disc recessed under the rim."""
    pot = MD().lathe(0.0, 0.0, [(0.0, 52.0), (10.0, 56.0), (66.0, 62.0), (80.0, 68.0), (88.0, 72.0)], 24, top=True)
    soil = MD().cyl(0.0, 0.0, 78.0, 84.0, 56.0, 24)
    return [("potbig_body", pot, "stone_mid"), ("potbig_soil", soil, "soil")]


POT_SOIL_TOP = 84.0


def m_planter_long(ln=240.0):
    """Long planter, length along x: stone box, coping strips round the rim (butted at the corners), soil."""
    stone = MD().box(-ln / 2, ln / 2, -27, 27, 0, 52, 2.0)
    cope = MD()
    cope.box(-ln / 2 - 3, ln / 2 + 3, -33, -27, 52, 58, 0.8)
    cope.box(-ln / 2 - 3, ln / 2 + 3, 27, 33, 52, 58, 0.8)
    cope.box(-ln / 2 - 3, -ln / 2 + 3, -27, 27, 52, 58, 0.8)
    cope.box(ln / 2 - 3, ln / 2 + 3, -27, 27, 52, 58, 0.8)
    soil = MD().box(-ln / 2 + 4, ln / 2 - 4, -23, 23, 48, 54, 0.5)
    return [("planter_stone", stone, "stone_mid"), ("planter_cope", cope, "stone"), ("planter_soil", soil, "soil")]


def m_rug():
    """Lounge rug under the south seating group: a 420 x 390 teal slab, 2 cm thick, top 2 cm over the pavers.
    The furniture on it is placed at deck + 2 so its legs stand on the rug, not through it."""
    return [("rug420x390", MD().box(-210, 210, -195, 195, 0, 2, 0.4), "rug")]


def m_pendant():
    """Globe pendant hanging from the pavilion roof underside (local z 335): black stem to the slab, cap, globe."""
    stem = MD().cyl(0.0, 0.0, 208, 335, 2.2, 10)
    cap = MD().cyl(0.0, 0.0, 200, 210, 6, 12)
    globe = MD().lathe(0.0, 0.0, [(168.0, 2.0), (176.0, 11.0), (188.0, 16.0), (200.0, 12.0), (206.0, 5.0)], 18,
                       top=False)
    return [("pend_stem", stem, "black"), ("pend_cap", cap, "black"), ("pend_globe", globe, "glow")]


def m_telescope():
    """Tripod telescope on the telescope deck, tube pointing +x and tilted 35 degrees up: three splayed
    black legs with foot pads, a steel hub and fork, a white tube with black end rings, a finder tube on
    top, an eyepiece behind and a counterweight below. The raised tube front is about 185 over the deck."""
    mount = (0.0, 0.0, 138.0)
    axis = (math.sin(math.radians(55.0)), 0.0, math.cos(math.radians(55.0)))   # tube direction after pitch 55
    perp = (-math.cos(math.radians(55.0)), 0.0, math.sin(math.radians(55.0)))

    def along(k, off=0.0):
        return (mount[0] + axis[0] * k + perp[0] * off, mount[1], mount[2] + axis[2] * k + perp[2] * off)

    legs = MD()
    for a in (90.0, 210.0, 330.0):
        r = math.radians(a)
        foot = (55.0 * math.cos(r), 55.0 * math.sin(r), 5.0)
        legs.bar((0.0, 0.0, 108.0), foot, 4.5)
        legs.cyl(foot[0], foot[1], 0.0, 5.0, 9.0, 12)
    for sy in (-1.0, 1.0):                                            # fork cheeks either side of the tube
        legs.box(-9, 11, sy * 17 - 3, sy * 17 + 3, 118, 152, 0.8)
    hub = MD().cyl(0.0, 0.0, 98, 126, 10, 16)
    hub.bar((0.0, -20.0, 138.0), (0.0, 20.0, 138.0), 4.0)             # fork axle through the tube to both cheeks
    hub.bar((0.0, 0.0, 104.0), (-30.0, 0.0, 58.0), 3.0)               # counterweight shaft
    tube = MD()
    tube.add(MD().cyl(0.0, 0.0, -58, 58, 10, 20, top=True, bottom=True), mount, pitch=55.0)
    dark = MD()
    dark.add(MD().cyl(0.0, 0.0, -4, 4, 11.5, 20, top=True, bottom=True), along(52), pitch=55.0)    # front ring
    dark.add(MD().cyl(0.0, 0.0, -3, 3, 11.5, 20, top=True, bottom=True), along(-46), pitch=55.0)   # rear ring
    dark.add(MD().cyl(0.0, 0.0, -7, 7, 3.2, 12, top=True, bottom=True), along(-63), pitch=55.0)    # eyepiece
    dark.add(MD().cyl(0.0, 0.0, -26, 26, 3.0, 12, top=True, bottom=True), along(14, 12), pitch=55.0)  # finder, seated on the tube
    dark.cyl(-33.0, 0.0, 40, 56, 12, 16)                              # counterweight below the hub
    return [("scope_legs", legs, "black"), ("scope_hub", hub, "steel"),
            ("scope_tube", tube, "stone"), ("scope_dark", dark, "black")]


def m_bench_east():
    """Stone bench along the east rail, 300 long (y), facing +x (the view): seat, a low back on the west
    side, black legs. Placed at the deck edge with its back to the lounge."""
    seat = MD().box(-22, 22, -150, 150, 42, 49, 1.5)
    back = MD()
    back.box(-22, -13, -150, 150, 49, 62, 1.0)
    back.box(-20, -14, -150, 150, 78, 92, 0.8)
    for sy in (-138.0, 138.0):
        back.box(-20, -14, sy - 3, sy + 3, 62, 78, 0.5)
    legs = MD()
    for sy in (-120.0, 120.0):
        legs.box(-18, 18, sy - 25, sy + 25, 0, 42, 1.0)
    return [("bench_seat", seat, "stone"), ("bench_back", back, "stone_mid"), ("bench_leg", legs, "black")]


def m_sign_panel():
    """Lit name panel over the bar: a 560 x 64 dark panel hung from the pavilion roof underside (local
    z 335) by two black rods. Length along x, faces local +-y."""
    panel = MD().box(-280, 280, -3, 3, -32, 32, 0.8)
    for sx in (-220.0, 220.0):
        panel.box(sx - 2, sx + 2, -2, 2, 32, 73, 0.4)                 # hanger rods up to z 335 from the panel centre
    return [("signpanel_bar", panel, "dark_stone")]


def m_roof_plant():
    """Low plant cabinet on the pavilion roof: painted grey cabinet 190 x 120 x 58 with dark louvre slats
    on its south face, a black fan on top behind cross bars."""
    cab = MD().box(-95, 95, -60, 60, 0, 58, 2.0)
    dark = MD()
    for z in (12.0, 24.0, 36.0):
        dark.box(-70, 70, -64, -59, z, z + 5, 0.4)                    # louvre slats proud of the south face
    dark.cyl(0.0, 0.0, 58, 66, 27, 20)                                # fan housing
    dark.bar((-27.0, 0.0, 66.0), (27.0, 0.0, 66.0), 2.0)
    dark.bar((0.0, -27.0, 66.0), (0.0, 27.0, 66.0), 2.0)
    return [("rplant_cab", cab, "plant"), ("rplant_dark", dark, "black")]


PARTS = {}


def build_pieces():
    """Every standard piece's meshes, as {piece: [(part key, mesh, material key)]}; bottle parts carry no
    material here (they are queued per colour at the back bar)."""
    specs = {
        "sofa": m_sofa(), "lounge_chair": m_lounge_chair(), "coffee_table": m_coffee_table(),
        "side_table": m_side_table(), "stool": m_stool(), "pot_big": m_pot_big(),
        "planter_long": m_planter_long(), "rug": m_rug(), "pendant": m_pendant(),
        "telescope": m_telescope(), "bench_east": m_bench_east(), "sign_panel": m_sign_panel(),
        "roof_plant": m_roof_plant(), "bottle": m_bottle(),
    }
    for ln in (560.0,):
        specs[f"bar{int(ln)}"] = m_bar_counter(ln)
    for ln in (520.0,):
        specs[f"backbar{int(ln)}"] = m_back_bar(ln)
    for piece, parts in specs.items():
        PARTS[piece] = [(k, mesh_of(k, md), mk) for k, md, mk in parts]
    log("meshes: " + ", ".join(f"{k} {v}" for k, v in sorted(MESH_TRIS.items())))
    return PARTS


def place(b, piece, x, y, z, yaw=0.0, s=1.0):
    """Queue every part of a piece at (x, y, z) with the piece's yaw."""
    for key, sm, mk in PARTS[piece]:
        mat = MAT[mk] if mk else None
        b.mesh(key, sm, mat, x, y, z, yaw, s, no_shadow=(mk in NO_SHADOW_MATS if mk else False))
    count(piece)


def place_shrub(b, x, y, z, s, rng):
    if MAT_OK.get("shrub"):
        b.mesh("shrub", SHRUB, None, x, y, z, rng.uniform(0, 360), s)
        count("shrub")


# ------------------------------------------------------------------ deck, rail and glass pavilion (per size)
def m_deck(w, d):
    """Paver deck for a w x d lounge: pale 110 cm pavers with 2 cm joints (tops z 12) on a dark sub-slab
    (z 0..6), and a dark border course 1 cm proud at the edge. Placed with its base on the roof slab."""
    pave = MD()
    nx = max(1, int(round(w / 110.0)))
    ny = max(1, int(round(d / 110.0)))
    pw, pd = w / nx, d / ny
    for i in range(nx):
        for j in range(ny):
            x0, y0 = -w / 2 + i * pw, -d / 2 + j * pd
            pave.box(x0 + 1, x0 + pw - 1, y0 + 1, y0 + pd - 1, 6, 12, 0.4)
    bord = MD()
    bw = 22.0
    bord.box(-w / 2, w / 2, -d / 2, -d / 2 + bw, 6, 13, 0.5)
    bord.box(-w / 2, w / 2, d / 2 - bw, d / 2, 6, 13, 0.5)
    bord.box(-w / 2, -w / 2 + bw, -d / 2 + bw, d / 2 - bw, 6, 13, 0.5)
    bord.box(w / 2 - bw, w / 2, -d / 2 + bw, d / 2 - bw, 6, 13, 0.5)
    sub = MD().box(-w / 2, w / 2, -d / 2, d / 2, 0, 6, 0.5)
    tag = f"{int(w)}x{int(d)}"
    return [(f"deck_pave{tag}", pave, "deck"), (f"deck_bord{tag}", bord, "deck_dark"),
            (f"deck_sub{tag}", sub, "deck_dark")]


def m_rail(w, d):
    """Glass balustrade round a w x d deck, inset 12 cm from the edge, placed on the border tops: posts, a
    shoe, glass panes and a steel top rail. The west edge (-x) has a 170 cm gate gap centred at y 0, aligned
    with the pavilion's west door, with a warm cap light at each side of the gap."""
    inset = 12.0
    hw, hd = w / 2 - inset, d / 2 - inset
    gw = 85.0
    runs = [
        ((-hw, -hd), (-hw, -gw)), ((-hw, gw), (-hw, hd)),          # west, with the gate gap
        ((-hw, hd), (hw, hd)), ((hw, hd), (hw, -hd)), ((hw, -hd), (-hw, -hd)),
    ]
    posts, shoe, top_rail, glass, caps = MD(), MD(), MD(), MD(), MD()
    placed_posts = set()

    def put_post(x, y):
        key = (round(x), round(y))
        if key not in placed_posts:
            posts.box(x - 3, x + 3, y - 3, y + 3, 0, 112, 0.6)
            placed_posts.add(key)

    for p0, p1 in runs:
        ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        if ln < 1.0:
            continue
        n = max(1, int(round(ln / 145.0)))
        pts = [(p0[0] + (p1[0] - p0[0]) * i / n, p0[1] + (p1[1] - p0[1]) * i / n) for i in range(n + 1)]
        for (x, y) in pts:
            put_post(x, y)
        for a, bb in zip(pts[:-1], pts[1:]):
            horiz = abs(bb[0] - a[0]) > abs(bb[1] - a[1])
            if horiz:
                x0, x1 = min(a[0], bb[0]) + 4, max(a[0], bb[0]) - 4
                if x1 - x0 < 4:
                    continue
                shoe.box(x0, x1, a[1] - 4, a[1] + 4, 0, 13, 0.5)
                top_rail.box(x0, x1, a[1] - 4.5, a[1] + 4.5, 106, 113, 0.8)
                glass.box(x0, x1, a[1] - 0.7, a[1] + 0.7, 13, 106, 0.3)
            else:
                y0, y1 = min(a[1], bb[1]) + 4, max(a[1], bb[1]) - 4
                if y1 - y0 < 4:
                    continue
                shoe.box(a[0] - 4, a[0] + 4, y0, y1, 0, 13, 0.5)
                top_rail.box(a[0] - 4.5, a[0] + 4.5, y0, y1, 106, 113, 0.8)
                glass.box(a[0] - 0.7, a[0] + 0.7, y0, y1, 13, 106, 0.3)
    for gy in (-gw, gw):                                            # gate posts with warm cap lights
        caps.box(-hw - 5, -hw + 5, gy - 5, gy + 5, 112, 120, 0.8)
    tag = f"{int(w)}x{int(d)}"
    return [(f"rail_post{tag}", posts, "black"), (f"rail_glass{tag}", glass, "glass"),
            (f"rail_shoe{tag}", shoe, "black"), (f"rail_top{tag}", top_rail, "steel"),
            (f"rail_cap{tag}", caps, "glow")]


def glass_rect(w, d):
    """The pavilion glass line on a w x d deck: an arrival strip 360 wide west of the west glass (inside
    the west rail gate), the glass box itself, and a telescope terrace 450 wide east of the east glass."""
    return -w / 2 + 360.0, w / 2 - 450.0, -d / 2 + 80.0, d / 2 - 80.0   # gx0, gx1, gy0, gy1


# glasshouse heights, over the deck top (z 0 = paver tops)
GH_HEAD_TOP = 335.0     # top of the head channel / underside of the roof slab
GH_ROOF_BOT = 335.0
GH_DOOR_TOP = 230.0     # clear height under a door header bar


def m_glasshouse(w, d):
    """The glass pavilion for a w x d deck, in the deck's local frame (base on the paver tops):
    - black metal: sill and head channels round every wall segment, mullion posts between sill and head,
      door header bars, sliding-door frames and handles' posts;
    - glass: panes between the mullions (13..312), header panes over the doors (bead bar to head), and the
      three slid-aside door panels (west panel slid north outside the west wall, east panels slid north
      and south outside the east wall, each running on a track outside the fixed glass);
    - stone_mid: the roof slab (27 thick) overhanging the glass by 50 cm on every side;
    - black: a fascia band under the roof edge, outside the glass;
    - steel: a coping strip on the roof slab top edge;
    - glow: a warm cove strip inside the head, round all four walls.
    Door gaps: west wall one 110 cm gap centred y 0 (aligned with the rail gate); east wall two 110 cm
    gaps centred y +/-190 into the telescope terrace."""
    gx0, gx1, gy0, gy1 = glass_rect(w, d)
    posts, glass, roof, fascia, coping, cove, handles = MD(), MD(), MD(), MD(), MD(), MD(), MD()
    seen_posts = set()

    def put_post(x, y, corner=False):
        key = (round(x), round(y))
        if key in seen_posts:
            return
        seen_posts.add(key)
        s = 5.0 if corner else 3.5
        posts.box(x - s, x + s, y - s, y + s, 12, 312, 0.6)

    def wall_h(y, x0, x1):
        """Sill/head/glass/mullions along y=const from x0 to x1 (a north or south wall segment)."""
        posts.box(x0, x1, y - 4, y + 4, 0, 12, 0.5)                  # sill channel (in the posts MD, black)
        posts.box(x0, x1, y - 4, y + 4, 312, GH_HEAD_TOP, 0.5)       # head channel
        n = max(1, int(round((x1 - x0) / 150.0)))
        pts = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
        for px in pts:
            put_post(px, y)
        for a, b in zip(pts[:-1], pts[1:]):
            glass.box(a + 6, b - 6, y - 0.7, y + 0.7, 13, 311, 0.3)

    def wall_v(x, y0, y1):
        """Sill/head/glass/mullions along x=const from y0 to y1 (a west or east wall segment)."""
        posts.box(x - 4, x + 4, y0, y1, 0, 12, 0.5)
        posts.box(x - 4, x + 4, y0, y1, 312, GH_HEAD_TOP, 0.5)
        n = max(1, int(round((y1 - y0) / 150.0)))
        pts = [y0 + (y1 - y0) * i / n for i in range(n + 1)]
        for py in pts:
            put_post(x, py)
        for a, b in zip(pts[:-1], pts[1:]):
            glass.box(x - 0.7, x + 0.7, a + 6, b - 6, 13, 311, 0.3)

    def header_v(x, ya, yb):
        """Over a door gap in a vertical wall: the bead bar at the gap top, a glass header pane above it
        butted to the head channel, and the head channel itself continued across the gap (without it the
        slot between the header glass top and the roof slab would stand open)."""
        glass.box(x - 0.7, x + 0.7, ya + 4, yb - 4, GH_DOOR_TOP + 2, 312, 0.3)
        posts.box(x - 4, x + 4, ya, yb, GH_DOOR_TOP - 10, GH_DOOR_TOP + 2, 0.5)
        posts.box(x - 4, x + 4, ya, yb, 312, GH_HEAD_TOP, 0.5)

    # north and south walls (full length, no doors)
    wall_h(gy1, gx0, gx1)
    wall_h(gy0, gx0, gx1)
    # west wall: one door gap centred y 0 (segments to y -55 and from +55), header over the gap
    wall_v(gx0, gy0, -55.0)
    wall_v(gx0, 55.0, gy1)
    header_v(gx0, -55.0, 55.0)
    # east wall: two door gaps centred y +/-190, 110 wide each; segments between and beside them
    wall_v(gx1, gy0, -245.0)
    wall_v(gx1, -135.0, 135.0)
    wall_v(gx1, 245.0, gy1)
    header_v(gx1, -245.0, -135.0)
    header_v(gx1, 135.0, 245.0)
    # corner posts, once each, heavier than the mullions
    for (cx_, cy_) in ((gx0, gy0), (gx0, gy1), (gx1, gy0), (gx1, gy1)):
        seen_posts.discard((round(cx_), round(cy_)))
        put_post(cx_, cy_, corner=True)
    # door gap edge posts (the sliding doors close against these; heavier than mullions)
    for (px, py) in ((gx0, -55.0), (gx0, 55.0), (gx1, -245.0), (gx1, -135.0), (gx1, 135.0), (gx1, 245.0)):
        seen_posts.discard((round(px), round(py)))
        s = 5.0
        posts.box(px - s, px + s, py - s, py + s, 12, 312, 0.6)
        seen_posts.add((round(px), round(py)))
    # slid-aside door panels: framed glass panes offset outside the fixed glass on their tracks
    def door_panel_v(x, yc, side, lead):
        """A 110 wide framed glass panel in a vertical wall, centred at yc, slid aside outside the wall.
        `side` is the wall's outward direction (-1 west wall, +1 east wall); the pull handle stands on the
        outer face at the leading edge (`lead` -1 = south edge, +1 = north edge, the edge facing the gap)."""
        posts.box(x - 3, x + 3, yc - 55, yc - 49, 10, 312, 0.5)
        posts.box(x - 3, x + 3, yc + 49, yc + 55, 10, 312, 0.5)
        posts.box(x - 3, x + 3, yc - 55, yc + 55, 10, 20, 0.5)
        posts.box(x - 3, x + 3, yc - 55, yc + 55, 300, 312, 0.5)
        glass.box(x - 0.7, x + 0.7, yc - 49, yc + 49, 20, 300, 0.3)
        hx0, hx1 = (x - 5, x - 3) if side < 0 else (x + 3, x + 5)
        hy0, hy1 = (yc - 48, yc - 44) if lead < 0 else (yc + 44, yc + 48)
        handles.box(hx0, hx1, hy0, hy1, 95, 135, 0.4)

    door_panel_v(gx0 - 9.0, 110.0, -1, -1)    # west door slid north, outside the west wall
    door_panel_v(gx1 + 9.0, 300.0, 1, -1)     # east north door slid north, leading edge south
    door_panel_v(gx1 + 9.0, -300.0, 1, 1)     # east south door slid south, leading edge north
    # roof slab, fascia under its edge, coping on its top edge (butted at the corners)
    roof.box(gx0 - 50, gx1 + 50, gy0 - 50, gy1 + 50, GH_ROOF_BOT, GH_ROOF_BOT + 27, 1.5)
    fascia.box(gx0 - 50, gx1 + 50, gy1 + 38, gy1 + 50, 300, GH_ROOF_BOT, 0.8)
    fascia.box(gx0 - 50, gx1 + 50, gy0 - 50, gy0 - 38, 300, GH_ROOF_BOT, 0.8)
    fascia.box(gx0 - 50, gx0 - 38, gy0 + 50, gy1 - 50, 300, GH_ROOF_BOT, 0.8)
    fascia.box(gx1 + 38, gx1 + 50, gy0 + 50, gy1 - 50, 300, GH_ROOF_BOT, 0.8)
    coping.box(gx0 - 50, gx1 + 50, gy1 + 38, gy1 + 50, GH_ROOF_BOT + 27, GH_ROOF_BOT + 33, 0.6)
    coping.box(gx0 - 50, gx1 + 50, gy0 - 50, gy0 - 38, GH_ROOF_BOT + 27, GH_ROOF_BOT + 33, 0.6)
    coping.box(gx0 - 50, gx0 - 38, gy0 + 50, gy1 - 50, GH_ROOF_BOT + 27, GH_ROOF_BOT + 33, 0.6)
    coping.box(gx1 + 38, gx1 + 50, gy0 + 50, gy1 - 50, GH_ROOF_BOT + 27, GH_ROOF_BOT + 33, 0.6)
    # warm cove pelmet inside the head channel: a 33 tall glow band whose outer face is against the head
    # channel and whose top touches the roof slab underside, round all four walls, butted at corners
    cove.box(gx0 + 8, gx1 - 8, gy1 - 8, gy1 - 4, 302, GH_HEAD_TOP, 0.4)
    cove.box(gx0 + 8, gx1 - 8, gy0 + 4, gy0 + 8, 302, GH_HEAD_TOP, 0.4)
    cove.box(gx0 + 4, gx0 + 8, gy0 + 8, gy1 - 8, 302, GH_HEAD_TOP, 0.4)
    cove.box(gx1 - 8, gx1 - 4, gy0 + 8, gy1 - 8, 302, GH_HEAD_TOP, 0.4)
    tag = f"{int(w)}x{int(d)}"
    return [(f"gh_post{tag}", posts, "black"), (f"gh_glass{tag}", glass, "glass"),
            (f"gh_roof{tag}", roof, "stone_mid"), (f"gh_fascia{tag}", fascia, "black"),
            (f"gh_coping{tag}", coping, "steel"), (f"gh_cove{tag}", cove, "glow"),
            (f"gh_handle{tag}", handles, "steel")]


SIZE_PARTS = {}


def size_parts(w, d):
    """Per-size parts (deck, rail, glasshouse) for a w x d lounge, cached."""
    key = (w, d)
    if key not in SIZE_PARTS:
        out = {}
        for piece, parts in (("deck", m_deck(w, d)), ("rail", m_rail(w, d)),
                             ("glasshouse", m_glasshouse(w, d))):
            out[piece] = [(k, mesh_of(k, md), mk) for k, md, mk in parts]
        SIZE_PARTS[key] = out
    return SIZE_PARTS[key]


def place_parts(b, parts, x, y, z, yaw=0.0):
    for key, sm, mk in parts:
        mat = MAT[mk] if mk else None
        b.mesh(key, sm, mat, x, y, z, yaw, 1.0, no_shadow=(mk in NO_SHADOW_MATS if mk else False))


# ------------------------------------------------------------------ lounge layout
# Local lounge frame: deck centred on (0, 0), w along x (east, toward the bay / down the Strip), d along y.
# The deck top is zroof + DECK_TOP; the pavilion and its furniture stand on the paver tops. All positions
# are anchored to the glass line and the east terrace, so the gaps between pieces are checked for every
# size by venue_layout() before any spot is searched: a size whose pieces would touch, cross the rail line
# or not fit inside the glass is rejected outright.
def venue_layout(w, d):
    """Local layout for a w x d sky lounge. Returns (layout dict, "") or (None, reason)."""
    if w < 1350.0 or d < 950.0:
        return None, f"deck {w:.0f} x {d:.0f} cm is under the 13.5 m x 9.5 m minimum for this lounge"
    hw, hd = w / 2.0, d / 2.0
    gx0, gx1, gy0, gy1 = glass_rect(w, d)
    if gx1 - gx0 < 620.0 or gy1 - gy0 < 760.0:
        return None, f"glass box {(gx1 - gx0):.0f} x {(gy1 - gy0):.0f} cm is too small for the bar and lounge group"
    rects = []

    def rect(name, lx, ly, hx, hy):
        rects.append((name, lx - hx, lx + hx, ly - hy, ly + hy))

    # bar along the north glass: back-bar against the glass, counter in front (south), stools facing north
    bar_cx = gx0 + 330.0
    by_back, by_counter, by_stool = gy1 - 35.0, gy1 - 180.0, gy1 - 285.0
    rect("backbar", bar_cx, by_back, 260.0, 20.0)
    rect("counter", bar_cx, by_counter, 292.0, 46.0)               # the stone top, widest part of the bar
    stool_xs = [bar_cx - 160.0, bar_cx, bar_cx + 160.0]
    for i, sx in enumerate(stool_xs):
        rect(f"stool{i}", sx, by_stool, 30.0, 30.0)
    # south lounge group on the rug: sofa facing east, coffee table, two chairs facing it (west)
    sofa = (gx0 + 200.0, -hd + 320.0)
    coffee = (gx0 + 350.0, -hd + 320.0)
    chairs = [(gx0 + 500.0, -hd + 320.0), (gx0 + 500.0, -hd + 540.0)]
    rect("sofa", sofa[0], sofa[1], 48.0, 108.0)
    rect("coffee", coffee[0], coffee[1], 34.0, 65.0)
    for i, (lx, ly) in enumerate(chairs):
        rect(f"lounge{i}", lx, ly, 48.0, 45.0)
    rect("side_table", chairs[0][0], -hd + 430.0, 32.0, 32.0)     # between the two chairs
    # arrival pots flanking the west door, inside the rail gate (the centre stays clear to walk through)
    pots = [(-hw + 180.0, 270.0), (-hw + 180.0, -270.0)]
    for i, (px, py) in enumerate(pots):
        rect(f"pot{i}", px, py, 72.0, 72.0)
    # telescope terrace (east of the east glass): two telescopes, the bench, a side table, edge planters
    scopes = [(hw - 190.0, hd - 270.0), (hw - 190.0, -(hd - 270.0))]
    for i, (lx, ly) in enumerate(scopes):
        rect(f"scope{i}", lx, ly, 95.0, 95.0)
    rect("bench", hw - 95.0, 0.0, 25.0, 155.0)
    rect("terrace_table", hw - 330.0, 0.0, 32.0, 32.0)
    rect("planter_n", hw - 230.0, hd - 100.0, 123.0, 30.0)
    rect("planter_s", hw - 230.0, -(hd - 100.0), 123.0, 30.0)
    # bounds: everything inside the rail line (12 cm inset from the deck edge)
    for (name, x0, x1, y0, y1) in rects:
        if x0 < -hw + 12.0 or x1 > hw - 12.0 or y0 < -hd + 12.0 or y1 > hd - 12.0:
            return None, f"{name} crosses the rail line on a {w:.0f} x {d:.0f} cm deck"
    for i in range(len(rects)):
        for j in range(i + 1, len(rects)):
            a, bb = rects[i], rects[j]
            if a[1] < bb[2] and bb[1] < a[2] and a[3] < bb[4] and bb[3] < a[4]:
                return None, f"{a[0]} overlaps {bb[0]} on a {w:.0f} x {d:.0f} cm deck"
    lay = {
        "w": w, "d": d, "hw": hw, "hd": hd, "gx0": gx0, "gx1": gx1, "gy0": gy0, "gy1": gy1,
        "bar_cx": bar_cx, "by_back": by_back, "by_counter": by_counter, "by_stool": by_stool,
        "stool_xs": stool_xs, "sofa": sofa, "coffee": coffee, "chairs": chairs,
        "side_table": (chairs[0][0], -hd + 430.0), "pots": pots, "scopes": scopes,
        "bench": (hw - 95.0, 0.0), "terrace_table": (hw - 330.0, 0.0),
        "planters": [(hw - 230.0, hd - 100.0), (hw - 230.0, -(hd - 100.0))],
        "rug": (gx0 + 350.0, -hd + 400.0),
    }
    return lay, ""


# ------------------------------------------------------------------ lounge builder
def build_lounge(b, cx, cy, zroof, lay, idx, name, rng):
    """Queue one sky lounge's meshes into b at (cx, cy) on the roof at zroof. Returns (texts, lights) for
    the caller to spawn once this lounge's batch has merged cleanly."""
    w, d = lay["w"], lay["d"]
    zdeck = zroof + DECK_TOP
    sp = size_parts(w, d)
    place_parts(b, sp["deck"], cx, cy, zroof, 0.0)
    count("deck")
    place_parts(b, sp["rail"], cx, cy, zroof + 13.0, 0.0)
    count("rail")
    place_parts(b, sp["glasshouse"], cx, cy, zdeck, 0.0)
    count("glasshouse")
    # low plant cabinet on the pavilion roof, north-west end of the roof slab
    place(b, "roof_plant", cx + lay["gx0"] + 180.0, cy + lay["gy1"] - 180.0, zdeck + PAV_ROOF_TOP, 0.0)

    # bar, north wall: back-bar and counter turned 180 so their fronts face south into the room,
    # stools south of the counter facing north to it, bottles on the shelves and on the counter top
    place(b, "backbar520", cx + lay["bar_cx"], cy + lay["by_back"], zdeck, 180.0)
    place(b, "bar560", cx + lay["bar_cx"], cy + lay["by_counter"], zdeck, 180.0)
    for sx in lay["stool_xs"]:
        place(b, "stool", cx + sx, cy + lay["by_stool"], zdeck, 90.0)
    sm_bottle = PARTS["bottle"][0][1]
    nb = 13
    for shelf_top in (62.0, 112.0, 162.0):
        for i in range(nb):
            lx = -190.0 + 380.0 * (i + 0.5) / nb + rng.uniform(-5, 5)
            wx, wy = local(cx + lay["bar_cx"], cy + lay["by_back"], 180.0, lx, 0.0)
            mk = ("bottle_teal", "bottle_green", "bottle_clear")[rng.randrange(3)]
            b.mesh("bottle", sm_bottle, MAT[mk], wx, wy, zdeck + shelf_top,
                   rng.uniform(0, 360), rng.uniform(0.9, 1.1), no_shadow=True)
        count("bottle_row", nb)
    for off in (-240.0, -80.0, 80.0, 240.0):                         # bottles on the counter top, between the pendants
        mk = ("bottle_teal", "bottle_green", "bottle_clear")[rng.randrange(3)]
        b.mesh("bottle", sm_bottle, MAT[mk], cx + lay["bar_cx"] + off,
               cy + lay["by_counter"], zdeck + 111.0, rng.uniform(0, 360), 1.0, no_shadow=True)
    count("bottle_row", 4)
    # lit name panel hung from the pavilion roof over the back-bar, lettering facing south into the room
    place(b, "sign_panel", cx + lay["bar_cx"], cy + lay["gy1"] - 12.0, zdeck + 262.0, 0.0)
    # globe pendants over the bar stools and over the lounge coffee table, raised 25 cm (the stem then
    # ends inside the pavilion roof slab): globes 193 over the deck, about 80 over the bar top and clear
    # of a standing person's head over the coffee table
    for sx in lay["stool_xs"]:
        place(b, "pendant", cx + sx, cy + lay["by_counter"], zdeck + 25.0, 0.0)
    place(b, "pendant", cx + lay["coffee"][0], cy + lay["coffee"][1], zdeck + 25.0, 0.0)

    # south lounge group on the rug (furniture stands on the rug top, deck + 2)
    place(b, "rug", cx + lay["rug"][0], cy + lay["rug"][1], zdeck, 0.0)
    place(b, "sofa", cx + lay["sofa"][0], cy + lay["sofa"][1], zdeck + 2.0, 0.0)
    place(b, "coffee_table", cx + lay["coffee"][0], cy + lay["coffee"][1], zdeck + 2.0, 90.0)
    for (lx, ly) in lay["chairs"]:
        place(b, "lounge_chair", cx + lx, cy + ly, zdeck + 2.0, 180.0)
    place(b, "side_table", cx + lay["side_table"][0], cy + lay["side_table"][1], zdeck + 2.0, 0.0)
    # arrival pots flanking the west door, shrubs on their soil
    for (px, py) in lay["pots"]:
        place(b, "pot_big", cx + px, cy + py, zdeck, rng.uniform(0, 360))
        place_shrub(b, cx + px + rng.uniform(-12, 12), cy + py + rng.uniform(-12, 12),
                    zdeck + POT_SOIL_TOP, rng.uniform(0.75, 0.95), rng)
        place_shrub(b, cx + px + rng.uniform(-30, 30), cy + py + rng.uniform(-30, 30),
                    zdeck + POT_SOIL_TOP + 55.0, rng.uniform(0.55, 0.70), rng)

    # telescope terrace: telescopes tilted east, the rail bench facing out, a side table between the
    # telescopes, long planters with shrubs on the north and south edges
    for (lx, ly) in lay["scopes"]:
        place(b, "telescope", cx + lx, cy + ly, zdeck, 0.0)
    place(b, "bench_east", cx + lay["bench"][0], cy + lay["bench"][1], zdeck, 0.0)
    place(b, "side_table", cx + lay["terrace_table"][0], cy + lay["terrace_table"][1], zdeck, 0.0)
    for (px, py) in lay["planters"]:
        place(b, "planter_long", cx + px, cy + py, zdeck, 0.0)
        for off in (-70.0, 0.0, 70.0):
            place_shrub(b, cx + px + off, cy + py, zdeck + 54.0, rng.uniform(0.46, 0.56), rng)

    texts = [(f"sign{idx}", name, cx + lay["bar_cx"], cy + lay["gy1"] - 19.0, zdeck + 262.0, -90.0, 40.0)]
    lights = [
        (f"bar{idx}", cx + lay["bar_cx"], cy + lay["by_stool"] - 40.0, zdeck + 230.0, 70.0, 900.0, 2700.0),
        (f"lounge{idx}", cx + lay["coffee"][0], cy + lay["coffee"][1], zdeck + 240.0, 60.0, 950.0, 2700.0),
        (f"terrace{idx}", cx + lay["hw"] - 260.0, cy, zdeck + 250.0, 50.0, 850.0, 2700.0),
    ]
    return texts, lights


# ------------------------------------------------------------------ roof finding (city_rooftops.py's method)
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
    World Partition HLOD stand-ins and hidden actors; this job's own pieces are all destroyed at the start and
    only spawned at the end."""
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


def strip_block(x, y):
    """The south-district block (columns A-D, rows S4/S5) holding (x, y), or a 90 m grid cell name outside
    them. Strip hotels are district-wide ISM actors, so (block, height) is the roof identity there."""
    col = row = None
    for c, (x0, x1) in OP.ALL_COLS.items():
        if x0 <= x <= x1:
            col = c
            break
    for rname in ("S4", "S5"):
        y0, y1 = OP.ALL_ROWS[rname]
        if y0 <= y <= y1:
            row = rname
            break
    if col in ("A", "B", "C", "D") and row is not None:
        return f"{col}-{row}"
    return f"cell{int(x // 9000)}r{int(y // 9000)}"


def roof_kind(label, area):
    """'real'/'towx' downtown, 'strip' on the Strip, else None."""
    if area == "strip":
        return "strip" if label.startswith(STRIP_PREFIXES) else None
    if label.startswith(REAL_PREFIXES) and ROOF_SURFACE.search(label):
        return "real"
    if label.startswith("towx_") and "beacon" not in label.lower():
        return "towx"
    return None


def block_tag(label):
    """towx_B_N2_p0 -> B_N2 (the block tag inside a generated tower's label)."""
    rest = label[5:]
    return rest.split("_p")[0] if "_p" in rest else rest


def host_match(who, cluster, x, y):
    """True when a trace hit on `who` at (x, y) is the cluster host's own roof surface."""
    if cluster["kind"] == "real":
        return roof_kind(who, "downtown") == "real" and who[:4] == cluster["label"][:4]
    if cluster["kind"] == "towx":
        return who.startswith("towx_") and block_tag(who) == cluster["tag"]
    return who.startswith(STRIP_PREFIXES) and strip_block(x, y) == cluster["block"]


def host_key(cluster):
    """One lounge per host building: the real building's slab base, the tower's block tag, or the Strip
    block (a Strip hotel gets one lounge however many tier terraces it has)."""
    if cluster["kind"] == "real":
        return cluster["label"].split("_rooftop")[0]
    if cluster["kind"] == "towx":
        return "towx_" + cluster["tag"]
    return "strip_" + cluster["block"]


def scan_area(clear, area):
    """Flat tall-roof points in one area, clustered by host and height. Returns roof clusters sorted tallest
    first, each with a bounding box expanded by one lattice step (a flat point's roof extends past the sample)."""
    clusters = {}
    if area == "downtown":
        bands = [(-37500.0, 25500.0)]
        x0, x1, step, roof_min = -55330.0, -7330.0, STEP_DT, ROOF_MIN_DT
    else:
        bands = [(OP.ALL_ROWS["S4"][0], OP.ALL_ROWS["S4"][1]), (OP.ALL_ROWS["S5"][0], OP.ALL_ROWS["S5"][1])]
        x0, x1, step, roof_min = -52330.0, -7330.0, STEP_STRIP, ROOF_MIN_STRIP
    nx = int((x1 - x0) / step)
    for (y0, y1) in bands:
        ny = int((y1 - y0) / step)
        for i in range(nx):
            x = x0 + (i + 0.5) * step
            for j in range(ny):
                y = y0 + (j + 0.5) * step
                z, who = roof_at(clear, x, y)
                if z is None or z < CP.G + roof_min:
                    continue
                kind = roof_kind(who, area)
                if kind is None:
                    continue
                probe = {"kind": kind, "label": who,
                         "tag": block_tag(who) if kind == "towx" else "",
                         "block": strip_block(x, y) if kind == "strip" else ""}
                good = 0
                for k in range(8):
                    a = math.radians(k * 45.0)
                    xn, yn = x + FLAT_R * math.cos(a), y + FLAT_R * math.sin(a)
                    zn, wn = roof_at(clear, xn, yn)
                    if zn is not None and abs(zn - z) <= FLAT_TOL and host_match(wn, probe, xn, yn):
                        good += 1
                if good < FLAT_NEED:
                    continue
                if kind == "strip":
                    ckey = (probe["block"], kind, int(round(z / 100.0)))
                else:
                    ckey = (who, kind, int(round(z / 100.0)))
                c = clusters.setdefault(ckey, {"label": who, "kind": kind, "area": area,
                                                "tag": probe["tag"], "block": probe["block"],
                                                "zs": [], "pts": [], "step": step})
                c["zs"].append(z)
                c["pts"].append((x, y))
    out = []
    for c in clusters.values():
        xs = [p[0] for p in c["pts"]]
        ys = [p[1] for p in c["pts"]]
        zs = sorted(c["zs"])
        c["z"] = zs[len(zs) // 2]
        c["bbox"] = (min(xs) - c["step"], max(xs) + c["step"], min(ys) - c["step"], max(ys) + c["step"])
        c["npts"] = len(c["pts"])
        c["bbox_area"] = (c["bbox"][1] - c["bbox"][0]) * (c["bbox"][3] - c["bbox"][2])
        out.append(c)
    out.sort(key=lambda c: (-c["z"], -c["bbox_area"], c["label"]))
    log(f"{area} roof clusters: {len(out)} flat tall roof planes taken tallest first")
    for c in out[:20]:
        bb = c["bbox"]
        log(f"  roof {c['label']} [{c['kind']}] z {c['z']:.0f} ({(c['z'] - CP.G) / 100:.0f} m over G), "
            f"{(bb[1] - bb[0]) / 100:.0f} x {(bb[3] - bb[2]) / 100:.0f} m traced, {c['npts']} flat points")
    return out


def dressed_on_roof(cluster):
    """A piece another job dressed this roof plane with (its box within the traced roof bbox, grown 12 m, at
    roof level), or None. Such a roof is already dressed, so the whole plane is skipped."""
    bb = cluster["bbox"]
    x0, x1, y0, y1 = bb[0] - 1200.0, bb[1] + 1200.0, bb[2] - 1200.0, bb[3] + 1200.0
    z0, z1 = cluster["z"] - 100.0, cluster["z"] + 1200.0
    for (box, label) in DressedBox:
        if box[0] < x1 and x0 < box[1] and box[2] < y1 and y0 < box[3] and box[4] < z1 and z0 < box[5]:
            return label
    return None


def dressed_near(x0, x1, y0, y1, z):
    """A dressed-roof piece within 3 m of the lounge footprint (at deck height), or None."""
    for (box, label) in DressedBox:
        if box[0] < x1 + MARGIN and x0 - MARGIN < box[1] and box[2] < y1 + MARGIN and y0 - MARGIN < box[3] \
                and box[4] < z + CHECK_H and z < box[5]:
            return label
    return None


def clearance_ok(clear, cluster, cx, cy, z, w, d):
    """The 3 m clearance check over the lounge box. For a real building's slab and a Strip hotel this is a
    literal Clearance.is_clear(). For a generated tower, only the host tower's own pieces may block (its
    whole-tower bounding box covers its own roof; hang_rooftops.py and obs_deck.py make the same exception)
    - every other actor still blocks, and the protected areas / bay water always block."""
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2
    if cluster["kind"] in ("real", "strip"):
        return clear.is_clear(x0, x1, y0, y1, z + 1, z + CHECK_H, margin=MARGIN, what=""), ""
    why = clear.blocked_by(x0, x1, y0, y1, z + 1, z + CHECK_H, margin=MARGIN)
    if why is None:
        return True, ""
    if why.startswith("protected"):
        return False, why
    tag = cluster["tag"]
    try:
        hits = clear._hits((x0, x1, y0, y1, z + 1, z + CHECK_H), MARGIN)  # noqa: SLF001 - see hang_rooftops precedent
        labels = {clear.boxes[i][1] for i in hits if clear.boxes[i][0] is not None}
    except Exception as e:  # noqa: BLE001
        return False, f"towx exception unavailable ({e}); first blocker {why}"
    bad = sorted(lb for lb in labels
                 if not lb.startswith("towx_beacon")
                 and not (lb.startswith("towx_") and block_tag(lb) == tag))
    if bad:
        return False, bad[0]
    return True, ""


def support_ok(clear, cluster, cx, cy, z, w, d):
    """Dense trace grid over the lounge: every sample must land on the host roof at the one height. For towx_
    towers a ring 2 m outside the deck is sampled too, so same-mesh clutter (penthouse, parapet, crane base)
    just outside the rail also rejects the spot (the 3 m margin cannot see inside one mesh)."""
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
        if zn is None or abs(zn - z) > FLAT_TOL or not host_match(who, cluster, gx, gy):
            return False, (gx, gy, zn, who)
    return True, None


def try_spot(clear, cluster, w, d, tries=20):
    """Search centre-out inside the traced flat area for one validated lounge spot. Returns (cx, cy) or None."""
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
    # Existing assets first: the storefront glass and the pack shrub must be known-good before anything is
    # destroyed (both are optional with a fallback, but the check itself is logged either way).
    glass_ok = unreal.EditorAssetLibrary.does_asset_exist(GLASS_EXISTING)
    log(f"existing glass {GLASS_EXISTING}: {'found' if glass_ok else 'NOT found (own dark glass fallback)'}")
    log(f"existing shrub {SHRUB}: {'found' if unreal.EditorAssetLibrary.does_asset_exist(SHRUB) else 'NOT found (soil only)'}")
    # Own materials and meshes before the destroy, so a failure here leaves any old lounges standing.
    build_materials()
    build_pieces()
    # Layouts are pure arithmetic; validate every size once here and log the rejects, not once per roof.
    layouts = []
    for (w, d) in SIZES:
        lay, why = venue_layout(w, d)
        if lay is None:
            log(f"  layout {w:.0f} x {d:.0f} cm rejected: {why}")
        else:
            layouts.append((w, d, lay))
    if not layouts:
        raise RuntimeError("no lounge size passed its own layout check; nothing can be built")

    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")

    clear = CC.Clearance(own_prefix=P, log=log)
    _IGN[:] = hidden_actors()
    log(f"roof traces look through {len(_IGN)} hidden actors (and HLOD stand-ins)")
    DressedBox.extend((box, who) for (box, who) in clear.boxes
                      if box is not None and who.startswith(DRESSED_PREFIXES))
    log(f"dressed-roof pieces to keep clear of: {len(DressedBox)}")

    b = Batch()
    centres = []
    used_hosts = set()
    lounge_no = [0]

    def build_area(clusters, area, max_n, names):
        built = 0
        dressed_skip = 0
        for cluster in clusters:
            if built >= max_n:
                break
            bb = cluster["bbox"]
            bw, bh = bb[1] - bb[0], bb[3] - bb[2]
            if bw < 1500.0 or bh < 1100.0:
                continue
            hk = host_key(cluster)
            if hk in used_hosts:
                continue
            bmx, bmy = (bb[0] + bb[1]) / 2, (bb[2] + bb[3]) / 2
            if any(math.hypot(bmx - px, bmy - py) < MIN_SEP for (px, py) in centres):
                continue
            on = dressed_on_roof(cluster)
            if on is not None:
                dressed_skip += 1
                log(f"  roof {cluster['label']} at z {cluster['z']:.0f} already dressed ({on}): skipped whole")
                continue
            found = None
            for (w, d, lay) in layouts:
                spot = try_spot(clear, cluster, w, d)
                if spot:
                    found = (w, d, lay, spot[0], spot[1])
                    break
            if not found:
                log(f"no validated lounge spot on roof {cluster['label']} at z {cluster['z']:.0f}: skipped")
                SKIPPED[0] += 1
                continue
            w, d, lay, gx, gy = found
            idx = lounge_no[0] + 1
            name = names[built % len(names)]
            # claim the lounge box before building, so a later lounge cannot overlap it
            clear.claim(gx - w / 2, gx + w / 2, gy - d / 2, gy + d / 2,
                        cluster["z"] + 1, cluster["z"] + CHECK_H)
            vb = Batch()
            rng = random.Random(SEED + lounge_no[0] * 977)
            saved_counts = dict(placed)
            try:
                got = build_lounge(vb, gx, gy, cluster["z"], lay, idx, name, rng)
            except Exception as e:  # noqa: BLE001
                log(f"lounge on {cluster['label']} failed ({e}); its queued pieces were dropped\n"
                    f"{traceback.format_exc()[-1200:]}")
                got = None
            if not got:
                placed.clear()
                placed.update(saved_counts)
                SKIPPED[0] += 1
                continue
            texts, lights_ = got
            b.merge(vb)
            for (lab, txt, tx, ty, tz, tyaw, tsize) in texts:
                spawn_text(lab, txt, tx, ty, tz, tyaw, tsize)
            for (lab, lx, ly, lz, cd, rad, temp) in lights_:
                point_light(lab, lx, ly, lz, cd, rad, temp)
            lounge_no[0] += 1
            built += 1
            used_hosts.add(hk)
            centres.append((gx, gy))
            count("lounge_built")
            log(f"{area} lounge {built}: '{name}' ({w / 100:.0f} x {d / 100:.0f} m) on "
                f"{cluster['label']} roof at ({gx:.0f},{gy:.0f},{cluster['z']:.0f}), "
                f"{(cluster['z'] - CP.G) / 100:.0f} m over G")
        log(f"{area}: {built} lounges built ({dressed_skip} roof planes already dressed, skipped whole)")
        return built

    dt_clusters = scan_area(clear, "downtown")
    built_dt = build_area(dt_clusters, "downtown", MAX_DT, DT_NAMES)
    strip_clusters = scan_area(clear, "strip")
    built_strip = build_area(strip_clusters, "strip", MAX_STRIP, STRIP_NAMES)

    b.flush()
    log("placed counts: " + (", ".join(f"{k} {v}" for k, v in sorted(placed.items())) or "nothing"))
    if built_dt < 2:
        log(f"WARNING: only {built_dt} downtown lounges validated (target up to {MAX_DT} on the tallest towers)")
    if built_strip < 1:
        log("WARNING: no Strip lounge validated (no flat free Strip hotel roof at 75 m+ passed every check); "
            "downtown lounges still built where they validated")
    log(f"lounges built: {built_dt} downtown + {built_strip} Strip (target up to {MAX_DT} + {MAX_STRIP})")
    log(f"skipped {SKIPPED[0]} roofs/spots that were not clear or not validated; "
        f"clearance skipped {clear.skipped} spot checks")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
