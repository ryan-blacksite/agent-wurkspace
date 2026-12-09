"""bay_cars_detail: detailed cars on the city streets (job 3 of the office swarm).

Request (SWARM.md, job 3): "Detailed cars on the streets".
Builds a modern car at each old box-car spot of the bay city (the 53 cars of bay_cars_body_car_b|k|r|s|w|y, with their
bay_cars_cabs): a three-box sedan body (hood, greenhouse, trunk) with bumpers at each end, dark glass with sloped
windscreen and rear window, four dark tyres with mid-grey steel rims touching the road, small emissive headlights and
red tail lights. About one car in four is a taller
SUV (random.Random(11)). Every part is instanced: one actor per part per body colour.

Removes: bay_cars_body_car_b, _k, _r, _s, _w, _y and bay_cars_cabs. Their transforms and body materials are read first and
written to bay_cars_detail.json next to this script, so a re-run rebuilds from that cache (the old actors are gone then).
Actors carry the label prefix carx_ and sit in folder Bay/CarsDetail. Never saves.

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


def make_mat(name, rgb, rough, emit=None, base=None):
    """Reuses /Game/Bay/<name> when it exists (the bay materials); otherwise makes it in Bay/CarsDetail.
    emit: emissive strength multiplier (lights). base: the base colour when it differs from rgb."""
    if emit is None:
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


def plate(parts, key, car, a, b, width, thick=3.0):
    """A flat glass plate from point a to point b, each (x, z) in car-local cm (pitch follows the slope)."""
    (xa, za), (xb, zb) = a, b
    dx, dz = xb - xa, zb - za
    pitch = math.degrees(math.atan2(dz, dx))
    if pitch > 90.0:
        pitch -= 180.0
    elif pitch <= -90.0:
        pitch += 180.0
    put(parts, key, car, (xa + xb) / 2.0, 0.0, (za + zb) / 2.0, math.hypot(dx, dz) + 1.0, width, thick, pitch=pitch)


def build_car(parts, car, suv, body_key):
    """Three-box profile along the car's length LEN (centred on 0): hood, greenhouse, trunk. SUVs: taller roof, longer
    cabin, short rear overhang with no trunk step. Bumpers close the ends; no pitched pieces."""
    if suv:
        cab0, roof_top, rear_top, roof0, roof1 = -0.38 * LEN, 168.0, 110.0, -140.0, 40.0
    else:
        cab0, roof_top, rear_top, roof0, roof1 = -0.28 * LEN, 142.0, 98.0, -90.0, 60.0
    hood0 = 0.22 * LEN                   # start of the hood
    hood_top = 92.0
    nose0 = HALF - BUMPER_DEPTH          # the bumpers take the last 12 cm at each end
    tail0 = -nose0
    wr = 36.0 if suv else 33.0           # wheel radius: the tyre touches the road at ROAD
    bk = ("body", body_key)
    cab_top = 62.0                       # top of the cabin base block
    # body colour: cabin base, hood, trunk / rear, roof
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
    # dark glass: cabin core, windscreen and rear window on sloped plates
    glass_top = roof_top - 8.0
    gx0, gx1 = cab0 + 10.0, hood0 - 5.0
    put(parts, "glass", car, (gx0 + gx1) / 2.0, 0.0, (60.0 + glass_top) / 2.0, gx1 - gx0, 146.0, glass_top - 60.0)
    plate(parts, "glass", car, (hood0, hood_top), (roof1, roof_top - 1.0), 146.0)     # windscreen
    plate(parts, "glass", car, (roof0, roof_top - 1.0), (cab0, rear_top), 146.0)      # rear window
    # four tyres touching the road, rims 55% of the tyre across and 1 cm proud of each tyre face
    for ly in (-84.0, 84.0):
        for lx in (-125.0, 125.0):
            put(parts, "tyre", car, lx, ly, wr, 2 * wr, 2 * wr, 26.0, roll=90.0)
            put(parts, "rim", car, lx, ly, wr, 2 * wr * 0.55, 2 * wr * 0.55, 28.0, roll=90.0)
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

    rng = random.Random(SEED)
    parts = {}
    suvs = 0
    for car in cars:
        suv = rng.random() < SUV_SHARE
        suvs += int(suv)
        build_car(parts, car, suv, car["mat"])
    log(f"built geometry for {len(cars)} cars ({suvs} SUVs)")

    mesh_mat = {
        "glass": (CUBE, make_mat("M_Bay_CarGlass", (0.012, 0.016, 0.02), 0.08)),
        "tyre": (CYL, make_mat("M_Bay_car_k", (0.02, 0.02, 0.025), 0.5)),
        "rim": (CYL, make_mat("M_Bay_Steel", (0.18, 0.19, 0.2), 0.35)),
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
