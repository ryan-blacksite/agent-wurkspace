"""28. city_vehicles (prefix vehx_, folder City/Vehicles).

Ryan (Dec 11): "It doesn't replace the good stuff we recently did, right? I want it to start building out empty areas."
Ryan (Dec 12): "We need to use MuseSpark."

Job (unreal/Jobs/SWARM.md, word for word): More cars driving in lanes and parked along the kerbs, plus city buses
at the shelters job 27 makes (place stops every ~250 m on the avenues and match them later if 27 isn't in yet),
taxis, delivery vans, a few motorbikes. Reuse the car part builders (bay_cars_detail.py) and add new bodies only
where needed, in the same look (whites, silvers, greys, blacks). Where: carriageways of the grid streets, cross
streets and avenues only, never on sidewalks, crossings or the Paseo; leave intersections clear. Gaps only: check
each car against trafx_ / carx_ with the clear check.

Builds (additions only): instanced sedans/SUVs driving in lanes and parked at kerbs, white taxis with lit roof
signs, delivery vans, 12 m city buses pulled in beside every job 27 shelter, and a few
motorbikes with riders -- all on grid carriageways, clear-checked and claimed so trafx_/carx_ gaps are respected.

Run: py "Scripts/city_vehicles.py"
"""

import math
import os
import random
import sys
import traceback

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import unreal

import city_clear
import city_plan

PREFIX = "vehx_"
FOLDER = "City/Vehicles"

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

LOG_LINES = []


def log(msg):
    print(msg)
    LOG_LINES.append(str(msg))


rng = random.Random(28028)

PARTS = {}
COUNTS = {"car": 0, "taxi": 0, "van": 0, "bus": 0, "bike": 0, "skipped": 0, "noground": 0}
CLEAR = None
MESH_MAT = {}

CUBE = "/Engine/BasicShapes/Cube"
SPHERE = "/Engine/BasicShapes/Sphere"
CYL = "/Engine/BasicShapes/Cylinder"
TYRE_MESH = "/Game/Bay/CarsDetail/SM_CarsDetail_Tyre"
RIM_MESH = "/Game/Bay/CarsDetail/SM_CarsDetail_Rim"

CROSS_Y = [(y0, y1) for (_, _, y0, y1) in city_plan.CROSS_STREETS]
AVE_X = [(x0, x1) for (x0, x1, _, _) in city_plan.AVENUES]


def blocked_span(v, spans, pad):
    for (a, b) in spans:
        if a - pad < v < b + pad:
            return True
    return False


def put(parts, key, car, lx, ly, lz, L_=100.0, W_=100.0, H_=100.0):
    c = math.cos(math.radians(car["yaw"]))
    s = math.sin(math.radians(car["yaw"]))
    x = car["x"] + c * lx - s * ly
    y = car["y"] + s * lx + c * ly
    t = unreal.Transform(unreal.Vector(x, y, car["z"] + lz),
                         unreal.Rotator(roll=0.0, pitch=0.0, yaw=car["yaw"]),
                         unreal.Vector(L_ / 100.0, W_ / 100.0, H_ / 100.0))
    parts.setdefault(key, []).append(t)


def build_car(parts, car, kind, colour):            # kind "sedan"/"suv", colour "w"/"s"/"k"/"b"
    wr = {"sedan": 33.0, "suv": 36.0}[kind]
    put(parts, "body_%s_%s" % (kind, colour), car, 0, 0, 0)
    put(parts, "glass_%s" % kind, car, 0, 0, 0)
    put(parts, "trim_%s" % kind, car, 0, 0, 0)
    for s in (-1.0, 1.0):
        ly = s * (91.0 - 24.0 / 2.0)
        for lx in (-130.0, 130.0):
            put(parts, "tyre", car, lx, ly, wr, 2 * wr, 24.0, 2 * wr)
            put(parts, "rim", car, lx, ly, wr, 2 * wr, 24.0, 2 * wr)
    hx, hz, hh = {"sedan": (213.0, 62.0, 8.0), "suv": (213.5, 72.0, 9.0)}[kind]
    tz, th = {"sedan": (64.0, 8.0), "suv": (76.0, 12.0)}[kind]
    for ly in (-42.0, 42.0):
        put(parts, "head", car, hx, ly, hz, 6.0, 30.0, hh)
        put(parts, "tail", car, -214.5, ly, tz, 4.0, 30.0, th)


