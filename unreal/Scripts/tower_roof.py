"""The tower's roof, over floor 10 (Ryan, Dec 9: "put a proper roof on the building above it, and make sure floor 10 has
the new taller ceiling like the other floors").

Floor 10 (the main floor) had no ceiling: its walls simply stopped. This gives it the same top as floors 1-9 and a
finished roof deck:
- a stone slab 345..380 over the whole footprint (the same 35 cm slab every floor has), with a white ceiling under it at
  345 (the same height as floors 1-9) and one hole, for the stairwell's last flight up to the roof door; the ceiling
  is a matte light grey and every floor-10 room light gets a recessed downlight disc over it;
- the roof deck at 380: a dark membrane, a pale paver path from the stair door to the plant, and a parapet all round,
  1 m above the deck, built up off Kori's black roof band, with a black coping and a warm line under it on the outside
  faces (the crown you see from the street);
- the lift overrun box over the shaft, clad in the core stone, with a mast and a red aviation light;
- rooftop plant set back from the street side: two air-handling units with fans, a row of condensers, ducts, and a
  small array of solar panels on the south half;
- the rooftop stair housing (floor1_rooftop_door.py) goes matte black on these actors only, to match the band.
tower_floor10_ceiling.py moves floor 10's ceiling pieces and high lights down under the new ceiling; run it first.

Everything here is labelled roof_* and filed under Tower/Roof. Safe to run again: it clears roof_* first.
    py "Scripts/tower_roof.py"
"""
import importlib
import math
import os
import sys

import unreal

sys.path.insert(0, os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "Scripts"))
import tower_levels as TL  # noqa: E402
importlib.reload(TL)

P = "roof_"
FOLDER = "Tower/Roof"
CUBE, CYL = "/Engine/BasicShapes/Cube", "/Engine/BasicShapes/Cylinder"
X0, X1, Y0, Y1 = -1530.0, 1530.0, -1380.0, 1380.0        # slab (as tower_build.py)
GX, GY = 1494.0, 1344.0                                   # glass line
BX, BY = 1544.0, 1394.0                                   # outside face of the roof band (tower_exterior.py)
IN = 1515.0                                               # parapet's inside face, x; y uses 1365
CEIL = TL.CEIL                                            # 345, the ceiling under the roof
DECK = TL.ROOF                                            # 380, the roof deck
PARAPET = DECK + 100.0
HOLE = (-1475.0, -1075.0, 142.0, 322.0)                   # stairwell's last flight and the roof landing
HOUSING = (-1505.0, -1055.0, 123.0, 343.0)                # the rooftop stair housing (floor1_rooftop_door.py)
SHAFT = (-1060.0, -725.0, -1344.0, -1147.0)               # the lift shaft
OVERRUN = (-1072.0, -713.0, -1356.0, -1135.0)
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
L = []
touched = []
removed = set()


def tag(a, label):
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    touched.append(a)
    return a


def box(label, x0, x1, y0, y1, z0, z1, mat, rot=None):
    c = unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
    a = ea.spawn_actor_from_object(unreal.load_asset(CUBE), c, rot or unreal.Rotator(0, 0, 0))
    a.set_actor_scale3d(unreal.Vector((x1 - x0) / 100, (y1 - y0) / 100, (z1 - z0) / 100))
    a.static_mesh_component.set_material(0, mat)
    return tag(a, label)


def cyl(label, x, y, z0, z1, r, mat):
    a = ea.spawn_actor_from_object(unreal.load_asset(CYL), unreal.Vector(x, y, (z0 + z1) / 2))
    a.set_actor_scale3d(unreal.Vector(r / 50, r / 50, (z1 - z0) / 100))
    a.static_mesh_component.set_material(0, mat)
    return tag(a, label)


def flat(name, rgb, rough, metal=0.0, glow=0.0):
    path = f"/Game/Materials/Tower/{name}"
    m = unreal.load_asset(path) or tools.create_asset(name, "/Game/Materials/Tower", unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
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
    for val, prop, y in ((rough, MP.MP_ROUGHNESS, 400), (metal, MP.MP_METALLIC, 500)):
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -250, y)
        k.set_editor_property("r", val)
        mel.connect_material_property(k, "", prop)
    mel.recompile_material(m)
    unreal.EditorAssetLibrary.save_loaded_asset(m, False)
    return m


