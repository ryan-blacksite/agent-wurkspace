"""bay_cars_detail: detailed cars on the city streets (job 3 of the office swarm).

Request (SWARM.md, job 3): "Detailed cars on the streets".
Builds a modern car at each old box-car spot of the bay city (the 53 cars of bay_cars_body_car_b|k|r|s|w|y, with their
bay_cars_cabs): a three-box sedan body (hood, greenhouse, trunk) with bumpers at each end, a greenhouse with sloped
windscreen and rear window (one extruded trapezoid in dark glass), four dark tyres with dark steel rims touching the road,
small emissive headlights and red tail lights. About one car in four is a taller SUV (random.Random(11)).
Cars closer than (LEN + LEN) / 2 + 80 cm along a row are pushed apart, or dropped when the push is too large.
Every part is instanced: one actor per part per body colour, plus the greenhouse, tyres, rims and lights.

Removes: bay_cars_body_car_b, _k, _r, _s, _w, _y and bay_cars_cabs. Their transforms and body materials are read first and
written to bay_cars_detail.json next to this script, so a re-run rebuilds from that cache (the old actors are gone then).
The spacing pass works on a copy of the cached positions, so the cache stays the raw data.
Actors carry the label prefix carx_ and sit in folder Bay/CarsDetail. New assets only in /Game/Bay/CarsDetail.
Never saves.

Run in the live editor:
    py "Scripts/bay_cars_detail.py"
Log: bay_cars_detail.txt next to this script.
"""
import json
import math
import os
import random
import traceback

import unreal

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
GS = unreal.GeometryScript_Primitives

BASE = os.path.splitext(os.path.abspath(__file__))[0]
LOG_PATH = BASE + ".txt"
CACHE_PATH = BASE + ".json"

PREFIX = "carx_"
FOLDER = "Bay/CarsDetail"
GAME = "/Game/Bay"
EMIT_DIR = "/Game/Bay/CarsDetail"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
ROAD = -3800.0           # street surface z (world)
BODY_BOTTOM = 22.0       # underside of the body above the road, cm
LEN = 430.0              # car length, cm (centred on 0)
HALF = LEN / 2.0
BODY_W = 180.0           # body width, cm
BUMPER_DEPTH = 12.0      # bumper depth at each end, cm
GLASS_HALF_W = 73.0      # greenhouse half width, cm
SPACE_EXTRA = 80.0       # cm added to (LEN + LEN) / 2 between neighbours in a row
ROW_GAP = 60.0           # cars whose y differ by less than this are in one row
MAX_PUSH = 600.0         # a car pushed further than this is dropped
SUV_SHARE = 0.25
SEED = 11
EXPECT_CARS = 53
OLD_BODIES = ["bay_cars_body_car_b", "bay_cars_body_car_k", "bay_cars_body_car_r",
              "bay_cars_body_car_s", "bay_cars_body_car_w", "bay_cars_body_car_y"]
OLD_CABS = "bay_cars_cabs"

L = []


def log(msg):
    L.append(str(msg))
    print(str(msg))


def mat_path(m):
    return m.get_path_name().split(".")[0]


def destroy_prefix():
    n = 0
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith(PREFIX):
            eas.destroy_actor(a)
            n += 1
    return n


def read_old(acts):
    """Every old body instance: centre x, y, yaw and body material path. Also counts the cabs as a cross-check."""
    cars = []
    for label in OLD_BODIES:
        for c in acts[label].get_components_by_class(unreal.InstancedStaticMeshComponent):
            m = c.get_material(0)
            path = mat_path(m) if m is not None else GAME + "/M_Bay_car_w"
            for i in range(c.get_instance_count()):
                t = c.get_instance_transform(i, True)
                cars.append({"x": t.translation.x, "y": t.translation.y,
                             "yaw": round(t.rotation.rotator().yaw) % 360,
                             "mat": path, "from": label})
    cab_n = 0
    for c in acts[OLD_CABS].get_components_by_class(unreal.InstancedStaticMeshComponent):
        cab_n += c.get_instance_count()
    cars.sort(key=lambda d: (d["x"], d["y"]))
    log(f"read old: {len(cars)} bodies, {cab_n} cabs")
    if len(cars) != EXPECT_CARS or cab_n != EXPECT_CARS:
        log(f"WARNING: expected {EXPECT_CARS} bodies and cabs")
    return cars


def write_cache(cars):
    with open(CACHE_PATH, "w", encoding="utf-8") as f:
        json.dump({"note": "car centres, yaw and body material read from the bay_cars_body_* actors", "cars": cars},
                  f, indent=1)
    log(f"cached {len(cars)} cars to {CACHE_PATH}")


