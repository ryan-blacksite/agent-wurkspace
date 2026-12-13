"""rw_banks: the River Walk's hard edges and ways down (job 55 of the office swarm).

SWARM.md, River Walk, Ryan's words: like San Antonio's River Walk, "but it has to make San Antonio look boring".
Super upscale, Dubai-level. "... a waterfall drop of about 20 feet from the bay down into a lower river that loops in a
big circle, lounges, pubs, coffee shops and shops on both banks down below with patios on the water, and stairs down
from the street." Picture to match: blacksite-comms references/city/river-walk.png.

Job 55, word for word: "The hard edges and the ways down, all from `district_plan`:
- Walls: retaining walls from river level to the street on the outer side of the outer walkway and round the island,
  light limestone or pale grey stone with a dark coping, set back in short steps where planters go.
- Walkways: 6 m river-level walkways on both banks at `RW_WALK_Z`, pale stone paving with a darker band at the water
  edge, a low kerb lip, no railing at the water except at the falls and on bridges (San Antonio has none).
- Stairs: `STAIRS_OUTER` from the street down to the outer walkway, `STAIRS_ISLAND` from the island plaza to the island
  walkway, `STAIR_W` wide, stone treads, glass and steel railings, lit treads. Each landing is a little viewpoint.
- Bridges: street-level footbridges at `BRIDGES` (6 m wide, slim white arch or flat deck, glass balustrade, lit
  underside); a wider overlook bridge over the inlet at `FALLS_OVERLOOK_Y` facing the falls; a road bridge carrying
  `road_bay_drive` over the inlet (same lanes and kerbs as the road, the job 41 look)."

Every place comes from district_plan (the river job 54 carved the channel to the same plan before this runs): the loop
(LOOP_C, LOOP_A, LOOP_B), its rings (RING, ring(), at()), RW_WALK_Z / RW_WATER_Z / RW_FLOOR_Z, INLET, FALLS_Y,
FALLS_OVERLOOK_Y, BRIDGES, STAIRS_OUTER, STAIRS_ISLAND, STAIR_W, and the building plots OUTER_PLOTS / ISLAND_PLOTS that
jobs 56 and 57 own.

What it builds (label prefix rwb_, folder City/RiverWalk/Banks, new assets only under /Game/City/RiverWalk/Banks;
additions only: at the start it destroys only rwb_ actors, nothing else is moved, hidden or removed):
- Walkways, both banks, the whole loop: 6 m of pale limestone flagstones laid in courses that follow the curve, a
  45 cm charcoal granite band at the water, a 30 cm limestone kerb lip 6 cm proud at the edge, and below it the
  channel wall (coursed limestone, wet and darker at the waterline) from the river bed up under the kerb. Generated
  meshes that follow the rings exactly (no seams, no overlaps); built only where the channel is really carved (the
  landscape under the walkway is traced first).
- Walls, everywhere on the outer and island edges that is not a job 56 / 57 building plot (the gaps round every stair,
  bridge and the falls, and the short arcs too small to be plots): a two-step terraced retaining wall from river level
  to the street. A dark granite plinth, a 1.4 m coursed limestone lower step with a dark coping and a warm LED line
  under its lip, a planted bed 55 cm deep behind it (layered shrubs, some trailing over the edge, white flowers), then
  the upper wall set back 80 cm up to street level with a 74 cm dark granite coping and a frameless glass balustrade
  (brushed steel cap rail) 35 cm back from its face. The lower step and bed stand on the back of the walkway, so no
  ground is cut behind the wall line: the walkway is 5.2 m clear in front of the terraces and the full 6 m at the plots.
  If job 56 / 57 already ran and left a plot empty, the wall closes that plot too (if they have not run yet, the plots
  are left for them and the log says to re-run this script after them). Where a run meets a building plot a stone
  end cheek closes the bed. Where job 56's arcade already stands there, the run meets its end pier: the lower step goes
  on in front of the pier, and over it only the top of the upper wall and the coping (with the glass) go on, to 0.5 cm
  short of the arcade's end bay (rw_lounges' pier, plinth and bay sizes are mirrored here and must match it).
- Stairs: eight down from the street to the outer walkway (STAIRS_OUTER) and four from the island plaza to the island
  walkway (STAIRS_ISLAND), each 4 m clear (STAIR_W), set into the bank alongside the wall so the river side is open:
  honed limestone treads with a 3 cm nosing, a dark granite nosing strip and a warm LED line under every nosing, a
  stone cheek wall with a pitched coping and glass balustrade on the river side, a back retaining wall with a steel
  handrail, glass on every edge with a drop. Outer stairs: three flights, the first landing a small glass balcony out
  over the walkway (2.6 m headroom below); island stairs: two flights. A granite threshold at street level. The stair
  notch cuts into the bank behind the wall line; the PC opens the landscape there (LOWER_LANDSCAPE lines in the log).
- Footbridges at BRIDGES (0, 180, 270 degrees), street level, outer bank to island: a 6 m deck with a 50 cm camber,
  limestone paving on white concrete, a slim white arch rib under each edge springing from the channel walls (no
  posts: deck, beams and ribs are one generated mesh), frameless glass balustrades, warm LED lines under the deck and
  along each arch.
- At the falls: the outer walkway crosses the plunge pool on a slim white deck about 2 m from the falling water,
  glass both sides, LED under its edges; the plunge pool's side walls up to the street with glass on top.
- The inlet's side walls from the falls lip north to the bay (coursed limestone, pale stone coping 1 m above the
  street, matching the bay's copings), lower under the road bridge.
- The overlook bridge over the inlet at FALLS_OVERLOOK_Y: 9 m wide, wide limestone steps up from the street both ends
  (the inlet is at bay level, 50 cm above the street, so the deck bears on its 1 m parapets, 1.4 m up), a viewing bay out toward the falls,
  glass balustrades, lit underside.
- The road bridge carrying road_bay_drive over the inlet: white concrete deck and approach ramps laid on the road,
  asphalt with lane markings (double yellow centre, dashed white lane lines, solid edge lines), granite kerbs,
  paved sidewalks, glass parapets on the span, LED under the deck edges.
- The island's street-level edge in its gaps (round the stairs and bridge ends): limestone paving between the wall top
  and the island ring (job 57's plaza is inside the ring), following the ground cell by cell.

Every spot is checked with city_clear before it is built and skipped (and logged) when it is not clear. Pieces inside
the River Walk rings abut jobs 54, 56, 57, 58 and 59 by plan, so those checks leave the other River Walk prefixes out
(a second Clearance with own_prefix "rw"); everything near other jobs' work (the bay bank, road_bay_drive) is checked
against everything. city_clear protects x > 6500 as bay water; the River Walk's east half is dry ground there, so both
use allow_water=True and this script keeps every piece inside RW_SITE or the inlet corridor itself.

Ground: the walkways, walls, stairs and bridges stand on the carved channel. Each piece first traces the landscape
under it (from just above the expected level down, ignoring jobs 55-59's pieces and HLOD stand-ins): if the channel is
not carved there, the piece is skipped and logged; if the ground is lower than expected, the paving gets fill under it,
so nothing floats or sinks. Island paving follows the traced ground cell by cell.

Units cm, z up, +y north, +x toward the bay.

Photoreal pass (job 206, Dec 13, SWARM.md "Detail and props (94-111)"): the balustrades are real meshes now, not
stretched cubes: a chamfered 1.6 cm glass panel clamped in a steel shoe channel, a brushed steel cap rail with a
rounded top; the stone copings and the water-edge kerb are swept profiles (chamfered arris, drip groove under the
coping, bullnose on the kerb) that follow the rings exactly; the planted beds are denser, over a dark gravel mulch
instead of bare soil; the bridge decks have a granite border. Bugs fixed: job 201's water and falls pieces (rwf_)
are left out of the ground traces (a water sheet read as ground and skipped the inlet walls, overlook and road
bridge); the road bridge's asphalt toe sat exactly on the road's paint (it starts 0.8 cm over the road now); the
stair's bottom tread and the walkway paving were two surfaces at the same height (the tread is 0.5 cm proud now);
the island edge paving was a one-sided sheet with no clearance check (it has thickness and a clearance check); the
glass balustrade was placed even where its wall piece had been skipped (it only goes over a built run now).

Run in the live editor (PC session only, after job 54 rw_river, in wave 3 with 56 and 57; best after them):
    py "Scripts/rw_banks.py"
Log: rw_banks.txt next to this script.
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

P = "rwb_"
FOLDER = "City/RiverWalk/Banks"
ASSETS = "/Game/City/RiverWalk/Banks"
RW_PREFIXES = ("rwb_", "rwl_", "rwi_", "rwx_", "rws_", "rwf_")  # River Walk jobs 55-59 and 201's water (traces ignore
# them: a water sheet is not ground; job 54's ground planes (rwr_) do count)
CUBE = "/Engine/BasicShapes/Cube"
FLIP = True          # triangle winding of generated meshes, as tower_city_bay.py / out_seawall.py / city_grid.py

# ------------------------------------------------------------------ levels (all from the plan)
G = CP.G                                   # street, -3800
WATER_Z = DP.WATER_Z                       # bay and inlet water, -3750
RIVER_Z = DP.RW_WATER_Z                    # lower river, -4360
FLOOR_Z = DP.RW_FLOOR_Z                    # river bed, -4560
WALK_TOP = DP.RW_WALK_Z + 2.0              # walkway paving top, -4258 (2 cm over the carved ground)
SLAB_BOT = WALK_TOP - 30.0                 # walkway slab underside (slab + kerb stay under 40 cm: a surface to city_clear)
KERB_TOP = WALK_TOP + 6.0                  # the kerb lip at the water
BASE = WALK_TOP - 50.0                     # foot of walls and stairs, buried under the walkway
COPING_TOP = G + 15.0                      # street-level coping top (15 cm upstand over the street)
T1 = WALK_TOP + 140.0                      # lower terrace step: top of its stone (its coping is 10 cm more)

HALF_CH = DP.CHANNEL_W / 2.0               # 900: water edge offset
WALK_W = DP.WALK_W                         # 600
W_OFF = HALF_CH + WALK_W                   # 1500: wall face offset (outer +, island -)
CENTRE = DP.LOOP_C
LA, LB = DP.LOOP_A, DP.LOOP_B

# terrace profile, offsets from the wall line (the edge of the carved channel) into the bank; negative = toward the
# water. The lower step and its planted bed stand on the back of the walkway, so nothing needs ground cut behind the
# wall line; the upper wall's face is the wall line itself.
TER_FACE = -80.0      # face of the lower step (its plinth is 3 cm proud of it)
TER_BED0 = -55.0      # back of the lower step's stone = front of the planted bed
TER_T2 = 70.0         # back of the upper wall (its face is the wall line, 0)
COP_BACK = 74.0       # back edge of the top coping (paving at street level starts here)
RAIL_N = 35.0         # glass balustrade line on the top coping
WALK_BACK = TER_FACE - 3.0     # the walkway stops at the plinth

# swept stone sections: closed profiles [(d, z)] (d from the wall line, z absolute) that ring_profile sweeps round the
# rings, so the copings and the kerb keep exact curves with a chamfered arris and a drip groove.
COPE_SECTION = [(-4.0, COPING_TOP - 12.0), (-2.8, COPING_TOP - 12.0), (-2.8, COPING_TOP - 10.9),
                (-2.2, COPING_TOP - 10.9), (-2.2, COPING_TOP - 12.0), (COP_BACK, COPING_TOP - 12.0),
                (COP_BACK, COPING_TOP - 0.8), (COP_BACK - 0.8, COPING_TOP), (-2.6, COPING_TOP),
                (-4.0, COPING_TOP - 1.5)]
LSTEP_SECTION = [(TER_FACE - 4.0, T1), (TER_BED0 + 5.0, T1), (TER_BED0 + 5.0, T1 + 10.0),
                 (TER_FACE - 2.0, T1 + 10.0), (TER_FACE - 2.0, T1 + 1.0)]
KERB_SECTION = [(-3.0, WALK_TOP - 10.0), (30.0, WALK_TOP - 10.0), (30.0, KERB_TOP), (2.2, KERB_TOP),
                (0.6, KERB_TOP - 0.6), (-3.0, KERB_TOP - 2.0)]

# stairs (local frame: r runs down the stair from the street, n into the bank from the wall line)
TREAD = 33.0
LANDING = 150.0
BOTTOM = 200.0       # bottom landing: its open side is the way out onto the walkway
HEAD = 120.0          # granite threshold at street level before the first riser
STAIR_CLEAR = DP.STAIR_W   # 400
CHEEK = 30.0          # river-side cheek wall
BACK0 = CHEEK + STAIR_CLEAR    # 430
BACK1 = BACK0 + 70.0           # 500
END_W = 70.0          # bottom end wall
BALC = 80.0           # outer stairs: first landing projects this far over the walkway
NOSE_SECTION = [(-5.0, 0.0), (3.0, 0.0), (3.0, 1.4), (2.4, 2.2), (2.4, 3.5), (1.8, 4.0), (-5.0, 4.0)]  # tread nosing

# footbridges
BR_W = 600.0
BR_CAMBER = 50.0
BR_END_TOP = G + 5.0
BR_THICK = 40.0

# inlet and its bridges
INLET_X0, INLET_X1 = DP.INLET[0], DP.INLET[1]          # 7500, 9100: water faces
IW = 60.0                                               # inlet wall thickness
PARAPET_TOP = G + 100.0                                 # inlet coping top, 1 m over the street (bay copings: -3700)
ROAD_Y = (-11900.0, -10300.0)                           # road_bay_drive (tower_city_bay.py)
ROAD_Z = -3798.6
ROAD_X = (6100.0, 10900.0)                              # bridge + approach ramps along the road
ROAD_END = -3715.0                                      # road top where the span meets the inlet walls
ROAD_CAMBER = 25.0
UNDER_ROAD_TOP = WATER_Z + 5.0                          # inlet walls under the road: coping 5 cm over the water
OV_Y = DP.FALLS_OVERLOOK_Y
OV_HALF = 450.0                                         # overlook deck 9 m wide
OV_THICK = 40.0
OV_TOP = PARAPET_TOP + 0.5 + OV_THICK                    # overlook deck top: the deck bears on the parapets
OV_X = (INLET_X0 - IW - 10.0, INLET_X1 + IW + 10.0)     # deck spans the parapets
OV_RISERS = 9
OV_TREAD = 35.0

MATS = {}
PARTS = {}         # the repeated small pieces as real meshes (glass panel, cap rail, shoe channel), built in run()
CNT = {}
L = []
_IGN = []          # actors every landscape trace ignores (River Walk jobs 55-59, 201's water, HLOD stand-ins)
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
    """Approximate ring angle of a point (good to a fraction of a degree within the River Walk rings)."""
    return math.degrees(math.atan2((y - CENTRE[1]) / LB, (x - CENTRE[0]) / LA)) % 360.0


def samples(t0, t1, radius, step_cm):
    """Angles from t0 to t1 (inclusive) so that chords at this radius are at most step_cm."""
    span = t1 - t0
    if span <= 1e-6:
        return [t0, t1]
    n = max(1, int(math.ceil(math.radians(span) * radius / step_cm)))
    return [t0 + span * i / n for i in range(n + 1)]


def complement(arcs):
    """Arcs of the circle not covered by `arcs` (each (a0, a1), a1 > a0, may run past 360)."""
    if not arcs:
        return [(0.0, 360.0)]
    a = sorted(((s % 360.0, s % 360.0 + (e - s)) for s, e in arcs))
    out = []
    for i, (s, e) in enumerate(a):
        ns = a[(i + 1) % len(a)][0] + (360.0 if i == len(a) - 1 else 0.0)
        if ns - e > 1e-6:
            out.append((e, ns))
    return out


def subtract(arcs, cut):
    """Remove the arc `cut` from each arc in `arcs` (all may wrap past 360)."""
    out = []
    c0, c1 = cut
    for a0, a1 in arcs:
        pieces = [(a0, a1)]
        for shift in (-360.0, 0.0, 360.0):
            s0, s1 = c0 + shift, c1 + shift
            nxt = []
            for p0, p1 in pieces:
                if s1 <= p0 or s0 >= p1:
                    nxt.append((p0, p1))
                    continue
                if s0 > p0:
                    nxt.append((p0, s0))
                if s1 < p1:
                    nxt.append((s1, p1))
            pieces = nxt
        out.extend(p for p in pieces if p[1] - p[0] > 0.05)
    return out


def split_at(arc, cuts, max_deg):
    """Split one arc at the given angles (any that fall inside it) and into pieces of at most max_deg."""
    a0, a1 = arc
    pts = {a0, a1}
    for c in cuts:
        for shift in (-360.0, 0.0, 360.0):
            if a0 + 1e-6 < c + shift < a1 - 1e-6:
                pts.add(c + shift)
    pts = sorted(pts)
    out = []
    for s, e in zip(pts[:-1], pts[1:]):
        n = max(1, int(math.ceil((e - s) / max_deg - 1e-9)))
        for i in range(n):
            out.append((s + (e - s) * i / n, s + (e - s) * (i + 1) / n))
    return out


# ------------------------------------------------------------------ landscape traces
def land_z(x, y, top, bottom):
    """Top of the ground (landscape or any mesh that isn't the River Walk's own) at x, y, traced from `top` down to
    `bottom` (start just above the expected level, never from the sky). None when nothing is there."""
    if _world[0] is None:
        _world[0] = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    ign = list(_IGN)
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(_world[0], unreal.Vector(x, y, top), unreal.Vector(x, y, bottom),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ign,
                                                   unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None
        t = h.to_tuple()
        if not t[0]:
            return None
        a = t[9] if len(t) > 9 else None
        if a is not None and ("HLOD" in a.get_class().get_name() or "HLOD" in a.get_actor_label()):
            ign.append(a)
            continue
        return t[5].z
    return None


def channel_state(x, y):
    """'ok' when the walkway ground here is carved down to river level, 'high' when it is still up at the street (or
    no ground was found at all), 'low' (with the z) when it is deeper than the walkway (fill needed). The trace starts
    above the street, so ground job 54 left uncarved is found and reads 'high', never 'low'."""
    z = land_z(x, y, G + 150.0, FLOOR_Z - 150.0)
    if z is None:
        return "high", None
    if z > WALK_TOP + 30.0:
        return "high", z
    if z < SLAB_BOT - 12.0:
        return "low", z
    return "ok", z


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

# Block layout shared by the stone materials. Vertical faces of the loop's walls are coursed along the curve (u is
# arc length round the loop), straight walls along their own face; horizontal faces inside the loop are laid in
# courses that follow the rings (v across them), elsewhere on a world grid. Outputs: u, v (cm), the two world
# directions they increase in (tu, tv), and whether the face is horizontal.
LAYOUT = """
float2 dd = WP.xy - float2(CX, CY);
float rl = max(length(dd), 1.0);
float2 rd = dd / rl;
float2 nxy = N.xy / max(length(N.xy), 0.0001);
float facing = abs(dot(nxy, rd));
float horiz = step(0.7, abs(N.z));
float ang = atan2(dd.y / LB, dd.x / LA);
float rn = length(float2(dd.x / LA, dd.y / LB));
float inloop = step(0.55, rn) * step(rn, 1.5);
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
float tone = lerp(0.86, 1.08, id);
float warm = step(0.8, frac(id * 7.31));
float3 col = base * tone * (0.92 + 0.14 * n);
col = lerp(col, col * float3(1.04, 1.0, 0.93), warm * 0.6);
float fleck = frac(sin(dot(floor(WP * 0.9), float3(31.7, 11.3, 57.1))) * 24634.63);
col = lerp(col, col * 0.78, step(0.965, fleck));
float z = WP.z;
float grime = (1.0 - smoothstep(WALKZ, WALKZ + 40.0, z)) * step(RIVERZ - 400.0, z);
col *= 1.0 - 0.10 * grime;
float inlet = step(INX0 - 80.0, WP.x) * step(WP.x, INX1 + 80.0) * step(FALLSY - 60.0, WP.y);
float wl = lerp(RIVERZ, BAYZ, inlet);
float wet = 1.0 - smoothstep(wl + 2.0, wl + 14.0, z + (n - 0.5) * 6.0);
float sub = 1.0 - smoothstep(wl - 30.0, wl - 4.0, z);
col = lerp(col, col * float3(0.42, 0.45, 0.44), wet);
col = lerp(col, col * float3(0.72, 0.86, 0.66), sub * 0.7);
col = lerp(col, col * 0.42, joint);
float rough = lerp(ROUGH + 0.08 * (n - 0.5), 0.92, joint);
rough = lerp(rough, 0.26, wet);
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

