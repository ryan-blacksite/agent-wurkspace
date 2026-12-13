"""216. cl_dt_boxy_cars (label prefix cl216x_, folder City/Cleanup/Cars).

SWARM.md job 216, word for word: "Cleanup: City-wide: photoreal cars (rounded bodies,
glass, wheels, paint); no box trucks".

CLEANUP_NOTES.md ("Downtown: Cars are boxy and toy-like"), word for word:
- Where: every street. Clearest on the Axis at x -8000..-20000 and the Paseo. A plain
  black box truck is at about x -22500, y -12500.
- What's wrong: The cars are low-poly with flat paint and block shapes. One truck is a
  plain black box with two red lights.
- Done looks like: Vehicles have rounded bodies, glass, wheels and real paint. No
  box-shaped vehicle is left.

What this script does (additions only; it never touches another script's actors):
1. Destroys every cl216x_* actor, then rebuilds. A re-run gives the same result.
2. Census (read-only): logs every vehicle actor standing on the downtown grid and flags
   the known-old boxy sets (job 3's bay_cars_body_* / bay_cars_cabs boxes, which jobs 3
   and 20 removed by design) plus any truck-labelled actor downtown (the black box truck
   has no documented owner). Flagged labels go to cl_dt_boxy_cars_boxy.json next to this
   script for Bridget's deletion pass. Nothing is destroyed, moved, hidden or re-made.
3. Gap-fill photoreal cars on the downtown grid (city_plan AVENUES, CROSS_STREETS - which
   includes the AXIS - and the Paseo carriageway): street_traffic.py's rounded car family
   (SM_Traf_ body/glass/trim of all six kinds, ring tyres with recessed rims, clear-coat
   paint), assembled with the pass_r2_traffic layered detail the downtown cars lack
   (recessed black lamp housings, thin lit lenses, DRL strips, amber indicators, reverse
   lamps, full-width brake bar and chrome garnish, plate surrounds with a rear plate
   lamp, door handles, exhaust tips, antenna fin). Paints are whites, silvers, greys,
   blacks and dark blues only: no browns, nothing loud.
   Parked cars sit in kerb-side slots, a few moving cars keep open-road headways in the
   kerb-side lane each way, driving on the right as street_traffic.py does (+y is right
   of +x). Junctions, zebra crossings, stop bars, kerbs, sidewalks and the Paseo median
   stay clear; every car stands on job 15's asphalt (gridx_asph_*) and claims its box so
   no two cars overlap. Where an old boxy actor already fills the slot the car is skipped
   and logged: this script does not move other jobs' cars.

Run in the live editor (PC session only):
    py "Scripts/cl_dt_boxy_cars.py"
Log: cl_dt_boxy_cars.txt next to this script, plus cl_dt_boxy_cars_boxy.json (removal list).
"""

import math
import os
import random
import sys
import traceback

import unreal

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import city_clear as CC  # noqa: E402
import city_plan as cp  # noqa: E402

PREFIX = "cl216x_"
FOLDER = "City/Cleanup/Cars"
TRAF = "/Game/City/Traffic/"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
BOXY_PATH = os.path.splitext(os.path.abspath(__file__))[0] + "_boxy.json"
SEED = 21603

# ------------------------------------------------------------------ street section (city_grid.py's numbers)
ASPH_TOP = -3798.0           # job 15's asphalt top; kerb/sidewalk tops are 15 cm up
ROAD_OK = ("gridx_asph", "gridx_paint")   # downtown carriageway actors (job 15)
SIDEWALK = cp.SIDEWALK       # 500 cm of the 30 m street on each side
PARK_OFF = 875.0             # parked row centre off a grid street's axis
OUT_OFF = 575.0              # moving lane: the kerb-side lane each way
JPAD_MOVE = 820.0            # moving cars stay this clear of a junction box (zebra + stop bar)
JPAD_PARK = 1000.0           # parked cars stay this clear of a junction box
END_PAD = 1000.0             # from a dead street end (cross streets end at the Paseo promenade)
SLOT = 620.0                 # parallel-parking slot, standard cars
SLOT_LUX = 700.0             # ... and luxury cars
FILL = 0.35                  # share of clear slots taken (gap-fill: the streets already carry cars)
SPREAD = 15.0                # most the five ground readings under a car may disagree (cm)
CAR_H = 200.0                # clearance height of every car
MAX_CARS = 240               # cap on placed cars (gap-fill, not a fleet)
MOVE_GAP = (2000.0, 6000.0)  # open-road headways between moving cars

# Paseo carriageway (x -5330..-3330, median x -4430..-4230): offsets off its centre x -4330
PASEO_C = (cp.PASEO_ROAD[0] + cp.PASEO_ROAD[1]) / 2.0
PASEO_PARK = 880.0           # parked row: 120 cm off each kerb, as street_traffic.py does
PASEO_LANES = (405.0, 735.0)  # moving lanes each way (clear of the median and parked rows)

