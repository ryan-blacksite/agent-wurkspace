"""par_beach_fire_pits (SWARM.md job 562, label prefix pbfpx_, folder City/Paradise/BeachFirePits):
Beach fire-pit circles on every beach: sunken stone rings, low sofas round them,
driftwood-look benches, lanterns, a drinks cart.

Job row, word for word: "Beach fire-pit circles on every beach: sunken stone rings, low sofas
round them, driftwood-look benches, lanterns, a drinks cart | `pbfpx_` | `City/Paradise/
BeachFirePits` |  | open"

Ryan (Dec 13, utopia rule, word for word): "We need to remember this needs to be utopia. Tons of
places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai + Vegas +
Miami + bougie Chicago + Rodeo drive + Hawaii paradise ... all loaded with places to hang out and
enjoy the ambiance of that place while talking to others. This is a virtual world!"
Ryan (Dec 13, beaches, word for word): "Get some nice beaches with all kinds of nice beach side
pools with bars in the pools and seating area's and gazebos and cabanas and that nice shit on
the beaches."

Governing rules (SWARM.md "Utopia nights out (550-569, Dec 13): add-only", word for word where
it binds this job): "Same rules as 418-423: additions only, your own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where
that finds nothing usable. Invented names, no people, no real brands, no browns on furniture,
never Ryan's tower, never inside another job's footprint, and keep clear of every earlier
paradise and hangout job's pieces (read their prefixes at run time). 551, 562 and 569 sit on
sand only and never cut a beach from 318-323."

What it builds: up to eight fire-pit circles (two on the north pad's natural shore, two on the
Lagoon Resort blocks, two on the channel coves, two on the far coast). Each circle is a level
sand bed 12.0 m x 12.0 m on a pale stone plinth whose top follows the traced ground (sand top
16 cm over the highest traced point, plinth buried 100 cm under the lowest), pale-stone coping
round the plinth, and on the sand:
  - a sunken fire pit at the centre: a dark steel plate sunk into the sand with a charcoal
    bed on it, a steel liner, a ring of twelve individual rounded stones (each jittered,
    butt-checkable, no two filling the same space) and an outer pebble ring round it, three
    stacked crossed charred logs, glowing embers, three still emissive flame cones over them
    and a galvanised sand bucket beside the ring;
  - low sofas round it: a 220 cm sofa on the seaward side facing the fire and one on the
    landward side facing seaward over the fire (charcoal frame, cream seat and back cushions,
    arms, short legs, teal and navy throw pillows), fronts about 1.1 m clear of the stone ring;
  - driftwood-look benches opposite each other on the two along-shore sides: paired pale
    grey weathered logs with cut end-grain discs on stump legs and a long cream pad on top
    (grey driftwood, no browns);
  - four ground lanterns at the corners (dark frame posts, cap and a warm bulb);
  - a drinks cart parked on the landward edge behind the landward sofa: black cabinet, stone
    top, a warm LED strip and a lit DRINKS lettering on the fire side, four wheels with brass
    hubs and axles, a push handle on its short east end, an ice bucket with a bottle, three
    bottles, two glasses,
    a brass fruit bowl and a shaker on top, bottles on the lower shelf;
  - two round side tables with a bottle between the sofa and bench ends, a low entrance sign
    with the circle's invented name on stone piers, stone steps down from the plinth at the
    landward and seaward edges where it stands proud, and two shadowless warm lights (one
    orange at the fire, one over the seating).
All repeated parts are instanced (one actor per part+material, the par_muscle_beach.py /
par_beach_volleyball.py Batch pattern); no engine-cube actors are spawned one by one and no
generated meshes are built. Existing materials only, first choice first, every path checked
under unreal/Content/ on this branch; a missing one stops the run before anything is destroyed.

Photoreal pass (job 605, pass_par_beach_fire_pits): same prefix, folder and placements. What changed:
- Bugs: the entrance name and the cart's DRINKS lettering were turned along the shore (yaw 0 and
  180); they now face the way their panels face (landward +ly for the sign, the fire side -ly for
  the cart). The cart's lower shelf ran 2 cm into the cabinet and its corner legs floated 6 cm over
  the sand: legs 0-18, shelf 18-22 and cabinet 22-84 now stack. The two seat cushions left a 16 cm
  hole between them; they now butt at the centre (and the arms cap the base ends instead of
  running into it). The fire logs all crossed in one plane; they are stacked. The bench stump tops
  ran through their logs; they stop at the log underside. The step flights claimed their boxes
  before the circle was accepted, so a builder error could leave a phantom claim: claims now go
  in only after the circle builds. The re-checked ground is the one used to build (it was the
  first scan's).
- Look: the fire bed is charcoal-black (was brown soil) with a steel liner ring inside the stone
  ring, an ash bed and a warmer ember cluster; the logs are charred black. The side-table top is
  pale stone, no brown. The lanterns are glazed on four sides round their bulbs. The cart has a
  drawer with a brass pull, a brass towel rail with a folded towel, and a brass trim under its
  stone top. The entrance sign has a brass frame round its lit panel. Two real SM_ext_palm palms
  stand on the sand at each circle's seaward corners (the mesh's own materials; skipped if it
  doesn't load).

Where (found at run time, nothing guessed in advance): the wider shorelines, in four systems,
each searched with trace checks before a spot is accepted (par_muscle_beach.py's search, reused
under this job's prefix, plus beach_channel.py's channel candidates):
  1. the north pad's natural shore (job 226/319 ground: x -4250..8450, y 42500..51000), the
     circle's ly across the shore (landward south, seaward north), water probed within 120 m
     to the north;
  2. the Lagoon Resort blocks (district_plan.theme_blocks("resort")), water probed within
     90 m in the frame's four directions (lagoon water);
  3. the channel coves (beach_channel.py's (u, offset) candidates at 15-22 degrees off the
     city_ocean.py centreline, heading HC 40 degrees, u 44-98 km along the channel),
     seaward facing the channel centreline, ground range at most 320 cm and the sand top at
     most 14 m over the water, channel water probed toward the centreline;
  4. the far coast (tower_city_bay.coast()'s polar ring, radius 42-62 km, angles -44..184
     degrees outside the north-east channel sector city_ocean.py cut), water probed within
     120 m toward the tower.
A candidate is accepted only when every traced point under the plinth is a trusted dry surface,
level to 180-320 cm (per system), never water, a road, a roof or furniture, clear of the River
Walk keep-out (rw_keepout) at its centre and corners, never on a beach a beach-club job built
(the traced hit there is one of bchbx_/bchnx_/bchex_/bchfx_/bchcx_/bchrx_/hbcx_, so 318-323's
and 271's beaches are never cut, and the fire-pit lounges inside those clubs are never
duplicated on top of them), and clear of every other job's footprint
(city_clear.Clearance.is_clear over the whole plinth). The north, channel and far searches lie
inside city_clear's coarse WATER plan rectangles, so the Clearance is built with
allow_water=True (the beach_north_pad.py / beach_far_coast.py / par_muscle_beach.py precedent);
the dry traces, the level check and the water probes are what keep every piece out of the
water and on land. One circle per name, in order: two on the north shore, two at the resort,
two on the channel, two on the far coast; a system that finds nothing is logged and skipped,
and the run ends cleanly with what fit.
The two narrow deck beaches cannot hold a 13 m circle without cutting an existing beach, so
no circle is forced onto them: the bayfront west/south decks (jobs 271/318, a 4.5 m club
strip plus a 3.4 m walkway) and the east pad waterfront walks (job 320, about 5.6 m wide
between street and water edge) are narrower than the sand bed alone.

Safety: the only actors ever destroyed are pbfpx_* from a previous run of this script
(destroyed after every material has loaded, so a missing asset leaves the old build intact).
Nothing existing is moved, hidden, re-materialled or deleted; nothing is hidden by this job.

Run in the live editor (PC session only):
    py "Scripts/par_beach_fire_pits.py"
Log: par_beach_fire_pits.txt next to this script. Safe to re-run (destroys only pbfpx_* first).
Model: SubQ Savant 1.4 Free (photoreal pass 605; base script by Muse Ember 1.1 Free)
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

P = "pbfpx_"
FOLDER = "City/Paradise/BeachFirePits"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
RB = "/Game/City/RealBuildings/"
PL = "/Game/City/Plazas/"
SG = "/Game/City/Signage/"

# Existing materials only, first choice first. A key with nothing loadable stops the run
# before anything is destroyed (RULES checklist item 8). Every path below was verified
# under unreal/Content/ on this branch.
MATS = {
    "sand": ["/Game/Bay/M_Bay_Sand", SF + "MI_SF_Sand"],
    "stone": [SF + "MI_SF_Stone", PL + "M_PLZ_Stone"],
    "stone_white": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "stone_light": [SF + "MI_SF_StoneLight", SF + "MI_SF_PaleStone"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "glass_teal": ["/Game/Bay/MI_Bay_GlassTeal", SF + "MI_SF_Glass"],
    "glass": [SF + "MI_SF_Glass", "/Game/Materials/M_Glass"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "warm_glow": [SG + "M_SGN_GlowWarm", RB + "M_RB_Lantern"],
    "cream": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "teal": [LX + "M_Lifex_AwningTeal", LX + "M_Lifex_UmbCream"],
    "navy": [LX + "M_Lifex_UmbNavy", SF + "MI_SF_BlackMetal"],
    "render": [RB + "M_RBT_Render", SF + "MI_SF_PaleStone"],
    "fruit_orange": [LX + "M_Lifex_FruitOrange", LX + "M_Lifex_FruitRed"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

# Real project meshes, loaded when they exist: the palm is the only kit mesh these props have.
MESH = {"palm": "/Game/Exterior/Props/SM_ext_palm"}
MS = {}

# Invented names only (never a real business). One per circle, taken in order.
NAMES = ["EMBER COVE", "SALT & EMBER", "FIRESIDE CIRCLE", "DUNE EMBER",
         "CORAL PIT CLUB", "THE EMBER RING", "TIDEWATER FIRE", "KAI EMBER"]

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
GRID = 200.0           # ground-scan grid pitch under a footprint (cm)
MARGIN = 120.0         # clearance margin round a plinth (cm)
BAY_WATER_Z = -3750.0  # bay water surface (tower_city_bay.py / RULES.md)
MIN_DRY_Z = BAY_WATER_Z + 8.0   # bay-shore footprint traces must stay above this

# Site footprint in the local frame (origin at the fire-pit centre, lx along the shore, ly
# across it, landward on the +ly side and seaward on -ly for the bay systems): the 12 m sand
# bed and its rim, nothing past these edges.
FP_LX0, FP_LX1 = -650.0, 650.0
FP_LY0, FP_LY1 = -650.0, 650.0
FP_W = FP_LX1 - FP_LX0               # 1300
FP_D = FP_LY1 - FP_LY0               # 1300
SITE_H = 700.0         # build height claimed over a circle (flames, signs and lights top it)

SAND_LX, SAND_LY = 600.0, 600.0      # sand bed half sizes: 12.0 m x 12.0 m

MAX_RANGE_NORTH = 200.0
MAX_RANGE_RESORT = 180.0
MAX_RANGE_CHANNEL = 320.0
MAX_RANGE_FAR = 220.0
CHANNEL_OVER_WATER = 1400.0   # channel sand top at most this far over the water (beach_channel)

NORTH_X = (-4250.0, 8450.0)          # circle-centre candidate range on the north shore (yaw 180)
NORTH_Y = (42500.0, 51000.0)
CHANNEL_HEADING = 40.0               # city_ocean.py sea channel, degrees
CHANNEL_EXCLUDE = 24.0               # half width 12 + falloff 10, plus margin (beach_far_coast)
FAR_RADII = (42000.0, 44000.0, 46000.0, 48000.0, 50500.0, 53000.0, 56000.0, 59000.0, 62000.0)
_CH_DIR = (math.cos(math.radians(CHANNEL_HEADING)), math.sin(math.radians(CHANNEL_HEADING)))
_CH_PERP = (-math.sin(math.radians(CHANNEL_HEADING)), math.cos(math.radians(CHANNEL_HEADING)))
CHANNEL_PLANS = ((1, 52000.0), (-1, 58000.0), (1, 62000.0), (-1, 68000.0))  # (side, u0) cove targets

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
    """Real project meshes when they exist (each has a fallback: the palm is simply skipped)."""
    for key, path in MESH.items():
        if not eal.does_asset_exist(path):
            log(f"mesh {key}: {path} missing, skipped")
            continue
        sm = unreal.load_asset(path)
        if sm is None:
            log(f"mesh {key}: {path} did not load, skipped")
            continue
        MS[key] = sm
    log(f"meshes: {len(MS)} of {len(MESH)} real kit meshes loaded ({', '.join(sorted(MS)) or 'none'})")


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent).
    mat None keeps the mesh's own material slots (a real kit mesh carries its own look)."""
    sm = unreal.load_asset(mesh) if isinstance(mesh, str) else mesh
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a pbfpx_ actor to clean up
    a.set_folder_path(FOLDER)
    if _sds[0] is None:
        _sds[0] = unreal.get_editor_subsystem(unreal.SubobjectDataSubsystem)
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
    for m_ in comp.get_materials():                                  # Map Check: ISM use flagged on each base material
        base = m_.get_base_material() if m_ is not None and hasattr(m_, "get_base_material") else None
        if base is None or base.get_path_name() in _flagged:
            continue
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(transforms, False, True)
    return a


