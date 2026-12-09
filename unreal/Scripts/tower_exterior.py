"""The tower's outside, built to Kori's exterior concept (references/tower/kori-exterior.png, PR #92). Ryan: "Kori did
the perfect outside look ... Make that exactly!!!"; references/tower/README.md: build it as shown, materials and lighting
included (it takes priority over the no-browns palette for the exterior, so the bronze fins and wood slats stay).

Run after tower_build.py, tower_elevator.py and floor9_build.py:
    set EXT_FBX_DIR=<folder with SM_ext_palm.fbx and SM_ext_shrub.fbx from blender/bridget/tower_exterior_props.py>
    py "Scripts/tower_exterior.py"
Safe to run again: it clears every ext_* actor first. Everything is labelled ext_* and filed under Exterior/. No contract
actor is touched or added. The only thing outside ext_* it changes is the level's sun (see dusk()).

What it builds (street side is -x; heights from tower_levels.py: the ground floor, a two-storey lobby, at z -3800,
floors 2-9 at -(10 - n) * 380, the roof at 380):
- Facade: a black grid over the curtain wall on the street and side faces: a band over every slab edge (floors 2 to 10
  and the roof) and vertical mullions every 2.76 m, standing just proud of the slab edge; the back gets the bands.
- Bronze fins: four tall fins at each street-side corner, ground to above the roof, with a warm glow behind them.
- Base: dark marble pilasters on the ground floor's street face either side of the entrance.
- Canopy: a deep black canopy over the entrance with WURKSPACE in warm white on its fascia, a wood-slat underside and
  two rows of downlights.
- Plaza: wet dark stone pavers in front and along the sides, black planters with leafy plants and a glowing base,
  bollards with lit caps, eleven tall palms each with an uplight.
- Street: wet asphalt along the front with lane dashes, a kerb and a zebra crossing.
- Warm floors: floors 2 to 8 (empty shells) get warm ceiling strips, a few warm lights, desks with chairs and plants
  along the glass, so the tower reads lit and lived-in like the concept.
- City: background towers with lit window grids.
- Dusk: the sun just under the horizon for Kori's blue-hour sky. The level's sun was pitch -32, yaw 128, 5.5 lux before
  this; set EXT_DUSK=0 to put it back. A post-process volume over the street and plaza fixes the exposure there.
"""
import importlib
import os
import random
import sys

import unreal

sys.path.insert(0, os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "Scripts"))
import tower_levels as TL  # noqa: E402
importlib.reload(TL)

STOREY = TL.STOREY
FOLDER = "Exterior"
P = "ext_"
CUBE, CYL, PLANE = "/Engine/BasicShapes/Cube", "/Engine/BasicShapes/Cylinder", "/Engine/BasicShapes/Plane"
PROPS = "/Game/Exterior/Props"
MATS = "/Game/Materials/Exterior"
SIGNS = "/Game/Signs"
X0, X1, Y0, Y1 = -1530.0, 1530.0, -1380.0, 1380.0      # slab edge
GX, GY = 1494.0, 1344.0                                 # glass line
G = TL.GROUND                                           # ground (floor 1)
ROOF = TL.ROOF
TOP = ROOF + 45.0                                       # top of the roof band
PITCH = 276.0                                           # mullion spacing
ENT_Y = (-625.0, -175.0)                                # the ground floor's entrance opening (tower_build.py)
# canopy: Ryan, Dec 9: "too close to the ground", moved up one storey so it meets the floor-2 slab line
CAN = dict(x0=-2080.0, y0=-1080.0, y1=1620.0, z0=G + 340.0 + STOREY, z1=G + 462.0 + STOREY)
STREET_X = (-4900.0, -3330.0)
SUN_BEFORE = (-32.0, 128.0, 5.5)                        # pitch, yaw, lux before the dusk change

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
L = []
touched = []
removed = set()
random.seed(11)


def zf(n):
    return TL.zf(n)


# ------------------------------------------------------------------ helpers (world z)
def tag(a, label, folder):
    a.set_actor_label(P + label)
    a.set_folder_path(f"{FOLDER}/{folder}")
    a.tags = []
    touched.append(a)
    return a


