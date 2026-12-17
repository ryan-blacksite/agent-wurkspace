"""cleanup2_fix_3: garden pads hanging over the hillside, put down on a stone base

Ryan (Dec 15): "the city looks like a normal city but with random mistakes: floating pads in the water or in the
sky." ... "snaps it onto ground or a real foundation, adds a connecting road or dock, or if it cannot belong anywhere
lists it in unreal/CLEANUP2_REPORT.md as 'needs a decision' instead of removing it."

Four cl225x_lawn pads, a cl225x_path slab and a cl225x_wall with its cap (x 38800..40250, y -19000..-16750,
the houses east of the neon pad) hang 1.2 to 2 m above the slope. Each is lowered onto the highest point of the
ground under it, so no part is buried, and a stone base (cl2f3_<id>_plinth) fills in below the downhill side.

Changes only the pieces listed in UNITS below (actor label, component, instance number, and the x, y where
cleanup2_survey.py saw it on Dec 15), plus its own cl2f3_ pieces, which it removes and rebuilds each run. A piece that
is no longer at its listed x, y is left alone. Heights are measured in the editor when the script runs, so a second
run finds everything resting and moves nothing. Never touches DIST2_ actors, the tower and office, or the plateau pad.
Nothing is deleted, nothing is saved. Log: cleanup2_fix_3.txt next to this script.

Run in the editor (directly, not through run_batch.ps1: its gate treats any move of an existing piece as a failure):
    py "Scripts/cleanup2_fix_3.py"
"""
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else \
    "C:/Projects/wurkit/bridget/agent-wurkspace/unreal/Scripts"
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import cleanup2_lib as L

importlib.reload(L)

OWN = "cl2f3_"
# unit id (the survey's group id): [(actor label, component, instance number, x, y)]
UNITS = [
    ('F192', [
        ('cl225x_lawn', 'InstancedStaticMesh', 0, 39221, -18440),
    ]),
    ('F193', [
        ('cl225x_lawn', 'InstancedStaticMesh', 1, 39277, -17907),
    ]),
    ('F194', [
        ('cl225x_lawn', 'InstancedStaticMesh', 2, 39362, -17108),
    ]),
    ('F198', [
        ('cl225x_lawn', 'InstancedStaticMesh', 3, 40073, -17126),
    ]),
    ('F216', [
        ('cl225x_wall', 'InstancedStaticMesh', 0, 39364, -18920),
        ('cl225x_wallcap', 'InstancedStaticMesh', 0, 39364, -18920),
    ]),
    ('F416', [
        ('cl225x_path', 'InstancedStaticMesh', 1, 40041, -18584),
    ]),
]


def body(fix):
    fix.clear_own()
    for uid, pieces in UNITS:
        fix.settle_on_terrain(uid, pieces, rest="high", plinth_material="/Game/City/Plazas/M_PLZ_Stone",
                              max_drop=600.0)


L.run(L.Fix("cleanup2_fix_3", os.path.join(HERE, "cleanup2_fix_3.txt"), OWN), body)
