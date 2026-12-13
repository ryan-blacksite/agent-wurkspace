"""par_rooftop_cinemas: open-air rooftop cinemas on ring 2 and ring 3 roofs (job 382 of the office swarm).

Photoreal pass (pass_par_rooftop_cinemas, Dec 13, SubQ Savant): edited in place, same prefix, folder and
placements. Moved: the rail gate (it opened onto the bar stools; now at the +y end of the back rail) and
the venue name (it floated in front of the screen; now on a lit board mounted on the screen beam).
- Bugs: the lounger backrest was tilted the wrong way (raised at the foot end); the popcorn heap was wider
  than its glass case and ran through it; the rail gate sat behind the snack-bar stools; the tube rim had a
  degenerate triangle (two identical points); the deck pavers shared a plane with the sub-slab.
- Photoreal: no browns (the amber bottle glass is now blue), cooler porcelain pavers, the name on a lit sign
  board, a lamp inside the popcorn case, a warm strip under the bar top and under the shelf boards, a glass
  cake dome on the bar, a glass and a candle on the side tables, loungers with a fixed backrest, pillow,
  folded throw, castors and cup holder, beanbags with a dimple, seam and handle, a proper stool back.
- Roof scan unchanged (city_rooftops.py's method); the dressed-roof keep-out list now also covers the newer
  paradise rooftop jobs (gardens, tracks, pools, DJ decks, hot tubs, tavernas).

SWARM.md job 382, word for word:
"Open-air rooftop cinemas on 3 or 4 ring 2 and ring 3 roofs: a big screen, rows of loungers and beanbags, a snack
bar, low warm light"
Label prefix prcx_, folder City/Paradise/RooftopCinemas.

Where (SWARM.md, "Ring 3 nights and more paradise (376-385, Dec 13): add-only"): additions only, city_clear.Clearance
before every piece, stand on clear.ground / the traced roof, invented names, no people, no real brands, no browns on
furniture, never on Ryan's tower or inside another job's footprint. "377 and 382 find roofs the way city_rooftops.py
does, never Ryan's tower and never a roof another job already dressed. 379, 382 and 385 read blocks and avenues from
outskirts_plan.py."

What it builds (prefix prcx_, folder City/Paradise/RooftopCinemas, materials and meshes in
/Game/City/Paradise/RooftopCinemas):
- Reads its area from outskirts_plan: every block in DISTRICTS_RING2 and DISTRICTS_RING3. On a 10 m lattice over
  those blocks it traces down the way city_rooftops.py does (past World Partition HLOD stand-ins and hidden actors)
  and keeps flat points on a ring 2/3 district building's own roof slab (otwx_/sptx_/gdnx_/tchx_/hilx_/wlnx_/lakx_/
  cmpx_/estx_/fshx_/mktx_/musx_/cinx_/rsrx_ roof or slab surface, never a terrace deck, bar, pool or other dressed
  top), at least 15 m over street datum, grouped into connected flat roof planes per block.
- For the largest roof planes it searches centre-out for a validated cinema spot (28x19 m down to 24x17 m, either
  orientation): a dense trace grid over the whole deck plus a 2 m ring outside it must land on that building's roof
  surface at the one height; city_clear.Clearance must be clear over the footprint with a 4 m margin (plant,
  parapets, cores and hatches keep clear); and no already-dressed roof piece (hang_/amen_/night_/par_/rtopx_
  prefixes) may sit within 4 m of it. One cinema per roof plane; validated spots are picked at least 220 m apart,
  with at least one in ring 2 and one in ring 3 when validated spots allow, up to four cinemas. Everything not
  validated is skipped and logged.
- Each cinema, on a pale paver deck with a dark border on a dark sub-slab, glass balustrade round the edge (open
  gate at the back): a framed screen at one end with an off-white softly glowing face, frame bars, feet, back braces
  and two angled speakers; a projector hut with a warm projection window at the other end; rows of loungers
  (three or four, by deck size) with side tables facing the screen; beanbags in front of the front row; a snack
  bar along one side (finned dark
  counter, stone top, a popcorn machine with a glass case and warm popped corn, stools, a stocked back shelf with
  bottles and a menu board); planters with shrubs along the far rail; festoon poles with sagging string-light wires
  and warm bulbs over the seats; two low warm point lights per cinema; an invented name in lit letters over the
  screen. All meshes generated here at run time (the city_rooftops.py / hang_rooftops.py raw-mesh machinery copied
  in, nothing imported across jobs); no engine primitives.
- Additions only. Destroys only its own prcx_ actors at the start (re-running is safe). Removes: nothing, hides
  nothing. Instanced: one actor per part across the whole job.

Run in the live editor (PC session only):
    py "Scripts/par_rooftop_cinemas.py"
Log: par_rooftop_cinemas.txt next to this script.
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

P = "prcx_"
FOLDER = "City/Paradise/RooftopCinemas"
ASSETS = "/Game/City/Paradise/RooftopCinemas"

SHRUB = "/Game/Exterior/Props/SM_ext_shrub"            # on main: unreal/Content/Exterior/Props/SM_ext_shrub.uasset
GLASS_EXISTING = "/Game/City/Storefronts/MI/MI_SF_Glass"  # on main, used as rail glass by many jobs

# ------------------------------------------------------------------ roof finding (city_rooftops.py's method)
STEP = 1000.0            # scan lattice (10 m)
ROOF_MIN = 1500.0        # a roof must be at least this far above street datum G (15 m, hangout rule)
FLAT_TOL = 60.0          # neighbours / support samples count as the same roof within this (cm)
FLAT_R = 320.0           # neighbour sampling radius for the flat test
FLAT_NEED = 6            # of the 8 neighbours
MARGIN = 400.0           # keep 4 m clear of rooftop plant, parapets, cores and hatches
CHECK_H = 950.0          # clearance height over the deck (screen top is deck + 880)
MAX_CINEMAS = 4
MAX_LIGHTS = 12
SEED = 38217

# ring 2 and ring 3 district building prefixes (their own scripts own these actors)
RING23_PREFIXES = ("otwx_", "sptx_", "gdnx_", "tchx_", "hilx_", "wlnx_", "lakx_", "cmpx_",
                   "estx_", "fshx_", "mktx_", "musx_", "cinx_", "rsrx_")
# surfaces that are already a finished top (a dressed roof, a deck, furniture), never a bare roof slab to build on
ROOF_EXCLUDE = ("terrace", "deck", "bar", "pool", "lounge", "cinema", "cabana", "pergola", "lawn", "green",
                "plant", "glass", "rib", "edge", "parapet", "planter", "shrub", "light", "sign", "vent",
                "pipe", "rail", "canopy", "screen", "stage", "cafe", "halltop")
# prefixes of jobs that dress roofs (hangout layer, amenities, night lights, paradise, city_rooftops): a cinema
# never lands within 4 m of one of their pieces, so it never shares a roof another job already dressed
DressedBox = None  # filled in run(): [(box, label)] for those prefixes, from the Clearance scan
DRESSED_PREFIXES = (
    "hrtx_", "hbzx_", "hrwx_", "hstx_", "hnex_", "hmrx_", "hbcx_", "hupx_", "hartx_", "hnwx_", "hnbx_",
    "hotx_", "hspx_", "hgdx_", "htpx_", "hhlx_", "hwlx_", "hlkx_", "hcpx_", "hesx_", "hfsx_", "hmkx_",
    "hmux_", "hcnx_", "hrsx_", "hr3rx_",
    "amrx_", "amnwx_", "amnbx_", "amgdx_", "amhlx_", "amesx_", "amlkx_", "amupx_", "amdtx_", "amwpx_",
    "amcpx_", "amfsx_", "ammkx_", "ammux_", "amcix_", "amrsx_", "amolx_", "amtpx_", "amspx_",
    "pskx_", "ptrx_", "pisx_", "pbgx_", "phlx_", "pftx_", "pgax_", "pzlx_", "pskbx_", "pbdx_", "pcwx_",
    "pcbx_", "pmgx_", "pnmx_", "prgx_", "prkx_", "pinfx_", "pdjx_", "prhtx_", "prtx_",
    "nl332x_", "nl333x_", "nl334x_", "nl335x_", "nl336x_", "nl337x_", "nl338x_", "nr3lx_", "rtopx_",
)

ROOF_WORD = re.compile(r"(?:^|_)roof(?:_|$)|(?:^|_)slab(?:_|$)")

SIZES = [(2800.0, 1900.0), (2600.0, 1800.0), (2400.0, 1700.0)]   # deck (w along screen axis, d across), largest first
MIN_SEP = 22000.0
NAMES = ["STARLIGHT ROOF CINEMA", "MOONLIGHT PICTURE DECK", "THE AERIE SCREEN", "CINEMA ALTA ROOF"]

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
NO_SHADOW_MATS = ("glass", "glow", "led", "lens", "screen", "pop", "bottle")


def build_materials():
    specs = {
        "deck": ("M_Prcx_DeckStone", (0.58, 0.58, 0.57), 0.55, 0.0, None),
        "deck_dark": ("M_Prcx_DeckDark", (0.08, 0.08, 0.09), 0.55, 0.15, None),
        "stone": ("M_Prcx_WhiteStone", (0.80, 0.80, 0.78), 0.35, 0.0, None),
        "steel": ("M_Prcx_Steel", (0.56, 0.56, 0.58), 0.32, 1.0, None),
        "dark": ("M_Prcx_DarkMetal", (0.035, 0.035, 0.040), 0.40, 0.85, None),
        "black": ("M_Prcx_Black", (0.014, 0.014, 0.016), 0.50, 0.30, None),
        "fabric": ("M_Prcx_FabricWhite", (0.78, 0.78, 0.75), 0.92, 0.0, None),
        "slate": ("M_Prcx_FabricSlate", (0.22, 0.26, 0.31), 0.92, 0.0, None),
        "teal": ("M_Prcx_FabricTeal", (0.10, 0.32, 0.34), 0.92, 0.0, None),
        "soil": ("M_Prcx_Soil", (0.030, 0.030, 0.030), 0.95, 0.0, None),
        "planter": ("M_Prcx_PlanterStone", (0.50, 0.50, 0.49), 0.70, 0.0, None),
        "screen": ("M_Prcx_ScreenFace", (0.90, 0.91, 0.92), 0.30, 0.0, 0.55),
        "glow": ("M_Prcx_GlowWarm", (1.00, 0.62, 0.30), 0.40, 0.0, 3.0),
        "led": ("M_Prcx_LedWarm", (1.00, 0.72, 0.42), 0.40, 0.0, 1.5),
        "lens": ("M_Prcx_LensGlow", (1.00, 0.85, 0.55), 0.30, 0.0, 2.2),
        "pop": ("M_Prcx_Popcorn", (0.95, 0.80, 0.55), 0.85, 0.0, 0.7),
        "bottle_blue": ("M_Prcx_BottleBlue", (0.06, 0.12, 0.32), 0.12, 0.0, 0.35),
        "bottle_green": ("M_Prcx_BottleGreen", (0.05, 0.20, 0.08), 0.15, 0.0, 0.4),
        "bottle_clear": ("M_Prcx_BottleClear", (0.50, 0.55, 0.55), 0.10, 0.0, 0.3),
    }
    for key, (name, rgb, rough, metal, emit) in specs.items():
        MAT[key] = make_mat(name, rgb, rough, metal, emit)
        MAT_OK[key] = True
    if unreal.EditorAssetLibrary.does_asset_exist(GLASS_EXISTING):
        MAT["glass"] = unreal.load_asset(GLASS_EXISTING)
        log(f"rail glass: existing {GLASS_EXISTING}")
    else:
        MAT["glass"] = make_mat("M_Prcx_Glass", (0.03, 0.045, 0.06), 0.03, 0.4)
        log("rail glass: own dark glass (storefront glass not found)")
    MAT_OK["glass"] = True
    MAT_OK["shrub"] = unreal.EditorAssetLibrary.does_asset_exist(SHRUB)
    if not MAT_OK["shrub"]:
        log(f"{SHRUB} not found: planters get soil only")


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

    def annulus(self, cx, cy, z, ro, ri, n=24, up=1.0):
        """A flat ring (the rim of a tube): ro outside, ri inside, facing up or down."""
        for j in range(n):
            a0, a1 = 2 * math.pi * j / n, 2 * math.pi * (j + 1) / n
            c0, s0, c1, s1 = math.cos(a0), math.sin(a0), math.cos(a1), math.sin(a1)
            self.quad([(cx + ri * c0, cy + ri * s0, z), (cx + ro * c0, cy + ro * s0, z),
                       (cx + ro * c1, cy + ro * s1, z), (cx + ri * c1, cy + ri * s1, z)], ("dir", (0.0, 0.0, up)))

    def tube(self, cx, cy, z0, z1, ro, ri, n=24):
        """A hollow round wall: outside, inside, and both rims (no degenerate triangles)."""
        self.lathe(cx, cy, [(z0, ro), (z1, ro)], n, top=False)
        self.lathe(cx, cy, [(z0, ri), (z1, ri)], n, top=False, inner=True)
        self.annulus(cx, cy, z1, ro, ri, n, 1.0)
        self.annulus(cx, cy, z0, ro, ri, n, -1.0)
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
    name = "SM_Prcx_" + "".join(w.capitalize() for w in key.split("_") if w)
    if name not in MESHES:
        MESHES[name] = mesh_asset(name, md)
    return MESHES[name]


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
        """Spawn one actor per (part, mesh, material). The material name is part of the label (beanbags and
        bottles come in several colours) and a counter keeps every label unique."""
        n = 0
        used = set()
        for (key, sm, mat, no_shadow), (_m, ts) in self.q.items():
            tag = mat.get_name() if mat is not None else "nomat"
            lab = f"{key}_{tag}"
            k = 2
            while lab in used:
                lab = f"{key}_{tag}{k}"
                k += 1
            used.add(lab)
            ism_actor(lab, sm, [mat], ts, no_shadow)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        log(f"instanced {n} pieces in {k} actors")
        return n


# ------------------------------------------------------------------ piece meshes
def tilted_box(sx, sy, sz):
    return MD().box(-sx / 2, sx / 2, -sy / 2, sy / 2, -sz / 2, sz / 2, min(2.0, sx / 4.0))


def m_deck(w, d):
    """Paver deck for a w x d cinema: pale 110 cm pavers with 2 cm joints (tops z 12) on a dark sub-slab
    (z 0..6), a dark border course 1 cm proud at the edge. Placed with its base on the roof slab."""
    pave = MD()
    nx = max(1, int(round(w / 110.0)))
    ny = max(1, int(round(d / 110.0)))
    pw, pd = w / nx, d / ny
    for i in range(nx):
        for j in range(ny):
            x0, y0 = -w / 2 + i * pw, -d / 2 + j * pd
            pave.box(x0 + 1, x0 + pw - 1, y0 + 1, y0 + pd - 1, 6.2, 12, 0.4)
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
    """Glass balustrade round a w x d deck, inset 12 cm from the edge, placed on the border tops: posts, a shoe,
    glass panes and a steel top rail. The back edge (-x) has a 150 cm gate gap centred at y = d/2 - 450, clear of
    the snack bar and its stools (it used to open straight onto them), with a gate post and a warm cap light at
    each side of the gap."""
    inset = 12.0
    hw, hd = w / 2 - inset, d / 2 - inset
    gy, gw = d / 2 - 450.0, 75.0
    runs = [
        ((-hw, -hd), (-hw, gy - gw)), ((-hw, gy + gw), (-hw, hd)),          # back, with the gate gap
        ((-hw, hd), (hw, hd)), ((hw, hd), (hw, -hd)), ((-hw, -hd), (hw, -hd)),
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
    for (gx, gy2) in ((-hw, gy - gw), (-hw, gy + gw)):                      # gate posts with warm cap lights
        caps.box(gx - 5, gx + 5, gy2 - 5, gy2 + 5, 112, 120, 0.8)
    tag = f"{int(w)}x{int(d)}"
    return [(f"rail_post{tag}", posts, "dark"), (f"rail_glass{tag}", glass, "glass"),
            (f"rail_shoe{tag}", shoe, "dark"), (f"rail_top{tag}", top_rail, "steel"),
            (f"rail_cap{tag}", caps, "glow")]


def m_screen(sw):
    """Cinema screen assembly, sw wide (along local y), facing -x (the audience): two dark posts on feet, a top
    beam, back braces, and the off-white glowing face in a dark frame. Panel z 120..800, top beam to 880."""
    frame = MD()
    for sy in (-1.0, 1.0):
        py = sy * (sw / 2 + 45)
        frame.box(-35, 35, py - 45, py + 45, 0, 880, 2.0)                   # post
        frame.box(-130, 170, py - 45, py + 45, 0, 26, 1.2)                  # foot
        frame.bar((0.0, py, 820.0), (165.0, py, 30.0), 7.0)                 # back brace to the foot rear
    frame.box(-35, 35, -sw / 2 - 90, sw / 2 + 90, 800, 880, 2.0)             # top beam
    frame.box(-35, 35, -sw / 2 - 90, sw / 2 + 90, 0, 55, 1.5)                # bottom rail
    bars = MD()
    for sy in (-1.0, 1.0):                                                  # frame bars proud of the face (-x)
        bars.box(-16, -6, sy * sw / 2 - 5, sy * sw / 2 + 5, 110, 810, 0.8)
    bars.box(-16, -6, -sw / 2 - 5, sw / 2 + 5, 795, 810, 0.8)
    bars.box(-16, -6, -sw / 2 - 5, sw / 2 + 5, 110, 125, 0.8)
    face = MD().box(-6, -2, -sw / 2, sw / 2, 120, 800, 0.6)                  # the lit face, front only
    backing = MD().box(-2, 8, -sw / 2, sw / 2, 55, 800, 1.0)                 # dark back and skirt of the screen
    return [(f"screen_frame{int(sw)}", frame, "dark"), (f"screen_bars{int(sw)}", bars, "black"),
            (f"screen_face{int(sw)}", face, "screen"), (f"screen_back{int(sw)}", backing, "black")]


def m_speaker():
    """PA speaker on a stand, front facing -x: dark cabinet, black grille panel, steel pole, tripod feet, LED dot."""
    cab = MD().box(-26, 26, -30, 30, 118, 232, 2.0)
    cab.box(-30, -26, -24, 24, 128, 222, 0.8)                               # grille, proud of the -x face
    stand = MD()
    stand.cyl(0.0, 0.0, 20, 120, 3.2, 12)
    for a in (30.0, 150.0, 270.0):
        r = math.radians(a)
        stand.bar((0.0, 0.0, 26.0), (42 * math.cos(r), 42 * math.sin(r), 2.0), 3.0)
    led = MD().box(-31, -29, -3, 3, 214, 220, 0.4)
    return [("spk_cab", cab, "dark"), ("spk_stand", stand, "steel"), ("spk_led", led, "glow")]


def m_projector():
    """Projector hut: dark body on a recessed kick, a warm projection window and lens on the +x face, side vents,
    a roof vent stack. Front (+x) faces the screen."""
    body = MD().box(-140, 140, -140, 140, 20, 260, 3.0)
    body.box(-128, 128, -128, 128, 0, 20, 1.0)
    body.box(-150, 150, -150, 150, 260, 272, 1.5)
    win = MD().box(140, 146, -48, 48, 148, 212, 0.8)
    lens = MD().box(146, 152, -10, 10, 172, 188, 0.8)
    vent = MD()
    for sy in (-1.0, 1.0):
        for k in range(4):
            vent.box(-90 + k * 55, -50 + k * 55, sy * 140 - 2, sy * 140 + 2, 60, 200, 0.5)
    vent.cyl(80.0, -80.0, 272, 305, 16, 16)
    return [("proj_body", body, "dark"), ("proj_win", win, "lens"), ("proj_lens", lens, "glow"),
            ("proj_vent", vent, "steel")]


def m_lounger():
    """Chaise lounger facing +x (head at -x, backrest raised at the head): steel frame on castors, a thick white
    mattress, a pillow, a folded throw at the foot and a cup holder in the frame."""
    frame = MD()
    frame.box(-92, 92, -32, 32, 22, 30, 1.2)                                # seat deck
    for sx in (-78.0, 78.0):
        for sy in (-26.0, 26.0):
            frame.box(sx - 4, sx + 4, sy - 4, sy + 4, 0, 22, 0.6)           # legs
    for sx in (-84.0, 84.0):
        frame.cyl(sx, 0.0, 0, 9, 5.5, 12)                                   # castors
    frame.tube(20.0, -26.0, 40.2, 42.7, 6.4, 4.6, 14)                       # cup holder ring, set in the mattress
    fabric = MD()
    fabric.box(-90, 90, -29, 29, 30, 40, 2.5)                               # mattress
    fabric.add(tilted_box(60, 54, 10), (-63, 0, 52), pitch=32.0)            # backrest, raised at the head (-x)
    fabric.box(-88, -60, -17, 17, 40.2, 50, 3.0)                            # pillow
    fabric.box(42, 76, -24, 24, 40.2, 45, 2.0)                              # folded throw at the foot
    return [("lounge_frame", frame, "steel"), ("lounge_fabric", fabric, "fabric")]


def m_beanbag():
    """Beanbag chair: a puffy lathed bag, widest low, with a shallow seat dimple, a stitched seam and a top handle."""
    prof = [(0.0, 44.0), (7.0, 55.0), (20.0, 61.0), (34.0, 57.0), (44.0, 47.0),
            (50.0, 33.0), (52.0, 18.0), (48.0, 6.0), (42.0, 3.0)]
    bag = MD().lathe(0.0, 0.0, prof, 28, top=True)
    seam = MD().tube(0.0, 0.0, 31, 34, 59.0, 56.5, 28)
    handle = MD().bar((-13.0, 0.0, 54.0), (13.0, 0.0, 54.0), 2.6)
    handle.bar((-13.0, 0.0, 54.0), (-13.0, 0.0, 50.0), 2.6)
    handle.bar((13.0, 0.0, 54.0), (13.0, 0.0, 50.0), 2.6)
    return [("bean_bag", bag, None), ("bean_seam", seam, None), ("bean_handle", handle, None)]
    # material set per placement (slate / teal)


def m_side_table():
    top = MD().cyl(0.0, 0.0, 52, 57, 30, 24)
    stem = MD().cyl(0.0, 0.0, 6, 52, 4, 16).cyl(0.0, 0.0, 0, 6, 19, 24)
    return [("stable_top", top, "stone"), ("stable_stem", stem, "dark")]


def m_snackbar():
    """Snack counter 700 long (local x), front facing +y: dark finned body, steel footrail, stone top with a warm
    strip under its overhang, and a glass cake dome on the counter."""
    body = MD().box(-350, 350, -35, 35, 8, 104, 2.0)
    body.box(-338, 338, -28, 28, 0, 8, 0.8)
    fins = MD()
    x = -330.0
    while x <= 330.0:
        fins.box(x - 3, x + 3, 35, 40, 10, 100, 0.6)
        x += 18.0
    fins.box(-340, 340, 38, 44, 22, 27, 0.8)
    top = MD().box(-358, 358, -46, 46, 104, 111, 1.5)
    led = MD().box(-346, 346, 40, 44, 101, 103.5, 0.3)
    dome = MD().lathe(-240.0, 0.0, [(114.0, 26.0), (120.0, 23.0), (127.0, 15.0), (131.0, 6.0), (132.0, 1.0)],
                      24, top=False)
    plinth = MD().cyl(-240.0, 0.0, 111, 114, 28, 24)
    cake = MD().cyl(-240.0, 0.0, 114, 121, 18, 24).cyl(-240.0, 0.0, 121, 127, 9, 24)
    return [("snack_body", body, "dark"), ("snack_fins", fins, "steel"), ("snack_top", top, "stone"),
            ("snack_led", led, "led"), ("snack_dome", dome, "glass"), ("snack_plinth", plinth, "stone"),
            ("snack_cake", cake, "fabric")]


def m_popcorn():
    """Popcorn machine for the counter top: dark base, corner posts, a lit glass case, a steel kettle hanging
    from the top and a warm heap of popped corn in the bottom of the case (inside the glass, under the kettle)."""
    base = MD().box(-72, 72, -30, 30, 0, 18, 1.5)
    posts = MD()
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            posts.box(sx * 66 - 4, sx * 66 + 4, sy * 26 - 4, sy * 26 + 4, 18, 98, 0.8)
    posts.box(-74, 74, -32, 32, 98, 106, 1.2)
    glass = MD()
    glass.box(-68, 68, 25, 26.5, 20, 96, 0.3)
    glass.box(-68, 68, -26.5, -25, 20, 96, 0.3)
    glass.box(66, 68, -26, 26, 20, 96, 0.3)
    glass.box(-68, -66, -26, 26, 20, 96, 0.3)
    kettle = MD().cyl(0.0, 0.0, 46, 92, 17, 16).cyl(0.0, 0.0, 42, 46, 9, 12).cyl(0.0, 0.0, 92, 100, 4, 8)
    heap = MD().lathe(0.0, 0.0, [(18.0, 20.0), (21.0, 22.0), (28.0, 22.0), (34.0, 17.0), (38.0, 9.0),
                                (39.0, 3.0)], 20, top=True)
    lamp = MD().box(-62, 62, 21, 22, 92, 94, 0.3)
    return [("pop_base", base, "dark"), ("pop_post", posts, "steel"), ("pop_glass", glass, "glass"),
            ("pop_kettle", kettle, "steel"), ("pop_heap", heap, "pop"), ("pop_lamp", lamp, "led")]


def m_backshelf():
    """Back shelf unit 700 long facing +y: end panels, back panel, three steel bottle shelves, a warm strip
    under the top, and a menu board on top."""
    frame = MD()
    for sx in (-1.0, 1.0):
        frame.box(sx * 345 - 5, sx * 345 + 5, -20, 20, 0, 212, 1.5)
    frame.box(-350, 350, -20, -16, 0, 212, 0.8)
    frame.box(-350, 350, -20, 20, 206, 214, 1.2)
    shelves = MD()
    for z in (58, 108, 158):
        shelves.box(-344, 344, -16, 17, z, z + 4, 0.6)
    strip = MD().box(-340, 340, 14, 17, 196, 199, 0.5)
    under = MD()
    for z in (58, 108, 158):
        under.box(-340, 340, 12, 15, z - 2.0, z, 0.3)          # warm strip under each shelf board
    menu = MD().box(-210, 210, 16, 21, 214, 282, 1.0)
    return [("shelf_frame", frame, "dark"), ("shelf_board", shelves, "steel"), ("shelf_strip", strip, "glow"),
            ("shelf_under", under, "led"), ("shelf_menu", menu, "black")]


def m_bottle():
    prof = [(0.0, 4.2), (20.0, 4.2), (24.0, 3.4), (29.0, 1.5), (32.0, 1.3)]
    return [("bottle", MD().lathe(0.0, 0.0, prof, 12, top=True), None)]


def m_cup():
    """A short rocks glass: thick base, thin hollow wall, open top."""
    md = MD().cyl(0.0, 0.0, 0.0, 2.0, 4.0, 14)
    md.tube(0.0, 0.0, 2.2, 11.0, 4.0, 3.6, 14)
    return [("cup", md, "glass")]


def m_candle():
    """A small scented candle: a glass votive, white wax and a warm flame."""
    jar = MD().tube(0.0, 0.0, 0, 8, 4.2, 3.6, 14)
    wax = MD().cyl(0.0, 0.0, 0.0, 7.0, 3.5, 14)
    flame = MD().lathe(0.0, 0.0, [(7.0, 1.6), (10.0, 1.2), (12.0, 0.2)], 8, top=False)
    return [("candle_jar", jar, "glass"), ("candle_wax", wax, "fabric"), ("candle_flame", flame, "led")]


def m_sign_board():
    """The venue-name board hanging on the screen's top beam: a dark blade with a thin lit lip."""
    board = MD().box(-4, 4, -500, 500, 0, 80, 1.0)
    lip = MD().box(-5, 5, -496, 496, 74, 78.5, 0.4)
    return [("sign_board", board, "black"), ("sign_lip", lip, "led")]


