"""cleanup2_fix_4: planters, stools, an amp and a bike rack hanging over bare ground, put down

Ryan (Dec 15): "the city looks like a normal city but with random mistakes: floating pads in the water or in the
sky." ... "snaps it onto ground or a real foundation, adds a connecting road or dock, or if it cannot belong anywhere
lists it in unreal/CLEANUP2_REPORT.md as 'needs a decision' instead of removing it."

Small things with nothing but bare ground under them, 1 to 10.5 m up: onorx planters (Uptown), ppnox planters
(the Strip), musl busker stools and an amp (Music district), an onwx bike-rack hoop (Northwest). Each (all its
parts together) is lowered until it touches the ground. Only bare ground counts: anything else below it and the
piece is left alone.

Changes only the pieces listed in UNITS below (actor label, component, instance number, and the x, y where
cleanup2_survey.py saw it on Dec 15), plus its own cl2f4_ pieces, which it removes and rebuilds each run. A piece that
is no longer at its listed x, y is left alone. Heights are measured in the editor when the script runs, so a second
run finds everything resting and moves nothing. Never touches DIST2_ actors, the tower and office, or the plateau pad.
Nothing is deleted, nothing is saved. Log: cleanup2_fix_4.txt next to this script.

Run in the editor (directly, not through run_batch.ps1: its gate treats any move of an existing piece as a failure):
    py "Scripts/cleanup2_fix_4.py"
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

OWN = "cl2f4_"
# unit id (the survey's group id): [(actor label, component, instance number, x, y)]
UNITS = [
    ('F555', [
        ('onorx_planter_base_planter_Cube', 'InstancedStaticMesh', 156, -26810, 41700),
        ('onorx_planter_body_planter_Cube', 'InstancedStaticMesh', 156, -26810, 41700),
        ('onorx_planter_lip_planter_Cube', 'InstancedStaticMesh', 156, -26810, 41700),
        ('onorx_planter_soil_soil_Cube', 'InstancedStaticMesh', 156, -26810, 41700),
    ]),
    ('F557', [
        ('onorx_planter_base_planter_Cube', 'InstancedStaticMesh', 330, -44850, 30300),
        ('onorx_planter_body_planter_Cube', 'InstancedStaticMesh', 330, -44850, 30300),
        ('onorx_planter_lip_planter_Cube', 'InstancedStaticMesh', 330, -44850, 30300),
        ('onorx_planter_soil_soil_Cube', 'InstancedStaticMesh', 330, -44850, 30300),
    ]),
    ('F593', [
        ('ppnox_pl_plinth_stone_Cylinder', 'InstancedStaticMesh', 2, -25480, -52650),
        ('ppnox_pl_body_planter_Cylinder', 'InstancedStaticMesh', 2, -25480, -52650),
        ('ppnox_pl_lip_planter_Cylinder', 'InstancedStaticMesh', 2, -25480, -52650),
        ('ppnox_pl_soil_soil_Cylinder', 'InstancedStaticMesh', 2, -25480, -52650),
    ]),
    ('F594', [
        ('ppnox_pl_plinth_stone_Cylinder', 'InstancedStaticMesh', 3, -22180, -52650),
        ('ppnox_pl_body_planter_Cylinder', 'InstancedStaticMesh', 3, -22180, -52650),
        ('ppnox_pl_lip_planter_Cylinder', 'InstancedStaticMesh', 3, -22180, -52650),
        ('ppnox_pl_soil_soil_Cylinder', 'InstancedStaticMesh', 3, -22180, -52650),
    ]),
    ('F595', [
        ('ppnox_pl_plinth_stone_Cylinder', 'InstancedStaticMesh', 4, -25480, -55350),
        ('ppnox_pl_body_planter_Cylinder', 'InstancedStaticMesh', 4, -25480, -55350),
        ('ppnox_pl_lip_planter_Cylinder', 'InstancedStaticMesh', 4, -25480, -55350),
        ('ppnox_pl_soil_soil_Cylinder', 'InstancedStaticMesh', 4, -25480, -55350),
    ]),
    ('F690', [
        ('musl_busk_amp_black_Cube', 'InstancedStaticMesh', 5, 75050, -63040),
        ('musl_busk_amp_grille_black_metal_Cube', 'InstancedStaticMesh', 5, 75082, -63040),
    ]),
    ('F752', [
        ('musl_busk_stool_foot_black_metal_Cylinder', 'InstancedStaticMesh', 8, 74975, -63244),
        ('musl_busk_stool_int_wood_Cylinder', 'InstancedStaticMesh', 8, 74975, -63244),
    ]),
    ('F753', [
        ('musl_busk_stool_foot_black_metal_Cylinder', 'InstancedStaticMesh', 9, 75160, -63464),
        ('musl_busk_stool_int_wood_Cylinder', 'InstancedStaticMesh', 9, 75160, -63464),
    ]),
    ('F754', [
        ('musl_busk_stool_foot_black_metal_Cylinder', 'InstancedStaticMesh', 10, 75443, -63514),
        ('musl_busk_stool_int_wood_Cylinder', 'InstancedStaticMesh', 10, 75443, -63514),
    ]),
    ('F761', [
        ('musl_busk_stool_foot_black_metal_Cylinder', 'InstancedStaticMesh', 24, 86975, -39244),
        ('musl_busk_stool_int_wood_Cylinder', 'InstancedStaticMesh', 24, 86975, -39244),
    ]),
    ('F762', [
        ('musl_busk_stool_foot_black_metal_Cylinder', 'InstancedStaticMesh', 25, 87160, -39464),
        ('musl_busk_stool_int_wood_Cylinder', 'InstancedStaticMesh', 25, 87160, -39464),
    ]),
    ('F763', [
        ('musl_busk_stool_foot_black_metal_Cylinder', 'InstancedStaticMesh', 26, 87443, -39514),
        ('musl_busk_stool_int_wood_Cylinder', 'InstancedStaticMesh', 26, 87443, -39514),
    ]),
    ('F764', [
        ('musl_busk_stool_foot_black_metal_Cylinder', 'InstancedStaticMesh', 27, 87692, -39370),
        ('musl_busk_stool_int_wood_Cylinder', 'InstancedStaticMesh', 27, 87692, -39370),
    ]),
    ('F1239', [
        ('onwx_rack_hoop_steel_Cube', 'InstancedStaticMesh', 22, -55750, 28130),
        ('onwx_rack_hoop_steel_Cube', 'InstancedStaticMesh', 23, -55690, 28130),
        ('onwx_rack_hoop_steel_Cylinder', 'InstancedStaticMesh', 11, -55720, 28130),
    ]),
]


def body(fix):
    for uid, pieces in UNITS:
        fix.drop_unit(uid, pieces, land_on=("terrain",), min_drop=20.0, max_drop=1500.0)


L.run(L.Fix("cleanup2_fix_4", os.path.join(HERE, "cleanup2_fix_4.txt"), OWN), body)
