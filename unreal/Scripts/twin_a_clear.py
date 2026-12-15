"""twin_a_clear: clear the junk off the two twin-tower lots (blocks B-N1 and B-S1) before the towers are built.

Ryan (Dec 15): the towers go "on the two empty paved downtown lots ... using the full lot size"; junk sitting inside
the two lots (the small boxes, the dirt) may be removed, logged with label and location.

What twin_survey.py found on the lots (the old walk-in towers of job 17 are already gone):
- rtopx_*: rooftop plant of the old towers, left hanging in mid-air (a water tank at z 12168..12516 on B-N1, an
  HVAC unit and two fans at z 8748..8880 on B-S1): inside the new towers' floors.
- carx_*: cars parked on the bare lot pads (rows at y +-2010..2790 and up to y 7590 on B-N1).
- treex_*: three trees standing on the pads (two on B-N1, one on B-S1) with their grates.
- plzx_*: one 20 m pocket plaza in the north-west corner of B-N1 (paving, planters, shrubs, bollards, trees).
- nl332x_*: the bare lots' own night lighting: 8 poles and 4 bollard lights per lot, and their point lights.
- pkdx_B-S1_*: two orphan point lights of a parking structure that was never built there.

What it does: removes ONLY pieces of those six label families whose centre lies inside one of the two lot
rectangles (cars: inside the lot grown by 3 m, so a car straddling the pad edge goes whole, not in halves).
Instanced pieces are removed one instance at a time; the same actors' pieces elsewhere in the city stay. An actor
is destroyed only when every piece it had was on the lots. Street trees (trafx_), sidewalk cafes (pscfx_),
planters (hbzx_), the lot pads (gridx_), the streets and the elevated walkway (pbltx_) are not touched.
Every removal is logged with its label and location in twin_a_clear.txt. Safe to re-run (finds nothing).

Run:  py "Scripts/twin_a_clear.py"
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

LOT_RECTS = {
    "B-N1": (K.LOT_X0, K.LOT_X1, K.AXIS_HALF, K.AXIS_HALF + K.LOT_D),
    "B-S1": (K.LOT_X0, K.LOT_X1, -K.AXIS_HALF - K.LOT_D, -K.AXIS_HALF),
}
# label prefix -> how far outside the lot rectangle a piece's centre may be and still count as the lot's
FAMILIES = {"rtopx_": 0.0, "carx_": 300.0, "treex_": 0.0, "plzx_": 0.0, "nl332x_": 0.0, "pkdx_B-S1_": 0.0}
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def lot_of(x, y, grow):
    for name, (x0, x1, y0, y1) in LOT_RECTS.items():
        if x0 - grow <= x <= x1 + grow and y0 - grow <= y <= y1 + grow:
            return name
    return None


def run():
    removed = {}
    n_inst = n_act = 0
    for a in list(eas.get_all_level_actors()):
        label = a.get_actor_label()
        if label.startswith(K.ROOT):
            continue
        grow = None
        for pre, g in FAMILIES.items():
            if label.startswith(pre):
                grow = g
                break
        if grow is None:
            continue
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if not comps:
            loc = a.get_actor_location()
            lot = lot_of(loc.x, loc.y, grow)
            if lot:
                K.log(f"removed {label} ({a.get_class().get_name()}) at ({loc.x:.0f}, {loc.y:.0f}, {loc.z:.0f}) on {lot}")
                removed[label] = removed.get(label, 0) + 1
                eas.destroy_actor(a)
                n_act += 1
            continue
        left = 0
        took = 0
        for c in comps:
            sm = c.static_mesh
            if isinstance(c, unreal.InstancedStaticMeshComponent):
                if sm is None:
                    continue
                bb = sm.get_bounding_box()
                mid = unreal.Vector((bb.min.x + bb.max.x) / 2.0, (bb.min.y + bb.max.y) / 2.0, (bb.min.z + bb.max.z) / 2.0)
                hits = []
                count = c.get_instance_count()
                for i in range(count):
                    p = c.get_instance_transform(i, True).transform_location(mid)
                    lot = lot_of(p.x, p.y, grow)
                    if lot:
                        hits.append((i, p, lot))
                if hits:
                    a.modify()
                    c.modify()
                    for i, p, lot in sorted(hits, key=lambda h: -h[0]):
                        c.remove_instance(i)
                        K.log(f"removed {label} piece at ({p.x:.0f}, {p.y:.0f}, {p.z:.0f}) on {lot}")
                    took += len(hits)
                left += count - len(hits)
            else:
                o, e = unreal.SystemLibrary.get_component_bounds(c)[:2]
                lot = lot_of(o.x, o.y, grow)
                if lot:
                    took += 1
                    a.modify()
                    c.modify()
                    c.set_visibility(False, True)
                    c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
                    K.log(f"removed {label} piece at ({o.x:.0f}, {o.y:.0f}, {o.z:.0f}) on {lot}")
                else:
                    left += 1
        if took:
            removed[label] = removed.get(label, 0) + took
            n_inst += took
            if left == 0:
                eas.destroy_actor(a)
                n_act += 1
                K.log(f"  {label}: every piece was on the lots, actor destroyed")
    K.log(f"twin_a_clear: {n_inst} pieces removed from {len(removed)} labels, {n_act} whole actors destroyed")
    for label in sorted(removed):
        K.log(f"  {label}: {removed[label]}")
    if not removed:
        K.log("nothing to clear (already clean)")


try:
    run()
except Exception:  # noqa: BLE001
    K.log("ERROR\n" + traceback.format_exc())
K.write_log(__file__)
