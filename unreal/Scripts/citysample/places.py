"""Four furnished, lit places you can walk into on block A-S1, one or more per new building, in the test level only.
Each one takes the place of one ground-floor bay of Epic's front (that bay is moved down, not deleted) and stands behind it.
The café and shop fit-outs are our own, read from city_shops.py (cafe_inside, shop_inside) without running that script.
Then it walks a person-sized capsule from the sidewalk through each door to the back of the room and logs what it hits.
Output: Saved/citysample/build/places.log, places.json."""
import ast
import json
import math
import os
import random
import sys
import time
import traceback

import unreal

sys.path.insert(0, os.environ["CITYSAMPLE_SCRIPTS"])
import csx_lib as L  # noqa: E402

LEVEL = "/Game/Maps/L_Downtown_CitySample_Test"
OUT = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()), "citysample", "build")
DOWN = 200000.0
BASE = -3794.0  # the fit-outs put their floor 18 above this: -3776, 2 cm over Epic's paving
CUBE, CYL = "/Engine/BasicShapes/Cube", "/Engine/BasicShapes/Cylinder"
MATS = dict(stone="Stone", granite="Granite", core="Core", plaster="Plaster", floor="FloorStone", metal="Graphite", alu="Aluminium", steel="Steel",
            black="Black", white="White", tile="TileCharcoal", shell="Shell", fabric_l="FabricLight", fabric_d="FabricDark", goods_g="GoodsGrey",
            goods_s="GoodsSage", glass="Glass", glow="Downlight", strip="LedStrip", letter="Letter", menu="MenuText")
PLACES = [  # key, name, kind, side, front plane, bay (mesh, u0, u1), clear opening width, bay height, how deep the bay is, shopfront depth, room limits (None: 15 m centred on the door), room depth
    dict(key="cafe", name="NORTHLINE COFFEE", kind="cafe", side="N", plane=-1999, bay=("CHJ_L1_A1_Entrance_01_N1", -12442, -11542), ow=896, oh=750, t=104, f=50, room=None, rd=1000),
    dict(key="lobby", name="AXIS HOUSE", kind="lobby", side="N", plane=-1999, bay=("CHJ_L1_A1_Entrance_01_N1", -14258, -13358), ow=896, oh=750, t=104, f=50, room=None, rd=1000),
    dict(key="shop", name="WHITE FIN", kind="shop", side="S", plane=-10195, bay=("SFD_L01_A_Wall_02_N1", -14691, -13891), uc=-14359, ow=420, oh=560, t=510, f=440, room=(-14770, -13700), rd=900),
    dict(key="books", name="SOUTH ROW BOOKS", kind="shop", side="S", plane=-10100, bay=("SFE_L1_A1_Wall_01_N1", -12526, -11452), ow=870, oh=400, t=150, f=60, room=(-12436, -11150), rd=900),
]
S = {"q": {}, "dirty": [], "lights": 0}
open(OUT + "/places.log", "w").close()


def log(m):
    with open(OUT + "/places.log", "a") as f:
        f.write(time.strftime("%H:%M:%S ") + str(m) + "\n")


def borrow():
    """Our own shop fit-outs: only the named functions and tables of city_shops.py are read; the script itself never runs."""
    src = open(os.path.join(os.path.dirname(os.environ["CITYSAMPLE_SCRIPTS"].rstrip("/\\")), "city_shops.py"), encoding="utf-8").read()
    want = {"cafe_inside", "shop_inside", "text_width", "lettering", "load_kit", "GLYPHS", "KIT", "LEAVES", "ADV", "SPACE", "F9", "LIFE"}
    keep = []
    for n in ast.parse(src).body:
        names = {n.name} if isinstance(n, ast.FunctionDef) else {e.id for t in getattr(n, "targets", []) for e in ast.walk(t) if isinstance(e, ast.Name)}
        if names & want:
            keep.append(n)
    ns = dict(unreal=unreal, math=math, random=random, log=log)
    exec(compile(ast.Module(keep, []), "city_shops.py", "exec"), ns)
    return ns


