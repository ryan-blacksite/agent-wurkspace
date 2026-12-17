"""cleanup3_fix_7: exact duplicates (the same piece twice at the same spot)

Ryan (Dec 15): duplicates (155 pairs in the survey) ... remove junk level actors.

What the 155 pairs are:
- The ring-2 road job ran twice: 25 r2rdx_ labels exist as two actors each with the same pieces (about 37,000
  pieces: asphalt, kerbs, walks, paint, drains). One copy of each goes.
- The canal wall stones exist under two names: wallx_stones0..7 / wallx_coping and ncanx_wall_stones0..7 /
  ncanx_wall_coping (about 4,300 pieces). The ncanx_ ones are kept, their wallx_ twins go.
- 53 actors hold the same piece twice (benches, grates, window panes, rail posts: about 1,000 pieces). The second of
  each goes.
The rest of the pairs are two different things sharing a box on purpose (a table top and its brass rim, glass in
front of a lit panel, an LED strip on its rail) and are left alone.

A piece is removed only when another piece with the same mesh, the same material and the same position, rotation
and size (to 1 cm) stays in place, so nothing visible changes; this is checked piece by piece when the script runs,
for the labels listed in cleanup3_data.py (DUP_TWICE, DUP_CROSS, DUP_SAME) only. An actor left with no pieces is
removed. Removals are logged per label in the .txt (count and area) and one by one in the undo list. Safe to
re-run. Nothing is saved.

Run in the editor (directly, not through run_batch.ps1):
    py "Scripts/cleanup3_fix_7.py"
"""
import importlib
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


def key_of(mesh, mat, t):
    if isinstance(t, (tuple, list)):
        t = t[-1]
    tr = t.translation
    ro = t.rotation.rotator()
    sc = t.scale3d
    return (mesh, mat, round(tr.x), round(tr.y), round(tr.z), round(ro.pitch, 1) % 360.0, round(ro.yaw, 1) % 360.0,
            round(ro.roll, 1) % 360.0, round(sc.x, 3), round(sc.y, 3), round(sc.z, 3))


def dedupe(fix, keep_label, drop_label):
    """Keeps the first of every set of identical pieces: actors labelled keep_label first, then drop_label."""
    actors = []
    for label in (keep_label, drop_label):
        if label.startswith(("DIST2_", "TWIN_")):
            return 0
        for a in sorted(fix.by_label.get(label) or [], key=lambda q: q.get_path_name()):
            if a not in actors:
                actors.append(a)
    seen = set()
    n = 0
    for a in actors:
        comps = fix.ism_comps(a)
        if comps is None:
            fix.log("  REFUSED %s: office or tower mesh" % a.get_actor_label())
            continue
        for c in sorted(comps, key=lambda q: q.get_name()):
            mesh = c.static_mesh.get_path_name()
            mat = fix._mat(c)
            for i in range(c.get_instance_count()):
                k = key_of(mesh, mat, c.get_instance_transform(i, True))
                if k in seen:
                    if fix.plan_instance(a, c, i, "exact copy of a %s piece at the same spot" % keep_label):
                        n += 1
                else:
                    seen.add(k)
    if n:
        fix.log("  %s%s: %d exact copies to remove" % (drop_label, "" if keep_label == drop_label else
                                                      " (twin of %s)" % keep_label, n))
    return n


def body(fix):
    total = 0
    for label in D.DUP_TWICE + D.DUP_SAME:
        fix.quiet.add(label)
        total += dedupe(fix, label, label)
    for keep, drop in D.DUP_CROSS:
        fix.quiet.add(drop)
        fix.quiet.add(keep)
        total += dedupe(fix, keep, drop)
    fix.log("  duplicates: %d exact copies to remove" % total)


L.run(L.Fix("cleanup3_fix_7", os.path.join(HERE, "cleanup3_fix_7.txt"), "cl3f7_"), body)
