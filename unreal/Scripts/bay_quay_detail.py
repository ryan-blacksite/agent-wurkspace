"""Bay quay details: cast-iron mooring bollards, mooring piles with a wet band and cap, and steel quay ladders.

Job bay_quay_detail (unreal/Jobs/SWARM.md, label prefix quayx_, folder Bay/QuayDetail). Ryan (Dec 9): "go on the
office swarm" (the job list in SWARM.md has the per-job brief).
Replaces the plain cylinders bay_shore_bollards (8) and bay_shore_piles (32) that tower_city_bay.py made.

Run in the live editor (no save step here; Bridget saves):
    py "Scripts/bay_quay_detail.py"
Log: bay_quay_detail.txt next to this script.

Safe to re-run: it destroys every quayx_* actor first, then rebuilds, so each run shows the current script. The source
transforms come from the old bollard and pile actors (bay_shore_bollards, bay_shore_piles). Each run that still sees
them writes their instance transforms (x, y, z, scale) to bay_quay_detail_source.json next to this script, then removes
them. Once they are gone, the rebuild reads that file instead. It raises QUAY_SOURCE_MISSING only if both the old actors
and the file are missing. It touches nothing else.

Layout (Unreal cm, z up; deck top z -3700, water z -3750, west coping top z -3678):
- Bollards: one per old spot on the west quay coping: plinth, neck, mushroom head, dark paint (M_Bay_Trim).
- Piles: one per old spot under the piers: steel shaft (M_Bay_Steel), dark wet band around the waterline, a cap just
  under the deck.
- Ladders: two per pier side, two steel rails hanging off the deck edge down into the water, with four rungs and a
  steel bracket tucked under the deck. Tower's pier deck: x 6500 .. 6500+length, pier y centres 1700 and -4300.
- Materials: reused from tower_city_bay.py (/Game/Bay/M_Bay_Steel, /Game/Bay/M_Bay_Trim). Nothing new is made.
- Repeated parts are instanced: one InstancedStaticMeshComponent actor per part and material.
"""
import json
import os
import traceback

import unreal

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
P = "quayx_"
FOLDER = "Bay/QuayDetail"
LOG = os.path.splitext(__file__)[0] + ".txt"
SRC_JSON = os.path.splitext(__file__)[0] + "_source.json"
CUBE, CYL, SPHERE = "/Engine/BasicShapes/Cube", "/Engine/BasicShapes/Cylinder", "/Engine/BasicShapes/Sphere"
STEEL, TRIM = "/Game/Bay/M_Bay_Steel", "/Game/Bay/M_Bay_Trim"
SRC_BOLLARD, SRC_PILE = "bay_shore_bollards", "bay_shore_piles"
EXPECT_BOLLARDS, EXPECT_PILES = 8, 32

DECK = -3700.0                  # boardwalk top (tower_city_bay.DECK)
WZ = -3750.0                    # water surface (tower_city_bay.WZ)
COPING = DECK + 22.0            # top of the west quay coping, where the bollards stand (tower_city_bay.shore)
PIER_X0 = 6500.0                # piers start at the promenade edge (tower_city_bay.shore)
PIERS = ((1700.0, 4200.0), (-4300.0, 3400.0))     # (y centre, length) of the two piers
LADDER_RUNGS = (DECK - 28.0, DECK - 50.0, DECK - 72.0, DECK - 90.0)

L = []
touched = []


class QuayError(Exception):
    def __init__(self, code, message):
        super().__init__(f"{code}: {message}")
        self.code = code


def load_mat(path):
    m = unreal.load_asset(path)
    if m is None:
        raise QuayError("QUAY_MATERIAL_MISSING", f"{path} not found (run tower_city_bay.py first)")
    return m


def find(actors, label):
    return next((a for a in actors if a.get_actor_label() == label), None)


def read_instances(a):
    """World transforms of every instance in one of the old instanced actors, as plain dicts (x, y, z, sx, sy, sz)."""
    out = []
    for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
        for i in range(c.get_instance_count()):
            t = c.get_instance_transform(i, True)
            out.append({"x": t.translation.x, "y": t.translation.y, "z": t.translation.z,
                        "sx": t.scale3d.x, "sy": t.scale3d.y, "sz": t.scale3d.z})
    return out


def load_source_file():
    """Transforms saved by an earlier run, or None if the file is not there."""
    if not os.path.isfile(SRC_JSON):
        return None
    try:
        with open(SRC_JSON, encoding="utf-8") as f:
            data = json.load(f)
        return {"bollards": data["bollards"], "piles": data["piles"]}
    except (OSError, ValueError, KeyError) as e:
        raise QuayError("QUAY_SOURCE_FILE_BAD", f"{SRC_JSON} unreadable: {e}")


def save_source_file(bollards, piles):
    try:
        with open(SRC_JSON, "w", encoding="utf-8") as f:
            json.dump({"bollards": bollards, "piles": piles}, f, indent=1)
    except OSError as e:
        raise QuayError("QUAY_SOURCE_FILE_WRITE", f"could not write {SRC_JSON}: {e}")


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]


def ism_actor(label, sm, mat_list, transforms):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.InstancedStaticMeshComponent,
                                                             blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    for i, m_ in enumerate(mat_list):
        if m_ is not None:
            comp.set_material(i, m_)
    comp.set_editor_property("cast_shadow", True)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts the attach
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    touched.append(a)
    return a


