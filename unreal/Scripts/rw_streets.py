"""rw_streets: the street level round the River Walk (job 59 of the office swarm).

SWARM.md, River Walk, Ryan's words: like San Antonio's River Walk, "but it has to make San Antonio look boring".
Super upscale, Dubai-level. "... a waterfall drop of about 20 feet from the bay down into a lower river that loops in a
big circle, lounges, pubs, coffee shops and shops on both banks down below with patios on the water, and stairs down
from the street." Picture to match: blacksite-comms references/city/river-walk.png.

Job 59, word for word: "The street level round the River Walk: a promenade along the top of the outer wall with
railings to look down, trees in grates, lamps every 25 m, benches; the street fronts of job 56's upper floors; a plaza
where the tram station's stairs land on the west side (job 60, station "River Walk", at the Paseo); paths tying into
the bayfront park to the north and into `road_bay_drive`. Signs at the street entrances with the River Walk's name and
a map."

Every place comes from district_plan (job 54 carved the river to the same plan before this runs): the loop (LOOP_C,
LOOP_A, LOOP_B, RING, at()), OUTER_PLOTS (job 56's buildings), STAIRS_OUTER and BRIDGES (job 55's stairs and
footbridges), INLET and FALLS_OVERLOOK_Y (the inlet and job 55's overlook bridge), RW_SITE and TRAM_STATIONS.

What it builds (label prefix rws_, folder City/RiverWalk/Streets, new assets only under /Game/City/RiverWalk/Streets;
additions only: at the start it destroys only rws_ actors, nothing else is moved, hidden or removed). All of it is on
the outer bank, outside the outer wall line; the island is job 57's.
- The promenade along the top of the outer wall, all the way round: large pale limestone flags laid in courses that
  follow the curve, from the back of job 55's wall coping (ring offset W + 74.5) to 2.0 cm short of job 56's upper
  floors (W + 690). Lamps every 25 m (black poles, warm frosted lanterns, a point light each), cypress trees in black
  steel grates every 12.5 m, stone and timber benches between them facing the river.
- Railings to look down: along job 55's walls, stairs and bridges the glass is job 55's. Over job 56's plots there is no
  wall, so this script puts the same dark granite coping (W - 4 to W + 74, top 15 cm over the street) and the same
  frameless glass balustrade with a brushed steel cap (35 cm back from the wall line) on top of job 56's arcade cornice,
  ending 0.5 cm short of job 55's coping at each plot end (job 56's end bay and pier sizes are mirrored here, as in
  rw_banks.py, and must match rw_lounges.py).
- Behind the promenade, between job 56's upper floors and round them, up to the outer_bank ring: the same paving,
  cut 0.5 cm clear of each upper floor's plinth (rw_lounges.py's unit plan is mirrored here), so its street fronts open
  onto paving; on the arcs between the plots (round the stairs and bridges) a row of trees and benches.
- The street round the outside (outer_bank to outer_bank + 6 m): limestone with dark granite bands at both edges, a
  row of trees and a row of lamps every 25 m, clear of job 56's entrance canopies.
- The west plaza where the tram station's stairs come over from the Paseo (TRAM_STATIONS "River Walk", x -4330: its
  stairs land on the Paseo's west side, so people cross the Paseo to it): between the stair at 160 and job 56's plot at
  186, from the promenade out to the edge of RW_SITE at the Paseo, the paving crossed by dark granite bands on the axis
  of the footbridge at 180, two large planters with cypresses and benches, lamps, and the River Walk's sign.
- Paths: north to the bayfront park on the line of its spine walk (x 900..1540, out_park.py), meeting the park's
  granite threshold at y -12400; and along both sides of the inlet north toward road_bay_drive, each 6.35 m, limestone
  with granite edges, lamps and trees. They stop at RW_SITE's north edge (y -12400): road_bay_drive starts 5 m further
  north, outside the River Walk's site (the PC's note in the PR).
- Signs at the four street entrances (the west plaza at the Paseo, the park path, the two inlet paths): a dark granite
  monolith with THE RIVER WALK in lit letters and a lit map of the loop drawn on it (water, promenade, street, the
  three paths, the footbridges, a "you are here" mark), turned so that up on the map is the way the reader faces.

Every piece is checked before it is built and skipped (and logged) when it is not: paving cell by cell (the ground
under each cell is traced; a cell is laid only where the ground is near street level, even, bare (the landscape, the
ground planes or job 54's re-laid planes, not another job's surface) and clear), furniture with city_clear, inside
RW_SITE, off every stair, bridge, the inlet and the overlook steps, and outside the boxes job 56 checks its upper
floors against, so neither job blocks the other. Pieces inside the River Walk abut jobs 54-58 by plan, so the checks use
city_clear with own_prefix "rw" (the other River Walk jobs are left out; their footprints are taken from their plans
here); city_clear treats x > 6500 as bay water, so allow_water=True and this script keeps everything inside RW_SITE.

Ground: the paving follows the traced ground vertex by vertex (top 2 cm over it, 10 cm thick); furniture stands on the
paving. Units cm, z up, +y north, +x toward the bay.

Run in the live editor (PC session only, after job 54 rw_river; it is in wave 2, before jobs 55-57: re-run it after
job 56 rw_lounges so the paving fits round the upper floors that were built, and after job 55 rw_banks):
    py "Scripts/rw_streets.py"
Log: rw_streets.txt next to this script.

Photoreal pass (job 205 `pass_rw_streets`, Dec 13; same prefix rws_, same folder City/RiverWalk/Streets,
edits this script in place: real thickness and materials, lit glass, no browns, no people). Nothing moves:
every paving cell, coping, glass run, lamp, tree, bench, planter and sign keeps its exact plan position,
footprint and top height; the changes only add layering inside the already-checked boxes. Benches lose their
brown timber for pale-grey composite slats with a steel spine strap; each lamp lantern is a black corner-post
frame with thin glowing panes round a brighter core instead of one solid block, plus base bolts; planters get
a pale stone coping cap (top unchanged); cypress trunks get a slight natural lean and a leader tip; the sign
map gets a glass cover and a steel panel frame. No new asset or folder; two small procedural materials
(M_RWS_BenchSlat, M_RWS_LanternCore) join the script's own paving/granite/map set.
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
import city_plan as CP  # noqa: E402
import district_plan as DP  # noqa: E402
import city_clear as CC  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "rws_"
FOLDER = "City/RiverWalk/Streets"
ASSETS = "/Game/City/RiverWalk/Streets"
RW_PREFIXES = ("rwb_", "rwl_", "rwi_", "rwx_", "rws_")    # River Walk jobs 55-59 (traces ignore them; job 54's ground counts)
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
TRUNK = "/Game/Bay/ParkDetail/SM_ParkX_Trunk"
LEAF_MESH = ("/Game/Bay/ParkDetail/SM_ParkX_LeafA", "/Game/Bay/ParkDetail/SM_ParkX_LeafB")
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"          # the emissive copy of the engine text material (job 18)
FLIP = True          # triangle winding of generated meshes, as rw_banks.py / tower_city_bay.py / city_grid.py

# ------------------------------------------------------------------ levels and rings (all from the plan)
G = CP.G                                   # street, -3800
WALK_TOP = DP.RW_WALK_Z + 2.0              # job 55's walkway paving top
CENTRE = DP.LOOP_C
LA, LB = DP.LOOP_A, DP.LOOP_B
HALF_CH = DP.CHANNEL_W / 2.0               # 900
W_OFF = DP.RING["outer_walk"]              # 1500: the outer wall line (job 55's wall face, job 56's shopfronts)
BANK = DP.RING["outer_bank"]               # 3100: back of job 56's buildings
COP_BACK = 74.0                            # job 55's coping runs W - 4 .. W + 74 (rw_banks.py COP_BACK)
COPING_TOP = G + 15.0                      # job 55's coping top (rw_banks.py COPING_TOP)
RAIL_N = 35.0                              # glass line on the coping (rw_banks.py RAIL_N)
PAVE_UP = 2.0                              # paving top over the traced ground
PAVE_DOWN = 8.0                            # paving bottom under it
PAVE_BAND = 16.0                           # height band per paving mesh (keeps each actor's box under 40 cm)

PROM0 = W_OFF + COP_BACK + 0.5             # promenade starts 0.5 cm behind job 55's coping
PROM1 = W_OFF + 690.0                      # and stops 2 cm short of job 56's upper floor plinths (W + 692)
ST0, ST1 = BANK, BANK + 600.0              # the street round the outside: 6 m
BAND = 40.0                                # granite bands at the street's edges
PLAZA = (165.0, 186.0)                     # the west plaza: from the head of the stair at 160 to job 56's plot at 186
PLAZA_OUT = ST1 + 300.0                    # the plaza runs out to RW_SITE's edge (clipped there)
PLAZA_BANDS = (168.0, 172.0, 176.0, 180.0, 184.0)     # granite bands across it (180: the footbridge axis)
PLAZA_BAND_HALF = 0.1                      # degrees each side
SITE = DP.RW_SITE
SITE_IN = 0.5                              # paving stays this far inside RW_SITE

# job 55's stairs (rw_banks.py Stair: must match it)
TREAD, LANDING, BOTTOM = 33.0, 150.0, 200.0
HEAD = 120.0
END_W = 70.0
BACK1 = 30.0 + DP.STAIR_W + 70.0           # 500: back of the stair's back wall from the wall line
HEAD_WAY = 250.0                           # furniture stays this far off a stair's head, so the way on stays open
# job 55's footbridges (rw_banks.py Bridge: deck 6 m wide, its end on the bank at W + 74)
BR_W = 600.0
# job 55's inlet walls, overlook bridge (rw_banks.py: inlet walls 60 cm with a coping 4 cm proud, overlook steps)
INLET_X0, INLET_X1 = DP.INLET[0], DP.INLET[1]
INLET_KEEP = (INLET_X0 - 65.0, INLET_X1 + 65.0)       # 7435 .. 9165: nothing of this job between
OV_Y, OV_HALF = DP.FALLS_OVERLOOK_Y, 450.0
OV_STEPS = (INLET_X0 - 60.0 - 10.0 - 8 * 35.0, INLET_X1 + 60.0 + 10.0 + 8 * 35.0)   # 7150 .. 9450
# job 56's units (rw_lounges.py plan_units, upper_floors and check_unit: must match it)
RWL_UNIT, RWL_BAY = 1750.0, 440.0
RWL_UP_X0, RWL_UP_X1 = 700.0, 1540.0
RWL_PIER_O = 30.0
RWL_PIER_HALF = 35.0
# paths (x0, x1, y0, y1): y1 is RW_SITE's north edge
SPINE = (900.0, 1540.0)                    # out_park.py SP0, SP1: the park's spine walk
PATHS = {
    "park": (SPINE[0], SPINE[1], -17400.0, SITE[3] - SITE_IN),
    "inlet_w": (6800.0, INLET_KEEP[0] - 0.5, -16400.0, SITE[3] - SITE_IN),
    "inlet_e": (INLET_KEEP[1] + 0.5, 9800.0, -16400.0, SITE[3] - SITE_IN),
}
PATH_EDGE = 20.0                           # granite edge strips along the paths

MATS = {}
CNT = {}
L = []
_IGN = []          # actors every landscape trace ignores (River Walk jobs 55-59, HLOD stand-ins)
_world = [None]


def log(msg):
    L.append(str(msg))
    print(str(msg))


def count(key, n=1):
    CNT[key] = CNT.get(key, 0) + n


# ------------------------------------------------------------------ small vector helpers
def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def unit2(v):
    n = math.hypot(v[0], v[1]) or 1.0
    return (v[0] / n, v[1] / n)


def in_arc(th, arc):
    a0, a1 = arc
    d = (th - a0) % 360.0
    return d <= (a1 - a0) + 1e-9


# ------------------------------------------------------------------ the rings
def rp(th, off):
    x, y, _ = DP.at(th, off)
    return (x, y)


def nrm(th, off=0.0):
    """Outward unit normal of the ring at th."""
    yaw = math.radians(DP.at(th, off)[2])
    return (math.cos(yaw), math.sin(yaw))


def tng(th, off=0.0):
    """Unit tangent in the direction of increasing th (counter-clockwise)."""
    n = nrm(th, off)
    return (-n[1], n[0])


def theta_of(x, y):
    """Approximate ring angle of a point (good to a fraction of a degree near the River Walk's rings)."""
    return math.degrees(math.atan2((y - CENTRE[1]) / LB, (x - CENTRE[0]) / LA)) % 360.0


def offset_of(x, y):
    """Ring offset of a point (the o with ((x-cx)/(A+o))^2 + ((y-cy)/(B+o))^2 = 1)."""
    dx, dy = x - CENTRE[0], y - CENTRE[1]
    lo, hi = -min(LA, LB) + 50.0, 9000.0
    for _ in range(50):
        mid = (lo + hi) / 2.0
        if (dx / (LA + mid)) ** 2 + (dy / (LB + mid)) ** 2 > 1.0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


def cm_per_deg(th, off):
    a, b = rp(th, off), rp(th + 0.01, off)
    return math.hypot(b[0] - a[0], b[1] - a[1]) / 0.01


def plane_theta(fn, off, t_guess, span=3.0):
    """Ring angle near t_guess where the ring at this offset crosses the plane fn(x, y) = 0 (fn is a signed distance).
    Falls back to t_guess when the plane doesn't cross within +-span degrees."""
    lo, hi = t_guess - span, t_guess + span
    flo, fhi = fn(*rp(lo, off)), fn(*rp(hi, off))
    if (flo < 0) == (fhi < 0):
        return t_guess
    for _ in range(50):
        mid = (lo + hi) / 2.0
        fm = fn(*rp(mid, off))
        if (fm < 0) == (flo < 0):
            lo, flo = mid, fm
        else:
            hi = mid
    return (lo + hi) / 2.0


def samples(t0, t1, radius, step_cm):
    """Angles from t0 to t1 (inclusive) so that chords at this radius are at most step_cm."""
    span = t1 - t0
    if span <= 1e-6:
        return [t0, t1]
    n = max(1, int(math.ceil(math.radians(span) * radius / step_cm)))
    return [t0 + span * i / n for i in range(n + 1)]


def in_site(x, y, pad=0.0):
    return SITE[0] + pad <= x <= SITE[1] - pad and SITE[2] + pad <= y <= SITE[3] - pad


# ------------------------------------------------------------------ landscape traces
_BARE = {}


def is_bare(a):
    """True when a trace hit is bare ground: the landscape, the old or re-laid ground planes (job 54's rwr_ pieces), or
    any mesh 200 m+ across both ways (terrain to city_clear). Anything else is another job's surface."""
    if a is None:
        return True
    k = id(a)
    if k not in _BARE:
        cls = a.get_class().get_name()
        label = a.get_actor_label()
        bare = cls.startswith(("Landscape", "WorldPartitionHLOD")) or label.startswith(("rwr_", "bay_ground"))
        if not bare:
            try:
                e = a.get_actor_bounds(False)[1]
                bare = 2.0 * e.x > CC.TERRAIN_SPAN and 2.0 * e.y > CC.TERRAIN_SPAN
            except Exception:  # noqa: BLE001
                bare = False
        _BARE[k] = (bare, label)
    return _BARE[k][0]


def ground_hit(x, y, top, bottom):
    """(z, actor) of the ground at x, y (any mesh but the River Walk's own and HLOD stand-ins), traced from `top` down
    to `bottom`: just above the expected level, never from the sky. (None, None) when nothing is there."""
    if _world[0] is None:
        _world[0] = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    ign = list(_IGN)
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(_world[0], unreal.Vector(x, y, top), unreal.Vector(x, y, bottom),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ign,
                                                   unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None, None
        t = h.to_tuple()
        if not t[0]:
            return None, None
        a = t[9] if len(t) > 9 else None
        # past HLOD stand-ins and every River Walk job's pieces, this script's own included: _IGN was taken before
        # this run built anything, and the paving it lays would otherwise read as another job's surface
        if a is not None and ("HLOD" in a.get_class().get_name() or "HLOD" in a.get_actor_label()
                              or a.get_actor_label().startswith(RW_PREFIXES)):
            ign.append(a)
            continue
        return t[5].z, a
    return None, None


_GZ = {}
OTHER = {}         # labels of other jobs' surfaces found under the paving (logged)


def gz(x, y):
    """Street-level ground under x, y (cached): z, or None when there is none near street level or it is not bare."""
    k = (round(x, 1), round(y, 1))
    if k not in _GZ:
        z, a = ground_hit(x, y, G + 60.0, G - 120.0)
        if z is not None and not is_bare(a):
            lab = _BARE[id(a)][1]
            OTHER[lab] = OTHER.get(lab, 0) + 1
            z = None
        _GZ[k] = z
    return _GZ[k]


# ------------------------------------------------------------------ materials
_pos = [0]


def node(m, cls, props=None, **ins):
    _pos[0] += 1
    e = mel.create_material_expression(m, cls, -1400 + (_pos[0] % 12) * 130, (_pos[0] // 12) * 130)
    for k, v in (props or {}).items():
        e.set_editor_property(k, v)
    for pin, v in ins.items():
        pn = "" if pin in ("Input", "VectorInput") else pin
        ok = mel.connect_material_expressions(v[0], v[1], e, pn) if isinstance(v, tuple) else \
            mel.connect_material_expressions(v, "", e, pn)
        if not ok:
            log(f"  node {cls.__name__}: input {pin} did not connect")
    return e


def const(m, v):
    e = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -1500, _pos[0] * 20)
    e.set_editor_property("r", float(v))
    _pos[0] += 1
    return e


def const3(m, rgb):
    e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -1500, _pos[0] * 20)
    e.set_editor_property("constant", unreal.LinearColor(r=rgb[0], g=rgb[1], b=rgb[2], a=1.0))
    _pos[0] += 1
    return e


def custom(m, code, out_n, **ins):
    e = mel.create_material_expression(m, unreal.MaterialExpressionCustom, -700, _pos[0] * 20)
    _pos[0] += 1
    e.set_editor_property("code", code)
    e.set_editor_property("output_type", {1: unreal.CustomMaterialOutputType.CMOT_FLOAT1,
                                          3: unreal.CustomMaterialOutputType.CMOT_FLOAT3,
                                          4: unreal.CustomMaterialOutputType.CMOT_FLOAT4}[out_n])
    lst = []
    for k in ins:
        ci = unreal.CustomInput()
        ci.set_editor_property("input_name", k)
        lst.append(ci)
    e.set_editor_property("inputs", lst)
    for k, v in ins.items():
        ok = mel.connect_material_expressions(v, "", e, k)
        if not ok:
            log(f"  custom node: input {k} did not connect")
    return e


def new_material(name):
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
    return m


NOISE = """
float3 p = WP * SCALE;
float amp = 0.5;
float n = 0.0;
for (int o = 0; o < 4; o++)
{
    float3 i0 = floor(p);
    float3 f = frac(p);
    f = f * f * (3.0 - 2.0 * f);
    float c[8];
    for (int k = 0; k < 8; k++)
    {
        float kf = k;
        float3 q = i0 + float3(fmod(kf, 2.0), fmod(floor(kf / 2.0), 2.0), floor(kf / 4.0));
        q = frac(q * 0.3183099 + 0.1) * 17.0;
        c[k] = frac(q.x * q.y * q.z * (q.x + q.y + q.z));
    }
    n += amp * lerp(lerp(lerp(c[0], c[1], f.x), lerp(c[2], c[3], f.x), f.y), lerp(lerp(c[4], c[5], f.x), lerp(c[6], c[7], f.x), f.y), f.z);
    p *= 2.03;
    amp *= 0.5;
}
n = saturate(n * 1.07);
"""

# Flag layout (as rw_banks.py): on horizontal faces inside the loop the courses follow the rings (v across them),
# elsewhere a world grid; vertical faces are coursed along their own face. INLOOP_MAX 1.5 reaches the plaza's far edge;
# the paths use 0 (always the world grid, so a path never changes pattern part way along).
LAYOUT = """
float2 dd = WP.xy - float2(CX, CY);
float rl = max(length(dd), 1.0);
float2 rd = dd / rl;
float2 nxy = N.xy / max(length(N.xy), 0.0001);
float facing = abs(dot(nxy, rd));
float horiz = step(0.7, abs(N.z));
float ang = atan2(dd.y / LB, dd.x / LA);
float rn = length(float2(dd.x / LA, dd.y / LB));
float inloop = step(0.55, rn) * step(rn, INLOOP_MAX);
float2 tring = float2(-rd.y, rd.x);
float2 tflat = float2(-nxy.y, nxy.x);
float useRing = step(0.97, facing) * inloop;
float uV = lerp(dot(WP.xy, tflat), ang * 9800.0, useRing);
float3 tuV = lerp(float3(tflat, 0.0), float3(tring, 0.0), useRing);
float uH = lerp(WP.x, ang * rl, inloop);
float vH = lerp(WP.y, (rn - 1.0) * 8600.0, inloop);
float3 tuH = lerp(float3(1.0, 0.0, 0.0), float3(tring, 0.0), inloop);
float3 tvH = lerp(float3(0.0, 1.0, 0.0), float3(rd, 0.0), inloop);
float u = lerp(uV, uH, horiz);
float v = lerp(WP.z, vH, horiz);
float3 tu = lerp(tuV, tuH, horiz);
float3 tv = lerp(float3(0.0, 0.0, 1.0), tvH, horiz);
float rowH = lerp(CH, RH, horiz);
float vv = v + 50000.0;
float row = floor(vv / rowH);
float vc = vv - row * rowH;
float bl = lerp(BL0 + BL1 * frac(sin(row * 12.9898 + 4.1) * 43758.5453), PL, horiz);
float uu = u + 50000.0 + row * lerp(53.0, PL * 0.5, horiz);
float bi = floor(uu / bl);
float uc = uu - bi * bl;
float id = frac(sin(bi * 78.233 + row * 12.9898) * 43758.5453);
float du = min(uc, bl - uc);
float dv = min(vc, rowH - vc);
float joint = (1.0 - smoothstep(JW, JW + 0.35, min(du, dv))) * JOINTS;
"""

STONE_COLOUR = NOISE.replace("SCALE", "0.045") + LAYOUT + """
float3 base = float3(BASE_R, BASE_G, BASE_B);
float tone = lerp(0.88, 1.07, id);
float warm = step(0.8, frac(id * 7.31));
float3 col = base * tone * (0.92 + 0.14 * n);
col = lerp(col, col * float3(1.04, 1.0, 0.93), warm * 0.6);
float fleck = frac(sin(dot(floor(WP * 0.9), float3(31.7, 11.3, 57.1))) * 24634.63);
col = lerp(col, col * 0.78, step(0.965, fleck));
col = lerp(col, col * 0.42, joint);
float rough = lerp(ROUGH + 0.08 * (n - 0.5), 0.92, joint);
return float4(saturate(col), rough);
"""

STONE_NORMAL = LAYOUT + """
float bu = (1.0 - smoothstep(JW, JW + BEV, du)) * (1.0 - joint);
float bv = (1.0 - smoothstep(JW, JW + BEV, dv)) * (1.0 - joint);
float su = (uc < bl * 0.5) ? -1.0 : 1.0;
float sv = (vc < rowH * 0.5) ? -1.0 : 1.0;
float3 nn = N + 0.55 * JOINTS * (bu * su * tu + bv * sv * tv);
return normalize(nn);
"""

GRANITE = NOISE.replace("SCALE", "0.08") + LAYOUT.replace("CH, RH", "300.0, 300.0") + """
float g = frac(sin(dot(floor(WP * 2.2), float3(12.9898, 78.233, 37.719))) * 43758.5453);
float3 col = float3(0.040, 0.041, 0.044) * (0.85 + 0.3 * n);
col = lerp(col, float3(0.20, 0.20, 0.21), step(0.93, g));
col = lerp(col, float3(0.012, 0.012, 0.013), step(g, 0.06));
float j = 1.0 - smoothstep(0.35, 0.7, du);
col = lerp(col, col * 0.5, j);
return float4(col, lerp(0.40, 0.8, j));
"""


def _fill(code, **kw):
    rep = {"CX": CENTRE[0], "CY": CENTRE[1], "LA": LA, "LB": LB, "INLOOP_MAX": 1.5}
    rep.update(kw)
    for k in sorted(rep, key=len, reverse=True):
        code = code.replace(k, f"{float(rep[k]):.4f}" if isinstance(rep[k], (int, float)) else str(rep[k]))
    return code


def stone_material(name, base, rough, ch=45.0, rh=40.0, bl0=85.0, bl1=55.0, pl=60.0, jw=0.5, bev=2.2, inloop=1.5):
    """Procedural stone flags (joints, bevelled arrises in a world-space normal), as rw_banks.py."""
    m = new_material(name)
    kw = dict(BASE_R=base[0], BASE_G=base[1], BASE_B=base[2], ROUGH=rough, JOINTS=1.0, CH=ch, RH=rh, BL0=bl0, BL1=bl1,
              PL=pl, JW=jw, BEV=bev, INLOOP_MAX=inloop)
    wp = node(m, unreal.MaterialExpressionWorldPosition)
    nv = node(m, unreal.MaterialExpressionVertexNormalWS)
    c = custom(m, _fill(STONE_COLOUR, **kw), 4, WP=wp, N=nv)
    rgb = node(m, unreal.MaterialExpressionComponentMask, {"r": True, "g": True, "b": True, "a": False}, Input=c)
    ro = node(m, unreal.MaterialExpressionComponentMask, {"r": False, "g": False, "b": False, "a": True}, Input=c)
    mel.connect_material_property(rgb, "", MP.MP_BASE_COLOR)
    mel.connect_material_property(ro, "", MP.MP_ROUGHNESS)
    mel.connect_material_property(const(m, 0.0), "", MP.MP_METALLIC)
    try:
        m.set_editor_property("tangent_space_normal", False)
        nn = custom(m, _fill(STONE_NORMAL, **kw), 3, WP=wp, N=nv)
        mel.connect_material_property(nn, "", MP.MP_NORMAL)
    except Exception as e:  # noqa: BLE001
        log(f"  {name}: bevel normal skipped ({e})")
    mel.recompile_material(m)
    return m


def granite_material(name):
    m = new_material(name)
    wp = node(m, unreal.MaterialExpressionWorldPosition)
    nv = node(m, unreal.MaterialExpressionVertexNormalWS)
    c = custom(m, _fill(GRANITE, BASE_R=0, BASE_G=0, BASE_B=0, ROUGH=0.5, JOINTS=1.0, CH=45.0, RH=40.0, BL0=150.0,
                        BL1=0.0, PL=150.0, JW=0.4, BEV=1.0), 4, WP=wp, N=nv)
    rgb = node(m, unreal.MaterialExpressionComponentMask, {"r": True, "g": True, "b": True, "a": False}, Input=c)
    ro = node(m, unreal.MaterialExpressionComponentMask, {"r": False, "g": False, "b": False, "a": True}, Input=c)
    mel.connect_material_property(rgb, "", MP.MP_BASE_COLOR)
    mel.connect_material_property(ro, "", MP.MP_ROUGHNESS)
    mel.connect_material_property(const(m, 0.0), "", MP.MP_METALLIC)
    mel.recompile_material(m)
    return m


def glow_material(name, base, emissive, rough=0.5):
    """A flat colour with an emissive glow (the map's water, lines and marks)."""
    m = new_material(name)
    mel.connect_material_property(const3(m, base), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(const3(m, emissive), "", MP.MP_EMISSIVE_COLOR)
    mel.connect_material_property(const(m, rough), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(const(m, 0.0), "", MP.MP_METALLIC)
    mel.recompile_material(m)
    return m


def reuse(path, fallback):
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        m = unreal.load_asset(path)
        if m is not None:
            return m
    log(f"  {path} missing: using {fallback.get_name() if fallback is not None else 'nothing'}")
    return fallback


def build_materials():
    M = {}
    # pale limestone flags, larger than job 55's walkway flags (street scale), ring-coursed round the loop
    M["paving"] = stone_material("M_RWS_Paving", (0.62, 0.59, 0.52), 0.64, rh=60.0, pl=90.0, jw=0.3, bev=1.4)
    M["path"] = stone_material("M_RWS_PathPaving", (0.62, 0.59, 0.52), 0.64, rh=60.0, pl=90.0, jw=0.3, bev=1.4,
                               inloop=0.0)
    M["granite"] = granite_material("M_RWS_Granite")
    M["glass"] = reuse("/Game/Materials/M_Glass", M["granite"])
    M["steel"] = reuse("/Game/City/StreetLife/M_Lifex_BrushedSteel", reuse("/Game/Materials/M_Steel", M["granite"]))
    M["black"] = reuse("/Game/Bay/ParkDetail/M_ParkX_BlackMetal", reuse("/Game/Materials/Exterior/M_Ext_Black",
                                                                        M["granite"]))
    M["lantern"] = reuse("/Game/Materials/Exterior/M_Ext_WarmStrip", M["paving"])
    M["led"] = M["lantern"]
    # photoreal pass: a brighter warm core inside the lantern panes, and pale-grey composite bench slats
    # (no brown timber anywhere on the street)
    M["core"] = glow_material("M_RWS_LanternCore", (0.95, 0.82, 0.60), (3.2, 2.4, 1.5), 0.4)
    M["slat"] = glow_material("M_RWS_BenchSlat", (0.52, 0.53, 0.55), (0.0, 0.0, 0.0), 0.55)
    M["soil"] = reuse("/Game/City/StreetLife/M_Lifex_Soil", M["granite"])
    M["bark"] = reuse("/Game/Bay/ParkDetail/MI_ParkX_BarkDark", reuse("/Game/City/StreetLife/MI_Lifex_BarkDark",
                                                                       M["black"]))
    M["leaf"] = reuse("/Game/Bay/ParkDetail/MI_ParkX_Leaf_oak", None)
    M["leaf2"] = reuse("/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a", M["leaf"])
    M["bloom"] = reuse("/Game/Bay/ParkDetail/MI_ParkX_Leaf_bloomw", M["leaf2"])
    M["map_panel"] = glow_material("M_RWS_MapPanel", (0.010, 0.014, 0.024), (0.004, 0.007, 0.016), 0.3)
    M["map_water"] = glow_material("M_RWS_MapWater", (0.05, 0.25, 0.55), (0.10, 0.55, 1.6), 0.3)
    M["map_line"] = glow_material("M_RWS_MapLine", (0.80, 0.76, 0.66), (1.6, 1.35, 0.95), 0.4)
    M["map_here"] = glow_material("M_RWS_MapHere", (0.9, 0.35, 0.10), (6.0, 1.8, 0.35), 0.4)
    return M


# ------------------------------------------------------------------ generated meshes
class MeshB:
    """Triangle soup by material section; every face gets its own vertices with the normals given."""

    def __init__(self):
        self.secs = {}
        self.order = []

    def _sec(self, sec):
        if sec not in self.secs:
            self.secs[sec] = ([], [], [], [])
            self.order.append(sec)
        return self.secs[sec]

    def poly(self, sec, pts, want, nrms=None):
        """A convex polygon (3D points in order), fanned from its first point, wound to face `want`."""
        if len(pts) < 3:
            return
        cr = (0.0, 0.0, 0.0)
        for i in range(1, len(pts) - 1):
            c = _cross(_sub(pts[i], pts[0]), _sub(pts[i + 1], pts[0]))
            cr = (cr[0] + c[0], cr[1] + c[1], cr[2] + c[2])
        ln = math.sqrt(_dot(cr, cr))
        if ln < 1e-4:
            return
        f = 1.0 if _dot(cr, want) >= 0.0 else -1.0
        if nrms is None:
            nrms = [(f * cr[0] / ln, f * cr[1] / ln, f * cr[2] / ln)] * len(pts)
        V, Nn, U, T = self._sec(sec)
        b = len(V)
        for p, n in zip(pts, nrms):
            V.append(p)
            Nn.append(n)
            U.append(((p[0] + p[1]) / 100.0, p[2] / 100.0) if abs(n[2]) < 0.7 else (p[0] / 100.0, p[1] / 100.0))
        for i in range(1, len(pts) - 1):
            T.append((b, b + i, b + i + 1) if f > 0 else (b, b + i + 1, b + i))

    def quad(self, sec, pts, nrms, want):
        self.poly(sec, pts, want, nrms)

    def empty(self):
        return not self.order


def ring_prism(mb, sec, ths, o_a, o_b, z0, z1, end0=None, end1=None):
    """A closed strip between two ring offsets over the angles ths, from z0 to z1 (as rw_banks.py). end0 / end1:
    planes (signed distance functions) the first / last end is cut flush to; else the ring's own cross-section.
    No bottom face (it lies on the ground or on job 56's cornice)."""
    lo, hi = min(o_a, o_b), max(o_a, o_b)
    n = len(ths)
    tlo, thi = list(ths), list(ths)
    if end0 is not None:
        tlo[0], thi[0] = plane_theta(end0, lo, ths[0]), plane_theta(end0, hi, ths[0])
    if end1 is not None:
        tlo[-1], thi[-1] = plane_theta(end1, lo, ths[-1]), plane_theta(end1, hi, ths[-1])
    plo = [rp(t, lo) for t in tlo]
    phi = [rp(t, hi) for t in thi]
    nlo = [nrm(t, lo) for t in tlo]
    nhi = [nrm(t, hi) for t in thi]
    up = (0.0, 0.0, 1.0)
    for i in range(n - 1):
        j = i + 1
        a, b, c, d = plo[i], phi[i], phi[j], plo[j]
        mb.quad(sec, [(a[0], a[1], z1), (b[0], b[1], z1), (c[0], c[1], z1), (d[0], d[1], z1)], None, up)
        ni, nj = nlo[i], nlo[j]
        w = (-(ni[0] + nj[0]), -(ni[1] + nj[1]), 0.0)
        mb.quad(sec, [(a[0], a[1], z0), (d[0], d[1], z0), (d[0], d[1], z1), (a[0], a[1], z1)],
                [(-ni[0], -ni[1], 0.0), (-nj[0], -nj[1], 0.0), (-nj[0], -nj[1], 0.0), (-ni[0], -ni[1], 0.0)], w)
        ni, nj = nhi[i], nhi[j]
        w = (ni[0] + nj[0], ni[1] + nj[1], 0.0)
        mb.quad(sec, [(b[0], b[1], z0), (c[0], c[1], z0), (c[0], c[1], z1), (b[0], b[1], z1)],
                [(ni[0], ni[1], 0.0), (nj[0], nj[1], 0.0), (nj[0], nj[1], 0.0), (ni[0], ni[1], 0.0)], w)
    for idx, nb in ((0, 1), (n - 1, n - 2)):
        a, b = plo[idx], phi[idx]
        m_in = ((plo[nb][0] + phi[nb][0]) / 2.0, (plo[nb][1] + phi[nb][1]) / 2.0)
        m_end = ((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0)
        w = (m_end[0] - m_in[0], m_end[1] - m_in[1], 0.0)
        mb.quad(sec, [(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)], None, w)


def build_mesh(name, mb):
    """A static mesh asset in ASSETS from a MeshB (world-space vertices; the actor stands at the origin)."""
    path = f"{ASSETS}/{name}"
    sm = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if sm is None:
        sm = tools.create_asset(name, ASSETS, unreal.StaticMesh, None)
    d = unreal.StaticMesh.create_static_mesh_description(sm)
    nv = sum(len(mb.secs[s][0]) for s in mb.order)
    d.reserve_new_vertices(nv)
    d.reserve_new_vertex_instances(nv)
    d.reserve_new_triangles(sum(len(mb.secs[s][3]) for s in mb.order))
    for sec in mb.order:
        V, Nn, U, T = mb.secs[sec]
        vi = []
        for p, n, uv in zip(V, Nn, U):
            vid = d.create_vertex()
            d.set_vertex_position(vid, unreal.Vector(p[0], p[1], p[2]))
            ins = d.create_vertex_instance(vid)
            d.set_vertex_instance_uv(ins, unreal.Vector2D(uv[0], uv[1]), 0)
            try:
                d.set_vertex_instance_normal(ins, unreal.Vector(n[0], n[1], n[2]))
            except Exception:  # noqa: BLE001
                pass
            vi.append(ins)
        pg = d.create_polygon_group()
        d.set_polygon_group_material_slot_name(pg, sec)
        for a, b, c in T:
            d.create_triangle(pg, [vi[a], vi[c], vi[b]] if FLIP else [vi[a], vi[b], vi[c]])
    sm.build_from_static_mesh_descriptions([d], False, False)
    want = [MATS[s] for s in mb.order]
    for i in range(len(sm.static_materials), len(want)):
        sm.add_material(want[i])
    try:      # walkable: collide with the render triangles
        bs = sm.get_editor_property("body_setup")
        if bs is not None:
            bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    except Exception:  # noqa: BLE001
        pass
    return sm


def mesh_actor(label, mb, sub=""):
    """Builds the mesh asset and one static actor for it. Returns None when the builder is empty."""
    if mb.empty():
        return None
    sm = build_mesh("SM_RWS_" + label, mb)
    a = ea.spawn_actor_from_object(sm, unreal.Vector(0.0, 0.0, 0.0), unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + sub)
    c = a.static_mesh_component
    c.set_mobility(unreal.ComponentMobility.STATIC)
    for i, s in enumerate(mb.order):
        c.set_material(i, MATS[s])
    count("mesh_actors")
    return a


# ------------------------------------------------------------------ instancing, lights, text
_sds = [None]
NO_SHADOW = ("glass", "led", "lantern", "core", "map_panel", "map_water", "map_line", "map_here")


def xform(x, y, z, yaw, pitch, sx, sy, sz, roll=0.0):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def ism_actor(label, sm, mat, transforms, shadow=True, sub=""):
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
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", shadow)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts the attach
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            mel.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + sub)
    return a


class Batch:
    """Queues instances by (part, mesh, material); each becomes one ISM actor carrying every instance."""

    def __init__(self, sub):
        self.q = {}
        self.sub = sub

    def add(self, key, mesh, mat, t):
        self.q.setdefault((key, mesh, mat), []).append(t)

    def box(self, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, key=None):
        if sx < 0.05 or sy < 0.05 or sz < 0.05:
            return
        self.add(key or mat, CUBE, mat, xform(x, y, z, yaw, pitch, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, mat, x, y, z0, z1, dia, key=None):
        self.add(key or (mat + "_cyl"), CYL, mat, xform(x, y, (z0 + z1) / 2.0, 0.0, 0.0, dia / 100.0, dia / 100.0,
                                                        (z1 - z0) / 100.0))

    def flush(self):
        n = 0
        seen = {}
        for (key, mesh, mat), ts in self.q.items():
            if MATS.get(mat) is None:
                continue
            label = f"{self.sub.lower()}_{key}"
            seen[label] = seen.get(label, 0) + 1
            if seen[label] > 1:
                label += f"_{seen[label]}"
            ism_actor(label, mesh, MATS[mat], ts, mat not in NO_SHADOW, "/" + self.sub)
            n += len(ts)
        count("instances", n)
        self.q = {}


class Fr:
    """A local frame: origin c, s along unit t, n along unit nv, z up. Boxes in it become instances."""

    def __init__(self, c, t, nv):
        self.c = (float(c[0]), float(c[1]))
        self.t = unit2(t)
        self.nv = unit2(nv)
        self.yaw = math.degrees(math.atan2(self.t[1], self.t[0]))

    def pt(self, s, n):
        return (self.c[0] + self.t[0] * s + self.nv[0] * n, self.c[1] + self.t[1] * s + self.nv[1] * n)

    def local(self, p):
        d = (p[0] - self.c[0], p[1] - self.c[1])
        return (d[0] * self.t[0] + d[1] * self.t[1], d[0] * self.nv[0] + d[1] * self.nv[1])

    def rect(self, s0, s1, n0, n1):
        return [self.pt(s0, n0), self.pt(s1, n0), self.pt(s1, n1), self.pt(s0, n1)]

    def box(self, B, mat, s0, s1, n0, n1, z0, z1, key=None):
        x, y = self.pt((s0 + s1) / 2.0, (n0 + n1) / 2.0)
        B.box(mat, x, y, (z0 + z1) / 2.0, abs(s1 - s0), abs(n1 - n0), abs(z1 - z0), self.yaw, 0.0, key)


def point_light(label, x, y, z, cd, radius, color=(255, 196, 140)):
    lamp = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = lamp.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(cd))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255))
    c.set_editor_property("cast_shadows", False)
    lamp.set_actor_label(P + label)
    lamp.set_folder_path(FOLDER + "/Lights")
    count("lights")
    return lamp


_TEXT = [None, False]


def text_at(label, text, x, y, z, yaw, size, color=(255, 236, 205)):
    """A lit TextRender (its own actor); it reads from the side its +x faces (as rw_lounges.py)."""
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", text)
    except Exception:  # noqa: BLE001
        c.set_text(text)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log(f"  text alignment not set for {label}: {e}")
    if not _TEXT[1]:
        _TEXT[1] = True
        if unreal.EditorAssetLibrary.does_asset_exist(TEXT_MAT):
            _TEXT[0] = unreal.load_asset(TEXT_MAT)
        else:
            log(f"  {TEXT_MAT} missing: signs use the default text material")
    if _TEXT[0] is not None:
        c.set_editor_property("text_material", _TEXT[0])
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Signs")
    count("sign_texts")
    return a


# ------------------------------------------------------------------ plan polygons
def area2(poly):
    return sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1]
               for i in range(len(poly))) / 2.0


