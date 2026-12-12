"""Floor 8 amenity floor: coffee shop, open lounges, ping pong and phone booths.

Second pass (Dec 12, Bridget's #174 cleanup list): fills the floor toward the reference photos with a commons
(communal oak tables, pendants, whiteboards, planter trough), a centre lounge, a window work bar, a library with
black shelving and reading groups, and two more booths. No browns: walnut is now black metal, velvet is charcoal,
and the planter pots are black.

Run in the live editor after f89_bones.py, tower_build.py and tower_elevator.py:
    py "Scripts/floor8_build.py"

Safe to run again: it clears every f8x_* actor first. It never saves the level.
Floor 8 walking surface is z -760, normal ceiling z -415; under the atrium the
ceiling is z -110. World plan: top -x, left +y, right -y, bottom +x.
"""
import math
import os
import sys
import traceback

import unreal

sys.path.insert(0, os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "Scripts"))
import tower_levels as TL

Z = TL.zf(8)
CEIL = TL.CEIL
FOLDER = "Floor8"
P = "f8x_"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
PLANE = "/Engine/BasicShapes/Plane"
PROPS = "/Game/FurnitureHQ/bsl_floor9"
KT = {
    "ceo_sofa": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_sofa",
    "ceo_chair": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_lounge_chair",
    "ceo_round": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_round_table",
    # the /Game/Furniture copy has separate pot / soil / plant slots, so the pot can be black instead of terracotta
    "planter": "/Game/Furniture/kt_furn_planter_floor/kt_furn_planter_floor/StaticMeshes/kt_furn_planter_floor",
    "plant_small": "/Game/Furniture/kt_decor_plant_small/kt_decor_plant_small/StaticMeshes/kt_decor_plant_small",
}
POT_SLOTS = {"terra": "frame", "walnut": "frame", "ceramic": "white"}   # plant_green keeps its own foliage
MATERIAL_PATHS = {
    "oak": "/Game/Materials/CEO/M_CEO_Oak",
    "walnut": "/Game/Materials/CEO/M_CEO_Walnut",
    "velvet": "/Game/Materials/CEO/M_CEO_Velvet",
    "sofa": "/Game/Materials/CEO/M_CEO_SofaFabric",
    "felt": "/Game/Materials/CEO/M_CEO_Felt",
    "rug": "/Game/Materials/CEO/M_CEO_Rug",
    "slate": "/Game/Materials/CEO/M_CEO_Slate",
    "quartz": "/Game/Materials/CEO/M_CEO_BlackQuartz",
    "chrome": "/Game/Materials/CEO/M_CEO_Chrome",
    "white": "/Game/Materials/CEO/M_Break_White",
    "frame": "/Game/Materials/M_Frame",
    "steel": "/Game/Materials/M_Steel",
    "glass": "/Game/Materials/M_Glass",
    "frost": "/Game/Materials/M_Glass_Frosted",
    "glow": "/Game/Materials/CEO/M_CEO_Downlight",
    "green": "/Game/Materials/Tower/M_Tower_LED_Green",
    "menu": "/Game/Signs/M_Sign_CoffeeMenu",
}
PLATE = (-1494.0, 1494.0, -1344.0, 1344.0)
EDGE = 40.0
LIGHT_GAIN = 2.5
ZONE_GAP = 0.0
FIXED = (
    ((100.0, 920.0, 560.0, 1305.0), "stair base"),
    ((-1090.0, -700.0, -1360.0, -1100.0), "elevator shaft"),
    ((-1090.0, -620.0, -1147.0, -1080.0), "elevator approach"),
    ((-1494.0, -1060.0, 40.0, 370.0), "stair core"),
    ((-1060.0, -960.0, 40.0, 370.0), "stair core approach"),
)
ZONES = {
    "coffee": (-620.0, 120.0, -1290.0, -580.0),
    "pingpong": (240.0, 760.0, -1100.0, -420.0),
    "booths": (840.0, 1100.0, -920.0, -680.0),
    "nook": (1220.0, 1434.0, -1040.0, -360.0),
    "atrium": (980.0, 1434.0, 260.0, 1270.0),
    "nw": (-1450.0, -1120.0, 400.0, 1295.0),
    # second pass: the open middle and edges (references: zoned floors, planter dividers, lounges, booths, shelving)
    "commons": (-940.0, -120.0, -530.0, 340.0),
    "center": (-60.0, 900.0, -360.0, 520.0),
    "workbar": (-1450.0, -1150.0, -1000.0, -40.0),
    "library": (-940.0, -70.0, 420.0, 1290.0),
    "booths2": (980.0, 1240.0, -310.0, -90.0),
}
IGNORE = ("f8x_", "f8b_", "f9b_", "tower_", "stairs_", "ext_", "wall_", "lift_", "ceiling_",
          "f9_", "floor1_", "ceo", "f10_", "f8_")

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
L = []
touched = []
M = {}


def log(s):
    L.append(str(s))
    try:
        unreal.log("F8_BUILD: " + str(s))
    except Exception:
        pass


def tag(a, label, folder, static=True):
    a.set_actor_label(P + label)
    a.set_folder_path(f"{FOLDER}/{folder}")
    a.tags = []
    if static:
        try:
            a.static_mesh_component.set_mobility(unreal.ComponentMobility.STATIC)
        except Exception:
            pass
    touched.append(a)
    return a