L = []


def log(msg):
    L.append(str(msg))
    print(str(msg))


def wchoice(r, table):
    tot = sum(w for _, w in table)
    t = r.random() * tot
    for name, w in table:
        t -= w
        if t <= 0.0:
            return name
    return table[-1][0]


# ------------------------------------------------------------------ cars (street_traffic.py's family)
# Dims in car-local cm (x forward, y right, z up from the road top).
KINDS = {
    "sedan": {"len": 430.0, "bw": 90.0, "ax": 130.0, "tw": 24.0, "wheel": "std", "wr": 33.0,
              "z0": 22.0, "roof": 142.5, "glass": (-132.0, 92.0, 90.0, 137.0),
              "head": (213.0, 62.0, 8.0), "tail": (-214.5, 64.0, 8.0), "hy": 42.0, "lw": 30.0,
              "plate": (45.0, 48.0), "badge": (55.0, 62.0), "wm": None},
    "hatch": {"len": 392.0, "bw": 88.0, "ax": 122.0, "tw": 22.0, "wheel": "std", "wr": 31.0,
              "z0": 20.0, "roof": 149.5, "glass": (-186.0, 74.0, 95.0, 144.0),
              "head": (194.0, 62.0, 8.0), "tail": (-195.0, 64.0, 10.0), "hy": 40.0, "lw": 28.0,
              "plate": (44.0, 46.0), "badge": (54.0, 62.0), "wm": None},
    "suv": {"len": 430.0, "bw": 90.0, "ax": 130.0, "tw": 24.0, "wheel": "std", "wr": 36.0,
            "z0": 26.0, "roof": 171.0, "glass": (-206.0, 104.0, 104.0, 164.0),
            "head": (213.5, 72.0, 9.0), "tail": (-214.5, 76.0, 12.0), "hy": 42.0, "lw": 30.0,
            "plate": (50.0, 54.0), "badge": (62.0, 90.0), "wm": None},
    "coupe": {"len": 452.0, "bw": 99.0, "ax": 138.0, "tw": 28.0, "wheel": "lux", "wr": 34.0,
              "z0": 16.0, "roof": 120.5, "glass": (-128.0, 72.0, 88.0, 117.0),
              "head": (224.0, 40.0, 6.0), "tail": (-224.5, 52.0, 8.0), "hy": 60.0, "lw": 46.0,
              "plate": (None, 46.0), "badge": (39.0, 59.0), "wm": 35.0},
    "gt": {"len": 480.0, "bw": 96.0, "ax": 148.0, "tw": 27.0, "wheel": "lux", "wr": 35.0,
           "z0": 18.0, "roof": 140.5, "glass": (-150.0, 48.0, 100.0, 136.0),
           "head": (238.0, 52.0, 8.0), "tail": (-238.5, 62.0, 8.0), "hy": 60.0, "lw": 46.0,
           "plate": (None, 46.0), "badge": (50.0, 68.0), "wm": 38.0},
    "bigsuv": {"len": 514.0, "bw": 102.0, "ax": 164.0, "tw": 30.0, "wheel": "lux", "wr": 43.0,
               "z0": 30.0, "roof": 193.0, "glass": (-248.0, 120.0, 120.0, 186.0),
               "head": (255.0, 62.0, 12.0), "tail": (-256.0, 90.0, 14.0), "hy": 64.0, "lw": 48.0,
               "plate": (None, 62.0), "badge": (62.0, 80.0), "wm": 50.0},
}
STD_KINDS = [("sedan", 45.0), ("hatch", 25.0), ("suv", 30.0)]
LUX_KINDS = [("coupe", 35.0), ("gt", 35.0), ("bigsuv", 30.0)]
LUX_SHARE = 0.15            # most downtown cars are standard models, a few are luxury
# street_traffic.py's paints without the browns (champagne, sand) and the loud ones (red,
# rosso, arancio, verde, green): whites, silvers, greys, blacks, dark blues.
PAINT_STD = [("white", 3.0), ("black", 3.0), ("silver", 3.0), ("graphite", 2.5), ("grey", 2.5),
             ("navy", 1.2), ("blue", 0.8)]
PAINT_LUX = [("perla", 2.5), ("nero", 3.0), ("grigio", 3.0), ("argento", 2.0), ("notte", 2.0)]
BADGES = {"std": [("disc", "Norra"), ("bar", "Taleo"), ("square", "Brevik")],
          "coupe": [("disc", "Valcor"), ("oval", "Kestrel")],
          "gt": [("diamond", "Aurelio"), ("twin", "Solenne")],
          "bigsuv": [("bar", "Montclair"), ("square", "Vantor")]}