def m_stool():
    """Bar stool facing -y (toward the counter): steel pedestal and footrest, a padded seat and a low back on
    two uprights."""
    metal = MD()
    metal.cyl(0.0, 0.0, 7, 76, 4.5, 16)
    metal.cyl(0.0, 0.0, 0, 7, 24, 24)
    metal.tube(0.0, 0.0, 27, 31, 18, 15.5, 24)
    for a in (0.0, 90.0, 180.0, 270.0):
        r = math.radians(a)
        metal.bar((0.0, 0.0, 29.0), (16 * math.cos(r), 16 * math.sin(r), 29.0), 3.0)
    seat = MD().cyl(0.0, 0.0, 76, 84, 21, 24)
    back = MD()
    back.box(-25, -20, -15, 15, 88, 108, 1.5)
    for sy in (-12.0, 12.0):
        back.bar((-21.0, sy, 84.0), (-22.5, sy, 89.0), 2.4)
    return [("stool_metal", metal, "steel"), ("stool_seat", seat, "fabric"), ("stool_back", back, "dark")]


def m_planter_long():
    stone = MD().box(-120, 120, -27, 27, 0, 52, 2.0)
    cope = MD()
    cope.box(-123, 123, -33, -27, 52, 58, 0.8)
    cope.box(-123, 123, 27, 33, 52, 58, 0.8)
    cope.box(-123, -117, -27, 27, 52, 58, 0.8)
    cope.box(117, 123, -27, 27, 52, 58, 0.8)
    soil = MD().box(-116, 116, -23, 23, 48, 54, 0.5)
    return [("planter_stone", stone, "planter"), ("planter_cope", cope, "stone"), ("planter_soil", soil, "soil")]


