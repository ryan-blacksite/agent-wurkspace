"""Floor 1: Ryan's CEO office rebuild (2026-12-08), after office-reference/concept1.png + concept2.png, the balcony from
concept3.png and the black-frame glass partition from concept4.png (ryan-blacksite/blacksite-comms).

Ryan: "the desk can go where the 2 chairs and sofa are located now, with it's back to the FLY fireplace. And that fly
fireplace can go over to where the bookshelf is right next to it. Actually, that whole wall should clear out so we can
build it to look like the images I gave. We can put the FLY logo somewhere else in the building." Also: the 2 outer
walls stay full clear glass, and no grey wainscoting.

- West wall (x 608, y 475..1332): one walnut built-in from blender/bridget/ceo_office_build.py. Walnut panelling with LED
  reveals, then the fireplace bay (floating grey-marble hearth, lit niches, the linear fireplace moved here from the
  old feature wall, roughly where the bookshelf was), then the desk wall: a black-and-gold marble slab edged in LED
  between two lit walnut shelf columns.
- The desk sits where the sofa and chairs were, its back to that wall: walnut executive desk, high-back leather chair,
  two chrome-and-leather guest chairs. Desk decor: chrome dome lamp, gold pen stand, laptop, gold dish, books.
- Lounge facing the fireplace: charcoal velvet sofa and a chrome-and-glass coffee table. concept4's black-frame glass
  partition stands between the lounge and the desk.
- Walnut cladding on the other painted walls; the grey wainscoting comes out.
- Floor: polished grey marble. Ceiling: a tray ceiling with soffit, glossy black recess, LED cove and downlights; it
  faces down only, so the top-down view of the floor still sees into the room.
  Heights updated Dec 9 for the 3.8 m storeys (walls to 380, ceiling items and lights +25).
- Balcony from concept3 outside the east glass (the glass itself is untouched): a dark deck, glass railing, two
  lounge chairs, a black marble cube table and planters.
- Out: the old desk set, sofa, chairs, rugs, side tables, floor lamp, the two west-wall bookshelves (their books move
  onto the new shelves), the wainscoting and the old fireplace feature wall. The FLY logo is parked (hidden, under
  the floor, folder Floor1/Parked) until it gets a new home.

Set CEO_OFFICE_FBX to ceo_office_build's output folder, then:  py "Scripts/floor1_ceo_office.py"   Safe to run again.
"""
import math
import os

import unreal

FBX = os.environ.get("CEO_OFFICE_FBX", "")
DEST = "/Game/FurnitureHQ/kt_furn_ceo"
MATS = "/Game/Materials/CEO"
CUBE = "/Engine/BasicShapes/Cube"
FOLDER = "Floor1/Rooms/CEO"
P = "ceoo_"
WX = 608.0                    # west wall face
Y0, Y1 = 475.0, 1332.0        # the built-in runs north to south
DESK = (780.0, 1153.0)        # desk centre, back to the wall
A, YAW14 = (1050.0, 550.0), 47.49
U = (math.cos(math.radians(YAW14)), math.sin(math.radians(YAW14)))
N_RYAN = (-U[1], U[0])
# Dec 9 height change (tower_levels.py): storeys 320 -> 380, ceiling at 345, walls run up into the roof slab to 380
RAISE = 60.0                  # pieces reaching the old ceiling keep their bottom and grow this much
CEIL_SHIFT = 25.0             # pieces hung at the ceiling (bottom at 280+) moved up this much
LIGHT_SHIFT = 25.0            # lights at 240+ moved up this much
BUILTIN_H = 318.0             # ceo_wall's height as built (ceo_office_build.py H); stretched by RAISE
CLAD_TOP = 318.0 + RAISE      # walnut cladding tops

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
L = []


# ------------------------------------------------------------------ materials
def material(name):
    m = unreal.load_asset(f"{MATS}/{name}") or tools.create_asset(name, MATS, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    return m


def node(m, cls, x, y, **props):
    n = mel.create_material_expression(m, cls, x, y)
    for k, v in props.items():
        n.set_editor_property(k, v)
    return n


def const(m, v, x, y):
    return node(m, unreal.MaterialExpressionConstant, x, y, r=v)


def vec(m, rgb, x, y):
    return node(m, unreal.MaterialExpressionConstant3Vector, x, y, constant=unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))


def op(m, cls, a, b, x, y, pa="A", pb="B"):
    n = node(m, cls, x, y)
    mel.connect_material_expressions(a, "", n, pa)
    mel.connect_material_expressions(b, "", n, pb)
    return n


