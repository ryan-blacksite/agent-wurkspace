"""826 par_resort_river_rapids (label prefix prrrx_, folder City/Paradise/ResortRapids).

Ryan's request, word for word: "Rideable rapids river in a resort: a raft ride through rocks
and waterfalls with a lift back up (rideable)".

SWARM.md job table row 826, word for word: "Rideable rapids river in a resort: a raft ride
through rocks and waterfalls with a lift back up (rideable) | `prrrx_` |
`City/Paradise/ResortRapids` | | open".

Governing section (SWARM.md, "Passes on 752-789 and paradise layer 8 (797-837, Dec 13): add-only"),
where it binds this job: 818-837 are add-only hangouts for every family, with the same rules as
739-758: own prefix and folder, `city_clear.Clearance` before every piece, stand on
`clear.ground(x, y)`, skip and log where that finds nothing, invented names, no people, no real
brands, no browns on furniture, never Ryan's tower, clear of every earlier job's pieces. The
rideable ones (819 wave rider park, 821 sky trams, 826 resort river rapids, 834 dune buggy park)
must be usable by the user. Anything in the bay stays clear of every boat lane. Every RULES.md
pass holds. No final pass.

What it builds and where (found at run time, nothing guessed in advance): up to two raft-rapids
courses on clear dry ground inside the Lagoon Resort blocks (ring 3 E-K x S9-S10, job 198's
district; a spot with no dry lagoon-free resort ground, or none clear of earlier jobs, is skipped
and logged). Each course is a rideable raft flume: a queue with shade sails, a timber launch deck
with a walkable stair flight and entry steps into a start pool, a winding open channel on trestle
bents with rocks and foam through two waterfall drops with rock gates, a splash pool with a buoy
arc, a conveyor lift that carries rafts from the splash pool back up to the launch deck, a
footbridge over the channel, a lookout bar deck with stools and umbrellas, daybeds, an operator
hut, a raft rack, a lifeguard chair, planters, palms, lantern posts, festoon lights, lit name
boards with invented names, and warm point lights (no shadows). Ride handover (job 290, the way
par_lagoon_slides.py and par_lazy_rivers.py do it): per course a centreline json in
unreal/Content/Rides/prrrx_ride_<n>.json (points in cm along the middle of the flume at float
height, flume width, top and exit points) and an actor labelled prrrx_ride_<n> tagged WurkRide at
the launch.

Safety: the ONLY actors ever destroyed are prrrx_ from a previous run of this script. Nothing
existing is moved, hidden, re-materialled or deleted; nothing is hidden by this job. Every material
path reused is checked to exist under unreal/Content/ on this branch before anything is destroyed.
No engine-cube look: planked timber decks, ringed coping, rock gates, railed stairs, fabric
cushions, real railings and sails.

Run in the live editor (PC session only):  py "Scripts/par_resort_river_rapids.py"
Log: par_resort_river_rapids.txt next to this script. Never saves. Safe to re-run (destroys only
prrrx_* first). Units are centimetres, z is up.
Model: Muse Spark 1.3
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
import random
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402 -- import-safe (no Unreal calls at import)
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402
import rw_keepout as RWK  # noqa: E402 -- import-safe; only defines the keep-out helper

P = "prrrx_"
FOLDER = "City/Paradise/ResortRapids"
RIDES_DIR = os.path.normpath(os.path.join(HERE, "..", "Content", "Rides"))
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
# Existing materials only, first choice first (each path checked under unreal/Content/ on this branch).
# A key with no loadable path stops the run before anything is destroyed (RULES checklist item 8).
MATS = {
    "timber": ["/Game/Bay/MI_Bay_Boardwalk"],
    "timber_dark": ["/Game/City/StreetLife/MI_Lifex_BarkDark", "/Game/Bay/MI_Bay_Boardwalk"],
    "stone": [SF + "MI_SF_Stone", SF + "MI_SF_StoneLight"],
    "stone_white": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "granite": ["/Game/City/RealBuildings/M_RB_PathGranite", SF + "MI_SF_Stone"],
    "sand": ["/Game/City/Hangout/BeachClub/M_Hbcx_Sand", "/Game/Bay/M_Bay_Sand"],
    "deck": ["/Game/City/RealBuildings/M_RB_Pavers", LX + "M_Lifex_PaverField"],
    "white": ["/Game/City/Plazas/M_PLZ_White", SF + "MI_SF_PaleStone"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete", SF + "MI_SF_Stone"],
    "steel": [LX + "M_Lifex_BrushedSteel", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "black_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "glass": [SF + "MI_SF_Glass"],
    "fall": ["/Game/City/RiverWalk/Falls/M_Rwf_Fall"],
    "foam": ["/Game/City/RiverWalk/Falls/M_Rwf_Foam"],
    "mist": ["/Game/City/RiverWalk/Falls/M_Rwf_Mist"],
    "slide_teal": [LX + "M_Lifex_AwningTeal", LX + "M_Lifex_FruitGreen"],
    "slide_coral": [SF + "MI_SF_AwningRed", LX + "M_Lifex_FruitRed"],
    "navy": [LX + "M_Lifex_UmbNavy", LX + "M_Lifex_AwningTeal"],
    "cream": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "leaf": [LX + "M_Lifex_LeafA", LX + "M_Lifex_LeafB"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Stone"],
    "soil": [LX + "M_Lifex_Soil", "/Game/City/Plazas/M_PLZ_Soil"],
    "pool_water": ["/Game/City/Plazas/M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "bulb": [LX + "M_Lifex_BulbWarm", "/Game/City/Signage/M_SGN_GlowWarm"],
    "glow": ["/Game/City/Signage/M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "brass": [SF + "MI_SF_BrassGold"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

WATER_PREFIXES = ("rsrx_", "amrsx_", "amwpx_", "amcpx_", "bchrx_", "hrsx_", "hbcx_")
ROAD_WORDS = ("road", "asph", "street", "kerb", "curb", "walk", "pave", "junction", "tram",
              "r3rd", "cross", "lane")
NO_SHADOW = ("foam", "mist", "bulb", "glow", "glass", "fall", "pool_water")

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

MARGIN = 50.0
CHAN = 420.0            # flume channel width
WALL = 60.0             # channel wall thickness
WALL_TOP = 95.0         # channel wall top over the local water surface
WATER_D = 30.0          # water slab thickness (under SURFACE_H so it never blocks)
BED_D = 12.0            # channel bed slab thickness
LIFT_W = 300.0          # conveyor belt width
INSET = 800.0           # course pad stays this far inside its block line
MAX_COURSES = 2
WATER_GAP = 2600.0      # course centre stays this far from any resort/amenity water
WATER_CORNER = 1800.0   # pad corners stay this far from any resort/amenity water
SLOPE_RANGE = 350.0     # max traced-ground range over the course footprint

LOG = []
COUNT = {}
SKIPPED = []
RIDES = []              # (ride label, json dict) written at the end of a successful run
WATER_PTS = []          # resort/amenity water instance centres (x, y) found at run time
M = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
WORLD = None


def log(msg):
    LOG.append(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(float(sx), float(sy), float(sz)))


def ism_actor(label, mesh, mat, transforms, shadow=True):
    if isinstance(mesh, str):
        mesh = unreal.load_asset(mesh)
    if mesh is None:
        raise RuntimeError("mesh for %s did not load" % label)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    so = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(
        parent_handle=root, new_class=unreal.InstancedStaticMeshComponent, blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(mesh)
    if mat is not None:
        comp.set_material(0, mat)
    for _m in comp.get_materials():
        if _m is not None:
            mel.set_base_material_usage(_m.get_base_material(),
                                        unreal.MaterialUsage.MATUSSAGE_INSTANCED_STATIC_MESHES)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label if not label.startswith(P) else label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in MATS:
            raise KeyError("material key %r is not in MATS" % (mk,))
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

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

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor("%s_%s" % (label, mk), mesh, M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log("instanced %d pieces in %d actors; %d signs; %d lights" % (n, len(self.q), len(self.texts),
                                                                      len(self.lights)))
        self.q, self.texts, self.lights = {}, [], []


_USED_LABELS = set()


def uniq(label):
    n, k = label, 2
    while n in _USED_LABELS:
        n = "%s_%d" % (label, k)
        k += 1
    _USED_LABELS.add(n)
    return n


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces."""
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
    except Exception as e:  # noqa: BLE001
        log("  text alignment not set for %s: %s" % (label, e))
    try:
        if eal.does_asset_exist(TEXT_MAT):
            c.set_editor_property("text_material", unreal.load_asset(TEXT_MAT))
    except Exception as e:  # noqa: BLE001
        log("  text material not set for %s: %s" % (label, e))
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + uniq(label))
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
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
    a.set_actor_label(P + uniq(label))
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def ride_mark(label, x, y, z):
    """The WurkRide actor for job 290 at the launch: found by label too."""
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(x, y, z))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Rides")
    try:
        a.set_editor_property("tags", list(a.tags) + [unreal.Name("WurkRide")])
        log("  ride mark %s tagged WurkRide at (%.0f,%.0f,%.0f)" % (P + label, x, y, z))
    except Exception as e:  # noqa: BLE001
        log("  ride mark %s at (%.0f,%.0f,%.0f) (tag not set: %s; find it by label)" % (P + label, x, y, z, e))
    bump("ride marks")


