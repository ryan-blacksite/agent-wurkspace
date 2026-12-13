"""northwest_infill: Northwest infill, filling the blocks job 38 left empty (job 83 of the office swarm).

SWARM.md job table, row 83, word for word:
"Northwest: fill skipped lots (mid-rise apartments over shops, a small library)"

SWARM.md, "Wave 2 (Ryan, Dec 12 night): jobs 80-111, in three layers", word for word (the parts that bind this job):
"District buildings (80-86): fill what the district jobs left empty. Find empty blocks at run time: a block
where `city_clear.Clearance` finds no building is empty; never guess. Build on `district_plan.theme_blocks(...)`
with that district's theme and the same rules as 35-39 (`EDGE_KEEP`, plinths, skip steep lots). ... Needs here is
the PC's run order, not a reason to wait: write the script now. Every job keeps the usual rules: additions only,
never save, destroy only your own prefix, `Clearance(own_prefix=...)`, no people, no real brands, and the bug and
cleanup passes listed in the hand-in."

SWARM.md, "Themes for 35, 37, 38 and 39, the Neon District, and the Marina (45-47, 29)", on Northwest:
"38 Northwest (Dec 12, Eli): the bridge between downtown and the outskirts. ... 6-12 storey apartment buildings
(glass, white and grey panel, balconies, lit lobbies) over ground-floor shops and cafes with lit glass fronts and
awnings, wide sidewalks with street trees, and one small park (lawn, trees, paths, benches, a fountain)."

What it builds (label prefix nwix_, folder City/Outskirts/Northwest/Infill; engine shapes and existing materials
only, no new assets). It fills only blocks that are empty in the level at run time: a block with no onwx_ (job 38)
obstacle in it, found with city_clear.Clearance, never guessed. On each empty block:
  apartments: a front row of two 6-12 storey apartment buildings over lit ground-floor shops and cafes (awnings,
      names, a lobby under its canopy), one apartment slab behind, a residents' court between them (lawn, trees,
      benches, a sculpture), and the block ring: paving out to job 34's sidewalk, street trees in grates with
      uplights, lamps, benches, bike racks and bins. Every building sits on a stone plinth from under the lowest
      ground of its footprint; a lot steeper than SLOPE_BUILD or not clear is skipped and logged.
  library: one empty block holds the Northwest library: a two-storey stone-and-glass reading house on its plinth,
      with a book-walled lit interior, a mezzanine gallery, a stair, reading tables and pendants; a street
      forecourt with cafe tables; and a reading garden behind with a reflecting pool, lawn, trees, benches, lamps,
      planters and topiary.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with nwix_, and nothing else. It never
  moves, hides or deletes anything it did not make. Its "Removes" is nothing, and it hides nothing.
- Every footprint is checked with city_clear.Clearance before anything is placed and claimed after. A spot that
  has no ground, is steeper than outskirts_plan.SLOPE_BUILD or is in the way is skipped and logged.
- Everything stays inside its own block (EDGE_KEEP for buildings; paving stops at the block line where job 34's
  sidewalk starts).
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part, mesh and material). Lights cast
  no shadows.
- A block whose builder fails is logged with its traceback and its partial pieces are dropped.

Run in the live editor (PC session only, after job 38 out_northwest):
    py "Scripts/northwest_infill.py"
Log: northwest_infill.txt next to this script.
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

P = "nwix_"
FOLDER = "City/Outskirts/Northwest/Infill"
THEME = "northwest"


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
    "int_boutique": [SF + "MI_SF_Panel_boutique", SF + "MI_SF_Panel_upper"],
    "int_jewel": [SF + "MI_SF_Panel_jewel", SF + "MI_SF_Panel_boutique"],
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
    "sign_glow": ["/Game/City/Signage/M_SGN_GlowWhite"],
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
}

# Invented names only (never a real business). "ground" names the shops and cafes under the apartments; the shop row
# takes one name of each kind.
NAMES = {
    "building": ["The Halden", "Aster House", "Wrenfield", "The Calloway", "Linden Court", "The Mercer", "Harbourne",
                 "The Ashby", "Corin House", "The Vesper", "Fernmoor Row", "The Lennox", "Oriel House", "The Selwyn",
                 "Brightwell", "The Arden", "Kestrel House", "The Marlow", "Thorne Court", "The Ellery", "Sable House",
                 "The Wilder", "Northgate House", "The Pellam", "Quillon Court", "The Rowan", "Elmstead House",
                 "The Garnet", "Highcross Court", "The Lisle", "Wexley House"],
    "ground": ["Fernway Coffee", "Cafe Alder", "Tallow & Tide", "Pellwood Espresso", "Morrow Espresso", "Cafe Selene",
               "Wrenfold Coffee", "Quill & Cup", "Ottoline Coffee", "Halfmoon Coffee", "Corner Pantry", "Linen Lane",
               "Sorrel Kitchen", "Oakline Barbers", "Little Market", "Pot & Ladle Deli", "Fennel & Co", "Kindred Goods",
               "The Spice Drawer", "Gather Homewares", "Tidewell Optics", "Sundry & Sons", "Vale Pharmacy",
               "Mira Noodle Bar", "Salt & Ember", "Corewell Pilates", "Hearth & Home", "Glasswing Cycles",
               "Wren Stationers", "The Fold Tailors", "Pebble Kids", "Larkspur Dry Cleaning", "Northside Dental",
               "Ivy & Thread", "Tallow Candles", "Harrow Hardware", "Cove Ramen", "Bramble Bistro", "Juniper Yoga",
               "Pocket Records"],
    "grocer": ["Greenleaf Grocer", "Field & Larder", "Northgate Fresh"],
    "bakery": ["Rye & Salt Bakery", "Hollow Bread", "Morrow Bakehouse"],
    "cafe": ["The Daily Cup", "Morning Standard", "Cafe Verre"],
    "florist": ["Petal Street Flowers", "Bloom & Stem", "Marigold Florist"],
    "wine": ["The Cellar Door", "Northside Wine", "Vine & Barrel"],
    "books": ["Paper & Ink Books", "The Pressed Page", "Margin Books"],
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


# ================================================================== the Northwest block plan
INNER = 6000.0         # a block's buildable square: 90 m less EDGE_KEEP each side
HALF = INNER / 2.0
FACE = HALF + RIM + 50.0
LINE = HALF + OP.EDGE_KEEP - LINE_KEEP      # local x of the block line, less LINE_KEEP
PAVE_LINE = HALF + OP.EDGE_KEEP - PAVE_KEEP  # where the paving stops: it meets job 34's sidewalk at the line
E = 2.0                # paving strips stop this far short of a claim edge
G_FLOOR = 480.0        # shop storey, floor to floor
FH = 320.0             # apartment storey, floor to floor
BAR_W = 1600.0         # depth of an apartment row (local x)
BAR_D = 5400.0         # length of an apartment row along the block face
STRIPES = ("awning_stripe", "awning_stripe2", "awning_navy", "awning_sage", "awning_cream")
SHOP_ROOMS = ("int_boutique", "int_cafe", "interior_warm", "int_library", "int_jewel")
# Column E faces Uptown and downtown across the avenue: taller, with Uptown's white and pale stone. G is the open hills.
STOREYS = {"E": (9, 12), "F": (7, 11), "G": (6, 9)}
CLADDING = {"E": ("stone_white", "stone_cream", "white_panel", "glass"),
            "F": ("white_panel", "grey_panel", "stone_white", "glass"),
            "G": ("white_panel", "grey_panel", "stone_cream", "glass")}


def block_centre(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def front_yaw(block):
    """Every block faces the district's middle along the longer of the two axes (the middle block faces east,
    toward Uptown and downtown)."""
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


def facade_balconies(ff, rng, L, z0, z1, mk, trim, every=2, lit_share=0.35):
    """Punched windows with a balcony and glazed door on every `every`-th bay, floors z0..z1 (FH each)."""
    nb = max(1, int(L // 330.0))
    bw = L / nb
    nf = max(1, int(round((z1 - z0) / FH)))
    for k in range(nf):
        zf = z0 + k * FH
        for i in range(nb):
            u = -L / 2.0 + bw * (i + 0.5)
            pane = "window_lit" if rng.random() < lit_share else ("window_dim" if rng.random() < 0.3 else "window_dark")
            if k > 0 and (i + k % 2) % every == 0:     # none on the first floor, over the shop awnings
                door_window(ff, rng, u, zf, min(190.0, bw - 80.0), pane)
                balcony(ff, rng, u, zf, bw - 40.0, 150.0, slab=mk, lit=rng.random() < 0.3)
            else:
                window(ff, rng, u, zf + 90.0, zf + 265.0, min(160.0, bw - 110.0), trim, pane)


def facade_glass(ff, rng, L, z0, z1, lit_share=0.35):
    """A glass wall with a continuous balcony along every floor: glazed doors and panes in slim light mullions."""
    nb = max(1, int(round(L / 160.0)))
    bw = L / nb
    nf = max(1, int(round((z1 - z0) / FH)))
    for k in range(nf):
        zf = z0 + k * FH
        for i in range(nb):
            u = -L / 2.0 + bw * (i + 0.5)
            pane = "window_lit" if rng.random() < lit_share else ("window_dim" if rng.random() < 0.25 else "window_dark")
            ff.box("cw_pane", pane, 2.0, u, zf + 6.0, zf + FH - 30.0, 2.0, bw - 6.0)
        ff.box("cw_spandrel", "spandrel", 2.5, 0.0, zf + FH - 30.0, zf + FH, 3.0, L)
        for i in range(nb + 1):
            ff.box("cw_mullion", "mullion_light", 5.0, -L / 2.0 + bw * i, zf, zf + FH, 6.0, 5.0)
        if k > 0:
            balcony(ff, rng, 0.0, zf, L - 30.0, 130.0, slab="white_panel", lit=rng.random() < 0.25)

def facade_ribbon(ff, rng, L, z0, z1, band, corner_balconies=True, lit_share=0.4):
    """Ribbon windows: a solid band at each floor and a strip of glass above it, mullions every 150 cm, white sun fins
    every 3 m; corner balconies at both ends of every other floor."""
    nf = max(1, int(round((z1 - z0) / FH)))
    n = max(1, int(L // 150.0))
    pw = L / n
    for k in range(nf):
        zb = z0 + k * FH
        ff.box("rib_band", band, 3.0, 0.0, zb, zb + 95.0, 6.0, L + 6.0)
        for i in range(n):
            u = -L / 2.0 + pw * (i + 0.5)
            ff.box("rib_pane", "window_lit" if rng.random() < lit_share else "window_dark", 1.5, u, zb + 95.0,
                   zb + FH - 15.0, 1.5, pw - 4.0)
        for i in range(n + 1):
            ff.box("rib_mullion", "mullion", 3.0, -L / 2.0 + pw * i, zb + 95.0, zb + FH - 15.0, 4.0, 5.0)
        ff.box("rib_head", band, 3.0, 0.0, zb + FH - 15.0, zb + FH, 6.0, L + 6.0)
        if corner_balconies and k % 2 == 1:
            for s in (-1.0, 1.0):
                balcony(ff, rng, s * (L / 2.0 - 230.0), zb, 400.0, 140.0, slab="white_panel", lit=rng.random() < 0.3)
    m = max(1, int(L // 300.0))
    for i in range(1, m):                       # fins stop under the cornice and stay clear of the corner balconies
        u = -L / 2.0 + L * i / m
        if not corner_balconies or abs(u) < L / 2.0 - 450.0:
            ff.box("sun_fin", "white_panel", 26.0, u, z0 + 20.0, z1 - 30.0, 40.0, 8.0)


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

def apartment(b, rng, mf, w, d, floors, mk, shop_faces, lobby_face, names, bname, number, party=None):
    """A 6-12 storey apartment building over ground-floor shops, centred on frame mf (w along local x, d along y).
    shop_faces get lit shopfronts under awnings with their names; lobby_face gets the lit lobby under its canopy with
    the building's name and number, and residents' lounges behind lit glass in its other bays. party maps a face that
    stands GAP from a neighbour in the same row to that neighbour's height: the face gets plain punched windows above
    it, or nothing where the neighbour is as tall."""
    g = G_FLOOR
    H = g + floors * FH
    party = party or {}
    body_mk = "white_panel" if mk == "glass" else mk
    trim = "white_trim" if body_mk == "grey_panel" else "stone_trim"
    style = "glass" if mk == "glass" else rng.choice(("balconies", "balconies", "ribbon"))
    sign_rgb = (250, 248, 240) if body_mk == "grey_panel" else (28, 28, 30)
    faces = set(shop_faces) | {lobby_face}
    inset = 320.0 + 50.0
    ins = {k: (inset if k in faces else 0.0) for k in ("front", "left", "back", "right")}
    cw, cd = w - ins["front"] - ins["back"], d - ins["left"] - ins["right"]
    mf.box("core", body_mk, (ins["back"] - ins["front"]) / 2.0, (ins["right"] - ins["left"]) / 2.0, 0.0, g, cw, cd)
    mf.box("upper", body_mk, 0.0, 0.0, g, H, w, d)
    for key, (ff, L) in face_frames(mf, w, d).items():
        if key in faces:
            bl, bw = bays(L)
            lobby_i = len(bl) // 2 if key == lobby_face else -1
            for i, (u0, u1) in enumerate(bl):
                uc = (u0 + u1) / 2.0
                if i == lobby_i:
                    shopfront(ff, rng, u0, u1, 0.0, g - 40.0, interior="int_lobby", frame="mullion_light",
                              recess=30.0, room=320.0, door_at=uc)
                    canopy(ff, 0.0, uc, g - 90.0, 260.0, u1 - u0 + 80.0, posts=False, edge="steel", yaw=90.0)
                    ff.text("lobby_name", f"{number}  {bname.upper()}", 12.0, uc, g - 20.0, 30.0, sign_rgb)
                    ff.light("lobby_light", 150.0, uc, g - 130.0, 600.0, 800.0, (255, 214, 170))
                elif key not in shop_faces:         # the lobby side's other bays: residents' lounge and mail room
                    shopfront(ff, rng, u0, u1, 0.0, g - 40.0, interior=rng.choice(("int_lounge", "interior_warm")),
                              frame="mullion_light", recess=30.0, room=320.0)
                else:
                    shopfront(ff, rng, u0, u1, 0.0, g - 40.0, interior=rng.choice(SHOP_ROOMS), frame="mullion",
                              recess=30.0, room=320.0, door_at=(uc if i % 2 == 0 else None), lift=0.4 * (i % 2))
                    if i % 2 == 0 or bw > 900.0:
                        awning(ff, u0, u1, g - 60.0, rng.choice(STRIPES))
                        ff.text("shop_name", names.pop() if names else "Market", 12.0, uc, g - 20.0, 28.0, sign_rgb)
                    else:
                        ff.box("shop_sign", "sign_glow", 11.5, uc, g - 34.0, g - 8.0, 3.0, (u1 - u0) * 0.5)
            for i in range(len(bl) + 1):
                ff.box("pier", body_mk, -10.0, -L / 2.0 + 30.0 + bw * i, 0.0, g, 40.0, 50.0)
            ff.box("fascia", body_mk, -5.0, 0.0, g - 40.0, g, 30.0, L)
        if key in party:
            if party[key] >= H - 60.0:
                continue                            # the neighbour is as tall: a hidden party wall
            punched(ff, rng, L - 160.0, party[key], H, FH, 330.0, 150.0, 175.0, trim=trim, lit_share=0.3)
            ff.box("cornice", trim, 12.0, 0.0, H - 30.0, H, 24.0, L + 24.0)
            continue
        if style == "glass":
            facade_glass(ff, rng, L - 80.0, g, H)
        elif style == "ribbon":
            facade_ribbon(ff, rng, L - 80.0, g, H, body_mk, corner_balconies=key in ("front", "back"))
        else:
            facade_balconies(ff, rng, L - 80.0, g, H, body_mk, trim)
        ff.box("floor_line", trim, 6.0, 0.0, g, g + 18.0, 12.0, L + 12.0)
        ff.box("cornice", trim, 12.0, 0.0, H - 30.0, H, 24.0, L + 24.0)
    roof_top(mf, rng, w, d, H, parapet_mk=body_mk, garden=rng.random() < 0.65)
    bump("apartment buildings")
    bump("apartment storeys", floors)
    return H, style

GAP = 30.0             # between neighbours in a row: cornices and parapet caps (13 cm past a corner) never meet


def row_steps(mf, clear, s, y, width, what, back=False):
    """Steps from the front (+x) or back edge of a row's plinth down to the ground, centred at local y of the row's
    frame: the kit's steps_down on the frame turned so its +y is the row's front."""
    steps_down(mf.sub(0.0, 0.0, -90.0), clear, dict(s, w=s["d"], d=s["w"]), -1.0 if back else 1.0, width, lx=-y,
               what=what)


def apartment_row(b, clear, rng, f, block, lx, n, floors_rng, mk_choices, names, bnames, numbers, back=False,
                  w=BAR_W, d=BAR_D):
    """A row of n apartment buildings on one plinth along a block face, GAP apart. Its shops face local +x of f
    (back: the row is turned to face -x), its lobbies the court behind; the end buildings have shops round the
    corner too. Returns the site, or None."""
    yaw = 180.0 if back else 0.0
    hs = [rng.randint(*floors_rng) for _ in range(n)]
    Hmax = G_FLOOR + max(hs) * FH + 300.0
    s = find_lot(clear, [f.world(lx, 0.0)], w, d, Hmax, f.yaw + yaw, f"apartments on {block}")
    if s is None:
        SKIPPED.append(f"apartment row on {block}")
        return None
    mf = site_frame(b, s)
    plinth(mf, s)
    bd = d / n
    Hs = [G_FLOOR + h * FH for h in hs]
    bl0 = bays(bd - GAP)[0]                     # steps to the first shop's door and to the first lobby, before the
    y0 = -d / 2.0 + bd / 2.0                    # site's claim (its 20 cm margin would stop them)
    row_steps(mf, clear, s, y0 + (bl0[0][0] + bl0[0][1]) / 2.0, 360.0, f"shop steps {block}")
    row_steps(mf, clear, s, y0, 360.0, f"lobby steps {block}", back=True)
    claim_site(clear, s, 20.0)
    built = []
    for i in range(n):
        bf = mf.sub(0.0, -d / 2.0 + bd * (i + 0.5), 0.0)
        mk = rng.choice(mk_choices)
        shops = ["front"] + (["right"] if i == 0 else []) + (["left"] if i == n - 1 else [])
        party = {}
        if i > 0:
            party["right"] = Hs[i - 1]
        if i < n - 1:
            party["left"] = Hs[i + 1]
        bname = bnames.pop() if bnames else "Residences"
        number = numbers.pop(0) if numbers else 1
        H, style = apartment(b, rng, bf, w, bd - GAP, hs[i], mk, shops, "back", names, bname, number, party)
        built.append(f"{number} {bname} ({hs[i]} storeys, {mk}, {style})")
    log(f"  apartments on {block}: {'; '.join(built)}")
    return s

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

def court(b, clear, rng, f, block, xa, xb, ya=-FACE, yb=FACE):
    """The residents' court between two rows (local x xa..xb): a lawn with a paved rim, trees in two loose lines,
    benches under them and a sculpture."""
    if xb - xa < 600.0:
        pave_strip(b, clear, f, xa, xb, ya, yb, mk="pavers_light")
        return
    rim = 300.0
    pave_strip(b, clear, f, xa, xa + rim, ya, yb, mk="pavers_light")
    pave_strip(b, clear, f, xb - rim, xb, ya, yb, mk="pavers_light")
    lawn_around(b, clear, f, xa + rim, xb - rim, ya + rim, yb - rim, None)
    pave_strip(b, clear, f, xa + rim, xb - rim, ya, ya + rim, mk="pavers_light")
    pave_strip(b, clear, f, xa + rim, xb - rim, yb - rim, yb, mk="pavers_light")
    for x in (xa + rim + 250.0, xb - rim - 250.0):
        y = ya + 700.0 + rng.uniform(0.0, 300.0)
        while y < yb - 700.0:
            if tree_at(b, clear, rng, f, x, y, block, h=rng.uniform(620.0, 820.0), half=200.0, what="court tree",
                       grate=False):
                if rng.random() < 0.6:
                    bench_at(b, clear, f, x + (250.0 if x < 0 else -250.0), y + 380.0, 0.0 if x > 0 else 180.0, block)
            y += rng.uniform(950.0, 1200.0)
    art_at(b, clear, rng, f, (xa + xb) / 2.0, 900.0, block, scale=0.8)


def fill_between(b, clear, f, xs):
    """Paving for each row's band of the inner square: for each band (x0, x1, half width in y of its claim, or None
    when its row was skipped), the two strips past the claim's ends out to FACE, or the whole band."""
    for x0, x1, hw in xs:
        if hw is None:
            pave_strip(b, clear, f, x0 + E, x1 - E, -FACE, FACE)
            continue
        pave_strip(b, clear, f, x0 + E, x1 - E, hw + E, FACE)
        pave_strip(b, clear, f, x0 + E, x1 - E, -FACE, -hw - E)


