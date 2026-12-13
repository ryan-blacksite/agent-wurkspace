"""amen_market_r: Night Market loft rooftop amenities (job 362 of the office swarm).

SWARM.md job table, row 362, word for word:
"| 362 | `amen_market_r` | Apartment amenities (add-only): Night Market lofts: rooftop plunge pools and sky gardens with lanterns, a roof hot tub terrace over the food lanes | `ammkx_` | `City/Amenities/Market` | 195 (PC order) | open (re-issued Dec 13: the 11:04 claim never handed in) |"

There is no earlier draft: the 11:04 claim never handed in, so this script starts fresh from main
(the Dec 13 re-issue note), reusing the proven hang_market.py / amen_downtown.py machinery.

SWARM.md, "Apartment amenities (290-299, 360-368, Dec 13): add-only", the rules that bind this job:
"Ryan's apartment rule (top of this file): over-the-top amenities people can explore and use, everything
beautiful. Every rule of the hangout layer (265-289) holds here too: additions only, your own prefix,
`Clearance`, no people, no real brands, logs, self-review passes, no final pass."
"Water that reads as water: the city's water material, tiled or stone pool edges, steps and ledges you can
see under the surface, sand beaches that slope into the water, wet-edge darkening. Never water hidden inside
a solid deck (see fix 264)."
"Rooftop pools: only on flat free roofs at least 15 m x 15 m, found the way `city_rooftops.py` finds roofs, 4 m
from rooftop plant, cranes, helipads and hatches, never on Ryan's tower."
"Rides (for job 290): for every slide or lazy river, write its centreline ..." -- this job builds no slides
and no lazy rivers on the small loft roofs, so it writes no Rides JSON and no WurkRide actors.

What it builds (label prefix ammkx_, folder City/Amenities/Market; meshes generated at run time and
instanced one actor per part across the district, the way hang_market.py does it; existing materials only,
no new materials):
- rooftop plunge pools (up to 2): a railed deck, a raised plunge pool built as perimeter strips round an
  OPEN basin (never a solid slab under the water: fix 264's lesson), tiled floor and inner walls, the
  city's water plane below proud stone coping, submerged entry steps and an underwater bench ledge you can
  see under the surface, loungers with side tables and umbrellas, planter boxes with palms, paper-lantern
  strings on festoon poles, a lit invented-name sign and warm point lights.
- sky gardens with lanterns (up to 2): a railed deck, a vine pergola lounge (sofa, lounge chairs, coffee
  and side tables), a fire-pit cluster, a dining table with chairs and an umbrella, planted rows with
  shrubs, paper-lantern and festoon strings, a lit invented-name sign and warm light.
- a roof hot tub terrace over the food lanes (1): a railed deck, a round stone hot tub with tiled inner,
  underwater bench ring, entry steps and warm water, loungers, lantern strings, a lit sign and warm
  lights. It goes on the validated roof cluster nearest the market's food-lane stall activity (mktx_
  stall actors at run time), so it sits over the food lanes, and the log names the lane block it faces.

Where the roofs are (nothing guessed):
- Only the Night Market district's own flat slabs: loft parapet caps (mktx_loft_parapet, the solid slab
  r3_market.py puts on each loft row), the parking garage's top deck (mktx_gar_slab) and the food hall
  parapet caps (mktx_fh_parapet) -- the same slabs hang_market.py (job 286) validates, found the same way:
  a downward complex trace past HLOD stand-ins and hidden actors, flat neighbours, clustered by (host
  label, height), at least 15 m over street datum G. In practice the loft rows and food halls carry
  bulkheads, roof boxes and a roof sign that leave no 4 m-clear field, so those clusters log as skipped
  and the venues validate on the garage top deck; whatever validates is what gets built.
- A venue is accepted only when a dense trace grid over the whole venue lands on that slab at the one
  height (never straddling a slab edge, a bulkhead or a neighbouring roof), a 4 m clearance check passes
  above it (bulkheads, roof boxes, signs and hang_market's own hmkx_ venues all block; the slab itself
  never blocks: the check starts 1 cm over its top), and the box is claimed before anything is built.
- All venues are axis-aligned (yaw 0), matching the market blocks and their roofs.

Run in the live editor (PC session only, after job 195 r3_market):
    py "Scripts/amen_market_r.py"
Log: amen_market_r.txt next to this script.
Model: Muse Spark 1.3 (job 362 original); photoreal pass job 489 by Muse Spark 1.3 Contributor.

Photoreal pass 489 keeps every venue where and what it is (same prefix, same folder, same
footprints, no new pieces): (1) the hot-tub-terrace siting now reads the food-lane stalls'
real instance positions instead of their batch actors' origins, so "over the food lanes" means
the lanes, not the world origin (r3_market.py instances every stall part, one ISM actor per part
spawned at 0,0,0); the runtime log names the chosen cluster either way. (2) roof checks now
require the exact host slab label, so a venue can never straddle two neighbouring slabs that
share a height. No browns, no people, no engine cubes; py_compile and pyflakes clean.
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
import city_plan as CP  # noqa: E402
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "ammkx_"
FOLDER = "City/Amenities/Market"
ASSETS = "/Game/City/Amenities/Market"

STEP = 600.0            # roof scan lattice (6 m)
ROOF_MIN = 1500.0       # a roof must be at least this far over street datum G (15 m, amenity rule)
ROOF_FLAT_TOL = 60.0    # samples count as the one slab within this (cm)
ROOF_FLAT_R = 320.0     # neighbour sampling radius for the flat test (cm)
ROOF_FLAT_NEED = 6      # of the 8 neighbours
MARGIN = 400.0          # keep 4 m clear of rooftop plant, bulkheads, signs and other venues
MAX_VENUES = 5          # at most: 2 plunge pools, 2 sky gardens, 1 hot tub terrace
MAX_LIGHTS = 12         # shadowless point lights, budget for the whole job
SEED = 36211

PALM = "/Game/Exterior/Props/SM_ext_palm"      # on main: unreal/Content/Exterior/Props/SM_ext_palm.uasset
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"    # on main: unreal/Content/Exterior/Props/SM_ext_shrub.uasset
GLASS_EXISTING = "/Game/City/Storefronts/MI/MI_SF_Glass"   # on main, rail glass like the other jobs

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
RB = "/Game/City/RealBuildings/"
EX = "/Game/Materials/Exterior/"
# Existing materials only, first choice first. Every path below was checked under unreal/Content on this
# branch. A key with no loadable path stops the run before anything is destroyed (RULES checklist item 8).
MATS = {
    "stone": [SF + "MI_SF_Stone", PLZ + "M_PLZ_Stone"],
    "stone_light": [SF + "MI_SF_StoneLight", SF + "MI_SF_PaleStone"],
    "stone_mid": [SF + "MI_SF_Stone", LX + "M_Lifex_PlanterStone"],
    "tile": [EX + "M_Ext_BlackMarble", SF + "MI_SF_Stone"],
    "dark_stone": [PLZ + "M_PLZ_StoneDark", SF + "MI_SF_Stone"],
    "pavers": [LX + "M_Lifex_PaverField", RB + "M_RB_Pavers"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "black_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold", LX + "M_Lifex_Bronze"],
    "water": [PLZ + "M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "glass": [GLASS_EXISTING],
    "table_top": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "umbrella": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "fabric": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "fabric_white": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "slate": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Stone"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "box_leaf": [PD + "MI_ParkX_Leaf_shrub_a", LX + "M_Lifex_LeafA"],
    "leaf": [LX + "M_Lifex_LeafA", PD + "MI_ParkX_Leaf_shrub_a"],
    "bark": [LX + "MI_Lifex_BarkDark", PD + "MI_ParkX_BarkDark"],
    "lantern": [RB + "M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "glow": [LX + "M_Lifex_BulbWarm"],
    "flame": [LX + "M_Lifex_Candle", LX + "M_Lifex_BulbWarm"],
    "coal": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
}

L = []
placed = {}
LIGHTS = [0]
M = {}
MAT_OK = {}


def log(msg):
    L.append(str(msg))
    print(str(msg))


def count(key, n=1):
    placed[key] = placed.get(key, 0) + n


def local(ox, oy, yaw, lx, ly):
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


def load_materials():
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
    MAT_OK["palm"] = unreal.EditorAssetLibrary.does_asset_exist(PALM)
    MAT_OK["shrub"] = unreal.EditorAssetLibrary.does_asset_exist(SHRUB)
    if not MAT_OK["palm"]:
        log(f"{PALM} not found: no palms")
    if not MAT_OK["shrub"]:
        log(f"{SHRUB} not found: planters get soil only")
    log(f"materials: {len(M)} existing assets loaded, none created")


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()
NO_SHADOW_MATS = ("glass", "water", "glow", "lantern", "flame", "coal", "bulb", "bottle", "wire")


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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts
    try:
        for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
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
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights that go with them."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def mesh(self, key, sm, mat, x, y, z, yaw=0.0, s=1.0, no_shadow=False):
        self.q.setdefault((key, sm, "mesh"), []).append((mat, xform(x, y, z, yaw, s), no_shadow))

    def text(self, label, text, x, y, z, yaw, size):
        self.texts.append((label, text, x, y, z, yaw, size))

    def light(self, label, x, y, z, intensity, radius, temp=2700.0):
        self.lights.append((label, x, y, z, intensity, radius, temp))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items(), key=lambda kv: str(kv[0])):
            if mk == "mesh":
                by_mat = {}
                for mat, t, ns in ts:
                    by_mat.setdefault((str(mat.get_path_name()) if mat else "none", ns), (mat, []))[1].append(t)
                for (mpath, ns), (mat, tls) in by_mat.items():
                    ism_actor(f"{label}_{len(tls)}", mesh, [mat], tls, ns)
                    n += len(tls)
            else:
                shadow = not any(w in mk for w in NO_SHADOW_MATS)
                ism_actor(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1]}", mesh, M[mk],
                          [t for t in ts], shadow)
                n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size):
    """Lit name lettering (yaw = the way the text faces, its outward normal)."""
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


# ------------------------------------------------------------------ generated meshes (no engine primitives)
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
                mode = "away" if mode == "out" else mode    # only yaw keeps an axis vertical; tipped round parts are
            self.t.append((a + base, b + base, c + base, (mode, ref2)))    # closed and convex enough for "away"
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
        faces the axis (the inside of a stack or a shroud)."""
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
    """The cached SM_Ammkx_<Key> asset for a part key."""
    name = "SM_Ammkx_" + "".join(w.capitalize() for w in key.split("_"))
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
    return [("chair_frame", frame, "black_metal"), ("chair_steel", steel, "steel"),
            ("chair_fabric", fabric, "slate")]


