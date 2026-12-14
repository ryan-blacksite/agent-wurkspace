"""par_kite_beach (SWARM.md job 588, label prefix pkbx_, folder City/Paradise/KiteBeach):
A kite and windsurf beach on the far coast: rigging lawn, board racks, a gear shack, a beach bar, flags.

Job row 588, word for word: "A kite and windsurf beach on the far coast: rigging lawn,
board racks, a gear shack, a beach bar, flags | `pkbx_` | `City/Paradise/KiteBeach` |  | open"

Ryan (Dec 13, utopia rule, word for word): "We need to remember this needs to be utopia. Tons of
places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai + Vegas +
Miami + bougie Chicago + Rodeo drive + Hawaii paradise ... all loaded with places to hang out and
enjoy the ambiance of that place while talking to others. This is a virtual world!"

Governing rules (SWARM.md "More utopia (573-592, Dec 13): add-only"): additions only, your own
prefix and folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip
and log where that finds nothing usable. Invented names, no people, no real brands, no browns on
furniture, never Ryan's tower, never inside another job's footprint, clear of every earlier
hangout and paradise job's pieces. 588 goes on sand only. Every RULES.md pass holds. No final
pass. The "City build-out" and "Outside cleanup" introductions govern too: additions only, every
spot checked with `Scripts/city_clear.py`, scripts only, one shared checkout, the good-side look
(whites, greys, glass, brushed and dark metal, no browns; the cream thatch stays and the palms
are natural), real proportions, invented names only.

What it builds: one kite and windsurf beach on the far coast (the first accepted natural-sand
spot on tower_city_bay's polar coast ring, outside the north-east sea-channel sector). A level
sand court 32.0 m x 18.0 m on a pale stone plinth whose top follows the traced ground (sand top
16 cm over the highest traced point, plinth buried 100 cm under the lowest), pale-stone coping
round the plinth, and on the sand:
  - a rigging lawn landward centre: a grass-turf bed with white edge lines where three kites lie
    laid out (arced canopy segments in bright cloth, bridle lines to a control bar), a pump and a
    bench with folded kite bags;
  - a fourth kite flying from a sand anchor seaward: canopy arc at about 22 m with four tether
    lines down to a ground screw and a control bar on a post;
  - a kiteboard rack at the seaward west end (A-frames holding five twintip boards upright with
    foot straps) and a windsurf sail rack at the seaward east end (A-frames with four furled
    sails, masts and booms) plus one fully rigged demo windsurfer beside it;
  - a gear shack at the landward east end, front facing the lawn: paver deck, dark-metal frame,
    cream walls with a glazed display side, a gabled cream-thatch roof, an open counter with a
    stone top, a glass case and brass rail, lit shelves of folded kites, boards racked along the
    side wall and a lit invented-name fascia;
  - a beach bar at the landward west end, front facing the lawn: paver deck, slatted canopy on
    steel posts, stone counter with a warm LED strip and brass foot rail, a lit back-bar tower,
    taps, pendant lamps, hanging lanterns, stools and a lit sign;
  - eight tall flag poles with bright pennants (entrance pair, lawn corners, seaward corners),
    a windsock mast by the entrance showing the wind;
  - a water-facing lounge corner (two club chairs, a table with drinks, an umbrella), a beach
    rinse shower, palm planters with real palms, a shrub bed along the west rim, a
    stone entrance sign with a lit invented name spanning the stepping-disc path down to the
    water, and warm shadowless lights.
All repeated parts are instanced (one actor per part+material, the par_outrigger_beach.py /
par_muscle_beach.py Batch pattern); no engine-cube actors are spawned one by one. Existing
materials only, first choice first, every path checked under unreal/Content/ on this branch; a
missing one stops the run before anything is destroyed.

Where (found at run time, nothing guessed in advance): the far coast (tower_city_bay.coast()'s
polar ring, radius 42-62 km, angles -44..184 degrees outside the north-east channel sector
city_ocean.py cut), hut landward, water probed within 120 m toward the tower. A candidate is
accepted only when every traced point under the plinth is a trusted dry surface, level to
220 cm, never water, a road, a roof or furniture, clear of the River Walk keep-out (rw_keepout)
at its centre and corners, never on a beach a beach-club job built (the traced hit there is one
of bchbx_/bchnx_/bchex_/bchfx_/bchcx_/bchrx_/hbcx_, so 318-323's and 271's beaches are never cut:
this job sits on sand only), and clear of every other job's footprint
(city_clear.Clearance.is_clear over the whole plinth). The far search lies inside city_clear's
coarse WATER plan rectangles, so the Clearance is built with allow_water=True (the
beach_north_pad.py / beach_far_coast.py / par_muscle_beach.py / par_outrigger_beach.py
precedent); the dry traces, the level check and the water probes are what keep every piece out
of the water and on land. The first accepted spot is built; when nothing fits the run ends
cleanly with nothing built.

Safety: the only actors ever destroyed are pkbx_* from a previous run of this script
(destroyed after every material has loaded, so a missing asset leaves the old build intact).
Nothing existing is moved, hidden, re-materialled or deleted; nothing is hidden by this job.

Photoreal pass (job 625, pass_par_kite_beach, SubQ Savant 1.4 Free; same prefix, folder and
placements: every piece stays where the base script put it except the moves logged below):
- Real project meshes where the kit has them: the palms are SM_ext_palm and the bed shrubs
  SM_ext_shrub (their own materials; the built palm and shrub stay as the fallback and the rng
  draw order is unchanged either way), the rack boards are SM_Hbcx_Board, the festoon and
  lantern bulbs SM_Hbcx_Bulb, the bar stools and the lounge table SM_Hbcx_Disc / Post, the path
  discs SM_Hbcx_Disc, and a SM_Hbcx_SignPanel sits behind each lit name.
- Bugs: the beach-bar menu board stood inside the bar counter (its 70 cm panel filled the
  counter's own volume); it now stands on the sand east of the bar deck. The entrance gate's
  east pier cut 5 cm into the gear-shack deck; the gate now stands 12 cm further landward. The
  gate name panel ran 55 cm into each pier; it now spans the opening. The thatch battens used
  tan instead of sin for their height along the slope, so they floated off the roof up to 3 cm
  toward the ridge; they now sit on it. The furled sails hung 3.6 cm over their rails; they rest
  on them. The shack's brass foot rail ran through the counter to its back face; it is now 18 cm
  in front of the counter face, and the boards hung on the east wall (they faced the wrong way
  and cut 9 cm into it); they now face the room. The bar stools sat inside the counter base; the
  deck grew 60 cm seaward and the stools moved 30 cm out onto it.
- Look: no brown furniture - the shack and rack timber is cream render, dark metal and pale
  stone now (the thatch stays cream, the palms stay natural). The shack gets a glazed west
  display wall with mullions, a glass counter case, a lit back shelf and a roof ridge cap. The
  bar gets a lit back-bar shelf with bottles and glasses, taps, pendant lamps and a glass sign
  panel. The kites get struts and tails. The sand gets wind ridges, shells and dune grass.

Run in the live editor (PC session only):
    py "Scripts/par_kite_beach.py"
Log: par_kite_beach.txt next to this script. Safe to re-run (destroys only pkbx_* first).
Model: SubQ Savant 1.4 Free (photoreal pass, job 625; base script by Muse Spark 1.3)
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
import rw_keepout as RWK  # noqa: E402 -- import-safe: defines rw_keepout(), audits only as __main__

P = "pkbx_"
FOLDER = "City/Paradise/KiteBeach"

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
    "grass": [PB + "MI_ParkX_Grass"],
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
    "cream": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "thatch": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "thatch_dark": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "teal": [LX + "M_Lifex_AwningTeal", LX + "M_Lifex_UmbCream"],
    "navy": [LX + "M_Lifex_UmbNavy", SF + "MI_SF_BlackMetal"],
    "coral": [LX + "M_Lifex_AwningRed", LX + "M_Lifex_FruitRed"],
    "gold": [LX + "M_Lifex_FruitYellow", LX + "M_Lifex_UmbCream"],
    "cloth": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "wire": [LX + "M_Lifex_Wire", LX + "M_Lifex_Black"],
    "render": [RB + "M_RBT_Render", SF + "MI_SF_PaleStone"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "soil": [LX + "M_Lifex_Soil", PL + "M_PLZ_Soil"],
    "box_leaf": [PB + "MI_ParkX_Leaf_shrub_a", PL + "M_PLZ_Shrub"],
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
    "kite_coral": [LX + "M_Lifex_FruitRed", LX + "M_Lifex_AwningRed"],
    "kite_teal": [LX + "M_Lifex_AwningTeal", LX + "M_Lifex_UmbCream"],
    "kite_gold": [LX + "M_Lifex_FruitYellow", LX + "M_Lifex_UmbCream"],
    "vest_orange": [LX + "M_Lifex_FruitOrange", LX + "M_Lifex_AwningRed"],
    "vest_yellow": [LX + "M_Lifex_FruitYellow", LX + "M_Lifex_UmbCream"],
    "vest_red": [LX + "M_Lifex_FruitRed", LX + "M_Lifex_FlowerRed"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

# Real project meshes, loaded only when they exist (every path checked under unreal/Content/
# on this branch): the palm and shrub are the Exterior props, the rest the beach-club kit.
MESH_PATHS = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",                  # pivot at the base, ~9.5 m at scale 1
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",                # ~1 m strap-leaf shrub, pivot at the soil
    "board": "/Game/City/Hangout/BeachClub/SM_Hbcx_Board",       # 4 x 28 x 150 cm, centred
    "bulb": "/Game/City/Hangout/BeachClub/SM_Hbcx_Bulb",         # ~6 cm round bulb, centred
    "disc": "/Game/City/Hangout/BeachClub/SM_Hbcx_Disc",         # r 46 cm, 7 cm tall, pivot at its base
    "post": "/Game/City/Hangout/BeachClub/SM_Hbcx_Post",         # 100 cm tall, pivot at its base
    "sign": "/Game/City/Hangout/BeachClub/SM_Hbcx_SignPanel",    # 4 x 500 x 35 cm, centred
}
REAL = {}          # mesh key -> loaded StaticMesh (only the ones that exist)
PALM_H = [950.0]   # SM_ext_palm height at scale 1 (read from its bounds when it loads)

# Invented names only (never a real business).
BEACH_NAME = "TRADEWINDS"
SHACK_NAME = "RIG AND RIDE"
BAR_NAME = "CROSSWINDS BAR"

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

# Site footprint in the local frame (origin at the sand-bed centre, lx along the shore, ly
# across it, shack/bar/lawn on the landward +ly side, water on the seaward -ly side): the sand
# bed and its free rim, nothing past these edges.
FP_LX0, FP_LX1 = -1700.0, 1700.0       # 34.0 m along the shore
FP_LY0, FP_LY1 = -1000.0, 1000.0       # 20.0 m across
FP_W = FP_LX1 - FP_LX0                 # 3400
FP_D = FP_LY1 - FP_LY0                 # 2000
SITE_H = 2600.0        # build height claimed over a beach (the flying kite tops it)

SAND_LX, SAND_LY = 1600.0, 900.0       # sand bed half sizes: 32.0 m x 18.0 m

MAX_RANGE_FAR = 220.0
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


def load_meshes():
    """Real kit meshes, only the ones that exist on this branch; a missing one is logged and its
    builder falls back to the built piece. Never stops the run."""
    for key, path in MESH_PATHS.items():
        if not eal.does_asset_exist(path):
            log(f"mesh {key}: {path} missing, using the built piece")
            continue
        sm = unreal.load_asset(path)
        if sm is None:
            log(f"mesh {key}: {path} did not load, using the built piece")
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
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent).
    mat None keeps the mesh's own materials (a real kit prop)."""
    sm = unreal.load_asset(mesh)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a pkbx_ actor to clean up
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
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM, or PIE aborts
    base = mat.get_base_material() if mat is not None and hasattr(mat, "get_base_material") else None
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
             "flame", "flower", "syrup", "snow", "vest", "glass")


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

    def mesh(self, label, mesh, mk, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        """One instance of a real kit mesh (its own size and pivot, scale factors about that pivot)."""
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        if min(sx, sy, sz) < 0.01:
            return
        self._put(label, mesh, mk, xform(x, y, z, yaw, pitch, roll, sx, sy, sz))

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
            shadow = mk != "-" and not any(w in mk for w in NO_SHADOW)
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
    """A label that is unique in the run (a re-run destroys all pkbx_ actors first, so per-run is enough)."""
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

    def mesh(self, label, mesh, mk, lx, ly, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        """A real kit mesh at (lx, ly, z); z is the mesh pivot height, not a bottom."""
        x, y = self.world(lx, ly)
        self.b.mesh(label, mesh, mk, x, y, self.oz + z, self.yaw + yaw, pitch, roll, sx, sy, sz)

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
    """A tall palm: the real SM_ext_palm mesh scaled to h above the soil when it loads, else a slim
    ringed trunk with a slight lean and a full crown of drooping fronds, plus an uplight at its
    foot. The rng draws are the same either way (lean, azimuth, then five per frond), so every
    later jittered piece lands where it landed with the built palm."""
    lean = rng.uniform(-4.0, 4.0)
    la = rng.uniform(0.0, 360.0)
    fronds = []
    n = 14
    for k in range(n):
        a = k * 360.0 / n + rng.uniform(-8.0, 8.0)
        ln = rng.uniform(320.0, 400.0)
        p = rng.uniform(-5.0, 30.0) if k % 3 == 0 else -rng.uniform(5.0, 30.0)
        p2 = p - rng.uniform(25.0, 40.0)
        rl = rng.uniform(-12.0, 12.0)
        fronds.append((a, ln, p, p2, rl))
    if uplight:
        f.cyl("palm_uplight", "bulb_warm", lx, ly, z0 + 8.0, z0 + 13.0, 18.0)
        f.ell("palm_uplight_glow", "warm_glow", lx, ly, z0 + 18.0, 24.0, 24.0, 5.0)
    if "palm" in REAL:                 # pivot at the base; bounds height set the scale at load
        f.mesh("palm", MESH_PATHS["palm"], None, lx, ly, z0, yaw=la, sx=h / PALM_H[0])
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
    f.ell("palm_head", "frond", x, y, top + 20.0, 34.0, 34.0, 55.0)
    for (a, ln, p, p2, rl) in fronds:          # each frond arches: a wide inner half, a narrower drooping outer half
        l1, l2 = ln * 0.52, ln * 0.52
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
    for sy in (-1.0, 1.0):                    # a cope ring, not a slab: the soil stays open inside
        g.box("bed_cope", "stone_white", 0.0, sy * width / 2.0, z0 + 45.0, z0 + 49.0, length + 8.0, 8.0)
    for sx in (-1.0, 1.0):
        g.box("bed_cope", "stone_white", sx * length / 2.0, 0.0, z0 + 45.0, z0 + 49.0, 8.0, width - 8.0)
    g.box("bed_soil", "soil", 0.0, 0.0, z0 + 40.0, z0 + 46.0, length - 16.0, width - 16.0)
    n = max(2, int(length / 70.0))
    for i in range(n):
        x = -length / 2.0 + 35.0 + (length - 70.0) * i / max(1, n - 1)
        jy = rng.uniform(-8.0, 8.0)            # the same draw either way (mesh or ellipsoid)
        if "shrub" in REAL:                   # the real SM_ext_shrub on the soil, pivot at its base
            g.mesh("bed_shrub", MESH_PATHS["shrub"], None, x, jy, z0 + 46.0,
                   yaw=float((int(x * 3) + int(jy * 7)) % 360), sx=0.55)
        else:
            g.ell("bed_shrub", "box_leaf", x, jy, z0 + 74.0, 38.0, width * 0.36, 34.0)
        if i % 2 == 0:
            g.ell("bed_flower", "flower_red", x + 18.0, -width * 0.32, z0 + 52.0, 14.0, 12.0, 8.0)
            g.ell("bed_flower_centre", "flower_gold", x + 18.0, -width * 0.32 - 9.0, z0 + 52.0, 6.0, 5.0, 5.0)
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
                math.hypot(hl, dz), 1.0, 1.0, math.degrees(math.atan2(dy, dx)),
                -math.degrees(math.atan2(dz, hl)))
        bump("festoon spans")
    for i, p in enumerate(pts[1:-1]):
        f.b.cyl("festoon_holder", "black", p[0], p[1], p[2] - 2.75, 4.5, 1.5)
        if "bulb" in REAL:                    # the real kit bulb, pivot at its centre
            f.b.mesh("festoon_bulb", MESH_PATHS["bulb"], "bulb_warm" if i % 3 else "bulb_amber",
                     p[0], p[1], p[2] - 9.0, sx=0.85)
        else:
            f.b.ell("festoon_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 9.0, 4.0, 4.0, 5.5)
        bump("festoon bulbs")


def lounge_chair(f, lx, ly, yaw=0.0, z0=0.0):
    """An outdoor club chair on a base z0: metal frame, cushion seat, leaning backrest, arms.
    Faces +lx in its own frame (yaw -90 faces the water at a yaw-0 site)."""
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


def flag_pole(f, lx, ly, mk, h=880.0):
    """A tall flag pole: dark foot, tapered steel mast, brass truck and finial, and a bright
    pennant flying from the top (two thin cloth panels in a V, rippling downwind toward -lx)."""
    f.cyl("flag_foot", "dark_metal", lx, ly, -2.0, 8.0, 22.0)
    segs = 4
    for k in range(segs):
        z0 = 8.0 + (h - 60.0 - 8.0) * k / segs
        z1 = 8.0 + (h - 60.0 - 8.0) * (k + 1) / segs
        f.cyl("flag_mast", "steel", lx, ly, z0, z1, 7.0 - k * 1.0)
    top = h - 60.0
    f.cyl("flag_truck", "brass", lx, ly, top, top + 10.0, 8.0)
    f.ell("flag_finial", "brass", lx, ly, top + 18.0, 7.0, 7.0, 10.0)
    g = f.sub(lx, ly, z=top - 6.0)
    g.bar("flag_hoist", "wire", 0.0, 0.0, -44.0, 0.0, 0.0, 6.0, 1.0)
    for sgn in (-1.0, 1.0):       # pennant: two thin panels streaming downwind
        g.boxc("flag_pennant", mk, -105.0, sgn * 7.0, -30.0, 200.0, 3.0, 26.0, yaw=sgn * 7.0, pitch=4.0)
    g.boxc("flag_pennant_tip", mk, -215.0, 0.0, -26.0, 30.0, 12.0, 12.0)
    bump("flag poles")


def windsock_mast(f, lx, ly):
    """A windsock mast by the entrance: steel mast, a swivel arm, and an orange-and-cream sock
    (stacked tapering cylinders) pointing downwind, lit at night."""
    h = 760.0
    f.cyl("sock_foot", "dark_metal", lx, ly, -2.0, 8.0, 24.0)
    f.cyl("sock_mast", "steel", lx, ly, 8.0, h, 7.0)
    f.ell("sock_finial", "brass", lx, ly, h + 12.0, 7.0, 7.0, 10.0)
    g = f.sub(lx, ly, z=h - 10.0)
    g.rod("sock_arm", "steel", -30.0, 0.0, 0.0, 100.0, 3.0, pitch=90.0)
    g.rod("sock_ring", "dark_metal", -80.0, 0.0, 0.0, 14.0, 20.0, pitch=90.0)
    for i, mk in enumerate(("vest_orange", "cloth", "vest_orange", "cloth")):
        r0 = 19.0 - i * 4.0
        g.rod("sock_panel", mk, -80.0 - 55.0 - i * 105.0, 0.0, 0.0, 105.0, r0, pitch=90.0)
    g.ell("sock_tail", "vest_orange", -508.0, 0.0, 0.0, 8.0, 8.0, 6.0)
    f.light("sock_light", lx, ly, h - 60.0, 200.0, 700.0, (255, 205, 150))
    bump("windsock masts")


# ------------------------------------------------------------------ kites, boards, sails
def kite_arc(f, cx, cy, yaw, span, cloth_mks, z0=0.0, flying_z=None):
    """A laid-out (or flying) power kite: five flattened canopy segments along a C-arc, a
    swollen leading edge per segment, four bridle lines converging to a control bar. When
    flying_z is given the arc floats at that height and the lines run down to a bar at z0."""
    g = f.sub(cx, cy, yaw, z0 if flying_z is None else flying_z)
    r = span / 2.4
    n = 5
    tips = []
    for i in range(n):
        t = -1.0 + 2.0 * i / (n - 1)          # -1 .. 1 across the arc
        ang = t * 62.0
        lx = math.sin(math.radians(ang)) * r
        ly = (1.0 - math.cos(math.radians(ang))) * r * 0.9 - r * 0.35
        seg_yaw = -ang
        mk = cloth_mks[i % len(cloth_mks)]
        g.boxc("kite_canopy", mk, lx, ly, 14.0, span / n * 1.04, 120.0, 7.0, yaw=seg_yaw)
        g.boxc("kite_leading", mk, lx, ly, 22.0, span / n * 1.0, 16.0, 14.0, yaw=seg_yaw)
        g.boxc("kite_rib", "white", lx, ly, 12.0, 3.0, 112.0, 4.0, yaw=seg_yaw)
        if i in (0, n - 1):
            tips.append((lx, ly))
    # bridle lines from the two wingtips and two mid points down/back to the control bar
    feet = [(tips[0][0], tips[0][1]), (tips[1][0], tips[1][1]),
            (-span * 0.18, -r * 0.42), (span * 0.18, -r * 0.42)]
    bar_y = -r * 1.05
    for i, (fx, fy) in enumerate(feet):
        g.bar("kite_bridle", "wire", fx, fy, 12.0, -span * 0.28 + i * span * 0.19, bar_y, 26.0, 1.0)
    g.rod("kite_bar", "black", 0.0, bar_y, 26.0, 56.0, 2.6, pitch=90.0)
    for sgn in (-1.0, 1.0):
        g.box("kite_bar_end", "kite_coral", sgn * 28.0, bar_y, 22.0, 30.0, 5.0, 5.0)
    if flying_z is None:
        bump("laid-out kites")
    else:
        # four straight tether lines from the bar down to the sand anchor post below it
        drop = flying_z - z0
        for sgn in (-1.0, 1.0):
            g.bar("kite_tether", "wire", sgn * 24.0, bar_y, 24.0,
                  sgn * 24.0, bar_y, -drop + 60.0, 1.2)
        # a long ribbon tail from the canopy's trailing edge, swaying down between the lines
        for j in range(8):
            g.boxc("kite_tail", cloth_mks[j % 2], math.sin(j * 1.3) * 26.0,
                   -r * 0.35 - 40.0 - j * 10.0, 6.0 - 160.0 * (j + 1),
                   26.0, 3.0, 172.0, yaw=9.0 * math.sin(j))
        bump("flying kites")


def pump_and_bench(f, lx, ly, yaw=0.0):
    """A bench with folded kite bags and a pump beside the rigging lawn, standing on the turf."""
    g = f.sub(lx, ly, yaw, 10.0)
    g.box("bench_top", "stone_light", 0.0, 0.0, 44.0, 50.0, 220.0, 60.0)
    g.box("bench_edge", "stone_white", 0.0, 0.0, 50.0, 52.0, 224.0, 64.0)
    for sx in (-90.0, 90.0):
        g.box("bench_leg", "darkmetal", sx, 0.0, 0.0, 44.0, 10.0, 54.0)
    for i, mk in enumerate(("kite_teal", "kite_coral", "kite_gold")):
        g.box("kite_bag", mk, -60.0 + i * 60.0, 0.0, 52.0, 80.0, 52.0, 44.0)
        g.box("kite_bag_strap", "black", -60.0 + i * 60.0, 0.0, 80.0, 84.0, 40.0, 6.0)
    bump("kite bags", 3)
    # the pump: foot plate, tall cylinder body, T handle, hose to a half-pumped kite edge
    p = g.sub(170.0, 0.0)
    p.box("pump_foot", "dark_metal", 0.0, 0.0, 0.0, 4.0, 60.0, 30.0)
    p.cyl("pump_body", "steel", 0.0, 0.0, 4.0, 78.0, 7.0)
    p.rod("pump_handle", "black", 0.0, 0.0, 84.0, 56.0, 2.6, pitch=90.0)
    p.bar("pump_hose", "black", 20.0, 0.0, 10.0, 90.0, 30.0, 4.0, 2.0)
    bump("pumps")


def kiteboard(g, lx, ly, z0, mk, straps_mk="black", face_x=False):
    """One twintip kiteboard standing on z0: the real chamfered kit board when it loads (else a
    vertical board with an upturned top tip) and two foot straps on its face (+y by default,
    +x with face_x, for a board hung on an east wall)."""
    if "board" in REAL:               # 4 x 28 x 150 cm centred: 132 tall and 34 wide here
        g.mesh("board_deck", MESH_PATHS["board"], mk, lx, ly, z0 + 66.0,
               yaw=0.0 if face_x else 90.0, sx=1.0, sy=34.0 / 28.0, sz=132.0 / 150.0)
    elif face_x:
        g.box("board_deck", mk, lx, ly, z0, z0 + 132.0, 5.0, 34.0)
        g.box("board_tip", mk, lx, ly, z0 + 132.0, z0 + 148.0, 5.0, 30.0, pitch=24.0)
    else:
        g.box("board_deck", mk, lx, ly, z0, z0 + 132.0, 34.0, 5.0)
        g.box("board_tip", mk, lx, ly, z0 + 132.0, z0 + 148.0, 30.0, 5.0, pitch=24.0)
    for pz in (45.0, 87.0):
        fx, fy = (-4.0, 0.0) if face_x else (0.0, 4.0)
        g.box("board_pad", straps_mk, lx + fx, ly + fy, z0 + pz, z0 + pz + 24.0,
              3.0 if face_x else 24.0, 24.0 if face_x else 3.0)
        g.box("board_strap", straps_mk, lx + 2.0 * fx, ly + 2.0 * fy, z0 + pz + 2.0, z0 + pz + 26.0,
              3.0 if face_x else 20.0, 20.0 if face_x else 3.0)
    bump("kiteboards")


def board_rack(f, cx, cy, yaw=0.0):
    """A post-and-rail rack holding five twintip kiteboards upright, with a rinse bin."""
    r = f.sub(cx, cy, yaw)
    for px in (-170.0, 0.0, 170.0):
        for sgn in (-1.0, 1.0):
            r.box("rack_post", "dark_metal", px, sgn * 7.0, 0.0, 124.0, 10.0, 10.0)
    for rz in (56.0, 116.0):
        for sgn in (-1.0, 1.0):
            r.box("rack_rail", "steel", 0.0, sgn * 4.0, rz, rz + 6.0, 400.0, 6.0)
    for i, mk in enumerate(("hull_navy", "hull_red", "hull_green", "hull_cream", "hull_sand")):
        kiteboard(r, -152.0 + i * 76.0, 0.0, 0.0, mk)
    r.box("rinse_bin", "teal", 260.0, 0.0, 0.0, 60.0, 70.0, 60.0)
    r.box("rinse_water", "glass_teal", 260.0, 0.0, 52.0, 58.0, 62.0, 52.0)
    bump("board racks")


def furled_sail(g, length, mk):
    """One furled windsurf sail lying along local x: a tapered cloth roll with batten bands."""
    n = 7
    seg = length / n
    for i in range(n):
        t = (i + 0.5) / n
        r = 13.0 * (1.0 - t * 0.55)
        g.rod("sail_roll", mk, -length / 2.0 + seg * (i + 0.5), 0.0, 0.0, seg * 1.02, r, pitch=90.0)
    for t in (0.25, 0.5, 0.75):
        g.box("sail_band", "black", -length / 2.0 + length * t, 0.0, -14.0, 14.0, 6.0, 28.0)
    bump("furled sails")


def sail_rack(f, cx, cy, yaw=0.0):
    """A post-and-rail rack with four furled sails lying across two rail heights, plus spare
    masts and a boom on the sand beside it. The rails run along the rack's long side on the
    post rows and the sails span them (they used to lie across one rail each and float)."""
    r = f.sub(cx, cy, yaw)
    for px in (-150.0, 150.0):
        for py in (-200.0, 200.0):
            r.box("sailrack_post", "dark_metal", px, py, 0.0, 160.0, 10.0, 10.0)
    for py in (-200.0, 200.0):
        for rz in (68.0, 148.0):
            r.box("sailrack_rail", "steel", 0.0, py, rz, rz + 6.0, 460.0, 6.0)
    for rx, rz, mk in ((-80.0, 83.0, "kite_coral"), (80.0, 83.0, "kite_teal"),
                       (-80.0, 163.0, "cloth"), (80.0, 163.0, "navy")):
        s = r.sub(rx, 0.0, yaw=90.0, z=rz)
        furled_sail(s, 420.0, mk)
    log("  sail rack: rails run on the post rows, furled sails 420 cm spanning them (they lay across one rail each)")
    for i in range(3):                    # spare masts and a boom lying on the sand
        r.rod("spare_mast", "dark_metal", -100.0 + i * 100.0, -120.0, 4.0, 460.0, 3.2, pitch=90.0)
    r.rod("spare_boom", "steel", 0.0, -90.0, 4.0, 200.0, 3.0, pitch=90.0)
    bump("sail racks")


def windsurf_rig(f, cx, cy, yaw=0.0):
    """One fully rigged demo windsurfer on the sand: long board, tilted mast, a paneled sail of
    three overlapping curved cloth panels, boom arms each side, uphaul line."""
    g = f.sub(cx, cy, yaw)
    g.boxc("sailboard", "hull_cream", 0.0, 0.0, 5.0, 290.0, 58.0, 10.0)
    g.boxc("sailboard_nose", "hull_cream", 158.0, 0.0, 9.0, 40.0, 50.0, 9.0, pitch=10.0)
    g.box("sailboard_pad", "black", -20.0, 0.0, 10.0, 14.0, 120.0, 40.0)
    g.rod("mast", "dark_metal", 30.0, 0.0, 240.0, 460.0, 3.4, pitch=8.0)
    # sail: three overlapping thin curved panels from mast to leech, foot to head
    for i, (zc, half, mk) in enumerate(((120.0, 150.0, "kite_coral"),
                                       (250.0, 110.0, "cloth"),
                                       (360.0, 66.0, "kite_teal"))):
        g.boxc("sail_panel", mk, 30.0 - 60.0 - i * 8.0 - half * 0.28, 0.0, zc, half * 2.0, 3.0, 120.0,
               yaw=6.0)
    g.boxc("sail_window", "glass_teal", -60.0, 0.0, 220.0, 90.0, 4.0, 60.0)
    for sgn in (-1.0, 1.0):               # boom arms each side of the sail at chest height
        g.bar("boom", "steel", 30.0, sgn * 4.0, 150.0, -120.0, sgn * 26.0, 150.0, 3.0)
    g.bar("uphaul", "rope", 30.0, 0.0, 150.0, 30.0, 0.0, 14.0, 1.6)
    bump("rigged windsurfers")


# ------------------------------------------------------------------ the three landward pieces
def thatch_roof(g, half_lx, half_ly, ridge_z, eave_z):
    """A gabled cream-thatch roof on rafters (par_outrigger_beach.py's thatch roof): ridge along
    lx at ridge_z, eave edges at ly +-half_ly at eave_z, sloped thatch planes with course
    battens, eave fringe strips and a ridge roll. Posts and beams are the caller's."""
    rise = ridge_z - eave_z
    ang = math.degrees(math.atan2(rise, half_ly))
    slp = math.hypot(half_ly, rise)
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    off = 8.0                                    # batten centre 8 cm along the panel normal
    mid_z = (ridge_z + eave_z) / 2.0
    for s in (-1.0, 1.0):
        pf = g.sub(0.0, s * half_ly / 2.0, yaw=-90.0 * s, z=mid_z)
        pf.boxc("thatch_slope", "thatch", 0.0, 0.0, 0.0, slp, 2 * half_lx + 40.0, 12.0, pitch=ang)
        for bi, u in enumerate((-slp * 0.38, -slp * 0.19, 0.0, slp * 0.19, slp * 0.38)):
            pf.boxc("thatch_batten", "thatch" if bi % 2 == 0 else "thatch_dark",
                    u * ca + off * sa, 0.0, u * sa + off * ca, 16.0, 2 * half_lx + 24.0, 4.0, pitch=ang)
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


def gear_shack(f, name):
    """The gear shack at local (1250, 550), front facing the lawn (-ly): paver deck, dark-metal
    frame, cream walls with a glazed display side, gabled cream-thatch roof, open counter with a
    glass case, lit shelves of folded kites and vests, boards racked on the side wall and a lit
    name fascia."""
    deck_top = 6.0
    f.box("shack_deck", "pavers", 1250.0, 550.0, -8.0, deck_top, 720.0, 520.0)
    h = f.sub(1250.0, 550.0, z=deck_top)
    for sx in (-330.0, 330.0):
        for sy in (-230.0, 230.0):
            h.box("shack_post", "dark_metal", sx, sy, -6.0, 280.0, 16.0, 16.0)
            h.box("shack_foot", "steel", sx, sy, -6.0, 6.0, 26.0, 26.0)
    # back wall: cream render over a dark plinth
    h.box("shack_back", "cream", 0.0, 242.0, 0.0, 260.0, 700.0, 16.0)
    h.box("shack_back_plinth", "dark_metal", 0.0, 234.0, 0.0, 18.0, 700.0, 8.0)
    # west side: cream base and header, a glazed display band between dark mullions
    h.box("shack_side_base", "cream", -342.0, 60.0, 0.0, 90.0, 16.0, 380.0)
    h.box("shack_side_head", "cream", -342.0, 60.0, 230.0, 260.0, 16.0, 380.0)
    h.box("shack_side_sill", "stone_white", -338.0, 60.0, 88.0, 92.0, 24.0, 396.0)
    h.box("shack_side_glass", "glass_teal", -338.0, 60.0, 92.0, 228.0, 3.0, 380.0)
    for sy in (-130.0, -35.0, 60.0, 155.0, 250.0):
        h.box("shack_mullion", "dark_metal", -338.0, sy, 90.0, 230.0, 8.0, 6.0)
    # east side: solid cream, the boards hang on it
    h.box("shack_side_e", "cream", 342.0, 60.0, 0.0, 260.0, 16.0, 380.0)
    # wetsuits hanging inside the west display window
    h.box("wetsuit_rail", "steel", -300.0, 0.0, 214.0, 217.0, 6.0, 320.0)
    for yy, mk in ((-90.0, "black"), (0.0, "teal"), (90.0, "navy")):
        h.box("wetsuit_hanger", "steel", -300.0, yy, 217.0, 226.0, 2.0, 24.0)
        h.box("wetsuit_body", mk, -300.0, yy, 96.0, 217.0, 20.0, 44.0)
        h.box("wetsuit_collar", mk, -300.0, yy, 205.0, 217.0, 26.0, 30.0)
    # counter across the open front with a stone top, a dark face and a brass foot rail
    h.box("shack_counter", "stone_light", 0.0, -190.0, 4.0, 100.0, 560.0, 60.0)
    h.box("shack_counter_face", "dark_metal", 0.0, -221.0, 4.0, 100.0, 560.0, 3.0)
    h.box("shack_counter_top", "stone_white", 0.0, -190.0, 100.0, 107.0, 600.0, 90.0)
    h.box("shack_led", "warm_glow", 0.0, -232.0, 97.0, 100.0, 560.0, 3.0)
    h.rod("shack_rail", "brass", 0.0, -238.0, 30.0, 560.0, 3.0, pitch=90.0)
    for lx in (-200.0, 0.0, 200.0):
        h.bar("shack_rail_bracket", "brass", lx, -220.0, 28.0, lx, -238.0, 30.0, 2.2)
    h.light("shack_light", 0.0, -60.0, 240.0, 500.0, 1400.0)
    # glass display case on the counter with folded kites inside
    h.box("shack_case_base", "stone_light", 60.0, -190.0, 107.0, 112.0, 300.0, 56.0)
    for sy, sx2 in ((-216.0, 300.0), (-164.0, 300.0)):
        h.box("shack_case_glass", "glass_teal", 60.0, sy, 112.0, 168.0, sx2, 2.0)
    for sx in (-88.0, 208.0):
        h.box("shack_case_glass", "glass_teal", sx, -190.0, 112.0, 168.0, 2.0, 54.0)
    h.box("shack_case_top", "glass_teal", 60.0, -190.0, 168.0, 170.0, 300.0, 54.0)
    for i, mk in enumerate(("kite_teal", "kite_coral", "kite_gold")):
        h.box("shack_case_kite", mk, -30.0 + i * 90.0, -190.0, 112.0, 124.0, 62.0, 34.0)
    # shelves behind the counter with folded kites in bright stacks, each on a lit strip
    for sz0, vm in ((140.0, "kite_teal"), (182.0, "kite_coral"), (224.0, "kite_gold")):
        h.box("shack_shelf", "steel", 0.0, 205.0, sz0 - 2.0, sz0 + 1.0, 560.0, 30.0)
        h.box("shack_shelf_glow", "warm_glow", 0.0, 189.0, sz0 - 3.0, sz0 - 2.0, 540.0, 3.0)
        vx = -240.0
        while vx <= 240.0:
            h.box("folded_kite", vm, vx, 205.0, sz0 + 1.0, sz0 + 12.0, 52.0, 34.0)
            bump("folded kites")
            vx += 68.0
    # boards on the east wall: standing on the deck, held by a face strap
    h.box("shack_board_rail", "steel", 322.0, 0.0, 108.0, 114.0, 6.0, 380.0)
    log("  gear shack: boards re-hung facing the room; brass foot rail moved to the counter front")
    for k in range(4):
        kiteboard(h, 326.0, -100.0 + 95.0 * k, 0.0,
                  ("hull_navy", "hull_red", "hull_green", "hull_cream")[k], face_x=True)
    # roof beams and the thatch gable (beams at z 280..294 on the posts; eaves overhang)
    for ly in (-230.0, 230.0):
        h.box("shack_beam", "dark_metal", 0.0, ly, 280.0, 294.0, 756.0, 16.0)
    for lx in (-330.0, 330.0):
        h.box("shack_beam", "dark_metal", lx, 0.0, 280.0, 294.0, 16.0, 476.0)
    thatch_roof(h, 360.0, 292.0, 372.0, 278.0)
    for sx in (-395.0, 395.0):
        h.ell("roof_finial", "brass", sx, 0.0, 372.0, 9.0, 9.0, 14.0)
    # lit fascia sign hung on the front beam face, facing the lawn (-ly)
    plen = min(640.0, max(320.0, len(name) * 30.0 * 0.72 + 90.0))
    h.box("shack_sign_panel", "dark_metal", 0.0, -242.0, 196.0, 260.0, plen, 6.0)
    for sx in (-plen / 2.0 + 40.0, plen / 2.0 - 40.0):
        h.box("shack_sign_strap", "dark_metal", sx, -242.0, 260.0, 282.0, 6.0, 10.0)
    h.box("shack_sign_trim", "warm_glow", 0.0, -246.0, 192.0, 196.0, plen - 20.0, 4.0)
    if "sign" in REAL:
        h.mesh("shack_sign_glass", MESH_PATHS["sign"], "glass_teal", 0.0, -247.0, 228.0, yaw=90.0,
               sx=1.0, sy=plen / 500.0, sz=1.0)
    h.text("shack_sign", name, 0.0, -251.0, 238.0, 30.0, (255, 226, 180), yaw=180.0)
    h.text("shack_sub", "KITE AND WINDSURF", 0.0, -251.0, 214.0, 13.0, (230, 225, 210), yaw=180.0)
    # repair board on a post on the sand west of the shack front, facing the lawn (-ly)
    f.box("shack_menu_leg", "darkmetal", 790.0, 270.0, 0.0, 120.0, 8.0, 8.0)
    f.box("shack_menu", "white", 790.0, 270.0, 120.0, 190.0, 90.0, 6.0)
    f.text("shack_menu_text", "RENTALS", 790.0, 264.0, 172.0, 13.0, (60, 60, 60), yaw=180.0)
    f.text("shack_menu_text2", "LESSONS DAILY", 790.0, 264.0, 152.0, 11.0, (60, 60, 60), yaw=180.0)
    bump("gear shacks")
    bump("shack signs")


def beach_bar(f, name):
    """The beach bar at local (-1250, 550), front facing the lawn (-ly): paver deck, slatted
    canopy on steel posts, stone counter, a lit back-bar tower, taps, pendant lamps, stools and a
    lit sign."""
    f.box("bar_deck", "pavers", -1250.0, 520.0, -2.0, 4.0, 560.0, 460.0)
    log("  beach bar: deck extended 60 cm seaward (front edge y -260 in its frame) so the stools stand on it")
    k = f.sub(-1250.0, 550.0, z=4.0)
    for lx in (-260.0, 260.0):
        for ly in (-175.0, 175.0):
            k.cyl("bar_post", "dark_metal", lx, ly, -4.0, 268.0, 6.5)
            k.cyl("bar_post_band", "brass", lx, ly, 258.0, 268.0, 8.0)
            bump("bar posts")
    for ly in (-175.0, 175.0):
        k.box("bar_beam", "stone_white", 0.0, ly, 268.0, 282.0, 568.0, 14.0)
    for lx in (-260.0, 260.0):
        k.box("bar_beam", "stone_white", lx, 0.0, 268.0, 282.0, 14.0, 364.0)
    ly = -160.0
    while ly <= 160.0:
        k.box("bar_slat", "cream", 0.0, float(ly), 282.0, 288.0, 600.0, 48.0)
        bump("bar slats")
        ly += 82.0
    # counter across the front
    k.box("bar_plinth", "black", 0.0, -125.0, 0.0, 10.0, 500.0, 95.0)
    k.box("bar_base", "stone_light", 0.0, -120.0, 10.0, 98.0, 470.0, 85.0)
    k.box("bar_top", "stone_white", 0.0, -118.0, 98.0, 105.0, 520.0, 115.0)
    for lx in range(-220, 221, 22):
        k.box("bar_fin", "black", float(lx), -164.0, 14.0, 96.0, 9.0, 5.0)
        bump("bar fins")
    k.box("bar_led", "warm_glow", 0.0, -170.0, 94.0, 97.0, 470.0, 3.0)
    k.rod("bar_rail", "brass", 0.0, -190.0, 28.0, 470.0, 3.0, pitch=90.0)
    for lx in (-180.0, 0.0, 180.0):
        k.bar("bar_rail_bracket", "brass", lx, -160.0, 26.0, lx, -190.0, 28.0, 2.2)
    k.light("bar_light", 0.0, -60.0, 230.0, 500.0, 1400.0)
    # back bench with bottle rows and a cooler of drinks
    k.box("bar_backbench", "dark_metal", 0.0, 150.0, 0.0, 90.0, 520.0, 55.0)
    k.box("bar_back_top", "stone_light", 0.0, 150.0, 90.0, 96.0, 540.0, 68.0)
    bottle_mks = ("kite_teal", "fruit_orange", "fruit_green", "cloth", "flower_gold", "flower_red")
    for i in range(6):
        lx = -200.0 + i * 80.0
        k.cyl("bar_bottle", bottle_mks[i], lx, 150.0, 96.0, 122.0, 6.0)
        k.cyl("bar_bottle_cap", "steel", lx, 150.0, 122.0, 128.0, 3.0)
        bump("bar bottles")
    k.box("bar_cooler", "teal", 200.0, -110.0, 105.0, 150.0, 90.0, 60.0)
    k.box("bar_cooler_lid", "white", 200.0, -110.0, 150.0, 156.0, 94.0, 64.0)
    for i in range(3):
        k.cyl("cooler_drink", "glass_teal", 175.0 + i * 25.0, -110.0, 156.0, 172.0, 4.0)
        bump("cooler drinks")
    for i, gx in enumerate((-160.0, -130.0, -100.0)):
        k.cyl("counter_glass", "glass_teal", gx, -140.0, 105.0, 119.0, 3.6)
        k.cyl("counter_drink", "fruit_orange" if i % 2 else "fruit_green", gx, -140.0, 112.0, 117.0, 3.2)
        bump("counter drinks")
    # back-bar tower: two posts, a mirrored back and three lit glass shelves of bottles and
    # glasses, standing on the back bench
    for lx in (-230.0, 230.0):
        k.box("backbar_post", "dark_metal", lx, 172.0, 96.0, 220.0, 8.0, 8.0)
    k.box("backbar_mirror", "glass_teal", 0.0, 180.0, 100.0, 218.0, 452.0, 2.0)
    for sz, mk in ((130.0, "kite_teal"), (165.0, "kite_coral"), (200.0, "kite_gold")):
        k.box("backbar_shelf", "glass_teal", 0.0, 172.0, sz, sz + 3.0, 452.0, 22.0)
        k.box("backbar_glow", "warm_glow", 0.0, 162.0, sz - 2.0, sz, 440.0, 3.0)
        for i in range(5):
            bx = -176.0 + i * 88.0
            k.cyl("backbar_bottle", mk if i % 2 else bottle_mks[i % 6], bx, 172.0, sz + 3.0, sz + 30.0, 5.5)
            k.cyl("backbar_bottle_neck", "glass_teal", bx, 172.0, sz + 30.0, sz + 38.0, 2.4)
            k.cyl("backbar_glass", "glass_teal", bx + 34.0, 172.0, sz + 3.0, sz + 13.0, 3.6)
            bump("backbar bottles")
    # beer taps on the counter and three pendant lamps over it
    for i, lx in enumerate((-60.0, 0.0, 60.0)):
        k.box("tap_base", "dark_metal", lx, -85.0, 105.0, 110.0, 22.0, 14.0)
        k.cyl("tap_column", "brass", lx, -85.0, 110.0, 132.0, 3.0)
        k.bar("tap_handle", "black", lx, -85.0, 132.0, lx, -70.0, 142.0, 3.0)
        bump("beer taps")
    for lx in (-160.0, 0.0, 160.0):
        k.cyl("pendant_wire", "wire", lx, -120.0, 244.0, 282.0, 0.7)
        k.cone("pendant_shade", "brass", lx, -120.0, 222.0, 244.0, 16.0)
        if "bulb" in REAL:
            k.mesh("pendant_bulb", MESH_PATHS["bulb"], "bulb_warm", lx, -120.0, 218.0, sx=1.0)
        else:
            k.ell("pendant_bulb", "bulb_warm", lx, -120.0, 218.0, 5.0, 5.0, 6.0)
        bump("pendant lamps")
    # hanging lanterns under the front beam and the lit sign
    for lx in (-180.0, 0.0, 180.0):
        k.cyl("bar_lantern_wire", "wire", lx, -175.0, 232.0, 268.0, 0.8)
        if "bulb" in REAL:
            k.mesh("bar_lantern", MESH_PATHS["bulb"], "bulb_warm", lx, -175.0, 224.0, sx=1.1)
        else:
            k.ell("bar_lantern", "bulb_warm", lx, -175.0, 224.0, 6.0, 6.0, 8.0)
        bump("bar lanterns")
    plen = min(640.0, max(340.0, len(name) * 30.0 * 0.72 + 110.0))
    k.box("bar_sign_panel", "dark_metal", 0.0, -186.0, 216.0, 264.0, plen, 6.0)
    for sx in (-plen / 2.0 + 40.0, plen / 2.0 - 40.0):
        k.box("bar_sign_strap", "dark_metal", sx, -185.0, 264.0, 282.0, 6.0, 10.0)
    k.box("bar_sign_trim", "warm_glow", 0.0, -190.0, 212.0, 216.0, plen - 20.0, 4.0)
    if "sign" in REAL:
        k.mesh("bar_sign_glass", MESH_PATHS["sign"], "glass_teal", 0.0, -191.0, 240.0, yaw=90.0,
               sx=1.0, sy=plen / 500.0, sz=1.2)
    k.text("bar_sign", name, 0.0, -195.0, 240.0, 26.0, (255, 226, 180), yaw=180.0)
    # double-sided menu board on the sand east of the bar deck (it stood inside the counter),
    # facing the lawn (-ly)
    mf = f.sub(-930.0, 300.0)
    log("  beach bar: menu board moved from inside the counter to the sand east of the deck")
    for sgn in (-1.0, 1.0):
        mf.box("menu_panel", "dark_metal", 0.0, sgn * 10.0, 0.0, 88.0, 70.0, 2.0)
        mf.box("menu_rail_low", "steel", 0.0, sgn * 11.0, 0.0, 4.0, 76.0, 3.0)
        mf.box("menu_rail_top", "steel", 0.0, sgn * 11.0, 84.0, 88.0, 76.0, 3.0)
    mf.box("menu_cap", "steel", 0.0, 0.0, 88.0, 94.0, 74.0, 24.0)
    mf.text("menu_text", "COLD DRINKS", 0.0, -12.4, 62.0, 12.0, (255, 226, 180), yaw=180.0)
    mf.text("menu_text2", "LIME - MANGO - PASSION", 0.0, -12.4, 44.0, 8.0, (230, 225, 210), yaw=180.0)
    bump("menu boards")
    # stools at the counter front, standing on the deck (the real kit disc/post/disc when loaded)
    log("  beach bar: stools moved 30 cm out (they sat inside the counter base)")
    for lx in (-150.0, 0.0, 150.0):
        if "disc" in REAL and "post" in REAL:
            k.mesh("barstool_base", MESH_PATHS["disc"], "black", lx, -205.0, 0.0, sx=0.8)
            k.mesh("barstool_post", MESH_PATHS["post"], "steel", lx, -205.0, 4.0, sx=1.0, sz=0.64)
            k.mesh("barstool_seat", MESH_PATHS["disc"], "teal", lx, -205.0, 68.0, sx=0.8)
        else:
            k.cyl("barstool_base", "black", lx, -205.0, 0.0, 4.0, 26.0)
            k.cyl("barstool_post", "steel", lx, -205.0, 4.0, 68.0, 3.0)
            k.cyl("barstool_seat", "teal", lx, -205.0, 68.0, 76.0, 33.0)
        bump("bar stools")
    bump("beach bars")
    bump("bar signs")


def rigging_lawn(f):
    """The rigging lawn landward centre: a grass-turf bed with white edge lines, three laid-out
    kites, a pump and a bench with folded kite bags."""
    f.box("lawn_tray", "stone", 0.0, 465.0, -2.0, 4.0, 1400.0, 640.0)
    f.box("lawn_turf", "grass", 0.0, 465.0, 4.0, 10.0, 1340.0, 580.0)
    f.box("lawn_line_n", "white", 0.0, 465.0 + 270.0, 10.0, 12.0, 1340.0, 8.0)
    f.box("lawn_line_s", "white", 0.0, 465.0 - 270.0, 10.0, 12.0, 1340.0, 8.0)
    f.box("lawn_line_w", "white", -650.0, 465.0, 10.0, 12.0, 8.0, 548.0)
    f.box("lawn_line_e", "white", 650.0, 465.0, 10.0, 12.0, 8.0, 548.0)
    kite_arc(f, -420.0, 480.0, 12.0, 560.0, ("kite_coral", "cloth"), z0=10.0)
    kite_arc(f, 120.0, 560.0, -8.0, 600.0, ("kite_teal", "cloth"), z0=10.0)
    kite_arc(f, 440.0, 400.0, 24.0, 520.0, ("kite_gold", "kite_coral"), z0=10.0)
    pump_and_bench(f, -80.0, 730.0, yaw=0.0)
    bump("rigging lawns")


def lounge_corner(f, rng, lx, ly):
    """A water-facing lounge corner: paver pad, two club chairs facing the water (-ly in the
    site frame), a table with drinks, an umbrella and a rolled-towel basket."""
    f.box("lounge_pad", "pavers", lx, ly, 0.0, 4.0, 340.0, 300.0)
    f.box("lounge_pad_edge", "stone_light", lx, ly - 151.0, 0.0, 4.6, 340.0, 4.0)
    lounge_chair(f, lx - 70.0, ly, yaw=-90.0, z0=4.0)
    lounge_chair(f, lx + 70.0, ly, yaw=-90.0, z0=4.0)
    if "disc" in REAL and "post" in REAL:
        f.mesh("lounge_table_top", MESH_PATHS["disc"], "table_top", lx, ly - 95.0, 50.0, sx=1.0)
        f.mesh("lounge_table_stem", MESH_PATHS["post"], "black", lx, ly - 95.0, 4.0, sx=1.1, sz=0.46)
        f.mesh("lounge_table_foot", MESH_PATHS["disc"], "black", lx, ly - 95.0, 4.0, sx=0.7)
    else:
        f.cyl("lounge_table_top", "table_top", lx, ly - 95.0, 48.0, 52.0, 34.0)
        f.cyl("lounge_table_stem", "black", lx, ly - 95.0, 4.0, 48.0, 3.0)
        f.cyl("lounge_table_foot", "black", lx, ly - 95.0, 4.0, 7.0, 24.0)
    for dx, mk in ((-12.0, "fruit_orange"), (12.0, "fruit_green")):
        f.cyl("drink_glass", "glass_teal", lx + dx, ly - 95.0, 57.0, 69.0, 4.0)
        f.ell("drink", mk, lx + dx, ly - 95.0, 65.0, 3.4, 3.4, 4.0)
    umbrella(f, lx, ly + 80.0, "cream", z0=4.0)
    f.cyl("towel_basket", "cloth", lx + 120.0, ly + 100.0, 4.0, 34.0, 22.0)
    for i, mk in enumerate(("teal", "cloth", "navy")):
        f.box("basket_towel", mk, lx + 120.0, ly + 100.0, 34.0 + i * 4.0, 38.0 + i * 4.0, 26.0, 8.0)
    bump("lounge corners")


def entrance_sign(f, name, ex):
    """The beach entrance at local x `ex`: two stone piers on the sand and a lit glass panel over
    the path, facing the landward arrival (+ly). Panel underside 215 cm over the sand top. The
    gate stands 12 cm further landward than it first did so its east pier clears the shack deck."""
    ly = 852.0
    log("  entrance gate: moved 12 cm landward (ly 852) so its east pier clears the gear-shack deck")
    for sgn in (-1.0, 1.0):
        f.box("gate_pier", "stone", ex + sgn * 260.0, ly, -2.0, 285.0, 70.0, 70.0)
        f.box("gate_pier_cap", "stone_white", ex + sgn * 260.0, ly, 285.0, 293.0, 76.0, 76.0)
        f.ell("gate_pier_finial", "brass", ex + sgn * 260.0, ly, 303.0, 10.0, 10.0, 12.0)
    f.box("gate_panel", "stone_light", ex, ly, 215.0, 285.0, 440.0, 22.0)
    f.box("gate_glass", "glass_teal", ex, ly + 12.5, 218.0, 282.0, 410.0, 2.0)
    f.box("gate_trim", "warm_glow", ex, ly + 14.0, 211.0, 215.0, 420.0, 4.0)
    f.text("gate_name", "KITE BEACH", ex, ly + 18.0, 257.0, 32.0, (255, 226, 180))
    f.text("gate_sub", name, ex, ly + 18.0, 230.0, 16.0, (230, 225, 210))
    festoon(f, (ex - 260.0, ly, 305.0), (ex + 260.0, ly, 305.0), sag=12.0)
    log(f"  entrance sign spans the path (piers x {ex - 260.0:.0f}/{ex + 260.0:.0f}, panel x {ex:.0f})")
    bump("entrance signs")


def sand_detail(f, rng):
    """Wind ridges, shells and dune grass on the open sand, so the court reads as a beach and
    not a flat slab. Called last (its rng draws can't move any earlier piece)."""
    for i in range(12):
        x = -1000.0 + i * 182.0
        if abs(x - 100.0) < 220.0 or abs(x - 850.0) < 220.0:   # the kite anchor and the path
            continue
        f.ell("sand_ridge", "sand", x, -860.0 + rng.uniform(-16.0, 16.0), 1.0,
              rng.uniform(160.0, 260.0), rng.uniform(8.0, 13.0), 3.0, yaw=rng.uniform(-8.0, 8.0))
    for (x, y) in ((-980.0, -742.0), (-902.0, -790.0), (498.0, -800.0), (702.0, -742.0),
                   (-206.0, -760.0), (302.0, -822.0)):
        f.ell("shell", "white", x, y, 1.5, rng.uniform(3.0, 5.0), rng.uniform(2.5, 4.0), 1.6,
              yaw=rng.uniform(0.0, 180.0))
    for (x, y) in ((-1545.0, -650.0), (-1550.0, -400.0), (-1540.0, 520.0), (-1545.0, 760.0),
                   (1545.0, -700.0), (1545.0, -450.0), (-1200.0, -870.0), (700.0, -872.0)):
        for k in range(7):
            a = k * 51.4 + rng.uniform(-12.0, 12.0)
            h = rng.uniform(26.0, 44.0)
            dx, dy = rel(0.0, 0.0, a, 5.0, 0.0)
            f.boxc("dune_grass", "frond", x + dx, y + dy, h / 2.0, 1.4, 1.4, h,
                   yaw=a, pitch=rng.uniform(-16.0, 16.0))
    bump("sand detail")


# ------------------------------------------------------------------ one whole beach
def build_beach(clear, rng, spot, min_z):
    """One whole kite beach on its own Batch: plinth and sand, rigging lawn with laid-out kites,
    a flying kite on its anchor, board and sail racks, a rigged windsurfer, gear shack, beach
    bar, flags, windsock, lounge corner, shower, palms, path, signs and the plinth steps.
    Raises on any builder error (the caller discards the beach)."""
    b = Batch()
    mn = spot["mn"]
    f = Frame(b, spot["cx"], spot["cy"], spot["mx"] + SAND_OVER, spot["yaw"])
    platform(b, f, mn)
    rigging_lawn(f)
    # the flying kite: canopy arc high over the seaward sand on four straight tethers down to
    # the screw anchor and control-bar post standing on the sand below its bar
    kite_arc(f, 100.0, -550.0, 0.0, 620.0, ("kite_coral", "white"), z0=0.0, flying_z=2200.0)
    f.cyl("kite_anchor", "dark_metal", 100.0, -821.0, -30.0, 10.0, 9.0)
    f.box("kite_anchor_plate", "darkmetal", 100.0, -821.0, 0.0, 6.0, 80.0, 80.0)
    f.cyl("kite_anchor_post", "dark_metal", 100.0, -821.0, 6.0, 66.0, 4.0)
    f.rod("kite_anchor_bar", "black", 100.0, -821.0, 66.0, 60.0, 2.6, pitch=90.0)
    board_rack(f, -1250.0, -350.0)
    sail_rack(f, 1250.0, -350.0)
    windsurf_rig(f, 580.0, -560.0, yaw=-18.0)
    gear_shack(f, SHACK_NAME)
    beach_bar(f, BAR_NAME)
    entrance_sign(f, BEACH_NAME, 950.0)
    lounge_corner(f, rng, -500.0, -550.0)
    outdoor_shower(f, -850.0, 120.0)
    # sand path: pale stone stepping discs from the entrance down to the water edge (x 850 runs
    # clear of the shack deck to its east and the lawn tray to its west)
    discs = 0
    ly = 780.0
    while ly >= -780.0:
        if "disc" in REAL:                # the real kit disc, pivot at its base: top at 2.5 cm
            f.mesh("path_disc", MESH_PATHS["disc"], "stone_light", 850.0, ly, -8.0, sx=1.5)
        else:
            f.cyl("path_disc", "stone_light", 850.0, ly, -2.0, 2.0, 68.0)
        discs += 1
        ly -= 220.0
    bump("path discs", discs)
    # flag poles: entrance pair, lawn corners, seaward corners (bright pennants)
    flag_pole(f, 950.0 - 330.0, 830.0, "kite_coral")
    flag_pole(f, 950.0 + 330.0, 830.0, "kite_teal")
    flag_pole(f, -760.0, 810.0, "kite_gold")
    flag_pole(f, 760.0, 810.0, "kite_teal")
    flag_pole(f, -760.0, 140.0, "kite_coral")
    flag_pole(f, 760.0, 140.0, "kite_gold")
    flag_pole(f, -1450.0, -820.0, "kite_teal")
    flag_pole(f, 1450.0, -820.0, "kite_coral")
    windsock_mast(f, 1560.0, 880.0)
    # palms in beds at the seaward corners and by the shack, a shrub bed along the west rim
    for lx, ly in ((-1400.0, -720.0), (1400.0, -720.0)):
        planter_bed(f, rng, lx, ly, 0.0, 260.0, 120.0)
        palm(f, rng, lx, ly, 40.0, rng.uniform(580.0, 700.0))
    planter_bed(f, rng, 1450.0, 150.0, 0.0, 260.0, 120.0)
    palm(f, rng, 1450.0, 150.0, 40.0, rng.uniform(580.0, 680.0))
    planter_bed(f, rng, -1500.0, 100.0, 0.0, 360.0, 120.0, yaw=90.0)
    # warm lights over the sand court, no shadows
    f.light("beach_light", 0.0, -300.0, 300.0, 1100.0, 2400.0)
    f.light("beach_light2", 0.0, 250.0, 260.0, 850.0, 2000.0)
    # festoons: one over the lawn (tied between the lawn-corner flag poles), one across the
    # bar front (tied between the bar's two front corner posts, which rise to z 268)
    festoon(f, (-760.0, 810.0, 320.0), (760.0, 810.0, 320.0), sag=60.0)
    festoon(f, (-1510.0, 375.0, 265.0), (-990.0, 375.0, 265.0), sag=30.0)
    # steps down from the plinth at the entrance (landward) and the path end (seaward)
    step_flight(clear, f, 850.0, FP_LY1 + RIM, 0.0, 1.0, 360.0, min_z, f"{BEACH_NAME} entrance steps")
    step_flight(clear, f, 850.0, FP_LY0 - RIM, 0.0, -1.0, 300.0, min_z, f"{BEACH_NAME} water steps")
    sand_detail(f, rng)               # last: its rng draws can't move any earlier piece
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
               "kerb", "curb", "lane", "junction", "crossing", "tram", "car_", "veh_", "rsrl", P.lower())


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
    the footprint: seaward is local -ly (the side opposite the shack)."""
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


def _ang_diff(a, b):
    d = (a - b) % 360.0
    return 360.0 - d if d > 180.0 else d


def find_far_spot(clear, tally):
    """The first accepted spot on the far coast's polar ring (angles outside the sea-channel
    sector, radii nearest the shore first; yaw = angle - 90 puts the shack landward and the water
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
    load_meshes()               # optional kit meshes: a missing one only falls back
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
    log(f"destroyed previous {P}* actors (this run only)")
    # allow_water: the far shore sits inside city_clear's coarse WATER plan rectangles; the dry
    # traces, level check and water probes in try_spot/water_probe_bay keep every piece on dry
    # land (beach_north_pad.py / beach_far_coast.py / par_muscle_beach.py precedent).
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    master = Batch()
    built = []

    tally = {}
    spot = find_far_spot(clear, tally)
    if spot is None:
        log("far coast: no beach found")
    else:
        rng = random.Random(5880)
        # re-check the exact footprint now before building
        got, reason = try_spot(clear, spot["cx"], spot["cy"], spot["yaw"],
                               spot["max_range"], MIN_DRY_Z, BEACH_NAME)
        if got is None:
            log(f"skip {BEACH_NAME}: spot no longer clear ({reason})")
            SKIPPED.append(BEACH_NAME)
        else:
            try:
                built_batch = build_beach(clear, rng, spot, MIN_DRY_Z)
            except Exception:
                log(f"builder failed for {BEACH_NAME} (beach discarded, nothing merged)\n{traceback.format_exc()}")
                SKIPPED.append(BEACH_NAME)
            else:
                master.merge(built_batch)
                x0, x1, y0, y1 = spot["aabb"]
                clear.claim(x0, x1, y0, y1, spot["mn"] - PLINTH_BELOW - 20.0, spot["mx"] + SAND_OVER + SITE_H)
                built.append((BEACH_NAME, spot))
                log(f"built {BEACH_NAME} at ({spot['cx']:.0f}, {spot['cy']:.0f}) yaw {spot['yaw']:.0f}, "
                    f"{spot['where']}, ground {spot['mn']:.0f}..{spot['mx']:.0f}")
                log(f"  {BEACH_NAME}: sand top z {spot['mx'] + SAND_OVER:.0f}, frame yaw {spot['yaw']:.0f}")
    master.flush()
    log(f"beaches built: {len(built)} ({', '.join(n for n, _ in built) or 'none'})")
    log(f"skipped: {len(SKIPPED)} ({', '.join(SKIPPED) or 'none'})")
    if tally:
        log("skip reasons: " + "; ".join(f"{k} ({v})" for k, v in sorted(tally.items())))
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
