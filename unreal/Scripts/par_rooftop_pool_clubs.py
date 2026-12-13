"""par_rooftop_pool_clubs: rooftop pool clubs on the downtown towers (job 739 of the office swarm).

SWARM.md job table, row 739, word for word:
"| 739 | `par_rooftop_pool_clubs` | Rooftop pool clubs on the downtown towers: a long glass-edged pool,
daybeds, a DJ booth, a cocktail bar, city views | `pprcx_` | `City/Paradise/RooftopPoolClubs` |  | open |"

Governing text (SWARM.md, "Passes on 662-711 and paradise layer 6 (717-758, Dec 13)"), word for word:
"739-758 are add-only hangouts for every family, with the same rules as 697-716: own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where that finds
nothing, invented names, no people, no real brands, no browns on furniture, never Ryan's tower, clear of
every earlier job's pieces."

With the same rules as 697-716 (paradise layer 5, "Passes on 630-661 and paradise layer 5 (670-716, Dec 13)"),
word for word: "697-716 are add-only hangouts for every family, with the same rules as 650-669: own prefix
and folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where
that finds nothing, invented names, no people, no real brands, no browns on furniture, never Ryan's tower,
clear of every earlier job's pieces."

What it builds (label prefix pprcx_, folder City/Paradise/RooftopPoolClubs, own meshes in
/Game/City/Paradise/RooftopPoolClubs plus reused project materials and the real shrub/palm meshes):
- Up to four rooftop pool clubs on downtown tower and real-building roofs, each on its own roof plane,
  at least 80 m apart. Every club: a paver deck with a dark jointed border; a glass balustrade round the
  edge (gate gap on the stair side); a long pool with a frameless glass view edge, tiled basin, entry
  steps, a submerged bench, a ladder and underwater light lenses; daybed rows with side tables and
  umbrellas; curtained daybed cabanas; a raised DJ booth (riser, counter with lit front panel, platters
  and mixer, glow back wall with the club's lit invented name, angled speaker stacks); a cocktail bar
  (counter with footrail, back bar with lit bottle shelves and taps, stools, lit name sign); planters
  with real shrubs and palms in planter boxes; festoon strings with warm bulbs; warm and cool shadowless
  point lights. Invented names only, no people, no real brands, no browns on furniture.
- Roofs are found downtown the way hang_rooftops.py (job 265) finds them: a 6 m lattice of downward
  traces past World Partition HLOD stand-ins and hidden actors, keeping flat points on the real
  buildings' own "_rooftop" slab (hqk_/bldk_/entx_) and on generated downtown towers (towx_, one mesh per
  block, accepted only where the trace hits that tower's own actor), at least 15 m over street datum G,
  clustered by (host actor, height). Ryan's tower is outside the scanned grid and is a protected area to
  Clearance anyway, so it can never be chosen.
- A roof plane another job has already dressed is skipped whole: if any piece from the hangout layer,
  downtown amenities, sky pools, rooftop gardens, observation decks, skybridges, rooftop cinemas, DJ
  decks or rooftop plant sits on that roof plane, the roof is dropped and logged. One club per roof
  plane, largest roofs first.
- A club spot (30x21 m or 26x18 m) is searched centre-out inside the traced flat area and must pass all
  of: city_clear.Clearance over its footprint with a 4 m margin (for towx_ towers only the host tower's
  own whole-tower bounding box may block, the exception hang_rooftops.py and obs_deck.py make, because
  that box covers its own roof - every other actor, rtopx_ plant included, still blocks at the full
  margin); no dressed-roof piece within 2 m of the footprint; and a dense trace grid over the whole
  deck (plus a 2 m ring outside it on towx_ towers) landing on the host roof at the one height, so
  parapet tops, penthouses and slab edges reject the spot. The validated box is then claimed. Everything
  not validated is skipped and logged.
- Additions only. Destroys only its own pprcx_ actors at the start (re-running is safe). Removes:
  nothing, hides nothing. Instanced: one actor per part across the whole job.

Run in the live editor (PC session only):
    py "Scripts/par_rooftop_pool_clubs.py"
Log: par_rooftop_pool_clubs.txt next to this script.
Model: Muse Spark 1.3 (Meta family)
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

P = "pprcx_"
FOLDER = "City/Paradise/RooftopPoolClubs"
ASSETS = "/Game/City/Paradise/RooftopPoolClubs"

SHRUB = "/Game/Exterior/Props/SM_ext_shrub"            # on main: unreal/Content/Exterior/Props/SM_ext_shrub.uasset
PALM = "/Game/Exterior/Props/SM_ext_palm"              # on main: unreal/Content/Exterior/Props/SM_ext_palm.uasset
GLASS_EXISTING = "/Game/City/Storefronts/MI/MI_SF_Glass"  # on main: unreal/Content/City/Storefronts/MI/MI_SF_Glass.uasset

STEP = 600.0             # scan lattice (6 m)
ROOF_MIN = 1500.0        # a roof must be at least this far above street datum G (15 m)
FLAT_TOL = 60.0          # neighbours / support samples count as the same roof within this (cm)
FLAT_R = 320.0           # neighbour sampling radius for the flat test
FLAT_NEED = 6            # of the 8 neighbours
MARGIN = 400.0           # keep 4 m clear of rooftop plant, parapets, cores and hatches
CHECK_H = 500.0          # clearance height over the deck (festoon poles top out at deck + 332)
DECK_TOP = 12.0          # paver tops over the roof slab
MAX_CLUBS = 4
MAX_LIGHTS = 16          # shadowless point lights, budget for the whole job
MIN_SEP = 8000.0         # clubs at least 80 m apart
SEED = 73917

ROOF_SURFACE = re.compile(r"_rooftop(_\d+)?$")   # the real buildings' own roof slab (city_rooftops.py's rule)
REAL_PREFIXES = ("hqk_", "bldk_", "entx_")
# jobs that dress downtown roofs: a roof plane carrying any of their pieces is already dressed and is skipped
DRESSED_PREFIXES = ("hrtx_", "amdtx_", "amupx_", "rtopx_", "pskx_", "pgrx_", "pobx_", "obsx_", "wsbx_",
                    "prcx_", "pdjx_", "pcanx_", "prtnx_", "prghx_", "hstx_", "hnex_")

SIZES = [(3000.0, 2100.0), (2600.0, 1800.0)]   # club deck (w along x, d along y)
NAMES = ["AZURE ROOF CLUB", "SKYLINE POOL CLUB", "MERIDIAN ROOFTOP", "CASA ALTURA"]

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
NO_SHADOW_MATS = ("glass", "water", "glow", "lens", "bulb", "bottle", "fabric")

# Existing project materials first (reuse before making new ones), each with the built material as a
# fallback when the path is missing on this branch. Every path checked under unreal/Content/.
EXISTING_MATS = {
    "deck": "/Game/City/Plazas/M_PLZ_Stone",
    "deck_dark": "/Game/City/Plazas/M_PLZ_StoneDark",
    "coping": "/Game/City/Plazas/M_PLZ_White",
    "tile": "/Game/City/Plazas/M_PLZ_White",
    "stone_mid": "/Game/City/Plazas/M_PLZ_Concrete",
    "steel": "/Game/City/Plazas/M_PLZ_Steel",
    "black": "/Game/City/Storefronts/MI/MI_SF_BlackMetal",
    "brass": "/Game/City/Storefronts/MI/MI_SF_BrassGold",
    "fabric": "/Game/City/RiverWalk/Life/M_Rwx_CanvasWhite",
    "slate": "/Game/City/RiverWalk/Life/M_Rwx_CushionCharcoal",
    "pillow": "/Game/City/Furniture/M_Furn_White",
    "glow": "/Game/City/Signage/M_SGN_GlowWarm",
    "leaf": "/Game/City/StreetLife/MI_Lifex_Leaf_s1",
    "bloom": "/Game/City/StreetLife/M_Lifex_FlowerWhite",
    "soil": "/Game/City/Shops/M_SHOP_Soil",
    "water": "/Game/City/Plazas/M_PLZ_Water",
    "bottle": "/Game/City/Storefronts/MI/MI_SF_Bottle",
}


def build_materials():
    specs = {
        "deck": ("M_Pprcx_DeckStone", (0.60, 0.59, 0.56), 0.62, 0.0, None),
        "deck_dark": ("M_Pprcx_DeckDark", (0.08, 0.08, 0.09), 0.55, 0.15, None),
        "coping": ("M_Pprcx_Coping", (0.78, 0.78, 0.76), 0.30, 0.0, None),
        "tile": ("M_Pprcx_PoolTile", (0.30, 0.52, 0.58), 0.25, 0.0, None),
        "stone_mid": ("M_Pprcx_StoneMid", (0.50, 0.50, 0.49), 0.70, 0.0, None),
        "steel": ("M_Pprcx_Steel", (0.56, 0.56, 0.58), 0.32, 1.0, None),
        "black": ("M_Pprcx_BlackMetal", (0.035, 0.035, 0.040), 0.40, 0.85, None),
        "brass": ("M_Pprcx_Brass", (0.50, 0.36, 0.14), 0.35, 1.0, None),
        "fabric": ("M_Pprcx_FabricWhite", (0.82, 0.82, 0.80), 0.90, 0.0, None, True),
        "slate": ("M_Pprcx_FabricSlate", (0.22, 0.26, 0.31), 0.92, 0.0, None),
        "pillow": ("M_Pprcx_PillowCream", (0.84, 0.80, 0.70), 0.92, 0.0, None),
        "soil": ("M_Pprcx_Soil", (0.030, 0.030, 0.030), 0.95, 0.0, None),
        "glow": ("M_Pprcx_GlowWarm", (1.00, 0.62, 0.30), 0.40, 0.0, 3.0),
        "lens": ("M_Pprcx_PoolLens", (0.30, 0.65, 0.90), 0.20, 0.0, 2.4),
        "bulb": ("M_Pprcx_Bulb", (1.00, 0.72, 0.38), 0.40, 0.0, 3.2),
        "leaf": ("M_Pprcx_Leaf", (0.035, 0.120, 0.045), 0.75, 0.0, None),
        "bloom": ("M_Pprcx_Bloom", (0.82, 0.82, 0.76), 0.60, 0.0, 0.15),
        "water": ("M_Pprcx_Water", (0.020, 0.050, 0.070), 0.05, 0.20, None),
        "bottle": ("M_Pprcx_Bottle", (0.05, 0.20, 0.08), 0.15, 0.0, 0.4),
        "bottle_amber": ("M_Pprcx_BottleAmber", (0.35, 0.16, 0.03), 0.15, 0.0, 0.4),
    }
    reused = 0
    for key, spec in specs.items():
        name, rgb, rough, metal = spec[0], spec[1], spec[2], spec[3]
        emit = spec[4] if len(spec) > 4 else None
        ts = spec[5] if len(spec) > 5 else False
        path = EXISTING_MATS.get(key)
        m = unreal.load_asset(path) if path and unreal.EditorAssetLibrary.does_asset_exist(path) else None
        if m is not None:
            MAT[key] = m
            reused += 1
        else:
            MAT[key] = make_mat(name, rgb, rough, metal, emit, ts)
        MAT_OK[key] = True
    log(f"materials: {reused} existing project materials reused, {len(specs) - reused} built")
    if unreal.EditorAssetLibrary.does_asset_exist(GLASS_EXISTING):
        MAT["glass"] = unreal.load_asset(GLASS_EXISTING)
        log(f"pool glass / rail glass: existing {GLASS_EXISTING}")
    else:
        MAT["glass"] = make_mat("M_Pprcx_Glass", (0.03, 0.045, 0.06), 0.03, 0.4)
        log("pool glass / rail glass: own dark glass (storefront glass not found)")
    MAT_OK["glass"] = True
    MAT_OK["shrub"] = unreal.EditorAssetLibrary.does_asset_exist(SHRUB)
    if not MAT_OK["shrub"]:
        log(f"{SHRUB} not found: planters get soil only")
    MAT_OK["palm"] = unreal.EditorAssetLibrary.does_asset_exist(PALM)
    if not MAT_OK["palm"]:
        log(f"{PALM} not found: no palms")


# ------------------------------------------------------------------ generated meshes (no engine primitives)
# The raw-mesh machinery of city_rooftops.py / hang_rooftops.py, copied here (nothing is imported across
# jobs): every piece is a real mesh built once from raw triangles, each carrying one material. Local
# frame: base at z 0, centred on x 0, y 0 unless a builder says otherwise.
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
    """Raw mesh data with a facing rule per triangle (city_rooftops.py's MD, copied)."""

    def __init__(self):
        self.v, self.uv, self.t = [], [], []

    def _vert(self, p, uv=(0.0, 0.0)):
        self.v.append(tuple(float(c) for c in p))
        self.uv.append(uv)
        return len(self.v) - 1

    def quad(self, ps, face, uv01=False):
        if uv01:
            uvs = ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))
        else:                                                      # world-scale planar UVs (1 unit = 1 m)
            d1, d2 = _sub(ps[1], ps[0]), _sub(ps[3], ps[0])
            n = _cross(d1, d2)
            ax = max(range(3), key=lambda k: abs(n[k]))
            if ax == 2:
                uvs = tuple((p[0] / 100.0, p[1] / 100.0) for p in ps)
            elif ax == 0:
                uvs = tuple((p[1] / 100.0, p[2] / 100.0) for p in ps)
            else:
                uvs = tuple((p[0] / 100.0, p[2] / 100.0) for p in ps)
        i = [self._vert(p, u) for p, u in zip(ps, uvs)]
        self.t += [(i[0], i[1], i[2], face), (i[0], i[2], i[3], face)]

    def tri(self, ps, face, uv=((0.0, 0.0), (1.0, 0.0), (0.5, 1.0))):
        i = [self._vert(p, u) for p, u in zip(ps, uv)]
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

    def cone_x(self, x0, r, depth, cy=0.0, cz=0.0, n=20):
        """A speaker cone with its mouth ring at x0 (radius r) and its apex depth inside (-x), centred on
        (cy, cz). The facing rule ("dir" +x) lets oriented() fix the winding."""
        for j in range(n):
            a0, a1 = 2 * math.pi * j / n, 2 * math.pi * (j + 1) / n
            p0 = (x0, cy + r * math.cos(a0), cz + r * math.sin(a0))
            p1 = (x0, cy + r * math.cos(a1), cz + r * math.sin(a1))
            self.tri([p0, (x0 - depth, cy, cz), p1], ("dir", (1.0, 0.0, 0.0)))
        return self

    def leaf(self, base, tip, w, normal=(0.0, 0.0, 1.0)):
        d = _norm(_sub(tip, base))
        n = _norm(normal)
        s = _cross(n, d)
        if _dot(s, s) < 1e-6:
            s = _cross(d, (0.0, 1.0, 0.0))
        s = _norm(s)
        mid = (base[0] + (tip[0] - base[0]) * 0.55, base[1] + (tip[1] - base[1]) * 0.55,
               base[2] + (tip[2] - base[2]) * 0.55)
        w0, w1 = w / 2.0, w * 0.34
        pts = [(base[0] - s[0] * w0, base[1] - s[1] * w0, base[2] - s[2] * w0),
               (base[0] + s[0] * w0, base[1] + s[1] * w0, base[2] + s[2] * w0),
               (mid[0] + s[0] * w1, mid[1] + s[1] * w1, mid[2] + s[2] * w1),
               (mid[0] - s[0] * w1, mid[1] - s[1] * w1, mid[2] - s[2] * w1)]
        for k, face in enumerate((n, (-n[0], -n[1], -n[2]))):
            o = (0.0, 0.0, 0.0) if k == 0 else (-n[0] * 0.2, -n[1] * 0.2, -n[2] * 0.2)
            q = [(p[0] + o[0], p[1] + o[1], p[2] + o[2]) for p in pts]
            tp = (tip[0] + o[0], tip[1] + o[1], tip[2] + o[2])
            self.quad(q, ("dir", face), uv01=True)
            self.tri([q[3], q[2], tp], ("dir", face))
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
    name = "SM_Pprcx_" + "".join(w.capitalize() for w in key.split("_") if w)
    if name not in MESHES:
        MESHES[name] = mesh_asset(name, md)
    return MESHES[name]


