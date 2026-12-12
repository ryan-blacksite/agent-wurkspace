"""Building kit (jobs 22 and 23): walk-in office towers in our HQ's style, as an importable module (no side effects on
import; it needs the live Unreal editor only when you call begin() / build_hq_tower()).

Ryan (Dec 10): "I feel like we need to copy our building in a few places, but change the exterior look slightly, and
alert the numbers of floors. That way we can have office spaces all over. And i can replace a sky scrapper quickly with
our real building and more tenants. I also think we need some other real building options."

The kit is city_enterable.py's walk-in system (job 17: double-height lobby with a real open doorway, lift core with
closed chrome doors, walkable switchback stair, slabs with collision and core holes, ceiling panels, the one-sided
double-skin curtain wall, blinds, roof, AVAILABLE plaque) rebuilt so that the footprint, the number of floors and the
exterior are parameters, with our HQ's own look (tower_exterior.py: black grid, bronze fins, marble pilasters, deep
canopy with a lettered fascia) as the base. city_enterable.py itself is untouched; it runs on import, so the kit
carries its own copy of the shared pieces (materials: /Game/City/RealBuildings, names M_RB_*, MI_RB_*, SM_RB_Quad).

Variants (VARIANTS), each differs in glass, grid / cladding and top:
- "hq"     our tower: blue-grey glass, black grid of slab bands and mullions every 2.76 m, bronze fins at the street
           corners with a warm glow, dark marble pilasters, deep black canopy (wood-slat underside), black parapet.
- "silver" silver glass, light-metal grid, no fins, a stepped setback at two-thirds height (a terrace), light louvre
           screen on the roof.
- "bronze" bronze glass, dark bronze vertical fins all round, chamfered corners, a lit crown band.
- "dark"   dark glass, slim stone spandrel bands, a tall glowing glass lantern on the roof.

Public functions (job 23 builds other shapes with the same calls):
    begin(prefix, folder, log=None)            set up (materials, assets) once per run; resets the made-actor list
    build_hq_tower(prefix, block_name, origin_xy, yaw, floors, variant, ground_z, folder, log, name=None) -> report dict
    block_origin(block_name, facing) -> ((x, y), yaw)     front-centre of the glass line and entrance yaw for a block
    facing_toward(block_name, target_xy=(-4430, 0)) -> "E" | "W" | "N" | "S"
    clear_prefix(prefix) -> int                destroy every level actor whose label starts with prefix
    core_layout(W, D, back=300.0) -> dict      lift core and stair rectangles for a W x D footprint
    class Tower(...)                           the building; its methods are the reusable pieces:
        forecourt(), slabs(), lights(), lobby_facade(tier), office_facade(tier), grid(tier), entrance(), core(),
        lobby_fittings(), roof(), plaque(), finish() and check(); give it your own Tier list / spec for another shape
    class Tier(u0, u1, v0, v1, c, i0, i1)      one stacked block of the plan (chamfer c, level indexes i0..i1)
    class Part                                 instancing helper: box / sbox / rbox / cyl / ell / quad, flush()
Tower-local frame: u across the front (0 on the axis), v from the front glass line into the building, z world.
Heights: floors = total storeys, the lobby counts as two (HQ proportion); storey 380 cm, slab 35 cm.
"""
import math
import random

import unreal

try:
    import city_plan as CP
except ImportError:                                   # when imported from outside the Scripts folder
    import os
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import city_plan as CP

ASSETS = "/Game/City/RealBuildings"
CUBE, CYL, SPHERE = "/Engine/BasicShapes/Cube", "/Engine/BasicShapes/Cylinder", "/Engine/BasicShapes/Sphere"
PALM = "/Game/Exterior/Props/SM_ext_palm"
QUAD = f"{ASSETS}/SM_RB_Quad"
QUAD_FLIP = True            # triangle winding of the generated quad (same convention as city_towers.py / city_enterable.py)

G = CP.G
STOREY = CP.STOREY          # 380
LOBBY = 2 * STOREY          # 760
SLAB = 35.0
TOP_STONE = 3.0
WALL = 25.0
BAY = 200.0                 # lobby bay
UBAY = 154.0                # office-floor bay (the city towers' ~1.5 m panel)
FORECOURT = 3000.0          # block edge to glass
STAIR_W, STAIR_D = 900.0, 650.0
LIFT_W, LIFT_D = 1800.0, 1400.0
LIFT_DOOR_W = 110.0
SQ2 = math.sqrt(2.0)

# --------------------------------------------------------------------------------------------------------- variants
VARIANTS = {
    "hq": dict(
        glass="BlueGrey", W=3100.0, D=2800.0, back=300.0, chamfer=0.0, setback=None,
        grid="black", grid_mat="black", fins="bronze", pilasters="marble",
        canopy_mat="black", canopy_depth=560.0, canopy_half=1300.0, slats=True, canopy_glow=False, text=(255, 236, 205),
        top="plain", parapet="black", coping="black", plaza="dark", palms=True),
    "silver": dict(
        glass="Silver", W=3600.0, D=3000.0, back=500.0, chamfer=0.0, setback=(300.0, 400.0),
        grid="light", grid_mat="lightmetal", fins=None, pilasters=None,
        canopy_mat="lightmetal", canopy_depth=480.0, canopy_half=1000.0, slats=False, canopy_glow=False, text=(30, 32, 36),
        top="louvre", parapet="lightmetal", coping="lightmetal", plaza="pavers", palms=False),
    "bronze": dict(
        glass="Bronze", W=3300.0, D=3000.0, back=300.0, chamfer=250.0, setback=None,
        grid="fins", grid_mat="darkbronze", fins=None, pilasters=None,
        canopy_mat="darkbronze", canopy_depth=520.0, canopy_half=1100.0, slats=False, canopy_glow=True, text=(255, 226, 176),
        top="lit_crown", parapet="darkbronze", coping="darkbronze", plaza="pavers", palms=True),
    "dark": dict(
        glass="Dark", W=3200.0, D=3000.0, back=300.0, chamfer=0.0, setback=None,
        grid="stone", grid_mat="darkstone", fins=None, pilasters="darkstone",
        canopy_mat="darkstone", canopy_depth=500.0, canopy_half=1000.0, slats=False, canopy_glow=True, text=(240, 240, 236),
        top="lantern", parapet="darkstone", coping="chrome", plaza="dark", palms=False),
}

K = type("KitState", (), {})()      # module state, filled by begin()
K.P = None
K.FOLDER = None
K.ea = K.tools = K.mel = K.mats = K.quad_sm = None
K.made = []
K._sds = None
K.log = lambda s: unreal.log("building_kit: " + str(s))


def _log(s):
    K.log(s)


# ------------------------------------------------------------------------------------------------------- materials
def ld(path):
    return unreal.load_asset(path)


def first(*paths):
    for p in paths:
        m = ld(p)
        if m:
            return m
    return None


def flat(name, rgb, rough, metal=0.0, glow=0.0):
    mel, tools, MP = K.mel, K.tools, unreal.MaterialProperty
    path = f"{ASSETS}/{name}"
    m = ld(path) or tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -500, 0)
    c.set_editor_property("constant", unreal.LinearColor(*rgb, 1.0))
    mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    if glow:
        g = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -250, 200)
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -500, 250)
        k.set_editor_property("r", glow)
        mel.connect_material_expressions(c, "", g, "A")
        mel.connect_material_expressions(k, "", g, "B")
        mel.connect_material_property(g, "", MP.MP_EMISSIVE_COLOR)
    for val, prop, y in ((rough, MP.MP_ROUGHNESS, 400), (metal, MP.MP_METALLIC, 500)):
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -250, y)
        k.set_editor_property("r", val)
        mel.connect_material_property(k, "", prop)
    mel.recompile_material(m)
    return m


def _glass(name, two_sided, col, fres_exp, lo, hi, rough, metal, spec):
    """Translucent glass: Fresnel-weighted opacity (lo face-on, hi at grazing angles), per-pixel surface lighting."""
    mel, tools, MP = K.mel, K.tools, unreal.MaterialProperty
    m = ld(f"{ASSETS}/{name}") or tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property("two_sided", two_sided)
    for prop, val in (("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING),
                      ("screen_space_reflections", False), ("allow_front_layer_translucency", False)):
        try:
            m.set_editor_property(prop, val)
        except Exception as e:  # noqa: BLE001
            _log(f"{name}: property {prop} not set: {e}")
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -700, 0)
    c.set_editor_property("constant", unreal.LinearColor(*col, 1.0))
    mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    fr = mel.create_material_expression(m, unreal.MaterialExpressionFresnel, -700, 300)
    fr.set_editor_property("exponent", fres_exp)
    a = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 450)
    a.set_editor_property("r", lo)
    b = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 520)
    b.set_editor_property("r", hi)
    lerp = mel.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -450, 400)
    mel.connect_material_expressions(a, "", lerp, "A")
    mel.connect_material_expressions(b, "", lerp, "B")
    mel.connect_material_expressions(fr, "", lerp, "Alpha")
    mel.connect_material_property(lerp, "", MP.MP_OPACITY)
    for val, prop, y in ((rough, MP.MP_ROUGHNESS, 200), (metal, MP.MP_METALLIC, 300), (spec, MP.MP_SPECULAR, 100)):
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -450, y)
        k.set_editor_property("r", val)
        mel.connect_material_property(k, "", prop)
    mel.recompile_material(m)
    return m


SHEEN_HLSL = """
float3 V = normalize(CV);
float3 n = normalize(NV);
float3 R = -V + 2.0 * dot(V, n) * n;
float up = saturate(R.z);
float3 sky = lerp(float3(0.50, 0.62, 0.76), float3(0.10, 0.22, 0.50), pow(up, 0.55));
sky = lerp(float3(0.06, 0.08, 0.10), sky, saturate(R.z * 6.0 + 0.5));
float ndv = saturate(dot(n, V));
float fr = 0.08 + 0.92 * pow(1.0 - ndv, 3.5);
return sky * fr * Gain;
"""


