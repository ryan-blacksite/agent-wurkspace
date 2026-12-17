"""twin_b_padcut: OPTIONAL, NOT in twin_order.txt, needs Ryan's OK. Opens the two lots' ground pads so the
garage ramps of the twin towers can be seen going down.

Why: twin_a_parking.py builds four real ramps from the ground floor down to basement B1, in wells that
twin_a_podium.py leaves open in the ground floor. But each lot still has its own ground pad from the street-grid
job: one instance of gridx_lot_pad per lot, a 90 x 90 m sheet 1 cm thick at z -3800..-3799 (twin_survey.json).
It lies across the wells 19 cm below the floor and hides the ramps. A sheet can't be cut, so the only way to
open the wells is to remove those two instances. RULES.md rule 2 says never change another job's actor, so this
is not done without Ryan saying so.

What it does: finds the gridx_lot_pad instances whose bounds are the lot rectangles of B-N1 and B-S1 (centre
within 50 cm, 90 x 90 m, at most 30 cm thick) and removes those two instances only. Every other lot pad in the
city stays. It refuses to run unless the twin podium base (TWIN_POD_ ... _base_ ...) is in the level, because
that slab, which covers the whole lot at z -3799..-3781.5 with the wells left open, is what replaces the pad as
the lot's ground. Each removed instance's transform is logged in twin_b_padcut.txt so it can be put back with
add_instance. Safe to re-run (finds nothing). Nothing is saved.

Run:  py "Scripts/twin_b_padcut.py"     Log: twin_b_padcut.txt
"""
import importlib
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import twin_kit as K  # noqa: E402
importlib.reload(K)

PAD = "gridx_lot_pad"
LOT_RECTS = {
    "B-N1": (K.LOT_X0, K.LOT_X1, K.AXIS_HALF, K.AXIS_HALF + K.LOT_D),
    "B-S1": (K.LOT_X0, K.LOT_X1, -K.AXIS_HALF - K.LOT_D, -K.AXIS_HALF),
}
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def lot_of(lo, hi):
    for name, (x0, x1, y0, y1) in LOT_RECTS.items():
        if (abs(lo.x - x0) < 50.0 and abs(hi.x - x1) < 50.0 and abs(lo.y - y0) < 50.0 and abs(hi.y - y1) < 50.0
                and hi.z - lo.z < 30.0):
            return name
    return None


def run():
    actors = list(eas.get_all_level_actors())
    if not any(a.get_actor_label().startswith(K.ROOT + "POD_") and "_base_" in a.get_actor_label() for a in actors):
        raise RuntimeError("the twin podium base is not in the level: run twin_a_podium.py first (nothing changed)")
    n = 0
    for a in actors:
        if a.get_actor_label() != PAD:
            continue
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            sm = c.static_mesh
            if sm is None:
                continue
            bb = sm.get_bounding_box()
            hits = []
            for i in range(c.get_instance_count()):
                tr = c.get_instance_transform(i, True)
                p0, p1 = tr.transform_location(bb.min), tr.transform_location(bb.max)
                lo = unreal.Vector(min(p0.x, p1.x), min(p0.y, p1.y), min(p0.z, p1.z))
                hi = unreal.Vector(max(p0.x, p1.x), max(p0.y, p1.y), max(p0.z, p1.z))
                lot = lot_of(lo, hi)
                if lot:
                    hits.append((i, lot, tr, lo, hi))
            if not hits:
                continue
            a.modify()
            c.modify()
            for i, lot, tr, lo, hi in sorted(hits, key=lambda h: -h[0]):
                loc, rot, sc = tr.translation, tr.rotation.rotator(), tr.scale3d
                K.log(f"removed {PAD} instance {i} on {lot}: box x {lo.x:.0f}..{hi.x:.0f}, y {lo.y:.0f}..{hi.y:.0f}, "
                      f"z {lo.z:.1f}..{hi.z:.1f}; to put it back: add_instance(Transform(location=({loc.x:.2f}, "
                      f"{loc.y:.2f}, {loc.z:.2f}), rotation=(roll {rot.roll:.2f}, pitch {rot.pitch:.2f}, yaw "
                      f"{rot.yaw:.2f}), scale=({sc.x:.4f}, {sc.y:.4f}, {sc.z:.4f})), world space)")
                c.remove_instance(i)
                n += 1
    K.log(f"twin_b_padcut: {n} lot pad instances removed (expected 2 on the first run, 0 after)")


try:
    run()
except Exception:  # noqa: BLE001
    K.log("ERROR\n" + traceback.format_exc())
K.write_log(__file__)
