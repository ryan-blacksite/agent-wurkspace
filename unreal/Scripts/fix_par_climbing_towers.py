"""par_climbing_towers (SWARM.md job 873, label prefix pctwx_, folder City/Paradise/ClimbingTowers):
Rideable climbing towers by the beach: tall climbing walls with auto belays, a viewing deck, a
juice bar (rideable: climbable).

Job row, word for word: "Rideable climbing towers by the beach: tall climbing walls with auto
belays, a viewing deck, a juice bar (rideable: climbable) | `pctwx_` | `City/Paradise/ClimbingTowers`
|  | open"

Ryan's utopia rule (SWARM.md, Dec 13): the city is a utopia loaded with places to hang out, added
in everywhere, nothing torn out. Governing rules (RULES.md "City build-out" and SWARM.md hangout /
apartment-amenity layers): additions only, your own prefix and folder, `city_clear.Clearance`
before every piece, stand on `clear.ground(x, y)`, skip and log where that finds nothing usable.
Invented names, no people, no real brands, no browns on furniture or facades, never Ryan's tower,
never inside another job's footprint. The beach spot search is par_muscle_beach.py's (job 418,
reused under this job's prefix): traced dry ground only, never water, a road, a roof or furniture,
never a beach built by the beach-club jobs (bch*_ / hbcx_), clear of the River Walk keep-out.
Every RULES.md self-review pass holds (bug pass, cleanup pass at the photoreal bar, fresh-eyes
pass, cross-check by another AI family). No final pass (Ryan's Dec 13 hold).

What it builds (existing materials and engine shapes only, every path checked under
unreal/Content/ on this branch before anything is destroyed; repeated parts instanced in Batch;
at most a handful of shadowless point lights, the rest emissive; nothing hidden, nothing removed
except this job's own pctwx_* actors from a previous run):

- Up to three beach climbing sites, found at run time: one on the north pad's natural shore, one
  on the Lagoon Resort blocks, one on the far coast (searched in that order; a system that finds
  nothing is logged and skipped, and the run ends cleanly with what fit). Each site is a level
  stone plinth (top following the traced ground) carrying a sand court 37 m x 23 m.
- Two tall climbing towers per site (15 m walls): a concrete panel on a steel back frame with
  panel seams, steel edge angles, a top coping rail and anchor rail, hundreds of bolted holds in
  six route colours plus bolt-on volumes, and per lane an auto-belay (pulley housing under the
  anchor rail, a cable down the face, a belay device on the mat and a route disc). Soft-fall mats
  with coloured borders, crash pads, belayer benches and a locker/chalk station at the foot.
- A viewing deck behind the towers at the wall-top level: steel columns and beams, a stone slab,
  glass rails on the seaward edge, both ends and the wall side, a landing reached by a straight
  stair flight along the seaward side (stringers, treads, two handrails), daybeds, planters and a
  lit deck sign facing the water.
- A juice bar on the landward side facing the walls: paver deck, fluted counter with stools, a
  back bar with shelves of jars and bottles, blenders and fruit bowls, a slatted canopy with
  hanging lanterns and a lit invented-name sign, kegs, an ice chest and a menu board.
- Setting: a stepping-disc path from a lit entrance sign at the landward edge to the mats,
  palms in planter beds, planter beds, festoon strings over the juice terrace, two path lamps,
  a floodlight mast, bins and stone steps down from the plinth at the entrance and water edges.

Rideable handover (job 290 pattern, as par_lagoon_slides.py / par_wave_rider_park.py do it): per
tower, one actor labelled pctwx_ride_<n> tagged WurkRide at the foot of the centre lane, plus a
centreline json written at run time to unreal/Content/Rides/pctwx_ride_<n>.json (kind "climb",
points up the centre lane's face from the mat to the anchor rail, lane width, top and exit). The
geometry is this job's; making it climbable is the PC ride system's.

Where (frame convention, as par_muscle_beach.py): local lx runs along the shore, ly is left =
landward (+ly, juice bar and entrance), water to seaward (-ly). The north and far searches lie
inside city_clear's coarse WATER plan rectangles, so the Clearance is built with allow_water=True
(the beach_north_pad.py / beach_far_coast.py / par_muscle_beach.py precedent); the dry traces,
level check and water probes are what keep every piece out of the water and on land. A candidate
is accepted only when every traced point under the plinth is a trusted dry surface, level to
180-220 cm (per system), never water, a road, a roof or furniture, clear of the River Walk
keep-out at its centre and corners, never on a built beach club, and clear of every other job's
footprint (Clearance.is_clear over the whole plinth, up to tower height).

Safety: the only actors ever destroyed are pctwx_* from a previous run of this script (destroyed
after every material has loaded, so a missing asset leaves the old build intact). Nothing existing
is moved, hidden, re-materialled or deleted; nothing is hidden by this job.

Run in the live editor (PC session only):
    py "Scripts/par_climbing_towers.py"
Log: par_climbing_towers.txt next to this script. Safe to re-run (destroys only pctwx_* first).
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
import random
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402
import rw_keepout as RWK  # noqa: E402 -- import-safe: defines rw_keepout()

P = "pctwx_"
FOLDER = "City/Paradise/ClimbingTowers"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
RB = "/Game/City/RealBuildings/"
PL = "/Game/City/Plazas/"
PB = "/Game/Bay/ParkDetail/"
SG = "/Game/City/Signage/"
TR = "/Game/City/Traffic/"

# Existing materials only, first choice first. A key with nothing loadable stops the run before
# anything is destroyed (RULES checklist item 8). Every path verified under unreal/Content/.
MATS = {
    "sand": ["/Game/Bay/M_Bay_Sand", SF + "MI_SF_Sand"],
    "stone": [SF + "MI_SF_Stone", PL + "M_PLZ_Stone"],
    "stone_white": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "stone_light": [SF + "MI_SF_StoneLight", SF + "MI_SF_PaleStone"],
    "stone_dark": [PL + "M_PLZ_StoneDark", SF + "MI_SF_Stone"],
    "pavers": [LX + "M_Lifex_PaverField", RB + "M_RB_Pavers"],
    "concrete": [PL + "M_PLZ_Concrete", SF + "MI_SF_PaleStone"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "glass_teal": ["/Game/Bay/MI_Bay_GlassTeal", SF + "MI_SF_Glass"],
    "glass": [SF + "MI_SF_Glass", SF + "MI_SF_GlassUpper"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "warm_glow": [SG + "M_SGN_GlowWarm", RB + "M_RB_Lantern"],
    "glow_white": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "cream": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "teal": [LX + "M_Lifex_AwningTeal", LX + "M_Lifex_UmbCream"],
    "navy": [LX + "M_Lifex_UmbNavy", SF + "MI_SF_BlackMetal"],
    "sage": [LX + "M_Lifex_UmbSage", LX + "M_Lifex_UmbCream"],
    "red_fabric": [SF + "M_SF_AwningRed", LX + "M_Lifex_UmbCream"],
    "wire": [LX + "M_Lifex_Wire", LX + "M_Lifex_Black"],
    "render": [RB + "M_RBT_Render", SF + "MI_SF_PaleStone"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "soil": [LX + "M_Lifex_Soil", PL + "M_PLZ_Soil"],
    "box_leaf": [PB + "MI_ParkX_Leaf_shrub_a", PB + "M_ParkX_HedgeCore"],
    "palm_bark": ["/Game/Materials/Exterior/M_Ext_PalmBark", LX + "MI_Lifex_BarkDark"],
    "frond": [LX + "M_Lifex_LeafA", PB + "MI_ParkX_Leaf_plane"],
    "fruit_orange": [LX + "M_Lifex_FruitOrange", LX + "M_Lifex_FruitRed"],
    "fruit_green": [LX + "M_Lifex_FruitGreen", LX + "M_Lifex_FruitYellow"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "bloom": [PB + "M_ParkX_Bloom"],
    "planter": [LX + "M_Lifex_PlanterStone", PL + "M_PLZ_Stone"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "paint_white": [TR + "M_Traf_Paint_white", PL + "M_PLZ_White"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

# Invented names only (never a real business). One per site, taken in order.
NAMES = ["TIDEWALL TOWERS", "CORAL ASCENT", "SALTSTONE CLIMB"]
BAR_NAMES = ["The Belay Bar", "Grip & Juice", "Topout Juice Co."]
ROUTE_MKS = ["flower_red", "flower_gold", "flower_white", "bloom", "teal", "red_fabric"]

LOG = []
COUNT = {}
SKIPPED = []
RIDES = []               # (ride label, json dict) written at the end of a successful run
RIDES_DIR = os.path.join(HERE, "..", "Content", "Rides")
M = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

RIM = 150.0            # a plinth runs this far past the site footprint on every side (cm)
SAND_OVER = 16.0       # sand top sits this far over the highest traced ground (cm)
PLINTH_BELOW = 100.0   # a plinth starts this far under the lowest ground, so nothing floats (cm)
GRID = 250.0           # ground-scan grid pitch under a footprint (cm)
MARGIN = 120.0         # clearance margin round a plinth (cm)
BAY_WATER_Z = -3750.0  # bay water surface (tower_city_bay.py / RULES.md)
MIN_DRY_Z = BAY_WATER_Z + 8.0   # bay-shore footprint traces must stay above this

# Site footprint in the local frame (origin at the sand-bed centre, lx along the shore, ly across
# it, juice bar and entrance on the landward +ly side, water on the seaward -ly side).
FP_LX0, FP_LX1 = -2000.0, 2000.0       # 40.0 m along the shore
FP_LY0, FP_LY1 = -1300.0, 1300.0       # 26.0 m across
FP_W = FP_LX1 - FP_LX0                 # 4000
FP_D = FP_LY1 - FP_LY0                 # 2600
SITE_H = 1850.0        # build height claimed over a site (tower tops, deck rail, sign posts)

SAND_LX, SAND_LY = 1850.0, 1150.0      # sand bed half sizes: 37.0 m x 23.0 m
WALL_H = 1500.0        # climbing wall height (15 m towers)
WALL_W = 1700.0        # climbing wall width
WALL_THICK = 60.0
TOWER_LY = -150.0      # tower centre across the site (front face landward, +ly)
TOWER_LXS = (-1000.0, 1000.0)
DECK_TOP = 1500.0      # viewing deck top = wall top

MAX_RANGE_NORTH = 200.0
MAX_RANGE_RESORT = 180.0
MAX_RANGE_FAR = 220.0

NORTH_X = (-4250.0, 8450.0)          # candidate range on the north shore (yaw 180)
NORTH_Y = (42500.0, 51000.0)
CHANNEL_HEADING = 40.0               # city_ocean.py sea channel, degrees
CHANNEL_EXCLUDE = 24.0               # half width 12 + falloff 10, plus margin (beach_far_coast)
FAR_RADII = (42000.0, 44000.0, 46000.0, 48000.0, 50500.0, 53000.0, 56000.0, 59000.0, 62000.0)

# A traced hit on one of these is a beach a beach-club job built: never cut it (318-323, 271).
BEACH_PREFIXES = ("bchbx_", "bchnx_", "bchex_", "bchfx_", "bchcx_", "bchrx_", "hbcx_")

MAX_LIGHTS = 24


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. A key with nothing loadable stops the run
    before anything is destroyed (RULES checklist item 8)."""
    for key, paths in MATS.items():
        for i, path in enumerate(paths):
            if not eal.does_asset_exist(path):
                continue
            mat = unreal.load_asset(path)
            if mat is not None:
                M[key] = mat
                if i:
                    log(f"material {key}: first choice missing, using {path}")
                break
        else:
            raise RuntimeError(f"no existing material for '{key}' (tried {', '.join(paths)})")
    if not eal.does_asset_exist(TEXT_MAT):
        raise RuntimeError(f"required asset missing: {TEXT_MAT}")
    log(f"materials: {len(M)} existing assets loaded, none created; text material present")


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a pctwx_ actor to clean up
    a.set_folder_path(FOLDER)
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
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM, or PIE aborts
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:     # Map Check: ISM use flagged on the base material
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(transforms, False, True)
    return a


