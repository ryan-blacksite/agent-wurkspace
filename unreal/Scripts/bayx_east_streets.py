"""bayx_east_streets: job 42 of the office swarm. The east pad across the bay (the Neon District): hide the old blocky
towers, lay a real street grid, and hand its blocks to jobs 43, 44, 69, 70 and 71.

SWARM.md job 42, word for word:
    "Hide `bay_b1000`-`bay_b1022` (log each label; stop with an error if none are found on the first run). Then lay a
    street grid on the east pad: blocks about 60-90 m, streets 20-30 m with asphalt, lane markings, kerbs, 5 m
    sidewalks, zebra crossings at every junction, street lamps every 25 m, and a waterfront road or promenade round the
    pad's edge. Tie one avenue into `bay_ground_south` where the pad meets it (x 24000..30000, y about -10000), butting
    the asphalt edge to edge at the same height. Write the block rectangles you made to
    `unreal/Scripts/bayx_east_blocks.json` (x0, x1, y0, y1, ground z) so jobs 43 and 44 build to them."
SWARM.md job 71 (the PC's canal, which runs after this job), the part this job leaves room for:
    "A canal about 15-20 m wide running through the pad from one bay edge to another in a gentle curve, past the globe
    block, on one of job 42's interior streets (that street becomes canal-side promenades on both banks, cars off it).
    ... footbridges and one road bridge where streets cross."
Ryan (Dec 12, SWARM.md), of the old district across the bay: "... doesn't have any roads in it."

Where: the east pad, district_plan.NEON_PAD = bay_slab_e from tower_city_bay.py: x 24000..40000, y -10000..12000, slab
top z -3740 (district_plan.NEON_SLAB_Z). Water on the west, north and east faces (out_seawall's coping and black rail
stand on the slab edge there, 38 cm wide); the south face is dry and looks onto bay_ground_south (z -3799.3).

The layout (cm; +x toward the open bay, +y north). Streets are 20 m: a 10 m carriageway and two 5 m sidewalks.
    x 24000..24600     west waterfront walk (herringbone pavers to the coping)
    x 24600..30800     west block column (62 m)
    x 30800..32800     Lumen Avenue, north-south, the district's spine
    x 32800..39400     east block column (66 m)
    x 39400..40000     east waterfront walk
    y -10000..-8000    South Quay Street along the dry south edge
    y -8000..-2000     south block row (60 m): blocks SW and SE
    y -2000..2000      THE CANAL CORRIDOR (job 71): no road along it. A 20 m water band (y -1000..1000) is left
                       completely empty; 10 m herringbone promenades on both banks. Lumen Avenue's carriageway and
                       sidewalks stop at the band's edges, where the PC puts its one road bridge.
    y 2000..10000      north block row (80 m): blocks NW and NE (NE is the block nearest the district centre: the
                       globe's block, job 69, beside the canal)
    y 10000..12000     Harbour Light Drive along the north water edge, its north sidewalk the waterfront walk
    Gate Avenue        the tie: x 25800..27800 from South Quay Street down a 4 % ramp off the pad's south edge onto
                       bay_ground_south, its asphalt ending at the ground asphalt height (-3798.6, the same as
                       road_bay_drive on that ground), for job 48 to carry on.
The two edge streets end in raised, flush street ends (continuous footways) at the waterfront walks, so no kerb turns
a tight corner there. Where Gate Avenue crosses the 22 cm coping on the pad's south edge it runs over a raised zebra
table flush with the footway.

What this script does (label prefix bxes_, folder Bay/East/Streets):
1. HIDES, never deletes or moves, bay_b1000-bay_b1022: every static mesh component invisible, hidden in game and with
   collision off (so later jobs' ground traces and people pass through), the actor hidden in game. One log line per
   label. Re-run: already hidden, logged, fine. First run with none found: an error, nothing built.
2. Destroys only its own bxes_* actors from an earlier run, then rebuilds (running twice gives the same result).
3. Lays the grid with the downtown grid's own parts (city_grid.py's meshes and materials, all on main): granite kerb
   with its gutter channel, convex kerb returns at the junction corners, broom-finished concrete sidewalks with a
   granite base course at the back, dropped kerbs with ramps, flares and tactile paving at both ends of every zebra,
   a vehicle crossover (laid kerb, ramped footway) where job 43's garage on NW meets Harbour Light Drive,
   cast-iron drain grates and manhole covers; white and yellow paint (double yellow centre, solid edge lines, 9-bar
   zebras across the 10 m roads, stop bars). Waterfront walks and canal promenades in the Paseo's herringbone pavers.
   A row of steel bollards (teal reflector band) across each raised street end.
4. Street lamps (street_traffic.py's lamp: tapered pole, collar, curved arm, flat LED head) every 25 m or closer on
   both sides of every carriageway; 4.5 m post-top promenade lanterns every 25 m along the waterfront walks and the
   canal promenades; two more on Gate Avenue's level stub. Each pole carries a thin teal LED ring, the district's
   colour (the one new asset, /Game/Bay/East/Streets/M_Bxes_LedTeal).
5. Lot pads on the four blocks, 0.5 cm under the sidewalk.
6. Writes bayx_east_blocks.json: the blocks (with what faces each side), the streets, junction and crossing rectangles
   (job 44 keeps off them), the canal corridor with its water band, promenades and bridge spots (job 71), every lamp
   placed (job 44 puts its trees between them), the globe block (job 69) and the levels.

Heights, all off the pad top measured at run time (nominal -3740): asphalt +5.5, kerb and sidewalk tops +20.5
(15 cm reveal, 0.5 cm under out_seawall's coping top so the coping reads as the edge stone), lot pads +20, the Gate
Avenue table +21.5 (0.5 cm over the coping). Every solid runs 1 cm into the slab, so no edge floats.

Water: the pad stands in the bay, so the Clearance is made with allow_water=True (city_clear's bay rectangle covers
the whole pad); every piece stands on the measured pad or the measured ground, never on open water.

Clearance: one city_clear.Clearance(own_prefix="bxes_") for the run, made after the old towers are hidden (it skips
hidden components). Every piece is checked before it is placed; anything not clear is skipped and logged. Checks
for a footprint on the slab (inside the coping) leave out out_seawall's riprap (wallx_stones*, wallx_core): its
stones and core panels lie in the water outside the wall face, but their tilted bounding boxes reach up to 1.4 m in
over the slab top, past the coping, and would block the waterfront walks, the canal-side sidewalks and a lantern.

No save step: whoever reviews the result saves it.
Run in the live editor (the PC session only, as RULES.md says):
    py "Scripts/bayx_east_streets.py"
Log: bayx_east_streets.txt next to this script.
Dev aid: BXES_PLAN_ONLY=1 python3 bayx_east_streets.py writes the planned bayx_east_blocks.json (nominal heights,
every planned lamp) without Unreal, so the jobs that build on it can read it before the PC has run this.
"""
import json
import math
import os
import re
import sys
import traceback

try:
    import unreal
except ImportError:          # only for BXES_PLAN_ONLY outside the editor
    unreal = None

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import district_plan as DP  # noqa: E402

# ------------------------------------------------------------------ names and paths
P = "bxes_"
FOLDER = "Bay/East/Streets"
ASSETS = "/Game/Bay/East/Streets"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
JSON_PATH = os.path.join(HERE, "bayx_east_blocks.json")
PLAN_ONLY = os.environ.get("BXES_PLAN_ONLY") == "1"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
GRID_MESH = "/Game/City/Grid/Meshes/"
MESHES = {"kerb": GRID_MESH + "SM_Grid_Kerb", "kerb_arc": GRID_MESH + "SM_Grid_KerbArc",
          "corner_pad": GRID_MESH + "SM_Grid_CornerPad", "base_course": GRID_MESH + "SM_Grid_BaseCourse",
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
        "pole": "/Game/City/Traffic/M_Traf_Pole",
        "lens": "/Game/City/Traffic/M_Traf_Lens"}

# ------------------------------------------------------------------ the pad
PAD = DP.NEON_PAD                       # (24000, 40000, -10000, 12000), bay_slab_e
PAD_TOP = DP.NEON_SLAB_Z                # -3740; measured at run time and checked
PAD_TOL = 8.0
COPING_TOP = DP.NEON_SLAB_Z - 1.0 + 22.0    # out_seawall: coping 22 cm tall from 1 cm under the slab top
COPE = 38.5                             # the coping's inner face is 38 cm in from the slab face; 0.5 cm joint
X0I, X1I = PAD[0] + COPE, PAD[1] - COPE
Y0I, Y1I = PAD[2] + COPE, PAD[3] - COPE
WATER_Z = DP.WATER_Z
GROUND_SOUTH_Z = -3799.3                # bay_ground_south top (tower_city_bay GZ)
GROUND_ASPH = 0.7                       # road asphalt on that ground stands 0.7 cm over it (road_bay_drive: -3798.6)
APRON_TOP = -3746.0                     # tower_city_bay's rock apron round the slab, 6 m wide
# out_seawall's riprap on the slab's water faces: tilted stones and sloped core panels whose bounding boxes reach up to
# about 1.4 m in over the slab top, though the stones themselves lie in the water outside the wall face
RIPRAP = ("wallx_stones", "wallx_core")

