"""pass_r2_techpark: photoreal pass on r2_techpark.py (job 116), edits that script in place (job 173 of the office
swarm).

SWARM.md job table, row 173, word for word:
"Photoreal pass on r2_techpark.py (job 116), edits that script"

SWARM.md, "Wave 2 (Ryan, Dec 12 night): jobs 80-111, in three layers", layer 3 ("Detail and props"), word for word:
"3. **Detail and props (94-111):** photoreal passes on scripts built before the bar. These edit the named script in
place (same prefix, same folder): real meshes instead of engine cubes, real thickness and materials, lit glass,
no browns, no people. Keep what it places where it places it unless something is plainly wrong; log any move."

SWARM.md fix job 137, word for word:
"fix_r2_techpark (r2_techpark.py): the terrace hedges ignore their 90 degree turn and run across the pool and
footbridge, past the +-1700 cm terrace: turn them along the side borders and keep them inside the checked terrace."

What this script is: the full r2_techpark.py build (label prefix tchx_, folder City/Ring2/TechPark; engine shapes
and existing materials only, no new assets), including the earlier terrace-hedge fix below, plus this photoreal
pass. Same run contract: destroys only tchx_* actors at the start, checks every spot with city_clear.Clearance,
additions only.

SWARM.md job table, row 116, word for word:
"Tech Park: glass office campuses, lab blocks, rooftop bars, a food hall, a central park"

SWARM.md, "Ring 2: new districts (112-118)", word for word (the parts that bind this job):
"- **116 Tech Park (`techpark`):** low-rise glass office campuses round green courtyards, lab blocks with metal fins,
  rooftop bars with glass rails, a food hall, a central park with a lake or long pool."

SWARM.md, "Ring 2" intro, word for word:
"The city's second ring, laid out in `outskirts_plan.py` (`COLS_RING2`, `ROWS_RING2`, `RING2_AVENUES`,
`RING2_CROSS_STREETS`, `DISTRICTS_RING2`) with themes in `district_plan.THEMES` and centres in `district_plan.DISTRICTS`.
Nobody has checked that the landscape reaches all of ring 2: where `clear.ground(x, y)` finds nothing, or only water,
skip that spot and log it. Every other rule of 34-39 holds: follow the ground, plinths from the lowest ground, `SLOPE_*`,
`EDGE_KEEP`, `outskirts_plan.seed(block)`, additions only, no people, no real brands, invented names."

What it builds (label prefix tchx_, folder City/Ring2/TechPark; engine shapes and existing materials only, no new
assets). The blocks are district_plan.theme_blocks("techpark") (columns H and I, rows N5..N1). Each block gets one use
from district_plan.THEMES["techpark"] (whole blocks by share, every use at least one, placed by outskirts_plan.seed):
  glass_campus: two low-rise glass office wings in an L round a green courtyard, plus a glass pavilion: white stone
      floor bands and piers, a double-height lit lobby, mullioned curtain walls with lit panes, a planted roof with
      roof plant behind the parapet, an invented name on the facade; the courtyard has a lawn, cross walks, a long
      reflecting pool, trees, hedges, benches and string lights between the wings.
  lab_block: a four-storey laboratory block, white and grey panels with a ribbon of dark glass per floor and a comb of
      black metal fins, a glass atrium and canopy at the entrance, roof plant, and a plant yard with a louvred
      generator house and condensers.
  rooftop_bar: a five-storey glass and stone building whose roof is a bar terrace: glass rails all round, a lit back
      bar with bottles, a counter and stools, high tables, a slatted pergola with string lights, planters, lounge
      seats, heaters and a lit sign.
  food_hall: a long steel-and-glass market hall with a clerestory, six warm food stalls a side with counters,
      awnings, hoods and invented signs, a mezzanine with a glass rail, communal tables and hanging lamps.
  park: the central park: a raised stone terrace with a long reflecting pool (coping, water, jets), benches and
      lanterns facing it, a small glass pavilion with a green roof, planted borders and steps down; walks out to
      the four streets through lawns with tree groups, clipped hedges, flower beds and lamps.
  hangout plaza (job 313, on every `parking` block, no garage): a paved plaza with a narrow reflecting pool
      (coping, water, jets), a glass cafe/bar kiosk with a counter and stools, a slatted pergola with string
      lights, bistro sets with umbrellas, benches facing the water, fire bowls, planter beds, topiary cones,
      lamps and a lit name sign: somewhere to sit and talk day and night.
  every block's 15 m band to the block line: pale paving out to job 112's sidewalk, an allee of street trees,
      linear planters, benches, bike hoops and clipped cones at the corners.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with tchx_, and nothing else. It never
  moves, hides or deletes anything it did not make. Its "Removes" is nothing.
- Every footprint is checked with city_clear.Clearance before anything is placed (footprint, plinth rim and full
  height) and claimed after: buildings, pools, pavilions, trees, lanterns, planters, benches, tables, stalls.
  Paving checks each tile. A spot that has no ground, is steeper than OP.SLOPE_BUILD or is in the way is skipped and
  logged. Each building is claimed after it is built (footprint, rim and height), so a later piece never lands on it.
- Every building sits on a stone plinth from under the lowest ground of its footprint and rim to a base above the
  highest, so nothing floats or sinks; every small part stands on the ground traced under it.
- Buildings stay EDGE_KEEP inside the block line. Forecourt pieces stay LINE_KEEP inside it, so the street, job 112's
  sidewalks and its lamps stay clear. The ring paving runs on to PAVE_KEEP (3 cm) inside the line, so it meets job
  112's sidewalk with no bare strip between.
- A block whose builder fails is logged with its traceback and its partial pieces are dropped.
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part, mesh and material).

Run in the live editor (PC session only, after job 112 ring2_roads):
    py "Scripts/r2_techpark.py"
Log: r2_techpark.txt next to this script.

Fixes vs r2_techpark.py on main (reviewed against the base):
- job 313 `park_r2_techpark` (Dec 13, edited in place): the `parking` blocks no longer get a garage (Ryan's
  parking rule: no standalone garage in a district with nothing it serves). Each one gets a hangout plaza
  instead (the new `hangout_plaza` below: the park builder's pool, paving and planting vocabulary plus seating
  clusters, a cafe/bar kiosk, a shaded pergola, fire bowls and lights). The `garage` builder and its `car`
  helper are gone; nothing else moved.
- terrace hedges (tech_park_block): the border loop unpacked a 90 degree turn (`ya`) and never used it, so hedge()
  built each 3200 cm run along local x from a centre at x +-1520. It crossed the reflecting pool (x +-400) and the
  footbridge (x +-600), and ran out to x +-3120, past the 3400 x 4600 cm terrace. Each run now builds in a sub-frame
  turned by `ya` at the border (f.sub(lx, ly, ya, 2.0)), so it runs along y: length 3200 (y +-1600, kerb +-1603)
  inside the terrace depth (y +-2300), width 70 (x 1481..1559), clear of the pool and coping (x +-425), the
  footbridge (x +-600), the border shrubs (x +-1380, out to 1435) and the corner lamps (y +-2200).

Photoreal pass (job 173, pass_r2_techpark, Dec 13): edits this script in place (same prefix tchx_, same folder).
Nothing the base job places is moved except the two floating sign mounts below (logged). On top of it:
- real thickness and materials: every parapet ring (glass wings, lab block, rooftop bar) gets a dark-metal coping
  cap 8 cm wider than the wall, a material break that reads from the air; the food hall's invented name mounts on
  a black sign band spanning its portal jambs instead of floating 50 cm off the glass.
- lit glass: unchanged (curtain walls already carry seeded lit panes, shopfronts have lit rooms and glowing
  ceilings, stalls have back-wall glow, terraces and halls carry warm point lights). No new shadow-casting lights.
- no browns: the palette stays pale stone, cool greys, black metal, glass and steel (the `bench_wood` key already
  loads brushed steel; bark and soil read near-black; awnings are teal, umbrellas cream).
- no people, no real brands, no new assets (engine shapes and the existing materials only).
Moves (plainly wrong, fixed and logged here):
- rooftop bar sign panel floated 3 cm off the stair-core face with its bottom edge on air: it now runs down to
  z 340 so it mounts on the core face.
- food hall sign floated 50 cm in front of the portal glass: it now sits 1.5 cm proud of the new sign band
  (x 13.5, z 500, on the band face at x 12).
- garage stair-core glass and rooftop-bar stair-core glass sat exactly coplanar with the stone face behind them
  (Map Check flicker): each now stands 2-3 cm proud of its face.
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

P = "tchx_"
FOLDER = "City/Ring2/TechPark"
THEME = "techpark"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
TR = "/Game/City/Traffic/"
PL = "/Game/City/Plazas/"
RB = "/Game/City/RealBuildings/"
RF = "/Game/City/Rooftops/"
PK = "/Game/Bay/ParkDetail/"
SG = "/Game/City/Signage/"
SH = "/Game/City/Shops/"
# Existing materials only, first choice first. A key with no loadable path stops the run before anything is destroyed.
MATS = {
    "stone_white": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "stone_light": [SF + "MI_SF_StoneLight", SF + "MI_SF_PaleStone"],
    "stone_grey": [PL + "M_PLZ_Stone", SF + "MI_SF_Stone"],
    "stone_trim": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "white": [PL + "M_PLZ_White", SF + "MI_SF_PaleStone"],
    "plinth": [SF + "MI_SF_Stone", PL + "M_PLZ_Stone"],
    "plinth_cap": [RB + "M_RB_PathGranite", SF + "MI_SF_Stone"],
    "concrete": [PL + "M_PLZ_Concrete", RF + "M_Roof_Concrete"],
    "concrete_dark": [PL + "M_PLZ_StoneDark", RF + "M_Roof_Grey"],
    "glass": [SF + "MI_SF_Glass"],
    "glass_dark": [RF + "M_Roof_Glass", SF + "MI_SF_GlassUpper"],
    "shop_glass": [SF + "MI_SF_Glass"],
    "window_lit": [SF + "MI_SF_Panel_upper", SH + "M_SHOP_WarmGlass"],
    "window_dim": [SF + "MI_SF_DimCurtain", SF + "MI_SF_DimBlinds"],
    "window_dark": [RF + "M_Roof_Glass", SF + "MI_SF_GlassUpper"],
    "interior_warm": [SF + "MI_SF_Panel_restaurant", SF + "MI_SF_Panel_upper"],
    "interior_cafe": [SF + "MI_SF_Panel_cafe", SF + "MI_SF_Panel_restaurant"],
    "interior_lab": [SF + "MI_SF_IntCream", SF + "MI_SF_Panel_upper"],
    "interior_office": [SF + "MI_SF_IntDark", SF + "MI_SF_Panel_upper"],
    "interior_floor": [RB + "M_RB_PathGranite", SF + "MI_SF_Paving"],
    "mullion": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "mullion_light": [RB + "M_RB_LightMetal", LX + "M_Lifex_BrushedSteel"],
    "spandrel": [SF + "MI_SF_BlackStone", RF + "M_Roof_Glass"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "roof": ["/Game/Materials/Tower/M_Roof_Membrane", RF + "M_Roof_Grey"],
    "roof_metal": [RF + "M_Roof_Metal", RB + "M_RB_LightMetal"],
    "roof_green": [RF + "M_Roof_Green", PK + "MI_ParkX_Grass"],
    "grille": ["/Game/Materials/Tower/M_Roof_Grille", RF + "M_Roof_Metal"],
    "soffit_glow": ["/Game/Materials/Exterior/M_Ext_WarmDownlight", RB + "M_RB_DownlightDim"],
    "lantern": [RB + "M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "bulb": [LX + "M_Lifex_BulbWarm", SG + "M_SGN_GlowWarm"],
    "awning": [LX + "M_Lifex_AwningTeal", SF + "MI_SF_AwningCream"],
    "umbrella": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "screen": [SG + "M_SGN_GlowCool", SF + "MI_SF_GlassUpper"],
    "pavers": [LX + "M_Lifex_PaverField", RB + "M_RB_Pavers"],
    "pavers_light": [PK + "MI_ParkX_Pave", LX + "M_Lifex_PaverField"],
    "line_white": [PL + "M_PLZ_White"],
    "lawn": [PK + "MI_ParkX_Grass", "/Game/Bay/MI_Bay_Lawn"],
    "leaf": [PK + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": [PK + "MI_ParkX_Leaf_lime", PK + "MI_ParkX_Leaf_plane"],
    "box_leaf": [PK + "MI_ParkX_Leaf_shrub_a", PK + "M_ParkX_HedgeCore"],
    "bark": [LX + "MI_Lifex_BarkDark", PK + "MI_ParkX_BarkDark"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", PL + "M_PLZ_Soil"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "bench_wood": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "table_top": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "chair": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "water": [PL + "M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "jet": [PL + "M_PLZ_Jet"],
    "paint_nero": [TR + "M_Traf_Paint_nero"],
    "paint_perla": [TR + "M_Traf_Paint_perla"],
    "paint_argento": [TR + "M_Traf_Paint_argento"],
    "paint_notte": [TR + "M_Traf_Paint_notte"],
    "car_glass": [TR + "M_Traf_Glass"],
    "tyre": [TR + "M_Traf_Tyre"],
    "rim": [TR + "M_Traf_Rim_lux", TR + "M_Traf_Chrome"],
    "head_lamp": [TR + "M_Traf_Head"],
    "tail_lamp": [TR + "M_Traf_Tail"],
}

# Invented names only (never a real business). Signs take them in order, per run.
NAMES = {
    "campus": ["Vantage Works", "Meridian Campus", "Lumen Court", "Northgate Systems", "Cobalt Park",
               "Arbor Labs", "Helix House", "Quanta Works", "Beacon Campus", "Solstice Labs"],
    "lab": ["Axiom Labs", "Verity Research", "Kestrel Bio", "Northloop Labs", "Cinder Analytical",
            "Pale Horse Sciences", "Tessellate Research"],
    "bar": ["The Glasshouse", "Altimeter", "The Observation Room", "Cloud Nine", "The Long View"],
    "food": ["The Foundry Market", "Hall & Hearth", "The Provisions Hall", "Market Nine"],
    "park": ["Meridian Green", "The Long Water", "Cedar Grid Park"],
    "stall": ["Copper Kettle", "Rye & Ember", "The Green Bowl", "Salt Lane", "Two Rivers",
              "Hearth & Vine", "The Daily Loaf", "Smoke & Cedar", "Nori House", "Bright Citrus",
              "The Buttermilk Counter", "Iron Skillet"],
    "plaza": ["Meridian Court", "The Long Table", "Halcyon Yard", "Vantage Green", "Cobalt Court",
              "The Ember Yard", "Solstice Court", "Quanta Green"],
}
NAME_STEMS = ["Marbeck", "Rosmund", "Haverly", "Deverell", "Brackwell", "Elsmere", "Garrow", "Ivesby", "Jessamy",
              "Lorimer", "Merrow", "Nettlefold", "Oakhurst", "Quenby", "Talmadge", "Wendle", "Ashdown", "Carrick",
              "Dunmore", "Fairleigh", "Halvering", "Pellow", "Seveland", "Tamsin", "Ulvane", "Vossberg", "Westerly",
              "Albrecht", "Brisenden", "Calvane", "Delacourt", "Emberly", "Fenmore", "Gilroyd", "Hesketh", "Ilsley",
              "Kestrel", "Lavalliere", "Mordaunt", "Orrin", "Pemberton-Hale", "Rathmore", "Sinclaire", "Trevane"]
NAME_PATTERNS = {
    "campus": ["{s} Works", "{s} Campus", "{s} Court", "The {s} Building"],
    "lab": ["{s} Labs", "{s} Research", "The {s} Institute"],
    "bar": ["The {s} Room", "{s} & {t}", "The {s} Terrace"],
    "food": ["The {s} Market", "{s} Hall", "The {s} Provision Co."],
    "plaza": ["{s} Court", "{s} Green", "The {s} Yard"],    "park": ["{s} Green", "{s} Commons"],
    "stall": ["{s} Kitchen", "The {s} Counter", "{s} & {t}"],
}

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
PAVE_KEEP = 3.0        # the ring paving's outer edge stays this far inside the block line, meeting job 112's sidewalk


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


def hedge(f, rng, lx, ly, z0, length, width=60.0, h=85.0):
    """A clipped hedge run: a stone kerb, a dark core and a ragged clipped top."""
    f.box("hedge_kerb", "concrete_dark", lx, ly, z0 - 2.0, z0 + 8.0, length + 6.0, width + 8.0)
    f.box("hedge_core", "box_leaf", lx, ly, z0 + 8.0, z0 + h - 10.0, length, width)
    n = max(2, int(length / 55.0))
    for i in range(n):
        x = lx - length / 2.0 + length * (i + 0.5) / n
        f.ell("hedge_top", "box_leaf", x, ly, z0 + h - 8.0, length / n * 0.62, width * 0.58, 12.0,
              yaw=rng.uniform(-8.0, 8.0))
    bump("hedges")


def bench(f, lx, ly, z0, yaw):
    """A park bench, 1.8 m: three seat slats, two back slats, cast end frames. It faces local -x of its turn."""
    bf = f.sub(lx, ly, yaw, z0)
    for k in range(3):
        bf.box("bench_slat", "bench_wood", -18.0 + k * 14.0, 0.0, 42.0, 46.0, 11.0, 180.0)
    for k in range(2):
        bf.box("bench_slat", "bench_wood", 22.0 + k * 2.0, 0.0, 58.0 + k * 16.0, 68.0 + k * 16.0, 3.0, 180.0)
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
    """A low luxury saloon, kept as a part builder (job 313 builds no garage and no parked cars on these blocks)."""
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


def string_lights(f, x0, y0, x1, y1, z, sag=40.0, n=12):
    """A sagging cable of warm bulbs from one local point to another at height z."""
    prev = None
    for i in range(n):
        t = i / (n - 1.0)
        x = x0 + (x1 - x0) * t
        y = y0 + (y1 - y0) * t
        zz = z - sag * math.sin(math.pi * t)
        if prev is not None:
            px, py, pz = prev
            dx, dy, dz = x - px, y - py, zz - pz
            ln = math.sqrt(dx * dx + dy * dy + dz * dz)
            if ln > 1.0:
                pitch = math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
                yaw = math.degrees(math.atan2(dy, dx))
                f.rod("string_wire", "black", (px + x) / 2.0, (py + y) / 2.0, (pz + zz) / 2.0, ln, 0.5,
                      yaw=yaw, pitch=pitch)
        if i % 2 == 1:
            f.ell("string_bulb", "bulb", x, y, zz - 7.0, 4.0, 4.0, 5.0)
        prev = (x, y, zz)
    bump("string lights")


def glass_rail(f, lx, ly, length, yaw, z0, h=110.0):
    """A frameless-glass balustrade running along local y of yaw, centred at lx, ly: shoe, glass, cap, posts."""
    rf = f.sub(lx, ly, yaw, z0)
    rf.box("rail_shoe", "black", 0.0, 0.0, 0.0, 10.0, 12.0, length)
    rf.box("rail_glass", "glass", 0.0, 0.0, 10.0, h - 10.0, 2.0, length - 6.0)
    rf.box("rail_cap", "steel", 0.0, 0.0, h - 10.0, h, 6.0, length)
    n = max(1, int(length / 150.0))
    for i in range(n + 1):
        rf.box("rail_post", "black", 0.0, -length / 2.0 + length * i / n, 0.0, h, 5.0, 5.0)
    bump("glass rails")


# ------------------------------------------------------------------ ground-following paving and spots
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


# ------------------------------------------------------------------ hangout plaza (job 313: no garage on parking blocks)
def hangout_plaza(b, clear, rng, block, name):
    """The parking block's hangout plaza (job 313 replaces the garage): a paved plaza with a narrow reflecting
    pool, a glass cafe/bar kiosk with a counter and stools, a slatted pergola with string lights, bistro sets
    with umbrellas, benches facing the water, fire bowls, planter beds, topiary cones, lamps and a lit name
    sign. Local axes follow front_yaw(block): +x faces the district centre. Returns True when built."""
    cx, cy = block_inner(block)
    fy = front_yaw(block)
    PW, PD = 2600.0, 2600.0
    s = find_lot(clear, [(cx, cy)], PW, PD, 700.0, fy, f"hangout plaza on {block}")
    if s is None:
        SKIPPED.append(f"hangout plaza {block}")
        return False
    f = site_frame(b, s)
    plinth(f, s)
    f.box("plaza_pave", "pavers_light", 0.0, 0.0, 0.0, 2.0, PW, PD)
    # narrow reflecting pool along local y, slightly south of centre
    pw, plen, pcy = 600.0, 1500.0, -100.0
    f.box("plaza_pool_bed", "concrete_dark", 0.0, pcy, 2.0, 22.0, pw, plen)
    f.box("plaza_pool_water", "water", 0.0, pcy, 22.0, 34.0, pw - 8.0, plen - 8.0)
    f.box("plaza_pool_coping", "stone_trim", pw / 2.0 + 25.0, pcy, 2.0, 42.0, 50.0, plen + 100.0)
    f.box("plaza_pool_coping", "stone_trim", -pw / 2.0 - 25.0, pcy, 2.0, 42.0, 50.0, plen + 100.0)
    f.box("plaza_pool_coping", "stone_trim", 0.0, pcy + plen / 2.0 + 25.0, 2.0, 42.0, pw, 50.0)
    f.box("plaza_pool_coping", "stone_trim", 0.0, pcy - plen / 2.0 - 25.0, 2.0, 42.0, pw, 50.0)
    for i in range(7):
        y = pcy - plen / 2.0 + 130.0 + i * (plen - 260.0) / 6.0
        f.cyl("plaza_pool_jet", "jet", 0.0, y, 34.0, 62.0, 2.2)
        f.ell("plaza_pool_jet_head", "water", 0.0, y, 62.0, 7.0, 7.0, 4.0)
    bump("plaza pools")
    # benches facing the water: three on the west side, two on the east (clear of the kiosk), one at each end
    for y in (-500.0, 0.0, 600.0):
        bench(f, -600.0, y, 2.0, 180.0)
    for y in (-500.0, 600.0):
        bench(f, 600.0, y, 2.0, 0.0)
    bench(f, 0.0, -1080.0, 2.0, -90.0)
    bench(f, 0.0, 880.0, 2.0, 90.0)
    # glass cafe/bar kiosk on the east side, facing the pool (unturned: 600 along x, 800 along y)
    kf = f.sub(950.0, 100.0, 0.0, 2.0)
    kf.box("kiosk_base", "stone_white", 0.0, 0.0, 0.0, 60.0, 600.0, 800.0)
    kf.box("kiosk_floor", "interior_floor", 0.0, 0.0, 60.0, 63.0, 560.0, 760.0)
    wf = kf.sub(-300.0, 0.0, 180.0)
    shopfront(wf, rng, -330.0, 330.0, 60.0, 360.0, interior="interior_cafe", frame="black", recess=40.0,
              room=260.0, sill=20.0, door_at=-200.0)
    sf = kf.sub(0.0, -400.0, -90.0)
    shopfront(sf, rng, -230.0, 230.0, 60.0, 360.0, interior="interior_cafe", frame="black", recess=40.0,
              room=260.0, sill=20.0)
    kf.box("kiosk_roof", "roof_metal", 0.0, 0.0, 380.0, 410.0, 680.0, 880.0)
    kf.box("kiosk_fascia", "black", -340.0, 0.0, 350.0, 410.0, 8.0, 880.0)
    kf.text("kiosk_sign", name, -346.0, 0.0, 384.0, 22.0, (255, 235, 205), yaw=180.0)
    kf.box("kiosk_counter", "stone_grey", -180.0, 0.0, 63.0, 160.0, 70.0, 420.0)
    kf.box("kiosk_counter_top", "table_top", -180.0, 0.0, 160.0, 168.0, 90.0, 440.0)
    kf.box("kiosk_back_glow", "soffit_glow", -150.0, 0.0, 168.0, 300.0, 3.0, 400.0)
    for i in range(4):
        u = -270.0 + i * 180.0
        kf.cyl("kiosk_stool_foot", "steel", -360.0, u, 0.0, 3.0, 18.0)
        kf.cyl("kiosk_stool_stem", "steel", -360.0, u, 3.0, 65.0, 4.0)
        kf.cyl("kiosk_stool_seat", "chair", -360.0, u, 65.0, 73.0, 21.0)
    kf.light("kiosk_light", 0.0, 0.0, 320.0, 500.0, 1200.0, (255, 215, 170))
    bump("kiosks")
    # slatted pergola on the west side with string lights and cafe sets under it
    px0, px1, py0, py1 = -1200.0, -500.0, -700.0, 500.0
    for px in (px0, px1):
        for py in (py0, py1, -100.0):
            f.box("plaza_perg_post", "black", px, py, 2.0, 300.0, 12.0, 12.0)
    for py in (py0, py1):
        f.box("plaza_perg_beam", "black", (px0 + px1) / 2.0, py, 300.0, 322.0, px1 - px0 + 60.0, 10.0)
    for px in (px0, px1):
        f.box("plaza_perg_beam", "black", px, -100.0, 300.0, 322.0, 10.0, py1 - py0 + 60.0)
    ny = int((py1 - py0) / 42.0)
    for i in range(ny + 1):
        y = py0 + (py1 - py0) * i / ny
        f.box("plaza_perg_slat", "black", (px0 + px1) / 2.0, y, 322.0, 328.0, px1 - px0 + 80.0, 5.0)
    string_lights(f, px0 + 60.0, py0 + 80.0, px0 + 60.0, py1 - 80.0, 290.0, sag=35.0, n=12)
    string_lights(f, px1 - 60.0, py0 + 80.0, px1 - 60.0, py1 - 80.0, 290.0, sag=35.0, n=12)
    bistro_set(f, rng, -850.0, -350.0, 2.0, umbrella=None, chairs=3)
    bistro_set(f, rng, -850.0, 150.0, 2.0, umbrella=None, chairs=3)
    f.light("plaza_perg_light", -850.0, -100.0, 270.0, 420.0, 1100.0, (255, 205, 155))
    bump("pergolas")
    # open bistro sets with umbrellas at the north and south ends
    bistro_set(f, rng, -400.0, 1020.0, 2.0, chairs=3)
    bistro_set(f, rng, 400.0, 1020.0, 2.0, chairs=2)
    bistro_set(f, rng, -700.0, -1050.0, 2.0, chairs=3)
    bistro_set(f, rng, 700.0, -1050.0, 2.0, chairs=2)
    # two fire bowls flanking the south walk
    for bx in (-450.0, 450.0):
        f.cyl("fire_bowl_base", "stone_grey", bx, -1050.0, 2.0, 40.0, 42.0)
        f.cyl("fire_bowl", "black", bx, -1050.0, 40.0, 62.0, 46.0)
        f.ell("fire_bowl_glow", "bulb", bx, -1050.0, 66.0, 30.0, 30.0, 12.0)
        f.light("fire_bowl_light", bx, -1050.0, 120.0, 300.0, 800.0, (255, 170, 110))
    bump("fire bowls", 2)
    # planting: topiary cones at the four quarters, beds along the north and side edges
    for lx, ly in ((-1050.0, 750.0), (1050.0, 750.0), (-1050.0, -950.0), (1050.0, -950.0)):
        topiary(f, lx, ly, 2.0, kind=1, size=1.1)
    planter_bed(f, rng, 0.0, 1200.0, 2.0, 400.0, 70.0, flowers="flower_white")
    ebf = f.sub(1250.0, 800.0, 90.0, 2.0)
    planter_bed(ebf, rng, 0.0, 0.0, 0.0, 300.0, 70.0, flowers="flower_red")
    wbf = f.sub(-1250.0, 800.0, 90.0, 2.0)
    planter_bed(wbf, rng, 0.0, 0.0, 0.0, 300.0, 70.0, flowers="flower_white")
    # lamps at the four corners, string-light poles over the north sets
    for lx, ly in ((-1150.0, 1150.0), (1150.0, 1150.0), (-1150.0, -1150.0), (1150.0, -1150.0)):
        lamp_post(f, lx, ly, 2.0)
    for lx in (-620.0, 620.0):
        f.cyl("plaza_wire_pole", "black", lx, 1020.0, 2.0, 300.0, 5.0)
    string_lights(f, -620.0, 1020.0, 620.0, 1020.0, 296.0, sag=30.0, n=12)
    # lit name sign near the north edge, its face 2 cm proud of the stone, facing the plaza
    gf = f.sub(750.0, 1150.0, -90.0, 2.0)
    gf.box("plaza_sign_base", "plinth", 0.0, 0.0, 0.0, 22.0, 140.0, 420.0)
    gf.box("plaza_sign_body", "stone_white", 0.0, 0.0, 22.0, 120.0, 80.0, 380.0)
    gf.box("plaza_sign_cap", "plinth_cap", 0.0, 0.0, 120.0, 130.0, 96.0, 400.0)
    gf.text("plaza_sign_text", name, 42.0, 0.0, 90.0, 20.0, (250, 250, 245), yaw=0.0)
    claim_site(clear, s, 20.0)
    log(f"hangout plaza on {block}: pool, kiosk, pergola, sets, fire bowls, ground {s['mn']:.0f}..{s['mx']:.0f}")
    return True


# ================================================================== Tech Park
INNER = 6000.0         # the block's buildable square: 90 m less EDGE_KEEP each side
HALF = INNER / 2.0
FACE = HALF + RIM + 50.0                              # just past a building's plinth rim and its claim margin
PAVE_LINE = HALF + OP.EDGE_KEEP - PAVE_KEEP - 2.0     # pave_strip edge for the ring (its tiles overrun their cell 2 cm)


def block_inner(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


# how far in from the block centre each use's own pieces reach: the band paving starts just outside them
BAND_INNER = {"glass_campus": 3200.0, "lab_block": 1600.0, "rooftop_bar": 1700.0, "food_hall": 2000.0,
              "parking": 1500.0}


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


def flat_spot(clear, f, lx, ly, w, d, h, what, slope=60.0):
    """Top ground z at a local spot when the w x d patch is level enough (slope) and clear up to h, else None (logged)."""
    wx, wy = f.world(lx, ly)
    gs = sample_ground(clear, wx, wy, w, d, f.yaw, n=3)
    if gs is None:
        log(f"skip {what}: no ground")
        return None
    if gs[1] - gs[0] > slope:
        log(f"skip {what}: ground varies {gs[1] - gs[0]:.0f} cm")
        return None
    x0, x1, y0, y1 = rect_bounds(wx, wy, w, d, f.yaw)
    why = clear.blocked_by(x0, x1, y0, y1, gs[0] - 20.0, gs[1] + h)
    if why:
        log(f"skip {what}: blocked by {why}")
        return None
    clear.claim(x0, x1, y0, y1, gs[0] - 20.0, gs[1] + h)
    return gs[1]


def parapet(f, w, d, z0, h=80.0, mk="stone_white", t=14.0):
    """A parapet ring round a w x d roof at z0, with a dark-metal coping cap (a real material break that reads
    from the air; the cap is wider than the wall, so no two faces are coplanar)."""
    f.box("parapet", mk, w / 2.0 - t / 2.0, 0.0, z0, z0 + h, t, d)
    f.box("parapet", mk, -w / 2.0 + t / 2.0, 0.0, z0, z0 + h, t, d)
    f.box("parapet", mk, 0.0, d / 2.0 - t / 2.0, z0, z0 + h, w - 2.0 * t, t)
    f.box("parapet", mk, 0.0, -d / 2.0 + t / 2.0, z0, z0 + h, w - 2.0 * t, t)
    f.box("parapet_cap", "dark_metal", w / 2.0 - t / 2.0, 0.0, z0 + h, z0 + h + 6.0, t + 8.0, d)
    f.box("parapet_cap", "dark_metal", -w / 2.0 + t / 2.0, 0.0, z0 + h, z0 + h + 6.0, t + 8.0, d)
    f.box("parapet_cap", "dark_metal", 0.0, d / 2.0 - t / 2.0, z0 + h, z0 + h + 6.0, w - 2.0 * t, t + 8.0)
    f.box("parapet_cap", "dark_metal", 0.0, -d / 2.0 + t / 2.0, z0 + h, z0 + h + 6.0, w - 2.0 * t, t + 8.0)


def roof_plant(f, lx, ly, z0, label="plant"):
    """A roof AHU: a metal cabinet, a louvred face, a duct run and a fan grille."""
    f.box(label + "_ahu", "roof_metal", lx, ly, z0, z0 + 130.0, 280.0, 200.0)
    f.box(label + "_ahu_grille", "grille", lx + 141.0, ly, z0 + 10.0, z0 + 120.0, 2.0, 180.0)
    f.box(label + "_fan", "grille", lx, ly + 101.0, z0 + 30.0, z0 + 110.0, 100.0, 2.0)
    f.box(label + "_duct", "steel", lx - 60.0, ly, z0 + 130.0, z0 + 170.0, 60.0, 500.0)
    bump("roof plant")


# ------------------------------------------------------------------ glass campus
def glass_wing(b, clear, rng, block, spot, yaw, W, D, floors, name, what):
    """A low-rise glass office wing: white stone floor bands, a double-height lit lobby under a canopy, mullioned
    curtain walls with lit panes, a planted roof with the plant behind the parapet. W along the face, D deep.
    Returns the site or None."""
    fh, lobby = 330.0, 560.0
    H = lobby + floors * fh
    s = find_lot(clear, [spot], D, W, H + 420.0, yaw, what)
    if s is None:
        SKIPPED.append(what)
        return None
    f = site_frame(b, s)
    plinth(f, s)
    f.box("wing_body", "stone_white", 0.0, 0.0, lobby, H, D, W)
    f.box("wing_core", "stone_white", -(55.0 + 300.0 + 40.0) / 2.0, 0.0, 0.0, lobby, D - 395.0, W)
    ff = f.sub(D / 2.0, 0.0)
    lf = f.sub(0.0, W / 2.0, 90.0)
    rf = f.sub(0.0, -W / 2.0, -90.0)
    bf = f.sub(-D / 2.0, 0.0, 180.0)
    shopfront(ff, rng, -W / 2.0 + 150.0, W / 2.0 - 150.0, 0.0, lobby - 40.0, interior="interior_office",
              frame="black", recess=55.0, room=300.0, sill=25.0, door_at=0.0)
    ff.box("lobby_band", "stone_white", 12.0, 0.0, lobby - 40.0, lobby + 20.0, 28.0, W)
    for u in (-W / 2.0 + 70.0, W / 2.0 - 70.0):
        ff.box("lobby_pier", "stone_white", 32.0, u, 0.0, lobby, 64.0, 140.0)
    canopy(ff, 0.0, 0.0, lobby - 80.0, 260.0, 1100.0, yaw=90.0, posts=False, edge="steel")
    curtain_wall(ff, rng, -W / 2.0 + 90.0, W / 2.0 - 90.0, lobby, H, fh, 170.0, glass="glass_dark",
                 lit="window_lit", lit_share=0.32, mull="mullion", spandrel="stone_light")
    for side in (lf, rf):
        curtain_wall(side, rng, -D / 2.0 + 90.0, D / 2.0 - 90.0, lobby, H, fh, 170.0, glass="glass_dark",
                     lit="window_lit", lit_share=0.20, mull="mullion", spandrel="stone_light")
    nb = max(2, int(W / 300.0))
    for i in range(nb):
        u = -W / 2.0 + 200.0 + (W - 400.0) * (i + 0.5) / nb
        for k in range(floors):
            z = lobby + k * fh + 110.0
            bf.box("wing_win", "window_lit" if rng.random() < 0.18 else "window_dim", 0.6, u, z, z + 175.0, 2.0, 130.0)
            bf.box("wing_win_sill", "stone_trim", 4.0, u, z - 9.0, z, 12.0, 150.0)
    parapet(f, D, W, H, 90.0)
    f.box("wing_roof", "roof", 0.0, 0.0, H, H + 12.0, D - 30.0, W - 30.0)
    f.box("wing_roof_lawn", "roof_green", -D * 0.18, W * 0.12, H + 12.0, H + 24.0, D * 0.38, W * 0.38)
    roof_plant(f, -D * 0.2, -W * 0.26, H + 12.0)
    f.box("wing_stair", "stone_light", D * 0.2, W * 0.28, H + 12.0, H + 250.0, 320.0, 260.0)
    f.box("wing_stair_glow", "soffit_glow", D * 0.2, W * 0.28, H + 250.0, H + 256.0, 280.0, 220.0)
    for u in (-W * 0.32, 0.0, W * 0.32):
        pf = f.sub(D / 2.0 - 230.0, u, 90.0, H + 12.0)
        planter_bed(pf, rng, 0.0, 0.0, 0.0, 380.0, 60.0, flowers="flower_white")
    f.text("wing_sign", name, D / 2.0 + 18.0, 0.0, 600.0, 26.0, (235, 240, 240))
    f.light("wing_light", D / 2.0 + 130.0, 0.0, lobby + 70.0, 600.0, 1400.0, (220, 235, 255))
    claim_site(clear, s, 20.0)
    log(f"  {what}: {floors} storeys, ground {s['mn']:.0f}..{s['mx']:.0f}, base {s['base']:.0f}")
    return s


def campus_court(b, clear, rng, block, f):
    """The campus courtyard inside the L of the two wings: lawn, two cross walks, a long reflecting pool, trees,
    hedges, benches and string lights between the wings."""
    pave_strip(b, clear, f, -1300.0, 3150.0, -1300.0, -800.0, mk="lawn", tile=400.0)
    pave_strip(b, clear, f, -1300.0, 1400.0, -400.0, 3150.0, mk="lawn", tile=400.0)
    pave_strip(b, clear, f, 1800.0, 3150.0, -400.0, 3150.0, mk="lawn", tile=400.0)
    pave_strip(b, clear, f, -1300.0, 3150.0, -800.0, -400.0, mk="pavers_light", tile=250.0)
    pave_strip(b, clear, f, 1400.0, 1800.0, -1300.0, 3150.0, mk="pavers_light", tile=250.0)
    z = flat_spot(clear, f, 300.0, 1200.0, 820.0, 1520.0, 80.0, f"campus pool {block}", slope=40.0)
    if z is not None:
        pf = Frame(b, *f.world(300.0, 1200.0), z, f.yaw)
        pw, pl = 700.0, 1400.0
        pf.box("pool_bed", "concrete_dark", 0.0, 0.0, -2.0, 1.0, pw, pl)
        pf.box("pool_water", "water", 0.0, 0.0, 1.0, 10.0, pw - 20.0, pl - 20.0)
        pf.box("pool_coping", "stone_trim", pw / 2.0 + 20.0, 0.0, -2.0, 14.0, 40.0, pl + 80.0)
        pf.box("pool_coping", "stone_trim", -pw / 2.0 - 20.0, 0.0, -2.0, 14.0, 40.0, pl + 80.0)
        pf.box("pool_coping", "stone_trim", 0.0, pl / 2.0 + 20.0, -2.0, 14.0, pw, 40.0)
        pf.box("pool_coping", "stone_trim", 0.0, -pl / 2.0 - 20.0, -2.0, 14.0, pw, 40.0)
        for i in range(6):
            y = -pl / 2.0 + 140.0 + i * (pl - 280.0) / 5.0
            pf.cyl("pool_jet", "jet", 0.0, y, 10.0, 34.0, 2.0)
            pf.ell("pool_jet_head", "water", 0.0, y, 34.0, 6.0, 6.0, 4.0)
        bump("campus pools")
    for lx, ly in ((-900.0, 1600.0), (-900.0, 2400.0), (2200.0, 300.0), (2500.0, 500.0)):
        z = spot_ok(clear, f, lx, ly, 120.0, 120.0, 1200.0, f"court tree {block}")
        if z is not None:
            tree(Frame(b, *f.world(lx, ly), z, f.yaw), rng, 0.0, 0.0, 0.0, rng.uniform(900.0, 1150.0),
                 leaf=rng.choice(("leaf", "leaf2")))
    for lx, ly, ya in ((300.0, 300.0, -90.0), (300.0, 2100.0, 90.0), (1200.0, 1200.0, 180.0)):
        z = spot_ok(clear, f, lx, ly, 100.0, 100.0, 200.0, f"court bench {block}")
        if z is not None:
            bench(Frame(b, *f.world(lx, ly), z, f.yaw), 0.0, 0.0, 0.0, ya)
    for lx, ly, ln, ya in ((-1150.0, 500.0, 1800.0, 90.0), (-1150.0, 2200.0, 900.0, 90.0),
                           (500.0, -1150.0, 1200.0, 0.0), (2500.0, -1150.0, 900.0, 0.0)):
        hx, hy = (60.0, ln / 2.0) if ya == 90.0 else (ln / 2.0, 60.0)
        z = spot_ok(clear, f, lx, ly, hx, hy, 120.0, f"court hedge {block}")
        if z is not None:
            hedge(Frame(b, *f.world(lx, ly), z, f.yaw + ya), rng, 0.0, 0.0, 0.0, ln, 70.0, 90.0)
    gz = clear.ground(*f.world(150.0, 800.0))
    if gz is not None:
        string_lights(f, -1350.0, 1500.0, 1650.0, 2100.0, gz + 950.0 - f.oz, sag=70.0, n=16)
        string_lights(f, 900.0, -1350.0, 1650.0, 1700.0, gz + 950.0 - f.oz, sag=60.0, n=14)


def build_campus(b, clear, rng, block, names):
    """A glass office campus: two wings in an L round the courtyard, a glass pavilion, and the courtyard."""
    cx, cy = block_inner(block)
    fy = front_yaw(block)
    gf = Frame(b, cx, cy, 0.0, fy)
    n1, n2 = names["campus"].pop(), names["campus"].pop()
    a = glass_wing(b, clear, rng, block, gf.world(-2250.0, 0.0), fy, 5200.0, 1500.0, 3, n1, f"campus wing A on {block}")
    c = glass_wing(b, clear, rng, block, gf.world(700.0, -2250.0), fy + 90.0, 3300.0, 1500.0, 2, n2,
                   f"campus wing B on {block}")
    # the glass pavilion at the courtyard's far corner
    pav = False
    ps = find_lot(clear, [gf.world(2100.0, 2100.0)], 900.0, 700.0, 520.0, fy + 180.0, f"campus pavilion on {block}")
    if ps is not None:
        pav = True
        pf = site_frame(b, ps)
        plinth(pf, ps)
        pf.box("pav_base", "stone_white", 0.0, 0.0, 0.0, 60.0, 900.0, 700.0)
        ff = pf.sub(-450.0, 0.0, 180.0)
        shopfront(ff, rng, -320.0, 320.0, 60.0, 430.0, interior="interior_cafe", frame="black", recess=40.0,
                  room=240.0, sill=20.0, door_at=0.0)
        pf.box("pav_roof", "roof_green", 0.0, 0.0, 430.0, 480.0, 960.0, 760.0)
        pf.box("pav_roof_edge", "stone_white", 0.0, 0.0, 420.0, 434.0, 980.0, 780.0)
        pf.box("pav_band", "stone_white", 0.0, 0.0, 400.0, 420.0, 920.0, 720.0)
        pf.text("pav_sign", "Campus Cafe", -466.0, 0.0, 360.0, 18.0, (255, 235, 205), yaw=180.0)
        pf.light("pav_light", -300.0, 0.0, 300.0, 350.0, 900.0)
        claim_site(clear, ps, 20.0)
        bump("pavilions")
    campus_court(b, clear, rng, block, gf)
    # a low stone campus marker at the entrance
    z = spot_ok(clear, gf, 2850.0, 2100.0, 60.0, 260.0, 150.0, f"campus marker {block}")
    if z is not None:
        mf = Frame(b, *gf.world(2850.0, 2100.0), z, fy)
        mf.box("marker_base", "plinth", 0.0, 0.0, 0.0, 22.0, 140.0, 540.0)
        mf.box("marker_body", "stone_white", 0.0, 0.0, 22.0, 120.0, 80.0, 500.0)
        mf.box("marker_cap", "plinth_cap", 0.0, 0.0, 120.0, 130.0, 96.0, 520.0)
        mf.text("marker_text", "MERIDIAN TECH PARK", 0.0, 0.0, 90.0, 20.0, (250, 250, 245), yaw=0.0)
    log(f"campus on {block}: wings {'A' if a else '-'}/{'B' if c else '-'}, courtyard planted")
    return a is not None or c is not None or pav


# ------------------------------------------------------------------ lab block
def lab_building(b, clear, rng, block, name):
    """A four-storey laboratory block: white/grey panels, a ribbon of dark glass per floor, a comb of black metal
    fins, a glass atrium and canopy, roof plant, and a walled plant yard with a generator house."""
    cx, cy = block_inner(block)
    fy = front_yaw(block)
    D, W = 2800.0, 4400.0
    fh, lobby, floors = 360.0, 620.0, 4
    H = lobby + floors * fh
    s = find_lot(clear, [(cx, cy)], D, W, H + 500.0, fy, f"lab block on {block}")
    if s is None:
        SKIPPED.append(f"lab block {block}")
        return False
    f = site_frame(b, s)
    plinth(f, s)
    f.box("lab_body", "stone_light", 0.0, 0.0, lobby, H, D, W)
    f.box("lab_core", "stone_light", -(60.0 + 340.0 + 40.0) / 2.0, 0.0, 0.0, lobby, D - 440.0, W)
    ff = f.sub(D / 2.0, 0.0)
    lf = f.sub(0.0, W / 2.0, 90.0)
    rf = f.sub(0.0, -W / 2.0, -90.0)
    for u in (-W / 2.0 + 90.0, -1150.0, 1150.0, W / 2.0 - 90.0):
        ff.box("lab_pier", "stone_white", 24.0, u, 0.0, lobby, 48.0, 160.0)
    shopfront(ff, rng, -1050.0, 1050.0, 0.0, lobby - 40.0, interior="interior_lab", frame="black", recess=60.0,
              room=340.0, sill=20.0, door_at=0.0)
    ff.box("lab_band0", "stone_white", 10.0, 0.0, lobby - 40.0, lobby + 16.0, 24.0, W)
    canopy(ff, 0.0, 0.0, lobby - 80.0, 300.0, 1500.0, yaw=90.0, posts=False, edge="steel")
    for k in range(floors):
        z0 = lobby + k * fh
        ff.box("lab_band", "stone_light", 8.0, 0.0, z0, z0 + 80.0, 22.0, W - 40.0)
        ff.box("lab_ribbon", "window_dark", 3.0, 0.0, z0 + 100.0, z0 + fh - 30.0, 3.0, W - 70.0)
        n = int((W - 90.0) / 180.0)
        for i in range(n + 1):
            ff.box("lab_mull", "mullion", 7.0, -W / 2.0 + 45.0 + i * 180.0, z0 + 100.0, z0 + fh - 30.0, 5.0, 8.0)
        for sf in (lf, rf):
            sf.box("lab_band", "stone_light", 8.0, 0.0, z0, z0 + 80.0, 22.0, D - 40.0)
            sf.box("lab_ribbon", "window_dark", 3.0, 0.0, z0 + 100.0, z0 + fh - 30.0, 3.0, D - 70.0)
    nf = int((W - 240.0) / 220.0) + 1
    for i in range(nf):
        u = -W / 2.0 + 120.0 + i * 220.0
        if abs(u) > 820.0:                          # the entrance canopy sits between the middle fins
            ff.box("lab_fin", "dark_metal", 22.0, u, 0.0, H + 150.0, 44.0, 12.0)
    for side in (1.0, -1.0):
        sf = f.sub(0.0, side * W / 2.0, side * 90.0)
        ns = int((D - 240.0) / 220.0) + 1
        for i in range(ns):
            u = -D / 2.0 + 120.0 + i * 220.0
            sf.box("lab_fin", "dark_metal", 22.0, u, 0.0, H + 150.0, 44.0, 12.0)
    bf = f.sub(-D / 2.0, 0.0, 180.0)
    bf.box("lab_service_door", "grille", 3.0, 0.0, 0.0, 320.0, 4.0, 420.0)
    bf.box("lab_service_frame", "dark_metal", 8.0, 0.0, 320.0, 340.0, 10.0, 460.0)
    for u in (-W * 0.3, W * 0.3):
        for k in range(floors + 1):
            z = 100.0 + k * fh
            bf.box("lab_win", "window_dim", 0.6, u, z, z + 150.0, 2.0, 120.0)
    parapet(f, D, W, H, 80.0, mk="stone_light")
    f.box("lab_roof", "roof", 0.0, 0.0, H, H + 12.0, D - 30.0, W - 30.0)
    for lx, ly in ((-700.0, -1200.0), (-700.0, 1200.0), (500.0, 0.0)):
        roof_plant(f, lx, ly, H + 12.0, label="lab")
    f.box("lab_exhaust", "steel", 900.0, -1400.0, H + 12.0, H + 360.0, 90.0, 90.0)
    f.box("lab_exhaust_cap", "grille", 900.0, -1400.0, H + 360.0, H + 390.0, 130.0, 130.0)
    f.box("lab_stair", "stone_white", 900.0, 1400.0, H + 12.0, H + 260.0, 320.0, 280.0)
    f.text("lab_sign", name, D / 2.0 + 48.0, 0.0, lobby + 250.0, 30.0, (240, 245, 245))
    f.light("lab_light", D / 2.0 + 150.0, 0.0, lobby + 80.0, 700.0, 1500.0, (225, 240, 255))
    claim_site(clear, s, 20.0)
    # the plant yard: a louvred generator house, condensers, a fenced pad
    ys = find_lot(clear, [rel(cx, cy, fy, 2300.0, 2400.0)], 900.0, 700.0, 460.0, fy, f"plant house on {block}")
    if ys is not None:
        yf = site_frame(b, ys)
        plinth(yf, ys)
        yf.box("plant_house", "stone_grey", -100.0, 0.0, 0.0, 300.0, 500.0, 640.0)
        yf.box("plant_louvre", "grille", 151.0, 0.0, 40.0, 280.0, 2.0, 560.0)
        yf.box("plant_roof", "roof_metal", -100.0, 0.0, 300.0, 320.0, 540.0, 680.0)
        yf.box("plant_roof_grille", "grille", -100.0, 0.0, 320.0, 330.0, 400.0, 480.0)
        for u in (-180.0, 180.0):
            yf.cyl("condenser", "steel", 300.0, u, 0.0, 90.0, 55.0)
            yf.cyl("condenser_fan", "grille", 300.0, u, 90.0, 94.0, 46.0)
        yf.text("plant_sign", "PLANT", 152.0, 0.0, 200.0, 14.0, (220, 60, 50))
        claim_site(clear, ys, 20.0)
    log(f"lab block on {block}: {floors} storeys, fins, atrium, plant yard, ground {s['mn']:.0f}..{s['mx']:.0f}")
    return True


# ------------------------------------------------------------------ rooftop bar
def rooftop_bar_block(b, clear, rng, block, name):
    """A five-storey glass/stone building with a roof bar: glass rails all round, a lit back bar, counter and
    stools, high tables, a slatted pergola with string lights, planters, lounge seats, heaters and a lit sign."""
    cx, cy = block_inner(block)
    fy = front_yaw(block)
    D = W = 3000.0
    fh, lobby, floors = 340.0, 600.0, 5
    H = lobby + floors * fh
    s = find_lot(clear, [(cx, cy)], D, W, H + 700.0, fy, f"rooftop bar on {block}")
    if s is None:
        SKIPPED.append(f"rooftop bar {block}")
        return False
    f = site_frame(b, s)
    plinth(f, s)
    f.box("bar_body", "stone_white", 0.0, 0.0, lobby, H, D, W)
    f.box("bar_core_g", "stone_white", -(50.0 + 300.0 + 40.0) / 2.0, 0.0, 0.0, lobby, D - 390.0, W)
    for yaw in (0.0, 90.0, 180.0, -90.0):
        ff = f.sub(*rel(0.0, 0.0, yaw, D / 2.0, 0.0), yaw)
        if yaw == 0.0:
            shopfront(ff, rng, -W / 2.0 + 140.0, W / 2.0 - 140.0, 0.0, lobby - 40.0, interior="interior_warm",
                      frame="brass", recess=50.0, room=300.0, sill=25.0, door_at=0.0)
            ff.box("bar_lobby_band", "stone_white", 12.0, 0.0, lobby - 40.0, lobby + 20.0, 28.0, W)
            canopy(ff, 0.0, 0.0, lobby - 80.0, 280.0, 1200.0, yaw=90.0, posts=False, edge="brass")
        else:
            ff.box("bar_wall_win", "window_dim", 2.0, 0.0, 160.0, lobby - 60.0, 3.0, D - 300.0)
        curtain_wall(ff, rng, -D / 2.0 + 90.0, D / 2.0 - 90.0, lobby, H, fh, 170.0, glass="glass_dark",
                     lit="window_lit", lit_share=0.35 if yaw == 0.0 else 0.22, mull="mullion", spandrel="stone_light")
    parapet(f, D, W, H, 40.0)
    # ------------------------------------------------------------------ the roof terrace
    rf = f.sub(0.0, 0.0, 0.0, H + 40.0)
    rf.box("bar_deck", "pavers", 0.0, 0.0, 0.0, 3.0, D - 60.0, W - 60.0)
    for lx, ly, ln, ya in ((D / 2.0 - 50.0, 0.0, W - 140.0, 0.0), (-D / 2.0 + 50.0, 0.0, W - 140.0, 0.0),
                          (0.0, W / 2.0 - 50.0, D - 140.0, 90.0), (0.0, -W / 2.0 + 50.0, D - 140.0, 90.0)):
        glass_rail(rf, lx, ly, ln, ya, 3.0, 110.0)
    # back bar and counter along the -x side
    rf.box("back_bar", "stone_grey", -D / 2.0 + 140.0, 0.0, 3.0, 250.0, 46.0, 1400.0)
    rf.box("back_bar_glow", "soffit_glow", -D / 2.0 + 165.0, 0.0, 120.0, 240.0, 2.0, 1340.0)
    for k, z in enumerate((130.0, 180.0, 230.0)):
        rf.box("bottle_shelf", "brass", -D / 2.0 + 170.0, 0.0, z, z + 3.0, 26.0, 1300.0)
        n = 15
        for i in range(n):
            u = -600.0 + 1200.0 * i / (n - 1)
            hgt = rng.uniform(14.0, 22.0)
            rf.cyl("bottle", "glass", -D / 2.0 + 170.0, u, z + 3.0, z + 3.0 + hgt, rng.uniform(3.0, 5.0))
    rf.box("bar_base", "stone_grey", -D / 2.0 + 420.0, 0.0, 3.0, 104.0, 130.0, 1400.0)
    rf.box("bar_top", "table_top", -D / 2.0 + 420.0, 0.0, 104.0, 112.0, 210.0, 1480.0)
    rf.box("bar_face", "soffit_glow", -D / 2.0 + 352.0, 0.0, 16.0, 96.0, 4.0, 1340.0)
    for i in range(6):
        u = -625.0 + i * 250.0
        rf.cyl("stool_foot", "steel", -D / 2.0 + 620.0, u, 3.0, 6.0, 18.0)
        rf.cyl("stool_stem", "steel", -D / 2.0 + 620.0, u, 6.0, 68.0, 4.0)
        rf.cyl("stool_seat", "chair", -D / 2.0 + 620.0, u, 68.0, 76.0, 21.0)
    # high tables with stools
    for tx, ty in ((0.0, 700.0), (0.0, -700.0), (600.0, 0.0), (600.0, 700.0), (600.0, -700.0)):
        rf.cyl("htop_foot", "black", tx, ty, 3.0, 6.0, 20.0)
        rf.cyl("htop_stem", "black", tx, ty, 6.0, 100.0, 3.0)
        rf.cyl("htop_top", "table_top", tx, ty, 100.0, 106.0, 32.0)
        for k in range(3):
            a = k * 120.0 + rng.uniform(-15.0, 15.0)
            sx, sy = rel(tx, ty, a, 55.0, 0.0)
            rf.cyl("stool_stem", "steel", sx, sy, 6.0, 66.0, 3.0)
            rf.cyl("stool_seat", "chair", sx, sy, 66.0, 72.0, 16.0)
    # pergola over the front-right corner, string lights under it
    px0, px1, py0, py1 = 300.0, 1200.0, -1100.0, 1100.0
    for px in (px0, px1):
        for py in (py0, py1):
            rf.box("perg_post", "black", px, py, 3.0, 300.0, 12.0, 12.0)
    for py in (py0, py1):
        rf.box("perg_beam", "black", (px0 + px1) / 2.0, py, 300.0, 322.0, px1 - px0 + 60.0, 10.0)
    for px in (px0, px1):
        rf.box("perg_beam", "black", px, 0.0, 300.0, 322.0, 10.0, py1 - py0 + 60.0)
    ny = int((py1 - py0) / 42.0)
    for i in range(ny + 1):
        y = py0 + (py1 - py0) * i / ny
        rf.box("perg_slat", "black", (px0 + px1) / 2.0, y, 322.0, 328.0, px1 - px0 + 80.0, 5.0)
    string_lights(rf, px0 + 60.0, py0 + 80.0, px0 + 60.0, py1 - 80.0, 290.0, sag=35.0, n=12)
    string_lights(rf, px1 - 60.0, py0 + 80.0, px1 - 60.0, py1 - 80.0, 290.0, sag=35.0, n=12)
    for i in range(3):
        y = -700.0 + i * 700.0
        rf.box("perg_table_top", "table_top", (px0 + px1) / 2.0, y, 100.0, 104.0, 90.0, 220.0)
        rf.cyl("perg_table_stem", "black", (px0 + px1) / 2.0, y, 3.0, 100.0, 3.0)
    # planters, lounge seats, heaters
    for lx, ly, ln, ya in ((-1250.0, -900.0, 900.0, 90.0),
                          (1250.0, -900.0, 900.0, 90.0),
                          (1250.0, 900.0, 600.0, 0.0)):
        pf = rf.sub(lx, ly, ya, 3.0)
        planter_bed(pf, rng, 0.0, 0.0, 0.0, ln, 70.0, flowers="flower_white")
    for lx, ly, ya in ((100.0, 1150.0, 180.0), (100.0, -1150.0, 0.0)):
        lf = rf.sub(lx, ly, ya, 3.0)
        lf.box("lounge_base", "stone_light", 0.0, 0.0, 0.0, 36.0, 200.0, 90.0)
        lf.box("lounge_cushion", "white", 0.0, 0.0, 36.0, 46.0, 190.0, 80.0)
        lf.box("lounge_back", "stone_light", -90.0, 0.0, 36.0, 85.0, 20.0, 90.0)
        lf.box("lounge_arm", "stone_light", 0.0, 0.0, 36.0, 55.0, 200.0, 8.0)
    for lx, ly in ((1000.0, 800.0), (1000.0, -800.0), (-300.0, -1100.0)):
        rf.cyl("heater_pole", "black", lx, ly, 3.0, 210.0, 4.0)
        rf.cyl("heater_head", "black", lx, ly, 210.0, 230.0, 16.0)
        rf.cyl("heater_glow", "bulb", lx, ly, 200.0, 210.0, 10.0)
    rf.box("bar_core", "stone_light", -D / 2.0 + 420.0, W / 2.0 - 420.0, 3.0, 400.0, 620.0, 620.0)
    rf.box("bar_core_glass", "window_lit", -767.0, W / 2.0 - 420.0, 3.0, 380.0, 2.0, 500.0)
    rf.box("bar_sign_panel", "black", -763.0, W / 2.0 - 420.0, 340.0, 560.0, 8.0, 560.0)
    rf.text("bar_sign", name, -751.0, W / 2.0 - 420.0, 480.0, 26.0, (255, 225, 185), yaw=0.0)
    for lx, ly in ((500.0, 0.0), (-500.0, 800.0), (-500.0, -800.0), (900.0, 0.0)):
        rf.light("bar_light", lx, ly, 260.0, 420.0, 1000.0, (255, 200, 150))
    claim_site(clear, s, 20.0)
    log(f"rooftop bar on {block}: {floors} storeys, roof terrace, ground {s['mn']:.0f}..{s['mx']:.0f}")
    return True


# ------------------------------------------------------------------ food hall
def food_hall_block(b, clear, rng, block, name, stall_names):
    """A long steel-and-glass market hall: a glass front with a portal and canopy, a clerestory over the ridge,
    stalls along both walls with counters, hoods, awnings and signs, a mezzanine, communal tables and pendants."""
    cx, cy = block_inner(block)
    fy = front_yaw(block)
    D, W = 3600.0, 5200.0
    H = 1500.0
    s = find_lot(clear, [(cx, cy)], D, W, H + 520.0, fy, f"food hall on {block}")
    if s is None:
        SKIPPED.append(f"food hall {block}")
        return False
    f = site_frame(b, s)
    plinth(f, s)
    f.box("hall_base", "stone_white", 0.0, 0.0, 0.0, 90.0, D, W)
    f.box("hall_floor", "interior_floor", 0.0, 0.0, 90.0, 94.0, D - 120.0, W - 120.0)
    ff = f.sub(D / 2.0, 0.0)
    for u in (-W / 2.0 + 70.0, -W / 2.0 + 700.0, W / 2.0 - 700.0, W / 2.0 - 70.0):
        ff.box("hall_pier", "stone_white", 20.0, u, 0.0, H, 40.0, 120.0)
    for u0, u1 in ((-W / 2.0 + 130.0, -W / 2.0 + 640.0), (-W / 2.0 + 760.0, -180.0),
                   (180.0, W / 2.0 - 760.0), (W / 2.0 - 640.0, W / 2.0 - 130.0)):
        shopfront(ff, rng, u0, u1, 90.0, H - 80.0, interior="interior_warm", frame="black", recess=40.0,
                  room=300.0, sill=20.0)
    ff.box("hall_portal_glass", "glass", -2.0, 0.0, 90.0, 420.0, 2.0, 300.0)
    ff.box("hall_portal_frame", "black", 4.0, 0.0, 420.0, 440.0, 18.0, 340.0)
    ff.box("hall_sign_band", "black", 4.0, 0.0, 440.0, 560.0, 16.0, 340.0)   # the hall sign mounts on this band
    for sy in (-1.0, 1.0):
        ff.box("hall_portal_jamb", "black", 4.0, sy * 155.0, 90.0, 420.0, 16.0, 14.0)
    canopy(ff, 0.0, 0.0, 470.0, 300.0, 800.0, yaw=90.0, posts=False, edge="steel")
    # roof: a flat metal deck with a raised glass clerestory along the ridge (ridge along y)
    f.box("hall_roof", "roof_metal", 0.0, 0.0, H - 40.0, H, D, W)
    f.box("hall_eave", "steel", 0.0, 0.0, H, H + 30.0, D + 40.0, W + 40.0)
    f.box("clere_base", "steel", 0.0, 0.0, H + 30.0, H + 70.0, 780.0, W - 560.0)
    for sx in (-1.0, 1.0):
        cf = f.sub(sx * 380.0, 0.0, 0.0 if sx > 0 else 180.0)
        curtain_wall(cf, rng, -W / 2.0 + 320.0, W / 2.0 - 320.0, H + 70.0, H + 470.0, 400.0, 200.0, glass="glass",
                     lit="window_lit", lit_share=0.5, mull="mullion", spandrel="steel")
    f.box("clere_cap", "steel", 0.0, 0.0, H + 480.0, H + 520.0, 880.0, W - 520.0)
    for sx in (-1.0, 1.0):                         # solar arrays on the flat roof deck either side of the clerestory
        for i in range(3):
            for j in range(8):
                px = sx * (700.0 + i * 330.0)
                py = -1750.0 + j * 500.0
                f.box("solar_rail", "steel", px, py, H, H + 25.0, 8.0, 300.0)
                f.boxc("solar_panel", "screen", px, py, H + 75.0, 280.0, 280.0, 3.0, pitch=sx * 28.0)
    bump("solar panels", 48)
    # interior: support columns
    for i in range(5):
        for j in (-1.0, 1.0):
            f.box("hall_column", "steel", -1200.0 + i * 600.0, j * 1500.0, 94.0, H - 40.0, 26.0, 26.0)
    for j in (-1.0, 1.0):
        f.box("hall_ceiling_glow", "soffit_glow", 0.0, j * 900.0, H - 44.0, H - 40.0, D - 700.0, 90.0)
    f.box("mez_under_glow", "soffit_glow", -D / 2.0 + 650.0, 0.0, 646.0, 650.0, 900.0, W - 500.0)
    # stalls along both long walls, warm and lit
    for side in (-1.0, 1.0):
        sf = f.sub(0.0, side * (W / 2.0 - 120.0), -90.0 * side)
        for i in range(6):
            uc = -1000.0 + i * 400.0
            nm = stall_names.pop()
            sf.box("stall_back", "interior_warm", -80.0, uc, 94.0, 470.0, 12.0, 360.0)
            sf.box("stall_back_glow", "soffit_glow", -60.0, uc, 300.0, 440.0, 4.0, 340.0)
            sf.box("stall_counter", "stone_white", 40.0, uc, 94.0, 200.0, 80.0, 360.0)
            sf.box("stall_top", "table_top", 45.0, uc, 200.0, 206.0, 100.0, 380.0)
            sf.box("stall_front", "black", 80.0, uc, 94.0, 200.0, 4.0, 340.0)
            sf.box("stall_hood", "steel", 0.0, uc, 340.0, 396.0, 120.0, 330.0)
            sf.box("stall_hood_edge", "mullion_light", 60.0, uc, 340.0, 348.0, 2.0, 330.0)
            sf.boxc("stall_awning", "awning", 95.0, uc, 300.0, 230.0, 350.0, 3.0, pitch=-16.0)
            sf.text("stall_sign", nm, 30.0, uc, 250.0, 15.0, (255, 232, 195))
            sf.box("stall_shelf", "steel", -50.0, uc, 220.0, 224.0, 30.0, 320.0)
            for k in range(4):
                sf.cyl("stall_jar", rng.choice(("glass", "flower_red", "flower_white")), -50.0,
                       uc - 120.0 + k * 80.0, 224.0, 244.0, 8.0)
    # mezzanine at the back (-x) with a glass rail and a stair
    f.box("mez_slab", "concrete", -D / 2.0 + 650.0, 0.0, 650.0, 680.0, 1100.0, W - 260.0)
    f.box("mez_floor", "interior_floor", -D / 2.0 + 650.0, 0.0, 680.0, 682.0, 1060.0, W - 300.0)
    f.box("mez_rail_glass", "glass", -D / 2.0 + 1200.0, 0.0, 682.0, 790.0, 2.0, W - 380.0)
    f.box("mez_rail_cap", "steel", -D / 2.0 + 1200.0, 0.0, 790.0, 796.0, 6.0, W - 380.0)
    for i in range(13):
        zt = 680.0 - (i + 1) * (680.0 - 94.0) / 13.0
        f.box("mez_step", "concrete", -600.0 + 17.0 + i * 34.0, W / 2.0 - 700.0, zt, zt + 46.0, 34.0, 260.0)
    # communal tables with benches
    for i in range(3):
        for j in range(2):
            tx = -500.0 + i * 850.0
            ty = -900.0 + j * 1800.0
            f.box("comm_top", "table_top", tx, ty, 160.0, 168.0, 900.0, 110.0)
            f.box("comm_leg", "black", tx - 400.0, ty, 94.0, 160.0, 12.0, 80.0)
            f.box("comm_leg", "black", tx + 400.0, ty, 94.0, 160.0, 12.0, 80.0)
            for sy in (-1.0, 1.0):
                f.box("comm_bench", "bench_wood", tx, ty + sy * 90.0, 130.0, 136.0, 860.0, 34.0)
                f.box("comm_bench_leg", "black", tx - 380.0, ty + sy * 90.0, 94.0, 130.0, 10.0, 28.0)
                f.box("comm_bench_leg", "black", tx + 380.0, ty + sy * 90.0, 94.0, 130.0, 10.0, 28.0)
    # pendant lamps over the tables
    for i in range(3):
        for j in range(2):
            lx, ly = -500.0 + i * 850.0, -900.0 + j * 1800.0
            f.cyl("pendant_cord", "black", lx, ly, 700.0, H - 40.0, 0.8)
            f.cyl("pendant_shade", "steel", lx, ly, 640.0, 700.0, 26.0)
            f.ell("pendant_bulb", "bulb", lx, ly, 632.0, 9.0, 9.0, 10.0)
    f.box("hall_bar", "stone_grey", -300.0, W / 2.0 - 900.0, 94.0, 210.0, 700.0, 150.0)
    f.box("hall_bar_top", "brass", -300.0, W / 2.0 - 900.0, 210.0, 218.0, 740.0, 180.0)
    ff.text("hall_sign", name, 13.5, 0.0, 500.0, 34.0, (250, 240, 220))
    f.light("hall_light", 0.0, 0.0, 900.0, 900.0, 2200.0, (255, 220, 175))
    claim_site(clear, s, 20.0)
    log(f"food hall on {block}: glass hall, 12 stalls, mezzanine, ground {s['mn']:.0f}..{s['mx']:.0f}")
    return True


# ------------------------------------------------------------------ central park: the long water
def tech_park_block(b, clear, rng, block, name):
    """The central park: a raised stone terrace with a long reflecting pool (coping, water, jets), benches and
    lanterns facing it, a glass pavilion with a green roof, planted borders and steps down; walks out to the four
    streets through lawns with tree groups, clipped hedges, flower beds and lamps."""
    cx, cy = block_inner(block)
    TW, TD = 3400.0, 4600.0
    s = find_lot(clear, [(cx, cy)], TW, TD, 620.0, 0.0, f"park terrace on {block}", slope=250.0)
    if s is None:
        SKIPPED.append(f"park {block}")
        return False
    f = site_frame(b, s)
    plinth(f, s)
    f.box("terrace_pave", "pavers_light", 0.0, 0.0, 0.0, 2.0, TW, TD)
    pw, plen = 800.0, 3000.0
    f.box("pool_bed", "concrete_dark", 0.0, 0.0, 2.0, 22.0, pw, plen)
    f.box("pool_water", "water", 0.0, 0.0, 22.0, 34.0, pw - 8.0, plen - 8.0)
    f.box("pool_coping", "stone_trim", pw / 2.0 + 25.0, 0.0, 2.0, 42.0, 50.0, plen + 100.0)
    f.box("pool_coping", "stone_trim", -pw / 2.0 - 25.0, 0.0, 2.0, 42.0, 50.0, plen + 100.0)
    f.box("pool_coping", "stone_trim", 0.0, plen / 2.0 + 25.0, 2.0, 42.0, pw, 50.0)
    f.box("pool_coping", "stone_trim", 0.0, -plen / 2.0 - 25.0, 2.0, 42.0, pw, 50.0)
    for i in range(9):
        y = -plen / 2.0 + 170.0 + i * (plen - 340.0) / 8.0
        f.cyl("pool_jet", "jet", 0.0, y, 34.0, 62.0, 2.2)
        f.ell("pool_jet_head", "water", 0.0, y, 62.0, 7.0, 7.0, 4.0)
    bump("park pools")
    # a stone footbridge across the middle of the pool
    f.box("bridge_deck", "stone_trim", 0.0, 0.0, 44.0, 58.0, pw + 400.0, 320.0)
    for sy in (-1.0, 1.0):
        f.box("bridge_rail", "black", 0.0, sy * 150.0, 58.0, 150.0, pw + 400.0, 6.0)
        n = int((pw + 400.0) / 120.0)
        for i in range(n + 1):
            f.box("bridge_post", "black", -pw / 2.0 - 200.0 + (pw + 400.0) * i / n, sy * 150.0, 58.0, 150.0, 6.0, 6.0)
    bump("bridges")
    for sy in (-1.0, 1.0):
        for u in (-1000.0, 0.0, 1000.0):
            if u == 0.0:
                continue
            z = 2.0
            bench(f, sy * (pw / 2.0 + 300.0), u, z, 0.0 if sy > 0 else 180.0)
    for lx, ly in ((-TW / 2.0 + 100.0, -TD / 2.0 + 100.0), (-TW / 2.0 + 100.0, TD / 2.0 - 100.0),
                   (TW / 2.0 - 100.0, -TD / 2.0 + 100.0), (TW / 2.0 - 100.0, TD / 2.0 - 100.0)):
        lamp_post(f, lx, ly, 2.0)
    # the glass pavilion on the terrace, facing the pool (no extra clearance: it stands on the claimed terrace)
    pf = f.sub(1000.0, 1800.0, -90.0, 2.0)
    pf.box("pav_base", "stone_white", 0.0, 0.0, 0.0, 40.0, 700.0, 900.0)
    ff = pf.sub(350.0, 0.0, 0.0)
    shopfront(ff, rng, -380.0, 380.0, 40.0, 400.0, interior="interior_cafe", frame="black", recess=40.0,
              room=220.0, sill=20.0, door_at=0.0)
    pf.box("pav_roof", "roof_green", 0.0, 0.0, 400.0, 450.0, 780.0, 980.0)
    pf.box("pav_roof_edge", "stone_trim", 0.0, 0.0, 388.0, 402.0, 800.0, 1000.0)
    pf.text("pav_sign", "The Pavilion", 366.0, 0.0, 330.0, 18.0, (255, 235, 205))
    pf.light("pav_light", 200.0, 0.0, 300.0, 300.0, 800.0)
    bump("pavilions")
    # planted borders on the terrace: the 90 degree turn runs them along the side borders, so each 32 m hedge
    # stays inside the terrace (x +-1700, y +-2300) instead of crossing the pool and the footbridge
    for lx, ly, ln, ya in ((-TW / 2.0 + 180.0, 0.0, 3200.0, 90.0), (TW / 2.0 - 180.0, 0.0, 3200.0, 90.0)):
        hedge(f.sub(lx, ly, ya, 2.0), rng, 0.0, 0.0, 0.0, ln, 70.0, 85.0)
    for i in range(6):
        y = -1800.0 + i * 720.0
        for sx in (-1.0, 1.0):
            f.ell("border_shrub", "box_leaf", sx * (TW / 2.0 - 320.0), y, 52.0, 55.0, 55.0, 42.0)
            f.ell("border_flower", "flower_white", sx * (TW / 2.0 - 320.0), y + 90.0, 28.0, 20.0, 18.0, 12.0)
    claim_site(clear, s)
    # steps down toward the entrance side (after the terrace is claimed, so it never blocks its own steps)
    fr = site_frame(b, s)
    steps_down(fr.sub(0.0, 0.0, -90.0), clear, dict(s, w=s["d"], d=s["w"]), 1.0, 420.0, what=f"park steps {block}")
    # walks out to the four streets through the lawns
    gf = Frame(b, cx, cy, 0.0, 0.0)
    edge = HALF + OP.EDGE_KEEP - LINE_KEEP
    for a in (0.0, 90.0, 180.0, 270.0):
        wf = Frame(b, cx, cy, 0.0, a)
        half = TW / 2.0 if a in (0.0, 180.0) else TD / 2.0
        pave_strip(b, clear, wf, half + RIM + 30.0, PAVE_LINE, -320.0, 320.0, mk="pavers_light", tile=300.0)
        for d in range(int(half + 900.0), int(edge - 300.0), 900):
            for sgn in (-1.0, 1.0):
                z = spot_ok(clear, wf, float(d), sgn * 560.0, 110.0, 110.0, 1100.0, f"park walk tree {block}")
                if z is not None:
                    tree(Frame(b, *wf.world(float(d), sgn * 560.0), z, a), rng, 0.0, 0.0, 0.0,
                         rng.uniform(900.0, 1150.0), leaf=rng.choice(("leaf", "leaf2")))
                z = spot_ok(clear, wf, float(d) + 450.0, sgn * 420.0, 100.0, 35.0, 100.0, f"park walk bench {block}")
                if z is not None and sgn > 0:
                    bench(Frame(b, *wf.world(float(d) + 450.0, sgn * 420.0), z, a), 0.0, 0.0, 0.0, 90.0)
            if d + 450.0 < edge - 400.0:
                z = spot_ok(clear, wf, float(d) + 450.0, -420.0, 30.0, 30.0, 470.0, f"park walk lamp {block}")
                if z is not None:
                    lamp_post(Frame(b, *wf.world(float(d) + 450.0, -420.0), z, a), 0.0, 0.0, 0.0)
    # lawn round the terrace and between the walks (four quadrants, split round the terrace)
    for qx in (-1.0, 1.0):
        for qy in (-1.0, 1.0):
            xa, xb = sorted((qx * 320.0, qx * PAVE_LINE))
            ya, yb = sorted((qy * (TD / 2.0 + RIM), qy * PAVE_LINE))
            pave_strip(b, clear, gf, xa, xb, ya, yb, mk="lawn", tile=400.0)
            xa2, xb2 = sorted((qx * (TW / 2.0 + RIM), qx * PAVE_LINE))
            ya2, yb2 = sorted((qy * 320.0, qy * (TD / 2.0 + RIM)))
            pave_strip(b, clear, gf, xa2, xb2, ya2, yb2, mk="lawn", tile=400.0)
            for i in range(3):
                lx = qx * rng.uniform(TW / 2.0 + 900.0, edge - 700.0)
                ly = qy * rng.uniform(TD / 2.0 + 900.0, edge - 700.0)
                z = spot_ok(clear, gf, lx, ly, 130.0, 130.0, 1250.0, f"park lawn tree {block}")
                if z is not None:
                    tree(Frame(b, cx + lx, cy + ly, z, 0.0), rng, 0.0, 0.0, 0.0, rng.uniform(950.0, 1250.0),
                         leaf=rng.choice(("leaf", "leaf2")), grate=False)
                z = flat_spot(clear, gf, lx + qx * 300.0, ly - qy * 300.0, 380.0, 90.0, 100.0,
                              f"park flower bed {block}", slope=80.0)
                if z is not None:
                    planter_bed(Frame(b, cx + lx + qx * 300.0, cy + ly - qy * 300.0, z, 0.0), rng,
                                0.0, 0.0, 0.0, 380.0, 90.0, flowers="flower_red" if i % 2 else "flower_white")
    sz = spot_ok(clear, gf, -(edge - 500.0), 700.0, 60.0, 260.0, 150.0, f"park sign {block}")
    if sz is not None:
        sm = Frame(b, *gf.world(-(edge - 500.0), 700.0), sz, 180.0)
        sm.box("park_base", "plinth", 0.0, 0.0, 0.0, 22.0, 140.0, 540.0)
        sm.box("park_body", "stone_white", 0.0, 0.0, 22.0, 120.0, 80.0, 500.0)
        sm.box("park_cap", "plinth_cap", 0.0, 0.0, 120.0, 130.0, 96.0, 520.0)
        sm.text("park_text", name, 0.0, 0.0, 90.0, 20.0, (250, 250, 245), yaw=0.0)
    log(f"park on {block}: long reflecting pool on a stone terrace, pavilion, walks, lawns, trees")
    return True


# ------------------------------------------------------------------ forecourt band
def forecourt(b, clear, rng, block, side, yaw, use, entrance, inner=FACE):
    """One side's 15 m band between the block and the street line: pale paving from the block's building
    surrounds (inner) out to job 112's sidewalk, an allee of street trees, linear planters, benches, bike hoops and
    cafe tables in front of the food hall and bar."""
    cx, cy = block_inner(block)
    f = Frame(b, cx, cy, 0.0, yaw)
    line = OP.EDGE_KEEP + HALF - LINE_KEEP
    face = inner
    pave_strip(b, clear, f, face, PAVE_LINE, -min(inner, FACE), min(inner, FACE))
    u = -HALF + 450.0
    k = 0
    while u < HALF - 300.0:
        if k % 2 == 0 and (not entrance or abs(u) > 900.0):
            lx = line - 160.0
            z = spot_ok(clear, f, lx, u, 120.0, 120.0, 1150.0, f"street tree {block}")
            if z is not None:
                tree(Frame(b, *f.world(lx, u), z, yaw), rng, 0.0, 0.0, 0.0, rng.uniform(850.0, 1050.0),
                     leaf=rng.choice(("leaf", "leaf2")))
        u += 450.0
        k += 1
    u = -HALF + 500.0
    j = 0
    while u < HALF - 400.0:
        if not entrance or abs(u) > 800.0:
            z = spot_ok(clear, f, line - 760.0, u, 40.0, 300.0, 120.0, f"planter {block}")
            if z is not None:
                planter_bed(Frame(b, *f.world(line - 760.0, u), z, yaw + 90.0), rng, 0.0, 0.0, 0.0, 600.0, 70.0,
                            flowers="flower_white" if j % 2 else "flower_red")
            if use in ("food_hall", "rooftop_bar") and j % 3 == 2:
                for du in (-160.0, 160.0):
                    zc = spot_ok(clear, f, line - 1050.0, u + du, 110.0, 110.0, 290.0, f"cafe table {block}")
                    if zc is not None:
                        bistro_set(Frame(b, *f.world(line - 1050.0, u + du), zc, yaw), rng, 0.0, 0.0, 0.0,
                                   chairs=rng.choice((2, 3, 4)))
        u += 750.0
        j += 1
    for u in (-HALF + 1350.0, -HALF + 450.0, HALF - 450.0, HALF - 1350.0):
        z = spot_ok(clear, f, line - 420.0, u, 100.0, 60.0, 130.0, f"bench {block}")
        if z is not None:
            bench(Frame(b, *f.world(line - 420.0, u), z, yaw), 0.0, 0.0, 0.0, 180.0)
    if entrance:
        for u in (-450.0, 450.0):
            z = spot_ok(clear, f, line - 450.0, u, 40.0, 60.0, 110.0, f"bike hoop {block}")
            if z is not None:
                bf = Frame(b, *f.world(line - 450.0, u), z, yaw + 90.0)
                bf.box("bike_hoop", "steel", 0.0, 0.0, 0.0, 110.0, 6.0, 6.0)
                bf.box("bike_hoop", "steel", 0.0, 0.0, 110.0, 116.0, 6.0, 70.0)
                bf.box("bike_hoop", "steel", 0.0, 35.0, 0.0, 110.0, 6.0, 6.0)
                bf.box("bike_hoop", "steel", 0.0, -35.0, 0.0, 110.0, 6.0, 6.0)


def corner_piece(b, clear, rng, block, k, inner=FACE):
    """Each block corner's square: paving, a pair of clipped cones and a specimen tree."""
    cx, cy = block_inner(block)
    sx, sy = ((1, 1), (1, -1), (-1, -1), (-1, 1))[k]
    f = Frame(b, cx, cy, 0.0, 0.0)
    a0 = inner
    a1 = HALF + OP.EDGE_KEEP - LINE_KEEP
    xs = sorted((sx * a0, sx * PAVE_LINE))
    ys = sorted((sy * a0, sy * PAVE_LINE))
    pave_strip(b, clear, f, xs[0], xs[1], ys[0], ys[1])
    lx, ly = sx * (a0 + a1) / 2.0, sy * (a0 + a1) / 2.0
    z = spot_ok(clear, f, lx, ly, 140.0, 140.0, 1200.0, f"corner tree {block}")
    if z is not None:
        tree(Frame(b, cx + lx, cy + ly, z, 0.0), rng, 0.0, 0.0, 0.0, 1150.0, leaf="leaf2")
    for du in (-260.0, 260.0):
        z = spot_ok(clear, f, lx + du * sx, ly - 220.0 * sy, 55.0, 55.0, 260.0, f"corner cone {block}")
        if z is not None:
            topiary(Frame(b, cx + lx + du * sx, cy + ly - 220.0 * sy, z, 0.0), 0.0, 0.0, 0.0, kind=1, size=1.1)