NO_SHADOW = ("glow", "led", "bulb", "wire", "sign", "sand", "paint", "line", "cord", "rope",
             "jar", "fruit", "cup", "towel", "chalk", "glass", "flower", "bloom", "fabric")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A site builds into its own Batch, merged only if its
    spot checks out, so a failed site leaves nothing behind."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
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

    def cone(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def count(self):
        return sum(len(ts) for ts in self.q.values())

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1]}", mesh, M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


_USED_LABELS = set()


def uniq(label):
    """A label that is unique in the run (a re-run destroys all pctwx_ actors first, so per-run is enough)."""
    n, k = label, 2
    while n in _USED_LABELS:
        n = f"{label}_{k}"
        k += 1
    _USED_LABELS.add(n)
    return n


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the world direction the sign faces, degrees
    (0 = +x, 90 = +y; the text normal is (cos yaw, sin yaw), as city_signage.py's both_faces)."""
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
        log(f"  text alignment not set for {label}: {e}")
    try:
        c.set_editor_property("text_material", unreal.load_asset(TEXT_MAT))
    except Exception as e:  # noqa: BLE001
        log(f"  text material not set for {label}: {e}")
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + uniq(label))
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


_capped = [False]


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
        if not _capped[0]:
            _capped[0] = True
            log(f"  light cap reached ({MAX_LIGHTS}): the rest of the lights are emissive only")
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
    a.set_actor_label(P + uniq(label))
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def ride_mark(label, x, y, z):
    """The WurkRide actor for the ride system at a climbing lane's foot: found by label too."""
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
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx along the shore, ly left (landward here), z up from oz.
    box() takes lx, ly, z0 (bottom), z1 (top), sx (along x), sy (along y)."""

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

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred at (lx, ly, zc); pitch 90 lays it along local x, roll 90 along local y."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def bar(self, label, mk, lx0, ly0, z0, lx1, ly1, z1, thick):
        """A straight square beam between two local points (for rails, braces, stringers)."""
        x0, y0 = self.world(lx0, ly0)
        x1, y1 = self.world(lx1, ly1)
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        hl = math.hypot(dx, dy)
        ln = math.hypot(hl, dz)
        if ln < 0.5 or thick < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = -math.degrees(math.atan2(dz, hl)) if hl > 0.01 else (90.0 if dz < 0 else -90.0)
        self.b.box(label, mk, (x0 + x1) / 2.0, (y0 + y1) / 2.0, self.oz + (z0 + z1) / 2.0,
                   ln, thick, thick, yaw, pitch)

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
        """A frame at a local spot, turned yaw degrees more, raised z cm."""
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


# ------------------------------------------------------------------ ground, plinth, sand bed
def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def platform(b, f, mn):
    """The site's stone plinth under the whole footprint (top 12 cm under the frame's oz, the sand
    top = highest traced ground + SAND_OVER), the sand bed on it (top = local z 0), grey coping on
    the plinth edges. The frame must already stand at the sand-top z. Returns the sand-top z."""
    sand_top = f.oz
    plinth_top = sand_top - 12.0
    pw, pd = FP_W + 2 * RIM, FP_D + 2 * RIM
    b.box("plinth", "stone", f.ox, f.oy, (mn - PLINTH_BELOW + plinth_top) / 2.0,
          pw, pd, plinth_top - (mn - PLINTH_BELOW), f.yaw)
    f.box("sand_bed", "sand", 0.0, 0.0, -12.0, 0.0, 2 * SAND_LX, 2 * SAND_LY)
    lx0, lx1 = FP_LX0 - RIM, FP_LX1 + RIM
    ly0, ly1 = FP_LY0 - RIM, FP_LY1 + RIM
    f.box("coping", "stone_white", (lx0 + lx1) / 2.0, ly0 + 15.0, -12.0, 4.0, lx1 - lx0, 30.0)
    f.box("coping", "stone_white", (lx0 + lx1) / 2.0, ly1 - 15.0, -12.0, 4.0, lx1 - lx0, 30.0)
    f.box("coping", "stone_white", lx0 + 15.0, (ly0 + ly1) / 2.0, -12.0, 4.0, 30.0, ly1 - ly0 - 60.0)
    f.box("coping", "stone_white", lx1 - 15.0, (ly0 + ly1) / 2.0, -12.0, 4.0, 30.0, ly1 - ly0 - 60.0)
    bump("plinth decks")
    bump("sand beds")
    return sand_top


def step_flight(clear, f, edge_lx, edge_ly, out_lx, out_ly, width, min_z, what):
    """Stone steps from a plinth edge (centre at local edge_lx, edge_ly, running outward along
    out_lx/out_ly, `width` wide across) down to the traced ground, when the plinth stands more
    than 25 cm proud there. Treads 34 cm, risers up to 17 cm. Returns the tread count (or 0)."""
    gx, gy = f.world(edge_lx + out_lx * 260.0, edge_ly + out_ly * 260.0)
    gz = clear.ground(gx, gy)
    if gz is None:
        log(f"  steps at {what}: no ground outside the plinth, none built")
        return 0
    if min_z is not None and gz <= min_z:
        log(f"  steps at {what}: ground outside is at/below the water ({gz:.0f}), none built")
        return 0
    drop = f.oz - gz
    if drop < 25.0:
        return 0
    n = int(math.ceil(drop / 17.0))
    if n < 1 or n > 24 or drop / n > 17.5:
        log(f"  steps at {what}: drop {drop:.0f} cm too steep for stone steps, none built")
        return 0
    rise = drop / n
    run = 34.0 * (n - 1)
    if run < 34.0:
        return 0
    cxw, cyw = f.world(edge_lx + out_lx * (run / 2.0 + 4.0), edge_ly + out_ly * (run / 2.0 + 4.0))
    fw, fd = (run + 8.0, width + 80.0) if abs(out_lx) > 0.5 else (width + 80.0, run + 8.0)
    x0, x1, y0, y1 = rect_bounds(cxw, cyw, fw, fd, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, gz - 40.0, f.oz, margin=0.0, what=what):
        return 0
    px, py = -out_ly, out_lx      # across direction in local coords
    for k in range(n - 1):        # tread k stands (k + 1) risers below the deck top; last riser lands on the ground
        clx = edge_lx + out_lx * (17.0 + 34.0 * k)
        cly = edge_ly + out_ly * (17.0 + 34.0 * k)
        top = -rise * (k + 1)     # local z of this tread's top (deck top is 0)
        bot = gz - 40.0 - f.oz
        if abs(out_lx) > 0.5:
            f.box("step_tread", "stone_light", clx, cly, bot, top, 34.0, width)
        else:
            f.box("step_tread", "stone_light", clx, cly, bot, top, width, 34.0)
    for sgn in (-1.0, 1.0):       # cheek walls
        clx = edge_lx + out_lx * (run / 2.0) + px * sgn * (width / 2.0 + 20.0)
        cly = edge_ly + out_ly * (run / 2.0) + py * sgn * (width / 2.0 + 20.0)
        if abs(out_lx) > 0.5:
            f.box("step_cheek", "stone", clx, cly, gz - 40.0 - f.oz, 8.0, run, 40.0)
        else:
            f.box("step_cheek", "stone", clx, cly, gz - 40.0 - f.oz, 8.0, 40.0, run)
    clear.claim(x0, x1, y0, y1, gz - 40.0, f.oz)
    bump("step flights")
    return n


# ------------------------------------------------------------------ planting and furniture
def palm(f, rng, lx, ly, z0, h, uplight=True):
    """A tall palm: a slim ringed trunk with a slight lean, a full crown of drooping fronds, an uplight at its foot."""
    lean = rng.uniform(-4.0, 4.0)
    la = rng.uniform(0.0, 360.0)
    segs = 7
    sh = (h - 60.0) / segs
    x, y = lx, ly
    for k in range(segs):
        r = 21.0 - k * 1.3
        dx, dy = rel(0.0, 0.0, la, math.sin(math.radians(lean)) * sh, 0.0)
        f.cyl("palm_trunk", "palm_bark", x + dx / 2.0, y + dy / 2.0, z0 + k * sh - 2.0, z0 + (k + 1) * sh, r)
        f.cyl("palm_ring", "palm_bark", x + dx, y + dy, z0 + (k + 1) * sh - 6.0, z0 + (k + 1) * sh, r + 2.5)
        x, y = x + dx, y + dy
    top = z0 + h - 60.0
    f.ell("palm_head", "palm_bark", x, y, top + 20.0, 34.0, 34.0, 55.0)
    n = 14
    for k in range(n):                        # each frond arches: a wide inner half, a narrower drooping outer half
        a = k * 360.0 / n + rng.uniform(-8.0, 8.0)
        ln = rng.uniform(320.0, 400.0)
        p = rng.uniform(-5.0, 30.0) if k % 3 == 0 else -rng.uniform(5.0, 30.0)
        p2 = p - rng.uniform(25.0, 40.0)
        l1, l2 = ln * 0.52, ln * 0.52
        rl = rng.uniform(-12.0, 12.0)
        cx, cy = rel(x, y, a, math.cos(math.radians(p)) * l1 / 2.0, 0.0)
        f.boxc("palm_frond", "frond", cx, cy, top + 40.0 + math.sin(math.radians(p)) * l1 / 2.0, l1, 64.0, 4.0,
               yaw=a, pitch=p, roll=rl)
        ex = math.cos(math.radians(p)) * l1
        ez = top + 40.0 + math.sin(math.radians(p)) * l1
        cx, cy = rel(x, y, a, ex + math.cos(math.radians(p2)) * l2 / 2.0, 0.0)
        f.boxc("palm_frond", "frond", cx, cy, ez + math.sin(math.radians(p2)) * l2 / 2.0, l2, 40.0, 4.0,
               yaw=a, pitch=p2, roll=rl)
    if uplight:
        f.cyl("palm_uplight", "bulb_warm", lx, ly, z0 - 2.0, z0 + 3.0, 18.0)
    bump("palms")


def planter_bed(f, rng, lx, ly, z0, length, width, yaw=0.0):
    """A long low stone planter with clipped shrubs and a flower edge (length along local lx of a
    frame turned yaw)."""
    g = f.sub(lx, ly, yaw)
    g.box("bed_wall", "stone", 0.0, 0.0, z0 - 2.0, z0 + 45.0, length, width)
    g.box("bed_soil", "soil", 0.0, 0.0, z0 + 40.0, z0 + 44.0, length - 16.0, width - 16.0)
    n = max(2, int(length / 70.0))
    for i in range(n):
        x = -length / 2.0 + 35.0 + (length - 70.0) * i / max(1, n - 1)
        g.ell("bed_shrub", "box_leaf", x, rng.uniform(-8.0, 8.0), z0 + 72.0, 38.0, width * 0.36, 34.0)
        if i % 2 == 0:
            g.ell("bed_flower", "render", x + 18.0, -width * 0.32, z0 + 50.0, 14.0, 12.0, 8.0)
    bump("planter beds")


def festoon(f, p0, p1, sag=55.0):
    """One sagging festoon wire between two frame points (lx, ly, z): wire segments and warm bulbs."""
    w0 = f.world(p0[0], p0[1])
    w1 = f.world(p1[0], p1[1])
    z0, z1 = f.oz + p0[2], f.oz + p1[2]
    span = math.hypot(w1[0] - w0[0], w1[1] - w0[1])
    sag = min(sag, span * 0.08)
    n = max(4, int(math.ceil(span / 260.0)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((w0[0] + (w1[0] - w0[0]) * t, w0[1] + (w1[1] - w0[1]) * t,
                    z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        hl = math.hypot(dx, dy)
        if hl < 0.5:
            continue
        f.b.box("festoon_wire", "wire", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
                math.hypot(hl, dz), 1.0, 1.0,
                math.degrees(math.atan2(dy, dx)), -math.degrees(math.atan2(dz, hl)))
        bump("festoon spans")
    for i, p in enumerate(pts[1:-1]):
        f.b.cyl("festoon_holder", "black", p[0], p[1], p[2] - 2.75, 4.5, 1.5)
        f.b.ell("festoon_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 9.0, 4.0, 4.0, 5.5)
        bump("festoon bulbs")


def lamp_post(f, lx, ly, light=False):
    """A slim modern path light: a dark pole on a base plate, a lit head with a glowing underside."""
    h = 420.0
    f.cyl("lamp_base", "black", lx, ly, -14.0, 14.0, 16.0)   # bottom buried: lamps stand on sand or bare plinth
    f.cyl("lamp_pole", "black", lx, ly, 12.0, h - 40.0, 5.5)
    f.box("lamp_arm", "black", lx + 18.0, ly, h - 44.0, h - 36.0, 46.0, 10.0)
    f.box("lamp_head", "dark_metal", lx + 36.0, ly, h - 46.0, h - 34.0, 34.0, 16.0)
    f.box("lamp_glow", "warm_glow", lx + 36.0, ly, h - 47.4, h - 46.0, 30.0, 12.0)
    if light:
        f.light("path_light", lx, ly, h - 60.0, 400.0, 750.0, (255, 210, 160))
    bump("lamps")


def stool(f, lx, ly, z0, seat_mk="cream"):
    """A round bar stool: disc foot, steel stem, cushioned seat, standing on z0."""
    f.cyl("stool_base", "black", lx, ly, z0, z0 + 4.0, 26.0)
    f.cyl("stool_post", "steel", lx, ly, z0 + 4.0, z0 + 68.0, 3.0)
    f.cyl("stool_seat", seat_mk, lx, ly, z0 + 68.0, z0 + 76.0, 33.0)
    bump("stools")


def waste_bin(f, lx, ly, z0):
    """A dark-metal litter bin with a lid."""
    f.cyl("bin_body", "dark_metal", lx, ly, z0, z0 + 84.0, 26.0)
    f.cyl("bin_lid", "black", lx, ly, z0 + 84.0, z0 + 96.0, 30.0)
    f.cyl("bin_rim", "steel", lx, ly, z0 + 80.0, z0 + 86.0, 27.5)
    bump("bins")


def bench(f, lx, ly, z0, yaw=0.0):
    """A low stone bench (seat top 48 cm) with dark legs; yaw turns its length."""
    bf = f.sub(lx, ly, yaw, z0)
    bf.box("bench_seat", "stone_white", 0.0, 0.0, 43.0, 48.0, 220.0, 46.0)
    for sx in (-1.0, 1.0):
        bf.box("bench_leg", "dark_metal", sx * 90.0, 0.0, -2.0, 43.0, 8.0, 40.0)
    bump("benches")


# ------------------------------------------------------------------ the climbing towers
def climbing_tower(f, rng, cx, ride_n, tag):
    """One 15 m climbing tower centred at local lx=cx (wall front faces landward, +ly): steel back
    frame, concrete panel with seams and edge angles, bolted holds in six route colours, volumes,
    a top coping and anchor rail, and per lane an auto-belay (pulley housing, face cable, belay
    device on the mat, route disc). Returns the ride number used for the centre lane."""
    face = TOWER_LY + WALL_THICK / 2.0          # front face ly (local)
    # footing and panel
    f.box("tower_foot", "concrete", cx, TOWER_LY, -42.0, 12.0, WALL_W + 80.0, WALL_THICK + 180.0)
    f.box("tower_wall", "concrete", cx, TOWER_LY, 0.0, WALL_H, WALL_W, WALL_THICK)
    # panel seams: dark strips half-buried in the front face, every ~212 cm
    nseam = 8
    for i in range(nseam + 1):
        px = cx - WALL_W / 2.0 + WALL_W * i / nseam
        f.box("wall_seam", "dark_metal", px, face + 0.5, 10.0, WALL_H - 10.0, 3.0, 2.0)
    # steel edge angles up both sides, coping rail and front anchor rail
    for sx in (-1.0, 1.0):
        f.box("wall_edge", "steel", cx + sx * (WALL_W / 2.0 - 3.0), TOWER_LY, 0.0, WALL_H, 8.0, WALL_THICK + 8.0)
    f.box("wall_cope", "steel", cx, TOWER_LY, WALL_H - 4.0, WALL_H + 12.0, WALL_W + 16.0, WALL_THICK + 16.0)
    f.box("anchor_rail", "steel", cx, face + 5.0, 1380.0, 1400.0, WALL_W, 12.0)
    # back stiffeners, columns, beams, braces and struts to the panel
    for i in range(5):
        px = cx - WALL_W / 2.0 + 120.0 + i * (WALL_W - 240.0) / 4.0
        f.box("wall_stiff", "dark_metal", px, TOWER_LY - WALL_THICK / 2.0 - 12.0, 60.0, WALL_H - 60.0, 14.0, 24.0)
    back_ly = TOWER_LY - 120.0
    for sx in (-1.0, 1.0):
        f.box("tower_col", "dark_metal", cx + sx * 780.0, back_ly, 0.0, WALL_H, 20.0, 20.0)
        f.box("tower_colfoot", "concrete", cx + sx * 780.0, back_ly, -30.0, 10.0, 90.0, 90.0)
        for zz in (750.0, 1400.0):
            f.bar("tower_strut", "steel", cx + sx * 780.0, back_ly, zz, cx + sx * 780.0,
                  TOWER_LY - WALL_THICK / 2.0, zz, 12.0)
    for zz in (480.0, 980.0, 1440.0):
        f.box("tower_beam", "dark_metal", cx, back_ly, zz - 12.0, zz + 12.0, 1580.0, 18.0)
    f.bar("tower_xbrace", "steel", cx - 780.0, back_ly, 140.0, cx + 780.0, back_ly, 1320.0, 10.0)
    f.bar("tower_xbrace", "steel", cx + 780.0, back_ly, 140.0, cx - 780.0, back_ly, 1320.0, 10.0)
    bump("tower frames")

    # soft-fall mat under the front face: dark base, coloured border strips proud of it
    mat_x0, mat_x1 = cx - WALL_W / 2.0 - 60.0, cx + WALL_W / 2.0 + 60.0
    mat_y0, mat_y1 = face + 8.0, face + 540.0
    mcx, mcy = (mat_x0 + mat_x1) / 2.0, (mat_y0 + mat_y1) / 2.0
    mw, md = mat_x1 - mat_x0, mat_y1 - mat_y0
    border = ROUTE_MKS[0] if tag == 0 else ROUTE_MKS[3]
    f.box("fall_mat", "black", mcx, mcy, 2.0, 10.0, mw, md)
    f.box("fall_edge", border, mcx, mat_y1 - 20.0, 10.0, 13.0, mw, 40.0)
    f.box("fall_edge", border, mcx, mat_y0 + 20.0, 10.0, 13.2, mw, 40.0)
    f.box("fall_edge", border, mat_x0 + 20.0, mcy, 10.0, 13.4, 40.0, md - 80.0)
    f.box("fall_edge", border, mat_x1 - 20.0, mcy, 10.0, 13.6, 40.0, md - 80.0)
    bump("fall mats")

    # bolt-on volumes on the face (flat-backed blocks the holds butt against)
    for _ in range(4):
        px = rng.uniform(cx - WALL_W / 2.0 + 90.0, cx + WALL_W / 2.0 - 90.0)
        pz = rng.uniform(300.0, 1250.0)
        vw = rng.uniform(45.0, 75.0)
        f.boxc("wall_vol", "stone_dark", px, face + vw / 4.0 - 2.0, pz, vw, vw / 2.0, rng.uniform(35.0, 55.0))
    # fields of bolted holds, one route colour per lane, sparser near the top
    lane_w = WALL_W / 6.0
    n = int(WALL_W * WALL_H / 9500.0)
    for i in range(n):
        px = rng.uniform(cx - WALL_W / 2.0 + 35.0, cx + WALL_W / 2.0 - 35.0)
        pz = rng.uniform(45.0, WALL_H - 40.0)
        if rng.random() < (pz / WALL_H) * 0.5:
            continue
        lane = min(5, max(0, int((px - (cx - WALL_W / 2.0)) / lane_w)))
        if pz < WALL_H * 0.2:
            r = rng.uniform(9.0, 13.0)
        elif pz < WALL_H * 0.55:
            r = rng.uniform(7.0, 11.0)
        else:
            r = rng.uniform(5.5, 8.5)
        f.ell("wall_hold", ROUTE_MKS[lane], px, face + r * 0.25, pz, r, r * 0.7, r * 0.85)
    bump("holds", n)

    # auto-belays: pulley housing, cable, device on the mat, route disc — one per lane
    for lane in range(6):
        lx = cx - WALL_W / 2.0 + lane_w * (lane + 0.5)
        mk = ROUTE_MKS[lane]
        f.box("belay_house", "dark_metal", lx, face + 20.0, 1400.0, 1470.0, 46.0, 38.0)
        f.box("belay_house_cap", "steel", lx, face + 20.0, 1470.0, 1478.0, 52.0, 44.0)
        f.cyl("belay_cable", "wire", lx, face + 24.0, 74.0, 1412.0, 1.6)
        f.box("belay_device", "dark_metal", lx, face + 40.0, 13.0, 78.0, 52.0, 42.0)
        f.box("belay_device_top", "steel", lx, face + 40.0, 78.0, 86.0, 58.0, 48.0)
        f.box("belay_band", mk, lx, face + 62.5, 40.0, 58.0, 54.0, 3.0)
        f.cyl("route_disc", mk, lx, face + 150.0, 10.0, 14.5, 12.0)
        bump("auto belays")
    # crash pads left on the mat at two lanes
    for lx in (cx - lane_w * 1.5, cx + lane_w * 0.5):
        f.boxc("crash_pad", ROUTE_MKS[4], lx + 90.0, face + 300.0, 19.0, 210.0, 130.0, 18.0,
               yaw=rng.uniform(-10.0, 10.0))
        bump("crash pads")

    # ride handover: centre lane (lane index 2), foot of the lane to the anchor rail
    lane_cx = cx - WALL_W / 2.0 + lane_w * 2.5
    pts = []
    for (ly_off, lz) in ((70.0, 30.0), (45.0, 420.0), (45.0, 820.0), (45.0, 1180.0), (45.0, 1460.0)):
        wx, wy = f.world(lane_cx, face + ly_off)
        pts.append([round(wx, 1), round(wy, 1), round(f.oz + lz, 1)])
    RIDES.append(("ride_%d" % ride_n,
                  {"job": "par_climbing_towers", "ride": "%sride_%d" % (P, ride_n),
                   "prefix": P, "n": ride_n, "kind": "climb", "type": "climb",
                   "name": "centre lane tower %d" % (tag + 1),
                   "width": lane_w, "width_cm": lane_w,
                   "top": pts[-1], "exit": pts[0], "points": pts}))
    bump("climbing towers")
    return ride_n + 1


def lockers(f, lx, ly, z0, yaw=0.0):
    """A locker and chalk station between the towers: dark cubbies with a bench and a chalk tray."""
    lf = f.sub(lx, ly, yaw, z0)
    lf.box("lock_plinth", "concrete", 0.0, 0.0, -2.0, 8.0, 360.0, 90.0)
    for i, px in enumerate((-120.0, 0.0, 120.0)):
        lf.box("lock_body", "dark_metal", px, 0.0, 8.0, 188.0, 110.0, 80.0)
        lf.box("lock_door", "steel", px, -41.0, 14.0, 182.0, 100.0, 2.0)
        lf.box("lock_vent", "black", px, -42.5, 150.0, 170.0, 70.0, 1.5)
        if i == 1:
            lf.box("lock_chalk", "stone_white", px, -52.0, 60.0, 72.0, 60.0, 30.0)
    lf.box("lock_bench", "stone_white", 0.0, -110.0, 43.0, 48.0, 340.0, 36.0)
    for sx in (-1.0, 1.0):
        lf.box("lock_bench_leg", "black", sx * 150.0, -110.0, -2.0, 43.0, 6.0, 30.0)
    bump("locker stations")


# ------------------------------------------------------------------ viewing deck and stair
def glass_rail(f, lx0, ly0, lx1, ly1, z_top):
    """A glass balustrade between two deck-level points: posts, a glass panel, mid and top rails.
    Runs along lx when ly0 == ly1, along ly otherwise."""
    along_x = abs(lx1 - lx0) >= abs(ly1 - ly0)
    ln = math.hypot(lx1 - lx0, ly1 - ly0)
    npost = max(2, int(math.ceil(ln / 470.0)) + 1)
    for i in range(npost):
        t = i / float(npost - 1)
        px, py = lx0 + (lx1 - lx0) * t, ly0 + (ly1 - ly0) * t
        f.cyl("rail_post", "steel", px, py, z_top, z_top + 118.0, 3.2)
        f.box("rail_postfoot", "dark_metal", px, py, z_top, z_top + 8.0, 14.0, 14.0)
    mx, my = (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0
    if along_x:
        f.box("rail_glass", "glass", mx, my, z_top + 22.0, z_top + 104.0, ln, 2.0)
        f.box("rail_mid", "steel", mx, my, z_top + 100.0, z_top + 108.0, ln, 7.0)
        f.box("rail_top", "dark_metal", mx, my, z_top + 108.0, z_top + 116.0, ln + 4.0, 11.0)
    else:
        f.box("rail_glass", "glass", mx, my, z_top + 22.0, z_top + 104.0, 2.0, ln)
        f.box("rail_mid", "steel", mx, my, z_top + 100.0, z_top + 108.0, 7.0, ln)
        f.box("rail_top", "dark_metal", mx, my, z_top + 108.0, z_top + 116.0, 11.0, ln + 4.0)
    bump("glass rails")


def viewing_deck(f, rng, name):
    """The deck behind the towers at wall-top level: slab on columns, glass rails, a landing and
    stair up the seaward side, daybeds and planters. The wall-side rail stops short of the stair
    landing at the west end."""
    # support columns and under-deck beams (seaward row, clear of the stair strip at ly ~ -980)
    for lx in (-1800.0, -900.0, 0.0, 900.0, 1800.0):
        f.box("deck_col", "dark_metal", lx, -690.0, -30.0, DECK_TOP - 25.0, 22.0, 22.0)
        f.box("deck_colfoot", "concrete", lx, -690.0, -40.0, 6.0, 90.0, 90.0)
        f.box("deck_beam", "dark_metal", lx, -530.0, DECK_TOP - 100.0, DECK_TOP - 25.0, 24.0, 460.0)
    # connector beams from the deck front edge to each tower's back frame
    for cx in TOWER_LXS:
        for sx in (-1.0, 1.0):
            f.box("deck_link", "steel", cx + sx * 780.0, -318.0, 1420.0, 1460.0, 20.0, 284.0)
    # slab and edge fascia
    f.box("deck_slab", "stone_light", 0.0, -530.0, DECK_TOP - 25.0, DECK_TOP, 3800.0, 460.0)
    f.box("deck_fascia", "dark_metal", 0.0, -763.0, DECK_TOP - 25.0, DECK_TOP - 4.0, 3804.0, 8.0)
    f.box("deck_fascia", "dark_metal", 0.0, -303.0, DECK_TOP - 25.0, DECK_TOP - 4.0, 3804.0, 8.0)
    bump("viewing decks")
    # glass rails: seaward edge, both ends, and the wall side east of the landing gap
    glass_rail(f, -1892.0, -748.0, 1892.0, -748.0, DECK_TOP)
    glass_rail(f, -1892.0, -748.0, -1892.0, -312.0, DECK_TOP)
    glass_rail(f, 1892.0, -748.0, 1892.0, -312.0, DECK_TOP)
    glass_rail(f, -1150.0, -312.0, 1892.0, -312.0, DECK_TOP)
    # lit name on the seaward fascia, facing the water
    f.text("deck_name", name, 0.0, -769.0, DECK_TOP - 14.0, 26.0, (255, 238, 205), yaw=-90.0)

    # landing at the west end, butting the deck's seaward edge (no overlap, no coplanar top share)
    f.box("land_slab", "stone_light", -374.0, -921.0, DECK_TOP - 22.0, DECK_TOP, 550.0, 318.0)
    for lx, ly in ((-620.0, -1050.0), (-130.0, -1050.0)):
        f.box("land_post", "dark_metal", lx, ly, -30.0, DECK_TOP - 22.0, 20.0, 20.0)
        f.box("land_postfoot", "concrete", lx, ly, -40.0, 6.0, 80.0, 80.0)
    glass_rail(f, -650.0, -1072.0, -100.0, -1072.0, DECK_TOP)
    glass_rail(f, -642.0, -905.0, -642.0, -765.0, DECK_TOP)   # west edge north of the stair mouth
    glass_rail(f, -107.0, -1072.0, -107.0, -765.0, DECK_TOP)

    # straight stair along the seaward side, rising west to east to the landing's west edge:
    # solid stepped treads (each 140 cm deep, buried at the foot), handrails 950 cm over the
    # tread nosings, balusters computed to meet the rail, mid posts topped under the steps.
    nt = 54
    rise = DECK_TOP / nt
    run0, run1 = -650.0 - nt * 28.0, -650.0        # tread centres from run0+14 to run1-14
    stair_ly = -980.0
    for k in range(nt):
        top = rise * (k + 1)
        clx = run0 + 14.0 + 28.0 * k
        f.box("stair_tread", "steel", clx, stair_ly, top - 140.0, top, 30.0, 150.0)
    rail_x0, rail_x1 = run0 + 14.0, run1 - 14.0
    for sly in (stair_ly - 68.0, stair_ly + 68.0):
        f.bar("stair_rail", "steel", rail_x0, sly, rise + 950.0, rail_x1, sly, DECK_TOP + 950.0, 6.0)
        f.bar("stair_midrail", "steel", rail_x0, sly, rise + 480.0, rail_x1, sly, DECK_TOP + 480.0, 4.0)
    for k in range(0, nt, 6):
        top = rise * (k + 1)
        clx = rail_x0 + 28.0 * k
        rail_z = rise + 950.0 + (DECK_TOP - rise) * (clx - rail_x0) / (rail_x1 - rail_x0)
        for sly in (stair_ly - 68.0, stair_ly + 68.0):
            f.cyl("stair_baluster", "steel", clx, sly, top, rail_z + 3.0, 2.4)
    for sly in (stair_ly - 68.0, stair_ly + 68.0):     # newel posts at both rail ends
        f.cyl("stair_newel", "dark_metal", rail_x0, sly, rise, rise + 953.0, 4.0)
        f.cyl("stair_newel", "dark_metal", rail_x1, sly, DECK_TOP, DECK_TOP + 953.0, 4.0)
        f.ell("stair_newel_ball", "brass", rail_x0, sly, rise + 962.0, 6.0, 6.0, 6.0)
        f.ell("stair_newel_ball", "brass", rail_x1, sly, DECK_TOP + 962.0, 6.0, 6.0, 6.0)
    for lx in (run0 + 300.0, run0 + 900.0):        # mid supports stand on the sand, under the steps
        kk = (lx - rail_x0) / 28.0
        post_top = rise * (kk + 1.0) - 130.0
        f.box("stair_post", "dark_metal", lx, stair_ly, -30.0, post_top, 18.0, 18.0)
        f.box("stair_postfoot", "concrete", lx, stair_ly, -40.0, 6.0, 80.0, 80.0)
    bump("viewing stairs")

    # deck furniture: flat daybeds facing the water, side tables, end planters
    for lx in (-1500.0, -700.0, 300.0, 1300.0):
        f.box("daybed_base", "stone_white", lx, -560.0, DECK_TOP, DECK_TOP + 28.0, 78.0, 210.0)
        f.box("daybed_pad", "cream", lx, -560.0, DECK_TOP + 28.0, DECK_TOP + 42.0, 70.0, 196.0)
        f.rod("daybed_bolster", "teal", lx, -480.0, DECK_TOP + 56.0, 70.0, 14.0, pitch=90.0)
        f.cyl("daybed_table", "dark_metal", lx + 95.0, -650.0, DECK_TOP, DECK_TOP + 48.0, 22.0)
        bump("deck daybeds")
    for lx, ly in ((-1720.0, -430.0), (1720.0, -430.0)):
        f.box("deck_planter", "planter", lx, ly, DECK_TOP, DECK_TOP + 55.0, 300.0, 90.0)
        f.box("deck_planter_soil", "soil", lx, ly, DECK_TOP + 48.0, DECK_TOP + 52.0, 272.0, 64.0)
        for i in range(4):
            f.ell("deck_shrub", "box_leaf", lx - 105.0 + i * 70.0, ly, DECK_TOP + 82.0, 36.0, 34.0, 30.0)
        bump("deck planters")
    f.light("deck_light", 0.0, -530.0, DECK_TOP + 260.0, 900.0, 2200.0)
    f.light("deck_light", -1200.0, -530.0, DECK_TOP + 260.0, 600.0, 1800.0)


# ------------------------------------------------------------------ juice bar and setting
def juice_bar(f, rng, lx, ly, name):
    """A juice bar at (lx, ly) on a paver deck, front facing -ly (the mats): fluted counter with
    stools, back bar with shelves of jars and bottles, a slatted canopy with lanterns and a lit
    name sign, blenders, fruit bowls, kegs and a menu board."""
    bf = f.sub(lx, ly, 0.0, 0.0)          # frame at the bar, same yaw as the site frame
    bf.box("bar_deck", "pavers", 0.0, 0.0, -14.0, 12.0, 980.0, 560.0)
    bf.box("bar_back", "stone_white", 0.0, 190.0, 12.0, 252.0, 880.0, 60.0)
    for sx in (-1.0, 1.0):
        bf.box("bar_side", "stone_white", sx * 415.0, 0.0, 12.0, 252.0, 30.0, 380.0)
    bf.box("bar_counter", "black", 0.0, -170.0, 12.0, 102.0, 760.0, 55.0)
    bf.box("bar_counter_top", "table_top", 0.0, -170.0, 102.0, 108.0, 800.0, 75.0)
    bf.box("bar_footrail", "brass", 0.0, -205.0, 30.0, 36.0, 800.0, 6.0)
    for i in range(13):                              # fluting down the counter front
        bf.box("bar_fin", "dark_metal", -360.0 + i * 60.0, -199.5, 16.0, 98.0, 10.0, 5.0)
    # back-bar glass standing on the counter top, framed
    bf.box("bar_glass", "glass", 0.0, -186.0, 108.0, 205.0, 720.0, 4.0)
    bf.box("bar_glass_top", "steel", 0.0, -186.0, 205.0, 211.0, 740.0, 10.0)
    for sx in (-340.0, -115.0, 115.0, 340.0):
        bf.box("bar_glass_post", "steel", sx, -186.0, 108.0, 211.0, 8.0, 8.0)
    # shelves on the back wall with jars and bottles
    for sz in (150.0, 195.0):
        bf.box("bar_shelf", "dark_metal", 0.0, 150.0, sz, sz + 4.0, 560.0, 26.0)
        for i in range(7):
            bf.cyl("bar_jar", rng.choice(("fruit_orange", "fruit_green", "cream")), -240.0 + i * 80.0,
                   150.0, sz + 4.0, sz + 30.0, 11.0)
    # blenders and fruit bowls on the counter
    for bx in (-260.0, 240.0):
        bf.cyl("bar_blender_base", "dark_metal", bx, -165.0, 108.0, 124.0, 18.0)
        bf.cyl("bar_blender_jug", "glass", bx, -165.0, 124.0, 152.0, 13.0)
        bf.cyl("bar_blender_lid", "black", bx, -165.0, 152.0, 158.0, 14.0)
    for bx in (-40.0, 60.0):
        bf.cyl("bar_fruitbowl", "steel", bx, -158.0, 108.0, 118.0, 22.0)
        for k in range(4):
            bf.ell("bar_fruit", "fruit_orange" if k % 2 else "fruit_green", bx - 10.0 + (k % 2) * 20.0,
                   -158.0 + (k // 2) * 14.0 - 7.0, 122.0, 8.0, 7.0, 7.0)
    # canopy: four posts, slatted top, hanging lanterns, lit sign on the front beam
    for sx, sy in ((-440.0, -230.0), (440.0, -230.0), (-440.0, 215.0), (440.0, 215.0)):
        bf.cyl("canopy_post", "black", sx, sy, 12.0, 300.0, 5.0)
        bf.box("canopy_postfoot", "dark_metal", sx, sy, 12.0, 20.0, 24.0, 24.0)
    for i in range(9):
        bf.box("canopy_slat", "stone_white", -440.0 + i * 110.0, 0.0, 300.0, 306.0, 60.0, 560.0)
    bf.box("canopy_beam", "dark_metal", 0.0, -232.0, 268.0, 302.0, 920.0, 14.0)
    bf.box("bar_sign", "black", 0.0, -242.0, 224.0, 268.0, 760.0, 8.0)
    bf.box("bar_sign_face", "warm_glow", 0.0, -247.0, 230.0, 262.0, 748.0, 1.5)
    bf.text("bar_name", name, 0.0, -249.0, 246.0, 24.0, (66, 40, 14), yaw=-90.0)
    for lx2 in (-280.0, 0.0, 280.0):
        bf.cyl("canopy_cord", "wire", lx2, -232.0, 250.0, 268.0, 1.5)
        bf.ell("canopy_lantern", "bulb_warm", lx2, -232.0, 242.0, 7.0, 7.0, 9.0)
        bf.box("canopy_lantern_cap", "black", lx2, -232.0, 250.0, 254.0, 16.0, 16.0)
    for sx in (-240.0, -80.0, 80.0, 240.0):
        stool(bf, sx, -248.0, 12.0)
    # kegs, ice chest and menu board beside the counter (all feet on the deck or the sand)
    for ky in (-240.0, -165.0):
        bf.cyl("bar_keg", "steel", 460.0, ky, 12.0, 97.0, 27.0)
        bf.cyl("bar_kegtop", "dark_metal", 460.0, ky, 97.0, 104.0, 12.0)
    bf.box("bar_icechest", "steel", -445.0, -235.0, 12.0, 72.0, 90.0, 70.0)
    bf.box("bar_icechest_lid", "dark_metal", -445.0, -235.0, 72.0, 78.0, 98.0, 78.0)
    bf.box("bar_menu", "black", 505.0, -210.0, 30.0, 150.0, 6.0, 110.0)
    for lx3, ly3 in ((505.0, -245.0), (505.0, -175.0)):
        bf.box("bar_menu_leg", "dark_metal", lx3, ly3, -2.0, 34.0, 6.0, 6.0)
    for i in range(4):
        bf.box("bar_menu_line", "glow_white", 511.8, -210.0, 128.0 - i * 22.0, 131.0 - i * 22.0, 1.5, 86.0)
    bf.box("bar_vent", "steel", -150.0, 80.0, 306.0, 332.0, 44.0, 44.0)
    bf.box("bar_ac", "steel", 120.0, 40.0, 306.0, 330.0, 70.0, 54.0)
    bf.light("bar_light", 0.0, -260.0, 250.0, 500.0, 900.0, (255, 205, 150))
    bump("juice bars")


def entrance_sign(f, lx, ly, name):
    """A stone entrance sign spanning the path at the landward edge, lit name facing landward."""
    for sx in (-200.0, 200.0):
        f.box("sign_post", "stone", lx + sx, ly, -20.0, 300.0, 36.0, 30.0)
        f.box("sign_postcap", "dark_metal", lx + sx, ly, 300.0, 314.0, 48.0, 40.0)
    f.box("sign_board", "black", lx, ly, 216.0, 296.0, 470.0, 10.0)
    f.box("sign_face", "warm_glow", lx, ly + 6.0, 224.0, 288.0, 452.0, 1.5)
    f.text("sign_name", name, lx, ly + 8.0, 256.0, 26.0, (66, 40, 14), yaw=90.0)
    bump("entrance signs")


def flood_mast(f, lx, ly, yaw=0.0, h=1150.0, lit=True):
    """A floodlight mast: a tapered black column on a footing, a head bar with four emissive
    lamp faces, and optionally one real light aimed across the site."""
    mf = f.sub(lx, ly, yaw, 0.0)
    mf.box("mast_foot", "concrete", 0.0, 0.0, -30.0, 10.0, 120.0, 120.0)
    mf.cyl("mast_pole", "black", 0.0, 0.0, 0.0, h, 9.0)
    mf.cyl("mast_collar", "steel", 0.0, 0.0, h - 120.0, h - 100.0, 12.0)
    mf.box("mast_bar", "dark_metal", 0.0, 0.0, h - 30.0, h - 10.0, 230.0, 16.0)
    for px in (-78.0, -26.0, 26.0, 78.0):
        mf.box("mast_head", "black", px, -12.0, h - 72.0, h - 30.0, 42.0, 30.0)
        mf.box("mast_lens", "glow_white", px, -28.5, h - 66.0, h - 38.0, 36.0, 1.5)
    if lit:
        mf.light("mast_light", 0.0, -70.0, h - 50.0, 700.0, 3200.0, (235, 240, 255))
    bump("flood masts")


# ------------------------------------------------------------------ one whole site
def build_site(clear, rng, name, bar_name, spot, min_z, ride_n0):
    """One whole climbing site on its own Batch: platform and sand, two towers, the viewing deck
    and stair, juice bar, entrance sign, path, planting, festoon, lamps, mast and plinth steps.
    Raises on any builder error (the caller discards the site). Returns (batch, next ride number)."""
    b = Batch()
    f = Frame(b, spot["cx"], spot["cy"], spot["mx"] + SAND_OVER, spot["yaw"])
    platform(b, f, spot["mn"])
    ride_n = ride_n0
    for ti, cx in enumerate(TOWER_LXS):
        ride_n = climbing_tower(f, rng, cx, ride_n, ti)
        # belayer benches landward of each mat, facing the wall
        face = TOWER_LY + WALL_THICK / 2.0
        for bx in (-520.0, -140.0, 240.0):
            bench(f, cx + bx, face + 720.0, 0.0, yaw=0.0)
    lockers(f, 0.0, 620.0, 0.0, yaw=0.0)
    viewing_deck(f, rng, name)
    juice_bar(f, rng, 1150.0, 980.0, bar_name)
    entrance_sign(f, -600.0, 1230.0, name)
    # stepping-disc path from the entrance to the mats
    discs = 0
    ly = 1140.0
    while ly >= 430.0:
        f.cyl("path_disc", "stone_light", -600.0, ly, -2.0, 2.0, 68.0)
        discs += 1
        ly -= 210.0
    bump("path discs", discs)
    # palms: east seaward corner and west landward corner (the stair owns the west seaward strip)
    planter_bed(f, rng, 1680.0, -950.0, 0.0, 300.0, 130.0, yaw=0.0)
    palm(f, rng, 1680.0, -950.0, 40.0, rng.uniform(620.0, 720.0))
    planter_bed(f, rng, -1680.0, 1080.0, 0.0, 300.0, 130.0, yaw=0.0)
    palm(f, rng, -1680.0, 1080.0, 40.0, rng.uniform(580.0, 680.0))
    for lx, ly2, ya in ((-1780.0, 300.0, 90.0), (1780.0, 300.0, 90.0)):
        planter_bed(f, rng, lx, ly2, 0.0, 380.0, 120.0, yaw=ya)
    # festoon poles over the juice terrace and two strings
    corners = [(640.0, 660.0), (1660.0, 660.0), (640.0, 1120.0), (1660.0, 1120.0)]
    for lx, ly2 in corners:
        f.box("festoon_base", "dark_metal", lx, ly2, -2.0, 10.0, 30.0, 30.0)
        f.cyl("festoon_pole", "black", lx, ly2, 0.0, 330.0, 5.0)
        f.box("festoon_cap", "bulb_warm", lx, ly2, 330.0, 338.0, 11.0, 11.0)
        bump("festoon poles")
    festoon(f, (640.0, 660.0, 322.0), (1660.0, 660.0, 322.0))
    festoon(f, (1660.0, 660.0, 322.0), (1660.0, 1120.0, 322.0))
    # path lamps, bins, flood mast
    lamp_post(f, -780.0, 820.0, light=True)
    lamp_post(f, -420.0, 520.0, light=False)
    waste_bin(f, -350.0, 1100.0, 0.0)
    waste_bin(f, 700.0, 620.0, 0.0)
    flood_mast(f, 1880.0, 700.0, yaw=-90.0, lit=True)
    f.light("site_light", 0.0, 300.0, 420.0, 800.0, 2600.0)
    # steps down from the plinth at the entrance (landward) and the water edge (seaward)
    step_flight(clear, f, -600.0, FP_LY1 + RIM, 0.0, 1.0, 360.0, min_z, f"{name} entrance steps")
    step_flight(clear, f, 800.0, FP_LY0 - RIM, 0.0, -1.0, 300.0, min_z, f"{name} water steps")
    bump("sites")
    return b, ride_n


# ------------------------------------------------------------------ ground scan and spot search
GROUND_WORDS = ("deck", "paving", "pave", "sand", "lawn", "court", "plinth", "pad", "lot", "ground",
                "landscape", "terrain", "walk", "plaza", "floor", "slab", "boardwalk", "stone",
                "marble", "inlay")
BLOCK_WORDS = ("water", "pool", "lagoon", "roof", "podium", "glass", "umb", "cabana", "canopy", "pergola",
               "wall", "rail", "sign", "house", "gar_slab", "rt_deck", "htl_", "villa_body",
               "villa_core", "bc_house", "sofa", "chair", "lounger", "daybed", "table", "bench",
               "fire", "fountain", "lamp", "stool", "dj_", "curtain", "cushion", "pillow", "towel",
               "palm", "frond", "tree", "leaf", "shrub", "hedge", "bush", "flower", "topiary",
               "bar_counter", "bar_top", "bar_back", "counter", "road", "street", "avenue", "asphalt",
               "kerb", "curb", "lane", "junction", "crossing", "tram", "car_", "veh_", "rsrl",
               "climb", "belay", "tower_", P)


def is_dry(label):
    """True when a traced hit names a surface a climbing site may stand on (never water, a road, a
    roof, a wall or furniture)."""
    if label == "landscape":
        return True
    low = label.lower()
    if any(w in low for w in BLOCK_WORDS):
        return False
    return any(w in low for w in GROUND_WORDS)


_world = [None]


def trace_point(x, y, ignore):
    """(z, actor label) of the first hit straight down at (x, y), past HLOD stand-ins; (None, '') on no hit."""
    if _world[0] is None:
        _world[0] = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(
            _world[0],
            unreal.Vector(x, y, 60000.0), unreal.Vector(x, y, -20000.0),
            unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
            unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None, ""
        t = h.to_tuple()
        if not t[0]:
            return None, ""
        actor = t[9] if len(t) > 9 and isinstance(t[9], unreal.Actor) else next(
            (v for v in t if isinstance(v, unreal.Actor)), None)
        if actor is not None and ("HLOD" in actor.get_actor_label()
                                  or "HLOD" in actor.get_class().get_name()):
            ignore.append(actor)
            continue
        if actor is not None and actor.get_class().get_name().startswith("Landscape"):
            return t[5].z, "landscape"
        return t[5].z, (actor.get_actor_label() if actor is not None else "")
    return None, ""


def try_spot(clear, cx, cy, yaw, max_range, min_z, what):
    """A spot check in stages: the River Walk keep-out at the centre and footprint corners, 5 quick
    traces, then the full grid under the plinth, then Clearance.is_clear, then a cross-check against
    city_clear's own ground trace. Returns (mn, mx, aabb) or (None, reason)."""
    ahw = (FP_W + 2 * RIM) / 2.0
    ahd = (FP_D + 2 * RIM) / 2.0
    probes = [(cx, cy)]
    for dx, dy in ((ahw, ahd), (-ahw, ahd), (ahw, -ahd), (-ahw, -ahd)):
        probes.append(rel(cx, cy, yaw, dx, dy))
    if any(RWK.rw_keepout(px, py) for (px, py) in probes):
        return None, "inside the River Walk keep-out"
    quick = [(0.0, 0.0), (ahw - 200.0, ahd - 200.0), (-(ahw - 200.0), ahd - 200.0),
             (ahw - 200.0, -(ahd - 200.0)), (-(ahw - 200.0), -(ahd - 200.0))]
    qz = []
    for dx, dy in quick:
        wx, wy = rel(cx, cy, yaw, dx, dy)
        z, label = trace_point(wx, wy, [])
        if z is None:
            return None, "no ground under the plinth"
        if min_z is not None and z <= min_z:
            return None, f"at/below bay water under the plinth ({label} z {z:.0f})"
        if not is_dry(label):
            return None, f"water, roof, road, wall or furniture under the plinth ({label})"
        if label.lower().startswith(BEACH_PREFIXES):
            return None, f"on a beach built by a beach-club job ({label})"
        qz.append(z)
    if max(qz) - min(qz) > max_range + 100.0:
        return None, f"ground varies over {max_range:.0f} cm"
    zs = []
    nx = max(3, int(round((FP_W + 2 * RIM) / GRID)))
    ny = max(3, int(round((FP_D + 2 * RIM) / GRID)))
    for i in range(nx + 1):
        for j in range(ny + 1):
            dx = -ahw + (FP_W + 2 * RIM) * i / nx
            dy = -ahd + (FP_D + 2 * RIM) * j / ny
            wx, wy = rel(cx, cy, yaw, dx, dy)
            z, label = trace_point(wx, wy, [])
            if z is None:
                return None, "no ground under the plinth"
            if min_z is not None and z <= min_z:
                return None, f"at/below bay water under the plinth ({label} z {z:.0f})"
            if not is_dry(label):
                return None, f"water, roof, road, wall or furniture under the plinth ({label})"
            if label.lower().startswith(BEACH_PREFIXES):
                return None, f"on a beach built by a beach-club job ({label})"
            zs.append(z)
    mn, mx = min(zs), max(zs)
    if mx - mn > max_range:
        return None, f"ground varies over {max_range:.0f} cm"
    x0, x1, y0, y1 = rect_bounds(cx, cy, FP_W + 2 * RIM, FP_D + 2 * RIM, yaw)
    if not clear.is_clear(x0, x1, y0, y1, mn - PLINTH_BELOW - 20.0, mx + SAND_OVER + SITE_H,
                          margin=MARGIN):
        return None, "blocked (see Clearance log)"
    for dx, dy in quick:                       # stand on clear.ground, never on a guessed height
        wx, wy = rel(cx, cy, yaw, dx, dy)
        gz = clear.ground(wx, wy)
        if gz is None or gz < mn - 80.0 or gz > mx + 80.0:
            return None, "city_clear ground disagrees with the scan"
    return (mn, mx, (x0, x1, y0, y1)), None


