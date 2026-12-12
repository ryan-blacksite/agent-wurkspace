"""Materials for floors 8/9 v2: flat ones for paper, light, metal and soil, and textured ones built on Megascans
surface textures with a colour of our own (the Megascans MI tint did not take on these surfaces).
Run before floors89_v2_import.py and floors89_v2_build.py."""
import unreal
MEL = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
DEST = "/Game/Floors89/V2"
MP = unreal.MaterialProperty


def new(name):
    path = f"{DEST}/{name}"
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        m = unreal.load_asset(path)          # rebuild in place: meshes and actors keep their references
        MEL.delete_all_material_expressions(m)
        return m
    return tools.create_asset(name, DEST, unreal.Material, unreal.MaterialFactoryNew())


def const3(m, rgb, x, y):
    n = MEL.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, x, y)
    n.set_editor_property("constant", unreal.LinearColor(*rgb, 1.0))
    return n


def const(m, v, x, y):
    n = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, x, y)
    n.set_editor_property("r", v)
    return n


def flat(name, base, rough, metal=0.0, emissive=None, two_sided=False):
    m = new(name)
    MEL.connect_material_property(const3(m, base, -400, 0), "", MP.MP_BASE_COLOR)
    MEL.connect_material_property(const(m, rough, -400, 150), "", MP.MP_ROUGHNESS)
    MEL.connect_material_property(const(m, metal, -400, 250), "", MP.MP_METALLIC)
    if emissive:
        MEL.connect_material_property(const3(m, emissive, -400, 350), "", MP.MP_EMISSIVE_COLOR)
    m.set_editor_property("two_sided", two_sided)
    MEL.recompile_material(m)
    unreal.EditorAssetLibrary.save_loaded_asset(m)
    return m


def textured(name, tex_id, folder, tile, tint=(1, 1, 1), rough_mul=1.0, world_cm=None, desat=False):
    """world_cm: tile by world position (one repeat per world_cm) so stretched floor planes keep their scale.
    desat: drop the texture's own colour so the tint alone sets it (used to turn a beige carpet grey)."""
    base = f"/Game/Fab/Megascans/Surfaces/{folder}/Medium/{tex_id}_tier_2/Textures/T_{tex_id}_2K_"
    m = new(name)
    if world_cm:
        wp = MEL.create_material_expression(m, unreal.MaterialExpressionWorldPosition, -1300, 0)
        mask = MEL.create_material_expression(m, unreal.MaterialExpressionComponentMask, -1150, 0)
        mask.set_editor_property("r", True); mask.set_editor_property("g", True)
        mask.set_editor_property("b", False); mask.set_editor_property("a", False)
        MEL.connect_material_expressions(wp, "", mask, "")
        uv = MEL.create_material_expression(m, unreal.MaterialExpressionDivide, -900, 0)
        MEL.connect_material_expressions(mask, "", uv, "A")
        MEL.connect_material_expressions(const(m, world_cm, -1150, 120), "", uv, "B")
    else:
        uv = MEL.create_material_expression(m, unreal.MaterialExpressionTextureCoordinate, -900, 0)
        uv.set_editor_property("u_tiling", tile); uv.set_editor_property("v_tiling", tile)
    samp = {}
    for i, (k, st) in enumerate([("B", unreal.MaterialSamplerType.SAMPLERTYPE_COLOR),
                                 ("N", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL),
                                 ("ORM", unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)]):
        t = MEL.create_material_expression(m, unreal.MaterialExpressionTextureSample, -600, i * 260)
        t.set_editor_property("texture", unreal.load_asset(base + k))
        t.set_editor_property("sampler_type", st)
        MEL.connect_material_expressions(uv, "", t, "UVs")
        samp[k] = t
    mul = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -300, 0)
    if desat:
        d = MEL.create_material_expression(m, unreal.MaterialExpressionDesaturation, -450, -60)
        MEL.connect_material_expressions(samp["B"], "RGB", d, "")
        MEL.connect_material_expressions(const(m, 1.0, -600, -100), "", d, "Fraction")
        MEL.connect_material_expressions(d, "", mul, "A")
    else:
        MEL.connect_material_expressions(samp["B"], "RGB", mul, "A")
    MEL.connect_material_expressions(const3(m, tint, -500, -150), "", mul, "B")
    MEL.connect_material_property(mul, "", MP.MP_BASE_COLOR)
    MEL.connect_material_property(samp["N"], "RGB", MP.MP_NORMAL)
    MEL.connect_material_property(samp["ORM"], "R", MP.MP_AMBIENT_OCCLUSION)
    rm = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -300, 400)
    MEL.connect_material_expressions(samp["ORM"], "G", rm, "A")
    MEL.connect_material_expressions(const(m, rough_mul, -500, 450), "", rm, "B")
    MEL.connect_material_property(rm, "", MP.MP_ROUGHNESS)
    MEL.connect_material_property(samp["ORM"], "B", MP.MP_METALLIC)
    MEL.recompile_material(m)
    unreal.EditorAssetLibrary.save_loaded_asset(m)
    return m