def build_bus(parts, car, colour):
    # 12 m x 2.55 m city bus: paint shell, proud glass band + ends, roof pod, 2 axles, lights.
    put(parts, "bus_body_%s" % colour, car, 0, 0, 200.0, 1200.0, 255.0, 280.0)
    put(parts, "bus_glass", car, -40.0, 0.0, 275.0, 1000.0, 259.0, 90.0)
    put(parts, "bus_glass", car, 598.0, 0.0, 260.0, 8.0, 235.0, 100.0)
    put(parts, "bus_glass", car, -598.0, 0.0, 270.0, 8.0, 235.0, 80.0)
    put(parts, "bus_pod", car, -100.0, 0.0, 352.0, 220.0, 130.0, 22.0)
    for lx in (400.0, -380.0):
        for s in (-1.0, 1.0):
            put(parts, "tyre", car, lx, s * 112.5, 50.0, 100.0, 30.0, 100.0)
            put(parts, "rim", car, lx, s * 112.5, 50.0, 100.0, 30.0, 100.0)
    for s in (-1.0, 1.0):
        put(parts, "head", car, 601.0, s * 70.0, 120.0, 10.0, 40.0, 25.0)
        put(parts, "tail", car, -601.0, s * 70.0, 140.0, 8.0, 40.0, 25.0)


def build_van(parts, car, colour):
    # 5.5 m x 2 m x 2.4 m delivery van: paint box, proud windshield band, roof vent, lights.
    put(parts, "van_body_%s" % colour, car, 0, 0, 140.0, 550.0, 200.0, 240.0)
    put(parts, "van_glass", car, 246.0, 0.0, 205.0, 60.0, 204.0, 85.0)
    put(parts, "van_vent", car, -100.0, 0.0, 268.0, 80.0, 80.0, 15.0)
    for lx in (175.0, -175.0):
        for s in (-1.0, 1.0):
            put(parts, "tyre", car, lx, s * 87.0, 40.0, 80.0, 26.0, 80.0)
            put(parts, "rim", car, lx, s * 87.0, 40.0, 80.0, 26.0, 80.0)
    for s in (-1.0, 1.0):
        put(parts, "head", car, 276.0, s * 60.0, 90.0, 8.0, 30.0, 20.0)
        put(parts, "tail", car, -276.0, s * 60.0, 110.0, 6.0, 30.0, 20.0)


def build_bike(parts, car, colour, helmet):
    # 2.1 m motorbike with a simple rider (torso + helmet), single track wheels.
    for lx in (75.0, -75.0):
        put(parts, "tyre", car, lx, 0.0, 30.0, 60.0, 14.0, 60.0)
        put(parts, "rim", car, lx, 0.0, 30.0, 60.0, 14.0, 60.0)
    put(parts, "bike_frame", car, 0, 0, 65.0, 150.0, 14.0, 14.0)
    put(parts, "bike_tank_%s" % colour, car, 28.0, 0.0, 95.0, 48.0, 30.0, 26.0)
    put(parts, "bike_seat", car, -32.0, 0.0, 92.0, 45.0, 26.0, 12.0)
    put(parts, "bike_frame", car, 68.0, 0.0, 70.0, 10.0, 10.0, 70.0)
    put(parts, "bike_frame", car, 66.0, 0.0, 112.0, 10.0, 44.0, 8.0)
    put(parts, "bike_pipe", car, 10.0, -14.0, 40.0, 70.0, 12.0, 12.0)
    put(parts, "head", car, 80.0, 0.0, 100.0, 6.0, 16.0, 16.0)
    put(parts, "tail", car, -82.0, 0.0, 95.0, 4.0, 14.0, 12.0)
    put(parts, "bike_rider", car, -25.0, 0.0, 130.0, 42.0, 36.0, 62.0)
    put(parts, "bike_helmet_%s" % helmet, car, -22.0, 0.0, 174.0, 30.0, 30.0, 30.0)