def rows_x(w=BAR_W):
    """Local x of the front and back rows' centres, and the claim edges of both (their plinths plus 20 cm)."""
    xf = HALF - RIM - w / 2.0
    xr = -xf
    cf0 = xf - w / 2.0 - RIM - 20.0          # the front row's claim edge toward the court
    cr1 = xr + w / 2.0 + RIM + 20.0          # the back row's claim edge toward the court
    return xf, xr, cf0, cr1



# ================================================================== the apartment infill block
def build_apartments(b, clear, rng, block, names, bnames):
    """Fill an empty block with a front row of two apartment buildings over shops, one apartment slab behind
    them, a residents' court between, and the block ring: 38's district look at infill scale."""
    cx, cy = block_centre(block)
    f = Frame(b, cx, cy, 0.0, front_yaw(block))
    col = block.split("-")[0]
    fl = STOREYS[col]
    xf, xr, cf0, cr1 = rows_x()
    numbers = [rng.randint(5, 45) * 2 + 2 * k for k in range(6)]
    s1 = apartment_row(b, clear, rng, f, block, xf, 2, fl, CLADDING[col], names, bnames, numbers)
    s2 = apartment_row(b, clear, rng, f, block, xr, 1, (max(6, fl[0] - 2), fl[1] - 2), CLADDING[col], names, bnames,
                       numbers, back=True, d=3600.0)
    if s1 is None and s2 is None:
        return False
    court(b, clear, rng, f, block, cr1 + E, cf0 - E)
    edge = HALF + 20.0                       # both rows' claims end here (their plinths at HALF)
    hw1 = BAR_D / 2.0 + RIM + 20.0
    hw2 = 3600.0 / 2.0 + RIM + 20.0
    fill_between(b, clear, f, [(cf0, edge, hw1 if s1 else None), (-edge, cr1, hw2 if s2 else None)])
    ring(b, clear, rng, f, block, edge + E, edge + E, cafe_front=rng.random() < 0.5)
    return True


