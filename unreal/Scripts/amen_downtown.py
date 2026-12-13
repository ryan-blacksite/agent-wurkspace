"""amen_downtown: Downtown rooftop pools, sky gardens and roof cabanas on the real buildings (job 298).

SWARM.md job 298, word for word:
"Downtown residential and real buildings (bldk_, entx_, hqk_ copies): rooftop pools, sky gardens, roof cabanas."
Label prefix amdtx_, folder City/Amenities/Downtown, needs jobs 23 and 265 (PC run order).

Ryan's apartment rule (Dec 13, top of SWARM.md): "Apartments can't be normal apartments... they have to be fucking
awesome to explore and have absurd amenities like lagunas/wave pools with beaches and water parks (that the user can
actually go on). all the ridiculous amenities of the top societies in the world. And everything beautiful! LFG"
Same add-only rule: keep every built apartment and add the amenities on top of them. Slides people can actually
ride are the PC's ride system, job 290; this job builds no slides and no lazy rivers on small downtown roofs, so
it writes no Rides JSON.

Apartment-amenity rules (SWARM.md 290-299) as they apply here:
- Additions only. Destroy only amdtx_ first. Never destroy, move, hide or re-material another job's actors.
  Removes: nothing.
- Water that reads as water: the city's water material (M_PLZ_Water, else M_Bay_Water), tiled inner pool faces,
  stone coping strips round an open basin (never water buried in a solid deck), entry steps at the west end of
  each pool with the water surface below the coping.
- Rooftop pools only on flat free roofs at least 15 m x 15 m (the pool venue is 25 x 17 m), found the way
  city_rooftops.py finds roofs, 4 m from rooftop plant (rtopx_), cranes, helipads and hatches, never on Ryan's
  tower (the scan area is the downtown grid west of the Paseo, outside the protected tower rectangle, and the
  clearance check blocks that rectangle anyway).
- No people, no real brands, no browns. Meshes built at run time the way hang_rooftops.py builds them; no
  engine cubes.

Where the roofs are (nothing guessed):
- Only the real buildings this job names: bldk_, entx_ and hqk_ copies. A roof point counts only when the
  downward trace hits that building's own "_rooftop" slab (building_kit.plate / city_enterable batch the top
  slab under the key "rooftop"), exactly as city_rooftops.py and hang_rooftops.py identify it. Terrace decks,
  lawns, pergolas, pavilions and plant boxes already on a bldk_ roof read as a different actor and reject the
  spot, so nothing is ever built over them.
- One venue per roof plane (host actor + height). Every candidate centre is searched centre-out inside the
  traced flat area and must pass the 4 m clearance check (parapets, plant, stair headhouses and rtopx_ plant all
  block) and a dense trace grid over the whole venue (every sample on the same host slab at the one height)
  before anything is built there. The venue box is then claimed, so venues cannot pile up.

What each venue builds (generated meshes, instanced one actor per part across the city):
- resident pool (25 x 17 m, the biggest roofs): pavers with a dark border, glass rail, a raised stone pool with
  tiled inner faces, wide coping, entry steps, open water on a tiled floor and a steel ladder; loungers and
  side tables south of the water, umbrellas, two curtained cabanas at the west end, a drinks counter with a lit
  back-bar, bottles and stools at the east end under a lit name sign, palms in planter boxes, planters, string
  lights over the pool and warm point lights.
- sky garden (19 x 15 m down to 15 x 13 m): the same deck and rail, a pergola lounge with chairs facing the
  garden, a fire-pit cluster (sofa, lounge chairs, coffee and side tables), a dining table with chairs and an
  umbrella, a bench at the rail, planted rows with shrubs, festoon poles and string lights, a lit name sign on
  the pergola beam and warm light.
- roof cabanas (20 x 14 m down to 15 x 12 m): three curtained cabana daybeds along the back rail facing the
  deck, a row of loungers with side tables and umbrellas, palm planters at the sides, planters and a bench along
  the front rail, festoon poles with string lights to the cabana roof corners, a lit name sign on the middle
  cabana and warm light.

Run in the live editor (PC session only):
    py "Scripts/amen_downtown.py"
Log: amen_downtown.txt next to this script.
Model: Muse Ember 1.1 Free (job 298 original); photoreal pass job 484 by Muse Spark 1.3 Contributor

Photoreal pass 484 keeps every venue where and what it is, with two small fixes: the pool bar-sign
festoon posts stood inside the 600 cm sign panel's span so the panel ran through both posts (moved
just outside the panel ends, the festoon wires follow the posts), and the fallback rail glass gets a
faint warm emissive so rails still read at night if the storefront glass is ever missing on a branch.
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

P = "amdtx_"
FOLDER = "City/Amenities/Downtown"
ASSETS = "/Game/City/Amenities/Downtown"

STEP = 600.0             # scan lattice (6 m)
ROOF_MIN = 1500.0        # a roof must be at least this far above street G (15 m; the rooftop-pool rule needs a
                         # 15 m x 15 m free roof, and the smallest venue here is exactly that)
FLAT_TOL = 60.0          # support samples count as the same roof within this (cm)
FLAT_R = 320.0           # neighbour sampling radius for the flat test
FLAT_NEED = 6            # of the 8 neighbours
MARGIN = 400.0           # keep 4 m clear of rooftop plant, cranes, helipads, hatches and parapets
MAX_VENUES = 9           # one per real building, at most
MAX_LIGHTS = 30          # shadowless point lights, budget for the whole job
SEED = 29833

PALM = "/Game/Exterior/Props/SM_ext_palm"        # on main: unreal/Content/Exterior/Props/SM_ext_palm.uasset
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"      # on main: unreal/Content/Exterior/Props/SM_ext_shrub.uasset
GLASS_EXISTING = "/Game/City/Storefronts/MI/MI_SF_Glass"   # on main, used as rail glass by many jobs
WATER_Y_CANDIDATES = ("/Game/City/Plazas/M_PLZ_Water", "/Game/Bay/M_Bay_Water")   # the city's water materials

# the roof slab itself on the real buildings (city_rooftops.py's rule)
ROOF_SURFACE = re.compile(r"_rooftop(_\d+)?$")
REAL_PREFIXES = ("bldk_", "entx_", "hqk_")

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


_sds = [None]
NO_SHADOW_MATS = ("glass", "water", "glow", "flame", "coal", "bulb",
                  "bottle_amber", "bottle_green", "bottle_clear")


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
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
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


def build_materials():
    specs = {
        "stone": ("M_Amdtx_StonePale", (0.62, 0.61, 0.58), 0.65, 0.0, None),
        "stone_mid": ("M_Amdtx_StoneMid", (0.47, 0.47, 0.46), 0.70, 0.0, None),
        "dark_stone": ("M_Amdtx_DarkStone", (0.07, 0.07, 0.075), 0.35, 0.0, None),
        "white": ("M_Amdtx_White", (0.80, 0.80, 0.79), 0.45, 0.0, None),
        "black_metal": ("M_Amdtx_BlackMetal", (0.030, 0.030, 0.035), 0.40, 0.85, None),
        "steel": ("M_Amdtx_Steel", (0.56, 0.56, 0.57), 0.32, 1.0, None),
        "brass": ("M_Amdtx_Brass", (0.52, 0.40, 0.18), 0.35, 1.0, None),
        "fabric": ("M_Amdtx_FabricLight", (0.62, 0.62, 0.60), 0.92, 0.0, None),
        "slate": ("M_Amdtx_FabricSlate", (0.24, 0.27, 0.31), 0.90, 0.0, None),
        "fabric_white": ("M_Amdtx_FabricWhite", (0.82, 0.82, 0.80), 0.85, 0.0, None),
        "soil": ("M_Amdtx_Soil", (0.030, 0.030, 0.030), 0.95, 0.0, None),
        "tile": ("M_Amdtx_PoolTile", (0.30, 0.52, 0.58), 0.25, 0.0, None),
        "glow": ("M_Amdtx_GlowWarm", (1.00, 0.62, 0.28), 0.40, 0.0, 3.0),
        "flame": ("M_Amdtx_Flame", (1.00, 0.40, 0.06), 0.40, 0.0, 4.0),
        "coal": ("M_Amdtx_Coal", (0.50, 0.12, 0.02), 0.80, 0.0, 1.2),
        "bottle_amber": ("M_Amdtx_BottleAmber", (0.42, 0.20, 0.04), 0.15, 0.0, 0.4),
        "bottle_green": ("M_Amdtx_BottleGreen", (0.05, 0.20, 0.08), 0.15, 0.0, 0.4),
        "bottle_clear": ("M_Amdtx_BottleClear", (0.50, 0.55, 0.55), 0.10, 0.0, 0.3),
    }
    for key, (name, rgb, rough, metal, emit) in specs.items():
        MAT[key] = make_mat(name, rgb, rough, metal, emit)
        MAT_OK[key] = True
    # pool water: the city's own water material first, our own teal gloss only if neither is in the project
    MAT["water"] = None
    for cand in WATER_Y_CANDIDATES:
        if unreal.EditorAssetLibrary.does_asset_exist(cand):
            MAT["water"] = unreal.load_asset(cand)
            if MAT["water"] is not None:
                log(f"pool water: existing {cand}")
                break
    if MAT["water"] is None:
        MAT["water"] = make_mat("M_Amdtx_PoolWater", (0.015, 0.16, 0.24), 0.06, 0.0, 0.5)
        log("pool water: own teal gloss (no city water material found)")
    MAT_OK["water"] = True
    # rail glass: the storefronts' glass instance when it is in the project (many jobs use it as rail glass),
    # otherwise our own dark tinted glass.
    if unreal.EditorAssetLibrary.does_asset_exist(GLASS_EXISTING):
        MAT["glass"] = unreal.load_asset(GLASS_EXISTING)
        log(f"rail glass: existing {GLASS_EXISTING}")
    else:
        MAT["glass"] = make_mat("M_Amdtx_Glass", (0.03, 0.045, 0.06), 0.03, 0.4, 0.6)
        log("rail glass: own dark glass (storefront glass not found)")
    MAT_OK["glass"] = True
    MAT_OK["palm"] = unreal.EditorAssetLibrary.does_asset_exist(PALM)
    MAT_OK["shrub"] = unreal.EditorAssetLibrary.does_asset_exist(SHRUB)
    if not MAT_OK["palm"]:
        log(f"{PALM} not found: no palms")
    if not MAT_OK["shrub"]:
        log(f"{SHRUB} not found: planters get soil only")


# ------------------------------------------------------------------ generated meshes (no engine primitives)
# The raw-mesh machinery of city_rooftops.py / hang_rooftops.py, copied here (nothing is imported across jobs):
# every furniture piece is a real mesh built once from raw triangles, chamfered boxes, lathes and bars, each
# carrying one material; a piece is a few meshes placed with one transform. Local frame: base at z 0, centred
# on x 0, y 0; seating local forward is +x (the sitter faces +x, the backrest is on the -x side).
FLIP = True      # triangle winding of the generated meshes (as street_life.py / city_rooftops.py)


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
    """Raw mesh data. Each triangle keeps how it should face: ("away", point) for convex parts, ("out" / "in", axis
    point) for the walls of round parts round a vertical axis, ("dir", vector) for flat faces. oriented() turns
    every triangle to match, so the builders below need not care about winding."""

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
                mode = "away" if mode == "out" else mode    # only yaw keeps an axis vertical; tipped round parts are
            self.t.append((a + base, b + base, c + base, (mode, ref2)))    # closed and convex enough for "away"
        return self

    # -- convex parts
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

    # -- round parts round a vertical axis at (cx, cy)
    def lathe(self, cx, cy, prof, n=24, top=True, bottom=False, inner=False):
        """A smooth round wall through prof [(z, r)] bottom to top; top/bottom caps on request. inner: the wall faces
        the axis (the inside of a stack or a shroud)."""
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
        """A hollow round wall (a stool footring, a fire-pit rim): outside, inside, top and bottom rims."""
        self.lathe(cx, cy, [(z0, ro), (z1, ro)], n, top=False)
        self.lathe(cx, cy, [(z0, ri), (z1, ri)], n, top=False, inner=True)
        for j in range(n):
            a0, a1 = 2 * math.pi * j / n, 2 * math.pi * (j + 1) / n
            c0, s0, c1, s1 = math.cos(a0), math.sin(a0), math.cos(a1), math.sin(a1)
            self.quad([(cx + ri * c0, cy + ri * s0, z1), (cx + ro * c0, cy + ro * s0, z1),
                       (cx + ro * c1, cy + ro * s1, z1), (cx + ri * c1, cy + ri * s1, z1)], ("dir", (0.0, 0.0, 1.0)))
            self.quad([(cx + ri * c0, cy + ri * s0, z0), (cx + ro * c0, cy + ro * s0, z0),
                       (cx + ri * c1, cy + ri * s1, z0), (cx + ri * c1, cy + ri * s1, z0)], ("dir", (0.0, 0.0, -1.0)))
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
    """The cached SM_Amdtx_<Key> asset for a part key."""
    name = "SM_Amdtx_" + "".join(w.capitalize() for w in key.split("_"))
    if name not in MESHES:
        MESHES[name] = mesh_asset(name, md)
    return MESHES[name]


# ---- furniture meshes (local frame: base z 0, centred x/y, seating faces +x)
def tilted_box(sx, sy, sz):
    """A box centred on the origin, size sx x sy x sz (pitched by the caller via MD.add, for back cushions)."""
    return MD().box(-sx / 2, sx / 2, -sy / 2, sy / 2, -sz / 2, sz / 2, min(2.0, sx / 4.0))


def m_sofa():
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
    return [("sofa_frame", frame, "black_metal"), ("sofa_steel", steel, "steel"), ("sofa_fabric", fabric, "fabric")]


def m_lounge_chair():
    frame = MD()
    frame.box(-45, 45, -42, 42, 16, 34, 2.0)                          # seat frame
    for sy in (-42, 42):
        frame.box(-32, 30, sy - 3, sy + 3, 34, 58, 1.2)               # arms
    frame.add(MD().box(-4, 4, -42, 42, -33, 33, 1.5), (-36, 0, 62), pitch=-38.0)  # back shell, tilted
    steel = MD()
    for sx in (-36.0, 36.0):
        for sy in (-34.0, 34.0):
            steel.box(sx - 3, sx + 3, sy - 3, sy + 3, 0, 16, 0.6)
    fabric = MD()
    fabric.box(-18, 44, -38, 38, 34, 48, 3.0)                         # seat cushion
    fabric.add(tilted_box(11, 76, 56), (-27, 0, 63), pitch=-38.0)   # back cushion
    return [("chair_frame", frame, "black_metal"), ("chair_steel", steel, "steel"), ("chair_fabric", fabric, "slate")]


def m_coffee_table():
    top = MD().box(-62, 62, -31, 31, 40, 46, 1.5)
    legs = MD()
    legs.box(-54, 54, -24, 24, 12, 16, 0.6)                           # lower shelf
    for sx in (-50.0, 50.0):
        for sy in (-20.0, 20.0):
            legs.box(sx - 2.5, sx + 2.5, sy - 2.5, sy + 2.5, 0, 40, 0.4)
    return [("ctable_top", top, "stone"), ("ctable_frame", legs, "black_metal")]


def m_side_table():
    top = MD().cyl(0.0, 0.0, 52, 57, 30, 24)
    stem = MD().cyl(0.0, 0.0, 6, 52, 4, 16).cyl(0.0, 0.0, 0, 6, 19, 24)
    return [("stable_top", top, "stone"), ("stable_stem", stem, "black_metal")]


def m_dining_table():
    top = MD().cyl(0.0, 0.0, 72, 78, 58, 32)
    ped = MD().lathe(0.0, 0.0, [(0.0, 27.0), (5.0, 27.0), (8.0, 12.0), (62.0, 9.0), (70.0, 14.0)], 24, top=True)
    return [("dtable_top", top, "white"), ("dtable_ped", ped, "black_metal")]


def m_dining_chair():
    fabric = MD()
    fabric.box(-22, 22, -22, 22, 44, 50, 2.5)                         # seat
    fabric.add(tilted_box(8, 42, 50), (-25, 0, 72), pitch=-10.0)  # backrest
    steel = MD()
    for sx in (-18.0, 18.0):
        for sy in (-18.0, 18.0):
            steel.box(sx - 2, sx + 2, sy - 2, sy + 2, 0, 44, 0.4)
    return [("dchair_fabric", fabric, "slate"), ("dchair_steel", steel, "steel")]


def m_stool():
    metal = MD()
    metal.cyl(0.0, 0.0, 7, 76, 4.5, 16)                              # stem, base to seat underside
    metal.cyl(0.0, 0.0, 0, 7, 24, 24)                                 # base disc
    metal.tube(0.0, 0.0, 27, 31, 18, 15.5, 24)                        # footring
    for a in (0.0, 90.0, 180.0, 270.0):                               # spokes tying the ring to the stem
        r = math.radians(a)
        metal.bar((0.0, 0.0, 29.0), (16 * math.cos(r), 16 * math.sin(r), 29.0), 3.0)
    seat = MD().cyl(0.0, 0.0, 76, 84, 21, 24)
    back = MD()
    back.add(tilted_box(6, 40, 24), (-20, 0, 95), pitch=-8.0)         # low backrest on the -x side
    back.bar((-19.0, -14.0, 84.0), (-21.0, -12.0, 92.0), 3.0)         # its two supports from the seat edge
    back.bar((-19.0, 14.0, 84.0), (-21.0, 12.0, 92.0), 3.0)
    return [("stool_metal", metal, "black_metal"), ("stool_seat", seat, "fabric"), ("stool_back", back, "black_metal")]


def m_bar_counter(ln):
    body = MD()
    body.box(-35, 35, -ln / 2, ln / 2, 8, 104, 2.0)                   # dark-metal body
    body.box(-30, 30, -ln / 2 + 6, ln / 2 - 6, 0, 8, 0.8)             # kick recess
    fins = MD()
    y = -ln / 2 + 24
    while y <= ln / 2 - 24:                                           # vertical fins proud of the front (+x)
        fins.box(35, 40, y - 3, y + 3, 10, 100, 0.6)
        y += 18.0
    fins.box(38, 44, -ln / 2 + 10, ln / 2 - 10, 22, 27, 0.8)           # footrail
    top = MD().box(-46, 46, -ln / 2 - 6, ln / 2 + 6, 104, 111, 1.5)   # stone top, overhang both faces
    return [(f"bar_body{int(ln)}", body, "black_metal"), (f"bar_fins{int(ln)}", fins, "steel"),
            (f"bar_top{int(ln)}", top, "stone")]


def m_back_bar(ln):
    frame = MD()
    for sy in (-1.0, 1.0):                                            # end panels
        frame.box(-20, 20, sy * (ln / 2 - 5) - 5, sy * (ln / 2 - 5) + 5, 0, 212, 1.5)
    frame.box(-20, -16, -ln / 2, ln / 2, 0, 212, 0.8)                 # back panel
    frame.box(-20, 20, -ln / 2, ln / 2, 206, 214, 1.2)                # top
    shelves = MD()
    for z in (58, 108, 158):                                          # three bottle shelves
        shelves.box(-16, 17, -ln / 2 + 6, ln / 2 - 6, z, z + 4, 0.6)
    strip = MD().box(14, 17, -ln / 2 + 10, ln / 2 - 10, 196, 199, 0.5)   # warm strip under the top
    return [(f"back_frame{int(ln)}", frame, "black_metal"), (f"back_shelf{int(ln)}", shelves, "dark_stone"),
            (f"back_strip{int(ln)}", strip, "glow")]


def m_bottle():
    prof = [(0.0, 4.2), (20.0, 4.2), (24.0, 3.4), (29.0, 1.5), (32.0, 1.3)]
    return [("bottle", MD().lathe(0.0, 0.0, prof, 12, top=True), None)]   # material set per batch below


def m_pergola(span_y, span_x):
    posts = MD()
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            posts.box(sx * span_x / 2 - 7, sx * span_x / 2 + 7, sy * span_y / 2 - 7, sy * span_y / 2 + 7, 0, 282, 1.2)
    beams = MD()
    for sy in (-1.0, 1.0):                                            # front/back beams along x (full width)
        beams.box(-span_x / 2 - 10, span_x / 2 + 10, sy * span_y / 2 - 8, sy * span_y / 2 + 8, 272, 290, 1.2)
    for sx in (-1.0, 1.0):                                            # side beams along y, butted between the front/back
        beams.box(sx * span_x / 2 - 8, sx * span_x / 2 + 8, -span_y / 2 + 8, span_y / 2 - 8, 272, 290, 1.2)
    slats = MD()
    x = -span_x / 2 - 6
    while x <= span_x / 2 + 6:                                        # slats across x, gaps between
        slats.box(x, x + 9, -span_y / 2 - 14, span_y / 2 + 14, 290, 298, 0.8)
        x += 34.0
    return [(f"perg_post{int(span_x)}x{int(span_y)}", posts, "black_metal"),
            (f"perg_beam{int(span_x)}x{int(span_y)}", beams, "black_metal"),
            (f"perg_slat{int(span_x)}x{int(span_y)}", slats, "dark_stone")]


def m_umbrella():
    base = MD().cyl(0.0, 0.0, 0, 10, 27, 24)
    pole = MD().cyl(0.0, 0.0, 8, 240, 3.2, 12)
    canopy = MD().lathe(0.0, 0.0, [(230.0, 176.0), (242.0, 122.0), (252.0, 62.0), (260.0, 10.0)], 12, top=True)
    canopy.cyl(0.0, 0.0, 258, 270, 2.2, 8)
    return [("umb_base", base, "dark_stone"), ("umb_pole", pole, "steel"), ("umb_canopy", canopy, "fabric_white")]


def m_planter_long(ln=240):
    stone = MD().box(-ln / 2, ln / 2, -27, 27, 0, 52, 2.0)
    cope = MD()
    cope.box(-ln / 2 - 3, ln / 2 + 3, -33, -27, 52, 58, 0.8)
    cope.box(-ln / 2 - 3, ln / 2 + 3, 27, 33, 52, 58, 0.8)
    cope.box(-ln / 2 - 3, -ln / 2 + 3, -27, 27, 52, 58, 0.8)
    cope.box(ln / 2 - 3, ln / 2 + 3, -27, 27, 52, 58, 0.8)
    soil = MD().box(-ln / 2 + 4, ln / 2 - 4, -23, 23, 48, 54, 0.5)
    return [("planter_stone", stone, "stone_mid"), ("planter_cope", cope, "stone"),
            ("planter_soil", soil, "soil")]


def m_planter_box(s=95):
    stone = MD().box(-s / 2, s / 2, -s / 2, s / 2, 0, 52, 2.0)
    cope = MD()
    cope.box(-s / 2 - 3, s / 2 + 3, -s / 2 - 3, -s / 2 + 3, 52, 58, 0.8)
    cope.box(-s / 2 - 3, s / 2 + 3, s / 2 - 3, s / 2 + 3, 52, 58, 0.8)
    cope.box(-s / 2 - 3, -s / 2 + 3, -s / 2 + 3, s / 2 - 3, 52, 58, 0.8)
    cope.box(s / 2 - 3, s / 2 + 3, -s / 2 + 3, s / 2 - 3, 52, 58, 0.8)
    soil = MD().box(-s / 2 + 5, s / 2 - 5, -s / 2 + 5, s / 2 - 5, 48, 54, 0.5)
    return [("pbox_stone", stone, "stone_mid"), ("pbox_cope", cope, "stone"), ("pbox_soil", soil, "soil")]


def m_fire_pit():
    bowl = MD().lathe(0.0, 0.0, [(0.0, 32.0), (8.0, 36.0), (30.0, 52.0), (40.0, 58.0)], 28, top=False, bottom=True)
    rim = MD().tube(0.0, 0.0, 38, 44, 62, 55, 28)                     # brass rim
    coals = MD().cyl(0.0, 0.0, 18, 34, 54, 24)                        # fills the bowl, plugs the see-through ring
    logs = MD()
    for a in (15.0, 75.0, 135.0):
        r = math.radians(a)
        logs.bar((-34 * math.cos(r), -34 * math.sin(r), 36.0), (34 * math.cos(r), 34 * math.sin(r), 38.0), 9.0)
    flame = MD().lathe(0.0, 0.0, [(34.0, 24.0), (46.0, 15.0), (62.0, 7.0), (78.0, 1.5)], 16, top=False)
    return [("fire_bowl", bowl, "black_metal"), ("fire_rim", rim, "brass"), ("fire_coal", coals, "coal"),
            ("fire_logs", logs, "dark_stone"), ("fire_flame", flame, "flame")]


def m_lounger():
    frame = MD()
    frame.box(-92, 92, -32, 32, 22, 30, 1.2)                          # white frame deck
    for sx in (-78.0, 78.0):
        for sy in (-26.0, 26.0):
            frame.box(sx - 4, sx + 4, sy - 4, sy + 4, 0, 22, 0.6)
    fabric = MD()
    fabric.box(-90, 90, -29, 29, 30, 39, 2.5)                         # mattress
    fabric.add(tilted_box(58, 54, 9), (-66, 0, 54), pitch=-32.0)  # raised head section
    fabric.box(-88, -62, -17, 17, 39, 47, 2.5)                        # pillow, flat at the head end
    return [("lounge_frame", frame, "white"), ("lounge_fabric", fabric, "fabric_white")]


def m_cabana():
    posts = MD()
    for sx in (-112.0, 112.0):
        for sy in (-86.0, 86.0):
            posts.box(sx - 4, sx + 4, sy - 4, sy + 4, 0, 232, 0.8)
    roof = MD().box(-128, 128, -102, 102, 232, 240, 3.0)
    curtains = MD()
    curtains.box(-114, -110, -86, 86, 24, 230, 0.5)                   # back curtain (-x)
    curtains.box(-114, 40, 82, 86, 24, 230, 0.5)                      # side curtain (+y, partial)
    bed = MD()
    bed.box(-98, 98, -72, 72, 18, 30, 1.5)                            # daybed base
    matt = MD().box(-94, 94, -68, 68, 30, 43, 3.0)
    matt.box(-92, -58, -30, -4, 43, 52, 2.5)                          # pillows at the head (-x)
    matt.box(-92, -58, 4, 30, 43, 52, 2.5)
    return [("cab_post", posts, "black_metal"), ("cab_roof", roof, "fabric_white"),
            ("cab_curtain", curtains, "slate"), ("cab_bed", bed, "white"), ("cab_matt", matt, "fabric")]


def m_bench(ln=200):
    top = MD().box(-20, 20, -ln / 2, ln / 2, 42, 49, 1.5)
    legs = MD()
    for sy in (-1.0, 1.0):
        legs.box(-16, 16, sy * (ln / 2 - 22) - 7, sy * (ln / 2 - 22) + 7, 0, 42, 1.0)
    return [("bench_top", top, "stone"), ("bench_leg", legs, "black_metal")]


def m_sign_panel(ln):
    return [(f"sign{int(ln)}", MD().box(-3, 3, -ln / 2, ln / 2, -32, 64, 0.8), "dark_stone")]


def m_festoon_pole():
    return [("fpole", MD().cyl(0.0, 0.0, 0, 6, 16, 16).cyl(0.0, 0.0, 6, 312, 3.6, 12).cyl(0.0, 0.0, 306, 318, 6, 12), "black_metal")]


def m_bulb():
    bulb = MD().lathe(0.0, 0.0, [(0.0, 1.2), (3.0, 4.4), (7.0, 4.8), (11.0, 2.6), (13.0, 1.2)], 10, top=False)
    return [("bulb", bulb, "glow")]


def m_deck(w, d):
    """Pavers (110 cm module, 2 cm joints, 5 cm thick) and a dark border strip, for a w x d venue."""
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
    for (qx, qy) in corners:                                          # corner caps butt the rail segments edge to edge
        top_rail.box(qx - 4, qx + 4, qy - 4, qy + 4, 106, 113, 0.8)
    return [(f"rail_post{int(w)}x{int(d)}", posts, "black_metal"), (f"rail_glass{int(w)}x{int(d)}", glass, "glass"),
            (f"rail_shoe{int(w)}x{int(d)}", shoe, "black_metal"), (f"rail_top{int(w)}x{int(d)}", top_rail, "steel")]


def m_pool(w=1300, d=620):
    """Raised pool: perimeter walls in pale stone, tiled inner faces, wide coping strips round an open centre,
    entry steps at the west end, water slab top below the coping (the water shows; nothing is buried in a
    solid deck)."""
    t = 26.0
    walls = MD()
    walls.box(-w / 2, w / 2, -d / 2, -d / 2 + t, 0, 42, 1.5)
    walls.box(-w / 2, w / 2, d / 2 - t, d / 2, 0, 42, 1.5)
    walls.box(-w / 2, -w / 2 + t, -d / 2 + t, d / 2 - t, 0, 42, 1.5)
    walls.box(w / 2 - t, w / 2, -d / 2 + t, d / 2 - t, 0, 42, 1.5)
    inner = MD()
    it = 3.0
    inner.box(-w / 2 + t, w / 2 - t, -d / 2 + t, -d / 2 + t + it, 0, 42, 0.3)
    inner.box(-w / 2 + t, w / 2 - t, d / 2 - t - it, d / 2 - t, 0, 42, 0.3)
    inner.box(w / 2 - t - it, w / 2 - t, -d / 2 + t, d / 2 - t, 0, 42, 0.3)
    # no inner strip on the west end: the entry steps stand there instead
    coping = MD()
    cw = 40.0
    coping.box(-w / 2 - 6, w / 2 + 6, -d / 2 - 6, -d / 2 - 6 + cw, 42, 49, 1.2)
    coping.box(-w / 2 - 6, w / 2 + 6, d / 2 + 6 - cw, d / 2 + 6, 42, 49, 1.2)
    coping.box(-w / 2 - 6, -w / 2 - 6 + cw, -d / 2 - 6 + cw, d / 2 + 6 - cw, 42, 49, 1.2)
    coping.box(w / 2 + 6 - cw, w / 2 + 6, -d / 2 - 6 + cw, d / 2 + 6 - cw, 42, 49, 1.2)
    ix0, ix1 = -w / 2 + t + it, w / 2 - t - it
    iy0, iy1 = -d / 2 + t + it, d / 2 - t - it
    steps = MD()
    steps.box(-w / 2 + t, ix0 + 90, iy0, iy1, 4, 26, 0.5)            # entry treads, descending east into the water
    steps.box(ix0 + 90, ix0 + 180, iy0, iy1, 4, 14, 0.5)
    water = MD().box(ix0 + 180, ix1, iy0, iy1, 4, 34, 0.5)
    floor = MD().box(ix0, ix1, iy0, iy1, 0, 4, 0.3)
    ladder = MD()
    for sx in (-1.0, 1.0):                                            # grab rails at the east end, over the coping
        ladder.bar((w / 2 - t - 14, sx * 24, 30.0), (w / 2 - t - 14, sx * 24, 78.0), 3.2)
        ladder.bar((w / 2 - t - 14, sx * 24, 78.0), (w / 2 - 4, sx * 24, 78.0), 3.2)
        ladder.bar((w / 2 - 4, sx * 24, 78.0), (w / 2 - 4, sx * 24, 44.0), 3.2)
    for z in (38.0, 56.0):
        ladder.bar((w / 2 - t - 14, -24, z), (w / 2 - t - 14, 24, z), 2.6)
    return [("pool_wall", walls, "stone_mid"), ("pool_inner", inner, "tile"), ("pool_cope", coping, "stone"),
            ("pool_step", steps, "tile"), ("pool_water", water, "water"), ("pool_floor", floor, "tile"),
            ("pool_ladder", ladder, "steel")]


PARTS = {}


def build_pieces():
    """Every piece's meshes, as {piece: [(part key, mesh, material key)]}; bottle parts carry no material here
    (they are queued per colour at the back bars)."""
    specs = {
        "sofa": m_sofa(), "lounge_chair": m_lounge_chair(), "coffee_table": m_coffee_table(),
        "side_table": m_side_table(), "dining_table": m_dining_table(), "dining_chair": m_dining_chair(),
        "stool": m_stool(), "umbrella": m_umbrella(), "planter_long": m_planter_long(),
        "planter_box": m_planter_box(), "fire_pit": m_fire_pit(), "lounger": m_lounger(),
        "cabana": m_cabana(), "bench": m_bench(), "festoon_pole": m_festoon_pole(), "bulb": m_bulb(),
        "pool": m_pool(),
    }
    specs["bar600"] = m_bar_counter(600.0)
    specs["backbar600"] = m_back_bar(600.0)
    specs["pergola700x520"] = m_pergola(520.0, 700.0)
    for ln in (300.0, 420.0, 600.0):
        specs[f"sign{int(ln)}"] = m_sign_panel(ln)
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


# ------------------------------------------------------------------ venue frame
class Venue:
    """One roof venue: a local rect (w along local x, d along local y) placed at (cx, cy, zroof) and turned by
    yaw (0 or 90 only, so the world box stays axis-aligned for the clearance check). Deck top is zroof+5
    (pavers 0..5 over the roof slab); furniture stands on the paver tops. All layout coordinates in the
    builders below are venue-local; Venue.W turns them into world coords."""

    def __init__(self, b, cx, cy, zroof, yaw):
        self.b = b
        self.cx, self.cy, self.zroof, self.yaw = cx, cy, zroof, yaw
        self.z = zroof + 5.0

    def W(self, lx, ly):
        return local(self.cx, self.cy, self.yaw, lx, ly)

    def put(self, piece, lx, ly, dyaw=0.0, s=1.0, zoff=0.0):
        wx, wy = self.W(lx, ly)
        place(self.b, piece, wx, wy, self.z + zoff, self.yaw + dyaw, s)

    def offset(self, lx, ly, dx, dy, dyaw):
        """World point of a local offset (dx, dy) from venue-local (lx, ly), the piece itself turned dyaw."""
        wx, wy = self.W(lx, ly)
        return local(wx, wy, self.yaw + dyaw, dx, dy)

    def shrub(self, lx, ly, s, zoff=54.0):
        wx, wy = self.W(lx, ly)
        place_shrub(self.b, wx, wy, self.z + zoff, s)

    def palm(self, lx, ly, s, zoff=54.0):
        wx, wy = self.W(lx, ly)
        place_palm(self.b, wx, wy, self.z + zoff, s)

    def deck_rail(self, w, d):
        for key, sm, mk in deck_meshes(w, d):
            self.b.mesh(key, sm, MAT[mk], self.cx, self.cy, self.zroof, self.yaw, 1.0,
                        no_shadow=(mk in NO_SHADOW_MATS))
        count("deck")
        for key, sm, mk in rail_meshes(w, d):
            self.b.mesh(key, sm, MAT[mk], self.cx, self.cy, self.z, self.yaw, 1.0,
                        no_shadow=(mk in NO_SHADOW_MATS))
        count("rail")

    def light(self, label, lx, ly, lz, cd, radius, temp=2700.0):
        wx, wy = self.W(lx, ly)
        point_light(label, wx, wy, self.zroof + lz, cd, radius, temp)

    def text(self, label, text, lx, ly, lz, dyaw, size):
        wx, wy = self.W(lx, ly)
        spawn_text(label, text, wx, wy, self.zroof + lz, self.yaw + dyaw, size)

    def bottles(self, lx, ly, dyaw, ln, shelf_z, rng):
        """A row of lit bottles on one back-bar shelf. The shelf runs along the bar piece's local y."""
        n = max(4, int(ln // 55))
        sm = PARTS["bottle"][0][1]
        for i in range(n):
            off = -ln / 2 + 40 + (ln - 80) * (i + 0.5) / n + rng.uniform(-6, 6)
            wx, wy = self.offset(lx, ly, 2, off, dyaw)
            mk = BOTTLE_MATS[rng.randrange(3)]
            self.b.mesh("bottle", sm, MAT[mk], wx, wy, self.z + shelf_z + 4, self.yaw + dyaw,
                        rng.uniform(0.9, 1.1), no_shadow=True)
        count("bottle_row", n)

    def wire(self, runs, idx):
        """Festoon wires between venue-local points (lx, ly, lz rel. the roof slab): sagging bars in one mesh
        (placed at the venue origin with the venue yaw) plus a glowing bulb at each intermediate point."""
        wires = MD()
        for p0, p1 in runs:
            steps = max(4, int(math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / 60.0))
            prev = p0
            for i in range(1, steps + 1):
                t = i / float(steps)
                p = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
                     p0[2] + (p1[2] - p0[2]) * t - 55 * 4 * t * (1 - t))
                wires.bar(prev, p, 1.1)
                if i < steps:
                    wx, wy = self.W(p[0], p[1])
                    self.b.mesh("bulb", PARTS["bulb"][0][1], MAT["glow"], wx, wy, self.zroof + p[2] - 13,
                                0.0, 1.0, no_shadow=True)
                    count("bulb")
                prev = p
        if not wires.t:
            return
        key = f"wire{idx}"
        sm = mesh_asset(f"SM_Amdtx_Wire{idx}", wires)
        MESHES[f"SM_Amdtx_Wire{idx}"] = sm
        self.b.mesh(key, sm, MAT["black_metal"], self.cx, self.cy, self.zroof, self.yaw, 1.0, no_shadow=True)
        count("wire_run")


def planter_row(v, lx0, ly0, lx1, ly1, n, rng):
    """Long planters from venue-local (lx0, ly0) to (lx1, ly1) (axis-aligned runs), shrubs on the soil."""
    dx, dy = lx1 - lx0, ly1 - ly0
    dyaw = 0.0 if abs(dy) < 1 else 90.0
    for i in range(n):
        t = (i + 0.5) / n
        x, y = lx0 + dx * t, ly0 + dy * t
        v.put("planter_long", x, y, dyaw)
        for off in (-70.0, 0.0, 70.0):        # three shrubs on the 240 cm planter's soil, whatever the run length
            if dyaw == 0.0:
                v.shrub(x + off, y, rng.uniform(0.48, 0.60))
            else:
                v.shrub(x, y + off, rng.uniform(0.48, 0.60))


# ------------------------------------------------------------------ venue layouts
# Local venue frame: the long side runs along local x. The bay (+x world when yaw is 0) is the view the
# pool bar and the cabana fronts are turned to wherever the roof allows the venue to turn.
POOL_NAMES = ["RESIDENTS' POOL", "AZURE POOL DECK", "SKYLINE POOL CLUB"]
SKY_NAMES = ["SKY GARDEN", "THE ROOF GARDEN", "GARDEN RESIDENTS"]
CABANA_NAMES = ["ROOF CABANAS", "THE CABANA DECK"]


def building_name(label):
    """The REAL_BUILDINGS name for the block inside a label like hqk_bn2_rooftop ('' when there is none)."""
    m = re.search(r"_([a-d][ns]\d)_", label.lower())
    if not m:
        return ""
    tag = m.group(1)
    block = f"{tag[0].upper()}-{tag[1:].upper()}"
    return CP.REAL_BUILDINGS.get(block, {}).get("name", "")


def venue_name(cluster, kind, idx):
    bname = building_name(cluster["label"])
    if kind == "pool":
        cand = f"{bname} POOL" if bname else ""
        return cand if 0 < len(cand) <= 19 else POOL_NAMES[idx % len(POOL_NAMES)]
    if kind == "sky":
        cand = f"{bname} SKY GARDEN" if bname else ""
        return cand if 0 < len(cand) <= 16 else SKY_NAMES[idx % len(SKY_NAMES)]
    cand = f"{bname} CABANAS" if bname else ""
    return cand if 0 < len(cand) <= 14 else CABANA_NAMES[idx % len(CABANA_NAMES)]


def build_pool(v, w, d, idx, name):
    """Resident pool, 25 x 17 m: pool with cabanas west and a drinks counter east, loungers south."""
    rng = random.Random(SEED + idx * 167)
    v.deck_rail(w, d)
    pool_cx, pool_cy = -150.0, 170.0
    v.put("pool", pool_cx, pool_cy)
    # loungers south of the pool, heads south, feet to the water; side tables between
    for i in range(5):
        lx = pool_cx - 560 + i * 280
        v.put("lounger", lx, pool_cy - 520, 90.0)
        if i < 4:
            v.put("side_table", lx + 140, pool_cy - 520)
    for ux in (pool_cx - 420, pool_cx + 140):
        v.put("umbrella", ux, pool_cy - 690)
    # two cabanas at the west end, open fronts (+x) to the pool, clear of the pool coping
    for oy in (-320, 320):
        v.put("cabana", -w / 2 + 230, pool_cy + oy, 0.0)
    # drinks counter at the east end facing west (90 cm working gap behind it), stools on its west side,
    # sign above and behind it between two festoon posts (posts stand just outside the 600 cm panel's
    # ends so the panel hangs between them instead of running through them), its face -x toward the pool
    v.put("backbar600", w / 2 - 82, pool_cy, 180.0)
    v.put("bar600", w / 2 - 240, pool_cy, 180.0)
    for i in range(4):
        v.put("stool", w / 2 - 355, pool_cy - 195 + i * 130, 0.0)
    for sz_ in (62, 112, 162):
        v.bottles(w / 2 - 82, pool_cy, 180.0, 600.0, sz_, rng)
    for oy in (-335, 335):
        v.put("festoon_pole", w / 2 - 160, pool_cy + oy)
    v.put("sign600", w / 2 - 160, pool_cy, 0.0, 1.0, 252.0)
    v.text(f"sign{idx}", name, w / 2 - 166, pool_cy, 268, 180.0, 44.0)
    v.light(f"poolbar{idx}", w / 2 - 320, pool_cy, 230, 70.0, 800.0, 2800.0)
    v.light(f"pool{idx}a", pool_cx - 380, pool_cy, 265, 55.0, 900.0, 2800.0)
    v.light(f"pool{idx}b", pool_cx + 380, pool_cy, 265, 55.0, 900.0, 2800.0)
    # palms in planter boxes at the east corners, planters along the south rail
    for py_ in (pool_cy + 390, -d / 2 + 270):
        v.put("planter_box", w / 2 - 330, py_)
        v.palm(w / 2 - 330, py_, 0.55, 52.0)
    planter_row(v, -w / 2 + 330, -d / 2 + 105, w / 2 - 330, -d / 2 + 105, 2, rng)
    # string lights over the pool: festoon poles at the pool corners, runs along both long sides and the west end
    pole_pts = []
    for (px_, py_) in ((pool_cx - 700, pool_cy + 420), (pool_cx + 700, pool_cy + 420),
                       (pool_cx - 700, pool_cy - 420), (pool_cx + 700, pool_cy - 420)):
        v.put("festoon_pole", px_, py_)
        pole_pts.append((px_, py_, 317))
    v.wire([(pole_pts[0], pole_pts[1]), (pole_pts[2], pole_pts[3]), (pole_pts[0], pole_pts[2])], idx)


def build_sky(v, w, d, idx, name):
    """Sky garden: pergola lounge north-west, fire-pit cluster centre, dining north-east, bench at the east
    rail, planted rows, string lights from the pergola posts to festoon poles."""
    rng = random.Random(SEED + idx * 149)
    v.deck_rail(w, d)
    px, py = -w / 2 + 470, d / 2 - 380                     # pergola centre, north-west
    v.put("pergola700x520", px, py)
    # two lounge chairs under the pergola facing east into the garden, a side table between them
    v.put("lounge_chair", px - 90, py - 85, 0.0)
    v.put("lounge_chair", px - 90, py + 85, 0.0)
    v.put("side_table", px - 90, py)
    # lit name sign on the pergola's east beam face, facing east into the garden
    v.put("sign420", px + 362, py, 0.0, 1.0, 248.0)
    v.text(f"sign{idx}", name, px + 368, py, 264, 0.0, 38.0)
    v.light(f"pergola{idx}", px, py, 240, 45.0, 800.0, 2700.0)
    # fire-pit cluster centre-south: sofa west facing east, chairs east facing west, tables between
    fx, fy = w * 0.08, -d * 0.08
    v.put("fire_pit", fx, fy)
    v.put("sofa", fx - 260, fy, 0.0)
    v.put("coffee_table", fx - 140, fy)
    v.put("lounge_chair", fx + 240, fy - 185, 180.0)
    v.put("lounge_chair", fx + 240, fy + 185, 180.0)
    v.put("side_table", fx - 260, fy + 170)
    v.put("side_table", fx + 260, fy)
    v.light(f"fire{idx}", fx, fy, 115, 65.0, 700.0, 2200.0)
    # dining table north-east with chairs facing it, umbrella pole north-west of the table clear of the planters
    tx_, ty_ = w / 2 - 330, d * 0.26
    v.put("dining_table", tx_, ty_)
    for a in (40.0, 140.0, 220.0, 320.0):
        v.put("dining_chair", tx_ + 108 * math.cos(math.radians(a)), ty_ + 108 * math.sin(math.radians(a)), a + 180.0)
    v.put("umbrella", tx_ - 190, ty_ + 120)
    v.light(f"dining{idx}", tx_, ty_, 220, 35.0, 700.0, 2700.0)
    # bench along the east rail facing the view, south of the fire cluster
    v.put("bench", w / 2 - 175, -d / 2 + 260, 0.0)
    # planting: north rail row and a west-edge row south of the pergola
    planter_row(v, -w / 2 + 330, d / 2 - 105, w / 2 - 330, d / 2 - 105, 2, rng)
    planter_row(v, -w / 2 + 105, -d / 2 + 330, -w / 2 + 105, -90, 1, rng)
    # string lights: pergola south-east post to the west pole, along the south side to the east pole, then to the pergola north-east post
    west_pole = (-w / 2 + 210, -d * 0.05, 317)
    south_pole = (w * 0.18, -d / 2 + 210, 317)
    east_pole = (w / 2 - 210, -d * 0.05, 317)
    for (pxx, pyy, _pz) in (west_pole, south_pole, east_pole):
        v.put("festoon_pole", pxx, pyy)
    perg_ne = (px + 350, py + 260, 295)                    # pergola post tops, under the side beams
    perg_se = (px + 350, py - 260, 295)
    v.wire([(perg_se, west_pole), (west_pole, south_pole), (south_pole, east_pole), (east_pole, perg_ne)], idx)


def build_cabana(v, w, d, idx, name):
    """Roof cabanas: three curtained daybed cabanas along the back (north) rail facing south onto a row of
    loungers, side tables and umbrellas; palm planters at the sides, planters and a bench at the front rail."""
    rng = random.Random(SEED + idx * 131)
    v.deck_rail(w, d)
    cab_y = d / 2 - 260
    for cx_ in (-560, 0, 560):
        v.put("cabana", cx_, cab_y, -90.0)                 # open front (+x local) turned to face south (-y)
    # lit name sign butted to the middle cabana's front roof edge, hanging over its opening, facing south
    v.put("sign300", 0, cab_y - 131, -90.0, 1.0, 185.0)
    v.text(f"sign{idx}", name, 0, cab_y - 137, 201, -90.0, 32.0)
    v.light(f"cabana{idx}", 0, cab_y - 320, 225, 50.0, 850.0, 2800.0)
    # loungers in a row facing the cabanas (heads south), side tables between, umbrellas south of the heads
    ly = d / 2 - 560
    for i in range(5):
        lx = -560 + i * 280
        v.put("lounger", lx, ly, 90.0)
        if i < 4:
            v.put("side_table", lx + 140, ly)
    for ux in (-420, 140):
        v.put("umbrella", ux, -120)
    v.light(f"deck{idx}", 0, -d / 2 + 300, 205, 40.0, 800.0, 2700.0)
    # palm planters at the east and west mid-sides, clear of the end loungers
    for px_ in (w / 2 - 330, -w / 2 + 330):
        v.put("planter_box", px_, 0)
        v.palm(px_, 0, 0.55, 52.0)
    # bench centred on the front (south) rail, planter rows either side of it
    v.put("bench", 0, -d / 2 + 175, 90.0)
    planter_row(v, -w / 2 + 330, -d / 2 + 105, -330, -d / 2 + 105, 1, rng)
    planter_row(v, 330, -d / 2 + 105, w / 2 - 330, -d / 2 + 105, 1, rng)
    # string lights: front corners, mid-side poles, then to the outer cabanas' front roof corners
    sw_pole = (-w / 2 + 210, -d / 2 + 210, 317)
    se_pole = (w / 2 - 210, -d / 2 + 210, 317)
    w_pole = (-w / 2 + 120, 0, 317)
    e_pole = (w / 2 - 120, 0, 317)
    for (pxx, pyy, _pz) in (sw_pole, se_pole, w_pole, e_pole):
        v.put("festoon_pole", pxx, pyy)
    west_cab_corner = (-560 + 102, cab_y - 128, 5 + 240)   # outer cabanas' front roof corners, top face
    east_cab_corner = (560 - 102, cab_y - 128, 5 + 240)
    v.wire([(sw_pole, se_pole), (sw_pole, w_pole), (se_pole, e_pole),
            (w_pole, west_cab_corner), (e_pole, east_cab_corner)], idx)


BUILDERS = {"pool": build_pool, "sky": build_sky, "cabana": build_cabana}
SIZES = {
    "pool": [(2500.0, 1700.0)],
    "sky": [(1900.0, 1500.0), (1700.0, 1400.0), (1500.0, 1300.0)],
    "cabana": [(2000.0, 1400.0), (1800.0, 1300.0), (1500.0, 1200.0)],
}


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


def is_roof(label):
    """A real building's rooftop slab (see ROOF_SURFACE): not a terrace deck, lawn, pergola or plant box on it."""
    return label.startswith(REAL_PREFIXES) and ROOF_SURFACE.search(label) is not None


def host_match(who, cluster):
    """True when a trace hit on `who` is the cluster host's own roof surface (same building prefix)."""
    return is_roof(who) and who[:4] == cluster["label"][:4]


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
            if z is None or z < CP.G + ROOF_MIN or not is_roof(who):
                continue
            probe = {"label": who}
            good = 0
            for k in range(8):
                a = math.radians(k * 45.0)
                zn, wn = roof_at(clear, x + FLAT_R * math.cos(a), y + FLAT_R * math.sin(a))
                if zn is not None and abs(zn - z) <= FLAT_TOL and host_match(wn, probe):
                    good += 1
            if good < FLAT_NEED:
                continue
            ckey = (who, int(round(z / 100.0)))
            c = clusters.setdefault(ckey, {"label": who, "zs": [], "pts": []})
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
    log(f"roof clusters: {len(out)} flat roof planes on {', '.join(REAL_PREFIXES)} buildings (>=15 m up)")
    for c in out[:40]:
        bb = c["bbox"]
        log(f"  roof {c['label']} z {c['z']:.0f} ({(c['z'] - CP.G) / 100:.0f} m up), "
            f"{(bb[1] - bb[0]) / 100:.0f} x {(bb[3] - bb[2]) / 100:.0f} m traced, {c['npts']} flat points")
    return out


def clearance_ok(clear, cx, cy, z, ww, dd):
    """The 4 m clearance check over the venue's world box. Returns (ok, blocker label)."""
    why = clear.blocked_by(cx - ww / 2, cx + ww / 2, cy - dd / 2, cy + dd / 2,
                           z + 1, z + 400, margin=MARGIN)
    return (why is None), (why or "")


def support_ok(clear, cluster, cx, cy, z, ww, dd):
    """Dense trace grid over the venue: every sample must land on the host roof slab at the one height, so a
    venue never hangs over a parapet, a terrace deck, a plant box or the roof edge."""
    pts = []
    xs = []
    x = cx - ww / 2 + 75
    while x <= cx + ww / 2 - 74:
        xs.append(x)
        x += 150.0
    ys = []
    y = cy - dd / 2 + 75
    while y <= cy + dd / 2 - 74:
        ys.append(y)
        y += 150.0
    for gx in xs:
        for gy in ys:
            pts.append((gx, gy))
    # dense perimeter, inset 20 cm inside the venue edge (the glass rail line)
    nxx = max(2, int(ww / 150.0))
    nyy = max(2, int(dd / 150.0))
    for i in range(nxx + 1):
        pts.append((cx - ww / 2 + 20 + (ww - 40) * i / nxx, cy - dd / 2 + 20))
        pts.append((cx - ww / 2 + 20 + (ww - 40) * i / nxx, cy + dd / 2 - 20))
    for j in range(nyy + 1):
        pts.append((cx - ww / 2 + 20, cy - dd / 2 + 20 + (dd - 40) * j / nyy))
        pts.append((cx + ww / 2 - 20, cy - dd / 2 + 20 + (dd - 40) * j / nyy))
    for (gx, gy) in pts:
        zn, who = roof_at(clear, gx, gy)
        if zn is None or abs(zn - z) > FLAT_TOL or not host_match(who, cluster):
            return False, (gx, gy, zn, who)
    return True, None


def try_venue(clear, cluster, local_w, local_d, yaw, tries=25):
    """Search centre-out inside the traced flat area for one validated spot turned by yaw (0 or 90).
    Returns (cx, cy) or None."""
    ww = local_w if yaw == 0 else local_d
    dd = local_d if yaw == 0 else local_w
    bb = cluster["bbox"]
    cx0, cx1 = bb[0] + ww / 2, bb[1] - ww / 2
    cy0, cy1 = bb[2] + dd / 2, bb[3] - dd / 2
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
        ok, _why = clearance_ok(clear, gx, gy, cluster["z"], ww, dd)
        if not ok:
            continue
        ok, _bad = support_ok(clear, cluster, gx, gy, cluster["z"], ww, dd)
        if not ok:
            continue
        return gx, gy
    return None


def select_venues(clear, clusters):
    """Pick the venues: pools first on the two largest roofs, then sky gardens and cabana decks on the rest
    (one venue per roof plane). Each picked spot passes clearance_ok, the dense support grid, then a final
    is_clear() call, and is claimed at once so later venues cannot overlap it."""
    selected = []
    used = set()

    def attempt(cluster, kind):
        for (w, d) in SIZES[kind]:
            for yaw in (0.0, 90.0):
                spot = try_venue(clear, cluster, w, d, yaw)
                if not spot:
                    continue
                ww = w if yaw == 0 else d
                dd = d if yaw == 0 else w
                cx, cy = spot
                if not clear.is_clear(cx - ww / 2, cx + ww / 2, cy - dd / 2, cy + dd / 2,
                                      cluster["z"] + 1, cluster["z"] + 400, margin=MARGIN,
                                      what=f"{kind} on roof {cluster['label']}"):
                    log(f"  final is_clear failed for {kind} on {cluster['label']}: spot dropped")
                    continue
                clear.claim(cx - ww / 2, cx + ww / 2, cy - dd / 2, cy + dd / 2,
                            cluster["z"] + 1, cluster["z"] + 400)
                return {"kind": kind, "cx": cx, "cy": cy, "z": cluster["z"], "yaw": yaw,
                        "w": w, "d": d, "cluster": cluster}
        return None

    pools = 0
    for cluster in clusters:                       # clusters are sorted largest roof first
        if pools >= 2 or len(selected) >= MAX_VENUES:
            break
        got = attempt(cluster, "pool")
        if got:
            selected.append(got)
            used.add(id(cluster))
            pools += 1
            log(f"selected resident pool on {cluster['label']} at ({got['cx']:.0f},{got['cy']:.0f},{got['z']:.0f})")
    khigh = sorted((c for c in clusters if id(c) not in used), key=lambda c: (-c["z"], c["label"]))
    kind_rotation = ["sky", "cabana", "sky", "pool", "cabana", "sky", "cabana", "pool", "sky"]
    for cluster in khigh:
        if len(selected) >= MAX_VENUES:
            break
        pref = kind_rotation[min(len(selected), len(kind_rotation) - 1)]
        order = [pref] + [k for k in ("sky", "cabana", "pool") if k != pref]
        got = None
        for kind in order:
            got = attempt(cluster, kind)
            if got:
                break
        if got:
            selected.append(got)
            used.add(id(cluster))
            log(f"selected {got['kind']} on {cluster['label']} at ({got['cx']:.0f},{got['cy']:.0f},{got['z']:.0f})")
        else:
            log(f"no validated clear spot on roof {cluster['label']} at z {cluster['z']:.0f}: skipped (logged)")
    return selected


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (only amdtx_ actors are ever destroyed)")

    clear = CC.Clearance(own_prefix=P, log=log)
    _IGN[:] = hidden_actors()
    log(f"roof traces look through {len(_IGN)} hidden actors (and HLOD stand-ins)")
    clusters = scan(clear)
    selected = select_venues(clear, clusters)
    if not selected:
        log("no clear flat roof on a bldk_/entx_/hqk_ building takes a 15 m amenity venue: nothing built")
        log(f"skipped {clear.skipped} spots that were not clear")
        return

    build_materials()
    build_pieces()
    b = Batch()
    for i, spot in enumerate(selected, 1):
        cluster = spot["cluster"]
        name = venue_name(cluster, spot["kind"], i - 1)
        v = Venue(b, spot["cx"], spot["cy"], spot["z"], spot["yaw"])
        BUILDERS[spot["kind"]](v, spot["w"], spot["d"], i, name)
        count(f"venue_{spot['kind']}")
        log(f"venue {i}: '{name}' ({spot['kind']}, {spot['w'] / 100:.0f} x {spot['d'] / 100:.0f} m, yaw {spot['yaw']:.0f}) "
            f"on {cluster['label']} roof at ({spot['cx']:.0f},{spot['cy']:.0f},{spot['z']:.0f}), "
            f"{(spot['z'] - CP.G) / 100:.0f} m over the street")

    b.flush()
    log("placed counts: " + (", ".join(f"{k} {v}" for k, v in sorted(placed.items())) or "nothing"))
    log(f"venues built: {len(selected)} (pools, sky gardens and roof cabanas on downtown real buildings)")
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
