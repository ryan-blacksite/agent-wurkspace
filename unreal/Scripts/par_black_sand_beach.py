"""par_black_sand_beach (SWARM.md job 1107, label prefix pbsbx_, folder City/Paradise/BlackSandBeach):
Black sand beach: a dark volcanic beach cove with fire bowls, a shack bar and hammocks.

Job row, word for word: "| 1107 | `par_black_sand_beach` | Black sand beach: a dark volcanic
beach cove with fire bowls, a shack bar and hammocks | `pbsbx_` | `City/Paradise/BlackSandBeach`
|  | open |"

Ryan (Dec 13, utopia rule, word for word): "We need to remember this needs to be utopia. Tons of
places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai + Vegas +
Miami + bougie Chicago + Rodeo drive + Hawaii paradise ... all loaded with places to hang out and
enjoy the ambiance of that place while talking to others. This is a virtual world!"

Governing rules (RULES.md / SWARM.md, the parts that bind this job): additions only; own prefix
and folder; `city_clear.Clearance` before every piece; stand on `clear.ground(x, y)`; skip and log
where that finds nothing usable; invented names, no people, no real brands; never Ryan's tower or
another job's pieces; never cut a beach a beach-club job built; existing materials only; no save,
delete or shell calls in the script.

What it builds (found at run time, nothing guessed in advance): one black-sand beach cove on a
natural shoreline. The cove is a dark volcanic sand bed on a dark rock plinth with dark stone
coping, holding:
  - the shack bar at the landward edge, front facing the water: a dark timber deck, four posts,
    a dark plank back wall, a slatted thatch roof over the counter, a fluted black counter with a
    stone top and a warm LED strip, brass foot rail, four stools in the sand, a back bar with
    three lit shelves of bottles and jars, kegs, an ice chest, hanging lanterns, a lit invented
    sign and string lights;
  - two hammocks strung between palm pairs on the sand, each a sagging segmented cloth sling tied
    by ropes to both trunks, with glowing uplights at the feet;
  - three fire bowls along the beach: a stone bowl ring, a black inner bed, stacked charred logs,
    embers and flame cones, each with a warm light;
  - a small volcanic outcrop at the seaward corner: stacked black boulders with glowing lava
    cracks, scattered black pebbles across the sand;
  - tiki torches round the cove (two carrying a real warm light), lantern posts along the walk,
    corner palms with uplights, an entrance sign with the cove's invented name, and dark stone
    steps down from the plinth where it stands proud.
All repeated parts are instanced (one ISM actor per part+material, the par_beach_volleyball.py /
par_poke_beach_bars.py Batch pattern); no engine-cube actors are spawned one by one and no
generated meshes are built. Existing materials only, first choice first, every path checked under
the project Content; a missing one stops the run before anything is destroyed.

Where (found at run time, nothing guessed in advance): natural shore ground only in three systems,
each searched with trace checks before a spot is accepted (par_poke_beach_bars.py's search, reused
under this job's prefix):
  1. the far coast (tower_city_bay.coast()'s polar ring, radius 42-62 km, angles -44..184 degrees
     outside the north-east channel sector city_ocean.py cut), facing inward toward the water;
  2. the north pad's natural shore (job 226/319 ground: x -4250..8450, y 42500..51000), cove long
     axis along the shore, shack landward (south), water probed within 120 m to the north;
  3. the Lagoon Resort blocks (district_plan.theme_blocks("resort")), water probed within 90 m in
     the frame's four directions (lagoon water).
A candidate is accepted only when every traced point under the plinth is a trusted dry shore
surface (sand, beach, shore, coast, dunes or bare landscape), level to 180-220 cm (per system),
never water, a road, a roof or furniture, clear of the River Walk keep-out (rw_keepout) at its
centre and corners, never on a beach a beach-club job built (their prefixes are read from
SWARM.md at run time), and clear of every other job's footprint (city_clear.Clearance.is_clear
over the whole plinth). The searches lie inside city_clear's coarse WATER plan rectangles, so the
Clearance is built with allow_water=True (the beach_north_pad.py / beach_far_coast.py precedent);
the dry traces, the level check and the water probes are what keep every piece out of the water
and on land. A system that finds nothing is logged and the next is tried; with no spot at all the
run ends cleanly having built nothing.

Safety: the only actors ever destroyed are pbsbx_* from a previous run of this script (destroyed
after every material has loaded, so a missing asset leaves the old build intact). Nothing existing
is moved, hidden, re-materialled or deleted; nothing is hidden by this job.

Run in the live editor (PC session only):
    py "Scripts/par_black_sand_beach.py"
Log: par_black_sand_beach.txt next to this script. Safe to re-run (destroys only pbsbx_* first).
Model: SubQ Savant 1.4 Free
"""

import math
import os
import random
import re
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402
import rw_keepout as RWK  # noqa: E402 -- import-safe: defines rw_keepout(), audits only as __main__

P = "pbsbx_"
FOLDER = "City/Paradise/BlackSandBeach"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
RB = "/Game/City/RealBuildings/"
PL = "/Game/City/Plazas/"
SG = "/Game/City/Signage/"

