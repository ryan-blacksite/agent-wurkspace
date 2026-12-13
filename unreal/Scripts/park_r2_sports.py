"""park_r2_sports: parking fix job 304 for r2_sports.py, The Sports Quarter (job 114 of the office swarm).

SWARM.md, "Parking, beaches and channel mansions (300-324)", word for word:
"- **304 `park_r2_sports`** (`r2_sports.py`): **Keep it, hidden:** The stadium is a hub: keep one garage beside it,
hidden (wrapped, rooftop sports lounge)."

Base: main (this file starts as r2_sports.py on main, same label prefix sptx_ and folder City/Ring2/Sports; Bridget
moves it over r2_sports.py, the way the earlier fix and pass jobs for this district were merged). Nothing else in the
quarter changes: every other builder, the lot assignment and the names are r2_sports.py's, untouched. Only the
garage() builder and the lot height it checks change:

- The standalone open-deck garage is kept (same decks, columns, cars, ramp and stair core) but hidden: the street
  faces (the front, toward the district centre, and both sides) get a lit shopfront podium at ground floor (three
  units a face, doors, awnings, a name band), stone spandrels and a lit glass ribbon with real mullions over every
  upper deck, stone corner piers and a stone parapet band at the top, so no open deck, grille screen or parked car
  reads from the street. The back face is wrapped the same way above ground floor, with the vehicle entry off the
  back street through a stone portal (lintel sign, barrier arm, downlights) between two shopfront units.
- The top deck, which was a bare slab, becomes a rooftop sports lounge: pavers, a steel-framed big screen facing
  the seating, a bar counter with back-bar shelves, bottles and stools along the side, bistro sets with umbrellas,
  a pergola with string lights over the seating, planters, roof plant in the far corner, a glass rail inboard of
  the parapet, warm lights and the lounge's name on the front parapet band. The stair core gets a lounge door.
- garage() checks its lot to the lounge pergola/screen top (not just the old core top), so the full wrapped height
  is clearance-checked and claimed before anything is placed.

fix_r2_sports: fix job 139 for r2_sports.py, The Sports Quarter (job 114 of the office swarm).

SWARM.md job table, row 139, word for word:
"Fix job 114 r2_sports.py (base: main): see Fix jobs"

SWARM.md, "Fix jobs", row 139, word for word:
"- **139 `fix_r2_sports`** (`r2_sports.py`): (a) the rec hall checks its lot as W x D but builds D x W, so it overhangs
  the plinth: pass the built dimensions to find_lot. (b) the aquatic hall's long glass walls are turned along y and run
  through the pool: turn those frames to face +-y so they close the long sides."

What this fix does (the whole quarter is otherwise unchanged):
(a) build_rec_centre: the lot was checked as W (3800, across the glass front) x D (2800, the hall's depth), but the
    hall is built D deep x W wide, so the parapet overhung the plinth by 380 cm on both long sides. find_lot now gets
    the built footprint (D, W), and the outdoor court sits beside the D-deep plinth instead of 5 m further out.
(b) build_aquatic: the long glass walls' face frames were turned along the hall's length (yaw 0/180), so each wall
    ran through the pool. They now face +-y (yaw +90/-90) and close the long sides.
(c) the aquatic roof's arc ribs passed their length as the x size, so every "rib" was a 5 m beam along the hall that
    overlapped its neighbours at all bay lines. The length now runs across the arch (y), 8 cm thick in x.
(d) the gable ribs were 8 cm blocks at each chord's midpoint. They now run the chord's full length, sloped like it.
(e) fix job 142: the aquatic roof's glass bays, arc ribs and gable ribs passed `ang` as roll, but a positive roll
    turns local +y toward -z, so every chord sloped the wrong way; they now use `-ang` and join their chord.

Dec 13 photoreal pass (job 171 `pass_r2_sports`, same prefix sptx_, same folder City/Ring2/Sports, edits this
script in place: real thickness and materials, lit glass, no new browns, no people). Everything keeps the place it
had, except where the pass found something plainly wrong; each move is here:
- the stadium stand rows were 50 cm deep on a 130/3 cm tier pitch, so each tier's last row ran 20 cm into the next
  tier: rows are TIER_OUT / ROWS deep now and butt. Seat heights are unchanged.
- the stadium pitch drew its penalty and goal areas as filled white rectangles (and the goal area over the penalty
  area at the same height): both are outlines now, and every mark is layered 0.5 cm apart so nothing flickers.
- the aquatic pool had eight lane ropes in a ten-lane pool, and four starting blocks at each end off the lane
  centres: nine ropes and ten blocks, one per lane, at the deep end. The diving board pointed away from the pool;
  it now reaches out over the water. A tiled lip, ladders, a per-bay clock and deck drains were added.
- the park fountain's water was buried in a solid marble drum: the basin is a drum with its water surface inside
  a raised rim, and the bowl has a finial.
- the forecourt's street-tree claim covered the trunk (120 cm), not the crown (about 220): it checks 240 now.
- the patio paving is claimed, so the block's forecourt paving no longer doubles it at the same height.
Detail added everywhere: glass is two panes with an air gap behind a real mullion profile and steel caps, shopfronts
have a door frame and leaf, interior side walls, a back bar with real shelves and bottles and pendant lights, screens
are recessed in stepped bezels, trees have flared trunks, twig layers, fuller two-tone crowns and framed soil pits,
palms have a crown shaft and a skirt of old fronds, benches get feet and arms, lamp posts get a framed lantern and
finial, cafe tables get a rim, collar and candle with an eight-panel umbrella and valance, planters get cap courses
and bands, awnings get scalloped hems, cars get mirrors, grilles, plates and shut lines, garage ramps get guard rails,
stadium stands get aisle stairs and armrests, and every plinth gets a shadow gap under its cap.

Dec 13 fix pass (job 199 `fix_pass_r2_sports`, same prefix sptx_, same folder City/Ring2/Sports, edits this script
in place). SWARM.md's finding, word for word: "The aquatic hall's new inner side-wall panes are offset along local y,
which runs along the hall on the turned long walls, so they sit inside the outer glass. Offset them along local x,
toward the hall, to leave a real double-glazing gap." The aquatic hall's long-wall inner panes now offset 7 cm along
wf local x, toward the hall, so each stands clear of its outer pane with a real air gap instead of hiding inside it.
Nothing else moves.

The Sports Quarter it builds (job 114):

SWARM.md job table, row 114, word for word:
"The Sports Quarter: a stadium, sports bar rows, a rec centre, practice fields, an aquatic centre"

SWARM.md, "Ring 2: new districts (112-118)", word for word:
"- **114 The Sports Quarter (`sports`):** one stadium (oval bowl, tiered seats, roof ring, floodlight masts, lit
  concourse), sports bar rows with big lit screens and patios, a rec centre with glass gym fronts, practice fields
  with real line markings and fences, an aquatic centre with a glass hall over the pools."

Where: district_plan.theme_blocks("sports") - ring 2 southwest, columns E-I x rows S7-S8
(outskirts_plan.DISTRICTS_RING2["sports"]), district centre (-84000, -85500)
(district_plan.DISTRICTS["sports"]). Everything this script builds stays inside those ten 90 m blocks.

What it builds (label prefix sptx_, folder City/Ring2/Sports; engine shapes and existing materials only, no new
assets). The ten blocks are shared between the uses in district_plan.THEMES["sports"] by share (whole blocks,
placed with outskirts_plan.seed, so a re-run gives the same quarter), one stadium at most:
  stadium:        an oval community stadium filling the block's buildable square: a lit ground-level concourse
                  ring (glass, mullions, warm back wall, gates with canopies and the stadium's invented name), four
                  tiers of solid concrete stands with seat rows and backs, a white facade with a glass ribbon and
                  fins, a white roof ring with a warm light line, roof floodlight masts with lamp heads, a running
                  apron and a marked pitch with goals.
  sports_bar_row: a street wall round the block: two or three storey sports bars, each with a lit bar room behind
                  glass, a big lit screen on the facade, an invented name on its sign band, an awning, a roof
                  terrace on some, and a patio in front with tables, umbrellas, heaters and string lights; the
                  block's middle is a paved fan zone with a big screen, tables and trees.
  rec_center:     a big glass-fronted recreation hall: white stone piers, a two-storey curtain wall showing the lit
                  gym, an entrance canopy, its invented name on the stone band, rooftop plant, and an outdoor court
                  with painted lines and two hoops beside it.
  practice_fields: a fenced training pitch on a flat pad: real line markings, two goals with nets, corner
                  floodlight poles, a five-row bleacher stand, benches and an equipment shed.
  aquatic_center: a glass hall over the pools: a barrel-vaulted glass roof on glass walls, a tiled deck, a
                  ten-lane pool with lane ropes, starting blocks and a diving board, a warm plunge pool, and an
                  entrance porch with the centre's invented name.
  park:           a fan park: paved cross walks, four lawns, grouped trees, benches, lantern posts, a round
                  fountain and a small plaza.
  parking:        a four to five deck garage (job 304: kept but hidden) wrapped with a lit shopfront podium and a
                  glass ribbon over its decks, vehicle entry off the back street, and a rooftop sports lounge
                  (screen, bar, seating, pergola) on its top deck; cars on every parking deck below.
Every block's 15 m band to the block line: paving out to job 34's sidewalk, street trees, planter beds and tables.

Rules this script keeps (RULES.md, the city build-out rules and the ring 2 rules):
- Additions only. At the start it destroys only actors whose label starts with sptx_, and nothing else. It never
  moves, hides, re-materials or deletes anything it did not make. Its "Removes" is nothing.
- Every footprint is checked with city_clear.Clearance before anything is placed (footprint, plinth rim and full
  height) and claimed after; small pieces are checked and claimed one by one. A spot with no ground, steeper ground
  than OP.SLOPE_BUILD, or something in the way is skipped and logged.
- Ground comes from Clearance.ground() traces, never a guess. Ring 2 may run past the landscape: a spot with no
  ground (or only water) is logged and skipped.
- Buildings stay OP.EDGE_KEEP inside the block line, so the streets, sidewalks and job 34's lamps stay clear.
- Repeated parts are instanced: one InstancedStaticMeshComponent actor per part and material.

Run in the live editor (PC session only, after job 112 ring2_roads):
    py "Scripts/park_r2_sports.py"
Log: park_r2_sports.txt next to this script.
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

P = "sptx_"
FOLDER = "City/Ring2/Sports"
THEME = "sports"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
TR = "/Game/City/Traffic/"
PL = "/Game/City/Plazas/"
PK = "/Game/Bay/ParkDetail/"
RB = "/Game/City/RealBuildings/"
RF = "/Game/City/Rooftops/"
SG = "/Game/City/Signage/"

# Existing materials only, first choice first. A key with no loadable path stops the run before anything is
# destroyed (RULES checklist item 8: every asset path must exist on main).
MATS = {
    "stone_white": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "stone_cream": [SF + "MI_SF_StoneLight", SF + "MI_SF_PaleStone"],
    "stone_trim": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "white_trim": [PL + "M_PLZ_White", SF + "MI_SF_PaleStone"],
    "plinth": [SF + "MI_SF_Stone", PL + "M_PLZ_Stone"],
    "plinth_cap": [RB + "M_RB_PathGranite", SF + "MI_SF_Stone"],
    "marble": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "black_marble": ["/Game/Materials/Exterior/M_Ext_BlackMarble", SF + "MI_SF_BlackStone"],
    "concrete": [PL + "M_PLZ_Concrete", RF + "M_Roof_Concrete"],
    "granite": [RB + "M_RB_PathGranite", PL + "M_PLZ_StoneDark"],
    "window_lit": [SF + "MI_SF_Panel_upper", "/Game/City/Shops/M_SHOP_WarmGlass"],
    "window_dim": [SF + "MI_SF_DimCurtain", SF + "MI_SF_DimBlinds"],
    "window_dark": [RF + "M_Roof_Glass", SF + "MI_SF_GlassUpper"],
    "glass_body": [RF + "M_Roof_Glass", SF + "MI_SF_GlassUpper"],
    "shop_glass": [SF + "MI_SF_Glass"],
    "glass": [SF + "MI_SF_Glass"],
    "rail_glass": [SF + "MI_SF_Glass"],
    "int_gym": [SF + "MI_SF_Panel_upper_dining", SF + "MI_SF_Panel_upper"],
    "int_bar": [SF + "MI_SF_Panel_restaurant", SF + "MI_SF_DimCurtain"],
    "int_cafe": [SF + "MI_SF_Panel_cafe", SF + "MI_SF_Panel_restaurant"],
    "interior_floor": [RB + "M_RB_PathGranite", SF + "MI_SF_Paving"],
    "soffit_glow": ["/Game/Materials/Exterior/M_Ext_WarmDownlight", RB + "M_RB_DownlightDim"],
    "crown_glow": [SG + "M_SGN_GlowWhite", RB + "M_RB_DownlightDim"],
    "lantern": [RB + "M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "aviation": [RF + "M_Roof_RedLight"],
    "mullion": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "mullion_light": [RB + "M_RB_LightMetal", LX + "M_Lifex_BrushedSteel"],
    "spandrel": [SF + "MI_SF_BlackStone", RF + "M_Roof_Glass"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "roof": ["/Game/Materials/Tower/M_Roof_Membrane", RF + "M_Roof_Grey"],
    "roof_metal": [RF + "M_Roof_Metal", RB + "M_RB_LightMetal"],
    "grille": ["/Game/Materials/Tower/M_Roof_Grille", RF + "M_Roof_Metal"],
    "awning": [LX + "M_Lifex_AwningTeal", SF + "MI_SF_AwningCream"],
    "awning2": [LX + "M_Lifex_AwningRed", SF + "MI_SF_AwningCream"],
    "umbrella": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "pavers": [LX + "M_Lifex_PaverField", RB + "M_RB_Pavers"],
    "pavers_light": [PK + "MI_ParkX_Pave", LX + "M_Lifex_PaverField"],
    "play_pad": [LX + "M_Lifex_PaverBorder", PL + "M_PLZ_Concrete"],
    "line_white": [PL + "M_PLZ_White"],
    "lawn": [PK + "MI_ParkX_Grass", "/Game/Bay/MI_Bay_Lawn"],
    "pitch": [PK + "MI_ParkX_Grass", "/Game/Bay/MI_Bay_Lawn"],
    "track": [TR + "M_Traf_Paint_rosso", TR + "M_Traf_Paint_red"],
    "leaf": [PK + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": [PK + "MI_ParkX_Leaf_lime", PK + "MI_ParkX_Leaf_plane"],
    "box_leaf": [PK + "MI_ParkX_Leaf_shrub_a", PK + "M_ParkX_HedgeCore"],
    "bark": [LX + "MI_Lifex_BarkDark", PK + "MI_ParkX_BarkDark"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", PL + "M_PLZ_Soil"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "bench_wood": [LX + "M_Lifex_BenchWood", RB + "M_RB_LightMetal"],
    "table_top": [LX + "M_Lifex_TableTop", PL + "M_PLZ_White"],
    "chair": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "water": [PL + "M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "jet": [PL + "M_PLZ_Jet"],
    "paint_nero": [TR + "M_Traf_Paint_nero"],
    "paint_perla": [TR + "M_Traf_Paint_perla"],
    "paint_argento": [TR + "M_Traf_Paint_argento"],
    "paint_notte": [TR + "M_Traf_Paint_notte"],
    "paint_blue": [TR + "M_Traf_Paint_blue"],
    "paint_white": [TR + "M_Traf_Paint_white"],
    "paint_orange": [TR + "M_Traf_Paint_arancio"],
    "car_glass": [TR + "M_Traf_Glass"],
    "tyre": [TR + "M_Traf_Tyre"],
    "rim": [TR + "M_Traf_Rim_lux", TR + "M_Traf_Chrome"],
    "head_lamp": [TR + "M_Traf_Head"],
    "tail_lamp": [TR + "M_Traf_Tail"],
    "screen": [SG + "M_SGN_GlowCool", "/Game/City/Shops/M_SHOP_Glow"],
    "screen_white": [SG + "M_SGN_GlowWhite", SG + "M_SGN_GlowCool"],
    "glow_warm": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "seat": [TR + "M_Traf_Paint_blue", TR + "M_Traf_Paint_navy"],
    "seat_white": [TR + "M_Traf_Paint_white", TR + "M_Traf_Paint_perla"],
}

# Invented names only (never a real business or team). Signs take them in order, per run.
NAMES = {
    "stadium": ["Meridian Park", "The Harbour Bowl", "Southbank Stadium", "Fieldstone Ground", "The Salt Yard"],
    "bar": ["The Blue Line", "Extra Time", "Full Court", "The Bullpen", "Sixth Man Tap", "Grandstand",
            "Power Play", "The Dugout", "Buzzer Beater", "Hat Trick House", "The Anchor Bar", "Ninth Inning",
            "The Away End", "Sudden Death Saloon", "The Touchline"],
    "rec": ["Harbourpoint Rec Centre", "The Field House", "Southbank Athletic Club", "The Training Hall"],
    "aquatic": ["Tidewater Aquatic Centre", "The Blue Hall", "Saltmarsh Pool House", "The Deep End"],
    "practice": ["Southbank Fields", "The Training Grounds", "Copper Line Park"],
}
NAME_STEMS = ["Marbeck", "Rosmund", "Haverly", "Deverell", "Brackwell", "Elsmere", "Garrow", "Ivesby", "Jessamy",
              "Lorimer", "Merrow", "Nettlefold", "Oakhurst", "Quenby", "Talmadge", "Wendle", "Ashdown", "Carrick",
              "Dunmore", "Fairleigh", "Halvering", "Pellow", "Seveland", "Tamsin", "Ulvane", "Vossberg", "Westerly",
              "Albrecht", "Brisenden", "Calvane", "Delacourt", "Emberly", "Fenmore", "Gilroyd", "Hesketh", "Ilsley",
              "Kestrel", "Lavalliere", "Mordaunt", "Orrin", "Pemberton-Hale", "Rathmore", "Sinclaire", "Trevane"]
NAME_PATTERNS = {
    "bar": ["The {s} Arms", "{s} & {t} Taproom", "The {s} Sports Bar", "{s} Public House"],
    "stadium": ["{s} Park", "The {s} Ground", "{s} Stadium"],
    "rec": ["{s} Rec Centre", "The {s} Field House"],
    "aquatic": ["{s} Aquatic Centre", "The {s} Pool"],
    "practice": ["{s} Fields", "{s} Training Ground"],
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

G = -3800.0           # street level
RIM = 150.0           # a plinth runs this far past its footprint on every side (cm)
Z_STEP = 20.0         # a plinth top sits this far above the highest ground under it (cm)
PLINTH_BELOW = 100.0  # a plinth starts this far under the lowest ground, so nothing floats (cm)
LINE_KEEP = 60.0      # forecourt pieces stay this far inside the block line (job 34's base course ends on the line)
PAVE_KEEP = 3.0       # the ring paving's outer edge stays this far inside the block line, meeting job 34's sidewalk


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
    """A local frame: lx forward, ly left, z up from oz. Parts take z0..z1 (bottom and top)."""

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


def site_ground(clear, x, y):
    """Ground z at x, y, or None for no ground (and for a hit that is sky or water, not land)."""
    z = clear.ground(x, y)
    if z is None or z > 50000.0 or z < G - 200.0:
        return None
    return z


def sample_ground(clear, cx, cy, w, d, yaw=0.0, n=5):
    """(lowest, highest) ground over an n x n grid across a w x d rectangle, or None if any sample has no ground."""
    zs = []
    for i in range(n):
        for j in range(n):
            x, y = rel(cx, cy, yaw, (i / (n - 1.0) - 0.5) * w, (j / (n - 1.0) - 0.5) * d)
            z = site_ground(clear, x, y)
            if z is None:
                return None
            zs.append(z)
    return min(zs), max(zs)


def find_lot(clear, spots, w, d, h, yaw, what, slope=None, margin=50.0):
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
            why = clear.blocked_by(x0, x1, y0, y1, mn - PLINTH_BELOW, base + h, margin=margin)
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
    f.box("plinth_shadow", "black", 0.0, 0.0, -8.0, -6.0, w + 4.0, d + 4.0)   # the cap's shadow gap
    f.box("plinth_cap", cap, 0.0, 0.0, -6.0, 0.5, w + 8.0, d + 8.0)


def steps_down(f, clear, s, side_y, width, lx=0.0, what="steps"):
    """Steps from the plinth edge at local y = side_y (the -y or +y face) down to the ground in front, when the
    base stands more than 25 cm above it. Treads 34 cm, risers up to 17 cm."""
    sgn = -1.0 if side_y < 0 else 1.0
    edge = sgn * (s["d"] / 2.0 + RIM)
    x, y = f.world(lx, edge + sgn * 120.0)
    gz = site_ground(clear, x, y)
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


# ------------------------------------------------------------------ small parts
def tree(f, rng, lx, ly, z0, h, leaf="leaf", leaf2="leaf2", bark="bark", grate=True):
    """A street or park tree: a flared trunk in three tapered lengths, a two-whorl branch structure and a layered
    crown (a darker inner mass, lighter outer sprays). The pit is a metal frame with soil, not a solid plate."""
    r0 = 13.0 + h / 110.0
    f.cyl("tree_flare", bark, lx, ly, z0 - 20.0, z0 + h * 0.06, r0 * 1.5)
    f.cyl("tree_trunk", bark, lx, ly, z0 + h * 0.05, z0 + h * 0.34, r0)
    f.cyl("tree_trunk", bark, lx, ly, z0 + h * 0.34 - 2.0, z0 + h * 0.55, r0 * 0.72)
    f.cyl("tree_trunk", bark, lx, ly, z0 + h * 0.55 - 2.0, z0 + h * 0.68, r0 * 0.46)
    for k in range(6):
        a = k * 60.0 + rng.uniform(-18.0, 18.0)
        ln = h * rng.uniform(0.24, 0.34)
        pitch = -48.0 + rng.uniform(-12.0, 10.0)
        dx, dy = rel(0.0, 0.0, a, ln * 0.35, 0.0)
        f.rod("tree_limb", bark, lx + dx, ly + dy, z0 + h * rng.uniform(0.48, 0.58), ln, r0 * 0.34,
              yaw=a, pitch=pitch)
        ex, ey = rel(0.0, 0.0, a, ln * 0.7, 0.0)
        f.rod("tree_twig", bark, lx + ex, ly + ey, z0 + h * rng.uniform(0.62, 0.70), ln * 0.55, r0 * 0.16,
              yaw=a + 40.0, pitch=pitch - 25.0)
    crown = h * 0.33
    for i in range(12):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(0.10, 0.62) * crown
        dx, dy = rel(0.0, 0.0, a, rr, 0.0)
        zc = z0 + h * rng.uniform(0.60, 0.90)
        sc = crown * rng.uniform(0.36, 0.58)
        f.ell("tree_crown", leaf2 if rr < crown * 0.35 else leaf, lx + dx, ly + dy, zc,
              sc, sc * rng.uniform(0.85, 1.1), sc * 0.72, yaw=a)
    f.ell("tree_crown", leaf, lx, ly, z0 + h * 0.93, crown * 0.55, crown * 0.55, crown * 0.42)
    if grate:                                   # a metal tree-pit frame with soil inside
        fs = 160.0
        for s in (-1.0, 1.0):
            f.box("tree_grate", "dark_metal", lx, ly + s * (fs / 2.0 - 6.0), z0 - 1.0, z0 + 1.5, fs - 24.0, 12.0)
            f.box("tree_grate", "dark_metal", lx + s * (fs / 2.0 - 6.0), ly, z0 - 1.0, z0 + 1.5, 12.0, fs)
        f.box("tree_pit", "soil", lx, ly, z0 - 2.0, z0 + 0.5, fs - 24.0, fs - 24.0)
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
        f.cyl("palm_trunk", "bark", x + dx / 2.0, y + dy / 2.0, z0 + k * sh - 2.0, z0 + (k + 1) * sh, r)
        f.cyl("palm_ring", "bark", x + dx, y + dy, z0 + (k + 1) * sh - 6.0, z0 + (k + 1) * sh, r + 2.5)
        x, y = x + dx, y + dy
    top = z0 + h - 60.0
    f.cyl("palm_crownshaft", "box_leaf", x, y, top - 30.0, top + 35.0, 24.0)
    f.ell("palm_head", "box_leaf", x, y, top + 20.0, 34.0, 34.0, 55.0)
    for k in range(6):                        # the skirt of dead fronds hanging under the crown
        a = k * 60.0 + rng.uniform(-15.0, 15.0)
        fx, fy = rel(x, y, a, 60.0, 0.0)
        f.boxc("palm_skirt", "bark", fx, fy, top - 14.0, 180.0, 44.0, 3.0,
               yaw=a, pitch=-rng.uniform(55.0, 75.0))
    n = 16
    for k in range(n):                        # each frond arches: a wide inner half, a narrower drooping outer half
        a = k * 360.0 / n + rng.uniform(-8.0, 8.0)
        ln = rng.uniform(320.0, 400.0)
        p = rng.uniform(-5.0, 30.0) if k % 3 == 0 else -rng.uniform(5.0, 30.0)
        p2 = p - rng.uniform(25.0, 40.0)
        l1, l2 = ln * 0.52, ln * 0.52
        rl = rng.uniform(-12.0, 12.0)
        cx, cy = rel(x, y, a, math.cos(math.radians(p)) * l1 / 2.0, 0.0)
        f.boxc("palm_frond", "leaf2", cx, cy, top + 40.0 + math.sin(math.radians(p)) * l1 / 2.0, l1, 64.0, 4.0,
               yaw=a, pitch=p, roll=rl)
        ex = math.cos(math.radians(p)) * l1
        ez = top + 40.0 + math.sin(math.radians(p)) * l1
        cx, cy = rel(x, y, a, ex + math.cos(math.radians(p2)) * l2 / 2.0, 0.0)
        f.boxc("palm_frond", "leaf2", cx, cy, ez + math.sin(math.radians(p2)) * l2 / 2.0, l2, 40.0, 4.0,
               yaw=a, pitch=p2, roll=rl)
    if uplight:
        f.cyl("palm_uplight", "glow_warm", lx, ly, z0 - 1.0, z0 + 4.0, 18.0)   # at the palm's own foot
        if light:
            f.light("palm_light", lx, ly, 120.0, 900.0, 900.0, (255, 214, 170))
    bump("palms")


def topiary(f, lx, ly, z0, kind=0, size=1.0):
    """A carved stone planter (plinth, body, lip) with a clipped box topiary: a ball, a cone or a two-ball stack."""
    s = 80.0 * size
    f.box("planter_base", "planter", lx, ly, z0 - 2.0, z0 + 12.0, s + 16.0, s + 16.0)
    f.box("planter_cap", "plinth_cap", lx, ly, z0 + 10.0, z0 + 14.0, s + 10.0, s + 10.0)
    f.box("planter_body", "planter", lx, ly, z0 + 12.0, z0 + 72.0 * size, s, s)
    f.box("planter_band", "brass", lx, ly, z0 + 40.0, z0 + 43.0, s + 2.0, s + 2.0)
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
    """A long low stone planter with a capped rim, clipped shrubs and a flower edge."""
    f.box("bed_wall", "planter", lx, ly, z0 - 2.0, z0 + 42.0, length, width)
    for s in (-1.0, 1.0):                                   # cap course, proud of the wall, open in the middle
        f.box("bed_cap", "plinth_cap", lx, ly + s * (width / 2.0 - 4.0), z0 + 42.0, z0 + 46.0, length - 24.0, 16.0)
        f.box("bed_cap", "plinth_cap", lx + s * (length / 2.0 - 4.0), ly, z0 + 42.0, z0 + 46.0, 16.0, width + 8.0)
    f.box("bed_soil", "soil", lx, ly, z0 + 38.0, z0 + 44.0, length - 20.0, width - 20.0)
    n = max(2, int(length / 70.0))
    for i in range(n):
        x = lx - length / 2.0 + 35.0 + (length - 70.0) * i / max(1, n - 1)
        f.ell("bed_shrub", "box_leaf", x, ly + rng.uniform(-8.0, 8.0), z0 + 76.0, 38.0, width * 0.36, 32.0)
        if i % 2 == 0:
            f.ell("bed_flower", flowers, x + 18.0, ly - width * 0.32, z0 + 52.0, 14.0, 12.0, 8.0)
    bump("planter beds")


def bench(f, lx, ly, z0, yaw):
    """A park bench, 1.8 m: three seat slats, two back slats, cast end frames with feet and arms. It faces
    local -x of its turn."""
    bf = f.sub(lx, ly, yaw, z0)
    for k in range(3):
        bf.box("bench_slat", "bench_wood", -18.0 + k * 14.0, 0.0, 42.0, 46.0, 11.0, 180.0)
    for k in range(2):
        bf.box("bench_slat", "bench_wood", 22.0 + k * 2.0, 0.0, 58.0 + k * 16.0, 68.0 + k * 16.0, 3.0, 180.0)
    bf.box("bench_backrail", "black", 25.0, 0.0, 84.0, 90.0, 4.0, 180.0)
    for sy in (-80.0, 80.0):
        bf.box("bench_frame", "black", 0.0, sy, 0.0, 46.0, 46.0, 6.0)
        bf.box("bench_frame", "black", 24.0, sy, 46.0, 86.0, 5.0, 6.0)
        bf.box("bench_foot", "black", 0.0, sy, 0.0, 3.0, 56.0, 10.0)
        bf.box("bench_arm", "black", 8.0, sy, 64.0, 68.0, 40.0, 5.0)
        bf.box("bench_arm_post", "black", 26.0, sy, 46.0, 64.0, 4.0, 5.0)
    bump("benches")


def lamp_post(f, lx, ly, z0, h=420.0):
    """A classic black lamp post: a stepped base, a fluted pole, a lantern with a warm glass and a cap."""
    f.cyl("lamp_base", "black", lx, ly, z0 - 2.0, z0 + 40.0, 16.0)
    f.cyl("lamp_base", "black", lx, ly, z0 + 40.0, z0 + 60.0, 11.0)
    f.cyl("lamp_pole", "black", lx, ly, z0 + 58.0, z0 + h - 50.0, 6.0)
    f.cyl("lamp_collar", "brass", lx, ly, z0 + h - 52.0, z0 + h - 44.0, 8.0)
    f.box("lamp_lantern", "lantern", lx, ly, z0 + h - 40.0, z0 + h + 12.0, 26.0, 26.0)
    for sx in (-1.0, 1.0):                              # the lantern's four corner posts and its bands
        for sy in (-1.0, 1.0):
            f.box("lamp_mullion", "black", lx + sx * 14.0, ly + sy * 14.0, z0 + h - 44.0, z0 + h + 16.0, 3.0, 3.0)
    f.box("lamp_band", "black", lx, ly, z0 + h - 46.0, z0 + h - 42.0, 34.0, 34.0)
    f.box("lamp_band", "black", lx, ly, z0 + h + 14.0, z0 + h + 18.0, 34.0, 34.0)
    f.cone("lamp_cap", "black", lx, ly, z0 + h + 16.0, z0 + h + 44.0, 26.0)
    f.cyl("lamp_finial", "brass", lx, ly, z0 + h + 42.0, z0 + h + 54.0, 3.0)
    bump("lamps")


def bistro_set(f, rng, lx, ly, z0, umbrella="umbrella", chairs=2):
    """A round cafe table with bistro chairs facing it and, if umbrella, a square market umbrella over it."""
    f.cyl("cafe_top", "table_top", lx, ly, z0 + 72.0, z0 + 75.0, 36.0)
    f.cyl("cafe_rim", "steel", lx, ly, z0 + 75.0, z0 + 76.2, 37.0)
    f.cyl("cafe_collar", "black", lx, ly, z0 + 68.0, z0 + 72.0, 5.0)
    f.cyl("cafe_stem", "black", lx, ly, z0, z0 + 68.0, 3.0)
    f.cyl("cafe_foot", "black", lx, ly, z0 - 1.0, z0 + 2.0, 24.0)
    f.ell("cafe_foot_dome", "black", lx, ly, z0 + 2.0, 10.0, 10.0, 6.0)
    f.cyl("cafe_candle", "glow_warm", lx, ly, z0 + 76.2, z0 + 83.0, 3.0)
    for k in range(chairs):
        a = k * 360.0 / chairs + rng.uniform(-10.0, 10.0)
        cf = f.sub(*rel(lx, ly, a, 62.0, 0.0), yaw=a + 180.0, z=z0)   # each chair faces the table
        cf.box("chair_seat", "chair", 0.0, 0.0, 44.0, 48.0, 42.0, 42.0)
        cf.box("chair_back", "chair", -20.0, 0.0, 48.0, 88.0, 3.0, 40.0)
        for dy in (-18.0, 18.0):                                     # the back's uprights and top rail
            cf.box("chair_back_post", "chair", -20.0, dy, 40.0, 90.0, 3.0, 3.0)
        cf.box("chair_back_top", "chair", -20.0, 0.0, 86.0, 90.0, 4.0, 40.0)
        for dx, dy in ((-18.0, -18.0), (-18.0, 18.0), (18.0, -18.0), (18.0, 18.0)):
            cf.box("chair_leg", "black", dx, dy, 0.0, 44.0, 2.5, 2.5)
    if umbrella:
        f.cyl("umb_pole", "black", lx, ly, z0 + 75.0, z0 + 255.0, 2.5)
        for k in range(8):
            a = k * 45.0
            cx, cy = rel(lx, ly, a, 70.0, 0.0)
            f.boxc("umb_panel", umbrella, cx, cy, z0 + 238.0, 148.0, 110.0, 2.0, yaw=a, pitch=-14.0)
        for k in range(8):                                          # the valance hanging off the edge
            a = k * 45.0
            cx, cy = rel(lx, ly, a, 138.0, 0.0)
            f.boxc("umb_valance", umbrella, cx, cy, z0 + 216.0, 2.0, 104.0, 22.0, yaw=a)
        f.cyl("umb_finial", "black", lx, ly, z0 + 250.0, z0 + 266.0, 4.0)
    bump("cafe tables")


def heater(f, lx, ly, z0):
    """A patio heater: a weighted foot, a steel pole, a shielded glowing burner under a hood with a rim."""
    f.cyl("heat_base", "dark_metal", lx, ly, z0, z0 + 8.0, 22.0)
    f.cyl("heat_base_cap", "steel", lx, ly, z0 + 8.0, z0 + 14.0, 16.0)
    f.cyl("heat_pole", "steel", lx, ly, z0 + 14.0, z0 + 200.0, 4.0)
    f.cyl("heat_glow", "glow_warm", lx, ly, z0 + 200.0, z0 + 214.0, 14.0)
    f.cyl("heat_tube", "glass", lx, ly, z0 + 198.0, z0 + 216.0, 17.0)     # glass shield round the burner
    f.cyl("heat_hood", "dark_metal", lx, ly, z0 + 214.0, z0 + 222.0, 42.0)
    f.cyl("heat_hood_rim", "steel", lx, ly, z0 + 222.0, z0 + 224.0, 44.0)


def string_lights(f, p0, p1, z, sag=28.0, every=55.0):
    """Bulbs along a sagging line from p0 to p1 (local xy), hung at z."""
    d = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    n = max(2, int(d / every))
    for k in range(1, n):
        s = k / float(n)
        f.ell("bulb", "glow_warm", p0[0] + (p1[0] - p0[0]) * s, p0[1] + (p1[1] - p0[1]) * s,
              z - sag * 4.0 * s * (1.0 - s), 4.5, 4.5, 5.5)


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
    cf.box("car_grille", "black", 251.0, 0.0, 46.0, 62.0, 2.0, 96.0)
    cf.box("car_grille_bar", "steel", 252.2, 0.0, 52.0, 55.0, 1.0, 88.0)
    for dx in (-251.5, 251.5):                          # plates
        cf.box("car_plate", "line_white", dx, 0.0, 30.0, 42.0, 1.5, 46.0)
    for dy in (-1.0, 1.0):                              # mirrors on their arms
        cf.box("car_mirror_arm", "black", 78.0, dy * 96.0, 92.0, 98.0, 10.0, 6.0)
        cf.box("car_mirror", paint, 82.0, dy * 104.0, 88.0, 102.0, 12.0, 16.0)
    for dy in (-96.0, 96.0):                            # shut lines and handles on the flanks
        for dx in (-20.0, 60.0):
            cf.box("car_shut", "black", dx, dy, 30.0, 72.0, 1.0, 1.0)
        cf.box("car_handle", "brass", 10.0, dy, 66.0, 69.0, 16.0, 2.0)
    bump("cars")


def canopy(f, lx, ly, z, depth, width, posts=True, edge="brass", yaw=0.0, soffit="soffit_glow", post_z0=0.0):
    """A flat entrance canopy reaching out along local -y of yaw: a thin slab with a lit soffit and a metal fascia,
    on two slim posts at its front corners (posts start at local z post_z0, the ground under them)."""
    cf = f.sub(lx, ly, yaw)
    cf.box("canopy", "black", 0.0, -depth / 2.0, z, z + 22.0, width, depth)
    cf.box("canopy_soffit", soffit, 0.0, -depth / 2.0, z - 1.5, z, width - 30.0, depth - 30.0)
    cf.box("canopy_fascia", edge, 0.0, -depth + 2.0, z - 4.0, z + 26.0, width + 4.0, 4.0)
    cf.box("canopy_drip", "black", 0.0, -depth - 1.0, z - 6.0, z - 2.0, width, 2.0)
    for sx in (-1.0, 1.0):
        cf.box("canopy_fascia", edge, sx * (width / 2.0 + 2.0), -depth / 2.0, z - 4.0, z + 26.0, 4.0, depth)
        if posts:
            cf.cyl("canopy_post", edge, sx * (width / 2.0 - 25.0), -depth + 25.0, post_z0 - 5.0, z, 6.0)
            cf.cyl("canopy_post_base", "dark_metal", sx * (width / 2.0 - 25.0), -depth + 25.0, post_z0 - 5.0,
                   post_z0 + 2.0, 11.0)


def awning(ff, u, width, z_top, mk, proj=150.0, slope=20.0):
    """A sloping fabric awning on a face frame: the cloth, a scalloped valance, and two slim arms."""
    p = math.radians(slope)
    ln = proj / math.cos(p)
    ff.boxc("awning", mk, proj / 2.0, u, z_top - math.tan(p) * proj / 2.0, ln, width, 2.0, pitch=-slope)
    zf = z_top - math.tan(p) * proj
    n = max(3, int(width / 45.0))                     # a scalloped hem, not one flat band
    for i in range(n):
        uu = u - width / 2.0 + width * (i + 0.5) / n
        ff.box("awning_valance", mk, proj, uu, zf - (22.0 if i % 2 else 32.0), zf, 2.0, width / n - 1.0)
    for s in (-1.0, 1.0):
        ff.boxc("awning_arm", "black", proj / 2.0, u + s * (width / 2.0 - 6.0),
                z_top - math.tan(p) * proj / 2.0 - 14.0, ln, 2.5, 2.5, pitch=-slope)
    ff.box("awning_box", "black", 5.0, u, z_top - 6.0, z_top + 10.0, 10.0, width + 6.0)


def curtain_wall(f, rng, u0, u1, z0, z1, floor_h, bay, glass="glass", lit="window_lit", lit_share=0.25,
                 mull="mullion", spandrel="spandrel", depth=0.0):
    """A curtain wall on a face frame (local x out of the face, y along it) from u0 to u1, z0 to z1: a lit room
    behind a real glass pane (a share of the rooms lit warm at night), vertical mullions with steel caps every
    bay, a sill pan, a transom and a spandrel at every floor. depth is the face's x."""
    nb = max(1, int(round((u1 - u0) / bay)))
    bw = (u1 - u0) / nb
    nf = max(1, int(round((z1 - z0) / floor_h)))
    fh = (z1 - z0) / nf
    for k in range(nf):
        zb = z0 + k * fh
        zt = zb + fh
        for i in range(nb):
            u = u0 + bw * (i + 0.5)
            mk = lit if rng.random() < lit_share else glass
            f.box("cw_interior", mk, depth + 1.0, u, zb + 72.0, zt - 6.0, 2.0, bw - 10.0)   # the lit room
            f.box("cw_pane", glass, depth + 5.0, u, zb + 74.0, zt - 8.0, 2.0, bw - 6.0)      # glass in front
        f.box("cw_spandrel", spandrel, depth + 4.0, (u0 + u1) / 2.0, zb, zb + 70.0, 4.0, u1 - u0)
        f.box("cw_sill", "steel", depth + 10.0, (u0 + u1) / 2.0, zb + 68.0, zb + 72.0, 16.0, u1 - u0)
        f.box("cw_head", "black", depth + 6.0, (u0 + u1) / 2.0, zt - 8.0, zt, 4.0, u1 - u0)
        f.box("cw_transom", mull, depth + 8.0, (u0 + u1) / 2.0, zb + 74.0, zb + 82.0, 6.0, u1 - u0)
    for i in range(nb + 1):
        u = u0 + bw * i
        f.box("cw_mullion", mull, depth + 9.0, u, z0, z1, 10.0, 7.0)
        f.box("cw_mullion_cap", "steel", depth + 15.0, u, z0, z1, 2.0, 3.0)
    f.box("cw_transom", mull, depth + 8.0, (u0 + u1) / 2.0, z1 - 4.0, z1 + 4.0, 8.0, u1 - u0)


