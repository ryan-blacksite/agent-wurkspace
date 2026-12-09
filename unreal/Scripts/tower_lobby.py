"""The ground-floor lobby, built to Kori's lobby concept (references/tower/kori-lobby.png; Ryan, Dec 9: "Match the lobby to
this photo ... Use the photo's warm wood and dark marble tones here, since this lobby should match it").

Run after tower_build.py and tower_elevator.py:
    set LOBBY_FBX_DIR=<folder with SM_lobby_*.fbx from blender/bridget/tower_lobby_props.py>   (to (re)import the props)
    py "Scripts/tower_lobby.py"
Safe to run again: it clears every lobby_* actor first. Everything is labelled lobby_* under Lobby/.

The lobby is floor 1, two storeys tall (tower_levels.py). Street side is -x; the entrance is centred on y -135 and the
view from it runs +x (so +y is on the right). What is where, as in the concept:
- Entrance: two tall glass doors with long brass pulls, standing open, glass sidelights and a transom; a dark mat.
- Straight ahead, 13 m in: a full-height wall of warm wood slats between two black marble columns, WURKSPACE in brass
  letters on the slats, a large thin lit ring hung in front of them, and a cove light along their top.
- The reception desk in front of it: dark veined marble with a warm glow under its plinth, two monitors and white
  orchids in a brass bowl.
- Either side: a grey sofa on a light rug with a glass-and-chrome coffee table (a chrome ball and books on it), and
  tall palms in black planters. A brass figure-of-eight sculpture on a black plinth by the right column.
- Left: the curtain wall, two storeys of glass, with palms outside. Above the left of the slat wall, a glass-fronted
  upper room; above the right, the glass mezzanine with a stone fascia, reached from the stair door by a short bridge.
- Right, under the mezzanine: a warm wood-lined hall running to the back with the locked business-suite doors (Ryan's
  first brief for this floor). The tower's elevator is not on this side: its shaft is fixed in the south-west corner
  by the entrance, all the way up to floor 10, so it stays there, framed in the same wood.
- Floor: polished grey marble in 1.2 m tiles. Ceiling: warm plaster with rows of downlights.
"""
import importlib
import math
import os
import sys

import unreal

sys.path.insert(0, os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "Scripts"))
import tower_levels as TL  # noqa: E402
importlib.reload(TL)

P = "lobby_"
FOLDER = "Lobby"
CUBE, CYL, PLANE, SPHERE = "/Engine/BasicShapes/Cube", "/Engine/BasicShapes/Cylinder", "/Engine/BasicShapes/Plane", "/Engine/BasicShapes/Sphere"
PROPS = "/Game/Lobby/Props"
MATS = "/Game/Materials/Lobby"
SIGNS = "/Game/Signs"
PROP_NAMES = ("SM_lobby_ring", "SM_lobby_sign", "SM_lobby_orchid", "SM_lobby_sculpture")
SOFA = "/Game/FurnitureHQ/kt_furn_sofa_lounge/kt_furn_sofa_lounge/StaticMeshes/kt_furn_sofa_lounge"
CHAIR = "/Game/FurnitureHQ/kt_furn_armchair_lounge/StaticMeshes/kt_furn_armchair_lounge"
RUG = "/Game/FurnitureHQ/kt_furn_rug_office/kt_furn_rug_office/StaticMeshes/kt_furn_rug_office"
MONITOR = "/Game/FurnitureHQ/bsl_floor9/SM_f9_monitor"
PALM = "/Game/Exterior/Props/SM_ext_palm"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"
GLASS = "/Game/Materials/M_Glass"
CHROME = "/Game/Materials/CEO/M_CEO_Chrome"
SOFA_YAW = 0.0              # the sofa mesh's yaw when its seat faces +y (checked in the editor)
MONITOR_YAW = 90.0          # the monitor mesh's yaw when its screen faces +x

Z0 = TL.GROUND + 0.8                   # the lobby floor (floor 1's slab sits 8 mm proud of the plaza)
H = TL.LOBBY_CEIL - Z0                 # ~724: floor to ceiling
MZ = TL.MEZZ - Z0                      # ~379: the mezzanine floor, above the lobby floor
GX, GY = 1494.0, 1344.0                # glass lines
AX = -400.0                            # the entrance's centre line (moved off the stairwell, which sits just inside)
WX = -200.0                            # face of the slat wall
SLAT_Y = (AX - 260.0, AX + 260.0)      # -660..-140
COL_L, COL_R = (SLAT_Y[0] - 180.0, SLAT_Y[0]), (SLAT_Y[1], SLAT_Y[1] + 180.0)
HALL = (COL_R[1], COL_R[1] + 400.0)    # the hall under the mezzanine (y), 40..440
RIGHT_WALL = 705.0                     # the lobby's right side (y) west of the slat wall
STAIR = (-1475.0, -1060.0, 128.0, 338.0)
ENT = (AX - 225.0, AX + 225.0)         # entrance opening (y), doors centred in it (tower_build.py leaves the gap)
DOOR_H = 300.0

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
L = []
touched = []
removed = set()