def m_coffee_table():
    top = MD().box(-62, 62, -31, 31, 40, 46, 1.5)
    legs = MD()
    legs.box(-54, 54, -24, 24, 12, 16, 0.6)                           # lower shelf
    for sx in (-50.0, 50.0):
        for sy in (-20.0, 20.0):
            legs.box(sx - 2.5, sx + 2.5, sy - 2.5, sy + 2.5, 0, 40, 0.4)
    return [("ctable_top", top, "stone_light"), ("ctable_frame", legs, "black_metal")]


def m_side_table():
    top = MD().cyl(0.0, 0.0, 52, 57, 30, 24)
    stem = MD().cyl(0.0, 0.0, 6, 52, 4, 16).cyl(0.0, 0.0, 0, 6, 19, 24)
    return [("stable_top", top, "stone_light"), ("stable_stem", stem, "black_metal")]


def m_dining_table():
    top = MD().cyl(0.0, 0.0, 72, 78, 58, 32)
    ped = MD().lathe(0.0, 0.0, [(0.0, 27.0), (5.0, 27.0), (8.0, 12.0), (62.0, 9.0), (70.0, 14.0)], 24, top=True)
    return [("dtable_top", top, "table_top"), ("dtable_ped", ped, "black_metal")]


def m_dining_chair():
    fabric = MD()
    fabric.box(-22, 22, -22, 22, 44, 50, 2.5)                         # seat
    fabric.add(tilted_box(8, 42, 50), (-25, 0, 72), pitch=-10.0)  # backrest
    steel = MD()
    for sx in (-18.0, 18.0):
        for sy in (-18.0, 18.0):
            steel.box(sx - 2, sx + 2, sy - 2, sy + 2, 0, 44, 0.4)
    return [("dchair_fabric", fabric, "slate"), ("dchair_steel", steel, "steel")]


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
    return [("planter_stone", stone, "stone_mid"), ("planter_cope", cope, "stone_light"),
            ("planter_soil", soil, "soil")]