WORDMARK = {"coupe": 6, "gt": 7, "bigsuv": 9}   # letters of the invented word mark

MATS = {}
MESHES = {}
PARTS = {}
COUNTS = {"moving": 0, "parked": 0, "paseo": 0, "skipped": 0, "off_road": 0, "links": 0}
CLEAR = None
IGNORE = []

# The old boxy sets this job is about: job 3's plain boxes (removed by jobs 3 and 20 by
# design - if any instance survived, Bridget deletes it) and any truck-labelled actor on
# the downtown grid (the black box truck at about (-22500, -12500) has no documented
# owner, so it is reported, never touched).
BOXY_PREFIXES = ("bay_cars_body_", "bay_cars_cabs")


def in_downtown(x, y):
    if cp.PASEO_ROAD[0] <= x <= cp.PASEO_ROAD[1] and cp.PASEO_ROAD[2] <= y <= cp.PASEO_ROAD[3]:
        return True
    for x0, x1, y0, y1 in list(cp.AVENUES) + list(cp.CROSS_STREETS):
        if x0 <= x <= x1 and y0 <= y <= y1:
            return True
    return False


def destroy_prefix(prefix):
    n = 0
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith(prefix):
            eas.destroy_actor(a)
            n += 1
    return n


def boxy_census():
    """Read-only: every vehicle actor on the downtown grid, and the flagged boxy ones."""
    found = {}
    flagged = []
    try:
        actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    except Exception as e:  # noqa: BLE001
        log("census: could not list actors (%s)" % e)
        return
    for a in actors:
        try:
            lab = a.get_actor_label()
        except Exception:  # noqa: BLE001
            continue
        low = lab.lower()
        vehicle = (low.startswith(BOXY_PREFIXES) or low.startswith(("carx_", "trafx_", "vehx_"))
                   or "truck" in low or "boxcar" in low or "box_car" in low)
        if not vehicle:
            continue
        try:
            p = a.get_actor_location()
            px, py = float(p.x), float(p.y)
        except Exception:  # noqa: BLE001
            continue
        if not in_downtown(px, py):
            continue
        fam = low.split("_body_")[0].split("_cabs")[0] if low.startswith(BOXY_PREFIXES) else lab.rsplit("_", 1)[0]
        found[fam] = found.get(fam, 0) + 1
        if low.startswith(BOXY_PREFIXES) or "truck" in low:
            flagged.append({"label": lab, "x": round(px, 1), "y": round(py, 1)})
    for fam in sorted(found):
        log("census: %6d %s" % (found[fam], fam))
    if flagged:
        log("census: %d BOXY actors for Bridget's deletion pass (not touched):" % len(flagged))
        for f in flagged[:40]:
            log("  boxy: %-48s at (%.0f, %.0f)" % (f["label"], f["x"], f["y"]))
        if len(flagged) > 40:
            log("  ... and %d more (see %s)" % (len(flagged) - 40, BOXY_PATH))
    else:
        log("census: no known boxy actors (bay_cars_body_*/bay_cars_cabs, *truck*) on the downtown grid")
    try:
        import json
        with open(BOXY_PATH, "w", encoding="utf-8") as f:
            json.dump({"note": "boxy downtown vehicle actors for Bridget's deletion pass - "
                               "this script never touches them", "flagged": flagged,
                       "families": {k: found[k] for k in sorted(found)}}, f, indent=1)
        log("census: removal list written to %s" % BOXY_PATH)
    except Exception as e:  # noqa: BLE001
        log("census: could not write %s (%s)" % (BOXY_PATH, e))


