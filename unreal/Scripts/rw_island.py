"""rw_island: the River Walk island, its ring of shops at river level and its plaza and landmark above (job 57 of the swarm).

SWARM.md job 57, word for word:
"**Picture to match:** blacksite-comms `references/city/river-walk.png`. Falling short of it gets the hand-in sent back.
The island inside the loop. At river level, `ISLAND_PLOTS` between the `inner_walk` and `island_ring` rings: a ring of
coffee shops, a gelato bar, small shops and two more walk-in lounges, glass fronts and patios on the island walkway like
job 56. At street level, inside `island_ring`: the island plaza, a garden with trees and lawns, seating, a large fountain or
water feature, and at `ISLAND_LANDMARK` the River Walk's landmark (a tall, lit, modern sculpture people would meet under;
job 67 puts the spawn point beside it)."

River Walk (SWARM.md): Ryan: like San Antonio's River Walk, "but it has to make San Antonio look boring". Super upscale,
Dubai-level. "A restaurant is set dressing, a lounge is where real virtual people actually hang out and talk."

Dec 13 photoreal pass (job 204 `pass_rw_island`, same prefix `rwi_`, same folder, this script edited in place): real
meshes instead of engine cubes, real thickness and materials, lit glass, no browns, no people. Nothing moves: every
front, room, patio, terrace, paving tile, lawn, bench, fountain jet and blade stays where it was. What changed: the
lounge sofas, armchairs, rugs, floor lamps, cafe chairs and bar stools are the project's real FurnitureHQ meshes (the
old built-from-boxes version stays as the fallback when an asset is missing), the linen and charcoal fabrics are
woven/suede materials with a grazing sheen instead of a flat colour, cafe tables carry a cup, saucer and bud vase,
lounge tables a candle and a stone bowl, the bar top a row of glasses and a bottle, the cafes a lit menu board, and the
gallery hangs three framed canvases lit by the wall behind them (the Art/Gallery art materials). Every arcade bay gets
a proud keystone, a carved spandrel boss and a shadow reveal under the entablature. The one fix: the pergola's back
string lights used to run to local x 40 (inside the shop) in one
straight line; each post now has its own swagged string back to the facade. Nothing was hidden or removed, and only
`rwi_` actors are touched.

What it builds (prefix rwi_, folder City/RiverWalk/Island, new materials only in /Game/City/RiverWalk/Island):
- Every place comes from district_plan: the loop (LOOP_C, LOOP_A, LOOP_B), the rings (RING, at()), ISLAND_PLOTS (the arcs
  between the island stairs, the bridges and the falls side) and ISLAND_LANDMARK. Nothing here invents its own river.
- River level, the island ring: each plot arc is split into two or three units, 22 in all, each one business with an
  invented name on a lit sign: two walk-in lounges (Solenne, a piano lounge; The Glasshouse, a garden lounge), a gelato
  bar, five coffee and tea houses and fourteen small shops (fashion, ceramics, a florist, a perfumery, jewellery, books,
  eyewear, a gallery, home and leather goods). The fronts are the same limestone arcade as job 56 (piers, segmental
  arches, entablature, sign frieze, cornice just under street level, black-metal glazing that folds open), set on the
  inner_walk ring, the line the banks job (55) builds the island wall on. The rooms are dug into the island and taper
  with it: their side walls run along the joint lines, so neighbours never overlap.
- Patios on the island walkway (3.2 m, a 2.8 m lane left clear), a pergola with string lights for the lounges and fabric
  awnings for the rest, seating and planters, as job 56.
- Street level, over the shops: a paved terrace on the island's edge with the same dark coping and frameless glass
  balustrade as job 55's island wall (they meet at every plot end), benches facing the water, palms in planters and
  lanterns. Inside island_ring: a paved promenade with lanterns
  and benches, a garden ring of eight oval lawns with stone kerbs, canopy trees and flowering edges between eight radial
  paths (four lead to the island stairs), and at the centre a 28 m fountain: a stone-rimmed basin, arcing jets and
  bubblers, a dais in the water reached by four short bridges.
- The landmark on the dais, at ISLAND_LANDMARK: "The Halo", three brushed-steel blades that twist and lean together as
  they rise 22 m, lit along their inner edges, with a glowing ring 15 m up and a lit crown, a ring bench round its base
  and a plaque. Job 67 puts the spawn point beside it.

Rules kept:
- Additions only. At the start it destroys only its own rwi_ actors. It removes, hides or moves nothing else.
- Every footprint is checked with city_clear.Clearance (all checks first, on the untouched level, then built and
  claimed). The island lies inside city_clear's coarse "bay water" rectangle (x > 6500), which would block every spot,
  so it passes allow_water=True and keeps its own guard: everything stays inside district_plan.RW_SITE, south of the
  real bay shore (y < -9000).
- Ground-following: each unit's walkway must trace at river level (job 54 has carved it), its room footprint must
  trace at the shop floor (dug, see below) and the plaza behind it at street level; a unit whose ground doesn't match
  is skipped and logged ("rw_island: unit <n> footprint not excavated, skipped"). If either walk-in lounge can't be
  built, the whole run is refused and nothing is built. Every plaza tile and feature stands on its own
  traced ground and is skipped where the ground is missing, far off street level or blocked.
- Walls, walkways, stairs and bridges are job 55's: the island edge between the plots (round the stairs and bridge
  ends, and the falls side at 84..96 degrees) is left for it; rw_banks walls and paves those gaps.
- Repeated parts are instanced: one actor per part and material carries every instance.

Before you run it (PC): job 54 lowers the landscape only between outer_walk and inner_walk, so the island inside
inner_walk is still at street level and every room here would sit 4.6 m inside it. city_clear skips the landscape as an
obstacle, so only the footprint trace above catches that. In each ISLAND_PLOTS arc, lower the landscape (edit layer)
between the inner_walk (-1500) and island_ring (-2900) rings to RW_WALK_Z, and cut any street ground plane over the
same area (hide and re-lay, as job 54). Leave the plot gaps (stairs, bridge ends, falls side) and everything inside
island_ring at street level. This script then roofs each dug plot at street level with its terrace (coping, glass and
pavers level with the plaza, over offsets -1496..-2900), so nothing is left open to the sky; a unit whose terrace
can't be built is skipped too, and any skipped unit leaves its dug footprint open (the log names each one). This
script never edits the terrain itself.

Run in the live editor (PC session only, after job 54 rw_river and the dig above; before or after job 55 rw_banks):
    py "Scripts/rw_island.py"
Log: rw_island.txt next to this script.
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

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "rwi_"
FOLDER = "City/RiverWalk/Island"
ASSETS = "/Game/City/RiverWalk/Island"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
LX = "/Game/City/StreetLife/"
LEAF_A = LX + "SM_Lifex_LeafA"
LEAF_B = LX + "SM_Lifex_LeafB"
TRUNK = LX + "SM_Lifex_Trunk"                  # street_life's tapered tree meshes (z-up, 100 tall, radius 50)
LIMB = LX + "SM_Lifex_Limb"
FLARE = LX + "SM_Lifex_Flare"
PALM = "/Game/Exterior/Props/SM_ext_palm"
ESPRESSO = "/Game/FurnitureHQ/bsl_floor9/SM_f9_espresso"
PASTRY = "/Game/FurnitureHQ/bsl_floor9/SM_f9_pastry_case"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"        # the emissive copy of the engine text material (job 18)
# real furniture meshes (FurnitureHQ) for the soft goods: pivot at the floor, sizes in cm, checked in tower_lobby.py /
# f10_waiting_area.py's use. The box-built versions stay as the fallback if an asset is missing.
SOFA_MESH = "/Game/FurnitureHQ/kt_furn_sofa_lounge/kt_furn_sofa_lounge/StaticMeshes/kt_furn_sofa_lounge"
ARMCHAIR_MESH = "/Game/FurnitureHQ/kt_furn_armchair_lounge/StaticMeshes/kt_furn_armchair_lounge"
RUG_MESH = "/Game/FurnitureHQ/kt_furn_rug_office/kt_furn_rug_office/StaticMeshes/kt_furn_rug_office"
LAMP_MESH = "/Game/FurnitureHQ/kt_furn_lamp_floor/kt_furn_lamp_floor/StaticMeshes/kt_furn_lamp_floor"
CHAIR_MESH = "/Game/FurnitureHQ/bsl_floor9/SM_f9_side_chair"     # city_shops.py's cafe chair
STOOL_MESH = "/Game/FurnitureHQ/bsl_floor9/SM_f9_stool_back"     # city_shops.py's window-bar stool

# ------------------------------------------------------------------ the plan (all from district_plan)
SIDE = -1.0                                  # -1: the units sit inward of the shopfront line (the island)
FRONT = DP.RING["inner_walk"]                # -1500: back edge of the island walkway = the island wall line (job 55)
BACK = DP.RING["island_ring"]                # -2900: inside of the island ring; the plaza is inside it
PLOTS = DP.ISLAND_PLOTS
G = DP.G                                     # street, -3800
WALK_Z = DP.RW_WALK_Z                        # river walkway, -4260
FZ = WALK_Z + 3.0                            # shop floor top: a 3 cm threshold over the walkway
CEIL = G - 45.0                              # ceiling underside (4.1 m rooms); the slab stays under the street plane
SPRING = FZ + 245.0                          # arch springing line
RISE = 90.0                                  # segmental arch rise
CROWN = SPRING + RISE
ZE0 = CROWN + 28.0                           # entablature bottom
CORN0 = G - 32.0                             # cornice bottom; cornice top G - 2, under the street plane at -3799.3
PIER_W, PIER_D = 70.0, 60.0
GLASS_O = 40.0                               # glass line, behind the pier face
PATIO_D = 320.0                              # patio depth on the 6 m walkway: 2.8 m lane left clear (job 58 wants 2.5)
PZ = WALK_Z + 6.0                            # patio top: a 6 cm raised honed-stone terrace
XB_LOUNGE = 1330.0                           # walk-in lounge back wall (local depth); +15 wall stays inside island_ring
XB_SHALLOW = 760.0                           # coffee and gelato back wall
XB_SHOP = 660.0                              # shop display back wall
WALL_T = 16.0                                # side walls stand this thick inside each joint line (no shared faces)
BAY_TARGET = 440.0
DEPTH = BACK - FRONT                         # -1400: the ring's depth, signed like the offsets

# plaza (street level, inside island_ring), all about the loop centre
PROM_O = BACK - 600.0                        # -3500: inside edge of the 6 m promenade inside island_ring
RC = 2500.0                                  # the round core (fountain and its paving) inside the garden ring
BASIN_R = 1380.0                             # fountain water radius; the rim stands 1350..1410
DAIS_R = 690.0                               # the landmark's dais in the water
PATH_K = 8                                   # radial garden paths, every 45 degrees on the ring (four meet the stairs)

L = []
CNT = {}


def log(msg):
    L.append(str(msg))
    print(str(msg))


def count(key, n=1):
    CNT[key] = CNT.get(key, 0) + n


# ------------------------------------------------------------------ materials (existing first)
SF = "/Game/City/Storefronts/MI/"
PLZ = "/Game/City/Plazas/"
# key: (existing asset, fallback name, rgb, roughness, metallic, emissive)
MAT_SPEC = {
    "stone": (SF + "MI_SF_PaleStone", "M_RWI_Stone", (0.62, 0.61, 0.58), 0.62, 0.0, 0.0),
    "stone_lt": (SF + "MI_SF_StoneLight", "M_RWI_StoneLight", (0.70, 0.69, 0.66), 0.60, 0.0, 0.0),
    "stone_mid": (SF + "MI_SF_Stone", "M_RWI_StoneMid", (0.52, 0.52, 0.50), 0.65, 0.0, 0.0),
    "blackstone": (SF + "MI_SF_BlackStone", "M_RWI_BlackStone", (0.025, 0.024, 0.026), 0.18, 0.0, 0.0),
    "glass": (SF + "MI_SF_Glass", "M_RWI_Glass", (0.03, 0.045, 0.06), 0.03, 0.4, 0.0),
    "glass_up": (SF + "MI_SF_GlassUpper", "M_RWI_GlassUpper", (0.02, 0.04, 0.07), 0.04, 0.4, 0.0),
    "bmetal": (SF + "MI_SF_BlackMetal", "M_RWI_BlackMetal", (0.02, 0.02, 0.022), 0.40, 0.85, 0.0),
    "steel": (LX + "M_Lifex_BrushedSteel", "M_RWI_Steel", (0.56, 0.56, 0.57), 0.32, 1.0, 0.0),
    "black": (SF + "MI_SF_Black", "M_RWI_Black", (0.012, 0.012, 0.013), 0.35, 0.0, 0.0),
    "navy": (SF + "MI_SF_PlasterNavy", "M_RWI_PlasterNavy", (0.07, 0.10, 0.16), 0.80, 0.0, 0.0),
    "sage": (SF + "MI_SF_PlasterSage", "M_RWI_PlasterSage", (0.20, 0.26, 0.20), 0.80, 0.0, 0.0),
    "pnavy": (SF + "MI_SF_PaintNavy", "M_RWI_PaintNavy", (0.018, 0.03, 0.065), 0.35, 0.0, 0.0),
    "pgreen": (SF + "MI_SF_PaintGreen", "M_RWI_PaintGreen", (0.022, 0.07, 0.045), 0.35, 0.0, 0.0),
    "cnavy": (SF + "MI_SF_ClothB", "M_RWI_ClothNavy", (0.07, 0.09, 0.15), 0.80, 0.0, 0.0),
    "cgreen": (SF + "MI_SF_ClothD", "M_RWI_ClothGreen", (0.10, 0.18, 0.12), 0.80, 0.0, 0.0),
    "ceiling": (SF + "MI_SF_Ceiling", "M_RWI_Ceiling", (0.62, 0.60, 0.56), 0.90, 0.0, 0.0),
    "strip": (SF + "MI_SF_WarmStrip", "M_RWI_WarmStrip", (1.0, 0.6, 0.28), 0.5, 0.0, 10.0),
    "disc": (SF + "MI_SF_WarmDisc", "M_RWI_WarmDisc", (1.0, 0.85, 0.65), 0.5, 0.0, 14.0),
    "bottle": (SF + "MI_SF_Bottle", "M_RWI_Bottle", (0.04, 0.12, 0.06), 0.15, 0.0, 0.6),
    "flame": (SF + "MI_SF_Amber", "M_RWI_Flame", (0.8, 0.4, 0.08), 0.15, 0.0, 2.5),
    "planter": (SF + "MI_SF_Planter", "M_RWI_Planter", (0.03, 0.03, 0.032), 0.50, 0.0, 0.0),
    "awn_cream": (SF + "MI_SF_AwningCream", "M_RWI_AwnCream", (0.6, 0.57, 0.5), 0.85, 0.0, 0.0),
    "awn_green": (SF + "MI_SF_AwningGreen", "M_RWI_AwnGreen", (0.04, 0.16, 0.09), 0.85, 0.0, 0.0),
    "plate_cafe": (SF + "MI_SF_Plate_cafe0", "M_RWI_PlateCafe", (0.6, 0.5, 0.35), 0.7, 0.0, 1.5),
    "plate_display": (SF + "MI_SF_Plate_display2", "M_RWI_PlateDisplay", (0.7, 0.7, 0.68), 0.7, 0.0, 1.5),
    "plate_rack": (SF + "MI_SF_Plate_rack0", "M_RWI_PlateRack", (0.6, 0.6, 0.6), 0.7, 0.0, 1.5),
    "plate_gallery": (SF + "MI_SF_Plate_gallery1", "M_RWI_PlateGallery", (0.8, 0.8, 0.78), 0.7, 0.0, 1.5),
    # framed art for the gallery's wall: the Art/Gallery canvases (job 89's art), cycled
    "art_a": ("/Game/Art/Gallery/Materials/MI_Art_canvas_field", "M_RWI_ArtA", (0.55, 0.50, 0.44), 0.75, 0.0, 0.0),
    "art_b": ("/Game/Art/Gallery/Materials/MI_Art_canvas_forms", "M_RWI_ArtB", (0.40, 0.44, 0.48), 0.75, 0.0, 0.0),
    "art_c": ("/Game/Art/Gallery/Materials/MI_Art_canvas_gesture", "M_RWI_ArtC", (0.60, 0.56, 0.50), 0.75, 0.0, 0.0),
    "art_d": ("/Game/Art/Gallery/Materials/MI_Art_photo_sea_dawn", "M_RWI_ArtD", (0.62, 0.58, 0.55), 0.70, 0.0, 0.0),
    "bulb": (LX + "M_Lifex_BulbWarm", "M_RWI_Bulb", (1.0, 0.78, 0.5), 0.4, 0.0, 12.0),
    "leaf": (LX + "MI_Lifex_Leaf_shrub_a", "M_RWI_Leaf", (0.04, 0.09, 0.03), 0.6, 0.0, 0.0),
    "soil": (LX + "M_Lifex_Soil", "M_RWI_Soil", (0.025, 0.022, 0.02), 0.95, 0.0, 0.0),
    # the garden: street_life's bark and leaf cards, the park's world-aligned lawn, the plazas' water and jets
    "bark": (LX + "MI_Lifex_BarkDark", "M_RWI_Bark", (0.09, 0.08, 0.07), 0.95, 0.0, 0.0),
    "leaf_s0": (LX + "MI_Lifex_Leaf_s0", "M_RWI_LeafS0", (0.045, 0.09, 0.03), 0.6, 0.0, 0.0),
    "leaf_s1": (LX + "MI_Lifex_Leaf_s1", "M_RWI_LeafS1", (0.05, 0.085, 0.035), 0.6, 0.0, 0.0),
    "leaf_s2": (LX + "MI_Lifex_Leaf_s2", "M_RWI_LeafS2", (0.04, 0.08, 0.03), 0.6, 0.0, 0.0),
    "leaf_s3": (LX + "MI_Lifex_Leaf_s3", "M_RWI_LeafS3", (0.055, 0.095, 0.04), 0.6, 0.0, 0.0),
    "bloomw": (LX + "MI_Lifex_Leaf_bloomw", "M_RWI_BloomW", (0.84, 0.82, 0.78), 0.6, 0.0, 0.0),
    "bloomp": (LX + "MI_Lifex_Leaf_bloomp", "M_RWI_BloomP", (0.70, 0.46, 0.54), 0.6, 0.0, 0.0),
    "grass": ("/Game/Bay/ParkDetail/MI_ParkX_Grass", "M_RWI_Grass", (0.06, 0.13, 0.04), 0.9, 0.0, 0.0),
    "water": (PLZ + "M_PLZ_Water", "M_RWI_Water", (0.018, 0.065, 0.085), 0.05, 0.2, 0.0),
    "jet": (PLZ + "M_PLZ_Jet", "M_RWI_Jet", (0.72, 0.88, 0.96), 0.30, 0.0, 1.5),
    # new materials (nothing on main fits): soft whites, a charcoal velvet, ivory keys, black lacquer, the landmark's
    # glow, and the gelato (soft pastels)
    "linen": (None, "M_RWI_Linen", (0.72, 0.71, 0.68), 0.88, 0.0, 0.0),
    "charcoal": (None, "M_RWI_Charcoal", (0.05, 0.053, 0.058), 0.92, 0.0, 0.0),
    "ivory": (None, "M_RWI_Ivory", (0.83, 0.82, 0.78), 0.30, 0.0, 0.0),
    "lacquer": (None, "M_RWI_Lacquer", (0.008, 0.008, 0.009), 0.08, 0.0, 0.0),
    "halo": (None, "M_RWI_HaloGlow", (1.0, 0.86, 0.66), 0.5, 0.0, 22.0),
    "g_pist": (None, "M_RWI_GelatoPistachio", (0.42, 0.56, 0.30), 0.75, 0.0, 0.0),
    "g_straw": (None, "M_RWI_GelatoStrawberry", (0.84, 0.42, 0.47), 0.75, 0.0, 0.0),
    "g_lemon": (None, "M_RWI_GelatoLemon", (0.92, 0.84, 0.44), 0.75, 0.0, 0.0),
    "g_van": (None, "M_RWI_GelatoVanilla", (0.90, 0.85, 0.68), 0.75, 0.0, 0.0),
    "g_mint": (None, "M_RWI_GelatoMint", (0.54, 0.80, 0.67), 0.75, 0.0, 0.0),
    "g_berry": (None, "M_RWI_GelatoBerry", (0.38, 0.30, 0.62), 0.75, 0.0, 0.0),
    "g_mango": (None, "M_RWI_GelatoMango", (0.95, 0.60, 0.24), 0.75, 0.0, 0.0),
}
FLAVOURS = ("g_pist", "g_straw", "g_lemon", "g_van", "g_mint", "g_berry", "g_mango")


M = {}


def make_mat(name, rgb, rough, metal, emit, soft=False):
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log(f"  note: {name}: used_with_instanced_static_meshes not set ({e})")
    col = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    col.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    base = col
    if soft:
        # a woven/suede surface: fine noise mixes two close tones and a fresnel term lifts the pile at grazing angles
        noise = mel.create_material_expression(m, unreal.MaterialExpressionNoise, -1000, -100)
        for k, v in (("scale", 3.0), ("levels", 2), ("output_min", 0.0), ("output_max", 1.0), ("turbulence", True),
                     ("quality", 2), ("noise_function", unreal.NoiseFunction.NOISEFUNCTION_GRADIENT_ALU)):
            noise.set_editor_property(k, v)
        dark = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -1000, -320)
        dark.set_editor_property("constant", unreal.LinearColor(rgb[0] * 0.70, rgb[1] * 0.70, rgb[2] * 0.70, 1.0))
        mix = mel.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -720, -100)
        mel.connect_material_expressions(dark, "", mix, "A")
        mel.connect_material_expressions(col, "", mix, "B")
        mel.connect_material_expressions(noise, "", mix, "Alpha")
        fr = mel.create_material_expression(m, unreal.MaterialExpressionFresnel, -720, 220)
        fr.set_editor_property("exponent", 3.0)
        fr.set_editor_property("base_reflect_fraction", 0.0)
        sheen = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -720, 360)
        sheen.set_editor_property("constant", unreal.LinearColor(min(1.0, rgb[0] * 1.15 + 0.06),
                                                                min(1.0, rgb[1] * 1.15 + 0.06),
                                                                min(1.0, rgb[2] * 1.15 + 0.06), 1.0))
        lit = mel.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -440, 0)
        mel.connect_material_expressions(mix, "", lit, "A")
        mel.connect_material_expressions(sheen, "", lit, "B")
        mel.connect_material_expressions(fr, "", lit, "Alpha")
        base = lit
    mel.connect_material_property(base, "", MP.MP_BASE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 150)
    r.set_editor_property("r", float(rough))
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mt = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 250)
    mt.set_editor_property("r", float(metal))
    mel.connect_material_property(mt, "", MP.MP_METALLIC)
    if emit:
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 350)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * emit, rgb[1] * emit, rgb[2] * emit, 1.0))
        mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def build_materials():
    reused = made = 0
    for key, (path, name, rgb, rough, metal, emit) in MAT_SPEC.items():
        mat = None
        for p in ((path, path.replace("/MI/MI_SF_", "/M_SF_")) if path else ()):
            if p and unreal.EditorAssetLibrary.does_asset_exist(p):
                mat = unreal.load_asset(p)
                if mat is not None:
                    break
        if mat is None:
            if path:
                log(f"  material {key}: {path} missing, making {name}")
            mat = make_mat(name, rgb, rough, metal, emit, soft=key in ("linen", "charcoal"))
            made += 1
        else:
            reused += 1
        M[key] = mat
    log(f"materials: {reused} reused from main, {made} made in {ASSETS}")


# ------------------------------------------------------------------ instancing
_sds = [None]


def tf(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(float(sx), float(sy), float(sz)))


def ism_actor(label, sm, mats, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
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
    for i, m_ in enumerate(mats):
        if m_ is not None:
            comp.set_material(i, m_)
    comp.set_editor_property("cast_shadow", shadow)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts the attach
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            mel.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Queues instances by (material, mesh, shadow); each queue becomes one ISM actor. Sizes in cm."""

    def __init__(self):
        self.q = {}

    def add(self, mk, mesh, t, shadow=True):
        self.q.setdefault((mk, mesh, shadow), []).append(t)

    def box(self, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        if sx < 0.1 or sy < 0.1 or sz < 0.1:
            return                                      # never a zero-size piece
        self.add(mk, CUBE, tf(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0), shadow)

    def cyl(self, mk, x, y, z0, z1, r, shadow=True):
        h = abs(z1 - z0)
        if h < 0.1 or r < 0.05:
            return
        self.add(mk, CYL, tf(x, y, (z0 + z1) / 2.0, 0.0, 0.0, 0.0, r / 50.0, r / 50.0, h / 100.0), shadow)

    def sph(self, mk, x, y, z, rx, ry, rz, yaw=0.0, shadow=True):
        self.add(mk, SPHERE, tf(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0), shadow)

    def mesh(self, mk, path, x, y, z, yaw=0.0, s=1.0, sz=None, pitch=0.0, roll=0.0, shadow=True):
        self.add(mk, path, tf(x, y, z, yaw, pitch, roll, s, s, s if sz is None else sz), shadow)

    def flush(self):
        n = 0
        for (mk, mesh, shadow), ts in sorted(self.q.items(), key=lambda kv: (str(kv[0][0]), kv[0][1], kv[0][2])):
            short = mesh.split("/")[-1].replace("SM_", "")
            label = f"{mk or 'own'}_{short}" + ("" if shadow else "_ns")
            ism_actor(label, mesh, [M[mk]] if mk else [], ts, shadow)
            n += len(ts)
        log(f"instanced {n} pieces in {len(self.q)} actors")
        count("instances", n)
        self.q = {}


B = Batch()
BAYN = [0]


# ------------------------------------------------------------------ lights and text
def point_light(label, x, y, z, cd, radius, color=(255, 190, 130)):
    lamp = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = lamp.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(cd))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255))
    c.set_editor_property("cast_shadows", False)
    lamp.set_actor_label(P + label)
    lamp.set_folder_path(FOLDER + "/Lights")
    count("lights")
    return lamp


