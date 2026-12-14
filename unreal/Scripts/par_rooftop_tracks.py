"""par_rooftop_tracks: rooftop running tracks and fitness decks on wide ring 2 roofs (job 589).

SWARM.md job 589, word for word:
"Rooftop running tracks and fitness decks on wide ring 2 roofs: a lane-marked loop, an outdoor gym corner, a
juice bar, glass rails"
Label prefix prkx_, folder City/Paradise/RooftopTracks.

Where / rules (SWARM.md top utopia note and the City build-out / Outside cleanup / Wave 2 sections): additions
only, never move, hide or delete anything already built; every spot checked with city_clear.Clearance before
anything is placed and claimed afterwards; stand on the traced roof slab, never a guessed height; invented
names, no people, no real brands, no browns, no final pass. Roofs are the wide bare roof slabs of ring 2
district buildings only (otwx_/sptx_/gdnx_/tchx_/hilx_/wlnx_), found the way par_rooftop_cinemas.py (job 382)
finds them, and a roof another job already dressed (any hang_/amen_/night_/par_/rtopx_ piece within 4 m) is
never touched.

What it builds (prefix prkx_, folder City/Paradise/RooftopTracks, materials and meshes generated here in
/Game/City/Paradise/RooftopTracks; no engine primitives):
- Up to 3 tracks on the largest validated wide ring 2 roof planes (deck 40x26 m down to 33x22 m, either
  orientation), spots picked at least 250 m apart. A spot must pass all of: city_clear blocked_by with a 4 m
  margin over the footprint (plant, parapets, cores and hatches keep clear), no dressed-roof piece within
  4 m, and a dense trace grid over the whole deck plus a 2 m ring outside it landing on that building's own
  roof slab at the one height. Anything not validated is skipped and logged.
- Each track on a pale paver deck with a dark border on a dark sub-slab, glass balustrade round the edge
  (gate gap in the west rail): a blue rubber running loop in the middle (rounded rectangle, 3 lanes of
  120 cm, white lane and edge lines as thin strips on the surface, a start/finish band across the south
  straight with the lane lines broken around it, direction chevrons on the straights); in the infield a
  north-west outdoor gym corner on rubber mats (pull-up rig, bench-press station, dumbbell rack with
  dumbbells, kettlebells, medicine balls, plyo box) and a south juice bar on mats (finned dark counter with
  a stone top, stocked back shelf with a lit invented-name header, stools, a slatted canopy, blenders,
  fruit bowls and juice bottles); planters with shrubs on the north walkway, a spectator bench facing the
  start line on the south walkway, festoon poles with sagging string-light wires round the deck, and two
  low warm point lights (gym and juice bar). Every piece's footprint is rect-checked in the venue layout
  (nothing overlaps, infield pieces stay inside the loop's inner edge, walkway pieces stay off the track)
  and pieces that would not fit are dropped before any spot search.

Rules this script keeps:
- Additions only. Materials and meshes are built first; only then are actors whose label starts with prkx_
  destroyed (re-running is safe) and nothing else is destroyed, hidden, moved or re-materialled. Removes:
  nothing, hides nothing.
- No people, no real brands (invented names only), no browns (the track is deep blue rubber, not the usual
  rust red). Point lights cast no shadows. Units are cm, z up.
- Repeated parts are instanced: one ISM actor per part across the whole job.

Run in the live editor (PC session only):
    py "Scripts/par_rooftop_tracks.py"
Log: par_rooftop_tracks.txt next to this script.
Model: Muse Ember 1.1 Free

Photoreal pass (job 626, Qwen family, edits this script in place; same prefix, same folder):
nothing moved - every piece that stands on a surface now sinks 0.5 cm into it, so no two faces are
coplanar (RULES checklist 5/7: no flicker at the contact); the juice bar's warm glow strip, which
floated 7 cm under nothing, now sits under the front edge of the back-shelf top; shrubs sit 0.5 cm
into the soil. All meshes, materials, materials' colors and placements are otherwise unchanged.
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

P = "prkx_"
FOLDER = "City/Paradise/RooftopTracks"
ASSETS = "/Game/City/Paradise/RooftopTracks"

SHRUB = "/Game/Exterior/Props/SM_ext_shrub"            # on main: unreal/Content/Exterior/Props/SM_ext_shrub.uasset
GLASS_EXISTING = "/Game/City/Storefronts/MI/MI_SF_Glass"  # on main: unreal/Content/City/Storefronts/MI/MI_SF_Glass.uasset

# ------------------------------------------------------------------ roof finding (par_rooftop_cinemas.py's method)
STEP = 1000.0            # scan lattice (10 m)
ROOF_MIN = 1500.0        # a roof must be at least this far above street datum G (15 m)
FLAT_TOL = 60.0          # neighbours / support samples count as the same roof within this (cm)
FLAT_R = 320.0           # neighbour sampling radius for the flat test
FLAT_NEED = 6            # of the 8 neighbours
MARGIN = 400.0           # keep 4 m clear of rooftop plant, parapets, cores and hatches
CHECK_H = 400.0          # clearance height over the deck (festoon pole top is deck + 330)
MAX_TRACKS = 3
MAX_LIGHTS = 8
MIN_SEP = 25000.0        # tracks at least 250 m apart
SEED = 58917

# ring 2 district building prefixes (their own scripts own these actors)
RING2_PREFIXES = ("otwx_", "sptx_", "gdnx_", "tchx_", "hilx_", "wlnx_")
# surfaces that are already a finished top (a dressed roof, a deck, furniture), never a bare roof slab to build on
ROOF_EXCLUDE = ("terrace", "deck", "bar", "pool", "lounge", "cinema", "cabana", "pergola", "lawn", "green",
                "plant", "glass", "rib", "edge", "parapet", "planter", "shrub", "light", "sign", "vent",
                "pipe", "rail", "canopy", "screen", "stage", "cafe", "halltop", "track", "fitness", "gym",
                "juice", "running", "stretch")
# prefixes of jobs that dress roofs: a track never lands within 4 m of one of their pieces
DRESSED_PREFIXES = (
    "hrtx_", "hbzx_", "hrwx_", "hstx_", "hnex_", "hmrx_", "hbcx_", "hupx_", "hartx_", "hnwx_", "hnbx_",
    "hotx_", "hspx_", "hgdx_", "htpx_", "hhlx_", "hwlx_", "hlkx_", "hcpx_", "hesx_", "hfsx_", "hmkx_",
    "hmux_", "hcnx_", "hrsx_", "hr3rx_",
    "amrx_", "amnwx_", "amnbx_", "amgdx_", "amhlx_", "amesx_", "amlkx_", "amupx_", "amdtx_", "amwpx_",
    "amcpx_", "amfsx_", "ammkx_", "ammux_", "amcix_", "amrsx_", "amolx_", "amtpx_", "amspx_",
    "pskx_", "ptrx_", "pisx_", "pbgx_", "phlx_", "pftx_", "pgax_", "pzlx_", "pskbx_", "pbdx_", "pcwx_",
    "prcx_", "pcbx_", "pmgx_", "pnmx_", "pobx_", "prgx_", "prtx_",
    "nl332x_", "nl333x_", "nl334x_", "nl335x_", "nl336x_", "nl337x_", "nl338x_", "nr3lx_", "rtopx_",
    "obsx_", "wsbx_",
)
DressedBox = []          # filled in run(): [(box, label)] for those prefixes, from the Clearance scan

ROOF_WORD = re.compile(r"(?:^|_)roof(?:_|$)|(?:^|_)slab(?:_|$)")

SIZES = [(4000.0, 2600.0), (3600.0, 2400.0), (3300.0, 2200.0)]   # deck (long x short), largest first
NAMES = ["PULSE LOOP", "AERIE STRIDE", "SKY STRIDE", "LOOP CLUB"]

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
NO_SHADOW_MATS = ("glass", "glow", "line", "bottle_teal", "bottle_green", "bottle_clear", "juice_coral")


def build_materials():
    specs = {
        "deck": ("M_Prkx_DeckStone", (0.60, 0.59, 0.56), 0.62, 0.0, None),
        "deck_dark": ("M_Prkx_DeckDark", (0.08, 0.08, 0.09), 0.55, 0.15, None),
        "track": ("M_Prkx_TrackBlue", (0.07, 0.16, 0.25), 0.88, 0.0, None),
        "line": ("M_Prkx_LineWhite", (0.88, 0.88, 0.85), 0.55, 0.0, None),
        "mat_dark": ("M_Prkx_MatDark", (0.045, 0.045, 0.050), 0.95, 0.0, None),
        "mat_teal": ("M_Prkx_MatTeal", (0.06, 0.24, 0.26), 0.95, 0.0, None),
        "stone": ("M_Prkx_WhiteStone", (0.80, 0.80, 0.78), 0.35, 0.0, None),
        "steel": ("M_Prkx_Steel", (0.56, 0.56, 0.58), 0.32, 1.0, None),
        "dark": ("M_Prkx_DarkMetal", (0.035, 0.035, 0.040), 0.40, 0.85, None),
        "black": ("M_Prkx_Black", (0.014, 0.014, 0.016), 0.50, 0.30, None),
        "slate": ("M_Prkx_FabricSlate", (0.22, 0.26, 0.31), 0.92, 0.0, None),
        "teal": ("M_Prkx_FabricTeal", (0.10, 0.32, 0.34), 0.92, 0.0, None),
        "soil": ("M_Prkx_Soil", (0.030, 0.030, 0.030), 0.95, 0.0, None),
        "planter": ("M_Prkx_PlanterStone", (0.50, 0.50, 0.49), 0.70, 0.0, None),
        "glow": ("M_Prkx_GlowWarm", (1.00, 0.62, 0.30), 0.40, 0.0, 3.0),
        "bottle_teal": ("M_Prkx_BottleTeal", (0.05, 0.28, 0.30), 0.15, 0.0, 0.4),
        "bottle_green": ("M_Prkx_BottleGreen", (0.05, 0.20, 0.08), 0.15, 0.0, 0.4),
        "bottle_clear": ("M_Prkx_BottleClear", (0.50, 0.55, 0.55), 0.10, 0.0, 0.3),
        "juice_coral": ("M_Prkx_JuiceCoral", (0.85, 0.32, 0.18), 0.25, 0.0, 0.35),
        "fruit_green": ("M_Prkx_FruitGreen", (0.25, 0.55, 0.20), 0.45, 0.0, None),
        "fruit_coral": ("M_Prkx_FruitCoral", (0.85, 0.30, 0.18), 0.40, 0.0, None),
        "fruit_citrus": ("M_Prkx_FruitCitrus", (0.90, 0.70, 0.20), 0.45, 0.0, None),
    }
    for key, (name, rgb, rough, metal, emit) in specs.items():
        MAT[key] = make_mat(name, rgb, rough, metal, emit)
        MAT_OK[key] = True
    if unreal.EditorAssetLibrary.does_asset_exist(GLASS_EXISTING):
        MAT["glass"] = unreal.load_asset(GLASS_EXISTING)
        log(f"rail/canopy glass: existing {GLASS_EXISTING}")
    else:
        MAT["glass"] = make_mat("M_Prkx_Glass", (0.03, 0.045, 0.06), 0.03, 0.4)
        log("rail glass: own dark glass (storefront glass not found)")
    MAT_OK["glass"] = True
    MAT_OK["shrub"] = unreal.EditorAssetLibrary.does_asset_exist(SHRUB)
    if not MAT_OK["shrub"]:
        log(f"{SHRUB} not found: planters get soil only")


# ------------------------------------------------------------------ generated meshes (no engine primitives)
# The raw-mesh machinery of par_rooftop_cinemas.py / city_rooftops.py, copied here (nothing is imported
# across jobs): every piece is a real mesh built once from raw triangles, each carrying one material.
# Local frame: base at z 0, centred on x 0, y 0 unless a builder says otherwise.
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
    """Raw mesh data with a facing rule per triangle (par_rooftop_cinemas.py's MD, copied)."""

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
    name = "SM_Prkx_" + "".join(w.capitalize() for w in key.split("_") if w)
    if name not in MESHES:
        MESHES[name] = mesh_asset(name, md)
    return MESHES[name]


def tilted_box(sx, sy, sz):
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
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
    """One InstancedStaticMeshComponent actor per (part, mesh, material): transforms queued, flushed once."""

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


def place(b, piece_parts, x, y, z, yaw=0.0, s=1.0):
    for key, sm, mk in piece_parts:
        mat = MAT[mk] if mk else None
        b.mesh(key, sm, mat, x, y, z, yaw, s, no_shadow=(mk in NO_SHADOW_MATS if mk else False))
    return piece_parts[0][0] if piece_parts else None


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


# ------------------------------------------------------------------ geometry helpers (pure math: testable)
def track_geo(w, d):
    """Derived track geometry for a w x d deck: 300 cm walkway margin, 360 cm track (3 lanes of 120 cm)."""
    ox, oy = w / 2 - 300.0, d / 2 - 300.0
    ix, iy = ox - 360.0, oy - 360.0
    cx, cy = w / 2 - 480.0, d / 2 - 480.0
    rc = min(580.0, cy - 40.0)
    return {"w": w, "d": d, "OX": ox, "OY": oy, "IX": ix, "IY": iy, "Cx": cx, "Cy": cy,
            "Rc": rc, "Sx": cx - rc, "Sy": cy - rc, "Rin": rc - 180.0, "Rout": rc + 180.0}


def centreline_points(g):
    """Sampled centreline of the rounded-rectangle loop, counter-clockwise from the south straight.
    Each point is (x, y, tx, ty) with the unit tangent. Section endpoints are added once (the arc that
    follows a straight owns the shared point)."""
    Sx, Sy, Cx, Cy, Rc = g["Sx"], g["Sy"], g["Cx"], g["Cy"], g["Rc"]
    pts = []

    def straight(x0, y0, x1, y1, tx, ty):
        ln = math.hypot(x1 - x0, y1 - y0)
        n = max(1, int(math.ceil(ln / 125.0)))
        for i in range(n):
            t = i / float(n)
            pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, tx, ty))

    def arc(ccx, ccy, a0, a1):
        ln = abs(math.radians(a1 - a0)) * Rc
        n = max(2, int(math.ceil(ln / 110.0)))
        for i in range(n):
            a = math.radians(a0 + (a1 - a0) * i / float(n))
            pts.append((ccx + Rc * math.cos(a), ccy + Rc * math.sin(a), -math.sin(a), math.cos(a)))

    straight(-Sx, -Cy, Sx, -Cy, 1.0, 0.0)
    arc(Sx, -Sy, -90.0, 0.0)
    straight(Cx, -Sy, Cx, Sy, 0.0, 1.0)
    arc(Sx, Sy, 0.0, 90.0)
    straight(Sx, Cy, -Sx, Cy, -1.0, 0.0)
    arc(-Sx, Sy, 90.0, 180.0)
    straight(-Cx, Sy, -Cx, -Sy, 0.0, -1.0)
    arc(-Sx, -Sy, 180.0, 270.0)
    return pts


