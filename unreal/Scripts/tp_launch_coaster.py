"""1171 tp_launch_coaster (label prefix tplx_, folder City/Attractions/ThemePark/Launch).

SWARM.md table row 1171, word for word:
    "Theme park plot `launch`: a launch coaster, 0 to 200 km/h, a 160 m top-hat tower, a
    vertical spike and a lap round the plot. A `track` ride with a launch segment."

Governing text, in substance: RULES.md (never delete or rename a file; never change or
destroy anything that isn't yours; spawn only actors whose label starts with your prefix,
own folder, own materials, no save/delete/shell calls, keep out of the tower and the
office), the City build-out rules (additions only, `city_clear.Clearance` before every
piece, stand on traced ground, invented names, no real brands, no browns on furniture)
and the "Everything works" contract for the Dec 17 attractions (SWARM.md rows 1162-1196):
a `track` ride needs one WurkRideStation box tagged `type:track`, path point actors
`<prefix>trk_<ride>_<0000>` tagged WurkRidePoint and `i:<n>` every 2-5 m (the point's roll
is the track's bank) with `launch:<km/h>`/`brake` on the point where that segment starts,
and cars tagged WurkRideCar with `car:<n>` and `seat:<cm>`; every actor of the ride
carries `ride:<id>`.

What it builds and where: the `launch` plot of the theme park (150 x 300 m), read from
unreal/Scripts/attractions_sites.json (written by job 1162); when the json is not there,
the first theme_park candidate of sys_attraction_sites.py and its launch plot are used.
On the plot's own ground slab:

  - APEX COMET, a launch coaster circuit (travel direction along the control points):
    a covered station with canopy, switchback queue, operator booth and sign; a 90 m
    magnetic launch that takes the train 0 to 200 km/h; a 160 m top-hat tower (vertical
    climb, banked 180 at the top, vertical drop); a 120 m vertical spike (the same shape,
    tighter) and a long lap round the plot with airtime hills and banked turns, back
    through a brake run into the station;
  - the ride contract: the `tplx_comet` station (WurkRideStation, type:track), route
    points every 3.5 m along the whole circuit (WurkRidePoint, i:<n>, `launch:200` at the
    launch start, `brake` at the brakes), four train cars (WurkRideCar, car:<n>,
    seat:110), every actor tagged `ride:tplx_comet`;
  - plaza dressing: paved slab, palms and shrubs in planters, benches, lamp posts, bins,
    a launch arch with the invented name, warm point lights.

The track, supports, station, train and plaza are engine shapes with reused materials
plus a few flat materials made in /Game/City/Attractions/ThemePark/Launch. Nothing
existing is moved, hidden or deleted: the only actors destroyed are tplx_* from a
previous run of this script.

Run in the live editor (PC session only):
    py "Scripts/tp_launch_coaster.py"
Log: tp_launch_coaster.txt next to this script. Units are cm, z is up. Never saves.
"""

import json
import math
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402

P = "tplx_"
FOLDER = "City/Attractions/ThemePark/Launch"
GAME = "/Game/City/Attractions/ThemePark/Launch"
SITE_JSON = os.path.join(HERE, "attractions_sites.json")
LOG_PATH = os.path.join(HERE, "tp_launch_coaster.txt")

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
MP = unreal.MaterialProperty

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
PALM = "/Game/Exterior/Props/SM_ext_palm"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"
BENCH_SEAT = "/Game/Bay/ParkDetail/SM_ParkX_SlatSeat"
BENCH_BACK = "/Game/Bay/ParkDetail/SM_ParkX_SlatBack"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

WATER_Z = -3750.0
FALLBACK_THEME = (-230000.0, -170000.0, 20000.0, 80000.0)  # sys_attraction_sites.THEME_CANDS[0]

RIDE = P + "comet"
RIDE_NAME = "APEX COMET"
STEP = 350.0               # ride point spacing along the track (the contract's 2-5 m)
RAIL_HALF = 65.0           # rail offset from the centreline
SPINE_DROP = 30.0          # spine centre below the rails
TRACK_FLOOR = 60.0         # the spline never dips the structure into the ground slab
LAUNCH_KMH = 200

REUSED = {
    "white": "/Game/City/Plazas/M_PLZ_White",
    "steel": "/Game/City/Plazas/M_PLZ_Steel",
    "stone": "/Game/City/Plazas/M_PLZ_Stone",
    "black": "/Game/City/Plazas/M_PLZ_Black",
    "darkmetal": "/Game/City/Plazas/M_PLZ_DarkMetal",
    "concrete": "/Game/City/Plazas/M_PLZ_Concrete",
    "glass": "/Game/Bay/MI_Bay_GlassTeal",
    "glowwarm": "/Game/City/Signage/M_SGN_GlowWarm",
    "paint_red": "/Game/City/Traffic/M_Traf_Paint_red",
    "paint_white": "/Game/City/Traffic/M_Traf_Paint_white",
    "paint_graphite": "/Game/City/Traffic/M_Traf_Paint_graphite",
    "benchslat": "/Game/Bay/ParkDetail/M_ParkX_BenchSlat",
    "benchmetal": "/Game/Bay/ParkDetail/M_ParkX_BlackMetal",
    "soil": "/Game/City/Furniture/M_Furn_Soil",
}