_TEXT = [None, False]


def text_at(label, text, x, y, z, yaw, size, color=(255, 236, 205)):
    """A lit TextRender (its own actor); it reads from the side its +x faces."""
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", text)
    except Exception:  # noqa: BLE001
        c.set_text(text)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log(f"  text alignment not set for {label}: {e}")
    if not _TEXT[1]:
        _TEXT[1] = True
        if unreal.EditorAssetLibrary.does_asset_exist(TEXT_MAT):
            _TEXT[0] = unreal.load_asset(TEXT_MAT)
        else:
            log(f"  {TEXT_MAT} missing: signs use the default text material")
    if _TEXT[0] is not None:
        c.set_editor_property("text_material", _TEXT[0])
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Signs")
    count("signs")
    return a


# ------------------------------------------------------------------ ring geometry
def rp(th, o):
    x, y, _n = DP.at(th, o)
    return (x, y)


def nyaw(th):
    return DP.at(th, 0.0)[2]


def off(d):
    """Ring offset at depth d behind the shopfront line."""
    return FRONT + SIDE * d


def unit2(v):
    n = math.hypot(v[0], v[1]) or 1.0
    return (v[0] / n, v[1] / n)


def ring_box(mk, th0, th1, o0, o1, z0, z1, pad=1.0, shadow=True):
    """A box over the ring tile between angles th0..th1 and offsets o0..o1 (no gaps along the ring)."""
    p00, p10, p01, p11 = rp(th0, o0), rp(th1, o0), rp(th0, o1), rp(th1, o1)
    m0 = ((p00[0] + p01[0]) / 2.0, (p00[1] + p01[1]) / 2.0)
    m1 = ((p10[0] + p11[0]) / 2.0, (p10[1] + p11[1]) / 2.0)
    u = unit2((m1[0] - m0[0], m1[1] - m0[1]))
    v = (-u[1], u[0])
    cx = (p00[0] + p10[0] + p01[0] + p11[0]) / 4.0
    cy = (p00[1] + p10[1] + p01[1] + p11[1]) / 4.0
    w = max(abs((p10[0] - p00[0]) * u[0] + (p10[1] - p00[1]) * u[1]),
            abs((p11[0] - p01[0]) * u[0] + (p11[1] - p01[1]) * u[1])) + pad
    d = max(abs((p01[0] - p00[0]) * v[0] + (p01[1] - p00[1]) * v[1]),
            abs((p11[0] - p10[0]) * v[0] + (p11[1] - p10[1]) * v[1]))
    B.box(mk, cx, cy, (z0 + z1) / 2.0, w, d, z1 - z0, math.degrees(math.atan2(u[1], u[0])), shadow=shadow)


def ring_run(mk, th0, th1, dth, o0, o1, z0, z1, pad=0.4, shadow=False):
    """A strip of ring tiles; every other tile sits 0.3 cm higher, so the overlaps never share a face."""
    for i, (a, b) in enumerate(ring_steps(th0, th1, dth)):
        lift = 0.3 if i % 2 else 0.0
        ring_box(mk, a, b, o0, o1, z0 + lift, z1 + lift, pad=pad, shadow=shadow)


def ring_steps(th0, th1, dth):
    n = max(1, int(math.ceil(abs(th1 - th0) / dth)))
    return [(th0 + (th1 - th0) * i / n, th0 + (th1 - th0) * (i + 1) / n) for i in range(n)]


def ring_slab(mk, th0, th1, o0, o1, ztop, thick, dth=2.0, do=200.0, shadow=False):
    """A slab over a ring strip: 2-degree facets x 2 m bands. Odd tiles sit 0.6 cm higher so overlapping corners of
    neighbouring tiles never share a top face."""
    nb = max(1, int(math.ceil(abs(o1 - o0) / do)))
    for i, (a, b) in enumerate(ring_steps(th0, th1, dth)):
        for j in range(nb):
            oa = o0 + (o1 - o0) * j / nb
            ob = o0 + (o1 - o0) * (j + 1) / nb
            lift = 0.6 if (i + j) % 2 else 0.0
            ring_box(mk, a, b, oa, ob, ztop - thick + lift, ztop + lift, shadow=shadow)


def ring_aabbs(th0, th1, o0, o1, z0, z1, dth=2.0, do=300.0):
    out = []
    nb = max(1, int(math.ceil(abs(o1 - o0) / do)))
    for a, b in ring_steps(th0, th1, dth):
        for j in range(nb):
            oa = o0 + (o1 - o0) * j / nb
            ob = o0 + (o1 - o0) * (j + 1) / nb
            pts = [rp(a, oa), rp(b, oa), rp(a, ob), rp(b, ob)]
            out.append((min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts),
                        z0, z1))
    return out


class Fr:
    """A local frame: +x into the building (away from the river), +y to its left, z absolute."""

    def __init__(self, x, y, yaw):
        self.x, self.y, self.yaw = x, y, yaw
        r = math.radians(yaw)
        self.c, self.s = math.cos(r), math.sin(r)

    def w(self, lx, ly):
        return (self.x + self.c * lx - self.s * ly, self.y + self.s * lx + self.c * ly)

    def local(self, wx, wy):
        dx, dy = wx - self.x, wy - self.y
        return (dx * self.c + dy * self.s, -dx * self.s + dy * self.c)

    def sub(self, lx, ly, yaw=0.0):
        x, y = self.w(lx, ly)
        return Fr(x, y, self.yaw + yaw)

    def box(self, mk, x0, x1, y0, y1, z0, z1, pitch=0.0, roll=0.0, shadow=True):
        x, y = self.w((x0 + x1) / 2.0, (y0 + y1) / 2.0)
        B.box(mk, x, y, (z0 + z1) / 2.0, abs(x1 - x0), abs(y1 - y0), abs(z1 - z0), self.yaw, pitch, roll, shadow)

    def boxc(self, mk, lx, ly, lz, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        x, y = self.w(lx, ly)
        B.box(mk, x, y, lz, sx, sy, sz, self.yaw + yaw, pitch, roll, shadow)

    def cyl(self, mk, lx, ly, z0, z1, r, shadow=True):
        x, y = self.w(lx, ly)
        B.cyl(mk, x, y, z0, z1, r, shadow)

    def hcyl(self, mk, lx, ly, lz, length, r, along="y", shadow=True):
        """A horizontal cylinder centred at lx, ly, lz, its axis along the frame's y (or x)."""
        x, y = self.w(lx, ly)
        if along == "y":
            B.add(mk, CYL, tf(x, y, lz, self.yaw, 0.0, 90.0, r / 50.0, r / 50.0, length / 100.0), shadow)
        else:
            B.add(mk, CYL, tf(x, y, lz, self.yaw, 90.0, 0.0, r / 50.0, r / 50.0, length / 100.0), shadow)

    def sph(self, mk, lx, ly, lz, rx, ry, rz, shadow=True):
        x, y = self.w(lx, ly)
        B.sph(mk, x, y, lz, rx, ry, rz, self.yaw, shadow)

    def mesh(self, mk, path, lx, ly, lz, yaw=0.0, s=1.0, sz=None, pitch=0.0, roll=0.0, shadow=True):
        x, y = self.w(lx, ly)
        B.mesh(mk, path, x, y, lz, self.yaw + yaw, s, sz, pitch, roll, shadow)

    def light(self, label, lx, ly, z, cd, radius, color=(255, 190, 130)):
        x, y = self.w(lx, ly)
        return point_light(label, x, y, z, cd, radius, color)

    def aabbs(self, x0, x1, y0, y1, z0, z1, step=400.0):
        """Plan-axis-aligned boxes tiling a local rectangle (tight enough for city_clear on a rotated footprint)."""
        nx = max(1, int(math.ceil(abs(x1 - x0) / step)))
        ny = max(1, int(math.ceil(abs(y1 - y0) / step)))
        out = []
        for i in range(nx):
            for j in range(ny):
                a0, a1 = x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx
                b0, b1 = y0 + (y1 - y0) * j / ny, y0 + (y1 - y0) * (j + 1) / ny
                pts = [self.w(a, b) for a in (a0, a1) for b in (b0, b1)]
                out.append((min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts),
                            max(p[1] for p in pts), z0, z1))
        return out


