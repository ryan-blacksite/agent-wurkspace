"""par_athens_terrace_tavernas: Athens terrace tavernas (job 1016).

SWARM.md job table, row 1016, word for word:
"| 1016 | `par_athens_terrace_tavernas` | Athens terrace tavernas: stepped white terraces with blue-trim tavernas, olive trees and rooftop views | `patt1x_` | `City/Paradise/AthensTavernas` |  | open |"

SWARM.md, "### Passes on 825-917 and paradise layer 11 (918-958, Dec 14)" (the section that governs
this kind of job), word for word: "918-940 are photoreal passes on done scripts by a different AI family
from the author; each pass also brings the script up to the merge gate rules at the top of this file
(assets only under `/Game/Jobs/<job>/`, no tower/office paths, own prefix only), or the gate sends it back.
941-958 are add-only hangouts for every family: own prefix and folder, `city_clear.Clearance` before every
piece, stand on `clear.ground(x, y)`, skip and log where that finds nothing, invented names, no people, no
real brands, no browns on furniture, never Ryan's tower, clear of every earlier job's pieces and every boat
lane. The rideable ones (par_lagoon_zipline, par_lazy_river_loop) must be usable by the user. Every merge
gate and RULES.md rule holds. No final pass."

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of places to hang
out like clubs, bars, pubs, lounges rooftop views (like Athens!)... just add that stuff in everywhere."

What it builds (label prefix patt1x_, folder City/Paradise/AthensTavernas; engine shapes and existing
project materials and kit meshes only, no new assets): up to 3 stepped hillside taverna terraces, each three
whitewashed tiers descending toward the view, held by foundation walls, with paver decks, white riser walls
capped in Aegean blue, a central stair aisle with stone cheeks and steel handrails, white side parapets with
blue caps, a glass front rail and a back parapet with a gated gap and lit piers:
- top (back) tier: the taverna itself - a whitewashed cube with thick walls built as pieces round its
  openings, a three-column front with a blue fascia carrying the lit invented name, warm glass bays, a blue
  door with a navy frame and a steel handle, an open interior with a serving counter, back shelves of
  bottles, pendants and stools, a flat roof with a rooftop dining terrace (paver deck, pergola, two round
  tables, glass rail at the view edge, white parapet with blue caps, shrub planter) and a little blue-domed
  whitewashed shrine on the roof corner.
- middle tier: two long communal tables under vine pergolas with blue-cushioned benches, place settings,
  carafes, glasses and candles, plus two round parasol tables at the back corners and shrub planters.
- front tier: two round parasol tables, an old brass telescope at the rail, a view bench, olive trees in
  stone pots, shrub planters, cypresses and festoon lights over the deck.
Athens palette: whitewash, limestone, stone, granite, dark stone, concrete, glass, warm glass, brushed and
dark metal, steel, brass, cream, navy and Aegean blue. No browns on furniture. Point lights cast no shadows.

Where (found at run time, nothing guessed in advance):
- Ship-channel slopes: both sides of the north-east sea channel city_ocean.py cut (heading HC 40 deg, cut
  half width 12 deg plus 10 deg falloff), at angular offsets 83 and 89 deg off the centreline - outside
  every earlier band on the channel (the highest is par_glass_igloos at 74/81) - at radii 48000..64000 cm.
- Bay far-coast hills: radial spokes every 18 deg from -13.5 to 166.5 deg, at radii 62000..98000 cm
  (inner rings first), excluding headings within 30 deg of the channel heading (the shipping lane).
- Every candidate must pass, in order: River Walk keep-out at centre and all four footprint corners
  (rw_keepout.py, a safety belt), outside the port search box (district_plan.PORT_SEARCH grown by 3 km,
  the par_cliff_bars precedent), dry traced ground at every footprint sample, tier decks descending
  toward the view by a walkable 30..340 cm a tier, the front deck at least 250 cm over the water, ground
  variation across any one tier at most 600 cm, and a real view out: ground 18 m past the front rail at
  least 200 cm below the front deck (or water) at at least two of three sample lines. The footprint is
  then checked with city_clear.Clearance.is_clear and claimed; anything failing a test, or blocked by an
  earlier job's pieces, is skipped and logged.
- Parts of the reach lie inside city_clear's bay-water plan rectangle, so the Clearance is made with
  allow_water=True (the par_cliff_bars / par_olive_terraces / par_cliff_wine_terraces precedent: the shore
  hills are dry land inside that rectangle). The dry-ground and view sampling above is the real water
  guard: any water or no ground under a terrace skips the site.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with patt1x_, and nothing else.
  It never moves, hides, re-materials or deletes anything it did not make. Its "Removes" is nothing; it
  hides nothing. Materials and kit meshes are all loaded and checked before anything is destroyed.
- Every footprint is checked with city_clear.Clearance.is_clear before anything is placed for that site
  and claimed afterwards. Repeated parts are instanced (one ISM actor per part, mesh and material).
- Units are centimetres, z is up. Deck heights come from traced ground only (`clear.ground`), never a
  guessed height. No people, no real brands, invented names only, no browns on furniture.

Run in the live editor (PC session only):
    py "Scripts/par_athens_terrace_tavernas.py"
Log: par_athens_terrace_tavernas.txt next to this script.
Model: SubQ Savant 1.4 Free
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

P = "patt1x_"
FOLDER = "City/Paradise/AthensTavernas"

WATER_Z = -3750.0
HC = 40.0                    # ship-channel heading, degrees (city_ocean.py)
CHANNEL_OFFS = (83.0, 89.0)  # deg off the channel centreline, each side (outside par_glass_igloos at 74/81)
CHANNEL_RADII = (48000.0, 56000.0, 64000.0)
BAY_HEADINGS = tuple(-13.5 + 18.0 * k for k in range(11))   # -13.5 .. 166.5 deg
BAY_RADII = (62000.0, 68000.0, 82000.0, 90000.0, 98000.0)    # inner rings first
CHANNEL_EXCL = 30.0          # deg around HC excluded on the bay spokes (shipping lane + margin)
MAXB = 3
MAX_CHANNEL_FIRST = 1
MIN_SPACING = 36000.0        # cm between built terrace centres (footprint is 28 x 28 m)
PORT_BOX = (9000.0, 25000.0, 11000.0, 33000.0)   # district_plan.PORT_SEARCH grown by 3 km

LX0, LX1 = -1400.0, 1400.0   # footprint along the view direction (+lx faces the view)
LYH = 1400.0                 # footprint half-width along the shore (ly)
CLEAR_PAD = 150.0            # clearance box padding beyond the built footprint
SAMPLE_LX = (-1400.0, -800.0, -200.0, 200.0, 600.0, 1000.0, 1400.0)   # every TIER_BANDS lx is sampled
SAMPLE_LY = (-1400.0, -700.0, 0.0, 700.0, 1400.0)
TIER_BANDS = ((-1400.0, -800.0, -200.0), (-200.0, 200.0, 600.0), (600.0, 1000.0, 1400.0))  # back, mid, front
TIER_EDGES = ((-1400.0, -200.0), (-200.0, 600.0), (600.0, 1400.0))
FOUND_BELOW = 120.0          # foundation walls start this far under the lowest sampled ground of their wall
AISLE = 190.0                # half-width of the clear central stair aisle (ly)

NAMES = ["ELIA TAVERNA", "THALASSA TAVERNA", "ANEMI TAVERNA", "KALYPSO TAVERNA", "PETRA TAVERNA",
         "NISI TAVERNA"]

# Existing materials only. Every path below was checked under unreal/Content on this branch. A key with
# no loadable path stops the run before anything is destroyed (RULES checklist item 8).
MATS = {
    "white": ["/Game/City/RealBuildings/M_RBT_Render"],
    "limestone": ["/Game/City/RealBuildings/M_RBT_Limestone"],
    "stone": ["/Game/City/Plazas/M_PLZ_Stone"],
    "stonelight": ["/Game/City/Storefronts/M_SF_StoneLight"],
    "granite": ["/Game/City/RealBuildings/M_RB_PathGranite"],
    "darkstone": ["/Game/City/RealBuildings/M_RB_DarkStone"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete"],
    "glass": ["/Game/City/Storefronts/M_SF_Glass"],
    "warm": ["/Game/City/Shops/M_SHOP_WarmGlass"],
    "roofglass": ["/Game/City/Rooftops/M_Roof_Glass"],
    "blackmetal": ["/Game/City/Storefronts/M_SF_BlackMetal"],
    "darkmetal": ["/Game/City/Plazas/M_PLZ_DarkMetal"],
    "steel": ["/Game/City/StreetLife/M_Lifex_BrushedSteel"],
    "brass": ["/Game/City/Storefronts/M_SF_BrassGold"],
    "cream": ["/Game/City/StreetLife/M_Lifex_UmbCream"],
    "navy": ["/Game/City/StreetLife/M_Lifex_UmbNavy"],
    "blue": ["/Game/City/Storefronts/M_SF_PlasterNavy"],
    "leaf": ["/Game/City/StreetLife/M_Lifex_Leaf"],
    "leafb": ["/Game/City/StreetLife/M_Lifex_LeafA"],
    "bark": ["/Game/City/StreetLife/M_Lifex_Bark"],
    "soil": ["/Game/City/StreetLife/M_Lifex_Soil"],
    "planter": ["/Game/City/StreetLife/M_Lifex_PlanterStone"],
    "bulb": ["/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "glow": ["/Game/City/StreetLife/M_Lifex_LampGlow"],
    "bottle": ["/Game/City/Storefronts/M_SF_Bottle"],
}

TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

# Existing kit meshes for the olives, optional. A missing one is logged and the engine shape it replaces is
# used, so the terraces still build.
REAL = {
    "round_planter": "/Game/City/StreetLife/SM_Lifex_RoundPlanter",   # foot z 0, rim top z 50, r 61
    "trunk": "/Game/City/StreetLife/SM_Lifex_Trunk",                  # z -50..50, r 50 at the foot
    "leaf_a": "/Game/City/StreetLife/SM_Lifex_LeafA",                 # crossed leaf-card cluster
    "leaf_b": "/Game/City/StreetLife/SM_Lifex_LeafB",
}
MESH_PATHS = {}     # key -> asset path, for the REAL keys that are present
MESH_BOUNDS = {}    # leaf key -> ((sx, sy, sz), (cx, cy, cz)) at scale 1

M = {}
LOG = []
COUNT = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials and meshes only; a key with nothing loadable stops the run before any destroy."""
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
    for key, path in REAL.items():
        if eal.does_asset_exist(path) and unreal.load_asset(path) is not None:
            MESH_PATHS[key] = path
        else:
            log(f"kit mesh {key} ({path}) is missing: the engine-shape fallback is used")
    for key in ("leaf_a", "leaf_b"):     # leaf clusters are sized from their own bounds, not guessed
        path = MESH_PATHS.get(key)
        sm = unreal.load_asset(path) if path is not None else None
        if sm is None:
            continue
        try:
            bb = sm.get_bounding_box()
            MESH_BOUNDS[key] = ((bb.max.x - bb.min.x, bb.max.y - bb.min.y, bb.max.z - bb.min.z),
                                ((bb.max.x + bb.min.x) / 2.0, (bb.max.y + bb.min.y) / 2.0,
                                 (bb.max.z + bb.min.z) / 2.0))
        except Exception as e:  # noqa: BLE001
            MESH_BOUNDS.pop(key, None)
            log(f"mesh {key}: bounds not read ({e}); the ellipsoid foliage fallback is used")
    log(f"materials: {len(M)} existing assets loaded, none created; text material present; "
        f"{len(MESH_PATHS)} of {len(REAL)} kit meshes loaded")


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        log(f"mesh {mesh} did not load: {label} skipped")
        return None
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a patt1x_ actor to clean up next run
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
    for _m in comp.get_materials():                                   # Map Check: ISM use flagged, or it warns
        if _m is not None:
            base = _m.get_base_material()
            if base is not None and base.get_path_name() not in _flagged:
                _flagged.add(base.get_path_name())
                try:
                    mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                except Exception as e:  # noqa: BLE001
                    log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("bulb", "warm", "glow")