def mesh(path, label, x, y, z, yaw, folder, scale=1.0, slots=None):
    sm = unreal.load_asset(path)
    if sm is None:
        raise RuntimeError(f"missing mesh {path}")
    a = ea.spawn_actor_from_object(sm, unreal.Vector(x, y, Z + z), unreal.Rotator(0.0, 0.0, yaw))
    a.set_actor_scale3d(unreal.Vector(scale, scale, scale))
    if slots:
        if callable(slots):
            skin(a, slots)
        else:
            skin(a, lambda n: next((mat for key, mat in slots.items() if key in n), None))
    fill_none(a, M.get("slate"))
    return tag(a, label, folder)


def box(label, x0, x1, y0, y1, z0, z1, mat, folder):
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    z0, z1 = sorted((z0, z1))
    a = ea.spawn_actor_from_object(unreal.load_asset(CUBE), unreal.Vector(
        (x0 + x1) / 2.0, (y0 + y1) / 2.0, Z + (z0 + z1) / 2.0))
    a.set_actor_scale3d(unreal.Vector((x1 - x0) / 100.0, (y1 - y0) / 100.0, (z1 - z0) / 100.0))
    a.static_mesh_component.set_material(0, mat)
    return tag(a, label, folder)


def cyl(label, x, y, z0, z1, r, mat, folder):
    a = ea.spawn_actor_from_object(unreal.load_asset(CYL), unreal.Vector(x, y, Z + (z0 + z1) / 2.0))
    a.set_actor_scale3d(unreal.Vector(r / 50.0, r / 50.0, (z1 - z0) / 100.0))
    a.static_mesh_component.set_material(0, mat)
    return tag(a, label, folder)


def rbox(label, cx, cy, z0, z1, sx, sy, yaw, mat, folder):
    a = ea.spawn_actor_from_object(unreal.load_asset(CUBE), unreal.Vector(cx, cy, Z + (z0 + z1) / 2.0),
                                   unreal.Rotator(0.0, 0.0, yaw))
    a.set_actor_scale3d(unreal.Vector(sx / 100.0, sy / 100.0, (z1 - z0) / 100.0))
    a.static_mesh_component.set_material(0, mat)
    return tag(a, label, folder)


def plane(label, cx, cy, z, w, h, normal, xaxis, mat, folder):
    a = ea.spawn_actor_from_object(unreal.load_asset(PLANE), unreal.Vector(cx, cy, Z + z),
                                   unreal.MathLibrary.make_rot_from_zx(unreal.Vector(*normal), unreal.Vector(*xaxis)))
    a.set_actor_scale3d(unreal.Vector(w / 100.0, h / 100.0, 1.0))
    a.static_mesh_component.set_material(0, mat)
    return tag(a, label, folder)


def point(label, x, y, z, cd, radius, folder, color=(255, 240, 224)):
    lamp = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, Z + z))
    c = lamp.point_light_component
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    c.set_editor_property("intensity", cd * LIGHT_GAIN)
    c.set_editor_property("attenuation_radius", radius * 2.2)
    c.set_editor_property("light_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255))
    c.set_editor_property("cast_shadows", False)
    return tag(lamp, label, folder, static=False)


def disc(label, x, y, z, folder):
    return cyl(label, x, y, z, z + 3.0, 7.0, M["glow"], folder)


def skin(a, pick):
    c = a.static_mesh_component
    for i, sm in enumerate(c.static_mesh.get_editor_property("static_materials")):
        mt = pick(str(sm.get_editor_property("material_slot_name")).lower())
        if mt:
            c.set_material(i, mt)


def fill_none(a, fallback):
    if fallback is None:
        return
    c = a.static_mesh_component
    for i, mt in enumerate(c.get_materials()):
        if mt is None:
            c.set_material(i, fallback)


def yaw_kt(dx, dy):
    return math.degrees(math.atan2(-dx, dy))


def yaw_x(dx, dy):
    return math.degrees(math.atan2(dy, dx))


def rect_hit(a, b, gap=0.0):
    return not (a[1] + gap <= b[0] or b[1] + gap <= a[0] or a[3] + gap <= b[2] or b[3] + gap <= a[2])


def rect_inside(r, outer, margin=0.0):
    return (r[0] >= outer[0] + margin and r[1] <= outer[1] - margin and
            r[2] >= outer[2] + margin and r[3] <= outer[3] - margin)


class Clearance:
    def __init__(self):
        self.items = []

    def add(self, r, label):
        self.items.append((r, label))

    def blocked(self, r, gap=0.0):
        for other, label in self.items:
            if rect_hit(r, other, gap):
                return label
        return None


def scan_existing(cl):
    for a in ea.get_all_level_actors():
        try:
            label = a.get_actor_label()
            if not label or label.startswith(IGNORE):
                continue
            if not isinstance(a, unreal.StaticMeshActor):
                continue
            o, e = a.get_actor_bounds(False)
            if e.x > 10000.0 and e.y > 10000.0:       # sky sphere, terrain: encloses the floor, not an obstacle
                continue
            if o.z + e.z < Z + 1.0 or o.z - e.z > Z + 330.0:
                continue
            cl.add((o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y), label)
        except Exception:
            continue


def claim(name, cl):
    r = ZONES[name]
    if not rect_inside(r, PLATE, EDGE):
        log(f"{name}: skipped, outside the floor margin")
        return False
    hit = cl.blocked(r, ZONE_GAP)
    if hit:
        log(f"{name}: skipped, blocked by {hit}")
        return False
    cl.add(r, name)
    log(f"{name}: claimed")
    return True


def flat(name, rgb, rough):
    """A plain colour material in /Game/Floors89 (made once, reused)."""
    path = f"/Game/Floors89/{name}"
    m = unreal.load_asset(path)
    if m:
        return m
    mel = unreal.MaterialEditingLibrary
    m = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, "/Game/Floors89", unreal.Material,
                                                                 unreal.MaterialFactoryNew())
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    c.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 200)
    r.set_editor_property("r", rough)
    mel.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.recompile_material(m)
    return m


