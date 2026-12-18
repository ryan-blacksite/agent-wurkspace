"""tp_hyper_coaster: steel hyper coaster bigger than any real one (job 1170).

SWARM.md job table, row 1170, word for word:
"| 1170 | `tp_hyper_coaster` | Theme park plot `hyper`: a steel hyper coaster bigger than any real one:
140 m lift hill, 130 m first drop, airtime hills, an overbanked turn, a covered queue and station,
trains of open cars. A `track` ride that runs end to end. | `tphx_` | `City/Attractions/ThemePark/Hyper`
| 1162 | open |"

Governing section (SWARM.md, "Everything works", rows 1162-1196), word for word (the part that binds
this job): "**The contract (tags on actors).** - **Rides:** every actor of one ride carries `ride:<id>`
(id starts with your prefix). One WurkRideStation box where you press E and get off, tagged
`type:track`, `type:wheel`, `type:tower`, `type:cable` or `type:balloon` (add `slide` on water slides).
Path: point actors labelled `<prefix>trk_<ride>_<0000>`, tagged WurkRidePoint and `i:<n>`, every 2-5 m
(closer on curves; the point's roll is the track's bank), with `lift`, `launch:<km/h>` or `brake` on the
point where that segment starts. Cars, cabins and baskets: tagged WurkRideCar and `car:<n>`,
`seat:<cm>` for seat height."

What it builds (label prefix tphx_, folder City/Attractions/ThemePark/Hyper): on the theme_park site's
`hyper` plot (from unreal/Scripts/attractions_sites.json when the PC has run job 1162, else the same
fallback rect and plot math as sys_attraction_sites.py: 600x600 m new-ground site, hyper is south-row
column 2), one hyper coaster ride `tphx_hyper`:
  ground: a concrete ground slab over the plot (theme-park jobs lay their own slabs), kerbed edges.
  track: about 700 m of red steel track end to end -- twin rails, spine, ties, support towers and lift
      A-frames traced to the slab. 140 m lift hill (chain lift, tagged), 130 m first drop, three
      airtime hills, an overbanked (105 deg) turnaround, brake run back to the station.
  station: covered boarding station with platform, roof, gates and a lit SKYCRUSHER sign.
  queue: covered switchback queue (rails + canopy) beside the station, entry arch, exit plaza.
  trains: two open-car trains of five cars (one waiting in the station, one on the brake run).
  ride contract: WurkRideStation (type:track) at the boarding gate, WurkRidePoint actors every 4 m
      labelled tphx_trk_hyper_<0000> with i:<n>, lift at the lift base, brake at the brake run, roll =
      bank, and ten WurkRideCar car actors with seat heights. Every actor carries ride:tphx_hyper.
  dressing: entry plaza with planters, palms, benches, lamps and night lights, path to the plot edge.

Safety: the ONLY actors ever destroyed are tphx_ from a previous run of this script. Nothing existing
is moved, hidden, re-materialled or deleted. Every material and mesh path is checked at run time
before anything is destroyed (a missing core path stops the run). Clearance (city_clear) before every
piece; skipped pieces are logged; the plot box is claimed. New ground over water, so the Clearance is
made with allow_water=True (the par_ziplines precedent: the shore/ocean plan rects are water).

Run in the live editor (PC session only):  py "Scripts/tp_hyper_coaster.py"
Log: tp_hyper_coaster.txt next to this script. Never saves. Safe to re-run (destroys only tphx_* first).
Units are centimetres, z is up.
Model: Muse Spark 1.3
"""

import json
import math
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402 -- import-safe (no Unreal calls at import)

P = "tphx_"
FOLDER = "City/Attractions/ThemePark/Hyper"
RIDE = P + "hyper"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
SITES_JSON = os.path.join(HERE, "attractions_sites.json")

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
PALM = "/Game/Exterior/Props/SM_ext_palm"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"

# Existing materials only (each key falls through the list; a key with no loadable path stops the
# run before anything is destroyed). Paths match scripts already merged on main.
MATS = {
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete", "/Game/City/Storefronts/MI_SF_Stone"],
    "stone": ["/Game/City/Plazas/M_PLZ_Stone", "/Game/City/Storefronts/MI_SF_Stone"],
    "stonewhite": ["/Game/Bay/MI_Bay_StoneWhite", "/Game/City/Plazas/M_PLZ_White"],
    "trackred": ["/Game/City/Traffic/M_Traf_Paint_red", "/Game/City/Traffic/M_Traf_Paint_white"],
    "navy": ["/Game/City/StreetLife/M_Lifex_UmbNavy", "/Game/City/Traffic/M_Traf_Paint_navy"],
    "cream": ["/Game/City/StreetLife/M_Lifex_UmbCream", "/Game/City/Traffic/M_Traf_Paint_white"],
    "steel": ["/Game/City/StreetLife/M_Lifex_BrushedSteel",
              "/Game/City/RealBuildings/M_RB_LightMetal"],
    "black": ["/Game/Materials/Exterior/M_Ext_Black", "/Game/City/StreetLife/M_Lifex_Black"],
    "blackmetal": ["/Game/City/Storefronts/M_SF_BlackMetal", "/Game/City/StreetLife/M_Lifex_Black"],
    "glass": ["/Game/City/Storefronts/M_SF_Glass"],
    "warm": ["/Game/City/Shops/M_SHOP_WarmGlass", "/Game/City/Storefronts/M_SF_Glass"],
    "bulb": ["/Game/City/StreetLife/M_Lifex_BulbWarm", "/Game/City/Signage/M_SGN_GlowWarm"],
    "glow": ["/Game/City/RealBuildings/M_RBT_PavilionGlow",
             "/Game/City/Signage/M_SGN_GlowWarm"],
    "planter": ["/Game/City/StreetLife/M_Lifex_PlanterStone",
                "/Game/City/Storefronts/MI_SF_Stone"],
    "soil": ["/Game/City/StreetLife/M_Lifex_Soil", "/Game/City/Plazas/M_PLZ_Soil"],
    "leaf": ["/Game/City/StreetLife/M_Lifex_Leaf"],
}

