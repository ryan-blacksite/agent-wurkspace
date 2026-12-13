"""pass_rw_lounges (job 202): photoreal pass on rw_lounges.py (the River Walk's outer-bank lounges, pubs, coffee
shops and shops, job 56). Same prefix rwl_, same folder City/RiverWalk/Lounges.

SWARM.md job table, row 202, word for word:
"River Walk: photoreal pass on rw_lounges.py (job 56): lounges, pubs, coffee shops and shops"

SWARM.md, "Detail and props (94-111)" rule that binds this job, word for word:
"These edit the named script in place (same prefix, same folder): real meshes instead of engine cubes, real
thickness and materials, lit glass, no browns, no people. Keep what it places where it places it unless something is
plainly wrong; log any move."

**Picture to match:** blacksite-comms `references/city/river-walk.png`. Falling short of it gets the hand-in sent back.

Dec 13 photoreal pass (job 202). What changed:
- Real meshes where the project has them (each keeps the box-built fallback when its asset is missing): the floor 9
  kit's side chair for the dining and cafe chairs, its backed stool for the bar stools and its pendant for the
  hanging lamps; the CEO lounge kit's sofa and lounge chair for the seating groups; the HQ floor lamp; the CEO wine,
  gin and champagne bottles on the back-bar shelves and the CEO wine and rocks glasses on the bar tops, booth
  tables and lounge tables (glasses are new detail, added only where the meshes exist).
- Lit glass: every upper-floor river-front window now has a glazing sheet in front of its lit pane, with the
  mullion and transom 1.5 cm back behind it; the side windows' frames sit 0.5 cm deeper so they no longer share a
  back plane with their panes.
- Real thickness and materials: the wine wall's 40 cm solid black block buried its own shelves and every bottle;
  it is a 4 cm back panel now, with the shelves under the bottles and the bottles resting on them.
- No browns, no people: unchanged (the palette is stone, greys, black metal, navy and green; nothing here places
  people).
- Fixed, each plainly wrong and logged: the grand piano's lid was rolled the opposite way from the centre it was
  placed at (the lid prop ran through it); the roof lounge's name board hung 1 cm off the slab edge and 4 cm under
  it (now mounted); the pergola's back string-light swag stopped 27 cm short of the facade (now reaches it); the
  entrance side table stood 13 cm inside the window-seat armchairs (now 22 cm in) and the bar-side armchair pair
  cut 11 cm into their side table (now 20 cm further apart each).
- String lights carry a real wire between the bulbs now (the wire material was loaded but unused): no floating bulbs.

Everything below is rw_lounges.py's own docstring (job 56), kept word for word.

rw_lounges: the River Walk's outer bank, lounges, pubs, coffee shops and shops built into it (job 56 of the swarm).

SWARM.md job 56, word for word:
"**Picture to match:** blacksite-comms `references/city/river-walk.png`. Falling short of it gets the hand-in sent back.
The outer bank, `OUTER_PLOTS` between the `outer_walk` and `outer_bank` rings: a continuous ring of buildings built into
the bank, so their lowest floor opens onto the river walkway and their upper floors (one to three) face the street above.
- Mix along the ring: about half **lounges and bars** (each a different vibe: cocktail lounge, wine bar, whisky room,
  rooftop lounge, piano bar), the rest **pubs, coffee shops and small shops**. Name each one (invented names), lit sign.
- **River-level fronts:** full-height glass that folds open, a patio on the walkway with seating, an awning or pergola.
- **Walk-in lounges:** at least six lounges fully enterable at river level: real-scale rooms, a bar, many separate seating
  groups (sofas, low tables, booths, a fireplace or two) so people can sit and talk, warm low lighting, soft finishes in
  whites, greys, blacks, deep blues and greens. These are the hangouts; spend the detail here.
- Upper floors: terraces and roof decks looking over the river, string lights, planters."

River Walk (SWARM.md): Ryan: like San Antonio's River Walk, "but it has to make San Antonio look boring". Super upscale,
Dubai-level. "A restaurant is set dressing, a lounge is where real virtual people actually hang out and talk."

What it builds (prefix rwl_, folder City/RiverWalk/Lounges, new materials only in /Game/City/RiverWalk/Lounges):
- Every place comes from district_plan: the river loop (LOOP_C, LOOP_A, LOOP_B), the rings (RING, at()) and the plots
  (OUTER_PLOTS, the arcs between the outer stairs, the bridges and the falls). Nothing here invents its own river.
- Each plot arc is split into units of about 17.5 m. Every unit is one business: 9 walk-in lounges (cocktail lounge,
  wine bar, whisky room, rooftop lounge, piano bar, champagne bar, jazz lounge, gin bar, a second cocktail lounge), 3 pubs,
  3 coffee shops and 3 small shops, each with its own invented name on a lit sign.
- River level (walkway z RW_WALK_Z): a limestone arcade on the outer_walk ring, the line the banks job (55) builds its
  retaining wall on, so the two meet cleanly. Stone piers, segmental arches, an entablature with a black sign frieze and a
  cornice just under street level, black-metal glazing. Lounge, pub and coffee bays have glass that folds
  open (the leaves stacked at the sides); shop bays are closed glass with bi-fold mullions and a door.
- Walk-in lounges: 14.5 m deep rooms dug into the bank, each a different vibe, with a bar (fluted front, stone top,
  back bar with lit shelves and bottles, stools), several separate seating groups (sofas, armchairs, low tables, rugs),
  banquette booths with tables, a fireplace (or a piano, a wine wall, a jazz stage), pendants, floor lamps, plants, cove
  light and warm low point lights. Pubs and coffee shops are shallow walk-in rooms (counter, tables, lit back wall);
  shops have a lit display interior behind closed glass.
- Patios: a raised honed-stone patio 3.2 m deep on the walkway in front of each unit (a 2.8 m walking lane stays clear),
  with a black-steel pergola and string lights for the lounges or a fabric awning for the rest, planters, and seating.
- Upper floors (one to three) at street level, set back 7 m from the wall line so job 59's promenade stays clear: stone
  piers, lit window bays, stepped terraces with glass balustrades, planters and string lights, a roof deck on top (the
  rooftop lounge has a full roof bar), and a lit street entrance with the name on the street side.

Rules kept:
- Additions only. At the start it destroys only its own rwl_ actors. It removes, hides or moves nothing else.
- Every footprint is checked with city_clear.Clearance (all checks first, on the untouched level, then built and
  claimed). The River Walk lies inside city_clear's coarse "bay water" rectangle (x > 6500), which would block every
  spot, so it passes allow_water=True and keeps its own guard: everything stays inside district_plan.RW_SITE, south of
  the real bay shore (y < -9000).
- Ground-following: the walkway in front of each unit must trace at river level (job 54 has carved it), the landscape
  under its room footprint at the shop floor (dug, see below) and the bank behind it at street level; a unit whose
  ground doesn't match is skipped and logged ("rw_lounges: unit <n> footprint not excavated, skipped"). Upper floors
  stand on the traced ground and are skipped on uneven or blocked ground. The traces count the landscape, which
  city_clear's ground() traces past.
- Repeated parts are instanced: one actor per part and material carries every instance along the ring.

Before you run it (PC): job 54 lowers the landscape only between outer_walk and inner_walk, so the outer bank is still
at street level and every room here would sit 4.6 m inside it. city_clear skips the landscape as an obstacle, so only
the footprint trace above catches that. In each OUTER_PLOTS arc, lower the landscape (edit layer) between the
outer_walk (1500) and offset 3000 rings to RW_WALK_Z (the lounges' back walls reach 2995; outer_bank, 3100, stays at
street level). Keep job 54's street planes at -3799.3 over that band: they are the street over the rooms (job 59 paves
on them, the upper floors stand on them), so a dug plot with no plane over it is skipped too. Leave the plot gaps
(stairs, bridges, falls) at street level. This script never edits the terrain itself.

Run in the live editor (PC session only, after job 54 rw_river and the dig above; best before job 55 rw_banks, see the
PR):
    py "Scripts/rw_lounges.py"
Log: rw_lounges.txt next to this script.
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

P = "rwl_"
FOLDER = "City/RiverWalk/Lounges"
ASSETS = "/Game/City/RiverWalk/Lounges"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
LEAF_A = "/Game/City/StreetLife/SM_Lifex_LeafA"
LEAF_B = "/Game/City/StreetLife/SM_Lifex_LeafB"
PALM = "/Game/Exterior/Props/SM_ext_palm"
ESPRESSO = "/Game/FurnitureHQ/bsl_floor9/SM_f9_espresso"
PASTRY = "/Game/FurnitureHQ/bsl_floor9/SM_f9_pastry_case"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"        # the emissive copy of the engine text material (job 18)

# Real meshes the photoreal pass uses where the project has them (each with the box-built fallback):
# - SM_f9_* props: front faces +x at yaw 0, pivot at the floor (pendant: at the ceiling), per floor9_build.py.
# - kt_furn_ceo_* furniture: faces +y at yaw 0, pivot at the floor (yaw_kt in floor8_build.py); its slots are
#   pillow / velvet / black (floor8_build skins them by those names).
# - kt_furn_lamp_floor: pivot at the floor (f10_waiting_area stands it at z 0.8 on a rug).
F9 = "/Game/FurnitureHQ/bsl_floor9/"
CEO = "/Game/FurnitureHQ/kt_furn_ceo/"
KIT_PATHS = {
    "chair": F9 + "SM_f9_side_chair",
    "stool": F9 + "SM_f9_stool_back",
    "pendant": F9 + "SM_f9_pendant",
    "sofa": CEO + "kt_furn_ceo_sofa",
    "lounge_chair": CEO + "kt_furn_ceo_lounge_chair",
    "floor_lamp": "/Game/FurnitureHQ/kt_furn_lamp_floor/kt_furn_lamp_floor/StaticMeshes/kt_furn_lamp_floor",
    "bottle_wine": CEO + "kt_furn_ceo_bottle_wine",
    "bottle_gin": CEO + "kt_furn_ceo_bottle_gin",
    "bottle_champagne": CEO + "kt_furn_ceo_bottle_champagne",
    "glass_wine": CEO + "kt_furn_ceo_glass_wine",
    "glass_rocks": CEO + "kt_furn_ceo_glass_rocks",
}
KIT = {}                                     # key -> loaded StaticMesh (only the ones that exist)

# ------------------------------------------------------------------ the plan (all from district_plan)
SIDE = 1.0                                   # +1: the buildings sit outward of the shopfront line (outer bank)
FRONT = DP.RING["outer_walk"]                # 1500: back edge of the outer walkway = the wall line (job 55)
BACK = DP.RING["outer_bank"]                 # 3100: back of the bank buildings
PLOTS = DP.OUTER_PLOTS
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
WALK55 = WALK_Z + 2.0                        # job 55's walkway paving top (rw_banks.py WALK_TOP): the patio lies on it
XB_LOUNGE = 1480.0                           # walk-in lounge back wall (local depth from the shopfront line)
XB_SHALLOW = 760.0                           # pub and coffee back wall
XB_SHOP = 660.0                              # shop display back wall
UP_X0 = 700.0                                # upper floors: front 7 m behind the wall line (street promenade, job 59)
UP_X1 = 1540.0
UP_SET = 220.0                               # each upper floor steps back this far: the terrace below it
UNIT_TARGET = 1750.0
BAY_TARGET = 440.0
SLOPE_UP = 40.0                              # upper floors only where the street ground under them varies less

L = []
CNT = {}


def log(msg):
    L.append(str(msg))
    print(str(msg))


def count(key, n=1):
    CNT[key] = CNT.get(key, 0) + n


def load_kit():
    """Existing project meshes only, each checked before it is used (RULES checklist item 8): a missing one leaves
    that prop box-built and says so in the log."""
    for key, path in KIT_PATHS.items():
        sm = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
        if sm is None:
            log(f"  note: {path} missing: {key} stays box-built")
        else:
            KIT[key] = sm
    log(f"real meshes: {len(KIT)} of {len(KIT_PATHS)} kit meshes loaded")


def slot_mats(sm, slots):
    """Material keys per slot of a kit mesh, by slot name (a slot with no match keeps its own material)."""
    out = []
    for m in sm.static_materials:
        n = str(m.material_slot_name).lower()
        out.append(next((v for k, v in slots.items() if k in n), None))
    return tuple(out)


# ------------------------------------------------------------------ materials (existing first)
SF = "/Game/City/Storefronts/MI/"
SF_M = "/Game/City/Storefronts/"
LX = "/Game/City/StreetLife/"
# key: (existing asset, fallback name, rgb, roughness, metallic, emissive)
MAT_SPEC = {
    "stone": (SF + "MI_SF_PaleStone", "M_RWL_Stone", (0.62, 0.61, 0.58), 0.62, 0.0, 0.0),
    "stone_lt": (SF + "MI_SF_StoneLight", "M_RWL_StoneLight", (0.70, 0.69, 0.66), 0.60, 0.0, 0.0),
    "stone_mid": (SF + "MI_SF_Stone", "M_RWL_StoneMid", (0.52, 0.52, 0.50), 0.65, 0.0, 0.0),
    "blackstone": (SF + "MI_SF_BlackStone", "M_RWL_BlackStone", (0.025, 0.024, 0.026), 0.18, 0.0, 0.0),
    "glass": (SF + "MI_SF_Glass", "M_RWL_Glass", (0.03, 0.045, 0.06), 0.03, 0.4, 0.0),
    "glass_up": (SF + "MI_SF_GlassUpper", "M_RWL_GlassUpper", (0.02, 0.04, 0.07), 0.04, 0.4, 0.0),
    "bmetal": (SF + "MI_SF_BlackMetal", "M_RWL_BlackMetal", (0.02, 0.02, 0.022), 0.40, 0.85, 0.0),
    "steel": (LX + "M_Lifex_BrushedSteel", "M_RWL_Steel", (0.56, 0.56, 0.57), 0.32, 1.0, 0.0),
    "black": (SF + "MI_SF_Black", "M_RWL_Black", (0.012, 0.012, 0.013), 0.35, 0.0, 0.0),
    "navy": (SF + "MI_SF_PlasterNavy", "M_RWL_PlasterNavy", (0.07, 0.10, 0.16), 0.80, 0.0, 0.0),
    "sage": (SF + "MI_SF_PlasterSage", "M_RWL_PlasterSage", (0.20, 0.26, 0.20), 0.80, 0.0, 0.0),
    "pnavy": (SF + "MI_SF_PaintNavy", "M_RWL_PaintNavy", (0.018, 0.03, 0.065), 0.35, 0.0, 0.0),
    "pgreen": (SF + "MI_SF_PaintGreen", "M_RWL_PaintGreen", (0.022, 0.07, 0.045), 0.35, 0.0, 0.0),
    "cnavy": (SF + "MI_SF_ClothB", "M_RWL_ClothNavy", (0.07, 0.09, 0.15), 0.80, 0.0, 0.0),
    "cgreen": (SF + "MI_SF_ClothD", "M_RWL_ClothGreen", (0.10, 0.18, 0.12), 0.80, 0.0, 0.0),
    "ceiling": (SF + "MI_SF_Ceiling", "M_RWL_Ceiling", (0.62, 0.60, 0.56), 0.90, 0.0, 0.0),
    "strip": (SF + "MI_SF_WarmStrip", "M_RWL_WarmStrip", (1.0, 0.6, 0.28), 0.5, 0.0, 10.0),
    "disc": (SF + "MI_SF_WarmDisc", "M_RWL_WarmDisc", (1.0, 0.85, 0.65), 0.5, 0.0, 14.0),
    "bottle": (SF + "MI_SF_Bottle", "M_RWL_Bottle", (0.04, 0.12, 0.06), 0.15, 0.0, 0.6),
    "flame": (SF + "MI_SF_Amber", "M_RWL_Flame", (0.8, 0.4, 0.08), 0.15, 0.0, 2.5),
    "planter": (SF + "MI_SF_Planter", "M_RWL_Planter", (0.03, 0.03, 0.032), 0.50, 0.0, 0.0),
    "awn_cream": (SF + "MI_SF_AwningCream", "M_RWL_AwnCream", (0.6, 0.57, 0.5), 0.85, 0.0, 0.0),
    "awn_green": (SF + "MI_SF_AwningGreen", "M_RWL_AwnGreen", (0.04, 0.16, 0.09), 0.85, 0.0, 0.0),
    "panel_up": (SF + "MI_SF_Panel_upper", "M_RWL_PanelUp", (0.9, 0.75, 0.5), 0.6, 0.0, 1.6),
    "panel_dine": (SF + "MI_SF_Panel_upper_dining", "M_RWL_PanelDine", (0.9, 0.72, 0.48), 0.6, 0.0, 1.6),
    "plate_bar": (SF + "MI_SF_Plate_bar1", "M_RWL_PlateBar", (0.5, 0.35, 0.2), 0.7, 0.0, 1.5),
    "plate_cafe": (SF + "MI_SF_Plate_cafe0", "M_RWL_PlateCafe", (0.6, 0.5, 0.35), 0.7, 0.0, 1.5),
    "plate_display": (SF + "MI_SF_Plate_display2", "M_RWL_PlateDisplay", (0.7, 0.7, 0.68), 0.7, 0.0, 1.5),
    "plate_rack": (SF + "MI_SF_Plate_rack0", "M_RWL_PlateRack", (0.6, 0.6, 0.6), 0.7, 0.0, 1.5),
    "plate_gallery": (SF + "MI_SF_Plate_gallery1", "M_RWL_PlateGallery", (0.8, 0.8, 0.78), 0.7, 0.0, 1.5),
    "bulb": (LX + "M_Lifex_BulbWarm", "M_RWL_Bulb", (1.0, 0.78, 0.5), 0.4, 0.0, 12.0),
    "wire": (LX + "M_Lifex_Wire", "M_RWL_Wire", (0.02, 0.02, 0.02), 0.5, 0.0, 0.0),
    "leaf": (LX + "MI_Lifex_Leaf_shrub_a", "M_RWL_Leaf", (0.04, 0.09, 0.03), 0.6, 0.0, 0.0),
    "leaf2": (LX + "MI_Lifex_Leaf_s1", "M_RWL_Leaf2", (0.045, 0.08, 0.03), 0.6, 0.0, 0.0),
    "soil": (LX + "M_Lifex_Soil", "M_RWL_Soil", (0.025, 0.022, 0.02), 0.95, 0.0, 0.0),
    # new materials (nothing on main fits): soft whites and a charcoal velvet, ivory keys
    "linen": (None, "M_RWL_Linen", (0.72, 0.71, 0.68), 0.88, 0.0, 0.0),
    "charcoal": (None, "M_RWL_Charcoal", (0.05, 0.053, 0.058), 0.92, 0.0, 0.0),
    "ivory": (None, "M_RWL_Ivory", (0.83, 0.82, 0.78), 0.30, 0.0, 0.0),
    "lacquer": (None, "M_RWL_Lacquer", (0.008, 0.008, 0.009), 0.08, 0.0, 0.0),
}
M = {}


def make_mat(name, rgb, rough, metal, emit):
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
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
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
            mat = make_mat(name, rgb, rough, metal, emit)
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
        for (mk, mesh, shadow), ts in sorted(self.q.items(), key=lambda kv: (str(kv[0][0]), str(kv[0][1]),
                                                                           str(kv[0][2]))):
            short = (mesh.split("/")[-1] if isinstance(mesh, str) else mesh.get_name()).replace("SM_", "")
            if isinstance(mk, tuple):                      # one material key per slot (a real kit mesh)
                head = "_".join(k for k in mk if k) or "own"
                mats = [M[k] if k else None for k in mk]
            else:
                head = mk or "own"
                mats = [M[mk]] if mk else []
            label = f"{head}_{short}" + ("" if shadow else "_ns")
            ism_actor(label, mesh, mats, ts, shadow)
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

    def wire(self, ax, ay, az, bx, by, bz, t=0.25):
        """A thin wire segment between two local points (string lights, so the bulbs hang on something)."""
        dx, dy, dz = bx - ax, by - ay, bz - az
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.5:
            return
        self.boxc("wire", (ax + bx) / 2.0, (ay + by) / 2.0, (az + bz) / 2.0, ln, t, t,
                  yaw=math.degrees(math.atan2(dy, dx)),
                  pitch=math.degrees(math.atan2(dz, math.hypot(dx, dy))), shadow=False)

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


# ------------------------------------------------------------------ furniture (each faces its frame's +x)
def legs4(f, mk, x0, x1, y0, y1, z0, z1, t=4.0):
    for lx in (x0 + t, x1 - t):
        for ly in (y0 + t, y1 - t):
            f.box(mk, lx - t / 2, lx + t / 2, ly - t / 2, ly + t / 2, z0, z1, shadow=False)


def sofa(f, z, length, cloth, cush=None, depth=92.0, back_h=78.0, legs="bmetal"):
    """Sofa with its seat facing +x: the CEO kit's sofa or lounge chair when the mesh exists (it faces +y at yaw 0,
    so -90 in this frame), else a box-built sofa with plinth, cushion gaps, arms and metal legs."""
    kit = "sofa" if length >= 140.0 else "lounge_chair"
    if kit in KIT:
        f.mesh(slot_mats(KIT[kit], {"pillow": cush or "linen", "velvet": cloth, "black": "bmetal"}),
               KIT[kit], 0.0, 0.0, z, yaw=-90.0)
        count("kit_" + kit)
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
    sofa(f, z, 88.0, cloth, cush, depth=86.0, back_h=80.0)


def low_table(f, z, sx, sy, top="blackstone", base="bmetal", h=40.0, round_=False):
    if round_:
        f.cyl(top, 0.0, 0.0, z + h - 4.0, z + h, sx / 2.0)
        f.cyl(base, 0.0, 0.0, z, z + h - 4.0, sx * 0.18, shadow=False)
        f.cyl(base, 0.0, 0.0, z, z + 2.0, sx * 0.30, shadow=False)
    else:
        f.box(top, -sx / 2, sx / 2, -sy / 2, sy / 2, z + h - 4.0, z + h)
        f.box(base, -sx / 2 + 12, sx / 2 - 12, -sy / 2 + 12, sy / 2 - 12, z, z + h - 4.0, shadow=False)


def rug(f, x0, x1, y0, y1, z, mk):
    f.box(mk, x0, x1, y0, y1, z + 0.3, z + 1.3, shadow=False)


def floor_lamp(f, lx, ly, z, h=165.0):
    if "floor_lamp" in KIT:                             # HQ floor lamp: pivot at the floor
        f.mesh((), KIT["floor_lamp"], lx, ly, z)
        count("kit_floor_lamps")
        return
    f.cyl("bmetal", lx, ly, z, z + 2.0, 16.0, shadow=False)
    f.cyl("bmetal", lx, ly, z + 2.0, z + h - 30.0, 1.4, shadow=False)
    f.cyl("linen", lx, ly, z + h - 34.0, z + h, 22.0, shadow=False)
    f.cyl("disc", lx, ly, z + h - 35.0, z + h - 34.0, 20.0, shadow=False)


def pendant(f, lx, ly, ceil_z, drop=95.0, r=16.0, shade="bmetal"):
    if "pendant" in KIT:                                # floor 9 kit pendant: pivot at the ceiling
        f.mesh((), KIT["pendant"], lx, ly, ceil_z)
        count("kit_pendants")
        return
    f.cyl("bmetal", lx, ly, ceil_z - drop + 22.0, ceil_z, 0.6, shadow=False)
    f.cyl(shade, lx, ly, ceil_z - drop, ceil_z - drop + 22.0, r, shadow=False)
    f.cyl("disc", lx, ly, ceil_z - drop - 0.6, ceil_z - drop, r - 2.0, shadow=False)


def chair(f, z, seat="charcoal", frame="bmetal"):
    """Dining or cafe chair facing +x: the floor 9 kit's side chair (front +x, pivot at the floor) when it exists."""
    if "chair" in KIT:
        f.mesh(slot_mats(KIT["chair"], {"grey": "linen", "black": "bmetal"}), KIT["chair"], 0.0, 0.0, z)
        count("kit_chairs")
        return
    legs4(f, frame, -22, 22, -22, 22, z, z + 43, t=3.0)
    f.box(seat, -22, 22, -22, 22, z + 43, z + 49)
    f.box(seat, -24, -19, -21, 21, z + 49, z + 88)