def materials():
    for key, path in MATERIAL_PATHS.items():
        m = unreal.load_asset(path)
        if m is None:
            raise RuntimeError(f"missing material {path}")
        M[key] = m
    # no browns (Ryan's palette): upholstery in charcoal / mid grey instead of the CEO velvets
    M["charcoal"] = flat("M_F8X_Charcoal", (0.045, 0.047, 0.052), 0.9)
    M["cushion"] = flat("M_F8X_Cushion", (0.22, 0.23, 0.24), 0.9)
    return M


def rug(label, x0, x1, y0, y1, folder):
    box(label, x0, x1, y0, y1, 0.4, 1.2, M["rug"], folder)


def side_table(label, x, y, folder):
    cyl(f"{label}_base", x, y, 0.0, 3.0, 16.0, M["steel"], folder)
    cyl(f"{label}_stem", x, y, 3.0, 47.0, 2.4, M["steel"], folder)
    cyl(f"{label}_top", x, y, 47.0, 51.0, 26.0, M["oak"], folder)


def floor_lamp(label, x, y, folder):
    cyl(f"{label}_base", x, y, 0.0, 3.0, 17.0, M["frame"], folder)
    cyl(f"{label}_pole", x, y, 3.0, 150.0, 1.4, M["steel"], folder)
    cyl(f"{label}_shade", x, y, 150.0, 172.0, 19.0, M["white"], folder)
    disc(f"{label}_lens", x, y, 149.0, folder)
    point(f"{label}_light", x, y, 145.0, 8.0, 380.0, folder)


def planter(label, x, y, folder, z=0.0, scale=1.0, small=False):
    mesh(KT["plant_small" if small else "planter"], label, x, y, z, 0.0, folder, scale=scale,
         slots=lambda n: M.get(next((v for k, v in POT_SLOTS.items() if n.startswith(k)), "")))


def sofa_frame(label, x, y, yaw, folder):
    a = math.radians(yaw)
    c, s = math.cos(a), math.sin(a)

    def at(lx, ly):
        return x + lx * c - ly * s, y + lx * s + ly * c

    for i, lx in enumerate((-100.0, 100.0)):
        px, py = at(lx, 0.0)
        rbox(f"{label}_rail{i}", px, py, 0.0, 8.0, 5.0, 92.0, yaw, M["frame"], folder)
        rbox(f"{label}_arm{i}", px, py, 58.0, 64.0, 5.0, 86.0, yaw, M["frame"], folder)
    px, py = at(0.0, -42.0)
    rbox(f"{label}_back_rail", px, py, 10.0, 16.0, 204.0, 5.0, yaw, M["frame"], folder)
    for i, (lx, ly) in enumerate(((-100.0, -36.0), (100.0, -36.0), (-100.0, 36.0), (100.0, 36.0))):
        px, py = at(lx, ly)
        rbox(f"{label}_leg{i}", px, py, 0.0, 12.0, 6.0, 6.0, yaw, M["frame"], folder)


def ceo_sofa(label, x, y, dx, dy, folder):
    yaw = yaw_kt(dx, dy)
    mesh(KT["ceo_sofa"], label, x, y, 0.0, yaw, folder, slots={
        "pillow": M["cushion"], "velvet": M["charcoal"], "black": M["frame"]})
    sofa_frame(label, x, y, yaw, folder)


def ceo_chair(label, x, y, dx, dy, folder):
    mesh(KT["ceo_chair"], label, x, y, 0.0, yaw_kt(dx, dy), folder, slots={
        "pillow": M["cushion"], "velvet": M["charcoal"], "black": M["frame"]})


def side_chair(label, x, y, dx, dy, folder):
    prop("SM_f9_side_chair", label, x, y, yaw_x(dx, dy), folder)


def stool(label, x, y, dx, dy, folder, back=False):
    prop("SM_f9_stool_back" if back else "SM_f9_stool", label, x, y, yaw_x(dx, dy), folder)


PROP_SLOTS = {
    "porcelain": "white", "chrome": "chrome", "steel": "steel", "black": "frame",
    "glass": "glass", "glow": "glow", "globe": "glow", "white": "white",
    "grey": "slate", "screen": "quartz",
}


def prop(name, label, x, y, yaw, folder, z=0.0, scale=1.0):
    sm = unreal.load_asset(f"{PROPS}/{name}")
    if sm is None:
        raise RuntimeError(f"missing prop {PROPS}/{name}")
    a = ea.spawn_actor_from_object(sm, unreal.Vector(x, y, Z + z), unreal.Rotator(0.0, 0.0, yaw))
    a.set_actor_scale3d(unreal.Vector(scale, scale, scale))
    skin(a, lambda n: M.get(PROP_SLOTS.get(next((k for k in PROP_SLOTS if n.startswith(k)), ""), "")))
    fill_none(a, M["slate"])
    return tag(a, label, folder)