# ------------------------------------------------------------------ helpers (z above the lobby floor)
def tag(a, label, folder):
    a.set_actor_label(P + label)
    a.set_folder_path(f"{FOLDER}/{folder}")
    a.tags = []
    touched.append(a)
    return a


def box(label, x0, x1, y0, y1, z0, z1, mat, folder):
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    a = ea.spawn_actor_from_object(unreal.load_asset(CUBE), unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, Z0 + (z0 + z1) / 2))
    a.set_actor_scale3d(unreal.Vector((x1 - x0) / 100, (y1 - y0) / 100, (z1 - z0) / 100))
    a.static_mesh_component.set_material(0, mat)
    return tag(a, label, folder)


def cyl(label, x, y, z0, z1, r, mat, folder):
    a = ea.spawn_actor_from_object(unreal.load_asset(CYL), unreal.Vector(x, y, Z0 + (z0 + z1) / 2))
    a.set_actor_scale3d(unreal.Vector(r / 50, r / 50, (z1 - z0) / 100))
    a.static_mesh_component.set_material(0, mat)
    return tag(a, label, folder)


def ball(label, x, y, z, r, mat, folder):
    a = ea.spawn_actor_from_object(unreal.load_asset(SPHERE), unreal.Vector(x, y, Z0 + z))
    a.set_actor_scale3d(unreal.Vector(r / 50, r / 50, r / 50))
    a.static_mesh_component.set_material(0, mat)
    return tag(a, label, folder)


def plane(label, x, y, z, w, h, mat, folder):
    """A floor-facing (up) plane w along x, h along y."""
    a = ea.spawn_actor_from_object(unreal.load_asset(PLANE), unreal.Vector(x, y, Z0 + z))
    a.set_actor_scale3d(unreal.Vector(w / 100, h / 100, 1.0))
    a.static_mesh_component.set_material(0, mat)
    return tag(a, label, folder)


def mesh(path, label, x, y, z, yaw, folder, scale=(1.0, 1.0, 1.0), mats=None):
    a = ea.spawn_actor_from_object(unreal.load_asset(path), unreal.Vector(x, y, Z0 + z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_scale3d(unreal.Vector(*scale) if isinstance(scale, tuple) else unreal.Vector(scale, scale, scale))
    for i, mat in enumerate(mats or []):
        if mat is not None:
            a.static_mesh_component.set_material(i, mat)
    return tag(a, label, folder)


WARM = (255, 204, 156)


def point(label, x, y, z, cd, radius, folder, color=WARM):
    lamp = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, Z0 + z))
    c = lamp.point_light_component
    c.set_editor_property("intensity", cd)
    c.set_editor_property("attenuation_radius", radius)
    c.set_editor_property("light_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255))
    c.set_editor_property("cast_shadows", False)
    return tag(lamp, label, folder)


def spot(label, x, y, z, cd, radius, folder, pitch=-90.0, yaw=0.0, cone=30.0, color=WARM, shadows=False):
    lamp = ea.spawn_actor_from_class(unreal.SpotLight, unreal.Vector(x, y, Z0 + z), unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))
    c = lamp.spot_light_component
    c.set_editor_property("intensity", cd)
    c.set_editor_property("attenuation_radius", radius)
    c.set_editor_property("outer_cone_angle", cone)
    c.set_editor_property("inner_cone_angle", cone * 0.4)
    c.set_editor_property("light_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255))
    c.set_editor_property("cast_shadows", shadows)
    return tag(lamp, label, folder)


def downlight(label, x, y, m, folder, z=None, cd=500.0, radius=1000.0, cone=38.0):
    z = H if z is None else z
    cyl(f"{label}_disc", x, y, z - 1.2, z - 0.4, 7.0, m["disc"], folder)
    spot(f"{label}_light", x, y, z - 3, cd, radius, folder, cone=cone)


# ------------------------------------------------------------------ materials
def flat(name, rgb, rough, metal=0.0, glow=0.0, two_sided=False):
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
    for val, prop_, y in ((rough, MP.MP_ROUGHNESS, 400), (metal, MP.MP_METALLIC, 500)):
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


def tex_mat(name, tex, tiles=(1.0, 1.0), rough=0.4, tint=1.0):
    path = f"{MATS}/{name}"
    m = unreal.load_asset(path) or tools.create_asset(name, MATS, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    uv = mel.create_material_expression(m, unreal.MaterialExpressionTextureCoordinate, -1000, 0)
    uv.set_editor_property("u_tiling", tiles[0])
    uv.set_editor_property("v_tiling", tiles[1])
    s = mel.create_material_expression(m, unreal.MaterialExpressionTextureSample, -700, 0)
    s.set_editor_property("texture", tex)
    mel.connect_material_expressions(uv, "", s, "UVs")
    if tint != 1.0:
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 250)
        k.set_editor_property("r", tint)
        mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -400, 100)
        mel.connect_material_expressions(s, "RGB", mul, "A")
        mel.connect_material_expressions(k, "", mul, "B")
        mel.connect_material_property(mul, "", MP.MP_BASE_COLOR)
    else:
        mel.connect_material_property(s, "RGB", MP.MP_BASE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -250, 550)
    r.set_editor_property("r", rough)
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mel.recompile_material(m)
    unreal.EditorAssetLibrary.save_loaded_asset(m, False)
    return m


