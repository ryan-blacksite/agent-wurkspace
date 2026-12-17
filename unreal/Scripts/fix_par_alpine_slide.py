"""par_alpine_slide: rideable alpine slide on the hills, hut cafe at the top (job 901).

SWARM.md job table, row 901, word for word:
"| 901 | `par_alpine_slide` | Rideable alpine slide on the hills: a winding track down the slope
with a chairlift back up and a hut cafe (rideable) | `palsx_` | `City/Paradise/AlpineSlide` |  | open |"

Governing text (SWARM.md top: the Dec 13 utopia rule, the City build-out rules in RULES.md and the
"Outside cleanup" section): additions only, never move/hide/delete anything already built, destroy
only this job's own prefix, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`,
skip and log where that finds nothing, invented names, no people, no real brands, no browns, never
Ryan's tower, clear of every earlier job's pieces. The hut cafe, the top terrace tables and the
run-out ticket kiosk are the hangout layer on this job. Nothing hidden.

Ride handover (SWARM.md, Apartment amenities 290-299): for every slide, write its centreline to
`unreal/Content/Rides/<prefix><n>.json` (points in cm along the middle of the channel, width, `top`
and `exit` points) and put an actor `<prefix>ride_<n>` tagged `WurkRide` at the top. This script
writes `Content/Rides/palsx_ride_1.json` at run time (the site is only known when Bridget runs it)
and tags `palsx_ride_1` at the launch.

What it builds and where (found at run time, nothing guessed in advance): ONE alpine slide on a
ship-channel slope (city_ocean.py heading HC 40 deg, cut half width 12 deg plus 10 deg falloff).
Candidates sit at angular offsets 53, 62 and 41 deg off the centreline, both sides, radii
46000..68000 cm -- 53 deg sits between the sunset swings' 50/56 band, 62 deg is outside every
earlier channel band, and 41 deg is tried last behind the other-jobs proximity check (mansions
14/18/22, cliff bars 16/20/24, lookouts 27/33, cliff slides 26/42, sun decks 30/36, luge 30/36/48,
olive terraces 38/44, cliff restaurants 40/46, hot springs 39/45, swings and tavernas 50/56,
ziplines 30->17). The facility faces the channel centreline at its own radius (the par_luge_track /
par_cliff_slides convention, whose builders this script reuses under the palsx_ prefix). Every
candidate must pass, in order: River Walk keep-out and the port search box at the facility corners,
dry traced ground at every top-pad, bottom-pad, station-pad and track sample, a top-to-bottom ground
drop of 1700..3600 cm, traced ground under the whole engineered trough centreline (never water,
never poking through the trough, support posts at most 1600 cm tall), the run-out end and bottom
lift station at least 14 deg off the channel centreline (outside the shipping lane), at least
2000 cm clear of every earlier channel job's pieces (per-instance scan, plugx_ included), and
city_clear.Clearance.is_clear on the top pad, both lift stations, the bottom plaza, every track
sample box, every tower and the lift cable corridor. Anything failing a test is skipped and logged;
the first clear candidate is built, nothing is built if none clears.

The facility in its local frame (+lx downhill toward the channel centre, launch at (650, -850)):
  track: a continuous stainless trough about 200 m long -- brushed-steel floor panel, two angled
      cheek panels and teal lip rails on a black spine beam, on paired steel posts traced to the
      ground (concrete piers on the bottom plaza), safety rails where the trough rides over
      350 cm above the ground, trackside lamps and two bend chevron signs. The trough grade is a
      smooth engineered profile (gentle at the launch, easing into the run-out), so the slide is
      rideable end to end whatever the knolls under it do.
  top: a stone terrace pad with the ALPINE HUT CAFE -- white-render and limestone hut with a
      pitched dark-slate roof (standing-course battens, stone chimney), glazed front bays either
      side of an open doorway with a glass door ajar, a bar counter with stools and a back bar
      inside, a stone fireplace with a sofa facing it, cafe tables on the front terrace
      and parasol tables on the pad, queue rails to a launch arch signed "ALPINE SLIDE", an
      operator cabin, a loading platform beside the trough, sled racks and palm planters.
  lift: a straight chairlift on the +ly side, clear of the track bends -- two cable lines with sag
      between three lattice towers traced to the ground, 16 chairs (hangers, seats, footrests, an
      alpine sled hanging beside each seat), bullwheel stations with canopies at both ends.
  bottom: a stone run-out plaza the trough flattens onto between low piers, an end bumper signed
      "RUN-OUT", a "TICKETS" kiosk, benches facing the trough, a sled rack with parked sleds,
      palm planters and the bottom lift station clear of the plaza edge, so riders can walk
      straight from the run-out to the lift.
  ride (job 290): the trough centreline (floor top + 18 cm) written at run time to
      unreal/Content/Rides/palsx_ride_1.json (points in cm, trough width, top and exit points)
      and an actor labelled palsx_ride_1 tagged WurkRide at the launch.

Safety: the ONLY actors ever destroyed are palsx_ from a previous run of this script. Nothing
existing is moved, hidden, re-materialled or deleted; nothing is hidden by this job. Every material
and mesh path reused is checked to exist under unreal/Content/ on this branch before anything is
destroyed. The channel reach lies inside city_clear's bay-water plan rectangle, so the Clearance
is made with allow_water=True (the par_ziplines / par_cliff_slides / par_luge_track precedent: the
shore hills are dry land inside that rectangle); the dry-ground samples, the 14 deg boat-lane guard
and the port/River Walk checks are the real water protection -- no piece stands over water.

Run in the live editor (PC session only):  py "Scripts/par_alpine_slide.py"
Log: par_alpine_slide.txt next to this script. Never saves. Safe to re-run (destroys only palsx_* first).
Units are centimetres, z is up.
Model: Muse Ember 1.1 Free
Fix (SWARM.md job 1194 `use_existing_rides`, the "Everything works" contract of rows 1162-1196):
the rides this script builds are now tagged for the ride system. The last section of this
copy gives every WurkRide marker its `ride:<id>`, adds a typed WurkRideStation where riders
start and finish and WurkRideCar cars, and turns the centreline this script writes to
Content/Rides into a WurkRidePoint chain every 2-5 m (`i:<n>`, banked on the curves). Row 1194
has no label prefix of its own (its prefix column is "-"), so the fix works inside this
script's own prefix and puts its new actors in City/Attractions/Use/Rides. Nothing is moved,
hidden or deleted and the build above is unchanged: geometry, materials, sizes and placements
are exactly as before. Its log lands next to this copy (fix_<script>.txt).
Model: SubQ Savant 1.4.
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
import district_plan as DP  # noqa: E402 -- import-safe, constants only
import rw_keepout as RWK  # noqa: E402 -- import-safe; only defines the keep-out helper

P = "palsx_"
FOLDER = "City/Paradise/AlpineSlide"
RIDES_DIR = os.path.normpath(os.path.join(HERE, "..", "Content", "Rides"))
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

WATER_Z = -3750.0                 # channel/bay water surface (city_ocean.py, tower_city_bay.py WZ)
HC = 40.0                         # ship-channel heading, degrees (city_ocean.py)
CAND_OFFS = (53.0, 62.0, 41.0)    # deg off the centreline, in try order (see docstring)
CAND_RADII = (56000.0, 62000.0, 50000.0, 68000.0, 46000.0)
LANE_EXCL = 14.0                  # deg off HC the run-out keeps: outside the 12 deg shipping cut
PORT_BOX = (DP.PORT_SEARCH[0] - 3000.0, DP.PORT_SEARCH[1] + 3000.0,
            DP.PORT_SEARCH[2] - 3000.0, DP.PORT_SEARCH[3] + 3000.0)
KEEP_OFF = 2000.0                 # cm from another channel job's pieces
MARGIN = 50.0
MAX_LIGHTS = 14

# Facility plan, local frame: origin at the top pad centre, +lx downhill, launch at (650, -850).
TOP_LX0, TOP_LX1, TOP_LY = -2800.0, 900.0, 2100.0        # top terrace pad
BOT_LX0, BOT_LX1, BOT_LY = 16800.0, 21200.0, 2100.0      # bottom run-out plaza
LIFT_LY = 2875.0                                        # lift line (chairlift centreline)
LIFT_TOP = (-1000.0, LIFT_LY)                           # top station centre
LIFT_BOT = (19000.0, LIFT_LY)                           # bottom station centre
TOWER_LX = (4200.0, 9800.0, 15400.0)                    # intermediate lift towers
ST_TOP = (-1800.0, -200.0, 2200.0, 3550.0)              # top station rect (lx0, lx1, ly0, ly1)
ST_BOT = (18200.0, 19800.0, 2200.0, 3550.0)             # bottom station rect
CTRL = [(650.0, -850.0), (1500.0, -780.0), (2600.0, -350.0), (4000.0, 250.0), (5500.0, 750.0),
        (7000.0, 950.0), (8500.0, 350.0), (10000.0, -650.0), (11500.0, -1150.0), (13000.0, -600.0),
        (14500.0, 350.0), (16000.0, 800.0), (17200.0, 250.0), (18200.0, 0.0), (19200.0, 0.0)]
TROUGH_W = 96.0                                         # trough floor width (cm)
RIDE_W = 160.0                                          # usable channel width for the job-290 ride json
TRACK_LIFT = 70.0                                       # trough floor height over the pad tops
SUBDIV = 4                                            # centreline samples per control segment
MAX_TOP_RANGE, MAX_ST_RANGE = 900.0, 1100.0
MIN_DROP, MAX_DROP = 1700.0, 3600.0
MAX_POST = 1600.0                                       # tallest allowed support post under the trough (cm)

# Other jobs whose pieces share these slopes and water; stay KEEP_OFF clear of all of them. Only the
# channel-slope and shore families are listed: city_clear already blocks on anything tall, and a prefix
# whose instances cover a whole district would skip every site for nothing (par_luge_track precedent).
OTHER_PREFIXES = (
    "plugx_", "chmx_", "pcbx_", "pclbx_", "phlx_", "psunx_", "potx_", "phsx_", "pzlx_", "pcslx_",
    "pcdx_", "bchcx_", "pssx_", "pwtx_", "pbgx_", "pisx_", "plhx_", "pspfx_", "amhlx_", "pcpx_",
    "prtx_", "pcrsx_", "pstmx_", "pcnbx_",
    "bchbx_", "bchnx_", "bchex_", "bchfx_", "bchrx_",
)

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
# Existing materials only, first choice first (each path checked under unreal/Content/ on this branch).
# A key with no loadable path stops the run before anything is destroyed (RULES checklist item 8).
MATS = {
    "stone": ["/Game/City/Plazas/M_PLZ_Stone", SF + "MI_SF_Stone"],
    "limestone": ["/Game/City/RealBuildings/M_RBT_Limestone"],
    "stonewhite": ["/Game/Bay/MI_Bay_StoneWhite", "/Game/City/Plazas/M_PLZ_White"],
    "white": ["/Game/City/RealBuildings/M_RBT_Render", "/Game/City/Plazas/M_PLZ_White"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete", SF + "MI_SF_Stone"],
    "granite": ["/Game/City/RealBuildings/M_RB_PathGranite", SF + "MI_SF_Stone"],
    "darkstone": ["/Game/City/RealBuildings/M_RB_DarkStone", "/Game/City/Plazas/M_PLZ_StoneDark"],
    "paint": ["/Game/City/Grid/MI_Grid_PaintWhite", "/Game/City/Plazas/M_PLZ_White"],
    "steel": [LX + "M_Lifex_BrushedSteel", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "black_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "glass": [SF + "MI_SF_Glass"],
    "warm": ["/Game/City/Shops/M_SHOP_WarmGlass", SF + "MI_SF_Glass"],
    "teal": ["/Game/City/Traffic/M_Traf_Paint_blue", LX + "M_Lifex_AwningTeal"],
    "navy": [LX + "M_Lifex_UmbNavy", LX + "M_Lifex_AwningTeal"],
    "cream": [LX + "M_Lifex_UmbCream"],
    "brass": [SF + "MI_SF_BrassGold", "/Game/City/Storefronts/M_SF_BrassGold"],
    "bulb": [LX + "M_Lifex_BulbWarm", "/Game/City/Signage/M_SGN_GlowWarm"],
    "glow": ["/Game/City/Signage/M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "sign": ["/Game/City/RealBuildings/M_RBT_PavilionGlow", "/Game/City/Signage/M_SGN_GlowWarm"],
    "bottle": ["/Game/City/Storefronts/M_SF_Bottle", SF + "MI_SF_PaleStone"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Stone"],
    "soil": [LX + "M_Lifex_Soil", "/Game/City/Plazas/M_PLZ_Soil"],
    "roof_dark": ["/Game/City/Rooftops/M_Roof_DarkMetal", "/Game/City/Rooftops/M_Roof_Grey"],
    "sled_red": ["/Game/City/Traffic/M_Traf_Paint_red"],
    "sled_blue": ["/Game/City/Traffic/M_Traf_Paint_blue"],
    "sled_green": ["/Game/City/Traffic/M_Traf_Paint_green"],
    "sled_yellow": ["/Game/City/Traffic/M_Traf_Paint_champagne"],
    "sled_white": ["/Game/City/Traffic/M_Traf_Paint_white"],
    "sled_navy": ["/Game/City/Traffic/M_Traf_Paint_navy"],
    "sled_graphite": ["/Game/City/Traffic/M_Traf_Paint_graphite"],
}
PALM = "/Game/Exterior/Props/SM_ext_palm"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"
NO_SHADOW = ("bulb", "glow", "sign", "glass", "warm")

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

LOG = []
COUNT = {}
RIDES = []               # (ride label, json dict) written at the end of a successful run
M = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
_CLEAR = [None]
_OTHER = []              # (label, x, y, radius) per instance of the other channel jobs
_SEQ = {"text": 0, "light": 0}


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(float(sx), float(sy), float(sz)))


def _n3(v):
    ln = math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2])
    if ln < 1e-9:
        return None
    return (v[0] / ln, v[1] / ln, v[2] / ln)


def vadd(p, d, s=1.0):
    return (p[0] + d[0] * s, p[1] + d[1] * s, p[2] + d[2] * s)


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


def beam_n_t(p, q, w, h, zn):
    """Transform for a box running p -> q whose local +z is the given normal zn (world vector).

    Used for the trough cheeks and the hut roof planes, where the cross-section has to tilt
    around the beam axis in a known world direction instead of trusting a roll sign."""
    dx, dy, dz = q[0] - p[0], q[1] - p[1], q[2] - p[2]
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    zn = _n3(zn)
    if ln < 1e-3 or zn is None:
        return None
    t = (dx / ln, dy / ln, dz / ln)
    rot = unreal.MathLibrary.make_rot_from_xz(unreal.Vector(*t), unreal.Vector(*zn))
    return unreal.Transform(unreal.Vector((p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0, (p[2] + q[2]) / 2.0),
                            rot, unreal.Vector(ln / 100.0, w / 100.0, h / 100.0))


def ism_actor(label, mesh, mat, transforms, shadow=True):
    if isinstance(mesh, str):
        mesh = unreal.load_asset(mesh)
    if mesh is None:
        raise RuntimeError("mesh for %s did not load" % label)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label if not label.startswith(P) else label)   # first: a palsx_ actor cleans up next run
    a.set_folder_path(FOLDER)
    so = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(
        parent_handle=root, new_class=unreal.InstancedStaticMeshComponent, blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(mesh)
    if mat is not None:
        comp.set_material(0, mat)
    for _m in comp.get_materials():                                   # Map Check: flag ISM use on the base material
        if _m is not None:
            mel.set_base_material_usage(_m.get_base_material(),
                                        unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


class Batch:
    """Queues instances by (part label, mesh, material key), plus signs, lights and ride marks."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []
        self.rides = []

    def _put(self, label, mesh, mk, t):
        if t is None:
            return
        if mk is not None and mk not in MATS:
            raise KeyError("material key %r is not in MATS" % (mk,))
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def beam(self, label, mk, p, q, w, h=None):
        self._put(label, CUBE, mk, beam_t(p, q, w, h))

    def beam_n(self, label, mk, p, q, w, h, zn):
        self._put(label, CUBE, mk, beam_n_t(p, q, w, h, zn))

    def panel(self, label, mk, centre, rot, sx, sy, sz):
        """A box at a world centre with an explicit rotator (pitched roof planes and battens)."""
        if min(sx, sy, sz) < 0.5:
            return
        t = unreal.Transform(unreal.Vector(*centre), rot,
                             unreal.Vector(sx / 100.0, sy / 100.0, sz / 100.0))
        self._put(label, CUBE, mk, t)

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        """A cylinder centred on x, y, z, its axis along local z before the turn."""
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, path, mk, x, y, z, yaw=0.0, s=1.0, sy=None, sz=None):
        self._put(label, path, mk, xform(x, y, z, yaw, 0.0, 0.0, s,
                                         s if sy is None else sy, s if sz is None else sz))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def ride(self, label, x, y, z):
        self.rides.append((label, x, y, z))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights
        self.rides += other.rides

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items(), key=lambda kv: (kv[0][0], kv[0][1], kv[0][2] or "")):
            shadow = not any(w in (mk or "") for w in NO_SHADOW)
            ism_actor("%s_%s" % (label, mk or "own"), mesh, M[mk] if mk is not None else None, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        for ri in self.rides:
            ride_mark_now(*ri)
        log("instanced %d pieces in %d actors; %d signs; %d lights; %d ride marks"
            % (n, len(self.q), len(self.texts), len(self.lights), len(self.rides)))
        self.q, self.texts, self.lights, self.rides = {}, [], [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (0 faces +x)."""
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", text)
    except Exception:  # noqa: BLE001
        c.set_text(text)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as ex:  # noqa: BLE001
        log("  text alignment not set for %s: %s" % (label, ex))
    try:
        if eal.does_asset_exist(TEXT_MAT):
            c.set_editor_property("text_material", unreal.load_asset(TEXT_MAT))
    except Exception as ex:  # noqa: BLE001
        log("  text material not set for %s: %s" % (label, ex))
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + "%s_%d" % (label, _SEQ["text"]))
    _SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
        return
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + "%s_%d" % (label, _SEQ["light"]))
    _SEQ["light"] += 1
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def ride_mark_now(label, x, y, z):
    """The WurkRide actor for job 290 (deferred to flush, so a failed build leaves no orphan)."""
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(x, y, z))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Rides")
    try:
        a.set_editor_property("tags", list(a.tags) + [unreal.Name("WurkRide")])
        log("  ride mark %s tagged WurkRide at (%.0f,%.0f,%.0f)" % (P + label, x, y, z))
    except Exception as ex:  # noqa: BLE001
        log("  ride mark %s at (%.0f,%.0f,%.0f) (tag not set: %s; find it by label)" % (P + label, x, y, z, ex))
    bump("ride marks")


def rel(ox, oy, yaw, lx, ly):
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward (downhill, +x at yaw 0), ly left, z up from oz.
    Parts take z0..z1 (heights above the frame) unless *c (a centre height)."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0,
                   self.yaw + yaw, pitch, roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def mesh(self, label, path, mk, lx, ly, z, s=1.0, dyaw=0.0):
        x, y = self.world(lx, ly)
        self.b.mesh(label, path, mk, x, y, self.oz + z, self.yaw + dyaw, s)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)

    def beam_local(self, label, mk, p, q, w, h=None):
        """A beam between local points p, q, each (lx, ly, z above the frame)."""
        x0, y0 = self.world(p[0], p[1])
        x1, y1 = self.world(q[0], q[1])
        self.b.beam(label, mk, (x0, y0, self.oz + p[2]), (x1, y1, self.oz + q[2]), w, h)

    def at3(self, lx, ly, lz):
        x, y = self.world(lx, ly)
        return (x, y, self.oz + lz)

    def aabb(self, lx0, lx1, ly0, ly1):
        pts = [self.world(lx, ly) for lx in (lx0, lx1) for ly in (ly0, ly1)]
        return (min(p[0] for p in pts), max(p[0] for p in pts),
                min(p[1] for p in pts), max(p[1] for p in pts))


def load_materials():
    """Existing materials only. A missing key stops the run before anything is destroyed."""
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
    for path in (PALM, SHRUB, TEXT_MAT):
        if not eal.does_asset_exist(path):
            raise RuntimeError("required asset missing: %s" % path)
    if unreal.load_asset(CUBE) is None or unreal.load_asset(CYL) is None \
            or unreal.load_asset(SPHERE) is None:
        raise RuntimeError("engine basic shapes did not load")
    log("materials: %d existing assets loaded, none created" % len(M))


def _ground(x, y):
    return _CLEAR[0].ground(x, y)


def dry(z):
    """True when a traced ground height is real dry land well over the water."""
    return z is not None and z > WATER_Z + 250.0


# ------------------------------------------------------------------ other jobs on these slopes
def scan_other_jobs():
    """Per-instance centres and radii of the earlier channel jobs (read-only). Approximate circles are
    enough for a keep-off test, and conservative: a big slab instance reads a little larger than it is."""
    out = []
    for a in ea.get_all_level_actors():
        label = a.get_actor_label()
        if not label.startswith(OTHER_PREFIXES):
            continue
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            try:
                if not c.is_visible():
                    continue
                sm = c.static_mesh
                if sm is None:
                    continue
                bb = sm.get_bounding_box()
                rad = 0.5 * math.sqrt((bb.max.x - bb.min.x) ** 2 + (bb.max.y - bb.min.y) ** 2
                                      + (bb.max.z - bb.min.z) ** 2)
                if isinstance(c, unreal.InstancedStaticMeshComponent):
                    for i in range(c.get_instance_count()):
                        t = c.get_instance_transform(i, True)
                        p = t.translation
                        sc = max(abs(t.scale3d.x), abs(t.scale3d.y), abs(t.scale3d.z), 1e-3)
                        out.append((label, float(p.x), float(p.y), rad * sc))
                else:
                    o, e = unreal.SystemLibrary.get_component_bounds(c)[:2]
                    out.append((label, float(o.x), float(o.y), max(float(e.x), float(e.y), float(e.z))))
            except Exception as ex:  # noqa: BLE001 -- one unreadable component must not stop the run
                log("  other-jobs scan: skipped a component of %s (%s)" % (label, ex))
                continue
    _OTHER.extend(out)
    log("other channel jobs: %d piece instances scanned for the keep-off test" % len(out))


def near_other_job(ax0, ax1, ay0, ay1):
    """Label of another job's piece within KEEP_OFF of the box, or None."""
    for label, x, y, r in _OTHER:
        if x < ax0 - KEEP_OFF - r or x > ax1 + KEEP_OFF + r or y < ay0 - KEEP_OFF - r or y > ay1 + KEEP_OFF + r:
            continue
        dx = max(ax0 - x, 0.0, x - ax1)
        dy = max(ay0 - y, 0.0, y - ay1)
        if math.hypot(dx, dy) - r < KEEP_OFF:
            return label
    return None


# ------------------------------------------------------------------ trough centreline
def centreline(drop):
    """Sampled trough centreline [(lx, ly, z_rel, heading_deg)] from CTRL by Catmull-Rom, with an
    engineered grade profile: weight rises from 0 at the launch to full by 18% of the run, holds,
    then eases to 0 over the last 22% into the run-out. z_rel falls monotonically from 0 to -drop."""
    pts = []
    n = len(CTRL)
    for s in range(n - 1):
        p0 = CTRL[max(0, s - 1)]
        p1 = CTRL[s]
        p2 = CTRL[s + 1]
        p3 = CTRL[min(n - 1, s + 2)]
        for k in range(SUBDIV):
            t = k / float(SUBDIV)
            t2, t3 = t * t, t * t * t
            lx = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2
                        + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            ly = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2
                        + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            pts.append((lx, ly))
    pts.append(CTRL[-1])
    cum = [0.0]
    for a, c in zip(pts, pts[1:]):
        cum.append(cum[-1] + math.hypot(c[0] - a[0], c[1] - a[1]))
    total = cum[-1] or 1.0
    weights = []
    for d in cum:
        t = d / total
        weights.append(max(0.0, min(1.0, t / 0.18, (1.0 - t) / 0.22)))
    integ = [0.0]
    for i in range(1, len(pts)):
        integ.append(integ[-1] + 0.5 * (weights[i - 1] + weights[i]) * (cum[i] - cum[i - 1]))
    out = []
    for i, (lx, ly) in enumerate(pts):
        a = pts[max(0, i - 1)]
        c = pts[min(len(pts) - 1, i + 1)]
        head = math.degrees(math.atan2(c[1] - a[1], c[0] - a[0]))
        out.append((lx, ly, -drop * integ[i] / integ[-1], head))
    return out


def off_point(samp, off):
    """Local (lx, ly) of a centreline sample offset `off` cm to its left (perp of heading)."""
    lx, ly, _z, head = samp
    r = math.radians(head)
    return (lx - math.sin(r) * off, ly + math.cos(r) * off)


def ang_diff(a, b):
    return abs((a - b + 180.0) % 360.0 - 180.0)


# ------------------------------------------------------------------ site search
def candidates():
    """(x, y, yaw, side, off, radius, label) on both channel slopes. yaw faces the channel centreline
    at the same radius (the luge_track / cliff-bars convention)."""
    out = []
    ax, ay = math.cos(math.radians(HC)), math.sin(math.radians(HC))
    for side in (-1.0, 1.0):
        for off in CAND_OFFS:
            for r in CAND_RADII:
                a = math.radians(HC + side * off)
                x, y = r * math.cos(a), r * math.sin(a)
                yaw = math.degrees(math.atan2(ay * r - y, ax * r - x))
                out.append((x, y, yaw, side, off, r, "channel r%.0f off%+.0f" % (r, side * off)))
    return out


def rect_aabb(x, y, yaw, lx0, lx1, ly0, ly1):
    pts = [rel(x, y, yaw, lx, ly) for lx in (lx0, lx1) for ly in (ly0, ly1)]
    return (min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts))


def pad_samples(clear, x, y, yaw, lx0, lx1, ly0, ly1, nx=3, ny=3):
    """Traced grounds over a pad rect, or None when any sample is not dry land."""
    zs = []
    for i in range(nx):
        lx = lx0 + (lx1 - lx0) * (i / float(nx - 1) if nx > 1 else 0.5)
        for j in range(ny):
            ly = ly0 + (ly1 - ly0) * (j / float(ny - 1) if ny > 1 else 0.5)
            wx, wy = rel(x, y, yaw, lx, ly)
            z = clear.ground(wx, wy)
            if not dry(z):
                return None
            zs.append(z)
    return zs


def evaluate(clear, cand):
    """Full site test for one candidate. Returns a plan dict, or None (skip reason logged)."""
    x, y, yaw, side, off, r, label = cand
    f = Frame(None, x, y, 0.0, yaw)
    # Semantic guards at the facility corners: River Walk keep-out and the port search box.
    probes = [f.world(lx, ly) for lx in (TOP_LX0, BOT_LX1) for ly in (-3600.0, 3600.0)]
    probes.append((x, y))
    for (px, py) in probes:
        if RWK.rw_keepout(px, py):
            log("skip %s at (%.0f, %.0f): inside the River Walk keep-out" % (label, x, y))
            return None
        if PORT_BOX[0] <= px <= PORT_BOX[1] and PORT_BOX[2] <= py <= PORT_BOX[3]:
            log("skip %s at (%.0f, %.0f): inside the port search box" % (label, x, y))
            return None
    # Boat-lane guard: the run-out end and the bottom lift station stay outside the shipping cut.
    for (gx, gy) in (f.world(19200.0, 0.0), f.world(LIFT_BOT[0], LIFT_BOT[1])):
        if ang_diff(math.degrees(math.atan2(gy, gx)), HC) < LANE_EXCL:
            log("skip %s at (%.0f, %.0f): run-out end heading is inside the shipping lane" % (label, x, y))
            return None
    # Pads: dry everywhere, range the foundations can step into.
    top_zs = pad_samples(clear, x, y, yaw, TOP_LX0, TOP_LX1, -TOP_LY, TOP_LY, nx=5, ny=3)
    if top_zs is None:
        log("skip %s at (%.0f, %.0f): no dry ground over the top terrace" % (label, x, y))
        return None
    if max(top_zs) - min(top_zs) > MAX_TOP_RANGE:
        log("skip %s at (%.0f, %.0f): top terrace ground range %.0f cm, too steep to found"
            % (label, x, y, max(top_zs) - min(top_zs)))
        return None
    bot_zs = pad_samples(clear, x, y, yaw, BOT_LX0, BOT_LX1, -BOT_LY, BOT_LY, nx=4, ny=3)
    if bot_zs is None:
        log("skip %s at (%.0f, %.0f): no dry ground over the run-out plaza" % (label, x, y))
        return None
    if max(bot_zs) - min(bot_zs) > 700.0:
        log("skip %s at (%.0f, %.0f): run-out ground range %.0f cm, too steep"
            % (label, x, y, max(bot_zs) - min(bot_zs)))
        return None
    top_top = max(top_zs) + 15.0
    bot_top = max(bot_zs) + 15.0
    gdrop = top_top - bot_top
    if not MIN_DROP <= gdrop <= MAX_DROP:
        log("skip %s at (%.0f, %.0f): top-to-bottom drop %.0f cm outside %.0f..%.0f"
            % (label, x, y, gdrop, MIN_DROP, MAX_DROP))
        return None
    drop = gdrop - 15.0
    samps = centreline(drop)
    # Track ground: dry under every sample, never bulging through the trough, posts sized.
    grounds = []
    for (lx, ly, zr, _h) in samps:
        wx, wy = f.world(lx, ly)
        gz = clear.ground(wx, wy)
        if not dry(gz):
            log("skip %s at (%.0f, %.0f): no dry ground under the track at lx %.0f" % (label, x, y, lx))
            return None
        tz = top_top + zr + TRACK_LIFT
        if gz > tz + 30.0:
            log("skip %s at (%.0f, %.0f): ground %.0f pokes through the trough (%.0f) at lx %.0f"
                % (label, x, y, gz, tz, lx))
            return None
        if tz - gz > MAX_POST:
            log("skip %s at (%.0f, %.0f): support post %.0f cm too tall at lx %.0f" % (label, x, y, tz - gz, lx))
            return None
        grounds.append(gz)
    # Post feet (every second sample, both sides) and the lift stations.
    for i, samp in enumerate(samps):
        if i % 2:
            continue
        for off2 in (-60.0, 60.0):
            wx, wy = f.world(*off_point(samp, off2))
            if not dry(clear.ground(wx, wy)):
                log("skip %s at (%.0f, %.0f): no dry ground at a post foot near lx %.0f" % (label, x, y, samp[0]))
                return None
    st_top_zs = pad_samples(clear, x, y, yaw, ST_TOP[0], ST_TOP[1], ST_TOP[2], ST_TOP[3], nx=4, ny=3)
    st_bot_zs = pad_samples(clear, x, y, yaw, ST_BOT[0], ST_BOT[1], ST_BOT[2], ST_BOT[3], nx=4, ny=3)
    if st_top_zs is None or st_bot_zs is None:
        log("skip %s at (%.0f, %.0f): no dry ground under a lift station" % (label, x, y))
        return None
    if max(st_top_zs) - min(st_top_zs) > MAX_ST_RANGE or max(st_bot_zs) - min(st_bot_zs) > MAX_ST_RANGE:
        log("skip %s at (%.0f, %.0f): lift station ground too steep to found" % (label, x, y))
        return None
    st_top_top = max(st_top_zs) + 15.0
    st_bot_top = max(st_bot_zs) + 15.0
    # Cable line: towers traced to the ground (centre and both legs). The cable profile is piecewise
    # (station -> tower -> tower -> station, sagging between) and a tower may raise its cable point
    # over a knoll: cz is the straight station-to-station line raised so the saddle top (cz + 102)
    # sits at least 950 cm over the tower's ground, and at most 4000 cm over it.
    cable_top = st_top_top + 540.0
    cable_bot = st_bot_top + 540.0
    tower_info = []
    for tlx in TOWER_LX:
        t = (tlx - LIFT_TOP[0]) / (LIFT_BOT[0] - LIFT_TOP[0])
        cz_line = cable_top + (cable_bot - cable_top) * t
        wx, wy = f.world(tlx, LIFT_LY)
        gz = clear.ground(wx, wy)
        leg_zs = []
        for loff in (-320.0, 320.0):
            lx2, ly2 = f.world(tlx, LIFT_LY + loff)
            gz_leg = clear.ground(lx2, ly2)
            if not dry(gz_leg):
                log("skip %s at (%.0f, %.0f): lift tower at lx %.0f has no dry footing" % (label, x, y, tlx))
                return None
            leg_zs.append(gz_leg)
        if not dry(gz):
            log("skip %s at (%.0f, %.0f): lift tower at lx %.0f has no dry footing" % (label, x, y, tlx))
            return None
        if max(leg_zs) - min(leg_zs) > 600.0:
            log("skip %s at (%.0f, %.0f): lift tower legs at lx %.0f stand on ground %.0f cm apart in height"
                % (label, x, y, tlx, max(leg_zs) - min(leg_zs)))
            return None
        cz = max(cz_line, gz + 848.0)
        if cz - gz > 4000.0:
            log("skip %s at (%.0f, %.0f): lift tower at lx %.0f would be %.0f cm tall" % (label, x, y, tlx, cz - gz))
            return None
        tower_info.append((tlx, cz, gz, leg_zs[0], leg_zs[1]))
    profile_nodes = [(LIFT_TOP[0], cable_top)] + [(tlx, cz + 102.0) for (tlx, cz, _g, _a, _b) in tower_info] \
        + [(LIFT_BOT[0], cable_bot)]

    def profile_z(lx):
        for a, c in zip(profile_nodes, profile_nodes[1:]):
            if a[0] - 1.0 <= lx <= c[0] + 1.0:
                u = (lx - a[0]) / max(1.0, c[0] - a[0])
                sag = min(0.015 * abs(c[0] - a[0]), 150.0) * 4.0 * u * (1.0 - u)
                return a[1] + (c[1] - a[1]) * u - sag
        return profile_nodes[-1][1]

    for i in range(13):
        lx = LIFT_TOP[0] + (LIFT_BOT[0] - LIFT_TOP[0]) * (i / 12.0)
        wx, wy = f.world(lx, LIFT_LY)
        gz = clear.ground(wx, wy)
        if not dry(gz):
            log("skip %s at (%.0f, %.0f): no dry ground under the lift line at lx %.0f" % (label, x, y, lx))
            return None
        if profile_z(lx) - gz < 550.0:
            log("skip %s at (%.0f, %.0f): lift cable only %.0f cm over the ground at lx %.0f"
                % (label, x, y, profile_z(lx) - gz, lx))
            return None
    # Keep-off from earlier jobs over the whole facility footprint.
    fac = [rect_aabb(x, y, yaw, TOP_LX0, TOP_LX1, -TOP_LY, TOP_LY),
           rect_aabb(x, y, yaw, BOT_LX0, BOT_LX1, -BOT_LY, BOT_LY),
           rect_aabb(x, y, yaw, ST_TOP[0], ST_TOP[1], ST_TOP[2], ST_TOP[3]),
           rect_aabb(x, y, yaw, ST_BOT[0], ST_BOT[1], ST_BOT[2], ST_BOT[3]),
           rect_aabb(x, y, yaw, TOP_LX0, BOT_LX1, -3600.0, 3600.0)]
    ax0 = min(r_[0] for r_ in fac)
    ax1 = max(r_[1] for r_ in fac)
    ay0 = min(r_[2] for r_ in fac)
    ay1 = max(r_[3] for r_ in fac)
    near = near_other_job(ax0, ax1, ay0, ay1)
    if near:
        log("skip %s at (%.0f, %.0f): %s is within %.0f cm of another job" % (label, x, y, near, KEEP_OFF))
        return None
    # Clearance boxes: top pad/hut, stations, plaza/kiosk, track samples, towers, cable corridor.
    boxes = []

    def add_box(lx0, lx1, ly0, ly1, z0, z1, what, margin=MARGIN):
        bx0, bx1, by0, by1 = rect_aabb(x, y, yaw, lx0, lx1, ly0, ly1)
        boxes.append((bx0, bx1, by0, by1, z0, z1, what, margin))

    add_box(TOP_LX0, TOP_LX1, -TOP_LY, TOP_LY, min(top_zs) - 200.0, top_top + 1050.0, "top terrace and hut cafe")
    add_box(ST_TOP[0], ST_TOP[1], ST_TOP[2], ST_TOP[3], min(st_top_zs) - 200.0, st_top_top + 760.0, "top lift station")
    add_box(BOT_LX0, BOT_LX1, -BOT_LY, BOT_LY, min(bot_zs) - 200.0, bot_top + 600.0, "run-out plaza and kiosk")
    add_box(ST_BOT[0], ST_BOT[1], ST_BOT[2], ST_BOT[3], min(st_bot_zs) - 200.0, st_bot_top + 760.0, "bottom lift station")
    for i, samp in enumerate(samps):
        if i % 3:
            continue
        wx, wy = f.world(samp[0], samp[1])
        tz = top_top + samp[2] + TRACK_LIFT
        boxes.append((wx - 1050.0, wx + 1050.0, wy - 1050.0, wy + 1050.0,
                      min(grounds[i], tz) - 150.0, tz + 320.0, "track at lx %.0f" % samp[0], MARGIN))
    for (tlx, cz, gz, _a, _b) in tower_info:
        wx, wy = f.world(tlx, LIFT_LY)
        boxes.append((wx - 550.0, wx + 550.0, wy - 700.0, wy + 700.0, gz - 150.0, cz + 300.0,
                      "lift tower lx %.0f" % tlx, MARGIN))
    for i in range(13):
        lx = LIFT_TOP[0] + (LIFT_BOT[0] - LIFT_TOP[0]) * (i / 12.0)
        cz = profile_z(lx)
        wx, wy = f.world(lx, LIFT_LY)
        boxes.append((wx - 650.0, wx + 650.0, wy - 650.0, wy + 650.0, cz - 650.0, cz + 650.0,
                      "lift cable", 0.0))
    for (bx0, bx1, by0, by1, bz0, bz1, what, margin) in boxes:
        if not clear.is_clear(bx0, bx1, by0, by1, bz0, bz1, margin=margin,
                              what="%s %s" % (label, what)):
            return None
    return {"x": x, "y": y, "yaw": yaw, "label": label, "side": side, "off": off, "radius": r,
            "top_top": top_top, "bot_top": bot_top, "st_top_top": st_top_top, "st_bot_top": st_bot_top,
            "top_min": min(top_zs), "bot_min": min(bot_zs),
            "st_top_min": min(st_top_zs), "st_bot_min": min(st_bot_zs),
            "drop": drop, "samps": samps, "grounds": grounds, "towers": tower_info,
            "cable_top": cable_top, "cable_bot": cable_bot, "boxes": boxes}


# ------------------------------------------------------------------ shared builders
def planter_palm(f, tag, lx, ly, z0, s=0.9, palm=True):
    """A stone planter with soil and a real palm (or shrub) mesh on it. z0 is the surface it stands on."""
    f.cyl(tag + "_pot", "planter", lx, ly, z0, z0 + 58.0, 92.0)
    f.cyl(tag + "_rim", "stonewhite", lx, ly, z0 + 52.0, z0 + 60.0, 95.0)
    f.cyl(tag + "_soil", "soil", lx, ly, z0 + 52.0, z0 + 58.0, 84.0)
    if palm:
        f.mesh(tag + "_palm", PALM, None, lx, ly, z0 + 56.0, s=s,
               dyaw=float((int(lx * 3) + int(ly * 7)) % 360))
    else:
        f.mesh(tag + "_shrub", SHRUB, None, lx, ly, z0 + 54.0, s=0.8,
               dyaw=float((int(lx * 5) + int(ly * 11)) % 360))
    bump("planters")


def lantern(f, tag, lx, ly, z0):
    """A black lamp post with a warm emissive globe (the point lights do the actual lighting)."""
    f.cyl(tag + "_base", "black_metal", lx, ly, z0, z0 + 3.0, 13.0)
    f.cyl(tag + "_post", "black_metal", lx, ly, z0 + 3.0, z0 + 235.0, 2.8)
    f.cyl(tag + "_collar", "steel", lx, ly, z0 + 228.0, z0 + 233.0, 4.2)
    f.ell(tag + "_globe", "bulb", lx, ly, z0 + 244.0, 6.0, 6.0, 8.5)
    f.cyl(tag + "_cap", "black_metal", lx, ly, z0 + 250.0, z0 + 252.0, 5.5)
    bump("lanterns")


def cafe_table(f, tag, lx, ly, z0, facing_yaw=0.0):
    """A round cafe table with four chairs, no parasol (inside the hut and on its terrace)."""
    f.cyl(tag + "_top", "stonewhite", lx, ly, z0 + 72.0, z0 + 78.0, 62.0)
    f.cyl(tag + "_post", "black_metal", lx, ly, z0, z0 + 72.0, 5.0)
    f.cyl(tag + "_foot", "black_metal", lx, ly, z0, z0 + 6.0, 30.0)
    for k in range(4):
        a = facing_yaw + 45.0 + k * 90.0
        cf = f.sub(lx, ly, a, z=z0).sub(108.0, 0.0, 180.0)
        cf.box(tag + "_chair_seat", "cream", 0.0, 0.0, 44.0, 50.0, 46.0, 44.0)
        cf.box(tag + "_chair_back", "cream", -21.0, 0.0, 50.0, 92.0, 5.0, 44.0)
        for sx in (-18.0, 18.0):
            for sy in (-18.0, 18.0):
                cf.cyl(tag + "_chair_leg", "black_metal", sx, sy, -2.0, 44.0, 2.2)
    bump("cafe tables")


def dining_set(f, tag, lx, ly, z0, facing_yaw=0.0):
    """A cafe table with four chairs and a parasol pole through it (outdoors)."""
    cafe_table(f, tag, lx, ly, z0, facing_yaw)
    f.cyl(tag + "_pole", "black_metal", lx, ly, z0 + 78.0, z0 + 252.0, 2.6)
    f.ell(tag + "_canopy", "cream", lx, ly, z0 + 256.0, 118.0, 118.0, 34.0)
    f.cyl(tag + "_finial", "brass", lx, ly, z0 + 286.0, z0 + 298.0, 4.0)
    bump("dining sets")


def sofa(f, tag, lx, ly, z0, yaw=0.0):
    """A low lounge sofa facing local +lx of its sub-frame: base, back on the -lx side, cushions, pillows."""
    sf = f.sub(lx, ly, yaw, z=z0)
    sf.box(tag + "_base", "concrete", 0.0, 0.0, 0.0, 42.0, 84.0, 220.0)
    sf.box(tag + "_back", "concrete", -33.0, 0.0, 42.0, 102.0, 18.0, 220.0)
    sf.box(tag + "_cushion", "cream", 4.0, 0.0, 42.0, 60.0, 70.0, 196.0)
    sf.box(tag + "_pillow", "navy", -14.0, -52.0, 60.0, 84.0, 26.0, 70.0)
    sf.box(tag + "_pillow_b", "cream", -14.0, 52.0, 60.0, 84.0, 26.0, 60.0)
    bump("sofas")


def bench(f, tag, lx, ly, z0, yaw=0.0):
    """A stone bench facing local +lx of its sub-frame (seat length along local ly)."""
    bf = f.sub(lx, ly, yaw, z=z0)
    bf.box(tag + "_seat", "concrete", 0.0, 0.0, 42.0, 50.0, 52.0, 210.0)
    bf.box(tag + "_back", "concrete", -24.0, 0.0, 62.0, 96.0, 10.0, 210.0)
    for sy in (-88.0, 88.0):
        bf.box(tag + "_leg", "black_metal", 0.0, sy, 0.0, 42.0, 48.0, 10.0)
    bump("benches")


def bar_run(f, tag, cx_lx, cy_ly, z0, length=1300.0, back_lx=None):
    """A cafe bar: stone counter with a lit strip, back-bar shelves with bottles, stools.
    The bar runs along ly (counter facing +lx); the barkeep side is -lx of it. back_lx is the
    back-bar wall x in the same frame (local lx values). z0 is the floor it stands on."""
    f.box(tag + "_counter", "limestone", cx_lx, cy_ly, z0, z0 + 105.0, 110.0, length)
    f.box(tag + "_top", "stonewhite", cx_lx, cy_ly, z0 + 105.0, z0 + 113.0, 148.0, length + 60.0)
    f.box(tag + "_strip", "bulb", cx_lx + 56.0, cy_ly, z0 + 66.0, z0 + 84.0, 5.0, length - 80.0)
    f.box(tag + "_footrail", "brass", cx_lx + 58.0, cy_ly, z0 + 18.0, z0 + 24.0, 6.0, length - 60.0)
    if back_lx is not None:
        f.box(tag + "_backwall", "black", back_lx, cy_ly, z0, z0 + 265.0, 24.0, length)
        for dz in (132.0, 202.0):
            f.box(tag + "_shelf", "warm", back_lx + 34.0, cy_ly, z0 + dz, z0 + dz + 6.0, 52.0, length - 60.0)
            for k in range(11):
                ly = cy_ly - length / 2.0 + 70.0 + k * (length - 140.0) / 10.0
                mk = "bottle" if k % 3 else "glass"
                f.cyl(tag + "_bottle", mk, back_lx + 34.0, ly, z0 + dz + 6.0, z0 + dz + 32.0, 5.0)
                f.cyl(tag + "_neck", mk, back_lx + 34.0, ly, z0 + dz + 32.0, z0 + dz + 42.0, 2.0)
    for k in range(5):
        ly = cy_ly - length / 2.0 + 140.0 + k * (length - 280.0) / 4.0
        f.cyl(tag + "_stool_seat", "navy", cx_lx + 150.0, ly, z0 + 62.0, z0 + 71.0, 24.0)
        f.cyl(tag + "_stool_leg", "steel", cx_lx + 150.0, ly, z0, z0 + 62.0, 4.0)
        f.cyl(tag + "_stool_ring", "steel", cx_lx + 150.0, ly, z0 + 22.0, z0 + 26.0, 17.0)
    bump("bars")


def build_sled(f, tag, lx, ly, z0, yaw_deg, paint):
    """One parked alpine sled facing local +x of its sub-frame (no rider: no people).
    A trough sled: low pan on runners, upturned nose, seat and backrest, centre brake lever.
    z0 is the surface the runners stand on, in the parent frame."""
    lf = f.sub(lx, ly, yaw_deg, z=z0)
    lf.boxc(tag + "_pan", "black", 0.0, 0.0, 11.0, 150.0, 58.0, 10.0)
    for s in (-1.0, 1.0):
        lf.boxc(tag + "_runner", "steel", 0.0, s * 20.0, 3.0, 142.0, 6.0, 6.0)
    lf.boxc(tag + "_nose", paint, 80.0, 0.0, 24.0, 58.0, 52.0, 9.0, pitch=26.0)
    lf.boxc(tag + "_seat", "black", -22.0, 0.0, 23.0, 88.0, 52.0, 13.0)
    lf.boxc(tag + "_back", paint, -72.0, 0.0, 52.0, 12.0, 54.0, 60.0, pitch=-10.0)
    for s in (-1.0, 1.0):
        lf.boxc(tag + "_pod", paint, -6.0, s * 35.0, 20.0, 118.0, 10.0, 17.0)
    lf.boxc(tag + "_lever", "steel", 30.0, 0.0, 40.0, 8.0, 8.0, 54.0, pitch=-16.0)
    lf.boxc(tag + "_grip", "black", 22.0, 0.0, 64.0, 34.0, 10.0, 9.0, pitch=-16.0)
    lf.boxc(tag + "_footbar", "steel", 64.0, 0.0, 19.0, 8.0, 48.0, 8.0)
    bump("sleds", 1)


def sled_rack(f, tag, lx, ly, z0, yaw_deg, paints):
    """A low steel rack with sleds parked on it, facing local +lx of the rack frame."""
    rf = f.sub(lx, ly, yaw_deg, z=z0)
    for sx in (-70.0, 70.0):
        for sy in (-120.0, 120.0):
            rf.box(tag + "_leg", "black_metal", sx, sy, 0.0, 95.0, 10.0, 10.0)
    for sy in (-120.0, 0.0, 120.0):
        rf.box(tag + "_bar", "steel", 0.0, sy, 88.0, 96.0, 190.0, 10.0)
    for k, paint in enumerate(paints):
        build_sled(rf, tag + "_%d" % k, 0.0, -80.0 + k * 80.0, 96.0, 0.0, paint)
    bump("sled racks")


# ------------------------------------------------------------------ the hut cafe
def build_hut(f):
    """The ALPINE HUT CAFE on the top terrace: render and stone walls, pitched slate roof,
    glazed front bays either side of an open doorway (glass door ajar), bar, fireplace, tables.
    f.oz is the terrace pad top; hut centre (-1400, -850), front face toward +lx."""
    hx, hy = -1400.0, -850.0
    half_d, half_w = 950.0, 1150.0          # hut half depth (lx) and half width (ly)
    floor_z, wall_top = 21.0, 321.0
    # floor slab and front terrace deck (both sit on the pad cap at z 3)
    f.box("hut_floor", "stone", hx, hy, 3.0, floor_z, 2050.0, 2450.0)
    f.box("terrace_deck", "granite", hx + half_d + 400.0, hy, 3.0, 15.0, 800.0, 2450.0)
    f.box("terrace_step", "granite", hx + half_d + 830.0, hy, 3.0, 9.0, 60.0, 2000.0)
    # walls: back and sides solid, skirting strips proud at the base
    f.box("hut_wall_back", "white", hx - half_d + 12.0, hy, floor_z, wall_top, 24.0, 2 * half_w)
    for s in (-1.0, 1.0):
        f.box("hut_wall_side", "limestone", hx, hy + s * (half_w - 12.0), floor_z, wall_top, 2 * half_d, 24.0)
        f.box("hut_skirt", "darkstone", hx, hy + s * (half_w + 4.0), floor_z, floor_z + 48.0, 2 * half_d, 8.0)
    f.box("hut_skirt_b", "darkstone", hx - half_d - 4.0, hy, floor_z, floor_z + 48.0, 8.0, 2 * half_w)
    # applied side and back windows: black frame just off the wall, glass proud of the frame
    for s in (-1.0, 1.0):
        for wx_off in (-450.0, 450.0):
            f.box("hut_win_frame", "black", hx + wx_off, hy + s * (half_w + 7.0), 135.0, 245.0, 300.0, 12.0)
            f.box("hut_win_glass", "glass", hx + wx_off, hy + s * (half_w + 15.0), 145.0, 235.0, 272.0, 4.0)
    f.box("hut_win_frame_b", "black", hx - half_d - 7.0, hy - 500.0, 150.0, 240.0, 12.0, 220.0)
    f.box("hut_win_glass_b", "glass", hx - half_d - 15.0, hy - 500.0, 158.0, 232.0, 4.0, 192.0)
    # front: black posts, header with the sign, glazed side bays, open centre doorway with a door ajar
    fx = hx + half_d
    for py in (-half_w, -370.0, 370.0, half_w):
        f.box("hut_post", "black_metal", fx + 12.0, hy + py, floor_z, wall_top, 36.0, 28.0)
    f.box("hut_header", "black", fx + 12.0, hy, 255.0, wall_top, 30.0, 2 * half_w + 40.0)
    f.text("hut_sign", "ALPINE HUT CAFE", fx + 30.0, hy, 288.0, 44.0, (255, 238, 205), yaw=0.0)
    for s in (-1.0, 1.0):
        cy = hy + s * 760.0
        f.box("hut_sill", "black_metal", fx + 12.0, cy, floor_z, floor_z + 34.0, 28.0, 780.0)
        f.box("hut_glass_front", "glass", fx + 12.0, cy, floor_z + 36.0, 253.0, 5.0, 780.0)
        f.box("hut_mullion", "black_metal", fx + 12.0, cy, floor_z + 36.0, 253.0, 16.0, 14.0)
    df = f.sub(fx + 12.0, hy - 370.0, 48.0, z=floor_z)
    df.box("hut_door_glass", "glass", 0.0, 185.0, 34.0, 214.0, 5.0, 370.0)
    df.box("hut_door_rail_t", "black_metal", 0.0, 185.0, 214.0, 228.0, 10.0, 380.0)
    df.box("hut_door_rail_b", "black_metal", 0.0, 185.0, 20.0, 34.0, 10.0, 380.0)
    df.cyl("hut_door_handle", "steel", 0.0, 340.0, 80.0, 142.0, 3.0)
    bump("hut cafes", 1)
    # pitched roof: ridge along ly, front slope over the terrace, back slope short. Panels are
    # placed by explicit world axes (make_rot_from_xz) so the slope directions are exact.
    pitch_a = math.radians(27.0)
    tan_a, cos_a, sin_a = math.tan(pitch_a), math.cos(pitch_a), math.sin(pitch_a)
    ridge_z = wall_top + half_d * tan_a
    front_run, back_run = half_d + 90.0, half_d + 70.0     # eaves overhang the walls by 0.9 / 0.7 m
    front_len, back_len = front_run / cos_a, back_run / cos_a
    rw = math.radians(f.yaw)
    F = (math.cos(rw), math.sin(rw), 0.0)
    L = (-math.sin(rw), math.cos(rw), 0.0)
    Df = (F[0] * cos_a, F[1] * cos_a, -sin_a)               # down the front slope (+lx, descending)
    Nf = (F[0] * sin_a, F[1] * sin_a, cos_a)                # front roof normal
    Db = (-F[0] * cos_a, -F[1] * cos_a, -sin_a)             # down the back slope (-lx, descending)
    Nb = (-F[0] * sin_a, -F[1] * sin_a, cos_a)              # back roof normal
    ridge_mid = f.at3(hx, hy, ridge_z)
    rot_f = unreal.MathLibrary.make_rot_from_xz(unreal.Vector(*L), unreal.Vector(*Nf))
    rot_b = unreal.MathLibrary.make_rot_from_xz(unreal.Vector(*L), unreal.Vector(*Nb))
    roof_w = 2 * half_w + 180.0
    c_front = vadd(vadd(ridge_mid, Df, front_len / 2.0), Nf, 8.0)
    c_back = vadd(vadd(ridge_mid, Db, back_len / 2.0), Nb, 8.0)
    f.b.panel("hut_roof_front", "roof_dark", c_front, rot_f, roof_w, front_len, 16.0)
    f.b.panel("hut_roof_back", "roof_dark", c_back, rot_b, roof_w, back_len, 16.0)
    for frac in (0.35, 0.7):                           # horizontal course battens on both slopes
        f.b.panel("hut_batten_f", "black_metal", vadd(vadd(ridge_mid, Df, front_len * frac), Nf, 18.5),
                  rot_f, roof_w - 30.0, 16.0, 7.0)
        f.b.panel("hut_batten_b", "black_metal", vadd(vadd(ridge_mid, Db, back_len * frac), Nb, 18.5),
                  rot_b, roof_w - 30.0, 16.0, 7.0)
    f.b.beam("hut_ridge_cap", "black_metal", vadd(ridge_mid, L, -(half_w + 90.0)), vadd(ridge_mid, L, half_w + 90.0),
             40.0, 16.0)
    for s in (-1.0, 1.0):                              # bargeboards down both gable edges
        rp = vadd(vadd(ridge_mid, L, s * (half_w + 90.0)), Nf, 20.0)
        f.b.beam("hut_barge_f", "black_metal", rp, vadd(rp, Df, front_len), 30.0, 10.0)
        rp2 = vadd(vadd(ridge_mid, L, s * (half_w + 90.0)), Nb, 20.0)
        f.b.beam("hut_barge_b", "black_metal", rp2, vadd(rp2, Db, back_len), 30.0, 10.0)
    # stepped gable infill under the roof at both ly ends (width set by the band top, so no
    # corner pokes through the slope; the bargeboards close the sawtooth edge)
    band_h = (ridge_z - wall_top) / 8.0
    for s in (-1.0, 1.0):
        for k in range(8):
            z0 = wall_top + k * band_h
            z1 = z0 + band_h - 3.0
            dx = (ridge_z - (z0 + band_h)) / tan_a - 12.0
            if dx < 40.0:
                continue
            f.box("hut_gable", "white", hx, hy + s * (half_w - 12.0), z0, z1, 2 * dx, 24.0)
        # king post closing the last step of the gable up to the ridge (top embedded in the roof slab)
        f.box("hut_gable_king", "white", hx, hy + s * (half_w - 12.0), wall_top + 7 * band_h - 3.0, ridge_z, 60.0, 24.0)
    # stone chimney through the back slope, with cap and pot
    f.box("hut_chimney", "darkstone", hx - 820.0, hy + 500.0, floor_z, ridge_z + 140.0, 240.0, 240.0)
    f.box("hut_chimney_cap", "darkstone", hx - 820.0, hy + 500.0, ridge_z + 140.0, ridge_z + 168.0, 310.0, 310.0)
    f.cyl("hut_chimney_pot", "black_metal", hx - 820.0, hy + 500.0, ridge_z + 168.0, ridge_z + 238.0, 48.0)
    # interior: bar along the back wall (left half), fireplace (right half), sofa, table, pendants
    bar_run(f, "hut_bar", hx - 620.0, hy - 450.0, floor_z, length=1150.0, back_lx=hx - 905.0)
    f.box("hut_fireplace", "darkstone", hx - 800.0, hy + 500.0, floor_z, 185.0, 260.0, 520.0)
    f.box("hut_firebox", "black", hx - 800.0 + 132.0, hy + 500.0, 58.0, 138.0, 8.0, 300.0)
    f.box("hut_fire_glow", "bulb", hx - 800.0 + 138.0, hy + 500.0, 72.0, 96.0, 4.0, 130.0)
    f.box("hut_mantel", "black_metal", hx - 800.0 + 140.0, hy + 500.0, 185.0, 203.0, 22.0, 560.0)
    for k, yaw2 in enumerate((-14.0, 0.0, 14.0)):
        lf2 = f.sub(hx - 680.0, hy + 440.0 + k * 55.0, yaw2, z=floor_z)
        lf2.boxc("hut_log", "darkstone", 0.0, 0.0, 13.0, 170.0, 30.0, 26.0)
    sofa(f, "hut_sofa", hx - 280.0, hy + 500.0, floor_z, yaw=180.0)
    cafe_table(f, "hut_table", hx + 380.0, hy - 350.0, floor_z)
    f.box("hut_pendant_beam", "black_metal", hx, hy, 285.0, 309.0, 24.0, 2250.0)
    for py in (-600.0, 0.0, 600.0):
        f.cyl("hut_pendant", "black_metal", hx, hy + py, 225.0, 285.0, 1.8)
        f.ell("hut_pendant_bulb", "bulb", hx, hy + py, 214.0, 6.5, 6.5, 9.0)
    f.light("hut_light", hx + 100.0, hy, 250.0, 650.0, 1600.0)
    bump("hut interiors", 1)


def build_launch(f, plan):
    """Launch: queue rails from the hut door, the arch, operator cabin, loading platform, sleds."""
    samps = plan["samps"]
    head0 = samps[0][3]
    # queue rails: lane along lx at ly -850 +-320, from the hut front (lx -450) to the arch (lx 650)
    for s in (-1.0, 1.0):
        f.box("queue_rail", "steel", 100.0, -850.0 + s * 320.0, 95.0, 103.0, 1100.0, 8.0)
        f.box("queue_rail_lo", "steel", 100.0, -850.0 + s * 320.0, 52.0, 58.0, 1100.0, 6.0)
        for qx in (-350.0, 100.0, 550.0):
            f.box("queue_post", "steel", qx, -850.0 + s * 320.0, 3.0, 95.0, 8.0, 8.0)
    # arch over the trough at the launch point
    for s in (-1.0, 1.0):
        f.box("arch_post", "black_metal", 650.0, -850.0 + s * 300.0, 0.0, 372.0, 34.0, 34.0)
        f.box("arch_foot", "concrete", 650.0, -850.0 + s * 300.0, 0.0, 24.0, 110.0, 110.0)
    f.box("arch_beam", "black_metal", 650.0, -850.0, 336.0, 380.0, 38.0, 780.0)
    f.box("arch_panel", "sign", 650.0, -850.0, 282.0, 336.0, 44.0, 640.0)
    f.text("arch_sign_a", "ALPINE SLIDE", 650.0 + 24.5, -850.0, 309.0, 38.0, (255, 238, 205), yaw=0.0)
    f.text("arch_sign_b", "ALPINE SLIDE", 650.0 - 24.5, -850.0, 309.0, 38.0, (255, 238, 205), yaw=180.0)
    f.light("arch_light", 650.0, -850.0, 300.0, 420.0, 1200.0)
    # operator cabin beside the lane, glass front facing the trough
    ox, oy = 600.0, -1350.0
    f.box("hut_op_body", "white", ox, oy, 3.0, 263.0, 360.0, 300.0)
    f.box("hut_op_glass", "glass", ox + 182.0, oy, 110.0, 230.0, 4.0, 240.0)
    f.box("hut_op_frame", "black_metal", ox + 182.0, oy, 100.0, 112.0, 10.0, 270.0)
    f.box("hut_op_frame_t", "black_metal", ox + 182.0, oy, 228.0, 240.0, 10.0, 270.0)
    f.box("hut_op_roof", "roof_dark", ox, oy, 263.0, 290.0, 440.0, 380.0)
    f.box("hut_op_sign", "black", ox + 186.0, oy, 232.0, 260.0, 6.0, 300.0)
    f.text("hut_op_sign_t", "START", ox + 192.0, oy, 246.0, 28.0, (255, 238, 205), yaw=0.0)
    # loading platform beside the first trough samples (top at pad +22, trough floor at pad +70)
    px, py = 950.0, -430.0
    f.box("launch_deck", "concrete", px, py, 6.0, 22.0, 1100.0, 360.0)
    f.box("launch_deck_edge", "teal", px, py - 185.0, 22.0, 26.0, 1100.0, 10.0)
    for (lx2, ly2) in ((460.0, -580.0), (460.0, -280.0), (1440.0, -580.0), (1440.0, -280.0)):
        wx, wy = f.world(lx2, ly2)
        gz = _ground(wx, wy)
        if gz is None:
            log("  launch platform leg at (%.0f, %.0f) skipped, no ground" % (lx2, ly2))
            continue
        gz_rel = gz - f.oz
        f.cyl("launch_leg", "steel", lx2, ly2, gz_rel - 60.0, 8.0, 9.0)
        f.box("launch_foot", "concrete", lx2, ly2, gz_rel - 20.0, gz_rel + 25.0, 110.0, 110.0)
    f.box("launch_step", "granite", px, py + 225.0, 3.0, 14.0, 500.0, 90.0)
    build_sled(f, "platform_sled", 950.0, -430.0, 22.0, 0.0, "sled_blue")
    build_sled(f, "launch_sled", 650.0, -850.0, TRACK_LIFT, head0, "sled_green")
    bump("launches", 1)


def build_top(f, plan):
    """Top terrace: pad, hut cafe, launch, tables, racks, planters and lamps. f.oz is the pad top."""
    rel_bot = plan["top_min"] - 150.0 - plan["top_top"]
    f.box("top_pad", "stone", (TOP_LX0 + TOP_LX1) / 2.0, 0.0, rel_bot, 0.0, TOP_LX1 - TOP_LX0, 2 * TOP_LY)
    f.box("top_pad_cap", "granite", (TOP_LX0 + TOP_LX1) / 2.0, 0.0, 0.0, 3.0, TOP_LX1 - TOP_LX0 - 60.0, 2 * TOP_LY - 60.0)
    build_hut(f)
    build_launch(f, plan)
    # terrace tables on the deck in front of the hut glass (deck top z 15, chairs clear of the
    # front face and of the queue lane) and parasol tables on the pad (cap z 3)
    cafe_table(f, "terrace_table_a", -150.0, -1450.0, 15.0)
    cafe_table(f, "terrace_table_b", -150.0, -250.0, 15.0)
    dining_set(f, "pad_table_a", 500.0, -1850.0, 3.0)
    dining_set(f, "pad_table_b", 200.0, 1450.0, 3.0)
    sled_rack(f, "top_rack", -300.0, 1350.0, 3.0, 0.0, ("sled_red", "sled_blue", "sled_white"))
    planter_palm(f, "top_palm_a", 800.0, 1850.0, 3.0, s=0.95)
    planter_palm(f, "top_palm_b", -2550.0, -1850.0, 3.0, s=0.85)
    planter_palm(f, "top_shrub_a", -2550.0, 1750.0, 3.0, palm=False)
    planter_palm(f, "top_shrub_b", 750.0, -1750.0, 3.0, palm=False)
    lantern(f, "top_lamp_a", -2600.0, 600.0, 3.0)
    lantern(f, "top_lamp_b", 750.0, 700.0, 3.0)
    bump("top terraces", 1)


def build_station(sf, tag, cx, cy, deck_z0, foundation_z0, name, line_dx=1.0):
    """A chairlift station: foundation block, deck, bullwheel, canopy on corner columns, signs, loading rails.
    sf is the station frame (oz at its own pad top); deck_z0/foundation_z0 are heights above sf.oz.
    line_dx is +1 when the cable leaves toward +lx (top station), -1 toward -lx (bottom station)."""
    sx, sy = 1600.0, 1350.0
    sf.box(tag + "_found", "darkstone", cx, cy, foundation_z0, deck_z0 - 28.0, sx, sy)
    sf.box(tag + "_deck", "concrete", cx, cy, deck_z0 - 28.0, deck_z0, sx, sy)
    sf.box(tag + "_stripe", "teal", cx, cy, deck_z0, deck_z0 + 3.0, sx - 300.0, 120.0)
    dz = deck_z0
    sf.cyl(tag + "_wheel", "black_metal", cx, cy, dz + 492.0, dz + 538.0, 245.0)
    sf.cyl(tag + "_hub", "steel", cx, cy, dz + 478.0, dz + 552.0, 60.0)
    sf.box(tag + "_motor", "black_metal", cx - line_dx * 430.0, cy - 420.0, dz, dz + 120.0, 300.0, 260.0)
    sf.box(tag + "_gear", "steel", cx - line_dx * 430.0, cy - 420.0, dz + 120.0, dz + 205.0, 200.0, 180.0)
    for (px, py) in ((-sx / 2 + 70, -sy / 2 + 70), (-sx / 2 + 70, sy / 2 - 70),
                     (sx / 2 - 70, -sy / 2 + 70), (sx / 2 - 70, sy / 2 - 70)):
        sf.box(tag + "_col", "black_metal", cx + px, cy + py, dz, dz + 685.0, 24.0, 24.0)
        sf.box(tag + "_colfoot", "concrete", cx + px, cy + py, dz, dz + 20.0, 90.0, 90.0)
    sf.box(tag + "_canopy", "white", cx, cy, dz + 685.0, dz + 722.0, sx + 260.0, sy + 260.0)
    sf.box(tag + "_canopy_trim", "teal", cx, cy, dz + 648.0, dz + 685.0, sx + 260.0, sy + 260.0)
    sf.box(tag + "_fascia_a", "black", cx + (sx + 260.0) / 2.0 + 6.0, cy, dz + 600.0, dz + 685.0, 12.0, sy + 120.0)
    sf.text(tag + "_sign_a", name, cx + (sx + 260.0) / 2.0 + 13.5, cy, dz + 642.0, 40.0, (255, 238, 205), yaw=0.0)
    sf.box(tag + "_fascia_b", "black", cx - (sx + 260.0) / 2.0 - 6.0, cy, dz + 600.0, dz + 685.0, 12.0, sy + 120.0)
    sf.text(tag + "_sign_b", name, cx - (sx + 260.0) / 2.0 - 13.5, cy, dz + 642.0, 40.0, (255, 238, 205), yaw=180.0)
    bx = cx - line_dx * (sx / 2.0 - 8.0)
    sf.box(tag + "_backrail", "steel", bx, cy, dz + 95.0, dz + 103.0, 8.0, sy - 16.0)
    sf.box(tag + "_backrail_lo", "steel", bx, cy, dz + 52.0, dz + 58.0, 6.0, sy - 16.0)
    for py in (-sy / 2.0 + 120.0, 0.0, sy / 2.0 - 120.0):
        sf.box(tag + "_railpost", "steel", bx, cy + py, dz, dz + 95.0, 8.0, 8.0)
    for s in (-1.0, 1.0):
        rx = cx - line_dx * sx * 0.18
        sf.box(tag + "_siderail", "steel", rx, cy + s * (sy / 2.0 - 8.0), dz + 95.0, dz + 103.0, sx * 0.64, 8.0)
        for px in (-sx * 0.32, 0.0, sx * 0.32):
            sf.box(tag + "_railpost", "steel", rx + px, cy + s * (sy / 2.0 - 8.0), dz, dz + 95.0, 8.0, 8.0)
    sf.light(tag + "_light", cx, cy, dz + 560.0, 520.0, 1500.0)
    bump("lift stations", 1)


def build_lift(b, f_top, plan):
    """Chairlift: two stations, three towers traced to the ground, two sagging cable lines, 16 chairs."""
    sf_top = Frame(b, plan["x"], plan["y"], plan["st_top_top"], plan["yaw"])
    sf_bot = Frame(b, plan["x"], plan["y"], plan["st_bot_top"], plan["yaw"])
    build_station(sf_top, "st_top", LIFT_TOP[0], LIFT_TOP[1], 0.0,
                  plan["st_top_min"] - 150.0 - plan["st_top_top"], "ALPINE LIFT", line_dx=1.0)
    build_station(sf_bot, "st_bot", LIFT_BOT[0], LIFT_BOT[1], 0.0,
                  plan["st_bot_min"] - 150.0 - plan["st_bot_top"], "ALPINE LIFT", line_dx=-1.0)
    tower_tops = []
    for (tlx, cz, gz, gz_lo, gz_hi) in plan["towers"]:
        tf = f_top.sub(tlx, LIFT_LY, z=cz - plan["top_top"])
        arm_z = 40.0
        for (s, gz_leg) in ((-1.0, gz_lo), (1.0, gz_hi)):
            tf.box("tower_leg", "black_metal", 0.0, s * 320.0, gz_leg - 100.0 - cz, arm_z, 38.0, 38.0)
            tf.box("tower_foot", "concrete", 0.0, s * 320.0, gz_leg - 105.0 - cz, gz_leg - cz + 35.0, 150.0, 150.0)
        tf.box("tower_arm", "black_metal", 0.0, 0.0, arm_z, arm_z + 48.0, 44.0, 1020.0)
        tf.box("tower_saddle", "steel", 0.0, 0.0, arm_z + 48.0, arm_z + 62.0, 30.0, 320.0)
        leg_bot = min(gz_lo, gz_hi) - cz + 150.0
        tf.beam_local("tower_brace", "steel", (0.0, -320.0, leg_bot), (0.0, 320.0, arm_z - 60.0), 12.0, 12.0)
        tf.beam_local("tower_brace2", "steel", (0.0, 320.0, leg_bot), (0.0, -320.0, arm_z - 60.0), 12.0, 12.0)
        k = 0
        while leg_bot + 80.0 + k * 42.0 < arm_z - 24.0 and k < 60:
            tf.boxc("tower_rung", "steel", -22.0, -320.0, leg_bot + 80.0 + k * 42.0, 6.0, 60.0, 6.0)
            k += 1
        tower_tops.append((tlx, LIFT_LY, cz + arm_z + 62.0))
        bump("lift towers", 1)
    nodes = [(LIFT_TOP[0], LIFT_TOP[1], plan["cable_top"])]
    nodes += [(t[0], t[1], t[2]) for t in tower_tops]
    nodes.append((LIFT_BOT[0], LIFT_BOT[1], plan["cable_bot"]))

    def cable_point(t, side_off):
        """World point at fraction t along the lift line, offset side_off across it (local ly)."""
        lx = LIFT_TOP[0] + (LIFT_BOT[0] - LIFT_TOP[0]) * t
        for a, c in zip(nodes, nodes[1:]):
            if a[0] - 1.0 <= lx <= c[0] + 1.0:
                u = (lx - a[0]) / max(1.0, c[0] - a[0])
                span = math.hypot(c[0] - a[0], c[1] - a[1])
                sag = min(0.015 * span, 150.0) * 4.0 * u * (1.0 - u)
                z = a[2] + (c[2] - a[2]) * u - sag
                wx, wy = f_top.world(lx, LIFT_LY + side_off)
                return (wx, wy, z)
        wx, wy = f_top.world(lx, LIFT_LY + side_off)
        return (wx, wy, nodes[-1][2])

    for side_off in (-130.0, 130.0):
        prev = cable_point(0.0, side_off)
        steps = 48
        for i in range(1, steps + 1):
            cur = cable_point(i / float(steps), side_off)
            b.beam("lift_cable", "steel", prev, cur, 5.0, 5.0)
            prev = cur
        bump("cable lines", 1)
    paints = ("sled_red", "sled_blue", "sled_yellow", "sled_white")
    for k in range(8):
        for (side_off, t, face) in ((-130.0, 0.07 + k * 0.117, 180.0), (130.0, 0.13 + k * 0.117, 0.0)):
            _wx, _wy, wz = cable_point(t, side_off)
            lx = LIFT_TOP[0] + (LIFT_BOT[0] - LIFT_TOP[0]) * t
            cf = f_top.sub(lx, LIFT_LY + side_off, face, z=wz - plan["top_top"])
            cf.boxc("chair_hanger", "black_metal", 0.0, 0.0, -88.0, 10.0, 10.0, 176.0)
            cf.boxc("chair_arm", "black_metal", 28.0, 0.0, -178.0, 72.0, 10.0, 10.0)
            cf.boxc("chair_seat", "black", 42.0, 0.0, -228.0, 98.0, 118.0, 12.0)
            cf.boxc("chair_back", "black", -12.0, 0.0, -172.0, 12.0, 118.0, 124.0)
            cf.boxc("chair_pad", "navy", 42.0, 0.0, -218.0, 88.0, 108.0, 8.0)
            for s in (-1.0, 1.0):
                cf.boxc("chair_drop", "steel", 82.0, s * 48.0, -262.0, 6.0, 6.0, 62.0)
            cf.boxc("chair_footbar", "steel", 82.0, 0.0, -292.0, 8.0, 108.0, 8.0)
            # the rider's sled hanging beside the seat, pan vertical, hooked to the chair arm
            cf.boxc("chair_sled", paints[k % 4], 34.0, 92.0, -258.0, 24.0, 56.0, 118.0)
            cf.boxc("chair_sled_back", "black", 20.0, 92.0, -216.0, 10.0, 56.0, 44.0)
            cf.boxc("chair_sled_strap", "steel", 34.0, 45.0, -202.0, 10.0, 90.0, 12.0)
            bump("lift chairs", 1)


def build_track(b, f_top, plan):
    """The stainless trough: floor, angled cheeks, teal lips, spine beam, support posts,
    safety rails, lamps, chevrons, and the job-290 ride handover along the centreline."""
    samps = plan["samps"]
    top_top = plan["top_top"]
    grounds = plan["grounds"]

    def wpt(i, off=0.0, dz=0.0):
        lx, ly = off_point(samps[i], off)
        wx, wy = f_top.world(lx, ly)
        return (wx, wy, top_top + samps[i][2] + TRACK_LIFT + dz)

    def seg_frame(p0, p1):
        d = (p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2])
        T = _n3(d)
        L = _n3((-T[1], T[0], 0.0))
        N = _n3((-T[0] * T[2], -T[1] * T[2], 1.0 - T[2] * T[2]))
        return T, L, N

    cos45 = math.cos(math.radians(45.0))
    rail_tops = {-1: [], 1: []}
    for i in range(len(samps) - 1):
        p0, p1 = wpt(i), wpt(i + 1)
        _T, L, N = seg_frame(p0, p1)
        # floor panel (top surface through the sample points) and the black spine under it
        b.beam_n("trough_floor", "steel", vadd(p0, N, -6.0), vadd(p1, N, -6.0), TROUGH_W, 12.0, N)
        b.beam_n("trough_spine", "black_metal", vadd(p0, N, -27.0), vadd(p1, N, -27.0), 36.0, 30.0, N)
        for s in (-1.0, 1.0):
            # angled cheek: centre 66 cm out and 18 cm up from the floor centreline
            off_c = (L[0] * s * 66.0 + N[0] * 18.0, L[1] * s * 66.0 + N[1] * 18.0, L[2] * s * 66.0 + N[2] * 18.0)
            zn_c = (L[0] * s * cos45 + N[0] * cos45, L[1] * s * cos45 + N[1] * cos45, L[2] * s * cos45 + N[2] * cos45)
            b.beam_n("trough_cheek", "steel", vadd(p0, off_c), vadd(p1, off_c), 54.0, 9.0, zn_c)
            # flat teal lip rail on top of the cheek's outer edge
            off_l = (L[0] * s * 94.0 + N[0] * 42.0, L[1] * s * 94.0 + N[1] * 42.0, L[2] * s * 94.0 + N[2] * 42.0)
            b.beam_n("trough_lip", "teal", vadd(p0, off_l), vadd(p1, off_l), 20.0, 10.0, N)
        bump("track segments", 1)
    # support posts and piers, every second sample, feet traced to the ground
    for i, samp in enumerate(samps):
        if i % 2:
            continue
        lx = samp[0]
        tz = top_top + samp[2] + TRACK_LIFT
        in_top_pad = lx <= TOP_LX1 + 200.0
        in_bot_pad = lx >= BOT_LX0 - 100.0
        if in_top_pad:
            # low concrete sleeper under the spine where the trough crosses the top pad
            wx, wy = f_top.world(samp[0], samp[1])
            b.box("track_sleeper", "concrete", wx, wy, (top_top + 3.0 + tz - 42.0) / 2.0,
                  150.0, 80.0, tz - top_top - 45.0, f_top.yaw + samp[3])
            bump("track posts", 1)
            continue
        side_pts = []
        for s in (-1.0, 1.0):
            wx, wy = f_top.world(*off_point(samp, s * 60.0))
            gz = _ground(wx, wy)
            if gz is None:
                log("  track: sample %d side %+d has no ground at build time, post skipped" % (i, s))
                side_pts.append(None)
                continue
            side_pts.append((wx, wy, gz))
            top = tz - 42.0
            if in_bot_pad:
                b.box("track_pier", "stone", wx, wy, (gz - 60.0 + top) / 2.0, 58.0, 58.0, top - gz + 60.0,
                      f_top.yaw + samp[3])
            elif top - gz < 140.0:
                b.box("track_footing", "concrete", wx, wy, (gz - 80.0 + top) / 2.0, 95.0, 95.0, top - gz + 80.0,
                      f_top.yaw + samp[3])
            else:
                b.cyl("track_post", "steel", wx, wy, (gz - 80.0 + top) / 2.0, top - gz + 80.0, 9.0)
                b.box("track_postfoot", "concrete", wx, wy, gz + 10.0, 110.0, 110.0, 45.0,
                      f_top.yaw + samp[3])
            bump("track posts", 1)
        if side_pts[0] and side_pts[1] and not in_top_pad:
            (x0, y0, g0), (x1, y1, g1) = side_pts
            top = tz - 42.0
            b.beam("track_crossbeam", "black_metal", (x0, y0, top - 14.0), (x1, y1, top - 14.0), 20.0, 26.0)
            if top - min(g0, g1) > 500.0:
                b.beam("track_brace", "steel", (x0, y0, min(g0, g1) + 180.0), (x1, y1, top - 30.0), 9.0, 9.0)
        if tz - grounds[i] > 350.0 and not in_top_pad and not in_bot_pad:
            for s in (-1.0, 1.0):
                rail_tops[s].append((i, wpt(i, s * 100.0)))
    for s in (-1.0, 1.0):
        pts = rail_tops[s]
        for (i0, p0), (i1, p1) in zip(pts, pts[1:]):
            if i1 - i0 > 3:
                continue
            b.beam("track_rail_top", "steel", (p0[0], p0[1], p0[2] + 100.0), (p1[0], p1[1], p1[2] + 100.0), 6.0, 6.0)
            b.beam("track_rail_mid", "steel", (p0[0], p0[1], p0[2] + 55.0), (p1[0], p1[1], p1[2] + 55.0), 5.0, 5.0)
        for (i, p) in pts:
            b.cyl("track_rail_post", "steel", p[0], p[1], p[2] + 40.0, 120.0, 3.6)
    # trackside lamps alternating sides, posts traced to the ground
    for n, i in enumerate(range(4, len(samps) - 4, 7)):
        samp = samps[i]
        side = 1.0 if n % 2 == 0 else -1.0
        lx, ly = off_point(samp, side * 300.0)
        gz = _ground(*f_top.world(lx, ly))
        tz = top_top + samp[2] + TRACK_LIFT
        if gz is None or gz > tz - 30.0 or tz - gz > 700.0:
            log("  track: lamp at sample %d skipped, no usable ground" % i)
            continue
        lf = f_top.sub(lx, ly, z=samp[2] + TRACK_LIFT)
        lf.cyl("track_lamp_post", "black_metal", 0.0, 0.0, gz - tz - 60.0, 265.0, 4.0)
        lf.ell("track_lamp_globe", "bulb", 0.0, 0.0, 276.0, 8.0, 8.0, 10.0)
        bump("track lamps", 1)
    # chevron signs on the outside of two main bends
    for want_lx in (7000.0, 11500.0):
        i = min(range(len(samps)), key=lambda k: abs(samps[k][0] - want_lx))
        samp = samps[i]
        side = 1.0 if samp[1] < 0 else -1.0
        lx, ly = off_point(samp, side * 330.0)
        gz = _ground(*f_top.world(lx, ly))
        tz = top_top + samp[2] + TRACK_LIFT
        if gz is None or gz > tz - 60.0 or tz - gz > 600.0:
            log("  track: chevron %d skipped, no usable ground" % int(want_lx))
            continue
        cf = f_top.sub(lx, ly, samp[3] + 180.0, z=samp[2] + TRACK_LIFT)
        cf.cyl("chevron_post", "black_metal", 0.0, 0.0, gz - tz - 60.0, 150.0, 5.0)
        cf.box("chevron_panel", "black", 0.0, 0.0, 150.0, 225.0, 10.0, 150.0)
        cf.box("chevron_strip", "bulb", 6.0, 0.0, 178.0, 196.0, 4.0, 110.0)
        bump("chevron signs", 1)