def tilted_box(sx, sy, sz):
    """A box centred on the origin, size sx x sy x sz (pitched by the caller via MD.add)."""
    return MD().box(-sx / 2, sx / 2, -sy / 2, sy / 2, -sz / 2, sz / 2, min(2.0, sx / 4.0))


# ------------------------------------------------------------------ instancing
_sds = [None]
_flagged = set()          # base materials already flagged for ISM use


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
        if _m is not None:                                         # Map Check: ISM use flagged on the base material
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
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """One InstancedStaticMeshComponent actor per (part, mesh, material): transforms queued, flushed once."""

    def __init__(self):
        self.q = {}

    def mesh(self, key, sm, mat, x, y, z, yaw=0.0, s=1.0, no_shadow=False, sy=None, sz=None):
        ent = self.q.setdefault((key, sm, mat, no_shadow), (mat, []))
        ent[1].append(xform(x, y, z, yaw, s, sy, sz))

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
def m_deck(w, d):
    """Paver deck w x d: pale jointed pavers (tops z 12) on a joint bed and a dark sub-slab, with a jointed
    dark border course 1 cm proud at the edge. Base sits on the roof slab."""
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

    def jointed(md, x0, x1, y0, y1, z0, z1, along_x, step=210.0):
        span = (x1 - x0) if along_x else (y1 - y0)
        n = max(1, int(round(span / step)))
        for k in range(n):
            if along_x:
                a, b = x0 + span * k / n, x0 + span * (k + 1) / n - 0.6
                md.box(a, b, y0, y1, z0, z1, 0.4)
            else:
                a, b = y0 + span * k / n, y0 + span * (k + 1) / n - 0.6
                md.box(x0, x1, a, b, z0, z1, 0.4)

    jointed(bord, -w / 2, w / 2, -d / 2, -d / 2 + bw, 6, 13, True)
    jointed(bord, -w / 2, w / 2, d / 2 - bw, d / 2, 6, 13, True)
    jointed(bord, -w / 2, -w / 2 + bw, -d / 2 + bw, d / 2 - bw, 6, 13, False)
    jointed(bord, w / 2 - bw, w / 2, -d / 2 + bw, d / 2 - bw, 6, 13, False)
    sub = MD().box(-w / 2, w / 2, -d / 2, d / 2, 0, 6, 0.5)
    grout = MD().box(-w / 2, w / 2, -d / 2, d / 2, 6, 11, 0.4)      # joint bed: 1 cm joints, not trenches
    tag = f"{int(w)}x{int(d)}"
    return [(f"deck_pave{tag}", pave, "deck"), (f"deck_bord{tag}", bord, "deck_dark"),
            (f"deck_sub{tag}", sub, "deck_dark"), (f"deck_grout{tag}", grout, "stone_mid")]


