"""357. r3_traffic (label prefix r3tr_, folder City/Ring3/Traffic).

SWARM.md job 357, word for word: "Ring 3 parked cars along the kerbs and a few moving-car lanes, same car
look as job 20".

What it builds, and where: on every street in outskirts_plan.RING3_AVENUES and RING3_CROSS_STREETS (job 190's
network, needs 190 for the run order but the script checks the road is really there), parallel-parked cars in
slots along both kerbs and a few moving cars in one lane each way. The cars are street_traffic.py's photoreal
family (job 20): its SM_Traf_ body, glass and trim meshes of all six kinds, its tyres and rims, lamps, plates
and invented chrome badges, put together the way street_traffic.py, city_vehicles.py and r2_traffic.py do.
Paints are whites, silvers, greys, blacks and dark blues; no browns, nothing loud. No new meshes, no new
materials, no new assets.

Ring 3 life (SWARM.md 349-359, Dec 13) is layer 2 for ring 3, add-only: what stands on and between the
buildings 190-198 put up. This job covers all of ring 3's districts (357-359 cover all of ring 3). Nobody has
checked that the landscape reaches ring 3: where there is no road under a candidate (job 190 skipped that
stretch), the car is skipped and logged, and a district with nothing to stand on logs that and ends cleanly.

How it stays safe (additions only, CITY build-out rules):
- Destroys only r3tr_* actors at the start, touches nothing else, hides nothing.
- Every car is checked with city_clear.Clearance (own prefix r3tr_): the footprint box must be clear first.
- Like fix 154 on ring 2: ring3_roads' supporting r3rdx_asph_* fill boxes are left out of that
  clearance check (they are the road the car stands on, metres deep on graded
  streets), while every real obstacle is still checked.
- Every car must stand on job 190's asphalt: the ground under its centre and four corners is traced, and each
  reading must hit an r3rdx_asph_*, r3rdx_paint_*, r3rdx_manhole or r3rdx_drain actor (job 190's carriageway and
  its markings, never a sidewalk, kerb, landscape or another car). Readings that disagree by more than 15 cm
  (a grade, a kerb, a car roof) skip the car. Where job 190 has not built yet the ground is landscape and every
  candidate is skipped and logged.
- Junction boxes (the hb block lines, as job 190 draws them) keep a pad: moving cars stay 8.2 m clear,
  parked cars 10 m clear. Each placed car claims its box so no two cars overlap.
- Driving on the right, as street_traffic.py does (+y is to the right of +x): eastbound keeps the +y half,
  northbound the -x half; parked cars face the travel direction on their side.

The job-185 photoreal-pass lamp/plate/badge detail from r2_traffic.py is built in from the start: every car keeps its
position and heading; engine-cube lamp and plate stubs are layered assemblies with real thickness: a recessed
black housing behind each head and tail lens, a thin lit lens, a daytime-running strip, amber indicators,
reverse lamps, a full-width brake bar between the lamps on the luxury cars and a chrome rear garnish on all;
number plates get a black surround, a thinner face and a rear plate light; the badges are thin; chrome exhaust
tips, door handles and a roof antenna fin. The lit glass is the lamp work itself: every head, tail, brake,
indicator, reverse and plate lens is a thin emissive pane set in a recessed housing. The Traffic kit ships
body, glass, trim, tyre and rim car meshes only (there are no lamp, plate or badge meshes under Content), so
those small parts use the kit's own emissive and metal materials on the smallest primitives; no new mesh,
material or asset is made. No browns, no people. Every added part stays inside the car's claimed box.

Run in the live editor (PC session only, after ring3_roads_r.py has built the streets it drives on):
    py "Scripts/r3_traffic.py"
Log: r3_traffic.txt next to this script.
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
import outskirts_plan as OP  # noqa: E402

PREFIX = "r3tr_"
FOLDER = "City/Ring3/Traffic"
TRAF = "/Game/City/Traffic/"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
SEED = 35702

SIDEWALK = 500.0            # job 190's cross-section: 5 m sidewalks, 20 m carriageway
PARK_OFF = 875.0            # parked row centre off the axis (street_traffic.py's LANE_PARK)
OUT_OFF = 575.0             # moving lane: the kerb-side lane each way (its LANE_OUT)
JPAD_MOVE = 820.0           # moving cars stay this clear of a junction box (zebra + stop bar)
JPAD_PARK = 1000.0          # parked cars stay this clear of a junction box
END_PAD = 1000.0            # from a dead street end
SLOT = 620.0                # parallel-parking slot length
FILL = 0.55                # share of slots with a car
SPREAD = 15.0               # most the five ground readings under a car may disagree (cm)
CAR_H = 200.0               # clearance height of every car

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
# Dims in car-local cm (x forward, y right, z up from the road top). The photoreal detail hangs off them:
# glass (x0, x1, z0, z1) is the greenhouse, z0 the body underside, roof the roof-panel top.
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
LUX_SHARE = 0.15            # most ring 3 cars are standard models, a few are luxury
# street_traffic.py's paints without the browns (champagne, sand), the loud ones (red, rosso, arancio,
# verde, green) and the fleet-only look: whites, silvers, greys, blacks, dark blues.
PAINT_STD = [("white", 3.0), ("black", 3.0), ("silver", 3.0), ("graphite", 2.5), ("grey", 2.5), ("navy", 1.2),
             ("blue", 0.8)]
PAINT_LUX = [("perla", 2.5), ("nero", 3.0), ("grigio", 3.0), ("argento", 2.0), ("notte", 2.0)]
BADGES = {"std": [("disc", "Norra"), ("bar", "Taleo"), ("square", "Brevik")],
          "coupe": [("disc", "Valcor"), ("oval", "Kestrel")],
          "gt": [("diamond", "Aurelio"), ("twin", "Solenne")],
          "bigsuv": [("bar", "Montclair"), ("square", "Vantor")]}
WORDMARK = {"coupe": 6, "gt": 7, "bigsuv": 9}   # letters of the invented word mark (a chrome bar this long)

MATS = {}
MESHES = {}
PARTS = {}
COUNTS = {"moving": 0, "parked": 0, "skipped": 0, "off_road": 0, "links": 0}
CLEAR = None
IGNORE = []


def destroy_prefix(prefix):
    n = 0
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith(prefix):
            eas.destroy_actor(a)
            n += 1
    return n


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
        put_box("badge_cyl", v, lx, 0.0, lz, 8.0 if shape == "disc" else 12.0, 8.0 if shape == "disc" else 7.0, 0.6,
                pitch=90.0)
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
    hxf, hxb = half + 0.4, half - 1.5          # front lens face / housing centre (the KINDS lamp x is inside the body)
    txf, txb = -half - 0.4, -half + 1.5         # rear lens face / housing centre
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
        # a chrome tip at the bumper face; 3.2 long so it stays inside the car's claimed box
        put_box("badge_cyl", v, -half - 0.4, ey, z0 - 4.0, 2.0 * er, 2.0 * er, 3.2, pitch=90.0)
    put_box("detail_black", v, (k["glass"][0] + k["glass"][1]) / 2.0 - 30.0, 0.0, roof + 2.0,
            10.0, 2.2, 5.0)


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
    for i, (x0, x1, y0, y1) in enumerate(dedupe(OP.RING3_AVENUES, "RING3_AVENUES")):
        out.append(dict(name="ave%d" % i, ax="y", c=(x0 + x1) / 2.0, hc=(x1 - x0) / 2.0 - SIDEWALK,
                        a0=y0, a1=y1))
    for i, (x0, x1, y0, y1) in enumerate(dedupe(OP.RING3_CROSS_STREETS, "RING3_CROSS_STREETS")):
        out.append(dict(name="cross%d" % i, ax="x", c=(y0 + y1) / 2.0, hc=(y1 - y0) / 2.0 - SIDEWALK,
                        a0=x0, a1=x1))
    for st in out:
        st["hb"] = st["hc"] + SIDEWALK
    return out


def make_links(streets):
    """Stretches of each street between the junction boxes (hb each way), with dead ends at open extents."""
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
    """Yaw and the side of the axis (sign of the offset) of traffic going d (+1 up s, -1 down), driving on
    the right: +y is right of +x, so eastbound keeps the +y half and northbound the -x half."""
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


ROAD_OK = ("r3rdx_asph", "r3rdx_paint", "r3rdx_manhole", "r3rdx_drain")

# Like fix 154 on ring 2: on graded ring 3 streets the asphalt sits on deep fill boxes
# (ring3_roads_r's pbox() runs r3rdx_asph_* from the asphalt top down to the
# ground, metres deep on a grade). A car stands 4 cm above the road top, but
# at the uphill end of its footprint the pitched fill's obstacle box reaches
# past that 4 cm gap, so Clearance rejects the car against its own road.
# The road the car stands on must not count as an obstacle: drop those boxes
# from the scan and keep checking everything real (kerbs are thin surfaces,
# lamps, trees, buildings still block).
ROAD_FILL_PREFIXES = ("r3rdx_asph",)


def drop_road_fill():
    """Null out ring3_roads' supporting asphalt-fill boxes in this run's
    Clearance scan so cars on graded streets are not rejected by their own
    road. Returns how many boxes were dropped."""
    n = 0
    for i, (box, who) in enumerate(CLEAR.boxes):
        if box is not None and who.startswith(ROAD_FILL_PREFIXES):
            CLEAR.boxes[i] = (None, who)
            CLEAR.refs[i] = None
            n += 1
    if n:
        for path in list(CLEAR.by_comp):
            kept = [i for i in CLEAR.by_comp[path] if CLEAR.boxes[i][0] is not None]
            CLEAR.by_comp[path] = kept
    return n


def surface(x, y):
    """Ground height and the label of what is under (x, y), from a short trace just round the ground point."""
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
    """The carriageway under the car: five readings, all on job 190's asphalt, agreeing within SPREAD."""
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
            log("skip %s at (%.0f, %.0f): not on a ring 3 road (ground %s)" %
                (what, x, y, lab if lab is not None else "nothing"))
            COUNTS["off_road"] += 1
            return None
        zs.append(z)
    if max(zs) - min(zs) > SPREAD:
        log("skip %s at (%.0f, %.0f): road readings disagree (%s)" %
            (what, x, y, ", ".join("%.0f" % z for z in zs)))
        COUNTS["off_road"] += 1
        return None
    return sum(zs) / len(zs)


