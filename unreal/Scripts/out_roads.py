"""Job 34, out_roads: outskirts streets, the downtown grid carried out past the city edge.

Ryan (Dec 11): "Get all those agents working on shit in the city. I want to blast the fuck out of it to make it grow.
Don't tear anything down. Just add new shit where needed. Outskirts of the city to expand the city."

SWARM.md job 34, word for word: Every street in `NEW_AVENUES` and `NEW_CROSS_STREETS` (plus `PASEO_NORTH`
where it's dry land and clear): asphalt following the ground, kerbs, 5 m sidewalks, lane markings, zebra crossings
at the junctions, lamps every 25 m and street trees between them (reuse the part builders from `street_traffic.py` /
`city_grid.py`, new prefix). Where a new street meets an existing one, butt the asphalt edge to edge at the existing
height (no overlap, no step). Stop a street where it gets steeper than `SLOPE_ROAD` or runs into something; log where.

What it builds (label prefix oroadx_, folder City/Outskirts/Roads; additions only: at the start it destroys only its
own oroadx_ actors, it hides, moves and deletes nothing else, and it makes no new assets):
- Every street of outskirts_plan.NEW_AVENUES and NEW_CROSS_STREETS, plus PASEO_NORTH. The three north cross streets
  run on east past x -7330 to the Paseo north, so they meet it in T junctions (the north edge road and the Paseo meet
  at the tram loop's corner, x -4330 y 60000).
- The downtown cross-section, from city_grid's own meshes and materials: 20 m asphalt carriageway (the tyre-track
  asphalt instances, junction asphalt in the junctions), granite kerbs with their gutter, 5 m sidewalks (concrete
  25..470, granite base course 470..500), kerb returns (r 5 m) at every corner between two legs, straight kerbs across
  a closed side, concave fillets (r 6 m) at the outer corners, double yellow centre lines, dashed lane lines, parking
  edge lines and bay ticks, zebra crossings (17 bars) and stop bars on the approaching lanes at every junction leg,
  dropped kerbs with tactile paving at both ends of every zebra, gutter drains and manholes.
- The four roads the tram loop runs down (north and south edge roads, outer avenue, Paseo north) get a 2 m raised,
  planted median on the centre line for its columns (district_plan: "never into a lane"); the Paseo north's median
  carries on the downtown Paseo median exactly (x -4430..-4230).
- Tyre tracks: the outskirts streets sit on downtown's 12 m street lattice with its 20 m carriageway, so the Avenue and
  Cross asphalt's tracks land in their lanes and run on from downtown's. The three tram roads other than the Paseo
  north have their lanes pushed out by the median, so they get the track-free junction asphalt. The Paseo north keeps
  the Paseo asphalt and downtown's Paseo lane markings (parking edge 2.5 m off the kerb, lane line 3.25 m inside it),
  which its tracks are laid for, so the lanes and tracks carry straight on across the tie.
- Lamps every 25 m on both sidewalks and a street tree between each pair (street_traffic's lamp and tree builders,
  copied below under this prefix, with its SM_Traf_* meshes and materials). None inside a tram station's zone, where
  the stair and lift cores land on the sidewalks.

How it follows the ground (the land out here is ungraded):
- Ground is traced every 2.5 m along each street at the centre line, both kerb lines and both sidewalk backs. The
  road profile is the lowest line that stays above all of them (sidewalk backs never below the ground, asphalt never
  in it) and never steeper than SLOPE_ROAD (10 %); pieces are pitched vertex to vertex, so road, kerbs, sidewalks and
  paint follow it with no steps. The road is level across; where the ground falls away the sidewalk ends in a
  granite retaining edge (and a railing where the drop is over 60 cm).
- Junctions are level (they take the highest ground under them, then are raised where a leg needs it). Each street
  link between two junctions meets both at their own height.
- Where a new street meets an existing one (the downtown edge roads and the Paseo), its asphalt starts at the
  existing asphalt height (-3798) edge to edge on the tie line. The downtown edge roads keep a continuous outer
  sidewalk across every mouth; the new street's sidewalks meet its base course flush, and a 1.8 m asphalt ramp
  takes cars from the downtown kerb top down to the new road (a continuous-footway entry, logged for the PC).
- A street stops (logged with the place and the reason) where there is no ground, where the ground rises faster than
  10 %, where it would need more than MAX_FILL of fill, or where its carriageway runs into anything city_clear calls
  an obstacle (protected areas and the bay included). The stopped end gets a granite end wall and a kerb across.
  A sidewalk stretch that is blocked (an existing building or deck on it) is left out and its kerb gets a finished
  back; that's logged too.

Run in the live editor (PC session only, after city_grid.py and street_traffic.py, whose assets it reuses):
    py "Scripts/out_roads.py"
Log: out_roads.txt next to this script.
"""

import bisect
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
ML = unreal.MathLibrary

P = "oroadx_"
FOLDER = "City/Outskirts/Roads"
GRID = "/Game/City/Grid"
GRID_MESH = GRID + "/Meshes"
TRAF = "/Game/City/Traffic"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

# ---- downtown cross-section (city_grid.py), relative to the local asphalt top z
DT_ASPH = -3798.0            # downtown asphalt top: every tie starts at this height
REVEAL = 15.0                # kerb / sidewalk top above the asphalt
DT_SW = DT_ASPH + REVEAL     # downtown sidewalk / base course top (-3783)
SIDEWALK = CP.SIDEWALK       # 500
KERB_W = 25.0
WALK1 = 470.0                # concrete 25..470, base course 470..500
GUT_W = 40.0
LANE = 375.0
RF = 600.0                   # concave fillet radius (the mesh's)
XW0, XW1 = 250.0, 650.0      # zebra band, from the block line
STOP0, STOP1 = 750.0, 790.0  # stop bar, from the block line
DROP_SPAN = 350.0            # half length of a dropped-kerb module
LINE_GAP = 900.0             # lane lines start this far from a block line
PAINT_UP = 0.5               # paint top above the asphalt
NO_SHADOW = ("paint_white", "paint_yellow", "drain", "manhole", "lamp_lens")

# ---- profile
K = OP.SLOPE_ROAD            # max grade, 10 %
VSTEP = 250.0                # ground sample / vertex spacing along a street
CHUNK = 1000.0               # clearance is checked 10 m at a time
MAX_FILL = 300.0             # most fill under a road (cm) before it counts as "too steep"; more: stop
ADJUST = 150.0               # most a junction is raised to meet a leg
WEDGE = 180.0                # continuous-footway ramp at a tie to a downtown edge road (1:12)
END_WALL = 30.0              # granite wall across a stopped end
MED_HALF = 100.0             # tram-road median: 2 m, kerb faces at +-100
RAIL_DROP = 60.0             # railing on a sidewalk back that drops more than this

# ---- lamps and trees (street_traffic.py)
LAMP_TOP = 850.0
LAMP_REACH = 190.0
LAMP_IN = 65.0               # pole centre in from the kerb face
TREE_IN = 150.0              # trunk centre in from the kerb face
LAMP_EVERY = 2500.0
SP_PLANE = dict(H=(600, 900), crown=0.36, rz=0.28, fork_abs=250.0, scaf=(4, 5), n=95, bark="bark_dark")
SP_COL = dict(H=(720, 900), crown=0.22, rz=0.34, fork_abs=250.0, scaf=(4, 5), n=80, bark="bark_dark")
STATION_KEEP = DP.TRAM_STATION_LEN / 2.0 + 700.0   # no lamp or tree this close (along) to a tram station centre

PASEO_C = (OP.PASEO_NORTH[0] + OP.PASEO_NORTH[1]) / 2.0          # -4330
PASEO_HC = (OP.PASEO_NORTH[1] - OP.PASEO_NORTH[0]) / 2.0 - KERB_W  # 975: kerb faces at -5305 / -3355, like downtown
PASEO_EAST = PASEO_C + PASEO_HC + SIDEWALK                        # -2855: east edge of the Paseo north's sidewalk
TRAM_ROADS = {("x", 60000.0), ("x", -72000.0), ("y", -89830.0), ("y", PASEO_C)}
TRAM_P = "tramx_"            # tram_line.py's prefix: its ground-level columns stand in the tram roads' median

L = []
counts = {}
stops = []
tram_cols = []               # (x, y, r) of tram columns already standing in a median strip (tram built first)


def log(msg):
    L.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    counts[key] = counts.get(key, 0) + n


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def xform_axes(loc, X, Z, scale):
    """A transform at loc whose local x is X and local z is Z (both unit, orthogonal)."""
    rot = ML.make_rot_from_xz(unreal.Vector(*X), unreal.Vector(*Z))
    return unreal.Transform(unreal.Vector(*loc), rot, unreal.Vector(*scale))


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _unit(a):
    n = math.sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2]) or 1.0
    return (a[0] / n, a[1] / n, a[2] / n)


# ------------------------------------------------------------------ instancing
_sds = [None]