def _band_strip(md, pts, lo_off, hi_off, zbot, ztop, g, skip_start=False):
    """One closed strip (top plus two sides) between two outward offsets of the centreline."""
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        pi, pj = pts[i], pts[j]
        if skip_start and abs(pi[1] + g["Cy"]) < 1.0 and abs(pj[1] + g["Cy"]) < 1.0 \
                and abs((pi[0] + pj[0]) / 2.0) < 26.0:
            continue
        oi = (pi[3], -pi[2])
        oj = (pj[3], -pj[2])
        lo_i = (pi[0] + oi[0] * lo_off, pi[1] + oi[1] * lo_off)
        hi_i = (pi[0] + oi[0] * hi_off, pi[1] + oi[1] * hi_off)
        lo_j = (pj[0] + oj[0] * lo_off, pj[1] + oj[1] * lo_off)
        hi_j = (pj[0] + oj[0] * hi_off, pj[1] + oj[1] * hi_off)
        md.quad([(lo_i[0], lo_i[1], ztop), (hi_i[0], hi_i[1], ztop),
                 (hi_j[0], hi_j[1], ztop), (lo_j[0], lo_j[1], ztop)], ("dir", (0.0, 0.0, 1.0)))
        md.quad([(hi_i[0], hi_i[1], zbot), (hi_j[0], hi_j[1], zbot),
                 (hi_j[0], hi_j[1], ztop), (hi_i[0], hi_i[1], ztop)], ("dir", (oi[0], oi[1], 0.0)))
        md.quad([(lo_j[0], lo_j[1], zbot), (lo_i[0], lo_i[1], zbot),
                 (lo_i[0], lo_i[1], ztop), (lo_j[0], lo_j[1], ztop)], ("dir", (-oi[0], -oi[1], 0.0)))
    return md


def _arrow(md, px, py, tx, ty):
    """A flat chevron painted on the track, pointing along (tx, ty)."""
    nx, ny = -ty, tx
    apex = (px + tx * 48.0, py + ty * 48.0)
    e1 = (px - tx * 28.0 + nx * 30.0, py - ty * 28.0 + ny * 30.0)
    e2 = (px - tx * 28.0 - nx * 30.0, py - ty * 28.0 - ny * 30.0)
    md.bar((apex[0], apex[1], 0.75), (e1[0], e1[1], 0.75), 12.0, 1.4)
    md.bar((apex[0], apex[1], 0.75), (e2[0], e2[1], 0.75), 12.0, 1.4)
    return md


