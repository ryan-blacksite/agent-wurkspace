"""wp_slide_mountain (SWARM.md row 1177, label prefix wpsx_, folder City/Attractions/WaterPark/Slides).

SWARM.md row 1177, word for word:
"| 1177 | `wp_slide_mountain` | Water park plot `slides`: a rock slide mountain with at least
15 slides: body slides, raft slides, a free-fall capsule, a 6-lane mat racer, a funnel bowl
and a water coaster that climbs uphill on jets. Each slide is a `track` ride with `slide`
and ends in a swimmable splash pool; stairs and towers to the tops. | `wpsx_` |
`City/Attractions/WaterPark/Slides` | 1162 | open |"

Ryan (Dec 17): "Nothing in this town can be for looks only." So every slide here is a full
ride under the "Everything works" contract (SWARM.md rows 1162-1196), the pools are real
swimmable water, and the stairs really reach the tops.

Governing rules: SWARM.md's top sections and RULES.md (the two rules: never delete or rename
a file; never change or destroy anything that isn't mine), the "Everything works" contract,
and the City build-out rules. Additions only: the ONLY actors ever destroyed are wpsx_* from
a previous run of this script. Every actor I spawn carries my prefix; materials are the
existing ones under unreal/Content (none created, none edited); invented names only, no
people, no real brands.

Where (from job 1162, nothing guessed): the plot `slides` of the `water_park` site in
unreal/Scripts/attractions_sites.json (the middle third of the 400 x 350 m water park).
If that file is missing (1162 not run) the script falls back to the first water-park
candidate rect, says so in the log, and still clears every spot with city_clear.
The whole attraction sits inside the plot with PLOT_INSET clear of the corner piles.

What it builds:
  - The plot deck: a stone platform over the plot (over open water when the site is new
    ground), kerbed, with a paver field - the ground everything stands on.
  - MAUNA WAI, the rock slide mountain: a terraced rock cone 52 m tall built from
    stacked stone courses and hundreds of boulders, four walkable terrace rings, and a
    switchback stair tower on its west side with bridges to every terrace.
  - 15 rideable slides, each a `track` ride (SWARM.md contract): WurkRideStation box tagged
    type:track + slide + ride:<id>, a WurkRidePoint chain (wpsx_trk_<id>_<0000>, i:<n>,
    roll = bank) every ~4.5 m (the contract's 2-5 m), and a WurkRideCar with car:1 and seat height:
      body slides (open flume):    RIPTIDE RUSH, COBRA CURL, AQUA LOOP, SUNBURN,
                                   PALM PLUNGE, CANNONBALL
      raft slides (wide channel): KRAKEN KRASH, TIKI TWIST, WAVE WARP
      BIG KAHUNA (boomerang wall), VERTIGO (speed drop)
      THE DROP (free-fall capsule tower, glass front, drop floor)
      MAELSTROM (funnel bowl tower)
      SIX SHOOTER (6-lane mat racer)
      JET STREAM (water coaster that climbs uphill on jets: launch tags on the climbs)
  - A ring of splash pools round the mountain plus the racer, capsule, funnel and coaster
    pools: basin, walls, water sheet, coping, steps, foam and buoys. Each pool has a hidden
    no-collision WurkSwim volume from the water surface down to its floor.
  - Entry plaza (gate arch, ticket booths, lockers, food kiosk), loungers, cabanas,
    umbrellas, palms, planters, lanterns, lifeguard chairs and lit signs.

Run in the live editor (PC session only, after job 1162):
    py "Scripts/wp_slide_mountain.py"
Log: wp_slide_mountain.txt next to this script. Never saves. Safe to re-run.
Units are centimetres, z is up. Model: SubQ Savant 1.4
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

P = "wpsx_"
FOLDER = "City/Attractions/WaterPark/Slides"
SITE_JSON = os.path.join(HERE, "attractions_sites.json")
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

WATER_Z = -3750.0        # bay / ocean water surface (city_plan.WATER_Z)
PLOT_INSET = 900.0       # keep-off from the plot edge (the atsx_ corner piles sit on it)
DECK_OFF = 20.0          # platform top above the site datum
POOL_DEPTH = 110.0       # water depth in every splash pool
POOL_WATER_UP = 112.0    # pool water surface above the deck
POOL_WALL_H = 132.0      # basin wall top above the deck
TUBE_R = 65.0            # enclosed tube slide radius
FLUME_W = 150.0          # open flume channel width
FLUME_WALL_H = 52.0      # open flume wall height over the floor
POINT_STEP = 450.0       # ride point spacing (contract: every 2-5 m)
MARGIN = 50.0

MATS = {
    "rock": ["/Game/Bay/MI_Bay_Rock", "/Game/Bay/MI_Bay_Stone"],
    "rock_dark": ["/Game/Bay/East/Globe/M_Nglx_DarkStone", "/Game/Bay/MI_Bay_Rock"],
    "rock_light": ["/Game/Bay/TerrainDetail/M_Terrx_Limestone", "/Game/Bay/MI_Bay_Stone"],
    "stone": ["/Game/City/Storefronts/MI/MI_SF_Stone", "/Game/City/Storefronts/MI/MI_SF_StoneLight"],
    "stone_white": ["/Game/City/Storefronts/MI/MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "granite": ["/Game/City/RealBuildings/M_RB_PathGranite", "/Game/City/Storefronts/MI/MI_SF_Stone"],
    "deck": ["/Game/City/RealBuildings/M_RB_Pavers", "/Game/City/StreetLife/M_Lifex_PaverField"],
    "white": ["/Game/City/Plazas/M_PLZ_White", "/Game/City/Storefronts/MI/MI_SF_PaleStone"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete", "/Game/City/Storefronts/MI/MI_SF_Stone"],
    "steel": ["/Game/City/StreetLife/M_Lifex_BrushedSteel", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "black": ["/Game/City/StreetLife/M_Lifex_Black", "/Game/City/Storefronts/MI/MI_SF_Black"],
    "black_metal": ["/Game/City/Storefronts/MI/MI_SF_BlackMetal", "/Game/City/StreetLife/M_Lifex_Black"],
    "glass": ["/Game/City/Storefronts/MI/MI_SF_Glass"],
    "teal": ["/Game/City/StreetLife/M_Lifex_AwningTeal", "/Game/City/StreetLife/M_Lifex_FruitGreen"],
    "coral": ["/Game/City/StreetLife/M_Lifex_FruitRed", "/Game/City/Storefronts/MI/MI_SF_AwningRed"],
    "navy": ["/Game/City/StreetLife/M_Lifex_UmbNavy", "/Game/City/StreetLife/M_Lifex_AwningTeal"],
    "lime": ["/Game/City/StreetLife/M_Lifex_FruitGreen", "/Game/City/StreetLife/M_Lifex_AwningTeal"],
    "cream": ["/Game/City/Storefronts/MI/MI_SF_AwningCream", "/Game/City/StreetLife/M_Lifex_UmbCream"],
    "leaf": ["/Game/City/StreetLife/M_Lifex_LeafA", "/Game/City/StreetLife/M_Lifex_LeafB"],
    "planter": ["/Game/City/StreetLife/M_Lifex_PlanterStone", "/Game/City/Storefronts/MI/MI_SF_Stone"],
    "soil": ["/Game/City/StreetLife/M_Lifex_Soil", "/Game/City/Plazas/M_PLZ_Soil"],
    "water": ["/Game/City/Plazas/M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "water_deep": ["/Game/Bay/M_Bay_Water", "/Game/City/Plazas/M_PLZ_Water"],
    "bulb": ["/Game/City/StreetLife/M_Lifex_BulbWarm", "/Game/City/Signage/M_SGN_GlowWarm"],
    "glow": ["/Game/City/Signage/M_SGN_GlowWarm", "/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "glow_white": ["/Game/City/Signage/M_SGN_GlowWhite", "/Game/City/Signage/M_SGN_GlowWarm"],
    "brass": ["/Game/City/Storefronts/MI/MI_SF_BrassGold"],
    "timber": ["/Game/Bay/MI_Bay_Boardwalk"],
    "timber_dark": ["/Game/City/StreetLife/MI_Lifex_BarkDark", "/Game/City/StreetLife/M_Lifex_WoodDark"],
    "foam": ["/Game/City/Plazas/M_PLZ_White", "/Game/City/Storefronts/MI/MI_SF_PaleStone"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"
PALM = "/Game/Exterior/Props/SM_ext_palm"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

NO_SHADOW = ("water", "foam", "bulb", "glow", "glass")

LOG = []
COUNT = {}
SKIPPED = []
M = {}

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
WORLD = None
_SDS = [None]
_CLEAR = [None]
_USED_LABELS = set()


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


def rel(ox, oy, yaw, lx, ly):
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


def uniq(label):
    n, k = label, 2
    while n in _USED_LABELS:
        n = "%s_%d" % (label, k)
        k += 1
    _USED_LABELS.add(n)
    return n


def set_tags(a, tags):
    """Actor tags (the ride contract: WurkRideStation, WurkRidePoint, ride:<id>, ...)."""
    try:
        a.set_editor_property("tags", [unreal.Name(t) for t in tags])
    except Exception as e:  # noqa: BLE001
        log("  note: tags %s not set on %s: %s" % (tags, a.get_actor_label(), e))


def add_ism(a, mesh, mat, transforms, shadow=True, world_space=True):
    """Add one InstancedStaticMeshComponent (one mesh, one material) to actor a and fill it."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        log("mesh %s did not load: %s skipped" % (mesh, a.get_actor_label()))
        return None
    if _SDS[0] is None:
        _SDS[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _SDS[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(
        parent_handle=root, new_class=unreal.InstancedStaticMeshComponent, blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():
        if _m is None:
            continue
        try:
            base = _m.get_base_material()
        except Exception:  # noqa: BLE001
            continue
        if base is None:
            continue
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log("  note: ISM usage not flagged on %s: %s" % (base.get_name(), e))
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, world_space)
    return comp


class Batch:
    """Queues instances by (part label, mesh, material key), plus signs, lights, tagged
    special actors and ride route points. flush() makes one ISM actor per queue entry."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []
        self.specials = []   # (label, parts queue, tags, (x, y, z, yaw))
        self.points = []     # (label, (x, y, yaw, pitch, roll, z), tags)

    def _put(self, label, mesh, mk, t):
        if mk not in MATS:
            raise KeyError("material key %r is not in MATS" % (mk,))
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(abs(sx), abs(sy), abs(sz)) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, zc, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, zc, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, zc, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def point(self, label, x, y, z, yaw, pitch, roll, tags):
        self.points.append((label, (x, y, yaw, pitch, roll, z), tags))

    def special(self, label, parts, tags, x, y, z, yaw=0.0):
        self.specials.append((label, parts, tags, (x, y, z, yaw)))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights
        self.specials += other.specials
        self.points += other.points

    def flush(self, tags=None, label_prefix=""):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor("%s%s_%s_%s" % (label_prefix, label, mk, mesh.rsplit("/", 1)[-1]),
                      mesh, M[mk], ts, shadow, tags)
            n += len(ts)
        for label, parts, tgs, (x, y, z, yaw) in self.specials:
            special_actor(label, parts, tgs, x, y, z, yaw)
        for label, (x, y, yaw, pitch, roll, z), tgs in self.points:
            point_actor(label, x, y, z, yaw, pitch, roll, tgs)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log("  flushed %d instances in %d ISM actors; %d tagged actors; %d route points; "
            "%d signs; %d lights" % (n, len(self.q), len(self.specials), len(self.points),
                                     len(self.texts), len(self.lights)))
        self.q, self.texts, self.lights, self.specials, self.points = {}, [], [], [], []


def ism_actor(label, mesh, mat, transforms, shadow=True, tags=None):
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    add_ism(a, mesh, mat, transforms, shadow)
    if tags:
        set_tags(a, tags)
    return a


def special_actor(label, parts, tags, x, y, z, yaw=0.0):
    """One tagged actor at (x, y, z) carrying one ISM per queued part, instances in its own
    space (a ride station kiosk or a ride car: several components in one actor)."""
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(x, y, z),
                                 unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_label(P + uniq(label))
    a.set_folder_path(FOLDER + "/Rides")
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for (part, mesh, mk), ts in sorted(parts.items(), key=lambda kv: (kv[0][0], kv[0][1], kv[0][2])):
        if not ts:
            continue
        shadow = not any(w in mk for w in NO_SHADOW)
        add_ism(a, mesh, M[mk], ts, shadow, world_space=False)
    set_tags(a, tags)
    bump("tagged ride actors")
    return a


def point_actor(label, x, y, z, yaw, pitch, roll, tags):
    """A bare tagged actor: one ride route point (WurkRidePoint, i:<n>, ride:<id>)."""
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw))
    a.set_actor_label(P + uniq(label))
    a.set_folder_path(FOLDER + "/Rides")
    set_tags(a, tags)
    bump("route points")
    return a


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
    c.set_editor_property("text_render_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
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
    c.set_editor_property("light_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + uniq(label))
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


class Frame:
    """A local frame: lx forward, ly left, z up from oz, turned by yaw."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def at3(self, lx, ly, lz):
        x, y = self.world(lx, ly)
        return (x, y, self.oz + lz)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw + yaw, pitch, roll, ry)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw, pitch, roll)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


