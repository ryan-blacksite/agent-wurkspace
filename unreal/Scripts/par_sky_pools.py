"""par_sky_pools: glass-bottom sky pools spanning between two downtown towers (job 369 of the swarm).
Photoreal pass (job 424): same prefix pskx_, same folder City/Paradise/SkyPools, edits this script in place.

SWARM.md job 369, word for word:
"Glass-bottom sky pools spanning between two downtown towers, two or three of them, with sky decks, loungers
and a bar at each end"

SWARM.md job 424 (this pass), word for word:
"Photoreal pass on par_sky_pools.py (job 369) by a different AI family from its author, edits that script"

The pass rule that binds this job (SWARM.md, "Detail and props (94-111)"):
"These edit the named script in place (same prefix, same folder): real meshes instead of engine cubes, real
thickness and materials, lit glass, no browns, no people. Keep what it places where it places it unless something is
plainly wrong; log any move."

Where (SWARM.md, "Paradise hangouts (369-375, Dec 13): add-only"):
"369 goes on roofs found the way city_rooftops.py finds them, never on Ryan's tower."
Add-only: never build on Ryan's tower or inside another job's footprint; skip and log instead.

What it builds (prefix pskx_, folder City/Paradise/SkyPools, materials and meshes in /Game/City/Paradise/SkyPools):
- Finds flat downtown roofs the way city_rooftops.py / amen_downtown.py do: a 10 m lattice of downward complex
  traces, keeping points at least 60 m above the street whose eight neighbours are at the same height, on a
  building's own roof (towx_, hqk_, bldk_, entx_), clustered by (host actor, height). Ryan's tower is outside the
  scanned grid and is a protected area to Clearance anyway.
- Pairs up two roofs of different buildings within reach (bbox centres 25-140 m apart, roof heights within 25 m,
  the closer the better) and for each pair fits a sky deck on each roof: the deck (plus its stair, when it needs
  one) must lie inside the traced flat area, supported by the roof at one height, clear of everything on it.
  The span between the two decks must be open air (no tower in the way) and 15-55 m long. Everything is checked
  with city_clear.Clearance(own_prefix="pskx_") and claimed. Two or three pools, one per building pair.
- Each pool:
  * a suspended glass-bottom pool between the two decks: 7 m wide, 1.2 m of water over a clear glass floor on a
    steel spine truss, glass side and end walls, polished stone coping on steel edge beams, cross beams under the
    glass, a teal LED strip inside, warm uplights under the floor and a steel ladder at each end;
  * a sky deck at each end (13 x 14 m): large-format stone pavers with open joints on a dark sub-slab and metal
    fascia, a glass balustrade with a steel top rail (open where the pool arrives), a stone drinks counter with a
    fluted steel front, a lit back bar with bottles, three counter stools, three loungers with side tables, two
    parasols, planters with shrubs and a palm, warm point lights and an invented bar name;
  * the decks are level with the pool coping (2.15 m above the higher roof, so the whole glass trough and its
    truss clear the roof). The lower deck stands on a plinth: a low clad base with a glass band and a lit reveal
    and a stone stair, or, when the roofs are many metres apart, a glass "sky lobby" tower with mullions, floor
    bands, a lit seam and a lift door.
- Additions only. Destroys only its own pskx_ actors at the start (re-running is safe). Removes: nothing.
- Instanced: one actor per part across the whole city, so the counts in the log are pieces, not actors.

Dec 13 photoreal pass (job 424). What changed:
- No engine primitives left: every `b.box` engine cube (the pool glass, water, coping, edge beams and LED strips,
  the plinth, the sky lobby and the stairs) is now a real generated mesh with a real profile and thickness,
  extruded by transform (a coping is a 14 x 10 cm chamfered section, the glass a 3 cm sheet, a floor band a
  6 cm ring). The pools, decks and bars stay exactly where they were.
- Glass is lit and layered: the sky lobby is a 3 cm glass skin over a dark core, with a warm glow band under every
  floor band, a lit vertical seam and a lit door reveal, so the shaft reads as stacked lit floors; the pool keeps
  its teal LED line inside the walls and its warm uplights under the glass floor.
- The sky lobby's glass no longer ends in the same plane as the deck's underside (it stopped 6 cm short, so the
  two faces cannot flicker), and the plinth's lit reveal sits 9 cm below the deck underside.
- The stairs are a real staircase: equal risers from the deck down to the roof (the old treads ran at a fixed
  25 cm rise and the last step down to the roof was up to 43 cm high). Same place, same width.
- The loungers' backrests were tilted the wrong way (hinged 12 cm above the mattress and sloping down into it);
  they now hinge on the mattress and rise at the head, with the cushion on the raised back.
- The pool-side balustrade had no posts where it meets the pool; it has them now.
- The spine truss's last diagonal ran up to 80 cm past the pool end into thin air under the deck; it is cut at the
  end panel now.

Run in the live editor (PC session only):
    py "Scripts/par_sky_pools.py"
Log: par_sky_pools.txt next to this script.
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
import city_plan as CP  # noqa: E402
import city_clear as CC  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "pskx_"
FOLDER = "City/Paradise/SkyPools"
ASSETS = "/Game/City/Paradise/SkyPools"

PALM = "/Game/Exterior/Props/SM_ext_palm"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"

# ------------------------------------------------------------------ roof finding (city_rooftops.py's method)
STEP = 1000.0            # scan lattice (10 m)
ROOF_MIN = 6000.0        # a roof must be at least 60 m above the street: sky pools, not podium roofs
FLAT_TOL = 60.0          # neighbours count as the same roof within this
FLAT_R = 320.0           # neighbour sampling radius
FLAT_NEED = 6            # of the 8 neighbours
MARGIN = 100.0          # clearance margin round the pool span (it is above the roofs)
BUILDING_PREFIXES = ("towx_", "hqk_", "bldk_", "entx_")
ROOF_SURFACE = re.compile(r"_rooftop(_\d+)?$")   # hqk/bldk/entx roof slabs (a towx tower is one mesh per block)

# ------------------------------------------------------------------ the pools
MIN_SPAN = 2500.0        # bbox centres of the two roofs
MAX_SPAN = 14000.0
MAX_DZ = 2500.0          # roof height difference the plinth / sky lobby takes
MIN_POOL = 1500.0        # pool length between the deck edges
MAX_POOL = 5500.0
DECK_L = 1300.0          # along the pool axis (local x): the pool edge is at +650
DECK_W = 1400.0          # across (local y)
ATTACH = DECK_L / 2.0     # deck edge = pool end
POOL_W = 700.0
SLAB_BOT = -18.0         # underside of the deck slab, local to the deck top
RAIL_H = 110.0
MAX_POOLS = 3
MAX_LIGHTS = 12
MAX_PAIRS = 16
SEED = 36913
TREAD_RISE = 25.0
TREAD_RUN = 26.0
STAIR_HALF = 120.0       # stair width / 2
STAIR_Y = 300.0          # stair centre across the deck
LOBBY_H = 260.0         # plinth height above which it becomes a glazed sky lobby
POOL_LIFT = 215.0       # deck top above the higher roof: the whole pool trough and its truss clear the roof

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
MAT = {}
MAT_OK = {}
NO_SHADOW = ("glass", "poolglass", "water", "glow", "glow_teal", "bottle_green", "bottle_clear",
             "bottle_blue")


def _mat_asset(name):
    path = f"{ASSETS}/{name}"
    # check first: load_asset on a missing path logs "Failed to find object" on every first run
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
    return m


def make_mat(name, rgb, rough=0.5, metal=0.0, emit=None):
    """Flat PBR material (city_rooftops.py's recipe): greys, whites, black and two glow colours only, no browns."""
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
    if emit:
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 350)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * emit, rgb[1] * emit, rgb[2] * emit, 1.0))
        mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def make_glass(name, rgb, lo, hi, rough=0.03):
    """Two-sided translucent glass, Fresnel-weighted opacity (the house recipe, bayx_east_towers.make_glass)."""
    m = _mat_asset(name)
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property("two_sided", True)
    for prop, val in (("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING),
                      ("screen_space_reflections", False), ("allow_front_layer_translucency", False)):
        try:
            m.set_editor_property(prop, val)
        except Exception as e:  # noqa: BLE001
            log(f"  note: {name}: {prop} not set ({e})")
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -700, 0)
    c.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    fr = mel.create_material_expression(m, unreal.MaterialExpressionFresnel, -700, 300)
    fr.set_editor_property("exponent", 3.0)
    a = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 450)
    a.set_editor_property("r", float(lo))
    b = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 520)
    b.set_editor_property("r", float(hi))
    lerp = mel.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -450, 400)
    mel.connect_material_expressions(a, "", lerp, "A")
    mel.connect_material_expressions(b, "", lerp, "B")
    mel.connect_material_expressions(fr, "", lerp, "Alpha")
    mel.connect_material_property(lerp, "", MP.MP_OPACITY)
    for val, prop, y in ((rough, MP.MP_ROUGHNESS, 200), (0.0, MP.MP_METALLIC, 300), (0.9, MP.MP_SPECULAR, 100)):
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -450, y)
        k.set_editor_property("r", float(val))
        mel.connect_material_property(k, "", prop)
    mel.recompile_material(m)
    return m