def build_bottom(b, f_bot, plan):
    """Run-out plaza: pad, end bumper, ticket kiosk, benches, sled rack, planters. f_bot.oz is the plaza top."""
    rel_bot = plan["bot_min"] - 150.0 - plan["bot_top"]
    f_bot.box("bot_pad", "stone", (BOT_LX0 + BOT_LX1) / 2.0, 0.0, rel_bot, 0.0, BOT_LX1 - BOT_LX0, 2 * BOT_LY)
    f_bot.box("bot_pad_cap", "granite", (BOT_LX0 + BOT_LX1) / 2.0, 0.0, 0.0, 3.0, BOT_LX1 - BOT_LX0 - 60.0, 2 * BOT_LY - 60.0)
    # end bumper across the trough line just past the last sample, standing on the plaza
    ex = 19600.0
    f_bot.box("bumper_bar", "black", ex, 0.0, 55.0, 150.0, 42.0, 380.0)
    f_bot.box("bumper_pad", "navy", ex - 26.0, 0.0, 65.0, 138.0, 12.0, 340.0)
    f_bot.box("bumper_strip", "bulb", ex - 34.0, 0.0, 124.0, 138.0, 4.0, 320.0)
    f_bot.text("bumper_sign", "RUN-OUT", ex - 38.0, 0.0, 98.0, 32.0, (255, 238, 205), yaw=180.0)
    for s in (-1.0, 1.0):
        f_bot.box("bumper_post", "black_metal", ex, s * 190.0, 0.0, 150.0, 36.0, 36.0)
    # parked sleds at the run-out and a return rack on the north side
    build_sled(f_bot, "runout_sled_a", 19000.0, 300.0, 3.0, 180.0, "sled_blue")
    build_sled(f_bot, "runout_sled_b", 19000.0, -300.0, 3.0, 180.0, "sled_red")
    sled_rack(f_bot, "bot_rack", 17200.0, 1350.0, 3.0, 0.0, ("sled_yellow", "sled_graphite", "sled_navy"))
    # TICKETS kiosk on the south side of the plaza, counter facing the trough (+ly)
    kx, ky = 18500.0, -1500.0
    f_bot.box("kiosk_floor", "concrete", kx, ky, 3.0, 18.0, 1250.0, 1050.0)
    f_bot.box("kiosk_back", "white", kx, ky - 430.0, 18.0, 300.0, 1100.0, 24.0)
    for s in (-1.0, 1.0):
        f_bot.box("kiosk_side", "limestone", kx + s * 538.0, ky, 18.0, 300.0, 24.0, 900.0)
    for (px, py) in ((-560.0, 430.0), (560.0, 430.0)):
        f_bot.box("kiosk_col", "black_metal", kx + px, ky + py, 18.0, 345.0, 18.0, 18.0)
    f_bot.box("kiosk_roof", "roof_dark", kx, ky, 345.0, 381.0, 1400.0, 1200.0)
    f_bot.box("kiosk_fascia", "teal", kx, ky + 555.0, 302.0, 345.0, 1400.0, 12.0)
    f_bot.text("kiosk_sign", "TICKETS", kx, ky + 566.0, 323.0, 36.0, (255, 238, 205), yaw=90.0)
    f_bot.box("kiosk_counter", "limestone", kx, ky + 300.0, 18.0, 123.0, 1000.0, 105.0)
    f_bot.box("kiosk_top", "stonewhite", kx, ky + 300.0, 123.0, 131.0, 1040.0, 140.0)
    f_bot.box("kiosk_strip", "bulb", kx, ky + 355.0, 84.0, 102.0, 900.0, 5.0)
    for k in range(4):
        f_bot.cyl("kiosk_stool", "navy", kx - 420.0 + k * 280.0, ky + 480.0, 80.0, 89.0, 24.0)
        f_bot.cyl("kiosk_stool_leg", "steel", kx - 420.0 + k * 280.0, ky + 480.0, 18.0, 80.0, 4.0)
    for k in range(3):
        f_bot.cyl("kiosk_pendant", "black_metal", kx - 400.0 + k * 400.0, ky + 150.0, 255.0, 345.0, 1.8)
        f_bot.ell("kiosk_pendant_bulb", "bulb", kx - 400.0 + k * 400.0, ky + 150.0, 244.0, 6.5, 6.5, 9.0)
    for dz in (150.0, 215.0):
        f_bot.box("kiosk_shelf", "warm", kx, ky - 395.0, 18.0 + dz, 24.0 + dz, 1000.0, 40.0)
        for k in range(9):
            f_bot.cyl("kiosk_bottle", "bottle" if k % 3 else "glass", kx - 420.0 + k * 105.0, ky - 395.0,
                      24.0 + dz, 48.0 + dz, 5.0)
    f_bot.light("kiosk_light", kx, ky + 200.0, 300.0, 450.0, 1300.0)
    bump("kiosks", 1)
    # benches facing the trough, planters and lanterns
    bench(f_bot, "bench_a", 17800.0, 1250.0, 3.0, yaw=-90.0)
    bench(f_bot, "bench_b", 19200.0, 1250.0, 3.0, yaw=-90.0)
    bench(f_bot, "bench_c", 17200.0, -1250.0, 3.0, yaw=90.0)
    planter_palm(f_bot, "bot_palm_a", 20500.0, -1850.0, 3.0, s=0.9)
    planter_palm(f_bot, "bot_palm_b", 17200.0, 1850.0, 3.0, s=0.8)
    planter_palm(f_bot, "bot_shrub_a", 20500.0, 900.0, 3.0, palm=False)
    planter_palm(f_bot, "bot_shrub_b", 17500.0, -1850.0, 3.0, palm=False)
    lantern(f_bot, "bot_lamp_a", 17200.0, -1900.0, 3.0)
    lantern(f_bot, "bot_lamp_b", 20500.0, 1900.0, 3.0)
    f_bot.light("bot_light", 19000.0, 0.0, 320.0, 380.0, 1400.0)
    bump("bottom plazas", 1)