# ================================================================== the library block
LIB_W = 1800.0        # depth, local x
LIB_D = 3000.0        # frontage, local y
LIB_G = 560.0         # ground storey: a double-height reading room
LIB_U = 460.0         # upper storey (mezzanine + reading gallery)
LIB_H = LIB_G + LIB_U
LIB_BOOK = ("flower_red", "art_teal", "flower_gold", "white_panel", "black", "steel", "flower_white")
LIB_NAMES = ["Wrenfield Library", "The Northgate Library", "Aster Reading House", "The Halden Library"]


def shelf_unit(f, rng, lx, ly, z0, length, h=420.0, depth=35.0, shelves=4):
    """A run of open bookshelves along local y: a lit back panel, white boards and sides, and rows of book spines."""
    f.box("shelf_back", "int_library", lx, ly, z0, z0 + h, 8.0, length)
    for sy in (-1.0, 1.0):
        f.box("shelf_side", "white_panel", lx + depth / 2.0, ly + sy * length / 2.0, z0, z0 + h, depth, 6.0)
    for k in range(shelves + 1):
        z = z0 + h * k / shelves
        f.box("shelf_board", "white_panel", lx + depth / 2.0, ly, z - 2.0, z + 2.0, depth, length)
    for k in range(shelves):
        zb = z0 + h * k / shelves + 4.0
        n = max(2, int(length / 14.0))
        for i in range(n):
            bh = rng.uniform(15.0, 30.0)
            f.box("book", rng.choice(LIB_BOOK), lx + depth / 2.0 + 3.0, ly - length / 2.0 + 8.0 + i * 14.0,
                  zb, zb + bh, depth - 6.0, rng.uniform(8.0, 12.0))
    bump("shelf units")