def m_planter_box(s=95):
    stone = MD().box(-s / 2, s / 2, -s / 2, s / 2, 0, 52, 2.0)
    cope = MD()
    cope.box(-s / 2 - 3, s / 2 + 3, -s / 2 - 3, -s / 2 + 3, 52, 58, 0.8)
    cope.box(-s / 2 - 3, s / 2 + 3, s / 2 - 3, s / 2 + 3, 52, 58, 0.8)
    cope.box(-s / 2 - 3, -s / 2 + 3, -s / 2 + 3, s / 2 - 3, 52, 58, 0.8)
    cope.box(s / 2 - 3, s / 2 + 3, -s / 2 + 3, s / 2 - 3, 52, 58, 0.8)
    soil = MD().box(-s / 2 + 5, s / 2 - 5, -s / 2 + 5, s / 2 - 5, 48, 54, 0.5)
    return [("pbox_stone", stone, "stone_mid"), ("pbox_cope", cope, "stone_light"),
            ("pbox_soil", soil, "soil")]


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
    return [("lounge_frame", frame, "fabric_white"), ("lounge_fabric", fabric, "fabric")]


def m_bench(ln=200):
    top = MD().box(-20, 20, -ln / 2, ln / 2, 42, 49, 1.5)
    legs = MD()
    for sy in (-1.0, 1.0):
        legs.box(-16, 16, sy * (ln / 2 - 22) - 7, sy * (ln / 2 - 22) + 7, 0, 42, 1.0)
    return [("bench_top", top, "stone_light"), ("bench_leg", legs, "black_metal")]


def m_pergola(sx_, sy_):
    """A pergola sx_ (local x) by sy_ (local y): four posts on the corners, beams and slats on top."""
    posts = MD()
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            posts.box(sx * sx_ / 2 - 7, sx * sx_ / 2 + 7, sy * sy_ / 2 - 7, sy * sy_ / 2 + 7, 0, 282, 1.2)
    beams = MD()
    for sy in (-1.0, 1.0):                                            # front/back beams along x (full width)
        beams.box(-sx_ / 2 - 10, sx_ / 2 + 10, sy * sy_ / 2 - 8, sy * sy_ / 2 + 8, 272, 290, 1.2)
    for sx in (-1.0, 1.0):                                            # side beams along y, butted between the front/back
        beams.box(sx * sx_ / 2 - 8, sx * sx_ / 2 + 8, -sy_ / 2 + 8, sy_ / 2 - 8, 272, 290, 1.2)
    slats = MD()
    x = -sx_ / 2 - 6
    while x <= sx_ / 2 + 6:                                           # slats across x, gaps between
        slats.box(x, x + 9, -sy_ / 2 - 14, sy_ / 2 + 14, 290, 298, 0.8)
        x += 34.0
    vines = MD()
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            vines.box(sx * sx_ / 2 - 16, sx * sx_ / 2 + 16, sy * sy_ / 2 - 16, sy * sy_ / 2 + 16,
                      120, 276, 6.0)                                  # climbing green up each post
    return [(f"perg_post{int(sx_)}x{int(sy_)}", posts, "black_metal"),
            (f"perg_beam{int(sx_)}x{int(sy_)}", beams, "black_metal"),
            (f"perg_slat{int(sx_)}x{int(sy_)}", slats, "dark_stone"),
            (f"perg_vine{int(sx_)}x{int(sy_)}", vines, "box_leaf")]


def m_sign_panel(ln):
    return [(f"sign{int(ln)}", MD().box(-3, 3, -ln / 2, ln / 2, -32, 64, 0.8), "dark_stone")]


def m_festoon_pole():
    return [("fpole", MD().cyl(0.0, 0.0, 0, 6, 16, 16).cyl(0.0, 0.0, 6, 312, 3.6, 12).cyl(0.0, 0.0, 306, 318, 6, 12),
             "black_metal")]


def m_bulb():
    bulb = MD().lathe(0.0, 0.0, [(0.0, 1.2), (3.0, 4.4), (7.0, 4.8), (11.0, 2.6), (13.0, 1.2)], 10, top=False)
    return [("bulb", bulb, "glow")]


def m_paper_lantern():
    """A glowing paper lantern, 52 cm across and 44 cm tall, base at its bottom (hung by its top cap)."""
    prof = [(0.0, 3.0), (5.0, 17.0), (15.0, 25.0), (27.0, 26.0), (37.0, 19.0), (43.0, 4.0)]
    body = MD().lathe(0.0, 0.0, prof, 18, top=False)
    caps = MD()
    caps.cyl(0.0, 0.0, 41, 47, 6.0, 12)                               # top cap (hangs from here)
    caps.cyl(0.0, 0.0, 0, 5, 6.0, 12)                                 # foot cap
    return [("paper_body", body, "lantern"), ("paper_cap", caps, "brass")]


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


