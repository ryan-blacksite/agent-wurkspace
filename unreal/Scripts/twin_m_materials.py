"""twin_m_materials: every material of Ryan's twin towers, made once, here and nowhere else.

Ryan (Dec 15, after twin_a_podium crashed the GPU twice): "Rebuild towers in pieces."

Run it second (after twin_a_clear, before any twin_p_/t_/b_/r_/g_/l_ part). The part scripts only LOAD these
materials; none of them creates or recompiles one.

What it does:
- Makes TWO real materials in /Game/Jobs/twin, so only two shaders compile instead of 58:
  M_Twin_base_flat (colour, roughness, metal and glow as parameters) and M_Twin_base_glass (the two-sided
  translucent glass of twin_kit, clearer face-on, mirror-like at grazing angles; colour and opacities as
  parameters). Both are flagged for instanced meshes.
- Makes one material instance per twin colour, MI_Twin_<key>, with the same values twin_kit.FLAT and
  twin_kit.GLASS always had (the look does not change).
- Anything that already exists is kept as it is and not recompiled, so a re-run costs nothing. If an instance
  cannot be made, that one colour falls back to twin_kit's stand-alone material M_Twin_<key>.
- Sweeps away any actors left by the big one-script builds this rebuild replaces (labels TWIN_POD_, TWIN_TWN_,
  TWIN_TWS_, TWIN_BRG_, TWIN_ROOF_, TWIN_PARK_, TWIN_LIFE_): they are the twins' own earlier pieces and would
  sit inside the new ones. Nothing else is touched; no shared material is edited; nothing is saved.

Run:  py "Scripts/twin_m_materials.py"     Log: twin_m_materials.txt
"""
import importlib
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import twin_parts as TP  # noqa: E402  (also proves the parts module imports cleanly before any part is run)
importlib.reload(TP)

K = TP.K
mel = K.mel
MP = K.MP
REBUILD = os.environ.get("TWIN_MATS_REBUILD") == "1"      # dev aid: rewrite the two base materials and every instance


def _param(m, cls, name, default, x, y):
    e = mel.create_material_expression(m, cls, x, y)
    e.set_editor_property("parameter_name", name)
    e.set_editor_property("default_value", default)
    return e


def _scalar(m, name, default, prop, y):
    e = _param(m, unreal.MaterialExpressionScalarParameter, name, float(default), -450, y)
    if prop is not None:
        mel.connect_material_property(e, "", prop)
    return e


def _blank(m):
    try:
        return int(mel.get_num_material_expressions(m)) == 0
    except Exception:  # noqa: BLE001
        return False


def base_flat():
    m, new = K._new_or_load("M_Twin_base_flat")
    if not (new or REBUILD or _blank(m)):
        return m, False
    mel.delete_all_material_expressions(m)
    K._usage(m)
    c = _param(m, unreal.MaterialExpressionVectorParameter, "Color", unreal.LinearColor(0.5, 0.5, 0.5, 1.0), -700, 0)
    mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    g = _scalar(m, "Glow", 0.0, None, 250)
    mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -200, 200)
    mel.connect_material_expressions(c, "", mul, "A")
    mel.connect_material_expressions(g, "", mul, "B")
    mel.connect_material_property(mul, "", MP.MP_EMISSIVE_COLOR)
    _scalar(m, "Rough", 0.6, MP.MP_ROUGHNESS, 400)
    _scalar(m, "Metal", 0.0, MP.MP_METALLIC, 500)
    mel.recompile_material(m)
    return m, True