def m_rail(w, d):
    """Glass balustrade round a w x d deck, inset 12 cm from the edge, placed on the border tops: posts,
    a shoe, glass panes and a steel top rail. The west edge (-x) has a 170 cm gate gap centred at y 0
    (the roof stair side), with a warm cap light at each side of the gap."""
    inset = 12.0
    hw, hd = w / 2 - inset, d / 2 - inset
    gw = 85.0
    runs = [
        ((-hw, -hd), (-hw, -gw)), ((-hw, gw), (-hw, hd)),          # west, with the gate gap
        ((-hw, hd), (hw, hd)), ((hw, hd), (hw, -hd)), ((hw, -hd), (-hw, -hd)),
    ]
    posts, shoe, top_rail, glass, caps = MD(), MD(), MD(), MD(), MD()
    seen = set()

    def put_post(x, y):
        key = (round(x), round(y))
        if key not in seen:
            posts.box(x - 3, x + 3, y - 3, y + 3, 0, 112, 0.6)
            seen.add(key)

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
    for gy in (-gw, gw):                                            # gate posts with warm cap lights
        caps.box(-hw - 5, -hw + 5, gy - 5, gy + 5, 112, 120, 0.8)
    tag = f"{int(w)}x{int(d)}"
    return [(f"rail_post{tag}", posts, "black"), (f"rail_glass{tag}", glass, "glass"),
            (f"rail_shoe{tag}", shoe, "black"), (f"rail_top{tag}", top_rail, "steel"),
            (f"rail_cap{tag}", caps, "glow")]


