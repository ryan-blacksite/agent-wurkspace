"""par_beach_pavilion_restaurants (SWARM.md job 910, label prefix pbprx_, folder City/Paradise/BeachPavilions):
Beach pavilion restaurants: open pavilions on the sand with long tables, a grill bar and lanterns.

Job row, word for word: "Beach pavilion restaurants: open pavilions on the sand with long
tables, a grill bar and lanterns | `pbprx_` | `City/Paradise/BeachPavilions` |  | open"

Ryan (Dec 13, utopia rule, word for word): "We need to remember this needs to be utopia. Tons of
places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai + Vegas +
Miami + bougie Chicago + Rodeo drive + Hawaii paradise ... all loaded with places to hang out and
enjoy the ambiance of that place while talking to others. This is a virtual world!"
Ryan (Dec 13, beaches, word for word): "Get some nice beaches with all kinds of nice beach side
pools with bars in the pools and seating area's and gazebos and cabanas and that nice shit on
the beaches."

Governing rules (City build-out Dec 11 jobs 24-33, Wonders/night-lights add-only): additions only,
your own prefix and folder, city_clear.Clearance before every piece, stand on clear.ground(x, y),
skip and log where that finds nothing usable. Invented names, no people, no real brands, no browns
on furniture, never Ryan's tower, never inside another job's footprint, keep clear of every earlier
paradise, hangout and beach job's pieces. This job sits on sand only and never cuts a beach
from 318-323 (271 included).

What it builds (found at run time, nothing guessed in advance): up to four pavilion restaurants
in two cove systems tried in order - two on the channel coves (beach_channel.py's (u, offset)
candidates at 15-22 degrees off the city_ocean.py centreline, heading HC 40 degrees, u 44-98 km
along the channel) and two on the far coast (tower_city_bay.coast()'s polar ring outside the
north-east channel sector). Each restaurant is a level sand bed 26.0 m x 18.0 m on a pale stone
plinth whose top follows the traced ground (sand top 16 cm over the highest traced point, plinth
buried 100 cm under the lowest), pale-stone coping round the plinth, and on the sand:
  - an open timber pavilion: six dark posts with brass collars, a shallow gabled cream canvas
    roof with ridge roll and eave trim, no walls, a lit name sign hung from the front beam;
  - three long communal tables under the roof (teak tops, dark legs, benches both sides),
    each set with plates, glasses and shared platters and bottles;
  - a grill bar on the landward side: a dark counter with a stone top and LED strip, a grill
    grate with embers and a glow strip, back shelves with lit bottles, four round stools, an
    ice bucket and glasses on the counter;
  - lanterns: four ground lanterns (dark posts, cap, warm bulb) round the sand bed and four
    tall torch posts round the corners (two carrying a real warm light), plus four festoon
    poles with sagging string wires and warm bulbs over the restaurant;
  - a low entrance sign with the restaurant's invented name on stone piers, stone steps down
    from the plinth at the landward and seaward edges where it stands proud, and two shadowless
    warm lights (one over the tables, one over the grill).
All repeated parts are instanced (one actor per part+material, the par_beach_fire_pits.py /
par_beach_bonfire_lounges.py Batch pattern); no engine-cube actors are spawned one by one and no
generated meshes are built. Existing materials only, first choice first, every path checked under
unreal/Content/ on this branch; a missing one stops the run before anything is destroyed.

Where (found at run time): a candidate is accepted only when every traced point under the plinth
is a trusted dry surface, level to 220-320 cm (per system), never water, a road, a roof or
furniture, clear of the River Walk keep-out (rw_keepout) at its centre and corners, never on a
beach a beach-club job built (the traced hit there is one of bchbx_/bchnx_/bchex_/bchfx_/bchcx_/
bchrx_/hbcx_, so 318-323's and 271's beaches are never cut), and clear of every other job's
footprint (city_clear.Clearance.is_clear over the whole plinth). Both searches lie inside
city_clear's coarse WATER plan rectangles, so the Clearance is built with allow_water=True (the
beach_north_pad.py / beach_far_coast.py / par_muscle_beach.py precedent); the dry traces, the
level check and the water probes are what keep every piece out of the water and on land. One
restaurant per name, in order; a system that finds nothing is logged and skipped, and the run ends
cleanly with what fit.

Safety: the only actors ever destroyed are pbprx_* from a previous run of this script (destroyed
after every material has loaded, so a missing asset leaves the old build intact). Nothing existing
is moved, hidden, re-materialled or deleted; nothing is hidden by this job.

Run in the live editor (PC session only):
    py "Scripts/par_beach_pavilion_restaurants.py"
Log: par_beach_pavilion_restaurants.txt next to this script. Safe to re-run (destroys only pbprx_* first).
Model: Muse Spark 1.3 Contributor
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
import rw_keepout as RWK  # noqa: E402

P = "pbprx_"
FOLDER = "City/Paradise/BeachPavilions"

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
    "timber": [SF + "MI_SF_Deck", SF + "MI_SF_IntWood"],
    "teak": [LX + "M_Lifex_Teak", SF + "MI_SF_Deck"],
    "glass_teal": ["/Game/Bay/MI_Bay_GlassTeal", SF + "MI_SF_Glass"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "warm_glow": [SG + "M_SGN_GlowWarm", RB + "M_RB_Lantern"],
    "cream": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "fruit_orange": [LX + "M_Lifex_FruitOrange", LX + "M_Lifex_FruitRed"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

# Invented names only (never a real business). One per restaurant, taken in order.
NAMES = ["SALT PAVILION", "TIDE GRILL", "DUNE TABLE", "COVE KITCHEN"]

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
MIN_DRY_Z = BAY_WATER_Z + 8.0   # shore footprint traces must stay above this

# Site footprint in the local frame (origin at the restaurant centre, lx along the shore, ly
# across it, landward on the +ly side and seaward on -ly): 26 m x 18 m sand bed and rim.
FP_LX0, FP_LX1 = -1300.0, 1300.0
FP_LY0, FP_LY1 = -900.0, 900.0
FP_W = FP_LX1 - FP_LX0               # 2600
FP_D = FP_LY1 - FP_LY0               # 1800
SITE_H = 800.0         # build height claimed over a restaurant (roof, signs and lights top it)

SAND_LX, SAND_LY = 1300.0, 900.0     # sand bed half sizes: 26.0 m x 18.0 m

MAX_RANGE_CHANNEL = 320.0
MAX_RANGE_FAR = 220.0
CHANNEL_OVER_WATER = 1400.0   # channel sand top at most this far over the water (beach_channel)
CHANNEL_HEADING = 40.0               # city_ocean.py sea channel, degrees
CHANNEL_EXCLUDE = 24.0               # half width 12 + falloff 10, plus margin (beach_far_coast)
FAR_RADII = (42000.0, 44000.0, 46000.0, 48000.0, 50500.0, 53000.0, 56000.0, 59000.0, 62000.0)
_CH_DIR = (math.cos(math.radians(CHANNEL_HEADING)), math.sin(math.radians(CHANNEL_HEADING)))
_CH_PERP = (-math.sin(math.radians(CHANNEL_HEADING)), math.cos(math.radians(CHANNEL_HEADING)))
CHANNEL_PLANS = ((1, 48000.0), (-1, 56000.0))  # (side, u0) cove targets, one each

# Pavilion centre (seaward half) and grill bar centre (landward side) in the local frame.
PAV_CX, PAV_CY = 0.0, -150.0
GRILL_CX, GRILL_CY = 0.0, 620.0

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
    a.set_actor_label(P + label)   # first: a failure below still leaves a pbprx_ actor to clean up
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
             "jar", "fruit", "cup", "glass")


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights.
    flush() makes one ISM actor per queue. A restaurant builds into its own Batch, merged only
    if its spot checks out, so a failed restaurant leaves nothing behind."""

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
    """A label that is unique in the run (a re-run destroys all pbprx_ actors first, so per-run is enough)."""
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
    """A small warm point light, no shadows (Map Check: no lights cast shadows they don't need)."""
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
    """The restaurant's stone plinth under the whole footprint (top 12 cm under the frame's oz,
    the sand top = highest traced ground + SAND_OVER), one sand bed on it (top = local z 0),
    pale coping on the plinth edges. The frame must already stand at the sand-top z."""
    sand_top = f.oz
    plinth_top = sand_top - 12.0
    pw, pd = FP_W + 2 * RIM, FP_D + 2 * RIM
    b.box("plinth", "stone", f.ox, f.oy, (mn - PLINTH_BELOW + plinth_top) / 2.0,
          pw, pd, plinth_top - (mn - PLINTH_BELOW), f.yaw)
    f.box("sand_bed", "sand", 0.0, 0.0, -12.0, 0.0, FP_W, FP_D)
    lx0, lx1 = FP_LX0 - RIM, FP_LX1 + RIM
    ly0, ly1 = FP_LY0 - RIM, FP_LY1 + RIM
    f.box("coping", "stone_white", (lx0 + lx1) / 2.0, ly0 + 15.0, -12.0, 4.0, lx1 - lx0, 30.0)
    f.box("coping", "stone_white", (lx0 + lx1) / 2.0, ly1 - 15.0, -12.0, 4.0, lx1 - lx0, 30.0)
    f.box("coping", "stone_white", lx0 + 15.0, (ly0 + ly1) / 2.0, -12.0, 4.0, 30.0, ly1 - ly0 - 60.0)
    f.box("coping", "stone_white", lx1 - 15.0, (ly0 + ly1) / 2.0, -12.0, 4.0, 30.0, ly1 - ly0 - 60.0)
    bump("plinth decks")
    bump("sand beds")


