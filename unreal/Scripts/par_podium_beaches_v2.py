"""par_podium_beaches_v2: private man-made beaches on the apartment podiums (job 1084 of the swarm).

SWARM.md job 1084, word for word:
"Private man-made beaches on the apartment podiums (requeued): white sand, a shallow lagoon pool with a
gentle wave edge, cabanas, palms, a pool bar"

Label prefix ppb2x_, folder City/Paradise/PodiumBeaches2, run after the apartment districts and their
amen_* jobs (PC order). Requeued from job 574 (par_podium_beaches, claim only, never built).

Ryan's apartment rule (top of SWARM.md), word for word:
"Apartments can't be normal apartments... they have to be fucking awesome to explore and have absurd
amenities like lagunas/wave pools with beaches and water parks (that the user can actually go on).
all the ridiculous amenities of the top societies in the world. And everything beautiful! LFG"

What it builds (prefix ppb2x_, folder City/Paradise/PodiumBeaches2, own materials and meshes there):
one private podium beach per apartment district (northwest, neighborhoods, uptown, gardens), each on
its own raised stone podium deck inside an apartment block, next to the amenity decks the amen_* jobs
built (spots nearest an existing amenity pool deck are tried first, the way par_wave_pools.py does):
  - a shallow lagoon pool: open tiled basin (floor, tiled walls, open water sheet below deck level,
    stone coping sunk into the wall tops, never water sealed under a solid slab), an underwater bench
    along the south wall, entry steps through a gap in the west wall with a steel grab ladder;
  - a white sand beach: one continuous walkable sand wedge sloping from the east deck down into the
    shallow water, a darker wet band hugging the slope at the waterline, and the gentle wave edge:
    two soft foam lines floating at the surface where the sand meets the water;
  - a pool bar on the south deck facing the lagoon: fluted counter with a stone top and footrail,
    back bar with three lit bottle shelves, stools, a lit invented-name sign and festoon poles with
    sagging string lights over the bar court;
  - a cabana row of curtained cabanas with daybeds along the east deck facing the lagoon;
  - loungers with side tables and umbrellas on the sand top and the north deck, palms (the real
    SM_ext_palm scaled when it loads, a built palm otherwise) in planter boxes at the corners and in
    the sand flanking the slope, long planters with shrubs, tiki torches, path bollards, festoon
    strings, a lit entry sign on the north deck and stone steps down from the podium there.
Invented names only, no people, no real brands, no browns on furniture.

Where (checked at run time, nothing guessed): candidate spots are generated on a lattice inside the
blocks of district_plan.theme_blocks() for the four apartment districts, keeping each footprint and
its plinth rim at least 12 m inside the block line (sidewalks and crossings stay clear). Every spot
passes city_clear.Clearance (ground traced with clear.ground(x, y), ground range at most 300 cm,
footprint and plinth rim clear up to full height) and is claimed before building. The podium deck is
built as stone plinth and paver strips round the open basin shaft, so the basin floor, walls, sand
slope and water show and nothing is sealed under a solid slab. A district where no spot fits at any
of the three sizes is logged and skipped.

Safety: the only actors ever destroyed are ppb2x_* from a previous run of this script (destroyed
after every material and mesh has loaded, so a missing asset leaves the old build intact). Nothing
existing is moved, hidden, re-materialled or deleted; Ryan's tower and the office folders are never
touched. Repeated parts are instanced (one InstancedStaticMeshComponent actor per part and material),
signs are lit TextRender actors, lights are shadowless point lights.

Run in the live editor (PC session only, after the apartment districts and their amenity jobs):
    py "Scripts/par_podium_beaches_v2.py"
Log: par_podium_beaches_v2.txt next to this script. Safe to re-run (destroys only ppb2x_* first).
Model: Muse Ember 1.1 Free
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

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "ppb2x_"
FOLDER = "City/Paradise/PodiumBeaches2"
ASSETS = "/Game/City/Paradise/PodiumBeaches2"

PALM_PATH = "/Game/Exterior/Props/SM_ext_palm"     # on main; built palm otherwise
SHRUB_PATH = "/Game/Exterior/Props/SM_ext_shrub"   # on main; built shrub otherwise

DISTRICTS = [
    ("northwest", ["PALM LAGOON", "TIDELINE BEACH", "CORAL LAGOON"]),
    ("neighborhoods", ["WHITE SAND LAGOON", "THE PRIVATE BEACH", "LAGOON NO. 9"]),
    ("uptown", ["SKY LAGOON BEACH", "AZURE PODIUM BEACH", "THE SAND DECK"]),
    ("gardens", ["FERN LAGOON", "CANOPY BEACH", "THE QUIET LAGOON"]),
]
BAR_NAMES = ["THE LAGOON BAR", "TIDELINE BAR", "WHITE SAND BAR", "SHALLOW BAY BAR"]
AMEN_PREFIXES = ("amnwx_", "amnbx_", "amgdx_", "amhlx_", "amesx_", "amlkx_", "amupx_", "amdtx_",
                 "amwpx_", "amcpx_", "amfsx_", "ammkx_", "ammux_", "amcix_", "amrsx_", "amolx_",
                 "amtpx_", "amspx_")

RIM = 150.0              # a plinth runs this far past its footprint on every side (cm)
Z_STEP = 20.0            # deck top sits this far above the highest ground under it (cm)
PLINTH_BELOW = 100.0     # a plinth starts this far under the lowest ground, so nothing floats (cm)
INSET = 1200.0           # every footprint stays this far inside its block line
CHECK_H = 1000.0         # clearance height over the deck (festoon poles are the tallest piece)
WATER_TOP = -18.0        # open lagoon water surface, local z (deck top is 0)
POOL_FLOOR = -80.0       # basin floor top (a shallow lagoon)
WALL_T = 40.0            # basin wall thickness
WALL_TOP = 10.0          # basin wall top (coping sits sunk into it)
MAX_LIGHTS = 24          # shadowless point lights, budget for the whole job
SIZES = [(4700.0, 3900.0), (4300.0, 3600.0), (3900.0, 3300.0)]

LOG = []
COUNT = {}
SKIPPED = []
MAT = {}
MAT_OK = {}
REAL = {}
PALM_H = [950.0]         # SM_ext_palm height at scale 1 (read from its bounds when it loads)
POOL_PTS = []            # existing amenity-job water instance centres (world x, y), for spot ranking
LIGHTS = [0]


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


# ------------------------------------------------------------------ materials (own, in ASSETS)
def _mat_asset(name):
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) if eal.does_asset_exist(path) else None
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


def make_mat(name, rgb, rough=0.5, metal=0.0, emit=None, two_sided=False):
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


def make_water(name, rgb, opacity=0.45):
    """Translucent lagoon water: shallow and clear over the tiled floor."""
    m = _mat_asset(name)
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    for prop, val in (("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING),
                      ("screen_space_reflections", False), ("allow_front_layer_translucency", False)):
        try:
            m.set_editor_property(prop, val)
        except Exception as e:  # noqa: BLE001
            log(f"  note: {name}: {prop} not set ({e})")
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -500, 0)
    c.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    o = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -500, 200)
    o.set_editor_property("r", float(opacity))
    mel.connect_material_property(o, "", MP.MP_OPACITY)
    for val, prop, y in ((0.05, MP.MP_ROUGHNESS, 300), (0.0, MP.MP_METALLIC, 400), (1.0, MP.MP_SPECULAR, 100)):
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -500, y)
        k.set_editor_property("r", float(val))
        mel.connect_material_property(k, "", prop)
    mel.recompile_material(m)
    return m


def build_materials():
    specs = {
        "stone": ("M_Ppb2x_PaverStone", (0.62, 0.61, 0.58), 0.65, 0.0, None, False),
        "stone_dark": ("M_Ppb2x_DarkBorder", (0.10, 0.10, 0.11), 0.55, 0.15, None, False),
        "stone_mid": ("M_Ppb2x_PlinthStone", (0.48, 0.48, 0.47), 0.70, 0.0, None, False),
        "stone_white": ("M_Ppb2x_WhiteStone", (0.82, 0.82, 0.80), 0.35, 0.0, None, False),
        "tile": ("M_Ppb2x_LagoonTile", (0.28, 0.52, 0.58), 0.25, 0.0, None, False),
        "sand": ("M_Ppb2x_WhiteSand", (0.88, 0.83, 0.72), 0.90, 0.0, None, False),
        "sand_wet": ("M_Ppb2x_WetSand", (0.72, 0.66, 0.55), 0.55, 0.0, None, False),
        "foam": ("M_Ppb2x_Foam", (0.95, 0.97, 0.98), 0.60, 0.0, None, False),
        "steel": ("M_Ppb2x_Steel", (0.56, 0.56, 0.58), 0.32, 1.0, None, False),
        "black": ("M_Ppb2x_BlackMetal", (0.035, 0.035, 0.040), 0.40, 0.85, None, False),
        "fabric": ("M_Ppb2x_FabricWhite", (0.84, 0.84, 0.82), 0.90, 0.0, None, True),
        "fabric_teal": ("M_Ppb2x_FabricTeal", (0.16, 0.42, 0.48), 0.90, 0.0, None, True),
        "slate": ("M_Ppb2x_FabricSlate", (0.24, 0.27, 0.31), 0.92, 0.0, None, False),
        "pillow": ("M_Ppb2x_PillowCream", (0.86, 0.82, 0.72), 0.92, 0.0, None, False),
        "soil": ("M_Ppb2x_Soil", (0.030, 0.030, 0.030), 0.95, 0.0, None, False),
        "bark": ("M_Ppb2x_PalmBark", (0.16, 0.13, 0.10), 0.90, 0.0, None, False),
        "leaf": ("M_Ppb2x_PalmLeaf", (0.10, 0.32, 0.12), 0.75, 0.0, None, True),
        "glow": ("M_Ppb2x_GlowWarm", (1.00, 0.68, 0.36), 0.40, 0.0, 3.0, False),
        "bulb": ("M_Ppb2x_Bulb", (1.00, 0.74, 0.40), 0.40, 0.0, 3.2, False),
        "flame": ("M_Ppb2x_Flame", (1.00, 0.45, 0.08), 0.40, 0.0, 4.0, False),
        "bottle_green": ("M_Ppb2x_BottleGreen", (0.05, 0.22, 0.08), 0.15, 0.0, 0.4, False),
        "bottle_amber": ("M_Ppb2x_BottleAmber", (0.40, 0.20, 0.04), 0.15, 0.0, 0.4, False),
        "bottle_clear": ("M_Ppb2x_BottleClear", (0.52, 0.58, 0.58), 0.10, 0.0, 0.3, False),
    }
    for key, (name, rgb, rough, metal, emit, ts) in specs.items():
        MAT[key] = make_mat(name, rgb, rough, metal, emit, ts)
        MAT_OK[key] = True
    MAT["water"] = make_water("M_Ppb2x_LagoonWater", (0.02, 0.20, 0.26), 0.45)
    MAT_OK["water"] = True
    log(f"materials: {len(MAT)} own materials in {ASSETS}")


def load_real_meshes():
    """The real kit meshes when they are in the project (loaded before anything is destroyed).
    A missing palm or shrub only switches that piece to its built fallback."""
    for key, path in (("palm", PALM_PATH), ("shrub", SHRUB_PATH)):
        sm = unreal.load_asset(path) if eal.does_asset_exist(path) else None
        if sm is None:
            log(f"  note: real mesh {key} missing ({path}): built piece used instead")
            continue
        REAL[key] = sm
        if key == "palm":
            try:
                bb = sm.get_bounding_box()
                PALM_H[0] = max(bb.max.z - bb.min.z, 1.0)
            except Exception as e:  # noqa: BLE001
                log(f"  note: palm bounds not read ({e}); assuming {PALM_H[0]:.0f} cm")
    log(f"real meshes: {len(REAL)} of 2 loaded"
        + (f"; palm {PALM_H[0]:.0f} cm tall at scale 1" if "palm" in REAL else ""))


def discover_amen_pools():
    """Instance centres of every other job's amenity "water" actors, so spots nearest an
    existing podium pool deck are tried first. Read-only; if the amenity jobs have not run
    in this level yet, the list is empty and spots fall back to the most interior first."""
    pts = []
    for a in ea.get_all_level_actors():
        label = a.get_actor_label()
        if not label.startswith(AMEN_PREFIXES) or "water" not in label.lower():
            continue
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            try:
                n = c.get_instance_count()
            except Exception:  # noqa: BLE001
                continue
            for i in range(n):
                try:
                    p = c.get_instance_transform(i, True).transform_location(unreal.Vector(0.0, 0.0, 0.0))
                except Exception:  # noqa: BLE001
                    continue
                pts.append((p.x, p.y))
    if len(pts) > 400:
        step = int(math.ceil(len(pts) / 400.0))
        pts = pts[::step]
    POOL_PTS.extend(pts)
    log(f"amenity pool decks found in level: {len(POOL_PTS)} water instance centres"
        + (" (spots nearest one are tried first)" if pts else "; none found, interior spots first"))


# ------------------------------------------------------------------ raw mesh builder
# The raw-mesh machinery of city_rooftops.py / amen_downtown.py, copied here (nothing is imported
# across jobs): every piece is a real mesh built once from raw triangles, each carrying one
# material. Local frame: base at z 0, centred on x 0, y 0 unless a builder says otherwise.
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
    """Raw mesh data. Each triangle keeps how it should face: ("away", point) for convex parts,
    ("out" / "in", axis point) for the walls of round parts round a vertical axis, ("dir",
    vector) for flat faces. oriented() turns every triangle to match."""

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
        """A box with every edge chamfered by e (hard edges: each face, strip and corner has its
        own vertices)."""
        sx, sy, sz = x1 - x0, y1 - y0, z1 - z0
        if min(sx, sy, sz) <= 0.0:
            return self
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
                self.quad([Pp(-A, s1 * b, s2 * C), Pp(-A, s1 * B, s2 * C),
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
            rows.append([self._vert((cx + r * math.cos(2 * math.pi * j / n),
                                     cy + r * math.sin(2 * math.pi * j / n), z),
                                    (j / float(n), z / 100.0)) for j in range(n + 1)])
        face = ("in" if inner else "out", (cx, cy, 0.0))
        for i in range(len(rows) - 1):
            r0, r1 = prof[i][1], prof[i + 1][1]
            if r0 < 0.01 and r1 < 0.01:
                continue
            for j in range(n):
                a, b, c, d = rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]
                if r0 < 0.01:
                    self.t.append((a, c, d, face))
                elif r1 < 0.01:
                    self.t.append((a, b, c, face))
                else:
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
        """A palm frond: a tapered diamond card from base to tip, drawn on both faces."""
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
        for k, face_dir in enumerate((n, (-n[0], -n[1], -n[2]))):
            o = (0.0, 0.0, 0.0) if k == 0 else (-n[0] * 0.2, -n[1] * 0.2, -n[2] * 0.2)
            q = [(p[0] + o[0], p[1] + o[1], p[2] + o[2]) for p in pts]
            tp = (tip[0] + o[0], tip[1] + o[1], tip[2] + o[2])
            self.quad(q, ("dir", face_dir))
            self.tri([q[3], q[2], tp], ("dir", face_dir))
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
MCACHE = {}


def mesh_asset(name, md):
    """A static mesh asset ASSETS/name from an MD (street_life.build_mesh's recipe)."""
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
    MESHES[name] = sm
    return sm


def mesh_of(key, md):
    """The cached SM_Ppb2x_<Key> asset for a part key."""
    name = "SM_Ppb2x_" + "".join(w.capitalize() for w in key.split("_") if w)
    if name not in MESHES:
        MESHES[name] = mesh_asset(name, md)
    return MESHES[name]


def md_loft_y(prof, y0, y1):
    """A closed x-z profile extruded along y from y0 to y1 (the sand wedge: its slope runs
    along x, constant across the lagoon depth in y)."""
    md = MD()
    n = len(prof)
    area = sum(prof[i][0] * prof[(i + 1) % n][1] - prof[(i + 1) % n][0] * prof[i][1] for i in range(n))
    for i in range(n):
        x0, z0 = prof[i]
        x1, z1 = prof[(i + 1) % n]
        dx, dz = x1 - x0, z1 - z0
        nrm = (dz, 0.0, -dx) if area < 0.0 else (-dz, 0.0, dx)
        md.quad([(x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0)], ("dir", nrm))
    cx = sum(p[0] for p in prof) / n
    cz = sum(p[1] for p in prof) / n
    for y, d in ((y0, -1.0), (y1, 1.0)):
        for i in range(n):
            x0, z0 = prof[i]
            x1, z1 = prof[(i + 1) % n]
            md.tri([(cx, y, cz), (x0, y, z0), (x1, y, z1)], ("dir", (0.0, d, 0.0)))
    return md


def tilted_box(sx, sy, sz):
    """A box centred on the origin, size sx x sy x sz (pitched by the caller via MD.add)."""
    return MD().box(-sx / 2, sx / 2, -sy / 2, sy / 2, -sz / 2, sz / 2, min(2.0, sx / 4.0))


# ------------------------------------------------------------------ instancing
_sds = [None]
_flagged = set()
NO_SHADOW_MATS = ("water", "glow", "bulb", "flame", "foam",
                  "bottle_green", "bottle_amber", "bottle_clear", "fabric", "fabric_teal")


def ism_actor(label, sm, mat_list, transforms, no_shadow=False):
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a ppb2x_ actor to clean up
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
    for _m in mat_list:
        if _m is not None:
            base = _m.get_base_material()
            if base is not None and base.get_path_name() not in _flagged:
                _flagged.add(base.get_path_name())
                try:
                    mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                except Exception as e:  # noqa: BLE001
                    log(f"  note: ISM usage not flagged on {_m.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


class Batch:
    """One InstancedStaticMeshComponent actor per (part, mesh, material): transforms queued,
    flushed once at the end. A beach builds into its own Batch, merged only if its spot
    checks out, so a failed beach leaves nothing behind."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def mesh(self, key, sm, mat, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None,
             no_shadow=False):
        ent = self.q.setdefault((key, sm, mat, no_shadow), (mat, []))
        ent[1].append(xform(x, y, z, yaw, pitch, roll, sx, sy, sz))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, (k[2], []))[1].extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def flush(self):
        n = 0
        for (key, sm, mat, no_shadow), (_m, ts) in sorted(self.q.items(),
                                                           key=lambda kv: (kv[0][0], kv[0][1].get_name())):
            ism_actor(key, sm, [mat], ts, no_shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []
        return n


_USED_LABELS = set()


def uniq(label):
    """A label that is unique in the run (a re-run destroys all ppb2x_ actors first)."""
    n, k = label, 2
    while n in _USED_LABELS:
        n = f"{label}_{k}"
        k += 1
    _USED_LABELS.add(n)
    return n


def text_now(label, text, x, y, z, yaw, size, rgb=(255, 214, 160)):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (its outward normal)."""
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
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + uniq(label))
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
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
    a.set_actor_label(P + uniq(label))
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


# ------------------------------------------------------------------ piece meshes
# Local frames: furniture bases at z 0, centred on x/y. Seating faces +x (feet +x, backrest -x)
# unless a builder says otherwise; the bar counter runs along x with its front facing +y.
def m_lounger():
    frame = MD()
    frame.box(-92, 92, -32, 32, 22, 30, 1.2)
    for sx in (-78.0, 78.0):
        for sy in (-26.0, 26.0):
            frame.box(sx - 4, sx + 4, sy - 4, sy + 4, 0, 22, 0.6)
    fabric = MD()
    fabric.box(-90, 90, -29, 29, 30, 39, 2.5)
    fabric.add(tilted_box(58, 54, 9), (-66, 0, 54), pitch=-32.0)   # raised head section
    fabric.box(-88, -62, -17, 17, 39, 47, 2.5)                      # pillow at the head end
    return [("lounge_frame", frame, "stone"), ("lounge_fabric", fabric, "fabric")]


def m_side_table():
    top = MD().cyl(0.0, 0.0, 52, 57, 30, 24)
    stem = MD().cyl(0.0, 0.0, 6, 52, 4, 16).cyl(0.0, 0.0, 0, 6, 19, 24)
    return [("stable_top", top, "stone_white"), ("stable_stem", stem, "black")]


def m_umbrella():
    base = MD().cyl(0.0, 0.0, 0, 10, 30, 20)
    pole = MD().cyl(0.0, 0.0, 8, 245, 3.2, 12)
    canopy = MD().lathe(0.0, 0.0, [(238.0, 168.0), (250.0, 118.0), (262.0, 58.0), (270.0, 8.0)], 16, top=True)
    fin = MD().cyl(0.0, 0.0, 268, 282, 2.5, 8)
    return [("umb_base", base, "black"), ("umb_pole", pole, "steel"),
            ("umb_canopy", canopy, "fabric"), ("umb_fin", fin, "steel")]


def m_cabana():
    """Curtained daybed cabana, open front facing -x (toward the lagoon from the east deck):
    four posts, a fabric roof on beams, back and partial side curtains, a daybed inside."""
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
    cur = MD()
    cur.box(162, 168, -140, 140, 40, 250, 0.6)          # back curtain (+x side)
    cur.box(60, 166, -138, -132, 60, 250, 0.6)          # side curtains, partial
    cur.box(60, 166, 132, 138, 60, 250, 0.6)
    tie = MD()
    for sy in (-140.0, 140.0):
        tie.box(-168, -152, sy - 8, sy + 8, 150, 158, 0.6)
    bed = MD()
    bed.box(-110, 110, -80, 80, 14, 34, 2.0)
    bed.box(-110, 110, -80, 80, 34, 52, 3.0)
    bol = MD()
    bol.add(tilted_box(26, 130, 24), (84, 0, 60), pitch=24.0)   # bolster at the head (+x)
    return [("cab_posts", posts, "black"), ("cab_beams", beams, "black"),
            ("cab_roof", roof, "fabric"), ("cab_valance", valance, "fabric"),
            ("cab_curtain", cur, "fabric_teal"), ("cab_tie", tie, "steel"),
            ("cab_bed", bed, "slate"), ("cab_bolster", bol, "pillow")]


def m_bar_counter(ln=700.0):
    """Pool-bar counter, length along local x, front facing +y: dark body on a recessed kick,
    vertical steel fins and a footrail proud of the front, a stone top overhanging both faces."""
    body = MD()
    body.box(-ln / 2, ln / 2, -35, 35, 8, 104, 2.0)
    body.box(-ln / 2 + 12, ln / 2 - 12, -28, 28, 0, 8, 0.8)
    fins = MD()
    x = -ln / 2 + 24
    while x <= ln / 2 - 24:
        fins.box(x - 3, x + 3, 35, 40, 10, 100, 0.6)
        x += 18.0
    fins.box(-ln / 2 + 10, ln / 2 - 10, 38, 44, 22, 27, 0.8)
    top = MD().box(-ln / 2 - 6, ln / 2 + 6, -46, 46, 104, 111, 1.5)
    return [("bar_body", body, "black"), ("bar_fins", fins, "steel"), ("bar_top", top, "stone_white")]


def m_back_bar(ln=660.0):
    """Back bar, length along local x, front facing +y: end panels, a back panel on the -y side,
    three bottle shelves with warm strips under them and a lit top strip."""
    frame = MD()
    frame.box(-ln / 2, -ln / 2 + 10, -20, 20, 0, 206, 1.5)
    frame.box(ln / 2 - 10, ln / 2, -20, 20, 0, 206, 1.5)
    frame.box(-ln / 2, ln / 2, -20, -12, 0, 206, 1.0)
    frame.box(-ln / 2, ln / 2, -20, 20, 206, 214, 1.2)
    shelves = MD()
    strips = MD()
    for sz in (62, 112, 162):
        shelves.box(-ln / 2 + 10, ln / 2 - 10, -10, 18, sz - 4, sz, 0.5)
        strips.box(-ln / 2 + 10, ln / 2 - 10, 12, 16, sz - 10, sz - 6, 0.3)
    toplight = MD().box(-ln / 2 + 6, ln / 2 - 6, 14, 18, 198, 202, 0.3)
    crown = MD().box(-ln / 2 - 4, ln / 2 + 4, -22, 22, 214, 220, 0.8)
    return [("bbar_frame", frame, "black"), ("bbar_shelf", shelves, "stone_dark"),
            ("bbar_strip", strips, "glow"), ("bbar_crown", crown, "black"),
            ("bbar_top", toplight, "glow")]


def m_bottle():
    prof = [(0.0, 4.5), (16.0, 4.5), (20.0, 3.0), (26.0, 1.4), (30.0, 1.4)]
    return [("bottle", MD().lathe(0.0, 0.0, prof, 12, top=True), None)]


def m_stool():
    metal = MD()
    metal.cyl(0.0, 0.0, 7, 76, 4.5, 16)
    metal.cyl(0.0, 0.0, 0, 7, 24, 24)
    metal.lathe(0.0, 0.0, [(27.0, 18.0), (31.0, 18.0)], 20, top=False, bottom=False)
    for a in (0.0, 90.0, 180.0, 270.0):
        r = math.radians(a)
        metal.bar((0.0, 0.0, 29.0), (16 * math.cos(r), 16 * math.sin(r), 29.0), 3.0)
    seat = MD().cyl(0.0, 0.0, 76, 84, 21, 24)
    back = MD()
    back.add(tilted_box(6, 40, 24), (-20, 0, 95), pitch=-8.0)
    back.bar((-19.0, -14.0, 84.0), (-21.0, -12.0, 92.0), 3.0)
    back.bar((-19.0, 14.0, 84.0), (-21.0, 12.0, 92.0), 3.0)
    return [("stool_metal", metal, "black"), ("stool_seat", seat, "fabric"), ("stool_back", back, "black")]


def m_planter_long(ln=260.0):
    stone = MD().box(-ln / 2, ln / 2, -27, 27, 0, 52, 2.0)
    cope = MD()
    cope.box(-ln / 2 - 3, ln / 2 + 3, -33, -27, 52, 58, 0.8)
    cope.box(-ln / 2 - 3, ln / 2 + 3, 27, 33, 52, 58, 0.8)
    cope.box(-ln / 2 - 3, -ln / 2 + 3, -27, 27, 52, 58, 0.8)
    cope.box(ln / 2 - 3, ln / 2 + 3, -27, 27, 52, 58, 0.8)
    soil = MD().box(-ln / 2 + 4, ln / 2 - 4, -23, 23, 48, 54, 0.5)
    return [("plant_stone", stone, "stone_mid"), ("plant_cope", cope, "stone_white"),
            ("plant_soil", soil, "soil")]


def m_palm_box():
    pot = MD().box(-70, 70, -70, 70, 0, 56, 1.5)
    cop = MD()
    cop.box(-73, 73, -73, -64, 56, 60, 0.6)
    cop.box(-73, 73, 64, 73, 56, 60, 0.6)
    cop.box(-73, -64, -64, 64, 56, 60, 0.6)
    cop.box(64, 73, -64, 64, 56, 60, 0.6)
    soil = MD().box(-62, 62, -62, 62, 50, 55.5, 0.4)
    return [("palmbox_pot", pot, "stone_mid"), ("palmbox_cop", cop, "stone_white"),
            ("palmbox_soil", soil, "soil")]


def m_festoon_pole():
    pole = MD().cyl(0.0, 0.0, 0, 312, 4.0, 12)
    collar = MD().cyl(0.0, 0.0, 290, 300, 6.0, 12)
    knob = MD().lathe(0.0, 0.0, [(312.0, 5.0), (318.0, 4.0), (322.0, 0.0)], 10, top=False)
    return [("fest_pole", pole, "black"), ("fest_collar", collar, "steel"), ("fest_knob", knob, "steel")]


def m_bulb():
    bulb = MD().lathe(0.0, 0.0, [(0.0, 1.2), (3.0, 4.4), (7.0, 4.8), (11.0, 2.6), (13.0, 1.2)], 10, top=False)
    return [("bulb", bulb, "bulb")]


def m_bench(ln=200.0):
    top = MD().box(-20, 20, -ln / 2, ln / 2, 42, 49, 1.5)
    legs = MD()
    for sy in (-1.0, 1.0):
        legs.box(-16, 16, sy * (ln / 2 - 22) - 7, sy * (ln / 2 - 22) + 7, 0, 42, 1.0)
    return [("bench_top", top, "stone_white"), ("bench_leg", legs, "black")]


def m_bollard():
    base = MD().lathe(0.0, 0.0, [(0.0, 16.0), (5.0, 16.0), (8.0, 11.0)], 16, top=True)
    post = MD().cyl(0.0, 0.0, 8, 78, 7.5, 16)
    band = MD().cyl(0.0, 0.0, 62, 78, 8.2, 16, top=False)
    cap = MD().cyl(0.0, 0.0, 78, 84, 9.0, 16)
    return [("bol_base", base, "black"), ("bol_post", post, "black"),
            ("bol_band", band, "glow"), ("bol_cap", cap, "black")]


def m_tiki():
    base = MD().lathe(0.0, 0.0, [(0.0, 13.0), (4.0, 13.0), (6.0, 9.0)], 16, top=True)
    shaft = MD().cyl(0.0, 0.0, 6.0, 150.0, 2.6, 10, top=False)
    band = MD().cyl(0.0, 0.0, 120.0, 127.0, 3.3, 12, top=False)
    cup = MD().lathe(0.0, 0.0, [(157.0, 5.0), (161.0, 7.0), (165.0, 7.0), (168.0, 5.0)], 14, top=False)
    flame = MD().lathe(0.0, 0.0, [(168.0, 9.0), (182.0, 5.0), (196.0, 1.0)], 10, top=False)
    return [("tiki_base", base, "black"), ("tiki_shaft", shaft, "fabric"),
            ("tiki_band", band, "steel"), ("tiki_cup", cup, "steel"), ("tiki_flame", flame, "flame")]


def m_palm_fallback():
    """Built palm for machines without SM_ext_palm: a ringed leaning trunk of round segments,
    nine frond cards and a coconut cluster. About 640 cm tall."""
    rng = random.Random(1084)
    trunk = MD()
    x, y, z = 0.0, 0.0, 0.0
    lean = rng.uniform(0.0, 360.0)
    for k in range(7):
        r = 20.0 - k * 1.6
        sh = 78.0
        trunk.cyl(x, y, z - 2.0, z + sh, r, 12)
        dx, dy = rel(0.0, 0.0, lean, math.sin(math.radians(5.0)) * sh, 0.0)
        x, y, z = x + dx, y + dy, z + sh
    fronds = MD()
    top = (x, y, z + 40.0)
    for k in range(9):
        a = math.radians(k * 40.0 + rng.uniform(-8.0, 8.0))
        ln = rng.uniform(230.0, 300.0)
        tip = (top[0] + ln * math.cos(a), top[1] + ln * math.sin(a), top[2] + rng.uniform(-90.0, -20.0))
        fronds.leaf(top, tip, 64.0)
    nuts = MD().lathe(top[0], top[1], [(top[2] - 26.0, 12.0), (top[2] - 8.0, 16.0), (top[2] + 6.0, 10.0)], 12,
                      top=False)
    return [("palmfb_trunk", trunk, "bark"), ("palmfb_frond", fronds, "leaf"), ("palmfb_nuts", nuts, "bark")]


def m_sign_panel(ln=620.0):
    """Bar name panel along local x, facing +y: dark panel, a lit face strip and two posts
    down to the back-bar crown (placed 214 above the deck)."""
    panel = MD().box(-ln / 2, ln / 2, -3, 3, 0, 64, 1.2)
    face = MD().box(-ln / 2 + 8, ln / 2 - 8, 3, 5, 10, 54, 0.3)
    posts = MD()
    for sx in (-ln / 2 + 40.0, ln / 2 - 40.0):
        posts.box(sx - 4, sx + 4, -3, 3, -40, 0, 0.6)
    return [("sign_panel", panel, "black"), ("sign_face", face, "glow"), ("sign_post", posts, "black")]


PARTS = {}
UNIT_BOX = [None]


def build_pieces():
    specs = {
        "lounger": m_lounger(), "side_table": m_side_table(), "umbrella": m_umbrella(),
        "cabana": m_cabana(), "bar700": m_bar_counter(700.0), "backbar660": m_back_bar(660.0),
        "stool": m_stool(), "planter": m_planter_long(), "palm_box": m_palm_box(),
        "festoon_pole": m_festoon_pole(), "bulb": m_bulb(), "bench": m_bench(),
        "bollard": m_bollard(), "tiki": m_tiki(), "palm_fb": m_palm_fallback(),
        "signpanel": m_sign_panel(),
    }
    bottle_md = m_bottle()[0][1]
    specs["bottle"] = [("bottle", bottle_md, None)]
    for piece, parts in specs.items():
        PARTS[piece] = []
        for key, md, mk in parts:
            PARTS[piece].append((key, mesh_of(key, md), mk))
    UNIT_BOX[0] = mesh_of("unit_box", MD().box(-50, 50, -50, 50, -50, 50, 0.0))
    log("meshes: " + ", ".join(sorted(MESHES)))


# ------------------------------------------------------------------ ground, sites, plinths
def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def half_extents(w, d, yaw):
    r = math.radians(yaw)
    return (abs(math.cos(r)) * w + abs(math.sin(r)) * d) / 2.0, (abs(math.sin(r)) * w + abs(math.cos(r)) * d) / 2.0


def sample_ground(clear, cx, cy, w, d, yaw=0.0, n=4):
    """(lowest, highest) ground over an n x n grid across a w x d rectangle, or None if any sample has no ground."""
    zs = []
    for i in range(n):
        for j in range(n):
            x, y = rel(cx, cy, yaw, (i / (n - 1.0) - 0.5) * w, (j / (n - 1.0) - 0.5) * d)
            z = clear.ground(x, y)
            if z is None:
                return None
            zs.append(z)
    return min(zs), max(zs)


def find_site(clear, spots, w, d, h, what, slope, max_tries):
    """The first spot (cx, cy, yaw, block) where a w x d footprint (turned yaw) and its plinth
    rim stand on ground that varies by no more than slope and nothing is in the way up to h
    above the base. None (logged) if none of the first max_tries spots fits."""
    reasons = {}
    tries = 0
    for (cx, cy, yaw, block) in spots:
        if tries >= max_tries:
            break
        tries += 1
        gs = sample_ground(clear, cx, cy, w + 2 * RIM, d + 2 * RIM, yaw)
        if gs is None:
            why = "no ground"
        elif gs[1] - gs[0] > slope:
            why = f"ground varies more than {slope:.0f} cm"
        else:
            mn, mx = gs
            base = mx + Z_STEP
            x0, x1, y0, y1 = rect_bounds(cx, cy, w + 2 * RIM, d + 2 * RIM, yaw)
            why = clear.blocked_by(x0, x1, y0, y1, mn - PLINTH_BELOW, base + h)
            if why is None:
                return {"cx": cx, "cy": cy, "mn": mn, "mx": mx, "base": base, "w": w, "d": d, "h": h,
                        "yaw": yaw, "block": block}
            why = f"blocked by {why}"
        reasons[why] = reasons.get(why, 0) + 1
    detail = "; ".join(f"{k} ({v} spots)" for k, v in sorted(reasons.items())) or "no spot"
    log(f"skip {what}: tried {tries} spots: {detail}")
    return None


def claim_site(clear, s, margin=0.0):
    x0, x1, y0, y1 = rect_bounds(s["cx"], s["cy"], s["w"] + 2 * (RIM + margin), s["d"] + 2 * (RIM + margin), s["yaw"])
    clear.claim(x0, x1, y0, y1, s["mn"] - PLINTH_BELOW, s["base"] + s["h"])


# ------------------------------------------------------------------ beach layout
# Local coords, deck top = venue z 0. Lagoon: x0..x1 (west..east), y0..y1 (south..north).
# The white sand slopes from the east deck (beach_x1) down westward into the lagoon; the
# gentle wave edge is the foam lines at the waterline on that slope.
def layout(w, d):
    lw = w * 0.46
    ld = d * 0.52
    x0 = -w / 2.0 + w * 0.13
    x1 = x0 + lw
    y0 = -d / 2.0 + d * 0.24
    y1 = y0 + ld
    beach_x1 = x1 + w * 0.18
    return {"x0": x0, "x1": x1, "y0": y0, "y1": y1, "beach_x1": beach_x1,
            "pcx": (x0 + x1) / 2.0, "pcy": (y0 + y1) / 2.0}


def sand_zt(L, x):
    """Sand slope top line: -55 at the lagoon's east edge rising to +6 at the beach back."""
    t = (x - L["x1"]) / max(1.0, L["beach_x1"] - L["x1"])
    return -55.0 + t * 61.0


def waterline_x(L):
    """x where the sand top meets the water surface (the sand is 1 cm into it)."""
    t = (WATER_TOP + 1.0 + 55.0) / 61.0
    return L["x1"] + t * (L["beach_x1"] - L["x1"])


def shaft_rect(L):
    """The open hole in the paver deck: lagoon walls plus the sand beach to its back curb."""
    return (L["x0"] - WALL_T, L["beach_x1"] + 45.0, L["y0"] - WALL_T, L["y1"] + WALL_T)


def m_deck(w, d, L):
    """Paver deck w x d with open joints, cells over the basin shaft skipped, and a dark
    border course 1 cm proud at the edge. Paver tops at z 0 (the venue deck level)."""
    hx0, hx1, hy0, hy1 = shaft_rect(L)
    pave = MD()
    nx = max(1, int(round(w / 110.0)))
    ny = max(1, int(round(d / 110.0)))
    pw, pd = w / nx, d / ny
    for i in range(nx):
        for j in range(ny):
            cx0, cy0 = -w / 2 + i * pw, -d / 2 + j * pd
            cx1, cy1 = cx0 + pw, cy0 + pd
            if cx0 < hx1 and cx1 > hx0 and cy0 < hy1 and cy1 > hy0:
                continue
            pave.box(cx0 + 1, cx1 - 1, cy0 + 1, cy1 - 1, -12.0, 0.0, 0.4)
    bord = MD()
    bw = 22.0
    bord.box(-w / 2, w / 2, -d / 2, -d / 2 + bw, -12.0, 1.0, 0.5)
    bord.box(-w / 2, w / 2, d / 2 - bw, d / 2, -12.0, 1.0, 0.5)
    bord.box(-w / 2, -w / 2 + bw, -d / 2 + bw, d / 2 - bw, -12.0, 1.0, 0.5)
    bord.box(w / 2 - bw, w / 2, -d / 2 + bw, d / 2 - bw, -12.0, 1.0, 0.5)
    tag = f"{int(w)}x{int(d)}"
    return [(f"deck_pave{tag}", pave, "stone"), (f"deck_bord{tag}", bord, "stone_dark")]


def m_lagoon(w, d, L):
    """The shallow lagoon basin: tiled floor, walls on three sides, coping sunk into the wall
    tops, entry steps through a gap in the west wall, a grab ladder, an underwater bench and
    the beach side curbs plus back curb. The east side stays open: the sand wedge runs in there."""
    x0, x1, y0, y1 = L["x0"], L["x1"], L["y0"], L["y1"]
    tag = f"{int(w)}x{int(d)}"
    floor = MD().box(x0 - WALL_T - 20.0, L["beach_x1"] + 60.0, y0 - WALL_T - 20.0, y1 + WALL_T + 20.0,
                     POOL_FLOOR - 20.0, POOL_FLOOR, 0.5)
    walls = MD()
    walls.box(x0 - WALL_T, x1 + WALL_T, y0 - WALL_T, y0, POOL_FLOOR, WALL_TOP, 1.0)          # south
    walls.box(x0 - WALL_T, x1 + WALL_T, y1, y1 + WALL_T, POOL_FLOOR, WALL_TOP, 1.0)          # north
    g0, g1 = L["pcy"] - 170.0, L["pcy"] + 170.0                                              # west entry gap
    walls.box(x0 - WALL_T, x0, y0, g0, POOL_FLOOR, WALL_TOP, 1.0)
    walls.box(x0 - WALL_T, x0, g1, y1, POOL_FLOOR, WALL_TOP, 1.0)
    coping = MD()
    coping.box(x0 - WALL_T - 8.0, x1 + WALL_T + 8.0, y0 - WALL_T - 8.0, y0 + 8.0, WALL_TOP - 4.0, WALL_TOP + 6.0, 1.2)
    coping.box(x0 - WALL_T - 8.0, x1 + WALL_T + 8.0, y1 - 8.0, y1 + WALL_T + 8.0, WALL_TOP - 4.0, WALL_TOP + 6.0, 1.2)
    coping.box(x0 - WALL_T - 8.0, x0 + 8.0, y0 + 8.0, g0 - 16.0, WALL_TOP - 4.0, WALL_TOP + 6.0, 1.2)
    coping.box(x0 - WALL_T - 8.0, x0 + 8.0, g1 + 16.0, y1 - 8.0, WALL_TOP - 4.0, WALL_TOP + 6.0, 1.2)
    steps = MD()
    for k, top in enumerate((-4.0, -24.0, -44.0, -64.0)):
        steps.box(x0 + 40.0 * k, x0 + 40.0 * (k + 1), g0, g1, POOL_FLOOR, top, 0.8)
    bench = MD().box(x0 + 150.0, x1 - 60.0, y0, y0 + 46.0, POOL_FLOOR, -52.0, 1.2)   # underwater bench, south side
    ladder = MD()
    for sy in (-1.0, 1.0):
        ly = L["pcy"] + sy * 190.0
        ladder.bar((x0 - 16.0, ly, -40.0), (x0 - 16.0, ly, 86.0), 3.2)
        ladder.bar((x0 - 16.0, ly, 86.0), (x0 + 2.0, ly, 86.0), 3.2)
        ladder.bar((x0 + 2.0, ly, 86.0), (x0 + 2.0, ly, 40.0), 3.2)
    for rz in (-20.0, 10.0, 40.0):
        ladder.bar((x0 - 16.0, L["pcy"] - 190.0, rz), (x0 - 16.0, L["pcy"] + 190.0, rz), 2.6)
    curbs = MD()
    curbs.box(x1, L["beach_x1"] + 45.0, y0 - 24.0, y0 + 8.0, WALL_TOP - 4.0, 14.0, 1.0)     # sand side curbs
    curbs.box(x1, L["beach_x1"] + 45.0, y1 - 8.0, y1 + 24.0, WALL_TOP - 4.0, 14.0, 1.0)
    curbs.box(L["beach_x1"] + 17.5, L["beach_x1"] + 62.5, y0 - 24.0, y1 + 24.0, -10.0, 42.0, 1.0)  # back curb
    water = MD().box(x0 + 2.0, waterline_x(L) + 40.0, y0 + 2.0, y1 - 2.0, POOL_FLOOR + 2.0, WATER_TOP, 0.3)
    return [(f"lag_floor{tag}", floor, "tile"), (f"lag_wall{tag}", walls, "tile"),
            (f"lag_cope{tag}", coping, "stone_white"), (f"lag_step{tag}", steps, "stone_white"),
            (f"lag_bench{tag}", bench, "tile"), (f"lag_ladder{tag}", ladder, "steel"),
            (f"lag_curb{tag}", curbs, "stone_white"), (f"lag_water{tag}", water, "water")]


def m_sand_wedge(w, d, L):
    """The white sand beach: one continuous wedge from the east deck down under the water."""
    bot = POOL_FLOOR - 12.0
    run = L["beach_x1"] - L["x1"]
    prof = [(L["x0"] + 150.0, bot), (L["x1"], bot), (L["x1"], sand_zt(L, L["x1"]))]
    n = 6
    for k in range(1, n + 1):
        xx = L["x1"] + run * k / n
        prof.append((xx, sand_zt(L, xx)))
    prof.append((L["beach_x1"], bot))
    md = md_loft_y(prof, L["y0"] + 2.0, L["y1"] - 2.0)
    tag = f"{int(w)}x{int(d)}"
    return [(f"sand_wedge{tag}", md, "sand")]


# ------------------------------------------------------------------ venue
class Venue:
    """One podium beach: a local rect (w along x, d along y) at (cx, cy, base) turned by yaw
    (0/90/180/270 only, so the world box stays axis-aligned for the clearance check). Deck top
    is base; furniture stands on the paver tops (z 0 on the deck, +1 on the border course)."""

    def __init__(self, b, cx, cy, base, yaw, tag):
        self.b, self.cx, self.cy, self.z, self.yaw, self.tag = b, cx, cy, base, yaw, tag

    def W(self, lx, ly):
        return rel(self.cx, self.cy, self.yaw, lx, ly)

    def put(self, piece, lx, ly, dyaw=0.0, zoff=0.0, s=1.0):
        wx, wy = self.W(lx, ly)
        for key, sm, mk in PARTS[piece]:
            mat = MAT[mk] if mk else None
            self.b.mesh(key, sm, mat, wx, wy, self.z + zoff, self.yaw + dyaw, sx=s,
                        no_shadow=(mk in NO_SHADOW_MATS if mk else False))
        bump(piece)

    def unit(self, matkey, lx, ly, zc, sx, sy, sz, dyaw=0.0, pitch=0.0, roll=0.0):
        """One scaled instance of the 100 cm unit box (plinth strips, foam, the wet band, steps)."""
        wx, wy = self.W(lx, ly)
        self.b.mesh("unit_box", UNIT_BOX[0], MAT[matkey], wx, wy, self.z + zc, self.yaw + dyaw,
                    pitch=pitch, roll=roll, sx=sx / 100.0, sy=sy / 100.0, sz=sz / 100.0,
                    no_shadow=(matkey in NO_SHADOW_MATS))

    def shrub(self, lx, ly, s, zoff=54.0):
        wx, wy = self.W(lx, ly)
        if "shrub" in REAL:
            self.b.mesh("shrub", REAL["shrub"], None, wx, wy, self.z + zoff, (lx * 3 + ly * 7) % 360, sx=s)
            bump("shrub")
        else:
            self.unit("leaf", lx, ly, zoff + 26.0 * s, 52.0 * s, 52.0 * s, 52.0 * s)
            bump("shrub")

    def palm(self, lx, ly, zoff, h, rng):
        wx, wy = self.W(lx, ly)
        yaw = rng.uniform(0.0, 360.0)
        if "palm" in REAL:
            s = h / PALM_H[0]
            self.b.mesh("palm", REAL["palm"], None, wx, wy, self.z + zoff, yaw, sx=s)
            self.unit("glow", lx, ly, zoff + 10.0, 34.0, 34.0, 10.0)
        else:
            self.put("palm_fb", lx, ly, dyaw=yaw, zoff=zoff, s=h / 640.0)
            self.unit("glow", lx, ly, zoff + 10.0, 34.0, 34.0, 10.0)
        bump("palms")

    def text(self, label, text, lx, ly, lz, dyaw, size, rgb=(255, 214, 160)):
        wx, wy = self.W(lx, ly)
        self.b.texts.append((f"{self.tag}_{label}", text, wx, wy, self.z + lz, self.yaw + dyaw, size, rgb))

    def light(self, label, lx, ly, lz, intensity, radius, rgb=(255, 205, 150)):
        wx, wy = self.W(lx, ly)
        self.b.lights.append((f"{self.tag}_{label}", wx, wy, self.z + lz, intensity, radius, rgb))

    def wire(self, runs, idx):
        """Festoon wires between venue-local points (lx, ly, lz rel. the deck): sagging bars in
        one mesh (placed at the venue origin with the venue yaw) plus a bulb at each point."""
        wires = MD()
        bulb_pts = []
        for p0, p1 in runs:
            steps = max(4, int(math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / 60.0))
            prev = p0
            for i in range(1, steps + 1):
                t = i / float(steps)
                p = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
                     p0[2] + (p1[2] - p0[2]) * t - 55.0 * 4.0 * t * (1.0 - t))
                wires.bar(prev, p, 1.1)
                if i < steps:
                    bulb_pts.append(p)
                prev = p
        key = f"wire{idx}_{len(runs)}"
        sm = MCACHE.get(key)
        if sm is None:
            sm = mesh_of(key, wires)
            MCACHE[key] = sm
        self.b.mesh(key, sm, MAT["black"], self.cx, self.cy, self.z, self.yaw)
        bump("festoon wires", len(runs))
        for (lx, ly, lz) in bulb_pts:
            self.put("bulb", lx, ly, zoff=lz - 12.0)
        return len(bulb_pts)