# ------------------------------------------------------------------ the grid (cm)
SIDEWALK = DP.CP.SIDEWALK               # 500
ROAD_HALF = 500.0                       # 10 m carriageways
XW, XE = 24600.0, 39400.0               # inner edges of the west and east waterfront walks (block lines)
AVE = (30800.0, 32800.0)                # Lumen Avenue, whole street
AVE_C = (AVE[0] + SIDEWALK, AVE[1] - SIDEWALK)        # its carriageway 31300..32300
S_ST = (-10000.0, -8000.0)              # South Quay Street
S_C = (S_ST[0] + SIDEWALK, S_ST[1] - SIDEWALK)        # -9500..-8500
N_ST = (10000.0, 12000.0)               # Harbour Light Drive
N_C = (N_ST[0] + SIDEWALK, N_ST[1] - SIDEWALK)        # 10500..11500
ROW_S = (-8000.0, -2000.0)
CANAL = (-2000.0, 2000.0)               # job 71's corridor
WATER_BAND = (-1000.0, 1000.0)          # left empty for the water
ROW_N = (2000.0, 10000.0)
END_X = (XW + 500.0, XE - 500.0)        # the edge streets' carriageways, raised ends included (25100..38900)
RAMP_END = 300.0                        # raised street end ramp: 15 cm over 3 m (5 %)
FLAT_X = (END_X[0] + RAMP_END, END_X[1] - RAMP_END)   # 25400..38600, kerbed
TIE = (25800.0, 27800.0)                # Gate Avenue, whole street
TIE_C = (TIE[0] + SIDEWALK, TIE[1] - SIDEWALK)        # 26300..27300
TABLE_Y = (PAD[2] - 60.0, -9600.0)      # the raised zebra table over the south coping (a 1 m crossover rise
                                        # from the kerb line at y -9500 up to it)
TIE_RUN = 2000.0                        # ramp length off the pad (4 % for the 80 cm drop)
STUB_L = 800.0                          # level road at the ramp foot
EDGE_W = 30.0                           # granite edge on the ramp's outer sides

BLOCKS = [("SW", XW, AVE[0], ROW_S[0], ROW_S[1]), ("SE", AVE[1], XE, ROW_S[0], ROW_S[1]),
          ("NW", XW, AVE[0], ROW_N[0], ROW_N[1]), ("NE", AVE[1], XE, ROW_N[0], ROW_N[1])]
FACES = {"SW": {"N": "canal_promenade", "S": "South Quay Street", "E": "Lumen Avenue", "W": "west waterfront walk"},
         "SE": {"N": "canal_promenade", "S": "South Quay Street", "W": "Lumen Avenue", "E": "east waterfront walk"},
         "NW": {"S": "canal_promenade", "N": "Harbour Light Drive", "E": "Lumen Avenue", "W": "west waterfront walk"},
         "NE": {"S": "canal_promenade", "N": "Harbour Light Drive", "W": "Lumen Avenue", "E": "east waterfront walk"}}

# ------------------------------------------------------------------ city_grid.py's kerb section (cm)
KERB_W = 25.0
WALK1 = 470.0                           # concrete ends here, the granite base course runs 470..500
GUT_W = 40.0
DROP_SPAN = 350.0                       # half length of a dropped-kerb module
# vehicle crossovers (sidewalk run, x0, x1): the kerb laid flat and the footway ramped up behind it, where a car turns
# in off the street. NW's north face holds job 43's district garage; its barrier post stands at x 27700.
DRIVEWAYS = [("N south NW", 26900.0, 27700.0, "NW", "Harbour Light Drive", "job 43's garage entry (NW north face)")]
XO_KERB = 2.5                           # a crossover's laid kerb stands this far over the asphalt
XO_RAMP = 100.0                         # and the footway climbs back to the sidewalk top over this much
XW0, XW1 = 250.0, 650.0                 # zebra band from the block line
STOP0, STOP1 = 750.0, 790.0             # stop bar from the block line
LINE_GAP = 900.0                        # centre and edge lines stop this far from a junction's block line
EDGE_LINE = 350.0                       # white edge line 3.5 m off the centre (3.5 m lanes, 1.1 m shoulders)

# ------------------------------------------------------------------ lamps (street_traffic.py's, from the sidewalk)
LAMP_TOP = 850.0                        # pole top over the asphalt
LAMP_REACH = 190.0
LAMP_IN = 70.0                          # pole centre in from the kerb face (its 76 cm base clears the kerb)
LAMP_STEP = 2500.0
PLAMP_H = 450.0                         # promenade lantern

TOWER_MIN, TOWER_MAX = 1000, 1022
TOWER_RX = re.compile(r"^bay_b(\d+)(?:_|$)")

EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem) if unreal else None
L = []


def log(msg):
    L.append(str(msg))
    print("BXES", msg)


# ------------------------------------------------------------------ small helpers
def levels(pz):
    asph = pz + 5.5
    sw = asph + 15.0
    return {"pad": pz, "bot": pz - 1.0, "asph": asph, "sw": sw, "lot": sw - 0.5,
            "table": max(pz + 21.5, COPING_TOP + 0.5), "q0": pz + 0.5}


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


# ------------------------------------------------------------------ instancing
class Batch:
    """Instances queued by part key; each key becomes one actor with one InstancedStaticMeshComponent (bxes_<key>)."""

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

    def beam(self, key, mat, p0, p1, w, h):
        """A cube beam from p0 to p1, w wide and h tall."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        d = math.hypot(dx, dy)
        ln = math.sqrt(d * d + dz * dz)
        yaw = math.degrees(math.atan2(dy, dx)) if d > 0.01 else 0.0
        pitch = math.degrees(math.atan2(dz, d)) if d > 0.01 else 90.0
        self.add(key, CUBE, mat, xform((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2, yaw,
                                       ln / 100.0, w / 100.0, h / 100.0, pitch=pitch))

    def wedge(self, key, mat, ax, ay, az, bx, by, bz, width, thick):
        """A sloped slab whose TOP face runs from (ax, ay, az) to (bx, by, bz), `width` across, `thick` deep.
        The cube's centre sits half a thickness under the top face's centre, along the rotated local -z axis
        (local up is (-sin p cos y, -sin p sin y, cos p) for an Unreal rotator with pitch p and yaw y)."""
        dx, dy, dz = bx - ax, by - ay, bz - az
        run = math.hypot(dx, dy)
        if run < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, run))
        th, ps = math.radians(pitch), math.radians(yaw)
        h = thick / 2.0
        cx = (ax + bx) / 2 + h * math.sin(th) * math.cos(ps)
        cy = (ay + by) / 2 + h * math.sin(th) * math.sin(ps)
        cz = (az + bz) / 2 - h * math.cos(th)
        self.add(key, CUBE, mat, xform(cx, cy, cz, yaw, math.hypot(run, dz) / 100.0, width / 100.0, thick / 100.0,
                                       pitch=pitch))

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


# ------------------------------------------------------------------ the plan (pure numbers, no Unreal)
def tie_rects():
    """Gate Avenue's pieces on the pad: the table (road part and its two footway parts) and the ramp-up wedge."""
    return {"table_road": (TIE_C[0], TIE_C[1], TABLE_Y[0], TABLE_Y[1]),
            "table_walks": [(TIE[0], TIE_C[0], TABLE_Y[0], Y0I), (TIE_C[1], TIE[1], TABLE_Y[0], Y0I)],
            "rise": (TIE_C[0], TIE_C[1], TABLE_Y[1], S_C[0])}