# ------------------------------------------------------------------ setup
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


def read_site():
    """The `slides` plot of the `water_park` site written by job 1162, or the fallback."""
    if os.path.isfile(SITE_JSON):
        try:
            with open(SITE_JSON, "r", encoding="utf-8") as fh:
                data = json.load(fh)
            wp = data["sites"]["water_park"]
            plot = wp.get("plots", {}).get("slides")
            if plot and all(k in plot for k in ("x0", "x1", "y0", "y1", "z")):
                log("site: water_park plot slides from %s: (%.0f..%.0f, %.0f..%.0f) z %.0f new_ground=%s"
                    % (SITE_JSON, plot["x0"], plot["x1"], plot["y0"], plot["y1"], plot["z"],
                       wp.get("new_ground")))
                return dict(plot), bool(wp.get("new_ground"))
            log("site json has no water_park slides plot: using the fallback rect")
        except Exception as e:  # noqa: BLE001
            log("site json unreadable (%s): using the fallback rect" % e)
    else:
        log("site json missing (%s): job 1162 not run? Using the fallback rect" % SITE_JSON)
    # fallback: the middle third of the first water-park candidate (sys_attraction_sites WATER_CANDS[0])
    x0, x1, y0, y1 = -230000.0, -190000.0, 85000.0, 120000.0
    w = (x1 - x0) / 3.0
    return ({"x0": x0 + w, "x1": x0 + 2.0 * w, "y0": y0, "y1": y1, "z": WATER_Z}, True)


def destroy_own():
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log("removed %d old %s* actors (no other actor touched)" % (len(gone), P))


# ------------------------------------------------------------------ the plot deck
def build_platform(clear, plot, new_ground):
    """The plot deck: a stone platform over the whole plot (over open water when the site is
    new ground), kerbed, paver field on top. Returns (Frame, base_top, half_l, half_w)."""
    x0, x1 = plot["x0"] + PLOT_INSET, plot["x1"] - PLOT_INSET
    y0, y1 = plot["y0"] + PLOT_INSET, plot["y1"] - PLOT_INSET
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    long_is_y = (y1 - y0) >= (x1 - x0)
    yaw = 90.0 if long_is_y else 0.0
    half_l = ((y1 - y0) if long_is_y else (x1 - x0)) / 2.0
    half_w = ((x1 - x0) if long_is_y else (y1 - y0)) / 2.0
    zs = []
    for (px, py) in ((cx, cy), (x0, y0), (x1, y0), (x0, y1), (x1, y1)):
        try:
            z = clear.ground(px, py)
        except Exception:  # noqa: BLE001
            z = None
        if z is not None:
            zs.append(z)
    zs.sort()
    watery = new_ground or (not zs) or all(abs(z - WATER_Z) < 120.0 for z in zs)
    if watery:
        base_top = max(plot["z"], WATER_Z) + DECK_OFF
        bot = base_top - 700.0
    else:
        base_top = zs[-1] + DECK_OFF
        bot = zs[0] - 150.0
    bx0, bx1, by0, by1 = x0, x1, y0, y1
    why = clear.blocked_by(bx0, bx1, by0, by1, bot, base_top + 40.0)
    if why:
        log("PLATFORM NOT CLEAR: %s; nothing built" % why)
        return (None, None, None, None)
    clear.claim(bx0, bx1, by0, by1, bot, base_top + 40.0)
    b = Batch()
    f2 = Frame(b, cx, cy, 0.0, yaw)
    f2.box("plot_deck_under", "concrete", 0.0, 0.0, bot - base_top, -12.0, 2.0 * half_l, 2.0 * half_w)
    f2.box("plot_deck", "deck", 0.0, 0.0, -12.0, 0.0, 2.0 * half_l, 2.0 * half_w)
    for side in (-1.0, 1.0):
        f2.box("plot_kerb_l", "stone_white", 0.0, side * (half_w - 25.0), 0.0, 34.0,
               2.0 * half_l, 50.0)
        f2.box("plot_kerb_w", "stone_white", side * (half_l - 25.0), 0.0, 0.0, 34.0,
               50.0, 2.0 * half_w)
    for i in range(9):
        f2.box("plot_band", "granite", -half_l + 600.0 + i * (2.0 * half_l - 1200.0) / 8.0, 0.0,
               -1.0, 3.5, 90.0, 2.0 * half_w - 160.0)
    b.flush()
    log("plot deck: %.0f x %.0f cm, top z %.0f (%s), %d bands"
        % (2.0 * half_l, 2.0 * half_w, base_top,
           "over open water, new ground" if watery else "on mainland ground %s" % zs, 9))
    return (Frame(None, cx, cy, base_top, yaw), base_top, half_l, half_w)


# ------------------------------------------------------------------ shared water park parts
def swim_volume(label, x, y, z0, z1, sx, sy, yaw=0.0, kind="pool"):
    """One hidden, no-collision box tagged WurkSwim from the water surface down to the floor."""
    h = z1 - z0
    if h < 60.0:
        return None
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(x, y, (z0 + z1) / 2.0),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_label(P + uniq(label))
    a.set_folder_path(FOLDER + "/Swim")
    comp = add_ism(a, CUBE, M["water"], [xform(0.0, 0.0, 0.0, 0.0, sx / 100.0, sy / 100.0, h / 100.0)],
                   shadow=False, world_space=False)
    for what, fn in (("no collision", lambda: comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)),
                     ("no shadow", lambda: comp.set_editor_property("cast_shadow", False)),
                     ("hidden in game", lambda: a.set_actor_hidden_in_game(True)),
                     ("actor collision off", lambda: a.set_actor_enable_collision(False))):
        try:
            fn()
        except Exception as e:  # noqa: BLE001
            log("  %s not set on %s: %s" % (what, label, e))
    set_tags(a, ["WurkSwim", "type:" + kind, "depth:%d" % int(h)])
    bump("swim volumes")
    return a