def live_table(label, cx, cy, folder):
    for i, (dy, ang) in enumerate(((-27.0, 0.8), (0.0, -0.6), (27.0, 0.4))):
        rbox(f"{label}_top{i}", cx, cy + dy, 72.0, 76.0, 150.0, 26.0, ang, M["oak"], folder)
    for i, (dx, dy) in enumerate(((-62.0, -28.0), (62.0, -28.0), (-62.0, 28.0), (62.0, 28.0))):
        box(f"{label}_leg{i}", cx + dx - 2.5, cx + dx + 2.5, cy + dy - 2.5, cy + dy + 2.5, 0.0, 72.0,
            M["frame"], folder)
    side_chair(f"{label}_chair_n", cx, cy + 74.0, 0.0, -1.0, folder)
    side_chair(f"{label}_chair_s", cx, cy - 74.0, 0.0, 1.0, folder)
    side_chair(f"{label}_chair_w", cx - 94.0, cy, 1.0, 0.0, folder)
    side_chair(f"{label}_chair_e", cx + 94.0, cy, -1.0, 0.0, folder)


def hex_table(label, cx, cy, folder):
    for i in range(6):
        a = math.radians(30.0 + 60.0 * i)
        rbox(f"{label}_rim{i}", cx + 60.0 * math.cos(a), cy + 60.0 * math.sin(a),
             38.0, 42.0, 70.0, 8.0, math.degrees(a) + 90.0, M["oak"], folder)
    cyl(f"{label}_core", cx, cy, 30.0, 40.0, 30.0, M["oak"], folder)
    for i in range(3):
        a = math.radians(30.0 + 120.0 * i)
        cyl(f"{label}_leg{i}", cx + 38.0 * math.cos(a), cy + 38.0 * math.sin(a), 0.0, 30.0, 2.5,
            M["steel"], folder)


def coffee(m):
    f = "Coffee"
    box("menu_wall", -560.0, 0.0, -752.0, -716.0, 0.0, 260.0, M["white"], f)
    box("menu_wall_plinth", -562.0, 2.0, -753.0, -751.0, 0.0, 9.0, M["frame"], f)
    for i, x in enumerate((-480.0, -300.0, -120.0)):
        box(f"menu_frame{i}", x - 41.0, x + 41.0, -755.5, -752.0, 115.0, 225.0, M["frame"], f)
        plane(f"menu{i}", x, -755.9, 170.0, 75.0, 100.0, (0.0, -1.0, 0.0), (1.0, 0.0, 0.0),
              M["menu"], f)
    box("canopy", -580.0, -20.0, -1010.0, -752.0, 272.0, 277.0, M["white"], f)
    box("canopy_fascia", -582.0, -18.0, -1012.0, -1008.0, 268.0, 277.0, M["frame"], f)
    box("canopy_fascia_west", -582.0, -578.0, -1012.0, -750.0, 268.0, 277.0, M["frame"], f)
    box("canopy_fascia_east", -22.0, -18.0, -1012.0, -750.0, 268.0, 277.0, M["frame"], f)
    for i, (x, y) in enumerate(((-572.0, -1002.0), (-28.0, -1002.0), (-572.0, -760.0), (-28.0, -760.0))):
        box(f"canopy_rod{i}", x - 1.5, x + 1.5, y - 1.5, y + 1.5, 277.0, CEIL, M["frame"], f)
    for i, x in enumerate((-460.0, -340.0, -220.0)):
        disc(f"canopy_light{i}", x, -845.0, 271.0, f)
        point(f"canopy_glow{i}", x, -845.0, 255.0, 7.0, 330.0, f)
    for i, x in enumerate((-460.0, -340.0, -220.0, -100.0)):
        prop("SM_f9_pendant", f"pendant{i}", x, -1030.0, 0.0, f, z=CEIL)
        point(f"pendant_light{i}", x, -1030.0, 242.0, 7.0, 360.0, f)
    box("back_body", -540.0, -60.0, -808.0, -752.0, 8.0, 92.0, M["slate"], f)
    box("back_kick", -536.0, -64.0, -802.0, -752.0, 0.0, 8.0, M["frame"], f)
    box("back_top", -546.0, -54.0, -812.0, -752.0, 92.0, 96.0, M["oak"], f)
    box("back_face", -536.0, -64.0, -810.0, -808.0, 8.0, 92.0, M["oak"], f)
    box("back_rail", -540.0, -60.0, -753.0, -751.0, 96.0, 210.0, M["white"], f)
    box("front_body", -520.0, -80.0, -958.0, -898.0, 8.0, 92.0, M["white"], f)
    box("front_kick", -516.0, -84.0, -954.0, -900.0, 0.0, 8.0, M["frame"], f)
    box("front_top", -526.0, -74.0, -962.0, -896.0, 92.0, 96.0, M["oak"], f)
    box("front_face", -516.0, -84.0, -960.0, -958.0, 8.0, 92.0, M["oak"], f)
    box("front_edge", -522.0, -518.0, -962.0, -896.0, 8.0, 96.0, M["frame"], f)
    for i, x in enumerate((-460.0, -340.0, -220.0, -100.0)):
        stool(f"bar_stool{i}", x, -985.0, 0.0, 1.0, f)
    prop("SM_f9_espresso", "espresso", -400.0, -780.0, -90.0, f, z=96.0)
    prop("SM_f9_grinder", "grinder_a", -520.0, -780.0, -90.0, f, z=96.0)
    prop("SM_f9_grinder", "grinder_b", -280.0, -780.0, -90.0, f, z=96.0)
    prop("SM_f9_pastry_case", "pastry", -470.0, -928.0, -90.0, f, z=96.0)
    for i, x in enumerate((-210.0, -198.0, -186.0, -174.0)):
        cyl(f"cup{i}", x, -776.0, 96.0, 105.0, 4.2, M["white"], f)
    for i, x in enumerate((-150.0, -136.0)):
        cyl(f"glass{i}", x, -780.0, 96.0, 110.0, 3.4, M["glass"], f)
    box("register", -160.0, -120.0, -946.0, -916.0, 96.0, 106.0, M["frame"], f)
    box("register_screen", -154.0, -126.0, -944.0, -942.0, 106.0, 130.0, M["quartz"], f)
    live_table("table_a", -480.0, -1130.0, f)
    live_table("table_b", -250.0, -1130.0, f)
    rug("velvet_rug", -140.0, 110.0, -1280.0, -1020.0, f)
    ceo_sofa("sofa", -20.0, -1240.0, 0.0, 1.0, f)
    mesh(KT["ceo_round"], "round_table", -20.0, -1150.0, 0.0, 0.0, f, slots={
        "pillow": M["cushion"], "velvet": M["charcoal"], "black": M["frame"]})
    ceo_chair("armchair", -20.0, -1075.0, 0.0, -1.0, f)
    planter("planter", 92.0, -1000.0, f)
    for i, (x, y) in enumerate(((-560.0, -1180.0), (70.0, -1220.0))):
        point(f"coffee_light{i}", x, y, 250.0, 8.0, 520.0, f)