def load_assets():
    missing = []

    def need(path):
        a = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
        if a is None:
            missing.append(path)
        return a

    paints = sorted({n for t in (PAINT_STD, PAINT_LUX) for n, _ in t})
    for n in paints:
        MATS["paint_" + n] = need(TRAF + "M_Traf_Paint_" + n)
    for key, name in (("glass", "Glass"), ("trim", "Trim"), ("plate", "Plate"), ("chrome", "Chrome"),
                      ("head", "Head"), ("tail", "Tail"), ("tyre", "Tyre"), ("lens", "Lens"),
                      ("rim_std", "Rim_std"), ("rim_lux", "Rim_lux")):
        MATS[key] = need(TRAF + "M_Traf_" + name)
    car = {}
    for kind in KINDS:
        car[kind] = [need("%sSM_Traf_%s_%s" % (TRAF, part, kind)) for part in ("Body", "Glass", "Trim")]
    wheel = {w: (need(TRAF + "SM_Traf_Tyre_" + w), need(TRAF + "SM_Traf_Rim_" + w)) for w in ("std", "lux")}
    if missing:
        raise RuntimeError("street_traffic.py's assets are missing (run it first): " + ", ".join(missing[:8]))
    for kind in KINDS:
        for n in paints:
            MESHES["body_%s_%s" % (kind, n)] = (car[kind][0], MATS["paint_" + n], True)
        MESHES["glass_" + kind] = (car[kind][1], MATS["glass"], False)   # glass casts no solid shadow
        MESHES["trim_" + kind] = (car[kind][2], MATS["trim"], True)
    for w in ("std", "lux"):
        MESHES["tyre_" + w] = (wheel[w][0], MATS["tyre"], True)
        MESHES["rim_" + w] = (wheel[w][1], MATS["rim_" + w], False)
    cube, cyl = need(CUBE), need(CYL)
    MESHES["head"] = (cube, MATS["head"], False)
    MESHES["tail"] = (cube, MATS["tail"], False)
    MESHES["plate"] = (cube, MATS["plate"], False)
    MESHES["badge_cyl"] = (cyl, MATS["chrome"], False)
    MESHES["badge_cube"] = (cube, MATS["chrome"], False)
    MESHES["detail_black"] = (cube, MATS["trim"], False)
    MESHES["detail_lens"] = (cube, MATS["lens"], False)


def spawn_isms():
    so = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for key in sorted(PARTS):
        mesh, mat, shadow = MESHES[key]
        a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
        a.set_actor_label(PREFIX + key)
        a.set_folder_path(FOLDER)
        root = so.k2_gather_subobject_data_for_instance(a)[0]
        res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                   new_class=unreal.InstancedStaticMeshComponent, blueprint_context=None))
        handle = res[0] if isinstance(res, tuple) else res
        comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
        comp.set_static_mesh(mesh)
        comp.set_material(0, mat)
        if not shadow:
            comp.set_editor_property("cast_shadow", False)
        a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
        comp.set_mobility(unreal.ComponentMobility.STATIC)
        comp.add_instances(list(PARTS[key]), False, True)


# ------------------------------------------------------------------ assembling a car
def put(key, v, lx, ly, lz, sx=1.0, sy=1.0, sz=1.0, pitch=0.0, roll=0.0, yaw=0.0):
    c, s = math.cos(math.radians(v["yaw"])), math.sin(math.radians(v["yaw"]))
    t = unreal.Transform(unreal.Vector(v["x"] + c * lx - s * ly, v["y"] + s * lx + c * ly, v["z"] + lz),
                         unreal.Rotator(roll=roll, pitch=pitch, yaw=v["yaw"] + yaw), unreal.Vector(sx, sy, sz))
    PARTS.setdefault(key, []).append(t)


def put_box(key, v, lx, ly, lz, len_, wid, hei, pitch=0.0, roll=0.0):
    put(key, v, lx, ly, lz, len_ / 100.0, wid / 100.0, hei / 100.0, pitch=pitch, roll=roll)


def put_badge(shape, v, lx, lz):
    if shape in ("disc", "oval"):
        put_box("badge_cyl", v, lx, 0.0, lz, 8.0 if shape == "disc" else 12.0, 8.0 if shape == "disc" else 7.0,
                0.6, pitch=90.0)
    elif shape == "diamond":
        put_box("badge_cube", v, lx, 0.0, lz, 0.6, 9.0, 9.0, roll=45.0)
    elif shape == "twin":
        for ly in (-3.5, 3.5):
            put_box("badge_cube", v, lx, ly, lz, 0.6, 2.4, 9.0)
    elif shape == "bar":
        put_box("badge_cube", v, lx, 0.0, lz, 0.6, 20.0, 3.0)
    else:
        put_box("badge_cube", v, lx, 0.0, lz, 0.6, 8.0, 8.0)


