"""arts_infill: the Arts District's skipped lots, filled (job 82 of the office swarm).

SWARM.md job table, row 82, word for word:
"The Arts District: fill skipped lots (studio lofts, a design school, a glass gallery pavilion)"

SWARM.md, "Wave 2 (Ryan, Dec 12 night): jobs 80-111, in three layers", the rule this job follows, word for word:
"District buildings (80-86): fill what the district jobs left empty. Find empty blocks at run time: a block where
city_clear.Clearance finds no building is empty; never guess. Build on district_plan.theme_blocks(...) with that
district's theme and the same rules as 35-39 (EDGE_KEEP, plinths, skip steep lots). If the district's own script
isn't on main yet, read it on its branch (swarm/out_north, swarm/out_south, swarm/out_west) and build against it."
Ryan, on the wave: "There's a lot more that we still need to build, so I want you to let her rip."

SWARM.md, the Arts District theme, word for word:
"37 The Arts District: galleries with big white rooms behind tall glass, furniture and design showrooms (Ryan: walk
round a couch instead of looking at website pictures; the ground floor is one big lit showroom with sofas, tables
and lamps set out), a market hall with rows of small stalls for trinkets and small sellers, classrooms, two small
theaters, and coffee shops. Mostly 3-8 storeys, lots of trees and public art."

What it builds: on every block of district_plan.theme_blocks("arts") where city_clear.Clearance finds no building
(out_west, job 37, skipped it), one infill, taken in turn: a court of studio lofts (a broad loft bar at the front,
two loft wings at the back, a planted court with trees, benches, art and a lamp between them), a design school
(the Arts District's school bar with its lawn court), or a glass gallery pavilion (a gallery whose upper side
walls are curtain wall, so it reads as glass on three sides). Blocks with anything in them are left alone; if
every block reads empty (out_west not in the level), it stops without building, so the district is never doubled.
Label prefix artix_, folder City/Outskirts/West/Infill. Built against out_west.py on swarm/out_west (job 37).

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with artix_, and nothing else. It never
  moves, hides or deletes anything it did not make. Its "Removes" is nothing.
- Every footprint is checked with city_clear.Clearance before anything is placed (footprint, plinth rim and full
  height) and claimed after: buildings, lofts, courts, trees, sculptures, benches, lamps. Paving checks each tile.
  A spot with no ground, steeper than outskirts_plan.SLOPE_BUILD, or in the way is skipped and logged.
- Every building sits on a stone plinth from under the lowest ground of its footprint to a base above the highest,
  so nothing floats or sinks, and stays EDGE_KEEP inside the block line.
- Fixed seed per block (outskirts_plan.seed), so a re-run gives the same district. Repeated parts are instanced.

Run in the live editor (PC session only, after job 37 out_west):
    py "Scripts/arts_infill.py"
Log: arts_infill.txt next to this script.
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

P = "artix_"
FOLDER = "City/Outskirts/West/Infill"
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
    "uplight_lens": [LX + "M_Lifex_UplightLens"],
    "int_library": [SF + "MI_SF_Panel_library", SF + "MI_SF_Panel_upper"],
    "int_lobby": [SF + "MI_SF_Panel_upper_dining", SF + "MI_SF_Panel_upper"],
    "deck": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
}

# Invented names only (never a real business).
NAMES = {
    "gallery": ["Halvorsen White", "Gallery Ostrum", "The Lumen Rooms", "Kessa Contemporary", "Galerie Noor & Vale",
                "The Pale Hall"],
    "school": ["Westside School of Design", "The Atelier Academy", "Carrow School of Art"],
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


# ================================================================== the Arts District
INNER = 6000.0         # a block's buildable square: 90 m less EDGE_KEEP each side
HALF = INNER / 2.0
FACE = HALF + RIM + 50.0
LINE = HALF + OP.EDGE_KEEP - LINE_KEEP      # local x of the block line, less LINE_KEEP
PAVE_LINE = HALF + OP.EDGE_KEEP - PAVE_KEEP - 2.0   # pave_strip edge for the ring: its tiles overrun their cell by 2 cm
MAIN_X = (50.0, HALF - RIM)                 # the main building's front zone (local x), its plinth inside HALF
LOFT_X = (-HALF + RIM, -1150.0)             # the two back lofts (local x)
ART = ("art_a", "art_b", "art_c", "art_d", "art_e", "art_f", "art_g", "art_h")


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
    for key in ("left", "right"):                                   # glass pavilion: curtain wall, not punched holes
        ff, L = faces[key]
        curtain_wall(ff, rng, -L / 2.0 + 60.0, L / 2.0 - 60.0, g, H, 420.0, 220.0, glass="window_dark",
                     lit="window_lit", lit_share=0.3, mull="mullion_light", spandrel=mk, depth=0.0)
    ff, L = faces["back"]
    punched(ff, rng, L - 200.0, g, H, 420.0, 900.0, 120.0, 260.0, trim="white_trim", lit_share=0.3, sill_h=80.0)
    roof_top(mf, rng, w, d, H, parapet_mk=mk)
    for k in range(3):
        mf.box("gal_skylight", "glass", fx - R / 2.0 - 200.0, -1800.0 + k * 1800.0, H + 20.0, H + 90.0, 600.0, 900.0)
        mf.box("gal_skylight_frame", "mullion_light", fx - R / 2.0 - 200.0, -1800.0 + k * 1800.0, H + 90.0, H + 94.0,
               606.0, 906.0)
    back_lofts(b, clear, rng, f, block, studios)
    block_grounds(b, clear, rng, f, block, w, d)
    log(f"  glass gallery pavilion '{name}' on {block}: {1 + ups} storeys")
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


# ================================================================== infill
FILLS = ("lofts", "school", "pavilion")   # taken in turn over the empty blocks


def build_loft_court(b, clear, rng, block, names):
    """A court of studio lofts: a broad loft bar at the front of the block, two loft wings at the back, and the
    planted court between them with its trees, benches, sculpture and a lamp."""
    cx, cy = block_centre(block)
    f = Frame(b, cx, cy, 0.0, front_yaw(block))
    w, d = 2200.0, 5400.0
    ok = loft(b, clear, rng, f, MAIN_X[1] - w / 2.0, 0.0, w, d, rng.randint(4, 7), block, names)
    if not ok:
        SKIPPED.append(f"front loft on {block}")
    n = back_lofts(b, clear, rng, f, block, names)
    block_grounds(b, clear, rng, f, block, w, d, lawn=True)
    lamp_at(b, clear, f, -550.0, 2300.0, block)
    log(f"  loft court on {block}: front loft {'yes' if ok else 'skipped'}, {n} back lofts")
    return ok or n > 0


def block_reason(clear, block):
    """What Clearance finds in the block's buildable square, or None when the district built nothing there. The z
    range spans everything a building, tree or garage can occupy, so a roof can never read as empty ground."""
    cx, cy = block_centre(block)
    return clear.blocked_by(cx - HALF, cx + HALF, cy - HALF, cy + HALF, -20000.0, 20000.0)


def run():
    load_materials()          # before anything is destroyed: a missing material stops the run with the old build intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    blocks = DP.theme_blocks(THEME)
    log(f"blocks: {', '.join(blocks)}")
    empty = []
    for block in blocks:
        why = block_reason(clear, block)
        if why is None:
            empty.append(block)
        else:
            log(f"{block}: already built ({why}), left alone")
    if not empty:
        log("no empty block: nothing to fill")
        return
    if len(empty) == len(blocks):
        raise RuntimeError(f"all {len(blocks)} Arts District blocks read as empty: out_west (job 37) has not run in "
                           f"this level. Nothing built, so the district is never doubled.")
    names = {k: list(v) for k, v in NAMES.items()}
    for k in names:
        random.Random(OP.seed(k + "-names")).shuffle(names[k])
    batch = Batch()
    for i, block in enumerate(empty):
        use = FILLS[i % len(FILLS)]
        rng = random.Random(OP.seed(block))
        studios = list(names["studio"])
        rng.shuffle(studios)
        local = Batch()
        try:
            if use == "lofts":
                ok = build_loft_court(local, clear, rng, block, studios)
            elif use == "school":
                ok = build_classrooms(local, clear, rng, block,
                                      names["school"].pop() if names["school"] else "The Atelier", studios)
            else:
                ok = build_gallery(local, clear, rng, block,
                                   names["gallery"].pop() if names["gallery"] else "The Pale Hall", studios)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED on {block} ({use}), nothing from it kept: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"{use} {block} (error)")
            continue
        if ok:
            batch.merge(local)
            bump(f"infill {use}")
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
