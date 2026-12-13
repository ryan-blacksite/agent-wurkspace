"""park_out_west: the parking block becomes a hangout plaza, no garage (job 309 of the office swarm).

SWARM.md job table, row 309, word for word:
"Parking fix on out_west.py (base: main): replace the standalone garage with a hangout plaza; see Parking"

SWARM.md, "Parking, beaches and channel mansions (300-324)", word for word:
"- **309 `park_out_west`** (`out_west.py`): **Replace it:** the `parking` block gets a hangout plaza (the script's park
  builder plus seating clusters, a cafe or bar kiosk, shade and lights, utopia rule), no garage."
"- **Parking (300-317).** Ryan's parking rule is at the top of this file. The parking fix jobs 301-316 each change one
  script's standalone garage, same prefix and folder, base: main, nothing else changed"

Ryan's parking rule (SWARM.md top, Dec 13), word for word:
"One thing I am noticing is random parking structures way away from anything that would need it. No parking downtown
though. Parking has to be wise, not random... Oh, don't worry, up on the hill 3 miles away is a parking structure."
"A district script's `parking` use becomes a hangout plaza unless the district is a hub. Jobs 300-317."

This file is `out_west.py` (job 37) from main with only its parking block changed: the one `parking` block no longer
gets the 4-6 deck garage. It gets the script's park builder (pond and fountain, lawns, paved walks, trees, lamps,
sculptures, benches and the playground, in the same layout) with reserved lawn pads for a hangout layer on top of it:
a cafe/bar kiosk facing the pond (stone terrace, black-marble counter with a marble top, brass foot rail, back bar
with lit shelves of bottles, five stools, a lit canopy with pendants and its invented name on a sign board), a pergola
lounge (sofa and armchairs round a coffee table under a slatted pergola with string lights), a fire lounge (sofas and
stone stools round a stone fire bowl), four bistro clusters with umbrella tables at the inner lawn corners, and lamp
posts by the pads. Each pad is spot-checked and claimed before it is built; the park's quadrant trees stand at fixed
spots clear of the pads on this block, so the pads are not left to chance. Everything else in the district (galleries,
showrooms, market hall, classrooms, theatres, cafe rows, the park block, courts, rings and street fronts) is unchanged
from out_west.py, and the now-unused garage and car builders are gone. On merge, move this file over `out_west.py`
(the fix-job precedent, SWARM.md jobs 119-131) so the district has one builder; until then running it after
`out_west.py` gives the same result, as both destroy only owesx_ actors first.

SWARM.md job table, row 37 (the script this is based on), word for word:
"The Arts District: galleries, showrooms, market hall, classrooms (west district)"

SWARM.md, "Themes for 35, 37, 38 and 39, the Neon District, and the Marina (45-47, 29)", word for word:
"- **37 The Arts District:** galleries with big white rooms behind tall glass, furniture and design showrooms (Ryan: walk
  round a couch instead of looking at website pictures; the ground floor is one big lit showroom with sofas, tables and
  lamps set out), a market hall with rows of small stalls for trinkets and small sellers, classrooms, two small theaters,
  and coffee shops. Mostly 3-8 storeys, lots of trees and public art."

SWARM.md, "The city direction", word for word:
"- **The Arts District**: galleries, showrooms, market hall, classrooms, daytime energy. The west district (37)."
and the rules for every job there: "whites, greys, glass, brushed and dark metal, **no browns**, real proportions,
invented names and no real brands ... Lit and warm at night is part of every job here: lit windows, lit signs, uplights
on trees and facades, light on the water."

SWARM.md, "35-39. District jobs", word for word (the parts that bind this job):
"build on `district_plan.theme_blocks("<theme>")` with the uses in `district_plan.THEMES["<theme>"]` ... The building
rules in this section still hold: plinths, `EDGE_KEEP`, `outskirts_plan.seed(block)`, skip steep lots. Parks and garages
are the same as before."
"- **Park:** at least one per district: lawns, paths, trees, a playground, benches, a pond or fountain.
- **Parking:** at least one 4-6 deck garage per district (same look as job 24, own prefix)."

What it builds (label prefix owesx_, folder City/Outskirts/West; engine shapes and existing materials only, no new
assets). The blocks are district_plan.theme_blocks("arts"); uses come from district_plan.THEMES["arts"] (whole blocks
by share, every use with a share at least one block, placed with outskirts_plan.seed). Every block faces the district's
middle. A building block has its main building along the front, a tree court behind it and two 3-7 storey studio
lofts along the back (lit studios and shops on their ground floors, punched windows with frames and mullions, ribbon
windows or curtain walls above, roof gardens), all on stone plinths.
  gallery: a 2-4 storey white gallery whose whole ground floor front is tall glass on slim mullions, and behind it one
      big white room: polished concrete floor, track lights, framed paintings and photographs on the walls and on free
      standing white walls, sculptures on plinths, a bench; a white upper volume with a long ribbon window and the
      gallery's name; skylights and plant on the roof; a sculpture on the forecourt.
  showroom: a 4-6 storey furniture and design house: the ground floor is one big lit showroom behind glass with
      rugs, sofas (cushions, arms, backs) in linen colours, armchairs, coffee and side tables, floor and table lamps,
      a dining table with chairs under pendant lamps, and white shelving; design studios behind a curtain wall above;
      the name over the glass; a roof terrace with planters.
  market_hall: a glazed steel hall with a pitched glass roof on steel trusses, glass gable ends with the name, and
      inside four double rows of small stalls (counters, shelves, striped canopies, goods in fruit and flower
      colours, lit shelves) under rows of hanging lamps.
  classrooms: a 3-4 storey school bar with white spandrel bands, ribbon windows of lit classrooms and white sun fins,
      a lit entrance under a canopy with the school's name, and a lawn court with trees, benches and a sculpture.
  small_theater: a white or dark stone theatre with a fly tower, a double-height lit glass lobby, a marquee canopy
      with chase bulbs and the show on it, lit poster cases and the theatre's name.
  cafe_row: four narrow 2-4 storey buildings in white, cream and grey, each with a lit cafe front, a striped awning,
      framed windows and a cornice, and bistro tables with umbrellas out front.
  park: a pond with a fountain in the middle, lawns, paved walks lined with trees, benches, sculptures, a playground,
      trees round the edge.
  parking (job 309): no garage. The park builder's pond, lawns, walks, trees, lamps, sculptures and playground,
      with a cafe/bar kiosk, a pergola lounge, a fire lounge and umbrella bistro clusters on stone pads in the lawns.
Every block's ring is paved out to job 34's sidewalk, with street trees (grates, uplights) along the block lines (job
34's kerb lamps light them), benches, and public art. Whites, greys, glass, brushed and black metal; colour only in
art, fabric, awnings and goods.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with owesx_, and nothing else. It never
  moves, hides or deletes anything it did not make. Its "Removes" is nothing.
- Every footprint is checked with city_clear.Clearance before anything is placed (footprint, plinth rim and full
  height) and claimed after: buildings, lofts, halls, ponds, trees, sculptures, benches, tables, the playground,
  and the plaza kiosk, pergola, fire lounge and bistro pads. Paving checks each tile. A spot that has no ground, is
  steeper than OP.SLOPE_BUILD or is in the way is skipped and logged. Ground comes from Clearance.ground (its own
  traces, from above everything).
- Every building sits on a stone plinth from under the lowest ground of its footprint and rim to a base above the
  highest, so nothing floats or sinks; every small part stands on the ground traced under it.
- Buildings stay EDGE_KEEP inside the block line. Forecourt pieces stay LINE_KEEP inside it, so the street, job 34's
  sidewalks (their base course ends on the block line) and its lamps stay clear. The ring paving and the park walks
  run on to PAVE_KEEP (3 cm) inside the line, so they meet job 34's sidewalk with no bare strip between.
- A block whose builder fails is logged with its traceback and its partial pieces are dropped.
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part, mesh and material).

Run in the live editor (PC session only, after job 34 out_roads):
    py "Scripts/park_out_west.py"
Log: park_out_west.txt next to this script.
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

P = "owesx_"
FOLDER = "City/Outskirts/West"
THEME = "arts"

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
    "marble": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "black_marble": ["/Game/Materials/Exterior/M_Ext_BlackMarble", SF + "MI_SF_BlackStone"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete", "/Game/City/Rooftops/M_Roof_Concrete"],
    "window_lit": [SF + "MI_SF_Panel_upper", "/Game/City/Shops/M_SHOP_WarmGlass"],
    "window_dim": [SF + "MI_SF_DimCurtain", SF + "MI_SF_DimBlinds"],
    "window_dark": ["/Game/City/Rooftops/M_Roof_Glass", SF + "MI_SF_GlassUpper"],
    "glass_body": ["/Game/City/Rooftops/M_Roof_Glass", SF + "MI_SF_GlassUpper"],
    "shop_glass": [SF + "MI_SF_Glass"],
    "glass": [SF + "MI_SF_Glass"],
    "rail_glass": [SF + "MI_SF_Glass"],
    "int_boutique": [SF + "MI_SF_Panel_boutique", SF + "MI_SF_Panel_upper"],
    "int_jewel": [SF + "MI_SF_Panel_jewel", SF + "MI_SF_Panel_boutique"],
    "int_cafe": [SF + "MI_SF_Panel_cafe", SF + "MI_SF_Panel_restaurant"],
    "int_lounge": [SF + "MI_SF_Panel_restaurant", SF + "MI_SF_DimCurtain"],
    "interior_warm": [SF + "MI_SF_Panel_restaurant", SF + "MI_SF_Panel_upper"],
    "interior_floor": ["/Game/City/RealBuildings/M_RB_PathGranite", SF + "MI_SF_Paving"],
    "soffit_glow": ["/Game/Materials/Exterior/M_Ext_WarmDownlight", "/Game/City/RealBuildings/M_RB_DownlightDim"],
    "crown_glow": ["/Game/City/Signage/M_SGN_GlowWhite", "/Game/City/RealBuildings/M_RB_DownlightDim"],
    "lantern": ["/Game/City/RealBuildings/M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "aviation": ["/Game/City/Rooftops/M_Roof_RedLight"],
    "mullion": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "mullion_light": ["/Game/City/RealBuildings/M_RB_LightMetal", LX + "M_Lifex_BrushedSteel"],
    "spandrel": [SF + "MI_SF_BlackStone", "/Game/City/Rooftops/M_Roof_Glass"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "copper": ["/Game/Bay/M_Bay_CopperRoof"],
    "roof": ["/Game/Materials/Tower/M_Roof_Membrane", "/Game/City/Rooftops/M_Roof_Grey"],
    "roof_metal": ["/Game/City/Rooftops/M_Roof_Metal", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "grille": ["/Game/Materials/Tower/M_Roof_Grille", "/Game/City/Rooftops/M_Roof_Metal"],
    "awning_stripe": [LX + "M_Lifex_AwningTeal", SF + "MI_SF_AwningCream"],
    "awning_stripe2": [LX + "M_Lifex_AwningRed", SF + "MI_SF_AwningCream"],
    "awning_cream": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "umbrella": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "carpet": ["/Game/City/RealBuildings/M_RBT_Awning2", LX + "M_Lifex_AwningRed"],
    "pavers": [LX + "M_Lifex_PaverField", "/Game/City/RealBuildings/M_RB_Pavers"],
    "pavers_light": ["/Game/Bay/ParkDetail/MI_ParkX_Pave", LX + "M_Lifex_PaverField"],
    "play_pad": [LX + "M_Lifex_PaverBorder", "/Game/City/Plazas/M_PLZ_Concrete"],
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
    "sign_cool": ["/Game/City/Signage/M_SGN_GlowCool", "/Game/City/Signage/M_SGN_GlowWhite"],
    "bulb": [LX + "M_Lifex_BulbWarm", "/Game/City/Signage/M_SGN_GlowWarm"],
    "uplight": [LX + "M_Lifex_UplightLens", "/Game/City/Signage/M_SGN_GlowWarm"],
    "gallery_wall": ["/Game/City/Furniture/M_Furn_White", "/Game/City/Plazas/M_PLZ_White"],
    "gallery_floor": ["/Game/City/Plazas/M_PLZ_Concrete", SF + "MI_SF_PaleStone"],
    "art_frame": ["/Game/Art/Gallery/Materials/MI_Art_FrameBlack", LX + "M_Lifex_Black"],
    "art_mat": ["/Game/Art/Gallery/Materials/MI_Art_Mat", "/Game/City/Plazas/M_PLZ_White"],
    "art_a": ["/Game/Art/Gallery/Materials/MI_Art_canvas_field", SF + "MI_SF_ArtA"],
    "art_b": ["/Game/Art/Gallery/Materials/MI_Art_canvas_forms", SF + "MI_SF_ArtB"],
    "art_c": ["/Game/Art/Gallery/Materials/MI_Art_canvas_gesture", SF + "MI_SF_ArtC"],
    "art_d": ["/Game/Art/Gallery/Materials/MI_Art_line_arcs", SF + "MI_SF_ArtA"],
    "art_e": ["/Game/Art/Gallery/Materials/MI_Art_line_contour", SF + "MI_SF_ArtB"],
    "art_f": ["/Game/Art/Gallery/Materials/MI_Art_photo_ridges", SF + "MI_SF_ArtC"],
    "art_g": ["/Game/Art/Gallery/Materials/MI_Art_photo_sea_dawn", SF + "MI_SF_ArtA"],
    "art_h": ["/Game/Art/Gallery/Materials/MI_Art_photo_sea_dusk", SF + "MI_SF_ArtB"],
    "linen_chalk": ["/Game/Art/Gallery/Materials/MI_Linen_chalk", "/Game/City/Furniture/M_Furn_White"],
    "linen_navy": ["/Game/Art/Gallery/Materials/MI_Linen_navy", LX + "M_Lifex_UmbNavy"],
    "linen_sage": ["/Game/Art/Gallery/Materials/MI_Linen_sage", LX + "M_Lifex_UmbSage"],
    "linen_teal": ["/Game/Art/Gallery/Materials/MI_Linen_teal", LX + "M_Lifex_AwningTeal"],
    "linen_blush": ["/Game/Art/Gallery/Materials/MI_Linen_blush", "/Game/Art/Gallery/Materials/MI_Linen_chalk"],
    "furn_white": ["/Game/City/Furniture/M_Furn_White", "/Game/City/Plazas/M_PLZ_White"],
    "art_red": [LX + "M_Lifex_AwningRed", "/Game/City/Traffic/M_Traf_Paint_red"],
    "art_teal": [LX + "M_Lifex_AwningTeal", "/Game/Art/Gallery/Materials/MI_Linen_teal"],
    "awning_navy": [LX + "M_Lifex_UmbNavy", LX + "M_Lifex_AwningTeal"],
    "awning_sage": [LX + "M_Lifex_UmbSage", LX + "M_Lifex_AwningTeal"],
    "goods_red": [LX + "M_Lifex_FruitRed", LX + "M_Lifex_FlowerRed"],
    "goods_green": [LX + "M_Lifex_FruitGreen", LX + "M_Lifex_LeafA"],
    "goods_yellow": [LX + "M_Lifex_FruitYellow", LX + "M_Lifex_FlowerGold"],
    "goods_white": [LX + "M_Lifex_FlowerWhite", "/Game/City/Furniture/M_Furn_White"],
    "shelf_glow": [LX + "M_Lifex_ShelfGlow", LX + "M_Lifex_CounterGlow"],
    "bottle": [SF + "MI_SF_Bottle", SF + "MI_SF_BlackStone"],
    "uplight_lens": [LX + "M_Lifex_UplightLens"],
    "int_library": [SF + "MI_SF_Panel_library", SF + "MI_SF_Panel_upper"],
    "int_lobby": [SF + "MI_SF_Panel_upper_dining", SF + "MI_SF_Panel_upper"],
    "deck": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
}

# Invented names only (never a real business).
NAMES = {
    "gallery": ["Halvorsen White", "Gallery Ostrum", "The Lumen Rooms", "Kessa Contemporary", "Galerie Noor & Vale",
                "The Pale Hall"],
    "showroom": ["Ardent Living", "Maison Corvel", "Fold & Form", "Studio Brannock", "The Linen House",
                 "Okkari Design"],
    "market": ["Westgate Market Hall", "The Arcade Market", "Lantern Market"],
    "school": ["Westside School of Design", "The Atelier Academy", "Carrow School of Art"],
    "theater": ["The Wren Theatre", "The Little Lyric", "Studio Theatre Vale", "The Lamplight Stage"],
    "show": ["NOW PLAYING  SALT AND GLASS", "TONIGHT  THE PAPER ORCHARD", "NOW PLAYING  A ROOM OF KITES",
             "TONIGHT  MIDSUMMER AT THE QUAY"],
    "cafe": ["Pour & Proof", "Cafe Lune", "The Daily Grind House", "Ostra Coffee", "Blue Hour Cafe", "Little Kettle",
             "Cafe Marlo", "Roast Room", "Kettle & Crane", "Sola Espresso"],
    "plaza": ["West Plaza Cafe", "The Kiosk at Vale", "Lumen Plaza Bar", "Cafe Kestrel Yard", "The Pond Stall",
              "Kiosk & Crane"],
    "studio": ["Print Studio", "Ceramics", "Framing", "Design Books", "Paper Goods", "Lighting", "Textiles",
               "Prints & Posters"],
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
LINE_KEEP = 60.0       # forecourt pieces stay this far inside the block line (job 34's base course ends on the line)
PAVE_KEEP = 3.0        # the ring paving's outer edge stays this far inside the block line, meeting job 34's sidewalk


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
            b.box(f"pave_{mk}", mk, wx, wy, pts["c"] - 11.0, tx + 4.0, ty + 4.0, 24.0, f.yaw, pitch, roll)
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


def playground(b, clear, f, lx, ly, block):
    """A small fenced playground on a soft pad: a swing frame with two seats, a slide tower, a climbing dome."""
    z = spot_ok(clear, f, lx, ly, 520.0, 420.0, 400.0, f"playground {block}")
    if z is None:
        return
    pf = Frame(b, *f.world(lx, ly), z, f.yaw)
    pf.box("play_pad", "play_pad", 0.0, 0.0, -12.0, 4.0, 1040.0, 840.0)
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



# ================================================================== the Arts District
INNER = 6000.0         # a block's buildable square: 90 m less EDGE_KEEP each side
HALF = INNER / 2.0
FACE = HALF + RIM + 50.0
LINE = HALF + OP.EDGE_KEEP - LINE_KEEP      # local x of the block line, less LINE_KEEP
PAVE_LINE = HALF + OP.EDGE_KEEP - PAVE_KEEP - 2.0   # pave_strip edge for the ring: its tiles overrun their cell by 2 cm
MAIN_X = (50.0, HALF - RIM)                 # the main building's front zone (local x), its plinth inside HALF
LOFT_X = (-HALF + RIM, -1150.0)             # the two back lofts (local x)
SOFA = ("linen_chalk", "linen_navy", "linen_sage", "linen_teal", "linen_blush")
ART = ("art_a", "art_b", "art_c", "art_d", "art_e", "art_f", "art_g", "art_h")
GOODS = ("goods_red", "goods_green", "goods_yellow", "goods_white", "linen_teal", "linen_blush", "art_teal")
STRIPES = ("awning_stripe", "awning_stripe2", "awning_navy", "awning_sage", "awning_cream")
PAINTS = ("paint_nero", "paint_perla", "paint_argento", "paint_notte")


def block_centre(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def front_yaw(block):
    """Every block faces the district's middle along the longer of the two axes (the middle block faces east)."""
    cx, cy = block_centre(block)
    mx, my = DP.DISTRICTS[THEME]["centre"]
    dx, dy = mx - cx, my - cy
    if abs(dx) < 1000.0 and abs(dy) < 1000.0:
        return 0.0
    if abs(dx) >= abs(dy):
        return 0.0 if dx > 0 else 180.0
    return 90.0 if dy > 0 else -90.0


