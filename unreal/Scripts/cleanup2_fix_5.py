"""cleanup2_fix_5: two park benches 39 m up in the air south of the tower, put down on the park

Ryan (Dec 15): "the city looks like a normal city but with random mistakes: floating pads in the water or in the
sky." ... "snaps it onto ground or a real foundation, adds a connecting road or dock, or if it cannot belong anywhere
lists it in unreal/CLEANUP2_REPORT.md as 'needs a decision' instead of removing it."

Two pltwx benches (frame, seat slats, back slats) were built at height 90 instead of at ground level and hang
38.9 m above the bayfront park lawn at x 2800..3500, y -5100..-4900 (outside the tower plaza). Each bench, all
its parts together, is lowered until it stands on the ground under the lawn.

Changes only the pieces listed in UNITS below (actor label, component, instance number, and the x, y where
cleanup2_survey.py saw it on Dec 15), plus its own cl2f5_ pieces, which it removes and rebuilds each run. A piece that
is no longer at its listed x, y is left alone. Heights are measured in the editor when the script runs, so a second
run finds everything resting and moves nothing. Never touches DIST2_ actors, the tower and office, or the plateau pad.
Nothing is deleted, nothing is saved. Log: cleanup2_fix_5.txt next to this script.

Run in the editor (directly, not through run_batch.ps1: its gate treats any move of an existing piece as a failure):
    py "Scripts/cleanup2_fix_5.py"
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

OWN = "cl2f5_"
# unit id (the survey's group id): [(actor label, component, instance number, x, y)]
UNITS = [
    ('F461', [
        ('pltwx_bench_frame_bench_metal_ParkX_Bar', 'InstancedStaticMesh', 0, 2854, -4937),
        ('pltwx_bench_frame_bench_metal_ParkX_Bar', 'InstancedStaticMesh', 1, 2900, -4952),
        ('pltwx_bench_frame_bench_metal_ParkX_Bar', 'InstancedStaticMesh', 3, 2804, -5089),
        ('pltwx_bench_frame_bench_metal_ParkX_Bar', 'InstancedStaticMesh', 4, 2849, -5104),
        ('pltwx_bench_frame_bench_metal_ParkX_Bar', 'InstancedStaticMesh', 2, 2877, -4945),
        ('pltwx_bench_frame_bench_metal_ParkX_Bar', 'InstancedStaticMesh', 5, 2827, -5097),
        ('pltwx_bench_frame_bench_metal_ParkX_Bar', 'InstancedStaticMesh', 6, 2875, -5028),
        ('pltwx_bench_slat_bench_slat_ParkX_SlatSeat', 'InstancedStaticMesh', 0, 2869, -5026),
        ('pltwx_bench_slat_bench_slat_ParkX_SlatSeat', 'InstancedStaticMesh', 1, 2859, -5023),
        ('pltwx_bench_slat_bench_slat_ParkX_SlatSeat', 'InstancedStaticMesh', 2, 2849, -5020),
        ('pltwx_bench_slat_bench_slat_ParkX_SlatSeat', 'InstancedStaticMesh', 3, 2839, -5016),
        ('pltwx_bench_slat_bench_slat_ParkX_SlatSeat', 'InstancedStaticMesh', 4, 2829, -5013),
        ('pltwx_bench_slat_back_bench_slat_ParkX_SlatBack', 'InstancedStaticMesh', 0, 2875, -5028),
        ('pltwx_bench_slat_back_bench_slat_ParkX_SlatBack', 'InstancedStaticMesh', 1, 2875, -5028),
    ]),
    ('F462', [
        ('pltwx_bench_frame_bench_metal_ParkX_Bar', 'InstancedStaticMesh', 7, 3454, -4937),
        ('pltwx_bench_frame_bench_metal_ParkX_Bar', 'InstancedStaticMesh', 8, 3500, -4952),
        ('pltwx_bench_frame_bench_metal_ParkX_Bar', 'InstancedStaticMesh', 10, 3404, -5089),
        ('pltwx_bench_frame_bench_metal_ParkX_Bar', 'InstancedStaticMesh', 11, 3449, -5104),
        ('pltwx_bench_frame_bench_metal_ParkX_Bar', 'InstancedStaticMesh', 9, 3477, -4945),
        ('pltwx_bench_frame_bench_metal_ParkX_Bar', 'InstancedStaticMesh', 12, 3427, -5097),
        ('pltwx_bench_frame_bench_metal_ParkX_Bar', 'InstancedStaticMesh', 13, 3475, -5028),
        ('pltwx_bench_slat_bench_slat_ParkX_SlatSeat', 'InstancedStaticMesh', 5, 3469, -5026),
        ('pltwx_bench_slat_bench_slat_ParkX_SlatSeat', 'InstancedStaticMesh', 6, 3459, -5023),
        ('pltwx_bench_slat_bench_slat_ParkX_SlatSeat', 'InstancedStaticMesh', 7, 3449, -5020),
        ('pltwx_bench_slat_bench_slat_ParkX_SlatSeat', 'InstancedStaticMesh', 8, 3439, -5016),
        ('pltwx_bench_slat_bench_slat_ParkX_SlatSeat', 'InstancedStaticMesh', 9, 3429, -5013),
        ('pltwx_bench_slat_back_bench_slat_ParkX_SlatBack', 'InstancedStaticMesh', 2, 3475, -5028),
        ('pltwx_bench_slat_back_bench_slat_ParkX_SlatBack', 'InstancedStaticMesh', 3, 3475, -5028),
    ]),
]

# a bench may stand on the lawn or its paving, never on another bench, a canopy or a roof
AVOID = r"bench|canopy|roof|perg|awning|shelter|car|body"


def body(fix):
    for uid, pieces in UNITS:
        fix.drop_unit(uid, pieces, land_on=("terrain", "other"), min_drop=20.0, max_drop=4500.0, avoid=AVOID)


L.run(L.Fix("cleanup2_fix_5", os.path.join(HERE, "cleanup2_fix_5.txt"), OWN), body)