def bay_frame(th0, th1, o):
    """Frame on the chord between two ring points: origin at the chord middle, +x into the building, +y along the
    chord from th0 to th1 or the reverse (whichever keeps +y to the left of +x)."""
    p0, p1 = rp(th0, o), rp(th1, o)
    d = unit2((p1[0] - p0[0], p1[1] - p0[1]))
    nx, ny = d[1], -d[0]
    n_th = math.radians(nyaw((th0 + th1) / 2.0))
    into = (math.cos(n_th) * SIDE, math.sin(n_th) * SIDE)
    if nx * into[0] + ny * into[1] < 0:
        nx, ny = -nx, -ny
    f = Fr((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, math.degrees(math.atan2(ny, nx)))
    return f, math.hypot(p1[0] - p0[0], p1[1] - p0[1])


def seg(mk, mesh, p0, p1, r, shadow=True):
    """A z-up mesh 100 cm tall, radius 50 (centred), stretched from p0 (its bottom) to p1 (its top)."""
    dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    if ln < 0.5:
        return
    pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
    yaw = math.degrees(math.atan2(dy, dx))
    B.add(mk, mesh, tf((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0, yaw, pitch, 0.0,
                       r / 50.0, r / 50.0, ln / 100.0), shadow)


def quad_box(mk, p00, p10, p01, p11, z0, z1, pad=1.0, shadow=False):
    """A box over a plan quad: p00-p10 one edge along the run, p01-p11 the other (as ring_box, any four corners)."""
    m0 = ((p00[0] + p01[0]) / 2.0, (p00[1] + p01[1]) / 2.0)
    m1 = ((p10[0] + p11[0]) / 2.0, (p10[1] + p11[1]) / 2.0)
    u = unit2((m1[0] - m0[0], m1[1] - m0[1]))
    v = (-u[1], u[0])
    cx = (p00[0] + p10[0] + p01[0] + p11[0]) / 4.0
    cy = (p00[1] + p10[1] + p01[1] + p11[1]) / 4.0
    w = max(abs((p10[0] - p00[0]) * u[0] + (p10[1] - p00[1]) * u[1]),
            abs((p11[0] - p01[0]) * u[0] + (p11[1] - p01[1]) * u[1])) + pad
    d = max(abs((p01[0] - p00[0]) * v[0] + (p01[1] - p00[1]) * v[1]),
            abs((p11[0] - p10[0]) * v[0] + (p11[1] - p10[1]) * v[1]))
    B.box(mk, cx, cy, (z0 + z1) / 2.0, w, d, z1 - z0, math.degrees(math.atan2(u[1], u[0])), shadow=shadow)


# ------------------------------------------------------------------ the tapering island units
# The island ring narrows inward: a unit 21 m wide at its front is about 17 m wide at its back. A line of fixed angle on
# the ring is straight (district_plan.at is linear in the offset), so each unit's two joint lines are straight lines in
# its frame, and its side walls, floor and ceiling follow them.
def side_y(u, sgn, x):
    """Local y of the joint line on the unit's sgn side (+1 left, -1 right) at local depth x."""
    (x0, y0), (x1, y1) = u.side[sgn]
    return y0 + (y1 - y0) * (x - x0) / (x1 - x0)


def hw(u, x, inset=WALL_T):
    """Clear half width at depth x: the nearer joint line, less the wall (and any inset)."""
    return min(side_y(u, 1, x), -side_y(u, -1, x)) - inset


def wall_seg(u, mk, sgn, x0, x1, t0, t1, z0, z1, shadow=True):
    """A slab along joint line sgn from local depth x0 to x1, t0..t1 cm inside the line (measured square to it)."""
    y0, y1 = side_y(u, sgn, x0), side_y(u, sgn, x1)
    ln = math.hypot(x1 - x0, y1 - y0)
    sf = u.f.sub((x0 + x1) / 2.0, (y0 + y1) / 2.0, math.degrees(math.atan2(y1 - y0, x1 - x0)))
    a, b = -sgn * t0, -sgn * t1                       # inward is -sgn in the slab's own y
    sf.box(mk, -ln / 2.0, ln / 2.0, min(a, b), max(a, b), z0, z1, shadow=shadow)


def wall_frame(u, sgn, x, d):
    """A frame d cm inside joint line sgn at local depth x, its +x square to that wall, into the room."""
    ang = math.atan2(side_y(u, sgn, 1000.0) - side_y(u, sgn, 0.0), 1000.0)
    n = (sgn * math.sin(ang), -sgn * math.cos(ang))
    return u.f.sub(x + n[0] * d, side_y(u, sgn, x) + n[1] * d, math.degrees(math.atan2(n[1], n[0])))


def room_aabbs(u, x0, x1, z0, z1, step=300.0, grow=15.0):
    """Plan boxes over the wedge between the joint lines from depth x0 to x1 (each strip as wide as its wide end)."""
    out = []
    n = max(1, int(math.ceil((x1 - x0) / step)))
    for i in range(n):
        a = x0 + (x1 - x0) * i / n
        b = x0 + (x1 - x0) * (i + 1) / n
        h = max(hw(u, a, -grow), hw(u, b, -grow))
        out.extend(u.f.aabbs(a, b, -h, h, z0, z1, step=step))
    return out


# ------------------------------------------------------------------ plaza geometry
def ell_r(th_deg, o):
    """Distance from the loop centre to the ring point at angle th (offset o), and its direction in degrees."""
    x, y = rp(th_deg, o)
    return math.hypot(x - DP.LOOP_C[0], y - DP.LOOP_C[1]), math.degrees(math.atan2(y - DP.LOOP_C[1], x - DP.LOOP_C[0]))


def polar(r, deg):
    a = math.radians(deg)
    return (DP.LOOP_C[0] + r * math.cos(a), DP.LOOP_C[1] + r * math.sin(a))


def garden_pt(th, t):
    """The garden ring between the round core (t 0, radius RC) and the promenade's inside edge (t 1, offset PROM_O),
    on the straight radial line through the ring point at angle th."""
    ro, d = ell_r(th, PROM_O)
    return polar(RC + (ro - RC) * t, d)


# ------------------------------------------------------------------ furniture (each faces its frame's +x)
def legs4(f, mk, x0, x1, y0, y1, z0, z1, t=4.0):
    for lx in (x0 + t, x1 - t):
        for ly in (y0 + t, y1 - t):
            f.box(mk, lx - t / 2, lx + t / 2, ly - t / 2, ly + t / 2, z0, z1, shadow=False)


def sofa(f, z, length, cloth, cush=None, depth=92.0, back_h=78.0, legs="bmetal"):
    """Sofa with its seat facing +x: the real lounge sofa mesh when it is there, else plinth, seat and back cushions
    with 1 cm gaps, arms and metal legs."""
    if length >= 150.0 and unreal.EditorAssetLibrary.does_asset_exist(SOFA_MESH):
        # kt_furn_sofa_lounge: 210 x 90 x 90, pivot at the floor, its seat faces +y at yaw 0 (tower_lobby.py), so
        # yaw - 90 faces the frame's +x; its length then runs along the frame's y, as the box sofa's did.
        x, y = f.w(0.0, 0.0)
        B.mesh(cloth, SOFA_MESH, x, y, z, yaw=f.yaw - 90.0)
        count("sofas_real")
        return
    cush = cush or cloth
    arm = 18.0
    hl = length / 2.0
    hd = depth / 2.0
    legs4(f, legs, -hd + 4, hd - 4, -hl + 4, hl - 4, z, z + 9)
    f.box(cloth, -hd, hd, -hl, hl, z + 9, z + 30)
    n = max(1, int(round((length - 2 * arm) / 80.0)))
    cw = (length - 2 * arm) / n
    for i in range(n):
        y0 = -hl + arm + i * cw + 0.5
        f.box(cush, -hd + 24, hd - 1, y0, y0 + cw - 1.0, z + 30, z + 44)
        f.box(cush, -hd + 9, -hd + 25, y0, y0 + cw - 1.0, z + 44, z + back_h - 4, pitch=0.0)
    f.box(cloth, -hd, -hd + 10, -hl + arm, hl - arm, z + 30, z + back_h)
    for sgn in (-1.0, 1.0):
        f.box(cloth, -hd, hd, sgn * (hl - arm), sgn * hl, z + 30, z + 62)
    count("seats", n)


def armchair(f, z, cloth, cush=None):
    if unreal.EditorAssetLibrary.does_asset_exist(ARMCHAIR_MESH):
        # kt_furn_armchair_lounge: pivot at the floor, faces +x at yaw 0 (f10_waiting_area.py's face_deg convention)
        x, y = f.w(0.0, 0.0)
        B.mesh(cloth, ARMCHAIR_MESH, x, y, z, yaw=f.yaw)
        count("armchairs_real")
        return
    sofa(f, z, 88.0, cloth, cush, depth=86.0, back_h=80.0)


def low_table(f, z, sx, sy, top="blackstone", base="bmetal", h=40.0, round_=False):
    if round_:
        f.cyl(top, 0.0, 0.0, z + h - 4.0, z + h, sx / 2.0)
        f.cyl(base, 0.0, 0.0, z, z + h - 4.0, sx * 0.18, shadow=False)
        f.cyl(base, 0.0, 0.0, z, z + 2.0, sx * 0.30, shadow=False)
    else:
        f.box(top, -sx / 2, sx / 2, -sy / 2, sy / 2, z + h - 4.0, z + h)
        f.box(base, -sx / 2 + 12, sx / 2 - 12, -sy / 2 + 12, sy / 2 - 12, z, z + h - 4.0, shadow=False)
    # what actually sits on a lounge table: a candle in a glass and a shallow stone bowl, both inside the top
    ox = max(0.0, min(sx * 0.20, sx / 2.0 - 16.0))
    f.cyl("glass_up", -ox, 0.0, z + h, z + h + 9.0, 4.6, shadow=False)
    f.cyl("ivory", -ox, 0.0, z + h, z + h + 7.5, 3.6, shadow=False)              # the wax inside the glass
    f.sph("flame", -ox, 0.0, z + h + 10.5, 1.4, 1.4, 2.5, shadow=False)          # a teardrop flame
    f.cyl("stone_lt", ox, 0.0, z + h, z + h + 3.0, 9.0, shadow=False)
    f.cyl("blackstone", ox, 0.0, z + h + 3.0, z + h + 3.2, 7.8, shadow=False)
    count("table_dressing", 2)


def rug(f, x0, x1, y0, y1, z, mk):
    if unreal.EditorAssetLibrary.does_asset_exist(RUG_MESH):
        # kt_furn_rug_office: 240 x 160 flat on the floor, pivot at its centre (tower_lobby.py's scale convention)
        cx, cy = f.w((x0 + x1) / 2.0, (y0 + y1) / 2.0)
        # 0.5 cm over the floor: the rug is a flat plane and would flicker on the floor slab at the same height
        B.add(mk, RUG_MESH, tf(cx, cy, z + 0.5, f.yaw, 0.0, 0.0, abs(x1 - x0) / 240.0, abs(y1 - y0) / 160.0, 1.0),
              False)
        count("rugs_real")
        return
    f.box(mk, x0, x1, y0, y1, z + 0.3, z + 1.3, shadow=False)


def floor_lamp(f, lx, ly, z, h=165.0):
    if unreal.EditorAssetLibrary.does_asset_exist(LAMP_MESH):
        # kt_furn_lamp_floor: 180 tall, pivot at the floor, round; scaled to the height the old lamp had
        x, y = f.w(lx, ly)
        B.mesh(None, LAMP_MESH, x, y, z, yaw=f.yaw, s=h / 180.0, shadow=False)
        count("lamps_real")
        return
    f.cyl("bmetal", lx, ly, z, z + 2.0, 16.0, shadow=False)
    f.cyl("bmetal", lx, ly, z + 2.0, z + h - 30.0, 1.4, shadow=False)
    f.cyl("linen", lx, ly, z + h - 34.0, z + h, 22.0, shadow=False)
    f.cyl("disc", lx, ly, z + h - 35.0, z + h - 34.0, 20.0, shadow=False)


def pendant(f, lx, ly, ceil_z, drop=95.0, r=16.0, shade="bmetal"):
    f.cyl("bmetal", lx, ly, ceil_z - drop + 22.0, ceil_z, 0.6, shadow=False)
    f.cyl(shade, lx, ly, ceil_z - drop, ceil_z - drop + 22.0, r, shadow=False)
    f.cyl("disc", lx, ly, ceil_z - drop - 0.6, ceil_z - drop, r - 2.0, shadow=False)


def chair(f, z, seat="charcoal", frame="bmetal"):
    """Dining or cafe chair facing +x: the real moulded-shell chair when it is there, else box seat and back."""
    if unreal.EditorAssetLibrary.does_asset_exist(CHAIR_MESH):
        # SM_f9_side_chair: +x faces forward at yaw 0 (city_shops.py's kit convention), pivot at the floor
        x, y = f.w(0.0, 0.0)
        B.mesh(seat, CHAIR_MESH, x, y, z, yaw=f.yaw)
        count("chairs_real")
        return
    legs4(f, frame, -22, 22, -22, 22, z, z + 43, t=3.0)
    f.box(seat, -22, 22, -22, 22, z + 43, z + 49)
    f.box(seat, -24, -19, -21, 21, z + 49, z + 88)


def stool(f, z, seat="charcoal", h=76.0):
    if unreal.EditorAssetLibrary.does_asset_exist(STOOL_MESH):
        # SM_f9_stool_back: +x faces forward at yaw 0, pivot at the floor
        x, y = f.w(0.0, 0.0)
        B.mesh(seat, STOOL_MESH, x, y, z, yaw=f.yaw)
        count("stools_real")
        return
    f.cyl("bmetal", 0.0, 0.0, z, z + 1.5, 21.0, shadow=False)
    f.cyl("steel", 0.0, 0.0, z + 1.5, z + h - 6.0, 2.5, shadow=False)
    f.cyl("steel", 0.0, 0.0, z + 24.0, z + 26.0, 16.0, shadow=False)
    f.cyl(seat, 0.0, 0.0, z + h - 6.0, z + h, 19.0)
    f.box(seat, -20, -16, -14, 14, z + h, z + h + 24.0)


def plant(f, lx, ly, z, rng, h=150.0, r=26.0, pot="planter"):
    f.cyl(pot, lx, ly, z, z + 62.0, r)
    f.cyl("soil", lx, ly, z + 62.0, z + 63.0, r - 3.0, shadow=False)
    f.cyl("black", lx, ly, z + 63.0, z + h * 0.55, 2.2, shadow=False)
    for i in range(4):
        s = rng.uniform(0.55, 0.85)
        f.mesh("leaf", LEAF_A if i % 2 else LEAF_B, lx + rng.uniform(-12, 12), ly + rng.uniform(-12, 12),
               z + h * (0.55 + 0.13 * i), yaw=rng.uniform(0, 360), s=s, sz=s * 0.9, shadow=False)


def planter_box(f, lx, ly, z, length, width, rng, h=58.0, mat="planter", along="y"):
    """A long planter (length along frame y, or x), soil just under the rim, a row of leaf clumps."""
    if along == "y":
        f.box(mat, lx - width / 2, lx + width / 2, ly - length / 2, ly + length / 2, z, z + h)
        f.box("soil", lx - width / 2 + 4, lx + width / 2 - 4, ly - length / 2 + 4, ly + length / 2 - 4, z + h - 4,
              z + h - 3, shadow=False)
    else:
        f.box(mat, lx - length / 2, lx + length / 2, ly - width / 2, ly + width / 2, z, z + h)
        f.box("soil", lx - length / 2 + 4, lx + length / 2 - 4, ly - width / 2 + 4, ly + width / 2 - 4, z + h - 4,
              z + h - 3, shadow=False)
    n = max(2, int(length / 45.0))
    for i in range(n):
        t = -length / 2 + (i + 0.5) * length / n
        px, py = (lx, ly + t) if along == "y" else (lx + t, ly)
        s = rng.uniform(0.45, 0.62)
        f.mesh("leaf", LEAF_A if rng.random() < 0.5 else LEAF_B, px + rng.uniform(-5, 5), py + rng.uniform(-5, 5),
               z + h + rng.uniform(10, 22), yaw=rng.uniform(0, 360), s=s, sz=s * 0.8, shadow=False)


# ------------------------------------------------------------------ bar, fireplace and the features
def bar(f, z, length, top, front, ceil_z, rng):
    """Bar counter along the frame's y, customers on +x. Back bar 185 cm behind (frame x -185 is the wall)."""
    hl = length / 2.0
    f.box("black", -32, 26, -hl, hl, z, z + 8)                               # recessed black plinth
    f.box(front, -35, 28, -hl, hl, z + 8, z + 101)                          # counter body
    n = int(length / 13.0)
    for i in range(n):                                                      # fluted front
        y = -hl + (i + 0.5) * length / n
        f.box(front, 28, 31, y - 4.0, y + 4.0, z + 12, z + 98, shadow=False)
    f.box(top, -40, 36, -hl - 3, hl + 3, z + 101, z + 106)                   # stone top, 6 cm overhang
    f.box("strip", 31.5, 32.5, -hl + 10, hl - 10, z + 99, z + 100.5, shadow=False)   # glow under the overhang
    for gy in (-hl + 55.0, -hl + 100.0, hl - 85.0):                          # glasses set out on the counter
        f.cyl("glass_up", 18.0, gy, z + 106.0, z + 117.0, 3.4, shadow=False)
        f.cyl("glass", 18.0, gy, z + 117.0, z + 118.0, 3.4, shadow=False)
    f.cyl("bottle", 8.0, hl - 45.0, z + 106.0, z + 136.0, 3.8, shadow=False)
    f.hcyl("steel", 44, 0.0, z + 22.0, length - 30.0, 2.5)                    # foot rail
    for y in (-hl + 20, 0.0, hl - 20):
        f.box("steel", 30, 44, y - 1.5, y + 1.5, z + 20.5, z + 23.5, shadow=False)
    # back bar against the wall: cabinet, three lit glass shelves, a smoked mirror, bottles
    f.box("black", -185, -130, -hl, hl, z, z + 92)
    f.box(top, -187, -126, -hl - 2, hl + 2, z + 92, z + 96)
    f.box("glass_up", -186, -183, -hl, hl, z + 96, z + 236)
    for k, sz in enumerate((132.0, 172.0, 212.0)):
        f.box("glass", -183, -158, -hl + 10, hl - 10, z + sz, z + sz + 2.0, shadow=False)
        f.box("strip", -183, -181, -hl + 10, hl - 10, z + sz - 1.5, z + sz, shadow=False)
        nb = int((length - 30) / 11.0)
        for i in range(nb):
            if rng.random() < 0.12:
                continue
            y = -hl + 15 + i * 11.0
            hb = rng.uniform(24.0, 31.0)
            f.cyl("bottle", -170 + rng.uniform(-4, 4), y, z + sz + 2.0, z + sz + 2.0 + hb, 3.6, shadow=False)
            f.cyl("bottle", -170, y, z + sz + 2.0 + hb, z + sz + 10.0 + hb, 1.3, shadow=False)
            count("bottles")
    f.box("bmetal", -186, -130, -hl - 4, -hl, z, z + 240)                    # end posts of the back bar
    f.box("bmetal", -186, -130, hl, hl + 4, z, z + 240)
    for i in range(int(length / 140.0)):
        pendant(f, 0.0, -hl + 70 + i * 140.0, ceil_z, drop=105.0, r=13.0)
    # stools facing the counter
    k = int((length - 40) / 62.0)
    for i in range(k):
        y = -hl + 20 + (i + 0.5) * (length - 40) / k
        stool(f.sub(82, y, 180.0), z)
    count("bar_stools", k)


def fireplace(f, z, ceil_z, stone="stone_lt"):
    """Chimney breast against a wall behind the frame origin (frame x 0 is its face, the room is +x)."""
    f.box(stone, -60, 0, -150, 150, z, ceil_z)
    f.box("black", -1, 1.5, -95, 95, z + 42, z + 112)                        # black glass firebox
    f.box("flame", 1.5, 2.2, -82, 82, z + 50, z + 66, shadow=False)          # flame line
    f.box("strip", 1.5, 2.5, -84, 84, z + 46, z + 49, shadow=False)          # embers
    f.box("blackstone", 0, 50, -170, 170, z, z + 10)                         # hearth
    f.box(stone, 0, 14, -165, 165, z + 140, z + 147)                         # mantel shelf
    for ly in (-120.0, 120.0):
        f.box("bmetal", 3, 6, ly - 10, ly + 10, z + 175, z + 205, shadow=False)   # sconces
        f.box("disc", 6, 6.6, ly - 7, ly + 7, z + 178, z + 202, shadow=False)


def seating_group(f, z, cloth, accent, rugm, rng, facing=-1.0):
    """Sofa, two armchairs, a low table and a rug: the sofa faces the frame's +x * facing."""
    sgn = facing
    rug(f, -170, 170, -150, 150, z, rugm)
    sofa(f.sub(120 * -sgn, 0.0, 0.0 if sgn > 0 else 180.0), z, 220.0, cloth)
    for s2 in (-1.0, 1.0):
        armchair(f.sub(-115 * -sgn, s2 * 60.0, 180.0 if sgn > 0 else 0.0), z, accent)
    low_table(f, z, 120.0, 62.0)
    f.cyl("blackstone", 120 * -sgn, 140.0, z, z + 50.0, 22.0)               # side table
    floor_lamp(f, 120 * -sgn, -142.0, z)
    count("groups")


def side_group(f, xs, ym, z, v):
    """A sofa at xs facing +x (the fire or the stage), two armchairs facing each other across a round table."""
    rug(f, xs - 60.0, xs + 330.0, ym - 230.0, ym + 230.0, z, v["rug"])
    sofa(f.sub(xs, ym, 0.0), z, 220.0, v["cloth"])
    for sgn in (-1.0, 1.0):
        armchair(f.sub(xs + 170.0, ym + sgn * 150.0, -sgn * 90.0), z, v["accent"])
    low_table(f.sub(xs + 170.0, ym), z, 110.0, 64.0, round_=True)
    count("groups")


def grand_piano(f, z):
    """Grand piano, keyboard on +x, a bench in front."""
    f.box("lacquer", -110, 40, -74, 74, z + 62, z + 92)
    f.cyl("lacquer", -110, 0.0, z + 62, z + 91.5, 74.0)
    f.box("lacquer", -60, 40, -73, 73, z + 92, z + 94.5, roll=0.0)
    lid = math.radians(38.0)                                                       # lid hinged on the bass side
    f.boxc("lacquer", -70.0, -74.0 + 74.0 * math.cos(lid), z + 95.5 + 74.0 * math.sin(lid), 160.0, 148.0, 2.0,
           roll=-38.0, shadow=False)
    f.box("lacquer", -62, -60, 39, 41, z + 94.5, z + 94.5 + 113.0 * math.tan(lid) - 2.0, shadow=False)  # lid prop
    f.box("ivory", 40, 58, -60, 60, z + 72, z + 76)
    for i in range(36):
        if i % 7 in (2, 6):
            continue
        y = -58 + i * 3.3
        f.box("lacquer", 46, 58, y, y + 1.6, z + 76, z + 77.2, shadow=False)
    f.box("lacquer", 38, 60, -74, 74, z + 60, z + 72)
    for lx, ly in ((20.0, -62.0), (20.0, 62.0), (-150.0, 0.0)):
        f.cyl("lacquer", lx, ly, z, z + 62.0, 5.0)
    f.box("lacquer", 85, 120, -40, 40, z + 44, z + 50)
    f.box("charcoal", 86, 119, -39, 39, z + 50, z + 54)
    legs4(f, "lacquer", 85, 120, -40, 40, z, z + 44)


def wine_wall(f, z, width, rng):
    """Floor-to-ceiling glass wine wall on a wall behind the frame origin (room on +x)."""
    hw = width / 2.0
    f.box("black", -40, 0, -hw, hw, z, z + 300)
    f.box("bmetal", -40, 2, -hw - 6, -hw, z, z + 304)
    f.box("bmetal", -40, 2, hw, hw + 6, z, z + 304)
    f.box("bmetal", -40, 2, -hw - 6, hw + 6, z + 300, z + 306)
    rows = 14
    cols = int(width / 14.0)
    for r in range(rows):
        lz = z + 20 + r * 19.0
        f.box("strip", -38, -36, -hw + 4, hw - 4, lz - 2.0, lz - 1.0, shadow=False)
        for c in range(cols):
            if rng.random() < 0.1:
                continue
            ly = -hw + (c + 0.5) * width / cols
            f.hcyl("bottle", -12.0, ly, lz + 5.0, 26.0, 3.7, along="x", shadow=False)
            count("bottles")
    f.box("glass", 1, 3, -hw, hw, z, z + 300, shadow=False)


def bookcase(f, z, width, rng, h=250.0):
    """Built-in shelves of books on a wall behind the frame origin."""
    hw = width / 2.0
    f.box("black", -35, 0, -hw, hw, z, z + h)
    books = ("cnavy", "cgreen", "linen", "charcoal", "black")
    for k in range(5):
        sz = z + 30 + k * 45.0
        f.box("bmetal", -35, 1, -hw, hw, sz - 2, sz, shadow=False)
        y = -hw + 4
        while y < hw - 8:
            bw = rng.uniform(2.6, 5.0)
            bh = rng.uniform(26.0, 36.0)
            if rng.random() < 0.08:
                y += 12.0
                continue
            f.box(books[rng.randrange(len(books))], -26, -3, y, y + bw, sz, sz + bh, shadow=False)
            y += bw + 0.3
            count("books")


def stage(f, z, width, ceil_z):
    """Jazz stage on a wall behind the frame origin: riser, an upright piano, a mic and a stool, a lit backdrop."""
    hw = width / 2.0
    f.box("black", 0, 260, -hw, hw, z, z + 32)
    f.box("bmetal", 258, 262, -hw, hw, z + 2, z + 32, shadow=False)
    f.box("cnavy", -3, 0, -hw, hw, z, ceil_z)                               # velvet backdrop
    f.box("strip", 0, 1.5, -hw + 10, hw - 10, ceil_z - 18, ceil_z - 16, shadow=False)
    f.box("lacquer", 20, 85, -hw + 40, -hw + 190, z + 32, z + 160)          # upright piano
    f.box("ivory", 85, 105, -hw + 50, -hw + 180, z + 100, z + 104)
    f.box("lacquer", 85, 110, -hw + 46, -hw + 184, z + 96, z + 100)
    for ly in (40.0, -60.0):
        f.cyl("bmetal", 170, ly, z + 32, z + 34, 14.0, shadow=False)
        f.cyl("steel", 170, ly, z + 34, z + 182, 1.2, shadow=False)
        f.sph("bmetal", 170, ly, z + 186, 4.0, 4.0, 6.0, shadow=False)
    stool(f.sub(140, 140, 180.0), z + 32, seat="black")


def banquette(f, z, length, cloth, rng, ceil_z, table_top="blackstone"):
    """Banquette against a wall behind the frame origin (room on +x): tufted back, tables, chairs opposite."""
    hl = length / 2.0
    f.box("black", 0, 58, -hl, hl, z, z + 10)
    f.box(cloth, 0, 62, -hl, hl, z + 10, z + 46)
    f.box(cloth, 0, 16, -hl, hl, z + 46, z + 118)
    n = int(length / 55.0)
    for i in range(n):                                                      # tufted back panels
        y0 = -hl + i * length / n + 0.5
        f.box(cloth, 16, 22, y0, y0 + length / n - 1.0, z + 50, z + 114)
    f.box("bmetal", 0, 18, -hl, hl, z + 118, z + 121, shadow=False)
    k = int(length / 165.0)
    for i in range(k):
        y = -hl + (i + 0.5) * length / k
        tf_ = f.sub(108, y)
        tf_.box(table_top, -32, 32, -32, 32, z + 72, z + 76)
        tf_.cyl("bmetal", 0.0, 0.0, z, z + 72, 4.0, shadow=False)
        tf_.box("bmetal", -22, 22, -22, 22, z, z + 2, shadow=False)
        chair(f.sub(178, y, 180.0), z)
        pendant(f, 108, y, ceil_z, drop=120.0, r=11.0, shade="steel")
        count("booth_tables")


# ------------------------------------------------------------------ the gelato counter and the shop fittings
def gelato_case(c, z, cl, rng):
    """Gelato counter along frame c's y, customers on +x: an ivory body, two rows of steel pans heaped with gelato
    under a sloped glass front and a lit glass canopy, a stainless back ledge with cones."""
    hl = cl / 2.0
    c.box("black", -32, 36, -hl, hl, z, z + 8)                               # recessed plinth
    c.box("ivory", -35, 40, -hl, hl, z + 8, z + 92)                          # body
    c.box("strip", 40.0, 41.0, -hl + 10, hl - 10, z + 10, z + 12, shadow=False)   # glow at the toe
    c.box("stone_lt", -40, 46, -hl - 3, hl + 3, z + 92, z + 96)              # deck
    c.box("steel", -30, 30, -hl + 6, hl - 6, z + 96, z + 97, shadow=False)   # well liner
    ntub = max(4, int((cl - 40.0) / 33.0))
    for row, tx in enumerate((-14.0, 15.0)):
        for i in range(ntub):
            ty = -hl + 20.0 + (i + 0.5) * (cl - 40.0) / ntub
            c.box("steel", tx - 13.5, tx + 13.5, ty - 15.0, ty + 15.0, z + 97, z + 104, shadow=False)
            c.sph(FLAVOURS[(i * 2 + row * 3 + rng.randrange(2)) % len(FLAVOURS)], tx, ty, z + 104.5,
                  12.5, 14.0, 6.5 + rng.uniform(0, 2.0))
            count("gelato_pans")
    c.boxc("glass", 33.0, 0.0, z + 115.5, 46.0, cl, 1.2, pitch=-58.4, shadow=False)   # sloped front glass
    c.box("glass", -30, 22, -hl, hl, z + 135, z + 136.2, shadow=False)                  # canopy shelf
    c.box("strip", -2, 0, -hl + 8, hl - 8, z + 133.5, z + 135, shadow=False)            # light under the canopy
    for sgn in (-1.0, 1.0):
        c.box("steel", -32, 46, sgn * hl - 1.5, sgn * hl + 1.5, z + 96, z + 136, shadow=False)   # end cheeks
    # back ledge (a 75 cm aisle behind the case) with cone stacks and a register
    c.box("steel", -150, -115, -hl, hl, z, z + 92)
    c.box("stone_lt", -152, -113, -hl - 2, hl + 2, z + 92, z + 95)
    for i in range(4):
        cy = -hl + 40.0 + i * 26.0
        for k in range(5):
            c.cyl("g_van", -133.0, cy, z + 95 + k * 3.2, z + 98 + k * 3.2, 3.2 + k * 0.1, shadow=False)
    c.box("black", -141, -125, hl - 70, hl - 40, z + 95, z + 120, shadow=False)


def shop_fittings(u, f, z, xb, pw, rng):
    """The middle of a small shop, by its style (job 56's plinths and rail, or a florist, books, jewels, perfume)."""
    st = u.v["style"]
    n = max(2, int(pw / 300.0))
    if st == "books":
        bookcase(f.sub(xb - 35.0, 0.0, 180.0), z, pw - 40.0, rng)
        for sgn in (-1.0, 1.0):                                   # shelves down both side walls
            bookcase(wall_frame(u, sgn, 420.0, WALL_T + 35.0), z, 300.0, rng, h=230.0)
        t = f.sub(330.0, 0.0)                                     # a long table of books
        t.box("lacquer", -60, 60, -150, 150, z + 72, z + 77)
        legs4(t, "bmetal", -58, 58, -148, 148, z, z + 72, t=5.0)
        for i in range(10):
            t.box(rng.choice(("cnavy", "cgreen", "linen", "charcoal")), -40 + (i % 2) * 44, -4 + (i % 2) * 44,
                  -140 + i * 28, -118 + i * 28, z + 77, z + 80 + rng.uniform(2, 6), shadow=False)
        return
    for i in range(n):
        py = -pw / 2 + (i + 0.5) * pw / n
        pl = f.sub(330.0, py)
        if st == "florist":                                       # stepped stands of potted flowers
            for k, (hx, hz) in enumerate(((40.0, 40.0), (20.0, 80.0), (0.0, 120.0))):
                pl.box("stone_lt", -hx - 20, -hx + 20, -55 + 2 * k, 55 - 2 * k, z, z + hz)   # no shared side faces
                for j in (-30.0, 0.0, 30.0):
                    plant(pl, -hx, j, z + hz - 40.0, rng, h=95.0, r=13.0, pot="ivory")
                    s = rng.uniform(0.32, 0.42)
                    pl.mesh(rng.choice(("bloomw", "bloomp")), LEAF_A, -hx + rng.uniform(-4, 4), j, z + hz + 52.0,
                            yaw=rng.uniform(0, 360), s=s, sz=s * 0.8, shadow=False)
            continue
        h = rng.choice((60.0, 85.0, 110.0))
        pl.box("stone_lt", -40, 40, -40, 40, z, z + h)
        pl.box("blackstone", -42, 42, -42, 42, z + h, z + h + 3.0)
        if st == "jewel":                                         # a lit glass case on the plinth
            pl.box("glass", -36, 36, -36, 36, z + h + 3.0, z + h + 33.0, shadow=False)
            pl.box("linen", -30, 30, -30, 30, z + h + 3.0, z + h + 5.0, shadow=False)
            pl.box("strip", -30, 30, -1, 1, z + h + 31.0, z + h + 32.0, shadow=False)
            for j in range(3):
                pl.sph("ivory", -14 + j * 14, rng.uniform(-10, 10), z + h + 8.0, 3.0, 3.0, 3.0, shadow=False)
        elif st == "perfume":                                     # a little skyline of bottles
            for j in range(7):
                bx, by = rng.uniform(-28, 28), rng.uniform(-28, 28)
                bh = rng.uniform(9.0, 18.0)
                pl.box(rng.choice(("glass", "glass_up", "ivory")), bx - 3.5, bx + 3.5, by - 2.5, by + 2.5,
                       z + h + 3.0, z + h + 3.0 + bh, shadow=False)
                pl.cyl("steel", bx, by, z + h + 3.0 + bh, z + h + 6.0 + bh, 1.6, shadow=False)
        elif st == "rack":
            pl.box(rng.choice(("cnavy", "linen", "charcoal")), -12, 12, -20, 20, z + h + 3.0, z + h + 9.0, shadow=False)
        elif st == "display":
            pl.cyl(rng.choice(("linen", "black", "ivory")), 0.0, 0.0, z + h + 3.0, z + h + 34.0, 11.0, shadow=False)
        else:
            pl.box("linen", -2, 2, -30, 30, z + h + 3.0, z + h + 63.0, shadow=False)
    if st == "rack":
        rl = min(600.0, pw - 100.0)
        rr = f.sub(520.0, 0.0)
        rr.hcyl("steel", 0.0, 0.0, z + 165.0, rl, 1.6)
        for sgn in (-1.0, 1.0):
            rr.cyl("steel", 0.0, sgn * rl / 2.0, z, z + 165.0, 1.6, shadow=False)
        for i in range(14):
            gy = -rl / 2.0 + 20.0 + i * (rl - 40.0) / 13.0
            rr.box(rng.choice(("cnavy", "linen", "charcoal", "cgreen")), -24, 24, gy - 1.5, gy + 1.5,
                   z + 70.0, z + 160.0, shadow=False)


# ------------------------------------------------------------------ plaza furniture
def bench(x, y, z, yaw, length=240.0):
    """A backless limestone bench along its frame's y: a recessed black plinth, a 14 cm seat slab, a glow under it."""
    f = Fr(x, y, yaw)
    hl = length / 2.0
    f.box("blackstone", -18, 18, -hl + 18, hl - 18, z, z + 31)
    f.box("stone_lt", -26, 26, -hl, hl, z + 31, z + 45)
    for sgn in (-1.0, 1.0):
        f.box("strip", sgn * 18.5 - 0.5, sgn * 18.5 + 0.5, -hl + 22, hl - 22, z + 29, z + 30.5, shadow=False)
    count("benches")


def lantern(x, y, z, label=None, h=420.0):
    """A black lantern post: base, slim pole, a frosted glowing lantern with corner posts, a cap and finial."""
    B.cyl("bmetal", x, y, z, z + 14.0, 15.0)
    B.cyl("bmetal", x, y, z + 14.0, z + h, 5.5)
    B.cyl("bmetal", x, y, z + h, z + h + 6.0, 12.0)
    B.box("disc", x, y, z + h + 28.0, 24.0, 24.0, 44.0, shadow=False)
    for sx in (-13.0, 13.0):
        for sy in (-13.0, 13.0):
            B.box("bmetal", x + sx, y + sy, z + h + 28.0, 3.0, 3.0, 46.0, shadow=False)
    B.box("bmetal", x, y, z + h + 52.0, 36.0, 36.0, 4.0)
    B.cyl("bmetal", x, y, z + h + 54.0, z + h + 64.0, 5.0, shadow=False)
    if label:
        point_light(label, x, y, z + h + 20.0, 160.0, 1400.0)
    count("lanterns")


def bollard(x, y, z):
    B.cyl("bmetal", x, y, z, z + 78.0, 9.0)
    B.cyl("disc", x, y, z + 62.0, z + 72.0, 9.4, shadow=False)
    B.cyl("bmetal", x, y, z + 78.0, z + 81.0, 10.5, shadow=False)
    count("bollards")


def palm_planter(x, y, z, rng, r=95.0):
    B.cyl("stone_mid", x, y, z, z + 58.0, r)
    B.cyl("blackstone", x, y, z + 58.0, z + 62.0, r + 3.0, shadow=False)
    B.cyl("soil", x, y, z + 62.0, z + 63.0, r - 6.0, shadow=False)
    if unreal.EditorAssetLibrary.does_asset_exist(PALM):
        B.mesh(None, PALM, x, y, z + 58.0, yaw=rng.uniform(0, 360), s=rng.uniform(0.95, 1.15))
    else:
        tree(x, y, z + 58.0, rng, rng.uniform(420.0, 520.0))
    count("palms")


# ------------------------------------------------------------------ canopy trees (street_life's tree, ported)
TREE_SP = dict(crown=0.40, rz=0.30, fork=(0.36, 0.44), scaf=(4, 5), n=120)
RHO_T, RHO_L = 0.80, 0.62                    # the taper of street_life's trunk and limb meshes, per piece
_TM = {}


def tree_meshes():
    if not _TM:
        ok = all(unreal.EditorAssetLibrary.does_asset_exist(p) for p in (TRUNK, LIMB, FLARE))
        _TM.update(trunk=TRUNK if ok else CYL, limb=LIMB if ok else CYL, flare=FLARE if ok else CYL)
        if not ok:
            log("  street_life's tree meshes are missing: trunks and limbs use plain cylinders")
    return _TM


def _lerp(p, q, t):
    return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, p[2] + (q[2] - p[2]) * t)


def _add(p, v, k=1.0):
    return (p[0] + v[0] * k, p[1] + v[1] * k, p[2] + v[2] * k)


def chain(mesh, pts, r0, rho):
    """Limb pieces through pts, the radius shrinking by rho per piece (the mesh tapers by the same ratio), each run
    3 % past its end so the joints close."""
    r = r0
    for i in range(len(pts) - 1):
        seg("bark", mesh, pts[i], _lerp(pts[i], pts[i + 1], 1.03), r)
        r *= rho


def tree(x, y, g, rng, H):
    """A canopy tree with its foot at (x, y, g): root flare, leaning trunk, scaffold limbs with sub-limbs and twigs,
    leaf clusters on the twigs and through an ellipsoid crown."""
    tm = tree_meshes()
    sp = TREE_SP
    lk = "leaf_s%d" % rng.randrange(4)
    R = H * sp["crown"] * rng.uniform(0.92, 1.08)
    Rz = H * sp["rz"]
    zc = g + H - Rz
    az = rng.uniform(0.0, 2.0 * math.pi)
    fork_h = H * rng.uniform(*sp["fork"])
    lean = fork_h * math.tan(math.radians(rng.uniform(0.8, 3.2)))
    F = (x + math.cos(az) * lean, y + math.sin(az) * lean, g + fork_h)
    cx, cy = F[0], F[1]
    rb = H * 0.0215 * rng.uniform(0.86, 1.14)
    seg("bark", tm["flare"], (x, y, g - 10.0), (x, y, g + 60.0), rb * 0.98)
    mid = (x + (F[0] - x) * 0.5, y + (F[1] - y) * 0.5, g + fork_h * 0.5)
    chain(tm["trunk"], [(x, y, g + 55.0), mid, F], rb, RHO_T)
    r_fork = rb * RHO_T ** 2
    clusters = []

    def clamp_in(p):
        q = ((p[0] - cx) / R, (p[1] - cy) / R, (p[2] - zc) / Rz)
        d = math.sqrt(q[0] * q[0] + q[1] * q[1] + q[2] * q[2])
        if d <= 0.95:
            return p
        k = 0.95 / d
        return (cx + q[0] * k * R, cy + q[1] * k * R, zc + q[2] * k * Rz)

    ns = rng.randint(*sp["scaf"])
    a0 = rng.uniform(0.0, 2.0 * math.pi)
    for i in range(ns):
        a = a0 + 2.0 * math.pi * i / ns + rng.uniform(-0.4, 0.4)
        h = rng.uniform(0.55, 0.9)
        tz = zc + Rz * rng.uniform(0.0, 0.85) * math.sqrt(max(0.05, 1.0 - h * h))
        tip = (cx + math.cos(a) * R * h, cy + math.sin(a) * R * h, tz)
        ln = math.sqrt((tip[0] - F[0]) ** 2 + (tip[1] - F[1]) ** 2 + (tip[2] - F[2]) ** 2)
        p1 = _add(_lerp(F, tip, 0.38), (rng.uniform(-1, 1) * ln * 0.07, rng.uniform(-1, 1) * ln * 0.07, ln * 0.06))
        p2 = _add(_lerp(F, tip, 0.72), (rng.uniform(-1, 1) * ln * 0.06, rng.uniform(-1, 1) * ln * 0.06, ln * 0.02))
        pts = [F, p1, p2, tip]
        rs = max(r_fork * rng.uniform(0.62, 0.78), 3.0)
        chain(tm["limb"], pts, rs, RHO_L)
        clusters.append((tip[0], tip[1], tip[2] + 10.0, rng.uniform(1.0, 1.3)))
        for _s in range(rng.randint(2, 3)):                       # sub-limbs, each with a twig
            t = rng.uniform(0.45, 0.85)
            si = min(2, int(t * 3.0))
            st = _lerp(pts[si], pts[si + 1], t * 3.0 - si)
            out = (st[0] - cx, st[1] - cy)
            ol = math.hypot(out[0], out[1]) or 1.0
            rd = (rng.gauss(0, 1), rng.gauss(0, 1), abs(rng.gauss(0, 1)) * 0.7)
            rl = math.sqrt(rd[0] ** 2 + rd[1] ** 2 + rd[2] ** 2) or 1.0
            ln2 = rng.uniform(0.22, 0.4) * R
            d = (out[0] / ol * 0.6 + rd[0] / rl * 0.8, out[1] / ol * 0.6 + rd[1] / rl * 0.8, rd[2] / rl * 0.8 + 0.1)
            dl = math.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2) or 1.0
            end = clamp_in(_add(st, d, ln2 / dl))
            rr = max(rs * (RHO_L ** (si + 1)) * 0.6, 2.4)
            chain(tm["limb"], [st, _lerp(st, end, 0.5), end], rr, RHO_L)
            td = (rng.gauss(0, 1), rng.gauss(0, 1), abs(rng.gauss(0, 1)) * 0.5)
            tdl = math.sqrt(td[0] ** 2 + td[1] ** 2 + td[2] ** 2) or 1.0
            te = clamp_in(_add(end, td, rng.uniform(45.0, 90.0) / tdl))
            chain(tm["limb"], [end, te], max(rr * 0.5, 1.8), RHO_L)
            clusters.append((te[0], te[1], te[2] + 8.0, rng.uniform(0.85, 1.2)))
    guard = 0
    while len(clusters) < sp["n"] and guard < 4000:               # fill the crown's shell, fewer underneath
        guard += 1
        d = (rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))
        dl = math.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2)
        if dl < 1e-3:
            continue
        rf = rng.uniform(0.62, 1.0) ** 0.35
        p = (cx + d[0] / dl * R * rf, cy + d[1] / dl * R * rf, zc + d[2] / dl * Rz * rf)
        if p[2] < zc - Rz * 0.55 and rng.random() < 0.8:
            continue
        clusters.append((p[0], p[1], p[2], rng.uniform(1.0, 1.5)))
    sz = math.sqrt(H / 900.0)
    for (px, py, pz, s) in clusters:
        s *= sz
        B.add(lk, LEAF_A if rng.random() < 0.5 else LEAF_B,
              tf(px, py, pz, rng.uniform(0.0, 360.0), rng.uniform(-22.0, 22.0), rng.uniform(-22.0, 22.0),
                 s, s * rng.uniform(0.9, 1.1), s * rng.uniform(0.62, 0.86)), True)
    count("trees")
    count("leaf_clusters", len(clusters))
    return rb