# Closed-loop track control points, plot-local cm (origin = plot centre, z above slab):
# (x, y, z, bank degrees). Travel direction follows the order.
CTRL = [
    # station straight, heading +y at x -4000 (the last span closes back into it)
    (-4000.0, -6500.0, 60.0, 0.0),
    # launch: 90 m straight, 0 -> 200 km/h
    (-4000.0, 2500.0, 60.0, 0.0),
    # top hat: climb to 160 m
    (-4000.0, 3400.0, 500.0, 0.0),
    (-4000.0, 3900.0, 1800.0, 0.0),
    (-4000.0, 4200.0, 6000.0, 0.0),
    (-4000.0, 4300.0, 12000.0, 0.0),
    (-4000.0, 4400.0, 16000.0, 0.0),
    # banked 180 at the top (centre -2500, 4400, radius 1500)
    (-3960.0, 5150.0, 16080.0, -8.0),
    (-3250.0, 5830.0, 16100.0, -18.0),
    (-2500.0, 5900.0, 16100.0, -24.0),
    (-1750.0, 5830.0, 16100.0, -18.0),
    (-1040.0, 5150.0, 16080.0, -8.0),
    (-1000.0, 4400.0, 16000.0, 0.0),
    # vertical drop at x -1000, heading -y
    (-1000.0, 4300.0, 12000.0, 0.0),
    (-1000.0, 4200.0, 6000.0, 0.0),
    (-1000.0, 3900.0, 1800.0, 0.0),
    (-1000.0, 3400.0, 500.0, 0.0),
    (-1000.0, 2500.0, 60.0, 0.0),
    (-1000.0, 1400.0, 60.0, 0.0),
    # spike: climb at x -1000, heading -y, to 120 m
    (-1000.0, 500.0, 60.0, 0.0),
    (-1000.0, -300.0, 500.0, 0.0),
    (-1000.0, -800.0, 1800.0, 0.0),
    (-1000.0, -1100.0, 6000.0, 0.0),
    (-1000.0, -1200.0, 9000.0, 0.0),
    (-1000.0, -1300.0, 12000.0, 0.0),
    # banked 180 at the spike top (centre 500, -1300, radius 1500), banked the other way
    (-960.0, -2050.0, 12080.0, 8.0),
    (-250.0, -2730.0, 12100.0, 18.0),
    (500.0, -2800.0, 12100.0, 24.0),
    (1250.0, -2730.0, 12100.0, 18.0),
    (1960.0, -2050.0, 12080.0, 8.0),
    (2000.0, -1300.0, 12000.0, 0.0),
    # drop at x 2000, heading +y
    (2000.0, -1200.0, 9000.0, 0.0),
    (2000.0, -1100.0, 6000.0, 0.0),
    (2000.0, -800.0, 1800.0, 0.0),
    (2000.0, -300.0, 500.0, 0.0),
    (2000.0, 500.0, 60.0, 0.0),
    # lap: north along x 2000 with airtime hills
    (2000.0, 1400.0, 60.0, 0.0),
    (2000.0, 2400.0, 500.0, 0.0),
    (2000.0, 3200.0, 60.0, 0.0),
    (2000.0, 4400.0, 60.0, 0.0),
    (2000.0, 5400.0, 700.0, 0.0),
    (2000.0, 6400.0, 60.0, 0.0),
    (2000.0, 7600.0, 60.0, 0.0),
    (2000.0, 8600.0, 600.0, 0.0),
    (2000.0, 9600.0, 60.0, 0.0),
    (2000.0, 10800.0, 60.0, 0.0),
    # north 180, right turn (centre 4500, 10800, radius 2500), banked
    (2450.0, 12500.0, 120.0, -18.0),
    (3050.0, 13270.0, 140.0, -24.0),
    (4500.0, 13300.0, 140.0, -28.0),
    (5950.0, 13270.0, 140.0, -24.0),
    (6550.0, 12500.0, 120.0, -18.0),
    (7000.0, 10800.0, 60.0, 0.0),
    # east straight at x 7000, heading -y, with hills
    (7000.0, 9400.0, 60.0, 0.0),
    (7000.0, 8400.0, 600.0, 0.0),
    (7000.0, 7200.0, 60.0, 0.0),
    (7000.0, 5800.0, 60.0, 0.0),
    (7000.0, 4600.0, 720.0, 0.0),
    (7000.0, 3400.0, 60.0, 0.0),
    (7000.0, 2000.0, 60.0, 0.0),
    (7000.0, 800.0, 650.0, 0.0),
    (7000.0, -600.0, 60.0, 0.0),
    (7000.0, -2000.0, 60.0, 0.0),
    (7000.0, -3400.0, 700.0, 0.0),
    (7000.0, -4800.0, 60.0, 0.0),
    (7000.0, -6200.0, 60.0, 0.0),
    (7000.0, -7400.0, 500.0, 0.0),
    (7000.0, -8000.0, 60.0, 0.0),
    # south-west 90 right (centre 5000, -8000), banked
    (6200.0, -8800.0, 80.0, -10.0),
    (5400.0, -9380.0, 90.0, -15.0),
    (5000.0, -10000.0, 90.0, 0.0),
    # brake run west along y -10000
    (3800.0, -10000.0, 90.0, 0.0),
    (2600.0, -10000.0, 90.0, 0.0),
    # final 90 right (centre -2000, -8000) into the station
    (-2000.0, -10000.0, 90.0, 0.0),
    (-2630.0, -9380.0, 100.0, -12.0),
    (-3380.0, -8820.0, 110.0, -18.0),
    (-4000.0, -8000.0, 60.0, 0.0),
]

L = []
CNT = {}
MAT = {}
TEXTS = []
LIGHTS = []
CLEAR = None
B = None
OX = OY = OZ = 0.0
PLOT = (0.0, 0.0, 0.0, 0.0)
STATION_Y0, STATION_Y1 = -8800.0, -6300.0


def log(msg):
    L.append(str(msg))
    print("[tplx] " + str(msg))


def bump(key, n=1):
    CNT[key] = CNT.get(key, 0) + n


def xf(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(float(sx), float(sy), float(sz)))


# ------------------------------------------------------------------ instancing
_sds = [None]