def ccw(poly):
    return list(poly) if area2(poly) >= 0.0 else list(reversed(poly))


def clip_half(poly, a, b, c):
    """The part of a convex polygon where a*x + b*y + c >= 0 (Sutherland-Hodgman against one line)."""
    out = []
    n = len(poly)
    for i in range(n):
        p, q = poly[i], poly[(i + 1) % n]
        fp, fq = a * p[0] + b * p[1] + c, a * q[0] + b * q[1] + c
        if fp >= 0.0:
            out.append(p)
        if (fp >= 0.0) != (fq >= 0.0):
            t = fp / (fp - fq)
            out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    clean = []
    for p in out:
        if not clean or abs(p[0] - clean[-1][0]) + abs(p[1] - clean[-1][1]) > 1e-6:
            clean.append(p)
    if len(clean) > 1 and abs(clean[0][0] - clean[-1][0]) + abs(clean[0][1] - clean[-1][1]) <= 1e-6:
        clean.pop()
    return clean if len(clean) >= 3 and abs(area2(clean)) > 1.0 else []


def edge_line(p, q, inside=True):
    """(a, b, c) with a*x + b*y + c >= 0 on the left of p->q (the inside of a counter-clockwise polygon)."""
    a, b = -(q[1] - p[1]), q[0] - p[0]
    ln = math.hypot(a, b) or 1.0
    a, b = a / ln, b / ln
    c = -(a * p[0] + b * p[1])
    return (a, b, c) if inside else (-a, -b, -c)


