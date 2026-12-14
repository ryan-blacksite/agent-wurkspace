"""par_irish_pubs_harbor_v2 (job 1079): harbor Irish pubs (office swarm, paradise layer 13).

SWARM.md job table, row 1079, word for word:
"| 1079 | `par_irish_pubs_harbor_v2` | Harbor Irish pubs (requeued): stone-front pubs with green awnings,
booths and a beer garden at the back | `piph2x_` | `City/Paradise/IrishPubsHarbor2` |  | open |"

The earlier row 962 (`par_irish_pubs_harbor`, prefix piphx_) failed with a claim only and nothing was
handed in, so this is the requeued job under a new id and prefix; there is no earlier script to start
from (checked main).

Governing text: this row is in "layer 13" (the 30 Paradise hangout rows 1012-1041 plus the requeues,
Dec 14), which inherits the Paradise hangout rules stated for the layers before it: "add-only hangouts
for every family: own prefix and folder, `city_clear.Clearance` before every piece, stand on
`clear.ground(x, y)`, skip and log where that finds nothing, invented names, no people, no real
brands, no browns on furniture, never Ryan's tower, clear of every earlier job's pieces and every boat
lane. Every merge gate and RULES.md rule holds. No final pass." Plus RULES.md "City build-out rules
(Dec 11)": additions only, destroy only your own prefix at the start, never save, and the look rule
(whites, light and mid greys, glass, brushed and dark metal, real proportions, invented names). The
one dark-timber note is the pub's own architectural trim, door and bar front (the same reading
par_pubs_old_town uses for its wood-and-brass pubs); every other surface stays stone, render, metal,
glass, green leather or brass. Ryan's Dec 13 utopia rule: tons of places to hang out, pubs included,
added on top of what is built, never replacing it.

What it builds (label prefix piph2x_, folder City/Paradise/IrishPubsHarbor2; engine shapes and
existing project materials and leaf meshes only, no new assets, nothing hidden, nothing saved):
- Up to three harbor Irish pubs on the landward shore lawn facing the harbor decks (tower_city_bay's
  west and north shore decks, promenade paving top about z -3699): west-shore sites centred at
  x 4950 facing east over the water (yaw 0), north-shore sites centred at y 4950 facing north over
  the water (yaw 90), tried in an interleaved order with small nudges along the shore. A site is used
  only when all nine traced ground points over its footprint are dry land (never the bay water
  plane), vary by at most 60 cm, sit outside the River Walk keep-out, and the whole site box (deck
  through ridge height) passes city_clear.Clearance; the first clear nudge wins and is claimed whole.
  A site with no clear nudge is skipped whole and logged, piece by piece never forced. The pub front
  terrace stops landward of the shore deck edge, so the promenade walk, its railing and the bay piers
  are never approached.
- Each pub is a freestanding pavilion, 14.0 m wide (along the shore) x 7.0 m deep, on its own stone
  deck (top 14 cm over the highest traced ground, stone skirt closing the low side): a stone front
  wall built round a glazed double door and two glazed windows with dark mullion frames, cream-render
  side and back walls, dark timber posts and header beam carrying the lit invented-name board, green
  sloped awnings with valances over both windows and the door, two wall lanterns flanking the door,
  and a pitched slate roof with overhanging eaves, stepped gable ends, a ridge cap and a stone chimney.
- Inside, open to walk into through the glazed door: an interior stone floor, a long bar (900 cm)
  along the back wall with a dark timber panelled front, pale stone top and brass foot rail, six bar
  stools, a back-bar with three pale shelves of bottles and a warm glow strip, taps and glasses on the
  counter, three pendant globes hung from timber beams; two green-leather snug booths (high-backed
  timber bench with green pads, stone-topped table, chair opposite) along the left wall; a dartboard
  on the right wall over a pale oche line with a high table and stools; two round dining tables with
  chairs, plates, candles, bottles and goblets in the middle.
- A front terrace strip: two sidewalk benches facing the water, two barrel tables flanking the door,
  square planters with shrubs and flowers at the corners.
- A beer garden at the back, behind the pub (through its back door): a gravel yard inside a low stone
  wall with dark timber fence panels above it and a gate gap in the back wall, three long trestle
  tables with benches, mugs and candles, two shade trees (tapered bark trunks, scaffold limbs, crowns
  of many small leaf-card clusters), festoon strands on black posts from the pub's back corners,
  long planters, litter bins, barrels, and a lit "BEER GARDEN" board over the back door. Warm
  shadowless point lights inside, on the terrace and in the garden (three per pub).
Repeated parts are instanced (one InstancedStaticMeshComponent actor per part and material); texts
and lights are spawned per pub. No people, no real brands, invented names only.

Run in the live editor (PC session only, after the harbor decks it fronts):
    py "Scripts/par_irish_pubs_harbor_v2.py"
Log: par_irish_pubs_harbor_v2.txt next to this script. Safe to re-run: it loads every material first
(a missing asset stops the run before anything is destroyed), then destroys only piph2x_ actors and
rebuilds the same pubs on the same sites. Units are cm, z is up, +x toward the bay, +y north.
Model: Muse Ember 1.1 Free.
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
import city_plan as CP  # noqa: E402

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "piph2x_"
FOLDER = "City/Paradise/IrishPubsHarbor2"

SF = "/Game/City/Storefronts/"
SFI = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
PL = "/Game/City/Plazas/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
PD = "/Game/Bay/ParkDetail/"

# Existing materials only, first choice first. Every path was checked under unreal/Content on this
# branch. A key with nothing loadable stops the run before anything is destroyed (RULES checklist 8).
MATS = {
    "stone": [SFI + "MI_SF_Stone", SFI + "MI_SF_StoneLight", PL + "M_PLZ_Stone"],
    "stone_light": [SFI + "MI_SF_StoneLight", PL + "M_PLZ_Stone", SFI + "MI_SF_PaleStone"],
    "cream": [SFI + "MI_SF_PaintCream", SFI + "MI_SF_PaleStone"],
    "pale": [SFI + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "slate": ["/Game/Bay/PromenadeDetail/MI_Prom_HouseRoof_slate", PL + "M_PLZ_DarkMetal"],
    "timber_dark": [LX + "M_Lifex_WoodDark", SFI + "MI_SF_Timber"],
    "timber_light": [LX + "M_Lifex_WoodLight", SFI + "MI_SF_Timber"],
    "bench_wood": [LX + "M_Lifex_BenchWood", LX + "M_Lifex_WoodLight"],
    "black": [LX + "M_Lifex_Black", PL + "M_PLZ_Black"],
    "dark_metal": [SFI + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", PL + "M_PLZ_Steel"],
    "brass": [SFI + "MI_SF_BrassGold", SF + "M_SF_BrassGold"],
    "glass": [SFI + "MI_SF_Glass", SF + "M_SF_Glass"],
    "pavers": [LX + "M_Lifex_PaverField", PL + "M_PLZ_Concrete"],
    "gravel": [PL + "M_PLZ_Stone", PL + "M_PLZ_Concrete"],
    "int_floor": [SFI + "MI_SF_Paving", RB + "M_RB_PathGranite"],
    "table_top": [LX + "M_Lifex_TableTop", SFI + "MI_SF_PaleStone"],
    "fabric_seat": ["/Game/Floors89/V2/M_F89V2_FabricGrey", LX + "M_Lifex_UmbCream"],
    "booth_green": [SFI + "MI_SF_AwningGreen", LX + "M_Lifex_AwningTeal"],
    "awning_green": [SFI + "MI_SF_AwningGreen", LX + "M_Lifex_AwningTeal"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "soil": [LX + "M_Lifex_Soil", PL + "M_PLZ_Soil"],
    "leaf_shrub": [PD + "MI_ParkX_Leaf_shrub_a", PL + "M_PLZ_Shrub"],
    "bark": [LX + "M_Lifex_Bark", PL + "M_PLZ_Trunk"],
    "leaf": [PD + "MI_ParkX_Leaf_shrub_a", PL + "M_PLZ_Shrub"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "wire": [LX + "M_Lifex_Wire", LX + "M_Lifex_Black"],
    "lantern": [RB + "M_RB_Lantern", LX + "M_Lifex_BulbAmber"],
    "bottle": [SFI + "MI_SF_Bottle", SFI + "MI_SF_Glass"],
    "candle": [LX + "M_Lifex_Candle"],
    "glow_warm": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "canvas": [LX + "M_Lifex_UmbCream"],
}
LEAF_MESHES = [LX + "SM_Lifex_LeafA", LX + "SM_Lifex_LeafB"]

PUB_NAMES = [
    "THE EMERALD ANCHOR", "THE CLADDAGH CROWN", "TIDELINE TAVERN", "THE COPPER KETTLE",
    "BRINE AND OAK ARMS", "THE GULL AND BARLEYCORN", "HARBORMASTER ARMS", "THE TIDEWATER STAG",
]

MAX_PUBS = 3
MAX_LIGHTS = 24
FLAT_TOL = 60.0
WATER_TOL = 5.0
FOOT_H = 590.0          # ridge top over the deck top
SPACING = 2600.0        # minimum centre distance between two pubs

# Candidate sites: (wx, wy, yaw, tag). West-shore sites sit at x 4950 facing east (+x, yaw 0) over the
# west deck; north-shore sites at y 4950 facing north (+y, yaw 90) over the north deck. The whole site
# (pub, terrace, beer garden) stays landward of the deck edge at 5600. Tried interleaved so the pubs
# spread round the harbor; each is nudged along the shore before it is given up (see SHORE_OFFSETS).
CANDIDATES = [
    (4950.0, 4200.0, 0.0, "west-4200"),
    (4200.0, 4950.0, 90.0, "north-4200"),
    (4950.0, 2600.0, 0.0, "west-2600"),
    (2600.0, 4950.0, 90.0, "north-2600"),
    (4950.0, 1000.0, 0.0, "west-1000"),
    (1000.0, 4950.0, 90.0, "north-1000"),
    (4950.0, -800.0, 0.0, "west-m800"),
    (-600.0, 4950.0, 90.0, "north-m600"),
    (4950.0, -2400.0, 0.0, "west-m2400"),
    (-2200.0, 4950.0, 90.0, "north-m2200"),
    (4950.0, -3600.0, 0.0, "west-m3600"),
    (4950.0, -5200.0, 0.0, "west-m5200"),
    (4950.0, -6800.0, 0.0, "west-m6800"),
    (4950.0, -8400.0, 0.0, "west-m8400"),
]
SHORE_OFFSETS = [0.0, 650.0, -650.0, 1300.0, -1300.0, -420.0]

LOG = []
COUNT = {}
SKIPPED = []
PLACES = []
M = {}
SEQ = {"text": 0, "light": 0}
_capped = [False]
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. A missing key stops the run before anything is
    destroyed (RULES.md checklist item 8)."""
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
    for mp in LEAF_MESHES:
        if not eal.does_asset_exist(mp):
            raise RuntimeError(f"missing leaf mesh {mp}")
    log(f"materials: {len(M)} existing assets loaded, none created")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        raise RuntimeError(f"mesh for {label} did not load: {mesh}")
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glow", "bulb", "glass", "wire", "candle", "counter", "flower", "canvas", "dart")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A pub builds into its own Batch, merged only
    when the whole pub succeeds."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []
        self.warned = 0

    def _put(self, label, mesh, mk, t):
        if mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            if self.warned < 20:
                log(f"WARNING: degenerate box {label} at ({x:.0f},{y:.0f},{z:.0f}) {sx:.1f}x{sy:.1f}x{sz:.1f}, skipped")
            self.warned += 1
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def put(self, label, mesh, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        """An instance of any mesh (engine shape or a generated part like a leaf cluster)."""
        if min(sx, sy, sz) <= 0.0:
            return
        self._put(label, mesh, mk, xform(x, y, z, yaw, pitch, roll, sx, sy, sz))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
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


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces."""
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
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
        log(f"  text alignment not set for {label}: {e}")
    a.set_actor_label(P + f"{label}_{SEQ['text']}")
    SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
        if not _capped[0]:
            _capped[0] = True
            log(f"  light cap reached ({MAX_LIGHTS}): the rest of the lights are emissive only")
        return
    a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + f"{label}_{SEQ['light']}")
    SEQ["light"] += 1
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward (toward the harbor front), ly left, z up from oz (the deck top).
    Parts take z0..z1 (heights above the frame) unless *c (a centre height). World pieces are
    axis-aligned to the frame yaw. Positive pitch raises the +lx end of a piece."""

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

    def put(self, label, mesh, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.put(label, mesh, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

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


def keepout(x, y):
    """True when x, y is inside the River Walk keep-out (never build there)."""
    if RWK is None:
        return False
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception:  # noqa: BLE001
        return False


# ------------------------------------------------------------------ small parts (all in a Frame)
def chair_set(f, lx, ly, yaw):
    """A bistro chair facing local +x of its subframe (back at -x)."""
    cf = f.sub(lx, ly, yaw)
    for sx, sy in ((-18.0, -17.0), (-18.0, 17.0), (18.0, -17.0), (18.0, 17.0)):
        cf.box("chair_leg", "dark_metal", sx, sy, 2.0, 46.0, 5.0, 5.0)
    cf.box("chair_seat", "dark_metal", 0.0, 0.0, 44.0, 50.0, 44.0, 42.0)
    cf.box("chair_pad", "fabric_seat", 0.0, 0.0, 50.0, 55.0, 40.0, 38.0)
    cf.box("chair_back", "dark_metal", -21.0, 0.0, 62.0, 78.0, 5.0, 38.0)
    cf.box("chair_back_top", "dark_metal", -21.0, 0.0, 84.0, 93.0, 5.0, 38.0)
    bump("bistro chairs")


def dining_set(f, lx, ly, yaw, rng):
    """A round dining table with a candle, a bottle and goblets, and three chairs facing it."""
    tf = f.sub(lx, ly, yaw)
    tf.cyl("dining_top", "table_top", 0.0, 0.0, 70.0, 76.0, 56.0)
    tf.cyl("dining_base", "dark_metal", 0.0, 0.0, 2.0, 64.0, 8.0)
    tf.cyl("dining_foot", "dark_metal", 0.0, 0.0, 2.0, 7.0, 28.0)
    tf.cyl("dining_candle", "candle", 10.0, 8.0, 76.0, 88.0, 2.8)
    tf.ell("dining_flame", "bulb_amber", 10.0, 8.0, 91.0, 2.0, 2.0, 3.0)
    tf.cyl("dining_bottle", "bottle", -16.0, -14.0, 76.0, 105.0, 4.5)
    tf.cyl("dining_goblet", "glass", 18.0, -18.0, 76.0, 86.0, 3.4)
    tf.cyl("dining_goblet", "glass", -6.0, 22.0, 76.0, 86.0, 3.4)
    for a in (90.0, 210.0, 330.0):
        px, py = rel(0.0, 0.0, a, 38.0, 0.0)
        tf.cyl("dining_plate", "pale", px, py, 76.0, 78.5, 10.0)
    for a in (90.0, 210.0, 330.0):
        aa = a + rng.uniform(-8.0, 8.0)
        cx, cy = rel(0.0, 0.0, aa, 84.0, 0.0)
        chair_set(tf, cx, cy, aa + 180.0)
    bump("dining tables")


def stool_set(f, lx, ly, yaw):
    """A bar stool in its subframe (seat, stem, foot disc, low back at -x)."""
    sf = f.sub(lx, ly, yaw)
    sf.cyl("stool_base", "dark_metal", 0.0, 0.0, 2.0, 6.0, 17.0)
    sf.cyl("stool_stem", "steel", 0.0, 0.0, 6.0, 74.0, 2.8)
    sf.cyl("stool_seat", "fabric_seat", 0.0, 0.0, 74.0, 82.0, 20.0)
    sf.box("stool_post", "dark_metal", -18.0, -13.0, 74.0, 104.0, 4.0, 4.0)
    sf.box("stool_post", "dark_metal", -18.0, 13.0, 74.0, 104.0, 4.0, 4.0)
    sf.box("stool_back", "fabric_seat", -19.0, 0.0, 96.0, 112.0, 5.0, 30.0)
    bump("bar stools")


def booth_set(f, lx0, rng):
    """One snug booth against the left wall (ly -670): high-backed timber bench with green pads facing
    into the room (+ly), its stone-topped table in front and one chair opposite."""
    f.box("booth_back", "timber_dark", lx0, -646.0, 2.0, 150.0, 220.0, 26.0)
    f.box("booth_pad", "booth_green", lx0, -628.0, 48.0, 118.0, 184.0, 10.0)
    f.box("booth_seatbase", "timber_dark", lx0, -585.0, 2.0, 40.0, 200.0, 76.0)
    f.box("booth_seat", "booth_green", lx0, -585.0, 40.0, 50.0, 184.0, 86.0)
    for ex in (-100.0, 100.0):
        f.box("booth_wing", "timber_dark", lx0 + ex, -600.0, 2.0, 118.0, 16.0, 110.0)
    f.box("booth_table", "table_top", lx0, -455.0, 70.0, 76.0, 170.0, 80.0)
    for ex in (-62.0, 62.0):
        f.box("booth_table_leg", "dark_metal", lx0 + ex, -455.0, 2.0, 70.0, 12.0, 64.0)
    f.cyl("booth_bottle", "bottle", lx0 - 30.0, -455.0, 76.0, 105.0, 4.5)
    f.cyl("booth_goblet", "glass", lx0 + 35.0, -445.0, 76.0, 86.0, 3.4)
    chair_set(f, lx0, -325.0, -90.0)
    bump("snug booths")


def bench_set(f, lx, ly, yaw):
    """A sidewalk bench in its subframe, facing local +x: timber slats on dark iron panel ends."""
    bf = f.sub(lx, ly, yaw)
    for sx in (-15.0, 0.0, 15.0):
        bf.box("bench_seat", "bench_wood", sx, 0.0, 44.0, 48.0, 13.0, 200.0)
    bf.box("bench_back", "bench_wood", -27.0, 0.0, 64.0, 74.0, 5.0, 200.0)
    bf.box("bench_back", "bench_wood", -29.0, 0.0, 84.0, 94.0, 5.0, 200.0)
    for ey in (-96.0, 96.0):
        bf.box("bench_end", "dark_metal", -4.0, ey, 2.0, 46.0, 52.0, 7.0)
        bf.box("bench_post", "dark_metal", -26.0, ey, 2.0, 96.0, 7.0, 7.0)
    bump("sidewalk benches")


def barrel_set(f, lx, ly, yaw):
    """A bulged barrel (three stacked cylinders) with two dark bands."""
    bf = f.sub(lx, ly, yaw)
    bf.cyl("barrel_body", "timber_dark", 0.0, 0.0, 2.0, 34.0, 28.0)
    bf.cyl("barrel_body", "timber_dark", 0.0, 0.0, 32.0, 66.0, 33.0)
    bf.cyl("barrel_body", "timber_dark", 0.0, 0.0, 64.0, 96.0, 28.0)
    bf.cyl("barrel_band", "dark_metal", 0.0, 0.0, 30.0, 37.0, 31.5)
    bf.cyl("barrel_band", "dark_metal", 0.0, 0.0, 61.0, 68.0, 31.5)
    bf.cyl("barrel_top", "timber_light", 0.0, 0.0, 96.0, 99.0, 27.0)
    bump("barrels")


def planter_sq(f, lx, ly, yaw, rng):
    """A square stone planter with soil, a clipped shrub and a ring of flowers."""
    pf = f.sub(lx, ly, yaw + rng.uniform(-8.0, 8.0))
    pf.box("planter_sq", "planter", 0.0, 0.0, 0.0, 52.0, 90.0, 90.0)
    pf.box("planter_sq_lip", "planter", 0.0, 0.0, 52.0, 60.0, 100.0, 100.0)
    pf.box("planter_sq_soil", "soil", 0.0, 0.0, 60.0, 65.0, 80.0, 80.0)
    pf.ell("planter_shrub", "leaf_shrub", 0.0, 0.0, 92.0, 34.0, 34.0, 28.0)
    for k in range(5):
        fx, fy = rel(0.0, 0.0, k * 72.0, 27.0, 0.0)
        pf.ell("planter_flower", "flower_white" if k % 2 else "flower_red", fx, fy, 68.0, 6.5, 6.5, 5.0)
    bump("planters")


def planter_long(f, lx, ly, yaw, rng):
    """A long stone planter with a row of shrubs."""
    pf = f.sub(lx, ly, yaw + rng.uniform(-6.0, 6.0))
    pf.box("planter_long", "planter", 0.0, 0.0, 0.0, 48.0, 70.0, 240.0)
    pf.box("planter_long_lip", "planter", 0.0, 0.0, 48.0, 56.0, 80.0, 250.0)
    pf.box("planter_long_soil", "soil", 0.0, 0.0, 56.0, 61.0, 60.0, 230.0)
    for yy in (-80.0, -28.0, 28.0, 80.0):
        pf.ell("planter_shrub", "leaf_shrub", 0.0, yy, 84.0, 30.0, 30.0, 26.0)
    bump("planters")


def shade_tree(f, rng, lx, ly, z0, s=1.0):
    """A shade tree for the beer garden: root flare, tapered trunk, three scaffold limbs and a crown
    of many small leaf-card clusters (never one ball). Foot at (lx, ly, z0)."""
    tf = f.sub(lx, ly, 0.0, z0)
    la = rng.uniform(0.0, 360.0)
    tf.cyl("tree_flare", "bark", 0.0, 0.0, -2.0, 60.0 * s, 58.0 * s)
    tf.cyl("tree_trunk", "bark", 0.0, 0.0, 40.0 * s, 460.0 * s, 30.0 * s)
    tops = []
    for k in range(3):
        a = la + k * 120.0 + rng.uniform(-14.0, 14.0)
        r = math.radians(a)
        bx, by = math.cos(r) * 190.0 * s, math.sin(r) * 190.0 * s
        tf.box("tree_limb", "bark", bx / 2.0, by / 2.0, 400.0 * s, 560.0 * s, 420.0 * s, 22.0 * s,
               yaw=a, pitch=38.0)
        tops.append((bx, by, 580.0 * s, a))
    spots = list(tops)
    for (bx, by, bz, _a) in tops:
        for j in range(2):
            spots.append((bx * rng.uniform(0.45, 0.8), by * rng.uniform(0.45, 0.8),
                          bz * rng.uniform(0.72, 0.9) + j * 60.0 * s, rng.uniform(0.0, 360.0)))
    for j in range(4):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(20.0, 210.0) * s
        spots.append((math.cos(math.radians(a)) * rr, math.sin(math.radians(a)) * rr,
                      rng.uniform(560.0, 760.0) * s, a))
    for (sx, sy, sz, _a) in spots:
        mesh = LEAF_MESHES[rng.randrange(len(LEAF_MESHES))]
        sc = rng.uniform(2.0, 3.1) * s
        tf.put("tree_leaf", mesh, "leaf", sx, sy, sz, sc, sc, sc,
               yaw=rng.uniform(0.0, 360.0), pitch=rng.uniform(-18.0, 18.0))
    tf.cyl("tree_mulch", "soil", 0.0, 0.0, 0.5, 7.0, 150.0 * s)
    bump("shade trees")


def trestle_table(f, rng, lx, ly, z0, yaw=0.0):
    """A long garden table for eight: a pale timber top on dark steel trestles, timber benches both
    sides, mugs and a candle on top. Sits on the beer-garden gravel (top z0)."""
    tf = f.sub(lx, ly, yaw, z0)
    L, W = 320.0, 95.0
    tf.box("tab_top", "timber_light", 0.0, 0.0, 72.0, 80.0, L, W)
    tf.box("tab_edge", "black", 0.0, 0.0, 68.0, 72.0, L + 4.0, W + 4.0)
    for sx in (-110.0, 110.0):
        tf.box("tab_leg", "dark_metal", sx, -30.0, 0.0, 68.0, 8.0, 8.0)
        tf.box("tab_leg", "dark_metal", sx, 30.0, 0.0, 68.0, 8.0, 8.0)
        tf.box("tab_foot", "dark_metal", sx, 0.0, 0.0, 8.0, 10.0, 90.0)
        tf.box("tab_cross", "dark_metal", sx, 0.0, 30.0, 38.0, 8.0, 68.0)
    tf.box("tab_stretcher", "dark_metal", 0.0, 0.0, 24.0, 30.0, 220.0, 8.0)
    for sy in (-1.0, 1.0):
        tf.box("bench_seat", "timber_light", 0.0, sy * 105.0, 44.0, 50.0, L - 20.0, 32.0)
        for sx in (-110.0, 110.0):
            tf.box("bench_leg", "dark_metal", sx, sy * 105.0, 0.0, 44.0, 8.0, 28.0)
    for i in range(4):
        mx = -90.0 + i * 60.0 + rng.uniform(-8.0, 8.0)
        tf.cyl("tab_mug", "canvas", mx, rng.choice((-22.0, 22.0)), 80.0, 94.0, 5.5)
        tf.cyl("tab_mug_band", "brass", mx, 0.0, 86.0, 90.0, 6.0)
    tf.cyl("tab_candle", "candle", 60.0, 0.0, 80.0, 93.0, 3.0)
    tf.ell("tab_flame", "bulb_warm", 60.0, 0.0, 96.0, 2.0, 2.0, 3.0)
    tf.cyl("tab_bottle", "bottle", -40.0, 10.0, 80.0, 109.0, 4.5)
    bump("trestle tables")


def festoon(f, lx0, ly0, z0, lx1, ly1, z1, sag=60.0, step=260.0):
    """A sagging wire with warm bulbs between two local points of f (z are heights above the deck)."""
    b = f.b
    x0, y0 = f.world(lx0, ly0)
    x1, y1 = f.world(lx1, ly1)
    wz0, wz1 = f.oz + z0, f.oz + z1
    ln = math.hypot(x1 - x0, y1 - y0)
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                    wz0 + (wz1 - wz0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        hl = math.hypot(dx, dy)
        if hl < 0.5:
            continue
        b.box("fest_wire", "wire", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, dz), 1.0, 1.0, math.degrees(math.atan2(dy, dx)),
              math.degrees(math.atan2(dz, hl)))
    yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
    for i, p in enumerate(pts[1:-1]):
        b.cyl("fest_holder", "black", p[0], p[1], p[2] - 0.25, 3.5, 1.2, yaw)
        b.ell("fest_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 7.0, 3.6, 3.6, 5.0, yaw)
    bump("festoon spans")


def festoon_post(f, lx, ly):
    """One black festoon post with a brass-banded finial bulb. Returns its top (lx, ly, z)."""
    f.cyl("fest_post", "dark_metal", lx, ly, 0.0, 420.0, 4.5)
    f.cyl("fest_cap", "brass", lx, ly, 416.0, 424.0, 6.0)
    f.ell("fest_finial", "bulb_warm", lx, ly, 430.0, 4.0, 4.0, 5.0)
    bump("festoon posts")
    return lx, ly, 424.0


# ------------------------------------------------------------------ deck and the pub
def deck_set(f):
    """The site deck (top at f's z 0): a buried body, a stone paver top over the whole footprint, and a
    stone skirt round the edge closing the gap to lower ground. The beer-garden gravel inset and the
    interior floor sit on top of it (never coplanar)."""
    f.box("deck_body", "soil", -260.0, 0.0, -46.0, -4.0, 1640.0, 1520.0)
    f.box("deck_top", "pavers", -260.0, 0.0, -4.0, 0.0, 1640.0, 1520.0)
    f.box("deck_skirt", "stone", 552.0, 0.0, -80.0, -2.0, 16.0, 1520.0)
    f.box("deck_skirt", "stone", -1072.0, 0.0, -80.0, -2.0, 16.0, 1520.0)
    f.box("deck_skirt", "stone", -260.0, 752.0, -80.0, -2.0, 1640.0, 16.0)
    f.box("deck_skirt", "stone", -260.0, -752.0, -80.0, -2.0, 1640.0, 16.0)
    bump("decks")


def pub_build(f, name, rng):
    """One harbor Irish pub in frame f (origin at the building centre on the deck top, +lx toward the
    harbor front, beer garden behind at -lx)."""
    deck_set(f)
    # beer-garden gravel inset (top 3 cm over the deck) and the interior stone floor (top 2 cm)
    f.box("garden_gravel", "gravel", -670.0, 0.0, 0.0, 3.0, 620.0, 1360.0)
    f.box("int_floor", "int_floor", 0.0, 0.0, 0.0, 2.0, 640.0, 1340.0)

    # --- shell: stone front built round its openings, cream-render sides and back
    f.box("front_sill", "stone", 335.0, 0.0, 0.0, 95.0, 30.0, 1400.0)
    f.box("front_header", "stone", 335.0, 0.0, 265.0, 380.0, 30.0, 1400.0)
    for py0, py1 in ((-700.0, -520.0), (-260.0, -170.0), (170.0, 260.0), (520.0, 700.0)):
        f.box("front_pier", "stone", 335.0, (py0 + py1) / 2.0, 95.0, 265.0, 30.0, py1 - py0)
    f.box("back_wall", "cream", -335.0, -395.0, 0.0, 380.0, 30.0, 610.0)
    f.box("back_wall", "cream", -335.0, 395.0, 0.0, 380.0, 30.0, 610.0)
    f.box("back_header", "cream", -335.0, 0.0, 240.0, 380.0, 30.0, 180.0)
    for sy in (-1.0, 1.0):
        f.box("side_wall", "cream", 15.0, sy * 685.0, 0.0, 380.0, 670.0, 30.0)
    # stepped gable ends under the roof slabs
    for sy in (-1.0, 1.0):
        f.box("gable", "cream", 0.0, sy * 685.0, 380.0, 470.0, 320.0, 30.0)
        f.box("gable", "cream", 0.0, sy * 685.0, 470.0, 520.0, 180.0, 30.0)
        f.box("gable", "cream", 0.0, sy * 685.0, 520.0, 556.0, 70.0, 30.0)
    # roof: two slate slabs meeting at the ridge, ridge cap, stone chimney
    f.boxc("roof_front", "slate", 215.0, 0.0, 467.5, 480.0, 1520.0, 10.0, pitch=-23.3)
    f.boxc("roof_back", "slate", -215.0, 0.0, 467.5, 480.0, 1520.0, 10.0, pitch=23.3)
    f.box("roof_ridge", "dark_metal", 0.0, 0.0, 556.0, 568.0, 36.0, 1520.0)
    f.box("chimney", "stone", -180.0, 380.0, 440.0, 545.0, 64.0, 64.0)
    f.box("chimney_cap", "stone_light", -180.0, 380.0, 545.0, 557.0, 80.0, 80.0)

    # --- timber trim: front posts, header beam, side and back studs and rails
    for py in (-650.0, -192.0, 170.0, 628.0):
        f.box("front_post", "timber_dark", 361.0, py, 0.0, 380.0, 22.0, 22.0)
    f.box("header_beam", "timber_dark", 361.0, 0.0, 318.0, 342.0, 22.0, 1400.0)
    for sy in (-1.0, 1.0):
        f.box("side_rail", "timber_dark", 15.0, sy * 709.0, 296.0, 322.0, 670.0, 18.0)
        for sx in (-320.0, -60.0, 200.0):
            f.box("side_stud", "timber_dark", sx, sy * 709.0, 0.0, 322.0, 20.0, 18.0)
    for bx in (-320.0, -60.0, 200.0):
        f.box("back_stud", "timber_dark", -359.0, bx, 0.0, 322.0, 18.0, 20.0)

    # --- front glazing: window glass recessed in the wall, mullion frames proud of the face
    for yc in (-390.0, 390.0):
        f.box("front_glass", "glass", 335.0, yc, 95.0, 265.0, 6.0, 260.0)
        f.box("win_frame", "dark_metal", 352.0, yc - 131.0, 88.0, 272.0, 9.0, 14.0)
        f.box("win_frame", "dark_metal", 352.0, yc + 131.0, 88.0, 272.0, 9.0, 14.0)
        f.box("win_frame", "dark_metal", 352.0, yc, 258.0, 272.0, 9.0, 276.0)
        f.box("win_frame", "dark_metal", 352.0, yc, 88.0, 102.0, 9.0, 276.0)
        f.box("win_frame", "dark_metal", 352.0, yc, 95.0, 265.0, 9.0, 10.0)
        f.box("win_frame", "dark_metal", 352.0, yc, 174.0, 184.0, 9.0, 260.0)
    # glazed double door (closed), timber kick panels, brass pulls
    f.box("door_glass", "glass", 333.0, -89.0, 118.0, 252.0, 6.0, 162.0)
    f.box("door_glass", "glass", 333.0, 89.0, 118.0, 252.0, 6.0, 162.0)
    f.box("door_timber", "timber_dark", 334.0, 0.0, 2.0, 104.0, 12.0, 340.0)
    f.box("door_timber", "timber_dark", 334.0, 0.0, 104.0, 118.0, 12.0, 340.0)
    f.box("door_timber", "timber_dark", 334.0, 0.0, 104.0, 254.0, 12.0, 20.0)
    f.box("door_frame", "dark_metal", 352.0, -175.0, 0.0, 268.0, 9.0, 14.0)
    f.box("door_frame", "dark_metal", 352.0, 175.0, 0.0, 268.0, 9.0, 14.0)
    f.box("door_frame", "dark_metal", 352.0, 0.0, 254.0, 268.0, 9.0, 364.0)
    f.box("door_brass", "brass", 341.0, -17.0, 96.0, 128.0, 6.0, 10.0)
    f.box("door_brass", "brass", 341.0, 17.0, 96.0, 128.0, 6.0, 10.0)
    # back door to the beer garden (closed timber door with a glazed top)
    f.box("back_door", "timber_dark", -335.0, 0.0, 2.0, 104.0, 12.0, 176.0)
    f.box("back_door_glass", "glass", -335.0, 0.0, 118.0, 232.0, 6.0, 140.0)
    f.box("back_door", "timber_dark", -335.0, 0.0, 104.0, 118.0, 12.0, 176.0)

    # --- green awnings over the windows and the door, with valances
    for yc in (-390.0, 390.0):
        f.boxc("awning", "awning_green", 455.0, yc, 238.0, 230.0, 300.0, 6.0, pitch=-12.0)
        f.box("awning_valance", "awning_green", 556.0, yc, 196.0, 218.0, 8.0, 300.0)
        for ey in (-140.0, 140.0):
            f.box("awning_bracket", "dark_metal", 355.0, yc + ey, 240.0, 262.0, 10.0, 6.0)
    f.boxc("awning_door", "awning_green", 445.0, 0.0, 242.0, 200.0, 380.0, 6.0, pitch=-12.0)
    f.box("awning_valance", "awning_green", 541.0, 0.0, 202.0, 222.0, 8.0, 380.0)

    # --- lit name board on the header beam and wall lanterns flanking the door
    f.box("sign_board", "black", 376.0, 0.0, 302.0, 366.0, 8.0, 800.0)
    f.box("sign_brass", "brass", 376.5, 0.0, 302.0, 312.0, 9.0, 800.0)
    f.text("pub_name", name, 386.0, 0.0, 334.0, 30.0, (255, 224, 182))
    for ly in (-235.0, 235.0):
        f.box("lantern_bracket", "dark_metal", 366.0, ly, 306.0, 312.0, 32.0, 6.0)
        f.box("lantern_cap", "dark_metal", 368.0, ly, 300.0, 310.0, 34.0, 34.0)
        f.box("lantern_glass", "lantern", 368.0, ly, 272.0, 300.0, 24.0, 24.0)
        f.box("lantern_base", "dark_metal", 368.0, ly, 266.0, 272.0, 28.0, 28.0)

    # --- interior: beams, the long bar, back-bar, stools, taps and glasses
    for bx in (-230.0, 0.0, 230.0):
        f.box("beam", "timber_dark", bx, 0.0, 368.0, 384.0, 26.0, 1340.0)
    f.box("counter_body", "timber_dark", -222.5, 0.0, 2.0, 102.0, 75.0, 900.0)
    by = -380.0
    while by <= 380.0:
        f.box("counter_batten", "timber_light", -183.0, by, 18.0, 92.0, 9.0, 8.0)
        by += 95.0
    f.box("counter_top", "pale", -222.5, 0.0, 102.0, 111.0, 105.0, 932.0)
    f.box("counter_plinth", "dark_metal", -260.0, 0.0, 2.0, 12.0, 10.0, 900.0)
    f.box("foot_rail", "brass", -150.0, 0.0, 24.0, 30.0, 6.0, 840.0)
    for ry in (-300.0, 0.0, 300.0):
        f.box("foot_rail_bracket", "brass", -168.0, ry, 25.0, 29.0, 30.0, 5.0)
    for i in range(6):
        stool_set(f, -132.0, -375.0 + i * 150.0, 180.0 + rng.uniform(-6.0, 6.0))
    f.cyl("counter_bottle", "bottle", -225.0, -150.0, 111.0, 140.0, 4.5)
    f.cyl("counter_bottle", "bottle", -225.0, 180.0, 111.0, 140.0, 4.5)
    f.cyl("counter_goblet", "glass", -210.0, -60.0, 111.0, 121.0, 3.4)
    f.cyl("counter_goblet", "glass", -210.0, 90.0, 111.0, 121.0, 3.4)
    for tx in (-120.0, 0.0, 120.0):
        f.cyl("tap", "brass", -208.0, tx, 111.0, 151.0, 2.5)
        f.box("tap_handle", "black", -208.0, tx, 146.0, 158.0, 4.0, 10.0)
    f.box("backbar_panel", "dark_metal", -308.0, 0.0, 30.0, 240.0, 24.0, 900.0)
    f.box("backbar_cornice", "dark_metal", -308.0, 0.0, 232.0, 244.0, 32.0, 916.0)
    f.box("backbar_glow", "glow_warm", -310.0, 0.0, 218.0, 224.0, 3.0, 800.0)
    for shelf_top in (66.0, 112.0, 158.0):
        f.box("backbar_shelf", "pale", -308.0, 0.0, shelf_top, shelf_top + 5.0, 24.0, 836.0)
    for shelf_top in (71.0, 117.0, 163.0):
        for i in range(9):
            byy = -360.0 + i * 90.0 + rng.uniform(-10.0, 10.0)
            f.cyl("backbar_bottle", "bottle", -308.0, byy, shelf_top, shelf_top + 28.0, 4.5)
    for py in (-280.0, 0.0, 280.0):
        f.cyl("pendant_rod", "dark_metal", -230.0, py, 332.0, 368.0, 1.5)
        f.cyl("pendant_cap", "dark_metal", -230.0, py, 330.0, 338.0, 7.0)
        f.ell("pendant_globe", "bulb_warm", -230.0, py, 316.0, 15.0, 15.0, 17.0)

    # --- snug booths on the left wall, dartboard on the right wall, dining tables in the middle
    booth_set(f, -120.0, rng)
    booth_set(f, 180.0, rng)
    f.box("dart_surround", "timber_dark", -150.0, 655.0, 117.0, 229.0, 112.0, 14.0)
    f.box("dart_surround", "timber_dark", 150.0, 655.0, 117.0, 229.0, 112.0, 14.0)
    for dx in (-150.0, 150.0):
        f.ell("dart_dark", "black", dx, 652.0, 173.0, 28.0, 4.0, 28.0)
        f.ell("dart_cream", "pale", dx, 649.0, 173.0, 20.0, 4.0, 20.0)
        f.ell("dart_inner", "dark_metal", dx, 646.0, 173.0, 12.0, 4.0, 12.0)
        f.ell("dart_red", "flower_red", dx, 643.0, 173.0, 6.0, 4.0, 6.0)
    f.box("dart_oche", "pale", 0.0, 430.0, 2.0, 3.5, 340.0, 22.0)
    f.cyl("high_table", "table_top", 0.0, 530.0, 98.0, 104.0, 42.0)
    f.cyl("high_table_base", "dark_metal", 0.0, 530.0, 2.0, 92.0, 7.0)
    stool_set(f, -85.0, 530.0, 0.0)
    stool_set(f, 85.0, 530.0, 180.0)
    dining_set(f, 60.0, -140.0, rng.uniform(0.0, 360.0), rng)
    dining_set(f, 40.0, 250.0, rng.uniform(0.0, 360.0), rng)
    for byy in (-255.0, 255.0):
        barrel_set(f, 270.0, byy, rng.uniform(0.0, 360.0))

    # --- front terrace: benches facing the water, barrel tables, planters
    bench_set(f, 500.0, -380.0, 0.0)
    bench_set(f, 500.0, 380.0, 0.0)
    barrel_set(f, 430.0, -300.0, rng.uniform(0.0, 360.0))
    barrel_set(f, 430.0, 300.0, rng.uniform(0.0, 360.0))
    planter_sq(f, 480.0, -620.0, 0.0, rng)
    planter_sq(f, 480.0, 620.0, 0.0, rng)
    planter_long(f, 520.0, 0.0, 0.0, rng)

    # --- beer garden at the back: stone wall and timber fence, gate gap, tables, trees, festoons
    f.box("garden_wall", "stone", -965.0, -395.0, 3.0, 58.0, 30.0, 610.0)
    f.box("garden_wall", "stone", -965.0, 395.0, 3.0, 58.0, 30.0, 610.0)
    f.box("garden_wall", "stone", -665.0, -685.0, 3.0, 58.0, 630.0, 30.0)
    f.box("garden_wall", "stone", -665.0, 685.0, 3.0, 58.0, 630.0, 30.0)
    for gy in (-395.0, 395.0):
        for gz in (62.0, 82.0, 102.0):
            f.box("garden_fence", "timber_dark", -965.0, gy, gz, gz + 12.0, 8.0, 610.0)
    for py in range(-700, 701, 175):
        if -110 < py < 110:
            continue
        f.box("garden_fence_post", "timber_dark", -965.0, float(py), 58.0, 118.0, 14.0, 14.0)
    for sy in (-1.0, 1.0):
        for gz in (62.0, 82.0, 102.0):
            f.box("garden_fence", "timber_dark", -665.0, sy * 685.0, gz, gz + 12.0, 630.0, 8.0)
        for px in (-950.0, -700.0, -450.0):
            f.box("garden_fence_post", "timber_dark", px, sy * 685.0, 58.0, 118.0, 14.0, 14.0)
    f.box("garden_sign_board", "black", -358.0, 0.0, 262.0, 318.0, 8.0, 420.0)
    f.text("garden_sign", "BEER GARDEN", -366.0, 0.0, 290.0, 22.0, (255, 224, 182), yaw=180.0)
    for ty in (-420.0, 0.0, 420.0):
        trestle_table(f, rng, -650.0, ty, 3.0, yaw=0.0)
    shade_tree(f, rng, -850.0, -520.0, 3.0, 1.0)
    shade_tree(f, rng, -850.0, 520.0, 3.0, 1.08)
    shade_tree(f, rng, -500.0, -580.0, 3.0, 0.88)
    p_s = festoon_post(f, -920.0, -620.0)
    p_n = festoon_post(f, -920.0, 620.0)
    p_m = festoon_post(f, -650.0, -210.0)
    festoon(f, p_s[0], p_s[1], p_s[2], p_n[0], p_n[1], p_n[2], sag=80.0)
    festoon(f, p_s[0], p_s[1], p_s[2], -365.0, -650.0, 335.0, sag=55.0)
    festoon(f, p_n[0], p_n[1], p_n[2], -365.0, 650.0, 335.0, sag=55.0)
    festoon(f, p_m[0], p_m[1], p_m[2], p_s[0], p_s[1], p_s[2], sag=60.0)
    festoon(f, p_m[0], p_m[1], p_m[2], p_n[0], p_n[1], p_n[2], sag=60.0)
    planter_long(f, -900.0, -250.0, 0.0, rng)
    planter_long(f, -900.0, 250.0, 0.0, rng)
    barrel_set(f, -520.0, -600.0, rng.uniform(0.0, 360.0))
    barrel_set(f, -520.0, 600.0, rng.uniform(0.0, 360.0))
    for bx0, by0 in ((-560.0, -620.0), (-560.0, 620.0)):
        f.cyl("garden_bin", "dark_metal", bx0, by0, 3.0, 87.0, 26.0)
        f.cyl("garden_bin_lid", "steel", bx0, by0, 87.0, 99.0, 30.0)

    f.light("pub_light_in", -150.0, 0.0, 300.0, 260.0, 850.0)
    f.light("pub_light_front", 460.0, 0.0, 280.0, 180.0, 720.0)
    f.light("pub_light_garden", -650.0, 0.0, 320.0, 220.0, 900.0)
    bump("pubs")


# ------------------------------------------------------------------ sites
GROUND_PTS = [(-980.0, -670.0), (-980.0, 670.0), (500.0, -670.0), (500.0, 670.0),
              (-260.0, 0.0), (-260.0, -670.0), (-260.0, 670.0), (500.0, 0.0), (-980.0, 0.0)]
FOOT_CORNERS = [(-1080.0, -760.0), (-1080.0, 760.0), (560.0, -760.0), (560.0, 760.0)]


def try_site(b, clear, wx, wy, yaw, tag, rng, name):
    """One pub at (wx, wy) turned yaw, when its ground is dry and flat, it misses the River Walk
    keep-out, every earlier pub and every obstacle. Returns True when placed (and claimed)."""
    what = f"pub {tag} '{name}' at ({wx:.0f}, {wy:.0f})"
    for (cx0, cy0) in PLACES_XY:
        if math.hypot(wx - cx0, wy - cy0) < SPACING:
            log(f"skip {what}: within {SPACING:.0f} cm of an earlier pub")
            SKIPPED.append(what)
            return False
    corners = [rel(wx, wy, yaw, ox, oy) for ox, oy in FOOT_CORNERS]
    for (qx, qy) in corners:
        if keepout(qx, qy):
            log(f"skip {what}: inside the River Walk keep-out")
            SKIPPED.append(what)
            return False
    zs = []
    for ox, oy in GROUND_PTS:
        x, y = rel(wx, wy, yaw, ox, oy)
        z = clear.ground(x, y)
        if z is None:
            log(f"skip {what}: no ground at a footprint point")
            SKIPPED.append(what)
            return False
        if abs(z - CP.WATER_Z) <= WATER_TOL:
            log(f"skip {what}: bay water under a footprint point")
            SKIPPED.append(what)
            return False
        zs.append(z)
    span = max(zs) - min(zs)
    if span > FLAT_TOL:
        log(f"skip {what}: ground varies {span:.0f} cm over limit {FLAT_TOL:.0f}")
        SKIPPED.append(what)
        return False
    gz = max(zs)
    pz = gz + 14.0                     # deck top: two slabs over the highest traced ground
    x0, x1 = min(c[0] for c in corners), max(c[0] for c in corners)
    y0, y1 = min(c[1] for c in corners), max(c[1] for c in corners)
    if not clear.is_clear(x0, x1, y0, y1, min(zs) - 50.0, pz + FOOT_H, margin=50.0, what=what):
        SKIPPED.append(what)
        return False
    local = Batch()
    snap = dict(COUNT)
    try:
        pub_build(Frame(local, wx, wy, pz, yaw), name, rng)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"pub FAILED on {tag}, nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        SKIPPED.append(what)
        return False
    clear.claim(x0, x1, y0, y1, min(zs) - 50.0, pz + FOOT_H)
    b.merge(local)
    PLACES_XY.append((wx, wy))
    PLACES.append(f"pub '{name}' at ({wx:.0f}, {wy:.0f}) yaw {yaw:.0f} ({tag})")
    log(f"placed pub '{name}' at ({wx:.0f}, {wy:.0f}) yaw {yaw:.0f} ({tag}), ground {min(zs):.0f}..{gz:.0f}, deck top {pz:.0f}")
    return True


PLACES_XY = []


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    built = 0

    for (wx, wy, yaw, tag) in CANDIDATES:
        if built >= MAX_PUBS:
            break
        for off in SHORE_OFFSETS:
            if built >= MAX_PUBS:
                break
            if yaw == 0.0:
                cx, cy = wx, wy + off
            else:
                cx, cy = wx + off, wy
            rng = random.Random(CP.seed(f"piph2x-{tag}-{cx:.0f}-{cy:.0f}"))
            name = PUB_NAMES[len(PLACES) % len(PUB_NAMES)]
            if try_site(batch, clear, cx, cy, yaw, tag, rng, name):
                built += 1
                break

    batch.flush()
    log(f"pubs built: {built}/{MAX_PUBS} " +
        ("; ".join(PLACES) if PLACES else "none - no clear harbor site, shore left as built"))
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())) or "nothing"))
    log("skipped: " + (", ".join(SKIPPED[:40]) or "none") + f" ({len(SKIPPED)} total)"
        f"; spots not clear: {clear.skipped}")


def write_log():
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-2000:]}")
try:
    write_log()
except Exception:  # noqa: BLE001
    pass