def stool(f, z, seat="charcoal", h=76.0):
    if "stool" in KIT:                                  # floor 9 kit backed stool (front +x, pivot at the floor)
        f.mesh(slot_mats(KIT["stool"], {"black": "bmetal", "grey": "linen"}), KIT["stool"], 0.0, 0.0, z)
        count("kit_stools")
        return
    f.cyl("bmetal", 0.0, 0.0, z, z + 1.5, 21.0, shadow=False)
    f.cyl("steel", 0.0, 0.0, z + 1.5, z + h - 6.0, 2.5, shadow=False)
    f.cyl("steel", 0.0, 0.0, z + 24.0, z + 26.0, 16.0, shadow=False)
    f.cyl(seat, 0.0, 0.0, z + h - 6.0, z + h, 19.0)
    f.box(seat, -20, -16, -14, 14, z + h, z + h + 24.0)


def glass_on(f, lx, ly, z, kind="wine"):
    """A CEO kit glass on a table or bar top (only where the mesh exists: additions have no box stand-in)."""
    key = "glass_" + kind
    if key in KIT:
        f.mesh((), KIT[key], lx, ly, z)
        count("glasses")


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
    f.hcyl("steel", 44, 0.0, z + 22.0, length - 30.0, 2.5)                    # foot rail
    for y in (-hl + 20, 0.0, hl - 20):
        f.box("steel", 30, 44, y - 1.5, y + 1.5, z + 20.5, z + 23.5, shadow=False)
    # back bar against the wall: cabinet, three lit glass shelves, a smoked mirror, bottles
    f.box("black", -185, -130, -hl, hl, z, z + 92)
    f.box(top, -187, -126, -hl - 2, hl + 2, z + 92, z + 96)
    f.box("glass_up", -186, -183, -hl, hl, z + 96, z + 236, shadow=False)
    for k, sz in enumerate((132.0, 172.0, 212.0)):
        f.box("glass", -183, -158, -hl + 10, hl - 10, z + sz, z + sz + 2.0, shadow=False)
        f.box("strip", -183, -181, -hl + 10, hl - 10, z + sz - 1.5, z + sz, shadow=False)
        nb = int((length - 30) / 11.0)
        for i in range(nb):
            if rng.random() < 0.12:
                continue
            y = -hl + 15 + i * 11.0
            hb = rng.uniform(24.0, 31.0)
            dx = rng.uniform(-4, 4)
            bkey = ("bottle_wine", "bottle_gin", "bottle_champagne")[(i + k) % 3]
            if bkey in KIT:                       # a real bottle on the shelf (same draws, same layout)
                f.mesh((), KIT[bkey], -170 + dx, y, z + sz + 2.0, yaw=float((i * 37 + k * 53) % 360))
            else:
                f.cyl("bottle", -170 + dx, y, z + sz + 2.0, z + sz + 2.0 + hb, 3.6, shadow=False)
                f.cyl("bottle", -170, y, z + sz + 2.0 + hb, z + sz + 10.0 + hb, 1.3, shadow=False)
            count("bottles")
    f.box("bmetal", -186, -130, -hl - 4, -hl, z, z + 240)                    # end posts of the back bar
    f.box("bmetal", -186, -130, hl, hl + 4, z, z + 240)
    for j, gy in enumerate((-hl + 55.0, 0.0, hl - 55.0)):                    # a glass set down on the counter
        glass_on(f, 8.0, gy, z + 106.0, "wine" if j % 2 else "rocks")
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
    glass_on(f, 0.0, 16.0, z + 40.0, "rocks")
    glass_on(f, 0.0, -16.0, z + 40.0, "wine")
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
    # the centre is worked out for a lid that rises from the hinge at y -74 toward +y, so the roll must lift +y
    # too (it was -38: the lid leaned back over its hinge and the prop ran through it)
    f.boxc("lacquer", -70.0, -74.0 + 74.0 * math.cos(lid), z + 95.5 + 74.0 * math.sin(lid), 160.0, 148.0, 2.0,
           roll=38.0, shadow=False)
    f.box("lacquer", -62, -60, 39, 41, z + 94.5, z + 94.5 + 113.0 * math.tan(lid) + 0.2, shadow=False)  # lid prop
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
    """Floor-to-ceiling glass wine wall on a wall behind the frame origin (room on +x). The back is a 4 cm panel
    with the shelves in front of it, each bottle resting on its shelf (the old 40 cm solid block buried both)."""
    hw = width / 2.0
    f.box("black", -40, -36, -hw, hw, z, z + 300)
    f.box("bmetal", -40, 2, -hw - 6, -hw, z, z + 304)
    f.box("bmetal", -40, 2, hw, hw + 6, z, z + 304)
    f.box("bmetal", -40, 2, -hw - 6, hw + 6, z + 300, z + 306)
    rows = 14
    cols = int(width / 14.0)
    for r in range(rows):
        lz = z + 20 + r * 19.0
        f.box("stone_lt", -36, -4, -hw + 4, hw - 4, lz - 2.0, lz, shadow=False)       # the shelf
        f.box("strip", -6, -4, -hw + 4, hw - 4, lz - 3.0, lz - 2.0, shadow=False)     # LED under its front edge
        for c in range(cols):
            if rng.random() < 0.1:
                continue
            ly = -hw + (c + 0.5) * width / cols
            f.hcyl("bottle", -21.0, ly, lz + 3.7, 26.0, 3.7, along="x", shadow=False)   # lying on the shelf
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
        glass_on(tf_, -14, 12, z + 76, "wine")
        glass_on(tf_, 14, -12, z + 76, "rocks")
        chair(f.sub(178, y, 180.0), z)
        pendant(f, 108, y, ceil_z, drop=120.0, r=11.0, shade="steel")
        count("booth_tables")