def shopfront(f, rng, u0, u1, z0, z1, interior="int_cafe", glass="shop_glass", frame="black", depth=0.0,
              recess=35.0, room=260.0, sill=40.0, door_at=None, lift=0.0):
    """A lit shopfront on a face frame (x out, y along): a stall riser, glass in a slim black frame set back
    `recess` cm, and a warm room `room` cm deep behind it (back wall, ceiling glow), so it reads as a lit room."""
    w = u1 - u0
    uc = (u0 + u1) / 2.0
    gx = depth - recess
    f.box("sf_riser", frame, gx + 4.0, uc, z0, z0 + sill, 10.0, w)
    f.box("sf_riser_cap", "steel", gx + 7.0, uc, z0 + sill - 2.0, z0 + sill, 16.0, w + 2.0)
    f.box("sf_glass", glass, gx, uc, z0 + sill, z1 - 8.0, 2.0, w - 8.0)
    f.box("sf_head", frame, gx + 3.0, uc, z1 - 10.0, z1, 8.0, w)
    f.box("sf_head_glow", "soffit_glow", gx - 2.0, uc, z1 - 10.0, z1 - 8.0, 4.0, w - 10.0)
    n = max(1, int(round(w / 180.0)))
    for i in range(n + 1):
        f.box("sf_frame", frame, gx + 3.0, u0 + w * i / n, z0 + sill, z1 - 10.0, 7.0, 6.0)
    f.box("sf_room", interior, gx - room, uc, z0, z1, 6.0, w)                       # lit back wall
    for s in (-1.0, 1.0):                                                           # room side walls
        f.box("sf_side", interior, gx - room / 2.0, uc + s * (w / 2.0 - 2.0), z0, z1, room, 4.0)
    f.box("sf_floor", "interior_floor", gx - room / 2.0, uc, z0 - 2.0 + lift, z0 + 1.0 + lift, room, w)
    f.box("sf_mat", "pavers", gx - 60.0, door_at if door_at is not None else uc, z0 + 1.0 + lift,
          z0 + 2.2 + lift, 110.0, 130.0)
    f.box("sf_ceiling", "soffit_glow", gx - room / 2.0, uc, z1 - 2.0 + lift, z1 + 4.0 + lift, room, w)
    # the room's back bar: two shelves, a lit counter and bottles, so the glass shows a place, not a flat glow
    f.box("sf_backbar", "dark_metal", gx - room + 24.0, uc, z0 + 1.0 + lift, z0 + 96.0 + lift, 46.0, w * 0.74)
    f.box("sf_backbar_top", "steel", gx - room + 24.0, uc, z0 + 96.0 + lift, z0 + 100.0 + lift, 52.0, w * 0.74 + 4.0)
    for zz in (150.0, 200.0):
        f.box("sf_shelf", "steel", gx - room + 26.0, uc, z0 + zz + lift, z0 + zz + 4.0 + lift, 40.0, w * 0.66)
        for i in range(7):
            f.cyl("sf_bottle", "glass", gx - room + 26.0, uc - w * 0.3 + i * w * 0.1, z0 + zz + 4.0 + lift,
                  z0 + zz + 26.0 + lift, 3.0)
    for u in (uc - w * 0.22, uc + w * 0.22):                                        # pendants over the bar
        f.box("sf_pendant_stem", "black", gx - room * 0.55, u, z1 - 55.0 + lift, z1 - 2.0 + lift, 1.2, 1.2)
        f.ell("sf_pendant", "glow_warm", gx - room * 0.55, u, z1 - 61.0 + lift, 9.0, 9.0, 7.0)
    for s in (-1.0, 1.0):                                                           # reveals
        f.box("sf_reveal", frame, gx + recess / 2.0, uc + s * (w / 2.0 - 3.0), z0, z1, recess, 6.0)
    if door_at is not None:
        dw = 110.0
        f.box("sf_door_thresh", "steel", gx + 3.0, door_at, z0 - 1.0, z0 + 1.0, 16.0, dw + 20.0)
        for s in (-1.0, 1.0):
            f.box("sf_door_jamb", frame, gx + 5.0, door_at + s * (dw / 2.0 + 3.0), z0, z0 + 230.0, 12.0, 6.0)
        f.box("sf_door_head", frame, gx + 5.0, door_at, z0 + 224.0, z0 + 230.0, 12.0, dw + 12.0)
        f.box("sf_door_leaf", glass, gx + 2.0, door_at, z0 + 1.0, z0 + 224.0, 3.0, dw)
        f.box("sf_door_bar", "brass", gx + 7.0, door_at, z0 + 95.0, z0 + 100.0, 3.0, dw * 0.7)
        f.box("sf_door_kick", "steel", gx + 4.0, door_at, z0 + 1.0, z0 + 25.0, 4.0, dw)


