"""bayx_north_streets: job 45 of the office swarm. On the Marina pad in the bay it hides the old blocky towers, lays a
street grid on downtown's own cross-section and hands the blocks to jobs 46-47.

SWARM.md job 45, word for word:
    "As job 42, on the north pad: hide `bay_b1023`-`bay_b1040` (including the 315 m spike, `bay_b1032`), lay the grid,
    tie an avenue into the downtown ground at the pad's west edge (x about -4000), and write
    `unreal/Scripts/bayx_north_blocks.json`."
SWARM.md job 42, the job this one copies, word for word:
    "Hide `bay_b1000`-`bay_b1022` (log each label; stop with an error if none are found on the first run). Then lay a
    street grid on the east pad: blocks about 60-90 m, streets 20-30 m with asphalt, lane markings, kerbs, 5 m
    sidewalks, zebra crossings at every junction, street lamps every 25 m, and a waterfront road or promenade round
    the pad's edge. Tie one avenue into `bay_ground_south` where the pad meets it (x 24000..30000, y about -10000),
    butting the asphalt edge to edge at the same height. Write the block rectangles you made to
    `unreal/Scripts/bayx_east_blocks.json` (x0, x1, y0, y1, ground z) so jobs 43 and 44 build to them."

Ryan (Dec 12): "Be careful they don't destroy any of the city that's already built that we like."

Where: the north pad, `bay_slab_n` from tower_city_bay.py: x -4000..9000, y 24000..40000, slab top z -3740. The old
towers on it are bay_b1023-bay_b1040 (the 315 m spike is bay_b1032). out_seawall.py lays a 40 cm stone coping round the
slab's top edge (38 cm inside it) with a black railing on the water faces; tower_city_bay's raised boardwalk (deck top
z -3700) crosses the pad's west part at x -3290..-2500, y < 30000. Both are left exactly as they are.

What this script does (label prefix bxns_, folder Bay/North/Streets, no new assets):
1. HIDES, never deletes or moves, the old pad towers: every static mesh component's visibility off and hidden in game,
   the actor hidden in game, temporarily hidden in the editor, and its collision off (so nobody walks into an invisible
   tower on the new streets; turning it back on restores it). One log line per label. On a re-run they are already
   hidden, which is logged and fine. On the first run, finding none is an error.
2. Destroys only its own bxns_* actors from an earlier run, then rebuilds (running twice gives the same result).
3. Lays the grid on downtown's cross-section and parts (city_grid.py's meshes and materials under /Game/City/Grid):
   20 m streets, each a 10 m carriageway between granite kerbs with their gutter and two 5 m sidewalks (concrete
   25..470 cm from the kerb face, granite base course 470..500). Two avenues (x -2400..-400 and 7000..9000) and three
   cross streets (y 24000..26000, 31000..33000, 38000..40000). The streets round the outside run along the pad's south,
   east and north edges: their outer sidewalks are the waterfront walk round the pad, ending at the coping. Junctions
   get junction asphalt, kerb returns (r 5 m) between two legs, concave fillets (r 6 m) at closed corners and the
   through sidewalk straight across a closed side. Every junction leg gets a zebra crossing (bars 50 cm wide at 100 cm
   pitch across the carriageway, 2.5..6.5 m from the block line), dropped kerbs with tactile paving at both ends, and
   a stop bar across the approaching lanes (street_traffic drives on the right: +y is right of +x). Between junctions:
   a double yellow centre line, a parking edge line each side with bay ticks every 6 m, gutter drains every 30 m and
   manholes. Street lamps every 25 m on both sidewalks (street_traffic's lamp, copied below, SM_Traf_Pole and
   M_Traf_Pole/Lens), none in the junctions. No street trees: job 47 puts palms between these lamps.
4. The pad's west part (x -3962..-2400, outside the boardwalk) is paved as a plaza at sidewalk level: the forecourt of
   the Marina tram station (district_plan: x -4330, y 32000), whose east stair and lift land there.
5. The tie: the north cross street runs west across the plaza to the pad's west edge and, where the visible ground
   beyond is lower, carries on down a ramp at 8 % (carriageway, kerbs, sidewalks with a granite retaining edge) until
   its asphalt meets the ground at the same height, edge to edge. Where the coping is there, the road rides over it.
   The ramp is built only if its whole footprint is clear; otherwise the street ends at the pad edge with a granite
   end wall (logged). (The middle cross street, y 32000, is not used: the station's centre column stands on its line.)
6. Two 74 x 50 m block pads (N1, N2) for jobs 46 and 47, 0.5 cm under the sidewalk; their rectangles and ground z go
   to bayx_north_blocks.json with the pad, the levels and the street and plaza rectangles. N1 and N2 keep the exact
   names and rectangles job 46 (merged) was built to.

Heights: everything is set off the pad's measured top: asphalt +2 cm, sidewalk and kerb top +17 (downtown's 15 cm
reveal), block pad +16.5, paint +0.5 over the asphalt. Nothing on the pad is placed from a guessed absolute height.

Asphalt: city_grid's MI_Grid_Asphalt_Junction everywhere. Its Avenue and Cross instances carry tyre tracks laid
on downtown's 12 m street grid, which would run off-centre on these streets; the junction instance has none.

Water: the pad stands in the bay, so the Clearance is built with allow_water=True; every piece here is on the slab or
on the visible ground west of it (traced), never on open water.

Clearance: one city_clear.Clearance(own_prefix="bxns_") for the run, made after the hiding. Street surfaces are
checked 10 m at a time, lamps one by one; anything not clear is skipped and logged. The Marina jobs that build on
these streets (bxnt_ towers, bxnl_ street life) are left out of those checks, so a re-run after them rebuilds the same
streets under their cars and benches. On the pad, paving and its checks stop at the coping's inner face (38 cm in
from the slab edge): out_seawall's railing posts stand 8 cm in and are 104 cm tall, so a footprint reaching the slab
edge would be blocked by them and the waterfront junctions and streets would never build. Checks on the slab also
leave out out_seawall's riprap (wallx_stones*, wallx_core): its stones and core panels lie in the water outside the
wall face, but their tilted bounding boxes reach up to 1.4 m in over the slab top, past the coping, and would block
the same junctions and streets.

No save step: whoever reviews the result saves it.
Run in the live editor (the PC session only, as RULES.md says), after city_grid.py and street_traffic.py (their
meshes and materials; it stops with a list if one is missing):
    py "Scripts/bayx_north_streets.py"
Log: bayx_north_streets.txt next to this script.
"""
import json
import math
import os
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
ML = unreal.MathLibrary

