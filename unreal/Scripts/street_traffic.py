"""street_traffic: lamps, street trees and cars on the new city streets (job 20 of the office swarm).

SWARM.md job 20, word for word:
"The old lamps (job 6, `lampx_`), street trees (job 5, `treex_`) and cars (job 3, `carx_`) stood on the old road
grid. Rebuild those instanced actors along the new streets with the same part builders (lamps every 25 m on both
sidewalks, street trees between them, cars driving in lanes and parked along the kerbs, luxury models on the
Paseo with invented badges). Keep the ones outside the city grid (shore, park) where they are."

What it does (label prefix trafx_, folder City/Traffic, assets only in /Game/City/Traffic):
1. REMOVALS. Reads every carx_ / lampx_ / treex_ instanced actor. A car, lamp or tree is kept when its anchor
   (car body centre, lamp base, tree trunk) lies outside the city grid (the union of every block, street, the AXIS
   and the Paseo carriageway and promenade in city_plan); its other parts (wheels, arms, crowns) follow the
   anchor nearest to them. The instanced components are rebuilt with only the kept instances (an actor left with
   nothing is destroyed). Dropped and kept counts are logged; the dropped transforms are saved to
   street_traffic_removed.json next to this script.
2. EVERY GRID STREET (4 avenues, 6 cross streets incl. the AXIS; 30 m wide, 5 m sidewalks): lamps every 25 m on both
   sidewalks 60 cm in from the kerb (arm and head reaching over the road), street trees with grates between the
   lamps, cars driving in two lanes each way (driving on the right) with real headways and a few queues, and cars
   parked along both kerbs. Junctions (the whole crossing rectangle plus a margin for the zebra crossings) stay
   free of cars, lamps and trees.
3. THE PASEO carriageway (x -5330..-3330, median in the middle): luxury cars only (low coupes, grand tourers, big
   SUVs, invented brands: Valcor, Kestrel, Aurelio, Solenne, Montclair, Vantor), driving and parked, clear of the
   crossings opposite every cross street. No lamps or trees there: the promenade and median belong to job 19.
4. Everything is instanced (one actor per part). Safe to re-run: it destroys every trafx_ actor first; the removal
   step is idempotent (a second run finds nothing more to drop).

Part builders are the ones of the earlier jobs, copied and improved (credit):
  cars   <- bay_cars_detail.py (side profile cut by the plan outline, greenhouse, trim, ring tyres with recessed
            rims); new here: body also cut by a front view (sills, tucked shoulders), a glasshouse narrower than the
            body with raked pillars, arch flares, bumper bands, hatchback, coupe, grand tourer and big SUV bodies, clear-coat paint, mirrors,
            number plates, chrome badges and word marks, low-profile tyres with ten-spoke rims on the luxury cars.
  trees  <- street_life.py (job 19; the park job's tree builder): root flare, forked trunk with a clear 2.5 m, scaffold
            limbs, twigs and masked leaf-card clusters, 6-9 m, natural mid greens; plus a steel grate per tree.
  lamps  <- bay_lamps_detail.py (pole, collar, arm, flat LED head with an emissive lens, no light actors); new here:
            a tapered pole mesh, a curved arm, bigger base.
Never saves. Assets are new (SM_Traf_*, M_Traf_*), so the older Bay assets the kept instances use are not changed.

Run in the live editor:
    py "Scripts/street_traffic.py"
Log: street_traffic.txt next to this script.
"""
import importlib
import json
import math
import os
import random
import struct
import sys
import traceback
import zlib

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_plan as cp  # noqa: E402
importlib.reload(cp)

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
GS = unreal.GeometryScript_Primitives
MQ = unreal.GeometryScript_MeshQueries

BASE = os.path.splitext(os.path.abspath(__file__))[0]
LOG_PATH = BASE + ".txt"
REMOVED_PATH = BASE + "_removed.json"

PREFIX = "trafx_"
FOLDER = "City/Traffic"
ASSETS = "/Game/City/Traffic"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
SEED = 2012

G = cp.G                         # street surface z
KERB_H = 15.0                    # job 15 builds 15 cm kerbs
SIDEWALK_TOP = G + KERB_H        # assumed paver top; set to G if job 15 lays the pavers flush
DRIVE_RIGHT = True               # driving on the right (unreal: +y is to the right of +x)
PASEO_FURNITURE = False          # lamps/trees on the Paseo belong to job 19 (street_life)

# ---- what job 3, 5, 6 left behind: label prefix -> label prefix of the actors that give each object's position
OLD = {"carx_": "carx_body_", "lampx_": "lampx_base", "treex_": "treex_trunk"}
ANCHOR_RADIUS = 800.0            # a part belongs to the nearest anchor within this distance (cm)

# ---- street layout
SIDEWALK = cp.SIDEWALK
LAMP_SPACING = 2500.0
LAMP_KERB_IN = 60.0              # lamp pole 60 cm in from the kerb
TREE_KERB_IN = 150.0
LAMP_TOP = 850.0                 # pole top above street level
LAMP_REACH = 190.0               # lamp head centre beyond the pole, towards the road
LANE_PARK = 875.0                # grid street: offsets from the street axis (cm) of the parked row, outer and inner lane
LANE_OUT = 575.0
LANE_IN = 225.0
JUNCTION_CAR_PAD = 800.0         # no moving car closer than this to a junction rectangle (zebra crossings)
JUNCTION_PARK_PAD = 1000.0
PASEO_CROSS_PAD = 800.0          # Paseo: clear of each crossing's width plus this on both sides
PASEO_PARK = 120.0               # Paseo: offsets from the kerb of the parked row and the two lane centres
PASEO_LANES = (405.0, 735.0)
SLOT = 620.0                     # parallel-parking slot length
SLOT_LUX = 700.0
FILL = 0.62                      # share of slots with a car
FILL_LUX = 0.72

# ------------------------------------------------------------------ car types (car-local cm: x forward, z up)
# "top": upper outline of the body side from tail to nose; the underside with the arches is added by body_profile.
# "glass": greenhouse side profile (base sunk into the body); "roof": roof panel on top of the glass.
KINDS = {
    "sedan": {
        "len": 430.0, "bw": 90.0, "gw": 76.0, "ax": 130.0, "tw": 24.0, "wheel": "std",
        "wr": 33.0, "ra": 38.0, "z0": 22.0,
        "top": [(-205.0, 22.0), (-215.0, 36.0), (-215.0, 72.0), (-211.0, 88.0), (-198.0, 95.0), (-128.0, 98.0),
                (88.0, 96.0), (150.0, 90.0), (190.0, 81.0), (209.0, 68.0), (215.0, 56.0), (215.0, 36.0),
                (205.0, 22.0)],
        "glass": [(-132.0, 92.0), (92.0, 90.0), (30.0, 137.0), (-72.0, 137.0)],
        "roof": [(-74.0, 135.5), (32.0, 135.5), (29.0, 141.0), (-20.0, 142.5), (-70.0, 141.0)],
        "head": (213.0, 62.0, 8.0), "tail": (-214.5, 64.0, 8.0), "grille": (38.0, 52.0), "gh": 34.0,
        "hy": 42.0, "lw": 30.0, "mir": (62.0, 95.0), "plate": (45.0, 48.0), "badge": (55.0, 62.0), "wm": None},
    "hatch": {
        "len": 392.0, "bw": 88.0, "gw": 74.0, "ax": 122.0, "tw": 22.0, "wheel": "std",
        "wr": 31.0, "ra": 36.0, "z0": 20.0,
        "top": [(-190.0, 20.0), (-196.0, 34.0), (-196.0, 78.0), (-192.0, 94.0), (-180.0, 101.0), (-120.0, 103.0),
                (72.0, 97.0), (128.0, 91.0), (166.0, 81.0), (188.0, 68.0), (196.0, 56.0), (196.0, 36.0),
                (188.0, 20.0)],
        "glass": [(-186.0, 98.0), (74.0, 95.0), (26.0, 142.0), (-150.0, 144.0)],
        "roof": [(-152.0, 142.5), (28.0, 142.5), (25.0, 148.0), (-60.0, 149.5), (-148.0, 148.0)],
        "head": (194.0, 62.0, 8.0), "tail": (-195.0, 64.0, 10.0), "grille": (38.0, 50.0), "gh": 32.0,
        "hy": 40.0, "lw": 28.0, "mir": (46.0, 100.0), "plate": (44.0, 46.0), "badge": (54.0, 62.0), "wm": None},
    "suv": {
        "len": 430.0, "bw": 90.0, "gw": 76.0, "ax": 130.0, "tw": 24.0, "wheel": "std",
        "wr": 36.0, "ra": 41.0, "z0": 26.0,
        "top": [(-206.0, 26.0), (-215.0, 40.0), (-215.0, 84.0), (-212.0, 106.0), (-204.0, 112.0), (100.0, 110.0),
                (150.0, 105.0), (192.0, 95.0), (210.0, 80.0), (215.0, 64.0), (215.0, 40.0), (206.0, 26.0)],
        "glass": [(-206.0, 104.0), (104.0, 104.0), (48.0, 164.0), (-186.0, 164.0)],
        "roof": [(-188.0, 162.5), (50.0, 162.5), (47.0, 169.0), (-60.0, 171.0), (-184.0, 169.0)],
        "head": (213.5, 72.0, 9.0), "tail": (-214.5, 76.0, 12.0), "grille": (42.0, 60.0), "gh": 34.0,
        "hy": 42.0, "lw": 30.0, "mir": (96.0, 108.0), "plate": (50.0, 54.0), "badge": (62.0, 90.0), "wm": None},
    # --- luxury: low coupe, grand tourer, big SUV (the Paseo)
    "coupe": {
        "len": 452.0, "bw": 99.0, "gw": 84.0, "ax": 138.0, "tw": 28.0, "wheel": "lux",
        "wr": 34.0, "ra": 39.0, "z0": 16.0,
        "top": [(-218.0, 16.0), (-226.0, 30.0), (-226.0, 64.0), (-221.0, 84.0), (-205.0, 95.0), (-140.0, 101.0),
                (-60.0, 99.0), (40.0, 93.0), (110.0, 83.0), (170.0, 72.0), (212.0, 58.0), (226.0, 44.0),
                (226.0, 28.0), (216.0, 16.0)],
        "glass": [(-128.0, 96.0), (72.0, 88.0), (6.0, 117.0), (-86.0, 117.0)],
        "roof": [(-88.0, 115.5), (8.0, 115.5), (5.0, 119.0), (-40.0, 120.5), (-85.0, 119.0)],
        "head": (224.0, 40.0, 6.0), "tail": (-224.5, 52.0, 8.0), "grille": (24.0, 36.0), "gh": 44.0,
        "hy": 60.0, "lw": 46.0, "mir": (45.0, 92.0), "plate": (None, 46.0), "badge": (39.0, 59.0), "wm": 35.0},
    "gt": {
        "len": 480.0, "bw": 96.0, "gw": 82.0, "ax": 148.0, "tw": 27.0, "wheel": "lux",
        "wr": 35.0, "ra": 40.0, "z0": 18.0,
        "top": [(-232.0, 18.0), (-240.0, 34.0), (-240.0, 76.0), (-236.0, 94.0), (-222.0, 104.0), (-170.0, 108.0),
                (-90.0, 108.0), (30.0, 104.0), (120.0, 98.0), (190.0, 88.0), (228.0, 76.0), (240.0, 60.0),
                (240.0, 38.0), (230.0, 18.0)],
        "glass": [(-150.0, 104.0), (48.0, 100.0), (-12.0, 136.0), (-100.0, 136.0)],
        "roof": [(-102.0, 134.5), (-10.0, 134.5), (-13.0, 139.0), (-55.0, 140.5), (-98.0, 139.0)],
        "head": (238.0, 52.0, 8.0), "tail": (-238.5, 62.0, 8.0), "grille": (40.0, 56.0), "gh": 42.0,
        "hy": 60.0, "lw": 46.0, "mir": (42.0, 100.0), "plate": (None, 46.0), "badge": (50.0, 68.0), "wm": 38.0},
    "bigsuv": {
        "len": 514.0, "bw": 102.0, "gw": 88.0, "ax": 164.0, "tw": 30.0, "wheel": "lux",
        "wr": 43.0, "ra": 48.0, "z0": 30.0,
        "top": [(-249.0, 30.0), (-257.0, 46.0), (-257.0, 98.0), (-253.0, 122.0), (-244.0, 130.0), (110.0, 128.0),
                (180.0, 122.0), (232.0, 110.0), (252.0, 94.0), (257.0, 76.0), (257.0, 48.0), (247.0, 30.0)],
        "glass": [(-248.0, 120.0), (120.0, 122.0), (62.0, 186.0), (-232.0, 186.0)],
        "roof": [(-234.0, 184.5), (64.0, 184.5), (61.0, 191.0), (-60.0, 193.0), (-230.0, 191.0)],
        "head": (255.0, 62.0, 12.0), "tail": (-256.0, 90.0, 14.0), "grille": (44.0, 68.0), "gh": 46.0,
        "hy": 64.0, "lw": 48.0, "mir": (88.0, 128.0), "plate": (None, 62.0), "badge": (62.0, 80.0), "wm": 50.0},
}
STD_KINDS = [("sedan", 45.0), ("hatch", 25.0), ("suv", 30.0)]
LUX_KINDS = [("coupe", 35.0), ("gt", 35.0), ("bigsuv", 30.0)]
WHEELS = {"std": (0.65, 5, 4.0), "lux": (0.74, 10, 2.6)}      # rim share of the tyre, spokes, spoke half width