def build_car(v):
    kind = v["kind"]
    k = KINDS[kind]
    half, bw, ax, tw, wr = k["len"] / 2.0, k["bw"], k["ax"], k["tw"], k["wr"]
    z0, roof = k["z0"], k["roof"]
    put("body_%s_%s" % (kind, v["paint"]), v, 0.0, 0.0, 0.0)
    put("glass_" + kind, v, 0.0, 0.0, 0.0)
    put("trim_" + kind, v, 0.0, 0.0, 0.0)
    for s in (-1.0, 1.0):
        for lx in (-ax, ax):
            put_box("tyre_" + k["wheel"], v, lx, s * (bw + 1.0 - tw / 2.0), wr, 2.0 * wr, tw, 2.0 * wr)
            put_box("rim_" + k["wheel"], v, lx, s * (bw + 1.0 - tw / 2.0), wr, 2.0 * wr, tw, 2.0 * wr)
    _hx, hz, hh = k["head"]
    _tx, tz, th = k["tail"]
    hy, lw = k["hy"], k["lw"]
    hxf, hxb = half + 0.4, half - 1.5     # front lens face / housing centre
    txf, txb = -half - 0.4, -half + 1.5   # rear lens face / housing centre
    for ly in (-hy, hy):
        sg = 1.0 if ly > 0.0 else -1.0
        # head: a recessed black housing, a thin lit lens, a DRL strip and an amber indicator
        put_box("detail_black", v, hxb, ly, hz, 4.0, lw + 4.0, hh + 4.0)
        put_box("head", v, hxf, ly, hz, 1.2, lw, hh)
        put_box("head", v, hxf + 0.3, ly, hz + hh / 2.0 - 1.4, 0.8, lw - 6.0, 1.2)
        put_box("detail_lens", v, hxf + 0.5, ly + sg * (lw / 2.0 - 2.0), hz - hh / 2.0 + 1.5, 0.8, 4.0, 2.0)
        # tail: housing, lens, reverse lamp and indicator
        put_box("detail_black", v, txb, ly, tz, 4.0, lw + 4.0, th + 4.0)
        put_box("tail", v, txf, ly, tz, 1.2, lw, th)
        put_box("head", v, txf - 0.3, ly - sg * (lw / 2.0 - 2.0), tz - th / 2.0 + 1.5, 0.8, 4.0, 2.0)
        put_box("detail_lens", v, txf - 0.3, ly + sg * (lw / 2.0 - 2.0), tz - th / 2.0 + 1.5, 0.8, 4.0, 2.0)
    # rear garnish between the lamps, and a full-width brake bar on the luxury cars
    bar_w = 2.0 * hy - lw - 2.0
    put_box("badge_cube", v, -half - 0.9, 0.0, tz + th / 2.0 + 2.0, 0.6, bar_w, 1.0)
    if v["lux"]:
        put_box("tail", v, -half - 0.8, 0.0, tz + 1.0, 0.6, bar_w, 1.4)
    # plates: black surround, thin face, and a lit rear plate lamp
    zf, zr = k["plate"]
    if zf is not None:
        put_box("detail_black", v, half + 0.9, 0.0, zf, 0.8, 56.0, 13.0)
        put_box("plate", v, half + 1.4, 0.0, zf, 0.6, 52.0, 11.0)
    put_box("detail_black", v, -half - 0.4, 0.0, zr, 0.8, 56.0, 13.0)
    put_box("plate", v, -half - 0.9, 0.0, zr, 0.6, 52.0, 11.0)
    put_box("detail_lens", v, -half - 0.45, 0.0, zr + 7.0, 0.6, 14.0, 1.5)
    # badges: invented names only, never real brands
    shape, _name = v["brand"]
    bf, br = k["badge"]
    put_badge(shape, v, half + 0.9, bf)
    put_badge(shape, v, -half - 0.8, br)
    if k["wm"] is not None:
        put_box("badge_cube", v, -half - 0.7, 0.0, k["wm"], 0.5, 4.2 * WORDMARK[kind], 2.2)
    # door handles, exhaust tips, roof antenna fin
    handle_x = (30.0, -70.0) if kind in ("sedan", "hatch", "suv", "bigsuv") else (-10.0,)
    for ly in (-(bw - 0.2), bw - 0.2):
        for hxx in handle_x:
            put_box("badge_cube", v, hxx, ly, z0 + 35.0, 9.0, 1.0, 1.6)
    er = 3.8 if v["lux"] else 3.2
    for ey in (-(bw * 0.55), bw * 0.55):
        put_box("badge_cyl", v, -half - 0.4, ey, z0 - 4.0, 2.0 * er, 2.0 * er, 3.2, pitch=90.0)
    put_box("detail_black", v, (k["glass"][0] + k["glass"][1]) / 2.0 - 30.0, 0.0, roof + 2.0, 10.0, 2.2, 5.0)


def pick_car(r, x, y, yaw, lux, kind=None):
    table = LUX_KINDS if lux else STD_KINDS
    if kind is None:
        kind = wchoice(r, table)
    paint = wchoice(r, PAINT_LUX if lux else PAINT_STD)
    shape, name = r.choice(BADGES[kind if lux else "std"])
    return {"x": x, "y": y, "yaw": yaw, "kind": kind, "paint": paint, "brand": (shape, name),
            "lux": lux}


# ------------------------------------------------------------------ streets, junctions, links
def dedupe(rects, name):
    seen, out = set(), []
    for r in rects:
        key = tuple(round(v, 3) for v in r)
        if key in seen:
            log("%s lists %s twice: built once" % (name, tuple(r)))
            continue
        seen.add(key)
        out.append(tuple(r))
    return out