def m_festoon_pole():
    return [("fpole", MD().cyl(0.0, 0.0, 0, 6, 16, 16).cyl(0.0, 0.0, 6, 312, 3.6, 12).cyl(0.0, 0.0, 306, 318, 6, 12),
             "dark")]


def m_bulb():
    bulb = MD().lathe(0.0, 0.0, [(0.0, 1.2), (3.0, 4.4), (7.0, 4.8), (11.0, 2.6), (13.0, 1.2)], 10, top=False)
    return [("bulb", bulb, "glow")]


def wire_spans(w, d):
    """Festoon spans in the venue frame (deck centre, z over the paver tops): the six pole tops round the deck
    plus a cross span. Returns (poles [(lx, ly)], spans [(p0, p1)] in 3D local points at wire height)."""
    hx, hy = w / 2 - 300.0, d / 2 - 160.0
    poles = [(-hx, -hy), (0.0, -hy), (hx, -hy), (hx, hy), (0.0, hy), (-hx, hy)]
    top = 318.0
    spans = []
    for i in range(6):
        x0, y0 = poles[i]
        x1, y1 = poles[(i + 1) % 6]
        spans.append(((x0, y0, top), (x1, y1, top)))
    spans.append(((0.0, -hy, top), (0.0, hy, top)))
    return poles, spans