def subtract(poly, obs):
    """Convex pieces of the convex polygon `poly` outside the convex polygon `obs` (both counter-clockwise)."""
    out = []
    rem = poly
    n = len(obs)
    for i in range(n):
        if not rem:
            break
        p, q = obs[i], obs[(i + 1) % n]
        piece = clip_half(rem, *edge_line(p, q, inside=False))
        if piece:
            out.append(piece)
        rem = clip_half(rem, *edge_line(p, q, inside=True))
    return out


def bbox(poly):
    return (min(p[0] for p in poly), max(p[0] for p in poly), min(p[1] for p in poly), max(p[1] for p in poly))


def bb_hit(a, b, m=0.0):
    return a[0] - m < b[1] and b[0] - m < a[1] and a[2] - m < b[3] and b[2] - m < a[3]


def convex_overlap(Pp, Q, gap=0.0):
    """True when two convex polygons come closer than `gap` (separating axes over both polygons' edges)."""
    for poly in (Pp, Q):
        n = len(poly)
        for i in range(n):
            a, b, c = edge_line(poly[i], poly[(i + 1) % n], inside=False)
            if all(a * x + b * y + c >= gap for x, y in (Q if poly is Pp else Pp)):
                return False
    return True


def point_in(poly, x, y):
    n = len(poly)
    for i in range(n):
        a, b, c = edge_line(poly[i], poly[(i + 1) % n])
        if a * x + b * y + c < -1e-6:
            return False
    return True


