"""par_luxury_cabana_pools: luxury cabana pools at the mansions' club (SWARM.md job 869).

SWARM.md job table, row 869, word for word:
"| 869 | `par_luxury_cabana_pools` | Luxury cabana pools at the mansions' club: a long pool lined with
private cabanas, fire tables and a grill bar | `plcpx_` | `City/Paradise/CabanaPools` |  | open |"

Governing text, SWARM.md "### Passes on 790-834 and paradise layer 9 (838-880, Dec 13)", word for word
(the parts that bind this job): "861-880 are add-only hangouts for every family, with the same rules
as 739-758: own prefix and folder, `city_clear.Clearance` before every piece, stand on
`clear.ground(x, y)`, skip and log where that finds nothing, invented names, no people, no real
brands, no browns on furniture, never Ryan's tower, clear of every earlier job's pieces. ... Anything
in the bay stays clear of every boat lane. Every RULES.md pass holds. No final pass."
(This job is not rideable and builds nowhere near the bay, so the rideable and boat-lane clauses
need nothing.)

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of places
to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!)..."

What it builds (label prefix plcpx_, folder City/Paradise/CabanaPools; engine shapes and existing
project materials only, no new assets, nothing hidden, nothing removed but its own plcpx_ actors):
Up to two luxury cabana pool clubs in the Estates district (the mansions' district, ring 3
northwest H-K x N8-N9) - the mansions' club: each club is one long pool composition on its own
stone deck, laid over traced ground:
  - a long pool basin (44 m x 12 m): pale tiled floor, submerged entry steps at the west end, a
    submerged bench ledge, stone ring walls with limestone coping (butt-jointed strips, never
    coplanar faces), dark water with underwater glow lenses and cool lights over it;
  - eight private cabanas (four per long side, facing the pool): white posts, layered flat roof
    with black fascia, sheer back/side curtains with fold strips, gathered front curtains with
    accent tie-backs and a front valance, a daybed inside (frame, mattress, bolster, pillows,
    throw, towel roll, book and a side table with a drink), a ceiling fan, and a rug with two
    loungers facing the water on the deck in front;
  - six fire tables (one in each gap between cabana pairs): stone base, dark bowl, logs under an
    emissive fire disc, four stools round each;
  - a grill bar pavilion at the east end: stone counter with a grill grate and fire strip, brass
    foot rail, glass back-bar with bottle shelves, canopy roof on black posts, stools on the deck,
    a till, pendant globes, and the club's lit invented grill name on the counter front;
  - a west entry blade sign with the club's invented name on both faces, palm planters at the
    deck corners, shrub planters on the end decks, festoon strings on poles along both cabana
    rows, bollard lights, palm uplights, and warm shadowless point lights (capped).

Where (checked at run time, nothing guessed): the script scans the Estates blocks
(DP.theme_blocks("estates")), nearest the district centre first (the country club block is the
block nearest the centre, so the mansions' club ground is tried first), on a 250 cm grid kept
15 m inside each block line. A club site (deck plus a 150 cm rim) must have every grid point on
dry traced land (never water, a roof, a wall, glass or another job's furniture), level ground
(range at most 120 cm), no River Walk keep-out point, and a clear city_clear box from 3 m under
to 10 m over the ground, cross-checked with clear.ground() at the centre and inset corners. At
most one club per block and two per run. A block with no passing site is logged and skipped; a
run with no site ends cleanly.

Safety: the only actors destroyed are plcpx_* from a previous run of this script (destroyed after
every material and mesh path has loaded, so a missing asset stops the run with the old build
intact). Nothing existing is moved, hidden, re-materialled or deleted; nothing is hidden by this
job. Repeated parts are instanced (one InstancedStaticMeshComponent actor per part and material).
Lights cast no shadows. No people, no real brands, no browns on furniture.

Run in the live editor (PC session only, after the Estates district 193 is built):
    py "Scripts/par_luxury_cabana_pools.py"
Log: par_luxury_cabana_pools.txt next to this script. Safe to re-run (destroys only plcpx_* first).
Model: Muse Spark 1.3 Contributor (qwen-local builder).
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
import district_plan as DP  # noqa: E402 -- import-safe, no Unreal calls
import outskirts_plan as OP  # noqa: E402 -- import-safe, no Unreal calls

try:
    import rw_keepout as RWK  # noqa: E402 -- import-safe
except Exception:  # noqa: BLE001
    RWK = None

P = "plcpx_"
FOLDER = "City/Paradise/CabanaPools"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

LX = "/Game/City/StreetLife/"
PLZ = "/Game/City/Plazas/"
SFS = "/Game/City/Storefronts/"
SFM = "/Game/City/Storefronts/MI/"
SGT = "/Game/City/Signage/"
RBB = "/Game/City/RealBuildings/"
# Existing materials only, first choice first. Every path was checked against unreal/Content on
# this branch. A key with no loadable path stops the run before anything is destroyed (item 8).
MATS = {
    "deck": [LX + "M_Lifex_PaverField", LX + "M_Lifex_PaverBorder"],
    "deckedge": [LX + "M_Lifex_PaverBorder", LX + "M_Lifex_PaverField"],
    "stone": [PLZ + "M_PLZ_Stone", SFS + "M_SF_Stone"],
    "stonedark": [PLZ + "M_PLZ_StoneDark", SFS + "M_SF_BlackStone"],
    "palestone": [SFM + "MI_SF_PaleStone", PLZ + "M_PLZ_White"],
    "white": [PLZ + "M_PLZ_White", SFM + "MI_SF_PaintCream"],
    "basin": [SFM + "MI_SF_PaleStone", SFS + "M_SF_StoneLight"],
    "water": [PLZ + "M_PLZ_Water"],
    "granite": [RBB + "M_RB_PathGranite", PLZ + "M_PLZ_StoneDark"],
    "limestone": [RBB + "M_RBT_Limestone", SFM + "MI_SF_PaleStone"],
    "glass": [SFS + "M_SF_Glass"],
    "black": [LX + "M_Lifex_Black", SFS + "M_SF_Black"],
    "blackmetal": [SFS + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SFS + "M_SF_BrassGold"],
    "curtain": [SFM + "MI_SF_DimCurtain", SFS + "M_SF_DimCurtain"],
    "cream": [LX + "M_Lifex_UmbCream", SFM + "MI_SF_PaintCream"],
    "teal": [LX + "M_Lifex_AwningTeal", SFS + "M_SF_AwningGreen"],
    "navy": [SFM + "MI_SF_PaintNavy", SFS + "M_SF_PlasterNavy"],
    "cushion": [SFM + "MI_SF_PaintCream", PLZ + "M_PLZ_White"],
    "towel": [SFM + "MI_SF_PaintCream", LX + "M_Lifex_UmbCream"],
    "wooddark": [LX + "M_Lifex_WoodDark", SFS + "M_SF_Timber"],
    "rattan": [SFS + "M_SF_Rattan", LX + "M_Lifex_Rattan"],
    "planter": [LX + "M_Lifex_PlanterStone", SFS + "M_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "leaf": [LX + "M_Lifex_LeafA", SFS + "M_SF_Foliage"],
    "bark": [LX + "MI_Lifex_BarkDark", LX + "M_Lifex_Bark"],
    "glowwarm": [SGT + "M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "glowcool": [SGT + "M_SGN_GlowCool", SGT + "M_SGN_GlowWhite"],
    "bulb": [LX + "M_Lifex_BulbWarm", SGT + "M_SGN_GlowWarm"],
    "wire": [LX + "M_Lifex_Wire", LX + "M_Lifex_Black"],
    "bottle": [SFS + "M_SF_Bottle", SFS + "M_SF_Glass"],
}
MESH_PATHS = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
}
REAL = {}              # mesh key -> True, only the kit meshes that loaded
PALM_H = [900.0]       # SM_ext_palm height at scale 1 (read from its bounds)
SHRUB_H = [100.0]      # SM_ext_shrub height at scale 1 (read from its bounds)

CLUB_NAMES = ["CASA CABANA CLUB", "THE LONG WATER CLUB"]
GRILL_NAMES = ["EMBER & OAK", "SALT & SMOKE"]
ACCENTS = ("teal", "navy")

# Club footprint (local: lx along the pool, ly across). Deck 5600 x 3000; the site box adds RIM.
WALL_T = 40.0                          # basin wall thickness
DECK_L, DECK_W = 5600.0, 3000.0       # deck outer: lx +-2800, ly +-1500
RIM = 150.0                            # checked and claimed rim past the deck, each side
GRID = 250.0                           # pre-scan grid pitch (cm)
MAX_RANGE = 120.0                      # max ground height range under a site (cm)
CHECK_H = 1000.0                       # clearance height over the ground (palm crowns are tallest)
CHECK_D = 300.0                        # and this far under it (skirt and foundation bases)
SITE_W, SITE_D = DECK_L + 2 * RIM, DECK_W + 2 * RIM
WANT = 2                               # at most two clubs per run, one per block
MAX_LIGHTS = 16
CAB_LX = (-1800.0, -600.0, 600.0, 1800.0)   # cabana centres along each side
CAB_CY = 1150.0                        # cabana centre |ly| (front posts face the pool)
FIRE_LX = (-1200.0, 0.0, 1200.0)       # fire tables sit in the gaps between cabana pairs

LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0}
M = {}
_world = [None]
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

# A traced point is a buildable surface only if its actor label names ground and nothing else.
GROUND_WORDS = ("deck", "paving", "pave", "paver", "sand", "beach", "lawn", "court", "plinth", "pad",
                "lot", "ground", "landscape", "terrain", "walk", "plaza", "floor", "slab",
                "boardwalk", "stone", "marble", "inlay", "coping", "green", "fairway", "grass")
BLOCK_WORDS = ("water", "pool_water", "lagoon_water", "roof", "podium", "glass", "umb", "cabana",
               "canopy", "pergola", "pavilion", "gazebo", "wall", "rail", "sign", "house", "mansion",
               "villa", "clubhouse", "gar_slab", "rt_deck", "htl_", "villa_body", "villa_core",
               "bc_house", "sofa", "chair", "lounger", "daybed", "table", "bench", "fire", "fountain",
               "lamp", "stool", "dj_", "curtain", "cushion", "pillow", "towel", "palm", "frond",
               "tree", "leaf", "shrub", "hedge", "bush", "flower", "topiary", "planter", "bar_counter",
               "bar_top", "bar_back", "counter", "tub", "slide", "flume", "river", "green_", "bunker",
               "gatehouse", "court", "pitch", "field")


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


# ------------------------------------------------------------------ loading (before any destroy)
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
    for path in (CUBE, CYL, SPHERE, CONE):
        if unreal.load_asset(path) is None:
            raise RuntimeError(f"missing engine mesh (should be on main): {path}")
    log(f"materials: {len(M)} existing assets loaded, none created")


def load_meshes():
    """The real kit meshes that exist. A missing one is logged and its builder falls back to a
    built piece, so a missing mesh only loses its upgrade, never the build."""
    for key, path in MESH_PATHS.items():
        if not eal.does_asset_exist(path):
            log(f"  note: real mesh {key} missing ({path}): built piece used instead")
            continue
        REAL[key] = True
        try:
            bb = unreal.load_asset(path).get_bounding_box()
            h = max(bb.max.z - bb.min.z, 1.0)
            if key == "palm":
                PALM_H[0] = h
            else:
                SHRUB_H[0] = h
        except Exception as e:  # noqa: BLE001
            log(f"  note: {key} bounds not read ({e}); assuming the default height")
    log(f"real meshes: {len(REAL)} of {len(MESH_PATHS)} loaded"
        + (f"; palm {PALM_H[0]:.0f} cm, shrub {SHRUB_H[0]:.0f} cm tall at scale 1" if REAL else ""))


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
    a.set_actor_label(P + label)   # first: a failure below is still cleaned up on the next run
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM
    try:
        slot_mats = comp.get_materials()          # Map Check: ISM use flagged on each base material
    except Exception:  # noqa: BLE001
        slot_mats = [mat] if mat is not None else []
    for slot_mat in slot_mats:
        base = slot_mat.get_base_material() if slot_mat is not None and hasattr(slot_mat, "get_base_material") else None
        if base is None or base.get_path_name() in _flagged:
            continue
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("glow", "bulb", "glass", "wire", "bottle", "lens")


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights that go
    with them. flush() makes one ISM actor per queue. A club builds into its own Batch, merged
    only if it succeeds."""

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

    def mesh(self, label, mesh, mk, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        """One instance of a real kit mesh (its own size/pivot, scale factors about that pivot)."""
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        if min(sx, sy, sz) < 0.01:
            return
        self._put(label, mesh, mk, xform(x, y, z, yaw, pitch, roll, sx, sy, sz))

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

    def cone(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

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
            ism_actor(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      None if mk == "-" else M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []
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
    c.set_editor_property("text_render_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
    except Exception as e:  # noqa: BLE001
        log(f"  text horizontal alignment not set for {label}: {e}")
    try:
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log(f"  text vertical alignment not set for {label}: {e}")
    mat = unreal.load_asset(TEXT_MAT)
    if mat is not None:
        try:
            c.set_editor_property("text_material", mat)
        except Exception as e:  # noqa: BLE001
            log(f"  note: text material not set for {label}: {e}")
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + f"{label}_{SEQ['text']}")
    SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
        return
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
    a.set_actor_label(P + f"{label}_{SEQ['light']}")
    SEQ["light"] += 1
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx along the pool, ly across it, z up from oz (the highest traced ground).
    The deck top is local 30; parts take z0..z1 (bottom and top) unless named *c (a centre height)."""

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

    def cone(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw)

    def mesh(self, label, mesh, mk, lx, ly, zc, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        """An instance of a real kit mesh at a local spot, turned with the frame."""
        x, y = self.world(lx, ly)
        self.b.mesh(label, mesh, mk, x, y, self.oz + zc, self.yaw + yaw, pitch, roll, sx, sy, sz)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        """A frame at a local spot, turned yaw degrees more (lx, ly in this frame's coords)."""
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)

    def at3(self, lx, ly, lz):
        x, y = self.world(lx, ly)
        return x, y, self.oz + lz


# ------------------------------------------------------------------ ground scan (dry surfaces only)
def trace_point(x, y, ignore):
    """(z, actor label) of the first hit straight down at (x, y), past HLOD stand-ins; (None, '')
    on no hit. Own actors are in the ignore list, so a re-run never traces its own deck."""
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(_world[0], unreal.Vector(x, y, 60000.0),
                                                   unreal.Vector(x, y, -20000.0),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                                   True, ignore, unreal.DrawDebugTrace.NONE, True)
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


def is_dry(label):
    """True when a traced hit names a surface a club may stand on (never water, a roof, furniture)."""
    if label == "landscape":
        return True
    low = label.lower()
    if any(w in low for w in BLOCK_WORDS):
        return False
    return any(w in low for w in GROUND_WORDS)


def keepout(x, y):
    """True when x, y is inside the River Walk keep-out (never build there)."""
    if RWK is None:
        return False
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception:  # noqa: BLE001
        return False


def block_inner(block):
    x0, x1, y0, y1 = OP.block(block)
    return ((x0 + x1) / 2.0, (y0 + y1) / 2.0)


def aabb_half(w, d, yaw):
    """Axis-aligned half extents of a w (lx) x d (ly) rectangle turned by a cardinal yaw."""
    if int(round(yaw)) % 180 == 90:
        return d / 2.0, w / 2.0
    return w / 2.0, d / 2.0


def scan_blocks(blocks, ignore):
    """Trace the GRID over every block's buildable square once: {block: [(ix, iy, z, dry), ...]}."""
    cache = {}
    offs = [i * GRID for i in range(-17, 18)]
    for block in blocks:
        cx, cy = block_inner(block)
        pts = []
        n_dry = 0
        for ix in offs:
            for iy in offs:
                z, label = trace_point(cx + ix, cy + iy, list(ignore))
                dry = z is not None and is_dry(label)
                pts.append((ix, iy, z, dry))
                if dry:
                    n_dry += 1
        cache[block] = pts
        log(f"scan {block}: {n_dry} of {len(pts)} grid points on dry buildable ground")
    return cache


def find_best_spot(clear, cache, blocks, district_key, seed_tag):
    """Best (block, cx, cy, yaw, mn, mx) for a SITE_W x SITE_D club in this district's scanned blocks:
    every grid point under the site (rim included) dry and level, clear of the River Walk keep-out
    and of city_clear, and agreeing with clear.ground() at the centre and inset corners. Pool-nearest
    is not ranked here (the club brings its own pool); the most level passing spot wins, with a seeded
    tie-break so a re-run picks the same spots. Returns (spot or None, tally)."""
    tally = {}
    tx, ty = DP.DISTRICTS[district_key]["centre"]
    best = None
    best_key = None
    rng = random.Random(OP.seed(seed_tag))
    for block in blocks:
        cxb, cyb = block_inner(block)
        pts = cache[block]
        for (ix, iy) in [(p[0], p[1]) for p in pts]:
            cx, cy = cxb + ix, cyb + iy
            for yaw in (0.0, 90.0):
                ahw, ahd = aabb_half(SITE_W, SITE_D, yaw)
                if abs(ix) + ahw > 4500.0 - 1500.0 or abs(iy) + ahd > 4500.0 - 1500.0:
                    tally["footprint outside the buildable square"] = tally.get("footprint outside the buildable square", 0) + 1
                    continue
                x0, x1, y0, y1 = cx - ahw, cx + ahw, cy - ahd, cy + ahd
                if keepout(cx, cy) or keepout(x0, y0) or keepout(x0, y1) or keepout(x1, y0) or keepout(x1, y1):
                    tally["River Walk keep-out"] = tally.get("River Walk keep-out", 0) + 1
                    continue
                zs, bad = [], None
                for (jx, jy, z, dry) in pts:
                    if abs(jx - ix) <= ahw and abs(jy - iy) <= ahd:
                        if z is None:
                            bad = "no ground under the site"
                            break
                        if not dry:
                            bad = "water, roof or furniture under the site"
                            break
                        zs.append(z)
                if bad:
                    tally[bad] = tally.get(bad, 0) + 1
                    continue
                if len(zs) < 8:
                    tally["too few ground samples"] = tally.get("too few ground samples", 0) + 1
                    continue
                mn, mx = min(zs), max(zs)
                if mx - mn > MAX_RANGE:
                    tally["ground varies over 120 cm"] = tally.get("ground varies over 120 cm", 0) + 1
                    continue
                why = clear.blocked_by(x0, x1, y0, y1, mn - CHECK_D, mx + CHECK_H, margin=120.0)
                if why is not None:
                    key = f"blocked by {why}"
                    tally[key] = tally.get(key, 0) + 1
                    continue
                agree = True
                for dx, dy in ((0.0, 0.0), (ahw - 250.0, ahd - 250.0), (-(ahw - 250.0), ahd - 250.0),
                               (ahw - 250.0, -(ahd - 250.0)), (-(ahw - 250.0), -(ahd - 250.0))):
                    gz = clear.ground(cx + dx, cy + dy)
                    if gz is None or gz < mn - 80.0 or gz > mx + 80.0:
                        agree = False
                        break
                if not agree:
                    tally["city_clear ground disagrees with the scan"] = tally.get(
                        "city_clear ground disagrees with the scan", 0) + 1
                    continue
                score = (mx - mn, math.hypot(cx - tx, cy - ty), rng.random())
                if best_key is None or score < best_key:
                    best_key = score
                    best = {"block": block, "cx": cx, "cy": cy, "yaw": yaw, "mn": mn, "mx": mx,
                            "aabb": (x0, x1, y0, y1)}
    return best, tally


# ------------------------------------------------------------------ small parts (all in a Frame)
def palm(f, rng, lx, ly, z0, h, uplight=True):
    """A palm: the real SM_ext_palm mesh scaled to h when it loads, else a slim ringed trunk with a
    crown of drooping fronds built from boxes."""
    if "palm" in REAL:
        s = h / PALM_H[0]
        f.mesh("palm", MESH_PATHS["palm"], None, lx, ly, z0, yaw=rng.uniform(0.0, 360.0), sx=s, sy=s, sz=s)
        if uplight:
            f.cyl("palm_uplight", "glowwarm", lx, ly, z0 - 1.0, z0 + 4.0, 16.0)
        bump("palms")
        return
    lean = rng.uniform(-4.0, 4.0)
    la = rng.uniform(0.0, 360.0)
    segs = 6
    sh = (h - 50.0) / segs
    x, y = lx, ly
    for k in range(segs):
        r = 20.0 - k * 1.2
        dx, dy = rel(0.0, 0.0, la, math.sin(math.radians(lean)) * sh, 0.0)
        f.cyl("palm_trunk", "bark", x + dx / 2.0, y + dy / 2.0, z0 + k * sh - 2.0, z0 + (k + 1) * sh, r)
        f.cyl("palm_ring", "bark", x + dx, y + dy, z0 + (k + 1) * sh - 6.0, z0 + (k + 1) * sh, r + 2.5)
        x, y = x + dx, y + dy
    top = z0 + h - 50.0
    f.ell("palm_head", "bark", x, y, top + 18.0, 32.0, 32.0, 50.0)
    for k in range(10):
        a = k * 36.0 + rng.uniform(-8.0, 8.0)
        ln = rng.uniform(320.0, 400.0)
        p = rng.uniform(-5.0, 30.0) if k % 3 == 0 else -rng.uniform(5.0, 30.0)
        p2 = p - rng.uniform(25.0, 40.0)
        l1, l2 = ln * 0.52, ln * 0.52
        rl = rng.uniform(-12.0, 12.0)
        cx, cy = rel(x, y, a, math.cos(math.radians(p)) * l1 / 2.0, 0.0)
        f.boxc("palm_frond", "leaf", cx, cy, top + 36.0 + math.sin(math.radians(p)) * l1 / 2.0, l1, 32.0, 2.5,
               yaw=a, pitch=p, roll=rl)
        ex = math.cos(math.radians(p)) * l1
        ez = top + 36.0 + math.sin(math.radians(p)) * l1
        cx, cy = rel(x, y, a, ex + math.cos(math.radians(p2)) * l2 / 2.0, 0.0)
        f.boxc("palm_frond", "leaf", cx, cy, ez + math.sin(math.radians(p2)) * l2 / 2.0, l2, 20.0, 2.5,
               yaw=a, pitch=p2, roll=rl)
    if uplight:
        f.cyl("palm_uplight", "glowwarm", lx, ly, z0 - 1.0, z0 + 4.0, 16.0)
    bump("palms")


def shrub(f, rng, lx, ly, z0, h=95.0):
    """A clipped shrub: the real SM_ext_shrub mesh scaled to h when it loads, else layered clumps."""
    if "shrub" in REAL:
        s = h / SHRUB_H[0]
        f.mesh("shrub", MESH_PATHS["shrub"], None, lx, ly, z0, yaw=rng.uniform(0.0, 360.0), sx=s, sy=s, sz=s)
    else:
        f.ell("shrub", "leaf", lx, ly, z0 + h * 0.42, h * 0.55, h * 0.5, h * 0.45)
        f.ell("shrub", "leaf", lx + h * 0.3, ly + h * 0.18, z0 + h * 0.62, h * 0.36, h * 0.34, h * 0.32)
        f.ell("shrub", "leaf", lx - h * 0.32, ly - h * 0.15, z0 + h * 0.6, h * 0.34, h * 0.36, h * 0.3)
    bump("shrubs")


def palm_planter(f, rng, lx, ly):
    """A square stone planter with soil and a palm, at a deck corner."""
    f.box("planter_lip", "deckedge", lx, ly, 30.0, 42.0, 84.0, 84.0)
    f.box("planter_body", "palestone", lx, ly, 38.0, 88.0, 72.0, 72.0)
    f.box("planter_soil", "soil", lx, ly, 88.0, 96.0, 58.0, 58.0)
    palm(f, rng, lx, ly, 94.0, 640.0)
    bump("palm planters")


def shrub_planter(f, rng, lx, ly):
    """A low stone planter on an end deck, with shrubs and flower heads."""
    f.box("planter_body", "palestone", lx, ly, 30.0, 76.0, 54.0, 120.0)
    f.box("planter_soil", "soil", lx, ly, 76.0, 82.0, 42.0, 108.0)
    for dx in (-30.0, 30.0):
        shrub(f, rng, lx + dx, ly, 80.0, h=85.0)
    f.ell("planter_flower", "bulb", lx - 30.0, ly - 30.0, 148.0, 10.0, 10.0, 8.0)
    f.ell("planter_flower", "bulb", lx + 30.0, ly + 30.0, 142.0, 9.0, 9.0, 7.0)
    bump("shrub planters")


def lounger(f, lx, ly, sgn, cushion):
    """A pool lounger 176 long: feet toward the pool (-sgn ly), stepped reclined back at +sgn ly."""
    for u in (-68.0, 68.0):
        for v in (-24.0, 24.0):
            f.box("lounger_leg", "black", lx + u, ly + v * 0.36, 30.0, 56.0, 6.0, 6.0)
    f.box("lounger_frame", "black", lx, ly, 56.0, 64.0, 64.0, 176.0)
    f.box("lounger_pad", cushion, lx, ly - sgn * 6.0, 64.0, 74.0, 58.0, 164.0)
    f.box("lounger_back", cushion, lx, ly + sgn * 80.0, 64.0, 92.0, 58.0, 16.0)
    f.box("lounger_back", cushion, lx, ly + sgn * 92.0, 88.0, 118.0, 58.0, 14.0)
    f.box("lounger_towel", "towel", lx, ly - sgn * 34.0, 74.0, 77.0, 40.0, 100.0)
    bump("loungers")


def festoon(f, p0, p1, sag=40.0):
    """A sagging festoon wire with warm bulbs between two frame-local points (lx, ly, lz)."""
    b = f.b
    w0 = f.at3(*p0)
    w1 = f.at3(*p1)
    ln = math.hypot(w1[0] - w0[0], w1[1] - w0[1])
    n = max(4, int(math.ceil(ln / 260.0)))
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        pts.append((w0[0] + (w1[0] - w0[0]) * t, w0[1] + (w1[1] - w0[1]) * t,
                    w0[2] + (w1[2] - w0[2]) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        hl = math.hypot(c[0] - a[0], c[1] - a[1])
        if hl < 0.5:
            continue
        b.box("festoon_wire", "wire", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, c[2] - a[2]), 1.4, 1.4, math.degrees(math.atan2(c[1] - a[1], c[0] - a[0])),
              -math.degrees(math.atan2(c[2] - a[2], hl)), 0.0)
    for p in pts[1:-1]:
        b.cyl("festoon_drop", "wire", p[0], p[1], p[2] - 6.0, 6.0, 1.6)
        b.ell("festoon_bulb", "bulb", p[0], p[1], p[2] - 11.0, 4.2, 4.2, 5.8, yaw=0.0)
    bump("festoon spans")


def festoon_pole(f, lx, ly):
    f.cyl("festoon_base", "black", lx, ly, 30.0, 36.0, 14.0)
    f.cyl("festoon_pole", "black", lx, ly, 36.0, 318.0, 3.0)
    f.ell("festoon_cap", "bulb", lx, ly, 326.0, 8.0, 8.0, 9.0)
    bump("festoon poles")


def bollard(f, lx, ly):
    f.box("bollard_post", "black", lx, ly, 30.0, 110.0, 10.0, 10.0)
    f.box("bollard_cap", "glowwarm", lx, ly, 110.0, 122.0, 14.0, 14.0)
    bump("bollards")


# ------------------------------------------------------------------ one cabana
def cabana(f, rng, cx, sgn, accent, idx):
    """One private cabana facing the pool: posts, layered roof, curtains, daybed, ceiling fan, and
    a rug with two loungers on the deck in front. sgn is +1 on the north row, -1 on the south row."""
    cy = sgn * CAB_CY
    front = cy - sgn * 160.0      # posts facing the pool
    rear = cy + sgn * 160.0       # posts at the back
    # feet and corner posts
    for px in (cx - 164.0, cx + 164.0):
        for py in (front, rear):
            f.boxc("cab_foot", "black", px, py, 32.0, 22.0, 22.0, 4.0)
            f.box("cab_post", "white", px, py, 30.0, 292.0, 12.0, 12.0)
    # front and rear beams between the posts
    f.box("cab_beam", "white", cx, front, 276.0, 292.0, 352.0, 14.0)
    f.box("cab_beam", "white", cx, rear, 276.0, 292.0, 352.0, 14.0)
    # back curtain with vertical fold strips standing proud toward the daybed
    f.box("cab_back_curtain", "curtain", cx, rear + sgn * 2.0, 38.0, 276.0, 324.0, 4.0)
    for k in range(8):
        fx = cx - 140.0 + k * 40.0
        f.box("cab_back_fold", "curtain", fx, rear - sgn * 6.0, 42.0, 272.0, 12.0, 6.0)
    # side curtains with fold strips, just inside the side posts
    for s2 in (-1.0, 1.0):
        f.box("cab_side_curtain", "curtain", cx + s2 * 166.0, cy, 38.0, 276.0, 3.0, 280.0)
        for k in range(7):
            fy = cy - 120.0 + k * 40.0
            f.box("cab_side_fold", "curtain", cx + s2 * 161.0, fy, 42.0, 272.0, 7.0, 12.0)
    # gathered front curtains at the opening corners, with accent tie-back bands
    for s2 in (-1.0, 1.0):
        f.box("cab_front_curtain", "curtain", cx + s2 * 140.0, front, 38.0, 276.0, 36.0, 44.0)
        f.box("cab_tieback", accent, cx + s2 * 140.0, front, 138.0, 156.0, 40.0, 48.0)
        for k in range(3):
            f.box("cab_front_fold", "curtain", cx + s2 * 140.0 + (k - 1) * 12.0, front - sgn * 24.0,
                  42.0, 272.0, 8.0, 4.0)
    # front valance hanging from the front beam, fold strips on its pool face
    f.box("cab_valance", accent, cx, front - sgn * 6.0, 244.0, 280.0, 332.0, 3.0)
    for k in range(9):
        fx = cx - 144.0 + k * 36.0
        f.box("cab_valance_fold", accent, fx, front - sgn * 10.0, 246.0, 278.0, 10.0, 3.0)
    # layered roof: recessed ceiling panel, slab, black fascia all round, raised cap
    f.box("cab_ceiling", "cream", cx, cy, 282.0, 290.0, 330.0, 340.0)
    f.box("cab_roof", "white", cx, cy, 292.0, 306.0, 392.0, 394.0)
    f.box("cab_fascia", "black", cx - 194.0, cy, 284.0, 306.0, 8.0, 394.0)
    f.box("cab_fascia", "black", cx + 194.0, cy, 284.0, 306.0, 8.0, 394.0)
    f.box("cab_fascia", "black", cx, cy - 195.0, 284.0, 306.0, 392.0, 8.0)
    f.box("cab_fascia", "black", cx, cy + 195.0, 284.0, 306.0, 392.0, 8.0)
    f.box("cab_roofcap", "white", cx, cy, 306.0, 314.0, 260.0, 270.0)
    f.box("cab_roofcap", "blackmetal", cx, cy, 314.0, 318.0, 272.0, 282.0)
    # ceiling fan: downrod, hub and four pitched blades over the daybed
    fan0 = rng.uniform(0.0, 90.0)
    f.cyl("fan_rod", "black", cx, cy, 258.0, 284.0, 2.5)
    f.cyl("fan_hub", "blackmetal", cx, cy, 248.0, 262.0, 9.0)
    for k in range(4):
        a = fan0 + k * 90.0
        bx, by = rel(0.0, 0.0, a, 52.0, 0.0)
        f.boxc("fan_blade", "white", cx + bx, cy + by, 256.0, 84.0, 17.0, 2.5, yaw=a, pitch=8.0)
    # daybed: legs, frame, mattress, bolster, pillows, throw, towel roll and a book
    for px in (cx - 85.0, cx + 85.0):
        for py in (cy - 60.0, cy + 60.0):
            f.box("bed_leg", "black", px, py, 30.0, 44.0, 8.0, 8.0)
    f.box("bed_frame", "white", cx, cy + sgn * 30.0, 44.0, 62.0, 210.0, 150.0)
    f.box("bed_mattress", "cushion", cx, cy + sgn * 30.0, 62.0, 80.0, 198.0, 140.0)
    f.box("bed_throw", accent, cx + 70.0, cy + sgn * 30.0, 80.0, 86.0, 54.0, 140.0)
    f.rod("bed_bolster", "cushion", cx - 70.0, cy + sgn * 30.0, 92.0, 130.0, 12.0, roll=90.0)
    for s2 in (-1.0, 1.0):
        f.boxc("bed_pillow", accent, cx - 95.0, cy + sgn * 30.0 + s2 * 36.0, 90.0, 18.0, 60.0, 16.0)
    f.boxc("bed_pillow_flat", "cream", cx - 30.0, cy + sgn * 30.0 - 30.0, 86.0, 44.0, 56.0, 12.0)
    f.rod("bed_towel", "towel", cx + 30.0, cy + sgn * 30.0 + 30.0, 92.0, 70.0, 6.0, roll=90.0)
    f.box("bed_book", "wooddark", cx + 10.0, cy + sgn * 30.0 + 48.0, 80.0, 87.0, 32.0, 24.0)
    f.box("bed_book_pages", "towel", cx + 10.0, cy + sgn * 30.0 + 48.0, 87.0, 89.0, 28.0, 20.0)
    # side table beside the daybed's front corner (clear of the gathered curtain), with a drink
    tx, ty = cx + 125.0, front + sgn * 60.0
    f.cyl("cab_table_foot", "black", tx, ty, 30.0, 36.0, 14.0)
    f.cyl("cab_table_stem", "black", tx, ty, 36.0, 80.0, 3.0)
    f.cyl("cab_table_top", "granite", tx, ty, 80.0, 86.0, 24.0)
    f.cyl("cab_glass", "bottle", tx + 8.0, ty - 6.0, 86.0, 98.0, 3.5)
    # front deck: rug and a pair of loungers facing the pool
    rug_cy = cy - sgn * 305.0
    f.box("cab_rug", "cream", cx, rug_cy, 30.0, 31.6, 260.0, 240.0)
    for s2 in (-1.0, 1.0):
        lounger(f, cx + s2 * 70.0, rug_cy, sgn, "cushion" if idx % 2 else "cream")
    bump("cabanas")


# ------------------------------------------------------------------ fire table
def fire_table(f, rng, lx, ly):
    """A round stone fire table: base, dark bowl, logs under an emissive fire disc, four stools."""
    f.cyl("fire_base", "stonedark", lx, ly, 30.0, 70.0, 70.0)
    f.cyl("fire_bowl", "blackmetal", lx, ly, 70.0, 92.0, 58.0)
    for k in range(3):
        a = k * 60.0 + rng.uniform(-8.0, 8.0)
        lx2, ly2 = rel(lx, ly, a, 22.0, 0.0)
        f.boxc("fire_log", "wooddark", lx2, ly2, 90.0, 56.0, 10.0, 8.0, yaw=a)
    f.cyl("fire_glow", "glowwarm", lx, ly, 93.0, 96.0, 44.0)
    for k in range(4):
        a = 45.0 + k * 90.0
        sx, sy = rel(lx, ly, a, 170.0, 0.0)
        f.cyl("fire_stool_stem", "steel", sx, sy, 30.0, 74.0, 3.0)
        f.cyl("fire_stool_seat", "rattan", sx, sy, 74.0, 82.0, 22.0)
    bump("fire tables")


# ------------------------------------------------------------------ the grill bar
def grill_bar(f, rng, name):
    """The grill bar pavilion at the east end: stone counter with a grill grate and fire strip,
    brass foot rail, glass back-bar with bottle shelves, canopy roof, stools, till, and the club's
    lit grill name on the counter front (facing the pool, -lx)."""
    cx = 2550.0
    # counter: black plinth, stone body, dark front panel proud of the body, pale top, brass trim
    f.box("bar_plinth", "black", cx, 0.0, 30.0, 38.0, 150.0, 640.0)
    f.box("bar_body", "stone", cx, 0.0, 38.0, 134.0, 160.0, 670.0)
    f.box("bar_front", "blackmetal", cx - 85.0, 0.0, 46.0, 124.0, 10.0, 640.0)
    f.box("bar_trim", "brass", cx - 91.5, 0.0, 126.0, 132.0, 3.0, 640.0)
    f.box("bar_top", "granite", cx - 5.0, 0.0, 134.0, 142.0, 210.0, 710.0)
    f.rod("bar_footrail", "brass", cx - 125.0, 0.0, 60.0, 560.0, 2.5, roll=90.0)
    for dy in (-220.0, 0.0, 220.0):
        f.box("bar_rail_bracket", "brass", cx - 107.0, dy, 57.0, 63.0, 36.0, 5.0)
    # the grill: recessed dark bed with steel grate bars and a fire strip under them
    f.box("grill_bed", "black", cx - 20.0, -140.0, 142.0, 148.0, 120.0, 220.0)
    for k in range(9):
        f.boxc("grill_grate", "steel", cx - 20.0, -232.0 + k * 23.0, 154.0, 120.0, 4.0, 3.0)
    f.box("grill_fire", "glowwarm", cx - 20.0, -140.0, 148.0, 151.0, 100.0, 200.0)
    f.box("grill_tools", "steel", cx + 40.0, 180.0, 142.0, 146.0, 40.0, 8.0)
    # back-bar: glass panel standing on the deck, uprights, two bottle shelves
    f.box("back_glass", "glass", cx + 220.0, 0.0, 30.0, 206.0, 4.0, 620.0)
    for sgn in (-1.0, 1.0):
        f.box("back_upright", "black", cx + 203.0, sgn * 310.0, 30.0, 220.0, 10.0, 10.0)
    for shelf_z in (98.0, 162.0):
        f.box("back_shelf", "steel", cx + 199.0, 0.0, shelf_z, shelf_z + 6.0, 34.0, 640.0)
        for i in range(10):
            by = -270.0 + i * 60.0 + rng.uniform(-6.0, 6.0)
            bh = rng.uniform(26.0, 34.0)
            f.cyl("back_bottle", "bottle", cx + 199.0, by, shelf_z + 6.0, shelf_z + 6.0 + bh, 3.4)
            f.cyl("back_bottle_neck", "bottle", cx + 199.0, by, shelf_z + 6.0 + bh, shelf_z + 14.0 + bh, 1.8)
    # canopy over the counter on black posts, layered roof like the cabanas
    for px in (cx - 115.0, cx + 155.0):
        for py in (-335.0, 335.0):
            f.box("bar_post", "black", px, py, 30.0, 292.0, 12.0, 12.0)
    f.box("bar_beam", "black", cx - 109.0, 0.0, 276.0, 292.0, 12.0, 682.0)
    f.box("bar_roof", "white", cx + 20.0, 0.0, 292.0, 306.0, 360.0, 740.0)
    f.box("bar_fascia", "black", cx - 162.0, 0.0, 284.0, 306.0, 8.0, 740.0)
    f.box("bar_fascia", "black", cx + 202.0, 0.0, 284.0, 306.0, 8.0, 740.0)
    for sgn in (-1.0, 1.0):
        f.box("bar_fascia", "black", cx + 18.0, sgn * 372.0, 284.0, 306.0, 352.0, 8.0)
    f.box("bar_roofcap", "white", cx + 20.0, 0.0, 306.0, 314.0, 240.0, 420.0)
    f.box("bar_roofcap", "blackmetal", cx + 20.0, 0.0, 314.0, 318.0, 252.0, 432.0)
    # pendant globes over the counter, hung from the canopy roof
    for dy in (-220.0, 0.0, 220.0):
        f.cyl("bar_pendant_rod", "black", cx - 100.0, dy, 226.0, 292.0, 1.6)
        f.ell("bar_pendant", "bulb", cx - 100.0, dy, 218.0, 9.0, 9.0, 11.0)
    # stools on the deck in front of the counter (pool side)
    for dy in (-240.0, -80.0, 80.0, 240.0):
        f.cyl("bar_stool_foot", "blackmetal", cx - 175.0, dy, 30.0, 38.0, 15.0)
        f.cyl("bar_stool_stem", "steel", cx - 175.0, dy, 38.0, 94.0, 3.0)
        f.cyl("bar_stool_seat", "blackmetal", cx - 175.0, dy, 94.0, 102.0, 21.0)
    # on the top: ice bucket, glasses, a till with a lit screen
    f.cyl("bar_bucket", "steel", cx - 30.0, 250.0, 142.0, 162.0, 11.0)
    f.cyl("bar_bucket_top", "blackmetal", cx - 30.0, 250.0, 162.0, 165.0, 9.5)
    for i, dy in enumerate((-14.0, 0.0, 14.0)):
        f.cyl("bar_glass", "bottle", cx + 10.0, 190.0 + dy, 142.0, 152.0 + i, 3.2)
    f.box("bar_till", "blackmetal", cx + 30.0, -260.0, 142.0, 164.0, 36.0, 30.0)
    f.box("bar_till_screen", "glowwarm", cx + 10.0, -260.0, 164.0, 190.0, 4.0, 34.0)
    # the lit grill name on the counter front, facing the pool
    f.text("bar_name", name, cx - 95.0, 0.0, 85.0, 90.0, (255, 214, 150), yaw=180.0)
    bump("grill bars")


# ------------------------------------------------------------------ one club
def build_club(b, clear, rng, spot, club_name, grill_name):
    """The whole club composition at spot's centre/yaw. Returns True (the site was claimed first,
    so every piece below is inside the claim). Frame oz is the highest traced ground; the deck top
    is local 30 and every part stands on it or above. The pool is a raised stone vessel, so its
    water always sits above the ground even on the low side of the site."""
    f = Frame(b, spot["cx"], spot["cy"], spot["mx"], yaw=spot["yaw"])
    # deck: stone-edged paver strips with an open centre under the pool vessel (never a slab hiding
    # water). Slab bottoms bury into the ground; the skirt closes the low-side edge.
    f.box("deck_side", "deck", 0.0, 1100.0, -40.0, 30.0, 4600.0, 800.0)
    f.box("deck_side", "deck", 0.0, -1100.0, -40.0, 30.0, 4600.0, 800.0)
    f.box("deck_end", "deck", -2550.0, 0.0, -40.0, 30.0, 500.0, 3000.0)
    f.box("deck_end", "deck", 2550.0, 0.0, -40.0, 30.0, 500.0, 3000.0)
    f.box("deck_skirt", "stone", 0.0, 1510.0, -130.0, 30.0, 5640.0, 20.0)
    f.box("deck_skirt", "stone", 0.0, -1510.0, -130.0, 30.0, 5640.0, 20.0)
    f.box("deck_skirt", "stone", -2810.0, 0.0, -130.0, 30.0, 20.0, 3000.0)
    f.box("deck_skirt", "stone", 2810.0, 0.0, -130.0, 30.0, 20.0, 3000.0)
    bump("deck strips", 8)
    # pool foundation ring under the vessel walls (same plan as the coping, butted to the deck)
    f.box("pool_found", "stone", 0.0, 670.0, -130.0, 30.0, 4600.0, 60.0)
    f.box("pool_found", "stone", 0.0, -670.0, -130.0, 30.0, 4600.0, 60.0)
    f.box("pool_found", "stone", -2250.0, 0.0, -130.0, 30.0, 100.0, 1200.0)
    f.box("pool_found", "stone", 2250.0, 0.0, -130.0, 30.0, 100.0, 1200.0)
    # pool vessel: floor, four walls, water slab inside, limestone coping ring on the walls
    f.box("pool_floor", "basin", 0.0, 0.0, 0.0, 20.0, 4480.0, 1280.0)
    f.box("pool_wall", "basin", 0.0, 620.0, 20.0, 170.0, 4480.0, WALL_T)
    f.box("pool_wall", "basin", 0.0, -620.0, 20.0, 170.0, 4480.0, WALL_T)
    f.box("pool_wall", "basin", -2220.0, 0.0, 20.0, 170.0, WALL_T, 1200.0)
    f.box("pool_wall", "basin", 2220.0, 0.0, 20.0, 170.0, WALL_T, 1200.0)
    f.box("pool_water", "water", 0.0, 0.0, 100.0, 120.0, 4400.0, 1200.0)
    f.box("pool_coping", "limestone", 0.0, 670.0, 170.0, 194.0, 4600.0, 60.0)
    f.box("pool_coping", "limestone", 0.0, -670.0, 170.0, 194.0, 4600.0, 60.0)
    f.box("pool_coping", "limestone", -2250.0, 0.0, 170.0, 194.0, 100.0, 1200.0)
    f.box("pool_coping", "limestone", 2250.0, 0.0, 170.0, 194.0, 100.0, 1200.0)
    # submerged entry steps at the west end, and a bench ledge along the south wall
    f.box("pool_step", "basin", -2170.0, 0.0, 120.0, 140.0, 60.0, 1000.0)
    f.box("pool_step", "basin", -2110.0, 0.0, 70.0, 90.0, 60.0, 1000.0)
    f.box("pool_step", "basin", -2050.0, 0.0, 20.0, 40.0, 60.0, 1000.0)
    f.box("pool_bench", "basin", 0.0, -530.0, 20.0, 70.0, 4000.0, 140.0)
    # underwater glow lenses on the floor, a touch above it (never coplanar)
    for lx in (-1650.0, -550.0, 550.0, 1650.0):
        for ly in (-300.0, 300.0):
            f.cyl("pool_lens", "glowcool", lx, ly, 22.0, 24.0, 12.0)
    bump("pool parts", 26)
    # cabanas and fire tables along both sides
    accent = ACCENTS[spot["idx"] % len(ACCENTS)]
    # cool lights over the water at each end of the pool
    f.light("pool_cool", -1100.0, 0.0, 370.0, 1500.0, 2200.0, (190, 220, 255))
    f.light("pool_cool", 1100.0, 0.0, 370.0, 1500.0, 2200.0, (190, 220, 255))
    for sgn in (1.0, -1.0):
        for i, cx in enumerate(CAB_LX):
            cabana(f, rng, cx, sgn, accent, i + (0 if sgn > 0 else 4))
        for fx in FIRE_LX:
            fire_table(f, rng, fx, sgn * CAB_CY)
        # festoon poles and spans along the row's outer edge
        for px in (-2200.0, -1100.0, 0.0, 1100.0, 2200.0):
            festoon_pole(f, px, sgn * 1460.0)
        for a, c in ((-2200.0, -1100.0), (-1100.0, 0.0), (0.0, 1100.0), (1100.0, 2200.0)):
            festoon(f, (a, sgn * 1460.0, 318.0), (c, sgn * 1460.0, 318.0))
        # warm light over each cabana row
        f.light("deck_warm", 0.0, sgn * 1150.0, 350.0, 1200.0, 1800.0)
    # the grill bar pavilion at the east end, and its warm light
    grill_bar(f, rng, grill_name)
    f.light("bar_warm", 2550.0, 0.0, 350.0, 1200.0, 1800.0)
    # west entry: two posts, a blade panel with the club name on both faces, lantern globes
    for sgn in (-1.0, 1.0):
        f.box("entry_post", "black", -2620.0, sgn * 120.0, 30.0, 330.0, 12.0, 12.0)
        f.ell("entry_globe", "bulb", -2620.0, sgn * 120.0, 342.0, 11.0, 11.0, 12.0)
    f.box("entry_panel", "white", -2620.0, 0.0, 150.0, 300.0, 16.0, 240.0)
    f.box("entry_trim", "blackmetal", -2620.0, 0.0, 138.0, 150.0, 20.0, 252.0)
    f.text("entry_name", club_name, -2630.0, 0.0, 225.0, 100.0, (255, 214, 150), yaw=180.0)
    f.text("entry_name", club_name, -2610.0, 0.0, 225.0, 100.0, (255, 214, 150), yaw=0.0)
    f.light("entry_warm", -2620.0, 0.0, 380.0, 900.0, 1500.0)
    # planting: palms at the deck corners, shrubs on the end decks
    for px, py in ((-2100.0, 1400.0), (2100.0, 1400.0), (-2100.0, -1400.0), (2100.0, -1400.0),
                   (2720.0, 1200.0), (2720.0, -1200.0)):
        palm_planter(f, rng, px, py)
    for px, py in ((-2500.0, 1300.0), (-2500.0, -1300.0), (2500.0, 1300.0), (2500.0, -1300.0)):
        shrub_planter(f, rng, px, py)
    # bollards: end-deck corners and the pool ends
    for px, py in ((-2700.0, 1400.0), (-2700.0, -1400.0), (2700.0, 1400.0), (2700.0, -1400.0),
                   (-2350.0, 800.0), (-2350.0, -800.0), (2350.0, 800.0), (2350.0, -800.0)):
        bollard(f, px, py)
    bump("clubs")
    log(f"club '{club_name}' on {spot['block']}: deck, long pool, 8 cabanas, 6 fire tables, "
        f"grill bar '{grill_name}', entry sign, planting, festoons")
    return True


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run intact
    load_meshes()
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    blocks = DP.theme_blocks("estates")
    centre = DP.DISTRICTS["estates"]["centre"]
    blocks = sorted(blocks, key=lambda bl: math.hypot(block_inner(bl)[0] - centre[0],
                                                      block_inner(bl)[1] - centre[1]))
    log(f"estates blocks, mansions' club block first: {', '.join(blocks)}")
    clear = CC.Clearance(own_prefix=P, log=log)
    _world[0] = clear.world
    ignore = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    cache = scan_blocks(blocks, ignore)

    batch = Batch()
    built = []
    used_blocks = set()
    for want_i in range(WANT):
        spot, tally = find_best_spot(clear, cache, [b for b in blocks if b not in used_blocks],
                                     "estates", f"{P}club-{want_i}")
        if spot is None:
            if want_i == 0:
                log("no club site passed; tallies: " + ", ".join(f"{k} {v}" for k, v in sorted(tally.items())))
            else:
                log(f"no second club site passed after {len(built)} built; tallies: "
                    + ", ".join(f"{k} {v}" for k, v in sorted(tally.items())))
            SKIPPED.append(f"club {want_i} (no passing site)")
            break
        spot["idx"] = want_i
        x0, x1, y0, y1 = spot["aabb"]
        if not clear.is_clear(x0, x1, y0, y1, spot["mn"] - CHECK_D, spot["mx"] + CHECK_H,
                              margin=120.0, what=f"club {want_i} on {spot['block']}"):
            SKIPPED.append(f"club {want_i} on {spot['block']} (re-check failed)")
            continue
        clear.claim(x0, x1, y0, y1, spot["mn"] - CHECK_D, spot["mx"] + CHECK_H)
        local = Batch()
        rng = random.Random(OP.seed(f"{P}club-{spot['block']}"))
        try:
            build_club(local, clear, rng, spot, CLUB_NAMES[want_i % len(CLUB_NAMES)],
                       GRILL_NAMES[want_i % len(GRILL_NAMES)])
        except Exception as e:  # noqa: BLE001
            log(f"FAILED on {spot['block']}, nothing from it kept: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"club {want_i} on {spot['block']} (error)")
            continue
        batch.merge(local)
        built.append(spot)
        used_blocks.add(spot["block"])
        log(f"club {want_i} site: {spot['block']} centre ({spot['cx']:.0f}, {spot['cy']:.0f}) "
            f"yaw {spot['yaw']:.0f}, ground {spot['mn']:.0f}..{spot['mx']:.0f}")
    batch.flush()
    log("built: " + (", ".join(f"{s['block']} '{CLUB_NAMES[i % len(CLUB_NAMES)]}'" for i, s in enumerate(built)) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")


try:
    run()
except Exception:
    log(traceback.format_exc()[-4000:])
    raise
finally:
    try:
        with open(os.path.splitext(__file__)[0] + ".txt", "w") as fh:
            fh.write("\n".join(LOG) + "\n")
    except Exception:  # noqa: BLE001
        pass
