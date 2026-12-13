"""bay_cars_detail: detailed cars on the city streets (job 3; photoreal pass job 108, edited in place).

Request (SWARM.md, job 3): "Detailed cars on the streets".
Builds a modern car at each old box-car spot of the bay city (the 53 cars of bay_cars_body_car_b|k|r|s|w|y, with their
bay_cars_cabs). About one car in four is a taller SUV (random.Random(11)).

Photoreal pass (job 108, Wave 2 layer 3 "detail and props"; Dec 13 note: "job 3 replaces the old box cars
(bay_cars_body_car_*, bay_cars_cabs) by its own design; that stays. Don't stop the script; do the photoreal pass on
the cars it builds (body shape, glass, wheels, lights)"). Same label prefix carx_, same folder Bay/CarsDetail, same
car spots, same sedan/SUV mix and body colours. The builders improved in street_traffic.py (job 20) are reused here:
  - body: the side profile (sloped nose and hood, beltline, short boot, round wheel arches) is cut by the plan
    outline (tapered, chamfered nose and tail) AND by a front view (sill chamfer, straight flanks, shoulders tucked
    in towards the beltline), so it is shaped from the front too, not a slab. The roof panel is cut to the
    glasshouse shape and unioned into the body. Glossy clear-coat paint in the old colour.
  - glass: a glasshouse narrower than the body, raked A and C pillars, narrower at the windscreen and the rear
    window in plan, tucked in towards the roof in front view: tinted glass under a roof, not a box.
  - trim: black wheel-arch flares round every arch, wheel-arch liners, sill strips, bumper bands, a dark grille and
    the door mirrors.
  - wheels: ring tyres (annulus) at 32 segments round a recessed rim (dish, five spokes, hub), touching the road.
  - lights: head and tail lenses sized to the car, a thin white DRL strip on each headlight lens and a slim
    tail-light bar joining the two rear lights (small emissive pieces, no light actors).
  - number plates front and rear.
  Every part is a real generated mesh (no engine cubes): the lights are lens meshes and the plates are real-sized
  meshes placed at unit scale (fix 188: they were scaled down twice, so they came out as flat strips).
Every car spot is checked first with the shared city_clear.Clearance (own prefix carx_): a spot whose box is not
clear, or whose ground is not the street, is skipped and logged. Cars that overlap (each car an oriented rectangle,
60 cm clear gap) are moved along their own heading, or dropped when 600 cm is not enough. Every part is instanced:
one actor per part type (bodies also per colour), about 20 actors.

Removes: bay_cars_body_car_b, _k, _r, _s, _w, _y and bay_cars_cabs (job 3's documented removes, kept by the Dec 13
re-issue note). Their transforms and body materials are read first and written to bay_cars_detail.json next to this
script, so a re-run rebuilds from that cache (the old actors are gone then). The overlap pass works on copies of the
cached positions, so the cache stays the raw data.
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
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
GS = unreal.GeometryScript_Primitives
MQ = unreal.GeometryScript_MeshQueries

BASE = os.path.splitext(os.path.abspath(__file__))[0]
LOG_PATH = BASE + ".txt"
CACHE_PATH = BASE + ".json"

PREFIX = "carx_"
FOLDER = "Bay/CarsDetail"
GAME = "/Game/Bay"
EMIT_DIR = "/Game/Bay/CarsDetail"      # every asset this script makes
ROAD = -3800.0           # street surface z (world)
LEN = 430.0              # car length, cm (centred on 0)
HALF = LEN / 2.0
BODY_HALF_W = 90.0       # body half width, cm
GLASS_HALF_W = 76.0      # greenhouse half width, cm
AXLE_X = 130.0           # wheel centres at +-AXLE_X along the car
TYRE_W = 24.0            # tyre width, cm
TYRE_FACE = BODY_HALF_W + 1.0   # outer tyre face, 1 cm proud of the body side
RIM_SHARE = 0.65         # rim diameter / tyre diameter
FOOT_W = 2.0 * TYRE_FACE + 2.0  # footprint width of a car for the overlap test
MARGIN = 60.0            # clear gap kept between two cars' footprints, cm
MOVE_STEP = 10.0
MAX_MOVE = 600.0         # a car that needs more than this is dropped
SUV_SHARE = 0.25
SEED = 11
EXPECT_CARS = 53
OLD_BODIES = ["bay_cars_body_car_b", "bay_cars_body_car_k", "bay_cars_body_car_r",
              "bay_cars_body_car_s", "bay_cars_body_car_w", "bay_cars_body_car_y"]
OLD_CABS = "bay_cars_cabs"
# body colours of the old box cars (tower_city_bay.py) -> glossy paint: (base colour, metallic)
PAINT = {"w": ((0.58, 0.58, 0.57), 0.15), "k": ((0.012, 0.012, 0.014), 0.5), "r": ((0.28, 0.012, 0.015), 0.2),
         "b": ((0.012, 0.035, 0.14), 0.5), "s": ((0.30, 0.31, 0.32), 0.7), "y": ((0.62, 0.42, 0.03), 0.3)}
PAINT_ROUGH = 0.2

# Per car type, in car-local cm (x forward, z up from the road). "top": the upper outline of the body side from tail
# to nose (the underside with the wheel arches is added by body_profile). "glass": greenhouse side profile, its base
# sunk into the body. "roof": roof panel side profile, sitting on the glass. "head" / "tail": light centre x, z and
# height. "grille": z range of the grille on the nose. "gh": grille half width. "hy" / "lw": head and tail light
# offset from the centre and their width. "mir": door mirror x, z. "plate": front, rear number plate z.
KINDS = {
    "sedan": {
        "wr": 33.0, "ra": 38.0, "z0": 22.0,
        "top": [(-205.0, 22.0), (-215.0, 36.0), (-215.0, 72.0), (-211.0, 88.0), (-198.0, 95.0), (-128.0, 98.0),
                (88.0, 96.0), (150.0, 90.0), (190.0, 81.0), (209.0, 68.0), (215.0, 56.0), (215.0, 36.0),
                (205.0, 22.0)],
        "glass": [(-132.0, 92.0), (92.0, 90.0), (30.0, 137.0), (-72.0, 137.0)],
        "roof": [(-74.0, 135.5), (32.0, 135.5), (29.0, 141.0), (-20.0, 142.5), (-70.0, 141.0)],
        "head": (213.0, 62.0, 8.0), "tail": (-214.5, 64.0, 8.0), "grille": (38.0, 52.0),
        "gh": 34.0, "hy": 42.0, "lw": 30.0, "mir": (62.0, 95.0), "plate": (45.0, 48.0),
    },
    "suv": {
        "wr": 36.0, "ra": 41.0, "z0": 26.0,
        "top": [(-206.0, 26.0), (-215.0, 40.0), (-215.0, 84.0), (-212.0, 106.0), (-204.0, 112.0), (100.0, 110.0),
                (150.0, 105.0), (192.0, 95.0), (210.0, 80.0), (215.0, 64.0), (215.0, 40.0), (206.0, 26.0)],
        "glass": [(-206.0, 104.0), (104.0, 104.0), (48.0, 164.0), (-186.0, 164.0)],
        "roof": [(-188.0, 162.5), (50.0, 162.5), (47.0, 169.0), (-60.0, 171.0), (-184.0, 169.0)],
        "head": (213.5, 72.0, 9.0), "tail": (-214.5, 76.0, 12.0), "grille": (42.0, 60.0),
        "gh": 34.0, "hy": 42.0, "lw": 30.0, "mir": (96.0, 108.0), "plate": (50.0, 54.0),
    },
}

# how GeometryScript's extrude behaves here; checked once by calibrate() on a small test piece
SIDE_ROLL = -90.0        # roll that turns the polygon plane upright: polygon (u, v) -> car (x, z)
SIDE_DIR = -1.0          # the extrusion then runs along car y * SIDE_DIR
WIND = 1.0               # sign of the polygon area that gives outward-facing triangles
FRONT_YAW = 90.0         # front-view profiles (y, z) extruded along x: yaw on top of SIDE_ROLL
FRONT_D = -1.0           # direction of that extrusion along x
FRONT_OK = True          # False when calibrate_front() finds no orientation that fits

# spot check (city_clear) and clearance of a car's box
CAR_MARGIN = 20.0        # cm kept clear round a car's footprint
CAR_H = 180.0            # cm above the road: the tallest part of a car
GROUND_TOL = 120.0       # a spot more than this above/below the street is not a street spot
WATER_Z = -3750.0        # bay surface: ground there is water, not a street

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


# ---------------------------------------------------------------- overlap pass (2D, oriented rectangles)

def rects_overlap(a, b, hl, hw):
    """Separating-axis test for two cars as oriented rectangles with half length hl and half width hw."""
    ax, ay = math.cos(math.radians(a["yaw"])), math.sin(math.radians(a["yaw"]))
    bx, by = math.cos(math.radians(b["yaw"])), math.sin(math.radians(b["yaw"]))
    dx, dy = b["x"] - a["x"], b["y"] - a["y"]
    for ux, uy in ((ax, ay), (-ay, ax), (bx, by), (-by, bx)):
        ra = hl * abs(ux * ax + uy * ay) + hw * abs(-ux * ay + uy * ax)
        rb = hl * abs(ux * bx + uy * by) + hw * abs(-ux * by + uy * bx)
        if abs(dx * ux + dy * uy) >= ra + rb - 1e-6:
            return False
    return True


def resolve_overlaps(cars):
    """Each car is an oriented rectangle LEN x FOOT_W grown by MARGIN / 2 on every side, so two cars that pass keep a
    clear gap of MARGIN. In cache order, a car that overlaps an earlier (kept) car is moved along its own heading in
    MOVE_STEP steps (the shortest move, forward or backward) to the first spot clear of every kept car; a car with no
    clear spot within MAX_MOVE is dropped. Works on copies: the cache keeps the raw positions."""
    hl = LEN / 2.0 + MARGIN / 2.0
    hw = FOOT_W / 2.0 + MARGIN / 2.0
    kept, moved, dropped = [], 0, 0
    for i, src in enumerate(cars):
        c = dict(src)
        hits = [k for k in kept if rects_overlap(c, k, hl, hw)]
        if hits:
            hx, hy = math.cos(math.radians(c["yaw"])), math.sin(math.radians(c["yaw"]))
            who = ", ".join(f"#{k['i']} ({k['x']:.0f}, {k['y']:.0f}, yaw {k['yaw']})" for k in hits)
            found = None
            for n in range(1, int(MAX_MOVE / MOVE_STEP) + 1):
                for sign in (1.0, -1.0):
                    d = sign * n * MOVE_STEP
                    t = dict(c, x=c["x"] + hx * d, y=c["y"] + hy * d)
                    if not any(rects_overlap(t, k, hl, hw) for k in kept):
                        found = (d, t)
                        break
                if found:
                    break
            if found is None:
                dropped += 1
                log(f"  overlap: car #{i} ({c['x']:.0f}, {c['y']:.0f}, yaw {c['yaw']}) hits {who}: "
                    f"no clear spot within {MAX_MOVE:.0f} cm along its heading, DROPPED")
                continue
            d, t = found
            log(f"  overlap: car #{i} ({c['x']:.0f}, {c['y']:.0f}, yaw {c['yaw']}) hits {who}: "
                f"moved {d:+.0f} cm along its heading to ({t['x']:.0f}, {t['y']:.0f})")
            c = t
            moved += 1
        c["i"] = i
        kept.append(c)
    left = sum(1 for p in range(len(kept)) for q in range(p) if rects_overlap(kept[p], kept[q], hl, hw))
    log(f"overlap pass: footprint {LEN:.0f} x {FOOT_W:.0f} cm + {MARGIN:.0f} cm gap: moved {moved}, dropped {dropped} "
        f"of {len(cars)}, {len(kept)} kept, {left} overlapping pairs left")
    return kept


# ---------------------------------------------------------------- materials

def make_mat(name, rgb, rough, emit=None, base=None, metal=0.0, coat=False):
    """Makes (or rebuilds) /Game/Bay/CarsDetail/<name>. emit: emissive strength multiplier (lights). base: base colour
    when it differs from rgb. coat: clear-coat paint (falls back to plain gloss when the pin is missing)."""
    m = unreal.load_asset(f"{EMIT_DIR}/{name}") or tools.create_asset(name, EMIT_DIR, unreal.Material,
                                                                      unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    b = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -600, 0)
    bc = base if base is not None else rgb
    b.set_editor_property("constant", unreal.LinearColor(bc[0], bc[1], bc[2], 1.0))
    mel.connect_material_property(b, "", MP.MP_BASE_COLOR)
    coat_ok = False
    if coat:
        try:
            pin0 = [getattr(MP, n) for n in dir(MP) if n.upper().replace("_", "") in ("MPCUSTOMDATA0", "MPCLEARCOAT")]
            pin1 = [getattr(MP, n) for n in dir(MP) if n.upper().replace("_", "") in ("MPCUSTOMDATA1", "MPCLEARCOATROUGHNESS")]
            if not pin0 or not pin1:
                raise RuntimeError("no clear-coat pins in unreal.MaterialProperty")
            m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_CLEAR_COAT)
            c1 = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -600, 500)
            c1.set_editor_property("r", 1.0)
            mel.connect_material_property(c1, "", pin0[0])
            c2 = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -600, 600)
            c2.set_editor_property("r", 0.03)
            mel.connect_material_property(c2, "", pin1[0])
            coat_ok = True
        except Exception as e:  # noqa: BLE001
            log(f"  note: {name}: no clear coat, glossy metallic paint instead ({e})")
    if coat and not coat_ok:
        rough = min(rough, 0.2)         # without the clear layer the base itself has to be glossy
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


def paint_mat(old_path):
    """Clear-coat gloss in the colour of the old body material (by its name); an unknown one is used as it is."""
    key = old_path.split("M_Bay_car_")[-1]
    if key in PAINT:
        rgb, metal = PAINT[key]
        return key, make_mat(f"M_CarsDetail_Paint_{key}", rgb, PAINT_ROUGH, metal=metal, coat=True)
    log(f"WARNING: no paint colour for {old_path}, using that material unchanged")
    return old_path.split("/")[-1].replace("M_Bay_", ""), unreal.load_asset(old_path)


# ---------------------------------------------------------------- meshes (GeometryScript)

def signed_area(pts):
    return 0.5 * sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1]
                     for i in range(len(pts)))


def bounds(dm):
    b = MQ.get_mesh_bounding_box(dm)
    return (b.min.x, b.min.y, b.min.z), (b.max.x, b.max.y, b.max.z)


def bounds_text(dm):
    try:
        lo, hi = bounds(dm)
        return f"x {lo[0]:.1f}..{hi[0]:.1f}, y {lo[1]:.1f}..{hi[1]:.1f}, z {lo[2]:.1f}..{hi[2]:.1f}"
    except Exception as e:  # noqa: BLE001
        return f"bounds not read ({e})"


def volume(dm):
    res = MQ.get_mesh_volume_area(dm)
    return float(res[1]) if isinstance(res, (tuple, list)) else float(res)


def transform(loc, roll=0.0, yaw=0.0):
    """unreal.Transform wants a Rotator for rotation (a Quat raises "Cannot nativize 'Quat' as 'Rotator'")."""
    return unreal.Transform(location=unreal.Vector(loc[0], loc[1], loc[2]),
                            rotation=unreal.Rotator(roll=roll, pitch=0.0, yaw=yaw),
                            scale=unreal.Vector(1.0, 1.0, 1.0))


def extrude(dm, pts, xf, height):
    """Appends the polygon (in the xy plane of xf) extruded by height along xf's +z."""
    if (signed_area(pts) < 0) != (WIND < 0):
        pts = pts[::-1]
    GS.append_simple_extrude_polygon(dm, unreal.GeometryScriptPrimitiveOptions(), xf,
                                     [unreal.Vector2D(u, v) for u, v in pts], height, 0, True)