# ------------------------------------------------------------------ piece meshes
# Contact convention (photoreal pass, job 626): every base that stands on a surface starts 0.5 cm below
# that surface's top, and every piece that rests on another starts 0.5 cm inside it, so no two faces are
# ever coplanar (RULES checklist 5/7: no z-fighting at contacts). The sinks are invisible at venue scale.
def m_deck(w, d):
    """Paver deck for a w x d venue: pale 110 cm pavers with 2 cm joints (tops z 12) on a dark sub-slab
    (z 0..6), a dark border course 1 cm proud at the edge. Placed with its base on the roof slab."""
    pave = MD()
    nx = max(1, int(round(w / 110.0)))
    ny = max(1, int(round(d / 110.0)))
    pw, pd = w / nx, d / ny
    for i in range(nx):
        for j in range(ny):
            x0, y0 = -w / 2 + i * pw, -d / 2 + j * pd
            pave.box(x0 + 1, x0 + pw - 1, y0 + 1, y0 + pd - 1, 5.5, 12, 0.4)
    bord = MD()
    bw = 22.0
    bord.box(-w / 2, w / 2, -d / 2, -d / 2 + bw, 5.5, 13, 0.5)
    bord.box(-w / 2, w / 2, d / 2 - bw, d / 2, 5.5, 13, 0.5)
    bord.box(-w / 2, -w / 2 + bw, -d / 2 + bw, d / 2 - bw, 5.5, 13, 0.5)
    bord.box(w / 2 - bw, w / 2, -d / 2 + bw, d / 2 - bw, 5.5, 13, 0.5)
    sub = MD().box(-w / 2, w / 2, -d / 2, d / 2, -0.5, 6, 0.5)
    tag = f"{int(w)}x{int(d)}"
    return [(f"deck_pave{tag}", pave, "deck"), (f"deck_bord{tag}", bord, "deck_dark"),
            (f"deck_sub{tag}", sub, "deck_dark")]


def m_rail(w, d):
    """Glass balustrade round a w x d deck, inset 12 cm from the edge, placed on the border tops: posts, a
    shoe, glass panes and a steel top rail. The west edge (-x) has a 170 cm gate gap centred at y 0, with a
    warm cap light at each side of the gap."""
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
                shoe.box(x0, x1, a[1] - 4, a[1] + 4, -0.5, 13, 0.5)
                top_rail.box(x0, x1, a[1] - 4.5, a[1] + 4.5, 106, 113, 0.8)
                glass.box(x0, x1, a[1] - 0.7, a[1] + 0.7, 12.5, 106.5, 0.3)
            else:
                y0, y1 = min(a[1], b[1]) + 4, max(a[1], b[1]) - 4
                if y1 - y0 < 4:
                    continue
                shoe.box(a[0] - 4, a[0] + 4, y0, y1, -0.5, 13, 0.5)
                top_rail.box(a[0] - 4.5, a[0] + 4.5, y0, y1, 106, 113, 0.8)
                glass.box(a[0] - 0.7, a[0] + 0.7, y0, y1, 12.5, 106.5, 0.3)
    for gy in (-gw, gw):                                            # gate posts with warm cap lights
        caps.box(-hw - 5, -hw + 5, gy - 5, gy + 5, 111.5, 120, 0.8)
    tag = f"{int(w)}x{int(d)}"
    return [(f"rail_post{tag}", posts, "dark"), (f"rail_glass{tag}", glass, "glass"),
            (f"rail_shoe{tag}", shoe, "dark"), (f"rail_top{tag}", top_rail, "steel"),
            (f"rail_cap{tag}", caps, "glow")]


def m_track(g):
    """The blue rubber loop (one closed strip, top z 12, sides down to z 0), its white lane lines
    (3 lanes of 120 cm: edge lines inset 4 cm, lane lines at +-60 cm, all 5-6 cm wide strips 1.5 cm proud,
    broken around the start band) with direction chevrons, and the start/finish band across the south
    straight (12 cm wide, 2.1 cm proud so its top never coincides with the lane lines). All local z are
    relative to the deck paver tops."""
    pts = centreline_points(g)
    track = _band_strip(MD(), pts, -180.0, 180.0, 0.0, 12.0, g)
    lines = MD()
    for lo_off, hi_off in ((-176.0, -171.0), (-63.0, -57.0), (57.0, 63.0), (171.0, 176.0)):
        _band_strip(lines, pts, lo_off, hi_off, 0.0, 1.5, g, skip_start=True)
    Sx, Cx, Cy = g["Sx"], g["Cx"], g["Cy"]
    _arrow(lines, -Sx * 0.55, -Cy, 1.0, 0.0)
    _arrow(lines, Sx * 0.55, -Cy, 1.0, 0.0)
    _arrow(lines, Sx * 0.55, Cy, -1.0, 0.0)
    _arrow(lines, -Sx * 0.55, Cy, -1.0, 0.0)
    if g["Sy"] >= 100.0:      # the east/west straights are long enough to carry a chevron
        _arrow(lines, Cx, 0.0, 0.0, 1.0)
        _arrow(lines, -Cx, 0.0, 0.0, -1.0)
    start = MD().box(-6, 6, -Cy - 175, -Cy + 175, -0.5, 2.1, 0.4)
    tag = f"{int(g['w'])}x{int(g['d'])}"
    return [(f"track_loop{tag}", track, "track"), (f"track_lines{tag}", lines, "line"),
            (f"track_start{tag}", start, "line")]


def _tile_rect(md, x0, x1, y0, y1, z0, z1, step=95.0):
    nx = max(1, int(round((x1 - x0) / step)))
    ny = max(1, int(round((y1 - y0) / step)))
    tw, td = (x1 - x0) / nx, (y1 - y0) / ny
    for i in range(nx):
        for j in range(ny):
            md.box(x0 + i * tw + 1, x0 + (i + 1) * tw - 1, y0 + j * td + 1, y0 + (j + 1) * td - 1, z0, z1, 0.4)
    return md


def m_mats(lay):
    """Infield rubber-tile mats (tops 4 cm over the deck): the dark gym platform and juice-bar floor, and
    (when the layout kept any) the teal stretch mats, as separate meshes. Local z from the deck tops."""
    dark = MD()
    _tile_rect(dark, lay["gym_x0"], lay["gym_x1"], lay["gym_y0"], lay["gym_y1"], -0.5, 4)
    _tile_rect(dark, lay["juice_mat_x0"], lay["juice_mat_x1"], lay["juice_mat_y0"], lay["juice_mat_y1"], -0.5, 4)
    tag = f"{int(lay['w'])}x{int(lay['d'])}"
    out = [(f"mats_dark{tag}", dark, "mat_dark")]
    if lay["stretch"]:
        teal = MD()
        for (sx, sy) in lay["stretch"]:
            _tile_rect(teal, sx - 130, sx + 130, sy - 47, sy + 47, -0.5, 4)
        out.append((f"mats_teal{tag}", teal, "mat_teal"))
    return out


def m_canopy(lay):
    """Slatted canopy over the juice bar, centred on (juice_x, canopy_y) by the caller: four posts (the
    south pair stands behind the back shelf line, the north pair behind the stools), side beams along y,
    end beams butted between them along x, and slats across x every 30 cm. Roof top is 282 over the mats."""
    hx = lay["juice_len"] / 2 + 40.0
    hy = 148.0
    posts = MD()
    for sx in (-hx, hx):
        for sy in (-hy, hy):
            posts.box(sx - 7, sx + 7, sy - 7, sy + 7, -0.5, 258, 1.0)
            posts.box(sx - 13, sx + 13, sy - 13, sy + 13, -0.5, 6, 0.6)
    beams = MD()
    for sx in (-hx, hx):
        beams.box(sx - 6, sx + 6, -hy - 14, hy + 14, 257.5, 274, 0.8)
    for sy in (-hy, hy):
        beams.box(-hx - 12, hx + 12, sy - 6, sy + 6, 257.5, 274, 0.8)
    slats = MD()
    x = -hx - 12.0
    while x <= hx + 12.0:
        slats.box(x, x + 10, -hy - 27, hy + 27, 273.5, 282, 0.6)
        x += 30.0
    tag = f"{int(lay['w'])}x{int(lay['d'])}"
    return [(f"canopy_post{tag}", posts, "dark"), (f"canopy_beam{tag}", beams, "dark"),
            (f"canopy_slat{tag}", slats, "steel")]


def m_juice_counter(ln):
    """Juice counter ln long (local x), front facing +y: dark finned body, steel footrail, stone top."""
    body = MD().box(-ln / 2, ln / 2, -35, 35, 8, 104, 2.0)
    body.box(-ln / 2 + 12, ln / 2 - 12, -28, 28, -0.5, 8, 0.8)
    fins = MD()
    x = -ln / 2 + 20
    while x <= ln / 2 - 20:
        fins.box(x - 3, x + 3, 35, 40, 10, 100, 0.6)
        x += 18.0
    fins.box(-ln / 2 + 10, ln / 2 - 10, 38, 44, 22, 27, 0.8)
    top = MD().box(-ln / 2 - 12, ln / 2 + 12, -46, 46, 103.5, 111, 1.5)
    tag = f"{int(ln)}"
    return [(f"juice_body{tag}", body, "dark"), (f"juice_fins{tag}", fins, "steel"),
            (f"juice_top{tag}", top, "stone")]


