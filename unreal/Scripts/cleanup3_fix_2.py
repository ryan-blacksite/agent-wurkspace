"""cleanup3_fix_2: the elevated walkway's globe lamps, moved from over the bay onto their own bollards

Ryan (Dec 15): "floating pads in the water or in the sky" ... snap onto ground or a real foundation.

The 84 pbltx_<segment>_bollard_globe_bulb_Sphere actors (two globes each) are the lamp globes of the elevated walkway
loop downtown. They were built without their segment's position: all 168 sit in two rows at y -288 and y 288,
x 1150..22850, 15 m above the tower plaza edge, the bay plaza and the bay. Their bollards
(pbltx_<segment>_bollard_black_Cylinder, two per segment) stand on the walkway at exactly the globes' height.

Each globe is moved sideways onto a bollard of its own segment (height unchanged). A globe is moved only when it is
still on one of the two stray rows; one already on a bollard is left. Nothing is removed. If a segment's bollards are
missing, or the heights don't match, its globes are left alone and logged.
This is the one cleanup3 script that works on the walkway loop: it only puts the walkway's own lamps on it, and
changes nothing else there. Safe to re-run. Nothing is saved.

Run in the editor (directly, not through run_batch.ps1):
    py "Scripts/cleanup3_fix_2.py"
"""
import importlib
import math
import os
import sys

import unreal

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


def one_comp(fix, label):
    a = fix.actor(label)
    if a is None:
        return None, None
    comps = fix.ism_comps(a)
    if not comps or len(comps) != 1:
        fix.log("  %s: expected one instanced mesh, found %s" % (label, "none" if not comps else len(comps)))
        return None, None
    return a, comps[0]


def body(fix):
    for bulb_label, boll_label, x_seen in D.BULBS:
        a, c = one_comp(fix, bulb_label)
        b, bc = one_comp(fix, boll_label)
        if c is None or bc is None:
            fix.skipped += 1
            continue
        posts = [e for e in fix.boxes(bc) if e is not None]
        globes = fix.boxes(c)
        free = list(posts)
        todo = []
        for i, e in enumerate(globes):
            if e is None:
                continue
            on = [p for p in free if math.hypot(p[0] - e[0], p[1] - e[1]) < 8.0]
            if on:
                free.remove(on[0])           # already on a bollard
                fix.resting += 1
                continue
            if abs(abs(e[1]) - 288.0) > 15.0 or abs(e[0] - x_seen) > 30.0:
                fix.log("  %s #%d is at %.0f, %.0f, not on the stray row where the survey saw it: left alone" % (
                    bulb_label, i, e[0], e[1]))
                fix.skipped += 1
                continue
            todo.append((i, e))
        if not todo:
            continue
        if len(todo) > len(free):
            fix.log("  %s: %d globes but %d free bollards: left alone" % (bulb_label, len(todo), len(free)))
            fix.skipped += 1
            continue
        todo.sort(key=lambda t: t[1][1])
        free.sort(key=lambda p: (p[0], p[1]))
        if any(abs(e[2] - p[3]) > 40.0 for (i, e), p in zip(todo, free)):
            fix.log("  %s: globe height does not match the bollard tops: left alone" % bulb_label)
            fix.skipped += 1
            continue
        a.modify()
        c.modify()
        for (i, e), p in zip(todo, free):
            t = c.get_instance_transform(i, True)
            if isinstance(t, (tuple, list)):
                t = t[-1]
            tr = t.translation
            t.translation = unreal.Vector(tr.x + p[0] - e[0], tr.y + p[1] - e[1], tr.z)
            c.update_instance_transform(i, t, True, True, True)
            fix.moved += 1
            fix.log("  %s #%d: moved from (%.0f, %.0f) onto its bollard at (%.0f, %.0f), height %.0f" % (
                bulb_label, i, e[0], e[1], p[0], p[1], e[2]))
        fix.cache.pop(c.get_path_name(), None)


L.run(L.Fix("cleanup3_fix_2", os.path.join(HERE, "cleanup3_fix_2.txt"), "cl3f2_", allow_loop=True, allow_plaza=True),
      body)
