"""pass_r3_resort (job 458): photoreal pass on r3_resort.py (job 198), by a different AI family from its
author (SubQ Savant), edits that script in place. Same prefix rsrx_, same folder City/Ring3/Resort.

SWARM.md, "Detail and props (94-111)" rule that binds this job, word for word:
"These edit the named script in place (same prefix, same folder): real meshes instead of engine cubes, real
thickness and materials, lit glass, no browns, no people. Keep what it places where it places it unless something is
plainly wrong; log any move."

Dec 13 photoreal pass (job 458 `pass_r3_resort`). What changed, all with the old built piece kept as fallback
when its real mesh is missing at run time:
- Cars are the city traffic kit's real sedan meshes (shaped body, glasshouse, black trim, ring tyres with
  recessed rims, plates) with lit lamps, instead of stacked engine boxes.
- Palms are the real SM_ext_palm mesh scaled to each palm's height (pivot at the base, bounds read when it
  loads), instead of a segmented trunk with plank fronds; the fallback fronds are narrower and thinner.
- Shade-tree crowns, topiary balls and planter shrubs are the street-life kit's crossed leaf-card meshes
  (SM_Lifex_LeafA/B) instead of smooth ellipsoids; cone topiary gets a leaf-card shell over a smaller core.
  Trees also get a root flare.
- Benches are out_park's ParkX slat and steel-bar meshes in pale composite slats (no timber, no browns);
  bistro chairs are SM_f9_side_chair and bar stools SM_f9_stool_back, both real kit meshes.
- Bar shelves are continuous dark shelves with real CEO bottle meshes (dark-glass body and neck as fallback)
  and real wine/rocks glasses on the counters, instead of glowing amber/cyan cylinders on pads. Cafe tables
  get cups, saucers and a candle under the umbrella.
- Windows get a glazing sheet in front of the lit pane (hotel front, side/back runs, villa and beach-club
  upper floors) and lobby glass gets a transom bar; glass panes no longer cast shadows.
- The fountain basin is a ring of stone segments, so its water shows (a solid rim cylinder hid it).
  Symmetrically, topiary planters and planter beds are now walled rings round visible soil (the soil used
  to be buried inside the solid planter box).
- Loungers gain side rails and a head pillow; cabanas gain a hanging pendant bulb; market umbrellas gain a
  hub cone over their panel centres; the path lamp gains a base plate and collar; the two pool bars gain a
  brass foot rail, the three big glass doors gain a centre stile, and the beach-club fire pit glows warm
  with flame ellipsoids (it used the white water-jet material).
Fixed, each logged in the run log where it bites:
- Palm uplights and their point light ignored the palm's base height z0 (buried under decks on the lagoon
  frames): both now stand at z0.
- The lagoon deck's two inlay strips crossed at the centre with coplanar overlapping tops (they flickered):
  the crosswise strip is now two segments butting the lengthwise one.
- The cabana bar's bottles stood inside its back panel box: the shelf now runs in front of the panel face
  and the bottles stand on it.
- The beach-club pool's glass edge was an 8 cm strip halfway up the stone rim: it is now a full-height
  glass panel on the rim's west face with the steel rail on top. Its water strip was centred half off the
  west edge of the deck (floating past the plinth): it now spans 20..840 cm in from that edge, between its
  two coping strips as they were written.
- The lagoon island's palms are planted on the island top (they floated 4 cm over it on the edge ring's
  height); real-mesh palms sit at their caller's ground height everywhere.
Nothing else moved: every other piece is placed exactly where it was, and the layout's random draws are
unchanged (the real palm keeps the fallback's draws; the leaf-card tree keeps the ellipsoid's draws).

Everything below is r3_resort.py's own docstring, kept word for word.

r3_resort: The Lagoon Resort, ring 3 southwest (job 198 of the office swarm).

SWARM.md job table, row 198, word for word:
"| 198 | `r3_resort` | The Lagoon Resort: a huge lagoon pool with sand edges, resort hotels, cabana rows, a beach
club, villas | `rsrx_` | `City/Ring3/Resort` | 190 (PC order) | open |"

SWARM.md, "Ring 3: new districts (190-198, Dec 13)", word for word (the parts that bind this job):
"A third ring round ring 2, laid out in `outskirts_plan.py` (`COLS_RING3`, `ROWS_RING3`, `RING3_AVENUES`,
`RING3_CROSS_STREETS`, `DISTRICTS_RING3`) with themes in `district_plan.THEMES` and centres in `district_plan.DISTRICTS`.
Nobody has checked that the landscape reaches ring 3: where `clear.ground(x, y)` finds nothing, or only water, skip
that spot and log it (a district with nothing to stand on logs that and ends cleanly). Every other rule of 112-118
holds: follow the ground, plinths from the lowest ground, `SLOPE_*`, `EDGE_KEEP`, `outskirts_plan.seed(block)`,
additions only, no people, no real brands, invented names, no browns on facades."
"191-198 districts: build on `district_plan.theme_blocks("<theme>")` with the uses in `district_plan.THEMES["<theme>"]`,
the way `r2_oldtown.py` builds Old Town (read it first; same quality bar). Every other rule of 112-118 holds [...]
- **198 The Lagoon Resort (`resort`):** one huge lagoon pool with sand edges and palms across the `lagoon_pool` blocks,
resort hotels round it, cabana rows, a beach club, resort villas."

What it builds (label prefix rsrx_, folder City/Ring3/Resort; engine shapes and existing materials only, no new
assets). The blocks are district_plan.theme_blocks("resort"): E-K x S9-S10, fourteen 90 m blocks. Each block gets
one use from district_plan.THEMES["resort"] (whole blocks by share, every use at least one, placed with
outskirts_plan.seed), and is built by one of:
  lagoon_pool:  a huge lagoon pool on a paved deck: sand beach ring and stone coping round the water, a palm island
      in it, a swim-up bar, water jets, underwater lights, palms, loungers and umbrellas on the sand.
  resort_hotel: a resort hotel: a tall central wing and two lower wings on a lit lobby podium, balcony bands with
      glass rails, white fins, lit/dim room windows, a rooftop pool club with a bar and cabanas, a porte-cochere,
      a fountain court, palms and cars.
  cabana_row:   a long pool flanked by two rows of cabanas, with loungers and umbrellas between them, a pool bar
      pavilion, festoon lights, palms and daybeds.
  beach_club:   a beach club: a water edge with a sand beach, a big pool with a glass infinity edge, a two-storey
      glass clubhouse with a lit bar, a terrace pergola, cabanas, a fire lounge, a DJ riser and palms.
  resort_villas: six walled garden villas, each a two-storey glass-fronted house with its own pool, loungers, palm,
      bistro table and outdoor shower, round a reflecting pool.
  parking:      a planted multi-deck garage in the block, wrapped with lit shopfronts and topped with a rooftop
      garden lounge, a valet canopy and palms.
Every block also gets its 15 m band to the block line paved to job 190's sidewalk, with palms and trees, planter
beds, benches, path lights and bollard lights. Every resort building, pool and garden gets an invented name
(lit TextRender signs).

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with rsrx_, and nothing else. It never
  moves, hides or deletes anything it did not make. Its "Removes" is nothing.
- Every site is checked with city_clear.Clearance before anything is placed (footprint, plinth rim and full
  height) and claimed after. A spot with no ground (ring 3 is not checked), with water, or steeper than
  OP.SLOPE_BUILD is skipped and logged.
- Every building sits on a stone plinth from under the lowest ground of its footprint to a base above the highest,
  so nothing floats or sinks; small parts stand on the plinth or on ground traced under them.
- Buildings stay EDGE_KEEP inside the block line; band pieces stay LINE_KEEP inside it. Band paving runs to
  PAVE_KEEP inside the line, meeting job 190's sidewalk with no bare strip.
- A block whose builder fails is logged with its traceback and its partial pieces are dropped.
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part, mesh and material).

Run in the live editor (PC session only, after job 190 ring3_roads):
    py "Scripts/r3_resort.py"
Log: r3_resort.txt next to this script.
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

P = "rsrx_"
FOLDER = "City/Ring3/Resort"
THEME = "resort"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
TR = "/Game/City/Traffic/"
RB = "/Game/City/RealBuildings/"
PL = "/Game/City/Plazas/"
RO = "/Game/City/Rooftops/"
SG = "/Game/City/Signage/"
PB = "/Game/Bay/ParkDetail/"

# Existing materials only, first choice first. A key with no loadable path stops the run before anything is destroyed.
MATS = {
    "stone_white": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "stone_light": [SF + "MI_SF_StoneLight", SF + "MI_SF_PaleStone"],
    "stone": [SF + "MI_SF_Stone", PL + "M_PLZ_Stone"],
    "stone_trim": [PL + "M_PLZ_White", SF + "MI_SF_PaleStone"],
    "render": [RB + "M_RBT_Render", SF + "MI_SF_StoneLight"],
    "limestone": [RB + "M_RBT_Limestone", SF + "MI_SF_Stone"],
    "plinth": [PL + "M_PLZ_Stone", SF + "MI_SF_Stone"],
    "plinth_cap": [RB + "M_RB_PathGranite", PL + "M_PLZ_Stone"],
    "marble": [PL + "M_PLZ_White", SF + "MI_SF_PaleStone"],
    "black_marble": ["/Game/Materials/Exterior/M_Ext_BlackMarble", SF + "MI_SF_BlackStone"],
    "concrete": [PL + "M_PLZ_Concrete", RO + "M_Roof_Concrete"],
    "window_lit": [SF + "MI_SF_Panel_upper", "/Game/City/Shops/M_SHOP_WarmGlass"],
    "window_dim": [SF + "MI_SF_DimCurtain", SF + "MI_SF_DimBlinds"],
    "window_dark": [RO + "M_Roof_Glass", SF + "MI_SF_GlassUpper"],
    "glass": [SF + "MI_SF_Glass"],
    "glass_teal": ["/Game/Bay/MI_Bay_GlassTeal", SF + "MI_SF_Glass"],
    "int_lobby": [SF + "MI_SF_Panel_upper", SF + "MI_SF_IntCream"],
    "int_bar": [SF + "MI_SF_Panel_restaurant", SF + "MI_SF_Panel_cafe"],
    "int_spa": [SF + "MI_SF_IntCream", SF + "MI_SF_Panel_boutique"],
    "interior_floor": [RB + "M_RB_PathGranite", SF + "MI_SF_Paving"],
    "soffit_glow": ["/Game/Materials/Exterior/M_Ext_WarmDownlight", RB + "M_RB_DownlightDim"],
    "crown_glow": [SG + "M_SGN_GlowWhite", RB + "M_RB_DownlightDim"],
    "cool_glow": [SG + "M_SGN_GlowCool", SG + "M_SGN_GlowWhite"],
    "warm_glow": [SG + "M_SGN_GlowWarm", RB + "M_RB_Lantern"],
    "lantern": [RB + "M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "wire": [LX + "M_Lifex_Wire", SF + "MI_SF_BlackMetal"],
    "aviation": [RO + "M_Roof_RedLight"],
    "mullion": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "mullion_light": [RB + "M_RB_LightMetal", LX + "M_Lifex_BrushedSteel"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "roof_dark": [RO + "M_Roof_Black", RO + "M_Roof_DarkMetal"],
    "roof_metal": [RO + "M_Roof_Metal", RB + "M_RB_LightMetal"],
    "grille": ["/Game/Materials/Tower/M_Roof_Grille", RO + "M_Roof_Metal"],
    "awning_cream": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "awning_teal": [LX + "M_Lifex_AwningTeal", SF + "MI_SF_AwningGreen"],
    "umbrella": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "pavers": [LX + "M_Lifex_PaverField", RB + "M_RB_Pavers"],
    "pavers_light": [PB + "MI_ParkX_Pave", LX + "M_Lifex_PaverField"],
    "pavers_inlay": [LX + "M_Lifex_PaverInlay", RB + "M_RB_Pavers"],
    "pavers_band": [LX + "M_Lifex_PaverBand", LX + "M_Lifex_PaverBorder"],
    "lawn": [PB + "MI_ParkX_Grass", "/Game/Bay/MI_Bay_Lawn"],
    "leaf": [PB + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": [PB + "MI_ParkX_Leaf_lime", PB + "MI_ParkX_Leaf_plane"],
    "box_leaf": [PB + "MI_ParkX_Leaf_shrub_a", PB + "M_ParkX_HedgeCore"],
    "bark": [LX + "MI_Lifex_BarkDark", PB + "MI_ParkX_BarkDark"],
    "palm_bark": ["/Game/Materials/Exterior/M_Ext_PalmBark", LX + "MI_Lifex_BarkDark"],
    "palm_ring": [LX + "MI_Lifex_BarkDark", "/Game/Materials/Exterior/M_Ext_PalmBark"],
    "frond": [LX + "M_Lifex_LeafA", LX + "M_Lifex_LeafB"],
    "uplight": [LX + "M_Lifex_UplightLens", SG + "M_SGN_GlowWarm"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", PL + "M_PLZ_Soil"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "bench_metal": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "chair": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "white": [PL + "M_PLZ_White", SF + "MI_SF_PaleStone"],
    "cushion": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "water": [PL + "M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "pool_water": [PL + "M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "pool_floor": [PL + "M_PLZ_White", SF + "MI_SF_PaleStone"],
    "sand": ["/Game/Bay/M_Bay_Sand", SF + "MI_SF_Sand"],
    "jet": [PL + "M_PLZ_Jet"],
    "paint_nero": [TR + "M_Traf_Paint_nero"],
    "paint_perla": [TR + "M_Traf_Paint_perla"],
    "paint_argento": [TR + "M_Traf_Paint_argento"],
    "paint_notte": [TR + "M_Traf_Paint_notte"],
    "paint_sand": [TR + "M_Traf_Paint_sand"],
    "car_glass": [TR + "M_Traf_Glass"],
    "tyre": [TR + "M_Traf_Tyre"],
    "rim": [TR + "M_Traf_Rim_lux", TR + "M_Traf_Chrome"],
    "head_lamp": [TR + "M_Traf_Head"],
    "tail_lamp": [TR + "M_Traf_Tail"],
    "car_trim": [TR + "M_Traf_Trim"],
    "rim_std": [TR + "M_Traf_Rim_std"],
    "plate": [TR + "M_Traf_Plate"],
    "leaf_card": [LX + "MI_Lifex_Leaf_s1", LX + "MI_Lifex_Leaf_s0", LX + "MI_Lifex_Leaf_s2"],
    "bench_slat": [PB + "M_ParkX_BenchSlat", LX + "M_Lifex_BrushedSteel"],
    "bottle": [SF + "MI_SF_Bottle", LX + "M_Lifex_Black"],
    "candle": [LX + "M_Lifex_Candle", LX + "M_Lifex_BulbWarm"],
}

# Invented names only (never a real business). Signs take them in order, per run.
NAMES = {
    "hotel": ["The Meridian Lagoon", "Coral Vale Resort", "The Saltmere", "Azure Palms", "The Tidewater",
              "Lumen Cove", "Sereia Bay Resort", "The Halcyon Lagoon", "Palma Blanca", "The Cobalt Shore"],
    "club": ["The Blue Lantern", "Sirena Beach Club", "The Pearl Tide", "Cove Nine", "The Lantern Shoal"],
    "bar": ["The Wet Edge", "Salt & Static", "The Pearl Dive", "Low Tide Lounge", "The Drift Bar", "Paloma Poolside"],
    "villa": ["Villa Alba", "Villa Nerissa", "Villa Marisol", "Villa Cielo", "Villa Ondine", "Villa Serena"],
    "garden": ["The Palm Court", "Cove Nine Cabanas", "The Frond Walk", "Lagoon Terrace"],
    "shop": ["The Lagoon Shop", "Coral & Co.", "The Palm Bazaar", "Saltwater Goods", "The Shell Room",
             "Tide & Pearl"],
}
NAME_STEMS = ["Marbeck", "Rosmund", "Haverly", "Deverell", "Brackwell", "Elsmere", "Garrow", "Ivesby", "Jessamy",
              "Lorimer", "Merrow", "Nettlefold", "Oakhurst", "Quenby", "Talmadge", "Wendle", "Ashdown", "Carrick",
              "Dunmore", "Fairleigh", "Halvering", "Pellow", "Seveland", "Tamsin", "Ulvane", "Vossberg", "Westerly"]
NAME_PATTERNS = {
    "hotel": ["Hotel {s}", "The {s} House", "Maison {s}", "{s} Lagoon Resort"],
    "club": ["The {s} Club", "{s} Beach House", "Club {s}"],
    "bar": ["The {s} Bar", "{s} & {t}", "The {s} Room"],
    "villa": ["Villa {s}", "{s} Villa"],
    "garden": ["The {s} Garden", "{s} Court"],
    "shop": ["{s} & {t}", "{s} Boutique", "The {s} Shop"],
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

# Real kit meshes for the photoreal pass (each loaded before anything is destroyed; the old built piece
# stays as the fallback when a mesh is missing). Paths verified under unreal/Content/ on this branch.
MESH_PATHS = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",          # pivot at the base, ~9.5 m tall at scale 1
    "leaf_a": LX + "SM_Lifex_LeafA",                      # crossed leaf cards, ~100 cm across at scale 1
    "leaf_b": LX + "SM_Lifex_LeafB",
    "slat_seat": PB + "SM_ParkX_SlatSeat",                # out_park.py's bench meshes
    "slat_back": PB + "SM_ParkX_SlatBack",
    "bar": PB + "SM_ParkX_Bar",                           # 100 cm chamfered steel bar, scaled per piece
    "chair": "/Game/FurnitureHQ/bsl_floor9/SM_f9_side_chair",      # faces +x at yaw 0, pivot at the floor
    "stool": "/Game/FurnitureHQ/bsl_floor9/SM_f9_stool_back",      # faces +x at yaw 0, pivot at the floor
    "bottle_wine": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_bottle_wine",        # pivot at its base
    "bottle_gin": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_bottle_gin",
    "bottle_champagne": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_bottle_champagne",
    "glass_wine": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_glass_wine",
    "glass_rocks": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_glass_rocks",
}
CAR_PARTS = {           # the city traffic kit's sedan (r2_oldtown's pass uses the same kit)
    "body": TR + "SM_Traf_Body_sedan",
    "glass": TR + "SM_Traf_Glass_sedan",
    "trim": TR + "SM_Traf_Trim_sedan",
    "tyre": TR + "SM_Traf_Tyre_std",
    "rim": TR + "SM_Traf_Rim_std",
}
REAL = {}               # mesh key -> True, only the ones that exist
CARM = {}               # car part key -> mesh path (empty: the box car)
TREEM = {}              # leaf card key -> mesh path (empty: ellipsoid crowns)
PALM_H = [950.0]        # SM_ext_palm height at scale 1 (from its bounds when it loads)

RIM = 150.0            # a plinth runs this far past its footprint on every side (cm)
Z_STEP = 20.0          # a plinth top sits this far above the highest ground under it (cm)
PLINTH_BELOW = 100.0   # a plinth starts this far under the lowest ground, so nothing floats (cm)
LINE_KEEP = 60.0       # band pieces stay this far inside the block line (job 190's base course ends on the line)
PAVE_KEEP = 3.0        # the band paving's outer edge stays this far inside the block line

INNER = 6000.0         # the block's buildable square: 90 m less EDGE_KEEP each side
HALF = INNER / 2.0
PAVE_LINE = HALF + OP.EDGE_KEEP - PAVE_KEEP - 2.0   # band paving edge: its tiles overrun their cell by 2 cm

FH = 330.0             # resort hotel storey
GF = 470.0             # resort hotel ground storey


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


def load_real_meshes():
    """The photoreal kit meshes that exist (loaded before anything is destroyed, like the materials).
    A missing mesh is logged once here and its builder falls back to the old built piece. The car kit is
    all-or-nothing (a half-meshed car reads worse than the box car); one leaf card type is enough for both."""
    for key, path in MESH_PATHS.items():
        if not eal.does_asset_exist(path):
            log(f"  note: real mesh {key} missing ({path}): built piece used instead")
            continue
        REAL[key] = True
        if key == "palm":
            sm = unreal.load_asset(path)
            try:
                bb = sm.get_bounding_box()
                PALM_H[0] = max(bb.max.z - bb.min.z, 1.0)
            except Exception as e:  # noqa: BLE001
                log(f"  note: palm bounds not read ({e}); assuming {PALM_H[0]:.0f} cm")
    for key, path in CAR_PARTS.items():
        if not eal.does_asset_exist(path):
            log(f"  note: car part {key} missing ({path}): the box car is used")
            CARM.clear()
            break
        CARM[key] = path
    for key, src in (("leafA", "leaf_a"), ("leafB", "leaf_b")):
        if src in REAL:
            TREEM[key] = MESH_PATHS[src]
    if len(TREEM) == 1:                 # one card type is enough: use it for both
        TREEM["leafA"] = TREEM["leafB"] = next(iter(TREEM.values()))
    log(f"real meshes: {len(REAL)} of {len(MESH_PATHS)} loaded"
        + (f"; palm {PALM_H[0]:.0f} cm tall at scale 1" if "palm" in REAL else "")
        + f"; car kit {'loaded' if CARM else 'not loaded'}, tree leaf cards {len(TREEM)}/2")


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
    if mat is not None:      # None keeps the mesh's own slot materials (the real kit meshes)
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM, or PIE aborts
    base = mat.get_base_material() if mat is not None and hasattr(mat, "get_base_material") else None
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


NO_SHADOW = ("glow", "lit", "water", "jet", "bulb", "lantern", "wire", "sign", "uplight", "glass")  # keys that never cast shadows


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights that go with them.
    flush() makes one ISM actor per queue. A block builds into its own Batch, merged only if it succeeds."""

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

    def mesh(self, label, mesh, mk, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        """One instance of a real kit mesh (its own size/pivot, scale factors about that pivot)."""
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        if min(sx, sy, sz) < 0.01:
            return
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
            ism_actor(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      None if mk == "-" else M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


_USED_LABELS = set()


def uniq(label):
    """A label that is unique in the run (a re-run destroys all rsrx_ actors first, so per-run is enough)."""
    n, k = label, 2
    while n in _USED_LABELS:
        n = f"{label}_{k}"
        k += 1
    _USED_LABELS.add(n)
    return n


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

    def cone(self, label, mk, lx, ly, z0, z1, r, pitch=0.0):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, pitch)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def mesh(self, label, mesh, mk, lx, ly, zc, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        """An instance of a real kit mesh at a local spot, turned with the frame (the photoreal pass)."""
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


def lot_any(clear, block, sizes, h, what, slope=None, yaw=0.0):
    """find_lot on the block for the first of sizes (w, d) that fits, from biggest to smallest."""
    for w, d in sizes:
        s = find_lot(clear, block_spots(block, w, d), w, d, h, yaw, what, slope=slope)
        if s is not None:
            return s
    return None


def block_inner(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def block_spots(block, w, d):
    """Candidate site centres on a block: the middle first, then shifted while the footprint and rim stay inside the
    block's buildable square (ring 3 land is not graded, so an off-centre flat spot is worth trying). The limit uses
    the larger side on both axes, so a turned footprint also stays inside."""
    cx, cy = block_inner(block)
    lim = max(0.0, HALF - (max(w, d) / 2.0 + RIM) - 80.0)
    spots = [(cx, cy)]
    if lim > 60.0:
        for dx, dy in ((lim, 0.0), (-lim, 0.0), (0.0, lim), (0.0, -lim), (lim, lim), (lim, -lim), (-lim, lim),
                       (-lim, -lim)):
            spots.append((cx + dx, cy + dy))
    return spots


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
    """A shade tree: a flared tapering trunk, four limbs, and a layered crown. The crown is the street
    tree kit's crossed leaf-card meshes when they load (the photoreal pass), plain ellipsoids otherwise;
    the random draws are the same either way, so every tree stays where it was."""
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
            k = s / 50.0
            f.mesh("tree_crown", TREEM["leafA" if i % 2 else "leafB"], "leaf_card",
                   lx + dx, ly + dy, zc, yaw=a, sx=k, sy=k * rs / s, sz=k * 0.72)
        else:
            f.ell("tree_crown", leaf, lx + dx, ly + dy, zc, s, rs, s * 0.72, yaw=a)
    if TREEM:   # a second shell of cards for density, from its own stream: the layout's draws stay the same
        wx, wy = f.world(lx, ly)
        r2 = random.Random(int(abs(wx * 3.0 + wy * 7.0) + h * 100.0) % 1000003)
        for i in range(12):
            a = r2.uniform(0.0, 360.0)
            dx, dy = rel(0.0, 0.0, a, r2.uniform(0.1, 0.7) * crown, 0.0)
            zc = z0 + h * r2.uniform(0.55, 0.95)
            k = crown * r2.uniform(0.30, 0.50) / 50.0
            f.mesh("tree_crown", TREEM["leafA" if i % 2 else "leafB"], "leaf_card",
                   lx + dx, ly + dy, zc, yaw=a, sx=k, sy=k, sz=k * 0.8)
        k = crown * 0.55 / 50.0
        f.mesh("tree_crown", TREEM["leafA"], "leaf_card", lx, ly, z0 + h * 0.93, sx=k, sy=k, sz=k * 0.76)
    else:
        f.ell("tree_crown", leaf, lx, ly, z0 + h * 0.93, crown * 0.55, crown * 0.55, crown * 0.42)
    if grate:
        f.box("tree_grate", "dark_metal", lx, ly, -1.0, 1.5, 150.0, 150.0)
    bump("trees")


def palm(f, rng, lx, ly, z0, h, uplight=True, light=False):
    """A tall palm with an uplight at its foot: the real SM_ext_palm mesh scaled to h above the soil
    when it loads, else a slim ringed palm built here with a slight lean and drooping fronds. The real
    mesh keeps the fallback's random draws (only its turn differs), so every later piece stays put."""
    if "palm" in REAL:                 # pivot at the base; bounds height set the scale in load_real_meshes
        rng.uniform(-4.0, 4.0)         # the fallback's lean draw (the mesh stands straight)
        la = rng.uniform(0.0, 360.0)   # ...and its lean direction becomes the mesh's turn
        for k in range(14):            # the fallback's per-frond draws, consumed so the layout is unchanged
            rng.uniform(-8.0, 8.0)
            rng.uniform(320.0, 400.0)
            if k % 3 == 0:
                rng.uniform(-5.0, 30.0)
            else:
                rng.uniform(5.0, 30.0)
            rng.uniform(25.0, 40.0)
            rng.uniform(-12.0, 12.0)
        s = h / PALM_H[0]
        f.mesh("palm", MESH_PATHS["palm"], None, lx, ly, z0, yaw=la, sx=s, sy=s, sz=s)
        if uplight:
            f.cyl("palm_uplight", "uplight", lx, ly, z0 - 1.0, z0 + 4.0, 18.0)
            if light:
                f.light("palm_light", lx, ly, z0 + 120.0, 900.0, 900.0, (255, 214, 170))
        bump("palms real")
        bump("palms")
        return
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
        f.boxc("palm_frond", "frond", cx, cy, top + 40.0 + math.sin(math.radians(p)) * l1 / 2.0, l1, 34.0, 2.5,
               yaw=a, pitch=p, roll=rl)
        ex = math.cos(math.radians(p)) * l1
        ez = top + 40.0 + math.sin(math.radians(p)) * l1
        cx, cy = rel(x, y, a, ex + math.cos(math.radians(p2)) * l2 / 2.0, 0.0)
        f.boxc("palm_frond", "frond", cx, cy, ez + math.sin(math.radians(p2)) * l2 / 2.0, l2, 22.0, 2.5,
               yaw=a, pitch=p2, roll=rl)
    if uplight:   # at the palm's own base height (the pass fixes z0 being ignored here: buried on decks)
        f.cyl("palm_uplight", "uplight", lx, ly, z0 - 1.0, z0 + 4.0, 18.0)
        if light:
            f.light("palm_light", lx, ly, z0 + 120.0, 900.0, 900.0, (255, 214, 170))
    bump("palms")


def palm_at(b, clear, rng, f, lx, ly, h, what, light=False):
    """A palm on traced ground: the crown reach is checked clear, the trunk is claimed, then it is built."""
    wx, wy = f.world(lx, ly)
    z = clear.ground(wx, wy)
    if z is None:
        return None
    x0, x1, y0, y1 = rect_bounds(wx, wy, 900.0, 900.0, 0.0)
    if not clear.is_clear(x0, x1, y0, y1, z - 10.0, z + h + 100.0, margin=10.0, what=what):
        return None
    x0, x1, y0, y1 = rect_bounds(wx, wy, 260.0, 260.0, 0.0)
    clear.claim(x0, x1, y0, y1, z - 10.0, z + h + 100.0)
    palm(Frame(b, wx, wy, z, 0.0), rng, 0.0, 0.0, 0.0, h, uplight=True, light=light)
    return z


def tree_at(b, clear, rng, f, lx, ly, h, what):
    """A shade tree on traced ground: the crown reach is checked clear, the trunk is claimed, then it is built."""
    wx, wy = f.world(lx, ly)
    z = clear.ground(wx, wy)
    if z is None:
        return None
    x0, x1, y0, y1 = rect_bounds(wx, wy, 760.0, 760.0, 0.0)
    if not clear.is_clear(x0, x1, y0, y1, z - 10.0, z + h + 50.0, margin=10.0, what=what):
        return None
    x0, x1, y0, y1 = rect_bounds(wx, wy, 300.0, 300.0, 0.0)
    clear.claim(x0, x1, y0, y1, z - 10.0, z + h + 50.0)
    tree(Frame(b, wx, wy, z, 0.0), rng, 0.0, 0.0, 0.0, h)
    return z


def leaf_clump(f, lx, ly, zc, rx, ry, rz):
    """A leafy clump about 2*rx wide (the SM_Lifex_LeafA/B card clusters when they load, else a leaf
    ellipsoid). zc is its centre. The A/B choice and turn come from the spot, not the rng, so later
    pieces keep the draws they had before."""
    wx, wy = f.world(lx, ly)
    key = "leafA" if int(abs(wx * 3.0 + wy * 7.0)) % 2 else "leafB"
    if TREEM:
        f.mesh("leaf_clump", TREEM[key], "leaf_card", lx, ly, zc,
               yaw=(wx * 5.0 + wy * 11.0) % 360.0, sx=rx / 50.0, sy=ry / 50.0, sz=rz / 50.0)
        bump("leaf clumps real")
    else:
        f.ell("leaf_clump", "box_leaf", lx, ly, zc, rx, ry, rz)
        bump("leaf clumps fallback")


def topiary(f, lx, ly, z0, kind=0, size=1.0):
    """A carved stone planter (plinth base, walled body and lip round visible soil) with a clipped box
    topiary: a ball, a cone or a two-ball stack. Balls are leaf-card clusters when they load; the cone
    keeps a (smaller) leaf-textured core and gains a shell of clusters round its surface."""
    s = 80.0 * size
    f.box("planter_base", "planter", lx, ly, z0 - 2.0, z0 + 12.0, s + 16.0, s + 16.0)
    rect_ring(f, "planter_body", "planter", lx - s / 2.0, lx + s / 2.0, ly - s / 2.0, ly + s / 2.0,
              z0 + 12.0, z0 + 72.0 * size, 10.0)
    rect_ring(f, "planter_lip", "planter", lx - s / 2.0 - 6.0, lx + s / 2.0 + 6.0,
              ly - s / 2.0 - 6.0, ly + s / 2.0 + 6.0, z0 + 72.0 * size, z0 + 82.0 * size, 12.0)
    f.box("planter_soil", "soil", lx, ly, z0 + 72.0 * size, z0 + 78.0 * size, s - 12.0, s - 12.0)
    top = z0 + 80.0 * size
    if kind == 0:
        leaf_clump(f, lx, ly, top + 48.0 * size, 50.0 * size, 50.0 * size, 50.0 * size)
    elif kind == 1:
        if TREEM:
            f.cone("topiary_core", "box_leaf", lx, ly, top - 5.0, top + 150.0 * size, 36.0 * size)
            wx, wy = f.world(lx, ly)
            for i in range(10):                    # two staggered rings of clusters on the cone surface
                t = 0.25 if i < 5 else 0.65
                a = (i % 5) * 72.0 + (36.0 if i >= 5 else 0.0) + (wx + wy) % 360.0
                rr = 42.0 * size * (1.0 - t) * 0.82
                dx, dy = rel(0.0, 0.0, a, rr, 0.0)
                leaf_clump(f, lx + dx, ly + dy, top + t * 150.0 * size, 28.0 * size, 28.0 * size, 34.0 * size)
            leaf_clump(f, lx, ly, top + 138.0 * size, 24.0 * size, 24.0 * size, 28.0 * size)
        else:
            f.cone("topiary", "box_leaf", lx, ly, top - 5.0, top + 150.0 * size, 42.0 * size)
    else:
        f.cyl("topiary_stem", "bark", lx, ly, top - 5.0, top + 70.0 * size, 3.0)
        leaf_clump(f, lx, ly, top + 40.0 * size, 34.0 * size, 34.0 * size, 34.0 * size)
        leaf_clump(f, lx, ly, top + 115.0 * size, 26.0 * size, 26.0 * size, 26.0 * size)
    bump("topiaries")


def planter_bed(f, rng, lx, ly, z0, length, width, flowers="flower_white"):
    """A long low stone planter: four walls round visible soil (the pass replaces the solid box, whose
    top buried the soil), with clipped shrubs and a flower edge."""
    rect_ring(f, "bed_wall", "planter", lx - length / 2.0, lx + length / 2.0,
              ly - width / 2.0, ly + width / 2.0, z0 - 2.0, z0 + 45.0, 8.0)
    f.box("bed_soil", "soil", lx, ly, z0 + 36.0, z0 + 42.0, length - 16.0, width - 16.0)
    n = max(2, int(length / 70.0))
    for i in range(n):
        x = lx - length / 2.0 + 35.0 + (length - 70.0) * i / max(1, n - 1)
        leaf_clump(f, x, ly + rng.uniform(-8.0, 8.0), z0 + 72.0, 38.0, width * 0.36, 34.0)
        if i % 2 == 0:
            f.ell("bed_flower", flowers, x + 18.0, ly - width * 0.32, z0 + 50.0, 14.0, 12.0, 8.0)
    bump("planter beds")


def bench(f, lx, ly, z0, yaw):
    """A park bench, 1.8 m, facing local -x: pale-grey composite slats (out_park's real SM_ParkX slat
    and bar meshes) on black steel bar frames, else the old box slats in brushed steel. Seat top 46,
    back top 79, as before."""
    bf = f.sub(lx, ly, yaw, z0)
    if "slat_seat" in REAL and "slat_back" in REAL and "bar" in REAL:
        for k in range(4):                       # seat slats, 9 cm wide, 1.5 cm gaps, centred z 44
            bf.mesh("bench_slat", MESH_PATHS["slat_seat"], "bench_slat", -18.0 + k * 10.5, 0.0, 44.0)
        for zc in (64.0, 75.0):                  # back slats, mounted on the posts' front faces
            bf.mesh("bench_back", MESH_PATHS["slat_back"], "bench_slat", 19.5, 0.0, zc)
        bar = MESH_PATHS["bar"]                  # 100 cm chamfered steel bar, scaled per piece
        for sy in (-80.0, 80.0):
            bf.mesh("bench_frame", bar, "dark_metal", -20.0, sy, 22.0, sx=0.045, sy=0.05, sz=0.44)
            bf.mesh("bench_frame", bar, "dark_metal", 23.0, sy, 39.0, sx=0.045, sy=0.05, sz=0.78)
            bf.mesh("bench_frame", bar, "dark_metal", 1.5, sy, 42.0, sx=0.52, sy=0.045, sz=0.04)
        bf.mesh("bench_frame", bar, "dark_metal", 23.0, 0.0, 76.0, sx=0.04, sy=1.68, sz=0.04)
        bump("benches real")
    else:
        for k in range(3):
            bf.box("bench_slat", "bench_metal", -18.0 + k * 14.0, 0.0, 42.0, 46.0, 11.0, 180.0)
        for k in range(2):
            bf.box("bench_slat", "bench_metal", 22.0 + k * 2.0, 0.0, 58.0 + k * 16.0, 68.0 + k * 16.0, 3.0, 180.0)
        for sy in (-80.0, 80.0):
            bf.box("bench_frame", "black", 0.0, sy, 0.0, 46.0, 46.0, 6.0)
            bf.box("bench_frame", "black", 24.0, sy, 46.0, 86.0, 5.0, 6.0)
    bump("benches")


def lamp_post(f, lx, ly, z0, h=420.0, light=False):
    """A slim modern path light: a dark pole on a base plate, a lit head with a glowing underside."""
    f.box("lamp_plinth", "black", lx, ly, z0 - 2.0, z0 + 6.0, 36.0, 36.0)
    f.cyl("lamp_base", "black", lx, ly, z0 + 4.0, z0 + 16.0, 16.0)
    f.cyl("lamp_pole", "black", lx, ly, z0 + 12.0, z0 + h - 40.0, 5.5)
    f.cyl("lamp_collar", "dark_metal", lx, ly, z0 + h - 52.0, z0 + h - 40.0, 8.0)
    f.box("lamp_arm", "black", lx + 18.0, ly, z0 + h - 44.0, z0 + h - 36.0, 46.0, 10.0)
    f.box("lamp_head", "dark_metal", lx + 36.0, ly, z0 + h - 46.0, z0 + h - 34.0, 34.0, 16.0)
    f.box("lamp_glow", "soffit_glow", lx + 36.0, ly, z0 + h - 47.4, z0 + h - 46.0, 30.0, 12.0)
    if light:
        f.light("path_light", lx, ly, z0 + h - 60.0, 420.0, 700.0, (255, 210, 160))
    bump("lamps")


def bollard(f, lx, ly, z0):
    """A black path bollard with a glowing head band."""
    f.cyl("bollard", "black", lx, ly, z0 - 1.0, z0 + 70.0, 9.0)
    f.cyl("bollard_glow", "bulb_warm", lx, ly, z0 + 70.0, z0 + 84.0, 9.0)
    f.cyl("bollard_cap", "black", lx, ly, z0 + 84.0, z0 + 90.0, 10.0)
    bump("bollards")


def umbrella(f, lx, ly, z0, mk="umbrella"):
    """A market umbrella: a steel pole and four sloping fabric panels with a finial."""
    f.cyl("umb_pole", "steel", lx, ly, z0, z0 + 250.0, 2.5)
    for k in range(4):
        a = k * 90.0
        cx, cy = rel(lx, ly, a, 62.0, 0.0)
        f.boxc("umb_panel", mk, cx, cy, z0 + 232.0, 130.0, 100.0, 2.0, yaw=a, pitch=-16.0)
    f.cone("umb_hub", mk, lx, ly, z0 + 240.0, z0 + 258.0, 16.0)
    f.cyl("umb_finial", "steel", lx, ly, z0 + 248.0, z0 + 262.0, 4.0)
    bump("umbrellas")


def lounger(f, lx, ly, z0, yaw, cushion="cushion"):
    """A poolside lounger: a low reclined chaise with a cushioned pad and a dark frame."""
    lf = f.sub(lx, ly, yaw, z0)
    lf.box("lounger_pad", cushion, 0.0, 0.0, 38.0, 46.0, 170.0, 60.0)
    lf.boxc("lounger_back", cushion, -95.0, 0.0, 68.0, 70.0, 60.0, 8.0, pitch=28.0)
    lf.boxc("lounger_pillow", cushion, -116.0, 0.0, 82.0, 38.0, 48.0, 10.0, pitch=28.0)
    for sy in (-28.0, 28.0):
        lf.box("lounger_rail", "dark_metal", 0.0, sy, 30.0, 38.0, 170.0, 4.0)
    for sx, sy in ((-70.0, -26.0), (70.0, -26.0), (-70.0, 26.0), (70.0, 26.0)):
        lf.box("lounger_leg", "dark_metal", sx, sy, 0.0, 38.0, 5.0, 5.0)
    bump("loungers")


def cabana(f, rng, lx, ly, z0, yaw):
    """A poolside cabana, 3 x 3 m: four white posts, a fabric roof with a valance, tied-back curtains, a cushioned
    day bed and a soft lantern glow under the roof."""
    cf = f.sub(lx, ly, yaw, z0)
    mk = rng.choice(("awning_cream", "cushion"))
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            cf.box("cabana_post", "white", sx * 140.0, sy * 140.0, 0.0, 260.0, 10.0, 10.0)
    cf.box("cabana_roof", mk, 0.0, 0.0, 260.0, 268.0, 300.0, 300.0)
    for sx in (-1.0, 1.0):
        cf.box("cabana_valance", mk, sx * 150.0, 0.0, 238.0, 260.0, 2.0, 300.0)
        cf.box("cabana_valance", mk, 0.0, sx * 150.0, 238.0, 260.0, 296.0, 2.0)
    cf.box("cabana_curtain", "cushion", -146.0, 0.0, 6.0, 238.0, 2.0, 270.0)     # drawn at the back
    for sy in (-1.0, 1.0):                                                       # tied back at the front
        cf.box("cabana_curtain", "cushion", 146.0, sy * 120.0, 6.0, 238.0, 6.0, 30.0)
    cf.box("daybed", "white", -10.0, 0.0, 0.0, 34.0, 200.0, 220.0)
    cf.box("daybed_cushion", "cushion", -10.0, 0.0, 34.0, 50.0, 192.0, 212.0)
    for k in range(3):
        cf.box("cushion", mk, -95.0, -70.0 + k * 70.0, 50.0, 90.0, 16.0, 50.0, pitch=-10.0)
    cf.box("cabana_glow", "soffit_glow", 0.0, 0.0, 258.0, 259.5, 260.0, 260.0)
    cf.cyl("cabana_pendant_rod", "black", 80.0, 0.0, 244.0, 258.0, 1.5)
    cf.ell("cabana_pendant", "bulb_warm", 80.0, 0.0, 236.0, 6.0, 6.0, 8.0)
    bump("cabanas")


def bistro_set(f, rng, lx, ly, z0, umbrella_mk=None, chairs=2):
    """A round cafe table with bistro chairs facing it and, if umbrella_mk, a market umbrella over it."""
    f.cyl("cafe_top", "table_top", lx, ly, z0 + 72.0, z0 + 75.0, 36.0)
    f.cyl("cafe_stem", "black", lx, ly, z0, z0 + 72.0, 3.0)
    f.cyl("cafe_foot", "black", lx, ly, z0 - 1.0, z0 + 2.0, 24.0)
    # what sits on a cafe table: two cups on saucers and a candle (the photoreal pass)
    for dx, dy in ((15.0, -12.0), (-16.0, 11.0)):
        f.cyl("cafe_saucer", "table_top", lx + dx, ly + dy, z0 + 75.0, z0 + 76.0, 6.5)
        f.cyl("cafe_cup", "table_top", lx + dx, ly + dy, z0 + 76.0, z0 + 81.0, 4.0)
        f.cyl("cafe_coffee", "black", lx + dx, ly + dy, z0 + 80.6, z0 + 81.2, 3.2)
    f.cyl("cafe_candle", "candle", lx + 9.0, ly + 15.0, z0 + 75.0, z0 + 83.0, 3.2)
    f.ell("cafe_flame", "bulb_warm", lx + 9.0, ly + 15.0, z0 + 84.5, 1.3, 1.3, 2.2)
    bump("cafe table dressing")
    for k in range(chairs):
        a = k * 360.0 / chairs + rng.uniform(-10.0, 10.0)
        cf = f.sub(*rel(lx, ly, a, 62.0, 0.0), yaw=a + 180.0, z=z0)   # each chair faces the table
        if "chair" in REAL:            # SM_f9_side_chair: faces +x at yaw 0, pivot at the floor
            cf.mesh("cafe_chair", MESH_PATHS["chair"], None, 0.0, 0.0, 0.0)
            bump("cafe chairs real")
        else:
            cf.box("chair_seat", "chair", 0.0, 0.0, 44.0, 48.0, 42.0, 42.0)
            cf.box("chair_back", "chair", -20.0, 0.0, 48.0, 88.0, 3.0, 40.0)
            for dx, dy in ((-18.0, -18.0), (-18.0, 18.0), (18.0, -18.0), (18.0, 18.0)):
                cf.box("chair_leg", "black", dx, dy, 0.0, 44.0, 2.5, 2.5)
    if umbrella_mk:
        f.cyl("umb_pole", "black", lx, ly, z0 + 75.0, z0 + 255.0, 2.5)
        for k in range(4):
            a = k * 90.0
            cx, cy = rel(lx, ly, a, 70.0, 0.0)
            f.boxc("umb_panel", umbrella_mk, cx, cy, z0 + 238.0, 150.0, 210.0, 2.0, yaw=a, pitch=-14.0)
        f.cone("umb_hub", umbrella_mk, lx, ly, z0 + 246.0, z0 + 264.0, 16.0)
        f.cyl("umb_finial", "black", lx, ly, z0 + 250.0, z0 + 266.0, 4.0)
    bump("cafe tables")


def bar_stool(f, lx, ly, z0, yaw):
    """A bar stool facing local +x of its turn (toward the bar): the SM_f9_stool_back kit stool when
    it loads (faces +x at yaw 0, pivot at the floor), else a stem stool with a cushioned seat."""
    if "stool" in REAL:
        f.mesh("bar_stool", MESH_PATHS["stool"], None, lx, ly, z0, yaw=yaw)
        bump("bar stools real")
    else:
        sf = f.sub(lx, ly, yaw, z0)
        sf.cyl("bar_stool_stem", "steel", 0.0, 0.0, 2.0, 66.0, 5.0)
        sf.cyl("bar_stool_seat", "cushion", 0.0, 0.0, 66.0, 74.0, 18.0)
        sf.cyl("bar_stool_foot", "steel", 0.0, 0.0, 0.0, 4.0, 16.0)
    bump("bar stools")


def bar_bottle(f, lx, ly, z0, k):
    """One bottle standing on a bar shelf at z0: a real CEO bottle mesh when it loads, else a
    dark-glass body and neck (the pass replaces the old glowing amber/cyan cylinders)."""
    bk = ("bottle_wine", "bottle_gin", "bottle_champagne")[k % 3]
    if bk in REAL:                   # a real CEO bottle standing on the shelf (pivot at its base)
        f.mesh("bar_bottle", MESH_PATHS[bk], None, lx, ly, z0)
    else:
        f.cyl("bar_bottle", "bottle", lx, ly, z0, z0 + 21.0, 3.6)
        f.cyl("bar_bottle", "bottle", lx, ly, z0 + 21.0, z0 + 29.0, 1.3)
    bump("bar bottles")


def bar_glass(f, lx, ly, z0, k):
    """One glass set out on a bar counter top at z0: a real CEO wine or rocks glass when it loads,
    else a small glass cylinder."""
    gk = "glass_wine" if k % 2 else "glass_rocks"
    if gk in REAL:
        f.mesh("bar_glass", MESH_PATHS[gk], None, lx, ly, z0)
    else:
        f.cyl("bar_glass", "glass", lx, ly, z0, z0 + 9.0, 3.4)
    bump("bar glasses")


SEDAN = {"ax": 130.0, "bw": 90.0, "tw": 24.0, "wr": 33.0, "hy": 42.0, "lw": 30.0, "head": (213.0, 62.0, 8.0),
         "tail": (-214.5, 64.0, 8.0)}


def car(f, lx, ly, z0, yaw, paint):
    """A low luxury saloon: the city traffic kit's real sedan meshes (shaped body, glasshouse, black
    trim, ring tyres with recessed rims) with lit head and tail lamps and plates. The old stacked-box
    car is the fallback when a mesh is missing. Real sedan: 4.30 m x 1.80 m x 1.42 m."""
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


def bollard_lights(f, clear, x0, x1, y0, y1, step=1600.0):
    """Bollard lights along a rectangle's edge (in frame f's local coordinates), each checked clear before it
    stands. The x runs own the corners; the y runs stop short of them, so no two bollards share a spot."""
    pts = []
    ln_x, ln_y = x1 - x0, y1 - y0
    n_x = max(1, int(ln_x / step))
    n_y = max(1, int(ln_y / step))
    for i in range(n_x + 1):
        pts.append((x0 + ln_x * i / n_x, y0))
        pts.append((x0 + ln_x * i / n_x, y1))
    for j in range(1, n_y):
        pts.append((x0, y0 + ln_y * j / n_y))
        pts.append((x1, y0 + ln_y * j / n_y))
    for lx, ly in pts:
        wx, wy = f.world(lx, ly)
        z = clear.ground(wx, wy)
        if z is None:
            continue
        if not clear.is_clear(wx - 60.0, wx + 60.0, wy - 60.0, wy + 60.0, z - 10.0, z + 100.0, margin=10.0,
                             what="bollard"):
            continue
        clear.claim(wx - 60.0, wx + 60.0, wy - 60.0, wy + 60.0, z - 10.0, z + 100.0)
        bollard(f, lx, ly, z)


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


def fountain(f, lx, ly, z0, r=380.0, light=True):
    """A round stone fountain: a basin with water, a two-tier stem and bowls, falling water and a jet.
    The basin wall is a ring of stone segments (the photoreal pass): a solid rim cylinder hid the water."""
    f.cyl("fnt_base", "plinth", lx, ly, z0 - 10.0, z0 + 30.0, r)
    n = 48
    chord = 2.0 * (r - 16.0) * math.sin(math.pi / n) + 10.0   # +10: segments overlap, so no V-notch at the outer face
    for k in range(n):
        a = k * 360.0 / n
        x, y = rel(lx, ly, a, r - 16.0, 0.0)
        f.box("fnt_rim", "marble", x, y, z0 + 30.0, z0 + 55.0, chord, 32.0, yaw=a + 90.0)
    f.cyl("fnt_water", "water", lx, ly, z0 + 38.0, z0 + 46.0, r - 30.0)
    f.cyl("fnt_stem", "marble", lx, ly, z0 + 30.0, z0 + 190.0, 60.0)      # from the basin floor, never floating
    f.cone("fnt_bowl_under", "marble", lx, ly, z0 + 120.0, z0 + 180.0, 140.0, pitch=180.0)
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
    if light:
        f.light("fountain_light", lx, ly, z0 + 120.0, 400.0, 700.0, (225, 235, 255))
    bump("fountains")


def rect_ring(f, label, mk, x0, x1, y0, y1, z0, z1, t):
    """Four walls round a rectangle, 40 cm thick by default: the two along x full length, the two along y inset,
    so corners never overlap (no coplanar faces)."""
    f.box(label, mk, (x0 + x1) / 2.0, y0 + t / 2.0, z0, z1, x1 - x0, t)
    f.box(label, mk, (x0 + x1) / 2.0, y1 - t / 2.0, z0, z1, x1 - x0, t)
    f.box(label, mk, x0 + t / 2.0, (y0 + y1) / 2.0, z0, z1, t, (y1 - y0) - 2.0 * t)
    f.box(label, mk, x1 - t / 2.0, (y0 + y1) / 2.0, z0, z1, t, (y1 - y0) - 2.0 * t)


# ------------------------------------------------------------------ paving on traced ground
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


def pave_ring(b, clear, f, x0, x1, y0, y1, outer=PAVE_LINE, mk="pavers_light", tile=350.0):
    """Paving in the band outside a rectangle and out to `outer` on every side. The four strips never overlap."""
    pave_strip(b, clear, f, -outer, outer, -outer, y0, mk=mk, tile=tile)
    pave_strip(b, clear, f, -outer, outer, y1, outer, mk=mk, tile=tile)
    pave_strip(b, clear, f, -outer, x0, y0, y1, mk=mk, tile=tile)
    pave_strip(b, clear, f, x1, outer, y0, y1, mk=mk, tile=tile)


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


# ------------------------------------------------------------------ pools
def ellipse_ring(f, label, mk, cx, cy, a, bb, z0, z1, width, n=48):
    """A ring of straight segments along an ellipse (semi axes a, bb), width cm wide, from z0 to z1."""
    pts = [(cx + a * math.cos(2.0 * math.pi * k / n), cy + bb * math.sin(2.0 * math.pi * k / n)) for k in range(n)]
    for k in range(n):
        x0, y0 = pts[k]
        x1, y1 = pts[(k + 1) % n]
        ln = math.hypot(x1 - x0, y1 - y0)
        yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
        f.box(label, mk, (x0 + x1) / 2.0, (y0 + y1) / 2.0, z0, z1, ln + width * 0.2, width, yaw=yaw)


def on_ellipse(a, bb, t, out=0.0):
    """A point on an ellipse at parameter angle t (degrees), pushed out along the normal by out cm, and the normal's
    yaw."""
    r = math.radians(t)
    x, y = a * math.cos(r), bb * math.sin(r)
    nx, ny = bb * math.cos(r), a * math.sin(r)
    nl = math.hypot(nx, ny)
    return x + nx / nl * out, y + ny / nl * out, math.degrees(math.atan2(ny, nx))


def rect_pool(f, lx, ly, z0, w, d, lights=True, steps=True, name="pool"):
    """A pool on a deck (top z0): pale basin, water 6 cm under the coping, a white stone coping ring, underwater
    lights and steps at one end. Raised, never sunk, so it stays clear of the solid plinth under it."""
    f.box(f"{name}_floor", "pool_floor", lx, ly, z0, z0 + 2.0, w - 20.0, d - 20.0)
    f.box(f"{name}_water", "pool_water", lx, ly, z0 + 2.0, z0 + 8.0, w, d)
    f.box(f"{name}_rim_n", "stone_white", lx, ly - d / 2.0 - 15.0, z0, z0 + 14.0, w + 60.0, 30.0)
    f.box(f"{name}_rim_s", "stone_white", lx, ly + d / 2.0 + 15.0, z0, z0 + 14.0, w + 60.0, 30.0)
    f.box(f"{name}_rim_w", "stone_white", lx - w / 2.0 - 15.0, ly, z0, z0 + 14.0, 30.0, d)
    f.box(f"{name}_rim_e", "stone_white", lx + w / 2.0 + 15.0, ly, z0, z0 + 14.0, 30.0, d)
    if lights:
        for k in range(max(2, int(w / 300.0))):
            ux = lx - w / 2.0 + 150.0 + k * 300.0
            f.cyl("pool_light", "cool_glow", ux, ly - d / 2.0 + 8.0, z0 + 6.0, z0 + 7.4, 8.0)
            f.cyl("pool_light", "cool_glow", ux, ly + d / 2.0 - 8.0, z0 + 6.0, z0 + 7.4, 8.0)
    if steps:
        for k in range(3):
            f.box(f"{name}_step", "plinth_cap", lx + w / 2.0 + 60.0 + k * 30.0, ly, z0, z0 + 10.0 - k * 3.0,
                  90.0 - k * 22.0, 220.0 - k * 40.0)
    bump("pools")


def lagoon(f, rng, name, deck_z=6.0, scale=1.0):
    """The huge lagoon pool on frame f (a plinth top): sand beach ring, water, stone coping, a palm island,
    a swim-up bar, water jets, underwater lights, palms, loungers, umbrellas and daybeds."""
    aw, bw = 1950.0 * scale, 1350.0 * scale
    as_, bs = 2320.0 * scale, 1720.0 * scale
    f.cyl("lagoon_sand", "sand", 0.0, 0.0, deck_z - 3.0, deck_z + 1.5, as_, bs)
    f.cyl("lagoon_water", "pool_water", 0.0, 0.0, deck_z + 2.0, deck_z + 4.0, aw, bw)
    ellipse_ring(f, "lagoon_coping", "stone_white", 0.0, 0.0, as_ + 10.0, bs + 10.0, deck_z, deck_z + 5.0, 34.0, n=72)
    ellipse_ring(f, "lagoon_bullnose", "marble", 0.0, 0.0, as_ + 8.0, bs + 8.0, deck_z + 5.0, deck_z + 6.5, 18.0, n=72)
    # the island in the water
    f.cyl("lagoon_island", "sand", 650.0 * scale, 320.0 * scale, deck_z + 4.0, deck_z + 32.0, 430.0 * scale, 300.0 * scale)
    ellipse_ring(f, "island_edge", "stone_white", 650.0 * scale, 320.0 * scale, 445.0 * scale, 315.0 * scale,
                 deck_z + 30.0, deck_z + 36.0, 20.0, n=28)
    for k, (ix, iy) in enumerate(((520.0, 180.0), (760.0, 420.0), (660.0, 120.0))):
        palm(f, rng, ix * scale, iy * scale, deck_z + 32.0, rng.uniform(620.0, 880.0), uplight=(k == 0))   # on the island top, not the edge ring
    # palms on the sand ring
    for k in range(14):
        t = k * (360.0 / 14.0) + rng.uniform(-5.0, 5.0)
        x, y, _ = on_ellipse((aw + as_) / 2.0, (bw + bs) / 2.0, t)
        palm(f, rng, x, y, deck_z + 1.5, rng.uniform(650.0, 950.0), uplight=True, light=(k % 4 == 0))
    # loungers in pairs facing the water, an umbrella between
    for k in range(8):
        t = k * 45.0 + 22.5
        x, y, nyaw = on_ellipse(aw, bw, t, 250.0)
        for s in (-1.0, 1.0):
            ox, oy = rel(0.0, 0.0, nyaw, 0.0, s * 55.0)
            lounger(f, x + ox, y + oy, deck_z + 1.5, nyaw + 180.0)
        ux, uy, _ = on_ellipse(aw, bw, t, 160.0)
        umbrella(f, ux, uy, deck_z + 1.5)
    # underwater lights round the water edge, and jets inside
    for k in range(16):
        x, y, _ = on_ellipse(aw, bw, k * 22.5 + 11.25, -25.0)
        f.cyl("lagoon_light", "cool_glow", x, y, deck_z + 4.0, deck_z + 5.4, 8.0)
    for k in range(7):
        x, y, _ = on_ellipse(aw - 260.0, bw - 260.0, k * 51.0 + 20.0, 0.0)
        f.cone("lagoon_jet", "jet", x, y, deck_z + 4.0, deck_z + 40.0 + (k % 3) * 12.0, 4.0 + (k % 2) * 2.0)
    # the swim-up bar at the water's north edge
    bx, by = 0.0, bw + 40.0
    f.box("pool_bar_counter", "stone_white", bx, by, deck_z + 1.5, deck_z + 105.0, 620.0, 110.0)
    f.box("pool_bar_top", "marble", bx, by, deck_z + 105.0, deck_z + 112.0, 660.0, 130.0)
    for sx in (-1.0, 1.0):
        f.cyl("pool_bar_post", "white", sx * 320.0, by + 150.0, deck_z + 1.5, deck_z + 225.0, 5.0)
    f.box("pool_bar_roof", "white", bx, by + 35.0, deck_z + 225.0, deck_z + 237.0, 720.0, 250.0)
    for k in range(7):
        f.box("pool_bar_slat", "white", bx - 300.0 + k * 100.0, by + 35.0, deck_z + 237.0, deck_z + 243.0, 20.0, 250.0)
    f.box("pool_bar_back", "dark_metal", bx, by + 120.0, deck_z + 1.5, deck_z + 120.0, 560.0, 30.0)
    f.box("pool_bar_shelf", "dark_metal", bx, by + 96.0, deck_z + 68.0, deck_z + 74.0, 640.0, 34.0)
    for k in range(6):
        bar_bottle(f, bx - 260.0 + k * 104.0, by + 94.0, deck_z + 74.0, k)
    for k in range(3):
        bar_glass(f, bx - 180.0 + k * 180.0, by - 20.0, deck_z + 112.0, k)
    for k in range(4):
        sx = bx - 240.0 + k * 160.0
        bar_stool(f, sx, by - 130.0, deck_z + 2.0, 90.0)      # in the water, facing the bar (+y)
    f.box("pool_bar_glow", "warm_glow", bx, by + 101.0, deck_z + 100.0, deck_z + 104.0, 520.0, 6.0)
    f.rod("pool_bar_footrail", "brass", bx, by - 78.0, deck_z + 42.0, 600.0, 3.0, pitch=90.0)
    for k in range(3):
        f.box("pool_bar_footrail_bracket", "brass", bx - 200.0 + k * 200.0, by - 67.0, deck_z + 40.0, deck_z + 44.0, 5.0, 24.0)
    f.text("lagoon_name", name, bx, by + 104.0, deck_z + 150.0, 20.0, (255, 226, 180), yaw=-90.0)
    # daybeds and cabanas on the deck
    for sx, sy in ((-2350.0, -2350.0), (2350.0, -2350.0), (-2350.0, 2350.0), (2350.0, 2350.0)):
        yaw = math.degrees(math.atan2(-sy, -sx))
        cabana(f, rng, sx * scale, sy * scale, deck_z, yaw)
    for a in (0.0, 90.0, 180.0, 270.0):        # flower beds along the deck edge
        px, py = rel(0.0, 0.0, a, as_ + 170.0, 0.0)
        planter_bed(f.sub(px, py, a + 90.0, deck_z), rng, 0.0, 0.0, 0.0, 460.0, 70.0)
    f.light("lagoon_light", 0.0, 0.0, deck_z + 260.0, 900.0, 1600.0, (200, 225, 255))
    f.light("bar_light", bx, by, deck_z + 220.0, 500.0, 700.0, (255, 210, 160))
    log(f"    lagoon: water {2 * aw / 100:.0f} x {2 * bw / 100:.0f} m, beach {2 * as_ / 100:.0f} x {2 * bs / 100:.0f} m")


# ------------------------------------------------------------------ garage (job 24's look)
def garage(b, clear, rng, cx, cy, yaw, w, d, decks, what, core_mk="stone_white"):
    """A 3-5 deck garage (job 24's look): open decks behind metal screens and rails, a column grid, painted bays
    with parked cars, lit soffits, a ramp along one side and a stone stair core with a lit glass slot."""
    lh = 320.0
    h = decks * lh + 160.0
    s = find_lot(clear, [(cx, cy)], w, d, h, yaw, what)
    if s is None:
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


# ================================================================== rails and roof terraces
def rail_ring(f, x0, x1, y0, y1, z0, h=110.0):
    """A glass balustrade round a rectangle: glass panels, dark posts, a steel top rail (y runs inset so corners
    never overlap)."""
    rect_ring(f, "rail_glass", "glass", x0, x1, y0, y1, z0, z0 + h, 3.0)
    for x in (x0, x1):
        n = max(1, int((y1 - y0) / 200.0))
        for i in range(n + 1):
            f.box("rail_post", "dark_metal", x, y0 + (y1 - y0) * i / n, z0, z0 + h + 6.0, 6.0, 6.0)
    for y in (y0, y1):
        n = max(1, int((x1 - x0) / 200.0))
        for i in range(1, n):                   # the corners are the x runs' posts
            f.box("rail_post", "dark_metal", x0 + (x1 - x0) * i / n, y, z0, z0 + h + 6.0, 6.0, 6.0)
    f.box("rail_top", "steel", (x0 + x1) / 2.0, y0, z0 + h, z0 + h + 6.0, x1 - x0, 10.0)
    f.box("rail_top", "steel", (x0 + x1) / 2.0, y1, z0 + h, z0 + h + 6.0, x1 - x0, 10.0)
    f.box("rail_top", "steel", x0, (y0 + y1) / 2.0, z0 + h, z0 + h + 6.0, 10.0, y1 - y0 - 20.0)
    f.box("rail_top", "steel", x1, (y0 + y1) / 2.0, z0 + h, z0 + h + 6.0, 10.0, y1 - y0 - 20.0)


def roof_terrace(f, rng, lx, ly, w, d, z, pool=False, bar=False, full=False):
    """Furniture on a hotel roof deck at z: glass rail ring, corner planters and, when full, cabanas, loungers,
    a pool and a lit bar counter."""
    x0, x1 = lx - d / 2.0 + 80.0, lx + d / 2.0 - 80.0
    y0, y1 = ly - w / 2.0 + 80.0, ly + w / 2.0 - 80.0
    rail_ring(f, x0, x1, y0, y1, z)
    for k in range(2):
        topiary(f, x0 + 90.0 + k * 160.0, ly, z, kind=k + 1, size=0.8)
    if full:
        for sy in (-1.0, 1.0):
            cabana(f, rng, lx + 150.0, ly + sy * 450.0, z, -90.0 if sy > 0 else 90.0)
            lounger(f, lx + 100.0, ly + sy * 100.0, z, 0.0)
    if pool:
        rect_pool(f, lx - 400.0, ly - 330.0, z, 560.0, 340.0, name="roof_pool")
    if bar:
        bx, by = x1 - 120.0, ly - 250.0
        f.box("roof_bar_counter", "stone_white", bx, by, z, z + 100.0, 100.0, 460.0)
        f.box("roof_bar_top", "marble", bx, by, z + 100.0, z + 107.0, 120.0, 500.0)
        f.box("roof_bar_back", "dark_metal", bx + 80.0, by, z, z + 190.0, 20.0, 480.0)
        f.box("roof_bar_glow", "warm_glow", bx + 69.0, by, z + 120.0, z + 126.0, 6.0, 460.0)
        for k in range(3):
            bar_glass(f, bx, by - 120.0 + k * 120.0, z + 107.0, k)
        for k in range(4):
            bar_stool(f, bx - 90.0, by - 150.0 + k * 90.0, z, 0.0)   # facing the bar (+x)
    if full:
        f.light("roof_light", lx, ly, z + 220.0, 500.0, 900.0, (255, 214, 170))


# ================================================================== hotel
def window_run(ff, rng, z0, z1, w, bay=260.0, lit=0.35, mull="mullion_light"):
    """A run of lit/dim/dark panes with mullions on a face frame (local x out, local y along), z0 to z1."""
    nb = max(1, int(round(w / bay)))
    bw = w / nb
    for i in range(nb):
        u = -w / 2.0 + bw * (i + 0.5)
        r = rng.random()
        mk = "window_lit" if r < lit else ("window_dim" if r < lit + 0.25 else "window_dark")
        ff.box("win_pane", mk, 1.5, u, z0, z1, 2.0, bw - 20.0)
        ff.box("win_glass", "glass", 3.5, u, z0 + 3.0, z1 - 3.0, 1.0, bw - 24.0)   # the pass: a glazing sheet
        ff.box("win_mull", mull, 4.0, u - bw / 2.0 + 7.0, z0, z1, 4.0, 7.0)
    ff.box("win_head", "stone_trim", 3.0, 0.0, z1, z1 + 10.0, 8.0, w)


def hotel_mass(f, rng, lx, ly, w, d, floors, lit=0.35):
    """One hotel wing at local (lx, ly), w along y, d along x: a lit ground-floor lobby behind glass, upper floors
    with a spandrel band, glass-railed balcony slabs, white fins and lit windows, a parapet and roof plant.
    Returns its roof top z."""
    H = GF + floors * FH
    f.box("htl_ground", "stone_light", lx - 130.0, ly, 0.0, GF, d - 260.0, w)
    f.box("htl_body", "stone_white", lx, ly, GF, H, d, w)
    ff = f.sub(lx + d / 2.0, ly, 0.0)
    nb = max(2, int(round(w / 260.0)))
    bw = (w - 160.0) / nb
    for i in range(nb):                                    # lit lobby behind glass
        u = -w / 2.0 + 80.0 + bw * (i + 0.5)
        ff.box("lobby_glass", "glass", 1.5, u, 20.0, GF - 70.0, 3.0, bw - 26.0)
        ff.box("lobby_transom", "mullion", 2.5, u, 205.0, 211.0, 3.0, bw - 26.0)   # a transom bar across the tall pane
        ff.box("lobby_back", "int_lobby", -115.0, u, 20.0, GF - 70.0, 6.0, bw - 18.0)
        ff.box("lobby_floor", "interior_floor", -130.0, u, 0.0, 18.0, 260.0, bw - 20.0)
        ff.box("lobby_pier", "stone_trim", 2.0, u - bw / 2.0, 0.0, GF - 50.0, 16.0, 22.0)
    ff.box("lobby_fascia", "stone_trim", 6.0, 0.0, GF - 70.0, GF - 10.0, 16.0, w)
    for k in range(floors):                                # balcony floors
        z0 = GF + k * FH
        for i in range(nb):
            u = -w / 2.0 + 80.0 + bw * (i + 0.5)
            r = rng.random()
            mk = "window_lit" if r < lit else ("window_dim" if r < lit + 0.3 else "window_dark")
            ff.box("htl_win", mk, 1.5, u, z0 + 46.0, z0 + FH - 24.0, 2.0, bw - 26.0)
            ff.box("htl_glass", "glass", 3.2, u, z0 + 49.0, z0 + FH - 27.0, 1.0, bw - 30.0)   # a glazing sheet
        ff.box("htl_band", "stone_trim", 4.0, 0.0, z0, z0 + 42.0, 8.0, w)
        ff.box("htl_balc", "stone_white", 80.0, 0.0, z0 + 18.0, z0 + 34.0, 160.0, w - 90.0)
        ff.box("htl_rail_glass", "glass", 154.0, 0.0, z0 + 34.0, z0 + 134.0, 3.0, w - 130.0)
        for i in range(nb + 1):
            u = -w / 2.0 + 80.0 + bw * i
            ff.box("htl_rail_post", "dark_metal", 154.0, u, z0 + 34.0, z0 + 140.0, 5.0, 6.0)
        ff.box("htl_rail_top", "steel", 154.0, 0.0, z0 + 134.0, z0 + 142.0, 8.0, w - 120.0)
    nf = max(3, int(w / 700.0))                            # white vertical fins
    for i in range(nf + 1):
        u = -w / 2.0 + w * i / nf
        ff.box("htl_fin", "stone_white", 34.0, u, GF, H + 40.0, 68.0, 34.0)
    for sy in (-1.0, 1.0):                                 # side faces
        sf = f.sub(lx, ly + sy * w / 2.0, 90.0 if sy > 0 else -90.0)
        for k in range(floors):
            z0 = GF + k * FH
            window_run(sf, rng, z0 + 50.0, z0 + FH - 30.0, d - 220.0, bay=220.0, lit=lit * 0.8)
            sf.box("htl_band_side", "stone_trim", 3.0, 0.0, z0, z0 + 18.0, 6.0, d - 160.0)
        nd = max(2, int(d / 600.0))
        for i in range(nd + 1):
            u = -(d - 160.0) / 2.0 + (d - 160.0) * i / nd
            sf.box("htl_fin_side", "stone_white", 26.0, u, GF, H + 40.0, 50.0, 26.0)
    bf = f.sub(lx - d / 2.0, ly, 180.0)                    # back
    for k in range(floors):
        z0 = GF + k * FH
        window_run(bf, rng, z0 + 60.0, z0 + FH - 40.0, w - 400.0, bay=300.0, lit=lit * 0.4, mull="mullion")
    f.box("htl_parapet", "stone_trim", lx, ly, H, H + 70.0, d + 26.0, w + 26.0)
    f.box("htl_roof_deck", "pavers_light", lx, ly, H + 70.0, H + 76.0, d - 160.0, w - 160.0)
    f.cyl("roof_mast", "steel", lx - d / 2.0 + 30.0, ly, H + 70.0, H + 404.0, 5.0)
    f.ell("mast_light", "aviation", lx - d / 2.0 + 30.0, ly, H + 408.0, 10.0, 10.0, 10.0)
    return H + 76.0


def hotel(f, rng, floors, name):
    """The resort hotel on a declared site frame (site x depth 3000, y width 4800): three wings at different
    heights, a lit lobby podium with a porte-cochere, a rooftop pool club, wing terraces, a fountain court with
    palms and cars."""
    top_c = hotel_mass(f, rng, -600.0, 0.0, 1400.0, 1700.0, floors, lit=0.42)
    top_l = hotel_mass(f, rng, -800.0, -1250.0, 1150.0, 1400.0, max(4, floors - 4), lit=0.30)
    top_r = hotel_mass(f, rng, -800.0, 1250.0, 1150.0, 1400.0, max(4, floors - 4), lit=0.30)
    # the lobby podium, set out in front of the wings
    f.box("podium_core", "stone_light", 560.0, 0.0, 0.0, GF - 60.0, 560.0, 3800.0)
    f.box("podium_roof", "stone_white", 640.0, 0.0, GF - 60.0, GF + 30.0, 760.0, 3900.0)
    pf = f.sub(1000.0, 0.0, 0.0)
    for i in range(8):
        u = -1680.0 + i * 480.0
        pf.box("pod_glass", "glass", 1.5, u, 20.0, GF - 130.0, 3.0, 420.0)
        pf.box("pod_back", "int_lobby", -172.0, u, 20.0, GF - 130.0, 6.0, 440.0)
        pf.box("pod_mull", "brass", 5.0, u - 240.0, 20.0, GF - 130.0, 5.0, 8.0)
    pf.box("pod_doors", "glass_teal", 3.0, 0.0, 0.0, 330.0, 3.0, 300.0)
    pf.box("pod_door_stile", "brass", 5.0, 0.0, 0.0, 330.0, 4.0, 8.0)
    pf.box("pod_door_frame", "brass", 6.0, 0.0, 320.0, 334.0, 5.0, 320.0)
    for sy in (-1.0, 1.0):
        pf.box("pod_door_frame", "brass", 6.0, sy * 155.0, 0.0, 334.0, 5.0, 10.0)
    canopy(pf, 0.0, 0.0, GF - 110.0, 200.0, 900.0, post_z0=-10.0)
    pf.box("pod_floor", "interior_floor", -90.0, 0.0, 0.0, 18.0, 180.0, 3800.0)
    f.box("hotel_name_band", "black_marble", 1032.0, 0.0, GF - 15.0, GF + 25.0, 12.0, 2600.0)
    f.text("hotel_name", name, 1052.0, 0.0, GF + 5.0, 45.0, (255, 236, 200))
    # rooftop dressing
    roof_terrace(f, rng, -600.0, 0.0, 1400.0, 1700.0, top_c, pool=True, bar=True, full=True)
    roof_terrace(f, rng, -800.0, -1250.0, 1150.0, 1400.0, top_l)
    roof_terrace(f, rng, -800.0, 1250.0, 1150.0, 1400.0, top_r)
    # arrival court
    fountain(f, 1350.0, 0.0, 0.0, r=140.0, light=True)
    for k, (px, py) in enumerate(((1400.0, -1500.0), (1400.0, 1500.0), (1400.0, -2200.0), (1400.0, 2200.0),
                                  (1080.0, -1000.0), (1080.0, 1000.0))):
        palm(f, rng, px, py, 0.0, rng.uniform(700.0, 950.0), uplight=True, light=(k == 0))
    for sy in (-1.0, 1.0):
        car(f, 1320.0, sy * 700.0, 0.0, 90.0 if sy > 0 else -90.0,
            rng.choice(("paint_nero", "paint_perla", "paint_argento")))
    for k, sy in enumerate((-1.0, 1.0)):
        topiary(f, 1120.0, sy * 1600.0, 0.0, kind=k, size=1.0)
    for k in range(3):                       # plant on the podium roof
        f.box("hvac", "roof_metal", 700.0, -1200.0 + k * 1200.0, GF + 30.0, GF + 140.0, 180.0, 240.0)
        f.box("hvac_grille", "grille", 700.0, -1200.0 + k * 1200.0, GF + 70.0, GF + 110.0, 184.0, 12.0)
    bump("hotels")


def canopy(ff, lx, ly, z, depth, width, post_z0=0.0):
    """A flat entrance canopy reaching out along local +x of a face frame: a thin slab with a lit soffit and a
    metal fascia, on two slim posts at its front corners."""
    cf = ff.sub(lx, ly)
    cf.box("canopy", "white", depth / 2.0, 0.0, z, z + 22.0, depth, width)
    cf.box("canopy_soffit", "soffit_glow", depth / 2.0, 0.0, z - 1.5, z, depth - 30.0, width - 30.0)
    cf.box("canopy_fascia", "brass", depth - 2.0, 0.0, z - 4.0, z + 26.0, 4.0, width + 4.0)
    for sy in (-1.0, 1.0):
        cf.box("canopy_fascia", "brass", depth / 2.0, sy * (width / 2.0 + 2.0), z - 4.0, z + 26.0, depth, 4.0)
        cf.cyl("canopy_post", "brass", depth - 25.0, sy * (width / 2.0 - 25.0), post_z0 - 5.0, z, 6.0)


# ================================================================== villas
def villa(b, rng, f, lx, ly, name, yaw=0.0):
    """One walled garden villa in frame f at local (lx, ly), front +x of its turn: a low white wall ring with
    gate piers, a two-storey glass-fronted house, a plunge pool, loungers, a palm, a bistro table and an outdoor
    shower."""
    vf = f.sub(lx, ly, yaw, 6.0)        # on the block slab's top
    vf.box("villa_lawn", "lawn", -20.0, 0.0, 0.0, 3.0, 1180.0, 1340.0)
    # wall ring (front split round a 500 gate)
    t, h = 45.0, 110.0
    vf.box("villa_wall", "stone_white", -605.0, 0.0, 0.0, h, t, 1400.0)
    vf.box("villa_wall", "stone_white", 0.0, -700.0 + t / 2.0, 0.0, h, 1250.0, t)
    vf.box("villa_wall", "stone_white", 0.0, 700.0 - t / 2.0, 0.0, h, 1250.0, t)
    for sy in (-1.0, 1.0):
        vf.box("villa_wall", "stone_white", 605.0, sy * 475.0, 0.0, h, t, 450.0)
        vf.box("villa_pier", "plinth", 605.0, sy * 250.0, 0.0, 150.0, 80.0, 80.0)
        vf.box("villa_pier_cap", "plinth_cap", 605.0, sy * 250.0, 150.0, 164.0, 100.0, 100.0)
        vf.ell("villa_pier_ball", "stone_trim", 605.0, sy * 250.0, 180.0, 20.0, 20.0, 20.0)
    # the house: a lit ground-floor room behind glass, an upper floor with windows, a roof pergola
    fw, fd = 840.0, 340.0
    fx = -420.0
    vf.box("villa_plinth", "plinth", fx, 0.0, -10.0, 0.0, fd + 40.0, fw + 40.0)
    vf.box("villa_core", "stone_light", fx - 60.0, 0.0, 0.0, 380.0, fd - 120.0, fw)
    vf.box("villa_body", "stone_white", fx, 0.0, 380.0, 700.0, fd, fw)
    vf.box("villa_band", "stone_trim", fx, 0.0, 380.0, 396.0, fd + 16.0, fw + 16.0)
    vf.box("villa_roof", "stone_trim", fx, 0.0, 700.0, 730.0, fd + 60.0, fw + 60.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            vf.cyl("villa_pergola_post", "dark_metal", fx + sx * 100.0, sy * (fw / 2.0 - 60.0), 730.0, 850.0, 6.0)
    for sy in (-1.0, 1.0):
        vf.box("villa_pergola_beam", "dark_metal", fx, sy * (fw / 2.0 - 60.0), 850.0, 866.0, fd + 60.0, 14.0)
    for k in range(5):
        vf.box("villa_pergola_slat", "dark_metal", fx - fd / 2.0 + k * fd / 4.0, 0.0, 866.0, 874.0, 10.0, fw - 100.0)
    ff = vf.sub(fx + fd / 2.0, 0.0, 0.0)
    for i in range(4):                                        # glass front, lit inside
        u = -fw / 2.0 + 105.0 + i * 210.0
        ff.box("villa_glass", "glass", 1.5, u, 20.0, 350.0, 3.0, 190.0)
        ff.box("villa_int", "int_lobby", -110.0, u, 20.0, 350.0, 6.0, 190.0)
        ff.box("villa_int_floor", "interior_floor", -55.0, u, 0.0, 18.0, 110.0, 190.0)
        ff.box("villa_mull", "mullion", 4.0, u - 105.0, 0.0, 360.0, 5.0, 8.0)
        ff.box("villa_up_glass", "window_lit" if i % 2 else "window_dim", 1.5, u, 420.0, 660.0, 2.0, 180.0)
        ff.box("villa_up_sheet", "glass", 3.2, u, 423.0, 657.0, 1.0, 174.0)   # a glazing sheet in front of the pane
        ff.box("villa_up_sill", "stone_trim", 5.0, u, 400.0, 420.0, 12.0, 200.0)
    ff.box("villa_door", "glass_teal", 3.0, 0.0, 0.0, 330.0, 3.0, 160.0)
    ff.box("villa_door_stile", "brass", 5.0, 0.0, 0.0, 330.0, 4.0, 8.0)
    ff.box("villa_door_frame", "brass", 6.0, 0.0, 320.0, 334.0, 5.0, 180.0)
    ff.box("villa_canopy", "white", 60.0, 0.0, 340.0, 356.0, 120.0, 260.0)
    ff.box("villa_canopy_glow", "soffit_glow", 60.0, 0.0, 338.5, 340.0, 100.0, 240.0)
    # pool and furniture
    rect_pool(vf, 120.0, 0.0, 3.0, 300.0, 560.0, name="villa_pool")
    for sy in (-1.0, 1.0):
        lounger(vf, 120.0, sy * 380.0, 3.0, -90.0 if sy > 0 else 90.0)
    palm(vf, rng, 400.0, -500.0, 3.0, rng.uniform(600.0, 820.0), uplight=True)
    bistro_set(vf, rng, 380.0, 400.0, 3.0, umbrella_mk="umbrella", chairs=2)
    vf.cyl("shower_post", "steel", 500.0, 520.0, 3.0, 220.0, 4.0)
    vf.box("shower_head", "steel", 470.0, 520.0, 212.0, 220.0, 60.0, 10.0)
    vf.cyl("shower_drain", "plinth_cap", 500.0, 520.0, 2.0, 4.5, 60.0)   # proud of the lawn top (z 3)
    vf.text("villa_name", name, 610.0, 0.0, 128.0, 14.0, (255, 232, 190))
    bump("villas")


# ================================================================== block uses
def front_yaw(block):
    """The side of the block facing the district centre: its outward yaw (0 east, 90 north, 180 west, -90 south)."""
    cx, cy = block_inner(block)
    tx, ty = DP.DISTRICTS[THEME]["centre"]
    dx, dy = tx - cx, ty - cy
    if abs(dx) >= abs(dy):
        return 0.0 if dx > 0 else 180.0
    return 90.0 if dy > 0 else -90.0


def assign_uses(blocks, centre):
    """Whole blocks per use from THEMES (each use with a share above zero gets one at least; the rest by largest
    remainder), placed by a fixed seed so a re-run gives the same district. The beach club is then forced onto the
    block nearest the district centre: it is the resort's social anchor."""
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
    anchor = min(blocks, key=lambda bl: math.hypot(block_inner(bl)[0] - centre[0],
                                                  block_inner(bl)[1] - centre[1]))
    if out.get(anchor) != "beach_club":
        other = next(bl for bl in out if out[bl] == "beach_club")
        out[anchor], out[other] = "beach_club", out[anchor]
    return out, counts


# ================================================================== the blocks
def grounds(b, clear, rng, block, s, entry_yaw=None):
    """The block's 15 m band: paving out to job 190's sidewalk, palms and trees round the site, planter beds,
    benches, path lights and bollard lights. Tiles over the claimed site are skipped by the clearance check."""
    cx, cy = block_inner(block)
    f = Frame(b, cx, cy, 0.0, 0.0)
    sx0, sx1, sy0, sy1 = rect_bounds(s["cx"], s["cy"], s["w"] + 2.0 * RIM, s["d"] + 2.0 * RIM, s["yaw"])
    pave_ring(b, clear, f, sx0 - cx, sx1 - cx, sy0 - cy, sy1 - cy, outer=PAVE_LINE, mk="pavers_light", tile=350.0)
    for k in range(4):                        # planter beds at the four mid-sides
        a = k * 90.0 + 45.0
        x, y = rel(0.0, 0.0, a, PAVE_LINE - 520.0, 0.0)
        z = spot_ok(clear, f, x, y, 300.0, 55.0, 140.0, f"band planter {block}")
        if z is not None:
            planter_bed(Frame(b, *f.world(x, y), z, a + 90.0), rng, 0.0, 0.0, 0.0, 560.0, 80.0)
    sx0, sx1, sy0, sy1 = rect_bounds(s["cx"], s["cy"], s["w"], s["d"], s["yaw"])
    hx = (sx1 - sx0) / 2.0 + RIM + 280.0
    hy = (sy1 - sy0) / 2.0 + RIM + 280.0
    ox, oy = s["cx"] - cx, s["cy"] - cy
    for i in range(40):                       # palms and trees round the site, on the band paving
        ang = i * 9.0
        t = math.radians(ang)
        px, py = math.cos(t), math.sin(t)
        mx = max(abs(px), abs(py))
        x, y = ox + px / mx * hx, oy + py / mx * hy
        if max(abs(x), abs(y)) > PAVE_LINE - 400.0:
            continue
        if entry_yaw is not None and abs((ang - entry_yaw + 180.0) % 360.0 - 180.0) < 25.0:
            continue
        if i % 3 == 0:
            if i % 6 == 0:
                tree_at(b, clear, rng, f, x, y, rng.uniform(850.0, 1100.0), f"band tree {block}")
            else:
                palm_at(b, clear, rng, f, x, y, rng.uniform(700.0, 950.0), f"band palm {block}")
    for k in range(4):                       # benches facing the block
        a = k * 90.0 + 180.0
        x, y = rel(0.0, 0.0, a, PAVE_LINE - 700.0, 0.0)
        z = spot_ok(clear, f, x, y, 45.0, 100.0, 130.0, f"band bench {block}")
        if z is not None:
            bench(Frame(b, *f.world(x, y), z, a), 0.0, 0.0, 0.0, 0.0)
    for k in range(4):                       # slim path lights, emissive only (job 190's street lamps light the street)
        a = k * 90.0 + 45.0
        x, y = rel(0.0, 0.0, a, PAVE_LINE - 300.0, 0.0)
        z = spot_ok(clear, f, x, y, 40.0, 40.0, 450.0, f"band lamp {block}")
        if z is not None:
            lamp_post(Frame(b, *f.world(x, y), z, a), 0.0, 0.0, 0.0)
    bollard_lights(f, clear, -PAVE_LINE + 280.0, PAVE_LINE - 280.0, -PAVE_LINE + 280.0, PAVE_LINE - 280.0)


def build_lagoon_block(b, clear, rng, block, pools):
    """The Lagoon: a huge sand-edged pool on a paved deck, palms, cabanas, a swim-up bar and loungers."""
    s = lot_any(clear, block, ((5400.0, 5400.0), (4600.0, 4600.0), (3800.0, 3800.0)), 1300.0,
                f"lagoon on {block}")
    if s is None:
        return False
    f = site_frame(b, s)
    plinth(f, s)
    f.box("lagoon_deck", "pavers_light", 0.0, 0.0, 0.0, 6.0, s["w"], s["d"])
    f.box("lagoon_deck_inlay", "pavers_inlay", 0.0, 0.0, 6.0, 6.6, s["w"] - 500.0, 36.0)
    _seg = (s["d"] - 500.0) / 2.0 - 18.0     # two segments butting the cross strip (coplanar tops would flicker)
    for _sgn in (-1.0, 1.0):
        f.box("lagoon_deck_inlay", "pavers_inlay", 0.0, _sgn * (18.0 + _seg / 2.0), 6.0, 6.6, 36.0, _seg)
    rect_ring(f, "lagoon_deck_band", "pavers_band", -s["w"] / 2.0 + 30.0, s["w"] / 2.0 - 30.0,
              -s["d"] / 2.0 + 30.0, s["d"] / 2.0 - 30.0, 6.0, 6.7, 36.0)
    lagoon(f, rng, pools["garden"].pop(), deck_z=6.0, scale=min(1.0, s["w"] / 5400.0))
    claim_site(clear, s)
    steps_down(f.sub(0.0, 0.0, -90.0), clear, dict(s, w=s["d"], d=s["w"]), 1.0, 600.0, what=f"lagoon steps {block}")
    grounds(b, clear, rng, block, s)
    log(f"lagoon on {block}: {s['w'] / 100:.0f} x {s['d'] / 100:.0f} m deck")
    return True


def build_hotel_block(b, clear, rng, block, pools):
    """A resort hotel with a rooftop pool club and a fountain arrival court."""
    floors = rng.randint(8, 12)
    H = GF + floors * FH + 900.0
    fy = front_yaw(block)
    s = lot_any(clear, block, ((3000.0, 4800.0),), H, f"hotel on {block}", yaw=fy)
    if s is None:
        return False
    f = site_frame(b, s)
    plinth(f, s)
    name = pools["hotel"].pop()
    hotel(f, rng, floors, name)
    claim_site(clear, s)
    steps_down(f.sub(0.0, 0.0, -90.0), clear, dict(s, w=s["d"], d=s["w"]), 1.0, 600.0,
               what=f"hotel steps {block}")
    grounds(b, clear, rng, block, s, entry_yaw=fy)
    log(f"hotel on {block}: {name}, {floors} storeys")
    return True


def build_cabana_block(b, clear, rng, block, pools):
    """Cabana rows along a long pool, with a pool bar pavilion and festoon lights."""
    fy = front_yaw(block)
    s = lot_any(clear, block, ((5200.0, 5200.0), (4600.0, 4600.0), (3800.0, 3800.0)), 1100.0,
                f"cabana row on {block}")
    if s is None:
        return False
    f = site_frame(b, s)
    plinth(f, s)
    f.box("cab_deck", "pavers_light", 0.0, 0.0, 0.0, 6.0, s["w"], s["d"])
    f.box("cab_deck_inlay", "pavers_inlay", 0.0, 0.0, 6.0, 6.6, s["w"] - 160.0, 36.0)
    sc = min(1.0, s["w"] / 5200.0, s["d"] / 5200.0)
    rect_pool(f, 0.0, 0.0, 6.0, 1100.0 * sc, 3200.0 * sc)
    roof_pts = []
    for side in (-1.0, 1.0):
        for k in range(5):
            cy = (-1400.0 + k * 700.0) * sc
            yaw = 180.0 if side > 0 else 0.0        # the cabana's front faces the pool
            cabana(f, rng, side * 1000.0 * sc, cy, 6.0, yaw)
            if k % 2 == 1:                          # lounger pair at the cabana's back
                lx = side * 1260.0 * sc
                lounger(f, lx, cy - 80.0, 6.0, yaw)
                lounger(f, lx, cy + 80.0, 6.0, yaw)
            if k < 4:
                roof_pts.append(f.world(side * 1000.0 * sc, cy))
    for k in range(4):                              # festoon lights across the pool between the rows
        a, c = roof_pts[k], roof_pts[k + 4]
        festoon(b, a[0], a[1], f.oz + 336.0, c[0], c[1], f.oz + 336.0, sag=70.0)
    if s["d"] >= 4400.0:                            # pool bar pavilion at the +y end
        by = s["d"] / 2.0 - 400.0
        f.box("bar_counter", "stone_white", 0.0, by, 6.0, 106.0, 900.0, 180.0)
        f.box("bar_top", "marble", 0.0, by, 106.0, 113.0, 940.0, 210.0)
        f.box("bar_back", "dark_metal", 0.0, by + 160.0, 6.0, 220.0, 820.0, 30.0)
        # a continuous shelf in front of the back panel's face (the pass: the bottles stood inside the panel)
        f.box("bar_shelf", "dark_metal", 0.0, by + 128.0, 124.0, 130.0, 760.0, 34.0)
        for k in range(7):
            bar_bottle(f, -330.0 + k * 110.0, by + 128.0, 130.0, k)
        for k in range(3):
            bar_glass(f, -240.0 + k * 240.0, by - 30.0, 113.0, k)
        for k in range(5):
            bar_stool(f, -360.0 + k * 180.0, by - 150.0, 6.0, 90.0)   # facing the bar (+y)
        f.rod("bar_footrail", "brass", 0.0, by - 118.0, 48.0, 760.0, 3.0, pitch=90.0)
        for k in range(3):
            f.box("bar_footrail_bracket", "brass", -260.0 + k * 260.0, by - 104.0, 46.0, 50.0, 5.0, 32.0)
        for sx in (-1.0, 1.0):
            f.cyl("bar_post", "dark_metal", sx * 470.0, by + 190.0, 6.0, 330.0, 6.0)
        f.box("bar_pergola", "white", 0.0, by + 100.0, 330.0, 350.0, 1000.0, 300.0)
        for k in range(9):
            f.box("bar_slat", "white", -450.0 + k * 112.0, by + 100.0, 350.0, 358.0, 20.0, 300.0)
        f.text("bar_name", pools["bar"].pop(), 0.0, by + 142.0, 180.0, 25.0, (255, 226, 180), yaw=-90.0)
        f.light("bar_light", 0.0, by, 260.0, 500.0, 700.0, (255, 210, 160))
    for k, (px, py) in enumerate(((-2300.0, -2300.0), (2300.0, -2300.0), (-2300.0, 2300.0), (2300.0, 2300.0),
                                  (-2200.0, 0.0), (2200.0, 0.0))):
        palm(f, rng, px * sc, py * sc, 6.0, rng.uniform(700.0, 950.0), uplight=True, light=(k == 0))
    for k in range(4):
        topiary(f, (-1500.0 + k * 1000.0) * sc, -(s["d"] / 2.0 - 300.0), 6.0, kind=k % 3, size=0.9)
    for sy in (-1.0, 1.0):                          # loungers and umbrellas at the pool ends
        umbrella(f, -280.0, sy * (1600.0 * sc + 300.0), 6.0)
        lounger(f, 40.0, sy * (1600.0 * sc + 300.0), 6.0, 0.0)
    claim_site(clear, s)
    steps_down(f.sub(0.0, 0.0, -90.0), clear, dict(s, w=s["d"], d=s["w"]), 1.0, 600.0,
               what=f"cabana steps {block}")
    grounds(b, clear, rng, block, s, entry_yaw=fy)
    log(f"cabana row on {block}")
    return True


def build_beach_club_block(b, clear, rng, block, pools):
    """The beach club: a sand beach and water edge, a big pool with a glass edge, a two-storey glass clubhouse,
    a terrace pergola, cabanas, a fire lounge and a DJ riser."""
    fy = front_yaw(block)
    s = lot_any(clear, block, ((5400.0, 5400.0), (4800.0, 4800.0)), 1400.0,
                f"beach club on {block}")
    if s is None:
        return False
    f = site_frame(b, s)
    plinth(f, s)
    f.box("bc_deck", "pavers_light", 0.0, 0.0, 0.0, 6.0, s["w"], s["d"])
    hw = s["w"] / 2.0
    hd = s["d"] / 2.0
    # water edge along -x, sand beach, boardwalk
    f.box("bc_water_bed", "pool_floor", -hw + 430.0, 0.0, 6.0, 8.0, 820.0, s["d"] - 200.0)
    f.box("bc_water", "pool_water", -hw + 430.0, 0.0, 8.0, 10.0, 820.0, s["d"] - 200.0)
    f.box("bc_water_cope", "stone_white", -hw + 850.0, 0.0, 6.0, 11.0, 34.0, s["d"] - 200.0)
    f.box("bc_water_cope", "stone_white", -hw + 20.0, 0.0, 6.0, 11.0, 34.0, s["d"] - 200.0)
    f.box("bc_sand", "sand", -hw + 1100.0, 0.0, 3.0, 7.5, 1100.0, s["d"] - 300.0)
    f.box("bc_boardwalk", "pavers_band", -hw + 1750.0, 0.0, 6.0, 8.0, 140.0, s["d"] - 400.0)
    # the pool with a glass edge toward the beach
    rect_pool(f, -250.0, 0.0, 6.0, 600.0, 2600.0)
    # a full-height glass edge panel on the rim's west face, steel rail on top (the pass enlarges the
    # old 8 cm glass strip that sat halfway up the rim)
    f.box("bc_pool_glass", "glass", -582.5, 0.0, 6.0, 20.0, 3.0, 2600.0)
    f.box("bc_pool_glass_rail", "steel", -582.5, 0.0, 20.0, 22.5, 8.0, 2600.0)
    # the clubhouse: a ground-floor lit bar recessed behind glass, an upper floor of rooms
    chx = hw - 1550.0
    f.box("bc_house_base", "plinth", chx, 0.0, -10.0, 0.0, 1340.0, 2840.0)
    f.box("bc_house_core", "stone_light", chx - 50.0, 0.0, 0.0, 460.0, 800.0, 2800.0)
    f.box("bc_house_body", "stone_white", chx, 0.0, 460.0, 840.0, 1300.0, 2800.0)
    f.box("bc_house_roof", "stone_trim", chx, 0.0, 840.0, 880.0, 1400.0, 2900.0)
    f.box("bc_house_band", "stone_trim", chx, 0.0, 460.0, 476.0, 1320.0, 2820.0)
    hf = f.sub(chx - 650.0, 0.0, 180.0)     # front face looks -x toward the pool
    for i in range(9):
        u = -1200.0 + i * 300.0
        hf.box("bc_glass", "glass", 1.5, u, 20.0, 440.0, 3.0, 274.0)
        hf.box("bc_int", "int_bar", -190.0, u, 20.0, 440.0, 6.0, 274.0)
        hf.box("bc_int_floor", "interior_floor", -95.0, u, 0.0, 18.0, 190.0, 274.0)
        hf.box("bc_mull", "mullion", 4.0, u - 150.0, 0.0, 450.0, 5.0, 8.0)
        hf.box("bc_up_glass", "window_lit" if i % 2 else "window_dim", 1.5, u, 500.0, 800.0, 2.0, 260.0)
        hf.box("bc_up_sheet", "glass", 3.2, u, 503.0, 797.0, 1.0, 254.0)   # a glazing sheet in front of the pane
        hf.box("bc_up_sill", "stone_trim", 5.0, u, 480.0, 500.0, 12.0, 280.0)
    hf.box("bc_door", "glass_teal", 3.0, 0.0, 0.0, 400.0, 3.0, 240.0)
    hf.box("bc_door_stile", "brass", 5.0, 0.0, 0.0, 400.0, 4.0, 8.0)
    hf.box("bc_door_frame", "brass", 6.0, 0.0, 390.0, 404.0, 5.0, 260.0)
    hf.box("bc_canopy", "white", 120.0, 0.0, 410.0, 426.0, 240.0, 500.0)
    hf.box("bc_canopy_glow", "soffit_glow", 120.0, 0.0, 408.5, 410.0, 220.0, 480.0)
    for sy in (-1.0, 1.0):
        hf.cyl("bc_canopy_post", "brass", 220.0, sy * 220.0, -5.0, 410.0, 6.0)
    hf.text("bc_name", pools["club"].pop(), 18.0, 0.0, 468.0, 40.0, (255, 236, 200))
    # terrace pergola in front of the clubhouse
    perx = chx - 720.0
    for k in range(6):
        f.cyl("bc_perg_post", "white", perx, -1250.0 + k * 500.0, 6.0, 330.0, 7.0)
    for sy in (-1.0, 1.0):
        f.box("bc_perg_beam", "white", perx, sy * 1250.0, 330.0, 348.0, 60.0, 16.0)
    for k in range(9):
        f.box("bc_perg_slat", "white", perx, -1200.0 + k * 300.0, 348.0, 356.0, 60.0, 18.0)
    f.box("bc_perg_beam2", "white", perx, 0.0, 330.0, 348.0, 60.0, 2500.0)
    # cabanas and loungers along the pool
    for k in range(4):
        sy = -1.0 if k < 2 else 1.0
        cabana(f, rng, -400.0 + (k % 2) * 420.0, sy * 1750.0, 6.0, -90.0 if sy > 0 else 90.0)
        lounger(f, -500.0 + (k % 2) * 420.0, sy * 1500.0, 6.0, -90.0 if sy > 0 else 90.0)
    # sand loungers facing the water
    for k in range(5):
        yy = -1800.0 + k * 900.0
        lounger(f, -hw + 1500.0, yy, 7.5, 180.0)
        umbrella(f, -hw + 1600.0, yy + 350.0, 7.5)   # on the sand (its east edge is -hw+1650)
    # fire lounge and DJ riser
    f.cyl("fire_pit", "stone_white", 700.0, hd - 700.0, 6.0, 46.0, 80.0)
    f.cyl("fire_glow", "warm_glow", 700.0, hd - 700.0, 46.0, 49.0, 56.0)
    for k, (fx2, fy2) in enumerate(((672.0, -28.0), (700.0, 6.0), (728.0, -20.0))):
        f.ell("fire_flame", "bulb_amber", fx2, hd - 700.0 + fy2, 62.0, 9.0, 9.0, 16.0 + (k % 2) * 6.0)
    for k in range(4):
        a = k * 90.0 + 45.0
        sf = f.sub(*rel(700.0, hd - 700.0, a, 240.0, 0.0), yaw=a, z=6.0)
        sf.box("fire_sofa", "cushion", 0.0, 0.0, 0.0, 40.0, 80.0, 200.0)
        sf.box("fire_sofa_back", "cushion", 32.0, 0.0, 40.0, 80.0, 16.0, 200.0)
    f.light("fire_light", 700.0, hd - 700.0, 120.0, 350.0, 500.0, (255, 170, 110))
    f.box("dj_stage", "plinth", 400.0, -hd + 420.0, 6.0, 66.0, 420.0, 260.0)
    f.box("dj_back", "black_marble", 400.0, -hd + 290.0, 66.0, 366.0, 380.0, 30.0)
    f.box("dj_screen", "cool_glow", 400.0, -hd + 270.0, 120.0, 320.0, 320.0, 3.0)
    f.box("dj_desk", "dark_metal", 400.0, -hd + 460.0, 66.0, 160.0, 360.0, 80.0)
    for k, (px, py) in enumerate(((-hw + 2000.0, -hd + 300.0), (-hw + 2000.0, hd - 300.0))):
        palm(f, rng, px, py, 6.0, rng.uniform(700.0, 950.0), uplight=True, light=(k == 0))
    for k in range(4):
        palm(f, rng, -hw + 1200.0, -1800.0 + k * 1200.0, 7.5, rng.uniform(650.0, 900.0), uplight=True)
    f.light("bc_pool_light", -250.0, 0.0, 260.0, 700.0, 1100.0, (205, 230, 255))
    claim_site(clear, s)
    steps_down(f.sub(0.0, 0.0, -90.0), clear, dict(s, w=s["d"], d=s["w"]), 1.0, 600.0,
               what=f"beach club steps {block}")
    grounds(b, clear, rng, block, s, entry_yaw=fy)
    log(f"beach club on {block}")
    return True


def build_villas_block(b, clear, rng, block, pools):
    """Resort villas: six walled gardens round a reflecting pool, each with its own pool and palm."""
    s = lot_any(clear, block, ((5400.0, 5400.0), (4800.0, 4800.0), (4000.0, 4000.0)), 1300.0,
                f"villas on {block}")
    if s is None:
        return False
    f = site_frame(b, s)
    plinth(f, s)
    f.box("villa_court", "pavers_light", 0.0, 0.0, 0.0, 6.0, s["w"], s["d"])
    rect_pool(f, 0.0, 0.0, 6.0, 3200.0, 450.0, name="court_pool")
    for k in range(6):
        x, y = on_ellipse(1500.0, 125.0, k * 60.0 + 30.0)[:2]
        f.cone("court_jet", "jet", x, y, 12.0, 60.0 + (k % 2) * 20.0, 4.0)
    px = [-(s["w"] / 2.0 - 720.0), 0.0, s["w"] / 2.0 - 720.0]
    py = s["d"] / 2.0 - 720.0
    for sy in (1.0, -1.0):
        for i in range(3):
            villa(b, rng, f, px[i], sy * py, pools["villa"].pop(), yaw=-90.0 if sy > 0 else 90.0)
    f.light("villa_court_light", 0.0, 0.0, 200.0, 500.0, 900.0, (255, 216, 172))
    claim_site(clear, s)
    steps_down(f.sub(0.0, 0.0, -90.0), clear, dict(s, w=s["d"], d=s["w"]), 1.0, 600.0,
               what=f"villa steps {block}")
    grounds(b, clear, rng, block, s)
    log(f"villas on {block}: 6 villas, reflecting pool")
    return True


def build_parking_block(b, clear, rng, block, pools):
    """A planted multi-deck garage wrapped with lit shopfronts, with a rooftop garden lounge, a valet canopy and
    palms."""
    cx, cy = block_inner(block)
    fy = front_yaw(block)
    decks = rng.randint(3, 4)
    s = garage(b, clear, rng, cx, cy, fy, 2600.0, 2600.0, decks, f"garage on {block}")
    if s is None:
        return False
    f = site_frame(b, s)
    face = s["w"] / 2.0
    n = 6
    for i in range(n):                       # lit shopfronts wrapped along the street face
        u = -s["d"] / 2.0 + 700.0 + i * (s["d"] - 1400.0) / (n - 1)
        f.box("wrap_back", "int_bar" if i % 2 else "int_lobby", face + 12.0, u, 20.0, 330.0, 6.0, 360.0)
        f.box("wrap_glass", "glass", face + 40.0, u, 20.0, 330.0, 3.0, 350.0)
        for sy in (-1.0, 1.0):
            f.box("wrap_mull", "black", face + 43.0, u + sy * 180.0, 0.0, 340.0, 6.0, 8.0)
        f.box("wrap_fascia", "stone_white", face + 30.0, u, 330.0, 380.0, 30.0, 400.0)
        f.box("wrap_awning", rng.choice(("awning_cream", "awning_teal")), face + 80.0, u, 300.0, 312.0, 80.0, 340.0)
        f.text("wrap_name", pools["shop"].pop(), face + 47.0, u, 355.0, 9.0, (255, 226, 180))
    f.box("wrap_kerb", "plinth_cap", face + 50.0, 0.0, 0.0, 4.0, 160.0, s["d"] - 1000.0)
    # rooftop garden lounge on the top deck
    top = decks * 320.0 + 30.0
    f.box("rt_deck", "pavers_light", 0.0, 0.0, top, top + 6.0, 2200.0, 2200.0)
    rail_ring(f, -1050.0, 1050.0, -1050.0, 1050.0, top + 6.0)
    for k in range(4):
        px, py = ((-850.0, -850.0), (850.0, -850.0), (-850.0, 850.0), (850.0, 850.0))[k]
        topiary(f, px, py, top + 6.0, kind=k % 3, size=0.9)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.cyl("rt_perg_post", "white", sx * 450.0, sy * 300.0, top + 6.0, top + 290.0, 6.0)
    f.box("rt_pergola", "white", 0.0, 0.0, top + 290.0, top + 306.0, 960.0, 660.0)
    for k in range(7):
        f.box("rt_perg_slat", "white", -420.0 + k * 140.0, 0.0, top + 306.0, top + 312.0, 18.0, 660.0)
    f.box("rt_bar_counter", "stone_white", -750.0, 0.0, top + 6.0, top + 106.0, 90.0, 700.0)
    f.box("rt_bar_top", "marble", -750.0, 0.0, top + 106.0, top + 113.0, 110.0, 740.0)
    f.box("rt_bar_glow", "warm_glow", -700.0, 0.0, top + 90.0, top + 96.0, 6.0, 680.0)
    for k in range(3):
        bar_glass(f, -750.0, -150.0 + k * 150.0, top + 113.0, k)
        bar_stool(f, -860.0, -150.0 + k * 150.0, top + 6.0, 0.0)   # facing the bar (+x)
    for k in range(2):
        sf = f.sub(500.0, -300.0 + k * 600.0, 0.0, top + 6.0)
        sf.box("rt_sofa", "cushion", 0.0, 0.0, 0.0, 40.0, 80.0, 220.0)
        sf.box("rt_sofa_back", "cushion", 32.0, 0.0, 40.0, 80.0, 16.0, 220.0)
        sf.box("rt_table", "table_top", -90.0, 0.0, 36.0, 40.0, 70.0, 90.0)
    f.light("rt_light", 0.0, 0.0, top + 260.0, 500.0, 900.0, (255, 214, 170))
    ff = f.sub(face + 260.0, 0.0, 0.0)
    z = spot_ok(clear, ff, 0.0, 0.0, 320.0, 380.0, 340.0, f"valet canopy {block}")
    if z is not None:
        wx, wy = ff.world(0.0, 0.0)
        gf = Frame(b, wx, wy, z, fy)
        canopy(gf, 0.0, 0.0, 300.0, 260.0, 700.0, post_z0=0.0)
        car(gf, 0.0, 0.0, 0.0, 90.0, "paint_perla")
        gf.text("valet_name", pools["garden"].pop() + " Valet", 266.0, 0.0, 308.0, 16.0, (255, 232, 190))
    grounds(b, clear, rng, block, s, entry_yaw=fy)
    log(f"parking on {block}: {decks} decks, wrapped shops, rooftop garden")
    return True


def build_block(b, clear, rng, block, use, pools, centre):
    """One block by its use. Returns True when something was built."""
    if use == "lagoon_pool":
        return build_lagoon_block(b, clear, rng, block, pools)
    if use == "resort_hotel":
        return build_hotel_block(b, clear, rng, block, pools)
    if use == "cabana_row":
        return build_cabana_block(b, clear, rng, block, pools)
    if use == "beach_club":
        return build_beach_club_block(b, clear, rng, block, pools)
    if use == "resort_villas":
        return build_villas_block(b, clear, rng, block, pools)
    if use == "parking":
        return build_parking_block(b, clear, rng, block, pools)
    log(f"unknown use {use} on {block}")
    return False


class NamePool(list):
    """A kind's shuffled names that never run dry: once the hand-written list is used up, pop() makes a new name from
    NAME_STEMS and the kind's NAME_PATTERNS (seeded, so a re-run names the same). `used` is shared by every pool, so
    no name repeats anywhere in the district. Always truthy, so `names.pop()` always gets a name."""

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
    load_real_meshes()          # likewise: the pass's real kit meshes, checked while the old build still stands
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