def xf(x, y, z, yaw=0.0, pitch=0.0, s=(1, 1, 1)):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0, pitch=pitch, yaw=yaw), unreal.Vector(*s))


def add(place, part, mesh, mats, t, shadow=True, collide=True):
    S["q"].setdefault((place, part, mesh.get_name()), [mesh, mats, [], shadow, collide])[2].append(t)


def flush():
    sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    n, have = 0, S["have"]
    for (place, part, mn), (mesh, mats, ts, shadow, collide) in sorted(S["q"].items(), key=lambda q: q[0]):
        lab = "csx_place_%s_%s_%s" % (place, part, mn[-6:])
        a = have.pop(lab, None)  # a second run refills the actors of the first one
        if a:
            a.get_component_by_class(unreal.InstancedStaticMeshComponent).clear_instances()
            a.modify(True)
        else:
            a = L.eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0, 0, 0))
            a.set_actor_label(lab)
            a.set_folder_path("CitySample/Places/" + place)
            root = sub.k2_gather_subobject_data_for_instance(a)[0]
            sub.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.InstancedStaticMeshComponent, blueprint_context=None))
        c = a.get_component_by_class(unreal.InstancedStaticMeshComponent)
        a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
        c.set_mobility(unreal.ComponentMobility.STATIC)
        c.set_static_mesh(mesh)
        for i, m in enumerate(mats):
            if m:
                c.set_material(i, m)
        c.set_editor_property("cast_shadow", shadow)
        c.set_collision_profile_name("BlockAll" if collide else "NoCollision")
        if part.startswith("invis"):
            c.set_visibility(False)
            c.set_hidden_in_game(True)
            c.set_editor_property("cast_shadow", False)
        c.add_instances(ts, False, True)
        S["dirty"].append(a)
        n += len(ts)
    for lab, a in have.items():
        if "_light" not in lab:
            a.get_component_by_class(unreal.InstancedStaticMeshComponent).clear_instances()
            a.modify(True)
            S["dirty"].append(a)
    log("%d pieces in %d actors; emptied from the last run: %s" % (n, len(S["q"]), [k for k in have if "_light" not in k]))


def light(place, x, y, z, cd, radius):
    S["lights"] += 1
    lab = "csx_place_%s_light%d" % (place, S["lights"])
    a = S["have"].pop(lab, None)
    if a:
        a.modify(True)
        a.set_actor_location(unreal.Vector(x, y, z), False, True)
    else:
        a = L.eas.spawn_actor_from_class(unreal.RectLight, unreal.Vector(x, y, z), unreal.Rotator(roll=0, pitch=-90, yaw=0))
    c = a.get_component_by_class(unreal.RectLightComponent)
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    for k, v in dict(intensity_units=unreal.LightUnits.CANDELAS, intensity=cd, source_width=160.0, source_height=160.0, attenuation_radius=radius,
                     use_temperature=True, temperature=5000.0, cast_shadows=False).items():
        c.set_editor_property(k, v)
    a.set_actor_label(lab)
    a.set_folder_path("CitySample/Places/" + place)
    S["dirty"].append(a)


