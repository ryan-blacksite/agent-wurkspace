"""park_r2_gardens: parking fix job 311 for r2_gardens.py, the Garden District (job 115 of the office swarm).

SWARM.md job table, row 311, word for word:
"Parking fix on r2_gardens.py (base: main): replace the standalone garage with a hangout plaza; see Parking"

SWARM.md, "Parking, beaches and channel mansions (300-324)", word for word:
"- **311 `park_r2_gardens`** (`r2_gardens.py`): **Replace it:** the `parking` block gets a hangout plaza (the script's park builder plus seating clusters, a cafe or bar kiosk, shade and lights, utopia rule), no garage."

Base: main (this file starts as r2_gardens.py on main, same label prefix gdnx_ and folder City/Ring2/Gardens;
Bridget moves it over r2_gardens.py, the way the earlier fix and pass jobs for this district were merged). Nothing
else in the quarter changes: every other builder, the lot assignment and the names are r2_gardens.py's, untouched.
Only the parking use changes:

- The 4-5 deck standalone garage is gone: no garage(), no parked garage cars, no car meshes. The `parking` block
  now builds a garden hangout plaza from the script's own kit: a paved terrace with a stone fountain at its heart,
  quadrant hedge and flower beds with specimen trees, bench and bistro seating clusters with market umbrellas, a
  planted pergola with string lights over two of the tables, a glass cafe and wine kiosk with a counter, stools,
  shelves, awnings and a lit invented name, garden lamps and bollards, and an entry sign. Utopia rule: every seat
  faces planting, water or people, and the kiosk is somewhere you would sit and talk, not a set piece.
- garage() is replaced by build_plaza(); car(), the CAR_* mesh paths and the car-only material keys (paints, trim,
  plate, rims, car glass, tyres, lamps, line_white) are removed with it. Every other material key still loads an
  existing asset, none created.

fix_r2_gardens: fix job 138, the review findings in r2_gardens.py (Garden District, job 115). Base: main (kept).

SWARM.md, fix job 138, word for word:
"138 `fix_r2_gardens` (`r2_gardens.py`): (a) heaters, herb boxes and the parterre fountain add `f.oz` to a world
height from `spot_ok()`, so they sink a whole site height: subtract `f.oz` or use a ground-level frame. (b) apartment
slabs swap `dt` and `wt`: pass `dt + 70` as x and `wt + 70` as y. (c) towers have no roof slab under the roof garden:
add a roof deck at `top` with the top tier's footprint."

What changed in this copy (same prefix gdnx_, same folder City/Ring2/Gardens, additions only):
- (a) the terrace heaters, the herb boxes with their herbs, and the parterre fountain now subtract f.oz from the
  world ground height spot_ok() returns, so they stand on the ground instead of a whole plinth height low.
- (b) the apartment tier slabs pass dt + 70 as x and wt + 70 as y.
- (c) the apartments get a roof deck slab at `top` over the top tier's footprint, under the roof garden.
- Found in the same bug pass, same root cause (in build_apartments dt is the x extent, wt the y extent): the
  planted terrace ring radius, the roof pergola's width and depth, and the roof planter ring used wt where x is
  meant; they use dt on x now. In potting_house, the glass faces and the door sat at D/2 on the x faces of a
  W x D base; they sit on W/2 / D/2 now.

Dec 13 photoreal pass (job 172 `pass_r2_gardens`, same prefix `gdnx_`, same folder `City/Ring2/Gardens`, edits
this script in place: real meshes instead of engine cubes, real thickness and materials, lit glass, no browns,
no people). Nothing moves except the two plainly-wrong spots logged below; every footprint, height and top is
unchanged. What changed: the garage cars are the Traffic kit's real meshes now (body/glass/trim shells at unit
scale with paint materials, wheels with rims, lit head/tail lamps, number plates; sedans and SUVs) instead of
box-built saloon boxes; the conservatory gets a warm interior light so its glazed drum and dome read lit at
night like the restaurant and market; the terrace-apartment name sign moves out to 8 cm proud of the lobby face
(it was buried inside the solid lobby box, invisible); the botanical pond's lily pads float on the water top +
0.5 cm (they sat inside the opaque water); the flower-bed soil drops a hair below the curb top (two up-faces
coplanar); the bench back posts run a cm into the seat. Palette check: whites, pale stone, greys, black metal,
glass and flower colours only; bench slats already map to brushed metal, bark and soil read dark neutral, no
brown facades, awnings or furniture. Batch/Frame grow a mesh() helper that instances any project mesh.

Dec 13 fix pass (job 178 `fix_pass_r2_gardens`, same prefix `gdnx_`, same folder, edits this script in place).
SWARM.md's finding, word for word: "The garage cars' lamp tuples use the lamp height as its z, so sedan and SUV
lamps float below the body (body starts at 22/26 cm). Use r2_traffic.py's lamp centres (sedan 62/64 cm, SUV
72/76 cm) and convert centre and height to bottom and top." The head/tail tuples now carry the lamp centre from
r2_traffic.py's KINDS as their third value, and car() converts centre and height to bottom and top, so each lamp
is centred on the body's lamp line instead of hanging at z 8-16 under it. Nothing else moves.

Everything below is r2_gardens.py's own docstring, kept word for word except the run line.

r2_gardens: The Garden District, ring 2 west of the city (job 115 of the office swarm).

SWARM.md job table, row 115, word for word:
"The Garden District: a glass conservatory, garden restaurants, botanical parks, terrace apartments, a flower market"

SWARM.md, "Ring 2: new districts (112-118)", the intro that binds this job, word for word:
"The city's second ring, laid out in `outskirts_plan.py` (`COLS_RING2`, `ROWS_RING2`, `RING2_AVENUES`,
`RING2_CROSS_STREETS`, `DISTRICTS_RING2`) with themes in `district_plan.THEMES` and centres in `district_plan.DISTRICTS`.
Nobody has checked that the landscape reaches all of ring 2: where `clear.ground(x, y)` finds nothing, or only water,
skip that spot and log it. Every other rule of 34-39 holds: follow the ground, plinths from the lowest ground, `SLOPE_*`,
`EDGE_KEEP`, `outskirts_plan.seed(block)`, additions only, no people, no real brands, invented names."

and the Garden District's line, word for word:
"- **115 The Garden District (`gardens`):** a big glass conservatory dome, garden restaurants in glass pavilions,
botanical parks with paths, ponds and dense planting, terrace apartments with planted balconies, a covered flower
market."

Ryan (Dec 12, SWARM.md): "tomorrow when I wake up I want to see a whole bunch of new fucking districts in this city
looking good."

What it builds (label prefix gdnx_, folder City/Ring2/Gardens; engine shapes and existing materials only, no new
assets). The blocks are district_plan.theme_blocks("gardens") (H-S1..H-S6 and I-S1..I-S6, ring 2 west, south half), and
each one gets a use from district_plan.THEMES["gardens"] (whole blocks by share, every use at least one, placed with
outskirts_plan.seed):
  conservatory: a Victorian glasshouse in the middle of its grounds: a stone drum with a glazed drum, a ribbed glass
      dome and lantern, two glazed wings with pitched glass roofs, a stone entrance portal with steps, planted beds
      inside (visible through the glass), and a parterre garden outside with hedges, flower beds, a fountain, benches
      and a sign.
  garden_restaurant: a glass pavilion restaurant: a lit interior (bar, tables, pendants), black-framed glass walls on a
      white stone base, a planted pergola terrace with bistro tables, string lights, heaters and a host stand, herb
      boxes, and an invented name on the fascia.
  botanical_park: a designed park: a central paved circle with a glass gazebo, four walks to the streets, four
      quadrant beds with dense planting (trees of several species, clipped hedges, flower borders), an oval pond with
      a stone rim, reeds, lily pads and a jet, benches, garden lamps, gate piers and a small glass potting house.
  terrace_apartments: a stepped residential tower: a lit double-height lobby, four planted terraces stepping back as
      they rise, glass curtains with mullions, white stone slab edges and piers, a planted balcony on every floor and
      a roof garden with a pergola.
  flower_market: a covered market hall: white steel columns, a gabled glass roof on trusses, two rows of flower stalls
      with counters, buckets of flowers, shelves of pots and striped awnings, a paved aisle and a lit name.
  plaza: a garden hangout plaza where the standalone garage stood (job 311): a paved terrace with a
      stone fountain, quadrant hedge and flower beds with specimen trees, bench and bistro seating clusters with
      umbrellas, a planted pergola with string lights, a glass cafe and wine kiosk with a lit name, garden lamps,
      bollards and an entry sign. No garage, no parked cars.

Every block's 15 m band to the block line gets ground-following paving out to job 112's sidewalk, street trees,
flower planters, benches, garden bollards and planter beds, and every building gets its plinth from the lowest ground
under it. All names are invented.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with gdnx_, and nothing else. It never
  moves, hides or deletes anything it did not make. Its "Removes" is nothing.
- Every footprint is checked with city_clear.Clearance before anything is placed and claimed after. A spot with no
  ground, only water, too steep a lot, or something in the way is skipped and logged.
- Every building sits on a stone plinth from under the lowest ground of its footprint to a base above the highest, so
  nothing floats or sinks; every small part stands on the ground traced under it.
- Buildings stay EDGE_KEEP inside the block line; band pieces stay LINE_KEEP inside it.
- A block whose builder fails is logged with its traceback and its partial pieces are dropped.
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part, mesh and material).

Run in the live editor (PC session only, after job 112 ring2_roads):
    py "Scripts/park_r2_gardens.py"
Log: park_r2_gardens.txt next to this script.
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
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

P = "gdnx_"
FOLDER = "City/Ring2/Gardens"
THEME = "gardens"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
TR = "/Game/City/Traffic/"
PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
RB = "/Game/City/RealBuildings/"
RT = "/Game/City/Rooftops/"
SG = "/Game/City/Signage/"
# Existing materials only, first choice first. A key with no loadable path stops the run before anything is destroyed.
MATS = {
    "stone_white": [SF + "MI_SF_PaleStone", PLZ + "M_PLZ_White"],
    "stone_cream": [SF + "MI_SF_StoneLight", SF + "MI_SF_PaleStone"],
    "stone_trim": [SF + "MI_SF_PaleStone", PLZ + "M_PLZ_White"],
    "white_trim": [PLZ + "M_PLZ_White", SF + "MI_SF_PaleStone"],
    "plinth": [SF + "MI_SF_Stone", PLZ + "M_PLZ_Stone"],
    "plinth_cap": [RB + "M_RB_PathGranite", SF + "MI_SF_Stone"],
    "marble": [SF + "MI_SF_PaleStone", PLZ + "M_PLZ_White"],
    "black_marble": ["/Game/Materials/Exterior/M_Ext_BlackMarble", SF + "MI_SF_BlackStone"],
    "stone_dark": [PLZ + "M_PLZ_StoneDark", SF + "MI_SF_BlackStone"],
    "concrete": [PLZ + "M_PLZ_Concrete", RT + "M_Roof_Concrete"],
    "glass": [SF + "MI_SF_Glass"],
    "glass_house": [RB + "M_RB_LobbyGlass", SF + "MI_SF_Glass"],
    "shop_glass": [SF + "MI_SF_Glass"],
    "rail_glass": [SF + "MI_SF_Glass"],
    "window_lit": [SF + "MI_SF_Panel_upper", "/Game/City/Shops/M_SHOP_WarmGlass"],
    "window_dim": [SF + "MI_SF_DimCurtain", SF + "MI_SF_DimBlinds"],
    "window_dark": [RT + "M_Roof_Glass", SF + "MI_SF_GlassUpper"],
    "mullion": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "mullion_light": [RB + "M_RB_LightMetal", LX + "M_Lifex_BrushedSteel"],
    "white_metal": [RB + "M_RB_LightMetal", LX + "M_Lifex_BrushedSteel"],
    "spandrel": [SF + "MI_SF_BlackStone", RT + "M_Roof_Glass"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "roof": ["/Game/Materials/Tower/M_Roof_Membrane", RT + "M_Roof_Grey"],
    "roof_metal": [RT + "M_Roof_Metal", RB + "M_RB_LightMetal"],
    "grille": ["/Game/Materials/Tower/M_Roof_Grille", RT + "M_Roof_Metal"],
    "awning_stripe": [LX + "M_Lifex_AwningTeal", SF + "MI_SF_AwningCream"],
    "awning_cream": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "awning_sage": [LX + "M_Lifex_UmbSage", SF + "MI_SF_AwningCream"],
    "umbrella": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "pavers": [LX + "M_Lifex_PaverField", RB + "M_RB_Pavers"],
    "pavers_light": [PD + "MI_ParkX_Pave", LX + "M_Lifex_PaverField"],
    "path": [PD + "MI_ParkX_Pave", LX + "M_Lifex_PaverBorder"],
    "lawn": [PD + "MI_ParkX_Grass", "/Game/Bay/MI_Bay_Lawn"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": [PD + "MI_ParkX_Leaf_lime", PD + "MI_ParkX_Leaf_plane"],
    "bloom": [PD + "M_ParkX_Bloom", LX + "M_Lifex_FlowerWhite"],
    "box_leaf": [PD + "MI_ParkX_Leaf_shrub_a", PD + "M_ParkX_HedgeCore"],
    "hedge": [PD + "MI_ParkX_Leaf_shrub_b", PD + "MI_ParkX_Leaf_shrub_a"],
    "bark": [LX + "MI_Lifex_BarkDark", PD + "MI_ParkX_BarkDark"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "bench_wood": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "table_top": [SF + "MI_SF_PaleStone", PLZ + "M_PLZ_White"],
    "chair": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "water": [PLZ + "M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "jet": [PLZ + "M_PLZ_Jet"],
    "soffit_glow": ["/Game/Materials/Exterior/M_Ext_WarmDownlight", RB + "M_RB_DownlightDim"],
    "crown_glow": [SG + "M_SGN_GlowWhite", RB + "M_RB_DownlightDim"],
    "glow_warm": [SG + "M_SGN_GlowWarm", SG + "M_SGN_GlowWhite"],
    "lantern": [RB + "M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "aviation": [RT + "M_Roof_RedLight"],
    "interior_warm": [SF + "MI_SF_Panel_restaurant", SF + "MI_SF_Panel_upper"],
    "interior_floor": [RB + "M_RB_PathGranite", SF + "MI_SF_Paving"],
}

# Invented names only (never a real business). Signs take them in order, per run.
NAMES = {
    "conservatory": ["The Glass Arbor", "Verdant Hall", "The Crystal Palm House", "Fernbank Conservatory"],
    "restaurant": ["The Garden Table", "Petal & Thyme", "The Greenhouse Room", "Vine & Vellum",
                   "The Orchard Terrace", "Moss & Marigold", "The Potting Shed", "Laurel & Fig"],
    "market": ["The Petal Market", "Blossom Hall", "The Flower Court", "Stem & Stone Market"],
    "apartments": ["The Terrace Gardens", "Parterre House", "The Botanist Residences", "Green Court",
                   "The Espalier", "Herbarium Tower"],
    "cafe": ["The Morning Bloom", "Cafe Fern", "The Palm Cup", "Ivy & Oat"],
}
NAME_STEMS = ["Aldergrove", "Bramblewood", "Cedarwick", "Dunmore", "Elmsworth", "Fernhollow", "Gable", "Hazelford",
              "Ivybridge", "Juniper", "Kestrelwood", "Larkspur", "Mossbank", "Nettlefold", "Orchard", "Parterre",
              "Quince", "Rosewood", "Sagefield", "Thistle", "Umberleigh", "Verdant", "Willowmere", "Yarrow"]
NAME_PATTERNS = {
    "conservatory": ["The {s} Glasshouse", "{s} Conservatory", "The {s} Palm House"],
    "restaurant": ["The {s} Table", "{s} & {t}", "The {s} Garden", "{s} Terrace"],
    "market": ["The {s} Market", "{s} Flower Hall"],
    "apartments": ["The {s} Residences", "{s} Court", "One {s} Park"],
    "cafe": ["Cafe {s}", "The {s} Cup", "{s} & {t} Coffee"],
}

# ================================================================== shared district kit (same in out_north/out_south/out_west)
LOG = []
COUNT = {}
SKIPPED = []
M = {}            # material key -> loaded existing material (load_materials)
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

RIM = 150.0            # a plinth runs this far past its footprint on every side (cm)
Z_STEP = 20.0          # a plinth top sits this far above the highest ground under it (cm)
PLINTH_BELOW = 100.0   # a plinth starts this far under the lowest ground, so nothing floats (cm)
LINE_KEEP = 60.0       # forecourt pieces stay this far inside the block line (job 112's base course ends on the line)
PAVE_KEEP = 3.0        # the band paving's outer edge stays this far inside the block line, meeting job 112's sidewalk
WATER_TOL = 5.0        # ground this close to the bay's water height is water, not land


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. A key with nothing loadable stops the run before anything is
    destroyed (RULES checklist item 8)."""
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
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glow", "lit", "water", "jet", "lens", "neon", "screen", "glass")   # material keys that never cast shadows


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights that go with them.
    flush() makes one ISM actor per queue. A block builds into its own Batch, merged only if it succeeds."""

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

    def mesh(self, label, mesh_path, mk, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
        """An instance of a real project mesh (a car body, a wheel): sx/sy/sz are raw scales (the mesh's own
        size times the scale), unlike box/cyl which take centimetres."""
        if mesh_path is None:
            return
        self._put(label, mesh_path, mk, xform(x, y, z, yaw, pitch, roll, sx, sy, sz))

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


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (the facade's outward normal)."""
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
    a.set_actor_label(P + label)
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
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward, ly left, z up from oz. Parts take z0..z1 (bottom and top) unless named *c."""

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

    def cone(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def mesh(self, label, mesh_path, mk, lx, ly, zc, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
        """An instance of a real project mesh at a local spot, turned with the frame."""
        x, y = self.world(lx, ly)
        self.b.mesh(label, mesh_path, mk, x, y, self.oz + zc, self.yaw + yaw, pitch, roll, sx, sy, sz)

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


# ------------------------------------------------------------------ ground, lots, plinths
def land(clear, x, y, z_top=60000.0):
    """Top z of the land at x, y: clear.ground, but None over water (ring 2 has not all been checked for land)."""
    z = clear.ground(x, y, z_top)
    if z is None or abs(z - CP.WATER_Z) <= WATER_TOL:
        return None
    return z


def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def sample_ground(clear, cx, cy, w, d, yaw=0.0, n=5):
    """(lowest, highest) ground over an n x n grid across a w x d rectangle, or None if any sample has no land."""
    zs = []
    for i in range(n):
        for j in range(n):
            x, y = rel(cx, cy, yaw, (i / (n - 1.0) - 0.5) * w, (j / (n - 1.0) - 0.5) * d)
            z = land(clear, x, y)
            if z is None:
                return None
            zs.append(z)
    return min(zs), max(zs)


def find_lot(clear, spots, w, d, h, yaw, what, slope=None):
    """The first of spots (x, y) where a w x d footprint (turned yaw) and its plinth rim stand on ground that varies
    by no more than slope (OP.SLOPE_BUILD) and nothing is in the way up to h above the base. None (logged) if none."""
    slope = OP.SLOPE_BUILD if slope is None else slope
    reasons = {}
    for cx, cy in spots:
        gs = sample_ground(clear, cx, cy, w + 2 * RIM, d + 2 * RIM, yaw)
        if gs is None:
            why = "no land"
        elif gs[1] - gs[0] > slope:
            why = f"ground varies more than {slope:.0f} cm"
        else:
            mn, mx = gs
            base = mx + Z_STEP
            x0, x1, y0, y1 = rect_bounds(cx, cy, w + 2 * RIM, d + 2 * RIM, yaw)
            why = clear.blocked_by(x0, x1, y0, y1, mn - PLINTH_BELOW, base + h)
            if why is None:
                return {"cx": cx, "cy": cy, "mn": mn, "mx": mx, "base": base, "w": w, "d": d, "h": h, "yaw": yaw}
            why = f"blocked by {why}"
        reasons[why] = reasons.get(why, 0) + 1
    detail = "; ".join(f"{k} ({v} spots)" for k, v in sorted(reasons.items())) or "no spot"
    log(f"skip {what}: {detail}")
    return None


def claim_site(clear, s, margin=0.0):
    x0, x1, y0, y1 = rect_bounds(s["cx"], s["cy"], s["w"] + 2 * (RIM + margin), s["d"] + 2 * (RIM + margin), s["yaw"])
    clear.claim(x0, x1, y0, y1, s["mn"] - PLINTH_BELOW, s["base"] + s["h"])


def site_frame(b, s):
    return Frame(b, s["cx"], s["cy"], s["base"], s["yaw"])


def plinth(f, s, mk="plinth", cap="plinth_cap"):
    """A stone plinth from under the lowest ground up to the base, with a 6 cm proud cap course on top."""
    w, d = s["w"] + 2 * RIM, s["d"] + 2 * RIM
    f.box("plinth", mk, 0.0, 0.0, s["mn"] - PLINTH_BELOW - s["base"], -6.0, w, d)
    f.box("plinth_cap", cap, 0.0, 0.0, -6.0, 0.5, w + 8.0, d + 8.0)


def steps_down(f, clear, s, side_y, width, lx=0.0, what="steps"):
    """Steps from the plinth edge at local y = side_y (the -y or +y face) down to the ground in front, when the
    base stands more than 25 cm above it. Treads 34 cm, risers up to 17 cm."""
    sgn = -1.0 if side_y < 0 else 1.0
    edge = sgn * (s["d"] / 2.0 + RIM)
    x, y = f.world(lx, edge + sgn * 120.0)
    gz = land(clear, x, y)
    if gz is None:
        return 0
    drop = s["base"] - gz
    if drop < 25.0:
        return 0
    n = int(math.ceil(drop / 17.0))
    if n > 24:
        log(f"  {what}: ground falls {drop:.0f} cm in front; steps capped at 24")
        n = 24
    rise = drop / n
    run = 34.0 * (n - 1)
    if run < 34.0:
        return 0
    x0, x1, y0, y1 = rect_bounds(*f.world(lx, edge + sgn * (run / 2.0 + 2.0)), width + 40.0, run - 4.0, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, gz - 30.0, s["base"], margin=0.0, what=what):
        return 0
    for k in range(n - 1):                    # tread k stands (k + 1) risers below the base; the last one is the ground
        ly = edge + sgn * (34.0 * k + 17.0)
        f.box("step", "plinth_cap", lx, ly, gz - s["base"] - 30.0, -rise * (k + 1), width, 34.0)
    for sx in (-1.0, 1.0):                    # cheek walls
        f.box("step_cheek", "plinth", lx + sx * (width / 2.0 + 20.0), edge + sgn * run / 2.0, gz - s["base"] - 30.0,
              8.0, 40.0, run)
    clear.claim(x0, x1, y0, y1, gz - 30.0, s["base"])
    bump("step flights")
    return n


# ------------------------------------------------------------------ small garden parts
def garden_tree(f, rng, lx, ly, z0, h, kind="round", grate=False):
    """A garden tree: a tapering trunk with a root flare and limbs, and a layered crown of overlapping leaf masses.
    kind: round (broad), column (tall narrow), bloom (flowering), pine (conical)."""
    r0 = 11.0 + h / 130.0
    f.cyl("tree_trunk", "bark", lx, ly, z0 - 20.0, z0 + h * 0.14, r0 * 1.35)
    f.cyl("tree_trunk", "bark", lx, ly, z0 + h * 0.12, z0 + h * 0.34, r0)
    f.cyl("tree_trunk", "bark", lx, ly, z0 + h * 0.32, z0 + h * 0.52, r0 * 0.68)
    for k in range(5):
        a = k * 72.0 + rng.uniform(-20.0, 20.0)
        ln = h * rng.uniform(0.24, 0.34)
        dx, dy = rel(0.0, 0.0, a, ln * 0.35, 0.0)
        f.rod("tree_limb", "bark", lx + dx, ly + dy, z0 + h * rng.uniform(0.42, 0.54), ln, r0 * 0.34,
              yaw=a, pitch=-50.0 + rng.uniform(-10.0, 10.0))
    if kind == "column":
        for i in range(15):
            zc = z0 + h * rng.uniform(0.45, 0.97)
            rr = h * 0.115 * rng.uniform(0.55, 1.0)
            f.ell("tree_crown", rng.choice(("leaf", "leaf2")), lx + rng.uniform(-16.0, 16.0),
                  ly + rng.uniform(-16.0, 16.0), zc, rr, rr, rr * 1.45, yaw=rng.uniform(0.0, 360.0))
    elif kind == "pine":
        for i in range(7):
            t = i / 6.0
            f.cone("tree_crown", "leaf" if i % 2 else "leaf2", lx, ly, z0 + h * (0.26 + 0.56 * t),
                   z0 + h * (0.44 + 0.66 * t), h * 0.24 * (1.0 - t * 0.78))
    elif kind == "bloom":
        for i in range(16):
            a = rng.uniform(0.0, 360.0)
            rr = rng.uniform(0.12, 0.62) * h * 0.30
            dx, dy = rel(0.0, 0.0, a, rr, 0.0)
            zc = z0 + h * rng.uniform(0.58, 0.95)
            sc = h * 0.085 * rng.uniform(0.8, 1.3)
            f.ell("tree_crown", "leaf2", lx + dx, ly + dy, zc, sc, sc, sc * 0.85, yaw=a)
            if i % 2 == 0:
                f.ell("tree_bloom", rng.choice(("bloom", "flower_white")), lx + dx + rng.uniform(-10.0, 10.0),
                      ly + dy + rng.uniform(-10.0, 10.0), zc + sc * 0.6, sc * 0.6, sc * 0.6, sc * 0.5)
        f.ell("tree_crown", "leaf2", lx, ly, z0 + h * 0.78, h * 0.11, h * 0.11, h * 0.09)
    else:
        crown = h * 0.30
        for i in range(18):
            a = rng.uniform(0.0, 360.0)
            rr = rng.uniform(0.06, 0.68) * crown
            dx, dy = rel(0.0, 0.0, a, rr, 0.0)
            t = rng.uniform(0.55, 0.97)
            zc = z0 + h * t
            sc = crown * rng.uniform(0.30, 0.52) * (1.0 - 0.35 * t)
            f.ell("tree_crown", rng.choice(("leaf", "leaf2")), lx + dx, ly + dy, zc, sc,
                  sc * rng.uniform(0.85, 1.1), sc * 0.70, yaw=a)
        f.ell("tree_crown", "leaf2", lx, ly, z0 + h * 0.82, crown * 0.45, crown * 0.45, crown * 0.35)
    if grate:
        f.cyl("tree_grate", "dark_metal", lx, ly, z0 - 2.0, z0 + 2.0, 80.0)
    bump("trees")


def shrub_clump(f, rng, lx, ly, z0, s=40.0, mk="box_leaf"):
    """A low garden shrub: three overlapping clipped masses."""
    for k in range(3):
        f.ell("shrub", mk, lx + rng.uniform(-8.0, 8.0), ly + rng.uniform(-8.0, 8.0), z0 + s * 0.45,
              s * rng.uniform(0.7, 1.0), s * rng.uniform(0.7, 1.0), s * 0.55)
    bump("shrubs")


def hedge_run(f, rng, lx, ly, z0, length, width=70.0, height=85.0, yaw=0.0):
    """A clipped hedge: a solid body with a softly rounded top row."""
    hf = f.sub(lx, ly, yaw, z0)
    hf.box("hedge_body", "hedge", 0.0, 0.0, -5.0, height, length, width)
    n = max(2, int(length / 60.0))
    for i in range(n):
        u = -length / 2.0 + 30.0 + (length - 60.0) * i / max(1, n - 1)
        hf.ell("hedge_top", "hedge", u, rng.uniform(-3.0, 3.0), height, 32.0, width * 0.60, width * 0.32)
    bump("hedges")


def flower_bed(f, rng, lx, ly, z0, length, width, yaw=0.0):
    """A low stone-edged flower bed: curb, soil, shrubs and drifts of white, red, gold and blooming flowers."""
    bf = f.sub(lx, ly, yaw, z0)
    bf.box("bed_curb", "planter", 0.0, 0.0, -5.0, 40.0, length, width)
    bf.box("bed_soil", "soil", 0.0, 0.0, 30.0, 39.0, length - 16.0, width - 16.0)   # a hair below the curb top
    n = max(3, int(length / 55.0))
    for i in range(n):
        u = -length / 2.0 + 28.0 + (length - 56.0) * i / max(1, n - 1)
        bf.ell("bed_shrub", "box_leaf", u, rng.uniform(-width * 0.2, width * 0.2), 60.0, 24.0, 22.0, 18.0)
        for _ in range(3):
            bf.ell("bed_flower", rng.choice(("flower_white", "flower_red", "flower_gold", "bloom")),
                   u + rng.uniform(-16.0, 16.0), rng.uniform(-width * 0.28, width * 0.28),
                   rng.uniform(55.0, 72.0), 9.0, 8.0, 7.0)
    bump("flower beds")


def topiary(f, lx, ly, z0, kind=0, size=1.0):
    """A carved stone planter (plinth, body, lip) with a clipped box topiary: a ball, a cone or a two-ball stack."""
    s = 80.0 * size
    f.box("planter_base", "planter", lx, ly, z0 - 2.0, z0 + 12.0, s + 16.0, s + 16.0)
    f.box("planter_body", "planter", lx, ly, z0 + 12.0, z0 + 72.0 * size, s, s)
    f.box("planter_lip", "planter", lx, ly, z0 + 72.0 * size, z0 + 82.0 * size, s + 12.0, s + 12.0)
    f.box("planter_soil", "soil", lx, ly, z0 + 76.0 * size, z0 + 80.0 * size, s - 4.0, s - 4.0)
    top = z0 + 80.0 * size
    if kind == 0:
        f.ell("topiary", "box_leaf", lx, ly, top + 48.0 * size, 50.0 * size, 50.0 * size, 50.0 * size)
    elif kind == 1:
        f.cone("topiary", "box_leaf", lx, ly, top - 5.0, top + 150.0 * size, 42.0 * size)
    else:
        f.cyl("topiary_stem", "bark", lx, ly, top - 5.0, top + 70.0 * size, 3.0)
        f.ell("topiary", "box_leaf", lx, ly, top + 40.0 * size, 34.0 * size, 34.0 * size, 34.0 * size)
        f.ell("topiary", "box_leaf", lx, ly, top + 115.0 * size, 26.0 * size, 26.0 * size, 26.0 * size)
    bump("topiaries")


def planter_bed(f, rng, lx, ly, z0, length, width, flowers="flower_white"):
    """A long low stone planter with clipped shrubs and a flower edge."""
    f.box("bed_wall", "planter", lx, ly, z0 - 2.0, z0 + 45.0, length, width)
    f.box("bed_soil", "soil", lx, ly, z0 + 40.0, z0 + 44.0, length - 16.0, width - 16.0)
    n = max(2, int(length / 70.0))
    for i in range(n):
        x = lx - length / 2.0 + 35.0 + (length - 70.0) * i / max(1, n - 1)
        f.ell("bed_shrub", "box_leaf", x, ly + rng.uniform(-8.0, 8.0), z0 + 72.0, 38.0, width * 0.36, 34.0)
        if i % 2 == 0:
            f.ell("bed_flower", flowers, x + 18.0, ly - width * 0.32, z0 + 50.0, 14.0, 12.0, 8.0)
    bump("planter beds")


def bench(f, lx, ly, z0, yaw):
    """A park bench, 1.8 m: three seat slats, two back slats, cast end frames. It faces local -x of its turn."""
    bf = f.sub(lx, ly, yaw, z0)
    for k in range(3):
        bf.box("bench_slat", "bench_wood", -18.0 + k * 14.0, 0.0, 42.0, 46.0, 11.0, 180.0)
    for k in range(2):
        bf.box("bench_slat", "bench_wood", 22.0 + k * 2.0, 0.0, 58.0 + k * 16.0, 68.0 + k * 16.0, 3.0, 180.0)
    for sy in (-80.0, 80.0):
        bf.box("bench_frame", "black", 0.0, sy, 0.0, 46.0, 46.0, 6.0)
        bf.box("bench_frame", "black", 24.0, sy, 45.0, 86.0, 5.0, 6.0)   # a cm into the seat, never floating
    bump("benches")


def lamp_post(f, lx, ly, z0, h=420.0):
    """A classic black lamp post: a stepped base, a fluted pole, a lantern with a warm glass and a cap."""
    f.cyl("lamp_base", "black", lx, ly, z0 - 2.0, z0 + 40.0, 16.0)
    f.cyl("lamp_base", "black", lx, ly, z0 + 40.0, z0 + 60.0, 11.0)
    f.cyl("lamp_pole", "black", lx, ly, z0 + 58.0, z0 + h - 50.0, 6.0)
    f.cyl("lamp_collar", "brass", lx, ly, z0 + h - 52.0, z0 + h - 44.0, 8.0)
    f.box("lamp_lantern", "lantern", lx, ly, z0 + h - 44.0, z0 + h + 16.0, 30.0, 30.0)
    f.cone("lamp_cap", "black", lx, ly, z0 + h + 14.0, z0 + h + 44.0, 26.0)
    bump("lamps")


def garden_bollard(f, lx, ly, z0):
    """A low garden light bollard: dark body, a glowing band under an overhanging cap."""
    f.cyl("bollard_base", "dark_metal", lx, ly, z0 - 2.0, z0 + 4.0, 11.0)
    f.cyl("bollard_body", "dark_metal", lx, ly, z0 + 2.0, z0 + 76.0, 7.5)
    f.cyl("bollard_glow", "glow_warm", lx, ly, z0 + 74.0, z0 + 82.0, 6.8)
    f.cyl("bollard_cap", "dark_metal", lx, ly, z0 + 81.0, z0 + 86.0, 9.0)
    bump("bollards")


def bistro_set(f, rng, lx, ly, z0, umbrella="umbrella", chairs=2):
    """A round cafe table with bistro chairs facing it and, if umbrella, a square market umbrella over it."""
    f.cyl("cafe_top", "table_top", lx, ly, z0 + 72.0, z0 + 75.0, 36.0)
    f.cyl("cafe_stem", "black", lx, ly, z0, z0 + 72.0, 3.0)
    f.cyl("cafe_foot", "black", lx, ly, z0 - 1.0, z0 + 2.0, 24.0)
    for k in range(chairs):
        a = k * 360.0 / chairs + rng.uniform(-10.0, 10.0)
        cf = f.sub(*rel(lx, ly, a, 62.0, 0.0), yaw=a + 180.0, z=z0)   # each chair faces the table
        cf.box("chair_seat", "chair", 0.0, 0.0, 44.0, 48.0, 42.0, 42.0)
        cf.box("chair_back", "chair", -20.0, 0.0, 48.0, 88.0, 3.0, 40.0)
        for dx, dy in ((-18.0, -18.0), (-18.0, 18.0), (18.0, -18.0), (18.0, 18.0)):
            cf.box("chair_leg", "black", dx, dy, 0.0, 44.0, 2.5, 2.5)
    if umbrella:
        f.cyl("umb_pole", "black", lx, ly, z0 + 75.0, z0 + 255.0, 2.5)
        for k in range(4):
            a = k * 90.0
            cx, cy = rel(lx, ly, a, 70.0, 0.0)
            f.boxc("umb_panel", umbrella, cx, cy, z0 + 238.0, 150.0, 210.0, 2.0, yaw=a, pitch=-14.0)
        f.cyl("umb_finial", "black", lx, ly, z0 + 250.0, z0 + 266.0, 4.0)
    bump("cafe tables")


def canopy(f, lx, ly, z, depth, width, posts=True, edge="brass", yaw=0.0, soffit="soffit_glow", post_z0=0.0):
    """A flat entrance canopy reaching out along local -y of yaw: a thin slab with a lit soffit and a metal fascia,
    on two slim posts at its front corners (posts start at local z post_z0, the ground under them)."""
    cf = f.sub(lx, ly, yaw)
    cf.box("canopy", "black", 0.0, -depth / 2.0, z, z + 22.0, width, depth)
    cf.box("canopy_soffit", soffit, 0.0, -depth / 2.0, z - 1.5, z, width - 30.0, depth - 30.0)
    cf.box("canopy_fascia", edge, 0.0, -depth + 2.0, z - 4.0, z + 26.0, width + 4.0, 4.0)
    for sx in (-1.0, 1.0):
        cf.box("canopy_fascia", edge, sx * (width / 2.0 + 2.0), -depth / 2.0, z - 4.0, z + 26.0, 4.0, depth)
        if posts:
            cf.cyl("canopy_post", edge, sx * (width / 2.0 - 25.0), -depth + 25.0, post_z0 - 5.0, z, 6.0)


def string_lights(f, x0, y0, z0, x1, y1, z1, sag=60.0, bulbs=7):
    """A sagging string of small warm bulbs between two points (in the frame's local space)."""
    pts = []
    for i in range(bulbs + 1):
        t = i / float(bulbs)
        x = x0 + (x1 - x0) * t
        y = y0 + (y1 - y0) * t
        z = z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)
        pts.append((x, y, z))
    for i in range(bulbs):
        ax, ay, az = pts[i]
        bx, by, bz = pts[i + 1]
        dx, dy, dz = bx - ax, by - ay, bz - az
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1.0:
            continue
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        wx, wy = f.world((ax + bx) / 2.0, (ay + by) / 2.0)
        f.b.cyl("string_wire", "black", wx, wy, f.oz + (az + bz) / 2.0, ln, 0.8, yaw, pitch, 0.0)
        if i:
            f.ell("string_bulb", "lantern", ax, ay, az - 4.0, 3.2, 3.2, 4.5)
    bump("string spans")


