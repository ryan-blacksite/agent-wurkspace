"""par_rooftop_gardens: downtown rooftop gardens on 4 to 6 roofs (job 391 of the office swarm; photoreal pass job 533).

SWARM.md job 391, word for word:
"Downtown rooftop gardens on 4 to 6 roofs: glass greenhouses, pergolas, raised beds, a garden bar, lounge chairs"
Label prefix prgx_, folder City/Paradise/RooftopGardens.

Where (SWARM.md, "Play and wonder (386-395, Dec 13): add-only"): additions only, your own prefix and folder,
city_clear.Clearance before every piece, stand on clear.ground / the traced roof, invented names, no people, no real
brands, no browns on furniture. "391 and 393 find towers and roofs the way city_rooftops.py does, never Ryan's tower,
never a roof or wall another job already dressed (skybridges 327, sky pools 369, rooftop cinemas 382)".

Photoreal pass (SWARM.md job 533, a different AI family from the author): real project materials first
(M_PLZ_*, M_Furn_*, M_Rwx_*, M_SGN_*, MI_Lifex_* leaf/flower materials, MI_SF_Glass) with the built material as
fallback, real leaf-card meshes (SM_Lifex_LeafA/B) mixed into the built shrubs, and the detail lifted: grasses and
flower spikes between the bed shrubs, vine-covered pergola posts with a hanging lit lantern, a lit back-bar display
behind real glass, a beer tap and glasses, greenhouse ridge cap, gutters, downspouts, pendant light and spare pots,
in-ground path light strips, folded towels, and a tray and vase on the side tables. Fixes: the greenhouse curb's
coplanar corner overlaps, the sign panel cutting into its header, bottles and potted plants sunk into their
shelves/rims, the open-bottomed festoon bulbs, and a roof-host match that compared only the first four characters.
What the original placed, it still places where it placed it.

What it builds (prefix prgx_, folder City/Paradise/RooftopGardens, own materials and meshes in
/Game/City/Paradise/RooftopGardens, plus reused project materials and leaf-card meshes):
- Roofs are found downtown the way hang_rooftops.py (job 265) finds them: a 6 m lattice of downward traces past
  World Partition HLOD stand-ins and hidden actors, keeping flat points on the real buildings' own "_rooftop" slab
  (hqk_/bldk_/entx_) and on generated downtown towers (towx_, one mesh per block, accepted only where the trace hits
  that tower's own actor), at least 15 m over street datum G, clustered by (host actor, height). Ryan's tower is
  outside the scanned grid and is a protected area to Clearance anyway, so it can never be chosen.
- A roof plane another job has already dressed is skipped whole: if any piece from the hangout layer (hrtx_),
  downtown amenities (amdtx_), sky pools (pskx_), skybridges (wsbx_), rooftop cinemas (prcx_), night lights
  (nl332x_) or the observation deck (obsx_) sits on that roof plane, the roof is dropped and logged. One garden per
  roof plane and per host building, gardens at least 80 m apart, up to six. Largest traced roofs first.
- A garden spot (25x19 m down to 19x15 m, either orientation) is searched centre-out inside the traced flat area
  and must pass all of: city_clear.Clearance over its footprint with a 4 m margin (for real buildings a literal
  is_clear(); for towx_ towers only the host tower's own whole-tower bounding box may block, the exception
  hang_rooftops.py and obs_deck.py make, because that box covers its own roof - every other actor, rtopx_ plant
  included, still blocks at the full margin); no dressed-roof piece within 4 m of the footprint; and a dense trace
  grid over the whole deck (plus a 2 m ring outside it on towx_ towers) landing on the host roof at the one height,
  so parapet tops, penthouses and slab edges reject the spot. The validated box is then claimed. Everything not
  validated is skipped and logged.
- Each garden, on a pale paver deck with a dark border and a stone path from the west gate on a dark sub-slab,
  glass balustrade round the edge (gate gap in the west rail): a glass greenhouse (white aluminium frame, segmented
  glass walls, pitched glass roof with rafters, gable glass, a glazed door, two planting benches with pots and
  shrubs inside); a black-metal pergola lounge (stone bench, two lounge chairs facing the bay, side table);
  a garden bar along the south edge (finned dark counter with a stone top and footrail, a stocked back-bar with
  lit bottles, four stools, a lit invented-name sign on posts over the working gap); two long raised beds (black
  metal edging, pale coping, soil, an irrigation pipe and rows of shrubs) with a potting bench at their west end;
  planters with shrubs south of the pergola and by the beds; festoon poles with sagging string-light wires and
  warm bulbs over the beds; two lounge chairs facing the bay (or a stone bench on smaller decks) in the middle
  strip; two low warm point lights. Every garden has a greenhouse, a pergola, raised beds, a garden bar and lounge
  chairs. All meshes are generated here at run time (the city_rooftops.py / hang_rooftops.py raw-mesh machinery
  copied in, nothing imported across jobs), plus the project's real leaf-card clusters; no engine primitives,
  no people, no real brands, no browns.
- Additions only. Destroys only its own prgx_ actors at the start (re-running is safe). Removes: nothing, hides
  nothing. Instanced: one actor per part across the whole job.

Run in the live editor (PC session only):
    py "Scripts/par_rooftop_gardens.py"
Log: par_rooftop_gardens.txt next to this script.
Model: SubQ Savant 1.4 Free (photoreal pass; base script by Muse Ember)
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

P = "prgx_"
FOLDER = "City/Paradise/RooftopGardens"
ASSETS = "/Game/City/Paradise/RooftopGardens"

SHRUB = "/Game/Exterior/Props/SM_ext_shrub"            # on main: unreal/Content/Exterior/Props/SM_ext_shrub.uasset
GLASS_EXISTING = "/Game/City/Storefronts/MI/MI_SF_Glass"  # on main: unreal/Content/City/Storefronts/MI/MI_SF_Glass.uasset
# Real leaf-card clusters (the street planting kit), used to fill out the built shrubs and planting.
KIT_PATHS = {
    "leaf_a": "/Game/City/StreetLife/SM_Lifex_LeafA",   # on main: Content/City/StreetLife/SM_Lifex_LeafA.uasset
    "leaf_b": "/Game/City/StreetLife/SM_Lifex_LeafB",   # on main: Content/City/StreetLife/SM_Lifex_LeafB.uasset
}
KITM = {}                # kit key -> loaded mesh (load_kit)

# ------------------------------------------------------------------ roof finding (hang_rooftops.py's method)
STEP = 600.0             # scan lattice (6 m)
ROOF_MIN = 1500.0        # a roof must be at least this far above street datum G (15 m)
FLAT_TOL = 60.0          # neighbours / support samples count as the same roof within this (cm)
FLAT_R = 320.0           # neighbour sampling radius for the flat test
FLAT_NEED = 6            # of the 8 neighbours
MARGIN = 400.0           # keep 4 m clear of rooftop plant, parapets, cores and hatches
CHECK_H = 450.0          # clearance height over the deck (festoon pole top is deck + 330)
DECK_TOP = 12.0          # paver tops over the roof slab
MAX_GARDENS = 6
MAX_LIGHTS = 12          # two per garden
MIN_SEP = 8000.0         # gardens at least 80 m apart
SEED = 39117

ROOF_SURFACE = re.compile(r"_rooftop(_\d+)?$")   # the real buildings' own roof slab (city_rooftops.py's rule)
REAL_PREFIXES = ("hqk_", "bldk_", "entx_")
# jobs that dress downtown roofs: a roof plane carrying any of their pieces is already dressed and is skipped whole
DRESSED_PREFIXES = ("hrtx_", "amdtx_", "pskx_", "wsbx_", "prcx_", "nl332x_", "obsx_", "pobx_")
DressedBox = []          # filled in run(): [(box, label)] for those prefixes, from the Clearance scan

SIZES = [(2500.0, 1900.0), (2300.0, 1750.0), (2100.0, 1600.0), (1900.0, 1500.0)]   # deck (w along x, d along y)
NAMES = ["THE SKY GARDEN", "VERDANT ROOF GARDEN", "AERIE GREENHOUSE BAR", "THE ORCHARD ROOF",
         "JARDIN ALTO", "GREENHOUSE TERRACE"]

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


MAT = {}
MAT_OK = {}
NO_SHADOW_MATS = ("glass", "glow", "water")

# Existing project materials first (reuse before making new ones), each with the built material as a
# fallback when the path is missing on this branch. Every path checked under unreal/Content/.
EXISTING_MATS = {
    "deck": "/Game/City/Plazas/M_PLZ_Stone",
    "deck_dark": "/Game/City/Plazas/M_PLZ_StoneDark",
    "stone": "/Game/City/Plazas/M_PLZ_White",
    "stone_mid": "/Game/City/Plazas/M_PLZ_Concrete",
    "dark_stone": "/Game/City/Plazas/M_PLZ_Black",
    "paint": "/Game/City/Plazas/M_PLZ_White",
    "steel": "/Game/City/Plazas/M_PLZ_Steel",
    "black": "/Game/City/Furniture/M_Furn_DarkMetal",
    "fabric": "/Game/City/RiverWalk/Life/M_Rwx_CanvasWhite",
    "slate": "/Game/City/RiverWalk/Life/M_Rwx_CushionCharcoal",
    "glow": "/Game/City/Signage/M_SGN_GlowWarm",
    "leaf": "/Game/City/StreetLife/MI_Lifex_Leaf_s1",
    "leaf_light": "/Game/City/StreetLife/MI_Lifex_Leaf_s3",
    "bloom_white": "/Game/City/StreetLife/M_Lifex_FlowerWhite",
    "bloom_pink": "/Game/City/StreetLife/M_Lifex_FlowerRed",
    "bloom_gold": "/Game/City/StreetLife/M_Lifex_FlowerGold",
    "water": "/Game/City/Plazas/M_PLZ_Water",
}


def build_materials():
    specs = {
        "deck": ("M_Prgx_DeckStone", (0.60, 0.59, 0.56), 0.62, 0.0, None),
        "deck_dark": ("M_Prgx_DeckDark", (0.08, 0.08, 0.09), 0.55, 0.15, None),
        "stone": ("M_Prgx_WhiteStone", (0.80, 0.80, 0.78), 0.35, 0.0, None),
        "stone_mid": ("M_Prgx_StoneMid", (0.50, 0.50, 0.49), 0.70, 0.0, None),
        "dark_stone": ("M_Prgx_DarkStone", (0.08, 0.08, 0.09), 0.45, 0.0, None),
        "paint": ("M_Prgx_PaintWhite", (0.82, 0.83, 0.82), 0.35, 0.40, None),
        "steel": ("M_Prgx_Steel", (0.56, 0.56, 0.58), 0.32, 1.0, None),
        "black": ("M_Prgx_BlackMetal", (0.035, 0.035, 0.040), 0.40, 0.85, None),
        "fabric": ("M_Prgx_FabricWhite", (0.78, 0.78, 0.75), 0.92, 0.0, None),
        "slate": ("M_Prgx_FabricSlate", (0.22, 0.26, 0.31), 0.92, 0.0, None),
        "soil": ("M_Prgx_Soil", (0.030, 0.030, 0.030), 0.95, 0.0, None),
        "glow": ("M_Prgx_GlowWarm", (1.00, 0.62, 0.30), 0.40, 0.0, 3.0),
        "bottle_teal": ("M_Prgx_BottleTeal", (0.05, 0.28, 0.30), 0.15, 0.0, 0.4),
        "bottle_green": ("M_Prgx_BottleGreen", (0.05, 0.20, 0.08), 0.15, 0.0, 0.4),
        "bottle_clear": ("M_Prgx_BottleClear", (0.50, 0.55, 0.55), 0.10, 0.0, 0.3),
        "leaf": ("M_Prgx_Leaf", (0.035, 0.120, 0.045), 0.75, 0.0, None),
        "leaf_light": ("M_Prgx_LeafLight", (0.090, 0.170, 0.050), 0.70, 0.0, None),
        "stem": ("M_Prgx_Stem", (0.020, 0.080, 0.030), 0.80, 0.0, None),
        "bloom_white": ("M_Prgx_BloomWhite", (0.82, 0.82, 0.76), 0.60, 0.0, 0.15),
        "bloom_pink": ("M_Prgx_BloomPink", (0.55, 0.18, 0.30), 0.60, 0.0, 0.15),
        "bloom_gold": ("M_Prgx_FlowerGold", (0.72, 0.55, 0.16), 0.60, 0.0, 0.15),
        "vine": ("M_Prgx_Vine", (0.030, 0.110, 0.040), 0.80, 0.0, None),
        "water": ("M_Prgx_Water", (0.020, 0.050, 0.070), 0.05, 0.20, None),
    }
    reused = 0
    for key, (name, rgb, rough, metal, emit) in specs.items():
        path = EXISTING_MATS.get(key)
        m = unreal.load_asset(path) if path and unreal.EditorAssetLibrary.does_asset_exist(path) else None
        if m is not None:
            MAT[key] = m
            reused += 1
        else:
            MAT[key] = make_mat(name, rgb, rough, metal, emit)
        MAT_OK[key] = True
    log(f"materials: {reused} existing project materials reused, {len(specs) - reused} built")
    if unreal.EditorAssetLibrary.does_asset_exist(GLASS_EXISTING):
        MAT["glass"] = unreal.load_asset(GLASS_EXISTING)
        log(f"greenhouse/rail glass: existing {GLASS_EXISTING}")
    else:
        MAT["glass"] = make_mat("M_Prgx_Glass", (0.03, 0.045, 0.06), 0.03, 0.4)
        log("greenhouse/rail glass: own dark glass (storefront glass not found)")
    MAT_OK["glass"] = True
    MAT_OK["shrub"] = unreal.EditorAssetLibrary.does_asset_exist(SHRUB)
    if not MAT_OK["shrub"]:
        log(f"{SHRUB} not found: beds and planters get soil only")


def load_kit():
    """Real leaf-card clusters when they exist on this branch (a missing one only loses the upgrade)."""
    for key, path in KIT_PATHS.items():
        if not unreal.EditorAssetLibrary.does_asset_exist(path):
            log(f"kit mesh {key}: {path} missing, built planting only")
            continue
        m = unreal.load_asset(path)
        if m is not None:
            KITM[key] = m
    log(f"kit meshes: {', '.join(sorted(KITM)) or 'none'}")


# ------------------------------------------------------------------ generated meshes (no engine primitives)
# The raw-mesh machinery of city_rooftops.py / hang_rooftops.py, copied here (nothing is imported across jobs):
# every piece is a real mesh built once from raw triangles, each carrying one material. Local frame: base at z 0,
# centred on x 0, y 0 unless a builder says otherwise.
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
        else:                                                      # world-scale planar UVs (1 unit = 1 m): a reused
            d1, d2 = _sub(ps[1], ps[0]), _sub(ps[3], ps[0])         # project texture tiles instead of stretching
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

    def leaf(self, base, tip, w, normal=(0.0, 0.0, 1.0)):
        """A tapered leaf card (two segments, front and back faces 0.2 cm apart) from base to tip, w wide."""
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
    name = "SM_Prgx_" + "".join(w.capitalize() for w in key.split("_") if w)
    if name not in MESHES:
        MESHES[name] = mesh_asset(name, md)
    return MESHES[name]


def tilted_box(sx, sy, sz):
    """A box centred on the origin, size sx x sy x sz (tilted by the caller via MD.add)."""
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
def m_deck(w, d):
    """Paver deck for a w x d garden: pale 110 cm pavers with 2 cm joints (tops z 12) on a joint bed and a dark
    sub-slab (z 0..6), a jointed dark border course 1 cm proud at the edge, in-ground light strips along the
    path, and a jointed pale stone path (tops z 14) from the west gate (y 0) east to the beds. Placed with its
    base on the roof slab."""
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
        """A coping run built as jointed stones (0.6 cm joints), not one long box."""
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
    grout = MD().box(-w / 2, w / 2, -d / 2, d / 2, 6, 11, 0.4)      # joint bed: 1 cm deep joints, not trenches
    path = MD()
    pxa, pxb = -w / 2 + 22.0, -w / 2 + 1000.0
    npth = max(1, int(round((pxb - pxa) / 90.0)))
    for k in range(npth):                                           # jointed stone path slabs
        a = pxa + (pxb - pxa) * k / npth
        b = pxa + (pxb - pxa) * (k + 1) / npth - 0.4
        path.box(a, b, -75, 75, 12, 14, 0.5)
    thr = MD().box(-w / 2, -w / 2 + 22.0, -75, 75, 13, 14, 0.4)      # threshold in the gate, flush with the path
    glow = MD()                                                     # in-ground light strips along the path
    glow.box(-w / 2 + 40.0, -w / 2 + 980.0, -82.0, -78.0, 12, 13.2, 0.3)
    glow.box(-w / 2 + 40.0, -w / 2 + 980.0, 78.0, 82.0, 12, 13.2, 0.3)
    tag = f"{int(w)}x{int(d)}"
    return [(f"deck_pave{tag}", pave, "deck"), (f"deck_bord{tag}", bord, "deck_dark"),
            (f"deck_sub{tag}", sub, "deck_dark"), (f"deck_grout{tag}", grout, "stone_mid"),
            (f"deck_path{tag}", path, "stone_mid"), (f"deck_thr{tag}", thr, "stone_mid"),
            (f"deck_glow{tag}", glow, "glow")]


def m_rail(w, d):
    """Glass balustrade round a w x d deck, inset 12 cm from the edge, placed on the border tops: posts, a shoe,
    glass panes and a steel top rail. The west edge (-x) has a 170 cm gate gap centred at y 0, with a warm cap
    light at each side of the gap (the stone path leads to it)."""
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


GH_POT_XS = (-210.0, -70.0, 70.0, 210.0)
GH_BENCH_YS = (-100.0, 100.0)
GH_BENCH_TOP = 72.0


def gh_pot_offsets():
    return [(px, by) for by in GH_BENCH_YS for px in GH_POT_XS]


def m_greenhouse():
    """Glass greenhouse 700 (x) by 440 (y), curb z 0..18, eaves at 210, ridge at 320 along x: white frame
    (curb, corner posts, wall mullions, eave and ridge beams, roof rafters, a glazed door in the south wall with
    its posts, header and pull handle), segmented glass panes butted between the mullions, pitched glass roof
    panels, gable glass triangles inset inside the end frames, and two planting benches inside carrying solid
    stone pots with soil discs (the shrubs stand on the soil discs, placed by the caller)."""
    frame = MD()
    # curb, perimeter strips butted at the corners (the long strips stop at the end strips)
    frame.box(-342, 342, -220, -212, 0, 18, 0.8)
    frame.box(-342, 342, 212, 220, 0, 18, 0.8)
    frame.box(-350, -342, -220, 220, 0, 18, 0.8)
    frame.box(342, 350, -220, 220, 0, 18, 0.8)
    for sx in (-1.0, 1.0):                                          # corner posts
        for sy in (-1.0, 1.0):
            frame.box(sx * 346 - 4, sx * 346 + 4, sy * 216 - 4, sy * 216 + 4, 18, 210, 0.8)
    for mx in (-259.0, -173.0, -87.0, 87.0, 173.0, 259.0):          # south/north wall mullions
        frame.box(mx - 3, mx + 3, -220, -214, 18, 210, 0.5)
        frame.box(mx - 3, mx + 3, 214, 220, 18, 210, 0.5)
    for my in (-173.0, -87.0, 0.0, 87.0, 173.0):                    # east/west wall mullions
        frame.box(-350, -344, my - 3, my + 3, 18, 210, 0.5)
        frame.box(344, 350, my - 3, my + 3, 18, 210, 0.5)
    for sy in (-1.0, 1.0):                                          # eave beams
        frame.box(-350, 350, sy * 220 - 4, sy * 220 + 4, 210, 218, 0.8)
    for sx in (-1.0, 1.0):                                          # gable eave beams, butted between the long ones
        frame.box(sx * 350 - 4, sx * 350 + 4, -212, 212, 210, 218, 0.8)
    frame.box(-350, 350, -4, 4, 312, 320, 0.8)                      # ridge beam
    frame.box(-350, 350, -8, 8, 320, 326, 0.5)                      # ridge cap over the glass
    for sy in (-1.0, 1.0):                                          # gutters and downspouts at the eaves
        frame.box(-350, 350, sy * 226 - 3, sy * 226 + 3, 202, 208, 0.4)
        for sx in (-1.0, 1.0):
            frame.box(sx * 346 - 2, sx * 346 + 2, sy * 226 - 2, sy * 226 + 2, 18, 202, 0.4)
    for rx in (-346.0, -259.0, -173.0, -87.0, 0.0, 87.0, 173.0, 259.0, 346.0):   # rafters up both slopes
        frame.bar((rx, -220.0, 212.0), (rx, 0.0, 318.0), 5.0)
        frame.bar((rx, 220.0, 212.0), (rx, 0.0, 318.0), 5.0)
    # door in the south wall: posts at x +-45, header above the glazed door, a pull handle proud of the face
    for dx in (-45.0, 45.0):
        frame.box(dx - 3, dx + 3, -220, -214, 18, 210, 0.5)
    frame.box(-42, 42, -220, -214, 196, 210, 0.5)
    frame.bar((36.0, -224.0, 92.0), (36.0, -224.0, 128.0), 2.5)
    glass = MD()
    south_spans = [(-342.0, -262.0), (-256.0, -176.0), (-170.0, -90.0), (-84.0, -48.0),
                   (48.0, 84.0), (90.0, 170.0), (176.0, 256.0), (262.0, 342.0)]
    for (x0, x1) in south_spans:                                    # south panes (door opening left clear)
        glass.box(x0, x1, -219.4, -218.2, 18, 210, 0.3)
    glass.box(-42, 42, -218.6, -217.4, 24, 196, 0.3)                # the glazed door itself, set in the frame
    frame.box(-42, 42, -219, -215, 18, 24, 0.5)                     # door bottom rail
    frame.box(-42, 42, -219, -215, 96, 102, 0.5)                    # door mid rail
    north_spans = [(-342.0, -262.0), (-256.0, -176.0), (-170.0, -90.0), (-84.0, 84.0),
                   (90.0, 170.0), (176.0, 256.0), (262.0, 342.0)]
    for (x0, x1) in north_spans:
        glass.box(x0, x1, 218.2, 219.4, 18, 210, 0.3)
    ew_spans = [(-212.0, -176.0), (-170.0, -90.0), (-84.0, 84.0), (90.0, 170.0), (176.0, 212.0)]
    for (y0, y1) in ew_spans:                                       # east/west end panes
        glass.box(-349.0, -347.8, y0, y1, 18, 210, 0.3)
        glass.box(347.8, 349.0, y0, y1, 18, 210, 0.3)
    slope = math.degrees(math.atan2(110.0, 220.0))                  # 26.57 degrees
    panel = tilted_box(692.0, 246.0, 1.2)
    glass.add(panel, (0.0, -110.0, 265.0), roll=slope)              # south roof pane, eave to ridge
    glass.add(panel, (0.0, 110.0, 265.0), roll=-slope)              # north roof pane
    for sx in (-1.0, 1.0):                                          # gable glass triangles, inset inside the end frames
        gx = sx * 348.0
        pts = [(gx, -216.0, 214.0), (gx, 216.0, 214.0), (gx, 0.0, 314.0)]
        glass.tri(pts, ("away", (0.0, 0.0, 140.0)))
        glass.tri([(p[0] - sx * 0.2, p[1], p[2]) for p in pts], ("dir", (-sx, 0.0, 0.0)))
    bench = MD()
    for by in GH_BENCH_YS:                                          # planting benches inside
        for lx in (-260.0, 260.0):
            for ly in (by - 28.0, by + 28.0):
                bench.box(lx - 3, lx + 3, ly - 3, ly + 3, 0, 68, 0.5)
        bench.box(-280, 280, by - 35, by - 29, 52, 66, 0.5)
        bench.box(-280, 280, by + 29, by + 35, 52, 66, 0.5)
        bench.box(-280, -274, by - 29, by + 29, 54, 68, 0.5)
        bench.box(274, 280, by - 29, by + 29, 54, 68, 0.5)
    benchtop = MD()
    for by in GH_BENCH_YS:                                          # slatted bench tops
        for off in (-28.0, -14.0, 0.0, 14.0, 28.0):
            benchtop.box(-280, 280, by + off - 5, by + off + 5, 68, 72, 0.4)
    pots, soil = MD(), MD()
    for (px, py) in gh_pot_offsets():                               # solid stone pots, soil recessed under the rim
        pots.lathe(px, py, [(GH_BENCH_TOP, 16.0), (GH_BENCH_TOP + 18.0, 19.0), (GH_BENCH_TOP + 24.0, 21.0)], 18,
                   top=True)
        soil.cyl(px, py, GH_BENCH_TOP + 20.5, GH_BENCH_TOP + 23.5, 17.0, 18)
    for i, (r, z0) in enumerate(((18.0, 0.0), (14.0, 4.0), (10.0, 8.0))):   # nested spare pots by the east wall
        pots.lathe(300.0, 0.0, [(z0, r), (z0 + 4.0, r + 2.0), (z0 + 18.0, r + 3.0)], 16, top=True)
    can = MD()                                                     # watering can in the aisle
    can.cyl(300.0, -70.0, 0, 14, 8, 12)
    can.cyl(300.0, -70.0, 14, 16, 3, 10)
    can.bar((300.0, -70.0, 12.0), (300.0, -106.0, 24.0), 2.0)
    can.bar((300.0, -62.0, 14.0), (300.0, -48.0, 14.0), 1.6)
    pend = MD()                                                    # pendant over the aisle
    pend.cyl(0.0, 0.0, 252, 318, 1.0, 6)
    pend.cyl(0.0, 0.0, 246, 252, 5.0, 10)
    pend.lathe(0.0, 0.0, [(232, 15.0), (240, 6.0), (246, 5.0)], 12, top=False)
    bulb = MD().lathe(0.0, 0.0, [(226, 1.0), (229, 4.0), (233, 4.0), (236, 1.5)], 10, top=False)
    bulb.disc(0.0, 0.0, 226, 1.0, 10, up=-1.0)
    return [("gh_frame", frame, "paint"), ("gh_glass", glass, "glass"), ("gh_bench", bench, "black"),
            ("gh_benchtop", benchtop, "steel"), ("gh_pot", pots, "stone_mid"), ("gh_soil", soil, "soil"),
            ("gh_can", can, "steel"), ("gh_pend", pend, "paint"), ("gh_bulb", bulb, "glow")]


def m_pergola():
    """Black-metal pergola 760 (x) by 480 (y), 296 tall: corner posts, front/back beams along x, side beams
    butted between them, cap slats across x spaced 34 cm apart, and climbing vines with hanging strands."""
    posts = MD()
    for sx in (-366.0, 366.0):
        for sy in (-226.0, 226.0):
            posts.box(sx - 7, sx + 7, sy - 7, sy + 7, 0, 272, 1.2)
    beams = MD()
    for sy in (-226.0, 226.0):
        beams.box(-380, 380, sy - 7, sy + 7, 272, 288, 1.2)
    for sx in (-366.0, 366.0):
        beams.box(sx - 7, sx + 7, -219, 219, 272, 288, 1.2)
    slats = MD()
    x = -372.0
    while x <= 372.0:
        slats.box(x, x + 9, -254, 254, 288, 296, 0.8)
        x += 34.0
    vine = MD()
    for (px, py, phase) in ((-366.0, 226.0, 0.0), (366.0, -226.0, 180.0)):   # climbing vines on two posts
        prev = None
        n = 16
        for i in range(n + 1):
            t = i / float(n)
            z = 6.0 + t * 248.0
            ang = math.radians(phase + t * 520.0)
            p = (px + 9.0 * math.cos(ang), py + 9.0 * math.sin(ang), z)
            if prev is not None:
                vine.bar(prev, p, 1.1)
            if i % 2 == 1:
                out = (math.cos(ang), math.sin(ang), 0.0)
                vine.leaf(p, (p[0] + out[0] * 20.0, p[1] + out[1] * 20.0, p[2] + 9.0), 6.5)
            prev = p
    for x in (-260.0, -90.0, 80.0, 250.0):                          # strands hanging from the front beam
        p0 = (x, 226.0, 284.0)
        for k in range(4):
            p1 = (x + 5.0 * math.sin((k + 1) * 1.7), 226.0 - 3.0 * (k + 1), 284.0 - 9.0 * (k + 1))
            vine.bar(p0, p1, 0.9)
            vine.leaf(p1, (p1[0] + 7.0, p1[1] - 9.0, p1[2] - 5.0), 5.0)
            p0 = p1
    return [("perg_post", posts, "black"), ("perg_beam", beams, "black"), ("perg_slat", slats, "dark_stone"),
            ("perg_vine", vine, "vine")]


def m_lantern():
    """Hanging lantern for the pergola: rod, cap, four-post frame, glass panes and a warm glow core."""
    frame = MD()
    frame.cyl(0.0, 0.0, 54, 60, 1.0, 6)
    frame.cyl(0.0, 0.0, 50, 54, 3.0, 8)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            frame.box(sx * 7 - 1, sx * 7 + 1, sy * 7 - 1, sy * 7 + 1, 4, 50, 0.4)
    frame.box(-8, 8, -8, 8, 50, 52, 0.4)
    frame.box(-8, 8, -8, 8, 2, 4, 0.4)
    glass = MD()
    for sx in (-1.0, 1.0):
        glass.box(sx * 6.6 - 0.35, sx * 6.6 + 0.35, -6.5, 6.5, 4, 50, 0.2)
    for sy in (-1.0, 1.0):
        glass.box(-6.5, 6.5, sy * 6.6 - 0.35, sy * 6.6 + 0.35, 4, 50, 0.2)
    glow = MD().box(-3.5, 3.5, -3.5, 3.5, 14, 40, 0.4)
    return [("lantern_frame", frame, "black"), ("lantern_glass", glass, "glass"), ("lantern_glow", glow, "glow")]


def m_lounge_chair():
    """Lounge chair facing +x (seat cushion, tilted back cushion and pillow, arms, steel legs, folded towel)."""
    frame = MD()
    frame.box(-45, 45, -42, 42, 16, 34, 2.0)                        # seat frame
    for sy in (-42.0, 42.0):                                        # arms
        frame.box(-32, 30, sy - 3, sy + 3, 34, 58, 1.2)
    frame.add(MD().box(-4, 4, -42, 42, -33, 33, 1.5), (-36, 0, 62), pitch=-38.0)   # back shell
    steel = MD()
    for sx in (-36.0, 36.0):
        for sy in (-34.0, 34.0):
            steel.box(sx - 3, sx + 3, sy - 3, sy + 3, 0, 16, 0.6)
    fabric = MD()
    fabric.box(-18, 44, -38, 38, 34, 48, 3.0)                       # seat cushion
    fabric.add(tilted_box(11, 76, 56), (-27, 0, 63), pitch=-38.0)   # back cushion
    pillow = MD()
    pillow.add(tilted_box(9, 50, 26), (-15, 0, 74), pitch=-38.0)    # pillow against the back cushion
    towel = MD().box(-14, 12, -28, 28, 48, 52, 1.2)                 # folded towel on the seat
    return [("lounge_frame", frame, "black"), ("lounge_steel", steel, "steel"),
            ("lounge_fabric", fabric, "slate"), ("lounge_pillow", pillow, "fabric"),
            ("lounge_towel", towel, "fabric")]


def m_side_table():
    top = MD().cyl(0.0, 0.0, 52, 57, 30, 24)
    stem = MD().cyl(0.0, 0.0, 6, 52, 4, 16).cyl(0.0, 0.0, 0, 6, 19, 24)
    tray = MD().cyl(0.0, 0.0, 57, 58.5, 24, 20)
    vase = MD().lathe(12.0, 6.0, [(58.5, 4.0), (70.0, 5.0), (74.0, 3.2)], 10, top=True)
    bloom = MD().lathe(12.0, 6.0, [(72.0, 5.0), (74.0, 6.5), (77.0, 4.0)], 8, top=True)
    return [("stable_top", top, "stone"), ("stable_stem", stem, "black"), ("stable_tray", tray, "steel"),
            ("stable_vase", vase, "stone"), ("stable_bloom", bloom, "bloom_white")]


def m_bench(ln=200):
    """Stone bench, length along y (sitters face +x): pale top on black metal legs."""
    top = MD().box(-20, 20, -ln / 2, ln / 2, 42, 49, 1.5)
    legs = MD()
    for sy in (-1.0, 1.0):
        legs.box(-16, 16, sy * (ln / 2 - 22) - 7, sy * (ln / 2 - 22) + 7, 0, 42, 1.0)
    return [("bench_top", top, "stone"), ("bench_leg", legs, "black")]


def m_bar_counter(ln=800):
    """Garden-bar counter, length along local x, front facing +y: dark finned body, steel footrail, stone top."""
    body = MD()
    body.box(-ln / 2, ln / 2, -35, 35, 8, 104, 2.0)
    body.box(-ln / 2 + 12, ln / 2 - 12, -28, 28, 0, 8, 0.8)         # kick recess
    fins = MD()
    x = -ln / 2 + 20
    while x <= ln / 2 - 20:                                         # vertical fins proud of the front (+y)
        fins.box(x - 3, x + 3, 35, 40, 10, 100, 0.6)
        x += 18.0
    fins.box(-ln / 2 + 10, ln / 2 - 10, 38, 44, 22, 27, 0.8)        # footrail
    top = MD()
    for k in range(4):                                              # stone top in four jointed slabs
        a = -ln / 2 - 12 + (ln + 24) * k / 4
        b = -ln / 2 - 12 + (ln + 24) * (k + 1) / 4 - 0.4
        top.box(a, b, -46, 46, 104, 111, 1.5)
    return [("bar_body", body, "black"), ("bar_fins", fins, "steel"), ("bar_top", top, "stone")]


def m_back_bar(ln=760):
    """Back-bar unit, length along local x, front facing +y: end panels, back panel, three shelves, warm strips
    under the shelves, a glass display front and a warm strip under the top."""
    frame = MD()
    frame.box(-ln / 2, -ln / 2 + 10, -20, 20, 0, 206, 1.5)           # west end panel
    frame.box(ln / 2 - 10, ln / 2, -20, 20, 0, 206, 1.5)            # east end panel
    frame.box(-ln / 2 + 10, ln / 2 - 10, -20, -16, 0, 206, 0.8)     # back panel between them
    frame.box(-ln / 2, ln / 2, -20, 20, 206, 214, 1.2)              # top caps the panels
    shelves = MD()
    for z in (58, 108, 158):                                        # three bottle shelves
        shelves.box(-ln / 2 + 6, ln / 2 - 6, -16, 17, z, z + 4, 0.6)
    strip = MD()
    strip.box(-ln / 2 + 10, ln / 2 - 10, 14, 17, 196, 199, 0.5)     # warm strip under the top
    for z in (54, 104):                                             # warm strips under the lower shelves
        strip.box(-ln / 2 + 10, ln / 2 - 10, 12, 15, z, z + 3, 0.4)
    glass = MD().box(-ln / 2 + 14, ln / 2 - 14, 17.6, 18.8, 30, 202, 0.3)
    mull = MD()
    x = -ln / 2 + 14
    while x <= ln / 2 - 14:
        mull.box(x - 1.5, x + 1.5, 17.0, 19.4, 30, 202, 0.4)
        x += 152.0
    return [("back_frame", frame, "black"), ("back_shelf", shelves, "dark_stone"), ("back_strip", strip, "glow"),
            ("back_glass", glass, "glass"), ("back_mull", mull, "black")]


def m_bottle():
    prof = [(0.0, 4.2), (20.0, 4.2), (24.0, 3.4), (29.0, 1.5), (32.0, 1.3)]
    return [("bottle", MD().lathe(0.0, 0.0, prof, 12, top=True), None)]   # material set per placement


def m_stool():
    """Bar stool; the seat faces local +x (backrest on the -x side). Placed turned to face the counter."""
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
    return [("stool_metal", metal, "steel"), ("stool_seat", seat, "slate"), ("stool_back", back, "black")]


def m_sign_posts():
    """Two black posts with a header bar between them (the garden-bar sign hangs on the header's north face)."""
    md = MD()
    for sx in (-350.0, 350.0):
        md.box(sx - 5, sx + 5, -5, 5, 0, 300, 1.0)
        md.box(sx - 14, sx + 14, -14, 14, 0, 6, 0.8)                # foot plates
    md.box(-345, 345, -5, 5, 282, 292, 0.8)                         # header bar
    return [("signpost", md, "black")]


def m_sign_panel(ln=680):
    """Sign panel, length along local y, faces local +-x; placed at yaw 90 so the face looks +y (north)."""
    return [("signpanel", MD().box(-3, 3, -ln / 2, ln / 2, -40, 56, 0.8), "dark_stone")]


def m_raised_bed(ln):
    """Raised bed ln long (x) by 180 wide: black metal perimeter edging (four strips, open centre), pale coping
    strips round the rim, soil recessed inside, and a steel irrigation pipe down the middle. Shrubs stand on
    the soil, placed by the caller."""
    edge = MD()
    edge.box(-ln / 2, ln / 2, -90, -74, 0, 52, 1.2)
    edge.box(-ln / 2, ln / 2, 74, 90, 0, 52, 1.2)
    edge.box(-ln / 2, -ln / 2 + 16, -74, 74, 0, 52, 1.2)
    edge.box(ln / 2 - 16, ln / 2, -74, 74, 0, 52, 1.2)
    cope = MD()
    cope.box(-ln / 2 - 3, ln / 2 + 3, -93, -71, 52, 58, 0.8)
    cope.box(-ln / 2 - 3, ln / 2 + 3, 71, 93, 52, 58, 0.8)
    cope.box(-ln / 2 - 3, -ln / 2 + 13, -71, 71, 52, 58, 0.8)
    cope.box(ln / 2 - 13, ln / 2 + 3, -71, 71, 52, 58, 0.8)
    soil = MD().box(-ln / 2 + 16, ln / 2 - 16, -74, 74, 0, 48, 0.5)
    pipe = MD()
    pipe.bar((-ln / 2 + 30, 0.0, 54.0), (ln / 2 - 30, 0.0, 54.0), 3.0)
    tag = f"{int(ln)}"
    return [(f"bed_edge{tag}", edge, "black"), (f"bed_cope{tag}", cope, "stone"),
            (f"bed_soil{tag}", soil, "soil"), (f"bed_pipe{tag}", pipe, "steel")]


PB_POT_XS = (-70.0, 0.0, 70.0)
PB_TOP = 76.0


def pb_pot_offsets():
    return [(px, 0.0) for px in PB_POT_XS]


def m_potting_bench():
    """Potting bench 220 (x) by 70 (y): steel slat top on black legs with a lower shelf, and three stone pots
    with soil on top (shrubs placed by the caller)."""
    top = MD()
    for off in (-28.0, -14.0, 0.0, 14.0, 28.0):
        top.box(-110, 110, off - 5, off + 5, 72, 76, 0.4)
    frame = MD()
    for lx in (-100.0, 100.0):
        for ly in (-28.0, 28.0):
            frame.box(lx - 3, lx + 3, ly - 3, ly + 3, 0, 72, 0.5)
    frame.box(-100, 100, -32, -27, 16, 21, 0.4)                     # lower shelf rails
    frame.box(-100, 100, 27, 32, 16, 21, 0.4)
    frame.box(-100, 100, -27, 27, 14, 17, 0.4)                      # lower shelf slats sit between the rails
    pots, soil = MD(), MD()
    for (px, py) in pb_pot_offsets():
        pots.lathe(px, py, [(PB_TOP, 17.0), (PB_TOP + 20.0, 20.0), (PB_TOP + 28.0, 22.0)], 18, top=True)
        soil.cyl(px, py, PB_TOP + 24.5, PB_TOP + 27.5, 18.0, 18)
    return [("pbench_top", top, "steel"), ("pbench_frame", frame, "black"),
            ("pbench_pot", pots, "stone_mid"), ("pbench_soil", soil, "soil")]


def m_planter_long(ln=240):
    """Long planter, length along x: stone box, coping strips round the rim (butted at the corners), soil."""
    stone = MD().box(-ln / 2, ln / 2, -27, 27, 0, 52, 2.0)
    cope = MD()
    cope.box(-ln / 2 - 3, ln / 2 + 3, -33, -27, 52, 58, 0.8)
    cope.box(-ln / 2 - 3, ln / 2 + 3, 27, 33, 52, 58, 0.8)
    cope.box(-ln / 2 - 3, -ln / 2 + 3, -27, 27, 52, 58, 0.8)
    cope.box(ln / 2 - 3, ln / 2 + 3, -27, 27, 52, 58, 0.8)
    soil = MD().box(-ln / 2 + 4, ln / 2 - 4, -23, 23, 48, 54, 0.5)
    return [("planter_stone", stone, "stone_mid"), ("planter_cope", cope, "stone"), ("planter_soil", soil, "soil")]


def m_planter_box(s=95):
    stone = MD().box(-s / 2, s / 2, -s / 2, s / 2, 0, 52, 2.0)
    cope = MD()
    cope.box(-s / 2 - 3, s / 2 + 3, -s / 2 - 3, -s / 2 + 3, 52, 58, 0.8)
    cope.box(-s / 2 - 3, s / 2 + 3, s / 2 - 3, s / 2 + 3, 52, 58, 0.8)
    cope.box(-s / 2 - 3, -s / 2 + 3, -s / 2 + 3, s / 2 - 3, 52, 58, 0.8)
    cope.box(s / 2 - 3, s / 2 + 3, -s / 2 + 3, s / 2 - 3, 52, 58, 0.8)
    soil = MD().box(-s / 2 + 5, s / 2 - 5, -s / 2 + 5, s / 2 - 5, 48, 54, 0.5)
    return [("pbox_stone", stone, "stone_mid"), ("pbox_cope", cope, "stone"), ("pbox_soil", soil, "soil")]


def m_festoon_pole():
    return [("fpole", MD().cyl(0.0, 0.0, 0, 6, 16, 16).cyl(0.0, 0.0, 6, 312, 3.6, 12).cyl(0.0, 0.0, 306, 318, 6, 12),
             "black")]


def m_bulb():
    bulb = MD().lathe(0.0, 0.0, [(0.0, 1.2), (3.0, 4.4), (7.0, 4.8), (11.0, 2.6), (13.0, 1.2)], 10, top=False)
    bulb.disc(0.0, 0.0, 0.0, 1.2, 10, up=-1.0)
    bulb.disc(0.0, 0.0, 13.0, 1.2, 10, up=1.0)
    bulb.cyl(0.0, 0.0, 10.0, 14.5, 2.0, 10, top=True)
    return [("bulb", bulb, "glow")]


def m_tap():
    """Beer tap on the counter: chrome tower with two black handles."""
    tower = MD().cyl(0.0, 0.0, 0, 4, 13, 12).cyl(0.0, 0.0, 4, 22, 4.5, 12).cyl(0.0, 0.0, 20, 26, 3.0, 10)
    handles = MD()
    for sx in (-7.0, 7.0):
        handles.bar((sx * 0.3, 0.0, 26.0), (sx, -8.0, 35.0), 2.4)
        handles.box(sx - 3, sx + 3, -12, -5, 33, 39, 0.8)
    return [("tap_tower", tower, "steel"), ("tap_handle", handles, "black")]


def m_glass_cup():
    cup = MD().lathe(0.0, 0.0, [(0.0, 2.0), (1.0, 2.2), (9.0, 2.9), (11.0, 3.1)], 10, top=False, bottom=True)
    return [("cup", cup, "glass")]


def m_grass_tuft():
    """An ornamental grass tuft: nine tapered blades in two greens, 35-65 cm tall."""
    dark, light = MD(), MD()
    for i in range(9):
        a = math.radians(i * 40.0 + 15.0)
        r = 4.0 + (i * 7) % 10
        h = 34.0 + (i * 13) % 30
        bx, by = r * math.cos(a), r * math.sin(a)
        normal = (-math.sin(a), math.cos(a), 0.0)
        md = dark if i % 3 else light
        md.leaf((bx, by, 0.0), (bx * 1.8, by * 1.8, h), 2.0 + (i % 3) * 0.5, normal)
    return [("grass", dark, "leaf"), ("grass_light", light, "leaf_light")]


def m_flower_spike(mk):
    """A flowering perennial: a stem, two basal leaves and five bloom clusters."""
    stem = MD()
    stem.box(-1.2, 1.2, -1.2, 1.2, 0, 54, 0.3)
    stem.leaf((0.0, 0.0, 4.0), (-16.0, 6.0, 18.0), 3.0)
    stem.leaf((0.0, 0.0, 6.0), (15.0, -7.0, 20.0), 3.0)
    bloom = MD()
    for i in range(5):
        z = 26.0 + i * 7.0
        r = 4.2 - i * 0.45
        bloom.lathe((3.0 if i % 2 else -3.0), 0.0, [(z, r), (z + 2.0, r * 1.1), (z + 5.5, r * 0.4)], 8, top=True)
    return [("flower_stem", stem, "stem"), (f"flower_{mk}", bloom, mk)]


def m_water_bowl():
    """A shallow stone reflecting bowl, 1.46 m across and 38 cm tall: pale interior, water surface, a warm
    underwater glow ring and a small steel jet."""
    stone = MD()
    stone.lathe(0.0, 0.0, [(0.0, 48.0), (6.0, 58.0), (28.0, 68.0), (34.0, 72.0)], 28, top=False, bottom=True)
    stone.tube(0.0, 0.0, 34.0, 38.0, 73.0, 63.0, 28)
    inner = MD()
    inner.lathe(0.0, 0.0, [(6.0, 46.0), (12.0, 56.0), (26.0, 60.0), (34.0, 64.0)], 28, top=False, inner=True)
    water = MD().disc(0.0, 0.0, 27.0, 60.0, 28, up=1.0)
    glow = MD().tube(0.0, 0.0, 21.0, 24.0, 52.0, 48.0, 24)
    jet = MD().cyl(0.0, 0.0, 24.0, 42.0, 2.5, 10).disc(0.0, 0.0, 42.0, 1.5, 10, up=1.0)
    return [("bowl_stone", stone, "stone_mid"), ("bowl_inner", inner, "stone"),
            ("bowl_water", water, "water"), ("bowl_glow", glow, "glow"), ("bowl_jet", jet, "steel")]


PARTS = {}


def build_pieces():
    specs = {
        "greenhouse": m_greenhouse(), "pergola": m_pergola(), "lounge_chair": m_lounge_chair(),
        "side_table": m_side_table(), "bench": m_bench(), "bar_counter": m_bar_counter(),
        "back_bar": m_back_bar(), "stool": m_stool(), "sign_posts": m_sign_posts(),
        "sign_panel": m_sign_panel(), "potting_bench": m_potting_bench(),
        "planter_long": m_planter_long(), "planter_box": m_planter_box(),
        "festoon_pole": m_festoon_pole(), "bulb": m_bulb(), "bottle": m_bottle(),
        "lantern": m_lantern(), "tap": m_tap(), "glass_cup": m_glass_cup(),
        "grass_tuft": m_grass_tuft(), "flower_white": m_flower_spike("bloom_white"),
        "flower_pink": m_flower_spike("bloom_pink"), "flower_gold": m_flower_spike("bloom_gold"),
        "water_bowl": m_water_bowl(),
    }
    for piece, parts in specs.items():
        PARTS[piece] = [(k, mesh_of(k, md), mk) for k, md, mk in parts]
    log("meshes: " + ", ".join(f"{k} {v}" for k, v in sorted(MESH_TRIS.items())))
    return PARTS


SIZE_PARTS = {}
BED_PARTS = {}


def size_parts(w, d):
    """Per-size parts (deck, rail) for a w x d garden, cached."""
    key = (w, d)
    if key not in SIZE_PARTS:
        out = {}
        for piece, parts in (("deck", m_deck(w, d)), ("rail", m_rail(w, d))):
            out[piece] = [(k, mesh_of(k, md), mk) for k, md, mk in parts]
        SIZE_PARTS[key] = out
    return SIZE_PARTS[key]


def bed_parts(ln):
    key = int(round(ln))
    if key not in BED_PARTS:
        BED_PARTS[key] = [(k, mesh_of(k, md), mk) for k, md, mk in m_raised_bed(float(key))]
    return BED_PARTS[key]


def place(b, piece, x, y, z, yaw=0.0, s=1.0):
    """Queue every part of a piece at (x, y, z) with the piece's yaw."""
    for key, sm, mk in PARTS[piece]:
        mat = MAT[mk] if mk else None
        b.mesh(key, sm, mat, x, y, z, yaw, s, no_shadow=(mk in NO_SHADOW_MATS if mk else False))
    count(piece)


def place_parts(b, parts, x, y, z, yaw=0.0):
    for key, sm, mk in parts:
        mat = MAT[mk] if mk else None
        b.mesh(key, sm, mat, x, y, z, yaw, 1.0, no_shadow=(mk in NO_SHADOW_MATS if mk else False))


def place_leaf(b, x, y, z, yaw, s, sz, mk="leaf"):
    """A real leaf-card cluster (a no-op when the kit mesh didn't load)."""
    if not KITM:
        return False
    key = "leaf_a" if int(abs(x * 3.0 + y * 7.0)) % 2 else "leaf_b"
    if key not in KITM:
        key = sorted(KITM)[0]
    b.mesh(key, KITM[key], MAT[mk], x, y, z, yaw, s, sz=sz)
    count("leaf_card")
    return True


def place_shrub(b, x, y, z, s, rng):
    if MAT_OK.get("shrub"):
        b.mesh("shrub", SHRUB, None, x, y, z, rng.uniform(0, 360), s)
        count("shrub")
    place_leaf(b, x + rng.uniform(-6, 6), y + rng.uniform(-6, 6), z + s * 35.0,
               rng.uniform(0, 360), s * 0.85, s * 0.5, rng.choice(("leaf", "leaf_light")))


BOTTLE_MATS = ("bottle_teal", "bottle_green", "bottle_clear")


def sag_points(p0, p1, step=60.0):
    ln = math.sqrt(sum((p1[k] - p0[k]) ** 2 for k in range(3)))
    sag = min(45.0, ln * 0.04)
    n = max(2, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        pts.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
                    p0[2] + (p1[2] - p0[2]) * t - sag * 4.0 * t * (1.0 - t)))
    return pts


