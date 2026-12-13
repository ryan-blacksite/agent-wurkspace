"""park_out_southwest: the neighborhoods with the standalone garage replaced by a hangout plaza (job 308).

SWARM.md job table, row 308, word for word:
"Parking fix on out_southwest.py (base: main): replace the standalone garage with a hangout plaza; see Parking"

SWARM.md, "Parking, beaches and channel mansions (300-324)", word for word:
"- **308 `park_out_southwest`** (`out_southwest.py`): **Replace it:** the `parking` block gets a hangout plaza (the
  script's park builder plus seating clusters, a cafe or bar kiosk, shade and lights, utopia rule), no garage."
"- **Parking (300-317).** Ryan's parking rule is at the top of this file. The parking fix jobs 301-316 each change one
  script's standalone garage, same prefix and folder, base: main, nothing else changed"

This file is `out_southwest.py` (job 39) from main with only its `parking` use changed: the garage builder is gone
and the parking block now builds the script's own park (pond plaza, paths, lawns, playground, trees - `build_park`)
plus a hangout layer on five checked terraces in its lawns: one cafe/bar kiosk facing the nearest park path (open
counter front with stools, back-bar shelves with bottles, a lit name sign, hanging lanterns and a menu board), one
fire-pit lounge, one pergola-shaded bistro terrace and two cafe seating clusters (bistro tables and chairs facing
them, market umbrellas, a bench) - each terrace a paved pad with a stone rim, topiary planters, a lamp post or
bollards, a litter bin and warm light, every footprint checked with Clearance and claimed before anything is built
on it, and placed before the park's path and lawn trees so no tree lands through a terrace. If the pond plaza lot
itself will not fit, the terraces are still tried on their own spots in the block. No garage, deck, ramp or parked
cars are built on the parking block. Everything else in the district (townhome rows, resort apartments and their
lagoon, shop terrace, park block, street rings and forecourts) is unchanged from out_southwest.py. On merge, move
this file over `out_southwest.py` (the fix-job precedent, SWARM.md jobs 119-131, and the park_out_north job 302
precedent) so the district has one builder; until then running it after `out_southwest.py` gives the same result,
as both destroy only oswx_ actors first (see Rules below).

SWARM.md job table, row 39, word for word:
"The neighborhoods: townhomes and resort apartments (southwest district)"

SWARM.md, "Themes for 35, 37, 38 and 39, the Neon District, and the Marina (45-47, 29)", word for word:
"- **39 The neighborhoods:** rows of modern townhomes with small gardens and roof terraces, and resort apartment blocks
  round a big courtyard with a "mini-beach" pool (sand edge, palms, cabanas), gyms and lounges on the ground floor.
  Quiet, gorgeous streets."

SWARM.md, "The city direction", word for word: "**The neighborhoods**: townhomes and resort apartments, quieter
streets, still gorgeous. The southwest district (39)." And the rules for every district job: "whites, greys, glass,
brushed and dark metal, **no browns**, real proportions, invented names and no real brands ... Lit and warm at night is
part of every job here: lit windows, lit signs, uplights on trees and facades, light on the water."

SWARM.md, "35-39. District jobs", word for word (the parts that bind this job):
"build on `district_plan.theme_blocks("<theme>")` with the uses in `district_plan.THEMES["<theme>"]` ... The building
rules in this section still hold: plinths, `EDGE_KEEP`, `outskirts_plan.seed(block)`, skip steep lots. Parks and garages
are the same as before."
"- **Park:** at least one per district: lawns, paths, trees, a playground, benches, a pond or fountain.
- **Parking:** at least one 4-6 deck garage per district (same look as job 24, own prefix)."

What it builds (label prefix oswx_, folder City/Outskirts/Southwest; engine shapes and existing materials only, no new
assets). The blocks are district_plan.theme_blocks("neighborhoods"); uses come from district_plan.THEMES["neighborhoods"]
(whole blocks by share, every use with a share at least one block, placed with outskirts_plan.seed). Every block faces
the district's middle. The resort blocks are tallest next to the Strip (column E, 7-8 storeys) and step down to the
hills (column G, 5-6).
  townhomes: two rows of nine modern three-storey townhomes, one along the block front and one along the back, each
      row on its own plinth. Every home is 6 m wide and 12 m deep, white render, pale stone or grey panel, some set
      back 60 cm for rhythm, with fins between them: a lit door under a canopy with its lit house number, big
      black-framed windows lit warm inside, a glass Juliet rail or a white box frame upstairs, and a roof terrace
      (glass rail, deck, planters, a table, a stair house, some with a pergola). Small front gardens: lawn, a path to
      the door, a low stone wall and hedge, a small tree; a patio at the back. Between the rows, a shared garden: lawn,
      a line of trees, benches, flower beds.
  resort_apartments: white balconied bars round a big courtyard on one plinth: a tall bar along the back, a lower bar
      down each side and a glass pavilion along the front (the lobby under its canopy, a gym and a lounge), with open
      passages at the corners. In the courtyard the "mini-beach" pool: a lagoon of water ringed by a sand beach with a
      stone edge, palms with uplights, loungers and umbrellas on the sand, four cabanas with curtains and day beds,
      bollard lights and a fire-pit lounge. Gyms and lounges fill the bars' ground floors behind lit glass: treadmills
      and weight racks in the gyms, sofas and lamps in the lounges.
  shops: a two-storey neighbourhood shop terrace along the front under one roofline, white and pale stone behind a
      stone arcade (square columns, a lit architrave with each shop's name, downlights, the lit shopfronts set back
      under the upper storey): grocer with produce stands, bakery, cafe, florist with flower buckets, wine shop,
      bookshop. Cafe tables, a car park behind it, and a row of townhomes along the back. (Job 38's shop rows have
      fabric awnings and stepped heights, so the two districts' shops don't repeat.)
  park: the district's park: a paved plaza with an oval pond (stone edge, jets, uplights) and palms and benches round
      it, four paths out to the block edges lined with trees and lamps (steps down from the plaza where the ground
      falls, a path that would need more than 24 risers is skipped and logged), lawns, a playground, sculptures, a
      perimeter walk with street trees.
  parking (the use name in district_plan.THEMES, kept so the block assignment is unchanged): a hangout plaza (job
      308, replacing the old 4-6 deck garage): the park above plus the kiosk and seating terraces described at the
      top of this docstring, with the block ring round it. No garage.
Quiet, gorgeous streets: every block's ring is paved and planted out to the block line, where it meets job 34's
sidewalk: palms and street trees in grates with uplights, benches, bike racks and litter bins, lit by job 34's
kerb lamps.
Whites, greys, glass, brushed and black metal; colour only in fabric, cushions, flowers and goods, and the beach's
sand.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with oswx_, and nothing else. It never
  moves, hides or deletes anything it did not make. Its "Removes" is nothing.
- Every footprint is checked with city_clear.Clearance before anything is placed (footprint, plinth rim and full
  height) and claimed after: buildings, trees, palms, sculptures, benches, tables, cars, racks, the playground.
  Paving checks each tile. A spot that has no ground, is steeper than OP.SLOPE_BUILD or is in the way is skipped and
  logged. Ground comes from Clearance.ground (its own traces, from above everything).
- Every building sits on a stone plinth from under the lowest ground of its footprint and rim to a base above the
  highest, so nothing floats or sinks; every small part stands on the ground traced under it, and everything in the
  resort courtyard stands on the resort's plinth.
- Buildings stay EDGE_KEEP inside the block line. Forecourt pieces (trees, lamps, furniture) stay LINE_KEEP (60 cm)
  inside it, so the street, job 34's sidewalks and its lamps stay clear; the paving runs to PAVE_KEEP (3 cm) inside
  it, so it meets job 34's sidewalk, whose base course ends on the line, with no strip of bare ground between.
- A face that job 34's kerb lamps already light (one of its oroadx_lamp_pole poles in the 5 m outside the line)
  gets no lamps of its own, so there are never two lamp lines 6.5 m apart; the district's own lamps stand on
  interior paths, plazas and car parks, and on any face job 34 left unlit.
- Hangout terraces on the parking block stand on their own paved pads (top 20 cm above the highest sampled ground,
  buried 100 cm under the lowest), are checked and claimed as whole footprints before the kiosk or furniture goes
  on them, and cap their height (500 cm) over the tallest piece on them (lamp posts, kiosk sign). A terrace whose
  ground varies more than 100 cm, has no ground, or is blocked is skipped and logged; the piece it would have
  carried is not built anywhere else.
- A block whose builder fails is logged with its traceback and its partial pieces are dropped.
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part, mesh and material). Lights cast no
  shadows.

Run in the live editor (PC session only, in wave 3, after job 34 out_roads):
    py "Scripts/park_out_southwest.py"
Log: park_out_southwest.txt next to this script.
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

P = "oswx_"
FOLDER = "City/Outskirts/Southwest"
THEME = "neighborhoods"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
TR = "/Game/City/Traffic/"
# Existing materials only, first choice first. A key with no loadable path stops the run before anything is destroyed.
MATS = {
    "stone_white": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "stone_cream": [SF + "MI_SF_StoneLight", SF + "MI_SF_PaleStone"],
    "stone_trim": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "white_trim": ["/Game/City/Plazas/M_PLZ_White", SF + "MI_SF_PaleStone"],
    "plinth": [SF + "MI_SF_Stone", "/Game/City/Plazas/M_PLZ_Stone"],
    "plinth_cap": ["/Game/City/RealBuildings/M_RB_PathGranite", SF + "MI_SF_Stone"],
    "black_marble": ["/Game/Materials/Exterior/M_Ext_BlackMarble", SF + "MI_SF_BlackStone"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete", "/Game/City/Rooftops/M_Roof_Concrete"],
    "window_lit": [SF + "MI_SF_Panel_upper", "/Game/City/Shops/M_SHOP_WarmGlass"],
    "window_dim": [SF + "MI_SF_DimCurtain", SF + "MI_SF_DimBlinds"],
    "window_dark": ["/Game/City/Rooftops/M_Roof_Glass", SF + "MI_SF_GlassUpper"],
    "shop_glass": [SF + "MI_SF_Glass"],
    "glass": [SF + "MI_SF_Glass"],
    "rail_glass": [SF + "MI_SF_Glass"],
    "int_cafe": [SF + "MI_SF_Panel_cafe", SF + "MI_SF_Panel_restaurant"],
    "int_lounge": [SF + "MI_SF_Panel_restaurant", SF + "MI_SF_DimCurtain"],
    "int_library": [SF + "MI_SF_Panel_library", SF + "MI_SF_Panel_upper"],
    "int_lobby": [SF + "MI_SF_Panel_upper_dining", SF + "MI_SF_Panel_upper"],
    "interior_warm": [SF + "MI_SF_Panel_restaurant", SF + "MI_SF_Panel_upper"],
    "interior_floor": ["/Game/City/RealBuildings/M_RB_PathGranite", SF + "MI_SF_Paving"],
    "soffit_glow": ["/Game/Materials/Exterior/M_Ext_WarmDownlight", "/Game/City/RealBuildings/M_RB_DownlightDim"],
    "lantern": ["/Game/City/RealBuildings/M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "mullion": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "mullion_light": ["/Game/City/RealBuildings/M_RB_LightMetal", LX + "M_Lifex_BrushedSteel"],
    "spandrel": [SF + "MI_SF_BlackStone", "/Game/City/Rooftops/M_Roof_Glass"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "roof": ["/Game/Materials/Tower/M_Roof_Membrane", "/Game/City/Rooftops/M_Roof_Grey"],
    "roof_metal": ["/Game/City/Rooftops/M_Roof_Metal", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "grille": ["/Game/Materials/Tower/M_Roof_Grille", "/Game/City/Rooftops/M_Roof_Metal"],
    "awning_stripe": [LX + "M_Lifex_AwningTeal", SF + "MI_SF_AwningCream"],
    "awning_stripe2": [LX + "M_Lifex_AwningRed", SF + "MI_SF_AwningCream"],
    "awning_cream": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "awning_navy": [LX + "M_Lifex_UmbNavy", LX + "M_Lifex_AwningTeal"],
    "awning_sage": [LX + "M_Lifex_UmbSage", LX + "M_Lifex_AwningTeal"],
    "umbrella": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "pavers": [LX + "M_Lifex_PaverField", "/Game/City/RealBuildings/M_RB_Pavers"],
    "pavers_light": ["/Game/Bay/ParkDetail/MI_ParkX_Pave", LX + "M_Lifex_PaverField"],
    "play_pad": [LX + "M_Lifex_PaverBorder", "/Game/City/Plazas/M_PLZ_Concrete"],
    "asphalt": ["/Game/City/RealBuildings/M_RB_PlazaDark", "/Game/City/RealBuildings/M_RB_PathGranite"],
    "line_white": ["/Game/City/Plazas/M_PLZ_White"],
    "lawn": ["/Game/Bay/ParkDetail/MI_ParkX_Grass", "/Game/Bay/MI_Bay_Lawn"],
    "leaf": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_lime", "/Game/Bay/ParkDetail/MI_ParkX_Leaf_plane"],
    "box_leaf": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a", "/Game/Bay/ParkDetail/M_ParkX_HedgeCore"],
    "bark": [LX + "MI_Lifex_BarkDark", "/Game/Bay/ParkDetail/MI_ParkX_BarkDark"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", "/Game/City/Plazas/M_PLZ_Soil"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "bench_wood": [LX + "M_Lifex_BrushedSteel", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "table_top": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "chair": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "water": ["/Game/City/Plazas/M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "jet": ["/Game/City/Plazas/M_PLZ_Jet"],
    "paint_nero": [TR + "M_Traf_Paint_nero"],
    "paint_perla": [TR + "M_Traf_Paint_perla"],
    "paint_argento": [TR + "M_Traf_Paint_argento"],
    "paint_notte": [TR + "M_Traf_Paint_notte"],
    "car_glass": [TR + "M_Traf_Glass"],
    "tyre": [TR + "M_Traf_Tyre"],
    "rim": [TR + "M_Traf_Rim_lux", TR + "M_Traf_Chrome"],
    "head_lamp": [TR + "M_Traf_Head"],
    "tail_lamp": [TR + "M_Traf_Tail"],
    "white_panel": ["/Game/City/Plazas/M_PLZ_White", "/Game/City/Rooftops/M_Roof_White"],
    "grey_panel": ["/Game/City/Plazas/M_PLZ_Concrete", "/Game/City/Rooftops/M_Roof_Grey"],
    "dark_panel": ["/Game/City/Plazas/M_PLZ_StoneDark", SF + "MI_SF_BlackStone"],
    "sign_glow": ["/Game/City/Signage/M_SGN_GlowWhite"],
    "bulb": [LX + "M_Lifex_BulbWarm", "/Game/City/Signage/M_SGN_GlowWarm"],
    "uplight": [LX + "M_Lifex_UplightLens", "/Game/City/Signage/M_SGN_GlowWarm"],
    "art_red": [LX + "M_Lifex_AwningRed", "/Game/City/Traffic/M_Traf_Paint_red"],
    "art_teal": [LX + "M_Lifex_AwningTeal", "/Game/Art/Gallery/Materials/MI_Linen_teal"],
    "goods_red": [LX + "M_Lifex_FruitRed", LX + "M_Lifex_FlowerRed"],
    "goods_green": [LX + "M_Lifex_FruitGreen", LX + "M_Lifex_LeafA"],
    "goods_yellow": [LX + "M_Lifex_FruitYellow", LX + "M_Lifex_FlowerGold"],
    "goods_white": [LX + "M_Lifex_FlowerWhite", "/Game/City/Furniture/M_Furn_White"],
    "flower_red": [LX + "M_Lifex_FlowerRed", LX + "M_Lifex_FruitRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold", LX + "M_Lifex_FruitYellow"],
    "deck": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "palm_bark": ["/Game/Materials/Exterior/M_Ext_PalmBark", LX + "MI_Lifex_BarkDark"],
    "palm_ring": [LX + "MI_Lifex_BarkDark", "/Game/Materials/Exterior/M_Ext_PalmBark"],
    "frond": [LX + "M_Lifex_LeafA", LX + "M_Lifex_LeafB"],
    "sand": ["/Game/Bay/M_Bay_Sand"],
    "pool_water": ["/Game/City/Plazas/M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "linen_chalk": ["/Game/Art/Gallery/Materials/MI_Linen_chalk", "/Game/City/Furniture/M_Furn_White"],
    "linen_navy": ["/Game/Art/Gallery/Materials/MI_Linen_navy", LX + "M_Lifex_UmbNavy"],
    "linen_sage": ["/Game/Art/Gallery/Materials/MI_Linen_sage", LX + "M_Lifex_UmbSage"],
    "linen_teal": ["/Game/Art/Gallery/Materials/MI_Linen_teal", LX + "M_Lifex_AwningTeal"],
    "int_gym": [SF + "MI_SF_Panel_upper", SF + "MI_SF_Panel_boutique"],
    "fire": ["/Game/City/Signage/M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
}


# Invented names only (never a real business). "resort" names the resort blocks, "street" the townhome rows; the
# shop row takes one name of each kind.
NAMES = {
    "resort": ["The Palms at Sandhaven", "Coral Court", "Seabright Residences", "The Lagoon House", "Saltmarsh Gardens",
               "Halcyon Bay Residences", "The Dunes", "Bellwater Court", "Shellcove Residences"],
    "street": ["Larkin Row", "Primrose Mews", "Wyncote Terrace", "Fable Lane", "Juniper Mews", "Calder Row",
               "Hartwell Terrace", "Sorrel Mews", "Avens Row", "Linnet Terrace", "Bramwell Mews", "Tamsin Row"],
    "grocer": ["Hearthside Grocer", "Sunrise Market", "Little Larder"],
    "bakery": ["Crumb & Crust", "Golden Hour Bakery", "Seed & Sift"],
    "cafe": ["Tidepool Coffee", "Cafe Solace", "Driftwood Cafe"],
    "florist": ["Wildbloom Florist", "Stem & Sprig", "Primrose Flowers"],
    "wine": ["Corkline Wines", "The Quiet Vine", "Bottle & Bay"],
    "books": ["Dog-Ear Books", "The Reading Nook", "Leaf & Spine"],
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
LINE_KEEP = 60.0       # forecourt pieces (trees, lamps, furniture) stay this far inside the block line
PAVE_KEEP = 3.0        # paving runs to this far inside it: job 34's sidewalk and its base course end on the line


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


NO_SHADOW = ("glow", "lit", "water", "jet", "lens", "neon", "screen")   # material keys that never cast shadows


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
def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def sample_ground(clear, cx, cy, w, d, yaw=0.0, n=5):
    """(lowest, highest) ground over an n x n grid across a w x d rectangle, or None if any sample has no ground."""
    zs = []
    for i in range(n):
        for j in range(n):
            x, y = rel(cx, cy, yaw, (i / (n - 1.0) - 0.5) * w, (j / (n - 1.0) - 0.5) * d)
            z = clear.ground(x, y)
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
            why = "no ground"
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


def steps_down(f, clear, s, side_y, width, lx=0.0, what="steps", join=False):
    """Steps from the plinth edge at local y = side_y (the -y or +y face) down to the ground in front, when the
    base stands more than 25 cm above it. Treads 34 cm, risers up to 17 cm. The flight's length follows the ground:
    the drop is measured at its foot, which moves out as the flight grows (on a slope falling away the foot lands
    lower than the ground at the plinth). More than 24 risers: capped at 24 (taller risers), or with join=True
    skipped and logged, since the flight couldn't meet the ground at a walkable pitch."""
    sgn = -1.0 if side_y < 0 else 1.0
    edge = sgn * (s["d"] / 2.0 + RIM)
    gz = None
    n = run = 0
    foot = edge + sgn * 120.0
    for _ in range(6):                        # foot of the flight <-> its length, until they agree
        x, y = f.world(lx, foot)
        g = clear.ground(x, y)
        if g is None:
            return 0
        if gz is not None and abs(g - gz) < 2.0:
            gz = min(g, gz)
            break
        gz = g if gz is None else min(g, gz)
        drop = s["base"] - gz
        if drop < 25.0:
            return 0
        n = int(math.ceil(drop / 17.0))
        run = 34.0 * (n - 1)
        foot = edge + sgn * (run + 17.0)
    drop = s["base"] - gz
    if drop < 25.0:
        return 0
    n = int(math.ceil(drop / 17.0))
    if n > 24:
        if join:
            log(f"  {what}: ground falls {drop:.0f} cm in front, more than 24 risers; not joined, skipped")
            SKIPPED.append(what)
            return 0
        log(f"  {what}: ground falls {drop:.0f} cm in front; steps capped at 24")
        n = 24
    rise = drop / n
    run = 34.0 * (n - 1)
    if run < 34.0:
        return 0
    zlo = gz                                  # lowest ground under the flight: treads and cheeks go down past it
    for k in range(5):
        x, y = f.world(lx, edge + sgn * run * k / 4.0)
        g = clear.ground(x, y)
        if g is not None:
            zlo = min(zlo, g)
    x0, x1, y0, y1 = rect_bounds(*f.world(lx, edge + sgn * (run / 2.0 + 2.0)), width + 40.0, run - 4.0, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, zlo - 30.0, s["base"], margin=0.0, what=what):
        return 0
    for k in range(n - 1):                    # tread k stands (k + 1) risers below the base; the last one is the ground
        ly = edge + sgn * (34.0 * k + 17.0)
        f.box("step", "plinth_cap", lx, ly, zlo - s["base"] - 30.0, -rise * (k + 1), width, 34.0)
    for sx in (-1.0, 1.0):                    # cheek walls
        f.box("step_cheek", "plinth", lx + sx * (width / 2.0 + 20.0), edge + sgn * run / 2.0, zlo - s["base"] - 30.0,
              8.0, 40.0, run)
    clear.claim(x0, x1, y0, y1, zlo - 30.0, s["base"])
    bump("step flights")
    return n