def rail_line(f, x0, y0, x1, y1, z, h=108.0, mk="steel", posts=3):
    """A handrail along a line in this frame: end and mid posts plus rails at h and h/2."""
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy)
    if ln < 30.0:
        return
    yaw = math.degrees(math.atan2(dy, dx))
    for dz, th in ((h, 7.0), (h / 2.0, 5.0)):
        f.boxc("rail_bar", mk, (x0 + x1) / 2.0, (y0 + y1) / 2.0, z + dz, ln, th, th, yaw=yaw)
    for i in range(max(2, posts + 1)):
        t = i / float(max(1, posts))
        f.cyl("rail_post", mk, x0 + dx * t, y0 + dy * t, z, z + h + 6.0, 3.5)


def stair_flight(f, x0, y0, z0, x1, y1, z1, width=220.0, tag="stair"):
    """A walkable straight stair from (x0,y0,z0) to (x1,y1,z1) in this frame: treads,
    sloped stringers, posts and a stepped handrail on both sides."""
    dx, dy = x1 - x0, y1 - y0
    run = math.hypot(dx, dy)
    rise = z1 - z0
    if run < 20.0 or abs(rise) < 15.0:
        return
    yaw = math.degrees(math.atan2(dy, dx))
    n = max(6, int(math.ceil(abs(rise) / 17.0)))
    td = run / n
    ux, uy = dx / run, dy / run
    nx, ny = -uy, ux
    for i in range(n):
        t = (i + 0.5) / n
        zt = z0 + rise * (i + 1) / n
        f.box(tag + "_tread", "deck", x0 + dx * t, y0 + dy * t, zt - 12.0, zt, td + 1.5, width, yaw=yaw)
        if i % 4 == 0 or i == n - 1:
            zb = z0 + rise * i / n
            for side in (-1.0, 1.0):
                px, py = x0 + dx * t + nx * side * (width / 2.0 - 8.0), y0 + dy * t + ny * side * (width / 2.0 - 8.0)
                f.cyl(tag + "_rail_post", "steel", px, py, zb, zt + 100.0, 3.5)
    ln = math.hypot(run, rise)
    pitch = math.degrees(math.atan2(rise, run))
    for side in (-1.0, 1.0):
        f.boxc(tag + "_stringer", "steel",
               (x0 + x1) / 2.0 + nx * side * (width / 2.0 - 8.0),
               (y0 + y1) / 2.0 + ny * side * (width / 2.0 - 8.0),
               (z0 + z1) / 2.0 + 52.0, ln, 6.0, 6.0, yaw=yaw, pitch=pitch)
        f.boxc(tag + "_stringer_low", "steel",
               (x0 + x1) / 2.0 + nx * side * (width / 2.0 - 8.0),
               (y0 + y1) / 2.0 + ny * side * (width / 2.0 - 8.0),
               (z0 + z1) / 2.0 - 24.0, ln, 12.0, 26.0, yaw=yaw, pitch=pitch)
    bump("stair flights")


def planter(f, lx, ly, base_z, tag="planter"):
    """A coping-ringed stone planter with soil below the rim and a leafy shrub on the soil."""
    gf = f.sub(lx, ly, 0.0, z=base_z)
    gf.cyl("planter_pot", "planter", 0.0, 0.0, 0.0, 52.0, 55.0)
    gf.cyl("planter_rim", "stone_white", 0.0, 0.0, 52.0, 57.0, 57.0)
    gf.cyl("planter_soil", "soil", 0.0, 0.0, 40.0, 46.0, 49.0)
    gf.ell("shrub_core", "leaf", 0.0, 0.0, 72.0, 30.0, 30.0, 26.0)
    for k, (dx, dy) in enumerate(((-22.0, 0.0), (22.0, 0.0), (0.0, -22.0), (0.0, 22.0), (0.0, 0.0))):
        gf.ell("shrub_leaf", "leaf", dx, dy, 82.0 + (k % 2) * 10.0, 17.0, 17.0, 15.0)
    bump("planters")


def lantern(f, lx, ly, base_z):
    """A black lantern post with a warm emissive globe and cap (light comes from point lights)."""
    gf = f.sub(lx, ly, 0.0, z=base_z)
    gf.cyl("lantern_base", "black", 0.0, 0.0, 0.0, 2.5, 12.0)
    gf.cyl("lantern_post", "black", 0.0, 0.0, 2.5, 210.0, 2.6)
    gf.cyl("lantern_collar", "steel", 0.0, 0.0, 204.0, 208.0, 4.0)
    gf.cyl("lantern_globe", "bulb", 0.0, 0.0, 210.0, 226.0, 5.5)
    gf.cyl("lantern_cap", "black", 0.0, 0.0, 226.0, 227.5, 5.0)
    bump("lanterns")


def palm(f, lx, ly, base_z, s=1.0, rng=None):
    """A palm from the existing exterior prop on a small planted ring."""
    gf = f.sub(lx, ly, 0.0, z=base_z)
    gf.cyl("palm_ring", "planter", 0.0, 0.0, 0.0, 18.0, 70.0 * s)
    gf.b._put("palm", PALM, "leaf", xform(0.0, 0.0, 0.0))
    bump("palms")


def cabana(f, lx, ly, yaw, tag="cabana"):
    """A white cabana: four posts, a flat fabric roof, a back panel, a daybed with a cushion."""
    gf = f.sub(lx, ly, yaw)
    for sx in (-110.0, 110.0):
        for sy in (-110.0, 110.0):
            gf.box("cab_post", "white", sx, sy, 0.0, 230.0, 10.0, 10.0)
    gf.box("cab_roof", "cream", 0.0, 0.0, 230.0, 242.0, 280.0, 280.0)
    gf.box("cab_back", "white", -140.0, 0.0, 0.0, 200.0, 8.0, 240.0)
    gf.box("cab_bed", "timber", 40.0, 0.0, 0.0, 40.0, 150.0, 200.0)
    gf.box("cab_cush", "cream", 40.0, 0.0, 40.0, 58.0, 140.0, 190.0)
    bump("cabanas")


def lounger(f, lx, ly, yaw):
    """A white lounger with a teal cushion and a small side table."""
    gf = f.sub(lx, ly, yaw)
    gf.box("lng_frame", "white", 0.0, 0.0, 0.0, 26.0, 190.0, 62.0)
    gf.box("lng_cush", "teal", 0.0, 12.0, 26.0, 34.0, 168.0, 56.0)
    gf.box("lng_back", "white", -78.0, 0.0, 26.0, 96.0, 10.0, 62.0, pitch=32.0)
    gf.box("lng_back_cush", "teal", -82.0, 0.0, 32.0, 98.0, 8.0, 56.0, pitch=32.0)
    gf.cyl("lng_table", "white", 120.0, 0.0, 0.0, 40.0, 20.0)
    bump("loungers")


def umbrella(f, lx, ly, base_z, mk="cream"):
    gf = f.sub(lx, ly, 0.0, z=base_z)
    gf.cyl("umb_pole", "white", 0.0, 0.0, 0.0, 240.0, 3.0)
    for k in range(8):
        ang = 45.0 * k
        gf.box("umb_rib", mk, math.cos(math.radians(ang)) * 85.0,
               math.sin(math.radians(ang)) * 85.0, 240.0, 252.0, 190.0, 24.0, yaw=ang + 90.0, pitch=-8.0)
    gf.cyl("umb_cap", "white", 0.0, 0.0, 250.0, 262.0, 4.0)
    bump("umbrellas")


# ------------------------------------------------------------------ MAUNA WAI, the slide mountain
MT_R0 = 4200.0
MT_H = 5200.0
TIERS = (1300.0, 2600.0, 3900.0, 5200.0)
ST_LX = -5400.0          # stair tower centre, west of the mountain
ST_HW, ST_HD = 1200.0, 1300.0


def mt_r(z):
    """The mountain's radius at height z: a cone from 42 m at the base to 15 m at the summit."""
    t = max(0.0, min(1.0, z / MT_H))
    return MT_R0 - (MT_R0 - 1500.0) * t


def build_mountain(f, rng):
    """The rock mountain: stacked stone courses (a stepped cone) dressed with boulder bands,
    talus at the base and a rocky summit spire."""
    courses = 15
    for i in range(courses):
        z0 = MT_H * i / courses
        z1 = MT_H * (i + 1) / courses
        r = mt_r(z1) + 80.0
        mk = "rock_dark" if i % 4 == 3 else ("rock_light" if i % 4 == 1 else "rock")
        f.cyl("mt_core", mk, 0.0, 0.0, z0 - (60.0 if i else 0.0), z1, r, yaw=(i * 13.0) % 60.0)
    for band in range(18):
        z = 220.0 + band * (MT_H - 400.0) / 17.0
        rf = mt_r(z)
        for _k in range(rng.randint(5, 9)):
            ang = rng.uniform(0.0, 360.0)
            rad = rf + rng.uniform(-120.0, 240.0)
            lx, ly = rad * math.cos(math.radians(ang)), rad * math.sin(math.radians(ang))
            s = rng.uniform(0.55, 1.3)
            mk = rng.choice(("rock", "rock", "rock_light", "rock_dark"))
            f.ell("mt_boulder", mk, lx, ly, z, 300.0 * s, 240.0 * s, 210.0 * s, yaw=rng.uniform(0.0, 180.0))
        for _k in range(3):
            ang = rng.uniform(0.0, 360.0)
            rad = rf + rng.uniform(20.0, 160.0)
            f.box("mt_slab", rng.choice(("rock", "rock_dark")),
                  rad * math.cos(math.radians(ang)), rad * math.sin(math.radians(ang)), z - 120.0, z + 160.0,
                  rng.uniform(260.0, 520.0), 120.0, yaw=ang + 90.0, pitch=rng.uniform(-12.0, 12.0))
    for _k in range(30):
        ang = rng.uniform(0.0, 360.0)
        rad = MT_R0 + rng.uniform(-420.0, 330.0)
        s = rng.uniform(0.7, 1.6)
        f.ell("mt_talus", rng.choice(("rock", "rock_light")),
              rad * math.cos(math.radians(ang)), rad * math.sin(math.radians(ang)),
              rng.uniform(40.0, 280.0), 380.0 * s, 300.0 * s, 240.0 * s, yaw=rng.uniform(0.0, 180.0))
    for _k in range(7):
        ang = rng.uniform(0.0, 360.0)
        rad = rng.uniform(200.0, 900.0)
        f.cyl("mt_summit_rock", rng.choice(("rock", "rock_dark")),
              rad * math.cos(math.radians(ang)), rad * math.sin(math.radians(ang)),
              MT_H - 100.0, MT_H + rng.uniform(120.0, 620.0), rng.uniform(180.0, 380.0),
              yaw=rng.uniform(0.0, 90.0))
    bump("mountain rocks", courses + 18 * 7 + 30 + 7)
    log("mountain: %d courses, boulder bands to %.0f cm, summit %.0f cm" % (courses, MT_H, MT_H))