def read_cache():
    with open(CACHE_PATH, encoding="utf-8") as f:
        return json.load(f)["cars"]


def spread_rows(cars):
    """Keeps neighbours apart along each row. Cars with the same yaw and y within ROW_GAP form a row; sorted along the
    row, a car closer than (LEN + LEN) / 2 + SPACE_EXTRA to the previous one is pushed forward to that distance, and is
    dropped when the push is more than MAX_PUSH. Works on copies: the cache keeps the raw positions."""
    need = (LEN + LEN) / 2.0 + SPACE_EXTRA
    by_yaw = {}
    for c in cars:
        by_yaw.setdefault(c["yaw"], []).append(dict(c))
    dropped, pushed, rows_n = 0, 0, 0
    for yaw, group in by_yaw.items():
        group.sort(key=lambda c: c["y"])
        rows, row = [], []
        for c in group:
            if row and c["y"] - row[-1]["y"] > ROW_GAP:
                rows.append(row)
                row = []
            row.append(c)
        if row:
            rows.append(row)
        rows_n += len(rows)
        rad = math.radians(yaw)
        dx, dy = math.cos(rad), math.sin(rad)
        for row in rows:
            row.sort(key=lambda c: c["x"] * dx + c["y"] * dy)
            prev = None
            for c in row:
                along = c["x"] * dx + c["y"] * dy
                if prev is not None and along < prev + need:
                    push = prev + need - along
                    if push > MAX_PUSH:
                        c["drop"] = True
                        dropped += 1
                        continue
                    c["x"] += push * dx
                    c["y"] += push * dy
                    pushed += 1
                    along = prev + need
                prev = along
    kept = [c for lst in by_yaw.values() for c in lst if not c.get("drop")]
    log(f"spacing: {rows_n} rows, need {need:.0f} cm between neighbours: pushed {pushed} cars, "
        f"dropped {dropped} of {len(cars)}")
    return kept


def make_mat(name, rgb, rough, emit=None, base=None, metal=0.0):
    """Reuses /Game/Bay/<name> when it exists and no emission or metal is asked for (the bay materials); otherwise makes
    it in Bay/CarsDetail. emit: emissive strength multiplier (lights). base: base colour when it differs from rgb."""
    if emit is None and metal == 0.0:
        m = unreal.load_asset(f"{GAME}/{name}")
        if m is not None:
            return m
    m = unreal.load_asset(f"{EMIT_DIR}/{name}") or tools.create_asset(name, EMIT_DIR, unreal.Material,
                                                                      unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    b = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -600, 0)
    bc = base if base is not None else rgb
    b.set_editor_property("constant", unreal.LinearColor(bc[0], bc[1], bc[2], 1.0))
    mel.connect_material_property(b, "", MP.MP_BASE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -600, 200)
    r.set_editor_property("r", rough)
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    if metal:
        mt = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -600, 300)
        mt.set_editor_property("r", metal)
        mel.connect_material_property(mt, "", MP.MP_METALLIC)
    if emit:
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -600, 400)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * emit, rgb[1] * emit, rgb[2] * emit, 1.0))
        mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def put(parts, key, car, lx, ly, lz, L_, W_, H_, pitch=0.0, roll=0.0):
    """One part in car-local cm (forward +x, left +y, up +z from the road) -> one world transform.
    L_, W_, H_ are the part's size along its own axes (cubes: 100 cm at scale 1; cylinders: 100 cm across and tall)."""
    c = math.cos(math.radians(car["yaw"]))
    s = math.sin(math.radians(car["yaw"]))
    x = car["x"] + c * lx - s * ly
    y = car["y"] + s * lx + c * ly
    t = unreal.Transform(unreal.Vector(x, y, ROAD + lz),
                         unreal.Rotator(roll=roll, pitch=pitch, yaw=car["yaw"]),
                         unreal.Vector(L_ / 100.0, W_ / 100.0, H_ / 100.0))
    parts.setdefault(key, []).append(t)


def cabin_profile(suv):
    """Side profile of the car in car-local (x, z) cm. Base of the greenhouse at 60 (inside the cabin block), the roof
    shorter than the base, sloped windscreen (front) and rear window (back)."""
    if suv:
        cab0, roof_top, rear_top, roof0, roof1 = -0.38 * LEN, 168.0, 110.0, -140.0, 20.0
    else:
        cab0, roof_top, rear_top, roof0, roof1 = -0.28 * LEN, 142.0, 98.0, -90.0, 40.0
    hood0 = 0.22 * LEN
    glass_top = roof_top - 8.0
    poly = [(cab0, 60.0), (hood0, 60.0), (roof1, glass_top), (roof0, glass_top), (cab0, rear_top)]
    return {"cab0": cab0, "roof_top": roof_top, "rear_top": rear_top, "roof0": roof0, "roof1": roof1,
            "hood0": hood0, "glass_top": glass_top, "poly": poly}