def m_pool(pw, pd):
    """Long glass-edged pool pw (x) by pd (y), base at the deck top: a tiled floor slab, basin walls on
    three sides with limestone coping, an open water surface (never buried in a solid deck), a frameless
    glass view edge at +x in a steel shoe with a top clamp, entry steps at the west end, a submerged bench
    along the south wall, a ladder, underwater light lenses on the north wall and a tile waterline band."""
    wt = 30.0                     # basin wall thickness
    floor = MD().box(-pw / 2, pw / 2, -pd / 2, pd / 2, 0, 14, 0.8)
    ix0, ix1 = -pw / 2 + wt, pw / 2 - wt
    iy0, iy1 = -pd / 2 + wt, pd / 2 - wt
    wall = MD()
    wall.box(-pw / 2, pw / 2, -pd / 2, -pd / 2 + wt, 0, 92, 1.0)        # south wall
    wall.box(-pw / 2, pw / 2, pd / 2 - wt, pd / 2, 0, 92, 1.0)          # north wall
    wall.box(-pw / 2, -pw / 2 + wt, -pd / 2 + wt, pd / 2 - wt, 0, 92, 1.0)  # west wall
    wall.box(ix1, pw / 2, -pd / 2, pd / 2, 0, 30, 1.0)                 # east curb under the glass
    liner = MD()                                                       # tile band on the inner faces
    liner.box(ix0 + 0.2, ix1 + 0.2, iy0, iy0 + 2.0, 14, 80, 0.3)
    liner.box(ix0 + 0.2, ix1 + 0.2, iy1 - 2.0, iy1, 14, 80, 0.3)
    liner.box(ix0, ix0 + 2.0, iy0, iy1, 14, 80, 0.3)
    liner.box(ix1 - 2.0, ix1, iy0, iy1, 14, 30, 0.3)
    coping = MD()                                                      # limestone coping, butted at the corners
    coping.box(-pw / 2 - 2, pw / 2 - 2, -pd / 2 - 2, -pd / 2 + wt + 2, 92, 100, 1.0)
    coping.box(-pw / 2 - 2, pw / 2 - 2, pd / 2 - wt - 2, pd / 2 + 2, 92, 100, 1.0)
    coping.box(-pw / 2 - 2, -pw / 2 + wt + 2, -pd / 2 + wt + 2, pd / 2 - wt - 2, 92, 100, 1.0)
    shoe = MD().box(ix1 - 3, pw / 2 + 1, -pd / 2, pd / 2, 0, 32, 0.6)   # steel shoe for the glass
    glass = MD().box(ix1 - 0.6, ix1 + 0.6, -pd / 2 + 2, pd / 2 - 2, 30, 95, 0.3)
    clamp = MD().box(ix1 - 2.5, ix1 + 2.5, -pd / 2 + 2, pd / 2 - 2, 93, 97, 0.4)
    water = MD().box(ix0, ix1, iy0, iy1, 66, 68, 0.0)                  # open water surface (top z 68)
    steps = MD()                                                       # entry steps at the west end, top tread awash
    steps.box(ix0, ix0 + 126.0, iy0, iy0 + 150.0, 14, 28, 1.2)
    for k, top in enumerate((76, 58, 40)):
        steps.box(ix0 + k * 42.0, ix0 + (k + 1) * 42.0, iy0, iy0 + 150.0, 28, top, 1.0)
    bench = MD().box(ix0 + 150.0, ix1 - 60.0, iy0, iy0 + 46.0, 14, 36, 1.2)  # submerged bench, south side
    ladder = MD()                                                      # ladder on the south wall
    for lx in (ix1 - 90.0, ix1 - 30.0):
        ladder.box(lx - 2.5, lx + 2.5, iy0 - 4.0, iy0 + 2.0, 30, 108, 0.4)
    for rz in (44.0, 66.0, 88.0):
        ladder.bar((ix1 - 92.5, iy0 - 1.0, rz), (ix1 - 27.5, iy0 - 1.0, rz), 2.4)
    lens = MD()                                                        # underwater light lenses, north wall
    for k in range(4):
        lx = ix0 + (ix1 - ix0) * (k + 0.5) / 4.0
        lens.cyl(lx, iy1 - 2.0, 30, 34, 6.0, 12)
    tag = f"{int(pw)}x{int(pd)}"
    return [(f"pool_floor{tag}", floor, "tile"), (f"pool_wall{tag}", wall, "tile"),
            (f"pool_liner{tag}", liner, "tile"), (f"pool_coping{tag}", coping, "coping"),
            (f"pool_shoe{tag}", shoe, "steel"), (f"pool_glassedge{tag}", glass, "glass"),
            (f"pool_clamp{tag}", clamp, "steel"), (f"pool_water{tag}", water, "water"),
            (f"pool_steps{tag}", steps, "tile"), (f"pool_bench{tag}", bench, "tile"),
            (f"pool_ladder{tag}", ladder, "steel"), (f"pool_lens{tag}", lens, "lens")]


def m_daybed():
    """Daybed facing +x: dark frame, slate mattress, cream bolster pillow and a folded towel."""
    frame = MD().box(-140, 140, -60, 60, 8, 30, 2.0)
    for sx in (-120.0, 120.0):
        for sy in (-48.0, 48.0):
            frame.box(sx - 4, sx + 4, sy - 4, sy + 4, 0, 8, 0.5)
    matt = MD().box(-132, 132, -54, 54, 30, 48, 3.0)
    pillow = MD()
    pillow.add(tilted_box(30, 96, 26), (-108, 0, 58), pitch=-24.0)
    towel = MD().box(30, 90, -30, 30, 48, 52, 1.0)
    return [("daybed_frame", frame, "black"), ("daybed_matt", matt, "slate"),
            ("daybed_pillow", pillow, "pillow"), ("daybed_towel", towel, "pillow")]


def m_side_table():
    top = MD().cyl(0.0, 0.0, 52, 57, 30, 24)
    stem = MD().cyl(0.0, 0.0, 6, 52, 4, 16).cyl(0.0, 0.0, 0, 6, 19, 24)
    return [("stable_top", top, "coping"), ("stable_stem", stem, "black")]


def m_umbrella():
    """Parasol: heavy base disc, pole, and a two-sided fabric canopy cone with a finial."""
    base = MD().cyl(0.0, 0.0, 0, 10, 32, 20)
    pole = MD().cyl(0.0, 0.0, 10, 250, 3.5, 12)
    canopy = MD().lathe(0.0, 0.0, [(250.0, 150.0), (262.0, 110.0), (278.0, 55.0), (288.0, 4.0)], 16, top=True)
    fin = MD().lathe(0.0, 0.0, [(288.0, 2.0), (296.0, 3.0), (300.0, 0.0)], 10, top=False)
    return [("umb_base", base, "black"), ("umb_pole", pole, "black"),
            ("umb_canopy", canopy, "fabric"), ("umb_fin", fin, "brass")]


def m_cabana():
    """Curtained daybed cabana 340 (x) by 300 (y), open front (+x): four posts, a fabric roof slab on
    beams, back and side curtains (two-sided) tied at the front posts, and a daybed inside."""
    posts = MD()
    for sx in (-160.0, 160.0):
        for sy in (-140.0, 140.0):
            posts.box(sx - 5, sx + 5, sy - 5, sy + 5, 0, 250, 1.0)
    beams = MD()
    for sy in (-140.0, 140.0):
        beams.box(-170, 170, sy - 5, sy + 5, 250, 260, 0.8)
    for sx in (-160.0, 160.0):
        beams.box(sx - 5, sx + 5, -135, 135, 250, 260, 0.8)
    roof = MD().box(-178, 178, -158, 158, 260, 268, 1.2)
    valance = MD()
    valance.box(-178, 178, -158, -152, 244, 260, 0.5)
    valance.box(-178, 178, 152, 158, 244, 260, 0.5)
    valance.box(-178, -172, -152, 152, 244, 260, 0.5)
    cur = MD()                                                          # back + side curtains, tied back at front
    cur.box(-168, -162, -140, 140, 40, 250, 0.6)
    cur.box(-166, -60, 132, 138, 60, 250, 0.6)
    cur.box(-166, -60, -138, -132, 60, 250, 0.6)
    tie = MD()                                                          # tie-backs on the front posts
    for sy in (-140.0, 140.0):
        tie.box(152, 168, sy - 8, sy + 8, 150, 158, 0.6)
    bed = MD()
    bed.box(-110, 110, -80, 80, 14, 34, 2.0)
    bed.box(-110, 110, -80, 80, 34, 52, 3.0)
    bol = MD()
    bol.add(tilted_box(26, 130, 24), (-84, 0, 60), pitch=-24.0)
    return [("cab_posts", posts, "black"), ("cab_beams", beams, "black"),
            ("cab_roof", roof, "fabric"), ("cab_valance", valance, "fabric"),
            ("cab_curtain", cur, "fabric"), ("cab_tie", tie, "brass"),
            ("cab_bed", bed, "slate"), ("cab_bolster", bol, "pillow")]


