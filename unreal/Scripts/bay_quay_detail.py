"""Bay quay details: cast-iron mooring bollards, mooring piles with a wet band and cap, and steel quay ladders.

Job bay_quay_detail (unreal/Jobs/SWARM.md, label prefix quayx_, folder Bay/QuayDetail). Ryan (Dec 9): "go on the
office swarm" (the job list in SWARM.md has the per-job brief).
Replaces the plain cylinders bay_shore_bollards (8) and bay_shore_piles (32) that tower_city_bay.py made.

Photoreal pass (pass_bay_quay_detail, Wave 2 layer 3): same spots, same labels, same folder. The profiles are
rebuilt for close-up photos: bollards get an anchor flange with bolt heads, stepped tapered drums, a cast collar
and head ring, and a domed mushroom head; piles get a tide-mark band with a drip edge, a cap with a bolt, and a
dark waler beam tying each pier's pile row together under the deck; ladders get tube rails that rise above the
deck as grab risers with capped tops, thicker rungs, tie bars back to the deck edge, and an under-deck bracket
with fasteners. All stacked parts overlap ~0.5 cm so no two faces sit coplanar. Materials are still the reused
/Game/Bay/M_Bay_Steel (galvanised grey) and /Game/Bay/M_Bay_Trim (near-black paint): no browns, no people,
no new materials, nothing glass to light on a quay.

Run in the live editor (no save step here; Bridget saves):
    py "Scripts/bay_quay_detail.py"
Log: bay_quay_detail.txt next to this script.

Safe to re-run: it destroys every quayx_* actor first, then rebuilds, so each run shows the current script. The source
transforms come from the old bollard and pile actors (bay_shore_bollards, bay_shore_piles). Each run that still sees
them writes their instance transforms (x, y, z, scale) to bay_quay_detail_source.json next to this script, then removes
them. Once they are gone, the rebuild reads that file instead. It raises QUAY_SOURCE_MISSING only if both the old actors
and the file are missing. It touches nothing else.

Every group is checked with city_clear.Clearance(allow_water=True) before it is built (the piles, walers and
ladders stand in bay water, which would otherwise read as protected); anything blocked is skipped and logged.
Margin is 0 and each check box is the part's own footprint: this is a rebuild in place, so the historic spots
win ties — the bollards have always stood ~25 cm from the west railing, the piles rise 5 cm past the pier
railings (but stop 25 cm under the deck, so they never touch them), and the ladder brackets cross the railing
line below deck level exactly as the originals did. The checks only catch gross intrusions (e.g. a pontoon
through a pile). Nothing is claimed: the joints (waler into piles, bracket into deck) are designed
intersections, so claiming would make later checks fail against this run's own pieces. Nothing was moved:
placements match the source transforms exactly.

Layout (Unreal cm, z up; deck top z -3700, water z -3750, west coping top z -3678):
- Bollards: one per old spot on the west quay coping: anchor flange, bolts, stepped drums, collar, neck, head
  ring, lip and dome, dark paint (M_Bay_Trim) with steel bolt heads (M_Bay_Steel).
- Piles: one per old spot under the piers: steel shaft (M_Bay_Steel) run 2 cm up into the deck so it never sits
  coplanar with the deck underside, dark wet band around the waterline with a drip edge, and a cap with a bolt.
- Walers: one dark beam per pier pile row tying the piles together just under the deck (new in this pass).
- Ladders: two per pier side, tube rails off the deck edge down into the water with four rungs, tie bars and a
  steel bracket tucked under the deck, plus grab risers with capped tops above the deck (new in this pass).
  Tower's pier deck: x 6500 .. 6500+length, pier y centres 1700 and -4300.
- Repeated parts are instanced: one InstancedStaticMeshComponent actor per part and material.
"""
import json
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402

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
MARGIN = 0.0                    # rebuild in place: each check box is the part's own footprint (see run())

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