LOG = []
COUNT = {}
M = {}
HAS_PALM = False
HAS_SHRUB = False
CLEAR = None
B = None
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    global HAS_PALM, HAS_SHRUB
    for key, paths in MATS.items():
        for i, path in enumerate(paths):
            if not eal.does_asset_exist(path):
                continue
            mat = unreal.load_asset(path)
            if mat is not None:
                M[key] = mat
                if i:
                    log("material %s: first choice missing, using %s" % (key, path))
                break
        else:
            raise RuntimeError("no existing material for '%s' (tried %s)" % (key, ", ".join(paths)))
    HAS_PALM = eal.does_asset_exist(PALM)
    HAS_SHRUB = eal.does_asset_exist(SHRUB)
    if not HAS_PALM:
        log("palm mesh missing (%s): planting skipped" % PALM)
    if not HAS_SHRUB:
        log("shrub mesh missing (%s): planting skipped" % SHRUB)
    log("materials: %d existing assets loaded, none created" % len(M))


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(float(sx), float(sy), float(sz)))


def beam_t(p, q, w, h=None):
    """Transform for a box whose local +x runs p -> q, section w (y) x h (z)."""
    h = w if h is None else h
    dx, dy, dz = q[0] - p[0], q[1] - p[1], q[2] - p[2]
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    if ln < 1e-3:
        return None
    yaw = math.degrees(math.atan2(dy, dx))
    pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
    return xform((p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0, (p[2] + q[2]) / 2.0,
                 yaw=yaw, pitch=pitch, sx=ln / 100.0, sy=w / 100.0, sz=h / 100.0)


class Batch:
    """Queues instances by part key (one mesh + one material per key) and flushes to ISM actors."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def put(self, key, mesh, mat, t, shadow=True):
        if t is None:
            return
        e = self.q.setdefault(key, [mesh, mat, [], True])
        if not shadow:
            e[3] = False
        e[2].append(t)

    def box(self, key, mat, x0, x1, y0, y1, z0, z1, yaw=0.0, shadow=True):
        x0, x1 = sorted((x0, x1))
        y0, y1 = sorted((y0, y1))
        z0, z1 = sorted((z0, z1))
        if x1 - x0 < 0.05 or y1 - y0 < 0.05 or z1 - z0 < 0.05:
            return
        self.put(key, CUBE, mat,
                 xform((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0, yaw,
                       (x1 - x0) / 100.0, (y1 - y0) / 100.0, (z1 - z0) / 100.0), shadow)

    def obox(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        if min(sx, sy, sz) < 0.05:
            return
        self.put(key, CUBE, mat, xform(x, y, z, yaw, sx / 100.0, sy / 100.0, sz / 100.0,
                                       pitch=pitch, roll=roll), shadow)

    def cyl(self, key, mat, x, y, z0, z1, r, shadow=True):
        if r < 0.3 or abs(z1 - z0) < 0.3:
            return
        self.put(key, CYL, mat,
                 xform(x, y, (z0 + z1) / 2.0, 0.0, r / 50.0, r / 50.0, abs(z1 - z0) / 100.0), shadow)

    def beam(self, key, mat, p, q, w, h=None, shadow=True):
        self.put(key, CUBE, mat, beam_t(p, q, w, h), shadow)

    def mesh(self, key, path, mat, x, y, z, yaw=0.0, s=1.0, sy=None, sz=None, shadow=True):
        self.put(key, path, mat, xform(x, y, z, yaw, s,
                                       s if sy is None else sy, s if sz is None else sz), shadow)

    def text(self, label, txt, x, y, z, yaw, size):
        self.texts.append((label, txt, x, y, z, yaw, size))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def flush(self):
        so = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
        n = 0
        for key, (mesh, mat, ts, shadow) in sorted(self.q.items(), key=lambda kv: kv[0]):
            sm = unreal.load_asset(mesh)
            if sm is None:
                log("mesh %s did not load: %s skipped" % (mesh, key))
                continue
            a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
            root = so.k2_gather_subobject_data_for_instance(a)[0]
            res = so.add_new_subobject(unreal.AddNewSubobjectParams(
                parent_handle=root, new_class=unreal.InstancedStaticMeshComponent,
                blueprint_context=None))
            handle = res[0] if isinstance(res, tuple) else res
            comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(
                so.k2_find_subobject_data_from_handle(handle))
            comp.set_static_mesh(sm)
            if mat is not None:
                comp.set_material(0, M[mat])
            if mat in ("bulb", "warm", "glow", "glass"):
                shadow = False
            comp.set_editor_property("cast_shadow", bool(shadow))
            a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
            for m_ in comp.get_materials():
                if m_ is not None:
                    mel.set_base_material_usage(m_.get_base_material(),
                                                unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
            comp.set_mobility(unreal.ComponentMobility.STATIC)
            comp.add_instances(list(ts), False, True)
            a.set_actor_label(P + key)
            a.set_folder_path(FOLDER)
            a.set_editor_property("tags", [unreal.Name("ride:" + RIDE)])
            n += len(ts)
        log("flushed %d instances in %d actors" % (n, len(self.q)))
        bump("instances", n)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, txt, x, y, z, yaw, size):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces."""
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                   unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", txt)
    except Exception:  # noqa: BLE001
        c.set_text(txt)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(r=255, g=240, b=210, a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as ex:  # noqa: BLE001
        log("text alignment not set for %s: %s" % (label, ex))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Signs")
    a.set_editor_property("tags", [unreal.Name("ride:" + RIDE)])
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Lights")
    a.set_editor_property("tags", [unreal.Name("ride:" + RIDE)])
    bump("lights")


def ride_actor(label, x, y, z, yaw, tags, pitch=0.0, roll=0.0, folder=FOLDER + "/Ride"):
    """One ride-contract actor (station box, route point or car) with its tags."""
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(x, y, z),
                                   unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)))
    a.set_actor_label(label)
    a.set_folder_path(folder)
    a.set_editor_property("tags", [unreal.Name(t) for t in tags])
    bump("ride marks")


