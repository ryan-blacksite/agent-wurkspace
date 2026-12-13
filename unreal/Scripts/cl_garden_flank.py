"""Hilltop gardens flank (SWARM.md job 262 `cl_garden_flank`, label prefix `cl262x_`,
folder `City/Cleanup/Land`).

Ryan's request (CLEANUP_NOTES.md, "Hills: Bare steep flank under the hilltop gardens"):
the hill under the `promx_` gardens north-west of downtown (x -52000..-40000,
y 27000..40000) shows a steep brown slope with dark stripes facing the flat
ring-1 ground. Done looks like: a natural, planted slope or a retaining wall
with planting meets the flat ground. No bare stripes.

What it builds (additions only, everything inside that rect, every spot checked
with `city_clear.Clearance` and skipped when blocked):
- A stone toe wall (`MI_Bay_Stone` with a pale `MI_Bay_StoneWhite` coping) along
  the edges where steep cells meet flat cells, one 8 m segment per shared cell
  edge, buried 150 cm and standing 150 cm over the flat toe ground.
- Planting on every steep cell: scrub bushes (solid leaf-green instances), grass
  tufts, grey-bark trees and half-buried rock outcrops (`MI_Bay_Rock`), each
  piece stood on `clear.ground()` at its own spot, so nothing floats or sinks.
- Sparse scrub on transition cells. Flat cells and cells with no ground are left
  alone (logged).

Run in the live editor (no save step here; whoever reviews the result saves it):
    py "Scripts/cl_garden_flank.py"
Log: cl_garden_flank.txt next to this script.
Safe to re-run: destroys every cl262x_* actor first, then rebuilds. Hides
nothing, removes nothing else, never saves.
"""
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

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

P = "cl262x_"
FOLDER = "City/Cleanup/Land"
LOG = os.path.splitext(__file__)[0] + ".txt"
L = []
touched = []

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

# Area from CLEANUP_NOTES.md (cm, world).
X0, X1 = -52000.0, -40000.0
Y0, Y1 = 27000.0, 40000.0
STEP = 800.0            # sample grid step; one wall segment per shared cell edge
FLAT_RANGE = 200.0      # cell corner spread at or under this: flat ground
SLOPE_RANGE = 350.0     # corner spread over this: steep slope (gets planting)
WALL_UP = 150.0         # wall face shows this far over the flat toe ground
WALL_DOWN = 150.0       # buried this far under the toe ground
WALL_T = 70.0           # wall thickness
COPE_W = 100.0          # coping width
COPE_H = 25.0           # coping height over the wall top

STONE = "/Game/Bay/MI_Bay_Stone"
COPING = "/Game/Bay/MI_Bay_StoneWhite"
ROCK = "/Game/Bay/MI_Bay_Rock"
SHRUBS = ("/Game/Bay/M_Bay_Leaf",
          "/Game/Bay/M_Bay_Leaf2",
          "/Game/Materials/Exterior/M_Ext_Leaf")
GRASS = "/Game/Bay/ParkDetail/MI_ParkX_Grass"
BARK = "/Game/Bay/ParkDetail/MI_ParkX_Bark"


def log(msg):
    L.append(msg)


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z),
                            unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]