def big_screen(f, lx, ly, z0, w, h, yaw=0.0, mk="screen"):
    """A framed media screen on a wall: a black back box, a stepped dark-metal bezel, a lit face recessed
    behind the bezel and a thin warm glow edge, so close up it reads as a display, not a lit sticker."""
    ff = f.sub(lx, ly, yaw, z0)
    ff.box("screen_back", "black", 4.0, 0.0, 0.0, h + 24.0, 8.0, w + 24.0)          # x 0..8
    ff.box("screen_face", mk, 9.0, 0.0, 12.0, h + 12.0, 2.0, w)                    # x 8..10, in front of the box
    ff.box("screen_edge", "glow_warm", 9.0, 0.0, h + 12.0, h + 15.0, 2.0, w)
    for u, zc, su, sz in ((0.0, 6.0, w + 24.0, 12.0), (0.0, h + 18.0, w + 24.0, 12.0),
                         (-(w / 2.0 + 6.0), h / 2.0 + 12.0, 12.0, h),
                         (w / 2.0 + 6.0, h / 2.0 + 12.0, 12.0, h)):
        ff.box("screen_bezel", "dark_metal", 15.0, u, zc - sz / 2.0, zc + sz / 2.0, 10.0, su)   # x 10..20
    ff.box("screen_logo", "glow_warm", 21.0, 0.0, 4.0, 8.0, 2.0, w * 0.35)          # on the bezel face


# ------------------------------------------------------------------ ground-following paving, spots, garage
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
                pts[key] = site_ground(clear, wx, wy)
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
            dz = 0.6 if (i + j) % 2 else 0.0                                 # neighbours differ, so tops never alias
            b.box(f"pave_{mk}", mk, wx, wy, pts["c"] - 11.0 + dz, tx + 4.0, ty + 4.0, 24.0, f.yaw, pitch, roll)
            n += 1
    bump("paving tiles", n)
    return n


def spot_ok(clear, f, lx, ly, hx, hy, h, what):
    """Ground z at a local spot when a box of half sizes hx, hy and height h is clear there (then claimed), else None."""
    wx, wy = f.world(lx, ly)
    z = site_ground(clear, wx, wy)
    if z is None:
        return None
    x0, x1, y0, y1 = rect_bounds(wx, wy, 2 * hx, 2 * hy, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, z - 10.0, z + h, margin=10.0, what=what):
        return None
    clear.claim(x0, x1, y0, y1, z - 10.0, z + h)
    return z