def make_water(name, rgb, opacity=0.42):
    """Translucent pool water: clear enough to see the city through the glass floor below it."""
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
    for val, prop, y in ((0.04, MP.MP_ROUGHNESS, 300), (0.0, MP.MP_METALLIC, 400), (1.0, MP.MP_SPECULAR, 100)):
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -500, y)
        k.set_editor_property("r", float(val))
        mel.connect_material_property(k, "", prop)
    mel.recompile_material(m)
    return m


def build_materials():
    specs = {
        "deck": ("M_Pskx_DeckStone", (0.58, 0.57, 0.55), 0.62, 0.0, None),
        "deck_dark": ("M_Pskx_DeckDark", (0.09, 0.09, 0.095), 0.55, 0.20, None),
        "stone": ("M_Pskx_WhiteStone", (0.80, 0.80, 0.78), 0.34, 0.0, None),
        "steel": ("M_Pskx_Steel", (0.56, 0.56, 0.58), 0.30, 1.0, None),
        "dark": ("M_Pskx_DarkMetal", (0.035, 0.035, 0.040), 0.38, 0.85, None),
        "black": ("M_Pskx_Black", (0.014, 0.014, 0.016), 0.50, 0.30, None),
        "fabric": ("M_Pskx_Fabric", (0.78, 0.78, 0.76), 0.90, 0.0, None),
        "glow": ("M_Pskx_GlowWarm", (1.00, 0.62, 0.30), 0.40, 0.0, 3.2),
        "glow_teal": ("M_Pskx_GlowTeal", (0.06, 0.45, 0.50), 0.40, 0.0, 2.4),
        "soil": ("M_Pskx_Soil", (0.030, 0.030, 0.030), 0.95, 0.0, None),
        "planter": ("M_Pskx_PlanterStone", (0.50, 0.50, 0.49), 0.70, 0.0, None),
        "bottle_green": ("M_Pskx_BottleGreen", (0.05, 0.20, 0.08), 0.15, 0.0, 0.3),
        "bottle_clear": ("M_Pskx_BottleClear", (0.55, 0.60, 0.60), 0.10, 0.0, 0.2),
        "bottle_blue": ("M_Pskx_BottleBlue", (0.06, 0.15, 0.30), 0.15, 0.0, 0.3),
    }
    for key, (name, rgb, rough, metal, emit) in specs.items():
        MAT[key] = make_mat(name, rgb, rough, metal, emit)
        MAT_OK[key] = True
    MAT["glass"] = make_glass("M_Pskx_Glass", (0.55, 0.65, 0.65), 0.10, 0.76)
    MAT["poolglass"] = make_glass("M_Pskx_PoolGlass", (0.34, 0.55, 0.55), 0.13, 0.50, rough=0.02)
    MAT["water"] = make_water("M_Pskx_PoolWater", (0.015, 0.17, 0.22), 0.42)
    MAT_OK["palm"] = unreal.EditorAssetLibrary.does_asset_exist(PALM)
    MAT_OK["shrub"] = unreal.EditorAssetLibrary.does_asset_exist(SHRUB)
    if not MAT_OK["palm"]:
        log(f"{PALM} not found: no palms")
    if not MAT_OK["shrub"]:
        log(f"{SHRUB} not found: planters get soil only")
    log(f"materials: {len(MAT)} in {ASSETS}")


