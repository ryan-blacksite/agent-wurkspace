"""cleanup3_fix_3: things in the sky, and the Strip plaza that hangs over its slope

Ryan (Dec 15): "floating pads in the water or in the sky" ... snap onto ground or a real foundation, or remove.

1. The hnex_ rooftop bar (29 actors, 293 pieces) on the neon pad, x 33490..35110, y 8690..9710, hangs 20.5 m above
   the nglx paving with no building under it. Measured when the script runs: if everything under its footprint is
   one flat, clear surface, the whole bar is lowered onto it (a plaza bar); if anything is in the way, or there is
   water or nothing under part of it, the bar is removed.
2. The hwlx_fruit_ bowls (3 actors, 20 pieces) were built at height 0 instead of on their bar tops: 3 to 18 m above
   the pergolas at (-10200, 77970), (-23400, 67170), (-23400, 80970), (-47400, 80370). No bar top is under them, so
   they are removed.
3. The ppnox_ plaza on the Strip (x -25130..-22490, y -55400..-52920) hangs 0.8 to 2 m over a slope. It gets a
   real foundation: a stone base (cl3f3_..._plinth) under its floor slabs, down into the ground. Nothing is moved.

Touches only the actors listed in cleanup3_data.py (HNEX_LABELS, FRUIT_LABELS), each checked against where the survey
saw it, plus its own cl3f3_ pieces, rebuilt each run. Removals are logged and added to the undo list. Safe to
re-run. Nothing is saved. Left alone on purpose: the rtopx_ rooftop gear over lots B-N1 / B-S1 (twin-tower job).

Run in the editor (directly, not through run_batch.ps1):
    py "Scripts/cleanup3_fix_3.py"
"""
import importlib
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else \
    "C:/Projects/wurkit/bridget/agent-wurkspace/unreal/Scripts"
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import cleanup2_lib as L2
import cleanup3_lib as L
import cleanup3_data as D

importlib.reload(L2)
importlib.reload(L)
importlib.reload(D)

OWN = "cl3f3_"
PPNOX_SLABS = ("ppnox_hall_floor_stone_Cube", "ppnox_ter_stone_stone_Cube")


def rooftop_bar(fix):
    core = [l for l in D.HNEX_LABELS if "_own_ext_" not in l]
    labels = list(core)
    for l in D.HNEX_LABELS:                     # its palms and shrubs go with it only if they stand on it
        if l not in core and fix.group_actors("F53 plants", [l], D.HNEX_BOX):
            labels.append(l)
    fix.lower_or_remove_group("F53", labels, D.HNEX_BOX, "rooftop bar in the air with no building under it")


def fruit(fix):
    for label in D.FRUIT_LABELS:
        lst = fix.by_label.get(label) or []
        if not lst:
            fix.log("  %s: not in the level (already removed)" % label)
            continue
        a = fix.actor(label)
        comps = fix.ism_comps(a) if a is not None else None
        if not comps:
            fix.skipped += 1
            continue
        ok = True
        for c in comps:
            for e in fix.boxes(c):
                if e is None:
                    continue
                if not (-5.0 <= e[2] <= 45.0) or fix.blocked(label, e[0], e[1]):
                    fix.log("  %s: a piece at (%.0f, %.0f, %.0f) is not one of the height-0 bowls: left alone" % (
                        label, e[0], e[1], e[2]))
                    ok = False
                    break
            if not ok:
                break
        if ok:
            fix.plan_actor(a, "fruit bowls built at height 0, in the air over the pergolas")
        else:
            fix.skipped += 1


def plaza_base(fix):
    bx = D.PPNOX_BOX
    for label in PPNOX_SLABS:
        a = fix.actor(label)
        comps = fix.ism_comps(a) if a is not None else None
        if not comps:
            fix.skipped += 1
            continue
        n = 0
        for c in comps:
            for i in range(c.get_instance_count()):
                got = fix.box_of(c, i)
                if got is None:
                    continue
                b, fp, _t = got
                if max(fp[2], fp[3]) < 300.0:
                    continue
                if not (bx[0] - 50 <= fp[0] <= bx[1] + 50 and bx[2] - 50 <= fp[1] <= bx[3] + 50) or \
                        fix.blocked(label, fp[0], fp[1]):
                    fix.log("  %s #%d at (%.0f, %.0f) is not in the plaza the survey saw: left alone" % (
                        label, i, fp[0], fp[1]))
                    continue
                zs = [fix.ground_z(x, y, b[5] + 500.0) for x, y in fix.footprint_points(fp, 0.95, True)]
                if any(z is None for z in zs):
                    fix.log("  %s #%d: no ground under part of it: no base built" % (label, i))
                    continue
                lo = min(zs)
                if b[4] - lo < 30.0:
                    fix.resting += 1
                    continue
                hgt = (b[4] - 2.0) - (lo - 60.0)
                yaw = math.degrees(math.atan2(fp[5], fp[4]))
                fix.spawn_box("%s%s_%d_plinth" % (OWN, label, n), fp[0], fp[1], b[4] - 2.0 - hgt * 0.5,
                              fp[2] * 2.0 - 30.0, fp[3] * 2.0 - 30.0, hgt, yaw, "/Game/City/Plazas/M_PLZ_Stone")
                fix.log("  %s #%d: stone base %.0f cm tall under it (ground under it %.0f..%.0f, slab bottom %.0f)" % (
                    label, i, hgt, lo, max(zs), b[4]))
                n += 1


def body(fix):
    fix.clear_own()
    rooftop_bar(fix)
    fruit(fix)
    plaza_base(fix)


L.run(L.Fix("cleanup3_fix_3", os.path.join(HERE, "cleanup3_fix_3.txt"), OWN), body)