# paint: (name, linear base colour, metallic, weight)
PAINT_STD = [("white", (0.48, 0.48, 0.47), 0.15, 3.0), ("black", (0.012, 0.012, 0.014), 0.3, 3.0),
             ("silver", (0.30, 0.31, 0.32), 0.65, 3.0), ("graphite", (0.055, 0.058, 0.064), 0.55, 2.5),
             ("grey", (0.14, 0.145, 0.15), 0.5, 2.5), ("navy", (0.008, 0.014, 0.055), 0.45, 2.0),
             ("red", (0.17, 0.008, 0.012), 0.35, 1.2), ("blue", (0.012, 0.04, 0.13), 0.45, 1.2),
             ("green", (0.012, 0.04, 0.026), 0.35, 0.4)]
PAINT_LUX = [("nero", (0.008, 0.008, 0.010), 0.4, 3.0), ("perla", (0.50, 0.49, 0.47), 0.3, 2.5),
             ("grigio", (0.10, 0.108, 0.115), 0.6, 3.0), ("argento", (0.30, 0.31, 0.32), 0.7, 2.0),
             ("notte", (0.006, 0.012, 0.05), 0.5, 2.0), ("rosso", (0.17, 0.006, 0.010), 0.4, 1.5),
             ("champagne", (0.26, 0.21, 0.13), 0.65, 1.0)]

# invented brands: (badge shape, name). Shapes: disc, oval, diamond, twin, bar, square
BRANDS = {"std": [("disc", "Norra"), ("bar", "Taleo"), ("square", "Brevik")],
          "coupe": [("disc", "Valcor"), ("oval", "Kestrel")],
          "gt": [("diamond", "Aurelio"), ("twin", "Solenne")],
          "bigsuv": [("bar", "Montclair"), ("square", "Vantor")]}

# how GeometryScript's extrude behaves here; checked once by calibrate() on a small test piece (as bay_cars_detail)
SIDE_ROLL = -90.0
SIDE_DIR = -1.0
WIND = 1.0
FRONT_YAW = 90.0     # front-view profiles (y, z) extruded along x: yaw on top of SIDE_ROLL
FRONT_D = -1.0       # direction of that extrusion along x
FRONT_OK = True

L = []


def log(msg):
    L.append(str(msg))
    print(str(msg))


# ------------------------------------------------------------------ small helpers
def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def wchoice(rng, table):
    """table: [(item, weight)] or items whose last element is the weight."""
    total = sum(t[-1] for t in table)
    r = rng.uniform(0.0, total)
    acc = 0.0
    for t in table:
        acc += t[-1]
        if r <= acc:
            return t
    return table[-1]


def destroy_prefix(prefix):
    n = 0
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith(prefix):
            eas.destroy_actor(a)
            n += 1
    return n


# ------------------------------------------------------------------ the city grid
def grid_rects():
    r = [cp.block(n) for n in cp.blocks()]
    r += list(cp.AVENUES) + list(cp.CROSS_STREETS) + [cp.AXIS, cp.PASEO_ROAD, cp.PASEO_WALK]
    return r


GRID = None


def in_grid(x, y):
    for x0, x1, y0, y1 in GRID:
        if x0 <= x <= x1 and y0 <= y <= y1:
            return True
    return False


# ------------------------------------------------------------------ 1. removals
def ism_comps(actor):
    return list(actor.get_components_by_class(unreal.InstancedStaticMeshComponent))


def check_old_present():
    labels = [a.get_actor_label() for a in eas.get_all_level_actors()]
    missing = [p for p in OLD if not any(lb.startswith(p) for lb in labels)]
    return missing


def remove_old():
    """Rebuilds carx_ / lampx_ / treex_ actors with only the instances outside the city grid."""
    dropped_json = {}
    totals = {}
    for prefix, anchor_prefix in OLD.items():
        mine = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(prefix)]
        data = []
        anchors = []
        for a in mine:
            lab = a.get_actor_label()
            for c in ism_comps(a):
                ts = [c.get_instance_transform(i, True) for i in range(c.get_instance_count())]
                data.append((a, c, ts))
                if lab.startswith(anchor_prefix):
                    anchors += [(t.translation.x, t.translation.y) for t in ts]

        def keep(t):
            x, y = t.translation.x, t.translation.y
            if anchors:
                best = min(anchors, key=lambda p: (p[0] - x) ** 2 + (p[1] - y) ** 2)
                if (best[0] - x) ** 2 + (best[1] - y) ** 2 <= ANCHOR_RADIUS ** 2:
                    x, y = best
            return not in_grid(x, y)

        d_inst = k_inst = 0
        gone_actors = 0
        for a, c, ts in data:
            kept = [t for t in ts if keep(t)]
            drop = [t for t in ts if not keep(t)]
            if drop:
                c.clear_instances()
                if kept:
                    c.add_instances(kept, False, True)
                dropped_json.setdefault(a.get_actor_label(), []).extend(
                    [[t.translation.x, t.translation.y, t.translation.z, t.rotation.rotator().pitch,
                      t.rotation.rotator().yaw, t.rotation.rotator().roll, t.scale3d.x, t.scale3d.y,
                      t.scale3d.z] for t in drop])
            d_inst += len(drop)
            k_inst += len(kept)
        # an actor with no instance left at all goes
        for a in mine:
            if all(c.get_instance_count() == 0 for c in ism_comps(a)):
                eas.destroy_actor(a)
                gone_actors += 1
        a_drop = sum(1 for p in anchors if in_grid(p[0], p[1]))
        totals[prefix] = (a_drop, len(anchors) - a_drop, d_inst, k_inst, len(mine), gone_actors)
        log(f"removals {prefix}*: {len(mine)} actors; objects dropped {a_drop}, kept {len(anchors) - a_drop} "
            f"(by {anchor_prefix}*); instances dropped {d_inst}, kept {k_inst}; {gone_actors} actors left empty "
            f"and destroyed")
    if dropped_json:
        with open(REMOVED_PATH, "w", encoding="utf-8") as f:
            json.dump({"note": "x, y, z, pitch, yaw, roll, sx, sy, sz of every instance dropped by street_traffic",
                       "dropped": dropped_json}, f)
        log(f"dropped transforms saved to {REMOVED_PATH}")
    return totals


# ------------------------------------------------------------------ materials
def get_mat(name):
    m = unreal.load_asset(f"{ASSETS}/{name}") or tools.create_asset(name, ASSETS, unreal.Material,
                                                                   unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {ASSETS}/{name}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log(f"  note: {name}: used_with_instanced_static_meshes not set ({e})")
    return m


def make_mat(name, rgb, rough, emit=None, base=None, metal=0.0, coat=False, two_sided=False, vary=None):
    """Plain material ASSETS/name, rebuilt on every run. emit: emissive multiplier of rgb (lights). base: base colour
    when it differs from rgb. coat: clear-coat paint (falls back to plain gloss). vary=(lo, hi): per-instance
    brightness through PerInstanceRandom (leaves)."""
    m = get_mat(name)
    if two_sided:
        m.set_editor_property("two_sided", True)
    bc = base if base is not None else rgb
    col = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -700, 0)
    col.set_editor_property("constant", unreal.LinearColor(bc[0], bc[1], bc[2], 1.0))
    out = col
    if vary is not None:
        try:
            rnd = mel.create_material_expression(m, unreal.MaterialExpressionPerInstanceRandom, -700, 200)
            lerp = mel.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -500, 200)
            lerp.set_editor_property("const_a", float(vary[0]))
            lerp.set_editor_property("const_b", float(vary[1]))
            mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -300, 0)
            ok = (mel.connect_material_expressions(rnd, "", lerp, "Alpha")
                  and mel.connect_material_expressions(col, "", mul, "A")
                  and mel.connect_material_expressions(lerp, "", mul, "B"))
            if not ok:
                raise RuntimeError("a pin did not connect")
            out = mul
        except Exception as e:  # noqa: BLE001
            log(f"  note: {name}: no per-instance brightness ({e})")
            out = col
    mel.connect_material_property(out, "", MP.MP_BASE_COLOR)
    coat_ok = False
    if coat:
        try:
            pin0 = [getattr(MP, n) for n in dir(MP) if n.upper().replace("_", "") in ("MPCUSTOMDATA0", "MPCLEARCOAT")]
            pin1 = [getattr(MP, n) for n in dir(MP) if n.upper().replace("_", "") in ("MPCUSTOMDATA1", "MPCLEARCOATROUGHNESS")]
            if not pin0 or not pin1:
                raise RuntimeError("no clear-coat pins in unreal.MaterialProperty: "
                                   + ",".join(n for n in dir(MP) if "CUSTOM" in n.upper() or "COAT" in n.upper()))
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
    r.set_editor_property("r", float(rough))
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    if metal:
        mt = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -600, 300)
        mt.set_editor_property("r", float(metal))
        mel.connect_material_property(mt, "", MP.MP_METALLIC)
    if emit:
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -600, 400)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * emit, rgb[1] * emit, rgb[2] * emit, 1.0))
        mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)

    mel.recompile_material(m)
    return m


def make_grate_mat():
    """Steel grate: a 10 x 10 grid of dark slots between lighter bars, from the cube's UVs. Falls back to flat steel."""
    m = get_mat("M_Traf_Grate")
    try:
        uv = mel.create_material_expression(m, unreal.MaterialExpressionTextureCoordinate, -1500, 0)
        uv.set_editor_property("u_tiling", 10.0)
        uv.set_editor_property("v_tiling", 10.0)
        fr = mel.create_material_expression(m, unreal.MaterialExpressionFrac, -1300, 0)
        sub = mel.create_material_expression(m, unreal.MaterialExpressionSubtract, -1100, 0)
        sub.set_editor_property("const_b", 0.5)
        ab = mel.create_material_expression(m, unreal.MaterialExpressionAbs, -900, 0)
        mr = mel.create_material_expression(m, unreal.MaterialExpressionComponentMask, -700, -60)
        mr.set_editor_property("r", True)
        mr.set_editor_property("g", False)
        mg = mel.create_material_expression(m, unreal.MaterialExpressionComponentMask, -700, 60)
        mg.set_editor_property("r", False)
        mg.set_editor_property("g", True)
        mx = mel.create_material_expression(m, unreal.MaterialExpressionMax, -500, 0)
        s2 = mel.create_material_expression(m, unreal.MaterialExpressionSubtract, -350, 0)
        s2.set_editor_property("const_b", 0.30)
        m2 = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -200, 0)
        m2.set_editor_property("const_b", 40.0)
        sat = mel.create_material_expression(m, unreal.MaterialExpressionSaturate, -50, 0)
        hole = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -200, 200)
        hole.set_editor_property("constant", unreal.LinearColor(0.003, 0.003, 0.004, 1.0))
        bar = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -200, 300)
        bar.set_editor_property("constant", unreal.LinearColor(0.04, 0.042, 0.046, 1.0))
        lp = mel.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, 150, 100)
        ok = (mel.connect_material_expressions(uv, "", fr, "")
              and mel.connect_material_expressions(fr, "", sub, "")
              and mel.connect_material_expressions(sub, "", ab, "")
              and mel.connect_material_expressions(ab, "", mr, "")
              and mel.connect_material_expressions(ab, "", mg, "")
              and mel.connect_material_expressions(mr, "", mx, "A")
              and mel.connect_material_expressions(mg, "", mx, "B")
              and mel.connect_material_expressions(mx, "", s2, "")
              and mel.connect_material_expressions(s2, "", m2, "")
              and mel.connect_material_expressions(m2, "", sat, "")
              and mel.connect_material_expressions(hole, "", lp, "A")
              and mel.connect_material_expressions(bar, "", lp, "B")
              and mel.connect_material_expressions(sat, "", lp, "Alpha"))
        if not ok:
            raise RuntimeError("a pin did not connect")
        mel.connect_material_property(lp, "", MP.MP_BASE_COLOR)
    except Exception as e:  # noqa: BLE001
        log(f"  note: grate pattern not built, flat steel ({e})")
        mel.delete_all_material_expressions(m)
        c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
        c.set_editor_property("constant", unreal.LinearColor(0.02, 0.021, 0.023, 1.0))
        mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 200)
    r.set_editor_property("r", 0.5)
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mt = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 300)
    mt.set_editor_property("r", 0.7)
    mel.connect_material_property(mt, "", MP.MP_METALLIC)
    mel.recompile_material(m)
    return m


# ------------------------------------------------------------------ car meshes (GeometryScript, from bay_cars_detail)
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


def gtransform(loc, roll=0.0, yaw=0.0):
    return unreal.Transform(location=unreal.Vector(loc[0], loc[1], loc[2]),
                            rotation=unreal.Rotator(roll=roll, pitch=0.0, yaw=yaw),
                            scale=unreal.Vector(1.0, 1.0, 1.0))