def lobby(box, cyl, put, M, A0, A1, di0, di1, uc):
    """Reception desk, two lifts, two seating groups on rugs."""
    box("back_tile", M["tile"], A0, A1, di1 - 4, di1 - 1, 18, 288)
    box("desk", M["granite"], uc - 170, uc + 170, di1 - 330, di1 - 265, 18, 108)
    box("desk_top", M["white"], uc - 176, uc + 176, di1 - 336, di1 - 262, 108, 113)
    box("desk_led", M["strip"], uc - 165, uc + 165, di1 - 331.5, di1 - 330, 24, 28)
    for s in (-1, 1):
        for k in (0, 1):
            u = uc + s * (330 + 170 * k)
            box("lift_frame", M["steel"], u - 66, u + 66, di1 - 8, di1 - 3.5, 18, 248)
            box("lift_door", M["alu"], u - 56, u - 0.6, di1 - 10, di1 - 7, 18, 238)
            box("lift_door", M["alu"], u + 0.6, u + 56, di1 - 10, di1 - 7, 18, 238)
        u = uc + s * 520
        d = di0 + 260
        box("rug", M["goods_g"], u - 190, u + 190, d - 150, d + 150, 18, 19.2)
        for q in (-1, 1):  # two facing sofas and a low table
            y = d + q * 105
            box("sofa_seat", M["fabric_d"], u - 105, u + 105, y - 40, y + 40, 30, 60)
            box("sofa_back", M["fabric_d"], u - 105, u + 105, y + q * 40 - 9, y + q * 40 + 9, 30, 98)
            for e in (-1, 1):
                box("sofa_arm", M["fabric_d"], u + e * 112 - 8, u + e * 112 + 8, y - 44, y + 44, 30, 78)
                box("sofa_foot", M["steel"], u + e * 95 - 3, u + e * 95 + 3, y - 30, y + 30, 18, 30)
        box("low_table", M["white"], u - 55, u + 55, d - 28, d + 28, 50, 55)
        box("low_table_leg", M["steel"], u - 45, u + 45, d - 3, d + 3, 19, 50)
        put("round_planter", u + s * 160, di1 - 90, 18, 0)