def sag_points(p0, p1, step=55.0):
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
    _poles, spans = wire_spans(w, d)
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
        "lounger": m_lounger(), "side_table": m_side_table(), "speaker": m_speaker(),
        "projector": m_projector(), "snackbar": m_snackbar(), "popcorn": m_popcorn(),
        "backshelf": m_backshelf(), "stool": m_stool(), "planter_long": m_planter_long(),
        "festoon_pole": m_festoon_pole(), "bulb": m_bulb(), "beanbag": m_beanbag(),
        "bottle": m_bottle(), "cup": m_cup(), "candle": m_candle(), "sign_board": m_sign_board(),
    }
    for piece, parts in specs.items():
        PARTS[piece] = [(k, mesh_of(k, md), mk) for k, md, mk in parts]
    log("meshes: " + ", ".join(f"{k} {v}" for k, v in sorted(MESH_TRIS.items())))
    return PARTS


SIZE_PARTS = {}


def size_parts(w, d):
    """Per-size parts (deck, rail, screen, wire) for a w x d cinema, cached."""
    key = (w, d)
    if key not in SIZE_PARTS:
        out = {}
        for piece, parts in (("deck", m_deck(w, d)), ("rail", m_rail(w, d)),
                             ("screen", m_screen(d - 260.0)), ("wire", m_wire(w, d))):
            out[piece] = [(k, mesh_of(k, md), mk) for k, md, mk in parts]
        SIZE_PARTS[key] = out
    return SIZE_PARTS[key]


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
    for p in RING23_PREFIXES:
        if label.startswith(p):
            return p
    return None