DOOR_W = 240.0          # a walk-in glass door bay, 2.4 m clear


def main_site(b, clear, f, block, w, d, h, what, x_front=None, door_w=None):
    """Find, plinth and claim the main building's lot: w deep (local x, its front at x_front), d wide. With door_w,
    the front has a walk-in door at its middle: steps go down from the plinth edge in front of it (when the base
    stands 25 cm or more over the ground there), laid before the claim so the building's own claim can't block them."""
    xf = MAIN_X[1] if x_front is None else x_front
    lx = xf - w / 2.0
    s = find_lot(clear, [f.world(lx, 0.0)], w, d, h, f.yaw, f"{what} on {block}")
    if s is None:
        return None, None
    mf = site_frame(b, s)
    plinth(mf, s)
    if door_w:
        # steps_down works on a frame's y faces: turn the site a quarter so its front (+x) is that frame's -y
        fr = Frame(b, s["cx"], s["cy"], s["base"], s["yaw"] + 90.0)
        steps_down(fr, clear, dict(s, w=s["d"], d=s["w"]), -1.0, door_w + 80.0, 0.0, f"{what} door steps {block}")
    claim_site(clear, s, 20.0)
    return s, mf


def glazed_front(gf, L, z0, z1, step, mull, riser=12.0, door_w=DOOR_W, door_h=280.0, head=True, label="gf"):
    """A shop-glass front on a face frame (x out) across L, with a walk-in door bay in the middle: the riser, the
    glass and the mullions stop either side of the opening, so it is clear from the floor to the door head; slim
    jambs, a head, glass over the door, and two sliding leaves parked open behind the fixed glass."""
    h, dw = L / 2.0, door_w / 2.0
    for u0, u1 in ((-h, -dw - 8.0), (dw + 8.0, h)):
        if riser > 0.0:
            gf.box(f"{label}_riser", "black", 0.0, (u0 + u1) / 2.0, z0, z0 + riser, 8.0, u1 - u0)
        gf.box(f"{label}_glass", "glass", 0.0, (u0 + u1) / 2.0, z0 + riser, z1, 2.0, u1 - u0)
    gf.box(f"{label}_glass", "glass", 0.0, 0.0, z0 + door_h + 8.0, z1, 2.0, door_w + 16.0)
    if head:
        gf.box(f"{label}_door_head", mull, 4.0, 0.0, z0 + door_h, z0 + door_h + 8.0, 8.0, door_w + 16.0)
    for sy in (-1.0, 1.0):
        gf.box(f"{label}_door_jamb", mull, 4.0, sy * (dw + 4.0), z0, z1, 8.0, 8.0)
        gf.box(f"{label}_door_leaf", "glass", -8.0, sy * (dw + dw - 4.0), z0 + 1.0, z0 + door_h - 2.0, 2.0, dw)
        gf.box(f"{label}_door_pull", "steel", -11.0, sy * (dw + 20.0), z0 + 95.0, z0 + 105.0, 3.0, 30.0)
    n = max(1, int(round(L / step)))
    for i in range(n + 1):
        u = -h + L * i / n
        if abs(u) > dw + 20.0:
            gf.box(f"{label}_mullion", mull, 4.0, u, z0 + riser, z1, 8.0, 7.0)
    bump("walk-in doors")


def face_frames(mf, w, d):
    """The four face frames of a w x d body (x out of each face): front (+x), left (+y), back (-x), right (-y)."""
    return {"front": (mf.sub(w / 2.0, 0.0, 0.0), d), "left": (mf.sub(0.0, d / 2.0, 90.0), w),
            "back": (mf.sub(-w / 2.0, 0.0, 180.0), d), "right": (mf.sub(0.0, -d / 2.0, -90.0), w)}


# ------------------------------------------------------------------ facades
def punched(ff, rng, L, z0, z1, floor_h, bay, win_w, win_h, trim="stone_trim", lit_share=0.35, sill_h=90.0,
            lit="window_lit", glass="window_dark", u_skip=None):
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
            if u_skip is not None and u_skip[0] < u < u_skip[1]:
                continue
            ff.box("win_reveal", "black", 1.0, u, zb, zt, 2.0, win_w)
            ff.box("win_pane", lit if rng.random() < lit_share else glass, 2.5, u, zb + 4.0, zt - 4.0, 1.5, win_w - 8.0)
            ff.box("win_mullion", "mullion", 4.0, u, zb, zt, 4.0, 5.0)
            ff.box("win_mullion", "mullion", 4.0, u, zb + (zt - zb) * 0.72, zb + (zt - zb) * 0.72 + 5.0, 4.0, win_w)
            ff.box("win_surround", trim, 4.0, u - win_w / 2.0 - 7.0, zb, zt + 10.0, 8.0, 14.0)
            ff.box("win_surround", trim, 4.0, u + win_w / 2.0 + 7.0, zb, zt + 10.0, 8.0, 14.0)
            ff.box("win_surround", trim, 4.0, u, zt, zt + 12.0, 8.0, win_w + 28.0)
            ff.box("win_sill", trim, 7.0, u, zb - 8.0, zb, 14.0, win_w + 36.0)