def runs(with_tie):
    """Every straight sidewalk with its kerb: (name, Line, kerb range or None, surface range, depth, surface, base).
    On the edge streets the kerb runs on over the raised street ends, where the road rises to meet its top (so its
    reveal fades from 15 cm to nothing); past the kerb the surface runs right up to the end zone."""
    out = []
    # South Quay Street, north side (blocks SW, SE) and south side (the dry edge, 4.6 m to the coping)
    out.append(("S north SW", Line("h", S_C[1], 1), (END_X[0], AVE[0]), (XW, AVE[0]), SIDEWALK, "walk", True))
    out.append(("S north SE", Line("h", S_C[1], 1), (AVE[1], END_X[1]), (AVE[1], XE), SIDEWALK, "walk", True))
    south = Line("h", S_C[0], -1)
    sd = S_C[0] - Y0I
    if with_tie:
        out.append(("S south W", south, (END_X[0], TIE_C[0]), (XW, TIE_C[0]), sd, "walk", False))
        out.append(("S south E", south, (TIE_C[1], END_X[1]), (TIE_C[1], XE), sd, "walk", False))
    else:
        out.append(("S south", south, END_X, (XW, XE), sd, "walk", False))
    # Lumen Avenue: block sides, then the canal promenades it crosses (the promenade is the sidewalk there)
    for side, F, sgn, depth in (("W", AVE_C[0], -1, AVE_C[0] - X0I), ("E", AVE_C[1], 1, X1I - AVE_C[1])):
        ln = Line("v", F, sgn)
        out.append(("Ave %s south" % side, ln, ROW_S, ROW_S, SIDEWALK, "walk", True))
        out.append(("Ave %s canal S" % side, ln, (CANAL[0], WATER_BAND[0]), (CANAL[0], WATER_BAND[0]), depth, "pavers",
                    False))
        out.append(("Ave %s canal N" % side, ln, (WATER_BAND[1], CANAL[1]), (WATER_BAND[1], CANAL[1]), depth, "pavers",
                    False))
        out.append(("Ave %s north" % side, ln, ROW_N, ROW_N, SIDEWALK, "walk", True))
    # Harbour Light Drive: south side (blocks NW, NE) and the waterfront walk on its north side
    out.append(("N south NW", Line("h", N_C[0], -1), (END_X[0], AVE[0]), (XW, AVE[0]), SIDEWALK, "walk", True))
    out.append(("N south NE", Line("h", N_C[0], -1), (AVE[1], END_X[1]), (AVE[1], XE), SIDEWALK, "walk", True))
    out.append(("N walk", Line("h", N_C[1], 1), END_X, (XW, XE), Y1I - N_C[1], "pavers", False))
    return out


def plain_paving():
    """Paved rectangles with no kerb: the waterfront walks and the raised street ends. (x0, x1, y0, y1, surface)."""
    return [(X0I, XW, Y0I, CANAL[0], "pavers"), (X0I, XW, CANAL[1], Y1I, "pavers"),       # west walk
            (XE, X1I, Y0I, CANAL[0], "pavers"), (XE, X1I, CANAL[1], Y1I, "pavers"),       # east walk
            (XW, END_X[0], S_C[0], S_C[1], "walk_h"), (END_X[1], XE, S_C[0], S_C[1], "walk_h"),   # street ends
            (XW, END_X[0], N_C[0], N_C[1], "walk_h"), (END_X[1], XE, N_C[0], N_C[1], "walk_h")]


def asphalt_rects(with_tie):
    """Carriageway slabs (grown 25 cm under the kerbs so no kerb sits over a void), and the junction corner squares
    under the kerb returns."""
    g = KERB_W
    out = [("S street", (FLAT_X[0], FLAT_X[1], S_C[0] - g, S_C[1] + g)),
           ("Ave south", (AVE_C[0] - g, AVE_C[1] + g, S_C[1] + g, WATER_BAND[0])),
           ("Ave north", (AVE_C[0] - g, AVE_C[1] + g, WATER_BAND[1], N_C[0] - g)),
           ("N drive", (FLAT_X[0], FLAT_X[1], N_C[0] - g, N_C[1] + g))]
    for x0, x1 in ((AVE[0], AVE_C[0] - g), (AVE_C[1] + g, AVE[1])):
        out.append(("corner S", (x0, x1, S_C[1] + g, S_ST[1])))
        out.append(("corner N", (x0, x1, N_ST[0], N_C[0] - g)))
    return out


def corners():
    """Kerb returns at the four block corners on the two T junctions: (x, y, yaw); quadrant (+x,+y) is yaw 0."""
    return [(AVE[0], S_ST[1], 270.0), (AVE[1], S_ST[1], 180.0), (AVE[0], N_ST[0], 0.0), (AVE[1], N_ST[0], 90.0)]


def crossings(with_tie):
    """Zebras, one dict each: name, band (the crossing's rectangle on the road), bars (paint rectangles), drops
    (orient, kerb face, along: the dropped kerbs at both ends), stops (stop bar rectangles on the approach lanes).
    Bars are 50 wide at 100 pitch, 9 across a 10 m road; stop bars are 40 deep."""
    out = []
    cy_s, cy_n, cx = (S_C[0] + S_C[1]) / 2, (N_C[0] + N_C[1]) / 2, (AVE_C[0] + AVE_C[1]) / 2
    lane_lo, lane_hi = 30.0, ROAD_HALF - GUT_W - 25.0

    def across_x(name, b0, b1, cyy, stop):          # bars across a street running along x (band b0..b1 in x)
        d = {"name": name, "band": (b0, b1, cyy - ROAD_HALF, cyy + ROAD_HALF),
             "bars": [(b0, b1, cyy + 100.0 * k - 25.0, cyy + 100.0 * k + 25.0) for k in range(-4, 5)],
             "drops": [("h", cyy - ROAD_HALF, (b0 + b1) / 2), ("h", cyy + ROAD_HALF, (b0 + b1) / 2)],
             "stops": [stop] if stop else []}
        out.append(d)

    def across_y(name, b0, b1, stops):              # bars across Lumen Avenue (band b0..b1 in y)
        out.append({"name": name, "band": (AVE_C[0], AVE_C[1], b0, b1),
                    "bars": [(cx + 100.0 * k - 25.0, cx + 100.0 * k + 25.0, b0, b1) for k in range(-4, 5)],
                    "drops": [("v", AVE_C[0], (b0 + b1) / 2), ("v", AVE_C[1], (b0 + b1) / 2)], "stops": stops})

    for cyy, tag in ((cy_s, "South Quay"), (cy_n, "Harbour Light")):
        # driving on the right, as street_traffic.py (DRIVE_RIGHT; in Unreal +y is to the RIGHT of +x): eastbound
        # traffic keeps to the north half, westbound to the south half. Each stop bar is on the approaching lane.
        across_x("%s west of Lumen" % tag, AVE[0] - XW1, AVE[0] - XW0, cyy,
                 (AVE[0] - STOP1, AVE[0] - STOP0, cyy + lane_lo, cyy + lane_hi))     # eastbound, north half
        across_x("%s east of Lumen" % tag, AVE[1] + XW0, AVE[1] + XW1, cyy,
                 (AVE[1] + STOP0, AVE[1] + STOP1, cyy - lane_hi, cyy - lane_lo))     # westbound, south half
    # Lumen Avenue's legs at the two T junctions: northbound keeps to the west half, southbound to the east half
    # (street_traffic.py's place_paseo: the west half of a north-south road carries +y traffic)
    across_y("Lumen north of South Quay", S_ST[1] + XW0, S_ST[1] + XW1,
             [(cx + lane_lo, cx + lane_hi, S_ST[1] + STOP0, S_ST[1] + STOP1)])      # southbound, east half
    across_y("Lumen south of Harbour Light", N_ST[0] - XW1, N_ST[0] - XW0,
             [(cx - lane_hi, cx - lane_lo, N_ST[0] - STOP1, N_ST[0] - STOP0)])      # northbound, west half
    # the two canal promenades crossing Lumen Avenue, with a stop bar 1.5 m before each from both sides
    for c, tag in ((-1500.0, "south"), (1500.0, "north")):
        b0, b1 = c - 200.0, c + 200.0
        across_y("canal %s promenade" % tag, b0, b1,
                 [(cx - lane_hi, cx - lane_lo, b0 - 190.0, b0 - 150.0),     # northbound, west half
                  (cx + lane_lo, cx + lane_hi, b1 + 150.0, b1 + 190.0)])    # southbound, east half
    if with_tie:                                    # raised zebra on the Gate Avenue table (bars along y)
        tcx = (TIE_C[0] + TIE_C[1]) / 2
        b0, b1 = TABLE_Y[0] + 50.0, TABLE_Y[1] - 20.0
        out.append({"name": "Gate Avenue table", "band": (TIE_C[0], TIE_C[1], b0, b1), "raised": True,
                    "bars": [(tcx + 100.0 * k - 25.0, tcx + 100.0 * k + 25.0, b0, b1) for k in range(-4, 5)],
                    "drops": [], "stops": []})
    return out


def junctions():
    """Carriageway rectangles of the junctions, grown to take in their zebras (job 44 keeps off them)."""
    return [(AVE[0] - XW1, AVE[1] + XW1, S_C[0], S_ST[1] + XW1), (AVE[0] - XW1, AVE[1] + XW1, N_ST[0] - XW1, N_C[1])]


