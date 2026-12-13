"""park_r2_oldtown (job 310): parking fix on r2_oldtown.py (Old Town, job 113). Base: main,
branch swarm/park_r2_oldtown.

SWARM.md, Parking (300-317), job 310, word for word:
"- **310 `park_r2_oldtown`** (`r2_oldtown.py`): **Replace it:** the `parking` block gets a hangout plaza
(the script's park builder plus seating clusters, a cafe or bar kiosk, shade and lights, utopia rule), no garage."

What changed (same prefix otwx_, same folder City/Ring2/OldTown, additions only):
- The `parking` block no longer builds the 4-5 deck garage: build_block() sends it to
  build_hangout_plaza(), a paved court on the script's own court/park kit (plinth, cobble paving,
  central fountain, corner trees, festoon lights, bistro tables with umbrellas, topiaries) plus
  a stone cafe/bar kiosk with a lit sign (invented name), bottles, an awning, two lamp posts and
  a warm light. No garage, no cars on decks, same clearance/plinth/claim rules as the courts.
- Nothing else moved: every other use builds exactly where and what it did.

Everything below is pass_r2_oldtown's docstring (job 170), then the fix job's, then its own, kept word for word.

SWARM.md, "Detail and props (94-111)" rule that binds this job, word for word:
"These edit the named script in place (same prefix, same folder): real meshes instead of engine cubes, real
thickness and materials, lit glass, no browns, no people. Keep what it places where it places it unless something is
plainly wrong; log any move."

Dec 13 photoreal pass (job 170 `pass_r2_oldtown`, same prefix otwx_, same folder City/Ring2/OldTown). What changed:
- Cars are the city traffic kit's real sedan meshes (shaped body, glasshouse, black trim, ring tyres with recessed
  rims) with lit head and tail lamps, instead of stacked engine boxes. The box car stays as the fallback when a mesh
  is missing.
- Tree crowns are the street tree kit's crossed leaf-card meshes with its own masked leaf materials, instead of
  plain spheres; trunks get a root flare.
- The fountain's basin wall is a ring of stone segments, so its water surface shows (a solid rim cylinder hid it).
- Windows get a glazing sheet in front of the lit pane and a transom bar on tall ones; shopfronts get a transom, a
  counter and bottles in the room behind the glass; dormers get a glass sheet too.
- Benches lose the brown timber slats for dark metal (no browns). Glass no longer casts shadows.
- Roofs no longer overhang into the neighbouring house at the party walls, and every attic end is closed with a
  stepped gable wall (they used to be open where two houses had different heights).
- Fixed, each logged: the clock tower's door and name now face the plaza's open front side (they always faced -x);
  the square's hedges and gate piers sit on the three sides away from its cafe row (they used fixed world sides);
  the bandstand falls back to another spot when its usual one is blocked by the cafe row.
Nothing else moved: every other piece is placed exactly where it was, and the layout's random draws are unchanged.

Everything below is r2_oldtown.py's own docstring (the fix job's, then its own), kept word for word.

fix_r2_oldtown: fix job 141, the review findings in r2_oldtown.py (Old Town, job 113). Base: main.

SWARM.md, fix job 141, word for word:
"141 `fix_r2_oldtown` (`r2_oldtown.py`): on the wine-bar, bistro, hotel and parking blocks the four forecourt strips
each run out to `PAVE_LINE` (4495) but only to `FACE` (3200) along the street, so every outer corner keeps a 13 x 13 m
unpaved square: run the strips (or add corner pieces) so the corners are paved too."

What changed (same prefix otwx_, same folder City/Ring2/OldTown, additions only):
- forecourt()'s paving strip now runs out to PAVE_LINE on its +y end as well as along the street, so each side owns
  the corner square on its +y hand: the four sides cover all four corners exactly once, the band reaches job 112's
  sidewalk, and no 13 x 13 m bare square is left at a block corner. The tiles are clearance-checked and laid by the
  same pave_strip as before, so they share its material, instancing and ground-following.

Everything below is r2_oldtown.py's own docstring, kept word for word.

r2_oldtown: Old Town, ring 2 south (job 113 of the office swarm).

SWARM.md job table, row 113, word for word:
"| 113 | `r2_oldtown` | Old Town: cobbled squares, wine bar rows, bistro courts, boutique hotels, a clock tower plaza
| `otwx_` | `City/Ring2/OldTown` | 112 (PC order) | open |"

SWARM.md, "Ring 2: new districts (112-118)", word for word (the parts that bind this job):
"The city's second ring, laid out in `outskirts_plan.py` (`COLS_RING2`, `ROWS_RING2`, `RING2_AVENUES`,
`RING2_CROSS_STREETS`, `DISTRICTS_RING2`) with themes in `district_plan.THEMES` and centres in
`district_plan.DISTRICTS`. Nobody has checked that the landscape reaches all of ring 2: where `clear.ground(x, y)`
finds nothing, or only water, skip that spot and log it. Every other rule of 34-39 holds: follow the ground, plinths
from the lowest ground, `SLOPE_*`, `EDGE_KEEP`, `outskirts_plan.seed(block)`, additions only, no people, no real
brands, invented names."
"113-118 districts: build on `district_plan.theme_blocks("<theme>")` with the uses in
`district_plan.THEMES["<theme>"]`, the way `out_north.py` builds Uptown (read it first; same quality bar). Each
district must read as its own place:"
"- **113 Old Town (`oldtown`):** stone and white-render three to five storey buildings round cobbled squares, wine
bar rows with lit awnings and terraces, bistro courts with trees and string lights, small boutique hotels, a clock
tower plaza at the district centre. Warm lit windows; stone, cream render, dark metal; no browns on facades."

What it builds (label prefix otwx_, folder City/Ring2/OldTown; engine shapes and existing materials only, no new
assets). The blocks are district_plan.theme_blocks("oldtown"): A-D x S7-S8, eight 90 m blocks. Each block gets one
use from district_plan.THEMES["oldtown"] (whole blocks by share, every use at least one, placed with
outskirts_plan.seed; the clock tower is put on the block nearest the district centre, where SWARM.md wants its
plaza):
  every block with a street wall: 3-5 storey Old Town houses round the buildable square (EDGE_KEEP in from the
      block line): stone and cream-render fronts with rusticated plinths, tall shuttered windows with stone sills
      and surrounds, some balconettes, string courses, a dentil cornice, pitched slate roofs with lit dormers,
      chimneys, the odd corner turret with a conical roof, warm lit windows. Ground floors are lit wine bars,
      bistros, cafes, shops or a hotel lobby set in real rooms behind glass, with awnings, hanging signs and wall
      lanterns.
  square:     an open cobbled square: a marble fountain, a bandstand, an allee of trees, benches and lanterns, a row
      of cafe houses along the front, clipped hedges and stone piers round the other sides.
  wine_bar_row: the street wall plus a walled wine court inside: cobbles, trees, festoon lights, a small fountain,
      terrace tables and planters.
  bistro_court: the street wall plus a bistro court: a pergola, festoon lights, tables under the trees, a fountain.
  boutique_hotel: the street wall plus a small boutique hotel set back in the court: five storeys, a brass and stone
      entrance canopy, a lit lobby, a sign, a car at the door.
  clock_tower: the clock tower plaza at the district centre: a 34 m stone clock tower with four clock faces, a
      belfry and a slate spire, in a cobbled plaza ringed with trees, benches and lanterns, a street wall behind.
  park:       a pocket park: cross walks, four lawns, hedges, specimen trees, a fountain, benches and lanterns.
  parking:    no garage (job 310 parking fix): the street wall plus a hangout plaza in the court: cobbles,
      a fountain, trees, festoon lights, bistro tables with umbrellas, a cafe/bar kiosk, lamp posts.
  every block's 15 m band to the block line: cobbled paving out to job 112's sidewalk, street trees, topiary in
      stone planters along the shopfronts, cafe tables in front of the wine bars and bistros, planter beds.
Every wine bar, bistro, cafe, shop and hotel gets an invented name (lit TextRender signs).

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with otwx_, and nothing else. It never
  moves, hides or deletes anything it did not make. Its "Removes" is nothing.
- Every footprint is checked with city_clear.Clearance before anything is placed (footprint, plinth rim and full
  height) and claimed after. Paving checks each tile. A spot with no ground (ring 2 is not checked), with water, or
  steeper than OP.SLOPE_BUILD is skipped and logged.
- Every building sits on a stone plinth from under the lowest ground of its footprint to a base above the highest,
  so nothing floats or sinks; every small part stands on the ground traced under it.
- Buildings stay EDGE_KEEP inside the block line; forecourt pieces stay LINE_KEEP inside it. Ring paving runs on to
  PAVE_KEEP inside the line, meeting job 112's sidewalk with no bare strip.
- A block whose builder fails is logged with its traceback and its partial pieces are dropped.
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part, mesh and material).

Run in the live editor (PC session only, after job 112 ring2_roads):
    py "Scripts/r2_oldtown.py"
Log: r2_oldtown.txt next to this script.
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

P = "otwx_"
FOLDER = "City/Ring2/OldTown"
THEME = "oldtown"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
TR = "/Game/City/Traffic/"
# Existing materials only, first choice first. A key with no loadable path stops the run before anything is destroyed.
MATS = {
    "stone": [SF + "MI_SF_Stone", "/Game/City/Plazas/M_PLZ_Stone"],
    "stone_light": [SF + "MI_SF_StoneLight", SF + "MI_SF_PaleStone"],
    "stone_white": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "render": ["/Game/City/RealBuildings/M_RBT_Render", SF + "MI_SF_StoneLight"],
    "limestone": ["/Game/City/RealBuildings/M_RBT_Limestone", SF + "MI_SF_Stone"],
    "stone_trim": ["/Game/City/Plazas/M_PLZ_White", SF + "MI_SF_PaleStone"],
    "white_trim": ["/Game/City/Plazas/M_PLZ_White", SF + "MI_SF_PaleStone"],
    "plinth": ["/Game/City/Plazas/M_PLZ_Stone", SF + "MI_SF_Stone"],
    "plinth_cap": ["/Game/City/RealBuildings/M_RB_PathGranite", "/Game/City/Plazas/M_PLZ_Stone"],
    "marble": ["/Game/City/Plazas/M_PLZ_White", SF + "MI_SF_PaleStone"],
    "black_marble": ["/Game/Materials/Exterior/M_Ext_BlackMarble", SF + "MI_SF_BlackStone"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete", "/Game/City/Rooftops/M_Roof_Concrete"],
    "window_lit": [SF + "MI_SF_Panel_upper", "/Game/City/Shops/M_SHOP_WarmGlass"],
    "window_dim": [SF + "MI_SF_DimCurtain", SF + "MI_SF_DimBlinds"],
    "window_dark": ["/Game/City/Rooftops/M_Roof_Glass", SF + "MI_SF_GlassUpper"],
    "glass": [SF + "MI_SF_Glass"],
    "shop_glass": [SF + "MI_SF_Glass"],
    "int_wine": [SF + "MI_SF_Panel_restaurant", SF + "MI_SF_IntCream"],
    "int_bistro": [SF + "MI_SF_Panel_cafe", SF + "MI_SF_Panel_restaurant"],
    "int_hotel": [SF + "MI_SF_IntCream", SF + "MI_SF_Panel_upper_dining"],
    "int_shop": [SF + "MI_SF_Panel_boutique", SF + "MI_SF_Panel_upper"],
    "interior_floor": ["/Game/City/RealBuildings/M_RB_PathGranite", SF + "MI_SF_Paving"],
    "soffit_glow": ["/Game/Materials/Exterior/M_Ext_WarmDownlight", "/Game/City/RealBuildings/M_RB_DownlightDim"],
    "crown_glow": ["/Game/City/Signage/M_SGN_GlowWhite", "/Game/City/RealBuildings/M_RB_DownlightDim"],
    "lantern": ["/Game/City/RealBuildings/M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "wire": [LX + "M_Lifex_Wire", SF + "MI_SF_BlackMetal"],
    "aviation": ["/Game/City/Rooftops/M_Roof_RedLight"],
    "mullion": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "mullion_light": ["/Game/City/RealBuildings/M_RB_LightMetal", LX + "M_Lifex_BrushedSteel"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "copper": ["/Game/Bay/M_Bay_CopperRoof"],
    "roof_slate": ["/Game/Bay/PromenadeDetail/MI_Prom_HouseRoof_slate", "/Game/Materials/CEO/M_CEO_Slate"],
    "roof_dark": ["/Game/City/Rooftops/M_Roof_Black", "/Game/City/Rooftops/M_Roof_DarkMetal"],
    "roof_metal": ["/Game/City/Rooftops/M_Roof_Metal", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "grille": ["/Game/Materials/Tower/M_Roof_Grille", "/Game/City/Rooftops/M_Roof_Metal"],
    "awning_cream": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "awning_red": [SF + "MI_SF_AwningRed", LX + "M_Lifex_AwningRed"],
    "awning_green": [SF + "MI_SF_AwningGreen", LX + "M_Lifex_AwningTeal"],
    "umbrella": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "carpet": ["/Game/City/RealBuildings/M_RBT_Awning2", LX + "M_Lifex_AwningRed"],
    "pavers": [LX + "M_Lifex_PaverField", "/Game/City/RealBuildings/M_RB_Pavers"],
    "pavers_light": ["/Game/Bay/ParkDetail/MI_ParkX_Pave", LX + "M_Lifex_PaverField"],
    "pavers_inlay": [LX + "M_Lifex_PaverInlay", "/Game/City/RealBuildings/M_RB_Pavers"],
    "pavers_band": [LX + "M_Lifex_PaverBand", LX + "M_Lifex_PaverBorder"],
    "lawn": ["/Game/Bay/ParkDetail/MI_ParkX_Grass", "/Game/Bay/MI_Bay_Lawn"],
    "leaf": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_lime", "/Game/Bay/ParkDetail/MI_ParkX_Leaf_plane"],
    "box_leaf": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a", "/Game/Bay/ParkDetail/M_ParkX_HedgeCore"],
    "bark": [LX + "MI_Lifex_BarkDark", "/Game/Bay/ParkDetail/MI_ParkX_BarkDark"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", "/Game/City/Plazas/M_PLZ_Soil"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "bench_wood": [LX + "M_Lifex_BenchWood", LX + "M_Lifex_BrushedSteel"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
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
    "car_trim": [TR + "M_Traf_Trim"],
    "rim_std": [TR + "M_Traf_Rim_std"],
    "plate": [TR + "M_Traf_Plate"],
    "leaf_card": [LX + "MI_Lifex_Leaf_s1", LX + "MI_Lifex_Leaf_s0"],
    "bottle": [SF + "MI_SF_Bottle"],
}

# Invented names only (never a real business). Signs take them in order, per run.
NAMES = {
    "wine": ["The Gilded Grape", "Vellum & Vine", "The Amber Flask", "Cork & Candle", "Cellar Nine",
             "The Quiet Vintage", "Harrow's Pour", "Bottle & Bell", "The Velvet Decanter", "Cuvée Marrow",
             "The Winter Press", "Sable & Sloe"],
    "bistro": ["Petit Merrow", "The Copper Spoon", "Linden & Lard", "Cafe Sauvelle", "The White Onion",
               "Marchetti's", "The Salt Parlour", "Bistro Ondine", "Plum & Thistle", "The Hearth Room"],
    "cafe": ["Cafe Orsolin", "The Morning Parlour", "Bramwell Coffee", "Larkspur Patisserie", "The Ivory Cup",
             "Rowan & Rye", "Cafe Belvane", "The Gilded Spoon"],
    "hotel": ["Hotel Merrow", "The Bellwether", "Maison Trask", "The Lantern House", "Hotel Corvane",
              "The Ostrander"],
    "shop": ["Atelier Vey", "Maison Ardelle", "Hollis Books", "The Parchment Room", "Sorrel & Pike",
             "Brindley Provisions", "The Brass Thimble", "Corvane & Daughters"],
    "square": ["Kestrel Square", "Bellwether Square", "Merrow Square", "Lantern Square"],
}
# When a kind's list above runs out, more names are made from invented surnames and that kind's patterns, so every
# shop, bar, cafe and hotel still gets a sign, and no name repeats anywhere in the district (all made up).
NAME_STEMS = ["Marbeck", "Rosmund", "Haverly", "Deverell", "Brackwell", "Elsmere", "Garrow", "Ivesby", "Jessamy",
              "Lorimer", "Merrow", "Nettlefold", "Oakhurst", "Quenby", "Talmadge", "Wendle", "Ashdown", "Carrick",
              "Dunmore", "Fairleigh", "Halvering", "Pellow", "Seveland", "Tamsin", "Ulvane", "Vossberg", "Westerly",
              "Albrecht", "Brisenden", "Calvane", "Delacourt", "Emberly", "Fenmore", "Gilroyd", "Hesketh", "Ilsley",
              "Kestrel", "Lavalliere", "Mordaunt", "Orrin", "Pemberton-Hale", "Rathmore", "Sinclaire", "Trevane"]
NAME_PATTERNS = {
    "wine": ["The {s} Cellar", "{s} Wine Rooms", "The {s} Press", "{s} & {t} Vintners"],
    "bistro": ["{s} Bistro", "The {s} Table", "{s} & {t}", "Chez {s}"],
    "cafe": ["Cafe {s}", "The {s} Parlour", "{s} Patisserie"],
    "hotel": ["Hotel {s}", "The {s} House", "Maison {s}"],
    "shop": ["{s} & {t}", "{s} Atelier", "The {s} Rooms", "{s} Provisions"],
    "square": ["{s} Square", "{s} Place"],
}

# ================================================================== shared kit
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

# Real meshes where the project has them (the photoreal pass): the city traffic kit's sedan and wheels, the
# street tree kit's leaf cards. Each loader keeps its fallback: box car / sphere crown when an asset is missing.
CARM = {}             # car part key -> mesh path (empty: box car)
TREEM = {}            # leaf card key -> mesh path (empty: sphere crown)
CAR_PARTS = {
    "body": "/Game/City/Traffic/SM_Traf_Body_sedan",
    "glass": "/Game/City/Traffic/SM_Traf_Glass_sedan",
    "trim": "/Game/City/Traffic/SM_Traf_Trim_sedan",
    "tyre": "/Game/City/Traffic/SM_Traf_Tyre_std",
    "rim": "/Game/City/Traffic/SM_Traf_Rim_std",
}
TREE_PARTS = {
    "leafA": "/Game/City/StreetLife/SM_Lifex_LeafA",
    "leafB": "/Game/City/StreetLife/SM_Lifex_LeafB",
}


def load_kit_meshes():
    """Existing project meshes only, checked before anything is destroyed (RULES checklist item 8)."""
    for key, path in CAR_PARTS.items():
        if not eal.does_asset_exist(path):
            log(f"car part {key} missing ({path}): the box car is used")
            CARM.clear()
            break
        CARM[key] = path
    for key, path in TREE_PARTS.items():
        if eal.does_asset_exist(path):
            TREEM[key] = path
    n_leaf = len(TREEM)
    if n_leaf == 1:                 # one card type is enough: use it for both
        TREEM["leafA"] = TREEM["leafB"] = next(iter(TREEM.values()))
    log(f"real meshes: car kit {'loaded' if CARM else 'not loaded'}, tree leaf cards {n_leaf}/2")

RIM = 150.0            # a plinth runs this far past its footprint on every side (cm)
Z_STEP = 20.0          # a plinth top sits this far above the highest ground under it (cm)
PLINTH_BELOW = 100.0   # a plinth starts this far under the lowest ground, so nothing floats (cm)
LINE_KEEP = 60.0       # forecourt pieces stay this far inside the block line (job 112's base course ends on the line)
PAVE_KEEP = 3.0        # the ring paving's outer edge stays this far inside the block line, meeting job 112's sidewalk

FLOOR_G = 430.0        # Old Town ground floor, floor to floor
FLOOR_U = 320.0        # upper floors
ROOM = 280.0           # depth of the lit room behind a shopfront
BAY_G = 400.0          # shop bay
BAY_U = 230.0          # window bay above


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


# material keys that never cast shadows
NO_SHADOW = ("glow", "lit", "water", "jet", "bulb", "lantern", "wire", "sign", "glass")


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

    def mesh(self, label, mesh, mk, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
        """A real project mesh (the pass): same instancing as the engine shapes, one ISM per mesh and material."""
        self._put(label, mesh, mk, xform(x, y, z, yaw, pitch, roll, sx, sy, sz))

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

    def mesh(self, label, mesh, mk, lx, ly, zc, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
        """An instance of a real project mesh at a local spot, turned with the frame (the photoreal pass)."""
        x, y = self.world(lx, ly)
        self.b.mesh(label, mesh, mk, x, y, self.oz + zc, self.yaw + yaw, pitch, roll, sx, sy, sz)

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


def steps_down(f, clear, s, side_y, width, lx=0.0, what="steps"):
    """Steps from the plinth edge at local y = side_y (the -y or +y face) down to the ground in front, when the
    base stands more than 25 cm above it. Treads 34 cm, risers up to 17 cm."""
    sgn = -1.0 if side_y < 0 else 1.0
    edge = sgn * (s["d"] / 2.0 + RIM)
    x, y = f.world(lx, edge + sgn * 120.0)
    gz = clear.ground(x, y)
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


# ------------------------------------------------------------------ small parts (all in a Frame, z from the frame)
def tree(f, rng, lx, ly, z0, h, leaf="leaf", bark="bark", grate=True):
    """A street or park tree: a flared tapering trunk, four limbs, and a layered crown of overlapping leaf
    masses. The crown is the street tree kit's crossed leaf-card meshes when they exist (the photoreal pass),
    plain spheres otherwise; the random draws are the same either way, so every tree stays where it was."""
    r0 = 13.0 + h / 110.0
    f.cone("tree_flare", bark, lx, ly, z0 - 8.0, z0 + 38.0, r0 * 1.75)
    f.cyl("tree_trunk", bark, lx, ly, z0 - 20.0, z0 + h * 0.34, r0)
    f.cyl("tree_trunk", bark, lx, ly, z0 + h * 0.34 - 2.0, z0 + h * 0.55, r0 * 0.72)
    for k in range(4):
        a = k * 90.0 + rng.uniform(-25.0, 25.0)
        ln = h * 0.30
        dx, dy = rel(0.0, 0.0, a, ln * 0.35, 0.0)
        f.rod("tree_limb", bark, lx + dx, ly + dy, z0 + h * 0.52, ln, r0 * 0.38, yaw=a,
              pitch=-55.0 + rng.uniform(-8, 8))
    crown = h * 0.33
    for i in range(9):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(0.15, 0.62) * crown
        dx, dy = rel(0.0, 0.0, a, rr, 0.0)
        zc = z0 + h * rng.uniform(0.62, 0.9)
        s = crown * rng.uniform(0.42, 0.62)
        rs = s * rng.uniform(0.85, 1.1)
        if TREEM:
            wx, wy = f.world(lx + dx, ly + dy)
            k = s / 50.0
            f.b.mesh("tree_crown", TREEM["leafA" if i % 2 else "leafB"], "leaf_card", wx, wy, f.oz + zc, f.yaw + a,
                     sx=k, sy=k * rs / s, sz=k * 0.72)
        else:
            f.ell("tree_crown", leaf, lx + dx, ly + dy, zc, s, rs, s * 0.72, yaw=a)
    if TREEM:   # a second shell of cards for density, from its own stream: the layout's draws stay the same
        r2 = random.Random(int(h * 100.0) + 7)
        for i in range(12):
            a = r2.uniform(0.0, 360.0)
            dx, dy = rel(0.0, 0.0, a, r2.uniform(0.1, 0.7) * crown, 0.0)
            zc = z0 + h * r2.uniform(0.55, 0.95)
            k = crown * r2.uniform(0.30, 0.50) / 50.0
            wx, wy = f.world(lx + dx, ly + dy)
            f.b.mesh("tree_crown", TREEM["leafA" if i % 2 else "leafB"], "leaf_card", wx, wy, f.oz + zc, f.yaw + a,
                     sx=k, sy=k, sz=k * 0.8)
        wx, wy = f.world(lx, ly)
        k = crown * 0.55 / 50.0
        f.b.mesh("tree_crown", TREEM["leafA"], "leaf_card", wx, wy, f.oz + z0 + h * 0.93, f.yaw, sx=k, sy=k, sz=k * 0.76)
    else:
        f.ell("tree_crown", leaf, lx, ly, z0 + h * 0.93, crown * 0.55, crown * 0.55, crown * 0.42)
    if grate:
        f.box("tree_grate", "dark_metal", lx, ly, -1.0, 1.5, 150.0, 150.0)
    bump("trees")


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
    """A park bench, 1.8 m: three seat slats, two back slats, cast end frames. It faces local -x of its turn.
    Slats are dark metal (the photoreal pass removes the brown timber)."""
    bf = f.sub(lx, ly, yaw, z0)
    for k in range(3):
        bf.box("bench_slat", "dark_metal", -18.0 + k * 14.0, 0.0, 42.0, 46.0, 11.0, 180.0)
    for k in range(2):
        bf.box("bench_slat", "dark_metal", 22.0 + k * 2.0, 0.0, 58.0 + k * 16.0, 68.0 + k * 16.0, 3.0, 180.0)
    for sy in (-80.0, 80.0):
        bf.box("bench_frame", "black", 0.0, sy, 0.0, 46.0, 46.0, 6.0)
        bf.box("bench_frame", "black", 24.0, sy, 46.0, 86.0, 5.0, 6.0)
    bump("benches")


def lamp_post(f, lx, ly, z0, h=420.0):
    """A classic black lamp post: a stepped base, a fluted pole, a glazed lantern in a metal frame and a cap."""
    f.cyl("lamp_base", "black", lx, ly, z0 - 2.0, z0 + 40.0, 16.0)
    f.cyl("lamp_base", "black", lx, ly, z0 + 40.0, z0 + 60.0, 11.0)
    f.cyl("lamp_pole", "black", lx, ly, z0 + 58.0, z0 + h - 50.0, 6.0)
    f.cyl("lamp_collar", "brass", lx, ly, z0 + h - 52.0, z0 + h - 44.0, 8.0)
    f.box("lamp_lantern", "lantern", lx, ly, z0 + h - 42.0, z0 + h + 14.0, 26.0, 26.0)
    f.box("lamp_frame", "black", lx, ly, z0 + h - 46.0, z0 + h - 42.0, 32.0, 32.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("lamp_frame", "black", lx + sx * 13.5, ly + sy * 13.5, z0 + h - 44.0, z0 + h + 16.0, 3.0, 3.0)
    f.box("lamp_frame", "black", lx, ly, z0 + h + 14.0, z0 + h + 18.0, 31.0, 31.0)
    f.cone("lamp_cap", "black", lx, ly, z0 + h + 16.0, z0 + h + 46.0, 26.0)
    f.cyl("lamp_finial", "brass", lx, ly, z0 + h + 42.0, z0 + h + 52.0, 4.0)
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


SEDAN = {"ax": 130.0, "bw": 90.0, "tw": 24.0, "wr": 33.0, "hy": 42.0, "lw": 30.0, "head": (213.0, 62.0, 8.0),
         "tail": (-214.5, 64.0, 8.0)}


def car(f, lx, ly, z0, yaw, paint):
    """A low luxury saloon: the city traffic kit's real sedan meshes (shaped body, glasshouse, black trim, ring
    tyres with recessed rims) with lit head and tail lamps. The old stacked-box car is the fallback when a mesh is
    missing. Real sedan: 4.30 m x 1.80 m x 1.42 m."""
    cf = f.sub(lx, ly, yaw, z0)
    if CARM:
        cf.mesh("car_body", CARM["body"], paint, 0.0, 0.0, 0.0)
        cf.mesh("car_glass", CARM["glass"], "car_glass", 0.0, 0.0, 0.0)
        cf.mesh("car_trim", CARM["trim"], "car_trim", 0.0, 0.0, 0.0)
        wy = SEDAN["bw"] + 1.0 - SEDAN["tw"] / 2.0
        for sy in (-1.0, 1.0):
            for wx in (-SEDAN["ax"], SEDAN["ax"]):
                for key, mk in (("tyre", "tyre"), ("rim", "rim_std")):
                    cf.mesh("car_" + key, CARM[key], mk, wx, sy * wy, SEDAN["wr"],
                            sx=2.0 * SEDAN["wr"] / 100.0, sy=SEDAN["tw"] / 100.0, sz=2.0 * SEDAN["wr"] / 100.0)
        hx, hz, hh = SEDAN["head"]
        tx, tz, th = SEDAN["tail"]
        for sy in (-1.0, 1.0):
            cf.box("car_head", "head_lamp", hx, sy * SEDAN["hy"], hz - hh / 2.0, hz + hh / 2.0, 6.0, SEDAN["lw"])
            cf.box("car_tail", "tail_lamp", tx, sy * SEDAN["hy"], tz - th / 2.0, tz + th / 2.0, 4.0, SEDAN["lw"])
        cf.box("car_plate", "plate", 215.6, 0.0, 39.5, 50.5, 1.2, 52.0)
        cf.box("car_plate", "plate", -215.6, 0.0, 42.5, 53.5, 1.2, 52.0)
    else:
        cf.box("car_body", paint, 0.0, 0.0, 22.0, 78.0, 500.0, 192.0)
        cf.box("car_body", paint, 160.0, 0.0, 70.0, 86.0, 160.0, 186.0, pitch=-3.0)      # bonnet
        cf.box("car_body", paint, -190.0, 0.0, 70.0, 90.0, 110.0, 186.0)                  # boot deck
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


def awning(ff, u, width, z_top, mk, proj=150.0, slope=20.0):
    """A sloping fabric awning on a face frame: the cloth, a scalloped valance, and two slim arms."""
    p = math.radians(slope)
    ln = proj / math.cos(p)
    ff.boxc("awning", mk, proj / 2.0, u, z_top - math.tan(p) * proj / 2.0, ln, width, 2.0, pitch=-slope)
    zf = z_top - math.tan(p) * proj
    ff.box("awning_valance", mk, proj, u, zf - 28.0, zf, 2.0, width)
    for s in (-1.0, 1.0):
        ff.boxc("awning_arm", "black", proj / 2.0, u + s * (width / 2.0 - 6.0),
                z_top - math.tan(p) * proj / 2.0 - 14.0, ln, 2.5, 2.5, pitch=-slope)
    ff.box("awning_box", "black", 5.0, u, z_top - 6.0, z_top + 10.0, 10.0, width + 6.0)


def window(ff, rng, u, z0, ww, wh, arched=False, hood=0, mull="white_trim", shutters=True, flower=False):
    """A tall window on a face frame (x out of the wall, y along it): a recessed pane (lit, dim or dark), a stone
    architrave, a projecting sill, French mullions, and a hood: 0 none, 1 cornice, 2 triangular pediment. Old Town
    adds dark louvred shutters and, sometimes, a flower box."""
    r = rng.random()
    mk = "window_lit" if r < 0.34 else ("window_dim" if r < 0.55 else "window_dark")
    ff.box("win_pane", mk, 1.2, u, z0, z0 + wh, 2.0, ww)
    ff.box("win_mull", mull, 2.6, u, z0, z0 + wh, 3.0, 5.0)
    ff.box("win_mull", mull, 2.6, u, z0 + wh * 0.72, z0 + wh * 0.72 + 5.0, 3.0, ww)
    ff.box("win_glass", "glass", 3.0, u, z0 + 3.0, z0 + wh - 3.0, 1.0, ww - 4.0)   # the pass: a glazing sheet
    if wh > 170.0:
        ff.box("win_transom", mull, 2.8, u, z0 + wh * 0.5, z0 + wh * 0.5 + 4.0, 2.4, ww - 6.0)
    for s in (-1.0, 1.0):
        ff.box("win_surround", "stone_trim", 6.0, u + s * (ww / 2.0 + 7.0), z0 - 4.0, z0 + wh + 4.0, 12.0, 14.0)
    ff.box("win_sill", "stone_trim", 9.0, u, z0 - 14.0, z0 - 2.0, 18.0, ww + 44.0)
    top = z0 + wh
    if arched:
        ff.rod("win_arch", mk, 0.6, u, top, 2.0, ww / 2.0, pitch=90.0)
        for k in range(7):                       # voussoirs round the arch, the middle one the keystone
            a = math.radians(15.0 + k * 25.0)
            rr = ww / 2.0 + 8.0
            ff.boxc("win_voussoir", "stone_trim", 6.0, u + math.cos(a) * rr, top + math.sin(a) * rr,
                    12.0, 14.0, 22.0 if k == 3 else 16.0, roll=-(15.0 + k * 25.0 - 90.0))
    else:
        ff.box("win_surround", "stone_trim", 6.0, u, top, top + 16.0, 12.0, ww + 28.0)
        if hood == 1:
            ff.box("win_hood", "stone_trim", 12.0, u, top + 26.0, top + 40.0, 22.0, ww + 60.0)
            for s in (-1.0, 1.0):
                ff.box("win_console", "stone_trim", 10.0, u + s * (ww / 2.0 + 18.0), top + 4.0, top + 26.0, 16.0, 10.0)
        elif hood == 2:
            for s in (-1.0, 1.0):
                ff.boxc("win_pediment", "stone_trim", 11.0, u + s * (ww + 50.0) / 4.0, top + 44.0, 20.0,
                        (ww + 60.0) / 2.0 / math.cos(math.radians(18.0)), 9.0, roll=s * 18.0)
            ff.box("win_hood", "stone_trim", 11.0, u, top + 18.0, top + 30.0, 20.0, ww + 66.0)
    if shutters:
        for s in (-1.0, 1.0):
            su = u + s * (ww / 2.0 + 26.0)
            ff.box("shutter", "dark_metal", 8.0, su, z0 - 2.0, z0 + wh, 4.0, ww / 2.0)
            for k in range(max(3, int(wh / 40.0))):
                zz = z0 + 8.0 + k * 36.0
                if zz + 6.0 < z0 + wh:
                    ff.box("shutter_louver", "black", 10.5, su, zz, zz + 6.0, 1.5, ww / 2.0 - 10.0)
    if flower:
        ff.box("win_box", "planter", 12.0, u, z0 - 34.0, z0 - 16.0, 22.0, ww - 10.0)
        for k in range(5):
            ff.ell("win_flower", "flower_red" if k % 2 else "flower_white", 14.0, u - ww / 2.0 + 14.0 + k * (ww - 28.0) / 4.0,
                   z0 - 8.0, 9.0, 8.0, 7.0)


def iron_balcony(ff, u, z, width, depth=55.0):
    """A wrought-iron balcony on two brackets, its floor at z: stone slab, top and bottom rails, upright bars."""
    ff.box("balc_slab", "stone_trim", depth / 2.0, u, z - 10.0, z, depth, width)
    for s in (-1.0, 1.0):
        ff.box("balc_bracket", "black", depth - 14.0, u + s * (width / 2.0 - 10.0), z - 42.0, z - 10.0, 8.0, 8.0)
    ff.box("balc_rail", "black", depth - 8.0, u, z + 80.0, z + 85.0, 5.0, width)
    ff.box("balc_rail", "black", depth - 8.0, u, z + 8.0, z + 12.0, 4.0, width)
    n = max(3, int(width / 18.0))
    for i in range(n):
        y = u - width / 2.0 + 9.0 + (width - 18.0) * i / (n - 1)
        ff.box("balc_bar", "black", depth - 8.0, y, z + 10.0, z + 80.0, 3.0, 3.0)


def balconette(ff, u, z, width, depth=70.0):
    """A stone balcony on two corbels with turned balusters and a handrail, its floor at z."""
    ff.box("bal_slab", "stone_trim", depth / 2.0, u, z - 14.0, z, depth, width)
    for s in (-1.0, 1.0):
        ff.box("bal_corbel", "stone_trim", depth / 2.0 - 8.0, u + s * (width / 2.0 - 18.0), z - 50.0, z - 14.0,
               depth - 16.0, 16.0)
    n = max(3, int(width / 16.0))
    for i in range(n):
        y = u - width / 2.0 + 10.0 + (width - 20.0) * i / (n - 1)
        ff.cyl("baluster", "stone_trim", depth - 10.0, y, z, z + 72.0, 4.2)
    for s in (-1.0, 1.0):
        ff.box("bal_post", "stone_trim", depth / 2.0, u + s * (width / 2.0 - 7.0), z, z + 80.0, depth - 4.0, 14.0)
    ff.box("bal_rail", "stone_trim", depth - 10.0, u, z + 72.0, z + 82.0, 16.0, width)
    ff.box("bal_rail", "stone_trim", depth / 2.0, u, z + 72.0, z + 82.0, depth, 12.0)


def balustrade(ff, u0, u1, z, h=95.0, x=0.0):
    """A parapet balustrade along a face (x out, y along) at height z: plinth course, balusters, coping."""
    w = u1 - u0
    ff.box("par_base", "stone_trim", x, (u0 + u1) / 2.0, z, z + 16.0, 30.0, w)
    ff.box("par_coping", "stone_trim", x, (u0 + u1) / 2.0, z + h - 12.0, z + h, 34.0, w)
    n = int(w / 17.0)
    for i in range(n):
        y = u0 + 9.0 + (w - 18.0) * i / max(1, n - 1)
        if i % 10 == 0:
            ff.box("par_pier", "stone_trim", x, y, z + 16.0, z + h - 12.0, 26.0, 24.0)
        else:
            ff.cyl("baluster", "stone_trim", x, y, z + 16.0, z + h - 12.0, 4.6)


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
    # the pass: a transom bar and a counter with bottles, so the glass shows a place, not a flat lit panel
    f.box("sf_transom", frame, gx + 3.0, uc, z1 - 44.0, z1 - 38.0, 5.0, w - 8.0)   # recessed 1 cm: never coplanar with the frame bars
    cx = gx - room * 0.5
    f.box("sf_counter", "stone_trim", cx, uc, z0 + 2.0, z0 + 104.0, 66.0, w * 0.62)
    f.box("sf_counter_face", "black", cx + 34.0, uc, z0 + 4.0, z0 + 100.0, 3.0, w * 0.62)
    nb = max(2, int(w * 0.62 / 70.0))
    for i in range(nb):
        by = uc - w * 0.31 + 35.0 + (w * 0.62 - 70.0) * i / max(1, nb - 1)
        f.cyl("sf_bottle", "bottle", cx, by, z0 + 104.0, z0 + 130.0 + (i % 3) * 6.0, 2.6 + (i % 3) * 0.5)
    for s in (-1.0, 1.0):                                                           # reveals
        f.box("sf_reveal", frame, gx + recess / 2.0, uc + s * (w / 2.0 - 3.0), z0, z1, recess, 6.0)
    if door_at is not None:
        dw = 100.0
        for s in (-1.0, 1.0):
            f.box("sf_door_jamb", frame, gx + 2.0, door_at + s * (dw / 2.0 + 3.0), z0, z1 - 8.0, 6.0, 6.0)
        f.box("sf_door_head", frame, gx + 2.0, door_at, z1 - 20.0, z1 - 8.0, 6.0, dw + 12.0)
        f.box("sf_door_glass", glass, gx + 1.0, door_at, z0 + 6.0, z1 - 22.0, 2.0, dw)
        f.box("sf_door", "brass", gx + 5.0, door_at, z0 + 95.0, z0 + 100.0, 3.0, 40.0)   # pull handle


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
                pts[key] = clear.ground(wx, wy)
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
            zj = ((i * 7 + j * 13) % 5) * 0.12      # a hair of height difference so edge overlaps never flicker
            b.box(f"pave_{mk}", mk, wx, wy, pts["c"] - 11.0 + zj, tx + 4.0, ty + 4.0, 24.0, f.yaw, pitch, roll)
            n += 1
    bump("paving tiles", n)
    return n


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


def garage(b, clear, rng, cx, cy, yaw, w, d, decks, what, core_mk="stone_white"):
    """A 4-6 deck garage (job 24's look): open decks behind metal screens and rails, a column grid, painted bays
    with parked cars, lit soffits, a ramp along one side and a stone stair core with a lit glass slot. Local x is w."""
    lh = 320.0
    h = decks * lh + 160.0
    s = find_lot(clear, [(cx, cy)], w, d, h, yaw, what)
    if s is None:
        SKIPPED.append(what)
        return None
    f = site_frame(b, s)
    plinth(f, s)
    core = (-w / 2.0 + 300.0, d / 2.0 - 300.0, 300.0)            # stair core centre and half size
    ramp = (w / 2.0 - 200.0, d / 2.0 - 1000.0, 200.0, 600.0)     # ramp centre and half sizes (x, y)

    def free(lx, ly, hx, hy):
        for ox, oy, ax, ay in ((core[0], core[1], core[2], core[2]), ramp):
            if abs(lx - ox) < hx + ax + 20.0 and abs(ly - oy) < hy + ay + 20.0:
                return False
        return True

    for k in range(decks + 1):
        z = k * lh
        f.box("gar_slab", "concrete", 0.0, 0.0, z, z + 30.0, w, d)
        if k:
            for sx in (-1.0, 1.0):
                f.box("gar_screen", "grille", sx * (w / 2.0 - 4.0), 0.0, z + 30.0, z + 140.0, 8.0, d)
                f.box("gar_screen", "grille", 0.0, sx * (d / 2.0 - 4.0), z + 30.0, z + 140.0, w, 8.0)
                f.box("gar_rail", "concrete", sx * (w / 2.0 - 10.0), 0.0, z + 140.0, z + 150.0, 20.0, d)
                f.box("gar_rail", "concrete", 0.0, sx * (d / 2.0 - 10.0), z + 140.0, z + 150.0, w, 20.0)
    nx = max(2, int(w // 750.0))
    ny = max(2, int(d // 1100.0))
    rows = [-d / 2.0 + 550.0 + i * 1100.0 for i in range(ny) if -d / 2.0 + 550.0 + i * 1100.0 < d / 2.0 - 400.0]
    for k in range(decks):
        z = k * lh + 30.0
        for i in range(nx + 1):
            lx = -w / 2.0 + 120.0 + (w - 240.0) * i / nx
            for j in range(ny + 1):
                ly = -d / 2.0 + 120.0 + (d - 240.0) * j / ny
                if free(lx, ly, 25.0, 25.0) and all(abs(ly - r) > 290.0 for r in rows):
                    f.box("gar_column", "concrete", lx, ly, z, (k + 1) * lh, 50.0, 50.0)
        for ly in rows:
            lx = -w / 2.0 + 400.0
            while lx < w / 2.0 - 300.0:
                if free(lx, ly, 100.0, 255.0):
                    if rng.random() < 0.72:
                        car(f, lx, ly, z, 90.0 if (ly < 0) else -90.0,
                            rng.choice(("paint_nero", "paint_perla", "paint_argento", "paint_notte")))
                    f.box("gar_stripe", "stone_trim", lx + 140.0, ly, z, z + 0.6, 8.0, 500.0)
                lx += 280.0
        f.box("gar_light", "soffit_glow", 0.0, 0.0, (k + 1) * lh - 3.0, (k + 1) * lh, 40.0, d - 400.0)
    rl = math.hypot(2 * ramp[3], lh)
    f.boxc("gar_ramp", "concrete", ramp[0], ramp[1], lh / 2.0, 2 * ramp[2], rl, 25.0,
           roll=-math.degrees(math.atan2(lh, 2 * ramp[3])))
    f.box("gar_core", core_mk, core[0], core[1], 0.0, h, 2 * core[2], 2 * core[2])
    f.box("gar_core_glass", "window_lit", core[0] + core[2] + 1.0, core[1], 40.0, h - 60.0, 2.0, 140.0)
    claim_site(clear, s, 20.0)
    bump("garage decks", decks)
    log(f"  {what}: {decks} decks")
    return s

# ================================================================== Old Town kit
def gable_roof(f, w, d, z0, h, ov=90.0, mk="roof_slate", gable_mk="stone_trim", gables=True, ov_gable=0.0):
    """A pitched slate roof over a w (x) by d (y) building: two slopes meeting a ridge along y, an overhang at the
    eaves, a metal ridge cap and stepped stone gable walls at the ends. z0 is the eave line, h the ridge above it.
    The gable ends stop at the wall plane unless ov_gable is set (the pass): with a terrace's party walls, the old
    80 cm end overhang ran each roof into the neighbouring house."""
    W, D = w + 2.0 * ov, d + 2.0 * ov_gable
    Ds = D - 2.0            # slopes stop 1 cm short of each gable end: two neighbours' roof ends never share a face
    a = math.degrees(math.atan2(h, W / 2.0))
    sl = math.hypot(W / 2.0, h)
    for sx in (1.0, -1.0):
        f.boxc("roof_slope", mk, sx * W / 4.0, 0.0, z0 + h / 2.0 - 3.0, sl + 10.0, Ds, 9.0, pitch=-sx * a)  # negative pitch drops the +x end: each slope falls from the ridge to its eave
    f.box("roof_ridge", "roof_metal", 0.0, 0.0, z0 + h - 3.0, z0 + h + 5.0, 24.0, Ds - 12.0)
    if gables:
        n = 6
        for sy in (-1.0, 1.0):
            for k in range(n):
                zz = z0 + h * k / n
                ww = W * (1.0 - (k + 0.4) / n)
                # 20 cm in from the roof end: at a party wall the neighbouring house's gable is 12 cm away, so
                # the two never interpenetrate (the pass puts a gable at every end)
                f.box("gable_step", gable_mk, 0.0, sy * (D / 2.0 - 20.0), zz, zz + h / n + 0.5, ww, 14.0)
    bump("roofs")


def dormer(f, rng, dy, x_eave, x_ridge, z_eave, z_ridge, w=150.0):
    """A dormer on a front roof slope: a stone face with a lit window, cheeks, a sill and a small pitched cap.
    The slope runs from (x_eave, z_eave) at the eave up to (x_ridge, z_ridge)."""
    t = rng.uniform(0.30, 0.55)
    x = x_eave + (x_ridge - x_eave) * t
    z = z_eave + (z_ridge - z_eave) * t
    fx = x + 30.0
    f.box("dormer_face", "stone_trim", fx, dy, z - 120.0, z + 110.0, 10.0, w)
    for sy in (-1.0, 1.0):
        f.box("dormer_cheek", "stone_trim", fx - 60.0, dy + sy * (w / 2.0 - 5.0), z - 120.0, z + 110.0, 130.0, 10.0)
    f.box("dormer_win", "window_lit" if rng.random() < 0.55 else "window_dim", fx + 6.0, dy, z - 90.0, z + 80.0, 2.0,
          w - 40.0)
    f.box("dormer_glass", "glass", fx + 7.5, dy, z - 87.0, z + 77.0, 1.0, w - 44.0)
    f.box("dormer_mull", "white_trim", fx + 9.0, dy, z - 90.0, z + 80.0, 2.5, 5.0)
    f.box("dormer_sill", "stone_trim", fx + 8.0, dy, z - 100.0, z - 90.0, 16.0, w + 16.0)
    for sy in (-1.0, 1.0):
        f.boxc("dormer_cap", "roof_slate", fx - 35.0, dy + sy * (w / 4.0 + 6.0), z + 130.0, 150.0, w / 2.0 + 30.0, 8.0,
               roll=sy * 32.0)  # positive roll drops the +y end: each cap falls to its outer edge
    bump("dormers")


def chimney(f, ly, z0, z1, w=70.0, d=90.0):
    """A stone chimney at the ridge with a proud cap and two pots."""
    f.box("chimney", "stone_light", 0.0, ly, z0, z1, d, w)
    f.box("chimney_cap", "stone_trim", 0.0, ly, z1, z1 + 14.0, d + 18.0, w + 18.0)
    for sy in (-1.0, 1.0):
        f.cyl("chimney_pot", "stone_trim", 0.0, ly + sy * (w / 4.0), z1 + 14.0, z1 + 54.0, 12.0)
    bump("chimneys")


def turret(f, lx, ly, z0, z1, r=170.0):
    """A round corner turret with a conical slate roof and a brass finial."""
    f.cyl("turret_body", "stone_light", lx, ly, z0, z1, r)
    f.cyl("turret_band", "stone_trim", lx, ly, z1 - 26.0, z1, r + 8.0)
    for k in range(6):
        a = k * 60.0
        x, y = rel(lx, ly, a, r - 6.0, 0.0)
        f.boxc("turret_win", "window_lit" if k % 2 else "window_dim", x, y, z0 + (z1 - z0) * 0.6, 2.0, 36.0, 90.0,
               yaw=a)
    f.cyl("turret_cornice", "stone_trim", lx, ly, z1, z1 + 24.0, r + 26.0)
    f.cone("turret_roof", "roof_slate", lx, ly, z1 + 24.0, z1 + 430.0, r + 30.0)
    f.cyl("turret_finial", "brass", lx, ly, z1 + 430.0, z1 + 500.0, 4.0)
    f.ell("turret_finial", "brass", lx, ly, z1 + 502.0, 10.0, 10.0, 10.0)
    bump("turrets")


def wall_lamp(f, ly, z, glow=False):
    """A wrought-iron wall lantern on the facade: bracket, arm, glowing lantern, cap (a point light only if glow)."""
    f.box("wall_bracket", "black", 35.0, ly, z, z + 6.0, 70.0, 6.0)
    f.box("wall_arm", "black", 70.0, ly, z + 2.0, z + 8.0, 6.0, 6.0)
    f.box("wall_lantern", "lantern", 72.0, ly, z - 42.0, z + 6.0, 26.0, 26.0)
    f.cone("wall_lantern_cap", "black", 72.0, ly, z + 6.0, z + 22.0, 20.0)
    if glow:
        f.light("wall_light", 72.0, ly, z - 20.0, 220.0, 600.0, (255, 196, 130))


def hanging_sign(f, text, ly, z, rgb=(255, 220, 170), size=10.0):
    """A bracket with a hanging board and its lit name, set square to the facade so it reads along the street."""
    f.box("sign_bracket", "black", 55.0, ly, z + 42.0, z + 46.0, 110.0, 5.0)
    f.cyl("sign_hook", "black", 100.0, ly, z + 10.0, z + 42.0, 2.5)
    f.box("sign_board", "black", 60.0, ly, z - 46.0, z + 8.0, 100.0, 6.0)
    f.box("sign_edge", "brass", 60.0, ly, z - 46.0, z - 42.0, 102.0, 3.0)
    f.text("sign_text", text, 60.0, ly - 5.0, z - 20.0, size, rgb, yaw=-90.0)


def festoon(b, x0, y0, z0, x1, y1, z1, sag=70.0, step=260.0):
    """A sagging wire with warm bulbs between two points (hangs above head height; no clearance needed)."""
    ln = math.hypot(x1 - x0, y1 - y0)
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        hl = math.hypot(dx, dy)
        if hl < 0.5:
            continue
        b.box("festoon_wire", "wire", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, dz), 1.0, 1.0, math.degrees(math.atan2(dy, dx)),
              -math.degrees(math.atan2(dz, hl)))
    for i, p in enumerate(pts[1:-1]):
        b.cyl("festoon_holder", "black", p[0], p[1], p[2] - 2.75, 4.5, 1.5)
        b.ell("festoon_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 9.0, 4.0, 4.0, 5.5)
    bump("festoon spans")


def festoon_post(b, clear, f, lx, ly, h=430.0, z0=None):
    """A slim black festoon post at a local spot (on the ground, or on z0 on a plinth); its top (x, y, z) or None."""
    if z0 is None:
        z = spot_ok(clear, f, lx, ly, 20.0, 20.0, h, "festoon post")
        if z is None:
            return None
    else:
        z = f.oz + z0
    pf = Frame(b, *f.world(lx, ly), z, f.yaw)
    pf.cyl("festoon_post", "black", 0.0, 0.0, -2.0, h - 20.0, 5.0)
    pf.cyl("festoon_cap", "black", 0.0, 0.0, h - 20.0, h - 12.0, 8.0)
    pf.ell("festoon_finial", "bulb_warm", 0.0, 0.0, h - 4.0, 5.0, 5.0, 6.0)
    x, y = f.world(lx, ly)
    return x, y, z + h - 14.0


def fountain(f, lx, ly, z0, r=380.0):
    """A stone fountain: a round basin with water, a two-tier stem and bowls, falling water and a jet. The basin
    wall is a ring of stone segments (the photoreal pass): a solid cylinder rim used to hide the water."""
    f.cyl("fnt_base", "plinth", lx, ly, z0 - 10.0, z0 + 30.0, r)
    n = 48
    chord = 2.0 * (r - 16.0) * math.sin(math.pi / n) + 10.0   # +10: segments overlap, so no V-notch at the outer face
    for k in range(n):
        a = k * 360.0 / n
        x, y = rel(lx, ly, a, r - 16.0, 0.0)
        f.box("fnt_rim", "marble", x, y, z0 + 30.0, z0 + 55.0, chord, 32.0, yaw=a + 90.0)
    f.cyl("fnt_water", "water", lx, ly, z0 + 38.0, z0 + 46.0, r - 30.0)
    f.cyl("fnt_stem", "marble", lx, ly, z0 + 36.0, z0 + 190.0, 60.0)      # from under the water, never floating
    cone_down(f, "fnt_bowl_under", "marble", lx, ly, z0 + 120.0, z0 + 180.0, 140.0)
    f.cyl("fnt_bowl", "marble", lx, ly, z0 + 180.0, z0 + 200.0, 150.0)
    f.cyl("fnt_water2", "water", lx, ly, z0 + 198.0, z0 + 203.0, 136.0)
    f.cyl("fnt_stem2", "marble", lx, ly, z0 + 200.0, z0 + 290.0, 26.0)
    f.ell("fnt_finial", "marble", lx, ly, z0 + 310.0, 20.0, 20.0, 28.0)
    f.cyl("fnt_jet", "jet", lx, ly, z0 + 320.0, z0 + 430.0, 4.0)
    for k in range(8):
        a = k * 45.0
        x, y = rel(lx, ly, a, r - 30.0, 0.0)
        f.boxc("fnt_fall", "jet", x, y, z0 + 44.0, 4.0, 22.0, 6.0, yaw=a)
    for k in range(4):
        a = k * 90.0 + 45.0
        x, y = rel(lx, ly, a, 150.0, 0.0)
        f.boxc("fnt_fall2", "jet", x, y, z0 + 186.0, 4.0, 18.0, 5.0, yaw=a)
    bump("fountains")


def bandstand(b, clear, f, lx, ly):
    """A round cast-iron bandstand: stepped stone base, eight columns with a railed ring, a slate cone roof and a
    brass finial, warm light under the roof."""
    z = spot_ok(clear, f, lx, ly, 590.0, 590.0, 800.0, "bandstand")
    if z is None:
        return None
    bf = Frame(b, *f.world(lx, ly), z, f.yaw)
    bf.cyl("band_step", "plinth_cap", 0.0, 0.0, -10.0, 8.0, 540.0)
    bf.cyl("band_step", "plinth_cap", 0.0, 0.0, 8.0, 18.0, 500.0)
    bf.cyl("band_floor", "plinth", 0.0, 0.0, 18.0, 38.0, 470.0)
    for k in range(8):
        a = k * 45.0 + 22.5
        x, y = rel(0.0, 0.0, a, 390.0, 0.0)
        bf.cyl("band_column", "black", x, y, 38.0, 330.0, 9.0)
        bf.cyl("band_collar", "brass", x, y, 300.0, 315.0, 12.0)
    for k in range(8):
        am = k * 45.0 + 45.0
        x, y = rel(0.0, 0.0, am, 390.0, 0.0)
        ln = 2.0 * 390.0 * math.sin(math.radians(22.5))
        bf.box("band_rail", "black", x, y, 105.0, 112.0, ln, 5.0, yaw=am + 90.0)
        bf.box("band_rail", "black", x, y, 55.0, 60.0, ln, 4.0, yaw=am + 90.0)
    bf.cyl("band_fascia", "stone_trim", 0.0, 0.0, 322.0, 342.0, 560.0)
    bf.cone("band_roof", "roof_slate", 0.0, 0.0, 340.0, 720.0, 570.0)
    bf.cyl("band_finial", "brass", 0.0, 0.0, 715.0, 790.0, 4.0)
    bf.ell("band_finial", "brass", 0.0, 0.0, 793.0, 11.0, 11.0, 11.0)
    bf.light("band_light", 0.0, 0.0, 280.0, 600.0, 900.0, (255, 214, 170))
    bump("bandstands")
    return z


def clock_face(f, zc, r=120.0):
    """A clock face on a face frame (local x out of the tower): black ring, white dial, twelve ticks, two hands, hub."""
    f.rod("clock_ring", "black", -2.0, 0.0, zc, 6.0, r + 14.0, pitch=90.0)
    f.rod("clock_dial", "marble", 2.0, 0.0, zc, 6.0, r, pitch=90.0)
    for k in range(12):
        a = math.radians(k * 30.0)
        f.box("clock_tick", "black", 6.5, math.sin(a) * (r - 16.0),
              zc + math.cos(a) * (r - 16.0) - 7.0, zc + math.cos(a) * (r - 16.0) + 7.0, 2.0, 5.0, roll=-k * 30.0)
    f.box("clock_hand", "black", 6.5, 0.0, zc - 4.0, zc + r * 0.72, 2.0, 7.0)          # minute hand, up
    f.box("clock_hand", "black", 6.5, r * 0.34, zc - 4.0, zc + 4.0, 2.0, r * 0.42)      # hour hand, to 3
    f.rod("clock_hub", "brass", 7.0, 0.0, zc, 4.0, 10.0, pitch=90.0)


def clock_tower(b, clear, f, lx, ly, name):
    """Old Town's clock tower: a stone shaft on a stepped plinth, rusticated courses and quoins, a clock stage with
    four faces, a belfry with louvred openings, a slate spire and a brass finial. Its name is set over the door."""
    z = spot_ok(clear, f, lx, ly, 470.0, 470.0, 3520.0, "clock tower")
    if z is None:
        return None
    tf = Frame(b, *f.world(lx, ly), z, f.yaw)
    for k in range(3):
        tf.box("clk_step", "plinth_cap", 0.0, 0.0, -30.0 + k * 12.0, -18.0 + k * 12.0, 900.0 - k * 60.0,
               900.0 - k * 60.0)
    tf.box("clk_base", "plinth", 0.0, 0.0, 6.0, 120.0, 700.0, 700.0)
    tf.box("clk_base_cap", "plinth_cap", 0.0, 0.0, 120.0, 132.0, 740.0, 740.0)
    tf.box("clk_shaft", "stone_light", 0.0, 0.0, 132.0, 1750.0, 520.0, 520.0)
    for k in range(8):                       # rusticated courses up the lower shaft
        z0 = 132.0 + k * 62.0
        tf.box("clk_rustic", "stone", 0.0, 0.0, z0, z0 + 30.0, 534.0 if k % 2 else 526.0, 534.0 if k % 2 else 526.0)
    for k in range(11):                      # quoins
        zz = 640.0 + k * 100.0
        for sx in (-1.0, 1.0):
            for sy in (-1.0, 1.0):
                tf.box("clk_quoin", "stone_trim", sx * 258.0, sy * 258.0, zz, zz + 46.0, 64.0, 64.0)
    for zb in (760.0, 1120.0, 1480.0):        # string courses
        tf.box("clk_band", "stone_trim", 0.0, 0.0, zb, zb + 18.0, 540.0, 540.0)
    # the door and its name, on the -x face (build_clock_plaza turns the tower so this face looks at the plaza's
    # open front side)
    df = tf.sub(-260.0, 0.0, 180.0)
    df.box("clk_door_frame", "stone_trim", 0.0, 0.0, 132.0, 420.0, 8.0, 200.0)
    df.box("clk_door", "dark_metal", -2.0, 0.0, 132.0, 396.0, 6.0, 156.0)
    df.box("clk_door_split", "black", 0.5, 0.0, 132.0, 396.0, 2.0, 4.0)
    df.rod("clk_door_arch", "stone_trim", 0.0, 0.0, 420.0, 8.0, 100.0, roll=90.0)
    tf.text("clock_name", name, -271.0, 0.0, 470.0, 20.0, (240, 226, 198), yaw=180.0)
    # clock stage
    tf.box("clk_stage", "stone_light", 0.0, 0.0, 1750.0, 2020.0, 560.0, 560.0)
    tf.box("clk_stage_cornice", "stone_trim", 0.0, 0.0, 1990.0, 2020.0, 600.0, 600.0)
    for a in (0.0, 90.0, 180.0, 270.0):
        ff = tf.sub(*rel(0.0, 0.0, a, 280.0, 0.0), a)
        clock_face(ff, 1885.0, 130.0)
        if a in (0.0, 180.0):
            ff.light("clock_light", 0.0, 0.0, 1885.0, 300.0, 900.0, (255, 236, 200))
    # belfry and spire
    tf.box("clk_belfry", "stone_light", 0.0, 0.0, 2020.0, 2400.0, 440.0, 440.0)
    for a in (0.0, 90.0, 180.0, 270.0):
        ff = tf.sub(*rel(0.0, 0.0, a, 220.0, 0.0), a)
        ff.box("belfry_open", "black", 0.0, 0.0, 2080.0, 2330.0, 8.0, 250.0)
        for k in range(6):
            ff.box("belfry_louver", "dark_metal", 4.0, 0.0, 2100.0 + k * 38.0, 2110.0 + k * 38.0, 8.0, 230.0)
    tf.box("clk_cornice", "stone_trim", 0.0, 0.0, 2400.0, 2440.0, 520.0, 520.0)
    tf.cone("clk_spire", "roof_slate", 0.0, 0.0, 2440.0, 3260.0, 320.0)
    tf.cyl("clk_finial", "brass", 0.0, 0.0, 3250.0, 3400.0, 5.0)
    tf.ell("clk_finial", "brass", 0.0, 0.0, 3405.0, 13.0, 13.0, 13.0)
    tf.box("clk_vane_n", "brass", 0.0, 0.0, 3390.0, 3396.0, 4.0, 120.0)
    tf.box("clk_vane_e", "brass", 0.0, 0.0, 3390.0, 3396.0, 120.0, 4.0)
    bump("clock towers")
    return z


# ------------------------------------------------------------------ Old Town houses
GROUND_LOOKS = {
    "wine": {"interior": "int_wine", "awning": "awning_red", "frame": "black", "sign": (255, 214, 160)},
    "bistro": {"interior": "int_bistro", "awning": "awning_cream", "frame": "black", "sign": (255, 220, 170)},
    "cafe": {"interior": "int_bistro", "awning": "awning_green", "frame": "black", "sign": (255, 220, 170)},
    "shop": {"interior": "int_shop", "awning": "awning_cream", "frame": "black", "sign": (255, 220, 170)},
    "hotel": {"interior": "int_hotel", "awning": None, "frame": "brass", "sign": (255, 232, 190)},
}


def old_town_building(b, clear, rng, spot, yaw, W, D, floors, stone, look, names, what, turret_corner=False,
                      exposed=("front", "back"), claim=True):
    """A 3-5 storey Old Town house: local +x faces the street, W along it, D deep. A lit ground floor (wine bar,
    bistro, cafe, shop or hotel lobby) in real rooms behind glass, shuttered windows above with sills, surrounds and
    flower boxes, string courses, a dentil cornice, a pitched slate roof with lit dormers and chimneys, a wall
    lantern, a hanging sign, and sometimes a corner turret. Returns the site or None."""
    H = FLOOR_G + (floors - 1) * FLOOR_U
    roof_h = max(300.0, min(520.0, W * 0.26))
    s = find_lot(clear, [spot], D, W, H + roof_h + 360.0, yaw, what)
    if s is None:
        return None
    f = site_frame(b, s)
    plinth(f, s)
    faces = {"front": (D / 2.0, 0.0, 0.0, W), "back": (-D / 2.0, 0.0, 180.0, W),
             "left": (0.0, W / 2.0, 90.0, D), "right": (0.0, -W / 2.0, -90.0, D)}
    rich = {"front"}
    ins = {k: (ROOM + 40.0 if k in rich else 0.0) for k in faces}
    cx0, cx1 = -D / 2.0 + ins["back"], D / 2.0 - ins["front"]
    cy0, cy1 = -W / 2.0 + ins["right"], W / 2.0 - ins["left"]
    f.box("bldg_core", stone, (cx0 + cx1) / 2.0, (cy0 + cy1) / 2.0, 0.0, FLOOR_G, cx1 - cx0, cy1 - cy0)
    f.box("bldg_body", stone, 0.0, 0.0, FLOOR_G, H, D, W)
    f.box("bldg_band", "stone_trim", 0.0, 0.0, FLOOR_G - 8.0, FLOOR_G + 10.0, D + 16.0, W + 16.0)
    g = GROUND_LOOKS[look]
    for k, (fx, fy, fyaw, L) in faces.items():
        ff = f.sub(fx, fy, fyaw)
        if k == "front":
            nb = max(1, int(round((W - 140.0) / BAY_G)))
            bw = (W - 140.0) / nb
            for i in range(nb):
                u0 = -W / 2.0 + 70.0 + bw * i + 18.0
                u1 = u0 + bw - 36.0
                uc = (u0 + u1) / 2.0
                shopfront(ff, rng, u0, u1, 0.0, FLOOR_G - 80.0, interior=g["interior"], frame=g["frame"],
                          recess=32.0, room=ROOM, door_at=uc if i % 2 == 0 else None)
                if g["awning"]:
                    awning(ff, uc, u1 - u0 + 16.0, FLOOR_G - 92.0, g["awning"])
                if i:
                    ff.box("gf_pier", "stone_trim", 6.0, u0 - 9.0, 0.0, FLOOR_G - 80.0, 14.0, 42.0)
            ff.box("fascia", stone, 6.0, 0.0, FLOOR_G - 80.0, FLOOR_G - 6.0, 12.0, W)
            nm = names.pop()
            ff.text("shop_sign", nm, 13.0, 0.0, FLOOR_G - 44.0, 15.0, g["sign"])
            if look == "hotel":
                canopy(ff.sub(0.0, 0.0, 90.0), 0.0, 0.0, FLOOR_G - 96.0, 240.0, 520.0, posts=True, edge="brass")
            hanging_sign(ff, nm, -W / 2.0 + 120.0, FLOOR_G + 120.0, g["sign"])
            wall_lamp(ff, -W / 2.0 + 260.0, FLOOR_G - 10.0,
                      glow=(look in ("wine", "hotel") and rng.random() < 0.4))
            wall_lamp(ff, W / 2.0 - 260.0, FLOOR_G - 10.0)
            nb = max(2, int(round((W - 180.0) / BAY_U)))
            bw = (W - 180.0) / nb
            for i in range(nb):
                u = -W / 2.0 + 90.0 + bw * (i + 0.5)
                for fl in range(1, floors):
                    z = FLOOR_G + (fl - 1) * FLOOR_U + 55.0
                    window(ff, rng, u, z, max(60.0, min(120.0, bw - 90.0)), FLOOR_U - 120.0,
                           arched=(fl == 1 and rng.random() < 0.5), hood=(2 if fl == 1 else 0),
                           flower=(fl == 1 and rng.random() < 0.4))
                    if fl == floors - 1 and rng.random() < 0.35:
                        if rng.random() < 0.5:
                            iron_balcony(ff, u, z - 6.0, min(170.0, bw - 40.0))
                        else:
                            balconette(ff, u, z - 6.0, min(170.0, bw - 40.0), 55.0)
            for fl in range(2, floors):         # string course under each upper floor
                zc = FLOOR_G + (fl - 1) * FLOOR_U
                ff.box("string_course", "stone_trim", 4.0, 0.0, zc - 6.0, zc + 4.0, 8.0, W)
            if rng.random() < 0.6:               # quoins up both front corners
                for s_ in (-1.0, 1.0):
                    zq = FLOOR_G + 22.0
                    n_q = 0
                    while zq < H - 80.0:
                        ff.box("quoin", "stone_trim", 4.0, s_ * (W / 2.0 - (34.0 if n_q % 2 else 24.0)),
                               zq, zq + 36.0, 8.0, 68.0 if n_q % 2 else 48.0)
                        zq += 42.0
                        n_q += 1
            nd = int(W / 26.0)
            for i in range(nd):                 # dentils under the cornice
                ff.box("dentil", "stone_trim", 12.0, -W / 2.0 + 13.0 + (W - 26.0) * i / max(1, nd - 1),
                       H - 34.0, H - 20.0, 20.0, 12.0)
        elif k in exposed:
            nb = max(1, int(round((L - 160.0) / 420.0)))
            bw = (L - 160.0) / nb
            for i in range(nb):
                u = -L / 2.0 + 80.0 + bw * (i + 0.5)
                for fl in range(1, floors):
                    z = FLOOR_G + (fl - 1) * FLOOR_U + 55.0
                    ff.box("win_plain", "window_lit" if rng.random() < 0.22 else "window_dark", 1.2, u, z,
                           z + 200.0, 2.0, 110.0)
                    ff.box("win_sill", "stone_trim", 6.0, u, z - 10.0, z, 12.0, 130.0)
    # cornice: two projecting courses round the whole building, with modillions under the front lip
    f.box("cornice", "stone_trim", 0.0, 0.0, H - 36.0, H - 18.0, D + 24.0, W + 24.0)
    f.box("cornice", "stone_trim", 0.0, 0.0, H - 18.0, H, D + 44.0, W + 44.0)
    nm = max(2, int(W / 55.0))
    for i in range(nm):
        f.box("cornice_mod", "stone_trim", D / 2.0 + 8.0, -W / 2.0 + 18.0 + (W - 36.0) * i / max(1, nm - 1),
              H - 54.0, H - 36.0, 16.0, 14.0)
    gable_roof(f, D, W, H, roof_h, ov=80.0, gable_mk=stone, gables=True)
    nd = 1 if W < 1300.0 else 2
    for i in range(nd):
        dy = 0.0 if nd == 1 else (-W / 4.0 + W / 2.0 * i)
        dormer(f, rng, dy, D / 2.0 + 80.0, 0.0, H, H + roof_h, w=140.0)
    for sy in (-1.0, 1.0):
        chimney(f, sy * W / 3.2, H + roof_h - 70.0, H + roof_h + 230.0)
    if turret_corner:
        turret(f, D / 2.0 - 80.0, W / 2.0 - 80.0, 0.0, H + 40.0)
    if claim:
        claim_site(clear, s, 20.0)
    log(f"  {what}: {floors} storeys, {look} below, ground {s['mn']:.0f}..{s['mx']:.0f}, base {s['base']:.0f}")
    return s

# ================================================================== the blocks
SW_D = 1200.0          # street-wall depth (cm)
INNER = 6000.0         # the block's buildable square: 90 m less EDGE_KEEP each side
HALF = INNER / 2.0
FACE = HALF + RIM + 50.0                       # forecourt paving starts here: past the wall's plinth rim and claim
PAVE_LINE = HALF + OP.EDGE_KEEP - PAVE_KEEP - 2.0   # pave_strip edge: its tiles overrun their cell by 2 cm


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


def side_yaws(fy):
    return {"front": fy, "left": fy + 90.0, "back": fy + 180.0, "right": fy - 90.0}


def split_run(rng, L, wmin=900.0, wmax=1750.0, gap=None):
    """Widths along a run of L cm, varied, with an optional gap (a None) exactly in the middle for a passage."""
    if not gap:
        widths = []
        rem = L
        while rem > 1.0:
            w = rng.uniform(wmin, wmax)
            if rem - w < wmin:
                w = rem
            widths.append(w)
            rem -= w
        return widths
    halves = []
    for _ in range(2):
        widths = []
        rem = (L - gap) / 2.0
        while rem > 1.0:
            w = rng.uniform(wmin, wmax)
            if rem - w < wmin:
                w = rem
            widths.append(w)
            rem -= w
        halves.append(widths)
    halves[1].reverse()                  # not a mirror copy, but the same total on each side of the passage
    return halves[0] + [None] + halves[1]


def names_for(pools, look):
    return {"hotel": pools["hotel"], "wine": pools["wine"], "bistro": pools["bistro"],
            "cafe": pools["cafe"]}.get(look, pools["shop"])


# ------------------------------------------------------------------ the street wall
def build_street_wall(b, clear, rng, block, use, pools, sides=("front", "back", "left", "right")):
    """The Old Town street wall round the block: 3-5 storey houses of their own width, stone and look per side.
    Neighbours share party walls, so they are checked against everything else first and claimed together after."""
    cx, cy = block_inner(block)
    fy = front_yaw(block)
    sites = []
    for side, yaw in side_yaws(fy).items():
        if side not in sides:
            continue
        L = INNER if side in ("front", "back") else INNER - 2.0 * SW_D
        run = split_run(rng, L, gap=(620.0 if side == "front" else None))
        u = -L / 2.0
        for i, w in enumerate(run):
            if w is None:
                u += 620.0
                continue
            uc = u + w / 2.0
            u += w
            first, last = i == 0, i == len(run) - 1
            exposed = {"front", "back"}
            if first:
                exposed.add("right")
            if last:
                exposed.add("left")
            floors = rng.randint(3, 5)
            stone = rng.choice(("stone_light", "render", "stone", "limestone", "render"))
            if use == "wine_bar_row":
                look = "wine" if side == "front" else rng.choice(("wine", "bistro", "cafe"))
            elif use == "bistro_court":
                look = "bistro" if side == "front" else rng.choice(("bistro", "cafe", "wine"))
            elif use == "boutique_hotel":
                look = "hotel" if side == "front" and i == 1 else rng.choice(("shop", "cafe", "wine"))
            else:
                look = rng.choice(("shop", "cafe", "wine", "bistro"))
            spot = rel(cx, cy, yaw, HALF - SW_D / 2.0, uc)
            s = old_town_building(b, clear, rng, spot, yaw, w, SW_D, floors, stone, look,
                                  names_for(pools, look), f"{side} house {i + 1} on {block}",
                                  turret_corner=(side == "front" and (first or last)),
                                  exposed=exposed, claim=False)
            if s is not None:
                sites.append(s)
            else:
                SKIPPED.append(f"street wall {side} {i + 1} on {block}")
    for s in sites:                            # steps from each plinth down to the forecourt, on the street side
        fr = site_frame(b, s)
        steps_down(fr.sub(0.0, 0.0, -90.0), clear, dict(s, w=s["d"], d=s["w"]), 1.0, 300.0,
                   what=f"steps at {block}")
    for s in sites:
        claim_site(clear, s, 40.0)
    return len(sites)


# ------------------------------------------------------------------ the forecourt: the 15 m band
def forecourt(b, clear, rng, block, side, yaw, use, entrance):
    """One side's 15 m band between the street wall and the block line: cobbled paving out to job 112's sidewalk,
    street trees by the sidewalk, topiary in stone planters along the shopfronts, cafe tables in front of the wine
    bars and bistros, planter beds and benches. Job 112's kerb lamps light it, so no second lamp line here."""
    cx, cy = block_inner(block)
    f = Frame(b, cx, cy, 0.0, yaw)
    line = OP.EDGE_KEEP + HALF - LINE_KEEP
    face = FACE
    # the strip runs out to PAVE_LINE on its +y hand too, so it owns the corner square there: each side owns the
    # corner on its +y hand, the four sides cover all four corners exactly once, and the band reaches job 112's
    # sidewalk with no bare 13 x 13 m square at the block corner (fix job 141)
    pave_strip(b, clear, f, face, PAVE_LINE, -FACE, PAVE_LINE, mk="pavers", tile=240.0)
    gap_u = 0.0 if entrance else None
    u = -HALF + 450.0
    k = 0
    while u < HALF - 300.0:                     # street trees, 9 m apart, every other one
        if (gap_u is None or abs(u - gap_u) > 900.0) and k % 2 == 0:
            z = spot_ok(clear, f, line - 400.0, u, 110.0, 110.0, 1150.0, f"street tree {block}")
            if z is not None:
                tree(Frame(b, *f.world(line - 400.0, u), z, yaw), rng, 0.0, 0.0, 0.0, rng.uniform(850.0, 1050.0))
        u += 450.0
        k += 1
    u = -HALF + 300.0
    j = 0
    while u < HALF - 250.0:                     # topiary pairs and cafe tables along the shopfronts
        if gap_u is None or abs(u - gap_u) > 700.0:
            z = spot_ok(clear, f, face + 70.0, u, 60.0, 60.0, 260.0, f"topiary {block}")
            if z is not None:
                topiary(Frame(b, *f.world(face + 70.0, u), z, yaw), 0.0, 0.0, 0.0, kind=j % 3)
            if use in ("wine_bar_row", "bistro_court") and j % 2 == 1:
                zc = spot_ok(clear, f, face + 280.0, u + 130.0, 110.0, 110.0, 280.0, f"cafe table {block}")
                if zc is not None:
                    bistro_set(Frame(b, *f.world(face + 280.0, u + 130.0), zc, yaw), rng, 0.0, 0.0, 0.0,
                               umbrella="umbrella", chairs=rng.choice((2, 3)))
        u += 430.0
        j += 1
    u = -HALF + 200.0
    while u + 600.0 <= HALF - 200.0:            # planter beds by the kerb, between the trees
        uc = u + 300.0
        if gap_u is None or abs(uc) > 1100.0:
            z = spot_ok(clear, f, line - 90.0, uc, 40.0, 300.0, 120.0, f"planter bed {block}")
            if z is not None:
                planter_bed(Frame(b, *f.world(line - 90.0, uc), z, yaw + 90.0), rng, 0.0, 0.0, 0.0, 600.0, 70.0)
        u += 750.0
    u = -HALF + 700.0
    while u < HALF - 500.0:                     # benches facing the street
        if gap_u is None or abs(u - gap_u) > 800.0:
            z = spot_ok(clear, f, line - 630.0, u, 100.0, 30.0, 120.0, f"bench {block}")
            if z is not None:
                bench(Frame(b, *f.world(line - 630.0, u), z, yaw), 0.0, 0.0, 0.0, 180.0)
        u += 1400.0
    if entrance:
        entrance_stop(b, clear, rng, f, face, line, block)


def entrance_stop(b, clear, rng, f, face, line, block):
    """At the front passage: a pair of clipped cone topiaries and a saloon waiting at the kerb line."""
    zc = spot_ok(clear, f, line - 300.0, 0.0, 110.0, 270.0, 160.0, f"waiting car {block}")   # the car runs along y
    if zc is not None:
        car(Frame(b, *f.world(line - 300.0, 0.0), zc, f.yaw), 0.0, 0.0, 0.0, 90.0,
            rng.choice(("paint_nero", "paint_perla", "paint_argento")))
    for sy in (-1.0, 1.0):
        z = spot_ok(clear, f, face + 90.0, sy * 460.0, 55.0, 55.0, 260.0, f"entrance topiary {block}")
        if z is not None:
            topiary(Frame(b, *f.world(face + 90.0, sy * 460.0), z, f.yaw), 0.0, 0.0, 0.0, kind=1, size=1.1)


# ------------------------------------------------------------------ court blocks
COURT_Z = 3.0          # top of the court paving, on its plinth


def build_court(b, clear, rng, block, fy, kind):
    """The court behind the street wall: a paved court on its plinth with corner trees, festoon lights on posts,
    tables round a small fountain and planters; the bistro court adds a vine-covered pergola. Everything stands on
    the court paving (the plinth top is flat), so no ground trace is used inside it."""
    cx, cy = block_inner(block)
    size = 2700.0
    s = find_lot(clear, [(cx, cy)], size, size, 900.0, fy, f"{kind} court on {block}", slope=250.0)
    if s is None:
        return None
    cf = site_frame(b, s)
    plinth(cf, s)
    half = size / 2.0
    cf.box("court_pave", "pavers", 0.0, 0.0, 0.0, COURT_Z, size, size)
    cf.box("court_border", "pavers_band", 0.0, 0.0, COURT_Z, COURT_Z + 1.5, size - 60.0, size - 60.0)
    cf.box("court_field", "pavers", 0.0, 0.0, COURT_Z + 1.5, COURT_Z + 2.0, size - 180.0, size - 180.0)
    cs = cf.sub(0.0, 0.0, 0.0, COURT_Z)          # the court surface: local z 0 is the paving top
    fountain(cf, 0.0, 0.0, COURT_Z, r=220.0)
    cf.light("court_light", 0.0, 0.0, 260.0, 400.0, 900.0, (255, 214, 170))
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            tree(cs, rng, sx * (half - 350.0), sy * (half - 350.0), 0.0, rng.uniform(800.0, 1000.0), grate=False)
    corners = {}
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            tp = festoon_post(b, clear, cs, sx * (half - 120.0), sy * (half - 120.0), z0=0.0)
            if tp is not None:
                corners[(sx, sy)] = tp
    if len(corners) == 4:
        festoon(b, *corners[(-1.0, -1.0)], *corners[(1.0, -1.0)], sag=90.0)
        festoon(b, *corners[(-1.0, 1.0)], *corners[(1.0, 1.0)], sag=90.0)
        festoon(b, *corners[(-1.0, -1.0)], *corners[(-1.0, 1.0)], sag=60.0)
        festoon(b, *corners[(1.0, -1.0)], *corners[(1.0, 1.0)], sag=60.0)
    for k in range(4):
        a = k * 45.0 + 45.0
        x, y = rel(0.0, 0.0, a, 900.0, 0.0)
        bistro_set(cs.sub(x, y, a), rng, 0.0, 0.0, 0.0,
                   umbrella=None if kind == "bistro" else "umbrella", chairs=rng.choice((2, 3)))
    for k in range(8):                          # planters round the court edge
        a = k * 45.0 + 22.5
        x, y = rel(0.0, 0.0, a, half - 220.0, 0.0)
        topiary(cs, x, y, 0.0, kind=k % 3, size=0.8)
    if kind == "bistro":
        pergola(b, cf, 0.0, 0.0, rng)
    claim_site(clear, s)
    log(f"{kind} court on {block}: court {size:.0f} cm square, fountain, festoon lights, tables")
    return s


def pergola(b, cf, lx, ly, rng, z0=COURT_Z):
    """A dark-metal pergola over the bistro court: four posts on the court paving, beams, slats and vines."""
    hw, hd, h = 780.0, 480.0, 330.0
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            cf.cyl("perg_post", "dark_metal", lx + sx * hw, ly + sy * hd, z0 - 5.0, z0 + h, 7.0)
            cf.cyl("perg_collar", "brass", lx + sx * hw, ly + sy * hd, z0 + h - 20.0, z0 + h, 10.0)
    for sy in (-1.0, 1.0):
        cf.box("perg_beam", "dark_metal", lx, ly + sy * hd, z0 + h + 20.0, z0 + h + 40.0, 2.0 * hw + 120.0, 14.0)
    for k in range(8):
        cf.box("perg_slat", "dark_metal", lx - hw + k * (2.0 * hw / 7.0), ly, z0 + h + 38.0, z0 + h + 48.0, 10.0,
               2.0 * hd)
    for k in range(14):
        cf.ell("perg_vine", "box_leaf", lx + rng.uniform(-hw, hw), ly + rng.uniform(-hd, hd), z0 + h + 55.0,
               70.0, 60.0, 28.0)
    bump("pergolas")


def build_hotel(b, clear, rng, block, fy, pools):
    """A small boutique hotel set back in the court: five storeys, a lit lobby behind brass-framed glass, a stone
    and brass entrance canopy, a hanging sign, and a saloon waiting at its door."""
    cx, cy = block_inner(block)
    f = Frame(b, cx, cy, 0.0, fy)
    W, D = 2400.0, 1500.0
    s = old_town_building(b, clear, rng, f.world(0.0, 0.0), fy, W, D, 5, "render", "hotel", pools["hotel"],
                          f"boutique hotel on {block}", exposed=("front", "back", "left", "right"))
    if s is None:
        return None
    hf = site_frame(b, s)
    steps_down(hf.sub(0.0, 0.0, -90.0), clear, dict(s, w=s["d"], d=s["w"]), 1.0, 400.0,
               what=f"hotel steps {block}")
    pave_strip(b, clear, f, -1600.0, 1600.0, -1700.0, 1700.0, mk="pavers", tile=280.0)
    zc = spot_ok(clear, hf, D / 2.0 + 500.0, 0.0, 110.0, 270.0, 160.0, f"hotel car {block}")   # runs along y
    if zc is not None:
        car(Frame(b, *hf.world(D / 2.0 + 500.0, 0.0), zc, fy), 0.0, 0.0, 0.0, 90.0, "paint_nero")
    for sy in (-1.0, 1.0):
        z = spot_ok(clear, hf, D / 2.0 + 260.0, sy * 400.0, 55.0, 55.0, 260.0, f"hotel topiary {block}")
        if z is not None:
            topiary(Frame(b, *hf.world(D / 2.0 + 260.0, sy * 400.0), z, fy), 0.0, 0.0, 0.0, kind=0, size=1.0)
    return s


def build_hangout_plaza(b, clear, rng, block, pools):
    """Job 310 parking fix: a hangout plaza in the court where the garage was (no garage, no deck cars).
    The script's own court kit (plinth, cobble paving, central fountain, corner trees, festoon lights,
    bistro tables, topiaries) plus a stone cafe/bar kiosk with a lit invented name, an awning, bottles,
    two lamp posts and a warm light. Everything stands on the claimed court paving."""
    cx, cy = block_inner(block)
    size = 2600.0
    s = find_lot(clear, [(cx, cy)], size, size, 900.0, front_yaw(block), f"hangout plaza on {block}",
                 slope=250.0)
    if s is None:
        return None
    cf = site_frame(b, s)
    plinth(cf, s)
    half = size / 2.0
    cf.box("court_pave", "pavers", 0.0, 0.0, 0.0, COURT_Z, size, size)
    cf.box("court_border", "pavers_band", 0.0, 0.0, COURT_Z, COURT_Z + 1.5, size - 60.0, size - 60.0)
    cf.box("court_field", "pavers", 0.0, 0.0, COURT_Z + 1.5, COURT_Z + 2.0, size - 180.0, size - 180.0)
    cs = cf.sub(0.0, 0.0, 0.0, COURT_Z)          # the court surface: local z 0 is the paving top
    fountain(cf, 0.0, 0.0, COURT_Z, r=220.0)
    cf.light("court_light", 0.0, 0.0, 260.0, 400.0, 900.0, (255, 214, 170))
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            tree(cs, rng, sx * (half - 350.0), sy * (half - 350.0), 0.0, rng.uniform(800.0, 1000.0), grate=False)
    corners = {}
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            tp = festoon_post(b, clear, cs, sx * (half - 120.0), sy * (half - 120.0), z0=0.0)
            if tp is not None:
                corners[(sx, sy)] = tp
    if len(corners) == 4:
        festoon(b, *corners[(-1.0, -1.0)], *corners[(1.0, -1.0)], sag=90.0)
        festoon(b, *corners[(-1.0, 1.0)], *corners[(1.0, 1.0)], sag=90.0)
        festoon(b, *corners[(-1.0, -1.0)], *corners[(-1.0, 1.0)], sag=60.0)
        festoon(b, *corners[(1.0, -1.0)], *corners[(1.0, 1.0)], sag=60.0)
    for k in range(4):                          # tables on the diagonals, clear of the kiosk on +x
        a = k * 90.0 + 45.0
        x, y = rel(0.0, 0.0, a, 900.0, 0.0)
        bistro_set(cs.sub(x, y, a), rng, 0.0, 0.0, 0.0, umbrella="umbrella", chairs=rng.choice((2, 3)))
    for k in range(8):                          # planters round the court edge
        a = k * 45.0 + 22.5
        x, y = rel(0.0, 0.0, a, half - 220.0, 0.0)
        if abs(x - 850.0) < 420.0 and abs(y) < 480.0:
            continue                            # keep the kiosk footprint clear
        topiary(cs, x, y, 0.0, kind=k % 3, size=0.8)
    for sx, sy in ((0.0, half - 350.0), (0.0, -(half - 350.0))):
        lamp_post(cs, sx, sy, 0.0)
    # the cafe/bar kiosk on the +x edge, facing the fountain (-x): stone counter, glass front with
    # bottles on the back bar, sloped awning, lit invented name, warm light. All inside the claimed site.
    name = pools["cafe"].pop()
    kx, ky = 850.0, 0.0
    cs.box("kiosk_base", "stone_light", kx, ky, 0.0, 105.0, 360.0, 520.0)
    cs.box("kiosk_top", "stone_trim", kx, ky, 105.0, 112.0, 400.0, 560.0)
    cs.box("kiosk_back", "stone_light", kx + 180.0, ky, 0.0, 300.0, 20.0, 520.0)
    for sgn in (-1.0, 1.0):
        cs.box("kiosk_post", "black", kx - 170.0, ky + sgn * 250.0, 0.0, 300.0, 12.0, 12.0)
        cs.box("kiosk_post", "black", kx + 170.0, ky + sgn * 250.0, 0.0, 300.0, 12.0, 12.0)
    cs.box("kiosk_glass", "shop_glass", kx - 176.0, ky, 112.0, 260.0, 2.0, 480.0)
    cs.box("kiosk_shelf", "dark_metal", kx + 150.0, ky, 150.0, 156.0, 24.0, 440.0)
    cs.box("kiosk_shelf", "dark_metal", kx + 150.0, ky, 200.0, 206.0, 24.0, 440.0)
    for i in range(6):
        u = ky - 180.0 + i * 72.0
        cs.box("kiosk_bottle", "bottle", kx + 150.0, u, 156.0, 186.0, 14.0, 10.0)
        cs.box("kiosk_bottle", "bottle", kx + 150.0, u + 36.0, 206.0, 236.0, 14.0, 10.0)
    cs.box("kiosk_roof", "black", kx, ky, 300.0, 318.0, 460.0, 600.0)
    cs.box("kiosk_fascia", "brass", kx - 229.0, ky, 278.0, 318.0, 4.0, 600.0)
    cs.boxc("kiosk_awning", "awning_red", kx - 280.0, ky, 250.0, 220.0, 600.0, 2.0, pitch=20.0)
    cs.text("kiosk_sign", name, kx - 232.0, ky, 292.0, 14.0, (255, 220, 170), yaw=180.0)
    cs.light("kiosk_light", kx - 60.0, ky, 270.0, 350.0, 800.0, (255, 214, 170))
    wall_lamp(cs.sub(kx + 191.0, ky, 0.0, 0.0), 0.0, 190.0, glow=True)
    claim_site(clear, s)
    bump("kiosks")
    log(f"hangout plaza on {block}: court paving, fountain, festoon lights, tables, kiosk '{name}'")
    return s


# ------------------------------------------------------------------ open blocks
def pave_block(b, clear, f, edge, mk="pavers", tile=250.0):
    pave_strip(b, clear, f, -edge, edge, -edge, edge, mk=mk, tile=tile)


def hedge_line(b, clear, f, ax, ay, bx, by, h=95.0):
    """A clipped hedge from (ax, ay) to (bx, by) in frame f, each 5 m piece on its own ground and checked."""
    ln = math.hypot(bx - ax, by - ay)
    if ln < 200.0:
        return
    yaw = math.degrees(math.atan2(by - ay, bx - ax))      # in f's local frame
    n = max(1, int(ln // 500.0))
    step = ln / n
    for i in range(n):
        t = (i + 0.5) / n
        lx, ly = ax + (bx - ax) * t, ay + (by - ay) * t
        wx, wy = f.world(lx, ly)
        z = clear.ground(wx, wy)
        if z is None:
            continue
        x0, x1, y0, y1 = rect_bounds(wx, wy, step - 20.0, 80.0, f.yaw + yaw)
        if not clear.is_clear(x0, x1, y0, y1, z - 10.0, z + h, margin=10.0, what="hedge"):
            continue
        clear.claim(x0, x1, y0, y1, z - 10.0, z + h)
        f.box("hedge", "box_leaf", lx, ly, z - 10.0, z + h, step - 20.0, 80.0, yaw=yaw)



def gate_pier(f, clear, lx, ly, h=190.0):
    z = spot_ok(clear, f, lx, ly, 50.0, 50.0, h + 40.0, "gate pier")
    if z is None:
        return
    f.box("pier", "plinth", lx, ly, z - 10.0, z + h, 90.0, 90.0)
    f.box("pier_cap", "plinth_cap", lx, ly, z + h, z + h + 14.0, 110.0, 110.0)
    f.ell("pier_finial", "stone_trim", lx, ly, z + h + 30.0, 24.0, 24.0, 24.0)


def build_square(b, clear, rng, block, fy, pools):
    """Old Town's cobbled square: an open plaza with a fountain, a bandstand, an allee of trees, benches and
    lanterns, a row of cafe houses along the front side, and clipped hedges and stone piers round the rest."""
    cx, cy = block_inner(block)
    f = Frame(b, cx, cy, 0.0, 0.0)
    edge = HALF + OP.EDGE_KEEP - LINE_KEEP
    # the cafe row along the front side
    wf = Frame(b, cx, cy, 0.0, fy)
    run = split_run(rng, INNER, wmin=1300.0, wmax=1800.0)
    u = -INNER / 2.0
    sites = []
    for i, w in enumerate(run):
        uc = u + w / 2.0
        u += w
        s = old_town_building(b, clear, rng, wf.world(HALF - SW_D / 2.0, uc), fy + 180.0, w, SW_D, 3,
                              rng.choice(("stone_light", "render", "limestone")),
                              rng.choice(("cafe", "wine", "bistro")), names_for(pools, "cafe"),
                              f"square cafe {i + 1} on {block}", exposed=("front", "back"), claim=False)
        if s is not None:
            sites.append(s)
    for s in sites:
        claim_site(clear, s, 40.0)
        fr = site_frame(b, s)
        steps_down(fr.sub(0.0, 0.0, -90.0), clear, dict(s, w=s["d"], d=s["w"]), 1.0, 300.0,
                   what=f"square cafe steps {block}")
    pave_block(b, clear, f, PAVE_LINE, mk="pavers", tile=250.0)
    # fountain and bandstand
    z = spot_ok(clear, f, 0.0, 0.0, 420.0, 420.0, 520.0, "square fountain")
    if z is not None:
        fountain(Frame(b, *f.world(0.0, 0.0), z, 0.0), 0.0, 0.0, 0.0, r=380.0)
        f.light("fountain_light", 0.0, 0.0, 420.0, 500.0, 900.0, (230, 240, 255))
    for bx, by in ((-1350.0, 1200.0), (-1200.0, -1350.0), (1350.0, -1200.0), (1200.0, 1350.0)):
        if bandstand(b, clear, f, bx, by) is not None:
            if (bx, by) != (-1350.0, 1200.0):
                log(f"  bandstand moved to ({bx:.0f}, {by:.0f}): its usual spot was not clear")
            break
    # allee of trees round the square
    for k in range(12):
        a = k * 30.0 + 15.0
        x, y = rel(0.0, 0.0, a, 2350.0, 0.0)
        z = spot_ok(clear, f, x, y, 130.0, 130.0, 1250.0, "square tree")
        if z is not None:
            tree(Frame(b, *f.world(x, y), z, 0.0), rng, 0.0, 0.0, 0.0, rng.uniform(900.0, 1200.0), leaf="leaf2")
    # benches facing the fountain, lanterns between
    for k in range(8):
        a = k * 45.0 + 22.5
        x, y = rel(0.0, 0.0, a, 1550.0, 0.0)
        z = spot_ok(clear, f, x, y, 110.0, 110.0, 120.0, "square bench")
        if z is not None:
            bench(Frame(b, *f.world(x, y), z, a), 0.0, 0.0, 0.0, 0.0)
    for k in range(6):
        a = k * 60.0 + 30.0
        x, y = rel(0.0, 0.0, a, 1950.0, 0.0)
        z = spot_ok(clear, f, x, y, 35.0, 35.0, 470.0, "square lantern")
        if z is not None:
            lamp_post(Frame(b, *f.world(x, y), z, 0.0), 0.0, 0.0, 0.0)
    # hedges and gate piers on the three sides away from the cafe row (each side's hedge on its outer edge).
    # The pass ties the sides to the block's front: fixed world yaws put a hedge on the cafe row whenever the
    # front was not +y, and left another side bare.
    for side, d in side_yaws(fy).items():
        if side == "front":
            continue
        sf = f.sub(0.0, 0.0, d - 90.0)      # sf's local +y points out along this side
        hedge_line(b, clear, sf, -edge + 200.0, edge, -500.0, edge)
        hedge_line(b, clear, sf, 500.0, edge, edge - 200.0, edge)
        gate_pier(sf, clear, 0.0, edge)
    log(f"square on {block}: fountain, bandstand, allee, {len(sites)} cafe houses")
    return True


def build_clock_plaza(b, clear, rng, block, fy, pools):
    """The clock tower plaza at the district centre: the tower in a cobbled plaza ringed with trees, benches and
    lanterns, a street wall behind, and the plaza's name on the tower."""
    cx, cy = block_inner(block)
    f = Frame(b, cx, cy, 0.0, 0.0)
    built = build_street_wall(b, clear, rng, block, "clock_tower", pools, sides=("back", "left", "right"))
    pave_block(b, clear, f, PAVE_LINE, mk="pavers", tile=250.0)
    # the tower's door and name face the plaza's open front side. It used to face -x whatever the block, so on
    # most blocks the door looked into the street wall (fix, logged: rotation only, the tower stays centred).
    tf = Frame(b, cx, cy, 0.0, fy + 180.0)
    log(f"  clock tower turned to yaw {tf.yaw:.0f}: its door faces the open front side (yaw {fy:.0f})")
    z = clock_tower(b, clear, tf, 0.0, 0.0, pools["square"].pop())
    if z is None:
        return built > 0
    for k in range(4):
        sx, sy = ((1, 1), (1, -1), (-1, -1), (-1, 1))[k]
        x, y = sx * 1400.0, sy * 1400.0
        zt = spot_ok(clear, f, x, y, 130.0, 130.0, 1250.0, "clock plaza tree")
        if zt is not None:
            tree(Frame(b, *f.world(x, y), zt, 0.0), rng, 0.0, 0.0, 0.0, rng.uniform(900.0, 1150.0))
    for k in range(4):
        a = k * 90.0 + 45.0
        x, y = rel(0.0, 0.0, a, 1050.0, 0.0)
        zb = spot_ok(clear, f, x, y, 110.0, 110.0, 120.0, "clock plaza bench")
        if zb is not None:
            bench(Frame(b, *f.world(x, y), zb, a + 180.0), 0.0, 0.0, 0.0, 0.0)
    for k in range(4):
        a = k * 90.0 + 45.0
        x, y = rel(0.0, 0.0, a, 1500.0, 0.0)
        zl = spot_ok(clear, f, x, y, 35.0, 35.0, 470.0, "clock plaza lantern")
        if zl is not None:
            lamp_post(Frame(b, *f.world(x, y), zl, 0.0), 0.0, 0.0, 0.0)
    log(f"clock plaza on {block}: clock tower, {built} street-wall houses")
    return True


def build_park(b, clear, rng, block):
    """A pocket park: a central square plaza with a fountain, cross walks to the four streets, four lawns edged
    with clipped hedges, specimen trees, benches, lanterns and stone gate piers."""
    cx, cy = block_inner(block)
    f = Frame(b, cx, cy, 0.0, 0.0)
    edge = HALF + OP.EDGE_KEEP - LINE_KEEP
    WALK = 560.0
    P0 = 2500.0
    s = find_lot(clear, [(cx, cy)], P0, P0, 800.0, 0.0, f"park plaza on {block}", slope=300.0)
    if s is None:
        return False
    pf = site_frame(b, s)
    plinth(pf, s)
    R = P0 / 2.0
    pf.box("plaza_pave", "pavers_light", 0.0, 0.0, 0.0, 2.0, P0, P0)
    pf.box("plaza_inlay", "pavers_inlay", 0.0, 0.0, 2.0, 4.5, P0 - 300.0, 120.0)
    pf.box("plaza_inlay", "pavers_inlay", 0.0, 0.0, 2.0, 4.5, 120.0, P0 - 300.0)
    fountain(pf, 0.0, 0.0, 4.0, r=300.0)
    pf.light("park_light", 0.0, 0.0, 400.0, 450.0, 900.0, (255, 220, 180))
    for k in range(8):
        a = k * 45.0 + 22.5
        x, y = rel(0.0, 0.0, a, R - 260.0, 0.0)
        bench(pf, x, y, 2.0, a)                  # on the plaza slab, so no ground trace
        x, y = rel(0.0, 0.0, a + 22.5, R - 260.0, 0.0)
        lamp_post(pf, x, y, 2.0)
    claim_site(clear, s)
    for k in range(4):
        steps_down(Frame(b, s["cx"], s["cy"], s["base"], k * 90.0), clear, s, -1.0, 500.0,
                   what=f"park steps {block}")
    for a in (0.0, 90.0, 180.0, 270.0):
        wf = Frame(b, cx, cy, 0.0, a)
        pave_strip(b, clear, wf, R + RIM + 20.0, PAVE_LINE, -WALK / 2.0, WALK / 2.0, mk="pavers_light")
        for d in range(int(R + 700.0), int(edge - 600.0), 800):
            for sgn in (-1.0, 1.0):
                z = spot_ok(clear, wf, float(d), sgn * 480.0, 90.0, 90.0, 1100.0, f"park allee tree {block}")
                if z is not None:
                    tree(Frame(b, *wf.world(float(d), sgn * 480.0), z, a), rng, 0.0, 0.0, 0.0, 950.0)
        gate_pier(wf, clear, edge - 160.0, -WALK / 2.0 - 160.0)
        gate_pier(wf, clear, edge - 160.0, WALK / 2.0 + 160.0)
    for qx in (-1.0, 1.0):                       # four lawns in the quadrants, hedged along the walks
        for qy in (-1.0, 1.0):
            x0, x1 = sorted((qx * (WALK / 2.0 + 60.0), qx * (edge - 60.0)))
            y0, y1 = sorted((qy * (WALK / 2.0 + 60.0), qy * (edge - 60.0)))
            pave_strip(b, clear, f, x0, x1, y0, y1, mk="lawn", tile=300.0)
            for i in range(3):
                lx = qx * rng.uniform(WALK / 2.0 + 500.0, edge - 500.0)
                ly = qy * rng.uniform(WALK / 2.0 + 500.0, edge - 500.0)
                z = spot_ok(clear, f, lx, ly, 150.0, 150.0, 1300.0, f"park tree {block}")
                if z is not None:
                    tree(Frame(b, cx + lx, cy + ly, z, 0.0), rng, 0.0, 0.0, 0.0,
                         rng.uniform(1000.0, 1350.0), leaf=rng.choice(("leaf", "leaf2")), grate=False)
            hedge_line(b, clear, f, qx * (WALK / 2.0 + 60.0), qy * (WALK / 2.0 + 45.0), qx * (edge - 200.0),
                       qy * (WALK / 2.0 + 45.0))
            hedge_line(b, clear, f, qx * (WALK / 2.0 + 45.0), qy * (WALK / 2.0 + 60.0), qx * (WALK / 2.0 + 45.0),
                       qy * (edge - 300.0))
    log(f"park on {block}: fountain plaza, allee, lawns, hedges, benches and lanterns")
    return True


# ------------------------------------------------------------------ uses per block
def assign_uses(blocks, centre):
    """Whole blocks per use from THEMES (each use with a share above zero gets one at least; the rest by largest
    remainder), placed by a fixed seed so a re-run gives the same district. The clock tower is then forced onto the
    block nearest the district centre: SWARM.md puts its plaza at the district centre."""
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
    out = dict(zip(sorted(blocks, key=OP.seed), uses))
    clock = min(blocks, key=lambda bl: math.hypot(block_inner(bl)[0] - centre[0],
                                                 block_inner(bl)[1] - centre[1]))
    if out.get(clock) != "clock_tower":
        other = next(bl for bl in out if out[bl] == "clock_tower")
        out[clock], out[other] = "clock_tower", out[clock]
    return out, counts


def build_block(b, clear, rng, block, use, pools, centre):
    """One block by its use. Returns True when something was built."""
    if use == "square":
        return build_square(b, clear, rng, block, front_yaw(block), pools)
    if use == "clock_tower":
        return build_clock_plaza(b, clear, rng, block, front_yaw(block), pools)
    if use == "park":
        return build_park(b, clear, rng, block)
    built = build_street_wall(b, clear, rng, block, use, pools)
    core = None
    fy = front_yaw(block)
    if use == "wine_bar_row":
        core = build_court(b, clear, rng, block, fy, "wine")
    elif use == "bistro_court":
        core = build_court(b, clear, rng, block, fy, "bistro")
    elif use == "boutique_hotel":
        core = build_hotel(b, clear, rng, block, fy, pools)
    elif use == "parking":
        core = build_hangout_plaza(b, clear, rng, block, pools)
    for side, yaw in side_yaws(fy).items():
        forecourt(b, clear, rng, block, side, yaw, use, entrance=(side == "front"))
    ok = built > 0 or core is not None
    return ok


class NamePool(list):
    """A kind's shuffled names that never run dry: once the hand-written list is used up, pop() makes a new name from
    NAME_STEMS and the kind's NAME_PATTERNS (seeded, so a re-run names the same). `used` is shared by every pool, so no
    name repeats anywhere in the district. Always truthy, so `names.pop()` always gets a name."""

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
            if k >= 500:                     # (only once the stems are nearly all used) a numbered house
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
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run with the old build intact
    load_kit_meshes()           # the pass's real meshes, checked the same way (fallbacks logged, never a stop)
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    blocks = DP.theme_blocks(THEME)
    centre = DP.DISTRICTS[THEME]["centre"]
    uses, counts = assign_uses(blocks, centre)
    log("theme counts: " + ", ".join(f"{k} {v}" for k, v in counts.items()))
    log("uses: " + ", ".join(f"{bl}={uses[bl]}" for bl in sorted(blocks, key=OP.seed)))
    pools = name_pools()
    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    for block in sorted(blocks, key=OP.seed):
        use = uses[block]
        rng = random.Random(OP.seed(block))
        local = Batch()
        try:
            ok = build_block(local, clear, rng, block, use, pools, centre)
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


