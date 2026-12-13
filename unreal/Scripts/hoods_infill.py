"""fix2_hoods_infill: second fix on hoods_infill.py (job 84), main branch (job 133 of the office swarm).

SWARM.md fix job 133, word for word:
"133 fix2_hoods_infill (hoods_infill.py): build_school() claims the school site out to local x 370 before
school_yard(), but the play court starts at x 350 and level_pad() checks it with a 10 cm margin, so the court is
always rejected. Start the court past the claim (x 390 or more) or check it before the school claim."

What this script is: the job 84 neighborhoods infill build (label prefix hdix_, folder
City/Outskirts/Southwest/Infill; engine shapes and existing materials only), as merged on main after the job 128
fix. This second fix starts the play court past the school's claim and clear of the entrance steps' claim, and
widens the walk to match, so the court builds on every school site. Nothing else is changed. Same run contract:
destroys only hdix_* actors at the start, checks every spot with city_clear.Clearance, additions only.

SWARM.md job table, row 84, word for word:
"The neighborhoods: fill skipped lots (townhome rows, a school, a community pool)"

SWARM.md, "Wave 2 (Ryan, Dec 12 night): jobs 80-111, in three layers", word for word (the parts that bind this job):
"1. **District buildings (80-86):** fill what the district jobs left empty. Find empty blocks at run time: a block
   where `city_clear.Clearance` finds no building is empty; never guess. Build on `district_plan.theme_blocks(...)`
   with that district's theme and the same rules as 35-39 (`EDGE_KEEP`, plinths, skip steep lots). If the district's
   own script isn't on main yet, read it on its branch (`swarm/out_north`, `swarm/out_south`, `swarm/out_west`) and
   build against it."

What it builds (label prefix hdix_, folder City/Outskirts/Southwest/Infill; engine shapes and existing materials
only, no new assets). Every block of `district_plan.theme_blocks("neighborhoods")` is checked at run time with
`city_clear.Clearance`: a block with nothing standing in it is empty, and the empty ones (placed in a fixed seed
order) are filled in turn with:
  townhomes: two facing rows of seven modern three-storey townhomes (14 homes) on their own plinths, white render,
      pale stone or grey panel, fins between homes, lit doors with house numbers, big black-framed windows, Juliet
      rails or box frames, roof terraces with planters, tables and pergolas; front gardens with a path, wall, hedge
      and small tree; and a shared garden between the rows with lawn, a tree line, benches and flower beds; plus the
      block's paved and planted ring out to the block line.
  school: a two-storey neighborhood school, 44 m of frontage along the block's inner square: white panel and stone
      with deep punched classroom windows, a recessed double-height glass entrance with a cantilevered lit canopy,
      the school's invented name in lit letters and a clock above it, stone floor bands, a roof terrace parapet and
      rooftop plant. In front: a level play court with painted lines and two basketball hoops, a paved walk to the
      door, a lawn with a small playground, shade trees, benches, a sculpture, a bike rack, bins and flagpole.
  pool: a community aquatic club on one stone plinth: a 25 m six-lane lap pool with stone coping and steps, a raised
      round spa with a jet, a splash pad, a white and glass pool house with a lit front, canopy and invented name, two
      poolside cabanas, sun loungers with umbrellas, planted beds, palms with uplights, bollard lights, a hedge and a
      gated entrance sign.
Every block also gets the neighborhood's street ring (paving out to job 34's sidewalk, palms and street trees in
grates, lamps, benches, racks, bins), the same as out_southwest does, so an infilled block meets its neighbors.
Whites, greys, glass, brushed and black metal; colour only in fabric, flowers and goods.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with hdix_, and nothing else. It never
  moves, hides or deletes anything it did not make. Its "Removes" is nothing.
- Every footprint is checked with city_clear.Clearance before anything is placed (footprint, plinth rim and full
  height) and claimed after: buildings, courts, trees, palms, benches, racks, cabanas. Paving checks each tile. A
  spot that has no ground, is steeper than OP.SLOPE_BUILD or is in the way is skipped and logged. Ground comes
  from Clearance.ground.
- Every building sits on a stone plinth from under the lowest ground of its footprint and rim to a base above the
  highest, so nothing floats or sinks; everything inside a plinth stands on it.
- Buildings stay EDGE_KEEP inside the block line. Ring pieces stay LINE_KEEP inside it, and paving runs to
  PAVE_KEEP inside it, so it meets job 34's sidewalk.
- A block that fails is logged with its traceback and its partial pieces are dropped.
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part, mesh and material). Lights cast no
  shadows.

Run in the live editor (PC session only, after job 39 out_southwest has run):
    py "Scripts/hoods_infill.py"
Log: hoods_infill.txt next to this script.

Fix history (all merged on main):
- job 128: (a) pool_house: the house frame was Frame(b, cx, cy, 30.0, 0.0), i.e. world (-1500, 1600, z 30). It is now
  mf.sub(cx, cy, z=30.0), so the house stands on its pad on the pool's plinth.
- job 128: (b) pool_block: the generic plinth() laid one solid cap over the whole footprint, burying the lap pool
  basin (its body fills the basin too). The pool now stands on pool_plinth(), whose body and cap are each built as
  four boxes round a shaft left open over the basin's outer faces, so the basin walls, floor and water show.
- job 128: (c) spa_pool: the spa body was a solid stone cylinder with the water disc buried inside it. It is now a
  stone floor slab with an elliptical stone wall ring on it; the water, benches, jet and lights sit inside the open
  ring and the water shows from above.
- job 133: school_yard: the play court started at the plinth edge (x 350), inside the school's 20 cm claim checked
  with level_pad's 10 cm margin, so it was always rejected; it also ran into the entrance steps' claim. It now runs
  x 390..3020, y -3020..-500, and the walk is widened to y -500..450 to meet it.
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

P = "hdix_"
FOLDER = "City/Outskirts/Southwest/Infill"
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

# Invented names only (never a real business).
NAMES = {
    "street": ["Larkin Row", "Primrose Mews", "Wyncote Terrace", "Fable Lane", "Juniper Mews", "Calder Row",
               "Hartwell Terrace", "Sorrel Mews", "Avens Row", "Linnet Terrace", "Bramwell Mews", "Tamsin Row",
               "Alder Mews", "Sable Row", "Orchard Lane", "Marlowe Mews"],
    "school": ["Larkspur Elementary", "Sandhaven Elementary", "Bayberry Academy"],
    "pool": ["Sandhaven Aquatic Club", "The Lagoon Pool", "Seabright Swim Club"],
}
# ================================================================== shared district kit (same as out_southwest.py)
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


def pool_plinth(mf, s):
    """The pool's plinth: like plinth(), but the body and the cap are each built as four boxes round a shaft left
    open over the lap pool basin's outer faces (LAP cx +- LAP_W/2, cy +- LAP_D/2), so the basin walls, floor and
    water show instead of being buried in stone. The shaft is drawn 2 cm inside the walls all round, so the walls
    bed into the plinth with no coplanar faces. (Batch.box drops any strip under half a centimetre.)"""
    w, d = s["w"] + 2 * RIM, s["d"] + 2 * RIM
    cx, cy = LAP
    hx, hy = LAP_W / 2.0 - 2.0, LAP_D / 2.0 - 2.0
    zb = s["mn"] - PLINTH_BELOW - s["base"]
    for w2, d2, z0, z1, label, mk in ((w, d, zb, -6.0, "plinth", "plinth"),
                                      (w + 8.0, d + 8.0, -6.0, 0.5, "plinth_cap", "plinth_cap")):
        mf.box(label, mk, 0.0, (-d2 / 2.0 + cy - hy) / 2.0, z0, z1, w2, (cy - hy) - (-d2 / 2.0))
        mf.box(label, mk, 0.0, (cy + hy + d2 / 2.0) / 2.0, z0, z1, w2, (d2 / 2.0) - (cy + hy))
        mf.box(label, mk, (-w2 / 2.0 + cx - hx) / 2.0, cy, z0, z1, (cx - hx) - (-w2 / 2.0), 2 * hy)
        mf.box(label, mk, (cx + hx + w2 / 2.0) / 2.0, cy, z0, z1, (w2 / 2.0) - (cx + hx), 2 * hy)


def steps_down(f, clear, s, side_y, width, lx=0.0, what="steps", join=False):
    """Steps from the plinth edge at local y = side_y (the -y or +y face) down to the ground in front, when the
    base stands more than 25 cm above it. Treads 34 cm, risers up to 17 cm. The flight's length follows the ground:
    the drop is measured at its foot, which moves out as the flight grows. More than 24 risers: capped at 24, or
    with join=True skipped and logged."""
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
        f.rod("tree_limb", bark, lx + dx, ly + dy, z0 + h * 0.52, ln, r0 * 0.38, yaw=a,
              pitch=-55.0 + rng.uniform(-8, 8))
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
        bf.box("bench_slat", "bench_wood", 22.0 + k * 2.0, 0.0, 58.0 + k * 16.0, 68.0 + k * 16.0, 3.0, 180.0)
    for sy in (-80.0, 80.0):
        bf.box("bench_frame", "black", 0.0, sy, 0.0, 46.0, 46.0, 6.0)
        bf.box("bench_frame", "black", 24.0, sy, 46.0, 86.0, 5.0, 6.0)
    bump("benches")


def lamp_post(f, lx, ly, z0, h=420.0):
    """A modern black lamp post: a stepped base, a slim pole, a short arm and a flat LED head with a lit underside."""
    f.cyl("lamp_base", "black", lx, ly, z0 - 2.0, z0 + 30.0, 15.0)
    f.cyl("lamp_base", "black", lx, ly, z0 + 30.0, z0 + 44.0, 10.0)
    f.cyl("lamp_pole", "black", lx, ly, z0 + 42.0, z0 + h, 5.5)
    f.box("lamp_arm", "black", lx + 35.0, ly, z0 + h - 8.0, z0 + h, 80.0, 6.0)
    f.box("lamp_head", "black", lx + 78.0, ly, z0 + h - 14.0, z0 + h - 2.0, 46.0, 20.0)
    f.box("lamp_lens", "bulb", lx + 78.0, ly, z0 + h - 16.0, z0 + h - 14.0, 38.0, 14.0)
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


# ------------------------------------------------------------------ ground-following paving, spots, park parts
def pave_strip(b, clear, f, x0, x1, y0, y1, mk="pavers", tile=300.0):
    """Paving tiles over a local rectangle of frame f, each tilted to the ground under it, sunk to stay closed. A
    tile that would land on something already claimed is split in four, twice over."""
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


def level_pad(b, clear, f, lx, ly, w, d, top, mk, what, max_slope=150.0):
    """A level pad on uneven ground: its top at `top` above the highest ground under it, its underside down past
    the lowest, so no corner floats. Checked and claimed. Returns the top z, or None when skipped."""
    wx, wy = f.world(lx, ly)
    gs = sample_ground(clear, wx, wy, w, d, f.yaw)
    if gs is None or gs[1] - gs[0] > max_slope:
        log(f"skip {what}: {'no ground' if gs is None else f'ground falls more than {max_slope:.0f} cm under it'}")
        return None
    x0, x1, y0, y1 = rect_bounds(wx, wy, w, d, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, gs[0] - 60.0, gs[1] + top + 10.0, margin=10.0, what=what):
        return None
    clear.claim(x0, x1, y0, y1, gs[0] - 60.0, gs[1] + top + 10.0)
    z = gs[1]
    pf = Frame(b, wx, wy, z, f.yaw)
    pf.box(mk, mk, 0.0, 0.0, gs[0] - z - 60.0, top, w, d)
    bump("level pads")
    return z + top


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


def roof_top(mf, rng, w, d, H, parapet_mk="white_panel", garden=False):
    """Roof: membrane, parapet on all four sides, plant boxes, and if garden, planters with small trees, a deck,
    tables and a slim pergola."""
    mf.box("roof", "roof", 0.0, 0.0, H, H + 20.0, w - 10.0, d - 10.0)
    for key, (ff, L) in face_frames(mf, w, d).items():
        ff.box("parapet", parapet_mk if parapet_mk != "glass" else "white_panel", -10.0, 0.0, H, H + 110.0, 20.0,
               L + 20.0)
        ff.box("parapet_cap", "stone_trim", -10.0, 0.0, H + 110.0, H + 116.0, 26.0, L + 26.0)
    mf.box("roof_plant", "roof_metal", -w / 4.0, -d / 5.0, H + 20.0, H + 230.0, min(500.0, w / 3.0),
           min(400.0, d / 4.0))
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


GAP = 30.0             # between neighbours in a row: cornices and parapet caps never meet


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
        f.ell("art_drop", "mullion_light", lx, ly, z + 150.0 * s, 110.0 * s, 70.0 * s, 150.0 * s,
              yaw=rng.uniform(0, 90))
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


def lamp_at(b, clear, f, lx, ly, block, h=420.0):
    z = spot_ok(clear, f, lx, ly, 30.0, 30.0, h + 50.0, f"lamp {block}")
    if z is not None:
        lamp_post(Frame(b, *f.world(lx, ly), z, f.yaw), 0.0, 0.0, 0.0, h)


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


# ================================================================== the neighborhoods
INNER = 6000.0         # a block's buildable square: 90 m less EDGE_KEEP each side
HALF = INNER / 2.0
FACE = HALF + RIM + 50.0
LINE = HALF + OP.EDGE_KEEP - LINE_KEEP      # local x of the block line, less LINE_KEEP
PAVE_LINE = HALF + OP.EDGE_KEEP - PAVE_KEEP  # where the paving stops: it meets job 34's sidewalk at the line
E = 2.0                # paving strips stop this far short of a claim edge
G_FLOOR = 480.0        # ground storey, floor to floor
FH = 320.0             # upper storey, floor to floor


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


# ------------------------------------------------------------------ townhomes
TW = 600.0             # a townhome's width along the row
TG = 340.0             # ground floor, floor to floor
TU = 310.0             # upper floors
T_UNITS = 7            # homes in a row (7 x 6 m = 42 m)
BAR_D = TW * T_UNITS
T_ROW_W = 1900.0       # a row's plot depth (local x): back patio 250, the house 1200, the front garden 450
T_HOUSE = (-700.0, 500.0)   # the house's back and front faces in the row's frame (local x), before any setback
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
                hf.box("pergola_post", "black", px + sx * 150.0, sy * (TW / 2.0 - 40.0), H + 26.0, H + 270.0, 8.0,
                       8.0)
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


# ------------------------------------------------------------------ the school
SCH_H1 = 430.0        # ground storey
SCH_H2 = 350.0        # upper storey
SCH_H = SCH_H1 + SCH_H2
SCH_W = 2600.0        # the school's depth (local x)
SCH_D = 4400.0        # its frontage (local y)
SCH_LOT = (-1100.0, 0.0)   # its centre in the block frame
ENTRY_HALF = 700.0     # the entrance recess is 14 m wide


def school_clock(ff, u, zc, r=62.0):
    """A round clock on a face frame (x out of the face): a brushed-steel case, a white face, black hour marks and
    two hands, all flat against the wall."""
    ff.rod("clock_case", "steel", 3.0, u, zc, 8.0, r, pitch=90.0)
    ff.rod("clock_face", "white_panel", 7.0, u, zc, 2.0, r - 6.0, pitch=90.0)
    for k in range(12):
        a = k * 30.0
        dx, dz = rel(0.0, 0.0, a, r - 16.0, 0.0)
        ff.box("clock_tick", "black", 9.0, u + dx, zc + dz - 1.5, zc + dz + 1.5, 1.5, 3.0, roll=a)
    ff.box("clock_hand", "black", 9.5, u, zc - 2.0, zc + 34.0, 1.0, 3.5)
    ff.box("clock_hand", "black", 9.5, u, zc - 2.0, zc + 24.0, 1.0, 3.5, roll=115.0)


def school_building(b, rng, mf, name):
    """The school itself on its plinth frame mf: side classroom bars either side of a recessed double-height
    entrance, a back bar behind it, punched windows, stone bands, a lit glass lobby with its canopy, name and clock."""
    W, D = SCH_W, SCH_D
    H = SCH_H
    # side bars (full depth) and the back bar behind the recess
    for yc in (-(ENTRY_HALF + (D / 2.0 - ENTRY_HALF) / 2.0), ENTRY_HALF + (D / 2.0 - ENTRY_HALF) / 2.0):
        mf.box("school_bar", "white_panel", 0.0, yc, 0.0, H, W, D / 2.0 - ENTRY_HALF)
    mf.box("school_bar", "white_panel", -125.0, 0.0, 0.0, H, W - 250.0, 2 * ENTRY_HALF)
    # the header over the entrance and the side walls of the recess
    mf.box("school_header", "white_panel", W / 2.0 - 125.0, 0.0, 400.0, H, 250.0, 2 * ENTRY_HALF)
    mf.box("school_recess_side", "stone_white", W / 2.0 - 125.0, -ENTRY_HALF + 5.0, 0.0, 400.0, 250.0, 10.0)
    mf.box("school_recess_side", "stone_white", W / 2.0 - 125.0, ENTRY_HALF - 5.0, 0.0, 400.0, 250.0, 10.0)
    # stone bands on the three outer faces and on the front bars either side of the entrance
    for mk, z0, z1 in (("stone_white", 0.0, 70.0), ("stone_trim", SCH_H1 - 12.0, SCH_H1 + 8.0)):
        for key in ("left", "right", "back"):
            ff, L = face_frames(mf, W, D)[key]
            ff.box("school_band", mk, 1.0, 0.0, z0, z1, 3.0, L)
        for sgn in (-1.0, 1.0):
            yc = sgn * (ENTRY_HALF + (D / 2.0 - ENTRY_HALF) / 2.0)
            mf.sub(W / 2.0, yc, 0.0).box("school_band", mk, 1.0, 0.0, z0, z1, 3.0, D / 2.0 - ENTRY_HALF)
    # the front: classroom windows either side of the entrance, upper windows over them
    for sgn in (-1.0, 1.0):
        yc = sgn * (ENTRY_HALF + (D / 2.0 - ENTRY_HALF) / 2.0)
        ff = mf.sub(W / 2.0, yc, 0.0)
        L = D / 2.0 - ENTRY_HALF - 160.0
        punched(ff, rng, L, 90.0, SCH_H1 - 20.0, SCH_H1 - 110.0, 340.0, 200.0, 230.0, trim="stone_trim",
                lit_share=0.45)
        punched(ff, rng, L, SCH_H1 + 20.0, H - 20.0, SCH_H2 - 40.0, 340.0, 200.0, 210.0, trim="stone_trim",
                lit_share=0.35)
    # side and back faces
    for key in ("left", "right", "back"):
        ff, L = face_frames(mf, W, D)[key]
        punched(ff, rng, L - 250.0, 90.0, SCH_H1 - 20.0, SCH_H1 - 110.0, 360.0, 190.0, 220.0, trim="stone_trim",
                lit_share=0.35)
        punched(ff, rng, L - 250.0, SCH_H1 + 20.0, H - 20.0, SCH_H2 - 40.0, 360.0, 190.0, 200.0,
                trim="stone_trim", lit_share=0.3)
    # the entrance: floor, glowing ceiling, glass wall with doors, lobby behind, canopy, name, clock
    ff = mf.sub(W / 2.0 - 125.0, 0.0, 0.0)      # at the back of the recess, facing out
    mf.box("entry_floor", "pavers_light", W / 2.0 - 125.0, 0.0, 0.5, 3.0, 250.0, 2 * ENTRY_HALF - 20.0)
    mf.box("entry_ceiling", "soffit_glow", W / 2.0 - 125.0, 0.0, 397.0, 400.0, 240.0, 2 * ENTRY_HALF - 20.0)
    mf.box("lobby_back", "int_lobby", W / 2.0 - 240.0, 0.0, 0.0, 400.0, 10.0, 2 * ENTRY_HALF - 40.0)
    curtain_wall(ff, rng, -ENTRY_HALF + 60.0, ENTRY_HALF - 60.0, 0.0, 400.0, 400.0, 260.0, lit_share=0.6,
                 spandrel="int_lobby")
    for sy in (-1.0, 1.0):
        ff.box("door_frame", "black", 6.0, sy * 85.0, 0.0, 330.0, 6.0, 12.0)
        ff.box("door_glass", "glass", 5.0, sy * 85.0, 0.0, 330.0, 2.0, 165.0)
        ff.box("door_pull", "steel", 9.0, sy * 12.0, 95.0, 205.0, 3.0, 5.0)
    ff.box("door_transom", "black", 6.0, 0.0, 330.0, 345.0, 6.0, 340.0)
    canopy(ff, 0.0, 0.0, 415.0, 420.0, 1600.0, posts=False, edge="steel", yaw=90.0)
    ff.box("name_panel", "sign_glow", 421.0, 0.0, 416.0, 440.0, 2.0, 1300.0)
    ff.text("school_name", name.upper(), 423.0, 0.0, 428.0, 30.0, (28, 28, 30))
    school_clock(mf.sub(W / 2.0, 0.0, 0.0), 0.0, 540.0)
    for sgn in (-1.0, 1.0):                     # topiary in stone planters flanking the steps
        topiary(mf, W / 2.0 + 80.0, sgn * 560.0, 0.5, kind=1, size=1.0)
    ff.light("entry_light", 100.0, 0.0, 330.0, 900.0, 900.0, (255, 216, 175))
    roof_top(mf, rng, W, D, H, parapet_mk="white_panel", garden=False)
    for k in range(3):                          # a small solar array on the roof
        mf.box("roof_solar", "window_dark", W / 4.0 - 100.0 + k * 320.0, D / 4.0, H + 40.0, H + 46.0, 280.0, 200.0,
               pitch=-28.0)
        for sy in (-1.0, 1.0):
            mf.box("solar_leg", "steel", W / 4.0 - 100.0 + k * 320.0, D / 4.0 + sy * 90.0, H + 20.0, H + 40.0, 6.0, 6.0)


def basketball_hoop(f, lx, ly, z0, yaw):
    """A school-yard hoop: a black pole, an arm, a white backboard with the key square, a rim and a net."""
    hf = f.sub(lx, ly, yaw, z0)
    hf.cyl("hoop_pole", "black", 0.0, 0.0, -2.0, 390.0, 10.0)
    hf.box("hoop_arm", "black", 60.0, 0.0, 330.0, 336.0, 120.0, 10.0)
    hf.box("backboard", "white_panel", 118.0, 0.0, 280.0, 390.0, 4.0, 180.0)
    hf.box("bb_key", "art_red", 120.5, 0.0, 300.0, 345.0, 1.0, 60.0)
    for k in range(14):                        # the rim: short segments round a 23 cm circle
        a0, a1 = k * 360.0 / 14.0, (k + 1) * 360.0 / 14.0
        x0, y0 = rel(0.0, 0.0, a0, 0.0, 23.0)
        x1, y1 = rel(0.0, 0.0, a1, 0.0, 23.0)
        hf.box("rim", "art_red", 150.0 + (x0 + x1) / 2.0, (y0 + y1) / 2.0, 305.0, 308.0, 4.0,
               math.hypot(x1 - x0, y1 - y0) + 2.0, yaw=math.degrees(math.atan2(y1 - y0, x1 - x0)))
    for k in range(8):                         # the net: eight thin rods from the rim down and in
        a = k * 45.0
        ox, oy = rel(0.0, 0.0, a, 0.0, 23.0)
        hf.rod("net", "white_panel", 150.0 + ox, oy, 278.0, 58.0, 0.6, pitch=-72.0, yaw=a)
    bump("hoops")


def school_yard(b, clear, rng, f, block):
    """The school's front yard: a level painted court with two hoops, a walk to the door, a lawn with a playground,
    shade trees, benches, a sculpture, a bike rack, bins and a flagpole, and paving round the other three sides of
    the plinth out to the block ring."""
    YX = SCH_LOT[0] + SCH_W / 2.0 + RIM                 # the plinth's front edge, 350
    PX0 = SCH_LOT[0] - SCH_W / 2.0 - RIM                # the plinth's back edge, -2550
    PY0, PY1 = SCH_LOT[1] - SCH_D / 2.0 - RIM, SCH_LOT[1] + SCH_D / 2.0 + RIM   # -2350..2350
    # The court starts 40 cm past the plinth's edge: the school's claim reaches x 370 and level_pad checks with a
    # 10 cm margin, so anything from x 350 is rejected (SWARM.md fix job 133). It ends at y -500, clear of the
    # entrance steps: their claim is y -470..470 and their cheek walls reach y -490.
    CX0, CY1 = YX + 40.0, -500.0
    cx, ccy = (CX0 + 3020.0) / 2.0, (-3020.0 + CY1) / 2.0
    cw, cd = 3020.0 - CX0, CY1 + 3020.0
    z = level_pad(b, clear, f, cx, ccy, cw, cd, 4.0, "play_pad", f"play court {block}")
    if z is not None:
        # painted lines on the pad: the boundary, a centre line and a centre circle
        for lx, ly, sx, sy in ((cx, ccy - cd / 2.0 + 4.0, cw - 8.0, 8.0), (cx, ccy + cd / 2.0 - 4.0, cw - 8.0, 8.0),
                              (cx - cw / 2.0 + 4.0, ccy, 8.0, cd - 8.0), (cx + cw / 2.0 - 4.0, ccy, 8.0, cd - 8.0),
                              (cx, ccy, cw - 8.0, 8.0)):
            wx, wy = f.world(lx, ly)
            b.box("court_line", "line_white", wx, wy, z + 1.0, sx, sy, 1.6, yaw=f.yaw)
        n = 20
        for k in range(n):                    # the centre circle
            a0, a1 = k * 360.0 / n, (k + 1) * 360.0 / n
            x0, y0 = rel(0.0, 0.0, a0, 0.0, 240.0)
            x1, y1 = rel(0.0, 0.0, a1, 0.0, 240.0)
            wx, wy = f.world(cx + (x0 + x1) / 2.0, ccy + (y0 + y1) / 2.0)
            b.box("court_line", "line_white", wx, wy, z + 1.0, math.hypot(x1 - x0, y1 - y0) + 4.0, 8.0, 1.6,
                  yaw=math.degrees(math.atan2(y1 - y0, x1 - x0)))
        basketball_hoop(f, cx, -2950.0, z, 90.0)
        basketball_hoop(f, cx, -520.0, z, -90.0)
        bump("courts")
    # the walk to the door, between the court and the lawn
    pave_strip(b, clear, f, YX, 3020.0, CY1, 450.0, mk="pavers_light")
    # the lawn, with the playground's pad cut out of it
    hole = playground(b, clear, f, 2100.0, 1900.0, block)
    lawn_around(b, clear, f, YX, 3020.0, 450.0, 3020.0, hole)
    # paving round the other three sides of the plinth, out to the block ring
    pave_strip(b, clear, f, -3020.0, PX0, -3020.0, 3020.0, mk="pavers")
    pave_strip(b, clear, f, PX0, YX, PY1, 3020.0, mk="pavers")
    pave_strip(b, clear, f, PX0, YX, -3020.0, PY0, mk="pavers")
    for lx, ly in ((1650.0, 900.0), (2700.0, 1100.0), (1600.0, 2650.0)):
        tree_at(b, clear, rng, f, lx, ly, block, h=rng.uniform(700.0, 950.0), half=190.0, what="school tree",
                light=(lx < 2000.0), grate=False)
    for ly in (700.0, -700.0):
        tz = spot_ok(clear, f, YX + 220.0, ly, 60.0, 60.0, 200.0, f"topiary {block}")
        if tz is not None:
            topiary(Frame(b, *f.world(YX + 220.0, ly), tz, f.yaw), 0.0, 0.0, 0.0, kind=rng.randrange(3), size=1.1)
    bench_at(b, clear, f, 1700.0, 520.0, 90.0, block)      # faces the court (-y)
    bench_at(b, clear, f, 2500.0, 520.0, 90.0, block)
    art_at(b, clear, rng, f, 2650.0, 2450.0, block, kind=2, scale=0.9)
    furniture_at(b, clear, f, 1800.0, 300.0, "rack", block)
    furniture_at(b, clear, f, 2400.0, 300.0, "bin", block)
    flag_z = spot_ok(clear, f, 2900.0, 2650.0, 30.0, 30.0, 700.0, f"flagpole {block}")
    if flag_z is not None:
        pf = Frame(b, *f.world(2900.0, 2650.0), flag_z, f.yaw)
        pf.cyl("flag_pole", "white_panel", 0.0, 0.0, -2.0, 660.0, 6.0)
        pf.ell("flag_finial", "brass", 0.0, 0.0, 668.0, 8.0, 8.0, 8.0)
        pf.box("flag", "art_teal", 45.0, 0.0, 470.0, 640.0, 80.0, 2.0)
        pf.box("flag_band", "white_panel", 45.0, 0.0, 470.0, 486.0, 80.0, 2.2)
        bump("flagpoles")


def build_school(b, clear, rng, block, name):
    cx, cy = block_centre(block)
    f = Frame(b, cx, cy, 0.0, front_yaw(block))
    H = SCH_H + 300.0
    s = find_lot(clear, [f.world(*SCH_LOT)], SCH_W, SCH_D, H, f.yaw, f"school on {block}")
    if s is None:
        SKIPPED.append(f"school on {block}")
        return False
    mf = site_frame(b, s)
    plinth(mf, s)
    row_steps(mf, clear, s, 0.0, 900.0, f"school steps {block}")
    claim_site(clear, s, 20.0)
    school_building(b, rng, mf, name)
    school_yard(b, clear, rng, f, block)
    edge = HALF + 20.0
    ring(b, clear, rng, f, block, edge + E, edge + E)
    log(f"  school on {block}: {name}, {SCH_W / 100:.0f} x {SCH_D / 100:.0f} m, {(SCH_H + 120) / 100:.1f} m to the parapet")
    return True


# ------------------------------------------------------------------ the community pool
POOL_HOUSE = (-1500.0, 1600.0)      # its centre in the plinth frame
PH_W, PH_D = 1100.0, 1600.0
LAP = (500.0, -300.0)               # lap pool centre
LAP_W, LAP_D = 1200.0, 2500.0       # 12 x 25 m
SPA = (-1400.0, -500.0)
SPA_A, SPA_B = 430.0, 330.0
SOFA = ("linen_chalk", "linen_navy", "linen_sage", "linen_teal")


def pool_coping(f, cx, cy, w, d):
    """A stone coping ring round a rectangular pool, 30 cm wide, a touch proud of the deck."""
    f.box("pool_coping", "stone_white", cx, cy - d / 2.0 - 15.0, 2.5, 6.0, w + 60.0, 30.0)
    f.box("pool_coping", "stone_white", cx, cy + d / 2.0 + 15.0, 2.5, 6.0, w + 60.0, 30.0)
    f.box("pool_coping", "stone_white", cx - w / 2.0 - 15.0, cy, 2.5, 6.0, 30.0, d)
    f.box("pool_coping", "stone_white", cx + w / 2.0 + 15.0, cy, 2.5, 6.0, 30.0, d)


def lap_pool(f):
    """The 25 m lap pool: basin walls and floor, water just below the coping, six lane lines, steps at the +y end."""
    cx, cy = LAP
    x0, x1 = cx - LAP_W / 2.0, cx + LAP_W / 2.0
    y0, y1 = cy - LAP_D / 2.0, cy + LAP_D / 2.0
    pool_coping(f, cx, cy, LAP_W, LAP_D)
    for lx, ly, sx, sy in ((cx, y0 + 15.0, LAP_W, 30.0), (cx, y1 - 15.0, LAP_W, 30.0),
                          (x0 + 15.0, cy, 30.0, LAP_D - 60.0), (x1 - 15.0, cy, 30.0, LAP_D - 60.0)):
        f.box("pool_wall", "stone_white", lx, ly, -110.0, 2.5, sx, sy)
    f.box("pool_floor", "black_marble", cx, cy, -110.0, -90.0, LAP_W - 30.0, LAP_D - 30.0)
    f.box("pool_water", "pool_water", cx, cy, -10.0, -4.0, LAP_W - 34.0, LAP_D - 34.0)
    for k in range(5):                            # lane lines on the floor
        f.box("lane_line", "dark_panel", x0 + 150.0 + k * (LAP_W - 300.0) / 4.0, cy, -89.0, -88.0, 6.0, LAP_D - 80.0)
    for k in range(3):                            # steps down into the water at the +y end
        f.box("pool_step", "stone_white", cx, y1 - 45.0 - k * 30.0, -k * 32.0 - 32.0, 2.5, 400.0, 30.0)
    f.box("pool_edge_band", "dark_panel", cx, y0 + 32.0, -90.0, -89.0, LAP_W - 40.0, 14.0)
    # a steel ladder over the coping at the -y end, and depth marks on the coping
    for sx in (-1.0, 1.0):
        f.cyl("ladder_rail", "steel", cx + sx * 25.0, y0 + 8.0, -85.0, 45.0, 2.6)
        f.rod("ladder_rail", "steel", cx + sx * 25.0, y0 - 12.0, 45.0, 50.0, 2.6, pitch=-90.0)
    for k in range(3):
        f.rod("ladder_rung", "steel", cx, y0 + 8.0, -30.0 - k * 30.0, 50.0, 2.0, roll=90.0)
    for sx in (-1.0, 1.0):
        f.box("depth_mark", "black", cx + sx * (LAP_W / 2.0 + 2.0), y0 + 120.0, 6.0, 26.0, 2.0, 40.0)
    bump("pools")


def spa_pool(f, rng):
    """A raised round spa, 45 cm above the deck: a stone floor slab with an elliptical stone wall ring on it, water
    inside the open ring, a jet and a light."""
    cx, cy = SPA
    f.cyl("spa_floor", "stone_white", cx, cy, 2.5, 6.0, SPA_A + 40.0, SPA_B + 40.0)
    ellipse_ring(f, "spa_body", "stone_white", cx, cy, SPA_A + 22.0, SPA_B + 22.0, 6.0, 45.0, 40.0)
    ellipse_ring(f, "spa_coping", "stone_trim", cx, cy, SPA_A + 10.0, SPA_B + 10.0, 45.0, 52.0, 26.0)
    f.cyl("spa_water", "pool_water", cx, cy, 36.0, 41.0, SPA_A, SPA_B)
    f.cyl("spa_jet", "jet", cx, cy, 41.0, 120.0, 4.0)
    for k in range(6):
        x, y, _ = on_ellipse(SPA_A - 40.0, SPA_B - 40.0, k * 60.0)
        f.cyl("spa_bench", "dark_panel", cx + x, cy + y, 6.0, 36.0, 34.0)
        if k % 2 == 0:
            f.cyl("spa_light", "uplight", cx + x, cy + y, 35.0, 36.5, 7.0)
    f.light("spa_light", cx, cy, 150.0, 250.0, 600.0, (200, 225, 255))
    bump("spas")


def splash_pad(f, rng):
    """A flush wet-deck splash pad: a pale stone pad with a drain ring and six small jets."""
    cx, cy = 1600.0, -1900.0
    f.box("splash_pad", "pavers_light", cx, cy, 2.5, 4.0, 800.0, 520.0)
    f.box("splash_drain", "dark_metal", cx, cy, 4.0, 4.8, 760.0, 480.0)
    f.box("splash_pad", "pavers_light", cx, cy, 4.8, 5.4, 720.0, 440.0)
    for k in range(6):
        lx = cx - 250.0 + (k % 3) * 250.0
        ly = cy - 110.0 + (k // 3) * 220.0
        f.cyl("splash_jet", "jet", lx, ly, 5.0, 65.0 + rng.uniform(0.0, 25.0), 2.5)
        f.cyl("splash_nozzle", "steel", lx, ly, 4.6, 5.4, 7.0)
    bump("splash pads")


def pool_house(b, rng, mf, name):
    """The pool house on the plinth frame mf: a white one-storey pavilion with a lit glass front, an entrance
    canopy, the club's name and a roof of plant and a slim pergola."""
    cx, cy = POOL_HOUSE
    H = 430.0
    mf.box("house_pad", "stone_trim", cx, cy, 2.5, 30.0, PH_W + 200.0, PH_D + 120.0)
    hf = mf.sub(cx, cy, z=30.0)
    hf.box("pool_house", "white_panel", 0.0, 0.0, 0.0, H, PH_W, PH_D)
    faces = face_frames(hf, PH_W, PH_D)
    ff, L = faces["right"]                     # its front faces -y, the pool
    curtain_wall(ff, rng, -L / 2.0 + 120.0, L / 2.0 - 120.0, 0.0, H - 60.0, H - 60.0, 300.0, lit_share=0.55,
                 spandrel="int_lobby")
    for sy in (-1.0, 1.0):
        ff.box("ph_door_frame", "black", 6.0, sy * 160.0, 0.0, 300.0, 6.0, 10.0)
        ff.box("ph_door", "glass", 5.0, sy * 160.0, 0.0, 300.0, 2.0, 145.0)
        ff.box("ph_door_pull", "steel", 8.0, sy * 85.0, 100.0, 200.0, 3.0, 4.0)
    ff.box("ph_lobby_glow", "int_lobby", -60.0, 0.0, 0.0, H - 60.0, 4.0, L - 260.0)
    canopy(ff, 0.0, 0.0, 330.0, 260.0, 900.0, posts=True, edge="steel", yaw=90.0, post_z0=-27.5)
    ff.box("ph_name_panel", "sign_glow", 261.0, 0.0, 312.0, 338.0, 2.0, 700.0)
    ff.text("pool_name", name.upper(), 263.0, 0.0, 325.0, 22.0, (28, 28, 30))
    ff.light("ph_light", 60.0, 0.0, 260.0, 700.0, 800.0, (255, 214, 170))
    hf.box("ph_roof", "roof", 0.0, 0.0, H, H + 18.0, PH_W - 8.0, PH_D - 8.0)
    for ff2, L2 in faces.values():
        ff2.box("ph_parapet", "white_panel", -8.0, 0.0, H + 18.0, H + 90.0, 16.0, L2 + 16.0)
        ff2.box("ph_parapet_cap", "stone_trim", -8.0, 0.0, H + 90.0, H + 96.0, 22.0, L2 + 22.0)
    hf.box("ph_plant", "roof_metal", -200.0, 400.0, H + 18.0, H + 170.0, 360.0, 260.0)
    hf.box("ph_plant_grille", "grille", -200.0, 400.0, H + 30.0, H + 160.0, 2.0, 250.0)
    # a slim pergola over the terrace beside the house
    for sy in (-2350.0, -900.0):
        for sx in (-1.0, 1.0):
            mf.box("pergola_post", "black", cx + sx * 90.0, sy, 2.5, 270.0, 8.0, 8.0)
    for k in range(7):
        mf.box("pergola_beam", "black", cx, -2350.0 + 1450.0 * (k + 0.5) / 7.0, 270.0, 278.0, 220.0, 5.0)
    for k in range(5):
        mf.box("pergola_slat", "black", cx, -2350.0 + 1450.0 * (k + 0.5) / 5.0, 278.0, 282.0, 230.0, 28.0)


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