P = "bxns_"
FOLDER = "Bay/North/Streets"
GRID = "/Game/City/Grid"
GRID_MESH = GRID + "/Meshes"
TRAF = "/Game/City/Traffic"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
JSON_PATH = os.path.join(HERE, "bayx_north_blocks.json")
LATER = ("bxnt_", "bxnl_")   # jobs 46 and 47 build on these streets: not obstacles to the street surfaces or lamps
# out_seawall's riprap on the slab's water faces: tilted stones and sloped core panels whose bounding boxes reach up to
# about 1.4 m in over the slab top, though the stones themselves lie in the water outside the wall face
RIPRAP = ("wallx_stones", "wallx_core")

# ---- the pad
PAD = (-4000.0, 9000.0, 24000.0, 40000.0)     # x0, x1, y0, y1 of bay_slab_n
PAD_TOP = -3740.0                             # SWARM.md: slab top z -3740; measured at run time and checked
PAD_TOL = 8.0
WATER_Z = -3750.0
COPING = 38.0                                 # out_seawall's coping: inner face 38 cm inside the slab edge
EDGE_W = PAD[0] + COPING                      # -3962: west end of the plaza and the north cross street on the pad
INNER = (PAD[0] + COPING, PAD[1] - COPING, PAD[2] + COPING, PAD[3] - COPING)   # inside the coping (and its railing)
DECK = (-3290.0, -2500.0, 6500.0, 30000.0)    # tower_city_bay's boardwalk on the pad's west part (never touched)

# ---- downtown cross-section (city_grid.py), relative to the asphalt top
ASPH = 2.0                   # asphalt top over the pad top
REVEAL = 15.0                # kerb / sidewalk top above the asphalt
LOT = ASPH + REVEAL - 0.5    # block pad top, 0.5 cm under the sidewalk so no two tops are level
SIDEWALK = CP.SIDEWALK       # 500
KERB_W = 25.0
WALK1 = 470.0                # concrete 25..470, base course 470..500
GUT_W = 40.0
RF = 600.0                   # concave fillet radius (the mesh's)
XW0, XW1 = 250.0, 650.0      # zebra band, from the block line
STOP0, STOP1 = 750.0, 790.0  # stop bar, from the block line
DROP_SPAN = 350.0            # half length of a dropped-kerb module
LINE_GAP = 900.0             # centre and edge lines start this far from a block line
PAINT_UP = 0.5               # paint top above the asphalt
NO_SHADOW = ("paint_white", "paint_yellow", "drain", "manhole", "lamp_lens")
END_WALL = 30.0              # granite wall across a street that ends at the pad edge
RAIL_DROP = 60.0             # railing on a sidewalk back that drops more than this (the tie ramp)
CHUNK = 1000.0               # street clearance is checked 10 m at a time

# ---- the grid (20 m streets: 10 m carriageway, kerb faces at +-500 from the centre line)
HC = 500.0
HB = HC + SIDEWALK
AVES = [("ave_w", -1400.0), ("ave_e", 8000.0)]                     # avenues along y, centre x
CROSSES = [("crs_s", 25000.0, -2400.0), ("crs_m", 32000.0, -2400.0), ("crs_n", 39000.0, EDGE_W)]   # name, y, west end
BLOCKS = [("N1", -400.0, 7000.0, 26000.0, 31000.0),               # (name, x0, x1, y0, y1): job 46 builds to these
          ("N2", -400.0, 7000.0, 33000.0, 38000.0)]
TIE_STREET = "crs_n"
PARK_LINE = 276.0            # parking edge line centre, from the centre line (2.2 m bays outside it, 2.4 m lanes in)
LANE_MID = 140.0             # manholes: between the wheel paths of a 2.4 m lane

# ---- the tie ramp
TIE_GRADE = 0.08
TIE_MAX = 2500.0             # longest ramp off the pad edge
TIE_STEP = 250.0

# ---- lamps (street_traffic.py)
LAMP_TOP = 850.0
LAMP_REACH = 190.0
LAMP_IN = 65.0               # pole centre in from the kerb face
LAMP_EVERY = 2500.0

TOWER_MIN, TOWER_MAX = 1023, 1040
TOWER_RX = re.compile(r"^bay_b(\d+)(?:_|$)")

L = []
counts = {}
stops = []


def log(msg):
    L.append(str(msg))
    print("BXNS", msg)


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
        ("asph_junction", "MI_Grid_Asphalt_Junction"), ("walk_x", "MI_Grid_WalkX"), ("walk_y", "MI_Grid_WalkY"),
        ("granite", "MI_Grid_Granite"), ("base", "MI_Grid_BaseCourse"), ("white", "MI_Grid_PaintWhite"),
        ("yellow", "MI_Grid_PaintYellow"), ("tactile", "MI_Grid_Tactile"), ("drain", "MI_Grid_Grate"),
        ("iron", "MI_Grid_Manhole"), ("lot", "MI_Grid_LotPad"))}
    M.update({k: need(f"{TRAF}/{n}") for k, n in (("pole", "M_Traf_Pole"), ("lens", "M_Traf_Lens"))})
    S = {k: need(f"{GRID_MESH}/{n}") for k, n in (
        ("kerb", "SM_Grid_Kerb"), ("kerb_free", "SM_Grid_KerbFree"), ("base_course", "SM_Grid_BaseCourse"),
        ("kerb_arc", "SM_Grid_KerbArc"), ("corner_pad", "SM_Grid_CornerPad"), ("kerb_fillet", "SM_Grid_KerbFillet"),
        ("fillet_pad", "SM_Grid_FilletPad"), ("drop_kerb", "SM_Grid_DropKerb"), ("drop_ramp", "SM_Grid_DropRamp"),
        ("drop_tactile", "SM_Grid_DropTactile"), ("disc", "SM_Grid_Disc"), ("plate", "SM_Grid_Plate"))}
    S["pole"] = need(f"{TRAF}/SM_Traf_Pole")
    if missing:
        raise RuntimeError("missing assets (run city_grid.py and street_traffic.py first): " + ", ".join(missing))
    log(f"assets: {len(M)} materials and {len(S)} meshes loaded (city_grid / street_traffic), none created")
    return M, S


# ------------------------------------------------------------------ the old pad towers: hide, never delete
def hide_components(a):
    n = 0
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        c.set_visibility(False)
        c.set_hidden_in_game(True)
        n += 1
    return n