def side(dm, pts, half_w, y_mid=0.0):
    """Side profile (x forward, z up) extruded across the car, centred on the car's width: y_mid - half_w ..
    y_mid + half_w. The polygon plane is turned upright by SIDE_ROLL; the extrusion then runs along y * SIDE_DIR, so
    it starts at the far side."""
    extrude(dm, pts, transform((0.0, y_mid - SIDE_DIR * half_w, 0.0), SIDE_ROLL), 2.0 * half_w)


def plan(dm, pts, z0, z1):
    """Plan outline (x forward, y left) extruded upward from z0 to z1."""
    extrude(dm, pts, transform((0.0, 0.0, z0)), z1 - z0)


def box(dm, x0, x1, half_w, z0, z1):
    plan(dm, [(x0, -half_w), (x1, -half_w), (x1, half_w), (x0, half_w)], z0, z1)


def calibrate():
    """Checks on a small test piece which roll stands a side profile upright (z up, not lying down or upside down),
    which way the extrusion then runs across the car, and which polygon winding gives a mesh that is not inside-out
    (positive volume). Sets SIDE_ROLL, SIDE_DIR and WIND; keeps the defaults when the mesh cannot be measured."""
    global SIDE_ROLL, SIDE_DIR, WIND
    tri = [(0.0, 0.0), (40.0, 0.0), (0.0, 30.0)]      # counter-clockwise, 40 along x, 30 up
    try:
        chosen = None
        for roll in (-90.0, 90.0):
            dm = unreal.DynamicMesh()
            GS.append_simple_extrude_polygon(dm, unreal.GeometryScriptPrimitiveOptions(),
                                             transform((0.0, 0.0, 0.0), roll),
                                             [unreal.Vector2D(u, v) for u, v in tri], 10.0, 0, True)
            lo, hi = bounds(dm)
            upright = hi[2] > 29.0 and lo[2] > -1.0 and hi[0] > 39.0 and lo[0] > -1.0
            log(f"calibrate: roll {roll:+.0f}: test piece x {lo[0]:.1f}..{hi[0]:.1f}, y {lo[1]:.1f}..{hi[1]:.1f}, "
                f"z {lo[2]:.1f}..{hi[2]:.1f} -> {'upright' if upright else 'not upright'}")
            if upright and chosen is None:
                chosen = (roll, -1.0 if lo[1] < -5.0 else 1.0, dm)
        if chosen is None:
            log(f"WARNING: calibrate: neither roll stands the profile upright; keeping roll {SIDE_ROLL:+.0f}")
            return
        SIDE_ROLL, SIDE_DIR = chosen[0], chosen[1]
        try:
            vol = volume(chosen[2])
            if vol < 0.0:
                WIND = -1.0
            log(f"calibrate: test piece volume {vol:.0f} (6000 expected) -> polygons wound "
                f"{'counter-clockwise' if WIND > 0 else 'clockwise'}")
        except Exception as e:  # noqa: BLE001
            log(f"calibrate: volume not read ({e}); polygons wound counter-clockwise")
        log(f"calibrate: side profiles use roll {SIDE_ROLL:+.0f}, extruded along y * {SIDE_DIR:+.0f}")
    except Exception as e:  # noqa: BLE001
        log(f"WARNING: calibrate failed ({e}); keeping roll {SIDE_ROLL:+.0f}, y * {SIDE_DIR:+.0f}")