# ------------------------------------------------------------------ small parts (all in a Frame, z from the frame)
def tree(f, rng, lx, ly, z0, h, leaf="leaf", bark="bark", grate=True):
    """A street or park tree: a tapering trunk, four limbs, and a layered crown of overlapping leaf masses."""
    r0 = 13.0 + h / 110.0
    f.cyl("tree_trunk", bark, lx, ly, z0 - 20.0, z0 + h * 0.34, r0)
    f.cyl("tree_trunk", bark, lx, ly, z0 + h * 0.34 - 2.0, z0 + h * 0.55, r0 * 0.72)
    for k in range(4):
        a = k * 90.0 + rng.uniform(-25.0, 25.0)
        ln = h * 0.30
        dx, dy = rel(0.0, 0.0, a, ln * 0.35, 0.0)
        f.rod("tree_limb", bark, lx + dx, ly + dy, z0 + h * 0.52, ln, r0 * 0.38, yaw=a, pitch=-55.0 + rng.uniform(-8, 8))
    crown = h * 0.33
    for i in range(9):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(0.15, 0.62) * crown
        dx, dy = rel(0.0, 0.0, a, rr, 0.0)
        zc = z0 + h * rng.uniform(0.62, 0.9)
        s = crown * rng.uniform(0.42, 0.62)
        f.ell("tree_crown", leaf, lx + dx, ly + dy, zc, s, s * rng.uniform(0.85, 1.1), s * 0.72, yaw=a)
    f.ell("tree_crown", leaf, lx, ly, z0 + h * 0.93, crown * 0.55, crown * 0.55, crown * 0.42)
    if grate:
        f.box("tree_grate", "dark_metal", lx, ly, -1.0, 1.5, 150.0, 150.0)
    bump("trees")


def palm(f, rng, lx, ly, z0, h, uplight=True, light=False):
    """A tall palm: a slim ringed trunk with a slight lean, a full crown of drooping fronds, an uplight at its foot."""
    lean = rng.uniform(-4.0, 4.0)
    la = rng.uniform(0.0, 360.0)
    segs = 7
    sh = (h - 60.0) / segs
    x, y = lx, ly
    for k in range(segs):
        r = 21.0 - k * 1.3
        dx, dy = rel(0.0, 0.0, la, math.sin(math.radians(lean)) * sh, 0.0)
        f.cyl("palm_trunk", "palm_bark", x + dx / 2.0, y + dy / 2.0, z0 + k * sh - 2.0, z0 + (k + 1) * sh, r)
        f.cyl("palm_ring", "palm_ring", x + dx, y + dy, z0 + (k + 1) * sh - 6.0, z0 + (k + 1) * sh, r + 2.5)
        x, y = x + dx, y + dy
    top = z0 + h - 60.0
    f.ell("palm_head", "palm_ring", x, y, top + 20.0, 34.0, 34.0, 55.0)
    n = 14
    for k in range(n):                        # each frond arches: a wide inner half, a narrower drooping outer half
        a = k * 360.0 / n + rng.uniform(-8.0, 8.0)
        ln = rng.uniform(320.0, 400.0)
        p = rng.uniform(-5.0, 30.0) if k % 3 == 0 else -rng.uniform(5.0, 30.0)
        p2 = p - rng.uniform(25.0, 40.0)
        l1, l2 = ln * 0.52, ln * 0.52
        rl = rng.uniform(-12.0, 12.0)
        cx, cy = rel(x, y, a, math.cos(math.radians(p)) * l1 / 2.0, 0.0)
        f.boxc("palm_frond", "frond", cx, cy, top + 40.0 + math.sin(math.radians(p)) * l1 / 2.0, l1, 64.0, 4.0,
               yaw=a, pitch=p, roll=rl)
        ex = math.cos(math.radians(p)) * l1
        ez = top + 40.0 + math.sin(math.radians(p)) * l1
        cx, cy = rel(x, y, a, ex + math.cos(math.radians(p2)) * l2 / 2.0, 0.0)
        f.boxc("palm_frond", "frond", cx, cy, ez + math.sin(math.radians(p2)) * l2 / 2.0, l2, 40.0, 4.0,
               yaw=a, pitch=p2, roll=rl)
    if uplight:
        f.cyl("palm_uplight", "uplight", lx, ly, -1.0, 4.0, 18.0)
        if light:
            f.light("palm_light", lx, ly, 120.0, 900.0, 900.0, (255, 214, 170))
    bump("palms")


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
        bf.box("bench_slat", "bench_wood", 22.0 + k * 2.0, 0.0, 58.0 + k * 16.0, 68.0 + k * 16.0, 3.0, 180.0, pitch=0.0)
    for sy in (-80.0, 80.0):
        bf.box("bench_frame", "black", 0.0, sy, 0.0, 46.0, 46.0, 6.0)
        bf.box("bench_frame", "black", 24.0, sy, 46.0, 86.0, 5.0, 6.0)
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


def car(f, lx, ly, z0, yaw, paint):
    """A low luxury saloon, 5.0 m x 1.95 m x 1.42 m: shaped body, glasshouse, wheels with rims, lit lamps."""
    cf = f.sub(lx, ly, yaw, z0)
    cf.box("car_body", paint, 0.0, 0.0, 22.0, 78.0, 500.0, 192.0)
    cf.box("car_body", paint, 160.0, 0.0, 70.0, 86.0, 160.0, 186.0, pitch=-3.0)          # bonnet
    cf.box("car_body", paint, -190.0, 0.0, 70.0, 90.0, 110.0, 186.0)                      # boot deck
    cf.box("car_glass", "car_glass", -25.0, 0.0, 78.0, 128.0, 230.0, 168.0)
    cf.box("car_roof", paint, -35.0, 0.0, 126.0, 142.0, 170.0, 160.0)
    cf.box("car_sill", "black", 0.0, 0.0, 16.0, 26.0, 430.0, 196.0)
    for dx in (-160.0, 158.0):
        for dy in (-84.0, 84.0):
            cf.rod("car_tyre", "tyre", dx, dy, 36.0, 26.0, 36.0, roll=90.0)
            cf.rod("car_rim", "rim", dx, dy + (13.5 if dy > 0 else -13.5), 36.0, 1.5, 24.0, roll=90.0)
    for dy in (-70.0, 70.0):
        cf.box("car_head", "head_lamp", 250.5, dy, 60.0, 72.0, 2.0, 40.0)
        cf.box("car_tail", "tail_lamp", -250.5, dy, 66.0, 76.0, 2.0, 46.0)
    bump("cars")


def red_carpet(f, lx, ly, z0, length, width=180.0, yaw=0.0):
    """A red carpet out from a door, with brass stanchions and ropes down both sides. Runs along local -y of yaw."""
    cf = f.sub(lx, ly, yaw, z0)
    cf.box("carpet", "carpet", 0.0, -length / 2.0, 0.5, 2.0, width, length)
    n = max(2, int(length / 180.0) + 1)
    for sx in (-1.0, 1.0):
        x = sx * (width / 2.0 + 30.0)
        for i in range(n):
            y = -length * i / (n - 1)
            cf.cyl("stanchion", "brass", x, y, 0.0, 4.0, 16.0)
            cf.cyl("stanchion", "brass", x, y, 4.0, 92.0, 2.6)
            cf.ell("stanchion", "brass", x, y, 96.0, 5.0, 5.0, 5.0)
            if i:
                cf.rod("rope", "carpet", x, y + length / (n - 1) / 2.0, 86.0, length / (n - 1) - 8.0, 1.8,
                       roll=90.0)
    bump("red carpets")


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


# ------------------------------------------------------------------ ground-following paving, spots, park parts
def pave_strip(b, clear, f, x0, x1, y0, y1, mk="pavers", tile=300.0):
    """Paving tiles over a local rectangle of frame f, each tilted to the ground under it, sunk to stay closed. A
    tile that would land on something already claimed (steps, a playground pad) is split in four, twice over, so the
    paving runs up to within 75 cm of it instead of leaving a whole tile bare."""
    n = 0
    nx = max(1, int(round((x1 - x0) / tile)))
    ny = max(1, int(round((y1 - y0) / tile)))
    tx, ty = (x1 - x0) / nx, (y1 - y0) / ny
    for i in range(nx):
        for j in range(ny):
            n += pave_tile(b, clear, f, x0 + tx * (i + 0.5), y0 + ty * (j + 0.5), tx, ty, mk, 2)
    bump("paving tiles", n)
    return n


def pave_tile(b, clear, f, lx, ly, tx, ty, mk, splits):
    pts = {}
    for key, (ox, oy) in (("c", (0, 0)), ("xp", (tx / 2, 0)), ("xm", (-tx / 2, 0)), ("yp", (0, ty / 2)),
                          ("ym", (0, -ty / 2))):
        wx, wy = f.world(lx + ox, ly + oy)
        pts[key] = clear.ground(wx, wy)
    wx, wy = f.world(lx, ly)
    bx0, bx1, by0, by1 = rect_bounds(wx, wy, tx, ty, f.yaw)
    if any(v is None for v in pts.values()) or \
            clear.blocked_by(bx0, bx1, by0, by1, pts["c"] - 20.0, pts["c"] + 6.0, margin=0.0):
        # a corner on a claim (no ground there) or the tile in one: split it, so the paving runs up to the claim
        if splits <= 0:
            return 0
        return sum(pave_tile(b, clear, f, lx + sx * tx / 4.0, ly + sy * ty / 4.0, tx / 2.0, ty / 2.0, mk, splits - 1)
                   for sx in (-1.0, 1.0) for sy in (-1.0, 1.0))
    if max(pts.values()) - min(pts.values()) > 120.0:
        return 0
    pitch = math.degrees(math.atan2(pts["xp"] - pts["xm"], tx))      # pitch up: local x rises
    roll = -math.degrees(math.atan2(pts["yp"] - pts["ym"], ty))     # roll up: local y falls, so negate
    b.box(f"pave_{mk}", mk, wx, wy, pts["c"] - 11.0, tx + 4.0, ty + 4.0, 24.0, f.yaw, pitch, roll)
    return 1


JOB34_LAMP = "oroadx_lamp_pole"   # job 34's kerb lamp poles (its actor label for them)


def kerb_lit(clear, f, x_line, u0, u1):
    """True when job 34's kerb lamps already light this face: one of its lamp poles stands in the 5 m outside the
    block line (local x_line, frame f's +x pointing out to the street) between u0 and u1, widened by half job 34's
    25 m lamp spacing so a short face still sees its nearest pole. The district's own edge lamps are then left out,
    so there are not two lamp lines 6.5 m apart."""
    pts = [f.world(x_line + d, u) for d in (150.0, 520.0) for u in (u0 - 1250.0, u1 + 1250.0)]
    q = (min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts),
         -1.0e6, 1.0e6)
    for i in clear._hits(q, 0.0):
        if clear.boxes[i][1].startswith(JOB34_LAMP):
            return True
    return False


def spot_ok(clear, f, lx, ly, hx, hy, h, what):
    """Ground z at a local spot when a box of half sizes hx, hy and height h is clear there (then claimed), else None."""
    wx, wy = f.world(lx, ly)
    z = clear.ground(wx, wy)
    if z is None:
        return None
    x0, x1, y0, y1 = rect_bounds(wx, wy, 2 * hx, 2 * hy, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, z - 10.0, z + h, margin=10.0, what=what):
        return None
    clear.claim(x0, x1, y0, y1, z - 10.0, z + h)
    return z


def cone_down(f, label, mk, lx, ly, z0, z1, r):
    """A cone standing on its point (the underside of a fountain bowl): base at z1, point at z0."""
    x, y = f.world(lx, ly)
    f.b.cone(label, mk, x, y, f.oz + (z0 + z1) / 2.0, z1 - z0, r, f.yaw, 180.0, 0.0)