def spawn_isms(parts, mesh_mat):                    # mesh_mat: key -> (mesh path, material asset)
    so = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    for key in sorted(parts):
        mesh, mat = mesh_mat[key]
        a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
        a.set_actor_label(PREFIX + key)
        a.set_folder_path(FOLDER)
        root = so.k2_gather_subobject_data_for_instance(a)[0]
        res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                   new_class=unreal.InstancedStaticMeshComponent, blueprint_context=None))
        handle = res[0] if isinstance(res, tuple) else res
        comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
        comp.set_static_mesh(unreal.load_asset(mesh))
        comp.set_material(0, mat)
        a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the ISM or PIE aborts
        comp.set_mobility(unreal.ComponentMobility.STATIC)
        comp.add_instances(list(parts[key]), False, True)


def load_assets():
    paint = {
        "w": unreal.load_asset("/Game/Bay/CarsDetail/M_CarsDetail_Paint_w"),
        "s": unreal.load_asset("/Game/Bay/CarsDetail/M_CarsDetail_Paint_s"),
        "k": unreal.load_asset("/Game/Bay/CarsDetail/M_CarsDetail_Paint_k"),
        "b": unreal.load_asset("/Game/Bay/CarsDetail/M_CarsDetail_Paint_b"),
    }
    glass = unreal.load_asset("/Game/Bay/CarsDetail/M_Bay_CarGlass")
    trim = unreal.load_asset("/Game/Bay/CarsDetail/M_CarsDetail_Trim")
    tyre = unreal.load_asset("/Game/Bay/CarsDetail/M_CarsDetail_Tyre")
    rim = unreal.load_asset("/Game/Bay/CarsDetail/M_CarsDetail_Rim")
    head = unreal.load_asset("/Game/Bay/CarsDetail/M_CarsDetail_Head")
    tail = unreal.load_asset("/Game/Bay/CarsDetail/M_CarsDetail_Tail")
    for kind in ("sedan", "suv"):
        for c in "wskb":
            MESH_MAT["body_%s_%s" % (kind, c)] = (
                "/Game/Bay/CarsDetail/SM_CarsDetail_Body_" + kind, paint[c])
        MESH_MAT["glass_" + kind] = ("/Game/Bay/CarsDetail/SM_CarsDetail_Glass_" + kind, glass)
        MESH_MAT["trim_" + kind] = ("/Game/Bay/CarsDetail/SM_CarsDetail_Trim_" + kind, trim)
    MESH_MAT["tyre"] = (TYRE_MESH, tyre)
    MESH_MAT["rim"] = (RIM_MESH, rim)
    MESH_MAT["head"] = (CUBE, head)
    MESH_MAT["tail"] = (CUBE, tail)
    MESH_MAT["taxi_sign"] = (CUBE, head)   # lit roof sign
    for c in "wsk":
        MESH_MAT["bus_body_" + c] = (CUBE, paint[c])
        MESH_MAT["van_body_" + c] = (CUBE, paint[c])
        MESH_MAT["bike_tank_" + c] = (CUBE, paint[c])
    MESH_MAT["bus_glass"] = (CUBE, glass)
    MESH_MAT["bus_pod"] = (CYL, paint["s"])
    MESH_MAT["van_glass"] = (CUBE, glass)
    MESH_MAT["van_vent"] = (CYL, trim)
    MESH_MAT["bike_frame"] = (CUBE, trim)
    MESH_MAT["bike_seat"] = (CUBE, trim)
    MESH_MAT["bike_rider"] = (CUBE, paint["k"])
    MESH_MAT["bike_pipe"] = (CUBE, rim)
    for c in "wk":
        MESH_MAT["bike_helmet_" + c] = (SPHERE, paint[c])


def _box(x, y, yaw, L, W, z, H):
    if yaw in (90.0, 270.0):
        hx, hy = W / 2.0, L / 2.0
    else:
        hx, hy = L / 2.0, W / 2.0
    return (x - hx, x + hx, y - hy, y + hy, z, z + H)


def _grounded(x, y, what):
    z = CLEAR.ground(x, y)
    if z is None:
        log("skip %s: no ground" % what)
        COUNTS["noground"] += 1
    return z