def signed_area(pts):
    return 0.5 * sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1]
                     for i in range(len(pts)))


def build_cabin_mesh(name, pts):
    """A static mesh /Game/Bay/CarsDetail/SM_CarsDetail_<name>: the side profile (x forward, z up, car-local cm) extruded
    across the car's width. Built the same way as floor_overlaps_fix.py (GeometryScript extrude, then a new asset)."""
    if signed_area(pts) < 0:
        pts = pts[::-1]
    local = [unreal.Vector2D(u, v) for u, v in pts]
    dm = unreal.DynamicMesh()
    # roll 90 maps the polygon's y to world z and extrudes along -y; the origin sits at +half width so the
    # extrusion covers -GLASS_HALF_W .. +GLASS_HALF_W
    rot = unreal.Rotator(roll=90.0, pitch=0.0, yaw=0.0).quaternion()
    xf = unreal.Transform(location=unreal.Vector(0.0, GLASS_HALF_W, 0.0), rotation=rot,
                          scale=unreal.Vector(1.0, 1.0, 1.0))
    GS.append_simple_extrude_polygon(dm, unreal.GeometryScriptPrimitiveOptions(), xf, local, 2 * GLASS_HALF_W, 0, True)
    path = f"{EMIT_DIR}/SM_CarsDetail_{name}"
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        unreal.EditorAssetLibrary.delete_asset(path)
    opts = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    opts.set_editor_property("enable_collision", False)
    opts.set_editor_property("enable_recompute_normals", True)
    opts.set_editor_property("enable_recompute_tangents", True)
    res = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, path, opts)
    mesh = res[0] if isinstance(res, (tuple, list)) else res
    if not isinstance(mesh, unreal.StaticMesh):
        raise RuntimeError(f"cabin mesh {name} not made: {res}")
    log(f"cabin mesh {path}: {len(pts)}-sided profile across {2 * GLASS_HALF_W:.0f} cm")
    return path


def build_car(parts, car, suv, body_key):
    """Three-box profile along the car's length LEN (centred on 0): hood, greenhouse, trunk. SUVs: taller roof, longer
    cabin, short rear overhang with no trunk step. Bumpers close the ends; no pitched pieces."""
    cp = cabin_profile(suv)
    cab0, roof_top, rear_top, roof0, roof1 = cp["cab0"], cp["roof_top"], cp["rear_top"], cp["roof0"], cp["roof1"]
    hood0 = cp["hood0"]
    hood_top = 92.0
    nose0 = HALF - BUMPER_DEPTH          # the bumpers take the last 12 cm at each end
    tail0 = -nose0
    wr = 36.0 if suv else 33.0           # wheel radius: the tyre touches the road at ROAD
    bk = ("body", body_key)
    cab_top = 62.0                       # top of the cabin base block
    # body colour: cabin base, hood, trunk / rear, roof (shorter than the greenhouse base)
    put(parts, bk, car, (cab0 + hood0) / 2.0, 0.0, (BODY_BOTTOM + cab_top) / 2.0, hood0 - cab0, BODY_W,
        cab_top - BODY_BOTTOM)
    put(parts, bk, car, (hood0 + nose0) / 2.0, 0.0, (BODY_BOTTOM + hood_top) / 2.0, nose0 - hood0, BODY_W,
        hood_top - BODY_BOTTOM)
    put(parts, bk, car, (tail0 + cab0) / 2.0, 0.0, (BODY_BOTTOM + rear_top) / 2.0, cab0 - tail0, BODY_W,
        rear_top - BODY_BOTTOM)
    put(parts, bk, car, (roof0 + roof1) / 2.0, 0.0, roof_top - 3.75, roof1 - roof0, 148.0, 7.5)
    # bumpers: per end a bumper 10 cm below the body top, 8 cm narrower, and a narrower lower lip
    for bx, top in ((nose0 + BUMPER_DEPTH / 2.0, hood_top - 10.0), (tail0 - BUMPER_DEPTH / 2.0, rear_top - 10.0)):
        put(parts, bk, car, bx, 0.0, (32.0 + top) / 2.0, BUMPER_DEPTH, BODY_W - 8.0, top - 32.0)
        put(parts, bk, car, bx, 0.0, 27.0, BUMPER_DEPTH, BODY_W - 20.0, 10.0)
    # dark glass greenhouse: one extruded trapezoid (mesh per type), at the car's origin
    put(parts, "cabin_suv" if suv else "cabin_sedan", car, 0.0, 0.0, 0.0, 100.0, 100.0, 100.0)
    # four tyres touching the road, rims 65% of the tyre across (recessed 2 cm into the tyre face)
    for ly in (-84.0, 84.0):
        for lx in (-125.0, 125.0):
            put(parts, "tyre", car, lx, ly, wr, 2 * wr, 2 * wr, 26.0, roll=90.0)
            # tyre faces at ly +- 13; rim is 4 cm thick, its outer face 2 cm inside the tyre face
            face = ly + math.copysign(13.0, ly) - math.copysign(2.0 + 2.0, ly)
            put(parts, "rim", car, lx, face, wr, 2 * wr * 0.65, 2 * wr * 0.65, 4.0, roll=90.0)
    # small lights on the nose and the tail
    hz = 50.0 if suv else 46.0
    for ly in (-55.0, 55.0):
        put(parts, "head", car, HALF - 1.0, ly, hz, 4.0, 24.0, 8.0)
        put(parts, "tail", car, -HALF + 1.0, ly, hz, 4.0, 26.0, 7.0)