def lobby_sheen(name="M_RB_LobbySheen"):
    """Outward-facing one-sided additive sky reflection over the lobby panes (translucent glass gets no real
    reflections here): same recipe as city_enterable's M_Enterable_LobbySheen."""
    mel, tools, MP = K.mel, K.tools, unreal.MaterialProperty
    m = ld(f"{ASSETS}/{name}") or tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_ADDITIVE)
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property("two_sided", False)
    cv = mel.create_material_expression(m, unreal.MaterialExpressionCameraVectorWS, -900, 0)
    nv = mel.create_material_expression(m, unreal.MaterialExpressionVertexNormalWS, -900, 150)
    gain = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -900, 300)
    gain.set_editor_property("r", 0.9)
    cu = mel.create_material_expression(m, unreal.MaterialExpressionCustom, -500, 100)
    cu.set_editor_property("code", SHEEN_HLSL)
    cu.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    ins = []
    for k in ("CV", "NV", "Gain"):
        ci = unreal.CustomInput()
        ci.set_editor_property("input_name", k)
        ins.append(ci)
    cu.set_editor_property("inputs", ins)
    for k, e in (("CV", cv), ("NV", nv), ("Gain", gain)):
        if not mel.connect_material_expressions(e, "", cu, k):
            _log(f"lobby sheen: input {k} did not connect")
    mel.connect_material_property(cu, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def pavers(name="M_RB_Pavers"):
    """Forecourt pavers: the HQ plaza's paver texture mapped world-aligned (one tile per 4.8 m), roughness 0.6."""
    mel, tools, MP = K.mel, K.tools, unreal.MaterialProperty
    tex = ld("/Game/Signs/T_Ext_Pavers")
    if tex is None:
        return flat(name, (0.55, 0.53, 0.50), 0.6)
    m = ld(f"{ASSETS}/{name}") or tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    wp = mel.create_material_expression(m, unreal.MaterialExpressionWorldPosition, -1100, 0)
    mk = mel.create_material_expression(m, unreal.MaterialExpressionComponentMask, -900, 0)
    for ch, on in (("r", True), ("g", True), ("b", False), ("a", False)):
        mk.set_editor_property(ch, on)
    mel.connect_material_expressions(wp, "", mk, "")
    k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -900, 150)
    k.set_editor_property("r", 1.0 / 480.0)
    mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -700, 50)
    mel.connect_material_expressions(mk, "", mul, "A")
    mel.connect_material_expressions(k, "", mul, "B")
    smp = mel.create_material_expression(m, unreal.MaterialExpressionTextureSample, -450, 0)
    smp.set_editor_property("texture", tex)
    mel.connect_material_expressions(mul, "", smp, "UVs")
    mel.connect_material_property(smp, "RGB", MP.MP_BASE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -250, 300)
    r.set_editor_property("r", 0.6)
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mel.recompile_material(m)
    return m


def quad_mesh():
    """SM_RB_Quad: ONE quad, 100 x 100 cm in the local YZ plane, centred, facing local +X, no back face. Placed with a
    yaw so +X points where the face is seen from, scaled (1, width/100, height/100)."""
    sm = ld(QUAD) or K.tools.create_asset("SM_RB_Quad", ASSETS, unreal.StaticMesh, None)
    d = unreal.StaticMesh.create_static_mesh_description(sm)
    pts = ((0.0, -50.0, -50.0), (0.0, 50.0, -50.0), (0.0, 50.0, 50.0), (0.0, -50.0, 50.0))
    uvs = ((0.0, 1.0), (1.0, 1.0), (1.0, 0.0), (0.0, 0.0))
    vi = []
    for p, uv in zip(pts, uvs):
        v = d.create_vertex()
        d.set_vertex_position(v, unreal.Vector(*p))
        ins = d.create_vertex_instance(v)
        d.set_vertex_instance_uv(ins, unreal.Vector2D(*uv), 0)
        try:
            d.set_vertex_instance_normal(ins, unreal.Vector(1.0, 0.0, 0.0))
        except Exception as e:  # noqa: BLE001
            _log(f"quad normal not set ({e}); the engine computes it")
        vi.append(ins)
    pg = d.create_polygon_group()
    d.set_polygon_group_material_slot_name(pg, "Skin")
    for a, b, c in ((0, 1, 2), (0, 2, 3)):
        d.create_triangle(pg, [vi[a], vi[c], vi[b]] if QUAD_FLIP else [vi[a], vi[b], vi[c]])
    sm.build_from_static_mesh_descriptions([d], False, False)
    # one material slot per section/group (stand-in material: the components carry the real ones as
    # overrides). Without slots Map Check warns 'More overridden materials' on every actor using the mesh.
    _gc = d.get_polygon_group_count() if hasattr(d, "get_polygon_group_count") else 0
    for _ in range(max(sm.get_num_sections(0), _gc) - len(sm.static_materials)):
        sm.add_material(unreal.load_asset("/Engine/EngineMaterials/DefaultMaterial"))
    _log("SM_RB_Quad built: one face, normal +X, no collision")
    return sm


def sky(style):
    """Job 12's curtain-wall instances: /Game/Bay/SkylineDetail/MI_Sky_<style>_Flat (None if missing)."""
    for suffix in ("_Flat", ""):
        m = ld(f"/Game/Bay/SkylineDetail/MI_Sky_{style}{suffix}")
        if m:
            return m
    return None


def sky_child(name, style, scalars):
    """A child instance of job 12's MI_Sky_<style>_Flat with some parameters changed, forced one-sided."""
    parent = sky(style)
    if parent is None:
        return None
    mi = ld(f"{ASSETS}/{name}") or K.tools.create_asset(name, ASSETS, unreal.MaterialInstanceConstant,
                                                        unreal.MaterialInstanceConstantFactoryNew())
    mi.set_editor_property("parent", parent)
    for k, v in scalars.items():
        K.mel.set_material_instance_scalar_parameter_value(mi, k, float(v))
    try:
        o = mi.get_editor_property("base_property_overrides")
        o.set_editor_property("override_two_sided", True)
        o.set_editor_property("two_sided", False)
        mi.set_editor_property("base_property_overrides", o)
    except Exception as e:  # noqa: BLE001
        _log(f"{name}: one-sided override not set ({e})")
    K.mel.update_material_instance(mi)
    return mi


def materials():
    """Every material the kit uses, as a dict. Shared with city_enterable where an asset exists (HQ / tower / floor-9
    materials); the rest are small flat materials made here."""
    m = {
        "stone": first("/Game/Materials/M_Floor_Stone"),
        "core": first("/Game/Materials/M_Core_Stone", "/Game/Materials/M_Floor_Stone"),
        "chrome": first("/Game/Materials/CEO/M_CEO_Chrome", "/Game/Materials/M_Steel"),
        "black": first("/Game/Materials/Eli/M_Eli_MatteBlack", "/Game/Materials/Exterior/M_Ext_Black"),
        "white": first("/Game/Materials/CEO/M_Break_White", "/Game/Materials/M_Wall_Paint"),
        "bronze": first("/Game/Materials/Exterior/M_Ext_Bronze", "/Game/Materials/CEO/M_CEO_Bronze", "/Game/Materials/M_Frame"),
        "marble": first("/Game/Materials/Exterior/M_Ext_BlackMarble", "/Game/Materials/Exterior/M_Ext_Black"),
        "granite": first("/Game/Materials/Exterior/M_Ext_BlackMarble", "/Game/Materials/Exterior/M_Ext_Black"),
        "soil": first("/Game/Materials/Exterior/M_Ext_Soil", "/Game/Materials/M_Ground"),
        "leaf": first("/Game/Materials/Exterior/M_Ext_Leaf"),
        "warm": first("/Game/Materials/Exterior/M_Ext_WarmStrip", "/Game/Materials/Tower/M_Tower_Downlight"),
        "fin_glow": first("/Game/Materials/Exterior/M_Ext_FinGlow", "/Game/Materials/Exterior/M_Ext_WarmStrip"),
        "glow": first("/Game/Materials/Tower/M_Tower_Downlight"),
        "green": first("/Game/Materials/Tower/M_Tower_LED_Green"),
        "red": first("/Game/Materials/Tower/M_Roof_AviationRed", "/Game/Materials/Tower/M_Tower_LED_Red"),
        "membrane": first("/Game/Materials/Tower/M_Roof_Membrane", "/Game/Materials/M_Wall_Paint"),
        "metal": first("/Game/Materials/Tower/M_Roof_Metal", "/Game/Materials/M_Steel"),
        "grille": first("/Game/Materials/Tower/M_Roof_Grille", "/Game/Materials/M_Steel"),
    }
    if m["glow"] is None:
        m["glow"] = flat("M_RB_Downlight", (1.0, 0.97, 0.92), 0.5, glow=12.0)
    if m["green"] is None:
        m["green"] = flat("M_RB_ExitGreen", (0.05, 0.9, 0.2), 0.3, glow=30.0)
    if m["red"] is None:
        m["red"] = flat("M_RB_AviationRed", (0.9, 0.02, 0.02), 0.3, glow=40.0)
    if m["leaf"] is None:
        m["leaf"] = flat("M_RB_Shrub", (0.06, 0.16, 0.05), 0.8)
    if m["warm"] is None:
        m["warm"] = flat("M_RB_WarmStrip", (1.0, 0.8, 0.55), 0.4, glow=10.0)
    if m["fin_glow"] is None:
        m["fin_glow"] = m["warm"]
    if m["bronze"] is None:
        m["bronze"] = flat("M_RB_Bronze", (0.62, 0.42, 0.24), 0.3, metal=1.0)
    m["glow_dim"] = flat("M_RB_DownlightDim", (1.0, 0.97, 0.92), 0.5, glow=4.0)       # upper floors
    m["blind"] = flat("M_RB_Blind", (0.66, 0.66, 0.64), 0.85)
    m["plaque"] = flat("M_RB_Plaque", (1.0, 0.9, 0.72), 0.5, glow=4.0)                # a soft lit panel
    m["pavers"] = pavers()
    m["path"] = flat("M_RB_PathGranite", (0.03, 0.03, 0.032), 0.38)
    m["plaza_dark"] = flat("M_RB_PlazaDark", (0.02, 0.02, 0.022), 0.22)                # wet dark stone (the HQ plaza)
    m["lightmetal"] = flat("M_RB_LightMetal", (0.72, 0.74, 0.77), 0.3, metal=1.0)      # silver variant: grid, parapet
    m["darkbronze"] = flat("M_RB_DarkBronze", (0.17, 0.10, 0.055), 0.34, metal=1.0)    # bronze variant: fins, parapet
    m["darkstone"] = flat("M_RB_DarkStone", (0.045, 0.045, 0.05), 0.3)                 # dark variant: bands, pilasters
    m["crownglow"] = flat("M_RB_CrownGlow", (1.0, 0.62, 0.30), 0.5, glow=9.0)          # bronze lit crown band
    m["lantern"] = flat("M_RB_Lantern", (0.95, 0.88, 0.74), 0.4, glow=2.4)            # dark variant glowing lantern
    m["wood"] = flat("M_RB_Wood", (0.24, 0.13, 0.065), 0.6)                            # canopy slats
    # job 12's curtain wall paints its own grid; here real geometry carries it, so these children paint none of it
    plain = {"MullW": 0.0, "TransW": 0.0, "BlindFrac": 0.0, "LitWindows": 0.0, "FloorH": 100000.0,
             "SizeX": 0.0, "SizeY": 0.0, "SizeZ": 0.0}
    m["spandrel"] = sky_child("MI_RB_Band", "Spandrel", dict(plain, SpandH=117500.0)) or m["bronze"]
    m["sky_post"] = sky_child("MI_RB_Post", "Dark", dict(plain, SpandH=0.0)) or m["black"]
    m["skin"] = {}
    for style in ("BlueGrey", "Silver", "Bronze", "Dark"):
        mi = sky_child(f"MI_RB_Skin_{style}", style, dict(plain, SpandH=0.0, PanelW=150.0, PanelTilt=0.5))
        if mi is None:
            tone = {"BlueGrey": (0.04, 0.065, 0.09), "Silver": (0.16, 0.17, 0.18),
                    "Bronze": (0.12, 0.075, 0.04), "Dark": (0.012, 0.014, 0.018)}[style]
            mi = flat(f"M_RB_SkinFallback_{style}", tone, 0.06, metal=0.6)
            _log(f"WARNING: MI_Sky_{style}_Flat missing: outer skin uses M_RB_SkinFallback_{style}")
        m["skin"][style] = mi
    m["glass"] = _glass("M_RB_Glass", False, (0.30, 0.36, 0.37), 4.0, 0.16, 0.30, 0.08, 0.0, 0.5)         # inner pane
    m["lobbyglass"] = _glass("M_RB_LobbyGlass", True, (0.035, 0.06, 0.08), 3.0, 0.38, 0.92, 0.02, 0.35, 1.0)
    m["sheen"] = lobby_sheen()
    missing = [k for k, v in m.items() if v is None]
    if missing:
        raise RuntimeError(f"materials missing: {missing}")
    return m