# ------------------------------------------------------------------ uses per block
def assign_uses(blocks):
    """Whole blocks per use from THEMES (each use with a share above zero gets one at least; the rest by largest
    remainder), placed by a fixed seed so a re-run gives the same district. The park is then swapped onto the
    block nearest the district centre, so the central park stays central."""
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
    if counts.get("park"):
        centre = DP.DISTRICTS[THEME]["centre"]
        central = min(blocks, key=lambda bl: math.hypot(block_inner(bl)[0] - centre[0],
                                                       block_inner(bl)[1] - centre[1]))
        pb = next(bl for bl in blocks if out[bl] == "park")
        out[pb], out[central] = out[central], out[pb]
    return out, counts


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
            if use == "park":
                ok = tech_park_block(local, clear, rng, block, pools["park"].pop())
            else:
                ok = False
                if use == "glass_campus":
                    ok = build_campus(local, clear, rng, block, pools)
                elif use == "lab_block":
                    ok = lab_building(local, clear, rng, block, pools["lab"].pop())
                elif use == "rooftop_bar":
                    ok = rooftop_bar_block(local, clear, rng, block, pools["bar"].pop())
                elif use == "food_hall":
                    ok = food_hall_block(local, clear, rng, block, pools["food"].pop(), pools["stall"])
                elif use == "parking":
                    ok = hangout_plaza(local, clear, rng, block, pools["plaza"].pop())
                fy = front_yaw(block)
                inner = BAND_INNER.get(use, FACE)
                for side, yaw in side_yaws(fy).items():
                    forecourt(local, clear, rng, block, side, yaw, use, entrance=(side == "front"), inner=inner)
                for k in range(4):
                    corner_piece(local, clear, rng, block, k, inner=inner)
                log(f"{use} on {block}: {'built' if ok else 'skipped'}")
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