def calibrate_front():
    """Finds the yaw (on top of SIDE_ROLL) and extrusion direction that put a (y, z) polygon upright in the yz plane,
    extruded along x, from a small test piece. FRONT_OK False when none does (the front-view cuts are then skipped)."""
    global FRONT_YAW, FRONT_D, FRONT_OK
    tri = [(0.0, 0.0), (40.0, 0.0), (0.0, 30.0)]
    FRONT_OK = False
    for yaw in (90.0, -90.0):
        for d in (-SIDE_DIR, SIDE_DIR):
            try:
                dm = unreal.DynamicMesh()
                GS.append_simple_extrude_polygon(dm, unreal.GeometryScriptPrimitiveOptions(),
                                                 transform((-d * 5.0, 0.0, 0.0), SIDE_ROLL, yaw),
                                                 [unreal.Vector2D(u, v) for u, v in tri], 10.0, 0, True)
                lo, hi = bounds(dm)
            except Exception as e:  # noqa: BLE001
                log(f"calibrate front: yaw {yaw:+.0f} dir {d:+.0f} failed ({e})")
                continue
            ok = (lo[1] > -1.0 and hi[1] > 39.0 and lo[2] > -1.0 and hi[2] > 29.0
                  and abs(lo[0] + 5.0) < 1.0 and abs(hi[0] - 5.0) < 1.0)
            log(f"calibrate front: yaw {yaw:+.0f} dir {d:+.0f}: x {lo[0]:.1f}..{hi[0]:.1f}, y {lo[1]:.1f}..{hi[1]:.1f}, "
                f"z {lo[2]:.1f}..{hi[2]:.1f} -> {'ok' if ok else 'no'}")
            if ok:
                FRONT_YAW, FRONT_D, FRONT_OK = yaw, d, True
                return
    log("WARNING: calibrate front: no orientation fits; bodies keep constant width (no tumblehome)")


