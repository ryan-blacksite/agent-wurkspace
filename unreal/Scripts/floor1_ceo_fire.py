"""Floor 10 (level Floor1): real moving flames in the CEO office fireplace (2026-12-09).

Ryan: "The flame is the only thing that really bothers me. I like the way that it looks. It's just got a stupid
looking flame."

The frame, surround, blue LED strips, crystal ember bed and wall stay exactly as they are. Only the flat glowing
flame panel inside the firebox goes (hidden on this actor with a material override; the fireplace mesh asset is not
changed), and a Niagara fire burns over the crystal bed instead:

- M_CEO_FireSprite: unlit additive sprite material. A soft round blob, its edges broken up and distorted by a
  Megascans plaster noise that scrolls upward, coloured by the particle colour. Many of these rising, shrinking and
  cooling from yellow-white to orange to deep red read as a flame body.
- NS_CEO_Fire (Niagara, built in the editor from the Fountain emitter template; values listed in FIRE below so it can
  be rebuilt): flames spawn along the whole crystal bed and rise and sway inside the 14 cm deep firebox. Gravity
  is turned upward a little (hot air), curl noise makes them lick, and the sprite material shrinks each one as it
  cools and fades.
- ceoo_fire_light: a warm point light just in front of the glass. Its light function M_CEO_FireFlicker varies the
  brightness with a few out-of-step sine waves, so the light on the room flickers like a fire.
- M_CEO_Hidden: masked, fully cut out; put on the fireplace actor's flame-panel slot only.

Run:  py "Scripts/floor1_ceo_fire.py"  (makes the materials; once NS_CEO_Fire exists it also places the fire and
hides the old panel). Saves only these assets and actors. Safe to run again.
"""
import unreal

MATS = "/Game/Materials/CEO"
FX = "/Game/FX/CEO"
PLASTER = "/Game/Fab/Megascans/Surfaces/Painted_Plaster_pjBoU0"
FOLDER = "Floor1/Rooms/CEO"
FIRE_AT = (641.0, 805.0, 66.0)          # middle of the crystal bed, inside the firebox (opening y 729..881, z 62..108)
FIRE = {                                # NS_CEO_Fire, emitter "Flames" (from the Fountain template)
    "spawn rate": 320.0, "lifetime": (0.4, 0.75), "system template": "MinimalLightweight",
    "box": "Shape Location Box / Plane, size (3, 136, 2)", "initial colour": (1.6, 1.0, 0.6, 1.0),
    "velocity": "In Cone, axis +Z, 12 degrees, speed random 25..50", "gravity": (0.0, 0.0, 45.0), "drag": 1.0,
    "curl noise": "strength 35, frequency 0.05", "sprite size": "random uniform 14..26",
    "scale RGB": "Particles.NormalizedAge: (1.0,0.85,0.55) -> (1.0,0.42,0.1) -> (0.6,0.1,0.02)",
    "scale alpha": "saturate(age * 8) * (1 - age)", "sprite rotation": "Direct Angle (0): upright tongues", "renderer": "sprite, M_CEO_FireSprite",
}
LIGHT_AT = (750.0, 805.0, 55.0)         # out in the room, so it warms the floor and couch without bleaching the back panel
LIGHT = {"intensity": 28.0, "radius": 650.0, "colour": (255, 150, 70)}   # candelas, cm; stands in for the glow the old emissive flame panel gave the room
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
L = []
saved = []


def material(name):
    m = unreal.load_asset(f"{MATS}/{name}") or tools.create_asset(name, MATS, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    return m


def node(m, cls, x, y, **props):
    n = mel.create_material_expression(m, cls, x, y)
    for k, v in props.items():
        n.set_editor_property(k, v)
    return n


def tex(folder, suffix):
    for p in unreal.EditorAssetLibrary.list_assets(folder, recursive=True):
        if p.rsplit(".", 1)[-1].endswith(suffix):
            return unreal.load_asset(p)
    raise RuntimeError(f"ceo fire: no {suffix} texture in {folder}")


def finish(m):
    mel.recompile_material(m)
    unreal.EditorAssetLibrary.save_loaded_asset(m, False)
    saved.append(m.get_path_name())
    return m


def fire_sprite():
    m = material("M_CEO_FireSprite")
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_ADDITIVE)
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property("two_sided", True)
    m.set_editor_property("used_with_niagara_sprites", True)
    tc = node(m, unreal.MaterialExpressionTextureCoordinate, -1400, 0)
    # noise UV: sprite UV scaled, offset per particle, scrolling up
    ntc = node(m, unreal.MaterialExpressionTextureCoordinate, -1400, 250, u_tiling=0.7, v_tiling=0.5)
    pr = node(m, unreal.MaterialExpressionParticleRandom, -1400, 400)
    off = node(m, unreal.MaterialExpressionAdd, -1200, 300)
    mel.connect_material_expressions(ntc, "", off, "A")
    mel.connect_material_expressions(pr, "", off, "B")
    pan = node(m, unreal.MaterialExpressionPanner, -1050, 300, speed_x=0.05, speed_y=0.9)
    mel.connect_material_expressions(off, "", pan, "Coordinate")
    n = node(m, unreal.MaterialExpressionTextureSample, -850, 300, texture=tex(PLASTER, "_B"))
    mel.connect_material_expressions(pan, "", n, "UVs")
    pc = node(m, unreal.MaterialExpressionParticleColor, -850, 600)
    boost = node(m, unreal.MaterialExpressionConstant, -850, 750, r=2.2)
    cu = node(m, unreal.MaterialExpressionCustom, -500, 200)
    cu.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    cu.set_editor_property("code", "\n".join([
        "float2 d = UV + (N.r - 0.5) * float2(0.14, 0.32);",
        "float k = 1.0 + (1.0 - PA) * 0.9;            // the blob shrinks as it fades out with age",
        "float w = 2.4 * (1.0 + (1.0 - UV.y) * 1.3);       // narrower toward the top of the sprite: a flame tongue, not a dot",
        "float r = saturate(1.0 - length((d - float2(0.5, 0.62)) * float2(w, 1.35) * k));",
        "float s = r * r;                                 // soft falloff to the edge",
        "float e = saturate((s - (1.0 - N.g) * 0.22) * 1.5);  // noise eats the edges a little, not into hard shapes",
        "return PC * PA * e * Boost;"]))
    ins = []
    for nm in ("UV", "N", "PC", "PA", "Boost"):  # ParticleColor arrives as RGB only, so alpha comes in on its own pin
        ci = unreal.CustomInput()
        ci.set_editor_property("input_name", nm)
        ins.append(ci)
    cu.set_editor_property("inputs", ins)
    mel.connect_material_expressions(tc, "", cu, "UV")
    mel.connect_material_expressions(n, "", cu, "N")
    mel.connect_material_expressions(pc, "", cu, "PC")
    mel.connect_material_expressions(pc, "A", cu, "PA")
    mel.connect_material_expressions(boost, "", cu, "Boost")
    mel.connect_material_property(cu, "", MP.MP_EMISSIVE_COLOR)
    return finish(m)