def pergola(f, rng, lx, ly, z0, w, d, h=300.0):
    """A white steel pergola over a terrace: posts, paired beams, cross slats, and climbing vines."""
    pf = f.sub(lx, ly, 0.0, z0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            pf.box("perg_post", "white_metal", sx * (w / 2.0 - 8.0), sy * (d / 2.0 - 8.0), 0.0, h, 12.0, 12.0)
    for sy in (-1.0, 1.0):
        pf.box("perg_beam", "white_metal", 0.0, sy * (d / 2.0 - 8.0), h - 14.0, h, w, 10.0)
    n = max(3, int(w / 55.0))
    for i in range(n):
        x = -w / 2.0 + 25.0 + (w - 50.0) * i / (n - 1)
        pf.box("perg_slat", "white_metal", x, 0.0, h, h + 8.0, 6.0, d)
    for i in range(7):     # climbing vines
        x = rng.uniform(-w / 2.0, w / 2.0)
        for k in range(4):
            pf.ell("perg_vine", "box_leaf", x + rng.uniform(-6.0, 6.0), rng.uniform(-d / 2.0, d / 2.0),
                   h + rng.uniform(0.0, 20.0), 16.0, 20.0, 10.0)
    bump("pergolas")


def glass_dome(f, lx, ly, z0, R, H, rings=5, segs=20, glass="glass_house", rib="mullion_light"):
    """A glazed dome: courses of glass panels between meridian ribs, with a ribbed ring at each course."""
    for k in range(rings):
        p0 = (math.pi / 2.0) * k / rings
        p1 = (math.pi / 2.0) * (k + 1) / rings
        pm = (p0 + p1) / 2.0
        rm = R * math.cos(pm)
        zc = z0 + H * math.sin(pm)
        band = H * (math.sin(p1) - math.sin(p0)) + 3.0
        chord = 2.0 * math.pi * rm / segs + 2.5
        for i in range(segs):
            a = i * 360.0 / segs + (180.0 / segs if k % 2 else 0.0)
            x, y = rel(lx, ly, a, rm, 0.0)
            f.boxc("dome_glass", glass, x, y, zc, 2.0, chord, band, yaw=a, pitch=-math.degrees(pm))
    for i in range(segs):
        a = i * 360.0 / segs
        for k in range(rings):
            p0 = (math.pi / 2.0) * k / rings
            p1 = (math.pi / 2.0) * (k + 1) / rings
            pm = (p0 + p1) / 2.0
            x, y = rel(lx, ly, a, R * math.cos(pm) + 4.0, 0.0)
            f.boxc("dome_rib", rib, x, y, z0 + H * math.sin(pm), 5.0, 8.0,
                   H * (math.sin(p1) - math.sin(p0)) + 7.0, yaw=a, pitch=-math.degrees(pm))
    for k in range(1, rings):
        pm = (math.pi / 2.0) * k / rings
        rm = R * math.cos(pm)
        zc = z0 + H * math.sin(pm)
        chord = 2.0 * math.pi * rm / segs + 2.5
        for i in range(segs):
            a = i * 360.0 / segs
            x, y = rel(lx, ly, a, rm, 0.0)
            f.boxc("dome_ring", rib, x, y, zc, 4.0, chord, 7.0, yaw=a)
    f.cyl("dome_spring", "stone_trim", lx, ly, z0 - 12.0, z0 + 8.0, R + 24.0)
    bump("domes")


def glass_vault(f, lx, ly, z0, R, L, segs=12, glass="glass_house", rib="mullion_light"):
    """A glazed barrel vault along local y, springing at z0: half-cylinder radius R, length L, ribbed."""
    for i in range(segs):
        t0 = math.pi * i / segs
        t1 = math.pi * (i + 1) / segs
        tm = (t0 + t1) / 2.0
        chord = 2.0 * math.pi * R / segs + 2.0
        f.boxc("vault_glass", glass, lx + math.cos(tm) * R, ly, z0 + math.sin(tm) * R, chord, L, 2.0,
               pitch=90.0 - math.degrees(tm))
    for j in range(max(2, int(L / 300.0)) + 1):
        yy = ly - L / 2.0 + L * j / max(1, int(L / 300.0))
        for i in range(segs):
            tm = math.pi * (i + 0.5) / segs
            chord = 2.0 * math.pi * R / segs + 2.0
            f.boxc("vault_rib", rib, lx + math.cos(tm) * (R + 4.0), yy, z0 + math.sin(tm) * (R + 4.0),
                   chord, 10.0, 6.0, pitch=90.0 - math.degrees(tm))
    for sy in (-1.0, 1.0):                     # ridge cresting
        f.box("vault_ridge", "stone_trim", lx, ly + sy * (L / 2.0 - 8.0), z0 + R - 6.0, z0 + R + 16.0, 14.0, 16.0)
    bump("vaults")


def cone_down(f, label, mk, lx, ly, z0, z1, r):
    """A cone standing on its point (the underside of a fountain bowl): base at z1, point at z0."""
    x, y = f.world(lx, ly)
    f.b.cone(label, mk, x, y, f.oz + (z0 + z1) / 2.0, z1 - z0, r, f.yaw, 180.0, 0.0)


# ------------------------------------------------------------------ facade pieces
def glass_wall(f, u0, u1, z0, z1, bay=180.0, glass="glass_house", mull="mullion", transom=300.0, depth=0.0):
    """A glazed wall on a face frame (x out of the face, y along it) from u0 to u1, z0 to z1: panes with slim
    mullions every bay, a transom every `transom` cm, and a stone sill and head."""
    nb = max(1, int(round((u1 - u0) / bay)))
    bw = (u1 - u0) / nb
    f.box("gw_sill", "stone_trim", depth + 2.0, (u0 + u1) / 2.0, z0 - 12.0, z0, 14.0, (u1 - u0) + 30.0)
    f.box("gw_head", "stone_trim", depth + 2.0, (u0 + u1) / 2.0, z1, z1 + 14.0, 14.0, (u1 - u0) + 30.0)
    for i in range(nb):
        u = u0 + bw * (i + 0.5)
        f.box("gw_pane", glass, depth + 4.0, u, z0 + 4.0, z1 - 4.0, 2.0, bw - 8.0)
    for i in range(nb + 1):
        f.box("gw_mullion", mull, depth + 6.0, u0 + bw * i, z0, z1, 8.0, 6.0)
    z = z0 + transom
    while z < z1 - 10.0:
        f.box("gw_transom", mull, depth + 6.0, (u0 + u1) / 2.0, z - 3.0, z + 3.0, 7.0, u1 - u0)
        z += transom


def curtain_wall(f, rng, u0, u1, z0, z1, floor_h, bay, glass="glass", lit="window_lit", lit_share=0.25,
                 mull="mullion", spandrel="spandrel", depth=0.0):
    """A curtain wall on a face frame (local x out of the face, y along it) from u0 to u1, z0 to z1: glass panes
    (a share lit warm from inside at night), vertical mullions every bay, a transom and spandrel at every floor.
    depth is the face's x (the glass sits 4 cm in front of it)."""
    nb = max(1, int(round((u1 - u0) / bay)))
    bw = (u1 - u0) / nb
    nf = max(1, int(round((z1 - z0) / floor_h)))
    fh = (z1 - z0) / nf
    for k in range(nf):
        zb = z0 + k * fh
        for i in range(nb):
            u = u0 + bw * (i + 0.5)
            mk = lit if rng.random() < lit_share else glass
            f.box("cw_pane", mk, depth + 4.0, u, zb + 70.0, zb + fh - 4.0, 3.0, bw - 6.0)
        f.box("cw_spandrel", spandrel, depth + 5.0, (u0 + u1) / 2.0, zb, zb + 70.0, 4.0, u1 - u0)
        f.box("cw_transom", mull, depth + 8.0, (u0 + u1) / 2.0, zb + 66.0, zb + 74.0, 8.0, u1 - u0)
    for i in range(nb + 1):
        f.box("cw_mullion", mull, depth + 9.0, u0 + bw * i, z0, z1, 10.0, 7.0)
    f.box("cw_transom", mull, depth + 8.0, (u0 + u1) / 2.0, z1 - 4.0, z1 + 4.0, 8.0, u1 - u0)


def shopfront(f, rng, u0, u1, z0, z1, interior="interior_warm", glass="shop_glass", frame="black", depth=0.0,
              recess=35.0, room=260.0, sill=40.0, door_at=None, lift=0.0):
    """A lit shopfront on a face frame (x out, y along): a stall riser, glass in a slim black frame set back
    `recess` cm, and a warm room `room` cm deep behind it (back wall, ceiling glow), so it reads as a lit room."""
    w = u1 - u0
    uc = (u0 + u1) / 2.0
    gx = depth - recess
    f.box("sf_riser", frame, gx + 4.0, uc, z0, z0 + sill, 10.0, w)
    f.box("sf_glass", glass, gx, uc, z0 + sill, z1 - 8.0, 2.0, w - 8.0)
    f.box("sf_frame", frame, gx + 3.0, uc, z1 - 10.0, z1, 8.0, w)
    n = max(1, int(round(w / 180.0)))
    for i in range(n + 1):
        f.box("sf_frame", frame, gx + 3.0, u0 + w * i / n, z0 + sill, z1 - 10.0, 7.0, 6.0)
    f.box("sf_room", interior, gx - room, uc, z0, z1, 6.0, w)                       # lit back wall
    f.box("sf_floor", "interior_floor", gx - room / 2.0, uc, z0 - 2.0 + lift, z0 + 1.0 + lift, room, w)
    f.box("sf_ceiling", "soffit_glow", gx - room / 2.0, uc, z1 - 2.0 + lift, z1 + 4.0 + lift, room, w)
    for s in (-1.0, 1.0):                                                           # reveals
        f.box("sf_reveal", frame, gx + recess / 2.0, uc + s * (w / 2.0 - 3.0), z0, z1, recess, 6.0)
    if door_at is not None:
        f.box("sf_door", "brass", gx + 5.0, door_at, z0 + 95.0, z0 + 100.0, 3.0, 40.0)   # pull handle


# ------------------------------------------------------------------ ground-following paving, spots, the hangout plaza
def pave_strip(b, clear, f, x0, x1, y0, y1, mk="pavers", tile=300.0):
    """Paving tiles over a local rectangle of frame f, each tilted to the ground under it, sunk to stay closed."""
    n = 0
    nx = max(1, int(round((x1 - x0) / tile)))
    ny = max(1, int(round((y1 - y0) / tile)))
    tx, ty = (x1 - x0) / nx, (y1 - y0) / ny
    for i in range(nx):
        for j in range(ny):
            lx, ly = x0 + tx * (i + 0.5), y0 + ty * (j + 0.5)
            pts = {}
            for key, (ox, oy) in (("c", (0, 0)), ("xp", (tx / 2, 0)), ("xm", (-tx / 2, 0)), ("yp", (0, ty / 2)),
                                  ("ym", (0, -ty / 2))):
                wx, wy = f.world(lx + ox, ly + oy)
                pts[key] = land(clear, wx, wy)
            if any(v is None for v in pts.values()):
                continue
            if max(pts.values()) - min(pts.values()) > 120.0:
                continue
            wx, wy = f.world(lx, ly)
            bx0, bx1, by0, by1 = rect_bounds(wx, wy, tx, ty, f.yaw)
            if clear.blocked_by(bx0, bx1, by0, by1, pts["c"] - 20.0, pts["c"] + 6.0, margin=0.0):
                continue
            pitch = math.degrees(math.atan2(pts["xp"] - pts["xm"], tx))      # pitch up: local x rises
            roll = -math.degrees(math.atan2(pts["yp"] - pts["ym"], ty))     # roll up: local y falls, so negate
            b.box(f"pave_{mk}", mk, wx, wy, pts["c"] - 11.0, tx + 4.0, ty + 4.0, 24.0, f.yaw, pitch, roll)
            n += 1
    bump("paving tiles", n)
    return n


def spot_ok(clear, f, lx, ly, hx, hy, h, what):
    """Ground z at a local spot when a box of half sizes hx, hy and height h is clear there (then claimed), else None."""
    wx, wy = f.world(lx, ly)
    z = land(clear, wx, wy)
    if z is None:
        return None
    x0, x1, y0, y1 = rect_bounds(wx, wy, 2 * hx, 2 * hy, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, z - 10.0, z + h, margin=10.0, what=what):
        return None
    clear.claim(x0, x1, y0, y1, z - 10.0, z + h)
    return z


def flat_site(clear, f, lx, ly, w, d, tol, what, h=200.0):
    """(base, mn) at a local spot when the ground under a w x d patch varies by at most tol and a box up to h above
    the base is clear (then claimed); None (logged) otherwise. base sits 10 cm above the highest ground."""
    wx, wy = f.world(lx, ly)
    gs = sample_ground(clear, wx, wy, w, d)
    if gs is None:
        log(f"  skip {what}: no land")
        return None
    mn, mx = gs
    if mx - mn > tol:
        log(f"  skip {what}: ground varies {mx - mn:.0f} cm")
        return None
    base = mx + 10.0
    x0, x1, y0, y1 = rect_bounds(wx, wy, w, d, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, mn - 40.0, base + h, margin=10.0, what=what):
        return None
    clear.claim(x0, x1, y0, y1, mn - 40.0, base + h)
    return base, mn


def build_plaza(b, clear, rng, block, name):
    """A garden hangout plaza where the standalone garage stood (job 311): a paved terrace with a stone fountain
    at its heart, quadrant hedge and flower beds with specimen trees in planters, bench and bistro seating clusters
    with market umbrellas, a planted pergola with string lights over two tables, a glass cafe and wine kiosk with a
    counter, stools, shelves, an awning and a lit name, garden lamps, bollards and an entry sign. Local x is W."""
    W, D = 5200.0, 3600.0
    cx, cy = block_inner(block)
    fy = front_yaw(block)
    spots = [(cx, cy)] + [rel(cx, cy, fy, dx, dy) for dx, dy in ((1500, 0), (-1500, 0), (0, 1500), (0, -1500))]
    s = find_lot(clear, spots, W, D, 1150.0, fy, f"hangout plaza on {block}")
    if s is None:
        SKIPPED.append(f"hangout plaza {block}")
        return None
    f = site_frame(b, s)
    plinth(f, s)
    # the terrace: one pale slab, a stone medallion ring standing proud round the fountain (never coplanar)
    f.box("plaza_terrace", "pavers_light", 0.0, 0.0, 0.5, 2.0, W + 240.0, D + 240.0)
    for sx in (-1.0, 1.0):
        f.box("plaza_ring", "stone_trim", 0.0, sx * 550.0, 2.0, 3.2, 1280.0, 90.0)
        f.box("plaza_ring", "stone_trim", sx * 550.0, 0.0, 2.0, 3.2, 90.0, 1010.0)
    fountain(f, 0.0, 0.0, 2.0)
    # quadrant beds: a flower bed, a clipped hedge behind it, a specimen tree in a stone planter
    for qx, qy in ((1.0, 1.0), (1.0, -1.0), (-1.0, -1.0), (-1.0, 1.0)):
        px, py = qx * 1850.0, qy * 1250.0
        flower_bed(f, rng, px, py, 2.0, 640.0, 340.0)
        hedge_run(f, rng, px, py + qy * 280.0, 2.0, 760.0, width=70.0, height=80.0)
        tx, ty = qx * 2380.0, qy * 1250.0
        f.box("plaza_planter", "planter", tx, ty, 2.0, 47.0, 130.0, 130.0)
        f.box("plaza_soil", "soil", tx, ty, 40.0, 46.0, 114.0, 114.0)
        garden_tree(f, rng, tx, ty, 46.0, rng.uniform(550.0, 680.0),
                    kind=rng.choice(("round", "round", "bloom")))
    # benches round the fountain, each facing the water
    for deg in (45.0, 135.0, 225.0, 315.0):
        bx, by = math.cos(math.radians(deg)) * 850.0, math.sin(math.radians(deg)) * 850.0
        bench(f, bx, by, 2.0, deg)
    # the cafe and wine kiosk at the back, front (+x) open to the plaza
    kx = -1750.0
    f.box("kiosk_base", "stone_white", kx, 0.0, 2.0, 112.0, 700.0, 1200.0)
    f.box("kiosk_top", "black_marble", kx, 0.0, 112.0, 120.0, 760.0, 1260.0)
    f.box("kiosk_back", "stone_white", kx - 400.0, 0.0, 2.0, 330.0, 40.0, 1200.0)
    for sz in (150.0, 225.0):                       # back-bar shelves with glowing bottles
        f.box("kiosk_shelf", "stone_trim", kx - 370.0, 0.0, sz, sz + 8.0, 24.0, 1000.0)
        for i in range(8):
            f.box("kiosk_bottle", "window_lit", kx - 370.0, -420.0 + i * 120.0, sz + 8.0, sz + 40.0, 16.0, 40.0)
    for sx in (-1.0, 1.0):                          # glass side screens between base and roof
        for sy in (-1.0, 1.0):
            f.box("kiosk_screen", "shop_glass", kx + sx * 250.0, sy * 600.0, 120.0, 330.0, 200.0, 8.0)
    for sx in (-1.0, 1.0):                          # roof posts, slab, fascia and lit name
        for sy in (-1.0, 1.0):
            f.box("kiosk_post", "white_metal", kx + sx * 300.0, sy * 550.0, 2.0, 330.0, 14.0, 14.0)
    f.box("kiosk_roof", "concrete", kx, 0.0, 330.0, 352.0, 900.0, 1300.0)
    f.box("kiosk_fascia", "black", kx + 454.0, 0.0, 300.0, 352.0, 8.0, 1300.0)
    f.text("kiosk_name", name, kx + 462.0, 0.0, 326.0, 30.0, (255, 236, 205))
    f.boxc("kiosk_awning", "awning_stripe", kx + 660.0, 0.0, 305.0, 440.0, 1300.0, 3.0, yaw=0.0, pitch=-9.0)
    f.box("kiosk_valance", "awning_stripe", kx + 880.0, 0.0, 248.0, 270.0, 3.0, 1300.0)
    for i in range(4):                              # stools along the counter
        sy = -450.0 + i * 300.0
        f.cyl("kiosk_stool_stem", "dark_metal", kx + 450.0, sy, 2.0, 62.0, 3.0)
        f.cyl("kiosk_stool", "table_top", kx + 450.0, sy, 62.0, 70.0, 22.0)
    for i in range(3):                              # pendants under the roof, one warm light
        f.cyl("kiosk_pendant_wire", "black", kx, -350.0 + i * 350.0, 300.0, 330.0, 0.8)
        f.cyl("kiosk_pendant", "lantern", kx, -350.0 + i * 350.0, 280.0, 300.0, 12.0)
    f.light("kiosk_light", kx, 0.0, 290.0, 700.0, 1500.0)
    f.box("kiosk_menu_post", "white_metal", kx + 550.0, 560.0, 2.0, 190.0, 12.0, 12.0)
    f.box("kiosk_menu_post", "white_metal", kx + 550.0, 840.0, 2.0, 190.0, 12.0, 12.0)
    f.box("kiosk_menu", "black", kx + 550.0, 700.0, 60.0, 200.0, 10.0, 420.0)
    f.text("kiosk_menu_text", "COFFEE - WINE - BITES", kx + 557.0, 700.0, 150.0, 20.0, (255, 240, 210))
    # seating clusters: two tables under the pergola, three under their own umbrellas
    pergola(f, rng, 850.0, -575.0, 2.0, 1200.0, 1000.0, h=300.0)
    for tx, ty, umb, chairs in ((600.0, -575.0, None, 3), (1100.0, -575.0, None, 2),
                                (-500.0, 1150.0, "umbrella", 2), (500.0, 1150.0, "umbrella", 3),
                                (-500.0, -1250.0, "umbrella", 2)):
        bistro_set(f, rng, tx, ty, 2.0, umbrella=umb, chairs=chairs)
    string_lights(f, kx + 450.0, 650.0, 354.0, 250.0, -150.0, 304.0, sag=60.0, bulbs=8)
    string_lights(f, kx + 450.0, -650.0, 354.0, 250.0, -1000.0, 304.0, sag=60.0, bulbs=8)
    for lx, ly in ((2500.0, 1700.0), (-2500.0, 1700.0), (2500.0, -1700.0), (-2500.0, -1700.0)):
        lamp_post(f, lx, ly, 2.0)
    for by in (-1400.0, -500.0, 500.0, 1400.0):     # bollards along the front edge
        garden_bollard(f, 2550.0, by, 2.0)
    for sy in (-1.0, 1.0):                          # entry sign facing the street
        f.box("plaza_signpost", "white_metal", 2500.0, sy * 250.0, 2.0, 230.0, 14.0, 14.0)
    f.box("plaza_signboard", "stone_white", 2500.0, 0.0, 120.0, 220.0, 12.0, 560.0)
    f.text("plaza_sign", name, 2507.0, 0.0, 170.0, 34.0, (235, 225, 205))
    claim_site(clear, s, 20.0)
    log(f"hangout plaza '{name}' on {block}: fountain, kiosk, pergola, seating, ground {s['mn']:.0f}..{s['mx']:.0f}")
    return s


# ================================================================== the Garden District
INNER = 6000.0         # the block's buildable square: 90 m less EDGE_KEEP each side
HALF = INNER / 2.0
FACE = HALF + RIM + 50.0                                   # band paving starts past the plinth rim and its claim margin
PAVE_LINE = HALF + OP.EDGE_KEEP - PAVE_KEEP - 2.0          # band paving's outer edge: its tiles overrun their cell by 2 cm
LINE = OP.EDGE_KEEP + HALF - LINE_KEEP                     # pieces stay this far inside the block line


def block_inner(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def front_yaw(block):
    """The side of the block facing the district centre: its outward yaw (0 east, 90 north, 180 west, -90 south)."""
    cx, cy = block_inner(block)
    tx, ty = DP.DISTRICTS[THEME]["centre"]
    dx, dy = tx - cx, ty - cy
    if abs(dx) >= abs(dy):
        return 0.0 if dx > 0 else 180.0
    return 90.0 if dy > 0 else -90.0


def band(b, clear, rng, block, entrance=False):
    """The 15 m band round the block: ground-following paving out to job 112's sidewalk, street trees, flower
    planters, benches and garden bollards, on all four sides."""
    cx, cy = block_inner(block)
    fy = front_yaw(block)
    f = Frame(b, cx, cy, 0.0, fy)
    # paving: four butt-joined strips of the ring
    pave_strip(b, clear, f, FACE, PAVE_LINE, -FACE, FACE)
    pave_strip(b, clear, f, -PAVE_LINE, -FACE, -FACE, FACE)
    pave_strip(b, clear, f, -FACE, FACE, FACE, PAVE_LINE)
    pave_strip(b, clear, f, -FACE, FACE, -PAVE_LINE, -FACE)
    for k, side_yaw in enumerate((0.0, 90.0, 180.0, -90.0)):
        sf = Frame(b, cx, cy, 0.0, fy + side_yaw)
        u = -HALF + 450.0
        i = 0
        while u < HALF - 300.0:                 # street trees, 9 m apart
            if i % 2 == 0 and not (entrance and k == 0 and abs(u) < 700.0):
                z = spot_ok(clear, sf, LINE - 350.0, u, 120.0, 120.0, 1100.0, f"street tree {block}")
                if z is not None:
                    garden_tree(Frame(b, *sf.world(LINE - 350.0, u), z, sf.yaw), rng, 0.0, 0.0, 0.0,
                                rng.uniform(800.0, 1000.0), kind="round", grate=True)
            u += 450.0
            i += 1
        u = -HALF + 350.0
        while u < HALF - 250.0:                 # flower planters against the inner edge
            z = spot_ok(clear, sf, FACE + 90.0, u, 55.0, 120.0, 200.0, f"flower planter {block}")
            if z is not None:
                flower_bed(Frame(b, *sf.world(FACE + 90.0, u), z, sf.yaw + 90.0), rng, 0.0, 0.0, 0.0, 220.0, 90.0)
            u += 900.0
        if k in (1, 3):                         # benches on two sides, facing the street
            for u in (-1500.0, 1500.0):
                z = spot_ok(clear, sf, LINE - 420.0, u, 110.0, 110.0, 120.0, f"bench {block}")
                if z is not None:
                    bench(Frame(b, *sf.world(LINE - 420.0, u), z, sf.yaw + 180.0), 0.0, 0.0, 0.0, 0.0)
        if k == 0:                             # low glowing bollards by the front corners
            for u in (-HALF + 150.0, HALF - 150.0):
                z = spot_ok(clear, sf, FACE + 40.0, u, 20.0, 20.0, 90.0, f"bollard {block}")
                if z is not None:
                    garden_bollard(Frame(b, *sf.world(FACE + 40.0, u), z, sf.yaw), 0.0, 0.0, 0.0)


# ------------------------------------------------------------------ the conservatory
def fountain(f, lx, ly, z0, r=220.0):
    """A round stone fountain: a basin rim, still water, a tiered stem, two bowls and a jet."""
    n = 20
    for k in range(n):
        a = k * 360.0 / n
        x, y = rel(lx, ly, a, r, 0.0)
        seg = 2 * math.pi * r / n + 3.0
        f.boxc("basin_rim", "marble", x, y, z0 + 22.0, 40.0, seg, 44.0, yaw=a)
    f.cyl("basin_floor", "black_marble", lx, ly, z0 - 2.0, z0 + 6.0, r - 24.0)
    f.cyl("basin_water", "water", lx, ly, z0 + 6.0, z0 + 30.0, r - 30.0)
    f.cyl("fountain_stem", "marble", lx, ly, z0 + 20.0, z0 + 90.0, 30.0)
    f.cyl("fountain_bowl", "marble", lx, ly, z0 + 88.0, z0 + 100.0, 95.0)
    f.cyl("fountain_bowl_water", "water", lx, ly, z0 + 100.0, z0 + 102.0, 88.0)
    f.cyl("fountain_stem", "marble", lx, ly, z0 + 100.0, z0 + 140.0, 14.0)
    f.cyl("fountain_jet", "jet", lx, ly, z0 + 140.0, z0 + 210.0, 4.0)
    bump("fountains")


def build_conservatory(b, clear, rng, block, name):
    """A Victorian glasshouse in its grounds: stone drum, glazed drum and ribbed glass dome with a lantern, two
    glazed wings with pitched glass roofs, an entrance portal, planting inside, and a parterre garden outside."""
    cx, cy = block_inner(block)
    fy = front_yaw(block)
    W, D = 1800.0, 4800.0
    spots = [(cx, cy)] + [rel(cx, cy, fy, dx, dy) for dx, dy in ((1200, 0), (-1200, 0), (0, 900), (0, -900),
                                                                 (1200, 900), (-1200, -900))]
    s = find_lot(clear, spots, W, D, 2700.0, fy, f"conservatory on {block}")
    if s is None:
        SKIPPED.append(f"conservatory {block}")
        return None
    f = site_frame(b, s)
    plinth(f, s)
    f.box("terrace", "pavers_light", 0.0, 0.0, 0.5, 2.0, W + 240.0, D + 240.0)
    # the rotunda
    f.cyl("rot_base", "stone_white", 0.0, 0.0, 2.0, 130.0, 760.0)
    f.cyl("rot_base_cap", "stone_trim", 0.0, 0.0, 130.0, 150.0, 790.0)
    f.cyl("rot_floor", "interior_floor", 0.0, 0.0, 2.0, 8.0, 730.0)
    n = 20
    chord = 2.0 * math.pi * 740.0 / n + 2.5
    for i in range(n):
        a = i * 360.0 / n
        x, y = rel(0.0, 0.0, a, 740.0, 0.0)
        f.boxc("rot_glass", "glass_house", x, y, 575.0, 2.0, chord, 850.0, yaw=a)
        f.boxc("rot_mullion", "mullion", x, y, 575.0, 7.0, 7.0, 850.0, yaw=a)
        for zc in (330.0, 610.0):
            f.boxc("rot_transom", "mullion", x, y, zc, 6.0, chord, 6.0, yaw=a)
    for k in range(8):                          # stone piers
        a = k * 45.0
        x, y = rel(0.0, 0.0, a, 752.0, 0.0)
        f.boxc("rot_pier", "stone_white", x, y, 575.0, 34.0, 44.0, 870.0, yaw=a)
    f.cyl("rot_cornice", "stone_trim", 0.0, 0.0, 1000.0, 1060.0, 820.0)
    glass_dome(f, 0.0, 0.0, 1060.0, 720.0, 620.0, rings=5, segs=20)
    f.cyl("lantern_base", "stone_trim", 0.0, 0.0, 1680.0, 1700.0, 130.0)
    for k in range(8):
        a = k * 45.0
        x, y = rel(0.0, 0.0, a, 105.0, 0.0)
        f.boxc("lantern_post", "stone_trim", x, y, 1780.0, 10.0, 10.0, 160.0, yaw=a)
        x, y = rel(0.0, 0.0, a + 22.5, 105.0, 0.0)
        f.boxc("lantern_glass", "glass_house", x, y, 1780.0, 2.0, 60.0, 150.0, yaw=a + 22.5)
    f.cyl("lantern_cornice", "stone_trim", 0.0, 0.0, 1860.0, 1880.0, 130.0)
    f.cone("lantern_cap", "stone_trim", 0.0, 0.0, 1880.0, 1990.0, 130.0)
    f.cyl("finial", "brass", 0.0, 0.0, 1980.0, 2070.0, 6.0)
    f.ell("finial", "brass", 0.0, 0.0, 2074.0, 12.0, 12.0, 12.0)
    # the wings
    for sy in (-1.0, 1.0):
        wy = sy * 1370.0
        f.box("wing_base", "stone_white", 0.0, wy, 2.0, 130.0, 1400.0, 1100.0)
        f.box("wing_floor", "interior_floor", 0.0, wy, 2.0, 8.0, 1360.0, 1060.0)
        for face_yaw, fx, fy2, L in ((0.0, 700.0, wy, 1100.0), (180.0, -700.0, wy, 1100.0),
                                     (90.0, 0.0, wy + 550.0, 1400.0), (-90.0, 0.0, wy - 550.0, 1400.0)):
            ff = f.sub(fx, fy2, face_yaw)
            glass_wall(ff, -L / 2.0 + 30.0, L / 2.0 - 30.0, 130.0, 800.0, bay=180.0, transom=220.0)
        for sxp in (-1.0, 1.0):                # pitched glass roof, ridge along y at 1265
            f.boxc("wing_roof", "glass_house", sxp * 350.0, wy, 1040.0, 790.0, 1120.0, 3.0,
                   yaw=0.0 if sxp > 0 else 180.0, pitch=34.7)
            for j in range(4):
                rx = 120.0 + j * 155.0
                f.boxc("wing_roof_rib", "mullion_light", sxp * rx, wy, 1282.0 - rx * 0.692,
                       8.0, 1120.0, 5.0, yaw=0.0 if sxp > 0 else 180.0, pitch=34.7)
        f.box("wing_ridge", "stone_trim", 0.0, wy, 1272.0, 1294.0, 16.0, 1120.0)
        for gy in (-1.0, 1.0):                 # stone gable ends with a rose window
            gf = f.sub(0.0, wy + gy * 560.0, 90.0 if gy > 0 else -90.0)
            gf.box("gable_wall", "stone_white", 0.0, 0.0, 2.0, 800.0, 22.0, 1400.0)
            for k, gw in enumerate((1210.0, 940.0, 674.0, 404.0, 136.0)):
                gf.box("gable_wall", "stone_white", 0.0, 0.0, 800.0 + k * 93.0, 800.0 + (k + 1) * 93.0,
                       22.0, gw)
            gf.ell("gable_rose", "glass_house", 12.0, 0.0, 560.0, 4.0, 150.0, 150.0)
            for k in range(12):
                a = k * 30.0
                ar = math.radians(a)
                gf.boxc("gable_rose_ring", "stone_trim", 12.0, math.cos(ar) * 158.0, 560.0 + math.sin(ar) * 158.0,
                        6.0, 10.0, 36.0, roll=a)
    for sy in (-1.0, 1.0):                     # potted planting along the wings' glass
        wy = sy * 1370.0
        for sx in (-1.0, 1.0):
            for k in range(4):
                px, py = -450.0 + k * 300.0, wy + sx * 380.0
                f.cyl("wing_pot", "planter", px, py, 8.0, 50.0, 20.0)
                f.ell("wing_plant", rng.choice(("leaf", "leaf2")), px, py, 82.0, 34.0, 34.0, 26.0)
    # planting inside, seen through the glass
    for k in range(14):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(0.0, 560.0)
        px, py = rel(0.0, 0.0, a, rr, 0.0)
        hh = rng.uniform(650.0, 1150.0)
        f.cyl("in_trunk", "bark", px, py, 8.0, 8.0 + hh * 0.55, 7.0)
        for j in range(5):
            f.ell("in_frond", rng.choice(("leaf", "leaf2")), px + rng.uniform(-70.0, 70.0),
                  py + rng.uniform(-70.0, 70.0), 8.0 + hh * 0.55 + j * 22.0, 55.0, 55.0, 18.0)
    for k in range(12):                          # interior beds along the rim
        a = k * 30.0
        x, y = rel(0.0, 0.0, a, 640.0, 0.0)
        f.ell("in_bed", "box_leaf", x, y, 40.0, 50.0, 40.0, 30.0)
        f.ell("in_flower", rng.choice(("flower_white", "flower_red", "flower_gold")), x + 15.0, y, 55.0,
              12.0, 12.0, 10.0)
    fountain(f, 0.0, 0.0, 8.0, r=160.0)
    # entrance portal on the +x side
    pf = f.sub(760.0, 0.0, 0.0)
    for sy in (-1.0, 1.0):
        pf.box("portal_jamb", "stone_white", 0.0, sy * 175.0, 2.0, 520.0, 70.0, 70.0)
    pf.box("portal_head", "stone_white", 0.0, 0.0, 520.0, 600.0, 70.0, 420.0)
    for k in range(9):                           # the arch's voussoirs
        a = math.radians(20.0 + k * 17.5)
        pf.boxc("portal_voussoir", "stone_trim", 36.0, math.cos(a) * 215.0, 520.0 + math.sin(a) * 215.0,
                14.0, 26.0, 46.0 if k == 4 else 34.0, roll=-(20.0 + k * 17.5 - 90.0))
    pf.box("portal_door", "window_dark", 8.0, 0.0, 2.0, 500.0, 4.0, 300.0)
    for sy in (-1.0, 1.0):
        pf.cyl("door_handle", "brass", 14.0, sy * 40.0, 180.0, 260.0, 3.0)
    canopy(pf, 0.0, 0.0, 650.0, 220.0, 460.0, posts=True, edge="brass", post_z0=2.0)
    pf.text("conservatory_name", name, 15.0, 0.0, 720.0, 38.0, (245, 235, 215))
    pf.light("conservatory_light", 0.0, 0.0, 640.0, 500.0, 1400.0)
    f.light("conservatory_glow", 0.0, 0.0, 900.0, 650.0, 2600.0, (255, 220, 180))   # photoreal: warm interior
    # light so the glazed drum and dome read lit at night, like the restaurant and market interiors
    # steps up to the portal on the +x face
    steps_down(Frame(b, s["cx"], s["cy"], s["base"], fy + 90.0), clear, dict(s, w=s["d"], d=s["w"]), -1.0, 320.0,
               what=f"conservatory steps {block}")
    claim_site(clear, s, 20.0)
    # the parterre garden in front (+x), on the block ground
    parterre(b, clear, rng, block, f)
    # the back grounds (-x): a path with specimen trees and benches
    pave_strip(b, clear, f, -FACE, -1120.0, -220.0, 220.0, mk="path")
    for lx, ly in ((-1500.0, -1800.0), (-1500.0, 1800.0), (-2500.0, -900.0), (-2500.0, 900.0), (-2000.0, 0.0)):
        z = spot_ok(clear, f, lx, ly, 150.0, 150.0, 1300.0, f"grounds tree {block}")
        if z is not None:
            garden_tree(Frame(b, *f.world(lx, ly), z, rng.uniform(0.0, 360.0)), rng, 0.0, 0.0, 0.0,
                        rng.uniform(900.0, 1300.0), kind=rng.choice(("round", "column", "bloom", "pine")),
                        grate=False)
    for i, ly in enumerate((-600.0, 600.0)):
        z = spot_ok(clear, f, -1800.0, ly, 100.0, 110.0, 120.0, f"grounds bench {block}")
        if z is not None:
            bench(Frame(b, *f.world(-1800.0, ly), z, f.yaw + (-90.0 if i == 0 else 90.0)), 0.0, 0.0, 0.0, 0.0)
    log(f"conservatory '{name}' on {block}: dome, two wings, parterre, ground {s['mn']:.0f}..{s['mx']:.0f}")
    return s


def parterre(b, clear, rng, block, f):
    """The garden in front of the conservatory: a paved axis and cross walk, four hedge parterres with flower beds
    and a specimen tree each, a fountain, benches and cone topiaries at the door."""
    pave_strip(b, clear, f, 1120.0, 1890.0, -220.0, 220.0)
    pave_strip(b, clear, f, 2110.0, FACE, -220.0, 220.0)
    pave_strip(b, clear, f, 1890.0, 2110.0, -FACE, FACE)
    for qx in (-1.0, 1.0):
        for qy in (-1.0, 1.0):
            px = 1500.0 if qx < 0 else 2600.0
            py = qy * 1450.0
            hx, hy = 380.0, 380.0
            zb = spot_ok(clear, f, px, py, hx + 80.0, hy + 80.0, 60.0, f"parterre {block}")
            if zb is None:
                continue
            hf = Frame(b, *f.world(px, py), zb, f.yaw)
            for sy in (-1.0, 1.0):
                hedge_run(hf, rng, 0.0, sy * hy, 0.0, 2 * hx, width=60.0, height=70.0)
            for sx in (-1.0, 1.0):
                hedge_run(hf, rng, sx * hx, 0.0, 0.0, 2 * hy, width=60.0, height=70.0, yaw=90.0)
            flower_bed(hf, rng, 0.0, 0.0, 0.0, 2 * hx - 120.0, 2 * hy - 120.0)
            garden_tree(hf, rng, 0.0, 0.0, 20.0, rng.uniform(500.0, 700.0), kind=rng.choice(("round", "bloom")))
    zf = spot_ok(clear, f, 2200.0, 0.0, 350.0, 350.0, 60.0, f"parterre fountain {block}")
    if zf is not None:
        fountain(f, 2200.0, 0.0, zf - f.oz)      # spot_ok gives a world z; the frame adds f.oz back
    for sy in (-1.0, 1.0):
        z = spot_ok(clear, f, 1500.0, sy * 600.0, 100.0, 110.0, 120.0, f"parterre bench {block}")
        if z is not None:
            bench(Frame(b, *f.world(1500.0, sy * 600.0), z, f.yaw - 90.0 * sy), 0.0, 0.0, 0.0, 0.0)
        z = spot_ok(clear, f, 1180.0, sy * 380.0, 60.0, 60.0, 260.0, f"door topiary {block}")
        if z is not None:
            topiary(Frame(b, *f.world(1180.0, sy * 380.0), z, f.yaw), 0.0, 0.0, 0.0, kind=1, size=1.2)


# ------------------------------------------------------------------ the garden restaurant
def build_restaurant(b, clear, rng, block, name):
    """A glass pavilion restaurant with a lit interior and a planted pergola terrace."""
    cx, cy = block_inner(block)
    fy = front_yaw(block)
    W, D = 3600.0, 2600.0
    spots = [(cx, cy)] + [rel(cx, cy, fy, dx, dy) for dx, dy in ((1500, 0), (-1500, 0), (0, 1500), (0, -1500))]
    s = find_lot(clear, spots, W, D, 900.0, fy, f"garden restaurant on {block}")
    if s is None:
        SKIPPED.append(f"garden restaurant {block}")
        return None
    f = site_frame(b, s)
    plinth(f, s)
    f.box("rest_terrace", "pavers_light", 0.0, 0.0, 0.5, 2.0, W + 240.0, D + 240.0)
    px = -(W / 2.0 - 1200.0)                    # pavilion centre: 2400 x 1600 at the back
    f.box("rest_floor", "interior_floor", px, 0.0, 2.0, 8.0, 2400.0, 1600.0)
    for face_yaw, fx, fy2, L in ((0.0, px + 1200.0, 0.0, 1600.0), (90.0, px, 800.0, 2400.0),
                                 (-90.0, px, -800.0, 2400.0)):
        ff = f.sub(fx, fy2, face_yaw)
        glass_wall(ff, -L / 2.0 + 30.0, L / 2.0 - 30.0, 8.0, 430.0, bay=200.0, transom=180.0)
    f.box("rest_back", "stone_white", px - 1210.0, 0.0, 2.0, 460.0, 20.0, 1640.0)
    f.box("rest_roof", "concrete", px, 0.0, 430.0, 462.0, 2480.0, 1680.0)
    f.box("rest_fascia", "black", px + 1244.0, 0.0, 404.0, 468.0, 8.0, 1700.0)
    f.text("rest_name", name, px + 1250.0, 0.0, 436.0, 32.0, (255, 236, 205))
    fd = f.sub(px + 1200.0, 0.0, 0.0)            # the entrance: a dark glass double door with brass pulls
    fd.box("rest_door", "window_dark", 8.0, 0.0, 8.0, 300.0, 4.0, 200.0)
    for sy in (-1.0, 1.0):
        fd.cyl("rest_door_handle", "brass", 14.0, sy * 30.0, 120.0, 170.0, 2.5)
    # the lit interior: bar, tables, pendants, diners' settings
    f.box("rest_bar", "stone_white", px - 700.0, 0.0, 8.0, 108.0, 500.0, 900.0)
    f.box("rest_bar_top", "black_marble", px - 700.0, 0.0, 108.0, 116.0, 540.0, 940.0)
    for k in range(4):
        f.cyl("rest_pendant", "lantern", px - 300.0 + k * 150.0, 0.0, 330.0, 360.0, 16.0)
    for k in range(5):
        tx = px + 300.0 - (k % 2) * 200.0
        ty = -500.0 + k * 250.0
        f.cyl("rest_table", "table_top", tx, ty, 72.0, 76.0, 34.0)
        f.cyl("rest_table_leg", "black", tx, ty, 8.0, 72.0, 3.0)
    f.light("rest_light", px, 0.0, 300.0, 700.0, 1600.0)
    # terrace: pergola, tables, string lights, heaters, herb boxes
    pergola(f, rng, 1300.0, 0.0, 2.0, 1200.0, 2500.0, h=300.0)
    for i in range(5):
        ty = -1000.0 + i * 500.0
        z = spot_ok(clear, f, 1050.0 + (i % 2) * 350.0, ty, 110.0, 110.0, 280.0, f"terrace table {block}")
        if z is not None:
            bistro_set(Frame(b, *f.world(1050.0 + (i % 2) * 350.0, ty), z, f.yaw), rng, 0.0, 0.0, 0.0,
                       chairs=rng.choice((2, 3)))
    for sy in (-1.0, 1.0):
        for k in range(3):
            string_lights(f, 700.0, sy * (600.0 + k * 300.0), 300.0, 1900.0, sy * (600.0 + k * 300.0), 300.0,
                          sag=45.0, bulbs=6)
        for sx in (800.0, 1500.0):
            z = spot_ok(clear, f, sx, sy * 1350.0, 25.0, 25.0, 220.0, f"heater {block}")
            if z is not None:
                z -= f.oz                        # spot_ok gives a world z; the frame adds f.oz back
                f.cyl("heater_pole", "dark_metal", sx, sy * 1350.0, z, z + 200.0, 3.0)
                f.cyl("heater_top", "glow_warm", sx, sy * 1350.0, z + 190.0, z + 220.0, 22.0)
    for sy in (-1.0, 1.0):                       # herb boxes flanking the entrance
        z = spot_ok(clear, f, 700.0, sy * 900.0, 60.0, 60.0, 90.0, f"herb box {block}")
        if z is not None:
            z -= f.oz                            # spot_ok gives a world z; the frame adds f.oz back
            f.box("herb_box", "planter", 700.0, sy * 900.0, z - 2.0, z + 45.0, 110.0, 110.0)
            for k in range(5):
                f.ell("herb", "box_leaf", 700.0 + rng.uniform(-35.0, 35.0), sy * 900.0 + rng.uniform(-35.0, 35.0),
                      z + 55.0, 16.0, 14.0, 12.0)
    claim_site(clear, s, 20.0)
    log(f"garden restaurant '{name}' on {block}: glass pavilion, pergola terrace, ground {s['mn']:.0f}..{s['mx']:.0f}")
    return s


# ------------------------------------------------------------------ the botanical park
def pond(f, rng, lx, ly, z0, rx, ry):
    """An oval pond: a dark floor, still water, a pale stone rim, reeds, lily pads and a small jet."""
    n = 28
    for k in range(n):
        a = k * 360.0 / n
        ar = math.radians(a)
        x = lx + math.cos(ar) * rx
        y = ly + math.sin(ar) * ry
        tx = -math.sin(ar) * rx
        ty = math.cos(ar) * ry
        yaw = math.degrees(math.atan2(ty, tx))
        seg = 2.0 * math.pi * ((rx + ry) / 2.0) / n + 4.0
        f.boxc("pond_rim", "marble", x, y, z0 + 12.0, seg, 46.0, 36.0, yaw=yaw)
    f.ell("pond_floor", "black_marble", lx, ly, z0 - 2.0, rx - 24.0, ry - 24.0, 6.0)
    f.ell("pond_water", "water", lx, ly, z0 + 8.0, rx - 30.0, ry - 30.0, 3.0)
    for k in range(7):
        px = lx + rng.uniform(-rx * 0.5, rx * 0.5)
        py = ly + rng.uniform(-ry * 0.5, ry * 0.5)
        f.cyl("lily_pad", "lawn", px, py, z0 + 11.5, z0 + 13.0, rng.uniform(14.0, 26.0))   # water top + 0.5
        if k % 2:
            f.ell("lily_flower", "flower_white", px, py, z0 + 16.0, 6.0, 6.0, 5.0)
    for k in range(20):                          # reeds round the edge
        a = rng.uniform(0.0, 360.0)
        ar = math.radians(a)
        px = lx + math.cos(ar) * (rx - 18.0)
        py = ly + math.sin(ar) * (ry - 18.0)
        f.cyl("reed", "leaf", px, py, z0, z0 + rng.uniform(45.0, 95.0), 1.6)
    f.cyl("pond_stem", "marble", lx, ly, z0, z0 + 40.0, 14.0)
    f.cyl("pond_jet", "jet", lx, ly, z0 + 20.0, z0 + 90.0, 2.5)
    bump("ponds")


def gazebo(b, clear, f, lx, ly, block):
    """A small octagonal glass-and-white-steel gazebo with a glass dome, benches inside."""
    site = flat_site(clear, f, lx, ly, 900.0, 900.0, 120.0, f"gazebo {block}", h=950.0)
    if site is None:
        return
    base, mn = site
    gf = Frame(b, *f.world(lx, ly), base, f.yaw)
    gf.cyl("gazebo_step", "marble", 0.0, 0.0, mn - 30.0 - base, 16.0, 400.0)
    gf.cyl("gazebo_floor", "pavers_light", 0.0, 0.0, 16.0, 24.0, 360.0)
    R = 320.0
    side = 2.0 * R * math.sin(math.radians(22.5))
    for k in range(8):
        a = k * 45.0
        x, y = rel(0.0, 0.0, a, R, 0.0)
        gf.cyl("gazebo_post", "white_metal", x, y, 24.0, 320.0, 7.0)
        x, y = rel(0.0, 0.0, a + 22.5, R, 0.0)
        gf.boxc("gazebo_glass", "rail_glass", x, y, 190.0, 2.0, side, 140.0, yaw=a + 22.5)
        gf.boxc("gazebo_rail", "white_metal", x, y, 266.0, 5.0, side + 2.0, 6.0, yaw=a + 22.5)
    gf.cyl("gazebo_ring", "white_metal", 0.0, 0.0, 320.0, 338.0, R + 12.0)
    glass_dome(gf, 0.0, 0.0, 338.0, R + 20.0, 190.0, rings=3, segs=8)
    gf.cyl("gazebo_finial", "brass", 0.0, 0.0, 520.0, 600.0, 4.0)
    for k in range(4):
        a = 45.0 + k * 90.0
        bx, by = rel(0.0, 0.0, a, 230.0, 0.0)
        bench(gf, bx, by, 24.0, a)
    bump("gazebos")


def potting_house(b, clear, rng, f, lx, ly, block):
    """A small glazed potting house: stone base, glass walls, pitched glass roof, a door, shelves and pots."""
    W, D = 900.0, 620.0
    site = flat_site(clear, f, lx, ly, W + 120, D + 120, 120.0, f"potting house {block}", h=620.0)
    if site is None:
        return
    base, mn = site
    pf = Frame(b, *f.world(lx, ly), base, f.yaw)
    pf.box("pot_base", "stone_white", 0.0, 0.0, mn - 30.0 - base, 90.0, W, D)
    for face_yaw, fx, fy2, L in ((0.0, W / 2, 0.0, D), (180.0, -W / 2, 0.0, D), (90.0, 0.0, D / 2, W),
                                 (-90.0, 0.0, -D / 2, W)):
        ff = pf.sub(fx, fy2, face_yaw)
        glass_wall(ff, -L / 2.0 + 20.0, L / 2.0 - 20.0, 90.0, 330.0, bay=150.0, transom=120.0)
    pitch = math.degrees(math.atan2(140.0, D / 2))
    slope = math.hypot(D / 2, 140.0)
    for syp in (-1.0, 1.0):
        pf.boxc("pot_roof", "glass_house", 0.0, syp * D / 4.0, 400.0, W + 60.0, slope, 3.0,
                roll=(pitch if syp < 0 else 180.0 - pitch))
    pf.box("pot_ridge", "mullion_light", 0.0, 0.0, 468.0, 476.0, W + 60.0, 8.0)
    pf.box("pot_door", "window_dark", W / 2 + 7.0, 0.0, 90.0, 300.0, 4.0, 120.0)   # in the frame, not coplanar with the panes
    pf.box("pot_shelf", "stone_white", -150.0, 0.0, 100.0, 108.0, 400.0, 60.0)
    for k in range(5):
        pf.cyl("pot", "planter", -150.0 + rng.uniform(-160.0, 160.0), 0.0, 108.0, 130.0, 12.0)
    bump("potting houses")


def build_park(b, clear, rng, block):
    """A botanical park: central paved circle with a gazebo, four walks to the streets with gate piers, four
    planted quadrants (dense trees of several species, hedges, flower borders), an oval pond, a potting house,
    benches and garden lamps."""
    n0 = sum(COUNT.values())
    cx, cy = block_inner(block)
    f = Frame(b, cx, cy, 0.0, 0.0)
    edge = HALF + OP.EDGE_KEEP - LINE_KEEP
    pave_strip(b, clear, f, -800.0, 800.0, -800.0, 800.0, mk="pavers_light", tile=400.0)
    gazebo(b, clear, f, 0.0, 0.0, block)
    for a in (0.0, 90.0, 180.0, 270.0):
        wf = Frame(b, cx, cy, 0.0, a)
        pave_strip(b, clear, wf, 800.0, FACE, -260.0, 260.0, mk="path", tile=400.0)
        for sy in (-1.0, 1.0):                  # gate piers at the entrance
            z = spot_ok(clear, wf, edge - 100.0, sy * 360.0, 40.0, 40.0, 240.0, f"gate pier {block}")
            if z is not None:
                wf.box("gate_pier", "stone_white", edge - 100.0, sy * 360.0, z - 10.0, z + 170.0, 55.0, 55.0)
                wf.box("gate_pier_cap", "plinth_cap", edge - 100.0, sy * 360.0, z + 170.0, z + 182.0, 66.0, 66.0)
                wf.box("gate_lantern", "lantern", edge - 100.0, sy * 360.0, z + 182.0, z + 232.0, 26.0, 26.0)
        # hedges along the walk, benches facing it, lamps between
        u = 950.0
        while u < edge - 600.0:
            for sy in (-1.0, 1.0):
                z = spot_ok(clear, wf, u + 280.0, sy * 400.0, 300.0, 40.0, 100.0, f"walk hedge {block}")
                if z is not None:
                    hedge_run(Frame(b, *wf.world(u + 280.0, sy * 400.0), z, wf.yaw), rng, 0.0, 0.0, 0.0, 560.0,
                              width=55.0, height=80.0)
            if u + 450.0 < edge - 400.0:
                z = spot_ok(clear, wf, u + 450.0, -330.0, 100.0, 30.0, 120.0, f"walk bench {block}")
                if z is not None:
                    bench(Frame(b, *wf.world(u + 450.0, -330.0), z, wf.yaw - 90.0), 0.0, 0.0, 0.0, 0.0)
                z = spot_ok(clear, wf, u + 450.0, 330.0, 30.0, 30.0, 460.0, f"walk lamp {block}")
                if z is not None:
                    lamp_post(Frame(b, *wf.world(u + 450.0, 330.0), z, wf.yaw), 0.0, 0.0, 0.0)
            u += 900.0
    site = flat_site(clear, f, 1800.0, 1800.0, 2200.0, 1800.0, 250.0, f"pond {block}", h=150.0)
    if site is not None:
        base, mn = site
        f.box("pond_deck", "plinth", 1800.0, 1800.0, mn - 40.0, base, 2200.0, 1800.0)
        f.box("pond_deck_cap", "plinth_cap", 1800.0, 1800.0, base - 1.0, base + 1.0, 2240.0, 1840.0)
        pond(f, rng, 1800.0, 1800.0, base + 1.0, 800.0, 600.0)
    potting_house(b, clear, rng, f, -1800.0, 1800.0, block)
    for qi, (qx, qy) in enumerate(((1.0, 1.0), (1.0, -1.0), (-1.0, -1.0), (-1.0, 1.0))):
        for i in range(4):                      # dense planting
            for j in range(4):
                px = qx * (1000.0 + i * 760.0 + rng.uniform(-120.0, 120.0))
                py = qy * (1000.0 + j * 760.0 + rng.uniform(-120.0, 120.0))
                if abs(px) > edge - 350.0 or abs(py) > edge - 350.0:
                    continue
                z = spot_ok(clear, f, px, py, 160.0, 160.0, 1400.0, f"park tree {block}")
                if z is not None:
                    garden_tree(Frame(b, cx + px, cy + py, z, rng.uniform(0.0, 360.0)), rng, 0.0, 0.0, 0.0,
                                rng.uniform(900.0, 1400.0),
                                kind=rng.choice(("round", "round", "column", "bloom", "pine")), grate=False)
        # shrub and flower drifts between the trees
        for i in range(9):
            px = qx * rng.uniform(950.0, edge - 300.0)
            py = qy * rng.uniform(950.0, edge - 300.0)
            z = spot_ok(clear, f, px, py, 60.0, 60.0, 80.0, f"park shrub {block}")
            if z is not None:
                shrub_clump(f, rng, px, py, z, rng.uniform(35.0, 55.0))
                if i % 3 == 0:
                    f.ell("park_flower", rng.choice(("flower_white", "flower_red", "flower_gold")),
                          px + rng.uniform(-30.0, 30.0), py + rng.uniform(-30.0, 30.0), z + 45.0, 12.0, 12.0, 9.0)
    log(f"botanical park on {block}: walks, gazebo, quadrants, pond, potting house")
    return sum(COUNT.values()) > n0


# ------------------------------------------------------------------ terrace apartments
def build_apartments(b, clear, rng, block, name):
    """A stepped residential tower with planted terraces, a lit lobby, balconies on every floor and a roof garden."""
    cx, cy = block_inner(block)
    fy = front_yaw(block)
    W, D = 4400.0, 3000.0
    fh, lobby = 330.0, 450.0
    floors = rng.randint(9, 12)
    stacks = max(3, int(round(floors / 3.0)))
    H = lobby + stacks * 3 * fh
    spots = [(cx, cy)] + [rel(cx, cy, fy, dx, dy) for dx, dy in ((1200, 0), (-1200, 0), (0, 1000), (0, -1000))]
    s = find_lot(clear, spots, D, W, H + 800.0, fy, f"terrace apartments on {block}")
    if s is None:
        SKIPPED.append(f"terrace apartments {block}")
        return None
    f = site_frame(b, s)
    plinth(f, s)
    f.box("apt_forecourt", "pavers_light", 0.0, 0.0, 0.5, 2.0, D + 240.0, W + 240.0)
    # the lobby
    f.box("apt_lobby", "stone_white", 0.0, 0.0, 0.5, lobby, D, W)
    ff = f.sub(D / 2.0, 0.0, 0.0)
    shopfront(ff, rng, -W / 2.0 + 140.0, W / 2.0 - 140.0, 0.5, lobby - 40.0, interior="interior_warm", door_at=0.0,
              recess=50.0, room=320.0)
    canopy(ff, 0.0, 0.0, lobby - 20.0, 280.0, 1000.0, posts=True, edge="brass", post_z0=2.0)
    f.text("apt_name", name, D / 2.0 + 8.0, 0.0, lobby - 100.0, 30.0, (235, 225, 205))   # photoreal: was D/2-88,
    # buried inside the solid lobby box; now 8 cm proud of the lobby face like the restaurant fascia sign
    ff.light("apt_lobby_light", 0.0, 0.0, lobby - 60.0, 500.0, 1300.0)
    # the stepped tower
    inset = 130.0
    for t in range(stacks):
        z0 = lobby + t * 3 * fh
        z1 = z0 + 3 * fh
        wt, dt = W - 2 * inset * t, D - 2 * inset * t
        f.box("apt_slab", "stone_white", 0.0, 0.0, z0 - 18.0, z0, dt + 70.0, wt + 70.0)
        for face_yaw, fx, fy2, L in ((0.0, dt / 2, 0.0, wt), (180.0, -dt / 2, 0.0, wt),
                                     (90.0, 0.0, wt / 2, dt), (-90.0, 0.0, -wt / 2, dt)):
            ff2 = f.sub(fx, fy2, face_yaw)
            curtain_wall(ff2, rng, -L / 2.0 + 40.0, L / 2.0 - 40.0, z0, z1 - 10.0, fh, 190.0,
                         glass="window_dark", lit="window_lit", lit_share=0.32, mull="mullion_light",
                         spandrel="stone_white")
        for sx in (-1.0, 1.0):                  # white corner piers
            for sy in (-1.0, 1.0):
                f.box("apt_pier", "stone_white", sx * (dt / 2.0 - 18.0), sy * (wt / 2.0 - 18.0), z0, z1, 55.0, 55.0)
        if t:                                   # the planted terrace on the slab ring (not the balcony face)
            for side_yaw in (90.0, 180.0, -90.0):
                rad = dt / 2.0 if side_yaw in (0.0, 180.0) else wt / 2.0
                wl = wt if side_yaw in (0.0, 180.0) else dt
                lx, ly = rel(0.0, 0.0, side_yaw, rad + 35.0, 0.0)
                hedge_run(f, rng, lx, ly, z0, wl - 400.0, width=60.0, height=65.0, yaw=side_yaw + 90.0)
                for u in (-wl / 2.0 + 220.0, wl / 2.0 - 220.0):
                    tx, ty = rel(0.0, 0.0, side_yaw, rad + 35.0, u)
                    f.box("terrace_planter", "planter", tx, ty, z0, z0 + 45.0, 90.0, 90.0)
                    garden_tree(f, rng, tx, ty, z0 + 40.0, rng.uniform(330.0, 470.0), kind="column", grate=False)
        for k in range(3):                      # a balcony on every floor of the front face
            z = z0 + k * fh + (2.0 if k == 0 else 0.0)
            bf = f.sub(dt / 2.0, 0.0, 0.0)
            bf.box("apt_balcony", "stone_white", 55.0, 0.0, z - 14.0, z, 110.0, wt * 0.5)
            bf.box("apt_balcony_rail", "rail_glass", 108.0, 0.0, z, z + 100.0, 3.0, wt * 0.5 - 10.0)
            bf.box("apt_balcony_planter", "planter", 70.0, 0.0, z, z + 35.0, 60.0, wt * 0.44)
            for i in range(6):
                bf.ell("apt_balcony_flower", rng.choice(("flower_white", "flower_red", "bloom")), 70.0,
                       -wt * 0.2 + i * wt * 0.08, z + 45.0, 8.0, 8.0, 6.0)
    # the roof garden
    top = H
    wt, dt = W - 2 * inset * (stacks - 1), D - 2 * inset * (stacks - 1)
    f.box("apt_roof_deck", "stone_white", 0.0, 0.0, top - 18.0, top, dt + 70.0, wt + 70.0)   # deck under the roof garden
    for sy in (-1.0, 1.0):
        f.box("roof_parapet", "stone_white", 0.0, sy * (wt / 2.0 - 10.0), top, top + 60.0, dt, 20.0)
        f.box("roof_parapet", "stone_white", sy * (dt / 2.0 - 10.0), 0.0, top, top + 60.0, 20.0, wt)
    pergola(f, rng, 0.0, 0.0, top, dt - 800.0, wt - 800.0, h=280.0)
    for k in range(6):
        a = math.radians(k * 60.0)
        px, py = math.cos(a) * (dt / 2.0 - 300.0), math.sin(a) * (wt / 2.0 - 300.0)
        z = top
        f.box("roof_planter", "planter", px, py, z, z + 70.0, 160.0, 160.0)
        garden_tree(f, rng, px, py, z + 70.0, rng.uniform(400.0, 600.0), kind="bloom", grate=False)
    claim_site(clear, s, 20.0)
    log(f"terrace apartments '{name}' on {block}: {stacks * 3} floors over the lobby, ground {s['mn']:.0f}..{s['mx']:.0f}")
    return s


# ------------------------------------------------------------------ the flower market
def build_market(b, clear, rng, block, name):
    """A covered flower market: white steel columns, a gabled glass roof, two rows of flower stalls with counters,
    buckets, shelves and awnings, a paved aisle and a lit name."""
    cx, cy = block_inner(block)
    fy = front_yaw(block)
    W, D = 5200.0, 3000.0
    spots = [(cx, cy)] + [rel(cx, cy, fy, dx, dy) for dx, dy in ((800, 0), (-800, 0), (0, 1200), (0, -1200))]
    s = find_lot(clear, spots, W, D, 1000.0, fy, f"flower market on {block}")
    if s is None:
        SKIPPED.append(f"flower market {block}")
        return None
    f = site_frame(b, s)
    plinth(f, s)
    f.box("mkt_pave", "pavers", 0.0, 0.0, 0.5, 2.0, W + 240.0, D + 240.0)
    f.box("mkt_aisle", "plinth_cap", 0.0, 0.0, 2.0, 4.0, W - 500.0, 420.0)
    for i in range(6):                          # columns
        x = -W / 2.0 + 300.0 + i * (W - 600.0) / 5.0
        for sy in (-1.0, 1.0):
            f.box("mkt_col", "white_metal", x, sy * (D / 2.0 - 250.0), 2.0, 560.0, 22.0, 22.0)
            f.box("mkt_col_cap", "white_metal", x, sy * (D / 2.0 - 250.0), 560.0, 572.0, 34.0, 34.0)
    for sy in (-1.0, 1.0):
        f.box("mkt_eave", "white_metal", 0.0, sy * (D / 2.0 - 250.0), 540.0, 560.0, W, 18.0)
    f.box("mkt_ridge", "white_metal", 0.0, 0.0, 830.0, 850.0, W, 16.0)
    half = D / 2.0 - 250.0
    pitch = math.degrees(math.atan2(280.0, half))
    slope = math.hypot(half, 280.0)
    for sy in (-1.0, 1.0):
        f.boxc("mkt_roof", "glass_house", 0.0, sy * half / 2.0, 700.0, W + 100.0, slope, 3.0,
               roll=(pitch if sy < 0 else 180.0 - pitch))
        for j in range(5):                      # glazing bars along the slope
            d = 280.0 * (j + 1) / 6.0
            f.boxc("mkt_roof_bar", "mullion_light", 0.0, sy * d * half / 280.0, 840.0 - d,
                   W + 100.0, 6.0, 5.0, roll=(pitch if sy < 0 else 180.0 - pitch))
    for i in range(7):                          # rafters
        x = -W / 2.0 + i * W / 6.0
        for sy in (-1.0, 1.0):
            f.boxc("mkt_rafter", "white_metal", x, sy * half / 2.0, 700.0, 8.0, slope, 6.0,
                   roll=(pitch if sy < 0 else 180.0 - pitch))
    for i in range(8):                          # stalls down both sides
        x = -W / 2.0 + 400.0 + i * (W - 800.0) / 7.0
        for sy in (-1.0, 1.0):
            y = sy * (D / 2.0 - 850.0)
            f.box("stall_counter", "white_trim", x, y, 2.0, 90.0, 520.0, 220.0)
            f.box("stall_counter_top", "marble", x, y, 90.0, 96.0, 540.0, 240.0)
            f.box("stall_shelf", "stone_white", x, y - sy * 40.0, 96.0, 240.0, 500.0, 24.0)
            f.box("stall_back", "stone_white", x, y - sy * 130.0, 2.0, 260.0, 520.0, 16.0)
            f.box("stall_awning", "awning_cream" if i % 2 else "awning_sage", x, y, 306.0, 312.0, 560.0, 300.0)
            f.box("stall_awning_edge", "black", x, y - sy * 150.0, 292.0, 312.0, 560.0, 6.0)
            for k in range(6):                  # buckets of flowers in front of the counter
                bx = x - 210.0 + k * 84.0
                f.cyl("flower_bucket", "steel", bx, y + sy * 170.0, 2.0, 44.0, 17.0)
                f.ell("flower_bunch", rng.choice(("flower_white", "flower_red", "flower_gold", "bloom")),
                      bx, y + sy * 170.0, 66.0, 22.0, 22.0, 28.0)
            for k in range(4):                  # pots on the shelf
                f.cyl("market_pot", "planter", x - 180.0 + k * 120.0, y - sy * 40.0, 240.0, 268.0, 16.0)
                f.ell("market_plant", "box_leaf", x - 180.0 + k * 120.0, y - sy * 40.0, 290.0, 20.0, 20.0, 18.0)
            if i % 2 == 0:                      # a pendant light over each pair of stalls
                f.cyl("mkt_pendant_wire", "black", x, y, 440.0, 680.0, 0.8)
                f.cyl("mkt_pendant", "lantern", x, y, 400.0, 440.0, 14.0)
    f.box("mkt_signboard", "stone_white", W / 2.0 + 90.0, 0.0, 380.0, 520.0, 12.0, 900.0)
    for sy in (-1.0, 1.0):
        f.box("mkt_signpost", "white_metal", W / 2.0 + 90.0, sy * 420.0, 2.0, 380.0, 14.0, 14.0)
    f.text("market_name", name, W / 2.0 + 100.0, 0.0, 450.0, 42.0, (255, 240, 210))
    f.light("market_light", 0.0, 0.0, 500.0, 900.0, 2200.0, (255, 220, 175))
    claim_site(clear, s, 20.0)
    log(f"flower market '{name}' on {block}: glass hall, 16 stalls, ground {s['mn']:.0f}..{s['mx']:.0f}")
    return s


# ------------------------------------------------------------------ uses per block
def assign_uses(blocks):
    """Whole blocks per use from THEMES (each use with a share above zero gets one at least; the rest by largest
    remainder), placed by a fixed seed so a re-run gives the same district."""
    mix = DP.THEMES[THEME]
    n = len(blocks)
    exact = {k: v * n for k, v in mix.items() if v > 0}
    counts = {k: max(1, int(math.floor(x))) for k, x in exact.items()}
    while sum(counts.values()) > n:
        k = max((k for k in counts if counts[k] > 1), key=lambda k: counts[k] - exact[k])
        counts[k] -= 1
    while sum(counts.values()) < n:
        k = max(counts, key=lambda k: exact[k] - counts[k])
        counts[k] += 1
    uses = []
    for k in mix:
        uses += [k] * counts.get(k, 0)
    random.Random(OP.seed(THEME + "-uses")).shuffle(uses)
    return dict(zip(sorted(blocks, key=OP.seed), uses)), counts


class NamePool(list):
    """A kind's shuffled names that never run dry: once the hand-written list is used up, pop() makes a new name from
    NAME_STEMS and the kind's NAME_PATTERNS (seeded, so a re-run names the same). `used` is shared by every pool, so no
    name repeats anywhere in the district."""

    def __init__(self, kind, names, used):
        super().__init__(names)
        self.kind, self.used = kind, used
        self.rng = random.Random(OP.seed(kind + "-more-names"))

    def __bool__(self):
        return True

    def pop(self, *a):
        while list.__len__(self):
            n = list.pop(self, *a)
            if n not in self.used:
                self.used.add(n)
                return n
        pats = NAME_PATTERNS.get(self.kind, ["{s} & {t}"])
        for k in range(1000):
            s, t = self.rng.sample(NAME_STEMS, 2)
            n = self.rng.choice(pats).format(s=s, t=t)
            if k >= 500:
                n = f"{n} No. {k - 498}"
            if n not in self.used:
                self.used.add(n)
                return n
        raise RuntimeError(f"no free {self.kind} name")


def name_pools():
    pools, used = {}, set()
    for kind, names in NAMES.items():
        lst = list(names)
        random.Random(OP.seed(kind + "-names")).shuffle(lst)
        pools[kind] = NamePool(kind, lst, used)
    return pools


# ------------------------------------------------------------------ run
def build_use(local, clear, rng, block, use, pools):
    if use == "conservatory":
        return build_conservatory(local, clear, rng, block, pools["conservatory"].pop()) is not None
    if use == "garden_restaurant":
        return build_restaurant(local, clear, rng, block, pools["restaurant"].pop()) is not None
    if use == "botanical_park":
        return build_park(local, clear, rng, block)
    if use == "terrace_apartments":
        return build_apartments(local, clear, rng, block, pools["apartments"].pop()) is not None
    if use == "flower_market":
        return build_market(local, clear, rng, block, pools["market"].pop()) is not None
    if use == "parking":
        return build_plaza(local, clear, rng, block, pools["cafe"].pop()) is not None
    raise ValueError(f"unknown use {use}")


def run():
    load_materials()            # before anything is destroyed: a missing material stops the run with the old build intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    blocks = DP.theme_blocks(THEME)
    uses, counts = assign_uses(blocks)
    log("theme counts: " + ", ".join(f"{k} {v}" for k, v in counts.items()))
    log("uses: " + ", ".join(f"{bl}={uses[bl]}" for bl in blocks))
    pools = name_pools()
    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    for block in blocks:
        use = uses[block]
        rng = random.Random(OP.seed(block))
        local = Batch()
        try:
            ok = build_use(local, clear, rng, block, use, pools)
            if ok:
                band(local, clear, rng, block, entrance=(use != "botanical_park"))
        except Exception as e:  # noqa: BLE001
            log(f"FAILED on {block} ({use}), nothing from it kept: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"{use} {block} (error)")
            continue
        if ok:
            batch.merge(local)
            bump(use)
        else:
            SKIPPED.append(f"{use} {block} (nothing fitted)")
    batch.flush()
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")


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