def pick_colour(pool="wskb"):
    r = rng.random()
    if pool == "wsk":
        if r < 0.45:
            return "w"
        if r < 0.75:
            return "s"
        return "k"
    if r < 0.40:
        return "w"
    if r < 0.70:
        return "s"
    if r < 0.95:
        return "k"
    return "b"


def place_car(x, y, yaw, kind, colour):
    z = _grounded(x, y, "car %s/%s at (%.0f, %.0f)" % (kind, colour, x, y))
    if z is None:
        return False
    x0, x1, y0, y1, z0, z1 = _box(x, y, yaw, 430.0, 184.0, z, 210.0)
    if not CLEAR.is_clear(x0, x1, y0, y1, z0, z1,
                          what="car %s/%s at (%.0f, %.0f)" % (kind, colour, x, y)):
        COUNTS["skipped"] += 1
        return False
    car = {"x": x, "y": y, "z": z, "yaw": yaw}
    build_car(PARTS, car, kind, colour)
    CLEAR.claim(x0, x1, y0, y1, z0, z1)
    COUNTS["car"] += 1
    return True


def place_taxi(x, y, yaw):
    # White sedan with a lit roof sign. Sign straddles the roof so it reads whatever the mesh roof height is.
    z = _grounded(x, y, "taxi at (%.0f, %.0f)" % (x, y))
    if z is None:
        return False
    x0, x1, y0, y1, z0, z1 = _box(x, y, yaw, 430.0, 184.0, z, 210.0)
    if not CLEAR.is_clear(x0, x1, y0, y1, z0, z1, what="taxi at (%.0f, %.0f)" % (x, y)):
        COUNTS["skipped"] += 1
        return False
    car = {"x": x, "y": y, "z": z, "yaw": yaw}
    build_car(PARTS, car, "sedan", "w")
    put(PARTS, "taxi_sign", car, 20.0, 0.0, 152.0, 46.0, 22.0, 18.0)
    CLEAR.claim(x0, x1, y0, y1, z0, z1)
    COUNTS["taxi"] += 1
    return True


def place_van(x, y, yaw):
    z = _grounded(x, y, "van at (%.0f, %.0f)" % (x, y))
    if z is None:
        return False
    x0, x1, y0, y1, z0, z1 = _box(x, y, yaw, 560.0, 205.0, z, 300.0)
    if not CLEAR.is_clear(x0, x1, y0, y1, z0, z1, what="van at (%.0f, %.0f)" % (x, y)):
        COUNTS["skipped"] += 1
        return False
    build_van(PARTS, {"x": x, "y": y, "z": z, "yaw": yaw}, pick_colour("wsk"))
    CLEAR.claim(x0, x1, y0, y1, z0, z1)
    COUNTS["van"] += 1
    return True


def place_bus(x, y, yaw):
    z = _grounded(x, y, "bus at (%.0f, %.0f)" % (x, y))
    if z is None:
        return False
    x0, x1, y0, y1, z0, z1 = _box(x, y, yaw, 1210.0, 260.0, z, 380.0)
    if not CLEAR.is_clear(x0, x1, y0, y1, z0, z1, what="bus at (%.0f, %.0f)" % (x, y)):
        COUNTS["skipped"] += 1
        return False
    build_bus(PARTS, {"x": x, "y": y, "z": z, "yaw": yaw}, pick_colour("wsk"))
    CLEAR.claim(x0, x1, y0, y1, z0, z1)
    COUNTS["bus"] += 1
    return True


def place_bike(x, y, yaw):
    z = _grounded(x, y, "bike at (%.0f, %.0f)" % (x, y))
    if z is None:
        return False
    x0, x1, y0, y1, z0, z1 = _box(x, y, yaw, 220.0, 60.0, z, 220.0)
    if not CLEAR.is_clear(x0, x1, y0, y1, z0, z1, what="bike at (%.0f, %.0f)" % (x, y)):
        COUNTS["skipped"] += 1
        return False
    build_bike(PARTS, {"x": x, "y": y, "z": z, "yaw": yaw},
               pick_colour("wsk"), "w" if rng.random() < 0.5 else "k")
    CLEAR.claim(x0, x1, y0, y1, z0, z1)
    COUNTS["bike"] += 1
    return True