# ------------------------------------------------------------------ the units
VIBES = {
    "cocktail": dict(name="The Lapis Room", sub="COCKTAIL LOUNGE", wall="navy", wains="blackstone", ceil="pnavy",
                     floor="stone_mid", cloth="cnavy", accent="linen", rug="charcoal", top="blackstone",
                     front="stone_lt", feature="fire", awn=None),
    "wine": dict(name="Verdance", sub="WINE BAR", wall="sage", wains="stone_lt", ceil="ceiling", floor="stone_mid",
                 cloth="cgreen", accent="linen", rug="charcoal", top="stone_lt", front="pgreen", feature="wine"),
    "whisky": dict(name="Fennick Whisky Room", sub="WHISKY ROOM", wall="pgreen", wains="black", ceil="black",
                   floor="blackstone", cloth="black", accent="cgreen", rug="cnavy", top="blackstone", front="black",
                   feature="books"),
    "rooftop": dict(name="Altair", sub="ROOFTOP LOUNGE", wall="stone_lt", wains="stone_mid", ceil="ceiling",
                    floor="stone_mid", cloth="linen", accent="cnavy", rug="charcoal", top="blackstone",
                    front="stone_lt", feature="fire", roof_lounge=True),
    "piano": dict(name="Nocturne", sub="PIANO BAR", wall="pnavy", wains="black", ceil="black", floor="stone_mid",
                  cloth="charcoal", accent="cnavy", rug="cnavy", top="blackstone", front="black", feature="piano"),
    "champagne": dict(name="Halcyra", sub="CHAMPAGNE BAR", wall="stone_lt", wains="blackstone", ceil="ceiling",
                      floor="stone", cloth="linen", accent="cgreen", rug="charcoal", top="stone_lt", front="stone_lt",
                      feature="fire"),
    "jazz": dict(name="Blue Lantern", sub="JAZZ LOUNGE", wall="navy", wains="black", ceil="pnavy",
                 floor="stone_mid", cloth="cnavy", accent="charcoal", rug="charcoal", top="blackstone", front="black",
                 feature="stage"),
    "gin": dict(name="Juniper & Slate", sub="GIN BAR", wall="sage", wains="blackstone", ceil="ceiling",
                floor="stone_mid", cloth="cgreen", accent="linen", rug="charcoal", top="blackstone",
                front="stone_mid", feature="fire"),
    "cocktail2": dict(name="Cascade", sub="COCKTAIL LOUNGE", wall="stone_lt", wains="blackstone", ceil="pnavy",
                      floor="stone_mid", cloth="cnavy", accent="linen", rug="cnavy", top="blackstone",
                      front="stone_lt", feature="fire"),
}
OTHERS = {
    "pub1": dict(kind="pub", name="The Wren & Anchor", sub="PUBLIC HOUSE", wall="pgreen", awn="awn_green"),
    "pub2": dict(kind="pub", name="Riverstone Tavern", sub="TAVERN", wall="pnavy", awn="black"),
    "pub3": dict(kind="pub", name="The Silver Heron", sub="PUB", wall="charcoal", awn="awn_green"),
    "coffee1": dict(kind="coffee", name="Lumen Coffee House", sub="COFFEE", wall="stone_lt", awn="awn_cream"),
    "coffee2": dict(kind="coffee", name="Slow Current", sub="COFFEE ROASTERS", wall="sage", awn="black"),
    "coffee3": dict(kind="coffee", name="Morrow Espresso", sub="ESPRESSO BAR", wall="stone_lt", awn="awn_cream"),
    "shop1": dict(kind="shop", name="Atelier Nove", sub="BOUTIQUE", wall="stone_lt", awn="black",
                  plate="plate_rack"),
    "shop2": dict(kind="shop", name="Tidewell Home", sub="HOME", wall="stone_lt", awn="awn_cream",
                  plate="plate_display"),
    "shop3": dict(kind="shop", name="Paperlight Gallery", sub="GALLERY", wall="stone_lt", awn="black",
                  plate="plate_gallery"),
}
# Order round the ring (from the east bridge, counter-clockwise): lounges and the rest alternate.
ORDER = ["cocktail", "coffee1", "wine", "shop1", "pub1", "whisky", "rooftop", "coffee2", "piano", "shop2",
         "champagne", "pub2", "jazz", "coffee3", "gin", "shop3", "cocktail2", "pub3"]