def ism_actor(label, sm, mat_list, transforms, shadow=True):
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
    comp.set_editor_property("cast_shadow", shadow)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Instances queued by part key (one mesh, one material, one shadow flag per key); flush() spawns one actor each."""

    def __init__(self):
        self.q = {}

    def add(self, key, mesh, mat, t, shadow=True):
        self.q.setdefault(key, (mesh, mat, [], shadow))[2].append(t)

    addk = add

    def box(self, key, x0, x1, y0, y1, z0, z1, mat, yaw=0.0, shadow=True):
        if abs(x1 - x0) < 0.05 or abs(y1 - y0) < 0.05 or abs(z1 - z0) < 0.05:
            return
        self.add(key, CUBE, mat, xform((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, yaw,
                                       abs(x1 - x0) / 100, abs(y1 - y0) / 100, abs(z1 - z0) / 100), shadow)

    def cyl(self, key, x, y, z0, z1, r, mat, mesh=CYL):
        self.add(key, mesh, mat, xform(x, y, (z0 + z1) / 2, 0.0, r / 50, r / 50, (z1 - z0) / 100))

    def ell(self, key, x, y, z, rx, ry, rz, mat, yaw=0.0):
        self.add(key, SPHERE, mat, xform(x, y, z, yaw, rx / 50, ry / 50, rz / 50))

    def seg(self, key, p0, p1, r, mesh, mat):
        """A z-up, 100 cm tall, 50 cm radius mesh stretched from p0 (its bottom) to p1 (its top)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1e-6:
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self.add(key, mesh, mat, xform((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2,
                                       yaw, r / 50, r / 50, ln / 100, pitch=pitch))

    def beam(self, key, p0, p1, w, h, mat):
        """A cube beam from p0 to p1, w wide and h tall (cross-section), straight in yaw and pitch."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        d = math.hypot(dx, dy)
        ln = math.sqrt(d * d + dz * dz)
        yaw = math.degrees(math.atan2(dy, dx)) if d > 0.01 else 0.0
        pitch = math.degrees(math.atan2(dz, d)) if d > 0.01 else 90.0
        self.add(key, CUBE, mat, xform((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2, yaw,
                                       ln / 100, w / 100, h / 100, pitch=pitch))

    def flush(self):
        n = 0
        for key, (mesh, mat, ts, shadow) in sorted(self.q.items()):
            ism_actor(key, mesh, [mat], ts, shadow and key not in NO_SHADOW)
            n += len(ts)
            bump("inst_" + key, len(ts))
        k = len(self.q)
        self.q = {}
        log(f"instanced {n} pieces in {k} actors")
        return n


# ------------------------------------------------------------------ assets (made by city_grid.py / street_traffic.py)
def load_assets():
    missing = []

    def need(path):
        a = unreal.load_asset(path)
        if a is None:
            missing.append(path)
        return a

    M = {k: need(f"{GRID}/{n}") for k, n in (
        ("asph_avenue", "MI_Grid_Asphalt_Avenue"), ("asph_cross", "MI_Grid_Asphalt_Cross"),
        ("asph_junction", "MI_Grid_Asphalt_Junction"), ("asph_paseo", "MI_Grid_Asphalt_Paseo"),
        ("walk_x", "MI_Grid_WalkX"), ("walk_y", "MI_Grid_WalkY"), ("granite", "MI_Grid_Granite"),
        ("base", "MI_Grid_BaseCourse"), ("white", "MI_Grid_PaintWhite"), ("yellow", "MI_Grid_PaintYellow"),
        ("tactile", "MI_Grid_Tactile"), ("drain", "MI_Grid_Grate"), ("iron", "MI_Grid_Manhole"),
        ("soil", "MI_Grid_Soil"), ("shrub", "MI_Grid_Shrub"))}
    M.update({k: need(f"{TRAF}/{n}") for k, n in (
        ("pole", "M_Traf_Pole"), ("lens", "M_Traf_Lens"), ("grate", "M_Traf_Grate"),
        ("bark_dark", "MI_Traf_BarkDark"), ("leaf_s0", "MI_Traf_Leaf_s0"), ("leaf_s1", "MI_Traf_Leaf_s1"),
        ("leaf_s2", "MI_Traf_Leaf_s2"), ("leaf_s3", "MI_Traf_Leaf_s3"))})
    S = {k: need(f"{GRID_MESH}/{n}") for k, n in (
        ("kerb", "SM_Grid_Kerb"), ("kerb_free", "SM_Grid_KerbFree"), ("base_course", "SM_Grid_BaseCourse"),
        ("kerb_arc", "SM_Grid_KerbArc"), ("corner_pad", "SM_Grid_CornerPad"), ("kerb_fillet", "SM_Grid_KerbFillet"),
        ("fillet_pad", "SM_Grid_FilletPad"), ("drop_kerb", "SM_Grid_DropKerb"), ("drop_ramp", "SM_Grid_DropRamp"),
        ("drop_tactile", "SM_Grid_DropTactile"), ("disc", "SM_Grid_Disc"), ("plate", "SM_Grid_Plate"))}
    S.update({k: need(f"{TRAF}/{n}") for k, n in (
        ("pole", "SM_Traf_Pole"), ("flare", "SM_Traf_Flare"), ("trunk", "SM_Traf_Trunk"), ("limb", "SM_Traf_Limb"),
        ("leafA", "SM_Traf_LeafA"), ("leafB", "SM_Traf_LeafB"))})
    S["rho_trunk"], S["rho_limb"] = 0.80, 0.62
    if missing:
        raise RuntimeError("missing assets (run city_grid.py and street_traffic.py first): " + ", ".join(missing))
    return M, S


# ------------------------------------------------------------------ streets, junctions, links
def make_streets():
    """Every street: ax 'y' (avenue, runs along y) or 'x' (cross street), c = its centre line across, a0..a1 its extent
    along, hc = carriageway half width (kerb face), hb = hc + 5 m sidewalk (block line)."""
    out = []
    for i, (x0, x1, y0, y1) in enumerate(OP.NEW_AVENUES):
        out.append(dict(name=f"ave{i}", ax="y", c=(x0 + x1) / 2.0, hc=(x1 - x0) / 2.0 - SIDEWALK, a0=y0, a1=y1,
                        mat="asph_avenue"))
    for i, (x0, x1, y0, y1) in enumerate(OP.NEW_CROSS_STREETS):
        if y0 >= OP.PASEO_NORTH[2] - 1.0 and abs(x1 - (-7330.0)) < 1.0:
            x1 = PASEO_EAST                    # on to the Paseo north: a T junction with it
        out.append(dict(name=f"cross{i}", ax="x", c=(y0 + y1) / 2.0, hc=(y1 - y0) / 2.0 - SIDEWALK, a0=x0, a1=x1,
                        mat="asph_cross"))
    py0, py1 = OP.PASEO_NORTH[2], OP.PASEO_NORTH[3]
    out.append(dict(name="paseo_n", ax="y", c=PASEO_C, hc=PASEO_HC, a0=py0, a1=py1, mat="asph_paseo"))
    for st in out:
        st["hb"] = st["hc"] + SIDEWALK
        st["median"] = any(st["ax"] == a and abs(st["c"] - c) < 1.0 for a, c in TRAM_ROADS)
        if st["median"] and st["name"] != "paseo_n":
            # the Avenue / Cross asphalt lays its tyre tracks for downtown's lanes (0..375..750 off the centre line);
            # a tram road's lanes start at its 2 m median, so those tracks would run off-centre: track-free asphalt
            st["mat"] = "asph_junction"
        st["stations"] = []
        for nm, (sx, sy) in DP.TRAM_STATIONS.items():
            along, across = (sx, sy) if st["ax"] == "x" else (sy, sx)
            if abs(across - st["c"]) < 50.0 and st["a0"] - 1 <= along <= st["a1"] + 1:
                st["stations"].append((nm, along))
    return out


def U(st):
    return (1.0, 0.0) if st["ax"] == "x" else (0.0, 1.0)


def W(st):
    return (0.0, 1.0) if st["ax"] == "x" else (1.0, 0.0)


def SIG(st):
    """+1 when (local x = +w, local y = rot90(+w)) runs along +s; city_grid's kerb meshes are built that way."""
    return -1.0 if st["ax"] == "x" else 1.0


def XY(st, s, v):
    return (s, st["c"] + v) if st["ax"] == "x" else (st["c"] + v, s)


def downtown_rects():
    return list(CP.AVENUES) + list(CP.CROSS_STREETS) + [CP.PASEO_ROAD]


def in_rects(x, y, rects):
    return any(r[0] <= x <= r[1] and r[2] <= y <= r[3] for r in rects)


def make_junctions(streets):
    avs = [s for s in streets if s["ax"] == "y"]
    crs = [s for s in streets if s["ax"] == "x"]
    out = []
    for a in avs:
        for c in crs:
            if not (c["a0"] - 1 <= a["c"] <= c["a1"] + 1 and a["a0"] - 1 <= c["c"] <= a["a1"] + 1):
                continue
            j = dict(id=len(out), av=a, cr=c, x=a["c"], y=c["c"], hx=a["hc"], hy=c["hc"], bx=a["hb"], by=c["hb"],
                     name=f"{a['name']}x{c['name']}")
            j["legs"] = {k: False for k in "WESN"}
            out.append(j)
    return out


def make_links(streets, junctions):
    """The stretches of each street between junction boxes (and from a street's end to its first box)."""
    dt = downtown_rects()
    links = []
    for st in streets:
        boxes = []
        for j in junctions:
            if j["av"] is st:
                boxes.append((j["y"] - j["by"], j["y"] + j["by"], j))
            elif j["cr"] is st:
                boxes.append((j["x"] - j["bx"], j["x"] + j["bx"], j))
        boxes.sort(key=lambda b: b[0])

        def end_node(s, d):
            x, y = XY(st, s + d * 10.0, 0.0)
            return ("T", DT_ASPH) if in_rects(x, y, dt) else None
        cur, node = st["a0"], end_node(st["a0"], -1)
        for lo, hi, j in boxes:
            if lo - cur > 1.0:
                links.append(dict(st=st, s0=cur, s1=lo, A=node, B=("J", j["id"])))
            cur, node = hi, ("J", j["id"])
        if st["a1"] - cur > 1.0:
            links.append(dict(st=st, s0=cur, s1=st["a1"], A=node, B=end_node(st["a1"], 1)))
    return links


def leg_side(st, end):
    """Which side of its junction a link leaves from: end 'A' (junction at the link's low end) or 'B'."""
    if st["ax"] == "y":
        return "N" if end == "A" else "S"
    return "E" if end == "A" else "W"


# ------------------------------------------------------------------ ground
def sample_link(clear, lk):
    st = lk["st"]
    hc, hb = st["hc"], st["hb"]
    n = max(1, int(math.ceil((lk["s1"] - lk["s0"]) / VSTEP - 1e-6)))
    S = [lk["s0"] + (lk["s1"] - lk["s0"]) * i / n for i in range(n + 1)]
    vs = (-(hb - 10.0), -hc, 0.0, hc, hb - 10.0)
    F, GMIN, GN, GP, EN, EP, valid, why = [], [], [], [], [], [], [], []
    for s in S:
        g = [clear.ground(*XY(st, s, v)) for v in vs]
        if any(t is None for t in g):
            F.append(0.0)
            GMIN.append(0.0)
            GN.append(0.0)
            GP.append(0.0)
            EN.append(0.0)
            EP.append(0.0)
            valid.append(False)
            why.append("no ground")
            continue
        F.append(max(g[2] + 2.0, g[1] + 2.0, g[3] + 2.0, g[0] - 13.0, g[4] - 13.0))
        GMIN.append(min(g[1], g[2], g[3]))
        GN.append(min(g[0], g[1]))
        GP.append(min(g[3], g[4]))
        EN.append(g[0])
        EP.append(g[4])
        valid.append(True)
        why.append("")
    # a tie's own sample stands on the downtown sidewalk / base course: it doesn't lift the profile
    for node, j in ((lk["A"], 0), (lk["B"], len(S) - 1)):
        if node and node[0] == "T" and valid[j]:
            F[j] = -1.0e9
    lk.update(S=S, F=F, GMIN=GMIN, GN=GN, GP=GP, EN=EN, EP=EP, valid=valid, why=why, blocked={})


def envelope(S, F):
    E = list(F)
    for j in range(1, len(S)):
        E[j] = max(E[j], E[j - 1] - K * (S[j] - S[j - 1]))
    for j in range(len(S) - 2, -1, -1):
        E[j] = max(E[j], E[j + 1] - K * (S[j + 1] - S[j]))
    return E


def bounds(S, F, zA, zB):
    E = envelope(S, F)
    lo, hi = [], []
    for j in range(len(S)):
        a, b = E[j], 1e9
        if zA is not None:
            d = S[j] - S[0]
            a, b = max(a, zA - K * d), min(b, zA + K * d)
        if zB is not None:
            d = S[-1] - S[j]
            a, b = max(a, zB - K * d), min(b, zB + K * d)
        lo.append(a)
        hi.append(b)
    return lo, hi


def fail_reason(lk, j, lo, hi):
    if not lk["valid"][j]:
        return lk["why"][j] or "blocked"
    if lo > hi + 0.5:
        return f"ground steeper than {K * 100:.0f} %"
    return f"needs {lo - lk['GMIN'][j]:.0f} cm of fill (most {MAX_FILL:.0f})"


def ok_at(lk, j, lo, hi):
    return lk["valid"][j] and lo <= hi + 0.5 and lo - lk["GMIN"][j] <= MAX_FILL


def stub(lk, idx, z0):
    """The longest stretch from the anchored sample idx[0] along idx (indices, in order) that the road can follow,
    anchored at height z0. Returns (indices, Z, why it ended or None when it reached the far end)."""
    if not lk["valid"][idx[0]]:
        return [], [], lk["why"][idx[0]] or "blocked"
    m = 0
    while m + 1 < len(idx) and lk["valid"][idx[m + 1]]:
        m += 1
    sub = idx[:m + 1]
    S = [abs(lk["S"][i] - lk["S"][idx[0]]) for i in sub]
    F = [lk["F"][i] for i in sub]

    def first_bad(e):
        """First sample of sub[:e + 1] the road can't follow when it only has to reach sample e (no look past e)."""
        lo, hi = bounds(S[:e + 1], F[:e + 1], z0, None)
        for t in range(e + 1):
            if not ok_at(lk, sub[t], lo[t], hi[t]):
                return t, lo, hi
        return None, lo, hi
    bad, lo, hi = first_bad(len(sub) - 1)
    end, reason = len(sub) - 1, None
    if bad is not None:
        good, top = 0, len(sub) - 1            # binary search: the longest prefix that works on its own
        while top - good > 1:
            mid_ = (good + top) // 2
            if first_bad(mid_)[0] is None:
                good = mid_
            else:
                top = mid_
        end = good
        t, lo2, hi2 = first_bad(top)
        t = top if t is None else t
        reason = fail_reason(lk, sub[top], lo2[top], hi2[top]) if t >= top else fail_reason(lk, sub[t], lo2[t], hi2[t])
    if reason is None and m + 1 < len(idx):
        reason = lk["why"][idx[m + 1]] or "blocked"
    if end < 1:
        return [], [], reason
    lo, _hi = bounds(S[:end + 1], F[:end + 1], z0, None)
    lo[0] = z0
    return sub[:end + 1], lo, reason


def solve_link(lk, nodes_z):
    """Runs of this link: [(j0, j1, Z for samples j0..j1, endA kind, endB kind)]. Kinds: 'J' meets a built junction
    at its height, 'T' ties to a downtown street at -3798, 'cap' stopped (end wall)."""
    S = lk["S"]
    n = len(S)
    zA, zB = nodes_z(lk["A"]), nodes_z(lk["B"])
    kA = lk["A"][0] if zA is not None else "cap"
    kB = lk["B"][0] if zB is not None else "cap"
    lk["reasons"] = []
    if zA is None and zB is None:
        lk["reasons"].append(("A", S[0], "no built junction or tie at either end to start from"))
        return []
    if zA is not None and zB is not None and all(lk["valid"]):
        lo, hi = bounds(S, lk["F"], zA, zB)
        if all(ok_at(lk, j, lo[j], hi[j]) for j in range(n)):
            lo[0], lo[-1] = zA, zB
            return [(0, n - 1, lo, kA, kB)]
    gap = int(math.ceil(1200.0 / VSTEP))
    fa = fb = None
    if zA is not None:
        sub, Z, why = stub(lk, list(range(n)), zA)
        if sub and sub[-1] == n - 1 and zB is not None:      # reached B but not at B's height: stop short of it
            sub, Z = sub[:max(0, len(sub) - gap)], Z[:max(0, len(sub) - gap)]
            why = "the grade between its two ends is too steep"
        if len(sub) >= 2 and S[sub[-1]] - S[sub[0]] >= 1000.0:
            fa = [sub, Z]
        if why:
            lk["reasons"].append(("A", S[sub[-1]] if sub else S[0], why))
    if zB is not None:
        sub, Z, why = stub(lk, list(range(n - 1, -1, -1)), zB)
        if sub and sub[-1] == 0 and zA is not None:
            sub, Z = sub[:max(0, len(sub) - gap)], Z[:max(0, len(sub) - gap)]
            why = "the grade between its two ends is too steep"
        if len(sub) >= 2 and S[sub[0]] - S[sub[-1]] >= 1000.0:
            fb = [sub, Z]
        if why:
            lk["reasons"].append(("B", S[sub[-1]] if sub else S[-1], why))
    if fa and fb and fa[0][-1] + gap > fb[0][-1]:             # the two stubs meet or overlap: two dead ends
        mid = (S[fa[0][-1]] + S[fb[0][-1]]) / 2.0
        ka_ = [t for t, j in enumerate(fa[0]) if S[j] <= mid - 600.0]
        kb_ = [t for t, j in enumerate(fb[0]) if S[j] >= mid + 600.0]
        fa = [fa[0][:ka_[-1] + 1], fa[1][:ka_[-1] + 1]] if len(ka_) >= 2 else None
        fb = [fb[0][:kb_[-1] + 1], fb[1][:kb_[-1] + 1]] if len(kb_) >= 2 else None
    runs = []
    if fa:
        runs.append((fa[0][0], fa[0][-1], list(fa[1]), kA, "cap"))
    if fb:
        runs.append((fb[0][-1], fb[0][0], list(fb[1][::-1]), "cap", kB))
    return runs


# ------------------------------------------------------------------ geometry helpers (pitched pieces)
class Run:
    """One built stretch of a street: vertices S (along) and Z (asphalt top), ground minima per vertex."""

    def __init__(self, st, lk, j0, j1, Z, endA, endB):
        self.st, self.lk = st, lk
        self.S = lk["S"][j0:j1 + 1]
        self.Z = Z
        self.endA, self.endB = endA, endB
        self.j0 = j0
        self.s0, self.s1 = self.S[0], self.S[-1]
        self.walk_ok = {-1: {}, 1: {}}

    def i_at(self, s):
        return min(max(0, bisect.bisect_right(self.S, s) - 1), len(self.S) - 2)

    def z(self, s):
        i = self.i_at(s)
        a, b = self.S[i], self.S[i + 1]
        t = 0.0 if b - a < 1e-6 else max(0.0, min(1.0, (s - a) / (b - a)))
        return self.Z[i] + (self.Z[i + 1] - self.Z[i]) * t

    def slope(self, s):
        i = self.i_at(s)
        d = self.S[i + 1] - self.S[i]
        return 0.0 if d < 1e-6 else (self.Z[i + 1] - self.Z[i]) / d

    def g(self, key, s0, s1):
        """Lowest ground value `key` (GMIN, GN, GP, EN, EP) over the vertices around s0..s1."""
        i0, i1 = self.i_at(s0), self.i_at(s1) + 1
        arr = self.lk[key]
        return min(arr[self.j0 + i] for i in range(i0, i1 + 1))

    def subsegs(self, a, b):
        out = []
        if b - a < 0.5:
            return out
        i = self.i_at(a)
        while i < len(self.S) - 1 and self.S[i] < b - 1e-6:
            sa, sb = max(a, self.S[i]), min(b, self.S[i + 1])
            if sb - sa > 0.5:
                out.append((sa, sb))
            i += 1
        return out

    def chunk_of(self, s):
        return int((s - self.lk["s0"]) // CHUNK)


def pbox(B, key, mat, st, sa, sb, za, zb, v0, v1, depth, shadow=True):
    """A cube from along sa to sb (top line from za to zb), across v0..v1, `depth` deep under its top."""
    if sb - sa < 0.05 or abs(v1 - v0) < 0.05 or depth < 0.05:
        return
    u, w = U(st), W(st)
    m = (zb - za) / (sb - sa)
    X = _unit((u[0], u[1], m))
    Y = (w[0], w[1], 0.0) if st["ax"] == "x" else (-w[0], -w[1], 0.0)
    Z = _cross(X, Y)
    ln = math.sqrt((sb - sa) ** 2 + (zb - za) ** 2)
    sm, vm, zm = (sa + sb) / 2.0, (v0 + v1) / 2.0, (za + zb) / 2.0
    x, y = XY(st, sm, vm)
    loc = (x - Z[0] * depth / 2.0, y - Z[1] * depth / 2.0, zm - Z[2] * depth / 2.0)
    B.add(key, CUBE, mat, xform_axes(loc, X, Z, (ln / 100.0, abs(v1 - v0) / 100.0, depth / 100.0)), shadow)


def mesh_frame(st, nsgn, m):
    """Axes of a city_grid kerb-type mesh on a street side: local x = nsgn * w (from the kerb face into the sidewalk),
    local y = rot90(local x) pitched by slope m. Returns (X, Z, f) where f = +1 when local y runs along +s."""
    u, w = U(st), W(st)
    f = nsgn * SIG(st)
    X = (nsgn * w[0], nsgn * w[1], 0.0)
    Y = _unit((f * u[0], f * u[1], f * m))
    return X, _cross(X, Y), f


def strip_mesh(B, key, mesh, mat, run, sa, sb, v_face, nsgn, inward=0.0, zup=REVEAL):
    """A straight city_grid mesh (built along local y 0..100) from along sa to sb, face line at v_face, origin moved
    `inward` toward the sidewalk; its z=0 is put at the asphalt top + zup. Pitched along the profile."""
    st = run.st
    for a, b in run.subsegs(sa, sb):
        za, zb = run.z(a) + zup, run.z(b) + zup
        m = (zb - za) / (b - a)
        X, Z, f = mesh_frame(st, nsgn, m)
        s_o, z_o = (a, za) if f > 0 else (b, zb)
        x, y = XY(st, s_o, v_face + nsgn * inward)
        ln = math.sqrt((b - a) ** 2 + (zb - za) ** 2)
        B.add(key, mesh, mat, xform_axes((x, y, z_o), X, Z, (1.0, ln / 100.0, 1.0)), key not in NO_SHADOW)


def centred_mesh(B, key, mesh, mat, run, s, v, nsgn, zup, scale=(1.0, 1.0, 1.0), m=None):
    """A mesh centred on its local origin (drop modules, drains, manholes), pitched with the road at s."""
    st = run.st
    m = run.slope(s) if m is None else m
    X, Z, _f = mesh_frame(st, nsgn, m)
    x, y = XY(st, s, v)
    B.add(key, mesh, mat, xform_axes((x, y, run.z(s) + zup), X, Z, scale), key not in NO_SHADOW)


def flat_line(B, key, mesh, mat, p_a, p_b, n, z, inward=0.0):
    """city_grid's Line.run: a straight mesh from p_a to p_b (world xy, on the kerb face line), local x along n."""
    ld = (-n[1], n[0])
    if (p_b[0] - p_a[0]) * ld[0] + (p_b[1] - p_a[1]) * ld[1] < 0:
        p_a, p_b = p_b, p_a
    ln = math.hypot(p_b[0] - p_a[0], p_b[1] - p_a[1])
    if ln < 0.5:
        return
    yaw = math.degrees(math.atan2(n[1], n[0]))
    B.add(key, mesh, mat, xform(p_a[0] + n[0] * inward, p_a[1] + n[1] * inward, z, yaw, 1.0, ln / 100.0, 1.0))


# ------------------------------------------------------------------ build: one run of a street
def build_run(B, M, S_, run, rng):
    st = run.st
    hc, hb = st["hc"], st["hb"]
    walk = M["walk_x"] if st["ax"] == "x" else M["walk_y"]
    a, b = run.s0, run.s1
    # ends: kind and how far the road surface reaches
    ra = a + (END_WALL if run.endA == "cap" else 0.0)
    rb = b - (END_WALL if run.endB == "cap" else 0.0)

    # asphalt carriageway
    for sa, sb in run.subsegs(ra, rb):
        za, zb = run.z(sa), run.z(sb)
        depth = min(za, zb) - run.g("GMIN", sa, sb) + 20.0
        pbox(B, "asph_" + st["mat"].split("_")[1], M[st["mat"]], st, sa, sb, za, zb, -hc, hc, max(depth, 20.0))
    bump("asphalt_m", (rb - ra) / 100.0)

    # crossings at junction ends, ramps at ties
    drops, zebras = [], []
    if run.endA == "J":
        drops.append(a + (XW0 + XW1) / 2.0)
        zebras.append(("A", a))
    if run.endB == "J":
        drops.append(b - (XW0 + XW1) / 2.0)
        zebras.append(("B", b))
    wedge_a = run.endA == "T" and st["name"] != "paseo_n"
    wedge_b = run.endB == "T" and st["name"] != "paseo_n"
    ramp_key = "asph_ramp_" + st["mat"].split("_")[1]     # one key per material: an ISM actor has one material
    if wedge_a:
        pbox(B, ramp_key, M[st["mat"]], st, a, a + WEDGE, DT_SW - 0.3, run.z(a + WEDGE) + 0.3,
             -(hc + KERB_W), hc + KERB_W, DT_SW - run.z(a + WEDGE) + 12.0)
    if wedge_b:
        pbox(B, ramp_key, M[st["mat"]], st, b - WEDGE, b, run.z(b - WEDGE) + 0.3, DT_SW - 0.3,
             -(hc + KERB_W), hc + KERB_W, DT_SW - run.z(b - WEDGE) + 12.0)
    k0 = ra + (WEDGE if wedge_a else 0.0)
    k1 = rb - (WEDGE if wedge_b else 0.0)

    for sg in (-1, 1):
        face = sg * hc
        ok = run.walk_ok[sg]
        # stretches with and without their sidewalk (blocked chunks)
        spans, cur, cur_ok = [], ra, None
        p = ra
        while p < rb - 0.5:
            q = min(rb, run.lk["s0"] + (run.chunk_of(p) + 1) * CHUNK)
            o = ok.get(run.chunk_of(p), True)
            if cur_ok is None:
                cur_ok = o
            elif o != cur_ok:
                spans.append((cur, p, cur_ok))
                cur, cur_ok = p, o
            p = q
        spans.append((cur, rb, cur_ok if cur_ok is not None else True))
        for s0_, s1_, o in spans:
            kk0, kk1 = max(s0_, k0), min(s1_, k1)
            if not o:
                strip_mesh(B, "kerb_free", S_["kerb_free"], M["granite"], run, kk0, kk1, face, sg)
                for sa, sb in run.subsegs(kk0, kk1):
                    za, zb = run.z(sa), run.z(sb)
                    gl = run.g("GN" if sg < 0 else "GP", sa, sb)
                    pbox(B, "kerb_back", M["base"], st, sa, sb, za - 12.0, zb - 12.0, face, face + sg * KERB_W,
                         max(min(za, zb) - 12.0 - gl + 20.0, 1.0))
                bump("sidewalk_left_out_m", (s1_ - s0_) / 100.0)
                continue
            # kerb with dropped modules at the crossings
            cuts = [c for c in drops if s0_ + DROP_SPAN <= c <= s1_ - DROP_SPAN and kk0 + DROP_SPAN <= c <= kk1 - DROP_SPAN]
            pieces, cur2 = [], kk0
            for c in sorted(cuts):
                pieces.append((cur2, c - DROP_SPAN))
                cur2 = c + DROP_SPAN
            pieces.append((cur2, kk1))
            for pa, pb in pieces:
                strip_mesh(B, "kerb", S_["kerb"], M["granite"], run, pa, pb, face, sg)
            for c in cuts:
                m = (run.z(c + DROP_SPAN) - run.z(c - DROP_SPAN)) / (2 * DROP_SPAN)
                for key, mat in (("drop_kerb", M["granite"]), ("drop_ramp", walk), ("drop_tactile", M["tactile"])):
                    centred_mesh(B, key, S_[key], mat, run, c, face, sg, REVEAL, m=m)
                bump("dropped_kerbs")
            # concrete (split round the drops), kerb backing, base course, retaining edge, railing
            wpieces, cur2 = [], s0_
            for c in sorted(cuts):
                wpieces.append((cur2, c - DROP_SPAN))
                cur2 = c + DROP_SPAN
            wpieces.append((cur2, s1_))
            gkey, ekey = ("GN", "EN") if sg < 0 else ("GP", "EP")
            for pa, pb in wpieces:
                for sa, sb in run.subsegs(pa, pb):
                    za, zb = run.z(sa) + REVEAL, run.z(sb) + REVEAL
                    gl = run.g(gkey, sa, sb)
                    pbox(B, "walk_" + st["ax"], walk, st, sa, sb, za, zb, face + sg * KERB_W, face + sg * WALK1,
                         max(min(za, zb) - gl + 20.0, 15.0))
            for sa, sb in run.subsegs(s0_, s1_):
                za, zb = run.z(sa), run.z(sb)
                gl = run.g(gkey, sa, sb)
                pbox(B, "kerb_back", M["base"], st, sa, sb, za - 3.0, zb - 3.0, face, face + sg * KERB_W,
                     max(min(za, zb) - 3.0 - gl + 20.0, 1.0))
                ge = run.g(ekey, sa, sb)
                if min(za, zb) - 12.0 - ge > 3.0:
                    pbox(B, "retaining", M["base"], st, sa, sb, za - 11.0, zb - 11.0, face + sg * WALK1,
                         face + sg * (SIDEWALK - 0.5), min(za, zb) - 11.0 - ge + 20.0)
                    bump("retaining_m", (sb - sa) / 100.0)
            strip_mesh(B, "base_course", S_["base_course"], M["base"], run, s0_, s1_, face, sg, inward=WALK1)
            railing(B, M, run, s0_, s1_, sg, ekey)
            bump("sidewalk_m", (s1_ - s0_) / 100.0)
        # drains in the gutter, every 30 m, clear of drops, ramps and ends
        p = ra + 1500.0
        while p < rb - 600.0:
            if ok.get(run.chunk_of(p), True) and k0 + 300 < p < k1 - 300 and all(abs(p - c) > DROP_SPAN + 60 for c in drops):
                centred_mesh(B, "drain", S_["plate"], M["drain"], run, p, face - sg * GUT_W / 2.0, sg, 0.5,
                             (0.36, 0.70, 3.0))
                bump("drains")
            p += 3000.0

    # zebras and stop bars
    for end, sb_ in zebras:
        d = 1.0 if end == "A" else -1.0
        za0, za1 = sorted((sb_ + d * XW0, sb_ + d * XW1))
        for k in range(17):
            v0 = -825.0 + 100.0 * k
            paint(B, M["white"], run, za0, za1, v0, v0 + 50.0, "paint_white")
        # across the approaching lanes, as street_traffic drives (DRIVE_RIGHT: +y is right of +x), e.g. an east
        # leg's westbound cars drive at -y, so its bar is at -y
        sgn = SIG(st) if end == "A" else -SIG(st)
        lo, hi = (MED_HALF + 30.0, hc - GUT_W - 10.0) if st["median"] else (30.0, 735.0)
        s_a, s_b = sorted((sb_ + d * STOP0, sb_ + d * STOP1))
        paint(B, M["white"], run, s_a, s_b, sgn * lo, sgn * hi, "paint_white")
        bump("zebras")

    # markings
    m0 = a + {"J": LINE_GAP, "T": 300.0 + (WEDGE if wedge_a else 0.0), "cap": 600.0}[run.endA]
    m1 = b - {"J": LINE_GAP, "T": 300.0 + (WEDGE if wedge_b else 0.0), "cap": 600.0}[run.endB]
    if m1 - m0 > 600.0:
        if st["median"]:
            # the Paseo north's median carries straight on from the downtown Paseo median at the tie
            med0 = a if (run.endA == "T" and st["name"] == "paseo_n") else m0
            med1 = b if (run.endB == "T" and st["name"] == "paseo_n") else m1
            median(B, M, S_, run, med0, med1, rng, cap0=med0 == m0, cap1=med1 == m1)
            if st["name"] == "paseo_n":
                # downtown's Paseo layout carried on across the tie (city_grid): parking edge line 2.5 m off the kerb
                # face, a lane line 3.25 m inside it, bay ticks every 6 m; MI_Grid_Asphalt_Paseo's tyre tracks are
                # laid for exactly these lanes
                for s in (-1, 1):
                    edge = s * (hc - 250.0)
                    paint(B, M["white"], run, m0, m1, edge - 7.5, edge + 7.5, "paint_white")
                    dashes(B, M["white"], run, m0, m1, edge - s * 325.0, 12.0)
                    t = m0 + 300.0
                    while t + 12.0 <= m1 - 300.0:
                        lo, hi = sorted((edge + s * 8.0, s * (hc - GUT_W)))
                        paint(B, M["white"], run, t, t + 12.0, lo, hi, "paint_white")
                        t += 600.0
            else:
                for s in (-1, 1):
                    dashes(B, M["white"], run, m0, m1, s * 530.0, 12.0)
        else:
            for s in (-1, 1):
                paint(B, M["yellow"], run, m0, m1, s * 20.0 - 6.0, s * 20.0 + 6.0, "paint_yellow")
                dashes(B, M["white"], run, m0, m1, s * LANE, 12.0)
                paint(B, M["white"], run, m0, m1, s * 2 * LANE - 7.5, s * 2 * LANE + 7.5, "paint_white")
                t = m0 + 300.0
                while t + 12.0 <= m1 - 300.0:
                    lo, hi = sorted((s * (2 * LANE + 8.0), s * (hc - GUT_W)))
                    paint(B, M["white"], run, t, t + 12.0, lo, hi, "paint_white")
                    t += 600.0
        # manholes in the lanes between the wheel paths
        n_mh = max(1, int((m1 - m0) / 4500.0))
        for k in range(n_mh):
            s = m0 + (m1 - m0) * (k + 0.5) / n_mh
            v = (1 if k % 2 else -1) * (LANE / 2.0 if not st["median"] else 250.0 if st["name"] == "paseo_n" else 330.0)
            centred_mesh(B, "manhole", S_["disc"], M["iron"], run, s, v, 1, 0.35, (0.7, 0.7, 3.0))
            bump("manholes")

    # stopped ends: granite wall across, kerb across the carriageway in front of it
    for end in ("A", "B"):
        if (run.endA if end == "A" else run.endB) != "cap":
            continue
        d = 1.0 if end == "A" else -1.0
        s_e = a if end == "A" else b
        s_w = s_e + d * END_WALL
        z_e = run.z(s_w)
        lo_s, hi_s = sorted((s_e, s_w))
        gl = min(run.g("EN", lo_s, hi_s), run.g("EP", lo_s, hi_s), run.g("GMIN", lo_s, hi_s))
        pbox(B, "end_wall", M["base"], st, lo_s, hi_s, z_e + REVEAL, z_e + REVEAL, -hb, hb, z_e + REVEAL - gl + 20.0)
        u = U(st)
        n = (-d * u[0], -d * u[1])          # from the kerb face toward the wall
        p_a, p_b = XY(st, s_w + d * KERB_W, -(hc - GUT_W)), XY(st, s_w + d * KERB_W, hc - GUT_W)
        flat_line(B, "kerb_free", S_["kerb_free"], M["granite"], p_a, p_b, n, z_e + REVEAL)
        x, y = XY(st, s_e, 0.0)
        stops.append(f"{st['name']} ends at {'start' if end == 'A' else 'end'} s {s_e:.0f} ({x:.0f}, {y:.0f})")
        bump("dead_ends")


def paint(B, mat, run, sa, sb, v0, v1, key):
    for a, b in run.subsegs(sa, sb):
        pbox(B, key, mat, run.st, a, b, run.z(a) + PAINT_UP, run.z(b) + PAINT_UP, v0, v1, 0.7, False)


def dashes(B, mat, run, sa, sb, v, w, dash=300.0, gap=600.0):
    s = sa
    while s + dash <= sb:
        za, zb = run.z(s) + PAINT_UP + 0.1, run.z(s + dash) + PAINT_UP + 0.1   # chord over a vertex: a hair higher
        pbox(B, "paint_white", mat, run.st, s, s + dash, za, zb, v - w / 2.0, v + w / 2.0, 0.9, False)
        s += dash + gap


def railing(B, M, run, s0, s1, sg, ekey):
    """Steel railing on the sidewalk back where the land drops more than RAIL_DROP beside it."""
    st = run.st
    v = sg * (st["hb"] - 15.0)
    p = s0 + 100.0
    pts = []
    while p <= s1 - 100.0 + 1e-6:
        drop = run.z(p) + REVEAL - run.g(ekey, p, p)
        pts.append((p, drop > RAIL_DROP))
        p += 200.0
    k = 0
    while k < len(pts):
        if not pts[k][1]:
            k += 1
            continue
        e = k
        while e + 1 < len(pts) and pts[e + 1][1]:
            e += 1
        if e > k:
            for t in range(k, e + 1):
                s = pts[t][0]
                x, y = XY(st, s, v)
                zt = run.z(s) + REVEAL
                B.box("rail_post", x - 3.0, x + 3.0, y - 3.0, y + 3.0, zt - 2.0, zt + 105.0, M["pole"])
            for h in (105.0, 55.0):
                pa, pb = pts[k][0], pts[e][0]
                for a, b in run.subsegs(pa, pb):
                    xa, ya = XY(st, a, v)
                    xb, yb = XY(st, b, v)
                    B.beam("rail_bar", (xa, ya, run.z(a) + REVEAL + h), (xb, yb, run.z(b) + REVEAL + h),
                           5.0 if h > 100 else 3.0, 5.0 if h > 100 else 3.0, M["pole"])
            bump("railing_m", (pts[e][0] - pts[k][0]) / 100.0)
        k = e + 1


def median(B, M, S_, run, m0, m1, rng, cap0=True, cap1=True):
    """Raised 2 m median on the centre line (tram columns stand in it): kerbs with finished backs on both faces,
    soil, clipped shrubs, kerbs across both ends."""
    st = run.st
    for sg in (-1, 1):
        strip_mesh(B, "kerb_free", S_["kerb_free"], M["granite"], run, m0, m1, sg * MED_HALF, -sg)
    for a, b in run.subsegs(m0, m1):
        pbox(B, "median_soil", M["soil"], st, a, b, run.z(a) + REVEAL - 2.0, run.z(b) + REVEAL - 2.0,
             -(MED_HALF - KERB_W), MED_HALF - KERB_W, 20.0)
    u = U(st)
    for s_e, d, cap in ((m0, 1.0, cap0), (m1, -1.0, cap1)):
        if not cap:
            continue
        n = (d * u[0], d * u[1])
        flat_line(B, "kerb_free", S_["kerb_free"], M["granite"], XY(st, s_e, -MED_HALF), XY(st, s_e, MED_HALF), n,
                  run.z(s_e + d * 12.0) + REVEAL)
    s = m0 + 80.0
    while s < m1 - 80.0:
        r = rng.uniform(40.0, 52.0)
        x, y = XY(st, s, rng.uniform(-10.0, 10.0))
        if any(math.hypot(x - cx, y - cy) < r + cr + 10.0 for cx, cy, cr in tram_cols):
            s += rng.uniform(120.0, 150.0)
            continue
        B.ell("median_shrub", x, y, run.z(s) + REVEAL + 6.0, r, r * rng.uniform(0.9, 1.1), rng.uniform(30.0, 40.0),
              M["shrub"], rng.uniform(0, 360))
        s += rng.uniform(120.0, 150.0)
    bump("median_m", (m1 - m0) / 100.0)


# ------------------------------------------------------------------ build: junctions
def build_junction(B, M, S_, j, gmin):
    x, y, hx, hy, bx, by, z = j["x"], j["y"], j["hx"], j["hy"], j["bx"], j["by"], j["z"]
    legs = j["legs"]
    zs = z + REVEAL
    # slab: the whole box, pulled in to the kerb back on a closed side
    x0 = x - (bx if legs["W"] else hx + KERB_W)
    x1 = x + (bx if legs["E"] else hx + KERB_W)
    y0 = y - (by if legs["S"] else hy + KERB_W)
    y1 = y + (by if legs["N"] else hy + KERB_W)
    B.box("asph_junction", x0, x1, y0, y1, gmin - 20.0, z, M["asph_junction"])
    B.add("manhole", S_["disc"], M["iron"], xform(x + LANE / 2, y - 1.5 * LANE, z + 0.35, (j["id"] * 53) % 360,
                                                   0.7, 0.7, 3.0), False)
    GR = M["granite"]
    # corners: q = direction from the junction centre to the corner
    for qx, qy in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        lx, ly = legs["E" if qx > 0 else "W"], legs["N" if qy > 0 else "S"]
        if lx and ly:                              # kerb return at the block corner
            cx, cy = x + qx * bx, y + qy * by
            yaw = {(-1, -1): 0.0, (1, -1): 90.0, (1, 1): 180.0, (-1, 1): 270.0}[(qx, qy)]
            B.add("corner_pad", S_["corner_pad"], M["walk_x"], xform(cx, cy, zs, yaw))
            B.add("kerb_arc", S_["kerb_arc"], GR, xform(cx, cy, zs, yaw))
            bump("kerb_returns")
        elif not lx and not ly:                    # both sides closed: concave fillet
            kx, ky = x + qx * hx, y + qy * hy
            yaw = {(-1, 1): 0.0, (-1, -1): 90.0, (1, -1): 180.0, (1, 1): 270.0}[(qx, qy)]
            cx, cy = kx - qx * RF, ky - qy * RF
            B.add("kerb_fillet", S_["kerb_fillet"], GR, xform(cx, cy, zs, yaw))
            B.add("fillet_pad", S_["fillet_pad"], M["walk_x"], xform(cx, cy, zs, yaw))
            bump("fillets")
    # closed sides: the through street's sidewalk carried straight across
    for side in "WESN":
        if legs[side]:
            continue
        if side in "WE":                           # kerb along y at x = x -+ hx; this strip owns the corner squares
            q = -1 if side == "W" else 1
            n = (float(q), 0.0)
            F = x + q * hx
            ka = y - by if legs["S"] else y - (hy - RF)
            kb = y + by if legs["N"] else y + (hy - RF)
            wa, wb = y - by, y + by
            flat_line(B, "kerb", S_["kerb"], GR, (F, ka), (F, kb), n, zs)
            B.box("walk_y", F + q * KERB_W, F + q * WALK1, wa, wb, gmin - 20.0, zs, M["walk_y"])
            B.box("kerb_back", F, F + q * KERB_W, wa, wb, gmin - 20.0, z - 3.0, M["base"])
            flat_line(B, "base_course", S_["base_course"], M["base"], (F, wa), (F, wb), n, zs, WALK1)
            B.box("retaining", F + q * WALK1, F + q * (SIDEWALK - 0.5), wa, wb, gmin - 20.0, z - 11.0, M["base"])
        else:                                      # kerb along x at y = y -+ hy; stops short of an owning strip
            q = -1 if side == "S" else 1
            n = (0.0, float(q))
            F = y + q * hy
            ka = x - bx if legs["W"] else x - (hx - RF)
            kb = x + bx if legs["E"] else x + (hx - RF)
            wa = x - bx if legs["W"] else x - (hx + KERB_W)
            wb = x + bx if legs["E"] else x + (hx + KERB_W)
            ba = x - bx if legs["W"] else x - (hx + WALK1)
            bb = x + bx if legs["E"] else x + (hx + WALK1)
            flat_line(B, "kerb", S_["kerb"], GR, (ka, F), (kb, F), n, zs)
            B.box("walk_x", wa, wb, F + q * KERB_W, F + q * WALK1, gmin - 20.0, zs, M["walk_x"])
            B.box("kerb_back", wa, wb, F, F + q * KERB_W, gmin - 20.0, z - 3.0, M["base"])
            flat_line(B, "base_course", S_["base_course"], M["base"], (ba, F), (bb, F), n, zs, WALK1)
            B.box("retaining", ba, bb, F + q * WALK1, F + q * (SIDEWALK - 0.5), gmin - 20.0, z - 11.0, M["base"])
        bump("closed_sides")


# ------------------------------------------------------------------ lamps and trees (street_traffic.py's builders)
def _add(p, v, k=1.0):
    return (p[0] + v[0] * k, p[1] + v[1] * k, p[2] + v[2] * k)


def _lerp(p, q, t):
    return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, p[2] + (q[2] - p[2]) * t)


def chain(bt, key, mesh, pts, r0, rho, mat):
    r = r0
    for i in range(len(pts) - 1):
        p0, p1 = pts[i], pts[i + 1]
        bt.seg(key, p0, _lerp(p0, p1, 1.03), r, mesh, mat)
        r *= rho


def build_lamp(bt, bx, by, dx, dy, zg, mats, meshes):
    """street_traffic.build_lamp with its street level G replaced by the local asphalt top zg (sidewalk zg + 15)."""
    pole, lens = mats["pole"], mats["lens"]
    top = zg + LAMP_TOP
    yaw = math.degrees(math.atan2(dy, dx))
    bt.box("lamp_base", bx - 38, bx + 38, by - 38, by + 38, zg + REVEAL - 12.0, zg + REVEAL + 6.0, pole)
    bt.add("lamp_pole", meshes["pole"], pole, xform(bx, by, (zg + top) / 2.0, 0.0, 15.0 / 50.0, 15.0 / 50.0,
                                                    (top - zg) / 100.0))
    bt.cyl("lamp_collar", bx, by, top - 90.0, top - 68.0, 11.5, pole)
    pts = []
    for i in range(5):
        s = i / 4.0
        pts.append((bx + dx * LAMP_REACH * s, by + dy * LAMP_REACH * s, top - 40.0 + 74.0 * (1.0 - (1.0 - s) ** 2)))
    for p0, p1 in zip(pts[:-1], pts[1:]):
        bt.beam("lamp_arm", p0, p1, 8.0, 9.0, pole)
    hx, hy, hz = pts[-1]
    bt.add("lamp_housing", CUBE, pole, xform(hx, hy, hz + 6.0, yaw, 1.50, 0.46, 0.14))
    bt.add("lamp_lens", CUBE, lens, xform(hx, hy, hz - 1.5, yaw, 1.30, 0.34, 0.03), False)


def build_tree_core(bt, mats, meshes, x, y, g, rng, sp, H, lk):
    """street_traffic.build_tree_core, unchanged: root flare, forked leaning trunk, scaffold limbs, sub-limbs and
    twigs, leaf clusters on the twigs and through the crown."""
    R = H * sp["crown"] * rng.uniform(0.92, 1.08)
    Rz = H * sp["rz"]
    zc = g + H - Rz
    az = rng.uniform(0.0, 2.0 * math.pi)
    fork_h = sp["fork_abs"] * rng.uniform(0.92, 1.15)
    lean = fork_h * math.tan(math.radians(rng.uniform(0.8, 3.2)))
    F = (x + math.cos(az) * lean, y + math.sin(az) * lean, g + fork_h)
    cx, cy = F[0], F[1]
    rb = H * 0.0215 * rng.uniform(0.86, 1.14)
    bark = mats[sp["bark"]]
    kb = sp["bark"]
    bt.seg("tree_flare_" + kb, (x, y, g - 10.0), (x, y, g + 60.0), rb * 0.98, meshes["flare"], bark)
    mid = (x + (F[0] - x) * 0.5 + rng.uniform(-1, 1) * H * 0.008, y + (F[1] - y) * 0.5 + rng.uniform(-1, 1) * H * 0.008,
           g + fork_h * 0.5)
    chain(bt, "tree_trunk_" + kb, meshes["trunk"], [(x, y, g + 55.0), mid, F], rb, meshes["rho_trunk"], bark)
    r_fork = rb * meshes["rho_trunk"] ** 2
    clusters = []

    def clamp_in(p):
        q = ((p[0] - cx) / R, (p[1] - cy) / R, (p[2] - zc) / Rz)
        d = math.sqrt(q[0] * q[0] + q[1] * q[1] + q[2] * q[2])
        if d <= 0.95:
            return p
        f = 0.95 / d
        return (cx + q[0] * f * R, cy + q[1] * f * R, zc + q[2] * f * Rz)

    ns = rng.randint(*sp["scaf"])
    a0 = rng.uniform(0.0, 2.0 * math.pi)
    for i in range(ns):
        a = a0 + 2.0 * math.pi * i / ns + rng.uniform(-0.4, 0.4)
        h = rng.uniform(0.55, 0.9)
        tz = zc + Rz * rng.uniform(0.0, 0.85) * math.sqrt(max(0.05, 1.0 - h * h))
        tip = (cx + math.cos(a) * R * h, cy + math.sin(a) * R * h, tz)
        ln = math.sqrt((tip[0] - F[0]) ** 2 + (tip[1] - F[1]) ** 2 + (tip[2] - F[2]) ** 2)
        p1 = _add(_lerp(F, tip, 0.38), (rng.uniform(-1, 1) * ln * 0.07, rng.uniform(-1, 1) * ln * 0.07, ln * 0.06))
        p2 = _add(_lerp(F, tip, 0.72), (rng.uniform(-1, 1) * ln * 0.06, rng.uniform(-1, 1) * ln * 0.06, ln * 0.02))
        pts = [F, p1, p2, tip]
        rs = max(r_fork * rng.uniform(0.62, 0.78), 3.0)
        chain(bt, "tree_limb_" + kb, meshes["limb"], pts, rs, meshes["rho_limb"], bark)
        clusters.append((tip[0], tip[1], tip[2] + 10.0, rng.uniform(1.0, 1.3)))
        for _s in range(rng.randint(2, 4)):
            t = rng.uniform(0.45, 0.85)
            seg_i = min(2, int(t * 3.0))
            st = _lerp(pts[seg_i], pts[seg_i + 1], t * 3.0 - seg_i)
            out = (st[0] - cx, st[1] - cy, 0.0)
            ol = math.hypot(out[0], out[1]) or 1.0
            rd = (rng.gauss(0, 1), rng.gauss(0, 1), abs(rng.gauss(0, 1)) * 0.7)
            rl = math.sqrt(rd[0] ** 2 + rd[1] ** 2 + rd[2] ** 2) or 1.0
            ln2 = rng.uniform(0.22, 0.4) * R
            d = (out[0] / ol * 0.6 + rd[0] / rl * 0.8, out[1] / ol * 0.6 + rd[1] / rl * 0.8, rd[2] / rl * 0.8 + 0.1)
            dl = math.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2) or 1.0
            end = clamp_in(_add(st, d, ln2 / dl))
            m1 = _add(_lerp(st, end, 0.5), (rng.uniform(-1, 1) * ln2 * 0.1, rng.uniform(-1, 1) * ln2 * 0.1, ln2 * 0.05))
            rr = max(rs * (meshes["rho_limb"] ** (seg_i + 1)) * 0.6, 2.4)
            chain(bt, "tree_limb_" + kb, meshes["limb"], [st, m1, end], rr, meshes["rho_limb"], bark)
            for _k in range(rng.randint(1, 2)):
                tl = rng.uniform(45.0, 90.0)
                td = (rng.gauss(0, 1), rng.gauss(0, 1), abs(rng.gauss(0, 1)) * 0.5)
                tdl = math.sqrt(td[0] ** 2 + td[1] ** 2 + td[2] ** 2) or 1.0
                te = clamp_in(_add(end, td, tl / tdl))
                chain(bt, "tree_limb_" + kb, meshes["limb"], [end, te], max(rr * 0.5, 1.8), meshes["rho_limb"], bark)
                clusters.append((te[0], te[1], te[2] + 8.0, rng.uniform(0.85, 1.2)))
    guard = 0
    while len(clusters) < sp["n"] and guard < 4000:
        guard += 1
        d = (rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))
        dl = math.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2)
        if dl < 1e-3:
            continue
        rf = rng.uniform(0.62, 1.0) ** 0.35
        p = (cx + d[0] / dl * R * rf, cy + d[1] / dl * R * rf, zc + d[2] / dl * Rz * rf)
        if p[2] < zc - Rz * 0.55 and rng.random() < 0.8:
            continue
        clusters.append((p[0], p[1], p[2], rng.uniform(1.0, 1.5)))
    sz = math.sqrt(H / 900.0)
    for (px, py, pz, s) in clusters:
        s = s * sz
        mesh = meshes["leafA"] if rng.random() < 0.5 else meshes["leafB"]
        tag = "A" if mesh is meshes["leafA"] else "B"
        bt.addk("tree_leaf_%s_%s" % (lk, tag), mesh, mats["leaf_" + lk],
                xform(px, py, pz, rng.uniform(0.0, 360.0), s, s * rng.uniform(0.9, 1.1), s * rng.uniform(0.62, 0.86),
                      pitch=rng.uniform(-22.0, 22.0), roll=rng.uniform(-22.0, 22.0)))
    return len(clusters), rb, fork_h