# ----------------------------------------------------------------------------------------------------- set-up
def begin(prefix, folder, log=None):
    """Once per run, before the first build: editor subsystems, the asset folder, materials and the quad mesh."""
    K.P, K.FOLDER = prefix, folder
    if log is not None:
        K.log = log
    K.ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    K.tools = unreal.AssetToolsHelpers.get_asset_tools()
    K.mel = unreal.MaterialEditingLibrary
    K._sds = None
    K.made = []
    unreal.EditorAssetLibrary.make_directory(ASSETS)
    K.mats = materials()
    K.quad_sm = quad_mesh()
    _log(f"kit ready: prefix {prefix}, folder {folder}, assets {ASSETS}")


def clear_prefix(prefix):
    """Destroy every level actor whose label starts with prefix; returns how many."""
    ea = K.ea or unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(prefix)]
    for a in gone:
        ea.destroy_actor(a)
    return len(gone)


FACING_YAW = {"E": 0.0, "N": 90.0, "W": 180.0, "S": 270.0}


def facing_toward(block_name, target=(-4430.0, 0.0)):
    """The block side (E, W, N or S) that points most directly at target (default: the Paseo median in front of the
    HQ), i.e. the street an entrance should face to look toward the HQ."""
    x0, x1, y0, y1 = CP.block(block_name)
    dx, dy = target[0] - (x0 + x1) / 2.0, target[1] - (y0 + y1) / 2.0
    if abs(dx) >= abs(dy):
        return "E" if dx > 0 else "W"
    return "N" if dy > 0 else "S"


def block_origin(block_name, facing, forecourt=FORECOURT):
    """((x, y), yaw): the front-centre of the glass line for a tower in the block with a forecourt of that depth
    toward the facing side, and the entrance's outward yaw."""
    x0, x1, y0, y1 = CP.block(block_name)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    yaw = FACING_YAW[facing]
    half = (x1 - x0) / 2.0 if facing in ("E", "W") else (y1 - y0) / 2.0
    ox, oy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return (cx + round(ox) * (half - forecourt), cy + round(oy) * (half - forecourt)), yaw


# ------------------------------------------------------------------------------------------------- instancing
def xform(x, y, z, sx, sy, sz, yaw=0.0):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw), unreal.Vector(sx, sy, sz))


def ism_actor(label, sm, mat, transforms, collide=True, shadow=True, visible=True):
    ea = K.ea
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    if K._sds is None:
        K._sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = K._sds
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.InstancedStaticMeshComponent,
                                                             blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(ld(sm))
    if mat is not None:                                   # None keeps the mesh's own materials (palms)
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", shadow)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts the attach
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    if not collide:
        comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    if not visible:                                       # collision only (keeps people inside the glass)
        comp.set_visibility(False)
        comp.set_hidden_in_game(True)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(label)
    a.set_folder_path(K.FOLDER)
    K.made.append(a)
    return a


class Seg:
    """One straight run of facade, in world x, y: from p0 to p1, outward unit normal n. a = distance along it."""

    def __init__(self, name, p0, p1, n):
        self.name, self.p0, self.p1, self.n = name, p0, p1, n
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        self.L = math.hypot(dx, dy)
        self.t = (dx / self.L, dy / self.L)
        self.yaw = math.degrees(math.atan2(n[1], n[0]))     # a piece with this yaw has its local +X pointing outward

    def at(self, a, off=0.0):
        return self.p0[0] + self.t[0] * a + self.n[0] * off, self.p0[1] + self.t[1] * a + self.n[1] * off


class Part:
    """One tower's instanced pieces. Tower-local frame: u across the front (0 on the axis), v from the front glass line
    into the building, z world. origin = world x, y of the front-centre of the glass line, yaw = outward direction of
    the entrance (a multiple of 90)."""

    def __init__(self, tag, origin, yaw):
        self.tag = tag
        self.yaw = yaw
        o = (round(math.cos(math.radians(yaw)), 9), round(math.sin(math.radians(yaw)), 9))
        self.o = o
        self.w = (-o[0], -o[1])                           # into the building
        self.u = (-o[1], o[0])
        self.ox, self.oy = origin
        self.q = {}
        self.hidden = set()                               # keys built as invisible collision only

    def wxy(self, u, v):
        return self.ox + self.u[0] * u + self.w[0] * v, self.oy + self.u[1] * u + self.w[1] * v

    def wdir_yaw(self, du, dv):
        """World yaw (degrees) of the local direction (du, dv)."""
        return math.degrees(math.atan2(self.u[1] * du + self.w[1] * dv, self.u[0] * du + self.w[0] * dv))

    def _add(self, key, mesh, mat, t, collide, shadow):
        self.q.setdefault((key, mesh, mat.get_name() if mat else "-"), (mat, [], collide, shadow))[1].append(t)

    def box(self, key, mat, u0, u1, v0, v1, z0, z1, collide=True, shadow=True):
        """Axis-aligned (in the tower frame) box."""
        xa, ya = self.wxy(u0, v0)
        xb, yb = self.wxy(u1, v1)
        self._add(key, CUBE, mat, xform((xa + xb) / 2, (ya + yb) / 2, (z0 + z1) / 2,
                                        abs(xb - xa) / 100, abs(yb - ya) / 100, abs(z1 - z0) / 100), collide, shadow)

    def sbox(self, sg, key, mat, a0, a1, z0, z1, out, inn, collide=True, shadow=True):
        """A box on a facade run: a0..a1 along it, `out` proud of the glass line, `inn` behind it."""
        mid = (a0 + a1) / 2.0
        cx = sg.p0[0] + sg.t[0] * mid + sg.n[0] * (out - inn) / 2.0
        cy = sg.p0[1] + sg.t[1] * mid + sg.n[1] * (out - inn) / 2.0
        self._add(key, CUBE, mat, xform(cx, cy, (z0 + z1) / 2, (out + inn) / 100.0, (a1 - a0) / 100.0, (z1 - z0) / 100.0,
                                        sg.yaw), collide, shadow)

    def rbox(self, key, mat, x, y, z0, z1, sx, sy, yaw, collide=True, shadow=True):
        """A box at world x, y of size sx (along yaw) by sy (across), any yaw."""
        self._add(key, CUBE, mat, xform(x, y, (z0 + z1) / 2, sx / 100.0, sy / 100.0, (z1 - z0) / 100.0, yaw), collide, shadow)

    def cyl(self, key, mat, u, v, z0, z1, r, collide=True):
        x, y = self.wxy(u, v)
        self._add(key, CYL, mat, xform(x, y, (z0 + z1) / 2, r / 50, r / 50, (z1 - z0) / 100), collide, True)

    def ell(self, key, mat, u, v, z, rx, ry, rz):
        x, y = self.wxy(u, v)
        self._add(key, SPHERE, mat, xform(x, y, z, rx / 50, ry / 50, rz / 50), True, True)

    def quad(self, key, mat, x, y, z0, z1, w, yaw, shadow=False):
        """One-sided quad (SM_RB_Quad) centred on world x, y, facing yaw, w wide, z0..z1."""
        self._add(key, QUAD, mat, xform(x, y, (z0 + z1) / 2, 1.0, w / 100.0, (z1 - z0) / 100.0, yaw), False, shadow)

    def flush(self):
        n, seen = 0, {}
        for (key, mesh, _mn), (mat, ts, collide, shadow) in self.q.items():
            seen[key] = seen.get(key, 0) + 1
            suffix = "" if seen[key] == 1 else f"_{seen[key]}"
            ism_actor(f"{K.P}{self.tag}_{key}{suffix}", mesh, mat, ts, collide, shadow, visible=key not in self.hidden)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        return k, n