def ribbon(ff, rng, L, z0, z1, floor_h, band="white_panel", mull="mullion", lit="window_lit", lit_share=0.4,
           fins=None, sill=100.0):
    """Ribbon windows: a solid band (sill) at each floor and a continuous strip of glass above it with mullions
    every 150 cm, optional vertical sun fins every `fins` cm."""
    nf = max(1, int(round((z1 - z0) / floor_h)))
    fh = (z1 - z0) / nf
    n = max(1, int(L // 150.0))
    pw = L / n
    for k in range(nf):
        zb = z0 + k * fh
        ff.box("rib_band", band, 3.0, 0.0, zb, zb + sill, 6.0, L + 6.0)
        for i in range(n):
            u = -L / 2.0 + pw * (i + 0.5)
            ff.box("rib_pane", lit if rng.random() < lit_share else "window_dark", 1.5, u, zb + sill, zb + fh - 15.0,
                   1.5, pw - 4.0)
        for i in range(n + 1):
            ff.box("rib_mullion", mull, 3.0, -L / 2.0 + pw * i, zb + sill, zb + fh - 15.0, 4.0, 5.0)
        ff.box("rib_head", band, 3.0, 0.0, zb + fh - 15.0, zb + fh, 6.0, L + 6.0)
    if fins:
        m = max(1, int(L // fins))
        for i in range(m + 1):
            ff.box("sun_fin", band, 30.0, -L / 2.0 + L * i / m, z0, z1, 60.0, 8.0)


def body_with_lit_base(mf, rng, w, d, g, H, mk, faces, room=300.0, interiors=("int_boutique",), frame="mullion_light",
                       door=True):
    """A body whose ground floor is set back so lit rooms show through shopfronts on the given faces: an inset
    ground core, shopfronts on each named face (piers between bays), and the upper body from g to H."""
    inset = room + 50.0
    ins = {k: (inset if k in faces else 0.0) for k in ("front", "left", "back", "right")}
    cw, cd = w - ins["front"] - ins["back"], d - ins["left"] - ins["right"]
    cx, cy = (ins["back"] - ins["front"]) / 2.0, (ins["right"] - ins["left"]) / 2.0
    mf.box("core", mk, cx, cy, 0.0, g, cw, cd)
    mf.box("upper", mk, 0.0, 0.0, g, H, w, d)
    for key, (ff, L) in face_frames(mf, w, d).items():
        if key not in faces:
            continue
        nb = max(1, int(round(L / 600.0)))
        bw = (L - 60.0) / nb
        for i in range(nb):
            u0 = -L / 2.0 + 30.0 + bw * i + 25.0
            u1 = u0 + bw - 50.0
            shopfront(ff, rng, u0, u1, 0.0, g - 40.0, interior=rng.choice(interiors), frame=frame, recess=30.0,
                      room=room, door_at=((u0 + u1) / 2.0 if door and i % 2 == 0 else None), lift=0.4 * (i % 2))
        for i in range(nb + 1):
            ff.box("pier", mk, -10.0, -L / 2.0 + 30.0 + bw * i, 0.0, g, 40.0, 50.0)
        ff.box("fascia", mk, -5.0, 0.0, g - 40.0, g, 30.0, L)


def roof_top(mf, rng, w, d, H, parapet_mk="white_panel", garden=False):
    """Roof: membrane, parapet on all four sides, plant boxes, and if garden, planters with small trees."""
    mf.box("roof", "roof", 0.0, 0.0, H, H + 20.0, w - 10.0, d - 10.0)
    for key, (ff, L) in face_frames(mf, w, d).items():
        ff.box("parapet", parapet_mk, -10.0, 0.0, H, H + 110.0, 20.0, L + 20.0)
        ff.box("parapet_cap", "stone_trim", -10.0, 0.0, H + 110.0, H + 116.0, 26.0, L + 26.0)
    mf.box("roof_plant", "roof_metal", -w / 4.0, -d / 5.0, H + 20.0, H + 230.0, min(500.0, w / 3.0), min(400.0, d / 4.0))
    mf.box("roof_grille", "grille", -w / 4.0 + min(250.0, w / 6.0) + 1.0, -d / 5.0, H + 40.0, H + 210.0, 2.0, 300.0)
    if garden:
        for k in range(3):
            lx, ly = w / 4.0 - 150.0, -d / 2.0 + d * (k + 1) / 4.0
            mf.box("roof_planter", "planter", lx, ly, H + 20.0, H + 80.0, 160.0, 160.0)
            mf.box("roof_soil", "soil", lx, ly, H + 76.0, H + 79.0, 150.0, 150.0)
            tree(mf, rng, lx, ly, H + 78.0, rng.uniform(380.0, 480.0), grate=False)
        mf.box("roof_deck", "deck", w / 4.0 + 150.0, 0.0, H + 20.0, H + 26.0, 300.0, d * 0.6)
        for k in range(2):
            mf.cyl("roof_table", "table_top", w / 4.0 + 150.0, -150.0 + 300.0 * k, H + 26.0, H + 98.0, 30.0)


def loft(b, clear, rng, f, lx, ly, w, d, floors, block, names):
    """A 3-7 storey studio loft on its own plinth: lit studios and shops on the ground floor (all four sides), and
    one of three facades above: punched windows in white or pale stone, ribbon windows, or a gridded curtain wall."""
    g = 450.0
    fh = 340.0
    H = g + (floors - 1) * fh
    s = find_lot(clear, [f.world(lx, ly)], w, d, H + 300.0, f.yaw, f"loft on {block}")
    if s is None:
        return False
    mf = site_frame(b, s)
    plinth(mf, s)
    claim_site(clear, s, 20.0)
    style = rng.choice(("punched", "punched", "ribbon", "curtain"))
    mk = rng.choice(("stone_white", "white_panel", "stone_cream", "grey_panel")) if style != "curtain" else "white_panel"
    body_with_lit_base(mf, rng, w, d, g, H, mk, ("front", "left", "back", "right"),
                       interiors=("int_boutique", "int_cafe", "interior_warm", "int_library"))
    for key, (ff, L) in face_frames(mf, w, d).items():
        if style == "punched":
            punched(ff, rng, L - 80.0, g, H, fh, rng.choice((300.0, 340.0)), 150.0, 210.0,
                    trim="stone_trim" if mk != "grey_panel" else "white_trim")
        elif style == "ribbon":
            ribbon(ff, rng, L - 40.0, g, H, fh, band=mk, fins=300.0 if key in ("front", "back") else None)
        else:
            curtain_wall(ff, rng, -L / 2.0 + 20.0, L / 2.0 - 20.0, g, H, fh, 170.0, glass="window_dark",
                         lit="window_lit", lit_share=0.35, mull="mullion_light", spandrel="white_panel", depth=0.0)
        ff.box("floor_line", "stone_trim", 6.0, 0.0, g - 4.0, g + 18.0, 12.0, L + 12.0)
    ff, L = face_frames(mf, w, d)["back"]
    ff.text("loft_sign", names.pop() if names else "Studios", 10.0, 0.0, g - 22.0, 34.0, (250, 248, 240))
    roof_top(mf, rng, w, d, H, parapet_mk=mk, garden=rng.random() < 0.6)
    bump("lofts")
    return True


def back_lofts(b, clear, rng, f, block, names):
    w = LOFT_X[1] - LOFT_X[0]
    n = 0
    for sy in (-1.0, 1.0):
        n += loft(b, clear, rng, f, (LOFT_X[0] + LOFT_X[1]) / 2.0, sy * 1500.0, w, 2400.0, rng.randint(3, 7), block,
                  names)
    return n


# ------------------------------------------------------------------ public art and street life
def sculpture(f, rng, lx, ly, z0, kind, scale=1.0):
    """Public art on a low stone plinth: 0 stacked turned blocks, 1 a standing ring, 2 a mirror-steel drop,
    3 a fan of tall leaning blades, 4 a lattice cube."""
    s = scale
    f.box("art_plinth", "stone_white", lx, ly, z0 - 4.0, z0 + 40.0, 240.0 * s, 240.0 * s)
    f.box("art_plinth_cap", "stone_trim", lx, ly, z0 + 40.0, z0 + 46.0, 250.0 * s, 250.0 * s)
    z = z0 + 46.0
    if kind == 0:
        h = 0.0
        for k in range(5):
            sz = (150.0 - k * 22.0) * s
            hh = (90.0 - k * 8.0) * s
            f.box("art_block", ("steel", "white_panel", "art_red", "steel", "black")[k], lx, ly, z + h, z + h + hh, sz,
                  sz * 0.6, yaw=rng.uniform(0.0, 90.0))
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
    elif kind == 3:
        mk = rng.choice(("white_panel", "art_teal", "steel"))
        for k in range(5):
            a = -40.0 + k * 20.0
            h = (380.0 + 60.0 * math.sin(k)) * s
            f.boxc("art_blade", mk, lx, ly, z + h / 2.0 - 10.0, 16.0 * s, 60.0 * s, h, yaw=a, pitch=(k - 2) * 6.0)
    else:
        e = 200.0 * s
        mk = rng.choice(("black", "steel"))
        for i in (-1.0, 1.0):
            for j in (-1.0, 1.0):
                f.box("art_lattice", mk, lx + i * e / 2.0, ly + j * e / 2.0, z, z + e, 10.0, 10.0)
                f.box("art_lattice", mk, lx + i * e / 2.0, ly, z + (j + 1.0) * e / 2.0 - 5.0, z + (j + 1.0) * e / 2.0 + 5.0,
                      10.0, e)
                f.box("art_lattice", mk, lx, ly + i * e / 2.0, z + (j + 1.0) * e / 2.0 - 5.0, z + (j + 1.0) * e / 2.0 + 5.0,
                      e, 10.0)
        f.box("art_core", "art_red", lx, ly, z + e / 2.0 - 35.0, z + e / 2.0 + 35.0, 70.0, 70.0, yaw=45.0)
    for k in range(2):                                   # uplights in the plinth top
        f.cyl("art_uplight", "uplight", lx + (k * 2 - 1) * 90.0 * s, ly - 90.0 * s, z0 + 46.0, z0 + 48.0, 8.0)
    bump("sculptures")


def art_at(b, clear, rng, f, lx, ly, block, kind=None, scale=1.0):
    z = spot_ok(clear, f, lx, ly, 140.0 * scale, 140.0 * scale, 560.0 * scale, f"sculpture {block}")
    if z is None:
        return False
    sculpture(Frame(b, *f.world(lx, ly), z, f.yaw), rng, 0.0, 0.0, 0.0,
              rng.randrange(5) if kind is None else kind, scale)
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


def lamp_at(b, clear, f, lx, ly, block):
    z = spot_ok(clear, f, lx, ly, 30.0, 30.0, 470.0, f"lamp {block}")
    if z is not None:
        lamp_post(Frame(b, *f.world(lx, ly), z, f.yaw), 0.0, 0.0, 0.0)


def bench_at(b, clear, f, lx, ly, yaw, block):
    hx, hy = (40.0, 100.0) if abs(math.cos(math.radians(yaw))) > 0.5 else (100.0, 40.0)
    z = spot_ok(clear, f, lx, ly, hx, hy, 100.0, f"bench {block}")
    if z is not None:
        bench(Frame(b, *f.world(lx, ly), z, f.yaw), 0.0, 0.0, 0.0, yaw)


def street_front(b, clear, rng, f, block, x0, art=True, cafe=False):
    """The block's front from local x0 to the block line: paving out to job 34's sidewalk, a row of street trees
    with uplit grates, benches facing the building, public art, and (cafe) bistro tables with umbrellas. No lamp posts
    between the trees: job 34's kerb lamps stand 6.5 m out every 25 m, and a second lamp line only doubled them."""
    pave_strip(b, clear, f, x0, PAVE_LINE, -PAVE_LINE, PAVE_LINE, mk="pavers")
    u = -LINE + 450.0
    k = 0
    while u < LINE - 300.0:
        tree_at(b, clear, rng, f, LINE - 260.0, u, block, light=(k % 4 == 1))
        u += 800.0
        k += 1
    if art:
        side = rng.choice((-1.0, 1.0))
        art_at(b, clear, rng, f, (x0 + LINE) / 2.0 - 100.0, side * (HALF - 700.0), block)
    if cafe:
        for i in range(10):
            ly = -2600.0 + i * 560.0
            for j in range(2):
                lx = x0 + 230.0 + j * 330.0
                z = spot_ok(clear, f, lx, ly, 120.0, 120.0, 280.0, f"cafe table {block}")
                if z is not None:
                    bistro_set(Frame(b, *f.world(lx, ly), z, f.yaw), rng, 0.0, 0.0, 0.0,
                               umbrella=rng.choice(("umbrella", "awning_navy", "awning_sage")),
                               chairs=rng.choice((2, 3, 4)))
    else:
        for ly in (-1900.0, -700.0, 700.0, 1900.0):
            bench_at(b, clear, f, LINE - 700.0, ly, 0.0, block)       # faces the building (local -x)


def ring(b, clear, rng, f, block, x0, front=True):
    """The rest of the block's ring to the block line: side and back bands paved out to job 34's sidewalk, with
    trees along the lines (no lamp posts: job 34's kerb lamps light the bands)."""
    pave_strip(b, clear, f, -PAVE_LINE, x0, FACE, PAVE_LINE)
    pave_strip(b, clear, f, -PAVE_LINE, x0, -PAVE_LINE, -FACE)
    pave_strip(b, clear, f, -PAVE_LINE, -FACE, -FACE, FACE)
    for yaw in (90.0, -90.0, 180.0):
        sf = Frame(b, f.ox, f.oy, 0.0, f.yaw + yaw)
        # along each band's frame y: the left band (yaw +90) runs from -x0 to HALF, the right one from -HALF to x0
        u, u1 = {90.0: (-x0 + 250.0, HALF - 200.0), -90.0: (-HALF + 200.0, x0 - 250.0),
                 180.0: (-HALF + 400.0, HALF - 300.0)}[yaw]
        while u < u1:
            tree_at(b, clear, rng, sf, LINE - 260.0, u, block)
            u += 850.0
    if front:
        street_front(b, clear, rng, f, block, x0)


def fill_inner(b, clear, f, main_back, main_half, x0, lofts=True):
    """Paving for the leftovers of the inner square (local -FACE..x0 by -FACE..FACE) that the court, the ring and the
    buildings leave, laid in strips cut at the claim edges so no tile overlaps a claim or another tile: beside the
    main building, behind and between the lofts (and over the loft lots when a loft was skipped)."""
    e = 2.0                                      # 2 cm off each claim edge: turned frames round to a hair over it
    pave_strip(b, clear, f, main_back, x0, main_half + e, FACE)
    pave_strip(b, clear, f, main_back, x0, -FACE, -main_half - e)
    if not lofts:
        return
    lx0, lx1 = LOFT_X[0] - RIM - 20.0 - e, LOFT_X[1] + RIM + 20.0 + e
    pave_strip(b, clear, f, -FACE, lx0, -FACE, FACE)
    for y0, y1 in ((2870.0 + e, FACE), (-FACE, -2870.0 - e), (-130.0 + e, 130.0 - e), (130.0 + e, 2870.0 - e),
                   (-2870.0 + e, -130.0 - e)):
        pave_strip(b, clear, f, lx0 + 2 * e, lx1 - 2 * e, y0, y1)


def block_grounds(b, clear, rng, f, block, w, d, lawn=False, front=True):
    """Everything round a building block's main building (w deep at the front, d wide) and its lofts: the court,
    the leftover inner paving, and the ring with the street front."""
    xb = MAIN_X[1] - w - RIM - 22.0
    court(b, clear, rng, f, block, LOFT_X[1] + RIM + 22.0, xb, lawn=lawn)
    x0 = MAIN_X[1] + RIM + 22.0
    fill_inner(b, clear, f, xb, d / 2.0 + RIM + 20.0, x0)
    ring(b, clear, rng, f, block, x0, front=front)
    return x0


def court(b, clear, rng, f, block, xa, xb, lawn=False):
    """The court between the main building (front, from xb) and the lofts (back, to xa): paving or a lawn with a
    paved rim, trees in a loose grid, benches under them, and a sculpture if there is room."""
    if xb - xa < 600.0:
        pave_strip(b, clear, f, xa, xb, -FACE, FACE, mk="pavers_light")
        return
    if lawn and xb - xa > 1400.0:
        pave_strip(b, clear, f, xa, xa + 300.0, -FACE, FACE)
        pave_strip(b, clear, f, xb - 300.0, xb, -FACE, FACE)
        pave_strip(b, clear, f, xa + 300.0, xb - 300.0, -FACE, -2400.0)
        pave_strip(b, clear, f, xa + 300.0, xb - 300.0, 2400.0, FACE)
        pave_strip(b, clear, f, xa + 300.0, xb - 300.0, -2400.0, 2400.0, mk="lawn")
    else:
        pave_strip(b, clear, f, xa, xb, -FACE, FACE, mk="pavers_light")
    xs = [(xa + xb) / 2.0] if xb - xa < 1700.0 else [xa + 500.0, xb - 500.0]
    for x in xs:
        y = -2700.0 + rng.uniform(0.0, 300.0)
        while y < 2700.0:
            if tree_at(b, clear, rng, f, x, y, block, h=rng.uniform(620.0, 820.0), half=230.0, what="court tree",
                       grate=not (lawn and xb - xa > 1400.0)):
                if rng.random() < 0.6:
                    bench_at(b, clear, f, x, y + 420.0, 180.0, block)
            y += rng.uniform(900.0, 1150.0)
    if xb - xa > 1400.0:
        art_at(b, clear, rng, f, (xa + xb) / 2.0, 0.0, block)


# ------------------------------------------------------------------ furniture (showrooms, galleries)
def sofa(f, lx, ly, z0, yaw, mk, L=220.0):
    """A sofa L long that faces local +x of its turn: plinth base, seat cushions, back cushions, arms, black feet."""
    sf = f.sub(lx, ly, yaw, z0)
    n = max(1, int(round((L - 40.0) / 70.0)))
    cw = (L - 40.0) / n
    sf.box("sofa_base", mk, 0.0, 0.0, 10.0, 40.0, 92.0, L)
    for i in range(n):
        u = -L / 2.0 + 20.0 + cw * (i + 0.5)
        sf.box("sofa_cushion", mk, 10.0, u, 40.0, 56.0, 70.0, cw - 3.0)
        sf.box("sofa_cushion", mk, -30.0, u, 46.0, 86.0, 18.0, cw - 4.0, pitch=-8.0)
    sf.box("sofa_back", mk, -40.0, 0.0, 10.0, 80.0, 12.0, L)
    for sy in (-1.0, 1.0):
        sf.box("sofa_arm", mk, 0.0, sy * (L / 2.0 - 10.0), 10.0, 62.0, 92.0, 20.0)
        for sx in (-1.0, 1.0):
            sf.box("sofa_foot", "black", sx * 38.0, sy * (L / 2.0 - 12.0), 0.0, 10.0, 5.0, 5.0)
    bump("sofas")


def floor_lamp(f, lx, ly, z0, h=160.0):
    f.cyl("lamp_foot", "black", lx, ly, z0, z0 + 3.0, 16.0)
    f.cyl("lamp_stem", "black", lx, ly, z0 + 3.0, z0 + h - 30.0, 1.5)
    f.cyl("lamp_shade", "lantern", lx, ly, z0 + h - 32.0, z0 + h, 22.0)


def table_lamp(f, lx, ly, z0):
    f.ell("lamp_body", "furn_white", lx, ly, z0 + 16.0, 10.0, 10.0, 16.0)
    f.cyl("lamp_shade", "lantern", lx, ly, z0 + 30.0, z0 + 50.0, 14.0)


def living_set(f, rng, lx, ly, z0):
    """A living room set out on a rug, facing local +x: a sofa, two armchairs, a coffee table with a vase, a side
    table with a table lamp, a floor lamp."""
    mk = rng.choice(SOFA)
    f.box("rug", rng.choice(("linen_navy", "linen_sage", "linen_chalk", "linen_blush")), lx + 40.0, ly, z0, z0 + 1.5,
          340.0, 380.0)
    sofa(f, lx - 90.0, ly, z0, 0.0, mk, rng.choice((200.0, 230.0, 260.0)))
    other = rng.choice([m for m in SOFA if m != mk])
    for sy in (-1.0, 1.0):
        sofa(f, lx + 60.0, ly + sy * 170.0, z0, -90.0 * sy, other, 90.0)
    f.box("ctable_top", rng.choice(("marble", "furn_white", "black")), lx + 60.0, ly, z0 + 36.0, z0 + 40.0, 70.0, 120.0)
    f.box("ctable_base", "black", lx + 60.0, ly, z0 + 1.5, z0 + 36.0, 50.0, 90.0)
    f.ell("vase", rng.choice(("art_teal", "furn_white", "linen_blush")), lx + 60.0, ly + 25.0, z0 + 56.0, 8.0, 8.0, 16.0)
    st = ly + rng.choice((-1.0, 1.0)) * 150.0
    f.cyl("stable", "black", lx - 90.0, st, z0, z0 + 52.0, 3.0)
    f.cyl("stable_top", "furn_white", lx - 90.0, st, z0 + 52.0, z0 + 55.0, 24.0)
    table_lamp(f, lx - 90.0, st, z0 + 55.0)
    floor_lamp(f, lx - 100.0, ly - (st - ly), z0)


def dining_set(f, rng, lx, ly, z0, ceil):
    """A dining table for six with chairs and two pendant lamps over it."""
    f.box("dtable_top", rng.choice(("marble", "furn_white")), lx, ly, z0 + 72.0, z0 + 76.0, 100.0, 230.0)
    for sy in (-1.0, 1.0):
        f.box("dtable_leg", "black", lx, ly + sy * 90.0, z0, z0 + 72.0, 70.0, 6.0)
    mk = rng.choice(SOFA)
    for sx in (-1.0, 1.0):
        for k in range(3):
            cf = f.sub(lx + sx * 75.0, ly - 75.0 + 75.0 * k, 180.0 if sx > 0 else 0.0, z0)
            cf.box("dchair_seat", mk, 0.0, 0.0, 42.0, 48.0, 42.0, 44.0)
            cf.box("dchair_back", mk, -19.0, 0.0, 48.0, 88.0, 4.0, 42.0)
            for dx, dy in ((-17.0, -18.0), (-17.0, 18.0), (17.0, -18.0), (17.0, 18.0)):
                cf.box("chair_leg", "black", dx, dy, 0.0, 42.0, 2.5, 2.5)
    for sy in (-1.0, 1.0):
        f.box("pendant_cord", "black", lx, ly + sy * 55.0, z0 + 175.0, ceil, 1.0, 1.0)
        f.ell("pendant", "lantern", lx, ly + sy * 55.0, z0 + 165.0, 22.0, 22.0, 14.0)


def bed_set(f, rng, lx, ly, z0):
    """A bedroom set out on a rug, the bed's foot toward local +x: headboard, base, mattress, a linen throw, pillows,
    two side tables with lamps."""
    f.box("rug", rng.choice(("linen_chalk", "linen_sage", "linen_navy")), lx + 30.0, ly, z0, z0 + 1.5, 320.0, 340.0)
    mk = rng.choice(SOFA)
    f.box("bed_head", mk, lx - 110.0, ly, z0, z0 + 115.0, 12.0, 200.0)
    f.box("bed_base", mk, lx, ly, z0 + 6.0, z0 + 36.0, 210.0, 186.0)
    f.box("bed_mattress", "furn_white", lx + 2.0, ly, z0 + 36.0, z0 + 58.0, 200.0, 176.0)
    f.box("bed_throw", rng.choice([m for m in SOFA if m != mk]), lx + 55.0, ly, z0 + 58.0, z0 + 62.0, 90.0, 180.0)
    for sy in (-1.0, 1.0):
        f.ell("bed_pillow", "furn_white", lx - 80.0, ly + sy * 45.0, z0 + 66.0, 16.0, 36.0, 9.0)
        f.box("bed_side", "furn_white", lx - 90.0, ly + sy * 135.0, z0, z0 + 50.0, 45.0, 45.0)
        table_lamp(f, lx - 90.0, ly + sy * 135.0, z0 + 50.0)


def shelving(f, rng, lx, ly, z0, L, h=240.0):
    """A white shelving wall against local -x: uprights, five shelves, lit strips, vases, books and boxes."""
    n = max(2, int(L // 90.0))
    for i in range(n + 1):
        f.box("shelf_upright", "furn_white", lx, ly - L / 2.0 + L * i / n, z0, z0 + h, 36.0, 3.0)
    for k in range(5):
        z = z0 + 20.0 + k * 52.0
        f.box("shelf", "furn_white", lx, ly, z, z + 3.0, 36.0, L)
        f.box("shelf_glow", "shelf_glow", lx + 10.0, ly, z + 48.0, z + 49.0, 4.0, L - 10.0)
        for i in range(n):
            u = ly - L / 2.0 + L * (i + 0.5) / n
            r = rng.random()
            if r < 0.4:
                f.ell("shelf_vase", rng.choice(("furn_white", "art_teal", "linen_blush", "black")), lx, u, z + 15.0,
                      8.0, 8.0, 12.0)
            elif r < 0.8:
                for j in range(rng.randint(3, 7)):
                    f.box("shelf_book", rng.choice(SOFA), lx, u - 30.0 + j * 7.0, z + 3.0, z + 3.0 + rng.uniform(24.0, 32.0),
                          22.0, 5.0)


def artwork(f, rng, u, zc, aw, ah, x=0.0):
    """A framed painting or photograph on a wall frame (x out of the wall): black frame, white mat for photographs,
    the picture, and a small black track spot over it."""
    mk = rng.choice(ART)
    f.box("art_frame", "art_frame", x + 2.5, u, zc - ah / 2.0, zc + ah / 2.0, 5.0, aw)
    if mk in ("art_f", "art_g", "art_h"):
        f.box("art_mat", "art_mat", x + 5.2, u, zc - ah / 2.0 + 6.0, zc + ah / 2.0 - 6.0, 0.6, aw - 12.0)
        f.box("art_pic", mk, x + 5.6, u, zc - ah * 0.32, zc + ah * 0.32, 0.6, aw * 0.68)
    else:
        f.box("art_pic", mk, x + 5.4, u, zc - ah / 2.0 + 5.0, zc + ah / 2.0 - 5.0, 0.8, aw - 10.0)
    bump("artworks")


def plinth_piece(f, rng, lx, ly, z0):
    f.box("gal_plinth", "furn_white", lx, ly, z0, z0 + 95.0, 60.0, 60.0)
    k = rng.randrange(3)
    if k == 0:
        f.ell("gal_piece", "mullion_light", lx, ly, z0 + 130.0, 22.0, 18.0, 35.0)
    elif k == 1:
        f.box("gal_piece", "art_red", lx, ly, z0 + 95.0, z0 + 165.0, 18.0, 18.0, yaw=30.0)
        f.box("gal_piece", "black", lx, ly, z0 + 165.0, z0 + 180.0, 40.0, 8.0, yaw=-20.0)
    else:
        f.cyl("gal_piece", "furn_white", lx, ly, z0 + 95.0, z0 + 175.0, 14.0)
        f.ell("gal_piece", "art_teal", lx, ly, z0 + 185.0, 16.0, 16.0, 16.0)


# ------------------------------------------------------------------ main buildings
def build_gallery(b, clear, rng, block, name, studios):
    """A white gallery: a tall glass front on slim mullions with one big white room behind it, a white upper volume
    with a ribbon window and the name, skylights; a sculpture out front, a tree court and two lofts behind."""
    cx, cy = block_centre(block)
    f = Frame(b, cx, cy, 0.0, front_yaw(block))
    w, d = 2800.0, 5400.0
    g = 720.0
    ups = rng.randint(1, 3)
    H = g + ups * 420.0
    s, mf = main_site(b, clear, f, block, w, d, H + 300.0, "gallery", door_w=DOOR_W)
    if s is None:
        SKIPPED.append(f"gallery on {block}")
        return False
    mk = rng.choice(("stone_white", "white_panel"))
    R = 1300.0
    fx = w / 2.0
    mf.box("gal_core", mk, -R / 2.0, 0.0, 0.0, g, w - R, d)
    mf.box("gal_upper", mk, 0.0, 0.0, g, H, w, d)
    mf.box("gal_floor", "gallery_floor", fx - R / 2.0, 0.0, -2.0, 1.0, R, d - 80.0)
    mf.box("gal_backwall", "gallery_wall", fx - R + 2.0, 0.0, 0.0, g - 30.0, 4.0, d - 80.0)
    for sy in (-1.0, 1.0):
        mf.box("gal_sidewall", mk, fx - R / 2.0, sy * (d / 2.0 - 20.0), 0.0, g, R, 40.0)
        mf.box("gal_corner", mk, fx - 30.0, sy * (d / 2.0 - 30.0), 0.0, g, 60.0, 60.0)
    mf.box("gal_ceiling", "gallery_wall", fx - R / 2.0, 0.0, g - 30.0, g, R, d - 80.0)
    for tx in (fx - R * 0.28, fx - R * 0.72):                      # track lights with spots
        mf.box("gal_track", "soffit_glow", tx, 0.0, g - 34.0, g - 30.0, 6.0, d - 200.0)
        u = -d / 2.0 + 200.0
        while u < d / 2.0 - 150.0:
            mf.cyl("gal_spot", "black", tx, u, g - 50.0, g - 34.0, 5.0)
            u += 180.0
    gf = mf.sub(fx - 30.0, 0.0, 0.0)                               # the tall glass front with its door
    glazed_front(gf, d - 120.0, 0.0, g - 40.0, 270.0, "mullion_light", riser=15.0, door_h=300.0, label="gal")
    gf.box("gal_fascia", mk, 10.0, 0.0, g - 40.0, g, 60.0, d)
    bw = mf.sub(fx - R + 4.0, 0.0, 0.0)                            # paintings on the back wall
    u = -d / 2.0 + 380.0
    while u < d / 2.0 - 300.0:
        aw, ah = rng.choice(((160.0, 120.0), (220.0, 160.0), (120.0, 160.0), (260.0, 190.0), (100.0, 100.0)))
        artwork(bw, rng, u, 230.0, aw, ah)
        u += aw + rng.uniform(140.0, 220.0)
    for sy in (-1.0, 1.0):                                         # free standing walls facing the glass
        wx, wy = fx - R * 0.55, sy * 1500.0
        mf.box("gal_freewall", "gallery_wall", wx, wy, 1.0, 430.0, 20.0, 900.0)
        ff = mf.sub(wx + 10.0, wy, 0.0)
        artwork(ff, rng, -200.0, 220.0, 220.0, 170.0)
        artwork(ff, rng, 220.0, 220.0, 140.0, 180.0)
    for ly in (-2300.0, 0.0, 2300.0):                              # the middle piece stands back, clear of the door
        plinth_piece(mf, rng, fx - R * (0.62 if ly == 0.0 else 0.3), ly, 1.0)
    for sy in (-1.0, 1.0):
        mf.box("gal_bench", "furn_white", fx - R * 0.35, sy * 750.0, 1.0, 45.0, 50.0, 170.0)
        mf.light("gal_light", fx - R * 0.5, sy * 1300.0, g - 120.0, 900.0, 1500.0, (255, 244, 228))
    faces = face_frames(mf, w, d)
    ff, L = faces["front"]
    for k in range(ups):                                           # the upper ribbon and the name
        z = g + k * 420.0 + 120.0
        u0, u1 = -L / 2.0 + 300.0, L / 2.0 - 1500.0
        ff.box("gal_slot", "black", 1.0, (u0 + u1) / 2.0, z, z + 200.0, 2.0, u1 - u0)
        m = int((u1 - u0) // 200.0)
        for i in range(m):
            uu = u0 + (u1 - u0) * (i + 0.5) / m
            ff.box("gal_slot_pane", "window_lit" if rng.random() < 0.4 else "window_dark", 2.5, uu, z + 4.0, z + 196.0,
                   1.5, (u1 - u0) / m - 6.0)
        for i in range(m + 1):
            ff.box("gal_slot_mullion", "mullion", 4.0, u0 + (u1 - u0) * i / m, z, z + 200.0, 4.0, 5.0)
    ff.text("gal_name", name.upper(), 8.0, L / 2.0 - 750.0, g + min(ups, 2) * 210.0, 70.0, (34, 34, 34))
    for key in ("left", "right", "back"):
        ff, L = faces[key]
        punched(ff, rng, L - 200.0, g, H, 420.0, 900.0, 120.0, 260.0, trim="white_trim", lit_share=0.3, sill_h=80.0)
    roof_top(mf, rng, w, d, H, parapet_mk=mk)
    for k in range(3):
        mf.box("gal_skylight", "glass", fx - R / 2.0 - 200.0, -1800.0 + k * 1800.0, H + 20.0, H + 90.0, 600.0, 900.0)
        mf.box("gal_skylight_frame", "mullion_light", fx - R / 2.0 - 200.0, -1800.0 + k * 1800.0, H + 90.0, H + 94.0,
               606.0, 906.0)
    back_lofts(b, clear, rng, f, block, studios)
    block_grounds(b, clear, rng, f, block, w, d)
    log(f"  gallery '{name}' on {block}: {1 + ups} storeys")
    return True


def build_showroom(b, clear, rng, block, name, studios):
    """A furniture and design house: one big lit ground floor showroom behind glass with rooms of furniture set out,
    design studios behind a curtain wall above, the name over the glass, a roof terrace."""
    cx, cy = block_centre(block)
    f = Frame(b, cx, cy, 0.0, front_yaw(block))
    w, d = 2800.0, 5400.0
    g = 620.0
    floors = rng.randint(4, 6)
    fh = 380.0
    H = g + (floors - 1) * fh
    s, mf = main_site(b, clear, f, block, w, d, H + 300.0, "showroom", door_w=DOOR_W)
    if s is None:
        SKIPPED.append(f"showroom on {block}")
        return False
    mk = rng.choice(("white_panel", "stone_white", "grey_panel"))
    R = 1900.0
    fx = w / 2.0
    xb = fx - R
    mf.box("sr_core", mk, -R / 2.0, 0.0, 0.0, g, w - R, d)
    mf.box("sr_upper", mk, 0.0, 0.0, g, H, w, d)
    mf.box("sr_floor", "gallery_floor", fx - R / 2.0, 0.0, -2.0, 1.0, R, d - 80.0)
    mf.box("sr_backwall", "gallery_wall", xb + 2.0, 0.0, 0.0, g - 30.0, 4.0, d - 80.0)
    mf.box("sr_ceiling", "gallery_wall", fx - R / 2.0, 0.0, g - 30.0, g, R, d - 80.0)
    for sy in (-1.0, 1.0):
        mf.box("sr_sidewall", mk, fx - R / 2.0, sy * (d / 2.0 - 20.0), 0.0, g, R, 40.0)
    for k in range(4):                                             # recessed ceiling light panels
        for j in range(2):
            mf.box("sr_downlight", "soffit_glow", xb + R * (0.3 + 0.45 * j), -2000.0 + k * 1330.0, g - 33.0, g - 30.0,
                   260.0, 260.0)
    gf = mf.sub(fx - 30.0, 0.0, 0.0)                               # the glass front, piers every 9 m
    glazed_front(gf, d - 60.0, 0.0, g - 50.0, 300.0, "mullion", riser=12.0, door_h=280.0, label="sr")
    for k in range(7):                                             # piers every 9 m, clear of the door bay
        u = -d / 2.0 + 30.0 + (d - 60.0) * k / 6.0
        if abs(u) > DOOR_W / 2.0 + 60.0:
            gf.box("sr_pier", mk, 10.0, u, 0.0, g, 50.0, 50.0)
    for u0, u1 in ((-d / 2.0 + 30.0, -DOOR_W / 2.0 - 8.0), (DOOR_W / 2.0 + 8.0, d / 2.0 - 30.0)):
        gf.box("sr_transom", "mullion", 4.0, (u0 + u1) / 2.0, 440.0, 446.0, 7.0, u1 - u0)
    gf.box("sr_fascia", "black", 14.0, 0.0, g - 50.0, g + 40.0, 30.0, d)
    gf.text("sr_name", name, 30.0, 0.0, g - 5.0, 52.0, (250, 248, 242))
    gf.box("sr_canopy", "black", 70.0, 0.0, g - 60.0, g - 50.0, 140.0, d - 400.0)
    gf.box("sr_canopy_soffit", "soffit_glow", 70.0, 0.0, g - 61.5, g - 60.0, 120.0, d - 420.0)
    shelving(mf, rng, xb + 22.0, -1200.0, 1.0, 1300.0)
    shelving(mf, rng, xb + 22.0, 1500.0, 1.0, 1100.0)
    sets = []
    for r in range(2):                                             # two rows of six room sets across the floor
        for c in range(6):
            kind = rng.choice(("living", "living", "living", "dining", "bed"))
            lx, ly = xb + 560.0 + r * 760.0, -2250.0 + c * 900.0
            if r == 0 and (abs(ly + 1200.0) < 700.0 or abs(ly - 1500.0) < 600.0):
                lx += 80.0                                         # a little clear of the shelving walls
            if kind == "living":
                living_set(mf, rng, lx, ly, 1.0)
            elif kind == "dining":
                dining_set(mf, rng, lx, ly, 1.0, g - 30.0)
            else:
                bed_set(mf, rng, lx, ly, 1.0)
            sets.append(kind)
    for k in range(3):
        floor_lamp(mf, fx - 160.0, (-1700.0, -900.0, 1700.0)[k], 1.0, 170.0)   # none in the door's way
        mf.light("sr_light", xb + R * 0.5, -1800.0 + k * 1800.0, g - 120.0, 1000.0, 1500.0, (255, 226, 190))
    for key, (ff, L) in face_frames(mf, w, d).items():
        if key == "front":
            curtain_wall(ff, rng, -L / 2.0 + 30.0, L / 2.0 - 30.0, g + 40.0, H, fh, 180.0, glass="window_dark",
                         lit="window_lit", lit_share=0.4, mull="mullion_light", spandrel=mk, depth=0.0)
        elif key == "back":
            punched(ff, rng, L - 200.0, g, H, fh, 320.0, 160.0, 220.0, trim="white_trim")
        else:
            ribbon(ff, rng, L - 160.0, g, H, fh, band=mk)
    roof_top(mf, rng, w, d, H, parapet_mk=mk, garden=True)
    back_lofts(b, clear, rng, f, block, studios)
    block_grounds(b, clear, rng, f, block, w, d)
    log(f"  showroom '{name}' on {block}: {floors} storeys, " +
        ", ".join(f"{sets.count(k)} {k}" for k in ("living", "dining", "bed")) + " sets")
    return True


def stall(f, rng, lx, ly, yaw):
    """A small market stall facing local +x of its turn: counter with a top, goods, a back shelf with goods, four
    posts, a striped canopy sloping to the front with a white valance, a lit strip."""
    st = f.sub(lx, ly, yaw)
    st.box("stall_counter", rng.choice(("white_panel", "steel", "furn_white")), 65.0, 0.0, 0.0, 92.0, 40.0, 226.0)
    st.box("stall_top", "table_top", 68.0, 0.0, 92.0, 96.0, 52.0, 232.0)
    for i in range(rng.randint(4, 7)):
        u = -95.0 + 190.0 * rng.random()
        mk = rng.choice(GOODS)
        if rng.random() < 0.5:
            st.ell("stall_goods", mk, 66.0, u, 104.0, rng.uniform(8.0, 14.0), rng.uniform(8.0, 14.0), rng.uniform(6.0, 12.0))
        else:
            hh = rng.uniform(10.0, 26.0)
            st.box("stall_goods", mk, 66.0, u, 96.0, 96.0 + hh, rng.uniform(14.0, 26.0), rng.uniform(14.0, 26.0),
                   yaw=rng.uniform(0.0, 40.0))
    st.box("stall_back", "white_panel", -90.0, 0.0, 0.0, 230.0, 4.0, 236.0)
    for z in (110.0, 160.0):
        st.box("stall_shelf", "furn_white", -76.0, 0.0, z, z + 3.0, 24.0, 220.0)
        for i in range(5):
            st.box("stall_goods", rng.choice(GOODS), -76.0, -88.0 + 44.0 * i, z + 3.0, z + 3.0 + rng.uniform(10.0, 22.0),
                   16.0, 26.0)
    for sx in (-88.0, 88.0):
        for sy in (-114.0, 114.0):
            st.box("stall_post", "black", sx, sy, 0.0, 236.0 if sx < 0 else 212.0, 5.0, 5.0)
    stripe = rng.choice(STRIPES)
    st.boxc("stall_canopy", stripe, 0.0, 0.0, 225.0, 200.0, 244.0, 3.0, pitch=-6.6)
    st.box("stall_valance", "awning_cream", 101.0, 0.0, 196.0, 214.0, 2.0, 244.0)
    st.box("stall_glow", "shelf_glow", 80.0, 0.0, 204.0, 206.0, 4.0, 200.0)
    bump("market stalls")


def build_market(b, clear, rng, block, name, studios):
    """A glazed steel market hall: glass walls on a low stone base between steel columns, a pitched glass roof on
    steel trusses, glass gables with the name, four double rows of small stalls under rows of hanging lamps."""
    cx, cy = block_centre(block)
    f = Frame(b, cx, cy, 0.0, front_yaw(block))
    w, d = 3400.0, 5400.0
    E = 600.0
    a = math.radians(22.0)
    rise = d / 2.0 * math.tan(a)
    top = E + rise
    s, mf = main_site(b, clear, f, block, w, d, top + 200.0, "market hall", door_w=600.0)
    if s is None:
        SKIPPED.append(f"market hall on {block}")
        return False
    mf.box("hall_floor", "pavers_light", 0.0, 0.0, -1.0, 1.5, w - 20.0, d - 20.0)
    for key, (ff, L) in face_frames(mf, w, d).items():
        door = key == "front"                        # a 6 m open doorway into the middle aisle, floor to 3.3 m
        dh = 300.0 if door else 0.0
        spans = ((-L / 2.0, -dh - 14.0), (dh + 14.0, L / 2.0)) if door else ((-L / 2.0, L / 2.0),)
        for u0, u1 in spans:
            ff.box("hall_base", "stone_white", -10.0, (u0 + u1) / 2.0, 0.0, 80.0, 20.0, u1 - u0)
            ff.box("hall_glass", "glass", -12.0, (u0 + u1) / 2.0, 80.0, E - 30.0, 2.0, u1 - u0)
            ff.box("hall_transom", "steel", -12.0, (u0 + u1) / 2.0, 340.0, 346.0, 6.0, u1 - u0)
        n = int(L // 300.0)
        for i in range(n + 1):
            u = -L / 2.0 + L * i / n
            if door and abs(u) < dh + 30.0:
                continue
            ff.box("hall_column" if i % 2 == 0 else "hall_mullion", "steel", -12.0, u, 0.0, E,
                   26.0 if i % 2 == 0 else 8.0, 26.0 if i % 2 == 0 else 6.0)
        ff.box("hall_eave", "steel", -12.0, 0.0, E - 30.0, E, 30.0, L + 20.0)
        if door:
            for sy in (-1.0, 1.0):
                ff.box("hall_door_post", "steel", -12.0, sy * (dh + 7.0), 0.0, E - 30.0, 26.0, 14.0)
            ff.box("hall_door_head", "steel", -12.0, 0.0, 330.0, 342.0, 26.0, 2 * dh + 28.0)
            ff.box("hall_glass", "glass", -12.0, 0.0, 342.0, E - 30.0, 2.0, 2 * dh)
            ff.box("hall_canopy", "steel", 120.0, 0.0, 330.0, 345.0, 260.0, 800.0)
            ff.box("hall_canopy_glass", "glass", 120.0, 0.0, 345.0, 348.0, 250.0, 790.0)
    # gables (front and back): glass panes following the roof line, mullions, slope trims, the name
    for sx in (-1.0, 1.0):
        gf = mf.sub(sx * (w / 2.0 - 12.0), 0.0, 0.0 if sx > 0 else 180.0)
        m = 36                                       # each pane tops out at the roof line at its middle; the
        for i in range(m):                           # 60 cm slope trim hides the steps either side
            u0, u1 = -d / 2.0 + d * i / m, -d / 2.0 + d * (i + 1) / m
            hmid = rise * (1.0 - abs((u0 + u1) / 2.0) / (d / 2.0))
            gf.box("gable_glass", "glass", 0.0, (u0 + u1) / 2.0, E, E + hmid, 2.0, u1 - u0)
            gf.box("gable_mullion", "steel", 2.0, u0, E, E + rise * (1.0 - abs(u0) / (d / 2.0)) - 10.0, 6.0, 6.0)
        for sy in (-1.0, 1.0):
            ln = (d / 2.0) / math.cos(a)
            gf.boxc("gable_trim", "steel", 4.0, sy * d / 4.0, E + rise / 2.0, 12.0, ln, 60.0, roll=sy * math.degrees(a))
        gf.box("gable_band", "white_panel", 6.0, 0.0, E + 40.0, E + 170.0, 8.0, 2200.0)
        gf.text("hall_name", name, 12.0, 0.0, E + 105.0, 70.0, (34, 34, 34))
    # trusses, purlins, the glass roof
    ln = (d / 2.0) / math.cos(a)
    nx = int(w // 600.0)
    for i in range(nx + 1):
        x = -w / 2.0 + w * i / nx
        for sy in (-1.0, 1.0):
            mf.boxc("truss_rafter", "steel", x, sy * d / 4.0, E + rise / 2.0 - 20.0, 16.0, ln, 28.0,
                    roll=sy * math.degrees(a))
            mf.box("truss_strut", "steel", x, sy * d / 4.0, E, E + rise / 2.0 - 30.0, 10.0, 10.0)
        mf.box("truss_tie", "steel", x, 0.0, E - 14.0, E, 12.0, d)
        mf.box("truss_king", "steel", x, 0.0, E, top - 30.0, 12.0, 12.0)
    for sy in (-1.0, 1.0):
        mf.boxc("roof_glass", "glass", 0.0, sy * d / 4.0, E + rise / 2.0 + 4.0, w + 40.0, ln + 10.0, 3.0,
                roll=sy * math.degrees(a))
        for k in range(1, 6):
            t = k / 6.0
            mf.box("roof_purlin", "steel", 0.0, sy * d / 2.0 * (1.0 - t), E + rise * t - 6.0, E + rise * t + 6.0,
                   w + 40.0, 10.0)
    mf.box("roof_ridge", "white_panel", 0.0, 0.0, top - 10.0, top + 18.0, w + 60.0, 60.0)
    # stalls: four double rows along local x, aisles between
    for yc in (-2000.0, -700.0, 700.0, 2000.0):
        for i in range(11):
            x = -1450.0 + 125.0 + i * 250.0
            stall(mf, rng, x, yc + 96.0, 90.0)        # faces +y
            stall(mf, rng, x, yc - 96.0, -90.0)       # faces -y
    for ya in (-2450.0, -1350.0, 0.0, 1350.0, 2450.0):  # hanging lamps over the aisles
        x = -1500.0
        while x < 1500.0:
            mf.box("hall_cord", "black", x, ya, 400.0, E - 14.0, 1.0, 1.0)
            mf.ell("hall_lamp", "lantern", x, ya, 392.0, 20.0, 20.0, 16.0)
            x += 500.0
    for k in range(3):
        for ya in (-1350.0, 1350.0):
            mf.light("hall_light", -1200.0 + k * 1200.0, ya, 380.0, 1000.0, 1800.0, (255, 224, 186))
    back_lofts(b, clear, rng, f, block, studios)
    block_grounds(b, clear, rng, f, block, w, d)
    log(f"  market hall '{name}' on {block}: 88 stalls")
    return True


def build_classrooms(b, clear, rng, block, name, studios):
    """A 3-4 storey school bar: white spandrel bands and ribbon windows of lit classrooms with white sun fins, a lit
    ground floor with the entrance under a canopy and the school's name, a lawn court with trees behind it."""
    cx, cy = block_centre(block)
    f = Frame(b, cx, cy, 0.0, front_yaw(block))
    w, d = 1800.0, 5400.0
    g, fh = 440.0, 400.0
    floors = rng.randint(3, 4)
    H = g + (floors - 1) * fh
    s, mf = main_site(b, clear, f, block, w, d, H + 300.0, "classrooms")
    if s is None:
        SKIPPED.append(f"classrooms on {block}")
        return False
    mk = "white_panel"
    body_with_lit_base(mf, rng, w, d, g, H, mk, ("front", "back"), interiors=("int_library", "int_lobby", "int_library"),
                       frame="mullion_light")
    faces = face_frames(mf, w, d)
    for key, (ff, L) in faces.items():
        ribbon(ff, rng, L - 60.0, g, H, fh, band=mk, mull="mullion_light", lit="int_library", lit_share=0.7,
               fins=300.0 if key in ("front", "back") else None)
        ff.box("cls_floorline", "stone_trim", 6.0, 0.0, g - 6.0, g, 12.0, L + 12.0)
    ff, L = faces["front"]
    canopy(ff, 0.0, 0.0, g - 70.0, 320.0, 1100.0, posts=False, edge="steel", yaw=90.0)
    ff.light("cls_light", 160.0, 0.0, g - 120.0, 700.0, 900.0, (255, 236, 210))
    ff.text("cls_name", name, 10.0, 0.0, g + 50.0, 56.0, (40, 40, 40))
    roof_top(mf, rng, w, d, H, parapet_mk=mk, garden=False)
    for k in range(4):                                             # solar panels on the roof
        mf.box("cls_solar", "window_dark", 100.0, -1800.0 + k * 1200.0, H + 60.0, H + 64.0, 500.0, 900.0, pitch=12.0)
        mf.box("cls_solar_frame", "mullion_light", 100.0, -1800.0 + k * 1200.0, H + 20.0, H + 60.0, 20.0, 880.0)
    back_lofts(b, clear, rng, f, block, studios)
    block_grounds(b, clear, rng, f, block, w, d, lawn=True)
    xb = MAIN_X[1] - w - RIM - 20.0
    for k in range(6):                                             # bike stands by the entrance court
        lx, ly = xb - 120.0, -2500.0 + k * 90.0
        z = spot_ok(clear, f, lx, ly, 45.0, 30.0, 120.0, f"bike stand {block}")
        if z is not None:
            f.sub(lx, ly, 0.0, z).rod("bike_stand", "steel", 0.0, 0.0, 45.0, 70.0, 3.0, pitch=90.0)
    log(f"  school '{name}' on {block}: {floors} storeys")
    return True


def build_theater(b, clear, rng, block, name, show, dark, studios):
    """A small theatre: a stone body with pilasters and a fly tower, a double-height lit glass lobby, a marquee
    canopy with chase bulbs and the show on it, lit poster cases and the theatre's name."""
    cx, cy = block_centre(block)
    f = Frame(b, cx, cy, 0.0, front_yaw(block))
    w, d = 2800.0, 3800.0
    H, FT = 1050.0, 1800.0
    s, mf = main_site(b, clear, f, block, w, d, FT + 200.0, "theatre", door_w=DOOR_W)
    if s is None:
        SKIPPED.append(f"theatre on {block}")
        return False
    mk = "dark_panel" if dark else "stone_white"
    trim = "white_trim" if dark else "stone_trim"
    fx = w / 2.0
    R, LB = 560.0, 1300.0
    mf.box("th_core", mk, -R / 2.0, 0.0, 0.0, 700.0, w - R, d)
    for sy in (-1.0, 1.0):
        mf.box("th_cheek", mk, fx - R / 2.0, sy * (LB + (d / 2.0 - LB) / 2.0), 0.0, 700.0, R, d / 2.0 - LB)
    mf.box("th_upper", mk, 0.0, 0.0, 700.0, H, w, d)
    mf.box("th_fly", "grey_panel" if not dark else "black_marble", -800.0, 0.0, H, FT, 1200.0, 2200.0)
    mf.box("th_fly_cap", trim, -800.0, 0.0, FT, FT + 20.0, 1220.0, 2220.0)
    mf.box("th_lobby_floor", "marble", fx - R / 2.0, 0.0, -2.0, 1.0, R, 2 * LB)
    mf.box("th_lobby_back", "int_lobby", fx - R + 2.0, 0.0, 0.0, 690.0, 4.0, 2 * LB)
    mf.box("th_lobby_ceiling", "soffit_glow", fx - R / 2.0, 0.0, 690.0, 700.0, R, 2 * LB)
    mf.ell("th_chandelier", "lantern", fx - R / 2.0, 0.0, 560.0, 60.0, 60.0, 40.0)
    gf = mf.sub(fx - 30.0, 0.0, 0.0)
    glazed_front(gf, 2 * LB, 0.0, 690.0, 260.0, "black", riser=0.0, door_h=290.0, head=False, label="th")
    gf.box("th_transom", "black", 4.0, 0.0, 290.0, 298.0, 8.0, 2 * LB)    # over the door, the door head
    for sy in (-1.0, 1.0):                                         # lit poster cases on the cheeks
        for k in range(2):
            u = sy * (LB + 150.0 + k * 230.0)
            gf.box("poster_frame", "black", 32.0, u, 110.0, 330.0, 6.0, 160.0)
            gf.box("poster", rng.choice(ART), 35.5, u, 120.0, 320.0, 1.0, 140.0)
            gf.box("poster_glow", "sign_glow", 35.5, u, 322.0, 328.0, 1.5, 150.0)
    faces = face_frames(mf, w, d)
    for key, (ff, L) in faces.items():                             # pilasters and a cornice all round
        m = max(2, int(L // 600.0))
        for i in range(m + 1):
            if key == "front" and abs(-L / 2.0 + L * i / m) < LB + 600.0:
                continue
            ff.box("th_pilaster", trim, 6.0, -L / 2.0 + L * i / m, 0.0, H, 12.0, 60.0)
        ff.box("th_cornice", trim, 12.0, 0.0, H - 60.0, H, 24.0, L + 24.0)
        if key == "front":                     # the base trim stops either side of the lobby's open door bay
            seg = (L + 12.0) / 2.0 - LB
            for sy in (-1.0, 1.0):
                ff.box("th_base", trim, 6.0, sy * (LB + seg / 2.0), 0.0, 50.0, 12.0, seg)
        else:
            ff.box("th_base", trim, 6.0, 0.0, 0.0, 50.0, 12.0, L + 12.0)
    ff, L = faces["front"]
    ff.text("th_name", name.upper(), 14.0, 0.0, 860.0, 110.0, (250, 248, 242) if dark else (36, 36, 36))
    ff.box("th_name_light", "uplight", 30.0, 0.0, 760.0, 764.0, 8.0, 2400.0)
    # the marquee: a lit box over the doors with chase bulbs and the show
    MD, MW, z0, z1 = 420.0, 2400.0, 560.0, 700.0
    ff.box("marquee", "black", MD / 2.0, 0.0, z0, z1, MD, MW)
    ff.box("marquee_face", "sign_glow", MD + 1.0, 0.0, z0 + 14.0, z1 - 14.0, 2.0, MW - 40.0)
    for sy in (-1.0, 1.0):
        ff.box("marquee_face", "sign_glow", MD / 2.0, sy * (MW / 2.0 + 1.0), z0 + 14.0, z1 - 14.0, MD - 40.0, 2.0)
    ff.box("marquee_soffit", "soffit_glow", MD / 2.0, 0.0, z0 - 1.5, z0, MD - 20.0, MW - 20.0)
    nb = 48
    for k in range(nb):
        u = -MW / 2.0 + 20.0 + (MW - 40.0) * k / (nb - 1)
        for zz in (z0 + 7.0, z1 - 7.0):
            ff.ell("marquee_bulb", "bulb", MD + 3.0, u, zz, 4.5, 4.5, 4.5)
    for i in range(6):
        for j in range(3):
            ff.ell("marquee_bulb", "bulb", 70.0 + j * 140.0, -MW / 2.0 + 200.0 + i * (MW - 400.0) / 5.0, z0 - 6.0,
                   5.0, 5.0, 5.0)
    ff.text("marquee_show", show, MD + 4.0, 0.0, (z0 + z1) / 2.0, 42.0, (30, 24, 20))
    ff.light("marquee_light", MD / 2.0, 0.0, z0 - 60.0, 900.0, 1400.0, (255, 220, 170))
    wx0, wx1, wy0, wy1 = rect_bounds(*ff.world(MD / 2.0 + 120.0, 0.0), MD + 240.0, MW + 40.0, ff.yaw)
    clear.claim(wx0, wx1, wy0, wy1, s["base"] + z0 - 20.0, s["base"] + z1 + 20.0)   # the marquee's overhang
    ff, L = faces["back"]
    ff.box("stage_door", "black", 2.0, 600.0, 0.0, 240.0, 4.0, 130.0)
    ff.box("stage_door_lamp", "lantern", 10.0, 600.0, 270.0, 300.0, 20.0, 20.0)
    roof_top(mf, rng, w, d, H, parapet_mk=mk)
    back_lofts(b, clear, rng, f, block, studios)
    block_grounds(b, clear, rng, f, block, w, d)
    for sy in (-1.0, 1.0):                                         # trees beside the theatre, after their paving
        tree_at(b, clear, rng, f, 600.0, sy * 2600.0, block, half=230.0, what="side tree")
        tree_at(b, clear, rng, f, 1900.0, sy * 2600.0, block, half=230.0, what="side tree")
    log(f"  theatre '{name}' on {block}: {show}")
    return True


def build_cafe_row(b, clear, rng, block, names, studios):
    """Four narrow 2-4 storey buildings on one plinth, each its own height and colour: a lit cafe front, a striped
    awning, framed windows, a cornice; bistro tables with umbrellas out front."""
    cx, cy = block_centre(block)
    f = Frame(b, cx, cy, 0.0, front_yaw(block))
    w, d = 2800.0, 5400.0
    g, fh = 420.0, 340.0
    floors = [rng.randint(2, 4) for _ in range(4)]
    H = g + (max(floors) - 1) * fh
    s, mf = main_site(b, clear, f, block, w, d, H + 300.0, "cafe row")
    if s is None:
        SKIPPED.append(f"cafe row on {block}")
        return False
    bw = d / 4.0
    cols = ["stone_white", "stone_cream", "grey_panel", "white_panel"]
    rng.shuffle(cols)
    used = []
    for i in range(4):
        uc = -d / 2.0 + bw * (i + 0.5)
        bf = mf.sub(0.0, uc, 0.0)
        mk = cols[i]
        Hi = g + (floors[i] - 1) * fh
        body_with_lit_base(bf, rng, w, bw - 4.0, g, Hi, mk, ("front", "back"), interiors=("int_cafe", "interior_warm"))
        faces = face_frames(bf, w, bw - 4.0)
        trim = "white_trim" if mk == "grey_panel" else "stone_trim"
        for key, (ff, L) in faces.items():
            exposed = key in ("front", "back") or (key == "right" and i == 0) or (key == "left" and i == 3)
            if exposed and floors[i] > 1:
                punched(ff, rng, L - 120.0, g, Hi, fh, 300.0, 150.0, 215.0, trim=trim, lit_share=0.45)
            ff.box("cornice", trim, 14.0, 0.0, Hi - 40.0, Hi, 28.0, L + 28.0)
            ff.box("cornice", trim, 8.0, 0.0, Hi - 70.0, Hi - 40.0, 16.0, L + 16.0)
        ff, L = faces["front"]
        stripe = rng.choice(STRIPES)
        ff.boxc("awning", stripe, 120.0, 0.0, g - 100.0, 240.0, L - 120.0, 3.0, pitch=-15.0)
        ff.box("awning_valance", stripe, 236.0, 0.0, g - 160.0, g - 128.0, 2.0, L - 120.0)
        for sy in (-1.0, 1.0):
            ff.rod("awning_arm", "black", 120.0, sy * (L / 2.0 - 70.0), g - 110.0, 245.0, 1.5, pitch=75.0)
        name = names.pop() if names else "Cafe"
        used.append(name)
        ff.text("cafe_name", name, 12.0, 0.0, g - 20.0, 36.0, (250, 248, 240) if mk == "grey_panel" else (40, 36, 34))
        ff.light("cafe_light", 150.0, 0.0, g - 140.0, 500.0, 700.0, (255, 214, 170))
        roof_top(bf, rng, w, bw - 4.0, Hi, parapet_mk=mk, garden=(i % 2 == 1))
    back_lofts(b, clear, rng, f, block, studios)
    x0 = block_grounds(b, clear, rng, f, block, w, d, front=False)
    street_front(b, clear, rng, f, block, x0, art=True, cafe=True)
    log(f"  cafe row on {block}: {', '.join(used)} ({', '.join(str(n) for n in floors)} storeys)")
    return True


def build_park(b, clear, rng, block, hangout=False, plaza_name=None):
    """The Arts District's park: a round pond with a fountain and lily pads in the middle, lawns, paved walks lined
    with trees and lamps, benches facing the water, sculptures at the walk ends, a playground, trees round the edge.
    With hangout (job 309's parking block only), the quadrant trees stand at fixed spots clear of the hangout pads,
    and add_hangout_plaza then builds the kiosk, pergola and fire lounges and bistro clusters on those pads."""
    cx, cy = block_centre(block)
    fy = front_yaw(block)
    P0 = 2400.0
    # the parking block was accepted for its garage at the usual building slope, so the plaza pond takes the same
    pond_slope = OP.SLOPE_BUILD if hangout else 300.0
    s = find_lot(clear, [(cx, cy)], P0, P0, 900.0, fy, f"park pond on {block}", slope=pond_slope)
    if s is None:
        SKIPPED.append(f"park on {block}")
        return False
    f = site_frame(b, s)
    plinth(f, s)
    f.box("pond_pave", "pavers_light", 0.0, 0.0, 0.0, 2.0, P0, P0)
    rp = 900.0
    n = 40                                           # a stone kerb ring round the water, not a lid over it
    for k in range(n):
        x, y = rel(0.0, 0.0, 360.0 * (k + 0.5) / n, rp - 20.0, 0.0)
        f.box("pond_coping", "stone_white", x, y, 0.0, 45.0, 44.0, 2.0 * math.pi * rp / n + 6.0, yaw=360.0 * (k + 0.5) / n)
    f.cyl("pond_floor", "black_marble", 0.0, 0.0, 1.0, 4.0, rp - 38.0)
    f.cyl("pond_water", "water", 0.0, 0.0, 30.0, 34.0, rp - 38.0)
    f.cyl("fountain_base", "stone_white", 0.0, 0.0, 30.0, 90.0, 150.0)
    f.cyl("fountain_stem", "stone_white", 0.0, 0.0, 90.0, 190.0, 30.0)
    cone_down(f, "fountain_bowl", "stone_white", 0.0, 0.0, 170.0, 220.0, 120.0)
    f.cyl("fountain_water", "water", 0.0, 0.0, 214.0, 220.0, 112.0)
    f.cyl("fountain_jet", "jet", 0.0, 0.0, 220.0, 560.0, 6.0)
    for k in range(10):
        x, y = rel(0.0, 0.0, k * 36.0, 420.0, 0.0)
        f.cyl("pond_jet", "jet", x, y, 40.0, 240.0, 3.0)
        f.cyl("pond_uplight", "uplight", x, y, 39.0, 41.0, 9.0)
    for k in range(9):
        x, y = rel(0.0, 0.0, rng.uniform(0.0, 360.0), rng.uniform(560.0, 800.0), 0.0)
        f.ell("lily_pad", "leaf2", x, y, 40.5, rng.uniform(22.0, 34.0), rng.uniform(22.0, 34.0), 1.5)
    f.light("pond_light", 0.0, 0.0, 160.0, 700.0, 1600.0, (215, 230, 255))
    for k in range(8):
        a = k * 45.0 + 22.5
        x, y = rel(0.0, 0.0, a, rp + 200.0, 0.0)
        bench(f, x, y, 2.0, a)                     # faces the pond
    claim_site(clear, s)
    edge = LINE
    R = P0 / 2.0
    gf = Frame(b, cx, cy, 0.0, fy)
    pr = R + RIM + 10.0
    for qx in (-1.0, 1.0):                           # lawns first, so trees and walks never punch holes in them
        for qy in (-1.0, 1.0):
            xs = sorted((qx * 360.0, qx * (edge - 60.0)))
            ya = sorted((qy * pr, qy * (edge - 60.0)))
            xa = sorted((qx * pr, qx * (edge - 60.0)))
            yc = sorted((qy * 360.0, qy * pr))
            pave_strip(b, clear, gf, xs[0], xs[1], ya[0], ya[1], mk="lawn")
            pave_strip(b, clear, gf, xa[0], xa[1], yc[0], yc[1], mk="lawn")
    for i, a in enumerate((0.0, 90.0, 180.0, 270.0)):
        wf = Frame(b, cx, cy, 0.0, fy + a)
        pave_strip(b, clear, wf, R + RIM + 20.0, PAVE_LINE, -350.0, 350.0, mk="pavers_light")   # on to the sidewalk
        dd = R + 650.0
        k = 0
        while dd < edge - 300.0:
            for sgn in (-1.0, 1.0):
                tree_at(b, clear, rng, wf, dd, sgn * 560.0, block, half=150.0, what="walk tree", light=(k == 1))
            lamp_at(b, clear, wf, dd + 400.0, 420.0, block)
            dd += 850.0
            k += 1
        art_at(b, clear, rng, wf, R + 1075.0, -560.0, block, kind=i % 5, scale=0.9)   # between two walk trees
        u = 900.0
        while u < edge - 300.0:
            for sgn in (-1.0, 1.0):
                tree_at(b, clear, rng, wf, edge - 200.0, sgn * u, block, half=150.0, what="edge tree", grate=False)
            u += 900.0
    for qx in (-1.0, 1.0):
        for qy in (-1.0, 1.0):
            if qx > 0 > qy:
                playground(b, clear, gf, 2700.0, -2700.0, block)
            if hangout:
                # fixed tree spots clear of the pads in add_hangout_plaza (kiosk, pergola, fire lounge, inner
                # bistro corners) and of the playground, so a pad is never left to a random tree's claim box
                for tx, ty in ((1850.0, 3650.0), (3650.0, 1850.0), (3650.0, 3650.0)):
                    tree_at(b, clear, rng, gf, qx * tx, qy * ty, block, h=rng.uniform(900.0, 1250.0), half=200.0,
                            what="plaza tree", grate=False)
            else:
                for j in range(4):
                    lx, ly = qx * rng.uniform(R + 800.0, edge - 700.0), qy * rng.uniform(R + 800.0, edge - 700.0)
                    tree_at(b, clear, rng, gf, lx, ly, block, h=rng.uniform(900.0, 1250.0), half=200.0,
                            what="park tree", grate=False)
    if hangout:
        add_hangout_plaza(b, clear, rng, gf, block, plaza_name or "West Plaza Cafe")
        log(f"  hangout plaza on {block}: the park above plus its kiosk and seating pads")
    else:
        log(f"  park on {block}: a pond with a fountain, lawns, tree walks, sculptures, a playground")
    return True


# ------------------------------------------------------------------ job 309: the hangout plaza on the parking block
def string_lights(pf, x0, x1, y, z, rows=1):
    """Sagging festoon wires along local x in frame pf: a thin black wire segment and a warm bulb every 60 cm."""
    for r in range(rows):
        yy = y - (r - (rows - 1) / 2.0) * 90.0
        n = max(4, int((x1 - x0) / 60.0))
        for i in range(n + 1):
            t = i / n
            pf.ell("fest_bulb", "bulb", x0 + t * (x1 - x0), yy, z - 42.0 * 4 * t * (1 - t), 5.0, 5.0, 5.0)
            bump("string bulbs")
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            xa, xb = x0 + t0 * (x1 - x0), x0 + t1 * (x1 - x0)
            za, zb = z - 42.0 * 4 * t0 * (1 - t0), z - 42.0 * 4 * t1 * (1 - t1)
            pf.boxc("fest_wire", "black", (xa + xb) / 2.0, yy, (za + zb) / 2.0,
                    math.hypot(xb - xa, zb - za) + 4.0, 1.2, 1.2, pitch=math.degrees(math.atan2(zb - za, xb - xa)))


def pergola(f, lx, ly, z0, yaw, w, d):
    """A slatted pergola on its own stone deck (deck top at z0 + 5): black posts and beams, steel slats, festoon
    lights under the slats. Local +x is w."""
    pf = f.sub(lx, ly, yaw, z0)
    pf.box("perg_deck", "pavers_light", 0.0, 0.0, -80.0, 5.0, w + 160.0, d + 160.0)
    for px in (-1.0, 1.0):
        for py in (-1.0, 1.0):
            pf.box("perg_post", "black", px * (w / 2.0 - 8.0), py * (d / 2.0 - 8.0), 5.0, 305.0, 12.0, 12.0)
    for py in (-1.0, 1.0):
        pf.box("perg_beam", "black", 0.0, py * (d / 2.0 - 8.0), 305.0, 319.0, w, 10.0)
    for px in (-1.0, 1.0):                     # end beams the festoon wires tie into
        pf.box("perg_beam", "black", px * (w / 2.0 - 8.0), 0.0, 292.0, 305.0, 10.0, d)
    n = max(2, int(w / 30.0))
    for i in range(n):
        pf.box("perg_slat", "steel", -w / 2.0 + (i + 0.5) * w / n, 0.0, 319.0, 324.0, 12.0, d)
    string_lights(pf, -w / 2.0 + 8.0, w / 2.0 - 8.0, 0.0, 292.0, 3)
    bump("pergolas")


def bar_stool(f, lx, ly, z0):
    """A backless bar stool on a disc foot, facing local -x (the counter)."""
    f.cyl("stool_base", "black", lx, ly, z0, z0 + 3.0, 21.0)
    f.cyl("stool_stem", "steel", lx, ly, z0 + 3.0, z0 + 72.0, 3.0)
    f.cyl("stool_ring", "steel", lx, ly, z0 + 28.0, z0 + 31.0, 17.0)
    f.cyl("stool_seat", "linen_navy", lx, ly, z0 + 72.0, z0 + 81.0, 20.0)
    bump("bar stools")


def cafe_kiosk(f, lx, ly, z0, yaw, name, rng):
    """The plaza cafe/bar kiosk facing local +x: a stone terrace, a black-marble counter with a marble top and brass
    foot rail, five stools, a back bar with three lit shelves of bottles against a dark panel, glass side screens,
    a black canopy on four posts with pendants under a lit soffit, and the name on a board over the canopy."""
    kf = f.sub(lx, ly, yaw, z0)
    kf.box("kiosk_deck", "pavers_light", 0.0, 0.0, -85.0, 6.0, 700.0, 900.0)
    kf.box("kiosk_backwall", "stone_white", -232.0, 0.0, 6.0, 366.0, 20.0, 680.0)
    kf.box("kiosk_backwallcap", "plinth_cap", -232.0, 0.0, 366.0, 376.0, 30.0, 700.0)
    kf.box("kiosk_backpanel", "dark_panel", -220.0, 0.0, 116.0, 306.0, 4.0, 620.0)
    kf.box("kiosk_backbar", "black", -185.0, 0.0, 6.0, 102.0, 56.0, 620.0)
    kf.box("kiosk_backtop", "table_top", -185.0, 0.0, 102.0, 108.0, 72.0, 640.0)
    for sz in (168.0, 214.0, 260.0):
        kf.box("kiosk_shelf", "glass", -198.0, 0.0, sz, sz + 3.0, 40.0, 600.0)
        kf.box("kiosk_shelfglow", "shelf_glow", -179.0, 0.0, sz - 4.0, sz, 4.0, 600.0)
        y = -280.0
        while y < 285.0:
            if rng.random() >= 0.12:
                hb = rng.uniform(24.0, 30.0)
                kf.cyl("kiosk_bottle", "bottle", -198.0 + rng.uniform(-3.0, 3.0), y, sz + 3.0, sz + 3.0 + hb, 3.6)
                kf.cyl("kiosk_bottle", "bottle", -198.0, y, sz + 3.0 + hb, sz + 11.0 + hb, 1.3)
                bump("bottles")
            y += 23.0
    kf.box("kiosk_counter", "black_marble", 60.0, 0.0, 6.0, 104.0, 72.0, 640.0)
    y = -300.0
    while y <= 300.0:
        kf.box("kiosk_flute", "brass", 97.5, y, 22.0, 96.0, 3.0, 5.0)
        y += 24.0
    kf.box("kiosk_countertop", "table_top", 52.0, 0.0, 104.0, 111.0, 112.0, 664.0)
    kf.box("kiosk_counterglow", "shelf_glow", 102.0, 0.0, 96.0, 101.0, 12.0, 620.0)
    kf.rod("kiosk_footrail", "brass", 128.0, 0.0, 30.0, 580.0, 3.0, roll=90.0)
    for y in (-240.0, 0.0, 240.0):
        kf.box("kiosk_railbracket", "brass", 112.0, y, 26.0, 34.0, 32.0, 4.0)
    for y in (-240.0, -120.0, 0.0, 120.0, 240.0):
        bar_stool(kf, 168.0, y, 6.0)
    kf.box("kiosk_menu", "black", 18.0, -210.0, 111.0, 176.0, 4.0, 120.0)
    for dz in (132.0, 148.0, 164.0):
        kf.box("kiosk_menuline", "sign_glow", 21.0, -210.0, dz, dz + 3.0, 2.0, 96.0)
    kf.box("kiosk_machine", "steel", -185.0, 215.0, 108.0, 146.0, 44.0, 64.0)
    kf.box("kiosk_machineknob", "black", -160.0, 215.0, 124.0, 132.0, 6.0, 12.0)
    for y in (-90.0, -45.0, 0.0, 45.0):
        kf.cyl("kiosk_cup", "furn_white", 78.0, y, 111.0, 119.0, 4.5)
    for sy in (-1.0, 1.0):
        kf.box("kiosk_sideglass", "glass", -20.0, sy * 325.0, 96.0, 252.0, 440.0, 3.0)
        kf.box("kiosk_siderail", "steel", -20.0, sy * 325.0, 88.0, 96.0, 450.0, 6.0)
        kf.box("kiosk_siderail", "steel", -20.0, sy * 325.0, 252.0, 258.0, 450.0, 6.0)
    for px in (-200.0, 205.0):
        for py in (-325.0, 325.0):
            kf.box("kiosk_post", "black", px, py, 6.0, 330.0, 12.0, 12.0)
    kf.box("kiosk_canopy", "black", 0.0, 0.0, 330.0, 344.0, 540.0, 730.0)
    kf.box("kiosk_soffit", "soffit_glow", 0.0, 0.0, 325.0, 330.0, 500.0, 690.0)
    kf.box("kiosk_fascia", "brass", 266.0, 0.0, 318.0, 344.0, 6.0, 730.0)
    kf.box("kiosk_fascia", "brass", -266.0, 0.0, 318.0, 344.0, 6.0, 730.0)
    for sy in (-1.0, 1.0):
        kf.box("kiosk_fascia", "brass", 0.0, sy * 361.0, 318.0, 344.0, 540.0, 6.0)
    for py in (-150.0, 150.0):
        kf.box("kiosk_signpost", "black", 170.0, py, 344.0, 386.0, 10.0, 10.0)
    kf.box("kiosk_sign", "black", 170.0, 0.0, 376.0, 430.0, 8.0, 560.0)
    kf.text("kiosk_name", name, 176.0, 0.0, 403.0, 36.0, (255, 214, 170))
    for y in (-200.0, 0.0, 200.0):
        kf.box("kiosk_pendantcord", "black", 40.0, y, 252.0, 325.0, 2.0, 2.0)
        kf.cyl("kiosk_pendant", "brass", 40.0, y, 232.0, 254.0, 15.0)
        kf.ell("kiosk_pendantbulb", "bulb", 40.0, y, 226.0, 6.0, 6.0, 6.0)
    kf.light("kiosk_light", 40.0, 0.0, 250.0, 900.0, 1300.0, (255, 214, 170))
    bump("plaza kiosks")


def lounge_cluster(f, lx, ly, deck_top, yaw, rng):
    """An outdoor lounge on a rug: a sofa facing local +x, two armchair sofas facing in, a coffee table with a vase,
    a side table and a floor lamp. deck_top is the deck surface in f's z."""
    cf = f.sub(lx, ly, yaw, deck_top)
    mk = rng.choice(SOFA)
    cf.box("lounge_rug", rng.choice(("linen_navy", "linen_sage", "linen_chalk")), 0.0, 0.0, 0.5, 2.0, 380.0, 420.0)
    sofa(cf, -135.0, 0.0, 0.0, 0.0, mk, 230.0)
    other = rng.choice([m for m in SOFA if m != mk])
    for sy in (-1.0, 1.0):
        sofa(cf, 150.0, sy * 165.0, 0.0, -90.0 * sy, other, 95.0)
    cf.box("lounge_tabletop", "table_top", 10.0, 0.0, 36.0, 42.0, 70.0, 130.0)
    cf.box("lounge_tablebase", "black", 10.0, 0.0, 2.0, 36.0, 50.0, 95.0)
    cf.ell("lounge_vase", "art_teal", 10.0, 25.0, 58.0, 8.0, 8.0, 16.0)
    cf.cyl("lounge_stem", "black", -135.0, 165.0, 2.0, 52.0, 3.0)
    cf.cyl("lounge_sidetable", "table_top", -135.0, 165.0, 52.0, 56.0, 26.0)
    floor_lamp(cf, -150.0, -170.0, 2.0)
    bump("lounge clusters")


def fire_lounge(f, lx, ly, z0, yaw, rng):
    """A fire lounge on its own stone deck: a stone fire bowl with glowing coals and logs, a sofa and two armchairs
    facing it, stone stools opposite, and a warm light over the coals."""
    ff = f.sub(lx, ly, yaw, z0)
    ff.box("fire_deck", "pavers_light", 0.0, 0.0, -80.0, 5.0, 720.0, 720.0)
    ff.cyl("fire_bowl", "stone_white", 0.0, 0.0, 5.0, 53.0, 95.0)
    ff.cyl("fire_coals", "bulb", 0.0, 0.0, 49.0, 55.0, 70.0)
    for k in range(3):
        ff.rod("fire_log", "bark", 0.0, 0.0, 62.0, 95.0, 6.0, yaw=k * 60.0 + 15.0, pitch=90.0)
    mk = rng.choice(SOFA)
    sofa(ff, -185.0, 0.0, 5.0, 0.0, mk, 210.0)
    other = rng.choice([m for m in SOFA if m != mk])
    for sy in (-1.0, 1.0):
        sofa(ff, 0.0, sy * 185.0, 5.0, -90.0 * sy, other, 95.0)
    for y in (-70.0, 70.0):
        ff.box("fire_stool", "stone_white", 185.0, y, 5.0, 50.0, 55.0, 55.0)
        ff.box("fire_stoolcap", "plinth_cap", 185.0, y, 50.0, 56.0, 62.0, 62.0)
    ff.light("fire_light", 0.0, 0.0, 150.0, 700.0, 900.0, (255, 170, 110))
    bump("fire lounges")


def bistro_cluster(f, lx, ly, z0, rng):
    """Two umbrella bistro tables with chairs on a square stone deck, axis-aligned to the block."""
    cf = f.sub(lx, ly, 0.0, z0)
    cf.box("bistro_deck", "pavers_light", 0.0, 0.0, -80.0, 5.0, 760.0, 760.0)
    for dx, dy in ((-170.0, -170.0), (170.0, 170.0)):
        bistro_set(cf, rng, dx, dy, 5.0, umbrella=rng.choice(("umbrella", "awning_navy", "awning_sage")), chairs=3)
    for dx, dy in ((-320.0, 320.0), (320.0, -320.0)):
        topiary(cf, dx, dy, 5.0, rng.randrange(3), 1.1)
    bump("bistro clusters")


def add_hangout_plaza(b, clear, rng, f, block, name):
    """Job 309's hangout layer on the park block frame f (oz 0 at the block centre): the cafe kiosk in the (+,+) lawn,
    the pergola lounge in (-,+), the fire lounge in (-,-), bistro clusters with umbrella tables in the four inner lawn
    corners, and lamp posts by the outer pads. Each pad's ground is sampled over its deck first (a deck that would
    bury or float more than 120 cm across is skipped), then spot-checked and claimed whole before it is built."""
    built = []

    def pad_z(lx, ly, w, d, yaw, hx, hy, h, what):
        wx, wy = f.world(lx, ly)
        gs = sample_ground(clear, wx, wy, w, d, yaw, n=3)
        if gs is None:
            log(f"skip {what}: no ground under the pad")
            return None
        if gs[1] - gs[0] > 120.0:
            log(f"skip {what}: ground varies {gs[1] - gs[0]:.0f} cm under the pad")
            return None
        return spot_ok(clear, f, lx, ly, hx, hy, h, what)

    def facing_centre(lx, ly):
        return math.degrees(math.atan2(-ly, -lx))

    lx, ly = 2750.0, 2750.0
    z = pad_z(lx, ly, 700.0, 900.0, facing_centre(lx, ly), 480.0, 480.0, 440.0, f"plaza kiosk {block}")
    if z is not None:
        cafe_kiosk(f, lx, ly, z, facing_centre(lx, ly), name, rng)
        built.append("cafe kiosk")
    lx, ly = -2850.0, 2850.0
    z = pad_z(lx, ly, 960.0, 760.0, facing_centre(lx, ly), 500.0, 500.0, 340.0, f"plaza pergola lounge {block}")
    if z is not None:
        pergola(f, lx, ly, z, facing_centre(lx, ly), 800.0, 600.0)
        lounge_cluster(f, lx, ly, z + 5.0, facing_centre(lx, ly), rng)
        built.append("pergola lounge")
    lx, ly = -2850.0, -2850.0
    z = pad_z(lx, ly, 720.0, 720.0, facing_centre(lx, ly), 480.0, 480.0, 170.0, f"plaza fire lounge {block}")
    if z is not None:
        fire_lounge(f, lx, ly, z, facing_centre(lx, ly), rng)
        built.append("fire lounge")
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            lx, ly = sx * 1850.0, sy * 1850.0
            z = pad_z(lx, ly, 760.0, 760.0, 0.0, 400.0, 400.0, 280.0, f"plaza bistro tables {block}")
            if z is not None:
                bistro_cluster(f, lx, ly, z, rng)
                built.append("bistro tables")
    for lx, ly in ((2750.0, 1850.0), (-2750.0, 1850.0), (-2750.0, -1850.0), (2750.0, -1850.0)):
        lamp_at(b, clear, f, lx, ly, block)
    for piece in ("cafe kiosk", "pergola lounge", "fire lounge"):
        if piece not in built:
            SKIPPED.append(f"{piece} on {block}")
    if built:
        bump("hangout places", len(built))
    log(f"  hangout pads on {block}: {', '.join(built) or 'none clear'}")


def build_parking(b, clear, rng, block, name=None):
    """Job 309: no garage. The parking block gets the park builder with its hangout layer (see build_park)."""
    return build_park(b, clear, rng, block, hangout=True, plaza_name=name or "West Plaza Cafe")


# ------------------------------------------------------------------ uses per block, run
THEME_TEXT_MIN = {"small_theater": 2}     # the theme text asks for "two small theaters"
TIE_FIRST = ("park",)                     # "lots of trees and public art": a tied remainder goes to a park first


def assign_uses(blocks):
    """Whole blocks per use from THEMES (each use with a share above zero gets one at least, the two theatres the
    theme names get two; the rest by largest remainder, parks first on a tie), placed by a fixed seed so a re-run
    gives the same district."""
    mix = DP.THEMES[THEME]
    n = len(blocks)
    exact = {k: v * n for k, v in mix.items() if v > 0}
    counts = {k: max(THEME_TEXT_MIN.get(k, 1), int(math.floor(x))) for k, x in exact.items()}
    while sum(counts.values()) > n:
        k = max((k for k in counts if counts[k] > THEME_TEXT_MIN.get(k, 1)), key=lambda k: counts[k] - exact[k])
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
    theatre_n = 0
    for block in blocks:
        use = uses[block]
        rng = random.Random(OP.seed(block))
        local = Batch()
        studios = list(names["studio"])
        rng.shuffle(studios)
        try:
            if use == "gallery":
                ok = build_gallery(local, clear, rng, block, names["gallery"].pop(), studios)
            elif use == "showroom":
                ok = build_showroom(local, clear, rng, block, names["showroom"].pop(), studios)
            elif use == "market_hall":
                ok = build_market(local, clear, rng, block, names["market"].pop(), studios)
            elif use == "classrooms":
                ok = build_classrooms(local, clear, rng, block, names["school"].pop(), studios)
            elif use == "small_theater":
                ok = build_theater(local, clear, rng, block, names["theater"].pop(), names["show"].pop(),
                                   theatre_n % 2 == 1, studios)
                theatre_n += 1
            elif use == "cafe_row":
                ok = build_cafe_row(local, clear, rng, block, names["cafe"], studios)
            elif use == "park":
                ok = build_park(local, clear, rng, block)
            elif use == "parking":
                plaza_name = names["plaza"].pop() if names["plaza"] else None
                ok = build_parking(local, clear, rng, block, plaza_name)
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