class Obstacles:
    """Convex plan polygons the paving stays out of (and the furniture keeps clear of), with a coarse hash."""

    CELL = 1000.0

    def __init__(self):
        self.items = []
        self.grid = {}

    def add(self, name, poly):
        poly = ccw(poly)
        bb = bbox(poly)
        i = len(self.items)
        self.items.append((name, poly, bb))
        for cx in range(int(math.floor(bb[0] / self.CELL)), int(math.floor(bb[1] / self.CELL)) + 1):
            for cy in range(int(math.floor(bb[2] / self.CELL)), int(math.floor(bb[3] / self.CELL)) + 1):
                self.grid.setdefault((cx, cy), []).append(i)

    def near(self, bb, m=0.0):
        seen = set()
        for cx in range(int(math.floor((bb[0] - m) / self.CELL)), int(math.floor((bb[1] + m) / self.CELL)) + 1):
            for cy in range(int(math.floor((bb[2] - m) / self.CELL)), int(math.floor((bb[3] + m) / self.CELL)) + 1):
                for i in self.grid.get((cx, cy), ()):
                    if i not in seen and bb_hit(bb, self.items[i][2], m):
                        seen.add(i)
                        yield self.items[i]

    def cut(self, poly):
        pieces = [poly]
        for _, obs, _ in self.near(bbox(poly)):
            nxt = []
            for pc in pieces:
                nxt.extend(subtract(pc, obs))
            pieces = nxt
            if not pieces:
                break
        return pieces

    def hit(self, poly, gap):
        for name, obs, _ in self.near(bbox(poly), gap + 1.0):
            if convex_overlap(poly, obs, gap):
                return name
        return None


def site_clip(poly):
    x0, x1, y0, y1 = SITE[0] + SITE_IN, SITE[1] - SITE_IN, SITE[2] + SITE_IN, SITE[3] - SITE_IN
    for a, b, c in ((1.0, 0.0, -x0), (-1.0, 0.0, x1), (0.0, 1.0, -y0), (0.0, -1.0, y1)):
        poly = clip_half(poly, a, b, c)
        if not poly:
            return []
    return poly


# ------------------------------------------------------------------ the other River Walk jobs, from their plans
def stair_steps(flights):
    """Total run of a stair (rw_banks.py stair_steps)."""
    r = 0.0
    for fi, nf in enumerate(flights):
        for j in range(nf):
            if j == nf - 1:
                r += BOTTOM if fi == len(flights) - 1 else LANDING
            else:
                r += TREAD
    return r


def stair_notch(th, idx):
    """Plan rectangle of job 55's outer stair at th (its notch, threshold, back and end walls, their copings and glass),
    0.5 cm proud all round. A copy of rw_banks.py Stair's frame: must match it."""
    W = W_OFF
    length = stair_steps([9, 10, 9])
    dirn = 1.0 if idx % 2 == 0 else -1.0
    fr = Fr(rp(th, W), tng(th, W), nrm(th, W))

    def theta_for_s(f, s):
        return plane_theta(lambda x, y: f.local((x, y))[0] - s, W, th, 20.0)

    s_far = length / 2.0 + END_W
    ends = [theta_for_s(fr, s) for s in (-s_far, s_far)]
    n_end = sum(fr.local(rp(t, W))[1] for t in ends) / 2.0
    fr = Fr(fr.pt(0.0, n_end / 2.0), fr.t, fr.nv)
    s_top = -dirn * length / 2.0
    s_a, s_b = sorted((s_top + dirn * -HEAD, s_top + dirn * (length + END_W)))
    head = fr.pt(s_top + dirn * -HEAD, (30.0 + DP.STAIR_W) / 2.0)
    # the way on: from the first riser back over the threshold and HEAD_WAY on along the stair, out to HEAD_WAY behind
    # its back wall (the threshold is open on its bank side too); the paving runs through it, furniture keeps out
    w0, w1 = sorted((s_top, s_top + dirn * -(HEAD + HEAD_WAY)))
    way = fr.rect(w0, w1, -4.0, BACK1 + HEAD_WAY)
    return (fr.rect(s_a - 0.5, s_b + 0.5, -400.0, BACK1 + 0.5), head, (theta_for_s(fr, s_a), theta_for_s(fr, s_b)),
            way)


