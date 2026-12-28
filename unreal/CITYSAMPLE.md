# City Sample test block

One downtown block rebuilt with Epic's free City Sample (PCG), in the test level `L_Downtown_CitySample_Test` only.
The main level (`Floor1`) isn't touched.

## This PC (Dec 27, 2026)
- CPU: AMD Ryzen 9 3900X, 12 cores / 24 threads
- RAM: 64 GB fitted (63.9 GB usable)
- Graphics card: NVIDIA GeForce RTX 2080 Ti, 11 GB video memory (about 2.6 GB in use before Unreal opened)
- Free disk: C: 602 GB, G: 572 GB, D: 28 GB (before the download)
- That meets the 12 cores / 64 GB / 8 GB line, so small generation bounds aren't required. One block is still a small bound.

## Engine
- Our project uses Unreal 5.8 (5.8.4 installed), which is the version City Sample is built for.

## Where Epic's files come from
- City Sample by Epic Games, free on Fab: https://www.fab.com/listings/4898e707-7855-404b-af0e-a505ee690e68
- Fab Standard License. The listing says "Allows usage with AI: Yes" (checked Dec 27, 2026; last updated Dec 10, 2026).
- Downloaded with the Epic Games Launcher for 5.8 to `C:/EpicSamples`, outside every repo and OneDrive.
- Epic's files are git-ignored. Only our scripts and notes are committed.

## Target pictures (27 Dec 2026)

`L_CitySamplePCG_Demo` could not be used for the target shots on this PC:

| Run | Size | Result |
|---|---|---|
| 1 | full city | The Terrain graph is one graphics job over 3 km x 3 km. It ran past Windows' 2 second limit, and the driver reset and closed the editor. |
| 2 | about 700 m, no terrain | All 8 graphs run finished with no driver reset. The PC then ran short of memory and our guard closed the editor before any shot. |
| 3 | about 450 m, no terrain | Finished, lowest free memory 9.7 GB. Streets were under Epic's sea because terrain was skipped, and no city buildings were made. |

Raising Windows' graphics time limit (a registry change and a reboot) might let the full demo run. Not done.

The three target shots come from Epic's other example map instead, `CitySample_Generator_steps`. Epic saved it already
generated: flat, about 1 km across, 190,292 building pieces. Script: `Scripts/citysample/shoot_example.py`.
Pictures (this PC only): `C:/EpicSamples/out/target_1.png` to `target_3.png`.

About half of Epic's building styles are old ornate stone, so our block needs a fixed list of modern styles.

## The block (28 Dec 2026)

Block A-S1, southwest of the office tower, in `L_Downtown_CitySample_Test` only.

- **Graphs run:** copies of Epic's Ground and Buildings steps. Buildings includes the rooftops.
- **Graphs not run:** Roads and Lots. Our own streets were kept so they match the next blocks, and the lots were drawn by hand.
- **Buildings:** north (black glass, asked for 150 m, Epic style CHJ), southwest (white fins and glass, SFD), southeast (white and dark
  bands, SFE).
- **Ground:** Epic's paving is trimmed to the block line. Its sidewalks, kerbs, lamps and parked cars are not used (the cars came out grey:
  their materials need files that are not in the plugin). 56 small street pieces stand on our own sidewalk.
- **Moved, not deleted:** the block's old look-only pieces, including the 244 m glass tower `towx_A_S1`, are 2 km below ground. Every move is
  listed in `Saved/citysample/build/parked.json`, `parked2.json` and `places.json`.

### Places you can walk into

| Place | Where | Inside |
|---|---|---|
| Northline Coffee | north building, axis road | counter, menu boards, window bar, tables |
| Axis House | north building, axis road | lobby: reception desk, sofas, lift doors (they do not open) |
| White Fin | southwest building, south street | shop: shelves, displays, cash desk |
| South Row Books | southeast building, south street | shop: shelves, displays, cash desk |

The Paseo shops and the kiosk on the west side were already there and are unchanged. The upper floors of the new buildings are shells.

### Checks

- Main level against test level, every actor (33,145) and every instanced piece (1,490,949): only the 64 labels we moved on purpose differ. The
  office tower, twin towers, skybridges and podiums are identical. (`compare_levels.py`)
- A person-sized shape swept through each of the four doors meets nothing, stands on a solid floor and is stopped at the back of the room.
- Epic's fronts do not stop anyone by themselves, so invisible walls stand behind them. The middle of all 12 building sides was tested and stops you.
  The invisible arcade columns were placed by eye from pictures.
- Not done: walking round it in the running game.

### Frame rate: not measured

The PC was locked during the later runs, and the editor's view does not draw properly then (every camera read about 14 ms in both levels).
Off-screen drawing and a capture camera did not fix it. Two earlier runs gave numbers that differ by camera, but were not taken under controlled conditions:

| Camera | Before (21:55) | After (00:05) |
|---|---|---|
| 1 | 54 | 28 |
| 2 | 31 | 31 |
| 3 | 35 (older camera position) | 35 |
| 4 | 66 | 36 |
| 5 | 57 | 24 |
| 6 | 69 | 10 |

Treat this as a warning that the block may be slower, not as a result. To measure, unlock the PC and run `shots.py` with `CITYSAMPLE_NOPICS=1`
on both levels (`CITYSAMPLE_LEVEL_PATH=/Game/Maps/Floor1` for the main one).

### Scripts (`Scripts/citysample/`)

`ue.sh <script>` runs one with a memory guard. Order: `make_level.py`, `build_block.py`, `fix_block.py`, `places.py`, `shots.py`, `compare_levels.py`.
The level was built in steps while the scripts were being fixed; the whole chain has not been rerun from an empty start.
Pictures (this PC only): `unreal/Saved/citysample/shots/before_after.jpg` and `walk_in_places.jpg`.