CONCRETE = NOISE.replace("SCALE", "0.02") + """
float g = frac(sin(dot(floor(WP * 1.7), float3(12.9898, 78.233, 37.719))) * 43758.5453);
float3 col = float3(0.80, 0.80, 0.78) * (0.95 + 0.07 * n) * (0.985 + 0.03 * g);
return float4(col, 0.55 + 0.1 * n);
"""


def _fill(code, **kw):
    rep = {"CX": CENTRE[0], "CY": CENTRE[1], "LA": LA, "LB": LB, "WALKZ": WALK_TOP, "RIVERZ": RIVER_Z, "BAYZ": WATER_Z,
           "INX0": INLET_X0, "INX1": INLET_X1, "FALLSY": DP.FALLS_Y}
    rep.update(kw)
    for k in sorted(rep, key=len, reverse=True):
        code = code.replace(k, f"{float(rep[k]):.4f}" if isinstance(rep[k], (int, float)) else str(rep[k]))
    return code


def stone_material(name, base, rough, joints, ch=45.0, rh=40.0, bl0=85.0, bl1=55.0, pl=60.0, jw=0.5, bev=2.2):
    """Procedural stone (coursed blocks or flagstones, joints, bevelled arrises in a world-space normal)."""
    m = new_material(name)
    kw = dict(BASE_R=base[0], BASE_G=base[1], BASE_B=base[2], ROUGH=rough, JOINTS=1.0 if joints else 0.0, CH=ch,
              RH=rh, BL0=bl0, BL1=bl1, PL=pl, JW=jw, BEV=bev)
    wp = node(m, unreal.MaterialExpressionWorldPosition)
    nv = node(m, unreal.MaterialExpressionVertexNormalWS)
    c = custom(m, _fill(STONE_COLOUR, **kw), 4, WP=wp, N=nv)
    rgb = node(m, unreal.MaterialExpressionComponentMask, {"r": True, "g": True, "b": True, "a": False}, Input=c)
    ro = node(m, unreal.MaterialExpressionComponentMask, {"r": False, "g": False, "b": False, "a": True}, Input=c)
    mel.connect_material_property(rgb, "", MP.MP_BASE_COLOR)
    mel.connect_material_property(ro, "", MP.MP_ROUGHNESS)
    mel.connect_material_property(const(m, 0.0), "", MP.MP_METALLIC)
    if joints:
        try:
            m.set_editor_property("tangent_space_normal", False)
            nn = custom(m, _fill(STONE_NORMAL, **kw), 3, WP=wp, N=nv)
            mel.connect_material_property(nn, "", MP.MP_NORMAL)
        except Exception as e:  # noqa: BLE001
            log(f"  {name}: bevel normal skipped ({e})")
    mel.recompile_material(m)
    return m


def simple_material(name, code):
    m = new_material(name)
    wp = node(m, unreal.MaterialExpressionWorldPosition)
    nv = node(m, unreal.MaterialExpressionVertexNormalWS)
    c = custom(m, _fill(code, BASE_R=0, BASE_G=0, BASE_B=0, ROUGH=0.5, JOINTS=1.0, CH=45.0, RH=40.0, BL0=150.0,
                        BL1=0.0, PL=150.0, JW=0.4, BEV=1.0), 4, WP=wp, N=nv)
    rgb = node(m, unreal.MaterialExpressionComponentMask, {"r": True, "g": True, "b": True, "a": False}, Input=c)
    ro = node(m, unreal.MaterialExpressionComponentMask, {"r": False, "g": False, "b": False, "a": True}, Input=c)
    mel.connect_material_property(rgb, "", MP.MP_BASE_COLOR)
    mel.connect_material_property(ro, "", MP.MP_ROUGHNESS)
    mel.connect_material_property(const(m, 0.0), "", MP.MP_METALLIC)
    mel.recompile_material(m)
    return m


def reuse(path, fallback):
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        m = unreal.load_asset(path)
        if m is not None:
            return m
    log(f"  {path} missing: using {fallback.get_name()}")
    return fallback


def build_materials():
    M = {}
    # pale limestone (sRGB about 205/195/176): coursed ashlar on walls, flagstones on the walkways, honed treads
    M["stone"] = stone_material("M_RWB_Limestone", (0.58, 0.54, 0.46), 0.72, True)
    M["stone_solid"] = stone_material("M_RWB_LimestoneHoned", (0.60, 0.565, 0.49), 0.55, False)
    M["paving"] = stone_material("M_RWB_Paving", (0.63, 0.60, 0.53), 0.66, True, rh=45.0, pl=70.0, jw=0.3, bev=1.4)
    M["granite"] = simple_material("M_RWB_Granite", GRANITE)
    M["white"] = simple_material("M_RWB_WhiteConcrete", CONCRETE)
    M["glass"] = reuse("/Game/Materials/M_Glass", M["white"])
    M["steel"] = reuse("/Game/City/StreetLife/M_Lifex_BrushedSteel", reuse("/Game/Materials/M_Steel", M["white"]))
    M["black"] = reuse("/Game/Materials/Exterior/M_Ext_Black", M["granite"])
    M["led"] = reuse("/Game/Materials/Exterior/M_Ext_WarmStrip", M["white"])
    M["soil"] = reuse("/Game/City/StreetLife/M_Lifex_Soil", reuse("/Game/City/Furniture/M_Furn_Soil", M["granite"]))
    M["pale"] = reuse("/Game/Bay/MI_Bay_StoneWhite", M["stone_solid"])        # the bay's coping stone
    M["asphalt"] = reuse("/Game/City/Grid/MI_Grid_Asphalt", reuse("/Game/Bay/MI_Bay_Asphalt", M["granite"]))
    M["kerb"] = reuse("/Game/City/Grid/MI_Grid_Granite", M["granite"])
    M["pavers"] = reuse("/Game/City/Grid/MI_Grid_Pavers", M["paving"])
    M["paint_w"] = reuse("/Game/City/Grid/MI_Grid_PaintWhite", M["white"])
    M["paint_y"] = reuse("/Game/City/Grid/MI_Grid_PaintYellow", M["white"])
    for k in ("leaf_a", "leaf_c", "leaf_w"):
        path = {"leaf_a": "/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a", "leaf_c": "/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_c",
                "leaf_w": "/Game/Bay/ParkDetail/MI_ParkX_Leaf_bloomw"}[k]
        M[k] = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    return M


# ------------------------------------------------------------------ generated meshes


# ------------------------------------------------------------------ cut planes (pieces end flush against straight things)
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


class Cuts:
    """Planes that pieces end against, keyed by the angle where they cross the wall line (W ring of that bank)."""

    def __init__(self):
        self.items = []

    def add(self, theta, fn):
        self.items.append((theta % 360.0, fn))

    def at(self, theta):
        t = theta % 360.0
        for th, fn in self.items:
            d = abs(th - t)
            if min(d, 360.0 - d) < 1e-6:
                return fn
        return None


def offset_of(x, y):
    """Ring offset of a point (the o with ((x-cx)/(A+o))^2 + ((y-cy)/(B+o))^2 = 1)."""
    dx, dy = x - CENTRE[0], y - CENTRE[1]
    lo, hi = -min(LA, LB) + 50.0, 6000.0
    for _ in range(50):
        mid = (lo + hi) / 2.0
        if (dx / (LA + mid)) ** 2 + (dy / (LB + mid)) ** 2 > 1.0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


# ------------------------------------------------------------------ generated meshes
class MeshB:
    """Triangle soup by material section. Every quad gets its own four vertices with the normals given, so curved
    runs shade smooth (normals from the ring) and every hard edge stays hard."""

    def __init__(self):
        self.secs = {}
        self.order = []

    def quad(self, sec, pts, nrms, want):
        cr = _cross(_sub(pts[2], pts[0]), _sub(pts[3], pts[1]))
        if abs(cr[0]) + abs(cr[1]) + abs(cr[2]) < 1e-4:
            return
        if nrms is None:          # flat: the face's own normal, turned toward `want`
            ln = math.sqrt(_dot(cr, cr))
            f = 1.0 if _dot(cr, want) >= 0.0 else -1.0
            nrms = [(f * cr[0] / ln, f * cr[1] / ln, f * cr[2] / ln)] * 4
        if sec not in self.secs:
            self.secs[sec] = ([], [], [], [])
            self.order.append(sec)
        V, Nn, U, T = self.secs[sec]
        b = len(V)
        for p, n in zip(pts, nrms):
            V.append(p)
            Nn.append(n)
            U.append(((p[0] + p[1]) / 100.0, p[2] / 100.0) if abs(n[2]) < 0.7 else (p[0] / 100.0, p[1] / 100.0))
        if _dot(cr, want) >= 0.0:
            T.extend([(b, b + 1, b + 2), (b, b + 2, b + 3)])
        else:
            T.extend([(b, b + 2, b + 1), (b, b + 3, b + 2)])

    def tri(self, sec, pts, nrms, want):
        cr = _cross(_sub(pts[1], pts[0]), _sub(pts[2], pts[0]))
        if abs(cr[0]) + abs(cr[1]) + abs(cr[2]) < 1e-4:
            return
        if nrms is None:
            ln = math.sqrt(_dot(cr, cr))
            f = 1.0 if _dot(cr, want) >= 0.0 else -1.0
            nrms = [(f * cr[0] / ln, f * cr[1] / ln, f * cr[2] / ln)] * 3
        if sec not in self.secs:
            self.secs[sec] = ([], [], [], [])
            self.order.append(sec)
        V, Nn, U, T = self.secs[sec]
        b = len(V)
        for p, n in zip(pts, nrms):
            V.append(p)
            Nn.append(n)
            U.append(((p[0] + p[1]) / 100.0, p[2] / 100.0) if abs(n[2]) < 0.7 else (p[0] / 100.0, p[1] / 100.0))
        T.append((b, b + 1, b + 2) if _dot(cr, want) >= 0.0 else (b, b + 2, b + 1))

    def empty(self):
        return not self.order