def bridge_end(th):
    """Plan rectangle round the outer end of job 55's footbridge at th: its deck ends at the plane through
    rp(th, W + 74) across its axis (rw_banks.py Bridge); 0.5 cm proud."""
    a = rp(th, -(W_OFF + COP_BACK))
    b = rp(th, W_OFF + COP_BACK)
    c = ((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0)
    ax = unit2((b[0] - a[0], b[1] - a[1]))
    half = math.hypot(b[0] - a[0], b[1] - a[1]) / 2.0
    fr = Fr(c, ax, (-ax[1], ax[0]))
    return fr.rect(half - 400.0, half + 0.5, -BR_W / 2.0 - 2.5, BR_W / 2.0 + 2.5)


class Unit:
    pass


def rwl_units():
    """Job 56's units as rw_lounges.py plans them (plan_units): each with its frame, its upper floors' plinth
    footprint (UP_X0 - 8 .. UP_X1 + 8 by the front chord less 2 x 110, plus 8; here 0.5 cm proud) and the boxes
    check_unit tests its upper floors against (aabbs(UP_X0 - 30, UP_X1 + 160, +-(hw + 20)), tiles of 4 m, grown by
    its 5 cm margin). Must match rw_lounges.py."""
    units = []
    for (a0, a1) in DP.OUTER_PLOTS:
        pts = [rp(a0 + (a1 - a0) * i / 40.0, W_OFF) for i in range(41)]
        arc = sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(40))
        n = max(1, int(round(arc / RWL_UNIT)))
        for k in range(n):
            u = Unit()
            u.plot = (a0, a1)
            u.th0 = a0 + (a1 - a0) * k / n
            u.th1 = a0 + (a1 - a0) * (k + 1) / n
            u.thm = (u.th0 + u.th1) / 2.0
            p0, p1 = rp(u.th0, W_OFF), rp(u.th1, W_OFF)
            wf = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
            hw = wf / 2.0 - 110.0
            yaw = math.radians(DP.at(u.thm, 0.0)[2])
            ex = (math.cos(yaw), math.sin(yaw))
            u.fr = Fr(rp(u.thm, W_OFF), (-ex[1], ex[0]), ex)      # s along +y of rw_lounges' frame, n along its +x
            u.foot = u.fr.rect(-hw - 8.5, hw + 8.5, RWL_UP_X0 - 8.5, RWL_UP_X1 + 8.5)
            u.boxes = []
            x0, x1, y0, y1 = RWL_UP_X0 - 30.0, RWL_UP_X1 + 160.0, -hw - 20.0, hw + 20.0
            nx = max(1, int(math.ceil(abs(x1 - x0) / 400.0)))
            ny = max(1, int(math.ceil(abs(y1 - y0) / 400.0)))
            for i in range(nx):
                for j in range(ny):
                    aa, ab = x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx
                    ba, bb_ = y0 + (y1 - y0) * j / ny, y0 + (y1 - y0) * (j + 1) / ny
                    q = [u.fr.pt(b_, a_) for a_ in (aa, ab) for b_ in (ba, bb_)]
                    u.boxes.append((min(p[0] for p in q) - 5.0, max(p[0] for p in q) + 5.0,
                                    min(p[1] for p in q) - 5.0, max(p[1] for p in q) + 5.0))
            u.built = False
            units.append(u)
    return units


def rwl_scan():
    """Job 56's pieces in the level: (actor count, [(x, y, z)] of every instance and component)."""
    n_act, pts = 0, []
    for a in ea.get_all_level_actors():
        if not a.get_actor_label().startswith("rwl_"):
            continue
        n_act += 1
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            if isinstance(c, unreal.InstancedStaticMeshComponent):
                for i in range(c.get_instance_count()):
                    t = c.get_instance_transform(i, True).translation
                    pts.append((t.x, t.y, t.z))
            else:
                o = unreal.SystemLibrary.get_component_bounds(c)[0]
                pts.append((o.x, o.y, o.z))
    return n_act, pts


def has_pier(a, pts):
    """Job 56 stands an end pier centred on ring offset W + 30 at each end of a built plot (rw_banks.py has_pier)."""
    c = rp(a, W_OFF + RWL_PIER_O)
    return any(math.hypot(x - c[0], y - c[1]) < 8.0 for x, y, _ in pts)


def rwl_bay_end_plane(a, dirn):
    """The plane job 55's coping stops at where its wall run meets job 56's end pier at plot boundary a (rw_banks.py
    rwl_bay_end_plane: job 56's end bay reach, plus 0.5 cm). Must match rw_banks.py and rw_lounges.py."""
    plot = next((p for p in DP.OUTER_PLOTS if abs((a - p[0] + 180.0) % 360.0 - 180.0) < 1e-6
                 or abs((a - p[1] + 180.0) % 360.0 - 180.0) < 1e-6), None)
    if plot is None:
        return None
    a0, a1 = plot
    pts = [rp(a0 + (a1 - a0) * i / 40.0, W_OFF) for i in range(41)]
    arc = sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(40))
    n = max(1, int(round(arc / RWL_UNIT)))
    nb = max(3, int(round(arc / n / RWL_BAY)))
    bay = (a1 - a0) / n / nb
    at_start = abs((a - a0 + 180.0) % 360.0 - 180.0) < 1e-6
    th0, th1 = (a0, a0 + bay) if at_start else (a1 - bay, a1)
    m0, m1 = rp(th0, W_OFF + 25.0), rp(th1, W_OFF + 25.0)
    ln = math.hypot(m1[0] - m0[0], m1[1] - m0[1])
    u = ((m1[0] - m0[0]) / ln, (m1[1] - m0[1]) / ln)
    if at_start:
        u = (-u[0], -u[1])                    # pointing out of the plot, into the wall run
    ref = rp(a, W_OFF)
    reach = -1e9
    for o0, o1 in ((0.0, 50.0), (-15.0, 55.0), (-3.0, 0.0)):
        p00, p10, p01, p11 = rp(th0, W_OFF + o0), rp(th1, W_OFF + o0), rp(th0, W_OFF + o1), rp(th1, W_OFF + o1)
        q0 = ((p00[0] + p01[0]) / 2.0, (p00[1] + p01[1]) / 2.0)
        q1 = ((p10[0] + p11[0]) / 2.0, (p10[1] + p11[1]) / 2.0)
        lq = math.hypot(q1[0] - q0[0], q1[1] - q0[1])
        uq = ((q1[0] - q0[0]) / lq, (q1[1] - q0[1]) / lq)
        vq = (-uq[1], uq[0])
        cx = (p00[0] + p10[0] + p01[0] + p11[0]) / 4.0
        cy = (p00[1] + p10[1] + p01[1] + p11[1]) / 4.0
        w = max(abs((p10[0] - p00[0]) * uq[0] + (p10[1] - p00[1]) * uq[1]),
                abs((p11[0] - p01[0]) * uq[0] + (p11[1] - p01[1]) * uq[1])) + 1.0
        d = max(abs((p01[0] - p00[0]) * vq[0] + (p01[1] - p00[1]) * vq[1]),
                abs((p11[0] - p10[0]) * vq[0] + (p11[1] - p10[1]) * vq[1]))
        for su in (-1.0, 1.0):
            for sv in (-1.0, 1.0):
                qx = cx + su * w / 2.0 * uq[0] + sv * d / 2.0 * vq[0]
                qy = cy + su * w / 2.0 * uq[1] + sv * d / 2.0 * vq[1]
                reach = max(reach, (qx - ref[0]) * u[0] + (qy - ref[1]) * u[1])
    s = reach + 0.5
    return lambda x, y: (x - ref[0]) * u[0] + (y - ref[1]) * u[1] - s


# ------------------------------------------------------------------ furniture (each stands on the paving top z)
LAMP_H = 430.0
GRATE = 150.0          # tree grate, square
GRATE_HOLE = GRATE + 1.0


def lamp(B, x, y, z, name):
    """A slim black lamp: bolted base plate, pole, collar, and a framed frosted lantern (four black
    corner posts, four thin glowing panes round a brighter core) under its cap; a point light in the lantern."""
    B.box("black", x, y, z + 22.5, 30.0, 30.0, 45.0, key="lamp_base")
    for sx in (-10.0, 10.0):
        for sy in (-10.0, 10.0):
            B.box("steel", x + sx, y + sy, z + 45.0, 4.0, 4.0, 4.0, key="lamp_bolt")
    B.cyl("black", x, y, z + 45.0, z + LAMP_H, 11.0, key="lamp_pole")
    B.box("black", x, y, z + LAMP_H + 3.0, 30.0, 30.0, 6.0, key="lamp_collar")
    for sx in (-10.0, 10.0):
        for sy in (-10.0, 10.0):
            B.box("black", x + sx, y + sy, z + LAMP_H + 33.0, 4.0, 4.0, 54.0, key="lamp_post")
    B.box("core", x, y, z + LAMP_H + 32.0, 12.0, 12.0, 44.0, key="lamp_core")
    for off in (12.0, -12.0):
        B.box("lantern", x + off, y, z + LAMP_H + 33.0, 1.6, 24.0, 50.0, key="lamp_pane")
        B.box("lantern", x, y + off, z + LAMP_H + 33.0, 24.0, 1.6, 50.0, key="lamp_pane")
    B.box("black", x, y, z + LAMP_H + 64.0, 36.0, 36.0, 8.0, key="lamp_cap")
    point_light(f"light_{name}", x, y, z + LAMP_H + 33.0, 260.0, 2200.0)
    count("lamps")


def lamp_foot(x, y, yaw):
    return Fr((x, y), (math.cos(math.radians(yaw)), math.sin(math.radians(yaw))),
              (-math.sin(math.radians(yaw)), math.cos(math.radians(yaw)))).rect(-18.0, 18.0, -18.0, 18.0)


def bench(B, x, y, z, yaw):
    """A backless bench: two dark granite blocks and five pale-grey composite slats on a slim black steel
    spine strap; its length along yaw. Same footprint, seat height and gaps as before."""
    f = Fr((x, y), (math.cos(math.radians(yaw)), math.sin(math.radians(yaw))),
           (-math.sin(math.radians(yaw)), math.cos(math.radians(yaw))))
    for s in (-70.0, 70.0):
        f.box(B, "granite", s - 9.0, s + 9.0, -23.0, 23.0, z, z + 40.0, key="bench_block")
    f.box(B, "black", -79.0, 79.0, -3.0, 3.0, z + 34.0, z + 40.0, key="bench_spine")
    for k in range(5):
        n0 = -23.0 + k * 9.5
        f.box(B, "slat", -88.0, 88.0, n0, n0 + 8.0, z + 40.0, z + 45.0, key="bench_slat")
    count("benches")


def bench_foot(x, y, yaw):
    f = Fr((x, y), (math.cos(math.radians(yaw)), math.sin(math.radians(yaw))),
           (-math.sin(math.radians(yaw)), math.cos(math.radians(yaw))))
    return f.rect(-90.0, 90.0, -25.0, 25.0)


def grate_ring(x, y, yaw):
    """Four points 15 cm outside a tree's grate hole: paving must be there for the tree to stand in it."""
    h = GRATE_HOLE / 2.0 + 15.0
    return tree_frame(x, y, yaw).rect(-h, h, -h, h)


def tree_frame(x, y, yaw):
    return Fr((x, y), (math.cos(math.radians(yaw)), math.sin(math.radians(yaw))),
              (-math.sin(math.radians(yaw)), math.cos(math.radians(yaw))))


# own seeded stream for the photoreal lean/tip detail, so the main stream's crowns and beds are untouched
_DETAIL = random.Random(5901)


def cypress(B, x, y, z_soil, rng, scale=1.0):
    """A columnar cypress: a short dark trunk with a slight natural lean and a tall narrow crown of leaf
    clusters, widest a third of the way up, with a leader tip. The lean and tip draw from their own seeded
    stream so the crown and bed layout from the main stream stays exactly as before."""
    if MATS.get("leaf") is None:
        return
    th = 230.0 * scale
    B.add("trunk", TRUNK, "bark", xform(x, y, z_soil + th / 2.0, rng.uniform(0, 360),
                                        _DETAIL.uniform(-3, 3), 0.22 * scale,
                                        0.22 * scale, th / 100.0))
    h0, h1 = 140.0 * scale, 820.0 * scale
    n = 10
    for k in range(n):
        t = k / (n - 1.0)
        w = (1.25 * math.sin(math.pi * (0.16 + 0.84 * t)) ** 0.6 * (1.0 - 0.62 * t) + 0.18) * scale
        h = h0 + (h1 - h0) * t
        mat = "leaf" if rng.random() < 0.8 else "leaf2"
        B.add(f"crown_{mat}", LEAF_MESH[k % 2], mat,
              xform(x + rng.uniform(-5, 5) * scale, y + rng.uniform(-5, 5) * scale, z_soil + h, rng.uniform(0, 360),
                    rng.uniform(-6, 6), w, w * rng.uniform(0.9, 1.1), w * 1.55))
    B.add("crown_leaf", LEAF_MESH[0], "leaf2",
          xform(x, y, z_soil + h1 + 28.0 * scale, _DETAIL.uniform(0, 360), 0.0, 0.30 * scale, 0.30 * scale,
                0.45 * scale))
    count("trees")