def water_probe_bay(cx, cy, yaw):
    """True when open bay water (a water hit at/below the surface) lies within 120 m seaward of
    the footprint: seaward is local -ly (the side opposite the juice bar)."""
    r = math.radians(yaw)
    sx, sy = math.sin(r), -math.cos(r)        # world direction of local (0, -1)
    px, py = math.cos(r), math.sin(r)         # world direction of local (1, 0)
    base = FP_D / 2.0
    for lat in (-1200.0, 0.0, 1200.0):
        for k in range(500, 12001, 1000):
            x = cx + sx * (base + k) + px * lat
            y = cy + sy * (base + k) + py * lat
            z, label = trace_point(x, y, [])
            if z is not None and (z <= BAY_WATER_Z + 8.0 or "water" in label.lower()):
                return True
    return False


def water_probe_resort(cx, cy, yaw):
    """True when resort water (lagoon, beach-club or pool water by label) lies within 90 m of
    the footprint centre in any of the frame's four directions."""
    for dx, dy in ((1.0, 0.0), (-1.0, 0.0), (0.0, 1.0), (0.0, -1.0)):
        for k in range(1000, 9001, 1000):
            for lat in (-1000.0, 0.0, 1000.0):
                x, y = rel(cx, cy, yaw, dx * k - dy * lat, dy * k + dx * lat)
                z, label = trace_point(x, y, [])
                if z is not None and "water" in label.lower():
                    return True
    return False