# ------------------------------------------------------------------ generated meshes (no engine primitives)
# The raw-mesh machinery of city_rooftops.py / amen_downtown.py, copied here (nothing is imported across jobs): every
# piece is a real mesh built once from raw triangles, each carrying one material. Local frame: base at z 0, centred
# on x 0, y 0 unless a builder says otherwise.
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
    axis point) for the walls of round parts round a vertical axis, ("dir", vector) for flat faces. oriented()
    turns every triangle to match, so the builders below need not care about winding."""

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
        """A smooth round wall through prof [(z, r)] bottom to top; top/bottom caps on request. inner: the wall
        faces the axis."""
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
        """A hollow round wall (a stool footring, a light housing): outside, inside, top and bottom rims."""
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


MESHES = {}


def mesh_asset(name, md):
    """A static mesh asset ASSETS/name from an MD (street_life.build_mesh's recipe with MD's facing rule)."""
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
    MESHES[name] = sm
    return sm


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
    for _m in mat_list:     # only our own materials: never touch a shared level material's flags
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

    def mesh(self, key, sm, mat, x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, no_shadow=False):
        ent = self.q.setdefault((key, sm, no_shadow), (mat, []))
        ent[1].append(xform(x, y, z, yaw, sx, sy, sz))

    def flush(self):
        n = 0
        for (key, sm, no_shadow), (mat, ts) in self.q.items():
            ism_actor(key, sm, [mat], ts, no_shadow)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        log(f"instanced {n} pieces in {k} actors")
        return n


# ------------------------------------------------------------------ piece meshes
def m_deck():
    """Sky deck slab 13 x 14 m: running-bond 120 x 60 pavers with open joints inside a white stone border course,
    over a dark sub-slab, a dark metal fascia all round and a black underside. Local z 0 is the walking surface,
    +x is the pool side."""
    B = 18.0
    ix, iy = DECK_L / 2 - B, DECK_W / 2 - B
    pav = MD()
    y = -iy + 2.0
    row = 0
    while y < iy - 2.0:
        h = min(60.0, iy - 2.0 - y)
        off = 60.0 if row % 2 else 0.0
        x = -ix + 2.0 - off
        while x < ix - 2.0:
            x0 = max(-ix + 2.0, x)
            x1 = min(ix - 2.0, x + 120.0)
            if x1 - x0 > 8.0 and h > 8.0:
                pav.box(x0 + 0.7, x1 - 0.7, y + 0.7, y + h - 0.7, -6.0, 0.0, 0.8)
            x += 120.0
        y += 60.0
        row += 1
    border = MD()
    for (x0, x1, y0, y1) in ((-DECK_L / 2, DECK_L / 2, -DECK_W / 2, -DECK_W / 2 + B),
                            (-DECK_L / 2, DECK_L / 2, DECK_W / 2 - B, DECK_W / 2),
                            (-DECK_L / 2, -DECK_L / 2 + B, -DECK_W / 2 + B, DECK_W / 2 - B),
                            (DECK_L / 2 - B, DECK_L / 2, -DECK_W / 2 + B, DECK_W / 2 - B)):
        border.box(x0 + 0.7, x1 - 0.7, y0 + 0.7, y1 - 0.7, -6.0, 0.0, 0.7)
    sub = MD().box(-DECK_L / 2, DECK_L / 2, -DECK_W / 2, DECK_W / 2, -12.0, -6.0, 0.5)
    fasc = MD()
    t = 12.0
    for (x0, x1, y0, y1) in ((-DECK_L / 2, DECK_L / 2, -DECK_W / 2, -DECK_W / 2 + t),
                            (-DECK_L / 2, DECK_L / 2, DECK_W / 2 - t, DECK_W / 2),
                            (-DECK_L / 2, -DECK_L / 2 + t, -DECK_W / 2, DECK_W / 2),
                            (DECK_L / 2 - t, DECK_L / 2, -DECK_W / 2, DECK_W / 2)):
        fasc.box(x0 + 0.4, x1 - 0.4, y0 + 0.4, y1 - 0.4, -22.0, -12.5, 0.6)
    under = MD().box(-DECK_L / 2 + 14, DECK_L / 2 - 14, -DECK_W / 2 + 14, DECK_W / 2 - 14, SLAB_BOT, -12.5, 0.5)
    return [("deck_pavers", pav, "deck"), ("deck_border", border, "stone"), ("deck_sub", sub, "deck_dark"),
            ("deck_fascia", fasc, "dark"), ("deck_under", under, "black")]


def m_rail(gap=True, tag=""):
    """Glass balustrade 110 cm with steel posts and a steel top rail round the deck, open at the pool (+x,
    |y| < 350) and, with gap, at the stair on the back edge (y 180..420). Corners get one post each."""
    steel, glass = MD(), MD()
    back = [(-DECK_L / 2, -DECK_W / 2, -DECK_L / 2, DECK_W / 2)] if not gap else \
        [(-DECK_L / 2, -DECK_W / 2, -DECK_L / 2, STAIR_Y - STAIR_HALF - 20.0),
         (-DECK_L / 2, STAIR_Y + STAIR_HALF + 20.0, -DECK_L / 2, DECK_W / 2)]
    runs = back + [(-DECK_L / 2, -DECK_W / 2, DECK_L / 2, -DECK_W / 2),
                   (-DECK_L / 2, DECK_W / 2, DECK_L / 2, DECK_W / 2),
                   (DECK_L / 2, -DECK_W / 2, DECK_L / 2, -POOL_W / 2 - 10.0),
                   (DECK_L / 2, POOL_W / 2 + 10.0, DECK_L / 2, DECK_W / 2)]
    for (x0, y0, x1, y1) in runs:
        ln = math.hypot(x1 - x0, y1 - y0)
        n = max(1, int(round(ln / 150.0)))
        for i in range(1, n):        # posts strictly inside the run: the ends are corners, shared with the next run
            t = i / float(n)
            px, py = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            steel.box(px - 2.2, px + 2.2, py - 2.2, py + 2.2, 0.0, RAIL_H, 0.5)
        if abs(y1 - y0) < 1.0:       # run along x
            for i in range(n):
                ax, bx = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
                glass.box(min(ax, bx) + 5.0, max(ax, bx) - 5.0, y0 - 0.6, y0 + 0.6, 8.0, 102.0, 0.4)
            steel.box(min(x0, x1), max(x0, x1), y0 - 3.0, y0 + 3.0, 0.0, 8.0, 0.4)
            steel.box(min(x0, x1), max(x0, x1), y0 - 2.5, y0 + 2.5, RAIL_H - 5.0, RAIL_H, 0.5)
        else:                        # run along y
            for i in range(n):
                ay, by = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n
                glass.box(x0 - 0.6, x0 + 0.6, min(ay, by) + 5.0, max(ay, by) - 5.0, 8.0, 102.0, 0.4)
            steel.box(x0 - 3.0, x0 + 3.0, min(y0, y1), max(y0, y1), 0.0, 8.0, 0.4)
            steel.box(x0 - 2.5, x0 + 2.5, min(y0, y1), max(y0, y1), RAIL_H - 5.0, RAIL_H, 0.5)
    for (px, py) in ((-DECK_L / 2, -DECK_W / 2), (-DECK_L / 2, DECK_W / 2),
                     (DECK_L / 2, -DECK_W / 2), (DECK_L / 2, DECK_W / 2),
                     (DECK_L / 2, -POOL_W / 2 - 10.0), (DECK_L / 2, POOL_W / 2 + 10.0)):
        steel.box(px - 2.2, px + 2.2, py - 2.2, py + 2.2, 0.0, RAIL_H, 0.5)
    return [(f"rail_steel{tag}", steel, "steel"), (f"rail_glass{tag}", glass, "glass")]


def m_bar():
    """Drinks counter 5 m long (along local y, facing +x): dark metal body on a recessed kick, vertical steel fins,
    a steel footrail, a white stone top overhanging both faces."""
    body = MD().box(-35, 35, -250, 250, 8, 104, 2.0)
    body.box(-30, 30, -244, 244, 0, 8, 0.8)
    fins = MD()
    y = -236.0
    while y <= 236.0:
        fins.box(35, 40, y - 3, y + 3, 10, 100, 0.6)
        y += 18.0
    fins.box(38, 44, -240, 240, 22, 27, 0.8)
    top = MD().box(-46, 46, -256, 256, 104, 111, 1.5)
    return [("bar_body", body, "dark"), ("bar_fins", fins, "steel"), ("bar_top", top, "stone")]


def m_backbar():
    """Back bar 5 m: dark frame with end panels and a back panel, three steel bottle shelves, a warm strip under
    the top."""
    frame = MD()
    for sy in (-1.0, 1.0):
        frame.box(-20, 20, sy * 245 - 5, sy * 245 + 5, 0, 212, 1.5)
    frame.box(-20, -16, -250, 250, 0, 212, 0.8)
    frame.box(-20, 20, -250, 250, 206, 214, 1.2)
    shelves = MD()
    for z in (58, 108, 158):
        shelves.box(-16, 17, -244, 244, z, z + 4, 0.6)
    strip = MD().box(14, 17, -240, 240, 196, 199, 0.5)
    return [("back_frame", frame, "dark"), ("back_shelf", shelves, "steel"), ("back_strip", strip, "glow")]


def m_stool():
    """Counter stool: steel base disc and stem with a footring, a padded seat and a low back."""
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
    return [("stool_metal", metal, "steel"), ("stool_seat", seat, "fabric"), ("stool_back", back, "dark")]


def m_lounger():
    """Chaise lounger: white frame deck on four legs, a mattress, a backrest raised at the head end and a
    cushion on it."""
    frame = MD()
    frame.box(-92, 92, -32, 32, 22, 30, 1.2)
    for sx in (-78.0, 78.0):
        for sy in (-26.0, 26.0):
            frame.box(sx - 4, sx + 4, sy - 4, sy + 4, 0, 22, 0.6)
    fabric = MD()
    fabric.box(-90, 90, -29, 29, 30, 39, 2.5)
    # backrest hinged on the mattress at x -30 and rising toward the head end (-x), cushion on top of it
    back = MD().box(-58, 0, -27, 27, 0, 8, 2.0)
    cush = MD().box(-52, -6, -16, 16, 8, 15, 1.5)
    fabric.add(back, (-30, 0, 39), pitch=32.0)
    fabric.add(cush, (-30, 0, 39), pitch=32.0)
    return [("lounge_frame", frame, "steel"), ("lounge_fabric", fabric, "fabric")]


def m_side_table():
    """Small round side table: stone top on a dark stem and base."""
    top = MD().cyl(0.0, 0.0, 52, 57, 30, 24)
    stem = MD().cyl(0.0, 0.0, 6, 52, 4, 16).cyl(0.0, 0.0, 0, 6, 19, 24)
    return [("stable_top", top, "stone"), ("stable_stem", stem, "dark")]


def m_umbrella():
    """Parasol: dark stone base, steel pole, a sixteen-panel white canopy and a finial."""
    base = MD().cyl(0.0, 0.0, 0, 10, 27, 24)
    pole = MD().cyl(0.0, 0.0, 8, 240, 3.2, 12)
    canopy = MD().lathe(0.0, 0.0, [(230.0, 176.0), (242.0, 122.0), (252.0, 62.0), (260.0, 10.0)], 16, top=True)
    canopy.cyl(0.0, 0.0, 258, 270, 2.2, 8)
    return [("umb_base", base, "black"), ("umb_pole", pole, "steel"), ("umb_canopy", canopy, "fabric")]


def m_planter():
    """Square stone planter 95 cm with a coping and soil."""
    s = 95.0
    stone = MD().box(-s / 2, s / 2, -s / 2, s / 2, 0, 52, 2.0)
    cope = MD()
    cope.box(-s / 2 - 3, s / 2 + 3, -s / 2 - 3, -s / 2 + 3, 52, 58, 0.8)
    cope.box(-s / 2 - 3, s / 2 + 3, s / 2 - 3, s / 2 + 3, 52, 58, 0.8)
    cope.box(-s / 2 - 3, -s / 2 + 3, -s / 2 + 3, s / 2 - 3, 52, 58, 0.8)
    cope.box(s / 2 - 3, s / 2 + 3, -s / 2 + 3, s / 2 - 3, 52, 58, 0.8)
    soil = MD().box(-s / 2 + 5, s / 2 - 5, -s / 2 + 5, s / 2 - 5, 48, 54, 0.5)
    return [("planter_stone", stone, "planter"), ("planter_cope", cope, "stone"), ("planter_soil", soil, "soil")]


def m_crossbeam():
    """Under-glass cross beam 7 m: a shallow chamfered steel section."""
    return [("crossbeam", MD().box(-4, 4, -350, 350, -6, 6, 1.2), "dark")]


def m_ladder():
    """Pool ladder: two steel rails from the floor to 1 m over the coping, rungs every 30 cm."""
    md = MD()
    for sy in (-1.0, 1.0):
        md.box(-2.0, 2.0, sy * 180 - 2, sy * 180 + 2, -128, 100, 0.8)
    z = -110.0
    while z <= -10:
        md.box(-2.0, 2.0, -180, 180, z - 1.5, z + 1.5, 0.5)
        z += 30.0
    return [("ladder", md, "steel")]


def m_puck():
    """A small warm uplight puck under the pool floor."""
    return [("puck", MD().lathe(0.0, 0.0, [(0.0, 10.0), (2.0, 12.0), (3.0, 10.0)], 16, top=True), "glow")]


def m_sign():
    """The bar's name panel, mounted on the back bar."""
    return [("sign_panel", MD().box(-4, 4, -250, 250, 0, 60, 1.2), "dark")]