def m_dj():
    """DJ booth facing -x (the DJ faces the pool and the crowd): a riser deck, a counter with a lit
    front panel and stone top carrying two platters and a mixer, and a glow back wall with light strips."""
    riser = MD().box(-260, 260, -320, 320, 0, 25, 1.5)
    body = MD().box(-70, 70, -170, 170, 25, 115, 2.0)
    face = MD().box(70, 74, -150, 150, 35, 105, 0.4)                    # lit front panel, proud of the body
    top = MD().box(-82, 82, -182, 182, 115, 122, 1.0)
    plat = MD()
    for py in (-85.0, 85.0):
        plat.cyl(0.0, py, 122, 127, 26, 24)
        plat.cyl(0.0, py, 127, 131, 8, 16)
    mixer = MD().box(-30, 30, -34, 34, 122, 130, 0.8)
    faders = MD()
    for k in range(4):
        faders.box(-22 + k * 14 - 1, -22 + k * 14 + 1, -20, 20, 130, 133, 0.2)
    back = MD().box(-210, -194, -260, 260, 25, 285, 1.5)                # glow back wall behind the DJ
    strips = MD()                                                       # vertical light strips on the wall face
    for k in range(5):
        strips.box(-193, -190, -200 + k * 100, -192 + k * 100, 45, 265, 0.4)
    return [("dj_riser", riser, "deck_dark"), ("dj_body", body, "black"),
            ("dj_face", face, "glow"), ("dj_top", top, "coping"),
            ("dj_platter", plat, "black"), ("dj_mixer", mixer, "black"),
            ("dj_fader", faders, "steel"), ("dj_backwall", back, "black"),
            ("dj_strip", strips, "glow")]


def m_speaker():
    """Speaker stack: a tall cabinet on a low stand, a woofer and a tweeter cone on the +x front face with
    surround rings, and a glow LED."""
    cab = MD().box(-35, 35, -30, 30, 60, 200, 2.0)
    stand = MD().box(-30, 30, -25, 25, 0, 60, 1.5)
    cone = MD()
    cone.cone_x(36.0, 22.0, 14.0, 0.0, 120.0)                       # woofer mouth flush with the face
    cone.cone_x(36.0, 13.0, 10.0, 0.0, 168.0)                       # tweeter above it
    sur = MD()                                                      # surround rings, just proud of the face
    sur.add(MD().annulus(0.0, 0.0, 0.0, 24.0, 22.0), (35.5, 0.0, 120.0), pitch=90.0)
    sur.add(MD().annulus(0.0, 0.0, 0.0, 15.0, 13.0), (35.5, 0.0, 168.0), pitch=90.0)
    led = MD().box(34, 38, 18, 22, 188, 194, 0.3)
    return [("spk_cab", cab, "black"), ("spk_stand", stand, "black"),
            ("spk_cone", cone, "black"), ("spk_sur", sur, "black"), ("spk_led", led, "lens")]


def m_bar(ln=900):
    """Cocktail-bar counter, length along local x, front facing +y: dark body with a kick recess, a brass
    footrail, a jointed stone top, and two taps."""
    body = MD()
    body.box(-ln / 2, ln / 2, -35, 35, 8, 104, 2.0)
    body.box(-ln / 2 + 12, ln / 2 - 12, -28, 28, 0, 8, 0.8)
    rail = MD()
    rail.box(-ln / 2 + 10, ln / 2 - 10, 38, 44, 22, 27, 0.8)            # footrail proud of the front
    top = MD()
    for k in range(4):                                                  # jointed stone top slabs
        a = -ln / 2 - 12 + (ln + 24) * k / 4
        b = -ln / 2 - 12 + (ln + 24) * (k + 1) / 4 - 0.4
        top.box(a, b, -46, 46, 104, 111, 1.5)
    taps = MD()
    for tx in (-ln / 4, ln / 4):
        taps.cyl(tx, 0.0, 111, 138, 2.5, 10)
        taps.bar((tx, 0.0, 138.0), (tx, 18.0, 138.0), 2.0)
        taps.bar((tx, 18.0, 138.0), (tx, 18.0, 128.0), 1.6)
        taps.box(tx - 6, tx + 6, -6, 6, 111, 115, 0.4)
    return [(f"bar{int(ln)}_body", body, "black"), (f"bar{int(ln)}_rail", rail, "brass"),
            (f"bar{int(ln)}_top", top, "coping"), (f"bar{int(ln)}_tap", taps, "steel")]


def m_backbar(ln=860):
    """Back-bar unit, length along local x, front facing +y: end panels, back panel, three shelves with
    warm strips under them and a lit top strip."""
    frame = MD()
    frame.box(-ln / 2, -ln / 2 + 10, -20, 20, 0, 206, 1.5)
    frame.box(ln / 2 - 10, ln / 2, -20, 20, 0, 206, 1.5)
    frame.box(-ln / 2, ln / 2, -20, -12, 0, 206, 1.0)
    shelves = MD()
    strips = MD()
    for sz in (62, 112, 162):
        shelves.box(-ln / 2 + 10, ln / 2 - 10, -10, 18, sz - 4, sz, 0.5)
        strips.box(-ln / 2 + 10, ln / 2 - 10, 12, 16, sz - 10, sz - 6, 0.3)
    crown = MD().box(-ln / 2, ln / 2, -20, 20, 206, 214, 1.0)
    toplight = MD().box(-ln / 2 + 6, ln / 2 - 6, 14, 18, 198, 202, 0.3)
    return [(f"bbar{int(ln)}_frame", frame, "black"), (f"bbar{int(ln)}_shelf", shelves, "black"),
            (f"bbar{int(ln)}_strip", strips, "glow"), (f"bbar{int(ln)}_crown", crown, "black"),
            (f"bbar{int(ln)}_toplight", toplight, "glow")]


def m_bottle():
    """A necked bottle 30 cm tall for the back-bar shelves."""
    return MD().lathe(0.0, 0.0, [(0.0, 4.5), (16.0, 4.5), (20.0, 3.0), (26.0, 1.4), (30.0, 1.4)], 12, top=True)


def m_stool():
    seat = MD().cyl(0.0, 0.0, 62, 68, 24, 20)
    stem = MD().cyl(0.0, 0.0, 8, 62, 3, 12).cyl(0.0, 0.0, 0, 8, 18, 20)
    ring = MD().lathe(0.0, 0.0, [(24.0, 20.0), (26.0, 20.0)], 20, top=False)
    for k in range(3):                                               # spokes from the stem to the footring
        a = math.radians(120.0 * k)
        ring.bar((3.0 * math.cos(a), 3.0 * math.sin(a), 25.0),
                 (20.0 * math.cos(a), 20.0 * math.sin(a), 25.0), 1.5)
    return [("stool_seat", seat, "slate"), ("stool_stem", stem, "steel"), ("stool_ring", ring, "steel")]