def street_list(with_tie):
    s = [{"name": "Lumen Avenue", "kind": "avenue", "rect": [AVE[0], AVE[1], S_ST[0], N_ST[1]],
          "carriageway": [AVE_C[0], AVE_C[1], S_C[0], N_C[1]],
          "gap": "y %.0f..%.0f is the canal's water band: the carriageway and sidewalks stop at its edges for job 71's "
                 "road bridge" % WATER_BAND},
         {"name": "South Quay Street", "kind": "edge_street", "rect": [XW, XE, S_ST[0], S_ST[1]],
          "carriageway": [END_X[0], END_X[1], S_C[0], S_C[1]],
          "ends": "raised flush street ends x %.0f..%.0f and %.0f..%.0f" % (END_X[0], FLAT_X[0], FLAT_X[1], END_X[1])},
         {"name": "Harbour Light Drive", "kind": "waterfront_drive", "rect": [XW, XE, N_ST[0], N_ST[1]],
          "carriageway": [END_X[0], END_X[1], N_C[0], N_C[1]],
          "ends": "raised flush street ends x %.0f..%.0f and %.0f..%.0f" % (END_X[0], FLAT_X[0], FLAT_X[1], END_X[1])}]
    if with_tie:
        s.append({"name": "Gate Avenue", "kind": "tie", "rect": [TIE[0], TIE[1], PAD[2] - TIE_RUN - STUB_L, S_ST[0]],
                  "carriageway": [TIE_C[0], TIE_C[1], PAD[2] - TIE_RUN - STUB_L, S_C[0]],
                  "note": "on the pad: a raised zebra table y %.0f..%.0f; off it: a 4 %% ramp y %.0f..%.0f, then level road to "
                          "y %.0f at the ground asphalt height, where job 48 carries on"
                          % (TABLE_Y[0], TABLE_Y[1], TABLE_Y[0], PAD[2] - TIE_RUN, PAD[2] - TIE_RUN - STUB_L)})
    return s


def walks_list():
    return [{"kind": "waterfront_walk", "rect": [X0I, XW, Y0I, CANAL[0]]},
            {"kind": "waterfront_walk", "rect": [X0I, XW, CANAL[1], Y1I]},
            {"kind": "waterfront_walk", "rect": [XE, X1I, Y0I, CANAL[0]]},
            {"kind": "waterfront_walk", "rect": [XE, X1I, CANAL[1], Y1I]},
            {"kind": "waterfront_walk", "rect": [XW, XE, N_C[1], Y1I], "note": "Harbour Light Drive's north sidewalk"},
            {"kind": "canal_promenade", "rect": [X0I, AVE_C[0], CANAL[0], WATER_BAND[0]]},
            {"kind": "canal_promenade", "rect": [AVE_C[1], X1I, CANAL[0], WATER_BAND[0]]},
            {"kind": "canal_promenade", "rect": [X0I, AVE_C[0], WATER_BAND[1], CANAL[1]]},
            {"kind": "canal_promenade", "rect": [AVE_C[1], X1I, WATER_BAND[1], CANAL[1]]}]


def canal_info():
    return {
        "corridor": [PAD[0], PAD[1], CANAL[0], CANAL[1]],
        "water_band": [PAD[0], PAD[1], WATER_BAND[0], WATER_BAND[1]],
        "water_band_note": "left completely empty by job 42 (bare slab top until job 71 cuts it). The promenades on "
                           "both banks are paved right up to the band's edges at the sidewalk level; a 15-20 m water "
                           "channel with a gentle curve fits inside the band, and its stone banks and railings go on "
                           "the band's edge strips.",
        "centreline": [[PAD[0], 0.0], [PAD[1], 0.0]],
        "promenades": [[X0I, AVE_C[0], CANAL[0], WATER_BAND[0]], [AVE_C[1], X1I, CANAL[0], WATER_BAND[0]],
                       [X0I, AVE_C[0], WATER_BAND[1], CANAL[1]], [AVE_C[1], X1I, WATER_BAND[1], CANAL[1]]],
        "bridges": [
            {"kind": "road", "x0": AVE[0], "x1": AVE[1], "carries": "Lumen Avenue: carriageway x %.0f..%.0f between "
             "kerbs, 5 m sidewalks either side; asphalt and kerbs end at y %.0f and %.0f" % (AVE_C[0], AVE_C[1],
                                                                                          WATER_BAND[0], WATER_BAND[1])},
            {"kind": "foot", "x0": X0I, "x1": XW, "carries": "the west waterfront walk, at the canal mouth"},
            {"kind": "foot", "x0": XE, "x1": X1I, "carries": "the east waterfront walk, at the canal mouth"},
            {"kind": "foot", "x0": 27400.0, "x1": 28000.0, "carries": "a mid-block footbridge between blocks SW and NW"},
            {"kind": "foot", "x0": 35800.0, "x1": 36400.0, "carries": "a mid-block footbridge from the globe plaza "
             "(block NE) to block SE"}],
    }


def lamp_plan(with_tie):
    """Every planned lamp: (x, y, kind, dir_x, dir_y). Street lamps stand LAMP_IN from the kerb face with the head
    over the road; lanterns stand on the walks and promenades. Junctions and crossings stay free."""
    out = []
    a0, a1 = FLAT_X[0] + 300.0, AVE[0] - LINE_GAP
    b0, b1 = AVE[1] + LINE_GAP, FLAT_X[1] - 300.0
    for F, sgn in ((S_C[1], 1), (S_C[0], -1), (N_C[0], -1), (N_C[1], 1)):
        y = F + sgn * LAMP_IN
        for s0, s1 in ((a0, a1), (b0, b1)):
            holes = [(TIE_C[0] - 700.0, TIE_C[1] + 700.0)] if (with_tie and F == S_C[0]) else []
            for p0, p1 in cut(s0, s1, holes):
                for x in spread(p0, p1):
                    out.append((x, y, "street", 0.0, -float(sgn)))
    for F, sgn in ((AVE_C[0], -1), (AVE_C[1], 1)):
        x = F + sgn * LAMP_IN
        for s0, s1 in ((ROW_S[0] + LINE_GAP, CANAL[0] - 100.0), (CANAL[1] + 100.0, ROW_N[1] - LINE_GAP)):
            for y in spread(s0, s1):
                out.append((x, y, "street", -float(sgn), 0.0))
    for x in (X0I + 110.0, X1I - 110.0):                    # waterfront walk lanterns, 1.1 m in from the coping
        for s0, s1 in ((Y0I + 400.0, CANAL[0] - 300.0), (CANAL[1] + 300.0, N_C[1] - 300.0)):
            for y in spread(s0, s1):
                out.append((x, y, "promenade", 0.0, 0.0))
    bridges = [(b["x0"] - 200.0, b["x1"] + 200.0) for b in canal_info()["bridges"] if b["kind"] == "foot"]
    for y in (WATER_BAND[0] - 150.0, WATER_BAND[1] + 150.0):   # canal promenade lanterns, 1.5 m from the water band
        for s0, s1 in ((X0I + 600.0, AVE_C[0] - 700.0), (AVE_C[1] + 700.0, X1I - 600.0)):
            for p0, p1 in cut(s0, s1, bridges):
                for x in spread(p0, p1):
                    out.append((x, y, "promenade", 0.0, 0.0))
    return out


def tie_lamp_spots():
    y = PAD[2] - TIE_RUN - STUB_L / 2
    return [(TIE_C[0] - LAMP_IN, y, "street", 1.0, 0.0), (TIE_C[1] + LAMP_IN, y, "street", -1.0, 0.0)]


def globe_block():
    cx, cy = DP.DISTRICTS["neon"]["centre"]
    return min(BLOCKS, key=lambda b: math.hypot((b[1] + b[2]) / 2 - cx, (b[3] + b[4]) / 2 - cy))[0]