class Unit:
    pass


def plan_units():
    """Split every outer plot arc into units, each with its bay joints, frame, front width and use."""
    units = []
    for (a0, a1) in PLOTS:
        pts = [rp(a0 + (a1 - a0) * i / 40.0, FRONT) for i in range(41)]
        arc = sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(40))
        n = max(1, int(round(arc / UNIT_TARGET)))
        for k in range(n):
            u = Unit()
            u.arc = (a0, a1)
            u.th0 = a0 + (a1 - a0) * k / n
            u.th1 = a0 + (a1 - a0) * (k + 1) / n
            u.last_in_arc = (k == n - 1)
            u.thm = (u.th0 + u.th1) / 2.0
            p0, p1 = rp(u.th0, FRONT), rp(u.th1, FRONT)
            u.wf = math.hypot(p1[0] - p0[0], p1[1] - p0[1])            # front chord
            nb = max(3, int(round(arc / n / BAY_TARGET)))
            u.joints = [u.th0 + (u.th1 - u.th0) * i / nb for i in range(nb + 1)]
            ox, oy = rp(u.thm, FRONT)
            u.f = Fr(ox, oy, nyaw(u.thm) if SIDE > 0 else nyaw(u.thm) + 180.0)
            u.yi = u.wf / 2.0 - 50.0                                    # interior half width at the lining face
            units.append(u)
    for i, u in enumerate(units):
        key = ORDER[i % len(ORDER)]
        u.key = key
        if key in VIBES:
            u.kind = "lounge"
            u.v = VIBES[key]
        else:
            u.v = OTHERS[key]
            u.kind = u.v["kind"]
        u.name = u.v["name"]
        u.rng = random.Random(5600 + i)
        u.idx = i
        nb = len(u.joints) - 1
        mid = nb // 2
        if u.kind == "lounge":
            u.open = {mid - 1, mid} if nb >= 4 else {mid}
        elif u.kind in ("pub", "coffee"):
            u.open = {mid}
        else:
            u.open = set()
        u.door = mid if u.kind == "shop" else None
        u.upset = 110.0 if u.v.get("roof_lounge") else UP_SET   # the rooftop lounge keeps a deep roof deck
        u.floors = 3 if u.v.get("roof_lounge") else (2 + (i % 2) if u.kind == "lounge" else 1 + (i * 7) % 3)
    return units


# ------------------------------------------------------------------ checks (all before anything is built)
def in_site(x, y):
    x0, x1, y0, y1 = DP.RW_SITE
    return x0 <= x <= x1 and y0 <= y <= y1 and y < -9000.0


# Job 55's pieces (wall runs and wall ends at a plot boundary, stair cheeks) are curved meshes: their bounds are boxes
# round a curved piece, so next to a plot they reach well into its first bay in plan, and its walkway is under every
# patio. The box checks look past them; banks_piece_in() traces where job 55 could really stand in the way.
BANKS = "rwb_"


def first_blocker(clear, boxes, margin=5.0, past=()):
    for b in boxes:
        why = clear.blocked_by(*b, margin=margin)
        if why and past and why.startswith(past):
            q = (min(b[0], b[1]), max(b[0], b[1]), min(b[2], b[3]), max(b[2], b[3]), min(b[4], b[5]), max(b[4], b[5]))
            why = next((clear.boxes[i][1] for i in clear._hits(q, margin) if not clear.boxes[i][1].startswith(past)),
                       None)
        if why:
            return why
    return None


def banks_piece_in(th0, th1, o0, o1, z_top, z_bot):
    """Label of a piece of job 55 (rw_banks) that a grid of downward traces over th0..th1 x o0..o1 meets between z_top
    and z_bot, else None. Everything else is traced past (the box checks see to it)."""
    met = []

    def banks(a):
        if a.get_actor_label().startswith(BANKS):
            met.append(a.get_actor_label())
            return True
        return False

    n_th = max(2, int(math.ceil((th1 - th0) / 0.5)) + 1)
    n_o = max(2, int(math.ceil(abs(o1 - o0) / 60.0)) + 1)
    for i in range(n_th):
        th = th0 + (th1 - th0) * i / (n_th - 1)
        for j in range(n_o):
            x, y = rp(th, o0 + (o1 - o0) * j / (n_o - 1))
            if _trace_z(x, y, z_top, z_bot, banks) is not None:
                return met[-1]
    return None


DIG_TOL = 30.0           # the landscape under a room may sit at most this far over the shop floor top
_WORLD = []


def _trace_z(x, y, top, bottom, keep):
    """z of the first trace hit between `top` and `bottom` whose actor keep(actor) accepts; the others are traced past.
    None when nothing accepted is there."""
    if not _WORLD:
        _WORLD.append(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world())
    ignore = []
    for _ in range(16):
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
        if a is not None and not keep(a):
            ignore.append(a)
            continue
        return t[5].z
    return None


def _not_hlod(a):
    return "HLOD" not in a.get_class().get_name() and "HLOD" not in a.get_actor_label()


def _is_landscape(a):
    return a.get_class().get_name().startswith("Landscape")


def land_z(x, y, top, bottom):
    """Top of whatever is solid at x, y between top and bottom, the landscape included (only World Partition's HLOD
    stand-ins are traced past). city_clear's ground() traces past Landscape actors, so on landscape-only ground (job
    54's lowered walkway before job 55 paves it, a street with no ground plane) it finds nothing."""
    return _trace_z(x, y, top, bottom, _not_hlod)


def landscape_z(x, y, top, bottom):
    """Height of the landscape alone at x, y between top and bottom: everything else (job 54's street planes over the
    bank, paving, props) is traced past. None when no landscape is there."""
    return _trace_z(x, y, top, bottom, _is_landscape)


def traced_ground(clear, x, y, want, tol):
    """Ground at x, y: city_clear's ground() when it finds something within tol of want (it also sees past leaves
    and other tall obstacles), else land_z, which counts the landscape it skips."""
    g = clear.ground(x, y)
    if g is not None and abs(g - want) <= tol:
        return g
    return land_z(x, y, G + 300.0, want - 500.0)