def build_facility(plan):
    """Queue the whole facility into a fresh Batch. Ride mark + json queued here, spawned at flush."""
    b = Batch()
    f_top = Frame(b, plan["x"], plan["y"], plan["top_top"], plan["yaw"])
    f_bot = Frame(b, plan["x"], plan["y"], plan["bot_top"], plan["yaw"])
    build_top(f_top, plan)
    build_bottom(b, f_bot, plan)
    build_track(b, f_top, plan)
    build_lift(b, f_top, plan)
    samps = plan["samps"]
    ride_pts = []
    for (lx, ly, zr, _h) in samps:
        wx, wy = f_top.world(lx, ly)
        ride_pts.append([round(wx, 1), round(wy, 1), round(plan["top_top"] + zr + TRACK_LIFT + 18.0, 1)])
    top_w = ride_pts[0]
    RIDES.append(("ride_1",
                  {"job": "par_alpine_slide", "ride": "%sride_1" % P,
                   "prefix": P, "n": 1, "kind": "alpine_slide", "type": "alpine_slide",
                   "name": "ALPINE SLIDE", "width": RIDE_W, "width_cm": RIDE_W,
                   "top": top_w, "exit": ride_pts[-1], "points": ride_pts}))
    b.ride("ride_1", top_w[0], top_w[1], top_w[2])
    bump("ride json queued", 1)
    return b


