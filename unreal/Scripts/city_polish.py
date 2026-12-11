"""city_polish: the Fable 5.2 polish pass on the city and bay around the office tower (Dec 11).

Ryan (Dec 11): "run the Fable 5.2 polish pass on the city and bay around the office tower ... the whole city and bay,
including the three new building types (9-floor office, 16-floor apartments, 3-floor arcade with 16 shops). Brighten
the dark shots. Make sure the ocean clearly shows out of the CEO office window on floor 10, and fix it if not. Look:
modern minimalist, whites, greys, glass, metal, dark greys and blacks, no browns; real-looking generic items, nothing
cartoonish. The bar is the photoreal Blender renders."

Stages (run all, or name some):   py "Scripts/city_polish.py" [light] [palette] [ocean] [farshore]
- light:    a brighter, higher sun placed so the views out of the tower (CEO window, NE) are lit, not backlit; more sky
            light, exposure lifted. The baked sun direction (SunDir) in the unlit coast/far-shore materials follows it.
- palette:  every warm brown / tan / terracotta / bronze / timber colour in the city and bay materials (/Game/City,
            /Game/Bay) becomes a neutral of about the same weight: light stone -> white, mid browns -> pale grey, bronze
            and dark wood -> graphite, near-blacks stay near-black. Amber glows become warm white. Red tail lights,
            aviation lights and red cars stay red. Brown wood and mulch textures are swapped for grey ones.
            The HQ tower's own materials (/Game/Materials) are not touched.
- ocean / farshore: see their functions.
Old values are written to city_polish_restore.json (first run only) so any stage can be undone by hand.
Log: Scripts/city_polish.txt
"""
import colorsys
import json
import math
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
RESTORE_PATH = os.path.join(HERE, "city_polish_restore.json")
MEL = unreal.MaterialEditingLibrary
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
EAL = unreal.EditorAssetLibrary
L = []


def log(*a):
    s = " ".join(str(x) for x in a)
    L.append(s)
    print("CITY_POLISH", s)


try:
    RESTORE = json.load(open(RESTORE_PATH)) if os.path.exists(RESTORE_PATH) else {}
except Exception:
    RESTORE = {}


def remember(key, value):
    if key not in RESTORE:
        RESTORE[key] = value


# ---------------------------------------------------------------- light
SUN_PITCH, SUN_YAW = -38.0, 10.0        # tested from the CEO window: lights the NE hills and the city faces seen from the tower
SUN_LUX = 7.5
SKY_INTENSITY = 1.35
EXPOSURE_BIAS = 0.35
FOG_DENSITY = 0.012


def sun_dir():
    """Unit vector toward the sun (what the unlit materials call SunDir)."""
    p, y = math.radians(SUN_PITCH), math.radians(SUN_YAW)
    fwd = (math.cos(p) * math.cos(y), math.cos(p) * math.sin(y), math.sin(p))
    return (-fwd[0], -fwd[1], -fwd[2])


