"""par_rooftop_bbq_terraces: rooftop grill terraces on the apartment towers (job 777).

SWARM.md job 777, word for word:
"Rooftop grill terraces on the apartment towers: big shared grills, long tables, fire bowls, a bar and city views" | `prbqx_` | `City/Paradise/RooftopGrills`

Rules that govern it (SWARM.md, "Passes on 712-751 and paradise layer 7 (759-796, Dec 13)"):
additions only, your own prefix and folder, `city_clear.Clearance` before every piece, stand on
`clear.ground(x, y)` / the traced roof, skip and log where that finds nothing usable, invented
names, no people, no real brands, no browns on furniture, never Ryan's tower, clear of every
earlier job's pieces. Rooftop rule carried over from the earlier rooftop jobs: only flat free
roofs at least 12 m x 12 m and at least 15 m up, found the way `city_rooftops.py` finds roofs,
kept 4 m clear of rooftop plant, cranes, helipads and hatches.

What it builds (prefix prbqx_, folder City/Paradise/RooftopGrills, two own materials in
/Game/City/Paradise/RooftopGrills, everything else existing materials):
- Up to eight grill terraces, one roof plane each, at least 120 m apart centre to centre. Each
  venue (19x13 m down to 15x11 m, either orientation): a plank deck on a dark sub-slab with a
  stone border course (composite boards in pale grey: the no-browns rule wins over a brown
  timber finish), a glass balustrade round the edge with a gate gap in the west rail, two big
  shared grill stations (black steel body, ember bed, grate bars, hood on posts with a chimney,
  side shelves, utensil rail), two long communal tables with benches on both sides facing the
  view, two round fire bowls on stands between the tables and the east rail, a drinks counter
  with stools along the south edge, long planters along the north rail and planter boxes with
  palms at the east corners, festoon poles with sagging string-light wires and warm bulbs round
  the deck, a lit invented-name sign on posts over the counter, and three shadowless warm point
  lights. All meshes generated here at run time (the city_rooftops.py raw-mesh machinery copied
  in, nothing imported across jobs); no engine primitives.
- Where the roofs are (nothing guessed): a 8 m lattice of downward traces past World Partition
  HLOD stand-ins and hidden actors, over the downtown grid (city_plan's x -55330..-7330,
  y -37500..25500) and every block in outskirts_plan.DISTRICTS (rings 1-3). A point counts only
  on a bare apartment roof slab: the real downtown buildings' own "_rooftop" slab (hqk_/
  bldk_/entx_, city_rooftops.py's rule), or a district apartment building's roof/slab surface
  with no dressed top word, at least 15 m over street datum G, flat against its eight
  neighbours, grouped into connected planes per host actor. Generated towx_ towers are left
  out (their roofs are already finished by city_towers/city_rooftops); the bay pads are left
  out (city_clear's protected WATER rectangles refuse them).
- A roof plane another job has already dressed is skipped whole: any hangout, amenity,
  night-light, paradise or city_rooftops piece (their prefixes are read from the Clearance
  scan) within 4 m of a candidate spot rejects it, and the 4 m Clearance margin itself keeps
  plant, parapets, cores and hatches clear. A spot is searched centre-out and accepted only
  when a dense trace grid over the whole deck plus a 2 m ring outside it lands on that one
  host slab at the one height. The validated box is claimed before anything is built.
  Everything not validated is skipped and logged.
- Additions only. Destroys only its own prbqx_ actors at the start (re-running is safe).
  Removes: nothing, hides nothing. Instanced: one actor per part across the whole job.

Run in the live editor (PC session only):
    py "Scripts/par_rooftop_bbq_terraces.py"
Log: par_rooftop_bbq_terraces.txt next to this script.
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
import outskirts_plan as OP  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "prbqx_"
FOLDER = "City/Paradise/RooftopGrills"
ASSETS = "/Game/City/Paradise/RooftopGrills"

SHRUB = "/Game/Exterior/Props/SM_ext_shrub"
PALM = "/Game/Exterior/Props/SM_ext_palm"
GLASS_EXISTING = "/Game/City/Storefronts/MI/MI_SF_Glass"

# ------------------------------------------------------------------ roof finding (city_rooftops.py's method)
STEP = 800.0
ROOF_MIN = 1500.0
FLAT_TOL = 60.0
FLAT_R = 320.0
FLAT_NEED = 6
MARGIN = 400.0
CHECK_H = 450.0
MAX_VENUES = 8
MAX_LIGHTS = 32
MIN_SEP = 12000.0
SEED = 77731

ROOF_SURFACE = re.compile(r"_rooftop(_\d+)?$")
REAL_PREFIXES = ("hqk_", "bldk_", "entx_")
APART_PREFIXES = REAL_PREFIXES + (
    "onorx_", "onwx_", "oswx_", "resx_", "upix_", "nwix_", "hdix_",
    "gdnx_", "hilx_",
    "lakx_", "cmpx_", "fshx_", "mktx_", "musx_", "cinx_", "rsrx_")
ROOF_EXCLUDE = ("terrace", "deck", "pool", "bar", "lounge", "cinema", "cabana", "pergola", "lawn",
                "plant", "glass", "rib", "edge", "parapet", "planter", "shrub", "light", "sign",
                "vent", "pipe", "rail", "canopy", "screen", "stage", "cafe", "halltop", "tub",
                "fire", "garden", "gym", "sauna", "spa", "grill", "bbq")
ROOF_WORD = re.compile(r"(?:^|_)roof(?:_|$)|(?:^|_)slab(?:_|$)|topdeck")
DRESSED_PREFIXES = (
    "hrtx_", "hbzx_", "hrwx_", "hstx_", "hnex_", "hmrx_", "hbcx_", "hupx_", "hartx_", "hnwx_", "hnbx_",
    "hotx_", "hspx_", "hgdx_", "htpx_", "hhlx_", "hwlx_", "hlkx_", "hcpx_", "hesx_", "hfsx_", "hmkx_",
    "hmux_", "hcnx_", "hrsx_", "hr3rx_",
    "amrx_", "amnwx_", "amnbx_", "amgdx_", "amhlx_", "amesx_", "amlkx_", "amupx_", "amdtx_", "amwpx_",
    "amcpx_", "amfsx_", "ammkx_", "ammux_", "amcix_", "amrsx_", "amolx_", "amtpx_", "amspx_", "rtopx_",
    "pskx_", "ptrx_", "pisx_", "pbgx_", "phlx_", "pftx_", "pgax_", "pzlx_", "pskbx_", "pbdx_", "pcwx_",
    "pcbx_", "pmgx_", "pnmx_", "paqx_", "pirx_", "pgkx_", "pbwx_", "padx_", "pbfx_", "pbsx_", "pbvx_",
    "plhx_", "pawx_", "prgx_", "prcx_", "pssx_", "pscx_", "ptgx_", "pdvx_", "pwbx_", "pmbx_", "pplx_",
    "pclx_", "pjzx_", "ptkx_", "psfx_", "plrx_", "pcgx_", "plbx_", "prtx_", "pycx_", "pkrx_", "pbwlx_",
    "pcmx_", "pwnx_", "pbfpx_", "pfcx_", "pspx_", "pdgx_", "pchx_", "pbtx_", "porx_", "pstx_", "ppbx_",
    "psqx_", "pdcx_", "pfgx_", "prbx_", "ppcx_", "psgdx_", "plvx_", "pfhx_", "pcrx_", "plwx_", "ptcx_",
    "pdrx_", "pkbx_", "prkx_", "pcgdx_", "phpx_", "pcpx_", "pinfx_", "paqbx_", "phspx_", "pthx_",
    "pdjx_", "pmbwx_", "pwvx_", "pcix_", "pspix_", "pgmzx_", "poatx_", "pgsbx_", "picbx_", "pfnsx_",
    "psrfx_", "pwkx_", "pgrtx_", "pboax_", "wsbx_", "wwhx_", "wccx_", "wspx_", "wlax_", "obsx_", "pobx_",
    "nl332x_", "nl333x_", "nl334x_", "nl335x_", "nl336x_", "nl337x_", "nl338x_", "nr3lx_",
)
DressedBox = []

SIZES = [(1900.0, 1300.0), (1700.0, 1200.0), (1500.0, 1100.0)]
NAMES = ["EMBER ROOF", "SMOKE & SKY", "THE GRILL LEDGE", "COALSKY TERRACE",
         "FIRELINE ROOF", "SKEWER & STARS", "THE HOT GRATE", "EMBERLINE CLUB"]

L = []
placed = {}
LIGHTS = [0]
SKIPPED = [0]


def log(msg):
    L.append(str(msg))
    print(str(msg))


def count(key, n=1):
    placed[key] = placed.get(key, n) + n


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def local(x, y, yaw, lx, ly):
    r = math.radians(yaw)
    return x + math.cos(r) * lx - math.sin(r) * ly, y + math.sin(r) * lx + math.cos(r) * ly


# ------------------------------------------------------------------ materials
SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
PLZ = "/Game/City/Plazas/"
MATS = {
    "stone": [SF + "MI_SF_Stone", PLZ + "M_PLZ_Stone"],
    "stone_light": [SF + "MI_SF_StoneLight", SF + "MI_SF_PaleStone"],
    "stone_mid": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Stone"],
    "dark_stone": [PLZ + "M_PLZ_StoneDark", SF + "MI_SF_Stone"],
    "black_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", SF + "MI_SF_Steel"],
    "glass": [GLASS_EXISTING],
    "fabric_white": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "fabric": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "slate": [LX + "M_Lifex_Black", SF + "MI_SF_Black"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "bottle": [SF + "MI_SF_Bottle"],
    "glow": [LX + "M_Lifex_BulbWarm"],
    "flame": [LX + "M_Lifex_Candle", LX + "M_Lifex_BulbWarm"],
    "coal": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
}
M = {}
MAT_OK = {}
NO_SHADOW_MATS = ("glass", "glow", "flame", "coal", "water", "ember")


def make_mat(name, rgb, rough=0.5, metal=0.0, emit=None):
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
    if emit:
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 350)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * emit, rgb[1] * emit, rgb[2] * emit, 1.0))
        mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def build_materials():
    for key, paths in MATS.items():
        for i, path in enumerate(paths):
            if unreal.EditorAssetLibrary.does_asset_exist(path):
                mat = unreal.load_asset(path)
                if mat is not None:
                    M[key] = mat
                    if i:
                        log(f"material {key}: first choice missing, using {path}")
                    break
        else:
            raise RuntimeError(f"no existing material for '{key}' (tried {', '.join(paths)})")
    M["plank"] = make_mat("M_Prbqx_PlankDeck", (0.50, 0.50, 0.49), 0.72, 0.0)
    M["ember"] = make_mat("M_Prbqx_EmberBed", (0.45, 0.08, 0.02), 0.9, 0.0, 0.55)
    MAT_OK["shrub"] = unreal.EditorAssetLibrary.does_asset_exist(SHRUB)
    MAT_OK["palm"] = unreal.EditorAssetLibrary.does_asset_exist(PALM)
    if not MAT_OK["shrub"]:
        log(f"{SHRUB} not found: planters get soil only")
    if not MAT_OK["palm"]:
        log(f"{PALM} not found: no palms in the planter boxes")
    log(f"materials: {len(M)} loaded ({len(MATS)} existing, 2 own in {ASSETS})")


# ------------------------------------------------------------------ generated meshes (no engine primitives)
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
    rx = ((1.0, 0.0, 0.0), (0.0, cr, -sr), (0.0, sr, cr))

    def mul(a, b):
        return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)) for i in range(3))
    return mul(rz, mul(ry, rx))


def _apply(m, p):
    return (m[0][0] * p[0] + m[0][1] * p[1] + m[0][2] * p[2],
            m[1][0] * p[0] + m[1][1] * p[1] + m[1][2] * p[2],
            m[2][0] * p[0] + m[2][1] * p[1] + m[2][2] * p[2])


class MD:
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
            self.quad([Pp(-A, -B, s * c), Pp(A, -B, s * c), Pp(A, s * c, C), Pp(-A, -B, s * c)], face)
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
    name = "SM_Prbqx_" + "".join(w.capitalize() for w in key.split("_") if w)
    if name not in MESHES:
        MESHES[name] = mesh_asset(name, md)
    return MESHES[name]


# ------------------------------------------------------------------ instancing
_sds = [None]
_flagged = set()
_actor_n = [0]


def ism_actor(label, sm, mat_list, transforms, no_shadow=False):
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    _actor_n[0] += 1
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    try:
        for _m in comp.get_materials():
            if _m is not None:
                b_ = _m.get_base_material()
                if b_ is not None and b_.get_path_name() not in _flagged:
                    _flagged.add(b_.get_path_name())
                    try:
                        mel.set_base_material_usage(b_, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                    except Exception as e:  # noqa: BLE001
                        log(f"  note: ISM usage not flagged on {b_.get_name()}: {e}")
                break
    except Exception:  # noqa: BLE001
        pass
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label + f"_{_actor_n[0]}")
    a.set_folder_path(FOLDER)
    return a


class Batch:
    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def mesh(self, key, sm, mat, x, y, z, yaw=0.0, s=1.0, no_shadow=False):
        mk = mat.get_path_name() if mat is not None else "none"
        self.q.setdefault((key, sm, mk, no_shadow), (mat, []))[1].append(xform(x, y, z, yaw, s))

    def text(self, label, text, x, y, z, yaw, size):
        self.texts.append((label, text, x, y, z, yaw, size))

    def light(self, label, x, y, z, intensity, radius, temp=2700.0):
        self.lights.append((label, x, y, z, intensity, radius, temp))

    def merge(self, other):
        for k, (mat, ts) in other.q.items():
            self.q.setdefault(k, (mat, []))[1].extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def flush(self):
        n = 0
        for (key, sm, _mk, ns), (mat, ts) in sorted(self.q.items(), key=lambda kv: str(kv[0])):
            ism_actor(key, sm, [mat], ts, ns)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []
        return n


def text_now(label, text, x, y, z, yaw, size):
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
        a.set_folder_path(FOLDER + "/Signs")
        count("sign_text")
    except Exception as e:  # noqa: BLE001
        log(f"text {label} not made: {e}")


def light_now(label, x, y, z, intensity, radius, temp=2700.0):
    if LIGHTS[0] >= MAX_LIGHTS:
        log(f"  light budget used up: {label} skipped")
        return
    try:
        a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
        c = a.point_light_component
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
        c.set_editor_property("intensity", float(intensity))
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


# ------------------------------------------------------------------ piece meshes
def m_deck(w, d):
    sub = MD().box(-w / 2, w / 2, -d / 2, d / 2, 0, 2, 0.5)
    boards = MD()
    bw = 22.0
    x0, x1 = -w / 2 + bw + 2, w / 2 - bw - 2
    y = -d / 2 + bw + 2
    row = 0
    while y + 16.0 <= d / 2 - bw - 1:
        x = x0 - (row % 3) * 70.0
        while x < x1:
            seg_end = min(x + 250.0 + (row % 2) * 50.0, x1)
            if seg_end - max(x, x0) > 30.0:
                boards.box(max(x, x0) + 0.75, seg_end - 0.75, y + 0.75, y + 15.25, 1, 6, 0.3)
            x = seg_end
        y += 17.5
        row += 1
    bord = MD()
    bord.box(-w / 2, w / 2, -d / 2, -d / 2 + bw, 0, 7, 0.5)
    bord.box(-w / 2, w / 2, d / 2 - bw, d / 2, 0, 7, 0.5)
    bord.box(-w / 2, -w / 2 + bw, -d / 2 + bw, d / 2 - bw, 0, 7, 0.5)
    bord.box(w / 2 - bw, w / 2, -d / 2 + bw, d / 2 - bw, 0, 7, 0.5)
    tag = f"{int(w)}x{int(d)}"
    return [(f"deck_sub{tag}", sub, "dark_stone"), (f"deck_board{tag}", boards, "plank"),
            (f"deck_bord{tag}", bord, "stone_light")]


def m_rail(w, d):
    inset = 12.0
    hw, hd = w / 2 - inset, d / 2 - inset
    gw = 85.0
    runs = [
        ((-hw, -hd), (-hw, -gw)), ((-hw, gw), (-hw, hd)),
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
        for a, b in zip(pts[:-1], pts[1:]):
            horiz = abs(b[0] - a[0]) > abs(b[1] - a[1])
            if horiz:
                x0, x1 = min(a[0], b[0]) + 4, max(a[0], b[0]) - 4
                if x1 - x0 < 4:
                    continue
                shoe.box(x0, x1, a[1] - 4, a[1] + 4, 0, 13, 0.5)
                top_rail.box(x0, x1, a[1] - 4.5, a[1] + 4.5, 106, 113, 0.8)
                glass.box(x0, x1, a[1] - 0.7, a[1] + 0.7, 13, 106, 0.3)
            else:
                y0, y1 = min(a[1], b[1]) + 4, max(a[1], b[1]) - 4
                if y1 - y0 < 4:
                    continue
                shoe.box(a[0] - 4, a[0] + 4, y0, y1, 0, 13, 0.5)
                top_rail.box(a[0] - 4.5, a[0] + 4.5, y0, y1, 106, 113, 0.8)
                glass.box(a[0] - 0.7, a[0] + 0.7, y0, y1, 13, 106, 0.3)
    for gy in (-gw, gw):
        caps.box(-hw - 5, -hw + 5, gy - 5, gy + 5, 112, 120, 0.8)
    tag = f"{int(w)}x{int(d)}"
    return [(f"rail_post{tag}", posts, "black_metal"), (f"rail_glass{tag}", glass, "glass"),
            (f"rail_shoe{tag}", shoe, "black_metal"), (f"rail_top{tag}", top_rail, "steel"),
            (f"rail_cap{tag}", caps, "glow")]


def m_grill():
    """Big shared grill station, 230 (x) by 110 (y): black steel firebox body with a recessed
    kick, an ember bed inset in the top, steel grate bars over it, a hood on four posts with a
    chimney, fixed side shelves, and a utensil rail on the front."""
    body = MD()
    body.box(-100, 100, -45, 45, 0, 78, 2.0)
    body.box(-86, 86, -33, 33, 0, 8, 0.8)
    pit = MD().box(-70, 70, -28, 28, 78, 86, 0.8)
    ember = MD().box(-62, 62, -21, 21, 86, 90, 0.4)
    grate = MD()
    gx = -60.0
    while gx <= 60.0:
        grate.box(gx - 2.2, gx + 2.2, -26, 26, 90, 94, 0.4)
        gx += 12.0
    for gy in (-26.0, 26.0):
        grate.box(-64, 64, gy - 2.5, gy + 2.5, 88, 92, 0.4)
    hood = MD()
    for sx in (-88.0, 88.0):
        for sy in (-38.0, 38.0):
            hood.box(sx - 3, sx + 3, sy - 3, sy + 3, 94, 176, 0.6)
    hood.box(-104, 104, -50, 50, 176, 190, 1.5)
    hood.box(-40, 40, -20, 20, 190, 246, 1.2)
    hood.box(-46, 46, -26, 26, 244, 250, 0.8)
    shelf = MD()
    shelf.box(-115, -100, -40, 40, 62, 68, 0.8)
    shelf.box(100, 115, -40, 40, 62, 68, 0.8)
    shelf.box(-115, -100, -40, 40, 20, 26, 0.8)
    shelf.box(100, 115, -40, 40, 20, 26, 0.8)
    rail = MD()
    rail.box(-90, 90, 47, 51, 40, 44, 0.6)
    for hx in (-60.0, -20.0, 20.0, 60.0):
        rail.box(hx - 1.5, hx + 1.5, 44, 52, 20, 42, 0.4)
    return [("grill_body", body, "black_metal"), ("grill_pit", pit, "coal"),
            ("grill_ember", ember, "ember"), ("grill_grate", grate, "steel"),
            ("grill_hood", hood, "black_metal"), ("grill_shelf", shelf, "steel"),
            ("grill_rail", rail, "steel")]


def m_table(ln=320):
    """Long communal table, length along x: pale top with a steel edge band, black metal legs,
    benches on both sides (sitters face the table)."""
    top = MD().box(-ln / 2, ln / 2, -55, 55, 70, 78, 1.5)
    edge = MD()
    edge.box(-ln / 2 - 4, ln / 2 + 4, -59, -55, 66, 78, 0.6)
    edge.box(-ln / 2 - 4, ln / 2 + 4, 55, 59, 66, 78, 0.6)
    edge.box(-ln / 2 - 4, -ln / 2, -59, 59, 66, 78, 0.6)
    edge.box(ln / 2, ln / 2 + 4, -59, 59, 66, 78, 0.6)
    legs = MD()
    for sx in (-1.0, 1.0):
        legs.box(sx * (ln / 2 - 30) - 5, sx * (ln / 2 - 30) + 5, -45, 45, 0, 70, 1.0)
    bench = MD()
    for sy in (-95.0, 95.0):
        bench.box(-ln / 2 + 10, ln / 2 - 10, sy - 20, sy + 20, 42, 50, 1.2)
        for sx in (-1.0, 1.0):
            bench.box(sx * (ln / 2 - 40) - 5, sx * (ln / 2 - 40) + 5, sy - 16, sy + 16, 0, 42, 0.8)
    return [("table_top", top, "stone_light"), ("table_edge", edge, "steel"),
            ("table_leg", legs, "black_metal"), ("table_bench", bench, "stone_light")]


def m_fire_bowl():
    """Round fire bowl on a stand: black bowl, glowing coals, a flame cluster, three legs."""
    outer = MD().lathe(0.0, 0.0, [(34.0, 52.0), (58.0, 62.0), (72.0, 58.0)], 24, top=False)
    inner = MD().lathe(0.0, 0.0, [(40.0, 46.0), (62.0, 52.0)], 24, top=False, inner=True)
    coals = MD().disc(0.0, 0.0, 58, 46.0, 24)
    flame = MD()
    for fx, fy in ((-16.0, 0.0), (0.0, 10.0), (16.0, -6.0), (0.0, -14.0)):
        flame.lathe(fx, fy, [(58.0, 9.0), (72.0, 6.0), (88.0, 2.6), (100.0, 1.0)], 10, top=False)
    legs = MD()
    for a in (90.0, 210.0, 330.0):
        r = math.radians(a)
        legs.bar((40 * math.cos(r), 40 * math.sin(r), 36.0), (58 * math.cos(r), 58 * math.sin(r), 0.0), 5.0)
    return [("bowl_outer", outer, "black_metal"), ("bowl_inner", inner, "coal"),
            ("bowl_coal", coals, "ember"), ("bowl_flame", flame, "flame"), ("bowl_leg", legs, "black_metal")]


def m_counter(ln=400):
    body = MD()
    body.box(-ln / 2, ln / 2, -32, 32, 0, 104, 2.0)
    body.box(-ln / 2 + 14, ln / 2 - 14, -24, 24, 0, 8, 0.8)
    fins = MD()
    x = -ln / 2 + 20
    while x <= ln / 2 - 20:
        fins.box(x - 3, x + 3, 32, 37, 10, 100, 0.6)
        x += 24.0
    fins.box(-ln / 2 + 12, ln / 2 - 12, 38, 44, 25, 31, 0.8)
    top = MD().box(-ln / 2 - 12, ln / 2 + 12, -44, 44, 104, 112, 1.5)
    return [("counter_body", body, "black_metal"), ("counter_fins", fins, "steel"),
            ("counter_top", top, "stone_light")]


def m_stool():
    metal = MD()
    metal.cyl(0.0, 0.0, 7, 76, 4.5, 16)
    metal.cyl(0.0, 0.0, 0, 7, 24, 24)
    metal.tube(0.0, 0.0, 27, 31, 18, 15.5, 24)
    for a in (0.0, 90.0, 180.0, 270.0):
        r = math.radians(a)
        metal.bar((0.0, 0.0, 29.0), (16 * math.cos(r), 16 * math.sin(r), 29.0), 3.0)
    seat = MD().cyl(0.0, 0.0, 76, 84, 21, 24)
    back = MD()
    back.box(-22, -18, -14, 14, 90, 106, 1.2)
    back.bar((-19.0, -12.0, 84.0), (-20.0, -12.0, 92.0), 3.0)
    back.bar((-19.0, 12.0, 84.0), (-20.0, 12.0, 92.0), 3.0)
    return [("stool_metal", metal, "steel"), ("stool_seat", seat, "slate"),
            ("stool_back", back, "black_metal")]


def m_bottle():
    prof = [(0.0, 4.2), (20.0, 4.2), (24.0, 3.4), (29.0, 1.5), (32.0, 1.3)]
    return [("bottle", MD().lathe(0.0, 0.0, prof, 12, top=True), "bottle")]


def m_planter_long(ln=240):
    stone = MD().box(-ln / 2, ln / 2, -27, 27, 0, 52, 2.0)
    cope = MD()
    cope.box(-ln / 2 - 3, ln / 2 + 3, -33, -27, 52, 58, 0.8)
    cope.box(-ln / 2 - 3, ln / 2 + 3, 27, 33, 52, 58, 0.8)
    cope.box(-ln / 2 - 3, -ln / 2 + 3, -27, 27, 52, 58, 0.8)
    cope.box(ln / 2 - 3, ln / 2 + 3, -27, 27, 52, 58, 0.8)
    soil = MD().box(-ln / 2 + 4, ln / 2 - 4, -23, 23, 48, 54, 0.5)
    return [("planter_stone", stone, "stone_mid"), ("planter_cope", cope, "stone_light"),
            ("planter_soil", soil, "soil")]


def m_planter_box(s=95):
    stone = MD().box(-s / 2, s / 2, -s / 2, s / 2, 0, 52, 2.0)
    cope = MD()
    cope.box(-s / 2 - 3, s / 2 + 3, -s / 2 - 3, -s / 2 + 3, 52, 58, 0.8)
    cope.box(-s / 2 - 3, s / 2 + 3, s / 2 - 3, s / 2 + 3, 52, 58, 0.8)
    cope.box(-s / 2 - 3, -s / 2 + 3, -s / 2 - 3, s / 2 - 3, 52, 58, 0.8)
    cope.box(s / 2 - 3, s / 2 + 3, -s / 2 - 3, s / 2 - 3, 52, 58, 0.8)
    soil = MD().box(-s / 2 + 5, s / 2 - 5, -s / 2 + 5, s / 2 - 5, 48, 54, 0.5)
    return [("pbox_stone", stone, "stone_mid"), ("pbox_cope", cope, "stone_light"),
            ("pbox_soil", soil, "soil")]


def m_festoon_pole():
    return [("fpole", MD().cyl(0.0, 0.0, 0, 6, 16, 16).cyl(0.0, 0.0, 6, 312, 3.6, 12).cyl(0.0, 0.0, 306, 318, 6, 12),
             "black_metal")]


def m_bulb():
    bulb = MD().lathe(0.0, 0.0, [(0.0, 1.2), (3.0, 4.4), (7.0, 4.8), (11.0, 2.6), (13.0, 1.2)], 10, top=False)
    return [("bulb", bulb, "glow")]


def m_sign_panel(ln=600):
    return [(f"sign{int(ln)}", MD().box(-3, 3, -ln / 2, ln / 2, -32, 64, 0.8), "dark_stone")]


PARTS = {}


def build_pieces():
    specs = {
        "grill": m_grill(), "table": m_table(), "fire_bowl": m_fire_bowl(),
        "counter": m_counter(), "stool": m_stool(), "bottle": m_bottle(),
        "planter_long": m_planter_long(), "planter_box": m_planter_box(),
        "festoon_pole": m_festoon_pole(), "bulb": m_bulb(), "sign_panel": m_sign_panel(),
    }
    for piece, parts in specs.items():
        PARTS[piece] = [(k, mesh_of(k, md), mk) for k, md, mk in parts]
    log("meshes: " + ", ".join(f"{k} {v}" for k, v in sorted(MESH_TRIS.items())))
    return PARTS


SIZE_PARTS = {}


def size_parts(w, d):
    key = (w, d)
    if key not in SIZE_PARTS:
        out = {}
        for piece, parts in (("deck", m_deck(w, d)), ("rail", m_rail(w, d))):
            out[piece] = [(k, mesh_of(k, md), mk) for k, md, mk in parts]
        SIZE_PARTS[key] = out
    return SIZE_PARTS[key]


def place(b, piece, x, y, z, yaw=0.0, s=1.0):
    for key, sm, mk in PARTS[piece]:
        b.mesh(key, sm, M[mk], x, y, z, yaw, s, no_shadow=(mk in NO_SHADOW_MATS))
    count(piece)


def place_parts(b, parts, x, y, z, yaw=0.0):
    for key, sm, mk in parts:
        b.mesh(key, sm, M[mk], x, y, z, yaw, 1.0, no_shadow=(mk in NO_SHADOW_MATS))


def place_shrub(b, x, y, z, s, rng):
    if MAT_OK.get("shrub"):
        b.mesh("shrub", SHRUB, None, x, y, z, rng.uniform(0, 360), s)
        count("shrub")


def place_palm(b, x, y, z, s, rng):
    if MAT_OK.get("palm"):
        b.mesh("palm", PALM, None, x, y, z, rng.uniform(0, 360), s)
        count("palm")


def sag_points(p0, p1, step=65.0):
    ln = math.sqrt(sum((p1[k] - p0[k]) ** 2 for k in range(3)))
    sag = min(45.0, ln * 0.04)
    n = max(2, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        pts.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
                    p0[2] + (p1[2] - p0[2]) * t - sag * 4.0 * t * (1.0 - t)))
    return pts


def wire_run(wires, p0, p1):
    pts = sag_points(p0, p1)
    for a, b in zip(pts[:-1], pts[1:]):
        wires.bar(a, b, 1.1)


# ------------------------------------------------------------------ venue layout
TABLE_LN = 320.0


def venue_layout(w, d):
    hw, hd = w / 2.0, d / 2.0
    ry = d * 0.21
    grills = [(-hw + 240.0, -ry), (-hw + 240.0, ry)]
    tables = [(hw - 430.0, -ry), (hw - 430.0, ry)]
    fire_c = [(-120.0, -ry), (-120.0, ry)]
    counter_cx = 0.0
    counter_cy = -hd + 120.0
    stool_offs = (-160.0, -70.0, 20.0)
    stool_dy = 80.0
    sign_cx, sign_cy = counter_cx, counter_cy - 50.0
    poles = [(-hw + 215.0, -hd + 215.0), (hw - 215.0, -hd + 215.0),
             (hw - 215.0, hd - 215.0), (-hw + 215.0, hd - 215.0)]
    palm_boxes = [(hw - 150.0, hd - 330.0), (hw - 150.0, -hd + 330.0)]
    planters = []
    px = -hw + 330.0
    while px <= hw - 330.0:
        planters.append((px, hd - 115.0))
        px += 255.0
    rects = []

    def rect(name, lx, ly, hx, hy):
        if lx - hx < -hw + 26.0 or lx + hx > hw - 26.0 or ly - hy < -hd + 26.0 or ly + hy > hd - 26.0:
            rects.append((name, -10 ** 9, -10 ** 9 + 1, -10 ** 9, -10 ** 9 + 1))
            return
        rects.append((name, lx - hx, lx + hx, ly - hy, ly + hy))

    for i, (gx, gy) in enumerate(grills):
        rect(f"grill{i}", gx, gy, 115.0, 58.0)
    for i, (tx, ty) in enumerate(tables):
        rect(f"table{i}", tx, ty, TABLE_LN / 2 + 6.0, 118.0)
    for i, (fx, fy) in enumerate(fire_c):
        rect(f"fire{i}", fx, fy, 62.0, 62.0)
    rect("counter", counter_cx, counter_cy, 212.0, 44.0)
    for i, sox in enumerate(stool_offs):
        rect(f"stool{i}", counter_cx + sox, counter_cy + stool_dy, 30.0, 30.0)
    for i, (px_, py_) in enumerate(palm_boxes):
        rect(f"palm_box{i}", px_, py_, 48.0, 48.0)
    for i, (px_, py_) in enumerate(planters):
        rect(f"planter{i}", px_, py_, 123.0, 33.0)
    for i, (px_, py_) in enumerate(poles):
        rect(f"pole{i}", px_, py_, 18.0, 18.0)
    rect("sign_panel", sign_cx, sign_cy, 282.0, 4.0)
    for i, sox in enumerate((-300.0, 300.0)):
        rect(f"sign_pole{i}", sign_cx + sox, sign_cy, 18.0, 18.0)
    for (name, x0, x1, y0, y1) in rects:
        if x0 <= -10 ** 9:
            return None, f"{name} leaves the deck"
    circles = {f"fire{i}": (fx, fy, 62.0) for i, (fx, fy) in enumerate(fire_c)}

    def overlaps(a, b):
        if {a[0], b[0]} == {"sign_panel", "counter"}:
            return False
        ca, cb = circles.get(a[0]), circles.get(b[0])
        if ca and cb:
            return math.hypot(ca[0] - cb[0], ca[1] - cb[1]) < ca[2] + cb[2]
        if ca or cb:
            (cx_, cy_, r_), rect_ = (ca, b) if ca else (cb, a)
            dx = max(rect_[1] - cx_, 0.0, cx_ - rect_[2])
            dy = max(rect_[3] - cy_, 0.0, cy_ - rect_[4])
            return dx * dx + dy * dy < r_ * r_
        return a[1] < b[2] and b[1] < a[2] and a[3] < b[4] and b[3] < a[4]

    for i in range(len(rects)):
        for j in range(i + 1, len(rects)):
            if overlaps(rects[i], rects[j]):
                return None, f"{rects[i][0]} overlaps {rects[j][0]}"
    return {
        "grills": grills, "tables": tables, "fire_c": fire_c,
        "counter_cx": counter_cx, "counter_cy": counter_cy, "stool_offs": stool_offs,
        "stool_dy": stool_dy,
        "poles": poles, "palm_boxes": palm_boxes, "planters": planters,
        "sign_cx": sign_cx, "sign_cy": sign_cy,
    }, ""


def build_venue(b, cx, cy, zroof, w, d, vyaw, idx, name, rng):
    lay, why = venue_layout(w, d)
    if lay is None:
        log(f"  venue {idx} layout rejected ({why})")
        SKIPPED[0] += 1
        return None
    zb = zroof + 1.0
    zdeck = zb + 6.0
    sp = size_parts(w, d)
    for key, sm, mk in sp["deck"]:
        b.mesh(key, sm, M[mk], cx, cy, zb, vyaw, 1.0, no_shadow=(mk in NO_SHADOW_MATS))
    count("deck")
    for key, sm, mk in sp["rail"]:
        b.mesh(key, sm, M[mk], cx, cy, zb + 7.0, vyaw, 1.0, no_shadow=(mk in NO_SHADOW_MATS))
    count("rail")

    def put(piece, lx, ly, lyaw=0.0, s=1.0, z=None):
        wx, wy = local(cx, cy, vyaw, lx, ly)
        place(b, piece, wx, wy, zdeck if z is None else z, vyaw + lyaw, s)

    for (gx, gy) in lay["grills"]:
        put("grill", gx, gy)
    count("grill_station", len(lay["grills"]))
    for (tx, ty) in lay["tables"]:
        put("table", tx, ty)
    count("long_table", len(lay["tables"]))
    for (fx, fy) in lay["fire_c"]:
        put("fire_bowl", fx, fy)
    count("fire_bowl", len(lay["fire_c"]))
    put("counter", lay["counter_cx"], lay["counter_cy"])
    for sox in lay["stool_offs"]:
        put("stool", lay["counter_cx"] + sox, lay["counter_cy"] + lay["stool_dy"], -90.0)
    sm_bottle = PARTS["bottle"][0][1]
    for boff in (-140.0, -70.0, 0.0, 70.0, 140.0):
        wx, wy = local(cx, cy, vyaw, lay["counter_cx"] + boff, lay["counter_cy"] - 10.0)
        b.mesh("bottle", sm_bottle, M["bottle"], wx, wy, zdeck + 112.0, vyaw, 1.0, no_shadow=True)
        count("bottle")
    for (px_, py_) in lay["planters"]:
        put("planter_long", px_, py_)
        for off in (-70.0, 0.0, 70.0):
            wx, wy = local(cx, cy, vyaw, px_ + off, py_)
            place_shrub(b, wx, wy, zdeck + 54, rng.uniform(0.48, 0.60), rng)
    for (px_, py_) in lay["palm_boxes"]:
        put("planter_box", px_, py_)
        wx, wy = local(cx, cy, vyaw, px_, py_)
        place_palm(b, wx, wy, zdeck + 52, 0.55, rng)
    for (px_, py_) in lay["poles"]:
        put("festoon_pole", px_, py_)
    pole_tops = [(px_, py_, 6.0 + 312.0) for (px_, py_) in lay["poles"]]
    spans = [(pole_tops[0], pole_tops[1]), (pole_tops[1], pole_tops[2]),
             (pole_tops[2], pole_tops[3]), (pole_tops[3], pole_tops[0]),
             (pole_tops[0], pole_tops[2])]
    wires = MD()
    nbulb = 0
    for p0, p1 in spans:
        wire_run(wires, p0, p1)
        for (lx, ly, lz) in sag_points(p0, p1)[1:-1]:
            wx, wy = local(cx, cy, vyaw, lx, ly)
            b.mesh("bulb", PARTS["bulb"][0][1], M["glow"], wx, wy, zb + lz - 11.0, vyaw, 1.0, no_shadow=True)
            nbulb += 1
    count("bulb", nbulb)
    if wires.t:
        wkey = f"wire{idx}"
        sm = mesh_asset("SM_Prbqx_" + "".join(w.capitalize() for w in wkey.split("_")), wires)
        b.mesh(wkey, sm, M["black_metal"], cx, cy, zb, vyaw, 1.0, no_shadow=True)
        count("wire_run")
    for sox in (-300.0, 300.0):
        put("festoon_pole", lay["sign_cx"] + sox, lay["sign_cy"])
    put("sign_panel", lay["sign_cx"], lay["sign_cy"], 90.0, z=zdeck + 252.0)
    count("venue")
    texts = []
    tx, ty = local(cx, cy, vyaw, lay["sign_cx"], lay["sign_cy"] + 6.0)
    texts.append((f"sign{idx}", name, tx, ty, zdeck + 268.0, vyaw + 90.0, 42.0))
    lights = []
    gx0, gy0 = local(cx, cy, vyaw, lay["grills"][0][0] + 160.0, 0.0)
    lights.append((f"grill{idx}", gx0, gy0, zdeck + 240.0, 55.0, 1000.0, 2700.0))
    fx0, fy0 = local(cx, cy, vyaw, lay["fire_c"][0][0], lay["fire_c"][0][1])
    lights.append((f"fire{idx}", fx0, fy0, zdeck + 170.0, 38.0, 750.0, 2200.0))
    lx2, ly2 = local(cx, cy, vyaw, lay["counter_cx"], lay["counter_cy"] + 60.0)
    lights.append((f"counter{idx}", lx2, ly2, zdeck + 230.0, 40.0, 850.0, 2700.0))
    return texts, lights


# ------------------------------------------------------------------ roof finding
_IGN = []


def hidden_actors():
    out = []
    for a in ea.get_all_level_actors():
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            out.append(a)
    return out


def roof_at(clear, x, y):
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


def roof_prefix(label):
    for p in APART_PREFIXES:
        if label.startswith(p):
            return p
    return None


def is_roof_candidate(label):
    p = roof_prefix(label)
    if p is None:
        return False
    if p in REAL_PREFIXES:
        return ROOF_SURFACE.search(label) is not None
    core = label[len(p):].lower()
    if any(w in core for w in ROOF_EXCLUDE):
        return False
    return ROOF_WORD.search(core) is not None


def scan_rects():
    out = [("downtown", (-55330.0, -7330.0, -37500.0, 25500.0))]
    for dist in sorted(OP.DISTRICTS):
        for bl in OP.district_blocks(dist):
            out.append((f"{dist}:{bl}", OP.block(bl)))
    return out


def scan_rect(clear, zone, rect):
    x0, x1, y0, y1 = rect
    pts = {}
    ni = int((x1 - x0) / STEP)
    nj = int((y1 - y0) / STEP)
    for i in range(ni):
        x = x0 + (i + 0.5) * STEP
        for j in range(nj):
            y = y0 + (j + 0.5) * STEP
            z, who = roof_at(clear, x, y)
            if z is None or z < CP.G + ROOF_MIN or not is_roof_candidate(who):
                continue
            good = 0
            for k in range(8):
                a = math.radians(k * 45.0)
                zn, wn = roof_at(clear, x + FLAT_R * math.cos(a), y + FLAT_R * math.sin(a))
                if zn is not None and wn == who and abs(zn - z) <= FLAT_TOL:
                    good += 1
            if good < FLAT_NEED:
                continue
            pts[(i, j)] = (x, y, z, who)
    seen = set()
    out = []
    for key0 in sorted(pts):
        if key0 in seen:
            continue
        stack = [key0]
        seen.add(key0)
        comp = []
        while stack:
            cur = stack.pop()
            comp.append(cur)
            ci, cj = cur
            x, y, z, who = pts[cur]
            for nb in ((ci + 1, cj), (ci - 1, cj), (ci, cj + 1), (ci, cj - 1)):
                if nb in seen or nb not in pts:
                    continue
                _nx, _ny, nz, nwho = pts[nb]
                if nwho == who and abs(nz - z) <= FLAT_TOL:
                    seen.add(nb)
                    stack.append(nb)
        xs = [pts[k][0] for k in comp]
        ys = [pts[k][1] for k in comp]
        zs = sorted(pts[k][2] for k in comp)
        zmed = zs[len(zs) // 2]
        bb = (min(xs) - STEP / 2, max(xs) + STEP / 2, min(ys) - STEP / 2, max(ys) + STEP / 2)
        bw, bh = bb[1] - bb[0], bb[3] - bb[2]
        if bw < 1700.0 or bh < 1300.0:
            continue
        out.append({"label": pts[comp[0]][3], "prefix": roof_prefix(pts[comp[0]][3]),
                    "z": zmed, "bbox": bb, "area": bw * bh, "npts": len(comp), "zone": zone})
    return out


def footprint_aabb(cx, cy, w, d, yaw):
    fw, fd = (d, w) if int(round(yaw / 90.0)) % 2 else (w, d)
    return (cx - fw / 2, cx + fw / 2, cy - fd / 2, cy + fd / 2)


def dressed_near(x0, x1, y0, y1, z):
    for (box, label) in DressedBox:
        if box[0] < x1 + MARGIN and x0 - MARGIN < box[1] and box[2] < y1 + MARGIN and y0 - MARGIN < box[3] \
                and box[4] < z + CHECK_H and z < box[5]:
            return label
    return None


def support_ok(clear, cluster, cx, cy, w, d, yaw):
    pts = []
    ap = 200.0
    for i in range(9):
        t = i / 8.0
        pts.append((-w / 2 - ap + (w + 2 * ap) * t, -d / 2 - ap))
        pts.append((-w / 2 - ap + (w + 2 * ap) * t, d / 2 + ap))
        pts.append((-w / 2 - ap, -d / 2 - ap + (d + 2 * ap) * t))
        pts.append((w / 2 + ap, -d / 2 - ap + (d + 2 * ap) * t))
    nxx = max(2, int(w / 150.0))
    nyy = max(2, int(d / 150.0))
    for i in range(nxx + 1):
        pts.append((-w / 2 + 20 + (w - 40) * i / nxx, -d / 2 + 20))
        pts.append((-w / 2 + 20 + (w - 40) * i / nxx, d / 2 - 20))
    for j in range(nyy + 1):
        pts.append((-w / 2 + 20, -d / 2 + 20 + (d - 40) * j / nyy))
        pts.append((w / 2 - 20, -d / 2 + 20 + (d - 40) * j / nyy))
    lx = -w / 2 + 75
    while lx <= w / 2 - 74:
        ly = -d / 2 + 75
        while ly <= d / 2 - 74:
            pts.append((lx, ly))
            ly += 150.0
        lx += 150.0
    for (gx, gy) in pts:
        wx, wy = local(cx, cy, yaw, gx, gy)
        zn, who = roof_at(clear, wx, wy)
        if zn is None or abs(zn - cluster["z"]) > FLAT_TOL or who != cluster["label"] \
                or not is_roof_candidate(who):
            return False, (wx, wy, zn, who)
    return True, None


def try_spot(clear, cluster, w, d, yaw, tries=30):
    bb = cluster["bbox"]
    fp = footprint_aabb(0.0, 0.0, w, d, yaw)
    fw, fd = fp[1] - fp[0], fp[3] - fp[2]
    cx0, cx1 = bb[0] + fw / 2, bb[1] - fw / 2
    cy0, cy1 = bb[2] + fd / 2, bb[3] - fd / 2
    if cx1 < cx0 or cy1 < cy0:
        return None
    mx, my = (bb[0] + bb[1]) / 2.0, (bb[2] + bb[3]) / 2.0
    cands = []
    gx = cx0
    while gx <= cx1 + 1:
        gy = cy0
        while gy <= cy1 + 1:
            cands.append((math.hypot(gx - mx, gy - my), gx, gy))
            gy += 250.0
        gx += 250.0
    cands.sort()
    z = cluster["z"]
    for _dist, gx, gy in cands[:tries]:
        x0f, x1f, y0f, y1f = footprint_aabb(gx, gy, w, d, yaw)
        if not clear.is_clear(x0f, x1f, y0f, y1f, z + 1, z + CHECK_H, margin=MARGIN):
            continue
        if dressed_near(x0f, x1f, y0f, y1f, z) is not None:
            continue
        ok, _bad = support_ok(clear, cluster, gx, gy, w, d, yaw)
        if ok:
            return gx, gy
    return None


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    build_materials()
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
    build_pieces()

    clusters = []
    for (zone, rect) in scan_rects():
        clusters.extend(scan_rect(clear, zone, rect))
    clusters.sort(key=lambda c: (-c["area"], c["label"], c["zone"]))
    log(f"roof planes: {len(clusters)} flat apartment roof slabs at least 15 m over datum; largest:")
    for c in clusters[:25]:
        bb = c["bbox"]
        log(f"  {c['zone']} {c['label']} z {c['z']:.0f}, "
            f"{(bb[1] - bb[0]) / 100:.0f} x {(bb[3] - bb[2]) / 100:.0f} m traced, {c['npts']} flat points")
    if not clusters:
        log("no flat apartment roof slabs in the level: nothing built")
        return

    layout_ok = {}
    for (w, d) in SIZES:
        _lay, why = venue_layout(w, d)
        layout_ok[(w, d)] = why == ""
        log(f"deck {w:.0f} x {d:.0f} cm layout: {'ok' if why == '' else 'rejected (' + why + ')'}")

    validated = []
    used_labels = set()
    tried = 0
    for c in clusters:
        if len(validated) >= 12 or tried >= 60:
            break
        if c["label"] in used_labels:
            continue
        tried += 1
        found = None
        for (w, d) in SIZES:
            if not layout_ok[(w, d)]:
                continue
            for vyaw in (0.0, 90.0):
                spot = try_spot(clear, c, w, d, vyaw)
                if spot:
                    found = (w, d, vyaw, spot[0], spot[1])
                    break
            if found:
                break
        if not found:
            log(f"no validated grill spot on {c['label']} ({c['zone']}, z {c['z']:.0f}): skipped")
            SKIPPED[0] += 1
            continue
        w, d, vyaw, gx, gy = found
        used_labels.add(c["label"])
        validated.append({"cluster": c, "w": w, "d": d, "yaw": vyaw, "cx": gx, "cy": gy})
        log(f"validated spot: {c['label']} ({c['zone']}) at ({gx:.0f},{gy:.0f}) z {c['z']:.0f}, "
            f"{w / 100:.0f} x {d / 100:.0f} m, yaw {vyaw:.0f}")

    log(f"validated spots: {len(validated)} (tried {tried} roof planes)")

    picks = []
    for v in validated:
        if len(picks) >= MAX_VENUES:
            break
        if any(math.hypot(v["cx"] - p["cx"], v["cy"] - p["cy"]) < MIN_SEP for p in picks):
            continue
        picks.append(v)

    b = Batch()
    built = 0
    for v in picks:
        c = v["cluster"]
        name = NAMES[built % len(NAMES)]
        x0, x1, y0, y1 = footprint_aabb(v["cx"], v["cy"], v["w"], v["d"], v["yaw"])
        clear.claim(x0, x1, y0, y1, c["z"] + 1, c["z"] + CHECK_H)
        vb = Batch()
        rng = random.Random(SEED + built * 977)
        saved_counts = dict(placed)
        try:
            got = build_venue(vb, v["cx"], v["cy"], c["z"], v["w"], v["d"], v["yaw"], built, name, rng)
        except Exception as e:  # noqa: BLE001
            log(f"venue on {c['label']} failed ({e}); its queued pieces were dropped\n"
                f"{traceback.format_exc()[-1200:]}")
            got = None
        if not got:
            placed.clear()
            placed.update(saved_counts)
            continue
        texts, lights = got
        vb.texts += texts
        vb.lights += lights
        b.merge(vb)
        built += 1
        log(f"venue {built}: '{name}' on {c['label']} roof ({c['zone']}) at "
            f"({v['cx']:.0f},{v['cy']:.0f}) z {c['z']:.0f}, "
            f"{v['w'] / 100:.0f} x {v['d'] / 100:.0f} m, yaw {v['yaw']:.0f}: "
            f"2 shared grills, 2 long tables, 2 fire bowls, drinks counter, planters, palms, festoon lights")
    if built:
        b.flush()
    log("placed counts: " + (", ".join(f"{k} {v}" for k, v in sorted(placed.items())) or "nothing"))
    log(f"venues built: {built} (target up to {MAX_VENUES} grill terraces on apartment roofs)")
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
