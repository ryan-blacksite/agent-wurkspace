"""Job 23, city_bldg_types: more real, walk-in building types for the city (label prefix bldk_, folder City/RealBuildings,
new assets in /Game/City/RealBuildings, names M_RBT_* / MI_RBT_*).

Ryan (Dec 10): "I feel like we need to copy our building in a few places, but change the exterior look slightly, and
alert the numbers of floors. That way we can have office spaces all over. And i can replace a sky scrapper quickly with
our real building and more tenants. I also think we need some other real building options."
Ryan (Dec 12): "I also think we need some other real building options."
Job 22 (city_hq_kit.py) did the first part (our HQ tower, four looks, any number of floors). This job is "other real
building options": three more kinds of enterable, empty, lit building, built with building_kit.py / building_types.py:
    "midrise"      6..12 floors, 50 x 35 m. Pale stone grid facade with deep-set windows (not all glass), a
                   stone base, a double-height glazed entrance with a real open doorway and a deep name canopy, lift
                   core + stair, empty lit floors, rooftop terrace with planters and a glazed pavilion. Cool whites,
                   greys and dark metal replace the inherited warm masonry and bronze colors.
    "retail"       2-3 storeys (floors 3..4: the ground storey is 7.6 m), 70 x 50 m. A ring of 16 shop units on the
                   ground floor (front, both sides, back), each with its own glass shopfront and an open doorway, a lit
                   sign band with an invented shop name, a neutral awning, an empty lit interior (floor, ceiling,
                   white walls). A central entrance hall with a name canopy opens into a lit concourse with the lift
                   core and stair up to an upper floor of 5 larger units (open doorways, TO LET). Roof: plant and a
                   terrace (deck, planters, pergola, tables). Both inherited variants use the neutral city palette.
    "residential"  10..20 floors, 44 x 28 m. Pale render or light stone, a projecting balcony with a glass balustrade
                   and a dark metal soffit for every apartment on every floor, a residents' lobby with a dark canopy,
                   lift core + stair, each floor split by a corridor into apartments with
                   open doorways, a roof garden (lawn, planters, trees, pergola).
Walk-in standard (the kit's): a real open doorway (checked with line traces), slabs every 380 cm with collision and core
holes, a walkable stair that reaches the roof, panes with collision behind the glass, lit ceilings, an AVAILABLE / TO LET
plaque. Counts stay low: every repeated piece is an instance of one actor per part.

Where: every city_plan.REAL_BUILDINGS entry whose kind is midrise / retail / residential (kind hq is job 22's, logged and
skipped). Entries added by this job:
    B-S3  midrise      "terracotta"  9 floors   KILN COURT (neutralized to pale stone / dark metal)
    C-S3  residential  "linen"       16 floors  THE HALCYON
    C-S2  retail       "limestone"   3 floors   SAFFRON ARCADE
Entrances face the street on the side toward the HQ / Paseo (building_kit.facing_toward; override with "facing").
Ground: measured at each block centre with city_clear.ground() so a lot plinth from the city grid job is respected;
the value is checked and used as the building base. The full footprint and height are checked with city_clear before
building, then claimed so this run cannot overlap itself. Blocks that city_grid_terrain.json lists as needs_grading are skipped.

Swapping a downtown block to one of these types: add ONE line to REAL_BUILDINGS in city_plan.py, e.g.
    "B-S2": {"kind": "residential", "variant": "oak", "floors": 14, "name": "ASHGROVE HOUSE"},
    "C-S1": {"kind": "midrise", "variant": "limestone", "floors": 8, "name": "STONEGATE HOUSE"},
    "D-N1": {"kind": "retail", "variant": "brick", "floors": 4, "name": "LANTERN ARCADE"},
(the same key names as kind hq: variant, floors, name, optional facing). Run city_towers.py (skips listed blocks) and
this script (and city_hq_kit.py for kind hq entries). Remove the line and re-run to get the generated tower back.
Do not list B-N1 / B-S1 (job 17, entx_) or the landmark C-N1.

After building each one it checks and logs: it fits in its block with the forecourt, every slab has its core holes, the
stair reaches the roof, every doorway is wide enough and clear by line traces (retail: every shop door and the
entrance hall, 17 doorways).

Removes: only actors labelled bldk_*. Safe to re-run. Never saves anything.
Run in the live editor:   py "Scripts/city_bldg_types.py"
Log: city_bldg_types.txt next to this script.
"""
import importlib
import json
import math
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_plan as CP  # noqa: E402
importlib.reload(CP)
import building_kit as BK  # noqa: E402
importlib.reload(BK)
import building_types as BT  # noqa: E402
importlib.reload(BT)
import city_clear as CC  # noqa: E402
ORIGINAL_TYPE_MATERIALS = BT.type_materials