def make_streets():
    out = []
    for i, (x0, x1, y0, y1) in enumerate(dedupe(cp.AVENUES, "AVENUES")):
        out.append(dict(name="ave%d" % i, ax="y", c=(x0 + x1) / 2.0, hc=(x1 - x0) / 2.0 - SIDEWALK,
                        a0=y0, a1=y1))
    for i, (x0, x1, y0, y1) in enumerate(dedupe(cp.CROSS_STREETS, "CROSS_STREETS")):
        out.append(dict(name="cross%d" % i, ax="x", c=(y0 + y1) / 2.0, hc=(y1 - y0) / 2.0 - SIDEWALK,
                        a0=x0, a1=x1))
    for st in out:
        st["hb"] = st["hc"] + SIDEWALK
    return out


def make_links(streets):
    """Stretches of each street between the junction boxes (hb each way), dead ends at open extents."""
    avs = [s for s in streets if s["ax"] == "y"]
    crs = [s for s in streets if s["ax"] == "x"]
    links = []
    for a in avs:
        cuts = []
        for c in crs:
            if c["a0"] - 1.0 <= a["c"] <= c["a1"] + 1.0 and a["a0"] - 1.0 <= c["c"] <= a["a1"] + 1.0:
                cuts.append((c["c"] - c["hb"], c["c"] + c["hb"]))
        cuts.sort()
        cur = a["a0"]
        dead0 = True
        for lo, hi in cuts:
            if lo - cur >= 1.0:
                links.append(dict(st=a, s0=cur, s1=lo, dead0=dead0, dead1=False))
            cur = hi
            dead0 = False
        if a["a1"] - cur >= 1.0:
            links.append(dict(st=a, s0=cur, s1=a["a1"], dead0=dead0, dead1=True))
    for c in crs:
        cuts = []
        for a in avs:
            if a["a0"] - 1.0 <= c["c"] <= a["a1"] + 1.0 and c["a0"] - 1.0 <= a["c"] <= c["a1"] + 1.0:
                cuts.append((a["c"] - a["hb"], a["c"] + a["hb"]))
        cuts.sort()
        cur = c["a0"]
        dead0 = True
        for lo, hi in cuts:
            if lo - cur >= 1.0:
                links.append(dict(st=c, s0=cur, s1=lo, dead0=dead0, dead1=False))
            cur = hi
            dead0 = False
        if c["a1"] - cur >= 1.0:
            links.append(dict(st=c, s0=cur, s1=c["a1"], dead0=dead0, dead1=True))
    return links


def heading(link, d):
    """Yaw and side of the axis of traffic going d (+1 up s, -1 down), driving on the right:
    +y is right of +x, so eastbound keeps the +y half and northbound the -x half."""
    if link["st"]["ax"] == "x":
        return (0.0 if d > 0 else 180.0), (1.0 if d > 0 else -1.0)
    return (90.0 if d > 0 else 270.0), (-1.0 if d > 0 else 1.0)


def at(link, s, off):
    st = link["st"]
    return (s, st["c"] + off) if st["ax"] == "x" else (st["c"] + off, s)


def span(link, pad):
    lo = link["s0"] + (END_PAD if link["dead0"] else pad)
    hi = link["s1"] - (END_PAD if link["dead1"] else pad)
    return lo, hi


def surface(x, y):
    """Ground height and the label of what is under (x, y), from a short trace round the ground point."""
    z = CLEAR.ground(x, y)
    if z is None:
        return None, None
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    r = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, z + 150.0),
                                               unreal.Vector(x, y, z - 250.0),
                                               unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, IGNORE,
                                               unreal.DrawDebugTrace.NONE, True)
    h = CC.hit_of(r)
    if h is None:
        return z, None
    t = h.to_tuple()
    if not t[0]:
        return z, None
    a = t[9] if len(t) > 9 else None
    if a is None:
        return t[5].z, None
    return t[5].z, a.get_actor_label()


def road_ok(x, y, yaw, kind, what):
    """The carriageway under the car: five readings, all on job 15's asphalt, agreeing within SPREAD."""
    k = KINDS[kind]
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    ax = min(k["ax"], k["len"] / 2.0 - 10.0)
    hy = min(k["bw"] - 20.0, 80.0)
    pts = [(0.0, 0.0), (ax, hy), (ax, -hy), (-ax, hy), (-ax, -hy)]
    zs = []
    for lx, ly in pts:
        px, py = x + c * lx - s * ly, y + s * lx + c * ly
        z, lab = surface(px, py)
        if z is None or lab is None or not lab.startswith(ROAD_OK):
            log("skip %s at (%.0f, %.0f): not on downtown asphalt (ground %s)" %
                (what, x, y, lab if lab is not None else "nothing"))
            COUNTS["off_road"] += 1
            return None
        zs.append(z)
    if max(zs) - min(zs) > SPREAD:
        log("skip %s at (%.0f, %.0f): road readings disagree (%s)" %
            (what, x, y, ", ".join("%.0f" % z for z in zs)))
        COUNTS["off_road"] += 1
        return None
    if abs(sum(zs) / len(zs) - ASPH_TOP) > 8.0:
        log("skip %s at (%.0f, %.0f): ground %.0f is not the asphalt top (%.0f)" %
            (what, x, y, sum(zs) / len(zs), ASPH_TOP))
        COUNTS["off_road"] += 1
        return None
    return sum(zs) / len(zs)