def hide_old_towers(first_run):
    found = []
    for a in ea.get_all_level_actors():
        m = TOWER_RX.match(a.get_actor_label())
        if m and TOWER_MIN <= int(m.group(1)) <= TOWER_MAX:
            found.append(a)
    if first_run and not found:
        raise RuntimeError("first run but no bay_b%d-bay_b%d actors found: the old north pad towers are missing, "
                           "nothing was hidden" % (TOWER_MIN, TOWER_MAX))
    numbers = sorted({int(TOWER_RX.match(a.get_actor_label()).group(1)) for a in found})
    log("old north pad towers bay_b%d-bay_b%d: %d actors, building numbers %s"
        % (TOWER_MIN, TOWER_MAX, len(found), ",".join(str(n) for n in numbers) if numbers else "none"))
    missing = [n for n in range(TOWER_MIN, TOWER_MAX + 1) if n not in numbers]
    if missing:
        log("building numbers not found (%s): %s"
            % ("first run" if first_run else "already gone on a re-run", ",".join(str(n) for n in missing)))
    for a in found:
        label = a.get_actor_label()
        done = []
        for name, fn in (("components invisible", lambda a=a: hide_components(a)),
                         ("hidden in game", lambda a=a: a.set_actor_hidden_in_game(True)),
                         ("hidden in editor", lambda a=a: a.set_is_temporarily_hidden_in_editor(True)),
                         ("collision off", lambda a=a: a.set_actor_enable_collision(False))):
            try:
                r = fn()
                done.append(name + (" (%d)" % r if isinstance(r, int) and not isinstance(r, bool) else ""))
            except Exception as e:  # noqa: BLE001
                log("%s: %s failed (%s)" % (label, name, e))
        log("HID %s (not destroyed): %s" % (label, ", ".join(done) or "nothing"))
    return len(found)


# ------------------------------------------------------------------ the pad and the ground
def measure_pad(clear):
    """The pad top: the lowest surface above the water over the pad (the slab where no old tower covers it)."""
    xs = [PAD[0] + (i + 0.5) * (PAD[1] - PAD[0]) / 8.0 for i in range(8)]
    ys = [PAD[2] + (j + 0.5) * (PAD[3] - PAD[2]) / 10.0 for j in range(10)]
    samples = [clear.ground(x, y, PAD_TOP + 300.0) for x in xs for y in ys]   # from just above the pad, not the sky
    cands = [z for z in samples if z is not None and z > WATER_Z + 1.0]
    if not cands:
        raise RuntimeError("no ground above the water over the north pad (%d traces): is bay_slab_n there?"
                           % len(samples))
    pad = min(cands)
    if abs(pad - PAD_TOP) > PAD_TOL:
        raise RuntimeError("north pad top measured %.1f, expected about %.1f (SWARM.md): stopping before building "
                           "at the wrong height" % (pad, PAD_TOP))
    log("pad top z %.1f measured (%d traces, lowest above the water)" % (pad, len(samples)))
    return pad


_HIDDEN = []


def hidden_actors():
    """Our own actors and every actor whose meshes are all hidden (hidden things keep collision unless turned off)."""
    if not _HIDDEN:
        _HIDDEN.append([])
        for a in ea.get_all_level_actors():
            if a.get_actor_label().startswith(P):
                _HIDDEN[0].append(a)
                continue
            comps = a.get_components_by_class(unreal.StaticMeshComponent)
            if comps and not any(c.is_visible() for c in comps):
                _HIDDEN[0].append(a)
    return _HIDDEN[0]


def ground_visible(x, y, z_top=PAD_TOP + 300.0):
    """Top of the first visible thing under x, y, the landscape included (skipping our own and hidden actors and HLOD
    stand-ins); None on no hit. Used off the pad, for the tie."""
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    ignore = list(hidden_actors())
    for _ in range(12):
        r = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, z_top), unreal.Vector(x, y, -20000.0),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
                                                   unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None
        t = h.to_tuple()
        if not t[0]:
            return None
        a = t[9] if len(t) > 9 else None
        z = t[5].z
        if a is not None and ("HLOD" in a.get_actor_label()
                              or a.get_class().get_name().startswith("WorldPartitionHLOD")):
            ignore.append(a)
            continue
        return z
    return None


def blocked(clear, x0, x1, y0, y1, z0, z1, margin=0.0, ignore=LATER):
    """clear.blocked_by, leaving out the Marina jobs that build on these streets (bxnt_, bxnl_), and for the plaza
    the tram station's stair and lift, which land on it (tramx_). A box on the slab (inside the coping, grown by
    margin) also leaves out out_seawall's riprap (RIPRAP): its stones and core panels lie in the water outside the
    wall face, and only their tilted bounding boxes reach in over the slab."""
    if min(x0, x1) - margin >= INNER[0] and max(x0, x1) + margin <= INNER[1] and \
            min(y0, y1) - margin >= INNER[2] and max(y0, y1) + margin <= INNER[3]:
        ignore = tuple(ignore) + RIPRAP
    why = clear.blocked_by(x0, x1, y0, y1, z0, z1, margin=margin)
    if why is None or not str(why).startswith(ignore):
        return why
    q = (min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1))
    for i in clear._hits(q, margin):
        who = clear.boxes[i][1]
        if not str(who).startswith(ignore):
            return who
    return None


# ------------------------------------------------------------------ streets, junctions, links
def make_streets():
    out = []
    for name, c in AVES:
        out.append(dict(name=name, ax="y", c=c, hc=HC, hb=HB, a0=PAD[2], a1=PAD[3], mat="asph_junction"))
    for name, c, x0 in CROSSES:
        out.append(dict(name=name, ax="x", c=c, hc=HC, hb=HB, a0=x0, a1=PAD[1], mat="asph_junction"))
    return out


def make_junctions(streets):
    avs = [s for s in streets if s["ax"] == "y"]
    crs = [s for s in streets if s["ax"] == "x"]
    out = []
    for a in avs:
        for c in crs:
            j = dict(id=len(out), av=a, cr=c, x=a["c"], y=c["c"], hx=a["hc"], hy=c["hc"], bx=a["hb"], by=c["hb"],
                     name=f"{a['name']}x{c['name']}")
            j["legs"] = {"W": c["a0"] < j["x"] - j["bx"] - 1.0, "E": c["a1"] > j["x"] + j["bx"] + 1.0,
                         "S": a["a0"] < j["y"] - j["by"] - 1.0, "N": a["a1"] > j["y"] + j["by"] + 1.0}
            out.append(j)
    return out


def make_links(streets, junctions):
    """The stretches of each street between junction boxes, and from a street's end to its first box."""
    links = []
    for st in streets:
        boxes = []
        for j in junctions:
            if j["av"] is st:
                boxes.append((j["y"] - j["by"], j["y"] + j["by"], j))
            elif j["cr"] is st:
                boxes.append((j["x"] - j["bx"], j["x"] + j["bx"], j))
        boxes.sort(key=lambda b: b[0])
        cur, node = st["a0"], "edge"
        for lo, hi, j in boxes:
            if lo - cur > 1.0:
                links.append(dict(st=st, s0=cur, s1=lo, A=node, B="J"))
            cur, node = hi, "J"
        if st["a1"] - cur > 1.0:
            links.append(dict(st=st, s0=cur, s1=st["a1"], A=node, B="edge"))
    return links