def ism_actor(label, sm, mat_list, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                                             new_class=unreal.InstancedStaticMeshComponent,
                                                             blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    for i, m_ in enumerate(mat_list):
        if m_ is not None:
            comp.set_material(i, m_)
    comp.set_editor_property("cast_shadow", shadow)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():
        if _m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(
                _m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    touched.append(a)
    return a


class Batch:
    """Queues instances by key and turns each queue into one ISM actor."""

    def __init__(self):
        self.q = {}

    def add(self, key, sm, mat_list, t, shadow=True):
        self.q.setdefault(key, (sm, mat_list, [], shadow))[2].append(t)

    def box(self, key, x0, x1, y0, y1, z0, z1, mat, yaw=0.0):
        x0, x1 = sorted((x0, x1))
        y0, y1 = sorted((y0, y1))
        z0, z1 = sorted((z0, z1))
        self.add(key, CUBE, [mat],
                 xform((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, yaw,
                       abs(x1 - x0) / 100, abs(y1 - y0) / 100, abs(z1 - z0) / 100))

    def cyl(self, key, x, y, z0, z1, r, mat):
        self.add(key, CYL, [mat], xform(x, y, (z0 + z1) / 2, 0.0, r / 50, r / 50, (z1 - z0) / 100))

    def ell(self, key, x, y, z, rx, ry, rz, mat, yaw=0.0):
        self.add(key, SPHERE, [mat], xform(x, y, z, yaw, rx / 50, ry / 50, rz / 50))

    def flush(self, mats):
        n = 0
        for key, (sm, mat, ts, shadow) in self.q.items():
            ism_actor(key, sm, [mats[mat]], ts, shadow)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        return k, n


def load_mats():
    mats = {}
    for name, path in (("stone", STONE), ("coping", COPING), ("rock", ROCK),
                       ("grass", GRASS), ("bark", BARK),
                       ("shrub_a", SHRUBS[0]), ("shrub_b", SHRUBS[1]), ("shrub_c", SHRUBS[2])):
        m = unreal.load_asset(path)
        if m is None:
            raise RuntimeError(f"material missing: {path}")
        mats[name] = m
    return mats


def run():
    # Idempotent start: destroy only our own actors.
    gone = 0
    for a in list(ea.get_all_level_actors()):
        try:
            if a.get_actor_label().startswith(P):
                ea.destroy_actor(a)
                gone += 1
        except Exception:  # noqa: BLE001
            continue
    log(f"removed {gone} old {P}* actors")

    mats = load_mats()
    bt = Batch()
    clear = CC.Clearance(own_prefix=P, log=log)

    # --- sample the ground on a STEP grid.
    nx = int(round((X1 - X0) / STEP))
    ny = int(round((Y1 - Y0) / STEP))
    g = {}  # (ix, iy) -> z or None
    for ix in range(nx + 1):
        for iy in range(ny + 1):
            x = X0 + ix * STEP
            y = Y0 + iy * STEP
            g[(ix, iy)] = clear.ground(x, y)
    hits = sum(1 for z in g.values() if z is not None)
    log(f"ground samples: {hits} of {len(g)} hit (grid {nx + 1} x {ny + 1}, step {STEP:.0f} cm)")
    if hits == 0:
        log("no ground under the flank rect; nothing built")
        return

    def corners(ix, iy):
        return (g[(ix, iy)], g[(ix + 1, iy)], g[(ix, iy + 1)], g[(ix + 1, iy + 1)])

    def kind(ix, iy):
        c = corners(ix, iy)
        if any(z is None for z in c):
            return "none"
        r = max(c) - min(c)
        if r <= FLAT_RANGE:
            return "flat"
        if r >= SLOPE_RANGE:
            return "slope"
        return "trans"

    kinds = {}
    for ix in range(nx):
        for iy in range(ny):
            kinds[(ix, iy)] = kind(ix, iy)
    nflat = sum(1 for k in kinds.values() if k == "flat")
    nslope = sum(1 for k in kinds.values() if k == "slope")
    ntrans = sum(1 for k in kinds.values() if k == "trans")
    nnone = sum(1 for k in kinds.values() if k == "none")
    log(f"cells: {nflat} flat, {nslope} slope, {ntrans} transition, {nnone} no-ground")

    walls = scrubs = trees = rocks = tufts = 0
    skipped = 0

    def place_ok(x0, x1, y0, y1, z0, z1, what, margin=20.0):
        nonlocal skipped
        if z1 <= z0:
            skipped += 1
            log(f"skip {what}: degenerate height")
            return False
        if not clear.is_clear(x0, x1, y0, y1, z0, z1, margin=margin, what=what):
            skipped += 1
            return False
        return True

    # --- toe walls: slope cells edged against flat cells (east edge, south edge).
    for ix in range(nx):
        for iy in range(ny):
            if kinds[(ix, iy)] != "slope":
                continue
            xe = X0 + (ix + 1) * STEP
            ys = Y0 + iy * STEP
            # East edge, neighbour (ix+1, iy) flat.
            if ix + 1 < nx and kinds.get((ix + 1, iy)) == "flat":
                za = g[(ix + 1, iy)]
                zb = g[(ix + 1, iy + 1)]
                zf = (za + zb) / 2.0
                y0e, y1e = Y0 + iy * STEP, Y0 + (iy + 1) * STEP
                x0e, x1e = xe - COPE_W / 2.0, xe + COPE_W / 2.0
                z0e, z1e = zf - WALL_DOWN, zf + WALL_UP
                what = f"toe wall E cell {ix},{iy}"
                if place_ok(x0e, x1e, y0e, y1e, z0e, z1e + COPE_H, what, margin=0.0):
                    bt.box("wall", xe - WALL_T / 2.0, xe + WALL_T / 2.0, y0e, y1e, z0e, z1e, "stone")
                    bt.box("wall_coping", xe - COPE_W / 2.0, xe + COPE_W / 2.0,
                           y0e, y1e, z1e, z1e + COPE_H, "coping")
                    clear.claim(x0e, x1e, y0e, y1e, z0e, z1e + COPE_H)
                    walls += 1
            # South edge, neighbour (ix, iy-1) flat.
            if iy - 1 >= 0 and kinds.get((ix, iy - 1)) == "flat":
                za = g[(ix, iy)]
                zb = g[(ix + 1, iy)]
                zf = (za + zb) / 2.0
                ys0, ys1 = ys - COPE_W / 2.0, ys + COPE_W / 2.0
                x0s, x1s = X0 + ix * STEP, X0 + (ix + 1) * STEP
                z0s, z1s = zf - WALL_DOWN, zf + WALL_UP
                what = f"toe wall S cell {ix},{iy}"
                if place_ok(x0s, x1s, ys0, ys1, z0s, z1s + COPE_H, what, margin=0.0):
                    bt.box("wall", x0s, x1s, ys - WALL_T / 2.0, ys + WALL_T / 2.0, z0s, z1s, "stone")
                    bt.box("wall_coping", x0s, x1s, ys - COPE_W / 2.0, ys + COPE_W / 2.0,
                           z1s, z1s + COPE_H, "coping")
                    clear.claim(x0s, x1s, ys0, ys1, z0s, z1s + COPE_H)
                    walls += 1

    # --- planting on slope cells, sparse scrub on transition cells.
    shrub_keys = ("shrub_a", "shrub_b", "shrub_c")
    for ix in range(nx):
        for iy in range(ny):
            k = kinds[(ix, iy)]
            if k not in ("slope", "trans"):
                continue
            rng = random.Random(ix * 7919 + iy * 104729 + 262)
            cx0, cx1 = X0 + ix * STEP + 120.0, X0 + (ix + 1) * STEP - 120.0
            cy0, cy1 = Y0 + iy * STEP + 120.0, Y0 + (iy + 1) * STEP - 120.0
            if k == "trans":
                spots = [(rng.uniform(cx0, cx1), rng.uniform(cy0, cy1))]
                want_tree = False
                want_rock = False
            else:
                spots = [(rng.uniform(cx0, cx1), rng.uniform(cy0, cy1)) for _ in range(3)]
                want_tree = (ix * 7 + iy * 13) % 3 == 0
                want_rock = (ix * 5 + iy * 11) % 2 == 0
            for si, (px, py) in enumerate(spots):
                gz = clear.ground(px, py)
                if gz is None:
                    skipped += 1
                    log(f"skip scrub cell {ix},{iy}: no ground")
                    continue
                r = rng.uniform(70.0, 130.0)
                what = f"scrub cell {ix},{iy} s{si}"
                if not place_ok(px - r, px + r, py - r, py + r, gz - 20.0, gz + r * 2.0, what):
                    continue
                key = shrub_keys[(ix + iy + si) % 3]
                for _ in range(3):
                    ox = rng.uniform(-r * 0.5, r * 0.5)
                    oy = rng.uniform(-r * 0.5, r * 0.5)
                    bt.ell(key, px + ox, py + oy, gz + r * (0.5 + rng.uniform(0.0, 0.6)),
                           r * rng.uniform(0.7, 1.0), r * rng.uniform(0.7, 1.0),
                           r * rng.uniform(0.55, 0.8), key, yaw=rng.uniform(0.0, 180.0))
                for _ in range(2):
                    tx, ty = px + rng.uniform(-r, r), py + rng.uniform(-r, r)
                    if not (cx0 <= tx <= cx1 and cy0 <= ty <= cy1):
                        continue
                    tgz = clear.ground(tx, ty)
                    if tgz is None:
                        continue
                    tr = rng.uniform(35.0, 60.0)
                    if place_ok(tx - tr, tx + tr, ty - tr, ty + tr, tgz - 10.0, tgz + tr * 1.1,
                                f"grass tuft cell {ix},{iy}"):
                        bt.ell("grass", tx, ty, tgz + tr * 0.45, tr, tr, tr * 0.6, "grass")
                        clear.claim(tx - tr, tx + tr, ty - tr, ty + tr, tgz - 10.0, tgz + tr * 1.1)
                        tufts += 1
                clear.claim(px - r, px + r, py - r, py + r, gz - 20.0, gz + r * 2.0)
                scrubs += 1
            if want_tree:
                px = rng.uniform(cx0, cx1)
                py = rng.uniform(cy0, cy1)
                gz = clear.ground(px, py)
                if gz is None:
                    skipped += 1
                    log(f"skip tree cell {ix},{iy}: no ground")
                elif place_ok(px - 320.0, px + 320.0, py - 320.0, py + 320.0,
                              gz - 20.0, gz + 900.0, f"tree cell {ix},{iy}"):
                    th = rng.uniform(350.0, 480.0)
                    tr = rng.uniform(28.0, 38.0)
                    bt.cyl("trunk", px, py, gz - 20.0, gz + th, tr, "bark")
                    for ci in range(4):
                        cr = rng.uniform(110.0, 160.0)
                        ang = rng.uniform(0.0, 360.0)
                        ca = rng.uniform(50.0, 140.0)
                        bt.ell(shrub_keys[(ix + iy + ci) % 3],
                               px + ca * math.cos(math.radians(ang)),
                               py + ca * math.sin(math.radians(ang)),
                               gz + th + rng.uniform(-60.0, 130.0),
                               cr, cr * rng.uniform(0.8, 1.0), cr * rng.uniform(0.6, 0.8),
                               shrub_keys[(ix + iy + ci) % 3], yaw=rng.uniform(0.0, 180.0))
                    clear.claim(px - 320.0, px + 320.0, py - 320.0, py + 320.0, gz - 20.0, gz + 900.0)
                    trees += 1
            if want_rock:
                px = rng.uniform(cx0, cx1)
                py = rng.uniform(cy0, cy1)
                gz = clear.ground(px, py)
                if gz is None:
                    skipped += 1
                    log(f"skip rocks cell {ix},{iy}: no ground")
                elif place_ok(px - 150.0, px + 150.0, py - 150.0, py + 150.0,
                              gz - 60.0, gz + 170.0, f"rocks cell {ix},{iy}"):
                    for ri in range(2):
                        s = rng.uniform(70.0, 150.0)
                        bt.add("rock", CUBE, ["rock"],
                               xform(px + rng.uniform(-60.0, 60.0), py + rng.uniform(-60.0, 60.0),
                                     gz + s * 0.12, yaw=rng.uniform(0.0, 180.0),
                                     sx=s / 100.0, sy=s * rng.uniform(0.6, 0.9) / 100.0,
                                     sz=s * rng.uniform(0.5, 0.75) / 100.0,
                                     pitch=rng.uniform(-12.0, 12.0), roll=rng.uniform(-12.0, 12.0)))
                    clear.claim(px - 150.0, px + 150.0, py - 150.0, py + 150.0, gz - 60.0, gz + 170.0)
                    rocks += 1

    ka, ni = bt.flush(mats)
    log(f"built {walls} toe wall segments, {scrubs} scrub clusters, {tufts} grass tufts, "
        f"{trees} trees, {rocks} rock pairs in {ka} instanced actors ({ni} instances)")
    log(f"skipped spots: {skipped} (blocked or no ground; see city_clear lines above)")
    log("hides: none (the section lists no hide-not-delete)")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e} {traceback.format_exc()[-1500:]}")
unreal.log("CL262X " + " | ".join(L))
try:
    with open(LOG, "w", encoding="utf-8") as _f:
        _f.write(chr(10).join(L))
except Exception:  # noqa: BLE001
    pass