# Existing materials only, first choice first. A key with nothing loadable stops the run before
# anything is destroyed (RULES checklist item 8). Every path below was checked in the project
# Content (unreal/Content on main: City/Storefronts/MI, City/StreetLife, City/Plazas, City/
# Signage, City/RealBuildings, Bay, Materials/CEO, Materials/Exterior).
MATS = {
    "sand_black": [SF + "MI_SF_BlackStone", PL + "M_PLZ_StoneDark"],
    "sand_pale": ["/Game/Bay/M_Bay_Sand", SF + "MI_SF_Sand"],
    "rock_dark": [PL + "M_PLZ_StoneDark", SF + "MI_SF_BlackStone"],
    "rock": ["/Game/Bay/MI_Bay_Rock", PL + "M_PLZ_StoneDark"],
    "gravel": ["/Game/Bay/MI_Bay_Gravel", PL + "M_PLZ_StoneDark"],
    "stone": [SF + "MI_SF_Stone", PL + "M_PLZ_Stone"],
    "stone_white": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "stone_light": [SF + "MI_SF_StoneLight", SF + "MI_SF_PaleStone"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "glass": [SF + "MI_SF_Glass", SF + "MI_SF_GlassUpper"],
    "glass_teal": ["/Game/Bay/MI_Bay_GlassTeal", SF + "MI_SF_Glass"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "warm_glow": [SG + "M_SGN_GlowWarm", RB + "M_RB_Lantern"],
    "flame": ["/Game/Materials/CEO/M_CEO_Flame", SG + "M_SGN_GlowWarm"],
    "thatch": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "thatch_dark": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "cream": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "teal": [LX + "M_Lifex_AwningTeal", LX + "M_Lifex_UmbCream"],
    "navy": [LX + "M_Lifex_UmbNavy", SF + "MI_SF_BlackMetal"],
    "rattan": [LX + "M_Lifex_Rattan", LX + "M_Lifex_UmbCream"],
    "wood_dark": [LX + "M_Lifex_WoodDark", LX + "M_Lifex_Black"],
    "wire": [LX + "M_Lifex_Wire", LX + "M_Lifex_Black"],
    "render": [RB + "M_RBT_Render", SF + "MI_SF_PaleStone"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "soil": [LX + "M_Lifex_Soil", PL + "M_PLZ_Soil"],
    "palm_bark": ["/Game/Materials/Exterior/M_Ext_PalmBark", LX + "MI_Lifex_BarkDark"],
    "frond": [LX + "M_Lifex_LeafA", LX + "M_Lifex_Leaf"],
    "bottle": [SF + "MI_SF_Bottle", LX + "M_Lifex_Black"],
    "fruit_orange": [LX + "M_Lifex_FruitOrange"],
    "fruit_red": [LX + "M_Lifex_FruitRed"],
    "fruit_green": [LX + "M_Lifex_FruitGreen"],
    "fruit_yellow": [LX + "M_Lifex_FruitYellow"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

# Cloth colours for the hammocks, in turn.
CLOTHS = ("cream", "teal", "navy")

# Invented names only (never a real business).
COVE_NAME = "BLACK SAND COVE"
BAR_NAME = "OBSIDIAN SHACK"

LOG = []
COUNT = {}
SKIPPED = []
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
# it, shack and entrance on the landward +ly side, water on the seaward -ly side).
FP_LX0, FP_LX1 = -1250.0, 1250.0       # 25.0 m along the shore
FP_LY0, FP_LY1 = -950.0, 950.0         # 19.0 m across
FP_W = FP_LX1 - FP_LX0                 # 2500
FP_D = FP_LY1 - FP_LY0                 # 1900
SITE_H = 950.0         # build height claimed over a cove (palms and the roof top it)

SAND_LX, SAND_LY = 1100.0, 800.0       # sand bed half sizes: 22.0 m x 16.0 m
DECK_TOP = 8.0         # shack deck top over the sand (cm)

MAX_RANGE_NORTH = 180.0
MAX_RANGE_RESORT = 180.0
MAX_RANGE_FAR = 220.0

NORTH_X = (-4250.0, 8450.0)          # cove-centre candidate range on the north shore (yaw 180)
NORTH_Y = (42500.0, 51000.0)
CHANNEL_HEADING = 40.0               # city_ocean.py sea channel, degrees
CHANNEL_EXCLUDE = 24.0               # half width 12 + falloff 10, plus margin (beach_far_coast)
FAR_RADII = (42000.0, 44000.0, 46000.0, 48000.0, 50500.0, 53000.0, 56000.0, 59000.0, 62000.0)
FINDCAP = [480]     # far-coast candidate cap, so a bad ring never runs for ever

# A traced hit on one of these is a beach a beach-club job built: never cut it (318-323, 271).
BEACH_PREFIXES = ("bchbx_", "bchnx_", "bchex_", "bchfx_", "bchcx_", "bchrx_", "hbcx_")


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


def load_other_prefixes():
    """Every earlier paradise/hangout job's label prefix, read from SWARM.md at run time, so this
    job never builds on another job's pieces. Our own prefix is left out."""
    hard = ("bchbx_", "bchnx_", "bchex_", "bchfx_", "bchcx_", "bchrx_", "pbwx_", "pbvx_",
            "pbcx_", "pspdx_", "phgx_", "hrsx_", "rsrl_", "pisx_", "pbgx_", "pftx_", "hbcx_",
            "hrtx_", "hbzx_", "hrwx_", "hstx_", "hnex_", "hmrx_", "hupx_", "hartx_", "hnwx_",
            "hnbx_", "hotx_", "hspx_", "hgdx_", "htpx_", "hhlx_", "hwlx_", "hlkx_", "hcpx_",
            "hesx_", "hfsx_", "hmkx_", "hmux_", "hcnx_", "ptkx_")
    try:
        with open(os.path.join(HERE, "..", "Jobs", "SWARM.md")) as fh:
            text = fh.read()
    except Exception as e:  # noqa: BLE001
        log(f"  note: SWARM.md not read ({e}); using {len(hard)} fallback prefixes")
        return hard
    found = set(re.findall(r"`([a-z0-9]+_)`", text))
    found.discard(P)
    keep = tuple(sorted(x for x in found if len(x) <= 8 and x == x.lower()))
    if not keep:
        log("  note: no prefixes parsed from SWARM.md; using fallback list")
        return hard
    log(f"earlier-job prefixes read from SWARM.md: {len(keep)} (own {P} left out)")
    return keep


OTHER_PREFIXES = ()   # filled in run() from SWARM.md (tuple: str.startswith needs one)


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
    a.set_actor_label(P + label)   # first: a failure below still leaves a pbsbx_ actor to clean up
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
    if base is not None and base.get_path_name() not in _flagged:    # Map Check: ISM use flagged on the base material
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(transforms, False, True)
    return a


NO_SHADOW = ("glow", "led", "bulb", "wire", "sign", "sand", "paint", "line", "cord", "rope",
             "jar", "fruit", "cup", "towel", "flame", "ember", "candle", "glass")


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights.
    flush() makes one ISM actor per queue. A cove builds into its own Batch, merged only if its
    spot checks out, so a failed cove leaves nothing behind."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []
        self.claims = []      # clear-space boxes to claim once the cove has built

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

    def count(self):
        return sum(len(ts) for ts in self.q.values())

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor(uniq(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1]}"), mesh, M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


_USED_LABELS = set()


def uniq(label):
    """A label that is unique in the run (a re-run destroys all pbsbx_ actors first)."""
    n, k = label, 2
    while n in _USED_LABELS:
        n = f"{label}_{k}"
        k += 1
    _USED_LABELS.add(n)
    return n


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (its outward normal)."""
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


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward (along the shore), ly left (landward here), z up from oz.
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
        """A straight square beam between two local points (for rails, braces, ropes)."""
        x0, y0 = self.world(lx0, ly0)
        x1, y1 = self.world(lx1, ly1)
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        hl = math.hypot(dx, dy)
        ln = math.hypot(hl, dz)
        if ln < 0.5 or thick < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, hl)) if hl > 0.01 else (-90.0 if dz < 0 else 90.0)
        self.b.box(label, mk, (x0 + x1) / 2.0, (y0 + y1) / 2.0, self.oz + (z0 + z1) / 2.0,
                   ln, thick, thick, yaw, pitch)

    def cone(self, label, mk, lx, ly, z0, z1, r, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw + yaw)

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
    """The cove's dark rock plinth under the whole footprint (top 12 cm under the frame's oz, the
    sand top = highest traced ground + SAND_OVER), the black sand bed on it (top = local z 0),
    dark stone coping on the plinth edges and a pale-sand tide line at the seaward edge. The
    frame must already stand at the sand-top z."""
    sand_top = f.oz
    plinth_top = sand_top - 12.0
    pw, pd = FP_W + 2 * RIM, FP_D + 2 * RIM
    b.box("plinth", "rock_dark", f.ox, f.oy, (mn - PLINTH_BELOW + plinth_top) / 2.0,
          pw, pd, plinth_top - (mn - PLINTH_BELOW), f.yaw)
    f.box("sand_bed", "sand_black", 0.0, 0.0, -12.0, 0.0, 2 * SAND_LX, 2 * SAND_LY)
    lx0, lx1 = FP_LX0 - RIM, FP_LX1 + RIM
    ly0, ly1 = FP_LY0 - RIM, FP_LY1 + RIM
    f.box("coping", "rock_dark", (lx0 + lx1) / 2.0, ly0 + 15.0, -12.0, 4.0, lx1 - lx0, 30.0)
    f.box("coping", "rock_dark", (lx0 + lx1) / 2.0, ly1 - 15.0, -12.0, 4.0, lx1 - lx0, 30.0)
    f.box("coping", "rock_dark", lx0 + 15.0, (ly0 + ly1) / 2.0, -12.0, 4.0, 30.0, ly1 - ly0 - 60.0)
    f.box("coping", "rock_dark", lx1 - 15.0, (ly0 + ly1) / 2.0, -12.0, 4.0, 30.0, ly1 - ly0 - 60.0)
    # a pale wet-sand tide line along the seaward edge, just inside the coping (no shared top)
    f.box("tide_line", "sand_pale", 0.0, FP_LY0 + 90.0, -4.0, -1.0, 2 * SAND_LX - 200.0, 70.0)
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
    for k in range(n - 1):        # tread k stands (k + 1) risers below the deck top
        clx = edge_lx + out_lx * (17.0 + 34.0 * k)
        cly = edge_ly + out_ly * (17.0 + 34.0 * k)
        top = -rise * (k + 1)
        bot = gz - 40.0 - f.oz
        if abs(out_lx) > 0.5:
            f.box("step_tread", "stone_light", clx, cly, bot, top, 34.0, width)
        else:
            f.box("step_tread", "stone_light", clx, cly, bot, top, width, 34.0)
    for sgn in (-1.0, 1.0):       # cheek walls
        clx = edge_lx + out_lx * (run / 2.0) + px * sgn * (width / 2.0 + 20.0)
        cly = edge_ly + out_ly * (run / 2.0) + py * sgn * (width / 2.0 + 20.0)
        if abs(out_lx) > 0.5:
            f.box("step_cheek", "rock_dark", clx, cly, gz - 40.0 - f.oz, 8.0, run, 40.0)
        else:
            f.box("step_cheek", "rock_dark", clx, cly, gz - 40.0 - f.oz, 8.0, 40.0, run)
    f.b.claims.append((x0, x1, y0, y1, gz - 40.0, f.oz))
    bump("step flights")
    return n


# ------------------------------------------------------------------ planting and small furniture
def palm(f, rng, lx, ly, z0, h, uplight=True):
    """A tall palm: a slim ringed trunk with a slight lean, a full crown of drooping fronds, an
    uplight at its foot."""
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
    for k in range(n):                        # each frond arches: a wide inner half, a drooping outer half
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


def shrub(f, lx, ly, z0=0.0, s=1.0):
    """A small beach shrub: a dark low mound of leaves with a couple of salt-green tips."""
    f.ell("shrub_body", "frond", lx, ly, z0 + 24.0 * s, 42.0 * s, 38.0 * s, 26.0 * s)
    f.ell("shrub_tip", "frond", lx + 18.0 * s, ly - 8.0 * s, z0 + 40.0 * s, 22.0 * s, 20.0 * s, 18.0 * s)
    bump("shrubs")


def black_pebbles(f, rng, n=26):
    """Scattered black pebbles and one or two pale shell bits across the sand, half sunk."""
    for i in range(n):
        lx = rng.uniform(-SAND_LX + 60.0, SAND_LX - 60.0)
        ly = rng.uniform(-SAND_LY + 60.0, SAND_LY - 60.0)
        s = rng.uniform(3.0, 9.0)
        mk = "sand_pale" if i % 9 == 0 else ("gravel" if i % 2 else "rock_dark")
        f.ell("pebble", mk, lx, ly, s * 0.4, s, s * 0.8, s * 0.5, yaw=rng.uniform(0.0, 360.0))
    bump("pebbles", n)


def tiki_torch(f, lx, ly, h=190.0, light=False):
    """A tiki torch: dark base, cream shaft with brass bands, brass cup, flame and glow."""
    f.cyl("torch_base", "dark_metal", lx, ly, -2.0, 5.0, 12.0)
    segs = 4
    lo, hi = 5.0, h - 52.0
    for k in range(segs):
        z0 = lo + (hi - lo) * k / segs
        z1 = lo + (hi - lo) * (k + 1) / segs
        f.cyl("torch_shaft", "thatch", lx, ly, z0, z1 - 2.0, 2.6)
        f.cyl("torch_band", "brass", lx, ly, z1 - 2.0, z1, 3.2)
    top = h - 52.0
    f.cyl("torch_cup", "brass", lx, ly, top, top + 10.0, 5.0)
    f.cone("torch_flame", "flame", lx, ly, top + 10.0, top + 44.0, 4.0)
    f.ell("torch_ember", "bulb_amber", lx, ly, top + 22.0, 2.5, 2.5, 7.0)
    if light:
        f.light("torch_light", lx, ly, top + 30.0, 170.0, 520.0, (255, 172, 96))
    bump("tiki torches")


def lantern_post(f, lx, ly, base, h=185.0):
    """A slim path lantern: dark pole, a hanging warm bulb under a small cap."""
    f.cyl("lantern_post", "black", lx, ly, base, base + h, 5.0)
    f.cyl("lantern_base", "dark_metal", lx, ly, base - 2.0, base + 10.0, 16.0)
    f.rod("lantern_arm", "black", lx + 24.0, ly, base + h - 8.0, 95.0, 3.5, pitch=90.0)
    x, y = rel(lx, ly, 0.0, 42.0, 0.0)
    f.cyl("lantern_cord", "wire", x, y, base + h - 22.0, base + h - 6.0, 1.5)
    f.ell("lantern_lamp", "bulb_warm", x, y, base + h - 36.0, 9.0, 9.0, 11.0)
    f.box("lantern_cap", "black", x, y, base + h - 48.0, base + h - 42.0, 24.0, 24.0)
    bump("path lanterns")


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
                math.hypot(hl, dz), 1.0, 1.0, math.degrees(math.atan2(dy, dx)),
                math.degrees(math.atan2(dz, hl)))
        bump("festoon spans")
    for i, p in enumerate(pts[1:-1]):
        f.b.cyl("festoon_holder", "black", p[0], p[1], p[2] - 2.75, 4.5, 1.5)
        f.b.ell("festoon_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 9.0, 4.0, 4.0, 5.5)
        bump("festoon bulbs")


# ------------------------------------------------------------------ fire, hammocks, lava rocks
def flames(f, lx, ly, z0, r=40.0, n=5, h=70.0):
    """A cluster of flame cones rising from an ember bed, with a warm glow."""
    f.cyl("ember_bed", "bulb_amber", lx, ly, z0, z0 + 2.0, r * 0.85)
    for k in range(n):
        a = k * 360.0 / n
        dx, dy = rel(0.0, 0.0, a, r * 0.55, 0.0)
        hh = h * (0.7 + 0.3 * ((k * 37) % 10) / 10.0)
        f.cone("flame", "flame", lx + dx, ly + dy, z0, z0 + hh, r * 0.24)
        f.ell("ember", "bulb_amber", lx + dx, ly + dy, z0 + hh * 0.35, r * 0.13, r * 0.13, hh * 0.3)
    f.ell("fire_glow", "warm_glow", lx, ly, z0 + 16.0, r * 0.55, r * 0.55, 24.0)
    bump("flame clusters")


def fire_bowl(f, lx, ly, rng):
    """A fire bowl on the sand: a dark stone plinth ring, a black inner bed, stacked charred
    logs, embers, flame cones and a warm light."""
    f.cyl("pit_plinth", "rock_dark", lx, ly, -2.0, 18.0, 82.0)
    f.cyl("pit_ring", "rock", lx, ly, 18.0, 26.0, 76.0)
    f.cyl("pit_inner", "black", lx, ly, 26.0, 30.0, 64.0)
    for k, ang in enumerate((20.0, 80.0, 140.0)):
        zc = 33.0 + 3.0 * k
        f.rod("pit_log", "wood_dark", lx, ly, zc, 86.0, 7.0, yaw=ang, pitch=90.0)
        ar = math.radians(ang)
        for sgn in (-1.0, 1.0):
            f.ell("pit_log_end", "bulb_amber", lx + sgn * 43.0 * math.cos(ar), ly + sgn * 43.0 * math.sin(ar),
                  zc, 5.0, 5.0, 3.0)
    for i in range(8):
        a = math.radians(i * 45.0 + 22.0)
        rr = 30.0 if i < 5 else 48.0
        f.ell("pit_ember", "bulb_amber", lx + rr * math.cos(a), ly + rr * math.sin(a),
              31.0 if i < 5 else 29.0, 6.0, 5.0, 4.0)
    flames(f, lx, ly, 30.0, r=34.0, n=6, h=64.0)
    f.light("fire_bowl_light", lx, ly, 105.0, 420.0, 1100.0, (255, 170, 95))
    bump("fire bowls")


def lava_rocks(f, rng, cx, cy):
    """A small volcanic outcrop: stacked black boulders with glowing lava cracks, and a low
    apron of rubble round it."""
    for i in range(8):
        a = rng.uniform(0.0, 360.0)
        r = rng.uniform(0.0, 130.0)
        dx, dy = rel(0.0, 0.0, a, r, 0.0)
        s = rng.uniform(0.7, 1.35)
        zc = rng.uniform(14.0, 46.0) * s
        f.ell("lava_boulder", "rock", cx + dx, cy + dy, zc, 62.0 * s, 54.0 * s, 44.0 * s,
              yaw=rng.uniform(0.0, 360.0))
        bump("lava boulders")
    for i in range(5):      # glowing cracks between the boulders
        a = rng.uniform(0.0, 360.0)
        r = rng.uniform(20.0, 110.0)
        dx, dy = rel(0.0, 0.0, a, r, 0.0)
        f.boxc("lava_crack", "bulb_amber", cx + dx, cy + dy, rng.uniform(10.0, 34.0), 3.0,
               rng.uniform(16.0, 34.0), 3.0, yaw=a)
        bump("lava cracks")
    for i in range(10):     # rubble apron
        a = rng.uniform(0.0, 360.0)
        r = rng.uniform(140.0, 210.0)
        dx, dy = rel(0.0, 0.0, a, r, 0.0)
        s = rng.uniform(0.25, 0.55)
        f.ell("lava_rubble", "gravel", cx + dx, cy + dy, 3.0, 26.0 * s, 22.0 * s, 16.0 * s,
              yaw=rng.uniform(0.0, 360.0))
    f.light("lava_glow_light", cx, cy, 40.0, 90.0, 420.0, (255, 120, 60))
    bump("lava outcrops")


def hammock(f, rng, cx, cy, yaw, cloth_mk):
    """One hammock strung between a pair of palms 4.2 m apart: the two palms, a sagging segmented
    cloth sling tied by ropes to both trunks, a soil mound and an uplight at each foot."""
    g = f.sub(cx, cy, yaw)
    for sgn in (-1.0, 1.0):
        palm(g, rng, sgn * 210.0, 0.0, 0.0, rng.uniform(660.0, 760.0), uplight=False)
        g.cyl("hammock_mound", "soil", sgn * 210.0, 0.0, -2.0, 10.0, 55.0)
        g.cyl("hammock_uplight", "bulb_warm", sgn * 210.0, 0.0, 6.0, 10.0, 16.0)
    # ropes from the cloth ends up to each trunk at 150 cm
    for sgn in (-1.0, 1.0):
        g.bar("hammock_rope", "wire", sgn * 165.0, 0.0, 118.0, sgn * 208.0, 0.0, 150.0, 2.2)
        g.bar("hammock_rope2", "wire", sgn * 165.0, 22.0, 116.0, sgn * 206.0, 8.0, 146.0, 1.6)
        g.bar("hammock_rope2", "wire", sgn * 165.0, -22.0, 116.0, sgn * 206.0, -8.0, 146.0, 1.6)
        bump("hammock ropes")
    # the cloth: seven sagging segments, top ends at the ropes, the middle sagging to 56 cm
    segs = 7
    span = 330.0
    for i in range(segs):
        t0, t1 = i / segs, (i + 1) / segs
        x0, x1 = -span / 2 + span * t0, -span / 2 + span * t1
        z0 = 118.0 - 62.0 * math.sin(math.pi * t0)
        z1 = 118.0 - 62.0 * math.sin(math.pi * t1)
        ln = math.hypot(x1 - x0, z1 - z0) + 12.0
        pitch = -math.degrees(math.asin(max(-1.0, min(1.0, (z1 - z0) / ln))))
        g.box(f"hammock_cloth_{cloth_mk}", cloth_mk, (x0 + x1) / 2.0, 0.0,
              (z0 + z1) / 2.0 - 3.0, (z0 + z1) / 2.0 + 3.0, ln, 78.0, pitch=pitch)
    bump("hammock cloths", segs)
    bump("hammocks")


# ------------------------------------------------------------------ the shack bar
def stool(f, lx, ly, z0=0.0):
    """A backless bar stool: dark base, steel stem, a cloth seat."""
    f.cyl("stool_base", "black", lx, ly, z0, z0 + 4.0, 24.0)
    f.cyl("stool_post", "steel", lx, ly, z0 + 4.0, z0 + 66.0, 3.0)
    f.cyl("stool_seat", "cream", lx, ly, z0 + 66.0, z0 + 74.0, 32.0)
    f.cyl("stool_seat_rim", "brass", lx, ly, z0 + 64.0, z0 + 66.0, 33.0)
    bump("stools")


def bottle_on(f, lx, ly, z0, mk="bottle", h=26.0):
    """One bottle with a neck, standing on a surface at z0."""
    f.cyl("bottle", mk, lx, ly, z0, z0 + h, 4.5)
    f.cyl("bottle_neck", mk, lx, ly, z0 + h, z0 + h + 10.0, 1.8)
    bump("bottles")


def shack_bar(f, name):
    """The shack bar on its dark timber deck at the landward (+ly) edge, front facing the water
    (-ly): deck, four posts, plank back wall, counter with a stone top, stools, back bar with lit
    shelves of bottles, kegs, hanging lanterns, a thatch roof and the lit invented sign."""
    # deck
    f.box("bar_deck", "wood_dark", 0.0, 650.0, -4.0, DECK_TOP, 1360.0, 500.0)
    for lx in range(-600, 601, 100):
        f.box("bar_deck_groove", "black", float(lx), 650.0, DECK_TOP - 1.0, DECK_TOP + 2.0, 4.0, 470.0)
    bump("bar decks")
    bf = f.sub(0.0, 0.0, 0.0, DECK_TOP)   # bar pieces stand on the deck top
    # posts and back wall
    for lx in (-630.0, 630.0):
        for ly in (420.0, 900.0):
            bf.box("shack_post", "wood_dark", lx, ly, 0.0, 310.0, 14.0, 14.0)
            bf.cyl("shack_post_foot", "rock_dark", lx, ly, 0.0, 12.0, 14.0)
    bf.box("shack_back", "wood_dark", 0.0, 908.0, 0.0, 300.0, 1280.0, 12.0)
    for lx in range(-600, 601, 60):        # plank lines on the back wall
        bf.box("shack_plank", "black", float(lx), 900.0, 0.0, 300.0, 3.0, 4.0)
    for sgn in (-1.0, 1.0):                # half-height side walls
        bf.box("shack_side", "rattan", sgn * 636.0, 664.0, 0.0, 110.0, 10.0, 470.0)
        bf.box("shack_side_rail", "wood_dark", sgn * 632.0, 664.0, 110.0, 122.0, 12.0, 470.0)
    # counter: fluted black front, stone base, pale stone top, LED strip, brass foot rail
    bf.box("bar_plinth", "black", 0.0, 450.0, 0.0, 10.0, 820.0, 95.0)
    bf.box("bar_base", "stone_light", 0.0, 455.0, 10.0, 100.0, 760.0, 85.0)
    bf.box("bar_top", "stone_white", 0.0, 452.0, 100.0, 107.0, 800.0, 120.0)
    lx = -370.0
    while lx <= 370.0:
        bf.box("bar_fin", "black", lx, 414.0, 12.0, 98.0, 8.0, 5.0)
        bump("bar fins")
        lx += 22.0
    bf.box("bar_led", "warm_glow", 0.0, 392.0, 96.0, 99.0, 760.0, 3.0)
    bf.rod("bar_rail", "brass", 0.0, 372.0, 26.0, 760.0, 3.0, pitch=90.0)
    for lx in (-300.0, 0.0, 300.0):
        bf.bar("bar_rail_bracket", "brass", lx, 410.0, 24.0, lx, 372.0, 26.0, 2.2)
    bump("bar counters")
    for lx in (-300.0, -100.0, 100.0, 300.0):
        stool(bf, lx, 330.0)
    bf.light("bar_light", 0.0, 455.0, 230.0, 550.0, 1500.0)
    # back bar: cabinet, steel top, three lit shelves of bottles and jars
    bf.box("backbar_cabinet", "wood_dark", 0.0, 845.0, 0.0, 92.0, 760.0, 55.0)
    bf.box("backbar_top", "stone_light", 0.0, 845.0, 92.0, 99.0, 780.0, 68.0)
    for sgn in (-1.0, 1.0):
        bf.box("backbar_upright", "black", sgn * 365.0, 850.0, 0.0, 262.0, 10.0, 10.0)
    jar_mks = ("glass_teal", "bottle", "bulb_amber")
    for si, sz0 in enumerate((142.0, 182.0, 222.0)):
        bf.box("backbar_shelf", "steel", 0.0, 850.0, sz0 - 3.0, sz0, 720.0, 28.0)
        bf.box("backbar_strip", "warm_glow", 0.0, 838.0, sz0 - 5.0, sz0 - 3.0, 700.0, 3.0)
        lx = -330.0
        i = 0
        while lx <= 330.0:
            mk = jar_mks[(i + si) % 3]
            bottle_on(bf, lx, 850.0, sz0, mk=mk, h=20.0)
            lx += 55.0
            i += 1
    bump("back bars")
    # kegs and an ice chest at the ends of the deck
    for lx in (-560.0, 560.0):
        bf.cyl("keg", "steel", lx, 830.0, 0.0, 88.0, 30.0)
        bf.cyl("keg_rim", "dark_metal", lx, 830.0, 88.0, 94.0, 24.0)
        bump("kegs")
    bf.box("ice_chest", "render", -430.0, 790.0, 0.0, 52.0, 90.0, 60.0)
    bf.box("ice_chest_lid", "steel", -430.0, 790.0, 52.0, 57.0, 96.0, 66.0)
    # roof: ridge along lx at (ly 660, z 452), eaves at (ly +-340, z 322)
    ang = math.degrees(math.atan2(130.0, 320.0))
    slope = 320.0 / math.cos(math.radians(ang))
    for s in (-1.0, 1.0):
        bf.boxc("thatch_slope", "thatch", 0.0, 660.0 + s * 160.0, 387.0, 1360.0, slope, 14.0, roll=s * ang)
        for u in (0.15, 0.35, 0.55, 0.75, 0.9):
            ly = 660.0 + s * (320.0 - 320.0 * u)
            z = 452.0 - 130.0 * (1.0 - u) + 9.0
            bf.boxc("thatch_batten", "thatch_dark" if u > 0.5 else "thatch",
                    0.0, ly, z, 1350.0, 20.0, 5.0, roll=s * ang)
        for rx in (-640.0, -320.0, 0.0, 320.0, 640.0):
            bf.bar("roof_rafter", "wood_dark", rx, 660.0 + s * 340.0, 322.0, rx, 660.0 + s * 10.0, 446.0, 8.0)
        bf.box("thatch_fringe", "thatch_dark", 0.0, 660.0 + s * 340.0, 290.0, 322.0, 1360.0, 10.0)
    bf.rod("roof_ridge", "thatch_dark", 0.0, 660.0, 456.0, 1370.0, 14.0, pitch=90.0)
    for ex in (-670.0, 670.0):             # gable rafters at the two open roof ends
        for s in (-1.0, 1.0):
            bf.bar("gable_rafter", "wood_dark", ex, 660.0 + s * 330.0, 326.0, ex, 660.0 + s * 10.0, 450.0, 9.0)
    # hanging lanterns under the eaves
    for lx in (-420.0, 0.0, 420.0):
        bf.cyl("bar_lantern_wire", "wire", lx, 360.0, 236.0, 322.0, 0.8)
        bf.ell("bar_lantern", "bulb_warm", lx, 360.0, 228.0, 7.0, 7.0, 9.0)
        bump("bar lanterns")
    # the lit sign on the front beam, facing the water (-ly)
    plen = min(760.0, max(360.0, len(name) * 30.0 * 0.72 + 90.0))
    bf.box("bar_sign_panel", "wood_dark", 0.0, 352.0, 250.0, 296.0, plen, 7.0)
    bf.box("bar_sign_trim", "warm_glow", 0.0, 348.0, 246.0, 250.0, plen - 20.0, 4.0)
    bf.text("bar_sign", name, 0.0, 346.0, 272.0, 30.0, (255, 226, 180), yaw=180.0)
    bump("bar signs")
    festoon(bf, (-630.0, 420.0, 316.0), (630.0, 420.0, 316.0), sag=40.0)


def entrance_sign(f, name):
    """The cove entrance: two dark stone piers and a lit panel over the walk, facing the
    landward arrival (+ly). Panel underside 215 cm over the sand top."""
    for sgn in (-1.0, 1.0):
        f.box("gate_pier", "rock_dark", sgn * 270.0, 880.0, -12.0, 285.0, 70.0, 70.0)
        f.box("gate_pier_cap", "bulb_warm", sgn * 270.0, 880.0, 285.0, 293.0, 76.0, 76.0)
    f.box("gate_panel", "wood_dark", 0.0, 880.0, 215.0, 285.0, 580.0, 22.0)
    f.box("gate_trim", "warm_glow", 0.0, 892.0, 211.0, 215.0, 540.0, 24.0)
    f.text("gate_name", name, 0.0, 894.0, 255.0, 36.0, (255, 226, 180))
    f.text("gate_sub", "BEACH BAR", 0.0, 894.0, 228.0, 20.0, (230, 225, 210))
    bump("entrance signs")


# ------------------------------------------------------------------ reserved plan spots
# Reserved plan rectangles (lx0, lx1, ly0, ly1) round the origin of one cove: nothing small
# (torches, lanterns, pebbles) is placed inside one.
SHACK_R = (-720.0, 720.0, 300.0, 960.0)
HAMMOCK_RS = [(-840.0, -260.0, -720.0, -180.0), (240.0, 820.0, -580.0, -40.0)]
FIRE_RS = [(-1060.0, -840.0, -460.0, -240.0), (-110.0, 110.0, -860.0, -640.0),
           (840.0, 1060.0, -410.0, -190.0)]
ROCKS_R = (880.0, 1160.0, -820.0, -540.0)
SIGN_R = (-420.0, 420.0, 800.0, 960.0)
PALM_SPOTS = [(1080.0, 640.0), (-1080.0, 640.0), (1080.0, -180.0), (-1080.0, -180.0)]
RESERVED = [SHACK_R, ROCKS_R, SIGN_R] + HAMMOCK_RS + FIRE_RS
RESERVED += [(x - 110.0, x + 110.0, y - 110.0, y + 110.0) for x, y in PALM_SPOTS]


def free(lx, ly, pad=0.0):
    """True when (lx, ly) is not inside any reserved rectangle (grown by pad)."""
    for x0, x1, y0, y1 in RESERVED:
        if x0 - pad <= lx <= x1 + pad and y0 - pad <= ly <= y1 + pad:
            return False
    return True


# ------------------------------------------------------------------ one whole cove
def build_cove(clear, rng, spot, min_z):
    """One whole black-sand cove on its own Batch: plinth and black sand, shack bar, hammocks,
    fire bowls, lava outcrop, torches, lanterns, palms, entrance sign and the plinth steps.
    Raises on any builder error (the caller discards the cove)."""
    b = Batch()
    mn = spot["mn"]
    f = Frame(b, spot["cx"], spot["cy"], spot["mx"] + SAND_OVER, spot["yaw"])
    platform(b, f, mn)
    black_pebbles(f, rng)
    shack_bar(f, BAR_NAME)
    for i, (cx, cy, hyaw) in enumerate(((-550.0, -450.0, 8.0), (530.0, -310.0, -6.0))):
        hammock(f, rng, cx, cy, hyaw, CLOTHS[i % len(CLOTHS)])
    for lx, ly in ((-950.0, -350.0), (0.0, -750.0), (950.0, -300.0)):
        fire_bowl(f, lx, ly, rng)
    lava_rocks(f, rng, 1020.0, -680.0)
    for lx, ly in PALM_SPOTS:
        palm(f, rng, lx, ly, 0.0, rng.uniform(620.0, 720.0))
        shrub(f, lx + 60.0, ly - 40.0, 0.0, 0.9)
    entrance_sign(f, COVE_NAME)
    # torches round the sand edge, skipping reserved spots
    torch_spots = []
    lx = -1050.0
    while lx <= 1050.0:
        torch_spots.append((lx, -870.0))
        lx += 300.0
    for sgn in (-1.0, 1.0):
        ly = -700.0
        while ly <= 700.0:
            torch_spots.append((sgn * 1140.0, ly))
            ly += 280.0
    kept = 0
    for lx, ly in torch_spots:
        if not free(lx, ly, 30.0):
            continue
        tiki_torch(f, lx, ly, light=kept in (0, 9))
        kept += 1
    # lantern posts along the walk from the entrance to the bar
    for i, ly in enumerate((520.0, 260.0)):
        lantern_post(f, (-1.0 if i % 2 else 1.0) * 320.0, ly, 0.0)
    # festoon poles at the two seaward corners with strings to the shack
    corners = [(-1130.0, -820.0), (1130.0, -820.0)]
    for lx, ly in corners:
        f.box("festoon_base", "dark_metal", lx, ly, -2.0, 10.0, 30.0, 30.0)
        f.cyl("festoon_pole", "black", lx, ly, 0.0, 330.0, 5.0)
        f.box("festoon_cap", "bulb_warm", lx, ly, 330.0, 338.0, 11.0, 11.0)
        bump("festoon poles")
    festoon(f, (corners[0][0], corners[0][1], 322.0), (corners[1][0], corners[1][1], 322.0))
    festoon(f, (corners[0][0], corners[0][1], 322.0), (-630.0, 330.0, 322.0))
    festoon(f, (corners[1][0], corners[1][1], 322.0), (630.0, 330.0, 322.0))
    f.light("cove_light", 0.0, -300.0, 320.0, 1400.0, 2400.0)
    # steps down from the plinth at the entrance (landward) and the seaward edge
    step_flight(clear, f, 0.0, FP_LY1 + RIM, 0.0, 1.0, 360.0, min_z, "black sand cove entrance steps")
    step_flight(clear, f, 600.0, FP_LY0 - RIM, 0.0, -1.0, 300.0, min_z, "black sand cove beach steps")
    bump("covens")
    return b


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
               "kerb", "curb", "lane", "junction", "crossing", "tram", "car_", "veh_", "rsrl", P)
SAND_WORDS = ("sand", "beach", "shore", "coast", "dune")


def is_shore(label):
    """True when a traced hit names natural shore ground a cove may stand on: never water, a
    road, a roof, furniture, or another job's pieces."""
    if label == "landscape":
        return True
    low = label.lower()
    if OTHER_PREFIXES and low.startswith(OTHER_PREFIXES):
        return False
    if any(w in low for w in BLOCK_WORDS):
        return False
    return any(w in low for w in SAND_WORDS)


_world = [None]
_tcache = {}


def trace_point(x, y):
    """(z, actor label) of the first hit straight down at (x, y), past HLOD stand-ins; (None, '') on no hit."""
    key = (int(round(x / 100.0)), int(round(y / 100.0)))
    if key in _tcache:
        return _tcache[key]
    if _world[0] is None:
        _world[0] = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    ignore = []
    out = (None, "")
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(
            _world[0], unreal.Vector(x, y, 60000.0), unreal.Vector(x, y, -20000.0),
            unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
            unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            break
        t = h.to_tuple()
        if not t[0]:
            break
        actor = t[9] if len(t) > 9 and isinstance(t[9], unreal.Actor) else next(
            (v for v in t if isinstance(v, unreal.Actor)), None)
        if actor is not None and ("HLOD" in actor.get_actor_label()
                                  or "HLOD" in actor.get_class().get_name()):
            ignore.append(actor)
            continue
        if actor is not None and actor.get_class().get_name().startswith("Landscape"):
            out = (t[5].z, "landscape")
        else:
            out = (t[5].z, (actor.get_actor_label() if actor is not None else ""))
        break
    _tcache[key] = out
    return out


def try_spot(clear, cx, cy, yaw, max_range, min_z, what=""):
    """A spot check in stages: the River Walk keep-out at the centre and corners, 5 quick traces,
    then the full grid under the plinth, then Clearance.is_clear, then a cross-check against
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
        z, label = trace_point(wx, wy)
        if z is None:
            return None, "no ground under the plinth"
        if min_z is not None and z <= min_z:
            return None, f"at/below bay water under the plinth ({label} z {z:.0f})"
        if not is_shore(label):
            return None, f"not natural shore ({label})"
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
            z, label = trace_point(wx, wy)
            if z is None:
                return None, "no ground under the plinth"
            if min_z is not None and z <= min_z:
                return None, f"at/below bay water under the plinth ({label} z {z:.0f})"
            if not is_shore(label):
                return None, f"not natural shore ({label})"
            if label.lower().startswith(BEACH_PREFIXES):
                return None, f"on a beach built by a beach-club job ({label})"
            zs.append(z)
    mn, mx = min(zs), max(zs)
    if mx - mn > max_range:
        return None, f"ground varies over {max_range:.0f} cm"
    x0, x1, y0, y1 = rect_bounds(cx, cy, FP_W + 2 * RIM, FP_D + 2 * RIM, yaw)
    if not clear.is_clear(x0, x1, y0, y1, mn - PLINTH_BELOW - 20.0, mx + SAND_OVER + SITE_H,
                          margin=MARGIN, what=what):
        return None, "blocked (see Clearance log)"
    for dx, dy in quick:                       # stand on clear.ground, never on a guessed height
        wx, wy = rel(cx, cy, yaw, dx, dy)
        gz = clear.ground(wx, wy)
        if gz is None or gz < mn - 80.0 or gz > mx + 80.0:
            return None, "city_clear ground disagrees with the scan"
    return (mn, mx, (x0, x1, y0, y1)), None


def water_probe_bay(cx, cy, yaw):
    """True when open bay water (a water hit at/below the surface) lies within 120 m seaward of
    the footprint: seaward is local -ly (toward the water in every bay system)."""
    r = math.radians(yaw)
    sx, sy = math.sin(r), -math.cos(r)        # world direction of local (0, -1)
    px, py = math.cos(r), math.sin(r)         # world direction of local (1, 0)
    base = FP_D / 2.0
    for lat in (-1200.0, 0.0, 1200.0):
        for k in range(500, 12001, 1000):
            x = cx + sx * (base + k) + px * lat
            y = cy + sy * (base + k) + py * lat
            z, label = trace_point(x, y)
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
                z, label = trace_point(x, y)
                if z is not None and "water" in label.lower():
                    return True
    return False


def _ang_diff(a, b):
    d = (a - b) % 360.0
    return 360.0 - d if d > 180.0 else d


def find_far_spots(clear, tally):
    """The first accepted spot on the far coast's polar ring (outside the sea-channel sector),
    facing inward toward the water."""
    angles = []
    seen = set()
    a = 0.0
    while a < 188.0:
        for cand in ((a,) if a == 0.0 else (a, -a)):
            v = cand
            while v < -44.0:
                v += 360.0
            while v >= 360.0:
                v -= 360.0
            if -44.0 <= v <= 184.0 and _ang_diff(v, CHANNEL_HEADING) >= CHANNEL_EXCLUDE and v not in seen:
                seen.add(v)
                angles.append(v)
        a += 6.0
    for ang in angles:
        yaw = ang + 180.0
        th = math.radians(ang)
        for rad in FAR_RADII:
            if FINDCAP[0] <= 0:
                tally["far coast search cap reached"] = tally.get("far coast search cap reached", 0) + 1
                return None
            FINDCAP[0] -= 1
            cx, cy = rad * math.cos(th), rad * math.sin(th)
            got, reason = try_spot(clear, cx, cy, yaw, MAX_RANGE_FAR, MIN_DRY_Z, "far coast")
            if got is None:
                tally[reason] = tally.get(reason, 0) + 1
                continue
            if not water_probe_bay(cx, cy, yaw):
                tally["no water within 120 m"] = tally.get("no water within 120 m", 0) + 1
                continue
            mn, mx, aabb = got
            return {"cx": cx, "cy": cy, "yaw": yaw, "mn": mn, "mx": mx, "aabb": aabb,
                    "where": f"far coast angle {ang:.0f} deg radius {rad:.0f}"}
    return None


def find_north_spots(clear, tally):
    """The first accepted spot on the north pad's natural shore (yaw 180: shack landward to the
    south, water probed to the north), scanning south to north, west to east."""
    y = NORTH_Y[0]
    while y <= NORTH_Y[1]:
        x = NORTH_X[0]
        while x <= NORTH_X[1]:
            got, reason = try_spot(clear, x, y, 180.0, MAX_RANGE_NORTH, MIN_DRY_Z, "north shore")
            if got is None:
                tally[reason] = tally.get(reason, 0) + 1
            elif not water_probe_bay(x, y, 180.0):
                tally["no water within 120 m"] = tally.get("no water within 120 m", 0) + 1
            else:
                mn, mx, aabb = got
                return {"cx": x, "cy": y, "yaw": 180.0, "mn": mn, "mx": mx, "aabb": aabb,
                        "where": "north pad shore (marina waterfront)"}
            x += 750.0
        y += 750.0
    return None


def block_centre(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def front_yaw(block):
    """The cardinal yaw facing the district centre, degrees."""
    cx, cy = block_centre(block)
    tx, ty = DP.DISTRICTS["resort"]["centre"]
    dx, dy = tx - cx, ty - cy
    if abs(dx) >= abs(dy):
        return 0.0 if dx > 0 else 180.0
    return 90.0 if dy > 0 else -90.0


def block_offsets(lim):
    """Candidate centres round a block centre, nearest first."""
    offs = [(0.0, 0.0)]
    for step in (500.0, 1000.0):
        if lim >= step:
            for dx, dy in ((step, 0.0), (-step, 0.0), (0.0, step), (0.0, -step),
                           (step, step), (-step, step), (step, -step), (-step, -step)):
                offs.append((dx, dy))
    return offs


def find_resort_spots(clear, tally):
    """The first accepted spot on the Lagoon Resort blocks, centre-out per block."""
    blocks = DP.theme_blocks("resort")
    centre = DP.DISTRICTS["resort"]["centre"]
    block_order = sorted(blocks, key=lambda bl: math.hypot(block_centre(bl)[0] - centre[0],
                                                          block_centre(bl)[1] - centre[1]))
    lim = OP.EDGE_KEEP * 2.0 - 100.0 - max(FP_W, FP_D) / 2.0 - RIM - 200.0
    offs = block_offsets(lim)
    for block in block_order:
        yaw = front_yaw(block)
        cxb, cyb = block_centre(block)
        for dx, dy in offs:
            cx, cy = cxb + dx, cyb + dy
            got, reason = try_spot(clear, cx, cy, yaw, MAX_RANGE_RESORT, MIN_DRY_Z, f"resort block {block}")
            if got is None:
                tally[reason] = tally.get(reason, 0) + 1
                continue
            if not water_probe_resort(cx, cy, yaw):
                tally["no water within 90 m"] = tally.get("no water within 90 m", 0) + 1
                continue
            mn, mx, aabb = got
            return {"cx": cx, "cy": cy, "yaw": yaw, "mn": mn, "mx": mx, "aabb": aabb,
                    "where": f"resort block {block}"}
    return None


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    load_materials()            # before anything is destroyed: a missing asset stops the run intact
    global OTHER_PREFIXES
    OTHER_PREFIXES = tuple(load_other_prefixes())
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
    log(f"destroyed previous {P}* actors (this run only)")
    # allow_water: the shore systems sit inside city_clear's coarse WATER plan rectangles; the dry
    # shore traces and level checks keep every piece on dry land (par_poke_beach_bars precedent).
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    spot = None
    tally = {}
    for name, finder in (("far coast", find_far_spots), ("north pad shore", find_north_spots),
                         ("Lagoon Resort", find_resort_spots)):
        if spot is not None:
            break
        tally = {}
        spot = finder(clear, tally)
        if spot is None:
            log(f"{name}: no usable cove spot")
            if tally:
                log("  reasons: " + "; ".join(f"{k} ({v})" for k, v in sorted(tally.items())))
    if spot is None:
        log("no spot for the black sand cove; nothing built")
    else:
        rng = random.Random(11070)
        b = build_cove(clear, rng, spot, MIN_DRY_Z)
        b.flush()
        x0, x1, y0, y1 = spot["aabb"]
        for box in b.claims:
            clear.claim(*box)
        clear.claim(x0, x1, y0, y1, spot["mn"] - PLINTH_BELOW - 20.0, spot["mx"] + SAND_OVER + SITE_H)
        log(f"built {COVE_NAME} at ({spot['cx']:.0f}, {spot['cy']:.0f}) yaw {spot['yaw']:.0f}, "
            f"{spot['where']}, ground {spot['mn']:.0f}..{spot['mx']:.0f}, sand top "
            f"{spot['mx'] + SAND_OVER:.0f}")
    log(f"skipped: {len(SKIPPED)} ({', '.join(SKIPPED) or 'none'})")
    for key in ("covens", "sand beds", "plinth decks", "bar decks", "bar counters", "back bars",
                "bar fins", "bar lanterns", "bar signs", "stools", "bottles", "kegs",
                "hammocks", "hammock cloths", "hammock ropes", "fire bowls", "flame clusters",
                "lava boulders", "lava cracks", "lava outcrops", "pebbles", "tiki torches",
                "path lanterns", "festoon poles", "festoon spans", "festoon bulbs", "palms",
                "shrubs", "entrance signs", "step flights", "signs", "lights"):
        if COUNT.get(key):
            log(f"  {key}: {COUNT[key]}")


LOG_PATH = os.path.splitext(__file__)[0] + ".txt"
try:
    run()
except Exception:
    LOG.append("FATAL\n" + traceback.format_exc())
    print("FATAL\n" + traceback.format_exc())
with open(LOG_PATH, "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print(f"wrote {LOG_PATH}")