def pingpong(m):
    f = "PingPong"
    box("top", 363.0, 637.0, -836.25, -683.75, 74.0, 76.5, M["slate"], f)
    box("apron_n", 363.0, 637.0, -840.0, -836.0, 70.0, 78.0, M["frame"], f)
    box("apron_s", 363.0, 637.0, -684.0, -680.0, 70.0, 78.0, M["frame"], f)
    box("apron_w", 359.0, 363.0, -836.0, -684.0, 70.0, 78.0, M["frame"], f)
    box("apron_e", 637.0, 641.0, -836.0, -684.0, 70.0, 78.0, M["frame"], f)
    for i, (x, y) in enumerate(((380.0, -820.0), (620.0, -820.0), (380.0, -700.0), (620.0, -700.0))):
        box(f"leg{i}", x - 4.0, x + 4.0, y - 4.0, y + 4.0, 0.0, 74.0, M["frame"], f)
    for i, (x0, x1, y0, y1) in enumerate(((363.0, 364.5, -836.25, -683.75), (635.5, 637.0, -836.25, -683.75),
                                          (363.0, 637.0, -684.75, -683.75), (363.0, 637.0, -836.25, -835.25))):
        box(f"line{i}", x0, x1, y0, y1, 76.5, 76.8, M["white"], f)
    box("center_line", 499.25, 500.75, -836.25, -683.75, 76.5, 76.8, M["white"], f)
    box("net", 498.0, 502.0, -842.0, -678.0, 76.5, 91.0, M["frame"], f)
    for i, y in enumerate((-842.0, -678.0)):
        box(f"net_post{i}", 497.0, 503.0, y - 2.0, y + 2.0, 74.0, 93.0, M["frame"], f)
    for i, (x, y, yaw) in enumerate(((415.0, -790.0, 18.0), (585.0, -730.0, -22.0))):
        rbox(f"paddle{i}", x, y, 77.0, 78.5, 16.0, 18.0, yaw, M["frame"], f)
        rbox(f"paddle_grip{i}", x + 10.0, y, 77.0, 78.5, 8.0, 5.0, yaw, M["white"], f)
    cyl("ball", 520.0, -760.0, 78.5, 80.5, 1.4, M["white"], f)
    for i, x in enumerate((420.0, 500.0, 580.0)):
        prop("SM_f9_pendant", f"pendant{i}", x, -760.0, 0.0, f, z=CEIL)
        point(f"pendant_light{i}", x, -760.0, 238.0, 8.0, 380.0, f)