def find_north_spots(clear, want, tally):
    """The first `want` accepted spots on the north pad's natural shore (yaw 180: juice bar
    landward to the south, water probed to the north), scanning south to north, west to east."""
    found = []
    yaw = 180.0
    ys = []
    y = NORTH_Y[0]
    while y <= NORTH_Y[1]:
        ys.append(y)
        y += 500.0
    xs = []
    x = NORTH_X[0]
    while x <= NORTH_X[1]:
        xs.append(x)
        x += 500.0
    for cy in ys:
        for cx in xs:
            if any(math.hypot(cx - s["cx"], cy - s["cy"]) < 5500.0 for s in found):
                continue
            got, reason = try_spot(clear, cx, cy, yaw, MAX_RANGE_NORTH, MIN_DRY_Z, "north shore")
            if got is None:
                tally[reason] = tally.get(reason, 0) + 1
                continue
            if not water_probe_bay(cx, cy, yaw):
                tally["no bay water within 120 m seaward"] = tally.get("no bay water within 120 m seaward", 0) + 1
                continue
            mn, mx, aabb = got
            found.append({"cx": cx, "cy": cy, "yaw": yaw, "mn": mn, "mx": mx, "aabb": aabb,
                          "max_range": MAX_RANGE_NORTH, "where": "north pad shore"})
            if len(found) >= want:
                return found
    return found