def m_plunge_pool(w=1100, d=560):
    """A raised plunge pool: perimeter stone walls, tiled inner faces, wide coping strips round an OPEN
    centre (fix 264's lesson: the water shows, nothing is buried in a solid deck). Entry steps at the west
    end descend into the water; an underwater bench ledge runs along the north side, both visible under
    the surface. Water top sits below the coping."""
    t = 26.0
    walls = MD()
    walls.box(-w / 2, w / 2, -d / 2, -d / 2 + t, 0, 55, 1.5)
    walls.box(-w / 2, w / 2, d / 2 - t, d / 2, 0, 55, 1.5)
    walls.box(-w / 2, -w / 2 + t, -d / 2 + t, d / 2 - t, 0, 55, 1.5)
    walls.box(w / 2 - t, w / 2, -d / 2 + t, d / 2 - t, 0, 55, 1.5)
    inner = MD()
    it = 3.0
    inner.box(-w / 2 + t, w / 2 - t, -d / 2 + t, -d / 2 + t + it, 0, 55, 0.3)
    inner.box(-w / 2 + t, w / 2 - t, d / 2 - t - it, d / 2 - t, 0, 55, 0.3)
    inner.box(w / 2 - t - it, w / 2 - t, -d / 2 + t, d / 2 - t, 0, 55, 0.3)
    # no inner strip on the west end: the entry steps stand there instead
    coping = MD()
    cw = 40.0
    coping.box(-w / 2 - 6, w / 2 + 6, -d / 2 - 6, -d / 2 - 6 + cw, 55, 62, 1.2)
    coping.box(-w / 2 - 6, w / 2 + 6, d / 2 + 6 - cw, d / 2 + 6, 55, 62, 1.2)
    coping.box(-w / 2 - 6, -w / 2 - 6 + cw, -d / 2 - 6 + cw, d / 2 + 6 - cw, 55, 62, 1.2)
    coping.box(w / 2 + 6 - cw, w / 2 + 6, -d / 2 - 6 + cw, d / 2 + 6 - cw, 55, 62, 1.2)
    ix0, ix1 = -w / 2 + t + it, w / 2 - t - it
    iy0, iy1 = -d / 2 + t + it, d / 2 - t - it
    steps = MD()
    steps.box(-w / 2 + t, ix0 + 70, iy0, iy1, 6, 30, 0.5)             # entry treads, descending east into the water
    steps.box(ix0 + 70, ix0 + 140, iy0, iy1, 6, 18, 0.5)
    bench = MD()
    bench.box(ix0 + 140, ix1, iy1 - 90, iy1, 18, 34, 0.5)            # underwater bench ledge along the north side
    water = MD().box(ix0 + 140, ix1, iy0, iy1 - 90, 6, 46, 0.5)
    water2 = MD().box(ix0 + 140, ix1, iy1 - 90, iy1, 34, 46, 0.5)    # water over the bench, one surface throughout
    floor = MD().box(ix0, ix1, iy0, iy1, 0, 6, 0.3)
    ladder = MD()
    for sx in (-1.0, 1.0):                                            # grab rails at the east end, over the coping
        ladder.bar((w / 2 - t - 14, sx * 24, 40.0), (w / 2 - t - 14, sx * 24, 88.0), 3.2)
        ladder.bar((w / 2 - t - 14, sx * 24, 88.0), (w / 2 - 4, sx * 24, 88.0), 3.2)
        ladder.bar((w / 2 - 4, sx * 24, 88.0), (w / 2 - 4, sx * 24, 54.0), 3.2)
    for z in (48.0, 66.0):
        ladder.bar((w / 2 - t - 14, -24, z), (w / 2 - t - 14, 24, z), 2.6)
    return [("pool_wall", walls, "stone_mid"), ("pool_inner", inner, "tile"), ("pool_cope", coping, "stone_light"),
            ("pool_step", steps, "tile"), ("pool_bench", bench, "tile"),
            ("pool_water", water, "water"), ("pool_water2", water2, "water"), ("pool_floor", floor, "tile"),
            ("pool_ladder", ladder, "steel")]


def m_hot_tub(r=150):
    """A round stone hot tub, outer radius r: stone outer wall, tiled inner wall, stone rim, open water
    below the rim, tiled floor, an underwater bench ring and outer entry steps. The water shows; the rim
    and deck never cover it."""
    outer = MD().lathe(0.0, 0.0, [(0.0, r), (70.0, r), (78.0, r - 6.0)], 28, top=False, bottom=True)
    inner = MD().lathe(0.0, 0.0, [(8.0, r - 22.0), (70.0, r - 22.0)], 28, top=False, inner=True)
    rim = MD().tube(0.0, 0.0, 70, 80, r, r - 22.0, 28)                # stone rim capping the wall
    water = MD().disc(0.0, 0.0, 58, r - 22.0, 28)                     # water surface below the rim
    waterwall = MD().lathe(0.0, 0.0, [(8.0, r - 22.0), (58.0, r - 22.0)], 28, top=False, inner=True)
    floor = MD().disc(0.0, 0.0, 8, r - 22.0, 28)
    bench = MD()
    for k in range(8):                                                # underwater bench ring: 8 tile boxes in an octagon
        a = math.radians(k * 45.0)
        bx, by = (r - 62.0) * math.cos(a), (r - 62.0) * math.sin(a)
        bench.add(MD().box(-34, 34, -30, 30, 20, 40, 1.0), (bx, by, 0.0), yaw=-k * 45.0)
    steps = MD()
    steps.box(r + 6, r + 66, -45, 45, 0, 26, 1.0)                    # lower tread outside the tub, east side
    steps.box(r + 66, r + 116, -45, 45, 0, 13, 1.0)
    return [("tub_outer", outer, "stone_mid"), ("tub_inner", inner, "tile"), ("tub_rim", rim, "stone_light"),
            ("tub_water", water, "water"), ("tub_wwall", waterwall, "tile"), ("tub_floor", floor, "tile"),
            ("tub_bench", bench, "tile"), ("tub_steps", steps, "stone_mid")]


PARTS = {}


def build_pieces():
    """Every piece's meshes, as {piece: [(part key, mesh, material key)]}."""
    specs = {
        "sofa": m_sofa(), "lounge_chair": m_lounge_chair(), "coffee_table": m_coffee_table(),
        "side_table": m_side_table(), "dining_table": m_dining_table(), "dining_chair": m_dining_chair(),
        "umbrella": m_umbrella(), "planter_long": m_planter_long(), "planter_box": m_planter_box(),
        "fire_pit": m_fire_pit(), "lounger": m_lounger(), "bench": m_bench(),
        "festoon_pole": m_festoon_pole(), "bulb": m_bulb(), "paper_lantern": m_paper_lantern(),
    }
    for (sx, sy) in ((700.0, 520.0), (600.0, 460.0)):
        specs[f"pergola{int(sx)}x{int(sy)}"] = m_pergola(sx, sy)
    for ln in (420.0, 600.0):
        specs[f"sign{int(ln)}"] = m_sign_panel(ln)
    for piece, parts in specs.items():
        PARTS[piece] = []
        for key, md, mk in parts:
            sm = mesh_of(key, md)
            PARTS[piece].append((key, sm, mk))
    log("meshes: " + ", ".join(f"{k} {v}" for k, v in sorted(MESH_TRIS.items())))
    return PARTS


def pool_meshes(w, d):
    out = []
    for key, md, mk in m_plunge_pool(w, d):
        out.append((key, mesh_of(key + f"{int(w)}x{int(d)}", md), mk))
    return out


def tub_meshes(r):
    out = []
    for key, md, mk in m_hot_tub(r):
        out.append((key, mesh_of(key, md), mk))
    return out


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
    """Queue every part of a piece at (x, y, z) with the piece's yaw."""
    for key, sm, mk in PARTS[piece]:
        mat = M[mk]
        b.mesh(key, sm, mat, x, y, z, yaw, s, no_shadow=(mk in NO_SHADOW_MATS))
    count(piece)


def place_shrub(b, x, y, z, s):
    if MAT_OK.get("shrub"):
        b.mesh("shrub", SHRUB, None, x, y, z,
               random.Random(int(x * 3 + y * 7 + z) & 0x7FFFFFFF).uniform(0, 360), s)
        count("shrub")