def is_roof_candidate(label):
    """A ring 2/3 district building's bare roof or slab surface (never a dressed top or furniture part)."""
    p = roof_prefix(label)
    if p is None:
        return False
    core = label[len(p):].lower()
    if any(w in core for w in ROOF_EXCLUDE):
        return False
    return ROOF_WORD.search(core) is not None


def ring_blocks():
    """Every ring 2 and ring 3 block from outskirts_plan, as [(ring, district, block name)]."""
    out = []
    for ring, table in ((2, OP.DISTRICTS_RING2), (3, OP.DISTRICTS_RING3)):
        for dist in sorted(table):
            dd = table[dist]
            for c in dd["cols"]:
                for r in dd["rows"]:
                    out.append((ring, dist, f"{c}-{r}"))
    return out


def scan_block(clear, ring, dist, block):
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
        if max(bw, bh) < 2600.0 or min(bw, bh) < 1800.0:
            continue
        out.append({"label": pts[comp[0]][3], "prefix": roof_prefix(pts[comp[0]][3]),
                    "z": zmed, "bbox": bb, "area": bw * bh, "npts": len(comp),
                    "ring": ring, "district": dist, "block": block})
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
    # perimeter and the ring outside it first (a spot near a slab edge or a parapet fails there, fast),
    # then the interior grid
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