def m_bottle():
    """A bar bottle: 32 cm lathed body and neck (the colour is the batch's material)."""
    prof = [(0.0, 4.2), (20.0, 4.2), (24.0, 3.4), (29.0, 1.5), (32.0, 1.3)]
    return [("bottle", MD().lathe(0.0, 0.0, prof, 12, top=True), None)]


def m_spine(length):
    """Steel spine truss under the glass floor (pool local x 0..length): bottom chords, hangers up to the floor
    edge, zig-zag diagonals and end cross braces."""
    md = MD()
    zb, zt = -205.0, -131.0
    for sy in (-1.0, 1.0):
        md.bar((60.0, sy * 300.0, zb), (length - 60.0, sy * 300.0, zb), 8.0)
        x = 100.0
        while x <= length - 100.0:
            md.bar((x, sy * 300.0, zb), (x, sy * 340.0, zt), 4.0)
            xe = min(x + 180.0, length - 60.0)     # never run a diagonal past the pool end
            if xe - x > 30.0:
                md.bar((x, sy * 300.0, zb), (xe, sy * 340.0, zt), 3.0)
            x += 360.0
    for x in (80.0, length - 80.0):
        md.bar((x, -300.0, zb), (x, 300.0, zb), 6.0)
    return [("spine", md, "dark")]


# ------------------------------------------------------------------ the pass's meshes
# Real profiles instead of engine cubes: each mesh is the section of a piece, extruded by
# the instance transform (scale along the run only, so every thickness stays real).
def _ring(md, ox, oy, t, z0, z1, e):
    """Four walls forming a rectangular ring of half extents ox x oy, t thick, z0..z1."""
    md.box(-ox, ox, -oy, -oy + t, z0, z1, e)
    md.box(-ox, ox, oy - t, oy, z0, z1, e)
    md.box(-ox, -ox + t, -oy + t, oy - t, z0, z1, e)
    md.box(ox - t, ox, -oy + t, oy - t, z0, z1, e)
    return md


def m_pane():
    """Glass sheet 100 long, 3 cm thick, 100 tall: scaled along its run and height only."""
    return MD().box(-50, 50, -1.5, 1.5, -50, 50, 0.25)


def m_glass_slab():
    """Horizontal glass sheet 100 x 100, 3 cm thick: scaled in plan only."""
    return MD().box(-50, 50, -50, 50, -1.5, 1.5, 0.25)


def m_clad_box():
    """Plain 100 cm box (cladding volumes, water): scaled to size, no chamfer to distort."""
    return MD().box(-50, 50, -50, 50, -50, 50, 0.0)


def m_coping():
    """Pool coping section 100 long: 14 cm wide, 10 cm thick, chamfered edges."""
    return MD().box(-50, 50, -7, 7, -5, 5, 1.2)


def m_edge_beam():
    """Pool edge beam section 100 long: the 14 x 21.5 cm steel fascia the coping sits on."""
    return MD().box(-50, 50, -7, 7, -10.75, 10.75, 0.8)


def m_led():
    """LED strip section 100 long: 2 x 3 cm light line."""
    return MD().box(-50, 50, -1, 1, -1.5, 1.5, 0.2)


def m_plinth_glass():
    return _ring(MD(), 610, 660, 4, 0, 70, 0.3)


def m_plinth_glow():
    return _ring(MD(), 605, 655, 4, 0, 5, 0.2)


def m_plinth_cap():
    """White stone cap slab over the plinth core, 12 x 13 m, 6 cm thick."""
    return MD().box(-600, 600, -650, 650, 0, 6, 0.6)


def m_lobby_glass():
    """Sky-lobby glass ring, 100 tall: 3 cm sheet, scaled in height only."""
    return _ring(MD(), 615, 640, 3, -50, 50, 0.2)


def m_lobby_band():
    return _ring(MD(), 620, 645, 6, 0, 12, 0.3)


def m_lobby_glow():
    return _ring(MD(), 619, 644, 3, 0, 2, 0.1)


def m_mullion():
    """Curtain-wall mullion 100 tall: 10 x 8 cm section, scaled in height only."""
    return MD().box(-5, 5, -4, 4, -50, 50, 0.3)