def place_palm(b, x, y, z, s):
    if MAT_OK.get("palm"):
        b.mesh("palm", PALM, None, x, y, z,
               random.Random(int(x * 5 + y * 11) & 0x7FFFFFFF).uniform(0, 360), s)
        count("palm")


# ------------------------------------------------------------------ venue layouts
# Local venue frame: rect centred on (0, 0), w along x, d along y, axis-aligned (yaw 0 venues only, matching
# the market blocks and their roofs). Deck top is z+5 over the base z (pavers 0..5 on the roof slab).
NAMES_POOL = ["THE LANTERN PLUNGE", "EMBER & IVY POOL", "THE NIGHTJAR PLUNGE", "STARWATER PLUNGE"]
NAMES_GARDEN = ["THE SKY LANTERN GARDEN", "CINDER SKY GARDEN", "THE HIGH GARDEN", "MOONVINE SKY GARDEN"]
NAMES_TUB = ["THE STEAM LANTERN TERRACE"]


def put(b, piece, cx, cy, z, lx, ly, yaw=0.0, s=1.0):
    place(b, piece, cx + lx, cy + ly, z, yaw, s)


def planter_row(b, cx, cy, z, lx0, ly0, lx1, ly1, n, rng):
    """Long planters (240 cm each) from (lx0, ly0) to (lx1, ly1) (axis-aligned runs), shrubs on the soil.
    The count follows the run length so planters butt with small gaps, whatever n the caller asked for."""
    dx, dy = lx1 - lx0, ly1 - ly0
    n = max(1, int(round(math.hypot(dx, dy) / 255.0)))
    for i in range(n):
        t = (i + 0.5) / n
        x, y = lx0 + dx * t, ly0 + dy * t
        yaw = 0.0 if abs(dy) < 1 else 90.0
        put(b, "planter_long", cx, cy, z, x, y, yaw)
        ln = math.hypot(dx, dy) / n
        for k in range(3):
            off = -ln / 2 + 40 + (ln - 80) * (k + 0.5) / 3
            wx, wy = local(cx + x, cy + y, yaw, off, 0)
            place_shrub(b, wx, wy, z + 54, rng.uniform(0.48, 0.60))


def lantern_run_at(b, wires, cx, cy, zbase, p0, p1):
    """A sagging run with paper lanterns hung from the wire (cap at the wire, body below) and small warm
    bulbs between them. Points are venue-local over deck top."""
    steps = max(5, int(math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / 95.0))
    prev = p0
    for i in range(1, steps + 1):
        t = i / float(steps)
        p = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
             p0[2] + (p1[2] - p0[2]) * t - 55 * 4 * t * (1 - t))
        wires.bar(prev, p, 1.1)
        if 0 < i < steps:
            if i % 2 == 1:
                place(b, "paper_lantern", cx + p[0], cy + p[1], zbase + p[2] - 47, 0.0)
            else:
                b.mesh("bulb", PARTS["bulb"][0][1], M["glow"],
                       cx + p[0], cy + p[1], zbase + p[2] - 13, 0.0, 1.0, no_shadow=True)
                count("bulb")
        prev = p


def bulb_run_at(b, wires, cx, cy, zbase, p0, p1):
    """A sagging run carrying only small warm bulbs (festoon lights). Points are venue-local over deck top."""
    steps = max(4, int(math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / 60.0))
    prev = p0
    for i in range(1, steps + 1):
        t = i / float(steps)
        p = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
             p0[2] + (p1[2] - p0[2]) * t - 55 * 4 * t * (1 - t))
        wires.bar(prev, p, 1.1)
        if i < steps:
            b.mesh("bulb", PARTS["bulb"][0][1], M["glow"],
                   cx + p[0], cy + p[1], zbase + p[2] - 13, 0.0, 1.0, no_shadow=True)
            count("bulb")
        prev = p


_wire_n = [0]


def flush_wire(b, wires, cx, cy, z, tag):
    """One wire mesh for a venue's strings, placed at the venue origin (cx, cy, z); points were built in
    venue-local coordinates relative to that origin."""
    if not wires.t:
        return
    _wire_n[0] += 1
    idx = _wire_n[0]
    key = f"wire{tag}{idx}"
    sm = mesh_asset("SM_Ammkx_" + "".join(w.capitalize() for w in key.split("_")), wires)
    b.mesh(key, sm, M["black_metal"], cx, cy, z, 0.0, 1.0, no_shadow=True)
    count("wire_run")


def deck_and_rail(b, cx, cy, zbase, w, d, idx):
    """Deck pavers on the roof slab and a glass rail round it (amenity rule: a rail on every roof edge)."""
    z = zbase + 5
    for key, sm, mk in deck_meshes(w, d):
        b.mesh(key, sm, M[mk], cx, cy, zbase, 0.0, 1.0, no_shadow=(mk in NO_SHADOW_MATS))
    count("deck")
    for key, sm, mk in rail_meshes(w, d):
        b.mesh(key, sm, M[mk], cx, cy, z, 0.0, 1.0, no_shadow=(mk in NO_SHADOW_MATS))
    count("rail")
    return z


def corner_poles(b, cx, cy, z, w, d):
    """Festoon poles at the deck corners; returns their top points (venue-local over deck top)."""
    pts = []
    for (px_, py_) in ((-w / 2 + 215, d / 2 - 215), (w / 2 - 215, d / 2 - 215),
                       (w / 2 - 215, -d / 2 + 215), (-w / 2 + 215, -d / 2 + 215)):
        put(b, "festoon_pole", cx, cy, z, px_, py_, 0.0)
        pts.append((px_, py_, 5 + 312))
    return pts


def sign_on_poles(b, cx, cy, z, lx, ly, yaw, name, idx, size=44.0, ln=600.0):
    """A lit name panel between two festoon poles at the panel's ends, facing `yaw` (its outward normal).
    The poles stand where the panel ends meet them; the text sits just off the panel face it reads from."""
    for oy in (-ln / 2, ln / 2):
        ox_, oy_ = local(0, 0, yaw, 0, oy)
        put(b, "festoon_pole", cx, cy, z, lx + ox_, ly + oy_, 0.0)
    put(b, f"sign{int(ln)}", cx, cy, z + 252, lx, ly, yaw)
    fx, fy = local(lx, ly, yaw, 6, 0)
    b.text(f"sign{idx}", name, cx + fx, cy + fy, z + 268, yaw, size)