def stage_light():
    acts = EAS.get_all_level_actors()
    by = {}
    for a in acts:
        by.setdefault(a.get_class().get_name(), []).append(a)
    sun = by["DirectionalLight"][0]
    lc = sun.light_component
    r = sun.get_actor_rotation()
    remember("light.sun", {"pitch": r.pitch, "yaw": r.yaw, "intensity": lc.intensity, "temp": lc.temperature})
    sun.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=SUN_PITCH, yaw=SUN_YAW), False)
    lc.set_editor_property("intensity", SUN_LUX)
    lc.set_editor_property("temperature", 5900.0)
    log(f"sun: pitch {r.pitch:.0f} -> {SUN_PITCH}, yaw {r.yaw:.0f} -> {SUN_YAW}, {lc.intensity} lux")
    sky = by["SkyLight"][0].light_component
    remember("light.sky", {"intensity": sky.intensity})
    sky.set_editor_property("intensity", SKY_INTENSITY)
    sky.recapture_sky()
    for v in by.get("PostProcessVolume", []):
        lab = v.get_actor_label()
        s = v.settings
        if lab == "floor1_post":           # the unbound, level-wide one
            remember("light.post." + lab, {"bias": s.auto_exposure_bias, "min": s.auto_exposure_min_brightness})
            s.set_editor_property("override_auto_exposure_bias", True)
            s.set_editor_property("auto_exposure_bias", EXPOSURE_BIAS)
            s.set_editor_property("override_auto_exposure_min_brightness", True)
            s.set_editor_property("auto_exposure_min_brightness", 0.0)
            v.set_editor_property("settings", s)
            log(f"post {lab}: bias -> {EXPOSURE_BIAS}, min brightness -> 0")
        elif lab == "ext_street_exposure":  # fixed exposure on the street in front of the tower: open it a little
            remember("light.post." + lab, {"min": s.auto_exposure_min_brightness, "max": s.auto_exposure_max_brightness,
                                           "bias": s.auto_exposure_bias})
            s.set_editor_property("override_auto_exposure_bias", True)
            s.set_editor_property("auto_exposure_bias", 0.6)
            v.set_editor_property("settings", s)
            log(f"post {lab}: bias -> 0.6")
    # height fog: at 0.0436 the hills 1-2 km out went flat navy under the higher sun; clear coastal air instead
    for f in by.get("ExponentialHeightFog", []):
        fc = f.get_component_by_class(unreal.ExponentialHeightFogComponent)
        remember("light.fog", {"density": fc.fog_density})
        fc.set_editor_property("fog_density", FOG_DENSITY)
        log(f"height fog density -> {FOG_DENSITY}")
    # baked sun in the unlit coast / far-shore / coast-house materials
    sd = sun_dir()
    n = 0
    for p in EAL.list_assets("/Game/Bay", recursive=True, include_folder=False):
        ad = unreal.EditorAssetLibrary.find_asset_data(p)
        cls = str(ad.asset_class_path.asset_name)
        if cls not in ("Material", "MaterialInstanceConstant"):
            continue
        m = unreal.load_asset(p)
        if cls == "MaterialInstanceConstant":
            if "SunDir" in [str(x) for x in MEL.get_vector_parameter_names(m)]:
                old = MEL.get_material_instance_vector_parameter_value(m, "SunDir")
                remember("sundir." + p, [old.r, old.g, old.b])
                MEL.set_material_instance_vector_parameter_value(m, "SunDir", unreal.LinearColor(sd[0], sd[1], sd[2], 0))
                EAL.save_loaded_asset(m)
                n += 1
        else:
            for e in material_expressions(m):
                if e.get_class().get_name() == "MaterialExpressionVectorParameter" and str(e.get_editor_property("parameter_name")) == "SunDir":
                    c = e.get_editor_property("default_value")
                    remember("sundir." + p, [c.r, c.g, c.b])
                    e.set_editor_property("default_value", unreal.LinearColor(sd[0], sd[1], sd[2], 0))
                    MEL.recompile_material(m)
                    EAL.save_loaded_asset(m)
                    n += 1
    log(f"SunDir -> ({sd[0]:.3f}, {sd[1]:.3f}, {sd[2]:.3f}) in {n} materials")


def material_expressions(m):
    try:
        return list(m.get_editor_property("expressions"))
    except Exception:
        pass
    try:
        return list(m.get_editor_property("editor_only_data").get_editor_property("expression_collection").get_editor_property("expressions"))
    except Exception:
        return []


# ---------------------------------------------------------------- palette
LIGHT_WORDS = ("glow", "bulb", "lamp", "lens", "candle", "downlight", "strip", "plaque", "signbox", "lantern", "led",
               "uplight", "crown", "emis", "night", "lit", "neon", "amber", "beacon", "aviation", "tail", "collar",
               "bollardcap", "shelf", "counter")
KEEP_WORDS = ("tail", "beacon", "aviation", "red", "rosso", "fruit", "art", "sky", "haze", "sundir", "water", "leaf",
              "grass", "lawn", "hedge", "shrub", "tree", "palm", "foliage", "soil")
NEUTRAL_RED_ACCENTS = ("awning", "umb")     # awnings and umbrellas: no red/yellow/terracotta, graphite or white


def is_warm(c):
    r, g, b = [max(0.0, min(4.0, x)) for x in c]
    mx = max(r, g, b)
    if mx < 0.012:
        return False
    h, s, v = colorsys.rgb_to_hsv(min(r, 1), min(g, 1), min(b, 1))
    h *= 360.0
    return s >= 0.13 and (h <= 58.0 or h >= 345.0)


