"""par_wine_terraces: Vineyard wine terraces on the outskirts' slopes (job 561).

SWARM.md job table, row 561, word for word:
"| 561 | `par_wine_terraces` | Vineyard wine terraces on the outskirts' slopes: rows of vines, a tasting room, a stone terrace with long tables and umbrellas, barrels | `pwnx_` | `City/Paradise/WineTerraces` |  | open |"

SWARM.md, "### Utopia nights out (550-569, Dec 13): add-only" (the section that governs this job),
word for word: "Ryan (Dec 13): "Tons of places to hang out like clubs, bars, pubs, lounges rooftop views
(like Athens!) ... just add that stuff in everywhere." Same rules as 418-423: additions only, your own prefix
and folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where that
finds nothing usable. Invented names, no people, no real brands, no browns on furniture, never Ryan's tower,
never inside another job's footprint, and keep clear of every earlier paradise and hangout job's pieces (read
their prefixes at run time). 551, 562 and 569 sit on sand only and never cut a beach from 318-323. 553 joins
the apartment pool decks from the amenity jobs and never moves them. 554 stays on the canal banks and
promenades. 555 keeps the boulevard's road and kerbs; pieces go on pavements and the median only. Every
RULES.md pass holds (bug pass, cleanup pass, photoreal bar, cross-check by another AI family). No final pass."

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of places to hang out
like clubs, bars, pubs, lounges rooftop views (like Athens!)..."

Photoreal pass (job 604, Dec 13, edited in place by a non-Muse worker): same pwnx_ prefix, same
City/Paradise/WineTerraces folder, same placements unless listed here. What changed:
- Real project meshes instead of engine shapes where the project has one (every path checked under
  unreal/Content/ on this branch and re-checked at run time; the engine-shape build is the fallback
  when a kit asset is missing, so a missing asset degrades the look, never stops the run): the
  counter, shelf, table and barrel bottles are the CEO kit's wine, gin and champagne bottles and the
  kit wine/rocks glasses (their own glass materials, pivots at the base); the counter stools are the
  kit bar stool (turned to face the counter); the round-table chairs are SM_f9_side_chair (facing the
  table, pivot at the floor); the roof-planter shrubs are SM_ext_shrub (pivot at the soil); every
  vine leaf ellipsoid gains the SM_Lifex_LeafA/B crossed leaf cards over its core; the festoon poles
  are the real 100 cm chamfered SM_ParkX_Bar steel bars in dark metal.
- Real construction: a granite plinth course on the outside faces of the tasting-room back and side
  walls (the back run split round the navy back door), a granite base course under each retaining
  wall with the wall butted on top and the limestone cap projecting over both, limestone caps on the
  stair cheeks, two-tone flagstone pavers (granite accents in the stonelight field) on the tasting
  and dining bands, a navy grape bunch hanging from the lower wire every fourth bay of every vine
  row, and a bung in each upright barrel's lid.
- Lit glass and light: warm glow strips tucked under both back-bar shelves; the umbrella canopies
  are real shallow cones with the steel finial seated on the apex (street_life's umbrella shape)
  instead of flattened spheres.
- Bugs fixed: the front glass rail's steel posts ran through the glass pane (two pieces filling the
  same space) - the rail is now a steel shoe with the pane butted behind slim posts standing on the
  shoe; barrel hoops a and b were narrower than the stave bulge they cross, so they were buried -
  they now stand 1.5 cm proud; the trellis wires stopped 10 cm short of the gate posts and floated -
  they now butt into them; the "built" log line nested same-quote f-strings, a SyntaxError on the
  Unreal Python (below 3.12) - the strings are precomputed.
Nothing moved. No browns, no people, invented names unchanged.

What it builds (label prefix pwnx_, folder City/Paradise/WineTerraces; engine shapes and existing materials
only, no new assets): up to 3 vineyard wine terraces, one per qualifying outskirts block. Each site is four
contour bands stepping down a real slope, held by stone platforms with cap courses, retaining walls with caps
and a central stair aisle between bands:
- top (uphill) band: a tasting room facing downhill over the vines - stone plinth, white walls built as
  pieces round their openings, side windows as warm-glass panes in sill/lintel walls with navy mullions proud
  of the glass, an open serving bay in the middle of the front colonnade with glass side bays, a serving
  counter with bottles and glasses, back-bar shelves with bottles, pendants, bar stools on the apron, a flat
  roof slab with a navy fascia carrying the lit invented name, a parapet and planted roof boxes, and a navy
  back door with a steel handle. Beside it: a cluster of upright barrels with steel hoops and two barrel
  tables with stone tops on the other side.
- second band: the stone terrace - large stone pavers on a concrete slab, two long communal tables with navy
  runners, benches with navy pads, place settings, bottles and glasses, four umbrellas (cream and navy),
  two round parasol tables with chairs, white side parapets with stone caps, and festoon lights on dark poles.
- third and fourth bands: vine rows on soil strips - dark posts, two wire lines (broken at the central stair
  path), vine trunks and leaf clusters with colour variation, gaps left at the stair aisle.
- the front band ends in a frameless glass rail with steel posts and shoe across the downhill edge.
Materials stay in the city palette: white render, limestone, stone, granite, glass, dark metal, steel, navy
and greens. There are no browns on furniture, barrels included: the barrels are dark-stained stave drums in
dark metal with steel hoops (the shape and hoops read as barrels; hang_sports_r's barrel tables set the dark
drum precedent), not brown wood. Point lights cast no shadows; there are none outside the tasting room and
over the dining terrace.

Where (found at run time, nothing guessed in advance):
- Blocks of the outskirts districts in `outskirts_plan.district_blocks` order: the ring 1 districts west,
  northwest, southwest, north and south, then the ring 2 districts gardens, techpark, wellness, oldtown and
  sports. The Hillside district is left out on purpose: job 117 (`r2_hillside`) already built vineyard
  terraces there and job 280 (`hang_hillside`) a vineyard terrace bar, so a second vineyard there would
  duplicate built work; `Clearance` would skip its occupied blocks anyway.
- For each block the downhill direction is measured, not assumed: ground averaged at 18 m east, west, north
  and south of the block centre picks the facing (local +lx runs downhill and out over the vines, +ly runs
  along the contour). The footprint (56 m downhill x 54 m along the contour) stays inside the block's
  EDGE_KEEP interior (60 m x 60 m).
- A block qualifies only if traced ground is dry land at every sample (72 samples in the four bands plus the
  direction samples), each band falls 50..380 cm to the next downhill band (a walkable terrace step, so the
  stairs fit), and the ground varies at most 650 cm across any one band (the contour line is level enough to
  terrace). A quick `blocked_by` probe at the centre, then the full `Clearance.is_clear` on the whole
  footprint box, must both pass - that is what keeps a built block, a villa, an earlier paradise or hangout
  piece untouched - and the centre and footprint corners must sit outside the River Walk keep-out
  (`rw_keepout.py`, a safety belt; these blocks are far west of it). Anything failing a test is skipped and
  logged, and the search moves to the next block. At most 3 sites are built.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with pwnx_, and nothing else. It
  never moves, hides, re-materials or deletes anything it did not make. Its "Removes" is nothing; it hides
  nothing. Materials are all loaded and checked before anything is destroyed.
- Every footprint is checked with city_clear.Clearance.is_clear before anything is placed for that site and
  claimed afterwards. Deck heights come from traced ground only (`clear.ground`), never a guessed height.
  Repeated parts are instanced (one ISM actor per part, mesh and material).
- Units are centimetres, z is up. No people, no real brands, invented names only, no browns on furniture.

Run in the live editor (PC session only):
    py "Scripts/par_wine_terraces.py"
Log: par_wine_terraces.txt next to this script.
Model: Muse Ember 1.1 Free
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
import outskirts_plan as OP  # noqa: E402 -- import-safe (plan constants only)
import rw_keepout as RWK  # noqa: E402 -- import-safe: defines rw_keepout(), audits only as __main__

P = "pwnx_"
FOLDER = "City/Paradise/WineTerraces"

WATER_Z = -3750.0
MAXB = 3
# Ring 1 outskirts districts first (the hillier, older outskirts), then ring 2. Hillside excluded: see docstring.
DISTRICT_ORDER = ("west", "northwest", "southwest", "north", "south",
                  "gardens", "techpark", "wellness", "oldtown", "sports")

LX0, LX1 = -2800.0, 2800.0      # footprint downhill (+lx) and uphill, cm
LYH = 2700.0                    # footprint half-width along the contour (+ly)
BAND_EDGES = ((-2800.0, -1400.0), (-1400.0, 0.0), (0.0, 1400.0), (1400.0, 2800.0))  # top, dining, vines, vines
SAMPLE_LX = (-2450.0, -2100.0, -1750.0, -1050.0, -700.0, -350.0, 350.0, 700.0, 1050.0, 1750.0, 2100.0, 2450.0)
SAMPLE_LY = (-2250.0, -1350.0, -450.0, 450.0, 1350.0, 2250.0)
AISLE = 190.0                   # half-width of the clear central stair aisle (ly)
FOUND_BELOW = 100.0             # foundations start this far under the lowest sampled ground
DROP_MIN, DROP_MAX = 50.0, 380.0   # allowed fall from one band to the next downhill band, cm
BAND_SPREAD_MAX = 650.0         # allowed ground variation across one contour band, cm

NAMES = ["CIMA VITE", "UVA ALTA", "TERRA VITE", "ALTO VINO", "VIGNA SOL"]

# Existing materials only. Every path below was checked under unreal/Content on this branch. A key with
# no loadable path stops the run before anything is destroyed (RULES checklist item 8).
MATS = {
    "render": ["/Game/City/RealBuildings/M_RBT_Render"],
    "limestone": ["/Game/City/RealBuildings/M_RBT_Limestone"],
    "stone": ["/Game/City/Plazas/M_PLZ_Stone"],
    "stonelight": ["/Game/City/Storefronts/M_SF_StoneLight"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete"],
    "granite": ["/Game/City/RealBuildings/M_RB_PathGranite"],
    "glass": ["/Game/City/Storefronts/M_SF_Glass"],
    "roofglass": ["/Game/City/Rooftops/M_Roof_Glass"],
    "warm": ["/Game/City/Shops/M_SHOP_WarmGlass"],
    "blackmetal": ["/Game/City/Storefronts/M_SF_BlackMetal"],
    "darkmetal": ["/Game/City/Plazas/M_PLZ_DarkMetal"],
    "steel": ["/Game/City/StreetLife/M_Lifex_BrushedSteel"],
    "navy": ["/Game/City/Storefronts/M_SF_PlasterNavy"],
    "cream": ["/Game/City/StreetLife/M_Lifex_UmbCream"],
    "umbnavy": ["/Game/City/StreetLife/M_Lifex_UmbNavy"],
    "leaf": ["/Game/City/StreetLife/M_Lifex_Leaf"],
    "leafb": ["/Game/City/StreetLife/M_Lifex_LeafA"],
    "vine": ["/Game/City/StreetLife/M_Lifex_LeafB"],
    "bark": ["/Game/City/StreetLife/M_Lifex_Bark"],
    "soil": ["/Game/City/StreetLife/M_Lifex_Soil"],
    "planter": ["/Game/City/StreetLife/M_Lifex_PlanterStone"],
    "bulb": ["/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "wire": ["/Game/City/StreetLife/M_Lifex_Wire"],
    "bottle": ["/Game/City/Storefronts/M_SF_Bottle"],
}

TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

# Real project meshes for the photoreal pass (job 604). Every path checked under unreal/Content/ on this
# branch; each is re-checked at run time, and the engine-shape build is the fallback when one is missing,
# so a missing kit asset degrades the look, never stops the run.
KIT = {
    "bottle_wine": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_bottle_wine",
    "bottle_gin": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_bottle_gin",
    "bottle_champ": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_bottle_champagne",
    "glass_wine": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_glass_wine",
    "glass_rocks": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_glass_rocks",
    "stool": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_bar_stool",
    "chair": "/Game/FurnitureHQ/bsl_floor9/SM_f9_side_chair",
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
    "leaf_a": "/Game/City/StreetLife/SM_Lifex_LeafA",
    "leaf_b": "/Game/City/StreetLife/SM_Lifex_LeafB",
    "bar": "/Game/Bay/ParkDetail/SM_ParkX_Bar",
}
BOTTLE_KINDS = ("bottle_wine", "bottle_gin", "bottle_champ")

M = {}
KM = {}   # the KIT meshes that loaded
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
    """Existing materials only; a key with nothing loadable stops the run before any destroy."""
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
    """The project's real meshes for the pass. A missing one only costs its engine-shape fallback (logged)."""
    for key, path in KIT.items():
        if eal.does_asset_exist(path):
            sm = unreal.load_asset(path)
            if sm is not None:
                KM[key] = sm
        else:
            log(f"kit mesh {key} missing at {path}: its engine-shape fallback is used")
    log(f"kit meshes: {len(KM)}/{len(KIT)} real meshes loaded ({', '.join(sorted(KM)) or 'none'})")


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
    a.set_actor_label(P + label)   # first: a failure below still leaves a pwnx_ actor to clean up next run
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