def lamps_and_trees(B, M, S_, clear, run, why_skip):
    """Lamps every 25 m on both sidewalks (street_traffic's layout per face: centred, first lamp >= 10 m in from a
    face end), a tree half way between each pair, none inside a tram station's zone."""
    a = run.s0 + (END_WALL if run.endA == "cap" else 0.0)
    b = run.s1 - (END_WALL if run.endB == "cap" else 0.0)
    for sg in (-1, 1):
        faces, cur = [], None
        p = a
        while p < b - 0.5:
            q = min(b, run.lk["s0"] + (run.chunk_of(p) + 1) * CHUNK)
            if run.walk_ok[sg].get(run.chunk_of(p), True):
                cur = (cur[0], q) if cur else (p, q)
            elif cur:
                faces.append(cur)
                cur = None
            p = q
        if cur:
            faces.append(cur)
        for f0, f1 in faces:
            ln = f1 - f0
            if ln < 2000.0:
                continue
            n = int((ln - 2000.0) / LAMP_EVERY) + 1
            mid = (f0 + f1) / 2.0
            lamps = [mid + (i - (n - 1) / 2.0) * LAMP_EVERY for i in range(n)]
            trees = [(lamps[i] + lamps[i + 1]) / 2.0 for i in range(n - 1)]
            for s in lamps:
                place_lamp(B, M, S_, clear, run, s, sg, why_skip)
            for s in trees:
                if s - f0 < 700.0 or f1 - s < 700.0:
                    continue
                place_tree(B, M, S_, clear, run, s, sg, why_skip)