def build_terraces(f):
    """The four terrace rings: a walkable stone ring with a low parapet at each tier, so the
    stairs really reach a top you can stand on at every launch level."""
    for z in TIERS:
        R = mt_r(z) + 170.0
        nb = max(12, int(2.0 * math.pi * R / 700.0))
        seg = 2.0 * math.pi * R / nb + 40.0
        for k in range(nb):
            ang = 360.0 * k / nb
            x, y = R * math.cos(math.radians(ang)), R * math.sin(math.radians(ang))
            f.box("terrace_slab", "granite", x, y, z, z + 28.0, seg, 380.0, yaw=ang + 90.0)
            f.box("terrace_walk", "deck", x, y, z + 28.0, z + 33.0, seg - 30.0, 300.0, yaw=ang + 90.0)
            f.box("terrace_parapet", "stone_white", (R + 170.0) * math.cos(math.radians(ang)),
                  (R + 170.0) * math.sin(math.radians(ang)), z + 33.0, z + 66.0, seg, 22.0,
                  yaw=ang + 90.0)
        bump("terrace slabs", nb)
    log("terraces: %d rings at %s cm" % (len(TIERS), ", ".join("%.0f" % z for z in TIERS)))


def stair_tower(f, cx, cy, z_top, half_w=1200.0, half_d=1300.0, width=260.0, tag="tw"):
    """A switchback stair tower at (cx, cy): flights along ly alternating between lx -half_w
    and +half_w, a landing at each end of every flight, four corner columns. Returns the
    (x, y, z) of every landing (the last is the top)."""
    n = max(2, int(math.ceil(z_top / 650.0)))
    rise = z_top / n
    for lx in (-half_w, half_w):
        for ly in (-half_d, half_d):
            f.cyl(tag + "_column", "steel", cx + lx, cy + ly, 0.0, z_top + 260.0, 20.0)
    landings = []
    z = 0.0
    for k in range(n):
        side = -half_w if k % 2 == 0 else half_w
        y0, y1 = (-half_d + 380.0, half_d - 380.0) if k % 2 == 0 else (half_d - 380.0, -half_d + 380.0)
        stair_flight(f, cx + side, cy + y0, z, cx + side, cy + y1, z + rise, width=width,
                     tag="%s_f%d" % (tag, k))
        z += rise
        ly = y1 + (380.0 if y1 > 0 else -380.0)
        f.box(tag + "_landing", "steel", cx, cy + ly, z - 26.0, z, 2.0 * half_w + 300.0, 760.0)
        for sx in (-1.0, 1.0):
            rail_line(f, cx + sx * (half_w + 130.0), cy + ly - 350.0, cx + sx * (half_w + 130.0),
                      cy + ly + 350.0, z)
        landings.append((cx, cy + ly, z))
    bump("stair towers")
    return landings


def build_stair_mountain(f):
    """The mountain's stair tower and one bridge per tier from its landing to that terrace."""
    landings = stair_tower(f, ST_LX, 0.0, MT_H, half_w=ST_HW, half_d=ST_HD, tag="mt_stair")
    by_z = {}
    for (x, y, z) in landings:
        by_z[round(z, 1)] = (x, y)
    for z in TIERS:
        hit = None
        for zz, pos in by_z.items():
            if abs(zz - z) < 1.0:
                hit = pos
        if hit is None:
            log("bridge to the %.0f terrace skipped: no landing there" % z)
            continue
        (x, y) = hit
        R = mt_r(z) + 170.0
        xt = -math.sqrt(max(0.0, R * R - y * y))
        if xt <= x + 100.0:
            log("bridge to the %.0f terrace skipped: landing already at the rock" % z)
            continue
        xe = x + 1350.0
        f.box("mt_bridge", "steel", (xe + xt) / 2.0, y, z - 24.0, z + 2.0, xt - xe, 320.0)
        for side in (-1.0, 1.0):
            rail_line(f, xe, y + side * 150.0, xt, y + side * 150.0, z + 2.0)
        bump("mountain bridges")
    log("stair tower: %d landings to the summit at %.0f cm, bridges to every terrace" % (len(landings), MT_H))


# ------------------------------------------------------------------ splash pools
RING_R = 4950.0
RING_POOLS = (("ring_a", 45.0), ("ring_b", 90.0), ("ring_c", 135.0),
              ("ring_d", 225.0), ("ring_e", 270.0), ("ring_f", 315.0))


def make_pools():
    """Every splash pool in local coordinates: ring pools round the mountain plus the racer,
    capsule, funnel and coaster pools."""
    pools = {}
    for key, ang in RING_POOLS:
        pools[key] = {"cx": RING_R * math.cos(math.radians(ang)), "cy": RING_R * math.sin(math.radians(ang)),
                      "yaw": ang + 90.0, "sx": 1500.0, "sy": 850.0, "kind": "ring"}
    pools["racer"] = {"cx": -11800.0, "cy": 0.0, "yaw": 0.0, "sx": 2400.0, "sy": 4200.0, "kind": "racer"}
    pools["capsule"] = {"cx": 6700.0, "cy": 4100.0, "yaw": 0.0, "sx": 1700.0, "sy": 1100.0, "kind": "capsule"}
    pools["funnel"] = {"cx": 5400.0, "cy": -4300.0, "yaw": 0.0, "sx": 2600.0, "sy": 2600.0, "kind": "funnel"}
    pools["coaster"] = {"cx": 11700.0, "cy": -4400.0, "yaw": 0.0, "sx": 2200.0, "sy": 1200.0, "kind": "coaster"}
    return pools


def build_pool(f, key, pool):
    """One splash pool: basin floor, four walls, water sheet, coping, entry steps, buoys and the
    hidden WurkSwim volume from the water surface down to the floor."""
    pf = f.sub(pool["cx"], pool["cy"], pool["yaw"])
    sx, sy = pool["sx"], pool["sy"]
    th = 40.0
    pf.box("pool_floor", "concrete", 0.0, 0.0, -24.0, 2.0, sx - 2.0 * th, sy - 2.0 * th)
    pf.box("pool_wall_n", "stone", 0.0, sy / 2.0 - th / 2.0, -24.0, POOL_WALL_H, sx, th)
    pf.box("pool_wall_s", "stone", 0.0, -sy / 2.0 + th / 2.0, -24.0, POOL_WALL_H, sx, th)
    pf.box("pool_wall_e", "stone", sx / 2.0 - th / 2.0, 0.0, -24.0, POOL_WALL_H, th, sy)
    pf.box("pool_wall_w", "stone", -sx / 2.0 + th / 2.0, 0.0, -24.0, POOL_WALL_H, th, sy)
    pf.box("pool_water", "water", 0.0, 0.0, 1.0, POOL_WATER_UP, sx - 2.0 * th - 6.0, sy - 2.0 * th - 6.0)
    cw = th + 26.0
    zc0 = POOL_WALL_H - 6.0
    pf.box("pool_coping_n", "stone_white", 0.0, sy / 2.0 - th / 2.0, zc0, POOL_WALL_H + 12.0, sx + 26.0, cw)
    pf.box("pool_coping_s", "stone_white", 0.0, -sy / 2.0 + th / 2.0, zc0, POOL_WALL_H + 12.0, sx + 26.0, cw)
    pf.box("pool_coping_e", "stone_white", sx / 2.0 - th / 2.0, 0.0, zc0, POOL_WALL_H + 12.0, cw, sy + 26.0)
    pf.box("pool_coping_w", "stone_white", -sx / 2.0 + th / 2.0, 0.0, zc0, POOL_WALL_H + 12.0, cw, sy + 26.0)
    for i in range(3):
        pf.box("pool_step", "deck", -sx / 2.0 + th + 40.0 + i * 44.0, 0.0, 1.0,
               POOL_WATER_UP - 36.0 * i, 44.0, min(300.0, sy - 2.0 * th - 60.0))
    for k in range(5):
        t = (k + 0.5) / 5.0
        pf.ell("pool_buoy", "coral" if k % 2 else "white",
               -sx / 2.0 + th + 90.0 + t * (sx - 2.0 * th - 180.0),
               (sy / 2.0 - th - 70.0) * (1.0 if k % 2 else -1.0),
               POOL_WATER_UP + 6.0, 20.0, 20.0, 24.0)
    bump("splash pools")
    wx, wy = pf.world(0.0, 0.0)
    swim_volume("swim_" + key, wx, wy, pf.oz + 2.0, pf.oz + POOL_WATER_UP,
                sx - 2.0 * th - 40.0, sy - 2.0 * th - 40.0, yaw=pool["yaw"], kind="pool")
    log("splash pool %s: %.0f x %.0f cm, water %.0f deep, WurkSwim volume" % (key, sx, sy, POOL_DEPTH))