def lbox(mb, sec, x0, x1, y0, y1, z0, z1):
    """An axis-aligned box in a mesh's local space (for the small parts: shoe jaws, inlays)."""
    for quad, want in (
        (((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)), (0.0, 0.0, 1.0)),
        (((x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0)), (0.0, 0.0, -1.0)),
        (((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)), (0.0, -1.0, 0.0)),
        (((x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)), (0.0, 1.0, 0.0)),
        (((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)), (-1.0, 0.0, 0.0)),
        (((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)), (1.0, 0.0, 0.0)),
    ):
        mb.quad(sec, list(quad), None, want)


def _tri2d(prof):
    """Triangles (index triples) of a simple polygon, ear-clipped (so the concave drip groove closes cleanly too)."""
    n = len(prof)
    idx = list(range(n))
    area = sum(prof[i][0] * prof[(i + 1) % n][1] - prof[(i + 1) % n][0] * prof[i][1] for i in range(n))
    if area < 0:
        idx.reverse()
    out = []
    while len(idx) > 3:
        for i in range(len(idx)):
            ia, ib, ic = idx[i - 1], idx[i], idx[(i + 1) % len(idx)]
            a, b, c = prof[ia], prof[ib], prof[ic]
            if (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) <= 1e-9:
                continue
            if any(not (j in (ia, ib, ic)) and _in_tri(prof[j], a, b, c) for j in idx):
                continue
            out.append((ia, ib, ic))
            idx.pop(i)
            break
        else:  # a self-touching profile: stop rather than loop
            return out
    if len(idx) == 3:
        out.append(tuple(idx))
    return out


def _in_tri(p, a, b, c):
    return ((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) > 1e-9
            and (c[0] - b[0]) * (p[1] - b[1]) - (c[1] - b[1]) * (p[0] - b[0]) > 1e-9
            and (a[0] - c[0]) * (p[1] - c[1]) - (a[1] - c[1]) * (p[0] - c[0]) > 1e-9)


def profile_solid(mb, sec, prof, length=100.0, along="x"):
    """A 2D profile [(a, b)] extruded 100 cm (or `length`) along local x (a -> local y, b -> local z) or along local
    y (a -> local x, b -> local z), both ends closed. For the repeated small parts, which instances then stretch
    along the extrusion only (the profile never distorts)."""
    n = len(prof)
    area = sum(prof[i][0] * prof[(i + 1) % n][1] - prof[(i + 1) % n][0] * prof[i][1] for i in range(n))
    if area < 0:
        prof = list(reversed(prof))
    h0, h1 = -length / 2.0, length / 2.0
    for i in range(n):
        a0, b0 = prof[i]
        a1, b1 = prof[(i + 1) % n]
        na, nb = b1 - b0, -(a1 - a0)
        ln = math.hypot(na, nb) or 1.0
        want = (0.0, na / ln, nb / ln) if along == "x" else (na / ln, 0.0, nb / ln)
        if along == "x":
            pts = [(h0, a0, b0), (h1, a0, b0), (h1, a1, b1), (h0, a1, b1)]
        else:
            pts = [(a0, h0, b0), (a0, h1, b0), (a1, h1, b1), (a1, h0, b1)]
        mb.quad(sec, pts, None, want)
    for h, sgn in ((h1, 1.0), (h0, -1.0)):
        want = (sgn, 0.0, 0.0) if along == "x" else (0.0, sgn, 0.0)
        for ia, ib, ic in _tri2d(prof):
            pts = [(h, *prof[k]) if along == "x" else (prof[k][0], h, prof[k][1]) for k in (ia, ib, ic)]
            mb.tri(sec, pts, None, want)


def ring_prism(mb, sec, ths, o_a, o_b, z0, z1, end0=None, end1=None, bottom=False):
    """A closed strip between two ring offsets over the angles ths, from z0 to z1 (scalars or one value per angle).
    end0 / end1: planes (signed distance functions) the first / last end is cut flush to; else the end is the ring's
    own cross-section. No bottom face unless asked (it is normally in the ground)."""
    lo, hi = min(o_a, o_b), max(o_a, o_b)
    n = len(ths)
    Z0 = list(z0) if isinstance(z0, (list, tuple)) else [z0] * n
    Z1 = list(z1) if isinstance(z1, (list, tuple)) else [z1] * n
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
    dn = (0.0, 0.0, -1.0)
    for i in range(n - 1):
        j = i + 1
        a, b, c, d = plo[i], phi[i], phi[j], plo[j]
        mb.quad(sec, [(a[0], a[1], Z1[i]), (b[0], b[1], Z1[i]), (c[0], c[1], Z1[j]), (d[0], d[1], Z1[j])], None, up)
        if bottom:
            mb.quad(sec, [(a[0], a[1], Z0[i]), (b[0], b[1], Z0[i]), (c[0], c[1], Z0[j]), (d[0], d[1], Z0[j])], None, dn)
        ni, nj = nlo[i], nlo[j]
        w = (-(ni[0] + nj[0]), -(ni[1] + nj[1]), 0.0)
        mb.quad(sec, [(a[0], a[1], Z0[i]), (d[0], d[1], Z0[j]), (d[0], d[1], Z1[j]), (a[0], a[1], Z1[i])],
                [(-ni[0], -ni[1], 0.0), (-nj[0], -nj[1], 0.0), (-nj[0], -nj[1], 0.0), (-ni[0], -ni[1], 0.0)], w)
        ni, nj = nhi[i], nhi[j]
        w = (ni[0] + nj[0], ni[1] + nj[1], 0.0)
        mb.quad(sec, [(b[0], b[1], Z0[i]), (c[0], c[1], Z0[j]), (c[0], c[1], Z1[j]), (b[0], b[1], Z1[i])],
                [(ni[0], ni[1], 0.0), (nj[0], nj[1], 0.0), (nj[0], nj[1], 0.0), (ni[0], ni[1], 0.0)], w)
    for idx, nb, sgn in ((0, 1, -1.0), (n - 1, n - 2, 1.0)):
        a, b = plo[idx], phi[idx]
        m_in = ((plo[nb][0] + phi[nb][0]) / 2.0, (plo[nb][1] + phi[nb][1]) / 2.0)
        m_end = ((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0)
        w = (m_end[0] - m_in[0], m_end[1] - m_in[1], 0.0)
        mb.quad(sec, [(a[0], a[1], Z0[idx]), (b[0], b[1], Z0[idx]), (b[0], b[1], Z1[idx]), (a[0], a[1], Z1[idx])],
                None, w)


def ring_profile(mb, sec, ths, prof, of, rad=1.0, e0=None, e1=None):
    """Sweep a closed profile [(d, z)] round a ring over the angles ths: of(d) gives the ring offset of d, rad (+1/-1)
    the sign d has in that offset. Vertices are shared round the curve so curved faces shade smooth; duplicate a
    profile point to keep an edge hard. Both ends are capped and are cut flush to the planes e0 / e1."""
    n = len(prof)
    area = sum(prof[i][0] * prof[(i + 1) % n][1] - prof[(i + 1) % n][0] * prof[i][1] for i in range(n))
    if area < 0:
        prof = list(reversed(prof))
    pn = []
    for k in range(n):
        acc = []
        for ka in ((k - 1) % n, k):
            d0, z0 = prof[ka]
            d1, z1 = prof[(ka + 1) % n]
            nn, nz = z1 - z0, -(d1 - d0)
            ln = math.hypot(nn, nz) or 1.0
            acc.append((nn / ln, nz / ln))
        v = (acc[0][0] + acc[1][0], acc[0][1] + acc[1][1])
        ln = math.hypot(*v) or 1.0
        pn.append((v[0] / ln, v[1] / ln))
    T = [[t for t in ths] for _ in range(n)]
    if e0 is not None:
        for k in range(n):
            T[k][0] = plane_theta(e0, of(prof[k][0]), ths[0])
    if e1 is not None:
        for k in range(n):
            T[k][-1] = plane_theta(e1, of(prof[k][0]), ths[-1])
    for i in range(len(ths) - 1):
        for k in range(n):
            ka = (k + 1) % n
            p0, p1 = prof[k], prof[ka]
            pts, nrms = [], []
            for tt, pp, nn in ((T[k][i], p0, pn[k]), (T[ka][i], p1, pn[ka]),
                               (T[ka][i + 1], p1, pn[ka]), (T[k][i + 1], p0, pn[k])):
                x, y = rp(tt, of(pp[0]))
                nx, ny = nrm(tt, of(pp[0]))
                pts.append((x, y, pp[1]))
                nrms.append((rad * nx * nn[0], rad * ny * nn[0], nn[1]))
            nx, ny = nrm(T[k][i], of(p0[0]))     # the face's outward side (the winding is chosen from it)
            want = (rad * nx * pn[k][0], rad * ny * pn[k][0], pn[k][1])
            mb.quad(sec, pts, nrms, want)
    for idx, sgn in ((0, -1.0), (len(ths) - 1, 1.0)):
        want = (sgn * tng(ths[idx], of(0.0))[0], sgn * tng(ths[idx], of(0.0))[1], 0.0)
        for ia, ib, ic in _tri2d(prof):
            pts = []
            for k in (ia, ib, ic):
                x, y = rp(T[k][idx], of(prof[k][0]))
                pts.append((x, y, prof[k][1]))
            mb.tri(sec, pts, None, want)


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
    sm = build_mesh("SM_RWB_" + label, mb)
    a = ea.spawn_actor_from_object(sm, unreal.Vector(0.0, 0.0, 0.0), unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + sub)
    c = a.static_mesh_component
    c.set_mobility(unreal.ComponentMobility.STATIC)
    for i, s in enumerate(mb.order):
        c.set_material(i, MATS[s])
    count("mesh_actors")
    return a


# ------------------------------------------------------------------ instancing
_sds = [None]
NO_SHADOW = ("glass", "led", "paint_w", "paint_y")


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

    def piece(self, key, part, mat, x, y, z, yaw=0.0, pitch=0.0, sx=1.0, sy=1.0):
        """A real mesh part (PARTS[part]) at x, y, z, stretched by sx along its x and sy along its y."""
        if PARTS.get(part) is None or sx < 0.01 or sy < 0.01:
            return
        self.add(key, PARTS[part], mat, xform(x, y, z, yaw, pitch, sx, sy, 1.0))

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


def build_parts():
    """The repeated balustrade pieces as real meshes (stretched along x by each instance, so the section never
    distorts): a chamfered glass panel, a rounded cap rail and the shoe channel it clamps into. All z from the base."""
    mb = MeshB()
    profile_solid(mb, "glass", [(-0.8, 2.0), (0.8, 2.0), (0.8, 110.6), (0.5, 111.0), (-0.5, 111.0), (-0.8, 110.6)])
    PARTS["glass"] = build_mesh("SM_RWB_PartGlass", mb)
    mb = MeshB()
    profile_solid(mb, "steel", [(d, z + 111.0) for d, z in CAP_SECTION])
    PARTS["cap"] = build_mesh("SM_RWB_PartCapRail", mb)
    mb = MeshB()
    lbox(mb, "black", -50.0, 50.0, -3.5, 3.5, 0.0, 2.0)
    lbox(mb, "black", -50.0, 50.0, -3.5, -0.9, 2.0, 8.0)
    lbox(mb, "black", -50.0, 50.0, 0.9, 3.5, 2.0, 8.0)
    PARTS["shoe"] = build_mesh("SM_RWB_PartShoe", mb)
    mb = MeshB()
    profile_solid(mb, "granite", NOSE_SECTION, along="y")
    PARTS["nosing"] = build_mesh("SM_RWB_PartNosing", mb)
    mb = MeshB()
    profile_solid(mb, "pale", [(-34.0, 0.0), (34.0, 0.0), (34.0, 17.0), (31.0, 20.0), (-31.0, 20.0), (-34.0, 17.0)])
    PARTS["coping"] = build_mesh("SM_RWB_PartCoping", mb)


def rail_ism(B, x, y, z, yaw, length, pitch=0.0):
    """A shoe, chamfered glass panel and rounded cap rail, centred on x, y, standing on z (all one 116 cm rail)."""
    if length < 5.0:
        return 0
    B.piece("shoe", "shoe", "black", x, y, z, yaw, pitch, length / 100.0)
    B.piece("glass", "glass", "glass", x, y, z, yaw, pitch, (length - 0.6) / 100.0)
    B.piece("cap", "cap", "steel", x, y, z, yaw, pitch, length / 100.0)
    return 1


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

    def aabb(self, s0, s1, n0, n1, z0, z1):
        pts = [self.pt(s, n) for s in (s0, s1) for n in (n0, n1)]
        return (min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts),
                min(z0, z1), max(z0, z1))

    def box(self, B, mat, s0, s1, n0, n1, z0, z1, key=None):
        x, y = self.pt((s0 + s1) / 2.0, (n0 + n1) / 2.0)
        B.box(mat, x, y, (z0 + z1) / 2.0, abs(s1 - s0), abs(n1 - n0), abs(z1 - z0), self.yaw, 0.0, key)

    def slope(self, B, mat, s0, s1, n0, n1, zs0, zs1, depth, key=None):
        """A pitched box from s0 (top surface at zs0) to s1 (top at zs1), `depth` thick measured vertically."""
        if s1 < s0:
            s0, s1, zs0, zs1 = s1, s0, zs1, zs0
        ds = s1 - s0
        dz = zs1 - zs0
        ang = math.atan2(dz, ds)
        length = math.hypot(ds, dz)
        x, y = self.pt((s0 + s1) / 2.0, (n0 + n1) / 2.0)
        zc = (zs0 + zs1) / 2.0 - depth / 2.0
        B.box(mat, x, y, zc, length, abs(n1 - n0), depth * math.cos(ang), self.yaw, math.degrees(ang), key)