def build(p, B, M, kit, meshes):
    sign = -1 if p["side"] == "N" else 1
    out = 90.0 if p["side"] == "N" else -90.0
    uc = p.get("uc", (p["bay"][1] + p["bay"][2]) / 2.0)
    A0, A1 = p["room"] or (uc - 750.0, uc + 750.0)
    o0, o1 = uc - p["ow"] / 2.0, uc + p["ow"] / 2.0
    F, T, key = p["f"], p["t"], p["key"]
    di0, di1 = T + 16.0, T + 16.0 + p["rd"]
    rng = random.Random(key)

    def pt(u, d):
        return u, p["plane"] + sign * d

    def box(part, mat, u0, u1, d0, d1, z0, z1, e=0, shadow=True, collide=True):
        x, y = pt((u0 + u1) / 2.0, (d0 + d1) / 2.0)
        add(key, part, meshes[0], [mat], xf(x, y, BASE + (z0 + z1) / 2.0, s=(abs(u1 - u0) / 100.0, abs(d1 - d0) / 100.0, abs(z1 - z0) / 100.0)), shadow, collide)

    def cyl(part, mat, u, d, z0, z1, r, shadow=True):
        x, y = pt(u, d)
        add(key, part, meshes[1], [mat], xf(x, y, BASE + (z0 + z1) / 2.0, s=(r / 50.0, r / 50.0, (z1 - z0) / 100.0)), shadow)

    def put(k, u, d, z, yaw, part=None):
        if k in kit:
            x, y = pt(u, d)
            add(key, part or k, kit[k][0], kit[k][1], xf(x, y, BASE + z, yaw))
        return k in kit

    class Letters:  # what lettering() needs of a batch
        @staticmethod
        def box(part, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, e=0, shadow=False):
            add(key, part, meshes[0], [mat], xf(x, y, z, yaw, pitch, (sx / 100.0, sy / 100.0, sz / 100.0)), shadow, False)

    # shell
    box("floor", M["floor"], A0, A1, T, di1, 8, 18)
    box("floor", M["floor"], o0, o1, F - 6 if F > 200 else 0, T, 8, 18)
    for a, b in ((p["bay"][1], o0 - 4), (o1 + 4, p["bay"][2])):  # stone piers where the shopfront is narrower than Epic's bay
        if b - a > 6:
            box("pier", M["stone"], a, b, F - 6 if F > 200 else 4, T, 0, p["oh"])
    box("ceiling", M["plaster"], A0, A1, T, di1, 288, 300)
    box("wall", M["plaster"], A0 - 15, A0, T, di1 + 15, 8, 300)
    box("wall", M["plaster"], A1, A1 + 15, T, di1 + 15, 8, 300)
    box("wall", M["plaster"], A0, A1, di1, di1 + 15, 8, 300)
    box("wall", M["plaster"], A0, o0, T, di0, 8, 300)
    box("wall", M["plaster"], o1, A1, T, di0, 8, 300)
    if F > 200:  # a deep arcade: its own soffit and side cheeks
        box("soffit", M["metal"], p["bay"][1], p["bay"][2], 60, F, p["oh"] - 12, p["oh"])
    for a, b in ((o0 - 4, o0 + 8), (o1 - 8, o1 + 4)):
        box("jamb", M["metal"], a, b, F - 6, di0, 8, p["oh"])
    box("soffit_in", M["plaster"], o0 + 8, o1 - 8, F + 16, T, 288, 300)
    # shopfront: sign band, dark glass above, mullions, panes, and an open doorway with its two sliding leaves parked to the sides
    box("fascia", M["metal"], o0, o1, F - 6, F + 16, 288, 372)
    if p["oh"] > 385:
        box("upper", M["granite"], o0 + 8, o1 - 8, F + 4, F + 10, 372, p["oh"])
    n = max(4, int(round((o1 - o0 - 16) / 150.0)))
    n += n % 2  # an even number of bays: the door takes the middle two
    w = (o1 - o0 - 16) / n
    for i in range(n + 1):
        u = o0 + 8 + i * w
        top = p["oh"] if p["oh"] > 385 else 372
        if i == n // 2:
            box("mullion", M["metal"], u - 3, u + 3, F, F + 15, 372, top) if top > 380 else None
        else:
            box("mullion", M["metal"], u - 3, u + 3, F, F + 15, 18, top)
        if i < n and i not in (n // 2 - 1, n // 2):
            box("glass", M["glass"], u + 3, u + w - 3, F + 7, F + 8.2, 30, 288, shadow=False)
            box("kick", M["granite"], u + 3, u + w - 3, F + 2, F + 13, 18, 30)
    for s in (-1, 1):
        a, b = sorted((uc + s * (w + 4), uc + s * (2 * w - 4)))
        box("leaf", M["glass"], a, b, F + 17, F + 18.2, 24, 280, shadow=False)
        box("leaf_rail", M["metal"], a, b, F + 16, F + 19.5, 18, 26)
        box("handle", M["steel"], uc + s * (w + 12) - 1.5, uc + s * (w + 12) + 1.5, F + 20, F + 23, 85, 205)
    unit = 5.5
    while B["text_width"](p["name"], unit) > (o1 - o0) - 80:
        unit -= 0.25
    x, y = pt(uc, F - 6)
    B["lettering"](Letters, M, p["name"], x, y, BASE + 330, out, unit, 1.0)
    # inside
    for i in range(5):
        for dd in (0.2, 0.5, 0.8):
            cyl("downlight", M["glow"], A0 + (A1 - A0) * (i + 0.5) / 5, di0 + (di1 - di0) * dd, 287.2, 288, 7, False)
    if p["kind"] == "cafe":
        box("back_tile", M["tile"], A0, A1, di1 - 1.5, di1, 18, 288)
        B["cafe_inside"](box, put, M, A0, A1, di0, di1 - 1.5, uc, out)
        for u in (A0 + 190, A0 + 400, A1 - 400, A1 - 190):
            for d in (di0 + 270, di0 + 480):
                if abs(u - uc) < 200:
                    continue
                cyl("table_base", M["black"], u, d, 18, 20, 22)
                cyl("table_column", M["black"], u, d, 20, 90, 3)
                cyl("table_top", M["white"], u, d, 90, 93, 36)
                put("chair", u - 58, d, 18, 0.0)
                put("chair", u + 58, d, 18, 180.0)
    elif p["kind"] == "shop":
        B["shop_inside"](box, rng, M, A0, A1, di0, di1, uc)
    else:
        lobby(box, cyl, put, M, A0, A1, di0, di1, uc)
    for fu in (0.25, 0.75):
        for fd in (0.3, 0.75):
            x, y = pt(A0 + (A1 - A0) * fu, di0 + (di1 - di0) * fd)
            light(key, x, y, BASE + 284, 9.0, 900.0)
    # the walk: sidewalk, doorway, then the middle of the room
    lane = [pt(uc, -300), pt(uc, F + 60), pt(uc, di0 + 230)]
    return dict(key=key, name=p["name"], kind=p["kind"], door=[round(v) for v in pt(uc, F)], room_m=[(A1 - A0) / 100.0, p["rd"] / 100.0], lane=lane, wall=pt(uc + 200, di1 + 120))


def street(M, meshes):
    """Paving border that closes the ragged edge of Epic's hexagon tiles up to our block line, and a lit canopy along the dark north front."""
    def slab(part, mat, x0, x1, y0, y1, z0, z1, shadow=True, collide=True):
        add("street", part, meshes[0], [mat], xf((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0, s=((x1 - x0) / 100.0, (y1 - y0) / 100.0, (z1 - z0) / 100.0)), shadow, collide)

    W = 320.0
    top = -3777.0
    runs = [("x", -16330, -9850, -10500, -10500 + W), ("x", -16330, -9850, -1500 - W, -1500), ("y", -10500 + W, -6880, -16330, -16330 + W),
            ("y", -5120, -1500 - W, -16330, -16330 + W), ("y", -10500 + W, -1500 - W, -9850 - W, -9850)]
    for ax, a0, a1, b0, b1 in runs:  # 1.6 m flags with 1 cm joints, two rows
        n = max(1, int(round((a1 - a0) / 160.0)))
        st = (a1 - a0) / n
        for i in range(n):
            for j in (0, 1):
                a, b = a0 + i * st + 0.5, a0 + (i + 1) * st - 0.5
                c, d = b0 + j * W / 2 + 0.5, b0 + (j + 1) * W / 2 - 0.5
                box = (a, b, c, d) if ax == "x" else (c, d, a, b)
                slab("border", M["concrete"], *box, top - 24, top)
    slab("cafe_yard", M["concrete"], -15530, -15210, -6950, -5050, top - 24, top - 1)
    slab("canopy", M["metal"], -15150, -10650, -1999, -1790, BASE + 384, BASE + 398)
    slab("canopy_edge", M["steel"], -15150, -10650, -1792, -1786, BASE + 380, BASE + 402)
    slab("canopy_led", M["strip"], -15130, -10670, -1830, -1822, BASE + 382.5, BASE + 384, False, False)
    # Epic's fronts do not stop anyone (their pieces have no blocking shape), so invisible walls stand just behind them
    def wall(x0, x1, y0, y1, part="invis_wall"):
        slab(part, None, x0, x1, y0, y1, -3800, -3100, False, True)

    for x0, x1, y0, y1, ins, gap_n, gap_s in ((-15200, -10600, -5300, -2000, 5, [(-14258, -13358), (-12442, -11542)], []),
                                              (-15295, -13005, -10195, -6905, 480, [], [(-14691, -13891)]),
                                              (-12600, -10600, -10100, -7000, 5, [], [(-12526, -11452)])):
        a0, a1, b0, b1 = x0 + ins, x1 - ins, y0 + ins, y1 - ins
        wall(a0, a0 + 15, b0, b1)
        wall(a1 - 15, a1, b0, b1)
        for gaps, c0, c1 in ((gap_n, b1 - 15, b1), (gap_s, b0, b0 + 15)):
            at = a0
            for g0, g1 in gaps:
                wall(at, g0, c0, c1)
                at = g1
            wall(at, a1, c0, c1)
    # the southwest building's arcade columns: 63 cm to one side of each joint between Epic's column pieces (read off the pictures)
    cols = [(j + 63, -10095) for j in (-14684, -14160, -13635)] + [(j - 63, -7005) for j in (-13615, -14140, -14664)]
    cols += [(-15195, j - 63) for j in (-7507, -8024, -8540, -9057, -9573)] + [(-13105, j + 63) for j in (-9593, -9076, -8560, -8044, -7527)]
    cols += [(x, y) for x in (-15195, -13105) for y in (-10095, -7005)]
    for x, y in cols:
        wall(x - 95, x + 95, y - 95, y + 95, "invis_column")
    for i in range(6):
        light("street", -15150 + 750 * (i + 0.5), -1890, BASE + 380, 14.0, 900.0)


def open_bay(p):
    """Moves Epic's bay (and its shadow decal) out of the doorway; records nothing it cannot put back."""
    got = []
    for a in L.eas.get_all_level_actors():
        if not a.get_actor_label().startswith("csx_bldg_"):
            continue
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            m = c.get_editor_property("static_mesh")
            if not m:
                continue
            nm, b = m.get_name(), m.get_bounding_box()
            prop = "BLDG_Prop" in nm
            if p["bay"][0] not in nm and not prop:
                continue
            for k in range(c.get_instance_count()):
                t = c.get_instance_transform(k, True)
                q = [unreal.MathLibrary.transform_location(t, unreal.Vector(x, y, z)) for x in (b.min.x, b.max.x) for y in (b.min.y, b.max.y) for z in (b.min.z, b.max.z)]
                x0, x1 = min(v.x for v in q), max(v.x for v in q)
                y0, y1 = min(v.y for v in q), max(v.y for v in q)
                near = y0 < p["plane"] + 150 and y1 > p["plane"] - 150 if p["side"] == "N" else y0 < p["plane"] + p["t"] and y1 > p["plane"] - 150
                same = abs(x0 - p["bay"][1]) < 60 and abs(x1 - p["bay"][2]) < 60
                loose = prop and x0 > p["bay"][1] - 20 and x1 < p["bay"][2] + 20 and min(v.z for v in q) < -3800 + p["oh"]
                if near and (same or loose) and t.translation.z > -10000:
                    pos = t.translation
                    got.append([a.get_actor_label(), nm, c.get_name(), k, pos.x, pos.y, pos.z])
                    t.translation = unreal.Vector(pos.x, pos.y, pos.z - DOWN)
                    c.update_instance_transform(k, t, True, False, True)
                    if a not in S["dirty"]:
                        a.modify(True)
                        S["dirty"].append(a)
    if not any(p["bay"][0] in g[1] for g in got):
        raise RuntimeError("bay not found for " + p["key"])
    return got


def closed_fronts(world):
    """Walks the capsule at the middle of every closed side of every building; names what stops it."""
    z, out = -3776.0 + 113, {}
    for n, x0, x1, y0, y1 in (("north", -15200, -10600, -5300, -2000), ("southwest", -15295, -13005, -10195, -6905), ("southeast", -12600, -10600, -10100, -7000)):
        cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        for side, a, b in (("W", (x0 - 200, cy), (cx, cy)), ("E", (x1 + 200, cy), (cx, cy)), ("N", (cx, y1 + 200), (cx, cy)), ("S", (cx, y0 - 200), (cx, cy))):
            h = unreal.SystemLibrary.capsule_trace_single_by_profile(world, unreal.Vector(a[0], a[1], z), unreal.Vector(b[0], b[1], z), 34, 88, "Pawn", False, [], unreal.DrawDebugTrace.NONE, True)
            d = h.to_dict() if h else {}
            act = d.get("hit_actor")
            out[n + " " + side] = "%s, %.1f m in" % (act.get_actor_label(), math.hypot(d["location"].x - a[0], d["location"].y - a[1]) / 100 - 2) if act else "NOTHING STOPS YOU"
    return out


def walk(world, r):
    """Person-sized capsule from the sidewalk to the middle of the room. Returns what it bumps into."""
    hits = []
    z = -3776.0 + 90 + 25  # 25 cm clearance under it: what a character steps over
    for a, b in zip(r["lane"][:-1], r["lane"][1:]):
        h = unreal.SystemLibrary.capsule_trace_multi_by_profile(world, unreal.Vector(a[0], a[1], z), unreal.Vector(b[0], b[1], z), 34, 88, "Pawn", False, [], unreal.DrawDebugTrace.NONE, True)
        for q in h or []:
            d = q.to_dict()
            act, comp = d.get("hit_actor"), d.get("component")
            if d.get("blocking_hit"):
                hits.append("%s / %s at %s" % (act.get_actor_label() if act else "?", comp.get_name() if comp else "?", [round(v) for v in d["impact_point"].to_tuple()]))
    def first(a, b):  # what stops a person on this line, if anything
        h = unreal.SystemLibrary.capsule_trace_single_by_profile(world, unreal.Vector(a[0], a[1], z), unreal.Vector(b[0], b[1], z), 34, 88, "Pawn", False, [], unreal.DrawDebugTrace.NONE, True)
        d = h.to_dict() if h else {}
        return d["hit_actor"].get_actor_label() if d.get("hit_actor") else None
    walls = first(r["lane"][-1], r["wall"])
    f = unreal.SystemLibrary.line_trace_single_by_profile(world, unreal.Vector(r["lane"][-1][0], r["lane"][-1][1], z), unreal.Vector(r["lane"][-1][0], r["lane"][-1][1], z - 300), "Pawn", False, [], unreal.DrawDebugTrace.NONE, True)
    floor = f.to_dict() if f else {}
    return dict(blocked_by=hits, back_wall_stops_you=walls, floor=floor["hit_actor"].get_actor_label() if floor.get("hit_actor") else None, floor_z=round(floor["impact_point"].z, 1) if floor.get("impact_point") else None)


S["t"], S["phase"] = time.time(), "warm"


def end(m):
    log(m)
    if "h" in S:
        unreal.unregister_slate_post_tick_callback(S["h"])
    if os.environ.get("CITYSAMPLE_QUIT") == "1":
        unreal.SystemLibrary.quit_editor()


def tick(_dt):
    try:
        age = time.time() - S["t"]
        world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
        if S["phase"] == "warm" and age > 15:
            S["phase"] = "busy"
            S["have"] = {a.get_actor_label(): a for a in L.eas.get_all_level_actors() if a.get_actor_label().startswith("csx_place_")}
            before = json.load(open(OUT + "/places.json"))["epic_pieces_moved_down_200000cm"] if S["have"] else None
            B = borrow()
            M = {k: unreal.load_asset("/Game/City/Shops/M_CAF_" + v) for k, v in MATS.items()}
            M["concrete"] = unreal.load_asset("/Game/City/StreetLife/M_Lifex_PlanterConcrete") or M["stone"]
            gone = [k for k, v in M.items() if not v]
            if gone:
                raise RuntimeError("missing materials: %s" % gone)
            kit = B["load_kit"](M)
            meshes = (unreal.load_asset(CUBE), unreal.load_asset(CYL))
            S["res"], S["moved"] = [], []
            for p in PLACES:
                if before is None:
                    S["moved"] += open_bay(p)
                S["res"].append(build(p, B, M, kit, meshes))
            S["moved"] = before or S["moved"]
            street(M, meshes)
            flush()
            S["phase"], S["t"] = "settle", time.time()
        elif S["phase"] == "settle" and age > 8:
            S["phase"] = "busy"
            for r in S["res"]:
                r["walk"] = walk(world, r)
                log("%s: %s" % (r["name"], r["walk"]))
            fronts = closed_fronts(world)
            log("closed fronts: %s" % fronts)
            json.dump(dict(places=S["res"], closed_fronts=fronts, epic_pieces_moved_down_200000cm=S["moved"]), open(OUT + "/places.json", "w"), indent=1)
            pk = {a.get_outermost().get_name(): a.get_outermost() for a in S["dirty"]}
            wrong = [q for q in pk if "L_Downtown_CitySample_Test" not in q]
            if wrong:
                return end("STOPPED, would save outside the test level: " + str(wrong[:3]))
            end("saved %d packages: %s" % (len(pk), unreal.EditorLoadingAndSavingUtils.save_packages(list(pk.values()), False)))
    except Exception:
        end(traceback.format_exc())


try:
    if not unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(LEVEL):
        raise RuntimeError("could not load " + LEVEL)
    unreal.SystemLibrary.execute_console_command(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(), "t.IdleWhenNotForeground 0")
    S["t"] = time.time()
    S["h"] = unreal.register_slate_post_tick_callback(tick)
except Exception:
    end(traceback.format_exc())