def in_station(st, s):
    return any(abs(s - along) < STATION_KEEP for _nm, along in st["stations"])


def place_lamp(B, M, S_, clear, run, s, sg, why_skip):
    st = run.st
    if in_station(st, s):
        why_skip["tram station zone"] = why_skip.get("tram station zone", 0) + 1
        return
    v = sg * (st["hc"] + LAMP_IN)
    x, y = XY(st, s, v)
    zg = run.z(s)
    w = W(st)
    dx, dy = -sg * w[0], -sg * w[1]
    hx, hy = x + dx * (LAMP_REACH + 40.0), y + dy * (LAMP_REACH + 40.0)
    box = (min(x - 40, hx - 40), max(x + 40, hx + 40), min(y - 40, hy - 40), max(y + 40, hy + 40),
           zg + REVEAL + 1.0, zg + LAMP_TOP + 60.0)
    why = clear.blocked_by(*box, margin=10.0)
    if why:
        why_skip[why] = why_skip.get(why, 0) + 1
        return
    clear.claim(*box)
    build_lamp(B, x, y, dx, dy, zg, M, S_)
    bump("lamps")


def place_tree(B, M, S_, clear, run, s, sg, why_skip):
    st = run.st
    if in_station(st, s):
        why_skip["tram station zone"] = why_skip.get("tram station zone", 0) + 1
        return
    rng = random.Random(OP.seed(f"{st['name']}:{sg}:{int(round(s))}"))
    sp = SP_COL if rng.random() < 0.28 else SP_PLANE
    H = rng.uniform(*sp["H"])
    lk = rng.choice(("s0", "s1", "s2", "s3"))
    v = sg * (st["hc"] + TREE_IN)
    x, y = XY(st, s, v)
    g = run.z(s) + REVEAL
    R = H * sp["crown"] * 1.12
    trunk = (x - 60, x + 60, y - 60, y + 60, g + 1.0, g + sp["fork_abs"])
    crown = (x - R, x + R, y - R, y + R, g + sp["fork_abs"], g + H + 20.0)
    why = clear.blocked_by(*trunk, margin=10.0) or clear.blocked_by(*crown, margin=10.0)
    if why:
        why_skip[why] = why_skip.get(why, 0) + 1
        return
    clear.claim(*trunk)
    clear.claim(*crown)
    build_tree_core(B, M, S_, x, y, g, rng, sp, H, lk)
    # square steel grate, 120 cm, a hair proud of the pavers, pitched with the sidewalk
    pbox(B, "tree_grate", M["grate"], st, s - 60.0, s + 60.0, run.z(s - 60.0) + REVEAL + 1.5,
         run.z(s + 60.0) + REVEAL + 1.5, v - 60.0, v + 60.0, 4.0)
    bump("trees")