P = "bldk_"
FOLDER = "City/RealBuildings"
G = CP.G
KINDS = ("midrise", "retail", "residential")
LOG = []


def log(s):
    LOG.append(str(s))
    unreal.log("city_bldg_types: " + str(s))


def needs_grading():
    """Blocks job 15 marked needs_grading (same reading as city_towers.py / city_hq_kit.py); empty set if the file is missing."""
    skip = set()
    jp = os.path.join(HERE, "city_grid_terrain.json")
    if not os.path.exists(jp):
        log("city_grid_terrain.json not found (job 15 has not run); building every listed block")
        return skip
    try:
        with open(jp, "r", encoding="utf-8") as f:
            d = json.load(f)
        d = d.get("blocks", d) if isinstance(d, dict) else d
        if isinstance(d, dict):
            for k, v in d.items():
                if k == "needs_grading" and isinstance(v, list):
                    skip.update(str(x) for x in v)
                elif (isinstance(v, dict) and v.get("needs_grading")) or v == "needs_grading":
                    skip.add(k)
        elif isinstance(d, list):
            for it in d:
                if isinstance(it, str):
                    skip.add(it)
                elif isinstance(it, dict) and it.get("needs_grading"):
                    skip.add(str(it.get("block") or it.get("name") or it.get("id")))
        log(f"city_grid_terrain.json: needs_grading = {sorted(skip)}")
    except Exception as e:   # noqa: BLE001
        log(f"city_grid_terrain.json unreadable ({e}); building every listed block")
    return skip


def neutral_city_materials():
    """Keep this city pass in the white, grey, glass and dark-metal palette; no warm masonry or timber colors."""
    mats = ORIGINAL_TYPE_MATERIALS()
    colors = {
        "terracotta": ("M_RBT_Terracotta", (0.72, 0.74, 0.76), 0.72),
        "terracotta_dark": ("M_RBT_TerracottaDark", (0.24, 0.26, 0.29), 0.66),
        "limestone": ("M_RBT_Limestone", (0.78, 0.80, 0.82), 0.82),
        "sandstone": ("M_RBT_Sandstone", (0.53, 0.56, 0.59), 0.8),
        "render": ("M_RBT_Render", (0.70, 0.73, 0.76), 0.92),
        "timber": ("M_RBT_Timber", (0.20, 0.22, 0.24), 0.55),
        "timber_light": ("M_RBT_TimberLight", (0.43, 0.46, 0.49), 0.6),
        "deck": ("M_RBT_Deck", (0.40, 0.43, 0.46), 0.7),
        "trunk": ("M_RBT_Trunk", (0.20, 0.22, 0.24), 0.8),
    }
    for key, (name, rgb, roughness) in colors.items():
        mats[key] = BK.flat(name, rgb, roughness)
    awnings = ((0.82, 0.84, 0.86), (0.19, 0.24, 0.29), (0.32, 0.40, 0.47),
               (0.69, 0.72, 0.75), (0.07, 0.08, 0.10), (0.58, 0.61, 0.64))
    mats["awnings"] = [BK.flat(f"M_RBT_Awning{i}", c, 0.85) for i, c in enumerate(awnings)]
    return mats