# ------------------------------------------------------------------ the units
VIBES = {
    "solenne": dict(name="Solenne", sub="PIANO LOUNGE", wall="pnavy", wains="black", ceil="black", floor="stone_mid",
                    cloth="cnavy", accent="linen", rug="charcoal", top="blackstone", front="black", feature="piano"),
    "glasshouse": dict(name="The Glasshouse", sub="GARDEN LOUNGE", wall="sage", wains="stone_lt", ceil="ceiling",
                       floor="stone", cloth="cgreen", accent="linen", rug="charcoal", top="stone_lt", front="stone_lt",
                       feature="garden"),
}
OTHERS = {
    "gelato": dict(kind="gelato", name="Gelateria Azzurra", sub="GELATO", wall="stone_lt", awn="awn_cream"),
    "coffee_a": dict(kind="coffee", name="Kettle & Isle", sub="TEA HOUSE", wall="sage", awn="awn_green"),
    "coffee_b": dict(kind="coffee", name="Larkspur Bakehouse", sub="BAKERY CAFE", wall="stone_lt", awn="awn_cream"),
    "coffee_c": dict(kind="coffee", name="Morning Tide", sub="COFFEE ROASTERS", wall="stone_lt", awn="black"),
    "coffee_d": dict(kind="coffee", name="Halfmoon Espresso", sub="ESPRESSO BAR", wall="pnavy", awn="awn_cream"),
    "coffee_e": dict(kind="coffee", name="The Quiet Oar", sub="COFFEE & BOOKS", wall="sage", awn="black"),
    "shop_a": dict(kind="shop", name="Maison Ilse", sub="BOUTIQUE", wall="stone_lt", awn="black", style="rack",
                   plate="plate_rack"),
    "shop_b": dict(kind="shop", name="Saltglass Ceramics", sub="CERAMICS", wall="stone_lt", awn="awn_cream",
                   style="display", plate="plate_display"),
    "shop_c": dict(kind="shop", name="Petalwood", sub="FLORIST", wall="sage", awn="awn_green", style="florist",
                   plate="plate_display"),
    "shop_d": dict(kind="shop", name="Noor Perfumery", sub="PERFUMERY", wall="stone_lt", awn="black",
                   style="perfume", plate="plate_display"),
    "shop_e": dict(kind="shop", name="Ondine", sub="SWIM & RESORT", wall="stone_lt", awn="awn_cream", style="rack",
                   plate="plate_rack"),
    "shop_f": dict(kind="shop", name="Cartouche", sub="STATIONERY", wall="pnavy", awn="black", style="display",
                   plate="plate_display"),
    "shop_g": dict(kind="shop", name="Lumiere Fine Jewels", sub="JEWELLERY", wall="stone_lt", awn="black",
                   style="jewel", plate="plate_gallery"),
    "shop_h": dict(kind="shop", name="Folio & Fern", sub="BOOKS", wall="pgreen", awn="awn_green", style="books",
                   plate="plate_display"),
    "shop_i": dict(kind="shop", name="Atelier Brume", sub="COUTURE", wall="stone_lt", awn="black", style="rack",
                   plate="plate_rack"),
    "shop_j": dict(kind="shop", name="Kestrel Optics", sub="EYEWEAR", wall="stone_lt", awn="awn_cream",
                   style="jewel", plate="plate_gallery"),
    "shop_k": dict(kind="shop", name="Galleria Isola", sub="GALLERY", wall="stone_lt", awn="black", style="gallery",
                   plate="plate_gallery"),
    "shop_l": dict(kind="shop", name="Halden Home", sub="HOME", wall="stone_lt", awn="awn_cream", style="display",
                   plate="plate_display"),
    "shop_m": dict(kind="shop", name="Velvet Lane", sub="ACCESSORIES", wall="pnavy", awn="black", style="rack",
                   plate="plate_rack"),
    "shop_n": dict(kind="shop", name="Sable & Salt", sub="LEATHER GOODS", wall="stone_lt", awn="black",
                   style="display", plate="plate_display"),
}
# Each island plot arc (counter-clockwise from the east bridge) and its units in order. The two lounge arcs, beside the
# west and east bridges, hold two wide units; the rest three.
ARC_UNITS = [
    ["coffee_a", "shop_a", "shop_b"],            # 6..39
    ["gelato", "shop_c", "coffee_b"],            # 51..84, the falls side
    ["shop_d", "coffee_c", "shop_e"],            # 96..129
    ["shop_f", "shop_g", "coffee_d"],            # 141..174
    ["solenne", "shop_h"],                       # 186..219, by the west bridge
    ["coffee_e", "shop_i", "shop_j"],            # 231..264
    ["shop_k", "shop_l", "shop_m"],              # 276..309
    ["shop_n", "glasshouse"],                    # 321..354, by the east bridge
]