# ------------------------------------------------------------------ run
def junction_ground(clear, j):
    gs, inner = [], []
    for fx in (-1.0, -0.5, 0.0, 0.5, 1.0):
        for fy in (-1.0, -0.5, 0.0, 0.5, 1.0):
            px = j["x"] + fx * (j["bx"] - 10.0)
            py = j["y"] + fy * (j["by"] - 10.0)
            g = clear.ground(px, py)
            if g is None:
                return None
            gs.append(g)
            if abs(px - j["x"]) <= j["hx"] and abs(py - j["y"]) <= j["hy"]:
                inner.append(g)
    return max(max(inner) + 2.0, max(gs) - 13.0), min(gs)


def in_median(b):
    """True when the plan box b lies inside a tram road's median strip (centre line +- MED_HALF)."""
    for ax, c in TRAM_ROADS:
        lo, hi = (b[2], b[3]) if ax == "x" else (b[0], b[1])
        if c - MED_HALF - 1.0 <= lo and hi <= c + MED_HALF + 1.0:
            return True
    return False


def blocked_ex(clear, x0, x1, y0, y1, z0, z1):
    """clear.blocked_by (margin 0), except that tram_line's columns standing inside a tram road's median are the
    intended supports, not obstacles; everything else (the traffic lanes included) is still checked."""
    why = clear.blocked_by(x0, x1, y0, y1, z0, z1, margin=0.0)
    if why is None or not str(why).startswith(TRAM_P):
        return why
    q = (x0, x1, y0, y1, z0, z1)
    for i in clear._hits(q, 0.0):
        b, who = clear.boxes[i]
        if str(who).startswith(TRAM_P) and in_median(b):
            continue
        return who
    return None


