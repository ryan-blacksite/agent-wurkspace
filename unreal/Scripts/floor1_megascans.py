"""Floor 1 Megascans pass: swap the code-generated surfaces for free Fab Megascans textures.

floor1_look.py and floor1_ground.py build the Floor 1 materials from noise in the material itself. This
script rebuilds them from photoscanned textures installed from Fab (free Quixel Megascans, glTF, 2K):

- M_Floor_Wood   <- Polished Terrazzo, charcoal (office floors; the name stays because other scripts use it, but
                    Ryan's modern direction has no wood floors, so it is dark polished stone now)
- M_Floor_Stone  <- Polished Terrazzo, light grey (halls, rooms, stairs)
- M_Wall_Paint   <- Painted Plaster, washed near-white (interior walls; keeps the dark skirting board)
- M_Steel        <- Brushed Aluminum    (lift doors); M_Frame uses it too, darkened (anodized frames)
- M_Ground       <- Concrete Tiles for the plaza, Grass Cut for the lawn and meadow; the zones, the kerb and
                    the drier meadow tone stay as floor1_ground.py laid them out

M_Core_Stone and M_Glass stay as floor1_look.py made them.

UVs come from world position, not the mesh: each pixel takes the plane its surface faces (floors xy, walls
xz or yz) divided by the texture's real-world size, so it tiles evenly over the stretched cube floors and
walls. Grass is sampled at two scales and mixed so the repeat doesn't show across the lawn.

Install the listings first (Fab toolset InstallFabListing, assetFormat "gltf", the 2k "ue_mid" file); they
land in /Game/Fab/Megascans/Surfaces/<Name>_<id>. Then:
    py "Scripts/floor1_megascans.py"
Safe to run again. Needs floor1_look.py and floor1_ground.py to have run once (they create the materials).
"""
import importlib.util
import os

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("floor1_ground", os.path.join(HERE, "floor1_ground.py"))
ground = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ground)   # helpers only; it runs main() only as a script
look = ground.look

mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
SURF = "/Game/Fab/Megascans/Surfaces/"

TERRAZZO = SURF + "Polished_Terrazzo_sbok3hp0"
PLASTER = SURF + "Painted_Plaster_pjBoU0"
ALUMINIUM = SURF + "Brushed_Aluminum_sdixdedc"
PAVERS = SURF + "Concrete_Tiles_tellaaxo"
GRASS = SURF + "Grass_Cut_pjxmz0"

# material, texture folder, tile size (cm), metallic, specular, base tint, roughness scale, base if no _B map,
# and a wash: (paint colour, amount) blended over the scan to calm stains that read as dirt indoors
SURFACES = [
    ("/Game/Materials/M_Floor_Wood", TERRAZZO, 160.0, 0.0, 0.55, (0.30, 0.30, 0.31), 0.8, None, ((0.07, 0.07, 0.075), 0.3)),
    ("/Game/Materials/M_Floor_Stone", TERRAZZO, 200.0, 0.0, 0.55, (1.0, 1.0, 1.0), 0.9, None, ((0.80, 0.80, 0.80), 0.25)),
    ("/Game/Materials/M_Wall_Paint", PLASTER, 200.0, 0.0, 0.4, (1.0, 1.0, 1.0), 1.0, None, ((0.80, 0.80, 0.79), 0.8)),
    ("/Game/Materials/M_Steel", ALUMINIUM, 100.0, 1.0, 0.5, (1.0, 1.0, 1.0), 1.0, (0.91, 0.92, 0.92), None),
    ("/Game/Materials/M_Frame", ALUMINIUM, 100.0, 1.0, 0.5, (0.04, 0.04, 0.043), 1.3, (0.91, 0.92, 0.92), None),
]
# How much of each scan's own colour to drain before tinting (0 keeps it, 1 is pure grey). The terrazzo and
# plaster scans have warm brown chips and stains; Ryan's modern direction has no browns.
DESATURATE = {"M_Floor_Wood": 1.0, "M_Floor_Stone": 0.9, "M_Wall_Paint": 0.9}

# Planar UVs from world position, using the plane the surface faces.
PLANAR = """
float3 a = abs(N);
float2 uv = (a.z >= a.x && a.z >= a.y) ? P.xy : ((a.x >= a.y) ? P.yz : P.xz);
return uv / S;
"""