def pick_driving(outer):
    # Buses stay in the outer (kerb) lanes; bikes are rare; otherwise mix cars/taxis/vans.
    if COUNTS["bus"] < 40 and outer and rng.random() < 0.10:
        return "bus"
    r = rng.random()
    if r < 0.14 and COUNTS["taxi"] < 90:
        return "taxi"
    if r < 0.26 and COUNTS["van"] < 70:
        return "van"
    if r < 0.285 and COUNTS["bike"] < 14:
        return "bike"
    return "car"


def drop(kind, x, y, yaw):
    if kind == "bus":
        place_bus(x, y, yaw)
    elif kind == "taxi":
        place_taxi(x, y, yaw)
    elif kind == "van":
        place_van(x, y, yaw)
    elif kind == "bike":
        place_bike(x, y, yaw)
    else:
        kind2 = "suv" if rng.random() < 0.30 else "sedan"
        place_car(x, y, yaw, kind2, pick_colour())


def build_driving():
    # Drive on the right, as street_traffic.py does (+y is to the right of +x): avenues go north (yaw 90)
    # on the west half and south (yaw 270) on the east half.
    for ai, (ax0, ax1, _ay0, _ay1) in enumerate(city_plan.AVENUES):
        xc0 = ax0 + city_plan.SIDEWALK
        lanes = [xc0 + 250.0 + 187.5 + 375.0 * i for i in range(4)]
        for li, lx in enumerate(lanes):
            yaw = 90.0 if li < 2 else 270.0
            outer = li in (0, 3)
            y = -36000.0 + ((ai * 1300.0 + li * 977.0) % 4200.0)
            while True:
                y += 4200.0 + rng.random() * 2200.0
                if y > 24000.0:
                    break
                if blocked_span(y, CROSS_Y, 1100.0):
                    continue
                drop(pick_driving(outer), lx + (rng.random() - 0.5) * 120.0, y, yaw)
    # Cross streets run along x: westbound (yaw 180) on the low-y half, eastbound (yaw 0) on the high-y half.
    for ci, (_cx0, _cx1, cy0, cy1) in enumerate(city_plan.CROSS_STREETS):
        yc0 = cy0 + city_plan.SIDEWALK
        lanes = [yc0 + 250.0 + 187.5 + 375.0 * i for i in range(4)]
        for li, ly in enumerate(lanes):
            yaw = 180.0 if li < 2 else 0.0
            outer = li in (0, 3)
            x = -54000.0 + ((ci * 1700.0 + li * 613.0) % 4200.0)
            while True:
                x += 4200.0 + rng.random() * 2200.0
                if x > -8000.0:
                    break
                if blocked_span(x, AVE_X, 1100.0):
                    continue
                drop(pick_driving(outer), x, ly + (rng.random() - 0.5) * 120.0, yaw)


def shelter_stops():
    """Where job 27 (city_furniture.shelter_pass) puts its bus shelters: mid-block between the cross streets,
    the even gaps on each avenue's west sidewalk and the odd gaps on its east sidewalk."""
    cuts = sorted((c[2], c[3]) for c in city_plan.CROSS_STREETS)
    mids = [(cuts[i][1] + cuts[i + 1][0]) / 2.0 for i in range(len(cuts) - 1)]
    for (ax0, ax1, ay0, ay1) in city_plan.AVENUES:
        for k, y in enumerate(mids):
            if ay0 < y < ay1:
                yield ax0, ax1, y, k % 2 == 0


def build_bus_stops():
    # A bus pulled in at the kerb beside every job 27 shelter, heading with the traffic on that side.
    for ax0, ax1, y, west in shelter_stops():
        if west:
            place_bus(ax0 + city_plan.SIDEWALK + 160.0, y, 90.0)
        else:
            place_bus(ax1 - city_plan.SIDEWALK - 160.0, y, 270.0)