def m_planter(ln=300):
    """Long planter with coping and soil (shrubs stand on the soil, placed by the caller)."""
    pot = MD().box(-ln / 2, ln / 2, -35, 35, 0, 52, 1.5)
    cop = MD()
    cop.box(-ln / 2 - 3, ln / 2 + 3, -38, -32, 52, 57, 0.6)
    cop.box(-ln / 2 - 3, ln / 2 + 3, 32, 38, 52, 57, 0.6)
    cop.box(-ln / 2 - 3, -ln / 2 + 3, -32, 32, 52, 57, 0.6)
    cop.box(ln / 2 - 3, ln / 2 + 3, -32, 32, 52, 57, 0.6)
    soil = MD().box(-ln / 2 + 3, ln / 2 - 3, -32, 32, 48, 53.5, 0.4)
    return [(f"plant{int(ln)}_pot", pot, "stone_mid"), (f"plant{int(ln)}_cop", cop, "coping"),
            (f"plant{int(ln)}_soil", soil, "soil")]


def m_palm_box():
    """Planter box for a real palm (the palm stands on the soil, placed by the caller)."""
    pot = MD().box(-70, 70, -70, 70, 0, 56, 1.5)
    soil = MD().box(-62, 62, -62, 62, 50, 55.5, 0.4)
    return [("palmbox_pot", pot, "stone_mid"), ("palmbox_soil", soil, "soil")]


def m_festoon_pole():
    """Festoon pole 320 tall with a collar and a cap knob (string wires tie in at the top)."""
    pole = MD().cyl(0.0, 0.0, 0, 312, 4.0, 12)
    collar = MD().cyl(0.0, 0.0, 290, 300, 6.0, 12)
    knob = MD().lathe(0.0, 0.0, [(312.0, 5.0), (318.0, 4.0), (322.0, 0.0)], 10, top=False)
    return [("fest_pole", pole, "black"), ("fest_collar", collar, "steel"), ("fest_knob", knob, "brass")]


def m_bulb():
    """Festoon bulb: a small socket over a warm glowing globe."""
    sock = MD().cyl(0.0, 0.0, 8, 14, 2.5, 8)
    globe = MD().lathe(0.0, 0.0, [(8.0, 1.0), (4.0, 4.0), (0.0, 4.2), (-3.0, 2.5)], 10, top=False)
    return [("bulb_sock", sock, "black"), ("bulb_globe", globe, "bulb")]


def m_sign_panel(ln=420):
    """Name sign panel ln wide on two posts, with a lit face strip behind the lettering."""
    panel = MD().box(-ln / 2, ln / 2, -4, 4, 0, 110, 1.5)
    face = MD().box(-ln / 2 + 8, ln / 2 - 8, 4, 6, 12, 98, 0.3)
    posts = MD()
    for sx in (-ln / 2 + 30.0, ln / 2 - 30.0):
        posts.box(sx - 4, sx + 4, -4, 4, -120, 0, 0.6)
    return [(f"sign{int(ln)}_panel", panel, "black"), (f"sign{int(ln)}_face", face, "glow"),
            (f"sign{int(ln)}_post", posts, "black")]


PARTS = {}


def build_pieces():
    """Every club piece's meshes, as {piece: [(part key, mesh, material key)]}."""
    specs = [("daybed", m_daybed()), ("side_table", m_side_table()), ("umbrella", m_umbrella()),
             ("cabana", m_cabana()), ("dj", m_dj()), ("speaker", m_speaker()),
             ("bar900", m_bar(900)), ("backbar860", m_backbar(860)),
             ("stool", m_stool()), ("bottle", [("bottle", mesh_of("bottle", m_bottle()), "bottle")]),
             ("bottle_amber", [("bottle_amber", mesh_of("bottle", m_bottle()), "bottle_amber")]),
             ("plant300", m_planter(300)), ("plant200", m_planter(200)), ("palm_box", m_palm_box()),
             ("festoon_pole", m_festoon_pole()), ("bulb", m_bulb())]
    for (w, d) in SIZES:
        pw, pd = pool_size(w, d)
        specs.append((f"deck{int(w)}x{int(d)}", m_deck(w, d)))
        specs.append((f"rail{int(w)}x{int(d)}", m_rail(w, d)))
        specs.append((f"pool{int(pw)}x{int(pd)}", m_pool(pw, pd)))
    specs.append(("signpanel860", m_sign_panel(860.0)))
    out = {}
    for piece, parts in specs:
        out[piece] = []
        for key, sm, mk in parts:
            out[piece].append((key, sm, mk))
    log("meshes: " + ", ".join(f"{k} {v}" for k, v in sorted(MESH_TRIS.items())))
    return out


def pool_size(w, d):
    """The long pool for a w x d deck."""
    return (round(w * 0.62), round(d * 0.33))


def place(b, piece, cx, cy, z, lx, ly, yaw=0.0, s=1.0):
    for key, sm, mk in PARTS[piece]:
        b.mesh(key, sm, MAT[mk], cx + lx, cy + ly, z, yaw, s, no_shadow=(mk in NO_SHADOW_MATS))


def put(b, piece, cx, cy, z, lx, ly, yaw=0.0):
    place(b, piece, cx, cy, z, lx, ly, yaw)


def place_shrub(b, x, y, z, s):
    if MAT_OK.get("shrub"):
        b.mesh("shrub", SHRUB, None, x, y, z, 0.0, s)


def place_palm(b, x, y, z, s):
    if MAT_OK.get("palm"):
        b.mesh("palm", PALM, None, x, y, z, 0.0, s)


def planter_row(b, cx, cy, z, lx0, ly0, lx1, ly1, n, rng):
    """Long planters from (lx0, ly0) to (lx1, ly1) (axis-aligned runs), shrubs on the soil."""
    dx, dy = lx1 - lx0, ly1 - ly0
    ln = math.hypot(dx, dy) / n
    piece = "plant300" if ln >= 250 else "plant200"
    mlen = 300.0 if piece == "plant300" else 200.0
    for i in range(n):
        t = (i + 0.5) / n
        x, y = lx0 + dx * t, ly0 + dy * t
        yaw = 0.0 if abs(dy) < 1 else 90.0
        put(b, piece, cx, cy, z, x, y, yaw)
        offs = []
        for k in range(3):                                           # shrubs inside the real planter length
            offs.append(-mlen / 2 + 40 + (mlen - 80) * (k + 0.5) / 3)
        for off in offs:
            wx, wy = local(cx + x, cy + y, yaw, off, 0)
            place_shrub(b, wx, wy, z + 53.5, rng.uniform(0.48, 0.60))


def bottles_on_shelf(b, bx, by, z, yaw, ln, shelf_zs, rng):
    """Necked bottles along each back-bar shelf, alternating glass tints."""
    n = max(2, int(ln / 55.0))
    for sz in shelf_zs:
        for i in range(n):
            off = -ln / 2 + 30 + (ln - 60) * (i + 0.5) / n
            wx, wy = local(bx, by, yaw, off, 2)
            piece = "bottle_amber" if (i + int(sz)) % 3 == 0 else "bottle"
            for key, sm, mk in PARTS[piece]:
                b.mesh(key, sm, MAT[mk], wx, wy, z + sz, rng.uniform(0.0, 360.0), 1.0,
                       no_shadow=(mk in NO_SHADOW_MATS))
            count("bottle")