NO_SHADOW = ("bulb", "warm")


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
        """An engine cone: base radius r at z0 rising to its point at z1 (a market-parasol canopy)."""
        if min(r, z1 - z0) < 0.5:
            return
        self._put(label, CONE, mk, xform(x, y, (z0 + z1) / 2.0, 0.0, 0.0, 0.0,
                                         r / 50.0, r / 50.0, (z1 - z0) / 100.0))

    def mesh(self, label, key, x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, mk=None):
        """One instance of a real project mesh (KM[key]) at its own pivot; mk None keeps its materials."""
        if key not in KM:
            raise KeyError(f"kit mesh {key!r} did not load")
        if mk is not None and mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        m = KM[key]
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        if min(sx, sy, sz) < 0.001:
            return
        self.q.setdefault((label, m, mk), []).append(xform(x, y, z, yaw, 0.0, 0.0, sx, sy, sz))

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
    a.set_actor_label(P + label)   # first: a failure below still leaves a pwnx_ actor to clean up next run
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
    a.set_actor_label(P + label)   # first: a failure below still leaves a pwnx_ actor to clean up next run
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
    """A local offset (lx forward/downhill, ly left along the contour) on an object at (ox, oy) turned yaw,
    in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward (downhill, the view), ly left, z absolute. Parts take z0..z1."""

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

    def mesh(self, label, key, lx, ly, z, yaw=0.0, sx=1.0, sy=None, sz=None, mk=None):
        x, y = self.world(lx, ly)
        self.b.mesh(label, key, x, y, z, self.yaw + yaw, sx, sy, sz, mk)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.yaw + yaw)


