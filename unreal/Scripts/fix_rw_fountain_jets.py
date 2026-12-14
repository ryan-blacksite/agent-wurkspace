"""fix_rw_fountain_jets: water jets on the bare fountain pegs of the island plaza pools (SWARM job 1144).

SWARM.md job 1144, word for word:
"River Walk (low). Where: the island plaza pools round (8300, -26700). Wrong: the fountain nozzles are bare
white pegs standing in the water with no jets. Do: add a water jet on each peg under your prefix: a thin
translucent column 1.5 to 3 m tall with a splash ring at the base and a small warm light, heights stepped in a
pattern round the plaza. Done: from (8300, -26700, -3350) looking yaw 200 every peg carries a jet. Add-only,
own prefix (RULES.md): never delete, move, hide or edit another job's actors or materials; check each spot
with `city_clear` and stand pieces on `clear.ground()`."

What it builds (prefix frfjx_, folder City/Fix/RiverWalk/Jets, new materials only in
/Game/City/Fix/RiverWalk/Jets): one jet on each bare peg standing in the island plaza fountain basin round
district_plan.LOOP_C (8300, -26700), the water feature rw_island.py builds at ISLAND_LANDMARK (basin water
radius 1380 about the loop centre, dais radius 690 in the middle).

- Pegs are found in the level at run time: small upright cylinders standing in the basin water (plan size
  at most 34 cm, height 8..175 cm, top just above the water surface, between the dais edge and the rim),
  e.g. rw_island's bubbler ring at radius 840 and its rim nozzles at radius 1336. If that scan finds fewer
  than six pegs (a differently built level), the known rw_island rings are used instead: the 12 bubblers at
  radius 840 (15 + 30j degrees) and the 16 rim nozzles at radius 1336 (9 + 18j degrees, clear of the four
  bridges at 0/90/180/270 degrees).
- A peg that already carries a jet is left alone: the airspace probe above the peg (city_clear, margin 0)
  is blocked by its arc, so it is skipped and logged.
- Each bare peg gets, standing on the water surface traced with clear.ground(): a splash ring disc at the
  base, a small warm glow collar round the peg foot, a thin translucent water column (r 5 cm) enveloping
  the peg, a wider spray sheath on its upper half and a spray crown at the top, plus one small warm point
  light (no shadows) at the base. Column heights step round the plaza in 30-degree sectors between 1.65 m
  and 3.0 m. Repeated parts are instanced: one actor per part across the whole basin.
- Additions only: at the start it destroys only its own frfjx_ actors. It touches no other job's actors or
  materials (its own materials are made fresh in the job folder), and it keeps out of the tower and office.
  The basin sits inside city_clear's coarse bay-water rectangle (x > 6500), so Clearance is created with
  allow_water=True and every peg is kept inside district_plan.RW_SITE and south of the real bay shore
  (y < -9000), as rw_island.py does for the same spot.

Run in the live editor (PC session only, after rw_island.py has built the fountain):
    py "Scripts/fix_rw_fountain_jets.py"
Log: fix_rw_fountain_jets.txt next to this script.
"""
import math
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import district_plan as DP  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "frfjx_"
FOLDER = "City/Fix/RiverWalk/Jets"
ASSETS = "/Game/City/Fix/RiverWalk/Jets"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

CX, CY = DP.LOOP_C                      # (8300, -26700): the island plaza fountain centre
BASIN_R = 1380.0                        # rw_island.py: fountain water radius (rim stands 1350..1410)
DAIS_R = 690.0                          # rw_island.py: dais radius in the water
BRIDGE_D = (0.0, 90.0, 180.0, 270.0)    # rw_island.py: the fountain's four bridges
HEIGHTS = (170.0, 215.0, 260.0, 295.0, 300.0, 285.0, 250.0, 215.0, 175.0, 210.0, 255.0, 290.0)  # per 30 deg sector

L = []
CNT = {}


def log(msg):
    L.append(str(msg))
    print(str(msg))