def front(dm, pts, half_len, x_mid=0.0):
    """Front-view profile (y, z) extruded along x over x_mid +- half_len."""
    extrude(dm, pts, transform((x_mid - FRONT_D * half_len, 0.0, 0.0), SIDE_ROLL, FRONT_YAW), 2.0 * half_len)


def boolean(a, b, op):
    """Applies a GeometryScript boolean of b into a (a is changed in place)."""
    bo = unreal.GeometryScriptMeshBooleanOptions()
    bo.set_editor_property("fill_holes", True)
    bo.set_editor_property("simplify_output", True)
    bo.set_editor_property("simplify_planar_tolerance", 0.01)
    ident = transform((0.0, 0.0, 0.0))
    unreal.GeometryScript_MeshBooleans.apply_mesh_boolean(a, ident, b, ident, op, bo)


def arch(cx, wr, ra, z0, n=12):
    """Wheel-arch points from the front foot to the rear foot of a circle (centre cx, wr; radius ra) cut at z0."""
    a0 = math.asin((z0 - wr) / ra)
    out = []
    for k in range(n + 1):
        a = a0 + (math.pi - 2.0 * a0) * k / n
        out.append((cx + ra * math.cos(a), wr + ra * math.sin(a)))
    return out


def body_profile(k):
    """Closed side outline of the body: the top from tail to nose, then the underside back with both wheel arches."""
    return list(k["top"]) + arch(AXLE_X, k["wr"], k["ra"], k["z0"]) + arch(-AXLE_X, k["wr"], k["ra"], k["z0"])


def plan_outline(g=0.0):
    """Plan outline of the body: tapered, chamfered nose and tail. g grows it outward (trim strips sit 1 cm proud)."""
    h = HALF + g
    right = [(-h, -(60.0 + g)), (-h + 10.0, -(82.0 + g)), (-h + 34.0, -(90.0 + g)), (h - 40.0, -(90.0 + g)),
             (h - 12.0, -(80.0 + g)), (h, -(56.0 + g))]
    return right + [(x, -y) for x, y in reversed(right)]


def clip_x(pts, x_min=None, x_max=None):
    """The part of a convex outline with x >= x_min (or with x <= x_max)."""
    if x_min is not None:
        lim, sgn = x_min, 1.0
    else:
        lim, sgn = x_max, -1.0
    out = []
    for i, p in enumerate(pts):
        q = pts[(i + 1) % len(pts)]
        p_in, q_in = (p[0] - lim) * sgn >= 0.0, (q[0] - lim) * sgn >= 0.0
        if p_in:
            out.append(p)
        if p_in != q_in:
            t = (lim - p[0]) / (q[0] - p[0])
            out.append((lim, p[1] + t * (q[1] - p[1])))
    return out


def soften(dm):
    """Smooth shading over shallow bends (hood line, wheel arches), hard edges over sharp ones. Returns True when the
    normals were set here."""
    try:
        so = unreal.GeometryScriptSplitNormalsOptions()
        so.set_editor_property("split_by_opening_angle", True)
        so.set_editor_property("opening_angle_deg", 28.0)
        so.set_editor_property("split_by_face_group", False)
        unreal.GeometryScript_Normals.compute_split_normals(dm, so, unreal.GeometryScriptCalculateNormalsOptions())
        return True
    except Exception as e:  # noqa: BLE001
        log(f"  note: split normals not set ({e}); normals recomputed on save")
        return False


