"""par_surf_shacks (SWARM.md job 646, label prefix psrfx_, folder City/Paradise/SurfShacks):
Surf rental shacks on the beaches: a timber shack with boards in racks, a wetsuit rail,
a shower post, a juice window, a shade deck.

Ryan (Dec 13, utopia rule, word for word): "We need to remember this needs to be utopia. Tons of
places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai + Vegas +
Miami + bougie Chicago + Rodeo drive + Hawaii paradise ... all loaded with places to hang out and
enjoy the ambiance of that place while talking to others. This is a virtual world!"
Ryan (Dec 13, beaches, word for word): "Get some nice beaches with all kinds of nice beach side
pools with bars in the pools and seating area's and gazebos and cabanas and that nice shit on
the beaches."
Job row, word for word: "Surf rental shacks on the beaches: a timber shack with boards in racks,
a wetsuit rail, a shower post, a juice window, a shade deck | psrfx_ |
City/Paradise/SurfShacks |  | open"

Governing rules (SWARM.md "City build-out", "Outside cleanup", "Wave 2 (Dec 12 night)" and the
beach/hangout layers 265-289, 318-323): the Wave 2 model rule (bulk city work runs on Haiku,
Luna, OpenCode Go free, Muse Spark and local Qwen4; this hand-in is Muse Spark) with the
second-pass self-review in RULES.md. The look for all of them: modern Dubai-style downtown,
whites, light and mid greys, glass, brushed and dark metal, dark greys and blacks, no browns
(the shack timber is sun-bleached pale timber and whitewash, sand is the beach surface itself).
Additions only, never move/replace/hide/delete anything built, every spot checked with
Scripts/city_clear.py, scripts only, no big files. Each place is somewhere people gather and
talk: seating, a bar (the juice window) with lit bottles, warm light (festoon bulbs, two
shadowless point lights per shack), shade (sail + roof), planting (shrub pots), a lit
invented-name sign. No people, no real brands. Every RULES.md pass holds (bug pass, cleanup
pass, photoreal bar, cross-check by another AI family).

What it builds: up to four surf rental shacks (each a whole site or nothing) on the bay
boardwalk decks where jobs 271 (hang_beach_club.py) and 318 (beach_bayfront.py) built the bay
beaches. Each site:
  - a pale-timber rental shack (corner posts, slatted back and side walls, open front, mono-
    pitch slatted roof with rafters and fascia, warm LED strip under the front edge, lit
    invented-name fascia sign, interior shelf with towels, wax blocks and a first-aid box);
  - a juice window on the shack front (serving counter, menu board, fruit crates, blender
    jars, stools);
  - a board rack with six surfboards (bright hulls, deck pads, fins) standing between
    rails;
  - a wetsuit rail with four hanging wetsuits;
  - a rinse shower post (arm, head, valve, pull chain, drain grate, RINSE sign);
  - a shade deck on the site platform (four poles, tilted shade sail, two daybeds with
    pillows and rolled towels, side table, festoon lights, shrub pots, bollard lamp).
Repeated parts are instanced (one ISM actor per part); signs are TextRender actors; point
lights cast no shadows and are capped, the rest of the glow is emissive. Existing materials
only, first choice first, every path checked under unreal/Content/ on this branch; a missing
one stops the run before anything is destroyed.

Where (found at run time, nothing guessed in advance): the land-side strips of the bay
boardwalk decks (deck paving top about z -3698.6, the hang_beach_club.py / beach_bayfront.py
strips), tried in preference order:
  - west deck: x 5650..6100, y -9000..6000, yaw 90 (front faces east over the water);
  - south deck: y -9850..-9400, x 7000..23500, yaw 180 (front faces north over the water);
  - north deck: y 5650..6100, x -2000..5100, yaw 180 (front faces north over the water).
The paved walkways past each strip (and the railings, lamps and piers) stay completely clear:
every site box is a hard rectangle inside its strip. The south strip sits inside city_clear's
coarse WATER rectangle, so the water rule is waived (allow_water=True, the beach_bayfront.py
recipe) only after every grid trace proves dry deck under the whole site; the River Walk
keep-out (rw_keepout.py), the piers and every real obstacle box still block. A system that
finds nothing is logged and skipped, and the run ends cleanly with what fit.

Safety: the only actors ever destroyed are psrfx_* from a previous run of this script
(destroyed after every material has loaded, so a missing asset leaves the old build intact).
Nothing existing is moved, hidden, re-materialled or deleted; nothing is hidden by this job.

Run in the live editor (PC session only, after jobs 271 and 318):
    py "Scripts/par_surf_shacks.py"
Log: par_surf_shacks.txt next to this script. Safe to re-run (destroys only psrfx_* first).
Model: Muse Spark 1.3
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

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "psrfx_"
FOLDER = "City/Paradise/SurfShacks"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
RB = "/Game/City/RealBuildings/"
PL = "/Game/City/Plazas/"
PB = "/Game/Bay/ParkDetail/"
SG = "/Game/City/Signage/"
TR = "/Game/City/Traffic/"
FU = "/Game/City/Furniture/"
EX = "/Game/Materials/Exterior/"
BAY = "/Game/Bay/"

# Existing materials only, first choice first. A key with nothing loadable stops the run
# before anything is destroyed (RULES checklist item 8). Every path below was verified
# under unreal/Content/ on this branch.
MATS = {
    "timber": [RB + "M_RBT_TimberLight", RB + "M_RBT_Timber", LX + "M_Lifex_Teak"],
    "timber_dark": [RB + "M_RBT_Timber", LX + "M_Lifex_Teak", LX + "M_Lifex_Bark"],
    "deck": [RB + "M_RBT_Deck", SF + "MI_SF_Deck"],
    "pale": [PL + "M_PLZ_White", FU + "M_Furn_White"],
    "stone": [PL + "M_PLZ_Stone", SF + "MI_SF_Concrete"],
    "pavers": [RB + "M_RB_Pavers", LX + "M_Lifex_PaverField"],
    "black": [LX + "M_Lifex_Black", EX + "M_Ext_Black"],
    "darkmetal": [FU + "M_Furn_DarkMetal", SF + "MI_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold", LX + "M_Lifex_Bronze"],
    "glass": [RB + "M_RB_Glass", SF + "MI_SF_Glass"],
    "board_navy": [TR + "M_Traf_Paint_navy", LX + "M_Lifex_UmbNavy"],
    "board_red": [TR + "M_Traf_Paint_red", TR + "M_Traf_Paint_rosso"],
    "board_blue": [TR + "M_Traf_Paint_blue", SF + "MI_SF_PaintNavy"],
    "board_green": [TR + "M_Traf_Paint_green", TR + "M_Traf_Paint_verde"],
    "board_sand": [TR + "M_Traf_Paint_sand", TR + "M_Traf_Paint_champagne"],
    "board_cream": [TR + "M_Traf_Paint_perla", TR + "M_Traf_Paint_argento"],
    "sail": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "sail_navy": [LX + "M_Lifex_UmbNavy", TR + "M_Traf_Paint_navy"],
    "suit": [FU + "M_Furn_DarkMetal", LX + "M_Lifex_Black"],
    "towel_teal": [LX + "M_Lifex_AwningTeal", LX + "M_Lifex_UmbNavy"],
    "towel_red": [LX + "M_Lifex_AwningRed", LX + "M_Lifex_FruitRed"],
    "counter_glow": [LX + "M_Lifex_CounterGlow", SG + "M_SGN_GlowWarm"],
    "glow_warm": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_LampGlow"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm", LX + "M_Lifex_LampGlow"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber", LX + "M_Lifex_BulbWarm"],
    "menu": [SG + "M_SGN_PanelWhite", PL + "M_PLZ_White"],
    "fruit_green": [LX + "M_Lifex_FruitGreen"],
    "fruit_red": [LX + "M_Lifex_FruitRed"],
    "fruit_yellow": [LX + "M_Lifex_FruitYellow"],
    "fruit_orange": [LX + "M_Lifex_FruitOrange"],
    "tabletop": [LX + "M_Lifex_TableTop", FU + "M_Furn_White"],
    "white": [FU + "M_Furn_White", PL + "M_PLZ_White"],
    "cushion": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "rope": [LX + "M_Lifex_Rattan", RB + "M_RBT_Timber"],
    "leaf": [PL + "M_PLZ_LeafA", PB + "MI_ParkX_Leaf_lime"],
    "leaf2": [PL + "M_PLZ_LeafB", LX + "M_Lifex_LeafA"],
    "shrub": [PL + "M_PLZ_Shrub", PB + "MI_ParkX_Leaf_lime"],
    "soil": [PL + "M_PLZ_Soil", LX + "M_Lifex_Soil"],
    "sand": [BAY + "M_Bay_Sand", LX + "M_Lifex_PaverField"],
}

NAMES = ["SALT & BOARD", "WAX & WAVE", "DUNE SUPPLY", "OFFSHORE"]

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

RIM = 40.0              # traces run this far past the shack footprint on every side (cm)
PAD_OVER = 6.0          # platform tops sit this far over the highest traced ground (cm)
PLINTH_BELOW = 120.0    # timber sills start this far under the lowest ground, so nothing floats (cm)
GRID = 150.0            # ground-scan grid pitch under a footprint (cm)
MARGIN = 40.0           # clearance margin round a site (cm): the walkway lamps stand 80 cm
                        # past the strip edge, so the margin stays inside the strip
SITE_H = 750.0          # build height claimed over a site (roof signs top it)
MIN_DRY_Z = -3742.0     # bay water is z -3750; every trace under a site must clear this
MAX_RANGE = 25.0        # max traced-ground spread under a deck site (cm): the decks are flat

# Site layout in the local frame (origin at the site centre, water toward local -ly):
# the shack stands at the back (+ly), the shade deck in front of it (-ly side is the water).
SITE_LX0, SITE_LX1 = -550.0, 550.0
SITE_LY0, SITE_LY1 = -225.0, 225.0

# Deck strips (centre line, scan range, scan axis, frame yaw). Front (-ly) faces the water.
# along_x True means the x coordinate varies along the strip (fixed is the y centre line).
STRIPS = (
    ("west deck", 5875.0, -9000.0, 6000.0, False, 90.0),
    ("south deck", -9625.0, 7000.0, 23500.0, True, 180.0),
    ("north deck", 5875.0, -2000.0, 5100.0, True, 180.0),
)

# Hard exclusions (x0, x1, y0, y1): the two bay piers east of the west deck.
EXCL_RECTS = [
    ("bay pier 1", 6300.0, 10900.0, 1200.0, 2200.0),
    ("bay pier 2", 6300.0, 10200.0, -4800.0, -3800.0),
]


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
    log(f"materials: {len(M)} existing assets loaded, none created")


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
    a.set_actor_label(P + label)   # first: a failure below still leaves a psrfx_ actor to clean up
    a.set_folder_path(FOLDER)
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                                             new_class=unreal.InstancedStaticMeshComponent,
                                                             blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.k2_find_subobject_data_from_handle(handle)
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


NO_SHADOW = ("glow", "led", "bulb", "sign", "menu", "fruit", "jar", "bottle", "wire", "cord",
             "sand", "paint", "line")


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights.
    flush() makes one ISM actor per queue. A site builds into its own Batch, merged only if
    its spot checks out, so a failed site leaves nothing behind."""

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
    """A label that is unique in the run (a re-run destroys all psrfx_ actors first, so per-run is enough)."""
    n, k = label, 2
    while n in _USED_LABELS:
        n = f"{label}_{k}"
        k += 1
    _USED_LABELS.add(n)
    return n


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (the outward normal)."""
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
    """A local frame: lx forward, ly left, z up from oz.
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
        """A frame at a local spot, turned yaw degrees more."""
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


