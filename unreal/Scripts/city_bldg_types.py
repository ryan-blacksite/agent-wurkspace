"""Job 23, city_bldg_types: more real, walk-in building types for the city (label prefix bldk_, folder City/RealBuildings,
new assets in /Game/City/RealBuildings, names M_RBT_* / MI_RBT_*).

Ryan (Dec 10): "I feel like we need to copy our building in a few places, but change the exterior look slightly, and
alert the numbers of floors. That way we can have office spaces all over. And i can replace a sky scrapper quickly with
our real building and more tenants. I also think we need some other real building options."
Job 22 (city_hq_kit.py) did the first part (our HQ tower, four looks, any number of floors). This job is "other real
building options": three more kinds of enterable, empty, lit building, built with building_kit.py / building_types.py:
    "midrise"      6..12 floors, 50 x 35 m. Stone / terracotta grid facade with deep-set windows (not all glass), a
                   stone base, a double-height glazed entrance with a real open doorway and a deep name canopy, lift
                   core + stair, empty lit floors, rooftop terrace with planters and a pergola (or a glazed pavilion).
                   Looks: "terracotta" (terracotta grid, bronze frames, pergola) and "limestone" (pale stone, dark
                   base, black frames, glazed pavilion).
    "retail"       2-3 storeys (floors 3..4: the ground storey is 7.6 m), 70 x 50 m. A ring of 16 shop units on the
                   ground floor (front, both sides, back), each with its own glass shopfront and an open doorway, a lit
                   sign band with an invented shop name, a coloured awning, an empty lit interior (floor, ceiling,
                   white walls). A central entrance hall with a name canopy opens into a lit concourse with the lift
                   core and stair up to an upper floor of 5 larger units (open doorways, TO LET). Roof: plant and a
                   terrace (deck, planters, pergola, tables). Looks: "limestone" and "brick" (dark terracotta clad).
    "residential"  10..20 floors, 44 x 28 m. Pale render ("linen") or light stone with timber fins ("oak"), a projecting
                   balcony with a glass balustrade and a timber soffit for every apartment on every floor, a residents'
                   lobby with a timber canopy, lift core + stair, each floor split by a corridor into apartments with
                   open doorways, a roof garden (lawn, planters, trees, pergola).
Walk-in standard (the kit's): a real open doorway (checked with line traces), slabs every 380 cm with collision and core
holes, a walkable stair that reaches the roof, panes with collision behind the glass, lit ceilings, an AVAILABLE / TO LET
plaque. Counts stay low: every repeated piece is an instance of one actor per part.

Where: every city_plan.REAL_BUILDINGS entry whose kind is midrise / retail / residential (kind hq is job 22's, logged and
skipped). Entries added by this job:
    B-S3  midrise      "terracotta"  9 floors   KILN COURT
    C-S3  residential  "linen"       16 floors  THE HALCYON
    C-S2  retail       "limestone"   3 floors   SAFFRON ARCADE
Entrances face the street on the side toward the HQ / Paseo (building_kit.facing_toward; override with "facing").
Ground: measured per block with a downward line trace at the block centre (our own bldk_ and the generated towx_ actors
and HLOD proxies are ignored), so a lot plinth from the city grid job is respected; the value is logged. Blocks that
city_grid_terrain.json lists as needs_grading are skipped.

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

P = "bldk_"
FOLDER = "City/RealBuildings"
G = CP.G
KINDS = ("midrise", "retail", "residential")
LOG = []
IGNORE_PREFIXES = ("bldk_", "towx_")     # our own pieces, and the generated tower that stood on the block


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
    """Top of the ground at x, y: a downward complex line trace from 60 m above the plaza level. Our own bldk_ and the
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
    entries = [(b, e) for b, e in CP.REAL_BUILDINGS.items() if e.get("kind") in KINDS]
    others = [(b, e.get("kind")) for b, e in CP.REAL_BUILDINGS.items() if e.get("kind") not in KINDS]
    if others:
        log(f"REAL_BUILDINGS blocks of another kind (not this job, skipped): {others}")
    log(f"REAL_BUILDINGS kinds {KINDS}: {[(b, e['kind']) for b, e in entries]}")
    skip = needs_grading()
    BT.begin(P, FOLDER, log)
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
            z, what = ground_top((x0 + x1) / 2.0, (y0 + y1) / 2.0)
            if z is None or not (G - 100.0 <= z <= G + 300.0):
                log(f"{block}: ground trace gave {z} ({what}); using the plan ground z {G:.0f}")
                z = G
            else:
                log(f"{block}: ground top z {z:.1f} ({z - G:+.1f} cm from plan ground) from a trace that hit {what}")
            log(f"{block}: {kind} '{look}' faces {facing} (yaw {yaw:.0f}), forecourt {fc:.0f}, origin {origin[0]:.0f}, {origin[1]:.0f}")
            rep = BT.build(kind, P, block, origin, yaw, floors, look, z, FOLDER, log, name=e.get("name"))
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
except Exception:   # noqa: BLE001
    pass
unreal.log("CITYBLDGTYPES " + " | ".join(LOG)[-1500:])