def in_pool(f, lx, ly, pools, margin=130.0):
    """True when local (lx, ly) is inside (or within margin of) a splash pool."""
    for pool in pools.values():
        r = math.radians(pool["yaw"])
        dx, dy = lx - pool["cx"], ly - pool["cy"]
        px = math.cos(r) * dx + math.sin(r) * dy
        py = -math.sin(r) * dx + math.cos(r) * dy
        if abs(px) < pool["sx"] / 2.0 + margin and abs(py) < pool["sy"] / 2.0 + margin:
            return True
    return False


# ------------------------------------------------------------------ the ride contract
def wrap_deg(a):
    return (a + 180.0) % 360.0 - 180.0


def smooth(t):
    return t * t * (3.0 - 2.0 * t)


def resample_pts(pts, step):
    """Points every `step` along a polyline, keeping the exact last point."""
    if len(pts) < 2:
        return list(pts)
    out = [pts[0]]
    acc = 0.0
    for a, c in zip(pts, pts[1:]):
        d = math.dist(a, c)
        if d < 1e-6:
            continue
        t = 0.0
        while acc + (d - t) >= step:
            t += step - acc
            fr = t / d
            out.append((a[0] + (c[0] - a[0]) * fr, a[1] + (c[1] - a[1]) * fr, a[2] + (c[2] - a[2]) * fr))
            acc = 0.0
        acc += d - t
    if math.dist(out[-1], pts[-1]) > 30.0:
        out.append(pts[-1])
    else:
        out[-1] = pts[-1]
    return out


def add_ride_points(f, ride_id, pts, seg_tags=None, presampled=False):
    """The WurkRidePoint chain for one ride: a bare actor every ~3.8 m along the channel
    centreline, tagged WurkRidePoint, i:<n>, ride:<id>, with the point's roll as bank and
    pitch as grade. seg_tags: [(i0, i1, tag)] for lift / launch:<km/h> / brake."""
    rp = list(pts) if presampled else resample_pts(pts, POINT_STEP)
    n = 0
    for i, p in enumerate(rp):
        a = rp[max(i - 1, 0)]
        c = rp[min(i + 1, len(rp) - 1)]
        tx, ty, tz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        if abs(tx) + abs(ty) < 1e-6:
            yaw = 0.0
        else:
            yaw = math.degrees(math.atan2(ty, tx))
        pitch = math.degrees(math.atan2(tz, math.hypot(tx, ty)))
        h0 = math.atan2(p[1] - a[1], p[0] - a[0]) if i > 0 else math.atan2(ty, tx)
        h1 = math.atan2(c[1] - p[1], c[0] - p[0]) if i < len(rp) - 1 else h0
        dh = math.degrees(wrap_rad(h1 - h0))
        bank = max(-26.0, min(26.0, dh * 12.0))
        tags = ["WurkRidePoint", "i:%d" % i, "ride:" + ride_id]
        if seg_tags:
            for (i0, i1, tg) in seg_tags:
                if i0 <= i < i1:
                    tags.append(tg)
        wx, wy = f.world(p[0], p[1])
        f.b.point("trk_%s_%04d" % (ride_id, i), wx, wy, f.oz + p[2], f.yaw + yaw, pitch, bank, tags)
        n += 1
    return n


def wrap_rad(a):
    return (a + math.pi) % (2.0 * math.pi) - math.pi


def ride_station(f, ride_id, lx, ly, z, name):
    """The WurkRideStation kiosk: a lit boarding podium built as ONE tagged actor
    (WurkRideStation, type:track, slide, ride:<id>) - the box you press E at to board or leave."""
    tb = Batch()
    t = Frame(tb, 0.0, 0.0, 0.0, 0.0)
    t.box("station_base", "stone", 0.0, 0.0, 0.0, 14.0, 330.0, 190.0)
    t.box("station_podium", "steel", 0.0, 0.0, 14.0, 108.0, 290.0, 160.0)
    t.box("station_top", "white", 0.0, 0.0, 108.0, 116.0, 310.0, 180.0)
    t.box("station_led", "bulb", 0.0, -78.0, 96.0, 104.0, 250.0, 6.0)
    for sx in (-128.0, 128.0):
        t.box("station_post", "black", sx, 44.0, 116.0, 288.0, 8.0, 8.0)
    t.box("station_sign", "black", 0.0, 44.0, 214.0, 282.0, 280.0, 8.0)
    t.box("station_sign_led", "bulb", 0.0, 39.0, 220.0, 228.0, 258.0, 4.0)
    wx, wy = f.world(lx, ly)
    f.b.special("station_" + ride_id, tb.q,
                ["WurkRideStation", "type:track", "slide", "ride:" + ride_id], wx, wy, f.oz + z, f.yaw)
    f.text("station_name_" + ride_id, name, lx, ly - 100.0, z + 250.0, 22.0, (255, 236, 205))


def ride_car(f, ride_id, lx, ly, z, mk, kind="tube"):
    """The ride's car (raft, tube or mat) tagged WurkRideCar, car:1, seat:<cm>, ride:<id>."""
    tb = Batch()
    t = Frame(tb, 0.0, 0.0, 0.0, 0.0)
    if kind == "mat":
        t.box("car_mat", mk, 0.0, 0.0, 0.0, 7.0, 100.0, 210.0)
        t.box("car_mat_rail", "white", 0.0, 0.0, 7.0, 11.0, 84.0, 190.0)
        seat = 30
    elif kind == "raft":
        t.cyl("car_raft", mk, 0.0, 0.0, 0.0, 30.0, 118.0, ry=88.0)
        t.cyl("car_raft_in", "navy", 0.0, 0.0, 22.0, 12.0, 100.0, ry=72.0)
        for k in range(4):
            ang = 90.0 * k
            t.ell("car_seat", "navy", 42.0 * math.cos(math.radians(ang)),
                  42.0 * math.sin(math.radians(ang)), 26.0, 20.0, 16.0, 10.0)
        seat = 28
    else:
        t.cyl("car_tube", mk, 0.0, 0.0, 0.0, 26.0, 88.0)
        t.cyl("car_tube_in", "navy", 0.0, 0.0, 17.0, 12.0, 70.0)
        seat = 26
    wx, wy = f.world(lx, ly)
    f.b.special("car_" + ride_id, tb.q,
                ["WurkRideCar", "car:1", "seat:%d" % seat, "ride:" + ride_id], wx, wy, f.oz + z, f.yaw)


# ------------------------------------------------------------------ flume geometry
def flume_open(f, pts, mk, width=FLUME_W, wall_h=FLUME_WALL_H, water=True):
    """An open flume channel along local pts (the floor top centreline): floor slabs, two walls
    and a water strip, each segment turned and pitched to follow the path."""
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        hl = math.hypot(dx, dy)
        ln = math.hypot(hl, dz)
        if ln < 1.0:
            continue
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        mx, my, mz = (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0
        wx, wy = f.world(mx, my)
        f.b.box("flume_floor", mk, wx, wy, f.oz + mz - 7.0, 14.0, width, ln, f.yaw + yaw, pitch)
        if water:
            f.b.box("flume_water", "water", wx, wy, f.oz + mz + 0.5, 3.0, width - 40.0, ln - 4.0,
                    f.yaw + yaw, pitch)
        px, py = -math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
        for side in (-1.0, 1.0):
            bx, by = f.world(mx + px * side * (width / 2.0 + 5.0), my + py * side * (width / 2.0 + 5.0))
            f.b.box("flume_wall", mk, bx, by, f.oz + mz + wall_h / 2.0 - 2.0, wall_h, 12.0, ln,
                    f.yaw + yaw, pitch)
        bump("flume segments")


def flume_tube(f, pts, mk, ring_every=5):
    """An enclosed tube slide along local pts: overlapping tube segments with ring joints."""
    for k, (a, c) in enumerate(zip(pts, pts[1:])):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1.0:
            continue
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        mx, my, mz = (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0
        wx, wy = f.world(mx, my)
        f.b.cyl("tube_body", mk, wx, wy, f.oz + mz, ln + 24.0, TUBE_R, f.yaw + yaw, pitch)
        if k % ring_every == 0:
            f.b.cyl("tube_ring", "steel", wx, wy, f.oz + mz, 24.0, TUBE_R + 8.0, f.yaw + yaw, pitch)
        bump("tube segments")


def slide_supports(f, pts, pools, ride_id):
    """Posts to the plot deck on the low run, rock anchors on the mountain flank."""
    for i in range(8, len(pts) - 2, 7):
        p = pts[i]
        if in_pool(f, p[0], p[1], pools):
            continue
        r = math.hypot(p[0], p[1])
        if p[2] > 1400.0 and r < mt_r(p[2]) + 1600.0:
            rr = mt_r(p[2]) + 60.0
            if r > rr + 120.0:
                ux, uy = p[0] / r, p[1] / r
                ax, ay = ux * rr, uy * rr
                f.box("slide_anchor", "steel", (p[0] + ax) / 2.0, (p[1] + ay) / 2.0,
                      p[2] - 40.0, p[2] - 18.0, r - rr, 22.0,
                      yaw=math.degrees(math.atan2(p[1] - ay, p[0] - ax)))
                bump("slide anchors")
            continue
        top = p[2] - 16.0
        if top < 40.0:
            continue
        px, py = -p[1] / (r or 1.0), p[0] / (r or 1.0)
        for side in (-1.0, 1.0):
            f.cyl("slide_post", "steel", p[0] + px * side * 64.0, p[1] + py * side * 64.0,
                  0.0, top, 8.0)
        f.box("slide_saddle", "black_metal", p[0], p[1], top - 10.0, top, 150.0, 14.0)
        bump("slide supports")


def helix_path(top, exitp, turns, r_min=None, bulge=0.0):
    """A descending spiral round the mountain from top to exit (local pts): the radius eases
    from the launch out to the pool (with an optional mid-path bulge so slides weave past each
    other) while the angle sweeps (shortest way + whole extra turns, so it ends exactly at the
    pool), and z eases so the launch and the run-out are flat. r_min(z) keeps it off the rock."""
    a0 = math.atan2(top[1], top[0])
    r0 = math.hypot(top[0], top[1])
    a1 = math.atan2(exitp[1], exitp[0])
    r1 = math.hypot(exitp[0], exitp[1])
    sweep = wrap_deg(math.degrees(a1 - a0)) + 360.0 * int(turns)
    n = max(16, int(abs(sweep) / 9.0))
    pts = []
    z0, z1 = top[2], exitp[2]
    for i in range(n + 1):
        t = i / float(n)
        ang = math.radians(math.degrees(a0) + sweep * t)
        z = z0 - (z0 - z1) * smooth(t)
        r = r0 + (r1 - r0) * t + bulge * math.sin(math.pi * t)
        if r_min is not None:
            r = max(r, r_min(z))
        pts.append((r * math.cos(ang), r * math.sin(ang), z))
    pts[0] = top
    pts[-1] = exitp
    return pts


def catmull_chain(ctrl, step=200.0, closed=False):
    """A smooth curve through ctrl (Catmull-Rom), resampled every step."""
    pts = list(ctrl)
    if closed:
        ext = [pts[-1]] + pts + [pts[0], pts[1]]
    else:
        ext = [pts[0]] + pts + [pts[-1]]
    out = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        for j in range(12):
            t = j / 12.0
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t
                                   + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2
                                   + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3)
                             for k in range(3)))
    out.append(pts[0] if closed else pts[-1])
    if closed:
        out = resample_pts(out + [out[0]], step)[:-1]
    else:
        out = resample_pts(out, step)
    return out