def rect_minus(x0, x1, y0, y1, holes):
    """Split a rectangle into boxes that leave the (axis-aligned, non-overlapping) holes open."""
    xs = sorted({x0, x1} | {v for h in holes for v in (h[0], h[1]) if x0 < v < x1})
    out = []
    for a, b in zip(xs, xs[1:]):
        cut = sorted((max(h[2], y0), min(h[3], y1)) for h in holes if h[0] <= a and h[1] >= b)
        y = y0
        for c0, c1 in cut:
            if c0 > y:
                out.append((a, b, y, c0))
            y = max(y, c1)
        if y < y1:
            out.append((a, b, y, y1))
    return out


def materials():
    ld = unreal.load_asset
    m = {"stone": ld("/Game/Materials/M_Floor_Stone"), "white": ld("/Game/Materials/CEO/M_Break_White"),
         "core": ld("/Game/Materials/M_Core_Stone"), "black": ld("/Game/Materials/Exterior/M_Ext_Black"),
         "warm": ld("/Game/Materials/Exterior/M_Ext_WarmStrip")}
    missing = [k for k, v in m.items() if v is None]
    if missing:
        raise RuntimeError(f"materials missing: {missing}")
    m["membrane"] = flat("M_Roof_Membrane", (0.035, 0.036, 0.038), 0.8)
    m["pavers"] = flat("M_Roof_Pavers", (0.30, 0.29, 0.27), 0.85)
    m["metal"] = flat("M_Roof_Metal", (0.42, 0.43, 0.44), 0.45, metal=0.9)
    m["grille"] = flat("M_Roof_Grille", (0.01, 0.01, 0.012), 0.5, metal=0.6)
    m["solar"] = flat("M_Roof_Solar", (0.012, 0.018, 0.04), 0.15, metal=0.3)
    m["red"] = flat("M_Roof_AviationRed", (1.0, 0.03, 0.02), 0.3, glow=40.0)
    m["ceiling"] = flat("M_Roof_F10Ceiling", (0.52, 0.52, 0.51), 0.95)       # matte, so the lights don't blow it out
    m["downlight"] = flat("M_Roof_Downlight", (1.0, 0.96, 0.9), 0.5, glow=10.0)
    m["trim"] = flat("M_Roof_DownlightTrim", (0.6, 0.6, 0.62), 0.3, metal=0.9)
    return m


def slab(m):
    for i, r in enumerate(rect_minus(X0, X1, Y0, Y1, [HOLE])):
        box(f"{P}slab_{i}", *r, CEIL, DECK, m["stone"])
    for i, r in enumerate(rect_minus(-GX, GX, -GY, GY, [HOLE, SHAFT])):
        box(f"{P}f10_ceiling_{i}", *r, CEIL - 1, CEIL, m["ceiling"])
    # floor 10's room lights hung in open air before; give each a recessed downlight in the new ceiling over it
    k = 0
    for a in ea.get_all_level_actors():
        if not isinstance(a, unreal.PointLight) or a.get_actor_label().startswith(P):
            continue
        p = a.get_actor_location()
        if abs(p.x) < GX and abs(p.y) < GY and 250 <= p.z < CEIL:
            cyl(f"{P}f10_downlight_{k}", p.x, p.y, CEIL - 1.5, CEIL - 0.5, 11.0, m["downlight"])
            cyl(f"{P}f10_downlight_{k}_trim", p.x, p.y, CEIL - 1.2, CEIL - 0.8, 14.0, m["trim"])
            k += 1
    # the deck: membrane everywhere inside the parapet except the stair housing and the overrun
    for i, r in enumerate(rect_minus(-IN, IN, -1365.0, 1365.0, [HOUSING, OVERRUN])):
        box(f"{P}membrane_{i}", *r, DECK, DECK + 1.5, m["membrane"])
    # paver path: out of the stair door (it faces +x at x -1071), east to the plant
    box(f"{P}path_main", -1055.0, 1250.0, 172.0, 292.0, DECK + 1.5, DECK + 4.0, m["pavers"])
    box(f"{P}path_ahu", 640.0, 760.0, -620.0, 172.0, DECK + 1.5, DECK + 4.0, m["pavers"])
    L.append("slab, floor-10 ceiling at 345, deck at 380")