def finish(m):
    mel.recompile_material(m)
    unreal.EditorAssetLibrary.save_loaded_asset(m, False)
    return m


def flat(name, rgb, rough, metal=0.0, emissive=0.0):
    m = material(name)
    c = vec(m, rgb, -400, 0)
    mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    mel.connect_material_property(const(m, rough, -400, 150), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(const(m, metal, -400, 250), "", MP.MP_METALLIC)
    if emissive:
        mel.connect_material_property(op(m, unreal.MaterialExpressionMultiply, c, const(m, emissive, -400, 400), -200, 350),
                                      "", MP.MP_EMISSIVE_COLOR)
    return finish(m)


def velvet(name, rgb, sheen):
    """Matte fabric with a soft sheen at grazing angles."""
    m = material(name)
    fr = node(m, unreal.MaterialExpressionFresnel, -700, 100, exponent=3.0, base_reflect_fraction=0.0)
    col = node(m, unreal.MaterialExpressionLinearInterpolate, -300, 0)
    mel.connect_material_expressions(vec(m, rgb, -600, -100), "", col, "A")
    mel.connect_material_expressions(vec(m, sheen, -600, 0), "", col, "B")
    mel.connect_material_expressions(fr, "", col, "Alpha")
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    mel.connect_material_property(const(m, 0.9, -400, 200), "", MP.MP_ROUGHNESS)
    return finish(m)


def noise(m, x, y, scale, levels, lo, hi, turb, pos=None):
    n = node(m, unreal.MaterialExpressionNoise, x, y, scale=scale, levels=levels, output_min=lo, output_max=hi,
             turbulence=turb, quality=2, noise_function=unreal.NoiseFunction.NOISEFUNCTION_GRADIENT_ALU)
    if pos is not None:
        # the pin is named "World Position"; "Position" connects nothing and fails silently (fixed Dec 9)
        if not mel.connect_material_expressions(pos, "", n, "World Position"):
            raise RuntimeError("noise: position input not connected")
    return n


def ridge(m, src, k, p, x, y):
    """1 - |n| * k, clamped, to the power p: a thin bright line where the noise crosses zero."""
    ab = node(m, unreal.MaterialExpressionAbs, x, y)
    mel.connect_material_expressions(src, "", ab, "")
    mul = op(m, unreal.MaterialExpressionMultiply, ab, const(m, k, x, y + 80), x + 120, y)
    inv = node(m, unreal.MaterialExpressionOneMinus, x + 240, y)
    mel.connect_material_expressions(mul, "", inv, "")
    sat = node(m, unreal.MaterialExpressionSaturate, x + 360, y)
    mel.connect_material_expressions(inv, "", sat, "")
    return op(m, unreal.MaterialExpressionPower, sat, const(m, p, x + 360, y + 80), x + 480, y, "Base", "Exp")


def lerp(m, a, b, alpha, x, y):
    n = node(m, unreal.MaterialExpressionLinearInterpolate, x, y)
    for src, pin in ((a, "A"), (b, "B"), (alpha, "Alpha")):
        mel.connect_material_expressions(src, "", n, pin)
    return n


def marble(name, lo, hi, veins, rough, shear=(1.0, 0.6, 0.3)):
    """Procedural polished marble from world position: a cloudy base between lo and hi, then vein layers
    (scale, sharpness k, power p, strength, colour, metallic), each on a domain-warped, sheared position so the veins
    meander on a diagonal like real stone."""
    m = material(name)
    wp = node(m, unreal.MaterialExpressionWorldPosition, -3000, 0)
    mx, my, mz = (node(m, unreal.MaterialExpressionComponentMask, -2800, 120 * i, r=i == 0, g=i == 1, b=i == 2)
                  for i in range(3))
    for c in (mx, my, mz):
        mel.connect_material_expressions(wp, "", c, "")
    a, b, s = shear
    u = op(m, unreal.MaterialExpressionAdd, op(m, unreal.MaterialExpressionMultiply, mx, const(m, a, -2700, 0), -2600, 0),
           op(m, unreal.MaterialExpressionMultiply, op(m, unreal.MaterialExpressionAdd, my, mz, -2700, 200), const(m, b, -2700, 300),
              -2600, 200), -2450, 0)
    v = op(m, unreal.MaterialExpressionSubtract, op(m, unreal.MaterialExpressionAdd, mz, my, -2700, 400),
           op(m, unreal.MaterialExpressionMultiply, mx, const(m, s, -2700, 500), -2600, 500), -2450, 400)
    pos = op(m, unreal.MaterialExpressionAppendVector, op(m, unreal.MaterialExpressionAppendVector, u, v, -2300, 100), mz,
             -2150, 150)
    warp = noise(m, -2000, 400, 0.004, 3, -1.0, 1.0, False, pos)
    pos_w = op(m, unreal.MaterialExpressionAdd, pos, op(m, unreal.MaterialExpressionMultiply, warp, const(m, 60.0, -1900, 520),
                                                        -1800, 450), -1650, 150)
    cloud = noise(m, -1500, -600, 0.006, 4, 0.0, 1.0, True, pos_w)
    col = lerp(m, vec(m, lo, -1300, -700), vec(m, hi, -1300, -640), cloud, -1100, -600)
    metal = const(m, 0.0, -1100, 800)
    rgh = const(m, rough, -1100, 900)
    y = -300
    for i, (scale, k, p, strength, rgb, metallic) in enumerate(veins):
        r = ridge(m, noise(m, -1500, y, scale, 4, -1.0, 1.0, False, pos_w), k, p, -1350, y)
        fade = noise(m, -1500, y + 120, scale * 0.35, 2, 0.2, 1.4, False, pos)          # veins come and go
        al = node(m, unreal.MaterialExpressionSaturate, -450, y)
        mel.connect_material_expressions(op(m, unreal.MaterialExpressionMultiply,
                                            op(m, unreal.MaterialExpressionMultiply, r, const(m, strength, -800, y + 80), -700, y),
                                            fade, -600, y), "", al, "")
        col = lerp(m, col, vec(m, rgb, -450, y + 60), al, -300, y)
        if metallic:
            metal = lerp(m, metal, const(m, metallic, -450, y + 140), al, -300, y + 140)
            rgh = lerp(m, rgh, const(m, 0.28, -450, y + 200), al, -300, y + 200)
        y += 320
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    mel.connect_material_property(metal, "", MP.MP_METALLIC)
    mel.connect_material_property(rgh, "", MP.MP_ROUGHNESS)
    return finish(m)


def hearth_marble():
    """The fireplace hearth's own stone (Dec 9). M_CEO_MarbleGrey is so pale that the hearth blew out to plain white
    under the fire light and the wall washer; this is a mid grey with dark veins that hold up in that light."""
    return marble("M_CEO_HearthMarble", (0.20, 0.195, 0.19), (0.30, 0.295, 0.29),
                  [(0.003, 10.0, 2.0, 0.5, (0.10, 0.098, 0.095), 0.0),          # soft dark drifts
                   (0.004, 70.0, 4.0, 0.9, (0.045, 0.044, 0.043), 0.0),         # thin charcoal veins
                   (0.02, 110.0, 3.0, 0.5, (0.09, 0.088, 0.085), 0.0)], 0.10)   # hairlines


def walnut_dark():
    """The kitchen walnut texture, darkened to the espresso walnut of the concepts."""
    src = unreal.load_asset("/Game/Materials/Kitchen/M_Kitchen_Walnut")
    texs = list(mel.get_used_textures(src)) if src else []
    L.append("walnut textures: " + ",".join(t.get_name() for t in texs))
    color = [t for t in texs if not any(s in t.get_name().lower() for s in ("_n", "normal", "rough", "orm", "_r"))]
    normal = [t for t in texs if any(s in t.get_name().lower() for s in ("_n", "normal"))]
    if not color:
        return src
    m = material("M_CEO_Walnut")
    s = node(m, unreal.MaterialExpressionTextureSample, -700, 0, texture=color[0])
    de = node(m, unreal.MaterialExpressionDesaturation, -550, 0)     # pull the red out of the kitchen walnut
    mel.connect_material_expressions(s, "RGB", de, "")
    mel.connect_material_expressions(const(m, 0.45, -700, 120), "", de, "Fraction")
    mel.connect_material_property(op(m, unreal.MaterialExpressionMultiply, de, vec(m, (0.40, 0.34, 0.30), -700, 250), -400, 0),
                                  "", MP.MP_BASE_COLOR)
    if normal:
        n = node(m, unreal.MaterialExpressionTextureSample, -700, 400, texture=normal[0],
                 sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
        mel.connect_material_property(n, "RGB", MP.MP_NORMAL)
    mel.connect_material_property(const(m, 0.42, -400, 200), "", MP.MP_ROUGHNESS)
    return finish(m)


# ------------------------------------------------------------------ meshes and actors
def import_mesh(name, slots):
    t = unreal.AssetImportTask()
    t.filename = os.path.join(FBX, f"{name}.fbx")
    t.destination_path, t.destination_name = DEST, f"kt_furn_ceo_{name}"
    t.automated, t.replace_existing, t.save = True, True, True
    ui = unreal.FbxImportUI()
    ui.import_mesh, ui.import_materials, ui.import_textures, ui.import_animations = True, False, False, False
    ui.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH
    ui.static_mesh_import_data.combine_meshes = True
    ui.static_mesh_import_data.auto_generate_collision = True
    ui.static_mesh_import_data.normal_import_method = unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
    t.options = ui
    tools.import_asset_tasks([t])
    mesh = unreal.load_asset(f"{DEST}/kt_furn_ceo_{name}")
    if mesh is None:
        raise RuntimeError(f"ceo office: {name}.fbx did not import")
    for i, sm in enumerate(mesh.get_editor_property("static_materials")):
        slot = str(sm.get_editor_property("material_slot_name"))
        hit = [mat for key, mat in slots.items() if slot.startswith(key)]
        if hit:
            mesh.set_material(i, hit[0])
        else:
            L.append(f"{name}: slot {slot} unmapped")
    unreal.EditorAssetLibrary.save_loaded_asset(mesh)
    return mesh


def place(mesh, label, x, y, z, yaw=0.0, scale=1.0, folder=FOLDER):
    a = ea.spawn_actor_from_object(mesh, unreal.Vector(x, y, z), unreal.Rotator(0.0, 0.0, yaw))
    a.set_actor_label(label)
    a.set_folder_path(folder)
    if scale != 1.0:
        a.set_actor_scale3d(unreal.Vector(scale, scale, scale))
    return a


def cube(label, x0, x1, y0, y1, z0, z1, mat, yaw=0.0):
    a = place(unreal.load_asset(CUBE), label, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, yaw)
    a.set_actor_scale3d(unreal.Vector((x1 - x0) / 100, (y1 - y0) / 100, (z1 - z0) / 100))
    a.static_mesh_component.set_material(0, mat)
    return a


def wall_panel(label, t0, t1, z0, z1, mat, off0=7.5, off1=9.5):
    """A cladding slab on the CEO face of the diagonal wall, t along the wall from A."""
    tm, om = (t0 + t1) / 2, (off0 + off1) / 2
    x = A[0] + U[0] * tm + N_RYAN[0] * om
    y = A[1] + U[1] * tm + N_RYAN[1] * om
    a = place(unreal.load_asset(CUBE), label, x, y, (z0 + z1) / 2, YAW14)
    a.set_actor_scale3d(unreal.Vector((t1 - t0) / 100, (off1 - off0) / 100, (z1 - z0) / 100))
    a.static_mesh_component.set_material(0, mat)
    return a


def light(cls, label, x, y, z, target, cd, angle=None, temp=2900.0, radius=600.0):
    rot = unreal.MathLibrary.find_look_at_rotation(unreal.Vector(x, y, z), unreal.Vector(*target))
    a = ea.spawn_actor_from_class(cls, unreal.Vector(x, y, z), rot)
    c = a.get_component_by_class(unreal.LocalLightComponent)
    c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    c.set_editor_property("intensity", cd)
    c.set_editor_property("attenuation_radius", radius)
    c.set_editor_property("use_temperature", True)
    c.set_editor_property("temperature", temp)
    if angle:
        c.set_editor_property("outer_cone_angle", angle)
        c.set_editor_property("inner_cone_angle", angle * 0.55)
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    return a


def rect_up(label, x, y, z, w, cd):
    a = ea.spawn_actor_from_class(unreal.RectLight, unreal.Vector(x, y, z), unreal.Rotator(0.0, 90.0, 0.0))
    c = a.get_component_by_class(unreal.RectLightComponent)
    c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    c.set_editor_property("intensity", cd)
    c.set_editor_property("source_width", w)
    c.set_editor_property("source_height", 4.0)
    c.set_editor_property("attenuation_radius", 350.0)
    c.set_editor_property("use_temperature", True)
    c.set_editor_property("temperature", 2900.0)
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    return a


def ground(a, z):
    """Rest an actor's bounds bottom on z."""
    c, e = a.get_actor_bounds(False)
    p = a.get_actor_location()
    a.set_actor_location(unreal.Vector(p.x, p.y, p.z + z - (c.z - e.z)), False, False)


def put(a, x, y, z):
    """Move an actor so its bounds centre is at x / y and its bottom at z."""
    c, e = a.get_actor_bounds(False)
    p = a.get_actor_location()
    a.set_actor_location(unreal.Vector(p.x + x - c.x, p.y + y - c.y, p.z + z - (c.z - e.z)), False, False)


# shelf bays on the built-in: (y0, y1) world and the shelf tops (cm)
BAYS = {"nl": ((635.0 + 3, 705.0 - 3), (40.0, 90.0, 135.0, 180.0, 225.0)),
        "nr": ((905.0 + 3, 975.0 - 3), (40.0, 90.0, 135.0, 180.0, 225.0)),
        "dl": ((975.0 + 3, 1065.0 - 3), (75.0, 115.0, 155.0, 195.0, 235.0)),
        "dr": ((1245.0 + 3, 1332.0 - 3), (75.0, 115.0, 155.0, 195.0, 235.0))}
SHELF_X = WX + 21.0              # middle of the 40 cm deep shelves


def on_shelf(a, bay, level, frac=0.5):
    (y0, y1), zs = BAYS[bay]
    put(a, SHELF_X, y0 + (y1 - y0) * frac, zs[level])


def books_row(books, bay, level, from_north=True):
    """Upright books in a row from one side of a bay, any lying flat stacked after them."""
    (y0, y1), zs = BAYS[bay]
    up = [b for b in books if b.get_actor_bounds(False)[1].z >= max(b.get_actor_bounds(False)[1].x, b.get_actor_bounds(False)[1].y)]
    lie = [b for b in books if b not in up]
    s = 1.0 if from_north else -1.0
    y = (y0 + 4.0) if from_north else (y1 - 4.0)
    for b in up:
        b.modify()
        e = b.get_actor_bounds(False)[1]
        put(b, SHELF_X + 4.0, y + s * e.y, zs[level])
        y += s * (2 * e.y + 0.3)
    z = zs[level]
    for b in lie:
        b.modify()
        e = b.get_actor_bounds(False)[1]
        put(b, SHELF_X + 2.0, y + s * 12.0, z)
        z += 2 * e.z
    return len(books)


def run():
    if not FBX or not os.path.isdir(FBX):
        raise RuntimeError("ceo office: set CEO_OFFICE_FBX to the folder with ceo_office_build's .fbx files")
    ld = unreal.load_asset
    walnut = walnut_dark()
    black = ld("/Game/Materials/Eli/M_Eli_MatteBlack")
    led = ld(f"{MATS}/M_CEO_LED")
    glass = ld("/Game/Materials/M_Glass")
    gold = ld(f"{MATS}/M_CEO_Gold")
    ceramic = ld("/Game/Materials/Eli/M_Eli_CeramicDark")
    slab_m = marble("M_CEO_MarbleBlack", (0.010, 0.010, 0.011), (0.03, 0.028, 0.026),
                    [(0.005, 30.0, 4.0, 1.1, (0.62, 0.43, 0.17), 0.85),          # broad gold veins
                     (0.014, 60.0, 3.0, 0.6, (0.55, 0.40, 0.18), 0.7),           # finer gold
                     (0.03, 70.0, 3.0, 0.5, (0.30, 0.29, 0.27), 0.0)], 0.07)     # faint grey hairlines
    grey_m = marble("M_CEO_MarbleGrey", (0.42, 0.41, 0.40), (0.58, 0.57, 0.56),
                    [(0.003, 10.0, 2.0, 0.35, (0.30, 0.295, 0.29), 0.0),         # soft grey drifts
                     (0.004, 70.0, 4.0, 0.45, (0.26, 0.255, 0.25), 0.0),          # sparse thin grey veins
                     (0.02, 110.0, 3.0, 0.25, (0.34, 0.335, 0.33), 0.0)], 0.06)   # faint hairlines
    hearth_m = hearth_marble()
    mats = {"walnut": walnut, "black": black, "led": led, "stone": hearth_m, "marble": slab_m, "glass": glass, "gold": gold,
            "leather": flat("M_CEO_Leather", (0.016, 0.016, 0.018), 0.36),
            "chrome": flat("M_CEO_Chrome", (0.92, 0.92, 0.94), 0.04, 1.0),
            "velvet": velvet("M_CEO_Velvet", (0.022, 0.022, 0.026), (0.09, 0.09, 0.1)),
            "pillow_gold": velvet("M_CEO_VelvetGold", (0.30, 0.20, 0.07), (0.6, 0.45, 0.2)),
            "bronze": flat("M_CEO_Bronze", (0.35, 0.2, 0.1), 0.35, 1.0),
            "aluminium": flat("M_CEO_Aluminium", (0.72, 0.72, 0.74), 0.28, 1.0),
            "ceramic_dark": ceramic,
            "soffit": flat("M_CEO_Soffit", (0.42, 0.41, 0.39), 0.9),
            "recess": flat("M_CEO_Recess", (0.025, 0.025, 0.03), 0.25),
            "downlight": flat("M_CEO_Downlight", (1.0, 0.82, 0.6), 0.5, emissive=25.0)}
    names = ("ceo_wall", "ceo_slab", "desk", "exec_chair", "guest_chair", "sofa", "coffee_table", "partition", "dome_lamp",
             "armillary", "vase_bronze", "vase_black", "orb", "pen_stand", "laptop", "dish", "ceiling", "downlights")
    mesh = {n: import_mesh(n, mats) for n in names}

    acts = {}
    for a in ea.get_all_level_actors():
        acts.setdefault(a.get_actor_label(), []).append(a)
    for k in [k for k in acts if k.startswith(P)]:
        for a in acts[k]:
            ea.destroy_actor(a)

    # ---- clear out
    gone = ["furn_222_kt.furn.shelf.builtin", "furn_224_kt.furn.shelf.builtin", "furn_227_kt.furn.rug.office",
            "furn_228_kt.furn.desk.standard", "furn_229_kt.furn.chair.task", "furn_230_kt.furn.monitor.office",
            "furn_233_kt.furn.lamp.desk", "furn_234_kt.furn.chair.guest", "furn_235_kt.furn.chair.guest",
            "furn_236_kt.furn.table.side", "prop_27_table", "furn_238_kt.furn.rug.office", "furn_239_kt.furn.sofa.lounge",
            "furn_240_kt.furn.table.side", "furn_241_kt.decor.plant.small", "prop_28_table", "furn_242_kt.furn.chair.guest",
            "furn_243_kt.furn.chair.guest", "furn_244_kt.furn.lamp.floor", "ceod_fireplace"]
    gone += [k for k in acts if k.startswith("ceo_wains_") or k.startswith("ceod_feature_") or k.startswith("cushion_00_")]   # the old sofa's cushions
    removed = 0
    for k in gone:
        for a in acts.get(k, []):
            ea.destroy_actor(a)
            removed += 1
    parked = 0
    for k in ("brand_FLY_0_panel", "brand_FLY_0_logo"):
        for a in acts.get(k, []):
            p = a.get_actor_location()
            if p.z > -500:
                a.set_actor_location(unreal.Vector(p.x, p.y, p.z - 1000.0), False, False)
            a.set_actor_hidden_in_game(True)
            a.set_is_temporarily_hidden_in_editor(True)
            a.set_folder_path("Floor1/Parked")
            parked += 1
    L.append(f"removed {removed}, parked FLY logo pieces {parked}")

    # ---- the west wall built-in (built north to south; yaw -90 puts its front to the east)
    a = place(mesh["ceo_wall"], P + "wall", WX, Y1, 0.0, -90.0)
    a.set_actor_scale3d(unreal.Vector(1.0, 1.0, (BUILTIN_H + RAISE) / BUILTIN_H))   # bottom at 0 stays put
    place(mesh["ceo_slab"], P + "slab", WX + 9.0, Y0 + 767.0, 0.0, -90.0)
    place(ld(f"{DEST}/kt_furn_ceo_fireplace"), P + "fireplace", WX + 40.0, Y0 + 330.0, 62.0, -90.0)

    # walnut cladding on the other walls of the room, where the wainscoting was
    cube(P + "clad_north", WX, 1046.0, 473.0, 477.0, 0.0, CLAD_TOP, walnut)
    for i, x in enumerate((655.0, 1000.0)):
        cube(f"{P}clad_north_led{i}", x - 0.3, x + 0.3, 476.6, 477.4, 2.0, 316.0 + RAISE, led)
    cube(P + "clad_w16", 1042.0, 1046.0, 477.0, 557.0, 0.0, CLAD_TOP, walnut)
    cube(P + "clad_taylor", 1267.0, 1482.0, 798.0, 800.0, 0.0, CLAD_TOP, walnut)
    wall_panel(P + "clad_diag_a", 2.0, 92.0, 0.0, CLAD_TOP, walnut)
    wall_panel(P + "clad_diag_b", 228.0, 326.0, 0.0, CLAD_TOP, walnut)
    wall_panel(P + "clad_diag_head", 92.0, 228.0, 245.0, CLAD_TOP, walnut)

    # ---- floor and ceiling
    for a in acts.get("office_ryan", []):
        a.static_mesh_component.set_material(0, grey_m)
    place(mesh["ceiling"], P + "ceiling", 0.0, 0.0, CEIL_SHIFT)        # modelled at 295..315 (3.2 m storeys)
    place(mesh["downlights"], P + "downlights", 0.0, 0.0, CEIL_SHIFT)

    # ---- desk, chairs
    dx, dy = DESK
    place(mesh["desk"], P + "desk", dx, dy, 0.0, -90.0)
    place(mesh["exec_chair"], P + "chair", dx - 88.0, dy, 0.0, -90.0)
    for i, y in enumerate((dy - 68.0, dy + 68.0)):
        place(mesh["guest_chair"], f"{P}guest_{i}", dx + 140.0, y, 0.0, 90.0 + (-8.0 if i == 0 else 8.0))   # toed in
    top = 76.6
    place(mesh["dome_lamp"], P + "lamp", dx - 12.0, dy - 82.0, 76.0)
    place(mesh["pen_stand"], P + "pens", dx - 22.0, dy, top, -90.0)
    place(mesh["laptop"], P + "laptop", dx - 20.0, dy + 24.0, top, -100.0)
    place(mesh["dish"], P + "dish", dx + 10.0, dy - 52.0, 76.0)
    place(mesh["orb"], P + "desk_orb", dx + 8.0, dy + 84.0, 76.0, 0.0, 0.8)

    # ---- lounge facing the fireplace, partition between lounge and desk
    place(mesh["sofa"], P + "sofa", 1005.0, 840.0, 0.0, 90.0)
    place(mesh["coffee_table"], P + "coffee_table", 860.0, 830.0, 0.0, 90.0)
    place(mesh["vase_black"], P + "table_vase", 860.0, 805.0, 41.3, 0.0, 0.7)
    place(mesh["armillary"], P + "table_sphere", 862.0, 858.0, 41.3, 30.0)
    place(mesh["partition"], P + "partition", WX + 44.0, 975.0, 0.0, 0.0)

    # ---- shelf decor and the old shelves' books
    sh = [("nl", 0, "vase_bronze", 1.2, 0.5), ("nl", 2, "armillary", 1.0, 0.5), ("nl", 3, "vase_black", 0.8, 0.5),
          ("nl", 4, "orb", 0.9, 0.5), ("nr", 0, "vase_black", 1.1, 0.5), ("nr", 2, "dish", 1.6, 0.5),
          ("nr", 3, "vase_bronze", 0.8, 0.5), ("dl", 1, "armillary", 1.0, 0.5), ("dl", 2, "vase_bronze", 1.0, 0.5),
          ("dl", 4, "vase_black", 0.6, 0.6), ("dr", 0, "vase_black", 1.0, 0.5), ("dr", 2, "orb", 1.0, 0.5),
          ("dr", 3, "vase_bronze", 0.7, 0.3)]
    for i, (bay, lvl, k, s, frac) in enumerate(sh):
        on_shelf(place(mesh[k], f"{P}shelf_{k}_{i}", 0, 0, 0, 0.0, s), bay, lvl, frac)
    plant = ld("/Game/FurnitureHQ/kt_decor_plant_small/kt_decor_plant_small/StaticMeshes/kt_decor_plant_small")
    if plant:
        a = place(plant, P + "shelf_plant", 0, 0, 0)
        h = a.get_actor_bounds(False)[1].z * 2
        if h > 34.0:
            a.set_actor_scale3d(unreal.Vector(34.0 / h, 34.0 / h, 34.0 / h))
        on_shelf(a, "dr", 4)
    allb = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(("book_13_", "book_14_"))]
    b13 = sorted([b for b in allb if b.get_actor_label().startswith("book_13_")], key=lambda b: b.get_name())
    b14 = sorted([b for b in allb if b.get_actor_label().startswith("book_14_")], key=lambda b: b.get_name())
    nb = books_row(b13, "nl", 1) + books_row(b14[:6], "dr", 1, False) + books_row(b14[6:], "dl", 3)
    pot = acts.get("prop_13_desk", [])
    if pot:
        pot[0].modify()
        on_shelf(pot[0], "nr", 1)
    L.append(f"books moved {nb} (expected 17)")

    # ---- balcony outside the east glass (concept3)
    deck_m = flat("M_CEO_Deck", (0.05, 0.05, 0.055), 0.55)
    bx0, bx1, by0, by1 = 1496.0, 1736.0, 960.0, 1330.0
    cube(P + "balc_deck", bx0, bx1, by0, by1, -30.0, 3.0, deck_m)
    for i, (x0, x1, y0, y1) in enumerate(((bx1 - 3, bx1, by0, by1), (bx0, bx1, by0, by0 + 3), (bx0, bx1, by1 - 3, by1))):
        xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
        if x1 - x0 < 10:
            cube(f"{P}balc_glass{i}", xm - 0.6, xm + 0.6, y0, y1, 11.0, 105.0, glass)
            cube(f"{P}balc_rail{i}", xm - 2.0, xm + 2.0, y0, y1, 105.0, 109.0, black)
            cube(f"{P}balc_shoe{i}", xm - 3.0, xm + 3.0, y0, y1, 3.0, 11.0, black)
        else:
            cube(f"{P}balc_glass{i}", x0, x1, ym - 0.6, ym + 0.6, 11.0, 105.0, glass)
            cube(f"{P}balc_rail{i}", x0, x1, ym - 2.0, ym + 2.0, 105.0, 109.0, black)
            cube(f"{P}balc_shoe{i}", x0, x1, ym - 3.0, ym + 3.0, 3.0, 11.0, black)
    arm = ld("/Game/FurnitureHQ/kt_furn_armchair_lounge/StaticMeshes/kt_furn_armchair_lounge")
    if arm:
        for i, (y, yaw) in enumerate(((1060.0, 60.0), (1230.0, 120.0))):
            a = place(arm, f"{P}balc_chair{i}", 1620.0, y, 3.0, yaw)
            for j in range(a.static_mesh_component.get_num_materials()):
                a.static_mesh_component.set_material(j, mats["leather"])
            ground(a, 3.0)
    cube(P + "balc_table", 1650.0, 1696.0, 1122.0, 1168.0, 3.0, 48.0, slab_m)
    place(mesh["vase_black"], P + "balc_vase", 1666.0, 1138.0, 48.0, 0.0, 1.0)
    place(mesh["orb"], P + "balc_orb", 1684.0, 1155.0, 48.0, 0.0, 0.9)
    pl = ld("/Game/FurnitureHQ/kt_furn_planter_floor/kt_furn_planter_floor/StaticMeshes/kt_furn_planter_floor")
    if pl:
        for i, y in enumerate((990.0, 1300.0)):
            ground(place(pl, f"{P}balc_planter{i}", 1700.0, y, 3.0), 3.0)

    # ---- light
    # lights moved up LIGHT_SHIFT on Dec 9 without turning, so the wall washers' aim points move up with them
    for i, y in enumerate((580.0, 805.0, 1010.0, 1153.0, 1296.0)):          # wall washers from the west downlights
        cd, ang, tz = {805.0: (14.0, 34.0, 110.0), 1153.0: (22.0, 30.0, 140.0)}.get(y, (9.0, 36.0, 150.0))
        light(unreal.SpotLight, f"{P}spot_wall{i}", 685.0, y, 293.0 + LIGHT_SHIFT, (WX + 10.0, y, tz + LIGHT_SHIFT), cd, ang)
    light(unreal.SpotLight, P + "spot_desk", dx + 10.0, dy, 312.0 + LIGHT_SHIFT, (dx, dy, 0.0), 10.0, 40.0)
    light(unreal.SpotLight, P + "spot_lounge", 900.0, 830.0, 312.0 + LIGHT_SHIFT, (900.0, 830.0, 0.0), 8.0, 45.0)
    light(unreal.SpotLight, P + "spot_chairs", dx + 140.0, dy, 293.0 + LIGHT_SHIFT, (dx + 140.0, dy, 0.0), 6.0, 45.0)
    for i, (x, y, w) in enumerate(((735.0, 750.0, 400.0), (735.0, 1100.0, 300.0), (1000.0, 1257.0, 400.0),
                                   (1407.0, 1065.0, 300.0), (880.0, 550.0, 300.0), (1330.0, 873.0, 150.0))):
        r = rect_up(f"{P}cove{i}", x, y, 300.0 + LIGHT_SHIFT, w, 10.0)
        if x not in (735.0, 1407.0):          # the north and south coves run along x
            r.set_actor_rotation(unreal.Rotator(0.0, 90.0, 90.0), False)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    L.append("saved")


try:
    run()
except Exception:
    import traceback
    L.append(traceback.format_exc())
unreal.log("MCPCEOO " + " | ".join(L))