def destroy_own():
    n = 0
    for a in list(eas.get_all_level_actors()):
        try:
            label = a.get_actor_label()
        except Exception:  # noqa: BLE001
            continue
        if label.startswith(P):
            eas.destroy_actor(a)
            n += 1
    log("destroyed %d actors with prefix %s" % (n, P))
    bump("destroyed", n)


# ------------------------------------------------------------------ siting
# Fallback when attractions_sites.json is not on disk yet: the same first candidate rect and the
# same plot math as sys_attraction_sites.py (600x600 m new-ground site, south row gate/midway/hyper/
# launch, so hyper is south-row column 2).
THEME_FALLBACK = (-230000.0, -170000.0, 20000.0, 80000.0, -3750.0)


def theme_plots(rect):
    x0, x1, y0, y1 = rect
    w = (x1 - x0) / 4.0
    ym = (y0 + y1) / 2.0
    names_s = ["gate", "midway", "hyper", "launch"]
    plots = {}
    for i in range(4):
        plots[names_s[i]] = (x0 + i * w, x0 + (i + 1) * w, y0, ym)
    return plots


def find_plot():
    """(x0, x1, y0, y1, z): the hyper plot, from the site json when present, else the fallback."""
    try:
        with open(SITES_JSON) as fh:
            sites = json.load(fh)
        hyp = sites["theme_park"]["plots"]["hyper"]
        log("hyper plot from attractions_sites.json: x %.0f..%.0f y %.0f..%.0f z %.0f" % (
            hyp["x0"], hyp["x1"], hyp["y0"], hyp["y1"], hyp["z"]))
        return (float(hyp["x0"]), float(hyp["x1"]), float(hyp["y0"]), float(hyp["y1"]),
                float(hyp["z"]))
    except Exception as ex:  # noqa: BLE001
        log("site json not usable (%s): using theme_park fallback rect" % ex)
    x0, x1, y0, y1, z = THEME_FALLBACK
    pl = theme_plots((x0, x1, y0, y1))["hyper"]
    log("hyper plot fallback: x %.0f..%.0f y %.0f..%.0f z %.0f" % (pl[0], pl[1], pl[2], pl[3], z))
    return (pl[0], pl[1], pl[2], pl[3], z)


# ------------------------------------------------------------------ centreline
# Local frame: origin FX (plot x0 + 5000), FY (plot y0 + 300); +lx east, +ly north, z above PT.
# TB: rail height in the station. Heights are absolute above the platform top PT.
TB = 400.0
LIFT_TOP = 14000.0     # 140 m lift hill, bigger than any real one
DROP_BOT = 1000.0      # ~130 m first drop (14100 -> 1000)
OVERBANK = 105.0       # overbanked turnaround bank, degrees


def segments():
    """Centreline segments: lines, one 180 deg arc (the overbank), two 90 deg arcs, beziers."""
    segs = []
    L = segs.append
    L(("line", (0.0, 6000.0, TB, 0.0), (0.0, 10500.0, TB, 0.0)))            # station + lift base
    L(("line", (0.0, 10500.0, TB, 0.0), (0.0, 22000.0, LIFT_TOP, 0.0)))     # lift hill
    L(("line", (0.0, 22000.0, LIFT_TOP, 0.0), (0.0, 23800.0, 14100.0, 0.0)))  # crest
    L(("line", (0.0, 23800.0, 14100.0, 0.0), (0.0, 27200.0, DROP_BOT, 0.0)))  # first drop
    L(("arc", 2250.0, 27200.0, 2250.0, 180.0, 0.0, DROP_BOT, 1400.0, 0.0, OVERBANK, 0.0))
    L(("line", (4500.0, 27200.0, 1400.0, 0.0), (4500.0, 23700.0, 1600.0, 0.0)))
    L(("bez", (4500.0, 23700.0, 1600.0, 0.0), (4500.0, 22300.0, 7800.0),
       (4500.0, 20900.0, 1500.0, 0.0)))                                     # airtime hill 1
    L(("line", (4500.0, 20900.0, 1500.0, 0.0), (4500.0, 19700.0, 1300.0, 0.0)))
    L(("bez", (4500.0, 19700.0, 1300.0, 0.0), (4500.0, 18400.0, 6400.0),
       (4500.0, 17100.0, 1300.0, 0.0)))                                     # airtime hill 2
    L(("line", (4500.0, 17100.0, 1300.0, 0.0), (4500.0, 16100.0, 1200.0, 0.0)))
    L(("bez", (4500.0, 16100.0, 1200.0, 0.0), (4500.0, 14900.0, 5200.0),
       (4500.0, 13700.0, 1200.0, 0.0)))                                     # airtime hill 3
    L(("line", (4500.0, 13700.0, 1200.0, 0.0), (4500.0, 6000.0, TB, 0.0)))   # brake run
    L(("arc", 3000.0, 6000.0, 1500.0, 0.0, -90.0, TB, TB, 0.0, 0.0, 0.0))   # 90 deg right
    L(("line", (3000.0, 4500.0, TB, 0.0), (1500.0, 4500.0, TB, 0.0)))       # westbound
    L(("arc", 1500.0, 6000.0, 1500.0, -90.0, -180.0, TB, TB, 0.0, 0.0, 0.0))  # 90 deg right
    return segs  # arc ends at (0, 6000) heading north: exactly the station entry above