# Dark satin skirting board at the foot of every wall (as in floor1_look.py), over the plaster.
SKIRT = """
R = Rin;
if (P.z < 10.0) { R = 0.35; return float3(0.035, 0.032, 0.030); }
if (P.z < 10.6) return C * 0.45;
return C;
"""

# floor1_ground.py's zones, with the textures in place of the generated paving and lawn.
GROUND_MIX = look.LIB + """
float2 p = P.xy;
float2 d2 = max(max(BMIN - p, p - BMAX), 0.0);
float d = length(d2);
float big = k.fbm(p * 0.0007);
float mid = k.fbm(p * 0.006);

float3 pave = lerp(PAVE, dot(PAVE, float3(0.3, 0.59, 0.11)), 0.5) * 1.45 * (0.92 + mid * 0.16);   // lighter, less brown
float3 kerb = float3(0.30, 0.30, 0.31) * (0.9 + k.n(p * 0.08) * 0.2);
float3 lawn = GRASS * float3(0.8, 1.0, 0.65);   // the scan is straw-yellow; pull it toward a watered lawn
lawn = lerp(lawn, lawn * float3(0.75, 0.85, 0.7), smoothstep(0.55, 0.75, big));
lawn *= 0.85 + mid * 0.3;
float3 dry = lawn * float3(1.7, 1.35, 0.9);
float3 meadow = lerp(lawn, dry, smoothstep(0.35, 0.7, big + mid * 0.3));
meadow = lerp(meadow, float3(0.17, 0.13, 0.09), smoothstep(0.72, 0.9, k.fbm(p * 0.002 + 5.0)));

float tPlaza = step(d, PLAZA);
float tKerb = step(PLAZA, d) * step(d, PLAZA + KERB);
float tMeadow = smoothstep(4000.0, 9000.0, d);
float3 c = lerp(lerp(lawn, meadow, tMeadow), kerb, tKerb);
c = lerp(c, pave, tPlaza);
R = lerp(lerp(GR, 0.55, tKerb), PR, tPlaza);
T = tPlaza;
return c;
"""


def textures(folder):
    """The listing's textures by role, from their Megascans suffixes."""
    found = {}
    for p in unreal.EditorAssetLibrary.list_assets(folder, recursive=True):
        name = p.rsplit(".", 1)[-1]
        for suffix, role in (("_B", "base"), ("_N", "normal"), ("_ORM", "orm"), ("_MR", "mr")):
            if name.endswith(suffix):
                found[role] = unreal.load_asset(p)
    return found


def node(mat, cls, x, y):
    return mel.create_material_expression(mat, cls, x, y)


def const(mat, v, x, y):
    n = node(mat, unreal.MaterialExpressionConstant, x, y)
    n.set_editor_property("r", v)
    return n


def vec(mat, rgb, x, y):
    n = node(mat, unreal.MaterialExpressionConstant3Vector, x, y)
    n.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    return n


def custom(mat, code, inputs, out_type, x, y, extra=()):
    c = node(mat, unreal.MaterialExpressionCustom, x, y)
    c.set_editor_property("code", code)
    c.set_editor_property("output_type", out_type)
    ins = []
    for n in inputs:
        i = unreal.CustomInput()
        i.set_editor_property("input_name", n)
        ins.append(i)
    c.set_editor_property("inputs", ins)
    outs = []
    for n in extra:
        o = unreal.CustomOutput()
        o.set_editor_property("output_name", n)
        o.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT1)
        outs.append(o)
    c.set_editor_property("additional_outputs", outs)
    return c


def planar_uv(mat, tile, x, y):
    uv = custom(mat, PLANAR, ("P", "N", "S"), unreal.CustomMaterialOutputType.CMOT_FLOAT2, x, y)
    mel.connect_material_expressions(node(mat, unreal.MaterialExpressionWorldPosition, x - 300, y - 100), "", uv, "P")
    mel.connect_material_expressions(node(mat, unreal.MaterialExpressionVertexNormalWS, x - 300, y), "", uv, "N")
    mel.connect_material_expressions(const(mat, tile, x - 300, y + 100), "", uv, "S")
    return uv


def sample(mat, tex, uv, x, y):
    s = node(mat, unreal.MaterialExpressionTextureSample, x, y)
    s.set_editor_property("texture", tex)
    cs = tex.get_editor_property("compression_settings")
    if cs == unreal.TextureCompressionSettings.TC_NORMALMAP:
        s.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    elif cs == unreal.TextureCompressionSettings.TC_MASKS:
        s.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
    elif not tex.get_editor_property("srgb"):
        s.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    mel.connect_material_expressions(uv, "", s, "UVs")
    return s