class Run:
    """One stretch of a street: vertices S (along), Z (asphalt top), G (lowest ground across the street) and EN/EP
    (ground just outside each sidewalk back), and what each end is: 'J' junction, 'cap' end wall at the pad edge,
    'open' (the tie's foot, flush with the ground)."""

    def __init__(self, st, S, Z, G, EN, EP, endA, endB):
        self.st = st
        self.S, self.Z, self.G, self.EN, self.EP = S, Z, G, EN, EP
        self.endA, self.endB = endA, endB
        self.s0, self.s1 = S[0], S[-1]

    def i_at(self, s):
        i = 0
        while i < len(self.S) - 2 and self.S[i + 1] <= s:
            i += 1
        return i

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
        """Lowest of ground values `key` (G, EN, EP) over the vertices around s0..s1."""
        arr = getattr(self, key)
        i0, i1 = self.i_at(s0), self.i_at(s1) + 1
        return min(arr[i] for i in range(i0, i1 + 1))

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


def flat_run(st, s0, s1, pad, endA, endB):
    z = pad + ASPH
    return Run(st, [s0, s1], [z, z], [pad, pad], [pad, pad], [pad, pad], endA, endB)


def clip_in(x0, x1, y0, y1):
    """A plan box cut back to the coping's inner face. out_seawall's coping and its railing posts (8 cm in from the
    slab face, 104 cm tall: obstacles to the Clearance) are the pad's edge, so nothing here is checked or laid on them.
    """
    return max(x0, INNER[0]), min(x1, INNER[1]), max(y0, INNER[2]), min(y1, INNER[3])


def water_side(st, sg, s):
    """True when the sidewalk on side sg of street st, at along s, runs out to the pad's edge (its block line is a slab
    edge and s is inside the coping's along range): that sidewalk stops at the coping's inner face, which is its edge
    instead of the base course."""
    x, y = XY(st, s, sg * st["hb"])
    if st["ax"] == "y":
        return min(abs(x - PAD[0]), abs(x - PAD[1])) < 1.0 and INNER[2] - 0.5 <= y <= INNER[3] + 0.5
    return min(abs(y - PAD[2]), abs(y - PAD[3])) < 1.0 and INNER[0] - 0.5 <= x <= INNER[1] + 0.5


def coping_cuts(st):
    """Along coordinates where a street's sidewalk passes the coping's inner face lines (water_side may change)."""
    return [INNER[0], INNER[1]] if st["ax"] == "x" else [INNER[2], INNER[3]]


def split_at(a, b, cuts):
    """a..b split at every cut strictly inside it."""
    pts = [a] + sorted(c for c in cuts if a + 0.5 < c < b - 0.5) + [b]
    return [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]


def street_clear(clear, st, s0, s1, z0, z1, hb=None):
    """Clearance of a street stretch (carriageway and sidewalks) inside the coping, 10 m at a time. Returns (ok,
    reason)."""
    hb = st["hb"] if hb is None else hb
    p = s0
    while p < s1 - 0.5:
        q = min(s1, p + CHUNK)
        pa, pb = XY(st, p + 0.5, -hb + 1.0), XY(st, q - 0.5, hb - 1.0)
        x0, x1, y0, y1 = clip_in(min(pa[0], pb[0]), max(pa[0], pb[0]), min(pa[1], pb[1]), max(pa[1], pb[1]))
        if x1 - x0 < 1.0 or y1 - y0 < 1.0:
            p = q
            continue
        why = blocked(clear, x0, x1, y0, y1, z0, z1)
        if why:
            return False, f"s {p:.0f}..{q:.0f}: {why}"
        p = q
    return True, None


# ------------------------------------------------------------------ pieces (out_roads.py / city_grid.py conventions)
def U(st):
    return (1.0, 0.0) if st["ax"] == "x" else (0.0, 1.0)


def W(st):
    return (0.0, 1.0) if st["ax"] == "x" else (1.0, 0.0)


def SIG(st):
    """+1 when (local x = +w, local y = rot90(+w)) runs along +s; city_grid's kerb meshes are built that way."""
    return -1.0 if st["ax"] == "x" else 1.0


def XY(st, s, v):
    return (s, st["c"] + v) if st["ax"] == "x" else (st["c"] + v, s)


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


def paint(B, mat, run, sa, sb, v0, v1, key):
    for a, b in run.subsegs(sa, sb):
        pbox(B, key, mat, run.st, a, b, run.z(a) + PAINT_UP, run.z(b) + PAINT_UP, v0, v1, 0.7, False)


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