def materials():
    m = {"glass": unreal.load_asset(GLASS), "chrome": unreal.load_asset(CHROME),
         "leaf": unreal.load_asset("/Game/Materials/Exterior/M_Ext_Leaf"),
         "bark": unreal.load_asset("/Game/Materials/Exterior/M_Ext_PalmBark"),
         "soil": unreal.load_asset("/Game/Materials/Exterior/M_Ext_Soil")}
    missing = [k for k, v in m.items() if v is None]
    if missing:
        raise RuntimeError(f"materials missing: {missing} (run tower_exterior.py first for the palm ones)")
    m["marble"] = tex_mat("M_Lobby_DarkMarble", texture("marble_dark.png", "T_Lobby_DarkMarble"), (3.0, 1.0), rough=0.12)
    m["marble_col"] = tex_mat("M_Lobby_DarkMarbleColumn", texture("marble_dark.png", "T_Lobby_DarkMarble"), (1.0, 3.0), rough=0.12, tint=1.8)
    span_x, span_y = 2 * GX, 2 * GY
    m["floor"] = tex_mat("M_Lobby_FloorMarble", texture("marble_floor.png", "T_Lobby_FloorMarble"), (span_x / 240, span_y / 240), rough=0.08, tint=0.8)
    wood = texture("wood_grain.png", "T_Lobby_Wood")
    m["slat"] = tex_mat("M_Lobby_WoodSlat", wood, (0.25, 1.0), rough=0.45)
    m["wood"] = tex_mat("M_Lobby_WoodPanel", wood, (6.0, 1.0), rough=0.45, tint=0.85)
    m["rug"] = tex_mat("M_Lobby_Rug", texture("rug.png", "T_Lobby_Rug"), (3.0, 2.0), rough=0.95)
    m["brass"] = flat("M_Lobby_Brass", (0.80, 0.56, 0.28), 0.22, metal=1.0)
    m["black"] = flat("M_Lobby_Black", (0.012, 0.011, 0.011), 0.35)
    m["backing"] = flat("M_Lobby_SlatBacking", (0.02, 0.012, 0.008), 0.8)
    m["fabric"] = flat("M_Lobby_SofaGrey", (0.16, 0.15, 0.14), 0.92)
    m["plaster"] = flat("M_Lobby_Ceiling", (0.52, 0.45, 0.37), 0.85)
    m["stone"] = flat("M_Lobby_StoneFascia", (0.46, 0.44, 0.41), 0.5)
    m["glow"] = flat("M_Lobby_WarmGlow", (1.0, 0.62, 0.30), 0.5, glow=40.0)
    m["glow_soft"] = flat("M_Lobby_WarmGlowSoft", (1.0, 0.66, 0.36), 0.5, glow=12.0)
    m["disc"] = flat("M_Lobby_Downlight", (1.0, 0.86, 0.66), 0.5, glow=30.0)
    m["door"] = flat("M_Lobby_DoorDark", (0.03, 0.026, 0.022), 0.4, metal=0.3)
    m["tinted"] = flat("M_Lobby_GlassTop", (0.02, 0.02, 0.02), 0.05, metal=0.2)
    m["book"] = flat("M_Lobby_BookCream", (0.62, 0.56, 0.46), 0.8)
    m["book2"] = flat("M_Lobby_BookDark", (0.05, 0.05, 0.05), 0.7)
    m["red"] = unreal.load_asset("/Game/Materials/Tower/M_Tower_LED_Red")
    m["leaf2"] = m["leaf"]
    return m


def props(m):
    slot = {"brass": m["brass"], "glow": m["glow"], "leaf": m["leaf"], "stem": m["leaf"], "bloom": None}
    m["bloom"] = flat("M_Lobby_OrchidBloom", (0.92, 0.9, 0.86), 0.6, two_sided=True)
    slot["bloom"] = m["bloom"]
    d = os.environ.get("LOBBY_FBX_DIR")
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
            raise RuntimeError(f"{PROPS}/{name} is missing: run with LOBBY_FBX_DIR set")
        for i, sm_mat in enumerate(sm.static_materials):
            n = str(sm_mat.material_slot_name).lower()
            key = next((k for k in slot if n.startswith(k)), None)
            if key is None:
                raise RuntimeError(f"{name}: no material for slot {n}")
            sm.set_material(i, slot[key])
        unreal.EditorAssetLibrary.save_loaded_asset(sm, False)