def build_bikes(target=10, max_tries=400):
    # A few motorbikes in the moving lanes. The 2.5% share in pick_driving landed none on the PC run, so place a
    # fixed number here, with their own seed so the rest of the layout doesn't depend on how many tries it took.
    brng = random.Random(28029)
    tries = 0
    while COUNTS["bike"] < target and tries < max_tries:
        tries += 1
        li = brng.randrange(4)
        if brng.random() < 0.5:
            ax0, _ax1, _ay0, _ay1 = brng.choice(city_plan.AVENUES)
            x = ax0 + city_plan.SIDEWALK + 250.0 + 187.5 + 375.0 * li
            y = brng.uniform(-36000.0, 24000.0)
            if blocked_span(y, CROSS_Y, 1100.0):
                continue
            place_bike(x, y, 90.0 if li < 2 else 270.0)
        else:
            _cx0, _cx1, cy0, _cy1 = brng.choice(city_plan.CROSS_STREETS)
            x = brng.uniform(-54000.0, -8000.0)
            y = cy0 + city_plan.SIDEWALK + 250.0 + 187.5 + 375.0 * li
            if blocked_span(x, AVE_X, 1100.0):
                continue
            place_bike(x, y, 180.0 if li < 2 else 0.0)
    log("city_vehicles: %d motorbikes in %d tries" % (COUNTS["bike"], tries))


def build_parked():
    # Kerb parking, parallel to the street, with gaps; buses at stops win via the clear check + claims.
    for ai, (ax0, ax1, _ay0, _ay1) in enumerate(city_plan.AVENUES):
        xc0 = ax0 + city_plan.SIDEWALK
        xc1 = ax1 - city_plan.SIDEWALK
        for px, yaw in ((xc0 + 150.0, 90.0), (xc1 - 150.0, 270.0)):
            y = -34000.0 + ((ai * 2100.0 + px) % 1800.0)
            while True:
                y += 1500.0 + rng.random() * 900.0
                if y > 24000.0:
                    break
                if rng.random() < 0.35:
                    continue
                if blocked_span(y, CROSS_Y, 900.0):
                    continue
                r = rng.random()
                if r < 0.80:
                    kind2 = "suv" if rng.random() < 0.30 else "sedan"
                    place_car(px, y, yaw, kind2, pick_colour())
                elif r < 0.95:
                    place_van(px, y, yaw)
                else:
                    place_taxi(px, y, yaw)
    for ci, (_cx0, _cx1, cy0, cy1) in enumerate(city_plan.CROSS_STREETS):
        yc0 = cy0 + city_plan.SIDEWALK
        yc1 = cy1 - city_plan.SIDEWALK
        for py, yaw in ((yc0 + 150.0, 180.0), (yc1 - 150.0, 0.0)):
            x = -54000.0 + ((ci * 1500.0 + py) % 1800.0)
            while True:
                x += 1500.0 + rng.random() * 900.0
                if x > -8000.0:
                    break
                if rng.random() < 0.35:
                    continue
                if blocked_span(x, AVE_X, 900.0):
                    continue
                r = rng.random()
                if r < 0.80:
                    kind2 = "suv" if rng.random() < 0.30 else "sedan"
                    place_car(x, py, yaw, kind2, pick_colour())
                elif r < 0.95:
                    place_van(x, py, yaw)
                else:
                    place_taxi(x, py, yaw)


def main():
    log("city_vehicles: start (prefix %s, folder %s)" % (PREFIX, FOLDER))
    acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    removed = 0
    for label, a in list(acts.items()):
        if label.startswith(PREFIX):
            try:
                eas.destroy_actor(a)
                removed += 1
            except Exception as ex:
                log("destroy failed for %s: %s" % (label, ex))
    log("city_vehicles: removed %d actors with prefix %s" % (removed, PREFIX))

    global CLEAR
    CLEAR = city_clear.Clearance(own_prefix=PREFIX, log=log)

    load_assets()
    build_bus_stops()
    build_driving()
    build_bikes()
    build_parked()
    spawn_isms(PARTS, MESH_MAT)
    n_inst = sum(len(v) for v in PARTS.values())
    log("city_vehicles: done: %d part actors, %d instances, counts %s" % (len(PARTS), n_inst, dict(COUNTS)))


try:
    main()
except Exception:
    log("city_vehicles ERROR:\n" + traceback.format_exc())
finally:
    txt = os.path.splitext(__file__)[0] + ".txt"
    with open(txt, "w") as fh:
        fh.write("\n".join(LOG_LINES) + "\n")
    print("city_vehicles: log wrote %s" % txt)