def write_rides():
    """Write the trough centreline for job 290's ride system."""
    if not RIDES:
        log("rides: none built, no json written")
        return
    os.makedirs(RIDES_DIR, exist_ok=True)
    for label, js in RIDES:
        path = os.path.join(RIDES_DIR, label.replace("ride_", P + "ride_") + ".json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(js, fh, indent=1)
        log("ride json: %s (%s, %d points, width %.0f)" % (path, js["kind"], len(js["points"]), js["width"]))


def run():
    load_materials()              # before anything is destroyed: a missing asset stops the run intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log("removed %d old %s* actors (no other actor touched)" % (len(gone), P))
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    _CLEAR[0] = clear
    scan_other_jobs()
    built = None
    batch = Batch()
    for cand in candidates():
        plan = evaluate(clear, cand)
        if plan is None:
            continue
        snap = dict(COUNT)
        rides_before = len(RIDES)
        try:
            local = build_facility(plan)
        except Exception as ex:  # noqa: BLE001 -- a failed build queues nothing visible; try the next site
            COUNT.clear()
            COUNT.update(snap)
            del RIDES[rides_before:]
            log("FAILED building %s at (%.0f, %.0f): %s\n%s"
                % (cand[6], cand[0], cand[1], ex, traceback.format_exc()[-1800:]))
            continue
        for (bx0, bx1, by0, by1, bz0, bz1, _what, _margin) in plan["boxes"]:
            clear.claim(bx0, bx1, by0, by1, bz0, bz1)
        batch.merge(local)
        built = plan
        log("built ALPINE SLIDE at %s (%.0f, %.0f), top pad %.0f, plaza %.0f, drop %.0f cm"
            % (plan["label"], plan["x"], plan["y"], plan["top_top"], plan["bot_top"], plan["drop"]))
        break
    batch.flush()
    if built is not None:
        try:
            write_rides()
        except Exception as ex:  # noqa: BLE001
            log("FAILED writing ride json: %s\n%s" % (ex, traceback.format_exc()[-1500:]))
    log("placed: " + (", ".join("%s %d" % (k, v) for k, v in sorted(COUNT.items())) or "none"))
    if built is None:
        log("WARNING: nothing built, every candidate blocked or unsuitable (see skips above)")
    log("vegetation cleared: %d, spots skipped: %d" % (clear.cleared, clear.skipped))
    log("nothing hidden, no existing actor moved or removed; only %s* actors from the previous run destroyed" % P)
    return built


try:
    _built = run()
except Exception:  # noqa: BLE001
    log("FAILED:\n" + traceback.format_exc()[-2600:])
try:
    with open(LOG_PATH, "w", encoding="utf-8") as _fh:
        _fh.write("\n".join(LOG) + "\n")
except Exception:  # noqa: BLE001
    pass


# ======================================================================================
# use_existing_rides (SWARM.md job 1194): finish this script's rides to the
# "Everything works" contract (SWARM.md rows 1162-1196).
#
# The build above is unchanged and keeps every WurkRide marker it always made. This last
# step gives each ride the contract's tags so the ride system can run it: `ride:<id>` on
# every ride actor, a typed WurkRideStation where riders start and finish, WurkRideCar
# cars, and a WurkRidePoint chain every 2-5 m along the centreline this script wrote to
# Content/Rides (<prefix>trk_<ride>_<0000>, tag `i:<n>`, banked on the curves). Row 1194
# has no prefix of its own, so the new actors keep this script's own prefix and live in
# City/Attractions/Use/Rides. Nothing is moved, hidden or deleted.
# ======================================================================================

def _urf_ride_contract():
    """Tag this script's rides to the contract, reading the Rides json this run wrote."""
    import json
    import math
    import re

    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    use_folder = "City/Attractions/Use/Rides"
    rdir = os.path.normpath(os.path.join(HERE, "..", "Content", "Rides")) if HERE else None
    stem = P.rstrip("_")

    def _clean(p):
        try:
            if p is None or len(p) < 3:
                return None
            return [float(p[0]), float(p[1]), float(p[2])]
        except Exception:  # noqa: BLE001
            return None

    def _ride_points(js):
        pts = []
        for p in js.get("points") or []:
            v = _clean(p)
            if v is not None:
                pts.append(v)
        if len(pts) < 2:
            pts = [v for v in (_clean(js.get("top")), _clean(js.get("exit"))) if v is not None]
        return pts

    def _merge(a, extra):
        try:
            cur = [str(t) for t in a.tags]
        except Exception:  # noqa: BLE001
            cur = []
        tags = cur + [t for t in extra if t not in cur]
        try:
            a.set_editor_property("tags", [unreal.Name(t) for t in tags])
        except Exception as ex:  # noqa: BLE001
            log("  contract: tags not set on %s (%s)" % (a.get_actor_label(), ex))

    # the Rides json files this script wrote (its own prefix only)
    data = []
    if rdir and os.path.isdir(rdir):
        for fn in sorted(os.listdir(rdir)):
            if not (fn.endswith(".json") and fn.startswith(stem)):
                continue
            try:
                with open(os.path.join(rdir, fn), encoding="utf-8") as fh:
                    js = json.load(fh)
            except Exception as ex:  # noqa: BLE001
                log("  contract: %s not readable (%s)" % (fn, ex))
                continue
            if isinstance(js, dict):
                data.append((fn[:-5], js))

    # one ride per WurkRide marker in the level, its json matched by the ride number
    marks = []
    for a in eas.get_all_level_actors():
        lab = a.get_actor_label()
        if not lab.startswith(P):
            continue
        suf = lab[len(P):]
        try:
            tags = [str(t) for t in a.tags]
        except Exception:  # noqa: BLE001
            tags = []
        if "WurkRide" in tags or re.match(r"^ride_\d+$", suf):
            marks.append((suf, a))
    rides, used = [], set()
    for suf, a in marks:
        num = suf.rsplit("_", 1)[-1]
        pick = None
        for jn, js in data:
            if jn not in used and jn.rsplit("_", 1)[-1] == num:
                pick = (jn, js)
                break
        if pick:
            used.add(pick[0])
        rides.append((suf, a, pick[1] if pick else None))
    for jn, js in data:
        if jn not in used:
            rides.append(("ride_" + jn.rsplit("_", 1)[-1], None, js))

    seen = set()
    n_ride = n_act = 0
    for ref, mark, js in rides:
        ref = re.sub(r"[^A-Za-z0-9_]", "_", ref)
        while ref in seen:
            ref += "_b"
        seen.add(ref)
        ride_id = "ride:" + P + ref
        kind = str((js or {}).get("kind") or (js or {}).get("type") or "").lower()
        rtype = "cable" if ("zip" in kind or "gondola" in kind or "cable" in kind) else "track"
        nm = str((js or {}).get("name") or "").lower()
        slide = (js is not None and rtype == "track" and kind not in (
            "lazy_river", "lazy_canal", "lazy_river_bars", "moat_apartments", "kayak",
            "standing_wave", "climb")
            and not any(w in nm for w in ("lazy", "river", "canal", "moat", "kayak", "wave")))
        if mark is not None:
            _merge(mark, ["WurkRide", ride_id])
        pts = _ride_points(js) if js else []
        top = pts[0] if pts else None
        if top is None and mark is not None:
            try:
                loc = mark.get_actor_location()
                top = [loc.x, loc.y, loc.z]
            except Exception:  # noqa: BLE001
                top = None
        if top is not None:
            # the station: a box where you press E to ride and get off, typed
            try:
                st = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(top[0], top[1], top[2]))
                st.set_actor_label(P + "ride_station_" + ref)
                st.set_folder_path(use_folder)
                tags = ["WurkRideStation", "type:" + rtype, ride_id]
                if slide:
                    tags.append("slide")
                _merge(st, tags)
                n_act += 1
            except Exception as ex:  # noqa: BLE001
                log("  contract: station not made for %s (%s)" % (ref, ex))
            if rtype == "cable" and len(pts) >= 2:
                try:
                    st2 = eas.spawn_actor_from_class(unreal.Actor,
                                                     unreal.Vector(pts[-1][0], pts[-1][1], pts[-1][2]))
                    st2.set_actor_label(P + "ride_station_" + ref + "_end")
                    st2.set_folder_path(use_folder)
                    _merge(st2, ["WurkRideStation", "type:cable", ride_id])
                    n_act += 1
                except Exception as ex:  # noqa: BLE001
                    log("  contract: end station not made for %s (%s)" % (ref, ex))
            # the cars
            try:
                car = eas.spawn_actor_from_class(unreal.Actor,
                                                 unreal.Vector(top[0], top[1], top[2] + 30.0))
                car.set_actor_label(P + "ride_car_" + ref + "_1")
                car.set_folder_path(use_folder)
                _merge(car, ["WurkRideCar", "car:1", "seat:0", ride_id])
                n_act += 1
            except Exception as ex:  # noqa: BLE001
                log("  contract: car not made for %s (%s)" % (ref, ex))
        # the path: a WurkRidePoint every 2-5 m, closer than 5 m everywhere
        if len(pts) >= 2:
            step = 350.0
            path = [pts[0]]
            since = 0.0
            for a_, b_ in zip(pts, pts[1:]):
                seg = math.sqrt(sum((b_[k] - a_[k]) ** 2 for k in range(3)))
                if seg < 1e-6:
                    continue
                travelled = 0.0
                while since + (seg - travelled) >= step:
                    need = step - since
                    travelled += need
                    f = travelled / seg
                    path.append([a_[0] + (b_[0] - a_[0]) * f, a_[1] + (b_[1] - a_[1]) * f,
                                 a_[2] + (b_[2] - a_[2]) * f])
                    since = 0.0
                since += seg - travelled
            last_d = math.sqrt(sum((path[-1][k] - pts[-1][k]) ** 2 for k in range(3)))
            if last_d > 100.0:
                path.append(pts[-1])
            for i, q in enumerate(path):
                pv = path[max(0, i - 1)]
                nx = path[min(len(path) - 1, i + 1)]
                dx, dy, dz = nx[0] - pv[0], nx[1] - pv[1], nx[2] - pv[2]
                dh = math.sqrt(dx * dx + dy * dy)
                yaw = math.degrees(math.atan2(dy, dx)) if dh > 1e-6 else 0.0
                pitch = math.degrees(math.atan2(dz, dh)) if dh > 1e-6 else 0.0
                roll = 0.0
                if 0 < i < len(path) - 1:
                    ax, ay = q[0] - pv[0], q[1] - pv[1]
                    bx, by = nx[0] - q[0], nx[1] - q[1]
                    da = math.degrees(math.atan2(ay, ax))
                    db = math.degrees(math.atan2(by, bx))
                    turn = (db - da + 180.0) % 360.0 - 180.0
                    run = max(1.0, (math.sqrt(ax * ax + ay * ay) + math.sqrt(bx * bx + by * by)) / 2.0)
                    roll = max(-30.0, min(30.0, -turn / run * 120.0))
                try:
                    pa = eas.spawn_actor_from_class(
                        unreal.Actor, unreal.Vector(q[0], q[1], q[2]),
                        unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw))
                    pa.set_actor_label(P + "trk_" + ref + "_%04d" % i)
                    pa.set_folder_path(use_folder)
                    _merge(pa, ["WurkRidePoint", "i:%d" % i, ride_id])
                    n_act += 1
                except Exception as ex:  # noqa: BLE001
                    log("  contract: point %d of %s not made (%s)" % (i, ref, ex))
        n_ride += 1
    log("ride contract: %d rides finished (%d new ride actors: stations, cars, track points; "
        "every WurkRide marker carries its ride id)" % (n_ride, n_act))


try:
    _urf_ride_contract()
except Exception:  # noqa: BLE001
    log("ride contract fix FAILED:\n" + traceback.format_exc()[-2000:])
try:
    _lp = globals().get("LOG_PATH")
    _log = globals().get("LOG")
    if not isinstance(_log, list):
        _log = globals().get("L")
    if not _lp and isinstance(globals().get("LOG"), str):
        _lp = globals().get("LOG")            # scripts that keep the log path in LOG
    if not _lp and HERE:
        _lp = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
    if _lp and isinstance(_log, list):
        with open(_lp, "w", encoding="utf-8") as _fh:
            _fh.write("\n".join(_log) + "\n")
except Exception:  # noqa: BLE001
    pass