class Batch:
    """Queues instances by (part label, mesh, material key). flush() makes one ISM actor per queue."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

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

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def cone(self, label, mk, x, y, z0, z1, r):
        """An engine cone: base radius r at z0 rising to its point at z1 (a parasol canopy)."""
        if min(r, z1 - z0) < 0.5:
            return
        self._put(label, CONE, mk, xform(x, y, (z0 + z1) / 2.0, 0.0, 0.0, 0.0,
                                         r / 50.0, r / 50.0, (z1 - z0) / 100.0))

    def mesh(self, label, mesh, mk, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        """An instance of an existing project mesh at (x, y, z), turned yaw."""
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        if min(sx, sy, sz) < 0.01:
            return
        self._put(label, mesh, mk, xform(x, y, z, yaw, pitch, roll, sx, sy, sz))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in (mk or "") for w in NO_SHADOW)
            ism_actor(f"{label}_{(mk or 'own')}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      M[mk] if mk is not None else None, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces."""
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_label(P + label)   # first: a failure below still leaves a patt1x_ actor to clean up next run
    a.set_folder_path(FOLDER + "/Signs")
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
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    a.set_actor_label(P + label)   # first: a failure below still leaves a patt1x_ actor to clean up next run
    a.set_folder_path(FOLDER + "/Lights")
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    c.set_editor_property("cast_shadows", False)
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward toward the view, ly left) on an object at (ox, oy) turned yaw, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward (toward the view), ly left, z absolute. Parts take z0..z1."""

    def __init__(self, b, ox, oy, yaw=0.0):
        self.b, self.ox, self.oy, self.yaw = b, ox, oy, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred at (lx, ly, zc); pitch 90 lays it along local x, roll 90 along local y."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, zc, length, r, self.yaw + yaw, pitch, roll)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, zc, rx, ry, rz, self.yaw + yaw)

    def cone(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, z0, z1, r)

    def mesh(self, label, key, lx, ly, zc, yaw=0.0, sx=1.0, sy=None, sz=None, mk=None):
        """An instance of the real kit mesh `key`; False when the mesh is not in the project."""
        path = MESH_PATHS.get(key)
        if path is None:
            return False
        x, y = self.world(lx, ly)
        self.b.mesh(label, path, mk, x, y, zc, self.yaw + yaw, 0.0, 0.0, sx, sy, sz)
        return True

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.yaw + yaw)


# ------------------------------------------------------------------ foliage and planters
def leaf_mass(f, label, mk, lx, ly, z, rx, ry, rz, yaw=0.0, key="leaf_a"):
    """A mass of foliage: the real leaf-card cluster scaled to the ellipsoid it replaces, over a smaller
    matte core, when its bounds read; otherwise the ellipsoid itself. Same centre and size either way."""
    mb = MESH_BOUNDS.get(key)
    if mb:
        size, centre = mb
        if min(size) > 1.0:
            sx, sy, sz = 2.0 * rx / size[0], 2.0 * ry / size[1], 2.0 * rz / size[2]
            r = math.radians(yaw)
            ox, oy = centre[0] * sx, centre[1] * sy
            f.mesh(label, key, lx - (math.cos(r) * ox - math.sin(r) * oy),
                   ly - (math.sin(r) * ox + math.cos(r) * oy), z - centre[2] * sz,
                   yaw, sx, sy=sy, sz=sz, mk=mk)
            f.ell(label + "_core", mk, lx, ly, z, rx * 0.52, ry * 0.52, rz * 0.52, yaw)
            return
    f.ell(label, mk, lx, ly, z, rx, ry, rz, yaw)


def olive_tree(f, tag, lx, ly, z0, seed, planter_r=95.0, h=420.0):
    """A potted olive: lathe-turned stone planter when the kit mesh loads, a gnarled trunk with two
    leaning limbs, and a loose silvery crown of real leaf cards (ellipsoids where a mesh is missing)."""
    rng = random.Random(seed)
    if "round_planter" in MESH_PATHS:        # foot z 0, rim top z 50, r 61 at scale 1
        s = planter_r / 61.0
        rim = 50.0 * s
        f.mesh(f"{tag}_pot", "round_planter", lx, ly, z0, rng.uniform(0.0, 360.0), s, mk="planter")
        f.cyl(f"{tag}_soil", "soil", lx, ly, z0 + rim - 8.0, z0 + rim - 2.0, planter_r - 10.0)
        gz = z0 + rim - 2.0
    else:
        f.cyl(f"{tag}_pot", "planter", lx, ly, z0, z0 + 55.0, planter_r)
        f.cyl(f"{tag}_soil", "soil", lx, ly, z0 + 50.0, z0 + 58.0, planter_r - 8.0)
        gz = z0 + 58.0
    trunk_h = h * 0.38
    if not f.mesh(f"{tag}_trunk", "trunk", lx, ly, gz + trunk_h / 2.0, rng.uniform(0.0, 360.0),
                  15.0 / 50.0, sy=15.0 / 50.0, sz=trunk_h / 100.0, mk="bark"):
        f.cyl(f"{tag}_trunk", "bark", lx, ly, gz - 10.0, gz + trunk_h, 15.0)
    f.rod(f"{tag}_limb_a", "bark", lx + 20.0, ly, gz + trunk_h + 28.0, 120.0, 8.0, pitch=38.0)
    f.rod(f"{tag}_limb_b", "bark", lx, ly - 20.0, gz + trunk_h + 28.0, 120.0, 8.0, roll=-38.0)
    for i in range(6):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(10.0, 60.0)
        dx, dy = rel(0.0, 0.0, a, rr, 0.0)
        sc = rng.uniform(45.0, 80.0)
        mk = "leaf" if i % 2 == 0 else "leafb"
        leaf_mass(f, f"{tag}_crown", mk, lx + dx, ly + dy, gz + h * rng.uniform(0.55, 0.82),
                  sc, sc * 0.9, sc * 0.55, yaw=a, key="leaf_a" if i % 2 == 0 else "leaf_b")
    bump("olives")


def cypress(f, tag, lx, ly, z0, h=900.0):
    """A slim dark cypress: short trunk and a tapering column of overlapping leaf clusters."""
    f.cyl(f"{tag}_trunk", "bark", lx, ly, z0, z0 + h * 0.16, 8.0)
    for i in range(8):
        t = i / 7.0
        zc = z0 + h * 0.14 + t * (h * 0.82)
        r = (1.0 - 0.72 * t) * h * 0.085
        f.ell(f"{tag}_leaf", "leaf" if i % 2 == 0 else "leafb", lx, ly, zc, r, r, h * 0.12)
    bump("cypresses")


def planter_shrub(f, tag, lx, ly, ztop, big=False):
    """A stone planter with soil and an irregular multi-cluster shrub (no single smooth ball)."""
    r = 85.0 if big else 58.0
    f.cyl(f"{tag}_pot", "planter", lx, ly, ztop, ztop + 55.0, r)
    f.cyl(f"{tag}_soil", "soil", lx, ly, ztop + 50.0, ztop + 56.0, r - 8.0)
    leaf_mass(f, f"{tag}_bush_a", "leaf", lx, ly, ztop + 102.0, r * 0.72, r * 0.72, 46.0, key="leaf_a")
    leaf_mass(f, f"{tag}_bush_b", "leafb", lx + r * 0.42, ly - r * 0.3, ztop + 84.0, r * 0.46, r * 0.46, 32.0,
              key="leaf_b")
    leaf_mass(f, f"{tag}_bush_c", "leaf", lx - r * 0.38, ly + r * 0.34, ztop + 88.0, r * 0.42, r * 0.42, 30.0,
              key="leaf_a")
    leaf_mass(f, f"{tag}_bush_d", "leafb", lx + r * 0.1, ly + r * 0.44, ztop + 112.0, r * 0.34, r * 0.34, 26.0,
              key="leaf_b")


# ------------------------------------------------------------------ site search
def ang_diff(a, b):
    """Smallest absolute difference between headings a and b, degrees."""
    return abs((a - b + 180.0) % 360.0 - 180.0)


def channel_candidates():
    """(x, y, yaw, label) on both channel slopes. yaw faces the channel centreline at the same radius."""
    out = []
    ax, ay = math.cos(math.radians(HC)), math.sin(math.radians(HC))
    for r in CHANNEL_RADII:
        for side in (-1.0, 1.0):
            for doff in CHANNEL_OFFS:
                a = math.radians(HC + side * doff)
                x, y = r * math.cos(a), r * math.sin(a)
                yaw = math.degrees(math.atan2(ay * r - y, ax * r - x))
                out.append((x, y, yaw, f"channel r{r:.0f} off{side * doff:+.0f}"))
    return out


def bay_candidates():
    """(x, y, yaw, label) on the far-coast hill ring. yaw faces the tower/bay (the origin)."""
    out = []
    for r in BAY_RADII:
        for h in BAY_HEADINGS:
            if ang_diff(h, HC) < CHANNEL_EXCL:
                continue    # the shipping lane
            a = math.radians(h)
            x, y = r * math.cos(a), r * math.sin(a)
            yaw = math.degrees(math.atan2(-y, -x))
            out.append((x, y, yaw, f"bay head{h:+.1f} r{r:.0f}"))
    return out


def dry(z):
    """True when a traced ground height is real dry land well over the water."""
    return z is not None and z > WATER_Z + 60.0


def evaluate(clear, cand):
    """Full site test for one candidate. Returns a plan dict, or None (the skip reason is logged)."""
    x, y, yaw, label = cand
    corners = [rel(x, y, yaw, lx, ly) for lx in (LX0, LX1) for ly in (-LYH, LYH)]
    for (cx, cy) in [(x, y)] + corners:
        if RWK.rw_keepout(cx, cy):
            log(f"skip {label} at ({x:.0f}, {y:.0f}): inside the River Walk keep-out")
            return None
        if PORT_BOX[0] <= cx <= PORT_BOX[1] and PORT_BOX[2] <= cy <= PORT_BOX[3]:
            log(f"skip {label} at ({x:.0f}, {y:.0f}): inside the port search box")
            return None
    zc = clear.ground(x, y)
    if not dry(zc) or zc <= WATER_Z + 250.0:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): centre ground {zc} is water or no ground")
        return None
    samples = {}
    misses = 0
    for lx in SAMPLE_LX:
        for ly in SAMPLE_LY:
            sx, sy = rel(x, y, yaw, lx, ly)
            z = clear.ground(sx, sy)
            samples[(lx, ly)] = z
            if not dry(z):
                misses += 1
    if misses:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): {misses}/{len(SAMPLE_LX) * len(SAMPLE_LY)} samples water or no ground")
        return None
    decks, band_min, band_max = [], [], []
    for band in TIER_BANDS:
        zs = [samples[(lx, ly)] for lx in band for ly in SAMPLE_LY]
        band_min.append(min(zs))
        band_max.append(max(zs))
        decks.append(max(zs) + 12.0)
    za, zm, zf = decks
    for nm, d in (("back-to-mid", za - zm), ("mid-to-front", zm - zf)):
        if not 30.0 <= d <= 340.0:
            log(f"skip {label} at ({x:.0f}, {y:.0f}): {nm} drop {d:.0f} cm is not a walkable terrace step "
                f"(ground does not fall toward the view here)")
            return None
    if zf - WATER_Z < 250.0:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): front deck only {zf - WATER_Z:.0f} cm over the water")
        return None
    spread = max(band_max[i] - band_min[i] for i in range(3))
    if spread > 600.0:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): ground varies {spread:.0f} cm across a tier, too uneven to terrace")
        return None
    views = 0
    for ly in (-1000.0, 0.0, 1000.0):
        sx, sy = rel(x, y, yaw, LX1 + 1800.0, ly)
        z = clear.ground(sx, sy)
        if z is None or z <= WATER_Z + 120.0 or z <= zf - 200.0:
            views += 1
    if views < 2:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): no fall-away view past the front rail ({views}/3 lines fall away)")
        return None
    # The foundations stand just outside the sampled footprint, so trace that ring too: the lowest ground
    # under them sets zlo, and no foundation wall floats on a slope.
    outer = []
    for lx in SAMPLE_LX:
        for ly in (-(LYH + 100.0), LYH + 100.0):
            outer.append(clear.ground(*rel(x, y, yaw, lx, ly)))
    for ly in SAMPLE_LY:
        for lx in (-(LX1 + 100.0), LX1 + 100.0):
            outer.append(clear.ground(*rel(x, y, yaw, lx, ly)))
    outer = [z for z in outer if z is not None]
    lowest = min(min(band_min), min(outer) if outer else min(band_min))
    return {"x": x, "y": y, "yaw": yaw, "label": label, "za": za, "zm": zm, "zf": zf,
            "zlo": lowest - FOUND_BELOW, "band_min": band_min, "zc": zc, "views": views}


# ------------------------------------------------------------------ shared small builders
def glass_rail_along_x(f, tag, lx0, lx1, ly, ztop, inward, step=200.0):
    """A frameless glass balustrade along local x at (ly): a steel shoe on the deck, the glass pane
    butted just behind it toward the deck interior, and slim posts standing on the shoe behind the pane."""
    n = max(1, int(round((lx1 - lx0) / step)))
    for i in range(n + 1):
        lx = lx0 + (lx1 - lx0) * i / n
        f.box(f"{tag}_post", "steel", lx, ly, ztop + 12.0, ztop + 108.0, 8.0, 8.0)
    f.box(f"{tag}_shoe", "steel", (lx0 + lx1) / 2.0, ly, ztop, ztop + 12.0, abs(lx1 - lx0), 10.0)
    f.box(f"{tag}_glass", "roofglass", (lx0 + lx1) / 2.0, ly + inward * 6.0, ztop + 12.0, ztop + 105.0,
          abs(lx1 - lx0), 4.0)


def glass_rail_along_y(f, tag, lx, ly0, ly1, ztop, step=200.0):
    """A frameless glass balustrade along local y at (lx), deck interior toward -lx: steel shoe,
    glass pane butted behind it, posts standing on the shoe behind the pane."""
    n = max(1, int(round((ly1 - ly0) / step)))
    for i in range(n + 1):
        ly = ly0 + (ly1 - ly0) * i / n
        f.box(f"{tag}_post", "steel", lx, ly, ztop + 12.0, ztop + 108.0, 8.0, 8.0)
    f.box(f"{tag}_shoe", "steel", lx, (ly0 + ly1) / 2.0, ztop, ztop + 12.0, 10.0, abs(ly1 - ly0))
    f.box(f"{tag}_glass", "roofglass", lx - 6.0, (ly0 + ly1) / 2.0, ztop + 12.0, ztop + 105.0, 4.0,
          abs(ly1 - ly0))


def stairs(f, tag, boundary, z_hi, z_lo, aisle=AISLE):
    """Stone steps in the central aisle from the upper tier deck (at boundary) down into the lower tier."""
    drop = z_hi - z_lo
    n = max(2, int(math.ceil(drop / 18.0)) - 1)
    riser = drop / (n + 1.0)
    run = 34.0
    for i in range(n):
        top = z_hi - (i + 1) * riser
        lx = boundary + (i + 0.5) * run
        f.box(f"{tag}_tread", "stonelight", lx, 0.0, z_lo, top, run, 2.0 * aisle - 48.0)
        for s in (1.0, -1.0):
            f.box(f"{tag}_cheek", "stone", lx, s * (aisle - 18.0), z_lo, top + 42.0, run, 12.0)
            f.box(f"{tag}_cheekcap", "limestone", lx, s * (aisle - 18.0), top + 42.0, top + 50.0, run, 12.0)
    dx, dz = n * run - 20.0, z_lo - z_hi
    ln = math.hypot(dx, dz)
    pitch = math.degrees(math.atan2(dx, dz))
    for s in (1.0, -1.0):
        f.rod(f"{tag}_hrrail", "steel", boundary + 20.0 + dx / 2.0, s * (aisle - 10.0),
              (z_hi + z_lo) / 2.0 + 70.0, ln, 2.0, pitch=pitch)
        # posts stand outside the cheek caps (cap top = tread top + 50), never through them
        f.cyl(f"{tag}_hrpost", "steel", boundary + 20.0, s * (aisle - 10.0), z_hi - riser + 50.0, z_hi + 70.0, 2.0)
        f.cyl(f"{tag}_hrpost", "steel", boundary + n * run, s * (aisle - 10.0), z_lo + riser + 50.0, z_lo + 70.0, 2.0)


def pergola(f, tag, cx, cy, w, d, ztop, rng=None, vine=False):
    """Four dark posts, perimeter beams and open slats over a w x d area at (cx, cy); a warm bulb strip
    under the front (+lx) beam. With vine, irregular leaf clusters drape the slat tops and front edge."""
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box(f"{tag}_post", "blackmetal", cx + sx * w / 2.0, cy + sy * d / 2.0,
                  ztop, ztop + 280.0, 14.0, 14.0)
    f.box(f"{tag}_beam_f", "blackmetal", cx + w / 2.0, cy, ztop + 280.0, ztop + 296.0, 12.0, d + 20.0)
    f.box(f"{tag}_beam_b", "blackmetal", cx - w / 2.0, cy, ztop + 280.0, ztop + 296.0, 12.0, d + 20.0)
    # Side beams stop at the front/back beams' inner faces, so no beam tops overlap at the corners.
    f.box(f"{tag}_beam_l", "blackmetal", cx, cy + d / 2.0, ztop + 280.0, ztop + 296.0, w - 12.0, 12.0)
    f.box(f"{tag}_beam_r", "blackmetal", cx, cy - d / 2.0, ztop + 280.0, ztop + 296.0, w - 12.0, 12.0)
    x = cx - w / 2.0
    while x <= cx + w / 2.0:
        f.box(f"{tag}_slat", "darkmetal", x + 4.5, cy, ztop + 296.0, ztop + 304.0, 9.0, d + 20.0)
        x += 42.0
    f.box(f"{tag}_strip", "bulb", cx + w / 2.0, cy, ztop + 273.0, ztop + 280.0, 6.0, d - 40.0)
    if vine and rng is not None:
        for _ in range(16):
            lx = cx + rng.uniform(-w / 2.0 + 30.0, w / 2.0 - 30.0)
            ly = cy + rng.uniform(-d / 2.0 + 30.0, d / 2.0 - 30.0)
            mk = ("leaf", "leafb")[rng.randrange(2)]
            rx, ry, rz = rng.uniform(34.0, 58.0), rng.uniform(34.0, 58.0), rng.uniform(22.0, 36.0)
            f.ell(f"{tag}_vineleaf", mk, lx, ly, ztop + 304.0 + rz * 0.55, rx, ry, rz)
        for k in range(7):
            ly = cy - d / 2.0 + (k + 0.5) * d / 7.0
            rz = rng.uniform(24.0, 36.0)
            mk = ("leaf", "leafb")[rng.randrange(2)]
            f.ell(f"{tag}_vinehang", mk, cx + w / 2.0 + 4.0, ly, ztop + 280.0 - rz * 0.4,
                  rng.uniform(26.0, 42.0), rng.uniform(30.0, 46.0), rz)
        bump("pergola vines")


def tabletop_items(f, tag, lx, ly, ztop):
    """Plates, wine glasses, a candle and an olive bowl on a round table top."""
    for (px, py) in ((38.0, 0.0), (-38.0, 0.0), (0.0, 38.0), (0.0, -38.0)):
        f.cyl(f"{tag}_plate", "white", lx + px, ly + py, ztop, ztop + 2.5, 11.0)
        gx, gy = lx + px * 1.45, ly + py * 1.45
        f.cyl(f"{tag}_gstem", "glass", gx, gy, ztop, ztop + 8.0, 1.0)
        f.cyl(f"{tag}_gcup", "glass", gx, gy, ztop + 8.0, ztop + 16.0, 3.0)
    f.cyl(f"{tag}_bowl", "darkstone", lx, ly, ztop, ztop + 7.0, 13.0)
    f.ell(f"{tag}_bowlleaf", "leafb", lx, ly, ztop + 15.0, 15.0, 15.0, 8.0)
    f.cyl(f"{tag}_candle", "bulb", lx - 20.0, ly + 20.0, ztop, ztop + 10.0, 3.5)


def chair(f, tag, lx, ly, ztop, yaw):
    """A taverna chair facing back toward the table: navy frame, cream seat, blue back cushion."""
    g = f.sub(lx, ly, yaw)
    for sx in (88.0, 122.0):
        for sy in (-17.0, 17.0):
            g.cyl(f"{tag}_cleg", "blackmetal", sx, sy, ztop, ztop + 42.0, 2.0)
    g.box(f"{tag}_seat", "cream", 105.0, 0.0, ztop + 42.0, ztop + 47.0, 44.0, 44.0)
    g.box(f"{tag}_seatpad", "navy", 105.0, 0.0, ztop + 47.0, ztop + 50.0, 38.0, 38.0)
    for sy in (-19.0, 19.0):
        g.box(f"{tag}_backr", "blackmetal", 126.0, sy, ztop + 47.0, ztop + 94.0, 4.0, 4.0)
    g.box(f"{tag}_backrail", "blackmetal", 126.0, 0.0, ztop + 94.0, ztop + 98.0, 4.0, 42.0)
    g.box(f"{tag}_backpad", "blue", 122.5, 0.0, ztop + 56.0, ztop + 90.0, 3.0, 36.0)


def round_table(f, tag, lx, ly, ztop, parasol=False, mk="cream"):
    """A round stone table, four chairs facing it, place settings; optional parasol with a cone canopy,
    hanging valance and ribs."""
    f.cyl(f"{tag}_top", "stonelight", lx, ly, ztop + 70.0, ztop + 76.0, 58.0)
    f.cyl(f"{tag}_ped", "blackmetal", lx, ly, ztop + 6.0, ztop + 70.0, 7.0)
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, ztop, ztop + 6.0, 30.0)
    for a in (0.0, 90.0, 180.0, 270.0):
        chair(f, tag, lx, ly, ztop, a)
    tabletop_items(f, tag, lx, ly, ztop + 76.0)
    if parasol:
        f.cyl(f"{tag}_pole", "blackmetal", lx, ly, ztop, ztop + 250.0, 3.5)
        f.cone(f"{tag}_canopy", mk, lx, ly, ztop + 238.0, ztop + 262.0, 195.0)
        for i in range(12):      # the hanging valance round the rim
            a = i * 30.0 + 15.0
            px, py = rel(0.0, 0.0, a, 190.0, 0.0)
            f.box(f"{tag}_valance", mk, lx + px, ly + py, ztop + 224.0, ztop + 238.0, 4.0, 98.0, yaw=a)
        for i in range(8):       # under-canopy ribs from the hub down to the rim
            a = i * 45.0
            px, py = rel(0.0, 0.0, a, 97.5, 0.0)
            f.rod(f"{tag}_rib", "steel", lx + px, ly + py, ztop + 250.0, 196.5, 1.5, yaw=a, pitch=97.0)
        f.cyl(f"{tag}_finial", "steel", lx, ly, ztop + 262.0, ztop + 274.0, 4.0)
    bump("round tables")


def long_table(f, tag, lx, ly, ztop):
    """A long communal taverna table with a blue runner, place settings, carafes and benches on both sides."""
    f.box(f"{tag}_top", "stonelight", lx, ly, ztop + 72.0, ztop + 80.0, 95.0, 560.0)
    f.box(f"{tag}_runner", "blue", lx, ly, ztop + 80.0, ztop + 82.0, 30.0, 500.0)
    for sx in (-32.0, 32.0):
        for sy in (-220.0, 220.0):
            f.box(f"{tag}_leg", "blackmetal", lx + sx, ly + sy, ztop, ztop + 72.0, 6.0, 6.0)
    for s in (1.0, -1.0):
        bx = lx + s * 85.0
        f.box(f"{tag}_bench", "cream", bx, ly, ztop + 44.0, ztop + 52.0, 42.0, 480.0)
        f.box(f"{tag}_benchpad", "navy", bx, ly, ztop + 52.0, ztop + 58.0, 36.0, 460.0)
        for sy in (-190.0, 190.0):
            f.box(f"{tag}_bleg", "blackmetal", bx, ly + sy, ztop, ztop + 44.0, 34.0, 8.0)
    for sx in (-28.0, 28.0):
        for sy in (-190.0, -64.0, 64.0, 190.0):
            f.cyl(f"{tag}_plate", "white", lx + sx, ly + sy, ztop + 80.0, ztop + 82.5, 11.0)
    for sy in (-120.0, 120.0):
        f.cyl(f"{tag}_carafe", "glass", lx, ly + sy, ztop + 82.0, ztop + 104.0, 4.0)
        f.cyl(f"{tag}_carafeneck", "glass", lx, ly + sy, ztop + 104.0, ztop + 112.0, 2.0)
    for sy in (-40.0, 40.0):
        f.cyl(f"{tag}_candle", "bulb", lx + 34.0, ly + sy, ztop + 80.0, ztop + 92.0, 3.0)
    bump("long tables")


def bench_view(f, tag, lx, ly, ztop):
    """A back bench facing +lx (the view), for two people: pale slats on a dark steel frame."""
    f.box(f"{tag}_seat", "cream", lx, ly, ztop + 44.0, ztop + 52.0, 48.0, 300.0)
    f.box(f"{tag}_pad", "navy", lx, ly, ztop + 52.0, ztop + 58.0, 42.0, 290.0)
    f.box(f"{tag}_back", "blackmetal", lx - 22.0, ly, ztop + 52.0, ztop + 92.0, 5.0, 300.0)
    f.box(f"{tag}_backpad", "navy", lx - 18.0, ly, ztop + 60.0, ztop + 86.0, 3.0, 280.0)
    for sy in (-125.0, 125.0):
        f.box(f"{tag}_leg", "blackmetal", lx, ly + sy, ztop, ztop + 44.0, 44.0, 8.0)


def telescope(f, tag, lx, ly, ztop):
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, ztop, ztop + 8.0, 24.0)
    f.cyl(f"{tag}_post", "blackmetal", lx, ly, ztop + 8.0, ztop + 142.0, 4.0)
    f.rod(f"{tag}_tube", "brass", lx, ly, ztop + 140.0, 70.0, 9.0, pitch=32.0)


def festoon(f, tag, corners, ztop):
    """Dark poles at corners with sagging lit wires between consecutive pairs (a closed loop)."""
    for (lx, ly) in corners:
        f.cyl(f"{tag}_pole", "blackmetal", lx, ly, ztop, ztop + 300.0, 4.5)
        f.box(f"{tag}_cap", "bulb", lx, ly, ztop + 300.0, ztop + 308.0, 10.0, 10.0)
    for k in range(len(corners)):
        p0, p1 = corners[k], corners[(k + 1) % len(corners)]
        span = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        n = max(4, int(span / 90.0))
        prev = None
        for i in range(n + 1):
            t = i / float(n)
            sag = 45.0 * 4.0 * t * (1.0 - t)
            p = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, ztop + 300.0 - sag)
            if prev is not None:
                ln = math.hypot(p[0] - prev[0], p[1] - prev[1])
                ang = math.degrees(math.atan2(p[1] - prev[1], p[0] - prev[0]))
                # trim the ends that land in a pole, and leave a hair between consecutive wires
                trim_a = 4.5 if i == 1 else 0.0
                trim_b = 4.5 if i == n else 0.0
                keep = max(0.5, ln - trim_a - trim_b - 0.4)
                t0 = (trim_a + 0.2) / max(ln, 0.001)
                mx = prev[0] + (p[0] - prev[0]) * (t0 + keep / (2.0 * max(ln, 0.001)))
                my = prev[1] + (p[1] - prev[1]) * (t0 + keep / (2.0 * max(ln, 0.001)))
                mz = prev[2] + (p[2] - prev[2]) * (t0 + keep / (2.0 * max(ln, 0.001)))
                f.box(f"{tag}_wire", "blackmetal", mx, my, mz - 1.0, mz + 1.0, keep, 2.0, yaw=ang)
            if 0 < i < n and i % 2 == 0:
                f.box(f"{tag}_bulb", "bulb", p[0], p[1], p[2] - 20.0, p[2] - 12.0, 7.0, 7.0)
            prev = p


# ------------------------------------------------------------------ shell and tiers
def build_shell(f, tag, plan):
    """Foundations, the three stepped slabs and paver decks, white riser walls with blue caps,
    stairs, glass front rail, stepped side parapets and the back parapet with a gate gap."""
    za, zm, zf = plan["za"], plan["zm"], plan["zf"]
    decks = (za, zm, zf)
    # Foundation walls sit outside the slabs and butt their edges: no piece fills another's space.
    # They all reach the one lowest traced ground of the site (zlo), so none floats on a slope.
    f.box(f"{tag}_found_front", "stone", LX1 + 60.0, 0.0, plan["zlo"], zf - 5.0, 120.0, 2 * LYH + 240.0)
    f.box(f"{tag}_found_back", "stone", LX0 - 60.0, 0.0, plan["zlo"], za - 5.0, 120.0, 2 * LYH + 240.0)
    side_runs = ((-1400.0, -200.0), (-200.0, 600.0), (600.0, 1400.0))
    for k, (lx0, lx1) in enumerate(side_runs):
        for s in (1.0, -1.0):
            f.box(f"{tag}_found_side", "stone", (lx0 + lx1) / 2.0, s * (LYH + 60.0),
                  plan["zlo"], decks[k] - 5.0, lx1 - lx0, 120.0)
    for k, (lx0, lx1) in enumerate(TIER_EDGES):
        deck = decks[k]
        slab_lx1 = lx1 - 20.0 if k < 2 else lx1
        f.box(f"{tag}_slab", "concrete", (lx0 + slab_lx1) / 2.0, 0.0, deck - 35.0, deck - 5.0,
              slab_lx1 - lx0, 2 * LYH)
        nx = max(1, int(round((lx1 - lx0) / 114.0)))
        ny = max(1, int(round(2 * LYH / 112.0)))
        for i in range(nx):
            for j in range(ny):
                mk = "granite" if (i * 3 + j * 5) % 7 == 0 else "stonelight"
                f.boxc(f"{tag}_paver", mk, lx0 + (i + 0.5) * (lx1 - lx0) / nx,
                       -LYH + (j + 0.5) * 2 * LYH / ny, deck - 2.5,
                       (lx1 - lx0) / nx - 2.0, 2 * LYH / ny - 2.0, 5.0)
    # Riser walls between tiers, stopped at the central stair aisle and short of the side parapets,
    # with a blue cap band on the upper face.
    for (boundary, z_hi, z_lo) in ((-200.0, za, zm), (600.0, zm, zf)):
        for s in (1.0, -1.0):
            lo = AISLE if s > 0 else -(LYH - 24.0)
            hi = LYH - 24.0 if s > 0 else -AISLE
            f.box(f"{tag}_riser", "white", boundary - 10.0, (lo + hi) / 2.0, z_lo, z_hi - 5.0, 20.0, hi - lo)
            # the blue band stays above the lower deck even when the tier drop is under 70 cm
            zt0 = max(z_lo + 5.0, z_hi - 70.0)
            if z_hi - 5.0 - zt0 >= 0.5:
                f.box(f"{tag}_risertrim", "blue", boundary + 3.0, (lo + hi) / 2.0, zt0, z_hi - 5.0, 6.0, hi - lo)
    stairs(f, tag + "_st_ab", -200.0, za, zm)
    stairs(f, tag + "_st_bc", 600.0, zm, zf)
    # Front glass rail, and stepped white side parapets with blue caps (short of the front rail).
    glass_rail_along_y(f, tag + "_rail_front", LX1 - 12.0, -LYH + 40.0, LYH - 40.0, zf)
    side_par_runs = ((-1376.0, -200.0), (-200.0, 600.0), (600.0, 1400.0))
    for k, (lx0, lx1) in enumerate(side_par_runs):
        for s in (1.0, -1.0):
            f.box(f"{tag}_par_side", "white", (lx0 + lx1) / 2.0, s * (LYH - 12.0), decks[k], decks[k] + 55.0,
                  lx1 - lx0, 24.0)
            f.box(f"{tag}_parcap_side", "blue", (lx0 + lx1) / 2.0, s * (LYH - 12.0), decks[k] + 55.0,
                  decks[k] + 63.0, lx1 - lx0, 32.0)
    # Back parapet in two runs flanking the gate, with lit piers butted to its inner face. The runs stop
    # at the side parapets' inner faces so no two pieces share a corner.
    for s in (1.0, -1.0):
        ly0, ly1 = (AISLE, LYH - 24.0) if s > 0 else (-(LYH - 24.0), -AISLE)
        f.box(f"{tag}_par_back", "white", LX0 + 12.0, (ly0 + ly1) / 2.0, za, za + 55.0, 24.0, ly1 - ly0)
        ly0c, ly1c = (AISLE, LYH - 28.0) if s > 0 else (-(LYH - 28.0), -AISLE)
        f.box(f"{tag}_parcap_back", "blue", LX0 + 12.0, (ly0c + ly1c) / 2.0, za + 55.0, za + 63.0, 32.0,
              ly1c - ly0c)
        # the pier stands against the parapet cap's overhang (4 cm proud of the parapet), clear of the taverna
        f.box(f"{tag}_pier", "stone", LX0 + 48.0, s * 250.0, za, za + 190.0, 40.0, 60.0)
        f.box(f"{tag}_piercap", "bulb", LX0 + 48.0, s * 250.0, za + 190.0, za + 200.0, 42.0, 64.0)


# ------------------------------------------------------------------ the taverna
def side_window(f, tag, lx_c, side, za, half=850.0):
    """A warm-glass window on a taverna side wall with a navy frame and two blue shutters. The wall's
    outer face is at half + 12; every piece butts the one before it."""
    f.box(f"{tag}_pane", "warm", lx_c, side * (half + 14.5), za + 90.0, za + 230.0, 140.0, 5.0)
    o = side * (half + 19.5)
    f.box(f"{tag}_fbar_t", "navy", lx_c, o, za + 230.0, za + 238.0, 140.0, 5.0)
    f.box(f"{tag}_fbar_b", "navy", lx_c, o, za + 82.0, za + 90.0, 140.0, 5.0)
    for s in (-1.0, 1.0):
        f.box(f"{tag}_fbar_v", "navy", lx_c + s * 74.0, o, za + 90.0, za + 230.0, 8.0, 5.0)
    for s in (-1.0, 1.0):
        f.box(f"{tag}_shutter", "blue", lx_c + s * 91.0, side * (half + 24.0), za + 86.0, za + 234.0, 34.0, 4.0)


def build_taverna(f, tag, za, name, rng):
    """The whitewashed taverna on the back tier, with its rooftop dining terrace and blue dome."""
    bx0, bx1 = -1330.0, -540.0     # back and front faces
    half = 850.0
    top = 320.0                   # wall top above the deck
    # walls: side walls run the depth; back wall butts between them; front side fills between them and the columns
    for s in (1.0, -1.0):
        f.box(f"{tag}_wall_side", "white", (bx0 + bx1) / 2.0, s * half, za, za + top, bx1 - bx0, 24.0)
    f.box(f"{tag}_wall_back", "white", bx0 + 12.0, 0.0, za, za + top, 24.0, 2.0 * half - 24.0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_wall_frontend", "white", bx1, s * 728.0, za, za + top, 24.0, 220.0)
    # front colonnade: three columns on bases, a lintel across them, blue fascia and the lit name
    for ly in (-600.0, 0.0, 600.0):
        f.box(f"{tag}_colbase", "stonelight", bx1, ly, za, za + 12.0, 36.0, 36.0)
        f.box(f"{tag}_col", "white", bx1, ly, za + 12.0, za + 270.0, 28.0, 28.0)
    f.box(f"{tag}_lintel", "white", bx1, 0.0, za + 270.0, za + top, 32.0, 1236.0)   # meets the front wall ends
    f.box(f"{tag}_fascia", "blue", bx1 + 20.0, 0.0, za + 270.0, za + top, 8.0, 900.0)
    f.box(f"{tag}_signstrip", "bulb", bx1 + 26.0, 0.0, za + 264.0, za + 269.0, 4.0, 860.0)
    f.text(f"{tag}_sign", name, bx1 + 26.0, 0.0, za + 294.0, 34.0, (255, 236, 200))
    # door bay (between the -600 and 0 columns): blue door, navy frame, steel handle, warm transom
    dy = -300.0
    f.box(f"{tag}_door", "blue", bx1 - 3.0, dy, za, za + 220.0, 6.0, 120.0)
    f.box(f"{tag}_doorframe_t", "navy", bx1, dy, za + 220.0, za + 230.0, 8.0, 140.0)
    for sy in (-70.0, 70.0):
        f.box(f"{tag}_doorframe_v", "navy", bx1, dy + sy, za, za + 220.0, 8.0, 8.0)
    f.box(f"{tag}_doorhandle", "steel", bx1 + 7.0, dy + 45.0, za + 100.0, za + 108.0, 14.0, 6.0)
    f.box(f"{tag}_transom", "warm", bx1 - 2.0, dy, za + 234.0, za + 264.0, 4.0, 120.0)
    # glass bay (between the 0 and 600 columns): low white wall, warm glass, navy perimeter frame
    gy = 300.0
    f.box(f"{tag}_lowwall", "white", bx1 - 4.0, gy, za, za + 64.0, 14.0, 560.0)
    f.box(f"{tag}_bayglass", "warm", bx1 - 4.0, gy, za + 64.0, za + 246.0, 5.0, 560.0)
    f.box(f"{tag}_bayframe_t", "navy", bx1 + 2.0, gy, za + 246.0, za + 254.0, 6.0, 560.0)
    f.box(f"{tag}_bayframe_b", "navy", bx1 + 2.0, gy, za + 64.0, za + 72.0, 6.0, 560.0)
    for sy in (-280.0, 0.0, 280.0):
        f.box(f"{tag}_bayframe_v", "navy", bx1 + 2.0, gy + sy, za + 72.0, za + 246.0, 6.0, 8.0)
    # interior: serving counter, stools, back shelves of bottles, pendants
    f.box(f"{tag}_counter", "blackmetal", -790.0, 0.0, za, za + 96.0, 70.0, 640.0)
    f.box(f"{tag}_ctop", "stonelight", -790.0, 0.0, za + 96.0, za + 104.0, 86.0, 656.0)
    for ly in (-200.0, 0.0, 200.0):
        f.cyl(f"{tag}_stool_seat", "cream", -690.0, ly, za + 72.0, za + 80.0, 21.0)
        f.cyl(f"{tag}_stool_post", "blackmetal", -690.0, ly, za + 8.0, za + 72.0, 3.5)
        f.cyl(f"{tag}_stool_foot", "blackmetal", -690.0, ly, za, za + 8.0, 20.0)
    for z in (za + 150.0, za + 205.0):
        f.box(f"{tag}_shelf", "stonelight", -1286.0, 0.0, z, z + 6.0, 40.0, 900.0)
        f.box(f"{tag}_shelfglow", "glow", -1263.0, 0.0, z - 5.0, z, 6.0, 860.0)
        for j in range(7):
            mk = ("warm", "glass", "bottle")[j % 3]
            f.cyl(f"{tag}_shelfjar", mk, -1286.0, -300.0 + j * 100.0, z + 6.0, z + 32.0, 8.0)
    for ly in (-240.0, 240.0):
        f.cyl(f"{tag}_pendrod", "blackmetal", -820.0, ly, za + 245.0, za + top, 2.0)
        f.cone(f"{tag}_pendbulb", "bulb", -820.0, ly, za + 231.0, za + 245.0, 10.0)
    # flat roof slab, rooftop paver deck, parapet on back and sides, glass rail at the view edge
    rz = za + 348.0
    f.box(f"{tag}_roof", "white", (bx0 + bx1) / 2.0, 0.0, za + top, rz, bx1 - bx0 + 24.0, 2.0 * half + 24.0)
    f.box(f"{tag}_roofdeck", "stonelight", (bx0 + bx1) / 2.0, 0.0, rz, rz + 5.0, bx1 - bx0, 2.0 * half)
    for s in (1.0, -1.0):
        f.box(f"{tag}_rpar_side", "white", (bx0 + bx1) / 2.0, s * (half - 8.0), rz + 5.0, rz + 95.0,
              bx1 - bx0, 16.0)
        f.box(f"{tag}_rparcap_side", "blue", (bx0 + bx1) / 2.0, s * (half - 8.0), rz + 95.0, rz + 103.0,
              bx1 - bx0, 24.0)
    f.box(f"{tag}_rpar_back", "white", bx0 + 8.0, 0.0, rz + 5.0, rz + 95.0, 16.0, 2.0 * half - 32.0)
    f.box(f"{tag}_rparcap_back", "blue", bx0 + 8.0, 0.0, rz + 95.0, rz + 103.0, 24.0, 2.0 * half - 48.0)
    glass_rail_along_y(f, tag + "_rrail", bx1 - 8.0, -half + 24.0, half - 24.0, rz + 5.0)
    # rooftop dining: pergola and two round tables
    pergola(f, tag + "_rperg", -930.0, 0.0, 420.0, 680.0, rz + 5.0, rng=rng, vine=True)
    round_table(f, tag + "_rt_a", -930.0, 170.0, rz + 5.0)
    round_table(f, tag + "_rt_b", -930.0, -170.0, rz + 5.0)
    planter_shrub(f, tag + "_rplanter", bx1 - 110.0, 700.0, rz + 5.0)
    # the little blue-domed whitewashed shrine on the back roof corner: drum, blue ring, dome (its lower
    # half sits hidden inside the drum), finial and ball
    f.cyl(f"{tag}_dome_drum", "white", -1230.0, 620.0, rz + 5.0, rz + 78.0, 70.0)
    f.cyl(f"{tag}_dome_band", "blue", -1230.0, 620.0, rz + 78.0, rz + 85.0, 73.0)
    f.ell(f"{tag}_dome", "blue", -1230.0, 620.0, rz + 85.0, 72.0, 72.0, 70.0)
    f.cyl(f"{tag}_dome_finial", "white", -1230.0, 620.0, rz + 155.0, rz + 185.0, 5.0)
    f.ell(f"{tag}_dome_ball", "blue", -1230.0, 620.0, rz + 194.0, 9.0, 9.0, 9.0)
    # roof vent stack with a blue cap, clear of the pergola and the glass rail
    f.box(f"{tag}_chimney", "white", -600.0, -650.0, rz + 5.0, rz + 150.0, 60.0, 60.0)
    f.box(f"{tag}_chimneycap", "blue", -600.0, -650.0, rz + 150.0, rz + 158.0, 70.0, 70.0)
    # side windows with shutters on both walls
    for s in (1.0, -1.0):
        side_window(f, tag + "_win", -1150.0, s, za, half)
        side_window(f, tag + "_win", -850.0, s, za, half)
    # blue-and-white striped awning over the front, pitched down and out from under the lintel
    for i in range(30):
        mk = "blue" if i % 2 == 0 else "white"
        f.boxc(f"{tag}_awning", mk, bx1 + 85.0, -600.0 + (i + 0.5) * 40.0, za + 240.0, 140.0, 40.0, 2.0,
                pitch=-12.0)
    # framed menu board by the entrance, clear of the tables and the aisle
    g = f.sub(-480.0, 860.0)
    for sy in (-34.0, 34.0):
        g.box(f"{tag}_menu_post", "blackmetal", 0.0, sy, za, za + 152.0, 4.0, 4.0)
    g.box(f"{tag}_menu_board", "blackmetal", 0.0, 0.0, za + 62.0, za + 152.0, 5.0, 60.0)
    g.box(f"{tag}_menu_paper", "white", 3.0, 0.0, za + 68.0, za + 146.0, 1.0, 50.0)
    g.text(f"{tag}_menu_text", "MENU", 4.0, 0.0, za + 108.0, 13.0, (40, 60, 90))
    # basil pots flanking the door
    for ly in (-430.0, -170.0):
        f.cyl(f"{tag}_basil_pot", "planter", -505.0, ly, za, za + 30.0, 18.0)
        leaf_mass(f, f"{tag}_basil", "leaf", -505.0, ly, za + 44.0, 22.0, 22.0, 16.0, key="leaf_a")
    bump("tavernas")


# ------------------------------------------------------------------ the three tiers
def build_back_tier(f, tag, za):
    """Top tier in front of the taverna: two round tables, olive trees and cypresses at the corners."""
    round_table(f, tag + "_b_a", -370.0, 620.0, za)
    round_table(f, tag + "_b_b", -370.0, -620.0, za)
    olive_tree(f, tag + "_b_ol_a", -330.0, 1180.0, za, 1016001)
    olive_tree(f, tag + "_b_ol_b", -330.0, -1180.0, za, 1016002)
    cypress(f, tag + "_b_cy_a", -1200.0, 1300.0, za, h=820.0)
    cypress(f, tag + "_b_cy_b", -1200.0, -1300.0, za, h=820.0)


def build_mid_tier(f, tag, zm, site_idx):
    """Middle tier: two long tables under vine pergolas, round parasol tables, planters."""
    rng = random.Random(1016000 + site_idx)
    for s in (1.0, -1.0):
        cy = s * 620.0
        side = "a" if s > 0 else "b"
        pergola(f, f"{tag}_mperg_{side}", 220.0, cy, 520.0, 640.0, zm, rng=rng, vine=True)
        long_table(f, f"{tag}_long_{side}", 220.0, cy, zm)
    round_table(f, tag + "_m_a", 80.0, 1180.0, zm, parasol=True,
                mk="cream" if site_idx % 2 == 0 else "navy")
    round_table(f, tag + "_m_b", 80.0, -1180.0, zm, parasol=True,
                mk="navy" if site_idx % 2 == 0 else "cream")
    planter_shrub(f, tag + "_m_pl_a", 420.0, 1250.0, zm)
    planter_shrub(f, tag + "_m_pl_b", 420.0, -1250.0, zm)


def build_front_tier(f, tag, zf):
    """Front tier: round parasol tables, telescope, view bench, olives, planters, cypress, festoon lights."""
    round_table(f, tag + "_f_a", 1000.0, 520.0, zf, parasol=True, mk="cream")
    round_table(f, tag + "_f_b", 1000.0, -520.0, zf, parasol=True, mk="navy")
    telescope(f, tag + "_scope", 1320.0, -1150.0, zf)
    bench_view(f, tag + "_bench", 1300.0, 0.0, zf)
    olive_tree(f, tag + "_f_ol_a", 870.0, 1150.0, zf, 1016003)
    olive_tree(f, tag + "_f_ol_b", 1150.0, 1150.0, zf, 1016004)
    olive_tree(f, tag + "_f_ol_c", 870.0, -1150.0, zf, 1016005)
    cypress(f, tag + "_f_cy", 1250.0, -1280.0, zf, h=700.0)
    planter_shrub(f, tag + "_f_pl_a", 700.0, 520.0, zf)
    planter_shrub(f, tag + "_f_pl_b", 700.0, -520.0, zf)
    # two festoon loops either side of the stair aisle (a wire across it would cut the stair cheeks)
    festoon(f, tag + "_fest_a", [(700.0, 260.0), (700.0, 900.0), (1300.0, 900.0), (1300.0, 260.0)], zf)
    festoon(f, tag + "_fest_b", [(700.0, -260.0), (700.0, -900.0), (1300.0, -900.0), (1300.0, -260.0)], zf)


def build_site(b, tag, plan, name, site_idx):
    """Queue one whole Athens taverna terrace (shell, taverna, mid tables, front view deck)."""
    f = Frame(b, plan["x"], plan["y"], plan["yaw"])
    za, zm, zf = plan["za"], plan["zm"], plan["zf"]
    rng = random.Random(1016000 + site_idx * 100)
    build_shell(f, tag, plan)
    build_taverna(f, tag, za, name, rng)
    build_back_tier(f, tag, za)
    build_mid_tier(f, tag, zm, site_idx)
    build_front_tier(f, tag, zf)
    f.light(f"{tag}_light_bar", -900.0, 0.0, za + 250.0, 1600.0, 2600.0)
    f.light(f"{tag}_light_mid", 220.0, 0.0, zm + 320.0, 1400.0, 3000.0)
    f.light(f"{tag}_light_view", 1000.0, 0.0, zf + 260.0, 1000.0, 2400.0)
    bump("sites")


# ------------------------------------------------------------------ run
def main():
    load_materials()
    # The reach sits inside city_clear's bay-water plan rectangle, so allow_water=True (the
    # par_cliff_bars / par_olive_terraces / par_cliff_wine_terraces precedent). Sites still need dry
    # traced ground at every sample and a real view drop; see evaluate().
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)

    removed = 0
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            removed += 1
    log(f"removed {removed} actors with prefix {P}")

    b = Batch()
    built = 0
    centres = []
    chan = channel_candidates()
    bay = bay_candidates()
    log(f"candidates: {len(chan)} ship-channel, {len(bay)} bay (channel headings excluded)")

    def attempt(cand):
        nonlocal built
        if built >= MAXB:
            return
        plan = evaluate(clear, cand)
        if plan is None:
            return
        for (bx, by) in centres:
            if math.hypot(plan["x"] - bx, plan["y"] - by) < MIN_SPACING:
                log(f"skip {cand[3]} at ({plan['x']:.0f}, {plan['y']:.0f}): within "
                    f"{MIN_SPACING:.0f} cm of a taverna terrace already built this run")
                return
        tag = f"t{built:02d}_"
        name = NAMES[built % len(NAMES)]
        x0 = min(rel(plan["x"], plan["y"], plan["yaw"], lx, ly)[0] for lx in (LX0, LX1) for ly in (-LYH, LYH))
        x1 = max(rel(plan["x"], plan["y"], plan["yaw"], lx, ly)[0] for lx in (LX0, LX1) for ly in (-LYH, LYH))
        y0 = min(rel(plan["x"], plan["y"], plan["yaw"], lx, ly)[1] for lx in (LX0, LX1) for ly in (-LYH, LYH))
        y1 = max(rel(plan["x"], plan["y"], plan["yaw"], lx, ly)[1] for lx in (LX0, LX1) for ly in (-LYH, LYH))
        x0, x1, y0, y1 = x0 - CLEAR_PAD, x1 + CLEAR_PAD, y0 - CLEAR_PAD, y1 + CLEAR_PAD
        z0 = plan["zlo"]
        z1 = plan["za"] + 950.0
        if not clear.is_clear(x0, x1, y0, y1, z0, z1, 50.0, what=f"{tag} {name} taverna terrace ({cand[3]})"):
            return
        build_site(b, tag, plan, name, built)
        clear.claim(x0, x1, y0, y1, z0, z1)
        centres.append((plan["x"], plan["y"]))
        built += 1
        bump("terraces")
        log(f"built {name} at ({plan['x']:.0f}, {plan['y']:.0f}) facing {plan['yaw']:.0f} deg "
            f"({cand[3]}; decks back/mid/front {plan['za']:.0f}/{plan['zm']:.0f}/{plan['zf']:.0f}, "
            f"{plan['zf'] - WATER_Z:.0f} cm over the water, {plan['views']}/3 view lines)")

    ci = 0
    while ci < len(chan) and built < MAX_CHANNEL_FIRST:
        attempt(chan[ci])
        ci += 1
    log(f"ship-channel phase: {built} terrace(s) built, {ci} candidates tried")
    bi = 0
    while bi < len(bay) and built < MAXB:
        attempt(bay[bi])
        bi += 1
    log(f"bay phase: {built} terrace(s) built, {bi} candidates tried")
    while ci < len(chan) and built < MAXB:
        attempt(chan[ci])
        ci += 1
    log(f"channel fill phase: {built} terrace(s) built, {ci}/{len(chan)} channel candidates tried")

    b.flush()
    log(f"done: {built} Athens taverna terraces, {COUNT}")
    if not built:
        log("WARNING: no hillside site passed every check this run; nothing was built")


try:
    main()
except Exception:
    log("ERROR")
    log(traceback.format_exc())
with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print("PAR_ATHENS_TERRACE_TAVERNAS DONE")