def count(key, n=1):
    CNT[key] = CNT.get(key, 0) + n


# ------------------------------------------------------------------ materials (own, in the job folder)
def make_mat(name, rgb, rough=0.5, metal=0.0, emit=None, opacity=None):
    """Makes (or rebuilds) /Game/City/Fix/RiverWalk/Jets/<name>; emit is an emissive multiplier,
    opacity makes it translucent."""
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log(f"  note: {name}: used_with_instanced_static_meshes not set ({e})")
    if opacity is not None:
        m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
        m.set_editor_property("two_sided", True)
    col = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    col.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 150)
    r.set_editor_property("r", float(rough))
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mt = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 250)
    mt.set_editor_property("r", float(metal))
    mel.connect_material_property(mt, "", MP.MP_METALLIC)
    if emit:
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 350)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * emit, rgb[1] * emit, rgb[2] * emit, 1.0))
        mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    if opacity is not None:
        o = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 450)
        o.set_editor_property("r", float(opacity))
        mel.connect_material_property(o, "", MP.MP_OPACITY)
    mel.recompile_material(m)
    return m


def build_materials():
    return {
        "jet": make_mat("M_FRJX_JetWater", (0.75, 0.90, 0.97), 0.10, 0.0, emit=0.25, opacity=0.38),
        "spray": make_mat("M_FRJX_Spray", (0.90, 0.95, 0.98), 0.20, 0.0, emit=0.15, opacity=0.18),
        "glow": make_mat("M_FRJX_WarmGlow", (1.00, 0.82, 0.55), 0.40, 0.0, emit=2.2),
    }


# ------------------------------------------------------------------ instancing (copied from city_plazas.py)
def xform(x, y, z, yaw=0.0, pitch=0.0, sx=1.0, sy=None, sz=None, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]


def ism_actor(label, sm, mat_list, transforms, shadow=True):
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)             # labelled first: a failure below still leaves a frfjx_ actor to clean up
    a.set_folder_path(FOLDER)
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
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():
        if _m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(
                _m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


class Batch:
    """Instances queued by part key: one mesh and one material per key, one ISM actor per key at flush."""

    def __init__(self):
        self.q = {}

    def _add(self, key, mesh, mat, t, shadow=True):
        e = self.q.setdefault(key, [mesh, mat, [], shadow])
        if e[0] != mesh or e[1] is not mat:
            raise ValueError(f"part {key} mixes meshes or materials")
        e[2].append(t)

    def cyl(self, key, mat, x, y, z0, z1, r, shadow=True):
        h = abs(z1 - z0)
        if h < 0.01:
            return
        self._add(key, CYL, mat, xform(x, y, (z0 + z1) / 2.0, 0.0, 0.0, r / 50.0, r / 50.0, h / 100.0), shadow)

    def ell(self, key, mat, x, y, z, rx, ry, rz, yaw=0.0, shadow=True):
        self._add(key, SPHERE, mat, xform(x, y, z, yaw, 0.0, rx / 50.0, ry / 50.0, rz / 50.0), shadow)

    def flush(self):
        n = 0
        for key in sorted(self.q):
            mesh, mat, ts, shadow = self.q[key]
            ism_actor(key, mesh, [mat], ts, shadow)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        log(f"instanced {n} pieces in {k} actors")
        return n


# ------------------------------------------------------------------ lights
def point_light(label, x, y, z, cd, radius, color=(255, 186, 110)):
    lamp = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = lamp.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception as e:  # noqa: BLE001
        log(f"  note: {label}: intensity_units not set ({e})")
    c.set_editor_property("intensity", float(cd))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255))
    c.set_editor_property("cast_shadows", False)
    lamp.set_actor_label(P + label)
    lamp.set_folder_path(FOLDER + "/Lights")
    count("lights")
    return lamp


