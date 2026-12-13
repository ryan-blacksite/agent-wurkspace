# Job 21 `city_growth`: landscape grading for ring 1 / ring 2

Ryan's go-ahead: Dec 13. Done on the PC editor. The landscape and the coast mesh are already changed and saved;
these scripts are the record and the way to redo or undo it. Working files go to `unreal/Saved/Grade/`
(or `$GRADE_DIR`), never into the repo.

## What it did
- Flattened the outskirts (rect x -115330..-7330, y -97500..85500, minus the downtown core) to a smooth grid of
  nodes on the 120 m block pitch. Max 5% slope (10% in Hillside, x <= -53830, y 60000..84000). Every block in every
  district now has under 6 m fall (Hillside under 12 m). Ground never goes below z -3800.
- Downtown was only cut where hill poked through (to z -3820), never filled.
- Paseo, River Walk and bay edge untouched (locked nodes). Anything built that isn't a re-runnable job prefix is
  kept: the grade blends back to its ground within 15 m. A 250 m wavy fade outside the rect back to the old hills.
- Change is in the landscape's BASE edit layer only (the two upper layers that shape the HQ disc are untouched).
- `SM_Bay_CoastTerrain` sunk to 2 m under the new ground where it overlapped the grade (11,852 of 36,560
  vertices, 400 m fade, tapers toward the bay). The hill under the `promx_` gardens is kept.

## Order
1. `grade_a.py` (editor, run twice): heights.bin + boxes.json.
2. `base_export.py` (editor): base layer alone -> base.bin.
3. `grade_b.py` (plain python + numpy): graded.bin / graded.png / preview.png, stats in grade_b.txt.
4. `grade_c.py <png>` then `grade_c.py <png> IMPORT` (editor): draw, verify every sample, import to the base layer.
5. `coast_orig.py` (editor, needs the original mesh copied to /Game/GradeTmp): coast_orig_verts.json.
6. `coast_plan.py` (numpy): coast_newz.json. 7. `coast_grade2.py again` (editor): rebuild + save the mesh.
8. Re-run `out_terrain.py` and the district jobs (their prefixes are "movable" in grade_b).

## Undo
Import `original_base.png` with `grade_c.py original_base.png IMPORT`; revert
`unreal/Content/Bay/Meshes/SM_Bay_CoastTerrain.uasset` from git. Both originals are kept on the PC under Saved/Grade.