def m_juice_back(ln):
    """Back-shelf unit ln long facing +y: end panels, back panel, three shelves, a warm strip under the
    top, and a dark header panel standing on the top (the invented name is lit on its north face)."""
    frame = MD()
    frame.box(-ln / 2, -ln / 2 + 10, -20, 20, -0.5, 212, 1.5)
    frame.box(ln / 2 - 10, ln / 2, -20, 20, -0.5, 212, 1.5)
    frame.box(-ln / 2, ln / 2, -20, -16, -0.5, 212, 0.8)
    frame.box(-ln / 2, ln / 2, -20, 20, 206, 214, 1.2)
    shelves = MD()
    for z in (58, 108, 158):
        shelves.box(-ln / 2 + 6, ln / 2 - 6, -16, 17, z, z + 4, 0.6)
    strip = MD().box(-ln / 2 + 10, ln / 2 - 10, 14, 17, 202.5, 206.5, 0.5)   # under the top's front edge
    header = MD().box(-ln / 2 + 40, ln / 2 - 40, 14, 20, 213.5, 282, 0.8)
    tag = f"{int(ln)}"
    return [(f"jback_frame{tag}", frame, "dark"), (f"jback_shelf{tag}", shelves, "dark"),
            (f"jback_strip{tag}", strip, "glow"), (f"jback_header{tag}", header, "deck_dark")]


def m_pullup_rig():
    """Pull-up rig facing +x: two uprights 240 apart (local y), feet along x, a top bar between the
    upright tops, a lower bar 48 east of the posts on arms, and dip bars running east at waist height
    on legs at their east ends. Local x extent -55..70, y -124..124, top z 248."""
    posts = MD()
    for py in (-120.0, 120.0):
        posts.box(-4, 4, py - 4, py + 4, -0.5, 240, 0.8)
        posts.box(-55, 55, py - 5, py + 5, -0.5, 8, 0.6)
        posts.box(3, 54, py - 3, py + 3, 239.5, 248, 0.6)               # lower-bar arm, butt against the top bar
        posts.box(48, 54, py - 3, py + 3, 216, 240.5, 0.6)              # drop from the arm to the lower bar
    posts.box(-3, 3, -120, 120, 112, 118, 0.6)                          # crossmember the dip bars butt into
    for py in (-38.0, 38.0):                                            # dip bars, east from the crossmember
        posts.box(3, 70, py - 3, py + 3, 112, 118, 0.6)
        posts.box(62, 70, py - 3, py + 3, -0.5, 112.5, 0.6)
    bars = MD()
    bars.box(-3, 3, -124, 124, 239.5, 248, 0.8)                         # top pull-up bar, sitting on the posts
    bars.box(48, 54, -124, 124, 208, 216.5, 0.8)                        # lower bar, hanging from the drops
    return [("rig_post", posts, "dark"), ("rig_bar", bars, "steel")]


def m_bench_press():
    """Bench-press station: rack uprights at the west end (local x -85) carrying a barbell along y with
    plates, and a padded bench running east from the rack. Bar at z 145, pad top z 54."""
    frame = MD()
    for py in (-35.0, 35.0):
        frame.box(-89, -81, py - 4, py + 4, -0.5, 150, 0.8)
        frame.box(-92, -78, py - 12, py + 12, -0.5, 8, 0.5)             # base plate under the upright
        frame.box(-89, -70, py - 4, py + 4, 138, 146, 0.5)              # J-hook arm cradling the bar
    frame.box(-60, 95, -6, 6, 29.5, 44, 1.0)                            # bench spine
    for lx in (-40.0, 80.0):
        frame.box(lx - 4, lx + 4, -26, 26, -0.5, 30, 0.6)
    bar = MD().bar((-85.0, -88.0, 145.0), (-85.0, 88.0, 145.0), 6.0)
    plates = MD()
    for py in (-72.0, 72.0):
        plate = MD().cyl(0.0, 0.0, -4, 4, 23, 24)
        plates.add(plate, (-85.0, py, 145.0), roll=90.0)
    pad = MD().box(-58, 95, -27, 27, 43.5, 54, 2.0)
    return [("bp_frame", frame, "dark"), ("bp_bar", bar, "steel"),
            ("bp_plate", plates, "black"), ("bp_pad", pad, "black")]


def m_dumbbell_rack():
    """Two-tier dumbbell rack 190 long (x) by 56 deep: end legs, lower tier top z 39, upper tier top z 69."""
    frame = MD()
    for sx in (-88.0, 88.0):
        frame.box(sx - 5, sx + 5, -24, 24, -0.5, 69, 0.8)
        frame.box(sx - 5, sx + 5, -30, 30, -0.5, 8, 0.5)
    frame.box(-95, 95, -28, 28, 35, 39, 0.6)
    frame.box(-95, 95, -28, 28, 65, 69, 0.6)
    frame.box(-95, 95, -28, -24, 38.5, 65.5, 0.4)
    return [("dbrack", frame, "dark")]


def m_dumbbell():
    """One dumbbell along local x, centred on its handle at z 0: steel handle, dark heads (16 cm across)
    at x +-20. Overall length 48 cm."""
    handle = MD().bar((-24.0, 0.0, 0.0), (24.0, 0.0, 0.0), 4.0)
    heads = MD()
    for sx in (-20.0, 20.0):
        head = MD().cyl(0.0, 0.0, -4, 4, 8, 18)
        heads.add(head, (sx, 0.0, 0.0), pitch=90.0)
    return [("db_handle", handle, "steel"), ("db_head", heads, "black")]


def m_kettlebell():
    """Kettlebell: a rounded body (flat base) with a squared handle loop on top. About 26 cm tall."""
    body = MD().lathe(0.0, 0.0, [(-0.5, 8.0), (2.0, 11.0), (8.0, 13.0), (14.0, 10.0)], 20, top=True)
    handle = MD()
    handle.bar((-8.0, 0.0, 10.0), (-8.0, 0.0, 24.0), 4.0)
    handle.bar((8.0, 0.0, 10.0), (8.0, 0.0, 24.0), 4.0)
    handle.bar((-8.0, 0.0, 24.0), (8.0, 0.0, 24.0), 4.0)
    return [("kb_body", body, "dark"), ("kb_handle", handle, "dark")]


def m_medball():
    prof = [(-0.5, 8.0), (4.0, 17.0), (12.0, 19.0), (20.0, 17.0), (24.0, 8.0)]
    return [("medball", MD().lathe(0.0, 0.0, prof, 22, top=True), "teal")]


def m_plyo_box():
    """Plyo box 62 x 52 x 56: dark body, pale top slab, a steel hand-slot stripe on the +x face."""
    body = MD().box(-31, 31, -26, 26, -0.5, 52, 1.5)
    top = MD().box(-33, 33, -28, 28, 51.5, 56, 0.8)
    stripe = MD().box(31, 33, -18, 18, 36, 44, 0.4)
    return [("plyo_body", body, "black"), ("plyo_top", top, "stone"), ("plyo_stripe", stripe, "steel")]


def m_battle_rope():
    """A battle rope coiled flat on the mats: a low rubber torus."""
    return [("rope", MD().tube(0.0, 0.0, -0.5, 9, 44.0, 31.0, 28), "black")]


def m_rolled_mat():
    """A rolled exercise mat lying along local y: a fat teal cylinder with dark end caps, base at z 0."""
    body = MD()
    body.add(MD().cyl(0.0, 0.0, -25, 25, 11, 18), (0.0, 0.0, 11.0), roll=90.0)
    caps = MD()
    for cy in (-25.0, 25.0):
        cap = MD().cyl(0.0, 0.0, -2, 2, 11, 18)
        caps.add(cap, (0.0, cy, 11.0), roll=90.0)
    return [("rollmat", body, "mat_teal"), ("rollcap", caps, "black")]


def m_stool():
    """Bar stool; the seat faces local +x (backrest on the -x side)."""
    metal = MD()
    metal.cyl(0.0, 0.0, 6.5, 76, 4.5, 16)
    metal.cyl(0.0, 0.0, -0.5, 7, 24, 24)
    metal.tube(0.0, 0.0, 27, 31, 18, 15.5, 24)
    for a in (0.0, 90.0, 180.0, 270.0):
        r = math.radians(a)
        metal.bar((0.0, 0.0, 29.0), (16 * math.cos(r), 16 * math.sin(r), 29.0), 3.0)
    seat = MD().cyl(0.0, 0.0, 75.5, 84, 21, 24)
    back = MD()
    back.box(-22, -18, -14, 14, 90, 106, 1.2)
    back.bar((-19.0, -12.0, 83.5), (-20.0, -12.0, 92.0), 3.0)
    back.bar((-19.0, 12.0, 83.5), (-20.0, 12.0, 92.0), 3.0)
    return [("stool_metal", metal, "steel"), ("stool_seat", seat, "black"), ("stool_back", back, "dark")]


def m_bench(ln=220):
    """Stone bench, length along local y (sitters face +x): pale top on black metal legs."""
    top = MD().box(-20, 20, -ln / 2, ln / 2, 41.5, 49, 1.5)
    legs = MD()
    for sy in (-1.0, 1.0):
        legs.box(-16, 16, sy * (ln / 2 - 22) - 7, sy * (ln / 2 - 22) + 7, -0.5, 42, 1.0)
    return [("bench_top", top, "stone"), ("bench_leg", legs, "black")]