def garage(b, clear, rng, cx, cy, yaw, w, d, decks, what, core_mk="stone_white"):
    """A 4-6 deck garage (job 24's look), kept but hidden (job 304): the same open decks, column grid, painted bays
    with parked cars, lit soffits, ramp and stone stair core, wrapped so no deck reads from the street - a lit
    shopfront podium and awnings at ground floor on the front and side faces, stone spandrels with a lit glass
    ribbon and real mullions over every upper deck, stone corner piers and a parapet band - with the vehicle entry
    off the back street through a signed portal in the wrapped back face. The bare top slab becomes a rooftop
    sports lounge (screen, bar, seating, pergola, glass rail) reached from the stair core door."""
    lh = 320.0
    h = decks * lh + 160.0                    # the stair core's top (its old full height)
    s = find_lot(clear, [(cx, cy)], w, d, decks * lh + 640.0, yaw, what)   # checked to the lounge screen top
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
                    f.box("gar_stripe", "line_white", lx + 140.0, ly, z, z + 0.6, 8.0, 500.0)
                lx += 280.0
        f.box("gar_light", "soffit_glow", 0.0, 0.0, (k + 1) * lh - 3.0, (k + 1) * lh, 40.0, d - 400.0)
    rl = math.hypot(2 * ramp[3], lh)
    slope = -math.degrees(math.atan2(lh, 2 * ramp[3]))
    f.boxc("gar_ramp", "concrete", ramp[0], ramp[1], lh / 2.0, 2 * ramp[2], rl, 25.0, roll=slope)
    for sx in (-1.0, 1.0):                        # guard rails along the ramp
        f.boxc("gar_ramp_rail", "steel", ramp[0] + sx * (ramp[2] - 10.0), ramp[1], lh / 2.0 + 110.0,
               8.0, rl, 8.0, roll=slope)
    f.box("gar_core", core_mk, core[0], core[1], 0.0, h, 2 * core[2], 2 * core[2])
    f.box("gar_core_glass", "window_lit", core[0] + core[2] + 1.0, core[1], 40.0, h - 60.0, 2.0, 140.0)
    f.box("gar_core_canopy", "steel", core[0] + core[2] + 60.0, core[1], 260.0, 272.0, 120.0, 300.0)
    f.box("gar_core_light", "soffit_glow", core[0] + core[2] + 60.0, core[1], 256.0, 260.0, 100.0, 280.0)

    # ---- job 304 wrap: shopfront podium + glass ribbon over the decks, so the garage reads as a retail block.
    # Face frames stand 2 cm proud of the slab edge (clear of the grille screens behind them). Local +x is the
    # street front (toward the district centre, the frame's yaw); the vehicle portal is in the back face.
    faces = [("front", f.sub(w / 2.0 + 2.0, 0.0, 0.0), d), ("side_p", f.sub(0.0, d / 2.0 + 2.0, 90.0), w),
             ("side_m", f.sub(0.0, -d / 2.0 - 2.0, -90.0), w)]
    back_ff = f.sub(-w / 2.0 - 2.0, 0.0, 180.0)
    wrap_faces = faces + [("back", back_ff, d)]
    for sx in (-1.0, 1.0):                       # stone corner piers, proud of the glass ribbon between them
        for sy in (-1.0, 1.0):
            f.box("gar_wrap_pier", core_mk, sx * w / 2.0, sy * d / 2.0, 0.0, decks * lh + 150.0, 100.0, 100.0)
            f.box("gar_wrap_pier_cap", "steel", sx * w / 2.0, sy * d / 2.0, decks * lh + 150.0, decks * lh + 158.0,
                  108.0, 108.0)
    for fname, ff, length in wrap_faces:
        for k in range(1, decks):                # one wrapped band per upper deck, between the slabs
            zb, zt = k * lh + 30.0, (k + 1) * lh
            u0, u1 = -length / 2.0 + 55.0, length / 2.0 - 55.0
            ff.box("gar_wrap_spandrel", "stone_cream", 3.0, 0.0, zb, zb + 68.0, 6.0, u1 - u0)
            ff.box("gar_wrap_sill", "steel", 6.0, 0.0, zb + 68.0, zb + 76.0, 12.0, u1 - u0 + 4.0)
            ff.box("gar_wrap_head", "black", 5.0, 0.0, zt - 12.0, zt, 10.0, u1 - u0 + 4.0)
            nb = max(3, int(round((u1 - u0) / 270.0)))
            bw = (u1 - u0) / nb
            for i in range(nb):
                u = u0 + bw * (i + 0.5)
                mk = "window_lit" if rng.random() < 0.45 else "window_dark"
                ff.box("gar_wrap_glass", mk, 4.0, u, zb + 76.0, zt - 12.0, 3.0, bw - 16.0)
            for i in range(nb + 1):
                u = u0 + bw * i
                ff.box("gar_wrap_mull", "black", 7.0, u, zb, zt, 10.0, 8.0)
                ff.box("gar_wrap_mullcap", "steel", 13.0, u, zb + 76.0, zt - 12.0, 2.0, 3.0)
        ff.box("gar_wrap_parapet", "stone_trim", 3.0, 0.0, decks * lh + 30.0, decks * lh + 150.0, 6.0,
               length - 110.0)                    # the parapet band over the top screen, stone outside
        ff.box("gar_wrap_coping", "steel", 4.0, 0.0, decks * lh + 150.0, decks * lh + 158.0, 14.0, length - 100.0)
    interiors = ("int_bar", "int_cafe", "int_gym")
    for fi, (fname, ff, length) in enumerate(faces):     # ground floor: three lit shopfronts a street face
        u0, u1 = -length / 2.0 + 70.0, length / 2.0 - 70.0
        step = (u1 - u0) / 3.0
        for i in range(3):
            a, b = u0 + i * step, u0 + (i + 1) * step
            shopfront(ff, rng, a + 8.0, b - 8.0, 32.0, lh - 10.0, interior=interiors[(fi + i) % 3],
                      recess=20.0, room=170.0, door_at=(a + b) / 2.0)
            awning(ff, (a + b) / 2.0, (b - a) * 0.6, lh - 26.0, "awning" if i % 2 == 0 else "awning2", proj=120.0)
        ff.text("garage_sign_" + fname, "SPORTS QUARTER PARKING", 18.0, 0.0, lh + 64.0, 42.0, (40, 36, 30))
    # back face at ground floor: the vehicle entry off the back street, shopfronts flanking the portal
    bu0, bu1 = -d / 2.0 + 70.0, d / 2.0 - 70.0
    for i, (a, b) in enumerate(((-470.0, bu0), (bu1, 470.0))):
        lo, hi = min(a, b), max(a, b)
        shopfront(back_ff, rng, lo + 8.0, hi - 8.0, 32.0, lh - 10.0, interior=interiors[(i + 1) % 3],
                  recess=20.0, room=170.0, door_at=(lo + hi) / 2.0)
    for sgn in (-1.0, 1.0):
        back_ff.box("gar_entry_pier", core_mk, 6.0, sgn * 445.0, 0.0, lh + 30.0, 12.0, 90.0)
    back_ff.box("gar_entry_lintel", "black", 8.0, 0.0, lh - 70.0, lh + 52.0, 14.0, 980.0)
    back_ff.text("garage_entry_sign", "PARKING - ENTRY", 20.0, 0.0, lh - 9.0, 34.0, (255, 214, 160))
    back_ff.box("gar_entry_light", "soffit_glow", 4.0, 0.0, lh - 74.0, lh - 70.0, 8.0, 900.0)
    back_ff.box("gar_entry_thresh", "black", -180.0, 0.0, 29.5, 32.5, 360.0, 760.0)  # dark apron inside the portal
    back_ff.box("gar_barrier_post", "dark_metal", 120.0, -330.0, 0.0, 135.0, 30.0, 30.0)
    back_ff.box("gar_barrier_arm", "line_white", 120.0, -50.0, 125.0, 135.0, 6.0, 560.0)
    back_ff.box("gar_barrier_tip", "paint_orange", 120.0, 190.0, 125.0, 135.0, 7.0, 80.0)
    back_ff.box("gar_barrier_light", "glow_warm", 120.0, -330.0, 135.0, 143.0, 12.0, 12.0)

    # ---- rooftop sports lounge on the top slab (its old bare roof), inside a glass rail inboard of the parapet
    rz = decks * lh + 30.0                       # top slab's top face, local z
    fz = rz + 2.5                                # lounge floor: pavers stand 0.5 cm clear of the slab, never coplanar
    f.box("roof_lounge_deck", "pavers", 0.0, 0.0, rz + 0.5, fz, w - 160.0, d - 160.0)
    for sx in (-1.0, 1.0):                       # glass rail round the lounge edge, with a steel handrail
        f.box("roof_rail_glass", "rail_glass", sx * (w / 2.0 - 85.0), 0.0, fz, fz + 105.0, 3.0, d - 170.0)
        f.box("roof_rail_cap", "steel", sx * (w / 2.0 - 85.0), 0.0, fz + 105.0, fz + 112.0, 8.0, d - 170.0)
        f.box("roof_rail_glass", "rail_glass", 0.0, sx * (d / 2.0 - 85.0), fz, fz + 105.0, w - 170.0, 3.0)
        f.box("roof_rail_cap", "steel", 0.0, sx * (d / 2.0 - 85.0), fz + 105.0, fz + 112.0, w - 170.0, 8.0)
    for sx in (-1.0, 1.0):                       # rail corner posts
        for sy in (-1.0, 1.0):
            f.cyl("roof_rail_post", "steel", sx * (w / 2.0 - 85.0), sy * (d / 2.0 - 85.0), fz, fz + 112.0, 4.0)
    door_lx = core[0] + 150.0                    # the lounge door in the stair core's lounge face, with its canopy
    for dx in (-58.0, 58.0):
        f.box("roof_door_jamb", "black", door_lx + dx, core[1] - core[2] - 4.0, fz, fz + 220.0, 6.0, 10.0)
    f.box("roof_door_leaf", "glass", door_lx, core[1] - core[2] - 6.0, fz + 2.0, fz + 214.0, 110.0, 3.0)
    f.box("roof_door_bar", "brass", door_lx, core[1] - core[2] - 9.0, fz + 100.0, fz + 106.0, 60.0, 4.0)
    f.box("roof_door_head", "black", door_lx, core[1] - core[2] - 4.0, fz + 214.0, fz + 224.0, 122.0, 10.0)
    f.box("roof_door_canopy", "steel", door_lx, core[1] - core[2] - 55.0, fz + 235.0, fz + 245.0, 180.0, 120.0)
    f.box("roof_door_light", "glow_warm", door_lx, core[1] - core[2] - 55.0, fz + 227.0, fz + 233.0, 100.0, 60.0)
    f.light("roof_door_light", door_lx, core[1] - core[2] - 160.0, fz + 220.0, 500.0, 1200.0)
    # big screen on a steel frame at the west end, facing the seating
    for ly in (-680.0, 480.0):
        f.cyl("roof_screen_post", "dark_metal", -1036.0, ly, fz, fz + 520.0, 7.0)
        f.box("roof_screen_foot", "dark_metal", -1036.0, ly, fz, fz + 8.0, 60.0, 60.0)
    big_screen(f.sub(-1030.0, -100.0, 0.0, fz), 0.0, 0.0, 115.0, 1100.0, 350.0)
    # bar along the north edge: stone counter, back-bar shelves with bottles, a canopy with pendants, stools
    f.box("roof_bar_counter", "stone_trim", 100.0, 1000.0, fz, fz + 108.0, 1100.0, 70.0)
    f.box("roof_bar_top", "black_marble", 100.0, 1000.0, fz + 108.0, fz + 114.0, 1140.0, 96.0)
    f.box("roof_bar_footrail", "brass", 100.0, 958.0, fz + 16.0, fz + 22.0, 1100.0, 5.0)
    for i in range(5):                           # panelled counter front, toward the lounge
        f.box("roof_bar_panel", "dark_metal", -350.0 + i * 225.0, 961.0, fz + 30.0, fz + 96.0, 180.0, 4.0)
    for lx in (-450.0, 650.0):
        f.cyl("roof_bar_post", "dark_metal", lx, 1100.0, fz, fz + 272.0, 5.0)
    f.box("roof_bar_canopy", "black", 100.0, 1080.0, fz + 262.0, fz + 272.0, 1180.0, 200.0)
    f.box("roof_bar_canopy_trim", "brass", 100.0, 982.0, fz + 258.0, fz + 274.0, 1180.0, 4.0)
    for zz in (150.0, 210.0):
        f.box("roof_bar_shelf", "steel", 100.0, 1110.0, fz + zz, fz + zz + 4.0, 1000.0, 50.0)
        for i in range(9):
            f.cyl("roof_bar_bottle", "glass", -380.0 + i * 120.0, 1110.0, fz + zz + 4.0, fz + zz + 28.0, 3.5)
    f.box("roof_bar_shelf_light", "glow_warm", 100.0, 1092.0, fz + 144.0, fz + 148.0, 1000.0, 4.0)
    for i in range(5):
        lx = -350.0 + i * 225.0
        f.cyl("roof_stool_seat", "chair", lx, 880.0, fz + 72.0, fz + 78.0, 20.0)
        f.cyl("roof_stool_stem", "steel", lx, 880.0, fz + 4.0, fz + 72.0, 3.0)
        f.cyl("roof_stool_foot", "dark_metal", lx, 880.0, fz, fz + 4.0, 16.0)
        f.box("roof_stool_back", "chair", lx, 859.0, fz + 78.0, fz + 108.0, 34.0, 3.0)
    for lx in (-250.0, 100.0, 450.0):
        f.cyl("roof_pendant_stem", "black", lx, 1040.0, fz + 190.0, fz + 262.0, 1.5)
        f.ell("roof_pendant", "glow_warm", lx, 1040.0, fz + 184.0, 9.0, 9.0, 7.0)
    # pergola over the seating, string lights under its beams
    for lx in (-450.0, 550.0):
        for ly in (-650.0, 650.0):
            f.cyl("roof_pergola_post", "dark_metal", lx, ly, fz, fz + 285.0, 6.0)
            f.cyl("roof_pergola_foot", "dark_metal", lx, ly, fz, fz + 6.0, 14.0)
    for ly in (-650.0, 650.0):
        f.box("roof_pergola_beam", "black", 50.0, ly, fz + 285.0, fz + 297.0, 1080.0, 14.0)
        string_lights(f, (-450.0, ly), (550.0, ly), fz + 278.0)
    for lx in (-400.0, -200.0, 0.0, 200.0, 400.0):
        f.box("roof_pergola_slat", "steel", lx, 0.0, fz + 297.0, fz + 305.0, 10.0, 1320.0)
    # seating facing the screen, cafe tables, a heater, planters and the roof plant in the far corner
    bench(f, 650.0, -200.0, fz, 0.0)
    bench(f, 650.0, 250.0, fz, 0.0)
    bistro_set(f, rng, -150.0, -450.0, fz, umbrella="umbrella", chairs=3)
    bistro_set(f, rng, -150.0, 250.0, fz, umbrella=None, chairs=2)
    bistro_set(f, rng, 800.0, -650.0, fz, umbrella="umbrella", chairs=2)
    heater(f, 800.0, -380.0, fz)
    topiary(f, 1020.0, 1020.0, fz, kind=1, size=1.1)
    topiary(f, -1020.0, -1020.0, fz, kind=0, size=1.1)
    f.box("roof_plant", "roof_metal", 940.0, -940.0, fz, fz + 170.0, 320.0, 280.0)
    f.box("roof_plant_grille", "grille", 940.0, -1081.0, fz + 20.0, fz + 150.0, 280.0, 2.0)
    f.light("roof_lounge_light", 0.0, 0.0, fz + 330.0, 900.0, 2200.0)
    f.light("roof_bar_light", 100.0, 800.0, fz + 240.0, 600.0, 1500.0)
    f.light("roof_screen_light", -600.0, -100.0, fz + 300.0, 700.0, 1800.0)
    faces[0][1].text("garage_lounge_sign", "SKYLINE SPORTS LOUNGE", 14.0, 0.0, decks * lh + 90.0, 44.0, (40, 36, 30))
    claim_site(clear, s, 20.0)
    bump("garage decks", decks)
    bump("garages wrapped")
    bump("rooftop lounges")
    log(f"  {what}: {decks} decks, wrapped podium and glass ribbon, vehicle portal at the back, rooftop sports lounge")
    return s


