"""bayx_south_streets: job 48 of the office swarm. A street grid on the big lot east of the River Walk, either side of
job 41's inlet, tied into job 42's Gate Avenue, with a bridge wherever a street crosses the channel. It hands its
blocks to job 49.

SWARM.md job 48, word for word:
    "The big empty lot west of the bay (`bay_ground_south`), **east of x 21000 only** since Dec 12: the River Walk
    (`district_plan.RW_SITE`) takes the west part. Job 41's inlet runs across it, so this waits until the channel is
    in. Then: a street grid on the dry land either side of the channel, carried on from the downtown grid's streets
    and tied into job 42's avenue, with a bridge (job 41's look) wherever a street crosses the channel. Write
    `unreal/Scripts/bayx_south_blocks.json`."
SWARM.md job 41 (the PC's inlet, which runs before this job), the bridge look:
    "a modern bridge (white or grey concrete, slim deck, glass or steel railings, lit) wherever a road or path crosses
    the channel; it must clear a mid-size yacht."

Where: the lot is bay_ground_south east of x 21000: x 21000..30000, y -40000..-10700 (the north limit keeps clear of the
east pad's rock apron, y -10600..-10000). The River Walk (district_plan.RW_SITE) ends at x 20000, so the lot's west
edge has a 10 m buffer. Ground: tower_city_bay's plane at z -3799.3 (measured at run time).

The inlet is not fixed in any merged plan file (district_plan.py has only the River Walk's own inlet, x 7500..9100;
job 41 lowers the landscape by hand in the editor and leaves no route file), so this script FINDS the channel at run
time:
- It traces the whole lot on a 2.5 m grid (traces start 50 m above the ground, never from the sky) and reads each
  sample as dry ground (within 15 cm of the ground plane), wet (a water surface: an actor named water, or a hit at
  the water height; no ground at all, where the plane was cut; or ground more than 15 cm below the plane: the
  channel's lowered banks and bed, right up to the bank's top edge) or high (hills, or something standing there).
- The channel is the biggest connected wet area, at least 30 x 60 m. If there is none and job 41 has not run (no
  inletx_ actors, no bay_inlet.txt next to this script), it REFUSES: one clear log line, nothing destroyed, built or
  written. If job 41 has run but routed its inlet off this lot, the grid is built with no bridges (logged), unless an
  inlet or water actor stands on the lot: then the scan missed the channel (water with no collision over the ground
  plane, which job 41 leaves in place) and it refuses. If the lot reads more than 70 % wet, or the ground is not at
  the plane's height, it refuses too. Wet patches under 100 m2 are things standing there, not the channel.

The layout (cm; +y north, toward the bay). Streets are downtown's 30 m section (city_grid.py: ROAD_HALF 1000, LANE
375; 5 m sidewalks), markings as downtown (double yellow, dashed lane lines, parking edge lines and ticks, 17-bar
zebras, stop bars on the approaching lanes; driving on the right as street_traffic.DRIVE_RIGHT, +y to the right of
+x).
    x 21000..21500     the west walk along the River Walk side (pavers, lanterns)
    Gate Avenue        north-south, x 25300..28300, centred on job 42's Gate Avenue (x 26800), from Tidewater
                       Street down to Southgate Street
    Tidewater Street   y -15800..-12800: its north block line is where job 42's Gate Avenue stub ends (y -12800),
                       so the stub comes in as the junction's north leg, kerb to kerb (10 m carriageway, kerb
                       returns from 42's kerbs at x 26300 and 27300). Downtown's row street at y -12000 can't be
                       carried this far: job 42's ramp and the bay drive's line are there.
    Lantern Street     y -25500..-22500, downtown's cross street (city_plan.CROSS_STREETS) carried on east
    Southgate Street   y -37500..-34500, downtown's south edge street carried on east
    The cross streets run from the west walk (raised flush ends with bollards, footway onto the walk) to Gate Avenue.
    East of the avenue the lot is only 17 m deep, too short for a street: that side is one strip of plots facing the
    avenue. Blocks: x 21500..25300 between the streets west of the avenue, 28300..30000 east of it (cut where the
    cross streets' centre lines meet it), a strip each side of job 42's stub along the shore, and one south of
    Southgate.
Then the channel cuts in: every street is checked along its whole width; where the channel crosses it, the street
gets a bridge if both banks have street on them and the ramps fit, else it stops short of the bank in a raised end
with bollards. A junction whose square is wet is dropped, and Gate Avenue runs straight through it; when the avenue's
ramps don't fit between two junctions, the inner junction nearest the channel is given up for the bridge (never
Tidewater's or the last one) and its cross street ends short of the avenue. Blocks are trimmed back from the channel
to keep 8 m clear, and a 6 m promenade (pavers, granite edge, lanterns) runs along every trimmed side.

The bridges (job 41's look): pale concrete, a slim deck 60 cm deep with a deeper edge beam, frameless glass railings
with a steel handrail and a warm LED line under it, street lamps on both footways, granite kerbs, the street's own
markings carried over. The deck stands 1.05 m over the water on slim three-column piers (pier caps under the deck,
spans up to 18 m); the approaches rise from the banks at 6 % (8 % at most) with eased ends, on solid fill between
concrete walls where they cross land. The ground is at -3799 and the water at -3750, so a fixed deck high enough for a
yacht (about 7 m) would need 100 m or more of ramp on each side, longer than any stretch of street here: the
middle of every bridge is a twin-leaf bascule span (shown closed; 24 m, or what narrower water leaves, 12 m at least)
between two cutwater piers, with steel leaf joints across the deck and a lit glass control cabin on one pier. Raised, it
clears any mid-size yacht. Water too narrow for that gets no bridge (logged): no fixed crossing that yachts can't pass.

What this script does (label prefix bxss_, folder Bay/South/Streets, assets only under /Game/Bay/South/Streets):
1. Reads job 42's bayx_east_blocks.json for Gate Avenue (its carriageway, where its stub ends, its asphalt height)
   and checks that job 42's stub (bxes_gate_stub) is in the level; without it, Tidewater Street's junction has no
   north leg.
2. Scans the lot and finds the channel (or refuses, as above).
3. Destroys only its own bxss_* actors from an earlier run, then rebuilds (running twice gives the same result).
4. Builds with the downtown grid's own parts (city_grid.py's meshes and materials, all on main): granite kerbs with
   their gutter, kerb returns at the block corners (a 6 m concave fillet where a junction loses two legs), concrete
   sidewalks with a granite base course, dropped kerbs, ramps and tactile paving at both ends of every zebra, drain
   grates, manholes; white and yellow paint; vehicle crossovers (one per block, job 42's #228 detail) for job 49's
   garage entries; street lamps (street_traffic.py's) every 25 m on both sides; 4.5 m lanterns on the walks and
   promenades; lot pads on the blocks; the bridges.
5. Writes bayx_south_blocks.json for job 49: blocks (with what faces each side), streets, junctions, crossings,
   bridges, driveways, promenades, the channel as found, every lamp placed, and the levels.

Heights, off the measured ground (nominal -3799.3): asphalt = job 42's Gate Avenue asphalt (ground + 0.7, -3798.6;
read from its JSON when the PC's run wrote it), kerbs and sidewalks +15 over the asphalt, lot pads 0.5 cm under the
sidewalk, paint 0.5 cm over whatever it lies on. Every solid runs 10 cm under the ground plane, so no edge floats.
The water level is measured from the scan's water hits (the plan's -3750 when it hits none) and the bridges are sized
from it. Job 41's water stands about 34 cm over these sidewalks (-3783.6), so wherever a promenade or a raised street
end meets the channel its granite edge is a quay wall 15 cm over the water (levels.quay_top in the JSON). Job 41's
banks must still rise over the water, or it shows over the open ground between the bank and the quay: that is for the
PC run of 41 to settle.

Clearance: one city_clear.Clearance(own_prefix="bxss_", allow_water=True) for the run. city_clear's bay rectangle
covers every x over 6500, the whole lot included, so its water guard can't tell this lot from the bay; the scan's
own water mask does that job here: nothing but a bridge stands on a wet sample. Every piece is checked before it is
placed; anything not clear is skipped and logged.

No save step: whoever reviews the result saves it.
Run in the live editor (the PC session only, after job 41, as SWARM.md says):
    py "Scripts/bayx_south_streets.py"
Log: bayx_south_streets.txt next to this script.
"""
import json
import math
import os
import sys
import traceback

try:
    import unreal
except ImportError:          # imported outside the editor (offline checks of the planner)
    unreal = None

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import district_plan as DP  # noqa: E402

CP = DP.CP

# ------------------------------------------------------------------ names and paths
P = "bxss_"
FOLDER = "Bay/South/Streets"
ASSETS = "/Game/Bay/South/Streets"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
JSON_PATH = os.path.join(HERE, "bayx_south_blocks.json")
EAST_JSON = os.path.join(HERE, "bayx_east_blocks.json")
INLET_LOG = os.path.join(HERE, "bay_inlet.txt")
INLET_PREFIX = "inletx_"
GATE_STUB_LABEL = "bxes_gate_stub"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
GRID_MESH = "/Game/City/Grid/Meshes/"
MESHES = {"kerb": GRID_MESH + "SM_Grid_Kerb", "kerb_arc": GRID_MESH + "SM_Grid_KerbArc",
          "corner_pad": GRID_MESH + "SM_Grid_CornerPad", "base_course": GRID_MESH + "SM_Grid_BaseCourse",
          "kerb_fillet": GRID_MESH + "SM_Grid_KerbFillet", "fillet_pad": GRID_MESH + "SM_Grid_FilletPad",
          "drop_kerb": GRID_MESH + "SM_Grid_DropKerb", "drop_ramp": GRID_MESH + "SM_Grid_DropRamp",
          "drop_tactile": GRID_MESH + "SM_Grid_DropTactile", "disc": GRID_MESH + "SM_Grid_Disc",
          "plate": GRID_MESH + "SM_Grid_Plate", "pole": "/Game/City/Traffic/SM_Traf_Pole"}
MATS = {"asph": "/Game/City/Grid/MI_Grid_Asphalt_Junction",      # no tyre tracks (those are tuned to downtown)
        "walk_h": "/Game/City/Grid/MI_Grid_WalkX", "walk_v": "/Game/City/Grid/MI_Grid_WalkY",
        "granite": "/Game/City/Grid/MI_Grid_Granite", "base": "/Game/City/Grid/MI_Grid_BaseCourse",
        "lot": "/Game/City/Grid/MI_Grid_LotPad", "white": "/Game/City/Grid/MI_Grid_PaintWhite",
        "yellow": "/Game/City/Grid/MI_Grid_PaintYellow", "iron": "/Game/City/Grid/MI_Grid_Manhole",
        "grate": "/Game/City/Grid/MI_Grid_Grate", "tactile": "/Game/City/Grid/MI_Grid_Tactile",
        "pavers": "/Game/City/StreetLife/M_Lifex_PaverField", "steel": "/Game/City/StreetLife/M_Lifex_BrushedSteel",
        "glass": "/Game/City/Furniture/M_Furn_Glass", "fallback_white": "/Game/City/Furniture/M_Furn_White",
        "pole": "/Game/City/Traffic/M_Traf_Pole", "lens": "/Game/City/Traffic/M_Traf_Lens"}

# ------------------------------------------------------------------ the lot and its ground
LOT = (21000.0, 30000.0, -40000.0, -10700.0)
GZ = -3799.3                            # tower_city_bay's ground planes (bay_ground_south)
GZ_TOL = 12.0                           # the measured ground must be this close to GZ, or nothing is built
GROUND_ASPH = 0.7                       # job 42's Gate Avenue asphalt over that ground (road_bay_drive's -3798.6)
WATER_Z = DP.WATER_Z                    # -3750 (the plan's level; run() replaces it with the level it measures)
QUAY_FREE = 15.0                        # quay copings stand this far over the water
STEP = 250.0                            # scan pitch
DRY_TOL = 15.0                          # a hit this close to the ground plane is dry ground
WATER_TOL = 6.0                         # a hit this close to the water height is a water surface
TRACE_UP = 5000.0                       # traces start 50 m over the ground
TRACE_DOWN = 3000.0
CH_MIN_CELLS = int(3000.0 * 6000.0 / (STEP * STEP))   # the channel is at least 30 x 60 m of wet samples
WET_MAX = 0.70                          # more than this of the lot wet: refuse

# ------------------------------------------------------------------ the street section (downtown's, city_grid.py)
SIDEWALK = CP.SIDEWALK                  # 500
ROAD_HALF = 1000.0                      # city_grid.ROAD_HALF: 20 m carriageway
LANE = 375.0                            # city_grid.LANE
HALF = ROAD_HALF + SIDEWALK             # 1500: a 30 m street
DRIVE_RIGHT = True                      # street_traffic.DRIVE_RIGHT: +y is to the right of +x
KERB_W = 25.0
WALK1 = 470.0                           # concrete ends here, the granite base course runs 470..500
GUT_W = 40.0
DROP_SPAN = 350.0                       # half length of a dropped-kerb module
XW0, XW1 = 250.0, 650.0                 # zebra band from the block line
STOP0, STOP1 = 750.0, 790.0             # stop bar from the block line
LINE_GAP = 900.0                        # lane lines stop this far from a junction's block line
RF = 600.0                              # concave kerb fillet radius (city_grid.RF)
RAMP_END = 300.0                        # raised street end: the carriageway rises 15 cm over 3 m (5 %)
END_FOOT = 500.0                        # the raised end's footway across the carriageway
EDGE_W = 30.0                           # granite edge where paving meets open ground
MIN_PIECE = 2000.0                      # a street piece with a raised end is at least 20 m long
JCLEAR = 1200.0                         # a bridge's ramp starts at least this far from a junction's block line

# job 42's Gate Avenue (read from bayx_east_blocks.json at run time; these are its planned numbers)
TIE_DEFAULT = {"carriageway": (26300.0, 27300.0), "end_y": -12800.0, "asph": GZ + GROUND_ASPH}

# ------------------------------------------------------------------ lamps (street_traffic.py's, from the sidewalk)
LAMP_TOP = 850.0
LAMP_REACH = 190.0
LAMP_IN = 70.0
LAMP_STEP = 2500.0
PLAMP_H = 450.0

# ------------------------------------------------------------------ vehicle crossovers (job 42's #228 detail)
XO_LEN = 800.0
XO_KERB = 2.5
XO_RAMP = 100.0

# ------------------------------------------------------------------ the bridges
DECK_T = 60.0                           # road top to soffit: 8 asphalt + 52 concrete
SOFFIT_CLEAR = 105.0                    # soffit over the water on the flat top
SOFFIT_MIN = 60.0                       # soffit over the water anywhere
GRADES = (0.06, 0.07, 0.08)
EASE = 500.0                            # vertical curve at each end of a ramp
MIN_TOP = 1000.0                        # flat top at least 10 m
PIECE = 250.0                           # bridge pieces along the deck
PIER_MAX = 1800.0
NAV = 2400.0                            # the bascule span
NAV_MIN = 1200.0                        # narrowest bascule span: 12 m clear still passes a mid-size yacht (5-6 m beam)
NAV_BANK = 200.0                        # water kept between a bascule pier and the bank
NAV_PIER = 300.0
BED_D = 300.0                           # piers run this far under the water (the bed isn't traced through it)
RAIL_H = 110.0
FASCIA_DOWN = 80.0                      # the edge beam's underside, under the road top

EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem) if unreal else None
L = []


def log(msg):
    L.append(str(msg))
    print("BXSS", msg)


# ------------------------------------------------------------------ small helpers
def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def spread(a0, a1, step=LAMP_STEP):
    """Evenly spaced positions from a0 to a1, never further apart than step."""
    if a1 - a0 < 1.0:
        return [(a0 + a1) / 2.0]
    n = int(math.ceil((a1 - a0) / step)) + 1
    return [a0 + (a1 - a0) * i / (n - 1) for i in range(n)]


def cut(a0, a1, holes):
    """Pieces of a0..a1 outside every (h0, h1)."""
    out, s = [], a0
    for h0, h1 in sorted(holes):
        if h1 <= s or h0 >= a1:
            continue
        if h0 > s:
            out.append((s, h0))
        s = max(s, h1)
    if s < a1:
        out.append((s, a1))
    return [(p, q) for p, q in out if q - p > 0.5]


def wpt(axis, s, u):
    """World plan point of along-position s and across-position u on a street running along `axis`."""
    return (s, u) if axis == "x" else (u, s)


def wrect(axis, s0, s1, u0, u1):
    s0, s1 = sorted((s0, s1))
    u0, u1 = sorted((u0, u1))
    return (s0, s1, u0, u1) if axis == "x" else (u0, u1, s0, s1)


def levels(gz, asph, water=None):
    """quay: the top of the granite quay walls on promenades and raised street ends at the channel, QUAY_FREE over
    the water when the water stands over the paving (job 41's level is over the ground plane), else flush."""
    sw = asph + 15.0
    w = WATER_Z if water is None else water
    return {"ground": gz, "bot": gz - 10.0, "asph": asph, "sw": sw, "lot": sw - 0.5, "q0": gz + 0.5,
            "water": w, "quay": max(sw, w + QUAY_FREE)}


# ------------------------------------------------------------------ instancing
class Batch:
    """Instances queued by part key; each key becomes one actor with one InstancedStaticMeshComponent (bxss_<key>)."""

    def __init__(self):
        self.q = {}

    def add(self, key, mesh, mat, t, shadow=True):
        self.q.setdefault(key, (mesh, mat, [], shadow))[2].append(t)

    def box(self, key, mat, x0, x1, y0, y1, z0, z1, shadow=True, yaw=0.0):
        x0, x1 = sorted((x0, x1))
        y0, y1 = sorted((y0, y1))
        z0, z1 = sorted((z0, z1))
        if x1 - x0 < 0.05 or y1 - y0 < 0.05 or z1 - z0 < 0.05:
            return
        self.add(key, CUBE, mat, xform((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, yaw,
                                       (x1 - x0) / 100.0, (y1 - y0) / 100.0, (z1 - z0) / 100.0), shadow)

    def cyl(self, key, mat, x, y, z0, z1, r, shadow=True):
        if z1 - z0 < 0.05:
            return
        self.add(key, CYL, mat, xform(x, y, (z0 + z1) / 2, 0.0, r / 50.0, r / 50.0, (z1 - z0) / 100.0), shadow)

    def beam(self, key, mat, p0, p1, w, h, shadow=True):
        """A cube beam from p0 to p1, w wide and h tall."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        d = math.hypot(dx, dy)
        ln = math.sqrt(d * d + dz * dz)
        yaw = math.degrees(math.atan2(dy, dx)) if d > 0.01 else 0.0
        pitch = math.degrees(math.atan2(dz, d)) if d > 0.01 else 90.0
        self.add(key, CUBE, mat, xform((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2, yaw,
                                       ln / 100.0, w / 100.0, h / 100.0, pitch=pitch), shadow)

    def wedge(self, key, mat, ax, ay, az, bx, by, bz, width, thick, shadow=True):
        """A sloped slab whose TOP face runs from (ax, ay, az) to (bx, by, bz), `width` across, `thick` deep.
        The cube's centre sits half a thickness under the top face's centre, along the rotated local -z axis
        (local up is (-sin p cos y, -sin p sin y, cos p) for an Unreal rotator with pitch p and yaw y)."""
        dx, dy, dz = bx - ax, by - ay, bz - az
        run = math.hypot(dx, dy)
        if run < 0.5 or width < 0.05 or thick < 0.05:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, run))
        th, ps = math.radians(pitch), math.radians(yaw)
        h = thick / 2.0
        cx = (ax + bx) / 2 + h * math.sin(th) * math.cos(ps)
        cy = (ay + by) / 2 + h * math.sin(th) * math.sin(ps)
        cz = (az + bz) / 2 - h * math.cos(th)
        self.add(key, CUBE, mat, xform(cx, cy, cz, yaw, math.hypot(run, dz) / 100.0, width / 100.0, thick / 100.0,
                                       pitch=pitch), shadow)

    def flush(self):
        so = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
        n = 0
        for key in sorted(self.q):
            mesh, mat, ts, shadow = self.q[key]
            a = EAS.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
            root = so.k2_gather_subobject_data_for_instance(a)[0]
            res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                                                    new_class=unreal.InstancedStaticMeshComponent,
                                                                    blueprint_context=None))
            handle = res[0] if isinstance(res, tuple) else res
            comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
            comp.set_static_mesh(unreal.load_asset(mesh) if isinstance(mesh, str) else mesh)
            comp.set_material(0, mat)
            comp.set_editor_property("cast_shadow", bool(shadow))
            a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts
            for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
                if _m is not None:
                    unreal.MaterialEditingLibrary.set_base_material_usage(
                        _m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
            comp.set_mobility(unreal.ComponentMobility.STATIC)
            comp.add_instances(list(ts), False, True)
            a.set_actor_label(P + key)
            a.set_folder_path(FOLDER)
            n += len(ts)
        log("instanced %d pieces in %d actors" % (n, len(self.q)))
        self.q = {}


# ------------------------------------------------------------------ kerb lines (city_grid.py's Line)
class Line:
    """A straight kerb line. orient 'h': the kerb runs along x, its face at y = F; 'v': along y, face at x = F.
    sgn: +1 when the kerb and sidewalk lie on the + side of F, -1 otherwise."""

    def __init__(self, orient, F, sgn):
        self.o, self.F, self.sgn = orient, F, sgn
        n = (0.0, float(sgn)) if orient == "h" else (float(sgn), 0.0)
        self.yaw = math.degrees(math.atan2(n[1], n[0]))
        ld = (-n[1], n[0])                                   # the mesh's local +y in plan
        self.fwd = (ld[0] if orient == "h" else ld[1]) > 0

    def at(self, along, inward):
        p = self.F + self.sgn * inward
        return (along, p) if self.o == "h" else (p, along)

    def rect(self, a0, a1, i0, i1):
        """Plan rectangle (x0, x1, y0, y1) from a0..a1 along the line and i0..i1 inward from the face."""
        p0, p1 = self.at(a0, i0), self.at(a1, i1)
        return (min(p0[0], p1[0]), max(p0[0], p1[0]), min(p0[1], p1[1]), max(p0[1], p1[1]))

    def run(self, B, key, mesh, mat, a, b, z, inward=0.0):
        """A straight mesh built along local y 0..100, from a to b along the line, local x = inward."""
        if b - a < 0.5:
            return 0
        x, y = self.at(a if self.fwd else b, inward)
        B.add(key, mesh, mat, xform(x, y, z, self.yaw, 1.0, (b - a) / 100.0, 1.0))
        return 1

    def put(self, B, key, mesh, mat, along, inward, z, sx=1.0, sy=1.0, sz=1.0, shadow=True):
        x, y = self.at(along, inward)
        B.add(key, mesh, mat, xform(x, y, z, self.yaw, sx, sy, sz), shadow)


def side_line(axis, c, sg):
    """The kerb line on side sg (-1: the low-coordinate side, +1: the high side) of a street centred on c."""
    return Line("h" if axis == "x" else "v", c + sg * ROAD_HALF, sg)


# ------------------------------------------------------------------ the scan: what the lot is made of
WET = ("water", "low", "void")


class Mask:
    """The lot on a STEP grid: kind per sample (dry, high, water, low, void) and the hit height."""

    def __init__(self, xs, ys, kind, z):
        self.xs, self.ys, self.kind, self.z = xs, ys, kind, z
        self.hard = {}
        for (i, j), k in kind.items():
            if k == "high":
                nb = sum(1 for di in (-1, 0, 1) for dj in (-1, 0, 1) if (di or dj)
                         and kind.get((i + di, j + dj)) == "high")
                self.hard[(i, j)] = nb >= 2           # a hill, not a lone lamp or bollard

    def despeckle(self, min_cells=16):
        """Wet patches under min_cells samples (100 m2) are not the channel: a pit, a hole, or something standing at
        the water's height. They count as obstacles (high) from here on. Returns how many samples changed."""
        seen, n = set(), 0
        for ij, k in list(self.kind.items()):
            if k not in WET or ij in seen:
                continue
            comp, stack = [], [ij]
            seen.add(ij)
            while stack:
                c = stack.pop()
                comp.append(c)
                for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    q = (c[0] + d[0], c[1] + d[1])
                    if q not in seen and self.kind.get(q) in WET:
                        seen.add(q)
                        stack.append(q)
            if len(comp) < min_cells:
                for c in comp:
                    self.kind[c] = "high"
                n += len(comp)
        self.__init__(self.xs, self.ys, self.kind, self.z)
        return n

    def wet(self, ij):
        return self.kind.get(ij) in WET

    def bad(self, ij):
        """Not ground to build on: wet, or part of a hill."""
        return self.wet(ij) or self.hard.get(ij, False)

    def ix(self, a0, a1, coords):
        return [i for i, v in enumerate(coords) if a0 - 0.01 <= v <= a1 + 0.01]

    def cells(self, x0, x1, y0, y1):
        for i in self.ix(x0, x1, self.xs):
            for j in self.ix(y0, y1, self.ys):
                yield i, j

    def band(self, axis, c, half, s0, s1):
        """Along a street band: one entry per sample position s in s0..s1: (s, status, deck, ground_min).
        status 'W' if any sample across is wet, 'H' if any is a hill, else 'D'. deck: some sample across is open
        water, no ground at all, or traced ground under the water level (an inlet whose water has no collision but
        whose lowered landscape does), so a bridge needs a deck there, not fill. ground_min: the lowest hit across."""
        out = []
        along, across = (self.xs, self.ys) if axis == "x" else (self.ys, self.xs)
        acr = self.ix(c - half, c + half, across)
        for a in self.ix(s0, s1, along):
            ks, zs, sub = [], [], False
            for b in acr:
                ij = (a, b) if axis == "x" else (b, a)
                ks.append((self.kind.get(ij, "void"), self.hard.get(ij, False)))
                if self.z.get(ij) is not None:
                    zs.append(self.z[ij])
                    sub = sub or (ks[-1][0] == "low" and self.z[ij] < WATER_Z)
            if any(k in WET for k, _ in ks):
                st = "W"
            elif any(h for _, h in ks):
                st = "H"
            else:
                st = "D"
            deck = sub or any(k in ("water", "void") for k, _ in ks)
            out.append((along[a], st, deck, min(zs) if zs else None))
        return out


def classify(z, label, cls):
    if z is None:
        return "void"
    if "water" in (label + " " + cls).lower():
        return "water"
    if z < GZ - DRY_TOL:          # the lowered bank or bed: up to Dec 12 a bank top 15..40 cm down read as a hill,
        return "low"              # which hid the wet run behind it and stopped every bridge
    if abs(z - GZ) <= DRY_TOL:
        return "dry"
    if abs(z - WATER_Z) <= WATER_TOL:
        return "water"
    return "high"


def scan_xs():
    """Sample x positions: the middle of each 2.5 m cell across the lot (never on the ground plane's edge)."""
    return [LOT[0] + STEP * (i + 0.5) for i in range(int((LOT[1] - LOT[0]) / STEP))]          # 21125 .. 29875


def scan_ys():
    return [LOT[2] + STEP * (j + 0.5) for j in range(int((LOT[3] - LOT[2]) / STEP))]          # -39875 .. -10875


def probe(world, clear, ignore, x, y):
    """(kind, z, label) of the first thing a downward trace meets at x, y: from 50 m over the ground, past HLOD
    stand-ins and the leaves of trees (city_clear's rule), landscape included (a lowered bank is landscape)."""
    import city_clear as CC
    ign = list(ignore)
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, GZ + TRACE_UP),
                                                   unreal.Vector(x, y, GZ - TRACE_DOWN),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ign,
                                                   unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return "void", None, ""
        t = h.to_tuple()
        if not t[0]:
            return "void", None, ""
        z = t[5].z
        a = t[9] if len(t) > 9 else None
        label = a.get_actor_label() if a is not None else ""
        cls = a.get_class().get_name() if a is not None else ""
        if a is not None and ("HLOD" in label or cls.startswith("WorldPartitionHLOD") or clear._obstacle_top(x, y, z)):
            ign.append(a)
            continue
        return classify(z, label, cls), z, label
    return "void", None, ""


def scan_lot(clear):
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    ignore = [a for a in EAS.get_all_level_actors() if a.get_actor_label().startswith(P)]
    xs, ys = scan_xs(), scan_ys()
    kind, zz, labels = {}, {}, {}
    for i, x in enumerate(xs):
        for j, y in enumerate(ys):
            k, z, lb = probe(world, clear, ignore, x, y)
            kind[(i, j)], zz[(i, j)] = k, z
            if k in ("water", "high") and lb:
                labels[lb] = labels.get(lb, 0) + 1
    m = Mask(xs, ys, kind, zz)
    n = m.despeckle()
    if n:
        log("scan: %d wet samples in patches under 100 m2 count as obstacles, not channel" % n)
    counts = {}
    for k in kind.values():
        counts[k] = counts.get(k, 0) + 1
    log("scan: %d x %d samples every %.1f m over x %.0f..%.0f, y %.0f..%.0f: %s" % (
        len(xs), len(ys), STEP / 100.0, xs[0], xs[-1], ys[0], ys[-1],
        ", ".join("%s %d" % kv for kv in sorted(counts.items()))))
    top = sorted(labels.items(), key=lambda kv: -kv[1])[:8]
    if top:
        log("scan: most hit by wet or high samples: %s" % ", ".join("%s (%d)" % kv for kv in top))
    return m