def m_planter_long(ln=240):
    stone = MD().box(-ln / 2, ln / 2, -27, 27, -0.5, 52, 2.0)
    cope = MD()
    cope.box(-ln / 2 - 3, ln / 2 + 3, -33, -27, 51.5, 58, 0.8)
    cope.box(-ln / 2 - 3, ln / 2 + 3, 27, 33, 51.5, 58, 0.8)
    cope.box(-ln / 2 - 3, -ln / 2 + 3, -27, 27, 51.5, 58, 0.8)
    cope.box(ln / 2 - 3, ln / 2 + 3, -27, 27, 51.5, 58, 0.8)
    soil = MD().box(-ln / 2 + 4, ln / 2 - 4, -23, 23, 48, 54, 0.5)
    return [("planter_stone", stone, "planter"), ("planter_cope", cope, "stone"), ("planter_soil", soil, "soil")]


def m_cafe_table():
    top = MD().cyl(0.0, 0.0, 69.5, 75, 38, 24)
    stem = MD().cyl(0.0, 0.0, 5.5, 70, 4, 16).cyl(0.0, 0.0, -0.5, 6, 26, 24)
    return [("ctable_top", top, "stone"), ("ctable_stem", stem, "dark")]


def m_cafe_chair():
    """Cafe chair facing +x: steel legs, slate seat, a tilted slate back on steel posts."""
    legs = MD()
    for sx in (-18.0, 18.0):
        for sy in (-18.0, 18.0):
            legs.box(sx - 2, sx + 2, sy - 2, sy + 2, -0.5, 44, 0.4)
    seat = MD().box(-22, 22, -21, 21, 43.5, 50, 1.5)
    back = MD()
    back.add(tilted_box(6, 42, 52), (-23, 0, 72), pitch=-12.0)
    back.bar((-20.0, -16.0, 48.0), (-24.0, -16.0, 72.0), 3.0)
    back.bar((-20.0, 16.0, 48.0), (-24.0, 16.0, 72.0), 3.0)
    return [("cchair_leg", legs, "steel"), ("cchair_seat", seat, "slate"), ("cchair_back", back, "slate")]


def m_blender():
    """Counter blender: dark base, glass jar with a steel lid on top."""
    base = MD().box(-10, 10, -10, 10, -0.5, 22, 1.0)
    jar = MD().box(-8, 8, -8, 8, 21.5, 48, 0.8)
    jar.box(-11, -8, -2, 2, 30, 42, 0.4)
    lid = MD().box(-9, 9, -9, 9, 47.5, 52, 0.6)
    return [("blend_base", base, "dark"), ("blend_jar", jar, "glass"), ("blend_lid", lid, "steel")]


def m_fruit_bowl():
    prof = [(-0.5, 7.0), (2.0, 15.0), (7.0, 20.0), (9.0, 21.0)]
    return [("fbowl", MD().lathe(0.0, 0.0, prof, 22, top=True), "steel")]


def m_fruit():
    prof = [(0.0, 1.0), (3.0, 5.0), (6.0, 6.0), (9.0, 5.0), (11.0, 1.0)]
    return [("fruit", MD().lathe(0.0, 0.0, prof, 14, top=True), None)]   # material set per placement


def m_bottle():
    prof = [(-0.5, 4.2), (20.0, 4.2), (24.0, 3.4), (29.0, 1.5), (32.0, 1.3)]
    return [("bottle", MD().lathe(0.0, 0.0, prof, 12, top=True), None)]   # material set per placement


def m_water_station():
    """Hydration cabinet: dark body, steel top, two steel taps on the front (+y) face."""
    body = MD().box(-45, 45, -22, 22, -0.5, 82, 1.5)
    top = MD().box(-50, 50, -27, 27, 81.5, 88, 0.8)
    taps = MD()
    for sx in (-22.0, 22.0):
        taps.bar((sx, 22.0, 62.0), (sx, 34.0, 62.0), 4.0)
        taps.bar((sx, 34.0, 62.0), (sx, 34.0, 54.0), 4.0)
    return [("water_body", body, "dark"), ("water_top", top, "steel"), ("water_tap", taps, "steel")]


def m_festoon_pole():
    return [("fpole", MD().cyl(0.0, 0.0, -0.5, 6, 16, 16).cyl(0.0, 0.0, 5.5, 312, 3.6, 12).cyl(0.0, 0.0, 306, 318, 6, 12),
             "dark")]


def m_bulb():
    bulb = MD().lathe(0.0, 0.0, [(0.0, 1.2), (3.0, 4.4), (7.0, 4.8), (11.0, 2.6), (13.0, 1.2)], 10, top=False)
    return [("bulb", bulb, "glow")]


def festoon_spans(w, d):
    """Festoon pole positions (deck corners, 170 cm in from the edge) and the perimeter spans between
    their tops (z 318 over the deck tops)."""
    hx, hy = w / 2 - 170.0, d / 2 - 170.0
    poles = [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)]
    top = 318.0
    spans = [((poles[i][0], poles[i][1], top), (poles[(i + 1) % 4][0], poles[(i + 1) % 4][1], top))
             for i in range(4)]
    return poles, spans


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


def m_wire(w, d):
    """Festoon wires round the deck perimeter (local venue coords, placed at the deck tops)."""
    _poles, spans = festoon_spans(w, d)
    md = MD()
    for p0, p1 in spans:
        pts = sag_points(p0, p1)
        for a, b in zip(pts[:-1], pts[1:]):
            md.bar(a, b, 1.6)
    tag = f"{int(w)}x{int(d)}"
    return [(f"wire{tag}", md, "black")]


PARTS = {}


def build_pieces():
    specs = {
        "pullup_rig": m_pullup_rig(), "bench_press": m_bench_press(), "dumbbell_rack": m_dumbbell_rack(),
        "dumbbell": m_dumbbell(), "kettlebell": m_kettlebell(), "medball": m_medball(),
        "plyo_box": m_plyo_box(), "battle_rope": m_battle_rope(), "rolled_mat": m_rolled_mat(),
        "stool": m_stool(), "bench": m_bench(), "planter_long": m_planter_long(),
        "cafe_table": m_cafe_table(), "cafe_chair": m_cafe_chair(), "blender": m_blender(),
        "fruit_bowl": m_fruit_bowl(), "fruit": m_fruit(), "bottle": m_bottle(),
        "water_station": m_water_station(), "festoon_pole": m_festoon_pole(), "bulb": m_bulb(),
    }
    for piece, parts in specs.items():
        PARTS[piece] = [(k, mesh_of(k, md), mk) for k, md, mk in parts]
    log("meshes: " + ", ".join(f"{k} {v}" for k, v in sorted(MESH_TRIS.items())))
    return PARTS


SIZE_PARTS = {}


def size_parts(w, d, lay):
    """Per-size parts (deck, rail, track, mats, canopy, juice counter and back shelf, festoon wire)."""
    key = (w, d)
    if key not in SIZE_PARTS:
        out = {}
        for piece, parts in (("deck", m_deck(w, d)), ("rail", m_rail(w, d)),
                             ("track", m_track(track_geo(w, d))), ("mats", m_mats(lay)),
                             ("canopy", m_canopy(lay)),
                             ("juice_counter", m_juice_counter(lay["juice_len"])),
                             ("juice_back", m_juice_back(lay["juice_len"] - 40.0)),
                             ("wire", m_wire(w, d))):
            out[piece] = [(k, mesh_of(k, md), mk) for k, md, mk in parts]
        SIZE_PARTS[key] = out
    return SIZE_PARTS[key]


def place_parts(b, parts, x, y, z, yaw=0.0):
    for key, sm, mk in parts:
        mat = MAT[mk] if mk else None
        b.mesh(key, sm, mat, x, y, z, yaw, 1.0, no_shadow=(mk in NO_SHADOW_MATS if mk else False))


