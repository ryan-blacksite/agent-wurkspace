"""par_muscle_beach (SWARM.md job 418, label prefix pmbx_, folder City/Paradise/MuscleBeach):
Outdoor beach gyms on the wider beaches: rings, pull-up rigs, a lifting platform, a juice bar,
shade sails.

Job row, word for word: "Outdoor beach gyms on the wider beaches: rings, pull-up rigs, a
lifting platform, a juice bar, shade sails | `pmbx_` | `City/Paradise/MuscleBeach` |  | open"

Photoreal pass (job 527, pass_par_muscle_beach; same prefix `pmbx_`, same folder, same
footprints). Nothing moved except the entrance sign, which stood 520 cm off the sand path
and the entrance steps it belongs to; it now spans the path (piers x -200/320, panel x 60,
logged at run time). What the pass fixed and added, all inside the claimed boxes:
- dumbbell rack: the upper rail stood 10 cm off its end frames with all five upper
  dumbbells floating; both rails now sit on the frames with tie bars, and every handle
  rests on its rail with the heads hanging either side (was: hovering);
- shade sails: the fabric panels were built flat (atan2 of the slope over the width, so
  ~0 tilt) leaving stepped seams; panels now follow the hypar slope with matching spans;
- back-bar glass floated 10 cm over the counter; it now stands on the counter top with a
  steel top rail between the uprights, so it reads as framed glass;
- bar sign panel floated 8 cm off its canopy beam; it now hangs on the beam face, with the
  trim and lettering re-seated on it;
- kegs overhung the bar deck edge by 10 cm; seated fully on the deck;
- floor-barbell plates sat mid-bar with long empty ends; loaded out by the bar ends with
  collars outside them, like a real loaded bar;
- paver deck joints stood only 0.2 cm proud (flicker risk); now 0.6 cm;
- hanging lantern cords stopped 3 cm short of their bulbs, and the bar-canopy lantern
  wires stopped 14 cm short of the slats; both now connect;
- new detail: framed top rail on the back-bar glass, water in the fountain bowl, end caps
  on the pull-up bars, feet on the chalk stand, tie bars on the rack end frames.

Ryan (Dec 13, utopia rule, word for word): "We need to remember this needs to be utopia. Tons of
places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai + Vegas +
Miami + bougie Chicago + Rodeo drive + Hawaii paradise ... all loaded with places to hang out and
enjoy the ambiance of that place while talking to others. This is a virtual world!"

Governing rules (SWARM.md "Audits and more hangouts (416-423)": "418-423 follow the hangout rules:
additions only, your own prefix and folder, `city_clear.Clearance` before every piece, stand on
`clear.ground(x, y)`, skip and log where that finds nothing usable. Invented names, no people, no
real brands, no browns on furniture, never Ryan's tower, never inside another job's footprint.
418 sits on sand only and never cuts a beach built by 318-323. ... Every RULES.md pass holds (bug
pass, cleanup pass, photoreal bar, cross-check by another AI family)."

What it builds: up to four open-air muscle-beach gyms (two on the north pad's natural shore, one
on the Lagoon Resort blocks, one on the far coast). Each gym is a level sand court 28.0 m x
18.0 m on a pale stone plinth whose top follows the traced ground (sand top 16 cm over the highest
traced point, plinth buried 100 cm under the lowest), pale-stone coping round the plinth, and on
the sand:
  - a steel pull-up rig: four uprights on base plates with collars and caps, top beams, two
    pull-up bars, a pair of chalked gymnastic rings on webbing straps, parallel dip bars,
    hanging knee-raise handles, a padded leg-raise backrest and diagonal cross braces;
  - a lifting platform: a dark rubber inset in a white-outlined steel-edged platform, a squat
    rack with J-hooks and hole marks, a racked barbell with brass collars, a loaded barbell on
    the floor (bumper plates), a chalk bowl and a rolled mat;
  - a dumbbell rack (two sloped tiers, ten dumbbells), a kettlebell row on a stone pad, a flat
    training bench and a mat area with three stretch mats and a rolled one;
  - a juice bar on a paver deck at the landward corner, front facing the gym: fluted black
    counter with a stone top, warm LED strip and brass foot rail, five stools, a back bar with
    three shelves of lit jars and bottles behind a glass back, blenders, citrus bowls and cup
    stacks, a slatted canopy on stone posts with hanging lanterns and a lit invented-name sign,
    kegs, an ice chest, a bin, and an A-frame menu board on the sand;
  - two tensioned shade sails (hypar fabric panels between steel posts) over the rig and the
    lifting platform, a stainless water station with a bottle filler, a towel rail with towels,
    a recovery lounge (club chairs, a table with drinks, an umbrella), a beach rinse shower,
    palm planters, shrub beds, slim path lamps with warm heads, lantern posts along the sand
    path, festoon strings with warm bulbs, and a stone entrance sign with a lit invented name.
All repeated parts are instanced (one actor per part+material, the beach_resort.py /
par_hammock_groves.py Batch pattern); no engine-cube actors are spawned one by one and no
generated meshes are built. Existing materials only, first choice first, every path checked under
unreal/Content/ on this branch; a missing one stops the run before anything is destroyed.

Where (found at run time, nothing guessed in advance): the wider shorelines only, in three
systems, each searched with trace checks before a spot is accepted (par_beach_volleyball.py /
par_hammock_groves.py's search, reused under this job's prefix):
  1. the north pad's natural shore (job 226/319 ground: x -4250..8450, y 42500..51000), the gym's
     long axis along the shore, the bar landward (south), water probed within 120 m to the north;
  2. the Lagoon Resort blocks (district_plan.theme_blocks("resort")), water probed within 90 m in
     the frame's four directions (lagoon water);
  3. the far coast (tower_city_bay.coast()'s polar ring, radius 42-62 km, angles -44..184 degrees
     outside the north-east channel sector city_ocean.py cut), bar landward, water probed within
     120 m toward the tower.
A candidate is accepted only when every traced point under the plinth is a trusted dry surface,
level to 180-220 cm (per system), never water, a road, a roof or furniture, clear of the River
Walk keep-out (rw_keepout) at its centre and corners, never on a beach a beach-club job built
(the traced hit there is one of bchbx_/bchnx_/bchex_/bchfx_/bchcx_/bchrx_/hbcx_, so 318-323's and
271's beaches are never cut), and clear of every other job's footprint
(city_clear.Clearance.is_clear over the whole plinth). The north and far searches lie inside
city_clear's coarse WATER plan rectangles, so the Clearance is built with allow_water=True (the
beach_north_pad.py / beach_far_coast.py / par_hammock_groves.py precedent); the dry traces, the
level check and the water probes are what keep every piece out of the water and on land. One gym
per name, in order: two on the north shore, one at the resort, one on the far coast; a system that
finds nothing is logged and skipped, and the run ends cleanly with what fit.

Safety: the only actors ever destroyed are pmbx_* from a previous run of this script (destroyed
after every material has loaded, so a missing asset leaves the old build intact). Nothing existing
is moved, hidden, re-materialled or deleted; nothing is hidden by this job.

Run in the live editor (PC session only):
    py "Scripts/par_muscle_beach.py"
Log: par_muscle_beach.txt next to this script. Safe to re-run (destroys only pmbx_* first).
Model: Muse Spark (photoreal pass 527; base script by SubQ Savant 1.4 Free)
"""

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
import rw_keepout as RWK  # noqa: E402 -- import-safe: defines rw_keepout(), audits only as __main__