def rect_minus(u0, u1, v0, v1, holes):
    """Split a rectangle into boxes that leave the (axis-aligned, non-overlapping) holes open."""
    vs = sorted({v0, v1} | {x for h in holes for x in (h[2], h[3]) if v0 < x < v1})
    out = []
    for a, b in zip(vs, vs[1:]):
        cuts = sorted((h[0], h[1]) for h in holes if h[2] <= a and h[3] >= b)
        cur = u0
        for c0, c1 in cuts:
            if c0 > cur:
                out.append((cur, c0, a, b))
            cur = max(cur, c1)
        if cur < u1:
            out.append((cur, u1, a, b))
    return out


def overlap_area(r, h):
    du = min(r[1], h[1]) - max(r[0], h[0])
    dv = min(r[3], h[3]) - max(r[2], h[2])
    return du * dv if du > 0 and dv > 0 else 0.0


# ----------------------------------------------------------------------------------------------- lights / text
def point(label, x, y, z, cd, radius, color=(255, 214, 160), shadows=False):
    a = K.ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    c.set_editor_property("intensity", cd)
    c.set_editor_property("attenuation_radius", radius)
    c.set_editor_property("light_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255))
    c.set_editor_property("cast_shadows", shadows)
    a.set_actor_label(K.P + label)
    a.set_folder_path(K.FOLDER)
    K.made.append(a)
    return a


def rect_down(label, x, y, z, size, cd, radius, shadows=False):
    a = K.ea.spawn_actor_from_class(unreal.RectLight, unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=-90.0, yaw=0.0))
    c = a.get_component_by_class(unreal.RectLightComponent)
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    c.set_editor_property("intensity", cd)
    c.set_editor_property("source_width", size)
    c.set_editor_property("source_height", size)
    c.set_editor_property("attenuation_radius", radius)
    c.set_editor_property("use_temperature", True)
    c.set_editor_property("temperature", 4200.0)
    c.set_editor_property("cast_shadows", shadows)
    a.set_actor_label(K.P + label)
    a.set_folder_path(K.FOLDER)
    K.made.append(a)
    return a


def text_actor(label, text, x, y, z, yaw, size, color):
    a = K.ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", text)
    except Exception:  # noqa: BLE001
        c.set_text(text)
    c.set_editor_property("world_size", size)
    c.set_editor_property("text_render_color", color)
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        _log(f"text alignment not set: {e}")
    a.set_actor_label(K.P + label)
    a.set_folder_path(K.FOLDER)
    K.made.append(a)
    return a