# ------------------------------------------------------------------ venue layout (pure math: testable)
def venue_layout(w, d):
    """Local layout for a w x d track deck. Returns (layout dict, "") or (None, reason): every top-level
    piece's footprint rect is checked against the infield inner edge / the track outer edge and pairwise
    for overlap (floor mats may carry their designated equipment; nothing else may share a footprint).
    Optional pieces (stretch mats, cafe sets, battle rope, rolled mats, water station) are kept only
    when their rects pass against everything mandatory."""
    g = track_geo(w, d)
    IX, IY, OX, OY = g["IX"], g["IY"], g["OX"], g["OY"]
    Sx, Sy, Rin, Rout = g["Sx"], g["Sy"], g["Rin"], g["Rout"]

    def inside_inner(x, y, m=25.0):
        if abs(x) > IX - m or abs(y) > IY - m:
            return False
        if abs(x) > Sx and abs(y) > Sy:      # in a corner arc: bounded by the inner radius
            return math.hypot(abs(x) - Sx, abs(y) - Sy) <= Rin - m
        return True

    def inside_outer_grown(x, y, m=25.0):
        if abs(x) > OX + m or abs(y) > OY + m:
            return False
        if abs(x) > Sx and abs(y) > Sy:
            return math.hypot(abs(x) - Sx, abs(y) - Sy) <= Rout + m
        return True

    def rect_corners(x0, x1, y0, y1):
        return [(x0, y0), (x0, y1), (x1, y0), (x1, y1)]

    # rects: (name, x0, x1, y0, y1, kind, zone, floor)  kind in (floor, solid); zone in (infield, walkway)
    rects = []

    def add(name, cx, cy, hx, hy, kind, zone, floor=None):
        rects.append((name, cx - hx, cx + hx, cy - hy, cy + hy, kind, zone, floor))

    # --- gym corner (north-west infield): platform and its equipment
    gym_x0, gym_x1 = -Sx + 70.0, -Sx + 70.0 + min(920.0, 2 * Sx - 160.0)
    gym_y1, gym_y0 = IY - 70.0, IY - 450.0
    if gym_x1 - gym_x0 < 640.0 or gym_y1 - gym_y0 < 340.0:
        return None, f"gym platform {gym_x1 - gym_x0:.0f} x {gym_y1 - gym_y0:.0f} cm too small"
    add("gym_mat", (gym_x0 + gym_x1) / 2, (gym_y0 + gym_y1) / 2,
        (gym_x1 - gym_x0) / 2, (gym_y1 - gym_y0) / 2, "floor", "infield")
    gym_cx = gym_x0 + 490.0            # bench-press / dumbbell-rack column centre (platform-relative)
    rig = (gym_x0 + 220.0, IY - 190.0)
    add("pullup_rig", rig[0], rig[1], 135.0, 75.0, "solid", "infield", "gym_mat")
    benchpress = (gym_cx, IY - 215.0)
    add("bench_press", benchpress[0], benchpress[1], 115.0, 105.0, "solid", "infield", "gym_mat")
    dbrack = (gym_cx, IY - 385.0)
    add("dumbbell_rack", dbrack[0], dbrack[1], 98.0, 38.0, "solid", "infield", "gym_mat")
    kettles = (gym_x0 + 150.0, IY - 385.0)
    add("kettlebells", kettles[0], kettles[1], 85.0, 22.0, "solid", "infield", "gym_mat")
    medballs = (gym_x1 - 130.0, IY - 385.0)
    add("medballs", medballs[0], medballs[1], 55.0, 24.0, "solid", "infield", "gym_mat")
    plyo = (gym_x1 - 140.0, IY - 205.0)
    add("plyo_box", plyo[0], plyo[1], 34.0, 28.0, "solid", "infield", "gym_mat")

    # --- juice bar (south infield): mat, back shelf, counter, stools, canopy posts
    juice_len = min(660.0, 2 * Sx - 260.0)
    if juice_len < 460.0:
        return None, f"juice bar length {juice_len:.0f} cm too short"
    jx = Sx - 110.0 - juice_len / 2
    jy_shelf, jy_counter, jy_stool = -IY + 70.0, -IY + 205.0, -IY + 340.0
    add("juice_mat", jx, (-IY + 25.0 + (-IY + 385.0)) / 2, juice_len / 2 + 65.0, 180.0, "floor", "infield")
    add("juice_back", jx, jy_shelf, juice_len / 2, 24.0, "solid", "infield", "juice_mat")
    add("juice_counter", jx, jy_counter, juice_len / 2 + 15.0, 48.0, "solid", "infield", "juice_mat")
    stool_xs = [jx - 225.0, jx - 75.0, jx + 75.0, jx + 225.0] if juice_len >= 560.0 else \
        [jx - 165.0, jx - 55.0, jx + 55.0, jx + 165.0]
    for i, sx_ in enumerate(stool_xs):
        add(f"stool{i}", sx_, jy_stool, 24.0, 24.0, "solid", "infield", "juice_mat")
    canopy_cy = -IY + 212.0
    for i, (sx_, sy_) in enumerate(((jx - juice_len / 2 - 40.0, canopy_cy - 148.0),
                                    (jx + juice_len / 2 + 40.0, canopy_cy - 148.0),
                                    (jx - juice_len / 2 - 40.0, canopy_cy + 148.0),
                                    (jx + juice_len / 2 + 40.0, canopy_cy + 148.0))):
        add(f"canopy_post{i}", sx_, sy_, 14.0, 14.0, "solid", "infield", "juice_mat")

    # --- walkway pieces: north planters, south spectator bench, festoon poles
    planter_ys = OY + 150.0
    for i, px in enumerate((-620.0, 0.0, 620.0)):
        add(f"planter{i}", px, planter_ys, 123.0, 34.0, "solid", "walkway")
    add("spec_bench", 0.0, -OY - 150.0, 115.0, 24.0, "solid", "walkway")
    poles, _spans = festoon_spans(w, d)
    for i, (px, py) in enumerate(poles):
        add(f"fpole{i}", px, py, 18.0, 18.0, "solid", "walkway")

    def zone_ok(r):
        _n, x0, x1, y0, y1, _k, zone, _f = r
        for (cx_, cy_) in rect_corners(x0, x1, y0, y1):
            if zone == "infield":
                if not inside_inner(cx_, cy_):
                    return f"{r[0]} corner ({cx_:.0f},{cy_:.0f}) is outside the infield"
            else:
                if inside_outer_grown(cx_, cy_):
                    return f"{r[0]} corner ({cx_:.0f},{cy_:.0f}) is on the track"
                if abs(cx_) > w / 2 - 30.0 or abs(cy_) > d / 2 - 30.0:
                    return f"{r[0]} corner ({cx_:.0f},{cy_:.0f}) is outside the deck rail line"
        return None

    def pair_ok(a, b):
        if not (a[1] < b[2] - 0.5 and b[1] < a[2] - 0.5 and a[3] < b[4] - 0.5 and b[3] < a[4] - 0.5):
            return True
        if "floor" in (a[5], b[5]):
            if a[5] == b[5]:
                return False                      # two floors at the same height
            fl = a if a[5] == "floor" else b
            so = b if a[5] == "floor" else a
            return so[7] == fl[0]                 # only its designated equipment may stand on a floor
        return False

    def validate(rect_list):
        for r in rect_list:
            why = zone_ok(r)
            if why:
                return why
        for i in range(len(rect_list)):
            for j in range(i + 1, len(rect_list)):
                if not pair_ok(rect_list[i], rect_list[j]):
                    return f"{rect_list[i][0]} overlaps {rect_list[j][0]}"
        return None

    why = validate(rects)
    if why:
        return None, why

    # --- optional pieces, kept only if their rects pass against everything kept so far
    opt = {"stretch": [], "cafe": [], "rope": None, "rolled": None, "water": None}

    def try_add(new_rects):
        for r in new_rects:
            if zone_ok(r):
                return False
        for r in new_rects:
            for o in rects:
                if not pair_ok(r, o):
                    return False
        for i in range(len(new_rects)):
            for j in range(i + 1, len(new_rects)):
                if not pair_ok(new_rects[i], new_rects[j]):
                    return False
        rects.extend(new_rects)
        return True

    def mkr(name, cx, cy, hx, hy, kind, zone, floor=None):
        return (name, cx - hx, cx + hx, cy - hy, cy + hy, kind, zone, floor)

    for si, scx in enumerate((-520.0, -170.0, 180.0)):
        r = mkr(f"stretch{si}", scx, -60.0, 130.0, 47.0, "floor", "infield")
        if try_add([r]):
            opt["stretch"].append((scx, -60.0))
    for ci, tcx in enumerate((Sx * 0.5, -Sx * 0.5)):
        tcy = IY - 210.0
        new = [mkr(f"cafe_table{ci}", tcx, tcy, 40.0, 40.0, "solid", "infield"),
               mkr(f"cafe_chair{ci}a", tcx - 92.0, tcy, 28.0, 26.0, "solid", "infield"),
               mkr(f"cafe_chair{ci}b", tcx + 92.0, tcy, 28.0, 26.0, "solid", "infield")]
        if try_add(new):
            opt["cafe"].append((tcx, tcy))
    rope = (gym_x0 + 300.0, IY - 385.0)
    if try_add([mkr("battle_rope", rope[0], rope[1], 48.0, 48.0, "solid", "infield", "gym_mat")]):
        opt["rope"] = rope
    rolled = (gym_x0 + 100.0, IY - 315.0)
    if try_add([mkr("rolled_mat", rolled[0], rolled[1], 20.0, 30.0, "solid", "infield", "gym_mat")]):
        opt["rolled"] = rolled
    water = (880.0, OY + 150.0)
    if try_add([mkr("water_station", water[0], water[1], 55.0, 30.0, "solid", "walkway")]):
        opt["water"] = water

    lay = {
        "w": w, "d": d, "geo": g, "juice_len": juice_len, "juice_x": jx,
        "jy_shelf": jy_shelf, "jy_counter": jy_counter, "jy_stool": jy_stool,
        "stool_xs": stool_xs, "canopy_cy": canopy_cy,
        "gym_x0": gym_x0, "gym_x1": gym_x1, "gym_y0": gym_y0, "gym_y1": gym_y1,
        "rig": rig, "benchpress": benchpress, "dbrack": dbrack, "kettles": kettles,
        "medballs": medballs, "plyo": plyo,
        "juice_mat_x0": jx - juice_len / 2 - 65.0, "juice_mat_x1": jx + juice_len / 2 + 65.0,
        "juice_mat_y0": -IY + 25.0, "juice_mat_y1": -IY + 385.0,
        "planters": [px for px in (-620.0, 0.0, 620.0)],
        "spec_bench": (0.0, -OY - 150.0), "poles": poles,
        "stretch": opt["stretch"], "cafe": opt["cafe"], "rope": opt["rope"],
        "rolled": opt["rolled"], "water": opt["water"],
        "n_rects": len(rects),
    }
    return lay, ""