def place_size_meshes(b, v, piece_parts, zoff=0.0):
    for key, sm, mk in piece_parts:
        b.mesh(key, sm, MAT[mk], v.cx, v.cy, v.z + zoff, v.yaw, no_shadow=(mk in NO_SHADOW_MATS))
        bump(key)


def build_beach(b, clear, s, rng, name, bar_name, idx):
    """Everything in one podium beach (local coords, deck top = venue z)."""
    v = Venue(b, s["cx"], s["cy"], s["base"], s["yaw"], f"b{idx}")
    w, d = s["w"], s["d"]
    L = layout(w, d)
    s["pcx"] = L["pcx"]
    deck_parts = [(k, mesh_of(k, md), mk) for k, md, mk in m_deck(w, d, L)]
    lag_parts = [(k, mesh_of(k, md), mk) for k, md, mk in m_lagoon(w, d, L)]
    sand_parts = [(k, mesh_of(k, md), mk) for k, md, mk in m_sand_wedge(w, d, L)]
    place_size_meshes(b, v, deck_parts)
    place_size_meshes(b, v, lag_parts)
    place_size_meshes(b, v, sand_parts)
    bump("podium beaches")
    bump("lagoon pools")
    bump("beach wedges")

    # podium plinth: stone strips round the open shaft, from under the ground to just under the pavers
    zb = (s["mn"] - PLINTH_BELOW) - s["base"]          # local z of the plinth bottom (negative)
    zt = -12.0
    hx0, hx1, hy0, hy1 = shaft_rect(L)
    ow, od = w + 2 * RIM, d + 2 * RIM
    hh = zt - zb
    zc = (zb + zt) / 2.0
    for (cx0, cx1, cy0, cy1) in ((-ow / 2, ow / 2, -od / 2, hy0), (-ow / 2, ow / 2, hy1, od / 2),
                                (-ow / 2, hx0, hy0, hy1), (hx1, ow / 2, hy0, hy1)):
        if cx1 - cx0 > 1 and cy1 - cy0 > 1 and hh > 1:
            v.unit("stone_mid", (cx0 + cx1) / 2.0, (cy0 + cy1) / 2.0, zc, cx1 - cx0, cy1 - cy0, hh)
    bump("plinth strips")

    # wet band hugging the slope just above the waterline, and the gentle wave edge: foam lines
    wl = waterline_x(L)
    x_lo = wl + 80.0
    x_hi = min(wl + 460.0, L["beach_x1"] - 80.0)
    if x_hi - x_lo > 60.0:
        z_hi, z_lo = sand_zt(L, x_hi), sand_zt(L, x_lo)
        v.unit("sand_wet", (x_lo + x_hi) / 2.0, L["pcy"], (z_hi + z_lo) / 2.0 + 1.2,
               math.hypot(x_hi - x_lo, z_hi - z_lo) + 8.0, (L["y1"] - L["y0"]) - 140.0, 2.0,
               pitch=math.degrees(math.atan2(z_hi - z_lo, x_hi - x_lo)))
        bump("wet bands")
    for i in range(5):
        fx = wl - 30.0 + rng.uniform(-24.0, 24.0)
        fy = L["y0"] + 260.0 + ((L["y1"] - L["y0"]) - 520.0) * i / 4.0 + rng.uniform(-26.0, 26.0)
        v.unit("foam", fx, fy, WATER_TOP + 0.5, 230.0, 24.0, 4.0, dyaw=rng.uniform(-8.0, 8.0))
    for i in range(4):
        fx = wl - 340.0 + rng.uniform(-20.0, 20.0)
        fy = L["y0"] + 420.0 + ((L["y1"] - L["y0"]) - 840.0) * i / 3.0 + rng.uniform(-22.0, 22.0)
        v.unit("foam", fx, fy, WATER_TOP + 0.5, 180.0, 18.0, 4.0, dyaw=rng.uniform(-8.0, 8.0))
    bump("wave foam strips", 9)

    # pool bar on the south deck, front (+y) facing the lagoon
    bar_y = L["y0"] - 360.0
    back_y = L["y0"] - 640.0
    v.put("bar700", L["pcx"], bar_y)
    v.put("backbar660", L["pcx"], back_y)
    v.put("signpanel", L["pcx"], back_y, zoff=214.0)
    v.text("bar_name", bar_name, L["pcx"], back_y + 10.0, 248.0, 90.0, 34.0)
    for k, dx in enumerate((-180.0, 0.0, 180.0)):
        v.put("stool", L["pcx"] + dx, bar_y + 175.0, dyaw=-90.0)
    v.light("bar", L["pcx"], bar_y + 120.0, 260.0, 420.0, 1100.0, (255, 200, 140))
    bottle_sm = PARTS["bottle"][0][1]
    bkeys = ("bottle_green", "bottle_amber", "bottle_clear")
    for sz in (62.0, 112.0, 162.0):
        for k in range(9):
            bx = L["pcx"] - 260.0 + k * 65.0 + rng.uniform(-6.0, 6.0)
            wx, wy = v.W(bx, back_y + 4.0)
            mk = bkeys[(k + int(sz)) % 3]
            b.mesh("bottle", bottle_sm, MAT[mk], wx, wy, v.z + sz, v.yaw + rng.uniform(0.0, 360.0),
                   sx=rng.uniform(0.9, 1.1), no_shadow=True)
            bump("bottles")
    # festoon poles and wires over the bar court
    court_s = max(back_y - 260.0, -d / 2.0 + 170.0)
    court_n = L["y0"] - 110.0
    pole_tops = []
    for px, py in ((L["pcx"] - 760.0, court_s), (L["pcx"] - 760.0, court_n),
                   (L["pcx"] + 760.0, court_s), (L["pcx"] + 760.0, court_n)):
        v.put("festoon_pole", px, py)
        pole_tops.append((px, py, 306.0))
    v.wire([pole_tops[0:2], pole_tops[2:4], pole_tops[0:3:2], pole_tops[1:4:2]], idx * 2)

    # cabana row along the east deck, open fronts facing the lagoon (-x)
    cab_x = L["beach_x1"] + 430.0
    n_cab = 4 if d >= 3600.0 else 3
    for i in range(n_cab):
        cyv = (L["y1"] - 220.0) - i * ((L["y1"] - 220.0) - (L["y0"] + 220.0)) / max(1, n_cab - 1)
        v.put("cabana", cab_x, cyv)
        if i in (0, n_cab - 1):
            v.light(f"cabana{i}", cab_x - 300.0, cyv, 240.0, 200.0, 800.0)

    # loungers on the sand top facing the water (feet -x), umbrellas behind them
    sand_x = L["beach_x1"] - 170.0
    sand_z = sand_zt(L, sand_x)
    for i in range(4):
        ly = L["y0"] + 450.0 + ((L["y1"] - L["y0"]) - 900.0) * i / 3.0
        v.put("lounger", sand_x, ly, dyaw=180.0, zoff=sand_z - 2.0)
        if i < 3:
            v.put("side_table", sand_x, ly + 225.0, zoff=sand_z - 2.0)
        if i % 2 == 0:
            ux = min(sand_x + 260.0, L["beach_x1"] + 60.0)
            v.put("umbrella", ux, ly, zoff=sand_zt(L, ux) - 1.0)
    # loungers on the north deck facing the lagoon (feet -y)
    for i, lx in enumerate((L["x0"] + 450.0, L["x0"] + 1250.0, L["x1"] - 700.0)):
        ly = L["y1"] + 330.0
        if ly < d / 2.0 - 240.0:
            v.put("lounger", lx, ly, dyaw=-90.0)
            if i % 2 == 0:
                v.put("umbrella", lx, min(ly + 240.0, d / 2.0 - 200.0))

    # palms: planter boxes at the deck corners, two in the sand flanking the slope, two flanking the bar
    for (px, py) in ((-w / 2.0 + 300.0, -d / 2.0 + 300.0), (w / 2.0 - 300.0, -d / 2.0 + 300.0),
                     (-w / 2.0 + 300.0, d / 2.0 - 300.0), (w / 2.0 - 300.0, d / 2.0 - 300.0)):
        v.put("palm_box", px, py)
        v.palm(px, py, 55.0, rng.uniform(620.0, 820.0), rng)
    sxp = L["beach_x1"] - 280.0
    for py in (L["y0"] + 280.0, L["y1"] - 280.0):
        v.palm(sxp, py, sand_zt(L, sxp) - 3.0, rng.uniform(600.0, 780.0), rng)
    for px in (L["pcx"] - 980.0, L["pcx"] + 980.0):
        if abs(px) < w / 2.0 - 200.0:
            v.put("palm_box", px, back_y)
            v.palm(px, back_y, 55.0, rng.uniform(600.0, 800.0), rng)

    # planters: west deck strip (turned along y) and the north deck edge
    for ly in (L["pcy"] - 500.0, L["pcy"], L["pcy"] + 500.0):
        if ly + 140.0 < L["y1"] + 200.0 and ly - 140.0 > L["y0"] - 200.0:
            v.put("planter", -w / 2.0 + 220.0, ly, dyaw=90.0)
            for off in (-80.0, 0.0, 80.0):
                v.shrub(-w / 2.0 + 220.0, ly + off, 0.55)
    for lx in (L["x0"] + 350.0, L["pcx"], L["x1"] - 350.0):
        v.put("planter", lx, d / 2.0 - 300.0)
        for off in (-80.0, 0.0, 80.0):
            v.shrub(lx + off, d / 2.0 - 300.0, 0.55)

    # tiki torches along the beach top and flanking the bar court, bollards and benches
    for i, ty in enumerate((L["y0"] + 300.0, L["pcy"] - 600.0, L["pcy"] + 600.0, L["y1"] - 300.0)):
        v.put("tiki", L["beach_x1"] + 110.0, ty)
        if i == 1:
            v.light("tiki", L["beach_x1"] + 110.0, ty, 220.0, 170.0, 620.0, (255, 172, 96))
    for px, py in ((L["pcx"] - 760.0, court_s), (L["pcx"] + 760.0, court_s)):
        v.put("tiki", px, py - 90.0)
    for bx in (L["pcx"] - 420.0, L["pcx"], L["pcx"] + 420.0):
        v.put("bollard", bx, d / 2.0 - 170.0)
    for ly in (L["pcy"] - 850.0, L["pcy"] + 850.0):
        if L["y0"] - 200.0 < ly < L["y1"] + 200.0:
            v.put("bench", -w / 2.0 + 260.0, ly)

    # festoon run over the north deck loungers
    np0 = (L["x0"] + 200.0, L["y1"] + 520.0, 306.0)
    np1 = (L["x1"] - 200.0, L["y1"] + 520.0, 306.0)
    if np0[1] < d / 2.0 - 150.0:
        for (px, py, _pz) in (np0, np1):
            v.put("festoon_pole", px, py)
        v.wire([(np0, np1)], idx * 2 + 1)

    # lit entry sign on the north deck, readable from the walk (+y) and the deck (-y)
    ey = d / 2.0 - 320.0
    for sx in (L["pcx"] - 330.0, L["pcx"] + 330.0):
        v.unit("stone", sx, ey, 150.0, 60.0, 60.0, 300.0)
        v.unit("stone_white", sx, ey, 306.0, 72.0, 72.0, 12.0)
    v.unit("black", L["pcx"], ey, 250.0, 600.0, 30.0, 80.0)
    v.unit("stone_white", L["pcx"], ey, 295.0, 740.0, 44.0, 10.0)
    v.text("entry_sign", name, L["pcx"], ey + 20.0, 250.0, 90.0, 52.0, (255, 236, 200))
    v.text("entry_sign_b", name, L["pcx"], ey - 20.0, 250.0, -90.0, 52.0, (255, 236, 200))
    v.light("sign", L["pcx"], ey, 260.0, 300.0, 850.0)

    # warm wash over the lagoon and a cool wash over the water
    v.light("lagoon", L["pcx"], L["pcy"], 330.0, 380.0, 1400.0, (190, 225, 255))
    v.light("beach", L["pcx"], L["y1"] + 200.0, 300.0, 260.0, 1100.0)

    steps_down(v, clear, s, f"podium beach '{name}' steps")