def reading_table(f, rng, lx, ly, z0, w=200.0, d=70.0, lamp=True):
    """A reading table with two chairs facing it across its short sides, a small task lamp at its middle."""
    f.box("table_top", "table_top", lx, ly, z0 + 72.0, z0 + 76.0, w, d)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("table_leg", "black", lx + sx * (w / 2.0 - 14.0), ly + sy * (d / 2.0 - 10.0), z0, z0 + 72.0, 6.0, 6.0)
    for sy in (-1.0, 1.0):                    # chairs face the table
        cf = f.sub(lx, ly + sy * (d / 2.0 + 48.0), -90.0 if sy > 0 else 90.0, z0)
        cf.box("chair_seat", "chair", 0.0, 0.0, 44.0, 48.0, 42.0, 42.0)
        cf.box("chair_back", "chair", -20.0, 0.0, 48.0, 88.0, 3.0, 40.0)
        for dx, dy in ((-18.0, -18.0), (-18.0, 18.0), (18.0, -18.0), (18.0, 18.0)):
            cf.box("chair_leg", "black", dx, dy, 0.0, 44.0, 2.5, 2.5)
    if lamp:
        f.cyl("table_lamp_stem", "black", lx, ly, z0 + 76.0, z0 + 118.0, 2.0)
        f.cyl("table_lamp_shade", "lantern", lx, ly, z0 + 114.0, z0 + 136.0, 10.0)
    bump("reading tables")