# ------------------------------------------------------------------ ground scan and spot search
def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


GROUND_WORDS = ("deck", "pav", "prom", "plank", "boardwalk", "walk", "plaza", "path", "stone",
                "concrete", "pave", "slab", "floor", "sand", "lawn", "grass", "soil")
BLOCK_WORDS = ("water", "pool", "lagoon", "lake", "roof", "podium", "glass", "umb", "cabana",
               "canopy", "pergola", "sail", "wall", "rail", "sign", "house", "hut", "shack",
               "sofa", "chair", "lounger", "daybed", "sunbed", "table", "bench", "stool",
               "bar", "counter", "shop", "kiosk", "fire", "fountain", "lamp", "lantern",
               "palm", "frond", "tree", "leaf", "shrub", "hedge", "bush", "flower", "topiary",
               "planter", "towel", "cushion", "surf", "wetsuit", "vest",
               "road", "street", "avenue", "asphalt", "kerb", "curb", "lane", "junction",
               "crossing", "tram", "car_", "veh_", "bus", "pier", "dock", "boat", "ship",
               "bchbx_", "hbcx_", "bchfx_", "bchnx_", "bchex_", "bchrx_", "bchcx_", P)


def is_dry(label):
    """True when a traced hit names a surface a shack may stand on (deck paving, never water,
    a road, a roof, furniture or another beach job's sand and fittings)."""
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