def ism_actor(label, sm, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh + material (an InstancedStaticMeshComponent)."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    if sm is None:
        raise RuntimeError("mesh for %s did not load" % label)
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(label if label.startswith(P) else P + label)
    a.set_folder_path(FOLDER)
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(
        parent_handle=root, new_class=unreal.InstancedStaticMeshComponent, blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(
        so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for m_ in comp.get_materials():
        if m_ is not None:
            mel.set_base_material_usage(m_.get_base_material(),
                                        unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


class Batch:
    """Queues instances by part key (one mesh + one material per key) and flushes to ISM actors."""

    def __init__(self):
        self.q = {}

    def add(self, key, mesh, mat, t, shadow=True):
        if t is None:
            bump("degenerate_skipped")
            return
        e = self.q.setdefault(key, [mesh, mat, [], shadow])
        e[2].append(t)

    def flush(self):
        actors = instances = 0
        for key in sorted(self.q):
            mesh, mat, ts, shadow = self.q[key]
            if not ts:
                continue
            ism_actor(P + key, mesh, mat, ts, shadow)
            actors += 1
            instances += len(ts)
            log("actor %s%s: %d instances" % (P, key, len(ts)))
        self.q = {}
        return actors, instances


# ------------------------------------------------------------------ materials
_pos = [0]


def _node(mat, cls):
    _pos[0] += 1
    return mel.create_material_expression(mat, cls, -1200 + (_pos[0] % 10) * 140, (_pos[0] // 10) * 120)


def _const3(mat, rgb):
    e = _node(mat, unreal.MaterialExpressionConstant3Vector)
    e.set_editor_property("constant", unreal.LinearColor(float(rgb[0]), float(rgb[1]), float(rgb[2]), 1.0))
    return e


def _const(mat, value):
    e = _node(mat, unreal.MaterialExpressionConstant)
    e.set_editor_property("r", float(value))
    return e


def make_mat(name, rgb, rough=0.8, metal=0.0, emit=0.0):
    """A flat material in this job's folder, loaded if it exists (the beach_bayfront recipe)."""
    path = "%s/%s" % (GAME, name)
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, GAME, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError("could not create material %s" % path)
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as ex:  # noqa: BLE001
        log("material %s: used_with_instanced_static_meshes not set (%s)" % (name, ex))
    mel.connect_material_property(_const3(m, rgb), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(_const(m, rough), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(_const(m, metal), "", MP.MP_METALLIC)
    if emit:
        mel.connect_material_property(_const3(m, (rgb[0] * emit, rgb[1] * emit, rgb[2] * emit)), "",
                                      MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def build_materials():
    for key, path in REUSED.items():
        MAT[key] = unreal.load_asset(path)
        bump("materials_reused")
    MAT["rail"] = make_mat("M_Tplx_Rail", (0.80, 0.81, 0.83), rough=0.30, metal=0.65)
    MAT["spine"] = make_mat("M_Tplx_Spine", (0.52, 0.06, 0.05), rough=0.50, metal=0.25)
    MAT["supp"] = make_mat("M_Tplx_Support", (0.86, 0.87, 0.88), rough=0.55, metal=0.30)
    MAT["train"] = make_mat("M_Tplx_Train", (0.64, 0.10, 0.05), rough=0.40, metal=0.10)
    MAT["train_dark"] = make_mat("M_Tplx_TrainDark", (0.05, 0.05, 0.06), rough=0.70, metal=0.20)
    MAT["glow"] = make_mat("M_Tplx_GlowCyan", (0.05, 0.65, 0.80), rough=0.50, emit=2.0)
    MAT["glow_amber"] = make_mat("M_Tplx_GlowAmber", (1.00, 0.55, 0.12), rough=0.50, emit=1.6)
    MAT["platform"] = make_mat("M_Tplx_Platform", (0.40, 0.41, 0.42), rough=0.90)
    MAT["paving"] = make_mat("M_Tplx_Paving", (0.56, 0.56, 0.54), rough=0.95)
    bump("materials_made", 9)
    log("materials: %d reused from main, 9 made in %s" % (CNT.get("materials_reused", 0), GAME))


# ------------------------------------------------------------------ site
def read_site():
    """(x0, x1, y0, y1), z, source: this plot's rectangle from job 1162's site plan."""
    try:
        with open(SITE_JSON, "r", encoding="utf-8") as fh:
            d = json.load(fh)
        tp = d["sites"]["theme_park"]
        pl = tp["plots"]["launch"]
        return ((float(pl["x0"]), float(pl["x1"]), float(pl["y0"]), float(pl["y1"])),
                float(tp["z"]), "attractions_sites.json theme_park.plots.launch")
    except Exception as ex:  # noqa: BLE001
        x0, x1, y0, y1 = FALLBACK_THEME
        w = (x1 - x0) / 4.0
        ym = (y0 + y1) / 2.0
        log("site json not readable (%s): using the first theme_park candidate of "
            "sys_attraction_sites.py and its launch plot (x0+3w..x0+4w, y0..ym)" % ex)
        return (x0 + 3 * w, x0 + 4 * w, y0, ym), WATER_Z, "fallback (sys_attraction_sites.THEME_CANDS[0])"


# ------------------------------------------------------------------ transforms
def cyl_t(a, b, r):
    """Transform of an engine cylinder from a to b, radius r (the proven seg recipe)."""
    dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    if ln < 0.5 or r < 0.3:
        return None
    pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
    yaw = math.degrees(math.atan2(dy, dx))
    return xf((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0, (a[2] + b[2]) / 2.0,
              yaw=yaw, pitch=pitch, sx=r / 50.0, sy=r / 50.0, sz=ln / 100.0)


def box_t(p, axis, length, w, h):
    """Transform of a cube centred at p, its local x along axis, sized length x w x h."""
    ln = math.sqrt(axis[0] ** 2 + axis[1] ** 2 + axis[2] ** 2) or 1.0
    ax = (axis[0] / ln, axis[1] / ln, axis[2] / ln)
    pitch = math.degrees(math.asin(max(-1.0, min(1.0, ax[2]))))
    yaw = math.degrees(math.atan2(ax[1], ax[0]))
    return xf(p[0], p[1], p[2], yaw=yaw, pitch=pitch, sx=length / 100.0, sy=w / 100.0, sz=h / 100.0)


def _box(key, mat, x0, x1, y0, y1, z0, z1, shadow=True):
    """A world-space box from ranges."""
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    z0, z1 = sorted((z0, z1))
    if min(x1 - x0, y1 - y0, z1 - z0) < 0.5:
        bump("degenerate_skipped")
        return
    B.add(key, CUBE, MAT[mat], xf((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0,
                                 sx=(x1 - x0) / 100.0, sy=(y1 - y0) / 100.0, sz=(z1 - z0) / 100.0), shadow)


def lbox(key, mat, x0, x1, y0, y1, z0, z1, shadow=True):
    """A box from plot-local ranges."""
    _box(key, mat, OX + x0, OX + x1, OY + y0, OY + y1, OZ + z0, OZ + z1, shadow)


def lcyl(key, mat, x, y, z0, z1, r):
    """A vertical cylinder from plot-local (x, y), z0..z1, radius r."""
    if z1 - z0 < 0.5 or r < 0.5:
        bump("degenerate_skipped")
        return
    B.add(key, CYL, MAT[mat], xf(OX + x, OY + y, OZ + (z0 + z1) / 2.0,
                                 sx=r / 50.0, sy=r / 50.0, sz=(z1 - z0) / 100.0))


def lsphere(key, mat, x, y, z, r, shadow=False):
    B.add(key, SPHERE, MAT[mat], xf(OX + x, OY + y, OZ + z, sx=2 * r / 100.0,
                                   sy=2 * r / 100.0, sz=2 * r / 100.0), shadow)


# ------------------------------------------------------------------ clearance
def clear_box(x0, x1, y0, y1, z0, z1, what):
    return CLEAR.is_clear(x0, x1, y0, y1, z0, z1, what=what)


def claim_box(x0, x1, y0, y1, z0, z1):
    if not CLEAR.claim(x0, x1, y0, y1, z0, z1):
        log("claim failed (vegetation could not be removed)")


# ------------------------------------------------------------------ track spline
def _d3(a, b):
    return math.sqrt((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2)


def _lerp4(a, b, u):
    return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u,
            a[2] + (b[2] - a[2]) * u, a[3] + (b[3] - a[3]) * u)


def _cr_span(p0, p1, p2, p3, t0, t1, t2, t3, t):
    a1 = _lerp4(p0, p1, (t - t0) / (t1 - t0))
    a2 = _lerp4(p1, p2, (t - t1) / (t2 - t1))
    a3 = _lerp4(p2, p3, (t - t2) / (t3 - t2))
    b1 = _lerp4(a1, a2, (t - t0) / (t2 - t0))
    b2 = _lerp4(a2, a3, (t - t1) / (t3 - t1))
    return _lerp4(b1, b2, (t - t1) / (t2 - t1))


def cr_closed(pts, per_span=20):
    """Centripetal Catmull-Rom through a closed list of (x, y, z, roll) points."""
    out = []
    n = len(pts)
    for i in range(n):
        p0, p1, p2, p3 = pts[(i - 1) % n], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        t0 = 0.0
        t1 = t0 + max(_d3(p0, p1), 1e-3) ** 0.5
        t2 = t1 + max(_d3(p1, p2), 1e-3) ** 0.5
        t3 = t2 + max(_d3(p2, p3), 1e-3) ** 0.5
        for k in range(per_span):
            out.append(_cr_span(p0, p1, p2, p3, t0, t1, t2, t3, t1 + (t2 - t1) * k / per_span))
    return out


def resample(pts, step):
    """Evenly spaced points along a closed polyline, at about `step` cm of arc length."""
    n = len(pts)
    segs = [_d3(pts[i], pts[(i + 1) % n]) for i in range(n)]
    total = sum(segs)
    out = []
    target = 0.0
    acc = 0.0
    i = 0
    while target < total and i < n:
        d = segs[i]
        if acc + d >= target:
            u = (target - acc) / d if d > 1e-6 else 0.0
            out.append(_lerp4(pts[i], pts[(i + 1) % n], u))
            target += step
        else:
            acc += d
            i += 1
    return out, total


def frame_at(pts, i):
    """(tangent, right, up) at point i, right/up rolled by the point's bank."""
    n = len(pts)
    p = pts[i]
    a = pts[(i - 1) % n]
    b = pts[(i + 1) % n]
    tx, ty, tz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    ln = math.sqrt(tx * tx + ty * ty + tz * tz) or 1.0
    t = (tx / ln, ty / ln, tz / ln)
    rx, ry = t[1], -t[0]
    rl = math.hypot(rx, ry)
    if rl < 1e-4:
        rx, ry = 1.0, 0.0
    else:
        rx, ry = rx / rl, ry / rl
    rz = 0.0
    ux = ry * t[2] - rz * t[1]
    uy = rz * t[0] - rx * t[2]
    uz = rx * t[1] - ry * t[0]
    ul = math.sqrt(ux * ux + uy * uy + uz * uz) or 1.0
    ux, uy, uz = ux / ul, uy / ul, uz / ul
    roll = math.radians(p[3])
    c, s = math.cos(roll), math.sin(roll)
    right = (rx * c + ux * s, ry * c + uy * s, rz * c + uz * s)
    up = (ux * c - rx * s, uy * c - ry * s, uz * c - rz * s)
    return t, right, up


def nearest(pts, target):
    best_i, best_d = 0, None
    for i, p in enumerate(pts):
        d = (p[0] - target[0]) ** 2 + (p[1] - target[1]) ** 2 + (p[2] - target[2]) ** 2
        if best_d is None or d < best_d:
            best_i, best_d = i, d
    return best_i


# ------------------------------------------------------------------ the coaster
def build_track(pts):
    n = len(pts)
    for i in range(n):
        a = pts[i]
        b = pts[(i + 1) % n]
        _ta, ra, ua = frame_at(pts, i)
        _tb, rb, ub = frame_at(pts, (i + 1) % n)
        aw = (OX + a[0], OY + a[1], OZ + a[2])
        bw = (OX + b[0], OY + b[1], OZ + b[2])
        sa = (aw[0] - ua[0] * SPINE_DROP, aw[1] - ua[1] * SPINE_DROP, aw[2] - ua[2] * SPINE_DROP)
        sb = (bw[0] - ub[0] * SPINE_DROP, bw[1] - ub[1] * SPINE_DROP, bw[2] - ub[2] * SPINE_DROP)
        B.add("track_spine", CYL, MAT["spine"], cyl_t(sa, sb, 20.0))
        for sg in (-1.0, 1.0):
            r0 = (aw[0] + ra[0] * RAIL_HALF * sg, aw[1] + ra[1] * RAIL_HALF * sg,
                  aw[2] + ra[2] * RAIL_HALF * sg)
            r1 = (bw[0] + rb[0] * RAIL_HALF * sg, bw[1] + rb[1] * RAIL_HALF * sg,
                  bw[2] + rb[2] * RAIL_HALF * sg)
            B.add("track_rail", CYL, MAT["rail"], cyl_t(r0, r1, 11.0))
        tp = (bw[0] - ub[0] * 10.0, bw[1] - ub[1] * 10.0, bw[2] - ub[2] * 10.0)
        B.add("track_tie", CUBE, MAT["darkmetal"], box_t(tp, rb, 2.0 * RAIL_HALF + 70.0, 14.0, 16.0))
    log("track: %d segments (%d m): spine, 2 rails and 1 tie each" % (n, len(pts) * STEP / 100.0))


def horiz(v):
    l = math.hypot(v[0], v[1])
    if l < 1e-4:
        return (1.0, 0.0)
    return (v[0] / l, v[1] / l)


TALL = 3000.0  # above this the track is carried by full lattice towers, not columns


def tall_runs(pts):
    """Index runs [i0, i1] where the track is at or above TALL (a tower element each)."""
    runs = []
    cur = None
    for i, p in enumerate(pts):
        if p[2] >= TALL:
            if cur is None:
                cur = [i, i]
            else:
                cur[1] = i
        elif cur is not None:
            runs.append(cur)
            cur = None
    if cur is not None:
        runs.append(cur)
    return runs


def build_supports(pts):
    n = len(pts)
    towers = 0
    for (i0, i1) in tall_runs(pts):
        seg = list(range(i0, i1 + 1))
        if len(seg) < 3:
            continue
        hmax = max(pts[k][2] for k in seg)
        picks = []
        for k in sorted(seg, key=lambda j: -pts[j][2]):
            if all(math.hypot(pts[k][0] - pts[j][0], pts[k][1] - pts[j][1]) >= 2000.0 for j in picks):
                picks.append(k)
            if len(picks) == 3:
                break
        for k in picks:
            _t, right, _up = frame_at(pts, k)
            sx, sy = horiz(right)
            tx, ty = horiz(_t)
            lattice_support(OX + pts[k][0], OY + pts[k][1], hmax, sx, sy, tx, ty)
            towers += 1
    lows = 0
    for i in range(0, n, 5):
        if pts[i][2] >= TALL or pts[i][2] < 250.0:
            continue
        _t, right, _up = frame_at(pts, i)
        sx, sy = horiz(right)
        low_support(OX + pts[i][0], OY + pts[i][1], OZ + pts[i][2], sx, sy)
        lows += 1
    log("supports: %d lattice towers on the tall elements, %d low column sets" % (towers, lows))


def low_support(wx, wy, wz, sx, sy):
    feet = []
    for sg in (-1.0, 1.0):
        fx, fy = wx + sx * 170.0 * sg, wy + sy * 170.0 * sg
        _box("supp_foot", "concrete", fx - 55, fx + 55, fy - 55, fy + 55, OZ, OZ + 22.0)
        feet.append((fx, fy))
        B.add("supp_col", CYL, MAT["supp"], cyl_t((fx, fy, OZ + 22.0), (fx, fy, wz - 70.0), 12.0))
    zm = (OZ + 22.0 + wz - 70.0) / 2.0
    B.add("supp_brace", CYL, MAT["steel"],
          cyl_t((feet[0][0], feet[0][1], zm), (feet[1][0], feet[1][1], zm), 5.0))
    bump("supp_low")


def lattice_support(wx, wy, h, sx, sy, tx, ty):
    """A tapered lattice tower at (wx, wy), from the slab up to h cm, carrying the track."""
    levels = max(2, int(h / 1600.0))
    base_half = min(650.0, 160.0 + h * 0.04)
    top_half = 150.0
    corners = []
    for j in range(levels + 1):
        u = j / float(levels)
        z = OZ + (h - 120.0) * u
        hh = base_half + (top_half - base_half) * u
        cs = []
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            cs.append((wx + sx * hh * a + tx * hh * b, wy + sy * hh * a + ty * hh * b, z))
        corners.append(cs)
    for j in range(levels):
        c0, c1 = corners[j], corners[j + 1]
        for k in range(4):
            B.add("supp_leg", CYL, MAT["supp"], cyl_t(c0[k], c1[k], 14.0))
            B.add("supp_ring", CYL, MAT["steel"], cyl_t(c1[k], c1[(k + 1) % 4], 6.0))
            if j % 2 == 0:
                B.add("supp_x", CYL, MAT["steel"], cyl_t(c0[k], c1[(k + 1) % 4], 4.0))
                B.add("supp_x", CYL, MAT["steel"], cyl_t(c0[(k + 1) % 4], c1[k], 4.0))
    for k in range(4):
        x, y, _z = corners[0][k]
        _box("supp_foot", "concrete", x - 70, x + 70, y - 70, y + 70, OZ, OZ + 26.0)
    bump("supp_towers")


def build_station():
    y0, y1 = STATION_Y0, STATION_Y1
    # Platform west of the track, its edge 40 cm off the car side.
    lbox("station_platform", "platform", -5100.0, -4150.0, y0, y1, 0.0, 130.0)
    lbox("station_edge", "glow_amber", -4210.0, -4150.0, y0, y1, 130.0, 132.0, shadow=False)
    # Canopy over the platform.
    for yy in (y0 + 300.0, (y0 + y1) / 2.0, y1 - 300.0):
        lcyl("station_post", "steel", -4300.0, yy, 130.0, 335.0, 8.0)
        lcyl("station_post", "steel", -4950.0, yy, 130.0, 335.0, 8.0)
    lbox("station_roof", "white", -5150.0, -4100.0, y0, y1, 335.0, 350.0)
    lbox("station_roof_trim", "paint_red", -5155.0, -4095.0, y0 - 5.0, y1 + 5.0, 350.0, 362.0)
    # Roof sign facing the queue (west).
    lbox("station_sign", "black", -5180.0, -5160.0, -8150.0, -6950.0, 250.0, 350.0)
    add_text("station_sign", RIDE_NAME, OX - 5186.0, OY - 7550.0, OZ + 300.0, 180.0, 46.0)
    # Station house at the south end: operator booth with a window to the platform.
    lbox("booth_body", "white", -5100.0, -4150.0, y0 - 500.0, y0 - 20.0, 0.0, 300.0)
    lbox("booth_roof", "paint_red", -5150.0, -4100.0, y0 - 550.0, y0 + 30.0, 300.0, 320.0)
    lbox("booth_glass", "glass", -4700.0, -4550.0, y0 - 28.0, y0 - 18.0, 120.0, 270.0, shadow=False)
    lbox("booth_door", "darkmetal", -5050.0, -4900.0, y0 - 12.0, y0 - 2.0, 0.0, 230.0)
    # Switchback queue west of the platform, under its own canopy.
    qx0, qx1 = -7300.0, -5300.0
    for row_x in (-7250.0, -6650.0, -6050.0, -5450.0):
        for yy in (y0 + 100.0, y0 + 1100.0, (y0 + y1) / 2.0, y1 - 1100.0, y1 - 100.0):
            lcyl("queue_post", "steel", row_x, yy, 0.0, 115.0, 6.0)
        lbox("queue_rail", "steel", row_x - 4.0, row_x + 4.0, y0 + 100.0, y1 - 100.0, 100.0, 112.0)
    for yy in (y0 + 100.0, y1 - 100.0):
        lbox("queue_rail", "steel", qx0, qx1, yy - 4.0, yy + 4.0, 100.0, 112.0)
    for xx in (qx0, qx1):
        lcyl("queue_post", "steel", xx, y0 + 100.0, 0.0, 115.0, 6.0)
        lcyl("queue_post", "steel", xx, y1 - 100.0, 0.0, 115.0, 6.0)
    for xx in (qx0 + 200.0, (qx0 + qx1) / 2.0, qx1 - 200.0):
        lcyl("queue_canopy_post", "steel", xx, y0 + 100.0, 0.0, 285.0, 7.0)
        lcyl("queue_canopy_post", "steel", xx, y1 - 100.0, 0.0, 285.0, 7.0)
    lbox("queue_canopy", "white", qx0 - 100.0, qx1 + 100.0, y0, y1, 285.0, 298.0)
    lbox("queue_canopy_trim", "paint_red", qx0 - 110.0, qx1 + 110.0, y0 - 10.0, y1 + 10.0, 298.0, 308.0)
    # Queue entry arch at the south.
    for xx in (-7150.0, -5450.0):
        lcyl("queue_arch_post", "white", xx, y0 - 700.0, 0.0, 320.0, 10.0)
    lbox("queue_arch_beam", "paint_red", -7200.0, -5400.0, y0 - 730.0, y0 - 670.0, 320.0, 380.0)
    add_text("queue_sign", "QUEUE", OX - 6300.0, OY + y0 - 740.0, OZ + 345.0, 270.0, 44.0)
    log("station: platform, canopy, roof sign, operator booth, switchback queue with canopy "
        "and entry arch")


def add_text(label, text, x, y, z, yaw, size):
    TEXTS.append(("%02d_%s" % (len(TEXTS), label), text, x, y, z, yaw, size))
    bump("signs")


def add_light(label, x, y, z, cd, radius, color=(255, 205, 150)):
    LIGHTS.append((label, x, y, z, cd, radius, color))
    bump("lights")


def build_launch():
    # Magnetic launch fins down the launch straight, between the rails.
    k = 0
    yy = -5500.0
    while yy <= 2400.0:
        lbox("launch_fin", "glow", -4030.0, -3970.0, yy - 50.0, yy + 50.0, 22.0, 50.0, shadow=False)
        yy += 150.0
        k += 1
    # Launch arch over the track at the launch start, name on both sides.
    for xx in (-4600.0, -3400.0):
        lcyl("launch_arch_post", "white", xx, -5500.0, 0.0, 760.0, 12.0)
    lbox("launch_arch_beam", "paint_red", -4650.0, -3350.0, -5530.0, -5470.0, 760.0, 880.0)
    lbox("launch_arch_panel", "black", -4300.0, -3700.0, -5545.0, -5525.0, 700.0, 880.0)
    add_text("launch_arch_s", RIDE_NAME, OX - 4000.0, OY - 5551.0, OZ + 790.0, 90.0, 52.0)
    add_text("launch_arch_n", RIDE_NAME, OX - 4000.0, OY - 5519.0, OZ + 790.0, 270.0, 52.0)
    # Speed marker boards along the launch, facing the track (east).
    for yy, txt in ((-3000.0, "100"), (0.0, "160"), (2400.0, "200")):
        lbox("launch_board", "black", -4700.0, -4680.0, yy - 120.0, yy + 120.0, 100.0, 320.0)
        add_text("launch_board", txt, OX - 4674.0, OY + yy, OZ + 190.0, 0.0, 60.0)
    log("launch: %d magnetic fins, arch with %s, speed boards 100/160/200" % (k, RIDE_NAME))


def build_brakes():
    k = 0
    xx = 2100.0
    while xx <= 4900.0:
        lbox("brake_fin", "glow_amber", xx - 50.0, xx + 50.0, -10030.0, -9970.0, 50.0, 78.0, shadow=False)
        xx += 150.0
        k += 1
    log("brakes: %d fin pairs on the brake run" % k)


def build_train():
    for c in range(4):
        cy = -8400.0 + c * 620.0
        lbox("car_chassis", "darkmetal", -4100.0, -3900.0, cy - 270.0, cy + 270.0, 40.0, 80.0)
        lbox("car_body", "train", -4090.0, -3910.0, cy - 265.0, cy + 265.0, 80.0, 140.0)
        lbox("car_skirt", "train_dark", -4105.0, -3895.0, cy - 265.0, cy + 265.0, 30.0, 45.0)
        if c == 0:
            lbox("car_nose", "train", -4080.0, -3920.0, cy + 260.0, cy + 340.0, 80.0, 125.0)
            lbox("car_nose_lip", "train_dark", -4085.0, -3915.0, cy + 335.0, cy + 350.0, 80.0, 100.0)
        for row in (-140.0, 40.0):
            for side in (-70.0, 70.0):
                lbox("car_seat", "black", -4055.0 + side, -3945.0 + side, cy + row - 32.0,
                     cy + row + 32.0, 140.0, 158.0)
                lbox("car_seatback", "train_dark", -4055.0 + side, -3945.0 + side, cy + row - 44.0,
                     cy + row - 26.0, 158.0, 235.0)
                lbox("car_lapbar", "steel", -4065.0 + side, -3935.0 + side, cy + row - 8.0,
                     cy + row + 8.0, 168.0, 176.0)
        for wy in (cy - 190.0, cy + 190.0):
            for wx in (-4035.0, -3965.0):
                B.add("car_wheel", CYL, MAT["darkmetal"],
                      xf(OX + wx, OY + wy, OZ + 32.0, yaw=0.0, pitch=90.0, sx=0.34, sy=0.30, sz=0.34))
    log("train: 4 cars on the station straight (front car with a nose)")


def build_plaza():
    # Palms and shrubs in round planters.
    for (px_, py_) in ((-6900.0, -12300.0), (-6100.0, -13400.0), (-7000.0, -13800.0),
                       (-5700.0, -12000.0), (-5400.0, -14000.0)):
        lcyl("planter_rim", "black", px_, py_, 0.0, 55.0, 120.0)
        lcyl("planter_soil", "soil", px_, py_, 50.0, 56.0, 108.0)
        B.add("palm", PALM, None, xf(OX + px_, OY + py_, OZ + 56.0, yaw=(px_ + py_) % 360.0,
                                    sx=0.95, sy=0.95, sz=0.95))
        B.add("shrub", SHRUB, None, xf(OX + px_ + 70.0, OY + py_ + 60.0, OZ + 52.0, yaw=45.0,
                                      sx=0.7, sy=0.7, sz=0.7))
    # Benches facing north (+y), two bar legs each.
    for (bx, by) in ((-6900.0, -11400.0), (-6200.0, -11400.0), (-5500.0, -11400.0),
                     (-6600.0, -12800.0)):
        for xx in (bx - 70.0, bx + 70.0):
            B.add("bench_leg", CUBE, MAT["benchmetal"],
                  xf(OX + xx, OY + by, OZ + 20.0, sx=0.10, sy=0.40, sz=0.40))
        B.add("bench_seat", BENCH_SEAT, MAT["benchslat"], xf(OX + bx, OY + by, OZ + 42.0, yaw=90.0))
        B.add("bench_back", BENCH_BACK, MAT["benchslat"], xf(OX + bx, OY + by - 9.0, OZ + 50.0, yaw=90.0))
    # Lamp posts with warm globe tops.
    for (lx_, ly_) in ((-7200.0, -10400.0), (-5600.0, -11000.0), (-7100.0, -14300.0),
                       (-5200.0, -13300.0), (-4600.0, -9600.0)):
        lcyl("lamp_pole", "black", lx_, ly_, 0.0, 320.0, 6.0)
        lsphere("lamp_globe", "glowwarm", lx_, ly_, 335.0, 22.0)
    # Bins.
    for (bx, by) in ((-6500.0, -11000.0), (-5800.0, -13300.0)):
        lbox("bin", "darkmetal", bx - 30.0, bx + 30.0, by - 30.0, by + 30.0, 0.0, 95.0)
    # Plaza sign at the plot entrance (south-west corner).
    lbox("plaza_sign_back", "black", -7100.0, -7080.0, -14300.0, -13500.0, 150.0, 260.0)
    for xx in (-7090.0, -7040.0):
        lcyl("plaza_sign_post", "steel", xx, -14000.0, 0.0, 260.0, 5.0)
    add_text("plaza_sign", RIDE_NAME, OX - 7074.0, OY - 13900.0, OZ + 205.0, 0.0, 40.0)
    log("plaza: 5 palm planters, 4 benches, 5 lamp posts, 2 bins, sign")


# ------------------------------------------------------------------ ride contract
def ride_actor(label, x, y, z, yaw, tags, pitch=0.0, roll=0.0):
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(float(x), float(y), float(z)),
                                   unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)))
    a.set_actor_label(label)
    a.set_folder_path(FOLDER + "/Ride")
    a.set_editor_property("tags", [unreal.Name(t) for t in tags])
    bump("ride marks")


def ride_contract(pts):
    n = len(pts)
    i_launch = nearest(pts, (-4000.0, -6500.0, 60.0))
    i_brake = nearest(pts, (5000.0, -10000.0, 90.0))
    ride_actor(P + "station_main", OX - 4600.0, OY - 7550.0, OZ + 60.0, 0.0,
               ["WurkRideStation", "type:track", "ride:" + RIDE])
    for c in range(4):
        cy = -8400.0 + c * 620.0
        ride_actor("%scar_%d" % (P, c + 1), OX - 4000.0, OY + cy, OZ + 60.0, 0.0,
                   ["WurkRideCar", "car:%d" % (c + 1), "seat:110", "ride:" + RIDE])
    for i, p in enumerate(pts):
        t, _r, _u = frame_at(pts, i)
        yaw = math.degrees(math.atan2(t[1], t[0]))
        pitch = math.degrees(math.asin(max(-1.0, min(1.0, t[2]))))
        tags = ["WurkRidePoint", "i:%d" % i, "ride:" + RIDE]
        if i == i_launch:
            tags.append("launch:%d" % LAUNCH_KMH)
        if i == i_brake:
            tags.append("brake")
        ride_actor("%strk_%s_%04d" % (P, RIDE, i), OX + p[0], OY + p[1], OZ + p[2], yaw, tags,
                   pitch=pitch, roll=p[3])
    log("ride %s: 1 station (type:track), 4 cars, %d route points (launch:%d at i %d, brake at i %d), "
        "every 3.5 m" % (RIDE, n, LAUNCH_KMH, i_launch, i_brake))


# ------------------------------------------------------------------ spawn texts and lights
def spawn_texts():
    text_mat = None
    if unreal.EditorAssetLibrary.does_asset_exist(TEXT_MAT):
        text_mat = unreal.load_asset(TEXT_MAT)
    else:
        log("text material %s missing: signs use the default text material" % TEXT_MAT)
    n = 0
    for (label, text, x, y, z, yaw, size) in TEXTS:
        try:
            a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(float(x), float(y), float(z)),
                                           unreal.Rotator(roll=0.0, pitch=0.0, yaw=float(yaw)))
            a.set_actor_label(P + label)
            a.set_folder_path(FOLDER + "/Signs")
            c = a.text_render
            try:
                c.set_editor_property("text", text)
            except Exception:  # noqa: BLE001
                c.set_text(text)
            c.set_editor_property("world_size", float(size))
            c.set_editor_property("text_render_color", unreal.Color(r=255, g=238, b=210, a=255))
            try:
                c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
                c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
            except Exception as ex:  # noqa: BLE001
                log("text %s: alignment not set (%s)" % (label, ex))
            if text_mat is not None:
                c.set_editor_property("text_material", text_mat)
            try:
                c.set_editor_property("cast_shadow", False)
            except Exception:  # noqa: BLE001
                pass
            n += 1
        except Exception as ex:  # noqa: BLE001
            log("text %s not made: %s" % (label, ex))
    log("texts: %d invented-name signs" % n)


def spawn_lights():
    n = 0
    for (label, x, y, z, cd, radius, color) in LIGHTS:
        try:
            lamp = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(float(x), float(y), float(z)))
            lamp.set_actor_label(P + "light_" + label)
            lamp.set_folder_path(FOLDER + "/Lights")
            c = lamp.point_light_component
            try:
                c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
            except Exception:  # noqa: BLE001
                pass
            c.set_editor_property("intensity", float(cd))
            c.set_editor_property("attenuation_radius", float(radius))
            c.set_editor_property("light_color",
                                  unreal.Color(r=int(color[0]), g=int(color[1]), b=int(color[2]), a=255))
            c.set_editor_property("cast_shadows", False)
            n += 1
        except Exception as ex:  # noqa: BLE001
            log("light %s failed: %s" % (label, ex))
    log("lights: %d warm point lights (no shadows)" % n)


# ------------------------------------------------------------------ run
def build_ground():
    """The plot's own ground slab. Returns its rect; the caller claims it after the envelope checks."""
    px0, px1, py0, py1 = PLOT
    x0, x1, y0, y1 = px0 + 100.0, px1 - 100.0, py0 + 100.0, py1 - 100.0
    if not clear_box(x0, x1, y0, y1, OZ - 350.0, OZ, "plot ground slab"):
        raise RuntimeError("the plot ground slab is not clear (see the skip line above)")
    _box("ground", "paving", x0, x1, y0, y1, OZ - 300.0, OZ)
    # A lighter walk strip along the west (plaza and queue) side.
    lbox("ground_walk", "platform", -7400.0, -5000.0, -14600.0, -9000.0, 0.0, 3.0, shadow=False)
    log("ground: slab %.0f x %.0f m, top z %.0f (the site datum)" %
        ((x1 - x0) / 100.0, (y1 - y0) / 100.0, OZ))
    return (x0, x1, y0, y1)


def run():
    global OX, OY, OZ, CLEAR, B, PLOT
    log("tp_launch_coaster: start (prefix %s, folder %s)" % (P, FOLDER))

    # Verify every reused asset exists before touching the level (RULES.md checklist 8).
    missing = []
    for key, path in REUSED.items():
        if not unreal.EditorAssetLibrary.does_asset_exist(path):
            missing.append("%s: %s" % (key, path))
    for path, what in ((CUBE, "cube"), (CYL, "cylinder"), (SPHERE, "sphere"), (PALM, "palm mesh"),
                       (SHRUB, "shrub mesh"), (BENCH_SEAT, "bench seat mesh"),
                       (BENCH_BACK, "bench back mesh")):
        if not unreal.EditorAssetLibrary.does_asset_exist(path):
            missing.append("%s: %s" % (what, path))
    if missing:
        raise RuntimeError("missing assets on main (RULES.md checklist 8): " + ", ".join(missing))

    # Idempotent cleanup: only this job's own prefix is ever destroyed.
    prior = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in prior:
        eas.destroy_actor(a)
    log("destroyed %d old %s* actors (only %s* actors are ever destroyed; nothing hidden, "
        "nothing moved, no file touched)" % (len(prior), P, P))

    build_materials()

    PLOT, OZ, src = read_site()
    OX = (PLOT[0] + PLOT[1]) / 2.0
    OY = (PLOT[2] + PLOT[3]) / 2.0
    log("plot from %s: x %.0f..%.0f, y %.0f..%.0f, z %.0f (centre %.0f, %.0f, %.0f x %.0f m)" %
        (src, PLOT[0], PLOT[1], PLOT[2], PLOT[3], OZ, OX, OY,
         (PLOT[1] - PLOT[0]) / 100.0, (PLOT[3] - PLOT[2]) / 100.0))
    if PLOT[1] - PLOT[0] < 14000.0 or PLOT[3] - PLOT[2] < 28000.0:
        log("WARN: the plot is smaller than the 150 x 300 m design; the clearance checks "
            "decide what fits")

    CLEAR = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    B = Batch()

    slab = build_ground()

    # Check the ride envelope and the plaza as groups before anything is claimed.
    ride_env = (OX - 7400.0, OX + 7400.0, OY - 11000.0, OY + 14000.0, OZ, OZ + 16500.0)
    plaza_env = (OX - 7400.0, OX - 5000.0, OY - 14600.0, OY - 9200.0, OZ, OZ + 400.0)
    ok_ride = clear_box(ride_env[0], ride_env[1], ride_env[2], ride_env[3], ride_env[4], ride_env[5],
                        "the coaster envelope")
    ok_plaza = clear_box(plaza_env[0], plaza_env[1], plaza_env[2], plaza_env[3], plaza_env[4],
                         plaza_env[5], "the plaza")
    claim_box(slab[0], slab[1], slab[2], slab[3], OZ - 200.0, OZ)

    pts = []
    total = 0.0
    if ok_ride:
        claim_box(ride_env[0], ride_env[1], ride_env[2], ride_env[3], ride_env[4], ride_env[5])
        dense = cr_closed(CTRL, 20)
        pts, total = resample(dense, STEP)
        # The spline overshoots below a control point at the foot of a climb; clamp it at the
        # track floor so the structure never dips into the slab (a flat bottom, as real ones have).
        pts = [(p[0], p[1], max(p[2], TRACK_FLOOR), p[3]) for p in pts]
        log("track centreline: %d control points, %d samples, %.0f m long, %d ride points" %
            (len(CTRL), len(dense), total / 100.0, len(pts)))
        build_track(pts)
        build_supports(pts)
        build_station()
        build_launch()
        build_brakes()
        build_train()
        add_light("station", OX - 4600.0, OY - 7550.0, OZ + 320.0, 70.0, 1400.0)
        add_light("queue", OX - 6300.0, OY - 7500.0, OZ + 280.0, 45.0, 1200.0)
        add_light("launch_arch", OX - 4000.0, OY - 5500.0, OZ + 820.0, 60.0, 1300.0)
        add_light("tophat_base", OX - 2500.0, OY + 4400.0, OZ + 400.0, 55.0, 1500.0)
        add_light("spike_base", OX + 500.0, OY - 1300.0, OZ + 400.0, 55.0, 1500.0)
    else:
        log("ERROR: the coaster envelope is not clear: the coaster is not built this run")

    if ok_plaza:
        claim_box(plaza_env[0], plaza_env[1], plaza_env[2], plaza_env[3], plaza_env[4],
                  plaza_env[5])
        build_plaza()
    else:
        log("ERROR: the plaza is not clear: the plaza dressing is not built this run")

    actors, instances = B.flush()
    bump("ism_actors", actors)
    bump("instances", instances)
    if ok_ride and pts:
        ride_contract(pts)
    spawn_texts()
    spawn_lights()

    log("tp_launch_coaster: done: %d ISM actors, %d instances, %d ride marks, %d signs, %d lights, "
        "%d is_clear refusals" % (actors, instances, CNT.get("ride marks", 0), len(TEXTS),
                                 len(LIGHTS), CLEAR.skipped))
    log("counts: %s" % dict(sorted(CNT.items())))
    log("nothing hidden, nothing moved, nothing removed except %s* from a previous run; nothing saved" % P)
    return ok_ride


try:
    run()
except Exception:  # noqa: BLE001
    log("FAILED:\n" + traceback.format_exc()[-2500:])
    raise
finally:
    try:
        with open(LOG_PATH, "w", encoding="utf-8") as _f:
            _f.write("\n".join(L) + "\n")
    except Exception:  # noqa: BLE001
        pass