def pendant(f, lx, ly, z_ceil, drop=260.0):
    """A slim black pendant with a warm drum shade, hung from the ceiling."""
    f.cyl("pendant_rod", "black", lx, ly, z_ceil - drop, z_ceil, 1.5)
    f.cyl("pendant_shade", "lantern", lx, ly, z_ceil - drop - 26.0, z_ceil - drop, 24.0)
    f.light("pendant_light", lx, ly, z_ceil - drop - 70.0, 260.0, 420.0, (255, 222, 176))


def pool(b, clear, f, lx, ly, r, block):
    """A round reflecting pool: a stone rim, a black basin floor, water just below the rim and four uplights."""
    wx, wy = f.world(lx, ly)
    z = clear.ground(wx, wy)
    if z is None:
        return False
    x0, x1, y0, y1 = rect_bounds(wx, wy, 2 * r + 160.0, 2 * r + 160.0, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, z - 10.0, z + 100.0, margin=10.0, what=f"pool {block}"):
        return False
    clear.claim(x0, x1, y0, y1, z - 10.0, z + 100.0)
    pf = Frame(b, wx, wy, z, f.yaw)
    n = 28
    for k in range(n):
        a = 360.0 * (k + 0.5) / n
        px, py = rel(0.0, 0.0, a, r, 0.0)
        pf.box("pool_rim", "stone_white", px, py, -4.0, 40.0, 44.0, 2.0 * math.pi * r / n + 6.0, yaw=a)
    pf.cyl("pool_floor", "black_marble", 0.0, 0.0, -12.0, 2.0, r - 30.0)
    pf.cyl("pool_water", "water", 0.0, 0.0, 10.0, 14.0, r - 30.0)
    for k in range(4):
        px, py = rel(0.0, 0.0, k * 90.0 + 45.0, r - 60.0, 0.0)
        pf.cyl("pool_uplight", "uplight", px, py, 14.0, 16.0, 8.0)
    pf.light("pool_light", 0.0, 0.0, 120.0, 320.0, 700.0, (215, 232, 255))
    bump("pools")
    return True