def footprint(x, y, yaw, front, rear, hw):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return [(x + c * lx - s * ly, y + s * lx + c * ly) for lx, ly in ((front, hw), (front, -hw),
                                                                      (-rear, -hw), (-rear, hw))]


def place_car(v, x, y, z, yaw, role, seg):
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
    COUNTS["parked" if role == "parked" else "moving"] += 1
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
            if r.random() > FILL:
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
                place_car(v, x, y, z, v["yaw"], "moving %s" % ("north" if yaw == 90.0 else
                           "south" if yaw == 270.0 else "east" if yaw == 0.0 else "west"), seg)
            pos += ln + r.uniform(2000.0, 6000.0)


def main():
    global CLEAR, IGNORE
    log("destroyed %d old %s* actors" % (destroy_prefix(PREFIX), PREFIX))
    CLEAR = CC.Clearance(own_prefix=PREFIX, log=log)
    log("left %d ring 3 asphalt-fill boxes out of the car check (fix 154)" % drop_road_fill())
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
    by_kind = {}
    for key in PARTS:
        if key.startswith("body_"):
            by_kind[key[5:]] = by_kind.get(key[5:], 0) + len(PARTS[key])
    log("placed %d parked + %d moving cars on %d links; skipped %d blocked, %d off the road; by type %s" %
        (COUNTS["parked"], COUNTS["moving"], COUNTS["links"], COUNTS["skipped"], COUNTS["off_road"], by_kind))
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