P = "pmbx_"
FOLDER = "City/Paradise/MuscleBeach"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
RB = "/Game/City/RealBuildings/"
PL = "/Game/City/Plazas/"
PB = "/Game/Bay/ParkDetail/"
SG = "/Game/City/Signage/"
TR = "/Game/City/Traffic/"

# Existing materials only, first choice first. A key with nothing loadable stops the run
# before anything is destroyed (RULES checklist item 8). Every path below was verified
# under unreal/Content/ on this branch.
MATS = {
    "sand": ["/Game/Bay/M_Bay_Sand", SF + "MI_SF_Sand"],
    "stone": [SF + "MI_SF_Stone", PL + "M_PLZ_Stone"],
    "stone_white": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "stone_light": [SF + "MI_SF_StoneLight", SF + "MI_SF_PaleStone"],
    "pavers": [LX + "M_Lifex_PaverField", RB + "M_RB_Pavers"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "glass_teal": ["/Game/Bay/MI_Bay_GlassTeal", SF + "MI_SF_Glass"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "warm_glow": [SG + "M_SGN_GlowWarm", RB + "M_RB_Lantern"],
    "cream": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "teal": [LX + "M_Lifex_AwningTeal", LX + "M_Lifex_UmbCream"],
    "navy": [LX + "M_Lifex_UmbNavy", SF + "MI_SF_BlackMetal"],
    "cloth": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "paint_white": [TR + "M_Traf_Paint_white", PL + "M_PLZ_White"],
    "wire": [LX + "M_Lifex_Wire", LX + "M_Lifex_Black"],
    "render": [RB + "M_RBT_Render", SF + "MI_SF_PaleStone"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "soil": [LX + "M_Lifex_Soil", PL + "M_PLZ_Soil"],
    "box_leaf": [PB + "MI_ParkX_Leaf_shrub_a", PB + "M_ParkX_HedgeCore"],
    "palm_bark": ["/Game/Materials/Exterior/M_Ext_PalmBark", LX + "MI_Lifex_BarkDark"],
    "frond": [LX + "M_Lifex_LeafA", PB + "MI_ParkX_Leaf_plane"],
    "fruit_orange": [LX + "M_Lifex_FruitOrange", LX + "M_Lifex_FruitRed"],
    "fruit_green": [LX + "M_Lifex_FruitGreen", LX + "M_Lifex_FruitYellow"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

# Invented names only (never a real business). One per gym, taken in order.
NAMES = ["GOLDEN HOUR", "SALT & STEEL", "PALM FORGE", "TIDE HOUSE"]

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
# it, juice bar and entrance on the landward +ly side, water on the seaward -ly side): the sand
# bed and its free rim, nothing past these edges.
FP_LX0, FP_LX1 = -1500.0, 1500.0       # 30.0 m along the shore
FP_LY0, FP_LY1 = -1000.0, 1000.0       # 20.0 m across
FP_W = FP_LX1 - FP_LX0                 # 3000
FP_D = FP_LY1 - FP_LY0                 # 2000
SITE_H = 900.0         # build height claimed over a gym (sails, palms and sign posts top it)

SAND_LX, SAND_LY = 1400.0, 900.0       # sand bed half sizes: 28.0 m x 18.0 m
DECK_TOP = 8.0         # paver deck top over the sand at the juice bar (cm)

MAX_RANGE_NORTH = 200.0
MAX_RANGE_RESORT = 180.0
MAX_RANGE_FAR = 220.0

NORTH_X = (-4250.0, 8450.0)          # gym-centre candidate range on the north shore (yaw 180)
NORTH_Y = (42500.0, 51000.0)
CHANNEL_HEADING = 40.0               # city_ocean.py sea channel, degrees
CHANNEL_EXCLUDE = 24.0               # half width 12 + falloff 10, plus margin (beach_far_coast)
FAR_RADII = (42000.0, 44000.0, 46000.0, 48000.0, 50500.0, 53000.0, 56000.0, 59000.0, 62000.0)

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
    a.set_actor_label(P + label)   # first: a failure below still leaves a pmbx_ actor to clean up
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
             "jar", "fruit", "cup", "towel", "chalk")


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights.
    flush() makes one ISM actor per queue. A gym builds into its own Batch, merged only if its
    spot checks out, so a failed gym leaves nothing behind."""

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
    """A label that is unique in the run (a re-run destroys all pmbx_ actors first, so per-run is enough)."""
    n, k = label, 2
    while n in _USED_LABELS:
        n = f"{label}_{k}"
        k += 1
    _USED_LABELS.add(n)
    return n


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (0 faces +ly, 180 -ly,
    -90 +lx, 90 -lx, matching the other Paradise scripts)."""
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
    """The gym's stone plinth under the whole footprint (top 12 cm under the frame's oz, the sand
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


def lantern_post(f, lx, ly, base, h=185.0):
    """A slim path lantern: dark pole, a hanging warm bulb under a small cap."""
    f.cyl("lantern_post", "black", lx, ly, base, base + h, 5.0)
    f.cyl("lantern_base", "dark_metal", lx, ly, base - 2.0, base + 10.0, 16.0)
    f.rod("lantern_arm", "black", lx + 24.0, ly, base + h - 8.0, 95.0, 3.5, pitch=90.0)
    x, y = rel(lx, ly, 0.0, 42.0, 0.0)
    f.cyl("lantern_cord", "wire", x, y, base + h - 26.0, base + h - 6.0, 1.5)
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
                -math.degrees(math.atan2(dz, hl)))
        bump("festoon spans")
    for i, p in enumerate(pts[1:-1]):
        f.b.cyl("festoon_holder", "black", p[0], p[1], p[2] - 2.75, 4.5, 1.5)
        f.b.ell("festoon_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 9.0, 4.0, 4.0, 5.5)
        bump("festoon bulbs")


def stool(f, lx, ly, seat_mk="cloth"):
    """A round bar stool: disc foot, steel stem, cushioned seat."""
    f.cyl("stool_base", "black", lx, ly, 0.0, 4.0, 26.0)
    f.cyl("stool_post", "steel", lx, ly, 4.0, 68.0, 3.0)
    f.cyl("stool_seat", seat_mk, lx, ly, 68.0, 76.0, 33.0)
    bump("stools")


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


# ------------------------------------------------------------------ the gym equipment
def ring(f, lx, ly, zc, r=22.0, thick=3.2, mk="cream"):
    """A gymnastic ring as 14 chorded segments in the local x-z plane (facing along ly)."""
    n = 14
    pts = [(lx + r * math.cos(2 * math.pi * k / n), zc + r * math.sin(2 * math.pi * k / n)) for k in range(n + 1)]
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        f.bar("ring", mk, x0, ly, z0, x1, ly, z1, thick)
    bump("rings")


def pull_up_rig(f, rng, cx, cy):
    """The steel rig: four uprights, top beams, two pull-up bars, rings on straps, dip bars,
    knee-raise handles, a padded backrest and cross braces."""
    g = f.sub(cx, cy)
    hx, hy = 340.0, 110.0
    for sgnx in (-1.0, 1.0):
        for sgny in (-1.0, 1.0):
            x, y = sgnx * hx, sgny * hy
            g.box("rig_base", "dark_metal", x, y, -2.0, 4.0, 36.0, 36.0)
            g.cyl("rig_post", "steel", x, y, 2.0, 300.0, 5.5)
            g.cyl("rig_collar", "dark_metal", x, y, 296.0, 306.0, 7.0)
            g.box("rig_bolt", "brass", x, y, 4.0, 5.0, 6.0, 6.0)
            bump("rig posts")
    for sgny in (-1.0, 1.0):
        g.box("rig_top_beam", "steel", 0.0, sgny * hy, 292.0, 300.0, 2 * hx + 12.0, 10.0)
    for sgnx in (-1.0, 1.0):
        g.box("rig_top_cross", "steel", sgnx * hx, 0.0, 292.0, 300.0, 10.0, 2 * hy + 12.0)
        g.bar("rig_brace", "steel", sgnx * hx, -hy, 40.0, sgnx * hx, hy, 280.0, 4.0)
        g.bar("rig_brace", "steel", sgnx * hx, hy, 40.0, sgnx * hx, -hy, 280.0, 4.0)
    bump("rig frames")
    # two pull-up bars at different heights, with end collars
    for z, ly in ((240.0, -hy), (258.0, hy)):
        g.rod("pullup_bar", "steel", 0.0, ly, z, 2 * hx - 4.0, 2.2, pitch=90.0)
        for sgn in (-1.0, 1.0):
            g.rod("pullup_collar", "dark_metal", sgn * (hx - 30.0), ly, z, 4.0, 3.2, pitch=90.0)
            g.ell("pullup_cap", "dark_metal", sgn * (hx - 2.0), ly, z, 3.0, 3.0, 3.0)
        bump("pullup bars")
    # gymnastic rings on webbing straps hanging from the west top cross beam
    for ly in (-55.0, 5.0):
        g.box("ring_strap", "cream", -hx, ly, 225.0, 292.0, 4.0, 1.2)
        g.box("ring_buckle", "steel", -hx, ly + 1.2, 222.0, 232.0, 5.0, 2.0)
        ring(g, -hx, ly, 203.0)
        bump("ring straps")
    # parallel dip bars with four supports
    for ly in (-32.0, 32.0):
        g.rod("dip_bar", "steel", 220.0, ly, 112.0, 160.0, 2.6, pitch=90.0)
        for lx in (150.0, 290.0):
            g.cyl("dip_post", "dark_metal", lx, ly, 0.0, 110.0, 4.5)
            g.cyl("dip_foot", "dark_metal", lx, ly, -1.0, 3.0, 12.0)
        bump("dip bars")
    # hanging knee-raise handles and the padded backrest on the back beam
    g.rod("raise_bar", "steel", 340.0, 0.0, 230.0, 220.0, 2.0, roll=90.0)
    for ly in (-55.0, 55.0):
        g.box("raise_pad", "black", 345.0, ly, 155.0, 215.0, 14.0, 12.0)
    g.box("raise_back", "black", 348.0, 0.0, 150.0, 235.0, 8.0, 150.0)
    bump("raise stations")
    # chalk bowl on a small shelf by the rig
    for ly in (-12.0, 12.0):
        g.cyl("chalk_leg", "steel", -300.0, ly, 0.0, 78.0, 1.6)
        g.cyl("chalk_foot", "dark_metal", -300.0, ly, 0.0, 3.0, 8.0)
    g.box("chalk_shelf", "steel", -300.0, 0.0, 78.0, 82.0, 46.0, 34.0)
    g.cyl("chalk_bowl", "black", -300.0, 0.0, 82.0, 96.0, 18.0)
    g.ell("chalk", "render", -300.0, 0.0, 96.0, 15.0, 15.0, 4.0)
    bump("chalk bowls")


def lifting_platform(f, rng, cx, cy):
    """The lifting platform: rubber inset in a white-outlined steel-edged deck, a squat rack with
    J-hooks and hole marks, a racked barbell and a loaded floor barbell, a chalk bowl, a mat."""
    g = f.sub(cx, cy)
    g.box("lift_rubber", "black", 0.0, 0.0, 0.0, 8.0, 420.0, 280.0)
    for ly in (-143.0, 143.0):
        g.box("lift_border", "paint_white", 0.0, ly, 0.0, 8.6, 432.0, 6.0)
    for lx in (-213.0, 213.0):
        g.box("lift_border", "paint_white", lx, 0.0, 0.0, 8.6, 6.0, 286.0)
    for lx in (-210.0, 210.0):
        for ly in (-140.0, 140.0):
            g.box("lift_corner", "steel", lx, ly, 0.0, 9.2, 22.0, 22.0)
    bump("lifting platforms")
    # squat rack: two uprights at the back edge, hole marks, J-hooks, a top crossbar
    for ly in (-120.0, 120.0):
        g.box("rack_upright", "steel", -150.0, ly, 8.0, 272.0, 9.0, 9.0)
        g.box("rack_base", "dark_metal", -150.0, ly, 8.0, 12.0, 26.0, 26.0)
        for k in range(8):
            g.box("rack_hole", "black", -145.0, ly, 52.0 + 26.0 * k, 54.0 + 26.0 * k, 0.8, 2.2)
        g.box("rack_hook", "dark_metal", -140.0, ly, 152.0, 158.0, 18.0, 12.0)
        bump("rack posts")
    g.box("rack_top", "steel", -150.0, 0.0, 262.0, 270.0, 9.0, 250.0)
    # racked barbell with brass collars
    g.rod("rack_bar", "steel", -150.0, 0.0, 158.0, 240.0, 1.5, roll=90.0)
    for sgn in (-1.0, 1.0):
        g.rod("rack_sleeve", "steel", -150.0, sgn * 104.0, 158.0, 26.0, 2.6, roll=90.0)
        g.rod("rack_collar", "brass", -150.0, sgn * 112.0, 158.0, 3.0, 3.1, roll=90.0)
    bump("racked bars")
    # loaded barbell on the platform floor: bar, two bumper plates each side, collars
    zc = 8.0 + 22.5
    g.rod("floor_bar", "steel", 40.0, 0.0, zc, 220.0, 1.5, roll=90.0)
    for sgn in (-1.0, 1.0):
        for off, r in ((88.0, 22.5), (95.0, 22.5)):
            g.rod("bumper_plate", "black", 40.0, sgn * off, zc, 5.0, r, roll=90.0)
            g.rod("bumper_hub", "steel", 40.0, sgn * off, zc, 5.4, 5.0, roll=90.0)
        g.rod("plate_collar", "brass", 40.0, sgn * 101.5, zc, 2.6, 2.8, roll=90.0)
    bump("floor bars")
    # chalk bowl on a stand and a rolled mat at the platform corner
    g.cyl("pchalk_post", "steel", 180.0, 105.0, 8.0, 88.0, 2.6)
    g.cyl("pchalk_bowl", "black", 180.0, 105.0, 88.0, 102.0, 16.0)
    g.ell("pchalk", "render", 180.0, 105.0, 102.0, 13.0, 13.0, 4.0)
    g.rod("rolled_mat", "teal", -185.0, -112.0, 8.0 + 9.0, 64.0, 9.0, roll=90.0)
    bump("platform extras")


def dumbbell_rack(f, rng, cx, cy):
    """A two-tier dumbbell rack: steel A-frame, two level rails, five dumbbells per tier."""
    g = f.sub(cx, cy)
    for lx in (-170.0, 170.0):
        for sgn in (-1.0, 1.0):
            g.bar("db_leg", "dark_metal", lx, sgn * 40.0, 0.0, lx, sgn * 30.0, 54.0, 5.0)
            g.bar("db_leg", "dark_metal", lx, sgn * 44.0, 0.0, lx, sgn * 34.0, 96.0, 5.0)
    for z in (54.0, 96.0):
        g.box("db_rail", "steel", 0.0, -32.0, z, z + 5.0, 380.0, 7.0)
    for lx in (-170.0, 170.0):       # tie bars join each end frame's legs, so the rails stand on the frame
        g.bar("db_tie", "dark_metal", lx, -34.0, 54.0, lx, 34.0, 54.0, 5.0)
        g.bar("db_tie", "dark_metal", lx, -34.0, 96.0, lx, 34.0, 96.0, 5.0)
    bump("dumbbell racks")
    for rail_top, ly in ((59.0, -32.0), (101.0, -32.0)):
        for i in range(5):
            lx = -150.0 + 75.0 * i
            r = 7.0 + 0.8 * i
            zc = rail_top + 1.6        # the handle rests on the rail; the heads hang either side of it
            g.rod("db_handle", "steel", lx, ly, zc, 17.0, 1.6, roll=90.0)
            for sgn in (-1.0, 1.0):
                g.rod("db_head", "black", lx, ly + sgn * 9.0, zc, 8.0, r, roll=90.0)
                g.rod("db_head_cap", "steel", lx, ly + sgn * 13.2, zc, 1.0, r * 0.7, roll=90.0)
            bump("dumbbells")
    bump("dumbbell tiers", 2)


def kettlebell_row(f, rng, cx, cy):
    """Four kettlebells on a low stone pad: cast bodies with arched handles, sizes in a row."""
    g = f.sub(cx, cy)
    g.box("kb_pad", "stone", 0.0, 0.0, -2.0, 4.0, 380.0, 150.0)
    g.box("kb_pad_edge", "dark_metal", 0.0, -78.0, -2.0, 5.0, 380.0, 6.0)
    for i in range(4):
        lx = -135.0 + 90.0 * i
        s = 0.8 + 0.1 * i
        g.ell("kb_body", "black", lx, 0.0, 4.0 + 11.0 * s, 13.0 * s, 13.0 * s, 11.0 * s)
        for sgn in (-1.0, 1.0):
            g.bar("kb_handle", "black", lx + sgn * 8.0 * s, 0.0, 4.0 + 20.0 * s,
                  lx + sgn * 8.0 * s, 0.0, 4.0 + 30.0 * s, 3.2 * s)
        g.bar("kb_handle", "black", lx - 8.0 * s, 0.0, 4.0 + 30.0 * s,
              lx + 8.0 * s, 0.0, 4.0 + 30.0 * s, 3.2 * s)
        bump("kettlebells")


def gym_bench(f, lx, ly, yaw=0.0):
    """A flat training bench: padded top, steel frame, four feet."""
    g = f.sub(lx, ly, yaw)
    g.box("bench_pad", "black", 0.0, 0.0, 42.0, 50.0, 130.0, 38.0)
    g.box("bench_pad_edge", "steel", 0.0, 0.0, 40.0, 42.0, 132.0, 40.0)
    for sgn in (-1.0, 1.0):
        g.bar("bench_leg", "steel", sgn * 45.0, -18.0, 0.0, sgn * 45.0, 18.0, 40.0, 4.5)
        g.bar("bench_leg", "steel", sgn * 45.0, -18.0, 0.0, sgn * 45.0, -18.0, 40.0, 4.5)
        g.box("bench_foot", "dark_metal", sgn * 45.0, 0.0, 0.0, 4.0, 8.0, 44.0)
    g.box("bench_cross", "steel", 0.0, 0.0, 12.0, 16.0, 90.0, 5.0)
    bump("benches")


def water_station(f, lx, ly):
    """A stainless drinking fountain with a stone basin and a lit bottle filler."""
    f.cyl("fountain_foot", "dark_metal", lx, ly, -2.0, 6.0, 22.0)
    f.cyl("fountain_column", "steel", lx, ly, 6.0, 96.0, 12.0)
    f.cyl("fountain_basin", "stone_white", lx, ly, 96.0, 104.0, 24.0)
    f.cyl("fountain_bowl", "stone_white", lx, ly, 104.0, 110.0, 18.0)
    f.bar("fountain_tap", "steel", lx, ly, 110.0, lx, ly + 18.0, 116.0, 2.2)
    f.cyl("fountain_jet", "steel", lx, ly + 18.0, 108.0, 116.0, 1.2)
    f.box("fountain_filler", "dark_metal", lx, ly - 20.0, 104.0, 132.0, 14.0, 16.0)
    f.box("fountain_led", "warm_glow", lx, ly - 28.6, 126.0, 128.0, 8.0, 1.2)
    f.cyl("fountain_drain", "black", lx, ly, 110.0, 111.0, 4.0)
    f.cyl("fountain_water", "glass_teal", lx, ly, 108.0, 110.6, 16.0)
    bump("water stations")


def towel_rack(f, lx, ly):
    """A steel towel rail on two posts with three folded towels hanging."""
    for sgn in (-1.0, 1.0):
        f.cyl("towel_post", "steel", lx + sgn * 80.0, ly, 0.0, 155.0, 3.0)
        f.cyl("towel_foot", "dark_metal", lx + sgn * 80.0, ly, -2.0, 3.0, 10.0)
    f.rod("towel_rail", "steel", lx, ly, 152.0, 164.0, 2.2, pitch=90.0)
    for i, (off, mk, w) in enumerate(((-52.0, "teal", 44.0), (0.0, "cloth", 48.0), (52.0, "navy", 44.0))):
        f.box("towel", mk, lx + off, ly, 58.0, 150.0, w, 2.6)
        f.box("towel_fold", mk, lx + off, ly, 148.0, 154.0, w + 4.0, 7.0)
        bump("towels")


def lounge_chair(f, lx, ly, yaw=0.0, z0=0.0):
    """An outdoor club chair on a base z0: metal frame, cushion seat, leaning backrest, arms."""
    g = f.sub(lx, ly, yaw, z0)
    g.box("chair_frame", "dark_metal", 0.0, 0.0, 8.0, 14.0, 70.0, 66.0)
    for sgnx in (-1.0, 1.0):
        for sgny in (-1.0, 1.0):
            g.box("chair_leg", "steel", sgnx * 28.0, sgny * 26.0, 0.0, 8.0, 6.0, 6.0)
    g.box("chair_seat", "cloth", 0.0, 0.0, 14.0, 26.0, 66.0, 60.0)
    g.box("chair_back", "cloth", -34.0, 0.0, 26.0, 70.0, 9.0, 60.0, pitch=-12.0)
    for sgny in (-1.0, 1.0):
        g.box("chair_arm", "steel", 0.0, sgny * 31.0, 42.0, 47.0, 54.0, 5.0)
    bump("lounge chairs")


def umbrella(f, lx, ly, mk="cream", z0=0.0):
    """A market umbrella on a base z0: a steel pole, four sloping fabric panels and a finial."""
    f.cyl("umb_pole", "steel", lx, ly, z0, z0 + 250.0, 2.5)
    for k in range(4):
        a = k * 90.0
        cx, cy = rel(lx, ly, a, 62.0, 0.0)
        f.boxc("umb_panel", mk, cx, cy, z0 + 232.0, 130.0, 100.0, 2.0, yaw=a, pitch=-16.0)
    f.cyl("umb_finial", "steel", lx, ly, z0 + 248.0, z0 + 262.0, 4.0)
    bump("umbrellas")


def recovery_lounge(f, rng, lx, ly):
    """A small recovery corner: paver pad, two club chairs, a round table with drinks, an
    umbrella and a rolled-towel basket."""
    f.box("lounge_pad", "pavers", lx, ly, 0.0, 4.0, 340.0, 300.0)
    f.box("lounge_pad_edge", "stone_light", lx, ly - 152.0, 0.0, 4.6, 340.0, 4.0)
    lounge_chair(f, lx - 70.0, ly - 62.0, yaw=0.0, z0=4.0)
    lounge_chair(f, lx - 70.0, ly + 62.0, yaw=0.0, z0=4.0)
    f.cyl("lounge_table_top", "table_top", lx + 50.0, ly, 44.0, 48.0, 34.0)
    f.cyl("lounge_table_stem", "black", lx + 50.0, ly, 7.0, 44.0, 3.0)
    f.cyl("lounge_table_foot", "black", lx + 50.0, ly, 4.0, 7.0, 24.0)
    for dy, mk in ((-12.0, "fruit_orange"), (12.0, "fruit_green")):
        f.cyl("drink_glass", "glass_teal", lx + 50.0, ly + dy, 48.0, 60.0, 4.0)
        f.ell("drink", mk, lx + 50.0, ly + dy, 56.0, 3.4, 3.4, 4.0)
    umbrella(f, lx + 40.0, ly, "cream", z0=4.0)
    f.cyl("towel_basket", "cloth", lx + 120.0, ly - 100.0, 4.0, 34.0, 22.0)
    for i, mk in enumerate(("teal", "cloth", "navy")):
        f.box("basket_towel", mk, lx + 120.0, ly - 100.0, 34.0 + i * 4.0, 38.0 + i * 4.0, 26.0, 8.0)
    bump("recovery lounges")


def outdoor_shower(f, lx, ly):
    """A beach rinse shower: dark post, shower rose on an arm, brass valve, stone tray and drain."""
    f.box("shower_tray", "stone_light", lx, ly, 0.0, 2.0, 96.0, 96.0)
    f.box("shower_drain", "dark_metal", lx, ly, 2.0, 2.6, 32.0, 32.0)
    f.cyl("shower_foot", "dark_metal", lx, ly, 2.0, 8.0, 20.0)
    f.cyl("shower_post", "dark_metal", lx, ly, 8.0, 234.0, 4.5)
    f.box("shower_arm", "steel", lx + 14.0, ly, 228.0, 232.0, 30.0, 8.0)
    f.cyl("shower_rose", "steel", lx + 26.0, ly, 222.0, 228.0, 9.0)
    f.cyl("shower_valve", "brass", lx, ly, 110.0, 118.0, 5.0)
    f.cyl("shower_valve_scale", "warm_glow", lx, ly, 114.0, 115.0, 6.5)
    bump("showers")


def mat_area(f, rng, lx, ly):
    """Three stretch mats side by side on the sand, with a rolled one and two yoga blocks."""
    mks = ("teal", "cloth", "navy")
    for i, mk in enumerate(mks):
        f.box("mat", mk, lx - 100.0 + i * 66.0, ly, 0.0, 1.4, 60.0, 180.0)
        bump("mats")
    f.rod("mat_roll", "teal", lx + 120.0, ly + 40.0, 9.0, 62.0, 9.0, roll=90.0)
    for i, mk in enumerate(("cream", "black")):
        f.box("mat_block", mk, lx + 120.0 + i * 18.0, ly - 60.0, 0.0, 10.0, 12.0, 22.0)
    bump("mat blocks")


def shade_sail(f, x0, x1, y0, y1, z00, z10, z11, z01, mk="cream", nx=5, ny=4):
    """A tensioned hypar shade sail between four posts: fabric as a grid of thin panels over the
    bilinear surface, steel posts with base plates and caps, edge cables and corner shackles."""
    def zz(u, v):
        return (z00 * (1 - u) * (1 - v) + z10 * u * (1 - v) + z11 * u * v + z01 * (1 - u) * v)

    for lx, ly, z in ((x0, y0, z00), (x1, y0, z10), (x1, y1, z11), (x0, y1, z01)):
        f.box("sail_base", "dark_metal", lx, ly, -2.0, 4.0, 34.0, 34.0)
        f.cyl("sail_post", "steel", lx, ly, 2.0, z + 18.0, 6.5)
        f.cyl("sail_cap", "dark_metal", lx, ly, z + 12.0, z + 20.0, 8.0)
        f.box("sail_shackle", "steel", lx, ly, z - 4.0, z + 6.0, 6.0, 6.0)
        bump("sail posts")
    dx, dy = (x1 - x0) / nx, (y1 - y0) / ny
    for i in range(nx):
        for j in range(ny):
            u0, u1 = i / nx, (i + 1) / nx
            v0, v1 = j / ny, (j + 1) / ny
            za, zb = zz(u0, v0), zz(u1, v0)
            zc, zd = zz(u1, v1), zz(u0, v1)
            cx = x0 + dx * (i + 0.5)
            cy = y0 + dy * (j + 0.5)
            cz = (za + zb + zc + zd) / 4.0
            dzdx = ((zb + zc) - (za + zd)) / 2.0 / dx
            dzdy = ((zd + zc) - (za + zb)) / 2.0 / dy
            pitch = -math.degrees(math.atan2(dzdx * dx, dx))
            roll = -math.degrees(math.atan2(dzdy * dy, dy))
            f.boxc("sail_panel", mk, cx, cy, cz, math.hypot(dx, dzdx * dx) * 1.02,
                   math.hypot(dy, dzdy * dy) * 1.02, 0.8, pitch=pitch, roll=roll)
            bump("sail panels")
    for p0, p1 in (((x0, y0, z00), (x1, y0, z10)), ((x1, y0, z10), (x1, y1, z11)),
                   ((x1, y1, z11), (x0, y1, z01)), ((x0, y1, z01), (x0, y0, z00))):
        f.bar("sail_cable", "wire", p0[0], p0[1], p0[2], p1[0], p1[1], p1[2], 1.4)
    bump("shade sails")


def juice_bar(f, rng, name):
    """The juice bar on its paver deck at the landward corner, front facing the gym (-ly):
    fluted counter, stools, back bar with lit jars, blenders, citrus bowls, canopy, sign."""
    # paver deck laid on the sand, top DECK_TOP over the sand top
    f.box("bar_deck", "pavers", -760.0, 690.0, 0.0, DECK_TOP, 980.0, 420.0)
    for ly in range(500, 901, 100):
        f.box("bar_deck_joint", "stone_light", -760.0, float(ly), DECK_TOP, DECK_TOP + 0.6, 960.0, 4.0)
    bump("bar decks")
    bf = f.sub(-760.0, 690.0, 0.0, DECK_TOP)   # bar pieces stand on the deck top
    # counter: stone base behind a fluted black front, stone top with a warm LED strip, brass foot rail
    bf.box("bar_plinth", "black", 0.0, 0.0, 0.0, 10.0, 760.0, 95.0)
    bf.box("bar_base", "stone_light", 0.0, 5.0, 10.0, 102.0, 700.0, 85.0)
    bf.box("bar_top", "stone_white", 0.0, 3.0, 102.0, 109.0, 746.0, 120.0)
    lx = -340.0
    while lx <= 340.0:
        bf.box("bar_fin", "black", lx, -42.0, 14.0, 100.0, 9.0, 5.0)
        bump("bar fins")
        lx += 22.0
    bf.box("bar_led", "warm_glow", 0.0, -64.0, 98.0, 101.0, 700.0, 3.0)
    bf.rod("bar_rail", "brass", 0.0, -85.0, 28.0, 700.0, 3.0, pitch=90.0)
    for lx in (-280.0, 0.0, 280.0):
        bf.bar("bar_rail_bracket", "brass", lx, -45.0, 26.0, lx, -85.0, 28.0, 2.2)
    bump("bar counters")
    for lx in (-270.0, -90.0, 90.0, 270.0):
        stool(bf, lx, -130.0, "cloth")
    bf.light("bar_light", 0.0, 0.0, 235.0, 550.0, 1500.0)
    # back bar: cabinet, glass back, uprights, three shelves with lit jars and bottles
    bf.box("backbar_cabinet", "dark_metal", 0.0, 190.0, 0.0, 92.0, 700.0, 55.0)
    bf.box("backbar_top", "stone_light", 0.0, 190.0, 92.0, 98.0, 720.0, 68.0)
    bf.box("backbar_glass", "glass_teal", 0.0, 213.0, 98.0, 252.0, 700.0, 4.0)
    bf.box("backbar_glass_rail", "steel", 0.0, 213.0, 250.0, 256.0, 700.0, 6.0)
    for sgn in (-1.0, 1.0):
        bf.box("backbar_upright", "black", sgn * 335.0, 197.0, 0.0, 258.0, 10.0, 10.0)
    jar_mks = ("glass_teal", "cream", "bulb_amber", "fruit_orange", "fruit_green")
    for si, sz0 in enumerate((140.0, 178.0, 216.0)):
        bf.box("backbar_shelf", "steel", 0.0, 195.0, sz0 - 2.0, sz0 + 1.0, 680.0, 26.0)
        lx = -310.0
        i = 0
        while lx <= 310.0:
            mk = jar_mks[(i + si) % len(jar_mks)]
            bf.cyl("bar_jar", mk, lx, 195.0, sz0 + 1.0, sz0 + 24.0, 5.5)
            bf.cyl("bar_jar_lid", "steel", lx, 195.0, sz0 + 24.0, sz0 + 28.0, 6.0)
            bump("bar jars")
            lx += 52.0
            i += 1
    bump("back bars")
    # blenders, citrus bowls and cup stacks on the counter top
    for lx in (-210.0, 210.0):
        bf.box("blender_base", "steel", lx, 10.0, 109.0, 131.0, 24.0, 24.0)
        bf.cyl("blender_jar", "glass_teal", lx, 10.0, 131.0, 155.0, 11.0)
        bf.cyl("blender_lid", "black", lx, 10.0, 155.0, 160.0, 12.0)
        bump("blenders")
    for lx, mk in ((-60.0, "fruit_orange"), (60.0, "fruit_green")):
        bf.cyl("fruit_bowl", "steel", lx, 10.0, 109.0, 114.0, 20.0)
        for dx, dy in ((-8.0, -6.0), (8.0, -4.0), (0.0, 8.0)):
            bf.ell("fruit", mk, lx + dx, 10.0 + dy, 118.0, 7.0, 7.0, 7.0)
        bump("fruit bowls")
    for lx in (-330.0, 330.0):
        bf.cyl("cup_stack", "render", lx, 10.0, 109.0, 131.0, 7.0)
        bump("cup stacks")
    # canopy: four stone posts, beam ring, slatted roof with sky gaps, hanging lanterns, lit sign
    for lx in (-430.0, 430.0):
        for ly in (-190.0, 180.0):
            bf.cyl("canopy_post", "stone_white", lx, ly, 0.0, 268.0, 7.0)
            bump("canopy posts")
    for ly in (-190.0, 180.0):
        bf.box("canopy_beam", "stone_white", 0.0, ly, 268.0, 282.0, 880.0, 14.0)
    for lx in (-430.0, 430.0):
        bf.box("canopy_beam", "stone_white", lx, -5.0, 268.0, 282.0, 14.0, 384.0)
    ly = -174.0
    while ly <= 168.0:
        bf.box("canopy_slat", "cream", 0.0, ly, 282.0, 288.0, 920.0, 48.0)
        bump("canopy slats")
        ly += 82.0
    for lx in (-280.0, 0.0, 280.0):
        bf.cyl("bar_lantern_wire", "wire", lx, -120.0, 242.0, 282.0, 0.8)
        bf.ell("bar_lantern", "bulb_warm", lx, -120.0, 234.0, 6.0, 6.0, 8.0)
        bump("bar lanterns")
    plen = min(720.0, max(340.0, len(name) * 30.0 * 0.72 + 90.0))
    bf.box("bar_sign_panel", "dark_metal", 0.0, -198.0, 228.0, 272.0, plen, 6.0)
    bf.box("bar_sign_trim", "warm_glow", 0.0, -202.0, 224.0, 228.0, plen - 20.0, 4.0)
    bf.text("bar_sign", name, 0.0, -207.0, 252.0, 26.0, (255, 226, 180), yaw=180.0)
    bf.text("bar_sub", "JUICE BAR", 0.0, -207.0, 231.0, 13.0, (230, 225, 210), yaw=180.0)
    bump("bar signs")
    festoon(bf, (-430.0, -190.0, 262.0), (430.0, -190.0, 262.0), sag=40.0)
    # kegs, ice chest and a bin at the back-bar ends
    for lx in (-450.0, 450.0):
        bf.cyl("keg", "steel", lx, 180.0, 0.0, 88.0, 30.0)
        bf.cyl("keg_rim", "dark_metal", lx, 180.0, 88.0, 94.0, 24.0)
        bump("kegs")
    bf.box("ice_chest", "render", -390.0, 130.0, 0.0, 52.0, 90.0, 60.0)
    bf.box("ice_chest_lid", "steel", -390.0, 130.0, 52.0, 57.0, 96.0, 66.0)
    bf.cyl("bar_bin", "dark_metal", 390.0, 130.0, 0.0, 62.0, 26.0)
    bump("bar extras")
    # A-frame menu board on the sand by the bar, facing the gym (-ly)
    mf = f.sub(-180.0, 380.0)
    for sgn in (-1.0, 1.0):
        mf.box("menu_panel", "dark_metal", 0.0, sgn * 10.0, 20.0, 112.0, 74.0, 2.0)
        mf.box("menu_frame", "steel", 0.0, sgn * 11.0, 18.0, 22.0, 80.0, 3.0)
    mf.box("menu_cap", "steel", 0.0, 0.0, 112.0, 118.0, 78.0, 24.0)
    mf.text("menu_text", "COLD PRESS", 0.0, -12.4, 80.0, 13.0, (255, 226, 180), yaw=180.0)
    mf.text("menu_text2", "CITRUS - GINGER - GREEN", 0.0, -12.4, 62.0, 8.0, (230, 225, 210), yaw=180.0)
    bump("menu boards")


def entrance_sign(f, name):
    """The gym entrance: two stone piers on the plinth rim and a lit panel over the path,
    facing the landward arrival (+ly). Panel underside 215 cm over the sand top. Centred
    on the path axis (x 60) so it spans the sand-disc path and the entrance steps."""
    for sgn in (-1.0, 1.0):
        f.box("gate_pier", "stone", 60.0 + sgn * 260.0, 840.0, -2.0, 285.0, 70.0, 70.0)
        f.box("gate_pier_cap", "bulb_warm", 60.0 + sgn * 260.0, 840.0, 285.0, 293.0, 76.0, 76.0)
    f.box("gate_panel", "stone_light", 60.0, 840.0, 215.0, 285.0, 560.0, 22.0)
    f.box("gate_trim", "warm_glow", 60.0, 852.0, 211.0, 215.0, 520.0, 24.0)
    f.text("gate_name", "MUSCLE BEACH", 60.0, 854.0, 257.0, 32.0, (255, 226, 180))
    f.text("gate_sub", name, 60.0, 854.0, 230.0, 16.0, (230, 225, 210))
    log("  entrance sign spans the path (piers x -200/320, panel x 60)")
    bump("entrance signs")


# ------------------------------------------------------------------ one whole gym
def build_gym(clear, rng, name, spot, min_z):
    """One whole gym on its own Batch: plinth and sand, rig, lifting platform, dumbbells,
    kettlebells, bench, mats, juice bar, shade sails, water station, towel rail, planting, path,
    lanterns, festoon, entrance sign and the plinth steps. Raises on any builder error (the
    caller discards the gym)."""
    b = Batch()
    mn = spot["mn"]
    f = Frame(b, spot["cx"], spot["cy"], spot["mx"] + SAND_OVER, spot["yaw"])
    platform(b, f, mn)
    pull_up_rig(f, rng, 620.0, -450.0)
    lifting_platform(f, rng, -800.0, -430.0)
    dumbbell_rack(f, rng, 850.0, 250.0)
    kettlebell_row(f, rng, -440.0, 250.0)
    gym_bench(f, 250.0, 260.0)
    mat_area(f, rng, -950.0, 250.0)
    # a cream sail over the lifting platform and a teal sail over the rig (its lowest
    # corner clears the rig frame by about 15-20 cm)
    shade_sail(f, -1180.0, -380.0, -800.0, -100.0, 295.0, 255.0, 275.0, 310.0, mk="cream")
    shade_sail(f, 150.0, 1050.0, -800.0, -150.0, 370.0, 335.0, 320.0, 355.0, mk="teal")
    juice_bar(f, rng, name)
    entrance_sign(f, name)
    water_station(f, 1230.0, 0.0)
    towel_rack(f, 1230.0, -160.0)
    recovery_lounge(f, rng, 560.0, 600.0)
    outdoor_shower(f, 300.0, -820.0)
    # sand path: pale stone stepping discs down the middle from the entrance to the water edge
    discs = 0
    ly = 780.0
    while ly >= -780.0:
        f.cyl("path_disc", "stone_light", 0.0, ly, -2.0, 2.0, 68.0)
        discs += 1
        ly -= 220.0
    bump("path discs", discs)
    # lantern posts alternating along the path, on the sand
    for i, ly in enumerate((600.0, 200.0, -200.0, -600.0)):
        lantern_post(f, 160.0 if i % 2 else -160.0, ly, 0.0)
    # palms in beds at the seaward corners, shrub beds along the side plinth rims
    for lx, ly in ((-1250.0, -720.0), (1250.0, -720.0)):
        planter_bed(f, rng, lx, ly, 0.0, 260.0, 120.0)
        palm(f, rng, lx, ly, 40.0, rng.uniform(580.0, 700.0))
    for lx, ly, ya in ((-1340.0, 100.0, 90.0), (1340.0, 100.0, 90.0)):
        planter_bed(f, rng, lx, ly, 0.0, 360.0, 120.0, yaw=ya)
    # slim path lamps with warm heads either side of the court
    lamp_post(f, -1150.0, -420.0, light=True)
    lamp_post(f, 1150.0, -420.0, light=True)
    # festoon poles round the landward half and the strings between them
    corners = [(-1350.0, 340.0), (1350.0, 340.0), (1350.0, 780.0), (-1350.0, 780.0)]
    for lx, ly in corners:
        f.box("festoon_base", "dark_metal", lx, ly, -2.0, 10.0, 30.0, 30.0)
        f.cyl("festoon_pole", "black", lx, ly, 0.0, 330.0, 5.0)
        f.box("festoon_cap", "bulb_warm", lx, ly, 330.0, 338.0, 11.0, 11.0)
        bump("festoon poles")
    for i in range(len(corners)):
        a = corners[i]
        c = corners[(i + 1) % len(corners)]
        festoon(f, (a[0], a[1], 322.0), (c[0], c[1], 322.0))
    # warm lights over the gym floor, no shadows
    f.light("gym_light", 0.0, -300.0, 300.0, 1200.0, 2400.0)
    f.light("gym_light2", 0.0, 200.0, 260.0, 900.0, 2000.0)
    # steps down from the plinth at the entrance (landward) and the path end (seaward)
    step_flight(clear, f, 0.0, FP_LY1 + RIM, 0.0, 1.0, 360.0, min_z, f"{name} entrance steps")
    step_flight(clear, f, 0.0, FP_LY0 - RIM, 0.0, -1.0, 300.0, min_z, f"{name} water steps")
    bump("gyms")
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


def is_dry(label):
    """True when a traced hit names a surface a sand court may stand on (never water, a road, a
    roof or furniture)."""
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
            return None, f"water, roof, road or furniture under the plinth ({label})"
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
                return None, f"water, roof, road or furniture under the plinth ({label})"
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
    the footprint: seaward is local -ly (the side opposite the bar)."""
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
    """The first `want` accepted spots on the north pad's natural shore (yaw 180: bar landward
    to the south, water probed to the north), scanning south to north, west to east."""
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
            if any(math.hypot(cx - s["cx"], cy - s["cy"]) < 5000.0 for s in found):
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
            if any(math.hypot(cx - s["cx"], cy - s["cy"]) < 5000.0 for s in found):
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
            break        # one gym per block; move on so the gyms spread over the resort
    return found


def _ang_diff(a, b):
    d = (a - b) % 360.0
    return 360.0 - d if d > 180.0 else d


def find_far_spot(clear, tally):
    """The first accepted spot on the far coast's polar ring (angles outside the sea-channel
    sector, radii nearest the shore first; yaw = angle - 90 puts the bar landward and the water
    probe seaward toward the tower), or None."""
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
    # on dry land (beach_north_pad.py / beach_far_coast.py / par_hammock_groves.py precedent).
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

    # (name, spot, min_z for its step flights) in build order: north shore x2, resort x1, far coast x1
    plan = []
    tally = {}
    north = find_north_spots(clear, 2, tally)
    for spot in north:
        plan.append((NAMES[len(plan)], spot, MIN_DRY_Z))
    if len(north) < 2:
        log(f"north shore: {len(north)} of 2 gyms found")
    for k, v in tally.items():
        tally_all[k] = tally_all.get(k, 0) + v
    tally = {}
    resort = find_resort_spots(clear, 1, tally)
    for spot in resort:
        plan.append((NAMES[len(plan)], spot, None))
    if not resort:
        log("Lagoon Resort: no gym found")
    for k, v in tally.items():
        tally_all[k] = tally_all.get(k, 0) + v
    tally = {}
    far = find_far_spot(clear, tally)
    if far is not None:
        plan.append((NAMES[len(plan)], far, MIN_DRY_Z))
    else:
        log("far coast: no gym found")
    for k, v in tally.items():
        tally_all[k] = tally_all.get(k, 0) + v

    for name, spot, min_z in plan:
        rng = random.Random(4180 + len(built))
        # re-check the exact footprint now (earlier gyms' claims included) before building
        got, reason = try_spot(clear, spot["cx"], spot["cy"], spot["yaw"],
                               spot["max_range"], min_z, name)
        if got is None:
            log(f"skip {name}: spot no longer clear ({reason})")
            SKIPPED.append(name)
            continue
        try:
            built_batch = build_gym(clear, rng, name, spot, min_z)
        except Exception:
            log(f"builder failed for {name} (gym discarded, nothing merged)\n{traceback.format_exc()}")
            SKIPPED.append(name)
            continue
        master.merge(built_batch)
        claim_and_log(name, spot)
        log(f"  {name}: sand top z {spot['mx'] + SAND_OVER:.0f}, frame yaw {spot['yaw']:.0f}")
    master.flush()
    log(f"gyms built: {len(built)} ({', '.join(n for n, _ in built) or 'none'})")
    log(f"skipped: {len(SKIPPED)} ({', '.join(SKIPPED) or 'none'})")
    if tally_all:
        log("skip reasons: " + "; ".join(f"{k} ({v})" for k, v in sorted(tally_all.items())))
    for key in ("gyms", "plinth decks", "sand beds", "step flights", "rig posts", "rig frames",
                "pullup bars", "rings", "ring straps", "dip bars", "raise stations", "chalk bowls",
                "lifting platforms", "rack posts", "racked bars", "floor bars", "platform extras",
                "dumbbell racks", "dumbbell tiers", "dumbbells", "kettlebells", "benches", "mats",
                "mat blocks", "sail posts", "sail panels", "shade sails", "bar decks", "bar counters",
                "bar fins", "back bars", "bar jars", "blenders", "fruit bowls", "cup stacks",
                "canopy posts", "canopy slats", "bar signs", "bar lanterns", "stools", "kegs",
                "bar extras", "entrance signs", "water stations", "towels", "lounge chairs",
                "recovery lounges", "umbrellas", "showers", "palms", "planter beds",
                "path discs", "path lanterns", "festoon poles", "festoon spans", "festoon bulbs",
                "lamps", "signs", "lights"):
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