def dense_points(segs, step=50.0):
    """Fine samples (x, y, z, bank) along every segment."""
    pts = []
    for s in segs:
        if s[0] == "line":
            (_, p0, p1) = s
            ln = math.sqrt((p1[0] - p0[0]) ** 2 + (p1[1] - p0[1]) ** 2 + (p1[2] - p0[2]) ** 2)
            n = max(2, int(math.ceil(ln / step)) + 1)
            for i in range(n):
                t = i / float(n - 1)
                pts.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
                            p0[2] + (p1[2] - p0[2]) * t, p0[3] + (p1[3] - p0[3]) * t))
        elif s[0] == "arc":
            (_, cx, cy, r, a0, a1, z0, z1, b0, bmid, b1) = s
            sweep = abs(a1 - a0)
            n = max(4, int(math.ceil(math.radians(sweep) * r / step)) + 1)
            for i in range(n):
                t = i / float(n - 1)
                a = math.radians(a0 + (a1 - a0) * t)
                # bank ramps 0 -> peak -> 0 through the turn
                b = bmid * math.sin(math.pi * t) if (b0 == 0.0 and b1 == 0.0) else b0 + (b1 - b0) * t
                pts.append((cx + r * math.cos(a), cy + r * math.sin(a),
                            z0 + (z1 - z0) * t, b))
        elif s[0] == "bez":
            (_, p0, c, p2) = s
            c = (c[0], c[1], c[2], 0.0)  # control points carry no bank; hills stay flat
            approx = (math.dist(p0[:3], c[:3]) + math.dist(c[:3], p2[:3]))
            n = max(4, int(math.ceil(approx / step)) + 1)
            for i in range(n):
                t = i / float(n - 1)
                u = 1.0 - t
                pts.append((u * u * p0[0] + 2 * u * t * c[0] + t * t * p2[0],
                            u * u * p0[1] + 2 * u * t * c[1] + t * t * p2[1],
                            u * u * p0[2] + 2 * u * t * c[2] + t * t * p2[2],
                            u * u * p0[3] + 2 * u * t * c[3] + t * t * p2[3]))
    return pts


def resample(pts, spacing=400.0):
    """Nodes every `spacing` cm along the dense polyline (2-5 m per the contract).

    The circuit is a closed loop, so nodes are spread evenly round the whole loop: every
    gap lands within 2-5 m, including the joint where the end meets the start.
    """
    loop = list(pts)
    if math.dist(loop[0][:3], loop[-1][:3]) < 1.0:
        loop = loop[:-1]
    m = len(loop)
    total = sum(math.dist(loop[i][:3], loop[(i + 1) % m][:3]) for i in range(m))
    n = max(8, int(round(total / spacing)))
    step = total / n
    out = [loop[0]]
    ei = 0
    pos = loop[0]
    for _ in range(n - 1):
        need = step
        while True:
            end = loop[(ei + 1) % m]
            seg = math.dist(pos[:3], end[:3])
            if seg < 1e-9:  # degenerate edge: step over it
                ei = (ei + 1) % m
                pos = end
                continue
            if seg >= need:
                break
            need -= seg
            ei = (ei + 1) % m
            pos = end
        end = loop[(ei + 1) % m]
        seg = math.dist(pos[:3], end[:3])
        t = 0.0 if seg < 1e-9 else need / seg
        pos = tuple(a + (b - a) * t for a, b in zip(pos, end))
        out.append(pos)
    return out


def frames(nodes):
    """Per node: yaw, pitch (deg) and bank from the local direction of travel."""
    fr = []
    for i, p in enumerate(nodes):
        a = nodes[max(0, i - 1)]
        b = nodes[min(len(nodes) - 1, i + 1)]
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
        fr.append((yaw, pitch, p[3]))
    return fr


# ------------------------------------------------------------------ build state (set in run)
FX = 0.0   # world x of local lx 0
FY = 0.0   # world y of local ly 0
PT = 0.0   # platform top z (world)


def W(lx, ly, zoff=0.0):
    return (FX + float(lx), FY + float(ly), PT + float(zoff))


def vnorm(v):
    ln = math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2])
    if ln < 1e-9:
        return (1.0, 0.0, 0.0)
    return (v[0] / ln, v[1] / ln, v[2] / ln)


def vcross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def rail_points(c, yaw, pitch, bank):
    """(right rail, left rail, spine) world points for a centreline node."""
    yr, pr = math.radians(yaw), math.radians(pitch)
    ty = (math.cos(yr) * math.cos(pr), math.sin(yr) * math.cos(pr), math.sin(pr))
    lat = vnorm(vcross(ty, (0.0, 0.0, 1.0)))
    upr = vnorm(vcross(lat, ty))
    b = math.radians(bank)
    n = (math.cos(b) * lat[0] + math.sin(b) * upr[0],
         math.cos(b) * lat[1] + math.sin(b) * upr[1],
         math.cos(b) * lat[2] + math.sin(b) * upr[2])
    r = (c[0] + 75.0 * n[0] + 40.0 * upr[0], c[1] + 75.0 * n[1] + 40.0 * upr[1],
         c[2] + 75.0 * n[2] + 40.0 * upr[2])
    l = (c[0] - 75.0 * n[0] + 40.0 * upr[0], c[1] - 75.0 * n[1] + 40.0 * upr[1],
         c[2] - 75.0 * n[2] + 40.0 * upr[2])
    s = (c[0] - 70.0 * upr[0], c[1] - 70.0 * upr[1], c[2] - 70.0 * upr[2])
    return r, l, s, lat, upr