# ------------------------------------------------------------------ block helpers
SW_D = 1300.0         # street-wall depth (cm)
INNER = 6000.0        # the block's buildable square: 90 m less EDGE_KEEP each side
HALF = INNER / 2.0
FACE = HALF + RIM + 50.0   # forecourt paving starts here: past the wall's plinth rim and its 40 cm claim margin
PAVE_LINE = HALF + OP.EDGE_KEEP - PAVE_KEEP - 2.0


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


# ================================================================== the stadium
BA, BB = 1900.0, 1150.0           # the bowl's inner skin round the pitch
N = 64                           # segments round a ring
TIERS, TIER_OUT, TIER_RISE = 4, 130.0, 230.0
ROWS, ROW_RISE = 3, 55.0
ROW_D = TIER_OUT / ROWS       # rows butt inside their tier (50 cm pushed the last row 20 cm into the next tier)
CONC_O = 60.0 + TIERS * TIER_OUT + 90.0      # concourse glass ring (670)
FACADE_O = CONC_O + 20.0                      # 690
CONC_H = 430.0
ROOF_Z = 1250.0
GATE_ANGLES = (0.0, 180.0)        # on the long axis: the front gate faces the district centre (frame yaw fy)


def ell_at(o, t):
    """Point on the bowl's ellipse at offset o (cm, + outward) and angle t (rad); tangent yaw and arc rate."""
    a, b = BA + o, BB + o
    x, y = a * math.cos(t), b * math.sin(t)
    tx, ty = -a * math.sin(t), b * math.cos(t)
    return x, y, math.degrees(math.atan2(ty, tx)), math.hypot(tx, ty)


def ring(f, label, mk, o, z0, z1, thick, gap=-8.0, jit=0.4, skip=None, n=N):
    """A closed ring of n straight pieces at offset o (centre of the thickness). Each piece is as long as the ring's
    outer edge needs (so no wedge gaps), minus gap (negative: overlap). Neighbouring tops alternate by jit."""
    for i in range(n):
        t = 2.0 * math.pi * (i + 0.5) / n
        if skip is not None and skip(i, t):
            continue
        x, y, yaw, _ = ell_at(o, t)
        rate = ell_at(o + thick / 2.0, t)[3]
        seg = rate * 2.0 * math.pi / n - gap
        dz = jit if i % 2 else 0.0
        f.boxc(label, mk, x, y, (z0 + z1 + dz) / 2.0, seg, thick, (z1 - z0) + dz, yaw)


def gate_skip(i, t):
    deg = math.degrees(t) % 360.0
    return min(abs((deg - g + 180.0) % 360.0 - 180.0) for g in GATE_ANGLES) < 6.0


def pitch_rect(f, mk, x0, x1, y0, y1, z, h=1.0):
    """A painted line: a thin flat rectangle (no zero-size pieces)."""
    if x1 - x0 < 0.5 or y1 - y0 < 0.5:
        return
    f.box("pitch_line", mk, (x0 + x1) / 2.0, (y0 + y1) / 2.0, z, z + h, x1 - x0, y1 - y0)


def paint_outline(f, mk, xa, xb, ya, yb, z, lw=8.0):
    """A rectangle's outline in paint: four butted strips, never a filled block (a filled box reads as a
    white slab on the pitch, and the goal area over the penalty area flickered)."""
    x0, x1, y0, y1 = min(xa, xb), max(xa, xb), min(ya, yb), max(ya, yb)
    pitch_rect(f, mk, x0, x1, y0, y0 + lw, z)
    pitch_rect(f, mk, x0, x1, y1 - lw, y1, z)
    pitch_rect(f, mk, x0, x0 + lw, y0 + lw, y1 - lw, z)
    pitch_rect(f, mk, x1 - lw, x1, y0 + lw, y1 - lw, z)


def stadium_pitch(f, z):
    """The pitch: grass, perimeter and centre markings, penalty boxes, centre circle, two goals. Marks are
    layered in 0.5 cm steps so no two share a plane, and the boxes are outlines, not filled blocks."""
    f.box("pitch", "pitch", 0.0, 0.0, z, z + 2.0, 2600.0, 1300.0)
    zt = z + 2.0
    LW = 8.0
    hx, hy = 1300.0, 650.0
    pitch_rect(f, "line_white", -hx + LW, hx - LW, hy - LW, hy, zt)          # touchlines, between goal lines
    pitch_rect(f, "line_white", -hx + LW, hx - LW, -hy, -hy + LW, zt)
    pitch_rect(f, "line_white", -hx, -hx + LW, -hy + LW, hy - LW, zt)        # goal lines
    pitch_rect(f, "line_white", hx - LW, hx, -hy + LW, hy - LW, zt)
    pitch_rect(f, "line_white", -LW / 2.0, LW / 2.0, -hy + LW, hy - LW, zt)  # halfway line
    n = 24
    for i in range(n):                                            # centre circle, 0.5 above the halfway line
        a = 2.0 * math.pi * (i + 0.5) / n
        f.box("pitch_line", "line_white", 220.0 * math.cos(a), 220.0 * math.sin(a), zt + 0.5, zt + 1.5,
              2.0 * math.pi * 220.0 / n + 2.0, 6.0, 1.0, math.degrees(a) + 90.0)
    for s in (-1.0, 1.0):                                          # penalty and goal areas, outlined
        paint_outline(f, "line_white", s * (hx - 330.0), s * hx, -330.0, 330.0, zt + 0.5)
        paint_outline(f, "line_white", s * (hx - 130.0), s * hx, -150.0, 150.0, zt + 1.0)
        f.box("penalty_spot", "line_white", s * (hx - 220.0), 0.0, zt + 1.0, zt + 1.6, 12.0, 12.0)
        for g in (-1.0, 1.0):                                      # goals: posts and crossbar
            f.box("goal_post", "line_white", s * hx, g * 180.0, zt, zt + 200.0, 8.0, 8.0)
        f.box("goal_bar", "line_white", s * hx, 0.0, zt + 192.0, zt + 200.0, 8.0, 368.0)
        f.box("goal_net", "rail_glass", s * (hx + 60.0), 0.0, zt, zt + 190.0, 2.0, 350.0)
    for sx in (-1.0, 1.0):                                        # corner flags
        for sy in (-1.0, 1.0):
            f.cyl("corner_flag", "line_white", sx * hx, sy * hy, zt - 2.0, zt + 120.0, 2.0)
            f.box("corner_flag_cloth", "paint_orange", sx * hx, sy * (hy - 15.0), zt + 90.0, zt + 110.0, 1.5, 28.0)
    bump("stadium pitches")


def build_stadium(b, clear, rng, block, name):
    """An oval community stadium: lit concourse ring, four tiers of seated stands, a white facade and roof ring
    with floodlight masts, a marked pitch, and gates with canopies and the invented name."""
    cx, cy = block_inner(block)
    fy = front_yaw(block)
    W, D, H = 5300.0, 4100.0, ROOF_Z + 750.0
    s = find_lot(clear, [(cx, cy)], W, D, H, fy, f"stadium on {block}", slope=900.0)
    if s is None:
        SKIPPED.append(f"stadium {block}")
        return None
    f = site_frame(b, s)
    plinth(f, s)
    z = 0.5
    stadium_pitch(f, z)
    ring(f, "apron", "track", -60.0, z, z + 2.0, 120.0)               # running apron round the pitch
    # stands: four tiers of solid concrete, each row with a seat band and seat backs, eight aisles
    for k in range(TIERS):
        for j in range(ROWS):
            o = 60.0 + k * TIER_OUT + j * ROW_D
            zt = z + k * TIER_RISE + (j + 1) * ROW_RISE
            ring(f, "stand_riser", "concrete", o, z, zt, ROW_D)
            ring(f, "seat_band", "seat", o, zt, zt + 20.0, 34.0, skip=lambda i, t: i % 8 == 0)
            ring(f, "seat_band_white", "seat_white", o, zt + 20.0, zt + 28.0, 30.0,
                 skip=lambda i, t: i % 8 != 4)                          # a white tip mid-bay, not in an aisle
            for i in range(0, N, 2):                                    # a back every other segment
                if i % 8 == 0:
                    continue
                t = 2.0 * math.pi * (i + 0.5) / N
                x, y, yaw, _ = ell_at(o, t)
                f.box("seat_back", "seat", x, y, zt + 28.0, zt + 56.0, 52.0, 10.0, yaw)
                f.box("seat_arm", "seat_white", x, y, zt + 30.0, zt + 36.0, 10.0, 30.0, yaw)
    for i in range(0, N, 8):                                            # an aisle stair up each bay line
        t = 2.0 * math.pi * (i + 0.5) / N
        for k in range(TIERS):
            for j in range(ROWS):
                o = 60.0 + k * TIER_OUT + j * ROW_D
                zt = z + k * TIER_RISE + (j + 1) * ROW_RISE
                x, y, yaw, _ = ell_at(o, t)
                f.box("aisle_step", "stone_trim", x, y, zt, zt + 6.0, 120.0, ROW_D + 4.0, yaw)
    # ground-level concourse: floor, lit back wall, glass with mullions, soffit
    ring(f, "conc_floor", "pavers", 630.0, z, z + 3.0, 110.0)
    ring(f, "conc_wall", "int_bar", 590.0, z + 3.0, z + CONC_H, 30.0)
    ring(f, "conc_glass", "glass", CONC_O, z + 3.0, z + CONC_H, 4.0, skip=gate_skip, gap=2.0, jit=0.0)
    ring(f, "conc_glass_in", "glass", CONC_O - 8.0, z + 3.0, z + CONC_H, 2.0, skip=gate_skip, gap=2.0, jit=0.0)
    ring(f, "conc_sill", "stone_trim", CONC_O - 3.0, z, z + 8.0, 18.0, skip=gate_skip, jit=0.0)
    ring(f, "conc_head", "mullion", CONC_O - 3.0, z + CONC_H - 10.0, z + CONC_H, 18.0, skip=gate_skip, jit=0.0)
    for i in range(N):
        t = 2.0 * math.pi * i / N
        if gate_skip(i, t):
            continue
        x, y, nyaw, _ = ell_at(CONC_O + 4.0, t)
        f.box("conc_mullion", "mullion", x, y, z + 3.0, z + CONC_H, 14.0, 7.0, nyaw)
    ring(f, "conc_transom", "mullion", CONC_O + 3.0, z + 320.0, z + 328.0, 12.0, skip=gate_skip)
    ring(f, "conc_soffit", "stone_white", 650.0, z + CONC_H, z + CONC_H + 20.0, 120.0)
    ring(f, "conc_soffit_light", "glow_warm", CONC_O + 8.0, z + CONC_H - 4.0, z + CONC_H, 8.0)
    # the facade above the concourse: white panels, a proud glass ribbon, a band and fins
    ring(f, "facade_lower", "stone_white", FACADE_O, z + CONC_H + 20.0, z + 700.0, 40.0)
    ring(f, "facade_glass", "window_dark", FACADE_O + 30.0, z + 520.0, z + 660.0, 20.0)
    ring(f, "facade_band", "stone_trim", FACADE_O, z + 700.0, z + 720.0, 56.0)
    ring(f, "facade_upper", "stone_white", FACADE_O, z + 720.0, z + ROOF_Z, 36.0)
    ring(f, "facade_light", "glow_warm", FACADE_O + 32.0, z + 700.0, z + 704.0, 6.0)
    for i in range(0, N, 8):
        t = 2.0 * math.pi * (i + 0.5) / N
        x, y, nyaw, _ = ell_at(FACADE_O + 18.0, t)
        f.box("facade_fin", "stone_trim", x, y, z + 720.0, z + ROOF_Z, 12.0, 34.0, nyaw)
    for i in range(0, N, 4):                      # shadow joints between the white facade panels
        t = 2.0 * math.pi * (i + 0.5) / N
        x, y, nyaw, _ = ell_at(FACADE_O + 19.5, t)
        f.box("facade_joint", "black", x, y, z + 720.0, z + ROOF_Z, 2.0, 3.0, nyaw)
    # roof ring (three concentric bands, so each curved band stays true), its edge and light line
    for ro in (365.0, 495.0, 625.0):
        ring(f, "roof", "roof_metal", ro, z + ROOF_Z, z + ROOF_Z + 40.0, 130.0, gap=-5.0)
    ring(f, "roof_edge", "stone_trim", FACADE_O, z + ROOF_Z - 4.0, z + ROOF_Z + 58.0, 46.0)
    ring(f, "roof_light", "glow_warm", 300.0, z + ROOF_Z - 4.0, z + ROOF_Z, 10.0)
    # floodlight masts on the roof, heads tilted in
    for k in range(4):
        a = math.radians(45.0 + 90.0 * k)
        x, y, yaw, _ = ell_at(560.0, a)
        mf = f.sub(x, y, yaw)
        mf.cyl("mast_base", "dark_metal", 0.0, 0.0, ROOF_Z + 40.0, ROOF_Z + 70.0, 26.0)
        mf.cyl("mast", "steel", 0.0, 0.0, ROOF_Z + 40.0, ROOF_Z + 720.0, 12.0)
        for dy in (-60.0, 0.0, 60.0):
            mf.box("mast_head", "dark_metal", -18.0, dy, ROOF_Z + 640.0, ROOF_Z + 720.0, 40.0, 46.0)
            mf.box("mast_lens", "screen_white", -40.0, dy, ROOF_Z + 648.0, ROOF_Z + 712.0, 4.0, 38.0)
            mf.box("mast_hood", "dark_metal", -34.0, dy, ROOF_Z + 716.0, ROOF_Z + 730.0, 38.0, 50.0)
        for dy in (-8.0, 8.0):                    # the service ladder up the mast
            mf.box("mast_ladder", "steel", 14.0, dy, ROOF_Z + 70.0, ROOF_Z + 700.0, 2.0, 2.0)
        zz = ROOF_Z + 90.0
        while zz < ROOF_Z + 690.0:
            mf.box("mast_ladder_rung", "steel", 14.0, 0.0, zz, zz + 2.0, 2.0, 16.0)
            zz += 40.0
        mf.cyl("mast_aviation", "aviation", 0.0, 0.0, ROOF_Z + 720.0, ROOF_Z + 736.0, 5.0)
        f.light(f"flood_{k}", x, y, ROOF_Z + 700.0, 2600.0, 6000.0, (235, 242, 255))
    # gates: a portal and lit canopy at the front and back, with the name over the front one
    for k, deg in enumerate(GATE_ANGLES):
        t = math.radians(deg)
        x, y, tyaw, _ = ell_at(CONC_O, t)
        g = f.sub(x, y, tyaw - 90.0)
        for sgn in (-1.0, 1.0):
            g.box("gate_jamb", "dark_metal", 4.0, sgn * 330.0, z, z + 340.0, 20.0, 16.0)
        g.box("gate_head", "dark_metal", 4.0, 0.0, z + 330.0, z + 346.0, 20.0, 676.0)
        g.box("gate_canopy", "stone_white", 20.0, 0.0, z + 360.0, z + 392.0, 540.0, 620.0)
        g.box("gate_canopy_glow", "soffit_glow", 60.0, 0.0, z + 356.0, z + 360.0, 460.0, 560.0)
        g.box("gate_thresh", "granite", 0.0, 0.0, z - 2.0, z + 2.0, 700.0, 660.0)
        for u in (-150.0, 0.0, 150.0):
            g.box("gate_stile", "steel", 6.0, u, z + 14.0, z + 330.0, 6.0, 5.0)
            g.box("gate_turnstile", "steel", 6.0, u, z + 2.0, z + 110.0, 26.0, 26.0)
            g.box("gate_turnstile_arm", "steel", 22.0, u, z + 90.0, z + 96.0, 40.0, 4.0)
        g.box("gate_sign_back", "black", 292.0, 0.0, z + 356.0, z + 396.0, 4.0, 560.0)
        title = name.upper() if k == 0 else "SOUTH STAND"
        g.text(f"gate_title_{k}", title, 297.0, 0.0, z + 376.0, 52.0 if k == 0 else 34.0, (255, 248, 232))
        g.light(f"gate_light_{k}", 120.0, 0.0, z + 330.0, 700.0, 1400.0)
    log(f"stadium '{name}' on {block}: bowl {2 * (BA + FACADE_O) / 100:.0f} m x "
        f"{2 * (BB + FACADE_O) / 100:.0f} m, roof {ROOF_Z + 40:.0f} cm over the deck, ground "
        f"{s['mn']:.0f}..{s['mx']:.0f}")
    for k, face in ((90.0, "front"), (-90.0, "back")):     # steps before the claim: they sit outside the rim
        steps_down(Frame(b, s["cx"], s["cy"], s["base"], fy + k), clear,
                   dict(s, w=s["d"], d=s["w"]), -1.0, 800.0, what=f"stadium steps {face} {block}")
    claim_site(clear, s, 20.0)
    bump("stadiums")
    return s