def footprint_points(u, xb):
    """Plan points over the room's footprint (local x 0..xb, the lining faces at +-yi): the four corners, 40-60 cm
    in, and the middle."""
    return [u.f.w(lx, ly) for lx in (60.0, xb - 40.0) for ly in (-u.yi + 40.0, u.yi - 40.0)] + [u.f.w(xb / 2.0, 0.0)]


def check_unit(clear, u):
    """Fills u.ok, u.patio_ok, u.upper_ok and u.zb (upper floors' base). Logs every refusal. The room needs the
    landscape under its footprint dug down to the walkway (job 54 lowers only the river and the walkways; the PC digs
    the outer plots, see the header), so a unit whose footprint isn't dug is skipped."""
    u.ok = u.patio_ok = u.upper_ok = False
    u.zb = None
    tag = f"unit {u.idx} {u.name} ({u.th0:.1f}..{u.th1:.1f} deg)"
    corners = [rp(t, o) for t in (u.th0, u.th1) for o in (off(-PATIO_D), off(BACK - FRONT))]
    if not all(in_site(x, y) for x, y in corners):
        log(f"skip {tag}: outside RW_SITE")
        return
    wx, wy = rp(u.thm, off(-200.0))
    gw = traced_ground(clear, wx, wy, WALK_Z, 60.0)      # job 54's lowered landscape, or job 55's walkway on it
    if gw is None or abs(gw - WALK_Z) > 60.0:
        log(f"skip {tag}: walkway in front traces at {gw if gw is None else round(gw)} (want about {WALK_Z:.0f}): "
            f"the river isn't carved here yet (job 54)")
        return
    # city_clear skips the landscape (as an obstacle and in ground()), so a room inside undug ground would pass every
    # box check: trace the landscape alone over its footprint (job 54's street planes stay over it as the street).
    # From over the street down to below the walkway it must sit at or under the shop floor + DIG_TOL; no landscape
    # at all counts as not dug too (the trace can't tell a hole from ground it didn't load).
    xb = XB_LOUNGE if u.kind == "lounge" else (XB_SHALLOW if u.kind in ("pub", "coffee") else XB_SHOP)
    gs = [landscape_z(x, y, G + 300.0, WALK_Z - 500.0) for x, y in footprint_points(u, xb)]
    if any(g is None or g > FZ + DIG_TOL for g in gs):
        log(f"rw_lounges: unit {u.idx} footprint not excavated, skipped ({u.name}, {u.th0:.1f}..{u.th1:.1f} deg, "
            f"offsets {FRONT:.0f}..{off(xb + 15.0):.0f}: landscape traces at "
            + ", ".join("nothing" if g is None else f"{g:.0f}" for g in gs)
            + f"; want {FZ + DIG_TOL:.0f} or lower)")
        return
    bx, by = rp(u.thm, off(1100.0))
    gb = traced_ground(clear, bx, by, G, 80.0)
    if gb is None or abs(gb - G) > 80.0:
        log(f"skip {tag}: bank behind traces at {gb if gb is None else round(gb)} (want about {G:.0f}): nothing "
            f"covers the room at street level? (on a dug plot, keep job 54's street plane over it)")
        return
    front = ring_aabbs(u.th0, u.th1, off(0.0), off(80.0), FZ + 20.0, CORN0)
    why = first_blocker(clear, front, past=(BANKS,))
    if why:
        log(f"skip {tag}: shopfront line blocked by {why}")
        return
    why = banks_piece_in(u.th0 + 0.3, u.th1 - 0.3, off(0.0), off(80.0), CORN0, FZ + 20.0)
    if why:
        log(f"WARNING {tag}: the banks job's wall ({why}) already stands across this shopfront; the front is built on "
            f"the same line, so they overlap. PC: hide that wall span, or rerun rw_banks after rw_lounges so it leaves "
            f"the fronts open.")
        u.wall_warning = True
    u.xb = xb
    body = u.f.aabbs(90.0, xb + 15.0, -u.yi - 15.0, u.yi + 15.0, FZ + 20.0, CEIL - 10.0)
    why = first_blocker(clear, body)
    if why:
        log(f"skip {tag}: room blocked by {why}")
        return
    u.ok = True
    patio = ring_aabbs(u.th0 + 0.5, u.th1 - 0.5, off(-PATIO_D), off(-5.0), PZ + 15.0, FZ + 320.0)
    why = (first_blocker(clear, patio, past=(BANKS,))
           or banks_piece_in(u.th0 + 0.5, u.th1 - 0.5, off(-PATIO_D), off(-5.0), FZ + 320.0, PZ + 15.0))
    if why:
        log(f"no patio for {tag}: blocked by {why}")
    else:
        u.patio_ok = True
    # upper floors: street ground under the footprint, flat enough, clear
    hw = u.wf / 2.0 - 110.0
    hs = []
    for lx in (UP_X0, (UP_X0 + UP_X1) / 2.0, UP_X1):
        for ly in (-hw, 0.0, hw):
            x, y = u.f.w(lx, ly)
            hs.append(traced_ground(clear, x, y, G, 80.0))
    if any(h is None for h in hs):
        log(f"no upper floors for {tag}: no ground under part of the footprint")
        return
    if max(hs) - min(hs) > SLOPE_UP or abs(max(hs) - G) > 80.0:
        log(f"no upper floors for {tag}: street ground {min(hs):.0f}..{max(hs):.0f}")
        return
    zb = max(hs) + 3.0
    top = zb + 420.0 + 380.0 * (u.floors - 1) + 400.0
    why = first_blocker(clear, u.f.aabbs(UP_X0 - 30.0, UP_X1 + 160.0, -hw - 20.0, hw + 20.0, zb + 20.0, top))
    if why:
        log(f"no upper floors for {tag}: blocked by {why}")
        return
    u.upper_ok = True
    u.zb = zb
    u.zmin = min(hs)