def lum(c):
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def neutral_surface(c):
    y = lum(c)
    if y >= 0.30:
        t = 0.74
    elif y >= 0.12:
        t = 0.50
    elif y >= 0.04:
        t = 0.075
    else:
        t = y
    return (t, t, t * 1.015)


def neutral_light(c):
    """Amber / orange glows -> a clean warm white with the same peak."""
    pk = max(c)
    return (pk, pk * 0.93, pk * 0.84)


# painted shopfront colours outside the palette (not brown, but not white / grey / black either)
EXPLICIT = {
    "mi_sf_paintgreen": (0.035, 0.036, 0.038), "mi_sf_paintnavy": (0.03, 0.031, 0.034),
    "mi_sf_plasternavy": (0.08, 0.081, 0.084), "mi_sf_plastersage": (0.5, 0.5, 0.505),
    "mi_sf_awninggreen": (0.05, 0.05, 0.052), "mi_sf_intgreen": (0.06, 0.06, 0.062),
}


def remap(name, pname, c):
    """Returns the new colour, or None to leave it."""
    key = (name + " " + pname).lower()
    if name.lower() in EXPLICIT and pname.lower() in ("color", "base", "tint"):
        return EXPLICIT[name.lower()]
    if any(w in key for w in NEUTRAL_RED_ACCENTS):
        h, s, v = colorsys.rgb_to_hsv(*[min(1.0, max(0.0, x)) for x in c])
        if s > 0.15:
            return (0.06, 0.06, 0.062) if lum(c) < 0.3 else (0.8, 0.8, 0.81)
        return None
    if not is_warm(c):
        return None
    if any(w in key for w in ("tail", "beacon", "aviation", "_red", "rosso", "fruit", "sundir", "haze")):
        return None
    if any(w in key for w in ("leaf", "grass", "lawn", "hedge", "shrub", "palm", "foliage", "trunk", "soil", "mulch")):
        if "trunk" in key or "soil" in key or "mulch" in key:     # bark, soil, mulch: dark grey-brown -> charcoal
            y = lum(c)
            return (y, y, y * 1.02)
        return None
    if "champagne" in key or "paint_y" in key:
        return (0.42, 0.43, 0.44) if "champagne" in key else None
    if any(w in key for w in LIGHT_WORDS) and max(c) > 0.6:
        return neutral_light(c)
    return neutral_surface(c)


def base_color_node(m):
    try:
        return MEL.get_material_property_input_node(m, unreal.MaterialProperty.MP_BASE_COLOR)
    except Exception:
        return None