def playground(b, clear, f, lx, ly, block):
    """A small fenced playground on a soft pad: a swing frame with two seats, a slide tower, a climbing dome.
    The pad is level at the highest ground under it and runs down past the lowest, so no corner floats on a slope.
    Returns the pad's local bounds in f (x0, x1, y0, y1), or None when it was skipped."""
    wx, wy = f.world(lx, ly)
    gs = sample_ground(clear, wx, wy, 1040.0, 840.0, f.yaw)
    if gs is None or gs[1] - gs[0] > 80.0:
        log(f"skip playground {block}: {'no ground' if gs is None else 'ground falls more than 80 cm under it'}")
        return None
    x0, x1, y0, y1 = rect_bounds(wx, wy, 1040.0, 840.0, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, gs[0] - 20.0, gs[1] + 400.0, margin=10.0, what=f"playground {block}"):
        return None
    clear.claim(x0, x1, y0, y1, gs[0] - 20.0, gs[1] + 400.0)
    z = gs[1]
    pf = Frame(b, wx, wy, z, f.yaw)
    pf.box("play_pad", "play_pad", 0.0, 0.0, gs[0] - z - 12.0, 4.0, 1040.0, 840.0)
    for sx in (-1.0, 1.0):                       # low railing round the pad
        pf.box("play_rail", "black", sx * 520.0, 0.0, 4.0, 90.0, 5.0, 840.0)
        pf.box("play_rail", "black", 0.0, sx * 420.0, 4.0, 90.0, 1040.0 if sx > 0 else 700.0, 5.0)
    for sy in (-1.0, 1.0):                       # swing A-frames and top bar
        for lean in (-1.0, 1.0):
            pf.rod("swing_leg", "black", -250.0 + lean * 45.0, sy * 200.0, 125.0, 260.0, 4.5, pitch=lean * 20.0)
    pf.rod("swing_bar", "black", -250.0, 0.0, 250.0, 420.0, 5.0, roll=90.0)
    for sy in (-90.0, 90.0):
        for cy in (-22.0, 22.0):
            pf.box("swing_chain", "steel", -250.0, sy + cy, 50.0, 248.0, 1.5, 1.5)
        pf.box("swing_seat", "black", -250.0, sy, 46.0, 52.0, 24.0, 50.0)
    pf.box("slide_deck", "steel", 200.0, -150.0, 150.0, 158.0, 140.0, 140.0)
    for dx in (-65.0, 65.0):
        for dy in (-65.0, 65.0):
            pf.box("slide_post", "black", 200.0 + dx, -150.0 + dy, 4.0, 250.0, 9.0, 9.0)
    pf.box("slide_roof", "awning_cream", 200.0, -150.0, 250.0, 256.0, 160.0, 160.0)
    for k in range(5):                           # ladder rungs
        pf.box("slide_rung", "steel", 125.0, -150.0, 25.0 + k * 28.0, 29.0 + k * 28.0, 4.0, 60.0)
    sl = math.hypot(260.0, 150.0)
    pf.boxc("slide_chute", "steel", 200.0, -150.0 + 70.0 + 130.0, 80.0, 60.0, sl, 4.0,
            roll=math.degrees(math.atan2(150.0, 260.0)))
    for dx in (-110.0, 110.0):                   # monkey bars: two ladders and the rungs between
        for dy in (-35.0, 35.0):
            pf.box("climb_post", "black", 250.0 + dx, 230.0 + dy, 4.0, 210.0, 6.0, 6.0)
        for k in range(6):
            pf.box("climb_rung", "steel", 250.0 + dx, 230.0, 30.0 + k * 32.0, 33.0 + k * 32.0, 3.0, 70.0)
    for dy in (-35.0, 35.0):
        pf.box("climb_rail", "black", 250.0, 230.0 + dy, 206.0, 212.0, 226.0, 6.0)
    for k in range(7):
        pf.box("climb_rung", "steel", 250.0 - 90.0 + k * 30.0, 230.0, 206.0, 209.0, 3.0, 70.0)
    bump("playgrounds")
    return lx - 520.0, lx + 520.0, ly - 420.0, ly + 420.0


# ================================================================== the neighborhoods
INNER = 6000.0         # a block's buildable square: 90 m less EDGE_KEEP each side
HALF = INNER / 2.0
FACE = HALF + RIM + 50.0
LINE = HALF + OP.EDGE_KEEP - LINE_KEEP      # local x of the block line, less LINE_KEEP
PAVE_LINE = HALF + OP.EDGE_KEEP - PAVE_KEEP  # where the paving stops: it meets job 34's sidewalk at the line
E = 2.0                # paving strips stop this far short of a claim edge
G_FLOOR = 480.0        # shop and resort ground storey, floor to floor
FH = 320.0             # resort storey, floor to floor
BAR_D = 5400.0         # length of a row along the block face
STRIPES = ("awning_stripe", "awning_stripe2", "awning_navy", "awning_sage", "awning_cream")
PAINTS = ("paint_nero", "paint_perla", "paint_argento", "paint_notte")