def extrude(dm, pts, xf, height):
    if (signed_area(pts) < 0) != (WIND < 0):
        pts = pts[::-1]
    GS.append_simple_extrude_polygon(dm, unreal.GeometryScriptPrimitiveOptions(), xf,
                                     [unreal.Vector2D(u, v) for u, v in pts], height, 0, True)


def side(dm, pts, half_w, y_mid=0.0):
    """Side profile (x forward, z up) extruded across the car: y_mid - half_w .. y_mid + half_w."""
    extrude(dm, pts, gtransform((0.0, y_mid - SIDE_DIR * half_w, 0.0), SIDE_ROLL), 2.0 * half_w)


def plan(dm, pts, z0, z1):
    extrude(dm, pts, gtransform((0.0, 0.0, z0)), z1 - z0)


def box(dm, x0, x1, half_w, z0, z1):
    plan(dm, [(x0, -half_w), (x1, -half_w), (x1, half_w), (x0, half_w)], z0, z1)


def calibrate():
    """Which roll stands a side profile upright, which way the extrusion runs, which winding is outward."""
    global SIDE_ROLL, SIDE_DIR, WIND
    tri = [(0.0, 0.0), (40.0, 0.0), (0.0, 30.0)]
    try:
        chosen = None
        for roll in (-90.0, 90.0):
            dm = unreal.DynamicMesh()
            GS.append_simple_extrude_polygon(dm, unreal.GeometryScriptPrimitiveOptions(), gtransform((0, 0, 0), roll),
                                             [unreal.Vector2D(u, v) for u, v in tri], 10.0, 0, True)
            lo, hi = bounds(dm)
            upright = hi[2] > 29.0 and lo[2] > -1.0 and hi[0] > 39.0 and lo[0] > -1.0
            log(f"calibrate: roll {roll:+.0f}: x {lo[0]:.1f}..{hi[0]:.1f}, y {lo[1]:.1f}..{hi[1]:.1f}, "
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
            log(f"calibrate: test volume {vol:.0f} (6000 expected) -> polygons wound "
                f"{'counter-clockwise' if WIND > 0 else 'clockwise'}")
        except Exception as e:  # noqa: BLE001
            log(f"calibrate: volume not read ({e})")
        log(f"calibrate: roll {SIDE_ROLL:+.0f}, extruded along y * {SIDE_DIR:+.0f}")
    except Exception as e:  # noqa: BLE001
        log(f"WARNING: calibrate failed ({e}); keeping roll {SIDE_ROLL:+.0f}, y * {SIDE_DIR:+.0f}")


def arch(cx, wr, ra, z0, n=12):
    a0 = math.asin((z0 - wr) / ra)
    out = []
    for k in range(n + 1):
        a = a0 + (math.pi - 2.0 * a0) * k / n
        out.append((cx + ra * math.cos(a), wr + ra * math.sin(a)))
    return out


def body_profile(k):
    return list(k["top"]) + arch(k["ax"], k["wr"], k["ra"], k["z0"]) + arch(-k["ax"], k["wr"], k["ra"], k["z0"])


def plan_outline(k, g=0.0):
    """Plan outline: tapered, chamfered nose and tail (scaled to the car's width). g grows it outward."""
    h = k["len"] / 2.0 + g
    s = k["bw"] / 90.0
    right = [(-h, -(60.0 * s + g)), (-h + 10.0, -(82.0 * s + g)), (-h + 34.0, -(90.0 * s + g)),
             (h - 40.0, -(90.0 * s + g)), (h - 12.0, -(80.0 * s + g)), (h, -(56.0 * s + g))]
    return right + [(x, -y) for x, y in reversed(right)]


def clip_x(pts, x_min=None, x_max=None):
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
    """Writes the mesh to ASSETS/SM_Traf_<name> (an existing asset from an earlier run is overwritten in place)."""
    path = f"{ASSETS}/SM_Traf_{name}"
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
            log(f"  note: could not overwrite {path}, making it again")
        except Exception as e:  # noqa: BLE001
            log(f"  note: could not overwrite {path} ({e}), making it again")
        unreal.EditorAssetLibrary.delete_asset(path)
    opts = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    opts.set_editor_property("enable_collision", False)
    opts.set_editor_property("enable_recompute_normals", not split)
    opts.set_editor_property("enable_recompute_tangents", True)
    res = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, path, opts)
    mesh = res[0] if isinstance(res, (tuple, list)) else res
    if not isinstance(mesh, unreal.StaticMesh):
        raise RuntimeError(f"mesh {name} not made: {res}")
    return path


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
                                                 gtransform((-d * 5.0, 0.0, 0.0), SIDE_ROLL, yaw),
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
    extrude(dm, pts, gtransform((x_mid - FRONT_D * half_len, 0.0, 0.0), SIDE_ROLL, FRONT_YAW), 2.0 * half_len)


def boolean(a, b, op):
    bo = unreal.GeometryScriptMeshBooleanOptions()
    bo.set_editor_property("fill_holes", True)
    bo.set_editor_property("simplify_output", True)
    bo.set_editor_property("simplify_planar_tolerance", 0.01)
    ident = gtransform((0.0, 0.0, 0.0))
    unreal.GeometryScript_MeshBooleans.apply_mesh_boolean(a, ident, b, ident, op, bo)


def body_front_poly(k):
    """Front view of the lower body: sill chamfer, straight flanks, then the shoulder tucking in towards the top."""
    bw, z0 = k["bw"], k["z0"]
    top = max(z for _, z in k["top"])
    right = [(bw - 9.0, z0 - 1.0), (bw, z0 + 13.0), (bw, top - 22.0), (bw - 5.0, top - 12.0), (bw - 15.0, top + 0.5)]
    return right + [(-y, z) for y, z in reversed(right)]


def cabin_front(k, add=0.0):
    """Front view of the glasshouse: narrower than the body and tucked in towards the roof (about 16 cm each side)."""
    gw = k["gw"] + add
    zb = min(p[1] for p in k["glass"]) - 2.0
    zg = max(p[1] for p in k["glass"])
    zt = max(p[1] for p in k["roof"]) + 2.0
    wt = gw - 16.0 * (zt - zb) / (zg - zb)
    return [(-gw, zb), (gw, zb), (wt, zt), (-wt, zt)]


def cabin_plan(k, add=0.0):
    """Plan view of the glasshouse: narrower at the windscreen and the rear window, widest between the doors."""
    gw = k["gw"] + add
    xs = [p[0] for p in k["glass"]]
    x0, x1 = min(xs) - 4.0, max(xs) + 4.0
    ln = x1 - x0
    right = [(x0, -0.74 * gw), (x0 + 0.16 * ln, -gw), (x1 - 0.22 * ln, -gw), (x1, -0.76 * gw)]
    return right + [(x, -y) for x, y in reversed(right)]


def cabin_piece(k, prof, add):
    """Glass or roof piece: its side profile (raked A and C pillars) cut by the cabin's plan and front views."""
    gw = k["gw"] + add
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
    if not (hi[1] > gw * 0.6 and hi[1] < gw + 1.0 and hi[2] > max(zs) - 2.0 and hi[0] - lo[0] > (max(xs) - min(xs)) * 0.6):
        raise RuntimeError(f"cabin piece cut gave {bounds_text(a)}")
    return a


def body_core(k, kind):
    """Lower body: side profile cut by the plan outline (chamfered, tapered nose and tail) and by the front view
    (sill chamfer, tucked shoulders)."""
    half, bw = k["len"] / 2.0, k["bw"]
    prof = body_profile(k)
    top = max(z for _, z in prof)
    dm = None
    try:
        a = unreal.DynamicMesh()
        side(a, prof, bw + 12.0)
        b = unreal.DynamicMesh()
        plan(b, plan_outline(k), -20.0, top + 40.0)
        boolean(a, b, unreal.GeometryScriptBooleanOperation.INTERSECTION)
        lo, hi = bounds(a)
        ok = (abs(hi[1] - bw) < 1.0 and abs(lo[1] + bw) < 1.0 and abs(hi[0] - half) < 1.0
              and abs(lo[0] + half) < 1.0 and abs(hi[2] - top) < 1.0 and abs(lo[2] - k["z0"]) < 1.0)
        if ok:
            dm = a
            log(f"  body {kind}: side profile cut by the plan outline")
        else:
            log(f"  note: body {kind}: the plan cut gave {bounds_text(a)}, not used")
    except Exception as e:  # noqa: BLE001
        log(f"  note: body {kind}: plan cut failed ({e})")
    if dm is None:
        dm = unreal.DynamicMesh()
        side(dm, prof, bw)
        log(f"  body {kind}: plain side extrusion (square corners in plan)")
    elif FRONT_OK:
        try:
            f = unreal.DynamicMesh()
            front(f, body_front_poly(k), half + 20.0)
            boolean(dm, f, unreal.GeometryScriptBooleanOperation.INTERSECTION)
            lo, hi = bounds(dm)
            if abs(hi[1] - bw) < 1.5 and abs(lo[1] + bw) < 1.5 and abs(hi[2] - top) < 1.5 and abs(hi[0] - half) < 1.0:
                log(f"  body {kind}: shoulders and sills cut by the front view")
            else:
                log(f"  note: body {kind}: front cut gave {bounds_text(dm)}; rebuilt without it")
                return body_core_plain(k, kind, prof, top, half, bw)
        except Exception as e:  # noqa: BLE001
            log(f"  note: body {kind}: front cut failed ({e}); rebuilt without it")
            return body_core_plain(k, kind, prof, top, half, bw)
    return dm


def body_core_plain(k, kind, prof, top, half, bw):
    """The plan-cut body only (used when the front-view cut misbehaves)."""
    dm = unreal.DynamicMesh()
    side(dm, prof, bw + 12.0)
    b = unreal.DynamicMesh()
    plan(b, plan_outline(k), -20.0, top + 40.0)
    boolean(dm, b, unreal.GeometryScriptBooleanOperation.INTERSECTION)
    return dm