# ------------------------------------------------------------------ shell: floor, ceiling, walls
def shell(m):
    f = "Shell"
    plane("floor", 0, 0, 0.4, 2 * GX, 2 * GY, m["floor"], f)
    # warm plaster ceiling over the double-height volume, and the downlights in rows
    box("ceiling", -GX, WX + 60, -GY, RIGHT_WALL, H - 1.5, H - 0.6, m["plaster"], f)
    k = 0
    for x in (-1330.0, -1000.0, -670.0, -380.0):
        for y in (-1200.0, -950.0, -700.0, -100.0, 150.0, 450.0):
            if STAIR[0] - 40 < x < STAIR[1] + 40 and STAIR[2] - 40 < y < STAIR[3] + 40:
                continue
            if -1080 < x < -700 and y < -1100:
                continue
            downlight(f"dl{k}", x, y, m, f)
            k += 1
    # the lobby's right side: wood, full height, from the stairwell to the slat wall
    box("wall_right", -1060.0, WX + 60, RIGHT_WALL, RIGHT_WALL + 12, 0, H, m["wood"], f)
    # the stairwell's outside, clad in wood, with its doorways at the lobby floor and the mezzanine left open
    sx0, sx1, sy0, sy1 = STAIR
    box("stair_clad_s", sx0, sx1, sy0 - 6, sy0, 0, H, m["wood"], f)
    d0, d1 = 182.0, 282.0
    for i, (a, b) in enumerate(((sy0 - 6, d0), (d1, RIGHT_WALL))):
        box(f"stair_clad_e{i}", sx1, sx1 + 6, a, b, 0, H, m["wood"], f)
    for i, (z0, z1) in enumerate(((215.0, MZ), (MZ + 215.0, H))):
        box(f"stair_clad_e_head{i}", sx1, sx1 + 6, d0, d1, z0, z1, m["wood"], f)
    for i, z in enumerate((0.0, MZ)):
        for j, (a, b) in enumerate(((d0 - 4, d0), (d1, d1 + 4))):
            box(f"stair_door{i}_jamb{j}", sx1 + 6, sx1 + 8, a, b, z, z + 219, m["brass"], f)
        box(f"stair_door{i}_head", sx1 + 6, sx1 + 8, d0 - 4, d1 + 4, z + 215, z + 219, m["brass"], f)
    # the elevator: its shaft stays in the south-west corner; the lobby side gets the same wood over the stone band,
    # brass round the doorway
    box("lift_clad_front", -1060.0, -725.0, -1122.5, -1119.5, 322.0, H, m["wood"], f)
    box("lift_clad_e", -725.0, -719.0, -1344.0, -1119.5, 0, H, m["wood"], f)
    box("lift_trim_head", -978.0, -807.0, -1117.0, -1115.0, 238.0, 244.0, m["brass"], f)
    for i, x in enumerate((-978.0, -810.0)):
        box(f"lift_trim_jamb{i}", x, x + 3, -1117.0, -1115.0, 0, 244.0, m["brass"], f)
    downlight("lift_dl", -892.5, -1000.0, m, f, cd=700.0)
    L.append(f"shell: marble floor, ceiling with {k} downlights, wood-clad stairwell and lift")


def entrance(m):
    f = "Entrance"
    x0, x1 = -GX - 4, -GX + 4
    mid = (ENT[0] + ENT[1]) / 2
    d0, d1 = mid - 112, mid + 112
    for y in (ENT[0], d0, d1, ENT[1]):
        box(f"post_{int(y)}", x0, x1, y - 4, y + 4, 0, H + 30, m["black"], f)
    box("head", x0, x1, ENT[0], ENT[1], DOOR_H, DOOR_H + 8, m["black"], f)
    box("transom", x0 + 2, x1 - 2, ENT[0] + 4, ENT[1] - 4, DOOR_H + 8, H + 30, m["glass"], f)
    box("side_s", x0 + 2, x1 - 2, ENT[0] + 4, d0 - 4, 0, DOOR_H, m["glass"], f)
    box("side_n", x0 + 2, x1 - 2, d1 + 4, ENT[1] - 4, 0, DOOR_H, m["glass"], f)
    # the two leaves stand open, swung in against the sidelights' line: glass with a black frame and a long brass pull
    for side, hy, s in (("s", d0 + 4, 1), ("n", d1 - 4, -1)):
        lx0, lx1 = -GX + 4, -GX + 4 + 104
        box(f"leaf_{side}", lx0, lx1, hy + s * 2 - 1.5, hy + s * 2 + 1.5, 2, DOOR_H - 4, m["glass"], f)
        for k, (a, b) in enumerate(((lx0, lx0 + 4), (lx1 - 4, lx1))):
            box(f"leaf_{side}_stile{k}", a, b, hy + s * 2 - 2.5, hy + s * 2 + 2.5, 2, DOOR_H - 4, m["black"], f)
        box(f"leaf_{side}_rail_b", lx0, lx1, hy + s * 2 - 2.5, hy + s * 2 + 2.5, 2, 12, m["black"], f)
        box(f"leaf_{side}_rail_t", lx0, lx1, hy + s * 2 - 2.5, hy + s * 2 + 2.5, DOOR_H - 10, DOOR_H - 4, m["black"], f)
        px = lx1 - 14
        for k, off in enumerate((-7.0, 7.0)):
            y = hy + s * 2 + off
            cyl(f"leaf_{side}_pull{k}", px, y, 50, 240, 1.6, m["brass"], f)
            for j, z in enumerate((60.0, 230.0)):
                box(f"leaf_{side}_pull{k}_stand{j}", px - 1, px + 1, min(y, hy + s * 2), max(y, hy + s * 2), z - 1, z + 1, m["brass"], f)
    box("mat", -GX + 6, -GX + 226, ENT[0] + 30, ENT[1] - 30, 0, 1.0, m["black"], f)
    L.append("entrance: open glass doors with brass pulls")