# ------------------------------------------------------------------ slides
# id, name, kind (open/tube/raft/wall/speed), material key, terrace top z, launch angle,
# splash pool, whole extra turns (always away from the stair sector where it matters), tangential
# exit offset, channel width, mid-path radial bulge (so crossing slides weave past each other)
SLIDES = [
    ("riptide", "RIPTIDE RUSH", "open", "teal", 5200.0, 280.0, "ring_e", 1, -240.0, FLUME_W, 450.0),
    ("kraken", "KRAKEN KRASH", "raft", "navy", 5200.0, 240.0, "ring_d", 1, -220.0, 230.0, -500.0),
    ("cobra", "COBRA CURL", "open", "coral", 3900.0, 250.0, "ring_d", -1, 240.0, FLUME_W, 400.0),
    ("aqua", "AQUA LOOP", "tube", "navy", 3900.0, 120.0, "ring_c", -1, -200.0, 0.0, -420.0),
    ("tiki", "TIKI TWIST", "raft", "coral", 3900.0, 130.0, "ring_c", -1, 230.0, 230.0, 480.0),
    ("sunburn", "SUNBURN", "open", "lime", 2600.0, 50.0, "ring_a", -1, -220.0, FLUME_W, -450.0),
    ("palm", "PALM PLUNGE", "tube", "teal", 2600.0, 100.0, "ring_b", -1, -200.0, 0.0, 420.0),
    ("wavewarp", "WAVE WARP", "raft", "teal", 2600.0, 260.0, "ring_e", 1, 230.0, 230.0, -480.0),
    ("vertigo", "VERTIGO", "speed", "lime", 2600.0, 330.0, "ring_f", 1, 0.0, 120.0, 380.0),
    ("cannonball", "CANNONBALL", "open", "coral", 1300.0, 80.0, "ring_b", -1, 220.0, FLUME_W, -400.0),
    ("kahuna", "BIG KAHUNA", "wall", "cream", 1300.0, 40.0, "ring_a", -1, 230.0, 380.0, 450.0),
]


def build_slide(f, spec, pools):
    """One mountain slide: launch platform and station, flume, supports, splash dressing and
    the full ride contract (station, point chain, car)."""
    (sid, name, kind, mk, top_z, top_ang, pool_key, turns, off, width, bulge) = spec
    ride_id = P + sid
    r_t = mt_r(top_z) + 450.0
    top = (r_t * math.cos(math.radians(top_ang)), r_t * math.sin(math.radians(top_ang)), top_z + 130.0)
    pool = pools[pool_key]
    d = math.hypot(pool["cx"], pool["cy"])
    ux, uy = pool["cx"] / d, pool["cy"] / d
    tx, ty = -uy, ux
    exitp = (pool["cx"] - ux * 260.0 + tx * off, pool["cy"] - uy * 260.0 + ty * off,
             POOL_WATER_UP + (70.0 if kind == "tube" else 25.0))
    path = helix_path(top, exitp, turns, r_min=lambda z: mt_r(z) + 420.0, bulge=bulge)
    gpts = resample_pts(path, 300.0)
    lb = Batch()
    lf = Frame(lb, f.ox, f.oy, f.oz, f.yaw)
    if kind == "tube":
        flume_tube(lf, gpts, mk)
    else:
        flume_open(lf, gpts, mk, width=width, wall_h=64.0 if kind == "wall" else FLUME_WALL_H)
    slide_supports(lf, gpts, pools, ride_id)
    # launch platform on the terrace, butted to the terrace ring (no coplanar top)
    R = mt_r(top_z)
    plat_r = R + 680.0
    px, py = plat_r * math.cos(math.radians(top_ang)), plat_r * math.sin(math.radians(top_ang))
    lf.box("launch_deck", "steel", px, py, top_z + 28.0, top_z + 33.0, 640.0, 620.0,
           yaw=top_ang)
    for k in range(4):
        ang = top_ang - 40.0 + k * 26.0
        x0 = (R + 400.0) * math.cos(math.radians(ang)) - px
        y0 = (R + 400.0) * math.sin(math.radians(ang)) - py
        lf.cyl("launch_post", "steel", px + x0, py + y0, 0.0, top_z + 28.0, 9.0)
    rail_line(lf, px - 280.0, py + 300.0, px + 280.0, py + 300.0, top_z + 33.0)
    rail_line(lf, px - 280.0, py - 300.0, px + 280.0, py - 300.0, top_z + 33.0)
    lf.text("slide_name_" + sid, name, px, py - 330.0, top_z + 160.0, 26.0, (255, 236, 205),
            yaw=top_ang + 90.0)
    lb.flush(tags=["ride:" + ride_id], label_prefix=sid + "_")
    st_ang = top_ang + 6.5
    st_r = R + 650.0
    ride_station(f, ride_id, st_r * math.cos(math.radians(st_ang)),
                 st_r * math.sin(math.radians(st_ang)), top_z + 33.0, name)
    ride_car(f, ride_id, top[0], top[1], top[2], mk, "raft" if kind == "raft" else "tube")
    lift = [(p[0], p[1], p[2] + 15.0) for p in path] if kind != "tube" else list(path)
    npts = add_ride_points(f, ride_id, lift)
    wx_e, wy_e = f.world(exitp[0], exitp[1])
    f.b.ell("splash_foam", "foam", wx_e, wy_e, f.oz + POOL_WATER_UP + 2.5, 150.0, 120.0, 2.5)
    for k, ang in enumerate((200.0, 250.0, 290.0, 340.0)):
        f.b.ell("splash_buoy", "coral" if k % 2 else "white",
                wx_e + 190.0 * math.cos(math.radians(ang)), wy_e + 190.0 * math.sin(math.radians(ang)),
                f.oz + POOL_WATER_UP + 8.0, 20.0, 20.0, 24.0)
    bump("slides")
    log("slide %s '%s': top (%.0f,%.0f) at %.0f, exit (%.0f,%.0f), %d ride points, %s"
        % (ride_id, name, top[0], top[1], top[2], wx_e, wy_e, npts, kind))


def spiral_stair(f, cx, cy, z_top, r=250.0, tag="spiral"):
    """A helical stair round a centre column, treads every 17 cm of rise."""
    n = max(12, int(z_top / 17.0))
    rise = z_top / n
    dth = 360.0 * z_top / 900.0 / n
    for i in range(n):
        th = math.radians(i * dth)
        f.box(tag + "_tread", "deck", cx + r * math.cos(th), cy + r * math.sin(th),
              (i + 1) * rise - 12.0, (i + 1) * rise, 140.0, 30.0, yaw=math.degrees(th))
        if i % 6 == 0:
            f.cyl(tag + "_post", "steel", cx + (r + 60.0) * math.cos(th),
                  cy + (r + 60.0) * math.sin(th), (i + 1) * rise, (i + 1) * rise + 100.0, 3.5)
    bump("spiral stairs")