def rects_overlap(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]


def excluded(x0, x1, y0, y1):
    """Named hard exclusion (the bay piers), or None."""
    for name, ex0, ex1, ey0, ey1 in EXCL_RECTS:
        if rects_overlap((x0, x1, y0, y1), (ex0, ex1, ey0, ey1)):
            return name
    return None


def keepout_hit(cx, cy, yaw):
    """True when any probe point of the site lies in the River Walk keep-out."""
    if RWK is None:
        return False
    for dx, dy in ((0.0, 0.0), (SITE_LX0, SITE_LY0), (SITE_LX1, SITE_LY0),
                   (SITE_LX0, SITE_LY1), (SITE_LX1, SITE_LY1)):
        wx, wy = rel(cx, cy, yaw, dx, dy)
        try:
            if RWK.rw_keepout(wx, wy):
                return True
        except Exception:  # noqa: BLE001
            return True
    return False


def world_rect(cx, cy, yaw, lx, ly, w, d):
    """Axis-aligned bounds of a w x d local rectangle centred at local (lx, ly)."""
    wx, wy = rel(cx, cy, yaw, lx, ly)
    return rect_bounds(wx, wy, w, d, yaw)


def try_spot(clear, cx, cy, yaw, what):
    """A spot check in two stages: 5 quick traces first, then the full grid over the site,
    then Clearance.is_clear over the site, then a cross-check against city_clear's own ground
    trace. The site must be dry and level. Returns (mn, mx, aabb) or (None, reason)."""
    if keepout_hit(cx, cy, yaw):
        return None, "inside the River Walk keep-out"
    pcx = (SITE_LX0 + SITE_LX1) / 2.0
    pcy = (SITE_LY0 + SITE_LY1) / 2.0
    # traces cover the site and its rim (dryness and level for the platform skirt);
    # the clearance box is the site alone: the walkway lamps stand 80 cm past the strip
    # edge, so RIM plus a wide margin would fail every site against them.
    pw = (SITE_LX1 - SITE_LX0) + 2 * RIM
    pd = (SITE_LY1 - SITE_LY0) + 2 * RIM
    x0, x1, y0, y1 = world_rect(cx, cy, yaw, pcx, pcy, pw, pd)
    cw = SITE_LX1 - SITE_LX0
    cd = SITE_LY1 - SITE_LY0
    c0, c1, d0, d1 = world_rect(cx, cy, yaw, pcx, pcy, cw, cd)
    hit = excluded(x0, x1, y0, y1)
    if hit is not None:
        return None, f"inside {hit}"
    # stage 1: site centre and inset corners must all be dry deck (cheap reject first)
    quick = [(pcx, pcy), (SITE_LX0 + 100.0, SITE_LY0 + 100.0), (SITE_LX1 - 100.0, SITE_LY0 + 100.0),
             (SITE_LX0 + 100.0, SITE_LY1 - 100.0), (SITE_LX1 - 100.0, SITE_LY1 - 100.0)]
    qz = []
    for dx, dy in quick:
        wx, wy = rel(cx, cy, yaw, dx, dy)
        z, label = trace_point(wx, wy, [])
        if z is None:
            return None, "no ground under the site"
        if z <= MIN_DRY_Z:
            return None, f"at/below bay water under the site ({label} z {z:.0f})"
        if not is_dry(label):
            return None, f"water, road, roof or furniture under the site ({label})"
        qz.append(z)
    if max(qz) - min(qz) > MAX_RANGE + 15.0:
        return None, "ground varies too much for a deck site"
    # stage 2: the full grid over the site and its rim
    zs = []
    nx = max(3, int(round(pw / GRID)))
    ny = max(3, int(round(pd / GRID)))
    for i in range(nx + 1):
        for j in range(ny + 1):
            dx = pcx - pw / 2.0 + pw * i / nx
            dy = pcy - pd / 2.0 + pd * j / ny
            wx, wy = rel(cx, cy, yaw, dx, dy)
            z, label = trace_point(wx, wy, [])
            if z is None:
                return None, "no ground under the site"
            if z <= MIN_DRY_Z:
                return None, f"at/below bay water under the site ({label} z {z:.0f})"
            if not is_dry(label):
                return None, f"water, road, roof or furniture under the site ({label})"
            zs.append(z)
    mn, mx = min(zs), max(zs)
    if mx - mn > MAX_RANGE:
        return None, "ground varies too much for a deck site"
    if not clear.is_clear(c0, c1, d0, d1, mn - PLINTH_BELOW - 20.0, mx + PAD_OVER + SITE_H,
                           margin=MARGIN):
        return None, "blocked (see Clearance log)"
    for dx, dy in quick:                       # stand on clear.ground, never on a guessed height
        wx, wy = rel(cx, cy, yaw, dx, dy)
        gz = clear.ground(wx, wy)
        if gz is None or gz < mn - 80.0 or gz > mx + 80.0:
            return None, "city_clear ground disagrees with the scan"
    return (mn, mx, (x0, x1, y0, y1)), None