def build_bollard(bt, x, y, trim, steel):
    """Cast-iron mushroom bollard on the coping: flange, bolts, stepped drums, collar, neck, ring, lip, dome."""
    bt.cyl("bollard_flange", x, y, COPING - 1.0, COPING + 2.0, 18.0, trim)
    for dx in (-11.0, 11.0):
        for dy in (-11.0, 11.0):
            bt.cyl("bollard_bolt", x + dx, y + dy, COPING + 1.5, COPING + 4.5, 1.5, steel)
    bt.cyl("bollard_drum_lo", x, y, COPING + 1.5, COPING + 6.0, 13.5, trim)
    bt.cyl("bollard_drum_hi", x, y, COPING + 5.5, COPING + 9.5, 10.5, trim)
    bt.cyl("bollard_collar", x, y, COPING + 9.0, COPING + 11.0, 8.0, trim)
    bt.cyl("bollard_neck", x, y, COPING + 10.0, COPING + 24.0, 6.5, trim)
    bt.cyl("bollard_ring", x, y, COPING + 22.5, COPING + 24.5, 8.5, trim)
    bt.cyl("bollard_lip", x, y, COPING + 24.0, COPING + 26.0, 12.5, trim)
    bt.ell("bollard_dome", x, y, COPING + 26.0, 12.5, 12.5, 6.5, trim)
    bt.cyl("bollard_button", x, y, COPING + 31.5, COPING + 33.0, 3.5, trim)


def build_pile(bt, x, y, base, top, r, steel, trim):
    """Steel pile: shaft run 2 cm into the deck, wet band with a drip edge, cap with a bolt."""
    bt.cyl("pile", x, y, base, top + 2.0, r, steel)
    bt.cyl("pile_band", x, y, WZ - 25.0, WZ + 30.0, r + 0.8, trim)
    bt.cyl("pile_edge", x, y, WZ + 29.5, WZ + 33.0, r + 1.2, trim)
    bt.cyl("pile_cap", x, y, top - 12.5, top + 0.5, r + 5.0, trim)
    bt.cyl("pile_bolt", x, y, top - 2.0, top + 2.5, 2.0, steel)


def build_ladder(bt, xl, y_r, py, s, steel):
    """Steel quay ladder: full-height tube rails doubling as grab risers, rungs, face plate, under-deck bracket."""
    for dx in (-22.0, 22.0):
        bt.cyl("ladder_rail", xl + dx, y_r, LADDER_RUNGS[-1] - 5.0, DECK + 95.0, 2.5, steel)
        bt.ell("ladder_cap", xl + dx, y_r, DECK + 95.0, 2.5, 2.5, 2.5, steel)
    for zr in LADDER_RUNGS:
        # rung: a 44 cm cylinder lying along x (pitch 90) between the two rails
        bt.add("ladder_rung", CYL, [steel], xform(xl, y_r, zr, 0.0, 2.0 / 50, 2.0 / 50, 0.44, pitch=90.0))
    # face plate straddling the deck edge face, with a stub back to each rail: the above-deck mount
    # (box() centres its inputs, so the s = -1.0 ordering needs no special-casing)
    bt.box("ladder_faceplate", xl - 22.0, xl + 22.0, py + s * 197.0, py + s * 203.0, DECK - 25.0, DECK - 2.0, steel)
    for dx in (-22.0, 22.0):
        bt.box("ladder_stub", xl + dx - 2.5, xl + dx + 2.5, py + s * 200.0, y_r, DECK - 14.0, DECK - 10.0, steel)
    bt.box("ladder_bracket", xl - 22.0, xl + 22.0, py + s * 190.0, y_r, DECK - 14.0, DECK - 4.0, steel)
    for dx in (-15.0, 15.0):
        bt.cyl("ladder_bolt", xl + dx, y_r - 4.0, DECK - 14.5, DECK - 11.0, 1.5, steel)