def gentle_normal(mat, nrm, amount, x, y):
    """World-planar UVs don't follow the mesh tangents, so blend the normal map toward flat."""
    flat = node(mat, unreal.MaterialExpressionLinearInterpolate, x, y)
    mel.connect_material_expressions(vec(mat, (0.0, 0.0, 1.0), x - 200, y + 150), "", flat, "A")
    mel.connect_material_expressions(nrm, "RGB", flat, "B")
    mel.connect_material_expressions(const(mat, amount, x - 200, y + 250), "", flat, "Alpha")
    return flat


def fresh(path):
    mat = unreal.load_asset(path)
    if mat is None:
        raise RuntimeError(f"{path} is missing; run floor1_look.py and floor1_ground.py first")
    mel.delete_all_material_expressions(mat)
    return mat


def finish(mat):
    mel.recompile_material(mat)
    unreal.EditorAssetLibrary.save_loaded_asset(mat, False)


def build(path, tex, tile, metallic, specular, tint, rough_scale, fallback_base, wash):
    mat = fresh(path)
    uv = planar_uv(mat, tile, -1100, 0)

    base = sample(mat, tex["base"], uv, -800, -200) if "base" in tex else vec(mat, fallback_base, -800, -200)
    base_pin = "RGB" if "base" in tex else ""
    grey = DESATURATE.get(path.rsplit("/", 1)[-1])
    if grey:
        d = node(mat, unreal.MaterialExpressionDesaturation, -650, -150)
        mel.connect_material_expressions(base, base_pin, d, "")
        mel.connect_material_expressions(const(mat, grey, -800, -60), "", d, "Fraction")
        base, base_pin = d, ""
    tinted = node(mat, unreal.MaterialExpressionMultiply, -500, -200)
    mel.connect_material_expressions(base, base_pin, tinted, "A")
    mel.connect_material_expressions(vec(mat, tint, -800, -350), "", tinted, "B")
    if wash:
        washed = node(mat, unreal.MaterialExpressionLinearInterpolate, -400, -300)
        mel.connect_material_expressions(tinted, "", washed, "A")
        mel.connect_material_expressions(vec(mat, wash[0], -600, -450), "", washed, "B")
        mel.connect_material_expressions(const(mat, wash[1], -600, -520), "", washed, "Alpha")
        tinted = washed

    # Roughness is the green channel of both ORM (occlusion, roughness, metal) and glTF MR maps.
    masks = tex.get("orm") or tex.get("mr")
    if masks:
        m = sample(mat, masks, uv, -800, 150)
        rough_src, rough_pin = m, "G"
        if "orm" in tex:
            mel.connect_material_property(m, "R", MP.MP_AMBIENT_OCCLUSION)
    else:
        rough_src, rough_pin = const(mat, 0.5, -800, 150), ""
    rough = node(mat, unreal.MaterialExpressionMultiply, -500, 150)
    mel.connect_material_expressions(rough_src, rough_pin, rough, "A")
    mel.connect_material_expressions(const(mat, rough_scale, -700, 300), "", rough, "B")

    if path.endswith("M_Wall_Paint"):
        sk = custom(mat, SKIRT, ("P", "C", "Rin"), unreal.CustomMaterialOutputType.CMOT_FLOAT3, -250, -100, ("R",))
        mel.connect_material_expressions(node(mat, unreal.MaterialExpressionWorldPosition, -500, -350), "", sk, "P")
        mel.connect_material_expressions(tinted, "", sk, "C")
        mel.connect_material_expressions(rough, "", sk, "Rin")
        mel.connect_material_property(sk, "", MP.MP_BASE_COLOR)
        mel.connect_material_property(sk, "R", MP.MP_ROUGHNESS)
    else:
        mel.connect_material_property(tinted, "", MP.MP_BASE_COLOR)
        mel.connect_material_property(rough, "", MP.MP_ROUGHNESS)

    if "normal" in tex:
        nrm = sample(mat, tex["normal"], uv, -800, 450)
        mel.connect_material_property(gentle_normal(mat, nrm, 0.6, -500, 450), "", MP.MP_NORMAL)

    mel.connect_material_property(const(mat, metallic, -300, 300), "", MP.MP_METALLIC)
    mel.connect_material_property(const(mat, specular, -300, 380), "", MP.MP_SPECULAR)
    finish(mat)
    return mat