def festoon_run(b, wires, cx, cy, zroof, p0, p1, sag=55.0):
    """One sagging wire with bulbs between two local points (lz relative to the deck base)."""
    steps = max(4, int(math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / 60.0))
    prev = p0
    for i in range(1, steps + 1):
        t = i / float(steps)
        p = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
             p0[2] + (p1[2] - p0[2]) * t - sag * 4 * t * (1 - t))
        wires.bar(prev, p, 1.1)
        if i < steps:
            for key, sm, mk in PARTS["bulb"]:
                b.mesh(key, sm, MAT[mk], cx + p[0], cy + p[1], zroof + p[2] - 14, 0.0, 1.0,
                       no_shadow=(mk in NO_SHADOW_MATS))
            count("bulb")
        prev = p


def flush_wire(b, wires, cx, cy, zroof, idx):
    if wires.t:
        b.mesh(f"wire{idx}", mesh_of(f"wire{idx}", wires), MAT["black"], cx, cy, zroof, 0.0, 1.0)
        count("wire")


# ------------------------------------------------------------------ club layout
def build_club(b, cx, cy, zroof, w, d, idx, name):
    """One pool club on a w x d deck centred on (cx, cy), base on the roof at zroof, yaw 0 (+x to the bay)."""
    z = zroof + DECK_TOP
    rng = random.Random(SEED + idx * 173)
    pw, pd = pool_size(w, d)
    for key, sm, mk in PARTS[f"deck{int(w)}x{int(d)}"]:
        b.mesh(key, sm, MAT[mk], cx, cy, zroof, 0.0, 1.0, no_shadow=(mk in NO_SHADOW_MATS))
    count("deck")
    for key, sm, mk in PARTS[f"rail{int(w)}x{int(d)}"]:
        b.mesh(key, sm, MAT[mk], cx, cy, zroof + 13, 0.0, 1.0, no_shadow=(mk in NO_SHADOW_MATS))
    count("rail")

    # long glass-edged pool along the north half, glass view edge at +x
    px, py = -0.07 * w, 0.26 * d
    place(b, f"pool{int(pw)}x{int(pd)}", cx, cy, z, px, py)
    count("pool")
    point_light(f"pool{idx}", cx + px, cy + py, z + 260, 55.0, 900.0, 6000.0)

    # daybed row south of the pool, facing the view (+x), with side tables and umbrellas
    nbed = 4 if w >= 2800 else 3
    xs = [-0.32 * w + (0.57 * w) * i / max(1, nbed - 1) for i in range(nbed)]
    for i, bx in enumerate(xs):
        put(b, "daybed", cx, cy, z, bx, -0.12 * d, 0.0)
        if i < nbed - 1:
            put(b, "side_table", cx, cy, z, (bx + xs[i + 1]) / 2, -0.12 * d, 0.0)
    count("daybed", nbed)
    for ux in (xs[0] - 0.06 * w, xs[-1] + 0.06 * w):
        put(b, "umbrella", cx, cy, z, ux, -0.12 * d, 0.0)
    count("umbrella", 2)

    # curtained daybed cabanas at the west-south corner, clear of the daybed row and the bar
    cab_spots = [(-0.42 * w, -0.30 * d)]
    if w >= 2800:
        cab_spots.append((-0.15 * w, -0.30 * d))
    for (cbx, cby) in cab_spots:
        put(b, "cabana", cx, cy, z, cbx, cby, 0.0)
    count("cabana", len(cab_spots))

    # DJ booth at the east end facing west over the pool, glow back wall with the club name
    djx, djy = 0.38 * w, 0.26 * d
    put(b, "dj", cx, cy, z, djx, djy, 180.0)
    count("dj")
    for oy in (-0.16 * d, 0.16 * d):
        put(b, "speaker", cx, cy, z, djx - 0.10 * w, djy + oy, 180.0 + (18.0 if oy > 0 else -18.0))
    count("speaker", 2)
    spawn_text(f"djname{idx}", name, cx + djx + 182, cy + djy, z + 220, 180.0, 44.0)
    point_light(f"dj{idx}", cx + djx, cy + djy, z + 300, 90.0, 850.0, 2700.0)

    # cocktail bar along the south edge: back bar against the rail, counter in front, stools facing it
    barx, bary = 0.12 * w, -0.36 * d
    put(b, "backbar860", cx, cy, z, barx, bary - 95, 0.0)
    put(b, "bar900", cx, cy, z, barx, bary + 60, 0.0)
    for i in range(5):
        put(b, "stool", cx, cy, z, barx - 300 + i * 150, bary + 200, 180.0)
    count("bar")
    bottles_on_shelf(b, cx + barx, cy + bary - 95, z, 0.0, 860.0, (62, 112, 162), rng)
    put(b, "signpanel860", cx, cy, z + 300, barx, bary - 95, 0.0)
    spawn_text(f"barname{idx}", name, cx + barx, cy + bary - 95 + 8, z + 300 + 58, 90.0, 46.0)
    point_light(f"bar{idx}", cx + barx, cy + bary + 60, z + 240, 70.0, 800.0, 2700.0)

    # palms in planter boxes at the south-east and mid-south, planters along the south rail
    for (plx, ply) in ((w / 2 - 330, -d / 2 + 200), (-0.30 * w, -d / 2 + 330)):
        put(b, "palm_box", cx, cy, z, plx, ply, 0.0)
        place_palm(b, cx + plx, cy + ply, z + 55.5, 0.55)
    count("palm_box", 2)
    planter_row(b, cx, cy, z, -w / 2 + 330, -d / 2 + 105, -0.02 * w, -d / 2 + 105, 2, rng)

    # string lights: festoon poles at the deck corners (no north-east pole: the DJ booth stands there;
    # the south-west pole stands in from the corner, clear of the cabana) and at the pool corners,
    # runs along the edges and across the pool
    pole_pts = []
    for (qx, qy) in ((-w / 2 + 250, d / 2 - 250), (-w / 2 + 500, -d / 2 + 250),
                     (w / 2 - 250, -d / 2 + 250), (w / 2 - 250, -80),
                     (px - pw / 2 - 80, py + pd / 2 + 80), (px + pw / 2 + 80, py + pd / 2 + 80)):
        put(b, "festoon_pole", cx, cy, z, qx, qy, 0.0)
        pole_pts.append((qx, qy, DECK_TOP + 322))
    count("festoon_pole", len(pole_pts))
    wires = MD()
    runs = [(pole_pts[1], pole_pts[2]), (pole_pts[1], pole_pts[0]), (pole_pts[2], pole_pts[3]),
            (pole_pts[3], pole_pts[5]), (pole_pts[4], pole_pts[5]), (pole_pts[0], pole_pts[4])]
    for p0, p1 in runs:
        festoon_run(b, wires, cx, cy, zroof, p0, p1)
    flush_wire(b, wires, cx, cy, zroof, idx)
    point_light(f"deck{idx}", cx - 0.1 * w, cy + 0.02 * d, z + 200, 40.0, 800.0, 2700.0)


# ------------------------------------------------------------------ roof finding (hang_rooftops.py's method)
_IGN = []