def build_pool(b, cx, cy, zbase, w, d, idx, name):
    """Rooftop plunge pool with a sky-garden edge: railed deck, open-basin pool, loungers and umbrellas,
    palms in planter boxes, paper-lantern strings, lit name sign, warm lights."""
    z = deck_and_rail(b, cx, cy, zbase, w, d, idx)
    rng = random.Random(SEED + idx * 211)
    pw, pd = w - 700.0, d - 560.0
    px, py = -100.0, 0.0
    for key, sm, mk in pool_meshes(pw, pd):
        b.mesh(key, sm, M[mk], cx + px, cy + py, z, 0.0, 1.0, no_shadow=(mk in NO_SHADOW_MATS))
    count("plunge_pool")
    # loungers along the south edge facing the water (+y), side tables between them, umbrellas at the
    # band's ends (canopies overhang the loungers, poles clear of them and of the pool wall)
    span = w - 700.0
    sly = -d / 2 + 146.0
    nl = 3 if w >= 1900 else 2
    offs = [-span / 2 + span * (i + 0.5) / nl for i in range(nl)]
    for off in offs:
        put(b, "lounger", cx, cy, z, off, sly, 90.0)
    for i in range(nl - 1):
        put(b, "side_table", cx, cy, z, (offs[i] + offs[i + 1]) / 2, sly, 0.0)
    for sgn in (-1.0, 1.0):
        put(b, "umbrella", cx, cy, z, sgn * (span / 2 - 80.0), sly, 0.0)
    # palms in planter boxes at the north corners, shrubs along the north rail
    for qx in (-w / 2 + 330, w / 2 - 330):
        put(b, "planter_box", cx, cy, z, qx, d / 2 - 330, 0.0)
        place_palm(b, cx + qx, cy + d / 2 - 330, z + 52, 0.55)
    planter_row(b, cx, cy, z, -w / 2 + 330, d / 2 - 115, w / 2 - 330, d / 2 - 115, 3, rng)
    # bench along the east rail for the view over the lanes
    put(b, "bench", cx, cy, z, w / 2 - 160, 0, 0.0)
    # lantern strings: corner poles, runs along both long sides
    pole_pts = corner_poles(b, cx, cy, z, w, d)
    wires = MD()
    lantern_run_at(b, wires, cx, cy, zbase, pole_pts[0], pole_pts[1])
    lantern_run_at(b, wires, cx, cy, zbase, pole_pts[2], pole_pts[3])
    bulb_run_at(b, wires, cx, cy, zbase, pole_pts[1], pole_pts[2])
    bulb_run_at(b, wires, cx, cy, zbase, pole_pts[3], pole_pts[0])
    flush_wire(b, wires, cx, cy, zbase, f"p{idx}")
    # lit sign on the east strip facing the deck (-x), panel ends meeting its poles
    sign_on_poles(b, cx, cy, z, w / 2 - 200, 0, 180.0, name, idx, size=40.0, ln=420.0)
    b.light(f"pool{idx}", cx + px, cy + py, z + 220, 55.0, 950.0, 2700.0)
    b.light(f"deck{idx}", cx, cy, z + 250, 40.0, 850.0, 2700.0)


def build_garden(b, cx, cy, zbase, w, d, idx, name):
    """Sky garden with lanterns: railed deck, vine pergola lounge with a fire pit, dining table, planted
    rows, paper-lantern and festoon strings, lit name sign, warm light."""
    z = deck_and_rail(b, cx, cy, zbase, w, d, idx)
    rng = random.Random(SEED + idx * 223)
    pg = "pergola700x520" if w >= 2000 else "pergola600x460"
    psx, psy = (700.0, 520.0) if w >= 2000 else (600.0, 460.0)
    pgx, pgy = -w * 0.14, d * 0.08
    put(b, pg, cx, cy, z, pgx, pgy, 0.0)
    fx, fy = pgx + 330, pgy
    put(b, "fire_pit", cx, cy, z, fx, fy, 0.0)
    put(b, "sofa", cx, cy, z, fx - 260, fy, 0.0)
    put(b, "lounge_chair", cx, cy, z, fx + 210, fy - 215, 135.0)
    put(b, "lounge_chair", cx, cy, z, fx + 210, fy + 215, -135.0)
    put(b, "coffee_table", cx, cy, z, fx - 150, fy, 0.0)
    put(b, "side_table", cx, cy, z, fx - 260, fy + 185, 0.0)
    b.light(f"fire{idx}", cx + fx, cy + fy, z + 115, 60.0, 720.0, 2200.0)
    # lit sign on the south edge facing the deck (+y), panel ends meeting its poles
    sign_on_poles(b, cx, cy, z, pgx + 150, -d / 2 + 300, 90.0, name, idx, size=40.0, ln=420.0)
    # dining table east side, chairs facing it, an umbrella beside
    tx_, ty_ = w / 2 - 330, -d * 0.16
    put(b, "dining_table", cx, cy, z, tx_, ty_, 0.0)
    for a in (40.0, 140.0, 220.0, 320.0):
        chx = tx_ + 108 * math.cos(math.radians(a))
        chy = ty_ + 108 * math.sin(math.radians(a))
        put(b, "dining_chair", cx, cy, z, chx, chy, a + 180.0)
    put(b, "umbrella", cx, cy, z, tx_ - 175, ty_ + 175, 0.0)
    # planted rows along the north and west rails, palms in boxes at the west corners
    planter_row(b, cx, cy, z, -w / 2 + 330, d / 2 - 110, w * 0.10, d / 2 - 110, 2, rng)
    planter_row(b, cx, cy, z, -w / 2 + 110, -d * 0.30, -w / 2 + 110, d * 0.30, 2, rng)
    for py_ in (d / 2 - 330, -d / 2 + 330):
        put(b, "planter_box", cx, cy, z, -w / 2 + 330, py_, 0.0)
        place_palm(b, cx - w / 2 + 330, cy + py_, z + 52, 0.55)
    # lantern strings: pergola tops to corner poles, pole to pole along the north
    pole_pts = corner_poles(b, cx, cy, z, w, d)
    wires = MD()
    pa = (pgx - psx / 2, pgy - psy / 2, 5 + 292)   # pergola south-west post top
    pb = (pgx + psx / 2, pgy - psy / 2, 5 + 292)   # pergola south-east post top
    lantern_run_at(b, wires, cx, cy, zbase, pa, pole_pts[3])
    lantern_run_at(b, wires, cx, cy, zbase, pb, pole_pts[2])
    lantern_run_at(b, wires, cx, cy, zbase, pole_pts[0], pole_pts[1])
    bulb_run_at(b, wires, cx, cy, zbase, pole_pts[1], pole_pts[2])
    flush_wire(b, wires, cx, cy, zbase, f"g{idx}")
    b.light(f"garden{idx}", cx + pgx, cy + pgy, z + 250, 45.0, 900.0, 2700.0)