def build_body_mesh(kind):
    """Body mesh = lower body (beltline, wheel-arch cutouts, tucked shoulders) + roof panel on the glasshouse."""
    k = KINDS[kind]
    half, bw = k["len"] / 2.0, k["bw"]
    dm = body_core(k, kind)
    roof_top = max(z for _, z in k["roof"])
    done = False
    try:
        roof = cabin_piece(k, k["roof"], 0.6)
        boolean(dm, roof, unreal.GeometryScriptBooleanOperation.UNION)
        lo, hi = bounds(dm)
        if abs(hi[2] - roof_top) < 1.5 and abs(hi[1] - bw) < 1.5:
            done = True
            log(f"  body {kind}: roof panel joined (cut to the glasshouse shape)")
        else:
            log(f"  note: body {kind}: roof union gave {bounds_text(dm)}, using the plain roof")
    except Exception as e:  # noqa: BLE001
        log(f"  note: body {kind}: roof piece failed ({e}), using the plain roof")
    if not done:
        dm = body_core(k, kind)
        side(dm, k["roof"], k["gw"] + 0.6)
    return save_mesh(dm, f"Body_{kind}", f"x {-half:.0f}..{half:.0f}, y {-bw:.0f}..{bw:.0f}, "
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
        side(dm, k["glass"], k["gw"])
    xs, zs = [p[0] for p in k["glass"]], [p[1] for p in k["glass"]]
    return save_mesh(dm, f"Glass_{kind}", f"x {min(xs):.0f}..{max(xs):.0f}, y {-k['gw']:.0f}..{k['gw']:.0f}, "
                                          f"z {min(zs):.0f}..{max(zs):.0f}")


def arch_lip(dm, k):
    """A black flare round every wheel arch, 4 cm wide and 1.3 cm proud of the body side."""
    wr, ra, z0, ax, bw = k["wr"], k["ra"], k["z0"], k["ax"], k["bw"]
    a0 = math.asin((z0 - wr) / ra)
    n = 12
    angs = [a0 + (math.pi - 2.0 * a0) * i / n for i in range(n + 1)]
    for cx in (-ax, ax):
        outer = [(cx + (ra + 4.0) * math.cos(a), wr + (ra + 4.0) * math.sin(a)) for a in angs]
        inner = [(cx + ra * math.cos(a), wr + ra * math.sin(a)) for a in reversed(angs)]
        for s in (-1.0, 1.0):
            side(dm, outer + inner, 1.15, s * (bw + 0.15))


def build_trim_mesh(kind):
    """Black trim: arch liners and flares, sill strips, front and rear bumper bands, a grille, the door mirrors."""
    k = KINDS[kind]
    half, bw, ax = k["len"] / 2.0, k["bw"], k["ax"]
    wr, ra, z0 = k["wr"], k["ra"], k["z0"]
    dm = unreal.DynamicMesh()
    xa = ax + ra + 2.0
    box(dm, -(ax + ra + 3.0), ax + ra + 3.0, bw - 2.0, z0 - 6.0, wr + ra + 3.0)
    arch_lip(dm, k)
    lo_z, hi_z = z0 - 2.0, z0 + 11.0
    xs = ax - ra - 2.0
    for s in (-1.0, 1.0):
        y0, y1 = sorted((s * (bw - 6.0), s * (bw + 1.0)))
        plan(dm, [(-xs, y0), (xs, y0), (xs, y1), (-xs, y1)], lo_z, hi_z)
    grown = plan_outline(k, 1.0)
    g0, g1 = k["grille"]
    bump = max(hi_z + 2.0, min(z0 + 22.0, g0 + 2.0))        # lower bumper band, under the grille
    plan(dm, clip_x(grown, x_min=xa), lo_z, bump)
    plan(dm, clip_x(grown, x_max=-xa), lo_z, z0 + 22.0)
    box(dm, half - 4.0, half + 0.8, k["gh"], g0, g1)
    mx, mz = k["mir"]
    for s in (-1.0, 1.0):
        y0, y1 = sorted((s * (bw - 5.0), s * (bw + 11.0)))
        plan(dm, [(mx - 8.0, y0), (mx + 8.0, y0), (mx + 8.0, y1), (mx - 8.0, y1)], mz - 1.0, mz + 9.0)
    return save_mesh(dm, f"Trim_{kind}", f"x {-half - 1:.0f}..{half + 1:.0f}, y {-bw - 11:.0f}..{bw + 11:.0f}, "
                                         f"z {z0 - 6:.0f}..{wr + ra + 7:.0f}")


def ngon(r, n):
    return [(r * math.cos(2.0 * math.pi * i / n), r * math.sin(2.0 * math.pi * i / n)) for i in range(n)]


def build_tyre_mesh(wheel):
    """Ring tyre (annulus), axle along y: outer diameter 100, hole `share` of that, 100 wide; scaled per instance."""
    share = WHEELS[wheel][0]
    dm = unreal.DynamicMesh()
    n, ro, ri = 24, 50.0, 50.0 * share
    for i in range(n):
        a0, a1 = 2.0 * math.pi * i / n, 2.0 * math.pi * (i + 1) / n
        side(dm, [(ri * math.cos(a0), ri * math.sin(a0)), (ro * math.cos(a0), ro * math.sin(a0)),
                  (ro * math.cos(a1), ro * math.sin(a1)), (ri * math.cos(a1), ri * math.sin(a1))], 50.0)
    return save_mesh(dm, f"Tyre_{wheel}", "x -50..50, y -50..50, z -50..50")


def build_rim_mesh(wheel):
    """Rim inside the tyre's hole: a recessed dish, spokes, hub. The luxury rim has ten slim spokes."""
    share, spokes, half_w = WHEELS[wheel][0], WHEELS[wheel][1], WHEELS[wheel][2]
    dm = unreal.DynamicMesh()
    r = 50.0 * share + 1.5
    side(dm, ngon(r, 24), 30.0)
    for i in range(spokes):
        a = math.pi / 2.0 + 2.0 * math.pi * i / spokes
        ux, uz = math.cos(a), math.sin(a)
        px, pz = -uz, ux
        side(dm, [(ux * 4.0 - px * (half_w + 1.5), uz * 4.0 - pz * (half_w + 1.5)),
                  (ux * r - px * half_w, uz * r - pz * half_w),
                  (ux * r + px * half_w, uz * r + pz * half_w),
                  (ux * 4.0 + px * (half_w + 1.5), uz * 4.0 + pz * (half_w + 1.5))], 42.0)
    side(dm, ngon(9.0, 12), 45.0)
    return save_mesh(dm, f"Rim_{wheel}", f"x {-r:.1f}..{r:.1f}, y -45..45, z {-r:.1f}..{r:.1f}")


# ------------------------------------------------------------------ tree + lamp meshes (from bay_trees_detail)
FLIP = True
BARK = (0.070, 0.058, 0.047)
LEAVES = {"deep": (0.065, 0.165, 0.040), "mid": (0.110, 0.240, 0.050), "light": (0.170, 0.310, 0.070),
          "hi": (0.300, 0.400, 0.090)}


def build_mesh(name, verts, tris, centre_of):
    """A static mesh asset ASSETS/SM_Traf_<name> from raw triangles; every triangle is turned to face away from
    centre_of(its centroid). Vertices shared between triangles shade smooth."""
    path = f"{ASSETS}/SM_Traf_{name}"
    sm = unreal.load_asset(path) or tools.create_asset(f"SM_Traf_{name}", ASSETS, unreal.StaticMesh, None)
    if sm is None:
        raise RuntimeError(f"could not create mesh {path}")
    d = unreal.StaticMesh.create_static_mesh_description(sm)
    d.reserve_new_vertices(len(verts))
    d.reserve_new_vertex_instances(len(verts))
    d.reserve_new_triangles(len(tris))
    vi = []
    for (x, y, z) in verts:
        vid = d.create_vertex()
        d.set_vertex_position(vid, unreal.Vector(x, y, z))
        ins = d.create_vertex_instance(vid)
        d.set_vertex_instance_uv(ins, unreal.Vector2D(0.0, 0.0), 0)
        vi.append(ins)
    pg = d.create_polygon_group()
    d.set_polygon_group_material_slot_name(pg, "m")
    for a, b, c in tris:
        pa, pb, pc = verts[a], verts[b], verts[c]
        u = (pb[0] - pa[0], pb[1] - pa[1], pb[2] - pa[2])
        v = (pc[0] - pa[0], pc[1] - pa[1], pc[2] - pa[2])
        nrm = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        cen = ((pa[0] + pb[0] + pc[0]) / 3.0, (pa[1] + pb[1] + pc[1]) / 3.0, (pa[2] + pb[2] + pc[2]) / 3.0)
        o = centre_of(cen)
        if nrm[0] * (cen[0] - o[0]) + nrm[1] * (cen[1] - o[1]) + nrm[2] * (cen[2] - o[2]) < 0.0:
            b, c = c, b
        d.create_triangle(pg, [vi[a], vi[c], vi[b]] if FLIP else [vi[a], vi[b], vi[c]])
    sm.build_from_static_mesh_descriptions([d], False, False)
    # one material slot per section/group (stand-in material: the components carry the real ones as
    # overrides). Without slots Map Check warns 'More overridden materials' on every actor using the mesh.
    _gc = d.get_polygon_group_count() if hasattr(d, "get_polygon_group_count") else 0
    for _ in range(max(sm.get_num_sections(0), _gc) - len(sm.static_materials)):
        sm.add_material(unreal.load_asset("/Engine/EngineMaterials/DefaultMaterial"))
    return sm


def taper_mesh_data(rings, sides):
    """A z-up round bar: rings [(z, radius)] bottom to top, smooth sides, flat top cap."""
    verts, tris = [], []
    for (z, r) in rings:
        for j in range(sides):
            a = 2.0 * math.pi * j / sides
            verts.append((r * math.cos(a), r * math.sin(a), z))
    for i in range(len(rings) - 1):
        for j in range(sides):
            a, b = i * sides + j, i * sides + (j + 1) % sides
            c, e = a + sides, b + sides
            tris.append((a, b, e))
            tris.append((a, e, c))
    zt, rt = rings[-1]
    base = len(verts)
    verts.append((0.0, 0.0, zt + 0.02 * rt))
    for j in range(sides):
        a = 2.0 * math.pi * j / sides
        verts.append((rt * math.cos(a), rt * math.sin(a), zt))
    for j in range(sides):
        tris.append((base, base + 1 + j, base + 1 + (j + 1) % sides))
    return verts, tris


def blob_mesh_data(seed):
    """A faceted, lumpy ball about 50 cm in radius (icosahedron split once, corners pushed in or out)."""
    r_ = random.Random(seed)
    t = (1.0 + math.sqrt(5.0)) / 2.0
    pts = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t),
           (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
    faces = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2),
             (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5),
             (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]

    def unit(p):
        n = math.sqrt(p[0] * p[0] + p[1] * p[1] + p[2] * p[2])
        return (p[0] / n, p[1] / n, p[2] / n)

    pts = [unit(p) for p in pts]
    cache = {}

    def mid(a, b):
        k = (min(a, b), max(a, b))
        if k not in cache:
            pts.append(unit(((pts[a][0] + pts[b][0]) / 2, (pts[a][1] + pts[b][1]) / 2, (pts[a][2] + pts[b][2]) / 2)))
            cache[k] = len(pts) - 1
        return cache[k]

    small = []
    for a, b, c in faces:
        ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
        small += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
    lumpy = []
    for p in pts:
        k = 50.0 * r_.uniform(0.66, 1.10)
        lumpy.append((p[0] * k, p[1] * k, p[2] * k))
    verts, tris = [], []
    for a, b, c in small:
        n = len(verts)
        verts += [lumpy[a], lumpy[b], lumpy[c]]
        tris.append((n, n + 1, n + 2))
    return verts, tris


# ------------------------------------------------------------------ street trees
# Copied from street_life.py (job 19), itself a port of the park job's tree builder: root flare, a forked leaning
# trunk, scaffold limbs with sub-limbs and twigs, and leaf-card clusters (masked sprig texture), all instanced.
# Nothing is imported across jobs. Changes: street-tree proportions (6-9 m, clear trunk about 2.5 m), assets in
# /Game/City/Traffic, textures written to SourceArt/Traffic.
_pos = [0]
FLIP = True      # triangle winding of the generated meshes
REGEN = bool(os.environ.get("TRAFX_REGEN"))
PROJECT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
SRC = os.path.join(PROJECT, "SourceArt", "Traffic")
TEXD = ASSETS + "/Textures"
SP_PLANE = dict(H=(600, 900), crown=0.36, rz=0.28, fork_abs=250.0, scaf=(4, 5), n=95, bark="bark_dark")
SP_COL = dict(H=(720, 900), crown=0.22, rz=0.34, fork_abs=250.0, scaf=(4, 5), n=80, bark="bark_dark")


def _png_buf(path, w, h, buf):
    raw = b"".join(b"\x00" + bytes(buf[y * w * 4:(y + 1) * w * 4]) for y in range(h))

    def chunk(t, d):
        c = struct.pack(">I", len(d)) + t + d
        return c + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    data = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)


class Img:
    """w x h RGBA8 image, wraps at the edges (so every texture tiles)."""
    def __init__(self, w, h, fill=(0, 0, 0)):
        self.w, self.h = w, h
        self.b = bytearray(w * h * 4)
        n = w * h
        self.b[0::4] = bytes([fill[0]]) * n
        self.b[1::4] = bytes([fill[1]]) * n
        self.b[2::4] = bytes([fill[2]]) * n
        self.b[3::4] = b"\xff" * n

    def put(self, x, y, r, g, b):
        i = ((y % self.h) * self.w + (x % self.w)) * 4
        bb = self.b
        bb[i] = 0 if r < 0 else (255 if r > 255 else int(r))
        bb[i + 1] = 0 if g < 0 else (255 if g > 255 else int(g))
        bb[i + 2] = 0 if b < 0 else (255 if b > 255 else int(b))

    def blend(self, x, y, r, g, b, a):
        i = ((y % self.h) * self.w + (x % self.w)) * 4
        bb = self.b
        bb[i] = int(bb[i] * (1 - a) + r * a)
        bb[i + 1] = int(bb[i + 1] * (1 - a) + g * a)
        bb[i + 2] = int(bb[i + 2] * (1 - a) + b * a)

    def get(self, x, y):
        i = ((y % self.h) * self.w + (x % self.w)) * 4
        return self.b[i], self.b[i + 1], self.b[i + 2]

    def save(self, path):
        _png_buf(path, self.w, self.h, self.b)


class TNoise:
    """Tileable value noise: cx x cy random cells over the unit square."""
    def __init__(self, rng, cx, cy):
        self.cx, self.cy = cx, cy
        self.g = [[rng.random() for _ in range(cx)] for _ in range(cy)]

    def at(self, u, v):
        fx, fy = (u % 1.0) * self.cx, (v % 1.0) * self.cy
        x0, y0 = int(fx), int(fy)
        tx, ty = fx - x0, fy - y0
        tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
        x1, y1 = (x0 + 1) % self.cx, (y0 + 1) % self.cy
        g = self.g
        return (g[y0][x0] * (1 - tx) + g[y0][x1] * tx) * (1 - ty) + (g[y1][x0] * (1 - tx) + g[y1][x1] * tx) * ty


def _need(path):
    return REGEN or not os.path.exists(path)


def gen_bark(path, seed=76, S=256):
    """Grey-brown bark with long vertical furrows, tiles; the trunk meshes carry the UVs. Ridges are a cool grey,
    furrows a darker brown-grey, with a little lichen-grey on some ridges."""
    if not _need(path):
        return
    rng = random.Random(seed)
    fur = TNoise(rng, 22, 3)
    det = TNoise(rng, 70, 9)
    pl = TNoise(rng, 7, 2)
    im = Img(S, S)
    for y in range(S):
        for x in range(S):
            u, v = x / float(S), y / float(S)
            r = 1.0 - abs(2.0 * fur.at(u, v) - 1.0)
            val = 0.30 + 0.70 * r ** 1.6
            d = 0.8 + 0.4 * det.at(u, v)
            p = 0.9 + 0.2 * pl.at(u, v)
            k = val * d * p * (0.92 + 0.16 * rng.random())
            w = r ** 2                                  # 1 on the ridges, 0 in the furrows
            li = max(0.0, pl.at(u + 0.31, v + 0.17) - 0.6) * 2.0 * w
            im.put(x, y, (84 + 18 * w + 20 * li) * k, (78 + 20 * w + 22 * li) * k, (70 + 24 * w + 18 * li) * k)
    im.save(path)