def base_glass():
    """twin_kit._glass with its numbers as parameters."""
    m, new = K._new_or_load("M_Twin_base_glass")
    if not (new or REBUILD or _blank(m)):
        return m, False
    mel.delete_all_material_expressions(m)
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property("two_sided", True)
    for prop, val in (("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING),
                      ("screen_space_reflections", False), ("allow_front_layer_translucency", False)):
        try:
            m.set_editor_property(prop, val)
        except Exception as e:  # noqa: BLE001
            K.log(f"  glass property {prop} not set: {e}")
    K._usage(m)
    c = _param(m, unreal.MaterialExpressionVectorParameter, "Color", unreal.LinearColor(0.01, 0.02, 0.04, 1.0), -700, 0)
    mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    fr = mel.create_material_expression(m, unreal.MaterialExpressionFresnel, -700, 300)
    fr.set_editor_property("exponent", 3.0)
    lo = _scalar(m, "OpLo", 0.3, None, 450)
    hi = _scalar(m, "OpHi", 0.9, None, 520)
    lerp = mel.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -200, 400)
    mel.connect_material_expressions(lo, "", lerp, "A")
    mel.connect_material_expressions(hi, "", lerp, "B")
    mel.connect_material_expressions(fr, "", lerp, "Alpha")
    mel.connect_material_property(lerp, "", MP.MP_OPACITY)
    _scalar(m, "Rough", 0.03, MP.MP_ROUGHNESS, 600)
    _scalar(m, "Metal", 0.3, MP.MP_METALLIC, 680)
    K._const(m, 1.0, MP.MP_SPECULAR, 100)
    mel.recompile_material(m)
    return m, True


def instance(key, parent, rgb, scalars):
    name = "MI_Twin_" + key
    path = f"{K.ASSETS}/{name}"
    mi = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if mi is not None and not REBUILD:
        return mi, False
    if mi is None:
        mi = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            name, K.ASSETS, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    if mi is None:
        raise RuntimeError(f"{name} could not be created")
    mi.set_editor_property("parent", parent)
    mel.set_material_instance_vector_parameter_value(mi, "Color", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    for k, v in scalars.items():
        mel.set_material_instance_scalar_parameter_value(mi, k, float(v))
    mel.update_material_instance(mi)
    return mi, True


def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    swept = 0
    for old in TP.OLD_PREFIXES:
        swept += K.destroy_own(old)
    K.log(f"swept {swept} actors of the old one-script twin builds")

    made = kept = fell = 0
    parents = {}
    for kind, fn in (("flat", base_flat), ("glass", base_glass)):
        try:
            parents[kind], new = fn()
            K.log(f"base material M_Twin_base_{kind}: {'made and compiled' if new else 'kept as it is'}")
        except Exception:  # noqa: BLE001
            parents[kind] = None
            K.log(f"base material M_Twin_base_{kind} failed; its colours fall back to stand-alone materials\n"
                  + traceback.format_exc())
    jobs = [(key, "flat", rgb, {"Rough": rough, "Metal": metal, "Glow": glow})
            for key, (rgb, rough, metal, glow) in K.FLAT.items()]
    jobs += [(key, "glass", rgb, {"OpLo": lo, "OpHi": hi, "Rough": rough, "Metal": metal})
             for key, (rgb, lo, hi, rough, metal) in K.GLASS.items()]
    for key, kind, rgb, scalars in jobs:
        try:
            if parents[kind] is None:
                raise RuntimeError("no base material")
            _, new = instance(key, parents[kind], rgb, scalars)
            made += 1 if new else 0
            kept += 0 if new else 1
        except Exception as e:  # noqa: BLE001
            K.log(f"  instance MI_Twin_{key} not made ({e}); using stand-alone M_Twin_{key}")
            if kind == "flat":
                K._flat("M_Twin_" + key, *K.FLAT[key], False)
            else:
                K._glass("M_Twin_" + key, *K.GLASS[key], False)
            fell += 1
    K.log(f"instances: {made} made, {kept} kept, {fell} fell back to stand-alone materials")
    TP.load_materials()            # raises if any of the 58 is missing
    K.log(f"twin_m_materials: {len(K.M)} twin materials ready in {K.ASSETS}; no actors built (0 pieces)")


try:
    run()
except Exception:  # noqa: BLE001
    K.log("ERROR\n" + traceback.format_exc())
K.write_log(__file__)