def spawn_isms(parts, mesh_mat):
    so = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    for key in sorted(parts, key=str):
        ts = parts[key]
        if isinstance(key, tuple):
            label = "body_" + key[1].split("/")[-1].replace("M_Bay_", "")
            mesh, mat = CUBE, unreal.load_asset(key[1])
        else:
            label = key
            mesh, mat = mesh_mat[key]
        if mat is None:
            raise RuntimeError(f"material missing for {label}")
        a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
        root = so.k2_gather_subobject_data_for_instance(a)[0]
        res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                                                 new_class=unreal.InstancedStaticMeshComponent,
                                                                 blueprint_context=None))
        handle = res[0] if isinstance(res, tuple) else res
        comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
        comp.set_static_mesh(unreal.load_asset(mesh))
        comp.set_material(0, mat)
        comp.set_editor_property("cast_shadow", True)
        comp.set_mobility(unreal.ComponentMobility.STATIC)
        comp.add_instances(list(ts), False, True)
        a.set_actor_label(PREFIX + label)
        a.set_folder_path(FOLDER)
        log(f"  {PREFIX + label}: {len(ts)} instances")


def main():
    acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    log(f"destroyed {destroy_prefix()} old {PREFIX}* actors")
    acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    have = [lb for lb in OLD_BODIES + [OLD_CABS] if lb in acts]
    if len(have) == len(OLD_BODIES) + 1:
        cars = read_old(acts)
        write_cache(cars)                       # cached before anything is removed
        for lb in have:
            eas.destroy_actor(acts[lb])
        log(f"removed {len(have)} old actors: {', '.join(have)}")
    elif not have and os.path.exists(CACHE_PATH):
        cars = read_cache()
        log(f"re-run: old actors already removed, rebuilding {len(cars)} cars from {CACHE_PATH}")
    else:
        raise RuntimeError(f"old car actors incomplete ({len(have)} of {len(OLD_BODIES) + 1} present) and no cache: "
                           "positions are lost, nothing built")

    cars = spread_rows(cars)

    rng = random.Random(SEED)
    parts = {}
    suvs = 0
    for car in cars:
        suv = rng.random() < SUV_SHARE
        suvs += int(suv)
        build_car(parts, car, suv, car["mat"])
    log(f"built geometry for {len(cars)} cars ({suvs} SUVs)")

    glass = make_mat("M_Bay_CarGlass", (0.012, 0.016, 0.02), 0.08)
    mesh_mat = {
        "cabin_sedan": (build_cabin_mesh("Cabin_Sedan", cabin_profile(False)["poly"]), glass),
        "cabin_suv": (build_cabin_mesh("Cabin_SUV", cabin_profile(True)["poly"]), glass),
        "tyre": (CYL, make_mat("M_Bay_car_k", (0.02, 0.02, 0.025), 0.5)),
        "rim": (CYL, make_mat("M_CarsDetail_Rim", (0.35, 0.35, 0.35), 0.35, metal=1.0)),
        "head": (CUBE, make_mat("M_CarsDetail_Head", (1.0, 0.95, 0.8), 0.3, emit=12.0, base=(0.03, 0.03, 0.03))),
        "tail": (CUBE, make_mat("M_CarsDetail_Tail", (1.0, 0.05, 0.03), 0.3, emit=8.0, base=(0.03, 0.02, 0.02))),
    }
    spawn_isms(parts, mesh_mat)
    log(f"made {len(parts)} instanced actors in {FOLDER}")


try:
    main()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}")
    log(traceback.format_exc())
finally:
    with open(LOG_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