def run():
    log(f"cleared {BK.clear_prefix(P)} {P} actors")
    entries = [(b, e) for b, e in CP.REAL_BUILDINGS.items() if e.get("kind") in KINDS]
    others = [(b, e.get("kind")) for b, e in CP.REAL_BUILDINGS.items() if e.get("kind") not in KINDS]
    if others:
        log(f"REAL_BUILDINGS blocks of another kind (not this job, skipped): {others}")
    log(f"REAL_BUILDINGS kinds {KINDS}: {[(b, e['kind']) for b, e in entries]}")
    skip = needs_grading()
    # Neutralize the legacy warm palette at the script boundary; keep the reusable kit untouched.
    BT.type_materials = neutral_city_materials
    BT.begin(P, FOLDER, log)
    clear = CC.Clearance(own_prefix=P, log=log)
    built = failed = 0
    for block, e in entries:
        try:
            kind = e["kind"]
            zone = CP.ZONE.get(block)
            if block not in CP.blocks():
                raise ValueError(f"{block} is not a city_plan block")
            if zone in ("enterable", "landmark", "growth"):
                log(f"{block}: skipped, zone {zone} is not for this job (job 17 / landmark / growth)")
                continue
            if block in skip:
                log(f"{block}: skipped (needs_grading)")
                continue
            lo, hi = BT.FLOORS[kind]
            floors = int(e.get("floors", (lo + hi) // 2))
            if not lo <= floors <= hi:
                raise ValueError(f"{block}: {kind} floors {floors} outside {lo}..{hi}")
            look = e.get("variant") or sorted(BT.LOOKS[kind])[0]
            facing = e.get("facing") or BK.facing_toward(block)
            fc = BT.forecourt_for(kind)
            origin, yaw = BK.block_origin(block, facing, fc)
            x0, x1, y0, y1 = CP.block(block)
            cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
            z = clear.ground(cx, cy, z_top=G + 1000.0)
            if z is None or not (G - 100.0 <= z <= G + 300.0):
                log(f"{block}: skipped; city_clear.ground returned {z}, outside expected lot ground")
                continue
            spec = BT.LOOKS[kind][look]
            half_w, depth = spec["W"] / 2.0 + 300.0, spec["D"] + 300.0
            # The footprint includes facade overhangs, forecourt and roof edge. Rotate its corners into a world AABB.
            c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
            corners = [(origin[0] + c * u - s * v, origin[1] + s * u + c * v)
                       for u in (-half_w, half_w) for v in (-fc, depth)]
            bx0, bx1 = min(p[0] for p in corners), max(p[0] for p in corners)
            by0, by1 = min(p[1] for p in corners), max(p[1] for p in corners)
            top = z + BT.STOREY * floors + 1800.0
            if not clear.is_clear(bx0, bx1, by0, by1, z - 50.0, top, margin=0.0, what=f"{block} {kind}"):
                continue
            log(f"{block}: {kind} '{look}' faces {facing} (yaw {yaw:.0f}), forecourt {fc:.0f}, origin {origin[0]:.0f}, {origin[1]:.0f}")
            rep = BT.build(kind, P, block, origin, yaw, floors, look, z, FOLDER, log, name=e.get("name"))
            clear.claim(bx0, bx1, by0, by1, z - 50.0, top)
            built += 1
            extra = "".join(f", {k} {v}" for k, v in rep.items() if k in ("shops", "awnings", "balconies"))
            log(f"{block}: built {rep['actors']} actors ({rep['instanced']} instanced, {rep['instances']} instances{extra}), "
                f"{rep['height'] / 100:.0f} m high, checks {'all OK' if rep['ok'] else 'FAILED, see above'}")
        except Exception as ex:   # noqa: BLE001
            failed += 1
            log(f"{block}: FAILED {ex}\n{traceback.format_exc()}")
    log(f"done: {built} buildings built, {failed} failed, {len(BK.K.made)} actors in {FOLDER}")


try:
    run()
except Exception as e:   # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as f:
        f.write("\n".join(LOG))
except Exception as e:   # noqa: BLE001
    unreal.log_error(f"city_bldg_types: could not write log: {e}\n{traceback.format_exc()}")
unreal.log("CITYBLDGTYPES " + " | ".join(LOG)[-1500:])