# ------------------------------------------------------------------ pegs
def _in_basin(x, y, top, bottom, water_z0):
    """True when a small upright thing centred at (x, y) stands in the fountain basin water."""
    rr = math.hypot(x - CX, y - CY)
    if not (DAIS_R + 10.0 <= rr <= BASIN_R + 40.0):
        return False
    if not (water_z0 - 5.0 <= top <= water_z0 + 185.0):
        return False
    if not (water_z0 - 90.0 <= bottom <= water_z0 + 25.0):
        return False
    x0, x1, y0, y1 = DP.RW_SITE
    return x0 <= x <= x1 and y0 <= y <= y1 and y < -9000.0


def find_pegs(water_z0):
    """Bare pegs standing in the basin: small upright cylinders (<= 34 cm across, 8..175 cm tall) whose top
    pokes out of the water between the dais and the rim. Returns [(x, y, top, label)], deduped."""
    found = {}

    def record(x, y, top, bottom, label):
        key = (round(x / 15.0), round(y / 15.0))
        if key not in found and _in_basin(x, y, top, bottom, water_z0):
            found[key] = (x, y, top, label)

    for a in ea.get_all_level_actors():
        label = a.get_actor_label()
        if label.startswith(P):
            continue
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            if not c.is_visible():
                continue
            sm = c.static_mesh
            if sm is None:
                continue
            if isinstance(c, unreal.InstancedStaticMeshComponent):
                bb = sm.get_bounding_box()
                lo, hi = bb.min, bb.max
                midx, midy = (lo.x + hi.x) / 2.0, (lo.y + hi.y) / 2.0
                for i in range(c.get_instance_count()):
                    t = c.get_instance_transform(i, True)
                    pts = [t.transform_location(unreal.Vector(px, py, pz))
                           for px in (lo.x, hi.x) for py in (lo.y, hi.y) for pz in (lo.z, hi.z)]
                    xs = [p.x for p in pts]
                    ys = [p.y for p in pts]
                    zs = [p.z for p in pts]
                    wdt_x, wdt_y, hgt = max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs)
                    if not (3.0 <= wdt_x <= 34.0 and 3.0 <= wdt_y <= 34.0 and 8.0 <= hgt <= 175.0):
                        continue
                    bot = t.transform_location(unreal.Vector(midx, midy, lo.z))
                    topv = t.transform_location(unreal.Vector(midx, midy, hi.z))
                    axis_len = max(1.0, topv.z - bot.z)
                    if math.hypot(topv.x - bot.x, topv.y - bot.y) > 0.08 * axis_len:
                        continue        # tilted: a jet arc segment, not a peg
                    record((min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0,
                           max(zs), min(zs), label)
            else:
                o, e = unreal.SystemLibrary.get_component_bounds(c)[:2]
                wdt_x, wdt_y, hgt = 2.0 * e.x, 2.0 * e.y, 2.0 * e.z
                if not (3.0 <= wdt_x <= 34.0 and 3.0 <= wdt_y <= 34.0 and 8.0 <= hgt <= 175.0):
                    continue
                record(o.x, o.y, o.z + e.z, o.z - e.z, label)
    pegs = sorted(found.values())
    log(f"peg scan: {len(pegs)} small upright pegs standing in the basin water")
    return pegs


def ring_pegs(water_z0):
    """Fallback: rw_island.py's fountain rings (bubblers at r 840, rim nozzles at r 1336)."""
    pegs = []
    for j in range(12):
        d = 15.0 + 30.0 * j
        if any(abs((d - s + 180.0) % 360.0 - 180.0) < 12.0 for s in BRIDGE_D):
            continue
        a = math.radians(d)
        pegs.append((CX + 840.0 * math.cos(a), CY + 840.0 * math.sin(a), water_z0 + 70.0, "rw_island bubbler ring"))
    for j in range(20):
        d = 9.0 + 18.0 * j
        if any(abs((d - s + 180.0) % 360.0 - 180.0) < 16.0 for s in BRIDGE_D):
            continue
        a = math.radians(d)
        pegs.append((CX + 1336.0 * math.cos(a), CY + 1336.0 * math.sin(a), water_z0 + 10.0, "rw_island rim nozzle ring"))
    log(f"fallback rings: {len(pegs)} peg positions from rw_island.py")
    return pegs


def water_at(clear, x, y, water_z0):
    """Water surface z at a peg: clear.ground() at neighbouring points on the water, else the basin estimate."""
    cands = [water_z0]
    for dx, dy in ((34.0, 0.0), (-34.0, 0.0), (0.0, 34.0), (0.0, -34.0)):
        g = clear.ground(x + dx, y + dy)
        if g is not None and abs(g - water_z0) <= 40.0:
            cands.append(g)
    cands.sort()
    return cands[len(cands) // 2]


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (nothing else is touched)")

    # allow_water: the basin sits inside city_clear's coarse bay-water box (x > 6500); _in_basin and the
    # RW_SITE / y < -9000 guard keep every piece inside the River Walk instead.
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    M = build_materials()
    b = Batch()

    # basin water surface: traced at eight points on r 1100 (offset from the bridges), median wins
    samples = []
    for k in range(8):
        a = math.radians(22.5 + 45.0 * k)
        g = clear.ground(CX + 1100.0 * math.cos(a), CY + 1100.0 * math.sin(a))
        if g is not None:
            samples.append(g)
    if samples:
        samples.sort()
        water_z0 = samples[len(samples) // 2]
    else:
        water_z0 = DP.G + 32.0          # rw_island.py: water top zf + 32 over street ground zf
        log(f"no ground traced in the basin: assuming water top {water_z0:.0f} (street {DP.G:.0f} + 32)")
    log(f"basin water top z {water_z0:.1f} (samples {[round(s) for s in samples]})")

    pegs = find_pegs(water_z0)
    if len(pegs) < 6:
        log(f"only {len(pegs)} pegs found in the level: falling back to rw_island.py's rings")
        pegs = ring_pegs(water_z0)

    built = skipped = 0
    for (x, y, peg_top, src) in pegs:
        deg = math.degrees(math.atan2(y - CY, x - CX)) % 360.0
        h = HEIGHTS[int(deg // 30.0) % 12]
        zb = water_at(clear, x, y, water_z0)
        # airspace above the peg: blocked means it already carries a jet (or something else is there)
        if not clear.is_clear(x - 18.0, x + 18.0, y - 18.0, y + 18.0, peg_top + 2.0, peg_top + 170.0,
                              margin=0.0, what=f"frfjx jet at ({x:.0f},{y:.0f})"):
            skipped += 1
            continue
        b.cyl("jet_splash", M["spray"], x, y, zb + 0.6, zb + 3.2, 22.0, shadow=False)
        b.cyl("jet_glow", M["glow"], x, y, zb + 2.7, zb + 6.2, 11.0, shadow=False)
        b.cyl("jet_core", M["jet"], x, y, zb - 2.0, zb + h, 5.0, shadow=False)
        b.cyl("jet_sheath", M["spray"], x, y, zb + h * 0.55, zb + h + 4.0, 9.0, shadow=False)
        b.ell("jet_crown", M["spray"], x, y, zb + h + 3.0, 14.0, 14.0, 8.0, shadow=False)
        point_light(f"jet_light_{built:02d}", x, y, zb + 35.0, 18.0, 360.0)
        clear.claim(x - 24.0, x + 24.0, y - 24.0, y + 24.0, zb - 5.0, zb + h + 18.0)
        built += 1
        count("pegs_with_jets")
        log(f"jet {built}: peg at ({x:.0f},{y:.0f}) r{math.hypot(x - CX, y - CY):.0f} deg{deg:.0f} "
            f"top {peg_top:.0f} ({src}), water {zb:.0f}, column {h / 100.0:.2f} m")
    b.flush()
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(CNT.items())) or "nothing"))
    if built == 0:
        log("ERROR: no jets built (see the skip lines above); every spot was blocked or no pegs were found")
    log(f"skipped {skipped} pegs (airspace blocked: already jetted or obstructed); "
        f"{clear.skipped} spots not clear in all")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