def step_flight(clear, f, edge_lx, edge_ly, out_lx, out_ly, width, min_z, what):
    """Stone steps from a plinth edge down to the traced ground, when it stands proud."""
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


# ------------------------------------------------------------------ furniture
def bottle_on(f, lx, ly, z0, mk="glass_teal"):
    """One bottle with a neck, standing on a surface at z0."""
    f.cyl("bottle", mk, lx, ly, z0, z0 + 26.0, 4.5)
    f.cyl("bottle_neck", mk, lx, ly, z0 + 26.0, z0 + 36.0, 1.8)
    bump("bottles")


def place_setting(f, lx, ly, z0):
    """One dinner setting on a table top at z0: a plate and a glass."""
    f.cyl("plate", "stone_white", lx, ly, z0, z0 + 3.0, 11.0)
    f.cyl("glass", "glass_teal", lx + 16.0, ly - 8.0, z0 + 3.0, z0 + 13.0, 3.5)
    bump("place settings")


def long_table(f, lx, ly, length=700.0):
    """One long communal table running along local x, top at 75, benches both sides at 45,
    set with plates, glasses, shared platters and bottles."""
    f.box("table_leg", "black", lx - length / 2.0 + 40.0, ly, 0.0, 71.0, 10.0, 90.0)
    f.box("table_leg", "black", lx + length / 2.0 - 40.0, ly, 0.0, 71.0, 10.0, 90.0)
    f.box("table_top", "teak", lx, ly, 71.0, 79.0, length, 110.0)
    for sgn in (-1.0, 1.0):
        f.box("bench_seat", "teak", lx, ly + sgn * 95.0, 41.0, 49.0, length - 60.0, 36.0)
        f.box("bench_leg", "black", lx - length / 2.0 + 80.0, ly + sgn * 95.0, 0.0, 41.0, 8.0, 30.0)
        f.box("bench_leg", "black", lx + length / 2.0 - 80.0, ly + sgn * 95.0, 0.0, 41.0, 8.0, 30.0)
    n_set = int(length // 175.0)
    for i in range(n_set):
        sx = lx - (n_set - 1) * 175.0 / 2.0 + i * 175.0
        place_setting(f, sx, ly - 28.0, 79.0)
        place_setting(f, sx, ly + 28.0, 79.0)
    for i, off in enumerate((-length / 4.0, 0.0, length / 4.0)):
        f.cyl("platter", "stone_white", lx + off, ly, 79.0, 84.0, 16.0)
        for dx, dy in ((-5.0, 0.0), (5.0, -3.0), (0.0, 5.0)):
            f.ell("platter_food", "fruit_orange", lx + off + dx, ly + dy, 86.0, 5.0, 5.0, 5.0)
            bump("platter food")
        bottle_on(f, lx + off + 40.0, ly + 20.0, 79.0,
                  mk="glass_teal" if i % 2 == 0 else "bulb_amber")
    bump("long tables")


def pavilion(f, name):
    """The open timber pavilion over the tables: six dark posts with brass collars, a shallow
    gabled cream canvas roof with ridge roll and eave trim, no walls, and the lit name sign
    hung from the seaward beam facing the water."""
    cx, cy = PAV_CX, PAV_CY
    hw, hd = 950.0, 600.0          # roof half sizes: 19.0 m x 12.0 m
    for dx in (-hw + 60.0, 0.0, hw - 60.0):
        for dy in (-hd + 60.0, hd - 60.0):
            f.cyl("pav_post", "black", cx + dx, cy + dy, 0.0, 300.0, 11.0)
            f.cyl("pav_collar", "brass", cx + dx, cy + dy, 282.0, 292.0, 13.0)
            f.box("pav_foot", "dark_metal", cx + dx, cy + dy, -2.0, 4.0, 30.0, 30.0)
            bump("pavilion posts")
    # shallow gable: two sloped cream planes meeting at a ridge running along lx, each rolled
    # 14 degrees about local x so its vertical span is ~160 with the eave edge at ~280 resting
    # just over the 300 cm post tops (roll, not pitch: the slope runs across ly toward the ridge)
    for sgn in (-1.0, 1.0):
        f.box("pav_roof", "cream", cx, cy + sgn * (hd / 2.0 + 20.0), 354.0, 366.0,
              2 * hw + 120.0, hd + 60.0, roll=-sgn * 14.0)
        bump("pavilion roof planes")
    f.rod("pav_ridge", "cream", cx, cy, 434.0, 2 * hw + 140.0, 13.0, yaw=0.0, pitch=90.0)
    f.box("pav_eave", "dark_metal", cx, cy - (hd + 70.0), 268.0, 276.0, 2 * hw + 140.0, 10.0)
    f.box("pav_eave", "dark_metal", cx, cy + (hd + 70.0), 268.0, 276.0, 2 * hw + 140.0, 10.0)
    for dx in (-hw + 60.0, 0.0, hw - 60.0):
        f.bar("pav_brace", "timber", cx + dx, cy - (hd - 60.0), 252.0, cx + dx, cy - (hd - 160.0), 326.0, 8.0)
        f.bar("pav_brace", "timber", cx + dx, cy + (hd - 60.0), 252.0, cx + dx, cy + (hd - 160.0), 326.0, 8.0)
        bump("pavilion braces", 2)
    # lit name sign hung from the seaward beam, facing the water (-ly, yaw 270); the panel top
    # runs 2 cm into the beam so nothing floats
    f.box("pav_beam", "black", cx, cy - (hd - 60.0), 238.0, 250.0, 2 * hw - 120.0, 8.0)
    plen = min(700.0, max(360.0, len(name) * 26.0 * 0.72 + 70.0))
    f.box("pav_sign", "dark_metal", cx, cy - (hd - 60.0) - 4.0, 172.0, 240.0, plen, 6.0)
    f.box("pav_sign_trim", "warm_glow", cx, cy - (hd - 60.0) - 8.0, 178.0, 184.0, plen - 24.0, 3.0)
    f.text("pav_name", name, cx, cy - (hd - 60.0) - 12.0, 206.0, 24.0, (255, 226, 180), yaw=270.0)
    bump("pavilions")


def grill_bar(f, rng):
    """The grill bar on the landward side: a dark counter with a stone top and LED strip, a
    grill grate with embers and a glow strip, back shelves with lit bottles, four stools, and
    an ice bucket and glasses on the counter."""
    cx, cy = GRILL_CX, GRILL_CY
    # deck under the bar, 8 cm proud of the sand so nothing is coplanar
    f.box("grill_deck", "stone", cx, cy, 0.5, 8.5, 560.0, 340.0)
    bump("grill decks")
    f.box("grill_counter", "black", cx, cy - 60.0, 8.0, 100.0, 480.0, 70.0)
    f.box("grill_top", "table_top", cx, cy - 60.0, 100.0, 108.0, 500.0, 90.0)
    f.box("grill_led", "warm_glow", cx, cy - 98.0, 88.0, 94.0, 440.0, 4.0)
    # grill grate sunk into the counter top: dark grate, ember bed, glow strip
    f.box("grill_grate", "dark_metal", cx - 120.0, cy - 60.0, 106.0, 112.0, 180.0, 60.0)
    for i in range(5):
        f.ell("grill_ember", "bulb_amber", cx - 180.0 + i * 30.0 + rng.uniform(-3.0, 3.0),
              cy - 60.0 + rng.uniform(-14.0, 14.0), 116.0, 8.0, 6.0, 4.0)
        bump("grill embers")
    f.box("grill_glow", "warm_glow", cx - 120.0, cy - 60.0, 112.0, 113.5, 170.0, 50.0)
    # back shelves with lit bottles against the landward side
    for lvl in (140.0, 180.0, 220.0):
        f.box("grill_shelf", "steel", cx, cy + 90.0, lvl, lvl + 5.0, 420.0, 36.0)
    for i, off in enumerate((-180.0, -140.0, -100.0, -60.0, -20.0, 20.0, 60.0, 100.0, 140.0, 180.0)):
        mk = "glass_teal" if i % 2 == 0 else "bulb_amber"
        bottle_on(f, cx + off, cy + 90.0, 145.0 if i % 3 else 185.0, mk=mk)
    # on the counter: skewers resting by the grill, an ice bucket with a bottle, glasses
    for i, off in enumerate((-40.0, 0.0, 40.0)):
        f.rod("grill_skewer", "timber", cx + 120.0 + off, cy - 60.0, 109.5, 60.0, 1.5,
              yaw=0.0, pitch=90.0)
        for k in range(3):
            f.ell("grill_food", "fruit_orange", cx + 120.0 + off - 18.0 + k * 18.0, cy - 60.0,
                  113.0, 5.0, 5.0, 5.0)
            bump("grill food")
    f.cyl("grill_bucket", "steel", cx + 200.0, cy - 60.0, 108.0, 124.0, 12.0)
    bottle_on(f, cx + 200.0, cy - 60.0, 120.0, mk="glass_teal")
    for off in (10.0, 22.0):
        f.cyl("grill_glass", "glass_teal", cx + off, cy - 60.0, 108.0, 117.0, 3.5)
    # four round stools seaward of the counter, facing it
    for off in (-150.0, -50.0, 50.0, 150.0):
        sx, sy = cx + off, cy - 190.0
        f.cyl("stool_base", "dark_metal", sx, sy, 0.0, 4.0, 18.0)
        f.cyl("stool_post", "black", sx, sy, 4.0, 56.0, 3.0)
        f.cyl("stool_seat", "teak", sx, sy, 56.0, 64.0, 20.0)
        bump("grill stools")
    bump("grill bars")


def ground_lantern(f, lx, ly, z0=0.0):
    """A corner ground lantern: dark base, posts and cap round a warm bulb, standing at z0."""
    f.cyl("lantern_base", "dark_metal", lx, ly, z0 - 2.0, z0 + 4.0, 17.0)
    for a in (-11.0, 11.0):
        for b in (-11.0, 11.0):
            f.box("lantern_post", "black", lx + a, ly + b, z0 + 4.0, z0 + 38.0, 3.0, 3.0)
    f.ell("lantern_bulb", "bulb_warm", lx, ly, z0 + 21.0, 8.0, 8.0, 11.0)
    f.box("lantern_cap", "dark_metal", lx, ly, z0 + 38.0, z0 + 42.0, 26.0, 26.0)
    f.box("lantern_finial", "black", lx, ly, z0 + 42.0, z0 + 47.0, 8.0, 8.0)
    bump("lanterns")


def torch_post(f, lx, ly, with_light=False):
    """A tall torch post with a warm bulb and cap; two per restaurant carry a real light."""
    f.cyl("torch_base", "dark_metal", lx, ly, -2.0, 4.0, 15.0)
    f.cyl("torch_post", "black", lx, ly, 4.0, 228.0, 5.0)
    f.cyl("torch_collar", "brass", lx, ly, 214.0, 222.0, 7.0)
    f.ell("torch_bulb", "bulb_warm", lx, ly, 238.0, 10.0, 10.0, 14.0)
    f.box("torch_cap", "dark_metal", lx, ly, 252.0, 258.0, 30.0, 30.0)
    bump("torch posts")
    if with_light:
        f.light("torch_light", lx, ly, 238.0, 25.0, 700.0, (255, 190, 130))


def string_lights(f):
    """Four festoon poles round the restaurant with sagging wires looped corner to corner,
    warm bulbs. The poles stand 60-85 cm clear of the torch posts so no two pieces fill the
    same space."""
    corners = [(-1210.0, -810.0), (1210.0, -810.0), (1210.0, 810.0), (-1210.0, 810.0)]
    tops = []
    for (lx, ly) in corners:
        f.cyl("string_pole", "black", lx, ly, 0.0, 320.0, 5.0)
        f.cyl("string_base", "dark_metal", lx, ly, -2.0, 4.0, 14.0)
        tops.append((lx, ly, 315.0))
        bump("string poles")
    for i in range(len(tops)):
        ax, ay, az = tops[i]
        bx, by, bz = tops[(i + 1) % len(tops)]
        span = math.hypot(bx - ax, by - ay)
        sag = min(42.0, span * 0.045)
        pts = []
        for k in range(5):
            t = k / 4.0
            pts.append((ax + (bx - ax) * t, ay + (by - ay) * t, az - sag * math.sin(math.pi * t)))
        for k in range(4):
            f.bar("string_wire", "black", pts[k][0], pts[k][1], pts[k][2],
                  pts[k + 1][0], pts[k + 1][1], pts[k + 1][2], 2.0)
            bump("string wires")
        for t in (0.2, 0.4, 0.6, 0.8):
            wx = ax + (bx - ax) * t
            wy = ay + (by - ay) * t
            wz = az - sag * math.sin(math.pi * t)
            f.ell("string_bulb", "bulb_warm", wx, wy, wz - 8.0, 5.0, 5.0, 7.0)
            bump("string bulbs")


def entrance_sign(f, name):
    """The restaurant's low entrance sign on the landward-west sand: two stone piers and a lit
    panel facing landward (+ly), clear of the landward plinth steps and the west torches."""
    cx, cyy = -850.0, 740.0
    plen = min(420.0, max(300.0, len(name) * 26.0 * 0.72 + 70.0))
    for sgn in (-1.0, 1.0):
        f.box("sign_pier", "stone", cx + sgn * (plen / 2.0 + 15.0), cyy, -2.0, 150.0, 30.0, 30.0)
        f.box("sign_pier_cap", "stone_white", cx + sgn * (plen / 2.0 + 15.0), cyy, 150.0, 158.0, 36.0, 36.0)
    f.box("sign_panel", "dark_metal", cx, cyy, 62.0, 150.0, plen, 16.0)
    f.box("sign_trim", "warm_glow", cx, cyy + 9.0, 64.0, 70.0, plen - 20.0, 3.0)
    # the panel's broad face looks landward (+ly), so the text faces +ly (yaw 90)
    f.text("sign_name", name, cx, cyy + 12.0, 108.0, 26.0, (255, 226, 180), yaw=90.0)
    bump("entrance signs")


def build_restaurant(clear, rng, name, spot, min_z):
    """One whole pavilion restaurant on its own Batch. Raises on any builder error (the caller
    discards the restaurant)."""
    b = Batch()
    mn = spot["mn"]
    f = Frame(b, spot["cx"], spot["cy"], spot["mx"] + SAND_OVER, spot["yaw"])
    platform(b, f, mn)
    pavilion(f, name)
    # three long tables under the pavilion roof, running along the shore
    long_table(f, PAV_CX - 620.0, PAV_CY, length=560.0)
    long_table(f, PAV_CX, PAV_CY, length=700.0)
    long_table(f, PAV_CX + 620.0, PAV_CY, length=560.0)
    grill_bar(f, rng)
    # ground lanterns round the sand bed, torch posts round the corners (two lit)
    for lx_c, ly_c in ((FP_LX0 + 120.0, FP_LY0 + 120.0), (FP_LX1 - 120.0, FP_LY0 + 120.0),
                       (FP_LX0 + 120.0, FP_LY1 - 120.0), (FP_LX1 - 120.0, FP_LY1 - 120.0)):
        ground_lantern(f, lx_c, ly_c)
    torch_post(f, -1150.0, -750.0, with_light=True)
    torch_post(f, 1150.0, -750.0, with_light=False)
    torch_post(f, 1150.0, 750.0, with_light=True)
    torch_post(f, -1150.0, 750.0, with_light=False)
    string_lights(f)
    entrance_sign(f, name)
    f.light("rest_light", PAV_CX, PAV_CY, 280.0, 55.0, 1200.0, (255, 190, 130))
    f.light("grill_light", GRILL_CX, GRILL_CY, 220.0, 30.0, 700.0, (255, 190, 130))
    step_flight(clear, f, -300.0, FP_LY1 + RIM, 0.0, 1.0, 320.0, min_z, f"{name} landward steps")
    step_flight(clear, f, 300.0, FP_LY0 - RIM, 0.0, -1.0, 320.0, min_z, f"{name} seaward steps")
    bump("restaurants")
    return b


# ------------------------------------------------------------------ ground scan and spot search
GROUND_WORDS = ("deck", "paving", "pave", "sand", "lawn", "court", "plinth", "pad", "lot", "ground",
                "landscape", "terrain", "walk", "plaza", "floor", "slab", "boardwalk", "stone",
                "marble", "inlay", "beach", "shore", "coast", "dune")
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
    the footprint: seaward is local -ly (toward the water in every cove system)."""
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
            break        # one restaurant per cove plan; move on so they spread over the coves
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
            break        # one restaurant per spoke angle; move on so they spread along the coast
    return found


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    load_materials()            # before anything is destroyed: a missing asset stops the run intact
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
    log(f"destroyed previous {P}* actors (this run only)")
    # allow_water: the channel and far shores sit inside city_clear's coarse WATER plan
    # rectangles; the dry traces, the level check and the water probes in try_spot/water_probe_bay keep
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

    # (name, spot, min_z for its step flights) in build order: channel coves x2, far coast x2
    plan = []
    tally = {}
    channel = find_channel_spots(clear, 2, tally)
    for spot in channel:
        plan.append((NAMES[len(plan)], spot, MIN_DRY_Z))
    if len(channel) < 2:
        log(f"channel coves: {len(channel)} of 2 restaurants found")
    fold_tally(tally)
    tally = {}
    far = find_far_spots(clear, 2, tally)
    for spot in far:
        plan.append((NAMES[len(plan)], spot, MIN_DRY_Z))
    if len(far) < 2:
        log(f"far coast: {len(far)} of 2 restaurants found")
    fold_tally(tally)

    for name, spot, min_z in plan:
        rng = random.Random(9100 + len(built))
        # re-check the exact footprint now (earlier restaurants' claims included) before building
        got, reason = try_spot(clear, spot["cx"], spot["cy"], spot["yaw"],
                               spot["max_range"], min_z, name)
        if got is None:
            log(f"skip {name}: spot no longer clear ({reason})")
            SKIPPED.append(name)
            continue
        try:
            built_batch = build_restaurant(clear, rng, name, spot, min_z)
        except Exception:
            log(f"builder failed for {name} (restaurant discarded, nothing merged)\n{traceback.format_exc()}")
            SKIPPED.append(name)
            continue
        master.merge(built_batch)
        claim_and_log(name, spot)
        log(f"  {name}: sand top z {spot['mx'] + SAND_OVER:.0f}, frame yaw {spot['yaw']:.0f}")
    master.flush()
    log(f"restaurants built: {len(built)} ({', '.join(n for n, _ in built) or 'none'})")
    log(f"skipped: {len(SKIPPED)} ({', '.join(SKIPPED) or 'none'})")
    if tally_all:
        log("skip reasons: " + "; ".join(f"{k} ({v})" for k, v in sorted(tally_all.items())))
    for key in ("restaurants", "plinth decks", "sand beds", "step flights", "pavilions",
                "pavilion posts", "pavilion roof planes", "pavilion braces", "long tables",
                "place settings", "platter food", "bottles", "grill bars", "grill embers",
                "grill stools", "grill food", "lanterns", "torch posts", "string poles",
                "string wires", "string bulbs", "entrance signs", "signs", "lights"):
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