def topiary_at(b, clear, f, lx, ly, block, kind=0, size=1.0):
    z = spot_ok(clear, f, lx, ly, 70.0 * size, 70.0 * size, 230.0 * size, f"topiary {block}")
    if z is None:
        return False
    topiary(Frame(b, *f.world(lx, ly), z, f.yaw), 0.0, 0.0, 0.0, kind, size)
    return True


def planter_at(b, clear, rng, f, lx, ly, length, width, block, flowers="flower_white"):
    z = spot_ok(clear, f, lx, ly, length / 2.0, width / 2.0, 110.0, f"planter {block}")
    if z is None:
        return False
    planter_bed(Frame(b, *f.world(lx, ly), z, f.yaw), rng, 0.0, 0.0, 0.0, length, width, flowers)
    return True


def library_body(b, rng, mf, name):
    """The library itself on its plinth frame: stone piers and a two-storey glass front, a lit reading room with
    book walls, a mezzanine, a stair, tables and pendants, punched side windows and a roof garden."""
    bump("library buildings")
    mf.box("lib_floor", "interior_floor", -10.0, 0.0, 0.0, 6.0, 1780.0, LIB_D - 240.0)
    mf.box("lib_ceil", "white_panel", -40.0, 0.0, LIB_H - 20.0, LIB_H, 1720.0, LIB_D - 240.0)
    mf.box("lib_back", "int_library", -LIB_W / 2.0 + 80.0, 0.0, 6.0, LIB_H - 20.0, 160.0, LIB_D - 240.0)
    for sy in (-1.0, 1.0):
        mf.box("lib_side", "stone_white", -40.0, sy * (LIB_D / 2.0 - 80.0), 6.0, LIB_H - 20.0, 1720.0, 160.0)
    # mezzanine reading gallery across the back half
    mf.box("lib_mezz", "white_panel", -LIB_W / 4.0 - 100.0, 0.0, LIB_G, LIB_G + 24.0, LIB_W / 2.0, LIB_D - 360.0)
    mf.box("lib_mezz_rail", "rail_glass", -100.0, 0.0, LIB_G + 24.0, LIB_G + 120.0, 2.0, LIB_D - 360.0)
    mf.box("lib_mezz_top", "steel", -100.0, 0.0, LIB_G + 120.0, LIB_G + 126.0, 8.0, LIB_D - 360.0)
    for k in range(15):                        # stair up the right side, landing at the mezzanine edge
        z = (k + 1) * (LIB_G / 15.0)
        mf.box("lib_step", "stone_white", 860.0 - k * 56.0, LIB_D / 2.0 - 500.0, z - LIB_G / 15.0, z, 56.0, 140.0)
    mf.box("lib_landing", "white_panel", -12.0, LIB_D / 2.0 - 500.0, LIB_G, LIB_G + 24.0, 176.0, 140.0)
    # book walls, tables and lights
    for u in (-900.0, -300.0, 300.0, 900.0):
        shelf_unit(mf, rng, -700.0, u, 6.0, 520.0)
    for u in (-650.0, 650.0):
        shelf_unit(mf, rng, -700.0, u, LIB_G + 24.0, 900.0, h=380.0)
    for u in (-700.0, 0.0, 700.0):
        reading_table(mf, rng, -320.0, u, 6.0)
        pendant(mf, -320.0, u, LIB_G, drop=200.0)     # under the mezzanine slab
    reading_table(mf, rng, -350.0, 0.0, LIB_G + 24.0, w=120.0, d=1600.0, lamp=False)
    for u in (-600.0, 0.0, 600.0):
        pendant(mf, -350.0, u, LIB_H - 20.0, drop=220.0)
    # front: stone piers, tall glass, the door and its canopy
    ff = mf.sub(LIB_W / 2.0, 0.0, 0.0)
    for u0, u1 in ((-1500.0, -1320.0), (1320.0, 1500.0)):
        ff.box("lib_pier", "stone_white", 50.0, (u0 + u1) / 2.0, 0.0, LIB_H, 260.0, u1 - u0)
    for u0, u1 in ((-1320.0, -260.0), (260.0, 1320.0)):
        uc = (u0 + u1) / 2.0
        ff.box("lib_glass", "glass", 4.0, uc, 20.0, LIB_H - 140.0, 3.0, u1 - u0)
        n = max(1, int(round((u1 - u0) / 150.0)))
        for i in range(n + 1):
            ff.box("lib_mullion", "mullion", 8.0, u0 + (u1 - u0) * i / n, 20.0, LIB_H - 140.0, 8.0, 6.0)
        ff.box("lib_transom", "mullion", 9.0, uc, LIB_G - 6.0, LIB_G + 6.0, 9.0, u1 - u0)
        ff.box("lib_sill", "stone_trim", 12.0, uc, 6.0, 20.0, 20.0, u1 - u0)
    ff.box("lib_head", "stone_white", 50.0, 0.0, LIB_H - 140.0, LIB_H, 260.0, LIB_D)
    ff.box("lib_door", "glass", 4.0, 0.0, 6.0, 350.0, 3.0, 360.0)
    ff.box("lib_door_stile", "mullion", 9.0, 0.0, 6.0, 350.0, 6.0, 8.0)
    ff.box("lib_door_head", "mullion", 9.0, 0.0, 350.0, 362.0, 8.0, 400.0)
    ff.box("lib_door_handle", "brass", 15.0, 70.0, 92.0, 100.0, 3.0, 6.0)
    ff.box("lib_overdoor", "glass", 4.0, 0.0, 362.0, LIB_H - 140.0, 3.0, 380.0)
    canopy(ff, 0.0, 0.0, LIB_G - 120.0, 280.0, 620.0, posts=False, edge="steel", yaw=90.0)
    ff.text("lib_name", name.upper(), 200.0, 0.0, LIB_H - 70.0, 30.0, (28, 28, 30))
    ff.light("lib_entrance_light", 120.0, 0.0, LIB_G - 160.0, 500.0, 700.0, (255, 220, 170))
    faces = face_frames(mf, LIB_W, LIB_D)
    for key in ("left", "right", "back"):
        ff2, L2 = faces[key]
        punched(ff2, rng, L2 - 240.0, LIB_G, LIB_H, 380.0, 340.0, 150.0, 170.0, trim="stone_trim", lit_share=0.4)
        ff2.box("lib_base_course", "stone_white", 12.0, 0.0, 0.0, 90.0, 24.0, L2)
        for i in range(5):
            u = -L2 / 2.0 + L2 * (i + 0.5) / 5.0
            ff2.box("lib_slit", "window_dim", 2.0, u, 110.0, LIB_G - 40.0, 2.0, 26.0)
    bf, _ = faces["back"]
    bf.box("lib_back_door", "glass", 3.0, 0.0, 6.0, 300.0, 3.0, 300.0)
    bf.box("lib_back_frame", "mullion", 7.0, 0.0, 300.0, 320.0, 8.0, 340.0)
    roof_top(mf, rng, LIB_W, LIB_D, LIB_H, parapet_mk="stone_white", garden=True)


