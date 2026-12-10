"""Job 22, city_hq_kit: our HQ tower copied to a few places in the city, as real, walk-in, empty office towers
(label prefix hqk_, folder City/RealBuildings, new assets in /Game/City/RealBuildings).

Ryan (Dec 10): "I feel like we need to copy our building in a few places, but change the exterior look slightly, and
alert the numbers of floors. That way we can have office spaces all over. And i can replace a sky scrapper quickly with
our real building and more tenants. I also think we need some other real building options."

What it builds: for every entry of city_plan.REAL_BUILDINGS whose kind is "hq", one tower from building_kit.py (read its
docstring: our HQ's proportions and black grid, bronze fins, marble pilasters, deep canopy with an invented name on the
fascia and a roof parapet, on top of city_enterable's walk-in system: double-height lobby with a real open doorway,
four lifts with closed chrome doors, a walkable stair to the roof, slabs every 380 cm with collision and core holes,
ceiling lights, the one-sided double-skin curtain wall, an AVAILABLE plaque). The entrance faces the street on the
side of the block that points at the HQ / Paseo. Floors and look come from the entry:
    B-N2  "hq"      14 floors  BRIGHTWATER HOUSE   blue-grey glass, black grid, bronze fins (our look)
    B-S2  "silver"  22 floors  ARGENT COURT        silver glass, light-metal grid, setback terrace, louvre screen
    C-S1  "bronze"  30 floors  COPPERGATE TOWER    bronze glass, dark bronze fins, chamfered corners, lit crown
    C-N2  "dark"    38 floors  NORTHLIGHT TOWER    dark glass, stone bands, glowing glass lantern on the roof
Ground: each block may stand on a lot plinth from the city grid job (gridx_), so the ground top is measured with a
downward line trace at the block centre (our own hqk_ and the generated towx_ actors are ignored) and the tower is
built from there; the value is logged. Blocks in city_grid_terrain.json's needs_grading are skipped.

Swapping a downtown skyscraper for one of these: add ONE line to REAL_BUILDINGS in city_plan.py, for example
    "C-S2": {"kind": "hq", "variant": "bronze", "floors": 26, "name": "HARBOUR GATE"},
then re-run city_towers.py (it skips every block listed there) and this script. Remove the line and re-run both to put
the generated tower back. Do not list B-N1 / B-S1 (the empty towers of job 17, entx_) or the landmark C-N1 here.

After building it checks and logs: the lobby doorway is clear, every slab has its core holes, the stair reaches the roof,
the tower fits inside its block with the forecourt.

Removes: only actors labelled hqk_*. Safe to re-run. Never saves anything.
Run in the live editor:   py "Scripts/city_hq_kit.py"
Log: city_hq_kit.txt next to this script.
"""
import importlib
import json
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

P = "hqk_"
FOLDER = "City/RealBuildings"
ASSETS = BK.ASSETS
G = CP.G
LOG = []
IGNORE_PREFIXES = ("hqk_", "towx_")      # our own pieces, and the generated tower that stood on the block


def log(s):
    LOG.append(str(s))
    unreal.log("city_hq_kit: " + str(s))


def needs_grading():
    """Blocks job 15 marked needs_grading (same reading as city_towers.py); empty set if the file is missing."""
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


def hit_of(r):
    """The HitResult inside a line_trace_single result (a HitResult, or a tuple holding one)."""
    if isinstance(r, unreal.HitResult):
        return r
    if isinstance(r, (tuple, list)):
        for x in r:
            h = hit_of(x)
            if h is not None:
                return h
    return None


def ground_top(x, y):
    """Top of the ground at x, y: a downward complex line trace from 60 m above the plaza level. Our own hqk_ and the
    generated towx_ actors are ignored (they are replaced); returns (z, what) with what = the actor hit."""
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    ignore = [a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
              if a.get_actor_label().startswith(IGNORE_PREFIXES)
              or "HLOD" in a.get_actor_label() or "HLOD" in a.get_class().get_name()]   # HLOD proxies are not ground
    r = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, G + 6000.0), unreal.Vector(x, y, G - 600.0),
                                               unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
                                               unreal.DrawDebugTrace.NONE, True)
    h = hit_of(r)
    if h is None:
        return None, "no hit result"
    t = h.to_tuple()
    if not t[0]:
        return None, "no hit"
    act = t[9]
    return t[5].z, (act.get_actor_label() if act else "?")


def run():
    log(f"cleared {BK.clear_prefix(P)} {P} actors")
    entries = [(b, e) for b, e in CP.REAL_BUILDINGS.items() if e.get("kind") == "hq"]
    others = [b for b, e in CP.REAL_BUILDINGS.items() if e.get("kind") != "hq"]
    if others:
        log(f"REAL_BUILDINGS blocks of another kind (not this job): {others}")
    log(f"REAL_BUILDINGS kind hq: {[b for b, _ in entries]}")
    skip = needs_grading()
    BK.begin(P, FOLDER, log)
    built = failed = 0
    reports = {}
    for block, e in entries:
        try:
            zone = CP.ZONE.get(block)
            if block not in CP.blocks():
                raise ValueError(f"{block} is not a city_plan block")
            if zone in ("enterable", "landmark", "growth"):
                log(f"{block}: skipped, zone {zone} is not for this job (job 17 / landmark / growth)")
                continue
            if block in skip:
                log(f"{block}: skipped (needs_grading)")
                continue
            floors = int(e.get("floors", 14))
            if not 8 <= floors <= 40:
                raise ValueError(f"{block}: floors {floors} outside 8..40")
            facing = e.get("facing") or BK.facing_toward(block)
            origin, yaw = BK.block_origin(block, facing)
            x0, x1, y0, y1 = CP.block(block)
            z, what = ground_top((x0 + x1) / 2.0, (y0 + y1) / 2.0)
            if z is None or not (G - 100.0 <= z <= G + 300.0):
                log(f"{block}: ground trace gave {z} ({what}); using the plan ground z {G:.0f}")
                z = G
            else:
                log(f"{block}: ground top z {z:.1f} ({z - G:+.1f} cm from plan ground) from a trace that hit {what}")
            log(f"{block}: entrance faces {facing} (yaw {yaw:.0f}), origin {origin[0]:.0f}, {origin[1]:.0f}")
            rep = BK.build_hq_tower(P, block, origin, yaw, floors, e.get("variant", "hq"), z, FOLDER, log, name=e.get("name"))
            reports[block] = rep
            built += 1
            log(f"{block}: built {rep['actors']} actors ({rep['instanced']} instanced, {rep['instances']} instances), "
                f"{rep['height'] / 100:.0f} m high, checks {'all OK' if rep['ok'] else 'FAILED, see above'}")
        except Exception as ex:   # noqa: BLE001
            failed += 1
            log(f"{block}: FAILED {ex}\n{traceback.format_exc()}")
    log(f"done: {built} towers built, {failed} failed, {len(BK.K.made)} actors in {FOLDER}")


try:
    run()
except Exception as e:   # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as f:
        f.write("\n".join(LOG))
except Exception:   # noqa: BLE001
    pass
unreal.log("CITYHQKIT " + " | ".join(LOG)[-1500:])