# ------------------------------------------------------------------ the arcade front
def pier(th, mk="stone"):
    """Stone pier centred on a joint of the ring, its face on the shopfront line; base, sconce."""
    x, y = rp(th, off(PIER_D / 2.0))
    yaw = nyaw(th) + 90.0
    B.box(mk, x, y, (FZ - 3.0 + ZE0) / 2.0, PIER_W, PIER_D, ZE0 - FZ + 3.0, yaw)
    bx, by = rp(th, off(PIER_D / 2.0 - 4.5))                # plinth: proud at the front, short of the pier's back,
    # its foot 0.5 cm over job 55's walkway paving, which its front stands on
    B.box("blackstone", bx, by, (WALK55 + 0.5 + FZ + 35.0) / 2.0, PIER_W + 10.0, PIER_D + 3.0, FZ + 34.5 - WALK55, yaw)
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
    # threshold and the soffit band behind the glass (closes the curved front against the straight room). The tile's
    # straight front dips up to 3 cm over the wall line mid-bay, onto job 55's walkway paving: its foot stays 0.5 cm
    # over that paving (WALK55)
    ring_box("blackstone", th0, th1, off(0.0), off(GLASS_O + 40.0), WALK55 + 0.5 + lift / 2, FZ + 0.6 + lift / 2,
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


# ------------------------------------------------------------------ rooms
def room_shell(u, xb, wall, ceil_m, floor_m, wains=None):
    """Floor, ceiling and straight lining walls of a room in the unit frame (x 0 at the shopfront line)."""
    f, yi = u.f, u.yi
    f.box(floor_m, 0.0, xb + 15.0, -yi - 15.0, yi + 15.0, FZ - 20.0, FZ, shadow=False)
    f.box(ceil_m, 20.0, xb + 15.0, -yi - 15.0, yi + 15.0, CEIL, CEIL + 25.0, shadow=False)
    # the side linings start at the glass line at the unit's ends (the front is curved, the room straight), so they
    # meet the end piers with no slit
    xs = min(f.local(*rp(t, off(GLASS_O + 3.0)))[0] for t in (u.th0, u.th1))
    for sgn in (-1.0, 1.0):
        f.box(wall, xs, xb + 15.0, sgn * yi, sgn * (yi + 15.0), FZ, CEIL)
    f.box(wall, xb, xb + 15.0, -yi, yi, FZ, CEIL)
    if wains:
        for sgn in (-1.0, 1.0):
            f.box(wains, 60.0, xb, sgn * (yi - 2.0), sgn * yi, FZ, FZ + 105.0, shadow=False)
            f.box(wains, 60.0, xb, sgn * (yi - 3.0), sgn * yi, FZ + 105.0, FZ + 108.0, shadow=False)
        f.box(wains, xb - 2.0, xb, -yi + 2.0, yi - 2.0, FZ, FZ + 105.0, shadow=False)
        f.box(wains, xb - 3.0, xb, -yi + 3.0, yi - 3.0, FZ + 105.0, FZ + 108.0, shadow=False)
    for sgn in (-1.0, 1.0):                                  # cove light along the side walls and the back
        f.box("strip", 60.0, xb - 4.0, sgn * (yi - 4.0), sgn * (yi - 1.0), CEIL - 14.0, CEIL - 12.0, shadow=False)
    f.box("strip", xb - 4.0, xb - 1.0, -yi + 4.0, yi - 4.0, CEIL - 14.0, CEIL - 12.0, shadow=False)


def lounge(u):
    f, v, yi, rng = u.f, u.v, u.yi, u.rng
    z = FZ
    XB = XB_LOUNGE
    room_shell(u, XB, v["wall"], v["ceil"], v["floor"], v["wains"])
    # bar along the -y wall
    blen = min(720.0, XB - 380.0 - 260.0)
    bar(f.sub(380.0 + blen / 2.0, -yi + 185.0, 90.0), z, blen, v["top"], v["front"], CEIL, rng)
    plant(f, 380.0 + blen + 90.0, -yi + 60.0, z, rng, h=180.0)
    # the pair used to sit at +190/+300 with the side table at +245, cutting 11 cm into both chairs' arms:
    # 20 cm further apart each, so the table stands clear between them
    armchair(f.sub(380.0 + blen + 170.0, -yi + 70.0, 90.0), z, v["accent"])
    armchair(f.sub(380.0 + blen + 320.0, -yi + 70.0, 90.0), z, v["accent"])
    f.sub(380.0 + blen + 245.0, -yi + 75.0).cyl("blackstone", 0.0, 0.0, z, z + 50.0, 22.0)
    # booths along the +y wall when the room is wide enough
    has_booths = yi >= 780.0
    if has_booths:
        banquette(f.sub(810.0, yi, -90.0), z, 960.0, v["cloth"], rng, CEIL)
        for lx in (380.0, 560.0, 740.0, 920.0, 1100.0, 1280.0):
            f.box("glass_up", lx - 60.0, lx + 60.0, yi - 2.5, yi - 1.0, z + 135.0, z + 225.0, shadow=False)   # mirrors
            f.box("bmetal", lx - 63.0, lx + 63.0, yi - 2.0, yi - 0.5, z + 132.0, z + 228.0, shadow=False)
    ym0 = -yi + 330.0
    ym1 = yi - (235.0 if has_booths else 70.0)
    ym = (ym0 + ym1) / 2.0
    wm = ym1 - ym0
    feat = v["feature"]
    # the back wall feature
    # each wall feature is drawn in a frame whose origin is its front face's back plane (it stands in the room,
    # in front of the back lining at XB)
    if feat == "stage":
        stage(f.sub(XB - 3.0, ym, 180.0), z, min(640.0, wm), CEIL)
        f.light(f"stage_{u.idx}", XB - 180.0, ym, CEIL - 40.0, 44.0, 520.0, (255, 170, 110))
    elif feat == "wine":
        wine_wall(f.sub(XB - 40.0, ym, 180.0), z, min(760.0, wm - 40.0), rng)
    else:
        fireplace(f.sub(XB - 60.0, ym, 180.0), z, CEIL, "stone_lt" if v["wall"] != "stone_lt" else "stone_mid")
        f.light(f"fire_{u.idx}", XB - 170.0, ym, z + 60.0, 18.0, 380.0, (255, 140, 70))
        if feat == "books":
            for sgn in (-1.0, 1.0):
                bw = min(260.0, wm / 2.0 - 175.0)
                if bw > 80.0:
                    bookcase(f.sub(XB - 35.0, ym + sgn * (150.0 + 12.0 + bw / 2.0), 180.0), z, bw, rng)
    # fireside / stage-side / tasting group in front of the feature
    if feat == "stage":
        for gy in ([ym] if wm < 900 else [ym - wm / 4.0, ym + wm / 4.0]):
            side_group(f, XB - 620.0, gy, z, v)
    elif feat == "wine":
        tl = min(420.0, wm - 160.0)
        tt = f.sub(XB - 360.0, ym)
        tt.box(v["top"], -55, 55, -tl / 2, tl / 2, z + 72, z + 76)
        tt.box("bmetal", -40, 40, -tl / 2 + 30, tl / 2 - 30, z, z + 72, shadow=False)
        nchair = int(tl / 70.0)
        for i in range(nchair):
            cy = -tl / 2 + (i + 0.5) * tl / nchair
            chair(tt.sub(-85.0, cy, 0.0), z, seat=v["cloth"])
            chair(tt.sub(85.0, cy, 180.0), z, seat=v["cloth"])
            glass_on(tt, 0.0, cy, z + 76.0, "wine" if i % 2 else "rocks")
        for i in range(3):
            pendant(tt, 0.0, -tl / 3 + i * tl / 3, CEIL, drop=110.0, r=15.0, shade="steel")
    else:
        side_group(f, XB - 500.0, ym, z, v)
    # front-of-room seating groups (or the piano)
    ys = [ym] if wm < 900.0 else ([ym - wm / 4.0, ym + wm / 4.0] if wm < 1400.0 else
                                  [ym - wm / 3.0, ym, ym + wm / 3.0])
    for i, gy in enumerate(ys):
        if feat == "piano" and i == 0:
            grand_piano(f.sub(640.0, gy, 180.0), z)
            f.light(f"piano_{u.idx}", 640.0, gy, CEIL - 50.0, 28.0, 420.0)
            continue
        seating_group(f.sub(620.0, gy), z, v["cloth"], v["accent"], v["rug"], rng, facing=-1.0)
    # window seats on the +y side of the entrance, host stand, plants
    wy = yi - 260.0
    for sgn in (-1.0, 1.0):
        armchair(f.sub(200.0, wy + sgn * 58.0, 180.0), z, v["accent"])
    # the side table stood 13 cm inside the window-seat armchairs' arms (their arms reach x 243); 22 cm in
    f.sub(272.0, wy).cyl("blackstone", 0.0, 0.0, z, z + 48.0, 20.0)
    hs = f.sub(220.0, -yi + 200.0, 180.0)
    hs.box("black", -22, 22, -35, 35, z, z + 112)
    hs.box(v["top"], -25, 25, -38, 38, z + 112, z + 116)
    for sgn in (-1.0, 1.0):
        plant(f, 100.0, sgn * (yi - 50.0), z, rng, h=200.0, r=30.0)
    if has_booths:
        plant(f, XB - 70.0, yi - 70.0, z, rng, h=210.0, r=30.0)
    # warm low light
    f.light(f"l_{u.idx}_a", 330.0, ym, CEIL - 45.0, 24.0, 700.0)
    f.light(f"l_{u.idx}_b", 380.0 + blen / 2.0, -yi + 200.0, CEIL - 45.0, 32.0, 620.0)
    f.light(f"l_{u.idx}_c", 760.0, ym, CEIL - 45.0, 28.0, 760.0)
    f.light(f"l_{u.idx}_d", 1150.0, ym, CEIL - 45.0, 24.0, 700.0)
    if has_booths:
        f.light(f"l_{u.idx}_e", 810.0, yi - 120.0, CEIL - 50.0, 20.0, 560.0)
    count("walk_in_lounges")


def shallow_room(u):
    """Pub or coffee shop: a real, shallow walk-in room (counter, tables, a lit back wall)."""
    f, v, yi, rng = u.f, u.v, u.yi, u.rng
    z = FZ
    XB = XB_SHALLOW
    room_shell(u, XB, v["wall"], "ceiling" if v["kind"] == "coffee" else "pnavy", "stone_mid",
               "blackstone" if v["kind"] == "pub" else None)
    plate = "plate_bar" if v["kind"] == "pub" else "plate_cafe"
    pw = min(560.0, 2 * yi - 200.0)
    f.box("bmetal", XB - 6.0, XB, -pw / 2 - 6.0, pw / 2 + 6.0, z + 84.0, z + 326.0, shadow=False)
    f.box(plate, XB - 7.0, XB - 1.0, -pw / 2, pw / 2, z + 90.0, z + 320.0, shadow=False)
    cl = min(520.0, 2 * yi - 280.0)
    c = f.sub(560.0, 0.0, 180.0)                                  # counter faces the front (-x of the unit)
    c.box("black", -32, 26, -cl / 2, cl / 2, z, z + 8)
    c.box("stone_lt" if v["kind"] == "coffee" else "pgreen", -35, 28, -cl / 2, cl / 2, z + 8, z + 101)
    c.box("blackstone" if v["kind"] == "pub" else "stone_lt", -40, 36, -cl / 2 - 3, cl / 2 + 3, z + 101, z + 106)
    c.box("strip", 31.5, 32.5, -cl / 2 + 10, cl / 2 - 10, z + 99, z + 100.5, shadow=False)
    if v["kind"] == "pub":
        k = int((cl - 40) / 62.0)
        for i in range(k):
            stool(c.sub(82.0, -cl / 2 + 20 + (i + 0.5) * (cl - 40) / k, 180.0), z)
        for i in range(6):                                        # beer taps
            ty = -90.0 + i * 36.0
            c.cyl("steel", -10.0, ty, z + 106.0, z + 140.0, 2.2, shadow=False)
            c.box("black", -14.0, -6.0, ty - 3.0, ty + 3.0, z + 132.0, z + 146.0, shadow=False)
    else:
        if unreal.EditorAssetLibrary.does_asset_exist(PASTRY):
            c.mesh(None, PASTRY, 0.0, cl / 2 - 80.0, z + 106.0, yaw=180.0)
        if unreal.EditorAssetLibrary.does_asset_exist(ESPRESSO):
            c.mesh(None, ESPRESSO, -10.0, -cl / 2 + 70.0, z + 106.0, yaw=180.0)
    for i in range(4):
        pendant(c, 0.0, -cl / 2 + (i + 0.5) * cl / 4, CEIL, drop=100.0, r=14.0,
                shade="steel" if v["kind"] == "coffee" else "bmetal")
    # tables in front of the counter
    nt = max(2, int((2 * yi - 160.0) / 260.0))
    for i in range(nt):
        ty = -yi + 80.0 + (i + 0.5) * (2 * yi - 160.0) / nt
        tt = f.sub(270.0, ty)
        h = 104.0 if v["kind"] == "pub" else 74.0
        tt.cyl("blackstone" if v["kind"] == "pub" else "stone_lt", 0.0, 0.0, z + h - 4.0, z + h, 34.0)
        tt.cyl("bmetal", 0.0, 0.0, z, z + h - 4.0, 3.5, shadow=False)
        tt.cyl("bmetal", 0.0, 0.0, z, z + 2.0, 24.0, shadow=False)
        for sgn in (-1.0, 1.0):
            if v["kind"] == "pub":
                stool(tt.sub(0.0, sgn * 62.0, -sgn * 90.0), z)
            else:
                chair(tt.sub(0.0, sgn * 58.0, -sgn * 90.0), z, seat="charcoal")
        glass_on(tt, 10.0, 0.0, z + h, "rocks" if v["kind"] == "pub" else "wine")
    for sgn in (-1.0, 1.0):
        plant(f, XB - 60.0, sgn * (yi - 55.0), z, rng, h=170.0)
    f.light(f"l_{u.idx}_a", 300.0, 0.0, CEIL - 45.0, 28.0, 650.0)
    f.light(f"l_{u.idx}_b", 600.0, 0.0, CEIL - 45.0, 24.0, 520.0)
    count(v["kind"])


def shop_room(u):
    """Small shop behind closed glass: a lit display back wall, plinths and a rail or tables."""
    f, v, yi, rng = u.f, u.v, u.yi, u.rng
    z = FZ
    XB = XB_SHOP
    room_shell(u, XB, v["wall"], "ceiling", "stone", None)
    pw = 2 * yi - 120.0
    f.box(v["plate"], XB - 6.0, XB - 1.0, -pw / 2, pw / 2, z + 40.0, z + 330.0, shadow=False)
    f.box("bmetal", XB - 5.0, XB, -pw / 2 - 5.0, pw / 2 + 5.0, z + 34.0, z + 40.0, shadow=False)
    n = max(2, int(pw / 300.0))
    for i in range(n):
        py = -pw / 2 + (i + 0.5) * pw / n
        pl = f.sub(330.0, py)
        h = rng.choice((60.0, 85.0, 110.0))
        pl.box("stone_lt", -40, 40, -40, 40, z, z + h)
        pl.box("blackstone", -42, 42, -42, 42, z + h, z + h + 3.0)
        if v["plate"] == "plate_rack":
            pl.box(rng.choice(("cnavy", "linen", "charcoal")), -12, 12, -20, 20, z + h + 3.0, z + h + 9.0, shadow=False)
        elif v["plate"] == "plate_display":
            pl.cyl(rng.choice(("linen", "black", "ivory")), 0.0, 0.0, z + h + 3.0, z + h + 34.0, 11.0, shadow=False)
        else:
            pl.box("linen", -2, 2, -30, 30, z + h + 3.0, z + h + 63.0, shadow=False)
    if v["plate"] == "plate_rack":
        rr = f.sub(520.0, 0.0)
        rr.hcyl("steel", 0.0, 0.0, z + 165.0, min(600.0, pw - 100.0), 1.6)
        for sgn in (-1.0, 1.0):
            rr.cyl("steel", 0.0, sgn * min(300.0, pw / 2 - 50.0), z, z + 165.0, 1.6, shadow=False)
        for i in range(14):
            gy = -min(280.0, pw / 2 - 70.0) + i * min(560.0, pw - 140.0) / 13.0
            rr.box(rng.choice(("cnavy", "linen", "charcoal", "cgreen")), -24, 24, gy - 1.5, gy + 1.5,
                   z + 70.0, z + 160.0, shadow=False)
    for i in range(3):
        f.box("strip", 180.0 + i * 160.0, 183.0 + i * 160.0, -yi + 30.0, yi - 30.0, CEIL - 2.0, CEIL - 0.5,
              shadow=False)
    f.light(f"l_{u.idx}_a", 330.0, 0.0, CEIL - 45.0, 36.0, 600.0, (255, 220, 185))
    count("shops")


# ------------------------------------------------------------------ patios
def patio(u):
    v, rng = u.v, u.rng
    a, b = u.th0 + 0.5, u.th1 - 0.5
    # on job 55's walkway paving (WALK55), 0.5 cm clear of it
    ring_slab("stone_lt", a, b, off(-PATIO_D), off(0.0), PZ, PZ - WALK55 - 0.5, do=PATIO_D + 1.0)
    ring_run("blackstone", a, b, 1.5, off(-PATIO_D - 2.0), off(-PATIO_D + 12.0), WALK55 + 0.5, PZ + 1.5)  # edge band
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
        elif u.kind == "pub":
            g = f.sub(cx, by)
            g.cyl("blackstone", 0.0, 0.0, PZ + 100.0, PZ + 104.0, 36.0)
            g.cyl("bmetal", 0.0, 0.0, PZ, PZ + 100.0, 3.5, shadow=False)
            g.cyl("bmetal", 0.0, 0.0, PZ, PZ + 2.0, 26.0, shadow=False)
            for sgn in (-1.0, 1.0):
                stool(g.sub(0.0, sgn * 62.0, -sgn * 90.0), PZ)
        elif u.kind == "coffee":
            for dy in (-95.0, 95.0):                         # two bistro tables, a chair either side
                g = f.sub(cx, by + dy)
                g.cyl("stone_lt", 0.0, 0.0, PZ + 70.0, PZ + 73.0, 30.0)
                g.cyl("bmetal", 0.0, 0.0, PZ, PZ + 70.0, 2.8, shadow=False)
                g.cyl("bmetal", 0.0, 0.0, PZ, PZ + 2.0, 22.0, shadow=False)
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
        prev = None
        for j in range(n + 1):
            t = j / float(n)
            sag = 28.0 * 4.0 * t * (1.0 - t)
            p = (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, top - 10.0 - sag)
            f.sph("bulb", p[0], p[1], p[2], 3.2, 3.2, 4.2, shadow=False)
            count("bulbs")
            if prev is not None:
                f.wire(prev[0], prev[1], prev[2], p[0], p[1], p[2])
            prev = p
        mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        prev = (mx, my, top - 10.0)
        for j in range(1, 9):
            t = j / 8.0
            sag = 22.0 * 4.0 * t * (1.0 - t)
            # the run used to stop 8% short of the facade (t * 0.92); it now reaches the wall at x 40
            p = (mx + (40.0 - mx) * t, my, top - 10.0 - sag)
            f.sph("bulb", p[0], p[1], p[2], 3.2, 3.2, 4.2, shadow=False)
            count("bulbs")
            f.wire(prev[0], prev[1], prev[2], p[0], p[1], p[2])
            prev = p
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


# ------------------------------------------------------------------ upper floors
def upper_floors(u):
    f, rng = u.f, u.rng
    hw = u.wf / 2.0 - 110.0
    zb = u.zb
    st = u.upset
    f.box("stone_mid", UP_X0 - 8.0, UP_X1 + 8.0, -hw - 8.0, hw + 8.0, u.zmin - 30.0, zb, shadow=False)   # plinth
    heights = [420.0] + [380.0] * (u.floors - 1)
    z0 = zb
    panel = "panel_dine" if u.kind in ("lounge", "pub") else "panel_up"
    x_top = UP_X0 + st * (len(heights) - 1)
    f.box("stone_mid", x_top + 35.0, UP_X1 - 20.0, -hw + 20.0, hw - 20.0, zb, zb + sum(heights))   # the core
    for k, h in enumerate(heights):
        x0 = UP_X0 + st * k
        z1 = z0 + h
        if x0 < x_top:                                      # the stepped front of the lower floors
            f.box("stone_mid", x0 + 35.0, x_top + 35.0, -hw + 20.0, hw - 20.0, z0, z1)
        nbay = max(2, int(round(2 * hw / 260.0)))
        for i in range(nbay + 1):                           # front piers
            py = -hw + 2 * hw * i / nbay
            f.box("stone_lt", x0, x0 + 36.0, py - 25.0, py + 25.0, z0, z1 - 60.0)
        for i in range(nbay):                               # glazed bays: lit pane, glass sheet, mullion, transom
            pa = -hw + 2 * hw * i / nbay + 25.0
            pb = -hw + 2 * hw * (i + 1) / nbay - 25.0
            f.box(panel, x0 + 30.0, x0 + 32.0, pa, pb, z0 + 30.0, z1 - 70.0, shadow=False)      # lit pane
            f.box("glass", x0 + 24.0, x0 + 26.5, pa, pb, z0 + 30.0, z1 - 70.0, shadow=False)     # glazing sheet
            f.box("bmetal", x0 + 26.5, x0 + 29.5, (pa + pb) / 2 - 2.5, (pa + pb) / 2 + 2.5, z0 + 30.0, z1 - 70.0,
                  shadow=False)
            f.box("bmetal", x0 + 26.5, x0 + 29.5, pa, pb, z1 - 112.0, z1 - 108.0, shadow=False)
            f.box("bmetal", x0 + 24.0, x0 + 32.0, pa, pb, z0 + 24.0, z0 + 30.0, shadow=False)
        f.box("stone_lt", x0 - 5.0, x0 + 36.0, -hw - 5.0, hw + 5.0, z1 - 60.0, z1)            # floor band
        if k == 0:
            f.box("blackstone", x0 - 2.0, x0 + 36.0, -hw - 2.0, hw + 2.0, z0, z0 + 24.0, shadow=False)
        for sgn in (-1.0, 1.0):                             # side windows
            nside = int((UP_X1 - x0 - 120.0) / 300.0)
            for j in range(nside):
                sx = x0 + 150.0 + j * 300.0
                f.box(panel, sx - 60.0, sx + 60.0, sgn * (hw - 20.0), sgn * (hw - 17.0), z0 + 60.0, z1 - 90.0,
                      shadow=False)
                # the frame's back used to be exactly coplanar with the pane's (both hw - 20, facing the room):
                # 0.5 cm deeper, inside the core, so no two faces share a plane
                f.box("bmetal", sx - 64.0, sx + 64.0, sgn * (hw - 20.5), sgn * (hw - 18.5), z0 + 56.0, z1 - 86.0,
                      shadow=False)
        nback = max(2, int((2 * hw - 200.0) / 260.0))      # street side windows
        for j in range(nback):
            by = -hw + 100.0 + (j + 0.5) * (2 * hw - 200.0) / nback
            if k == 0 and abs(by) < 160.0:
                continue
            f.box(panel, UP_X1 - 20.0, UP_X1 - 17.0, by - 85.0, by + 85.0, z0 + 50.0, z1 - 90.0, shadow=False)
            f.box("bmetal", UP_X1 - 20.0, UP_X1 - 18.0, by - 89.0, by + 89.0, z0 + 46.0, z1 - 86.0, shadow=False)
        if k < len(heights) - 1:
            terrace(u, f, x0, x0 + st, hw, z1, rng)
        z0 = z1
    roof_deck(u, f, x_top, hw, z0, rng)
    # the street entrance: glass doors, a black canopy, the name
    f.box("glass", UP_X1 - 19.0, UP_X1 - 17.0, -110.0, 110.0, zb, zb + 290.0, shadow=False)
    f.box("bmetal", UP_X1 - 20.0, UP_X1 - 15.0, -116.0, 116.0, zb + 290.0, zb + 298.0, shadow=False)
    for py in (-113.0, 0.0, 113.0):
        f.box("bmetal", UP_X1 - 20.0, UP_X1 - 15.0, py - 3.0, py + 3.0, zb, zb + 290.0, shadow=False)
    f.box("bmetal", UP_X1 - 20.0, UP_X1 + 150.0, -180.0, 180.0, zb + 330.0, zb + 346.0)
    f.box("strip", UP_X1 + 20.0, UP_X1 + 140.0, -170.0, 170.0, zb + 328.5, zb + 330.0, shadow=False)
    sx, sy = f.w(UP_X1 + 151.0, 0.0)
    text_at(f"street_{u.idx}", u.name, sx, sy, zb + 338.0, f.yaw, 13.0)
    count("upper_buildings")
    count("upper_floors", len(heights))


def balustrade(f, x0, x1, y0, y1, z, along="y"):
    """A frameless glass balustrade 1.08 m high with a steel cap rail."""
    if along == "y":
        f.box("glass", x0, x1, y0, y1, z, z + 104.0, shadow=False)
        f.hcyl("steel", (x0 + x1) / 2.0, (y0 + y1) / 2.0, z + 106.0, abs(y1 - y0), 2.4, along="y")
    else:
        f.box("glass", x0, x1, y0, y1, z, z + 104.0, shadow=False)
        f.hcyl("steel", (x0 + x1) / 2.0, (y0 + y1) / 2.0, z + 106.0, abs(x1 - x0), 2.4, along="x")


def string_lights(f, ax, ay, bx, by, z, sag=30.0, n=12):
    """A swag of bulbs on a real wire from (ax, ay) to (bx, by) at z."""
    prev = None
    for j in range(n + 1):
        t = j / float(n)
        s = sag * 4.0 * t * (1.0 - t)
        p = (ax + (bx - ax) * t, ay + (by - ay) * t, z - s)
        f.sph("bulb", p[0], p[1], p[2], 3.2, 3.2, 4.2, shadow=False)
        count("bulbs")
        if prev is not None:
            f.wire(prev[0], prev[1], prev[2], p[0], p[1], p[2])
        prev = p


def terrace(u, f, x0, x1, hw, z, rng):
    """Terrace on the roof of the floor below a setback: pavers, a glass balustrade, planters, seats, lights."""
    f.box("stone_lt", x0 - 4.0, x1 + 2.0, -hw - 4.0, hw + 4.0, z - 6.0, z + 3.0, shadow=False)
    balustrade(f, x0 + 2.0, x0 + 4.0, -hw + 6.0, hw - 6.0, z + 3.0)
    for sgn in (-1.0, 1.0):
        balustrade(f, x0 + 4.0, x1, sgn * (hw - 6.0) - 1.0, sgn * (hw - 6.0) + 1.0, z + 3.0, along="x")
        planter_box(f, x0 + 40.0, sgn * (hw - 90.0), z + 3.0, 120.0, 40.0, rng)
    for i, py in enumerate((-hw * 0.35, hw * 0.35)):
        g = f.sub(x0 + 120.0, py)
        g.cyl("stone_lt", 0.0, 0.0, z + 3.0 + 70.0, z + 3.0 + 73.0, 30.0)
        g.cyl("bmetal", 0.0, 0.0, z + 3.0, z + 73.0, 2.8, shadow=False)
        for sgn in (-1.0, 1.0):
            chair(g.sub(0.0, sgn * 55.0, -sgn * 90.0), z + 3.0)
    for sgn in (-1.0, 1.0):
        f.cyl("bmetal", x0 + 18.0, sgn * (hw - 18.0), z + 3.0, z + 250.0, 2.5, shadow=False)
    string_lights(f, x0 + 18.0, -hw + 18.0, x0 + 18.0, hw - 18.0, z + 246.0, sag=34.0,
                  n=max(8, int(2 * hw / 50.0)))


def roof_deck(u, f, x0, hw, z, rng):
    """The roof deck: pavers, glass balustrade, a solid parapet on the street side, lounge seating, planters with
    palms, string lights; the rooftop lounge also gets a bar and its sign over the river."""
    x1 = UP_X1
    f.box("stone_lt", x0 - 4.0, x1 + 4.0, -hw - 4.0, hw + 4.0, z, z + 12.0, shadow=False)
    zt = z + 12.0
    balustrade(f, x0 + 2.0, x0 + 4.0, -hw + 6.0, hw - 6.0, zt)
    for sgn in (-1.0, 1.0):
        balustrade(f, x0 + 4.0, x1 - 30.0, sgn * (hw - 6.0) - 1.0, sgn * (hw - 6.0) + 1.0, zt, along="x")
    f.box("stone_lt", x1 - 30.0, x1 + 4.0, -hw - 4.0, hw + 4.0, zt, zt + 110.0)
    f.box("stone_mid", x1 - 34.0, x1 + 8.0, -hw - 8.0, hw + 8.0, zt + 110.0, zt + 118.0)
    depth = x1 - 30.0 - x0
    roof_lounge = bool(u.v.get("roof_lounge"))
    if roof_lounge and depth > 450.0 and hw > 600.0:
        xm = x0 + depth / 2.0
        bl = min(420.0, depth - 230.0)                       # clear of the corner palm planter
        bar(f.sub(xm, -hw + 215.0, 90.0), zt, bl, "blackstone", "stone_lt", zt + 330.0, rng)   # along the -y side
        ya, yb = -hw + 345.0, hw - 80.0
        ng = max(1, int((yb - ya) / 380.0))
        for i in range(ng):
            seating_group(f.sub(xm, ya + (i + 0.5) * (yb - ya) / ng), zt, "linen", "cnavy", "charcoal", rng,
                          facing=-1.0)
        sw = min(330.0, hw - 40.0)                          # the name over the river, on the top floor's band
        # mounted: the board used to hang 1 cm off the slab edge (x0 - 6..-5) and 4 cm under it (to z - 4);
        # it now butts the slab edge and its underside (x0 - 6..-4, z - 56..z)
        f.box("bmetal", x0 - 6.0, x0 - 4.0, -sw, sw, z - 56.0, z, shadow=False)
        x, y = f.w(x0 - 6.5, 0.0)
        text_at(f"roofsign_{u.idx}", u.name.upper() + "  ROOFTOP", x, y, z - 30.0, f.yaw + 180.0, 26.0)
        for i in range(5):
            gx = x0 + 60.0 + i * (depth - 120.0) / 4.0
            string_lights(f, gx, -hw + 20.0, gx, hw - 20.0, zt + 300.0, sag=40.0, n=max(10, int(2 * hw / 45.0)))
        for sgn in (-1.0, 1.0):
            for i in range(5):
                gx = x0 + 60.0 + i * (depth - 120.0) / 4.0
                f.cyl("bmetal", gx, sgn * (hw - 20.0), zt, zt + 305.0, 3.0, shadow=False)
        count("roof_lounge")
    else:
        g = f.sub(x0 + min(depth / 2.0, 260.0), 0.0)
        seating_group(g, zt, "linen", "charcoal", "charcoal", rng, facing=-1.0)
        for sgn in (-1.0, 1.0):
            f.cyl("bmetal", x0 + 20.0, sgn * (hw - 20.0), zt, zt + 260.0, 2.5, shadow=False)
            f.cyl("bmetal", x1 - 40.0, sgn * (hw - 20.0), zt, zt + 260.0, 2.5, shadow=False)
            string_lights(f, x0 + 20.0, sgn * (hw - 20.0), x1 - 40.0, sgn * (hw - 20.0), zt + 256.0, sag=36.0,
                          n=max(8, int(depth / 50.0)))
    for sgn in (-1.0, 1.0):                                 # planters with palms at the river corners
        px, py = x0 + 55.0, sgn * (hw - 60.0)
        f.box("planter", px - 40.0, px + 40.0, py - 40.0, py + 40.0, zt, zt + 70.0)
        f.box("soil", px - 36.0, px + 36.0, py - 36.0, py + 36.0, zt + 66.0, zt + 67.0, shadow=False)
        if unreal.EditorAssetLibrary.does_asset_exist(PALM):
            f.mesh(None, PALM, px, py, zt + 66.0, yaw=rng.uniform(0, 360), s=0.7)
        else:
            plant(f, px, py, zt + 8.0, rng, h=220.0)


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (nothing else is touched)")
    units = plan_units()
    log(f"{len(units)} units on {len(PLOTS)} outer plots: " +
        ", ".join(f"{u.idx}:{u.key}({u.th0:.0f}-{u.th1:.0f})" for u in units))
    # allow_water: the River Walk sits inside city_clear's coarse bay-water box (x > 6500); in_site() keeps every
    # piece inside RW_SITE and south of the real bay shore instead.
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    for u in units:
        check_unit(clear, u)
    ok = [u for u in units if u.ok]
    log(f"checks done: {len(ok)} of {len(units)} units clear; "
        f"{sum(1 for u in ok if u.patio_ok)} patios, {sum(1 for u in ok if u.upper_ok)} with upper floors")
    if not ok:
        log("nothing to build")
        return
    build_materials()
    load_kit()
    for u in ok:
        try:
            build_front(u)
            if u.kind == "lounge":
                lounge(u)
            elif u.kind in ("pub", "coffee"):
                shallow_room(u)
            else:
                shop_room(u)
            if u.patio_ok:
                patio(u)
            if u.upper_ok:
                upper_floors(u)
            for bx in u.f.aabbs(0.0, u.xb + 15.0, -u.yi - 15.0, u.yi + 15.0, FZ, CEIL + 25.0):
                clear.claim(*bx)
            if u.upper_ok:
                for bx in u.f.aabbs(UP_X0, UP_X1 + 150.0, -u.wf / 2.0 + 110.0, u.wf / 2.0 - 110.0, u.zb,
                                    u.zb + 420.0 + 380.0 * (u.floors - 1) + 330.0):
                    clear.claim(*bx)
            log(f"built unit {u.idx}: {u.name} ({u.kind}, {len(u.joints) - 1} bays, front {u.wf / 100.0:.1f} m"
                f"{', patio' if u.patio_ok else ''}{f', {u.floors} upper floors' if u.upper_ok else ''})")
        except Exception as e:  # noqa: BLE001
            log(f"FAILED on unit {u.idx} {u.name}: {e}\n{traceback.format_exc()[-1500:]}")
    B.flush()
    log("counts: " + ", ".join(f"{k} {v}" for k, v in sorted(CNT.items())))
    walk_ins = CNT.get("walk_in_lounges", 0)
    log(f"walk-in lounges: {walk_ins} (the job asks for at least six)" + ("" if walk_ins >= 6 else "  <-- SHORT"))


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