# ------------------------------------------------------------------ plan: who owns which arc
def sibling_thetas(prefix, outer):
    """Ring angles of the pieces job 56 (rwl_) or 57 (rwi_) has in the level inside their own plot band (outer bank
    between the wall line and outer_bank, or the island ring between island_ring and the island wall line), and the
    plan positions of all their pieces."""
    lo, hi = (W_OFF - 20.0, DP.RING["outer_bank"] + 200.0) if outer else (DP.RING["island_ring"] - 50.0, -W_OFF + 20.0)
    out, pts = [], []
    n_act = 0
    for a in ea.get_all_level_actors():
        if not a.get_actor_label().startswith(prefix):
            continue
        n_act += 1
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            if isinstance(c, unreal.InstancedStaticMeshComponent):
                for i in range(c.get_instance_count()):
                    t = c.get_instance_transform(i, True).translation
                    pts.append((t.x, t.y))
            else:
                o = unreal.SystemLibrary.get_component_bounds(c)[0]
                pts.append((o.x, o.y))
    for x, y in pts:
        if lo <= offset_of(x, y) <= hi:
            out.append(theta_of(x, y))
    return n_act, out, pts


def wall_arcs(plots, prefix, outer):
    """Arcs this job walls: everything that isn't a building plot, plus plots the building job left empty."""
    n_act, ths, pts = sibling_thetas(prefix, outer)
    name = "job 56 (rwl_)" if outer else "job 57 (rwi_)"
    if n_act == 0:
        log(f"{name} has not run yet: its {len(plots)} plots are left open for it; re-run rw_banks after it to close "
            "any plot it leaves empty")
        reserved = list(plots)
    else:
        reserved = [p for p in plots if any(in_arc(t, p) for t in ths)]
        empty = [p for p in plots if p not in reserved]
        log(f"{name} is in the level ({n_act} actors): {len(reserved)} plots built, {len(empty)} empty plots walled"
            + (": " + ", ".join(f"{a:.0f}-{b:.0f}" for a, b in empty) if empty else ""))
    return complement(reserved), reserved, pts


# Job 56's arcade stands on the wall line and puts a stone pier, centred on the plot boundary, at each end of a built
# plot: half of it reaches into the wall run next door. These must match rw_lounges.py: PIER_W 70 and PIER_D 60 centred
# on ring offset W + 30 (yaw along the ring tangent), its plinth 80 wide from W - 6 up to FZ + 35, the pier and the
# arcade's entablature meeting at ZE0 = FZ + 363, with FZ = RW_WALK_Z + 3.
RWL_PIER_O = 30.0
RWL_PIER_HALF = 35.0
RWL_PLINTH_HALF = 40.0
RWL_PLINTH_FRONT = -6.0
RWL_PLINTH_TOP = DP.RW_WALK_Z + 38.0
RWL_ZE0 = DP.RW_WALK_Z + 366.0
END_CHEEK = 25.0          # stone end cheek closing the planted bed where a wall run meets a building plot


def cm_per_deg(th, off):
    a, b = rp(th, off), rp(th + 0.01, off)
    return math.hypot(b[0] - a[0], b[1] - a[1]) / 0.01


def pier_frame(a, dirn):
    """Centre of job 56's end pier at plot boundary a, and the unit tangent pointing into the wall run (dirn +1: the
    run lies at larger angles)."""
    c = rp(a, W_OFF + RWL_PIER_O)
    yaw = math.radians(DP.at(a, 0.0)[2] + 90.0)
    t = (math.cos(yaw), math.sin(yaw))
    p0, p1 = rp(a, W_OFF), rp(a + 0.01, W_OFF)
    if (p1[0] - p0[0]) * t[0] + (p1[1] - p0[1]) * t[1] < 0.0:
        t = (-t[0], -t[1])
    return c, (t[0] * dirn, t[1] * dirn)


def has_pier(a, pts):
    c, _ = pier_frame(a, 1.0)
    return any(math.hypot(x - c[0], y - c[1]) < 8.0 for x, y in pts)


def rwl_bay_end_plane(a, dirn):
    """The plane job 56's end bay (its entablature, cornice and architrave tiles) stops at, at plot boundary a, moved
    0.5 cm into the wall run. Must match rw_lounges.py: plan_units (UNIT_TARGET 1750, BAY_TARGET 440, the arc measured
    over 40 chords on the wall line) and ring_box (pad 1 cm) for the tiles off(0..50), off(-15..55), off(-3..0)."""
    plot = next((p for p in DP.OUTER_PLOTS if abs((a - p[0] + 180.0) % 360.0 - 180.0) < 1e-6
                 or abs((a - p[1] + 180.0) % 360.0 - 180.0) < 1e-6), None)
    if plot is None:
        return None
    a0, a1 = plot
    pts = [rp(a0 + (a1 - a0) * i / 40.0, W_OFF) for i in range(41)]
    arc = sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(40))
    n = max(1, int(round(arc / 1750.0)))
    nb = max(3, int(round(arc / n / 440.0)))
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


def side_plane(c, t, s):
    """The plane across the wall s cm from the pier's centre, parallel to the pier's side faces."""
    return lambda x, y: (x - c[0]) * t[0] + (y - c[1]) * t[1] - s


def wall_end(mb, a, dirn, sgn, pier, far, f_far):
    """Closes a terraced wall run at the boundary a of a building plot (dirn +1: the run starts at a, -1: it ends
    there). Without a job 56 pier: the bed gets a 25 cm stone end cheek. With one: the lower step runs on to the
    boundary in front of the pier, a stone cheek closes the bed in front of the pier, and over the pier only the upper
    wall's top (from the pier top to the coping) and the coping run on, stopping 0.5 cm short of the arcade's
    end bay; the full-height wall stops 0.5 cm clear of the pier and its plinth.
    Returns (angle where the run's ordinary terrace begins, the plane it is cut to or None, the plane the coping's
    glass stops at or None). far / f_far: the run's other end (and its plane), which nothing here passes."""
    W = sgn * W_OFF

    def o(d):
        return W + sgn * d

    def prism(sec, d0, d1, z0, z1, t_near, f_near, t_far, f_far):
        lo, hi = sorted((t_near, t_far))
        ths = samples(lo, hi, LA + W_OFF, 60.0)
        e0, e1 = (f_near, f_far) if dirn > 0 else (f_far, f_near)
        ring_prism(mb, sec, ths, o(d0), o(d1), z0, z1, e0, e1)

    def prof(sec, pf, t_near, f_near, t_far, f_far):
        lo, hi = sorted((t_near, t_far))
        ths = samples(lo, hi, LA + W_OFF, 60.0)
        e0, e1 = (f_near, f_far) if dirn > 0 else (f_far, f_near)
        ring_profile(mb, sec, ths, pf, o, sgn, e0, e1)

    per = cm_per_deg(a, W)
    if not pier:
        tc, fc = a + dirn * END_CHEEK / per, None
        if (tc - far) * dirn >= 0.0:
            tc, fc = far, f_far
        prism("granite", WALK_BACK, TER_BED0, BASE, WALK_TOP + 35.0, a, None, tc, fc)
        prism("stone", TER_FACE, TER_BED0, WALK_TOP + 35.0, T1, a, None, tc, fc)
        prof("granite", LSTEP_SECTION, a, None, tc, fc)
        prism("led", TER_FACE - 2.5, TER_FACE - 0.5, T1 - 2.0, T1 - 0.5, a, None, tc, fc)
        prism("stone", TER_BED0, 0.0, BASE, T1, a, None, tc, fc)
        prism("granite", TER_BED0 + 5.0, 0.0, T1, T1 + 10.0, a, None, tc, fc)
        prism("stone", 0.0, TER_T2, BASE, COPING_TOP - 12.0, a, None, tc, fc)
        prof("granite", COPE_SECTION, a, None, tc, fc)
        return tc, fc, None
    c, t = pier_frame(a, dirn)
    p40 = side_plane(c, t, RWL_PLINTH_HALF + 0.5)
    p35 = side_plane(c, t, RWL_PIER_HALF + 0.5)
    pend = rwl_bay_end_plane(a, dirn) or side_plane(c, t, 3.5)
    t40 = plane_theta(p40, W, a + dirn * (RWL_PLINTH_HALF + 0.5) / per)
    t35 = plane_theta(p35, W, a + dirn * (RWL_PIER_HALF + 0.5) / per)
    tend = plane_theta(pend, W, a + dirn * 2.0 / per)
    if (t40 - far) * dirn >= 0.0:
        log(f"WARNING: the wall run at {a:.1f} deg is too short to meet job 56's end pier; only its cheek is built")
        return wall_end(mb, a, dirn, sgn, False, far, f_far)
    # lower step, its LED and coping: on to the boundary, in front of the pier
    prism("granite", WALK_BACK, TER_BED0, BASE, WALK_TOP + 35.0, a, None, t40, p40)
    prism("stone", TER_FACE, TER_BED0, WALK_TOP + 35.0, T1, a, None, t40, p40)
    prof("granite", LSTEP_SECTION, a, None, t40, p40)
    prism("led", TER_FACE - 2.5, TER_FACE - 0.5, T1 - 2.0, T1 - 0.5, a, None, t40, p40)
    # end cheek closing the bed, in front of the pier face, over the plinth's front
    prism("stone", TER_BED0, RWL_PLINTH_FRONT - 0.5, BASE, T1, a, None, t40, p40)
    prism("stone", RWL_PLINTH_FRONT - 0.5, -0.1, RWL_PLINTH_TOP + 0.5, T1, a, None, t40, p40)
    prism("granite", TER_BED0 + 5.0, -0.1, T1, T1 + 10.0, a, None, t40, p40)
    # upper wall: over the plinth beside the pier, then over the pier top to the coping
    prism("stone", 0.0, TER_T2, RWL_PLINTH_TOP + 0.5, COPING_TOP - 12.0, t35, p35, t40, p40)
    prism("stone", 0.0, TER_T2, RWL_ZE0 + 0.5, COPING_TOP - 12.0, tend, pend, t35, p35)
    prof("granite", COPE_SECTION, tend, pend, t40, p40)
    return t40, p40, pend


# ------------------------------------------------------------------ stairs
def stair_steps(flights):
    total = sum(flights)
    rise = (G - WALK_TOP) / total
    steps = []
    r = 0.0
    k = 0
    for fi, nf in enumerate(flights):
        for j in range(nf):
            k += 1
            z = G - k * rise
            if j == nf - 1:
                kind = "bottom" if fi == len(flights) - 1 else "landing"
                run = BOTTOM if kind == "bottom" else LANDING
            else:
                kind, run = "tread", TREAD
            steps.append({"r0": r, "r1": r + run, "z": z, "kind": kind, "k": k})
            r += run
    return steps, rise, r


class Stair:
    """A stair set into the bank beside the wall. Local frame: r runs down the stair from the street (r = 0 is the
    first riser), n runs from the wall line into the bank (the river-side cheek wall is n -1..30, the clear stair
    30..430, the back wall 430..500)."""

    def __init__(self, th, outer, idx):
        self.th = th
        self.outer = outer
        self.sgn = 1.0 if outer else -1.0
        self.W = self.sgn * W_OFF
        self.flights = [9, 10, 9] if outer else [14, 14]
        self.steps, self.rise, self.L = stair_steps(self.flights)
        self.dirn = 1.0 if idx % 2 == 0 else -1.0
        self.name = f"{'o' if outer else 'i'}{int(round(th)):03d}"
        c = rp(th, self.W)
        nv = nrm(th, self.W)
        nv = (nv[0] * self.sgn, nv[1] * self.sgn)
        fr = Fr(c, tng(th, self.W), nv)
        # centre the straight stair on the curve: its face line sits half the sagitta off the ring at the centre
        s_far = self.L / 2.0 + END_W
        ends = [self._theta_for_s(fr, s) for s in (-s_far, s_far)]
        n_end = sum(fr.local(rp(t, self.W))[1] for t in ends) / 2.0
        self.fr = Fr(fr.pt(0.0, n_end / 2.0), fr.t, fr.nv)
        self.s_top = -self.dirn * self.L / 2.0
        self.ok = False
        # where the terraced wall stops either side: planes across the stair at its two ends
        s_a, s_b = self.s_of(-HEAD), self.s_of(self.L + END_W)
        self.cut_a = (self._theta_for_s(self.fr, s_a), lambda x, y, s=s_a: self.fr.local((x, y))[0] - s)
        self.cut_b = (self._theta_for_s(self.fr, s_b), lambda x, y, s=s_b: self.fr.local((x, y))[0] - s)
        self.span = (min(self.cut_a[0], self.cut_b[0]), max(self.cut_a[0], self.cut_b[0]))

    def s_of(self, r):
        return self.s_top + self.dirn * r

    @property
    def rdir(self):
        return (self.fr.t[0] * self.dirn, self.fr.t[1] * self.dirn)

    def _theta_for_s(self, fr, s):
        return plane_theta(lambda x, y: fr.local((x, y))[0] - s, self.W, self.th, 20.0)

    def P(self, r, n, z):
        x, y = self.fr.pt(self.s_of(r), n)
        return (x, y, z)

    def box(self, B, mat, r0, r1, n0, n1, z0, z1, key=None):
        s0, s1 = self.s_of(r0), self.s_of(r1)
        self.fr.box(B, mat, min(s0, s1), max(s0, s1), n0, n1, z0, z1, key)

    def slope(self, B, mat, r0, r1, n0, n1, z0, z1, depth, key=None):
        self.fr.slope(B, mat, self.s_of(r0), self.s_of(r1), n0, n1, z0, z1, depth, key)

    def cross(self, B, mat, r, n0, n1, z0, z1, thick=1.5, key=None):
        """A panel across the stair (along n) centred on r."""
        self.box(B, mat, r - thick / 2.0, r + thick / 2.0, n0, n1, z0, z1, key)

    def aabb(self):
        s0, s1 = self.s_of(-HEAD), self.s_of(self.L + END_W)
        return self.fr.aabb(min(s0, s1), max(s0, s1), -BALC - 10.0, BACK1 + 10.0, BASE, G + 130.0)

    def in_notch(self, x, y, pad=0.0):
        s, n = self.fr.local((x, y))
        lo, hi = sorted((self.s_of(-HEAD), self.s_of(self.L + END_W)))
        return lo - pad <= s <= hi + pad and -5.0 - pad <= n <= BACK1 + pad

    def coping_lines(self):
        """The cheek coping's reference line (the nosing line; coping top 15 cm over it), as polylines of (r, z):
        level over the threshold and the landings, parallel to the nosings down each flight. Broken at the outer
        stairs' balcony landing (the balcony has its own glass)."""
        segs = []
        cur = [(-HEAD, G), (0.0, G)]
        r_s, z_s = 0.0, G
        first = True
        i = 0
        while i < len(self.steps):
            n_t = 0
            while self.steps[i]["kind"] == "tread":
                n_t += 1
                i += 1
            st = self.steps[i]
            r_l0 = r_s + n_t * TREAD
            if st["kind"] == "bottom":
                cur.append((r_l0, z_s - n_t * self.rise))
                segs.append(cur)
                break
            z_l = st["z"]
            if self.outer and first:
                cur.append((r_l0, z_s - n_t * self.rise))
                segs.append(cur)
                cur = [(st["r1"], z_l)]
            else:
                cur.append((r_l0 + TREAD, z_l))
                cur.append((st["r1"], z_l))
            first = False
            r_s, z_s = st["r1"], z_l
            i += 1
        return segs