def build_hottub(b, cx, cy, zbase, w, d, idx, name):
    """Roof hot tub terrace: railed deck, a round stone hot tub with a tiled inner, underwater bench ring
    and entry steps, loungers, paper-lantern strings, lit name sign, warm lights."""
    z = deck_and_rail(b, cx, cy, zbase, w, d, idx)
    rng = random.Random(SEED + idx * 227)
    r = 150.0
    tx, ty = -w * 0.10, 0.0
    for key, sm, mk in tub_meshes(r):
        b.mesh(key, sm, M[mk], cx + tx, cy + ty, z, 0.0, 1.0, no_shadow=(mk in NO_SHADOW_MATS))
    count("hot_tub")
    # loungers east of the tub facing it (-x), a side table between them, one umbrella pole standing
    # clear east of them (its canopy shades the seats, its pole clear of the loungers and the sign poles)
    txx = tx + r + 320.0
    put(b, "lounger", cx, cy, z, txx, -170, 180.0)
    put(b, "lounger", cx, cy, z, txx, 170, 180.0)
    put(b, "side_table", cx, cy, z, txx, 0, 0.0)
    put(b, "umbrella", cx, cy, z, txx + 170, 0, 0.0)
    # bench along the west rail for the view, planters along the north rail
    put(b, "bench", cx, cy, z, -w / 2 + 160, 0, 90.0)
    planter_row(b, cx, cy, z, -w / 2 + 330, d / 2 - 115, w / 2 - 330, d / 2 - 115, 3, rng)
    for qx in (-w / 2 + 330, w / 2 - 330):
        put(b, "planter_box", cx, cy, z, qx, -d / 2 + 330, 0.0)
        place_palm(b, cx + qx, cy - d / 2 + 330, z + 52, 0.55)
    # lantern strings over the tub and along both long sides
    pole_pts = corner_poles(b, cx, cy, z, w, d)
    wires = MD()
    lantern_run_at(b, wires, cx, cy, zbase, pole_pts[3], pole_pts[2])
    lantern_run_at(b, wires, cx, cy, zbase, pole_pts[0], pole_pts[1])
    bulb_run_at(b, wires, cx, cy, zbase, pole_pts[1], pole_pts[3])
    flush_wire(b, wires, cx, cy, zbase, f"t{idx}")
    # lit sign at the south entrance, facing into the terrace
    sign_on_poles(b, cx, cy, z, 0, -d / 2 + 430, 90.0, name, idx)
    b.light(f"tub{idx}", cx + tx, cy + ty, z + 200, 55.0, 800.0, 2700.0)
    b.light(f"terrace{idx}", cx, cy, z + 250, 40.0, 850.0, 2700.0)


BUILDERS = {"pool": build_pool, "garden": build_garden, "hottub": build_hottub}
SIZES = {
    "pool": [(2400.0, 1400.0), (2000.0, 1200.0), (1700.0, 1100.0)],
    "garden": [(2200.0, 1400.0), (1800.0, 1200.0), (1500.0, 1100.0)],
    "hottub": [(2000.0, 1300.0), (1700.0, 1100.0)],
}


# ------------------------------------------------------------------ roof finding (hang_market.py's method)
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
    past World Partition HLOD stand-ins and hidden actors; this job's own pieces are all destroyed at the start."""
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
    """'slab' for a market-district roof slab we may stand a venue on (loft parapet cap or garage top deck)."""
    if label.startswith("mktx_") and ("parapet" in label or "_gar_slab_" in label):
        return "slab"
    return None


def host_match(who, cluster):
    # The exact host slab actor (not just the mktx_ prefix), so a venue never straddles two
    # neighbouring slabs that share a height.
    return roof_class(who) == "slab" and who == cluster["label"]


def scan_roofs(clear, blocks):
    """Flat slab points over the market blocks, clustered by (host label, height). Search area is the union
    bbox of the market blocks only (this job's area)."""
    rects = [OP.block(bl) for bl in blocks]
    x0 = min(r[0] for r in rects)
    x1 = max(r[1] for r in rects)
    y0 = min(r[2] for r in rects)
    y1 = max(r[3] for r in rects)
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
            if roof_class(who) is None:
                continue
            probe = {"kind": "slab", "label": who}
            good = 0
            for k in range(8):
                a = math.radians(k * 45.0)
                zn, wn = roof_at(clear, x + ROOF_FLAT_R * math.cos(a), y + ROOF_FLAT_R * math.sin(a))
                if zn is not None and abs(zn - z) <= ROOF_FLAT_TOL and host_match(wn, probe):
                    good += 1
            if good < ROOF_FLAT_NEED:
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
        out.append(c)
    # largest slabs first: the big plunge pool wants the biggest deck, smaller venues step down after it
    out.sort(key=lambda c: (-(c["bbox"][1] - c["bbox"][0]) * (c["bbox"][3] - c["bbox"][2]), c["label"]))
    log(f"roof clusters: {len(out)} flat market slab planes (>=15 m over street datum)")
    for c in out[:40]:
        bb = c["bbox"]
        log(f"  roof {c['label']} z {c['z']:.0f} ({(c['z'] - CP.G) / 100:.0f} m over G), "
            f"{(bb[1] - bb[0]) / 100:.0f} x {(bb[3] - bb[2]) / 100:.0f} m traced, {c['npts']} flat points")
    return out


def support_ok(clear, cluster, cx, cy, z, w, d):
    """Dense trace grid over the venue: every sample must land on a market slab at the one height, so a
    venue never straddles a slab edge, a bulkhead or a neighbouring roof."""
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
    nxx = max(2, int(w / 150.0))
    nyy = max(2, int(d / 150.0))
    for i in range(nxx + 1):
        pts.append((cx - w / 2 + 20 + (w - 40) * i / nxx, cy - d / 2 + 20))
        pts.append((cx - w / 2 + 20 + (w - 40) * i / nxx, cy + d / 2 - 20))
    for j in range(nyy + 1):
        pts.append((cx - w / 2 + 20, cy - d / 2 + 20 + (d - 40) * j / nyy))
        pts.append((cx + w / 2 - 20, cy - d / 2 + 20 + (d - 40) * j / nyy))
    for (gx, gy) in pts:
        zn, who = roof_at(clear, gx, gy)
        if zn is None or abs(zn - z) > ROOF_FLAT_TOL or not host_match(who, cluster):
            return False, (gx, gy, zn, who)
    return True, None