def build_track(nodes, fr):
    """Rails, spine, ties, supports, lift chain and brake fins for the whole circuit."""
    wc = [W(p[0], p[1], p[2]) for p in nodes]
    rp, lp, sp = [], [], []
    for c, (yaw, pitch, bank) in zip(wc, fr):
        r, l, s, _lat, _upr = rail_points(c, yaw, pitch, bank)
        rp.append(r)
        lp.append(l)
        sp.append(s)
    for i in range(len(wc) - 1):
        B.beam("track_rail_r", "steel", rp[i], rp[i + 1], 14.0, 22.0)
        B.beam("track_rail_l", "steel", lp[i], lp[i + 1], 14.0, 22.0)
        B.beam("track_spine", "trackred", sp[i], sp[i + 1], 60.0, 60.0)
    for i, (c, (yaw, _pitch, bank)) in enumerate(zip(wc, fr)):
        _r, _l, s, lat, _upr = rail_points(c, yaw, 0.0, bank)
        B.obox("track_tie", "blackmetal", s[0], s[1], s[2] + 10.0, 220.0, 26.0, 18.0,
               yaw=yaw, roll=bank)
    bump("track segments", len(wc) - 1)
    # supports: twin columns + cap + footing every 3rd node where the rail is over 5 m up
    n_sup = 0
    for i in range(0, len(wc), 3):
        c = wc[i]
        h = c[2] - PT
        if h < 500.0:
            continue
        (_yaw, _p, _b) = fr[i]
        _r, _l, s, lat, _upr = rail_points(c, _yaw, 0.0, 0.0)
        for side in (-1.0, 1.0):
            px, py = c[0] + side * 150.0 * lat[0], c[1] + side * 150.0 * lat[1]
            B.box("support_leg", "steel", px - 45.0, px + 45.0, py - 45.0, py + 45.0,
                  PT, s[2])
            B.box("support_foot", "concrete", px - 150.0, px + 150.0, py - 150.0, py + 150.0,
                  PT, PT + 100.0)
            n_sup += 1
        B.beam("support_cap", "steel", (c[0] - 200.0 * lat[0], c[1] - 200.0 * lat[1], s[2]),
               (c[0] + 200.0 * lat[0], c[1] + 200.0 * lat[1], s[2]), 50.0, 50.0)
        if h > 6000.0:  # X brace on the tall towers (lift hill and drop)
            B.beam("support_brace", "steel",
                   (c[0] - 150.0 * lat[0], c[1] - 150.0 * lat[1], PT + 200.0),
                   (c[0] + 150.0 * lat[0], c[1] + 150.0 * lat[1], s[2]), 30.0, 30.0)
            B.beam("support_brace", "steel",
                   (c[0] + 150.0 * lat[0], c[1] + 150.0 * lat[1], PT + 200.0),
                   (c[0] - 150.0 * lat[0], c[1] - 150.0 * lat[1], s[2]), 30.0, 30.0)
    log("supports: %d legs" % n_sup)
    bump("supports", n_sup)
    # lift chain: a dark band up the lift hill centreline
    for i in range(len(wc) - 1):
        a, b = nodes[i], nodes[i + 1]
        if a[0] == 0.0 and b[0] == 0.0 and 10500.0 <= min(a[1], b[1]) and max(a[1], b[1]) <= 22000.0:
            B.beam("lift_chain", "black", (wc[i][0], wc[i][1], wc[i][2] + 55.0),
                   (wc[i + 1][0], wc[i + 1][1], wc[i + 1][2] + 55.0), 22.0, 14.0)
    bump("lift chain")
    # brake fins standing between the rails along the brake run
    for i, (c, (yaw, _p, _b)) in enumerate(zip(wc, fr)):
        a = nodes[i]
        if abs(a[0] - 4500.0) < 1.0 and 6000.0 <= a[1] <= 13700.0:
            B.obox("brake_fin", "steel", c[0], c[1], c[2] + 60.0, 50.0, 10.0, 60.0, yaw=yaw)
    bump("brake fins")
    return wc


def build_ride_points(nodes, fr, wc):
    """Contract route points every 4 m, lift at the lift base, brake at the brake run."""
    lift_idx, brake_idx = 0, 0
    dl, db = 1e18, 1e18
    for i, a in enumerate(nodes):
        d = math.hypot(a[0] - 0.0, a[1] - 10500.0)
        if d < dl:
            dl, lift_idx = d, i
        d = math.hypot(a[0] - 4500.0, a[1] - 13700.0)
        if d < db:
            db, brake_idx = d, i
    for i, (c, (yaw, pitch, bank)) in enumerate(zip(wc, fr)):
        tags = ["WurkRidePoint", "i:%d" % i, "ride:" + RIDE]
        if i == lift_idx:
            tags.append("lift")
        if i == brake_idx:
            tags.append("brake")
        ride_actor(P + "trk_hyper_%04d" % i, c[0], c[1], c[2], yaw, tags, pitch=pitch,
                   roll=bank)
    log("ride %s: %d route points (lift at %d, brake at %d)" % (RIDE, len(wc), lift_idx, brake_idx))


def build_platform(x0, x1, y0, y1):
    """Ground slab over the plot (theme-park jobs lay their own slabs) with kerbed edges."""
    B.box("slab", "concrete", FX + x0, FX + x1, FY + y0, FY + y1, PT - 400.0, PT)
    B.box("slab_kerb_s", "stonewhite", FX + x0, FX + x1, FY + y0, FY + y0 + 60.0, PT, PT + 60.0)
    B.box("slab_kerb_n", "stonewhite", FX + x0, FX + x1, FY + y1 - 60.0, FY + y1, PT, PT + 60.0)
    B.box("slab_kerb_w", "stonewhite", FX + x0, FX + x0 + 60.0, FY + y0, FY + y1, PT, PT + 60.0)
    B.box("slab_kerb_e", "stonewhite", FX + x1 - 60.0, FX + x1, FY + y0, FY + y1, PT, PT + 60.0)
    bump("ground slab")