def plan_json(lv, with_tie, tie_ground=None, lamps=None):
    data = {
        "job": "bayx_east_streets",
        "written_by": "plan (nominal heights; the PC's run rewrites it with measured ones)" if lamps is None
        else "the run in the editor (measured heights, lamps as placed)",
        "units": "cm; rectangles are x0, x1, y0, y1; +x toward the open bay, +y north",
        "pad": {"x0": PAD[0], "x1": PAD[1], "y0": PAD[2], "y1": PAD[3], "top": round(lv["pad"], 2),
                "inner": [X0I, X1I, Y0I, Y1I], "inner_note": "inside out_seawall's coping (38 cm) on all four faces"},
        "levels": {"asphalt_top": round(lv["asph"], 2), "sidewalk_top": round(lv["sw"], 2), "lot_top": round(lv["lot"], 2),
                   "gate_table_top": round(lv["table"], 2), "coping_top": COPING_TOP},
        "blocks": [{"name": n, "x0": x0, "x1": x1, "y0": y0, "y1": y1, "z": round(lv["lot"], 2), "faces": FACES[n]}
                   for n, x0, x1, y0, y1 in BLOCKS],
        "globe_block": globe_block(),
        "globe_block_note": "the block nearest district_plan.DISTRICTS['neon']['centre'] (job 69), beside the canal",
        "streets": street_list(with_tie),
        "walks": walks_list(),
        "junctions": [list(r) for r in junctions()],
        "crossings": [list(c["band"]) for c in crossings(with_tie)],
        "canal": canal_info(),
        "lamps": [[round(x, 1), round(y, 1), k] for x, y, k, _dx, _dy in
                  (lamps if lamps is not None else lamp_plan(with_tie) + (tie_lamp_spots() if with_tie else []))],
        "driveways": [{"block": blk, "street": st, "x0": a, "x1": b, "kerb_y": N_C[0], "for": why}
                      for _n, a, b, blk, st, why in DRIVEWAYS],
        "driveways_note": "vehicle crossovers in the kerb (laid kerb, ramped footway); job 43 puts its garage barrier "
                          "lane over this span, job 44 keeps parked cars, trees and furniture off it",
        "lamps_note": "street lamps stand 70 cm in from the kerb face with the head over the road; promenade "
                      "lanterns are 4.5 m posts. Street trees and palms go between them (job 44).",
    }
    if with_tie:
        data["gate_avenue_ground_asphalt_top"] = round(tie_ground, 2) if tie_ground is not None else \
            GROUND_SOUTH_Z + GROUND_ASPH
    return data


def write_json(data):
    with open(JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)
    log("blocks json: %s (%d blocks, %d streets, %d lamps)" % (JSON_PATH, len(data["blocks"]), len(data["streets"]),
                                                              len(data["lamps"])))


# ------------------------------------------------------------------ the old pad towers: hide, never delete
def hide_old_towers(first_run):
    found = []
    for a in EAS.get_all_level_actors():
        m = TOWER_RX.match(a.get_actor_label())
        if m and TOWER_MIN <= int(m.group(1)) <= TOWER_MAX:
            found.append(a)
    if first_run and not found:
        raise RuntimeError("first run but no bay_b%d-bay_b%d actors found: the old east pad towers are missing, "
                           "nothing was hidden or built" % (TOWER_MIN, TOWER_MAX))
    numbers = sorted({int(TOWER_RX.match(a.get_actor_label()).group(1)) for a in found})
    log("old east pad towers bay_b%d-bay_b%d: %d actors, building numbers %s"
        % (TOWER_MIN, TOWER_MAX, len(found), ",".join(str(n) for n in numbers) or "none"))
    missing = [n for n in range(TOWER_MIN, TOWER_MAX + 1) if n not in numbers]
    if missing:
        log("building numbers with no actor (the far shore skipped some cells): %s" % ",".join(str(n) for n in missing))
    for a in found:
        label = a.get_actor_label()
        done = []
        try:
            n = 0
            for c in a.get_components_by_class(unreal.StaticMeshComponent):
                c.set_visibility(False)
                c.set_hidden_in_game(True)
                c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
                n += 1
            done.append("%d components invisible, no collision" % n)
        except Exception as e:  # noqa: BLE001
            log("%s: hiding the components failed (%s)" % (label, e))
        for what, fn in (("hidden in game", lambda a=a: a.set_actor_hidden_in_game(True)),
                         ("actor collision off", lambda a=a: a.set_actor_enable_collision(False))):
            try:
                fn()
                done.append(what)
            except Exception as e:  # noqa: BLE001
                log("%s: %s failed (%s)" % (label, what, e))
        loc = a.get_actor_location()
        log("HID %s at (%.0f, %.0f) (not destroyed): %s" % (label, loc.x, loc.y, ", ".join(done) or "nothing"))
    # anything else from the old far shore still standing on the pad is logged, never touched
    for a in EAS.get_all_level_actors():
        m = TOWER_RX.match(a.get_actor_label())
        if not m or TOWER_MIN <= int(m.group(1)) <= TOWER_MAX:
            continue
        loc = a.get_actor_location()
        if PAD[0] < loc.x < PAD[1] and PAD[2] < loc.y < PAD[3]:
            log("NOTE: %s stands on the east pad but is outside the listed range: left as it is" % a.get_actor_label())
    return len(found)


# ------------------------------------------------------------------ measuring
def measure_pad(clear):
    """The pad top: the lowest surface above the water over the pad's interior (the old towers are hidden and no
    longer collide, so the traces reach the slab)."""
    xs = [PAD[0] + (i + 0.5) * (PAD[1] - PAD[0]) / 8.0 for i in range(8)]
    ys = [PAD[2] + (j + 0.5) * (PAD[3] - PAD[2]) / 11.0 for j in range(11)]
    samples = [clear.ground(x, y) for x in xs for y in ys]
    cands = [z for z in samples if z is not None and z > WATER_Z + 1.0]
    if not cands:
        raise RuntimeError("no ground above the water over the east pad (%d traces): is bay_slab_e there?" % len(samples))
    pz = min(cands)
    if abs(pz - PAD_TOP) > PAD_TOL:
        raise RuntimeError("east pad top measured %.1f, expected about %.1f: stopping before building at the wrong "
                           "height" % (pz, PAD_TOP))
    near = sum(1 for z in cands if abs(z - pz) < 1.0)
    log("pad top z %.2f measured (%d of %d traces on it; the rest hit something higher)" % (pz, near, len(samples)))
    return pz


def tie_check(clear, lv):
    """Gate Avenue can only come down where bay_ground_south and the rock apron are where tower_city_bay put them
    (job 41's inlet may have changed that). Returns the ground asphalt top, or None (logged)."""
    foot = PAD[2] - TIE_RUN
    xs = (TIE[0] + 100.0, (TIE[0] + TIE[1]) / 2, TIE[1] - 100.0)
    gs = [clear.ground(x, y) for x in xs for y in (foot - 100.0, foot - STUB_L / 2, foot - STUB_L + 100.0,
                                                    foot + 400.0)]
    if any(g is None for g in gs) or max(gs) - min(gs) > 6.0 or abs(sum(gs) / len(gs) - GROUND_SOUTH_Z) > 12.0:
        log("Gate Avenue tie skipped: the ground south of the pad is not bay_ground_south as built (samples %s); "
            "job 41's inlet may run here. The pad's south sidewalk is laid unbroken; job 48 can tie in later."
            % ", ".join("none" if g is None else "%.1f" % g for g in gs))
        return None
    ap = [clear.ground(x, PAD[2] - 300.0) for x in xs]
    if any(g is None or abs(g - APRON_TOP) > 10.0 for g in ap):
        log("Gate Avenue tie skipped: the strip just south of the pad is not the rock apron at z %.0f (samples %s)"
            % (APRON_TOP, ", ".join("none" if g is None else "%.1f" % g for g in ap)))
        return None
    gz = sum(gs) / len(gs) + GROUND_ASPH
    # the ramp must stay over the apron's top all the way to the apron's edge
    run_to_edge = 600.0 - 60.0
    z_edge = lv["table"] - (lv["table"] - gz) * run_to_edge / TIE_RUN
    if z_edge < max(ap) + 2.0:
        log("Gate Avenue tie skipped: a %.0f m ramp would dip into the rock apron (%.1f at its edge, apron %.1f)"
            % (TIE_RUN / 100.0, z_edge, max(ap)))
        return None
    log("Gate Avenue tie: ground asphalt top %.2f (bay_ground_south %.2f), drop %.1f cm over %.0f m (%.1f %%)"
        % (gz, gz - GROUND_ASPH, lv["table"] - gz, TIE_RUN / 100.0, 100.0 * (lv["table"] - gz) / TIE_RUN))
    return gz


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
    mats["led"] = led_material(mats["lens"])
    log("assets: %d meshes and %d materials loaded" % (len(meshes), len(mats)))
    return meshes, mats


def led_material(fallback):
    """The thin teal LED ring on every lamp pole: /Game/Bay/East/Streets/M_Bxes_LedTeal, rebuilt each run."""
    try:
        mel = unreal.MaterialEditingLibrary
        tools = unreal.AssetToolsHelpers.get_asset_tools()
        name = "M_Bxes_LedTeal"
        m = unreal.load_asset("%s/%s" % (ASSETS, name)) or tools.create_asset(name, ASSETS, unreal.Material,
                                                                              unreal.MaterialFactoryNew())
        mel.delete_all_material_expressions(m)
        m.set_editor_property("used_with_instanced_static_meshes", True)
        col = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -600, 0)
        col.set_editor_property("constant", unreal.LinearColor(0.02, 0.10, 0.10, 1.0))
        mel.connect_material_property(col, "", unreal.MaterialProperty.MP_BASE_COLOR)
        em = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -600, 200)
        em.set_editor_property("constant", unreal.LinearColor(0.0, 7.0, 6.2, 1.0))
        mel.connect_material_property(em, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
        r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -600, 100)
        r.set_editor_property("r", 0.35)
        mel.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS)
        mel.recompile_material(m)
        log("material %s/%s built" % (ASSETS, name))
        return m
    except Exception as e:  # noqa: BLE001
        log("teal LED material failed (%s): the rings use the warm lamp lens instead" % e)
        return fallback