def steps_down(v, clear, s, what):
    """Stone steps from the deck's north edge (at the entry walk) down to the traced ground
    when the deck stands more than 25 cm proud there."""
    entry_x = s["pcx"]
    edge = s["d"] / 2.0 + RIM
    foot = edge + 120.0
    gz = None
    for _ in range(6):                        # foot of the flight <-> its length, until they agree
        x, y = v.W(entry_x, foot)
        g = clear.ground(x, y)
        if g is None:
            log(f"  steps at {what}: no ground outside the deck, none built")
            return 0
        gz = g if gz is None else min(g, gz)
        drop = s["base"] - gz
        if drop < 25.0:
            return 0
        n = int(math.ceil(drop / 17.0))
        run = 34.0 * (n - 1)
        new_foot = edge + run + 34.0
        if abs(new_foot - foot) < 1.0:
            break
        foot = new_foot
    drop = s["base"] - gz
    if drop < 25.0:
        return 0
    n = int(math.ceil(drop / 17.0))
    if n > 24:
        log(f"  steps at {what}: ground falls {drop:.0f} cm in front, more than 24 risers; not joined, skipped")
        SKIPPED.append(what)
        return 0
    rise = drop / n
    run = 34.0 * (n - 1)
    if run < 34.0:
        return 0
    zlo = gz
    for k in range(5):
        x, y = v.W(entry_x, edge + run * k / 4.0)
        g = clear.ground(x, y)
        if g is not None:
            zlo = min(zlo, g)
    cxw, cyw = v.W(entry_x, edge + run / 2.0 + 2.0)
    x0, x1, y0, y1 = rect_bounds(cxw, cyw, 940.0, run + 76.0, v.yaw)
    if not clear.is_clear(x0, x1, y0, y1, zlo - 30.0, s["base"], margin=0.0, what=what):
        return 0
    for k in range(n - 1):
        ly = edge + 17.0 + 34.0 * k
        top_world = s["base"] - rise * (k + 1)
        zc_local = ((top_world + (zlo - 30.0)) / 2.0) - s["base"]
        v.unit("stone", entry_x, ly, zc_local, 900.0, 34.0, top_world - (zlo - 30.0))
    for sgn in (-1.0, 1.0):
        v.unit("stone_mid", entry_x + sgn * 470.0, edge + run / 2.0,
               (((s["base"] + 8.0) + (zlo - 30.0)) / 2.0) - s["base"], 40.0, run, (s["base"] + 8.0) - (zlo - 30.0))
    clear.claim(x0, x1, y0, y1, zlo - 30.0, s["base"])
    bump("step flights down from podium")
    log(f"  steps at {what}: {n} risers of {rise:.0f} cm down {drop:.0f} cm to the ground")
    return n


