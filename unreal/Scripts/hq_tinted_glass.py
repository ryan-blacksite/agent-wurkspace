"""HQ tower: tinted, reflective curtain-wall glass from outside, clear from inside (Ryan, Dec 11).

M_Glass_Exterior is on every outside pane, transom and door of the WURKSPACE tower (tower_f*_wall_window_*)
and on nothing else. It was plain see-through glass, so from the street every floor, desk and light showed.
This rebuilds it as one-way glass, like the other city towers from outside:
  - each pane is a thin slab, and only the face toward the viewer draws (the material is one-sided),
  - the face's world normal against its offset from the tower's centre tells which side it is on:
    pointing away from the centre = the outer face (viewer outside), toward it = the inner face,
  - outer face: the city towers' blue-grey tint, 99% opaque, full specular, some metal and a soft sky
    reflection like their M_Sky_CurtainWall, so it reads as tinted reflective glass,
  - inner face: light tint, mostly see-through, so offices still look out over the bay.
Lit per pixel (Surface ForwardShading) so the reflections are sharp. Frames and trim are not touched.
floor1_glass_dividers.py builds M_Glass_Exterior through build() here, so a rerun keeps this look.
Run in the editor: py "<repo>/unreal/Scripts/hq_tinted_glass.py"
"""
import unreal

GLASS_MAT = "/Game/Materials/M_Glass"
EXT_MAT = "/Game/Materials/M_Glass_Exterior"
CENTRE = (0.0, 0.0)          # tower footprint: x -1493..1493, y -1343..1343

# (inside, outside)
COLOR = ((0.030, 0.040, 0.045), (0.045, 0.070, 0.100))   # outside = MI_Sky_BlueGrey GlassTint
OPACITY_IN = 0.14
OPACITY_OUT = (0.99, 1.0)    # face-on, grazing (Fresnel)
SPECULAR = (0.35, 1.0)
METALLIC = (0.0, 0.45)
ROUGHNESS = 0.03
# outside only: a soft sky reflection (glow), as the city towers' M_Sky_CurtainWall fakes one,
# from the horizon (reflection pointing level or down) to the sky (pointing up, or at a grazing angle)
SKY_REFL = ((0.015, 0.024, 0.038), (0.100, 0.135, 0.185))

assets = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty


_NODE_CLASSES = ("Constant", "Constant2Vector", "Constant3Vector", "LinearInterpolate", "ComponentMask",
                 "WorldPosition", "VertexNormalWS", "ReflectionVectorWS", "Subtract", "Add", "Multiply",
                 "DotProduct", "Saturate", "Fresnel")


def _sweep(mat):
    """delete_all_material_expressions leaves some nodes behind, and they pile up unused on every rebuild:
    find any left (by object name) and delete them one by one."""
    for cls in _NODE_CLASSES:
        for i in range(400):
            n = unreal.find_object(mat, f"MaterialExpression{cls}_{i}")
            if n is not None:
                mel.delete_material_expression(mat, n)