# ------------------------------------------------------------------ site search
def dry(z):
    """True when a traced ground height is real dry land well over the water."""
    return z is not None and z > WATER_Z + 60.0


def downhill_yaw(clear, cx, cy):
    """The cardinal heading (0 east, 90 north, 180 west, 270 south) with the lowest sampled ground at 18 m
    out, averaged over three points each side. Returns (yaw, centre_z) or (None, None)."""
    zc = clear.ground(cx, cy)
    if not dry(zc):
        return None, None
    best = None
    for yaw, (dx, dy) in ((0.0, (1.0, 0.0)), (90.0, (0.0, 1.0)), (180.0, (-1.0, 0.0)), (270.0, (0.0, -1.0))):
        px, py = -dy, dx                    # perpendicular, for the side samples
        zs = []
        for off in (-1000.0, 0.0, 1000.0):
            z = clear.ground(cx + dx * 1800.0 + px * off, cy + dy * 1800.0 + py * off)
            if not dry(z):
                zs = None
                break
            zs.append(z)
        if zs is None:
            continue
        avg = sum(zs) / len(zs)
        if best is None or avg < best[0]:
            best = (avg, yaw)
    if best is None:
        return None, None
    return best[1], zc


def evaluate(clear, block):
    """Full site test for one outskirts block. Returns a plan dict, or None (the skip reason is logged)."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    yaw, zc = downhill_yaw(clear, cx, cy)
    if yaw is None:
        log(f"skip {block}: no dry ground at the centre or on a downhill sample")
        return None
    corners = [rel(cx, cy, yaw, lx, ly) for lx in (LX0, LX1) for ly in (-LYH, LYH)]
    for (px, py) in [(cx, cy)] + corners:
        if RWK.rw_keepout(px, py):
            log(f"skip {block} at ({cx:.0f}, {cy:.0f}): inside the River Walk keep-out")
            return None
    # Quick probe before the 72 band traces: a built block usually blocks its own centre box.
    hx = (abs(math.cos(math.radians(yaw))) * (LX1 - LX0) + abs(math.sin(math.radians(yaw))) * 2 * LYH) / 2.0
    hy = (abs(math.sin(math.radians(yaw))) * (LX1 - LX0) + abs(math.cos(math.radians(yaw))) * 2 * LYH) / 2.0
    why = clear.blocked_by(cx - hx, cx + hx, cy - hy, cy + hy, zc - 300.0, zc + 1500.0)
    if why is not None:
        log(f"skip {block} at ({cx:.0f}, {cy:.0f}): blocked by {why}")
        return None
    # Band samples in the downhill frame: dry land everywhere, level along each contour band, and a
    # walkable step down from band to band, so the terraces stand out of the slope, never buried in it.
    samples = {}
    misses = 0
    for lx in SAMPLE_LX:
        for ly in SAMPLE_LY:
            sx, sy = rel(cx, cy, yaw, lx, ly)
            z = clear.ground(sx, sy)
            samples[(lx, ly)] = z
            if not dry(z):
                misses += 1
    if misses:
        log(f"skip {block} at ({cx:.0f}, {cy:.0f}): {misses}/{len(SAMPLE_LX) * len(SAMPLE_LY)} samples water or no ground")
        return None
    tops, band_min, band_max = [], [], []
    for (lx0, lx1) in BAND_EDGES:
        zs = [samples[(lx, ly)] for lx in SAMPLE_LX if lx0 < lx < lx1 for ly in SAMPLE_LY]
        band_min.append(min(zs))
        band_max.append(max(zs))
        tops.append(max(zs) + 20.0)     # cap top: 20 cm over the highest traced ground in the band
    for k in range(3):
        drop = tops[k] - tops[k + 1]
        if not DROP_MIN <= drop <= DROP_MAX:
            log(f"skip {block} at ({cx:.0f}, {cy:.0f}): band {k + 1} drop {drop:.0f} cm is not a walkable "
                f"vineyard terrace step (ground does not fall steadily downhill here)")
            return None
    for k in range(4):
        spread = band_max[k] - band_min[k]
        if spread > BAND_SPREAD_MAX:
            log(f"skip {block} at ({cx:.0f}, {cy:.0f}): ground varies {spread:.0f} cm across band {k + 1}, "
                f"too uneven along the contour to terrace")
            return None
    return {"block": block, "x": cx, "y": cy, "yaw": yaw, "tops": tops,
            "zlo": min(band_min) - FOUND_BELOW, "zc": zc}


# ------------------------------------------------------------------ small builders
def stairs(f, tag, boundary, z_hi, z_lo):
    """Stone steps in the central aisle from the upper band surface (at boundary) down into the lower band."""
    drop = z_hi - z_lo
    if drop < 40.0:
        return
    n = max(2, int(math.ceil(drop / 18.0)) - 1)
    riser = drop / (n + 1.0)
    run = 30.0
    for i in range(n):
        top = z_hi - (i + 1) * riser
        lx = boundary + (i + 0.5) * run
        f.box(f"{tag}_tread", "granite", lx, 0.0, z_lo, top, run, 2 * AISLE - 40.0)
        for s in (1.0, -1.0):
            f.box(f"{tag}_cheek", "stone", lx, s * (AISLE - 6.0), z_lo, top + 30.0, run, 12.0)
            f.box(f"{tag}_cheekcap", "limestone", lx, s * (AISLE - 6.0), top + 30.0, top + 38.0, run, 16.0)


def bottle(f, tag, lx, ly, z0, kind=0):
    """A bottle standing on z0: the real CEO kit bottle (its own glass material, pivot at the base) when
    it loads, else a dark engine-shape body with a short neck."""
    key = BOTTLE_KINDS[kind % len(BOTTLE_KINDS)]
    if key in KM:
        f.mesh(f"{tag}", key, lx, ly, z0, yaw=(lx * 7.0 + ly * 11.0) % 360.0)
        bump("bottles")
        return
    f.cyl(f"{tag}_body", "bottle", lx, ly, z0, z0 + 26.0, 6.0)
    f.cyl(f"{tag}_neck", "bottle", lx, ly, z0 + 26.0, z0 + 37.0, 2.2)
    bump("bottles")


def glass(f, tag, lx, ly, z0, rocks=False):
    """A glass standing on z0: the real kit wine glass, or rocks glass when asked, else engine shapes."""
    key = "glass_rocks" if rocks else "glass_wine"
    if key in KM:
        f.mesh(f"{tag}", key, lx, ly, z0, yaw=(lx * 5.0 + ly * 3.0) % 360.0)
        bump("glasses")
        return
    f.cyl(f"{tag}_cup", "glass", lx, ly, z0 + 3.0, z0 + 11.0, 3.2)
    f.cyl(f"{tag}_stem", "glass", lx, ly, z0, z0 + 3.0, 1.2)
    bump("glasses")


def barrel(f, tag, lx, ly, z0, as_table=False):
    """An upright barrel: a bulging dark stave drum in five segments (narrow ends, wide middle),
    three steel hoops at the joints, and a dark lid. As a table it carries a stone top disc instead."""
    for (za, zb, r) in ((0.0, 17.0, 24.0), (17.0, 34.0, 30.0), (34.0, 51.0, 33.0),
                        (51.0, 68.0, 30.0), (68.0, 85.0, 24.0)):
        f.cyl(f"{tag}_stave", "darkmetal", lx, ly, z0 + za, z0 + zb, r)
    f.cyl(f"{tag}_hoop_a", "steel", lx, ly, z0 + 14.0, z0 + 20.0, 31.5)
    f.cyl(f"{tag}_hoop_b", "steel", lx, ly, z0 + 65.0, z0 + 71.0, 31.5)
    f.cyl(f"{tag}_hoop_c", "steel", lx, ly, z0 + 3.0, z0 + 9.0, 25.5)
    if as_table:
        f.cyl(f"{tag}_tabletop", "stonelight", lx, ly, z0 + 85.0, z0 + 92.0, 48.0)
    else:
        f.cyl(f"{tag}_lid", "blackmetal", lx, ly, z0 + 85.0, z0 + 90.0, 24.0)
        f.cyl(f"{tag}_bung", "blackmetal", lx + 10.0, ly, z0 + 90.0, z0 + 95.0, 4.0)
    bump("barrels")


def vine_row(f, tag, lx, z0, rng):
    """One trellis row along the contour (site ly) on a soil strip at site lx, standing on z0.
    A gap is left at the central stair path (|ly| < 380) so the aisle stays walkable."""
    g = f.sub(lx, 0.0, 90.0)            # sub-frame +x runs along the site's ly (the contour)
    length = 4800.0
    for k in range(17):
        px = -length / 2.0 + k * 300.0
        if abs(px) < 380.0:
            continue
        g.box(f"{tag}_post", "blackmetal", px, 0.0, z0, z0 + 190.0, 10.0, 10.0)
    for s in (1.0, -1.0):               # gate posts carry the wire ends at the path gap
        g.box(f"{tag}_post", "blackmetal", s * 395.0, 0.0, z0, z0 + 190.0, 10.0, 10.0)
    for s in (1.0, -1.0):               # two wire lines, butted into the gate posts at the path gap
        seg_c = s * (395.0 + (length / 2.0 - 395.0) / 2.0)
        seg_l = length / 2.0 - 395.0
        g.rod(f"{tag}_wire", "wire", seg_c, 0.0, z0 + 150.0, seg_l, 1.6, pitch=90.0)
        g.rod(f"{tag}_wire", "wire", seg_c, 0.0, z0 + 185.0, seg_l, 1.6, pitch=90.0)
    for k in range(17):                 # vine trunks, offset from the posts
        px = -length / 2.0 + 120.0 + k * 300.0
        if px > length / 2.0 or abs(px) < 380.0:
            continue
        g.cyl(f"{tag}_trunk", "bark", px, 0.0, z0, z0 + 70.0, 4.0)
    m = int(length / 90.0)
    for k in range(m):
        px = -length / 2.0 + (k + 0.5) * (length / m)
        if abs(px) < 380.0:
            continue
        mk = ("vine", "leaf", "leafb")[rng.randrange(3)]
        jx, jy = rng.uniform(-18.0, 18.0), rng.uniform(-30.0, 30.0)
        rx, ry, rz = rng.uniform(36.0, 58.0), rng.uniform(30.0, 50.0), rng.uniform(34.0, 52.0)
        zc = z0 + rng.uniform(90.0, 185.0)
        g.ell(f"{tag}_leaf", mk, px + jx, jy, zc, rx, ry, rz)
        lk = "leaf_a" if rng.randrange(2) else "leaf_b"
        if lk in KM:   # real crossed leaf cards over the core, as the project's planters wear them
            wx, wy = g.world(px + jx, jy)
            g.mesh(f"{tag}_cards", lk, mk, px + jx, jy, zc, yaw=(wx * 5.0 + wy * 11.0) % 360.0,
                   sx=2.0 * rx / 100.0, sy=2.0 * ry / 100.0, sz=2.0 * rz / 100.0)
    for k in range(0, m, 4):            # a navy grape bunch hangs from the lower wire every fourth bay
        px = -length / 2.0 + (k + 0.5) * (length / m)
        if abs(px) < 480.0:
            continue
        for (bx, bz, br) in ((0.0, 140.0, 6.5), (7.0, 132.0, 5.5), (-6.0, 131.0, 5.0)):
            g.ell(f"{tag}_grape", "navy", px + bx, 0.0, z0 + bz, br, br, br * 1.35)
    bump("vine rows")


def communal_table(f, tag, lx, ly, ztop):
    """A long communal table along the contour with a navy runner, plate settings and benches both sides."""
    f.box(f"{tag}_top", "stonelight", lx, ly, ztop + 72.0, ztop + 80.0, 90.0, 380.0)
    f.box(f"{tag}_runner", "navy", lx, ly, ztop + 80.0, ztop + 82.0, 30.0, 340.0)
    for sx in (-32.0, 32.0):
        for sy in (-160.0, 160.0):
            f.box(f"{tag}_leg", "blackmetal", lx + sx, ly + sy, ztop, ztop + 72.0, 6.0, 6.0)
    for s in (1.0, -1.0):
        bx = lx + s * 82.0
        f.box(f"{tag}_bench", "cream", bx, ly, ztop + 44.0, ztop + 52.0, 42.0, 340.0)
        f.box(f"{tag}_benchpad", "navy", bx, ly, ztop + 52.0, ztop + 58.0, 36.0, 330.0)
        for sy in (-140.0, 140.0):
            f.box(f"{tag}_bleg", "blackmetal", bx, ly + sy, ztop, ztop + 44.0, 34.0, 8.0)
    for sx in (-28.0, 28.0):
        for sy in (-140.0, -47.0, 47.0, 140.0):
            f.cyl(f"{tag}_plate", "render", lx + sx, ly + sy, ztop + 80.0, ztop + 82.5, 11.0)
    bottle(f, tag + "_bottle", lx, ly - 60.0, ztop + 82.0)
    bottle(f, tag + "_bottle", lx, ly + 60.0, ztop + 82.0)
    glass(f, tag + "_glass", lx - 28.0, ly - 110.0, ztop + 80.0)
    glass(f, tag + "_glass", lx + 28.0, ly + 110.0, ztop + 80.0)
    bump("long tables")


def umbrella(f, tag, lx, ly, ztop, mk):
    """A terrace umbrella standing beside a table: pole, a real shallow-cone canopy and a steel finial
    seated on the apex (street_life's umbrella shape)."""
    f.cyl(f"{tag}_pole", "blackmetal", lx, ly, ztop, ztop + 240.0, 3.5)
    f.cyl(f"{tag}_base", "blackmetal", lx, ly, ztop, ztop + 7.0, 22.0)
    f.cone(f"{tag}_canopy", mk, lx, ly, ztop + 217.0, ztop + 265.0, 185.0)
    f.cyl(f"{tag}_finial", "steel", lx, ly, ztop + 265.0, ztop + 281.0, 4.0)
    bump("umbrellas")


def round_table(f, tag, lx, ly, ztop, mk):
    """A round stone parasol table with four chairs and plate settings."""
    f.cyl(f"{tag}_top", "stonelight", lx, ly, ztop + 70.0, ztop + 76.0, 58.0)
    f.cyl(f"{tag}_ped", "blackmetal", lx, ly, ztop, ztop + 70.0, 7.0)
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, ztop, ztop + 6.0, 30.0)
    for a in (0.0, 90.0, 180.0, 270.0):
        g = f.sub(lx, ly, a)
        if "chair" in KM:   # SM_f9_side_chair faces +x at yaw 0 with its pivot at the floor; it faces the table
            g.mesh(f"{tag}_chair", "chair", 105.0, 0.0, ztop, yaw=180.0)
            continue
        g.box(f"{tag}_seat", "cream", 105.0, 0.0, ztop + 42.0, ztop + 50.0, 46.0, 46.0)
        g.box(f"{tag}_backr", "blackmetal", 126.0, 0.0, ztop + 42.0, ztop + 96.0, 6.0, 46.0)
        g.box(f"{tag}_backpad", "navy", 121.5, 0.0, ztop + 56.0, ztop + 88.0, 4.0, 38.0)
        for sx in (88.0, 122.0):
            for sy in (-17.0, 17.0):
                g.box(f"{tag}_cleg", "blackmetal", sx, sy, ztop, ztop + 42.0, 4.0, 4.0)
    for (px, py) in ((36.0, 0.0), (-36.0, 0.0), (0.0, 36.0), (0.0, -36.0)):
        f.cyl(f"{tag}_plate", "render", lx + px, ly + py, ztop + 76.0, ztop + 78.5, 11.0)
    bottle(f, tag + "_bottle", lx + 14.0, ly + 14.0, ztop + 76.0)
    umbrella(f, tag + "_umb", lx, ly, ztop, mk)
    bump("round tables")