def build_racer(f, pools):
    """SIX SHOOTER, the 6-lane mat racer: start deck on a columned tower, six dipping lanes
    into the long landing pool, a stair up the side. One ride, path down the middle lane."""
    ride_id = P + "racer"
    deck_z = 2000.0
    lane_w, gap, lanes = 320.0, 130.0, 6
    total = lanes * lane_w + (lanes - 1) * gap
    ys = [-total / 2.0 + lane_w / 2.0 + k * (lane_w + gap) for k in range(lanes)]
    f.box("racer_deck", "steel", -7400.0, 0.0, deck_z - 26.0, deck_z, 1400.0, total + 700.0)
    for sx in (-8100.0, -6700.0):
        for sy in (-total / 2.0 - 250.0, 0.0, total / 2.0 + 250.0):
            f.cyl("racer_column", "steel", sx, sy, 0.0, deck_z - 26.0, 16.0)
    for side in (-1.0, 1.0):
        rail_line(f, -8100.0, side * (total / 2.0 + 300.0), -6700.0, side * (total / 2.0 + 300.0),
                  deck_z)
    lane_mats = ("teal", "coral", "lime", "navy", "teal", "coral")
    lane_paths = []
    for k, y in enumerate(ys):
        pts = []
        n = 40
        for i in range(n + 1):
            t = i / float(n)
            x = -8100.0 + (-11200.0 + 8100.0) * t
            z = deck_z - (deck_z - 180.0) * smooth(t) - 90.0 * math.sin(math.pi * t) ** 2
            pts.append((x, y, z))
        lane_paths.append(pts)
        flume_open(f, resample_pts(pts, 300.0), lane_mats[k], width=lane_w - 22.0, wall_h=26.0)
        slide_supports(f, resample_pts(pts, 300.0), pools, ride_id)
        f.box("racer_gate", "black_metal", -8220.0, y, deck_z, deck_z + 120.0, 22.0, lane_w - 30.0)
        f.box("racer_gate_led", "bulb", -8220.0, y, deck_z + 108.0, deck_z + 116.0, 26.0, lane_w - 44.0)
        f.b.light("racer_light", f.world(-8200.0, y)[0], f.world(-8200.0, y)[1], f.oz + deck_z + 140.0,
                  40.0, 500.0, (170, 230, 255))
    ride_station(f, ride_id, -7300.0, 0.0, deck_z, "SIX SHOOTER")
    ride_car(f, ride_id, -7600.0, ys[2], deck_z, "lime", "mat")
    add_ride_points(f, ride_id, [(p[0], p[1], p[2] + 10.0) for p in lane_paths[2]],
                    seg_tags=[(0, 3, "lift")])
    stair_flight(f, -9100.0, 1600.0, 0.0, -6700.0, 1600.0, deck_z, tag="racer_stair")
    log("racer: 6 lanes %.0f cm long, start deck at %.0f, ride %s" % (-8100.0 - -11200.0, deck_z, ride_id))


def build_capsule(f, pools):
    """THE DROP, the free-fall capsule: glass-fronted chamber on a tower, vertical drop tube,
    long run-out into its splash pool. Full ride contract."""
    ride_id = P + "capsule"
    cx, cy = 6500.0, 2600.0
    tower_h = 2600.0
    f.cyl("cap_column", "steel", cx, cy, 0.0, tower_h + 200.0, 180.0)
    spiral_stair(f, cx, cy, tower_h, r=560.0, tag="cap_stair")
    f.box("cap_deck", "steel", cx, cy, tower_h - 24.0, tower_h, 960.0, 960.0)
    for side in (-1.0, 1.0):
        rail_line(f, cx - 450.0, cy + side * 450.0, cx + 450.0, cy + side * 450.0, tower_h)
    cap_x, cap_y = cx - 520.0, cy
    f.cyl("cap_chamber", "glass", cap_x, cap_y, tower_h - 190.0, tower_h + 60.0, 95.0)
    f.cyl("cap_floor", "steel", cap_x, cap_y, tower_h - 210.0, tower_h - 190.0, 105.0)
    f.cyl("cap_rim", "steel", cap_x, cap_y, tower_h + 60.0, tower_h + 78.0, 105.0)
    ctrl = [(cap_x, cap_y, tower_h - 200.0), (cap_x, cap_y, 1500.0), (cap_x, cap_y, 800.0),
            (cap_x + 60.0, cap_y + 420.0, 380.0), (6500.0, 3400.0, 240.0), (6700.0, 3880.0, 182.0)]
    path = catmull_chain(ctrl, 200.0)
    flume_tube(f, resample_pts(path, 300.0), "coral")
    slide_supports(f, resample_pts(path, 300.0), pools, ride_id)
    ride_station(f, ride_id, cap_x + 190.0, cap_y, tower_h, "THE DROP")
    ride_car(f, ride_id, cap_x, cap_y, tower_h - 200.0, "coral", "tube")
    add_ride_points(f, ride_id, path)
    log("capsule: tower %.0f cm, drop chamber at %s, ride %s" % (tower_h, ride_id, ride_id))


def build_funnel(f, pools):
    """MAELSTROM, the funnel bowl: a tower, an approach flume, a great tilted bowl with the
    rider spiralling inside it, and the exit chute into the funnel pool. Full ride contract."""
    ride_id = P + "funnel"
    tx, ty = 6500.0, -2600.0
    tower_h = 2900.0
    f.cyl("fun_column", "steel", tx, ty, 0.0, tower_h + 200.0, 180.0)
    spiral_stair(f, tx, ty, tower_h, r=560.0, tag="fun_stair")
    f.box("fun_deck", "steel", tx, ty, tower_h - 24.0, tower_h, 960.0, 960.0)
    bx, by = 5600.0, -3900.0
    rim_z, bot_z = 1500.0, 420.0
    approach = catmull_chain([(tx - 300.0, ty, tower_h - 60.0), (tx - 900.0, ty - 250.0, 2400.0),
                              (bx + 900.0, by + 420.0, rim_z + 60.0), (bx + 880.0, by, rim_z + 20.0)], 200.0)
    flume_open(f, resample_pts(approach, 300.0), "teal", width=170.0, wall_h=60.0)
    slide_supports(f, resample_pts(approach, 300.0), pools, ride_id)
    # the bowl: tilted wall panels all round, a rim lip, a funnel floor
    nseg = 22
    for k in range(8):
        ang = 360.0 * k / 8.0
        f.cyl("bowl_leg", "steel", bx + 720.0 * math.cos(math.radians(ang)),
              by + 720.0 * math.sin(math.radians(ang)), 0.0, bot_z - 78.0, 14.0)
    for k in range(nseg):
        ang = 360.0 * k / nseg
        rr = 760.0
        f.box("bowl_wall", "cream", bx + rr * math.cos(math.radians(ang)),
              by + rr * math.sin(math.radians(ang)), bot_z, rim_z + 40.0, 300.0, 40.0,
              yaw=ang + 90.0, pitch=-14.0)
        f.box("bowl_wall_out", "navy", bx + (rr + 22.0) * math.cos(math.radians(ang)),
              by + (rr + 22.0) * math.sin(math.radians(ang)), bot_z - 60.0, rim_z + 30.0, 320.0, 30.0,
              yaw=ang + 90.0, pitch=-14.0)
    f.cyl("bowl_floor", "cream", bx, by, bot_z - 90.0, bot_z, 420.0)
    f.cyl("bowl_exit", "navy", bx, by, bot_z - 240.0, bot_z - 90.0, 190.0)
    # the swirl water inside the bowl
    for k in range(5):
        f.cyl("bowl_water", "water", bx, by, bot_z + 20.0 + k * 210.0, bot_z + 40.0 + k * 210.0,
              760.0 - k * 90.0)
    ctrl = []
    na = 60
    for i in range(na + 1):
        t = i / float(na)
        ang = math.radians(35.0 + 540.0 * t)
        rr = 820.0 - 560.0 * t
        z = rim_z - 20.0 - (rim_z - 20.0 - (bot_z + 40.0)) * smooth(t)
        ctrl.append((bx + rr * math.cos(ang), by + rr * math.sin(ang), z))
    ctrl.append((bx, by - 60.0, bot_z - 120.0))
    ctrl.append((5400.0, -4050.0, 182.0))
    path = catmull_chain(ctrl, 200.0)
    add_ride_points(f, ride_id, path)
    ride_station(f, ride_id, tx - 250.0, ty, tower_h, "MAELSTROM")
    ride_car(f, ride_id, tx - 300.0, ty, tower_h - 60.0, "teal", "raft")
    log("funnel: tower %.0f, bowl rim %.0f, ride %s" % (tower_h, rim_z, ride_id))


COAST_CTRL = [(10200.0, -3300.0, 800.0), (11500.0, -4300.0, 320.0), (14000.0, -4200.0, 500.0),
              (15800.0, -2200.0, 1200.0), (15800.0, 2200.0, 1500.0), (14000.0, 4200.0, 1200.0),
              (10800.0, 4300.0, 700.0), (9600.0, 2400.0, 500.0), (9600.0, -2400.0, 600.0)]