def tree_in_grate(B, x, y, z_top, yaw, rng):
    """A cypress in a black steel grate set flush in the paving (the paving leaves a hole 0.5 cm clear all round)."""
    f = tree_frame(x, y, yaw)
    h = GRATE / 2.0
    zg1, zg0 = z_top - 0.5, z_top - 2.5           # grate bars: their top 5 mm under the paving top
    z_soil = z_top - PAVE_UP - 1.0                # soil top: 1 cm under the ground line, 1.5 cm under the grate
    f.box(B, "soil", -h, h, -h, h, z_top - PAVE_UP - PAVE_DOWN, z_soil, key="grate_soil")
    f.box(B, "black", -h, h, -h, -h + 10.0, zg0, zg1, key="grate")                  # frame
    f.box(B, "black", -h, h, h - 10.0, h, zg0, zg1, key="grate")
    f.box(B, "black", -h, -h + 10.0, -h + 10.0, h - 10.0, zg0, zg1, key="grate")
    f.box(B, "black", h - 10.0, h, -h + 10.0, h - 10.0, zg0, zg1, key="grate")
    f.box(B, "black", -32.0, 32.0, -32.0, -25.0, zg0, zg1, key="grate")          # inner ring round the trunk
    f.box(B, "black", -32.0, 32.0, 25.0, 32.0, zg0, zg1, key="grate")
    f.box(B, "black", -32.0, -25.0, -25.0, 25.0, zg0, zg1, key="grate")
    f.box(B, "black", 25.0, 32.0, -25.0, 25.0, zg0, zg1, key="grate")
    for k in range(4):                                                              # slats, 3 cm, gaps 4.5 cm
        a = 36.5 + k * 7.5
        for sgn in (-1.0, 1.0):
            f.box(B, "black", -h + 10.0, h - 10.0, sgn * a, sgn * (a + 3.0), zg0, zg1, key="grate")      # long
            f.box(B, "black", sgn * a, sgn * (a + 3.0), -31.0, 31.0, zg0, zg1, key="grate")            # short
    cypress(B, x, y, z_soil, rng)


def grate_hole(x, y, yaw):
    return tree_frame(x, y, yaw).rect(-GRATE_HOLE / 2.0, GRATE_HOLE / 2.0, -GRATE_HOLE / 2.0, GRATE_HOLE / 2.0)


def planter(B, x, y, z, yaw, rng):
    """A large square planter of dark granite (seat-height rim with a pale stone coping cap) with a cypress
    and low white-flowered planting. Same footprint and top height as before."""
    f = tree_frame(x, y, yaw)
    h, t = 160.0, 24.0
    zt = z + 46.0
    f.box(B, "granite", -h, h, -h, -h + t, z, zt - 5.0, key="planter")
    f.box(B, "granite", -h, h, h - t, h, z, zt - 5.0, key="planter")
    f.box(B, "granite", -h, -h + t, -h + t, h - t, z, zt - 5.0, key="planter")
    f.box(B, "granite", h - t, h, -h + t, h - t, z, zt - 5.0, key="planter")
    # pale stone top course on each wall (same spans, same top: the coping read without moving the footprint)
    f.box(B, "paving", -h, h, -h, -h + t, zt - 5.0, zt, key="planter_cap")
    f.box(B, "paving", -h, h, h - t, h, zt - 5.0, zt, key="planter_cap")
    f.box(B, "paving", -h, -h + t, -h + t, h - t, zt - 5.0, zt, key="planter_cap")
    f.box(B, "paving", h - t, h, -h + t, h - t, zt - 5.0, zt, key="planter_cap")
    f.box(B, "soil", -h + t, h - t, -h + t, h - t, z, zt - 8.0, key="planter_soil")
    cypress(B, x, y, zt - 8.0, rng, 1.15)
    if MATS.get("leaf2") is not None:
        for k in range(10):
            a = 2.0 * math.pi * k / 10.0
            px, py = f.pt(math.cos(a) * 95.0, math.sin(a) * 95.0)
            s = rng.uniform(0.38, 0.5)
            mat = "bloom" if k % 3 == 0 else "leaf2"
            B.add(f"bed_{mat}", LEAF_MESH[k % 2], mat, xform(px, py, zt - 8.0 + 18.0 * s, rng.uniform(0, 360), 0.0,
                                                               s, s, s * 0.8))
    count("planters")


def planter_foot(x, y, yaw):
    return tree_frame(x, y, yaw).rect(-160.0, 160.0, -160.0, 160.0)


# ------------------------------------------------------------------ the signs: a granite monolith with a lit map
SIGN_W, SIGN_D, SIGN_H = 170.0, 44.0, 310.0
PANEL_W, PANEL_H, PANEL_Z = 130.0, 150.0, 72.0


def sign_foot(x, y, yaw):
    return tree_frame(x, y, yaw).rect(-SIGN_D / 2.0 - 8.0, SIGN_D / 2.0 + 8.0, -SIGN_W / 2.0 - 10.0,
                                      SIGN_W / 2.0 + 10.0)


def map_features():
    """The map's shapes in world plan coordinates: (layer, material, polygon)."""
    feats = []

    def ring_strip(o0, o1, mat, layer, skip_inlet):
        ths = [i * 5.0 for i in range(73)]
        for t0, t1 in zip(ths[:-1], ths[1:]):
            if skip_inlet and 80.0 < (t0 + t1) / 2.0 < 100.0:
                continue
            feats.append((layer, mat, [rp(t0, o0), rp(t1, o0), rp(t1, o1), rp(t0, o1)]))

    ring_strip(-HALF_CH, HALF_CH, "map_water", 1, False)
    ring_strip(PROM0, PROM1, "map_line", 1, True)
    ring_strip(ST0, ST1, "map_line", 1, True)
    feats.append((1, "map_water", [(INLET_X0, -16800.0), (INLET_X1, -16800.0), (INLET_X1, -9000.0),
                                   (INLET_X0, -9000.0)]))
    for th in DP.BRIDGES:
        a, b = rp(th, -(W_OFF + COP_BACK)), rp(th, W_OFF + COP_BACK)
        d = unit2((b[0] - a[0], b[1] - a[1]))
        n = (-d[1] * BR_W / 2.0, d[0] * BR_W / 2.0)
        feats.append((2, "map_line", [(a[0] - n[0], a[1] - n[1]), (b[0] - n[0], b[1] - n[1]), (b[0] + n[0], b[1] + n[1]),
                                      (a[0] + n[0], a[1] + n[1])]))
    for name, (x0, x1, y0, y1) in PATHS.items():
        ya = -16400.0 if name != "park" else -16800.0
        feats.append((2, "map_line", [(x0, ya), (x1, ya), (x1, y1), (x0, y1)]))
    return feats


def build_sign(B, name, x, y, z, yaw):
    """THE RIVER WALK on a dark granite monolith, with a lit map of the loop turned to the reader. `yaw` is the
    direction the front faces (toward the reader)."""
    nf = (math.cos(math.radians(yaw)), math.sin(math.radians(yaw)))
    fwd = (-nf[0], -nf[1])                       # the way the reader faces: up on the map
    right = (fwd[1], -fwd[0])
    f = Fr((x, y), right, nf)                    # s: the reader's right, n: toward the reader
    f.box(B, "granite", -SIGN_W / 2.0 - 10.0, SIGN_W / 2.0 + 10.0, -SIGN_D / 2.0 - 8.0, SIGN_D / 2.0 + 8.0,
          z, z + 12.0, key="sign_plinth")
    f.box(B, "granite", -SIGN_W / 2.0, SIGN_W / 2.0, -SIGN_D / 2.0, SIGN_D / 2.0, z + 12.0, z + 12.0 + SIGN_H,
          key="sign_stone")
    f.box(B, "led", -SIGN_W / 2.0, SIGN_W / 2.0, SIGN_D / 2.0 + 2.0, SIGN_D / 2.0 + 4.0, z + 12.0, z + 13.5,
          key="sign_led")
    d0 = SIGN_D / 2.0 + 1.0                       # the panel's face (the panel butts the stone)
    zp0 = z + 12.0 + PANEL_Z
    f.box(B, "map_panel", -PANEL_W / 2.0, PANEL_W / 2.0, SIGN_D / 2.0, d0, zp0, zp0 + PANEL_H, key="map_panel")
    # slim brushed-steel frame round the panel and a thin glass cover over the lit map
    f.box(B, "steel", -PANEL_W / 2.0 - 2.5, PANEL_W / 2.0 + 2.5, d0 + 1.4, d0 + 3.0, zp0 - 2.5, zp0 + 0.5,
          key="sign_frame")
    f.box(B, "steel", -PANEL_W / 2.0 - 2.5, PANEL_W / 2.0 + 2.5, d0 + 1.4, d0 + 3.0, zp0 + PANEL_H - 0.5,
          zp0 + PANEL_H + 2.5, key="sign_frame")
    f.box(B, "steel", -PANEL_W / 2.0 - 2.5, -PANEL_W / 2.0 + 0.5, d0 + 1.4, d0 + 3.0, zp0 - 2.5,
          zp0 + PANEL_H + 2.5, key="sign_frame")
    f.box(B, "steel", PANEL_W / 2.0 - 0.5, PANEL_W / 2.0 + 2.5, d0 + 1.4, d0 + 3.0, zp0 - 2.5,
          zp0 + PANEL_H + 2.5, key="sign_frame")
    # a thin glass cover over the lit map (in front of the brightest layer, inside the frame)
    f.box(B, "glass", -PANEL_W / 2.0, PANEL_W / 2.0, d0 + 2.0, d0 + 2.8, zp0, zp0 + PANEL_H, key="map_glass")
    # the map, fitted to the panel with a 6 cm margin, drawn as flat faces just in front of it
    feats = map_features()

    def to_map(p):
        dx, dy = p[0] - x, p[1] - y
        return (dx * right[0] + dy * right[1], dx * fwd[0] + dy * fwd[1])

    allp = [to_map(p) for _, _, poly in feats for p in poly]
    mx0, mx1 = min(p[0] for p in allp), max(p[0] for p in allp)
    my0, my1 = min(p[1] for p in allp), max(p[1] for p in allp)
    sc = min((PANEL_W - 12.0) / (mx1 - mx0), (PANEL_H - 12.0) / (my1 - my0))
    cx, cy = (mx0 + mx1) / 2.0, (my0 + my1) / 2.0
    zc = zp0 + PANEL_H / 2.0
    mb = MeshB()
    want = (nf[0], nf[1], 0.0)

    def put(poly, layer, mat):
        pts = []
        for p in poly:
            u, v = to_map(p)
            s = (u - cx) * sc
            px, py = f.pt(s, d0 + 0.6 * layer)
            pts.append((px, py, zc + (v - cy) * sc))
        mb.poly(mat, pts, want)

    for layer, mat, poly in feats:
        put(poly, layer, mat)
    hs = 2.0 / sc                                 # a 4 cm mark where the reader stands
    put([(x + right[0] * -hs + fwd[0] * -hs, y + right[1] * -hs + fwd[1] * -hs),
         (x + right[0] * hs + fwd[0] * -hs, y + right[1] * hs + fwd[1] * -hs),
         (x + right[0] * hs + fwd[0] * hs, y + right[1] * hs + fwd[1] * hs),
         (x + right[0] * -hs + fwd[0] * hs, y + right[1] * -hs + fwd[1] * hs)], 3, "map_here")
    mesh_actor(f"sign_{name}_map", mb, "/Signs")
    tx, ty = f.pt(0.0, SIGN_D / 2.0 + 0.6)
    text_at(f"sign_{name}_title", "THE RIVER WALK", tx, ty, z + 12.0 + SIGN_H - 48.0, yaw, 15.0)
    text_at(f"sign_{name}_sub", "LOUNGES  -  PATIOS  -  THE FALLS", tx, ty, z + 12.0 + SIGN_H - 70.0, yaw, 6.0)
    text_at(f"sign_{name}_here", "YOU ARE HERE", tx, ty, zp0 - 12.0, yaw, 5.0, (255, 170, 110))
    bx, by = f.pt(0.0, -SIGN_D / 2.0 - 0.6)
    text_at(f"sign_{name}_back", "THE RIVER WALK", bx, by, z + 12.0 + SIGN_H - 48.0, yaw + 180.0, 15.0)
    count("signs")