def try_spot(clear, cluster, w, d, yaw, tries=30):
    """Centre-out search inside the traced roof plane for one validated cinema spot. Returns (cx, cy) or None."""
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


# ------------------------------------------------------------------ cinema layout
def venue_layout(w, d):
    """Local (venue-frame) layout for a w x d deck: +x toward the screen. Returns a dict of positions, or None
    with a reason when the pieces would overlap (the caller then skips that size)."""
    sw = d - 260.0
    screen_x = w / 2 - 210.0
    bean_x = screen_x - 340.0
    rows_n = 4 if w >= 2600 else 3
    pitch = 330.0 if w >= 2600 else 310.0
    row_xs = [bean_x - 300.0 - i * pitch for i in range(rows_n)]
    proj_x = -w / 2 + 330.0
    bar_y = -d / 2 + 300.0
    shelf_y = bar_y - 190.0
    stool_y = bar_y + 150.0
    bar_x = -w / 2 + 900.0
    aud_lo = stool_y + 140.0
    aud_hi = d / 2 - 240.0
    aud_c = (aud_lo + aud_hi) / 2.0
    ncols = 5 if d >= 1800 else 4
    col_ys = [aud_c + (i - (ncols - 1) / 2.0) * 250.0 for i in range(ncols)]
    rects = []

    def rect(name, lx, ly, hx, hy):
        rects.append((name, lx - hx, lx + hx, ly - hy, ly + hy))

    rect("screenpanel", screen_x, 0.0, 12.0, sw / 2)
    rect("screenpost0", screen_x, sw / 2 + 45.0, 40.0, 45.0)
    rect("screenpost1", screen_x, -(sw / 2 + 45.0), 40.0, 45.0)
    # the feet under the posts, as their exposed front/rear parts only (the post itself rises from the middle)
    rect("screenfoot0f", screen_x - 88.0, sw / 2 + 45.0, 42.0, 45.0)
    rect("screenfoot0b", screen_x + 106.0, sw / 2 + 45.0, 64.0, 45.0)
    rect("screenfoot1f", screen_x - 88.0, -(sw / 2 + 45.0), 42.0, 45.0)
    rect("screenfoot1b", screen_x + 106.0, -(sw / 2 + 45.0), 64.0, 45.0)
    rect("projector", proj_x, aud_c, 155.0, 155.0)
    rect("snackbar", bar_x, bar_y, 365.0, 50.0)
    rect("backshelf", bar_x, shelf_y, 360.0, 30.0)
    for i, sx in enumerate((-270.0, -90.0, 90.0, 270.0)):
        rect(f"stool{i}", bar_x + sx, stool_y, 30.0, 30.0)
    for ri, rx in enumerate(row_xs):
        for ci, cyv in enumerate(col_ys):
            rect(f"lounger{ri}_{ci}", rx, cyv, 95.0, 34.0)
    for ci, cyv in enumerate(col_ys):
        rect(f"beanbag{ci}", bean_x, cyv, 64.0, 64.0)
    for ri in (0, 2):
        if ri < rows_n:
            for ci in range(ncols - 1):
                if ci % 2 == 0:
                    rect(f"sidetable{ri}_{ci}", row_xs[ri], (col_ys[ci] + col_ys[ci + 1]) / 2.0, 32.0, 32.0)
    poles, _spans = wire_spans(w, d)
    for pi, (px, py) in enumerate(poles):
        rect(f"pole{pi}", px, py, 18.0, 18.0)
    for pi, px in enumerate((-700.0, -250.0)):
        rect(f"planter{pi}", px, d / 2 - 110.0, 125.0, 35.0)
    rect("speaker0", screen_x - 260.0, d / 2 - 110.0, 50.0, 50.0)
    rect("speaker1", screen_x - 260.0, -(d / 2 - 110.0), 50.0, 50.0)
    for i in range(len(rects)):
        for j in range(i + 1, len(rects)):
            a, b = rects[i], rects[j]
            if a[1] < b[2] and b[1] < a[2] and a[3] < b[4] and b[3] < a[4]:
                return None, f"{a[0]} overlaps {b[0]}"
    return {
        "sw": sw, "screen_x": screen_x, "bean_x": bean_x, "row_xs": row_xs,
        "proj_x": proj_x, "bar_x": bar_x, "bar_y": bar_y, "shelf_y": shelf_y,
        "stool_y": stool_y, "col_ys": col_ys, "aud_c": aud_c, "poles": poles,
    }, ""