# ================================================================== sports bar row
def sports_bar(b, clear, rng, spot, yaw, W, D, name):
    """A two or three storey sports bar: lit bar room behind glass, big facade screen, name band, awning, upper
    windows, parapet, roof plant or terrace, and a patio out front with tables, umbrellas and string lights."""
    floors = rng.randint(2, 3)
    FG = 460.0
    H = FG + (floors - 1) * 380.0
    top = H + 160.0
    s = find_lot(clear, [spot], W, D, top, yaw, f"bar {name}")
    if s is None:
        return None
    f = site_frame(b, s)
    plinth(f, s)
    stone = "stone_white" if rng.random() < 0.55 else "stone_cream"
    ff = f.sub(D / 2.0, 0.0, 0.0)
    ins = 280.0
    f.box("bar_core", stone, -ins / 2.0, 0.0, 0.0, FG, D - ins, W)
    shopfront(ff, rng, -W / 2.0 + 70.0, W / 2.0 - 70.0, 0.0, FG - 40.0, interior="int_bar", frame="black",
              recess=25.0, room=240.0, door_at=0.0)
    f.box("bar_body", stone, 0.0, 0.0, FG, H, D, W)
    for fl in range(1, floors):                  # a stone cornice at every floor line
        zz = FG + (fl - 1) * 380.0
        f.box("bar_cornice", "stone_trim", 0.0, 0.0, zz - 8.0, zz, D + 8.0, W + 8.0)
    scr_w, scr_h = min(380.0, W * 0.42), 190.0
    big_screen(ff, 0.0, 0.0, FG + 140.0, scr_w, scr_h)
    nb = max(2, int(W / 300.0))
    for i in range(nb):
        u = -W / 2.0 + 150.0 + (W - 300.0) * i / max(1, nb - 1)
        if abs(u) < scr_w / 2.0 + 90.0:
            continue
        for fl in range(1, floors):
            zz = FG + (fl - 1) * 380.0 + 100.0
            ff.box("bar_win", "window_lit" if rng.random() < 0.4 else "window_dark", 1.5, u, zz, zz + 200.0, 2.0, 150.0)
            ff.box("bar_win_sill", "stone_trim", 6.0, u, zz - 10.0, zz, 12.0, 170.0)
            for s in (-1.0, 1.0):
                ff.box("bar_win_jamb", "black", 3.0, u + s * 78.0, zz, zz + 200.0, 6.0, 8.0)
            ff.box("bar_win_head", "black", 3.0, u, zz + 196.0, zz + 204.0, 6.0, 164.0)
    awning(ff, 0.0, min(500.0, W * 0.5), FG - 80.0, "awning" if rng.random() < 0.5 else "awning2")
    ff.box("bar_sign_band", "black", 10.0, 0.0, FG - 30.0, FG + 30.0, 8.0, W - 40.0)
    ff.box("bar_sign_back", "black", 18.0, 0.0, FG - 26.0, FG + 26.0, 4.0, W - 60.0)
    ff.text("bar_sign", name.upper(), 22.0, 0.0, FG, 30.0, (255, 214, 160))
    f.box("bar_parapet", "stone_trim", 0.0, 0.0, H, H + 40.0, D + 16.0, W + 16.0)
    for sx in (-1.0, 1.0):                       # coping round the parapet, not a slab over the roof
        f.box("bar_parapet_cap", "steel", sx * (D / 2.0 + 2.0), 0.0, H + 40.0, H + 44.0, 20.0, W + 20.0)
    for sy in (-1.0, 1.0):
        f.box("bar_parapet_cap", "steel", 0.0, sy * (W / 2.0 + 2.0), H + 40.0, H + 44.0, D - 16.0, 20.0)
    f.box("bar_roof", "roof", 0.0, 0.0, H + 40.0, H + 58.0, D - 30.0, W - 30.0)
    if floors >= 3 and rng.random() < 0.55:      # a roof terrace
        f.box("terrace_deck", "pavers", 0.0, 0.0, H + 58.0, H + 62.0, D - 120.0, W - 120.0)
        for sy in (-1.0, 1.0):
            f.box("terrace_rail", "rail_glass", 0.0, sy * (W / 2.0 - 60.0), H + 62.0, H + 172.0, D - 120.0, 3.0)
            f.box("terrace_cap", "steel", 0.0, sy * (W / 2.0 - 60.0), H + 172.0, H + 178.0, D - 120.0, 8.0)
        for sx in (-1.0, 1.0):
            f.box("terrace_rail", "rail_glass", sx * (D / 2.0 - 60.0), 0.0, H + 62.0, H + 172.0, 3.0, W - 120.0)
            f.box("terrace_cap", "steel", sx * (D / 2.0 - 60.0), 0.0, H + 172.0, H + 178.0, 8.0, W - 120.0)
        for u in (-W / 4.0, W / 4.0):
            bistro_set(f, rng, 0.0, u, H + 62.0, umbrella="umbrella", chairs=2)
    else:
        f.box("bar_plant", "roof_metal", -D * 0.18, W * 0.15, H + 58.0, H + 190.0, 260.0, 220.0)
        f.box("bar_plant_grille", "grille", -D * 0.18 + 131.0, W * 0.15, H + 66.0, H + 182.0, 2.0, 200.0)
    # patio: paving, then its furniture on the measured ground, string lights between two posts
    px0 = D / 2.0 + RIM
    pave_strip(b, clear, f, px0, px0 + 560.0, -W / 2.0 + 40.0, W / 2.0 - 40.0, mk="pavers_light", tile=280.0)
    pz = spot_ok(clear, f, px0 + 280.0, 0.0, 300.0, W / 2.0 - 40.0, 320.0, f"patio {name}")
    if pz is not None:
        n_t = max(2, int(W / 420.0))
        for i in range(n_t):
            u = -W / 2.0 + 240.0 + (W - 480.0) * i / max(1, n_t - 1)
            bistro_set(Frame(b, *f.world(px0 + 280.0, u), pz, yaw), rng, 0.0, 0.0, 0.0,
                       umbrella="umbrella" if rng.random() < 0.7 else None, chairs=rng.choice((2, 3)))
            if i % 2 == 0:
                heater(Frame(b, *f.world(px0 + 80.0, u + 200.0), pz, yaw), 0.0, 0.0, 0.0)
        for sgn in (-1.0, 1.0):
            Frame(b, *f.world(px0 + 520.0, sgn * (W / 2.0 - 80.0)), pz, yaw).cyl(
                "post", "black", 0.0, 0.0, 0.0, 300.0, 4.0)
        string_lights(Frame(b, *f.world(px0 + 520.0, 0.0), pz, yaw), (0.0, -W / 2.0 + 80.0),
                      (0.0, W / 2.0 - 80.0), 300.0)
        f.light("bar_light", D / 2.0 + 100.0, 0.0, 330.0, 600.0, 1200.0)
    log(f"  sports bar '{name}' on this block: {floors} storeys, screen {scr_w:.0f} x {scr_h:.0f}, patio "
        f"{'built' if pz is not None else 'skipped'}")
    gs = sample_ground(clear, *f.world(px0 + 280.0, 0.0), 640.0, W, yaw)   # claim the patio paving too
    if gs is not None:                           # so the block's forecourt never doubles it at the same height
        bx0, bx1, by0, by1 = rect_bounds(*f.world(px0 + 280.0, 0.0), 640.0, W, yaw)
        clear.claim(bx0, bx1, by0, by1, gs[0] - 40.0, gs[1] + 40.0)
    claim_site(clear, s, 40.0)
    bump("sports bars")
    return s


def build_fan_zone(b, clear, rng, block):
    """The middle of a bar block: a paved fan square with a big outdoor screen, tables, string lights and trees."""
    cx, cy = block_inner(block)
    fy = front_yaw(block)
    W, D, H = 2400.0, 2000.0, 900.0
    s = find_lot(clear, [(cx, cy)], W, D, H, fy, f"fan zone on {block}", slope=300.0)
    if s is None:
        return None
    f = site_frame(b, s)
    plinth(f, s)
    f.box("fan_pave", "pavers", 0.0, 0.0, 0.0, 2.0, W - 120.0, D - 120.0)
    f.box("fan_band", "plinth_cap", -W / 2.0 + 60.0, 0.0, 2.0, 3.0, 40.0, D - 160.0)
    for i in range(1, 5):                          # paving joints, each axis on its own plane
        f.box("fan_joint", "plinth_cap", -W / 2.0 + 120.0 + i * (W - 240.0) / 5.0, 0.0, 2.0, 2.3, 3.0, D - 160.0)
        f.box("fan_joint", "plinth_cap", 0.0, -D / 2.0 + 120.0 + i * (D - 240.0) / 5.0, 2.3, 2.6, W - 160.0, 3.0)
    sf = f.sub(-D / 2.0 + 260.0, 0.0, 0.0)
    big_screen(sf, 0.0, 0.0, 120.0, 660.0, 440.0)
    for u in (-260.0, 260.0):
        sf.box("fan_leg", "dark_metal", -6.0, u, 0.0, 150.0, 8.0, 8.0)
    for i in range(3):
        for j in range(2):
            lx = -120.0 + i * 260.0
            ly = -D / 2.0 + 700.0 + j * 480.0
            zt = spot_ok(clear, f, lx + 120.0, ly, 110.0, 110.0, 280.0, f"fan table {block}")
            if zt is not None:
                bistro_set(Frame(b, *f.world(lx + 120.0, ly), zt, fy), rng, 0.0, 0.0, 0.0,
                           umbrella="umbrella" if (i + j) % 2 == 0 else None, chairs=3)
    zp = spot_ok(clear, f, W / 2.0 - 200.0, 0.0, 30.0, D / 2.0 - 200.0, 340.0, f"fan posts {block}")
    if zp is not None:
        for sgn in (-1.0, 1.0):
            Frame(b, *f.world(W / 2.0 - 200.0, sgn * (D / 2.0 - 200.0)), zp, fy).cyl(
                "post", "black", 0.0, 0.0, 0.0, 340.0, 4.0)
        string_lights(Frame(b, *f.world(W / 2.0 - 200.0, 0.0), zp, fy), (0.0, -D / 2.0 + 200.0),
                      (0.0, D / 2.0 - 200.0), 340.0)
    for sgn in (-1.0, 1.0):
        zt = spot_ok(clear, f, W / 2.0 - 420.0, sgn * (D / 2.0 - 420.0), 90.0, 90.0, 800.0, f"fan tree {block}")
        if zt is not None:
            tf = Frame(b, *f.world(W / 2.0 - 420.0, sgn * (D / 2.0 - 420.0)), zt, fy)
            if sgn > 0:
                tree(tf, rng, 0.0, 0.0, 0.0, 800.0)
            else:
                palm(tf, rng, 0.0, 0.0, 0.0, 700.0)
    f.light("fan_light", D / 4.0, 0.0, 400.0, 800.0, 1800.0)
    claim_site(clear, s)
    bump("fan zones")
    return s


def build_bar_row(b, clear, rng, block, names):
    """A street wall of sports bars round the block, patios facing the streets, a fan zone in the middle."""
    cx, cy = block_inner(block)
    fy = front_yaw(block)
    built = 0
    for side, yaw in side_yaws(fy).items():
        for u in (-1500.0, 1500.0):
            spot = rel(cx, cy, yaw, HALF - SW_D / 2.0, u)
            if sports_bar(b, clear, rng, spot, yaw, 1700.0, SW_D, names.pop()) is not None:
                built += 1
    core = build_fan_zone(b, clear, rng, block)
    return built + (1 if core else 0)


# ================================================================== rec centre
def build_rec_centre(b, clear, rng, block, name):
    """A glass-fronted recreation hall with white stone piers, a lit two-storey gym behind the glass, an entrance
    canopy, its name on the stone band, rooftop plant, and an outdoor court with painted lines and two hoops."""
    cx, cy = block_inner(block)
    fy = front_yaw(block)
    W, D, H = 3800.0, 2800.0, 1000.0     # W across the glass front, D the hall's depth
    # The hall is built D deep x W wide, so the lot is checked with those built dimensions (W x D would overhang
    # the plinth by 380 cm on both long sides).
    s = find_lot(clear, [(cx, cy)], D, W, H, fy, f"rec centre on {block}", slope=400.0)
    if s is None:
        SKIPPED.append(f"rec centre {block}")
        return None
    f = site_frame(b, s)
    plinth(f, s)
    f.box("rec_core", "stone_white", -180.0, 0.0, 0.0, H - 60.0, D - 360.0, W - 260.0)
    ff = f.sub(D / 2.0, 0.0, 0.0)
    curtain_wall(ff, rng, -W / 2.0 + 130.0, W / 2.0 - 130.0, 30.0, 760.0, 365.0, 265.0, glass="window_dark",
                 lit="int_gym", lit_share=0.82, mull="mullion_light", spandrel="stone_white", depth=0.0)
    for sx in (-1.0, 1.0):                       # white stone piers at the corners
        f.box("rec_pier", "stone_white", D / 2.0 - 40.0, sx * (W / 2.0 - 40.0), 0.0, H, 90.0, 90.0)
    f.box("rec_band", "stone_trim", 0.0, 0.0, 760.0, 800.0, D + 30.0, W + 30.0)
    f.box("rec_parapet", "stone_trim", 0.0, 0.0, H - 60.0, H, D + 60.0, W + 60.0)
    f.box("rec_roof", "roof", 0.0, 0.0, H, H + 20.0, D - 100.0, W - 100.0)
    f.box("rec_plant", "roof_metal", -D * 0.2, W * 0.18, H + 20.0, H + 190.0, 360.0, 300.0)
    f.box("rec_plant_grille", "grille", -D * 0.2 + 181.0, W * 0.18, H + 30.0, H + 180.0, 2.0, 280.0)
    # entrance: door leaves on the glass, a cantilevered canopy and the name on the stone band
    for u in (-240.0, 0.0, 240.0):
        f.box("rec_door_stile", "steel", D / 2.0 + 12.0, u, 0.0, 300.0, 6.0, 6.0)
    f.box("rec_door_head", "steel", D / 2.0 + 12.0, 0.0, 294.0, 300.0, 6.0, 474.0)
    f.box("rec_door_thresh", "steel", D / 2.0 + 7.0, 0.0, 0.0, 2.0, 12.0, 474.0)
    for u in (-120.0, 120.0):
        f.box("rec_door_leaf", "glass", D / 2.0 + 8.0, u, 2.0, 294.0, 2.0, 228.0)
        f.box("rec_door_bar", "steel", D / 2.0 + 15.0, u, 100.0, 104.0, 3.0, 60.0)
    ef = f.sub(D / 2.0 + 2.0, 0.0, 0.0)
    canopy(ef, 0.0, 0.0, 320.0, 280.0, 900.0, posts=False, edge="steel", yaw=90.0)
    ef.text("rec_name", name.upper(), 22.0, 0.0, 780.0, 34.0, (40, 36, 30))
    ef.light("rec_light", 150.0, 0.0, 300.0, 800.0, 1500.0, (255, 236, 205))
    # the outdoor court beside the hall: a pad, painted lines and two hoops
    cw, cd = 900.0, 650.0
    ccx, ccy = -(D / 2.0 + RIM + 150.0 + cw / 2.0), 0.0   # beside the hall's D-deep plinth
    zc = sample_ground(clear, *f.world(ccx, ccy), cw, cd, fy)
    if zc is not None and zc[1] - zc[0] <= 200.0:
        base = zc[1] + 5.0
        x0, x1, y0, y1 = rect_bounds(*f.world(ccx, ccy), cw, cd, fy)
        if clear.is_clear(x0, x1, y0, y1, zc[0] - 60.0, base + 400.0, what=f"court {block}"):
            cf = Frame(b, *f.world(ccx, ccy), base, fy)
            cf.box("court_pad", "play_pad", 0.0, 0.0, -60.0, 0.0, cw, cd)
            for sx in (-1.0, 1.0):                        # perimeter: side lines own the corners
                cf.box("court_line", "line_white", sx * (cw / 2.0 - 50.0), 0.0, 0.0, 0.6, 8.0, cd - 100.0)
                cf.box("court_line", "line_white", 0.0, sx * (cd / 2.0 - 50.0), 0.0, 0.6, cw - 116.0, 8.0)
            for sx in (-1.0, 1.0):                        # the key, its free-throw circle and the three-point arc
                for s in (-1.0, 1.0):
                    cf.box("court_line", "line_white", sx * 275.0, s * 75.0, 0.6, 1.2, 250.0, 8.0)
                cf.box("court_line", "line_white", sx * 150.0, 0.0, 0.6, 1.2, 8.0, 150.0)
                for i in range(10):
                    a = 2.0 * math.pi * (i + 0.5) / 10
                    cf.box("court_line", "line_white", sx * 150.0 + 60.0 * math.cos(a), 60.0 * math.sin(a),
                           1.2, 1.8, 2.0 * math.pi * 60.0 / 10 + 1.5, 6.0, math.degrees(a) + 90.0)
                for i in range(16):
                    a = math.pi * (i + 0.5) / 16
                    cf.box("court_line", "line_white", sx * (270.0 - 130.0 * math.cos(a)),
                           130.0 * math.sin(a), 1.2, 1.8, 2.0 * math.pi * 130.0 / 32 + 1.5, 6.0,
                           math.degrees(a) + 90.0)
            for i in range(16):                          # centre circle
                a = 2.0 * math.pi * (i + 0.5) / 16
                cf.box("court_line", "line_white", 90.0 * math.cos(a), 90.0 * math.sin(a), 0.6, 1.2,
                       2.0 * math.pi * 90.0 / 16 + 1.5, 6.0, math.degrees(a) + 90.0)
            for sx in (-1.0, 1.0):
                cf.cyl("court_hoop_post", "dark_metal", sx * (cw / 2.0 - 70.0), 0.0, 0.0, 330.0, 8.0)
                cf.box("court_hoop_arm", "dark_metal", sx * (cw / 2.0 - 115.0), 0.0, 320.0, 326.0, 90.0, 6.0)
                cf.box("court_backboard", "white_trim", sx * (cw / 2.0 - 160.0), 0.0, 255.0, 330.0, 4.0, 130.0)
                for sy in (-1.0, 1.0):                    # the target square above the rim
                    cf.box("court_target", "paint_orange", sx * (cw / 2.0 - 162.5), sy * 30.0, 290.0, 325.0, 1.0, 3.0)
                cf.box("court_target", "paint_orange", sx * (cw / 2.0 - 162.5), 0.0, 290.0, 293.0, 1.0, 60.0)
                for i in range(12):                      # the rim, a real ring at 305
                    a = 2.0 * math.pi * (i + 0.5) / 12
                    cf.box("court_rim", "paint_orange", sx * (cw / 2.0 - 180.0) + 23.0 * math.cos(a),
                           23.0 * math.sin(a), 305.0, 307.0, 2.0 * math.pi * 23.0 / 12 + 1.5, 3.0,
                           math.degrees(a) + 90.0)
                for i in range(8):                       # the net
                    a = 2.0 * math.pi * (i + 0.5) / 8
                    cf.box("court_net", "line_white", sx * (cw / 2.0 - 180.0) + 17.0 * math.cos(a),
                           17.0 * math.sin(a), 245.0, 305.0, 1.2, 1.2)
            clear.claim(x0, x1, y0, y1, zc[0] - 60.0, base + 400.0)
            bump("courts")
    log(f"rec centre '{name}' on {block}: {D / 100:.0f} m x {W / 100:.0f} m hall, glass front, court beside")
    claim_site(clear, s, 20.0)
    bump("rec centres")
    return s