def booth(label, cx, cy, folder):
    x0, x1 = cx - 52.0, cx + 52.0
    y0, y1 = cy - 52.0, cy + 52.0
    box(f"{label}_floor", x0, x1, y0, y1, 0.0, 8.0, M["slate"], folder)
    box(f"{label}_back", x0, x1, y0, y0 + 12.0, 8.0, 220.0, M["white"], folder)
    box(f"{label}_side_w", x0, x0 + 12.0, y0 + 12.0, y1, 8.0, 220.0, M["white"], folder)
    box(f"{label}_side_e", x1 - 12.0, x1, y0 + 12.0, y1, 8.0, 220.0, M["white"], folder)
    box(f"{label}_roof", x0, x1, y0, y1, 208.0, 220.0, M["white"], folder)
    box(f"{label}_door_glass", x0 + 14.0, x1 - 14.0, y1 - 3.0, y1 - 1.0, 8.0, 208.0, M["frost"], folder)
    box(f"{label}_door_w", x0, x0 + 14.0, y1 - 4.0, y1, 8.0, 208.0, M["frame"], folder)
    box(f"{label}_door_e", x1 - 14.0, x1, y1 - 4.0, y1, 8.0, 208.0, M["frame"], folder)
    box(f"{label}_door_top", x0 + 14.0, x1 - 14.0, y1 - 4.0, y1, 200.0, 208.0, M["frame"], folder)
    box(f"{label}_door_bottom", x0 + 14.0, x1 - 14.0, y1 - 4.0, y1, 8.0, 14.0, M["frame"], folder)
    box(f"{label}_handle", x1 - 24.0, x1 - 21.0, y1 - 9.0, y1 - 4.0, 92.0, 128.0, M["steel"], folder)
    box(f"{label}_desk", x0 + 14.0, x1 - 14.0, y0 + 22.0, y0 + 62.0, 72.0, 76.0, M["oak"], folder)
    box(f"{label}_desk_leg_w", x0 + 16.0, x0 + 20.0, y0 + 24.0, y0 + 60.0, 0.0, 72.0, M["frame"], folder)
    box(f"{label}_desk_leg_e", x1 - 20.0, x1 - 16.0, y0 + 24.0, y0 + 60.0, 0.0, 72.0, M["frame"], folder)
    box(f"{label}_felt", x0 + 15.0, x1 - 15.0, y0 + 12.2, y0 + 14.0, 92.0, 190.0, M["felt"], folder)
    stool(f"{label}_stool", cx, cy + 30.0, 0.0, -1.0, folder)
    disc(f"{label}_light_disc", cx, cy, 204.0, folder)
    point(f"{label}_light", cx, cy, 196.0, 7.0, 260.0, folder)
    box(f"{label}_led", x0 + 20.0, x1 - 20.0, y1 - 5.0, y1 - 4.0, 198.0, 201.0, M["green"], folder)
    box(f"{label}_occ", x1 - 30.0, x1 - 22.0, y1 + 2.0, y1 + 4.0, 120.0, 128.0, M["green"], folder)


def booths(m):
    f = "Booths"
    booth("booth_a", 900.0, -800.0, f)
    booth("booth_b", 1020.0, -800.0, f)


def nook(m):
    f = "Lounges/SE"
    rug("rug", 1250.0, 1420.0, -960.0, -500.0, f)
    ceo_chair("chair_n", 1320.0, -860.0, 0.0, 1.0, f)
    ceo_chair("chair_s", 1320.0, -620.0, 0.0, -1.0, f)
    side_table("side", 1320.0, -740.0, f)
    floor_lamp("lamp", 1412.0, -980.0, f)
    planter("planter", 1250.0, -1000.0, f)
    point("light_a", 1320.0, -860.0, 252.0, 8.0, 420.0, f)
    point("light_b", 1320.0, -620.0, 252.0, 8.0, 420.0, f)


def atrium(m, has_ceiling):
    f = "Lounges/Atrium"
    rug("rug", 1020.0, 1400.0, 440.0, 1060.0, f)
    ceo_sofa("sofa_w", 1070.0, 750.0, 1.0, 0.0, f)
    ceo_sofa("sofa_e", 1360.0, 750.0, -1.0, 0.0, f)
    hex_table("table", 1215.0, 750.0, f)
    ceo_chair("chair_n", 1215.0, 950.0, 0.0, -1.0, f)
    ceo_chair("chair_s", 1215.0, 550.0, 0.0, 1.0, f)
    floor_lamp("lamp", 1410.0, 1050.0, f)
    planter("planter_a", 1035.0, 485.0, f)
    planter("planter_b", 1400.0, 460.0, f)
    if has_ceiling:
        for ix, x in enumerate((1100.0, 1215.0, 1330.0)):
            for iy, y in enumerate((640.0, 860.0)):
                box(f"baffle_{ix}{iy}", x - 60.0, x + 60.0, y - 30.0, y + 30.0, 320.0, 324.0,
                    M["felt"], f)
                for i, dx in enumerate((-54.0, 54.0)):
                    box(f"baffle_rod_{ix}{iy}{i}", x + dx - 1.0, x + dx + 1.0, y - 1.0, y + 1.0,
                        324.0, 650.0, M["steel"], f)
                point(f"baffle_light_{ix}{iy}", x, y, 300.0, 5.0, 520.0, f)
    for i, (x, y) in enumerate(((1070.0, 750.0), (1360.0, 750.0))):
        point(f"sofa_light{i}", x, y, 280.0, 7.0, 500.0, f)


def nw(m):
    f = "Lounges/NW"
    rug("rug", -1430.0, -1140.0, 620.0, 980.0, f)
    ceo_chair("chair_w", -1390.0, 800.0, 1.0, 0.0, f)
    ceo_chair("chair_e", -1170.0, 800.0, -1.0, 0.0, f)
    side_table("side", -1280.0, 800.0, f)
    floor_lamp("lamp", -1430.0, 950.0, f)
    planter("planter", -1420.0, 660.0, f)
    point("light_a", -1390.0, 800.0, 252.0, 8.0, 420.0, f)
    point("light_b", -1170.0, 800.0, 252.0, 8.0, 420.0, f)


def pendant(label, x, y, folder, glow_z=238.0):
    prop("SM_f9_pendant", label, x, y, 0.0, folder, z=CEIL)
    point(f"{label}_light", x, y, glow_z, 7.0, 380.0, folder)