def parapet(m):
    z0, z1 = DECK, PARAPET
    box(f"{P}parapet_front", -BX, -IN, -BY, BY, z0, z1, m["black"])
    box(f"{P}parapet_back", IN, BX, -BY, BY, z0, z1, m["black"])
    box(f"{P}parapet_s", -IN, IN, -BY, -1365.0, z0, z1, m["black"])
    box(f"{P}parapet_n", -IN, IN, 1365.0, BY, z0, z1, m["black"])
    o = 4.0      # the coping overhangs the faces a little
    box(f"{P}coping_front", -BX - o, -IN + o, -BY - o, BY + o, z1, z1 + 6, m["black"])
    box(f"{P}coping_back", IN - o, BX + o, -BY - o, BY + o, z1, z1 + 6, m["black"])
    box(f"{P}coping_s", -IN + o, IN - o, -BY - o, -1365.0 + o, z1, z1 + 6, m["black"])
    box(f"{P}coping_n", -IN + o, IN - o, 1365.0 - o, BY + o, z1, z1 + 6, m["black"])
    # the warm line under the coping's lip, on the outside faces
    w0, w1 = z1 - 14, z1 - 2
    box(f"{P}crown_front", -BX - 1.5, -BX, -BY, BY, w0, w1, m["warm"])
    box(f"{P}crown_back", BX, BX + 1.5, -BY, BY, w0, w1, m["warm"])
    box(f"{P}crown_s", -BX, BX, -BY - 1.5, -BY, w0, w1, m["warm"])
    box(f"{P}crown_n", -BX, BX, BY, BY + 1.5, w0, w1, m["warm"])
    L.append("parapet to 480 with coping and crown line")


def overrun(m):
    x0, x1, y0, y1 = OVERRUN
    top = DECK + 240
    box(f"{P}overrun", x0, x1, y0, y1, DECK, top, m["core"])
    box(f"{P}overrun_cap", x0 - 3, x1 + 3, y0 - 3, y1 + 3, top, top + 6, m["black"])
    box(f"{P}overrun_vent", x1, x1 + 2, -1290.0, -1200.0, DECK + 150, DECK + 210, m["grille"])
    mx, my = x0 + 40, y0 + 40
    cyl(f"{P}mast", mx, my, top + 6, top + 420, 3.0, m["metal"])
    cyl(f"{P}mast_light", mx, my, top + 420, top + 432, 7.0, m["red"])
    lamp = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(mx, my, top + 440))
    c = lamp.point_light_component
    c.set_editor_property("intensity", 30.0)
    c.set_editor_property("attenuation_radius", 600.0)
    c.set_editor_property("light_color", unreal.Color(r=255, g=30, b=20, a=255))
    c.set_editor_property("cast_shadows", False)
    tag(lamp, f"{P}mast_glow")