def stage_palette():
    changed_m, changed_mi = 0, 0
    roots = ["/Game/City", "/Game/Bay"]
    for root in roots:
        for p in EAL.list_assets(root, recursive=True, include_folder=False):
            ad = EAL.find_asset_data(p)
            cls = str(ad.asset_class_path.asset_name)
            if cls not in ("Material", "MaterialInstanceConstant"):
                continue
            m = unreal.load_asset(p)
            name = m.get_name()
            if cls == "MaterialInstanceConstant":
                dirty = False
                for pn in MEL.get_vector_parameter_names(m):
                    pn = str(pn)
                    c = MEL.get_material_instance_vector_parameter_value(m, pn)
                    new = remap(name, pn, (c.r, c.g, c.b))
                    if new:
                        remember(f"mi.{p}.{pn}", [c.r, c.g, c.b, c.a])
                        MEL.set_material_instance_vector_parameter_value(m, pn, unreal.LinearColor(new[0], new[1], new[2], c.a))
                        log(f"  {name}.{pn}: ({c.r:.2f},{c.g:.2f},{c.b:.2f}) -> ({new[0]:.2f},{new[1]:.2f},{new[2]:.2f})")
                        dirty = True
                if dirty:
                    EAL.save_loaded_asset(m)
                    changed_mi += 1
                continue
            # plain materials: the constant / parameter on base colour (and any warm Constant3Vector / VectorParameter
            # feeding emissive in a glow material)
            dirty = False
            targets = []
            bn = base_color_node(m)
            if bn is not None:
                targets.append(("base", bn))
            try:
                en = MEL.get_material_property_input_node(m, unreal.MaterialProperty.MP_EMISSIVE_COLOR)
                if en is not None:
                    targets.append(("emis", en))
            except Exception:
                pass
            for slot, e in targets:
                cn = e.get_class().get_name()
                if cn in ("MaterialExpressionConstant3Vector", "MaterialExpressionConstant4Vector"):
                    prop = "constant"
                elif cn == "MaterialExpressionVectorParameter":
                    prop = "default_value"
                else:
                    continue
                c = e.get_editor_property(prop)
                new = remap(name, slot, (c.r, c.g, c.b))
                if slot == "emis" and new and not any(w in name.lower() for w in LIGHT_WORDS):
                    new = neutral_light((c.r, c.g, c.b))
                if new:
                    remember(f"m.{p}.{slot}", [c.r, c.g, c.b, c.a])
                    e.set_editor_property(prop, unreal.LinearColor(new[0], new[1], new[2], c.a))
                    log(f"  {name}.{slot}: ({c.r:.2f},{c.g:.2f},{c.b:.2f}) -> ({new[0]:.2f},{new[1]:.2f},{new[2]:.2f})")
                    dirty = True
            if dirty:
                MEL.recompile_material(m)
                EAL.save_loaded_asset(m)
                changed_m += 1
    # textured browns: wood decking and bench wood -> grey composite; brown mulch -> grey gravel
    grey_tex = unreal.load_asset("/Game/Bay/T_Bay_ConcreteG")
    swaps = {
        "/Game/Bay/MI_Bay_Boardwalk": ("Tex", grey_tex, (0.62, 0.63, 0.64)),
        "/Game/Bay/ParkDetail/MI_ParkX_BenchWood": ("Tex", grey_tex, (0.16, 0.16, 0.17)),
        "/Game/Bay/ParkDetail/MI_ParkX_Mulch": (None, None, (0.16, 0.16, 0.17)),
        "/Game/City/Storefronts/MI/MI_SF_Sand": (None, None, (1.0, 1.0, 1.0)),
    }
    for p, (tp, tex, tint) in swaps.items():
        m = unreal.load_asset(p)
        if not m:
            log("  (missing) " + p)
            continue
        if tp:
            old = MEL.get_material_instance_texture_parameter_value(m, tp)
            remember(f"mi.{p}.{tp}", old.get_path_name() if old else None)
            MEL.set_material_instance_texture_parameter_value(m, tp, tex)
        old = MEL.get_material_instance_vector_parameter_value(m, "Tint")
        remember(f"mi.{p}.Tint", [old.r, old.g, old.b, old.a])
        MEL.set_material_instance_vector_parameter_value(m, "Tint", unreal.LinearColor(tint[0], tint[1], tint[2], 1))
        EAL.save_loaded_asset(m)
        log(f"  {p.split('/')[-1]}: texture/tint -> grey")
    log(f"palette: {changed_m} materials, {changed_mi} material instances recoloured")


# ---------------------------------------------------------------- farshore
CYL = "/Engine/BasicShapes/Cylinder"
COAST_PARAMS = {"Gain": 2.1, "Ambient": 0.95, "SunK": 1.1}           # unlit hills: match the brighter exposure
COAST_HAZE = (0.62, 0.74, 0.88)                                       # pale aerial blue so far ridges sit back
FIXES_MI = {"MI_Grid_LotPad": ("Tint", (1.0, 1.0, 1.0))}              # palette pass blew the lot pads to white
FIXES_M = {"M_Lifex_FlowerRed": (0.86, 0.86, 0.87), "M_Lifex_FlowerGold": (0.86, 0.86, 0.87)}  # white blooms


def set_param_default(m, cls, name, value, key):
    for e in material_expressions(m):
        if e.get_class().get_name() == cls and str(e.get_editor_property("parameter_name")) == name:
            old = e.get_editor_property("default_value")
            remember(key, [old.r, old.g, old.b] if hasattr(old, "r") else old)
            e.set_editor_property("default_value", value)
            return True
    return False


