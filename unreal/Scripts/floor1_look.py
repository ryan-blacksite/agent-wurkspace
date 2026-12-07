"""Floor 1 look pass: real PBR materials, warm lighting, Lumen and a post-process volume (AWK-12).

Ryan: the flat-colour Floor 1 "looks like 2003 Sims". This rebuilds the shared Floor 1 materials as
physically based materials and sets up lighting and post-processing so the level reads as a real office:

- M_Floor_Wood   walnut planks: per-plank tone, grain, seams, satin finish   (office floors)
- M_Floor_Stone  polished terrazzo-style concrete with chips and soft reflections (halls, rooms, stairs)
- M_Wall_Paint   warm plaster paint with low-frequency mottling, matte        (interior walls)
- M_Core_Stone   dark honed stone                                              (lift core)
- M_Frame        dark anodized aluminium                                       (glass frames)
- M_Steel        brushed steel                                                 (lift doors)
- M_Glass        clear, slightly green-tinted glass with sharp reflections     (panes, doors)

The surface detail is generated from world position in the material (no texture files), so it tiles
seamlessly over the stretched cube walls and floors. Swap in photoscanned textures later by changing only
these materials.

Lighting: interior point lights go warm (3200 K) with soft sources; the sun is lowered and warmed so it
throws long shadows through the glass; a single unbound PostProcessVolume turns on Lumen GI and
reflections and adds exposure limits, light bloom, AO and a gentle grade.

Safe to run again. Run after floor1_finish.py, floor1_ceo_wall.py and dress_offices.py:
    py "Scripts/floor1_look.py"
It saves the level and the materials itself.
"""
import unreal

mel = unreal.MaterialEditingLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
MP = unreal.MaterialProperty

# Small hash / value-noise helpers shared by every custom node (struct trick: HLSL custom nodes can't
# declare free functions, but they can declare a struct with methods).
LIB = """
struct N {
  float h(float2 p) { return frac(sin(dot(p, float2(127.1, 311.7))) * 43758.5453); }
  float n(float2 p) {
    float2 i = floor(p); float2 f = frac(p); f = f * f * (3.0 - 2.0 * f);
    return lerp(lerp(h(i), h(i + float2(1, 0)), f.x), lerp(h(i + float2(0, 1)), h(i + float2(1, 1)), f.x), f.y);
  }
  float fbm(float2 p) { return n(p) * 0.5 + n(p * 2.03 + 17.0) * 0.3 + n(p * 4.01 + 41.0) * 0.2; }
  float tri(float3 p, float s) { return (fbm(p.xy * s) + fbm(p.yz * s + 5.0) + fbm(p.xz * s + 9.0)) / 3.0; }
};
N k;
"""

WOOD = LIB + """
float2 p = P.xy;
float w = 19.0;                                   // plank width, cm
float row = floor(p.y / w);
float off = k.h(float2(row, 7.1)) * 400.0;        // staggered end joints
float L = 185.0;                                  // plank length, cm
float col = floor((p.x + off) / L);
float pid = k.h(float2(row, col));
float2 g = float2((p.x + off) * 0.015, (p.y - row * w) * 0.75 + pid * 61.0);
float grain = k.n(g) * 0.55 + k.n(g * float2(2.7, 5.3)) * 0.25 + k.n(float2(p.x * 0.004 + pid * 13.0, p.y * 0.35)) * 0.35;
float rings = smoothstep(0.35, 0.65, frac(grain * 3.0));
float tone = saturate(0.25 + pid * 0.45 + (grain - 0.5) * 0.6 - rings * 0.08);
float3 c = lerp(float3(0.075, 0.036, 0.018), float3(0.30, 0.165, 0.085), tone);
float sy = frac(p.y / w); float sx = frac((p.x + off) / L);
float seam = (sy < 0.010 || sy > 0.995 || sx < 0.0025) ? 0.45 : 1.0;
R = 0.30 + grain * 0.12 + (1.0 - seam) * 0.35;
return c * seam;
"""

TERRAZZO = LIB + """
float2 p = P.xy;
float base = k.fbm(p * 0.006) * 0.6 + k.fbm(p * 0.04) * 0.4;
float3 c = float3(0.20, 0.19, 0.175) * (0.82 + base * 0.36);
float2 q = p * 0.55; float2 cell = floor(q); float2 fr = frac(q) - 0.5;
float chip = k.h(cell); float r = length(fr + (float2(k.h(cell + 3.1), k.h(cell + 7.7)) - 0.5) * 0.5);
float on = (chip > 0.86 && r < 0.18 + chip * 0.12) ? 1.0 : 0.0;
float3 chipc = lerp(float3(0.06, 0.06, 0.06), float3(0.48, 0.45, 0.40), k.h(cell + 11.3));
c = lerp(c, chipc, on);
R = 0.16 + base * 0.10 + k.n(p * 0.02) * 0.06;
return c;
"""