def block_centre(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def front_yaw(block):
    """The cardinal yaw facing the district centre (r3_resort's convention), degrees."""
    cx, cy = block_centre(block)
    tx, ty = DP.DISTRICTS["resort"]["centre"]
    dx, dy = tx - cx, ty - cy
    if abs(dx) >= abs(dy):
        return 0.0 if dx > 0 else 180.0
    return 90.0 if dy > 0 else -90.0


def block_offsets(lim):
    """Candidate centres round a block centre, nearest first."""
    offs = [(0.0, 0.0)]
    for step in (500.0, 1000.0, 1500.0):
        if lim >= step:
            for dx, dy in ((step, 0.0), (-step, 0.0), (0.0, step), (0.0, -step),
                           (step, step), (-step, step), (step, -step), (-step, -step)):
                offs.append((dx, dy))
    return offs


def find_resort_spots(clear, want, tally):
    """The first `want` accepted spots on the Lagoon Resort blocks, centre-out per block
    (beach_resort.py's search), with lagoon water probed within 90 m."""
    found = []
    blocks = DP.theme_blocks("resort")
    centre = DP.DISTRICTS["resort"]["centre"]
    block_order = sorted(blocks, key=lambda bl: math.hypot(block_centre(bl)[0] - centre[0],
                                                           block_centre(bl)[1] - centre[1]))
    lim = OP.EDGE_KEEP * 2.0 - 100.0 - max(FP_W, FP_D) / 2.0 - RIM
    offs = block_offsets(lim)
    for block in block_order:
        if len(found) >= want:
            break
        yaw = front_yaw(block)
        cxb, cyb = block_centre(block)
        for dx, dy in offs:
            if len(found) >= want:
                break
            cx, cy = cxb + dx, cyb + dy
            if any(math.hypot(cx - s["cx"], cy - s["cy"]) < 5500.0 for s in found):
                continue
            got, reason = try_spot(clear, cx, cy, yaw, MAX_RANGE_RESORT, None, f"resort block {block}")
            if got is None:
                tally[reason] = tally.get(reason, 0) + 1
                continue
            if not water_probe_resort(cx, cy, yaw):
                tally["no lagoon water within 90 m"] = tally.get("no lagoon water within 90 m", 0) + 1
                continue
            mn, mx, aabb = got
            found.append({"cx": cx, "cy": cy, "yaw": yaw, "mn": mn, "mx": mx, "aabb": aabb,
                          "max_range": MAX_RANGE_RESORT, "where": f"resort block {block}"})
            break        # one site per block; move on so the sites spread over the resort
    return found


def _ang_diff(a, b):
    d = (a - b) % 360.0
    return 360.0 - d if d > 180.0 else d


def find_far_spot(clear, tally):
    """The first accepted spot on the far coast's polar ring (angles outside the sea-channel
    sector, radii nearest the shore first; yaw = angle - 90 puts the juice bar landward and the
    water probe seaward toward the tower), or None."""
    angles = []
    seen = set()
    a = 0.0
    step = 6.0
    while True:
        for cand in ((a,) if a == 0.0 else (a, -a)):
            v = cand
            while v < -44.0:
                v += 360.0
            while v >= 360.0:
                v -= 360.0
            if -44.0 <= v <= 184.0 and _ang_diff(v, CHANNEL_HEADING) >= CHANNEL_EXCLUDE and v not in seen:
                seen.add(v)
                angles.append(v)
        a += step
        if a >= 188.0:
            break
    for ang in angles:
        yaw = ang - 90.0
        th = math.radians(ang)
        for rad in FAR_RADII:
            cx, cy = rad * math.cos(th), rad * math.sin(th)
            got, reason = try_spot(clear, cx, cy, yaw, MAX_RANGE_FAR, MIN_DRY_Z, "far coast")
            if got is None:
                tally[reason] = tally.get(reason, 0) + 1
                continue
            if not water_probe_bay(cx, cy, yaw):
                tally["no bay water within 120 m seaward"] = tally.get("no bay water within 120 m seaward", 0) + 1
                continue
            mn, mx, aabb = got
            return {"cx": cx, "cy": cy, "yaw": yaw, "mn": mn, "mx": mx, "aabb": aabb,
                    "max_range": MAX_RANGE_FAR,
                    "where": f"far coast angle {ang:.0f} deg radius {rad:.0f}"}
    return None


# ------------------------------------------------------------------ ride jsons
def write_rides():
    """Write the climb centrelines for the ride system (the rideable handover for these towers)."""
    if not RIDES:
        log("rides: none built, no json written")
        return
    os.makedirs(RIDES_DIR, exist_ok=True)
    for label, js in RIDES:
        path = os.path.join(RIDES_DIR, label.replace("ride_", P + "ride_") + ".json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(js, fh, indent=1)
        log("ride json: %s (%s, %d points, width %.0f)" % (path, js["kind"], len(js["points"]), js["width"]))


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    load_materials()            # before anything is destroyed: a missing asset stops the run intact
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
    log(f"destroyed previous {P}* actors (this run only)")
    # allow_water: the north/far shores sit inside city_clear's coarse WATER plan rectangles;
    # the dry traces, level check and water probes in try_spot/water_probe_* keep every piece
    # on dry land (beach_north_pad.py / beach_far_coast.py / par_muscle_beach.py precedent).
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    master = Batch()
    built = []
    tally_all = {}

    def claim_and_log(name, spot):
        x0, x1, y0, y1 = spot["aabb"]
        clear.claim(x0, x1, y0, y1, spot["mn"] - PLINTH_BELOW - 20.0, spot["mx"] + SAND_OVER + SITE_H)
        built.append((name, spot))
        log(f"built {name} at ({spot['cx']:.0f}, {spot['cy']:.0f}) yaw {spot['yaw']:.0f}, {spot['where']}, "
            f"ground {spot['mn']:.0f}..{spot['mx']:.0f}")

    # (name, spot, min_z for its step flights) in build order: north shore x1, resort x1, far coast x1
    plan = []
    tally = {}
    north = find_north_spots(clear, 1, tally)
    for spot in north:
        plan.append((NAMES[len(plan)], spot, MIN_DRY_Z))
    if not north:
        log("north shore: no site found")
    for k, v in tally.items():
        tally_all[k] = tally_all.get(k, 0) + v
    tally = {}
    resort = find_resort_spots(clear, 1, tally)
    for spot in resort:
        plan.append((NAMES[len(plan)], spot, None))
    if not resort:
        log("Lagoon Resort: no site found")
    for k, v in tally.items():
        tally_all[k] = tally_all.get(k, 0) + v
    tally = {}
    far = find_far_spot(clear, tally)
    if far is not None:
        plan.append((NAMES[len(plan)], far, MIN_DRY_Z))
    else:
        log("far coast: no site found")
    for k, v in tally.items():
        tally_all[k] = tally_all.get(k, 0) + v

    ride_n = 1
    for name, spot, min_z in plan:
        rng = random.Random(8730 + len(built))
        # re-check the exact footprint now (earlier sites' claims included) before building
        got, reason = try_spot(clear, spot["cx"], spot["cy"], spot["yaw"],
                               spot["max_range"], min_z, name)
        if got is None:
            log(f"skip {name}: spot no longer clear ({reason})")
            SKIPPED.append(name)
            continue
        snap = dict(COUNT)
        rides_snap = len(RIDES)
        try:
            built_batch, ride_n_next = build_site(clear, rng, name, BAR_NAMES[len(built) % len(BAR_NAMES)],
                                                  spot, min_z, ride_n)
        except Exception:
            log(f"builder failed for {name} (site discarded, nothing merged)\n{traceback.format_exc()}")
            SKIPPED.append(name)
            COUNT.clear()
            COUNT.update(snap)
            del RIDES[rides_snap:]
            continue
        ride_n = ride_n_next
        master.merge(built_batch)
        claim_and_log(name, spot)
        log(f"  {name}: sand top z {spot['mx'] + SAND_OVER:.0f}, frame yaw {spot['yaw']:.0f}")
    # ride marks for the kept sites only (discarded sites' marks were never spawned: they are
    # made at flush time, and RIDES/truncation above keep the json list in step)
    master.flush()
    for label, js in RIDES:
        wx, wy = js["points"][0][0], js["points"][0][1]
        wz = js["points"][0][2]
        ride_mark(label, wx, wy, wz)
    try:
        write_rides()
    except Exception:
        log(f"FAILED writing ride json:\n{traceback.format_exc()[-1500:]}")
        SKIPPED.append("ride json (error)")
    log(f"sites built: {len(built)} ({', '.join(n for n, _ in built) or 'none'}); "
        f"towers: {COUNT.get('climbing towers', 0)}; rides: {len(RIDES)}")
    log(f"skipped: {len(SKIPPED)} ({', '.join(SKIPPED) or 'none'})")
    if tally_all:
        log("skip reasons: " + "; ".join(f"{k} ({v})" for k, v in sorted(tally_all.items())))
    for key in ("sites", "plinth decks", "sand beds", "step flights", "climbing towers", "tower frames",
                "viewing decks", "viewing stairs", "glass rails", "deck daybeds", "deck planters",
                "juice bars", "entrance signs", "locker stations", "benches", "fall mats",
                "auto belays", "holds", "crash pads", "palms", "planter beds",
                "path discs", "festoon poles", "festoon spans", "festoon bulbs",
                "lamps", "bins", "flood masts", "stools", "signs", "lights", "ride marks"):
        if COUNT.get(key):
            log(f"  {key}: {COUNT[key]}")


LOG_PATH = os.path.splitext(__file__)[0] + ".txt"
try:
    run()
except Exception:
    LOG.append("FATAL\n" + traceback.format_exc())
    print("FATAL\n" + traceback.format_exc())
try:
    with open(LOG_PATH, "w") as fh:
        fh.write("\n".join(LOG) + "\n")
    print(f"wrote {LOG_PATH}")
except Exception:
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