def find_tram_cols(clear):
    """Tram columns (tramx_ boxes inside a median strip) already in the level, so median shrubs keep clear of them."""
    out = []
    for b, who in clear.boxes:
        if b is not None and str(who).startswith(TRAM_P) and in_median(b) and b[4] < CP.G + 300.0:
            out.append(((b[0] + b[1]) / 2.0, (b[2] + b[3]) / 2.0, max(b[1] - b[0], b[3] - b[2]) / 2.0))
    return out


def check_chunks(clear, lk, runs):
    """Clearance of the carriageway, 10 m at a time, over what was solved; marks blocked samples. True if any."""
    st = lk["st"]
    hc = st["hc"]
    hit = False
    for j0, j1, Z, _a, _b in runs:
        S = lk["S"]
        k0, k1 = int((S[j0] - lk["s0"]) // CHUNK), int((S[j1] - lk["s0"] - 1e-6) // CHUNK)
        for k in range(k0, k1 + 1):
            if k in lk["blocked"]:
                continue
            ca = max(S[j0], lk["s0"] + k * CHUNK) + 1.0
            cb = min(S[j1], lk["s0"] + (k + 1) * CHUNK) - 1.0
            if cb <= ca:
                continue
            idx = [j for j in range(j0, j1 + 1) if ca - 1.0 - VSTEP < S[j] < cb + 1.0 + VSTEP]
            zs = [Z[j - j0] for j in idx]
            gl = min(lk["GMIN"][j] for j in idx)
            p0, p1 = XY(st, ca, -hc), XY(st, cb, hc)
            why = blocked_ex(clear, min(p0[0], p1[0]), max(p0[0], p1[0]), min(p0[1], p1[1]), max(p0[1], p1[1]),
                             gl + 1.0, max(zs) + 230.0)
            lk["blocked"][k] = why
            if why:
                hit = True
                for j in range(len(S)):
                    if ca - 1.0 <= S[j] <= cb + 1.0:
                        lk["valid"][j] = False
                        lk["why"][j] = f"runs into {why}"
    return hit


def check_walks(clear, run):
    st, lk = run.st, run.lk
    hc, hb = st["hc"], st["hb"]
    left = {}
    for sg in (-1, 1):
        k0, k1 = run.chunk_of(run.s0), run.chunk_of(run.s1 - 1e-6)
        for k in range(k0, k1 + 1):
            ca = max(run.s0, lk["s0"] + k * CHUNK) + 1.0
            cb = min(run.s1, lk["s0"] + (k + 1) * CHUNK) - 1.0
            if cb <= ca:
                continue
            p0, p1 = XY(st, ca, sg * (hc + 1.0)), XY(st, cb, sg * (hb - 1.0))
            zt = max(run.z(ca), run.z(cb)) + REVEAL
            gl = run.g("GN" if sg < 0 else "GP", ca, cb)
            why = clear.blocked_by(min(p0[0], p1[0]), max(p0[0], p1[0]), min(p0[1], p1[1]), max(p0[1], p1[1]),
                                   gl + 1.0, zt + 230.0, margin=0.0)
            run.walk_ok[sg][k] = why is None
            if why:
                left.setdefault((sg, why), []).append(k)
    for (sg, why), ks in left.items():
        log(f"  {st['name']} {'-' if sg < 0 else '+'} side sidewalk left out for {len(ks) * 10} m "
            f"(s {lk['s0'] + min(ks) * CHUNK:.0f}..{lk['s0'] + (max(ks) + 1) * CHUNK:.0f}): blocked by {why}")


def tie_mouths(clear, lk_list):
    """Downtown kerbs, lamps, trees or cars standing in the mouth of a new street (in the downtown edge road's outer
    sidewalk band): logged for the PC, never touched (additions only)."""
    for lk in lk_list:
        st = lk["st"]
        for end, node, s in (("A", lk["A"], lk["s0"]), ("B", lk["B"], lk["s1"])):
            if not node or node[0] != "T" or st["name"] == "paseo_n":
                continue
            d = -1.0 if end == "A" else 1.0
            p0, p1 = XY(st, s, -st["hc"]), XY(st, s + d * SIDEWALK, st["hc"])
            why = clear.blocked_by(min(p0[0], p1[0]), max(p0[0], p1[0]), min(p0[1], p1[1]), max(p0[1], p1[1]),
                                   DT_SW + 1.0, DT_SW + 400.0, margin=0.0)
            x, y = XY(st, s, 0.0)
            log(f"  tie {st['name']} at ({x:.0f}, {y:.0f}): downtown outer sidewalk crosses the mouth (kerb at "
                f"{DT_SW:.0f}, ramp built on the new side)" + (f"; in the mouth: {why}" if why else ""))


def run():
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P} actors")
    M, S_ = load_assets()
    clear = CC.Clearance(P, log=log, allow_water=False, clear_vegetation=False)
    tram_cols[:] = find_tram_cols(clear)
    log(f"tram columns already standing in a median: {len(tram_cols)} (kept, the median is built round them)")
    streets = make_streets()
    junctions = make_junctions(streets)
    links = make_links(streets, junctions)
    log(f"{len(streets)} streets, {len(junctions)} junctions, {len(links)} links; tram roads with a median: "
        + ", ".join(s["name"] for s in streets if s["median"]))

    # junctions: level, highest ground under them; skipped when the ground is missing or the box isn't clear
    for j in junctions:
        r = junction_ground(clear, j)
        j["ok"], j["gmin"] = False, None
        if r is None:
            log(f"junction {j['name']}: no ground under it, skipped")
            continue
        j["z"], j["gmin"] = r
        if j["z"] - j["gmin"] > MAX_FILL:
            log(f"junction {j['name']}: needs {j['z'] - j['gmin']:.0f} cm of fill, skipped")
            continue
        why = blocked_ex(clear, j["x"] - j["bx"] + 1, j["x"] + j["bx"] - 1, j["y"] - j["by"] + 1, j["y"] + j["by"] - 1,
                         j["gmin"] + 1.0, j["z"] + 230.0)
        if why:
            log(f"junction {j['name']} ({j['x']:.0f}, {j['y']:.0f}): blocked by {why}, skipped")
            continue
        j["ok"] = True
    for lk in links:
        sample_link(clear, lk)

    def node_z(node):
        if node is None:
            return None
        if node[0] == "T":
            return node[1]
        j = junctions[node[1]]
        return j["z"] if j["ok"] else None

    # raise junctions a little where a leg or a neighbour needs it (never more than ADJUST in all)
    base_z = {j["id"]: j.get("z") for j in junctions}
    for _it in range(4):
        for lk in links:
            for end, node, other in (("A", lk["A"], lk["B"]), ("B", lk["B"], lk["A"])):
                if not node or node[0] != "J" or not junctions[node[1]]["ok"]:
                    continue
                j = junctions[node[1]]
                n = len(lk["S"])
                idx = list(range(n)) if end == "A" else list(range(n - 1, -1, -1))
                m = 0           # only the ground the junction can answer for: valid samples within ADJUST / K
                while m + 1 < n and lk["valid"][idx[m + 1]] and abs(lk["S"][idx[m + 1]] - lk["S"][idx[0]]) <= ADJUST / K:
                    m += 1
                S = [abs(lk["S"][i] - lk["S"][idx[0]]) for i in idx[:m + 1]]
                E = envelope(S, [lk["F"][i] for i in idx[:m + 1]])
                need = E[0]
                zo = node_z(other)
                if zo is not None and all(lk["valid"]):
                    need = max(need, zo - K * (lk["s1"] - lk["s0"]))
                if j["z"] < need <= base_z[j["id"]] + ADJUST and need - j["gmin"] <= MAX_FILL:
                    j["z"] = need

    # solve every link; re-solve where the carriageway runs into something
    for lk in links:
        for _it in range(8):
            runs = solve_link(lk, node_z)
            if not check_chunks(clear, lk, runs):
                break
        lk["runs"] = runs
        for end, node in (("A", lk["A"]), ("B", lk["B"])):
            if node and node[0] == "J" and any((r[3] if end == "A" else r[4]) == "J" for r in runs):
                junctions[node[1]]["legs"][leg_side(lk["st"], end)] = True
        for end, s_, why in lk.get("reasons", []):
            if why:
                x, y = XY(lk["st"], s_, 0.0)
                stops.append(f"{lk['st']['name']} from its {'low' if end == 'A' else 'high'} end of "
                             f"s {lk['s0']:.0f}..{lk['s1']:.0f}: stops near s {s_:.0f} ({x:.0f}, {y:.0f}): {why}")

    B = Batch()
    nj = 0
    for j in junctions:
        if j["ok"] and any(j["legs"].values()):
            build_junction(B, M, S_, j, j["gmin"])
            nj += 1
    log(f"junctions built: {nj}/{len(junctions)}")

    why_skip = {}
    built_runs = []
    for lk in links:
        st = lk["st"]
        rng = random.Random(OP.seed(f"{st['name']}:{lk['s0']:.0f}"))
        for j0, j1, Z, endA, endB in lk["runs"]:
            r = Run(st, lk, j0, j1, Z, endA, endB)
            try:
                check_walks(clear, r)
                build_run(B, M, S_, r, rng)
                built_runs.append(r)
            except Exception as e:  # noqa: BLE001
                log(f"FAILED {st['name']} run {r.s0:.0f}..{r.s1:.0f}: {e}\n{traceback.format_exc()[-800:]}")
    for r in built_runs:
        try:
            lamps_and_trees(B, M, S_, clear, r, why_skip)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED lamps/trees {r.st['name']} {r.s0:.0f}..{r.s1:.0f}: {e}\n{traceback.format_exc()[-800:]}")
    tie_mouths(clear, links)
    B.flush()

    # what was built and where streets stop
    for st in streets:
        length = sum(r.s1 - r.s0 for r in built_runs if r.st is st)
        log(f"{st['name']}: {length / 100.0:.0f} m built of {(st['a1'] - st['a0']) / 100.0:.0f} m")
    log(f"stops ({len(stops)}):")
    for s in stops:
        log("  " + s)
    if why_skip:
        log("lamps/trees skipped: " + "; ".join(f"{k}: {v}" for k, v in sorted(why_skip.items(), key=lambda t: -t[1])[:30]))
    log("counts: " + ", ".join(f"{k} {v:.0f}" if isinstance(v, float) else f"{k} {v}"
                               for k, v in sorted(counts.items()) if not k.startswith("inst_")))


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(LOG_PATH, "w", encoding="utf-8") as _f:
        _f.write("\n".join(L) + "\n")
except Exception:  # noqa: BLE001
    pass