def save_mesh(dm, name, expect):
    """Writes the mesh to /Game/Bay/CarsDetail/SM_CarsDetail_<name> (an existing asset from an earlier run is
    overwritten in place) and logs its bounds once, next to what they should be."""
    path = f"{EMIT_DIR}/SM_CarsDetail_{name}"
    split = soften(dm)
    log(f"mesh {path}: {bounds_text(dm)} (expected {expect})")
    old = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if isinstance(old, unreal.StaticMesh):
        try:
            co = unreal.GeometryScriptCopyMeshToAssetOptions()
            co.set_editor_property("enable_recompute_normals", not split)
            co.set_editor_property("enable_recompute_tangents", True)
            res = unreal.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(dm, old, co,
                                                                            unreal.GeometryScriptMeshWriteLOD())
            if not (isinstance(res, (tuple, list)) and unreal.GeometryScriptOutcomePins.FAILURE in list(res)):
                return path
            log(f"  note: could not overwrite {path}")
        except Exception as e:  # noqa: BLE001
            log(f"  note: could not overwrite {path} ({e})")
        raise RuntimeError(f"could not overwrite {path}: a stale asset is in the way; delete it yourself and re-run "
                           "(this script never deletes assets)")
    opts = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    opts.set_editor_property("enable_collision", False)
    opts.set_editor_property("enable_recompute_normals", not split)
    opts.set_editor_property("enable_recompute_tangents", True)
    res = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, path, opts)
    mesh = res[0] if isinstance(res, (tuple, list)) else res
    if not isinstance(mesh, unreal.StaticMesh):
        raise RuntimeError(f"mesh {name} not made: {res}")
    return path


def body_front_poly(k):
    """Front view of the lower body: sill chamfer, straight flanks, then the shoulder tucking in towards the top."""
    bw, z0 = BODY_HALF_W, k["z0"]
    top = max(z for _, z in k["top"])
    right = [(bw - 9.0, z0 - 1.0), (bw, z0 + 13.0), (bw, top - 22.0), (bw - 5.0, top - 12.0), (bw - 15.0, top + 0.5)]
    return right + [(-y, z) for y, z in reversed(right)]


def cabin_front(k, add=0.0):
    """Front view of the glasshouse: narrower than the body and tucked in towards the roof (about 16 cm each side)."""
    gw = GLASS_HALF_W + add
    zb = min(p[1] for p in k["glass"]) - 2.0
    zg = max(p[1] for p in k["glass"])
    zt = max(p[1] for p in k["roof"]) + 2.0
    wt = gw - 16.0 * (zt - zb) / (zg - zb)
    return [(-gw, zb), (gw, zb), (wt, zt), (-wt, zt)]


def cabin_plan(k, add=0.0):
    """Plan view of the glasshouse: narrower at the windscreen and the rear window, widest between the doors."""
    gw = GLASS_HALF_W + add
    xs = [p[0] for p in k["glass"]]
    x0, x1 = min(xs) - 4.0, max(xs) + 4.0
    ln = x1 - x0
    right = [(x0, -0.74 * gw), (x0 + 0.16 * ln, -gw), (x1 - 0.22 * ln, -gw), (x1, -0.76 * gw)]
    return right + [(x, -y) for x, y in reversed(right)]


def cabin_piece(k, prof, add):
    """Glass or roof piece: its side profile (raked A and C pillars) cut by the cabin's plan and front views."""
    gw = GLASS_HALF_W + add
    a = unreal.DynamicMesh()
    side(a, prof, gw + 10.0)
    c = unreal.DynamicMesh()
    plan(c, cabin_plan(k, add), -10.0, 400.0)
    boolean(a, c, unreal.GeometryScriptBooleanOperation.INTERSECTION)
    if FRONT_OK:
        f = unreal.DynamicMesh()
        front(f, cabin_front(k, add), 400.0)
        boolean(a, f, unreal.GeometryScriptBooleanOperation.INTERSECTION)
    lo, hi = bounds(a)
    zs = [p[1] for p in prof]
    xs = [p[0] for p in prof]
    if not (hi[1] > gw * 0.6 and hi[1] < gw + 1.0 and hi[2] > max(zs) - 2.0
            and hi[0] - lo[0] > (max(xs) - min(xs)) * 0.6):
        raise RuntimeError(f"cabin piece cut gave {bounds_text(a)}")
    return a


def body_core(k, kind):
    """Lower body: side profile cut by the plan outline (chamfered, tapered nose and tail) and by the front view
    (sill chamfer, tucked shoulders)."""
    prof = body_profile(k)
    top = max(z for _, z in prof)
    dm = None
    try:
        a = unreal.DynamicMesh()
        side(a, prof, BODY_HALF_W + 12.0)               # wider than the outline: the outline cuts the sides
        b = unreal.DynamicMesh()
        plan(b, plan_outline(), -20.0, top + 40.0)
        boolean(a, b, unreal.GeometryScriptBooleanOperation.INTERSECTION)
        lo, hi = bounds(a)
        ok = (abs(hi[1] - BODY_HALF_W) < 1.0 and abs(lo[1] + BODY_HALF_W) < 1.0 and abs(hi[0] - HALF) < 1.0
              and abs(lo[0] + HALF) < 1.0 and abs(hi[2] - top) < 1.0 and abs(lo[2] - k["z0"]) < 1.0)
        if ok:
            dm = a
            log(f"  body {kind}: side profile cut by the plan outline (chamfered corners)")
        else:
            log(f"  note: body {kind}: the plan cut gave {bounds_text(a)}, not used")
    except Exception as e:  # noqa: BLE001
        log(f"  note: body {kind}: plan cut failed ({e})")
    if dm is None:
        dm = unreal.DynamicMesh()
        side(dm, prof, BODY_HALF_W)
        log(f"  body {kind}: plain side extrusion (square corners in plan)")
    elif FRONT_OK:
        try:
            f = unreal.DynamicMesh()
            front(f, body_front_poly(k), HALF + 20.0)
            boolean(dm, f, unreal.GeometryScriptBooleanOperation.INTERSECTION)
            lo, hi = bounds(dm)
            if abs(hi[1] - BODY_HALF_W) < 1.5 and abs(lo[1] + BODY_HALF_W) < 1.5 and abs(hi[2] - top) < 1.5 \
                    and abs(hi[0] - HALF) < 1.0:
                log(f"  body {kind}: shoulders and sills cut by the front view")
            else:
                log(f"  note: body {kind}: front cut gave {bounds_text(dm)}; rebuilt without it")
                return body_core_plain(k, kind)
        except Exception as e:  # noqa: BLE001
            log(f"  note: body {kind}: front cut failed ({e}); rebuilt without it")
            return body_core_plain(k, kind)
    return dm