def m_canopy():
    """Lift-door canopy: 30 x 240 cm, 8 cm thick."""
    return MD().box(-15, 15, -120, 120, -4, 4, 0.8)


def m_tread():
    """Stair tread 26 x 240 cm, 100 tall: scaled in height only."""
    return MD().box(-13, 13, -120, 120, -50, 50, 0.6)


def m_cheek():
    """Stair cheek wall 26 x 14 cm, 100 tall: scaled in height only."""
    return MD().box(-13, 13, -7, 7, -50, 50, 0.5)


PM = {}


def build_meshes():
    """Every piece's meshes as {piece: [(part key, mesh, material key)]}."""
    out = {}
    for piece, parts in (("deck", m_deck()), ("rail", m_rail(True)), ("rail_closed", m_rail(False, "_closed")),
                         ("bar", m_bar()), ("backbar", m_backbar()),
                         ("stool", m_stool()), ("lounger", m_lounger()), ("side_table", m_side_table()),
                         ("umbrella", m_umbrella()), ("planter", m_planter()), ("crossbeam", m_crossbeam()),
                         ("ladder", m_ladder()), ("puck", m_puck()), ("sign", m_sign()), ("bottle", m_bottle())):
        out[piece] = [(k, mesh_asset("SM_Pskx_" + "".join(w.capitalize() for w in k.split("_")), md), mk)
                      for k, md, mk in parts]
    for key, md in (("pane", m_pane()), ("glass_slab", m_glass_slab()), ("clad_box", m_clad_box()),
                    ("coping", m_coping()), ("edge_beam", m_edge_beam()), ("led", m_led()),
                    ("plinth_glass", m_plinth_glass()),
                    ("plinth_glow", m_plinth_glow()), ("plinth_cap", m_plinth_cap()),
                    ("lobby_glass", m_lobby_glass()), ("lobby_band", m_lobby_band()),
                    ("lobby_glow", m_lobby_glow()), ("mullion", m_mullion()), ("canopy", m_canopy()),
                    ("tread", m_tread()), ("cheek", m_cheek())):
        PM[key] = mesh_asset("SM_Pskx_" + "".join(w.capitalize() for w in key.split("_")), md)
    log("meshes: " + ", ".join(sorted(MESHES)))
    return out


def spine_mesh(length):
    name = "SM_Pskx_Spine" + str(int(round(length)))
    if name not in MESHES:
        mesh_asset(name, m_spine(length))
    return MESHES[name]