# ------------------------------------------------------------------ builders
class Ctx:
    def __init__(self, B, clear, meshes, mats, lv):
        self.B, self.clear, self.m, self.mat, self.lv = B, clear, meshes, mats, lv
        self.asph_ok = []          # asphalt rectangles actually laid (paint and manholes go only on these)
        self.tie_lamps = []        # lamps placed on Gate Avenue's stub
        self.st = {}

    def count(self, k, n=1):
        self.st[k] = self.st.get(k, 0) + n

    def ok(self, r, z0, z1, what, margin=5.0):
        x0, x1, y0, y1 = min(r[0], r[1]), max(r[0], r[1]), min(r[2], r[3]), max(r[2], r[3])
        if not (X0I - 0.5 <= x0 and x1 <= X1I + 0.5 and Y0I - 0.5 <= y0 and y1 <= Y1I + 0.5):
            return self.clear.is_clear(x0, x1, y0, y1, z0, z1, margin=margin, what=what)
        # on the slab, inside the coping: out_seawall's riprap lies in the water outside the wall face, and only
        # its tilted bounding boxes reach in over the slab, so it is left out here (anything else still blocks)
        q = (x0, x1, y0, y1, min(z0, z1), max(z0, z1))
        why = self.clear.blocked_by(*q, margin=margin)
        if why is not None and str(why).startswith(RIPRAP):
            why = next((self.clear.boxes[i][1] for i in self.clear._hits(q, margin)
                        if not str(self.clear.boxes[i][1]).startswith(RIPRAP)), None)
        if why is None:
            return True
        self.clear.skipped += 1
        if what:
            log("skip %s: blocked by %s" % (what, why))
        return False

    def on_asphalt(self, x0, x1, y0, y1):
        return any(a[0] - 0.5 <= x0 and x1 <= a[1] + 0.5 and a[2] - 0.5 <= y0 and y1 <= a[3] + 0.5
                   for a in self.asph_ok)


def build_asphalt(c, with_tie):
    lv = c.lv
    for name, r in asphalt_rects(with_tie):
        if c.ok(r, lv["q0"], lv["asph"], "asphalt %s" % name):
            c.B.box("asphalt", c.mat["asph"], r[0], r[1], r[2], r[3], lv["bot"], lv["asph"])
            c.asph_ok.append(r)
            c.count("asphalt")
    # the raised street ends: the carriageway rises 15 cm to the footway over the last 3 m (flush, no kerb)
    for (x_lo, x_hi, rising_west), (y0, y1) in [(e, s) for e in ((END_X[0], FLAT_X[0], True),
                                                                 (FLAT_X[1], END_X[1], False))
                                                for s in (S_C, N_C)]:
        r = (x_lo, x_hi, y0, y1)
        if not c.ok(r, lv["q0"], lv["sw"], "raised street end %.0f..%.0f x %.0f..%.0f" % r):
            continue
        hi_x, lo_x = (x_lo, x_hi) if rising_west else (x_hi, x_lo)
        c.B.wedge("asphalt_ramp", c.mat["asph"], lo_x, (y0 + y1) / 2, lv["asph"], hi_x, (y0 + y1) / 2, lv["sw"] - 0.3,
                  y1 - y0, 22.0)
        c.count("raised ends")
    log("asphalt: %d slabs, %d raised street ends" % (c.st.get("asphalt", 0), c.st.get("raised ends", 0)))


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


def collect_drops(cross):
    drops = {}
    for cr in cross:
        for o, F, along in cr["drops"]:
            drops.setdefault((o, round(F, 1)), []).append(along)
    return drops


def build_runs(c, with_tie, drops):
    """Kerbs, sidewalk surfaces, base courses, dropped kerbs and drains of every straight sidewalk."""
    lv = c.lv
    sw = lv["sw"]
    used = set()
    for name, ln, krng, srng, depth, surf, base in runs(with_tie):
        ds = []
        xos = [(a, b) for n, a, b, *_ in DRIVEWAYS if n == name] if krng else []
        if krng:
            for d in sorted(set(round(v, 1) for v in drops.get((ln.o, round(ln.F, 1)), []))):
                if krng[0] + DROP_SPAN <= d <= krng[1] - DROP_SPAN:
                    ds.append(d)
                    used.add((ln.o, round(ln.F, 1), d))
        key = "pavers" if surf == "pavers" else "walk_" + ln.o
        mat = c.mat[key]
        back = WALK1 if base else depth
        whole = ln.rect(srng[0], srng[1], 0.0, depth)
        if not c.ok(whole, lv["q0"], sw, "sidewalk %s" % name):
            continue
        # kerb, split round the dropped kerbs and the vehicle crossovers
        if krng:
            holes = sorted([(d - DROP_SPAN, d + DROP_SPAN) for d in ds] + xos)
            for a, b in cut(krng[0], krng[1], holes):
                c.count("kerb runs", ln.run(c.B, "kerb", c.m["kerb"], c.mat["granite"], a, b, sw))
            for a, b in cut(krng[0], krng[1], holes):        # surface behind the kerb, outside the dropped kerbs
                r = ln.rect(a, b, KERB_W, back)
                c.B.box(key, mat, r[0], r[1], r[2], r[3], lv["bot"], sw)
            for d in ds:                                     # behind a dropped kerb's landing, on a deep promenade
                if back > WALK1 + 0.5:
                    r = ln.rect(d - DROP_SPAN, d + DROP_SPAN, WALK1, back)
                    c.B.box(key, mat, r[0], r[1], r[2], r[3], lv["bot"], sw)
                ln.put(c.B, "drop_kerb", c.m["drop_kerb"], c.mat["granite"], d, 0.0, sw)
                ln.put(c.B, "drop_ramp", c.m["drop_ramp"], mat, d, 0.0, sw)
                ln.put(c.B, "drop_tactile", c.m["drop_tactile"], c.mat["tactile"], d, 0.0, sw)
                c.count("dropped kerbs")
            for a, b in xos:                                 # vehicle crossover: laid kerb, ramp, then level footway
                zk = lv["asph"] + XO_KERB
                r = ln.rect(a, b, 0.0, KERB_W)
                c.B.box("xo_kerb", c.mat["granite"], r[0], r[1], r[2], r[3], lv["bot"], zk)
                (ax, ay), (bx, by) = ln.at((a + b) / 2, KERB_W), ln.at((a + b) / 2, KERB_W + XO_RAMP)
                c.B.wedge("xo_ramp", mat, ax, ay, zk, bx, by, sw - 0.3, b - a, 20.0)
                r = ln.rect(a, b, KERB_W + XO_RAMP, back)
                c.B.box(key, mat, r[0], r[1], r[2], r[3], lv["bot"], sw)
                c.count("vehicle crossovers")
            flush = cut(srng[0], srng[1], [krng])
        else:
            flush = [srng]
        for a, b in flush:                                   # no kerb here: the footway meets the raised road end
            r = ln.rect(a, b, 0.0, back)
            c.B.box(key, mat, r[0], r[1], r[2], r[3], lv["bot"], sw)
        if base:
            c.count("base runs", ln.run(c.B, "base_course", c.m["base_course"], c.mat["base"], srng[0], srng[1], sw,
                                        WALK1))
        # drain grates in the gutter, every 30 m or so, on the flat road only and clear of the dropped kerbs
        if krng:
            d0 = max(krng[0], FLAT_X[0]) if ln.o == "h" else krng[0]
            d1 = min(krng[1], FLAT_X[1]) if ln.o == "h" else krng[1]
            for p in drain_spots(d0, d1):
                if all(abs(p - d) > DROP_SPAN + 60.0 for d in ds) and all(not (a - 60.0 < p < b + 60.0) for a, b in xos):
                    ln.put(c.B, "drain", c.m["plate"], c.mat["grate"], p, -GUT_W / 2, lv["asph"] + 0.5,
                           0.36, 0.70, 3.0, shadow=False)
                    c.count("drains")
        c.count("sidewalks")
    wanted = {(o, F, round(d, 1)) for (o, F), ds in drops.items() for d in ds}
    left = sorted(wanted - used)
    log("sidewalks: %d straight runs, %d kerb pieces, %d dropped kerbs, %d vehicle crossovers, %d base course runs, "
        "%d drains" % (c.st.get("sidewalks", 0), c.st.get("kerb runs", 0), c.st.get("dropped kerbs", 0),
                       c.st.get("vehicle crossovers", 0), c.st.get("base runs", 0), c.st.get("drains", 0)))
    if left:
        log("crossing ends with no kerb long enough for a dropped kerb: %s" % "; ".join("%s %s @ %s" % t for t in left))