# ------------------------------------------------------------------ roof finding (city_rooftops.py's method)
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
    for p in RING2_PREFIXES:
        if label.startswith(p):
            return p
    return None


def is_roof_candidate(label):
    """A ring 2 district building's bare roof or slab surface (never a dressed top or furniture part)."""
    p = roof_prefix(label)
    if p is None:
        return False
    core = label[len(p):].lower()
    if any(w in core for w in ROOF_EXCLUDE):
        return False
    return ROOF_WORD.search(core) is not None


def ring2_blocks():
    """Every ring 2 block from outskirts_plan, as [(district, block name)]."""
    out = []
    for dist in sorted(OP.DISTRICTS_RING2):
        dd = OP.DISTRICTS_RING2[dist]
        for c in dd["cols"]:
            for r in dd["rows"]:
                out.append((dist, f"{c}-{r}"))
    return out


def scan_block(clear, dist, block):
    """Flat roof points on one block, grouped into connected planes (same slab actor, same height)."""
    x0, x1, y0, y1 = OP.block(block)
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
                if zn is not None and abs(zn - z) <= FLAT_TOL and is_roof_candidate(wn):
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
        if max(bw, bh) < 3600.0 or min(bw, bh) < 2400.0:
            continue
        out.append({"label": pts[comp[0]][3], "prefix": roof_prefix(pts[comp[0]][3]),
                    "z": zmed, "bbox": bb, "area": bw * bh, "npts": len(comp),
                    "district": dist, "block": block})
    return out


def footprint_aabb(cx, cy, w, d, yaw):
    fw, fd = (d, w) if int(round(yaw / 90.0)) % 2 else (w, d)
    return (cx - fw / 2, cx + fw / 2, cy - fd / 2, cy + fd / 2)


def dressed_near(x0, x1, y0, y1, z):
    """A dressed-roof piece (hang_/amen_/night_/par_/rtopx_) within 4 m of the footprint, or None."""
    if not DressedBox:
        return None
    for (box, label) in DressedBox:
        if box[0] < x1 + MARGIN and x0 - MARGIN < box[1] and box[2] < y1 + MARGIN and y0 - MARGIN < box[3] \
                and box[4] < z + CHECK_H and z < box[5]:
            return label
    return None


def support_ok(clear, cluster, cx, cy, w, d, yaw):
    """Dense trace grid over the venue plus a 2 m ring outside it: every sample must land on this building's
    roof surface at the one height, so parapet tops, plant bases and slab edges also reject."""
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
        if zn is None or abs(zn - cluster["z"]) > FLAT_TOL or roof_prefix(who) != cluster["prefix"] \
                or not is_roof_candidate(who):
            return False, (wx, wy, zn, who)
    return True, None


def try_spot(clear, cluster, w, d, yaw, tries=24):
    """Centre-out search inside the traced roof plane for one validated track spot. Returns (cx, cy) or None."""
    bb = cluster["bbox"]
    bx0, bx1, by0, by1 = OP.block(cluster["block"])
    fp = footprint_aabb(0.0, 0.0, w, d, yaw)
    fw, fd = fp[1] - fp[0], fp[3] - fp[2]
    cx0, cx1 = max(bb[0] + fw / 2, bx0 + fw / 2), min(bb[1] - fw / 2, bx1 - fw / 2)
    cy0, cy1 = max(bb[2] + fd / 2, by0 + fd / 2), min(bb[3] - fd / 2, by1 - fd / 2)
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
        why = clear.blocked_by(x0f, x1f, y0f, y1f, z + 1, z + CHECK_H, margin=MARGIN)
        if why is not None:
            continue
        if dressed_near(x0f, x1f, y0f, y1f, z) is not None:
            continue
        ok, _bad = support_ok(clear, cluster, gx, gy, w, d, yaw)
        if ok:
            return gx, gy
    return None


# ------------------------------------------------------------------ venue build
BOTTLE_MATS = ("bottle_teal", "bottle_green", "bottle_clear", "juice_coral")
FRUIT_MATS = ("fruit_green", "fruit_coral", "fruit_citrus")