# ------------------------------------------------------------------ where everything goes
def arc_positions(o, step, phase, t_lo=0.0, t_hi=360.0):
    """Ring angles at offset o every `step` cm of arc, starting `phase` cm after t_lo."""
    out = []
    s_next = phase
    s = 0.0
    th = t_lo
    d = 0.05
    prev = rp(th, o)
    while th < t_hi - 1e-9:
        th2 = min(t_hi, th + d)
        p = rp(th2, o)
        ds = math.hypot(p[0] - prev[0], p[1] - prev[1])
        while s + ds >= s_next:
            out.append(th + (th2 - th) * (s_next - s) / ds)
            s_next += step
        s += ds
        th, prev = th2, p
    return out


class Plan:
    def __init__(self):
        self.items = []          # (kind, name, x, y, yaw, footprint)
        self.skips = {}

    def skip(self, why):
        self.skips[why] = self.skips.get(why, 0) + 1


def plan_furniture(obs, units, clear_rw):
    """Every lamp, tree, bench, planter and sign, checked before anything is built."""
    pl = Plan()
    rwl_boxes = [b for u in units for b in u.boxes]

    def ok(kind, foot, z0, z1, pad):
        if not all(in_site(x, y, 20.0) for x, y in foot):
            pl.skip(f"{kind}: outside RW_SITE")
            return False
        who = obs.hit(foot, pad)
        if who:
            pl.skip(f"{kind}: at {who}")
            return False
        bb = bbox(foot)
        if any(bb_hit(bb, b, 1.0) for b in rwl_boxes):
            pl.skip(f"{kind}: in job 56's upper floor check")
            return False
        why = clear_rw.blocked_by(bb[0], bb[1], bb[2], bb[3], z0, z1, margin=20.0)
        if why:
            pl.skip(f"{kind}: blocked by {why}")
            return False
        return True

    def add(kind, name, x, y, yaw, foot):
        pl.items.append((kind, name, x, y, yaw, foot))

    def ring_row(kind, o, step, phase, t_ranges=((0.0, 360.0),), pad=40.0):
        for t0, t1 in t_ranges:
            for th in arc_positions(o, step, phase, t0, t1):
                x, y = rp(th, o)
                tv = tng(th, o)
                yaw = math.degrees(math.atan2(tv[1], tv[0]))
                foot = {"lamp": lamp_foot, "bench": bench_foot, "tree": grate_hole}[kind](x, y, yaw)
                zr = {"lamp": (G + 10.0, G + 520.0), "bench": (G + 10.0, G + 60.0), "tree": (G + 10.0, G + 900.0)}
                if ok(kind, foot, zr[kind][0], zr[kind][1], pad):
                    add(kind, f"{kind}_{int(o)}_{th:.2f}", x, y, yaw, foot)

    # the promenade: lamps every 25 m, cypresses in grates every 12.5 m, benches between them
    ring_row("lamp", W_OFF + 140.0, 2500.0, 0.0)
    ring_row("bench", W_OFF + 235.0, 2500.0, 1250.0)
    ring_row("tree", W_OFF + 380.0, 1250.0, 625.0)
    # behind it, on the arcs between job 56's plots (and outside the plaza): trees and benches
    walls = []
    edges = sorted([p for p in DP.OUTER_PLOTS] + [PLAZA], key=lambda a: a[0])
    for i, (a0, a1) in enumerate(edges):
        b0 = a1
        b1 = edges[(i + 1) % len(edges)][0] + (360.0 if i == len(edges) - 1 else 0.0)
        if b1 - b0 > 1.0:
            walls.append((b0, b1))
    ring_row("tree", W_OFF + 1150.0, 1250.0, 0.0, walls)
    ring_row("bench", W_OFF + 1150.0, 1250.0, 625.0, walls)
    # the street: trees and lamps every 25 m, alternating
    ring_row("tree", ST0 + 440.0, 1250.0, 312.5)
    ring_row("lamp", ST0 + 520.0, 2500.0, 0.0)
    # the west plaza: planters with cypresses on both sides of the footbridge axis, benches facing them, lamps
    for th in (172.5, 183.0):
        x, y = rp(th, BANK - 150.0)
        tv = tng(th, BANK - 150.0)
        yaw = math.degrees(math.atan2(tv[1], tv[0]))
        foot = planter_foot(x, y, yaw)
        if ok("planter", foot, G + 10.0, G + 1000.0, 40.0):
            add("planter", f"planter_{th:.0f}", x, y, yaw, foot)
            for side in (-1.0, 1.0):
                bxy = rp(th + side * 1.25, BANK - 150.0)
                foot_b = bench_foot(bxy[0], bxy[1], yaw + 90.0)
                if ok("bench", foot_b, G + 10.0, G + 60.0, 30.0):
                    add("bench", f"plaza_bench_{th:.0f}_{int(side)}", bxy[0], bxy[1], yaw + 90.0, foot_b)
    for th in (166.5, 177.5, 185.0):
        x, y = rp(th, BANK + 260.0)
        foot = lamp_foot(x, y, 0.0)
        if ok("lamp", foot, G + 10.0, G + 520.0, 40.0):
            add("lamp", f"plaza_lamp_{th:.1f}", x, y, 0.0, foot)
    # the paths: lamps every 25 m on one side, cypresses in grates every 12.5 m on the other
    for pname, (x0, x1, y0, y1) in PATHS.items():
        if pname == "inlet_e":
            x_lamp, x_tree = x1 - 70.0, x1 - 100.0
        elif pname == "inlet_w":
            x_lamp, x_tree = x0 + 70.0, x0 + 100.0
        else:
            x_lamp, x_tree = x1 - 100.0, x0 + 100.0
        for k in range(40):
            y = y1 - 450.0 - k * 1250.0
            if y < y0:
                break
            if k % 2 == 0:
                foot = lamp_foot(x_lamp, y, 90.0)
                if offset_of(x_lamp, y) > ST1 + 60.0 and ok("lamp", foot, G + 10.0, G + 520.0, 40.0):
                    add("lamp", f"{pname}_lamp_{k}", x_lamp, y, 90.0, foot)
            foot = grate_hole(x_tree, y - 625.0, 90.0)
            if offset_of(x_tree, y - 625.0) > ST1 + 110.0 and ok("tree", foot, G + 10.0, G + 900.0, 40.0):
                add("tree", f"{pname}_tree_{k}", x_tree, y - 625.0, 90.0, foot)
    # the signs at the four street entrances, facing the way people come in
    sx, sy = rp(180.0, BANK - 150.0)
    entries = [("west", sx, sy, 180.0)]
    for pname, (x0, x1, y0, y1) in PATHS.items():
        entries.append((pname, (x0 + x1) / 2.0, y1 - 160.0, 90.0))
    for name, x, y, yaw in entries:
        foot = sign_foot(x, y, yaw)
        if ok("sign", foot, G + 10.0, G + 340.0, 20.0):
            add("sign", name, x, y, yaw, foot)
    return pl


# ------------------------------------------------------------------ the paving
class Paving:
    """Cells (convex plan polygons, a material each) cut round every obstacle, checked, then laid as meshes that follow
    the traced ground: top PAVE_UP over it, bottom PAVE_DOWN under it, sides only on the outside edges."""

    def __init__(self, obs, clear_rw):
        self.obs = obs
        self.clear = clear_rw
        self.polys = []          # (group, material, [(x, y)])
        self.why = {}
        self.grid = {}

    def skip(self, why, n=1):
        self.why[why] = self.why.get(why, 0) + n

    def add_cell(self, group, mat, poly):
        poly = site_clip(ccw(poly))
        if not poly:
            return
        for pc in self.obs.cut(poly):
            zs = [gz(x, y) for x, y in pc]
            if any(z is None for z in zs):
                self.skip("no bare street-level ground under it (carved, another job's surface, or none)")
                continue
            if max(zs) - min(zs) > 8.0:
                self.skip("ground too uneven (over 8 cm across a cell)")
                continue
            if abs(sum(zs) / len(zs) - G) > 40.0:
                self.skip("ground more than 40 cm off street level")
                continue
            bb = bbox(pc)
            why = self.clear.blocked_by(bb[0], bb[1], bb[2], bb[3], max(zs) + PAVE_UP + 1.0, max(zs) + 150.0,
                                        margin=0.0)
            if why:
                self.skip(f"blocked by {why}")
                continue
            # one mesh per group and 16 cm height band, so no paving actor's box is SURFACE_H (40 cm) tall: every
            # job's clearance then reads it as ground, never as an obstacle (16 + 8 spread + 10 thick = 34 cm)
            band = int(math.floor((max(zs) - G) / PAVE_BAND)) + 10
            i = len(self.polys)
            self.polys.append((f"{group}_z{band:02d}", mat, pc))
            for cx in range(int(math.floor(bb[0] / 500.0)), int(math.floor(bb[1] / 500.0)) + 1):
                for cy in range(int(math.floor(bb[2] / 500.0)), int(math.floor(bb[3] / 500.0)) + 1):
                    self.grid.setdefault((cx, cy), []).append(i)

    def on(self, x, y):
        for i in self.grid.get((int(math.floor(x / 500.0)), int(math.floor(y / 500.0))), ()):
            if point_in(self.polys[i][2], x, y):
                return True
        return False

    def top(self, x, y):
        z = gz(x, y)
        return None if z is None else z + PAVE_UP

    def build(self):
        def key(p):
            return (round(p[0], 1), round(p[1], 1))

        edges = {}
        for _, _, pc in self.polys:
            for i in range(len(pc)):
                k = (key(pc[i]), key(pc[(i + 1) % len(pc)]))
                edges[k] = edges.get(k, 0) + 1
        meshes = {}
        up = (0.0, 0.0, 1.0)
        for group, mat, pc in self.polys:
            mb = meshes.setdefault(group, MeshB())
            zs = [gz(x, y) for x, y in pc]
            mb.poly(mat, [(x, y, z + PAVE_UP) for (x, y), z in zip(pc, zs)], up, [up] * len(pc))
            n = len(pc)
            for i in range(n):
                j = (i + 1) % n
                if (key(pc[j]), key(pc[i])) in edges:
                    continue                                   # an inside edge: the next cell carries on
                (xa, ya), (xb, yb) = pc[i], pc[j]
                out = (yb - ya, -(xb - xa), 0.0)
                mb.quad(mat, [(xa, ya, zs[i] - PAVE_DOWN), (xb, yb, zs[j] - PAVE_DOWN), (xb, yb, zs[j] + PAVE_UP),
                              (xa, ya, zs[i] + PAVE_UP)], None, out)
        for group in sorted(meshes):
            mesh_actor(f"paving_{group}", meshes[group], "/Paving")
        count("paving_cells", len(self.polys))


def theta_breaks():
    """Cell edges round the ring: every half degree, the plot ends, the plaza's ends and its granite bands."""
    br = {round(i * 0.5, 6) for i in range(720)}
    for a0, a1 in DP.OUTER_PLOTS:
        br.update((round(a0 % 360.0, 6), round(a1 % 360.0, 6)))
    br.update(PLAZA)
    for b in PLAZA_BANDS:
        br.update((round(b - PLAZA_BAND_HALF, 6), round(b + PLAZA_BAND_HALF, 6)))
    br = sorted(br)
    return list(zip(br, br[1:] + [br[0] + 360.0]))