# ------------------------------------------------------------------ garden layout
# Local venue frame: rect centred on (0, 0), w along x (east, toward the bay), d along y. The deck top is
# zroof + DECK_TOP; furniture stands on the paver tops. All positions are anchored to the deck edges, so the
# gaps between pieces grow with the deck; the pairwise rect check below rejects any size where they would touch.
GH_HX, GH_HY = 350.0, 220.0        # greenhouse half size (700 x 440 at the frame outer faces)
PG_HX, PG_HY = 380.0, 240.0        # pergola half size (760 x 480 plus slat overhang in y, checked in the builder)


def venue_layout(w, d):
    """Local layout for a w x d garden deck. Returns (layout dict, "") or (None, reason): every top-level
    piece's footprint rect is checked for overlap and for staying inside the rail line, so a deck where the
    pieces would crowd or touch is rejected before any spot search."""
    if w < 1900.0 or d < 1500.0:
        return None, f"deck {w:.0f} x {d:.0f} cm is under the 19 x 15 m minimum"
    hw, hd = w / 2.0, d / 2.0
    rects = []

    def rect(name, lx, ly, hx, hy):
        rects.append((name, lx - hx, lx + hx, ly - hy, ly + hy))

    ghx, ghy = -hw + 480.0, hd - 420.0                       # greenhouse, north-west
    rect("greenhouse", ghx, ghy, GH_HX, GH_HY)
    pgx, pgy = hw - 480.0, hd - 400.0                        # pergola, north-east
    rect("pergola", pgx, pgy, PG_HX, PG_HY)
    # garden bar, south-west: back-bar against the south rail, counter in front, stools facing it (south)
    bx = -hw + 550.0
    by_back, by_counter, by_stool, sign_y = -hd + 165.0, -hd + 330.0, -hd + 435.0, -hd + 240.0
    rect("backbar", bx, by_back, 380.0, 20.0)
    rect("counter", bx, by_counter, 412.0, 46.0)             # the stone top, widest part of the bar
    stool_xs = [bx - 300.0 + i * 200.0 for i in range(4)]
    for i, sx in enumerate(stool_xs):
        rect(f"stool{i}", sx, by_stool, 30.0, 30.0)
    rect("signpanel", bx, sign_y + 8.0, 340.0, 4.0)
    for i, sx in enumerate((bx - 355.0, bx + 355.0)):
        rect(f"signpost{i}", sx, sign_y, 14.0, 14.0)                # post plus its foot plate
    # raised beds, south-east: two rows running east from a clear gap east of the bar
    bed_west, bed_east = -hw + 1200.0, hw - 120.0
    bed_len = bed_east - bed_west
    bed_cx = (bed_west + bed_east) / 2.0
    bed_ys = [-hd + 220.0, -hd + 560.0]
    for i, byy in enumerate(bed_ys):
        rect(f"bed{i}", bed_cx, byy, bed_len / 2.0, 90.0)
    # potting bench at the west head of the beds, long axis north-south in the gap between bar and beds
    pbench = (bed_west - 125.0, -hd + 390.0)
    rect("potting_bench", pbench[0], pbench[1], 35.0, 110.0)
    # one planter box in the south-west corner of the beds
    planter_sw = (bed_west - 125.0, -hd + 170.0)
    rect("planter_sw", planter_sw[0], planter_sw[1], 47.0, 47.0)
    # festoon poles round the beds (corners offset out from the bed rects)
    pole_west, pole_east = bed_west - 80.0, hw - 40.0
    pole_south, pole_north = -hd + 50.0, -hd + 730.0
    poles = [(pole_west, pole_north), (pole_east, pole_north), (pole_east, pole_south), (pole_west, pole_south)]
    for i, (px, py) in enumerate(poles):
        rect(f"pole{i}", px, py, 18.0, 18.0)
    # the middle strip between the beds (north edge -hd+650) and the north pieces (south edge hd-640)
    gap_h = 2.0 * hd - 1290.0
    mid_y = ((-hd + 650.0) + (hd - 640.0)) / 2.0
    lounge_chairs, side_table, bench = [], None, None
    if gap_h >= 460.0:
        lounge_chairs = [(hw - 520.0, mid_y - 185.0), (hw - 520.0, mid_y + 185.0)]
        side_table = (hw - 520.0, mid_y)
        for i, (lx, ly) in enumerate(lounge_chairs):
            rect(f"lounge{i}", lx, ly, 50.0, 45.0)
        rect("side_table", side_table[0], side_table[1], 32.0, 32.0)
    elif gap_h >= 300.0:
        bench = (hw - 175.0, mid_y)
        rect("rail_bench", bench[0], bench[1], 20.0, 100.0)
    # planters south of the pergola (the east one only where no lounge/bench sits in the middle strip)
    pg_planters = [(pgx - 260.0, hd - 705.0)]
    if gap_h < 300.0:
        pg_planters.append((pgx + 260.0, hd - 705.0))
    for i, (px, py) in enumerate(pg_planters):
        rect(f"pg_planter{i}", px, py, 120.0, 27.0)
    # reflecting bowl in the middle strip, east of the path; skipped when the deck is too crowded
    water_bowl = None
    for cand in ((hw - 800.0, mid_y), (hw - 800.0, mid_y - 60.0), (hw - 800.0, mid_y + 60.0),
                 (hw - 900.0, mid_y)):
        if cand[0] - 78.0 < -hw + 1000.0:                           # never on the stone path
            continue
        if cand[0] - 78 < -hw + 12 or cand[0] + 78 > hw - 12 or cand[1] - 78 < -hd + 12 or cand[1] + 78 > hd - 12:
            continue
        if any(cand[0] - 78 < r[2] and r[1] < cand[0] + 78 and cand[1] - 78 < r[4] and r[3] < cand[1] + 78
               for r in rects):
            continue
        water_bowl = cand
        break
    if water_bowl is not None:
        rect("water_bowl", water_bowl[0], water_bowl[1], 78.0, 78.0)
    # bounds: everything inside the rail line (12 cm inset from the deck edge)
    for (name, x0, x1, y0, y1) in rects:
        if x0 < -hw + 12.0 or x1 > hw - 12.0 or y0 < -hd + 12.0 or y1 > hd - 12.0:
            return None, f"{name} crosses the rail line on a {w:.0f} x {d:.0f} cm deck"
    for i in range(len(rects)):
        for j in range(i + 1, len(rects)):
            a, b = rects[i], rects[j]
            if a[1] < b[2] and b[1] < a[2] and a[3] < b[4] and b[3] < a[4]:
                return None, f"{a[0]} overlaps {b[0]} on a {w:.0f} x {d:.0f} cm deck"
    lay = {
        "w": w, "d": d, "hw": hw, "hd": hd,
        "gh": (ghx, ghy), "pg": (pgx, pgy),
        "bx": bx, "by_back": by_back, "by_counter": by_counter, "by_stool": by_stool, "sign_y": sign_y,
        "stool_xs": stool_xs, "bed_west": bed_west, "bed_east": bed_east, "bed_len": bed_len,
        "bed_cx": bed_cx, "bed_ys": bed_ys, "pbench": pbench, "planter_sw": planter_sw,
        "poles": poles, "lounge_chairs": lounge_chairs, "side_table": side_table, "bench": bench,
        "pg_planters": pg_planters, "mid_y": mid_y, "gap_h": gap_h, "water_bowl": water_bowl,
    }
    return lay, ""