def gen_leaf(path_col, path_mask, seed=77, S=512):
    """One leaf sprig on a card: a curved main stem with leaf pairs, two side stems, a few extra leaves. Colour has
    per-leaf variation and a lighter midrib; the mask is white on leaves and stems, soft at the edges. Background
    colour is the mean leaf green so mip levels do not get dark fringes."""
    if not (_need(path_col) or _need(path_mask)):
        return
    rng = random.Random(seed)
    col = Img(S, S, (54, 84, 30))
    msk = Img(S, S, (0, 0, 0))

    def leaf(cx, cy, ang, ln, shade):
        wd = ln * rng.uniform(0.42, 0.5)
        ca, sa = math.cos(ang), math.sin(ang)
        base = (rng.uniform(40, 62), rng.uniform(70, 104), rng.uniform(22, 38))
        rad = int(ln * 0.62) + 3
        for py in range(int(cy) - rad, int(cy) + rad + 1):
            for px in range(int(cx) - rad, int(cx) + rad + 1):
                dx, dy = px - cx, py - cy
                u = dx * ca + dy * sa              # along the leaf, 0 at the stem end
                v = -dx * sa + dy * ca
                if u < -1.0 or u > ln + 1.0:
                    continue
                t = max(0.0, min(1.0, u / ln))
                hw = 0.5 * wd * math.sin(math.pi * t) ** 0.8
                cov = max(0.0, min(1.0, (hw - abs(v)) / 1.4 + 0.5))
                if cov <= 0.0:
                    continue
                side = 0.9 + 0.2 * (v / (hw + 1.0)) * 0.5
                k = shade * side * (1.0 + 0.5 * (1.0 if abs(v) < 1.4 else 0.0) * 0.5)
                rr, gg, bb = base[0] * k, base[1] * k, base[2] * k
                if abs(v) < 1.4:
                    rr, gg, bb = rr * 1.5 + 14, gg * 1.35 + 14, bb * 1.3 + 8
                i = ((py % S) * S + (px % S)) * 4
                old = msk.b[i]
                a = cov
                col.blend(px, py, rr, gg, bb, a)
                if cov * 255 > old:
                    msk.b[i] = msk.b[i + 1] = msk.b[i + 2] = int(cov * 255)

    def stem(x0, y0, x1, y1, w):
        n = int(math.hypot(x1 - x0, y1 - y0))
        for s in range(n + 1):
            t = s / float(max(1, n))
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            for ox in range(-w, w + 1):
                for oy in range(-w, w + 1):
                    if ox * ox + oy * oy <= w * w:
                        col.put(int(x) + ox, int(y) + oy, 70, 56, 40)
                        i = (((int(y) + oy) % S) * S + ((int(x) + ox) % S)) * 4
                        msk.b[i] = msk.b[i + 1] = msk.b[i + 2] = 255

    def sprig(x0, y0, ang0, length, pairs, bend):
        x, y, a = x0, y0, ang0
        step = length / float(pairs)
        for k in range(pairs):
            nx, ny = x + math.cos(a) * step, y + math.sin(a) * step
            stem(x, y, nx, ny, 1)
            sz = 66 * (1.0 - 0.28 * k / float(pairs)) * rng.uniform(0.9, 1.15)
            for sgn in (-1, 1):
                leaf(nx, ny, a + sgn * rng.uniform(0.75, 1.1), sz, rng.uniform(0.85, 1.15))
            x, y, a = nx, ny, a + bend
        leaf(x, y, a, 70, rng.uniform(0.9, 1.15))

    sprig(S * 0.5, S * 0.96, -math.pi / 2 + 0.05, S * 0.80, 9, 0.035)
    sprig(S * 0.5 + 6, S * 0.60, -math.pi / 2 - 0.65, S * 0.36, 5, 0.06)
    sprig(S * 0.5 - 4, S * 0.44, -math.pi / 2 + 0.7, S * 0.34, 5, -0.06)
    for _ in range(14):
        leaf(rng.uniform(S * 0.12, S * 0.88), rng.uniform(S * 0.12, S * 0.9), rng.uniform(0, 2 * math.pi),
             rng.uniform(46, 66), rng.uniform(0.75, 1.05))
    col.save(path_col)
    msk.save(path_mask)


def node(m, cls, props=None, **ins):
    _pos[0] += 1
    e = mel.create_material_expression(m, cls, -1400 + (_pos[0] % 12) * 130, (_pos[0] // 12) * 130)
    for k, v in (props or {}).items():
        e.set_editor_property(k, v)
    for pin, v in ins.items():
        p_ = "" if pin in ("Input", "VectorInput") else pin
        if isinstance(v, (int, float)):
            c = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -1500, _pos[0] * 20)
            c.set_editor_property("r", float(v))
            mel.connect_material_expressions(c, "", e, p_)
        elif isinstance(v, tuple):
            mel.connect_material_expressions(v[0], v[1], e, p_)
        else:
            mel.connect_material_expressions(v, "", e, p_)
    return e


def cmask(m, src, ch):
    return node(m, unreal.MaterialExpressionComponentMask, {k: (k == ch) for k in "rgba"}, Input=src)


def vparam(m, name, r, g, b):
    e = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -1500, _pos[0] * 20)
    e.set_editor_property("parameter_name", name)
    e.set_editor_property("default_value", unreal.LinearColor(r, g, b, 1.0))
    _pos[0] += 1
    return e


def sparam(m, name, v):
    e = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -1500, _pos[0] * 20)
    e.set_editor_property("parameter_name", name)
    e.set_editor_property("default_value", float(v))
    _pos[0] += 1
    return e


def new_material(name):
    m = unreal.load_asset("%s/%s" % (ASSETS, name)) or tools.create_asset(name, ASSETS, unreal.Material,
                                                                          unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError("could not create material %s/%s" % (ASSETS, name))
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        L.append("%s: used_with_instanced_static_meshes not set (%s)" % (name, e))
    return m


def new_mic(name, parent, scalars=None, vectors=None, textures=None):
    mi = unreal.load_asset("%s/%s" % (ASSETS, name)) or tools.create_asset(
        name, ASSETS, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    if mi is None:
        raise RuntimeError("could not create material instance %s" % name)
    mi.set_editor_property("parent", parent)
    for k, v in (scalars or {}).items():
        mel.set_material_instance_scalar_parameter_value(mi, k, v)
    for k, v in (vectors or {}).items():
        mel.set_material_instance_vector_parameter_value(mi, k, unreal.LinearColor(v[0], v[1], v[2], 1.0))
    for k, v in (textures or {}).items():
        mel.set_material_instance_texture_parameter_value(mi, k, v)
    mel.update_material_instance(mi)
    return mi


def _const(m, v):
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -500, 300 + _pos[0] * 10)
    _pos[0] += 1
    c.set_editor_property("r", float(v))
    return c


def build_bark_material(tex, name="M_Traf_Bark"):
    m = new_material(name)
    props = {}
    try:
        props = {"u_tiling": 2.0, "v_tiling": 1.0}
        uvs = node(m, unreal.MaterialExpressionTextureCoordinate, props)
    except Exception as e:  # noqa: BLE001
        L.append("bark tiling not set (%s)" % e)
        uvs = node(m, unreal.MaterialExpressionTextureCoordinate)
    t = node(m, unreal.MaterialExpressionTextureSample, {"texture": tex}, UVs=uvs)
    mel.connect_material_property(node(m, unreal.MaterialExpressionMultiply, A=(t, "RGB"),
                                       B=vparam(m, "Tint", 1.0, 1.0, 1.0)), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(sparam(m, "Rough", 0.92), "", MP.MP_ROUGHNESS)
    mel.recompile_material(m)
    return m


def build_leaf_material(tcol, tmask, name="M_Traf_Leaf", flat=False):
    m = new_material(name)
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
    m.set_editor_property("two_sided", True)
    uvs = node(m, unreal.MaterialExpressionTextureCoordinate)
    tc = node(m, unreal.MaterialExpressionTextureSample, {"texture": tcol}, UVs=uvs)
    tm = node(m, unreal.MaterialExpressionTextureSample, {"texture": tmask}, UVs=uvs)
    tint = None
    bright = None
    try:
        rnd = node(m, unreal.MaterialExpressionPerInstanceRandom)
        tint = node(m, unreal.MaterialExpressionLinearInterpolate, A=vparam(m, "TintA", 1.0, 1.0, 1.0),
                    B=vparam(m, "TintB", 1.1, 1.1, 0.8), Alpha=rnd)
        fr = node(m, unreal.MaterialExpressionFrac, Input=node(m, unreal.MaterialExpressionMultiply, A=rnd, B=13.7))
        bright = node(m, unreal.MaterialExpressionAdd, A=0.86, B=node(m, unreal.MaterialExpressionMultiply, A=fr, B=0.24))
    except Exception as e:  # noqa: BLE001
        L.append("leaf per-instance variation not built (%s)" % e)
        tint = vparam(m, "TintA", 1.0, 1.0, 1.0)
    if flat:    # blossom: the tint is the colour, the sprig texture only shades it
        shade = node(m, unreal.MaterialExpressionAdd, A=0.55, B=node(m, unreal.MaterialExpressionMultiply, A=(tc, "G"), B=3.0))
        base = node(m, unreal.MaterialExpressionMultiply, A=shade, B=tint)
    else:
        base = node(m, unreal.MaterialExpressionMultiply, A=(tc, "RGB"), B=tint)
    if bright is not None:
        base = node(m, unreal.MaterialExpressionMultiply, A=base, B=bright)
    mel.connect_material_property(base, "", MP.MP_BASE_COLOR)
    mel.connect_material_property(tm, "R", MP.MP_OPACITY_MASK)
    mel.connect_material_property(_const(m, 0.72), "", MP.MP_ROUGHNESS)
    try:
        m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
        # weak transmission: a strong subsurface colour makes backlit leaves glow lime under the warm lights
        mel.connect_material_property(node(m, unreal.MaterialExpressionMultiply, A=base, B=0.3), "",
                                      MP.MP_SUBSURFACE_COLOR)
    except Exception as e:  # noqa: BLE001
        L.append("two-sided foliage shading not set, default lit used (%s)" % e)
    mel.recompile_material(m)
    return m


def build_mesh_uv(name, verts, uvs, tris, centre_of):
    """A static mesh asset ASSETS/name from raw triangles (recipe of build_mesh in bay_trees_detail.py, plus UVs).
    Every triangle is turned to face away from centre_of(its centroid), so the caller need not care about winding."""
    sm = unreal.load_asset("%s/%s" % (ASSETS, name)) or tools.create_asset(name, ASSETS, unreal.StaticMesh, None)
    if sm is None:
        raise RuntimeError("could not create mesh %s/%s" % (ASSETS, name))
    d = unreal.StaticMesh.create_static_mesh_description(sm)
    d.reserve_new_vertices(len(verts))
    d.reserve_new_vertex_instances(len(verts))
    d.reserve_new_triangles(len(tris))
    vi = []
    for (x, y, z), (u, v) in zip(verts, uvs):
        vid = d.create_vertex()
        d.set_vertex_position(vid, unreal.Vector(x, y, z))
        ins = d.create_vertex_instance(vid)
        d.set_vertex_instance_uv(ins, unreal.Vector2D(u, v), 0)
        vi.append(ins)
    pg = d.create_polygon_group()
    d.set_polygon_group_material_slot_name(pg, "m")
    for a, b, c in tris:
        pa, pb, pc = verts[a], verts[b], verts[c]
        u = (pb[0] - pa[0], pb[1] - pa[1], pb[2] - pa[2])
        v = (pc[0] - pa[0], pc[1] - pa[1], pc[2] - pa[2])
        nrm = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        cen = ((pa[0] + pb[0] + pc[0]) / 3.0, (pa[1] + pb[1] + pc[1]) / 3.0, (pa[2] + pb[2] + pc[2]) / 3.0)
        o = centre_of(cen)
        if nrm[0] * (cen[0] - o[0]) + nrm[1] * (cen[1] - o[1]) + nrm[2] * (cen[2] - o[2]) < 0.0:
            b, c = c, b
        d.create_triangle(pg, [vi[a], vi[c], vi[b]] if FLIP else [vi[a], vi[b], vi[c]])
    sm.build_from_static_mesh_descriptions([d], False, False)
    # one material slot per section/group (stand-in material: the components carry the real ones as
    # overrides). Without slots Map Check warns 'More overridden materials' on every actor using the mesh.
    _gc = d.get_polygon_group_count() if hasattr(d, "get_polygon_group_count") else 0
    for _ in range(max(sm.get_num_sections(0), _gc) - len(sm.static_materials)):
        sm.add_material(unreal.load_asset("/Engine/EngineMaterials/DefaultMaterial"))
    return sm


def taper_data(rings, sides, vrep=1.0):
    """A z-up round bar; rings [(z, radius)] bottom to top, smooth sides, seam vertices doubled for UVs
    (u round the bar 0..1, v along 0..vrep), flat top cap."""
    verts, uvs, tris = [], [], []
    n = len(rings)
    zlo, zhi = rings[0][0], rings[-1][0]
    for (z, r) in rings:
        for j in range(sides + 1):
            a = 2.0 * math.pi * (j % sides) / sides
            verts.append((r * math.cos(a), r * math.sin(a), z))
            uvs.append((j / float(sides), vrep * (z - zlo) / (zhi - zlo)))
    w = sides + 1
    for i in range(n - 1):
        for j in range(sides):
            a, b = i * w + j, i * w + j + 1
            c, e = a + w, b + w
            tris.append((a, b, e))
            tris.append((a, e, c))
    zt, rt = rings[-1]
    base = len(verts)
    verts.append((0.0, 0.0, zt + 0.02 * rt))
    uvs.append((0.5, vrep))
    for j in range(sides):
        a = 2.0 * math.pi * j / sides
        verts.append((rt * math.cos(a), rt * math.sin(a), zt))
        uvs.append((0.5 + 0.5 * math.cos(a), vrep))
    for j in range(sides):
        tris.append((base, base + 1 + j, base + 1 + (j + 1) % sides))
    return verts, uvs, tris


def leaf_cluster_data(seed, cards=18):
    """A ball of crossed leaf cards about 100 cm across: each card 42 cm, random facing, centres in a shell."""
    r_ = random.Random(seed)
    verts, uvs, tris = [], [], []
    for k in range(cards):
        for _ in range(20):
            d = (r_.gauss(0, 1), r_.gauss(0, 1), r_.gauss(0, 1) * 0.85)
            ln = math.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2)
            if ln > 1e-3:
                break
        rad = 31.0 * r_.uniform(0.18, 1.0) ** 0.7
        c = (d[0] / ln * rad, d[1] / ln * rad, d[2] / ln * rad)
        n = (r_.gauss(0, 1), r_.gauss(0, 1), r_.gauss(0, 1))
        nl = math.sqrt(n[0] ** 2 + n[1] ** 2 + n[2] ** 2) or 1.0
        n = (n[0] / nl, n[1] / nl, n[2] / nl)
        up = (0.0, 0.0, 1.0) if abs(n[2]) < 0.9 else (1.0, 0.0, 0.0)
        t1 = (n[1] * up[2] - n[2] * up[1], n[2] * up[0] - n[0] * up[2], n[0] * up[1] - n[1] * up[0])
        tl = math.sqrt(t1[0] ** 2 + t1[1] ** 2 + t1[2] ** 2) or 1.0
        t1 = (t1[0] / tl, t1[1] / tl, t1[2] / tl)
        t2 = (n[1] * t1[2] - n[2] * t1[1], n[2] * t1[0] - n[0] * t1[2], n[0] * t1[1] - n[1] * t1[0])
        h = 21.0 * r_.uniform(0.92, 1.1)
        corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        quv = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
        rot = r_.randrange(4)
        flip = r_.random() < 0.5
        b0 = len(verts)
        for q, (sx, sy) in enumerate(corners):
            verts.append((c[0] + (t1[0] * sx + t2[0] * sy) * h, c[1] + (t1[1] * sx + t2[1] * sy) * h,
                          c[2] + (t1[2] * sx + t2[2] * sy) * h))
            u, v = quv[(q + rot) % 4]
            uvs.append((1.0 - u if flip else u, v))
        tris.append((b0, b0 + 1, b0 + 2))
        tris.append((b0, b0 + 2, b0 + 3))
    return verts, uvs, tris


def _add(p, v, k=1.0):
    return (p[0] + v[0] * k, p[1] + v[1] * k, p[2] + v[2] * k)


def _lerp(p, q, t):
    return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, p[2] + (q[2] - p[2]) * t)