PLASTER = LIB + """
float m = k.tri(P, 0.004) * 0.7 + k.tri(P, 0.05) * 0.3;
float3 c = float3(0.43, 0.405, 0.37) * (0.92 + m * 0.14);
R = 0.78 + k.tri(P, 0.2) * 0.12;
// 10 cm dark satin skirting board at the foot of every wall, with a thin shadow line on top.
if (P.z < 10.0) { c = float3(0.035, 0.032, 0.030); R = 0.35; }
else if (P.z < 10.6) { c *= 0.45; }
return c;
"""

CORE = LIB + """
float m = k.tri(P, 0.01) * 0.6 + k.tri(P, 0.08) * 0.4;
float3 c = float3(0.045, 0.043, 0.042) * (0.8 + m * 0.5);
R = 0.28 + m * 0.12;
return c;
"""

BRUSHED = LIB + """
float s = k.n(float2(P.x * 0.02 + P.y * 0.02, P.z * 6.0)) * 0.6 + k.n(float2(P.z * 30.0, P.x * 0.05)) * 0.4;
R = ROUGH + s * 0.10;
return BASE * (0.93 + s * 0.1);
"""


def custom(mat, code, x, y, extra_outputs=("R",)):
    node = mel.create_material_expression(mat, unreal.MaterialExpressionCustom, x, y)
    node.set_editor_property("code", code)
    node.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    inp = unreal.CustomInput()
    inp.set_editor_property("input_name", "P")
    node.set_editor_property("inputs", [inp])
    outs = []
    for name in extra_outputs:
        o = unreal.CustomOutput()
        o.set_editor_property("output_name", name)
        o.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT1)
        outs.append(o)
    node.set_editor_property("additional_outputs", outs)
    wp = mel.create_material_expression(mat, unreal.MaterialExpressionWorldPosition, x - 300, y)
    mel.connect_material_expressions(wp, "", node, "P")
    return node


def const(mat, v, x, y):
    n = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, x, y)
    n.set_editor_property("r", v)
    return n


def opaque(path, code, metallic=0.0, specular=0.5):
    mat = unreal.load_asset(path)
    if mat is None:
        mat = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            path.rsplit("/", 1)[1], path.rsplit("/", 1)[0], unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(mat)
    mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_OPAQUE)
    mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_DEFAULT_LIT)
    node = custom(mat, code, -400, 0)
    mel.connect_material_property(node, "", MP.MP_BASE_COLOR)
    mel.connect_material_property(node, "R", MP.MP_ROUGHNESS)
    mel.connect_material_property(const(mat, metallic, -400, 250), "", MP.MP_METALLIC)
    mel.connect_material_property(const(mat, specular, -400, 350), "", MP.MP_SPECULAR)
    return mat