def box(label, x0, x1, y0, y1, z0, z1, mat, folder):
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    a = ea.spawn_actor_from_object(unreal.load_asset(CUBE), unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    a.set_actor_scale3d(unreal.Vector((x1 - x0) / 100, (y1 - y0) / 100, (z1 - z0) / 100))
    a.static_mesh_component.set_material(0, mat)
    return tag(a, label, folder)


def cyl(label, x, y, z0, z1, r, mat, folder):
    a = ea.spawn_actor_from_object(unreal.load_asset(CYL), unreal.Vector(x, y, (z0 + z1) / 2))
    a.set_actor_scale3d(unreal.Vector(r / 50, r / 50, (z1 - z0) / 100))
    a.static_mesh_component.set_material(0, mat)
    return tag(a, label, folder)


def plane(label, center, normal, xaxis, w, h, mat, folder):
    a = ea.spawn_actor_from_object(unreal.load_asset(PLANE), center, unreal.MathLibrary.make_rot_from_zx(normal, xaxis))
    a.set_actor_scale3d(unreal.Vector(w / 100, h / 100, 1.0))
    a.static_mesh_component.set_material(0, mat)
    return tag(a, label, folder)


def point(label, x, y, z, cd, radius, folder, color=(255, 196, 140)):
    lamp = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = lamp.point_light_component
    c.set_editor_property("intensity", cd)
    c.set_editor_property("attenuation_radius", radius)
    c.set_editor_property("light_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255))
    c.set_editor_property("cast_shadows", False)
    return tag(lamp, label, folder)


def spot_up(label, x, y, z, cd, radius, folder, cone=24.0, color=(255, 200, 140)):
    lamp = ea.spawn_actor_from_class(unreal.SpotLight, unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=90.0, yaw=0.0))
    c = lamp.spot_light_component
    c.set_editor_property("intensity", cd)
    c.set_editor_property("attenuation_radius", radius)
    c.set_editor_property("outer_cone_angle", cone)
    c.set_editor_property("inner_cone_angle", cone * 0.5)
    c.set_editor_property("light_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255))
    c.set_editor_property("cast_shadows", False)
    return tag(lamp, label, folder)


def mesh(path, label, x, y, z, yaw, folder, scale=1.0, mats=None):
    a = ea.spawn_actor_from_object(unreal.load_asset(path), unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_scale3d(unreal.Vector(scale, scale, scale))
    for i, mat in enumerate(mats or []):
        a.static_mesh_component.set_material(i, mat)
    return tag(a, label, folder)


# ------------------------------------------------------------------ materials
def flat(name, rgb, rough, metal=0.0, glow=0.0, two_sided=False, spec=None):
    path = f"{MATS}/{name}"
    m = unreal.load_asset(path) or tools.create_asset(name, MATS, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    m.set_editor_property("two_sided", two_sided)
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
    vals = [(rough, MP.MP_ROUGHNESS, 400), (metal, MP.MP_METALLIC, 500)]
    if spec is not None:
        vals.append((spec, MP.MP_SPECULAR, 600))
    for val, prop_, y in vals:
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -250, y)
        k.set_editor_property("r", val)
        mel.connect_material_property(k, "", prop_)
    mel.recompile_material(m)
    unreal.EditorAssetLibrary.save_loaded_asset(m, False)
    return m


def texture(png, tname):
    t = unreal.AssetImportTask()
    project = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
    t.filename = os.path.join(project, "SourceArt", "Signs", png)
    t.destination_path, t.destination_name = SIGNS, tname
    t.automated, t.replace_existing, t.save = True, True, True
    tools.import_asset_tasks([t])
    tex = unreal.load_asset(f"{SIGNS}/{tname}")
    tex.set_editor_property("srgb", True)
    unreal.EditorAssetLibrary.save_loaded_asset(tex)
    return tex


def tex_mat(name, tex, tiles=(1.0, 1.0), rough=0.4, glow=0.0, glow_pow=None):
    """A material from a texture repeated tiles[0] x tiles[1] times; glow > 0 makes it emissive (glow_pow keeps only
    the brightest pixels glowing)."""
    path = f"{MATS}/{name}"
    m = unreal.load_asset(path) or tools.create_asset(name, MATS, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    uv = mel.create_material_expression(m, unreal.MaterialExpressionTextureCoordinate, -1000, 0)
    uv.set_editor_property("u_tiling", tiles[0])
    uv.set_editor_property("v_tiling", tiles[1])
    s = mel.create_material_expression(m, unreal.MaterialExpressionTextureSample, -700, 0)
    s.set_editor_property("texture", tex)
    mel.connect_material_expressions(uv, "", s, "UVs")
    mel.connect_material_property(s, "RGB", MP.MP_BASE_COLOR)
    if glow:
        src = s
        if glow_pow:
            p = mel.create_material_expression(m, unreal.MaterialExpressionPower, -450, 250)
            e = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 300)
            e.set_editor_property("r", glow_pow)
            mel.connect_material_expressions(s, "RGB", p, "Base")
            mel.connect_material_expressions(e, "", p, "Exp")
            src = p
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -450, 400)
        k.set_editor_property("r", glow)
        mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -250, 300)
        mel.connect_material_expressions(src, "RGB" if src is s else "", mul, "A")
        mel.connect_material_expressions(k, "", mul, "B")
        mel.connect_material_property(mul, "", MP.MP_EMISSIVE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -250, 550)
    r.set_editor_property("r", rough)
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mel.recompile_material(m)
    unreal.EditorAssetLibrary.save_loaded_asset(m, False)
    return m


PLAZA = (-3330.0, X0, -3400.0, 3400.0)


def materials():
    m = {"glow": unreal.load_asset("/Game/Materials/Tower/M_Tower_Downlight"),
         "white": unreal.load_asset("/Game/Materials/Floor9/M_F9_DeskWhite")}
    if None in m.values():
        raise RuntimeError("tower / floor-9 materials missing: run tower_build.py and floor9_build.py first")
    m["black"] = flat("M_Ext_Black", (0.012, 0.012, 0.013), 0.35)
    m["marble"] = flat("M_Ext_BlackMarble", (0.02, 0.02, 0.022), 0.12)
    m["bronze"] = flat("M_Ext_Bronze", (0.62, 0.42, 0.24), 0.3, metal=1.0)
    m["fin_glow"] = flat("M_Ext_FinGlow", (1.0, 0.7, 0.42), 0.5, glow=6.0)
    m["warm_strip"] = flat("M_Ext_WarmStrip", (1.0, 0.6, 0.28), 0.5, glow=14.0)
    m["warm_disc"] = flat("M_Ext_WarmDownlight", (1.0, 0.85, 0.65), 0.5, glow=14.0)
    m["cap"] = flat("M_Ext_BollardCap", (1.0, 0.82, 0.58), 0.5, glow=8.0)
    m["asphalt"] = flat("M_Ext_WetAsphalt", (0.022, 0.022, 0.024), 0.08, spec=0.6)
    m["kerb"] = flat("M_Ext_Kerb", (0.28, 0.28, 0.28), 0.5)
    m["paint"] = flat("M_Ext_RoadPaint", (0.75, 0.75, 0.72), 0.3)
    m["soil"] = flat("M_Ext_Soil", (0.03, 0.025, 0.02), 0.95)
    m["bark"] = flat("M_Ext_PalmBark", (0.36, 0.33, 0.28), 0.9)
    m["leaf"] = flat("M_Ext_Leaf", (0.035, 0.11, 0.03), 0.55, two_sided=True)
    x0, x1, y0, y1 = PLAZA
    m["pavers"] = tex_mat("M_Ext_Pavers", texture("plaza_pavers.png", "T_Ext_Pavers"), ((x1 - x0) / 480, (y1 - y0) / 480), rough=0.07)
    m["side_pavers"] = tex_mat("M_Ext_PaversSide", texture("plaza_pavers.png", "T_Ext_Pavers"), (3060 / 480, 2020 / 480), rough=0.07)
    m["slats"] = tex_mat("M_Ext_CanopySlats", texture("canopy_slats.png", "T_Ext_CanopySlats"),
                         ((CAN["y1"] - CAN["y0"]) / 96, 1.0), rough=0.6)
    m["sign"] = tex_mat("M_Sign_Wurkspace", texture("wurkspace.png", "T_Sign_Wurkspace"), glow=4.0, glow_pow=3.0, rough=0.4)
    win = texture("city_windows.png", "T_Ext_CityWindows")
    m["city_tall"] = tex_mat("M_Ext_CityTall", win, (2.5, 4.0), rough=0.2, glow=0.45)
    m["city_wide"] = tex_mat("M_Ext_CityWide", win, (4.0, 2.0), rough=0.2, glow=0.45)
    return m


PROP_NAMES = ("SM_ext_palm", "SM_ext_shrub")


def meshes(m):
    slot = {"bark": m["bark"], "leaf": m["leaf"]}
    d = os.environ.get("EXT_FBX_DIR")
    for name in PROP_NAMES:
        if d:
            t = unreal.AssetImportTask()
            t.filename, t.destination_path, t.destination_name = os.path.join(d, name + ".fbx"), PROPS, name
            t.automated, t.replace_existing, t.save = True, True, False
            o = unreal.FbxImportUI()
            o.import_materials = o.import_textures = False
            o.static_mesh_import_data.combine_meshes = True
            o.static_mesh_import_data.auto_generate_collision = False
            t.options = o
            tools.import_asset_tasks([t])
        sm = unreal.load_asset(f"{PROPS}/{name}")
        if sm is None:
            raise RuntimeError(f"{PROPS}/{name} is missing: run with EXT_FBX_DIR set")
        for i, sm_mat in enumerate(sm.static_materials):
            n = str(sm_mat.material_slot_name).lower()
            key = next((k for k in slot if n.startswith(k)), None)
            if key is None:
                raise RuntimeError(f"{name}: no material for slot {n}")
            sm.set_material(i, slot[key])
        unreal.EditorAssetLibrary.save_loaded_asset(sm, False)


# ------------------------------------------------------------------ facade
def facade(m):
    f = "Facade"
    b = m["black"]
    D = 14.0                                    # how far the grid stands out from the slab edge
    levels = [zf(n) for n in range(2, 11)]
    for i, z in enumerate(levels):              # slab-edge bands, wrapped round all four faces
        z0, z1 = z - 42, z + 6
        box(f"band{i}_front", X0 - D, X0, Y0 - D, Y1 + D, z0, z1, b, f)
        box(f"band{i}_back", X1, X1 + D, Y0 - D, Y1 + D, z0, z1, b, f)
        box(f"band{i}_s", X0, X1, Y0 - D, Y0, z0, z1, b, f)
        box(f"band{i}_n", X0, X1, Y1, Y1 + D, z0, z1, b, f)
    box("roof_band_front", X0 - D, X0, Y0 - D, Y1 + D, ROOF - 40, TOP, b, f)
    box("roof_band_back", X1, X1 + D, Y0 - D, Y1 + D, ROOF - 40, TOP, b, f)
    box("roof_band_s", X0, X1, Y0 - D, Y0, ROOF - 40, TOP, b, f)
    box("roof_band_n", X0, X1, Y1, Y1 + D, ROOF - 40, TOP, b, f)
    z0 = zf(2) - 42
    n = int(round((Y1 - Y0) / PITCH))
    for k in range(n + 1):                      # verticals on the street face and the two sides
        y = Y0 + (Y1 - Y0) * k / n
        box(f"mullion_front{k}", X0 - D, X0, y - 6, y + 6, z0, TOP, b, f)
        x = X0 + (X1 - X0) * k / n
        box(f"mullion_s{k}", x - 6, x + 6, Y0 - D, Y0, z0, TOP, b, f)
        box(f"mullion_n{k}", x - 6, x + 6, Y1, Y1 + D, z0, TOP, b, f)
    L.append(f"facade: {len(levels) + 1} bands, {3 * (n + 1)} mullions")


def fins(m):
    """Four bronze fins at each street-side corner, ground to above the roof, a warm glow strip between each pair."""
    f = "Fins"
    for side, (ya, step) in (("s", (Y0 - 8, 1)), ("n", (Y1 + 8, -1))):
        for k in range(4):
            y = ya + step * k * 17
            box(f"fin_{side}{k}", X0 - 62, X0 - 14, y - 3, y + 3, G, TOP + 70, m["bronze"], f)
            if k < 3:
                box(f"fin_{side}{k}_glow", X0 - 22, X0 - 18, y + step * 4, y + step * 13, G, TOP + 70, m["fin_glow"], f)
        point(f"fin_{side}_wash_low", X0 - 80, ya + step * 25, G + 250, 30.0, 700.0, f)
    L.append("fins: 4 bronze fins at each street corner")


def base(m):
    f = "Base"
    z0, z1 = G, zf(2) - 42
    for i, y in enumerate((Y0 + 40, -1000.0, ENT_Y[0] - 40, ENT_Y[1] + 40, 520.0, Y1 - 40)):
        box(f"pilaster{i}", X0 - 30, X0 + 6, y - 28, y + 28, z0, z1, m["marble"], f)
        box(f"pilaster{i}_light", X0 - 31, X0 - 30, y - 3, y + 3, z0 + 20, z0 + 160, m["fin_glow"], f)


def canopy(m):
    f = "Canopy"
    x0, y0, y1, z0, z1 = CAN["x0"], CAN["y0"], CAN["y1"], CAN["z0"], CAN["z1"]
    box("canopy_body", x0, X0 - 14, y0, y1, z0 + 6, z1, m["black"], f)
    plane("canopy_slats", unreal.Vector((x0 + X0) / 2 + 6, (y0 + y1) / 2, z0 + 5.5), unreal.Vector(0, 0, -1),
          unreal.Vector(0, 1, 0), y1 - y0 - 24, X0 - x0 - 30, m["slats"], f)
    box("canopy_rim_front", x0, x0 + 12, y0, y1, z0, z1, m["black"], f)
    box("canopy_rim_s", x0, X0 - 14, y0, y0 + 12, z0, z1, m["black"], f)
    box("canopy_rim_n", x0, X0 - 14, y1 - 12, y1, z0, z1, m["black"], f)
    sign_y = (y0 + y1) / 2
    plane("canopy_sign", unreal.Vector(x0 - 0.6, sign_y, (z0 + z1) / 2), unreal.Vector(-1, 0, 0), unreal.Vector(0, 1, 0),
          1500.0, 120.0, m["sign"], f)
    k = 0
    for x in (x0 + 140, x0 + 380):
        for y in [y0 + 120 + i * 300 for i in range(int((y1 - y0 - 240) // 300) + 1)]:
            cyl(f"canopy_dl{k}", x, y, z0 + 3, z0 + 5, 7.0, m["warm_disc"], f)
            if k % 2 == 0:
                point(f"canopy_dl{k}_light", x, y, z0 - 30, 60.0, 650.0, f)
            k += 1
    L.append(f"canopy: {int(X0 - x0)} cm deep, {int(y1 - y0)} cm wide, WURKSPACE sign, {k} downlights")


# ------------------------------------------------------------------ plaza, street, planting
def plaza(m):
    f = "Plaza"
    x0, x1, y0, y1 = PLAZA
    plane("plaza_front", unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, G + 1.5), unreal.Vector(0, 0, 1), unreal.Vector(1, 0, 0),
          x1 - x0, y1 - y0, m["pavers"], f)
    for s, (a, b) in (("s", (y0, Y0)), ("n", (Y1, y1))):
        plane(f"plaza_{s}", unreal.Vector(0, (a + b) / 2, G + 1.5), unreal.Vector(0, 0, 1), unreal.Vector(1, 0, 0),
              X1 - X0, b - a, m["side_pavers"], f)
    # the street: wet asphalt, kerb, centre dashes, a zebra crossing on the left
    sx0, sx1 = STREET_X
    box("street", sx0, sx1, -30000, 30000, G - 2, G + 0.5, m["asphalt"], f)
    box("kerb", sx1, sx1 + 22, -30000, 30000, G - 2, G + 14, m["kerb"], f)
    box("kerb_far", sx0 - 22, sx0, -30000, 30000, G - 2, G + 14, m["kerb"], f)
    box("sidewalk_far", sx0 - 600, sx0 - 22, -30000, 30000, G - 2, G + 12, m["kerb"], f)
    mid = (sx0 + sx1) / 2
    for i, y in enumerate(range(-12000, 12000, 900)):
        if -3300 < y < -2500:
            continue
        box(f"dash{i}", mid - 7, mid + 7, y, y + 400, G + 0.5, G + 0.8, m["paint"], f)
    for i, x in enumerate(range(int(sx0) + 60, int(sx1) - 40, 100)):
        box(f"zebra{i}", x, x + 50, -3250, -2850, G + 0.5, G + 0.8, m["paint"], f)
    L.append("plaza: pavers front and sides; street with kerbs, dashes and a crossing")


def planters(m):
    f = "Planters"
    spots = [(-1740.0, -800.0, 260.0, 90.0),        # (centre x, centre y, length along y, depth along x) (-1740.0, 760.0, 260.0, 90.0), (-2330.0, -1320.0, 420.0, 100.0),
             (-2330.0, 1500.0, 420.0, 100.0), (-3050.0, -1900.0, 380.0, 100.0), (-3050.0, 2050.0, 380.0, 100.0),
             (-1200.0, -1650.0, 100.0, 380.0), (-1200.0, 1650.0, 100.0, 380.0)]
    n = 0
    for i, (cx, cy, w, d) in enumerate(spots):
        lx, ly = d, w                               # w runs along y, d along x
        box(f"planter{i}", cx - lx / 2, cx + lx / 2, cy - ly / 2, cy + ly / 2, G, G + 58, m["black"], f)
        box(f"planter{i}_soil", cx - lx / 2 + 6, cx + lx / 2 - 6, cy - ly / 2 + 6, cy + ly / 2 - 6, G + 50, G + 55, m["soil"], f)
        box(f"planter{i}_glow", cx - lx / 2 - 1, cx + lx / 2 + 1, cy - ly / 2 - 1, cy + ly / 2 + 1, G + 2, G + 5, m["fin_glow"], f)
        k = max(2, int(max(lx, ly) // 85))
        for j in range(k):
            t = (j + 0.5) / k
            px = cx - lx / 2 + lx * t if lx > ly else cx + random.uniform(-10, 10)
            py = cy - ly / 2 + ly * t if ly >= lx else cy + random.uniform(-10, 10)
            mesh(f"{PROPS}/SM_ext_shrub", f"planter{i}_plant{j}", px, py, G + 52, random.uniform(0, 360), f,
                 scale=random.uniform(1.3, 1.7))
            n += 1
        spot_up(f"planter{i}_up", cx, cy, G + 60, 20.0, 400.0, f, cone=40.0)
    L.append(f"planters: {len(spots)} with {n} plants")


def palms(m):
    f = "Palms"
    spots = [(-3180.0, -2600.0), (-2750.0, -3050.0), (-2300.0, -2650.0), (-1850.0, -3150.0), (-1300.0, -2350.0),
             (-3180.0, 2700.0), (-2650.0, 2350.0), (-2150.0, 2950.0), (-1650.0, 2450.0), (-1000.0, 2900.0),
             (-3180.0, -1500.0)]
    for i, (x, y) in enumerate(spots):
        s = random.uniform(0.95, 1.18)
        mesh(f"{PROPS}/SM_ext_palm", f"palm{i}", x, y, G, random.uniform(0, 360), f, scale=s)
        cyl(f"palm{i}_grate", x, y, G + 1.5, G + 2.5, 70.0, m["black"], f)
        spot_up(f"palm{i}_up", x - 45, y, G + 8, 600.0, 1500.0, f, cone=16.0)
    L.append(f"palms: {len(spots)} with uplights")


def bollards(m):
    f = "Bollards"
    n = 0
    for y in range(-3200, 3300, 560):
        if ENT_Y[0] - 200 < y < ENT_Y[1] + 200:
            continue
        cyl(f"bollard{n}", -3240, y, G, G + 88, 8.0, m["black"], f)
        cyl(f"bollard{n}_cap", -3240, y, G + 76, G + 86, 8.4, m["cap"], f)
        n += 1
    L.append(f"bollards: {n}")


# ------------------------------------------------------------------ warm floors and the city
def warm_floors(m):
    """Floors 2 to 8 are empty shells: give them the warm-lit, planted, furnished look the concept shows through the
    glass (ceiling strips, desks with chairs, plants along the street and south glass)."""
    planter = next((a for a in ea.get_all_level_actors() if "kt.furn.planter.floor" in a.get_actor_label()
                    and isinstance(a, unreal.StaticMeshActor) and not a.get_actor_label().startswith(("tower_", "f9_", P))), None)
    if planter is None:
        raise RuntimeError("no floor-10 planter to copy")
    pm = planter.static_mesh_component.static_mesh
    pmats = list(planter.static_mesh_component.get_materials())
    desk, chair = f"/Game/FurnitureHQ/bsl_floor9/SM_f9_desk_white", f"/Game/FurnitureHQ/bsl_floor9/SM_f9_task_chair"
    if not (unreal.load_asset(desk) and unreal.load_asset(chair)):
        raise RuntimeError("floor-9 desk/chair meshes missing: run floor9_build.py first")
    ceil = TL.CEIL
    for fl in range(2, 9):
        f = f"WarmFloors/Floor{fl}"
        z = zf(fl)
        for i, x in enumerate((-1300.0, -900.0, -500.0, -100.0, 300.0)):
            box(f"f{fl}_strip{i}", x - 3, x + 3, -1250, 1250, z + ceil - 4, z + ceil - 1, m["warm_strip"], f)
        for i, y in enumerate((-1150.0, 1150.0)):
            box(f"f{fl}_strip_side{i}", -1300, 1300, y - 3, y + 3, z + ceil - 4, z + ceil - 1, m["warm_strip"], f)
        for i, (x, y) in enumerate([(-1150.0, -700.0), (-1150.0, 700.0), (-500.0, 0.0), (200.0, -900.0)]):
            point(f"f{fl}_light{i}", x, y, z + ceil - 60, 45.0, 1100.0, f, color=(255, 168, 96))
        for i, y in enumerate((-1180.0, -880.0, -580.0, 580.0, 880.0, 1180.0)):
            a = ea.spawn_actor_from_object(pm, unreal.Vector(-1430, y, z), unreal.Rotator(0, 0, 0))
            a.set_actor_scale3d(planter.get_actor_scale3d())
            for j, mat in enumerate(pmats):
                a.static_mesh_component.set_material(j, mat)
            tag(a, f"f{fl}_plant{i}", f)
        for i, x in enumerate((-1100.0, -600.0, -100.0, 400.0, 900.0)):
            a = ea.spawn_actor_from_object(pm, unreal.Vector(x, -1290, z), unreal.Rotator(0, 0, 0))
            a.set_actor_scale3d(planter.get_actor_scale3d())
            for j, mat in enumerate(pmats):
                a.static_mesh_component.set_material(j, mat)
            tag(a, f"f{fl}_plant_s{i}", f)
        for r, x in enumerate((-1150.0, -750.0)):
            for i, y in enumerate((-900.0, -620.0, 620.0, 900.0)):
                mesh(desk, f"f{fl}_desk{r}_{i}", x, y, z, 0.0, f)
                mesh(chair, f"f{fl}_chair{r}_{i}", x - 60, y, z, 0.0, f)
    L.append("warm floors 2-8: ceiling strips, 4 lights, 11 plants, 8 desks each")


def city(m):
    f = "City"
    towers = [(-3000.0, -12500.0, 3000.0, 3000.0, 12000.0, "tall"), (9000.0, -11000.0, 3200.0, 3000.0, 9500.0, "tall"),
              (16000.0, -6500.0, 2600.0, 2600.0, 7200.0, "wide"), (11000.0, 9500.0, 3000.0, 3000.0, 13500.0, "tall"),
              (19000.0, 5000.0, 2600.0, 2600.0, 8600.0, "tall"), (2500.0, 9800.0, 4800.0, 3000.0, 5600.0, "wide"),
              (24000.0, -1500.0, 3600.0, 3000.0, 6000.0, "wide")]
    for i, (x, y, w, d, h, kind) in enumerate(towers):
        box(f"tower{i}", x - w / 2, x + w / 2, y - d / 2, y + d / 2, G, G + h, m[f"city_{kind}"], f)
        box(f"tower{i}_crown", x - w / 2 - 10, x + w / 2 + 10, y - d / 2 - 10, y + d / 2 + 10, G + h, G + h + 60, m["black"], f)
    L.append(f"city: {len(towers)} background towers")


def dusk():
    sun = next((a for a in ea.get_all_level_actors() if isinstance(a, unreal.DirectionalLight)), None)
    if sun is None:
        L.append("no sun found")
        return
    c = sun.light_component
    if os.environ.get("EXT_DUSK", "1") == "0":
        sun.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=SUN_BEFORE[0], yaw=SUN_BEFORE[1]), False)
        c.set_editor_property("intensity", SUN_BEFORE[2])
        L.append("sun restored to day")
    else:
        sun.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=float(os.environ.get("EXT_SUN_PITCH", "-12")),
                                              yaw=float(os.environ.get("EXT_SUN_YAW", "12"))), False)
        c.set_editor_property("intensity", float(os.environ.get("EXT_SUN_LUX", "2.2")))
        r = sun.get_actor_rotation()
        L.append(f"sun set for dusk: pitch {r.pitch:.1f} yaw {r.yaw:.1f} intensity {c.get_editor_property('intensity')}")
    touched.append(sun)


def street_exposure():
    """A post-process volume over the street and plaza only (not the tower) that fixes the exposure for the dusk view,
    so the lit floors, signs and uplights read against the evening instead of auto-exposure lifting the night to day.
    Interiors keep the level's own exposure."""
    x0, x1, y0, y1, z0, z1 = -14000.0, X0 - 20, -14000.0, 14000.0, G - 400, G + 9000
    v = ea.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    o, e = v.get_actor_bounds(False)
    v.set_actor_scale3d(unreal.Vector((x1 - x0) / (2 * e.x), (y1 - y0) / (2 * e.y), (z1 - z0) / (2 * e.z)))
    v.set_editor_property("unbound", False)
    v.set_editor_property("priority", 10.0)
    s = v.settings
    ev = float(os.environ.get("EXT_EV", "1.0"))
    s.override_auto_exposure_min_brightness = True
    s.override_auto_exposure_max_brightness = True
    s.auto_exposure_min_brightness = ev
    s.auto_exposure_max_brightness = ev
    s.override_auto_exposure_bias = True
    s.auto_exposure_bias = 0.0
    s.override_white_temp = True          # the level's grade sets 5200 K, which cools the evening's warm lights
    s.white_temp = 6500.0
    v.settings = s
    tag(v, "street_exposure", "Plaza")
    L.append(f"street exposure fixed at {ev}")


# ------------------------------------------------------------------ run
def save():
    pkgs, seen = [], set()
    for a in touched:
        try:
            p = a.get_outermost()
        except Exception:   # noqa: BLE001 - destroyed since
            continue
        if p.get_name() not in seen:
            seen.add(p.get_name())
            pkgs.append(p)
    skipped = []
    for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
        n = p.get_name()
        if n in seen:
            continue
        if n in removed or n == "/Game/Maps/Floor1" or "/__ExternalObjects__/Maps/Floor1/" in n:
            pkgs.append(p)
        else:
            skipped.append(n)
    ok = unreal.EditorLoadingAndSavingUtils.save_packages(pkgs, True)
    L.append(f"saved {len(pkgs)}: {ok}" + (f" | NOT saved (not ours): {len(skipped)}" if skipped else ""))


def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        removed.add(a.get_outermost().get_name())
        ea.destroy_actor(a)
    if gone:
        L.append(f"cleared {len(gone)}")
    m = materials()
    meshes(m)
    facade(m)
    fins(m)
    base(m)
    canopy(m)
    plaza(m)
    planters(m)
    palms(m)
    bollards(m)
    warm_floors(m)
    city(m)
    dusk()
    street_exposure()
    L.append(f"made {len(touched)} actors")
    save()


try:
    run()
except Exception as e:   # noqa: BLE001 - report into the log the MCP reads
    import traceback
    L.append(f"FAILED: {e} {traceback.format_exc()[-800:]}")
unreal.log("MCPEXT " + " | ".join(L))