def build_plain(c):
    lv = c.lv
    n = 0
    for x0, x1, y0, y1, surf in plain_paving():
        if c.ok((x0, x1, y0, y1), lv["q0"], lv["sw"], "paving %.0f..%.0f x %.0f..%.0f" % (x0, x1, y0, y1)):
            c.B.box(surf, c.mat[surf], x0, x1, y0, y1, lv["bot"], lv["sw"])
            n += 1
    log("waterfront walks and street ends: %d of %d paved" % (n, len(plain_paving())))
    # a row of steel bollards across each raised street end, so cars stop where the promenade starts
    nb = 0
    for xb in (END_X[0] - 60.0, END_X[1] + 60.0):
        for y0, y1 in (S_C, N_C):
            for y in spread(y0 + 110.0, y1 - 110.0, 160.0):
                if not c.ok((xb - 12, xb + 12, y - 12, y + 12), lv["sw"] + 0.5, lv["sw"] + 95.0,
                            "bollard at %.0f,%.0f" % (xb, y)):
                    continue
                c.B.cyl("bollard", c.mat["steel"], xb, y, lv["sw"] - 1.0, lv["sw"] + 90.5, 9.0)
                c.B.cyl("bollard_cap", c.mat["steel"], xb, y, lv["sw"] + 90.0, lv["sw"] + 93.0, 10.5)
                c.B.cyl("bollard_led", c.mat["led"], xb, y, lv["sw"] + 74.0, lv["sw"] + 78.0, 9.6, shadow=False)
                nb += 1
    log("bollards: %d" % nb)


def build_corners(c):
    lv = c.lv
    n = 0
    for x, y, yaw in corners():
        r = (x - SIDEWALK, x + SIDEWALK, y - SIDEWALK, y + SIDEWALK)
        if c.ok(r, lv["q0"], lv["sw"], "kerb return at %.0f,%.0f" % (x, y)):
            c.B.add("corner_pad", c.m["corner_pad"], c.mat["walk_h"], xform(x, y, lv["sw"], yaw))
            c.B.add("kerb_arc", c.m["kerb_arc"], c.mat["granite"], xform(x, y, lv["sw"], yaw))
            n += 1
    log("kerb returns: %d of %d" % (n, len(corners())))


def build_lots(c):
    lv = c.lv
    n = 0
    for name, x0, x1, y0, y1 in BLOCKS:
        if c.ok((x0, x1, y0, y1), lv["q0"], lv["lot"], "lot %s" % name):
            c.B.box("lot", c.mat["lot"], x0, x1, y0, y1, lv["bot"], lv["lot"])
            n += 1
    log("lots: %d of %d laid" % (n, len(BLOCKS)))


def build_markings(c, cross, with_tie):
    lv = c.lv
    z0, z1 = lv["asph"] - 0.2, lv["asph"] + 0.5
    n = 0

    def paint(mat_key, x0, x1, y0, y1, zb=z0, zt=z1):
        nonlocal n
        if (zb != z0) or c.on_asphalt(x0, x1, y0, y1):
            c.B.box("paint_" + mat_key, c.mat[mat_key], x0, x1, y0, y1, zb, zt, shadow=False)
            n += 1

    def lines(axis, centre, a0, a1):
        if a1 - a0 < 600.0:          # no stubs of line between two features
            return
        for d in (-20.0, 20.0):
            if axis == "x":
                paint("yellow", a0, a1, centre + d - 6.0, centre + d + 6.0)
            else:
                paint("yellow", centre + d - 6.0, centre + d + 6.0, a0, a1)
        for d in (-EDGE_LINE, EDGE_LINE):
            if axis == "x":
                paint("white", a0, a1, centre + d - 7.5, centre + d + 7.5)
            else:
                paint("white", centre + d - 7.5, centre + d + 7.5, a0, a1)

    for cyy in ((S_C[0] + S_C[1]) / 2, (N_C[0] + N_C[1]) / 2):
        mouth = [(TIE_C[0] - 300.0, TIE_C[1] + 300.0)] if (with_tie and cyy < 0) else []   # Gate Avenue's mouth
        for s0, s1 in ((FLAT_X[0] + 300.0, AVE[0] - LINE_GAP), (AVE[1] + LINE_GAP, FLAT_X[1] - 300.0)):
            for a0, a1 in cut(s0, s1, mouth):
                lines("x", cyy, a0, a1)
    cx = (AVE_C[0] + AVE_C[1]) / 2
    lines("y", cx, ROW_S[0] + LINE_GAP, CANAL[0] - 100.0)       # to 2.5 m short of the canal crossings' stop bars
    lines("y", cx, CANAL[1] + 100.0, ROW_N[1] - LINE_GAP)
    for cr in cross:
        if cr.get("raised"):
            for b in cr["bars"]:
                paint("white", b[0], b[1], b[2], b[3], lv["table"] - 0.2, lv["table"] + 0.5)
            continue
        for b in cr["bars"] + cr["stops"]:
            paint("white", b[0], b[1], b[2], b[3])
    # manholes: one in each street stretch, one in each junction, in a lane between the wheel paths
    disc = []
    for cyy in ((S_C[0] + S_C[1]) / 2, (N_C[0] + N_C[1]) / 2):
        disc += [((FLAT_X[0] + AVE[0]) / 2, cyy - 175.0), ((AVE[1] + FLAT_X[1]) / 2, cyy + 175.0), (cx + 175.0, cyy - 175.0)]
    disc += [(cx - 175.0, (ROW_S[0] + CANAL[0]) / 2), (cx + 175.0, (ROW_N[0] + ROW_N[1]) / 2)]
    for k, (x, y) in enumerate(disc):
        if c.on_asphalt(x - 36, x + 36, y - 36, y + 36):
            c.B.add("manhole", c.m["disc"], c.mat["iron"], xform(x, y, lv["asph"] + 0.35, (k * 47) % 360, 0.7, 0.7, 3.0),
                    shadow=False)
            c.count("manholes")
    log("markings: %d paint pieces (%d zebras), %d manholes" % (n, len(cross), c.st.get("manholes", 0)))


def street_lamp(c, x, y, dx, dy, sw=None, asph=None):
    """street_traffic.py's lamp: base plate, tapered pole, collar, curved arm, flat LED head over the road."""
    B, pole, lens = c.B, c.mat["pole"], c.mat["lens"]
    lv = {"sw": c.lv["sw"] if sw is None else sw, "asph": c.lv["asph"] if asph is None else asph}
    top = lv["asph"] + LAMP_TOP
    yaw = math.degrees(math.atan2(dy, dx))
    B.box("lamp_base", pole, x - 38, x + 38, y - 38, y + 38, lv["sw"] - 1.0, lv["sw"] + 8.0)
    B.add("lamp_pole", c.m["pole"], pole, xform(x, y, (lv["sw"] + top) / 2.0, 0.0, 15.0 / 50.0, 15.0 / 50.0,
                                                (top - lv["sw"]) / 100.0))
    B.cyl("lamp_collar", pole, x, y, top - 90.0, top - 68.0, 11.5)
    B.cyl("lamp_led", c.mat["led"], x, y, lv["sw"] + 300.0, lv["sw"] + 304.0, 14.5, shadow=False)
    pts = []
    for i in range(5):
        s = i / 4.0
        pts.append((x + dx * LAMP_REACH * s, y + dy * LAMP_REACH * s, top - 40.0 + 74.0 * (1.0 - (1.0 - s) ** 2)))
    for p0, p1 in zip(pts[:-1], pts[1:]):
        B.beam("lamp_arm", pole, p0, p1, 8.0, 9.0)
    hx, hy, hz = pts[-1]
    B.add("lamp_housing", CUBE, pole, xform(hx, hy, hz + 6.0, yaw, 1.50, 0.46, 0.14))
    B.add("lamp_lens", CUBE, lens, xform(hx, hy, hz - 1.5, yaw, 1.30, 0.34, 0.03), False)


def promenade_lamp(c, x, y):
    """A 4.5 m post-top lantern: square plinth, slim tapered pole, flat round canopy with a glowing underside."""
    B, lv, pole = c.B, c.lv, c.mat["pole"]
    z = lv["sw"]
    top = z + PLAMP_H
    B.box("plamp_plinth", pole, x - 20, x + 20, y - 20, y + 20, z - 1.0, z + 6.0)
    B.add("plamp_pole", c.m["pole"], pole, xform(x, y, (z + 6.0 + top) / 2.0, 0.0, 9.0 / 50.0, 9.0 / 50.0,
                                                 (top - z - 6.0) / 100.0))
    B.cyl("plamp_neck", pole, x, y, top - 2.0, top + 12.0, 4.0)
    B.cyl("plamp_cap", pole, x, y, top + 12.0, top + 18.0, 32.0)
    B.cyl("plamp_lens", c.mat["lens"], x, y, top + 10.0, top + 11.5, 28.0, shadow=False)
    B.cyl("plamp_led", c.mat["led"], x, y, z + 260.0, z + 264.0, 9.0, shadow=False)