def build_station():
    """Covered boarding station over the track at lx 0, ly 6000..10500."""
    x0, x1 = W(-1200.0, 0.0)[0], W(1200.0, 0.0)[0]
    ya, yb = FY + 5500.0, FY + 11000.0
    B.box("station_floor", "stone", x0, x1, ya, yb, PT, PT + 360.0)
    B.box("station_edge", "stonewhite", x0, x0 + 120.0, ya, yb, PT + 360.0, PT + 420.0)
    B.box("station_edge2", "stonewhite", x1 - 120.0, x1, ya, yb, PT + 360.0, PT + 420.0)
    # roof on columns, fascia with a lit sign facing the queue
    B.box("station_roof", "cream", x0 - 200.0, x1 + 200.0, ya - 200.0, yb + 200.0,
          PT + 1250.0, PT + 1400.0)
    B.box("station_fascia", "trackred", x0 - 200.0, x1 + 200.0, yb + 60.0, yb + 200.0,
          PT + 1050.0, PT + 1400.0)
    for ly in range(5600, 11001, 1350):
        for lx in (-1300.0, 1300.0):
            x, y = W(lx, ly)[0], FY + ly
            B.box("station_col", "steel", x - 40.0, x + 40.0, y - 40.0, y + 40.0,
                  PT + 360.0, PT + 1250.0)
    # glass back wall (west), open boarding side (east) with gates
    B.box("station_glass", "glass", x0 - 150.0, x0 - 110.0, ya + 100.0, yb - 100.0,
          PT + 360.0, PT + 1150.0)
    for i, ly in enumerate((6800.0, 8000.0, 9200.0)):
        gx = W(700.0, 0.0)[0]
        B.box("station_gate_%d" % i, "blackmetal", gx - 30.0, gx + 30.0, FY + ly - 200.0,
              FY + ly + 200.0, PT + 360.0, PT + 700.0)
    # boarding gate: the contract station box (visitors press E here)
    gx, gy = W(0.0, 8000.0, TB + 120.0)[0], FY + 8000.0
    ride_actor(P + "station", gx, gy, PT + TB + 120.0, 90.0,
               ["WurkRideStation", "type:track", "ride:" + RIDE])
    # lift motor house at the lift base
    mx = W(-900.0, 0.0)[0]
    B.box("lift_house", "navy", mx - 350.0, mx + 350.0, FY + 9800.0, FY + 10600.0,
          PT, PT + 500.0)
    B.box("lift_house_roof", "steel", mx - 400.0, mx + 400.0, FY + 9750.0, FY + 10650.0,
          PT + 500.0, PT + 580.0)
    B.text("sign_station", "SKYCRUSHER", (x0 + x1) / 2.0, yb + 135.0, PT + 1230.0, 90.0, 150.0)
    B.text("sign_height", "140 M HYPER COASTER", (x0 + x1) / 2.0, ya - 135.0, PT + 1230.0,
           270.0, 110.0)
    B.light("light_station_1", (x0 + x1) / 2.0, FY + 7000.0, PT + 1150.0, 900.0, 2600.0)
    B.light("light_station_2", (x0 + x1) / 2.0, FY + 9500.0, PT + 1150.0, 900.0, 2600.0)
    bump("station")


def build_queue():
    """Covered switchback queue east of the station with an entry arch."""
    # four switchback lanes running east-west, joined at alternating ends
    lanes = (7100.0, 7700.0, 8300.0, 8900.0)
    qx0, qx1 = W(300.0, 0.0)[0], W(5400.0, 0.0)[0]
    for i, ly in enumerate(lanes):
        for dy in (-90.0, 90.0):
            y = FY + ly + dy
            B.box("queue_rail_%d" % i, "steel", qx0, qx1, y - 5.0, y + 5.0, PT + 60.0,
                  PT + 150.0)
            for k in range(13):
                px = qx0 + k * (qx1 - qx0) / 12.0
                B.box("queue_post_%d" % i, "steel", px - 5.0, px + 5.0, y - 5.0, y + 5.0,
                      PT, PT + 150.0)
        B.box("queue_lane_%d" % i, "concrete", qx0, qx1, FY + ly - 140.0, FY + ly + 140.0,
              PT, PT + 12.0)
    for i in range(3):  # end connectors between lane i and lane i+1
        ex = qx1 if i % 2 == 0 else qx0
        ya, yb = FY + lanes[i], FY + lanes[i + 1]
        B.box("queue_link_%d" % i, "steel", ex - 5.0, ex + 5.0, min(ya, yb), max(ya, yb),
              PT + 60.0, PT + 150.0)
        B.box("queue_linkpad_%d" % i, "concrete", ex - 140.0, ex + 140.0, min(ya, yb),
              max(ya, yb), PT, PT + 12.0)
    # canopy roof over the lanes
    B.box("queue_roof", "navy", W(300.0, 0.0)[0], W(5400.0, 0.0)[0], FY + 6300.0, FY + 9700.0,
          PT + 880.0, PT + 980.0)
    for lx in (500.0, 2900.0, 5200.0):
        for ly in (6400.0, 9600.0):
            x = W(lx, ly)[0]
            B.box("queue_col", "steel", x - 40.0, x + 40.0, FY + ly - 40.0, FY + ly + 40.0,
                  PT, PT + 880.0)
    # entry arch at the south end with the ride name
    ax = W(2900.0, 5900.0)[0]
    B.box("queue_arch_l", "trackred", ax - 500.0, ax - 380.0, FY + 5840.0, FY + 5960.0,
          PT, PT + 700.0)
    B.box("queue_arch_r", "trackred", ax + 380.0, ax + 500.0, FY + 5840.0, FY + 5960.0,
          PT, PT + 700.0)
    B.box("queue_arch_top", "trackred", ax - 500.0, ax + 500.0, FY + 5840.0, FY + 5960.0,
          PT + 620.0, PT + 740.0)
    B.box("queue_arch_glow", "glow", ax - 460.0, ax + 460.0, FY + 5870.0, FY + 5930.0,
          PT + 640.0, PT + 720.0)
    B.text("sign_queue", "SKYCRUSHER", ax, FY + 5900.0, PT + 920.0, 180.0, 130.0)
    B.light("light_queue_1", ax - 1200.0, FY + 8000.0, PT + 800.0, 700.0, 2200.0)
    B.light("light_queue_2", ax + 1200.0, FY + 8000.0, PT + 800.0, 700.0, 2200.0)
    B.light("light_queue_3", ax, FY + 5900.0, PT + 800.0, 700.0, 2200.0)
    bump("queue")