def build_library(b, clear, rng, block):
    """Fill an empty block with the Northwest library: the building on its plinth, a forecourt on the street,
    a reading garden with a reflecting pool behind, and the block ring."""
    cx, cy = block_centre(block)
    f = Frame(b, cx, cy, 0.0, front_yaw(block))
    xf = HALF - RIM - LIB_W / 2.0
    s = find_lot(clear, [f.world(xf, 0.0)], LIB_W, LIB_D, LIB_H + 700.0, f.yaw, f"library on {block}")
    if s is None:
        return False
    mf = site_frame(b, s)
    plinth(mf, s)
    row_steps(mf, clear, s, 0.0, 700.0, f"library steps {block}")
    row_steps(mf, clear, s, 0.0, 500.0, f"library garden steps {block}", back=True)
    claim_site(clear, s, 20.0)
    name = LIB_NAMES[rng.randrange(len(LIB_NAMES))]
    library_body(b, rng, mf, name)
    log(f"  library on {block}: {name}")
    # forecourt between the plinth and job 34's sidewalk
    gf = Frame(b, cx, cy, 0.0, f.yaw)
    sidewalk_band(b, clear, rng, gf, block, HALF + 20.0, -LINE, LINE, cafe=True)
    bf = Frame(b, cx, cy, 0.0, f.yaw + 180.0)
    sidewalk_band(b, clear, rng, bf, block, FACE, -LINE, LINE)
    for yaw in (90.0, -90.0):
        sf = Frame(b, cx, cy, 0.0, f.yaw + yaw)
        sidewalk_band(b, clear, rng, sf, block, FACE, -(HALF + 20.0), HALF + 20.0)
    # reading garden: lawn either side of a path and a pool plaza
    for x0, x1 in ((-FACE, -2500.0), (-1100.0, 900.0)):
        pave_strip(b, clear, gf, x0, x1, 160.0, FACE, mk="lawn")
        pave_strip(b, clear, gf, x0, x1, -FACE, -160.0, mk="lawn")
    pave_strip(b, clear, gf, -2500.0, -1100.0, 700.0, FACE, mk="lawn")
    pave_strip(b, clear, gf, -2500.0, -1100.0, -FACE, -700.0, mk="lawn")
    pave_strip(b, clear, gf, -FACE, -2500.0, -160.0, 160.0, mk="pavers_light")
    pave_strip(b, clear, gf, -1100.0, 900.0, -160.0, 160.0, mk="pavers_light")
    pave_strip(b, clear, gf, -2500.0, -1100.0, -700.0, 700.0, mk="pavers_light")
    for y0, y1 in ((1700.0, FACE), (-FACE, -1700.0)):     # side plazas wrapping the library out to the street
        pave_strip(b, clear, gf, 900.0, HALF + 20.0, y0, y1, mk="pavers")
    pool(b, clear, gf, -1800.0, 0.0, 320.0, block)
    for lx, ly in ((-2700.0, 900.0), (-2700.0, -900.0), (-1500.0, 1150.0), (-1500.0, -1150.0),
                   (-500.0, 900.0), (-500.0, -900.0)):
        tree_at(b, clear, rng, gf, lx, ly, block, h=rng.uniform(850.0, 1100.0), half=200.0, what="garden tree",
                light=(ly > 0), grate=False)
    for lx, ly, yaw in ((-2200.0, 420.0, 90.0), (-2200.0, -420.0, -90.0), (-800.0, 420.0, 90.0),
                       (-800.0, -420.0, -90.0)):
        bench_at(b, clear, gf, lx, ly, yaw, block)
    for lx, ly in ((-2450.0, 0.0), (-1150.0, 0.0)):
        lamp_at(b, clear, gf, lx, ly, block)
    for lx in (-300.0, 300.0):
        planter_at(b, clear, rng, gf, lx, LIB_D / 2.0 + 500.0, 700.0, 240.0, block)
        topiary_at(b, clear, gf, lx, -LIB_D / 2.0 - 500.0, block, kind=2, size=1.2)
    art_at(b, clear, rng, gf, -2900.0, 900.0, block, kind=2, scale=1.2)
    bump("library blocks")
    return True