def try_roof_venue(clear, cluster, w, d, tries=40):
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
        why = clear.blocked_by(gx - w / 2, gx + w / 2, gy - d / 2, gy + d / 2,
                               cluster["z"] + 1, cluster["z"] + 450, margin=MARGIN)
        if why is not None:
            continue
        ok, _bad = support_ok(clear, cluster, gx, gy, cluster["z"], w, d)
        if not ok:
            continue
        return gx, gy
    return None


def lane_activity():
    """World positions of the market's food-lane stall pieces (mktx_ stall actors), read from their
    instance transforms the way bay_cars_detail.py reads its cars: r3_market.py instances every stall
    part (one ISM actor per part, spawned at the origin), so the batch actors' own locations are all
    (0, 0) and would site the hot tub terrace by distance to the world origin instead of the lanes.
    Non-instanced stall actors fall back to their component bounds, as rw_banks.py does."""
    pts = []
    for a in ea.get_all_level_actors():
        label = a.get_actor_label()
        if label.startswith("mktx_") and "stall" in label:
            try:
                comps = a.get_components_by_class(unreal.StaticMeshComponent)
            except Exception:  # noqa: BLE001
                continue
            ism = [c for c in comps if isinstance(c, unreal.InstancedStaticMeshComponent)]
            try:
                if ism:
                    for c in ism:
                        for i in range(c.get_instance_count()):
                            t = c.get_instance_transform(i, True).translation
                            pts.append((t.x, t.y))
                else:
                    for c in comps:
                        o = unreal.SystemLibrary.get_component_bounds(c)[0]
                        pts.append((o.x, o.y))
            except Exception:  # noqa: BLE001
                continue
    return pts


def nearest_lane_dist(cx, cy, stalls):
    if not stalls:
        return None
    return min(math.hypot(cx - sx, cy - sy) for (sx, sy) in stalls)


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
    load_materials()
    build_pieces()
    b = Batch()

    blocks = sorted(DP.theme_blocks("market"))
    log(f"market blocks ({len(blocks)}): {', '.join(blocks)}")

    clusters = scan_roofs(clear, blocks)
    if not clusters:
        log("no flat market roof slabs in the level (job 195 r3_market may not be run yet): nothing built")
        b.flush()
        return
    stalls = lane_activity()
    log(f"food-lane stall pieces found: {len(stalls)}")

    # venue order: a plunge pool on the biggest slab, a sky garden next, the hot tub terrace on the slab
    # nearest the food-lane stalls (over the food lanes), then a second pool and garden where slabs validate
    plan = ["pool", "garden", "hottub", "pool", "garden"]
    names = {"pool": list(NAMES_POOL), "garden": list(NAMES_GARDEN), "hottub": list(NAMES_TUB)}
    used = set()
    venues = 0
    # the hot tub cluster is chosen up front (nearest the lanes); the rest go largest-first
    tub_cluster = None
    if stalls:
        best, best_d = None, None
        for ci, c in enumerate(clusters):
            bb = c["bbox"]
            mx, my = (bb[0] + bb[1]) / 2, (bb[2] + bb[3]) / 2
            dd = nearest_lane_dist(mx, my, stalls)
            if dd is not None and (best_d is None or dd < best_d):
                best, best_d = ci, dd
        tub_cluster = best
        if best is not None:
            log(f"hot tub terrace cluster: {clusters[best]['label']} "
                f"({best_d / 100:.0f} m from the lane stalls)")
    else:
        log("no lane stalls in the level: the hot tub terrace takes the next free slab, not one over the lanes")
    others = [ci for ci in range(len(clusters)) if ci != tub_cluster]
    seq = []
    oi = 0
    for kind in plan:
        if kind == "hottub":
            if tub_cluster is not None:
                seq.append((kind, tub_cluster))
            elif oi < len(others):
                seq.append((kind, others[oi]))
                oi += 1
        else:
            if oi < len(others):
                seq.append((kind, others[oi]))
                oi += 1
    for kind, ci in seq:
        if venues >= MAX_VENUES:
            break
        if ci in used:
            continue
        cluster = clusters[ci]
        found = None
        for (w, d) in SIZES[kind]:
            for (ww, dd) in ((w, d), (d, w)):
                if ww < 1100 or dd < 1000:
                    continue
                spot = try_roof_venue(clear, cluster, ww, dd)
                if spot:
                    found = (spot[0], spot[1], ww, dd)
                    break
            if found:
                break
        if not found:
            log(f"no validated spot for a {kind} venue on roof {cluster['label']} at z {cluster['z']:.0f}: skipped")
            continue
        cx, cy, w_used, d_used = found
        venues += 1
        used.add(ci)
        # venue base 1 cm over the traced slab (music job's lesson: no new surface coplanar with one it
        # touches, so nothing flickers); the clearance check and the claim both start at the slab top + 1
        zb = cluster["z"] + 1.0
        clear.claim(cx - w_used / 2, cx + w_used / 2, cy - d_used / 2, cy + d_used / 2,
                    cluster["z"] + 1, cluster["z"] + 450)
        vb = Batch()
        try:
            name = names[kind][(venues - 1) % len(names[kind])]
            BUILDERS[kind](vb, cx, cy, zb, w_used, d_used, venues, name)
        except Exception as e:  # noqa: BLE001
            log(f"{kind} venue on {cluster['label']} failed ({e}); its queued pieces were dropped")
            venues -= 1
            used.discard(ci)
            continue
        b.merge(vb)
        count(f"venue_{kind}")
        log(f"venue {venues}: '{name}' ({kind}, {w_used / 100:.0f} x {d_used / 100:.0f} m) on {cluster['label']} "
            f"roof at ({cx:.0f},{cy:.0f},{cluster['z']:.0f}), {(cluster['z'] - CP.G) / 100:.0f} m over street datum")

    b.flush()
    log("placed counts: " + (", ".join(f"{k} {v}" for k, v in sorted(placed.items())) or "nothing"))
    log(f"venues built: {venues} (target up to {MAX_VENUES}: plunge pools, sky gardens, one hot tub terrace)")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