def planter(x, y, tag, palm=True):
    B.box(tag + "_box", "planter", x - 150.0, x + 150.0, y - 150.0, y + 150.0, PT, PT + 90.0)
    B.box(tag + "_soil", "soil", x - 130.0, x + 130.0, y - 130.0, y + 130.0, PT + 90.0,
          PT + 120.0)
    if palm and HAS_PALM:
        B.mesh(tag + "_palm", PALM, "leaf", x, y, PT + 100.0, yaw=25.0, s=1.4)
    elif HAS_SHRUB:
        B.mesh(tag + "_shrub", SHRUB, "leaf", x, y, PT + 100.0, yaw=25.0, s=2.0)
    bump("planters")


def build_plaza():
    """Entry plaza south of the station: pavers, planters, benches, lamps, marquee."""
    px0, px1 = W(-3000.0, 0.0)[0], W(6000.0, 0.0)[0]
    py0, py1 = FY + 500.0, FY + 4500.0
    B.box("plaza_pad", "stone", px0, px1, py0, py1, PT, PT + 8.0)
    for i, lx in enumerate((-2200.0, -600.0, 2200.0, 3800.0, 5200.0)):
        planter(W(lx, 0.0)[0], FY + 1200.0, "plaza_n_%d" % i, palm=(i % 2 == 0))
        planter(W(lx, 0.0)[0], FY + 3800.0, "plaza_s_%d" % i, palm=(i % 2 == 1))
    for i, lx in enumerate((-1400.0, 1400.0, 4600.0)):
        x = W(lx, 2500.0)[0]
        B.box("bench_seat_%d" % i, "stone", x - 150.0, x + 150.0, FY + 2440.0, FY + 2560.0,
              PT + 8.0, PT + 58.0)
        B.box("bench_back_%d" % i, "steel", x - 150.0, x + 150.0, FY + 2560.0, FY + 2600.0,
              PT + 8.0, PT + 148.0)
        B.light("light_plaza_%d" % i, x, FY + 2500.0, PT + 550.0, 700.0, 2200.0)
        B.box("lamp_post_%d" % i, "blackmetal", x - 12.0, x + 12.0, FY + 2488.0, FY + 2512.0,
              PT + 8.0, PT + 550.0)
        B.box("lamp_head_%d" % i, "bulb", x - 40.0, x + 40.0, FY + 2460.0, FY + 2540.0,
              PT + 550.0, PT + 590.0, shadow=False)
    # marquee by the plot's south edge
    mx = W(1500.0, 700.0)[0]
    B.box("marquee_l", "trackred", mx - 700.0, mx - 560.0, FY + 640.0, FY + 760.0, PT, PT + 900.0)
    B.box("marquee_r", "trackred", mx + 560.0, mx + 700.0, FY + 640.0, FY + 760.0, PT, PT + 900.0)
    B.box("marquee_board", "navy", mx - 700.0, mx + 700.0, FY + 640.0, FY + 760.0,
          PT + 900.0, PT + 1500.0)
    B.box("marquee_glow", "glow", mx - 660.0, mx + 660.0, FY + 665.0, FY + 735.0,
          PT + 940.0, PT + 1460.0)
    B.text("sign_marquee", "SKYCRUSHER", mx, FY + 700.0, PT + 1700.0, 180.0, 150.0)
    B.text("sign_marquee2", "TALLEST HYPER COASTER", mx, FY + 700.0, PT + 1560.0, 180.0, 60.0)
    B.light("light_marquee", mx, FY + 700.0, PT + 1100.0, 900.0, 2600.0)
    # path from the plaza to the plot's south edge
    B.box("path_entry", "concrete", mx - 400.0, mx + 400.0, FY + 0.0, FY + 500.0, PT, PT + 10.0)
    bump("plaza")