def body_core_plain(k, kind):
    """The plan-cut body only (used when the front-view cut misbehaves)."""
    prof = body_profile(k)
    dm = unreal.DynamicMesh()
    side(dm, prof, BODY_HALF_W + 12.0)
    b = unreal.DynamicMesh()
    plan(b, plan_outline(), -20.0, max(z for _, z in prof) + 40.0)
    boolean(dm, b, unreal.GeometryScriptBooleanOperation.INTERSECTION)
    return dm


def build_body_mesh(kind):
    """Body mesh = lower body (beltline, wheel-arch cutouts, tucked shoulders) + roof panel on the glasshouse."""
    k = KINDS[kind]
    dm = body_core(k, kind)
    roof_top = max(z for _, z in k["roof"])
    done = False
    try:
        roof = cabin_piece(k, k["roof"], 0.6)
        boolean(dm, roof, unreal.GeometryScriptBooleanOperation.UNION)
        lo, hi = bounds(dm)
        if abs(hi[2] - roof_top) < 1.5 and abs(hi[1] - BODY_HALF_W) < 1.5:
            done = True
            log(f"  body {kind}: roof panel joined (cut to the glasshouse shape)")
        else:
            log(f"  note: body {kind}: roof union gave {bounds_text(dm)}, using the plain roof")
    except Exception as e:  # noqa: BLE001
        log(f"  note: body {kind}: roof piece failed ({e}), using the plain roof")
    if not done:
        dm = body_core(k, kind)
        side(dm, k["roof"], GLASS_HALF_W + 0.6)         # roof panel, 0.6 cm past the glass at the sides
    return save_mesh(dm, f"Body_{kind}", f"x {-HALF:.0f}..{HALF:.0f}, y {-BODY_HALF_W:.0f}..{BODY_HALF_W:.0f}, "
                                         f"z {k['z0']:.0f}..{roof_top:.1f}")


def build_glass_mesh(kind):
    """Glasshouse: narrower than the body, raked A and C pillars from the side profile, narrower at the windscreen
    and rear window in plan, tucked in towards the roof in front view. Dark tinted glass."""
    k = KINDS[kind]
    try:
        dm = cabin_piece(k, k["glass"], 0.0)
        log(f"  glass {kind}: glasshouse cut by plan and front views")
    except Exception as e:  # noqa: BLE001
        log(f"  note: glass {kind}: {e}; plain extrusion")
        dm = unreal.DynamicMesh()
        side(dm, k["glass"], GLASS_HALF_W)
    xs, zs = [p[0] for p in k["glass"]], [p[1] for p in k["glass"]]
    return save_mesh(dm, f"Glass_{kind}", f"x {min(xs):.0f}..{max(xs):.0f}, y {-GLASS_HALF_W:.0f}..{GLASS_HALF_W:.0f}, "
                                          f"z {min(zs):.0f}..{max(zs):.0f}")


def arch_lip(dm, k):
    """A black flare round every wheel arch, 4 cm wide and 1.3 cm proud of the body side."""
    wr, ra, z0 = k["wr"], k["ra"], k["z0"]
    a0 = math.asin((z0 - wr) / ra)
    n = 12
    angs = [a0 + (math.pi - 2.0 * a0) * i / n for i in range(n + 1)]
    for cx in (-AXLE_X, AXLE_X):
        outer = [(cx + (ra + 4.0) * math.cos(a), wr + (ra + 4.0) * math.sin(a)) for a in angs]
        inner = [(cx + ra * math.cos(a), wr + ra * math.sin(a)) for a in reversed(angs)]
        for s in (-1.0, 1.0):
            side(dm, outer + inner, 1.15, s * (BODY_HALF_W + 0.15))


def build_trim_mesh(kind):
    """Black trim: wheel-arch liners and flares, sill strips, front and rear bumper bands, a grille, the door mirrors."""
    k = KINDS[kind]
    wr, ra, z0 = k["wr"], k["ra"], k["z0"]
    dm = unreal.DynamicMesh()
    xa = AXLE_X + ra + 2.0                               # the strips stop 2 cm clear of each arch
    box(dm, -(AXLE_X + ra + 3.0), AXLE_X + ra + 3.0, BODY_HALF_W - 30.0, z0 - 6.0, wr + ra + 3.0)
    arch_lip(dm, k)
    lo_z, hi_z = z0 - 2.0, z0 + 11.0
    xs = AXLE_X - ra - 2.0
    for s in (-1.0, 1.0):
        y0, y1 = sorted((s * (BODY_HALF_W - 6.0), s * (BODY_HALF_W + 1.0)))
        plan(dm, [(-xs, y0), (xs, y0), (xs, y1), (-xs, y1)], lo_z, hi_z)
    grown = plan_outline(1.0)
    g0, g1 = k["grille"]
    bump = max(hi_z + 2.0, min(z0 + 22.0, g0 + 2.0))     # lower bumper band, under the grille
    plan(dm, clip_x(grown, x_min=xa), lo_z, bump)
    plan(dm, clip_x(grown, x_max=-xa), lo_z, z0 + 22.0)
    box(dm, HALF - 4.0, HALF + 0.8, k["gh"], g0, g1)
    mx, mz = k["mir"]
    for s in (-1.0, 1.0):
        # from inside the glasshouse (the body is only ~78 wide at mirror height) out past the body side
        y0, y1 = sorted((s * (BODY_HALF_W - 22.0), s * (BODY_HALF_W + 9.0)))
        plan(dm, [(mx - 8.0, y0), (mx + 8.0, y0), (mx + 8.0, y1), (mx - 8.0, y1)], mz - 1.0, mz + 9.0)
    return save_mesh(dm, f"Trim_{kind}", f"x {-HALF - 1:.0f}..{HALF + 1:.0f}, y {-BODY_HALF_W - 9:.0f}.."
                                         f"{BODY_HALF_W + 9:.0f}, z {z0 - 6:.0f}..{max(wr + ra + 7, mz + 9):.0f}")


def ngon(r, n):
    return [(r * math.cos(2.0 * math.pi * i / n), r * math.sin(2.0 * math.pi * i / n)) for i in range(n)]