class Unit:
    pass


def plan_units():
    """Split every island plot arc into its units, each with its bay joints, frame, joint lines and use."""
    units = []
    if len(PLOTS) != len(ARC_UNITS):
        log(f"note: district_plan has {len(PLOTS)} island plots, this script plans {len(ARC_UNITS)}; units repeat")
    for ai, (a0, a1) in enumerate(PLOTS):
        keys = ARC_UNITS[ai % len(ARC_UNITS)]
        n = len(keys)
        pts = [rp(a0 + (a1 - a0) * i / 40.0, FRONT) for i in range(41)]
        arc = sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(40))
        for k in range(n):
            u = Unit()
            u.key = keys[k]
            u.th0 = a0 + (a1 - a0) * k / n
            u.th1 = a0 + (a1 - a0) * (k + 1) / n
            u.last_in_arc = (k == n - 1)
            u.thm = (u.th0 + u.th1) / 2.0
            p0, p1 = rp(u.th0, FRONT), rp(u.th1, FRONT)
            u.wf = math.hypot(p1[0] - p0[0], p1[1] - p0[1])            # front chord
            nb = max(3, int(round(arc / n / BAY_TARGET)))
            u.joints = [u.th0 + (u.th1 - u.th0) * i / nb for i in range(nb + 1)]
            ox, oy = rp(u.thm, FRONT)
            u.f = Fr(ox, oy, nyaw(u.thm) + 180.0)                       # +x into the island
            # the two joint lines in the unit frame: which angle lies on the +y side
            la = [u.f.local(*rp(u.th0, off(d))) for d in (0.0, -DEPTH)]
            lb = [u.f.local(*rp(u.th1, off(d))) for d in (0.0, -DEPTH)]
            if la[0][1] < 0:
                la, lb = lb, la
                u.th_side = {1: u.th1, -1: u.th0}
            else:
                u.th_side = {1: u.th0, -1: u.th1}
            u.side = {1: (la[0], la[1]), -1: (lb[0], lb[1])}
            # where the glass line meets each joint line (the front is curved, so the ends sit deeper than the middle)
            u.xg = {s: u.f.local(*rp(u.th_side[s], off(GLASS_O + 3.0)))[0] for s in (1, -1)}
            units.append(u)
    for i, u in enumerate(units):
        if u.key in VIBES:
            u.kind = "lounge"
            u.v = VIBES[u.key]
        else:
            u.v = OTHERS[u.key]
            u.kind = u.v["kind"]
        u.name = u.v["name"]
        u.rng = random.Random(5700 + i)
        u.idx = i
        nb = len(u.joints) - 1
        mid = nb // 2
        if u.kind == "lounge":
            u.open = {mid - 1, mid} if nb >= 4 else {mid}
        elif u.kind in ("coffee", "gelato"):
            u.open = {mid}
        else:
            u.open = set()
        u.door = mid if u.kind == "shop" else None
        u.xb = XB_LOUNGE if u.kind == "lounge" else (XB_SHALLOW if u.kind in ("coffee", "gelato") else XB_SHOP)
    return units


# ------------------------------------------------------------------ checks (all before anything is built)
def in_site(x, y):
    x0, x1, y0, y1 = DP.RW_SITE
    return x0 <= x <= x1 and y0 <= y <= y1 and y < -9000.0


def first_blocker(clear, boxes, margin=5.0):
    for b in boxes:
        why = clear.blocked_by(*b, margin=margin)
        if why:
            return why
    return None


DIG_TOL = 30.0           # the dug ground under a room may sit at most this far over the shop floor top
_WORLD = []