def communal_table(label, cx, cy, folder, length=320.0):
    """A long oak communal table on black legs, side chairs down both sides, pendants over it."""
    box(f"{label}_top", cx - length / 2, cx + length / 2, cy - 50.0, cy + 50.0, 72.0, 76.0, M["oak"], folder)
    for i, dx in enumerate((-length / 2 + 25.0, length / 2 - 25.0)):
        box(f"{label}_leg{i}", cx + dx - 3.0, cx + dx + 3.0, cy - 42.0, cy + 42.0, 0.0, 72.0, M["frame"], folder)
    box(f"{label}_stretcher", cx - length / 2 + 25.0, cx + length / 2 - 25.0, cy - 2.0, cy + 2.0, 12.0, 16.0,
        M["frame"], folder)
    for i, dx in enumerate((-120.0, -40.0, 40.0, 120.0)):
        side_chair(f"{label}_chair_s{i}", cx + dx, cy - 78.0, 0.0, 1.0, folder)
        side_chair(f"{label}_chair_n{i}", cx + dx, cy + 78.0, 0.0, -1.0, folder)
    for i, dx in enumerate((-100.0, 0.0, 100.0)):
        pendant(f"{label}_pendant{i}", cx + dx, cy, folder)


def whiteboard(label, x, y0, y1, folder):
    """A free-standing whiteboard partition along y at x: white board in a thin black frame on two feet."""
    box(f"{label}_board", x - 3.0, x + 3.0, y0 + 4.0, y1 - 4.0, 60.0, 196.0, M["white"], folder)
    box(f"{label}_frame_top", x - 4.0, x + 4.0, y0, y1, 196.0, 200.0, M["frame"], folder)
    box(f"{label}_frame_bot", x - 4.0, x + 4.0, y0, y1, 56.0, 60.0, M["frame"], folder)
    for i, y in enumerate((y0, y1 - 4.0)):
        box(f"{label}_post{i}", x - 4.0, x + 4.0, y, y + 4.0, 0.0, 200.0, M["frame"], folder)
        box(f"{label}_foot{i}", x - 30.0, x + 30.0, y, y + 4.0, 0.0, 4.0, M["frame"], folder)
    box(f"{label}_tray", x - 9.0, x + 9.0, y0 + 20.0, y1 - 20.0, 58.0, 61.0, M["frame"], folder)


def commons(m):
    """A work commons: a black planter trough screening it from the coffee shop, two communal tables and a pair of
    whiteboards on the west side."""
    f = "Commons"
    box("trough", -660.0, -130.0, -515.0, -455.0, 0.0, 44.0, M["frame"], f)
    box("trough_cap", -662.0, -128.0, -517.0, -453.0, 44.0, 46.0, M["steel"], f)
    for i, x in enumerate((-610.0, -505.0, -400.0, -295.0, -190.0)):
        planter(f"trough_plant{i}", x, -485.0, f, z=6.0, scale=0.85)
    communal_table("table_a", -530.0, -250.0, f)
    communal_table("table_b", -530.0, 110.0, f)
    whiteboard("board_a", -880.0, -360.0, -120.0, f)
    whiteboard("board_b", -880.0, -60.0, 180.0, f)
    planter("planter_a", -890.0, 280.0, f)
    planter("planter_b", -170.0, 290.0, f)


def center(m, has_ceiling):
    """The central lounge: two sofas face to face, two armchairs, a hex table on a rug, felt baffles overhead."""
    f = "Lounges/Center"
    rug("rug", 120.0, 760.0, -180.0, 340.0, f)
    ceo_sofa("sofa_s", 440.0, -110.0, 0.0, 1.0, f)
    ceo_sofa("sofa_n", 440.0, 270.0, 0.0, -1.0, f)
    hex_table("table", 440.0, 80.0, f)
    ceo_chair("chair_w", 200.0, 80.0, 1.0, 0.0, f)
    ceo_chair("chair_e", 680.0, 80.0, -1.0, 0.0, f)
    side_table("side_w", 200.0, -60.0, f)
    side_table("side_e", 680.0, 220.0, f)
    floor_lamp("lamp_w", 140.0, -150.0, f)
    floor_lamp("lamp_e", 740.0, 310.0, f)
    for i, (x, y) in enumerate(((0.0, -300.0), (860.0, -300.0), (0.0, 470.0), (860.0, 470.0))):
        planter(f"planter{i}", x, y, f)
    for ix, x in enumerate((300.0, 440.0, 580.0)):
        for iy, y in enumerate((-20.0, 180.0)):
            box(f"baffle_{ix}{iy}", x - 60.0, x + 60.0, y - 30.0, y + 30.0, CEIL - 40.0, CEIL - 36.0, M["felt"], f)
            for i, dx in enumerate((-54.0, 54.0)):
                box(f"baffle_rod_{ix}{iy}{i}", x + dx - 1.0, x + dx + 1.0, y - 1.0, y + 1.0, CEIL - 36.0, CEIL,
                    M["steel"], f)
    for i, (x, y) in enumerate(((440.0, -110.0), (440.0, 270.0))):
        point(f"sofa_light{i}", x, y, 280.0, 7.0, 500.0, f)


