"""cleanup2_fix_1: coast houses hanging in the air, put down on the ground

Ryan (Dec 15): "the city looks like a normal city but with random mistakes: floating pads in the water or in the
sky." ... "snaps it onto ground or a real foundation, adds a connecting road or dock, or if it cannot belong anywhere
lists it in unreal/CLEANUP2_REPORT.md as 'needs a decision' instead of removing it."

The bay_coast_coast_house_a / _b / _c houses were placed on the old hills. The land under many of them was
graded lower later, so they now hang 1.4 to 13.5 m above it (west of downtown, x -53000..-43000, y 11000..21000,
and the north-east bay shore, x 27000..35000, y 36000..42000). Each listed house is lowered until it sits in the
ground on its uphill side, and a concrete plinth (cl2f1_<id>_plinth) closes the gap on the downhill side.
A house is left alone, and logged as needing a decision, when anything but bare ground is under it (a street, a
car, another job's paving) or when another job has put a roof on it.

Changes only the pieces listed in UNITS below (actor label, component, instance number, and the x, y where
cleanup2_survey.py saw it on Dec 15), plus its own cl2f1_ pieces, which it removes and rebuilds each run. A piece that
is no longer at its listed x, y is left alone. Heights are measured in the editor when the script runs, so a second
run finds everything resting and moves nothing. Never touches DIST2_ actors, the tower and office, or the plateau pad.
Nothing is deleted, nothing is saved. Log: cleanup2_fix_1.txt next to this script.

Run in the editor (directly, not through run_batch.ps1: its gate treats any move of an existing piece as a failure):
    py "Scripts/cleanup2_fix_1.py"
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

OWN = "cl2f1_"
# unit id (the survey's group id): [(actor label, component, instance number, x, y)]
UNITS = [
    ('F42a', [
        ('bay_coast_coast_house_a', 'InstancedStaticMesh', 9, -51186, 20681),
    ]),
    ('F42b', [
        ('bay_coast_coast_house_a', 'InstancedStaticMesh', 0, -51365, 20233),
    ]),
    ('F47a', [
        ('bay_coast_coast_house_a', 'InstancedStaticMesh', 1, -45967, 17645),
    ]),
    ('F47b', [
        ('bay_coast_coast_house_a', 'InstancedStaticMesh', 50, -46119, 17243),
    ]),
    ('F54a', [
        ('bay_coast_coast_house_b', 'InstancedStaticMesh', 1, -51877, 18882),
    ]),
    ('F54b', [
        ('bay_coast_coast_house_b', 'InstancedStaticMesh', 5, -51710, 19334),
    ]),
    ('F57', [
        ('bay_coast_coast_house_a', 'InstancedStaticMesh', 4, -52651, 16601),
    ]),
    ('F58', [
        ('bay_coast_coast_house_b', 'InstancedStaticMesh', 3, -48120, 18471),
    ]),
    ('F60', [
        ('bay_coast_coast_house_c', 'InstancedStaticMesh', 4, 31977, 37440),
    ]),
    ('F82', [
        ('bay_coast_coast_house_c', 'InstancedStaticMesh', 5, 34822, 38002),
    ]),
    ('F83', [
        ('bay_coast_coast_house_a', 'InstancedStaticMesh', 49, -50540, 18896),
    ]),
    ('F84', [
        ('bay_coast_coast_house_a', 'InstancedStaticMesh', 41, -45432, 12173),
    ]),
    ('F86', [
        ('bay_coast_coast_house_b', 'InstancedStaticMesh', 10, 32437, 40057),
    ]),
    ('F87', [
        ('bay_coast_coast_house_b', 'InstancedStaticMesh', 9, 30651, 38533),
    ]),
    ('F96', [
        ('bay_coast_coast_house_c', 'InstancedStaticMesh', 6, 27533, 40819),
    ]),
    ('F97', [
        ('bay_coast_coast_house_a', 'InstancedStaticMesh', 17, 28895, 41266),
    ]),
    ('F98', [
        ('bay_coast_coast_house_a', 'InstancedStaticMesh', 44, -43790, 19956),
    ]),
    ('F103', [
        ('bay_coast_coast_house_a', 'InstancedStaticMesh', 3, -44298, 18803),
    ]),
    ('F110', [
        ('bay_coast_coast_house_a', 'InstancedStaticMesh', 7, -51460, 16225),
    ]),
    ('F112', [
        ('bay_coast_coast_house_c', 'InstancedStaticMesh', 0, -50011, 16733),
    ]),
    ('F113', [
        ('bay_coast_coast_house_a', 'InstancedStaticMesh', 42, -44927, 17246),
    ]),
    ('F121', [
        ('bay_coast_coast_house_b', 'InstancedStaticMesh', 19, -46694, 11642),
    ]),
    ('F122', [
        ('bay_coast_coast_house_a', 'InstancedStaticMesh', 15, 28170, 41764),
    ]),
    ('F126', [
        ('bay_coast_coast_house_a', 'InstancedStaticMesh', 2, -49067, 19328),
    ]),
    ('F128', [
        ('bay_coast_coast_house_a', 'InstancedStaticMesh', 6, -44619, 18027),
    ]),
    ('F130', [
        ('bay_coast_coast_house_a', 'InstancedStaticMesh', 5, -45489, 18842),
    ]),
]


def body(fix):
    fix.clear_own()
    for uid, pieces in UNITS:
        fix.settle_on_terrain(uid, pieces, rest="low", plinth_material="/Game/City/Plazas/M_PLZ_Concrete",
                              max_drop=3000.0)


L.run(L.Fix("cleanup2_fix_1", os.path.join(HERE, "cleanup2_fix_1.txt"), OWN), body)