def build_car(label, x, y, z, yaw, pitch, roll, paint, number):
    """One open coaster car: its own actor with body, seats, lap bars and bogies."""
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(x, y, z),
                                   unreal.Rotator(roll=float(roll), pitch=float(pitch),
                                                 yaw=float(yaw)))
    a.set_actor_label(label)
    a.set_folder_path(FOLDER + "/Trains")
    a.set_editor_property("tags", [unreal.Name(t) for t in
                                   ("WurkRideCar", "car:%d" % number, "seat:150",
                                    "ride:" + RIDE)])
    bump("ride marks")
    so = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    parts = [("body", CUBE, paint, [xform(0.0, 0.0, 110.0, 0.0, 3.2, 2.0, 0.9)]),
             ("dark", CUBE, "black",
              [xform(0.0, 0.0, 55.0, 0.0, 3.0, 1.8, 0.25),
               xform(-70.0, 0.0, 130.0, 0.0, 0.8, 1.7, 0.7),
               xform(70.0, 0.0, 130.0, 0.0, 0.8, 1.7, 0.7),
               xform(-105.0, 0.0, 25.0, 0.0, 0.9, 1.6, 0.5),
               xform(105.0, 0.0, 25.0, 0.0, 0.9, 1.6, 0.5)]),
             ("bars", CUBE, "steel",
              [xform(0.0, 0.0, 75.0, 0.0, 3.0, 0.4, 0.3),
               xform(-70.0, 0.0, 185.0, 0.0, 0.12, 1.7, 0.12),
               xform(70.0, 0.0, 185.0, 0.0, 0.12, 1.7, 0.12)])]
    for key, mesh, mat, ts in parts:
        sm = unreal.load_asset(mesh)
        if sm is None:
            log("mesh %s did not load: car %s part %s skipped" % (mesh, label, key))
            continue
        root = so.k2_gather_subobject_data_for_instance(a)[0]
        res = so.add_new_subobject(unreal.AddNewSubobjectParams(
            parent_handle=root, new_class=unreal.InstancedStaticMeshComponent,
            blueprint_context=None))
        handle = res[0] if isinstance(res, tuple) else res
        comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(
            so.k2_find_subobject_data_from_handle(handle))
        comp.set_static_mesh(sm)
        comp.set_material(0, M[mat])
        comp.set_editor_property("cast_shadow", True)
        a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
        for m_ in comp.get_materials():
            if m_ is not None:
                mel.set_base_material_usage(m_.get_base_material(),
                                            unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        comp.set_mobility(unreal.ComponentMobility.STATIC)
        comp.add_instances(list(ts), False, True)
    bump("cars")


def nearest(nodes, fr, lx, ly):
    best, bd = 0, 1e18
    for i, a in enumerate(nodes):
        d = math.hypot(a[0] - lx, a[1] - ly)
        if d < bd:
            bd, best = d, i
    return best


def build_trains(nodes, fr, wc):
    """Two open-car trains of five: one waiting in the station, one on the brake run."""
    plans = [("A", 0.0, 8000.0, "trackred", 1), ("B", 4500.0, 9500.0, "navy", 6)]
    for name, lx, ly, paint, first in plans:
        i = nearest(nodes, fr, lx, ly)
        c = wc[i]
        yaw, pitch, bank = fr[i]
        step = 380.0
        for k in range(5):
            back = (k - 2) * step
            yr, pr = math.radians(yaw), math.radians(pitch)
            dx, dy, dz = math.cos(yr) * math.cos(pr), math.sin(yr) * math.cos(pr), math.sin(pr)
            build_car(P + "car_%s%d" % (name, k + 1), c[0] - dx * back, c[1] - dy * back,
                      c[2] - dz * back, yaw, pitch, bank, paint, first + k)
    log("trains: 2 trains of 5 open cars (A in station, B on brake run)")


# ------------------------------------------------------------------ run
def run():
    global CLEAR, B, FX, FY, PT
    import datetime
    log("tp_hyper_coaster run " + datetime.datetime.now().isoformat(timespec="seconds"))
    load_materials()
    destroy_own()
    CLEAR = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    B = Batch()

    x0, x1, y0, y1, sz = find_plot()
    FX, FY = x0 + 5000.0, y0 + 300.0
    PT = sz + 300.0  # platform top: 3 m of freeboard over the water datum
    log("frame: FX %.0f FY %.0f platform top PT %.0f" % (FX, FY, PT))

    nodes = resample(dense_points(segments()))
    fr = frames(nodes)
    wc = [(FX + p[0], FY + p[1], PT + p[2]) for p in nodes]
    xs = [c[0] for c in wc] + [FX - 1500.0, FX + 6500.0]
    ys = [c[1] for c in wc] + [FY + 300.0, FY + 11000.0]
    top = PT + 15000.0
    # clearance first (before any claim): whole circuit corridor, then the buildings
    ok = CLEAR.is_clear(min(xs) - 1500.0, max(xs) + 1500.0, min(ys) - 1500.0, max(ys) + 1500.0,
                        PT - 500.0, top, what="coaster corridor")
    ok = CLEAR.is_clear(FX - 1500.0, FX + 1500.0, FY + 5500.0, FY + 11000.0, PT, PT + 1500.0,
                        what="station") and ok
    ok = CLEAR.is_clear(FX + 300.0, FX + 5400.0, FY + 6300.0, FY + 9700.0, PT, PT + 1000.0,
                        what="queue") and ok
    ok = CLEAR.is_clear(FX - 3000.0, FX + 6000.0, FY + 0.0, FY + 4500.0, PT, PT + 1800.0,
                        what="plaza") and ok
    if not ok:
        log("WARNING: site blocked, nothing built (see skips above)")
        return 0
    if not CLEAR.claim(x0, x1, y0, y1, PT - 500.0, top):
        log("WARNING: plot claim failed on vegetation, nothing built")
        return 0

    build_platform(0.0, x1 - x0, 0.0, y1 - y0)  # slab over the whole plot rect
    wc2 = build_track(nodes, fr)
    build_ride_points(nodes, fr, wc2)
    build_station()
    build_queue()
    build_plaza()
    build_trains(nodes, fr, wc2)
    B.flush()
    log("built hyper coaster %s: %d route points; counts: %s" % (RIDE, len(wc2), COUNT))
    log("vegetation cleared: %d, spots skipped: %d" % (CLEAR.cleared, CLEAR.skipped))
    return 1


def main():
    try:
        built = run()
    except Exception:
        LOG.append("TP_HYPER_COASTER FAILED")
        LOG.append(traceback.format_exc())
        built = None
    try:
        with open(LOG_PATH, "w") as fh:
            fh.write("\n".join(LOG) + "\n")
    except Exception as ex:  # noqa: BLE001
        unreal.log_error("tp_hyper_coaster: could not write log: %s" % ex)
    unreal.log("TPHX built %s" % built)


main()