def land_z(x, y, top, bottom):
    """Top of whatever is solid at x, y between `top` and `bottom`, the landscape included: city_clear's ground()
    traces past Landscape actors, so it can't tell dug ground from a hole. Only World Partition's HLOD stand-ins are
    traced past. None when nothing is there (a miss counts as not dug)."""
    if not _WORLD:
        _WORLD.append(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world())
    ignore = []
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(_WORLD[0], unreal.Vector(x, y, top), unreal.Vector(x, y, bottom),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
                                                   unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None
        t = h.to_tuple()
        if not t[0]:
            return None
        a = t[9] if len(t) > 9 else None
        if a is not None and ("HLOD" in a.get_class().get_name() or "HLOD" in a.get_actor_label()):
            ignore.append(a)
            continue
        return t[5].z
    return None


def footprint_points(u):
    """Plan points over the room's footprint, between its joint lines from the shopfront line to the back wall: the
    four corners (40-60 cm in) and the middle."""
    dth = min(0.4, (u.th1 - u.th0) * 0.1)
    pts = [rp(t, off(d)) for t in (u.th0 + dth, u.th1 - dth) for d in (60.0, u.xb - 40.0)]
    return pts + [rp(u.thm, off(u.xb / 2.0))]


def check_unit(clear, u):
    """Fills u.ok, u.patio_ok, u.top_ok and u.ztop (street level over the unit). Logs every refusal. The room needs
    its footprint dug down to the walkway (job 54 lowers only the river and walkways; the PC digs the island plots)
    and its street terrace, which is the roof over the dug footprint, so a unit without either is skipped."""
    u.ok = u.patio_ok = u.top_ok = False
    u.ztop = None
    tag = f"unit {u.idx} {u.name} ({u.th0:.1f}..{u.th1:.1f} deg)"
    corners = [rp(t, o) for t in (u.th0, u.th1) for o in (off(-PATIO_D), off(-DEPTH))]
    if not all(in_site(x, y) for x, y in corners):
        log(f"skip {tag}: outside RW_SITE")
        return
    wx, wy = rp(u.thm, off(-200.0))
    gw = land_z(wx, wy, G + 300.0, WALK_Z - 500.0)          # job 54's lowered landscape, or job 55's walkway on it
    if gw is None or abs(gw - WALK_Z) > 60.0:
        log(f"skip {tag}: walkway in front traces at {gw if gw is None else round(gw)} (want about {WALK_Z:.0f}): "
            f"the river isn't carved here yet (job 54)")
        return
    # city_clear skips the landscape (as an obstacle and in ground()), so a room under undug ground would pass every
    # box check: trace its footprint with land_z, which hits the landscape. From over the street down to below the
    # walkway, the first thing hit must be at or under the shop floor + DIG_TOL; a miss means nothing is there.
    gs = [land_z(x, y, G + 300.0, WALK_Z - 500.0) for x, y in footprint_points(u)]
    if any(g is None or g > FZ + DIG_TOL for g in gs):
        log(f"rw_island: unit {u.idx} footprint not excavated, skipped ({u.name}, {u.th0:.1f}..{u.th1:.1f} deg, "
            f"offsets {FRONT:.0f}..{off(u.xb + 15.0):.0f}: ground traces at "
            + ", ".join("nothing" if g is None else f"{g:.0f}" for g in gs)
            + f"; want {FZ + DIG_TOL:.0f} or lower)")
        return
    bx, by = rp(u.thm, off(-DEPTH + 150.0))
    gb = land_z(bx, by, G + 300.0, G - 500.0)
    if gb is None or abs(gb - G) > 80.0:
        log(f"skip {tag}: the plaza behind the plot traces at {gb if gb is None else round(gb)} "
            f"(want about {G:.0f})")
        return
    front = ring_aabbs(u.th0, u.th1, off(0.0), off(80.0), FZ + 20.0, CORN0)
    why = first_blocker(clear, front)
    if why and not why.startswith("rwb_"):
        log(f"skip {tag}: shopfront line blocked by {why}")
        return
    if why:
        log(f"WARNING {tag}: the banks job's island wall ({why}) already stands across this shopfront; the front is "
            f"built on the same line, so they overlap. PC: hide that wall span, or rerun rw_banks after rw_island so "
            f"it leaves the fronts open.")
    why = first_blocker(clear, room_aabbs(u, 90.0, u.xb + 15.0, FZ + 20.0, CEIL - 10.0))
    if why:
        log(f"skip {tag}: room blocked by {why}")
        return
    # the street terrace over the unit, level with the plaza it meets at island_ring (street level, as job 55's island
    # coping): the roof over the dug footprint, so the unit isn't built without it
    why = first_blocker(clear, ring_aabbs(u.th0, u.th1, off(0.0), off(-DEPTH), gb + 20.0, gb + 500.0))
    if why:
        log(f"skip {tag}: the street terrace that roofs it is blocked by {why}")
        return
    u.ok = u.top_ok = True
    u.ztop = gb
    patio = ring_aabbs(u.th0 + 0.5, u.th1 - 0.5, off(-PATIO_D), off(-5.0), PZ + 15.0, FZ + 320.0)
    why = first_blocker(clear, patio)
    if why:
        log(f"no patio for {tag}: blocked by {why}")
    else:
        u.patio_ok = True


# ------------------------------------------------------------------ the arcade front
def pier(th, mk="stone"):
    """Stone pier centred on a joint of the ring, its face on the shopfront line; base, sconce."""
    x, y = rp(th, off(PIER_D / 2.0))
    yaw = nyaw(th) + 90.0
    B.box(mk, x, y, (FZ - 3.0 + ZE0) / 2.0, PIER_W, PIER_D, ZE0 - FZ + 3.0, yaw)
    bx, by = rp(th, off(PIER_D / 2.0 - 4.5))                # plinth: proud at the front, short of the pier's back
    B.box("blackstone", bx, by, FZ + 16.0, PIER_W + 10.0, PIER_D + 3.0, 38.0, yaw)
    sx, sy = rp(th, off(-4.0))
    B.box("bmetal", sx, sy, FZ + 200.0, 14.0, 8.0, 30.0, yaw, shadow=False)
    lx, ly = rp(th, off(-8.2))
    B.box("disc", lx, ly, FZ + 200.0, 9.0, 0.6, 22.0, yaw, shadow=False)
    count("piers")


def bay(u, k, mode):
    """One arcade bay between joints k and k+1: arch, spandrels, entablature, cornice, glazing (open, closed, door)."""
    th0, th1 = u.joints[k], u.joints[k + 1]
    f, chord = bay_frame(th0, th1, FRONT)
    s = chord / 2.0 - PIER_W / 2.0                          # clear half-span
    R = (s * s + RISE * RISE) / (2.0 * RISE)
    zc = CROWN - R
    a0 = math.asin(min(1.0, s / R))
    vt = 24.0
    nv = 12
    for i in range(nv):                                     # voussoirs: a smooth stone arch ring, 3 cm proud
        a = -a0 + (2 * a0) * (i + 0.5) / nv
        rr = R + vt / 2.0
        uu = rr * math.sin(a)
        zz = zc + rr * math.cos(a)
        ln = rr * (2 * a0 / nv) + 1.2
        f.boxc("stone_lt", 15.5, uu, zz, 37.0, ln, vt, roll=math.degrees(a))
    nsl = 24
    for i in range(nsl):                                    # spandrels above the arch, up into the entablature
        u0 = -s + 2 * s * i / nsl
        u1 = -s + 2 * s * (i + 1) / nsl
        u_in, u_out = min(abs(u0), abs(u1)), max(abs(u0), abs(u1))
        ext_in = zc + math.sqrt(max(0.0, (R + vt) ** 2 - u_in * u_in))     # extrados at the slice's crown side
        int_in = zc + math.sqrt(max(0.0, R * R - u_in * u_in))             # intrados there (the opening's edge)
        f.box("stone", 1.0, 33.0, u0, u1 + 0.4, ext_in - 8.0, ZE0 + 2.0)
        if u_out > u_in + 0.1:                              # a recessed fill behind the ring closes the steps
            f.box("stone", 20.0, 33.0, u0, u1 + 0.4, int_in + 0.5, ext_in - 7.0, shadow=False)
    # the keystone at the crown (its face 1 cm proud of the arch ring), a carved boss in each spandrel, and a
    # shadow reveal under the entablature
    f.box("stone_lt", -4.0, 30.0, -16.0, 16.0, CROWN - 1.0, ZE0 + 2.0)
    for sgn in (-1.0, 1.0):
        f.hcyl("stone_mid", 0.0, sgn * s * 0.55, CROWN + 18.0, 3.0, 11.0, along="x", shadow=False)
    ring_box("black", th0, th1, off(0.0), off(1.0), ZE0 - 1.2, ZE0 - 0.2, shadow=False)
    # entablature, architrave fillet and cornice (ring tiles so neighbours close); every other bay sits 0.3-0.6 cm
    # higher, so the overlaps where neighbouring bays meet never share a face
    BAYN[0] += 1
    lift = 0.6 if BAYN[0] % 2 else 0.0
    ring_box("stone_lt", th0, th1, off(0.0), off(50.0), ZE0 - lift / 2, CORN0)
    ring_box("stone_lt", th0, th1, off(-15.0), off(55.0), CORN0 - 1.0 + lift, G - 2.6 + lift)
    ring_box("stone", th0, th1, off(-3.0), off(0.0), ZE0 - lift / 2, ZE0 + 6.0 + lift / 2, shadow=False)
    # glazing (behind the piers)
    g0, g1 = GLASS_O, GLASS_O + 2.4
    if mode == "open":
        f.box("glass", g0, g1, -s, s, SPRING - 2.0, CROWN + 6.0, shadow=False)          # arched fanlight stays
        f.box("bmetal", g0 - 2, g1 + 2, -s, s, SPRING - 10.0, SPRING - 2.0, shadow=False)
        for sgn in (-1.0, 1.0):                                                         # folded leaves, stacked
            for j in range(4):
                uy = sgn * (s - 14.0 - j * 7.5)
                lf = f.sub(GLASS_O + 34.0, uy, 90.0 + sgn * (28.0 if j % 2 else -28.0))
                lf.box("glass", -1.2, 1.2, -29.0, 29.0, FZ + 12.0, SPRING - 14.0, shadow=False)
                lf.box("bmetal", -2.0, 2.0, -31.0, -27.0, FZ + 8.0, SPRING - 12.0, shadow=False)
                lf.box("bmetal", -2.0, 2.0, 27.0, 31.0, FZ + 8.0, SPRING - 12.0, shadow=False)
        f.box("bmetal", g0, g0 + 64.0, -s, s, SPRING - 14.0, SPRING - 10.0, shadow=False)  # top track over the stacks
    else:
        f.box("glass", g0, g1, -s, s, FZ + 12.0, CROWN + 6.0, shadow=False)
        f.box("bmetal", g0 - 2, g1 + 2, -s, s, FZ, FZ + 12.0)                          # bottom rail
        f.box("bmetal", g0 - 2, g1 + 2, -s, s, SPRING - 10.0, SPRING - 2.0, shadow=False)  # transom
        for i in range(1, 4):                                                           # bi-fold leaf stiles
            uy = -s + 2 * s * i / 4.0
            f.box("bmetal", g0 - 2.5, g1 + 2.5, uy - 2.5, uy + 2.5, FZ + 12.0, SPRING - 10.0, shadow=False)
        if mode == "door":
            for uy in (-14.0, 14.0):
                f.box("steel", g0 - 8.0, g0 - 6.0, uy - 1.2, uy + 1.2, FZ + 85.0, FZ + 160.0, shadow=False)
                f.box("steel", g0 - 8.0, g0 - 2.5, uy - 1.0, uy + 1.0, FZ + 88.0, FZ + 90.0, shadow=False)
                f.box("steel", g0 - 8.0, g0 - 2.5, uy - 1.0, uy + 1.0, FZ + 155.0, FZ + 157.0, shadow=False)
    # threshold and the soffit band behind the glass (closes the curved front against the straight room)
    ring_box("blackstone", th0, th1, off(0.0), off(GLASS_O + 40.0), FZ - 4.0 + lift / 2, FZ + 0.6 + lift / 2,
             shadow=False)
    ring_box("ceiling", th0, th1, off(20.0), off(80.0), CEIL - 5.0 - lift / 2, CEIL + 20.0, shadow=False)
    count("bays")


def sign_frieze(u):
    """Black metal sign panel in the frieze over the middle bays, the name in lit letters, a halo strip."""
    span = (u.th1 - u.th0) * 0.42
    a, b = u.thm - span, u.thm + span
    zf0, zf1 = ZE0 + 16.0, CORN0 - 6.0
    ring_run("bmetal", a, b, 1.5, off(-1.5), off(0.0), zf0, zf1)
    ring_run("strip", a, b, 1.5, off(-3.0), off(-1.5), zf1 - 2.0, zf1 - 1.0)
    x, y = rp(u.thm, off(-3.5))
    yaw = u.f.yaw + 180.0                                   # reads from the river
    short = len(u.name) < 16
    text_at(f"sign_{u.idx}", u.name.upper() if short else u.name, x, y, zf1 - 15.0, yaw, 26.0 if short else 21.0)
    x2, y2 = rp(u.thm, off(-3.6))
    text_at(f"sub_{u.idx}", u.v["sub"], x2, y2, zf0 + 6.0, yaw, 8.0, color=(230, 214, 186))


def build_front(u):
    nb = len(u.joints) - 1
    for k in range(nb):
        pier(u.joints[k])
    if u.last_in_arc:
        pier(u.joints[-1])
    for k in range(nb):
        mode = "open" if k in u.open else ("door" if k == u.door else "closed")
        bay(u, k, mode)
    sign_frieze(u)


# ------------------------------------------------------------------ rooms (tapering with the island)
X_FLOOR = GLASS_O + 20.0                     # floor and ceiling start; the curved threshold and soffit cover the front


def room_shell(u, xb, wall, ceil_m, floor_m, wains=None):
    """Floor, ceiling, side walls along the joint lines and a back wall, in the unit frame (x 0 at the shopfront)."""
    f = u.f
    # the front is curved (its ends sit deeper than its middle): the first metre or so of floor and ceiling are ring
    # tiles between the joint lines, so nothing pokes out past the glass at the ends; straight strips behind them
    x0 = max(u.xg.values()) + 40.0
    for (ta, tb) in ring_steps(u.th0, u.th1, 2.0):
        ring_box(floor_m, ta, tb, off(X_FLOOR), off(x0), FZ - 19.75, FZ + 0.25, pad=0.4, shadow=False)
        ring_box(ceil_m, ta, tb, off(78.0), off(x0), CEIL - 0.25, CEIL + 24.75, pad=0.4, shadow=False)
    n = max(1, int(math.ceil((xb + 15.0 - x0) / 100.0)))
    for i in range(n):                                   # 1 m strips, each edge kept under its own side wall
        a = x0 + (xb + 15.0 - x0) * i / n
        b = x0 + (xb + 15.0 - x0) * (i + 1) / n
        h = hw(u, (a + b) / 2.0, 8.0)
        lift = 0.2 if i % 2 else 0.0                     # the 4 mm overlaps never share a face
        f.box(floor_m, a, b + 0.4, -h, h, FZ - 20.0 + lift, FZ + lift, shadow=False)
        f.box(ceil_m, a, b + 0.4, -h, h, CEIL - lift, CEIL + 25.0 - lift, shadow=False)
    for s in (1, -1):                                   # side walls from the glass line at that end
        wall_seg(u, wall, s, u.xg[s], xb + 15.0, 0.0, WALL_T, FZ, CEIL)
    hb = hw(u, xb, 0.0)
    f.box(wall, xb, xb + 15.0, -hb, hb, FZ, CEIL)
    hi = hw(u, xb)
    if wains:
        for s in (1, -1):
            wall_seg(u, wains, s, u.xg[s] + 5.0, xb, WALL_T, WALL_T + 2.0, FZ, FZ + 105.0, shadow=False)
            wall_seg(u, wains, s, u.xg[s] + 5.0, xb, WALL_T, WALL_T + 3.0, FZ + 105.0, FZ + 108.0, shadow=False)
        f.box(wains, xb - 2.0, xb, -hi + 2.0, hi - 2.0, FZ, FZ + 105.0, shadow=False)
        f.box(wains, xb - 3.0, xb, -hi + 3.0, hi - 3.0, FZ + 105.0, FZ + 108.0, shadow=False)
    for s in (1, -1):                                   # cove light along the side walls and the back
        wall_seg(u, "strip", s, u.xg[s] + 5.0, xb - 4.0, WALL_T + 1.0, WALL_T + 4.0, CEIL - 14.0, CEIL - 12.0,
                 shadow=False)
    f.box("strip", xb - 4.0, xb - 1.0, -hi + 4.0, hi - 4.0, CEIL - 14.0, CEIL - 12.0, shadow=False)


def corner_plants(u, z, rng, h=200.0, r=30.0):
    for s in (1, -1):
        x = u.xg[s] + 70.0
        plant(u.f, x, side_y(u, s, x) - s * (WALL_T + 45.0), z, rng, h=h, r=r)


def lounge(u):
    f, v, rng = u.f, u.v, u.rng
    z = FZ
    XB = XB_LOUNGE
    room_shell(u, XB, v["wall"], v["ceil"], v["floor"], v["wains"])
    # the bar along the -y wall, square to it
    blen, bx0 = 600.0, 360.0
    bar(wall_frame(u, -1, bx0 + blen / 2.0, WALL_T + 185.0), z, blen, v["top"], v["front"], CEIL, rng)
    plant(wall_frame(u, -1, bx0 + blen + 80.0, WALL_T + 50.0), 0.0, 0.0, z, rng, h=180.0)
    for dx in (180.0, 290.0):
        armchair(wall_frame(u, -1, bx0 + blen + dx, WALL_T + 62.0), z, v["accent"])
    wall_frame(u, -1, bx0 + blen + 235.0, WALL_T + 67.0).cyl("blackstone", 0.0, 0.0, z, z + 50.0, 22.0)
    # booths along the +y wall, mirrors over them
    bq0, bq1 = 380.0, 1180.0
    banquette(wall_frame(u, 1, (bq0 + bq1) / 2.0, WALL_T), z, bq1 - bq0, v["cloth"], rng, CEIL)
    for lx in (440.0, 620.0, 800.0, 980.0, 1140.0):
        wall_seg(u, "glass_up", 1, lx - 60.0, lx + 60.0, WALL_T + 0.5, WALL_T + 2.0, z + 135.0, z + 225.0, shadow=False)
        wall_seg(u, "bmetal", 1, lx - 63.0, lx + 63.0, WALL_T, WALL_T + 1.5, z + 132.0, z + 228.0, shadow=False)

    def zone(x):                                        # the open floor between the bar's stools and the booths' chairs
        a, b = side_y(u, -1, x) + 340.0, side_y(u, 1, x) - 250.0
        return a, b, (a + b) / 2.0, b - a

    _a, _b, ymb, wmb = zone(XB - 300.0)
    feat = v["feature"]
    fireplace(f.sub(XB - 60.0, ymb, 180.0), z, CEIL, "stone_lt" if v["wall"] != "stone_lt" else "stone_mid")
    f.light(f"fire_{u.idx}", XB - 170.0, ymb, z + 60.0, 18.0, 380.0, (255, 140, 70))
    if feat == "garden":                                 # a planted wall either side of the fire
        for sgn in (-1.0, 1.0):
            pw_ = min(300.0, wmb / 2.0 - 190.0)
            if pw_ > 90.0:
                py = ymb + sgn * (175.0 + pw_ / 2.0)
                planter_box(f, XB - 30.0, py, z, pw_, 40.0, rng, h=70.0)
                f.box("pgreen", XB - 4.5, XB - 1.0, py - pw_ / 2.0, py + pw_ / 2.0, z + 70.0, CEIL - 20.0,
                      shadow=False)                       # in front of the wainscot's face and cap
                for k in range(int(pw_ / 40.0)):
                    for j in range(6):
                        s = rng.uniform(0.32, 0.44)
                        f.mesh("leaf", LEAF_A if (k + j) % 2 else LEAF_B, XB - 14.0 + rng.uniform(-4, 4),
                               py - pw_ / 2.0 + 20.0 + k * 40.0, z + 110.0 + j * 42.0 + rng.uniform(-8, 8),
                               yaw=rng.uniform(0, 360), s=s, sz=s * 0.8, shadow=False)
    side_group(f, XB - 500.0, ymb, z, v)
    # front-of-room seating groups (the piano lounge plays its grand in the first)
    _a, _b, ym, wm = zone(620.0)
    ys = [ym] if wm < 900.0 else [ym - wm / 4.0, ym + wm / 4.0]
    for i, gy in enumerate(ys):
        if feat == "piano" and i == 0:
            grand_piano(f.sub(640.0, gy, 180.0), z)
            f.light(f"piano_{u.idx}", 640.0, gy, CEIL - 50.0, 28.0, 420.0)
            continue
        seating_group(f.sub(620.0, gy), z, v["cloth"], v["accent"], v["rug"], rng, facing=-1.0)
    # window seats by the glass on the +y side, the host stand on the -y side, plants
    wy = side_y(u, 1, 210.0) - 270.0
    for sgn in (-1.0, 1.0):
        armchair(f.sub(210.0, wy + sgn * 58.0, 180.0), z, v["accent"])
    f.sub(262.0, wy).cyl("blackstone", 0.0, 0.0, z, z + 48.0, 20.0)
    hs = f.sub(235.0, side_y(u, -1, 235.0) + 200.0, 180.0)
    hs.box("black", -22, 22, -35, 35, z, z + 112)
    hs.box(v["top"], -25, 25, -38, 38, z + 112, z + 116)
    corner_plants(u, z, rng)
    plant(wall_frame(u, 1, XB - 70.0, WALL_T + 55.0), 0.0, 0.0, z, rng, h=210.0, r=30.0)
    if feat == "garden":                                 # The Glasshouse: more green down the room
        if len(ys) == 2:
            plant(f, 470.0, ym, z, rng, h=230.0, r=32.0)    # between the two front groups
        plant(wall_frame(u, -1, 310.0, WALL_T + 45.0), 0.0, 0.0, z, rng, h=190.0, r=26.0)   # before the bar
    # warm low light
    f.light(f"l_{u.idx}_a", 330.0, ym, CEIL - 45.0, 24.0, 700.0)
    f.light(f"l_{u.idx}_b", bx0 + blen / 2.0, side_y(u, -1, bx0 + blen / 2.0) + 230.0, CEIL - 45.0, 32.0, 620.0)
    f.light(f"l_{u.idx}_c", 760.0, ym, CEIL - 45.0, 28.0, 760.0)
    f.light(f"l_{u.idx}_d", 1080.0, ymb, CEIL - 45.0, 24.0, 700.0)
    f.light(f"l_{u.idx}_e", 780.0, side_y(u, 1, 780.0) - 130.0, CEIL - 50.0, 20.0, 560.0)
    count("walk_in_lounges")


def shallow_room(u):
    """Coffee house or gelato bar: a real, shallow walk-in room (counter, tables, a lit back wall)."""
    f, v, rng = u.f, u.v, u.rng
    z = FZ
    XB = XB_SHALLOW
    gel = v["kind"] == "gelato"
    room_shell(u, XB, v["wall"], "ceiling", "stone" if gel else "stone_mid", "stone_lt" if gel else None)
    pw = min(560.0, 2.0 * hw(u, XB) - 200.0)
    f.box("bmetal", XB - 6.0, XB, -pw / 2 - 6.0, pw / 2 + 6.0, z + 84.0, z + 326.0, shadow=False)
    f.box("plate_cafe" if not gel else "plate_display", XB - 7.0, XB - 1.0, -pw / 2, pw / 2, z + 90.0, z + 320.0,
          shadow=False)
    cx = 540.0
    cl = min(520.0, 2.0 * hw(u, cx) - 280.0)
    c = f.sub(cx, 0.0, 180.0)                                     # the counter faces the front (-x of the unit)
    if gel:
        gelato_case(c, z, cl, rng)
    else:
        c.box("black", -32, 26, -cl / 2, cl / 2, z, z + 8)
        c.box("stone_lt", -35, 28, -cl / 2, cl / 2, z + 8, z + 101)
        c.box("stone_lt", -40, 36, -cl / 2 - 3, cl / 2 + 3, z + 101, z + 106)
        c.box("strip", 31.5, 32.5, -cl / 2 + 10, cl / 2 - 10, z + 99, z + 100.5, shadow=False)
        if unreal.EditorAssetLibrary.does_asset_exist(PASTRY):
            c.mesh(None, PASTRY, 0.0, cl / 2 - 80.0, z + 106.0, yaw=180.0)
        if unreal.EditorAssetLibrary.does_asset_exist(ESPRESSO):
            c.mesh(None, ESPRESSO, -10.0, -cl / 2 + 70.0, z + 106.0, yaw=180.0)
    for i in range(4):
        pendant(c, 0.0, -cl / 2 + (i + 0.5) * cl / 4, CEIL, drop=100.0, r=14.0, shade="steel")
    menu_board(u, f, z, XB, pw)
    # tables in front of the counter
    tx = 280.0
    span = 2.0 * hw(u, tx) - 160.0
    nt = max(2, int(span / 260.0))
    for i in range(nt):
        ty = -span / 2.0 + (i + 0.5) * span / nt
        tt = f.sub(tx, ty)
        tt.cyl("stone_lt", 0.0, 0.0, z + 70.0, z + 74.0, 34.0)
        tt.cyl("bmetal", 0.0, 0.0, z, z + 70.0, 3.5, shadow=False)
        tt.cyl("bmetal", 0.0, 0.0, z, z + 2.0, 24.0, shadow=False)
        tt.cyl("ivory", 10.0, 0.0, z + 74.0, z + 74.8, 11.0, shadow=False)       # saucer
        tt.cyl("ivory", 10.0, 0.0, z + 74.8, z + 79.0, 4.4, shadow=False)        # cup
        tt.cyl("black", 10.0, 0.0, z + 79.0, z + 79.2, 3.6, shadow=False)        # coffee
        tt.cyl("steel", -11.0, 0.0, z + 74.0, z + 86.0, 1.5, shadow=False)       # bud vase
        tt.mesh("bloomw", LEAF_A, -11.0, 0.0, z + 86.0, yaw=rng.uniform(0, 360), s=0.16, sz=0.12, shadow=False)
        count("cafe_tables")
        for sgn in (-1.0, 1.0):
            chair(tt.sub(0.0, sgn * 58.0, -sgn * 90.0), z, seat="ivory" if gel else "charcoal")
    for sgn in (-1.0, 1.0):
        plant(f, XB - 60.0, sgn * (hw(u, XB - 60.0) - 45.0), z, rng, h=170.0)
    f.light(f"l_{u.idx}_a", 300.0, 0.0, CEIL - 45.0, 28.0, 650.0)
    f.light(f"l_{u.idx}_b", 600.0, 0.0, CEIL - 45.0, 24.0, 520.0)
    count(v["kind"])


def menu_board(u, f, z, xb, pw):
    """A black framed menu board on the cafe's back wall over the counter, four lines of warm lit text."""
    w = min(180.0, pw - 40.0)
    y0 = -w / 2.0
    x0 = xb - 9.0
    f.box("black", x0, xb - 7.0, y0, y0 + w, z + 190.0, z + 262.0, shadow=False)
    for zz in (188.0, 262.0):
        f.box("bmetal", x0 - 1.0, xb - 6.0, y0 - 1.0, y0 + w + 1.0, z + zz, z + zz + 2.0, shadow=False)
    for yy in (y0, y0 + w):
        f.box("bmetal", x0 - 1.0, xb - 6.0, yy - 1.0, yy + 1.0, z + 188.0, z + 264.0, shadow=False)
    items = ("GELATO  6.0", "CONE  4.0", "AFFOGATO  7.0") if u.v["kind"] == "gelato" \
        else ("ESPRESSO  4.5", "POUR OVER  5.5", "PASTRY  4.0")
    lines = ((u.v["sub"], 15.0), (items[0], 10.0), (items[1], 10.0), (items[2], 10.0))
    tx, ty = f.w(x0 - 0.6, y0 + w / 2.0)
    for j, (ln, sz) in enumerate(lines):
        text_at(f"menu_{u.idx}_{j}", ln, tx, ty, z + 245.0 - j * 16.0, f.yaw + 180.0, sz, color=(235, 225, 205))
    count("menu_boards")


def gallery_art(f, z, x_wall, pw, rng):
    """Three framed canvases on the gallery's back wall (Art/Gallery materials), recessed in black frames."""
    arts = ("art_a", "art_b", "art_c", "art_d")
    for i, ay in enumerate((-pw / 4.0, 0.0, pw / 4.0)):
        w = min(rng.uniform(90.0, 130.0), pw / 4.0 - 20.0)
        h = w * rng.uniform(0.72, 0.92)
        z0 = z + rng.uniform(115.0, 150.0)
        f.box("bmetal", x_wall - 2.5, x_wall, ay - w / 2.0 - 6.0, ay + w / 2.0 + 6.0, z0 + h, z0 + h + 6.0)
        f.box("bmetal", x_wall - 2.5, x_wall, ay - w / 2.0 - 6.0, ay + w / 2.0 + 6.0, z0 - 6.0, z0)
        f.box("bmetal", x_wall - 2.5, x_wall, ay - w / 2.0 - 6.0, ay - w / 2.0, z0, z0 + h)
        f.box("bmetal", x_wall - 2.5, x_wall, ay + w / 2.0, ay + w / 2.0 + 6.0, z0, z0 + h)
        f.box(arts[i % len(arts)], x_wall - 2.0, x_wall - 1.0, ay - w / 2.0, ay + w / 2.0, z0, z0 + h, shadow=False)
        count("artworks")


def shop_room(u):
    """Small shop behind closed glass: a lit display back wall and its fittings."""
    f, v, rng = u.f, u.v, u.rng
    z = FZ
    XB = XB_SHOP
    room_shell(u, XB, v["wall"], "ceiling", "stone", None)
    pw = 2.0 * hw(u, XB) - 120.0
    if v["style"] != "books":
        f.box(v["plate"], XB - 6.0, XB - 1.0, -pw / 2, pw / 2, z + 40.0, z + 330.0, shadow=False)
        f.box("bmetal", XB - 5.0, XB, -pw / 2 - 5.0, pw / 2 + 5.0, z + 34.0, z + 40.0, shadow=False)
    shop_fittings(u, f, z, XB, pw, rng)
    if v["style"] == "gallery":
        gallery_art(f, z, XB - 6.0, pw, rng)
    for i in range(3):
        x = 180.0 + i * 160.0
        h = hw(u, x) - 30.0
        f.box("strip", x, x + 3.0, -h, h, CEIL - 2.0, CEIL - 0.5, shadow=False)
    f.light(f"l_{u.idx}_a", 330.0, 0.0, CEIL - 45.0, 36.0, 600.0, (255, 220, 185))
    count("shops")


# ------------------------------------------------------------------ patios
def patio(u):
    v, rng = u.v, u.rng
    a, b = u.th0 + 0.5, u.th1 - 0.5
    ring_slab("stone_lt", a, b, off(-PATIO_D), off(0.0), PZ, 16.0, do=PATIO_D + 1.0)
    ring_run("blackstone", a, b, 1.5, off(-PATIO_D - 2.0), off(-PATIO_D + 12.0), PZ - 14.0, PZ + 1.5)   # edge band
    f = u.f
    nb = len(u.joints) - 1
    # bay centres in the unit frame, and which are entrances
    bays = []
    for k in range(nb):
        thb = (u.joints[k] + u.joints[k + 1]) / 2.0
        lx, ly = f.local(*rp(thb, FRONT))
        ex = f.local(*rp(thb, off(-PATIO_D)))[0]            # the patio's water edge in front of this bay
        bays.append((k, lx, ly, ex, k in u.open or k == u.door))
    if u.kind == "lounge":
        pergola(u, a, b)
    else:
        for k in range(nb):
            awning(u, k, v.get("awn") or "black")
    for (k, bx, by, ex, entrance) in bays:
        fx = bx - 40.0                                       # just clear of the pier faces
        if entrance:
            continue
        cx = (fx + ex) / 2.0 + 10.0
        if u.kind == "lounge":
            g = f.sub(cx, by)
            low_table(g, PZ, 70.0, 70.0, top="stone_lt", round_=True)
            for sgn in (-1.0, 1.0):
                armchair(g.sub(0.0, sgn * 95.0, -sgn * 90.0), PZ, "charcoal", "linen")
        elif u.kind in ("coffee", "gelato"):
            for dy in (-95.0, 95.0):                         # two bistro tables, a chair either side
                g = f.sub(cx, by + dy)
                g.cyl("stone_lt", 0.0, 0.0, PZ + 70.0, PZ + 73.0, 30.0)
                g.cyl("bmetal", 0.0, 0.0, PZ, PZ + 70.0, 2.8, shadow=False)
                g.cyl("bmetal", 0.0, 0.0, PZ, PZ + 2.0, 22.0, shadow=False)
                g.cyl("glass_up", 0.0, 0.0, PZ + 73.0, PZ + 80.0, 4.0, shadow=False)   # a table candle
                g.sph("flame", 0.0, 0.0, PZ + 81.0, 1.2, 1.2, 2.0, shadow=False)
                for sgn in (-1.0, 1.0):
                    chair(g.sub(0.0, sgn * 50.0, -sgn * 90.0), PZ)
        else:
            g = f.sub(cx, by)
            g.box("stone_lt", -22, 22, -80, 80, PZ, PZ + 44)
            g.box("blackstone", -24, 24, -82, 82, PZ + 44, PZ + 47)
        # planter on the water edge in front of the closed bay
        planter_box(f, ex + 30.0, by, PZ, 150.0, 42.0, rng)
    lx, ly = f.w(f.local(*rp(u.thm, off(-PATIO_D / 2.0)))[0], 0.0)
    point_light(f"patio_{u.idx}", lx, ly, PZ + 300.0, 120.0, 850.0)
    count("patios")


def pergola(u, a, b):
    """Black steel pergola over the patio: posts at the bay joints on the water edge, beams back to the facade,
    slats, and string lights hung in shallow swags between the posts."""
    f = u.f
    top = FZ + 300.0
    posts = []
    for th in u.joints:
        th = min(max(th, a), b)
        x, y = rp(th, off(-PATIO_D + 18.0))
        lx, ly = f.local(x, y)
        posts.append((lx, ly, th))
        B.box("bmetal", x, y, (PZ + top) / 2.0, 12.0, 12.0, top - PZ, nyaw(th))
        fx, fy = rp(th, off(-PATIO_D / 2.0 + 4.0))
        B.box("bmetal", fx, fy, top + 6.8, 10.0, PATIO_D - 12.0, 13.6, nyaw(th) + 90.0)   # beam back to the facade
    ring_run("bmetal", a, b, 1.0, off(-PATIO_D + 12.0), off(-PATIO_D + 24.0), top - 8.0, top + 14.0,
             shadow=True)                                   # front beam and slats, following the ring
    for j in range(7):
        o = -PATIO_D + 50.0 + j * 38.0
        ring_run("bmetal", a, b, 1.0, off(o), off(o + 5.0), top + 14.0, top + 20.0)
    for i in range(len(posts) - 1):                         # string lights: swags between posts, and back to the wall
        x0, y0, _ = posts[i]
        x1, y1, _ = posts[i + 1]
        n = 9
        for j in range(n + 1):
            t = j / float(n)
            sag = 28.0 * 4.0 * t * (1.0 - t)
            f.sph("bulb", x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, top - 10.0 - sag, 3.2, 3.2, 4.2, shadow=False)
            count("bulbs")
    for (lx, ly, th) in posts:                              # each post's string swags back to the facade (x 0)
        for j in range(1, 9):
            t = j / 9.0
            sag = 26.0 * 4.0 * t * (1.0 - t)
            f.sph("bulb", lx * (1.0 - t), ly, top - 10.0 - sag, 3.2, 3.2, 4.2, shadow=False)
            count("bulbs")
    for (lx, ly, th) in posts:                              # a climbing jasmine at each post
        for j in range(3):
            s = 0.42
            f.mesh("leaf", LEAF_A if j % 2 else LEAF_B, lx, ly, PZ + 60.0 + j * 75.0,
                   yaw=j * 120.0, s=s, sz=s * 1.3, shadow=False)


def awning(u, k, mk):
    """A retractable fabric awning over bay k: sloped canvas, a valance, black arms and a lit underside strip."""
    th0, th1 = u.joints[k], u.joints[k + 1]
    f, chord = bay_frame(th0, th1, FRONT)
    w = chord - PIER_W - 10.0
    proj = 260.0
    z_wall, z_out = FZ + 300.0, FZ + 250.0
    ang = math.degrees(math.atan2(z_wall - z_out, proj))
    ln = math.hypot(proj, z_wall - z_out)
    f.boxc(mk, -proj / 2.0, 0.0, (z_wall + z_out) / 2.0, ln, w, 2.0, pitch=ang)
    f.box(mk, -proj - 1.0, -proj + 1.0, -w / 2, w / 2, z_out - 24.0, z_out + 1.0)
    f.box("bmetal", -6.0, 0.0, -w / 2, w / 2, z_wall - 4.0, z_wall + 10.0)
    for sgn in (-1.0, 1.0):
        f.boxc("bmetal", -proj / 2.0, sgn * (w / 2 - 20.0), (z_wall + z_out) / 2.0 - 6.0, ln, 3.0, 3.0, pitch=ang,
               shadow=False)
    f.box("strip", -proj + 6.0, -proj + 8.0, -w / 2 + 10, w / 2 - 10, z_out - 3.0, z_out - 2.0, shadow=False)


# ------------------------------------------------------------------ the street terrace round the island's edge
# job 55's island wall top, which meets this terrace at every plot end (rw_banks.py: W_OFF 1500, COP_BACK 74,
# RAIL_N 35, COPING_TOP G + 15): a 12 cm dark coping from 4 cm proud of the wall face to 74 cm in, and a frameless
# glass balustrade on a black shoe 35 cm in, with a steel cap 111..116 cm over the coping
COP_BACK = 74.0
RAIL_N = 35.0


def top_arc(a, b, zt, par, rng, benches, tag, lit=True):
    """The street terrace over an arc of the island's edge band (offsets 0..1400 in from the wall line): pavers, the
    same coping and glass balustrade as job 55's island wall at the edge, benches facing the water, palms, lanterns."""
    lift0 = 0.3 * par                                       # neighbouring arcs never share a face
    n = max(1, int(math.ceil((b - a) / 1.5)))
    for i, (ta, tb) in enumerate(ring_steps(a, b, (b - a) / n)):
        for j, (d0, d1) in enumerate(((COP_BACK, 470.0), (470.0, 940.0), (940.0, -DEPTH))):
            lift = lift0 + (0.6 if (i + j) % 2 else 0.0)
            ring_box("stone_lt" if j != 1 else "stone", ta, tb, off(d0), off(d1), zt - 7.5 + lift, zt + 2.5 + lift,
                     pad=0.6, shadow=False)
    zc = zt + 15.0                                          # coping top, as job 55's
    ring_run("stone_lt", a, b, 1.5, off(0.0), off(COP_BACK - 2.0), zt - 7.5 + lift0, zc - 12.0 + lift0,
             shadow=True)                                                                            # bed under it
    ring_run("blackstone", a, b, 1.5, off(-4.0), off(COP_BACK), zc - 12.0 + lift0, zc + lift0, shadow=True)  # coping
    ring_run("blackstone", a, b, 1.0, off(RAIL_N - 3.5), off(RAIL_N + 3.5), zc + lift0, zc + 8.0 + lift0)  # shoe
    ring_run("glass", a, b, 1.0, off(RAIL_N - 0.75), off(RAIL_N + 0.75), zc + 7.5 + lift0, zc + 111.0)      # glass
    ring_run("steel", a, b, 1.0, off(RAIL_N - 3.0), off(RAIL_N + 3.0), zc + 111.0 + lift0, zc + 116.0 + lift0,
             shadow=True)                                                                            # cap
    palms = []
    for k, th in enumerate(benches):
        x, y = rp(th, off(380.0))
        bench(x, y, zt + 2.5, nyaw(th), 260.0)              # along the ring, people face the river (or the falls)
        for sgn in (-1.0, 1.0):
            tp = th + sgn * min(2.6, (b - a) * 0.22)
            if any(abs(tp - q) < 2.0 for q in palms):        # two benches' palms meeting halfway: plant one
                continue
            palms.append(tp)
            px, py = rp(tp, off(470.0))
            palm_planter(px, py, zt + 2.5, rng, r=70.0)
        lx, ly = rp(th + min(1.6, (b - a) * 0.15), off(150.0))
        lantern(lx, ly, zt + 2.5, f"top_{tag}_{k}" if lit else None)


# ------------------------------------------------------------------ the plaza inside island_ring
class Plaza:
    pass


def feat_ok(clear, what, x, y, half, height, tol=40.0):
    """Ground under a plaza piece within tol of street level and nothing standing in its box. Its z, or None."""
    zg = clear.ground(x, y)
    if zg is None or abs(zg - G) > tol:
        log(f"no {what}: ground at {zg if zg is None else round(zg)}")
        return None
    why = clear.blocked_by(x - half, x + half, y - half, y + half, zg + 15.0, zg + height, margin=5.0)
    if why:
        log(f"no {what}: blocked by {why}")
        return None
    return zg


PAVE_LIFT = {"prom": 0.15, "garden": 0.05, "core": 0.25}     # the regions' chords differ: no shared faces where they meet


def paving_tiles():
    """Every paving tile of the plaza as (material, four corners): the promenade inside island_ring, the garden ring
    under the lawns and paths, and the round core round the fountain."""
    tiles = []
    n = 180
    for i in range(n):                                       # promenade, 2 degree steps, banded
        a, b = 360.0 * i / n, 360.0 * (i + 1) / n
        for j, (o0, o1, mk) in enumerate(((BACK, BACK - 40.0, "blackstone"), (BACK - 40.0, BACK - 320.0, "stone_lt"),
                                          (BACK - 320.0, PROM_O + 40.0, "stone_lt"), (PROM_O + 40.0, PROM_O, "blackstone"))):
            tiles.append((mk, rp(a, o0), rp(b, o0), rp(a, o1), rp(b, o1), PAVE_LIFT["prom"] + 0.6 * ((i + j) % 2)))
    n = 120
    ts = (0.0, 0.2, 0.4, 0.6, 0.8, 1.0)
    for i in range(n):                                       # garden ring, 3 degree steps
        a, b = 360.0 * i / n, 360.0 * (i + 1) / n
        for j in range(len(ts) - 1):
            tiles.append(("stone", garden_pt(a, ts[j]), garden_pt(b, ts[j]), garden_pt(a, ts[j + 1]),
                          garden_pt(b, ts[j + 1]), PAVE_LIFT["garden"] + 0.6 * ((i + j) % 2)))
    n = 96
    for i in range(n):                                       # the round core, 3.75 degree steps
        a, b = 360.0 * i / n, 360.0 * (i + 1) / n
        for j, (r0, r1, mk) in enumerate(((1420.0, 1700.0, "stone_lt"), (1700.0, 2000.0, "stone"),
                                          (2000.0, RC - 60.0, "stone_lt"), (RC - 60.0, RC, "blackstone"))):
            tiles.append((mk, polar(r0, a), polar(r0, b), polar(r1, a), polar(r1, b),
                          PAVE_LIFT["core"] + 0.6 * ((i + j) % 2)))
    return tiles


def plan_plaza(clear):
    """All the plaza's checks, on the untouched level. Returns what is clear to build."""
    pz = Plaza()
    cx, cy = DP.ISLAND_LANDMARK
    a, b = DP.ring(BACK)
    if not (in_site(cx - a, cy - b) and in_site(cx + a, cy + b)):
        log("no plaza: island_ring is outside RW_SITE")
        pz.tiles, pz.feats, pz.fountain = [], [], None
        return pz
    # paving: every tile on its own traced ground
    pz.tiles = []
    skipped = 0
    for (mk, p00, p10, p01, p11, lift) in paving_tiles():
        mx = (p00[0] + p10[0] + p01[0] + p11[0]) / 4.0
        my = (p00[1] + p10[1] + p01[1] + p11[1]) / 4.0
        zg = clear.ground(mx, my)
        if zg is None or abs(zg - G) > 40.0:
            skipped += 1
            continue
        pz.tiles.append((mk, p00, p10, p01, p11, lift, zg))
    log(f"plaza paving: {len(pz.tiles)} tiles on street ground, {skipped} skipped (ground missing or off street level)")
    # the fountain and the landmark: one spot, checked whole (nothing is cleared for it: additions only)
    pz.fountain = None
    hs = [clear.ground(*polar(r, d)) for r in (0.0, 1400.0) for d in (0.0, 90.0, 180.0, 270.0)]
    if any(h is None for h in hs) or max(hs) - min(hs) > 25.0 or abs(max(hs) - G) > 40.0:
        log(f"LANDMARK NOT BUILT: the fountain's ground is missing or uneven "
            f"({'missing' if any(h is None for h in hs) else f'{min(hs):.0f}..{max(hs):.0f}'})")
    else:
        zf = max(hs)
        why = clear.blocked_by(cx - 1560.0, cx + 1560.0, cy - 1560.0, cy + 1560.0, zf + 15.0, zf + 2500.0, margin=5.0)
        if why:
            log(f"LANDMARK NOT BUILT: the fountain and landmark spot at ISLAND_LANDMARK is blocked by {why}")
        else:
            pz.fountain = zf
    # the garden: eight oval lawns between the radial paths, each with two trees and a bench facing the fountain
    pz.feats = []
    for k in range(PATH_K):
        thm = 360.0 / PATH_K * (k + 0.5)
        pa, pb = garden_pt(thm, 0.0), garden_pt(thm, 1.0)
        bw = math.hypot(pb[0] - pa[0], pb[1] - pa[1])
        bx, by = garden_pt(thm, 0.5)
        rcen, dm = math.hypot(bx - cx, by - cy), math.degrees(math.atan2(by - cy, bx - cx))
        d0 = ell_r(thm - 180.0 / PATH_K, PROM_O)[1]
        d1 = ell_r(thm + 180.0 / PATH_K, PROM_O)[1]
        span = math.radians((d1 - d0) % 360.0)
        rx = (rcen * span - 400.0 - 260.0) / 2.0            # along the ring: path 4 m, 1.3 m paving either side
        ry = 0.30 * bw                                       # across: 60 % of the ring's width
        zg = feat_ok(clear, f"lawn {k}", bx, by, max(rx, ry) + 30.0, 900.0)
        if zg is not None:
            pz.feats.append(("bed", (bx, by, dm, rx, ry, rcen), zg))
            r0 = rcen - ry - 130.0                           # its bench, on the fountain side
            sx, sy = polar(r0, dm)
            zb = feat_ok(clear, f"garden bench {k}", sx, sy, 140.0, 80.0)
            if zb is not None:
                pz.feats.append(("bench", (sx, sy, dm, 280.0), zb))
    # radial path bollards, three pairs a path
    for k in range(PATH_K):
        th = 360.0 / PATH_K * k
        for t in (0.15, 0.5, 0.85):
            px, py = garden_pt(th, t)
            d = math.radians(ell_r(th, PROM_O)[1])
            for sgn in (-1.0, 1.0):
                bx_, by_ = px - math.sin(d) * 230.0 * sgn, py + math.cos(d) * 230.0 * sgn
                zb = feat_ok(clear, "path bollard", bx_, by_, 15.0, 90.0)
                if zb is not None:
                    pz.feats.append(("bollard", (bx_, by_), zb))
    # the core: benches facing the fountain, palms behind them
    for k in range(PATH_K):
        d = 360.0 / PATH_K * (k + 0.5)
        sx, sy = polar(1850.0, d)
        zb = feat_ok(clear, f"fountain bench {k}", sx, sy, 160.0, 80.0)
        if zb is not None:
            pz.feats.append(("bench", (sx, sy, d, 320.0), zb))
        px, py = polar(2250.0, d)
        zp = feat_ok(clear, f"core palm {k}", px, py, 110.0, 700.0)
        if zp is not None:
            pz.feats.append(("palm", (px, py), zp))
    # the promenade: two lanterns in every 45 degree sector, a bench facing the garden in the middle of each
    for k in range(PATH_K):
        for j, frac in enumerate((1.0 / 3.0, 2.0 / 3.0)):
            th = 360.0 / PATH_K * (k + frac)
            lx, ly = rp(th, BACK - 90.0)
            zl = feat_ok(clear, "promenade lantern", lx, ly, 25.0, 520.0)
            if zl is not None:
                pz.feats.append(("lantern", (lx, ly, f"prom_{k}_{j}"), zl))
        th = 360.0 / PATH_K * (k + 0.5)
        sx, sy = rp(th, PROM_O + 140.0)
        zb = feat_ok(clear, f"promenade bench {k}", sx, sy, 150.0, 80.0)
        if zb is not None:
            pz.feats.append(("bench", (sx, sy, nyaw(th), 280.0), zb))
    log(f"plaza checks: fountain and landmark {'clear' if pz.fountain is not None else 'NOT clear'}; "
        f"{sum(1 for f_ in pz.feats if f_[0] == 'bed')} of {PATH_K} lawns, {len(pz.feats)} pieces in all")
    return pz


def build_paving(pz):
    for (mk, p00, p10, p01, p11, lift, zg) in pz.tiles:
        quad_box(mk, p00, p10, p01, p11, zg - 7.5 + lift, zg + 2.5 + lift, pad=0.6)
    count("paving_tiles", len(pz.tiles))


def ellipse_ring(mk, f, rx0, ry0, rx1, ry1, z0, z1, n=48, lift=0.0):
    """A ring of quads between two ellipses about frame f's origin (semi-axes along its x and y)."""
    for i in range(n):
        a, b = 2.0 * math.pi * i / n, 2.0 * math.pi * (i + 1) / n
        pts = [f.w(rx * math.cos(t), ry * math.sin(t)) for (rx, ry) in ((rx0, ry0), (rx1, ry1)) for t in (a, b)]
        lf = lift + (0.4 if i % 2 else 0.0)
        quad_box(mk, pts[0], pts[1], pts[2], pts[3], z0 + lf, z1 + lf, pad=0.5, shadow=False)


def lawn_bed(bx, by, dm, rx, ry, zg, rng):
    """An oval lawn: a stone kerb ring, world-aligned park grass a little below it, a flowering edge, two trees."""
    f = Fr(bx, by, dm + 90.0)                               # x along the ring, y across it
    B.add("grass", CYL, tf(bx, by, zg + 5.0, dm + 90.0, 0.0, 0.0, rx / 50.0, ry / 50.0, 0.14), False)   # top zg+12
    ellipse_ring("stone_mid", f, rx * 0.985, ry * 0.985, rx + 18.0, ry + 18.0, zg - 2.0, zg + 16.0, n=64)
    per = 2.0 * math.pi * math.sqrt((rx * rx + ry * ry) / 2.0)
    nfl = int(per / 75.0)
    for i in range(nfl):                                    # flowering and leafy clumps just inside the kerb
        t = 2.0 * math.pi * (i + rng.uniform(-0.2, 0.2)) / nfl
        lx, ly = (rx - 45.0) * math.cos(t), (ry - 45.0) * math.sin(t)
        s = rng.uniform(0.45, 0.62)
        mk = "bloomw" if i % 3 == 0 else ("bloomp" if i % 7 == 3 else "leaf")
        f.mesh(mk, LEAF_A if rng.random() < 0.5 else LEAF_B, lx, ly, zg + 12.0 + s * 30.0,
               yaw=rng.uniform(0, 360), s=s, sz=s * 0.75, shadow=False)
    for sgn in (-1.0, 1.0):                                 # two canopy trees on the long axis, an uplight each
        tx, ty = f.w(sgn * rx * 0.46, rng.uniform(-0.15, 0.15) * ry)
        tree(tx, ty, zg + 12.0, rng, rng.uniform(650.0, 850.0))
        ux, uy = f.w(sgn * rx * 0.46 - sgn * 70.0, 0.0)
        B.cyl("black", ux, uy, zg + 11.0, zg + 13.0, 8.0, shadow=False)
        B.cyl("disc", ux, uy, zg + 13.0, zg + 13.5, 6.0, shadow=False)
    count("lawns")


# ------------------------------------------------------------------ the fountain and the landmark
def rot_axes(yaw, pitch, roll):
    """World X, Y, Z axes of an Unreal rotator."""
    cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    cr, sr = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    X = (cp * cy, cp * sy, sp)
    Y = (sr * sp * cy - cr * sy, sr * sp * sy + cr * cy, -sr * cp)
    Z = (-(cr * sp * cy + sr * sy), cy * sr - cr * sp * sy, cr * cp)
    return X, Y, Z


def polar_ring(mk, r0, r1, z0, z1, n, skip=(), skip_half=0.0, lift=0.0, shadow=False):
    """A ring of quads about the loop centre between radii r0 and r1, leaving out the sectors round the skip angles."""
    for i in range(n):
        a, b = 360.0 * i / n, 360.0 * (i + 1) / n
        m = (a + b) / 2.0
        if any(abs((m - s + 180.0) % 360.0 - 180.0) < skip_half for s in skip):
            continue
        lf = lift + (0.4 if i % 2 else 0.0)
        quad_box(mk, polar(r0, a), polar(r0, b), polar(r1, a), polar(r1, b), z0 + lf, z1 + lf, pad=0.5, shadow=shadow)


BRIDGE_D = (0.0, 90.0, 180.0, 270.0)        # the fountain's four bridges, on the radial paths to the bridges and falls


def fountain(zf, rng):
    """The 28 m fountain: a dark basin floor, the water, a limestone rim with a black cap and a lit inner lip, arcing
    jets from the rim, bubblers round the dais, the dais and its four bridges with steps up from the plaza."""
    cx, cy = DP.ISLAND_LANDMARK
    B.cyl("blackstone", cx, cy, zf - 3.0, zf + 3.0, BASIN_R + 6.0, shadow=False)
    B.cyl("water", cx, cy, zf + 3.0, zf + 32.0, BASIN_R, shadow=False)
    polar_ring("stone_lt", 1350.0, 1410.0, zf, zf + 45.0, 96, shadow=True)
    polar_ring("blackstone", 1340.0, 1420.0, zf + 45.0, zf + 51.0, 96, skip=BRIDGE_D, skip_half=7.5)
    polar_ring("strip", 1348.8, 1350.2, zf + 36.0, zf + 38.0, 96, skip=BRIDGE_D, skip_half=7.5)
    # the dais: a stone drum in the water, flush black coping
    DZ = zf + 49.4
    B.cyl("stone_lt", cx, cy, zf, DZ, DAIS_R)
    polar_ring("blackstone", DAIS_R - 10.0, DAIS_R + 30.0, zf + 44.0, zf + 49.6, 64)
    polar_ring("strip", DAIS_R + 30.0, DAIS_R + 31.2, zf + 36.0, zf + 38.0, 64)
    # four bridges, 3 m wide, from the dais over the rim, three steps down to the plaza
    for d in BRIDGE_D:
        f = Fr(*polar(0.0, d), d)
        top = zf + 50.6
        f.box("stone_lt", DAIS_R + 10.0, 1420.0, -150.0, 150.0, top - 14.0, top)
        for sgn in (-1.0, 1.0):
            f.box("bmetal", DAIS_R + 10.0, 1420.0, sgn * 149.0, sgn * 152.0, top - 18.0, top - 1.0)   # fascia
            f.box("strip", DAIS_R + 30.0, 1400.0, sgn * 147.0, sgn * 149.0, top - 17.0, top - 15.5, shadow=False)
        for (r_out, h, w) in ((1540.0, 12.6, 170.0), (1500.0, 25.2, 168.0), (1460.0, 37.9, 166.0)):
            f.box("stone_lt", 1405.0, r_out, -w, w, zf, zf + h)              # starts inside the rim
            f.box("blackstone", r_out - 3.0, r_out + 0.4, -w + 2.0, w - 2.0, zf + h - 1.0, zf + h + 0.3, shadow=False)
    # arcing jets from the rim into the pool, clear of the bridges
    nj = 0
    for j in range(20):
        d = 9.0 + 18.0 * j
        if any(abs((d - s + 180.0) % 360.0 - 180.0) < 16.0 for s in BRIDGE_D):
            continue
        nx, ny = polar(1336.0, d)
        B.cyl("bmetal", nx, ny, zf + 30.0, zf + 42.0, 4.0, shadow=False)          # nozzle on the rim's inner face
        prev = None
        for s_i in range(25):                                  # a smooth arc, not a chunky polyline
            s = s_i / 24.0
            p = polar(1330.0 - 450.0 * s, d) + (zf + 40.0 + 4.0 * 135.0 * s * (1.0 - s) - 8.0 * s,)
            if prev is not None:
                seg("jet", CYL, prev, p, 2.6, shadow=False)
            prev = p
        lx, ly = polar(880.0, d)
        B.sph("jet", lx, ly, zf + 33.0, 18.0, 18.0, 3.0, shadow=False)            # the splash
        nj += 1
    # bubblers round the dais
    nb = 0
    for j in range(12):
        d = 15.0 + 30.0 * j
        if any(abs((d - s + 180.0) % 360.0 - 180.0) < 12.0 for s in BRIDGE_D):
            continue
        bx, by = polar(840.0, d)
        B.cyl("jet", bx, by, zf + 30.0, zf + 100.0 + rng.uniform(-10, 10), 4.5, shadow=False)
        B.sph("jet", bx, by, zf + 32.0, 22.0, 22.0, 5.0, shadow=False)
        nb += 1
    for k in range(4):                                       # soft light on the water
        lx, ly = polar(1080.0, 45.0 + 90.0 * k)
        point_light(f"fountain_{k}", lx, ly, zf + 70.0, 40.0, 900.0, (225, 232, 255))
    count("fountain_jets", nj)
    count("bubblers", nb)
    return DZ


HALO_H = 2200.0                              # the blades' height over the plinth
HALO_RING_H = 1500.0                         # the glowing ring's height
BLADE_D = (90.0, 210.0, 330.0)


def blade_r(h):
    return 420.0 - 300.0 * (h / HALO_H) ** 0.85


def blade_d(d0, h):
    return d0 + 70.0 * h / HALO_H


def landmark(DZ):
    """The Halo: three brushed-steel blades that twist 70 degrees and lean together as they rise 22 m, lit along their
    inner edges, a glowing ring 15 m up held on three spokes, a lit crown ring, a black plinth, a ring bench, a plaque."""
    cx, cy = DP.ISLAND_LANDMARK
    B.cyl("blackstone", cx, cy, DZ - 1.0, DZ + 17.4, 310.0)
    polar_ring("blackstone", 300.0, 476.0, DZ - 1.0, DZ + 18.0, 48, shadow=True)
    polar_ring("strip", 476.0, 477.2, DZ + 4.0, DZ + 6.0, 48)
    z0 = DZ + 18.0
    n = 44
    dh = HALO_H / n
    for d0 in BLADE_D:
        for i in range(n):
            h0, h1 = i * dh, (i + 1) * dh
            hm = (h0 + h1) / 2.0
            r, d = blade_r(hm), blade_d(d0, hm)
            lean = math.atan((blade_r(h0) - blade_r(h1)) / dh)                        # toward the centre
            twist = math.atan(r * math.radians(blade_d(d0, h1) - blade_d(d0, h0)) / dh)   # along the turn
            yaw, roll, pitch = d + 90.0, math.degrees(lean), -math.degrees(twist)
            _x, Y, _z = rot_axes(yaw, pitch, roll)
            px, py = polar(r, d)
            pz = z0 + hm
            w = 150.0 - 85.0 * hm / HALO_H
            ln = dh / (math.cos(lean) * math.cos(twist)) + 3.0
            B.box("steel", px, py, pz, w, 32.0, ln, yaw, pitch, roll)
            gx, gy, gz = px + Y[0] * 16.6, py + Y[1] * 16.6, pz + Y[2] * 16.6           # the lit inner edge
            B.box("halo", gx, gy, gz, w * 0.22, 1.6, ln, yaw, pitch, roll, shadow=False)
            count("blade_pieces")
    # the halo ring and its spokes
    hz = z0 + HALO_RING_H
    rr = 380.0
    for i in range(48):
        d = 360.0 * (i + 0.5) / 48
        x, y = polar(rr, d)
        ln = 2.0 * math.pi * rr / 48 + 2.0
        B.box("halo", x, y, hz, ln, 16.0, 14.0, d + 90.0, shadow=False)
        B.box("steel", x, y, hz - 9.0, ln, 20.0, 4.0, d + 90.0)
    for d0 in BLADE_D:
        d = blade_d(d0, HALO_RING_H)
        r0 = blade_r(HALO_RING_H)
        x, y = polar((r0 + rr) / 2.0, d)
        B.box("steel", x, y, hz - 6.0, rr - r0, 10.0, 10.0, d)
    # the crown ring that ties the three tips
    rc = blade_r(HALO_H) + 12.0
    for i in range(24):
        d = 360.0 * (i + 0.5) / 24
        x, y = polar(rc, d)
        B.box("halo", x, y, z0 + HALO_H - 40.0, 2.0 * math.pi * rc / 24 + 2.0, 12.0, 12.0, d + 90.0, shadow=False)
    # ring bench round the base, open at the bridges
    polar_ring("blackstone", 568.0, 607.0, DZ, DZ + 31.0, 90, skip=BRIDGE_D, skip_half=22.0, shadow=True)
    polar_ring("stone_lt", 560.0, 615.0, DZ + 31.0, DZ + 45.0, 90, skip=BRIDGE_D, skip_half=22.0, shadow=True)
    polar_ring("strip", 607.5, 608.5, DZ + 28.0, DZ + 30.0, 90, skip=BRIDGE_D, skip_half=22.0)
    # the plaque, facing the south bridge
    px, py = polar(505.0, 270.0)
    B.box("blackstone", px, py, DZ + 22.0, 12.0, 70.0, 44.0, 270.0)
    tx, ty = polar(511.6, 270.0)
    text_at("halo_plaque", "THE HALO", tx, ty, DZ + 32.0, 270.0, 13.0)
    text_at("halo_plaque_sub", "RIVER WALK", tx, ty, DZ + 15.0, 270.0, 6.5, color=(230, 214, 186))
    # light: the ring, and three uplights between the blades
    point_light("halo_ring", cx, cy, hz, 260.0, 2200.0, (255, 214, 168))
    for d0 in BLADE_D:
        ux, uy = polar(520.0, d0 + 60.0)
        point_light(f"halo_up_{int(d0)}", ux, uy, DZ + 40.0, 120.0, 1500.0, (255, 220, 180))
    count("landmark")


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (nothing else is touched)")
    units = plan_units()
    log(f"{len(units)} units on {len(PLOTS)} island plots: " +
        ", ".join(f"{u.idx}:{u.key}({u.th0:.0f}-{u.th1:.0f})" for u in units))
    # allow_water: the island sits inside city_clear's coarse bay-water box (x > 6500); in_site() keeps every piece
    # inside RW_SITE and south of the real bay shore instead.
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    for u in units:
        check_unit(clear, u)
    ok = [u for u in units if u.ok]
    lost = [u for u in units if u.kind == "lounge" and not u.ok]
    if lost:
        log("REFUSED: the job's two walk-in lounges are required, and "
            + ", ".join(f"unit {u.idx} {u.name} ({u.th0:.0f}..{u.th1:.0f} deg)" for u in lost)
            + " can't be built (see the skip lines above). Nothing was built, so there is no half-built island. PC: "
            "dig the ISLAND_PLOTS footprints down to RW_WALK_Z (see this script's header), clear what blocks them, "
            "then run it again.")
        return
    pz = plan_plaza(clear)
    log(f"checks done: {len(ok)} of {len(units)} units clear; {sum(1 for u in ok if u.patio_ok)} patios, "
        f"{sum(1 for u in ok if u.top_ok)} street terraces over them")
    if not ok and not pz.tiles and pz.fountain is None:
        log("nothing to build")
        return
    build_materials()
    for u in ok:
        try:
            build_front(u)
            if u.kind == "lounge":
                lounge(u)
            elif u.kind in ("coffee", "gelato"):
                shallow_room(u)
            else:
                shop_room(u)
            if u.patio_ok:
                patio(u)
            if u.top_ok:
                top_arc(u.th0, u.th1, u.ztop, u.idx % 2, u.rng, [u.thm], str(u.idx), lit=u.idx % 2 == 0)
            for bx in room_aabbs(u, 0.0, u.xb + 15.0, FZ, CEIL + 25.0):
                clear.claim(*bx)
            log(f"built unit {u.idx}: {u.name} ({u.kind}, {len(u.joints) - 1} bays, front {u.wf / 100.0:.1f} m"
                f"{', patio' if u.patio_ok else ''}{', street terrace' if u.top_ok else ''})")
        except Exception as e:  # noqa: BLE001
            log(f"FAILED on unit {u.idx} {u.name}: {e}\n{traceback.format_exc()[-1500:]}")
    try:
        build_paving(pz)
        rng = random.Random(5757)
        for (kind, p_, zg) in pz.feats:
            if kind == "bed":
                bx, by, dm, rx, ry, _rcen = p_
                lawn_bed(bx, by, dm, rx, ry, zg, rng)
                m = max(rx, ry) + 20.0
                clear.claim(bx - m, bx + m, by - m, by + m, zg, zg + 900.0)
            elif kind == "bench":
                bench(p_[0], p_[1], zg + 2.5, p_[2], p_[3])
            elif kind == "bollard":
                bollard(p_[0], p_[1], zg + 2.5)
            elif kind == "palm":
                palm_planter(p_[0], p_[1], zg + 2.5, rng)
            elif kind == "lantern":
                lantern(p_[0], p_[1], zg + 2.5, p_[2])
        log(f"built the plaza: {len(pz.tiles)} paving tiles, {len(pz.feats)} garden and promenade pieces")
    except Exception as e:  # noqa: BLE001
        log(f"FAILED on the plaza: {e}\n{traceback.format_exc()[-1500:]}")
    if pz.fountain is not None:
        try:
            DZ = fountain(pz.fountain, random.Random(5771))
            landmark(DZ)
            cx, cy = DP.ISLAND_LANDMARK
            clear.claim(cx - 1560.0, cx + 1560.0, cy - 1560.0, cy + 1560.0, pz.fountain, DZ + 18.0 + HALO_H)
            log(f"built the fountain and The Halo at ISLAND_LANDMARK ({cx:.0f}, {cy:.0f}); dais top z {DZ:.1f} "
                f"(job 67: put the spawn point on the dais, between the ring bench and a bridge)")
        except Exception as e:  # noqa: BLE001
            log(f"FAILED on the fountain or the landmark: {e}\n{traceback.format_exc()[-1500:]}")
    B.flush()
    log("counts: " + ", ".join(f"{k} {v}" for k, v in sorted(CNT.items())))
    walk_ins = CNT.get("walk_in_lounges", 0)
    log(f"walk-in lounges: {walk_ins} (the job asks for two more)" + ("" if walk_ins >= 2 else "  <-- SHORT"))


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