# ------------------------------------------------------------------ spot search
def gen_spots(blocks, w, d, kind):
    """Candidate centres (cx, cy, yaw, block) inside each block for a w x d footprint, on a
    6 m lattice, keeping the footprint and its plinth rim at least INSET inside the block
    line. Sorted nearest an existing amenity pool deck first (buckets of 30 m), then most
    interior, with a seeded shuffle breaking ties, so a re-run picks the same spots."""
    rng = random.Random(OP.seed("par_podium_beaches_v2-" + kind))
    spots = []
    step = 600.0
    for block in blocks:
        x0, x1, y0, y1 = OP.block(block)
        reach = max(w, d) / 2.0 + RIM + INSET
        cx = x0 + reach
        while cx <= x1 - reach:
            cy = y0 + reach
            while cy <= y1 - reach:
                edges = ((x1 - cx, 0.0), (y1 - cy, 90.0), (cx - x0, 180.0), (cy - y0, 270.0))
                edge_dist, yaw = min(edges)
                hx, hy = half_extents(w + 2 * RIM, d + 2 * RIM, yaw)
                if cx - hx >= x0 + INSET and cx + hx <= x1 - INSET and cy - hy >= y0 + INSET and cy + hy <= y1 - INSET:
                    if POOL_PTS:
                        near = min(math.hypot(cx - px, cy - py) for (px, py) in POOL_PTS)
                    else:
                        near = 0.0
                    spots.append((cx, cy, yaw, block, edge_dist, rng.random(), near))
                cy += step
            cx += step
    spots.sort(key=lambda s: (int(s[6] // 3000.0), -int(s[4] // 1200.0), s[5]))
    return [(s[0], s[1], s[2], s[3]) for s in spots]


# ------------------------------------------------------------------ run
def build_place(batch, clear, blocks, names, kind, built_n, idx):
    """Find and build one podium beach in this district into batch (its own Batch first, merged
    on success). Sizes fall back in steps; every failed search is logged by find_site."""
    for (w, d) in SIZES:
        spots = gen_spots(blocks, w, d, kind)
        s = find_site(clear, spots, w, d, CHECK_H, f"podium beach {kind} {w / 100:.0f} x {d / 100:.0f} m", 300.0, 220)
        if s is None:
            continue
        local = Batch()
        rng = random.Random(OP.seed(f"par_podium_beaches_v2-{s['block']}-{s['cx']:.0f}-{s['cy']:.0f}"))
        nm = names.pop() if names else "THE PRIVATE BEACH"
        bar_nm = BAR_NAMES[built_n % len(BAR_NAMES)]
        try:
            build_beach(local, clear, s, rng, nm, bar_nm, idx)
            claim_site(clear, s)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED podium beach '{nm}' on {s['block']}: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"podium beach {kind} '{nm}' (error)")
            claim_site(clear, s)
            return False
        batch.merge(local)
        log(f"  podium beach '{nm}' + '{bar_nm}' on {s['block']} at ({s['cx']:.0f},{s['cy']:.0f}) "
            f"yaw {s['yaw']:.0f} ({w / 100:.0f} x {d / 100:.0f} m)")
        return True
    SKIPPED.append(f"podium beach {kind} (no clear spot)")
    return False


def run():
    build_materials()       # before anything is destroyed: a missing material stops the run with the old build intact
    load_real_meshes()      # likewise: a missing kit mesh only loses its upgrade (built fallback), never the build
    build_pieces()
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    clear = CC.Clearance(own_prefix=P, log=log)
    discover_amen_pools()
    batch = Batch()
    built_n = 0
    for idx, (kind, names) in enumerate(DISTRICTS):
        blocks = DP.theme_blocks(kind)
        log(f"district {kind}: blocks {', '.join(blocks)}")
        pool_names = list(names)
        random.Random(OP.seed("par_podium_beaches_v2-names-" + kind)).shuffle(pool_names)
        try:
            ok = build_place(batch, clear, blocks, pool_names, kind, built_n, idx)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED searching for a podium beach in {kind}: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"podium beach {kind} (search error)")
            ok = False
        if not ok:
            log(f"no podium beach built in {kind} this round (see skip lines above)")
        else:
            built_n += 1
    batch.flush()
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-2000:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(LOG) + "\n")
except Exception:  # noqa: BLE001
    pass