def footprint(x, y, yaw, front, rear, hw):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return [(x + c * lx - s * ly, y + s * lx + c * ly) for lx, ly in ((front, hw), (front, -hw),
                                                                      (-rear, -hw), (-rear, hw))]


def placed_total():
    return COUNTS["parked"] + COUNTS["moving"] + COUNTS["paseo"]


def place_car(v, x, y, z, yaw, role, seg):
    if placed_total() >= MAX_CARS:
        return False
    kind = v["kind"]
    k = KINDS[kind]
    front, rear, hw = k["len"] / 2.0 + 2.0, k["len"] / 2.0 + 2.0, k["bw"] + 12.0
    pts = footprint(x, y, yaw, front, rear, hw)
    x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts)
    y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts)
    what = "%s %s (%s) at (%.0f, %.0f)" % (kind, role, seg, x, y)
    if not CLEAR.is_clear(x0, x1, y0, y1, z + 4.0, z + CAR_H, margin=50.0, what=what):
        COUNTS["skipped"] += 1
        return False
    v.update(x=x, y=y, z=z, yaw=yaw)
    build_car(v)
    CLEAR.claim(x0, x1, y0, y1, z, z + CAR_H)
    COUNTS["parked" if role == "parked" else ("paseo" if role == "paseo" else "moving")] += 1
    return True


