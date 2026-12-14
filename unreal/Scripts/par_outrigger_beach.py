"""par_outrigger_beach (SWARM.md job 569, label prefix porx_, folder City/Paradise/OutriggerBeach):
Hawaii-style outrigger beach: outrigger canoes on the sand, a paddle hut, a lei stand, palms,
a shave-ice kiosk, tiki torches.

Job row, word for word: "Hawaii-style outrigger beach: outrigger canoes on the sand, a paddle
hut, a lei stand, palms, a shave-ice kiosk, tiki torches | `porx_` |
`City/Paradise/OutriggerBeach` |  | open"

Ryan (Dec 13, utopia rule, word for word): "We need to remember this needs to be utopia. Tons of
places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai + Vegas +
Miami + bougie Chicago + Rodeo drive + Hawaii paradise ... all loaded with places to hang out and
enjoy the ambiance of that place while talking to others. This is a virtual world!"

Governing rules (SWARM.md "Utopia nights out (550-569, Dec 13): add-only": "Same rules as
418-423: additions only, your own prefix and folder, `city_clear.Clearance` before every piece,
stand on `clear.ground(x, y)`, skip and log where that finds nothing usable. Invented names, no
people, no real brands, no browns on furniture, never Ryan's tower, never inside another job's
footprint, and keep clear of every earlier paradise and hangout job's pieces (read their prefixes
at run time). 551, 562 and 569 sit on sand only and never cut a beach from 318-323. ... Every
RULES.md pass holds (bug pass, cleanup pass, photoreal bar, cross-check by another AI family).
No final pass." The "City build-out" and "Outside cleanup" introductions govern too: additions
only, every spot checked with `Scripts/city_clear.py`, scripts only, one shared checkout, the
good-side look (whites, greys, glass, brushed and dark metal, no browns on furniture except the
weathered-timber and cream-thatch Hawaii theme the kayak and luau jobs already use), real
proportions, invented names only.)

Photoreal pass (job 612, pass_par_outrigger_beach, same prefix and folder, no new footprints:
every piece stays where the base script put it except the moves logged below): palms are the
real SM_ext_palm mesh and the bed shrubs the real SM_ext_shrub when they load; the kiosk stools,
the lounge-corner club chairs, the table drinks and the kiosk's syrup bottles are the real
SM_f9 / CEO kit meshes when they load (the old built pieces are the fallback; the rng draw order
is unchanged either way, so every later jittered piece lands where it landed before). Bug
fixes: the spare ama floats (hull_sand) lost their cast shadows to a substring test in the
shadow-key list -- the list is now an explicit set of material keys; the palm uplights stood
inside the planter soil (invisible) -- they now sit on the soil with a glow disc over them;
the kiosk's LED strip floated 2 cm in front of the counter fins -- it now touches the
counter-top underside. Look fixes: the canoe hull stood ~2 cm clear of its beach rollers -- the
rollers are taller now and touch the hull; the hull and ama sections are denser (13 and 10,
same footprints) so the curves read smooth; the planter-bed flowers were render-material blobs
-- they are flower-red blooms with gold centres now. Nothing hidden, still safe to re-run
(destroys only porx_* first).

What it builds: up to three Hawaii outrigger beaches (one on the north pad's natural shore, one
on the Lagoon Resort blocks, one on the far coast). Each beach is a level sand court 32.0 m x
18.0 m on a pale stone plinth whose top follows the traced ground (sand top 16 cm over the
highest traced point, plinth buried 100 cm under the lowest), pale-stone coping round the
plinth, and on the sand:
  - three outrigger canoes beached on timber rollers, staggered along the shore: a long
    tapered hull (segmented ellipsoid sections with a swept-up sheer, gunwale rails, four
    seat thwarts), two sloped crossbeams (aka) lashed to a smaller parallel float (ama) on the
    landward side, a steering paddle at the stern and a spare paddle leaning on the hull;
  - a paddle hut at the landward east end, front facing the canoes: timber posts and walls on
    a deck, a gabled cream-thatch roof on rafters with course battens and an eave fringe, an
    open counter with a stone top and brass rail, shelves of folded life vests, five paddles
    racked along the side wall and a lit invented-name fascia hung from the front beam;
  - a lei stand at the landward west end: stone counter, striped cream-and-teal awning on
    posts, garlands of coloured flowers hanging from the front beam, flower buckets on the
    counter and a back shelf of blooms, a lit sign;
  - a shave-ice kiosk landward centre: paver deck, slatted canopy on steel posts, stone
    counter with a warm LED strip and brass foot rail, a shave machine with a glass dome and
    a snow mound in the bowl, six syrup bottles, a cone stack, hanging lanterns, a lit sign
    and an A-frame menu board;
  - an ama rack (A-frames with rails holding three spare floats) and a paddle bin at the
    seaward west end, a lounge corner facing the water (two club chairs, a table with drinks,
    an umbrella), a beach rinse shower, palm planters with real-looking palms at the seaward
    corners and by the hut, a shrub bed along the west rim, tiki torches at the entrance, hut,
    lei stand and seaward corners (a few carrying a real warm light), a sand-disc path from
    the entrance sign to the water edge, and a
    stone entrance sign with a lit invented name. (The lei garlands hang from a rail under the
    lei stand's front beam, in front of its sign.)
All repeated parts are instanced (one actor per part+material, the par_muscle_beach.py /
par_luau_grounds.py Batch pattern); no engine-cube actors are spawned one by one and no
generated meshes are built (the photoreal pass adds the real kit meshes above, each with the
built piece as its fallback). Existing materials only, first choice first, every path checked
under unreal/Content/ on this branch; a missing one stops the run before anything is destroyed.

Where (found at run time, nothing guessed in advance): natural shorelines only, in three
systems, each searched with trace checks before a spot is accepted (par_muscle_beach.py's
search, reused under this job's prefix):
  1. the north pad's natural shore (job 226/319 ground: x -4250..8450, y 42500..51000), the
     beach's long axis along the shore, hut and stands landward (south), water probed within
     120 m to the north;
  2. the Lagoon Resort blocks (district_plan.theme_blocks("resort")), water probed within
     90 m in the frame's four directions (lagoon water);
  3. the far coast (tower_city_bay.coast()'s polar ring, radius 42-62 km, angles -44..184
     degrees outside the north-east channel sector city_ocean.py cut), hut landward, water
     probed within 120 m toward the tower.
A candidate is accepted only when every traced point under the plinth is a trusted dry surface,
level to 180-220 cm (per system), never water, a road, a roof or furniture, clear of the River
Walk keep-out (rw_keepout) at its centre and corners, never on a beach a beach-club job built
(the traced hit there is one of bchbx_/bchnx_/bchex_/bchfx_/bchcx_/bchrx_/hbcx_, so 318-323's
and 271's beaches are never cut: this job sits on sand only), and clear of every other job's
footprint (city_clear.Clearance.is_clear over the whole plinth). The north and far searches lie
inside city_clear's coarse WATER plan rectangles, so the Clearance is built with
allow_water=True (the beach_north_pad.py / beach_far_coast.py / par_muscle_beach.py precedent);
the dry traces, the level check and the water probes are what keep every piece out of the water
and on land. One beach per system, in order: north shore, resort, far coast; a system that
finds nothing is logged and skipped, and the run ends cleanly with what fit.

Safety: the only actors ever destroyed are porx_* from a previous run of this script
(destroyed after every material has loaded, so a missing asset leaves the old build intact).
Nothing existing is moved, hidden, re-materialled or deleted; nothing is hidden by this job.

Run in the live editor (PC session only):
    py "Scripts/par_outrigger_beach.py"
Log: par_outrigger_beach.txt next to this script. Safe to re-run (destroys only porx_* first).
Model: Muse Ember 1.1 Free (base script)
Pass model (job 612): Qwen4-35B-A3B-oQ4e-mtp (Quinn, Mac)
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

P = "porx_"
FOLDER = "City/Paradise/OutriggerBeach"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
RB = "/Game/City/RealBuildings/"
PL = "/Game/City/Plazas/"
PB = "/Game/Bay/ParkDetail/"
SG = "/Game/City/Signage/"
TR = "/Game/City/Traffic/"
FU = "/Game/City/Furniture/"
EX = "/Game/Materials/Exterior/"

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
    "darkmetal": [FU + "M_Furn_DarkMetal", SF + "MI_SF_BlackMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "glass_teal": ["/Game/Bay/MI_Bay_GlassTeal", SF + "MI_SF_Glass"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "warm_glow": [SG + "M_SGN_GlowWarm", RB + "M_RB_Lantern"],
    "flame": ["/Game/Materials/CEO/M_CEO_Flame", SG + "M_SGN_GlowWarm"],
    "cream": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "thatch": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "thatch_dark": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "timber": [RB + "M_RBT_Timber", SF + "MI_SF_IntWood"],
    "timber_light": [RB + "M_RBT_TimberLight", SF + "MI_SF_SoffitWood"],
    "deck": [SF + "MI_SF_Deck", RB + "M_RBT_Deck"],
    "teal": [LX + "M_Lifex_AwningTeal", LX + "M_Lifex_UmbCream"],
    "navy": [LX + "M_Lifex_UmbNavy", SF + "MI_SF_BlackMetal"],
    "cloth": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "wire": [LX + "M_Lifex_Wire", LX + "M_Lifex_Black"],
    "render": [RB + "M_RBT_Render", SF + "MI_SF_PaleStone"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "soil": [LX + "M_Lifex_Soil", PL + "M_PLZ_Soil"],
    "box_leaf": [PB + "MI_ParkX_Leaf_shrub_a", PB + "M_ParkX_HedgeCore"],
    "palm_bark": [EX + "M_Ext_PalmBark", LX + "M_Lifex_Bark"],
    "frond": [LX + "M_Lifex_LeafA", PB + "MI_ParkX_Leaf_plane"],
    "rope": [LX + "M_Lifex_Rattan", RB + "M_RBT_Timber"],
    "white": [FU + "M_Furn_White", PL + "M_PLZ_White"],
    "fruit_orange": [LX + "M_Lifex_FruitOrange", LX + "M_Lifex_FruitRed"],
    "fruit_green": [LX + "M_Lifex_FruitGreen", LX + "M_Lifex_FruitYellow"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "hull_navy": [TR + "M_Traf_Paint_navy", SF + "MI_SF_PaintNavy"],
    "hull_red": [TR + "M_Traf_Paint_red", TR + "M_Traf_Paint_rosso"],
    "hull_green": [TR + "M_Traf_Paint_green", TR + "M_Traf_Paint_verde"],
    "hull_cream": [TR + "M_Traf_Paint_perla", TR + "M_Traf_Paint_argento"],
    "hull_sand": [TR + "M_Traf_Paint_sand", TR + "M_Traf_Paint_champagne"],
    "vest_orange": [LX + "M_Lifex_FruitOrange", LX + "M_Lifex_AwningRed"],
    "vest_yellow": [LX + "M_Lifex_FruitYellow", LX + "M_Lifex_UmbCream"],
    "vest_red": [LX + "M_Lifex_FruitRed", LX + "M_Lifex_FlowerRed"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

# Real kit meshes for the photoreal pass (job 612): loaded before anything is destroyed, like
# the materials. A missing mesh is logged once here and its builder falls back to the built
# piece (par_luau_grounds.py's pattern). Paths verified under unreal/Content/ on this branch.
MESH_PATHS = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",           # pivot at the base, ~9.5 m at scale 1
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",         # ~1 m strap-leaf shrub, pivot at the soil
    "stool": "/Game/FurnitureHQ/bsl_floor9/SM_f9_stool_back",   # faces +x at yaw 0, pivot at the floor
    "lounge_chair": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_lounge_chair",  # faces +y at yaw 0
    "glass_wine": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_glass_wine",      # pivot at its base
    "bottle_wine": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_bottle_wine",
    "bottle_gin": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_bottle_gin",
    "bottle_champagne": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_bottle_champagne",
}
REAL = {}          # mesh key -> loaded StaticMesh (only the ones that exist)
PALM_H = [950.0]   # SM_ext_palm height at scale 1 (read from its bounds when it loads)

# Invented names only (never a real business). (beach name, paddle-hut name, shave-ice name)
# per beach, taken in order: north shore, resort, far coast.
NAMES = [
    ("MANU BAY", "KAI NUI", "SNOW PALM"),
    ("KAI LANI", "HALE KAI", "RAINBOW FALLS"),
    ("PUA MOANA", "MANU HOPE", "KONA SNOW"),
]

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
# it, hut and stands on the landward +ly side, water on the seaward -ly side): the sand bed and
# its free rim, nothing past these edges.
FP_LX0, FP_LX1 = -1700.0, 1700.0       # 34.0 m along the shore
FP_LY0, FP_LY1 = -1000.0, 1000.0       # 20.0 m across
FP_W = FP_LX1 - FP_LX0                 # 3400
FP_D = FP_LY1 - FP_LY0                 # 2000
SITE_H = 950.0         # build height claimed over a beach (palms top it)

SAND_LX, SAND_LY = 1600.0, 900.0       # sand bed half sizes: 32.0 m x 18.0 m

MAX_RANGE_NORTH = 200.0
MAX_RANGE_RESORT = 180.0
MAX_RANGE_FAR = 220.0

NORTH_X = (-4250.0, 8450.0)          # beach-centre candidate range on the north shore (yaw 180)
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


def load_real_meshes():
    """The photoreal kit meshes that exist (loaded before anything is destroyed, like the
    materials). A missing mesh is logged once here and its builder falls back to the built piece."""
    for key, path in MESH_PATHS.items():
        sm = unreal.load_asset(path) if eal.does_asset_exist(path) else None
        if sm is None:
            log(f"  note: real mesh {key} missing ({path}): built piece used instead")
            continue
        REAL[key] = sm
        if key == "palm":
            try:
                bb = sm.get_bounding_box()
                PALM_H[0] = max(bb.max.z - bb.min.z, 1.0)
            except Exception as e:  # noqa: BLE001
                log(f"  note: palm bounds not read ({e}); assuming {PALM_H[0]:.0f} cm")
    log(f"real meshes: {len(REAL)} of {len(MESH_PATHS)} loaded"
        + (f"; palm {PALM_H[0]:.0f} cm tall at scale 1" if "palm" in REAL else ""))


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
    a.set_actor_label(P + label)   # first: a failure below still leaves a porx_ actor to clean up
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
    if mat is not None:      # None keeps the mesh's own slot materials (the real kit meshes)
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM, or PIE aborts
    for _m in ([mat] if mat is not None else comp.get_materials()):   # Map Check: ISM use flagged on each base
        if _m is None:
            continue
        base = _m.get_base_material() if hasattr(_m, "get_base_material") else None
        if base is not None and base.get_path_name() not in _flagged:
            _flagged.add(base.get_path_name())
            try:
                mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
            except Exception as e:  # noqa: BLE001
                log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(transforms, False, True)
    return a


# Material keys whose pieces don't need cast shadows (Map Check: no shadows a light doesn't
# need). An explicit set of keys: the old substring test also caught "hull_sand", so the spare
# ama floats on the rack silently lost their shadows.
NO_SHADOW_MATS = {"sand", "warm_glow", "bulb_warm", "bulb_amber", "wire", "rope", "flame",
                  "flower_red", "flower_gold", "vest_orange", "vest_yellow", "vest_red"}


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights.
    flush() makes one ISM actor per queue. A beach builds into its own Batch, merged only if
    its spot checks out, so a failed beach leaves nothing behind."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is None:       # a real kit mesh keeps its own slot materials
            mk = "-"
        elif mk not in MATS:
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

    def mesh(self, label, mesh, mk, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        """One instance of a real kit mesh (its own size and pivot, scale factors about that pivot)."""
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        if min(sx, sy, sz) < 0.01:
            return
        self._put(label, mesh, mk, xform(x, y, z, yaw, pitch, roll, sx, sy, sz))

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
            shadow = mk not in NO_SHADOW_MATS
            ism_actor(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      None if mk == "-" else M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


_USED_LABELS = set()


def uniq(label):
    """A label that is unique in the run (a re-run destroys all porx_ actors first, so per-run is enough)."""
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

    def cone(self, label, mk, lx, ly, z0, z1, r, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, pitch, roll)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def mesh(self, label, mesh, mk, lx, ly, zc, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        """A real kit mesh at a local spot; zc is the mesh's own pivot height (usually its base)."""
        x, y = self.world(lx, ly)
        self.b.mesh(label, mesh, mk, x, y, self.oz + zc, self.yaw + yaw, pitch, roll, sx, sy, sz)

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
    """The beach's stone plinth under the whole footprint (top 12 cm under the frame's oz, the sand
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


# ------------------------------------------------------------------ planting and small pieces
def palm(f, rng, lx, ly, z0, h, uplight=True):
    """A palm: the real SM_ext_palm mesh scaled to h above the soil when it loads (the photoreal
    pass, job 612), else a slim ringed trunk with a slight lean and a full crown of drooping
    fronds. The rng draws are the same either way (lean, azimuth, then five per frond), so every
    later jittered piece lands where it landed with the built palm. The uplight ring stands on
    the planter soil (it stood inside the bed before, invisible) with a glow disc over it."""
    lean = rng.uniform(-4.0, 4.0)
    la = rng.uniform(0.0, 360.0)
    n = 14
    fronds = []
    for k in range(n):                        # each frond arches: a wide inner half, a narrower drooping outer half
        a = k * 360.0 / n + rng.uniform(-8.0, 8.0)
        ln = rng.uniform(320.0, 400.0)
        p = rng.uniform(-5.0, 30.0) if k % 3 == 0 else -rng.uniform(5.0, 30.0)
        p2 = p - rng.uniform(25.0, 40.0)
        rl = rng.uniform(-12.0, 12.0)
        fronds.append((a, ln, p, p2, rl))
    if uplight:
        f.cyl("palm_uplight", "bulb_warm", lx, ly, z0 + 4.0, z0 + 9.0, 18.0)
        f.ell("palm_uplight_glow", "warm_glow", lx, ly, z0 + 12.0, 22.0, 22.0, 6.0)
    if "palm" in REAL:                 # pivot at the base; bounds height set the scale at load
        s = h / PALM_H[0]
        f.mesh("palm", MESH_PATHS["palm"], None, lx, ly, z0, yaw=la, sx=s)
        bump("palms real")
        bump("palms")
        return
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
    for a, ln, p, p2, rl in fronds:
        l1 = l2 = ln * 0.52
        cx, cy = rel(x, y, a, math.cos(math.radians(p)) * l1 / 2.0, 0.0)
        f.boxc("palm_frond", "frond", cx, cy, top + 40.0 + math.sin(math.radians(p)) * l1 / 2.0, l1, 64.0, 4.0,
               yaw=a, pitch=p, roll=rl)
        ex = math.cos(math.radians(p)) * l1
        ez = top + 40.0 + math.sin(math.radians(p)) * l1
        cx, cy = rel(x, y, a, ex + math.cos(math.radians(p2)) * l2 / 2.0, 0.0)
        f.boxc("palm_frond", "frond", cx, cy, ez + math.sin(math.radians(p2)) * l2 / 2.0, l2, 40.0, 4.0,
               yaw=a, pitch=p2, roll=rl)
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
        jy = rng.uniform(-8.0, 8.0)          # the same draw either way (mesh or ellipsoid)
        if "shrub" in REAL:        # the real SM_ext_shrub on the soil, pivot at its base
            g.mesh("bed_shrub", MESH_PATHS["shrub"], None, x, jy, z0 + 44.0,
                   yaw=float((int(x * 3) + int(jy * 7)) % 360), sx=0.55)
        else:
            g.ell("bed_shrub", "box_leaf", x, jy, z0 + 72.0, 38.0, width * 0.36, 34.0)
        if i % 2 == 0:
            g.ell("bed_flower", "flower_red", x + 18.0, -width * 0.32, z0 + 50.0, 14.0, 12.0, 8.0)
            g.ell("bed_flower_heart", "flower_gold", x + 18.0, -width * 0.32, z0 + 56.0, 4.0, 4.0, 3.0)
    bump("planter beds")


def tiki_torch(f, lx, ly, h=215.0, light=False):
    """A tiki torch: dark base, bleached-bamboo shaft with brass bands, brass cup, flame and ember
    (par_luau_grounds.py's torch, reused under this job's prefix)."""
    f.cyl("torch_base", "dark_metal", lx, ly, -2.0, 5.0, 12.0)
    segs = 5
    lo, hi = 5.0, h - 60.0
    for k in range(segs):
        z0 = lo + (hi - lo) * k / segs
        z1 = lo + (hi - lo) * (k + 1) / segs
        f.cyl("torch_shaft", "thatch", lx, ly, z0, z1 - 2.0, 2.6)
        f.cyl("torch_band", "brass", lx, ly, z1 - 2.0, z1, 3.2)
    top = h - 60.0
    f.cyl("torch_cup", "brass", lx, ly, top, top + 12.0, 5.0)
    f.cone("torch_flame", "flame", lx, ly, top + 12.0, top + 50.0, 4.0)
    f.ell("torch_ember", "bulb_amber", lx, ly, top + 26.0, 2.5, 2.5, 8.0)
    if light:
        f.light("torch_light", lx, ly, top + 34.0, 170.0, 520.0, (255, 172, 96))
    bump("tiki torches")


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


def lounge_chair(f, lx, ly, yaw=0.0, z0=0.0):
    """An outdoor club chair on a base z0: the kit lounge chair mesh when it loads (it faces +y
    at yaw 0, so its mesh yaw is yaw - 90), else a built metal frame, cushion seat, leaning
    backrest and arms. Faces +lx in its own frame (yaw -90 faces the water at a yaw-0 site)."""
    if "lounge_chair" in REAL:      # kit mesh: pivot at the floor, faces +y at yaw 0
        f.mesh("lounge_chair", MESH_PATHS["lounge_chair"], None, lx, ly, z0, yaw=yaw - 90.0)
        bump("lounge chairs real")
        bump("lounge chairs")
        return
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


def canoe_paddle(f, lx, ly, z0, lean, yaw, axis="x"):
    """A single-blade canoe paddle (par_kayak_launches.py's paddle pattern): slim shaft leaning
    `lean` degrees along the rack (axis "x") or across it (axis "y"), flat blade at the foot,
    T grip at the top. The blade stands on z0."""
    bf = f.sub(lx, ly, yaw=yaw)
    ln = 150.0
    do = math.sin(math.radians(lean)) * ln / 2.0
    if axis == "x":
        bf.rod("paddle_shaft", "timber_light", do / 2.0, 0.0, z0 + ln / 2.0, ln, 2.2, pitch=lean)
        bf.box("paddle_grip", "timber", do, 0.0, z0 + ln - 4.0, z0 + ln + 4.0, 4.0, 16.0)
    else:
        bf.rod("paddle_shaft", "timber_light", 0.0, do / 2.0, z0 + ln / 2.0, ln, 2.2, roll=lean)
        bf.box("paddle_grip", "timber", 0.0, do, z0 + ln - 4.0, z0 + ln + 4.0, 4.0, 16.0)
    bf.box("paddle_blade", "timber", 0.0, 0.0, z0 + 2.0, z0 + 52.0, 3.0, 18.0)
    bump("paddles")


# ------------------------------------------------------------------ the canoes
def _hull_profile(t, r_max):
    """Radius of a canoe hull at fraction t along its length: pointed at both ends, full amidships."""
    return max(5.0, r_max * (math.sin(math.pi * min(0.98, max(0.02, t))) ** 0.55))


def ama_float(g, cx, cy, zc, length, r_max, mk):
    """A slender ama (outrigger float) along local x: tapered ellipsoid sections, pointed ends."""
    n = 10
    seg = length / n
    for i in range(n):
        t = (i + 0.5) / n
        r = _hull_profile(t, r_max)
        she = (abs(2.0 * t - 1.0) ** 3) * 6.0
        g.ell("ama", mk, cx - length / 2.0 + seg * (i + 0.5), cy, zc + she, seg * 0.62, r, r)
    bump("ama floats")


def outrigger_canoe(f, cx, cy, length, hull_mk, ama_mk="hull_cream"):
    """One outrigger canoe beached on the sand at (cx, cy), bow toward +lx, ama float on the
    landward (+ly) side: segmented tapered hull with a swept-up sheer on two timber rollers,
    gunwale rails following the hull's top edges, four seat thwarts, two sloped crossbeams
    (aka) lashed to the ama, a steering paddle at the stern and a spare leaning on the hull."""
    g = f.sub(cx, cy)
    r_max = 34.0
    zc = 60.0                     # hull centre height over the sand (rollers below)
    n = 13                        # denser sections than the base script's 11: the hull reads smooth
    seg = length / n
    pts_l, pts_r = [], []
    for i in range(n + 1):
        t = i / n
        r = _hull_profile(t, r_max)
        she = (abs(2.0 * t - 1.0) ** 3) * 22.0
        lx = -length / 2.0 + length * t
        z = zc + she + r * 0.45
        pts_l.append((lx, -r * 0.82, z))
        pts_r.append((lx, r * 0.82, z))
    for i in range(n):
        t = (i + 0.5) / n
        r = _hull_profile(t, r_max)
        she = (abs(2.0 * t - 1.0) ** 3) * 22.0
        g.ell("canoe_hull", hull_mk, -length / 2.0 + seg * (i + 0.5), 0.0, zc + she,
              seg * 0.62, r, r * 0.8)
    for pts in (pts_l, pts_r):    # gunwale rails along both top edges
        for a, b in zip(pts, pts[1:]):
            g.bar("canoe_gunwale", "timber", a[0], a[1], a[2], b[0], b[1], b[2], 3.5)
    for t in (0.30, 0.43, 0.56, 0.69):       # seat thwarts across the hull
        r = _hull_profile(t, r_max)
        she = (abs(2.0 * t - 1.0) ** 3) * 22.0
        lx = -length / 2.0 + length * t
        top = zc + she + r * 0.8 + 2.0
        g.box("canoe_seat", "timber_light", lx, 0.0, zc + she + r * 0.25, top, 22.0, r * 1.6)
    # timber beach rollers under the hull: taller than the base script's (the hull stood ~2 cm
    # clear of them), so they touch the hull's underside at the roller stations
    for sgn in (-1.0, 1.0):
        g.rod("canoe_roller", "timber", sgn * length * 0.25, 0.0, 21.0, 150.0, 20.0, roll=90.0)
    ama_y = 330.0
    for t in (0.30, 0.68):        # crossbeams sloping down from hull to ama, lashed at both ends
        lx = -length / 2.0 + length * t
        r = _hull_profile(t, r_max)
        she = (abs(2.0 * t - 1.0) ** 3) * 22.0
        g.bar("aka_beam", "timber", lx, -14.0, zc + she + r * 0.5, lx, ama_y, 30.0, 9.0)
        g.box("aka_lash_hull", "rope", lx, 16.0, zc + she + r * 0.3 - 4.0, zc + she + r * 0.3 + 14.0, 18.0, 20.0)
        g.box("aka_lash_ama", "rope", lx, ama_y, 20.0, 38.0, 18.0, 20.0)
    ama_float(g, 0.0, ama_y, 12.0, length * 0.62, 13.0, ama_mk)
    # steering paddle shipped aft, blade down on the sand beside the hull's wide quarter,
    # shaft resting on the gunwale
    canoe_paddle(g, -length * 0.30, -34.0, 0.0, 18.0, 0.0, axis="y")
    # a spare paddle leaning on the hull's seaward side amidships, shaft on the gunwale
    canoe_paddle(g, length * 0.08, -42.0, 0.0, 22.0, 0.0, axis="y")
    bump("outrigger canoes")
    bump("aka beams", 2)
    bump("canoe seats", 4)


def canoe_rack(f, cx, cy):
    """An A-frame rack at (cx, cy) holding three spare ama floats on two rail heights, with a
    paddle bin at its east end."""
    r = f.sub(cx, cy)
    for ax in (-260.0, 260.0):          # A-frames
        for sgn in (-1.0, 1.0):
            r.bar("rack_leg", "timber", ax, sgn * 58.0, 0.0, ax, sgn * 6.0, 192.0, 11.0)
        r.box("rack_apex", "timber", ax, 0.0, 186.0, 198.0, 14.0, 44.0)
        r.box("rack_cross", "timber", ax, 0.0, 58.0, 67.0, 12.0, 122.0)
    for rz in (70.0, 150.0):            # long rails the floats lie on
        for sgn in (-1.0, 1.0):
            r.box("rack_rail", "timber", 0.0, sgn * 55.0, rz - 4.0, rz + 4.0, 620.0, 10.0)
    # spare floats lie across the rails (axis along ly, turned 90 in their sub-frames), resting
    # on the rail tops (74 and 154) with a slight settle into the timber
    ama_float(r.sub(-150.0, 0.0, yaw=90.0), 0.0, 0.0, 85.0, 380.0, 13.0, "hull_sand")
    ama_float(r.sub(160.0, 0.0, yaw=90.0), 0.0, 0.0, 85.0, 380.0, 13.0, "hull_cream")
    ama_float(r.sub(0.0, 0.0, yaw=90.0), 0.0, 0.0, 165.0, 380.0, 13.0, "hull_red")
    r.box("paddle_bin", "timber", 380.0, 0.0, 0.0, 72.0, 70.0, 70.0)
    r.box("paddle_bin_rim", "darkmetal", 380.0, 0.0, 72.0, 78.0, 78.0, 78.0)
    for k in range(3):
        canoe_paddle(r, 368.0 + 12.0 * k, -12.0 + 12.0 * k, 30.0, 14.0, 90.0, axis="x")
    bump("canoe racks")


# ------------------------------------------------------------------ the three landward pieces
def thatch_roof(g, half_lx, half_ly, ridge_z, eave_z):
    """A gabled cream-thatch roof on rafters (par_luau_grounds.py's thatch roof, parameterised):
    ridge along lx at ridge_z, eave edges at ly +-half_ly at eave_z, sloped thatch planes with
    course battens, eave fringe strips and a ridge roll. Posts and beams are the caller's."""
    rise = ridge_z - eave_z
    ang = math.degrees(math.atan2(rise, half_ly))
    slp = math.hypot(half_ly, rise)
    off = 8.0 / math.cos(math.radians(ang))      # batten centre offset: panel half + batten half
    mid_z = (ridge_z + eave_z) / 2.0
    for s in (-1.0, 1.0):
        pf = g.sub(0.0, s * half_ly / 2.0, yaw=-90.0 * s, z=mid_z)
        pf.boxc("thatch_slope", "thatch", 0.0, 0.0, 0.0, slp, 2 * half_lx + 40.0, 12.0, pitch=ang)
        for bi, u in enumerate((-slp * 0.38, -slp * 0.19, 0.0, slp * 0.19, slp * 0.38)):
            pf.boxc("thatch_batten", "thatch" if bi % 2 == 0 else "thatch_dark",
                    u, 0.0, u * math.tan(math.radians(ang)) + off, 16.0, 2 * half_lx + 24.0, 4.0, pitch=ang)
        for rx in (-half_lx, -half_lx / 2.0, 0.0, half_lx / 2.0, half_lx):
            g.bar("roof_rafter", "dark_metal", rx, s * (half_ly - 8.0), eave_z - 10.0,
                  rx, s * 8.0, ridge_z - 10.0, 8.0)
        g.box("thatch_fringe", "thatch_dark", 0.0, s * (half_ly - 6.0), eave_z - 36.0, eave_z - 2.0,
              2 * half_lx + 24.0, 12.0)
    g.rod("roof_ridge", "thatch_dark", 0.0, 0.0, ridge_z - 3.0, 2 * half_lx + 60.0, 15.0, pitch=90.0)
    for ex in (-half_lx - 8.0, half_lx + 8.0):                   # gable rafters at the open ends
        for s in (-1.0, 1.0):
            g.bar("gable_rafter", "dark_metal", ex, s * (half_ly - 8.0), eave_z - 4.0,
                  ex, s * 4.0, ridge_z - 7.0, 9.0)
    bump("thatch roofs")


def paddle_hut(f, name):
    """The paddle hut at local (1200, 520), front facing the canoes (-ly): deck, timber posts,
    back and side walls, gabled thatch roof, open counter, vest shelves, paddles on the side
    wall and a lit name fascia."""
    deck_top = 6.0
    f.box("hut_deck", "deck", 1200.0, 520.0, -8.0, deck_top, 720.0, 520.0)
    h = f.sub(1200.0, 520.0, z=deck_top)
    for sx in (-330.0, 330.0):
        for sy in (-230.0, 230.0):
            h.box("hut_post", "timber", sx, sy, -6.0, 280.0, 16.0, 16.0)
            h.box("hut_foot", "darkmetal", sx, sy, -6.0, 6.0, 26.0, 26.0)
    h.box("hut_back", "timber_light", 0.0, 242.0, 0.0, 260.0, 700.0, 16.0)
    for sx in (-342.0, 342.0):
        h.box("hut_side", "timber_light", sx, 60.0, 0.0, 260.0, 16.0, 380.0)
    # counter across the open front with a stone top and brass rail
    h.box("hut_counter", "timber", 0.0, -190.0, 4.0, 100.0, 560.0, 60.0)
    h.box("hut_counter_top", "stone_white", 0.0, -190.0, 100.0, 107.0, 600.0, 90.0)
    h.box("hut_led", "warm_glow", 0.0, -232.0, 97.0, 100.0, 560.0, 3.0)
    h.rod("hut_rail", "brass", 0.0, -125.0, 30.0, 560.0, 3.0, pitch=90.0)
    for lx in (-200.0, 0.0, 200.0):
        h.bar("hut_rail_bracket", "brass", lx, -215.0, 28.0, lx, -125.0, 30.0, 2.2)
    h.light("hut_light", 0.0, -60.0, 240.0, 500.0, 1400.0)
    # shelves behind the counter with folded life vests in bright stacks
    for sz0, vm in ((140.0, "vest_orange"), (182.0, "vest_yellow"), (224.0, "vest_red")):
        h.box("hut_shelf", "timber", 0.0, 205.0, sz0 - 2.0, sz0 + 1.0, 560.0, 30.0)
        vx = -240.0
        i = 0
        while vx <= 240.0:
            h.box("folded_vest", vm, vx, 205.0, sz0 + 1.0, sz0 + 12.0, 52.0, 34.0)
            bump("folded vests")
            vx += 68.0
            i += 1
    # paddles racked on the east side wall, leaning along it
    for k in range(5):
        canoe_paddle(h, 360.0, -150.0 + 70.0 * k, 0.0, 10.0, 90.0, axis="x")
    # roof beams and the thatch gable (beams at z 280..294 on the posts; eaves overhang)
    for ly in (-230.0, 230.0):
        h.box("hut_beam", "timber", 0.0, ly, 280.0, 294.0, 756.0, 16.0)
    for lx in (-330.0, 330.0):
        h.box("hut_beam", "timber", lx, 0.0, 280.0, 294.0, 16.0, 476.0)
    thatch_roof(h, 360.0, 292.0, 372.0, 278.0)
    # lit fascia sign hung on the front beam face, facing the canoes (-ly)
    plen = min(640.0, max(320.0, len(name) * 30.0 * 0.72 + 90.0))
    h.box("hut_sign_panel", "dark_metal", 0.0, -242.0, 196.0, 260.0, plen, 6.0)
    for sx in (-plen / 2.0 + 40.0, plen / 2.0 - 40.0):
        h.box("hut_sign_strap", "dark_metal", sx, -242.0, 260.0, 282.0, 6.0, 10.0)
    h.box("hut_sign_trim", "warm_glow", 0.0, -246.0, 192.0, 196.0, plen - 20.0, 4.0)
    h.text("hut_sign", name, 0.0, -248.0, 238.0, 30.0, (255, 226, 180), yaw=180.0)
    h.text("hut_sub", "OUTRIGGER CANOES", 0.0, -248.0, 214.0, 13.0, (230, 225, 210), yaw=180.0)
    # menu board on a post on the sand west of the hut front, facing the canoes (-ly)
    f.box("hut_menu_leg", "darkmetal", 740.0, 240.0, 0.0, 120.0, 8.0, 8.0)
    f.box("hut_menu", "white", 740.0, 240.0, 120.0, 190.0, 90.0, 6.0)
    f.text("hut_menu_text", "PADDLE OUT", 740.0, 234.0, 172.0, 13.0, (60, 60, 60), yaw=180.0)
    f.text("hut_menu_text2", "6 SEAT  AMA", 740.0, 234.0, 152.0, 11.0, (60, 60, 60), yaw=180.0)
    bump("paddle huts")
    bump("hut signs")


def lei_stand(f, name):
    """The lei stand at local (-1300, 600), front facing the canoes (-ly): paver deck, posts,
    stone counter, striped awning, hanging flower garlands, flower buckets and a back shelf of
    blooms, lit sign."""
    f.box("lei_deck", "pavers", -1300.0, 600.0, -2.0, 4.0, 560.0, 420.0)
    l = f.sub(-1300.0, 600.0, z=4.0)
    for sx in (-240.0, 240.0):
        l.cyl("lei_post_front", "timber", sx, -170.0, -4.0, 205.0, 6.0)
        l.cyl("lei_post_back", "timber", sx, 170.0, -4.0, 330.0, 6.0)
    l.box("lei_beam_front", "timber", 0.0, -170.0, 198.0, 208.0, 520.0, 12.0)
    l.box("lei_beam_back", "timber", 0.0, 170.0, 323.0, 333.0, 520.0, 12.0)
    # striped awning sloping down toward the front, cream and teal slats on the beams
    ang = math.degrees(math.atan2(125.0, 340.0))
    awn_len = math.hypot(340.0, 125.0)
    for i in range(9):
        lx = -224.0 + i * 56.0
        l.boxc("lei_awning", "cream" if i % 2 == 0 else "teal", lx, 0.0, 265.0, 52.0, awn_len + 24.0, 3.0,
               roll=ang)
    # garland rail hung under the front beam on straps and arms, in front of the sign
    l.box("lei_garland_rail", "dark_metal", 0.0, -190.0, 142.0, 146.0, 520.0, 4.0)
    for gx in (-200.0, -100.0, 0.0, 100.0, 200.0):
        l.box("lei_rail_arm", "dark_metal", gx, -183.0, 192.0, 206.0, 3.0, 14.0)
        l.box("lei_rail_strap", "dark_metal", gx, -188.0, 146.0, 196.0, 3.0, 4.0)
    # counter with a stone top across the front
    l.box("lei_counter", "stone_light", 0.0, -150.0, 0.0, 95.0, 480.0, 55.0)
    l.box("lei_counter_top", "stone_white", 0.0, -150.0, 95.0, 102.0, 520.0, 85.0)
    # garlands hanging from the rail: strings of coloured flower balls
    garland_mks = ("flower_red", "flower_gold", "fruit_orange", "flower_red", "fruit_green", "cloth")
    for gx in (-200.0, -100.0, 0.0, 100.0, 200.0):
        l.cyl("lei_string", "wire", gx, -190.0, 100.0, 142.0, 0.9)
        for k in range(5):
            l.ell("lei_garland", garland_mks[(k + int(gx / 100.0)) % len(garland_mks)],
                  gx, -190.0, 108.0 + k * 7.0, 6.5, 6.5, 6.5)
        bump("lei garlands")
    # flower buckets on the counter and a bloom shelf at the back
    for bx, mk in ((-160.0, "flower_red"), (0.0, "flower_gold"), (160.0, "fruit_orange")):
        l.cyl("lei_bucket", "cream", bx, -150.0, 102.0, 126.0, 17.0)
        for dx, dy in ((-7.0, -5.0), (6.0, -6.0), (0.0, 7.0), (-2.0, 1.0)):
            l.ell("lei_bloom", mk, bx + dx, -150.0 + dy, 132.0, 9.0, 9.0, 8.0)
        bump("lei buckets")
    for sgn in (-1.0, 1.0):
        l.box("lei_shelf_post", "timber", sgn * 200.0, 150.0, 0.0, 170.0, 8.0, 8.0)
    for sz0 in (55.0, 115.0):
        l.box("lei_shelf", "timber_light", 0.0, 150.0, sz0, sz0 + 3.0, 430.0, 34.0)
        for i in range(6):
            mk = garland_mks[(i + int(sz0 / 55.0)) % len(garland_mks)]
            l.cyl("lei_pot", "cream", -175.0 + i * 70.0, 150.0, sz0 + 3.0, sz0 + 19.0, 13.0)
            l.ell("lei_pot_bloom", mk, -175.0 + i * 70.0, 150.0, sz0 + 26.0, 14.0, 14.0, 10.0)
            bump("lei pots")
    # lit sign on the front beam face (back embedded in the beam; top under the awning slats)
    l.box("lei_sign_panel", "dark_metal", 0.0, -178.0, 160.0, 200.0, 400.0, 6.0)
    l.box("lei_sign_trim", "warm_glow", 0.0, -182.0, 156.0, 160.0, 380.0, 4.0)
    l.text("lei_sign", "LEI STAND", 0.0, -184.0, 188.0, 24.0, (255, 226, 180), yaw=180.0)
    l.text("lei_sub", name, 0.0, -184.0, 172.0, 11.0, (230, 225, 210), yaw=180.0)
    l.light("lei_light", 0.0, -120.0, 180.0, 420.0, 1100.0)
    bump("lei stands")
    bump("lei signs")


def shave_ice_kiosk(f, name):
    """The shave-ice kiosk at local (100, 560), front facing the canoes (-ly): paver deck,
    slatted canopy on steel posts, stone counter, shave machine with a snow mound, syrup
    bottles, cone stack, hanging lanterns, lit sign and an A-frame menu board."""
    f.box("kiosk_deck", "pavers", 100.0, 560.0, -2.0, 4.0, 560.0, 400.0)
    k = f.sub(100.0, 560.0, z=4.0)
    for lx in (-260.0, 260.0):
        for ly in (-175.0, 175.0):
            k.cyl("kiosk_post", "dark_metal", lx, ly, -4.0, 268.0, 6.5)
            k.cyl("kiosk_post_band", "brass", lx, ly, 258.0, 268.0, 8.0)
            bump("kiosk posts")
    for ly in (-175.0, 175.0):
        k.box("kiosk_beam", "stone_white", 0.0, ly, 268.0, 282.0, 568.0, 14.0)
    for lx in (-260.0, 260.0):
        k.box("kiosk_beam", "stone_white", lx, 0.0, 268.0, 282.0, 14.0, 364.0)
    ly = -160.0
    while ly <= 160.0:
        k.box("kiosk_slat", "cream", 0.0, float(ly), 282.0, 288.0, 600.0, 48.0)
        bump("kiosk slats")
        ly += 82.0
    # counter across the front
    k.box("kiosk_plinth", "black", 0.0, -125.0, 0.0, 10.0, 500.0, 95.0)
    k.box("kiosk_base", "stone_light", 0.0, -120.0, 10.0, 98.0, 470.0, 85.0)
    k.box("kiosk_top", "stone_white", 0.0, -118.0, 98.0, 105.0, 520.0, 115.0)
    for lx in range(-220, 221, 22):
        k.box("kiosk_fin", "black", float(lx), -164.0, 14.0, 96.0, 9.0, 5.0)
        bump("kiosk fins")
    k.box("kiosk_led", "warm_glow", 0.0, -170.0, 95.0, 98.0, 470.0, 3.0)   # touches the counter-top underside (it floated below it before)
    k.rod("kiosk_rail", "brass", 0.0, -190.0, 28.0, 470.0, 3.0, pitch=90.0)
    for lx in (-180.0, 0.0, 180.0):
        k.bar("kiosk_rail_bracket", "brass", lx, -160.0, 26.0, lx, -190.0, 28.0, 2.2)
    k.light("kiosk_light", 0.0, -60.0, 230.0, 500.0, 1400.0)
    # back bench with the syrup bottle row
    k.box("kiosk_backbench", "dark_metal", 0.0, 150.0, 0.0, 90.0, 520.0, 55.0)
    k.box("kiosk_back_top", "stone_light", 0.0, 150.0, 90.0, 96.0, 540.0, 68.0)
    syrup_mks = ("flower_red", "glass_teal", "fruit_orange", "fruit_green", "cloth", "flower_gold")
    bottle_keys = ("bottle_wine", "bottle_gin", "bottle_champagne")
    for i in range(6):
        lx = -200.0 + i * 80.0
        bk = bottle_keys[i % 3]
        if bk in REAL:       # a real CEO bottle on the back-bench top (pivot at its base)
            k.mesh("syrup_bottle", MESH_PATHS[bk], None, lx, 150.0, 96.0,
                   yaw=float((i * 41) % 360), sx=0.9)
            bump("syrup bottles real")
        else:
            k.cyl("syrup_bottle", syrup_mks[i], lx, 150.0, 96.0, 122.0, 6.0)
            k.cyl("syrup_cap", "steel", lx, 150.0, 122.0, 128.0, 3.0)
        bump("syrup bottles")
    # the shave machine on the counter: steel body, glass dome, bowl with a snow mound
    k.box("shave_body", "steel", -120.0, -110.0, 105.0, 138.0, 48.0, 44.0)
    k.cyl("shave_dome_base", "dark_metal", -120.0, -110.0, 138.0, 144.0, 20.0)
    k.ell("shave_dome", "glass_teal", -120.0, -110.0, 152.0, 19.0, 19.0, 14.0)
    k.cyl("shave_bowl", "white", -120.0, -82.0, 105.0, 113.0, 17.0)
    k.ell("shave_snow", "cloth", -120.0, -82.0, 116.0, 14.0, 14.0, 9.0)
    k.ell("shave_syrup", "flower_red", -120.0, -82.0, 122.0, 9.0, 9.0, 4.0)
    bump("shave machines")
    # cone stack and cup stack on the counter
    for i in range(3):
        k.cyl("cone_stack", "cream", 60.0, -110.0, 105.0 + i * 13.0, 118.0 + i * 13.0, 13.0 - i * 1.5)
        bump("cone stacks")
    k.cyl("cup_stack", "white", 130.0, -110.0, 105.0, 127.0, 8.0)
    k.cyl("straw_jar", "glass_teal", 190.0, -110.0, 105.0, 125.0, 9.0)
    for k2 in range(5):
        k.bar("straw", "flower_red" if k2 % 2 else "cloth", 190.0, -110.0, 120.0,
              186.0 + k2 * 2.0, -114.0 + k2, 152.0, 1.2)
        bump("straws")
    # hanging lanterns under the front beam and the lit sign
    for lx in (-180.0, 0.0, 180.0):
        k.cyl("kiosk_lantern_wire", "wire", lx, -175.0, 232.0, 268.0, 0.8)
        k.ell("kiosk_lantern", "bulb_warm", lx, -175.0, 224.0, 6.0, 6.0, 8.0)
        bump("kiosk lanterns")
    plen = min(640.0, max(340.0, len(name) * 30.0 * 0.72 + 110.0))
    k.box("kiosk_sign_panel", "dark_metal", 0.0, -186.0, 216.0, 264.0, plen, 6.0)
    for sx in (-plen / 2.0 + 40.0, plen / 2.0 - 40.0):
        k.box("kiosk_sign_strap", "dark_metal", sx, -185.0, 264.0, 282.0, 6.0, 10.0)
    k.box("kiosk_sign_trim", "warm_glow", 0.0, -190.0, 212.0, 216.0, plen - 20.0, 4.0)
    k.text("kiosk_sign", name + " SHAVE ICE", 0.0, -193.0, 240.0, 26.0, (255, 226, 180), yaw=180.0)
    # double-sided menu board standing on the deck west of the counter, facing the canoes (-ly)
    mf = k.sub(-260.0, -150.0)
    for sgn in (-1.0, 1.0):
        mf.box("menu_panel", "dark_metal", 0.0, sgn * 10.0, 0.0, 88.0, 70.0, 2.0)
        mf.box("menu_rail_low", "steel", 0.0, sgn * 11.0, 0.0, 4.0, 76.0, 3.0)
        mf.box("menu_rail_top", "steel", 0.0, sgn * 11.0, 84.0, 88.0, 76.0, 3.0)
    mf.box("menu_cap", "steel", 0.0, 0.0, 88.0, 94.0, 74.0, 24.0)
    mf.text("menu_text", "SHAVE ICE", 0.0, -12.4, 62.0, 12.0, (255, 226, 180), yaw=180.0)
    mf.text("menu_text2", "MANGO - PLUM - RAINBOW", 0.0, -12.4, 44.0, 8.0, (230, 225, 210), yaw=180.0)
    bump("menu boards")
    # stools at the counter front, standing on the deck
    for lx in (-150.0, 0.0, 150.0):
        if "stool" in REAL:         # SM_f9_stool_back: faces +x at yaw 0, pivot at the floor;
            k.mesh("kstool", MESH_PATHS["stool"], None, lx, -175.0, 0.0, yaw=90.0)   # turned to the counter (+ly)
        else:
            k.cyl("kstool_base", "black", lx, -175.0, 0.0, 4.0, 26.0)
            k.cyl("kstool_post", "steel", lx, -175.0, 4.0, 68.0, 3.0)
            k.cyl("kstool_seat", "teal", lx, -175.0, 68.0, 76.0, 33.0)
        bump("kiosk stools")
    bump("shave-ice kiosks")
    bump("kiosk signs")


def lounge_corner(f, rng, lx, ly):
    """A water-facing lounge corner: paver pad, two club chairs facing the water (-ly in the
    site frame), a table with drinks, an umbrella and a rolled-towel basket."""
    f.box("lounge_pad", "pavers", lx, ly, 0.0, 4.0, 340.0, 300.0)
    f.box("lounge_pad_edge", "stone_light", lx, ly - 152.0, 0.0, 4.6, 340.0, 4.0)
    lounge_chair(f, lx - 70.0, ly, yaw=-90.0, z0=4.0)
    lounge_chair(f, lx + 70.0, ly, yaw=-90.0, z0=4.0)
    f.cyl("lounge_table_top", "table_top", lx, ly - 95.0, 48.0, 52.0, 34.0)
    f.cyl("lounge_table_stem", "black", lx, ly - 95.0, 7.0, 48.0, 3.0)
    f.cyl("lounge_table_foot", "black", lx, ly - 95.0, 4.0, 7.0, 24.0)
    for dx, mk in ((-12.0, "fruit_orange"), (12.0, "fruit_green")):
        if "glass_wine" in REAL:    # a real CEO wine glass on the table top (pivot at its base)
            f.mesh("drink_glass", MESH_PATHS["glass_wine"], None, lx + dx, ly - 95.0, 52.0)
        else:
            f.cyl("drink_glass", "glass_teal", lx + dx, ly - 95.0, 52.0, 64.0, 4.0)
            f.ell("drink", mk, lx + dx, ly - 95.0, 60.0, 3.4, 3.4, 4.0)
    umbrella(f, lx, ly + 80.0, "cream", z0=4.0)
    f.cyl("towel_basket", "cloth", lx + 120.0, ly + 100.0, 4.0, 34.0, 22.0)
    for i, mk in enumerate(("teal", "cloth", "navy")):
        f.box("basket_towel", mk, lx + 120.0, ly + 100.0, 34.0 + i * 4.0, 38.0 + i * 4.0, 26.0, 8.0)
    bump("lounge corners")


def entrance_sign(f, name):
    """The beach entrance: two stone piers on the plinth rim and a lit panel over the path,
    facing the landward arrival (+ly). Panel underside 215 cm over the sand top. Centred on
    the path axis (x 60) so it spans the sand-disc path and the entrance steps."""
    for sgn in (-1.0, 1.0):
        f.box("gate_pier", "stone", 60.0 + sgn * 260.0, 840.0, -2.0, 285.0, 70.0, 70.0)
        f.box("gate_pier_cap", "bulb_warm", 60.0 + sgn * 260.0, 840.0, 285.0, 293.0, 76.0, 76.0)
    f.box("gate_panel", "stone_light", 60.0, 840.0, 215.0, 285.0, 560.0, 22.0)
    f.box("gate_trim", "warm_glow", 60.0, 852.0, 211.0, 215.0, 520.0, 24.0)
    f.text("gate_name", "OUTRIGGER BEACH", 60.0, 854.0, 257.0, 32.0, (255, 226, 180))
    f.text("gate_sub", name, 60.0, 854.0, 230.0, 16.0, (230, 225, 210))
    festoon(f, (-200.0, 840.0, 258.0), (320.0, 840.0, 258.0), sag=26.0)
    log("  entrance sign spans the path (piers x -200/320, panel x 60)")
    bump("entrance signs")


# ------------------------------------------------------------------ one whole beach
def build_beach(clear, rng, names, spot, min_z):
    """One whole outrigger beach on its own Batch: plinth and sand, three canoes, paddle hut,
    lei stand, shave-ice kiosk, canoe rack, lounge corner, shower, palms, torches, path,
    signs and the plinth steps. Raises on any builder error (the caller discards the beach)."""
    beach_name, hut_name, shave_name = names
    b = Batch()
    mn = spot["mn"]
    f = Frame(b, spot["cx"], spot["cy"], spot["mx"] + SAND_OVER, spot["yaw"])
    platform(b, f, mn)
    # three canoes beached on the sand, staggered along the shore (ama landward)
    outrigger_canoe(f, -700.0, -580.0, 1150.0, "hull_navy")
    outrigger_canoe(f, 650.0, -120.0, 1150.0, "hull_red")
    outrigger_canoe(f, -650.0, 300.0, 1050.0, "hull_green")
    canoe_rack(f, -1250.0, -380.0)
    paddle_hut(f, hut_name)
    lei_stand(f, beach_name)
    shave_ice_kiosk(f, shave_name)
    entrance_sign(f, beach_name)
    lounge_corner(f, rng, 1300.0, -420.0)
    outdoor_shower(f, -850.0, 120.0)
    # sand path: pale stone stepping discs from the entrance down to the water edge
    discs = 0
    ly = 780.0
    while ly >= -780.0:
        f.cyl("path_disc", "stone_light", 0.0, ly, -2.0, 2.0, 68.0)
        discs += 1
        ly -= 220.0
    bump("path discs", discs)
    # tiki torches: entrance pair (lit), hut front pair, lei front pair, seaward corners
    tiki_torch(f, -500.0, 820.0, light=True)
    tiki_torch(f, 500.0, 820.0, light=True)
    tiki_torch(f, 800.0, 260.0)
    tiki_torch(f, 1580.0, 230.0)
    tiki_torch(f, -1580.0, 380.0)
    tiki_torch(f, -1020.0, 380.0)
    tiki_torch(f, -1450.0, -820.0)
    tiki_torch(f, 1450.0, -820.0)
    # palms in beds at the seaward corners and by the hut, a shrub bed along the west rim
    for lx, ly in ((-1400.0, -720.0), (1400.0, -720.0)):
        planter_bed(f, rng, lx, ly, 0.0, 260.0, 120.0)
        palm(f, rng, lx, ly, 40.0, rng.uniform(580.0, 700.0))
    planter_bed(f, rng, 1450.0, 150.0, 0.0, 260.0, 120.0)
    palm(f, rng, 1450.0, 150.0, 40.0, rng.uniform(580.0, 680.0))
    planter_bed(f, rng, -1500.0, 100.0, 0.0, 360.0, 120.0, yaw=90.0)
    # warm lights over the sand court, no shadows
    f.light("beach_light", 0.0, -300.0, 300.0, 1100.0, 2400.0)
    f.light("beach_light2", 0.0, 250.0, 260.0, 850.0, 2000.0)
    # steps down from the plinth at the entrance (landward) and the path end (seaward)
    step_flight(clear, f, 0.0, FP_LY1 + RIM, 0.0, 1.0, 360.0, min_z, f"{beach_name} entrance steps")
    step_flight(clear, f, 0.0, FP_LY0 - RIM, 0.0, -1.0, 300.0, min_z, f"{beach_name} water steps")
    bump("beaches")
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
    the footprint: seaward is local -ly (the side opposite the hut)."""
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
    """The first `want` accepted spots on the north pad's natural shore (yaw 180: hut landward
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
            break        # one beach per block; move on so the beaches spread over the resort
    return found


def _ang_diff(a, b):
    d = (a - b) % 360.0
    return 360.0 - d if d > 180.0 else d


def find_far_spot(clear, tally):
    """The first accepted spot on the far coast's polar ring (angles outside the sea-channel
    sector, radii nearest the shore first; yaw = angle - 90 puts the hut landward and the water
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
    load_real_meshes()          # the photoreal kit meshes, same rule: loaded before anything goes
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

    # (names, spot, min_z for its step flights) in build order: north shore x1, resort x1, far x1
    plan = []
    tally = {}
    north = find_north_spots(clear, 1, tally)
    for spot in north:
        plan.append((NAMES[len(plan)], spot, MIN_DRY_Z))
    if not north:
        log("north shore: no beach found")
    for k, v in tally.items():
        tally_all[k] = tally_all.get(k, 0) + v
    tally = {}
    resort = find_resort_spots(clear, 1, tally)
    for spot in resort:
        plan.append((NAMES[len(plan)], spot, None))
    if not resort:
        log("Lagoon Resort: no beach found")
    for k, v in tally.items():
        tally_all[k] = tally_all.get(k, 0) + v
    tally = {}
    far = find_far_spot(clear, tally)
    if far is not None:
        plan.append((NAMES[len(plan)], far, MIN_DRY_Z))
    else:
        log("far coast: no beach found")
    for k, v in tally.items():
        tally_all[k] = tally_all.get(k, 0) + v

    for names, spot, min_z in plan:
        rng = random.Random(5690 + len(built))
        # re-check the exact footprint now (earlier beaches' claims included) before building
        got, reason = try_spot(clear, spot["cx"], spot["cy"], spot["yaw"],
                               spot["max_range"], min_z, names[0])
        if got is None:
            log(f"skip {names[0]}: spot no longer clear ({reason})")
            SKIPPED.append(names[0])
            continue
        try:
            built_batch = build_beach(clear, rng, names, spot, min_z)
        except Exception:
            log(f"builder failed for {names[0]} (beach discarded, nothing merged)\n{traceback.format_exc()}")
            SKIPPED.append(names[0])
            continue
        master.merge(built_batch)
        claim_and_log(names[0], spot)
        log(f"  {names[0]}: sand top z {spot['mx'] + SAND_OVER:.0f}, frame yaw {spot['yaw']:.0f}")
    master.flush()
    log(f"beaches built: {len(built)} ({', '.join(n for n, _ in built) or 'none'})")
    log(f"skipped: {len(SKIPPED)} ({', '.join(SKIPPED) or 'none'})")
    if tally_all:
        log("skip reasons: " + "; ".join(f"{k} ({v})" for k, v in sorted(tally_all.items())))
    for key in sorted(COUNT):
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