def build(debug=False):
    if assets.does_asset_exist(EXT_MAT):
        mat = assets.load_asset(EXT_MAT)
    else:
        mat = assets.duplicate_asset(GLASS_MAT, EXT_MAT)
    mel.delete_all_material_expressions(mat)
    _sweep(mat)
    mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    mat.set_editor_property("two_sided", False)
    mat.set_editor_property("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)

    def node(cls, x, y, **props):
        n = mel.create_material_expression(mat, cls, x, y)
        for k, v in props.items():
            n.set_editor_property(k, v)
        return n

    def const(v, x, y):
        return node(unreal.MaterialExpressionConstant, x, y, r=v)

    def vec(c, x, y):
        return node(unreal.MaterialExpressionConstant3Vector, x, y, constant=unreal.LinearColor(c[0], c[1], c[2], 1.0))

    def link(a, b, pin):
        if not mel.connect_material_expressions(a, "", b, pin):
            raise RuntimeError(f"{type(a).__name__} -> {type(b).__name__}.{pin} did not connect")

    def lerp(a, b, alpha, x, y):
        n = node(unreal.MaterialExpressionLinearInterpolate, x, y)
        link(a, n, "A")
        link(b, n, "B")
        link(alpha, n, "Alpha")
        return n

    def rg(src, x, y):
        m = node(unreal.MaterialExpressionComponentMask, x, y, r=True, g=True, b=False, a=False)
        link(src, m, "")
        return m

    # outside = saturate(dot(normal.xy, pos.xy - centre) / 100): 1 on outer faces, 0 on inner faces
    pos = rg(node(unreal.MaterialExpressionWorldPosition, -1600, 0), -1400, 0)
    centre = node(unreal.MaterialExpressionConstant2Vector, -1600, 120, r=CENTRE[0], g=CENTRE[1])
    off = node(unreal.MaterialExpressionSubtract, -1250, 40)
    link(pos, off, "A")
    link(centre, off, "B")
    nrm = rg(node(unreal.MaterialExpressionVertexNormalWS, -1600, 240), -1400, 240)
    dot = node(unreal.MaterialExpressionDotProduct, -1100, 120)
    link(nrm, dot, "A")
    link(off, dot, "B")
    scale = node(unreal.MaterialExpressionMultiply, -950, 120)
    link(dot, scale, "A")
    link(const(0.01, -1100, 260), scale, "B")
    outside = node(unreal.MaterialExpressionSaturate, -800, 120)
    link(scale, outside, "")

    fres = node(unreal.MaterialExpressionFresnel, -800, 400, exponent=4.0, base_reflect_fraction=0.04)
    op_out = lerp(const(OPACITY_OUT[0], -650, 360), const(OPACITY_OUT[1], -650, 440), fres, -500, 400)

    base = lerp(vec(COLOR[0], -500, -200), vec(COLOR[1], -500, -100), outside, -250, -150)
    opacity = lerp(const(OPACITY_IN, -350, 300), op_out, outside, -250, 300)
    spec = lerp(const(SPECULAR[0], -400, 520), const(SPECULAR[1], -400, 580), outside, -250, 540)
    metal = lerp(const(METALLIC[0], -400, 660), const(METALLIC[1], -400, 720), outside, -250, 680)

    # sky reflection: up = saturate(reflection.z + fresnel), glow = outside * lerp(horizon, sky, up)
    rz = node(unreal.MaterialExpressionComponentMask, -800, 1000, r=False, g=False, b=True, a=False)
    link(node(unreal.MaterialExpressionReflectionVectorWS, -1000, 1000), rz, "")
    upsum = node(unreal.MaterialExpressionAdd, -650, 1000)
    link(rz, upsum, "A")
    link(fres, upsum, "B")
    up = node(unreal.MaterialExpressionSaturate, -500, 1000)
    link(upsum, up, "")
    sky = lerp(vec(SKY_REFL[0], -400, 940), vec(SKY_REFL[1], -400, 1060), up, -250, 1000)
    glow = node(unreal.MaterialExpressionMultiply, -100, 1000)
    link(outside, glow, "A")
    link(sky, glow, "B")

    mel.connect_material_property(base, "", MP.MP_BASE_COLOR)
    mel.connect_material_property(opacity, "", MP.MP_OPACITY)
    mel.connect_material_property(spec, "", MP.MP_SPECULAR)
    mel.connect_material_property(metal, "", MP.MP_METALLIC)
    mel.connect_material_property(const(ROUGHNESS, -250, 800), "", MP.MP_ROUGHNESS)
    if debug:   # glow red where the shader thinks the viewer is outside
        glow = node(unreal.MaterialExpressionMultiply, -250, 900)
        link(outside, glow, "A")
        link(vec((5.0, 0.0, 0.0), -400, 900), glow, "B")
    mel.connect_material_property(glow, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(mat)
    assets.save_loaded_asset(mat, False)
    return mat


if __name__ == "__main__":
    try:
        m = build()
        unreal.log("MCPHQGLASS built " + m.get_path_name())
    except Exception:
        import traceback
        unreal.log_error("MCPHQGLASS " + traceback.format_exc())