# ------------------------------------------------------------------ build: junctions (city_grid.py layout)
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
    B.add("manhole", S_["disc"], M["iron"], xform(x + LANE_MID, y - LANE_MID, z + 0.35, (j["id"] * 53) % 360,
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
        # a side whose block line is the slab edge stops at the coping's inner face, which is its edge (no base course);
        # every strip's ends are cut back to the coping's inner face too
        if side in "WE":                           # kerb along y at x = x -+ hx; this strip owns the corner squares
            q = -1 if side == "W" else 1
            n = (float(q), 0.0)
            F = x + q * hx
            wf = min(abs(x + q * bx - PAD[0]), abs(x + q * bx - PAD[1])) < 1.0
            ka = max(y - by if legs["S"] else y - (hy - RF), INNER[2])
            kb = min(y + by if legs["N"] else y + (hy - RF), INNER[3])
            wa, wb = max(y - by, INNER[2]), min(y + by, INNER[3])
            flat_line(B, "kerb", S_["kerb"], GR, (F, ka), (F, kb), n, zs)
            B.box("walk_y", F + q * KERB_W, F + q * ((SIDEWALK - COPING) if wf else WALK1), wa, wb, gmin - 20.0, zs,
                  M["walk_y"])
            B.box("kerb_back", F, F + q * KERB_W, wa, wb, gmin - 20.0, z - 3.0, M["base"])
            if not wf:
                flat_line(B, "base_course", S_["base_course"], M["base"], (F, wa), (F, wb), n, zs, WALK1)
        else:                                      # kerb along x at y = y -+ hy; stops short of an owning strip
            q = -1 if side == "S" else 1
            n = (0.0, float(q))
            F = y + q * hy
            wf = min(abs(y + q * by - PAD[2]), abs(y + q * by - PAD[3])) < 1.0
            ka = max(x - bx if legs["W"] else x - (hx - RF), INNER[0])
            kb = min(x + bx if legs["E"] else x + (hx - RF), INNER[1])
            wa = max(x - bx if legs["W"] else x - (hx + KERB_W), INNER[0])
            wb = min(x + bx if legs["E"] else x + (hx + KERB_W), INNER[1])
            ba = max(x - bx if legs["W"] else x - (hx + WALK1), INNER[0])
            bb = min(x + bx if legs["E"] else x + (hx + WALK1), INNER[1])
            flat_line(B, "kerb", S_["kerb"], GR, (ka, F), (kb, F), n, zs)
            B.box("walk_x", wa, wb, F + q * KERB_W, F + q * ((SIDEWALK - COPING) if wf else WALK1), gmin - 20.0, zs,
                  M["walk_x"])
            B.box("kerb_back", wa, wb, F, F + q * KERB_W, gmin - 20.0, z - 3.0, M["base"])
            if not wf:
                flat_line(B, "base_course", S_["base_course"], M["base"], (ba, F), (bb, F), n, zs, WALK1)
        bump("closed_sides")


# ------------------------------------------------------------------ the lamp (street_traffic.py)
def build_lamp(bt, bx, by, dx, dy, zg, mats, meshes):
    """street_traffic.build_lamp with its street level G replaced by the local asphalt top zg (sidewalk zg + 15). Job 47
    reads the poles back (bxns_lamp_pole instances, at the pole's x, y) to put its palms between them."""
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


# ------------------------------------------------------------------ build: one run of a street
def build_run(B, M, S_, run):
    st = run.st
    hc, hb = st["hc"], st["hb"]
    walk = M["walk_x"] if st["ax"] == "x" else M["walk_y"]
    a, b = run.s0, run.s1
    ra = a + (END_WALL if run.endA == "cap" else 0.0)
    rb = b - (END_WALL if run.endB == "cap" else 0.0)
    gkey = {-1: "EN", 1: "EP"}

    # asphalt carriageway
    for sa, sb in run.subsegs(ra, rb):
        za, zb = run.z(sa), run.z(sb)
        depth = min(za, zb) - run.g("G", sa, sb) + 20.0
        pbox(B, "asph_" + st["mat"].split("_")[1], M[st["mat"]], st, sa, sb, za, zb, -hc, hc, max(depth, 20.0))
    bump("asphalt_m", (rb - ra) / 100.0)

    drops, zebras = [], []
    if run.endA == "J":
        drops.append(a + (XW0 + XW1) / 2.0)
        zebras.append(("A", a))
    if run.endB == "J":
        drops.append(b - (XW0 + XW1) / 2.0)
        zebras.append(("B", b))

    for sg in (-1, 1):
        face = sg * hc
        # kerb with dropped modules at the crossings
        cuts = [c for c in drops if ra + DROP_SPAN <= c <= rb - DROP_SPAN]
        pieces, cur = [], ra
        for c in sorted(cuts):
            pieces.append((cur, c - DROP_SPAN))
            cur = c + DROP_SPAN
        pieces.append((cur, rb))
        kerb_pieces = list(pieces)
        # split where the sidewalk passes the coping's inner face line, so each piece is all waterfront or none
        pieces = [q for pa, pb in pieces for q in split_at(pa, pb, coping_cuts(st))]
        for pa, pb in kerb_pieces:
            strip_mesh(B, "kerb", S_["kerb"], M["granite"], run, pa, pb, face, sg)
        for c in cuts:
            for key, mat in (("drop_kerb", M["granite"]), ("drop_ramp", walk), ("drop_tactile", M["tactile"])):
                centred_mesh(B, key, S_[key], mat, run, c, face, sg, REVEAL, m=run.slope(c))
            bump("dropped_kerbs")
        # concrete (split round the drops), the kerb's backing, base course, retaining edge and railing on a ramp
        for pa, pb in pieces:
            # a waterfront sidewalk runs on to the coping's inner face (the coping is its edge, no base course)
            outer = (SIDEWALK - COPING) if water_side(st, sg, (pa + pb) / 2.0) else WALK1
            for sa, sb in run.subsegs(pa, pb):
                za, zb = run.z(sa) + REVEAL, run.z(sb) + REVEAL
                gl = run.g(gkey[sg], sa, sb)
                pbox(B, "walk_" + st["ax"], walk, st, sa, sb, za, zb, face + sg * KERB_W, face + sg * outer,
                     max(min(za, zb) - gl + 20.0, 15.0))
        for sa, sb in run.subsegs(ra, rb):
            za, zb = run.z(sa), run.z(sb)
            gl = run.g("G", sa, sb)
            pbox(B, "kerb_back", M["base"], st, sa, sb, za - 3.0, zb - 3.0, face, face + sg * KERB_W,
                 max(min(za, zb) - 3.0 - gl + 20.0, 1.0))
            ge = run.g(gkey[sg], sa, sb)
            if min(za, zb) - 12.0 - ge > 3.0 and not water_side(st, sg, (sa + sb) / 2.0):
                pbox(B, "retaining", M["base"], st, sa, sb, za - 11.0, zb - 11.0, face + sg * WALK1,
                     face + sg * (SIDEWALK - 0.5), min(za, zb) - 11.0 - ge + 20.0)
                bump("retaining_m", (sb - sa) / 100.0)
        for pa, pb in split_at(ra, rb, coping_cuts(st)):
            if not water_side(st, sg, (pa + pb) / 2.0):
                strip_mesh(B, "base_course", S_["base_course"], M["base"], run, pa, pb, face, sg, inward=WALK1)
        railing(B, M, run, ra, rb, sg, gkey[sg])
        bump("sidewalk_m", (rb - ra) / 100.0)
        # drains in the gutter, every 30 m, clear of the drops and the ends
        p = ra + 1500.0
        while p < rb - 600.0:
            if all(abs(p - c) > DROP_SPAN + 60 for c in drops):
                centred_mesh(B, "drain", S_["plate"], M["drain"], run, p, face - sg * GUT_W / 2.0, sg, 0.5,
                             (0.36, 0.70, 3.0))
                bump("drains")
            p += 3000.0

    # zebras (bars 50 wide at 100 pitch, centred, inside the gutters) and stop bars
    nbar = int((2.0 * (hc - GUT_W) - 50.0) // 100.0) + 1
    for end, sb_ in zebras:
        d = 1.0 if end == "A" else -1.0
        za0, za1 = sorted((sb_ + d * XW0, sb_ + d * XW1))
        for k in range(nbar):
            v0 = -25.0 - 50.0 * (nbar - 1) + 100.0 * k
            paint(B, M["white"], run, za0, za1, v0, v0 + 50.0, "paint_white")
        # across the approaching lanes, as street_traffic drives (DRIVE_RIGHT: +y is right of +x): an east leg's
        # westbound cars drive at -y, so its bar is at -y
        sgn = SIG(st) if end == "A" else -SIG(st)
        s_a, s_b = sorted((sb_ + d * STOP0, sb_ + d * STOP1))
        paint(B, M["white"], run, s_a, s_b, sgn * 30.0, sgn * (hc - GUT_W - 10.0), "paint_white")
        bump("zebras")

    # markings: double yellow centre line, a parking edge line each side with bay ticks every 6 m, manholes
    m0 = a + {"J": LINE_GAP, "cap": 600.0, "open": 300.0}[run.endA]
    m1 = b - {"J": LINE_GAP, "cap": 600.0, "open": 300.0}[run.endB]
    if m1 - m0 > 600.0:
        for s in (-1, 1):
            paint(B, M["yellow"], run, m0, m1, s * 20.0 - 6.0, s * 20.0 + 6.0, "paint_yellow")
            paint(B, M["white"], run, m0, m1, s * PARK_LINE - 6.0, s * PARK_LINE + 6.0, "paint_white")
            t = m0 + 300.0
            while t + 12.0 <= m1 - 300.0:
                lo, hi = sorted((s * (PARK_LINE + 6.0), s * (hc - GUT_W)))
                paint(B, M["white"], run, t, t + 12.0, lo, hi, "paint_white")
                t += 600.0
        n_mh = max(1, int((m1 - m0) / 4500.0))
        for k in range(n_mh):
            s = m0 + (m1 - m0) * (k + 0.5) / n_mh
            centred_mesh(B, "manhole", S_["disc"], M["iron"], run, s, (1 if k % 2 else -1) * LANE_MID, 1, 0.35,
                         (0.7, 0.7, 3.0))
            bump("manholes")

    # ends: a granite wall across at the pad edge, or the tie's foot flush with the ground
    for end in ("A", "B"):
        kind = run.endA if end == "A" else run.endB
        d = 1.0 if end == "A" else -1.0
        s_e = a if end == "A" else b
        x, y = XY(st, s_e, 0.0)
        u = U(st)
        if kind == "cap":
            s_w = s_e + d * END_WALL
            z_e = run.z(s_w)
            lo_s, hi_s = sorted((s_e, s_w))
            # across both sidewalks, stopping at the coping's inner face on a waterfront side
            v0, v1 = (sg * (hb - (COPING if water_side(st, sg, (lo_s + hi_s) / 2.0) else 0.0)) for sg in (-1, 1))
            pbox(B, "end_wall", M["base"], st, lo_s, hi_s, z_e + REVEAL, z_e + REVEAL, v0, v1,
                 z_e + REVEAL - run.g("G", lo_s, hi_s) + 20.0)
            n = (-d * u[0], -d * u[1])          # from the kerb face toward the wall
            p_a, p_b = XY(st, s_w + d * KERB_W, -(hc - GUT_W)), XY(st, s_w + d * KERB_W, hc - GUT_W)
            flat_line(B, "kerb_free", S_["kerb_free"], M["granite"], p_a, p_b, n, z_e + REVEAL)
            stops.append(f"{st['name']} ends at the pad edge, s {s_e:.0f} ({x:.0f}, {y:.0f}): granite end wall")
            bump("end_walls")
        elif kind == "open":
            n = (d * u[0], d * u[1])            # the kerb's face looks out over the ground, its back on the sidewalk
            z_e = run.z(s_e)
            for sg in (-1, 1):
                p_a, p_b = XY(st, s_e, sg * hc), XY(st, s_e, sg * hb)
                flat_line(B, "kerb_free", S_["kerb_free"], M["granite"], p_a, p_b, n, z_e + REVEAL)
            stops.append(f"{st['name']} meets the ground at s {s_e:.0f} ({x:.0f}, {y:.0f}), asphalt z {z_e:.1f}")


# ------------------------------------------------------------------ lamps (street_traffic.py's layout and lamp)
def lamps(B, M, S_, clear, run, why_skip):
    """Lamps every 25 m on both sidewalks (street_traffic's layout per face: centred, first lamp >= 10 m in from a
    face end); faces under 20 m get none. Junction boxes: see junction_lamps."""
    a = run.s0 + (END_WALL if run.endA == "cap" else 0.0)
    b = run.s1 - (END_WALL if run.endB == "cap" else 0.0)
    ln = b - a
    if ln < 2000.0:
        return
    n = int((ln - 2000.0) / LAMP_EVERY) + 1
    mid = (a + b) / 2.0
    for sg in (-1, 1):
        for i in range(n):
            place_lamp(B, M, S_, clear, run, mid + (i - (n - 1) / 2.0) * LAMP_EVERY, sg, why_skip)


def place_lamp(B, M, S_, clear, run, s, sg, why_skip):
    st = run.st
    v = sg * (st["hc"] + LAMP_IN)
    x, y = XY(st, s, v)
    w = W(st)
    place_lamp_xy(B, M, S_, clear, x, y, -sg * w[0], -sg * w[1], run.z(s), why_skip)


def junction_lamps(B, M, S_, clear, j, why_skip):
    """A lamp on the sidewalk carried across each closed side of a junction, on its centre line, so the walks round
    the pad's edge (the waterfront) keep the 25 m rhythm across the junctions."""
    for side in "WESN":
        if j["legs"][side]:
            continue
        if side in "WE":
            q = -1.0 if side == "W" else 1.0
            place_lamp_xy(B, M, S_, clear, j["x"] + q * (j["hx"] + LAMP_IN), j["y"], -q, 0.0, j["z"], why_skip)
        else:
            q = -1.0 if side == "S" else 1.0
            place_lamp_xy(B, M, S_, clear, j["x"], j["y"] + q * (j["hy"] + LAMP_IN), 0.0, -q, j["z"], why_skip)


def place_lamp_xy(B, M, S_, clear, x, y, dx, dy, zg, why_skip):
    """One lamp at x, y (sidewalk over asphalt top zg), its arm reaching along (dx, dy) over the road."""
    hx, hy = x + dx * (LAMP_REACH + 40.0), y + dy * (LAMP_REACH + 40.0)
    box = (min(x - 40, hx - 40), max(x + 40, hx + 40), min(y - 40, hy - 40), max(y + 40, hy + 40),
           zg + REVEAL + 1.0, zg + LAMP_TOP + 60.0)
    why = blocked(clear, *box, margin=10.0)
    if why:
        why_skip[why] = why_skip.get(why, 0) + 1
        log(f"  lamp at ({x:.0f}, {y:.0f}) skipped: blocked by {why}")
        return
    clear.claim(*box)
    build_lamp(B, x, y, dx, dy, zg, M, S_)
    bump("lamps")


# ------------------------------------------------------------------ the plaza on the pad's west part, block pads
def plaza_rects():
    """The pad's west part outside the boardwalk, at sidewalk level: (x0, x1, y0, y1)."""
    y_s = PAD[2] + COPING
    y_n = 39000.0 - HB                           # the north cross street's south block line
    return [(EDGE_W, DECK[0] - 2.0, y_s, DECK[3]),          # west of the boardwalk (2 cm clear of its wall)
            (DECK[1] + 2.0, -2400.0, y_s, DECK[3]),         # between the boardwalk and the west avenue
            (EDGE_W, -2400.0, DECK[3], y_n)]                # north of the boardwalk, to the north cross street


def build_plaza(B, M, clear, pad):
    """Concrete paving at sidewalk level in 10 m tiles (a blocked tile is left out and logged), with a granite edge
    along the pad edge."""
    zt = pad + ASPH + REVEAL
    laid, total = [], 0
    for x0, x1, y0, y1 in plaza_rects():
        nx, ny = max(1, int(math.ceil((x1 - x0) / 1000.0))), max(1, int(math.ceil((y1 - y0) / 1000.0)))
        for i in range(nx):
            for k in range(ny):
                a0, a1 = x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx
                b0, b1 = y0 + (y1 - y0) * k / ny, y0 + (y1 - y0) * (k + 1) / ny
                total += 1
                why = blocked(clear, a0 + 1.0, a1 - 1.0, b0 + 1.0, b1 - 1.0, pad + 1.0, zt + 230.0,
                              ignore=LATER + ("tramx_",))
                if why:
                    log(f"  plaza tile {a0:.0f}..{a1:.0f} x {b0:.0f}..{b1:.0f} left out: blocked by {why}")
                    continue
                B.box("plaza", a0, a1, b0, b1, pad - 20.0, zt - 0.3, M["walk_x"])
                laid.append((a0, a1, b0, b1))
    # granite edge 30 cm wide along the pad's west edge and the south edge west of the boardwalk, 0.3 cm proud
    for a0, a1, b0, b1 in laid:
        if abs(a0 - EDGE_W) < 0.5:
            B.box("plaza_edge", a0, a0 + 30.0, b0, b1, pad - 20.0, zt, M["base"])
        if abs(b0 - (PAD[2] + COPING)) < 0.5:
            B.box("plaza_edge", a0 + (30.0 if abs(a0 - EDGE_W) < 0.5 else 0.0), a1, b0, b0 + 30.0, pad - 20.0, zt,
                  M["base"])
    log(f"plaza: {len(laid)} of {total} tiles laid")
    bump("plaza_m2", sum((a1 - a0) * (b1 - b0) for a0, a1, b0, b1 in laid) / 1e4)
    return laid


def build_blocks(B, M, clear, pad):
    made = []
    for name, x0, x1, y0, y1 in BLOCKS:
        why = blocked(clear, x0 + 1.0, x1 - 1.0, y0 + 1.0, y1 - 1.0, pad + 1.0, pad + LOT)
        if why:
            log(f"block {name}: pad left out, blocked by {why}")
        else:
            B.box("lot", x0, x1, y0, y1, pad - 20.0, pad + LOT, M["lot"])
        made.append((name, x0, x1, y0, y1))
    log(f"blocks: {len(made)} block rectangles for jobs 46-47")
    return made


# ------------------------------------------------------------------ the tie
def tie_run(clear, st, link, pad):
    """The north cross street's west stretch, from its junction box out to the pad's west edge and, where the visible
    ground beyond is lower, on down an 8 % ramp until its asphalt meets the ground (edge to edge, same height).
    Returns (Run, what happened). Without a ramp the stretch ends at the pad edge with an end wall."""
    hb = st["hb"]
    z_pad = pad + ASPH
    s1 = link["s1"]
    flat = flat_run(st, EDGE_W, s1, pad, "cap", "J")
    # the pad's own edge: out_seawall's coping (top about pad + 21) if it is there
    eg = [clear.ground(PAD[0] + COPING / 2.0, st["c"] + v, pad + 150.0) for v in (-hb + 50.0, 0.0, hb - 50.0)]
    eg = [g for g in eg if g is not None]
    edge_top = max(eg) if eg else pad
    z_edge = max(z_pad, edge_top + 0.5)
    # the visible ground west of the pad, sampled every 2.5 m: lowest and highest across the street, and just
    # outside each sidewalk back (for the retaining edge and railing)
    S, Zr, G, GX, EN, EP = [], [], [], [], [], []
    s, found = PAD[0], None
    while s >= PAD[0] - TIE_MAX - 1e-6:
        across = [ground_visible(s - 1.0, st["c"] + v) for v in (-hb + 30.0, -st["hc"], 0.0, st["hc"], hb - 30.0)]
        if any(g is None for g in across):
            return flat, f"no visible ground at x {s:.0f} west of the pad"
        en, ep = ground_visible(s - 1.0, st["c"] - hb - 60.0), ground_visible(s - 1.0, st["c"] + hb + 60.0)
        S.append(s)
        Zr.append(z_edge - TIE_GRADE * (PAD[0] - s))
        G.append(min(across))
        GX.append(max(across))
        EN.append(min(across) if en is None else en)
        EP.append(min(across) if ep is None else ep)
        if Zr[-1] <= GX[-1] + 0.01:
            found = len(S) - 1
            break
        s -= TIE_STEP
    if found is None:
        return flat, f"the ground west of the pad is more than {TIE_MAX * TIE_GRADE:.0f} cm under the road"
    if GX[0] > z_edge + 5.0:
        return flat, f"the ground west of the pad (z {GX[0]:.1f}) is higher than the pad edge (z {z_edge:.1f})"
    if found > 0:
        # the foot: where the 8 % line meets the highest ground across, between the last two samples
        f0, f1 = Zr[-2] - GX[-2], Zr[-1] - GX[-1]
        t = f0 / max(f0 - f1, 1e-6)
        S[-1] = S[-2] - TIE_STEP * max(0.0, min(1.0, t))
        Zr[-1] = z_edge - TIE_GRADE * (PAD[0] - S[-1])
    else:
        # level with the pad edge: the road just runs on to the edge and butts the ground there
        S, Zr, G, EN, EP = [PAD[0]], [z_edge], [min(G[0], pad)], [EN[0]], [EP[0]]
    s_foot = S[-1]
    # the pad side: over the coping, then down to the pad's road level at 8 %
    s_down = EDGE_W + (z_edge - z_pad) / TIE_GRADE
    S_all = list(reversed(S)) + [EDGE_W]
    Z_all = list(reversed(Zr)) + [z_edge]
    G_all = list(reversed(G)) + [pad]
    EN_all = list(reversed(EN)) + [pad]
    EP_all = list(reversed(EP)) + [pad]
    if s_down > EDGE_W + 1.0:
        S_all.append(s_down)
        Z_all.append(z_pad)
        G_all.append(pad)
        EN_all.append(pad)
        EP_all.append(pad)
    S_all.append(s1)
    Z_all.append(z_pad)
    G_all.append(pad)
    EN_all.append(pad)
    EP_all.append(pad)
    # clearance of the ramp off the pad (the slab itself stops at x -4000, so the box stops just short of it)
    pa, pb = XY(st, s_foot, -hb), XY(st, PAD[0] - 0.5, hb)
    why = None
    if s_foot < PAD[0] - 1.0:
        why = blocked(clear, min(pa[0], pb[0]), max(pa[0], pb[0]), min(pa[1], pb[1]), max(pa[1], pb[1]),
                      min(G) + 1.0, z_edge + REVEAL + 230.0)
    if why:
        return flat, f"the ramp's footprint x {s_foot:.0f}..{PAD[0]:.0f} is blocked by {why}"
    r = Run(st, S_all, Z_all, G_all, EN_all, EP_all, "open", "J")
    over = ", over the coping" if z_edge > z_pad + 1.0 else ""
    if s_foot >= PAD[0] - 1.0:
        return r, (f"the ground beyond is level with the pad edge (z {z_edge:.1f}{over}): the road butts it at "
                   f"x {PAD[0]:.0f}")
    return r, (f"ramp from the pad edge (z {z_edge:.1f}{over}) down {z_edge - Zr[-1]:.0f} cm at "
               f"{TIE_GRADE * 100:.0f} % to the ground at x {s_foot:.0f} (z {Zr[-1]:.1f})")


# ------------------------------------------------------------------ blocks json
def write_blocks_json(pad, streets, blocks, plaza, tie):
    data = {
        "job": "bayx_north_streets",
        "pad": {"x0": PAD[0], "x1": PAD[1], "y0": PAD[2], "y1": PAD[3], "top": round(pad, 2)},
        "levels": {"asphalt_top": round(pad + ASPH, 2), "sidewalk_top": round(pad + ASPH + REVEAL, 2),
                   "lot_top": round(pad + LOT, 2)},
        "streets": [{"kind": "avenue" if st["ax"] == "y" else "cross_street", "name": st["name"],
                     "x0": st["c"] - st["hb"] if st["ax"] == "y" else st["a0"],
                     "x1": st["c"] + st["hb"] if st["ax"] == "y" else st["a1"],
                     "y0": st["a0"] if st["ax"] == "y" else st["c"] - st["hb"],
                     "y1": st["a1"] if st["ax"] == "y" else st["c"] + st["hb"],
                     "carriageway_half": st["hc"]} for st in streets],
        "plaza": [{"x0": round(a0, 1), "x1": round(a1, 1), "y0": round(b0, 1), "y1": round(b1, 1)}
                  for a0, a1, b0, b1 in plaza],
        "tie": tie,
        "blocks": [{"name": n, "x0": x0, "x1": x1, "y0": y0, "y1": y1, "z": round(pad + LOT, 2)}
                   for n, x0, x1, y0, y1 in blocks],
    }
    with open(JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)
    log(f"blocks json: {JSON_PATH} ({len(blocks)} blocks, {len(data['streets'])} streets)")


# ------------------------------------------------------------------ run
def run():
    first_run = not any(a.get_actor_label().startswith(P) for a in ea.get_all_level_actors())
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"first run: {first_run}; destroyed {len(gone)} old {P}* actors (only my own)")
    hide_old_towers(first_run)
    M, S_ = load_assets()
    # made after the hiding, so the hidden towers are not obstacles; the pad is a dry slab in the bay
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    pad = measure_pad(clear)
    z_pad = pad + ASPH
    zs_top = z_pad + REVEAL + 230.0
    streets = make_streets()
    junctions = make_junctions(streets)
    links = make_links(streets, junctions)
    log(f"{len(streets)} streets, {len(junctions)} junctions, {len(links)} links")
    B = Batch()

    nj = 0
    for j in junctions:
        j["z"] = z_pad
        why = blocked(clear, *clip_in(j["x"] - j["bx"] + 1, j["x"] + j["bx"] - 1, j["y"] - j["by"] + 1,
                                      j["y"] + j["by"] - 1), pad + 1.0, zs_top)
        if why:
            log(f"junction {j['name']} ({j['x']:.0f}, {j['y']:.0f}): blocked by {why}, left out")
            continue
        build_junction(B, M, S_, j, pad)
        j["built"] = True
        nj += 1
    log(f"junctions built: {nj}/{len(junctions)}")

    runs, tie = [], {"built": False}
    for lk in links:
        st = lk["st"]
        if lk["A"] == "edge" and st["name"] == TIE_STREET:
            r, what = tie_run(clear, st, lk, pad)
            log(f"tie ({st['name']}): {what}")
            if r.endA == "open":
                tie = {"built": True, "street": st["name"], "x0": round(r.s0, 1), "x1": PAD[0],
                       "y0": st["c"] - st["hb"], "y1": st["c"] + st["hb"], "foot_z": round(r.Z[0], 2),
                       "edge_z": round(max(r.Z), 2)}
            else:
                tie = {"built": False, "street": st["name"], "why": what}
        else:
            r = flat_run(st, lk["s0"], lk["s1"], pad, "J" if lk["A"] == "J" else "cap",
                         "J" if lk["B"] == "J" else "cap")
        ok, why = street_clear(clear, st, max(r.s0, PAD[0]), r.s1, pad + 1.0, max(r.Z) + REVEAL + 230.0)
        if not ok:
            log(f"{st['name']} {r.s0:.0f}..{r.s1:.0f}: left out, {why}")
            continue
        try:
            build_run(B, M, S_, r)
            runs.append(r)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED {st['name']} run {r.s0:.0f}..{r.s1:.0f}: {e}\n{traceback.format_exc()[-800:]}")
    plaza = build_plaza(B, M, clear, pad)
    blocks = build_blocks(B, M, clear, pad)
    why_skip = {}
    for r in runs:
        lamps(B, M, S_, clear, r, why_skip)
    for j in junctions:
        if j.get("built"):
            junction_lamps(B, M, S_, clear, j, why_skip)
    B.flush()
    # job 47 puts cars and street life on every street in the json: a street with nothing built is left out of it
    built = [st for st in streets if any(r.st is st for r in runs)
             or any(j.get("built") and st in (j["av"], j["cr"]) for j in junctions)]
    for st in streets:
        if st not in built:
            log(f"{st['name']}: nothing built, left out of the json")
    write_blocks_json(pad, built, blocks, plaza, tie)

    for st in streets:
        length = sum(r.s1 - r.s0 for r in runs if r.st is st)
        log(f"{st['name']}: {length / 100.0:.0f} m of street stretches built")
    log(f"street ends ({len(stops)}):")
    for s in stops:
        log("  " + s)
    if why_skip:
        log("lamps skipped: " + "; ".join(f"{k}: {v}" for k, v in sorted(why_skip.items(), key=lambda t: -t[1])))
    log("counts: " + ", ".join(f"{k} {v:.0f}" if isinstance(v, float) else f"{k} {v}"
                               for k, v in sorted(counts.items()) if not k.startswith("inst_")))
    log(f"skipped {clear.skipped} spots that were not clear")


try:
    run()
except Exception as e:  # noqa: BLE001
    log("FAILED: %s\n%s" % (e, traceback.format_exc()[-1800:]))
try:
    with open(LOG_PATH, "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