# ================================================================== empty blocks and run
def block_hits(clear, block):
    """Labels of the obstacle boxes Clearance finds anywhere in this block, with how many pieces each has."""
    x0, x1, y0, y1 = OP.block(block)
    q = (x0, x1, y0, y1, -1.0e6, 1.0e6)
    hits = {}
    for i in clear._hits(q, 0.0):
        label = clear.boxes[i][1]
        hits[label] = hits.get(label, 0) + 1
    return hits


def run():
    load_materials()            # before anything is destroyed: a missing material stops the run with the old build intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    blocks = DP.theme_blocks(THEME)
    log(f"district blocks: {', '.join(blocks)}")
    clear = CC.Clearance(own_prefix=P, log=log)
    free = []
    for block in blocks:
        hits = block_hits(clear, block)
        built = {k: v for k, v in hits.items() if k.startswith("onwx_")}
        if built:
            log(f"{block}: job 38 built here ({sum(built.values())} pieces) - left alone")
        else:
            other = sorted(hits)
            log(f"{block}: empty" + (f"; other pieces in it: {', '.join(other[:6])}" if other else ""))
            free.append(block)
    if not free:
        log("no empty blocks in Northwest: nothing to fill")
    else:
        names = {k: list(v) for k, v in NAMES.items()}
        for k in names:
            random.Random(OP.seed(k + "-names")).shuffle(names[k])
        lib_block = sorted(free, key=OP.seed)[0] if len(free) > 1 else free[0]
        log(f"filling {len(free)} empty block(s): {', '.join(free)}; library on {lib_block}")
        batch = Batch()
        for block in free:
            rng = random.Random(OP.seed(block))
            if len(names["ground"]) < 24:
                names["ground"] = rng.sample(NAMES["ground"], len(NAMES["ground"])) + names["ground"]
            if len(names["building"]) < 8:
                names["building"] = rng.sample(NAMES["building"], len(NAMES["building"])) + names["building"]
            local = Batch()
            try:
                if block == lib_block:
                    ok = build_library(local, clear, rng, block)
                    if not ok:
                        log(f"library did not fit on {block}; trying apartments")
                        ok = build_apartments(local, clear, rng, block, names["ground"], names["building"])
                else:
                    ok = build_apartments(local, clear, rng, block, names["ground"], names["building"])
            except Exception as e:  # noqa: BLE001
                log(f"FAILED on {block}, nothing from it kept: {e}\n{traceback.format_exc()[-1500:]}")
                SKIPPED.append(f"{block} (error)")
                continue
            if ok:
                batch.merge(local)
                bump("blocks filled")
                log(f"{block}: built")
            else:
                SKIPPED.append(block)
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