def glass(path):
    mat = unreal.load_asset(path)
    mel.delete_all_material_expressions(mat)
    mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_DEFAULT_LIT)
    tlm = unreal.TranslucencyLightingMode   # "Surface ForwardShading": per-pixel lighting and reflections
    mat.set_editor_property("translucency_lighting_mode", getattr(tlm, "TLM_SURFACE", None) or tlm.TLM_SURFACE_PER_PIXEL_LIGHTING)
    mat.set_editor_property("two_sided", False)
    col = mel.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, -400, 0)
    col.set_editor_property("constant", unreal.LinearColor(0.025, 0.045, 0.045, 1.0))
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    # Fresnel: nearly clear face-on, more reflective at grazing angles, like real glazing.
    fr = mel.create_material_expression(mat, unreal.MaterialExpressionFresnel, -600, 200)
    fr.set_editor_property("exponent", 4.0)
    fr.set_editor_property("base_reflect_fraction", 0.04)
    lerp = mel.create_material_expression(mat, unreal.MaterialExpressionLinearInterpolate, -400, 200)
    mel.connect_material_expressions(const(mat, 0.12, -600, 120), "", lerp, "A")
    mel.connect_material_expressions(const(mat, 0.55, -600, 320), "", lerp, "B")
    mel.connect_material_expressions(fr, "", lerp, "Alpha")
    mel.connect_material_property(lerp, "", MP.MP_OPACITY)
    mel.connect_material_property(const(mat, 0.02, -400, 400), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(const(mat, 1.0, -400, 480), "", MP.MP_SPECULAR)
    return mat


def brushed(base, rough):
    return BRUSHED.replace("BASE", "float3(%f, %f, %f)" % base).replace("ROUGH", "%f" % rough)


def materials():
    mats = [
        opaque("/Game/Materials/M_Floor_Wood", WOOD, specular=0.5),
        opaque("/Game/Materials/M_Floor_Stone", TERRAZZO, specular=0.55),
        opaque("/Game/Materials/M_Wall_Paint", PLASTER, specular=0.4),
        opaque("/Game/Materials/M_Core_Stone", CORE, specular=0.5),
        opaque("/Game/Materials/M_Frame", brushed((0.035, 0.035, 0.038), 0.32), metallic=1.0),
        opaque("/Game/Materials/M_Steel", brushed((0.56, 0.56, 0.55), 0.22), metallic=1.0),
        glass("/Game/Materials/M_Glass"),
    ]
    for m in mats:
        mel.recompile_material(m)
        unreal.EditorAssetLibrary.save_loaded_asset(m, False)
    return len(mats)


def lighting():
    actors = eas.get_all_level_actors()
    n = 0
    for a in actors:
        for l in a.get_components_by_class(unreal.PointLightComponent):
            a.modify()
            l.modify()
            l.set_editor_property("use_temperature", True)
            l.set_editor_property("temperature", 3200.0)
            l.set_editor_property("source_radius", 18.0)
            l.set_editor_property("soft_source_radius", 30.0)
            l.set_editor_property("cast_shadows", True)
            n += 1
        if isinstance(a, unreal.DirectionalLight):
            a.modify()
            a.set_actor_rotation(unreal.Rotator(0.0, -32.0, 128.0), False)   # roll, pitch, yaw
            d = a.light_component
            d.modify()
            d.set_editor_property("use_temperature", True)
            d.set_editor_property("temperature", 5400.0)
            d.set_editor_property("intensity", 5.5)
            d.set_editor_property("light_source_angle", 1.2)
        if isinstance(a, unreal.SkyLight):
            s = a.light_component
            a.modify()
            s.modify()
            s.set_editor_property("real_time_capture", True)
            s.set_editor_property("intensity", 1.0)
    return n


def post_process():
    vols = [a for a in eas.get_all_level_actors() if isinstance(a, unreal.PostProcessVolume) and a.get_actor_label() == "floor1_post"]
    v = vols[0] if vols else eas.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 0))
    v.set_actor_label("floor1_post")
    v.set_folder_path("Floor1/Lighting")
    v.modify()
    v.set_editor_property("unbound", True)
    s = v.get_editor_property("settings")
    values = {
        "dynamic_global_illumination_method": unreal.DynamicGlobalIlluminationMethod.LUMEN,
        "reflection_method": unreal.ReflectionMethod.LUMEN,
        "lumen_scene_lighting_quality": 2.0,
        "lumen_final_gather_quality": 2.0,
        "lumen_reflection_quality": 2.0,
        "auto_exposure_method": unreal.AutoExposureMethod.AEM_HISTOGRAM,
        "auto_exposure_bias": -0.3,
        "auto_exposure_min_brightness": -1.0,
        "auto_exposure_max_brightness": 4.0,
        "bloom_intensity": 0.35,
        "bloom_threshold": 1.5,
        "ambient_occlusion_intensity": 0.6,
        "ambient_occlusion_radius": 80.0,
        "vignette_intensity": 0.3,
        "white_temp": 6100.0,
        "color_saturation": unreal.Vector4(1.04, 1.04, 1.04, 1.0),
        "color_contrast": unreal.Vector4(1.06, 1.06, 1.06, 1.0),
        "film_toe": 0.6,
    }
    for k, val in values.items():
        s.set_editor_property(k, val)
        try:
            s.set_editor_property("override_" + k, True)
        except Exception:
            pass
    v.set_editor_property("settings", s)


def main():
    m = materials()
    n = lighting()
    post_process()
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    unreal.log(f"floor1_look: {m} materials rebuilt, {n} interior lights warmed, post-process volume set, saved")


if __name__ == "__main__":   # floor1_ground.py imports the helpers above without running this
    main()