def plant(m):
    # two air-handling units on the back half, fans on top
    for k, (y0, y1) in enumerate(((-1040.0, -640.0), (500.0, 900.0))):
        x0, x1, h = 760.0, 1300.0, 190.0
        box(f"{P}ahu{k}", x0, x1, y0, y1, DECK + 15, DECK + h, m["metal"])
        box(f"{P}ahu{k}_curb", x0 + 10, x1 - 10, y0 + 10, y1 - 10, DECK, DECK + 15, m["grille"])
        for j, fx in enumerate((x0 + 135, x1 - 135)):
            cyl(f"{P}ahu{k}_fan{j}_ring", fx, (y0 + y1) / 2, DECK + h, DECK + h + 22, 95.0, m["metal"])
            cyl(f"{P}ahu{k}_fan{j}", fx, (y0 + y1) / 2, DECK + h + 20, DECK + h + 23, 88.0, m["grille"])
        for j in range(5):   # louvres on the long faces
            z = DECK + 50 + j * 24
            box(f"{P}ahu{k}_louvre_w{j}", x0 - 2, x0, y0 + 40, y1 - 40, z, z + 10, m["grille"])
        # duct from the unit down into the roof
        dx = x0 - 160
        box(f"{P}ahu{k}_duct", dx, x0, (y0 + y1) / 2 - 45, (y0 + y1) / 2 + 45, DECK + 60, DECK + 150, m["metal"])
        box(f"{P}ahu{k}_duct_drop", dx, dx + 90, (y0 + y1) / 2 - 45, (y0 + y1) / 2 + 45, DECK, DECK + 150, m["metal"])
    # condensers along the back parapet
    for j in range(5):
        y = -420.0 + j * 170
        box(f"{P}cond{j}", 1340.0, 1460.0, y - 65, y + 65, DECK + 10, DECK + 120, m["metal"])
        box(f"{P}cond{j}_feet", 1350.0, 1450.0, y - 55, y + 55, DECK, DECK + 10, m["grille"])
        cyl(f"{P}cond{j}_fan", 1400.0, y, DECK + 120, DECK + 122, 50.0, m["grille"])
    # solar panels on the south half, tilted 10 degrees to the south
    n = 0
    for row in range(3):
        y = -1240.0 + row * 170
        for col in range(5):
            x = -560.0 + col * 210
            a = box(f"{P}solar_{n}", x - 100, x + 100, y - 70, y + 70, DECK + 40, DECK + 44, m["solar"],
                    unreal.Rotator(roll=10.0, pitch=0.0, yaw=0.0))
            box(f"{P}solar_{n}_leg_a", x - 90, x - 84, y + 50, y + 56, DECK, DECK + 54, m["metal"])
            box(f"{P}solar_{n}_leg_b", x + 84, x + 90, y + 50, y + 56, DECK, DECK + 54, m["metal"])
            box(f"{P}solar_{n}_leg_c", x - 90, x - 84, y - 56, y - 50, DECK, DECK + 30, m["metal"])
            box(f"{P}solar_{n}_leg_d", x + 84, x + 90, y - 56, y - 50, DECK, DECK + 30, m["metal"])
            n += 1
    # roof drains
    for j, (x, y) in enumerate(((-1200.0, -1100.0), (-1200.0, 1100.0), (1200.0, -1200.0), (1200.0, 1200.0), (0.0, 0.0))):
        cyl(f"{P}drain{j}", x, y, DECK + 1.5, DECK + 3.0, 14.0, m["grille"])
    L.append(f"plant: 2 AHUs, 5 condensers, {n} solar panels, overrun with mast")


def housing_black(m):
    """The rooftop stair housing's outside goes matte black like the roof band (material override on these actors)."""
    k = 0
    for a in ea.get_all_level_actors():
        lab = a.get_actor_label()
        if lab.startswith("stairs_roof_wall") or lab == "stairs_roof_roof":
            a.modify()
            c = a.static_mesh_component
            for i in range(c.get_num_materials()):
                c.set_material(i, m["black"])
            touched.append(a)
            k += 1
    L.append(f"stair housing black: {k}")


def save():
    pkgs, seen = [], set()
    for a in touched:
        n = a.get_outermost().get_name()
        if n not in seen:
            seen.add(n)
            pkgs.append(a.get_outermost())
    for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
        n = p.get_name()
        if n not in seen and (n in removed or n == "/Game/Maps/Floor1"):
            pkgs.append(p)
    ok = unreal.EditorLoadingAndSavingUtils.save_packages(pkgs, True)
    L.append(f"saved {len(pkgs)}: {ok}")


def run():
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        removed.add(a.get_outermost().get_name())
        ea.destroy_actor(a)
    if gone:
        L.append(f"cleared {len(gone)}")
    m = materials()
    slab(m)
    parapet(m)
    overrun(m)
    plant(m)
    housing_black(m)
    L.append(f"made {len(touched)}")
    save()


try:
    run()
except Exception as e:   # noqa: BLE001 - report into the log the MCP reads
    import traceback
    L.append(f"FAILED: {e} {traceback.format_exc()[-600:]}")
unreal.log("MCPROOF " + " | ".join(L))