def flicker():
    """Light function: brightness 0.55..1.0, a few sine waves out of step so it never visibly repeats."""
    m = material("M_CEO_FireFlicker")
    m.set_editor_property("material_domain", unreal.MaterialDomain.MD_LIGHT_FUNCTION)
    t = node(m, unreal.MaterialExpressionTime, -700, 0)
    cu = node(m, unreal.MaterialExpressionCustom, -400, 0)
    cu.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT1)
    cu.set_editor_property("code", "float f = 0.80 + 0.09 * sin(T * 7.3) + 0.06 * sin(T * 13.1 + 1.3) + "
                                   "0.05 * sin(T * 23.7 + 0.4) + 0.03 * sin(T * 41.0 + 2.1);\nreturn saturate(f);")
    ci = unreal.CustomInput()
    ci.set_editor_property("input_name", "T")
    cu.set_editor_property("inputs", [ci])
    mel.connect_material_expressions(t, "", cu, "T")
    mel.connect_material_property(cu, "", MP.MP_EMISSIVE_COLOR)
    return finish(m)


def hidden():
    m = material("M_CEO_Hidden")
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
    mel.connect_material_property(node(m, unreal.MaterialExpressionConstant, -300, 0, r=0.0), "", MP.MP_OPACITY_MASK)
    return finish(m)


def run():
    fire_sprite()
    flick = flicker()
    hid = hidden()
    L.append("materials ok")
    ns = unreal.load_asset(f"{FX}/NS_CEO_Fire")
    if ns is None:
        L.append("NS_CEO_Fire not built yet; materials only")
        return
    unreal.EditorAssetLibrary.save_loaded_asset(ns, False)
    saved.append(ns.get_path_name())
    acts = {}
    for a in ea.get_all_level_actors():
        acts.setdefault(a.get_actor_label(), []).append(a)
    fp = acts.get("ceoo_fireplace", [])
    if len(fp) != 1:
        raise RuntimeError(f"ceo fire: expected one ceoo_fireplace, found {len(fp)}")
    fp = fp[0]
    c = fp.static_mesh_component
    slots = [str(s.get_editor_property("material_slot_name")) for s in c.static_mesh.get_editor_property("static_materials")]
    idx = [i for i, s in enumerate(slots) if s.startswith("flame")]
    if len(idx) != 1:
        raise RuntimeError(f"ceo fire: flame slot not found in {slots}")
    fp.modify()
    c.set_material(idx[0], hid)
    touched = [fp]
    old = acts.get("ceoo_fire_fx", [])
    if old:                                     # run again: keep the actor, put it back in place
        fx = old[0]
        fx.modify()
        fx.set_actor_location(unreal.Vector(*FIRE_AT), False, False)
    else:
        fx = ea.spawn_actor_from_object(ns, unreal.Vector(*FIRE_AT), unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
        fx.set_actor_label("ceoo_fire_fx")
        fx.set_folder_path(FOLDER)
    touched.append(fx)
    old = acts.get("ceoo_fire_light", [])
    if old:
        lt = old[0]
        lt.modify()
        lt.set_actor_location(unreal.Vector(*LIGHT_AT), False, False)
    else:
        lt = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(*LIGHT_AT))
        lt.set_actor_label("ceoo_fire_light")
        lt.set_folder_path(FOLDER)
    lc = lt.point_light_component
    lc.set_mobility(unreal.ComponentMobility.MOVABLE)
    lc.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    lc.set_intensity(LIGHT["intensity"])
    lc.set_attenuation_radius(LIGHT["radius"])
    lc.set_light_color(unreal.LinearColor(*[c / 255.0 for c in LIGHT["colour"]], 1.0))
    lc.set_editor_property("source_radius", 30.0)
    lc.set_editor_property("light_function_material", flick)
    touched.append(lt)
    ok = unreal.EditorLoadingAndSavingUtils.save_packages([a.get_package() for a in touched], False)
    L.append(f"panel hidden (slot {idx[0]}), fire and light placed, saved {len(touched)} ok={ok}")


try:
    run()
except Exception:
    import traceback
    L.append(traceback.format_exc())
unreal.log("MCPCEOFIRE " + " | ".join(L))
open(unreal.Paths.project_saved_dir() + "ceo_fire.txt", "w").write(" | ".join(L) + "\n" + "\n".join(saved) + "\nDONE\n")