def chain(bt, key, mesh, pts, r0, rho, mat):
    """Limb pieces through pts, radius shrinking by rho per piece (the mesh tapers by the same ratio), each
    piece run 3 % past its end so the joints close."""
    r = r0
    for i in range(len(pts) - 1):
        p0, p1 = pts[i], pts[i + 1]
        bt.seg(key, p0, _lerp(p0, p1, 1.03), r, mesh, mat)
        r *= rho


def import_png(path, tname):
    t = unreal.AssetImportTask()
    t.filename, t.destination_path, t.destination_name = path, TEXD, tname
    t.automated, t.replace_existing, t.save = True, True, False
    tools.import_asset_tasks([t])
    tex = unreal.load_asset(f"{TEXD}/{tname}")
    if tex is None:
        raise RuntimeError(f"texture import failed: {tname}")
    tex.set_editor_property("srgb", True)
    return tex


def tree_materials(mats):
    """Bark and leaf textures, bark/leaf materials (instances). Leaf tints are natural mid greens, not saturated."""
    gen_bark(os.path.join(SRC, "trafx_bark_v1.png"))
    gen_leaf(os.path.join(SRC, "trafx_leaf_col_v1.png"), os.path.join(SRC, "trafx_leaf_mask_v1.png"))
    t_bark = import_png(os.path.join(SRC, "trafx_bark_v1.png"), "T_Traf_Bark")
    t_leaf = import_png(os.path.join(SRC, "trafx_leaf_col_v1.png"), "T_Traf_LeafColour")
    t_mask = import_png(os.path.join(SRC, "trafx_leaf_mask_v1.png"), "T_Traf_LeafMask")
    bark_master = build_bark_material(t_bark, "M_Traf_BarkTex")
    mats["bark_dark"] = new_mic("MI_Traf_BarkDark", bark_master, {"Rough": 0.95}, {"Tint": (0.52, 0.50, 0.48)})
    leaf_master = build_leaf_material(t_leaf, t_mask, "M_Traf_LeafTex")
    # The sprig texture is a very saturated green; these tints lift red and blue and pull green down: natural mid
    # greens, from slightly cool (s1) to slightly olive (s2, s3). TintA..TintB is the per-instance spread.
    for key, ta, tb in (("s0", (1.40, 0.70, 2.40), (1.52, 0.76, 2.55)), ("s1", (1.25, 0.70, 2.75), (1.36, 0.76, 2.90)),
                        ("s2", (1.62, 0.74, 2.25), (1.74, 0.79, 2.40)), ("s3", (1.55, 0.69, 2.15), (1.66, 0.74, 2.30))):
        mats["leaf_" + key] = new_mic("MI_Traf_Leaf_" + key, leaf_master, None, {"TintA": ta, "TintB": tb})


def make_tree_meshes():
    """Flare, trunk, limb and two leaf-cluster meshes (with UVs) and the lamp pole mesh."""
    out = {"pole": CYL}
    z_axis = lambda c: (0.0, 0.0, c[2])         # noqa: E731
    origin = lambda c: (0.0, 0.0, 0.0)          # noqa: E731
    rho_trunk, rho_limb = 0.80, 0.62
    specs = (
        ("flare", "Flare", lambda: taper_data([(-50.0, 86.0), (-34.0, 62.0), (-8.0, 52.0), (50.0, 50.0)], 12, 1.0), z_axis),
        ("trunk", "Trunk", lambda: taper_data([(-50.0, 50.0), (0.0, 50.0 * (1 + rho_trunk) / 2 * 0.99),
                                               (50.0, 50.0 * rho_trunk)], 12, 2.0), z_axis),
        ("limb", "Limb", lambda: taper_data([(-50.0, 50.0), (0.0, 50.0 * (1 + rho_limb) / 2 * 0.98),
                                             (50.0, 50.0 * rho_limb)], 8, 1.0), z_axis),
        ("leafA", "LeafA", lambda: leaf_cluster_data(11), origin),
        ("leafB", "LeafB", lambda: leaf_cluster_data(29), origin),
    )
    for key, name, data, centre_of in specs:
        verts, uvs, tris = data()
        out[key] = build_mesh_uv("SM_Traf_" + name, verts, uvs, tris, centre_of)
        log(f"mesh SM_Traf_{name}: {len(tris)} triangles")
    out["rho_trunk"], out["rho_limb"] = rho_trunk, rho_limb
    try:
        sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
        sub.add_simple_collisions(out["trunk"], unreal.ScriptingCollisionShapeType.NDOP10_Z)
    except Exception as e:  # noqa: BLE001
        log(f"trunk has no collision ({e})")
    try:      # lamp pole (no UVs needed)
        verts, tris = taper_mesh_data([(-50.0, 50.0), (0.0, 38.0), (50.0, 28.0)], 16)
        out["pole"] = build_mesh("Pole", verts, tris, z_axis)
        log(f"mesh SM_Traf_Pole: {len(tris)} triangles")
    except Exception as e:  # noqa: BLE001
        log(f"mesh SM_Traf_Pole FAILED, engine shape used instead: {e}")
    return out


# ------------------------------------------------------------------ batches of instances
class Batch:
    """Instances queued by part key; each key has one mesh, one material (list) and one shadow flag."""

    def __init__(self):
        self.q = {}

    def add(self, key, mesh, mat, t, shadow=True):
        self.q.setdefault(key, (mesh, mat, [], shadow))[2].append(t)

    def cyl(self, key, x, y, z0, z1, r, mat, mesh=CYL):
        self.add(key, mesh, mat, xform(x, y, (z0 + z1) / 2, 0.0, r / 50, r / 50, (z1 - z0) / 100))

    def box(self, key, x0, x1, y0, y1, z0, z1, mat, yaw=0.0, shadow=True):
        self.add(key, CUBE, mat, xform((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, yaw,
                                       abs(x1 - x0) / 100, abs(y1 - y0) / 100, abs(z1 - z0) / 100), shadow)

    def addk(self, key, sm, mat_list, t, shadow=True):
        self.add(key, sm, mat_list[0], t, shadow)

    def seg(self, key, p0, p1, r, mesh, mat):
        """A z-up, 100 cm tall, 50 cm radius mesh stretched from p0 (its bottom) to p1 (its top)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1e-6:
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self.add(key, mesh, mat, xform((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2,
                                       yaw, r / 50, r / 50, ln / 100, pitch=pitch))

    def beam(self, key, p0, p1, w, h, mat):
        """A cube beam from p0 to p1, w wide and h tall (cross-section), straight in yaw and pitch."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        d = math.hypot(dx, dy)
        ln = math.sqrt(d * d + dz * dz)
        yaw = math.degrees(math.atan2(dy, dx)) if d > 0.01 else 0.0
        pitch = math.degrees(math.atan2(dz, d)) if d > 0.01 else 90.0
        self.add(key, CUBE, mat, xform((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2, yaw,
                                       ln / 100, w / 100, h / 100, pitch=pitch))


def spawn_isms(bt):
    """One actor per part key, labelled trafx_<key>, in folder City/Traffic."""
    so = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    n_inst = 0
    for key in sorted(bt.q):
        mesh, mat, ts, shadow = bt.q[key]
        a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
        a.set_actor_label(PREFIX + key)
        a.set_folder_path(FOLDER)
        root = so.k2_gather_subobject_data_for_instance(a)[0]
        res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                                                 new_class=unreal.InstancedStaticMeshComponent,
                                                                 blueprint_context=None))
        handle = res[0] if isinstance(res, tuple) else res
        comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
        comp.set_static_mesh(unreal.load_asset(mesh) if isinstance(mesh, str) else mesh)
        if mat is not None:
            comp.set_material(0, mat)
        comp.set_editor_property("cast_shadow", bool(shadow))
        a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts the attach
        for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
            if _m is not None:
                unreal.MaterialEditingLibrary.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        comp.set_mobility(unreal.ComponentMobility.STATIC)
        comp.add_instances(list(ts), False, True)
        n_inst += len(ts)
    log(f"spawned {len(bt.q)} instanced actors, {n_inst} instances (folder {FOLDER})")
    return len(bt.q), n_inst


# ------------------------------------------------------------------ street geometry
def make_streets():
    """Every grid street as a dict: ax ('y' avenues run along y, 'x' cross streets along x), c (axis coordinate),
    a0..a1 (extent along the axis), half (half width), faces (free stretches between junction rectangles)."""
    streets = []
    cross_y = [(y0, y1) for (_x0, _x1, y0, y1) in cp.CROSS_STREETS]
    ave_x = [(x0, x1) for (x0, x1, _y0, _y1) in cp.AVENUES]
    for i, (x0, x1, y0, y1) in enumerate(cp.AVENUES):
        streets.append({"name": f"ave{i}", "ax": "y", "c": (x0 + x1) / 2.0, "a0": y0, "a1": y1,
                        "half": (x1 - x0) / 2.0, "faces": faces(y0, y1, cross_y)})
    for i, (x0, x1, y0, y1) in enumerate(cp.CROSS_STREETS):
        streets.append({"name": f"cross{i}", "ax": "x", "c": (y0 + y1) / 2.0, "a0": x0, "a1": x1,
                        "half": (y1 - y0) / 2.0, "faces": faces(x0, x1, ave_x)})
    return streets


def faces(a0, a1, junctions, min_len=3000.0):
    """The free stretches of [a0, a1] between the (j0, j1) junction intervals."""
    out, cur = [], a0
    for j0, j1 in sorted(junctions):
        if j0 > cur:
            out.append((cur, min(j0, a1)))
        cur = max(cur, j1)
    if cur < a1:
        out.append((cur, a1))
    return [(f0, f1) for f0, f1 in out if f1 - f0 >= min_len]


def frame(st):
    """Base point and unit axis vector u of a street; lateral t is measured along r = (-uy, ux)."""
    if st["ax"] == "y":
        return (st["c"], 0.0), (0.0, 1.0)
    return (0.0, st["c"]), (1.0, 0.0)