NO_SHADOW = ("glow", "led", "bulb", "wire", "sign", "sand", "paint", "line", "cord", "rope",
             "jar", "fruit", "cup", "glass")


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights.
    flush() makes one ISM actor per queue. A circle builds into its own Batch, merged only if
    its spot checks out, so a failed circle leaves nothing behind."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []
        self.claims = []      # clear-space boxes to claim once the circle has built (never on a failed circle)

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in MATS:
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

    def mesh(self, label, mesh, mk, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, s=1.0, sy=None, sz=None):
        """A real project mesh (mk None keeps its own materials)."""
        sy = s if sy is None else sy
        sz = s if sz is None else sz
        self._put(label, mesh, mk, xform(x, y, z, yaw, pitch, roll, s, sy, sz))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights
        self.claims += other.claims

    def count(self):
        return sum(len(ts) for ts in self.q.values())

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items(), key=lambda kv: (kv[0][0], kv[0][1], kv[0][2] or "")):
            shadow = mk is None or not any(w in mk for w in NO_SHADOW)
            ism_actor(f"{label}_{mk or 'own'}_{mesh.rsplit('/', 1)[-1]}", mesh, M[mk] if mk else None, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights, self.claims = {}, [], [], []


_USED_LABELS = set()


def uniq(label):
    """A label that is unique in the run (a re-run destroys all pbfpx_ actors first, so per-run is enough)."""
    n, k = label, 2
    while n in _USED_LABELS:
        n = f"{label}_{k}"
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
        """A straight square beam between two local points (for rails, braces, handles)."""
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
    """The circle's stone plinth under the whole footprint (top 12 cm under the frame's oz, the
    sand top = highest traced ground + SAND_OVER), the sand bed on it (top = local z 0), pale
    coping on the plinth edges. The frame must already stand at the sand-top z."""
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
    f.b.claims.append((x0, x1, y0, y1, gz - 40.0, f.oz))   # claimed only once the circle is accepted
    bump("step flights")
    return n


# ------------------------------------------------------------------ furniture and the fire pit
def bottle_on(f, lx, ly, z0, mk="glass_teal"):
    """One bottle with a neck, standing on a surface at z0."""
    f.cyl("bottle", mk, lx, ly, z0, z0 + 26.0, 4.5)
    f.cyl("bottle_neck", mk, lx, ly, z0 + 26.0, z0 + 36.0, 1.8)
    bump("bottles")


def fire_pit(f, rng):
    """The sunken fire pit at the frame centre: a steel plate sunk into the sand, a charcoal
    bed on it, a steel liner and a stone ring with a pebble ring round it, stacked charred logs,
    embers and still flame cones. Every piece stands on or in the sand (local z 0); nothing
    floats."""
    f.cyl("fire_plate", "dark_metal", 0.0, 0.0, -6.0, 8.0, 100.0)
    f.cyl("fire_coal", "black", 0.0, 0.0, 8.0, 12.0, 94.0)
    f.cyl("fire_ash", "stone_light", 0.0, 0.0, 12.0, 13.0, 66.0)
    for i in range(16):       # steel liner ring inside the stone ring, one segment at a time
        a = math.radians(i * 22.5)
        f.boxc("fire_liner", "dark_metal", 98.0 * math.cos(a), 98.0 * math.sin(a), 9.0,
               4.0, 36.0, 18.0, yaw=math.degrees(a))
        bump("fire liner segments")
    for i in range(12):       # rounded boulders, not blocks: half sunk in the sand
        a = math.radians(i * 30.0 + 15.0)
        rr = 122.0 + rng.uniform(-4.0, 4.0)
        s = rng.uniform(0.92, 1.08)
        f.ell("fire_stone", "stone", rr * math.cos(a), rr * math.sin(a), 8.0 + rng.uniform(-2.0, 2.0),
              20.0 * s, 30.0 * s, 16.0 * s, yaw=math.degrees(a) + rng.uniform(-4.0, 4.0))
        bump("fire stones")
    for i in range(16):
        a = math.radians(i * 22.5)
        f.ell("fire_pebble", "stone_light" if i % 2 else "stone",
              164.0 * math.cos(a), 164.0 * math.sin(a), 3.0, 18.0, 14.0, 9.0, yaw=math.degrees(a))
        bump("fire pebbles")
    for k, ang in enumerate((15.0, 75.0, 135.0)):
        zc = 19.0 + 3.0 * k
        f.rod("fire_log", "black", 0.0, 0.0, zc, 120.0, 9.0, yaw=ang, pitch=90.0)
        bump("fire logs")
        ar = math.radians(ang)
        for sgn in (-1.0, 1.0):   # ember glow at each log end
            f.ell("fire_log_end", "bulb_amber", sgn * 60.0 * math.cos(ar), sgn * 60.0 * math.sin(ar),
                  zc, 7.0, 7.0, 4.0)
            bump("fire log ends")
    for i in range(10):
        a = math.radians(i * 36.0 + 18.0)
        rr = 42.0 if i < 6 else 72.0
        f.ell("fire_ember", "bulb_amber", rr * math.cos(a), rr * math.sin(a),
              17.0 if i < 6 else 14.0, 9.0, 7.0, 5.0)
        bump("fire embers")
    f.cone("flame_outer", "bulb_amber", 0.0, 0.0, 12.0, 78.0, 24.0)
    f.cone("flame_inner", "bulb_warm", 5.0, -3.0, 12.0, 60.0, 13.0)
    f.cone("flame_side", "bulb_amber", -16.0, 12.0, 12.0, 50.0, 10.0, yaw=70.0)
    bump("flames", 3)
    # a galvanised sand bucket by the pit (a real fire-pit fixture), clear of the east bench
    f.cyl("fire_bucket", "steel", 190.0, 150.0, 0.0, 24.0, 13.0)
    f.cyl("fire_bucket_band", "brass", 190.0, 150.0, 18.0, 21.0, 13.5)
    f.cyl("fire_bucket_sand", "sand", 190.0, 150.0, 24.0, 27.0, 11.0)
    bump("sand buckets")
    bump("fire pits")
    f.light("fire_light", 0.0, 0.0, 170.0, 60.0, 900.0, (255, 150, 80))


def low_sofa(f, cx, cy, facing):
    """A low 220 cm outdoor sofa centred at (cx, cy) facing `facing` degrees in the frame
    plane (0 = +lx): charcoal frame, two cream seat cushions, two back cushions against a back
    panel, end arms and teal/navy throw pillows. Footprint 88 deep x 220 wide."""
    g = f.sub(cx, cy, yaw=facing)
    for a in (-30.0, 30.0):
        for b in (-90.0, 90.0):
            g.box("sofa_leg", "black", a, b, 0.0, 12.0, 8.0, 8.0)
            g.box("sofa_ferrule", "brass", a, b, 0.0, 2.0, 9.0, 9.0)   # a brass foot cap on each leg
    g.box("sofa_base", "black", -6.0, 0.0, 12.0, 40.0, 76.0, 192.0)
    g.box("sofa_backpanel", "black", -38.0, 0.0, 40.0, 84.0, 14.0, 192.0)
    for b in (-103.0, 103.0):
        g.box("sofa_arm", "black", -2.0, b, 12.0, 62.0, 80.0, 14.0)   # caps the base end, 96 to 110
    for b, mk in ((-48.0, "teal"), (48.0, "navy")):
        g.box("sofa_seat", "cream", 2.0, b, 40.0, 52.0, 62.0, 96.0)    # the two cushions butt at the centre
        g.box("sofa_backcush", "cream", -23.0, b, 52.0, 84.0, 16.0, 96.0)
        g.ell("sofa_pillow", mk, -6.0, b * 1.15, 69.0, 8.0, 17.0, 17.0, yaw=8.0 if b < 0 else -8.0)
    bump("sofas")


def driftwood_bench(f, cx, cy, facing):
    """A driftwood-look bench centred at (cx, cy) facing `facing`: paired pale grey logs with
    cut end discs on stump legs and a long cream pad. Footprint 70 deep x 210 wide."""
    g = f.sub(cx, cy, yaw=facing)
    for off in (-18.0, 18.0):
        g.rod("bench_log", "render", off, 0.0, 30.0, 210.0, 17.0, roll=90.0)
        for sgn in (-1.0, 1.0):
            g.rod("bench_end", "render", off, sgn * 106.5, 30.0, 3.0, 17.0, roll=90.0)
        bump("bench logs")
    for b in (-75.0, 75.0):
        g.cyl("bench_stump", "render", 0.0, b, -4.0, 13.0, 15.0)     # stops at the log underside (13)
    g.box("bench_pad", "cream", 0.0, 0.0, 47.0, 57.0, 58.0, 180.0)
    bump("driftwood benches")


def ground_lantern(f, lx, ly):
    """A corner ground lantern: dark posts and cap round a warm bulb, standing on the sand."""
    f.cyl("lantern_base", "dark_metal", lx, ly, -2.0, 4.0, 17.0)
    for a in (-11.0, 11.0):
        for b in (-11.0, 11.0):
            f.box("lantern_post", "black", lx + a, ly + b, 4.0, 38.0, 3.0, 3.0)
    f.ell("lantern_bulb", "bulb_warm", lx, ly, 21.0, 8.0, 8.0, 11.0)
    for sx_, sy_ in ((13.0, 0.0), (-13.0, 0.0), (0.0, 13.0), (0.0, -13.0)):   # glazed on four sides
        f.box("lantern_glass", "glass", lx + sx_, ly + sy_, 4.0, 38.0,
              1.0 if sy_ else 18.0, 18.0 if sy_ else 1.0)
        bump("lantern glass panes")
    f.box("lantern_cap", "dark_metal", lx, ly, 38.0, 42.0, 26.0, 26.0)
    f.box("lantern_finial", "black", lx, ly, 42.0, 47.0, 8.0, 8.0)
    bump("lanterns")


def side_table(f, lx, ly):
    """A small round side table with a bottle, between a sofa end and a bench end."""
    f.cyl("table_base", "dark_metal", lx, ly, -2.0, 4.0, 20.0)
    f.cyl("table_stem", "black", lx, ly, 4.0, 52.0, 3.0)
    f.cyl("table_collar", "brass", lx, ly, 52.0, 54.0, 5.0)
    f.cyl("table_top", "stone_white", lx, ly, 54.0, 58.0, 26.0)
    bottle_on(f, lx + 8.0, ly - 6.0, 58.0)
    bump("side tables")


def drinks_cart(f):
    """The drinks cart on the landward edge (centre lx 0, ly 535), front facing the fire
    (-ly): black cabinet with a stone top, four wheels rolling along lx, a push handle on
    the short east end, bottles, glasses, an ice bucket, a fruit bowl and a shaker on top,
    DRINKS lettering lit on the front face."""
    cx, cy = 0.0, 535.0
    f.box("cart_body", "black", cx, cy, 22.0, 84.0, 150.0, 54.0)
    f.box("cart_shelf", "steel", cx, cy, 18.0, 22.0, 140.0, 60.0)
    f.box("cart_top", "stone_white", cx, cy, 84.0, 90.0, 164.0, 66.0)
    for sy_ in (-1.0, 1.0):     # brass lip under the stone top, outside the cabinet
        f.box("cart_top_trim", "brass", cx, cy + sy_ * 28.5, 82.0, 84.0, 160.0, 3.0)
    for sx_ in (-1.0, 1.0):
        f.box("cart_top_trim", "brass", cx + sx_ * 76.5, cy, 82.0, 84.0, 3.0, 60.0)
    f.box("cart_led", "warm_glow", cx, cy - 29.0, 70.0, 74.0, 130.0, 4.0)
    f.text("cart_sign", "DRINKS", cx, cy - 31.0, 80.0, 18.0, (255, 214, 160), yaw=-90.0)
    f.box("cart_drawer", "dark_metal", cx, cy - 29.0, 46.0, 64.0, 116.0, 4.0)
    f.box("cart_drawer_pull", "brass", cx, cy - 32.0, 54.0, 56.0, 30.0, 2.0)
    for a in (-62.0, 62.0):
        for b in (-20.0, 20.0):
            f.box("cart_leg", "dark_metal", cx + a, cy + b, 0.0, 18.0, 6.0, 6.0)
    for a in (-78.0, 78.0):
        f.rod("cart_axle", "steel", cx + a, cy, 17.0, 52.0, 2.5, roll=90.0)
        for b in (-22.0, 22.0):
            f.rod("cart_wheel", "black", cx + a, cy + b, 17.0, 7.0, 17.0, roll=90.0)
            f.rod("cart_hub", "brass", cx + a, cy + b, 17.0, 9.0, 5.0, roll=90.0)
    for b in (-18.0, 18.0):     # push handle on the short east end, wheels rolling along lx
        f.bar("cart_handle_arm", "steel", cx + 75.0, cy + b, 80.0, cx + 125.0, cy + b, 100.0, 4.0)
    f.rod("cart_handle", "steel", cx + 125.0, cy, 100.0, 44.0, 3.0, roll=90.0)
    # a brass towel rail on the west end with a folded cream towel
    f.rod("cart_towel_rail", "brass", cx - 78.0, cy, 64.0, 44.0, 1.6, roll=90.0)
    f.box("cart_towel", "cream", cx - 78.5, cy, 36.0, 64.0, 2.0, 28.0)
    f.box("cart_towel", "cream", cx - 76.5, cy, 36.0, 58.0, 2.0, 28.0)
    # on top: ice bucket with a bottle, three bottles, two glasses, a fruit bowl, a shaker
    f.cyl("cart_bucket", "steel", cx - 52.0, cy, 90.0, 106.0, 12.0)
    bottle_on(f, cx - 52.0, cy, 102.0, mk="glass_teal")
    for lx_c, mk in ((-20.0, "glass_teal"), (2.0, "bulb_amber"), (24.0, "render")):
        bottle_on(f, cx + lx_c, cy, 90.0, mk=mk)
    for lx_c in (34.0, 41.0):
        f.cyl("cart_glass", "glass_teal", cx + lx_c, cy, 90.0, 99.0, 3.5)
    f.cyl("cart_bowl", "brass", cx + 58.0, cy, 90.0, 97.0, 12.0)
    for dx, dy in ((-4.0, 0.0), (4.0, -2.0), (0.0, 4.0)):
        f.ell("cart_fruit", "fruit_orange", cx + 58.0 + dx, cy + dy, 100.0, 5.0, 5.0, 5.0)
        bump("cart fruit")
    f.cyl("cart_shaker", "steel", cx + 72.0, cy, 90.0, 104.0, 4.0)
    # two bottles lying on the lower shelf, necks toward the east end
    for lx_c in (-30.0, 30.0):
        f.rod("cart_shelf_bottle", "glass_teal", cx + lx_c, cy, 26.5, 40.0, 4.5, pitch=90.0)
        f.rod("cart_shelf_neck", "glass_teal", cx + lx_c + 25.0, cy, 26.5, 10.0, 1.8, pitch=90.0)
        bump("shelf bottles")
    bump("drinks carts")


def entrance_sign(f, name):
    """The circle's low entrance sign on the landward-west sand: two stone piers and a lit
    panel facing landward (+ly), clear of the landward steps (which sit at lx +250)."""
    cx, cyy = -380.0, 560.0
    plen = min(340.0, max(240.0, len(name) * 26.0 * 0.72 + 70.0))
    for sgn in (-1.0, 1.0):
        f.box("sign_pier", "stone", cx + sgn * (plen / 2.0 + 15.0), cyy, -2.0, 150.0, 30.0, 30.0)
        f.box("sign_pier_cap", "stone_white", cx + sgn * (plen / 2.0 + 15.0), cyy, 150.0, 158.0, 36.0, 36.0)
    f.box("sign_panel", "dark_metal", cx, cyy, 62.0, 150.0, plen, 16.0)
    f.box("sign_frame", "brass", cx, cyy, 56.0, 62.0, plen, 20.0)
    f.box("sign_frame", "brass", cx, cyy, 150.0, 156.0, plen, 20.0)
    f.box("sign_trim", "warm_glow", cx, cyy + 9.0, 64.0, 70.0, plen - 20.0, 3.0)
    f.text("sign_name", name, cx, cyy + 12.0, 108.0, 26.0, (255, 226, 180), yaw=90.0)   # faces landward (+ly)
    bump("entrance signs")


def palm(b, f, lx, ly, rng):
    """A real SM_ext_palm on the sand (its own materials), skipped when the mesh didn't load."""
    if "palm" not in MS:
        return
    x, y = f.world(lx, ly)
    b.mesh("palm", MESH["palm"], None, x, y, f.oz, f.yaw + rng.uniform(-25.0, 25.0), s=rng.uniform(1.0, 1.15))
    bump("palms")


def build_circle(clear, rng, name, spot, min_z):
    """One whole fire-pit circle on its own Batch. Raises on any builder error (the caller
    discards the circle)."""
    b = Batch()
    mn = spot["mn"]
    f = Frame(b, spot["cx"], spot["cy"], spot["mx"] + SAND_OVER, spot["yaw"])
    platform(b, f, mn)
    fire_pit(f, rng)
    low_sofa(f, 0.0, -300.0, 90.0)          # seaward sofa, facing the fire (+ly)
    low_sofa(f, 0.0, 300.0, -90.0)          # landward sofa, facing seaward over the fire
    driftwood_bench(f, -300.0, 0.0, 0.0)    # west bench, facing the fire (+lx)
    driftwood_bench(f, 300.0, 0.0, 180.0)   # east bench, facing the fire (-lx)
    for lx_c, ly_c in ((-430.0, -430.0), (430.0, -430.0), (-430.0, 430.0), (430.0, 430.0)):
        ground_lantern(f, lx_c, ly_c)
    palm(b, f, -530.0, -430.0, rng)         # real palms at the seaward corners, clear of the lanterns
    palm(b, f, 530.0, -430.0, rng)
    side_table(f, -300.0, 300.0)
    side_table(f, 300.0, -300.0)
    drinks_cart(f)
    entrance_sign(f, name)
    f.light("circle_light", 0.0, 0.0, 260.0, 50.0, 1100.0, (255, 190, 130))
    step_flight(clear, f, 250.0, FP_LY1 + RIM, 0.0, 1.0, 320.0, min_z, f"{name} landward steps")
    step_flight(clear, f, -250.0, FP_LY0 - RIM, 0.0, -1.0, 320.0, min_z, f"{name} seaward steps")
    bump("circles")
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
    """True when a traced hit names a surface a sand bed may stand on (never water, a road, a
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
    the footprint: seaward is local -ly (toward the water in every bay system)."""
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
    """The first `want` accepted spots on the north pad's natural shore (yaw 180: landward
    south, water probed to the north), scanning south to north, west to east."""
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
            if any(math.hypot(cx - s["cx"], cy - s["cy"]) < 3500.0 for s in found):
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
    for step in (500.0, 1000.0, 1500.0, 2000.0):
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
            if any(math.hypot(cx - s["cx"], cy - s["cy"]) < 3500.0 for s in found):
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
            break        # one circle per block; move on so the circles spread over the resort
    return found


def _ang_diff(a, b):
    d = (a - b) % 360.0
    return 360.0 - d if d > 180.0 else d


def channel_candidates(side, u0):
    """(u, offset degrees, x, y) candidates nearest the plan target, in channel coordinates
    (beach_channel.py's candidate_centres)."""
    v_tgt = side * u0 * math.tan(math.radians(18.0))
    out = []
    for du in (0.0, -5000.0, 5000.0, -10000.0, 10000.0, -15000.0, 15000.0, -20000.0, 20000.0):
        u = u0 + du
        if u < 44000.0 or u > 98000.0:
            continue
        for off in (18.0, 20.0, 16.0, 21.0, 15.0, 22.0):
            v = side * u * math.tan(math.radians(off))
            x = u * _CH_DIR[0] + v * _CH_PERP[0]
            y = u * _CH_DIR[1] + v * _CH_PERP[1]
            out.append((math.hypot(u - u0, v - v_tgt), u, off, x, y))
    out.sort()
    return [(u, off, x, y) for _, u, off, x, y in out]


def find_channel_spots(clear, want, tally):
    """Accepted spots on the channel coves, one per plan in CHANNEL_PLANS order until `want`
    are found. Yaw puts local -ly (seaward) across the channel toward its centreline:
    side +1 faces -50 degrees, so yaw 40; side -1 faces 130 degrees, so yaw 220."""
    found = []
    for side, u0 in CHANNEL_PLANS:
        if len(found) >= want:
            break
        yaw = 40.0 if side > 0 else 220.0
        tried = 0
        for (u, off, cx, cy) in channel_candidates(side, u0):
            if len(found) >= want:
                break
            if tried >= 18:      # nearest 18 candidates per cove plan; the rest are logged by the cap
                tally["channel candidates past the nearest 18"] = tally.get(
                    "channel candidates past the nearest 18", 0) + 1
                break
            tried += 1
            if any(math.hypot(cx - s["cx"], cy - s["cy"]) < 4000.0 for s in found):
                continue
            got, reason = try_spot(clear, cx, cy, yaw, MAX_RANGE_CHANNEL, MIN_DRY_Z,
                                   f"channel cove u {u:.0f} off {off:.0f}")
            if got is None:
                tally[reason] = tally.get(reason, 0) + 1
                continue
            mn, mx, aabb = got
            if mx + SAND_OVER > BAY_WATER_Z + CHANNEL_OVER_WATER:
                tally["channel sand top over 14 m above the water"] = tally.get(
                    "channel sand top over 14 m above the water", 0) + 1
                continue
            if not water_probe_bay(cx, cy, yaw):
                tally["no channel water within 120 m seaward"] = tally.get(
                    "no channel water within 120 m seaward", 0) + 1
                continue
            found.append({"cx": cx, "cy": cy, "yaw": yaw, "mn": mn, "mx": mx, "aabb": aabb,
                          "max_range": MAX_RANGE_CHANNEL,
                          "where": f"channel cove side {side} u {u:.0f} off {off:.0f}"})
            break        # one circle per cove plan; move on so the circles spread over the coves
    return found


def find_far_spots(clear, want, tally):
    """The first `want` accepted spots on the far coast's polar ring (angles outside the sea-
    channel sector, radii nearest the shore first; yaw = angle - 90 puts the water probe
    seaward toward the tower)."""
    found = []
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
        if len(found) >= want:
            break
        yaw = ang - 90.0
        th = math.radians(ang)
        for rad in FAR_RADII:
            if len(found) >= want:
                break
            cx, cy = rad * math.cos(th), rad * math.sin(th)
            if any(math.hypot(cx - s["cx"], cy - s["cy"]) < 4000.0 for s in found):
                continue
            got, reason = try_spot(clear, cx, cy, yaw, MAX_RANGE_FAR, MIN_DRY_Z, "far coast")
            if got is None:
                tally[reason] = tally.get(reason, 0) + 1
                continue
            if not water_probe_bay(cx, cy, yaw):
                tally["no bay water within 120 m seaward"] = tally.get("no bay water within 120 m seaward", 0) + 1
                continue
            mn, mx, aabb = got
            found.append({"cx": cx, "cy": cy, "yaw": yaw, "mn": mn, "mx": mx, "aabb": aabb,
                          "max_range": MAX_RANGE_FAR,
                          "where": f"far coast angle {ang:.0f} deg radius {rad:.0f}"})
            break        # one circle per spoke angle; move on so the circles spread along the coast
    return found


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    load_materials()            # before anything is destroyed: a missing asset stops the run intact
    load_meshes()               # likewise; a missing palm mesh only skips the palms
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
    log(f"destroyed previous {P}* actors (this run only)")
    # allow_water: the north, channel and far shores sit inside city_clear's coarse WATER plan
    # rectangles; the dry traces, level check and water probes in try_spot/water_probe_* keep
    # every piece on dry land (beach_north_pad.py / beach_far_coast.py / par_muscle_beach.py
    # precedent).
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

    def fold_tally(tally):
        for k, v in tally.items():
            tally_all[k] = tally_all.get(k, 0) + v

    # (name, spot, min_z for its step flights) in build order:
    # north shore x2, resort x2, channel x2, far coast x2
    plan = []
    tally = {}
    north = find_north_spots(clear, 2, tally)
    for spot in north:
        plan.append((NAMES[len(plan)], spot, MIN_DRY_Z))
    if len(north) < 2:
        log(f"north shore: {len(north)} of 2 circles found")
    fold_tally(tally)
    tally = {}
    resort = find_resort_spots(clear, 2, tally)
    for spot in resort:
        plan.append((NAMES[len(plan)], spot, None))
    if len(resort) < 2:
        log(f"Lagoon Resort: {len(resort)} of 2 circles found")
    fold_tally(tally)
    tally = {}
    channel = find_channel_spots(clear, 2, tally)
    for spot in channel:
        plan.append((NAMES[len(plan)], spot, MIN_DRY_Z))
    if len(channel) < 2:
        log(f"channel coves: {len(channel)} of 2 circles found")
    fold_tally(tally)
    tally = {}
    far = find_far_spots(clear, 2, tally)
    for spot in far:
        plan.append((NAMES[len(plan)], spot, MIN_DRY_Z))
    if len(far) < 2:
        log(f"far coast: {len(far)} of 2 circles found")
    fold_tally(tally)

    for name, spot, min_z in plan:
        rng = random.Random(5620 + len(built))
        # re-check the exact footprint now (earlier circles' claims included) before building
        got, reason = try_spot(clear, spot["cx"], spot["cy"], spot["yaw"],
                               spot["max_range"], min_z, name)
        if got is None:
            log(f"skip {name}: spot no longer clear ({reason})")
            SKIPPED.append(name)
            continue
        mn, mx, aabb = got
        if (mn, mx, aabb) != (spot["mn"], spot["mx"], spot["aabb"]):
            log(f"  {name}: re-check ground {spot['mn']:.0f}..{spot['mx']:.0f} -> "
                f"{mn:.0f}..{mx:.0f}, building on the re-check")
            spot = dict(spot, mn=mn, mx=mx, aabb=aabb)
        try:
            built_batch = build_circle(clear, rng, name, spot, min_z)
        except Exception:
            log(f"builder failed for {name} (circle discarded, nothing merged)\n{traceback.format_exc()}")
            SKIPPED.append(name)
            continue
        master.merge(built_batch)
        for step_box in built_batch.claims:      # the step flights, only now that the circle is accepted
            clear.claim(*step_box)
        claim_and_log(name, spot)
        log(f"  {name}: sand top z {spot['mx'] + SAND_OVER:.0f}, frame yaw {spot['yaw']:.0f}")
    master.flush()
    log(f"circles built: {len(built)} ({', '.join(n for n, _ in built) or 'none'})")
    log(f"skipped: {len(SKIPPED)} ({', '.join(SKIPPED) or 'none'})")
    if tally_all:
        log("skip reasons: " + "; ".join(f"{k} ({v})" for k, v in sorted(tally_all.items())))
    for key in ("circles", "plinth decks", "sand beds", "step flights", "fire pits", "fire liner segments",
                "fire stones", "fire pebbles", "fire logs", "fire log ends", "fire embers", "flames",
                "sand buckets",
                "sofas", "driftwood benches", "bench logs", "lanterns", "lantern glass panes", "palms",
                "side tables", "bottles", "drinks carts", "cart fruit", "shelf bottles", "entrance signs",
                "signs", "lights"):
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