# ================================================================== practice fields
def pitch_markings(f, hx, hy, zt):
    """Football-style markings on a rectangle: perimeter, yard lines every 5 m, hashes, centre circle."""
    LW = 8.0
    pitch_rect(f, "line_white", -hx, hx, hy - LW, hy, zt)
    pitch_rect(f, "line_white", -hx, hx, -hy, -hy + LW, zt)
    pitch_rect(f, "line_white", -hx, -hx + LW, -hy, hy, zt)
    pitch_rect(f, "line_white", hx - LW, hx, -hy, hy, zt)
    y = -hy + 500.0
    while y < hy - 400.0:
        pitch_rect(f, "line_white", -hx, hx, y, y + 3.0, zt)
        y += 500.0
    for sx in (-1.0, 1.0):
        for hy2 in (-hy + 300.0, hy - 300.0):
            f.box("pitch_hash", "line_white", sx * (hx - 90.0), hy2, zt, zt + 1.0, 160.0, 5.0)
    n = 20
    for i in range(n):
        a = 2.0 * math.pi * (i + 0.5) / n
        f.box("pitch_line", "line_white", 240.0 * math.cos(a), 240.0 * math.sin(a), zt, zt + 1.0,
              2.0 * math.pi * 240.0 / n + 2.0, 6.0, math.degrees(a) + 90.0)


def build_practice_fields(b, clear, rng, block, name):
    """A fenced training pitch on a flat pad: real line markings, two goals with nets, corner floodlight
    poles, a five-row bleacher stand, benches and an equipment shed."""
    cx, cy = block_inner(block)
    fy = front_yaw(block)
    W, D, H = 5600.0, 4000.0, 900.0
    s = find_lot(clear, [(cx, cy)], W, D, H, fy, f"practice fields on {block}", slope=350.0)
    if s is None:
        SKIPPED.append(f"practice fields {block}")
        return None
    f = site_frame(b, s)
    plinth(f, s)
    hx, hy = 2100.0, 1200.0
    f.box("field", "pitch", 0.0, 0.0, 0.0, 2.0, 2 * hx + 100.0, 2 * hy + 100.0)
    pitch_markings(f, hx, hy, 2.0)
    for sgn in (-1.0, 1.0):                        # goals with nets at both ends
        for g in (-1.0, 1.0):
            f.box("goal_post", "line_white", sgn * hx, g * 210.0, 2.0, 220.0, 9.0, 9.0)
        f.box("goal_bar", "line_white", sgn * hx, 0.0, 212.0, 220.0, 9.0, 428.0)
        f.box("goal_net", "rail_glass", sgn * (hx + 70.0), 0.0, 2.0, 210.0, 2.0, 410.0)
        for g in (-1.0, 1.0):
            f.box("goal_net_side", "rail_glass", sgn * (hx + 35.0), g * 205.0, 2.0, 210.0, 70.0, 2.0)
        f.box("goal_net_top", "rail_glass", sgn * (hx + 35.0), 0.0, 210.0, 212.0, 70.0, 410.0)
    # fence round the pitch
    fx, fy2 = hx + 260.0, hy + 260.0
    for sgn in (-1.0, 1.0):
        u = -fx
        while u < fx - 20.0:
            f.box("fence_post", "dark_metal", u, sgn * fy2, 0.0, 170.0, 6.0, 6.0)
            u += 300.0
        u = -fy2
        while u < fy2 - 20.0:
            f.box("fence_post", "dark_metal", sgn * fx, u, 0.0, 170.0, 6.0, 6.0)
            u += 300.0
    for zz in (30.0, 90.0, 150.0):
        for sgn in (-1.0, 1.0):
            f.box("fence_rail", "dark_metal", 0.0, sgn * fy2, zz, zz + 4.0, 2 * fx, 3.0)
            f.box("fence_rail", "dark_metal", sgn * fx, 0.0, zz, zz + 4.0, 3.0, 2 * fy2)
    # floodlight poles at the corners
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.cyl("pole", "steel", sx * (fx - 120.0), sy * (fy2 - 120.0), 0.0, 800.0, 8.0)
            f.box("pole_head", "dark_metal", sx * (fx - 120.0), sy * (fy2 - 120.0), 800.0, 840.0, 80.0, 26.0)
            f.box("pole_lens", "screen_white", sx * (fx - 120.0) - sx * 42.0, sy * (fy2 - 120.0), 804.0, 836.0, 4.0, 20.0)
    # bleachers along the +y side, outside the fence
    bx = 1400.0
    for k in range(5):
        f.box("bleacher_step", "concrete", -700.0, fy2 + 280.0 + k * 42.0, 0.0, 40.0 + k * 42.0, 2 * bx, 42.0)
        f.box("bleacher_seat", "seat", -700.0, fy2 + 280.0 + k * 42.0, 40.0 + k * 42.0, 52.0 + k * 42.0,
              2 * bx - 60.0, 30.0)
    for sx in (-1.0, 1.0):
        f.box("bleacher_rail", "steel", -700.0 + sx * (bx - 10.0), fy2 + 380.0, 52.0, 270.0, 6.0, 6.0)
        f.box("bleacher_cheek", "concrete", -700.0 + sx * (bx + 8.0), fy2 + 385.0, 0.0, 220.0, 16.0, 210.0)
    # shed and benches on the other side
    f.box("shed", "stone_white", fx - 300.0, -fy2 - 300.0, 0.0, 260.0, 240.0, 240.0)
    f.box("shed_door", "dark_metal", fx - 300.0, -fy2 - 422.0, 0.0, 200.0, 120.0, 4.0)
    f.box("shed_door_frame", "steel", fx - 300.0, -fy2 - 424.0, 0.0, 206.0, 132.0, 2.0)
    f.box("shed_window", "window_lit", fx - 210.0, -fy2 - 421.0, 120.0, 180.0, 60.0, 4.0)
    f.box("shed_lamp", "glow_warm", fx - 300.0, -fy2 - 425.0, 210.0, 218.0, 20.0, 4.0)
    f.box("shed_roof", "roof_metal", fx - 300.0, -fy2 - 300.0, 260.0, 274.0, 270.0, 270.0)
    for u in (-900.0, 900.0):
        bench(f, u, -fy2 - 80.0, 0.0, -90.0)
    f.light("field_light", 0.0, 0.0, 500.0, 900.0, 3000.0, (240, 246, 255))
    log(f"practice fields '{name}' on {block}: pitch {2 * hx / 100:.0f} m x {2 * hy / 100:.0f} m, fence, "
        f"bleachers, four floodlights")
    claim_site(clear, s, 20.0)
    bump("practice field blocks")
    return s