def extrude(mb, sec, P, rs, ztop, zbot, n0, n1, rdir, ndir, bottom=False):
    """A solid in a local frame: across n0..n1, along the stations rs, between zbot and ztop at each station (lists).
    P(r, n, z) gives the world point; rdir / ndir are the world directions r and n grow in. Its ends are vertical, so
    pitched runs (stair balustrades, ramps) meet level ones without shear."""
    nd = (ndir[0], ndir[1], 0.0)
    rd = (rdir[0], rdir[1], 0.0)
    for i in range(len(rs) - 1):
        j = i + 1
        ri, rj = rs[i], rs[j]
        mb.quad(sec, [P(ri, n0, zbot[i]), P(rj, n0, zbot[j]), P(rj, n0, ztop[j]), P(ri, n0, ztop[i])], None,
                (-nd[0], -nd[1], 0.0))
        mb.quad(sec, [P(ri, n1, zbot[i]), P(rj, n1, zbot[j]), P(rj, n1, ztop[j]), P(ri, n1, ztop[i])], None, nd)
        mb.quad(sec, [P(ri, n0, ztop[i]), P(ri, n1, ztop[i]), P(rj, n1, ztop[j]), P(rj, n0, ztop[j])], None,
                (0.0, 0.0, 1.0))
        if bottom:
            mb.quad(sec, [P(ri, n0, zbot[i]), P(ri, n1, zbot[i]), P(rj, n1, zbot[j]), P(rj, n0, zbot[j])], None,
                    (0.0, 0.0, -1.0))
    for idx, sgn in ((0, -1.0), (len(rs) - 1, 1.0)):
        r = rs[idx]
        mb.quad(sec, [P(r, n0, zbot[idx]), P(r, n1, zbot[idx]), P(r, n1, ztop[idx]), P(r, n0, ztop[idx])], None,
                (sgn * rd[0], sgn * rd[1], 0.0))


def extrude_profile(mb, sec, P, rs, prof, zb, rdir, ndir):
    """A closed profile [(dn, dz)] swept along the stations rs with its base z at zb (a list): real glass and cap
    rail sections for the stair, bridge and overlook balustrades. P / rdir / ndir as in extrude."""
    n = len(prof)
    area = sum(prof[i][0] * prof[(i + 1) % n][1] - prof[(i + 1) % n][0] * prof[i][1] for i in range(n))
    if area < 0:
        prof = list(reversed(prof))
    for k in range(n):
        d0, z0 = prof[k]
        d1, z1 = prof[(k + 1) % n]
        nn, nz = z1 - z0, -(d1 - d0)
        ln = math.hypot(nn, nz) or 1.0
        want = (ndir[0] * nn / ln, ndir[1] * nn / ln, nz / ln)
        for i in range(len(rs) - 1):
            j = i + 1
            mb.quad(sec, [P(rs[i], d0, zb[i] + z0), P(rs[i], d1, zb[i] + z1),
                          P(rs[j], d1, zb[j] + z1), P(rs[j], d0, zb[j] + z0)], None, want)
    for idx, sgn in ((0, -1.0), (len(rs) - 1, 1.0)):
        want = (sgn * rdir[0], sgn * rdir[1], 0.0)
        for ia, ib, ic in _tri2d(prof):
            mb.tri(sec, [P(rs[idx], prof[k][0], zb[idx] + prof[k][1]) for k in (ia, ib, ic)], None, want)


GLASS_SECTION = [(-0.8, 0.0), (0.8, 0.0), (0.8, 102.6), (0.5, 103.0), (-0.5, 103.0), (-0.8, 102.6)]
CAP_SECTION = [(-3.0, 0.0), (3.0, 0.0), (3.0, 2.8), (2.5, 4.1), (1.4, 5.0), (-1.4, 5.0), (-2.5, 4.1), (-3.0, 2.8)]


def rail(mb, P, rs, zb, n, rdir, ndir, h=103.0):
    """Frameless glass (1.6 cm, chamfered edges) with a brushed steel cap rail (rounded top) along stations rs, the
    glass standing on zb (a list)."""
    g = [(n + d, z * h / 103.0) for d, z in GLASS_SECTION]
    extrude_profile(mb, "glass", P, rs, g, zb, rdir, ndir)
    extrude_profile(mb, "steel", P, rs, [(n + d, z) for d, z in CAP_SECTION], [z + h for z in zb], rdir, ndir)


def clip_down(seg, zmax):
    """The part of a falling polyline of (r, z) where z <= zmax."""
    out = []
    for (ra, za), (rb, zb) in zip(seg[:-1], seg[1:]):
        if za <= zmax:
            if not out:
                out.append((ra, za))
            out.append((rb, zb))
        elif zb < zmax:
            rc = ra + (rb - ra) * (za - zmax) / (za - zb)
            out += [(rc, zmax), (rb, zb)]
    return out


def glass_line(B, st, pts, n, base_off):
    """Frameless glass with a steel cap rail along a polyline of (r, z), standing on z + base_off (real mesh parts)."""
    rd = st.rdir
    yaw = math.degrees(math.atan2(rd[1], rd[0]))
    for (ra, za), (rb, zb) in zip(pts[:-1], pts[1:]):
        if abs(rb - ra) < 2.0:
            continue
        a, b = ra + 0.5, rb - 0.5
        z0, z1 = za + base_off, zb + base_off
        ds = b - a
        x, y = st.fr.pt((a + b) / 2.0, n)
        rail_ism(B, x, y, (z0 + z1) / 2.0, yaw, math.hypot(ds, z1 - z0), math.degrees(math.atan2(z1 - z0, ds)))