class Batch:
    """Queues instances by part (mesh + material) and turns each queue into one ISM actor."""
    def __init__(self):
        self.q = {}

    def add(self, key, sm, mat_list, t):
        self.q.setdefault(key, (sm, mat_list, []))[2].append(t)

    def cyl(self, key, x, y, z0, z1, r, mat):
        self.add(key, CYL, [mat], xform(x, y, (z0 + z1) / 2, 0.0, r / 50, r / 50, (z1 - z0) / 100))

    def box(self, key, x0, x1, y0, y1, z0, z1, mat, yaw=0.0):
        self.add(key, CUBE, [mat], xform((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, yaw,
                                         abs(x1 - x0) / 100, abs(y1 - y0) / 100, abs(z1 - z0) / 100))

    def ell(self, key, x, y, z, rx, ry, rz, mat, yaw=0.0):
        self.add(key, SPHERE, [mat], xform(x, y, z, yaw, rx / 50, ry / 50, rz / 50))

    def flush(self):
        n = 0
        for key, (sm, mat_list, ts) in self.q.items():
            ism_actor(key, sm, mat_list, ts)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        return k, n


def run():
    actors = list(ea.get_all_level_actors())
    mine = [a for a in actors if a.get_actor_label().startswith(P)]
    src_b, src_p = find(actors, SRC_BOLLARD), find(actors, SRC_PILE)
    if src_b is not None and src_p is not None:
        bollards, piles = read_instances(src_b), read_instances(src_p)
        save_source_file(bollards, piles)
        L.append(f"read {len(bollards)} bollards, {len(piles)} piles from the old actors; saved to {SRC_JSON}")
    else:
        saved = load_source_file()
        if saved is None:
            missing = [n for n, s in ((SRC_BOLLARD, src_b), (SRC_PILE, src_p)) if s is None]
            raise QuayError("QUAY_SOURCE_MISSING",
                            f"{', '.join(missing)} gone and {SRC_JSON} not found (first run needs the old actors)")
        bollards, piles = saved["bollards"], saved["piles"]
        L.append(f"old actors already removed; read {len(bollards)} bollards, {len(piles)} piles from {SRC_JSON}")
    L.append(f"counts: {len(bollards)} bollards (expect {EXPECT_BOLLARDS}), {len(piles)} piles (expect {EXPECT_PILES})")
    if len(bollards) != EXPECT_BOLLARDS or len(piles) != EXPECT_PILES:
        L.append("WARNING: instance counts differ from the job brief; building from what was read")

    steel, trim = load_mat(STEEL), load_mat(TRIM)

    for a in mine:
        ea.destroy_actor(a)
    for a in (src_b, src_p):
        if a is not None:
            ea.destroy_actor(a)
    L.append(f"removed {len(mine)} earlier {P}* actors" +
             (f", {SRC_BOLLARD}, {SRC_PILE}" if src_b is not None else ""))

    bt = Batch()
    for t in bollards:
        x, y = t["x"], t["y"]
        bt.cyl("bollard_plinth", x, y, COPING - 1.0, COPING + 4.0, 14.0, trim)
        bt.cyl("bollard_neck", x, y, COPING + 4.0, COPING + 16.0, 6.5, trim)
        bt.ell("bollard_head", x, y, COPING + 17.0, 12.0, 12.0, 7.0, trim)

    for t in piles:
        x, y = t["x"], t["y"]
        base = t["z"] - 50.0 * t["sz"]
        top = t["z"] + 50.0 * t["sz"]
        r = 50.0 * t["sx"]
        bt.cyl("pile", x, y, base, top, r, steel)
        bt.cyl("pile_band", x, y, WZ - 40.0, WZ + 30.0, r + 0.8, trim)
        bt.cyl("pile_cap", x, y, top - 12.5, top + 0.5, r + 5.0, trim)

    ladders = 0
    for py, ln in PIERS:
        for s in (1.0, -1.0):
            y_r = py + s * 222.0            # rails stand 22 cm off the deck edge (deck edge at py +/- 200)
            for fx in (0.30, 0.72):
                xl = PIER_X0 + ln * fx
                ladders += 1
                for dx in (-22.0, 22.0):
                    bt.cyl("ladder_rail", xl + dx, y_r, LADDER_RUNGS[-1], DECK - 12.0, 2.2, steel)
                bt.box("ladder_bracket", xl - 22.0, xl + 22.0, py + s * 190.0, y_r, DECK - 14.0, DECK - 4.0, steel)
                for zr in LADDER_RUNGS:
                    # rung: a 44 cm cylinder lying along x (pitch 90) between the two rails
                    bt.add("ladder_rung", CYL, [steel], xform(xl, y_r, zr, 0.0, 1.8 / 50, 1.8 / 50, 0.44, pitch=90.0))

    k, n = bt.flush()
    L.append(f"built {n} instances in {k} instanced actors: {len(bollards)} bollards, {len(piles)} piles, "
             f"{ladders} ladders")
    L.append(f"actors touched this run: {len(touched)}")


try:
    run()
except Exception as e:  # noqa: BLE001
    L.append(f"FAILED {getattr(e, 'code', 'QUAY_ERROR')}: {e}")
    L.append(traceback.format_exc())
    unreal.log_error("MCPQUAY " + " | ".join(L))
else:
    unreal.log("MCPQUAY " + " | ".join(L))
try:
    with open(LOG, "w", encoding="utf-8") as f:
        f.write("\n".join(L))
except OSError as e:  # noqa: BLE001
    unreal.log_error(f"MCPQUAY could not write {LOG}: {e}")