def block_centre(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def front_yaw(block):
    """Every block faces the district's middle along the longer of the two axes (the middle block faces east,
    toward the Strip)."""
    cx, cy = block_centre(block)
    mx, my = DP.DISTRICTS[THEME]["centre"]
    dx, dy = mx - cx, my - cy
    if abs(dx) < 1000.0 and abs(dy) < 1000.0:
        return 0.0
    if abs(dx) >= abs(dy):
        return 0.0 if dx > 0 else 180.0
    return 90.0 if dy > 0 else -90.0


def face_frames(mf, w, d):
    """The four face frames of a w x d body (x out of each face): front (+x), left (+y), back (-x), right (-y)."""
    return {"front": (mf.sub(w / 2.0, 0.0, 0.0), d), "left": (mf.sub(0.0, d / 2.0, 90.0), w),
            "back": (mf.sub(-w / 2.0, 0.0, 180.0), d), "right": (mf.sub(0.0, -d / 2.0, -90.0), w)}


def bays(L, width=600.0):
    """Shop bays along a face of length L: [(u0, u1)], 30 cm end piers and 50 cm piers between."""
    nb = max(1, int(round(L / width)))
    bw = (L - 60.0) / nb
    return [(-L / 2.0 + 30.0 + bw * i + 25.0, -L / 2.0 + 30.0 + bw * (i + 1) - 25.0) for i in range(nb)], bw


# ------------------------------------------------------------------ facades
def punched(ff, rng, L, z0, z1, floor_h, bay, win_w, win_h, trim="stone_trim", lit_share=0.35, sill_h=90.0,
            lit="window_lit", glass="window_dark"):
    """Punched windows on a solid face (frame x out of the face at 0): a deep dark reveal, glass with a centre
    mullion and a transom, a stone surround with a projecting sill. Each pane lit warm at night by lit_share."""
    nb = max(1, int(L // bay))
    bw = L / nb
    nf = max(1, int(round((z1 - z0) / floor_h)))
    fh = (z1 - z0) / nf
    for k in range(nf):
        zb = z0 + k * fh + sill_h
        zt = zb + min(win_h, fh - sill_h - 30.0)
        for i in range(nb):
            u = -L / 2.0 + bw * (i + 0.5)
            window(ff, rng, u, zb, zt, win_w, trim, lit if rng.random() < lit_share else glass)


def window(ff, rng, u, zb, zt, win_w, trim, pane):
    ff.box("win_reveal", "black", 1.0, u, zb, zt, 2.0, win_w)
    ff.box("win_pane", pane, 2.5, u, zb + 4.0, zt - 4.0, 1.5, win_w - 8.0)
    ff.box("win_mullion", "mullion", 4.0, u, zb, zt, 4.0, 5.0)
    ff.box("win_mullion", "mullion", 4.0, u, zb + (zt - zb) * 0.72, zb + (zt - zb) * 0.72 + 5.0, 4.0, win_w)
    ff.box("win_surround", trim, 4.0, u - win_w / 2.0 - 7.0, zb, zt + 10.0, 8.0, 14.0)
    ff.box("win_surround", trim, 4.0, u + win_w / 2.0 + 7.0, zb, zt + 10.0, 8.0, 14.0)
    ff.box("win_surround", trim, 4.0, u, zt, zt + 12.0, 8.0, win_w + 28.0)
    ff.box("win_sill", trim, 7.0, u, zb - 8.0, zb, 14.0, win_w + 36.0)


def balcony(ff, rng, u, zb, width, depth, slab="white_panel", lit=False):
    """A balcony on a face frame at floor level zb: a slab out `depth` cm, glass rails on its three open sides with a
    brushed steel top rail and black posts, and (lit) a warm soffit light under it."""
    ff.box("balcony_slab", slab, depth / 2.0, u, zb - 24.0, zb + 2.0, depth, width)
    if lit:
        ff.box("balcony_soffit", "soffit_glow", depth / 2.0, u, zb - 25.0, zb - 24.0, depth - 20.0, width - 20.0)
    ff.box("balcony_rail", "rail_glass", depth - 6.0, u, zb + 2.0, zb + 104.0, 2.0, width - 12.0)
    ff.box("balcony_top", "steel", depth - 6.0, u, zb + 104.0, zb + 109.0, 6.0, width)
    for s in (-1.0, 1.0):                       # side rails stop short of the front rail and the corner posts
        ff.box("balcony_rail", "rail_glass", (depth - 10.0) / 2.0, u + s * (width / 2.0 - 6.0), zb + 2.0, zb + 104.0,
               depth - 10.0, 2.0)
        ff.box("balcony_top", "steel", (depth - 9.0) / 2.0, u + s * (width / 2.0 - 3.0), zb + 104.0, zb + 109.0,
               depth - 9.0, 6.0)
        ff.box("balcony_post", "black", depth - 6.0, u + s * (width / 2.0 - 3.0), zb + 2.0, zb + 104.0, 5.0, 5.0)
    bump("balconies")


def door_window(ff, rng, u, zb, width, pane):
    """A tall glazed balcony door with a side light, from just above floor level zb."""
    ff.box("door_reveal", "black", 1.0, u, zb + 4.0, zb + 250.0, 2.0, width)
    ff.box("door_pane", pane, 2.5, u, zb + 8.0, zb + 246.0, 1.5, width - 8.0)
    ff.box("door_mullion", "mullion", 4.0, u - width * 0.18, zb + 4.0, zb + 250.0, 4.0, 5.0)
    ff.box("door_frame", "mullion", 4.0, u, zb + 246.0, zb + 252.0, 4.0, width)


def awning(ff, u0, u1, z_top, mk):
    """A fabric shop awning over a bay: a sloped canopy 2.2 m out, a valance, two folding arms."""
    L = u1 - u0
    uc = (u0 + u1) / 2.0
    ff.boxc("awning", mk, 108.0, uc, z_top - 30.0, 224.0, L - 20.0, 3.0, pitch=-15.0)
    ff.box("awning_valance", mk, 216.0, uc, z_top - 92.0, z_top - 60.0, 2.0, L - 20.0)
    for s in (-1.0, 1.0):
        ff.rod("awning_arm", "black", 108.0, uc + s * (L / 2.0 - 30.0), z_top - 40.0, 228.0, 1.5, pitch=75.0)
    ff.box("awning_box", "black", 6.0, uc, z_top - 6.0, z_top + 10.0, 12.0, L - 10.0)


def roof_top(mf, rng, w, d, H, parapet_mk="white_panel", garden=False):
    """Roof: membrane, parapet on all four sides, plant boxes, and if garden, planters with small trees, a deck,
    tables and a slim pergola."""
    mf.box("roof", "roof", 0.0, 0.0, H, H + 20.0, w - 10.0, d - 10.0)
    for key, (ff, L) in face_frames(mf, w, d).items():
        ff.box("parapet", parapet_mk if parapet_mk != "glass" else "white_panel", -10.0, 0.0, H, H + 110.0, 20.0,
               L + 20.0)
        ff.box("parapet_cap", "stone_trim", -10.0, 0.0, H + 110.0, H + 116.0, 26.0, L + 26.0)
    mf.box("roof_plant", "roof_metal", -w / 4.0, -d / 5.0, H + 20.0, H + 230.0, min(500.0, w / 3.0), min(400.0, d / 4.0))
    mf.box("roof_grille", "grille", -w / 4.0 + min(250.0, w / 6.0) + 1.0, -d / 5.0, H + 40.0, H + 210.0, 2.0, 300.0)
    if garden:
        for k in range(3):
            lx, ly = w / 4.0 - 150.0, -d / 2.0 + d * (k + 1) / 4.0
            mf.box("roof_planter", "planter", lx, ly, H + 20.0, H + 80.0, 160.0, 160.0)
            mf.box("roof_soil", "soil", lx, ly, H + 76.0, H + 79.0, 150.0, 150.0)
            tree(mf, rng, lx, ly, H + 78.0, rng.uniform(380.0, 480.0), grate=False)
        mf.box("roof_deck", "deck", w / 4.0 + 150.0, 0.0, H + 20.0, H + 26.0, 300.0, d * 0.5)
        for k in range(2):
            mf.cyl("roof_table", "table_top", w / 4.0 + 150.0, -150.0 + 300.0 * k, H + 26.0, H + 98.0, 30.0)
        for sy in (-1.0, 1.0):                      # pergola over the deck: four posts and slim beams
            for sx in (-1.0, 1.0):
                mf.box("pergola_post", "black", w / 4.0 + 150.0 + sx * 130.0, sy * d * 0.2, H + 26.0, H + 280.0,
                       8.0, 8.0)
        for k in range(7):
            mf.box("pergola_beam", "black", w / 4.0 + 150.0, -d * 0.2 + k * d * 0.4 / 6.0, H + 280.0, H + 290.0,
                   290.0, 5.0)


ARCADE = 260.0         # depth of the neighbourhood shop terrace's arcade, front columns to shop glass
GAP = 30.0             # between neighbours in a row: cornices and parapet caps (13 cm past a corner) never meet


def row_steps(mf, clear, s, y, width, what, back=False):
    """Steps from the front (+x) or back edge of a row's plinth down to the ground, centred at local y of the row's
    frame: the kit's steps_down on the frame turned so its +y is the row's front."""
    steps_down(mf.sub(0.0, 0.0, -90.0), clear, dict(s, w=s["d"], d=s["w"]), -1.0 if back else 1.0, width, lx=-y,
               what=what)


# ------------------------------------------------------------------ street furniture
def sculpture(f, rng, lx, ly, z0, kind, scale=1.0):
    """Public art on a low stone plinth: 0 stacked turned blocks, 1 a standing ring, 2 a mirror-steel drop,
    3 a fan of tall leaning blades."""
    s = scale
    f.box("art_plinth", "stone_white", lx, ly, z0 - 4.0, z0 + 40.0, 240.0 * s, 240.0 * s)
    f.box("art_plinth_cap", "stone_trim", lx, ly, z0 + 40.0, z0 + 46.0, 250.0 * s, 250.0 * s)
    z = z0 + 46.0
    if kind == 0:
        h = 0.0
        for k in range(5):
            sz = (150.0 - k * 22.0) * s
            hh = (90.0 - k * 8.0) * s
            f.box("art_block", ("steel", "white_panel", "art_teal", "steel", "black")[k], lx, ly, z + h, z + h + hh,
                  sz, sz * 0.6, yaw=rng.uniform(0.0, 90.0))
            h += hh
    elif kind == 1:
        R = 160.0 * s
        mk = rng.choice(("art_red", "steel", "art_teal"))
        n = 28
        for k in range(n):
            t = math.radians(360.0 * (k + 0.5) / n)
            seg = 2.0 * math.pi * R / n + 4.0
            f.rod("art_ring", mk, lx + R * math.cos(t), ly, z + R + 20.0 + R * math.sin(t), seg, 22.0 * s,
                  pitch=math.degrees(t))
        f.box("art_ring_foot", "black", lx, ly, z, z + 24.0, 60.0 * s, 60.0 * s)
    elif kind == 2:
        f.ell("art_drop", "mullion_light", lx, ly, z + 150.0 * s, 110.0 * s, 70.0 * s, 150.0 * s, yaw=rng.uniform(0, 90))
        f.ell("art_drop", "mullion_light", lx, ly, z + 330.0 * s, 50.0 * s, 35.0 * s, 70.0 * s)
    else:
        mk = rng.choice(("white_panel", "art_teal", "steel"))
        for k in range(5):
            a = -40.0 + k * 20.0
            h = (380.0 + 60.0 * math.sin(k)) * s
            f.boxc("art_blade", mk, lx, ly, z + h / 2.0 - 10.0, 16.0 * s, 60.0 * s, h, yaw=a, pitch=(k - 2) * 6.0)
    for k in range(2):                                   # uplights in the plinth top
        f.cyl("art_uplight", "uplight", lx + (k * 2 - 1) * 90.0 * s, ly - 90.0 * s, z0 + 46.0, z0 + 48.0, 8.0)
    bump("sculptures")


def art_at(b, clear, rng, f, lx, ly, block, kind=None, scale=1.0):
    z = spot_ok(clear, f, lx, ly, 140.0 * scale, 140.0 * scale, 560.0 * scale, f"sculpture {block}")
    if z is None:
        return False
    sculpture(Frame(b, *f.world(lx, ly), z, f.yaw), rng, 0.0, 0.0, 0.0, rng.randrange(4) if kind is None else kind,
              scale)
    return True


def tree_at(b, clear, rng, f, lx, ly, block, h=None, half=170.0, what="street tree", light=False, grate=True):
    z = spot_ok(clear, f, lx, ly, half, half, 1300.0, f"{what} {block}")
    if z is None:
        return False
    tf = Frame(b, *f.world(lx, ly), z, f.yaw)
    tree(tf, rng, 0.0, 0.0, 0.0, rng.uniform(780.0, 1050.0) if h is None else h,
         leaf=rng.choice(("leaf", "leaf", "leaf2")), grate=grate)
    tf.cyl("tree_uplight", "uplight", 45.0, 0.0, 0.0, 3.0, 9.0)
    if light:
        tf.light("tree_light", 0.0, 0.0, 300.0, 500.0, 900.0, (255, 220, 180))
    return True


def palm_at(b, clear, rng, f, lx, ly, block, light=False):
    z = spot_ok(clear, f, lx, ly, 120.0, 120.0, 1100.0, f"street palm {block}")
    if z is None:
        return False
    pf = Frame(b, *f.world(lx, ly), z, f.yaw)
    pf.box("palm_grate", "dark_metal", 0.0, 0.0, -1.0, 1.5, 150.0, 150.0)
    palm(pf, rng, 0.0, 0.0, 0.0, rng.uniform(750.0, 950.0), uplight=True, light=light)
    return True


def lamp_at(b, clear, f, lx, ly, block):
    z = spot_ok(clear, f, lx, ly, 30.0, 30.0, 470.0, f"lamp {block}")
    if z is not None:
        lamp_post(Frame(b, *f.world(lx, ly), z, f.yaw), 0.0, 0.0, 0.0)


def bench_at(b, clear, f, lx, ly, yaw, block):
    hx, hy = (40.0, 100.0) if abs(math.cos(math.radians(yaw))) > 0.5 else (100.0, 40.0)
    z = spot_ok(clear, f, lx, ly, hx, hy, 100.0, f"bench {block}")
    if z is not None:
        bench(Frame(b, *f.world(lx, ly), z, f.yaw), 0.0, 0.0, 0.0, yaw)


def bike_rack(f, lx, ly, z0, n=4):
    """Brushed steel hoop stands in a row along local y, each a bent hoop of three rods."""
    for i in range(n):
        y = ly + (i - (n - 1) / 2.0) * 80.0
        for s in (-1.0, 1.0):
            f.box("rack_hoop", "steel", lx + s * 30.0, y, z0 - 3.0, z0 + 72.0, 5.0, 5.0)
        f.rod("rack_hoop", "steel", lx, y, z0 + 74.0, 66.0, 2.6, pitch=90.0)
    bump("bike racks")


def litter_bin(f, lx, ly, z0):
    """A black steel litter bin with a lid and a brushed band."""
    f.cyl("bin_body", "black", lx, ly, z0 - 2.0, z0 + 90.0, 26.0)
    f.cyl("bin_band", "steel", lx, ly, z0 + 70.0, z0 + 78.0, 27.0)
    f.cyl("bin_lid", "black", lx, ly, z0 + 90.0, z0 + 98.0, 28.0)
    bump("litter bins")


def furniture_at(b, clear, f, lx, ly, kind, block):
    if kind == "rack":
        z = spot_ok(clear, f, lx, ly, 50.0, 170.0, 100.0, f"bike rack {block}")
        if z is not None:
            bike_rack(Frame(b, *f.world(lx, ly), z, f.yaw), 0.0, 0.0, 0.0)
    else:
        z = spot_ok(clear, f, lx, ly, 30.0, 30.0, 100.0, f"litter bin {block}")
        if z is not None:
            litter_bin(Frame(b, *f.world(lx, ly), z, f.yaw), 0.0, 0.0, 0.0)


def sidewalk_band(b, clear, rng, f, block, x0, u0, u1, cafe=False):
    """One face of the block from local x0 to the block line, u0..u1 along it: paving, street trees in grates with
    uplights at the line, lamps between (only where job 34's kerb lamps don't already light the face), and
    furniture (benches, bike racks, bins), or cafe tables under the awnings when cafe."""
    pave_strip(b, clear, f, x0, PAVE_LINE, -PAVE_LINE if u0 <= -LINE else u0, PAVE_LINE if u1 >= LINE else u1,
               mk="pavers")                      # out to job 34's sidewalk, which runs to the block line
    lit = kerb_lit(clear, f, LINE + LINE_KEEP, u0, u1)
    if lit:
        bump("faces lit by job 34's lamps")
    u = u0 + 450.0
    k = 0
    while u < u1 - 300.0:
        if k % 2 == 0:                               # palms and street trees in turn
            palm_at(b, clear, rng, f, LINE - 260.0, u, block, light=(k % 4 == 0))
        else:
            tree_at(b, clear, rng, f, LINE - 260.0, u, block, light=(k % 4 == 1))
        if u + 400.0 > u1 - 200.0:                   # nothing between the last tree and the band's end
            pass
        elif k % 2 == 1:
            if not lit:
                lamp_at(b, clear, f, LINE - 260.0, u + 400.0, block)
        elif k % 4 == 0:
            furniture_at(b, clear, f, LINE - 260.0, u + 400.0, "bin", block)
        else:
            furniture_at(b, clear, f, LINE - 330.0, u + 400.0, "rack", block)
        u += 800.0
        k += 1
    if cafe:
        cafe_tables(b, clear, rng, f, block, x0, u0, u1)
    else:
        for ly in (u0 + (u1 - u0) * 0.3, u0 + (u1 - u0) * 0.7):
            bench_at(b, clear, f, LINE - 700.0, ly, 0.0, block)       # faces the building (local -x)


def cafe_tables(b, clear, rng, f, block, x0, u0, u1):
    """Two lines of cafe tables along a shop front from local x0 out: the inner line under the awnings, the outer
    under market umbrellas."""
    u = u0 + 600.0
    while u < u1 - 600.0:
        for j in range(2):
            lx = x0 + 140.0 + j * 300.0
            z = spot_ok(clear, f, lx, u, 120.0, 120.0, 280.0, f"cafe table {block}")
            if z is not None:
                bistro_set(Frame(b, *f.world(lx, u), z, f.yaw), rng, 0.0, 0.0, 0.0,
                           umbrella=(None if j == 0 else rng.choice(("umbrella", "awning_navy", "awning_sage"))),
                           chairs=rng.choice((2, 3, 4)))
        u += 520.0


def lawn_around(b, clear, f, x0, x1, y0, y1, hole, mk="lawn"):
    """Turf over a local rectangle, laid in strips round a hole (a playground pad's bounds, or None) so no tile is
    dropped short of the pad's edge."""
    if hole is None:
        pave_strip(b, clear, f, x0, x1, y0, y1, mk=mk)
        return
    hx0, hx1, hy0, hy1 = hole
    pave_strip(b, clear, f, x0, hx0 - E, y0, y1, mk=mk)
    pave_strip(b, clear, f, hx1 + E, x1, y0, y1, mk=mk)
    pave_strip(b, clear, f, hx0 - E, hx1 + E, y0, hy0 - E, mk=mk)
    pave_strip(b, clear, f, hx0 - E, hx1 + E, hy1 + E, y1, mk=mk)


def ring(b, clear, rng, f, block, x0, x_back, cafe_front=False, cafe_back=False):
    """The block's ring to the block line on all four sides: the front band from x0, the back band from x_back
    (both full width), and the two side bands between them, each with trees, lamps and furniture."""
    sidewalk_band(b, clear, rng, f, block, x0, -LINE, LINE, cafe=cafe_front)
    bf = Frame(b, f.ox, f.oy, 0.0, f.yaw + 180.0)
    sidewalk_band(b, clear, rng, bf, block, x_back, -LINE, LINE, cafe=cafe_back)
    for yaw in (90.0, -90.0):
        sf = Frame(b, f.ox, f.oy, 0.0, f.yaw + yaw)
        # along each side frame's y: the left band (yaw +90) runs from -x0 to x_back, the right one from -x_back to x0
        u0, u1 = (-x0, x_back) if yaw > 0 else (-x_back, x0)
        sidewalk_band(b, clear, rng, sf, block, FACE, u0 + E, u1 - E)


def fill_between(b, clear, f, xs):
    """Paving for each row's band of the inner square: for each band (x0, x1, half width in y of its claim, or None
    when its row was skipped), the two strips past the claim's ends out to FACE, or the whole band."""
    for x0, x1, hw in xs:
        if hw is None:
            pave_strip(b, clear, f, x0 + E, x1 - E, -FACE, FACE)
            continue
        pave_strip(b, clear, f, x0 + E, x1 - E, hw + E, FACE)
        pave_strip(b, clear, f, x0 + E, x1 - E, -FACE, -hw - E)


# ------------------------------------------------------------------ townhomes
TW = 600.0             # a townhome's width along the row
TD = 1200.0            # its depth
TG = 340.0             # ground floor, floor to floor
TU = 310.0             # upper floors
T_ROW_W = 1900.0       # a row's plot depth (local x): back patio 250, the house 1200, the front garden 450
T_HOUSE = (-700.0, 500.0)   # the house's back and front faces in the row's frame (local x), before any setback
T_UNITS = 9            # homes in a row (9 x 6 m = BAR_D)
T_SKINS = ("white_panel", "white_panel", "stone_white", "stone_cream", "grey_panel")


def modern_window(ff, rng, u, zb, zt, width, pane=None, sill="white_trim"):
    """A big black-framed window on a face frame: a dark reveal, one pane (lit warm inside by chance, or as given),
    a slim black frame on all four sides and a mullion, a thin white sill."""
    pane = pane or ("window_lit" if rng.random() < 0.45 else ("window_dim" if rng.random() < 0.3 else "window_dark"))
    ff.box("tw_reveal", "black", 1.0, u, zb, zt, 2.0, width)
    ff.box("tw_pane", pane, 2.5, u, zb + 5.0, zt - 5.0, 1.5, width - 10.0)
    for s in (-1.0, 1.0):
        ff.box("tw_frame", "mullion", 4.0, u + s * (width / 2.0 - 2.5), zb, zt, 5.0, 5.0)
    ff.box("tw_frame", "mullion", 4.0, u, zb, zb + 5.0, 5.0, width - 10.0)
    ff.box("tw_frame", "mullion", 4.0, u, zt - 5.0, zt, 5.0, width - 10.0)
    if width > 200.0:
        ff.box("tw_frame", "mullion", 4.0, u, zb + 5.0, zt - 5.0, 5.0, 4.0)
    ff.box("tw_sill", sill, 5.0, u, zb - 6.0, zb, 10.0, width + 10.0)


def townhome(b, rng, rf, yc, back_x, front_x, mk, number, end, roof_kind):
    """One three-storey modern townhome in row frame rf (front +x), centred at y = yc, from back_x to front_x.
    end is "left", "right" or None (its exposed side). roof_kind 0, 1 or 2: a deck, a deck with a pergola, or a
    planted terrace."""
    H = TG + 2 * TU
    D = front_x - back_x
    xc = (back_x + front_x) / 2.0
    hf = rf.sub(xc, yc, 0.0)
    hf.box("house", mk, 0.0, 0.0, 0.0, H, D, TW)
    faces = face_frames(hf, D, TW)
    ff, L = faces["front"]
    ud = -L / 2.0 + 105.0                      # the door, at the left of the front
    ff.box("door_reveal", "black", 1.0, ud, 4.0, 244.0, 2.0, 120.0)
    ff.box("door", "dark_panel", 2.5, ud, 8.0, 236.0, 3.0, 100.0)
    ff.box("door_handle", "steel", 5.0, ud + 32.0, 90.0, 190.0, 3.0, 3.0)
    ff.box("door_light", "glass", 2.5, ud + 58.0, 8.0, 236.0, 2.0, 14.0)
    canopy(ff, 0.0, ud, 262.0, 110.0, 190.0, posts=False, edge="steel", yaw=90.0)
    ff.box("number_plate", "sign_glow", 1.0, ud + 75.0, 196.0, 226.0, 2.0, 34.0)
    ff.text("house_number", str(number), 2.5, ud + 75.0, 211.0, 18.0, (28, 28, 30))
    modern_window(ff, rng, 85.0, 60.0, 272.0, L - 270.0)          # the living room
    up = 0.0
    for k in range(2):
        zb = TG + k * TU
        if k == 0:
            modern_window(ff, rng, up, zb + 15.0, zb + 270.0, L - 130.0)
            if roof_kind == 1:                 # a white box frame round the first floor glazing
                ff.box("box_frame", "white_panel", 22.0, up, zb + 270.0, zb + 292.0, 44.0, L - 70.0)
                ff.box("box_frame", "white_panel", 22.0, up, zb - 12.0, zb + 10.0, 44.0, L - 70.0)
                for s in (-1.0, 1.0):
                    ff.box("box_frame", "white_panel", 22.0, up + s * (L / 2.0 - 46.0), zb + 10.0, zb + 270.0,
                           44.0, 22.0)
            else:                              # a glass Juliet rail
                ff.box("juliet_rail", "rail_glass", 10.0, up, zb + 15.0, zb + 115.0, 2.0, L - 150.0)
                ff.box("juliet_top", "steel", 10.0, up, zb + 115.0, zb + 120.0, 5.0, L - 140.0)
        else:
            for u in (-L / 4.0, L / 4.0):
                modern_window(ff, rng, u, zb + 70.0, zb + 260.0, L / 2.0 - 90.0)
    bk, Lb = faces["back"]
    modern_window(bk, rng, -60.0, 8.0, 250.0, Lb - 200.0, pane="window_lit" if rng.random() < 0.6 else None)
    for k in range(2):
        zb = TG + k * TU
        modern_window(bk, rng, 0.0, zb + 70.0, zb + 260.0, Lb - 220.0)
    if end:
        sf, Ls = faces[end]
        for k in range(3):
            zb = k * TU + (0.0 if k == 0 else TG - TU)
            modern_window(sf, rng, Ls / 4.0, zb + 80.0, zb + 250.0, 140.0)
    # the roof terrace
    hf.box("roof", "roof", 0.0, 0.0, H, H + 20.0, D - 10.0, TW - 10.0)
    hf.box("terrace_deck", "deck", D / 2.0 - 230.0, 0.0, H + 20.0, H + 26.0, 400.0, TW - 50.0)
    ff.box("terrace_upstand", mk, -10.0, 0.0, H, H + 40.0, 20.0, L)
    ff.box("terrace_rail", "rail_glass", -10.0, 0.0, H + 40.0, H + 140.0, 2.0, L - 20.0)
    ff.box("terrace_top", "steel", -10.0, 0.0, H + 140.0, H + 145.0, 6.0, L - 20.0)
    bk.box("parapet", mk, -10.0, 0.0, H, H + 110.0, 20.0, Lb)
    if end:
        sf, Ls = faces[end]
        sf.box("parapet", mk, -10.0, 0.0, H, H + 110.0, 20.0, Ls - 40.0)
    hf.box("stair_house", mk, -D / 2.0 + 140.0, -TW / 4.0, H + 20.0, H + 270.0, 240.0, TW / 2.0 - 30.0)
    sh = hf.sub(-D / 2.0 + 260.0, -TW / 4.0, 0.0)
    sh.box("stair_door", "window_lit" if rng.random() < 0.5 else "glass", 1.0, 0.0, H + 26.0, H + 240.0, 2.0, 90.0)
    planter_bed(hf.sub(D / 2.0 - 60.0, 0.0, 90.0), rng, 0.0, 0.0, H + 26.0, TW - 120.0, 50.0,   # along the front rail
                flowers=rng.choice(("flower_white", "flower_red", "flower_gold")))
    if roof_kind == 2:
        for k in range(2):
            hf.box("roof_planter", "planter", D / 2.0 - 360.0, -TW / 2.0 + 150.0 + k * 300.0, H + 26.0, H + 86.0,
                   110.0, 110.0)
            hf.box("roof_soil", "soil", D / 2.0 - 360.0, -TW / 2.0 + 150.0 + k * 300.0, H + 82.0, H + 85.0,
                   100.0, 100.0)
            tree(hf, rng, D / 2.0 - 360.0, -TW / 2.0 + 150.0 + k * 300.0, H + 84.0, rng.uniform(300.0, 380.0),
                 leaf="leaf2", grate=False)
    else:
        bistro_set(hf, rng, D / 2.0 - 260.0, TW / 6.0, H + 26.0, umbrella=None, chairs=2)
    if roof_kind == 1:
        px = D / 2.0 - 260.0
        for sx in (-1.0, 1.0):
            for sy in (-1.0, 1.0):
                hf.box("pergola_post", "black", px + sx * 150.0, sy * (TW / 2.0 - 40.0), H + 26.0, H + 270.0, 8.0, 8.0)
        for k in range(8):
            hf.box("pergola_beam", "black", px, -TW / 2.0 + 40.0 + k * (TW - 80.0) / 7.0, H + 270.0, H + 280.0,
                   310.0, 5.0)
    bump("townhomes")
    return H


def front_garden(rf, rng, yc, front_x, x_end, door_u, small_tree):
    """A townhome's front garden on the row's plinth, from its front face to the plinth edge: a lawn, a pale path to
    the door, a low stone wall along the street with a gap for the path and a clipped hedge behind it, and a small
    tree or a topiary."""
    pu = yc + door_u
    depth = x_end - front_x
    xm = (front_x + x_end) / 2.0
    rf.box("garden_path", "pavers_light", xm, pu, 0.5, 2.5, depth, 110.0)
    lw = (TW / 2.0 + yc) - (pu + 55.0)          # the lawn beside the path (the door is at the home's left)
    rf.box("garden_lawn", "lawn", xm - 35.0, pu + 55.0 + lw / 2.0, 0.5, 2.5, depth - 70.0, lw)
    rw = (pu - 55.0) - (yc - TW / 2.0)
    if rw > 5.0:
        rf.box("garden_lawn", "lawn", xm - 35.0, yc - TW / 2.0 + rw / 2.0, 0.5, 2.5, depth - 70.0, rw)
    wl = TW - 130.0                              # the wall and hedge, stopping at the path
    wy = pu + 65.0 + wl / 2.0 - 10.0
    rf.box("garden_wall", "stone_white", x_end - 20.0, wy, 0.5, 55.0, 40.0, wl - 20.0)
    rf.box("garden_wall_cap", "stone_trim", x_end - 20.0, wy, 55.0, 60.0, 46.0, wl - 14.0)
    rf.box("hedge", "box_leaf", x_end - 75.0, wy, 2.5, 95.0, 50.0, wl - 40.0)
    if small_tree:
        tree(rf, rng, front_x + 170.0, yc + TW / 2.0 - 140.0, 2.5, rng.uniform(420.0, 520.0), leaf="leaf2",
             grate=False)
        rf.cyl("garden_uplight", "uplight", front_x + 215.0, yc + TW / 2.0 - 140.0, 2.5, 4.5, 8.0)
    else:
        topiary(rf, front_x + 170.0, yc + TW / 2.0 - 140.0, 2.5, kind=rng.randrange(3), size=0.9)


def townhome_row(b, clear, rng, f, block, lx, numbers, street, back=False):
    """A row of T_UNITS townhomes on one plinth along a block face, front gardens to the street (local +x of f, or -x
    when back), patios to the shared garden. Returns the site, or None."""
    H = TG + 2 * TU + 300.0
    s = find_lot(clear, [f.world(lx, 0.0)], T_ROW_W, BAR_D, H, f.yaw + (180.0 if back else 0.0),
                 f"townhomes on {block}")
    if s is None:
        SKIPPED.append(f"townhome row on {block}")
        return None
    rf = site_frame(b, s)
    plinth(rf, s)
    mid = -BAR_D / 2.0 + TW * (T_UNITS // 2 + 0.5)       # steps to the middle home's path and patio, before the claim
    row_steps(rf, clear, s, mid - TW / 2.0 + 105.0, 160.0, f"garden steps {block}")
    row_steps(rf, clear, s, mid, 200.0, f"patio steps {block}", back=True)
    claim_site(clear, s, 20.0)
    x_end = T_ROW_W / 2.0
    skins = []
    for i in range(T_UNITS):
        yc = -BAR_D / 2.0 + TW * (i + 0.5)
        setback = 60.0 if (i % 3 == 1) else 0.0
        mk = rng.choice(T_SKINS)
        while skins and mk == skins[-1]:        # neighbours never share a skin
            mk = rng.choice(T_SKINS)
        skins.append(mk)
        front_x = T_HOUSE[1] - setback
        end = "right" if i == 0 else ("left" if i == T_UNITS - 1 else None)
        townhome(b, rng, rf, yc, T_HOUSE[0], front_x, mk, numbers[i], end, rng.randrange(3))
        front_garden(rf, rng, yc, front_x, x_end, -TW / 2.0 + 105.0, i % 2 == 0)
        px = (T_HOUSE[0] - T_ROW_W / 2.0) / 2.0  # the back patio
        rf.box("patio", "pavers_light", px, yc, 0.5, 2.5, T_HOUSE[0] + T_ROW_W / 2.0 - 4.0, TW - 4.0)
        if i % 2 == 1:
            planter_bed(rf, rng, px, yc + TW / 2.0 - 60.0, 2.5, 180.0, 50.0, flowers="flower_white")
    for i in range(T_UNITS + 1):               # fins between the homes (and at both ends), proud of the front-most
        y = -BAR_D / 2.0 + TW * i
        fronts = [T_HOUSE[1] - (60.0 if (j % 3 == 1) else 0.0) for j in (i - 1, i) if 0 <= j < T_UNITS]
        fx = max(fronts)
        rf.box("fin", "white_panel", fx + 10.0, y + (12.0 if i == 0 else -12.0 if i == T_UNITS else 0.0), 0.0,
               TG + 2 * TU + 40.0, 60.0, 24.0)
        if 0 < i < T_UNITS:                    # a privacy screen between the roof terraces, a hedge between gardens
            rf.box("terrace_screen", "white_panel", (T_HOUSE[0] + fx) / 2.0, y, TG + 2 * TU, TG + 2 * TU + 180.0,
                   fx - T_HOUSE[0] - 20.0, 16.0)
            rf.box("garden_hedge", "box_leaf", (fx + 40.0 + x_end - 100.0) / 2.0, y, 2.5, 90.0,
                   x_end - 100.0 - fx - 40.0, 30.0)
    wy = -BAR_D / 2.0 + TW / 2.0 + (-TW / 2.0 + 105.0) + 65.0 + (TW - 130.0) / 2.0 - 10.0
    rf.text("row_name", street.upper(), x_end + 1.5, wy, 30.0, 12.0, (28, 28, 30))   # on the first garden wall
    log(f"  {street} on {block}: {T_UNITS} townhomes, numbers {numbers[0]}-{numbers[-1]}")
    return s


def garden_court(b, clear, rng, f, block, xa, xb, ya=-FACE, yb=FACE):
    """The shared garden between two rows of townhomes (local x xa..xb): paths along both rows, a lawn, a line of
    trees down the middle with benches, flower beds between them."""
    rim = 250.0
    pave_strip(b, clear, f, xa, xa + rim, ya, yb, mk="pavers_light")
    pave_strip(b, clear, f, xb - rim, xb, ya, yb, mk="pavers_light")
    pave_strip(b, clear, f, xa + rim, xb - rim, ya, yb, mk="lawn")
    xm = (xa + xb) / 2.0
    y = ya + 600.0
    k = 0
    while y < yb - 600.0:
        if tree_at(b, clear, rng, f, xm, y, block, h=rng.uniform(650.0, 850.0), half=200.0, what="garden tree",
                   grate=False):
            if k % 2 == 0:
                bench_at(b, clear, f, xm + (260.0 if k % 4 == 0 else -260.0), y + 450.0,
                         0.0 if k % 4 == 0 else 180.0, block)
            else:
                z = spot_ok(clear, f, xm, y + 520.0, 60.0, 130.0, 120.0, f"flower bed {block}")
                if z is not None:
                    planter_bed(Frame(b, *f.world(xm, y + 520.0), z, f.yaw + 90.0), rng, 0.0, 0.0, 0.0, 240.0, 90.0,
                                flowers=rng.choice(("flower_red", "flower_gold", "flower_white")))
        y += 1050.0
        k += 1


def build_townhomes(b, clear, rng, block, streets):
    cx, cy = block_centre(block)
    f = Frame(b, cx, cy, 0.0, front_yaw(block))
    xf = HALF - RIM - T_ROW_W / 2.0
    cf0 = xf - T_ROW_W / 2.0 - RIM - 20.0
    first = rng.randint(1, 20) * 2
    s1 = townhome_row(b, clear, rng, f, block, xf, [first + 2 * i for i in range(T_UNITS)],
                      streets.pop() if streets else "Garden Row")
    s2 = townhome_row(b, clear, rng, f, block, -xf, [first + 1 + 2 * i for i in range(T_UNITS)],
                      streets.pop() if streets else "Garden Row", back=True)
    if s1 is None and s2 is None:
        return False
    garden_court(b, clear, rng, f, block, -cf0 + E, cf0 - E)
    edge = HALF + 20.0
    hw = BAR_D / 2.0 + RIM + 20.0
    fill_between(b, clear, f, [(cf0, edge, hw if s1 else None), (-edge, -cf0, hw if s2 else None)])
    ring(b, clear, rng, f, block, edge + E, edge + E)
    return True


# ------------------------------------------------------------------ the resort
RESORT_STOREYS = {"E": (7, 8), "F": (6, 7), "G": (5, 6)}
R_SITE = 5700.0        # the resort's plinth footprint (its rim reaches HALF)
R_BACK = (-2850.0, -1350.0)      # the back bar (local x), full width
R_SIDE = (-750.0, 2850.0)        # the side bars (local x), at |y| 1350..2850
R_SIDE_Y = (1350.0, 2850.0)
R_PAV = (1850.0, 2850.0)         # the front pavilion (local x), |y| < 750
R_PAV_HY = 750.0
R_POOL = (250.0, 0.0)            # the lagoon's centre; its water and beach are ellipses
R_WATER = (860.0, 660.0)
R_SAND = (1150.0, 950.0)
SOFA = ("linen_chalk", "linen_navy", "linen_sage", "linen_teal")


def facade_resort(ff, rng, L, z0, z1, every_floor=True, lit_share=0.4):
    """White resort balconies: on every floor above the first a balcony along the face (slab, glass rails, steel top
    rail, some lit soffits), behind it glazed doors and windows in turn."""
    nb = max(1, int(L // 300.0))
    bw = L / nb
    nf = max(1, int(round((z1 - z0) / FH)))
    for k in range(nf):
        zf = z0 + k * FH
        for i in range(nb):
            u = -L / 2.0 + bw * (i + 0.5)
            pane = "window_lit" if rng.random() < lit_share else ("window_dim" if rng.random() < 0.3 else "window_dark")
            if k > 0 and i % 2 == 0:
                door_window(ff, rng, u, zf, min(200.0, bw - 70.0), pane)
            else:
                window(ff, rng, u, zf + 90.0, zf + 265.0, min(170.0, bw - 100.0), "white_trim", pane)
        if k > 0 and (every_floor or k % 2 == 1):
            balcony(ff, rng, 0.0, zf, L - 30.0, 160.0, slab="white_panel", lit=rng.random() < 0.35)


def gym_kit(ff, rng, u0, u1):
    """Gym equipment in a lit bay behind glass (face frame, the room from x -350 to -30): treadmills facing the glass,
    a weight rack along the back wall, mats."""
    n = max(1, int((u1 - u0) // 130.0))
    for i in range(n):
        u = u0 + (u1 - u0) * (i + 0.5) / n
        if i % 3 == 2:
            ff.box("gym_rack", "black", -300.0, u, 1.0, 160.0, 40.0, 90.0)
            for k in range(3):
                ff.box("gym_weights", "steel", -280.0, u, 30.0 + k * 45.0, 46.0 + k * 45.0, 30.0, 80.0)
            ff.box("gym_mat", "dark_panel", -160.0, u, 1.0, 3.0, 160.0, 80.0)
        else:
            ff.box("treadmill_deck", "black", -170.0, u, 1.0, 22.0, 170.0, 70.0)
            ff.box("treadmill_belt", "dark_panel", -170.0, u, 22.0, 24.0, 150.0, 52.0)
            for s in (-1.0, 1.0):
                ff.box("treadmill_post", "steel", -105.0, u + s * 33.0, 22.0, 130.0, 5.0, 5.0)
            ff.box("treadmill_console", "black", -100.0, u, 125.0, 150.0, 18.0, 70.0, pitch=-25.0)
            ff.box("treadmill_screen", "sign_glow", -92.0, u, 132.0, 146.0, 2.0, 40.0, pitch=-25.0)
    bump("gym machines", n)


def lounge_kit(ff, rng, u0, u1):
    """A residents' lounge in a lit bay behind glass: a long sofa against the back wall with cushions, a low stone
    table and a lamp with a glowing shade."""
    L = u1 - u0
    uc = (u0 + u1) / 2.0
    mk = rng.choice(SOFA)
    ff.box("sofa_base", mk, -290.0, uc, 1.0, 42.0, 90.0, L - 80.0)
    ff.box("sofa_back", mk, -325.0, uc, 42.0, 90.0, 20.0, L - 80.0)
    for s in (-1.0, 1.0):
        ff.box("sofa_arm", mk, -290.0, uc + s * (L / 2.0 - 50.0), 42.0, 64.0, 90.0, 20.0)
    for k in range(3):
        ff.box("cushion", rng.choice(SOFA), -300.0, uc - L / 4.0 + k * L / 4.0, 42.0, 82.0, 16.0, 46.0, yaw=8.0)
    ff.box("lounge_table", "stone_white", -170.0, uc, 1.0, 40.0, 80.0, min(160.0, L - 160.0))
    ff.cyl("lamp_stem", "black", -300.0, uc + L / 2.0 - 80.0, 1.0, 150.0, 2.0)
    ff.cyl("lamp_shade", "bulb", -300.0, uc + L / 2.0 - 80.0, 150.0, 185.0, 18.0)
    bump("lounge sets")


def resort_bar(b, rng, mf, cx, cy, yaw, w, d, floors, mk, rooms, bname=None, number=None):
    """A white resort bar centred at (cx, cy) of the resort frame mf, turned yaw (its local x is w): its ground floor
    behind lit glass on the faces in rooms ({face: "gym" | "lounge" | "lobby"}; the lobby gets the canopy, the name
    and number), white resort balconies above on every face, roof garden on top. floors 0 is a
    one-storey glass pavilion with a plain roof."""
    bf = mf.sub(cx, cy, yaw)
    g = G_FLOOR
    H = g + floors * FH if floors else g + 40.0
    inset = 370.0
    ins = {k: (inset if k in rooms else 0.0) for k in ("front", "left", "back", "right")}
    cw, cd = w - ins["front"] - ins["back"], d - ins["left"] - ins["right"]
    bf.box("core", "white_panel", (ins["back"] - ins["front"]) / 2.0, (ins["right"] - ins["left"]) / 2.0, 0.0, g,
           cw, cd)
    bf.box("upper", mk, 0.0, 0.0, g, H, w, d)
    for key, (ff, L) in face_frames(bf, w, d).items():
        if key in rooms:
            bl, bw = bays(L, 700.0)
            lobby_i = len(bl) // 2 if rooms[key] == "lobby" else -1
            for i, (u0, u1) in enumerate(bl):
                uc = (u0 + u1) / 2.0
                if i == lobby_i:
                    shopfront(ff, rng, u0, u1, 0.0, g - 40.0, interior="int_lobby", frame="mullion_light",
                              recess=30.0, room=320.0, door_at=uc)
                    canopy(ff, 0.0, uc, g - 90.0, 280.0, u1 - u0 + 160.0, posts=False, edge="steel", yaw=90.0)
                    if bname:
                        ff.text("lobby_name", f"{number}  {bname.upper()}", 12.0, uc, g - 20.0, 32.0, (28, 28, 30))
                    ff.light("lobby_light", 180.0, uc, g - 140.0, 700.0, 900.0, (255, 214, 170))
                    continue
                kind = rooms[key] if rooms[key] != "lobby" else ("lounge" if i % 2 else "gym")
                shopfront(ff, rng, u0, u1, 0.0, g - 40.0,
                          interior="int_gym" if kind == "gym" else rng.choice(("int_lounge", "interior_warm")),
                          frame="mullion_light", recess=30.0, room=320.0, door_at=(uc if i % 3 == 0 else None))
                (gym_kit if kind == "gym" else lounge_kit)(ff, rng, u0 + 20.0, u1 - 20.0)
                ff.box("room_sign", "sign_glow", 11.5, uc, g - 34.0, g - 8.0, 3.0, min(200.0, (u1 - u0) * 0.4))
            for i in range(len(bl) + 1):
                ff.box("pier", "white_panel", -10.0, -L / 2.0 + 30.0 + bw * i, 0.0, g, 40.0, 50.0)
            ff.box("fascia", "white_panel", -5.0, 0.0, g - 40.0, g, 30.0, L)
        if floors:
            facade_resort(ff, rng, L - 80.0, g, H)
            ff.box("floor_line", "white_trim", 6.0, 0.0, g, g + 18.0, 12.0, L + 12.0)
        ff.box("cornice", "white_trim", 12.0, 0.0, H - 30.0, H, 24.0, L + 24.0)
    roof_top(bf, rng, w, d, H, parapet_mk="white_panel", garden=floors > 0)
    bump("resort buildings")
    if floors:
        bump("resort storeys", floors)
    return H


def lounger(f, lx, ly, z0, yaw, mk):
    """A sun lounger: a low white frame, a cushion with a raised back, facing local +x of its turn."""
    lf = f.sub(lx, ly, yaw, z0)
    lf.box("lounger_frame", "white_panel", 0.0, 0.0, 18.0, 30.0, 190.0, 70.0)
    for dx in (-80.0, 80.0):
        for dy in (-30.0, 30.0):
            lf.box("lounger_leg", "steel", dx, dy, 0.0, 18.0, 4.0, 4.0)
    lf.box("lounger_cushion", mk, 25.0, 0.0, 30.0, 38.0, 130.0, 64.0)
    lf.boxc("lounger_back", mk, -62.0, 0.0, 52.0, 60.0, 64.0, 8.0, pitch=40.0)
    bump("loungers")


def umbrella(f, lx, ly, z0, mk):
    """A round beach umbrella: a steel pole in a weighted base and an eight-panel canopy."""
    f.cyl("umb_base", "black", lx, ly, z0, z0 + 8.0, 22.0)
    f.cyl("umb_pole", "steel", lx, ly, z0 + 8.0, z0 + 250.0, 2.5)
    for k in range(8):
        a = k * 45.0
        cx, cy = rel(lx, ly, a, 62.0, 0.0)
        f.boxc("umb_panel", mk, cx, cy, z0 + 232.0, 130.0, 100.0, 2.0, yaw=a, pitch=-16.0)
    f.cyl("umb_finial", "steel", lx, ly, z0 + 248.0, z0 + 262.0, 4.0)
    bump("umbrellas")


def cabana(f, rng, lx, ly, z0, yaw):
    """A poolside cabana, 3 x 3 m: four white posts, a fabric roof with a valance, curtains tied back at the front
    corners and drawn at the back, a cushioned day bed, a soft lantern glow under the roof."""
    cf = f.sub(lx, ly, yaw, z0)
    mk = rng.choice(("linen_chalk", "awning_cream"))
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            cf.box("cabana_post", "white_panel", sx * 140.0, sy * 140.0, 0.0, 260.0, 10.0, 10.0)
    cf.box("cabana_roof", mk, 0.0, 0.0, 260.0, 268.0, 300.0, 300.0)
    for sx in (-1.0, 1.0):
        cf.box("cabana_valance", mk, sx * 150.0, 0.0, 238.0, 260.0, 2.0, 300.0)
        cf.box("cabana_valance", mk, 0.0, sx * 150.0, 238.0, 260.0, 296.0, 2.0)
    cf.box("cabana_curtain", "linen_chalk", -146.0, 0.0, 6.0, 238.0, 2.0, 270.0)     # drawn at the back
    for sy in (-1.0, 1.0):                                                           # tied back at the front
        cf.box("cabana_curtain", "linen_chalk", 146.0, sy * 120.0, 6.0, 238.0, 6.0, 30.0)
    cf.box("daybed", "white_panel", -10.0, 0.0, 0.0, 34.0, 200.0, 220.0)
    cf.box("daybed_cushion", "linen_chalk", -10.0, 0.0, 34.0, 50.0, 192.0, 212.0)
    for k in range(3):
        cf.box("cushion", rng.choice(SOFA), -95.0, -70.0 + k * 70.0, 50.0, 90.0, 16.0, 50.0, pitch=-10.0)
    cf.box("cabana_glow", "soffit_glow", 0.0, 0.0, 258.0, 259.5, 260.0, 260.0)
    cf.light("cabana_light", 0.0, 0.0, 220.0, 120.0, 450.0, (255, 214, 170))
    bump("cabanas")


def bollard(f, lx, ly, z0):
    """A black path bollard with a glowing head band."""
    f.cyl("bollard", "black", lx, ly, z0 - 1.0, z0 + 70.0, 9.0)
    f.cyl("bollard_glow", "bulb", lx, ly, z0 + 70.0, z0 + 84.0, 9.0)
    f.cyl("bollard_cap", "black", lx, ly, z0 + 84.0, z0 + 90.0, 10.0)
    bump("bollards")


def ellipse_ring(f, label, mk, cx, cy, a, bb, z0, z1, width, n=48):
    """A ring of straight segments along an ellipse (semi axes a, bb), width cm wide, from z0 to z1."""
    pts = [(cx + a * math.cos(2.0 * math.pi * k / n), cy + bb * math.sin(2.0 * math.pi * k / n)) for k in range(n)]
    for k in range(n):
        x0, y0 = pts[k]
        x1, y1 = pts[(k + 1) % n]
        ln = math.hypot(x1 - x0, y1 - y0)
        yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
        f.box(label, mk, (x0 + x1) / 2.0, (y0 + y1) / 2.0, z0, z1, ln + width * 0.6, width, yaw=yaw)


def on_ellipse(a, bb, t, out=0.0):
    """A point on an ellipse at parameter angle t (degrees), pushed out along the normal by out cm, and the normal's
    yaw."""
    r = math.radians(t)
    x, y = a * math.cos(r), bb * math.sin(r)
    nx, ny = bb * math.cos(r), a * math.sin(r)
    nl = math.hypot(nx, ny)
    return x + nx / nl * out, y + ny / nl * out, math.degrees(math.atan2(ny, nx))


def lagoon(f, rng):
    """The courtyard's "mini-beach" pool on the resort plinth (frame f, z 0 the plinth top): a sand beach with a white
    stone edge round a lagoon of water, palms on the sand, loungers in pairs facing the water under umbrellas, glowing
    lights at the water's edge and a cool light over it."""
    px, py = R_POOL
    f.cyl("beach_sand", "sand", px, py, 2.5, 5.0, R_SAND[0], R_SAND[1])
    f.cyl("lagoon_water", "pool_water", px, py, 5.0, 7.0, R_WATER[0], R_WATER[1])
    ellipse_ring(f, "beach_edge", "stone_white", px, py, R_SAND[0] + 15.0, R_SAND[1] + 15.0, 0.5, 10.0, 30.0)
    for k in range(10):                           # palms on the sand, between the water and the edge
        t = k * 36.0 + rng.uniform(-6.0, 6.0)
        x, y, _ = on_ellipse((R_WATER[0] + R_SAND[0]) / 2.0, (R_WATER[1] + R_SAND[1]) / 2.0, t)
        if abs(math.sin(math.radians(t))) > 0.35 or k % 2 == 0:
            palm(f, rng, px + x, py + y, 5.0, rng.uniform(650.0, 880.0), uplight=True, light=(k % 3 == 0))
    n = 0
    for t in (60.0, 120.0, 240.0, 300.0, 180.0):  # loungers in pairs on the sand, facing the water, umbrella between
        x, y, nyaw = on_ellipse(R_WATER[0], R_WATER[1], t, 150.0)
        for s in (-1.0, 1.0):
            ox, oy = rel(0.0, 0.0, nyaw, 0.0, s * 60.0)
            lounger(f, px + x + ox, py + y + oy, 5.0, nyaw + 180.0, rng.choice(SOFA))
            n += 1
        ux, uy, _ = on_ellipse(R_WATER[0], R_WATER[1], t, 255.0)
        umbrella(f, px + ux, py + uy, 5.0, rng.choice(("umbrella", "awning_navy", "awning_sage")))
    for k in range(12):                           # lights at the water's edge
        x, y, _ = on_ellipse(R_WATER[0], R_WATER[1], k * 30.0 + 15.0, 25.0)
        f.cyl("pool_light", "uplight", px + x, py + y, 5.0, 7.5, 9.0)
    f.light("lagoon_light", px, py, 260.0, 900.0, 1600.0, (200, 225, 255))
    log(f"    lagoon: water {2 * R_WATER[0] / 100:.0f} x {2 * R_WATER[1] / 100:.0f} m, beach "
        f"{2 * R_SAND[0] / 100:.0f} x {2 * R_SAND[1] / 100:.0f} m, {n} loungers")


def fire_lounge(f, rng, lx, ly, z0):
    """A fire-pit lounge on the deck: a round stone pit with a warm glow, four low sofas round it."""
    f.cyl("firepit", "stone_white", lx, ly, z0, z0 + 40.0, 70.0)
    f.cyl("firepit_glow", "fire", lx, ly, z0 + 40.0, z0 + 43.0, 50.0)
    f.light("fire_light", lx, ly, z0 + 90.0, 250.0, 500.0, (255, 170, 110))
    for k in range(4):
        a = k * 90.0 + 45.0
        sf = f.sub(*rel(lx, ly, a, 210.0, 0.0), yaw=a, z=z0)      # each sofa's back is outward, facing the fire
        mk = rng.choice(SOFA)
        sf.box("sofa_base", mk, 0.0, 0.0, 0.0, 40.0, 80.0, 200.0)
        sf.box("sofa_back", mk, 32.0, 0.0, 40.0, 80.0, 16.0, 200.0)
    bump("fire pits")


def build_resort(b, clear, rng, block, names):
    """A resort apartment block: white balconied bars round a big courtyard with the "mini-beach" pool."""
    cx, cy = block_centre(block)
    fy = front_yaw(block)
    col = block.split("-")[0]
    lo, hi = RESORT_STOREYS[col]
    nb = rng.randint(lo, hi)
    ns = nb - 1
    H = G_FLOOR + nb * FH + 300.0
    s = find_lot(clear, [(cx, cy)], R_SITE, R_SITE, H, fy, f"resort on {block}")
    if s is None:
        SKIPPED.append(f"resort on {block}")
        return False
    mf = site_frame(b, s)
    plinth(mf, s)
    row_steps(mf, clear, s, 0.0, 500.0, f"entrance steps {block}")     # up to the lobby, before the claim
    claim_site(clear, s, 20.0)
    name = names.pop() if names else "The Lagoon House"
    number = rng.randint(1, 40) * 10
    bw, bd = R_BACK[1] - R_BACK[0], R_SITE
    resort_bar(b, rng, mf, (R_BACK[0] + R_BACK[1]) / 2.0, 0.0, 180.0, bw, bd, nb, "white_panel",
               {"front": "lounge", "back": "gym", "left": "lounge", "right": "lounge"})   # yaw 180: front to the street
    sw, sd = R_SIDE[1] - R_SIDE[0], R_SIDE_Y[1] - R_SIDE_Y[0]
    for sgn in (1.0, -1.0):
        yc = sgn * (R_SIDE_Y[0] + R_SIDE_Y[1]) / 2.0
        # yaw +-90: the bar's front faces its side street, its back the courtyard, its "right" (yaw +90) or "left"
        # (yaw -90) end the front street
        rooms = {"front": "lounge", "back": "gym" if sgn > 0 else "lounge", "right" if sgn > 0 else "left": "lounge"}
        resort_bar(b, rng, mf, (R_SIDE[0] + R_SIDE[1]) / 2.0, yc, 90.0 * sgn, sd, sw, ns,
                   rng.choice(("white_panel", "stone_white")), rooms)
    pw, pd = R_PAV[1] - R_PAV[0], 2.0 * R_PAV_HY
    resort_bar(b, rng, mf, (R_PAV[0] + R_PAV[1]) / 2.0, 0.0, 0.0, pw, pd, 0, "white_panel",
               {"front": "lobby", "back": "lounge", "left": "gym", "right": "lounge"}, name, number)
    # the courtyard deck, the passages at the back corners and the front corners, on the plinth
    deck = [((R_BACK[1], R_PAV[0]), (-R_SIDE_Y[0], R_SIDE_Y[0])),
            ((R_BACK[1], R_SIDE[0]), (R_SIDE_Y[0], R_SIDE_Y[1])), ((R_BACK[1], R_SIDE[0]), (-R_SIDE_Y[1], -R_SIDE_Y[0])),
            ((R_PAV[0], R_PAV[1]), (R_PAV_HY, R_SIDE_Y[0])), ((R_PAV[0], R_PAV[1]), (-R_SIDE_Y[0], -R_PAV_HY))]
    for (x0, x1), (y0, y1) in deck:
        mf.box("court_deck", "pavers_light", (x0 + x1) / 2.0, (y0 + y1) / 2.0, 0.5, 2.5, x1 - x0, y1 - y0)
    lagoon(mf, rng)
    for x, y, yaw in ((-1050.0, 1050.0, -45.0), (-1050.0, -1050.0, 45.0), (1550.0, 1080.0, -135.0),
                      (1550.0, -1080.0, 135.0)):
        cabana(mf, rng, x, y, 2.5, yaw + 180.0)                        # each opens toward the water
    fire_lounge(mf, rng, -1000.0, 0.0, 2.5)
    for x in (R_BACK[1] + 120.0, R_PAV[0] - 120.0):                  # bollards down both long sides of the deck
        for k in range(5):
            bollard(mf, x, -1100.0 + k * 550.0, 2.5)
    for sgn in (1.0, -1.0):                                          # palms and planters in the passages
        palm(mf, rng, (R_BACK[1] + R_SIDE[0]) / 2.0, sgn * (R_SIDE_Y[0] + R_SIDE_Y[1]) / 2.0, 2.5,
             rng.uniform(700.0, 850.0), uplight=True, light=True)
        topiary(mf, (R_PAV[0] + R_PAV[1]) / 2.0, sgn * (R_PAV_HY + R_SIDE_Y[0]) / 2.0, 2.5, kind=1, size=1.2)
    log(f"  resort on {block}: {name}, back bar {nb} storeys, side bars {ns}, glass pavilion with the lobby, gym "
        f"and lounge")
    ring(b, clear, rng, Frame(b, cx, cy, 0.0, fy), block, HALF + 20.0 + E, HALF + 20.0 + E)
    return True


# ------------------------------------------------------------------ the uses
def produce_stand(f, rng, lx, ly, z0):
    """A grocer's produce stand out front: a tilted three-tier crate rack with fruit and greens, a black frame."""
    for k in range(3):
        z = z0 + 30.0 + k * 28.0
        x = lx - k * 26.0
        f.box("stand_frame", "black", x, ly, z - 4.0, z, 30.0, 180.0)
        f.box("stand_crate", "white_panel", x, ly, z, z + 16.0, 28.0, 176.0)
        for j in range(4):
            mk = rng.choice(("goods_red", "goods_green", "goods_yellow"))
            f.ell("stand_goods", mk, x, ly - 66.0 + j * 44.0, z + 20.0, 13.0, 20.0, 8.0)
    for s in (-1.0, 1.0):
        f.box("stand_leg", "black", lx - 26.0, ly + s * 88.0, z0 - 2.0, z0 + 110.0, 4.0, 4.0)
    bump("produce stands")


def flower_buckets(f, rng, lx, ly, z0):
    """A florist's stepped stand of zinc buckets with bunches of flowers."""
    for k in range(2):
        z = z0 + k * 35.0
        for j in range(4):
            y = ly - 75.0 + j * 50.0
            x = lx - k * 45.0
            f.cyl("bucket", "steel", x, y, z - 2.0, z + 32.0, 16.0)
            mk = rng.choice(("flower_white", "flower_red", "flower_gold", "goods_white"))
            f.ell("flowers", mk, x, y, z + 46.0, 18.0, 18.0, 16.0)
            f.ell("flower_leaf", "leaf2", x, y, z + 34.0, 15.0, 15.0, 8.0)
        f.box("bucket_step", "black", lx - k * 45.0, ly, z - 6.0, z - 2.0 if k else z0, 44.0, 210.0)
    bump("flower stands")


def shop_row(b, clear, rng, f, block, names, lx, w, d):
    """A two-storey shop terrace on one plinth: six shops GAP apart (grocer, bakery, cafe, florist, wine shop,
    bookshop) under one even roofline, in white and pale stone, behind a stone arcade: square columns along the front,
    the lit shopfronts set back under the upper storey, a lit stone architrave over each shop with its name, and
    downlights in the arcade's ceiling. Produce stands at the grocer and buckets of flowers at the florist. (Job 38's
    shop rows have fabric awnings and stepped heights; this one is the neighbourhoods' own.)"""
    H = G_FLOOR + FH
    s = find_lot(clear, [f.world(lx, 0.0)], w, d, H + 300.0, f.yaw, f"shop row on {block}")
    if s is None:
        SKIPPED.append(f"shop row on {block}")
        return None, []
    mf = site_frame(b, s)
    plinth(mf, s)
    widths = [1200.0, 800.0, 900.0, 1000.0, 700.0, 800.0]
    tot = sum(widths)
    widths = [x * d / tot for x in widths]
    for i in (1, 4):                             # steps to two of the shop doors (each door is a quarter in)
        y = -d / 2.0 + sum(widths[:i]) + widths[i] / 2.0 + (widths[i] - GAP) / 4.0
        row_steps(mf, clear, s, y, 300.0, f"shop steps {block}")
    claim_site(clear, s, 20.0)
    kinds = ["grocer", "bakery", "cafe", "florist", "wine", "books"]
    rng.shuffle(kinds)
    u = -d / 2.0
    used = []
    stands = []                                  # (kind, y along the row) of the stands out front, set out later
    for i, uw in enumerate(widths):
        uc = u + uw / 2.0
        bf = mf.sub(0.0, uc, 0.0)
        mk = ("stone_white", "stone_cream")[i % 2] if rng.random() < 0.8 else "white_panel"
        bd = uw - GAP
        # the core stops ARCADE + 370 behind the front: the arcade, then the shop room in front of the core
        bf.box("shop_core", mk, -(370.0 + ARCADE) / 2.0, 0.0, 0.0, G_FLOOR, w - 370.0 - ARCADE, bd)
        bf.box("shop_upper", mk, 0.0, 0.0, G_FLOOR, H, w, bd)
        faces = face_frames(bf, w, bd)
        ff, L = faces["front"]
        shopfront(ff, rng, -L / 2.0 + 40.0, L / 2.0 - 40.0, 0.0, G_FLOOR - 60.0,
                  interior={"cafe": "int_cafe", "books": "int_library", "wine": "int_lounge"}.get(kinds[i],
                                                                                                 "interior_warm"),
                  frame="mullion", depth=-ARCADE, recess=30.0, room=320.0, door_at=L / 4.0)
        ff.box("shop_head", mk, -ARCADE - 15.0, 0.0, G_FLOOR - 60.0, G_FLOOR, 30.0, L - 80.0)   # wall over the glass
        n_col = max(2, int(round(L / 320.0)) + 1)          # columns at both ends and about every 3.2 m between
        for k in range(n_col):
            cu = -L / 2.0 + 25.0 + (L - 50.0) * k / (n_col - 1)
            ff.box("arcade_column", "stone_white", -25.0, cu, 0.0, G_FLOOR - 50.0, 50.0, 50.0)
            ff.box("arcade_capital", "stone_trim", -27.0, cu, G_FLOOR - 62.0, G_FLOOR - 48.0, 58.0, 58.0)
        ff.box("architrave", "stone_trim", -20.0, 0.0, G_FLOOR - 50.0, G_FLOOR + 2.0, 40.0, L)
        for k in range(max(1, int(L / 250.0))):            # downlights in the arcade's ceiling
            cu = -L / 2.0 + L * (k + 0.5) / max(1, int(L / 250.0))
            ff.cyl("arcade_downlight", "soffit_glow", -ARCADE / 2.0, cu, G_FLOOR - 3.0, G_FLOOR + 1.0, 9.0)
        pool = names[kinds[i]]
        nm = pool.pop() if pool else kinds[i].title()
        used.append(f"{nm} ({kinds[i]})")
        ff.text("shop_name", nm, 6.0, 0.0, G_FLOOR - 24.0, 26.0, (28, 28, 30))   # on the architrave's face
        ff.light("shop_light", -ARCADE / 2.0, 0.0, G_FLOOR - 120.0, 450.0, 700.0, (255, 214, 170))
        punched(ff, rng, L - 120.0, G_FLOOR, H, FH, 280.0, 150.0, 200.0, trim="stone_trim", lit_share=0.45)
        for key in ("left", "right", "back"):
            ff2, L2 = faces[key]
            if key == "back" or (key == "right" and i == 0) or (key == "left" and i == len(widths) - 1):
                punched(ff2, rng, L2 - 120.0, G_FLOOR, H, FH, 300.0, 140.0, 200.0, trim="stone_trim", lit_share=0.3)
        roof_top(bf, rng, w, bd, H, parapet_mk=mk, garden=False)
        if kinds[i] == "grocer":
            stands += [("produce", uc - uw * 0.25), ("produce", uc + uw * 0.25)]
        elif kinds[i] == "florist":
            stands.append(("flowers", uc))
        u += uw
    log(f"  shop row on {block}: {', '.join(used)}")
    return s, stands


def parked_car(f, lx, ly, z0, yaw, paint, pitch):
    """The kit's saloon (car()) tilted `pitch` degrees nose up, so a car in a sloping bay stands on all four wheels:
    every part is turned about the car's centre at ground level."""
    cf = f.sub(lx, ly, yaw, z0)
    c, s = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))

    def box(label, mk, dx, dy, z0_, z1_, sx, sy, sz_pitch=0.0):
        zc = (z0_ + z1_) / 2.0
        cf.boxc(label, mk, dx * c - zc * s, dy, zc * c + dx * s, sx, sy, z1_ - z0_, pitch=pitch + sz_pitch)

    def rod(label, mk, dx, dy, zc, length, r):
        cf.rod(label, mk, dx * c - zc * s, dy, zc * c + dx * s, length, r, pitch=pitch, roll=90.0)

    box("car_body", paint, 0.0, 0.0, 22.0, 78.0, 500.0, 192.0)
    box("car_body", paint, 160.0, 0.0, 70.0, 86.0, 160.0, 186.0, -3.0)           # bonnet
    box("car_body", paint, -190.0, 0.0, 70.0, 90.0, 110.0, 186.0)                # boot deck
    box("car_glass", "car_glass", -25.0, 0.0, 78.0, 128.0, 230.0, 168.0)
    box("car_roof", paint, -35.0, 0.0, 126.0, 142.0, 170.0, 160.0)
    box("car_sill", "black", 0.0, 0.0, 16.0, 26.0, 430.0, 196.0)
    for dx in (-160.0, 158.0):
        for dy in (-84.0, 84.0):
            rod("car_tyre", "tyre", dx, dy, 36.0, 26.0, 36.0)
            rod("car_rim", "rim", dx, dy + (13.5 if dy > 0 else -13.5), 36.0, 1.5, 24.0)
    for dy in (-70.0, 70.0):
        box("car_head", "head_lamp", 250.5, dy, 60.0, 72.0, 2.0, 40.0)
        box("car_tail", "tail_lamp", -250.5, dy, 66.0, 76.0, 2.0, 46.0)
    bump("cars")


def car_park(b, clear, rng, f, block, xa, xb, ya, yb):
    """A surface car park on the ground between xa and xb (local x): dark paving, painted bays in two rows facing a
    middle aisle, parked cars, lamps and trees at the row ends."""
    pave_strip(b, clear, f, xa, xb, ya, yb, mk="asphalt", tile=400.0)
    xm = (xa + xb) / 2.0
    n = 0
    for side in (-1.0, 1.0):                     # two rows of 5 m bays either side of a 6 m aisle
        lx = xm + side * 550.0
        y = ya + 500.0
        while y < yb - 500.0:
            if abs(y) < 400.0:                       # a walkway across the middle, under the lamp
                y += 280.0
                continue
            ends = [clear.ground(*f.world(lx + dx, y)) for dx in (-250.0, 250.0)]
            z = spot_ok(clear, f, lx, y, 260.0, 120.0, 180.0, f"parking bay {block}")
            if z is not None and None not in ends:
                bf = Frame(b, *f.world(lx, y), z, f.yaw)
                pitch = math.degrees(math.atan2(ends[1] - ends[0], 500.0))
                zl = (ends[0] + ends[1]) / 2.0 - z      # the bay line follows the ground along its length
                bf.box("bay_line", "line_white", 0.0, 140.0, zl + 1.2, zl + 2.2, 500.0, 10.0, pitch=pitch)
                if rng.random() < 0.7:                  # nose to the aisle, tilted to the bay's fall
                    parked_car(bf, 0.0, 0.0, zl - 1.0, 0.0 if side < 0 else 180.0, rng.choice(PAINTS),
                               pitch if side < 0 else -pitch)
                    n += 1
            y += 280.0
    for y in (ya + 250.0, yb - 250.0):
        tree_at(b, clear, rng, f, xm, y, block, h=780.0, what="car park tree")
    for y in (-2000.0, 0.0, 2000.0):             # lamps down the aisle
        lamp_at(b, clear, f, xm, y, block)
    log(f"  car park on {block}: {n} parked cars")


def build_shops(b, clear, rng, block, names):
    cx, cy = block_centre(block)
    f = Frame(b, cx, cy, 0.0, front_yaw(block))
    w, d = 1500.0, BAR_D
    xf = HALF - RIM - w / 2.0
    s1, stands = shop_row(b, clear, rng, f, block, names, xf, w, d)
    xr = -(HALF - RIM - T_ROW_W / 2.0)
    cr1 = xr + T_ROW_W / 2.0 + RIM + 20.0
    first = rng.randint(1, 20) * 2 + 1
    s2 = townhome_row(b, clear, rng, f, block, xr, [first + 2 * i for i in range(T_UNITS)],
                      names["street"].pop() if names["street"] else "Garden Row", back=True)
    if s1 is None and s2 is None:
        return False
    cf = xf - w / 2.0 - RIM - 20.0
    car_park(b, clear, rng, f, block, cr1 + E, cf - E, -FACE, FACE)
    edge = HALF + 20.0
    hw = BAR_D / 2.0 + RIM + 20.0
    fill_between(b, clear, f, [(cf, edge, hw if s1 else None), (-edge, cr1, hw if s2 else None)])
    ring(b, clear, rng, f, block, edge + E, edge + E)
    sx = edge + E + 90.0                         # the grocer's and florist's stands on the paving, out front
    for kind, ly in stands:
        hy = 100.0 if kind == "produce" else 120.0
        z = spot_ok(clear, f, sx, ly, 70.0, hy, 150.0, f"{kind} stand {block}")
        if z is not None:
            (produce_stand if kind == "produce" else flower_buckets)(Frame(b, *f.world(sx, ly), z, f.yaw), rng,
                                                                        0.0, 0.0, 0.0)
    cafe_tables(b, clear, rng, f, block, edge + E, -LINE, LINE)
    return True


# ------------------------------------------------------------------ hangout plaza (job 308, replaces the garage)
KIOSK_NAMES = ("Juniper Corner", "The Larkspur Bar", "Marigold Coffee", "Cafe Wren", "The Olive Branch Bar")
HANGOUT_H = 500.0        # a terrace claim runs this high: over its lamp posts (464 cm) and the kiosk sign (372 cm)


def hangout_terrace(b, clear, block, gf, lx, ly, yaw_off, w, d, what):
    """One paved hangout terrace at local (lx, ly) of the block frame gf, turned yaw_off more, w by d cm (local x
    by local y): ground sampled over the pad, the whole footprint checked and claimed, then a stone-rimmed pad
    whose top is 20 cm over the highest sampled ground. Returns its frame (z 0 the pad top), or None (logged)."""
    wx, wy = gf.world(lx, ly)
    yaw = gf.yaw + yaw_off
    gs = sample_ground(clear, wx, wy, w, d, yaw)
    if gs is None:
        log(f"skip {what} terrace {block}: no ground")
        return None
    if gs[1] - gs[0] > 100.0:
        log(f"skip {what} terrace {block}: ground varies {gs[1] - gs[0]:.0f} cm under it (over 100 cm)")
        return None
    base = gs[1] + 20.0
    x0, x1, y0, y1 = rect_bounds(wx, wy, w + 80.0, d + 80.0, yaw)
    if not clear.is_clear(x0, x1, y0, y1, gs[0] - 100.0, base + HANGOUT_H, margin=10.0, what=f"{what} terrace {block}"):
        return None
    clear.claim(x0, x1, y0, y1, gs[0] - 100.0, base + HANGOUT_H)
    tf = Frame(b, wx, wy, base, yaw)
    tf.box("hangout_rim", "stone_white", 0.0, 0.0, gs[0] - base - 100.0, -2.0, w + 16.0, d + 16.0)
    tf.box("hangout_pad", "pavers_light", 0.0, 0.0, gs[0] - base - 100.0, 0.0, w, d)
    bump("hangout terraces")
    return tf


def cafe_kiosk(tf, rng, name):
    """A cafe/bar kiosk on its terrace (frame tf, z 0 the pad top), shifted back from the terrace centre so the
    stools and standing space face its front (+x of tf, toward the park path): white walls round an open serving
    front, a marble-topped counter, back-bar shelves with bottles, a worktop and fridge behind the counter inside,
    hanging lanterns over it, a lit name sign on the roof edge and a menu board on the back wall."""
    kf = tf.sub(-80.0, 0.0)
    kf.box("kiosk_base", "stone_white", 0.0, 0.0, -2.0, 12.0, 560.0, 840.0)
    kf.box("kiosk_wall", "white_panel", -250.0, 0.0, 12.0, 315.0, 20.0, 800.0)                 # back wall
    for sy in (-390.0, 390.0):                                                                 # side walls, from the back wall's front face to the counter's back
        kf.box("kiosk_wall", "white_panel", -30.0, sy, 12.0, 315.0, 420.0, 20.0)
    kf.box("kiosk_counter", "stone_white", 190.0, 0.0, 12.0, 105.0, 70.0, 760.0)
    kf.box("kiosk_counter_top", "black_marble", 190.0, 0.0, 105.0, 118.0, 110.0, 760.0)         # ends butt the side walls
    for sy in (-250.0, 0.0, 250.0):                                                            # dark panels on the counter front
        kf.box("kiosk_counter_panel", "dark_panel", 227.0, sy, 25.0, 95.0, 4.0, 180.0)
    for sy in (-360.0, 360.0):                                                                 # front posts at the counter corners
        kf.box("kiosk_post", "black", 235.0, sy, 12.0, 315.0, 18.0, 18.0)
    kf.box("kiosk_roof", "white_panel", -20.0, 0.0, 315.0, 337.0, 540.0, 860.0)
    kf.box("kiosk_fascia", "black", 254.0, 0.0, 315.0, 327.0, 8.0, 864.0)                      # black fascia band proud of the roof's front edge
    kf.box("kiosk_soffit", "soffit_glow", 40.0, 0.0, 308.0, 315.0, 340.0, 720.0)
    for sy in (-260.0, 260.0):                                                                 # sign posts on the roof, sign panel between them
        kf.box("kiosk_sign_post", "black", 245.0, sy, 337.0, 368.0, 10.0, 10.0)
    kf.box("kiosk_sign", "sign_glow", 249.0, 0.0, 330.0, 372.0, 6.0, 560.0)
    kf.text("kiosk_name", name.upper(), 255.0, 0.0, 351.0, 26.0, (28, 28, 30))
    kf.box("kiosk_menu", "black", -238.0, 0.0, 258.0, 305.0, 4.0, 420.0)                       # on the back wall, over the bottle shelves
    kf.text("kiosk_menu_text", "COFFEE TEA WINE", -232.0, 0.0, 281.0, 22.0, (255, 235, 200))
    kf.box("kiosk_worktop", "stone_white", -120.0, 0.0, 86.0, 100.0, 120.0, 480.0)
    kf.box("kiosk_fridge", "steel", -165.0, 305.0, 12.0, 165.0, 130.0, 130.0)
    for z0 in (145.0, 215.0):                                                                  # back-bar shelves and their brackets
        kf.box("kiosk_shelf", "steel", -205.0, 0.0, z0, z0 + 7.0, 45.0, 480.0)
        for sy in (-180.0, 180.0):
            kf.box("kiosk_bracket", "black", -228.0, sy, z0 - 20.0, z0, 26.0, 8.0)             # from the back wall under the shelf
        y = -210.0
        while y <= 210.0:                                                                      # bottles standing on the shelf
            if rng.random() > 0.25:
                kf.cyl("kiosk_bottle", rng.choice(("glass", "glass", "art_teal")), -205.0, y, z0 + 7.0, z0 + 37.0, 6.0)
            y += 60.0
    for ly in (-220.0, 0.0, 220.0):                                                            # lanterns over the counter
        kf.cyl("kiosk_lantern_stem", "black", 190.0, ly, 300.0, 308.0, 2.0)
        kf.cyl("kiosk_lantern", "bulb", 190.0, ly, 275.0, 300.0, 10.0)
    kf.light("kiosk_light", 190.0, 0.0, 270.0, 400.0, 700.0, (255, 214, 170))
    for sy in (-270.0, -90.0, 90.0, 270.0):                                                    # stools at the counter, facing it
        kf.cyl("stool_foot", "black", 335.0, sy, 0.0, 6.0, 20.0)
        kf.cyl("stool_stem", "steel", 335.0, sy, 6.0, 64.0, 3.5)
        kf.cyl("stool_seat", "black", 335.0, sy, 64.0, 74.0, 24.0)
    topiary(tf, -350.0, 520.0, 0.0, kind=0, size=1.0)                                         # planters flanking the kiosk
    topiary(tf, -350.0, -520.0, 0.0, kind=1, size=1.0)
    bump("kiosks")
    bump("bar stools", 4)


def pergola(tf, w, d):
    """A slim black pergola over a terrace: four posts at the corners, a beam on each long side and slats across."""
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            tf.box("pergola_post", "black", sx * (w / 2.0 - 70.0), sy * (d / 2.0 - 70.0), 0.0, 260.0, 9.0, 9.0)
    for sy in (-1.0, 1.0):
        tf.box("pergola_beam", "black", 0.0, sy * (d / 2.0 - 70.0), 260.0, 274.0, w - 80.0, 9.0)
    n = 7
    for k in range(n):
        tf.box("pergola_slat", "black", -w / 2.0 + 70.0 + (w - 140.0) * k / (n - 1), 0.0, 274.0, 284.0, 8.0, d - 80.0)
    bump("pergolas")


def hangout_terraces(b, clear, rng, block, gf):
    """The job 308 hangout layer for one parking block, in the block frame gf (its lawns in build_park, or the raw
    block when the pond plaza failed): one cafe/bar kiosk facing the nearest park path, one fire-pit lounge, one
    pergola bistro terrace and two cafe seating clusters, each on its own checked terrace from a list of candidate
    spots (first clear spot wins, the rest are skipped and logged). Returns how many were placed."""
    placed = []

    def try_kind(kind, candidates, target):
        n = 0
        for lx, ly, yaw_off, w, d in candidates:
            if n >= target:
                break
            tf = hangout_terrace(b, clear, block, gf, lx, ly, yaw_off, w, d, kind)
            if tf is None:
                continue
            if kind == "kiosk":
                cafe_kiosk(tf, rng, rng.choice(KIOSK_NAMES))
            elif kind == "fire lounge":
                fire_lounge(tf, rng, 0.0, 0.0, 0.0)
                lamp_post(tf, w / 2.0 - 90.0, d / 2.0 - 90.0, 0.0)
                topiary(tf, -w / 2.0 + 130.0, d / 2.0 - 130.0, 0.0, kind=0, size=1.0)
                topiary(tf, -w / 2.0 + 130.0, -d / 2.0 + 130.0, 0.0, kind=1, size=1.0)
            elif kind == "pergola terrace":
                pergola(tf, w, d)
                bistro_set(tf, rng, -170.0, -170.0, 0.0, umbrella=None, chairs=3)
                bistro_set(tf, rng, 190.0, 190.0, 0.0, umbrella=None, chairs=2)
                bollard(tf, w / 2.0 - 60.0, 160.0, 0.0)               # two lit bollards flanking the front (the path side)
                bollard(tf, w / 2.0 - 60.0, -160.0, 0.0)
            else:                                                     # cafe seating clusters
                bistro_set(tf, rng, -200.0, -200.0, 0.0,
                           umbrella=rng.choice(("umbrella", "awning_navy", "awning_sage")), chairs=3)
                bistro_set(tf, rng, 240.0, 220.0, 0.0,
                           umbrella=rng.choice(("umbrella", "awning_navy", "awning_sage")), chairs=2)
                bench(tf, -w / 2.0 + 120.0, 120.0, 0.0, 180.0)        # faces the tables
                lamp_post(tf, w / 2.0 - 90.0, -d / 2.0 + 90.0, 0.0)
                topiary(tf, -w / 2.0 + 130.0, -d / 2.0 + 130.0, 0.0, kind=2, size=1.0)
            if kind == "fire lounge":                     # opposite corner from its lamp post
                litter_bin(tf, w / 2.0 - 90.0, -d / 2.0 + 90.0, 0.0)
            elif kind == "pergola terrace":               # mid back edge, clear of the pergola corner posts
                litter_bin(tf, -w / 2.0 + 90.0, 0.0, 0.0)
            else:
                litter_bin(tf, w / 2.0 - 90.0, d / 2.0 - 90.0, 0.0)
            n += 1
            placed.append(kind)
            log(f"  hangout plaza on {block}: {kind} terrace at local ({lx:.0f}, {ly:.0f})")
        return n

    # Kiosk candidates face the nearest radial park path (local +x of the terrace frame toward that path).
    try_kind("kiosk", [(2200.0, 1050.0, -90.0, 1000.0, 1300.0), (2200.0, -1050.0, 90.0, 1000.0, 1300.0),
                       (-2200.0, 1050.0, -90.0, 1000.0, 1300.0), (-2200.0, -1050.0, 90.0, 1000.0, 1300.0),
                       (1050.0, 2200.0, 180.0, 1000.0, 1300.0), (-1050.0, 2200.0, 0.0, 1000.0, 1300.0),
                       (1050.0, -2200.0, 180.0, 1000.0, 1300.0), (-1050.0, -2200.0, 0.0, 1000.0, 1300.0)], 1)
    try_kind("fire lounge", [(2200.0, -1400.0, 0.0, 1100.0, 1100.0), (-2200.0, -1050.0, 90.0, 1100.0, 1200.0),
                             (1050.0, 2200.0, 180.0, 1100.0, 1200.0), (-1400.0, -2200.0, 0.0, 1100.0, 1100.0)], 1)
    try_kind("pergola terrace", [(1400.0, 2200.0, 0.0, 1200.0, 1200.0), (-1400.0, 2200.0, 0.0, 1200.0, 1200.0),
                                 (-2200.0, 1400.0, 0.0, 1200.0, 1200.0), (1400.0, -2200.0, 0.0, 1200.0, 1200.0),
                                 (-2200.0, -1400.0, 0.0, 1200.0, 1200.0)], 1)
    try_kind("cafe seating", [(-2200.0, 1400.0, 0.0, 1100.0, 1100.0), (2200.0, 1750.0, 0.0, 1100.0, 1100.0),
                              (-2200.0, -2200.0, 0.0, 1100.0, 1100.0), (1400.0, -2200.0, 0.0, 1100.0, 1100.0),
                              (-2200.0, -800.0, 0.0, 1100.0, 1100.0), (-1400.0, -2200.0, 0.0, 1100.0, 1100.0),
                              (-1050.0, 2200.0, 0.0, 1100.0, 1100.0), (1050.0, -2200.0, 0.0, 1100.0, 1100.0)], 2)
    log(f"  hangout plaza on {block}: {len(placed)} of 5 places built ({', '.join(placed) or 'none'})")
    return len(placed)


def build_park(b, clear, rng, block, hangout=False):
    """The neighborhoods' park: a paved plaza with an oval pond (stone edge, jets, uplights), palms and benches round
    it, four paths to the block edges lined with trees and lamps, lawns, a playground, sculptures, and a perimeter
    walk with street trees. With hangout (job 308's parking block), the kiosk and seating terraces go in on the
    lawns after the lawns are laid and before the path trees, so the trees are checked around them."""
    cx, cy = block_centre(block)
    fy = front_yaw(block)
    P0 = 2600.0
    s = find_lot(clear, [(cx, cy)], P0, P0, 900.0, fy, f"park pond plaza on {block}", slope=300.0)
    if s is None:
        SKIPPED.append(f"park on {block}")
        return False
    f = site_frame(b, s)
    plinth(f, s)
    f.box("plaza_pave", "pavers_light", 0.0, 0.0, 0.5, 2.5, P0, P0)          # on the plinth cap (top at 0.5)
    pa, pb = 820.0, 560.0                            # the oval pond
    ellipse_ring(f, "pond_edge", "stone_white", 0.0, 0.0, pa, pb, 2.5, 48.0, 44.0)
    f.cyl("pond_floor", "black_marble", 0.0, 0.0, 2.5, 6.0, pa - 22.0, pb - 22.0)
    f.cyl("pond_water", "water", 0.0, 0.0, 34.0, 38.0, pa - 18.0, pb - 18.0)
    for k in range(3):                               # three jets down the pond's long axis
        x = (k - 1) * 420.0
        f.cyl("pond_jet", "jet", x, 0.0, 38.0, 260.0 if k == 1 else 170.0, 4.0 if k == 1 else 3.0)
        f.cyl("pond_uplight", "uplight", x, 0.0, 37.0, 39.0, 12.0)
    for k in range(10):
        x, y, _ = on_ellipse(pa - 60.0, pb - 60.0, k * 36.0)
        f.cyl("pond_uplight", "uplight", x, y, 37.0, 39.0, 8.0)
    f.light("pond_light", 0.0, 0.0, 180.0, 600.0, 1400.0, (225, 235, 255))
    for k in range(6):                               # palms and benches round the pond, benches facing it
        t = k * 60.0 + 30.0
        x, y, nyaw = on_ellipse(pa, pb, t, 260.0)
        palm(f, rng, x, y, 2.5, rng.uniform(650.0, 850.0), uplight=True, light=(k % 2 == 0))
        bx, by, byaw = on_ellipse(pa, pb, t + 30.0, 230.0)
        bench(f, bx, by, 2.5, byaw)
    for k in range(4):
        x, y = rel(0.0, 0.0, k * 90.0 + 45.0, P0 / 2.0 - 160.0, 0.0)
        lamp_post(f, x, y, 2.5)
    for a in (0.0, 90.0, 180.0, 270.0):            # steps from each path up to the plaza, before the site's claim:
        # the plaza stands on the highest ground + 20 cm, the paths on the ground (frame turned so its +y is the path)
        steps_down(f.sub(0.0, 0.0, a - 90.0), clear, s, 1.0, 700.0, what=f"plaza steps {block} path {a:.0f}",
                   join=True)
    claim_site(clear, s)
    BAND = LINE - 390.0                              # the paved perimeter walk runs from here to the block line
    R = P0 / 2.0
    gf = Frame(b, cx, cy, 0.0, fy)
    pr = R + RIM + 10.0
    hole = playground(b, clear, gf, 2700.0, -2700.0, block)     # before the lawns, which are laid round its pad
    for qx in (-1.0, 1.0):                           # lawns next, so trees and walks never punch holes in them
        for qy in (-1.0, 1.0):
            xs = sorted((qx * 360.0, qx * (BAND - 10.0)))
            ya = sorted((qy * pr, qy * (BAND - 10.0)))
            xa = sorted((qx * pr, qx * (BAND - 10.0)))
            yc = sorted((qy * 360.0, qy * pr))
            lawn_around(b, clear, gf, xs[0], xs[1], ya[0], ya[1], hole if qx > 0 > qy else None)
            pave_strip(b, clear, gf, xa[0], xa[1], yc[0], yc[1], mk="lawn")
    if hangout:                                          # job 308: kiosk and seating terraces on the lawns, before the
        hangout_terraces(b, clear, rng, block, gf)       # path and lawn trees below are checked around their claims
    for i, a in enumerate((0.0, 90.0, 180.0, 270.0)):
        wf = Frame(b, cx, cy, 0.0, fy + a)
        pave_strip(b, clear, wf, R + RIM + 20.0, BAND - E, -350.0, 350.0, mk="pavers_light")
        u_end = PAVE_LINE if i % 2 == 0 else BAND - E    # the front and back walks take the corners
        pave_strip(b, clear, wf, BAND, PAVE_LINE, -u_end, u_end, mk="pavers")
        dd = R + 650.0
        k = 0
        while dd < BAND - 300.0:
            for sgn in (-1.0, 1.0):
                tree_at(b, clear, rng, wf, dd, sgn * 560.0, block, half=150.0, what="path tree", light=(k == 1))
            lamp_at(b, clear, wf, dd + 400.0, 420.0, block)
            if k == 0:
                bench_at(b, clear, wf, dd + 400.0, -460.0, 90.0, block)
            dd += 850.0
            k += 1
        if i % 2 == 0:
            art_at(b, clear, rng, wf, R + 1075.0, -560.0, block, kind=i % 4, scale=0.9)
        u = 900.0
        k = 0
        lit = kerb_lit(clear, wf, LINE + LINE_KEEP, -BAND, BAND)
        if lit:
            bump("faces lit by job 34's lamps")
        while u < BAND - 300.0:                      # street trees in grates along the perimeter walk, lamps between
            for sgn in (-1.0, 1.0):                  # where job 34's kerb lamps don't already light the face
                tree_at(b, clear, rng, wf, LINE - 200.0, sgn * u, block, half=150.0, what="edge tree",
                        light=(k == 1))
                if k % 2 == 0 and not lit:
                    lamp_at(b, clear, wf, LINE - 200.0, sgn * (u + 450.0), block)
            u += 900.0
            k += 1
    for qx in (-1.0, 1.0):
        for qy in (-1.0, 1.0):
            for j in range(3):
                lx, ly = qx * rng.uniform(R + 800.0, BAND - 600.0), qy * rng.uniform(R + 800.0, BAND - 600.0)
                tree_at(b, clear, rng, gf, lx, ly, block, h=rng.uniform(900.0, 1250.0), half=200.0, what="park tree",
                        grate=False)
    log(f"  park on {block}: a pond plaza with palms, lawns, tree-lined paths, benches, sculptures, a playground")
    return True


def build_hangout_plaza(b, clear, rng, block):
    """Job 308: the `parking` block as a hangout plaza, no garage. The script's own park builder puts in the pond
    plaza, paths, lawns, playground and trees, with the kiosk and seating terraces (hangout_terraces) in its lawns
    and the block ring round it. If the pond plaza lot itself will not fit, the terraces are tried on their own
    spots in the block; if none of them fit either, the block is left empty and logged."""
    if build_park(b, clear, rng, block, hangout=True):
        log(f"  hangout plaza on {block}: park with kiosk and seating terraces (job 308, no garage)")
        return True
    if f"park on {block}" in SKIPPED:                   # build_park logged the pond plaza; the terraces below may still fit
        SKIPPED.remove(f"park on {block}")
    log(f"  hangout plaza on {block}: pond plaza would not fit, trying the terraces on their own")
    cx, cy = block_centre(block)
    gf = Frame(b, cx, cy, 0.0, front_yaw(block))
    if hangout_terraces(b, clear, rng, block, gf):
        return True
    SKIPPED.append(f"hangout plaza on {block}")
    return False


# ------------------------------------------------------------------ uses per block, run
TIE_FIRST = ("park",)


def assign_uses(blocks):
    """Whole blocks per use from THEMES (each use with a share above zero gets one at least; the rest by largest
    remainder, parks first on a tie), placed by a fixed seed so a re-run gives the same district."""
    mix = DP.THEMES[THEME]
    n = len(blocks)
    exact = {k: v * n for k, v in mix.items() if v > 0}
    counts = {k: max(1, int(math.floor(x))) for k, x in exact.items()}
    while sum(counts.values()) > n:
        k = max((k for k in counts if counts[k] > 1), key=lambda k: counts[k] - exact[k])
        counts[k] -= 1
    while sum(counts.values()) < n:
        k = max(counts, key=lambda k: (round(exact[k] - counts[k], 6), k in TIE_FIRST))
        counts[k] += 1
    uses = []
    for k in mix:
        uses += [k] * counts.get(k, 0)
    random.Random(OP.seed(THEME + "-uses")).shuffle(uses)
    return dict(zip(sorted(blocks, key=OP.seed), uses)), counts


def run():
    load_materials()            # before anything is destroyed: a missing material stops the run with the old build intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    blocks = DP.theme_blocks(THEME)
    uses, counts = assign_uses(blocks)
    log(f"blocks: {', '.join(blocks)}")
    log("theme counts: " + ", ".join(f"{k} {v}" for k, v in counts.items()))
    log("uses: " + ", ".join(f"{bl}={uses[bl]} (faces {front_yaw(bl):.0f})" for bl in blocks))
    names = {k: list(v) for k, v in NAMES.items()}
    for k in names:
        random.Random(OP.seed(k + "-names")).shuffle(names[k])
    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    for block in blocks:
        use = uses[block]
        rng = random.Random(OP.seed(block))
        local = Batch()
        try:
            if use == "townhomes":
                ok = build_townhomes(local, clear, rng, block, names["street"])
            elif use == "resort_apartments":
                ok = build_resort(local, clear, rng, block, names["resort"])
            elif use == "shops":
                ok = build_shops(local, clear, rng, block, names)
            elif use == "park":
                ok = build_park(local, clear, rng, block)
            elif use == "parking":                     # job 308: a hangout plaza (park plus kiosk and seating), no garage
                ok = build_hangout_plaza(local, clear, rng, block)
            else:
                log(f"{use} on {block}: no builder for this use, block left empty")
                ok = False
        except Exception as e:  # noqa: BLE001
            log(f"FAILED on {block} ({use}), nothing from it kept: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"{use} {block} (error)")
            continue
        if ok:
            batch.merge(local)
            bump(use)
            log(f"{use} on {block}: built")
        else:
            SKIPPED.append(f"{use} {block}")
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