def pool_block(b, clear, rng, block, name):
    """The community pool: one plinth holding the lap pool, spa, splash pad, pool house, cabanas, loungers,
    umbrellas, planted beds, palms, bollards and a gated entrance sign, ringed to the block line."""
    cx, cy = block_centre(block)
    f = Frame(b, cx, cy, 0.0, front_yaw(block))
    H = 700.0
    s = find_lot(clear, [(cx, cy)], 5000.0, 5000.0, H, f.yaw, f"pool on {block}", slope=300.0)
    if s is None:
        SKIPPED.append(f"pool on {block}")
        return False
    mf = site_frame(b, s)
    pool_plinth(mf, s)
    row_steps(mf, clear, s, 0.0, 800.0, f"pool steps {block}")
    claim_site(clear, s, 20.0)
    # the deck, laid round the lap pool's opening (the pool's coping is at x -130..1130, y -1580..980)
    x0, x1 = LAP[0] - LAP_W / 2.0 - 130.0, LAP[0] + LAP_W / 2.0 + 130.0
    y0, y1 = LAP[1] - LAP_D / 2.0 - 130.0, LAP[1] + LAP_D / 2.0 + 130.0
    for lx0, lx1, ly0, ly1 in ((-2400.0, 2400.0, -2400.0, y0), (-2400.0, x0, y0, y1), (x1, 2400.0, y0, y1),
                              (-2400.0, 2400.0, y1, 2400.0)):
        mf.box("deck", "pavers_light", (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0, 0.5, 2.5, lx1 - lx0, ly1 - ly0)
    lap_pool(mf)
    spa_pool(mf, rng)
    splash_pad(mf, rng)
    pool_house(b, rng, mf, name)
    cabana(mf, rng, 1700.0, 1500.0, 2.5, 180.0)
    cabana(mf, rng, 1700.0, 2050.0, 2.5, 180.0)
    for k in range(4):
        ly = -1300.0 + k * 650.0
        lounger(mf, 1400.0, ly, 2.5, 180.0, rng.choice(SOFA))
        lounger(mf, 1600.0, ly, 2.5, 180.0, rng.choice(SOFA))
        if k % 2 == 0:
            umbrella(mf, 1500.0, ly + 320.0, 2.5, rng.choice(("umbrella", "awning_navy", "awning_sage")))
    for k in range(6):
        bollard(mf, -2350.0 + k * 940.0, -2350.0, 2.5)
        if k:
            bollard(mf, 2350.0, -2350.0 + k * 940.0, 2.5)
    for k, (lx, ly) in enumerate(((-2250.0, -2200.0), (2250.0, -2200.0), (-2250.0, 2250.0), (2250.0, 2250.0),
                                 (-2250.0, 200.0), (2250.0, 200.0))):
        palm(mf, rng, lx, ly, 2.5, rng.uniform(700.0, 900.0), uplight=True, light=(k % 2 == 0))
    for ly in (-2200.0, -1500.0, 1200.0, 1900.0):
        planter_bed(mf, rng, -2200.0, ly, 2.5, 300.0, 80.0, flowers=rng.choice(("flower_white", "flower_red")))
    for lx in (-800.0, 200.0, 1200.0):
        planter_bed(mf, rng, lx, -2300.0, 2.5, 380.0, 80.0, flowers="flower_white")
    bench(mf, -1500.0, -1600.0, 2.5, 180.0)     # under the pergola
    for ly in (-2100.0, -900.0):
        bench(mf, 2300.0, ly, 2.5, 180.0)
    for k in range(3):
        topiary(mf, -2000.0, -60.0 + k * 500.0, 2.5, kind=k % 3, size=1.0)
    # the entrance on the front: two lit piers with the club's name between them
    for sy in (-1.0, 1.0):
        mf.box("gate_pier", "stone_white", 2380.0, sy * 420.0, 2.5, 150.0, 60.0, 60.0)
        mf.box("gate_pier_cap", "stone_trim", 2380.0, sy * 420.0, 150.0, 160.0, 70.0, 70.0)
        mf.cyl("gate_lamp", "bulb", 2380.0, sy * 420.0, 160.0, 178.0, 14.0)
    mf.box("gate_sign", "sign_glow", 2395.0, 0.0, 60.0, 130.0, 6.0, 620.0)
    mf.text("pool_sign", name.upper(), 2400.0, 0.0, 95.0, 20.0, (28, 28, 30))
    for sy in (-1.0, 1.0):                     # low hedge beds either side of the gate, along the front edge
        bf = mf.sub(2330.0, 0.0, 90.0)          # local x is the front edge's along direction (+y)
        planter_bed(bf, rng, sy * 1200.0, 0.0, 2.5, 1300.0, 70.0, flowers="flower_white")
    for lx0, lx1, ly0, ly1 in ((-3200.0, 3200.0, -3200.0, -2650.0), (-3200.0, 3200.0, 2650.0, 3200.0),
                              (-3200.0, -2650.0, -2650.0, 2650.0), (2650.0, 3200.0, -2650.0, 2650.0)):
        pave_strip(b, clear, f, lx0, lx1, ly0, ly1, mk="pavers")
    ring(b, clear, rng, f, block, FACE + E, FACE + E)
    log(f"  pool on {block}: {name}, 25 m six-lane lap pool, spa, splash pad, pool house, 2 cabanas, 8 loungers")
    return True


# ------------------------------------------------------------------ empty blocks, uses, run
def block_empty(clear, block):
    """(True, None) when nothing stands inside the block (its 90 m square, 1 m in from the block line): no building,
    tree, lamp or other obstacle. (False, what) otherwise. Surfaces (roads, paving, water) never count."""
    x0, x1, y0, y1 = OP.block(block)
    q = (x0 + 100.0, x1 - 100.0, y0 + 100.0, y1 - 100.0, -1.0e7, 1.0e7)
    for i in clear._hits(q, 0.0):
        if clear.boxes[i][0] is not None:
            return False, clear.boxes[i][1]
    return True, None


def plan_uses(n):
    """What fills the n empty blocks, in order: townhomes first, then one school, then one community pool, then
    townhomes again. A short district never gets a school before it gets homes."""
    order = ("townhomes", "school", "pool")
    return [order[i] if i < len(order) else "townhomes" for i in range(n)]


def run():
    load_materials()            # before anything is destroyed: a missing material stops the run with the old build intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    blocks = DP.theme_blocks(THEME)
    log(f"blocks: {', '.join(blocks)}")
    clear = CC.Clearance(own_prefix=P, log=log)
    empties = []
    for block in blocks:
        empty, what = block_empty(clear, block)
        log(f"  {block}: {'EMPTY' if empty else 'built, skip (' + str(what) + ')'}")
        if empty:
            empties.append(block)
    empties.sort(key=OP.seed)
    uses = plan_uses(len(empties))
    log(f"empty blocks: {len(empties)}: " + ", ".join(f"{bl}={us}" for bl, us in zip(empties, uses)))
    names = {k: list(v) for k, v in NAMES.items()}
    for k in names:
        random.Random(OP.seed(k + "-names")).shuffle(names[k])
    batch = Batch()
    for block, use in zip(empties, uses):
        rng = random.Random(OP.seed("infill-" + block))
        local = Batch()
        try:
            if use == "townhomes":
                ok = build_townhomes(local, clear, rng, block, names["street"])
            elif use == "school":
                ok = build_school(local, clear, rng, block, names["school"].pop() if names["school"] else "Larkspur Elementary")
            else:
                ok = pool_block(local, clear, rng, block, names["pool"].pop() if names["pool"] else "The Lagoon Pool")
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
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())) or "nothing"))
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