def fill_link(link, r):
    st = link["st"]
    seg = "%s %.0f..%.0f" % (st["name"], link["s0"], link["s1"])
    lo, hi = span(link, JPAD_PARK)
    if hi - lo < 3000.0:
        log("skip %s: only %.0f cm between the pads" % (seg, hi - lo))
        return
    COUNTS["links"] += 1
    # parked cars in slots along both kerbs, facing the travel direction on their side
    for d in (1.0, -1.0):
        yaw, side = heading(link, d)
        off = side * PARK_OFF
        n = int((hi - lo) // SLOT)
        if n < 1:
            continue
        start = lo + ((hi - lo) - n * SLOT) / 2.0
        for i in range(n):
            if r.random() > FILL or placed_total() >= MAX_CARS:
                continue
            s = start + (i + 0.5) * SLOT + r.uniform(-25.0, 25.0)
            x, y = at(link, s, off + r.uniform(-5.0, 5.0))
            lux = r.random() < LUX_SHARE
            kind = wchoice(r, LUX_KINDS if lux else STD_KINDS)
            z = road_ok(x, y, yaw, kind, "parked %s" % kind)
            if z is None:
                continue
            v = pick_car(r, x, y, yaw + r.uniform(-1.2, 1.2), lux, kind)
            place_car(v, x, y, z, v["yaw"], "parked", seg)
    # a few moving cars in the kerb-side lane each way, with open-road headways
    mlo, mhi = span(link, JPAD_MOVE)
    if mhi - mlo < 800.0:
        return
    for d in (1.0, -1.0):
        yaw, side = heading(link, d)
        off = side * OUT_OFF
        pos = r.uniform(0.0, 700.0)
        length = mhi - mlo
        while True:
            if placed_total() >= MAX_CARS:
                return
            lux = r.random() < LUX_SHARE
            kind = wchoice(r, LUX_KINDS if lux else STD_KINDS)
            ln = KINDS[kind]["len"]
            if pos + ln > length:
                break
            s = (mlo + pos + ln / 2.0) if d > 0 else (mhi - pos - ln / 2.0)
            x, y = at(link, s, off + r.uniform(-14.0, 14.0))
            z = road_ok(x, y, yaw, kind, "moving %s" % kind)
            if z is not None:
                v = pick_car(r, x, y, yaw + r.uniform(-1.0, 1.0), lux, kind)
                direction = ("north" if yaw == 90.0 else "south" if yaw == 270.0 else
                             "east" if yaw == 0.0 else "west")
                place_car(v, x, y, z, v["yaw"], "moving", "%s %s" % (seg, direction))
            pos += ln + r.uniform(*MOVE_GAP)


def fill_paseo(r):
    """Luxury cars on the Paseo carriageway: parked rows off both kerbs and a few moving
    cars in the inner lanes, clear of every cross-street crossing and the median."""
    _x0, _x1, y0, y1 = cp.PASEO_ROAD
    crossings = []
    for cx0, cx1, cy0, cy1 in cp.CROSS_STREETS:
        crossings.append((cy0 - JPAD_PARK, cy1 + JPAD_PARK))
    crossings.append((cp.AXIS[2] - JPAD_PARK, cp.AXIS[3] + JPAD_PARK))
    segs = []
    cuts = sorted(crossings)
    cur = y0 + END_PAD
    for lo, hi in cuts:
        if lo - cur >= SLOT_LUX:
            segs.append((cur, lo))
        cur = max(cur, hi)
    if y1 - END_PAD - cur >= SLOT_LUX:
        segs.append((cur, y1 - END_PAD))
    for si, (lo, hi) in enumerate(segs):
        seg = "paseo %d %.0f..%.0f" % (si, lo, hi)
        COUNTS["links"] += 1
        for side in (-1.0, 1.0):
            yaw = 90.0 if side < 0.0 else 270.0   # northbound on the west half, southbound east
            n = int((hi - lo) // SLOT_LUX)
            start = lo + ((hi - lo) - n * SLOT_LUX) / 2.0
            for i in range(n):
                if r.random() > FILL or placed_total() >= MAX_CARS:
                    continue
                s = start + (i + 0.5) * SLOT_LUX + r.uniform(-25.0, 25.0)
                x = PASEO_C + side * PASEO_PARK + r.uniform(-5.0, 5.0)
                kind = wchoice(r, LUX_KINDS)
                z = road_ok(x, s, yaw, kind, "paseo parked %s" % kind)
                if z is None:
                    continue
                v = pick_car(r, x, s, yaw + r.uniform(-1.2, 1.2), True, kind)
                place_car(v, x, s, z, v["yaw"], "paseo", seg)
        for side in (-1.0, 1.0):
            yaw = 90.0 if side < 0.0 else 270.0
            for lane in PASEO_LANES:
                pos = r.uniform(0.0, 700.0)
                while True:
                    if placed_total() >= MAX_CARS:
                        return
                    kind = wchoice(r, LUX_KINDS)
                    ln = KINDS[kind]["len"]
                    if pos + ln > hi - lo:
                        break
                    s = lo + pos + ln / 2.0
                    x = PASEO_C + side * lane + r.uniform(-14.0, 14.0)
                    z = road_ok(x, s, yaw, kind, "paseo moving %s" % kind)
                    if z is not None:
                        v = pick_car(r, x, s, yaw + r.uniform(-1.0, 1.0), True, kind)
                        place_car(v, x, s, z, v["yaw"], "paseo", seg)
                    pos += ln + r.uniform(*MOVE_GAP)


def main():
    global CLEAR, IGNORE
    log("destroyed %d old %s* actors" % (destroy_prefix(PREFIX), PREFIX))
    boxy_census()
    CLEAR = CC.Clearance(own_prefix=PREFIX, log=log)
    IGNORE = [a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
              if a.get_actor_label().startswith(PREFIX)]
    load_assets()
    log("assets loaded: %d meshes" % len(MESHES))
    streets = make_streets()
    for st in streets:
        log("street %s: ax %s c %.0f a0 %.0f a1 %.0f hc %.0f" %
            (st["name"], st["ax"], st["c"], st["a0"], st["a1"], st["hc"]))
    links = make_links(streets)
    log("%d links between the junction boxes" % len(links))
    for link in links:
        st = link["st"]
        fill_link(link, random.Random("%d:%s:%.0f" % (SEED, st["name"], link["s0"])))
        if placed_total() >= MAX_CARS:
            log("car cap %d reached: stopping the grid fill" % MAX_CARS)
            break
    if placed_total() < MAX_CARS:
        fill_paseo(random.Random("%d:paseo" % SEED))
    by_kind = {}
    for key in PARTS:
        if key.startswith("body_"):
            by_kind[key[5:]] = by_kind.get(key[5:], 0) + len(PARTS[key])
    log("placed %d parked + %d moving + %d paseo cars on %d links; skipped %d blocked, %d off the road; by type %s" %
        (COUNTS["parked"], COUNTS["moving"], COUNTS["paseo"], COUNTS["links"], COUNTS["skipped"],
         COUNTS["off_road"], by_kind))
    total = sum(len(ps) for ps in PARTS.values())
    log("photoreal detail: %d instanced pieces in %d part batches" % (total, len(PARTS)))
    spawn_isms()
    log("spawned %d instanced part actors" % len(PARTS))


try:
    main()
except Exception as e:  # noqa: BLE001
    log("FAILED: %s" % e)
    log(traceback.format_exc())
finally:
    try:
        with open(LOG_PATH, "w", encoding="utf-8") as f:
            f.write("\n".join(L) + "\n")
    except Exception:  # noqa: BLE001
        pass