def festoon(f, tag, corners, ztop):
    """Dark poles at corners with sagging lit wires between consecutive pairs (a closed loop)."""
    for (lx, ly) in corners:
        if "bar" in KM:   # the real chamfered steel bar as a dark pole, centred on its 340 cm run
            f.mesh(f"{tag}_pole", "bar", lx, ly, ztop + 170.0, sx=0.09, sy=0.09, sz=3.4, mk="darkmetal")
        else:
            f.cyl(f"{tag}_pole", "blackmetal", lx, ly, ztop, ztop + 340.0, 4.5)
        f.box(f"{tag}_cap", "bulb", lx, ly, ztop + 340.0, ztop + 348.0, 10.0, 10.0)
    for k in range(len(corners)):
        p0, p1 = corners[k], corners[(k + 1) % len(corners)]
        span = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        n = max(4, int(span / 90.0))
        prev = None
        for i in range(n + 1):
            t = i / float(n)
            sag = 45.0 * 4.0 * t * (1.0 - t)
            p = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, ztop + 340.0 - sag)
            if prev is not None:
                mx, my, mz = (prev[0] + p[0]) / 2.0, (prev[1] + p[1]) / 2.0, (prev[2] + p[2]) / 2.0
                ln = math.hypot(p[0] - prev[0], p[1] - prev[1])
                ang = math.degrees(math.atan2(p[1] - prev[1], p[0] - prev[0]))
                f.box(f"{tag}_wire", "blackmetal", mx, my, mz - 1.5, mz + 1.5, ln + 4.0, 2.0, yaw=ang)
            if 0 < i < n and i % 2 == 0:
                f.box(f"{tag}_bulb", "bulb", p[0], p[1], p[2] - 12.0, p[2] - 4.0, 7.0, 7.0)
            prev = p