def rel(ox, oy, yaw, lx, ly):
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward (downstream), ly left, z up from oz."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw + yaw, pitch, roll)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)

    def at3(self, lx, ly, lz):
        x, y = self.world(lx, ly)
        return (x, y, self.oz + lz)

    def aabb(self, lx0, lx1, ly0, ly1):
        """Axis-aligned world bounds of a local rect (course yaw is a multiple of 90)."""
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
    if unreal.load_asset(CUBE) is None or unreal.load_asset(CYL) is None \
            or unreal.load_asset(SPHERE) is None:
        raise RuntimeError("engine basic shapes did not load")
    log("materials: %d existing assets loaded, none created" % len(M))


def discover_resort_water():
    """Instance centres of resort/amenity/beach water, so the rapids never merge into a lagoon or
    pool. Read-only; an empty level just means no water to avoid."""
    pts = []
    for a in ea.get_all_level_actors():
        label = a.get_actor_label()
        if not label.startswith(WATER_PREFIXES) or "water" not in label.lower():
            continue
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            try:
                n = c.get_instance_count()
            except Exception:  # noqa: BLE001
                continue
            for i in range(n):
                try:
                    p = c.get_instance_transform(i, True).transform_location(unreal.Vector(0.0, 0.0, 0.0))
                except Exception:  # noqa: BLE001
                    continue
                pts.append((p.x, p.y))
    if len(pts) > 800:
        step = int(math.ceil(len(pts) / 800.0))
        pts = pts[::step]
    WATER_PTS.extend(pts)
    log("resort/amenity water found in level: %d instance centres (courses keep %d cm clear)"
        % (len(WATER_PTS), WATER_GAP))