def water_level(m):
    """(level, samples): the water surface the scan hit (the median of its water samples), or the plan's
    DP.WATER_Z with none."""
    zs = sorted(m.z[ij] for ij, k in m.kind.items() if k == "water" and m.z.get(ij) is not None)
    return (zs[len(zs) // 2], len(zs)) if zs else (DP.WATER_Z, 0)


def ground_height(m):
    """The median of the dry samples inside the lot (they all sit within DRY_TOL of the plane)."""
    zs = sorted(m.z[ij] for ij in m.cells(*LOT) if m.kind[ij] == "dry")
    return zs[len(zs) // 2] if zs else None


def find_channel(m):
    """The biggest 4-connected wet area. Returns {cells, extent, spans} or None when it is under CH_MIN_CELLS."""
    seen, best = set(), []
    for ij, k in m.kind.items():
        if k not in WET or ij in seen:
            continue
        comp, stack = [], [ij]
        seen.add(ij)
        while stack:
            c = stack.pop()
            comp.append(c)
            for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (c[0] + d[0], c[1] + d[1])
                if n not in seen and m.kind.get(n) in WET:
                    seen.add(n)
                    stack.append(n)
        if len(comp) > len(best):
            best = comp
    if len(best) < CH_MIN_CELLS:
        return None
    xs = [m.xs[i] for i, _ in best]
    ys = [m.ys[j] for _, j in best]
    ext = (min(xs) - STEP / 2, max(xs) + STEP / 2, min(ys) - STEP / 2, max(ys) + STEP / 2)
    if ext[1] - ext[0] < 3000.0 and ext[3] - ext[2] < 3000.0:
        return None
    rows = {}
    for i, j in best:
        rows.setdefault(j, []).append(i)
    spans = []
    for j in sorted(rows):
        ii = sorted(rows[j])
        s0 = ii[0]
        for a, b in zip(ii, ii[1:] + [None]):
            if b is None or b != a + 1:
                spans.append([m.ys[j], m.xs[s0] - STEP / 2, m.xs[a] + STEP / 2])
                s0 = b
    return {"cells": len(best), "extent": ext, "spans": spans}


# ------------------------------------------------------------------ the network (pure numbers, no Unreal)
def tie_info():
    """job 42's Gate Avenue, from its bayx_east_blocks.json (planned numbers when the file is missing)."""
    t = dict(TIE_DEFAULT)
    try:
        with open(EAST_JSON, encoding="utf-8") as f:
            d = json.load(f)
        g = [s for s in d.get("streets", []) if s.get("name") == "Gate Avenue"]
        if g:
            cw = g[0]["carriageway"]
            t["carriageway"] = (float(cw[0]), float(cw[1]))
            t["end_y"] = float(min(cw[2], cw[3]))
            t["listed"] = True
        else:
            t["listed"] = False
        if d.get("gate_avenue_ground_asphalt_top") is not None:
            t["asph"] = float(d["gate_avenue_ground_asphalt_top"])
        t["source"] = "%s (%s)" % (os.path.basename(EAST_JSON), d.get("written_by", "?"))
    except (OSError, ValueError, KeyError, IndexError) as e:
        t["listed"] = False
        t["source"] = "planned numbers (%s unreadable: %s)" % (os.path.basename(EAST_JSON), e)
    return t


class Net:
    """The planned grid before the channel: rows (cross streets along x), the avenue (along y), junctions."""

    def __init__(self, tie):
        self.tie = tie                              # None, or job 42's Gate Avenue
        tc = tie["carriageway"] if tie else TIE_DEFAULT["carriageway"]
        end_y = tie["end_y"] if tie else TIE_DEFAULT["end_y"]
        self.ave_x = (tc[0] + tc[1]) / 2.0          # 26800, on job 42's Gate Avenue
        self.tie_rh = (tc[1] - tc[0]) / 2.0         # its 5 m half carriageway
        self.ave = (self.ave_x - HALF, self.ave_x + HALF)
        self.xw = LOT[0] + SIDEWALK                 # the west walk's inner edge
        self.xe = LOT[1]
        downtown = sorted(((y0 + y1) / 2.0 for (_x0, _x1, y0, y1) in CP.CROSS_STREETS
                           if (y0 + y1) / 2.0 < end_y - 2 * HALF - 3000.0), reverse=True)
        names = ["Lantern Street", "Southgate Street", "Harrow Street", "Lowmark Street"]
        self.rows = [("Tidewater Street", end_y - HALF)] + [(names[k], y) for k, y in enumerate(downtown)
                                                             if y - HALF > LOT[2] + 1000.0]
        self.end_y = end_y

    def links(self, dry):
        """Every stretch of street between two nodes: dict(name, axis, c, s0, s1, e0, e1). Ends: ('J', k) a
        junction, ('edge', 'w') the west walk, ('E',) a raised end. dry[k]: junction k's square is dry ground.
        Gate Avenue runs from one dry junction square to the next, straight through a wet one, so a bridge can carry
        it over a channel that took a junction. The cross streets stop at Gate Avenue: east of it the lot is 17 m
        deep, too short for a street."""
        out = []
        for k, (name, y) in enumerate(self.rows):
            out.append({"name": name, "axis": "x", "c": y, "s0": self.xw, "s1": self.ave[0],
                        "e0": ("edge", "w"), "e1": ("J", k)})
        ks = [k for k in range(len(self.rows)) if dry[k]]
        for a, b in zip(ks, ks[1:]):
            out.append({"name": "Gate Avenue", "axis": "y", "c": self.ave_x, "s0": self.rows[b][1] + HALF,
                        "s1": self.rows[a][1] - HALF, "e0": ("J", b), "e1": ("J", a)})
        if ks and ks[0] != 0:          # Tidewater's square is in the channel: the avenue runs up to job 42's stub
            out.append({"name": "Gate Avenue", "axis": "y", "c": self.ave_x, "s0": self.rows[ks[0]][1] + HALF,
                        "s1": self.end_y, "e0": ("J", ks[0]), "e1": ("E",)})
        return out

    def junction_square(self, k):
        y = self.rows[k][1]
        return (self.ave[0], self.ave[1], y - HALF, y + HALF)

    def nominal_blocks(self):
        """(name, x0, x1, y0, y1, faces) before the channel trims them."""
        out = []
        rows = self.rows
        ys = [r[1] for r in rows]
        tie_x0 = self.ave_x - self.tie_rh - SIDEWALK
        tie_x1 = self.ave_x + self.tie_rh + SIDEWALK
        out.append(("WN", self.xw, tie_x0, self.end_y, LOT[3],
                    {"S": rows[0][0], "E": "Gate Avenue (job 42)", "W": "west walk", "N": "lot edge (shore)"}))
        out.append(("EN", tie_x1, self.xe, self.end_y, LOT[3],
                    {"S": "E1 (and %s's corner sidewalk at its west end)" % rows[0][0], "W": "Gate Avenue (job 42)",
                     "E": "lot edge", "N": "lot edge (shore)"}))
        for k in range(len(rows) - 1):
            y1, y0 = ys[k] - HALF, ys[k + 1] + HALF
            out.append(("W%d" % (k + 1), self.xw, self.ave[0], y0, y1,
                        {"N": rows[k][0], "S": rows[k + 1][0], "E": "Gate Avenue", "W": "west walk"}))
        # east of the avenue: one 17 m deep strip of plots, cut where the cross streets' centre lines meet it
        cuts = [self.end_y] + [ys[k] for k in range(1, len(rows) - 1)] + [ys[-1] - HALF]
        for k in range(len(cuts) - 1):
            out.append(("E%d" % (k + 1), self.ave[1], self.xe, cuts[k + 1], cuts[k],
                        {"W": "Gate Avenue", "E": "lot edge", "N": "EN" if k == 0 else "E%d" % k,
                         "S": "S" if k == len(cuts) - 2 else "E%d" % (k + 2)}))
        out.append(("S", self.xw, self.xe, LOT[2], ys[-1] - HALF,
                    {"N": rows[-1][0], "S": "lot edge (hills)", "W": "west walk", "E": "lot edge"}))
        return out


def ramp_z(d, g, lr, rise):
    """Height over the street at distance d along a ramp of grade g and length lr (eased over EASE at both ends)."""
    if d <= 0.0:
        return 0.0
    if d >= lr:
        return rise
    if d < EASE:
        return g * d * d / (2.0 * EASE)
    if d <= lr - EASE:
        return g * EASE / 2.0 + g * (d - EASE)
    return rise - g * (lr - d) ** 2 / (2.0 * EASE)


def ramp_reach(need, g, lr, rise):
    """The distance along a ramp where it first reaches `need` over the street."""
    lo, hi = 0.0, lr
    if need <= 0.0:
        return 0.0
    if need >= rise:
        return lr
    for _ in range(40):
        mid = (lo + hi) / 2.0
        if ramp_z(mid, g, lr, rise) < need:
            lo = mid
        else:
            hi = mid
    return hi


def plan_bridge(link, prof, wi0, wi1, lim_a, lim_b, asph):
    """A bridge over prof[wi0..wi1] (the wet run) between the dry runs either side. lim_a/lim_b: how far back the
    ramps may start (junction zones and raised ends stay level). Returns a dict, or (None, why)."""
    wet = prof[wi0:wi1 + 1]
    deck_s = [s for s, _st, deck, _g in wet if deck]
    if not deck_s:
        return None, "low ground but no water: not a channel crossing"
    a_dry = prof[wi0][0] - STEP / 2.0             # the dry run's end (the bank top)
    b_dry = prof[wi1][0] + STEP / 2.0
    wa, wb = min(deck_s) - STEP / 2.0, max(deck_s) + STEP / 2.0
    rise = WATER_Z + SOFFIT_CLEAR + DECK_T - asph
    need = WATER_Z + SOFFIT_MIN + DECK_T - asph
    # every crossing opens for yachts: a bascule span of NAV (narrower water: what fits, NAV_MIN at least), its two
    # piers in the water, all on the flat top. A fixed deck 1 m over the water would block them, so none is built.
    nav_w = min(NAV, wb - wa - 2.0 * (NAV_PIER + NAV_BANK))
    if nav_w < NAV_MIN:
        return None, "the water (%.0f m) is too narrow for a %.0f m bascule span and its piers: no fixed crossing " \
                     "that yachts can't pass" % ((wb - wa) / 100.0, NAV_MIN / 100.0)
    mid = (wa + wb) / 2.0
    n_lo, n_hi = mid - nav_w / 2.0 - NAV_PIER, mid + nav_w / 2.0 + NAV_PIER      # the flat top must carry these
    why = []
    for g in GRADES:
        lr = rise / g + EASE
        dn = ramp_reach(need, g, lr, rise)
        sa = min(a_dry, wa - dn, n_lo - lr)
        sb = max(b_dry, wb + dn, n_hi + lr)
        short = 2.0 * lr + MIN_TOP - (sb - sa)
        if short > 0.0:
            sa -= short / 2.0
            sb += short / 2.0
        sa = math.floor(sa / 25.0) * 25.0
        sb = math.ceil(sb / 25.0) * 25.0
        if sa < lim_a - 0.01 or sb > lim_b + 0.01:
            why.append("%.0f %%: ramps %.0f..%.0f don't fit in %.0f..%.0f" % (100 * g, sa, sb, lim_a, lim_b))
            continue
        nav = (mid - nav_w / 2.0, mid + nav_w / 2.0)
        return {"name": link["name"], "axis": link["axis"], "c": link["c"], "sa": sa, "sb": sb, "g": g, "lr": lr,
                "rise": rise, "asph": asph, "deck": (wa, wb), "nav": nav, "dry": (a_dry, b_dry),
                "ground": [(s, gm, deck) for s, _st, deck, gm in prof if sa - STEP <= s <= sb + STEP]}, None
    return None, "; ".join(why)


def bridge_z(br, s):
    """Road top over the bridge at along-position s."""
    return br["asph"] + min(ramp_z(s - br["sa"], br["g"], br["lr"], br["rise"]),
                            ramp_z(br["sb"] - s, br["g"], br["lr"], br["rise"]))


def plan_link(link, prof, jok, asph, bridge_ok=None):
    """The street pieces and bridges of one link. prof: the band profile over s0..s1. jok(k): the junction is built.
    Pieces: dict(link fields, s0, s1, e0, e1) with ends ('J', k), ('edge', side), ('E',) a raised end at a bank or
    hill, ('B', i) a bridge abutment. Returns pieces, bridges, notes, and the channel crossings it could not
    bridge (between two stretches of street)."""
    notes, failed = [], []
    s0, s1 = link["s0"], link["s1"]
    if not prof:
        return [], [], ["%s %.0f..%.0f: no samples" % (link["name"], s0, s1)], []
    runs = []
    for k, (s, st, _deck, _g) in enumerate(prof):
        if runs and runs[-1][0] == st:
            runs[-1][2] = k
        else:
            runs.append([st, k, k])
    for r in runs:                    # a hill run of one or two samples is a lone thing (a post, a railing): not a hill
        if r[0] == "H" and r[2] - r[1] < 2 and r is not runs[0] and r is not runs[-1]:
            r[0] = "D"
    merged = []
    for r in runs:
        if merged and merged[-1][0] == r[0]:
            merged[-1][2] = r[2]
        else:
            merged.append(list(r))
    runs = merged

    def end_kind(e):
        if e[0] == "J":
            return e if jok(e[1]) else ("E",)
        return e

    pieces, bridges = [], []
    cur = None                                       # the piece being built: [start, start_end]
    for n, (st, k0, k1) in enumerate(runs):
        a = s0 if k0 == 0 else prof[k0][0] - STEP / 2.0
        b = s1 if k1 == len(prof) - 1 else prof[k1][0] + STEP / 2.0
        if st == "D":
            start = (s0, end_kind(link["e0"])) if k0 == 0 else cur
            if start is None:
                start = (a + STEP, ("E",))           # after a hill or a bank: a sample's width back from it
            end = (s1, end_kind(link["e1"])) if k1 == len(prof) - 1 else None
            if end is not None:
                pieces.append([start[0], end[0], start[1], end[1]])
                cur = None
            else:
                cur = start
                pieces.append([start[0], b, start[1], None])   # closed by the next run
            continue
        # a wet or hilly run inside the link
        prev_open = pieces and pieces[-1][3] is None
        nxt = runs[n + 1] if n + 1 < len(runs) else None
        bridged = False
        if st == "W" and prev_open and nxt is not None and nxt[0] == "D":
            lim_a = pieces[-1][0] + (JCLEAR if pieces[-1][2][0] == "J" else MIN_PIECE)
            nb = runs[n + 1]
            nb_end = s1 if nb[2] == len(prof) - 1 else prof[nb[2]][0] + STEP / 2.0
            nb_end_kind = end_kind(link["e1"]) if nb[2] == len(prof) - 1 else ("E",)
            lim_b = nb_end - (JCLEAR if nb_end_kind[0] == "J" else MIN_PIECE)
            br, why = plan_bridge(link, prof, k0, k1, lim_a, lim_b, asph)
            if br is not None and bridge_ok is not None:
                ok, why2 = bridge_ok(br)
                if not ok:
                    br, why = None, why2
            if br is not None:
                bridges.append(br)
                pieces[-1][1], pieces[-1][3] = br["sa"], ("B", len(bridges) - 1)
                cur = (br["sb"], ("B", len(bridges) - 1))
                bridged = True
            else:
                notes.append("%s: no bridge over the channel at %.0f..%.0f (%s)" % (link["name"], a, b, why))
                failed.append((a, b))
        if not bridged:
            if prev_open:
                pieces[-1][1], pieces[-1][3] = a - STEP, ("E",)
            cur = None
    pieces = [p for p in pieces if p[3] is not None]
    out = []
    for a, b, e0, e1 in pieces:
        ln = b - a
        has_end = e0[0] in ("E", "edge") or e1[0] in ("E", "edge")
        if ln < (MIN_PIECE if has_end else 500.0):
            notes.append("%s: piece %.0f..%.0f too short (%.0f m), not built" % (link["name"], a, b, ln / 100.0))
            continue
        out.append(dict(link, s0=a, s1=b, e0=e0, e1=e1))
    # a piece that lost a bridge partner is fixed up by the caller (plan_network)
    return out, bridges, notes, failed


def plan_network(net, m, asph, bridge_ok=None, channel=True):
    """Pieces, bridges and junctions over the mask (see plan_grid). When Gate Avenue meets the channel too close to
    a junction for a bridge's ramps, the junction nearest the channel is given up (never Tidewater's, which takes
    job 42's stub, nor the last one) and the avenue runs straight through its square, as long as that wins a
    bridge. The cross street there then ends short of the avenue in a raised end."""
    jsq = {}
    for k in range(len(net.rows)):
        r = net.junction_square(k)
        jsq[k] = all(not m.bad(ij) for ij in m.cells(*r))
    forced = set()
    res = plan_grid(net, m, asph, bridge_ok, channel, jsq, forced)
    while res[4]:
        best = None
        for s0, s1 in res[4]:
            mid = (s0 + s1) / 2.0
            for k in sorted(range(1, len(net.rows) - 1), key=lambda k: abs(net.rows[k][1] - mid)):
                if k in forced or not jsq[k]:
                    continue
                trial = plan_grid(net, m, asph, bridge_ok, channel, jsq, forced | {k})
                if len(trial[1]) > len(res[1]):
                    best = (k, trial)
                    break
            if best:
                break
        if not best:
            break
        forced.add(best[0])
        res = best[1]
    for k in sorted(forced):
        res[3].append("junction %s x Gate Avenue given up so Gate Avenue can bridge the channel; %s ends short of "
                      "the avenue" % (net.rows[k][0], net.rows[k][0]))
    return res[:4]


def plan_grid(net, m, asph, bridge_ok, channel, jsq, forced):
    """Junctions need a dry square and at least two legs; a junction that ends up with one leg is dropped and that
    leg ends in a raised end at the square's edge. Gate Avenue runs straight through the squares in `forced`.
    Returns pieces, bridges, junctions, notes, and Gate Avenue's unbridged channel crossings."""
    through = {k: (not jsq[k]) or k in forced for k in jsq}
    links = net.links({k: not v for k, v in through.items()})
    alive = {k: not v for k, v in through.items()}
    notes = []
    for _ in range(3):
        pieces, bridges, notes, failed = [], [], [], []
        for ln in links:
            prof = m.band(ln["axis"], ln["c"], HALF, ln["s0"], ln["s1"])
            ps, bs, ns, fl = plan_link(ln, prof, lambda k: alive[k], asph, bridge_ok if channel else None)
            if ln["axis"] == "y":
                failed += fl
            off = len(bridges)
            for p in ps:
                for e in ("e0", "e1"):
                    if p[e][0] == "B":
                        p[e] = ("B", p[e][1] + off)
            pieces += ps
            bridges += bs
            notes += ns
        # bridges whose two pieces both survived
        used = {}
        for p in pieces:
            for e in ("e0", "e1"):
                if p[e][0] == "B":
                    used.setdefault(p[e][1], []).append(p)
        for bi, ps in used.items():
            if len(ps) < 2:
                for p in ps:
                    e = "e0" if p["e0"] == ("B", bi) else "e1"
                    p[e] = ("E",)
                notes.append("%s: bridge %d lost one bank's street; that side ends in a raised end" % (
                    bridges[bi]["name"], bi))
        legs = {k: [] for k in alive}
        for p in pieces:
            for e in ("e0", "e1"):
                if p[e][0] == "J":
                    legs[p[e][1]].append(p)
        changed = False
        for k in alive:
            n_legs = len(legs[k]) + (1 if (k == 0 and net.tie) else 0)
            if alive[k] and n_legs < 2:
                alive[k] = False
                changed = True
                notes.append("junction %s x Gate Avenue: %d leg(s), dropped" % (net.rows[k][0], n_legs))
        if not changed:
            break
    live = [b for i, b in enumerate(bridges) if any(p[e] == ("B", i) for p in pieces for e in ("e0", "e1"))]
    remap = {i: live.index(b) for i, b in enumerate(bridges) if b in live}
    for p in pieces:
        for e in ("e0", "e1"):
            if p[e][0] == "B":
                p[e] = ("B", remap[p[e][1]])
    juncs = []
    for k in range(len(net.rows)):
        if not alive[k]:
            if not jsq[k]:
                notes.append("junction %s x Gate Avenue: its square is not dry ground, not built" % net.rows[k][0])
            continue
        lg = {}
        for p in pieces:
            for e in ("e0", "e1"):
                if p[e] == ("J", k):
                    if p["axis"] == "x":
                        lg["W" if e == "e1" else "E"] = p
                    else:
                        lg["S" if e == "e1" else "N"] = p
        tie_leg = k == 0 and net.tie is not None
        juncs.append({"k": k, "name": net.rows[k][0], "x": net.ave_x, "y": net.rows[k][1], "legs": sorted(lg) +
                      (["N"] if tie_leg else []), "tie": tie_leg})
    return pieces, live, juncs, notes, failed


def trim_block(m, rect, setback=800.0):
    """Shrink a block rectangle until no wet sample is within `setback` of it and no hill sample is inside it.
    Returns (rect, trimmed sides) or (None, why)."""
    x0, x1, y0, y1 = rect
    sides = set()
    for _ in range(6):
        bad = []
        for i, j in m.cells(x0 - setback, x1 + setback, y0 - setback, y1 + setback):
            x, y = m.xs[i], m.ys[j]
            if m.wet((i, j)):
                dx = max(x0 - x, 0.0, x - x1)
                dy = max(y0 - y, 0.0, y - y1)
                if math.hypot(dx, dy) < setback:
                    bad.append((x, y, setback, "W"))
            elif m.hard.get((i, j)) and x0 <= x <= x1 and y0 <= y <= y1:
                bad.append((x, y, STEP / 2.0, "H"))
        if not bad:
            return (x0, x1, y0, y1), sides
        opts = []
        for side in "NSEW":
            if side == "N":
                v = min(y - d for x, y, d, _k in bad)
                r = (x0, x1, y0, min(y1, v))
            elif side == "S":
                v = max(y + d for x, y, d, _k in bad)
                r = (x0, x1, max(y0, v), y1)
            elif side == "E":
                v = min(x - d for x, y, d, _k in bad)
                r = (x0, min(x1, v), y0, y1)
            else:
                v = max(x + d for x, y, d, _k in bad)
                r = (max(x0, v), x1, y0, y1)
            area = max(0.0, r[1] - r[0]) * max(0.0, r[3] - r[2])
            opts.append((area, side, r))
        area, side, r = max(opts)
        if area <= 0.0:
            return None, "the channel or a hill covers it"
        x0, x1, y0, y1 = r
        if any(k == "W" for *_xy, k in bad):
            sides.add(side)
    return None, "could not be trimmed clear of the channel"


# ------------------------------------------------------------------ assets
def load_assets():
    meshes, mats, missing = {}, {}, []
    for k, p in MESHES.items():
        a = unreal.load_asset(p)
        if a is None:
            missing.append(p)
        meshes[k] = a
    for k, p in MATS.items():
        a = unreal.load_asset(p)
        if a is None:
            missing.append(p)
        mats[k] = a
    if missing:
        raise RuntimeError("missing assets (all should be on main): " + ", ".join(missing))
    mats["concrete"] = make_mat("M_Bxss_Concrete", (0.74, 0.74, 0.72), 0.78, None, mats["fallback_white"])
    mats["led"] = make_mat("M_Bxss_LedWarm", (1.0, 0.86, 0.66), 0.4, 6.0, mats["lens"])
    mats["cabin"] = make_mat("M_Bxss_CabinLight", (0.95, 0.93, 0.88), 0.5, 2.5, mats["lens"])
    log("assets: %d meshes and %d materials loaded" % (len(meshes), len(mats)))
    return meshes, mats


def make_mat(name, rgb, rough, emit, fallback):
    """A flat material under this job's folder (street_traffic.py's recipe), rebuilt each run."""
    try:
        mel = unreal.MaterialEditingLibrary
        tools = unreal.AssetToolsHelpers.get_asset_tools()
        path = "%s/%s" % (ASSETS, name)
        m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
        if m is None:
            m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
        mel.delete_all_material_expressions(m)
        m.set_editor_property("used_with_instanced_static_meshes", True)
        col = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -600, 0)
        col.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
        mel.connect_material_property(col, "", unreal.MaterialProperty.MP_BASE_COLOR)
        r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -600, 120)
        r.set_editor_property("r", float(rough))
        mel.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS)
        if emit:
            em = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -600, 240)
            em.set_editor_property("constant", unreal.LinearColor(rgb[0] * emit, rgb[1] * emit, rgb[2] * emit, 1.0))
            mel.connect_material_property(em, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
        mel.recompile_material(m)
        log("material %s built" % path)
        return m
    except Exception as e:  # noqa: BLE001
        log("material %s failed (%s): using %s" % (name, e, fallback.get_path_name() if fallback else "nothing"))
        return fallback


# ------------------------------------------------------------------ builders
class Ctx:
    def __init__(self, B, clear, meshes, mats, lv, net):
        self.B, self.clear, self.m, self.mat, self.lv, self.net = B, clear, meshes, mats, lv, net
        self.st = {}
        self.lamps = []
        self.drops = {}            # (orient, F) -> [along]
        self.xos = {}              # (orient, F) -> [(a0, a1)]
        self.cross = []            # zebra dicts
        self.asph_ok = []
        self.mask = None           # the lot scan (raised ends look for the channel beyond them)

    def count(self, k, n=1):
        self.st[k] = self.st.get(k, 0) + n

    def ok(self, r, z0, z1, what, margin=5.0):
        return self.clear.is_clear(r[0], r[1], r[2], r[3], z0, z1, margin=margin, what=what)

    def on_asphalt(self, x0, x1, y0, y1):
        return any(a[0] - 0.5 <= x0 and x1 <= a[1] + 0.5 and a[2] - 0.5 <= y0 and y1 <= a[3] + 0.5
                   for a in self.asph_ok)


def junction_of(juncs, k):
    for j in juncs:
        if j["k"] == k:
            return j
    return None


def side_end(net, juncs, p, which, sg):
    """Along-position where the kerb and sidewalk of piece p's side sg end at its end `which` (s0 or s1), and how:
    'corner' (a kerb return starts there), 'square' (the junction's through kerb takes over), 'E' (raised end),
    'edge' (raised end onto the walk or the lot edge), 'B' (bridge abutment)."""
    e = p["e0"] if which == 0 else p["e1"]
    s = p["s0"] if which == 0 else p["s1"]
    if e[0] != "J":
        return s, e[0]
    j = junction_of(juncs, e[1])
    if p["axis"] == "x":
        perp = "N" if sg > 0 else "S"
    else:
        perp = "E" if sg > 0 else "W"
    if perp not in j["legs"]:
        return s, "square"
    if p["axis"] == "x" and perp == "N" and j["tie"]:
        # job 42's narrow north leg: the corner sits 5 m further into the square
        cx = net.ave_x - net.tie_rh - SIDEWALK if which == 1 else net.ave_x + net.tie_rh + SIDEWALK
        return cx, "corner"
    return s, "corner"


def plan_crossings(net, juncs):
    """Zebras on every leg of a junction with three or four legs (or two at a corner); none on job 42's stub."""
    out = []
    for j in juncs:
        legs = [l for l in j["legs"] if not (l == "N" and j["tie"])]
        straight = sorted(j["legs"]) in (["E", "W"], ["N", "S"])
        if straight:
            continue
        X, Y = j["x"], j["y"]
        ax0, ax1 = net.ave
        lo, hi = 30.0, 2 * LANE
        for leg in legs:
            if leg == "W":
                b0, b1 = ax0 - XW1, ax0 - XW0
                out.append({"name": "%s west of Gate Avenue" % j["name"], "axis": "x", "c": Y, "band": (b0, b1),
                            "stop": (ax0 - STOP1, ax0 - STOP0, Y + lo, Y + hi)})        # eastbound, north half
            elif leg == "E":
                b0, b1 = ax1 + XW0, ax1 + XW1
                out.append({"name": "%s east of Gate Avenue" % j["name"], "axis": "x", "c": Y, "band": (b0, b1),
                            "stop": (ax1 + STOP0, ax1 + STOP1, Y - hi, Y - lo)})        # westbound, south half
            elif leg == "S":
                y0 = Y - HALF
                out.append({"name": "Gate Avenue south of %s" % j["name"], "axis": "y", "c": X,
                            "band": (y0 - XW1, y0 - XW0),
                            "stop": (X - hi, X - lo, y0 - STOP1, y0 - STOP0)})           # northbound, west half
            elif leg == "N":
                y1 = Y + HALF
                out.append({"name": "Gate Avenue north of %s" % j["name"], "axis": "y", "c": X,
                            "band": (y1 + XW0, y1 + XW1),
                            "stop": (X + lo, X + hi, y1 + STOP0, y1 + STOP1)})           # southbound, east half
        for cr in out:
            cr.setdefault("k", j["k"])                   # the junction it belongs to
    if not DRIVE_RIGHT:
        raise RuntimeError("this layout paints stop bars for driving on the right only")
    for cr in out:
        mid = (cr["band"][0] + cr["band"][1]) / 2.0
        o = "h" if cr["axis"] == "x" else "v"
        cr["drops"] = [(o, cr["c"] - ROAD_HALF, mid), (o, cr["c"] + ROAD_HALF, mid)]
        if cr["axis"] == "x":
            cr["rect"] = (cr["band"][0], cr["band"][1], cr["c"] - ROAD_HALF, cr["c"] + ROAD_HALF)
            cr["bars"] = [(cr["band"][0], cr["band"][1], cr["c"] + 100.0 * k - 25.0, cr["c"] + 100.0 * k + 25.0)
                          for k in range(-8, 9)]
        else:
            cr["rect"] = (cr["c"] - ROAD_HALF, cr["c"] + ROAD_HALF, cr["band"][0], cr["band"][1])
            cr["bars"] = [(cr["c"] + 100.0 * k - 25.0, cr["c"] + 100.0 * k + 25.0, cr["band"][0], cr["band"][1])
                          for k in range(-8, 9)]
    return out


def plan_driveways(net, pieces, blocks, cross):
    """One 8 m vehicle crossover per block, on a cross street it faces when it can (else Gate Avenue), as near the
    middle of that side as the zebras (and their dropped kerbs) and the street's ends (10 m) allow."""
    out = []
    for b in blocks:
        x0, x1, y0, y1 = b["rect"]
        best = None
        for p in pieces:
            if p["axis"] == "x":
                sides = ((1, y0, x0, x1), (-1, y1, x0, x1))       # the street's north side faces a block's south line
            else:
                sides = ((1, x0, y0, y1), (-1, x1, y0, y1))
            for sg, line, b0, b1 in sides:
                if abs((p["c"] + sg * HALF) - line) > 0.5:
                    continue
                k0, k1 = max(b0, p["s0"] + 1000.0), min(b1, p["s1"] - 1000.0)    # raised ends take 8 m
                if k1 - k0 < XO_LEN:
                    continue
                mid = round(((k0 + k1) / 2.0) / 50.0) * 50.0
                spot = None
                for d in range(0, int((k1 - k0) / 2.0) + 1, 100):
                    for m_ in (mid - d, mid + d):
                        a0, a1 = m_ - XO_LEN / 2, m_ + XO_LEN / 2
                        if a0 < k0 or a1 > k1:
                            continue
                        if any(cr["axis"] == p["axis"] and abs(cr["c"] - p["c"]) < 1.0 and
                               a0 < cr["band"][1] + DROP_SPAN + 600.0 and cr["band"][0] - DROP_SPAN - 600.0 < a1
                               for cr in cross):
                            continue
                        spot = (a0, a1)
                        break
                    if spot:
                        break
                if spot is None:
                    continue
                score = (p["axis"] == "x", k1 - k0)
                cand = (score, {"block": b["name"], "street": p["name"], "orient": "h" if p["axis"] == "x" else "v",
                                "kerb": p["c"] + sg * ROAD_HALF, "sg": sg, "a0": spot[0], "a1": spot[1]})
                if best is None or cand[0] > best[0]:
                    best = cand
        if best:
            out.append(best[1])
    return out


def build_piece(c, juncs, p):
    """Asphalt, kerbs, sidewalks, base courses, dropped kerbs, drains, crossovers and raised ends of one piece."""
    lv, B, net = c.lv, c.B, c.net
    ax, cc = p["axis"], p["c"]
    sw = lv["sw"]
    name = "%s %.0f..%.0f" % (p["name"], p["s0"], p["s1"])
    # the carriageway: level asphalt between the ends' zones, a 3 m ramp up to each raised end's footway
    a0, a1 = p["s0"], p["s1"]
    flat0 = a0 + (END_FOOT + RAMP_END if p["e0"][0] in ("E", "edge") else 0.0)
    flat1 = a1 - (END_FOOT + RAMP_END if p["e1"][0] in ("E", "edge") else 0.0)
    if p["e0"][0] == "J":
        flat0 = a0 if ax == "x" else a0 - (HALF - ROAD_HALF - KERB_W)       # an avenue piece runs on to the cross
    if p["e1"][0] == "J":                                                     # street's carriageway edge
        flat1 = a1 if ax == "x" else a1 + (HALF - ROAD_HALF - KERB_W)
    r = wrect(ax, flat0, flat1, cc - ROAD_HALF - KERB_W, cc + ROAD_HALF + KERB_W)
    if not c.ok(r, lv["q0"], lv["asph"], "asphalt %s" % name):
        log("piece %s not built: its carriageway is not clear" % name)
        return False
    B.box("asphalt", c.mat["asph"], r[0], r[1], r[2], r[3], lv["bot"], lv["asph"])
    c.asph_ok.append(r)
    c.count("asphalt")
    for which, e in ((0, p["e0"]), (1, p["e1"])):
        if e[0] not in ("E", "edge"):
            continue
        dirn = -1.0 if which == 0 else 1.0
        s_end = a0 if which == 0 else a1
        foot0 = s_end - dirn * END_FOOT
        ramp0 = foot0 - dirn * RAMP_END
        edge = not (e[0] == "edge" and e[1] == "w")          # the west walk takes the footway; elsewhere a granite edge
        s_stop = s_end - dirn * (EDGE_W if edge else 0.0)
        p_lo, p_hi = wpt(ax, ramp0, cc), wpt(ax, foot0, cc)
        B.wedge("asphalt_ramp", c.mat["asph"], p_lo[0], p_lo[1], lv["asph"], p_hi[0], p_hi[1], sw - 0.3,
                2 * ROAD_HALF, 22.0)
        fr = wrect(ax, foot0, s_stop, cc - ROAD_HALF, cc + ROAD_HALF)
        B.box("walk_" + ("h" if ax == "x" else "v"), c.mat["walk_h" if ax == "x" else "walk_v"],
              fr[0], fr[1], fr[2], fr[3], lv["bot"], sw)
        if edge:
            er = wrect(ax, s_stop, s_end, cc - HALF, cc + HALF)
            at_water = c.mask is not None and any(c.mask.wet(ij) for ij in c.mask.cells(
                *wrect(ax, s_end, s_end + dirn * 3.0 * STEP, cc - HALF, cc + HALF)))
            top = lv["quay"] if at_water else sw
            B.box("end_edge", c.mat["granite"], er[0], er[1], er[2], er[3], lv["bot"], top)
            if top > sw + 1.0:
                c.count("quay walls")
        # a row of steel bollards across the carriageway where the footway starts
        sb = foot0 + dirn * 60.0
        for u in spread(cc - ROAD_HALF + 110.0, cc + ROAD_HALF - 110.0, 160.0):
            x, y = wpt(ax, sb, u)
            if not c.ok((x - 12, x + 12, y - 12, y + 12), sw + 0.5, sw + 95.0, "bollard at %.0f,%.0f" % (x, y)):
                continue
            B.cyl("bollard", c.mat["steel"], x, y, sw - 1.0, sw + 90.5, 9.0)
            B.cyl("bollard_cap", c.mat["steel"], x, y, sw + 90.0, sw + 93.0, 10.5)
            B.cyl("bollard_led", c.mat["led"], x, y, sw + 74.0, sw + 78.0, 9.6, shadow=False)
            c.count("bollards")
        c.count("raised ends")
    # each side: kerb (split round dropped kerbs and crossovers), sidewalk, base course, drains
    for sg in (-1, 1):
        ln = side_line(ax, cc, sg)
        k0, how0 = side_end(net, juncs, p, 0, sg)
        k1, how1 = side_end(net, juncs, p, 1, sg)
        w0, w1 = k0, k1
        if how0 in ("E", "edge"):
            k0 = p["s0"] + END_FOOT
            w0 = p["s0"] + (0.0 if (how0 == "edge" and p["e0"][1] == "w") else EDGE_W)
        if how1 in ("E", "edge"):
            k1 = p["s1"] - END_FOOT
            w1 = p["s1"] - (0.0 if (how1 == "edge" and p["e1"][1] == "w") else EDGE_W)
        whole = ln.rect(w0, w1, 0.0, SIDEWALK)
        if not c.ok(whole, lv["q0"], sw, "sidewalk %s side %+d" % (name, sg)):
            continue
        key = ln.o
        drops = [d for d in sorted(set(round(v, 1) for v in c.drops.get((ln.o, round(ln.F, 1)), [])))
                 if k0 + DROP_SPAN <= d <= k1 - DROP_SPAN]
        xos = [x for x in c.xos.get((ln.o, round(ln.F, 1)), []) if k0 <= x[0] and x[1] <= k1]
        holes = sorted([(d - DROP_SPAN, d + DROP_SPAN) for d in drops] + list(xos))
        walk = c.mat["walk_" + key]
        for a, b in cut(k0, k1, holes):                      # kerb, and the surface behind it
            c.count("kerb runs", ln.run(B, "kerb", c.m["kerb"], c.mat["granite"], a, b, sw))
            rr = ln.rect(a, b, KERB_W, WALK1)
            B.box("walk_" + key, walk, rr[0], rr[1], rr[2], rr[3], lv["bot"], sw)
        for a, b in ((w0, k0), (k1, w1)):                    # no kerb: the footway meets the raised road end
            if b - a > 0.5:
                rr = ln.rect(a, b, 0.0, WALK1)
                B.box("walk_" + key, walk, rr[0], rr[1], rr[2], rr[3], lv["bot"], sw)
        for d in drops:
            ln.put(B, "drop_kerb", c.m["drop_kerb"], c.mat["granite"], d, 0.0, sw)
            ln.put(B, "drop_ramp", c.m["drop_ramp"], walk, d, 0.0, sw)
            ln.put(B, "drop_tactile", c.m["drop_tactile"], c.mat["tactile"], d, 0.0, sw)
            c.count("dropped kerbs")
        for xa, xb in xos:                                   # job 42's crossover: low kerb, ramp, level walk
            r1 = ln.rect(xa, xb, 0.0, KERB_W)
            B.box("xo_kerb", c.mat["granite"], r1[0], r1[1], r1[2], r1[3], lv["bot"], lv["asph"] + XO_KERB)
            pa, pb = ln.at((xa + xb) / 2, KERB_W), ln.at((xa + xb) / 2, KERB_W + XO_RAMP)
            B.wedge("xo_ramp", walk, pa[0], pa[1], lv["asph"] + XO_KERB, pb[0], pb[1], sw - 0.3, xb - xa, 20.0)
            r2 = ln.rect(xa, xb, KERB_W + XO_RAMP, WALK1)
            B.box("walk_" + key, walk, r2[0], r2[1], r2[2], r2[3], lv["bot"], sw)
            c.count("vehicle crossovers")
        c.count("base runs", ln.run(B, "base_course", c.m["base_course"], c.mat["base"], w0, w1, sw, WALK1))
        flat_k0 = max(k0, p["s0"] + END_FOOT + RAMP_END) if how0 in ("E", "edge") else k0
        flat_k1 = min(k1, p["s1"] - END_FOOT - RAMP_END) if how1 in ("E", "edge") else k1
        for pos in drain_spots(flat_k0, flat_k1):
            if all(abs(pos - d) > DROP_SPAN + 60.0 for d in drops) and \
                    all(not (xa - 60.0 < pos < xb + 60.0) for xa, xb in xos):
                ln.put(B, "drain", c.m["plate"], c.mat["grate"], pos, -GUT_W / 2, lv["asph"] + 0.5,
                       0.36, 0.70, 3.0, shadow=False)
                c.count("drains")
        c.count("sidewalks")
    return True


def drain_spots(a, b):
    """Gutter grates: one in a short run, else 10 m in from the low end and every 30 m after."""
    if b - a < 900.0:
        return []
    if b - a <= 2400.0:
        return [(a + b) / 2]
    out, p = [], a + 1000.0
    while p <= b - 500.0:
        out.append(p)
        p += 3000.0
    return out


def build_junction(c, j):
    """The junction's asphalt square, the kerb returns at its corners, and on a side with no leg a through kerb and
    sidewalk (city_grid.py's outer-edge rule: a 6 m concave fillet where two such sides meet, the y side's walk
    covering the corner square, the x side's walk and base course stopping at it). An avenue leg's own asphalt runs
    into the square; job 42's stub gets a 10 m mouth through the north sidewalk band."""
    lv, B, net = c.lv, c.B, c.net
    X, Y = j["x"], j["y"]
    g = KERB_W
    legs = set(j["legs"])
    x0 = net.ave[0] if "W" in legs else X - ROAD_HALF - g
    x1 = net.ave[1] if "E" in legs else X + ROAD_HALF + g
    sq = (x0, x1, Y - ROAD_HALF - g, Y + ROAD_HALF + g)
    if not c.ok(sq, lv["q0"], lv["asph"], "junction %s" % j["name"]):
        return False
    B.box("asphalt", c.mat["asph"], sq[0], sq[1], sq[2], sq[3], lv["bot"], lv["asph"])
    c.asph_ok.append(sq)
    sw = lv["sw"]
    rh_n = net.tie_rh if j["tie"] else ROAD_HALF
    if j["tie"]:
        r = (X - rh_n - g, X + rh_n + g, Y + ROAD_HALF + g, Y + HALF)
        B.box("asphalt", c.mat["asph"], r[0], r[1], r[2], r[3], lv["bot"], lv["asph"])
        c.asph_ok.append(r)
    # kerb returns at the block corners (yaw by the road's quadrant from the corner: (+,+) 0, (-,+) 90, (-,-) 180,
    # (+,-) 270). Job 42's stub always gets its two: they turn its kerbs (x 26300 / 27300) into Tidewater's.
    quads = {"NE": ("N", "E", X + rh_n + SIDEWALK, Y + HALF, 180.0, rh_n),
             "NW": ("N", "W", X - rh_n - SIDEWALK, Y + HALF, 270.0, rh_n),
             "SE": ("S", "E", X + HALF, Y - HALF, 90.0, ROAD_HALF),
             "SW": ("S", "W", X - HALF, Y - HALF, 0.0, ROAD_HALF)}
    n = 0
    for q, (lg_a, lg_b, bx, by, yaw, rh) in sorted(quads.items()):
        sx = 1.0 if "E" in q else -1.0
        sy = 1.0 if "N" in q else -1.0
        tie_q = j["tie"] and lg_a == "N"
        if not ((lg_a in legs and lg_b in legs) or tie_q):
            continue
        r = (min(bx, bx - sx * SIDEWALK), max(bx, bx - sx * SIDEWALK),
             min(by, by - sy * SIDEWALK), max(by, by - sy * SIDEWALK))
        if not c.ok(r, lv["q0"], sw, "kerb return %s %s" % (j["name"], q)):
            continue
        B.add("corner_pad", c.m["corner_pad"], c.mat["walk_h"], xform(bx, by, sw, yaw))
        B.add("kerb_arc", c.m["kerb_arc"], c.mat["granite"], xform(bx, by, sw, yaw))
        ar = (min(bx, X + sx * (rh + g)), max(bx, X + sx * (rh + g)),
              min(Y + sy * (ROAD_HALF + g), by), max(Y + sy * (ROAD_HALF + g), by))
        B.box("asphalt", c.mat["asph"], ar[0], ar[1], ar[2], ar[3], lv["bot"], lv["asph"])
        if tie_q and lg_b not in legs:
            # no cross-street leg on this side: the side's through kerb meets the return at a square granite corner,
            # and a granite band runs on beside the return's pad up to the block line
            kx = X + sx * ROAD_HALF
            B.box("kerb_corner", c.mat["granite"], kx, kx + sx * KERB_W, Y + ROAD_HALF, Y + HALF, lv["bot"], sw)
        n += 1
    # sides with no leg
    fil = {q: (q[0] not in legs and q[1] not in legs and not (j["tie"] and q[0] == "N")) for q in quads}
    for side in ("N", "S", "E", "W"):
        if side in legs:
            continue
        sg = 1 if side in ("N", "E") else -1
        if side in ("N", "S"):
            ln = Line("h", Y + sg * ROAD_HALF, sg)
            wq, eq = side + "W", side + "E"
            a = X - ROAD_HALF + RF if fil[wq] else net.ave[0]
            b = X + ROAD_HALF - RF if fil[eq] else net.ave[1]
            wa = X - ROAD_HALF - KERB_W if fil[wq] else net.ave[0]
            wb = X + ROAD_HALF + KERB_W if fil[eq] else net.ave[1]
            ba = X - ROAD_HALF - WALK1 if fil[wq] else net.ave[0]
            bb = X + ROAD_HALF + WALK1 if fil[eq] else net.ave[1]
        else:
            ln = Line("v", X + sg * ROAD_HALF, sg)
            sq_, nq = "S" + side, "N" + side
            a = Y - ROAD_HALF + RF if fil[sq_] else Y - HALF
            b = Y + ROAD_HALF - RF if fil[nq] else Y + HALF
            if j["tie"]:
                b = Y + ROAD_HALF                      # the return and the granite corner take over
            wa = Y - ROAD_HALF - WALK1 if fil[sq_] else Y - HALF
            wb = Y + ROAD_HALF + WALK1 if fil[nq] else Y + HALF
            ba, bb = Y - HALF, Y + HALF
        rr = ln.rect(min(wa, ba), max(wb, bb), 0.0, SIDEWALK)
        if not c.ok(rr, lv["q0"], sw, "junction %s %s side" % (j["name"], side)):
            continue
        ln.run(B, "kerb", c.m["kerb"], c.mat["granite"], a, b, sw)
        r = ln.rect(wa, wb, KERB_W, WALK1)
        B.box("walk_" + ln.o, c.mat["walk_" + ln.o], r[0], r[1], r[2], r[3], lv["bot"], sw)
        ln.run(B, "base_course", c.m["base_course"], c.mat["base"], ba, bb, sw, WALK1)
        n += 1
    for q in sorted(quads):
        if not fil[q]:
            continue
        sx = 1.0 if "E" in q else -1.0
        sy = 1.0 if "N" in q else -1.0
        fx, fy = X + sx * (ROAD_HALF - RF), Y + sy * (ROAD_HALF - RF)
        yaw = {(-1.0, 1.0): 0.0, (-1.0, -1.0): 90.0, (1.0, -1.0): 180.0, (1.0, 1.0): 270.0}[(sx, sy)]
        B.add("kerb_fillet", c.m["kerb_fillet"], c.mat["granite"], xform(fx, fy, sw, yaw))
        B.add("fillet_pad", c.m["fillet_pad"], c.mat["walk_h"], xform(fx, fy, sw, yaw))
        c.count("fillets")
    B.add("manhole", c.m["disc"], c.mat["iron"], xform(X + 560.0, Y - 560.0, lv["asph"] + 0.35, 23.0, 0.7, 0.7, 3.0),
          shadow=False)
    c.count("junctions")
    c.count("kerb returns and sides", n)
    return True


def build_markings(c, pieces):
    lv = c.lv
    z0, z1 = lv["asph"] - 0.2, lv["asph"] + 0.5
    n = 0

    def paint(mat_key, x0, x1, y0, y1):
        nonlocal n
        if c.on_asphalt(x0, x1, y0, y1):
            c.B.box("paint_" + mat_key, c.mat[mat_key], x0, x1, y0, y1, z0, z1, shadow=False)
            n += 1

    def along(ax, cc, u, w, a0, a1, mat, dashed=False):
        segs = []
        if dashed:
            s = a0
            while s + 300.0 <= a1:
                segs.append((s, s + 300.0))
                s += 900.0
        else:
            segs = [(a0, a1)]
        for s0, s1 in segs:
            r = wrect(ax, s0, s1, cc + u - w / 2, cc + u + w / 2)
            paint(mat, *r)

    for p in pieces:
        ax, cc = p["axis"], p["c"]
        a0, a1 = p["s0"], p["s1"]
        a0 += LINE_GAP if p["e0"][0] == "J" else (END_FOOT + RAMP_END + 300.0 if p["e0"][0] in ("E", "edge") else 0.0)
        a1 -= LINE_GAP if p["e1"][0] == "J" else (END_FOOT + RAMP_END + 300.0 if p["e1"][0] in ("E", "edge") else 0.0)
        if a1 - a0 < 600.0:
            continue
        o = "h" if ax == "x" else "v"
        xo = [x for sg in (-1, 1) for x in c.xos.get((o, round(cc + sg * ROAD_HALF, 1)), [])]
        for d in (-20.0, 20.0):
            along(ax, cc, d, 12.0, a0, a1, "yellow")
        for sg in (-1, 1):
            along(ax, cc, sg * LANE, 12.0, a0, a1, "white", dashed=True)
            along(ax, cc, sg * 2 * LANE, 15.0, a0, a1, "white")
            t = a0 + 300.0
            while t + 12.0 <= a1 - 300.0:                  # parking bay ticks across the parking lane
                if all(not (xa - 300.0 < t < xb + 300.0) for xa, xb in xo):
                    lo, hi = sorted((cc + sg * (2 * LANE + 8.0), cc + sg * (ROAD_HALF - GUT_W)))
                    paint("white", *wrect(ax, t, t + 12.0, lo, hi))
                t += 600.0
        c.count("marked pieces")
    for cr in c.cross:
        for b in cr["bars"] + [cr["stop"]]:
            paint("white", *b)
    # manholes: one in each piece, in the outer lane between the wheel paths
    for k, p in enumerate(pieces):
        mid = (p["s0"] + p["s1"]) / 2.0
        x, y = wpt(p["axis"], mid, p["c"] - 560.0)
        if c.on_asphalt(x - 36, x + 36, y - 36, y + 36):
            c.B.add("manhole", c.m["disc"], c.mat["iron"], xform(x, y, lv["asph"] + 0.35, (k * 47) % 360, 0.7, 0.7, 3.0),
                    shadow=False)
            c.count("manholes")
    log("markings: %d paint pieces (%d zebras), %d manholes" % (n, len(c.cross), c.st.get("manholes", 0)))


def street_lamp(c, x, y, dx, dy, sw, asph):
    """street_traffic.py's lamp: base plate, tapered pole, collar, curved arm, flat LED head over the road."""
    B, pole, lens = c.B, c.mat["pole"], c.mat["lens"]
    top = asph + LAMP_TOP
    yaw = math.degrees(math.atan2(dy, dx))
    B.box("lamp_base", pole, x - 38, x + 38, y - 38, y + 38, sw - 1.0, sw + 8.0)
    B.add("lamp_pole", c.m["pole"], pole, xform(x, y, (sw + top) / 2.0, 0.0, 15.0 / 50.0, 15.0 / 50.0,
                                                (top - sw) / 100.0))
    B.cyl("lamp_collar", pole, x, y, top - 90.0, top - 68.0, 11.5)
    pts = []
    for i in range(5):
        s = i / 4.0
        pts.append((x + dx * LAMP_REACH * s, y + dy * LAMP_REACH * s, top - 40.0 + 74.0 * (1.0 - (1.0 - s) ** 2)))
    for p0, p1 in zip(pts[:-1], pts[1:]):
        B.beam("lamp_arm", pole, p0, p1, 8.0, 9.0)
    hx, hy, hz = pts[-1]
    B.add("lamp_housing", CUBE, pole, xform(hx, hy, hz + 6.0, yaw, 1.50, 0.46, 0.14))
    B.add("lamp_lens", CUBE, lens, xform(hx, hy, hz - 1.5, yaw, 1.30, 0.34, 0.03), False)


def promenade_lamp(c, x, y, z):
    """A 4.5 m post-top lantern: square plinth, slim pole, flat round canopy with a glowing underside."""
    B, pole = c.B, c.mat["pole"]
    top = z + PLAMP_H
    B.box("plamp_plinth", pole, x - 20, x + 20, y - 20, y + 20, z - 1.0, z + 6.0)
    B.add("plamp_pole", c.m["pole"], pole, xform(x, y, (z + 6.0 + top) / 2.0, 0.0, 9.0 / 50.0, 9.0 / 50.0,
                                                 (top - z - 6.0) / 100.0))
    B.cyl("plamp_neck", pole, x, y, top - 2.0, top + 12.0, 4.0)
    B.cyl("plamp_cap", pole, x, y, top + 12.0, top + 18.0, 32.0)
    B.cyl("plamp_lens", c.mat["lens"], x, y, top + 10.0, top + 11.5, 28.0, shadow=False)


def place_lamp(c, kind, x, y, dx=0.0, dy=0.0, sw=None, asph=None):
    lv = c.lv
    sw = lv["sw"] if sw is None else sw
    asph = lv["asph"] if asph is None else asph
    h = LAMP_TOP + 30.0 if kind == "street" else PLAMP_H + 20.0
    if not c.ok((x - 40, x + 40, y - 40, y + 40), sw + 0.5, asph + h, "%s lamp at %.0f,%.0f" % (kind, x, y),
                margin=20.0):
        return False
    if kind == "street":
        street_lamp(c, x, y, dx, dy, sw, asph)
    else:
        promenade_lamp(c, x, y, sw)
    c.clear.claim(x - 40, x + 40, y - 40, y + 40, sw, asph + h)
    c.lamps.append((round(x, 1), round(y, 1), kind))
    return True


def build_street_lamps(c, pieces):
    n = 0
    for p in pieces:
        ax, cc = p["axis"], p["c"]
        a0 = p["s0"] + (LINE_GAP if p["e0"][0] == "J" else (END_FOOT + RAMP_END + 300.0 if p["e0"][0] in ("E", "edge")
                                                            else 500.0))
        a1 = p["s1"] - (LINE_GAP if p["e1"][0] == "J" else (END_FOOT + RAMP_END + 300.0 if p["e1"][0] in ("E", "edge")
                                                            else 500.0))
        if a1 - a0 < 300.0:
            continue
        for sg in (-1, 1):
            ln = side_line(ax, cc, sg)
            holes = [(d - DROP_SPAN - 100.0, d + DROP_SPAN + 100.0) for d in c.drops.get((ln.o, round(ln.F, 1)), [])]
            holes += [(xa - 150.0, xb + 150.0) for xa, xb in c.xos.get((ln.o, round(ln.F, 1)), [])]
            for q0, q1 in cut(a0, a1, holes):
                for s in spread(q0, q1):
                    x, y = ln.at(s, LAMP_IN)
                    d = (0.0, -float(sg)) if ax == "x" else (-float(sg), 0.0)
                    n += place_lamp(c, "street", x, y, d[0], d[1])
    log("street lamps: %d" % n)


# ------------------------------------------------------------------ bridges
def bridge_pieces(br):
    """Along-positions of the bridge's pieces (PIECE long, ends snapped to the deck and nav edges)."""
    cuts = {br["sa"], br["sb"], br["deck"][0], br["deck"][1]}
    if br["nav"]:
        cuts |= {br["nav"][0], br["nav"][1], (br["nav"][0] + br["nav"][1]) / 2.0}
    out = []
    marks = sorted(x for x in cuts if br["sa"] <= x <= br["sb"])
    for a, b in zip(marks[:-1], marks[1:]):
        n = max(1, int(math.ceil((b - a) / PIECE)))
        for i in range(n):
            out.append((a + (b - a) * i / n, a + (b - a) * (i + 1) / n))
    return out


def ground_under(br, s0, s1):
    """The lowest traced ground under a stretch of a bridge (None where only water or nothing was hit)."""
    zs = [g for s, g, deck in br["ground"] if s0 - STEP / 2 <= s <= s1 + STEP / 2 and g is not None and not deck]
    return min(zs) if zs else None


def bridge_piers(br):
    """Along-positions of the plain piers under the deck (spans up to PIER_MAX; none under the bascule span)."""
    wa, wb = br["deck"]
    spans = [(wa, wb)]
    if br["nav"]:
        n0, n1 = br["nav"]
        spans = [(wa, n0 - NAV_PIER), (n1 + NAV_PIER, wb)]
    piers = []
    for a, b in spans:
        if b - a < 1.0:
            continue
        n = int(math.ceil((b - a) / PIER_MAX))
        piers += [a + (b - a) * i / n for i in range(1, n)]
    return piers


CABIN_U = (HALF + 60.0, HALF + 340.0)     # the control cabin, outboard of the deck on the first bascule pier


def bridge_substructure(br):
    """(what, x0, x1, y0, y1, z0, z1) of everything build_bridge puts under or beside the deck: pier caps and
    columns down to the bed, the bascule piers and their cutwaters (wider than the deck) and the control cabin
    outboard. The preflight checks these as well as the deck."""
    ax, cc = br["axis"], br["c"]
    bed = WATER_Z - BED_D
    out = []
    for s in bridge_piers(br):
        soff = bridge_z(br, s) - DECK_T
        out.append(("pier cap at %.0f" % s,) + wrect(ax, s - 60.0, s + 60.0, cc - HALF + 100.0, cc + HALF - 100.0) +
                   (soff - 60.0, soff))
        for u in (-900.0, 0.0, 900.0):
            out.append(("pier at %.0f" % s,) + wrect(ax, s - 45.0, s + 45.0, cc + u - 45.0, cc + u + 45.0) +
                       (bed, soff - 60.0))
    if br["nav"]:
        n0, n1 = br["nav"]
        for k, s in enumerate((n0 - NAV_PIER / 2, n1 + NAV_PIER / 2)):
            soff = bridge_z(br, s) - DECK_T
            out.append(("bascule pier at %.0f" % s,) + wrect(ax, s - NAV_PIER / 2, s + NAV_PIER / 2,
                                                              cc - HALF - 200.0, cc + HALF + 200.0) + (bed, soff))
            for sg in (-1, 1):
                u = cc + sg * (HALF + 200.0)
                out.append(("cutwater at %.0f" % s,) + wrect(ax, s - NAV_PIER / 2, s + NAV_PIER / 2,
                                                             u - NAV_PIER / 2, u + NAV_PIER / 2) + (bed, soff))
            if k == 0:
                zf = bridge_z(br, s) + 15.0
                u0, u1 = CABIN_U
                h = max(NAV_PIER / 2, 140.0)                         # plinth, glass and roof together
                out.append(("control cabin",) + wrect(ax, s - h, s + h, cc + u0 - 60.0, cc + u1) + (soff, zf + 268.0))
    return out


def bridge_volume_ok(clear, br):
    """The bridge's deck and fill volume, piece by piece, then its piers, bascule piers, cutwaters and control cabin,
    against everything in the level. Any one blocked rejects the bridge (the caller logs why)."""
    ax, cc = br["axis"], br["c"]
    for what, x0, x1, y0, y1, z0, z1 in bridge_substructure(br):
        why = clear.blocked_by(x0, x1, y0, y1, z0, z1, margin=0.0)
        if why:
            return False, "%s blocked by %s" % (what, why)
    for s0, s1 in bridge_pieces(br):
        z = max(bridge_z(br, s0), bridge_z(br, s1))
        zl = min(bridge_z(br, s0), bridge_z(br, s1))
        over_water = br["deck"][0] - 1.0 <= (s0 + s1) / 2 <= br["deck"][1] + 1.0
        zb = zl - DECK_T - 25.0 if over_water else (ground_under(br, s0, s1) or GZ) + 0.5
        r = wrect(ax, s0, s1, cc - HALF, cc + HALF)
        why = clear.blocked_by(r[0], r[1], r[2], r[3], zb, z + RAIL_H + 30.0, margin=0.0)
        if why:
            return False, "deck at %.0f..%.0f blocked by %s" % (s0, s1, why)
    return True, ""


def build_bridge(c, br):
    B = c.B
    ax, cc = br["axis"], br["c"]
    conc, gran, walk = c.mat["concrete"], c.mat["granite"], c.mat["walk_h" if ax == "x" else "walk_v"]
    glass, steel, led = c.mat["glass"], c.mat["steel"], c.mat["led"]
    wa, wb = br["deck"]
    for s0, s1 in bridge_pieces(br):
        z0, z1 = bridge_z(br, s0), bridge_z(br, s1)
        over_water = wa - 1.0 <= (s0 + s1) / 2 <= wb + 1.0
        gmin = ground_under(br, s0, s1)
        base = (gmin if gmin is not None else GZ) - 10.0
        drop = max(z0, z1) - base                               # fill depth under the road top on land

        def wl(key, mat, u, width, top_off, thick, shadow=True):
            pa, pb = wpt(ax, s0, cc + u), wpt(ax, s1, cc + u)
            B.wedge(key, mat, pa[0], pa[1], z0 + top_off, pb[0], pb[1], z1 + top_off, width, thick, shadow)

        wl("bridge_asphalt", c.mat["asph"], 0.0, 2 * ROAD_HALF, 0.0, 8.0)
        for sg in (-1, 1):
            wl("bridge_kerb", gran, sg * (ROAD_HALF + KERB_W / 2), KERB_W, 15.0, 23.0)
            wl("bridge_walk", walk, sg * (ROAD_HALF + KERB_W + (SIDEWALK - KERB_W - EDGE_W) / 2),
               SIDEWALK - KERB_W - EDGE_W, 15.0, 23.0)
            # the edge beam (fascia) on water, a retaining wall down to the ground on land
            wl("bridge_fascia", conc, sg * (HALF - EDGE_W / 2), EDGE_W, 25.0,
               25.0 + FASCIA_DOWN if over_water else drop + 25.0)
            wl("bridge_glass", glass, sg * (HALF - EDGE_W / 2), 2.0, 25.0 + RAIL_H, RAIL_H - 1.0, shadow=False)
            wl("bridge_rail", steel, sg * (HALF - EDGE_W / 2), 6.0, 25.0 + RAIL_H + 5.0, 5.0)
            wl("bridge_led", led, sg * (HALF - EDGE_W / 2 - 4.5), 3.0, 25.0 + RAIL_H - 1.0, 1.5, shadow=False)
        if over_water:
            wl("bridge_deck", conc, 0.0, 2 * (HALF - EDGE_W), -8.0, DECK_T - 8.0)
        else:
            wl("bridge_fill", conc, 0.0, 2 * (HALF - EDGE_W), -8.0, max(drop - 8.0, 10.0))
        # markings carried over (thin wedges on the slope)
        for u, w, mat in ((-20.0, 12.0, "yellow"), (20.0, 12.0, "yellow"), (-2 * LANE, 15.0, "white"),
                          (2 * LANE, 15.0, "white")):
            wl("bridge_paint_" + mat, c.mat[mat], u, w, 0.5, 0.7, False)
        # dashed lane lines, downtown's 3 m in every 9, cut at the piece ends so each dash lies on its piece's face
        d = br["sa"] + 900.0 * math.floor((s0 - br["sa"]) / 900.0)
        while d < s1:
            t0, t1 = max(d, s0), min(d + 300.0, s1)
            if t1 - t0 > 1.0:
                za = z0 + (z1 - z0) * (t0 - s0) / (s1 - s0)
                zb = z0 + (z1 - z0) * (t1 - s0) / (s1 - s0)
                for u in (-LANE, LANE):
                    pa, pb = wpt(ax, t0, cc + u), wpt(ax, t1, cc + u)
                    B.wedge("bridge_paint_white", c.mat["white"], pa[0], pa[1], za + 0.5, pb[0], pb[1], zb + 0.5,
                            12.0, 0.7, False)
            d += 900.0
    # piers under the deck (spans up to PIER_MAX; none under the bascule span)
    piers = bridge_piers(br)
    bed = WATER_Z - BED_D
    for s in piers:
        soff = bridge_z(br, s) - DECK_T
        cap = wrect(ax, s - 60.0, s + 60.0, cc - HALF + 100.0, cc + HALF - 100.0)
        B.box("bridge_pier_cap", conc, cap[0], cap[1], cap[2], cap[3], soff - 60.0, soff)
        for u in (-900.0, 0.0, 900.0):
            x, y = wpt(ax, s, cc + u)
            B.cyl("bridge_pier", conc, x, y, bed, soff - 60.0, 45.0)
    if br["nav"]:
        n0, n1 = br["nav"]
        for k, s in enumerate((n0 - NAV_PIER / 2, n1 + NAV_PIER / 2)):
            soff = bridge_z(br, s) - DECK_T
            r = wrect(ax, s - NAV_PIER / 2, s + NAV_PIER / 2, cc - HALF - 200.0, cc + HALF + 200.0)
            B.box("bridge_nav_pier", conc, r[0], r[1], r[2], r[3], bed, soff)
            for sg in (-1, 1):                                       # rounded cutwaters toward the current
                x, y = wpt(ax, s, cc + sg * (HALF + 200.0))
                B.cyl("bridge_cutwater", conc, x, y, bed, soff - 0.5, NAV_PIER / 2)   # top under the pier's
            if k == 0:                                               # the control cabin, outboard on this pier
                zf = bridge_z(br, s) + 15.0
                u0, u1 = CABIN_U
                plinth = wrect(ax, s - NAV_PIER / 2, s + NAV_PIER / 2, cc + u0 - 60.0, cc + u1)
                B.box("bridge_cabin_plinth", conc, plinth[0], plinth[1], plinth[2], plinth[3], soff, zf)
                cab = wrect(ax, s - 120.0, s + 120.0, cc + u0, cc + u1 - 20.0)
                B.box("bridge_cabin_glass", glass, cab[0], cab[1], cab[2], cab[3], zf, zf + 250.0, shadow=False)
                core = wrect(ax, s - 110.0, s + 110.0, cc + u0 + 10.0, cc + u1 - 30.0)
                B.box("bridge_cabin_light", c.mat["cabin"], core[0], core[1], core[2], core[3], zf + 240.0, zf + 244.0,
                      shadow=False)
                roof = wrect(ax, s - 140.0, s + 140.0, cc + u0 - 20.0, cc + u1)
                B.box("bridge_cabin_roof", conc, roof[0], roof[1], roof[2], roof[3], zf + 250.0, zf + 268.0)
        # steel leaf joints across the deck at the bascule's heels and its middle
        for s in (n0, (n0 + n1) / 2, n1):
            z = bridge_z(br, s)
            r = wrect(ax, s - 10.0, s + 10.0, cc - ROAD_HALF, cc + ROAD_HALF)
            B.box("bridge_joint", steel, r[0], r[1], r[2], r[3], z - 0.4, z + 1.0, shadow=False)
            for sg in (-1, 1):
                r = wrect(ax, s - 10.0, s + 10.0, cc + sg * (ROAD_HALF + KERB_W), cc + sg * (HALF - EDGE_W))
                B.box("bridge_joint", steel, r[0], r[1], r[2], r[3], z + 15.0 - 0.4, z + 16.0, shadow=False)
    # lamps on both footways, heads over the road
    nl = 0
    for s in spread(br["sa"] + 600.0, br["sb"] - 600.0):
        if br["nav"] and br["nav"][0] - 200.0 < s < br["nav"][1] + 200.0:
            continue
        zr = bridge_z(br, s)
        for sg in (-1, 1):
            x, y = wpt(ax, s, cc + sg * (ROAD_HALF + LAMP_IN))
            d = (0.0, -float(sg)) if ax == "x" else (-float(sg), 0.0)
            nl += place_lamp(c, "street", x, y, d[0], d[1], sw=zr + 15.0, asph=zr)
    # claim the bridge (inset 10 cm, so the street, lots and walks that butt it still pass their own checks)
    r = wrect(ax, br["sa"] + 10.0, br["sb"] - 10.0, cc - HALF + 10.0, cc + HALF - 10.0)
    c.clear.claim(r[0], r[1], r[2], r[3], WATER_Z - BED_D, br["asph"] + br["rise"] + 25.0 + RAIL_H + 5.0)
    for _what, x0, x1, y0, y1, z0, z1 in bridge_substructure(br):    # the bascule piers, cutwaters and cabin
        c.clear.claim(x0, x1, y0, y1, z0, z1)                         # stand outside the deck's claim
    c.count("bridges")
    log("bridge on %s: %.0f..%.0f, deck over the water %.0f..%.0f, top %.1f (%.0f %% ramps, %.0f m long), %d piers%s, "
        "%d lamps" % (br["name"], br["sa"], br["sb"], wa, wb, br["asph"] + br["rise"], 100 * br["g"], br["lr"] / 100.0,
                      len(piers), " plus the bascule's two at %.0f..%.0f" % br["nav"] if br["nav"] else ", no bascule",
                      nl))


# ------------------------------------------------------------------ blocks, walks and promenades
def plan_blocks(net, m, pieces):
    blocks, notes = [], []
    for name, x0, x1, y0, y1, faces in net.nominal_blocks():
        if x1 - x0 < 500.0 or y1 - y0 < 500.0:
            continue
        r, sides = trim_block(m, (x0, x1, y0, y1))
        if r is None:
            notes.append("block %s: not laid (%s)" % (name, sides))
            continue
        if (r[1] - r[0]) < 1500.0 or (r[3] - r[2]) < 1500.0 or (r[1] - r[0]) * (r[3] - r[2]) < 2000.0 * 2000.0:
            notes.append("block %s: %.0f x %.0f m%s, too small for a plot: left as open ground" % (
                name, (r[1] - r[0]) / 100.0, (r[3] - r[2]) / 100.0, " once clear of the channel" if sides else ""))
            continue
        f = dict(faces)
        for s in sides:
            f[s] = "promenade (channel)"
        for s, v in (("N", r[3] < y1 - 0.5), ("S", r[2] > y0 + 0.5), ("E", r[1] < x1 - 0.5), ("W", r[0] > x0 + 0.5)):
            if v and s not in sides:
                f[s] = "open ground (trimmed for a hill)"
        kind = "strip" if name in ("WN", "EN", "S") else ("narrow" if min(r[1] - r[0], r[3] - r[2]) < 2500.0 else "block")
        blocks.append({"name": name, "rect": r, "faces": f, "kind": kind, "water_sides": sorted(sides)})
    return blocks, notes


def block_cover(net, blocks, pieces, juncs, walks):
    """What each block side actually adjoins, once the streets, junctions and west walk are laid: b["open"][side]
    is the stretches with no sidewalk, junction corner, job 42's stub sidewalk, walk or promenade beside them
    (they get the granite lot edge). Before Dec 12 this was one yes/no per side and took the whole x 21500 line as
    walk, so strip S had a raw side under the walk's end and E1 had a granite edge all along Gate Avenue's
    sidewalk."""
    for b in blocks:
        x0, x1, y0, y1 = b["rect"]
        opn = {}
        for s, (o, F, a0, a1) in {"N": ("h", y1, x0, x1), "S": ("h", y0, x0, x1), "E": ("v", x1, y0, y1),
                                  "W": ("v", x0, y0, y1)}.items():
            got = []
            for p in pieces:
                if (o == "h") != (p["axis"] == "x"):
                    continue
                for sg in (-1, 1):
                    if abs(p["c"] + sg * HALF - F) < 0.5:
                        got.append((p["s0"], p["s1"]))
            for j in juncs:                              # a junction's corner sidewalks reach its square's edges
                jx0, jx1, jy0, jy1 = net.junction_square(j["k"])
                if o == "v" and (abs(F - jx0) < 0.5 or abs(F - jx1) < 0.5):
                    got.append((jy0, jy1))
                if o == "h" and (abs(F - jy0) < 0.5 or abs(F - jy1) < 0.5):
                    got.append((jx0, jx1))
            if o == "v" and net.tie:                     # job 42's stub: its sidewalks run up WN's and EN's sides
                for tx in (net.ave_x - net.tie_rh - SIDEWALK, net.ave_x + net.tie_rh + SIDEWALK):
                    if abs(F - tx) < 0.5:
                        got.append((net.end_y, LOT[3]))
            if o == "v" and abs(F - net.xw) < 0.5:
                got += list(walks)                       # the west walk, where it was laid
            if s in b["water_sides"]:
                got.append((a0, a1))                     # the promenade
            opn[s] = cut(a0, a1, got)
        b["open"] = opn
        b["covered"] = {s: not v for s, v in opn.items()}
        if b["faces"].get("W") == "west walk" and opn["W"]:
            b["faces"]["W"] = "open ground (no west walk here)" if opn["W"] == [(y0, y1)] else \
                "west walk, open ground at y %s" % ", ".join("%.0f..%.0f" % iv for iv in opn["W"])


def promenades(blocks):
    out = []
    for b in blocks:
        x0, x1, y0, y1 = b["rect"]
        for s in b["water_sides"]:
            r = {"N": (x0, x1, y1, y1 + 600.0), "S": (x0, x1, y0 - 600.0, y0),
                 "E": (x1, x1 + 600.0, y0, y1), "W": (x0 - 600.0, x0, y0, y1)}[s]
            out.append({"block": b["name"], "side": s, "rect": r})
    return out


def build_blocks(c, blocks):
    lv, B = c.lv, c.B
    placed = []
    for b in blocks:
        x0, x1, y0, y1 = b["rect"]
        if not c.ok(b["rect"], lv["q0"], lv["lot"], "lot %s" % b["name"]):
            continue
        placed.append(b)
        opn = b["open"]
        ix0 = x0 + (EDGE_W if opn["W"] else 0.0)
        ix1 = x1 - (EDGE_W if opn["E"] else 0.0)
        iy0 = y0 + (EDGE_W if opn["S"] else 0.0)
        iy1 = y1 - (EDGE_W if opn["N"] else 0.0)
        B.box("lot", c.mat["lot"], ix0, ix1, iy0, iy1, lv["bot"], lv["lot"])
        # granite edges only along the stretches that meet open ground; the rest of that side's edge strip is lot
        for s, (o, u0, u1, a0, a1) in (("W", ("v", x0, ix0, y0, y1)), ("E", ("v", ix1, x1, y0, y1)),
                                       ("S", ("h", y0, iy0, ix0, ix1)), ("N", ("h", iy1, y1, ix0, ix1))):
            if not opn[s] or u1 - u0 < 0.5:
                continue
            ivs = [(max(a0, p), min(a1, q)) for p, q in opn[s] if min(a1, q) - max(a0, p) > 0.5]
            for (p, q), mk, key in [(iv, "granite", "lot_edge") for iv in ivs] + \
                                   [(iv, "lot", "lot") for iv in cut(a0, a1, ivs)]:
                r = (u0, u1, p, q) if o == "v" else (p, q, u0, u1)
                B.box(key, c.mat[mk], r[0], r[1], r[2], r[3], lv["bot"], lv["lot"])
    log("lots: %d of %d laid" % (len(placed), len(blocks)))
    return placed


def build_promenades(c, proms):
    lv, B = c.lv, c.B
    sw = lv["sw"]
    placed = []
    for pr in proms:
        x0, x1, y0, y1 = pr["rect"]
        if not c.ok(pr["rect"], lv["q0"], sw, "promenade by block %s" % pr["block"]):
            continue
        placed.append(pr)
        s = pr["side"]
        out = {"N": (x0, x1, y1 - EDGE_W, y1), "S": (x0, x1, y0, y0 + EDGE_W),
               "E": (x1 - EDGE_W, x1, y0, y1), "W": (x0, x0 + EDGE_W, y0, y1)}[s]
        inner = {"N": (x0, x1, y0, y1 - EDGE_W), "S": (x0, x1, y0 + EDGE_W, y1),
                 "E": (x0, x1 - EDGE_W, y0, y1), "W": (x0 + EDGE_W, x1, y0, y1)}[s]
        B.box("pavers", c.mat["pavers"], inner[0], inner[1], inner[2], inner[3], lv["bot"], sw)
        B.box("prom_edge", c.mat["granite"], out[0], out[1], out[2], out[3], lv["bot"], lv["quay"])
        if lv["quay"] > sw + 1.0:
            c.count("quay walls")
        if s in ("N", "S"):
            y = out[2] - 110.0 if s == "N" else out[3] + 110.0
            for x in spread(x0 + 400.0, x1 - 400.0):
                place_lamp(c, "promenade", x, y)
        else:
            x = out[0] - 110.0 if s == "E" else out[1] + 110.0
            for y in spread(y0 + 400.0, y1 - 400.0):
                place_lamp(c, "promenade", x, y)
    log("promenades: %d of %d" % (len(placed), len(proms)))
    return placed


def plan_west_walk(net, m):
    """Dry stretches of the west walk (x 21000..21500), the whole River Walk side of the lot (strip S's west face
    is the walk too: up to Dec 12 it stopped at the southern-most street and left that face raw)."""
    y_lo = LOT[2]
    prof = m.band("y", (LOT[0] + net.xw) / 2.0, (net.xw - LOT[0]) / 2.0, y_lo, LOT[3])
    runs, cur = [], None
    for s, st, _d, _g in prof:
        if st == "D":
            cur = [s, s] if cur is None else [cur[0], s]
        else:
            if cur:
                runs.append(cur)
            cur = None
    if cur:
        runs.append(cur)
    out = []
    for a, b in runs:
        a0 = y_lo if abs(a - prof[0][0]) < 1.0 else a + STEP / 2.0
        b1 = LOT[3] if abs(b - prof[-1][0]) < 1.0 else b - STEP / 2.0
        if b1 - a0 >= 1000.0:
            out.append((a0, b1))
    return out


def build_west_walk(c, runs):
    lv, B, net = c.lv, c.B, c.net
    sw = lv["sw"]
    laid = []
    for a, b in runs:
        r = (LOT[0], net.xw, a, b)
        if not c.ok(r, lv["q0"], sw, "west walk %.0f..%.0f" % (a, b)):
            continue
        laid.append((a, b))
        B.box("pavers", c.mat["pavers"], LOT[0] + EDGE_W, net.xw, a + EDGE_W, b - EDGE_W, lv["bot"], sw)
        B.box("walk_edge", c.mat["granite"], LOT[0], LOT[0] + EDGE_W, a, b, lv["bot"], sw)
        B.box("walk_edge", c.mat["granite"], LOT[0] + EDGE_W, net.xw, a, a + EDGE_W, lv["bot"], sw)
        B.box("walk_edge", c.mat["granite"], LOT[0] + EDGE_W, net.xw, b - EDGE_W, b, lv["bot"], sw)
        for y in spread(a + 400.0, b - 400.0):
            place_lamp(c, "promenade", LOT[0] + 110.0, y)
    log("west walk: %d of %d stretches" % (len(laid), len(runs)))
    return laid


# ------------------------------------------------------------------ the JSON for job 49
def plan_json(net, lv, tie, channel, pieces, bridges, juncs, blocks, proms, walks, drives, cross, lamps, notes):
    return {
        "job": "bayx_south_streets",
        "written_by": "the run in the editor (measured heights, everything as placed)",
        "units": "cm; rectangles are x0, x1, y0, y1; +y north (toward the bay)",
        "lot": {"x0": LOT[0], "x1": LOT[1], "y0": LOT[2], "y1": LOT[3],
                "note": "bay_ground_south east of x 21000; the River Walk (district_plan.RW_SITE) ends at x 20000"},
        "levels": {"ground": round(lv["ground"], 2), "asphalt_top": round(lv["asph"], 2),
                   "sidewalk_top": round(lv["sw"], 2), "lot_top": round(lv["lot"], 2), "water": round(WATER_Z, 2),
                   "quay_top": round(lv["quay"], 2),
                   "note": "water measured by the scan; over the sidewalks the promenades and the raised ends at "
                           "the channel get granite quay walls QUAY_FREE over it. Job 41's banks must still stand "
                           "over the water, or the water shows over the open ground between bank and quay."},
        "blocks": [{"name": b["name"], "x0": b["rect"][0], "x1": b["rect"][1], "y0": b["rect"][2], "y1": b["rect"][3],
                    "z": round(lv["lot"], 2), "kind": b["kind"], "faces": b["faces"]} for b in blocks],
        "blocks_note": "kind block: a full block; narrow: under 25 m deep (the plots east of Gate Avenue); strip: "
                       "the shore strips either side of job 42's stub and the strip south of the last street. Keep "
                       "3 m inside every block line, as on the east pad.",
        "streets": [{"name": p["name"], "axis": p["axis"], "rect": list(wrect(p["axis"], p["s0"], p["s1"], p["c"] - HALF,
                                                                            p["c"] + HALF)),
                     "carriageway": list(wrect(p["axis"], p["s0"], p["s1"], p["c"] - ROAD_HALF, p["c"] + ROAD_HALF)),
                     "ends": [p["e0"][0], p["e1"][0]]} for p in pieces],
        "streets_note": "ends: J junction, E raised end with bollards (at a bank or a hill), edge raised end at the "
                        "west walk, B a bridge abutment. Section: 20 m carriageway (two lanes "
                        "each way plus parking), 5 m sidewalks.",
        "junctions": [{"name": "%s x Gate Avenue" % j["name"], "rect": list(net.junction_square(j["k"])),
                       "legs": j["legs"], "tie_to_job_42": j["tie"]} for j in juncs],
        "crossings": [list(cr["rect"]) for cr in cross],
        "bridges": [{"street": br["name"], "rect": list(wrect(br["axis"], br["sa"], br["sb"], br["c"] - HALF,
                                                              br["c"] + HALF)),
                     "deck_over_water": list(br["deck"]), "deck_top": round(br["asph"] + br["rise"], 2),
                     "grade": br["g"], "bascule_span": list(br["nav"]) if br["nav"] else None} for br in bridges],
        "driveways": [{"block": d["block"], "street": d["street"],
                       "rect": list(wrect("x" if d["orient"] == "h" else "y", d["a0"], d["a1"], d["kerb"],
                                          d["kerb"] + d["sg"] * SIDEWALK))} for d in drives],
        "driveways_note": "vehicle crossovers in the kerb (8 m), one per block where a cross street allows: put the "
                          "block's garage or service entry behind it. Keep cars, trees and furniture off them.",
        "promenades": [{"block": pr["block"], "side": pr["side"], "rect": list(pr["rect"])} for pr in proms],
        "west_walk": [[LOT[0], net.xw, a, b] for a, b in walks],
        "channel": channel,
        "tie": {"from_job_42": tie is not None, "gate_avenue_carriageway": list(tie["carriageway"]) if tie else None,
                "stub_end_y": tie["end_y"] if tie else None,
                "note": "job 42's Gate Avenue stub is Tidewater Street's north leg (no zebra on it: it is job 42's)"},
        "lamps": [[x, y, k] for x, y, k in lamps],
        "lamps_note": "street lamps stand 70 cm in from the kerb face with the head over the road; promenade "
                      "lanterns are 4.5 m posts. Street trees go between them (job 49).",
        "notes": notes,
    }


def write_json(data):
    with open(JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)
    log("blocks json: %s (%d blocks, %d street pieces, %d bridges, %d lamps)" % (
        JSON_PATH, len(data["blocks"]), len(data["streets"]), len(data["bridges"]), len(data["lamps"])))


# ------------------------------------------------------------------ run
def run():
    global WATER_Z
    import city_clear as CC
    acts = EAS.get_all_level_actors()
    mine = [a for a in acts if a.get_actor_label().startswith(P)]
    labels = {a.get_actor_label() for a in acts}
    job41 = any(lb.startswith(INLET_PREFIX) for lb in labels) or os.path.exists(INLET_LOG)
    log("job 41's inlet: %s" % ("in (inletx_ actors or bay_inlet.txt found)" if job41 else
                                "no sign of it (no inletx_ actors, no bay_inlet.txt)"))
    tie = tie_info()
    stub = GATE_STUB_LABEL in labels
    log("job 42's Gate Avenue: %s; carriageway x %.0f..%.0f, stub ends y %.0f, asphalt %.2f; stub actor %s" % (
        tie["source"], tie["carriageway"][0], tie["carriageway"][1], tie["end_y"], tie["asph"],
        "found" if stub else "NOT found"))
    if not (stub and tie.get("listed")):
        log("no Gate Avenue stub to tie to: Tidewater Street's junction gets no north leg")
        tie_use = None
    else:
        tie_use = tie

    # one scan of the level for the clear-spot checks (it leaves my own prefix out) and the lot trace
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    m = scan_lot(clear)
    gz = ground_height(m)
    if gz is None or abs(gz - GZ) > GZ_TOL:
        log("REFUSED: the lot's dry ground is at %s, not the ground plane's %.1f; nothing destroyed, built or "
            "written" % ("nothing" if gz is None else "%.1f" % gz, GZ))
        return
    WATER_Z, n_w = water_level(m)
    log("water level %.1f (%s)" % (WATER_Z, "the median of %d water samples" % n_w if n_w else
                                   "the plan's: the scan hit no water"))
    lot_cells = list(m.cells(*LOT))
    wet_frac = sum(1 for ij in lot_cells if m.wet(ij)) / float(max(1, len(lot_cells)))
    channel = find_channel(m)
    if channel is None and not job41:
        log("REFUSED: no channel on the lot (no wet area of at least 30 x 60 m) and job 41 has not run; this job "
            "waits for the inlet. Nothing destroyed, built or written.")
        return
    if wet_frac > WET_MAX:
        log("REFUSED: %.0f %% of the lot reads as water or no ground; too little dry land for a grid. Nothing "
            "destroyed, built or written." % (100 * wet_frac))
        return
    if channel is None:
        on_lot = []
        for a in EAS.get_all_level_actors():
            lb = a.get_actor_label()
            if lb.startswith(INLET_PREFIX) or "inlet" in lb.lower() or "water" in lb.lower():
                o, e = a.get_actor_bounds(False)[:2]
                if o.x - e.x < LOT[1] and LOT[0] < o.x + e.x and o.y - e.y < LOT[3] and LOT[2] < o.y + e.y:
                    on_lot.append(a.get_actor_label())
        if on_lot:
            log("REFUSED: %s stand on the lot but the scan found no channel (job 41's water may have no "
                "collision over a ground plane that still covers it). Nothing destroyed, built or written." %
                ", ".join(sorted(on_lot)[:6]))
            return
        log("job 41 has run but its channel is not on this lot: the grid is laid with no bridges")
    else:
        e = channel["extent"]
        log("channel: %d wet samples, x %.0f..%.0f, y %.0f..%.0f (%.0f %% of the lot wet)%s" % (
            channel["cells"], e[0], e[1], e[2], e[3], 100 * wet_frac,
            "" if job41 else "; NOTE: no sign of job 41, check this is its inlet"))

    for a in mine:
        EAS.destroy_actor(a)
    log("destroyed %d old %s* actors (only my own; the clear-spot scan left them out already)" % (len(mine), P))

    asph = tie["asph"] if abs(tie["asph"] - (gz + GROUND_ASPH)) <= 3.0 else gz + GROUND_ASPH
    lv = levels(gz, asph, WATER_Z)
    log("levels: ground %.2f, asphalt %.2f, sidewalk %.2f, lot %.2f, water %.2f, quay top %.2f" % (
        gz, lv["asph"], lv["sw"], lv["lot"], lv["water"], lv["quay"]))
    if channel is not None and lv["water"] > lv["sw"]:
        log("NOTE: the water stands %.0f cm over the sidewalks: quay walls on the promenades and the raised ends at "
            "the channel; job 41's banks must stand over the water too, or it shows over the open ground by the "
            "bank" % (lv["water"] - lv["sw"]))
    meshes, mats = load_assets()
    net = Net(tie_use)
    log("rows: %s; Gate Avenue on x %.0f" % (", ".join("%s y %.0f" % r for r in net.rows), net.ave_x))
    pieces, bridges, juncs, notes = plan_network(net, m, lv["asph"], lambda br: bridge_volume_ok(clear, br),
                                                 channel=True)
    for n_ in notes:
        log(n_)
    log("plan: %d street pieces, %d junctions, %d bridges" % (len(pieces), len(juncs), len(bridges)))
    c = Ctx(Batch(), clear, meshes, mats, lv, net)
    c.mask = m
    c.cross = plan_crossings(net, juncs)
    for cr in c.cross:
        for o, F, along in cr["drops"]:
            c.drops.setdefault((o, round(F, 1)), []).append(along)
    blocks, bnotes = plan_blocks(net, m, pieces)
    for n_ in bnotes:
        log(n_)
    drives = plan_driveways(net, pieces, blocks, c.cross)
    for d in drives:
        c.xos.setdefault((d["orient"], round(d["kerb"], 1)), []).append((d["a0"], d["a1"]))
    for br in bridges:
        build_bridge(c, br)
    built = []
    for p in pieces:
        if build_piece(c, juncs, p):
            built.append(p)
    juncs_built = [j for j in juncs if build_junction(c, j)]
    kept = {j["k"] for j in juncs_built}
    c.cross = [cr for cr in c.cross if cr["k"] in kept]   # no zebra at a junction that wasn't laid
    build_markings(c, built)
    build_street_lamps(c, built)
    walks = build_west_walk(c, plan_west_walk(net, m))
    block_cover(net, blocks, built, juncs_built, walks)
    proms = build_promenades(c, promenades(blocks))
    blocks = build_blocks(c, blocks)
    c.B.flush()
    # the JSON says "everything as placed": only what passed its clear-spot check goes in
    cross = [cr for cr in c.cross if c.on_asphalt(*cr["rect"])]
    drives = [d for d in drives if any(
        (p["axis"] == "x") == (d["orient"] == "h") and any(abs(p["c"] + sg * ROAD_HALF - d["kerb"]) < 0.5
                                                            for sg in (-1, 1))
        and p["s0"] <= d["a0"] and d["a1"] <= p["s1"] for p in built)]
    log("counts: " + ", ".join("%s %d" % kv for kv in sorted(c.st.items())))
    write_json(plan_json(net, lv, tie_use, channel, built, bridges, juncs_built, blocks, proms, walks, drives, cross,
                         c.lamps, notes + bnotes))
    log("skipped %d spots that were not clear" % clear.skipped)


if unreal is not None:
    try:
        run()
    except Exception as e:  # noqa: BLE001
        log("FAILED: %s\n%s" % (e, traceback.format_exc()[-1800:]))
    try:
        with open(LOG_PATH, "w", encoding="utf-8") as _f:
            _f.write("\n".join(L))
    except Exception:  # noqa: BLE001
        pass