def planter_shrub(f, tag, lx, ly, z0):
    """A rectangular stone planter with soil (3 cm proud of the rim): the real SM_ext_shrub cluster when
    it loads (pivot at the soil, sunk 2 cm), else leaf ellipsoids."""
    f.box(f"{tag}_pot", "planter", lx, ly, z0, z0 + 55.0, 130.0, 320.0)
    f.box(f"{tag}_soil", "soil", lx, ly, z0 + 41.0, z0 + 58.0, 114.0, 304.0)
    if "shrub" in KM:
        wx, wy = f.world(lx, ly)
        for i, (dx, dy, s) in enumerate(((0.0, -80.0, 1.05), (18.0, 70.0, 0.9), (-14.0, 10.0, 0.75))):
            f.mesh(f"{tag}_shrub", "shrub", lx + dx, ly + dy, z0 + 56.0,
                   yaw=(wx * 7.0 + wy * 3.0 + i * 127.0) % 360.0, sx=s)
        return
    f.ell(f"{tag}_bush_a", "leaf", lx, ly - 80.0, z0 + 100.0, 62.0, 72.0, 42.0)
    f.ell(f"{tag}_bush_b", "leafb", lx + 18.0, ly + 70.0, z0 + 92.0, 50.0, 58.0, 34.0)
    f.ell(f"{tag}_bush_c", "leaf", lx - 14.0, ly + 10.0, z0 + 112.0, 44.0, 50.0, 30.0)