def stage_farshore():
    """Nothing cartoonish on the far shore: cone spires become thin steel masts, cone roofs become flat parapet caps;
    the unlit coast hills are lifted to the brighter exposure with a paler aerial haze; two palette side effects fixed."""
    cone = unreal.load_asset("/Engine/BasicShapes/Cone")
    cyl = unreal.load_asset(CYL)
    masts = roofs = 0
    bay = {}
    for a in EAS.get_all_level_actors():
        lab = a.get_actor_label()
        if lab.startswith("bay_b") and a.get_class().get_name() == "StaticMeshActor":
            c = a.static_mesh_component
            if c.static_mesh == cone:     # first run: record the original cone before converting it
                s = a.get_actor_scale3d(); p = a.get_actor_location()
                remember("cone." + lab, {"loc": [p.x, p.y, p.z], "scale": [s.x, s.y, s.z]})
            if "cone." + lab in RESTORE:
                bay[lab] = a
    # every transform is computed from the recorded originals, so a re-run lands in the same place
    for lab, a in bay.items():
        o = RESTORE["cone." + lab]; (px, py, pz), (sx, sy, sz) = o["loc"], o["scale"]
        a.modify()                        # mark the external actor package dirty so the move is saved
        a.static_mesh_component.set_static_mesh(cyl)
        bottom = pz - 50 * sz
        if lab.endswith("_spire"):
            # a mast that stood on a cone roof now stands on the flat cap that replaced it
            k = lab[:-len("_spire")]
            for rl in (k + "_roofcone", k + "_roof"):
                if "cone." + rl in RESTORE:
                    r = RESTORE["cone." + rl]
                    bottom = r["loc"][2] - 50 * r["scale"][2] + 60
            a.set_actor_scale3d(unreal.Vector(max(0.25, sx * 0.18), max(0.25, sy * 0.18), sz * 0.8))
            a.set_actor_location(unreal.Vector(px, py, bottom + 40 * sz), False, False)
            masts += 1
        else:
            a.set_actor_scale3d(unreal.Vector(sx * 0.92, sy * 0.92, 0.6))
            a.set_actor_location(unreal.Vector(px, py, bottom + 30), False, False)
            roofs += 1
    log(f"far shore: {masts} cone spires -> masts, {roofs} cone roofs -> flat caps")
    for p in EAL.list_assets("/Game/Bay", recursive=True, include_folder=False):
        if p.split(".")[-1] != "M_Bay_Coast":
            continue
        m = unreal.load_asset(p)
        for k, v in COAST_PARAMS.items():
            set_param_default(m, "MaterialExpressionScalarParameter", k, v, f"coast.{k}")
        set_param_default(m, "MaterialExpressionVectorParameter", "HazeColor", unreal.LinearColor(*COAST_HAZE, 1), "coast.HazeColor")
        MEL.recompile_material(m); EAL.save_loaded_asset(m)
        log(f"coast hills: {COAST_PARAMS}, haze {COAST_HAZE}")
    for p in EAL.list_assets("/Game", recursive=True, include_folder=False):
        nm = p.split(".")[-1]
        if nm in FIXES_MI:
            m = unreal.load_asset(p); pn, rgb = FIXES_MI[nm]
            old = MEL.get_material_instance_vector_parameter_value(m, pn)
            remember(f"fix.{nm}.{pn}", [old.r, old.g, old.b])
            MEL.set_material_instance_vector_parameter_value(m, pn, unreal.LinearColor(*rgb, 1))
            EAL.save_loaded_asset(m); log(f"fix {nm}.{pn} -> {rgb}")
        elif nm in FIXES_M:
            m = unreal.load_asset(p)
            n = base_color_node(m)
            if n is None or n.get_class().get_name() not in ("MaterialExpressionConstant3Vector", "MaterialExpressionVectorParameter"):
                log(f"fix {nm}: base colour is not a plain colour node, skipped")
            else:
                prop ="constant" if n.get_class().get_name() == "MaterialExpressionConstant3Vector" else "default_value"
                old = n.get_editor_property(prop)
                remember(f"fix.{nm}", [old.r, old.g, old.b])
                n.set_editor_property(prop, unreal.LinearColor(*FIXES_M[nm], 1))
                MEL.recompile_material(m); EAL.save_loaded_asset(m); log(f"fix {nm} -> {FIXES_M[nm]}")


STAGES = {"light": stage_light, "palette": stage_palette, "farshore": stage_farshore}


def main():
    want = [a for a in sys.argv[1:] if a in STAGES] or list(STAGES)
    for s in want:
        log(f"== {s}")
        STAGES[s]()
    json.dump(RESTORE, open(RESTORE_PATH, "w"), indent=1)


try:
    main()
    log("done")
except Exception:
    log("ERROR\n" + traceback.format_exc())
finally:
    open(LOG_PATH, "w").write("\n".join(L) + "\n")