# ================================================================== aquatic centre
def build_aquatic(b, clear, rng, block, name):
    """A glass hall over the pools: glass walls, a barrel-vaulted glass roof with ribs and purlins, a tiled deck,
    a ten-lane pool with lane ropes, starting blocks and a diving board, a warm plunge pool and an entrance porch."""
    cx, cy = block_inner(block)
    fy = front_yaw(block)
    yaw = fy + 90.0                 # the hall's long axis across the front, so the porch faces the district centre
    L, HW = 4400.0, 1400.0
    wall_h, rise = 430.0, 480.0
    W, D, H = L + 400.0, 2 * HW + 400.0, wall_h + rise + 250.0
    s = find_lot(clear, [(cx, cy)], W, D, H, yaw, f"aquatic centre on {block}", slope=400.0)
    if s is None:
        SKIPPED.append(f"aquatic centre {block}")
        return None
    f = site_frame(b, s)
    plinth(f, s)
    f.box("aq_deck", "pavers_light", 0.0, 0.0, 0.0, 8.0, L - 100.0, 2 * HW - 100.0)
    # the pool: a dark basin with water, coping, lane ropes, starting blocks, a diving stand and board
    pw, ph = 3000.0, 900.0
    lane = (ph - 200.0) / 10.0                     # ten lanes
    f.box("pool_basin", "black_marble", 0.0, 0.0, 8.0, 20.0, pw, ph)
    f.box("pool_tile", "paint_blue", 0.0, 0.0, 20.0, 22.0, pw - 20.0, ph - 20.0)   # tiled lip under the water
    f.box("pool_water", "water", 0.0, 0.0, 22.0, 54.0, pw - 40.0, ph - 40.0)
    for sy in (-1.0, 1.0):                         # coping: the short sides own the corners (no overlap)
        f.box("pool_coping", "stone_trim", 0.0, sy * (ph / 2.0 - 10.0), 8.0, 60.0, pw - 60.0, 40.0)
        f.box("pool_coping", "stone_trim", sy * (pw / 2.0 - 10.0), 0.0, 8.0, 60.0, 40.0, ph + 30.0)
        f.box("pool_coping_edge", "plinth_cap", 0.0, sy * (ph / 2.0 - 31.0), 60.0, 61.0, pw - 44.0, 4.0)
        for xx in (-pw * 0.3, pw * 0.3):           # pool ladders, rungs down into the water
            yy = sy * (ph / 2.0 + 12.0)
            for s2 in (-1.0, 1.0):
                f.cyl("ladder_post", "steel", xx + s2 * 24.0, yy, 0.0, 130.0, 3.5)
            f.box("ladder_rail", "steel", xx, yy, 124.0, 130.0, 60.0, 6.0)
            for zz in (18.0, 48.0, 78.0):
                f.box("ladder_rung", "steel", xx, yy, zz, zz + 3.0, 48.0, 3.0)
    for k in range(1, 10):                         # nine lane ropes between ten lanes
        yy = -ph / 2.0 + 100.0 + k * lane
        f.box("lane_rope", "line_white", 0.0, yy, 54.0, 58.0, pw - 100.0, 6.0)
        f.box("lane_rope_mark", "paint_orange", 0.0, yy, 58.0, 60.0, 70.0, 8.0)
    for k in range(10):                           # a starting block in each lane, at the deep end
        yy = -ph / 2.0 + 100.0 + (k + 0.5) * lane
        f.box("start_block", "white_trim", pw / 2.0 + 80.0, yy, 8.0, 110.0, 90.0, 60.0)
        f.box("start_block_top", "paint_blue", pw / 2.0 + 80.0, yy, 110.0, 114.0, 96.0, 66.0)
        f.box("start_block_grip", "paint_nero", pw / 2.0 + 80.0, yy, 114.0, 115.0, 60.0, 8.0)
    f.box("dive_stand", "concrete", pw / 2.0 + 220.0, 0.0, 8.0, 300.0, 160.0, 200.0)
    for k in range(4):                            # steps up the back of the stand, tallest nearest it
        f.box("dive_step", "concrete", pw / 2.0 + 312.0 + k * 25.0, 0.0, 8.0, 240.0 - k * 60.0, 25.0, 120.0)
    f.boxc("dive_board", "pavers_light", pw / 2.0 - 60.0, 0.0, 304.0, 420.0, 70.0, 8.0)   # out over the water
    f.box("dive_fulcrum", "steel", pw / 2.0 + 120.0, 0.0, 300.0, 304.0, 40.0, 60.0)
    f.box("dive_tip", "paint_nero", pw / 2.0 - 200.0, 0.0, 312.0, 314.0, 18.0, 70.0)
    f.box("dive_rail", "steel", pw / 2.0 + 330.0, 0.0, 300.0, 320.0, 4.0, 200.0)
    # warm plunge pool
    f.cyl("plunge_basin", "stone_trim", -L / 2.0 + 380.0, -HW + 420.0, 8.0, 50.0, 190.0)
    f.cyl("plunge_water", "water", -L / 2.0 + 380.0, -HW + 420.0, 50.0, 58.0, 176.0)
    f.box("plunge_step", "stone_trim", -L / 2.0 + 380.0, -HW + 195.0, 8.0, 34.0, 140.0, 70.0)
    for s2 in (-1.0, 1.0):
        f.cyl("plunge_rail", "steel", -L / 2.0 + 380.0 + s2 * 60.0, -HW + 170.0, 8.0, 110.0, 3.0)
    # glass walls with mullions
    for sy in (-1.0, 1.0):
        wf = f.sub(0.0, sy * HW, 90.0 if sy > 0 else -90.0)   # face +-y: the long wall closes the side, along the hall
        wf.box("aq_glass", "glass", 0.0, 0.0, 12.0, wall_h - 6.0, 4.0, L - 80.0)
        # wf local y runs along the hall, so the inner pane offsets along wf local x, toward the hall: inward is
        # -x on both walls (wf is turned +-90 from the hall, so wf x is the hall's y), leaving a real air gap
        wf.box("aq_glass_in", "glass", -7.0, 0.0, 12.0, wall_h - 6.0, 2.0, L - 80.0)
        x = -L / 2.0 + 40.0
        while x < L / 2.0 - 30.0:
            wf.box("aq_mullion", "mullion", 5.0, x, 8.0, wall_h, 8.0, 8.0)
            x += 250.0
        wf.box("aq_transom", "mullion", 6.0, 0.0, 320.0, 328.0, 8.0, L - 80.0)
        wf.box("aq_base", "stone_trim", 2.0, 0.0, 0.0, 12.0, 12.0, L - 80.0)
        wf.box("aq_head", "mullion", 4.0, 0.0, wall_h - 6.0, wall_h, 10.0, L - 80.0)
    for sx in (-1.0, 1.0):
        ef = f.sub(sx * L / 2.0, 0.0, 90.0 if sx > 0 else -90.0)
        ef.box("aq_end_glass", "glass", 0.0, 0.0, 12.0, wall_h - 6.0, 2 * HW - 80.0, 4.0)
        # ef local y runs along f x, so the inner pane offsets in ly, toward the hall
        ef.box("aq_end_glass_in", "glass", 0.0, 7.0 if sx > 0 else -7.0, 12.0, wall_h - 6.0, 2 * HW - 80.0, 2.0)
        y = -HW + 40.0
        while y < HW - 30.0:
            ef.box("aq_mullion", "mullion", y, -5.0 if sx > 0 else 5.0, 8.0, wall_h, 8.0, 8.0)
            y += 250.0
        ef.box("aq_end_base", "stone_trim", 0.0, 2.0, 0.0, 12.0, 2 * HW - 80.0, 12.0)
        ef.box("aq_end_head", "mullion", 0.0, -4.0 if sx > 0 else 4.0, wall_h - 6.0, wall_h, 2 * HW - 80.0, 10.0)
    for sx in (-1.0, 1.0):                          # a pool clock on the inside of each end wall
        f.rod("aq_clock_face", "white_trim", sx * (L / 2.0 - 10.0), 0.0, wall_h + 130.0, 5.0, 32.0, pitch=90.0)
        f.box("aq_clock_hand", "black", sx * (L / 2.0 - 13.0), 0.0, wall_h + 130.0, wall_h + 152.0, 2.0, 3.0)
        f.box("aq_clock_hand", "black", sx * (L / 2.0 - 13.0), 14.0, wall_h + 128.0, wall_h + 131.0, 2.0, 28.0)
    for sy in (-1.0, 1.0):                          # deck drainage channel along the pool
        f.box("deck_drain", "dark_metal", 0.0, sy * (ph / 2.0 + 60.0), 8.0, 8.6, L - 200.0, 8.0)
    for xx in (-1200.0, 0.0, 1200.0):               # pool hall downlights
        f.light(f"pool_light_{int(xx)}", xx, 0.0, 400.0, 600.0, 1900.0, (235, 245, 255))
    # barrel-vaulted glass roof: glass bays, arc ribs at each bay line, purlins along the length
    nx, na = 14, 9
    for i in range(nx):
        x = -L / 2.0 + (L / nx) * (i + 0.5)
        for j in range(na):
            a0, a1 = math.pi * j / na, math.pi * (j + 1) / na
            y0, z0 = HW * math.cos(a0), rise * math.sin(a0)
            y1, z1 = HW * math.cos(a1), rise * math.sin(a1)
            ln = math.hypot(y1 - y0, z1 - z0)
            ang = math.degrees(math.atan2(z1 - z0, y1 - y0))
            f.boxc("aq_roof_glass", "glass", x, (y0 + y1) / 2.0, wall_h + (z0 + z1) / 2.0,
                   L / nx - 2.0, ln + 2.0, 3.0, roll=-ang)
    for j in range(na + 1):                        # purlins along the hall
        a = math.pi * j / na
        y, z = HW * math.cos(a), rise * math.sin(a)
        f.box("aq_roof_rib", "mullion", 0.0, y, wall_h + z - 4.0, wall_h + z + 4.0, L, 10.0)
    for i in range(nx + 1):                        # arc ribs at each bay line
        x = -L / 2.0 + L * i / nx
        for j in range(na):
            a0, a1 = math.pi * j / na, math.pi * (j + 1) / na
            y0, z0 = HW * math.cos(a0), rise * math.sin(a0)
            y1, z1 = HW * math.cos(a1), rise * math.sin(a1)
            ln = math.hypot(y1 - y0, z1 - z0)
            ang = math.degrees(math.atan2(z1 - z0, y1 - y0))
            f.boxc("aq_roof_rib", "mullion", x, (y0 + y1) / 2.0, wall_h + (z0 + z1) / 2.0, 8.0, ln + 2.0, 6.0,
                   roll=-ang)
    for sx in (-1.0, 1.0):                         # gable glass filling the vault's ends
        for j in range(na):
            a0, a1 = math.pi * j / na, math.pi * (j + 1) / na
            y0, z0 = HW * math.cos(a0), rise * math.sin(a0)
            y1, z1 = HW * math.cos(a1), rise * math.sin(a1)
            zt = max(z0, z1)
            ln = math.hypot(y1 - y0, z1 - z0)
            ang = math.degrees(math.atan2(z1 - z0, y1 - y0))
            f.box("aq_gable_glass", "glass", sx * (L / 2.0 - 1.0 - (0.5 if j % 2 else 0.0)),
                  (y0 + y1) / 2.0, wall_h, wall_h + zt, 3.0, math.hypot(y1 - y0, z1 - z0) + 3.0)
            f.boxc("aq_gable_rib", "mullion", sx * (L / 2.0 + 2.0), (y0 + y1) / 2.0,
                   wall_h + (z0 + z1) / 2.0, 6.0, ln + 2.0, 6.0, roll=-ang)
    # entrance porch on the -y side
    porch = f.sub(0.0, -HW, 0.0)
    porch.box("porch_deck", "pavers_light", 0.0, -350.0, -8.0, 4.0, 1800.0, 700.0)
    canopy(porch, 0.0, 0.0, 360.0, 260.0, 1100.0, posts=True, edge="steel", post_z0=-80.0)
    porch.box("porch_door", "glass", 0.0, -4.0, 4.0, 300.0, 330.0, 6.0)
    for u in (-165.0, 165.0):
        porch.box("porch_jamb", "steel", u, -4.0, 4.0, 300.0, 8.0, 8.0)
    porch.text("aq_name", name.upper(), 0.0, -262.0, 371.0, 34.0, (255, 248, 232), yaw=-90.0)
    porch.light("aq_light", 0.0, -150.0, 330.0, 800.0, 1600.0, (230, 242, 255))
    log(f"aquatic centre '{name}' on {block}: {L / 100:.0f} m x {2 * HW / 100:.0f} m glass hall, "
        f"roof {wall_h + rise:.0f} cm, 10-lane pool")
    claim_site(clear, s, 20.0)
    bump("aquatic centres")
    return s


# ================================================================== park
def build_park(b, clear, rng, block):
    """A fan park: paved cross walks, four lawns, grouped trees, benches, lantern posts and a round fountain."""
    cx, cy = block_inner(block)
    P0 = 4600.0
    s = find_lot(clear, [(cx, cy)], P0, P0, 900.0, 0.0, f"park on {block}", slope=300.0)
    if s is None:
        SKIPPED.append(f"park {block}")
        return None
    f = site_frame(b, s)
    plinth(f, s)
    R = P0 / 2.0
    WALK = 480.0
    f.box("park_pave", "pavers_light", 0.0, 0.0, 0.0, 2.0, P0, P0)
    quad = R - WALK - 120.0
    for qx in (-1.0, 1.0):                        # four lawns, one per quadrant, each a raised bed
        for qy in (-1.0, 1.0):
            lx, ly = qx * (WALK / 2.0 + quad / 2.0 + 40.0), qy * (WALK / 2.0 + quad / 2.0 + 40.0)
            f.box("park_lawn_edge", "plinth_cap", lx, ly, 2.0, 7.0, quad + 18.0, quad + 18.0)
            f.box("park_lawn", "lawn", lx, ly, 7.0, 9.0, quad - 18.0, quad - 18.0)
            for s in (-1.0, 1.0):                 # a clipped hedge border on each lawn
                for k in range(6):
                    u = -quad / 2.0 + 30.0 + (quad - 60.0) * k / 5.0
                    f.ell("lawn_hedge", "box_leaf", lx + u, ly + s * (quad / 2.0 - 26.0), 39.0, 34.0, 34.0, 28.0)
                    f.ell("lawn_hedge", "box_leaf", lx + s * (quad / 2.0 - 26.0), ly + u, 39.0, 34.0, 34.0, 28.0)
    # centre plaza and fountain
    f.cyl("plaza", "pavers", 0.0, 0.0, 2.0, 3.0, 520.0)
    f.cyl("fountain_drum", "marble", 0.0, 0.0, 3.0, 40.0, 260.0)
    f.cyl("fountain_water", "water", 0.0, 0.0, 40.0, 42.0, 250.0)          # the water surface, inside the rim
    for i in range(24):                                                   # a raised rim round the basin
        a = 2.0 * math.pi * (i + 0.5) / 24
        f.box("fountain_rim", "marble", 256.0 * math.cos(a), 256.0 * math.sin(a), 40.0, 58.0,
              2.0 * math.pi * 256.0 / 24 + 2.0, 12.0, math.degrees(a) + 90.0)
    f.cyl("fountain_stem", "marble", 0.0, 0.0, 42.0, 150.0, 34.0)
    f.cyl("fountain_bowl", "marble", 0.0, 0.0, 140.0, 158.0, 120.0)
    f.cyl("fountain_bowl_water", "water", 0.0, 0.0, 158.0, 160.0, 108.0)
    f.cyl("fountain_jet", "jet", 0.0, 0.0, 158.0, 280.0, 4.0)
    f.ell("fountain_finial", "marble", 0.0, 0.0, 286.0, 14.0, 14.0, 14.0)
    f.light("fountain_light", 0.0, 330.0, 120.0, 400.0, 900.0, (230, 240, 255))
    # benches and lanterns along the walks, grouped trees in the lawns
    for k in range(4):
        a = k * 90.0
        wf = Frame(b, s["cx"], s["cy"], s["base"], a)
        for d in (1400.0, 2000.0):
            lamp_post(Frame(b, *wf.world(d, 300.0), s["base"] + 2.0, a), 0.0, 0.0, 0.0)
            bench(Frame(b, *wf.world(d, -330.0), s["base"] + 2.0, a), 0.0, 0.0, 0.0, -90.0)
    for qx in (-1.0, 1.0):
        for qy in (-1.0, 1.0):
            for j in range(3):
                lx = qx * rng.uniform(WALK + 500.0, R - 500.0)
                ly = qy * rng.uniform(WALK + 500.0, R - 500.0)
                tree(Frame(b, s["cx"] + lx, s["cy"] + ly, s["base"] + 9.0, 0.0), rng, 0.0, 0.0, 0.0,
                     rng.uniform(900.0, 1200.0), leaf=rng.choice(("leaf", "leaf2")), grate=False)
    claim_site(clear, s)
    log(f"park on {block}: walks, lawns, fountain, grouped trees")
    bump("parks")
    return s


# ================================================================== forecourt
def forecourt(b, clear, rng, block, side, yaw):
    """One side's 15 m band between the block and the block line: paving out to job 34's sidewalk, street trees,
    planter beds and tables along the way."""
    cx, cy = block_inner(block)
    f = Frame(b, cx, cy, 0.0, yaw)
    line = OP.EDGE_KEEP + HALF - LINE_KEEP
    face = FACE
    pave_strip(b, clear, f, face, PAVE_LINE - 60.0, -HALF + 60.0, HALF - 60.0)
    pave_strip(b, clear, f, PAVE_LINE - 60.0, PAVE_LINE, -HALF + 60.0, HALF - 60.0, mk="plinth_cap")  # border course
    u = -HALF + 450.0
    k = 0
    while u < HALF - 300.0:
        if k % 2 == 0:
            lx = line - 150.0
            # the claim covers the crown's reach, not just the trunk (a 1050 tree spreads about 220)
            z = spot_ok(clear, f, lx, u, 240.0, 240.0, 1150.0, f"street tree {block}")
            if z is not None:
                tree(Frame(b, *f.world(lx, u), z, yaw), rng, 0.0, 0.0, 0.0, rng.uniform(850.0, 1050.0))
        u += 450.0
        k += 1
    u = -HALF + 260.0
    while u < HALF - 260.0:                       # bollards along the paving edge, bins by the wall
        z = spot_ok(clear, f, PAVE_LINE - 70.0, u, 16.0, 16.0, 92.0, f"bollard {block}")
        if z is not None:
            bf = Frame(b, *f.world(PAVE_LINE - 70.0, u), z, yaw)
            bf.cyl("bollard", "black", 0.0, 0.0, 0.0, 80.0, 7.0)
            bf.cyl("bollard_cap", "brass", 0.0, 0.0, 80.0, 88.0, 7.5)
        u += 620.0
    u = -HALF + 700.0
    while u < HALF - 700.0:
        z = spot_ok(clear, f, face + 600.0, u, 30.0, 30.0, 110.0, f"bin {block}")
        if z is not None:
            nf = Frame(b, *f.world(face + 600.0, u), z, yaw)
            nf.cyl("bin_body", "dark_metal", 0.0, 0.0, 0.0, 85.0, 22.0)
            nf.cyl("bin_lid", "steel", 0.0, 0.0, 85.0, 92.0, 24.0)
            nf.cyl("bin_opening", "black", 0.0, 0.0, 92.0, 94.0, 16.0)
        u += 1300.0
    u = -HALF + 300.0
    j = 0
    while u < HALF - 250.0:
        z = spot_ok(clear, f, face + 70.0, u, 60.0, 60.0, 260.0, f"topiary {block}")
        if z is not None:
            topiary(Frame(b, *f.world(face + 70.0, u), z, yaw), 0.0, 0.0, 0.0, kind=j % 3)
        if j % 3 == 1:
            z = spot_ok(clear, f, face + 330.0, u + 130.0, 110.0, 110.0, 280.0, f"cafe table {block}")
            if z is not None:
                bistro_set(Frame(b, *f.world(face + 330.0, u + 130.0), z, yaw), rng, 0.0, 0.0, 0.0, chairs=2)
        u += 430.0
        j += 1
    u = -HALF + 200.0
    while u + 600.0 <= HALF - 200.0:
        z = spot_ok(clear, f, line - 420.0, u + 300.0, 40.0, 300.0, 120.0, f"planter bed {block}")
        if z is not None:
            planter_bed(Frame(b, *f.world(line - 420.0, u + 300.0), z, yaw + 90.0), rng, 0.0, 0.0, 0.0, 600.0, 70.0)
        u += 750.0


# ================================================================== uses and names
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
    name repeats anywhere in the district. Always truthy, so `pool.pop() if pool else ...` always gets a name."""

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
            st, t = self.rng.sample(NAME_STEMS, 2)
            n = self.rng.choice(pats).format(s=st, t=t)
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


# ================================================================== run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run with the old build intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    blocks = DP.theme_blocks(THEME)
    uses, counts = assign_uses(blocks)
    stadium_blocks = [bl for bl in blocks if uses[bl] == "stadium"]
    for bl in stadium_blocks[1:]:                 # one stadium at most: the rest of that share becomes practice fields
        uses[bl] = "practice_fields"
        log(f"{bl}: second stadium share becomes practice fields (one stadium in the quarter)")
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
            if use == "stadium":
                ok = build_stadium(local, clear, rng, block, pools["stadium"].pop()) is not None
            elif use == "sports_bar_row":
                ok = build_bar_row(local, clear, rng, block, pools["bar"]) > 0
            elif use == "rec_center":
                ok = build_rec_centre(local, clear, rng, block, pools["rec"].pop()) is not None
            elif use == "practice_fields":
                ok = build_practice_fields(local, clear, rng, block, pools["practice"].pop()) is not None
            elif use == "aquatic_center":
                ok = build_aquatic(local, clear, rng, block, pools["aquatic"].pop()) is not None
            elif use == "park":
                ok = build_park(local, clear, rng, block) is not None
            elif use == "parking":
                cx, cy = block_inner(block)
                ok = garage(local, clear, rng, cx, cy, front_yaw(block), 2500.0, 2500.0, rng.randint(4, 5),
                            f"garage on {block}") is not None
            else:
                log(f"unknown use {use} on {block}; nothing built")
                ok = False
            if use not in ("park", "practice_fields") and ok:
                fy = front_yaw(block)
                for side, yaw in side_yaws(fy).items():
                    forecourt(local, clear, rng, block, side, yaw)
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