# ------------------------------------------------------------------ tasting room
def side_window(f, tag, lx_c, side, z0):
    """A warm-glass pane on a tasting-room side wall, framed with perimeter navy bars proud of the glass."""
    ly_c = side * 1188.0
    f.box(f"{tag}_pane", "warm", lx_c, ly_c, z0 + 90.0, z0 + 230.0, 220.0, 20.0)
    o = side * 1204.0
    f.box(f"{tag}_fbar_t", "navy", lx_c, o, z0 + 230.0, z0 + 238.0, 220.0, 6.0)
    f.box(f"{tag}_fbar_b", "navy", lx_c, o, z0 + 82.0, z0 + 90.0, 220.0, 6.0)
    for s in (-1.0, 1.0):
        f.box(f"{tag}_fbar_v", "navy", lx_c + s * 114.0, o, z0 + 90.0, z0 + 230.0, 8.0, 6.0)


def build_tasting_room(f, tag, s0, name):
    """The tasting room on the top band, centre lx -2250, facing downhill (+lx) over the terraces. Deck s0."""
    # back and side walls as pieces round the window openings; the front is a colonnade with an open bay
    f.box(f"{tag}_back", "render", -2688.0, 0.0, s0, s0 + 300.0, 24.0, 2400.0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_side_sill", "render", -2238.0, s * 1188.0, s0, s0 + 90.0, 876.0, 24.0)
        f.box(f"{tag}_side_lintel", "render", -2238.0, s * 1188.0, s0 + 230.0, s0 + 300.0, 876.0, 24.0)
        for lx_c in (-2550.0, -2238.0, -1926.0):
            side_window(f, f"{tag}_win", lx_c, s, s0)
        # white piers filling the window band exactly: between the panes (92 cm), and the 16 cm end
        # gaps back to the back wall and forward to the front column line, so no slot is left open
        for (lx_c, pw) in ((-2394.0, 92.0), (-2082.0, 92.0), (-2668.0, 16.0), (-1808.0, 16.0)):
            f.box(f"{tag}_side_pier", "render", lx_c, s * 1188.0, s0 + 90.0, s0 + 230.0, pw, 24.0)
    # granite plinth course on the outside faces of the back and side walls (butts the wall faces, never
    # fills their space; stops 4 cm short of the front columns); the back run is split round the navy
    # back door at ly 400
    f.box(f"{tag}_plinth_b", "granite", -2706.0, -432.5, s0, s0 + 30.0, 12.0, 1535.0)
    f.box(f"{tag}_plinth_b2", "granite", -2706.0, 832.5, s0, s0 + 30.0, 12.0, 735.0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_plinth_s", "granite", -2258.0, s * 1206.0, s0, s0 + 30.0, 884.0, 12.0)
    for ly in (-1200.0, -450.0, 450.0, 1200.0):
        f.box(f"{tag}_col", "render", -1800.0, ly, s0, s0 + 258.0, 28.0, 28.0)
    # navy fascia beam over the colonnade (72 cm tall, underside on the column tops, front 4 cm proud
    # of the roof slab edge, top 2 cm under the slab top so no faces are coplanar), carrying the name
    f.box(f"{tag}_fascia", "navy", -1772.0, 0.0, s0 + 258.0, s0 + 330.0, 72.0, 2400.0)
    f.text(f"{tag}_sign", name, -1728.0, 0.0, s0 + 294.0, 38.0, (255, 230, 190))
    # warm glass in the two front side bays on low white walls, navy frames just proud of the glass
    for s in (1.0, -1.0):
        cy = s * 825.0
        f.box(f"{tag}_lowwall", "render", -1802.0, cy, s0, s0 + 64.0, 14.0, 710.0)
        f.box(f"{tag}_glass", "roofglass", -1802.0, cy, s0 + 64.0, s0 + 258.0, 5.0, 710.0)
        f.box(f"{tag}_gf_t", "navy", -1796.0, cy, s0 + 246.0, s0 + 254.0, 6.0, 710.0)
        f.box(f"{tag}_gf_b", "navy", -1796.0, cy, s0 + 56.0, s0 + 64.0, 6.0, 710.0)
        for ly in (cy - 355.0, cy + 355.0):
            f.box(f"{tag}_gf_v", "navy", -1796.0, ly, s0 + 64.0, s0 + 258.0, 6.0, 8.0)
    # flat roof slab with parapet and planted roof boxes
    f.box(f"{tag}_roof", "render", -2250.0, 0.0, s0 + 302.0, s0 + 332.0, 1020.0, 2640.0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_rpar_s", "render", -2250.0, s * 1312.0, s0 + 332.0, s0 + 375.0, 988.0, 16.0)
    f.box(f"{tag}_rpar_b", "render", -2744.0, 0.0, s0 + 332.0, s0 + 375.0, 16.0, 2640.0)
    for ly in (-700.0, 700.0):
        planter_shrub(f, f"{tag}_roofpl", -2300.0, ly, s0 + 332.0)
    # navy back door with a steel handle, proud of the back wall face (lx -2700)
    f.box(f"{tag}_bdoor", "navy", -2704.0, 400.0, s0, s0 + 215.0, 8.0, 110.0)
    f.box(f"{tag}_bhandle", "steel", -2712.0, 445.0, s0 + 100.0, s0 + 108.0, 6.0, 18.0)
    # interior seen through the open bay: stone floor, serving counter, back shelves, pendants
    f.box(f"{tag}_floor", "stonelight", -2244.0, 0.0, s0, s0 + 6.0, 864.0, 2352.0)
    f.box(f"{tag}_counter", "blackmetal", -1950.0, 0.0, s0 + 6.0, s0 + 102.0, 60.0, 1500.0)
    f.box(f"{tag}_ctop", "stonelight", -1950.0, 0.0, s0 + 102.0, s0 + 110.0, 76.0, 1560.0)
    for ly in (-450.0, -150.0, 150.0, 450.0):
        bottle(f, f"{tag}_cbottle", -1950.0, ly, s0 + 110.0, kind=int(abs(ly)) // 150)
    for ly in (-300.0, 0.0, 300.0):
        glass(f, f"{tag}_cglass", -1930.0, ly, s0 + 110.0)
    for z in (s0 + 150.0, s0 + 205.0):
        f.box(f"{tag}_shelf", "stonelight", -2658.0, 0.0, z, z + 6.0, 36.0, 1800.0)
        f.box(f"{tag}_shelfglow", "bulb", -2655.0, 0.0, z - 3.0, z, 30.0, 1760.0)   # warm strip under the shelf
        for j in range(9):
            bottle(f, f"{tag}_shelfbottle", -2658.0, -800.0 + j * 200.0, z + 6.0, kind=j)
    for ly in (-500.0, 500.0):
        f.cyl(f"{tag}_pendrod", "blackmetal", -2050.0, ly, s0 + 235.0, s0 + 302.0, 2.0)
        f.box(f"{tag}_pendbulb", "bulb", -2050.0, ly, s0 + 221.0, s0 + 235.0, 14.0, 14.0)
    # bar stools at the counter on the front apron (clear of the open bay's sightline to the shelves):
    # the real kit bar stool (faces +x at rest) turned to the counter, else engine cylinders
    for ly in (-450.0, 0.0, 450.0):
        if "stool" in KM:
            f.mesh(f"{tag}_stool", "stool", -1650.0, ly, s0, yaw=180.0)
            continue
        f.cyl(f"{tag}_stool_seat", "cream", -1650.0, ly, s0 + 72.0, s0 + 80.0, 21.0)
        f.cyl(f"{tag}_stool_post", "blackmetal", -1650.0, ly, s0 + 8.0, s0 + 72.0, 3.5)
        f.cyl(f"{tag}_stool_foot", "blackmetal", -1650.0, ly, s0, s0 + 8.0, 20.0)
    bump("tasting rooms")


# ------------------------------------------------------------------ one wine terrace site
def build_shell(f, tag, plan):
    """Foundations, the four band platforms, retaining walls with caps, stair aisles, parapets and the
    front glass rail. Returns the four band surfaces (paver tops on the top two bands, cap tops below)."""
    tops = plan["tops"]
    surfaces = [tops[0] + 5.0, tops[1] + 5.0, tops[2], tops[3]]
    zlo = plan["zlo"]
    for k, (lx0, lx1) in enumerate(BAND_EDGES):
        cx = (lx0 + lx1) / 2.0
        depth = lx1 - lx0
        f.box(f"{tag}_found", "stone", cx, 0.0, zlo, tops[k] - 35.0, depth, 2 * LYH)
        f.box(f"{tag}_slab", "concrete", cx, 0.0, tops[k] - 35.0, tops[k] - 5.0, depth, 2 * LYH)
        f.box(f"{tag}_cap", "granite", cx, 0.0, tops[k] - 5.0, tops[k], depth, 2 * LYH)
        if k < 2:   # flagstone pavers with 3 cm joints on the tasting and dining bands, granite accents
            nx = 5
            ny = 19
            for i in range(nx):
                for j in range(ny):
                    mk = "granite" if (i * 3 + j * 5) % 7 == 0 else "stonelight"
                    f.boxc(f"{tag}_paver", mk, lx0 + (i + 0.5) * depth / nx,
                           -LYH + (j + 0.5) * 2 * LYH / ny, tops[k] + 2.5,
                           depth / nx - 3.0, 2 * LYH / ny - 3.0, 5.0)
    # retaining walls at each band boundary, in two runs leaving the stair aisle clear
    for k in range(3):
        boundary = BAND_EDGES[k][1]
        z_hi, z_lo = surfaces[k], surfaces[k + 1]
        for s in (1.0, -1.0):
            lo = AISLE if s > 0 else -LYH
            hi = LYH if s > 0 else -AISLE
            mid = (lo + hi) / 2.0
            # granite base course flush with the wall's uphill face, projecting 8 cm onto the terrace side
            f.box(f"{tag}_retain_base", "granite", boundary + 34.0, mid, z_lo, z_lo + 25.0, 68.0, hi - lo)
            f.box(f"{tag}_retain", "stone", boundary + 30.0, mid, z_lo + 25.0, z_hi - 8.0, 60.0, hi - lo)
            f.box(f"{tag}_retaincap", "limestone", boundary + 30.0, mid, z_hi - 8.0, z_hi + 10.0, 76.0, hi - lo)
        stairs(f, f"{tag}_st{k}", boundary, z_hi, z_lo)
    # white side parapets with stone caps on the dining terrace, stepped at its own level
    s1 = surfaces[1]
    for s in (1.0, -1.0):
        f.box(f"{tag}_par_side", "render", -700.0, s * (LYH - 12.0), s1, s1 + 55.0, 1400.0, 24.0)
        f.box(f"{tag}_parcap_side", "limestone", -700.0, s * (LYH - 12.0), s1 + 55.0, s1 + 63.0, 1400.0, 32.0)
    # back parapet on the top band, flanking the tasting room, with lit gate piers at its inner ends
    s0 = surfaces[0]
    for s in (1.0, -1.0):
        cy = s * 1975.0
        f.box(f"{tag}_par_back", "render", LX0 + 12.0, cy, s0, s0 + 55.0, 24.0, 1450.0)
        f.box(f"{tag}_parcap_back", "limestone", LX0 + 12.0, cy, s0 + 55.0, s0 + 63.0, 32.0, 1450.0)
        f.box(f"{tag}_pier", "stone", -2760.0, s * 1250.0, s0, s0 + 170.0, 60.0, 60.0)
        f.box(f"{tag}_piercap", "bulb", -2760.0, s * 1250.0, s0 + 170.0, s0 + 180.0, 64.0, 64.0)
    # frameless glass rail across the front (downhill) edge of the lowest vine band: a steel shoe on the
    # deck, the pane butted just behind it, slim posts standing on the shoe behind the pane - no two
    # pieces fill the same space
    s3 = surfaces[3]
    rail_lx = LX1 - 80.0
    f.box(f"{tag}_rail_shoe", "steel", rail_lx, 0.0, s3, s3 + 12.0, 20.0, 2 * LYH - 80.0)
    f.box(f"{tag}_rail_glass", "roofglass", rail_lx - 4.0, 0.0, s3 + 12.0, s3 + 108.0, 4.0, 2 * LYH - 80.0)
    n = int((2 * LYH - 80.0) / 200.0)
    for i in range(n + 1):
        ly = -(LYH - 40.0) + i * (2 * LYH - 80.0) / n
        f.box(f"{tag}_rail_post", "steel", rail_lx + 2.0, ly, s3 + 12.0, s3 + 118.0, 8.0, 8.0)
    return surfaces


def build_site(b, tag, plan, name, site_idx):
    """Queue one whole wine terrace (shell, tasting room, barrels, dining terrace and vine rows)."""
    f = Frame(b, plan["x"], plan["y"], plan["yaw"])
    s0, s1, s2, s3 = build_shell(f, tag, plan)
    build_tasting_room(f, tag, s0, name)
    # barrels beside the tasting room: an upright cluster on the left apron, two barrel tables on the right
    for lx in (-2550.0, -2050.0, -1550.0):
        for ly in (1800.0, 2200.0):
            barrel(f, f"{tag}_barrel", lx, ly, s0)
    for lx in (-2300.0, -1800.0):
        barrel(f, f"{tag}_btable", lx, -1900.0, s0, as_table=True)
        bottle(f, f"{tag}_btbottle", lx + 18.0, -1915.0, s0 + 92.0)
        glass(f, f"{tag}_btglass", lx - 20.0, -1880.0, s0 + 92.0, rocks=True)
    # stone dining terrace: two long tables with umbrellas at their ends, two round parasol tables
    for ly in (-1150.0, 1150.0):
        communal_table(f, f"{tag}_long", -950.0, ly, s1)
        for sy in (-300.0, 300.0):
            mk = "cream" if (site_idx + (1 if sy > 0 else 0)) % 2 == 0 else "umbnavy"
            umbrella(f, f"{tag}_umb", -950.0, ly + sy, s1, mk)
    round_table(f, f"{tag}_round", -320.0, 2000.0, s1, "cream" if site_idx % 2 == 0 else "umbnavy")
    round_table(f, f"{tag}_round", -320.0, -2000.0, s1, "umbnavy" if site_idx % 2 == 0 else "cream")
    festoon(f, f"{tag}_fest", [(-1250.0, -2400.0), (-1250.0, 2400.0), (-150.0, 2400.0), (-150.0, -2400.0)], s1)
    # vine rows: two soil strips per lower band, each with its own trellis row
    rng = random.Random(561000 + site_idx * 1000)
    for (s_band, band_c) in ((s2, 700.0), (s3, 2100.0)):
        for off in (-330.0, 330.0):
            row_lx = band_c + off
            # soil strips stop at the central stair path, so the treads never run through a strip
            for s in (1.0, -1.0):
                f.box(f"{tag}_soil", "soil", row_lx, s * (380.0 + (5000.0 / 2.0 - 380.0) / 2.0),
                      s_band, s_band + 8.0, 300.0, 5000.0 / 2.0 - 380.0)
            vine_row(f, f"{tag}_vine", row_lx, s_band + 8.0, rng)
    f.light(f"{tag}_taste_light", -2050.0, 0.0, s0 + 240.0, 1600.0, 2800.0)
    f.light(f"{tag}_dine_light", -700.0, 0.0, s1 + 300.0, 1200.0, 2600.0)
    bump("sites")


# ------------------------------------------------------------------ run
def main():
    load_materials()
    load_real_meshes()
    clear = CC.Clearance(own_prefix=P, log=log)

    removed = 0
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            removed += 1
    log(f"removed {removed} actors with prefix {P}")

    blocks = []
    for d in DISTRICT_ORDER:
        blocks.extend(OP.district_blocks(d))
    log(f"candidates: {len(blocks)} outskirts blocks in districts {', '.join(DISTRICT_ORDER)} "
        f"(hillside excluded: jobs 117/280 already built its vineyards)")

    b = Batch()
    built = 0
    tried = 0
    for block in blocks:
        if built >= MAXB:
            break
        tried += 1
        plan = evaluate(clear, block)
        if plan is None:
            continue
        tag = f"s{built:02d}_"
        name = NAMES[built % len(NAMES)]
        corners = [rel(plan["x"], plan["y"], plan["yaw"], lx, ly)
                   for lx in (LX0, LX1) for ly in (-LYH, LYH)]
        x0 = min(c[0] for c in corners)
        x1 = max(c[0] for c in corners)
        y0 = min(c[1] for c in corners)
        y1 = max(c[1] for c in corners)
        z0 = plan["zlo"]
        z1 = max(plan["tops"]) + 950.0
        if not clear.is_clear(x0, x1, y0, y1, z0, z1, 50.0, what=f"{tag} {name} wine terrace ({block})"):
            continue
        build_site(b, tag, plan, name, built)
        clear.claim(x0, x1, y0, y1, z0, z1)
        built += 1
        tops_s = "/".join("{:.0f}".format(t) for t in plan["tops"])
        drops_s = "/".join("{:.0f}".format(plan["tops"][k] - plan["tops"][k + 1]) for k in range(3))
        log(f"built {name} on block {block} at ({plan['x']:.0f}, {plan['y']:.0f}) facing {plan['yaw']:.0f} deg "
            f"(band tops {tops_s}, drops {drops_s} cm)")
    log(f"search: {tried} blocks tried, {built} wine terrace(s) built")

    b.flush()
    log(f"done: {built} wine terraces, {COUNT}")
    if not built:
        log("WARNING: no outskirts slope passed every check this run; nothing was built")


try:
    main()
except Exception:
    log("ERROR")
    log(traceback.format_exc())
with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print("PAR_WINE_TERRACES DONE")