def trace_hit(x, y, z_top=60000.0):
    """First non-HLOD hit below (x, y): (z, actor label or ''). Own-prefix actors are ignored."""
    ignore = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for _ in range(6):
        r = unreal.SystemLibrary.line_trace_single(
            WORLD, unreal.Vector(x, y, z_top), unreal.Vector(x, y, -20000.0),
            unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore, unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return (None, "")
        t = h.to_tuple()
        if not t[0]:
            return (None, "")
        a = t[9] if len(t) > 9 else None
        if a is None:
            return (t[5].z, "")
        cls = a.get_class().get_name()
        if cls.startswith("WorldPartitionHLOD") or "HLOD" in a.get_actor_label():
            ignore.append(a)
            continue
        return (t[5].z, a.get_actor_label() or "")
    return (None, "")


def nearest_water(x, y):
    best, best_d = None, 1e18
    for (px, py) in WATER_PTS:
        d = math.hypot(x - px, y - py)
        if d < best_d:
            best, best_d = (px, py), d
    return best, best_d


def bad_hit(label):
    """True when a trace hit means road, street furniture or water: never build a course on it."""
    t = (label or "").lower()
    if "water" in t:
        return True
    return any(w in t for w in ROAD_WORDS)


# Course plan, local frame: origin at the course centre, +lx downstream (west launch to east
# splash), heights over the pad top (PT). Footprint lx -3200..3200, ly -1900..1900.
COURSE_LX = (-3200.0, 3200.0)
COURSE_LY = (-1900.0, 1900.0)
START_POOL = (-1900.0, -700.0, 900.0, 900.0)    # centre lx, ly, size x, size y
START_WATER = 440.0                             # start pool water surface over PT
START_FLOOR = 280.0                             # start pool basin floor over PT
LAUNCH = (-1900.0, 150.0, 800.0, 900.0)         # launch deck rect (lx, ly, sx, sy), top PT+520
DECK_TOP = 520.0

SPLASH = (2600.0, 1150.0, 1000.0, 900.0)        # splash pool rect, water surface PT+40
SPLASH_WATER = 40.0
SAND = (2500.0, 1150.0, 1200.0, 1200.0)         # sand rim round the splash pool

# Flume centreline (lx, ly, water surface over PT). Two waterfall drops ride chutes down.
CENTRE = [
    (-1900.0, -700.0, 440.0),
    (-1100.0, -700.0, 425.0),
    (-400.0, -620.0, 410.0),
    (150.0, -400.0, 395.0),
    (550.0, -150.0, 380.0),     # lip of drop 1
    (810.0, 10.0, 200.0),       # base of drop 1
    (1200.0, 220.0, 190.0),
    (1600.0, 480.0, 175.0),
    (1950.0, 700.0, 160.0),     # lip of drop 2
    (2210.0, 860.0, 40.0),      # base of drop 2
    (2450.0, 1010.0, 40.0),     # splash entry
]
DROPS = (4, 8)                  # centreline segment indices that are waterfall chutes

# Conveyor lift: straight line from the splash side back up to the launch deck (local coords).
LIFT_A = (1650.0, 1580.0, 70.0)      # bottom (east, north of the splash pool)
LIFT_B = (-2320.0, 150.0, 530.0)     # top (at the launch deck west edge)


def build_channel(f, clear, rng, what):
    """The open flume: pitched bed and water per segment, trestle bents to the ground, side walls
    and coping on the runs, rocks with foam collars in the runs, rock gates and falling sheets on
    the drops. Returns ride sample points [(x, y, z)]."""
    ride = []
    n = len(CENTRE)
    for i in range(n - 1):
        ax, ay, az = CENTRE[i]
        bx, by, bz = CENTRE[i + 1]
        dx, dy, dz = bx - ax, by - ay, bz - az
        seg = math.sqrt(dx * dx + dy * dy)
        if seg < 1.0:
            continue
        yaw = math.degrees(math.atan2(dy, dx))
        mx, my = (ax + bx) / 2.0, (ay + by) / 2.0
        mz = (az + bz) / 2.0
        ln = seg + 16.0            # 8 cm past each joint: joints closed, minimal overlap
        is_drop = i in DROPS
        # bed + water follow the slope (pitch the boxes along the fall)
        pitch = -math.degrees(math.atan2(dz, seg)) if abs(dz) > 1.0 else 0.0
        wx, wy = f.world(mx, my)
        f.b.box("flume_bed", "granite", wx, wy, f.oz + mz - WATER_D - BED_D / 2.0,
                ln, CHAN + 2 * WALL, BED_D, f.yaw + yaw, pitch, 0.0)
        f.b.box("flume_water", "pool_water", wx, wy, f.oz + mz - WATER_D / 2.0,
                ln, CHAN, WATER_D, f.yaw + yaw, pitch, 0.0)
        bump("flume segments", 2)
        # trestle bent under the bed: posts to the traced ground, one crosshead under the bed
        nx, ny = -dy / seg, dx / seg
        for tk in (0.25, 0.5, 0.75):
            px = ax + dx * tk
            py = ay + dy * tk
            pz = (az + (bz - az) * tk) - WATER_D - BED_D
            ok_post = True
            for sgn in (-1.0, 1.0):
                wxp, wyp = f.world(px + nx * sgn * (CHAN / 2.0 - 40.0),
                                    py + ny * sgn * (CHAN / 2.0 - 40.0))
                gz = clear.ground(wxp, wyp)
                if gz is None:
                    log("%s: no ground under a flume trestle, bent skipped" % what)
                    ok_post = False
                    break
                f.b.cyl("flume_post", "timber_dark", wxp, wyp, (gz - 60.0 + f.oz + pz) / 2.0,
                        (f.oz + pz) - (gz - 60.0), 10.0)
            if ok_post:
                wxm, wym = f.world(px, py)
                f.b.box("flume_bent", "timber_dark", wxm, wym, f.oz + pz - 14.0,
                        60.0, CHAN + 2 * WALL + 60.0, 28.0, f.yaw + yaw, 0.0, 0.0)
                bump("flume bents")
        if is_drop:
            build_falls(f, rng, ax, ay, az, bx, by, bz, yaw)
        else:
            # side walls + coping sunk 8 cm into the wall tops on the runs
            for sgn in (-1.0, 1.0):
                ox, oy = mx + nx * sgn * (CHAN / 2.0 + WALL / 2.0), my + ny * sgn * (CHAN / 2.0 + WALL / 2.0)
                f.box("flume_wall", "stone", ox, oy, mz - WATER_D - 6.0, mz + WALL_TOP, ln, WALL, yaw=yaw)
                cx, cy = mx + nx * sgn * (CHAN / 2.0 + WALL + 22.0), my + ny * sgn * (CHAN / 2.0 + WALL + 22.0)
                f.box("flume_coping", "stone_white", cx, cy, mz + WALL_TOP - 8.0, mz + WALL_TOP + 4.0,
                      ln, 92.0, yaw=yaw)
            bump("flume walls", 2)
            bump("flume coping", 2)
            # rapids rocks in the run: stones bulging from the walls with foam collars;
            # the middle of the flume stays clear for the raft line
            for k in range(2):
                t = 0.3 + 0.4 * k + rng.uniform(-0.08, 0.08)
                px = ax + dx * t
                py = ay + dy * t + (CHAN / 2.0 - 45.0) * (1.0 if (i + k) % 2 else -1.0)
                pz = (az + (bz - az) * t) - 10.0
                rx = rng.uniform(50.0, 75.0)
                f.ell("rapids_rock", "granite", px, py, pz, rx, rng.uniform(45.0, 65.0),
                      rng.uniform(50.0, 80.0), yaw=rng.uniform(0.0, 180.0))
                f.ell("rapids_foam", "foam", px, py, pz + 8.0, rx + 50.0, rx + 40.0, 5.0)
                bump("rapids rocks", 2)
            # foam streaks on the water mid-run
            fx = ax + dx * 0.5
            fy = ay + dy * 0.5
            fz = (az + bz) / 2.0 + 3.0
            f.ell("run_foam", "foam", fx, fy, fz, 150.0, 90.0, 4.0, yaw=yaw)
            bump("foam streaks")
        # ride samples every half segment (float height just over the water)
        for t in (0.0, 0.5):
            sx = ax + dx * t
            sy = ay + dy * t
            sz = az + (bz - az) * t + 55.0
            wx2, wy2 = f.world(sx, sy)
            ride.append([round(wx2, 1), round(wy2, 1), round(f.oz + sz, 1)])
    ex, ey, ez = CENTRE[-1]
    wxe, wye = f.world(ex, ey)
    ride.append([round(wxe, 1), round(wye, 1), round(f.oz + ez + 55.0, 1)])
    return ride


def build_falls(f, rng, ax, ay, az, bx, by, bz, yaw):
    """One waterfall drop: rock gate towers from the pad flanking the chute, a sloped granite
    chute under the sheet, a falling water sheet, rock cheeks, a foam field and drifting mist."""
    mx, my = (ax + bx) / 2.0, (ay + by) / 2.0
    # rock gate: two towers of stacked stone + boulders flanking the chute, shrubs on top
    dx, dy = bx - ax, by - ay
    seg = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / seg, dx / seg
    for sgn in (-1.0, 1.0):
        gx = mx + nx * sgn * (CHAN / 2.0 + 170.0)
        gy = my + ny * sgn * (CHAN / 2.0 + 170.0)
        f.box("falls_tower", "stone", gx, gy, 2.0, 280.0, 220.0, 220.0, yaw=yaw)
        f.box("falls_tower2", "granite", gx, gy, 280.0, 440.0, 160.0, 160.0, yaw=yaw + 12.0)
        f.ell("falls_boulder", "granite", gx, gy, 480.0, 110.0, 95.0, 80.0, yaw=yaw)
        f.ell("falls_shrub", "leaf", gx, gy, 550.0, 55.0, 55.0, 45.0)
        bump("falls gates", 4)
    # chute slab under the sheet, pitched with the fall
    run = seg + 40.0
    drop = az - bz
    pitch = -math.degrees(math.atan2(drop, run))
    ln = math.hypot(run, drop) + 60.0
    wx, wy = f.world(mx, my)
    f.b.box("falls_chute", "granite", wx, wy, f.oz + (az + bz) / 2.0 - WATER_D - 8.0,
            ln, CHAN - 20.0, 16.0, f.yaw + yaw, pitch, 0.0)
    # falling sheet: glass-clear fall material from the lip to the lower water
    lip_z = az - 6.0
    base_z = bz + 4.0
    f.b.box("falls_sheet", "fall", wx, wy, f.oz + (lip_z + base_z) / 2.0,
            ln * 0.96, CHAN - 60.0, 10.0, f.yaw + yaw, pitch, 0.0)
    bump("falls sheets", 2)
    # foam field + mist at the base
    f.ell("falls_foam", "foam", bx, by, bz + 3.0, 280.0, CHAN / 2.0 + 40.0, 6.0, yaw=yaw)
    for k in range(3):
        f.ell("falls_mist", "mist", bx - 60.0 * k, by + (90.0 if k % 2 else -90.0), bz + 90.0 + 40.0 * k,
              90.0 - 15.0 * k, 70.0 - 10.0 * k, 55.0)
    bump("falls foam+mist", 4)
    # side rock walls along the chute, from the pad up past the lip
    for sgn in (-1.0, 1.0):
        ox = mx + nx * sgn * (CHAN / 2.0 + 60.0)
        oy = my + ny * sgn * (CHAN / 2.0 + 60.0)
        f.box("falls_cheek", "stone", ox, oy, 2.0, az + 120.0, 90.0, 90.0, yaw=yaw)
        bump("falls cheeks")


def stair_flight(f, top_lx, side_ly, deck_top, foot_gz, width=170.0):
    """A walkable straight stair from the traced ground up to the deck edge: treads, stringers,
    support posts to the traced ground, an outer handrail. Returns the foot lx."""
    rise = deck_top - foot_gz
    n = max(8, int(math.ceil(rise / 17.0)))
    tread = 30.0
    run = n * tread
    top_edge = top_lx
    for i in range(n):
        top_z = deck_top - (i + 1) * (rise / n)
        f.box("stair_tread", "timber", top_edge - (i + 0.5) * tread, side_ly,
              top_z - 11.0, top_z, tread + 2.0, width)
    mid_lx = top_edge - run / 2.0
    pitch_s = math.degrees(math.atan2(rise, run))
    for sy in (-1.0, 1.0):
        f.boxc("stair_stringer", "timber_dark", mid_lx, side_ly + sy * (width / 2.0 - 14.0),
               (deck_top + foot_gz) / 2.0 - 28.0, math.hypot(run, rise) + 60.0, 12.0, 30.0, pitch=pitch_s)
    rail_ly = side_ly + width / 2.0 - 8.0
    f.boxc("stair_rail", "steel", mid_lx, rail_ly, (deck_top + foot_gz) / 2.0 + 95.0,
           math.hypot(run, rise), 6.0, 6.0, pitch=pitch_s)
    for frac in (0.05, 0.5, 0.95):
        lx_p = top_edge - frac * run
        tz = deck_top - frac * rise
        f.cyl("stair_rail_post", "steel", lx_p, rail_ly, tz - 4.0, tz + 95.0, 3.0)
    bump("stair flights")
    return top_edge - run


def raft(f, lx, ly, base_z, yaw=0.0, tube_mk="navy"):
    """An inflatable raft on the deck: floor, four tube sides, two bench thwarts."""
    g = f.sub(lx, ly, yaw, z=base_z)
    g.box("raft_floor", "black", 0.0, 0.0, 0.0, 12.0, 230.0, 170.0)
    for sy in (-1.0, 1.0):
        g.cyl("raft_side", tube_mk, 0.0, sy * 105.0, 46.0 - 125.0, 46.0 + 125.0, 34.0, pitch=90.0)
    for sx in (-1.0, 1.0):
        g.cyl("raft_end", tube_mk, sx * 108.0, 0.0, 46.0 - 75.0, 46.0 + 75.0, 34.0, roll=90.0)
    for sx in (-50.0, 50.0):
        g.box("raft_thwart", "timber", sx, 0.0, 30.0, 42.0, 30.0, 150.0)
    bump("rafts")


def lifeguard(f, lx, ly, face_yaw, base_z):
    """A tall lifeguard chair facing face_yaw: splayed white legs, high seat with a navy cushion,
    a back rest, a small canopy roof and a red rescue board on the side."""
    gf = f.sub(lx, ly, face_yaw, z=base_z)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            gf.box("guard_leg", "white", sx * 62.0, sy * 48.0, 0.0, 258.0, 11.0, 11.0)
    gf.box("guard_floor", "white", 0.0, 0.0, 258.0, 270.0, 210.0, 160.0)
    gf.box("guard_back", "white", -100.0, 0.0, 270.0, 412.0, 11.0, 160.0)
    gf.box("guard_seat", "navy", -58.0, 0.0, 296.0, 312.0, 58.0, 118.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            gf.box("guard_roof_post", "white", sx * 108.0, sy * 72.0, 270.0, 414.0, 8.0, 8.0)
    gf.box("guard_roof", "cream", 0.0, 0.0, 414.0, 426.0, 256.0, 204.0)
    gf.box("guard_board", "slide_coral", 58.0, -38.0, 120.0, 240.0, 7.0, 44.0)
    bump("lifeguard chairs")


def planter(f, lx, ly, base_z, tag):
    """A coping-ringed stone planter with soil below the rim and a leafy shrub on the soil."""
    gf = f.sub(lx, ly, 0.0, z=base_z)
    gf.cyl("planter_pot", "planter", 0.0, 0.0, 0.0, 52.0, 55.0)
    gf.cyl("planter_rim", "stone_white", 0.0, 0.0, 52.0, 57.0, 57.0)
    gf.cyl("planter_soil", "soil", 0.0, 0.0, 40.0, 46.0, 49.0)
    gf.ell("shrub_core", "leaf", 0.0, 0.0, 72.0, 30.0, 30.0, 26.0)
    for k, (dx, dy) in enumerate(((-22.0, 0.0), (22.0, 0.0), (0.0, -22.0), (0.0, 22.0), (0.0, 0.0))):
        gf.ell("shrub_leaf", "leaf", dx, dy, 82.0 + (k % 2) * 10.0, 17.0, 17.0, 15.0)
    bump("planters")


def resort_palm(f, lx, ly, base_z, lean=0.0):
    """A small resort palm: a slightly leaning trunk in a sand mound, five arching fronds."""
    gf = f.sub(lx, ly, lean, z=base_z)
    gf.ell("palm_mound", "sand", 0.0, 0.0, 4.0, 70.0, 70.0, 12.0)
    gf.cyl("palm_trunk", "timber_dark", 0.0, 0.0, 10.0, 330.0, 11.0, pitch=lean)
    for k in range(5):
        ang = 72.0 * k
        gf.box("palm_frond", "leaf", 95.0, 0.0, 330.0, 348.0, 190.0, 26.0, yaw=ang, pitch=-14.0)
    bump("palms")


def lantern(f, lx, ly, base_z):
    """A black lantern post with a warm emissive globe and cap."""
    gf = f.sub(lx, ly, 0.0, z=base_z)
    gf.cyl("lantern_base", "black", 0.0, 0.0, 0.0, 2.5, 12.0)
    gf.cyl("lantern_post", "black", 0.0, 0.0, 2.5, 210.0, 2.6)
    gf.cyl("lantern_collar", "steel", 0.0, 0.0, 204.0, 208.0, 4.0)
    gf.cyl("lantern_globe", "bulb", 0.0, 0.0, 210.0, 226.0, 5.5)
    gf.cyl("lantern_cap", "black", 0.0, 0.0, 226.0, 227.5, 5.0)
    bump("lanterns")


def umbrella(f, lx, ly, base_z, mk="cream"):
    """A shade umbrella in grey-friendly fabric: pole, canopy disc and finial."""
    gf = f.sub(lx, ly, 0.0, z=base_z)
    gf.cyl("umb_pole", "timber_dark", 0.0, 0.0, 0.0, 250.0, 5.0)
    gf.cyl("umb_canopy", mk, 0.0, 0.0, 250.0, 268.0, 130.0)
    gf.cyl("umb_tip", "timber_dark", 0.0, 0.0, 268.0, 284.0, 3.0)
    bump("umbrellas")


def daybed(f, lx, ly, base_z, yaw, cushion_mk):
    """A low daybed: stone base, cushion, two bolster pillows."""
    g = f.sub(lx, ly, yaw, z=base_z)
    g.box("daybed_base", "white", 0.0, 0.0, 0.0, 38.0, 220.0, 130.0)
    g.box("daybed_cushion", cushion_mk, 0.0, 0.0, 38.0, 56.0, 210.0, 120.0)
    for sy in (-38.0, 38.0):
        g.box("daybed_bolster", "white", -80.0, sy, 56.0, 76.0, 30.0, 34.0)
    bump("daybeds")


def stool_row(f, lx, ly, base_z, yaw, n, gap, mk="navy"):
    """A row of round bar stools: disc seats on posts with foot discs, standing on the deck."""
    g = f.sub(lx, ly, yaw, z=base_z)
    for k in range(n):
        off = (k - (n - 1) / 2.0) * gap
        g.cyl("bar_stool_post", "black_metal", off, 0.0, 0.0, 78.0, 4.0)
        g.cyl("bar_stool_seat", mk, off, 0.0, 78.0, 88.0, 24.0)
        g.cyl("bar_stool_foot", "black_metal", off, 0.0, 0.0, 10.0, 16.0)
    bump("bar stools", n)


def sign_board(f, lx, ly, base_z, yaw, tag, line1, line2=""):
    """Two posts, a timber panel on a brass shoe (shoe intersects the panel, never coplanar),
    lit text on both faces."""
    g = f.sub(lx, ly, yaw, z=base_z)
    g.box("sign_post", "timber_dark", -190.0, 0.0, 0.0, 294.0, 10.0, 10.0)
    g.box("sign_post", "timber_dark", 190.0, 0.0, 0.0, 294.0, 10.0, 10.0)
    g.box("sign_shoe", "brass", 0.0, 0.0, 178.0, 186.0, 14.0, 366.0)
    g.box("sign_panel", "timber", 0.0, 0.0, 184.0, 294.0, 12.0, 360.0)
    g.text("sign_%s_a" % tag, line1, -6.6, 0.0, 242.0, 20.0, (255, 238, 205), yaw=-90.0)
    if line2:
        g.text("sign_%s_b" % tag, line2, 6.6, 0.0, 212.0, 14.0, (255, 238, 205), yaw=90.0)
    bump("sign boards")


def festoon_run(f, tops):
    """Wire runs between pole tops with a warm bulb every ~350 cm, sagging between poles."""
    for a, b in zip(tops, tops[1:] + tops[:1]):
        segs = max(2, int(math.ceil(math.hypot(b[0] - a[0], b[1] - a[1]) / 350.0)))
        prev = None
        for k in range(segs + 1):
            t = k / float(segs)
            sag = 45.0 * math.sin(math.pi * t)
            px = a[0] + (b[0] - a[0]) * t
            py = a[1] + (b[1] - a[1]) * t
            pz = a[2] + (b[2] - a[2]) * t - sag
            if prev is not None:
                mx, my, mz = (prev[0] + px) / 2.0, (prev[1] + py) / 2.0, (prev[2] + pz) / 2.0
                ln = math.hypot(px - prev[0], py - prev[1], pz - prev[2]) + 4.0
                yaw = math.degrees(math.atan2(py - prev[1], px - prev[0]))
                run = math.hypot(px - prev[0], py - prev[1])
                pitch = math.degrees(math.atan2(pz - prev[2], run)) if run > 1.0 else 0.0
                f.b.box("festoon_wire", "black", mx, my, mz, ln, 3.0, 3.0, yaw=yaw, pitch=pitch)
            if 0 < k < segs:
                f.b.ell("festoon_bulb", "bulb", px, py, pz - 8.0, 6.0, 6.0, 8.0)
                bump("festoon bulbs")
            prev = (px, py, pz)
    bump("festoon runs", 4)


def build_course(b, clear, cx, cy, yaw, block, tag, name, ride_n, rng):
    """One rapids course at (cx, cy). Returns (True, next ride_n)."""
    what = "rapids course %s on %s at (%.0f,%.0f)" % (tag, block, cx, cy)
    f0 = Frame(b, cx, cy, 0.0, yaw)
    # pad corners set every height: all four traced, dry, road-free
    corner_gs = []
    for (lx, ly) in ((COURSE_LX[0], COURSE_LY[0]), (COURSE_LX[0], COURSE_LY[1]),
                     (COURSE_LX[1], COURSE_LY[0]), (COURSE_LX[1], COURSE_LY[1])):
        gz = clear.ground(*f0.world(lx, ly))
        if gz is None:
            log("skip %s: no ground at a pad corner" % what)
            return (False, ride_n)
        corner_gs.append(gz)
    if max(corner_gs) - min(corner_gs) > SLOPE_RANGE:
        log("skip %s: pad ground range %.0f cm, too steep" % (what, max(corner_gs) - min(corner_gs)))
        return (False, ride_n)
    pad_top = max(corner_gs) + 20.0
    pad_bot = min(corner_gs) - 100.0
    f = Frame(b, cx, cy, pad_bot, yaw)
    base = pad_top - pad_bot
    # clearance boxes: west (launch + start pool + stairs + hut), channel, splash, south
    # (bar + signs), north (queue + sails + rack). Every pad-standing piece sits in one.
    west = f.aabb(-3350.0, -1150.0, -1300.0, 700.0)
    chan = f.aabb(-2000.0, 2500.0, -1100.0, 1900.0)
    spl = f.aabb(2150.0, 3250.0, 650.0, 1900.0)
    south = f.aabb(-3200.0, 3250.0, -1900.0, 600.0)
    north = f.aabb(-3200.0, -700.0, 500.0, 1900.0)
    z_hi = pad_bot + base + 1000.0
    for (bx0, bx1, by0, by1, bn) in (west + ("launch+start pool",),
                                     chan + ("flume+lift",),
                                     spl + ("splash pool",),
                                     south + ("bar+south",),
                                     north + ("queue+north",)):
        if not clear.is_clear(bx0, bx1, by0, by1, pad_bot - 120.0, z_hi, margin=MARGIN,
                              what="%s %s" % (what, bn)):
            return (False, ride_n)
    # ---- build: stone pad + lighter cap (cap overlaps the pad top, never coplanar)
    f.box("course_pad", "stone", 0.0, 0.0, 0.0, base, 6400.0, 3800.0)
    f.box("course_cap", "deck", 0.0, 0.0, base, base + 6.0, 6410.0, 3810.0)
    # start pool: basin floor, water, stone rim walls, coping sunk into the wall tops.
    # The east wall is two stubs: the flume leaves through the middle.
    spx, spy, spsx, spsy = START_POOL
    fx0, fx1 = spx - spsx / 2.0, spx + spsx / 2.0
    fy0, fy1 = spy - spsy / 2.0, spy + spsy / 2.0
    f.box("start_floor", "granite", spx, spy, base + START_FLOOR, base + START_FLOOR + 20.0, spsx, spsy)
    f.box("start_water", "pool_water", spx, spy, base + START_WATER - WATER_D, base + START_WATER,
          spsx - 160.0, spsy - 160.0)
    for (wx, wy, wsx, wsy) in (((spx, fy0 + 30.0, spsx, 60.0), (spx, fy1 - 30.0, spsx, 60.0),
                                (fx0 + 30.0, spy, 60.0, spsy))):
        f.box("start_wall", "stone", wx, wy, base, base + START_WATER + 30.0, wsx, wsy)
        f.box("start_coping", "stone_white", wx, wy, base + START_WATER + 22.0,
              base + START_WATER + 34.0, wsx + 32.0, wsy + 32.0)
    for (wy, wsy) in ((fy0 + (spsy - 560.0) / 4.0, (spsy - 560.0) / 2.0),
                      (fy1 - (spsy - 560.0) / 4.0, (spsy - 560.0) / 2.0)):
        f.box("start_wall", "stone", fx1 - 30.0, wy, base, base + START_WATER + 30.0, 60.0, wsy)
        f.box("start_coping", "stone_white", fx1 - 30.0, wy, base + START_WATER + 22.0,
              base + START_WATER + 34.0, 92.0, wsy + 32.0)
    bump("start pool")
    # launch deck: timber posts, planked deck (planks overlap the deck top), rails with gaps at
    # the stairs (west, south of the belt) and the belt entry (west, at the belt)
    ldx, ldy, ldsx, ldsy = LAUNCH
    for dx in (-ldsx / 2.0 + 60.0, ldsx / 2.0 - 60.0):
        for dy in (-ldsy / 2.0 + 60.0, ldsy / 2.0 - 60.0):
            f.cyl("launch_post", "timber_dark", ldx + dx, ldy + dy, base + 2.0, base + DECK_TOP - 10.0, 16.0)
    f.box("launch_deck", "timber_dark", ldx, ldy, base + DECK_TOP - 22.0, base + DECK_TOP, ldsx, ldsy)
    for i in range(16):
        mat = "timber" if (i % 4) else "timber_dark"
        f.box("deck_plank", mat, ldx, ldy - ldsy / 2.0 + 28.0 + i * 56.0,
              base + DECK_TOP - 4.0, base + DECK_TOP + 4.0, ldsx, 52.0)

    def rail_run(lx0, ly0, lx1, ly1):
        ln = math.hypot(lx1 - lx0, ly1 - ly0)
        if ln < 30.0:
            return
        yawr = math.degrees(math.atan2(ly1 - ly0, lx1 - lx0))
        mx, my = (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0
        for dz, th in ((108.0, 7.0), (58.0, 5.0)):
            f.boxc("launch_rail", "steel", mx, my, base + DECK_TOP + 4.0 + dz, ln, th, th, yaw=yawr)
        for (qx, qy) in ((lx0, ly0), (mx, my), (lx1, ly1)):
            f.cyl("launch_rail_post", "steel", qx, qy, base + DECK_TOP - 4.0, base + DECK_TOP + 114.0, 3.5)

    lx0, lx1 = ldx - ldsx / 2.0, ldx + ldsx / 2.0
    ly0, ly1 = ldy - ldsy / 2.0, ldy + ldsy / 2.0
    rail_run(lx0, ly0, lx0, -235.0)                # west rail stubs (gaps: stairs, belt entry)
    rail_run(lx0, 300.0, lx0, ly1)
    rail_run(lx0, ly1, lx1, ly1)                  # north rail: full
    rail_run(lx1, ly0, lx1, ly1)                  # east rail: full (over the pool rim)
    rail_run(lx0, ly0, -2060.0, ly0)             # south rail stubs (gap: pool steps)
    rail_run(-1740.0, ly0, lx1, ly0)
    # walkable stairs from the pad up to the launch deck west edge (south of the belt entry)
    foot_wx, foot_wy = f.world(lx0 - 1000.0, -150.0)
    foot_gz = clear.ground(foot_wx, foot_wy)
    if foot_gz is None:
        foot_gz = pad_top
        log("%s: no ground at the stair foot, flight height taken from the pad" % what)
    stair_flight(f, lx0, -150.0, base + DECK_TOP, foot_gz - pad_bot)
    # entry steps off the deck south edge down into the start pool + handrails
    for k, top in enumerate((470.0, 400.0, 340.0)):
        f.box("pool_step", "stone_white", -1900.0, -327.0 - 55.0 * k, base + top - 70.0,
              base + top, 320.0, 55.0)
    for sx in (-2060.0, -1740.0):
        f.cyl("pool_rail", "steel", sx, -310.0, base + 440.0, base + 560.0, 3.5)
        f.cyl("pool_rail", "steel", sx, -430.0, base + 330.0, base + 450.0, 3.5)
        f.box("pool_rail_bar", "steel", sx, -370.0, base + 501.0, base + 509.0,
              math.hypot(120.0, 110.0), 8.0, yaw=90.0, pitch=-42.5)
    bump("launch deck")
    # queue: switchback rails on the north side under two shade sails
    for qy in (1500.0, 1100.0):
        for qx in (-3050.0, -2300.0, -1550.0, -800.0):
            f.cyl("queue_post", "steel", qx, qy, base + 2.0, base + 111.0, 3.5)
        f.box("queue_rail", "steel", -1925.0, qy, base + 96.0, base + 104.0, 2300.0, 6.0)
        f.box("queue_rail", "steel", -1925.0, qy, base + 56.0, base + 62.0, 2300.0, 5.0)
    f.box("queue_rail", "steel", -800.0, 1300.0, base + 96.0, base + 104.0, 6.0, 406.0)
    # connector rails from the queue lanes toward the stair foot
    f.box("queue_rail", "steel", -1900.0, 700.0, base + 96.0, base + 104.0, 2300.0, 6.0)
    for qx in (-3050.0, -2300.0, -1550.0, -800.0):
        f.cyl("queue_post", "steel", qx, 700.0, base + 2.0, base + 111.0, 3.5)
    bump("queue rails")
    for (sx, sy) in ((-2300.0, 1300.0), (-1200.0, 900.0)):
        for (dx, dy) in ((-420.0, -300.0), (420.0, -300.0), (-420.0, 300.0), (420.0, 300.0)):
            f.cyl("sail_pole", "timber_dark", sx + dx, sy + dy, base + 2.0, base + 330.0, 7.0)
        f.box("shade_sail", "cream", sx, sy, base + 310.0, base + 322.0, 960.0, 720.0, yaw=8.0, pitch=4.0)
        f.box("sail_trim", "steel", sx, sy, base + 302.0, base + 310.0, 970.0, 730.0, yaw=8.0, pitch=4.0)
    bump("shade sails", 2)
    # the flume channel with rocks, foam and the two waterfall drops
    ride = build_channel(f, clear, rng, what)
    # splash pool: sand rim, basin floor, water, stone walls (west wall split for the entry),
    # sand coping, foam at the entry, buoy arc
    scx, scy, scsx, scsy = SPLASH
    snx, sny, snsx, snsy = SAND
    sx0, sx1 = scx - scsx / 2.0, scx + scsx / 2.0
    sy0, sy1 = scy - scsy / 2.0, scy + scsy / 2.0
    f.box("splash_sand", "sand", snx, sny, base, base + 14.0, snsx, snsy)
    f.box("splash_floor", "granite", scx, scy, base + 8.0, base + 20.0, scsx, scsy)
    f.box("splash_water", "pool_water", scx, scy, base + SPLASH_WATER - 31.0, base + SPLASH_WATER - 1.0,
          scsx - 260.0, scsy - 260.0)
    for (wx, wy, wsx, wsy) in (((scx, sy0 + 30.0, scsx, 60.0), (scx, sy1 - 30.0, scsx, 60.0),
                                (sx1 - 30.0, scy, 60.0, scsy))):
        f.box("splash_wall", "stone", wx, wy, base + 14.0, base + SPLASH_WATER + 40.0, wsx, wsy)
    for (wy, wsy) in ((sy0 + (scsy - 500.0) / 4.0, (scsy - 500.0) / 2.0),
                      (sy1 - (scsy - 500.0) / 4.0, (scsy - 500.0) / 2.0)):
        f.box("splash_wall", "stone", sx0 + 30.0, wy, base + 14.0, base + SPLASH_WATER + 40.0,
              60.0, wsy)
    for (wx, wy, wsx, wsy) in (((scx, sy0 + 30.0, scsx + 32.0, 92.0), (scx, sy1 - 30.0, scsx + 32.0, 92.0),
                                (sx1 - 30.0, scy, 92.0, scsy + 32.0))):
        f.box("splash_coping", "sand", wx, wy, base + SPLASH_WATER + 32.0, base + SPLASH_WATER + 44.0,
              wsx, wsy)
    f.ell("splash_foam", "foam", sx0 + 200.0, scy, base + SPLASH_WATER - 4.0, 260.0, 200.0, 5.0)
    for k, ang in enumerate((200.0, 250.0, 290.0, 340.0)):
        f.ell("splash_buoy", "slide_coral" if k % 2 else "white",
              sx0 + 320.0 + 200.0 * math.cos(math.radians(ang)),
              scy + 200.0 * math.sin(math.radians(ang)),
              base + SPLASH_WATER - 10.0, 22.0, 22.0, 26.0)
    bump("splash pool")
    # conveyor lift from the splash side back up to the launch deck: pitched bed the belt sits
    # on, side channels, trestle posts (only where the pad under them is clear), bottom station
    # deck, top landing roof on pad-standing posts
    ax, ay, az = LIFT_A
    bx, by, bz = LIFT_B
    ldx_, ldy_ = bx - ax, by - ay
    lift_len = math.hypot(ldx_, ldy_)
    lift_yaw = math.degrees(math.atan2(ldy_, ldx_))
    lift_pitch = math.degrees(math.atan2(bz - az, lift_len))
    mx, my, mz = (ax + bx) / 2.0, (ay + by) / 2.0, (az + bz) / 2.0
    f.box("lift_bed", "black_metal", mx, my, base + mz - 46.0, base + mz - 22.0, lift_len, LIFT_W,
          yaw=lift_yaw, pitch=lift_pitch)
    f.box("lift_belt", "black", mx, my, base + mz - 24.0, base + mz - 10.0, lift_len, LIFT_W - 60.0,
          yaw=lift_yaw, pitch=lift_pitch)
    # cross slats on the belt so it reads as a conveyor, not a flat block
    nslat = max(8, int(lift_len / 100.0))
    for k in range(nslat + 1):
        t = k / float(nslat)
        sx = ax + ldx_ * t
        sy = ay + ldy_ * t
        sz = az + (bz - az) * t - 7.0
        wx, wy = f.world(sx, sy)
        f.b.box("lift_slat", "black_metal", wx, wy, f.oz + base + sz, 10.0, LIFT_W - 60.0, 6.0,
                f.yaw + lift_yaw, lift_pitch, 0.0)
    bump("lift slats", nslat + 1)
    cosa, sina = math.cos(math.radians(lift_yaw)), math.sin(math.radians(lift_yaw))
    for sgn in (-1.0, 1.0):
        ox, oy = -sina * sgn * (LIFT_W / 2.0), cosa * sgn * (LIFT_W / 2.0)
        wx, wy = f.world(mx + ox, my + oy)
        f.b.box("lift_channel", "steel", wx, wy, f.oz + base + mz + 27.0, lift_len, 14.0, 70.0,
                f.yaw + lift_yaw, lift_pitch, 0.0)
    bump("lift bed+belt+channels")
    # trestle posts under the lift every ~800 cm down to traced ground (a post whose own spot
    # is not clear is skipped, so the lift never lands on another job's piece)
    npost = max(3, int(lift_len / 800.0))
    for k in range(npost + 1):
        t = k / float(npost)
        px = ax + ldx_ * t
        py = ay + ldy_ * t
        pz = az + (bz - az) * t - 44.0
        post_ok = True
        for sgn in (-1.0, 1.0):
            ox, oy = -sina * sgn * (LIFT_W / 2.0 - 20.0), cosa * sgn * (LIFT_W / 2.0 - 20.0)
            wx, wy = f.world(px + ox, py + oy)
            gz = clear.ground(wx, wy)
            if gz is None or not clear.is_clear(wx - 20.0, wx + 20.0, wy - 20.0, wy + 20.0,
                                                gz - 60.0, f.oz + base + pz + 10.0, margin=10.0,
                                                what="%s lift post %d" % (what, k)):
                post_ok = False
                break
        if not post_ok:
            log("%s: lift post %d spot not clear, post skipped" % (what, k))
            continue
        for sgn in (-1.0, 1.0):
            ox, oy = -sina * sgn * (LIFT_W / 2.0 - 20.0), cosa * sgn * (LIFT_W / 2.0 - 20.0)
            wx, wy = f.world(px + ox, py + oy)
            gz = clear.ground(wx, wy)
            f.b.cyl("lift_post", "steel", wx, wy, (gz - 60.0 + f.oz + base + pz) / 2.0,
                    (f.oz + base + pz) - (gz - 60.0), 9.0)
        bump("lift posts", 2)
    # bottom station: stone base + timber top by the splash rim; top landing: roof on
    # pad-standing posts over the belt end (the belt runs onto the launch deck, no deck box to
    # clash with the launch planks)
    f.box("lift_station_base", "stone", ax, ay, base + 2.0, base + 40.0, 500.0, 560.0)
    f.box("lift_station_top", "timber_dark", ax, ay, base + 40.0, base + 52.0, 510.0, 570.0)
    for (dx, dy) in ((-200.0, -230.0), (200.0, -230.0), (-200.0, 230.0), (200.0, 230.0)):
        f.cyl("lift_roof_post", "timber_dark", bx + dx, by + dy, base + 2.0, base + bz + 320.0, 12.0)
    f.box("lift_roof", "timber", bx, by, base + bz + 320.0, base + bz + 334.0, 560.0, 620.0)
    f.box("lift_roof_trim", "steel", bx, by, base + bz + 312.0, base + bz + 320.0, 570.0, 630.0)
    bump("lift stations")
    # footbridge over run A: posts, planked deck, glass rails, steps down both ends
    bfx, bfy = -800.0, -700.0
    bf = f.sub(bfx, bfy, 90.0)
    bdeck = base + 425.0 + WALL_TOP + 24.0
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            bf.box("bridge_post", "stone", sx * (CHAN / 2.0 + 190.0), sy * 105.0,
                   base + 2.0, bdeck - 10.0, 30.0, 30.0)
    bf.box("bridge_deck", "timber_dark", 0.0, 0.0, bdeck - 10.0, bdeck, CHAN + 560.0, 260.0)
    for i in range(9):
        mat = "timber" if (i % 4) else "timber_dark"
        bf.box("bridge_plank", mat, 0.0, -120.0 + i * 30.0, bdeck - 4.0, bdeck + 4.0, CHAN + 560.0, 26.0)
    for sy in (-1.0, 1.0):
        bf.box("bridge_glass", "glass", 0.0, sy * 124.0, bdeck, bdeck + 82.0, CHAN + 420.0, 3.0)
        bf.box("bridge_rail_top", "steel", 0.0, sy * 124.0, bdeck + 85.0, bdeck + 92.0, CHAN + 460.0, 7.0)
        for k in range(5):
            bf.box("bridge_rail_post", "steel", -(CHAN / 2.0 + 190.0) + (CHAN + 380.0) * k / 4.0,
                   sy * 124.0, bdeck, bdeck + 88.0, 6.0, 6.0)
    for sx in (-1.0, 1.0):                    # steps descend outward from each deck end
        end = CHAN / 2.0 + 280.0
        for k, top in enumerate((86.0, 58.0, 30.0)):
            bf.box("bridge_step", "deck", sx * (end + 22.0 + 44.0 * k), 0.0, base, base + top,
                   44.0, 220.0)
    bump("footbridges")
    # lookout bar deck south of the flume: timber deck, counter, stools, umbrellas, daybeds
    bar = f.sub(300.0, -1250.0, 0.0, z=0.0)
    bar.box("bar_deck", "timber_dark", 0.0, 0.0, base + 2.0, base + 20.0, 1200.0, 900.0)
    for i in range(9):
        bar.box("bar_plank", "timber" if (i % 3) else "timber_dark", -550.0 + i * 137.0, 0.0,
                base + 18.0, base + 24.0, 130.0, 900.0)
    bar.box("bar_counter_front", "stone", 0.0, -280.0, base + 20.0, base + 122.0, 560.0, 40.0)
    bar.box("bar_counter_top", "timber_dark", 0.0, -260.0, base + 114.0, base + 130.0, 620.0, 120.0)
    bar.box("bar_back", "timber_dark", 0.0, -420.0, base + 20.0, base + 260.0, 560.0, 30.0)
    bar.box("bar_shelf", "timber", 0.0, -400.0, base + 130.0, base + 140.0, 520.0, 44.0)
    for k in range(4):
        bar.cyl("bar_bottle", "glass", -180.0 + k * 120.0, -400.0, base + 136.0, base + 164.0, 5.0)
    bump("lookout bar")
    stool_row(bar, 0.0, -80.0, base + 20.0, 0.0, 4, 140.0)
    umbrella(bar, -380.0, 180.0, base + 20.0, mk="cream")
    umbrella(bar, 380.0, 180.0, base + 20.0, mk="navy")
    daybed(bar, -380.0, -80.0, base + 20.0, 90.0, "slide_teal")
    daybed(bar, 380.0, -80.0, base + 20.0, 90.0, "slide_coral")
    # operator hut on the pad south-west of the launch deck, raft rack by the queue
    hz = base + 2.0
    f.box("hut_floor", "timber_dark", -2600.0, -800.0, hz, hz + 12.0, 300.0, 260.0)
    for (dx, dy) in ((-140.0, -120.0), (140.0, -120.0), (-140.0, 120.0), (140.0, 120.0)):
        f.cyl("hut_post", "timber_dark", -2600.0 + dx, -800.0 + dy, hz + 12.0, hz + 320.0, 7.0)
    f.box("hut_counter", "timber", -2600.0, -800.0, hz + 12.0, hz + 106.0, 260.0, 40.0)
    f.box("hut_shelf", "timber_dark", -2600.0, -800.0, hz + 106.0, hz + 116.0, 260.0, 44.0)
    f.box("hut_roof", "timber", -2600.0, -800.0, hz + 320.0, hz + 334.0, 360.0, 320.0)
    f.box("hut_roof_trim", "steel", -2600.0, -800.0, hz + 312.0, hz + 320.0, 370.0, 330.0)
    f.box("hut_sign_board", "timber_dark", -2600.0, -795.0, hz + 228.0, hz + 292.0, 220.0, 8.0)
    f.text("hut_sign_%s" % tag, "RAPIDS CREW", -2600.0, -790.4, hz + 260.0, 16.0, (255, 238, 205), yaw=90.0)
    bump("operator hut")
    rf = f.sub(-100.0, 1400.0, 15.0, z=0.0)
    for sx in (-1.0, 1.0):
        rf.box("rack_leg", "timber_dark", sx * 110.0, 0.0, base + 2.0, base + 130.0, 12.0, 300.0)
    rf.box("rack_bar", "steel", 0.0, 0.0, base + 120.0, base + 132.0, 240.0, 12.0)
    for k in range(3):
        raft(rf, 0.0, -80.0 + 80.0 * k, base + 132.0, yaw=0.0,
             tube_mk="navy" if k % 2 else "slide_teal")
    bump("raft rack")
    # lifeguard chair facing the second drop and splash, planters, palms, lanterns
    lifeguard(f, 2450.0, 200.0, 35.0, base + 2.0)
    for (plx, ply, ptag) in ((-2900.0, -1500.0, tag + "s"), (2900.0, -1500.0, tag + "n"),
                             (-2900.0, 200.0, tag + "w"), (1700.0, 300.0, tag + "e")):
        pgz = clear.ground(*f.world(plx, ply))
        if pgz is None:
            log("%s: no ground at planter (%s), skipped" % (what, ptag))
        else:
            planter(f.sub(plx, ply, 0.0, z=pgz - pad_bot), 0.0, 0.0, 0.0, ptag)
    for (plx, ply, lean) in ((-2400.0, 1650.0, 3.0), (2400.0, -1650.0, -3.0), (2900.0, 300.0, 2.0)):
        pgz = clear.ground(*f.world(plx, ply))
        if pgz is None:
            log("%s: no ground at a palm, skipped" % what)
        else:
            resort_palm(f.sub(plx, ply, 0.0, z=pgz - pad_bot), 0.0, 0.0, 0.0, lean=lean)
    for (lgx, lgy) in ((-3100.0, 1700.0), (3100.0, 1700.0), (-3100.0, -1700.0), (3100.0, -1700.0),
                       (-1500.0, -1500.0), (1500.0, -1500.0)):
        lgz = clear.ground(*f.world(lgx, lgy))
        if lgz is None:
            log("%s: no ground at a lantern, skipped" % what)
        else:
            lantern(f.sub(lgx, lgy, 0.0, z=lgz - pad_bot), 0.0, 0.0, 0.0)
    # name boards: one at the queue entry on the pad, one by the splash on traced ground
    sign_board(f, -3200.0, 1650.0, base + 2.0, 0.0, tag + "q", name, "RAFT RIDE")
    sgz = clear.ground(*f.world(2900.0, 1750.0))
    if sgz is None:
        log("%s: no ground at the splash sign, skipped" % what)
    else:
        g = f.sub(2900.0, 1750.0, -117.0, z=sgz - pad_bot)
        g.box("sign_post", "timber_dark", -190.0, 0.0, 0.0, 294.0, 10.0, 10.0)
        g.box("sign_post", "timber_dark", 190.0, 0.0, 0.0, 294.0, 10.0, 10.0)
        g.box("sign_shoe", "brass", 0.0, 0.0, 178.0, 186.0, 14.0, 366.0)
        g.box("sign_panel", "timber", 0.0, 0.0, 184.0, 294.0, 12.0, 360.0)
        g.text("sign_%s_c" % tag, name, -6.6, 0.0, 242.0, 20.0, (255, 238, 205), yaw=-90.0)
        g.text("sign_%s_d" % tag, "SPLASH POOL", 6.6, 0.0, 212.0, 14.0, (255, 238, 205), yaw=90.0)
        bump("sign boards")
    # festoon poles at the pad corners + wire runs with bulbs; lights over launch, drop, splash
    tops = []
    for (px, py) in ((-3050.0, -1750.0), (3050.0, -1750.0), (3050.0, 1750.0), (-3050.0, 1750.0)):
        f.cyl("festoon_pole", "timber_dark", px, py, base + 2.0, base + 386.0, 9.0)
        tops.append(f.at3(px, py, base + 386.0))
    bump("festoon poles", 4)
    festoon_run(f, tops)
    f.light("launch_light_%s" % tag, ldx, ldy, base + DECK_TOP + 240.0, 320.0, 1100.0)
    f.light("drop_light_%s" % tag, 680.0, -70.0, base + 700.0, 280.0, 1000.0)
    f.light("splash_light_%s" % tag, 2450.0, 1010.0, base + SPLASH_WATER + 260.0, 280.0, 1000.0,
            rgb=(190, 225, 255))
    # ride handover (job 290): flume centreline at float height + WurkRide at the launch
    top = [ride[0][0], ride[0][1], ride[0][2] + 30.0]
    ext = [ride[-1][0], ride[-1][1], ride[-1][2]]
    RIDES.append(("ride_%d" % (ride_n + 1),
                  {"job": "par_resort_river_rapids", "ride": "%sride_%d" % (P, ride_n + 1),
                   "prefix": P, "n": ride_n + 1, "kind": "rapids", "type": "flume", "name": name,
                   "width": CHAN, "width_cm": CHAN,
                   "top": top, "exit": ext, "points": ride}))
    lx0r, ly0r, lz0r = CENTRE[0]
    ride_mark("ride_%d" % (ride_n + 1), *f.at3(lx0r, ly0r, lz0r + 120.0))
    # claim the whole footprint so later courses keep clear
    qx0, qx1, qy0, qy1 = f.aabb(COURSE_LX[0], COURSE_LX[1], COURSE_LY[0], COURSE_LY[1])
    clear.claim(qx0, qx1, qy0, qy1, pad_bot - 120.0, z_hi)
    log("%s: built '%s'; deck %.0f cm over the pad, 2 waterfall drops, conveyor lift, splash pool"
        % (what, name, DECK_TOP))
    return (True, ride_n + 1)


def gen_spots(clear, b, blocks):
    """Candidate course centres on a lattice inside the resort blocks. A candidate must stand on
    traced ground at the centre, corners and flume mid-samples (never water, never a road), keep
    clear of resort/amenity water, sit outside the River Walk keep-out, and fit its whole
    footprint inside the block with INSET to spare."""
    rng = random.Random(OP.seed("par_resort_river_rapids-spots"))
    spots = []
    mids = [(-1900.0, -700.0), (150.0, -400.0), (810.0, 10.0), (1950.0, 700.0), (2450.0, 1010.0)]
    for block in blocks:
        x0, x1, y0, y1 = OP.block(block)
        cyaw = [0.0, 90.0, 180.0, 270.0]
        rng.shuffle(cyaw)
        for yaw in cyaw:
            r = math.radians(yaw)
            ca, sa = abs(math.cos(r)), abs(math.sin(r))
            hx = 3450.0 * ca + 2150.0 * sa
            hy = 3450.0 * sa + 2150.0 * ca
            gx = x0 + INSET + hx
            while gx <= x1 - INSET - hx:
                gy = y0 + INSET + hy
                while gy <= y1 - INSET - hy:
                    if RWK.rw_keepout(gx, gy):
                        gy += 1500.0
                        continue
                    gz = clear.ground(gx, gy)
                    if gz is None:
                        gy += 1500.0
                        continue
                    _nb, _d = nearest_water(gx, gy)
                    if _nb is None:
                        _d = 1e18
                    if _d < WATER_GAP:
                        gy += 1500.0
                        continue
                    f0 = Frame(b, gx, gy, gz, yaw)
                    ok = True
                    for (mlx, mly) in mids:
                        wx, wy = f0.world(mlx, mly)
                        hz = clear.ground(wx, wy)
                        if hz is None:
                            ok = False
                            break
                        _hit_z, hit_label = trace_hit(wx, wy)
                        if bad_hit(hit_label):
                            ok = False
                            break
                    if not ok:
                        gy += 1500.0
                        continue
                    for (clx, cly) in ((COURSE_LX[0], COURSE_LY[0]),
                                       (COURSE_LX[0], COURSE_LY[1]),
                                       (COURSE_LX[1], COURSE_LY[0]),
                                       (COURSE_LX[1], COURSE_LY[1])):
                        wx, wy = f0.world(clx, cly)
                        hz = clear.ground(wx, wy)
                        if hz is None:
                            ok = False
                            break
                        _hit_z, hit_label = trace_hit(wx, wy)
                        if bad_hit(hit_label):
                            ok = False
                            break
                        _cb, _cd = nearest_water(wx, wy)
                        if _cb is not None and _cd < WATER_CORNER:
                            ok = False
                            break
                    if not ok:
                        gy += 1500.0
                        continue
                    corner_gs = [clear.ground(*f0.world(lx, ly))
                                 for (lx, ly) in ((COURSE_LX[0], COURSE_LY[0]),
                                                  (COURSE_LX[0], COURSE_LY[1]),
                                                  (COURSE_LX[1], COURSE_LY[0]),
                                                  (COURSE_LX[1], COURSE_LY[1]))]
                    if any(g is None for g in corner_gs):
                        gy += 1500.0
                        continue
                    if max(corner_gs) - min(corner_gs) > SLOPE_RANGE:
                        gy += 1500.0
                        continue
                    spots.append((gx, gy, yaw, block, rng.random()))
                    gy += 1500.0
                gx += 1500.0
    spots.sort(key=lambda s: (s[3], s[4]))
    return spots


def write_rides():
    """Write the flume centrelines for job 290's ride system (the rideable handover)."""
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
    global WORLD
    WORLD = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    load_materials()              # before anything is destroyed: a missing material stops the run intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log("removed %d old %s* actors (no other actor touched)" % (len(gone), P))
    clear = CC.Clearance(own_prefix=P, log=log)
    discover_resort_water()
    names = ["RAGING RAPIDS", "COCONUT PLUNGE", "TIDAL RUSH", "PALM TORRENT"]
    blocks = DP.theme_blocks("resort")
    log("district 'resort': %d blocks: %s" % (len(blocks), ", ".join(sorted(blocks))))
    batch = Batch()
    made, ride_n = 0, 0
    rng = random.Random(OP.seed("par_resort_river_rapids-names"))
    rng.shuffle(names)
    spots = gen_spots(clear, batch, blocks)
    log("%d candidate dry resort spots" % len(spots))
    for (cx, cy, yaw, block, _r) in spots:
        if made >= MAX_COURSES:
            break
        tag = "rapids%d" % (made + 1)
        name = names.pop() if names else "RAPIDS %d" % (made + 1)
        local = Batch()
        before = len(RIDES)
        try:
            ok, ride_n = build_course(local, clear, cx, cy, yaw, block, tag, name, ride_n,
                                     random.Random(OP.seed("par_resort_river_rapids-%s" % tag)))
        except Exception as e:  # noqa: BLE001
            log("FAILED %s: %s\n%s" % (tag, e, traceback.format_exc()[-1500:]))
            SKIPPED.append("course %s (error)" % tag)
            for _label, _js in RIDES[before:]:
                for a in ea.get_all_level_actors():
                    if a.get_actor_label() == P + _label:
                        ea.destroy_actor(a)
            del RIDES[before:]
            continue
        if not ok:
            del RIDES[before:]
            continue
        batch.merge(local)
        made += 1
    batch.flush()
    try:
        write_rides()
    except Exception as e:  # noqa: BLE001
        log("FAILED writing ride json: %s\n%s" % (e, traceback.format_exc()[-1500:]))
        SKIPPED.append("ride json (error)")
    log("placed: " + (", ".join("%s %d" % (k, v) for k, v in sorted(COUNT.items())) or "none"))
    log("courses built: %d of up to %d; rides: %d; ride jsons: %d" % (made, MAX_COURSES, len(RIDES), len(RIDES)))
    log("skipped: " + (", ".join(SKIPPED) or "none") + "; spots not clear: %d" % clear.skipped)
    log("nothing hidden, no existing actor moved or removed; only %s* actors from the previous run destroyed" % P)


try:
    run()
except Exception:  # noqa: BLE001
    log("FAILED:\n" + traceback.format_exc()[-2600:])
try:
    with open(LOG_PATH, "w", encoding="utf-8") as _f:
        _f.write("\n".join(LOG) + "\n")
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