def build_tyre_mesh():
    """Ring tyre (annulus), axle along y: outer diameter 100, hole RIM_SHARE of that, 100 wide; scaled per instance.
    Built from 32 wedge pieces, so the hole is a real hole, the silhouette is round (not a 24-gon) and the rim can
    sit recessed in it."""
    dm = unreal.DynamicMesh()
    n, ro, ri = 32, 50.0, 50.0 * RIM_SHARE
    for i in range(n):
        a0, a1 = 2.0 * math.pi * i / n, 2.0 * math.pi * (i + 1) / n
        side(dm, [(ri * math.cos(a0), ri * math.sin(a0)), (ro * math.cos(a0), ro * math.sin(a0)),
                  (ro * math.cos(a1), ro * math.sin(a1)), (ri * math.cos(a1), ri * math.sin(a1))], 50.0)
    return save_mesh(dm, "Tyre", "x -50..50, y -50..50, z -50..50")


def build_rim_mesh():
    """Rim inside the tyre's hole, same unit size as the tyre (axle along y, tyre faces at y +-50): a dish recessed
    to y +-30, five spokes to y +-42 and a hub to y +-45 (about 1 to 2 cm inside the tyre face on a 24 cm tyre)."""
    dm = unreal.DynamicMesh()
    r = 50.0 * RIM_SHARE + 1.5                           # 1.5 into the tyre, so no gap shows at the hole's edge
    side(dm, ngon(r, 24), 30.0)
    for i in range(5):
        a = math.pi / 2.0 + 2.0 * math.pi * i / 5.0
        ux, uz = math.cos(a), math.sin(a)
        px, pz = -uz, ux
        side(dm, [(ux * 4.0 - px * 5.5, uz * 4.0 - pz * 5.5), (ux * r - px * 4.0, uz * r - pz * 4.0),
                  (ux * r + px * 4.0, uz * r + pz * 4.0), (ux * 4.0 + px * 5.5, uz * 4.0 + pz * 5.5)], 42.0)
    side(dm, ngon(9.0, 12), 45.0)
    return save_mesh(dm, "Rim", f"x {-r:.1f}..{r:.1f}, y -45..45, z {-r:.1f}..{r:.1f}")


def build_lens_mesh():
    """Light lens: a tapered slab of unit size 100 (x depth, y width, z height), scaled per instance; its plan is a
    rounded rectangle, so a head or tail light is a lens, not an engine cube."""
    dm = unreal.DynamicMesh()
    plan(dm, [(50.0, -30.0), (50.0, 30.0), (30.0, 50.0), (-30.0, 50.0), (-50.0, 30.0),
              (-50.0, -30.0), (-30.0, -50.0), (30.0, -50.0)], -50.0, 50.0)
    return save_mesh(dm, "Lens", "x -50..50, y -50..50, z -50..50")


def build_plate_mesh():
    """Number plate, real size: 52 cm wide (y), 11 cm tall (z), 1.2 cm thick (x), instead of a scaled engine cube."""
    dm = unreal.DynamicMesh()
    side(dm, [(-0.6, -5.5), (0.6, -5.5), (0.6, 5.5), (-0.6, 5.5)], 26.0)
    return save_mesh(dm, "Plate", "x -0.6..0.6, y -26..26, z -5.5..5.5")


# ---------------------------------------------------------------- cars -> instances

def put(parts, key, car, lx, ly, lz, L_=100.0, W_=100.0, H_=100.0):
    """One part in car-local cm (forward +x, left +y, up +z from the car's ground) -> one world transform.
    L_, W_, H_ are the part's size along its own axes for the 100 cm unit meshes (cube, tyre, rim); the car meshes
    are real size and keep 100 (scale 1)."""
    c = math.cos(math.radians(car["yaw"]))
    s = math.sin(math.radians(car["yaw"]))
    x = car["x"] + c * lx - s * ly
    y = car["y"] + s * lx + c * ly
    t = unreal.Transform(unreal.Vector(x, y, car.get("z", ROAD) + lz),
                         unreal.Rotator(roll=0.0, pitch=0.0, yaw=car["yaw"]),
                         unreal.Vector(L_ / 100.0, W_ / 100.0, H_ / 100.0))
    parts.setdefault(key, []).append(t)


def build_car(parts, car, kind, colour):
    k = KINDS[kind]
    wr = k["wr"]
    put(parts, f"body_{kind}_{colour}", car, 0.0, 0.0, 0.0)
    put(parts, f"glass_{kind}", car, 0.0, 0.0, 0.0)
    put(parts, f"trim_{kind}", car, 0.0, 0.0, 0.0)
    # four ring tyres touching the road, outer face 1 cm proud of the body side; the rim sits in the tyre's hole
    for s in (-1.0, 1.0):
        ly = s * (TYRE_FACE - TYRE_W / 2.0)
        for lx in (-AXLE_X, AXLE_X):
            put(parts, "tyre", car, lx, ly, wr, 2.0 * wr, TYRE_W, 2.0 * wr)
            put(parts, "rim", car, lx, ly, wr, 2.0 * wr, TYRE_W, 2.0 * wr)
    # lights: head and tail lenses, a DRL strip on each headlight lens, a slim bar joining the tail lights
    hx, hz, hh = k["head"]
    tx, tz, th = k["tail"]
    hy, lw = k["hy"], k["lw"]
    for ly in (-hy, hy):
        put(parts, "head", car, hx, ly, hz, 6.0, lw, hh)
        put(parts, "head", car, hx + 3.2, ly, hz + hh / 2.0 - 1.2, 0.8, lw * 0.8, 1.2)   # DRL strip on the lens
        put(parts, "tail", car, tx, ly, tz, 4.0, lw, th)
    put(parts, "tail", car, -HALF - 0.5, 0.0, tz, 1.0, 52.0, 2.0)                          # tail-light bar
    # number plates: front on the bumper under the grille, rear on the tail. build_plate_mesh() is already a
    # 1.2 x 52 x 11 cm mesh, so it goes at unit scale (no size arguments), like the body and glass: passing the
    # size made put() divide it by 100 again and the plates came out as flat strips (fix 188)
    zf, zr = k["plate"]
    put(parts, "plate", car, HALF + 0.9, 0.0, min(zf, (k["z0"] + k["grille"][0]) / 2.0))
    put(parts, "plate", car, -HALF - 0.9, 0.0, zr)