def build_lamps(c, with_tie):
    lv = c.lv
    placed = []
    for x, y, kind, dx, dy in lamp_plan(with_tie):
        h = LAMP_TOP + 30.0 if kind == "street" else PLAMP_H + 20.0
        if not c.ok((x - 40, x + 40, y - 40, y + 40), lv["sw"] + 0.5, lv["asph"] + h,
                    "%s lamp at %.0f,%.0f" % (kind, x, y), margin=20.0):
            continue
        if kind == "street":
            street_lamp(c, x, y, dx, dy)
        else:
            promenade_lamp(c, x, y)
        c.clear.claim(x - 40, x + 40, y - 40, y + 40, lv["sw"], lv["asph"] + h)
        placed.append((x, y, kind, dx, dy))
    log("lamps: %d street lamps, %d promenade lanterns placed (of %d planned)"
        % (sum(1 for p in placed if p[2] == "street"), sum(1 for p in placed if p[2] != "street"),
           len(lamp_plan(with_tie))))
    return placed


def build_tie(c, gz):
    """Gate Avenue: the raised zebra table over the south coping, the 4 % ramp down onto bay_ground_south and a level
    stub at the ground asphalt height. Returns True when it was built."""
    lv, B = c.lv, c.B
    tr = tie_rects()
    top = lv["table"]
    y_top, y_foot = TABLE_Y[0], PAD[2] - TIE_RUN
    y_end = y_foot - STUB_L
    # clearance, in slices so the slab and the rock apron under the ramp's upper end don't count against it
    checks = [(tr["table_road"], lv["q0"], top, "Gate table"),
              (tr["rise"], lv["q0"], top, "Gate rise"),
              ((TIE[0], TIE[1], PAD[2] - 600.0 + 1.0, y_top), APRON_TOP + 0.5, top, "Gate ramp over the apron"),
              ((TIE[0], TIE[1], y_foot, PAD[2] - 600.0 - 1.0), gz - GROUND_ASPH + 0.5, top, "Gate ramp"),
              ((TIE[0], TIE[1], y_end, y_foot), gz - GROUND_ASPH + 0.5, gz + 16.0, "Gate stub")]
    checks += [(r, lv["q0"], top, "Gate table footway") for r in tr["table_walks"]]
    for r, z0, z1, what in checks:
        if not c.ok(r, z0, z1, what, margin=0.0):
            log("Gate Avenue not built (%s blocked)" % what)
            return False
    g, asph, walk, gran = KERB_W, c.mat["asph"], c.mat["walk_v"], c.mat["granite"]
    # on the pad: the rise from the road to the table, and the table (road part, then its footway parts)
    r = tr["rise"]
    B.wedge("asphalt_ramp", asph, (r[0] + r[1]) / 2, r[3], lv["asph"], (r[0] + r[1]) / 2, r[2], top, r[1] - r[0], 22.0)
    r = tr["table_road"]
    B.box("gate_table", asph, r[0], r[1], r[2], r[3], APRON_TOP - 1.0, top)
    for r in tr["table_walks"]:
        B.box("gate_table_walk", c.mat["walk_h"], r[0], r[1], r[2], r[3], APRON_TOP - 1.0, top)   # runs along x
    # off the pad: road, kerbs (reveal growing from 0 at the table to 15 cm at the foot), footways, granite edges
    zr0, zr1 = top, gz
    zw0, zw1 = top, gz + 15.0
    cx = (TIE_C[0] + TIE_C[1]) / 2
    B.wedge("gate_ramp_road", asph, cx, y_top, zr0, cx, y_foot, zr1, TIE_C[1] - TIE_C[0], 70.0)
    for x0, x1 in ((TIE_C[0] - g, TIE_C[0]), (TIE_C[1], TIE_C[1] + g)):
        B.wedge("gate_ramp_kerb", gran, (x0 + x1) / 2, y_top, zw0, (x0 + x1) / 2, y_foot, zw1, x1 - x0, 90.0)
    for x0, x1 in ((TIE[0] + EDGE_W, TIE_C[0] - g), (TIE_C[1] + g, TIE[1] - EDGE_W)):
        B.wedge("gate_ramp_walk", walk, (x0 + x1) / 2, y_top, zw0, (x0 + x1) / 2, y_foot, zw1, x1 - x0, 90.0)
    for x0, x1 in ((TIE[0], TIE[0] + EDGE_W), (TIE[1] - EDGE_W, TIE[1])):
        B.wedge("gate_ramp_edge", gran, (x0 + x1) / 2, y_top, zw0, (x0 + x1) / 2, y_foot, zw1, x1 - x0, 130.0)
    # the level stub at the ramp foot, built like a downtown street: kerb with gutter, concrete, base course
    gb = gz - GROUND_ASPH - 1.0
    B.box("gate_stub", asph, TIE_C[0] - g, TIE_C[1] + g, y_end, y_foot, gb, gz)
    swz = gz + 15.0
    for ln, back in ((Line("v", TIE_C[0], -1), TIE_C[0] - TIE[0]), (Line("v", TIE_C[1], 1), TIE[1] - TIE_C[1])):
        ln.run(B, "kerb", c.m["kerb"], gran, y_end, y_foot, swz)
        rr = ln.rect(y_end, y_foot, KERB_W, back - 30.0)
        B.box("gate_stub_walk", walk, rr[0], rr[1], rr[2], rr[3], gb, swz)
        ln.run(B, "base_course", c.m["base_course"], c.mat["base"], y_end, y_foot, swz, back - 30.0)
    B.add("manhole", c.m["disc"], c.mat["iron"], xform(cx + 175.0, (y_end + y_foot) / 2, gz + 0.35, 31.0, 0.7, 0.7, 3.0),
          False)
    # the double yellow centre line on the stub
    for d in (-20.0, 20.0):
        B.box("paint_yellow", c.mat["yellow"], cx + d - 6.0, cx + d + 6.0, y_end + 100.0, y_foot - 100.0, gz - 0.2,
              gz + 0.5, shadow=False)
    # a lamp each side of the stub, heads over the road
    for x, y, _k, d, _dy in tie_lamp_spots():
        if c.ok((x - 40, x + 40, y - 40, y + 40), swz + 0.5, gz + LAMP_TOP + 30.0, "Gate Avenue lamp", margin=20.0):
            street_lamp(c, x, y, d, 0.0, swz, gz)
            c.tie_lamps.append((x, y, "street", d, 0.0))
    log("Gate Avenue: table top %.1f, ramp %.1f -> %.1f over y %.0f..%.0f, stub to y %.0f at %.1f"
        % (top, zr0, zr1, y_top, y_foot, y_end, gz))
    return True


# ------------------------------------------------------------------ run
def run():
    if PLAN_ONLY:
        lv = levels(PAD_TOP)
        write_json(plan_json(lv, True))
        return
    import city_clear as CC
    mine = [a for a in EAS.get_all_level_actors() if a.get_actor_label().startswith(P)]
    first_run = not mine
    for a in mine:
        EAS.destroy_actor(a)
    log("first run: %s; destroyed %d old %s* actors (only my own)" % (first_run, len(mine), P))

    hide_old_towers(first_run)

    # the pad stands in the bay: city_clear's water guard is for open water, this is a dry seawall slab
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    pz = measure_pad(clear)
    lv = levels(pz)
    log("levels: asphalt %.2f, sidewalk %.2f, lot %.2f, Gate table %.2f (coping top %.1f)"
        % (lv["asph"], lv["sw"], lv["lot"], lv["table"], COPING_TOP))
    meshes, mats = load_assets()
    c = Ctx(Batch(), clear, meshes, mats, lv)

    gz = tie_check(clear, lv)
    with_tie = gz is not None
    if with_tie:
        with_tie = build_tie(c, gz)
    cross = crossings(with_tie)
    build_asphalt(c, with_tie)
    build_runs(c, with_tie, collect_drops(cross))
    build_plain(c)
    build_corners(c)
    build_lots(c)
    build_markings(c, cross, with_tie)
    placed = build_lamps(c, with_tie) + c.tie_lamps
    c.B.flush()
    write_json(plan_json(lv, with_tie, gz, placed))
    log("globe block for job 69: %s" % globe_block())
    log("skipped %d spots that were not clear" % clear.skipped)


try:
    run()
except Exception as e:  # noqa: BLE001
    log("FAILED: %s\n%s" % (e, traceback.format_exc()[-1800:]))
try:
    with open(LOG_PATH, "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