PARTS = {}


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
    World Partition HLOD stand-ins and hidden actors."""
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


def is_roof(label):
    """A downtown building's own roof: a towx tower (one mesh per block, not its beacon actor), or an hqk/bldk/
    entx rooftop slab (never a terrace deck, lawn, pergola or plant box on it)."""
    low = label.lower()
    if not label.startswith(BUILDING_PREFIXES) or "beacon" in low or "warning" in low:
        return False
    return label.startswith("towx_") or ROOF_SURFACE.search(label) is not None


def scan(clear):
    """Flat roof points on the downtown grid, clustered by (host actor, height), with a bbox expanded by one
    lattice step (a flat point's roof extends past the sample)."""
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
            if z is None or z < CP.G + ROOF_MIN or not is_roof(who):
                continue
            good = 0
            for k in range(8):
                a = math.radians(k * 45.0)
                zn, wn = roof_at(clear, x + FLAT_R * math.cos(a), y + FLAT_R * math.sin(a))
                if zn is not None and abs(zn - z) <= FLAT_TOL and wn == who:
                    good += 1
            if good < FLAT_NEED:
                continue
            c = clusters.setdefault((who, int(round(z / 100.0))), {"label": who, "zs": [], "pts": []})
            c["zs"].append(z)
            c["pts"].append((x, y))
    out = []
    for c in clusters.values():
        xs = [p[0] for p in c["pts"]]
        ys = [p[1] for p in c["pts"]]
        zs = sorted(c["zs"])
        out.append({"label": c["label"], "z": zs[len(zs) // 2],
                    "bbox": (min(xs) - STEP, max(xs) + STEP, min(ys) - STEP, max(ys) + STEP),
                    "cx": sum(xs) / len(xs), "cy": sum(ys) / len(ys), "npts": len(c["pts"])})
    out.sort(key=lambda c: (-c["z"], c["label"]))
    log(f"roof clusters: {len(out)} flat roofs on downtown buildings (>= 60 m up)")
    for c in out[:30]:
        bb = c["bbox"]
        log(f"  roof {c['label']} z {c['z']:.0f} ({(c['z'] - CP.G) / 100:.0f} m up), "
            f"{(bb[1] - bb[0]) / 100:.0f} x {(bb[3] - bb[2]) / 100:.0f} m traced, {c['npts']} flat points")
    return out


# ------------------------------------------------------------------ placement checks
def bbox_gap(a, b):
    dx = max(0.0, b[0] - a[1], a[0] - b[1])
    dy = max(0.0, b[2] - a[3], a[2] - b[3])
    return math.hypot(dx, dy)


def rot_half(rect, yaw):
    """Half extents in world x / y of a local rect turned by yaw."""
    x0, x1, y0, y1 = rect
    c, s = abs(math.cos(math.radians(yaw))), abs(math.sin(math.radians(yaw)))
    hw, hh = (x1 - x0) / 2.0, (y1 - y0) / 2.0
    return hw * c + hh * s, hw * s + hh * c


def rect_aabb_pts(cx, cy, yaw, rect):
    x0, x1, y0, y1 = rect
    ws = [local(cx, cy, yaw, x, y) for x in (x0, x1) for y in (y0, y1)]
    return (min(p[0] for p in ws), max(p[0] for p in ws), min(p[1] for p in ws), max(p[1] for p in ws))


def rect_points(rect, step):
    """A full grid over a local rect, perimeter included."""
    x0, x1, y0, y1 = rect
    nx = max(1, int(round((x1 - x0) / step)))
    ny = max(1, int(round((y1 - y0) / step)))
    return [(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny) for i in range(nx + 1) for j in range(ny + 1)]


def support_ok(clear, cl, cx, cy, yaw, rect, step=180.0):
    """Every sample of the (turned) deck rect lands on the host roof slab at the one height."""
    for (lx, ly) in rect_points(rect, step):
        wx, wy = local(cx, cy, yaw, lx, ly)
        zn, who = roof_at(clear, wx, wy)
        if zn is None or abs(zn - cl["z"]) > FLAT_TOL or who != cl["label"]:
            return False, (wx, wy, zn, who)
    return True, None


def deck_rect(run):
    """Deck footprint (local): the deck plus the stair run off its back edge."""
    return (-DECK_L / 2 - run, DECK_L / 2, -DECK_W / 2, DECK_W / 2)


def deck_spot(clear, cl, u, yaw, run):
    """A supported place for the deck on this roof, near the edge facing the other tower. (cx, cy) or None."""
    # the cluster bbox is expanded one lattice step past the traced flat points; place against the traced extent
    bb = (cl["bbox"][0] + STEP, cl["bbox"][1] - STEP, cl["bbox"][2] + STEP, cl["bbox"][3] - STEP)
    rect = deck_rect(run)
    hx, hy = rot_half(rect, yaw)
    lox, hix = bb[0] + hx + 30.0, bb[1] - hx - 30.0
    loy, hiy = bb[2] + hy + 30.0, bb[3] - hy - 30.0
    if lox > hix or loy > hiy:
        log(f"  {cl['label']}: its traced roof is too small for a {DECK_L / 100:.0f} x {DECK_W / 100:.0f} m deck")
        return None
    mx, my = (bb[0] + bb[1]) / 2.0, (bb[2] + bb[3]) / 2.0
    cx = min(max(mx + u[0] * 100000.0, lox), hix)
    cy = min(max(my + u[1] * 100000.0, loy), hiy)
    vx, vy = -u[1], u[0]
    tries = []
    for back in (0.0, -250.0, -500.0):
        for side in (0.0, 180.0, -180.0, 360.0, -360.0):
            tx, ty = cx + u[0] * back + vx * side, cy + u[1] * back + vy * side
            if lox <= tx <= hix and loy <= ty <= hiy:
                tries.append((tx, ty))
    for (tx, ty) in tries:
        ok, bad = support_ok(clear, cl, tx, ty, yaw, rect, step=220.0)
        if not ok:
            log(f"  {cl['label']}: deck at ({tx:.0f},{ty:.0f}) not supported ({bad[3] or 'no roof'} at "
                f"z {bad[2] if bad[2] is not None else 'none'})")
            continue
        zg = clear.ground(tx, ty)
        if zg is None or abs(zg - cl["z"]) > FLAT_TOL:
            log(f"  {cl['label']}: deck at ({tx:.0f},{ty:.0f}) has no clean ground under it "
                f"({zg if zg is not None else 'none'})")
            continue
        return tx, ty
    return None


def corridor_ok(clear, A, B, ax, ay, bx, by, pool_z):
    """The span between the two roofs is open air: sample the gap between the two traced bboxes."""
    def inside(bb, x, y):
        return bb[0] <= x <= bb[1] and bb[2] <= y <= bb[3]

    ta, tb = 0.0, 1.0
    for k in range(1, 101):
        t = k / 100.0
        if not inside(A["bbox"], ax + (bx - ax) * t, ay + (by - ay) * t):
            ta = t
            break
    for k in range(99, -1, -1):
        t = k / 100.0
        if not inside(B["bbox"], ax + (bx - ax) * t, ay + (by - ay) * t):
            tb = t
            break
    if tb - ta < 0.10:
        return False, "the two roofs have no street gap"
    for k in range(1, 6):
        t = ta + (tb - ta) * k / 6.0
        zn, who = roof_at(clear, ax + (bx - ax) * t, ay + (by - ay) * t)
        if zn is not None and zn > pool_z - 1200.0:
            return False, f"{who or 'something'} at z {zn:.0f} between them"
    return True, ""


def stair_run(pool_z, z_roof):
    """Length of the stair run for a deck this far above its roof (none for a sky lobby)."""
    h = pool_z + SLAB_BOT - z_roof
    if h > LOBBY_H or h <= TREAD_RISE + 5.0:
        return 0.0
    n = int(math.ceil((pool_z - z_roof) / TREAD_RISE))
    return (n - 1) * TREAD_RUN


# ------------------------------------------------------------------ building
def put(b, key, x, y, z, yaw, sx=1.0, sy=None, sz=None):
    for k, sm, mk in PARTS[key]:
        b.mesh(k, sm, MAT[mk], x, y, z, yaw, sx, sy, sz, no_shadow=(mk in NO_SHADOW))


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
    """Lit lettering on a sign panel's face (yaw = the way the text faces)."""
    try:
        a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                      unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
        c = a.text_render
        try:
            c.set_editor_property("text", text)
        except Exception:  # noqa: BLE001
            c.set_text(text)
        c.set_editor_property("world_size", float(size))
        c.set_editor_property("text_render_color", unreal.Color(r=235, g=240, b=245, a=255))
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


BAR_NAMES = ["HALO", "AZURE", "SKYLINE", "CLOUD NINE", "GLASS HOUSE", "ALTITUDE"]


def build_plinth(b, cx, cy, z_roof, pool_z, yaw):
    """Under a deck: a clad plinth with a glass band and a lit reveal, or a glazed sky-lobby tower with
    mullions, floor bands, lit bands and a lift door when the roofs are many metres apart."""
    h = pool_z + SLAB_BOT - z_roof
    if h <= 2.0:
        return
    if h < 20.0:                        # too low for a band: a plain clad block with a shadow gap under the deck
        b.mesh("plinth_low", PM["clad_box"], MAT["dark"], cx, cy, z_roof + (h - 1.0) / 2.0, yaw,
               11.8, 12.8, (h - 1.0) / 100.0)
        count("plinth")
        return
    if h <= LOBBY_H:
        b.mesh("plinth_kick", PM["clad_box"], MAT["dark"], cx, cy, z_roof + 6.0, yaw, 11.8, 12.8, 0.12)
        ch = max(1.0, h - 20.0)
        b.mesh("plinth_core", PM["clad_box"], MAT["dark"], cx, cy, z_roof + 12.0 + ch / 2.0, yaw,
               11.8, 12.8, ch / 100.0)
        bh = max(8.0, min(70.0, h - 30.0))
        bz = min(max(12.0, (h - bh) / 2.0), h - bh - 2.0)
        b.mesh("plinth_glass", PM["plinth_glass"], MAT["glass"], cx, cy, z_roof + bz, yaw, 1.0, 1.0, bh / 70.0,
               no_shadow=True)
        b.mesh("plinth_glow", PM["plinth_glow"], MAT["glow"], cx, cy, z_roof + h - 14.0, yaw, no_shadow=True)
        b.mesh("plinth_cap", PM["plinth_cap"], MAT["stone"], cx, cy, z_roof + h - 8.0, yaw)
        count("plinth")
        return
    # sky lobby: a 3 cm glass skin over a solid core, floor bands with lit bands, vertical mullions and a lit seam
    hg = h - 12.0
    b.mesh("lobby_core", PM["clad_box"], MAT["dark"], cx, cy, z_roof + hg / 2.0, yaw, 11.8, 12.2, hg / 100.0)
    b.mesh("lobby_glass", PM["lobby_glass"], MAT["glass"], cx, cy, z_roof + h / 2.0, yaw, 1.0, 1.0, hg / 100.0,
           no_shadow=True)
    zb = 200.0
    while zb < h - 80.0:
        b.mesh("lobby_band", PM["lobby_band"], MAT["steel"], cx, cy, z_roof + zb, yaw)
        b.mesh("lobby_glowband", PM["lobby_glow"], MAT["glow"], cx, cy, z_roof + zb - 2.5, yaw, no_shadow=True)
        zb += 400.0
    mz = z_roof + h / 2.0
    sz = (h - 20.0) / 100.0
    ly = -630.0
    while ly <= 630.0:
        for sx in (-1.0, 1.0):
            wx, wy = local(cx, cy, yaw, sx * 617.0, ly)
            b.mesh("lobby_mullion", PM["mullion"], MAT["steel"], wx, wy, mz, yaw, 1.0, 1.0, sz)
        ly += 150.0
    lx = -605.0
    while lx <= 605.0:
        for sy in (-1.0, 1.0):
            wx, wy = local(cx, cy, yaw, lx, sy * 642.0)
            b.mesh("lobby_mullion", PM["mullion"], MAT["steel"], wx, wy, mz, yaw, 1.0, 1.0, sz)
        lx += 150.0
    wx, wy = local(cx, cy, yaw, -617.0, -540.0)
    b.mesh("lobby_seam", PM["mullion"], MAT["glow"], wx, wy, z_roof + 6.0 + (h - 30.0) / 2.0, yaw,
           0.6, 1.0, (h - 30.0) / 100.0, no_shadow=True)
    # lift door and its canopy on the face away from the pool
    dx, dy = local(cx, cy, yaw, -616.0, 0.0)
    b.mesh("lobby_door", PM["pane"], MAT["glass"], dx, dy, z_roof + 115.0, yaw + 90.0, 1.6, 1.0, 2.2,
           no_shadow=True)
    for jy in (-88.0, 88.0):
        jx, jy2 = local(dx, dy, yaw, 0.0, jy)
        b.mesh("lobby_frame", PM["mullion"], MAT["steel"], jx, jy2, z_roof + 118.0, yaw, 1.0, 1.0, 2.36)
    b.mesh("lobby_frame", PM["mullion"], MAT["steel"], dx, dy, z_roof + 232.0, yaw + 90.0, 1.84, 1.0, 0.08)
    b.mesh("lobby_canopy", PM["canopy"], MAT["dark"], dx - 15.0, dy, z_roof + 250.0, yaw)
    b.mesh("lobby_glow", PM["led"], MAT["glow"], dx - 1.0, dy, z_roof + 238.0, yaw + 90.0, 1.5, 1.0, 1.0,
           no_shadow=True)
    count("sky_lobby")


def build_stair(b, cx, cy, z_roof, pool_z, yaw, run):
    """Stone stair with equal risers from the deck down to the roof, with a cheek wall either side.
    The old treads ran at a fixed 25 cm rise and stopped one tread short, so the last step down to the roof
    was up to 43 cm; the run and the tread count now come from the real rise."""
    if run <= 1.0:
        return
    rise_total = pool_z - z_roof           # deck top down to the roof
    n = max(1, int(math.ceil(rise_total / TREAD_RISE)))
    rise = rise_total / n
    for k in range(1, n):
        wx, wy = local(cx, cy, yaw, -DECK_L / 2 - TREAD_RUN * k + TREAD_RUN / 2.0, STAIR_Y)
        top = pool_z - k * rise
        b.mesh("tread", PM["tread"], MAT["stone"], wx, wy, (z_roof + top) / 2.0, yaw, 1.0, 1.0,
               (top - z_roof) / 100.0)
        for sy in (-1.0, 1.0):
            chx, chy = local(cx, cy, yaw, -DECK_L / 2 - TREAD_RUN * k + TREAD_RUN / 2.0,
                             STAIR_Y + sy * (STAIR_HALF + 7.0))
            b.mesh("cheek", PM["cheek"], MAT["stone"], chx, chy, (z_roof + top + 90.0) / 2.0, yaw, 1.0, 1.0,
                   (top + 90.0 - z_roof) / 100.0)
        count("stair_tread")


def build_deck(b, cx, cy, z_roof, pool_z, yaw, run, idx):
    """The sky deck at one end: plinth or sky lobby to the roof, stair, deck slab, balustrade, bar, loungers,
    parasols, planters, lights and the bar's name."""
    build_plinth(b, cx, cy, z_roof, pool_z, yaw)
    build_stair(b, cx, cy, z_roof, pool_z, yaw, run)
    put(b, "deck", cx, cy, pool_z, yaw)
    put(b, "rail" if run > 0.0 else "rail_closed", cx, cy, pool_z, yaw)
    count("deck")

    rng = random.Random(SEED + idx * 977)

    def at(lx, ly, dyaw=0.0, zoff=0.0, s=1.0):
        wx, wy = local(cx, cy, yaw, lx, ly)
        return wx, wy, pool_z + zoff, yaw + dyaw, s

    # bar: counter and back bar along y at the back, facing the pool (+x), stools on the pool side facing it
    by = -350.0
    put(b, "bar", *at(-400.0, by))
    put(b, "backbar", *at(-600.0, by))
    put(b, "sign", *at(-608.0, by, zoff=214.0))
    for k in range(3):
        put(b, "stool", *at(-310.0, by - 160.0 + k * 160.0, dyaw=180.0))
    wx, wy = local(cx, cy, yaw, -600.0, by)
    spawn_text(f"bar_name{idx}", BAR_NAMES[idx % len(BAR_NAMES)], wx, wy, pool_z + 240.0, yaw, 34.0)
    wx, wy = local(cx, cy, yaw, -350.0, by)
    point_light(f"bar{idx}", wx, wy, pool_z + 250.0, 60.0, 800.0, 2800.0)
    # bottles on the three shelves of the back bar
    bottle_sm = PARTS["bottle"][0][1]
    for sz in (58.0, 108.0, 158.0):
        for k in range(9):
            ly = by - 220.0 + k * 55.0
            wx, wy = local(cx, cy, yaw, -598.0, ly)
            mk = ("bottle_green", "bottle_clear", "bottle_blue")[(k + int(sz)) % 3]
            b.mesh("bottle_" + mk, bottle_sm, MAT[mk], wx, wy, pool_z + sz + 4.0,
                   yaw + rng.uniform(0.0, 360.0), rng.uniform(0.9, 1.1), no_shadow=True)
            count("bottle")
    # loungers along the pool edge, heads back, feet to the water; side tables between
    for k, ly in enumerate((-450.0, 0.0, 450.0)):
        put(b, "lounger", *at(300.0, ly))
        if k < 2:
            put(b, "side_table", *at(300.0, ly + 225.0))
    # parasols behind the loungers at the sides
    for ly in (-470.0, 470.0):
        put(b, "umbrella", *at(80.0, ly))
    # planters at the corners, shrubs, a palm in the back one
    for k, (px, py) in enumerate(((-580.0, 640.0), (520.0, 640.0), (520.0, -640.0))):
        put(b, "planter", *at(px, py))
        wx, wy = local(cx, cy, yaw, px, py)
        if MAT_OK["shrub"]:
            b.mesh("shrub", SHRUB, None, wx, wy, pool_z + 54.0, rng.uniform(0.0, 360.0), rng.uniform(0.5, 0.62))
            count("shrub")
        if k == 0 and MAT_OK["palm"]:
            b.mesh("palm", PALM, None, wx, wy, pool_z + 54.0, rng.uniform(0.0, 360.0), 0.38)
            count("palm")


def build_pool(b, ex, ey, length, pool_z, yaw):
    """The suspended glass-bottom pool: glass walls and floor, water, coping on edge beams, cross beams and the
    spine truss underneath, LED strips, under-floor uplights and a ladder at each end. (ex, ey) is the A end of
    the pool at the deck edge; local +x runs toward B."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def ctr(lx, ly, lz):
        return ex + c * lx - s * ly, ey + s * lx + c * ly, pool_z + lz

    # glass: side walls, end walls, floor; water 0.5 cm above the floor (real 3 cm panes, extruded by transform)
    for sy in (-1.0, 1.0):
        b.mesh("pool_glass_wall", PM["pane"], MAT["poolglass"], *ctr(length / 2.0, sy * 348.5, -68.75), yaw,
               length / 100.0, 1.0, 1.185, no_shadow=True)
    for lx in (1.5, length - 1.5):
        b.mesh("pool_glass_end", PM["pane"], MAT["poolglass"], *ctr(lx, 0.0, -68.75), yaw + 90.0,
               6.92, 1.0, 1.185, no_shadow=True)
    b.mesh("pool_glass_floor", PM["glass_slab"], MAT["poolglass"], *ctr(length / 2.0, 0.0, -129.5), yaw,
           (length - 4.0) / 100.0, 6.92, 1.0, no_shadow=True)
    b.mesh("pool_water", PM["clad_box"], MAT["water"], *ctr(length / 2.0, 0.0, -69.75), yaw,
           (length - 32.0) / 100.0, 6.84, 1.155, no_shadow=True)
    # coping on the edge beams
    for sy in (-1.0, 1.0):
        b.mesh("pool_coping", PM["coping"], MAT["stone"], *ctr(length / 2.0, sy * 357.0, -4.5), yaw,
               length / 100.0, 1.0, 1.0)
        b.mesh("pool_edge_beam", PM["edge_beam"], MAT["dark"], *ctr(length / 2.0, sy * 357.0, -20.25), yaw,
               length / 100.0, 1.0, 1.0)
    for lx in (7.0, length - 7.0):
        b.mesh("pool_coping_end", PM["coping"], MAT["stone"], *ctr(lx, 0.0, -4.5), yaw + 90.0, 7.0, 1.0, 1.0)
    # cross beams under the glass floor
    lx = 120.0
    while lx <= length - 120.0:
        b.mesh("crossbeam", MESHES["SM_Pskx_Crossbeam"], MAT["dark"], *ctr(lx, 0.0, -137.5), yaw)
        count("crossbeam")
        lx += 250.0
    # LED strips inside the walls, warm pucks under the floor
    for sy in (-1.0, 1.0):
        b.mesh("pool_led", PM["led"], MAT["glow_teal"], *ctr(length / 2.0, sy * 345.0, -120.75), yaw,
               (length - 20.0) / 100.0, 1.0, 1.0, no_shadow=True)
    for lx in (250.0, length / 2.0, length - 250.0):
        for ly in (-150.0, 150.0):
            b.mesh("puck", MESHES["SM_Pskx_Puck"], MAT["glow"], *ctr(lx, ly, -150.0), yaw, no_shadow=True)
            count("puck")
    # ladders
    for lx in (90.0, length - 90.0):
        b.mesh("ladder", MESHES["SM_Pskx_Ladder"], MAT["steel"], *ctr(lx, 0.0, 0.0), yaw)
        count("ladder")
    # spine truss
    b.mesh("spine", spine_mesh(length), MAT["dark"], ex, ey, pool_z, yaw)
    count("spine")
    # a teal point light inside the water
    point_light(f"pool_{int(round(ex))}_{int(round(ey))}", *ctr(length / 2.0, 0.0, -80.0), 30.0, 600.0, 6500.0)
    count("pool")


def plan_pools(clear, clusters):
    """Every validated pool: pairs of roofs, deck spots, span and clearance. Builds nothing; claims the boxes."""
    pairs = []
    for i in range(len(clusters)):
        for j in range(i + 1, len(clusters)):
            A, B = clusters[i], clusters[j]
            if A["label"] == B["label"]:
                continue
            d = math.hypot(B["cx"] - A["cx"], B["cy"] - A["cy"])
            if d < MIN_SPAN or d > MAX_SPAN:
                continue
            dz = abs(A["z"] - B["z"])
            if dz > MAX_DZ:
                continue
            if bbox_gap(A["bbox"], B["bbox"]) < 600.0:
                continue
            score = dz * 2.0 + abs(d - 5000.0) * 0.4 - min(A["z"], B["z"]) * 0.01
            pairs.append((score, A, B, d, dz))
    pairs.sort(key=lambda p: p[0])
    log(f"tower pairs within reach: {len(pairs)} (of {len(clusters)} flat roofs)")
    out = []
    used = []
    tried = 0
    for _score, A, B, d, dz in pairs:
        if len(out) >= MAX_POOLS or tried >= MAX_PAIRS:
            break
        if A["label"] in used or B["label"] in used:
            continue
        tried += 1
        ux, uy = (B["cx"] - A["cx"]) / d, (B["cy"] - A["cy"]) / d
        yaw = math.degrees(math.atan2(uy, ux))
        pool_z = max(A["z"], B["z"]) + POOL_LIFT
        run_a = stair_run(pool_z, A["z"])
        run_b = stair_run(pool_z, B["z"])
        sa = deck_spot(clear, A, (ux, uy), yaw, run_a)
        if sa is None:
            SKIPPED[0] += 1
            log(f"skip pair {A['label']} / {B['label']}: no clear deck spot on {A['label']}")
            continue
        sb = deck_spot(clear, B, (-ux, -uy), yaw + 180.0, run_b)
        if sb is None:
            SKIPPED[0] += 1
            log(f"skip pair {A['label']} / {B['label']}: no clear deck spot on {B['label']}")
            continue
        length = math.hypot(sb[0] - sa[0], sb[1] - sa[1]) - 2.0 * ATTACH
        if length < MIN_POOL or length > MAX_POOL:
            SKIPPED[0] += 1
            log(f"skip pair {A['label']} / {B['label']}: pool span {length:.0f} cm out of range")
            continue
        ok, why = corridor_ok(clear, A, B, A["cx"], A["cy"], B["cx"], B["cy"], pool_z)
        if not ok:
            SKIPPED[0] += 1
            log(f"skip pair {A['label']} / {B['label']}: span blocked ({why})")
            continue
        ex, ey = sa[0] + ux * ATTACH, sa[1] + uy * ATTACH
        boxes = []
        for (cl, spot, run, yy) in ((A, sa, run_a, yaw), (B, sb, run_b, yaw + 180.0)):
            pb = rect_aabb_pts(spot[0], spot[1], yy, deck_rect(run))
            boxes.append((f"deck {cl['label']}", pb + (cl["z"] + 1.0, pool_z + 300.0), 50.0))
        pp = rect_aabb_pts(ex, ey, yaw, (0.0, length, -364.0, 364.0))
        boxes.append(("pool span", pp + (pool_z - 210.0, pool_z + 12.0), MARGIN))
        blocked = False
        for (what, box, margin) in boxes:
            if not clear.is_clear(box[0], box[1], box[2], box[3], box[4], box[5], margin=margin,
                                  what=f"pair {A['label']} / {B['label']}: {what}"):
                SKIPPED[0] += 1
                blocked = True
                break
        if blocked:
            continue
        good = True
        for (cl, spot, run, yy) in ((A, sa, run_a, yaw), (B, sb, run_b, yaw + 180.0)):
            ok, bad = support_ok(clear, cl, spot[0], spot[1], yy, deck_rect(run), step=150.0)
            if not ok:
                SKIPPED[0] += 1
                log(f"skip pair {A['label']} / {B['label']}: {cl['label']} deck edge not supported at "
                    f"({bad[0]:.0f},{bad[1]:.0f})")
                good = False
                break
        if not good:
            continue
        for (_what, box, _m) in boxes:
            clear.claim(box[0], box[1], box[2], box[3], box[4], box[5])
        used += [A["label"], B["label"]]
        out.append({"A": A, "B": B, "sa": sa, "sb": sb, "length": length, "pool_z": pool_z, "yaw": yaw,
                    "run_a": run_a, "run_b": run_b, "ex": ex, "ey": ey, "dz": dz})
        log(f"pool {len(out)}: {A['label']} (z {A['z']:.0f}) <-> {B['label']} (z {B['z']:.0f}): "
            f"{length / 100:.1f} m span, deck z {pool_z:.0f}, roofs {dz / 100:.1f} m apart")
    return out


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
    PARTS.update(build_meshes())
    clusters = scan(clear)
    pools = plan_pools(clear, clusters)
    b = Batch()
    for idx, pool in enumerate(pools):
        build_deck(b, pool["sa"][0], pool["sa"][1], pool["A"]["z"], pool["pool_z"], pool["yaw"],
                   pool["run_a"], idx * 2)
        build_deck(b, pool["sb"][0], pool["sb"][1], pool["B"]["z"], pool["pool_z"], pool["yaw"] + 180.0,
                   pool["run_b"], idx * 2 + 1)
        build_pool(b, pool["ex"], pool["ey"], pool["length"], pool["pool_z"], pool["yaw"])
    b.flush()
    log(f"pools built: {len(pools)} of up to {MAX_POOLS}")
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(placed.items())) or "nothing"))
    log(f"skipped {SKIPPED[0]} pairs; {LIGHTS[0]} lights")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-2000:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