BOTTLE_MATS = ("bottle_blue", "bottle_green", "bottle_clear")


def build_cinema(b, cx, cy, zroof, w, d, vyaw, idx, name, rng):
    """Queue one cinema's meshes into b and return (texts, lights) to spawn after the queue merges.
    Layout is checked first; on an overlap nothing is queued and None is returned."""
    lay, why = venue_layout(w, d)
    if lay is None:
        log(f"  cinema {idx} layout rejected ({why})")
        SKIPPED[0] += 1
        return None
    zdeck = zroof + 12.0                      # paver tops
    sp = size_parts(w, d)
    for key, sm, mk in sp["deck"]:
        b.mesh(key, sm, MAT[mk], cx, cy, zroof, vyaw, 1.0, no_shadow=(mk in NO_SHADOW_MATS))
    count("deck")
    for key, sm, mk in sp["rail"]:
        b.mesh(key, sm, MAT[mk], cx, cy, zroof + 13.0, vyaw, 1.0, no_shadow=(mk in NO_SHADOW_MATS))
    count("rail")

    def put(piece, lx, ly, lyaw=0.0, s=1.0, z=None):
        wx, wy = local(cx, cy, vyaw, lx, ly)
        place(b, PARTS[piece], wx, wy, zdeck if z is None else z, vyaw + lyaw, s)
        count(piece)

    # screen, speakers, projector
    sx_, sy_ = local(cx, cy, vyaw, lay["screen_x"], 0.0)
    for key, sm, mk in sp["screen"]:
        b.mesh(key, sm, MAT[mk], sx_, sy_, zdeck, vyaw, 1.0, no_shadow=(mk in NO_SHADOW_MATS))
    count("screen")
    bx_, by_ = local(cx, cy, vyaw, lay["screen_x"] - 40.0, 0.0)
    place(b, PARTS["sign_board"], bx_, by_, zdeck + 800.0, vyaw)      # name board on the beam, not floating text
    for sgn, sang in ((1.0, 22.0), (-1.0, -22.0)):
        put("speaker", lay["screen_x"] - 260.0, sgn * (d / 2 - 110.0), sang)
    put("projector", lay["proj_x"], lay["aud_c"])
    # loungers, side tables, beanbags
    for ri, rx in enumerate(lay["row_xs"]):
        for ci, cyv in enumerate(lay["col_ys"]):
            put("lounger", rx, cyv, rng.uniform(-3.0, 3.0))
        if ri in (0, 2):
            for ci in range(len(lay["col_ys"]) - 1):
                if ci % 2 == 0:
                    sty = (lay["col_ys"][ci] + lay["col_ys"][ci + 1]) / 2.0
                    put("side_table", rx, sty)
                    put("candle", rx - 8.0, sty, z=zdeck + 57.0)
                    put("cup", rx + 9.0, sty, z=zdeck + 57.0)
    for ci, cyv in enumerate(lay["col_ys"]):
        mk = "slate" if ci % 2 == 0 else "teal"
        wx, wy = local(cx, cy, vyaw, lay["bean_x"], cyv)
        byaw, bs = vyaw + rng.uniform(0, 360), rng.uniform(0.95, 1.08)
        for key, sm, _mk in PARTS["beanbag"]:
            b.mesh(key, sm, MAT[mk], wx, wy, zdeck, byaw, bs, no_shadow=False)
        count("beanbag")
    # snack bar, stools, back shelf with bottles, popcorn machine on the counter
    put("snackbar", lay["bar_x"], lay["bar_y"])
    for sox in (-270.0, -90.0, 90.0, 270.0):
        put("stool", lay["bar_x"] + sox, lay["stool_y"], -90.0)
    put("backshelf", lay["bar_x"], lay["shelf_y"])
    put("popcorn", lay["bar_x"] + 220.0, lay["bar_y"], z=zdeck + 111.0)
    put("cup", lay["bar_x"] - 150.0, lay["bar_y"] + 5.0, z=zdeck + 111.0)
    sm_bottle = PARTS["bottle"][0][1]
    for shelf_z in (62.0, 112.0, 162.0):
        nb = 9
        for i in range(nb):
            lx = lay["bar_x"] - 300 + 600 * (i + 0.5) / nb + rng.uniform(-6, 6)
            wx, wy = local(cx, cy, vyaw, lx, lay["shelf_y"])
            mk = BOTTLE_MATS[rng.randrange(3)]
            b.mesh("bottle", sm_bottle, MAT[mk], wx, wy, zdeck + shelf_z, vyaw, rng.uniform(0.9, 1.1),
                   no_shadow=True)
        count("bottle_row", nb)
    # planters with shrubs along the far rail
    for px in (-700.0, -250.0):
        put("planter_long", px, d / 2 - 110.0)
        if MAT_OK.get("shrub"):
            for off in (-96.0, -48.0, 0.0, 48.0, 96.0):
                wx, wy = local(cx, cy, vyaw, px + off, d / 2 - 110.0)
                b.mesh("shrub", SHRUB, None, wx, wy, zdeck + 54, vyaw + rng.uniform(0, 360),
                       rng.uniform(0.42, 0.62))
                count("shrub")
    # festoon poles, wires, bulbs
    for (px, py) in lay["poles"]:
        put("festoon_pole", px, py)
    wx_, wy_ = cx, cy
    for key, sm, mk in sp["wire"]:
        b.mesh(key, sm, MAT[mk], wx_, wy_, zdeck, vyaw, 1.0, no_shadow=True)
    count("wire")
    _poles, spans = wire_spans(w, d)
    nbulb = 0
    for p0, p1 in spans:
        pts = sag_points(p0, p1, step=65.0)
        for (lx, ly, lz) in pts[1:-1]:
            wx2, wy2 = local(cx, cy, vyaw, lx, ly)
            place(b, PARTS["bulb"], wx2, wy2, zdeck + lz - 11.0, vyaw, 1.0)
            nbulb += 1
    count("bulb", nbulb)
    count("cinema")
    # texts and lights, spawned by the caller once this venue's meshes have merged cleanly
    texts = []
    tx, ty = local(cx, cy, vyaw, lay["screen_x"] - 50.0, 0.0)
    texts.append((f"sign{idx}", name, tx, ty, zdeck + 840.0, vyaw + 180.0, 58.0))
    mx, my = local(cx, cy, vyaw, lay["bar_x"], lay["shelf_y"] + 30.0)
    texts.append((f"menu{idx}", "POPCORN - SODA - TREATS", mx, my, zdeck + 248.0, vyaw + 90.0, 30.0))
    lights = []
    lx1, ly1 = local(cx, cy, vyaw, lay["bar_x"], lay["bar_y"] + 60.0)
    lights.append((f"bar{idx}", lx1, ly1, zdeck + 250.0, 70.0, 1000.0, 2700.0))
    lx2, ly2 = local(cx, cy, vyaw, 0.0, lay["aud_c"])
    lights.append((f"seats{idx}", lx2, ly2, zdeck + 270.0, 55.0, 1200.0, 2700.0))
    return texts, lights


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
    global DressedBox
    DressedBox = [(box, who) for (box, who) in clear.boxes
                  if box is not None and who.startswith(DRESSED_PREFIXES)]
    log(f"dressed-roof pieces to keep clear of: {len(DressedBox)}")
    log("pass note: rail gate at the +y end of the back rail (was behind the bar stools); venue name on a "
        "board on the screen beam (was floating text)")
    build_materials()
    build_pieces()

    blocks = ring_blocks()
    log(f"ring 2 + ring 3 blocks from outskirts_plan: {len(blocks)}")
    clusters = []
    for (ring, dist, block) in blocks:
        clusters.extend(scan_block(clear, ring, dist, block))
    clusters.sort(key=lambda c: (-c["area"], c["label"], c["block"]))
    log(f"roof planes: {len(clusters)} flat ring 2/3 roof slabs at least 15 m over datum; largest:")
    for c in clusters[:25]:
        bb = c["bbox"]
        log(f"  ring{c['ring']} {c['district']} {c['block']} {c['label']} z {c['z']:.0f}, "
            f"{(bb[1] - bb[0]) / 100:.0f} x {(bb[3] - bb[2]) / 100:.0f} m traced, {c['npts']} flat points")

    # validate spots on the largest roofs first, until we have a good pick or have tried enough roofs
    validated = []
    tried = 0
    for c in clusters:
        if len(validated) >= 10 or tried >= 60:
            break
        tried += 1
        found = None
        for (w, d) in SIZES:
            for vyaw in (0.0, 90.0):
                spot = try_spot(clear, c, w, d, vyaw)
                if spot:
                    found = (w, d, vyaw, spot[0], spot[1])
                    break
            if found:
                break
        if not found:
            log(f"no validated cinema spot on {c['label']} ({c['block']}, z {c['z']:.0f}): skipped")
            SKIPPED[0] += 1
            continue
        w, d, vyaw, gx, gy = found
        validated.append({"cluster": c, "w": w, "d": d, "yaw": vyaw, "cx": gx, "cy": gy})
        log(f"validated cinema spot: ring{c['ring']} {c['district']} {c['block']} {c['label']} at "
            f"({gx:.0f},{gy:.0f}) z {c['z']:.0f}, {w / 100:.0f} x {d / 100:.0f} m, yaw {vyaw:.0f}")
    log(f"validated spots: {len(validated)} (tried {tried} roof planes)")

    # pick order: best ring 2, best ring 3, then the rest by roof size, each at least MIN_SEP from those picked
    ordered = []
    for ring in (2, 3):
        cand = [v for v in validated if v["cluster"]["ring"] == ring]
        if cand:
            ordered.append(cand[0])
    for v in validated:
        if v not in ordered:
            ordered.append(v)
    picks = []
    for v in ordered:
        if len(picks) >= MAX_CINEMAS:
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
            got = build_cinema(vb, v["cx"], v["cy"], c["z"], v["w"], v["d"], v["yaw"], built, name, rng)
        except Exception as e:  # noqa: BLE001
            log(f"cinema on {c['label']} failed ({e}); its queued pieces were dropped\n"
                f"{traceback.format_exc()[-1200:]}")
            got = None
        if not got:
            placed.clear()
            placed.update(saved_counts)
            continue
        texts, lights = got
        b.merge(vb)
        for (lab, txt, tx2, ty2, tz2, tyaw, tsize) in texts:
            spawn_text(lab, txt, tx2, ty2, tz2, tyaw, tsize)
        for (lab, lx3, ly3, lz3, cd, rad, temp) in lights:
            point_light(lab, lx3, ly3, lz3, cd, rad, temp)
        built += 1
        log(f"cinema {built}: '{name}' on {c['label']} roof (ring{c['ring']} {c['district']}, block "
            f"{c['block']}) at ({v['cx']:.0f},{v['cy']:.0f}) z {c['z']:.0f}, "
            f"{v['w'] / 100:.0f} x {v['d'] / 100:.0f} m, yaw {v['yaw']:.0f}")

    b.flush()
    log("placed counts: " + (", ".join(f"{k} {v}" for k, v in sorted(placed.items())) or "nothing"))
    log(f"cinemas built: {built} (target 3 to 4 on ring 2 and ring 3 roofs)")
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