def lay_ring(pav, have_rwl):
    """The promenade, the bank behind it, the street and the plaza, cell by cell round the ring. Job 56's upper
    floors are obstacles already, so the bank is paved round them (and left for a re-run until job 56 has run)."""
    a_band = [PROM0, 1700.0, 1820.0, 1940.0, 2060.0, PROM1]
    b_band = [PROM1, 2420.0, 2650.0, 2880.0, BANK]
    s_band = [ST0, ST0 + BAND, ST0 + 160.0, ST0 + 300.0, ST0 + 430.0, ST1 - BAND, ST1]
    p_band = [ST1, PLAZA_OUT]
    left_plot = set()
    for t0, t1 in theta_breaks():
        tm = (t0 + t1) / 2.0
        group = f"{int((tm % 360.0) // 10.0) * 10:03d}"
        plot = next((p for p in DP.OUTER_PLOTS if in_arc(tm, p)), None)
        in_plaza = PLAZA[0] <= tm % 360.0 <= PLAZA[1]
        band_cell = in_plaza and any(abs(tm - b) < PLAZA_BAND_HALF + 1e-6 for b in PLAZA_BANDS)
        bands = [a_band]
        if plot is None or have_rwl:
            bands.append(b_band)
        else:
            left_plot.add(plot)
        bands.append(s_band)
        if in_plaza:
            bands.append(p_band)
        for band in bands:
            for o0, o1 in zip(band[:-1], band[1:]):
                mat = "paving"
                if band is s_band and (o0 == ST0 or (o1 == ST1 and not in_plaza)):
                    mat = "granite"
                if band_cell and band is not a_band:
                    mat = "granite"
                pav.add_cell(group, mat, [rp(t0, o0), rp(t1, o0), rp(t1, o1), rp(t0, o1)])
    if left_plot:
        log(f"job 56 has not run: the bank behind the promenade is left unpaved on its {len(left_plot)} plots (where "
            "its upper floors go); re-run rw_streets after rw_lounges to pave round them")


def lay_paths(pav):
    """The paths north to the park and along the inlet, on a world grid, cut where they meet the street ring."""
    inner = ccw([CENTRE] + [rp(t, ST1) for t in sorted({round(i * 0.5, 6) for i in range(80, 281)})])
    for name, (x0, x1, y0, y1) in PATHS.items():
        nx = max(1, int(round((x1 - x0 - 2 * PATH_EDGE) / 110.0)))
        xs = [x0] + [x0 + PATH_EDGE + (x1 - x0 - 2 * PATH_EDGE) * i / nx for i in range(nx + 1)] + [x1]
        ny = max(1, int(round((y1 - BAND - y0) / 120.0)))
        ys = [y0 + (y1 - BAND - y0) * j / ny for j in range(ny + 1)] + [y1]
        for i in range(len(xs) - 1):
            for j in range(len(ys) - 1):
                edge = i == 0 or i == len(xs) - 2 or j == len(ys) - 2
                cell = [(xs[i], ys[j]), (xs[i + 1], ys[j]), (xs[i + 1], ys[j + 1]), (xs[i], ys[j + 1])]
                for pc in subtract(ccw(cell), inner):
                    pav.add_cell(f"path_{name}", "granite" if edge else "path", pc)


# ------------------------------------------------------------------ railings over job 56's plots
def plot_fronts(B, plots_open, pts, have_rwl, clear_rw):
    """Job 55's coping and glass carried over each plot job 56 builds on (or will): on job 56's cornice, 0.5 cm short of
    job 55's coping at both ends (1 cm for the glass)."""
    for a0, a1 in plots_open:
        ends = []
        for a, dirn in ((a0, -1.0), (a1, 1.0)):
            per = cm_per_deg(a, W_OFF)
            # job 55 stops its coping 0.5 cm short of job 56's end bay where job 56 has (or, before it runs, will
            # have) an end pier
            if not have_rwl or has_pier(a, pts):
                pend = rwl_bay_end_plane(a, dirn)
                if pend is not None:
                    ends.append((lambda x, y, f=pend: -(f(x, y) + 0.5), lambda x, y, f=pend: -(f(x, y) + 1.0), a))
                    continue
            # job 55's coping ends on the ring's own cross-section at a: start 0.5 cm into the plot
            ta, tg = a - dirn * 0.5 / per, a - dirn * 1.0 / per
            ends.append((ta, tg, a))
        mids = [(a0 + a1) / 2.0, a0 + 1.0, a1 - 1.0]
        bad = []
        for th in mids:
            x, y = rp(th, W_OFF + 40.0)
            if gz(x, y) is None:
                bad.append(f"{th:.1f}")
        if bad:
            log(f"plot {a0:.0f}-{a1:.0f}: no railing, no bare street-level ground on the wall line at {', '.join(bad)} "
                "deg")
            continue
        blocked = None
        for t0 in samples(a0, a1, LA + W_OFF, 400.0)[:-1]:
            t1 = t0 + 400.0 / cm_per_deg(t0, W_OFF)
            q = [rp(t, o) for t in (t0, min(t1, a1)) for o in (W_OFF - 4.0, W_OFF + COP_BACK)]
            bb = bbox(q)
            why = clear_rw.blocked_by(bb[0], bb[1], bb[2], bb[3], COPING_TOP + 1.0, COPING_TOP + 125.0, margin=0.0)
            if why:
                blocked = why
                break
        if blocked:
            log(f"plot {a0:.0f}-{a1:.0f}: no railing, blocked by {blocked}")
            continue
        mb = MeshB()
        (e0, g0, _), (e1, g1, _) = ends
        t_start = e0 if isinstance(e0, float) else a0
        t_end = e1 if isinstance(e1, float) else a1
        ths = samples(t_start, t_end, LA + W_OFF, 60.0)
        ring_prism(mb, "granite", ths, W_OFF - 4.0, W_OFF + COP_BACK, G - 1.5, COPING_TOP,
                   None if isinstance(e0, float) else e0, None if isinstance(e1, float) else e1)
        mesh_actor(f"front_{int(a0):03d}_coping", mb, "/Fronts")
        # glass: chords of at most 1.6 m between the ends on the glass line
        o = W_OFF + RAIL_N
        gs = g0 if isinstance(g0, float) else plane_theta(g0, o, a0)
        ge = g1 if isinstance(g1, float) else plane_theta(g1, o, a1)
        ths = samples(gs, ge, LA + o, 160.0)
        for i in range(len(ths) - 1):
            a, b = rp(ths[i], o), rp(ths[i + 1], o)
            mid = ((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0)
            ln = math.hypot(b[0] - a[0], b[1] - a[1])
            yaw = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
            B.box("black", mid[0], mid[1], COPING_TOP + 4.0, ln - 0.4, 7.0, 8.0, yaw, key="front_shoe")
            B.box("glass", mid[0], mid[1], COPING_TOP + 8.0 + 51.5, ln - 1.0, 1.5, 103.0, yaw, key="front_glass")
            B.box("steel", mid[0], mid[1], COPING_TOP + 113.5, ln - 0.4, 6.0, 5.0, yaw, key="front_cap")
        count("plot_fronts")
        count("front_glass_panels", len(ths) - 1)


# ------------------------------------------------------------------ run
def run():
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")
    _IGN[:] = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(RW_PREFIXES)
               or "HLOD" in a.get_class().get_name()]
    log(f"traces ignore {len(_IGN)} River Walk (jobs 55-59) / HLOD actors")
    clear_rw = CC.Clearance(own_prefix="rw", log=log, allow_water=True)  # the River Walk jobs abut by plan: left out
    MATS.update(build_materials())
    log("photoreal pass 205: same spots, same tops; benches in composite not timber, framed lantern panes with "
        "a bright core, planter coping caps, sign glass and steel frame (nothing moved)")
    rng = random.Random(59)

    # ---- job 56: which plots it built (or, before it runs, all of them), and which upper floors stand
    n_rwl, pts = rwl_scan()
    units = rwl_units()
    have_rwl = n_rwl > 0
    if not have_rwl:
        plots_open = list(DP.OUTER_PLOTS)
        log(f"job 56 (rwl_) has not run: railings over all {len(plots_open)} plots; the bank round its upper floors is "
            "left for a re-run after it")
    else:
        lo, hi = W_OFF - 20.0, BANK + 200.0
        ths = [theta_of(x, y) for x, y, _ in pts if lo <= offset_of(x, y) <= hi]
        plots_open = [p for p in DP.OUTER_PLOTS if any(in_arc(t, p) for t in ths)]
        empty = [p for p in DP.OUTER_PLOTS if p not in plots_open]
        for u in units:
            u.built = u.plot in plots_open and any(z > G + 50.0 and point_in(ccw(u.foot), x, y) for x, y, z in pts)
        log(f"job 56 is in the level ({n_rwl} actors): {len(plots_open)} plots built ({sum(u.built for u in units)} "
            f"units with upper floors), {len(empty)} empty (job 55 walls those)")

    # ---- what the paving and the furniture keep out of
    obs = Obstacles()
    heads = []
    ways = []
    for idx, th in enumerate(DP.STAIRS_OUTER):
        rect, head, _, way = stair_notch(th, idx)
        obs.add(f"job 55's stair at {th:.0f}", rect)
        heads.append(head)
        ways.append((f"the way onto job 55's stair at {th:.0f}", way))
    for th in DP.BRIDGES:
        obs.add(f"job 55's footbridge at {th:.0f}", bridge_end(th))
    obs.add("the inlet", [(INLET_KEEP[0], -20000.0), (INLET_KEEP[1], -20000.0), (INLET_KEEP[1], -9000.0),
                          (INLET_KEEP[0], -9000.0)])
    obs.add("job 55's overlook steps", [(OV_STEPS[0] - 0.5, OV_Y - OV_HALF - 0.5), (OV_STEPS[1] + 0.5,
                                                                                   OV_Y - OV_HALF - 0.5),
                                        (OV_STEPS[1] + 0.5, OV_Y + OV_HALF + 0.5), (OV_STEPS[0] - 0.5,
                                                                                   OV_Y + OV_HALF + 0.5)])
    for u in units:
        if u.built:
            obs.add("job 56's upper floors", u.foot)

    # ---- furniture: every spot checked first, kept off the ways onto the stairs as well
    f_obs = Obstacles()
    for name, poly, _ in obs.items + [(n, w, None) for n, w in ways]:
        f_obs.add(name, poly)
    plan = plan_furniture(f_obs, units, clear_rw)

    # ---- the paving: a first lay without grates says which trees have paving all round; only theirs are cut out
    pav0 = Paving(obs, clear_rw)
    lay_ring(pav0, have_rwl)
    lay_paths(pav0)
    trees = set()
    for kind, name, x, y, yaw, foot in plan.items:
        if kind != "tree":
            continue
        if gz(x, y) is None or not all(pav0.on(px, py) for px, py in grate_ring(x, y, yaw) + foot):
            plan.skip("tree: no paving round its grate")
            continue
        trees.add(name)
        obs.add("a tree grate", foot)
    pav = Paving(obs, clear_rw)
    lay_ring(pav, have_rwl)
    lay_paths(pav)
    pav.build()
    for why, n in sorted(pav.why.items(), key=lambda kv: -kv[1])[:12]:
        log(f"paving: {n} cells skipped: {why}")
    if OTHER:
        log("other jobs' surfaces under the paving (left alone): "
            + ", ".join(f"{k} ({v})" for k, v in sorted(OTHER.items(), key=lambda kv: -kv[1])[:10]))

    # ---- railings over job 56's plots
    B = Batch("Fronts")
    plot_fronts(B, plots_open, pts, have_rwl, clear_rw)
    B.flush()

    # ---- furniture on the paving
    B = Batch("Furniture")
    for kind, name, x, y, yaw, foot in plan.items:
        if kind == "tree":
            if name not in trees:
                continue
            tree_in_grate(B, x, y, gz(x, y) + PAVE_UP, yaw, rng)
            clear_rw.claim(*bbox(foot), G, G + 900.0)
            continue
        if not all(pav.on(px, py) for px, py in foot):
            plan.skip(f"{kind}: no paving under it")
            continue
        zs = [pav.top(px, py) for px, py in foot]
        if any(z is None for z in zs) or max(zs) - min(zs) > 3.0:
            plan.skip(f"{kind}: paving under it uneven")
            continue
        z = max(zs)
        if kind == "lamp":
            lamp(B, x, y, z, name)
        elif kind == "bench":
            bench(B, x, y, z, yaw)
        elif kind == "planter":
            planter(B, x, y, z, yaw, rng)
        elif kind == "sign":
            build_sign(B, name, x, y, z, yaw)
        clear_rw.claim(*bbox(foot), z, z + 400.0)
    B.flush()
    for why, n in sorted(plan.skips.items(), key=lambda kv: -kv[1]):
        log(f"furniture: {n} skipped: {why}")
    log("stair heads (job 55) open onto the promenade at: "
        + ", ".join(f"({x:.0f}, {y:.0f})" for x, y in heads))
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(CNT.items())) or "nothing"))


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-2400:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