# ------------------------------------------------------------------ the slat wall, columns, sign and ring
def feature(m):
    f = "Feature"
    y0, y1 = SLAT_Y
    box("slat_backing", WX + 6, WX + 30, y0, y1, 0, H, m["backing"], f)
    pitch, w = 6.5, 4.0
    n = int((y1 - y0) // pitch)
    off = (y1 - y0 - n * pitch) / 2
    for i in range(n):
        y = y0 + off + i * pitch + (pitch - w) / 2
        box(f"slat{i}", WX, WX + 6, y, y + w, 0, H - 4, m["slat"], f)
    box("slat_cove", WX - 2, WX + 30, y0, y1, H - 4, H - 1.5, m["glow_soft"], f)
    for i in range(7):                      # grazing light down the slats from the cove
        y = y0 + 40 + i * (y1 - y0 - 80) / 6
        spot(f"slat_graze{i}", WX - 25, y, H - 12, 450.0, 900.0, f, pitch=-82.0, yaw=0.0, cone=22.0)
    for name, (a, b) in (("col_l", COL_L), ("col_r", COL_R)):
        box(name, WX - 40, WX + 60, a, b, 0, H, m["marble_col"], f)
        for k, z in enumerate((H - 10, MZ - 70)):      # washed from above, so the veins show
            spot(f"{name}_wash{k}", WX - 110, (a + b) / 2, z, 260.0, 700.0, f, pitch=-75.0, cone=20.0)
    # the walls either side of the columns, flush with them: dark marble below the upper glass, open for the hall
    box("wall_left", WX - 10, WX + 60, -GY, COL_L[0], 0, MZ - 60, m["marble_col"], f)
    box("wall_right_front", WX - 10, WX + 60, HALL[1] + 12, RIGHT_WALL, 0, MZ - 60, m["wood"], f)
    # WURKSPACE in brass on the slats, and the ring in front
    mesh(f"{PROPS}/SM_lobby_sign", "sign", WX - 3, AX, 300.0, 90.0, f, scale=0.82)
    spot("sign_light", WX - 160, AX, 470.0, 160.0, 600.0, f, pitch=-40.0, yaw=0.0, cone=28.0)
    rz = 545.0
    mesh(f"{PROPS}/SM_lobby_ring", "ring", -330.0, AX, rz, 0.0, f)
    for i, a in enumerate((0.0, 120.0, 240.0)):

        x = -330.0 + 160.0 * math.cos(math.radians(a))
        y = AX + 160.0 * math.sin(math.radians(a))
        cyl(f"ring_wire{i}", x, y, rz + 2, H, 0.3, m["black"], f)
    for i, a in enumerate((45.0, 135.0, 225.0, 315.0)):

        point(f"ring_glow{i}", -330.0 + 140 * math.cos(math.radians(a)), AX + 140 * math.sin(math.radians(a)), rz - 25, 50.0, 450.0, f)
    L.append(f"feature wall: {n} slats, marble columns, sign, ring")


def desk(m):
    f = "Desk"
    x0, x1 = -575.0, -455.0
    y0, y1 = AX - 300.0, AX + 300.0
    box("desk_plinth", x0 + 14, x1 - 4, y0 + 12, y1 - 12, 0, 12, m["black"], f)
    box("desk_glow", x0 + 13, x0 + 14, y0 + 12, y1 - 12, 1.5, 9, m["glow"], f)
    for side, (a, b) in (("s", (y0 + 12, y0 + 13)), ("n", (y1 - 13, y1 - 12))):
        box(f"desk_glow_{side}", x0 + 14, x1 - 4, a, b, 1.5, 9, m["glow"], f)
    box("desk_body", x0, x1, y0, y1, 12, 104, m["marble"], f)
    box("desk_top", x0 - 3, x1 + 2, y0 - 3, y1 + 3, 104, 110, m["marble"], f)
    box("desk_work", x1, x1 + 30, y0 + 20, y1 - 20, 72, 75, m["black"], f)     # the staff side's lower worktop
    for i, y in enumerate((y0 + 60, (y0 + y1) / 2, y1 - 60)):
        point(f"desk_floor_glow{i}", x0 - 30, y, 6.0, 90.0, 220.0, f, color=(255, 170, 96))
    for i, y in enumerate((AX - 110.0, AX + 10.0)):
        mesh(MONITOR, f"monitor{i}", x1 - 18, y, 110.0, MONITOR_YAW, f)
    mesh(f"{PROPS}/SM_lobby_orchid", "orchid", x0 + 40, AX + 200.0, 110.0, 20.0, f, scale=1.15)
    spot("orchid_light", x0 - 40, AX + 200, H - 6, 600.0, 900.0, f, pitch=-80.0, cone=12.0)
    L.append("desk: dark marble with a glowing plinth, monitors, orchids")


def lounge(m):
    f = "Lounge"
    sofa_mat = [m["fabric"]]
    groups = (("l", -720.0, AX - 600.0, 1), ("r", -720.0, AX + 600.0, -1))   # sofas face the aisle
    for name, cx, sy, face in groups:
        ty = sy + face * 180
        ry = sy + face * 115
        mesh(RUG, f"rug_{name}", cx, ry, 0.6, 0.0, f, scale=(1.55, 1.7, 1.0), mats=[m["rug"]])
        mesh(SOFA, f"sofa_{name}", cx, sy, 0.8, SOFA_YAW + (0.0 if face == 1 else 180.0), f, scale=(1.12, 1.05, 1.0), mats=sofa_mat)
        # coffee table: smoked glass top on a chrome frame
        tx0, tx1, ty0, ty1 = cx - 70, cx + 70, ty - 42, ty + 42
        box(f"table_{name}_top", tx0, tx1, ty0, ty1, 40, 42, m["tinted"], f)
        box(f"table_{name}_shelf", tx0 + 4, tx1 - 4, ty0 + 4, ty1 - 4, 8, 9.5, m["tinted"], f)
        for i, (x, y) in enumerate(((tx0, ty0), (tx1, ty0), (tx0, ty1), (tx1, ty1))):
            box(f"table_{name}_leg{i}", x - 1.2 if x == tx0 else x - 2.4, x + 1.2 if x == tx0 else x, y - 1.2 if y == ty0 else y - 2.4,
                y + 1.2 if y == ty0 else y, 0, 40, m["chrome"], f)
        for i, (y, z0) in enumerate(((ty0, 38.0), (ty1, 38.0), (ty0, 0.8), (ty1, 0.8))):
            box(f"table_{name}_rail{i}", tx0, tx1, y - 1.2, y + 1.2, z0, z0 + 2.4, m["chrome"], f)
        box(f"book_{name}0", cx - 40, cx + 2, ty - 16, ty + 14, 42, 45.5, m["book"], f)
        box(f"book_{name}1", cx - 37, cx - 1, ty - 14, ty + 12, 45.5, 48, m["book2"], f)
        ball(f"ball_{name}", cx + 34, ty, 54.0, 12.0, m["chrome"], f)
    # tall potted palms, black planters, a warm uplight in each
    for i, (x, y, s) in enumerate(((-1180.0, -1180.0, 0.5), (-330.0, AX - 440.0, 0.46), (-320.0, 610.0, 0.48), (-1000.0, 600.0, 0.44))):
        box(f"planter{i}", x - 45, x + 45, y - 45, y + 45, 0, 70, m["black"], f)
        box(f"planter{i}_soil", x - 40, x + 40, y - 40, y + 40, 64, 66, m["soil"], f)
        mesh(PALM, f"palm{i}", x, y, 65.0, 37.0 * i, f, scale=s, mats=[m["bark"], m["leaf"]])
        spot(f"palm{i}_up", x - 30, y, 72.0, 110.0, 700.0, f, pitch=88.0, cone=30.0)
    # the brass sculpture on its plinth, by the right column
    sx, sy = -310.0, 480.0              # right of the hall's mouth, the palm behind it
    box("plinth", sx - 28, sx + 28, sy - 28, sy + 28, 0, 100, m["marble"], f)
    mesh(f"{PROPS}/SM_lobby_sculpture", "sculpture", sx, sy, 100.0, 90.0, f)
    spot("sculpture_light", sx - 120, sy, H - 6, 500.0, 900.0, f, pitch=-70.0, cone=10.0)
    L.append("lounge: sofas on rugs with glass tables, four palms, sculpture")


# ------------------------------------------------------------------ the hall to the suites, under the mezzanine
def hall(m):
    f = "Hall"
    hy0, hy1 = HALL
    top = MZ - 50
    box("hall_wall_l", WX + 60, GX, hy0 - 12, hy0, 0, top, m["wood"], f)
    box("hall_wall_r", WX + 60, GX, hy1, hy1 + 12, 0, top, m["wood"], f)
    box("hall_ceiling", WX - 10, GX, hy0 - 12, hy1 + 12, top, top + 2, m["plaster"], f)
    for i, y in enumerate((hy0 + 3, hy1 - 3)):
        box(f"hall_cove{i}", WX + 60, GX, y - 3, y + 3, top - 6, top - 3, m["glow_soft"], f)
    for i, x in enumerate(range(int(WX) + 150, int(GX), 280)):
        downlight(f"hall_dl{i}", float(x), (hy0 + hy1) / 2, m, f, z=top, cd=500.0, radius=700.0)
    doors = [(200.0, hy0, 1), (750.0, hy0, 1), (1200.0, hy0, 1), (480.0, hy1, -1), (1000.0, hy1, -1)]
    for i, (cx, wy, s) in enumerate(doors):
        face = wy + s * 0.5
        box(f"suite{i}_door", cx - 55, cx + 55, face - s * 3, face + s * 0.5, 0, 260, m["door"], f)
        for k, (a, b, z0, z1) in enumerate(((cx - 59, cx - 55, 0, 264), (cx + 55, cx + 59, 0, 264), (cx - 59, cx + 59, 260, 264))):
            box(f"suite{i}_frame{k}", a, b, face - s * 0.5, face + s * 1.5, z0, z1, m["brass"], f)
        box(f"suite{i}_pull", cx + 38, cx + 41, face + s * 1, face + s * 4, 70, 190, m["brass"], f)
        box(f"suite{i}_plate", cx + 70, cx + 104, face, face + s * 0.8, 150, 162, m["brass"], f)
        box(f"suite{i}_keypad", cx + 82, cx + 92, face, face + s * 1.6, 115, 129, m["black"], f)
        box(f"suite{i}_led", cx + 86, cx + 88, face, face + s * 2.0, 125.5, 127, m["red"], f)
    L.append(f"hall: wood-lined with {len(doors)} locked suite doors")


# ------------------------------------------------------------------ the mezzanine and the upper rooms
def mezzanine(m):
    f = "Mezzanine"
    # one upper floor behind the slat wall's line, its fronts glazed: the mezzanine on the right, a room on the left
    box("mezz_slab", WX + 30, GX, -GY, RIGHT_WALL + 12, MZ - 45, MZ, m["stone"], f)     # behind the slat wall
    for name, (a, b) in (("l", (-GY, COL_L[0])), ("r", (COL_R[1], RIGHT_WALL + 12))):
        box(f"mezz_edge_{name}", WX - 10, WX + 30, a, b, MZ - 45, MZ, m["stone"], f)
    for name, (a, b) in (("r", (COL_R[1], RIGHT_WALL)), ("l", (-GY, COL_L[0]))):
        box(f"fascia_{name}", WX - 14, WX - 10, a, b, MZ - 60, MZ + 2, m["stone"], f)
        box(f"glass_{name}", WX - 9, WX - 7, a, b, MZ + 2, H, m["glass"], f)
        k = max(1, int((b - a) // 140))
        for j in range(k + 1):
            y = a + (b - a) * j / k
            box(f"mullion_{name}{j}", WX - 11, WX - 5, max(a, y - 2.5), min(b, y + 2.5), MZ + 2, H, m["black"], f)
        box(f"rail_{name}", WX - 11, WX - 5, a, b, MZ + 108, MZ + 112, m["black"], f)
    # the bridge from the stair door at mezzanine level, glass-railed
    pad = (-1054.0, -880.0, 150.0, 455.0)
    box("pad", pad[0], pad[1], pad[2], pad[3], MZ - 30, MZ, m["stone"], f)
    box("bridge", pad[1], WX - 10, 305.0, 455.0, MZ - 30, MZ, m["stone"], f)
    for name, (x0, x1, y0, y1) in (("pad_s", (pad[0], pad[1], pad[2], pad[2] + 2)), ("pad_w", (pad[1] - 2, pad[1], pad[2], 305.0)),
                                   ("bridge_s", (pad[1], WX - 10, 305.0, 307.0)), ("bridge_n", (pad[0], WX - 10, 453.0, 455.0))):
        box(f"{name}_glass", x0, x1, y0, y1, MZ, MZ + 108, m["glass"], f)
        box(f"{name}_rail", x0, x1, y0 - 1, y1 + 1, MZ + 106, MZ + 110, m["brass"], f)
    box("bridge_soffit_glow", pad[1], WX - 10, 452.0, 454.0, MZ - 32, MZ - 30, m["glow_soft"], f)
    # behind the glass: warm-lit rooms, a small ring, linear lights, plants and lounge chairs
    for name, cy, cx in (("r", (COL_R[1] + RIGHT_WALL) / 2, WX + 260), ("l", (-GY + COL_L[0]) / 2, WX + 300)):
        mesh(f"{PROPS}/SM_lobby_ring", f"ring_{name}", cx, cy, MZ + 255, 0.0, f, scale=0.32)
        for i in range(2):
            box(f"strip_{name}{i}", WX + 80, WX + 700, cy - 120 + 240 * i - 2, cy - 120 + 240 * i + 2, H - 5, H - 2, m["glow_soft"], f)
        point(f"room_{name}_light", cx, cy, MZ + 230, 50.0, 700.0, f)
        point(f"room_{name}_fill", WX + 600, cy, MZ + 260, 35.0, 700.0, f)
        mesh(CHAIR, f"chair_{name}0", cx + 60, cy - 90, MZ, 200.0, f)
        mesh(CHAIR, f"chair_{name}1", cx + 60, cy + 90, MZ, 160.0, f)
        box(f"planter_{name}", WX + 30, WX + 100, cy - 150 - 35, cy - 150 + 35, MZ, MZ + 60, m["black"], f)
        mesh(SHRUB, f"plant_{name}", WX + 65, cy - 150, MZ + 58, 30.0, f, scale=1.2, mats=[m["leaf"]])
    L.append("mezzanine: glazed fronts with stone fascia, bridge from the stair, lit rooms behind")


def outside(m):
    """Palms beyond the south glass, so the view out on the left is palms and city, as in the concept."""
    f = "Outside"
    for i, (x, y, s) in enumerate(((-1150.0, -1900.0, 1.0), (-450.0, -2150.0, 0.9), (350.0, -1880.0, 1.05), (1100.0, -2100.0, 0.95))):
        mesh(PALM, f"out_palm{i}", x, y, -0.8, 50.0 * i, f, scale=s, mats=[m["bark"], m["leaf"]])
        spot(f"out_palm{i}_up", x - 40, y, 8.0, 600.0, 1500.0, f, pitch=88.0, cone=16.0)


def post(m):
    """The lobby's own exposure: fixed (LOBBY_EV, default 1.0) inside it, so the warm interior reads like the concept
    instead of auto-exposure lifting or sinking it with the view."""
    x0, x1, y0, y1, z0, z1 = -GX, GX, -GY, GY, -20.0, H + 20
    v = ea.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, Z0 + (z0 + z1) / 2))
    o, e = v.get_actor_bounds(False)
    v.set_actor_scale3d(unreal.Vector((x1 - x0) / (2 * e.x), (y1 - y0) / (2 * e.y), (z1 - z0) / (2 * e.z)))
    v.set_editor_property("unbound", False)
    v.set_editor_property("priority", 20.0)
    s = v.settings
    ev = float(os.environ.get("LOBBY_EV", "2.5"))
    s.override_auto_exposure_min_brightness = True
    s.override_auto_exposure_max_brightness = True
    s.auto_exposure_min_brightness = ev
    s.auto_exposure_max_brightness = ev
    s.override_auto_exposure_bias = True
    s.auto_exposure_bias = 0.0
    s.override_white_temp = True
    s.white_temp = 6500.0
    v.settings = s
    tag(v, "post", "Post")
    L.append(f"lobby exposure fixed at {ev}")


# ------------------------------------------------------------------ run
def save():
    pkgs, seen = [], set()
    for a in touched:
        n = a.get_outermost().get_name()
        if n not in seen:
            seen.add(n)
            pkgs.append(a.get_outermost())
    skipped = []
    for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
        n = p.get_name()
        if n in seen:
            continue
        if n in removed or n == "/Game/Maps/Floor1":
            pkgs.append(p)
        else:
            skipped.append(n)
    ok = unreal.EditorLoadingAndSavingUtils.save_packages(pkgs, True)
    L.append(f"saved {len(pkgs)}: {ok}" + (f" | NOT saved (not ours): {len(skipped)}" if skipped else ""))


def run():
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        removed.add(a.get_outermost().get_name())
        ea.destroy_actor(a)
    if gone:
        L.append(f"cleared {len(gone)}")
    m = materials()
    props(m)
    shell(m)
    entrance(m)
    feature(m)
    desk(m)
    lounge(m)
    hall(m)
    mezzanine(m)
    outside(m)
    post(m)
    L.append(f"made {len(touched)} actors")
    save()


try:
    run()
except Exception as e:   # noqa: BLE001 - report into the log the MCP reads
    import traceback
    L.append(f"FAILED: {e} {traceback.format_exc()[-700:]}")
unreal.log("MCPLOBBY " + " | ".join(L))