def vertex_colour(name, tint, rough, two_sided=True):
    """Base colour = mesh vertex colour x tint (the kit glbs carry per-frond greens in COLOR_0)."""
    m = new(name)
    vc = MEL.create_material_expression(m, unreal.MaterialExpressionVertexColor, -700, 0)
    mul = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -400, 0)
    MEL.connect_material_expressions(vc, "", mul, "A")
    MEL.connect_material_expressions(const3(m, tint, -700, 150), "", mul, "B")
    MEL.connect_material_property(mul, "", MP.MP_BASE_COLOR)
    MEL.connect_material_property(const(m, rough, -400, 200), "", MP.MP_ROUGHNESS)
    m.set_editor_property("two_sided", two_sided)
    MEL.recompile_material(m)
    unreal.EditorAssetLibrary.save_loaded_asset(m)
    return m


# paper globe: warm white, lit from inside
flat("M_F89V2_Paper", (0.92, 0.88, 0.80), 0.9, emissive=(5.0, 3.9, 2.6), two_sided=True)
flat("M_F89V2_LED", (1, 1, 1), 0.5, emissive=(14.0, 11.0, 7.5))
flat("M_F89V2_BlackMetal", (0.025, 0.025, 0.025), 0.42, metal=0.85)
flat("M_F89V2_Soil", (0.06, 0.045, 0.035), 0.95)
flat("M_F89V2_WallWhite", (0.80, 0.78, 0.74), 0.85)   # long walls and ceilings: no texture to stretch
textured("M_F89V2_StoneWhite", "sbok3hp0", "Polished_Terrazzo_sbok3hp0", 1.0, (1.08, 1.06, 1.02))
textured("M_F89V2_PanelWhite", "pjBoU0", "Painted_Plaster_pjBoU0", 0.5, (1.12, 1.10, 1.06))
textured("M_F89V2_FabricBeige", "sjfvbjpc", "Furniture_Fabric_sjfvbjpc", 2.0, (0.80, 0.66, 0.50))
textured("M_F89V2_FabricOlive", "sjfvbjpc", "Furniture_Fabric_sjfvbjpc", 2.0, (0.36, 0.42, 0.29))
textured("M_F89V2_FabricGrey", "sjfvbjpc", "Furniture_Fabric_sjfvbjpc", 2.0, (0.42, 0.41, 0.39))
textured("M_F89V2_CarpetGrey", "umonbbqdy", "Plush_Carpet_umonbbqdy", 1.0, (0.55, 0.55, 0.57), world_cm=120.0, desat=True)
textured("M_F89V2_ConcFloor", "ucenbgdg", "Concrete_Floor_ucenbgdg", 0.5, (0.50, 0.50, 0.50), rough_mul=0.55, world_cm=300.0, desat=True)
textured("M_F89V2_Moss", "tjjoabyr", "Forest_Moss_tjjoabyr", 1.0, (0.30, 0.62, 0.26))
vertex_colour("M_F89V2_FernVC", (0.85, 0.9, 0.8), 0.65)
unreal.log("F89V2 mats done")