def workbar(m):
    """A work bar along the west glass: oak counter on black brackets, bar stools facing the view."""
    f = "WorkBar"
    x0, x1 = -1440.0, -1380.0
    box("counter", x0, x1, -960.0, -80.0, 102.0, 106.0, M["oak"], f)
    box("counter_apron", x1 - 2.0, x1, -960.0, -80.0, 92.0, 102.0, M["frame"], f)
    for i, y in enumerate((-950.0, -660.0, -370.0, -90.0)):
        box(f"counter_leg{i}", x0 + 6.0, x0 + 12.0, y - 3.0, y + 3.0, 0.0, 102.0, M["frame"], f)
        box(f"counter_foot{i}", x0 + 6.0, x1 - 6.0, y - 3.0, y + 3.0, 0.0, 4.0, M["frame"], f)
    for i, y in enumerate((-900.0, -760.0, -620.0, -480.0, -340.0, -200.0)):
        stool(f"stool{i}", -1335.0, y, -1.0, 0.0, f, back=True)
    for i, y in enumerate((-820.0, -540.0, -260.0)):
        pendant(f"pendant{i}", -1410.0, y, f, glow_z=250.0)
    planter("planter_a", -1415.0, -40.0, f)
    planter("planter_b", -1200.0, -980.0, f)


def library(m):
    """A quiet library corner: a black steel shelving wall with plants, reading chairs in pairs, two round tables."""
    f = "Library"
    y = 460.0
    xs = (-900.0, -700.0, -500.0, -300.0)
    for k, x in enumerate(xs):
        box(f"shelf_upright{k}", x - 3.0, x + 3.0, y - 17.0, y + 17.0, 0.0, 200.0, M["frame"], f)
    for lv in range(4):
        z = 30.0 + lv * 55.0
        box(f"shelf_{lv}", xs[0], xs[-1], y - 18.0, y + 18.0, z, z + 3.0, M["frame"], f)
        for k in range(6):
            px = xs[0] + 40.0 + k * (xs[-1] - xs[0] - 80.0) / 5.0
            if (k + lv) % 2 == 0:
                planter(f"shelf_plant_{lv}_{k}", px, y, f, z=z + 3.0, scale=1.4, small=True)
            elif lv < 3:
                cyl(f"shelf_vase_{lv}_{k}", px, y, z + 3.0, z + 30.0, 7.0, M["white"], f)
    rug("rug_a", -880.0, -520.0, 620.0, 980.0, f)
    ceo_chair("read_a_w", -810.0, 800.0, 1.0, 0.0, f)
    ceo_chair("read_a_e", -590.0, 800.0, -1.0, 0.0, f)
    side_table("read_a_side", -700.0, 800.0, f)
    floor_lamp("read_a_lamp", -880.0, 960.0, f)
    rug("rug_b", -420.0, -120.0, 900.0, 1260.0, f)
    ceo_chair("read_b_s", -270.0, 970.0, 0.0, 1.0, f)
    ceo_chair("read_b_n", -270.0, 1190.0, 0.0, -1.0, f)
    side_table("read_b_side", -270.0, 1080.0, f)
    for i, (cx, cy) in enumerate(((-250.0, 640.0), (-700.0, 1160.0))):
        mesh(KT["ceo_round"], f"round{i}", cx, cy, 0.0, 0.0, f, slots={"black": M["frame"]})
        for j, a in enumerate((90.0, 210.0, 330.0)):
            r = math.radians(a)
            side_chair(f"round{i}_chair{j}", cx + 75.0 * math.cos(r), cy + 75.0 * math.sin(r),
                       -math.cos(r), -math.sin(r), f)
    for i, (x, y) in enumerate(((-120.0, 470.0), (-120.0, 1250.0), (-900.0, 1250.0))):
        planter(f"planter{i}", x, y, f)
    for i, (x, y) in enumerate(((-700.0, 800.0), (-270.0, 1080.0), (-470.0, 640.0))):
        point(f"light{i}", x, y, 270.0, 7.0, 480.0, f)


def booths2(m):
    f = "Booths"
    booth("booth_c", 1050.0, -200.0, f)
    booth("booth_d", 1170.0, -200.0, f)


def section(name, fn):
    try:
        fn()
        log(f"{name}: built")
    except Exception as e:
        log(f"{name}: FAILED {e} {traceback.format_exc()[-700:]}")


def run():
    labels = {a.get_actor_label() for a in ea.get_all_level_actors()}
    if not any(l.startswith("f8b_ceil_") or l.startswith("tower_f8_ceiling") for l in labels):
        raise RuntimeError("run f89_bones.py / tower_build.py first: there is no floor-8 shell")
    has_ceiling = any(l.startswith("f9b_atrium_ceil_") for l in labels)
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    if gone:
        log(f"cleared {len(gone)} f8x actors")
    materials()
    cl = Clearance()
    for r, label in FIXED:
        cl.add(r, label)
    scan_existing(cl)
    built = {name: claim(name, cl) for name in ZONES}
    if built["coffee"]:
        section("coffee", lambda: coffee(M))
    if built["pingpong"]:
        section("pingpong", lambda: pingpong(M))
    if built["booths"]:
        section("booths", lambda: booths(M))
    if built["atrium"]:
        section("atrium", lambda: atrium(M, has_ceiling))
    if built["nw"]:
        section("nw", lambda: nw(M))
    if built["nook"]:
        section("nook", lambda: nook(M))
    if built["commons"]:
        section("commons", lambda: commons(M))
    if built["center"]:
        section("center", lambda: center(M, has_ceiling))
    if built["workbar"]:
        section("workbar", lambda: workbar(M))
    if built["library"]:
        section("library", lambda: library(M))
    if built["booths2"]:
        section("booths2", lambda: booths2(M))
    log(f"made {len(touched)} actors; atrium ceiling {has_ceiling}")


try:
    run()
except Exception as e:
    log(f"FAILED: {e} {traceback.format_exc()[-1200:]}")
try:
    unreal.log("F8_BUILD_DONE " + " | ".join(L))
except Exception:
    pass