def hidden_actors():
    """Actors the roof traces look through: every actor whose meshes are all hidden (jobs hide old buildings
    and keep their collision on). Our own are all destroyed before the scan."""
    out = []
    for a in ea.get_all_level_actors():
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            out.append(a)
    return out


def roof_at(clear, x, y):
    """(top z, label of the actor hit) under (x, y): the same downward complex trace as Clearance.ground(),
    past World Partition HLOD stand-ins and hidden actors; this job's own pieces are destroyed at the start."""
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


def host_match(who, cluster):
    """True when a trace hit on `who` is the cluster host's own roof surface. towx_ matches need the "_"
    boundary (block B_N2 must not match B_N20_*); real buildings match their own rooftop slab label exactly,
    so a trace on a neighbour's same-height roof never counts as the host's."""
    if cluster["kind"] == "real":
        return who == cluster["label"]
    tag = "towx_" + cluster["tag"]
    return who == tag or who.startswith(tag + "_")


def dressed_boxes(clear):
    """Boxes of every piece an earlier downtown-roof job placed, from the Clearance scan."""
    out = []
    for box, label in clear.boxes:
        if box is None:
            continue
        if label.startswith(DRESSED_PREFIXES):
            out.append((box, label))
    log(f"dressed-roof pieces from earlier jobs: {len(out)} boxes ({', '.join(sorted(DRESSED_PREFIXES))})")
    return out


def scan(clear):
    """Flat roof points on the downtown grid, clustered by (host actor, height). Returns roof clusters with
    a bounding box (expanded by one lattice step: a flat point's roof extends past the sample)."""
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
    out.sort(key=lambda c: -((c["bbox"][1] - c["bbox"][0]) * (c["bbox"][3] - c["bbox"][2])))
    log(f"roof clusters: {len(out)} flat roof planes (real slabs and tower roofs, >=15 m up)")
    for c in out[:40]:
        bb = c["bbox"]
        log(f"  roof {c['label']} [{c['kind']}] z {c['z']:.0f} ({(c['z'] - CP.G) / 100:.0f} m up), "
            f"{(bb[1] - bb[0]) / 100:.0f} x {(bb[3] - bb[2]) / 100:.0f} m traced, {c['npts']} flat points")
    return out


def cluster_dressed(cluster, dboxes):
    """True when an earlier job's rooftop piece sits on this roof plane (within 2 m of its traced area)."""
    bb = cluster["bbox"]
    z0, z1 = cluster["z"], cluster["z"] + CHECK_H
    for (box, label) in dboxes:
        if box[1] < bb[0] - 200 or box[0] > bb[1] + 200 or box[3] < bb[2] - 200 or box[2] > bb[3] + 200:
            continue
        if box[5] < z0 - 100 or box[4] > z1:
            continue
        return label
    return None


def clearance_ok(clear, cluster, cx, cy, z, w, d):
    """The 4 m clearance check over the club box. For a generated tower, only the host tower's own pieces
    may block (its whole-tower bounding box covers its own roof; obs_deck.py makes the same exception) -
    every other actor still blocks, and the protected areas / bay water always block."""
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2
    why = clear.blocked_by(x0, x1, y0, y1, z + 1, z + CHECK_H, margin=MARGIN)
    if why is None:
        return True, ""
    if cluster["kind"] != "towx":
        return False, why
    if why.startswith("protected"):
        return False, why
    accepted = ("towx_" + cluster["tag"], "towx_beacons")
    try:
        hits = clear._hits((x0, x1, y0, y1, z + 1, z + CHECK_H), MARGIN)  # noqa: SLF001 - obs_deck precedent
        labels = {clear.boxes[i][1] for i in hits if clear.boxes[i][0] is not None}
    except Exception as e:  # noqa: BLE001
        return False, f"towx exception unavailable ({e}); first blocker {why}"
    bad = sorted(lb for lb in labels if not any(lb == a or lb.startswith(a + "_") for a in accepted))
    if bad:
        return False, bad[0]
    return True, ""


def support_ok(clear, cluster, cx, cy, z, w, d):
    """Dense trace grid over the club deck: every sample must land on the host roof at the one height. For
    towx_ towers a ring 2 m outside the deck is sampled too, so same-mesh clutter (penthouse, parapet,
    crane base) just outside the rail also rejects the spot (the 4 m margin cannot see inside one mesh)."""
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
    per = []                                                     # dense perimeter, inset 20 cm (the rail line)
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


def try_club(clear, cluster, w, d, tries=40):
    """Search centre-out inside the traced flat area for one validated spot. Returns (cx, cy) or None."""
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
        ok, why = clearance_ok(clear, cluster, gx, gy, cluster["z"], w, d)
        if not ok:
            continue
        ok, _bad = support_ok(clear, cluster, gx, gy, cluster["z"], w, d)
        if not ok:
            continue
        return gx, gy
    return None


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")

    clear = CC.Clearance(own_prefix=P, log=log)
    _IGN[:] = hidden_actors()
    log(f"roof traces look through {len(_IGN)} hidden actors (and HLOD stand-ins)")
    build_materials()
    global PARTS
    PARTS = build_pieces()
    b = Batch()
    clusters = scan(clear)
    dboxes = dressed_boxes(clear)

    clubs = []           # (cx, cy) of each club placed, for the minimum separation
    for cluster in clusters:
        if len(clubs) >= MAX_CLUBS:
            break
        if any(math.hypot((cluster["bbox"][0] + cluster["bbox"][1]) / 2 - px,
                          (cluster["bbox"][2] + cluster["bbox"][3]) / 2 - py) < MIN_SEP for (px, py) in clubs):
            log(f"roof {cluster['label']} too close to a club already placed: skipped")
            continue
        dressed = cluster_dressed(cluster, dboxes)
        if dressed:
            log(f"roof {cluster['label']} already dressed by earlier job ({dressed}): skipped")
            continue
        found = None
        for (w, d) in SIZES:
            spot = try_club(clear, cluster, w, d)
            if spot:
                found = (spot[0], spot[1], w, d)
                break
        if not found:
            log(f"no validated club spot on roof {cluster['label']} at z {cluster['z']:.0f}: skipped")
            continue
        cx, cy, w_used, d_used = found
        idx = len(clubs) + 1
        name = NAMES[(idx - 1) % len(NAMES)]
        # claim the club box before building, so a later club cannot overlap it
        clear.claim(cx - w_used / 2, cx + w_used / 2, cy - d_used / 2, cy + d_used / 2,
                    cluster["z"] + 1, cluster["z"] + CHECK_H)
        build_club(b, cx, cy, cluster["z"], w_used, d_used, idx, name)
        count("club")
        clubs.append((cx, cy))
        log(f"club {idx}: '{name}' ({w_used / 100:.0f} x {d_used / 100:.0f} m) on {cluster['label']} "
            f"roof at ({cx:.0f},{cy:.0f},{cluster['z']:.0f}), {(cluster['z'] - CP.G) / 100:.0f} m over the street")

    b.flush()
    log("placed counts: " + (", ".join(f"{k} {v}" for k, v in sorted(placed.items())) or "nothing"))
    log(f"clubs built: {len(clubs)} (target up to {MAX_CLUBS}; each on its own downtown roof)")
    log(f"skipped {clear.skipped} spots that were not clear")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