def build_coaster(f, pools):
    """JET STREAM, the water coaster: a closed circuit of open flume on the east lawn that
    climbs uphill on water jets. Full ride contract with launch tags on every jet climb."""
    ride_id = P + "coaster"
    path = catmull_chain(COAST_CTRL, 260.0, closed=True)
    flume_open(f, path, "navy", width=180.0, wall_h=62.0)
    slide_supports(f, path, pools, ride_id)
    rp = resample_pts(path + [path[0]], POINT_STEP)[:-1]
    climbs = []
    for i in range(len(rp)):
        a, c = rp[i], rp[(i + 1) % len(rp)]
        if c[2] - a[2] > 3.0:
            climbs.append(i)
    runs = []
    for i in climbs:
        if runs and i == runs[-1][1] + 1:
            runs[-1][1] = i
        else:
            runs.append([i, i])
    seg_tags = [(r0, r1 + 2, "launch:24") for (r0, r1) in runs if r1 - r0 >= 2]
    seg_tags.append((len(rp) - 10, len(rp), "brake"))
    add_ride_points(f, ride_id, [(p[0], p[1], p[2] + 12.0) for p in rp], seg_tags=seg_tags,
                    presampled=True)
    sx, sy, sz = COAST_CTRL[0]
    f.box("coast_station_deck", "steel", sx, sy, sz - 40.0, sz - 20.0, 900.0, 700.0)
    for dx in (-380.0, 380.0):
        for dy in (-300.0, 300.0):
            f.cyl("coast_station_post", "steel", sx + dx, sy + dy, 0.0, sz - 30.0, 12.0)
    ride_station(f, ride_id, sx, sy + 350.0, sz - 20.0, "JET STREAM")
    ride_car(f, ride_id, sx, sy, sz + 10.0, "navy", "raft")
    stair_flight(f, sx - 1650.0, sy, 0.0, sx - 450.0, sy, sz - 20.0, width=220.0, tag="coast_stair")
    for (r0, r1) in runs:
        if r1 - r0 < 2:
            continue
        i = (r0 + r1) // 2
        px, py, pz = rp[i]
        f.cyl("jet_nozzle", "brass", px, py, pz - 70.0, pz - 10.0, 16.0)
        f.ell("jet_spray", "foam", px, py, pz + 30.0, 60.0, 60.0, 30.0)
    log("coaster: %.0f cm circuit, %d jet climbs tagged launch:24, ride %s"
        % (sum(math.dist(path[i], path[(i + 1) % len(path)]) for i in range(len(path))),
           len(runs), ride_id))


# ------------------------------------------------------------------ plaza and dressing
def lifeguard(f, lx, ly, face_yaw, base_z=0.0):
    """A tall lifeguard chair facing face_yaw: splayed white legs, a high seat with a navy
    cushion, a back rest, a small canopy roof and a red rescue board on the side."""
    gf = f.sub(lx, ly, face_yaw, z=base_z)
    for sx, sy in ((-1.0, -1.0), (1.0, -1.0), (-1.0, 1.0), (1.0, 1.0)):
        gf.box("guard_leg", "white", sx * 62.0, sy * 48.0, 0.0, 258.0, 11.0, 11.0)
    gf.box("guard_floor", "white", 0.0, 0.0, 258.0, 270.0, 270.0, 210.0)
    gf.box("guard_back", "white", -100.0, 0.0, 270.0, 412.0, 11.0, 160.0)
    gf.box("guard_seat", "navy", -58.0, 0.0, 296.0, 312.0, 58.0, 118.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            gf.box("guard_roof_post", "white", sx * 108.0, sy * 72.0, 270.0, 414.0, 8.0, 8.0)
    gf.box("guard_roof", "cream", 0.0, 0.0, 414.0, 426.0, 256.0, 204.0)
    gf.box("guard_board", "coral", 58.0, -38.0, 120.0, 240.0, 7.0, 44.0)
    bump("lifeguard chairs")


def build_entry(f):
    """The entry plaza at the west end: gate arch with the park name, ticket booths, lockers,
    a food kiosk with stools, cabanas, loungers and umbrellas, palms and lanterns."""
    gx = -15600.0
    for side in (-1.0, 1.0):
        f.box("gate_pylon", "stone_white", gx, side * 1100.0, 0.0, 560.0, 260.0, 260.0)
        f.box("gate_cap", "cream", gx, side * 1100.0, 560.0, 588.0, 300.0, 300.0)
        f.cyl("gate_led", "bulb", gx - 142.0, side * 1100.0, 120.0, 548.0, 3.0)
    f.box("gate_beam", "timber_dark", gx, 0.0, 520.0, 610.0, 120.0, 2500.0)
    f.text("park_name", "MAUNA WAI", gx + 72.0, 0.0, 568.0, 44.0, (255, 236, 205), yaw=180.0)
    f.text("park_sub", "WATER PARK", gx + 72.0, 0.0, 505.0, 24.0, (255, 236, 205), yaw=180.0)
    for side in (-1.0, 1.0):
        f.box("ticket_base", "stone", -15000.0, side * 1600.0, 0.0, 120.0, 300.0, 260.0)
        f.box("ticket_glass", "glass", -15000.0, side * 1600.0, 120.0, 262.0, 260.0, 220.0)
        f.box("ticket_roof", "cream", -15000.0, side * 1600.0, 262.0, 286.0, 340.0, 300.0)
    f.box("locker_bldg", "stone", -14000.0, 3600.0, 0.0, 340.0, 1300.0, 700.0)
    f.box("locker_roof", "cream", -14000.0, 3600.0, 340.0, 372.0, 1400.0, 800.0)
    for k in range(8):
        f.box("locker_door", "teal", -14500.0 + k * 140.0, 3238.0, 30.0, 300.0, 112.0, 10.0)
    f.box("kiosk_body", "timber_dark", -14000.0, -3600.0, 0.0, 300.0, 1200.0, 600.0)
    f.box("kiosk_counter", "granite", -14000.0, -3260.0, 300.0, 330.0, 1200.0, 160.0)
    f.box("kiosk_roof", "cream", -14000.0, -3600.0, 330.0, 360.0, 1360.0, 760.0)
    f.text("kiosk_sign", "SHAVE ICE", -14000.0, -3210.0, 250.0, 22.0, (255, 236, 205), yaw=270.0)
    for k in range(4):
        f.cyl("kiosk_stool", "coral", -14250.0 + k * 170.0, -3040.0, 0.0, 64.0, 16.0)
    for k in range(3):
        cabana(f, -13200.0 + k * 620.0, -4400.0, 0.0)
        cabana(f, -13200.0 + k * 620.0, 4400.0, 180.0)
    for k in range(5):
        lounger(f, -12600.0, -5200.0 + k * 260.0, 0.0)
        lounger(f, -12600.0, 5200.0 - k * 260.0, 180.0)
        umbrella(f, -12200.0, -5200.0 + k * 260.0, 0.0)
        umbrella(f, -12200.0, 5200.0 - k * 260.0, 0.0)
    for (lx, ly) in ((-14600.0, 5300.0), (-13600.0, 5350.0), (-16000.0, -5300.0), (-13300.0, -5300.0)):
        palm(f, lx, ly, 0.0, 1.0)
    for k in range(6):
        lantern(f, -15400.0 + k * 900.0, -1100.0, 0.0)
        lantern(f, -15400.0 + k * 900.0, 1100.0, 0.0)
    f.b.light("entry_light", f.world(-14800.0, 0.0)[0], f.world(-14800.0, 0.0)[1], 420.0, 320.0, 1400.0)
    log("entry plaza: gate, 2 ticket booths, lockers, kiosk, 6 cabanas, 10 loungers, 10 umbrellas")


def build_dressing(f, pools):
    """Palms, planters, lifeguards and lanterns round the mountain and the pools."""
    rng = random.Random(5177)
    for ang in (0.0, 30.0, 150.0, 330.0):
        r = 5500.0
        lx, ly = r * math.cos(math.radians(ang)), r * math.sin(math.radians(ang))
        if in_pool(f, lx, ly, pools, margin=250.0):
            continue
        palm(f, lx, ly, 0.0, rng.uniform(0.9, 1.15))
    for key in ("ring_a", "ring_b", "ring_e", "funnel", "capsule"):
        pool = pools[key]
        r = math.radians(pool["yaw"])
        lx0, ly0 = pool["sx"] / 2.0 + 420.0, pool["sy"] / 2.0 + 200.0
        gx = pool["cx"] + math.cos(r) * lx0 - math.sin(r) * ly0
        gy = pool["cy"] + math.sin(r) * lx0 + math.cos(r) * ly0
        if in_pool(f, gx, gy, pools, margin=80.0):
            continue
        lifeguard(f, gx, gy, math.degrees(r) + 180.0, 0.0)
    for k in range(8):
        ang = 22.5 + 45.0 * k
        lx, ly = 5450.0 * math.cos(math.radians(ang)), 5450.0 * math.sin(math.radians(ang))
        if in_pool(f, lx, ly, pools, margin=100.0):
            continue
        planter(f, lx, ly, 0.0, tag="p%d" % k)
    f.b.light("mountain_light", f.world(0.0, 0.0 - 1400.0)[0], f.world(0.0, -1400.0)[1], 760.0,
              420.0, 1500.0, (190, 220, 255))
    log("dressing: palms, planters and lifeguard chairs round the mountain and pools")


# ------------------------------------------------------------------ main
def run():
    global WORLD
    WORLD = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    log("wp_slide_mountain run: the rock slide mountain, 15 rideable slides, swimmable pools")
    load_materials()   # before anything is destroyed: a missing material stops the run intact
    destroy_own()
    plot, new_ground = read_site()
    # allow_water: the plot may be a new-ground platform over open water (job 1162's site plan),
    # and this job always lays its own deck, so water under it is not an obstacle.
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    _CLEAR[0] = clear
    base, base_top, half_l, half_w = build_platform(clear, plot, new_ground)
    if base is None:
        return
    b = Batch()
    f = Frame(b, base.ox, base.oy, base_top, base.yaw)
    rng = random.Random(1177)
    build_mountain(f, rng)
    build_terraces(f)
    build_stair_mountain(f)
    pools = make_pools()
    for key in sorted(pools):
        build_pool(f, key, pools[key])
    for spec in SLIDES:
        build_slide(f, spec, pools)
    build_racer(f, pools)
    build_capsule(f, pools)
    build_funnel(f, pools)
    build_coaster(f, pools)
    build_entry(f)
    build_dressing(f, pools)
    b.flush()
    log("rides: 15 ride ids (11 mountain slides + racer + capsule + funnel + coaster), "
        "each with a WurkRideStation type:track/slide, a WurkRidePoint chain and a WurkRideCar")
    log("placed: " + (", ".join("%s %d" % (k, v) for k, v in sorted(COUNT.items())) or "none"))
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