# ------------------------------------------------------------------ garden builder
def build_garden(b, cx, cy, zroof, lay, idx, name, rng):
    """Queue one garden's meshes into b at (cx, cy) on the roof at zroof. Returns (texts, lights) for the
    caller to spawn once this garden's batch has merged cleanly."""
    w, d = lay["w"], lay["d"]
    zdeck = zroof + DECK_TOP
    sp = size_parts(w, d)
    place_parts(b, sp["deck"], cx, cy, zroof, 0.0)
    count("deck")
    place_parts(b, sp["rail"], cx, cy, zroof + 13.0, 0.0)
    count("rail")

    # greenhouse, north-west: every pot planted, a flower mixed in with the shrubs
    gx, gy = lay["gh"]
    place(b, "greenhouse", cx + gx, cy + gy, zdeck, 0.0)
    for i, (px, py) in enumerate(gh_pot_offsets()):
        wx, wy, wz = cx + gx + px, cy + gy + py, zdeck + GH_BENCH_TOP + 23.5
        if i % 3 == 0:
            place(b, "flower_white", wx, wy, wz, rng.uniform(0.0, 360.0))
        else:
            place_shrub(b, wx, wy, wz, rng.uniform(0.28, 0.36), rng)
    # pergola lounge, north-east: stone bench west facing the bay, two lounge chairs east facing the bay with a
    # side table between (chairs and table stand well inside the pergola posts, clear of each other), a lantern
    # hanging over the table from the slats
    pgx, pgy = lay["pg"]
    place(b, "pergola", cx + pgx, cy + pgy, zdeck, 0.0)
    place(b, "bench", cx + pgx - 260.0, cy + pgy, zdeck, 0.0)
    for dy in (-140.0, 140.0):
        place(b, "lounge_chair", cx + pgx + 160.0, cy + pgy + dy, zdeck, 0.0)
    place(b, "side_table", cx + pgx + 160.0, cy + pgy, zdeck, 0.0)
    place(b, "lantern", cx + pgx + 160.0, cy + pgy, zdeck + 228.0, 0.0)
    # garden bar, south-west: back-bar, counter, stools facing south to the counter, bottles on the shelves
    # and on the counter top, sign posts and panel in the working gap behind the counter
    place(b, "back_bar", cx + lay["bx"], cy + lay["by_back"], zdeck, 0.0)
    place(b, "bar_counter", cx + lay["bx"], cy + lay["by_counter"], zdeck, 0.0)
    for sx in lay["stool_xs"]:
        place(b, "stool", cx + sx, cy + lay["by_stool"], zdeck, -90.0)
    sm_bottle = PARTS["bottle"][0][1]
    nb = 11
    for shelf_z in (62.0, 112.0, 162.0):
        for i in range(nb):
            lx = lay["bx"] - 320.0 + 640.0 * (i + 0.5) / nb + rng.uniform(-6, 6)
            mk = BOTTLE_MATS[rng.randrange(3)]
            b.mesh("bottle", sm_bottle, MAT[mk], cx + lx, cy + lay["by_back"] + 8.0, zdeck + shelf_z + 0.5,
                   rng.uniform(0, 360), rng.uniform(0.9, 1.1), no_shadow=True)
        count("bottle_row", nb)
    for i in range(3):                                              # three bottles standing on the counter top
        mk = BOTTLE_MATS[rng.randrange(3)]
        b.mesh("bottle", sm_bottle, MAT[mk], cx + lay["bx"] - 180.0 + i * 180.0,
               cy + lay["by_counter"] - 12.0, zdeck + 111.5, rng.uniform(0, 360), 1.0, no_shadow=True)
    count("bottle_row", 3)
    place(b, "tap", cx + lay["bx"] - 300.0, cy + lay["by_counter"], zdeck + 111.0, 0.0)
    for i in range(4):                                              # glasses along the counter's front edge
        place(b, "glass_cup", cx + lay["bx"] - 120.0 + i * 110.0, cy + lay["by_counter"] + 22.0, zdeck + 111.0, 0.0)
    place(b, "sign_posts", cx + lay["bx"], cy + lay["sign_y"], zdeck, 0.0)
    place(b, "sign_panel", cx + lay["bx"], cy + lay["sign_y"] + 8.0, zdeck + 226.0, 90.0)
    # raised beds with rows of shrubs on the soil, either side of the irrigation pipe, grasses and flowers
    # between them
    for byy in lay["bed_ys"]:
        place_parts(b, bed_parts(lay["bed_len"]), cx + lay["bed_cx"], cy + byy, zdeck, 0.0)
        count("raised_bed")
        x = lay["bed_west"] + 90.0
        i = 0
        while x <= lay["bed_east"] - 89.0:
            for row_y in (-38.0, 38.0):
                jx = x + rng.uniform(-14.0, 14.0)
                jy = byy + row_y + rng.uniform(-8.0, 8.0)
                place_shrub(b, cx + jx, cy + jy, zdeck + 48.0, rng.uniform(0.38, 0.54), rng)
            if i % 2 == 0:
                place(b, "grass_tuft", cx + x + 75.0, cy + byy, zdeck + 48.0, rng.uniform(0.0, 360.0),
                      rng.uniform(0.85, 1.15))
            else:
                place(b, ("flower_white", "flower_pink", "flower_gold")[i % 3], cx + x + 75.0, cy + byy,
                      zdeck + 48.0, rng.uniform(0.0, 360.0))
            x += 150.0
            i += 1
        place_shrub(b, cx + lay["bed_west"] + 60.0, cy + byy, zdeck + 48.0, rng.uniform(0.55, 0.68), rng)
        place_shrub(b, cx + lay["bed_east"] - 60.0, cy + byy, zdeck + 48.0, rng.uniform(0.55, 0.68), rng)
    # potting bench at the head of the beds, long axis north-south, every pot planted
    pbx, pby = lay["pbench"]
    place(b, "potting_bench", cx + pbx, cy + pby, zdeck, 90.0)
    for i, (lx, ly) in enumerate(pb_pot_offsets()):
        wx, wy = local(cx + pbx, cy + pby, 90.0, lx, ly)
        if i == 1:
            place(b, "grass_tuft", wx, wy, zdeck + PB_TOP + 27.5, rng.uniform(0.0, 360.0), 0.9)
        else:
            place_shrub(b, wx, wy, zdeck + PB_TOP + 27.5, rng.uniform(0.30, 0.38), rng)
    # middle strip: lounge chairs facing the bay, or a stone bench at the rail on a shallower deck
    for (lx, ly) in lay["lounge_chairs"]:
        place(b, "lounge_chair", cx + lx, cy + ly, zdeck, 0.0)
    if lay["side_table"] is not None:
        place(b, "side_table", cx + lay["side_table"][0], cy + lay["side_table"][1], zdeck, 0.0)
    if lay["bench"] is not None:
        place(b, "bench", cx + lay["bench"][0], cy + lay["bench"][1], zdeck, 0.0)
    if lay["water_bowl"] is not None:
        place(b, "water_bowl", cx + lay["water_bowl"][0], cy + lay["water_bowl"][1], zdeck, 0.0)
    # planters: south of the pergola, and one box at the south-west corner of the beds
    for (px, py) in lay["pg_planters"]:
        place(b, "planter_long", cx + px, cy + py, zdeck, 0.0)
        for off in (-70.0, 0.0, 70.0):
            place_shrub(b, cx + px + off, cy + py, zdeck + 54.0, rng.uniform(0.46, 0.56), rng)
        place(b, "grass_tuft", cx + px - 105.0, cy + py, zdeck + 54.0, rng.uniform(0.0, 360.0), 0.9)
        place(b, "flower_white", cx + px + 105.0, cy + py, zdeck + 54.0, rng.uniform(0.0, 360.0))
    psx, psy = lay["planter_sw"]
    place(b, "planter_box", cx + psx, cy + psy, zdeck, 0.0)
    place_shrub(b, cx + psx - 18.0, cy + psy, zdeck + 54.0, rng.uniform(0.48, 0.58), rng)
    place(b, "flower_pink", cx + psx + 20.0, cy + psy, zdeck + 54.0, rng.uniform(0.0, 360.0))
    # festoon poles round the beds, sagging wires pole to pole, warm bulbs along them
    for (px, py) in lay["poles"]:
        place(b, "festoon_pole", cx + px, cy + py, zdeck, 0.0)
    top_z = DECK_TOP + 318.0                                        # pole cap tops, rel. the roof slab
    pole_tops = [(px, py, top_z) for (px, py) in lay["poles"]]
    wires = MD()
    spans = [(pole_tops[i], pole_tops[(i + 1) % 4]) for i in range(4)]
    for p0, p1 in spans:
        pts = sag_points(p0, p1, step=65.0)
        for a, bb in zip(pts[:-1], pts[1:]):
            wires.bar(a, bb, 1.6)
    wire_name = f"SM_Prgx_Wire{idx}"
    wire_sm = mesh_asset(wire_name, wires)
    MESHES[wire_name] = wire_sm
    b.mesh(f"wire{idx}", wire_sm, MAT["black"], cx, cy, zroof, 0.0, 1.0, no_shadow=True)
    count("wire_run")
    for p0, p1 in spans:
        for (lx, ly, lz) in sag_points(p0, p1, step=65.0)[1:-1]:
            place(b, "bulb", cx + lx, cy + ly, zroof + lz - 13.0, 0.0)   # place() counts each bulb
    texts = [(f"sign{idx}", name, cx + lay["bx"], cy + lay["sign_y"] + 15.0, zdeck + 240.0, 90.0, 42.0)]
    lights = [
        (f"bar{idx}", cx + lay["bx"], cy + lay["by_stool"] - 40.0, zdeck + 230.0, 70.0, 850.0, 2700.0),
        (f"pergola{idx}", cx + pgx + 100.0, cy + pgy, zdeck + 240.0, 55.0, 900.0, 2700.0),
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
    """True when a trace hit on `who` is the cluster host's own roof surface."""
    if cluster["kind"] == "real":
        return roof_class(who) == "real" and who.split("_rooftop")[0] == cluster["label"].split("_rooftop")[0]
    return who.startswith("towx_" + cluster["tag"])


def host_key(cluster):
    """One garden per host building: the real building's slab prefix before '_rooftop', or the tower's block tag."""
    if cluster["kind"] == "real":
        return cluster["label"].split("_rooftop")[0]
    return "towx_" + cluster["tag"]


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
        c["area"] = (c["bbox"][1] - c["bbox"][0]) * (c["bbox"][3] - c["bbox"][2])
        out.append(c)
    out.sort(key=lambda c: (-c["area"], -c["z"], c["label"]))
    log(f"roof clusters: {len(out)} flat roof planes (real slabs and tower roofs, >=15 m up)")
    for c in out[:30]:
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
    """A dressed-roof piece within 4 m of the garden footprint (at deck height), or None."""
    for (box, label) in DressedBox:
        if box[0] < x1 + MARGIN and x0 - MARGIN < box[1] and box[2] < y1 + MARGIN and y0 - MARGIN < box[3] \
                and box[4] < z + CHECK_H and z < box[5]:
            return label
    return None


def clearance_ok(clear, cluster, cx, cy, z, w, d):
    """The 4 m clearance check over the garden box. For a real building's slab this is a literal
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
    """Dense trace grid over the garden: every sample must land on the host roof at the one height. For towx_
    towers a ring 2 m outside the garden is sampled too, so same-mesh clutter (penthouse, parapet, crane base)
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
    """Search centre-out inside the traced flat area for one validated garden spot. Returns (cx, cy) or None."""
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
    load_kit()
    build_pieces()
    clusters = scan(clear)

    # drop roof planes another job has already dressed, and planes too small for the smallest garden
    free = []
    dressed_skip = 0
    for c in clusters:
        bb = c["bbox"]
        bw, bh = bb[1] - bb[0], bb[3] - bb[2]
        if max(bw, bh) < 1900.0 or min(bw, bh) < 1500.0:
            continue
        on = dressed_on_roof(c)
        if on is not None:
            dressed_skip += 1
            log(f"  roof {c['label']} at z {c['z']:.0f} already dressed ({on}): skipped whole")
            continue
        free.append(c)
    log(f"roof planes kept for gardens: {len(free)} ({dressed_skip} already dressed, skipped whole)")

    b = Batch()
    gardens = 0
    used_hosts = set()
    centres = []
    for cluster in free:
        if gardens >= MAX_GARDENS:
            break
        hk = host_key(cluster)
        if hk in used_hosts:
            continue
        bb = cluster["bbox"]
        bmx, bmy = (bb[0] + bb[1]) / 2, (bb[2] + bb[3]) / 2
        if any(math.hypot(bmx - px, bmy - py) < MIN_SEP for (px, py) in centres):
            continue
        found = None
        for (w, d) in SIZES:
            for (ww, dd) in ((w, d), (d, w)):
                if ww < 1900.0 or dd < 1500.0:
                    continue                                        # pitched orientation can never meet the minimum in this frame
                lay, why = venue_layout(ww, dd)
                if lay is None:
                    log(f"  layout {ww:.0f} x {dd:.0f} cm rejected on {cluster['label']}: {why}")
                    continue
                spot = try_spot(clear, cluster, ww, dd)
                if spot:
                    found = (ww, dd, lay, spot[0], spot[1])
                    break
            if found:
                break
        if not found:
            log(f"no validated 19 m+ garden spot on roof {cluster['label']} at z {cluster['z']:.0f}: skipped")
            SKIPPED[0] += 1
            continue
        ww, dd, lay, gx, gy = found
        # claim the garden box before building, so a later garden cannot overlap it
        clear.claim(gx - ww / 2, gx + ww / 2, gy - dd / 2, gy + dd / 2,
                    cluster["z"] + 1, cluster["z"] + CHECK_H)
        vb = Batch()
        rng = random.Random(SEED + gardens * 977)
        saved_counts = dict(placed)
        try:
            got = build_garden(vb, gx, gy, cluster["z"], lay, gardens + 1,
                               NAMES[gardens % len(NAMES)], rng)
        except Exception as e:  # noqa: BLE001
            log(f"garden on {cluster['label']} failed ({e}); its queued pieces were dropped\n"
                f"{traceback.format_exc()[-1200:]}")
            got = None
        if not got:
            placed.clear()
            placed.update(saved_counts)
            SKIPPED[0] += 1
            continue
        texts, lights = got
        b.merge(vb)
        for (lab, txt, tx, ty, tz, tyaw, tsize) in texts:
            spawn_text(lab, txt, tx, ty, tz, tyaw, tsize)
        for (lab, lx, ly, lz, cd, rad, temp) in lights:
            point_light(lab, lx, ly, lz, cd, rad, temp)
        gardens += 1
        used_hosts.add(hk)
        centres.append((gx, gy))
        count("garden_built")
        log(f"garden {gardens}: '{NAMES[(gardens - 1) % len(NAMES)]}' ({ww / 100:.0f} x {dd / 100:.0f} m) on "
            f"{cluster['label']} roof at ({gx:.0f},{gy:.0f},{cluster['z']:.0f}), "
            f"{(cluster['z'] - CP.G) / 100:.0f} m over the street")

    b.flush()
    log("placed counts: " + (", ".join(f"{k} {v}" for k, v in sorted(placed.items())) or "nothing"))
    if gardens < 4:
        log(f"WARNING: only {gardens} gardens validated (target 4 to 6 roofs)")
    log(f"gardens built: {gardens} (target 4 to 6 downtown roofs)")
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