def build_stair(B, st):
    """One stair (see the docstring and Stair)."""
    led_n0, led_n1 = CHEEK + 2.0, BACK0 - 2.0
    # threshold at street level over a solid header; a granite nose and an LED under it
    st.box(B, "stone_solid", -HEAD, 0.0, CHEEK, BACK0, BASE, G - 3.0, key="step")
    st.box(B, "granite", -HEAD, 3.0, CHEEK, BACK0, G - 3.0, G + 1.0, key="threshold")
    st.box(B, "led", 0.0, 1.5, led_n0, led_n1, G - 5.5, G - 3.5)
    balcony = None
    for s in st.steps:
        r0, r1, z = s["r0"], s["r1"], s["z"]
        n_lo = -3.0 if s["kind"] == "bottom" else CHEEK   # butts the walkway's back edge, no shared surface
        st.box(B, "stone_solid", r0, r1, n_lo, BACK0, BASE, z - 4.0, key="step")
        if s["kind"] == "bottom":
            st.box(B, "stone_solid", r0, r1, n_lo, BACK0, z - 4.0, z + 0.5, key="tread")
            continue
        # honed tread with a 3 cm nose; the front 8 cm is the dark granite nosing strip; LED under the nose
        st.box(B, "stone_solid", r0, r1 - 5.0, CHEEK, BACK0, z - 4.0, z, key="tread")
        nx, ny, nz = st.P(r1, (CHEEK + BACK0) / 2.0, z - 4.0)
        rd = st.rdir
        B.piece("nosing", "nosing", "granite", nx, ny, nz, math.degrees(math.atan2(rd[1], rd[0])), 0.0,
                1.0, (BACK0 - CHEEK) / 100.0)
        st.box(B, "led", r1, r1 + 1.5, led_n0, led_n1, z - 6.5, z - 4.5)
        count("lit_treads")
        if s["kind"] == "landing" and st.outer and balcony is None:
            balcony = s
    # river-side cheek wall, its coping and its balustrade; the back wall's handrail: one mesh following the coping
    # line (no steps, no seams, glass with vertical ends where flights meet landings)
    mb = MeshB()
    P, rd, nd = st.P, st.rdir, st.fr.nv
    for seg in st.coping_lines():
        rs = [p[0] for p in seg]
        zl = [p[1] for p in seg]
        extrude(mb, "stone", P, rs, [z - 10.0 for z in zl], [BASE] * len(rs), -1.0, CHEEK, rd, nd)
        extrude_profile(mb, "granite", P, rs,
                        [(-3.0, 0.0), (CHEEK, 0.0), (CHEEK, 23.0), (CHEEK - 2.0, 25.0), (-1.0, 25.0), (-3.0, 23.0)],
                        [z - 10.0 for z in zl], rd, nd)
        rail(mb, P, rs, [z + 15.0 for z in zl], CHEEK / 2.0, rd, nd)
        # steel handrail 90 cm over the nosings, on brackets, where the back wall stands behind it
        hand = [(r, z) for r, z in clip_down(seg, G - 84.0) if r >= 0.0]
        if len(hand) >= 2 and hand[-1][0] - hand[0][0] > 40.0:
            hr = [p[0] for p in hand]
            hz = [p[1] for p in hand]
            extrude(mb, "steel", P, hr, [z + 92.0 for z in hz], [z + 87.0 for z in hz], BACK0 - 9.0, BACK0 - 4.0, rd, nd,
                    True)
            length = hr[-1] - hr[0]
            nb = max(1, int(length // 120.0))
            for i in range(nb + 1):
                r = hr[0] + 10.0 + (length - 20.0) * i / nb
                k = max(j for j in range(len(hr)) if hr[j] <= r + 1e-6)
                k = min(k, len(hr) - 2)
                z = hz[k] + (hz[k + 1] - hz[k]) * (r - hr[k]) / max(hr[k + 1] - hr[k], 1e-6)
                st.box(B, "steel", r - 1.5, r + 1.5, BACK0 - 4.0, BACK0, z + 83.0, z + 87.0, key="bracket")
    if balcony is not None:
        # the viewpoint: the first landing runs out over the walkway as a glass balcony on a stone corbel
        r0, r1, z = balcony["r0"], balcony["r1"], balcony["z"]
        st.box(B, "stone", r0, r1, -1.0, CHEEK, BASE, z - 4.0, key="cheek")
        st.box(B, "stone_solid", r0, r1, -BALC, CHEEK, z - 4.0, z, key="tread")
        st.box(B, "stone", r0 + 10.0, r1 - 10.0, -BALC, -1.0, z - 34.0, z - 4.0, key="corbel")
        st.box(B, "led", r0 + 20.0, r1 - 20.0, -BALC + 14.0, -BALC + 18.0, z - 35.5, z - 34.0)
        glass_line(B, st, [(r0 + 2.0, z), (r1 - 2.0, z)], -BALC + 2.0, 0.0)
        for rr in (r0 + 1.0, r1 - 1.0):
            st.cross(B, "glass", rr, -BALC + 2.0, CHEEK / 2.0 + 1.0, z, z + 103.0)
            st.cross(B, "steel", rr, -BALC + 5.0, CHEEK / 2.0 + 1.0, z + 103.0, z + 108.0, 6.0, key="cap")
        count("balconies")
    mesh_actor(f"stair_{st.name}_cheek", mb, "/Stairs")
    # back retaining wall, bottom end wall, their copings and glass
    st.box(B, "stone", -HEAD, st.L, BACK0, BACK1, BASE, G + 3.0, key="backwall")
    st.box(B, "granite", -HEAD, st.L + END_W, BACK0, BACK1, G + 3.0, COPING_TOP, key="coping")
    st.box(B, "stone", st.L, st.L + END_W, 0.0, BACK1, BASE, G + 3.0, key="endwall")
    st.box(B, "granite", st.L - 4.0, st.L + END_W, -4.0, BACK0, G + 3.0, COPING_TOP, key="coping")
    n_back = (BACK0 + BACK1) / 2.0
    glass_line(B, st, [(0.0, COPING_TOP), (st.L + END_W, COPING_TOP)], n_back, 0.0)
    # bottom end: glass over the drop to the bottom landing, then along the balustrade line to the terraced wall's
    r_end = st.L + 2.0
    st.cross(B, "glass", r_end, CHEEK / 2.0 + 1.0, n_back - 3.5, COPING_TOP, COPING_TOP + 103.0)
    st.cross(B, "steel", r_end, CHEEK / 2.0 + 3.0, n_back - 3.5, COPING_TOP + 103.0, COPING_TOP + 108.0, 6.0, key="cap")
    glass_line(B, st, [(st.L + 5.0, COPING_TOP), (st.L + END_W, COPING_TOP)], RAIL_N, 0.0)
    # top end: glass across from the cheek's balustrade to the terraced wall's, over the drop beside the threshold
    r_top = -HEAD + 1.5
    st.cross(B, "glass", r_top, CHEEK / 2.0 + 1.0, RAIL_N, G + 15.0, G + 118.0)
    st.cross(B, "steel", r_top, CHEEK / 2.0 + 3.0, RAIL_N, G + 118.0, G + 123.0, 6.0, key="cap")
    count("stairs")


def notch_buried(st):
    """How far the ground still stands over the stair's treads (the bank isn't open there), or None."""
    worst = None
    for f in (0.15, 0.4, 0.65, 0.9):
        r = st.L * f
        z_tread = G - (G - WALK_TOP) * f
        x, y = st.fr.pt(st.s_of(r), (CHEEK + BACK0) / 2.0)
        z = land_z(x, y, G + 300.0, WALK_TOP - 100.0)
        if z is not None and z > z_tread + 30.0:
            worst = max(worst or -1e9, z - z_tread)
    return worst


# ------------------------------------------------------------------ footbridges
class Bridge:
    def __init__(self, th):
        self.th = th
        self.name = f"b{int(round(th)):03d}"
        a = rp(th, -(W_OFF + COP_BACK))
        b = rp(th, W_OFF + COP_BACK)
        self.c = ((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0)
        self.ax = unit2((b[0] - a[0], b[1] - a[1]))
        self.half = math.hypot(b[0] - a[0], b[1] - a[1]) / 2.0
        self.fr = Fr(self.c, self.ax, (-self.ax[1], self.ax[0]))
        self.ok = False

    def top(self, u):
        return BR_END_TOP + BR_CAMBER * (1.0 - (u / self.half) ** 2)

    def lateral(self, x, y):
        return self.fr.local((x, y))[1]

    def box(self):
        return self.fr.aabb(-self.half, self.half, -BR_W / 2.0, BR_W / 2.0, RIVER_Z, BR_END_TOP + BR_CAMBER + 130.0)


def build_bridge(br):
    """One footbridge as a single mesh: cambered deck, edge beams, glass balustrades, two slim arches, LED lines."""
    fr = br.fr
    hw = BR_W / 2.0
    P = lambda u, n, z: (*fr.pt(u, n), z)  # noqa: E731
    rd, nd = fr.t, fr.nv
    mb = MeshB()
    us = [-br.half + 2.0 * br.half * i / 32 for i in range(33)]
    t = [br.top(u) for u in us]
    extrude(mb, "white", P, us, [z - 3.0 for z in t], [z - BR_THICK for z in t], -hw + 20.0, hw - 20.0, rd, nd, True)
    extrude(mb, "granite", P, us, t, [z - 3.0 for z in t], -hw + 20.0, -hw + 38.0, rd, nd)
    extrude(mb, "granite", P, us, t, [z - 3.0 for z in t], hw - 38.0, hw - 20.0, rd, nd)
    extrude(mb, "paving", P, us, t, [z - 3.0 for z in t], -hw + 38.0, hw - 38.0, rd, nd)
    for side in (-1.0, 1.0):
        n0, n1 = (hw - 20.0, hw) if side > 0 else (-hw, -hw + 20.0)
        extrude(mb, "white", P, us, [z + 8.0 for z in t], [z - BR_THICK for z in t], n0, n1, rd, nd, True)
        nl = side * (hw - 10.0)
        extrude(mb, "black", P, us, [z + 16.0 for z in t], [z + 8.0 for z in t], nl - 3.5, nl + 3.5, rd, nd)
        rail(mb, P, us, [z + 16.0 for z in t], nl, rd, nd)
        ls = side * (hw - 45.0)
        ul = [u for u in us if abs(u) <= br.half - COP_BACK - 10.0]       # LED stops short of the walls under the ends
        tl = [br.top(u) for u in ul]
        extrude(mb, "led", P, ul, [z - BR_THICK for z in tl], [z - BR_THICK - 1.5 for z in tl], ls - 2.0, ls + 2.0, rd,
                nd, True)
    # two slim arches springing from the channel walls just over the water, crown 1 cm under the deck
    w = rp(br.th, HALF_CH)
    e = math.hypot(w[0] - br.c[0], w[1] - br.c[1])
    z_s = RIVER_Z + 45.0
    z_c = br.top(0.0) - BR_THICK - 1.0
    ua = [-e + 2.0 * e * i / 28 for i in range(29)]
    za = [z_s + (z_c - z_s) * (1.0 - (u / e) ** 2) for u in ua]
    for side in (-1.0, 1.0):
        nc = side * (hw - 25.0)
        extrude(mb, "white", P, ua, za, [z - 40.0 for z in za], nc - 15.0, nc + 15.0, rd, nd, True)
        extrude(mb, "led", P, ua, [z - 40.0 for z in za], [z - 41.5 for z in za], nc - 3.0, nc + 3.0, rd, nd, True)
    mesh_actor(f"bridge_{br.name}", mb, "/Bridges")
    count("footbridges")


def bridge_cut(br, outer, side):
    """(theta on the bank's wall line, plane) where the wall under this bridge's deck stops: 2 cm outside the deck."""
    sgn = 1.0 if outer else -1.0
    lat = side * (BR_W / 2.0 + 2.0)
    fn = lambda x, y, b=br, la=lat: b.lateral(x, y) - la  # noqa: E731
    return plane_theta(fn, sgn * (W_OFF + TER_T2 / 2.0), br.th, 6.0), fn


# ------------------------------------------------------------------ the terraced walls
def terrace_chunk(mb, ths, sgn, in_span, e0, e1):
    """One stretch of terraced wall: plinth, lower step, LED, its coping, the planted bed, the upper wall, top coping.
    in_span: under a footbridge deck (the upper wall stops 1 cm under the deck; no coping, no glass)."""
    W = sgn * W_OFF

    def o(d):
        return W + sgn * d

    rp_ = lambda sec, a, b, z0, z1: ring_prism(mb, sec, ths, o(a), o(b), z0, z1, e0, e1)  # noqa: E731
    rp_prof = lambda sec, pf: ring_profile(mb, sec, ths, pf, o, sgn, e0, e1)  # noqa: E731
    rp_("granite", WALK_BACK, TER_BED0, BASE, WALK_TOP + 35.0)
    rp_("stone", TER_FACE, TER_BED0, WALK_TOP + 35.0, T1)
    rp_prof("granite", LSTEP_SECTION)
    rp_("led", TER_FACE - 2.5, TER_FACE - 0.5, T1 - 2.0, T1 - 0.5)
    rp_("soil", TER_BED0, 0.0, BASE, T1 - 8.0)
    rp_("granite", TER_BED0, 0.0, T1 - 8.0, T1 - 6.0)          # dark gravel mulch over the soil
    if in_span:
        rp_("stone", 0.0, TER_T2, BASE, BR_END_TOP - BR_THICK - 1.0)
    else:
        rp_("stone", 0.0, TER_T2, BASE, COPING_TOP - 12.0)
        rp_prof("granite", COPE_SECTION)


LEAF_MESH = ("/Game/Bay/ParkDetail/SM_ParkX_LeafA", "/Game/Bay/ParkDetail/SM_ParkX_LeafB")


def plant_bed(B, ths, sgn, rng):
    """Layered planting in the lower step's bed: three staggered rows of shrubs and ground cover, white flowers,
    trailing green over the lip. Dense enough to read as a planted bed, not a row of dots."""
    leaves = [k for k in ("leaf_a", "leaf_c") if MATS.get(k) is not None]
    if not leaves:
        return 0
    W = sgn * W_OFF
    n = 0
    top = T1 - 6.0
    t0, t1 = ths[0], ths[-1]
    length = math.radians(t1 - t0) * (LA + LB) / 2.0
    k = max(1, int(length // 30.0))
    for i in range(k):
        th = t0 + (t1 - t0) * (i + rng.uniform(0.2, 0.8)) / k
        for row, d in ((0, TER_BED0 + 13.0), (1, -9.0), (2, -30.0)):
            if row and rng.random() < 0.12:
                continue
            x, y = rp(th, W + sgn * (d + rng.uniform(-3.5, 3.5)))
            s = rng.uniform(0.4, 0.55) if row == 0 else rng.uniform(0.5, 0.78) if row == 1 else rng.uniform(0.55, 0.72)
            mat = leaves[0] if (rng.random() < 0.78 or len(leaves) == 1) else leaves[1]
            if rng.random() < (0.05 if row == 2 else 0.1) and MATS.get("leaf_w") is not None:
                mat = "leaf_w"
            B.add("leaf", LEAF_MESH[rng.random() < 0.5], mat,
                  xform(x, y, top + 50.0 * s * 0.5, rng.uniform(0, 360), rng.uniform(-8, 8),
                        s, s * rng.uniform(0.9, 1.1), s * rng.uniform(0.75, 0.95)))
            n += 1
        if rng.random() < 0.7:      # trailing green hanging over the lip of the lower step
            x, y = rp(th, W + sgn * (TER_FACE - 12.0))
            B.add("leaf_trail", LEAF_MESH[1], leaves[0], xform(x, y, T1 - 30.0, rng.uniform(0, 360), 0.0,
                                                               0.3, 0.3, rng.uniform(0.55, 0.7)))
            n += 1
    return n


def wall_rail(B, ths, sgn):
    """Glass balustrade (real meshes: shoe, chamfered panel, rounded cap) on the top coping, panels along chords of
    at most 1.6 m."""
    off = sgn * (W_OFF + RAIL_N)
    zb = COPING_TOP
    n = 0
    for i in range(len(ths) - 1):
        a, b = rp(ths[i], off), rp(ths[i + 1], off)
        mid = ((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0)
        ln = math.hypot(b[0] - a[0], b[1] - a[1])
        if ln < 5.0:
            continue
        yaw = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        n += rail_ism(B, mid[0], mid[1], zb, yaw, ln)
    return n


# ------------------------------------------------------------------ the falls and the inlet
PLUNGE_X = (INLET_X0 - IW, INLET_X1 + IW)          # 7440 .. 9160: the walkway deck spans the pool between these


def theta_at_x(x, off=W_OFF):
    """Angle near 90 degrees (the falls) where the outer ring at this offset passes this x."""
    c = max(-1.0, min(1.0, (x - CENTRE[0]) / (LA + off)))
    return math.degrees(math.acos(c))


def plunge_deck(mb, ths, e0, e1):
    """The outer walkway across the plunge pool: a slim white deck, paving, edge beams, (glass and LED by caller)."""
    rp_ = lambda sec, a, b, z0, z1: ring_prism(mb, sec, ths, a, b, z0, z1, e0, e1, bottom=True)  # noqa: E731
    rp_("white", HALF_CH + 30.0, W_OFF - 16.0, WALK_TOP - 40.0, WALK_TOP - 3.0)
    rp_("paving", HALF_CH + 30.0, W_OFF - 16.0, WALK_TOP - 3.0, WALK_TOP)
    rp_("white", HALF_CH, HALF_CH + 30.0, WALK_TOP - 40.0, WALK_TOP + 4.0)
    rp_("white", W_OFF - 16.0, W_OFF, WALK_TOP - 40.0, WALK_TOP + 4.0)
    rp_("led", HALF_CH + 50.0, HALF_CH + 54.0, WALK_TOP - 41.5, WALK_TOP - 40.0)
    rp_("led", W_OFF - 40.0, W_OFF - 36.0, WALK_TOP - 41.5, WALK_TOP - 40.0)


def ring_glass(B, t0, t1, off, zb):
    """Glass balustrade with a shoe and steel cap on chords of the ring at this offset, standing on zb."""
    ths = samples(t0, t1, LA + off, 150.0)
    for i in range(len(ths) - 1):
        a, b = rp(ths[i], off), rp(ths[i + 1], off)
        mid = ((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0)
        ln = math.hypot(b[0] - a[0], b[1] - a[1])
        yaw = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        rail_ism(B, mid[0], mid[1], zb, yaw, ln)


def plunge_walls(B, clear):
    """The plunge pool's side walls, from the wall line north to the falls lip, up to the street, glass on top."""
    for xa, xb in ((PLUNGE_X[0], INLET_X0), (INLET_X1, PLUNGE_X[1])):
        ya = max(rp(theta_at_x(xa), W_OFF)[1], rp(theta_at_x(xb), W_OFF)[1]) + 0.5
        yb = DP.FALLS_Y
        if yb - ya < 20.0:
            continue
        wb = (xa, xb, ya, yb, FLOOR_Z - 30.0, COPING_TOP + 110.0)
        if not clear.is_clear(*wb, margin=0.0, what=f"plunge pool wall x {xa:.0f}"):
            continue
        xm, ym = (xa + xb) / 2.0, (ya + yb) / 2.0
        B.box("stone", xm, ym, (FLOOR_Z - 30.0 + G + 3.0) / 2.0, xb - xa, yb - ya, G + 3.0 - FLOOR_Z + 30.0, key="wall")
        B.box("granite", xm, ym, (G + 3.0 + COPING_TOP) / 2.0, xb - xa, yb - ya, COPING_TOP - G - 3.0, key="coping")
        rail_ism(B, xm, ym, COPING_TOP, 90.0, yb - ya)
        clear.claim(*wb)
        count("plunge_walls")


def inlet_walls(B, clear):
    """Both side walls of the inlet from the falls lip north to the bay's bank (skipped where something stands)."""
    built = 0
    blocked = []
    segs = []
    for a, b, low in ((DP.FALLS_Y, ROAD_Y[0], False), (ROAD_Y[0], ROAD_Y[1], True), (ROAD_Y[1], -9000.0, False)):
        ys = stations(a, b, 250.0)
        segs += [(y0, y1, low) for y0, y1 in zip(ys[:-1], ys[1:])]
    for y, y1, under_road in segs:
        top = UNDER_ROAD_TOP if under_road else PARAPET_TOP
        for xa, xb, water_side in ((INLET_X0 - IW, INLET_X0, 1.0), (INLET_X1, INLET_X1 + IW, -1.0)):
            box = (xa, xb, y, y1, FLOOR_Z - 30.0, top)
            if not clear.is_clear(*box, margin=0.0, what=""):
                blocked.append(f"x {xa:.0f} y {y:.0f}")
                continue
            xm, ym = (xa + xb) / 2.0, (y + y1) / 2.0
            B.box("stone", xm, ym, (FLOOR_Z - 30.0 + top - 20.0) / 2.0, xb - xa, y1 - y, top - 20.0 - FLOOR_Z + 30.0,
                  key="inlet_wall")
            B.piece("inlet_coping", "coping", "pale", xm + water_side * 2.0, ym, top - 20.0, 90.0, 0.0,
                    (y1 - y) / 100.0, 1.0)
            built += 1
    count("inlet_wall_segments", built)
    if blocked:
        log(f"inlet walls: {len(blocked)} segments blocked (the bay bank or the falls stand there): "
            + ", ".join(blocked[:16]))


def overlook(B, clear):
    """The wide overlook bridge over the inlet just north of the falls, steps up from the street at both ends."""
    run = (OV_RISERS - 1) * OV_TREAD
    xw0, xe1 = OV_X[0] - run, OV_X[1] + run
    y0, y1 = OV_Y - OV_HALF, OV_Y + OV_HALF
    bx0, bx1, by0 = (OV_X[0] + OV_X[1]) / 2.0 - 400.0, (OV_X[0] + OV_X[1]) / 2.0 + 400.0, y0 - 150.0
    box = (xw0, xe1, by0, y1, G - 20.0, OV_TOP + 125.0)
    if not clear.is_clear(*box, margin=0.0, what="overlook bridge"):
        return False
    rise = (OV_TOP - G) / OV_RISERS
    deck_bot = OV_TOP - OV_THICK
    xm = (OV_X[0] + OV_X[1]) / 2.0
    BE = 20.0      # white edge beams round the deck
    # main deck between its edge beams, and the viewing bay out over the water toward the falls (south)
    B.box("white", xm, OV_Y, (deck_bot + OV_TOP - 3.0) / 2.0, OV_X[1] - OV_X[0], y1 - y0 - 2 * BE, OV_THICK - 3.0,
          key="deck")
    B.box("paving", xm, OV_Y, OV_TOP - 1.5, OV_X[1] - OV_X[0], y1 - y0 - 2 * BE, 3.0, key="deck_paving")
    bay_y0, bay_y1 = by0 + BE, y0 + BE
    B.box("white", xm, (bay_y0 + y0) / 2.0, (deck_bot + OV_TOP - 3.0) / 2.0, bx1 - bx0 - 2 * BE, y0 - bay_y0,
          OV_THICK - 3.0, key="deck")
    B.box("paving", xm, (bay_y0 + bay_y1) / 2.0, OV_TOP - 1.5, bx1 - bx0 - 2 * BE, bay_y1 - bay_y0, 3.0,
          key="deck_paving")
    B.box("white", xm, y0 + BE / 2.0, (deck_bot + OV_TOP - 3.0) / 2.0, bx1 - bx0 - 2 * BE, BE, OV_THICK - 3.0, key="deck")
    # edge beams with glass and a steel cap: (x0, x1, y0, y1) of each beam
    beams = [(OV_X[0], OV_X[1], y1 - BE, y1), (OV_X[0], bx0, y0, y0 + BE), (bx1, OV_X[1], y0, y0 + BE),
             (bx0, bx1, by0, by0 + BE), (bx0, bx0 + BE, by0 + BE, y0 + BE), (bx1 - BE, bx1, by0 + BE, y0 + BE)]
    for a0, a1, c0, c1 in beams:
        cx, cy, lx, ly = (a0 + a1) / 2.0, (c0 + c1) / 2.0, a1 - a0, c1 - c0
        B.box("white", cx, cy, (deck_bot + OV_TOP + 4.0) / 2.0, lx, ly, OV_TOP + 4.0 - deck_bot, key="edge_beam")
        along_x = lx >= ly
        rail_ism(B, cx, cy, OV_TOP + 4.0, 0.0 if along_x else 90.0, lx if along_x else ly)
    # LED lines under the deck edges, over the water only
    for yy in (y1 - BE - 6.0, y0 + BE + 6.0):
        B.box("led", (INLET_X0 + INLET_X1) / 2.0, yy, deck_bot - 0.75, INLET_X1 - INLET_X0 - 40.0, 4.0, 1.5)
    B.box("led", xm, by0 + BE + 6.0, deck_bot - 0.75, bx1 - bx0 - 2 * BE - 20.0, 4.0, 1.5)
    # steps at both ends between stone cheek walls: solid limestone, granite nosing strips, LED under each nose
    sy0, sy1 = y0 + BE, y1 - BE
    gm = MeshB()
    for side in (-1.0, 1.0):
        x_deck = OV_X[0] if side < 0 else OV_X[1]
        for k in range(1, OV_RISERS):
            z = G + k * rise
            x_out = x_deck + side * (OV_RISERS - k) * OV_TREAD     # the step's outer (lower) edge: its nose
            x_in = x_out - side * OV_TREAD
            lo, hi = min(x_out, x_in), max(x_out, x_in)
            nose_lo, nose_hi = (x_out - 8.0, x_out) if side > 0 else (x_out, x_out + 8.0)
            st_lo, st_hi = (lo, nose_lo) if side > 0 else (nose_hi, hi)
            B.box("stone_solid", (lo + hi) / 2.0, OV_Y, (G - 20.0 + z - 4.0) / 2.0, hi - lo, sy1 - sy0, z - 4.0 - G + 20.0,
                  key="ov_step")
            B.box("stone_solid", (st_lo + st_hi) / 2.0, OV_Y, z - 2.0, st_hi - st_lo, sy1 - sy0, 4.0, key="ov_tread")
            B.box("granite", (nose_lo + nose_hi) / 2.0, OV_Y, z - 2.0, 8.0, sy1 - sy0, 4.0, key="nosing")
            B.box("led", x_out + side * 0.75, OV_Y, z - 6.5, 1.5, sy1 - sy0 - 20.0, 2.0)
            for cy0, cy1 in ((y0, sy0), (sy1, y1)):
                B.box("stone", (lo + hi) / 2.0, (cy0 + cy1) / 2.0, (G - 20.0 + z + 12.0) / 2.0, hi - lo, cy1 - cy0,
                      z + 32.0 - G, key="ov_cheek")
        # glass along both sides of the flight, its bottom 14 cm over the nosing line (a mesh: vertical ends)
        fr = Fr((x_deck, OV_Y), (side, 0.0), (0.0, 1.0))
        for n in (-(OV_HALF - BE / 2.0), OV_HALF - BE / 2.0):
            rail(gm, lambda s_, n_, z_, f=fr: (*f.pt(s_, n_), z_), [0.5, run], [OV_TOP + 4.0, G + rise + 14.0], n,
                 fr.t, fr.nv)
    mesh_actor("overlook_glass", gm, "/Inlet")
    clear.claim(*box)
    count("overlook_bridge")
    return True


def road_profile(x):
    xa, xb = INLET_X0 - IW - 4.0, INLET_X1 + IW + 4.0
    lift = ROAD_END - ROAD_Z - 0.8
    if x <= xa:
        f = max(0.0, min(1.0, (x - ROAD_X[0]) / (xa - ROAD_X[0])))
        return ROAD_Z + 0.8 + lift * (1.0 - math.cos(math.pi * f)) / 2.0
    if x >= xb:
        f = max(0.0, min(1.0, (ROAD_X[1] - x) / (ROAD_X[1] - xb)))
        return ROAD_Z + 0.8 + lift * (1.0 - math.cos(math.pi * f)) / 2.0
    c = (xa + xb) / 2.0
    h = (xb - xa) / 2.0
    return ROAD_END + ROAD_CAMBER * (1.0 - ((x - c) / h) ** 2)


def stations(a, b, step):
    n = max(1, int(math.ceil((b - a) / step - 1e-9)))
    return [a + (b - a) * i / n for i in range(n + 1)]


def road_bridge(clear):
    """road_bay_drive over the inlet: approach ramps laid on the road, the span over the water, lanes and kerbs.
    One mesh: every strip follows the road's profile with vertical ends, so ramp and span meet without shear."""
    ya, yb = ROAD_Y
    box = (ROAD_X[0], ROAD_X[1], ya, yb, ROAD_Z + 1.0, ROAD_END + ROAD_CAMBER + 130.0)
    why = clear.blocked_by(*box, margin=0.0)
    if why is not None:
        log(f"road bridge skipped: {why} stands on road_bay_drive where the ramps go (it needs the whole length)")
        return False
    xa, xb = INLET_X0 - IW - 4.0, INLET_X1 + IW + 4.0
    gx0, gx1 = xa - 250.0, xb + 250.0                  # the parapets run 2.5 m past the span each way
    yc = (ya + yb) / 2.0
    fr = Fr((0.0, yc), (1.0, 0.0), (0.0, 1.0))
    P = lambda x, n, z: (*fr.pt(x, n), z)  # noqa: E731
    rd, nd = fr.t, fr.nv
    EDGE, SW, KB = 20.0, 155.0, 20.0                   # white edge strip, paved sidewalk, granite kerb; carriageway between
    n_c0, n_c1 = ya + EDGE + SW + KB - yc, yb - EDGE - SW - KB - yc

    def lift(x):                                       # kerb height eases in over the last 2 m at each end
        return 15.0 * max(0.0, min(1.0, (x - ROAD_X[0]) / 200.0, (ROAD_X[1] - x) / 200.0))

    mb = MeshB()
    pieces = [(ROAD_X[0], gx0, False, False), (gx0, xa, False, True), (xa, xb, True, True), (xb, gx1, False, True),
              (gx1, ROAD_X[1], False, False)]
    for x0, x1, over, parapet in pieces:
        xs = stations(x0, x1, 150.0 if over else 100.0)
        t = [road_profile(x) for x in xs]
        k = [lift(x) for x in xs]
        bot = [z - 8.0 for z in t] if over else [ROAD_Z - 22.0] * len(xs)
        if over:      # 8 cm surfacing on a 21.5 cm white slab; the slab's underside clears the inlet copings
            extrude(mb, "white", P, xs, [z - 8.0 for z in t], [z - 29.5 for z in t], ya + EDGE - yc, yb - EDGE - yc,
                    rd, nd, True)
        extrude(mb, "asphalt", P, xs, t, bot, n_c0, n_c1, rd, nd)
        for side in (-1.0, 1.0):
            if side < 0:
                kn, sn, en = (n_c0 - KB, n_c0), (n_c0 - KB - SW, n_c0 - KB), (ya - yc, ya + EDGE - yc)
            else:
                kn, sn, en = (n_c1, n_c1 + KB), (n_c1 + KB, n_c1 + KB + SW), (yb - EDGE - yc, yb - yc)
            extrude(mb, "kerb", P, xs, [z + h + 0.8 for z, h in zip(t, k)], bot, kn[0], kn[1], rd, nd)
            extrude(mb, "pavers", P, xs, [z + h for z, h in zip(t, k)], bot, sn[0], sn[1], rd, nd)
            e_bot = [z - 29.5 for z in t] if over else bot
            if parapet:
                top = [z + h + 25.0 for z, h in zip(t, k)]
                extrude(mb, "white", P, xs, top, e_bot, en[0], en[1], rd, nd, over)
                rail(mb, P, xs, top, (en[0] + en[1]) / 2.0, rd, nd)
            else:
                extrude(mb, "white", P, xs, [z + h for z, h in zip(t, k)], e_bot, en[0], en[1], rd, nd)
        # markings 0.6 cm proud: double yellow centre, solid white edge lines
        for nl, sec in ((-10.0, "paint_y"), (10.0, "paint_y"), (n_c0 + 25.0, "paint_w"), (n_c1 - 25.0, "paint_w")):
            extrude(mb, sec, P, xs, [z + 0.6 for z in t], t, nl - 5.0, nl + 5.0, rd, nd)
    # dashed white lane lines: 3 m dashes every 9 m
    d = ROAD_X[0] + 150.0
    while d < ROAD_X[1] - 150.0:
        xs = stations(d, min(d + 300.0, ROAD_X[1] - 150.0), 100.0)
        t = [road_profile(x) for x in xs]
        for nl in ((n_c0 - 10.0) / 2.0, (n_c1 + 10.0) / 2.0):
            extrude(mb, "paint_w", P, xs, [z + 0.6 for z in t], t, nl - 5.0, nl + 5.0, rd, nd)
        d += 900.0
    # LED lines under the deck's edges, over the water only
    xs = stations(INLET_X0 + 10.0, INLET_X1 - 10.0, 150.0)
    t = [road_profile(x) for x in xs]
    for ln in (ya + EDGE + 10.0 - yc, yb - EDGE - 10.0 - yc):
        extrude(mb, "led", P, xs, [z - 29.5 for z in t], [z - 31.0 for z in t], ln - 2.0, ln + 2.0, rd, nd, True)
    mesh_actor("road_bridge", mb, "/Inlet")
    clear.claim(*box)
    count("road_bridge")
    return True


# ------------------------------------------------------------------ island edge paving
def island_paving(clear_rw, arcs, stairs):
    """Limestone paving (3 cm slab, clearance-checked) on the island's street-level edge in its gaps, cell by cell on
    the traced ground."""
    o_in, o_out = -(W_OFF + COP_BACK), DP.RING["island_ring"]
    cells = 0
    holes = 0
    blocked = 0
    up = (0.0, 0.0, 1.0)
    for gi, arc in enumerate(arcs):
        mb = MeshB()
        ths = samples(arc[0], arc[1], LA + o_in, 60.0)
        radial = [o_in + (o_out - o_in) * j / 25.0 for j in range(26)]
        for i in range(len(ths) - 1):
            for j in range(len(radial) - 1):
                corners = [rp(ths[i], radial[j]), rp(ths[i], radial[j + 1]), rp(ths[i + 1], radial[j + 1]),
                           rp(ths[i + 1], radial[j])]
                if any(st.ok and not st.outer and st.in_notch(cx, cy, 2.0) for st in stairs for cx, cy in corners):
                    continue
                mx = sum(c[0] for c in corners) / 4.0
                my = sum(c[1] for c in corners) / 4.0
                z = land_z(mx, my, G + 150.0, G - 250.0)
                if z is None or z < G - 60.0 or z > G + 60.0:
                    holes += 1
                    continue
                zt = z + 3.0
                cb = (min(c[0] for c in corners), max(c[0] for c in corners), min(c[1] for c in corners),
                      max(c[1] for c in corners), z + 0.5, zt)
                if not clear_rw.is_clear(*cb, margin=0.0, what=f"island edge cell {gi:02d}"):
                    blocked += 1
                    continue
                mb.quad("paving", [(c[0], c[1], zt) for c in corners], [up] * 4, up)
                for k in range(4):
                    c0, c1 = corners[k], corners[(k + 1) % 4]
                    ex, ey = (c0[0] + c1[0]) / 2.0 - mx, (c0[1] + c1[1]) / 2.0 - my
                    ln = math.hypot(ex, ey) or 1.0
                    mb.quad("paving", [(c0[0], c0[1], zt), (c1[0], c1[1], zt), (c1[0], c1[1], zt - 2.5),
                                       (c0[0], c0[1], zt - 2.5)], None, (ex / ln, ey / ln, 0.0))
                cells += 1
        mesh_actor(f"island_edge_{gi:02d}", mb, "/Island")
    count("island_edge_cells", cells)
    if holes:
        log(f"island edge paving: {holes} cells skipped (no ground near street level there)")
    if blocked:
        log(f"island edge paving: {blocked} cells skipped (not clear)")


# ------------------------------------------------------------------ run
def sample_channel(outer):
    """Channel state every half degree under the middle of the walkway: 'ok', 'low' (deeper: fill), 'high' (not
    carved), or 'plunge' (the falls' pool: a deck). Returns (thetas, states, low z's)."""
    mid_off = (1.0 if outer else -1.0) * (HALF_CH + WALK_W / 2.0)
    ths = [i * 0.5 for i in range(721)]
    plunge = (theta_at_x(PLUNGE_X[1]), theta_at_x(PLUNGE_X[0]))
    state, lowz = [], []
    for th in ths:
        if outer and in_arc(th, plunge):
            z = land_z(*rp(th, mid_off), G + 150.0, FLOOR_Z - 150.0)
            state.append("plunge" if z is not None and z < WALK_TOP - 50.0 else "high")
            lowz.append(None)
            continue
        s, z = channel_state(*rp(th, mid_off))
        state.append(s)
        lowz.append(z)
    highs = [ths[i] for i, s in enumerate(state[:720]) if s == "high"]
    if highs:
        log(f"{'outer' if outer else 'island'} walkway: channel not carved (or no ground) at {len(highs)} of 720 "
            f"samples (skipped), "
            f"e.g. {', '.join(f'{t:.1f}' for t in highs[:10])}")
    return ths, state, lowz


def build_walkways(clear_rw, outer, chan, walls_here, plots, stairs):
    """One bank's walkway and the channel wall under its water edge. The walkway runs back to the terraced wall's
    plinth, to the wall line at building plots, and to the stair's cheek wall at a stair."""
    ths, state, lowz = chan
    sgn = 1.0 if outer else -1.0
    mid_off = sgn * (HALF_CH + WALK_W / 2.0)
    plunge = (theta_at_x(PLUNGE_X[1]), theta_at_x(PLUNGE_X[0]))
    cuts = Cuts()
    split = [a for arc in plots for a in arc] + [0.0]
    if outer:
        cuts.add(plunge[0], lambda x, y: x - PLUNGE_X[1])
        cuts.add(plunge[1], lambda x, y: x - PLUNGE_X[0])
        split += list(plunge)
    spans = []
    for st in stairs:
        if st.ok and st.outer == outer:
            cuts.add(st.cut_a[0], st.cut_a[1])
            cuts.add(st.cut_b[0], st.cut_b[1])
            split += [st.cut_a[0], st.cut_b[0]]
            spans.append(st.span)
    runs, cur = [], []
    for i in range(720):
        if state[i] != "high" and state[i + 1] != "high":
            if not cur:
                cur = [ths[i]]
            cur.append(ths[i + 1])
        elif cur:
            runs.append((cur[0], cur[-1]))
            cur = []
    if cur:
        runs.append((cur[0], cur[-1]))
    e_lo, e_hi = sgn * HALF_CH, sgn * (HALF_CH + 30.0)
    b_hi = sgn * (HALF_CH + 75.0)
    PG = Batch("Walkways")
    for ri, arc in enumerate(runs):
        for ci, piece in enumerate(split_at(arc, split, 4.0)):
            mid = (piece[0] + piece[1]) / 2.0
            e0, e1 = cuts.at(piece[0]), cuts.at(piece[1])
            pt = samples(piece[0], piece[1], LA + abs(mid_off), 120.0)
            tag = f"{'o' if outer else 'i'}{ri:02d}{ci:02d}"
            if outer and in_arc(mid, plunge):
                mb = MeshB()
                plunge_deck(mb, pt, e0, e1)
                mesh_actor(f"walk_{tag}_falls", mb, "/Walkways")
                for off in (HALF_CH + 15.0, W_OFF - 8.0):
                    t0 = plane_theta(e0, off, piece[0]) if e0 else piece[0]
                    t1 = plane_theta(e1, off, piece[1]) if e1 else piece[1]
                    ring_glass(PG, t0 + 0.02, t1 - 0.02, off, WALK_TOP + 4.0)   # on the deck's edge beam
                count("walkway_falls_deck")
                continue
            if any(in_arc(mid, s) for s in spans):
                back = sgn * (W_OFF - 3.0)
            elif any(in_arc(mid, a) for a in walls_here):
                back = sgn * (W_OFF + WALK_BACK)
            else:
                back = sgn * W_OFF
            box_pts = [rp(t, o) for t in (pt[0], mid, pt[-1]) for o in (e_lo, back)]
            bx = (min(p[0] for p in box_pts), max(p[0] for p in box_pts), min(p[1] for p in box_pts),
                  max(p[1] for p in box_pts), FLOOR_Z - 30.0, KERB_TOP)
            if not clear_rw.is_clear(*bx, margin=0.0, what=f"walkway {tag}"):
                continue
            mb = MeshB()
            ring_profile(mb, "stone_solid", pt, KERB_SECTION, lambda d: sgn * (HALF_CH + d), sgn, e0, e1)
            ring_prism(mb, "granite", pt, e_hi, b_hi, SLAB_BOT, WALK_TOP, e0, e1)
            ring_prism(mb, "paving", pt, b_hi, back, SLAB_BOT, WALK_TOP, e0, e1)
            mesh_actor(f"walk_{tag}", mb, "/Walkways")
            cw = MeshB()
            ring_prism(cw, "stone", pt, e_lo, e_hi, FLOOR_Z - 30.0, WALK_TOP - 10.0, e0, e1)
            mesh_actor(f"chwall_{tag}", cw, "/Walkways")
            count("walkway_pieces")
    # fill where the carved ground is deeper than the walkway slab
    chord = math.radians(0.5) * (LA + abs(mid_off))
    for i, th in enumerate(ths[:-1]):
        if state[i] == "low" and lowz[i] is not None and state[i + 1] in ("ok", "low"):
            a, b = rp(th + 0.25, sgn * (HALF_CH + 40.0)), rp(th + 0.25, sgn * (W_OFF + WALK_BACK - 10.0))
            zb = max(lowz[i] - 10.0, FLOOR_Z - 40.0)
            xm, ym = (a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0
            yaw = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
            PG.box("stone", xm, ym, (zb + SLAB_BOT) / 2.0, math.hypot(b[0] - a[0], b[1] - a[1]), chord - 2.0,
                   SLAB_BOT - zb, yaw, key="fill")
            count("walkway_fill")
    PG.flush()


def run():
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")
    _IGN[:] = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(RW_PREFIXES)
               or "HLOD" in a.get_class().get_name()]
    log(f"traces ignore {len(_IGN)} River Walk (jobs 55-59) / HLOD actors")

    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)        # everything else in the level
    clear_rw = CC.Clearance(own_prefix="rw", log=log, allow_water=True)  # leaves the River Walk jobs out (they abut by plan)
    MATS.update(build_materials())
    build_parts()
    rng = random.Random(55)

    # ---- who owns what round the loop, and where the channel is carved
    outer_walls, outer_built, rwl_pts = wall_arcs(DP.OUTER_PLOTS, "rwl_", True)
    island_walls, island_built, _ = wall_arcs(DP.ISLAND_PLOTS, "rwi_", False)
    chan = {True: sample_channel(True), False: sample_channel(False)}

    def walk_at(outer, th):
        return chan[outer][1][int(round((th % 360.0) * 2)) % 720] != "high"

    # ---- stairs (stairs, footbridges and walls meet edge to edge by plan, so none of them claims its box: an
    # axis-aligned claim round a curved piece would block its neighbours)
    stairs = []
    B = Batch("Stairs")
    for outer, angles in ((True, DP.STAIRS_OUTER), (False, DP.STAIRS_ISLAND)):
        walls = outer_walls if outer else island_walls
        for idx, th in enumerate(angles):
            st = Stair(th, outer, idx)
            stairs.append(st)
            if not any(in_arc(st.span[0], a) and in_arc(st.span[1], a) for a in walls):
                log(f"stair {st.name}: its span {st.span[0]:.1f}-{st.span[1]:.1f} runs into a building plot; skipped")
                continue
            if not walk_at(outer, th):
                log(f"stair {st.name}: skipped, the channel is not carved at its foot")
                continue
            if not clear_rw.is_clear(*st.aabb(), margin=0.0, what=f"stair {st.name}"):
                continue
            build_stair(B, st)
            st.ok = True
            buried = notch_buried(st)
            if buried is not None:
                c = [st.fr.pt(st.s_of(r), n) for r, n in ((-HEAD, 0.0), (-HEAD, BACK1), (st.L + END_W, BACK1),
                                                         (st.L + END_W, 0.0))]
                log(f"LOWER_LANDSCAPE stair {st.name}: the ground stands up to {buried:.0f} cm over its treads; open it "
                    "(landscape, and any ground plane) inside " + " ".join(f"({x:.0f}, {y:.0f})" for x, y in c)
                    + f" down to the treads (street {G:.0f} at the top to {WALK_TOP:.0f} at the walkway)")
                count("stairs_under_ground")
    B.flush()
    log(f"stairs built: {sum(1 for s in stairs if s.ok)} of {len(stairs)}")

    # ---- footbridges
    bridges = [Bridge(th) for th in DP.BRIDGES]
    for br in bridges:
        x, y = rp(br.th, 0.0)
        z = land_z(x, y, G + 150.0, FLOOR_Z - 150.0)          # from above the street: uncarved ground is found
        if z is None or z > WALK_TOP - 50.0:
            log(f"footbridge {br.name}: skipped, the channel is not carved under it "
                f"(ground {z if z is None else round(z)})")
            continue
        if not clear_rw.is_clear(*br.box(), margin=0.0, what=f"footbridge {br.name}"):
            continue
        build_bridge(br)
        br.ok = True

    # ---- walkways and the channel wall under their water edge
    build_walkways(clear_rw, True, chan[True], outer_walls, DP.OUTER_PLOTS, stairs)
    build_walkways(clear_rw, False, chan[False], island_walls, DP.ISLAND_PLOTS, stairs)
    # ---- the terraced walls
    PB = Batch("Planting")
    RB = Batch("Railings")
    for outer, arcs in ((True, outer_walls), (False, island_walls)):
        sgn = 1.0 if outer else -1.0
        side = "outer" if outer else "island"
        cuts = Cuts()
        arcs = list(arcs)
        for st in stairs:
            if st.ok and st.outer == outer:
                arcs = subtract(arcs, st.span)
                cuts.add(st.cut_a[0], st.cut_a[1])
                cuts.add(st.cut_b[0], st.cut_b[1])
        rail_cuts = Cuts()
        if outer:
            ta, tb = theta_at_x(PLUNGE_X[1]), theta_at_x(PLUNGE_X[0])
            arcs = subtract(arcs, (ta, tb))
            cuts.add(ta, lambda x, y: x - PLUNGE_X[1])
            cuts.add(tb, lambda x, y: x - PLUNGE_X[0])
            # the balustrade runs on over the pool's side walls to meet their glass (on the walls' middle line)
            rail_cuts.add(ta, lambda x, y: x - (INLET_X1 + IW / 2.0))
            rail_cuts.add(tb, lambda x, y: x - (INLET_X0 - IW / 2.0))
        spans = []
        for br in bridges:
            if br.ok:
                (ta, fa), (tb, fb) = bridge_cut(br, outer, -1.0), bridge_cut(br, outer, 1.0)
                cuts.add(ta, fa)
                cuts.add(tb, fb)
                spans.append((min(ta, tb), max(ta, tb)))
        span_cuts = [t for s in spans for t in s]
        bounds = [b % 360.0 for p in (outer_built if outer else island_built) for b in p]

        def at_plot(t):
            return any(abs((t - b + 180.0) % 360.0 - 180.0) < 1e-6 for b in bounds)

        n_ch = 0
        for ai, arc in enumerate(arcs):
            if not (walk_at(outer, arc[0]) or walk_at(outer, (arc[0] + arc[1]) / 2.0) or walk_at(outer, arc[1])):
                log(f"{side} wall {arc[0]:.1f}-{arc[1]:.1f}: skipped, the channel is not carved there")
                continue
            n_before = n_ch
            # ends against a building plot: an end cheek, or the meeting with job 56's end pier
            main = list(arc)
            for k, dirn in ((0, 1.0), (1, -1.0)):
                a = arc[k]
                if not at_plot(a):
                    continue
                pier = outer and has_pier(a, rwl_pts)
                mb = MeshB()
                far = main[1 - k]
                th, f, fr = wall_end(mb, a, dirn, sgn, pier, far, cuts.at(far))
                lo, hi = sorted((a, th))
                pts = [rp(t, sgn * o) for t in (lo, hi) for o in (W_OFF + WALK_BACK, W_OFF + COP_BACK)]
                bx = (min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts),
                      max(p[1] for p in pts), BASE, COPING_TOP)
                tag = f"{'o' if outer else 'i'}{ai:02d}{'ab'[k]}"
                if clear_rw.is_clear(*bx, margin=0.0, what=f"{side} wall end {tag}"):
                    mesh_actor(f"wallend_{tag}", mb, "/Walls")
                    count("wall_ends_at_job56_piers" if pier else "wall_end_cheeks")
                main[k] = th
                if f is not None:
                    cuts.add(th, f)
                if fr is not None:
                    rail_cuts.add(a, fr)
            pieces = split_at(tuple(main), span_cuts, 2.0) if main[1] - main[0] > 0.05 else []
            for ci, piece in enumerate(pieces):
                pm = (piece[0] + piece[1]) / 2.0
                in_span = any(in_arc(pm, s) for s in spans)
                ths = samples(piece[0], piece[1], LA + W_OFF, 60.0)
                e0, e1 = cuts.at(piece[0]), cuts.at(piece[1])
                pts = [rp(t, sgn * o) for t in (piece[0], pm, piece[1]) for o in (W_OFF + WALK_BACK, W_OFF + COP_BACK)]
                bx = (min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts),
                      BASE, COPING_TOP)
                tag = f"{'o' if outer else 'i'}{ai:02d}{ci:02d}"
                if not clear_rw.is_clear(*bx, margin=0.0, what=f"{side} wall {tag}"):
                    continue
                mb = MeshB()
                terrace_chunk(mb, ths, sgn, in_span, e0, e1)
                mesh_actor(f"wall_{tag}", mb, "/Walls")
                n_ch += 1
                if not in_span:
                    count("planting", plant_bed(PB, ths, sgn, rng))
            # glass on the top coping, clipped to the stair / bridge / falls planes and stopping 4 cm short of them
            # (only over a wall run that was really built, so a skipped piece never leaves glass in the air)
            for r0, r1 in (subtract_all([arc], spans) if n_ch > n_before else []):
                off = sgn * (W_OFF + RAIL_N)
                f0, f1 = rail_cuts.at(r0) or cuts.at(r0), rail_cuts.at(r1) or cuts.at(r1)
                t0 = plane_theta(f0, off, r0) if f0 else r0
                t1 = plane_theta(f1, off, r1) if f1 else r1
                pad = math.degrees(4.0 / (LA + W_OFF + RAIL_N))
                if t1 - t0 > 2.0 * pad:
                    count("rail_panels", wall_rail(RB, samples(t0 + pad, t1 - pad, LA + W_OFF + RAIL_N, 160.0), sgn))
        log(f"{side} walls: {len(arcs)} runs, {n_ch} pieces: " + ", ".join(f"{a:.1f}-{b:.1f}" for a, b in arcs))
    PB.flush()
    RB.flush()

    # ---- the falls and the inlet
    B = Batch("Inlet")
    zp = land_z((INLET_X0 + INLET_X1) / 2.0, DP.FALLS_Y - 100.0, G + 100.0, FLOOR_Z - 200.0)
    if zp is None or zp > WALK_TOP - 50.0:
        log(f"plunge pool not carved (ground {zp if zp is None else round(zp)}): its side walls skipped")
    else:
        plunge_walls(B, clear)
    zc = land_z((INLET_X0 + INLET_X1) / 2.0, (DP.FALLS_Y + -9000.0) / 2.0, G + 100.0, FLOOR_Z - 200.0)
    if zc is None or zc > G - 100.0:
        log(f"inlet not carved (ground {zc if zc is None else round(zc)} at its middle): inlet walls, overlook and "
            "road bridge skipped")
    else:
        inlet_walls(B, clear)
        overlook(B, clear)
        road_bridge(clear)
    B.flush()

    # ---- the island's street-level edge in its gaps
    island_paving(clear_rw, list(island_walls), stairs)

    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(CNT.items())) or "nothing"))
    log(f"skipped {clear.skipped + clear_rw.skipped} spots that were not clear")


def subtract_all(arcs, cuts):
    for c in cuts:
        arcs = subtract(arcs, c)
    return arcs


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-2400:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