def build_ground(pave, grass):
    x0, y0, x1, y1 = ground.building_rect()
    code = (GROUND_MIX.replace("BMIN", "float2(%.1f, %.1f)" % (x0, y0))
                      .replace("BMAX", "float2(%.1f, %.1f)" % (x1, y1))
                      .replace("PLAZA", "%.1f" % ground.PLAZA).replace("KERB", "%.1f" % ground.KERB))
    mat = fresh(ground.MAT)
    uv_pave = planar_uv(mat, 200.0, -1700, -400)
    uv_g1 = planar_uv(mat, 250.0, -1700, 100)
    uv_g2 = planar_uv(mat, 1700.0, -1700, 600)

    pb = sample(mat, pave["base"], uv_pave, -1300, -500)
    po = sample(mat, pave["orm"], uv_pave, -1300, -250)
    pn = sample(mat, pave["normal"], uv_pave, -1300, 0)
    g1 = sample(mat, grass["base"], uv_g1, -1300, 250)
    g2 = sample(mat, grass["base"], uv_g2, -1300, 500)
    go = sample(mat, grass["orm"], uv_g1, -1300, 750)
    gn = sample(mat, grass["normal"], uv_g1, -1300, 1000)

    # two grass scales, mixed half and half, hide the texture's repeat
    gmix = node(mat, unreal.MaterialExpressionLinearInterpolate, -1000, 350)
    mel.connect_material_expressions(g1, "RGB", gmix, "A")
    mel.connect_material_expressions(g2, "RGB", gmix, "B")
    mel.connect_material_expressions(const(mat, 0.5, -1150, 450), "", gmix, "Alpha")

    mix = custom(mat, code, ("P", "PAVE", "PR", "GRASS", "GR"), unreal.CustomMaterialOutputType.CMOT_FLOAT3,
                 -600, 0, ("R", "T"))
    mel.connect_material_expressions(node(mat, unreal.MaterialExpressionWorldPosition, -900, -200), "", mix, "P")
    mel.connect_material_expressions(pb, "RGB", mix, "PAVE")
    mel.connect_material_expressions(po, "G", mix, "PR")
    mel.connect_material_expressions(gmix, "", mix, "GRASS")
    mel.connect_material_expressions(go, "G", mix, "GR")
    mel.connect_material_property(mix, "", MP.MP_BASE_COLOR)
    mel.connect_material_property(mix, "R", MP.MP_ROUGHNESS)

    nmix = node(mat, unreal.MaterialExpressionLinearInterpolate, -600, 600)
    mel.connect_material_expressions(gn, "RGB", nmix, "A")
    mel.connect_material_expressions(pn, "RGB", nmix, "B")
    mel.connect_material_expressions(mix, "T", nmix, "Alpha")
    mel.connect_material_property(gentle_normal(mat, nmix, 0.7, -300, 600), "", MP.MP_NORMAL)

    mel.connect_material_property(const(mat, 0.0, -300, 300), "", MP.MP_METALLIC)
    mel.connect_material_property(const(mat, 0.35, -300, 380), "", MP.MP_SPECULAR)
    finish(mat)
    return mat


def main():
    report = []
    for path, folder, tile, metallic, specular, tint, rs, fallback, wash in SURFACES:
        tex = textures(folder)
        if "base" not in tex and fallback is None:
            report.append(f"{path}: SKIPPED, no base colour texture in {folder}")
            continue
        build(path, tex, tile, metallic, specular, tint, rs, fallback, wash)
        report.append(f"{path}: {folder.rsplit('/', 1)[1]} {sorted(tex)}")
    pave, grass = textures(PAVERS), textures(GRASS)
    if all(r in pave for r in ("base", "orm", "normal")) and all(r in grass for r in ("base", "orm", "normal")):
        build_ground(pave, grass)
        report.append(f"{ground.MAT}: pavers {sorted(pave)}, grass {sorted(grass)}")
    else:
        report.append(f"{ground.MAT}: SKIPPED, pavers {sorted(pave)}, grass {sorted(grass)}")
    for line in report:
        unreal.log("MEGASCANS " + line)
    return report


if __name__ == "__main__":
    main()