def find_spots(clear, want, tally):
    """The first `want` accepted spots over the three deck strips, west first, each at least
    25 m from the last so the shacks spread along the beaches."""
    found = []
    for name, fixed, lo, hi, along_x, yaw in STRIPS:
        t = lo
        while t <= hi:
            cx, cy = (t, fixed) if along_x else (fixed, t)
            if any(math.hypot(cx - s["cx"], cy - s["cy"]) < 2500.0 for s in found):
                t += 400.0
                continue
            got, reason = try_spot(clear, cx, cy, yaw, name)
            if got is None:
                tally[f"{name}: {reason}"] = tally.get(f"{name}: {reason}", 0) + 1
                t += 400.0
                continue
            mn, mx, aabb = got
            found.append({"cx": cx, "cy": cy, "yaw": yaw, "mn": mn, "mx": mx,
                          "aabb": aabb, "where": name})
            if len(found) >= want:
                return found
            t += 400.0
    return found


# ------------------------------------------------------------------ small dressing builders
def festoon(f, p0, p1, sag=45.0):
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
        f.b.box("festoon_wire", "black", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
                math.hypot(hl, dz), 1.0, 1.0, math.degrees(math.atan2(dy, dx)),
                -math.degrees(math.atan2(dz, hl)))
        bump("festoon spans")
    for i, p in enumerate(pts[1:-1]):
        f.b.cyl("festoon_holder", "black", p[0], p[1], p[2] - 2.75, 4.5, 1.5)
        f.b.ell("festoon_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 9.0, 4.0, 4.0, 5.5)
        bump("festoon bulbs")


def bollard(f, lx, ly, light=False):
    """A low stone bollard path light with a glowing cap."""
    f.cyl("bollard_base", "stone", lx, ly, 0.0, 55.0, 16.0)
    f.cyl("bollard_cap", "darkmetal", lx, ly, 55.0, 62.0, 17.0)
    f.cyl("bollard_glow", "glow_warm", lx, ly, 48.0, 55.0, 13.0)
    if light:
        f.light("bollard_light", lx, ly, 80.0, 250.0, 600.0, (255, 210, 160))
    bump("bollards")


def shrub_pot(f, lx, ly):
    """A pale timber planter box with soil and two leafy shrubs."""
    f.box("pot_box", "timber", lx, ly, 0.0, 48.0, 90.0, 60.0)
    f.box("pot_soil", "soil", lx, ly, 44.0, 47.0, 80.0, 50.0)
    f.ell("pot_shrub", "shrub", lx - 20.0, ly, 68.0, 30.0, 24.0, 26.0)
    f.ell("pot_shrub", "leaf", lx + 20.0, ly, 74.0, 26.0, 22.0, 30.0)
    bump("shrub pots")


def stool(f, lx, ly, seat_mk="sail"):
    """A round bar stool: disc foot, steel stem, woven seat."""
    f.cyl("stool_base", "black", lx, ly, 0.0, 4.0, 26.0)
    f.cyl("stool_post", "steel", lx, ly, 4.0, 68.0, 3.0)
    f.cyl("stool_seat", seat_mk, lx, ly, 68.0, 76.0, 33.0)
    bump("stools")


def daybed(f, lx, ly, yaw, mat_mk, towel_mk):
    """A low daybed 190 x 85 facing `yaw`: slatted base, cream mattress, pillow, rolled towel."""
    d = f.sub(lx, ly, yaw=yaw)
    d.box("daybed_base", "timber_dark", 0.0, 0.0, 8.0, 30.0, 190.0, 85.0)
    for k in range(6):                        # slats show at the foot end past the mattress
        d.box("daybed_slat", "timber", -80.0 + 32.0 * k, 0.0, 30.0, 34.0, 24.0, 85.0)
    d.box("daybed_pad", mat_mk, 10.0, 0.0, 34.0, 46.0, 170.0, 80.0)
    d.box("daybed_pillow", "white", -62.0, 0.0, 46.0, 58.0, 30.0, 56.0)
    d.box("daybed_pillow2", "white", -62.0, 0.0, 58.0, 64.0, 26.0, 48.0)
    d.rod("daybed_towel", towel_mk, 55.0, 0.0, 52.0, 60.0, 11.0, roll=90.0)
    bump("daybeds")


# ------------------------------------------------------------------ the shack builders
def surfboard(f, lx, ly, z0, yaw, hull_mk):
    """A surfboard standing upright in the rack: bright hull, cream deck pad, black fin,
    rounded nose. Vertical boards need no lean sign, so the nose always sits on the hull."""
    d = f.sub(lx, ly, yaw=yaw)
    ln = 230.0
    d.box("board_hull", hull_mk, 0.0, 0.0, z0, z0 + ln - 20.0, 56.0, 9.0)
    d.ell("board_nose", hull_mk, 0.0, 0.0, z0 + ln - 20.0, 28.0, 4.5, 22.0)
    d.box("board_pad", "black", 0.0, 5.0, z0 + 30.0, z0 + 110.0, 40.0, 2.0)
    d.box("board_fin", "black", 0.0, -8.0, z0 + 8.0, z0 + 30.0, 3.0, 22.0)
    bump("surfboards")


def build_hut(f, name):
    """The rental shack at local (-260, 55), front facing the water (-ly): corner posts,
    slatted back and side walls, open front, mono-pitch slatted roof with fascia, LED strip,
    lit name sign, interior shelf with towels, wax and first aid."""
    h = f.sub(-260.0, 55.0)
    # corner posts and sill
    for sx in (-210.0, 210.0):
        for sy in (-145.0, 145.0):
            h.box("hut_post", "timber", sx, sy, 0.0, 270.0, 16.0, 16.0)
            h.box("hut_foot", "darkmetal", sx, sy, 0.0, 3.0, 24.0, 24.0)
    h.box("hut_sill", "timber_dark", 0.0, 145.0, 0.0, 8.0, 440.0, 20.0)
    h.box("hut_sill", "timber_dark", -210.0, 0.0, 0.0, 8.0, 20.0, 310.0)
    h.box("hut_sill", "timber_dark", 210.0, 0.0, 0.0, 8.0, 20.0, 310.0)
    # slatted back wall (vertical pale boards with 3 cm shadow gaps, full height)
    sx = -202.0
    while sx <= 202.0:
        h.box("hut_slat_back", "timber", sx, 145.0, 10.0, 258.0, 22.0, 8.0)
        bump("hut slats")
        sx += 25.0
    # slatted side walls (leave the front 120 cm open each side for air)
    for sgn in (-1.0, 1.0):
        sy = -20.0
        while sy <= 137.0:
            h.box("hut_slat_side", "timber", sgn * 210.0, sy, 10.0, 258.0, 8.0, 22.0)
            bump("hut slats")
            sy += 25.0
    # wall plates and rafters (5, running front to back)
    h.box("hut_plate_back", "timber_dark", 0.0, 145.0, 258.0, 268.0, 440.0, 14.0)
    h.box("hut_plate_front", "timber_dark", 0.0, -145.0, 238.0, 248.0, 440.0, 14.0)
    for i in range(5):
        rx = -176.0 + 88.0 * i
        h.box("hut_rafter", "timber_dark", rx, 0.0, 243.0, 275.0, 10.0, 330.0, roll=-3.5)
        bump("hut rafters")
    # mono-pitch slatted roof (high at the back, low at the front) with overhang:
    # solid butted boards, so no sky stripes show through from below
    sx = -230.0
    while sx <= 230.0:
        h.box("hut_roof_slat", "deck", sx, 5.0, 268.0, 276.0, 46.0, 340.0, roll=-3.5)
        bump("hut roof slats")
        sx += 46.0
    h.box("hut_ridge", "timber_dark", 0.0, 152.0, 272.0, 282.0, 480.0, 16.0)
    # fascia boards round the roof edge hide the slab ends
    h.box("hut_fascia_front", "pale", 0.0, -182.0, 238.0, 268.0, 480.0, 8.0)
    h.box("hut_fascia_back", "pale", 0.0, 168.0, 258.0, 288.0, 480.0, 8.0)
    for sgn in (-1.0, 1.0):
        h.box("hut_fascia_side", "pale", sgn * 238.0, 5.0, 248.0, 278.0, 8.0, 330.0)
    # warm LED strip under the front fascia, 2.5 cm proud of its face
    h.box("hut_led", "glow_warm", 0.0, -190.0, 240.0, 244.0, 440.0, 3.0)
    h.light("hut_light", 0.0, 0.0, 230.0, 450.0, 1300.0)
    # fascia sign with the invented name, facing the water
    plen = min(420.0, max(260.0, len(name) * 30.0 * 0.72 + 80.0))
    h.box("hut_sign_panel", "black", 0.0, -188.0, 196.0, 234.0, plen, 6.0)
    h.box("hut_sign_trim", "glow_warm", 0.0, -191.0, 192.0, 196.0, plen - 20.0, 4.0)
    h.text("hut_sign", name, 0.0, -194.0, 215.0, 26.0, (255, 226, 180), yaw=-90.0)
    # interior back shelf: folded towels, wax blocks, first-aid box
    h.box("hut_shelf", "timber", 0.0, 120.0, 120.0, 126.0, 380.0, 26.0)
    h.box("hut_shelf", "timber", 0.0, 120.0, 180.0, 186.0, 380.0, 26.0)
    for k, tm in enumerate(("cushion", "towel_teal", "towel_red", "cushion", "towel_teal")):
        h.box("hut_towel", tm, -150.0 + 75.0 * k, 120.0, 126.0, 142.0, 60.0, 22.0)
        bump("hut towels")
    for k, wm in enumerate(("fruit_yellow", "fruit_orange", "fruit_red", "fruit_green")):
        h.box("hut_wax", wm, -120.0 + 80.0 * k, 120.0, 186.0, 198.0, 40.0, 20.0)
        bump("wax blocks")
    h.box("hut_aid", "white", 150.0, 120.0, 126.0, 160.0, 44.0, 24.0)
    h.box("hut_aid_cross1", "towel_red", 150.0, 107.0, 138.0, 148.0, 24.0, 2.0)
    h.box("hut_aid_cross2", "towel_red", 150.0, 107.0, 132.0, 154.0, 8.0, 2.0)
    # juice menu board on the east face of the front-right post, facing the deck walkway
    h.box("juice_menu", "menu", 218.0, -145.0, 120.0, 170.0, 4.0, 60.0)
    h.text("juice_menu_text", "JUICE", 221.0, -145.0, 158.0, 13.0, (60, 60, 60), yaw=0.0)
    h.text("juice_menu_text2", "MANGO", 221.0, -145.0, 140.0, 10.0, (60, 60, 60), yaw=0.0)
    h.text("juice_menu_text3", "BERRY", 221.0, -145.0, 126.0, 10.0, (60, 60, 60), yaw=0.0)
    bump("rental shacks")
    bump("hut signs")


def build_juice_window(f):
    """The juice window on the shack front: serving counter on the open face, fruit crates
    and blender jars on top, two stools in front (the menu board hangs on the hut post)."""
    j = f.sub(-260.0, -75.0)
    # serving counter across the open front with a pale top and brass foot rail
    j.box("juice_counter", "timber", 0.0, 0.0, 10.0, 100.0, 380.0, 60.0)
    j.box("juice_counter_top", "pale", 0.0, 0.0, 100.0, 107.0, 410.0, 90.0)
    j.box("juice_glow", "counter_glow", 0.0, -28.0, 30.0, 70.0, 370.0, 2.0)
    j.rod("juice_rail", "brass", 0.0, -70.0, 30.0, 370.0, 3.0, pitch=90.0)
    # fruit crates and blender jars along the counter top
    for k, fm in enumerate(("fruit_green", "fruit_orange", "fruit_yellow", "fruit_red")):
        cx = -135.0 + 90.0 * k
        j.box("juice_crate", "timber_dark", cx, 10.0, 107.0, 135.0, 60.0, 44.0)
        for m in range(4):
            j.ell("juice_fruit", fm, cx - 18.0 + 36.0 * (m % 2), 20.0 * (m // 2),
                  139.0, 8.0, 8.0, 8.0)
            bump("juice fruit")
        j.cyl("juice_jar_base", "black", cx, 10.0, 107.0, 125.0, 9.0)
        j.box("juice_jar", "glass", cx, 10.0, 125.0, 155.0, 16.0, 16.0)
        j.box("juice_blend", fm, cx, 10.0, 125.0, 138.0, 12.0, 12.0)
        bump("juice jars")
    for sx in (-60.0, 60.0):
        stool(j, sx, -110.0, "sail_navy" if sx < 0.0 else "sail")
    bump("juice windows")


def build_board_rack(f, boards):
    """A board rack east of the shack: end posts, two rails running along y behind the
    boards, six surfboards standing on the platform against the rails with fins out."""
    r = f.sub(120.0, 120.0)
    for sy in (-95.0, 95.0):
        r.box("rack_post", "timber_dark", 24.0, sy, 0.0, 190.0, 14.0, 14.0)
        r.box("rack_foot", "darkmetal", 24.0, sy, 0.0, 3.0, 22.0, 22.0)
    for rz in (60.0, 150.0):
        r.rod("rack_rail", "timber", 24.0, 0.0, rz, 200.0, 5.0, roll=90.0)
    for k, bm in enumerate(boards):
        by = -70.0 + 28.0 * k
        surfboard(r, -8.0, by, 0.0, (k % 2 * 2.0 - 1.0) * 4.0, bm)
    bump("board racks")


def build_wetsuit_rail(f):
    """A wetsuit rail east of the board rack: two posts, a steel bar, four hanging suits."""
    v = f.sub(260.0, 120.0)
    for sy in (-80.0, 80.0):
        v.cyl("suit_post", "steel", 0.0, sy, 0.0, 170.0, 3.0)
    v.rod("suit_rail", "steel", 0.0, 0.0, 170.0, 160.0, 2.5, roll=90.0)
    for k in range(4):
        by = -60.0 + 40.0 * k
        v.rod("suit_hanger", "timber_dark", 0.0, by, 166.0, 20.0, 2.0, roll=90.0)
        v.box("suit_torso", "suit", 0.0, by, 96.0, 164.0, 34.0, 8.0)
        v.ell("suit_hood", "suit", 0.0, by, 166.0, 14.0, 5.0, 10.0)
        v.box("suit_leg_l", "suit", -9.0, by, 30.0, 96.0, 14.0, 7.0)
        v.box("suit_leg_r", "suit", 9.0, by, 30.0, 96.0, 14.0, 7.0)
        bump("wetsuits")


def build_shower(f):
    """A rinse shower post at the deck corner: timber post, steel arm, head, valve, pull
    chain, slatted drain grate on the deck, RINSE sign."""
    s = f.sub(430.0, -160.0)
    s.box("shower_post", "timber", 0.0, 0.0, 0.0, 250.0, 16.0, 16.0)
    s.box("shower_foot", "darkmetal", 0.0, 0.0, 0.0, 3.0, 26.0, 26.0)
    s.rod("shower_arm", "steel", 0.0, -25.0, 250.0, 50.0, 3.0, roll=90.0)
    s.cyl("shower_head", "steel", 0.0, -50.0, 244.0, 252.0, 11.0)
    s.cyl("shower_face", "black", 0.0, -50.0, 242.0, 244.0, 9.0)
    s.cyl("shower_valve", "brass", 9.0, 0.0, 120.0, 132.0, 5.0)
    s.rod("shower_chain", "steel", -9.0, 0.0, 160.0, 60.0, 1.0)
    s.ell("shower_knob", "brass", -9.0, 0.0, 128.0, 5.0, 5.0, 7.0)
    # drain grate on the boards: dark tray with steel slats 2 cm proud, no z-fighting
    s.box("shower_drain", "black", 0.0, -50.0, 0.0, 4.0, 120.0, 120.0)
    for k in range(5):
        s.box("shower_grate", "steel", -48.0 + 24.0 * k, -50.0, 4.0, 6.0, 12.0, 112.0)
        bump("shower grates")
    s.box("shower_sign_leg", "darkmetal", 70.0, 30.0, 0.0, 150.0, 6.0, 6.0)
    s.box("shower_sign", "menu", 70.0, 30.0, 150.0, 200.0, 70.0, 5.0)
    s.text("shower_sign_text", "RINSE", 70.0, 26.0, 185.0, 16.0, (60, 60, 60), yaw=-90.0)
    bump("showers")


def build_shade_deck(f):
    """The shade deck east of the juice window, on the site board platform: four poles,
    a tilted shade sail, two daybeds, a side table, festoon lights, shrub pots and a
    bollard lamp."""
    d = f.sub(280.0, -110.0)
    # the site-wide board platform is the floor here; four sail poles with caps and feet
    for sx in (-200.0, 200.0):
        for sy in (-90.0, 90.0):
            d.cyl("sail_pole", "timber", sx, sy, 0.0, 270.0, 7.0)
            d.box("sail_foot", "darkmetal", sx, sy, 0.0, 3.0, 20.0, 20.0)
            d.cyl("sail_cap", "darkmetal", sx, sy, 270.0, 276.0, 9.0)
    # tilted shade sail (one high corner so it reads as stretched canvas, never flat)
    d.box("shade_sail", "sail", 0.0, 0.0, 258.0, 264.0, 440.0, 200.0, pitch=5.0, roll=7.0)
    d.box("sail_edge", "sail_navy", 0.0, -98.0, 250.0, 256.0, 440.0, 8.0, pitch=5.0, roll=7.0)
    d.light("deck_light", 0.0, 0.0, 240.0, 400.0, 1200.0)
    # two daybeds facing the water and a side table between them
    daybed(d, -110.0, -40.0, 0.0, "cushion", "towel_teal")
    daybed(d, 110.0, -40.0, 0.0, "cushion", "towel_red")
    d.cyl("deck_table_top", "tabletop", 0.0, -40.0, 52.0, 55.0, 34.0)
    d.cyl("deck_table_stem", "black", 0.0, -40.0, 0.0, 52.0, 3.0)
    d.cyl("deck_table_foot", "black", 0.0, -40.0, 0.0, 3.0, 22.0)
    d.box("deck_tumbler", "glass", -12.0, -40.0, 55.0, 67.0, 8.0, 8.0)
    d.box("deck_juice", "fruit_orange", -12.0, -40.0, 55.0, 62.0, 6.0, 6.0)
    d.box("deck_tumbler", "glass", 14.0, -30.0, 55.0, 67.0, 8.0, 8.0)
    d.box("deck_juice", "fruit_red", 14.0, -30.0, 55.0, 62.0, 6.0, 6.0)
    bump("deck tables")
    # shrub pots along the deck's back edge, clear of the poles, bollard at the water corner
    shrub_pot(d, -100.0, 90.0)
    shrub_pot(d, 140.0, 90.0)
    bollard(d, -200.0, -90.0, light=True)
    # festoons: shack roof front corners to the two front sail poles
    festoon(f, (-470.0, -117.0, 262.0), (80.0, -200.0, 270.0), sag=45.0)
    festoon(f, (-50.0, -117.0, 262.0), (480.0, -200.0, 270.0), sag=45.0)
    bump("shade decks")


def build_site(clear, rng, name, spot):
    """One full surf shack site on its own Batch: shack, juice window, racks, shower,
    shade deck, dressing. Raises on any builder error (the caller discards the whole site)."""
    b = Batch()
    f = Frame(b, spot["cx"], spot["cy"], spot["mx"] + PAD_OVER, spot["yaw"])
    mn = spot["mn"]
    # timber board platform over the whole site so every piece stands on our own deck,
    # never on a guessed height: boards with 4 cm joints, edge skirt down toward the ground
    i = 0
    while SITE_LX0 + 21.0 + 42.0 * i <= SITE_LX1 - 21.0:
        f.box("site_board", "deck", SITE_LX0 + 21.0 + 42.0 * i, 0.0, -8.0, 0.0, 38.0,
              SITE_LY1 - SITE_LY0)
        bump("site boards")
        i += 1
    skirt_bot = (mn - 40.0) - f.oz
    if -8.0 - skirt_bot >= 10.0:
        w, d = SITE_LX1 - SITE_LX0, SITE_LY1 - SITE_LY0
        f.box("site_skirt", "timber_dark", 0.0, SITE_LY0 + 10.0, skirt_bot, -8.0, w, 20.0)
        f.box("site_skirt", "timber_dark", 0.0, SITE_LY1 - 10.0, skirt_bot, -8.0, w, 20.0)
        f.box("site_skirt", "timber_dark", SITE_LX0 + 10.0, 0.0, skirt_bot, -8.0, 20.0, d - 40.0)
        f.box("site_skirt", "timber_dark", SITE_LX1 - 10.0, 0.0, skirt_bot, -8.0, 20.0, d - 40.0)
    build_hut(f, name)
    build_juice_window(f)
    boards = ["board_navy", "board_red", "board_blue", "board_green", "board_sand", "board_cream"]
    rng.shuffle(boards)
    build_board_rack(f, boards)
    build_wetsuit_rail(f)
    build_shower(f)
    build_shade_deck(f)
    bump("surf shacks")
    return b


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    load_materials()            # before anything is destroyed: a missing asset stops the run intact
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
    log(f"destroyed previous {P}* actors (this run only)")
    # allow_water: the south strip sits inside city_clear's coarse WATER plan rectangle, and the
    # shacks belong on its dry deck; the dry traces, the level check and MIN_DRY_Z in try_spot
    # keep every piece on dry deck (beach_bayfront.py precedent).
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    master = Batch()
    built = []
    tally = {}

    spots = find_spots(clear, len(NAMES), tally)
    log(f"spots found: {len(spots)} of {len(NAMES)} wanted")
    for name, spot in zip(NAMES, spots):
        # re-check the exact spot now (earlier sites' claims included) before building
        got, reason = try_spot(clear, spot["cx"], spot["cy"], spot["yaw"], name)
        if got is None:
            log(f"skip {name}: spot no longer clear ({reason})")
            SKIPPED.append(name)
            continue
        rng = random.Random(6460 + len(built))
        try:
            site_batch = build_site(clear, rng, name, spot)
        except Exception:
            log(f"builder failed for {name} (site discarded, nothing merged)\n{traceback.format_exc()}")
            SKIPPED.append(name)
            continue
        master.merge(site_batch)
        x0, x1, y0, y1 = spot["aabb"]
        clear.claim(x0, x1, y0, y1, spot["mn"] - PLINTH_BELOW - 20.0, spot["mx"] + PAD_OVER + SITE_H)
        built.append((name, spot))
        log(f"built {name} at ({spot['cx']:.0f}, {spot['cy']:.0f}) yaw {spot['yaw']:.0f}, {spot['where']}, "
            f"ground {spot['mn']:.0f}..{spot['mx']:.0f}")
    master.flush()
    log(f"surf shacks built: {len(built)} ({', '.join(n for n, _ in built) or 'none'})")
    log(f"skipped: {len(SKIPPED)} ({', '.join(SKIPPED) or 'none'})")
    if tally:
        log("skip reasons: " + "; ".join(f"{k} ({v})" for k, v in sorted(tally.items())))
    for key in ("surf shacks", "site boards", "shade decks", "rental shacks", "hut signs", "hut slats",
                "hut roof slats", "hut rafters", "hut towels", "wax blocks", "juice windows",
                "juice fruit", "juice jars", "board racks", "surfboards", "wetsuits",
                "showers", "shower grates", "daybeds", "deck tables",
                "shrub pots", "stools", "bollards", "festoon spans", "festoon bulbs",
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