def run():
    del L[:]
    del touched[:]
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

    # Piles, walers and ladders stand in bay water, so the water rectangles must not count as blocking.
    clear = CC.Clearance(own_prefix=P, log=L.append, allow_water=True)

    bt = Batch()
    n_bol = skip_bol = 0
    for t in bollards:
        x, y = t["x"], t["y"]
        if not clear.is_clear(x - 18.5, x + 18.5, y - 18.5, y + 18.5, COPING - 2.0, COPING + 36.0,
                              margin=MARGIN, what=f"bollard at {x:.0f},{y:.0f}"):
            skip_bol += 1
            continue
        build_bollard(bt, x, y, trim, steel)
        n_bol += 1

    n_pile = skip_pile = 0
    rows = {}  # pier pile rows for the walers: (py, side) -> [x, ...]
    for t in piles:
        x, y = t["x"], t["y"]
        base = t["z"] - 50.0 * t["sz"]
        top = t["z"] + 50.0 * t["sz"]
        r = 50.0 * t["sx"]
        if not clear.is_clear(x - r - 1.0, x + r + 1.0, y - r - 1.0, y + r + 1.0, base - 5.0, top + 3.0,
                              margin=MARGIN, what=f"pile at {x:.0f},{y:.0f}"):
            skip_pile += 1
            continue
        build_pile(bt, x, y, base, top, r, steel, trim)
        n_pile += 1
        for py, _ln in PIERS:
            for s, yy in ((1.0, py + 190.0), (-1.0, py - 190.0)):
                if abs(y - yy) < 1.0:
                    rows.setdefault((py, s), []).append(x)

    n_wal = skip_wal = 0
    for (py, s), xs in sorted(rows.items()):
        yy = py + s * 190.0
        x0, x1 = min(xs) - 15.0, max(xs) + 15.0
        if not clear.is_clear(x0, x1, yy - 12.5, yy + 12.5, -3760.0, -3715.0,
                              margin=MARGIN, what=f"waler y {yy:.0f}"):
            skip_wal += 1
            continue
        bt.box("waler", x0, x1, yy - 12.0, yy + 12.0, -3755.0, -3722.0, trim)
        n_wal += 1

    n_lad = skip_lad = 0
    for py, ln in PIERS:
        for s in (1.0, -1.0):
            y_r = py + s * 222.0            # rails stand 22 cm off the deck edge (deck edge at py +/- 200)
            for fx in (0.30, 0.72):
                xl = PIER_X0 + ln * fx
                # two boxes: the submerged rails/bracket (railing posts stand on the deck above, so they
                # never touch it) and the grab risers (27 cm outboard of the railing line, so they miss it)
                below_ok = clear.is_clear(xl - 25.0, xl + 25.0, min(py + s * 190.0, y_r) - 2.0,
                                          max(py + s * 190.0, y_r) + 2.0, DECK - 100.0, DECK - 2.0,
                                          margin=MARGIN, what=f"ladder base at {xl:.0f},{y_r:.0f}")
                above_ok = clear.is_clear(xl - 25.0, xl + 25.0, y_r - 6.0, y_r + 6.0, DECK - 24.0,
                                          DECK + 100.0, margin=MARGIN, what=f"ladder risers at {xl:.0f},{y_r:.0f}")
                if not (below_ok and above_ok):
                    skip_lad += 1
                    continue
                build_ladder(bt, xl, y_r, py, s, steel)
                n_lad += 1

    k, n = bt.flush()
    L.append(f"built {n} instances in {k} instanced actors: {n_bol} bollards, {n_pile} piles, "
             f"{n_wal} walers, {n_lad} ladders")
    for skipped, name in ((skip_bol, "bollards"), (skip_pile, "piles"),
                          (skip_wal, "walers"), (skip_lad, "ladders")):
        if skipped:
            L.append(f"skipped {skipped} {name} (blocked; see skip lines above)")
    L.append("moves: none (every rebuild keeps its source-transform spot; walers, grab risers, bolts, "
             "collars and bands are additions to those spots)")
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