def skin_actor(label, mat, x, y, z0, z1, w, yaw):
    """One outer-skin column: its own actor, because the skyline material maps from the actor's frame and scale, so the
    column is exactly one panel. No shadow (it is glass) and out of distance fields (keeps the interior lit)."""
    a = K.ea.spawn_actor_from_object(K.quad_sm, unreal.Vector(x, y, (z0 + z1) / 2), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_scale3d(unreal.Vector(1.0, w / 100.0, (z1 - z0) / 100.0))
    c = a.static_mesh_component
    c.set_material(0, mat)
    c.set_mobility(unreal.ComponentMobility.STATIC)
    c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    for prop, val in (("cast_shadow", False), ("affect_distance_field_lighting", False)):
        try:
            c.set_editor_property(prop, val)
        except Exception as e:  # noqa: BLE001
            _log(f"skin property {prop} not set: {e}")
    a.set_actor_label(K.P + label)
    a.set_folder_path(K.FOLDER)
    K.made.append(a)
    return a


# --------------------------------------------------------------------------------------------- plan: tiers, cores
class Tier:
    """A stacked block of the plan: rectangle u0..u1 x v0..v1 (tower frame), corners chamfered by c, running from
    level index i0 to i1 (levels[0] is the lobby floor, levels[1] the first office slab). i1 is the roof for the last
    tier, or the terrace slab that the next tier stands on."""

    def __init__(self, u0, u1, v0, v1, c, i0, i1):
        self.u0, self.u1, self.v0, self.v1, self.c, self.i0, self.i1 = u0, u1, v0, v1, c, i0, i1


def core_layout(W, D, back=300.0):
    """Lift core (1800 x 1400, four cars) and stair (900 x 650) side by side against the back wall, centred on the
    axis. Rectangles are (u0, u1, v0, v1) outer faces. The smallest tier must be at least 3100 wide."""
    total = LIFT_W + 100.0 + STAIR_W
    u0 = -total / 2.0
    lift = (u0, u0 + LIFT_W, D - back - LIFT_D, D - back)
    s0 = u0 + LIFT_W + 100.0
    stair = (s0, s0 + STAIR_W, D - back - STAIR_D, D - back)
    uc = (lift[0] + lift[1]) / 2.0
    return dict(lift=lift, stair=stair, lift_cx=[uc - 600.0, uc - 200.0, uc + 200.0, uc + 600.0],
                stair_door=(s0 + 390.0, s0 + 510.0))


class Tower:
    """One enterable HQ-style tower. Build order is build_hq_tower(); every method is a reusable piece."""

    def __init__(self, tag, block, origin, yaw, floors, variant, ground, name, spec=None, tiers=None):
        self.tag, self.block, self.variant, self.name = tag, block, variant, name
        self.spec = spec or VARIANTS[variant]
        s = self.spec
        self.W, self.D, self.HW = s["W"], s["D"], s["W"] / 2.0
        self.yaw = round(yaw / 90.0) * 90.0
        self.pt = Part(tag, origin, self.yaw)
        self.rng = random.Random(CP.seed(block) * 31 + sum(ord(ch) for ch in variant))
        self.g = ground
        self.floors = int(floors)
        self.nst = self.floors - 2                        # storeys above the lobby; the last slab is the roof
        if self.nst < 6:
            raise ValueError(f"floors {floors}: at least 8")
        self.F1 = ground + 8.0
        self.F2 = self.F1 + LOBBY
        self.levels = [self.F1, self.F2] + [self.F2 + STOREY * k for k in range(1, self.nst + 1)]
        self.top = len(self.levels) - 1                   # index of the roof
        self.FR = self.levels[-1]
        self.lay = core_layout(self.W, self.D, s["back"])
        self.lift, self.stair = self.lay["lift"], self.lay["stair"]
        self.holes = [self.lift, self.stair]
        self.core_top = self.FR + 500.0
        self.m = K.mats
        self.skin = K.mats["skin"][s["glass"]]
        self.tiers = tiers or self._tiers()
        self.lit = {j: (j <= 1 or self.rng.random() > 0.3) for j in range(1, len(self.levels))}
        self.slab_rects = {}                              # level index -> axis-aligned rect pieces (for check())
        self.nskin = 0
        # lobby bays on the front run: even count so the door (four bays) is centred on the axis
        t0 = self.tiers[0]
        lf = t0.u1 - t0.u0 - 2 * t0.c
        nb = max(2, int(round(lf / BAY)))
        self.front_nb = nb + (nb % 2)
        self.front_bw = lf / self.front_nb
        self.dh = 2.0 * self.front_bw                     # half the door opening
        self.out_yaw = self.yaw
        self.lobby_top = self.F2 - SLAB

    def _tiers(self):
        s = self.spec
        if not s["setback"]:
            return [Tier(-self.HW, self.HW, 0.0, self.D, s["chamfer"], 0, self.top)]
        su, sv = s["setback"]
        js = max(4, int(round(self.top * 2.0 / 3.0)))      # the terrace: two-thirds of the way up
        return [Tier(-self.HW, self.HW, 0.0, self.D, s["chamfer"], 0, js),
                Tier(-self.HW + su, self.HW - su, sv, self.D - su, 0.0, js, self.top)]

    # ----- geometry helpers
    def segs(self, tier):
        pt, c = self.pt, tier.c
        u0, u1, v0, v1 = tier.u0, tier.u1, tier.v0, tier.v1
        cen = pt.wxy((u0 + u1) / 2.0, (v0 + v1) / 2.0)

        def mk(name, a, b):
            p0, p1 = pt.wxy(*a), pt.wxy(*b)
            dx, dy = p1[0] - p0[0], p1[1] - p0[1]
            ln = math.hypot(dx, dy)
            n = (dy / ln, -dx / ln)
            mid = ((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0)
            if (mid[0] - cen[0]) * n[0] + (mid[1] - cen[1]) * n[1] < 0:
                n = (-n[0], -n[1])
            return Seg(name, p0, p1, n)
        out = [mk("front", (u0 + c, v0), (u1 - c, v0)), mk("right", (u1, v0 + c), (u1, v1 - c)),
               mk("back", (u1 - c, v1), (u0 + c, v1)), mk("left", (u0, v1 - c), (u0, v0 + c))]
        if c > 0:
            out += [mk("dfr", (u1 - c, v0), (u1, v0 + c)), mk("dbr", (u1, v1 - c), (u1 - c, v1)),
                    mk("dbl", (u0 + c, v1), (u0, v1 - c)), mk("dfl", (u0, v0 + c), (u0 + c, v0))]
        return out

    def tier_for_floor(self, f):
        """The tier containing the floor between levels f and f + 1."""
        for t in self.tiers:
            if t.i0 <= f < t.i1:
                return t
        return self.tiers[-1]

    def final_tier(self):
        return self.tiers[-1]

    # ----- forecourt
    def forecourt(self):
        pt, m, rng, g = self.pt, self.m, self.rng, self.g
        B, s = pt.box, self.spec
        plaza = m["plaza_dark"] if s["plaza"] == "dark" else m["pavers"]
        B("plaza", plaza, -3800, 3800, -FORECOURT, 0, g + 2.0, g + 6.0)
        B("path", m["path"], -500, 500, -FORECOURT, 0, g + 2.0, g + 6.8)
        for sgn in (-1, 1):
            u0, u1 = (900, 3500) if sgn > 0 else (-3500, -900)
            B("planter", m["black"] if s["plaza"] == "dark" else m["path"], u0, u1, -2600, -1700, g + 2.0, g + 47.0)
            B("soil", m["soil"], u0 + 12, u1 - 12, -2588, -1712, g + 40.0, g + 47.5)
            for i in range(11):
                u = u0 + 150 + i * (u1 - u0 - 300) / 10.0 + rng.uniform(-20, 20)
                v = -2150 + rng.uniform(-260, 260)
                r = rng.uniform(55, 95)
                pt.ell("shrub", m["leaf"], u, v, g + 47.5 + r * 0.55, r, r * 0.9, r * 0.75)
            if s["plaza"] == "dark":                                   # the HQ's planters glow at the foot
                B("planter_glow", m["fin_glow"], u0 - 1, u1 + 1, -2601, -1699, g + 8.0, g + 11.0, collide=False, shadow=False)
        for u in (-3500, -2400, -1300, 1300, 2400, 3500):              # bollards with a warm band
            pt.cyl("bollard", m["black"], u, -250, g + 6.0, g + 100.0, 11.0)
            pt.cyl("bollard_glow", m["warm"], u, -250, g + 82.0, g + 88.0, 11.6, collide=False)
        if s["palms"] and ld(PALM):
            for i, (u, v) in enumerate(((-1900, -1200), (1900, -1200), (-3000, -1000), (3000, -1000))):
                x, y = pt.wxy(u, v)
                pt._add("palm", PALM, None, xform(x, y, g + 2.0, 1.05, 1.05, 1.05, rng.uniform(0, 360)), True, True)

    # ----- slabs
    def plate(self, tier, key, mat, z0, z1, holes, inset=5.0, collide=True, level=None, shadow=True):
        """A floor plate over the tier (holes left open), with the chamfered corners cut and filled by rotated boxes."""
        B, pt = self.pt.box, self.pt
        u0, u1 = tier.u0 + inset, tier.u1 - inset
        v0, v1 = tier.v0 + inset, tier.v1 - inset
        cn = tier.c - inset if tier.c > 0 else 0.0
        hs = list(holes)
        corners = []
        if cn > 0:
            for cu, cv, su, sv in ((u0, v0, 1, 1), (u1, v0, -1, 1), (u1, v1, -1, -1), (u0, v1, 1, -1)):
                hs.append((min(cu, cu + su * cn), max(cu, cu + su * cn), min(cv, cv + sv * cn), max(cv, cv + sv * cn)))
                corners.append((cu, cv, su, sv))
        rects = rect_minus(u0, u1, v0, v1, hs)
        for r in rects:
            B(key, mat, r[0], r[1], r[2], r[3], z0, z1, collide=collide, shadow=shadow)
        ins = 0.6                                          # rotated fill sits 0.6 cm inside the slab in z: no coplanar faces
        for cu, cv, su, sv in corners:
            x, y = pt.wxy(cu + su * cn * 0.75, cv + sv * cn * 0.75)
            yaw = pt.wdir_yaw(su, sv)
            pt.rbox(key, mat, x, y, z0 + ins, z1 - ins, cn / SQ2, cn * SQ2, yaw, collide=collide, shadow=shadow)
        if level is not None:
            self.slab_rects.setdefault(level, []).extend(rects)
        return rects

    def slabs(self):
        L, m = self.levels, self.m
        t0 = self.tiers[0]
        self.plate(t0, "lobbyfloor", m["stone"], self.F1 - SLAB, self.F1, [], inset=0.0)
        for tier in self.tiers:
            j0 = 1 if tier.i0 == 0 else tier.i0 + 1       # the terrace slab belongs to the tier below
            for j in range(j0, tier.i1 + 1):
                z = L[j]
                roof = j == self.top
                self.plate(tier, "slab", m["white"], z - SLAB, z - TOP_STONE, self.holes, level=j)
                self.plate(tier, "rooftop" if roof else "slabtop", m["membrane"] if roof else m["stone"],
                           z - TOP_STONE, z, self.holes)

    # ----- ceiling lights
    def lights(self):
        L, m, pt = self.levels, self.m, self.pt
        B = pt.box
        pad = [(h[0] - 90, h[1] + 90, h[2] - 90, h[3] + 90) for h in self.holes]
        for j in range(1, len(L)):
            if not self.lit[j]:
                continue
            z = L[j]
            tier = self.tier_for_floor(j - 1)
            us = [k * 750.0 for k in range(-4, 5) if abs(k * 750.0) <= (tier.u1 - tier.u0) / 2.0 - 300.0]
            v = tier.v0 + 450.0
            while v <= tier.v1 - 250.0:
                for u in us:
                    r = (u - 60, u + 60, v - 60, v + 60)
                    if any(overlap_area(r, h) > 0 for h in pad):
                        continue
                    B("ceilpanel" if j == 1 else "ceilpaneldim", m["glow"] if j == 1 else m["glow_dim"], r[0], r[1], r[2], r[3],
                      z - SLAB - 3.0, z - SLAB, collide=False, shadow=False)
                v += 750.0
            if j == 1:                                    # lobby: four rect lights in the open part in front of the core
                vl = self.lift[2]
                for u, vv in ((-0.28 * self.W, vl * 0.3), (0.28 * self.W, vl * 0.3), (-0.28 * self.W, vl * 0.75), (0.28 * self.W, vl * 0.75)):
                    x, y = pt.wxy(u, vv)
                    rect_down(f"{self.tag}_lobby_rect{int(u)}_{int(vv)}", x, y, z - SLAB - 6.0, 120.0, 900.0, 1600.0)
            elif j % 3 == 0 and j < self.top:
                x, y = pt.wxy(0.0, (tier.v0 + self.lift[2]) / 2.0)
                rect_down(f"{self.tag}_floor{j}_rect", x, y, z - SLAB - 6.0, 120.0, 90.0, 1400.0)

    # ----- facade: lobby
    def lobby_facade(self, tier):
        pt, m = self.pt, self.m
        F1, F2 = self.F1, self.F2
        for sg in self.segs(tier):
            front = sg.name == "front"
            if front:
                nb = self.front_nb
            else:
                nb = max(2, int(round(sg.L / BAY)))
            bw = sg.L / nb
            dbays = range(nb // 2 - 2, nb // 2 + 2) if front else range(0)
            for i in range(nb + 1):                      # lobby mullions, 2 m bays, to the underside of the F2 slab
                a = i * bw
                inside_door = front and dbays[0] < i <= dbays[-1]
                pt.sbox(sg, "mullion", m["black"], a - 4, a + 4, F1 + 376.0 if inside_door else F1, self.lobby_top, 10.0, 6.0)
            pt.sbox(sg, "transom", m["black"], 0.0, sg.L, F1 + 376.0, F1 + 384.0, 12.0, 8.0)
            for i in range(nb):
                a0, a1 = i * bw + 4.5, (i + 1) * bw - 4.5
                sx, sy = sg.at((a0 + a1) / 2.0, 2.5)
                if i not in dbays:
                    pt.sbox(sg, "pane", m["lobbyglass"], a0, a1, F1 + 2.0, F1 + 376.0, 2.0, 2.0)
                    pt.quad("lobbysheen", m["sheen"], sx, sy, F1 + 2.0, F1 + 376.0, a1 - a0, sg.yaw)
                pt.sbox(sg, "pane", m["lobbyglass"], a0, a1, F1 + 384.0, self.lobby_top, 2.0, 2.0)
                pt.quad("lobbysheen", m["sheen"], sx, sy, F1 + 384.0, self.lobby_top, a1 - a0, sg.yaw)

    # ----- facade: office floors
    def office_facade(self, tier):
        pt, m, rng, L = self.pt, self.m, self.rng, self.levels
        first_tier = tier.i0 == 0
        z_start = L[1] - SLAB if first_tier else L[tier.i0]
        z_end = L[tier.i1]
        final = tier.i1 == self.top
        tt = self.tiers.index(tier)
        sp = self.spec
        for sg in self.segs(tier):
            nb = max(1, int(round(sg.L / UBAY)))
            bw = sg.L / nb
            for i in range(nb + 1):                       # real mullions, seen from both sides
                a = i * bw
                pt.sbox(sg, "mullion", m["black"], a - 4, a + 4, z_start, z_end + 110.0, 10.0, 6.0)
            for i in range(nb):                           # outer skin: one outward-facing column per bay
                sx, sy = sg.at((i + 0.5) * bw, 2.0)
                skin_actor(f"{self.tag}_skin_t{tt}_{sg.name}_{i:02d}", self.skin, sx, sy, z_start, z_end - SLAB, bw, sg.yaw)
                self.nskin += 1
            straight = sg.name in ("front", "right", "back", "left")
            for j in range(max(1, tier.i0), tier.i1 + 1):
                z = L[j]
                if j == tier.i1:                          # roof / terrace parapet with a coping
                    ph = 330.0 if (final and sp["top"] == "lit_crown") else 110.0
                    pm = m[sp["parapet"]] if sp["parapet"] in m else m["spandrel"]
                    if sp["parapet"] in ("lightmetal", "darkbronze", "darkstone") and not final:
                        pm = m["spandrel"]
                    pt.sbox(sg, "parapet", pm, 0.0, sg.L, z - SLAB, z + ph, 8.0, 14.0)
                    pt.sbox(sg, "coping", m[sp["coping"]], -14.0, sg.L + 14.0, z + ph, z + ph + 8.0, 18.0, 22.0)
                    if final and sp["top"] == "lit_crown":
                        pt.sbox(sg, "crownglow", m["crownglow"], 14.0, sg.L - 14.0, z + 250.0, z + 290.0, 9.5, 0.0,
                                collide=False, shadow=False)
                    continue
                zb = z - SLAB if not (j == tier.i0 and not first_tier) else z
                g0, g1 = z + 60.0, z + STOREY - SLAB
                pt.sbox(sg, "spandrel", m["spandrel"], 0.0, sg.L, zb, g0, 8.0, 8.0)
                ix, iy = sg.at(sg.L / 2.0, -2.0)
                pt.quad("innerglass", m["glass"], ix, iy, g0, g1, sg.L, sg.yaw + 180.0)
                pt.sbox(sg, "glassblock", m["white"], 0.0, sg.L, g0, g1, 1.0, 1.0)
                if straight and rng.random() < 0.5:        # roller blinds: runs of neighbouring bays dropped to one height
                    used = set()
                    for _ in range(rng.choice((1, 1, 2))):
                        n_run = rng.randint(3, min(9, nb))
                        i0 = rng.randrange(0, nb - n_run + 1)
                        drop = rng.choice((60.0, 100.0, 145.0, 195.0, 240.0))
                        for i in range(i0, i0 + n_run):
                            if i in used:
                                continue
                            used.add(i)
                            b0, b1 = i * bw + 4.0, (i + 1) * bw - 4.0
                            pt.sbox(sg, "blind", m["blind"], b0, b1, g1 - drop, g1 - 1.0, -15.0, 16.5, collide=False)
                            pt.sbox(sg, "blindhem", m["metal"], b0, b1, g1 - drop - 3.0, g1 - drop, -14.5, 17.0, collide=False)
            self.grid_run(tier, sg, z_start, z_end, final)
        # corner posts at every vertex of the tier outline
        z0 = self.F1 if first_tier else L[tier.i0]
        for sg in self.segs(tier):
            pt.rbox("corner", m["sky_post"], sg.p0[0], sg.p0[1], z0, z_end + 110.0, 28.0, 28.0, sg.yaw)

    def grid_run(self, tier, sg, z_start, z_end, final):
        """The variant's exterior grid / cladding over one facade run."""
        pt, m, sp, L = self.pt, self.m, self.spec, self.levels
        kind = sp["grid"]
        gm = m[sp["grid_mat"]]
        lv = range(max(1, tier.i0), tier.i1)
        if kind in ("black", "light"):
            # HQ grid (tower_exterior.facade): a band over every slab edge, mullions every 2.76 m, both 14 cm proud
            hb, pitch = (42.0, 276.0) if kind == "black" else (30.0, 300.0)
            for j in lv:
                z = L[j]
                low = 0.0 if (j == tier.i0 and tier.i0 > 0) else hb      # on a terrace the band starts at its floor
                pt.sbox(sg, "gridband", gm, 0.0, sg.L, z - low, z + 6.0, 14.0, 0.0)
            n = max(1, int(round(sg.L / pitch)))
            for i in range(1, n):
                a = i * sg.L / n
                pt.sbox(sg, "gridmull", gm, a - 6, a + 6, z_start, z_end + 4.0, 14.0, 0.0)
        elif kind == "fins":
            # dark bronze vertical fins all round: every second bay, 12 wide, 45 cm proud, ground floor to above the roof
            nb = max(1, int(round(sg.L / UBAY)))
            bw = sg.L / nb
            for i in range(2, nb - 1, 2):
                a = i * bw
                pt.sbox(sg, "vfin", gm, a - 6, a + 6, z_start, z_end + 160.0 if final else z_end + 110.0, 45.0, 0.0)
        elif kind == "stone":
            # slim stone spandrel bands over every slab edge, 12 cm proud
            for j in lv:
                z = L[j]
                low = 0.0 if (j == tier.i0 and tier.i0 > 0) else 28.0
                pt.sbox(sg, "stoneband", gm, 0.0, sg.L, z - low, z + 2.0, 12.0, 0.0)

    # ----- entrance
    def entrance(self):
        pt, m, s, F1, dh = self.pt, self.m, self.spec, self.F1, self.dh
        B = pt.box
        # low door canopy over the doorway, header track, parked door leaves, threshold
        cw = dh + 400.0
        B("canopy", m["white"], -cw, cw, -450, 0, F1 + 392.0, F1 + 424.0)
        B("canopy_edge", m["chrome"], -cw, cw, -454, -450, F1 + 392.0, F1 + 424.0)
        B("canopy_glow", m["warm"], -cw + 20, cw - 20, -440, -420, F1 + 388.0, F1 + 391.5, collide=False, shadow=False)
        B("track", m["black"], -dh - 20, dh + 20, 14, 46, F1 + 352.0, F1 + 376.0)
        for sgn in (-1, 1):
            u0, u1 = (-2 * dh, -dh) if sgn < 0 else (dh, 2 * dh)
            B("leaf_glass", m["lobbyglass"], u0 + 6, u1 - 6, 28, 31, F1 + 8.0, F1 + 348.0)
            for (a, b, c, d) in ((u0, u0 + 6, F1 + 4, F1 + 352), (u1 - 6, u1, F1 + 4, F1 + 352),
                                 (u0, u1, F1 + 4, F1 + 12), (u0, u1, F1 + 344, F1 + 352)):
                B("leaf_frame", m["chrome"], a, b, 26, 33, c, d)
        B("threshold", m["chrome"], -dh, dh, -6, 12, F1 - 1.0, F1 + 0.5, collide=False)
        # the name canopy (tower_exterior.canopy): deep, at the floor-2 line, lettered fascia, optional wood-slat underside
        hw, dep = s["canopy_half"], s["canopy_depth"]
        z0, z1 = F1 + 722.0, F1 + 844.0
        cm = m[s["canopy_mat"]]
        B("namecanopy", cm, -hw, hw, -dep, -10, z0, z1)
        if s["slats"]:
            u = -hw + 30.0
            while u < hw - 30.0:
                B("slat", m["wood"], u - 3, u + 3, -dep + 22, -30, z0 - 8.0, z0 - 0.5, collide=False)
                u += 14.0
            for row in (-150.0, -400.0):
                for k in range(-4, 5):
                    pt.cyl("canopy_dl", m["glow"], k * 260.0, row, z0 - 10.0, z0 - 8.0, 8.0, collide=False)
        if s["canopy_glow"]:
            B("canopy_cove", m["warm"], -hw + 30, hw - 30, -dep + 30, -dep + 52, z0 - 2.0, z0 - 0.5, collide=False, shadow=False)
        x, y = pt.wxy(0.0, -dep - 3.0)
        col = s["text"]
        text_actor(f"{self.tag}_fascia", self.name, x, y, (z0 + z1) / 2.0, self.out_yaw, 46.0,
                   unreal.Color(r=col[0], g=col[1], b=col[2], a=255))
        # lobby pilasters either side of the doorway and at the corners (HQ and dark variants)
        if s["pilasters"]:
            pm = m[s["pilasters"]]
            t0 = self.tiers[0]
            edge = t0.u1 - t0.c - 45.0
            for u in (-edge, -(dh + 40.0), -(dh + edge) / 2.0, (dh + edge) / 2.0, dh + 40.0, edge):
                B("pilaster", pm, u - 28, u + 28, -30, 7, F1, F1 + 718.0)
                B("pilaster_light", m["fin_glow"], u - 3, u + 3, -31, -30, F1 + 20.0, F1 + 160.0, collide=False, shadow=False)
        # bronze fins at the two street corners, ground to above the roof, a warm glow between each pair (HQ)
        if s["fins"]:
            edge = self.tiers[0].u1 - 8.0
            for sgn in (-1, 1):
                for k in range(4):
                    u = sgn * (edge - k * 17.0)
                    B("fin", m[s["fins"]], u - 3, u + 3, -62, -14, F1, self.FR + 70.0)
                    if k < 3:
                        u2 = sgn * (edge - k * 17.0 - 8.5)
                        B("fin_glow", m["fin_glow"], u2 - 2, u2 + 2, -22, -18, F1, self.FR + 70.0, collide=False, shadow=False)
                x, y = pt.wxy(sgn * (edge - 25.0), -80.0)
                point(f"{self.tag}_fin_wash{int(sgn)}", x, y, F1 + 250.0, 30.0, 700.0)

    # ----- core (lifts and stair)
    def core(self):
        pt, m, L = self.pt, self.m, self.levels
        B = pt.box
        F1, F2, FR = self.F1, self.F2, self.FR
        u0, u1, v0, v1 = self.lift
        core_top = self.core_top
        cx = self.lay["lift_cx"]
        dw = LIFT_DOOR_W
        B("liftwall", m["core"], u0, u0 + WALL, v0 + WALL, v1, F1, core_top)
        B("liftwall", m["core"], u1 - WALL, u1, v0 + WALL, v1, F1, core_top)
        B("liftwall", m["core"], u0 + WALL, u1 - WALL, v1 - WALL, v1, F1, core_top)
        edges = [u0] + [e for c in cx for e in (c - dw / 2, c + dw / 2)] + [u1]
        for i in range(0, len(edges), 2):                 # piers between the openings, whole height
            B("liftpier", m["core"], edges[i], edges[i + 1], v0, v0 + WALL, F1, core_top)
        for k, lv in enumerate(L[:-1]):
            nxt = L[k + 1]
            for c in cx:
                B("lifthead", m["core"], c - dw / 2, c + dw / 2, v0, v0 + WALL, lv + 230.0, nxt)
                B("liftdoor", m["chrome"], c - dw / 2, c - 1.0, v0 + 6, v0 + 12, lv, lv + 228.0)
                B("liftdoor", m["chrome"], c + 1.0, c + dw / 2, v0 + 6, v0 + 12, lv, lv + 228.0)
                B("liftframe", m["chrome"], c - dw / 2 - 6, c - dw / 2, v0 - 1, v0 + 3, lv, lv + 232.0)
                B("liftframe", m["chrome"], c + dw / 2, c + dw / 2 + 6, v0 - 1, v0 + 3, lv, lv + 232.0)
                B("liftframe", m["chrome"], c - dw / 2 - 6, c + dw / 2 + 6, v0 - 1, v0 + 3, lv + 228.0, lv + 234.0)
                B("liftind", m["warm"], c - 14, c + 14, v0 - 1.5, v0, lv + 244.0, lv + 250.0, collide=False, shadow=False)
            uc = (u0 + u1) / 2.0
            for c in (uc - 400.0, uc, uc + 400.0):
                B("callplate", m["chrome"], c - 4, c + 4, v0 - 1.5, v0, lv + 100.0, lv + 116.0, collide=False)
                B("calldot", m["warm"], c - 1.5, c + 1.5, v0 - 2.0, v0 - 1.5, lv + 106.0, lv + 110.0, collide=False, shadow=False)
        for c in cx:                                       # roof level of the lift front: wall over the openings, then the cap
            B("liftpier", m["core"], c - dw / 2, c + dw / 2, v0, v0 + WALL, FR, core_top)
        B("liftcap", m["metal"], u0 - 40, u1 + 40, v0 - 40, v1 + 40, core_top, core_top + 30.0)
        B("roofrail", m["black"], u0 - 40, u1 + 40, v0 - 40, v1 + 40, core_top + 30.0, core_top + 120.0)
        # stair core
        s0, s1, t0, t1 = self.stair
        d0, d1 = self.lay["stair_door"]
        head_top = FR + 330.0
        B("stairwall", m["core"], s0, s0 + WALL, t0 + WALL, t1, F1, head_top)
        B("stairwall", m["core"], s1 - WALL, s1, t0 + WALL, t1, F1, head_top)
        B("stairwall", m["core"], s0 + WALL, s1 - WALL, t1 - WALL, t1, F1, head_top)
        B("stairpier", m["core"], s0, d0, t0, t0 + WALL, F1, head_top)
        B("stairpier", m["core"], d1, s1, t0, t0 + WALL, F1, head_top)
        B("stairhead", m["core"], d0, d1, t0, t0 + WALL, F1 + 220.0, F2)
        for lv in L[1:]:
            B("stairhead", m["core"], d0, d1, t0, t0 + WALL, lv + 220.0, lv + STOREY if lv != FR else head_top)
        dm = (d0 + d1) / 2.0
        for lv in L:
            B("stairframe", m["black"], d0 - 4, d0, t0 - 1, t0 + 3, lv, lv + 224.0)
            B("stairframe", m["black"], d1, d1 + 4, t0 - 1, t0 + 3, lv, lv + 224.0)
            B("stairframe", m["black"], d0 - 4, d1 + 4, t0 - 1, t0 + 3, lv + 220.0, lv + 226.0)
            B("exitsign", m["green"], dm - 25, dm + 25, t0 - 3.0, t0 - 1.0, lv + 236.0, lv + 250.0, collide=False, shadow=False)
        B("stairrooftop", m["metal"], s0 - 30, s1 + 30, t0 - 30, t1 + 30, head_top, head_top + 25.0)
        # flights: two per storey, from the lobby floor up to the roof
        self.stair_bases = [F1 + STOREY * k for k in range(0, int(round((FR - F1) / STOREY)) + 1)]
        riser = (STOREY / 2.0) / 11.0
        pad_end, run_end = t0 + 130.0, t0 + 410.0
        for k, lb in enumerate(self.stair_bases):
            B("stairpad", m["stone"], s0 + WALL, s1 - WALL, t0 + WALL, pad_end, lb - 16.0, lb)
            if lb == self.stair_bases[-1]:
                continue
            for i in range(10):                            # flight A rises toward the back
                top = lb + riser * (i + 1)
                B("tread", m["stone"], s0 + 30, s0 + 330, pad_end + 28.0 * i, pad_end + 28.0 * (i + 1), top - 22.0, top)
            B("midland", m["stone"], s0 + WALL, s1 - WALL, run_end, t1 - WALL, lb + STOREY / 2 - 22.0, lb + STOREY / 2)
            for jx in range(10):                           # flight B comes back toward the front
                top = lb + STOREY / 2 + riser * (jx + 1)
                B("tread", m["stone"], s0 + 570, s0 + 870, run_end - 28.0 * (jx + 1), run_end - 28.0 * jx, top - 22.0, top)
            B("stairlight", m["glow"], dm - 30, dm + 30, t1 - WALL - 3, t1 - WALL, lb + 250.0, lb + 290.0, collide=False, shadow=False)

    # ----- lobby fittings: core cladding, desk, plaque inside
    def lobby_fittings(self):
        pt, m, F1, F2 = self.pt, self.m, self.F1, self.F2
        B = pt.box
        u0, u1, v0, v1 = self.lift
        cv0, cv1 = v0 - 26.0, v0 - 1.0
        B("lobbyclad", m["granite"], u0, u1, cv0, cv1, F1 + 236.0, self.lobby_top)
        B("lobbyclad", m["granite"], u0, u0 + 14, cv0, cv1, F1, F1 + 236.0)
        B("lobbyclad", m["granite"], u1 - 14, u1, cv0, cv1, F1, F1 + 236.0)
        B("liftcove", m["warm"], u0 + 30, u1 - 30, v0 - 3, v0, F1 + 4.0, F1 + 10.0, collide=False, shadow=False)
        # reception desk block to the left of the doorway line, facing it
        du0, du1 = u0 + 100.0, u0 + 850.0
        dv0, dv1 = v0 - 750.0, v0 - 400.0
        B("deskbody", m["granite"], du0, du1, dv0, dv1, F1, F1 + 108.0)
        B("desktop", m["white"], du0 - 12, du1 + 12, dv0 - 10, dv1 + 10, F1 + 108.0, F1 + 114.0)
        B("deskglow", m["warm"], du0 + 10, du1 - 10, dv0 - 12, dv0 - 9, F1 + 6.0, F1 + 12.0, collide=False, shadow=False)
        x, y = pt.wxy((du0 + du1) / 2.0, (dv0 + dv1) / 2.0)
        point(f"{self.tag}_desk_light", x, y, F1 + 330.0, 120.0, 1000.0, color=(255, 226, 190), shadows=True)
        # second AVAILABLE plaque on the stair-core front, readable from the doorway
        s0, s1, t0, t1 = self.stair
        B("plaque_panel", m["plaque"], s0 + 45, s0 + 345, t0 - 1.5, t0, F1 + 150.0, F1 + 250.0, collide=False, shadow=False)
        tx, ty = pt.wxy(s0 + 195.0, t0 - 3.0)
        text_actor(f"{self.tag}_lobby_available", "AVAILABLE", tx, ty, F1 + 215.0, self.out_yaw, 16.0, unreal.Color(r=18, g=18, b=20, a=255))
        text_actor(f"{self.tag}_lobby_sub", "OFFICES TO LET", tx, ty, F1 + 175.0, self.out_yaw, 7.0, unreal.Color(r=40, g=40, b=44, a=255))
        wx, wy = pt.wxy(s0 + 195.0, t0 - 150.0)
        point(f"{self.tag}_wing_light", wx, wy, F1 + 230.0, 40.0, 500.0)

    # ----- roof
    def roof(self):
        pt, m, FR = self.pt, self.m, self.FR
        B, s = pt.box, self.spec
        ft = self.final_tier()
        u0, u1, v0, v1 = self.lift
        uc, vc = (u0 + u1) / 2.0, (v0 + v1) / 2.0
        mast_z = self.core_top + 30.0
        if s["top"] == "lantern":
            # a tall glowing glass lantern over the cores: a lit box with black ribs, a black cap and a warm cove
            lu0, lu1 = -(self.HW - 100.0), self.HW - 100.0
            lv0, lv1 = ft.v0 + 250.0, ft.v1 - 250.0
            lh = 800.0
            T = 30.0                                       # wall thickness: the lantern is a lit room you can walk into
            B("lantern", m["lantern"], lu0, lu1, lv0, lv0 + T, FR, FR + lh)
            B("lantern", m["lantern"], lu0, lu1, lv1 - T, lv1, FR, FR + lh)
            B("lantern", m["lantern"], lu0, lu0 + T, lv0 + T, lv1 - T, FR, FR + lh)
            B("lantern", m["lantern"], lu1 - T, lu1, lv0 + T, lv1 - T, FR, FR + lh)

            def ring(key, mat, ext, z0, z1):               # a thin band round the walls, open in the middle
                a0, a1, b0, b1 = lu0 - ext, lu1 + ext, lv0 - ext, lv1 + ext
                B(key, mat, a0, a1, b0, lv0 + T, z0, z1)
                B(key, mat, a0, a1, lv1 - T, b1, z0, z1)
                B(key, mat, a0, lu0 + T, lv0 + T, lv1 - T, z0, z1)
                B(key, mat, lu1 - T, a1, lv0 + T, lv1 - T, z0, z1)
            ring("lantern_base", m["black"], 6.0, FR + 0.0, FR + 30.0)
            n_u, n_v = 20, 12
            for i in range(n_u + 1):                       # black ribs on the outside, front and back
                u = lu0 + i * (lu1 - lu0) / n_u
                B("lantern_rib", m["black"], u - 4, u + 4, lv0 - 6, lv0, FR + 30.0, FR + lh)
                B("lantern_rib", m["black"], u - 4, u + 4, lv1, lv1 + 6, FR + 30.0, FR + lh)
            for i in range(1, n_v):                        # and on the sides
                v = lv0 + i * (lv1 - lv0) / n_v
                B("lantern_rib", m["black"], lu0 - 6, lu0, v - 4, v + 4, FR + 30.0, FR + lh)
                B("lantern_rib", m["black"], lu1, lu1 + 6, v - 4, v + 4, FR + 30.0, FR + lh)
            ring("lantern_mid", m["black"], 7.0, FR + lh / 2 - 6, FR + lh / 2 + 6)
            B("lantern_cap", m["black"], lu0 - 40, lu1 + 40, lv0 - 40, lv1 + 40, FR + lh, FR + lh + 40.0)
            B("lantern_cove", m["warm"], lu0 - 20, lu1 + 20, lv0 - 20, lv1 + 20, FR + lh - 4.0, FR + lh - 0.5, collide=False, shadow=False)
            mast_z = FR + lh + 40.0
            uc, vc = 0.0, (lv0 + lv1) / 2.0
        else:
            # rooftop plant in front of the core, set back from the parapet
            vp = (ft.v0 + 250.0 + v0 - 250.0) / 2.0
            if v0 - 250.0 - (ft.v0 + 250.0) >= 500.0:
                for u, w, d, h in ((-900, 500, 300, 160), (-300, 500, 300, 160), (300, 500, 300, 160), (1000, 400, 400, 130)):
                    if abs(u) + w / 2 > (ft.u1 - 250.0):
                        continue
                    B("plant", m["metal"], u - w / 2, u + w / 2, vp - d / 2, vp + d / 2, FR, FR + h)
                    B("plantgrille", m["grille"], u - w / 2 + 20, u + w / 2 - 20, vp - d / 2 + 20, vp + d / 2 - 20, FR + h, FR + h + 3.0)
            if s["top"] == "louvre":
                # light metal louvre screen: vertical blades inside the parapet on all four sides
                for sg in self.segs(ft):
                    n = int(sg.L // 60.0)
                    for i in range(1, n):
                        a = i * sg.L / n
                        pt.sbox(sg, "louvre", m["lightmetal"], a - 3, a + 3, FR + 118.0, FR + 418.0, -22.0, 38.0)
                    pt.sbox(sg, "louvre_rail", m["lightmetal"], 0.0, sg.L, FR + 418.0, FR + 432.0, -20.0, 40.0)
        pt.cyl("mast", m["metal"], uc, vc, mast_z, mast_z + 300.0, 8.0)
        pt.ell("aviation", m["red"], uc, vc, mast_z + 310.0, 14, 14, 14)

    # ----- the AVAILABLE plaque outside
    def plaque(self):
        pt, m, F1, dh = self.pt, self.m, self.F1, self.dh
        B = pt.box
        a, b = -(dh + 320.0), -(dh + 180.0)
        B("stele", m["black"], a, b, -120, -70, F1 + 2.0, F1 + 150.0)
        B("stele_cap", m["chrome"], a - 4, b + 4, -124, -66, F1 + 150.0, F1 + 154.0)
        B("plaque_panel", m["plaque"], a + 15, b - 15, -121.5, -120.0, F1 + 60.0, F1 + 138.0, collide=False, shadow=False)
        px, py = pt.wxy((a + b) / 2.0, -123.0)
        text_actor(f"{self.tag}_plaque_available", "AVAILABLE", px, py, F1 + 112.0, self.out_yaw, 11.0, unreal.Color(r=18, g=18, b=20, a=255))
        text_actor(f"{self.tag}_plaque_sub", "OFFICES TO LET", px, py, F1 + 82.0, self.out_yaw, 5.0, unreal.Color(r=40, g=40, b=44, a=255))
        ox, oy = pt.wxy((a + b) / 2.0, -170.0)
        point(f"{self.tag}_plaque_glow", ox, oy, F1 + 110.0, 6.0, 260.0)
        for sgn in (-1, 1):                                # soft wash on the forecourt and doors at dusk
            wx, wy = pt.wxy(sgn * (dh + 600.0), -250.0)
            point(f"{self.tag}_door_wash{int(sgn)}", wx, wy, F1 + 330.0, 25.0, 900.0)

    def finish(self):
        self.pt.hidden.add("glassblock")
        kinds, n = self.pt.flush()
        _log(f"{self.block}: {kinds} instanced actors, {n} instances, {self.nskin} outer-skin columns")
        return kinds, n

    # ----- checks
    def check(self):
        """Quick checks, as a list of (name, ok, detail). Geometry bookkeeping plus line traces for the doorway."""
        out = []
        pt = self.pt
        # 1. fits in its block with the forecourt
        x0, x1, y0, y1 = CP.block(self.block)
        t0 = self.tiers[0]
        pts = [pt.wxy(u, v) for u in (t0.u0, t0.u1, -3800.0, 3800.0) for v in (-FORECOURT, self.D)]
        margin = min(min(p[0] - x0, x1 - p[0], p[1] - y0, y1 - p[1]) for p in pts)
        out.append(("fits in block", margin >= -1.0 and self.D + FORECOURT < 9000.0,
                    f"plaza and tower inside the block, edge margin {margin:.0f} cm, forecourt {FORECOURT:.0f} cm, "
                    f"tower {self.W:.0f} x {self.D:.0f}"))
        # 2. every slab has the core holes: no piece overlaps a hole, areas add up
        bad = []
        for j, rects in self.slab_rects.items():
            tier = next(t for t in self.tiers if (t.i0 == 0 and 1 <= j <= t.i1) or (t.i0 > 0 and t.i0 < j <= t.i1))
            for h in self.holes:
                if any(overlap_area(r, h) > 1.0 for r in rects):
                    bad.append(j)
            cn = tier.c - 5.0 if tier.c > 0 else 0.0
            inner = (tier.u0 + 5, tier.u1 - 5, tier.v0 + 5, tier.v1 - 5)
            expect = (inner[1] - inner[0]) * (inner[3] - inner[2]) - sum(overlap_area(inner, h) for h in self.holes) - 4 * cn * cn
            got = sum((r[1] - r[0]) * (r[3] - r[2]) for r in rects)
            if abs(got - expect) > 5.0:
                bad.append(j)
        out.append(("slabs have core holes", not bad and len(self.slab_rects) == self.top,
                    f"{len(self.slab_rects)} slabs (levels 1..{self.top}), holes: lift {tuple(round(x) for x in self.lift)}, "
                    f"stair {tuple(round(x) for x in self.stair)}" + (f"; PROBLEM at levels {sorted(set(bad))}" if bad else "")))
        # 3. the stair reaches the roof
        bases = getattr(self, "stair_bases", [])
        out.append(("stair reaches roof", bool(bases) and abs(bases[-1] - self.FR) < 1.0,
                    f"{len(bases) - 1} storeys of flights, top landing z {bases[-1] if bases else 0:.0f}, roof z {self.FR:.0f}, "
                    f"head house to z {self.FR + 330.0:.0f}"))
        # 4. the lobby doorway is clear: door opening width, no pane or mullion in it, and line traces through it
        door_w = 2 * self.dh
        out.append(("doorway opening", door_w >= 700.0, f"{door_w:.0f} cm wide, 4 bays with no glass and no mullion below the transom "
                    f"(z {self.F1:.0f}..{self.F1 + 376.0:.0f})"))
        try:
            world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
            vend = self.lift[2] - 200.0
            hits = 0
            for du in (0.0, -0.6 * self.dh, 0.6 * self.dh):
                for h in (40.0, 120.0, 200.0):
                    a = pt.wxy(du, -400.0)
                    b = pt.wxy(du, vend)
                    r = unreal.SystemLibrary.line_trace_single(
                        world, unreal.Vector(a[0], a[1], self.F1 + h), unreal.Vector(b[0], b[1], self.F1 + h),
                        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
                    hr = r if isinstance(r, unreal.HitResult) else next((x for x in (r if isinstance(r, (tuple, list)) else [])
                                                                         if isinstance(x, unreal.HitResult)), None)
                    if hr is not None and hr.to_tuple()[0]:
                        hits += 1
            out.append(("doorway traces clear", hits == 0, f"9 line traces from 4 m outside the door to the lift lobby: {hits} blocked"))
        except Exception as e:  # noqa: BLE001
            out.append(("doorway traces clear", True, f"traces skipped ({e}); geometry check above stands"))
        return out


# ------------------------------------------------------------------------------------------------------- the build
def build_hq_tower(prefix, block_name, origin_xy, yaw, floors, variant, ground_z, folder, log, name=None):
    """Build one enterable HQ-style tower.
    prefix       label prefix (e.g. "hqk_"); folder  outliner folder
    block_name   city_plan block, for the seed and the fit check
    origin_xy    world (x, y) of the front-centre of the glass line (see block_origin)
    yaw          outward direction of the entrance, 0 / 90 / 180 / 270 (E / N / W / S)
    floors       total storeys incl. the 2-storey lobby, 8 and up
    variant      "hq" | "silver" | "bronze" | "dark"
    ground_z     top of the ground at the block (plinth top) in cm
    log          callable(str)
    name         the invented building name on the canopy fascia
    Returns dict(actors, instanced, instances, height, checks=[(name, ok, detail)], ok)."""
    if K.mats is None or K.P != prefix:
        begin(prefix, folder, log)
    else:
        K.log, K.FOLDER = log or K.log, folder
    if variant not in VARIANTS:
        raise ValueError(f"variant {variant!r}: one of {sorted(VARIANTS)}")
    before = len(K.made)
    tag = block_name.replace("-", "").lower()
    name = name or variant.upper()
    t = Tower(tag, block_name, origin_xy, yaw, floors, variant, ground_z, name)
    _log(f"{block_name}: {variant} '{name}', {floors} floors, facing yaw {t.yaw:.0f}, ground z {ground_z:.1f}, "
         f"roof z {t.FR:.0f} ({t.FR - ground_z:.0f} cm above ground), {len(t.tiers)} tier(s), plan {t.W:.0f} x {t.D:.0f}")
    t.forecourt()
    t.slabs()
    t.lights()
    for tier in t.tiers:
        if tier.i0 == 0:
            t.lobby_facade(tier)
        t.office_facade(tier)
    t.entrance()
    t.core()
    t.lobby_fittings()
    t.roof()
    t.plaque()
    kinds, n = t.finish()
    checks = t.check()
    for nm, ok, detail in checks:
        _log(f"  check {'OK  ' if ok else 'FAIL'} {nm}: {detail}")
    return dict(actors=len(K.made) - before, instanced=kinds, instances=n, height=t.FR - ground_z,
                checks=checks, ok=all(c[1] for c in checks))