def build_track(b, cx, cy, zroof, w, d, vyaw, idx, name, rng, lay):
    """Queue one track venue's meshes into b and return (texts, lights) to spawn after the queue merges.
    The layout was rect-checked in run() before spot validation; a size whose layout fails is never built."""
    zdeck = zroof + 12.0                      # paver tops
    zgym = zdeck + 4.0                        # mat tops (gym platform and juice floor)
    sp = size_parts(w, d, lay)
    for piece, zbase in (("deck", zroof), ("rail", zroof + 13.0)):
        place_parts(b, sp[piece], cx, cy, zbase, vyaw)
        count(piece)
    for key, sm, mk in sp["track"]:
        # the loop slab sits on the pavers; the lines and start band sit on the slab top
        zb = zdeck + 12.0 if key.startswith(("track_lines", "track_start")) else zdeck
        b.mesh(key, sm, MAT[mk], cx, cy, zb, vyaw, 1.0, no_shadow=(mk in NO_SHADOW_MATS))
    count("track")
    place_parts(b, sp["mats"], cx, cy, zdeck, vyaw)
    count("mats")

    def put(piece, lx, ly, lyaw=0.0, s=1.0, z=None):
        wx, wy = local(cx, cy, vyaw, lx, ly)
        place(b, PARTS[piece], wx, wy, zgym if z is None else z, vyaw + lyaw, s)
        count(piece)

    def put_deck(piece, lx, ly, lyaw=0.0, s=1.0):
        wx, wy = local(cx, cy, vyaw, lx, ly)
        place(b, PARTS[piece], wx, wy, zdeck, vyaw + lyaw, s)
        count(piece)

    # outdoor gym corner (north-west infield, on the mats): rig facing the infield (south), bench press,
    # dumbbell rack with dumbbells on both tiers, kettlebells, medicine balls, plyo box
    put("pullup_rig", lay["rig"][0], lay["rig"][1], -90.0)
    put("bench_press", lay["benchpress"][0], lay["benchpress"][1])
    put("dumbbell_rack", lay["dbrack"][0], lay["dbrack"][1])
    for tier_z in (zgym + 77.0, zgym + 47.0):    # tier tops z 69 / 39 over the rack base, head radius 8
        for dx in (-62.0, 0.0, 62.0):
            wx, wy = local(cx, cy, vyaw, lay["dbrack"][0] + dx, lay["dbrack"][1])
            place(b, PARTS["dumbbell"], wx, wy, tier_z, vyaw, 1.0)
            count("dumbbell")
    for kdx, ks in ((-55.0, 0.95), (0.0, 1.1), (55.0, 0.9)):
        put("kettlebell", lay["kettles"][0] + kdx, lay["kettles"][1] + (6.0 if kdx else -4.0), 0.0, ks)
    for mdx in (-33.0, 33.0):
        put("medball", lay["medballs"][0] + mdx, lay["medballs"][1])
    put("plyo_box", lay["plyo"][0], lay["plyo"][1])
    if lay["rope"]:
        put("battle_rope", lay["rope"][0], lay["rope"][1])
    if lay["rolled"]:
        put("rolled_mat", lay["rolled"][0], lay["rolled"][1])
    if lay["stretch"]:
        count("stretch_mat", len(lay["stretch"]))

    # juice bar (south infield, on its mat): back shelf, counter, stools facing it, canopy, blenders,
    # fruit bowls and stocked shelf bottles
    jx = lay["juice_x"]
    wx, wy = local(cx, cy, vyaw, jx, lay["jy_shelf"])
    place_parts(b, sp["juice_back"], wx, wy, zgym, vyaw)
    count("juice_back")
    wx, wy = local(cx, cy, vyaw, jx, lay["jy_counter"])
    place_parts(b, sp["juice_counter"], wx, wy, zgym, vyaw)
    count("juice_counter")
    for sx_ in lay["stool_xs"]:
        put("stool", sx_, lay["jy_stool"], -90.0)
    wx, wy = local(cx, cy, vyaw, jx, lay["canopy_cy"])
    place_parts(b, sp["canopy"], wx, wy, zgym, vyaw)
    count("canopy")
    sm_bottle = PARTS["bottle"][0][1]
    for shelf_z in (62.0, 112.0, 162.0):
        nb = 8
        for i in range(nb):
            lx = jx - lay["juice_len"] / 2 + 50 + (lay["juice_len"] - 100) * (i + 0.5) / nb + rng.uniform(-5, 5)
            wx2, wy2 = local(cx, cy, vyaw, lx, lay["jy_shelf"] + 2.0)
            mk = BOTTLE_MATS[rng.randrange(len(BOTTLE_MATS))]
            b.mesh("bottle", sm_bottle, MAT[mk], wx2, wy2, zgym + shelf_z, vyaw, rng.uniform(0.9, 1.1),
                   no_shadow=True)
        count("bottle_row", nb)
    for boff in (-lay["juice_len"] / 4, 0.0, lay["juice_len"] / 4):
        put("blender", jx + boff, lay["jy_counter"], z=zgym + 111.0)
    sm_fruit = PARTS["fruit"][0][1]
    for boff in (-lay["juice_len"] / 2.9, lay["juice_len"] / 2.9):
        put("fruit_bowl", jx + boff, lay["jy_counter"] + 12.0, z=zgym + 111.0)
        for (fox, foy) in ((-9.0, -6.0), (8.0, -7.0), (0.0, 3.0), (-7.0, 8.0), (9.0, 7.0)):
            wx2, wy2 = local(cx, cy, vyaw, jx + boff + fox, lay["jy_counter"] + 12.0 + foy)
            mk = FRUIT_MATS[rng.randrange(len(FRUIT_MATS))]
            b.mesh("fruit", sm_fruit, MAT[mk], wx2, wy2, zgym + 119.0, vyaw, rng.uniform(0.9, 1.1))
        count("fruit", 5)

    # walkway pieces on the deck tops: planters with shrubs, spectator bench facing the start line,
    # optional water station, optional cafe sets in the infield (on the deck, clear of the mats)
    for px in lay["planters"]:
        put_deck("planter_long", px, lay["geo"]["OY"] + 150.0)
        if MAT_OK.get("shrub"):
            for off in (-70.0, 0.0, 70.0):
                wx2, wy2 = local(cx, cy, vyaw, px + off, lay["geo"]["OY"] + 150.0)
                b.mesh("shrub", SHRUB, None, wx2, wy2, zdeck + 53.5, vyaw + rng.uniform(0, 360),
                       rng.uniform(0.48, 0.60))
                count("shrub")
    put_deck("bench", lay["spec_bench"][0], lay["spec_bench"][1], 90.0)
    if lay["water"]:
        put_deck("water_station", lay["water"][0], lay["water"][1], 180.0)   # taps face the walkway/track
        for wdx in (-25.0, 25.0):
            wx2, wy2 = local(cx, cy, vyaw, lay["water"][0] + wdx, lay["water"][1])
            b.mesh("bottle", sm_bottle, MAT["bottle_clear"], wx2, wy2, zdeck + 88.0, vyaw, 1.15,
                   no_shadow=True)
        count("water_bottle", 2)
    for (tcx, tcy) in lay["cafe"]:
        put_deck("cafe_table", tcx, tcy)
        put_deck("cafe_chair", tcx - 92.0, tcy, 0.0)
        put_deck("cafe_chair", tcx + 92.0, tcy, 180.0)
        count("cafe_set")
    for (px, py) in lay["poles"]:
        put_deck("festoon_pole", px, py)
    place_parts(b, sp["wire"], cx, cy, zdeck, vyaw)
    count("wire")
    _poles, spans = festoon_spans(w, d)
    nbulb = 0
    for p0, p1 in spans:
        pts = sag_points(p0, p1, step=65.0)
        for (lx2, ly2, lz2) in pts[1:-1]:
            wx2, wy2 = local(cx, cy, vyaw, lx2, ly2)
            place(b, PARTS["bulb"], wx2, wy2, zdeck + lz2 - 11.0, vyaw, 1.0)
            nbulb += 1
    count("bulb", nbulb)
    count("track_venue")

    texts = []
    tx, ty = local(cx, cy, vyaw, jx, lay["jy_shelf"] + 27.0)
    tsize = max(26.0, min(56.0, (lay["juice_len"] - 110.0) / (0.62 * len(name))))
    texts.append((f"sign{idx}", name, tx, ty, zgym + 248.0, vyaw + 90.0, tsize))
    lights = []
    lx1, ly1 = local(cx, cy, vyaw, jx, lay["jy_counter"] + 40.0)
    lights.append((f"juice{idx}", lx1, ly1, zgym + 260.0, 80.0, 1100.0, 2700.0))
    lx2, ly2 = local(cx, cy, vyaw, lay["rig"][0] + 260.0, lay["rig"][1] - 40.0)
    lights.append((f"gym{idx}", lx2, ly2, zgym + 260.0, 70.0, 1200.0, 2700.0))
    return texts, lights


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")

    # Materials and meshes first: if either fails, the level is untouched.
    build_materials()
    build_pieces()

    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")

    clear = CC.Clearance(own_prefix=P, log=log)
    _IGN[:] = hidden_actors()
    log(f"roof traces look through {len(_IGN)} hidden actors (and HLOD stand-ins)")
    global DressedBox
    DressedBox = [(box, who) for (box, who) in clear.boxes
                  if box is not None and who.startswith(DRESSED_PREFIXES)]
    log(f"dressed-roof pieces to keep clear of: {len(DressedBox)}")

    # the venue layout is pure geometry per deck size: check every size up front
    layouts = {}
    for (w, d) in SIZES:
        lay, why = venue_layout(w, d)
        layouts[(w, d)] = lay
        if lay is None:
            log(f"deck {w / 100:.0f} x {d / 100:.0f} m layout rejected: {why}")
            SKIPPED[0] += 1
        else:
            log(f"deck {w / 100:.0f} x {d / 100:.0f} m layout ok ({lay['n_rects']} rects; "
                f"stretch {len(lay['stretch'])}, cafe {len(lay['cafe'])}, rope {lay['rope'] is not None}, "
                f"rolled {lay['rolled'] is not None}, water {lay['water'] is not None})")

    blocks = ring2_blocks()
    log(f"ring 2 blocks from outskirts_plan: {len(blocks)}")
    clusters = []
    for (dist, block) in blocks:
        clusters.extend(scan_block(clear, dist, block))
    clusters.sort(key=lambda c: (-c["area"], c["label"], c["block"]))
    log(f"roof planes: {len(clusters)} flat ring 2 roof slabs at least 15 m over datum; largest:")
    for c in clusters[:25]:
        bb = c["bbox"]
        log(f"  {c['district']} {c['block']} {c['label']} z {c['z']:.0f}, "
            f"{(bb[1] - bb[0]) / 100:.0f} x {(bb[3] - bb[2]) / 100:.0f} m traced, {c['npts']} flat points")

    validated = []
    tried = 0
    for c in clusters:
        if len(validated) >= 8 or tried >= 48:
            break
        tried += 1
        found = None
        for (w, d) in SIZES:
            if layouts.get((w, d)) is None:
                continue
            for vyaw in (0.0, 90.0):
                spot = try_spot(clear, c, w, d, vyaw)
                if spot:
                    found = (w, d, vyaw, spot[0], spot[1])
                    break
            if found:
                break
        if not found:
            log(f"no validated track spot on {c['label']} ({c['block']}, z {c['z']:.0f}): skipped")
            SKIPPED[0] += 1
            continue
        w, d, vyaw, gx, gy = found
        validated.append({"cluster": c, "w": w, "d": d, "yaw": vyaw, "cx": gx, "cy": gy})
        log(f"validated track spot: {c['district']} {c['block']} {c['label']} at "
            f"({gx:.0f},{gy:.0f}) z {c['z']:.0f}, {w / 100:.0f} x {d / 100:.0f} m, yaw {vyaw:.0f}")
    log(f"validated spots: {len(validated)} (tried {tried} roof planes)")

    picks = []
    for v in validated:
        if len(picks) >= MAX_TRACKS:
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
            got = build_track(vb, v["cx"], v["cy"], c["z"], v["w"], v["d"], v["yaw"], built, name, rng,
                              layouts[(v["w"], v["d"])])
        except Exception as e:  # noqa: BLE001
            log(f"track on {c['label']} failed ({e}); its queued pieces were dropped\n"
                f"{traceback.format_exc()[-1200:]}")
            got = None
        if not got:
            placed.clear()
            placed.update(saved_counts)
            SKIPPED[0] += 1
            continue
        texts, lights = got
        b.merge(vb)
        for (lab, txt, tx2, ty2, tz2, tyaw, tsize) in texts:
            spawn_text(lab, txt, tx2, ty2, tz2, tyaw, tsize)
        for (lab, lx3, ly3, lz3, cd, rad, temp) in lights:
            point_light(lab, lx3, ly3, lz3, cd, rad, temp)
        built += 1
        log(f"track {built}: '{name}' on {c['label']} roof ({c['district']}, block "
            f"{c['block']}) at ({v['cx']:.0f},{v['cy']:.0f}) z {c['z']:.0f}, "
            f"{v['w'] / 100:.0f} x {v['d'] / 100:.0f} m, yaw {v['yaw']:.0f}")

    b.flush()
    log("placed counts: " + (", ".join(f"{k} {v}" for k, v in sorted(placed.items())) or "nothing"))
    log(f"tracks built: {built} (target up to {MAX_TRACKS} on wide ring 2 roofs)")
    if built == 0:
        log("WARNING: no track built - no wide ring 2 roof passed validation (see skips above)")
    log(f"skipped {SKIPPED[0]} roofs/spots/layouts that were not clear or not validated; "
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