def world(st, s, t):
    (bx, by), (ux, uy) = frame(st)
    return bx + ux * s - uy * t, by + uy * s + ux * t


def heading(st, sgn):
    """Yaw (deg) of travel along +u (sgn 1) or -u (sgn -1)."""
    _b, (ux, uy) = frame(st)
    return math.degrees(math.atan2(sgn * uy, sgn * ux)) % 360.0


# ------------------------------------------------------------------ lamps
def build_lamp(bt, bx, by, dx, dy, mats, meshes):
    """One lamp: pole at (bx, by), head over the road in direction (dx, dy). Heights above the street G; the pole
    stands on the assumed paver top SIDEWALK_TOP."""
    pole, lens = mats["pole"], mats["lens"]
    top = G + LAMP_TOP
    yaw = math.degrees(math.atan2(dy, dx))
    bt.box("lamp_base", bx - 38, bx + 38, by - 38, by + 38, G - 2.0, SIDEWALK_TOP + 6.0, pole)
    bt.add("lamp_pole", meshes["pole"], pole, xform(bx, by, (G + top) / 2.0, 0.0, 15.0 / 50.0, 15.0 / 50.0,
                                                    (top - G) / 100.0))
    bt.cyl("lamp_collar", bx, by, top - 90.0, top - 68.0, 11.5, pole)
    # curved arm: rises fast then flattens, ending at the head
    pts = []
    for i in range(5):
        s = i / 4.0
        pts.append((bx + dx * LAMP_REACH * s, by + dy * LAMP_REACH * s, top - 40.0 + 74.0 * (1.0 - (1.0 - s) ** 2)))
    for p0, p1 in zip(pts[:-1], pts[1:]):
        bt.beam("lamp_arm", p0, p1, 8.0, 9.0, pole)
    hx, hy, hz = pts[-1][0], pts[-1][1], pts[-1][2]
    bt.add("lamp_housing", CUBE, pole, xform(hx, hy, hz + 6.0, yaw, 1.50, 0.46, 0.14))
    bt.add("lamp_lens", CUBE, lens, xform(hx, hy, hz - 1.5, yaw, 1.30, 0.34, 0.03), False)


# ------------------------------------------------------------------ trees
def build_tree_core(bt, mats, meshes, x, y, g, rng, sp, H, lk):
    """One tree with its foot at (x, y, g): root flare, forked leaning trunk, scaffold limbs with sub-limbs and
    twigs, and leaf clusters on the twigs and through the crown. Returns the number of leaf clusters."""
    R = H * sp["crown"] * rng.uniform(0.92, 1.08)
    Rz = H * sp["rz"]
    zc = g + H - Rz
    az = rng.uniform(0.0, 2.0 * math.pi)
    fork_h = sp["fork_abs"] * rng.uniform(0.92, 1.15)
    lean = fork_h * math.tan(math.radians(rng.uniform(0.8, 3.2)))
    F = (x + math.cos(az) * lean, y + math.sin(az) * lean, g + fork_h)
    cx, cy = F[0], F[1]
    rb = H * 0.0215 * rng.uniform(0.86, 1.14)
    bark = mats[sp["bark"]]
    # root flare and trunk
    kb = sp["bark"]
    bt.seg("tree_flare_" + kb, (x, y, g - 10.0), (x, y, g + 60.0), rb * 0.98, meshes["flare"], bark)
    mid = (x + (F[0] - x) * 0.5 + rng.uniform(-1, 1) * H * 0.008, y + (F[1] - y) * 0.5 + rng.uniform(-1, 1) * H * 0.008,
           g + fork_h * 0.5)
    chain(bt, "tree_trunk_" + kb, meshes["trunk"], [(x, y, g + 55.0), mid, F], rb, meshes["rho_trunk"], bark)
    r_fork = rb * meshes["rho_trunk"] ** 2

    clusters = []           # (x, y, z, scale)

    def clamp_in(p):
        q = ((p[0] - cx) / R, (p[1] - cy) / R, (p[2] - zc) / Rz)
        d = math.sqrt(q[0] * q[0] + q[1] * q[1] + q[2] * q[2])
        if d <= 0.95:
            return p
        f = 0.95 / d
        return (cx + q[0] * f * R, cy + q[1] * f * R, zc + q[2] * f * Rz)

    ns = rng.randint(*sp["scaf"])
    a0 = rng.uniform(0.0, 2.0 * math.pi)
    for i in range(ns):
        a = a0 + 2.0 * math.pi * i / ns + rng.uniform(-0.4, 0.4)
        h = rng.uniform(0.55, 0.9)
        tz = zc + Rz * rng.uniform(0.0, 0.85) * math.sqrt(max(0.05, 1.0 - h * h))
        tip = (cx + math.cos(a) * R * h, cy + math.sin(a) * R * h, tz)
        ln = math.sqrt((tip[0] - F[0]) ** 2 + (tip[1] - F[1]) ** 2 + (tip[2] - F[2]) ** 2)
        p1 = _add(_lerp(F, tip, 0.38), (rng.uniform(-1, 1) * ln * 0.07, rng.uniform(-1, 1) * ln * 0.07, ln * 0.06))
        p2 = _add(_lerp(F, tip, 0.72), (rng.uniform(-1, 1) * ln * 0.06, rng.uniform(-1, 1) * ln * 0.06, ln * 0.02))
        pts = [F, p1, p2, tip]
        rs = max(r_fork * rng.uniform(0.62, 0.78), 3.0)
        chain(bt, "tree_limb_" + kb, meshes["limb"], pts, rs, meshes["rho_limb"], bark)
        clusters.append((tip[0], tip[1], tip[2] + 10.0, rng.uniform(1.0, 1.3)))
        for _s in range(rng.randint(2, 4)):                    # sub-limbs
            t = rng.uniform(0.45, 0.85)
            seg_i = min(2, int(t * 3.0))
            st = _lerp(pts[seg_i], pts[seg_i + 1], t * 3.0 - seg_i)
            out = (st[0] - cx, st[1] - cy, 0.0)
            ol = math.hypot(out[0], out[1]) or 1.0
            rd = (rng.gauss(0, 1), rng.gauss(0, 1), abs(rng.gauss(0, 1)) * 0.7)
            rl = math.sqrt(rd[0] ** 2 + rd[1] ** 2 + rd[2] ** 2) or 1.0
            ln2 = rng.uniform(0.22, 0.4) * R
            d = (out[0] / ol * 0.6 + rd[0] / rl * 0.8, out[1] / ol * 0.6 + rd[1] / rl * 0.8, rd[2] / rl * 0.8 + 0.1)
            dl = math.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2) or 1.0
            end = clamp_in(_add(st, d, ln2 / dl))
            m1 = _add(_lerp(st, end, 0.5), (rng.uniform(-1, 1) * ln2 * 0.1, rng.uniform(-1, 1) * ln2 * 0.1, ln2 * 0.05))
            rr = max(rs * (meshes["rho_limb"] ** (seg_i + 1)) * 0.6, 2.4)
            chain(bt, "tree_limb_" + kb, meshes["limb"], [st, m1, end], rr, meshes["rho_limb"], bark)
            for _k in range(rng.randint(1, 2)):               # twigs carrying the clusters
                tl = rng.uniform(45.0, 90.0)
                td = (rng.gauss(0, 1), rng.gauss(0, 1), abs(rng.gauss(0, 1)) * 0.5)
                tdl = math.sqrt(td[0] ** 2 + td[1] ** 2 + td[2] ** 2) or 1.0
                te = clamp_in(_add(end, td, tl / tdl))
                chain(bt, "tree_limb_" + kb, meshes["limb"], [end, te], max(rr * 0.5, 1.8), meshes["rho_limb"], bark)
                clusters.append((te[0], te[1], te[2] + 8.0, rng.uniform(0.85, 1.2)))
    # fill the crown: clusters scattered through the shell of the ellipsoid, fewer underneath
    guard = 0
    while len(clusters) < sp["n"] and guard < 4000:
        guard += 1
        d = (rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))
        dl = math.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2)
        if dl < 1e-3:
            continue
        rf = rng.uniform(0.62, 1.0) ** 0.35
        p = (cx + d[0] / dl * R * rf, cy + d[1] / dl * R * rf, zc + d[2] / dl * Rz * rf)
        if p[2] < zc - Rz * 0.55 and rng.random() < 0.8:
            continue
        clusters.append((p[0], p[1], p[2], rng.uniform(1.0, 1.5)))
    sz = math.sqrt(H / 900.0)
    for (px, py, pz, s) in clusters:
        s = s * sz
        mesh = meshes["leafA"] if rng.random() < 0.5 else meshes["leafB"]
        tag = "A" if mesh is meshes["leafA"] else "B"
        bt.addk("tree_leaf_%s_%s" % (lk, tag), mesh, [mats["leaf_" + lk]],
               xform(px, py, pz, rng.uniform(0.0, 360.0), s, s * rng.uniform(0.9, 1.1), s * rng.uniform(0.62, 0.86),
                     pitch=rng.uniform(-22.0, 22.0), roll=rng.uniform(-22.0, 22.0)))
    return len(clusters), rb, fork_h


def build_tree(bt, x, y, g, rng, mats, meshes):
    """One street tree with its base on the pavers at (x, y, g): 6-9 m, clear trunk about 2.5 m, plus a steel grate.
    Returns (height, crown width, leaf clusters)."""
    sp = SP_COL if rng.random() < 0.28 else SP_PLANE
    H = rng.uniform(*sp["H"])
    lk = rng.choice(("s0", "s1", "s2", "s3"))
    n, _rb, _fork = build_tree_core(bt, mats, meshes, x, y, g, rng, sp, H, lk)
    # square steel grate, 120 cm, a hair proud of the pavers
    bt.box("tree_grate", x - 60.0, x + 60.0, y - 60.0, y + 60.0, G - 2.0, g + 1.5, mats["grate"])
    return H, 2.0 * H * sp["crown"], n


# ------------------------------------------------------------------ cars
def put(parts, key, car, lx, ly, lz, L_=100.0, W_=100.0, H_=100.0, pitch=0.0, roll=0.0):
    """One part in car-local cm (forward +x, +y to the car's right, up +z from the road) -> a world transform."""
    c = math.cos(math.radians(car["yaw"]))
    s = math.sin(math.radians(car["yaw"]))
    x = car["x"] + c * lx - s * ly
    y = car["y"] + s * lx + c * ly
    t = unreal.Transform(unreal.Vector(x, y, G + lz),
                         unreal.Rotator(roll=roll, pitch=pitch, yaw=car["yaw"]),
                         unreal.Vector(L_ / 100.0, W_ / 100.0, H_ / 100.0))
    parts.setdefault(key, []).append(t)


def put_badge(parts, shape, car, lx, lz):
    if shape == "disc":
        put(parts, "badge_cyl", car, lx, 0.0, lz, 8.0, 8.0, 1.2, pitch=90.0)
    elif shape == "oval":
        put(parts, "badge_cyl", car, lx, 0.0, lz, 12.0, 7.0, 1.2, pitch=90.0)
    elif shape == "diamond":
        put(parts, "badge_cube", car, lx, 0.0, lz, 1.2, 9.0, 9.0, roll=45.0)
    elif shape == "twin":
        for ly in (-3.5, 3.5):
            put(parts, "badge_cube", car, lx, ly, lz, 1.2, 2.4, 9.0)
    elif shape == "bar":
        put(parts, "badge_cube", car, lx, 0.0, lz, 1.2, 20.0, 3.0)
    else:
        put(parts, "badge_cube", car, lx, 0.0, lz, 1.2, 8.0, 8.0)


def build_car(parts, car):
    kind = car["kind"]
    k = KINDS[kind]
    half, bw, ax, tw = k["len"] / 2.0, k["bw"], k["ax"], k["tw"]
    wr = k["wr"]
    put(parts, f"body_{kind}_{car['paint']}", car, 0.0, 0.0, 0.0)
    put(parts, f"glass_{kind}", car, 0.0, 0.0, 0.0)
    put(parts, f"trim_{kind}", car, 0.0, 0.0, 0.0)
    for s in (-1.0, 1.0):
        ly = s * (bw + 1.0 - tw / 2.0)
        for lx in (-ax, ax):
            put(parts, f"tyre_{k['wheel']}", car, lx, ly, wr, 2.0 * wr, tw, 2.0 * wr)
            put(parts, f"rim_{k['wheel']}", car, lx, ly, wr, 2.0 * wr, tw, 2.0 * wr)
    hx, hz, hh = k["head"]
    tx, tz, th = k["tail"]
    for ly in (-k["hy"], k["hy"]):
        put(parts, "head", car, hx, ly, hz, 6.0, k["lw"], hh)
        put(parts, "tail", car, tx, ly, tz, 4.0, k["lw"], th)
    zf, zr = k["plate"]
    if zf is not None:
        put(parts, "plate", car, half + 0.6, 0.0, zf, 1.2, 52.0, 11.0)
    put(parts, "plate", car, -half - 0.6, 0.0, zr, 1.2, 52.0, 11.0)
    shape, name = car["brand"]
    bf, br = k["badge"]
    put_badge(parts, shape, car, half + 0.8, bf)
    put_badge(parts, shape, car, -half - 0.8, br)
    if k["wm"] is not None:
        put(parts, "badge_cube", car, -half - 0.7, 0.0, k["wm"], 1.0, 4.2 * len(name), 2.2)