def spawn_isms(parts, mesh_mat):
    so = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    for key in sorted(parts):
        ts = parts[key]
        mesh, mat = mesh_mat[key]
        if mat is None:
            raise RuntimeError(f"material missing for {key}")
        a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
        a.set_actor_label(PREFIX + key)                 # labelled first: a failure below still leaves a carx_ actor
        a.set_folder_path(FOLDER)
        root = so.k2_gather_subobject_data_for_instance(a)[0]
        res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                                                 new_class=unreal.InstancedStaticMeshComponent,
                                                                 blueprint_context=None))
        handle = res[0] if isinstance(res, tuple) else res
        comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
        comp.set_static_mesh(unreal.load_asset(mesh))
        comp.set_material(0, mat)
        comp.set_editor_property("cast_shadow", True)
        a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts the attach
        for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
            if _m is not None:
                unreal.MaterialEditingLibrary.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        comp.set_mobility(unreal.ComponentMobility.STATIC)
        comp.add_instances(list(ts), False, True)
        log(f"  {PREFIX + key}: {len(ts)} instances")


def car_box(car):
    """Axis-aligned box round a car at its spot: its footprint (oriented rectangle -> AABB) from just above the
    wheels to its top. The bottom 16 cm are tyres only, so a 15 cm kerb beside a parked car does not block it."""
    c = abs(math.cos(math.radians(car["yaw"])))
    s = abs(math.sin(math.radians(car["yaw"])))
    ex = c * HALF + s * FOOT_W / 2.0
    ey = s * HALF + c * FOOT_W / 2.0
    z = car.get("z", ROAD)
    return car["x"] - ex, car["x"] + ex, car["y"] - ey, car["y"] + ey, z + 16.0, z + CAR_H


def check_spots(cars):
    """Every car stands on the street and its box is clear, checked with the shared city_clear helper before
    anything is placed: a car whose spot is not clear is skipped and logged. The bay-water rectangle is waived
    (many old car spots are on the waterfront promenade inside it), but a spot whose ground is the water surface is
    skipped, and every real obstacle still blocks. The car keeps the street height of the old spot unless its real
    ground is a little above or below it (a kerb, a promenade), in which case it stands on the ground."""
    clear = CC.Clearance(own_prefix=PREFIX, log=log, allow_water=True)
    kept = []
    for i, car in enumerate(cars):
        what = f"car #{i} ({car['x']:.0f}, {car['y']:.0f}, yaw {car['yaw']})"
        g = clear.ground(car["x"], car["y"])
        if g is None or abs(g - ROAD) > GROUND_TOL:
            log(f"skip {what}: ground {g} is not the street level {ROAD:.0f}")
            continue
        if abs(g - WATER_Z) < 5.0:
            log(f"skip {what}: ground {g:.0f} is the bay surface, not a street")
            continue
        if abs(g - ROAD) > 2.0:
            log(f"  {what}: ground {g:.1f} (street {ROAD:.0f}), standing on the ground")
        car = dict(car, z=g)
        x0, x1, y0, y1, z0, z1 = car_box(car)
        if not clear.is_clear(x0, x1, y0, y1, z0, z1, margin=CAR_MARGIN, what=what):
            continue
        kept.append(car)
    log(f"spot check: {len(kept)} of {len(cars)} cars clear and on the ground")
    return kept


def main():
    acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    log(f"destroyed {destroy_prefix()} old {PREFIX}* actors")
    acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    have = [lb for lb in OLD_BODIES + [OLD_CABS] if lb in acts]
    if len(have) == len(OLD_BODIES) + 1:
        cars = read_old(acts)
        n_old = len(cars)
        if n_old != EXPECT_CARS:
            # never destroy positions we could not read: fall back to the cache when there is one
            if not os.path.exists(CACHE_PATH):
                raise RuntimeError(f"read {n_old} cars from the old actors, expected {EXPECT_CARS}, and no cache: "
                                   "nothing removed")
            cars = read_cache()
            log(f"old actors gave {n_old} cars, not {EXPECT_CARS}: using {CACHE_PATH}, old actors left alone")
        else:
            write_cache(cars)                   # cached before anything is removed
            # job 3's documented Removes (SWARM.md section 3) and the Dec 13 re-issue note keep this replacement:
            # only these seven old box-car labels are destroyed here, nothing else.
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
    cars = [dict(c, kind="suv" if rng.random() < SUV_SHARE else "sedan") for c in cars]
    cars = resolve_overlaps(cars)
    cars = check_spots(cars)

    calibrate()
    calibrate_front()
    glass = make_mat("M_Bay_CarGlass", (0.004, 0.005, 0.006), 0.03, metal=0.3)
    trim = make_mat("M_CarsDetail_Trim", (0.012, 0.012, 0.013), 0.5)
    lens = build_lens_mesh()
    mesh_mat = {
        "tyre": (build_tyre_mesh(), make_mat("M_CarsDetail_Tyre", (0.018, 0.018, 0.02), 0.85)),
        "rim": (build_rim_mesh(), make_mat("M_CarsDetail_Rim", (0.35, 0.35, 0.35), 0.3, metal=1.0)),
        "head": (lens, make_mat("M_CarsDetail_Head", (1.0, 0.95, 0.8), 0.3, emit=12.0, base=(0.03, 0.03, 0.03))),
        "tail": (lens, make_mat("M_CarsDetail_Tail", (1.0, 0.05, 0.03), 0.3, emit=8.0, base=(0.03, 0.02, 0.02))),
        "plate": (build_plate_mesh(), make_mat("M_CarsDetail_Plate", (0.55, 0.55, 0.50), 0.45)),
    }
    body_mesh = {}
    for kind in sorted({c["kind"] for c in cars}):
        body_mesh[kind] = build_body_mesh(kind)
        mesh_mat[f"glass_{kind}"] = (build_glass_mesh(kind), glass)
        mesh_mat[f"trim_{kind}"] = (build_trim_mesh(kind), trim)
    paints = {path: paint_mat(path) for path in sorted({c["mat"] for c in cars})}

    parts = {}
    for car in cars:
        colour, paint = paints[car["mat"]]
        mesh_mat[f"body_{car['kind']}_{colour}"] = (body_mesh[car["kind"]], paint)
        build_car(parts, car, car["kind"], colour)
    log(f"built {len(cars)} cars ({sum(1 for c in cars if c['kind'] == 'suv')} SUVs)")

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