def pick_car(rng, x, y, yaw, lux):
    kind = wchoice(rng, LUX_KINDS if lux else STD_KINDS)[0]
    pn = wchoice(rng, PAINT_LUX if lux else PAINT_STD)[0]
    brand = rng.choice(BRANDS[kind if lux else "std"])
    return {"x": x, "y": y, "yaw": yaw, "kind": kind, "paint": pn, "brand": brand, "lux": lux}


def car_len(kind):
    return KINDS[kind]["len"]


def lane_cars(rng, cars, lane_pt, yaw, f0, f1, pad, lux):
    """Cars driving in one lane over the stretch f0+pad .. f1-pad (s along the axis, in travel order), with
    headways: some queues (1.5-3.5 m), mostly open road (12-45 m; 20-60 m for the Paseo)."""
    fwd = 1.0 if lane_pt["dir"] > 0 else -1.0
    s0, s1 = f0 + pad, f1 - pad
    if s1 - s0 < 800.0:
        return
    pos = rng.uniform(0.0, 700.0)         # distance travelled along the lane from its start
    length = s1 - s0
    while True:
        kind = wchoice(rng, LUX_KINDS if lux else STD_KINDS)[0]
        ln = car_len(kind)
        if pos + ln > length:
            break
        s = (s0 + pos + ln / 2.0) if fwd > 0 else (s1 - pos - ln / 2.0)
        x, y = lane_pt["fn"](s, rng.uniform(-14.0, 14.0))
        car = pick_car(rng, x, y, yaw + rng.uniform(-1.0, 1.0), lux)
        car["kind"] = kind
        car["brand"] = rng.choice(BRANDS[kind if lux else "std"])
        cars.append(car)
        if rng.random() < (0.18 if not lux else 0.10):
            gap = rng.uniform(150.0, 350.0)
        elif lux:
            gap = rng.uniform(2000.0, 6000.0)
        else:
            gap = rng.uniform(1200.0, 4500.0)
        pos += ln + gap


def park_cars(rng, cars, row_fn, yaw, f0, f1, pad, lux):
    """Parallel-parked cars in slots along a kerb: row_fn(s, jitter) -> (x, y)."""
    slot = SLOT_LUX if lux else SLOT
    s0, s1 = f0 + pad, f1 - pad
    n = int((s1 - s0) // slot)
    if n < 1:
        return
    start = s0 + ((s1 - s0) - n * slot) / 2.0
    for i in range(n):
        if rng.random() > (FILL_LUX if lux else FILL):
            continue
        s = start + (i + 0.5) * slot + rng.uniform(-25.0, 25.0)
        x, y = row_fn(s, rng.uniform(-5.0, 5.0))
        kind = wchoice(rng, LUX_KINDS if lux else STD_KINDS)[0]
        car = pick_car(rng, x, y, yaw + rng.uniform(-1.2, 1.2), lux)
        car["kind"] = kind
        car["brand"] = rng.choice(BRANDS[kind if lux else "std"])
        car["parked"] = True
        cars.append(car)


# ------------------------------------------------------------------ placement
def place_streets(streets, bt, mats, meshes, cars, stats):
    flip = 1.0 if DRIVE_RIGHT else -1.0
    for st in streets:
        kerb = st["half"] - SIDEWALK
        rng = random.Random(f"{SEED}:{st['name']}")
        for (f0, f1) in st["faces"]:
            L_ = f1 - f0
            n = max(1, int((L_ - 2000.0) / LAMP_SPACING) + 1)
            first = (L_ - (n - 1) * LAMP_SPACING) / 2.0
            lamps_s = [f0 + first + i * LAMP_SPACING for i in range(n)]
            trees_s = [f0 + first - LAMP_SPACING / 2.0 + i * LAMP_SPACING for i in range(n + 1)]
            for sg in (-1.0, 1.0):
                for s in lamps_s:
                    bx, by = world(st, s, sg * (kerb + LAMP_KERB_IN))
                    tx, ty = world(st, s, sg * (kerb + LAMP_KERB_IN - 1.0))   # one cm towards the road
                    ddx, ddy = tx - bx, ty - by
                    ln = math.hypot(ddx, ddy)
                    build_lamp(bt, bx, by, ddx / ln, ddy / ln, mats, meshes)
                    stats["lamps"] += 1
                for s in trees_s:
                    if s - f0 < 700.0 or f1 - s < 700.0:
                        continue
                    tx_, ty_ = world(st, s + rng.uniform(-20.0, 20.0), sg * (kerb + TREE_KERB_IN))
                    trng = random.Random(f"{SEED}:{st['name']}:{f0:.0f}:{sg:.0f}:{s:.0f}")
                    build_tree(bt, tx_, ty_, SIDEWALK_TOP, trng, mats, meshes)
                    stats["trees"] += 1
            # traffic: both directions, two lanes each
            for sgn in (1.0, -1.0):
                yaw = heading(st, sgn)
                for off in (LANE_IN, LANE_OUT):
                    t0 = sgn * flip * off
                    lane = {"dir": sgn, "fn": (lambda s, j, t0=t0, st=st: world(st, s, t0 + j))}
                    before = len(cars)
                    lane_cars(rng, cars, lane, yaw, f0, f1, JUNCTION_CAR_PAD, False)
                    stats["moving"] += len(cars) - before
                before = len(cars)
                tp = sgn * flip * LANE_PARK
                park_cars(rng, cars, (lambda s, j, tp=tp, st=st: world(st, s, tp + j * sgn * flip)), yaw,
                          f0, f1, JUNCTION_PARK_PAD, False)
                stats["parked"] += len(cars) - before


def place_paseo(cars, stats):
    """Luxury cars on the Paseo carriageway, clear of the crossings opposite every cross street. The west half
    (kerb x0) carries traffic +y when driving on the right, the east half -y."""
    x0, x1, y0, y1 = cp.PASEO_ROAD
    cross = [(a - PASEO_CROSS_PAD, b + PASEO_CROSS_PAD) for (_p, _q, a, b) in cp.CROSS_STREETS]
    fcs = faces(y0, y1, cross)
    log(f"Paseo faces (y): {', '.join('%.0f..%.0f' % f for f in fcs)}")
    rng = random.Random(f"{SEED}:paseo")
    west_dir = 1.0 if DRIVE_RIGHT else -1.0
    for kerb, inward, d in ((x0, 1.0, west_dir), (x1, -1.0, -west_dir)):
        yaw = 90.0 if d > 0 else 270.0
        for (f0, f1) in fcs:
            for off in PASEO_LANES:
                xl = kerb + inward * off
                lane = {"dir": d, "fn": (lambda s, j, xl=xl: (xl + j, s))}
                before = len(cars)
                lane_cars(rng, cars, lane, yaw, f0, f1, 0.0, True)
                stats["paseo_moving"] += len(cars) - before
            xp = kerb + inward * PASEO_PARK
            before = len(cars)
            park_cars(rng, cars, (lambda s, j, xp=xp: (xp + j, s)), yaw, f0, f1, 200.0, True)
            stats["paseo_parked"] += len(cars) - before


# ------------------------------------------------------------------ main
def main():
    global GRID
    GRID = grid_rects()
    had_own = any(a.get_actor_label().startswith(PREFIX) for a in eas.get_all_level_actors())
    missing = check_old_present()
    if missing and not had_own:
        raise RuntimeError(f"first run needs the old actors, none found for {missing}: run jobs 3 (bay_cars_detail), "
                           "5 (bay_trees_detail) and 6 (bay_lamps_detail) first; nothing changed")
    if missing:
        log(f"re-run: no {missing} actors left (everything of them was inside the grid)")
    log(f"destroyed {destroy_prefix(PREFIX)} old {PREFIX}* actors")

    # ---- build every asset first: a failure here changes nothing in the level beyond the trafx_ actors
    calibrate()
    calibrate_front()
    mats = {
        "glass": make_mat("M_Traf_Glass", (0.003, 0.004, 0.005), 0.03, metal=0.3),
        "trim": make_mat("M_Traf_Trim", (0.012, 0.012, 0.013), 0.55),
        "plate": make_mat("M_Traf_Plate", (0.52, 0.52, 0.48), 0.4),
        "chrome": make_mat("M_Traf_Chrome", (0.85, 0.85, 0.86), 0.12, metal=1.0),
        "head": make_mat("M_Traf_Head", (1.0, 0.95, 0.8), 0.3, emit=12.0, base=(0.03, 0.03, 0.03)),
        "tail": make_mat("M_Traf_Tail", (1.0, 0.05, 0.03), 0.3, emit=8.0, base=(0.03, 0.02, 0.02)),
        "pole": make_mat("M_Traf_Pole", (0.025, 0.027, 0.030), 0.45, metal=0.85),
        "lens": make_mat("M_Traf_Lens", (1.0, 0.82, 0.50), 0.35, emit=6.0, base=(0.95, 0.90, 0.80)),
        "grate": make_grate_mat(),
    }
    tree_materials(mats)
    paint = {}
    for lux, table in ((False, PAINT_STD), (True, PAINT_LUX)):
        for name, rgb, metal, _w in table:
            paint[name] = make_mat(f"M_Traf_Paint_{name}", rgb, 0.30 if lux else 0.34, metal=metal, coat=True)
    meshes = make_tree_meshes()

    car_mesh = {}
    for kind in KINDS:
        car_mesh[kind] = (build_body_mesh(kind), build_glass_mesh(kind), build_trim_mesh(kind))
    wheel_mesh = {w: (build_tyre_mesh(w), build_rim_mesh(w)) for w in WHEELS}
    tyre_mat = make_mat("M_Traf_Tyre", (0.018, 0.018, 0.02), 0.85)
    rim_mat = {"std": make_mat("M_Traf_Rim_std", (0.35, 0.35, 0.35), 0.35, metal=1.0),
               "lux": make_mat("M_Traf_Rim_lux", (0.16, 0.16, 0.17), 0.22, metal=1.0)}

    # ---- plan everything (pure arithmetic)
    streets = make_streets()
    for st in streets:
        log(f"street {st['name']}: axis {st['ax']} {st['c']:.0f}, {len(st['faces'])} faces "
            f"({', '.join('%.0f..%.0f' % f for f in st['faces'])})")
    bt = Batch()
    cars = []
    stats = {"lamps": 0, "trees": 0, "moving": 0, "parked": 0, "paseo_moving": 0, "paseo_parked": 0}
    place_streets(streets, bt, mats, meshes, cars, stats)
    place_paseo(cars, stats)
    if PASEO_FURNITURE:
        log("PASEO_FURNITURE is set but not implemented: the promenade and median belong to job 19")

    parts = {}
    for car in cars:
        build_car(parts, car)
    for key, ts in parts.items():
        kind = None
        if key.startswith("body_"):
            kind = key.split("_")[1]
            bt.q[key] = (car_mesh[kind][0], paint[key.split("_", 2)[2]], ts, True)
        elif key.startswith("glass_"):
            bt.q[key] = (car_mesh[key.split("_")[1]][1], mats["glass"], ts, True)
        elif key.startswith("trim_"):
            bt.q[key] = (car_mesh[key.split("_")[1]][2], mats["trim"], ts, True)
        elif key.startswith("tyre_"):
            bt.q[key] = (wheel_mesh[key.split("_")[1]][0], tyre_mat, ts, True)
        elif key.startswith("rim_"):
            w = key.split("_")[1]
            bt.q[key] = (wheel_mesh[w][1], rim_mat[w], ts, False)
        elif key == "head":
            bt.q[key] = (CUBE, mats["head"], ts, False)
        elif key == "tail":
            bt.q[key] = (CUBE, mats["tail"], ts, False)
        elif key == "plate":
            bt.q[key] = (CUBE, mats["plate"], ts, False)
        elif key == "badge_cyl":
            bt.q[key] = (CYL, mats["chrome"], ts, False)
        elif key == "badge_cube":
            bt.q[key] = (CUBE, mats["chrome"], ts, False)
        else:
            raise RuntimeError(f"unknown car part {key}")
    lux_n = sum(1 for c in cars if c["lux"])
    by_kind = {}
    for c in cars:
        by_kind[c["kind"]] = by_kind.get(c["kind"], 0) + 1
    log(f"planned {stats['lamps']} lamps ({stats['lamps'] // 2} per sidewalk pair), {stats['trees']} trees, "
        f"{len(cars)} cars: grid streets {stats['moving']} driving + {stats['parked']} parked; "
        f"Paseo {stats['paseo_moving']} driving + {stats['paseo_parked']} parked ({lux_n} luxury); by type {by_kind}")

    # ---- removals, then the new actors
    totals = remove_old()
    spawn_isms(bt)
    log("done: " + ", ".join(f"{p} dropped {t[0]} kept {t[1]}" for p, t in totals.items()))


try:
    main()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}")
    log(traceback.format_exc())
finally:
    try:
        with open(LOG_PATH, "w", encoding="utf-8") as f:
            f.write("\n".join(L) + "\n")
    except Exception:  # noqa: BLE001
        pass
