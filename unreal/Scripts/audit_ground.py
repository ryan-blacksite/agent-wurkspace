"""audit_ground: read-only ground audit of the hangout pieces (job 417 of the office swarm).

SWARM.md job 417, word for word:
    "Read-only audit script for the PC: find hangout pieces (jobs 265-423) floating above or sunk into the ground, and
    write `unreal/Jobs/AUDIT_GROUND.md`"

What it does:
- Read-only: it makes no actors and changes nothing in the level (no spawn, no destroy, no move, no material change,
  no save). Its label prefix is audgrx_ and it places nothing under it.
- Reads the prefix column of every SWARM.md table row from 265 to 423 at run time (it parses the table, it does not
  hard-code prefixes), so new hangout jobs are covered.
- For every actor whose label starts with one of those prefixes it checks every static mesh piece, each instance of an
  instanced mesh on its own (one Batch actor can hold a whole district's chairs): it traces down from the piece's
  centre and four footprint corners and compares the piece's bottom with what it hits. A piece is listed when its
  bottom sits more than 20 cm above the ground under it or more than 50 cm below it.
- Skips pools, ponds and anything on water: water surfaces (by piece name or water material) and pieces whose ground
  hit is water or bay water are counted and left out of the report.
- Overhead pieces (wires, bulbs, signs, awnings...) that sit above the ground by design are counted per job instead of
  listed one by one; a piece with some samples on the ground and some in the air is always listed.
- Writes Jobs/AUDIT_GROUND.md (grouped by job, worst first) and audit_ground.txt next to this script.

Run in the live editor (PC session only, after the hangout scripts):
    py "Scripts/audit_ground.py"
Log: audit_ground.txt next to this script.
"""
import os
import re
import sys
import traceback
from datetime import datetime

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402

JOBS_DIR = os.path.normpath(os.path.join(HERE, "..", "Jobs"))
SWARM_PATH = os.path.join(JOBS_DIR, "SWARM.md")
REPORT_PATH = os.path.join(JOBS_DIR, "AUDIT_GROUND.md")
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

P = "audgrx_"
FLOAT_CM = 20.0          # a bottom more than this above the ground under it floats
SINK_CM = 50.0           # a bottom more than this below the ground under it is sunk
TRACE_BOTTOM = -20000.0
RETRY_ABOVE = 2000.0      # only when the trace just above the piece finds nothing (a buried piece)
BAY_Z = -3750.0          # bay water surface (RULES.md heights): a hit below it is the seabed, not ground to stand on
BAY_MARGIN = 100.0       # over bay water, a piece this far above a seabed hit is on the water, not on the ground
FIRST_ROW = 265
LAST_ROW = 423

ROW_RE = re.compile(r"^\|\s*(\d+)\s*\|")
TICK_RE = re.compile(r"`([^`]+)`")
PREFIX_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.]*$")
WATER_RE = re.compile(r"(?:^|[_\s.()])water(?:$|[_\s.()])")
HANG_RE = re.compile(
    r"(?:^|_)(wire|string|bulb|led|glow|neon|light|lamp_head|lantern|sign|flame|jet|spray|mist|screen|projector|"
    r"awning|canopy|sail|banner|flag|pendant|chandelier|fan|speaker|antenna|dish|beam|rafter|truss|curtain|fabric|"
    r"umbrella|parasol|shade|top|cap)(?:_|$)")
CAMEL_RE = re.compile(r"(?<=[a-z])(?=[A-Z])")

L = []


def log(msg):
    L.append(str(msg))
    print(str(msg))


# ================================================================== reading SWARM.md
def read_prefixes(path):
    """prefix -> (job number, job id) for every SWARM.md table row FIRST_ROW..LAST_ROW that has a prefix."""
    prefixes = {}
    rows = 0
    with open(path, encoding="utf-8") as f:
        for line in f:
            m = ROW_RE.match(line)
            if m is None:
                continue
            n = int(m.group(1))
            if n < FIRST_ROW or n > LAST_ROW:
                continue
            rows += 1
            cells = line.split("|")
            if len(cells) < 5:
                continue
            job_id = cells[2].strip().strip("`").strip()
            for tok in TICK_RE.findall(cells[4]):
                tok = tok.strip()
                if not PREFIX_RE.match(tok) or tok.lower() == "none":
                    continue
                prefixes.setdefault(tok, (n, job_id))
    return prefixes, rows


# ================================================================== water
def material_names(comp):
    """Names of the materials on a component (empty when it has none)."""
    try:
        mats = comp.get_materials()
    except Exception:  # noqa: BLE001
        return []
    return [m.get_name() for m in mats if m is not None]


def water_material(name):
    """True for M_PLZ_Water, M_Bay_Water, M_Bchnx_PoolWater... but not watercolor."""
    return bool(WATER_RE.search(CAMEL_RE.sub("_", name or "").lower()))


def is_water(*names, mats=()):
    """True when a piece is a water surface: a water word in its names or a water material."""
    text = " ".join(n.lower() for n in names if n)
    if WATER_RE.search(text):
        return True
    return any(water_material(m) for m in mats)


def over_water(x, y):
    for x0, x1, y0, y1 in CC.WATER:
        if x0 <= x <= x1 and y0 <= y <= y1:
            return True
    return False


# ================================================================== traces
def trace(world, x, y, z_start, ignore):
    """First real surface under (x, y): (z, actor, component), or None.

    Skips World Partition HLOD stand-ins and plants, as city_clear.ground() does: neither is the ground.
    """
    ignore = list(ignore)
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(
            world, unreal.Vector(x, y, z_start), unreal.Vector(x, y, TRACE_BOTTOM),
            unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore, unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None
        t = h.to_tuple()
        if not t[0]:
            return None
        z = t[5].z
        a = t[9] if len(t) > 9 else None
        c = t[10] if len(t) > 10 else None
        if a is not None:
            label = a.get_actor_label()
            cname = c.get_name() if c is not None else ""
            if a.get_class().get_name().startswith("WorldPartitionHLOD") or "HLOD" in label \
                    or CC.is_vegetation(label, cname):
                ignore.append(a)
                continue
        return z, a, c
    return None


def sample(world, x, y, z_start, ignore):
    """('land'|'water'|'none', z or None, what) for one downward trace."""
    hit = trace(world, x, y, z_start, ignore)
    if hit is None:
        if over_water(x, y):
            return "water", None, "bay water"
        return "none", None, "no hit"
    z, a, c = hit
    label = a.get_actor_label() if a is not None else ""
    cname = c.get_name() if c is not None else ""
    mats = material_names(c) if c is not None else []
    if is_water(label, cname, mats=mats):
        return "water", z, label or cname
    return "land", z, label or cname


# ================================================================== pieces
def component_pieces(c, sm):
    """(instance index or None, box) for every mesh piece in one component. Box is (x0, x1, y0, y1, z0, z1)."""
    if isinstance(c, unreal.InstancedStaticMeshComponent):
        bb = sm.get_bounding_box()
        lo, hi = bb.min, bb.max
        corners = [unreal.Vector(x, y, z) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]
        for i in range(c.get_instance_count()):
            t = c.get_instance_transform(i, True)
            pts = [t.transform_location(p) for p in corners]
            yield i, (min(p.x for p in pts), max(p.x for p in pts), min(p.y for p in pts), max(p.y for p in pts),
                      min(p.z for p in pts), max(p.z for p in pts))
    else:
        o, e = unreal.SystemLibrary.get_component_bounds(c)[:2]
        yield None, (o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, o.z - e.z, o.z + e.z)


def check_box(world, a, box, names, rec):
    """Trace one piece at its centre and four corners; record float, sunk or no-ground in rec."""
    x0, x1, y0, y1, z0, z1 = box
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    z_start = z1 + 1.0
    results = []
    for x, y in ((cx, cy), (x0, y0), (x1, y0), (x0, y1), (x1, y1)):
        kind, gz, what = sample(world, x, y, z_start, [a])
        if kind == "none":
            # Nothing under it from just above its top: it may be buried, so look from above as well.
            kind2, gz2, what2 = sample(world, x, y, z1 + RETRY_ABOVE, [a])
            if kind2 == "land" and gz2 is not None and gz2 > z1:
                kind, gz, what = kind2, gz2, what2 + " (ground above it)"
        results.append((kind, gz, what, x, y))

    lands = []
    bay_points = 0
    for kind, gz, what, x, y in results:
        if kind != "land" or gz is None:
            continue
        if over_water(x, y) and gz < BAY_Z and z0 - gz > BAY_MARGIN:
            # Over the bay and well above a hit below the waterline (the seabed): on the water, not on ground.
            bay_points += 1
            continue
        lands.append((gz, x, y, what))
    if not lands:
        if bay_points or any(kind == "water" for kind, _gz, _what, _x, _y in results):
            rec["water"] += 1
        else:
            rec["noground"].append((x0, y0, z0))
        return

    gaps = [(z0 - gz, x, y, gz, what) for gz, x, y, what in lands]
    hi = max(gaps, key=lambda g: g[0])
    lo = min(gaps, key=lambda g: g[0])
    if hi[0] > FLOAT_CM:
        if lo[0] > FLOAT_CM and any(HANG_RE.search(n.lower()) for n in names if n):
            rec["hang"] += 1
            rec["hang_names"].add(names[0])
        else:
            rec["floats"].append((hi[0], hi[1], hi[2], z0, hi[3], lo[0]))
    if lo[0] < -SINK_CM:
        rec["sinks"].append((lo[0], lo[1], lo[2], z0, lo[3], hi[0]))


def new_rec(label, prefix, job):
    return {"label": label, "prefix": prefix, "job": job, "pieces": 0, "hidden": 0, "water": 0,
            "hang": 0, "hang_names": set(), "floats": [], "sinks": [], "noground": []}


def audit_actor(world, a, rec):
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        if not c.is_visible():
            rec["hidden"] += 1
            continue
        sm = c.static_mesh
        if sm is None:
            continue
        mats = material_names(c)
        names = (a.get_actor_label(), c.get_name(), sm.get_name())
        for _idx, box in component_pieces(c, sm):
            rec["pieces"] += 1
            if is_water(*names, mats=mats):
                rec["water"] += 1
                continue
            check_box(world, a, box, names, rec)


# ================================================================== report
def rec_worst(r):
    return max([abs(g[0]) for g in r["floats"]] + [abs(g[0]) for g in r["sinks"]] + [0.0])


def write_report(recs, prefix_count):
    floats = sum(len(r["floats"]) for r in recs)
    sinks = sum(len(r["sinks"]) for r in recs)
    water = sum(r["water"] for r in recs)
    noground = sum(len(r["noground"]) for r in recs)
    hang = sum(r["hang"] for r in recs)
    hang_actors = sum(1 for r in recs if r["hang"])
    pieces = sum(r["pieces"] for r in recs)
    hidden = sum(r["hidden"] for r in recs)

    jobs = {}
    for r in recs:
        n, jid = r["job"]
        j = jobs.setdefault(n, {"id": jid, "prefix": r["prefix"], "recs": [], "hang": 0, "hang_actors": 0,
                                "hang_names": set(), "float": 0, "sunk": 0,
                                "worst_float": 0.0, "worst_sunk": 0.0})
        if r["hang"]:
            j["hang"] += r["hang"]
            j["hang_actors"] += 1
            j["hang_names"].update(x[len(r["prefix"]):] or x for x in r["hang_names"])
        if not (r["floats"] or r["sinks"]):
            continue
        j["recs"].append(r)
        j["float"] += len(r["floats"])
        j["sunk"] += len(r["sinks"])
        if r["floats"]:
            j["worst_float"] = max(j["worst_float"], max(g[0] for g in r["floats"]))
        if r["sinks"]:
            j["worst_sunk"] = min(j["worst_sunk"], min(g[0] for g in r["sinks"]))
    shown = [(n, j) for n, j in jobs.items() if j["recs"] or j["hang"]]
    shown.sort(key=lambda nj: -max(nj[1]["worst_float"], abs(nj[1]["worst_sunk"])))

    lines = []
    add = lines.append
    add("# AUDIT_GROUND")
    add("")
    add("Read-only ground audit of the hangout pieces (jobs 265-423), written by `unreal/Scripts/audit_ground.py` "
        "(SWARM.md job 417). Nothing in the level was changed: no spawn, no destroy, no move, no material change, no save.")
    add("")
    add("Generated %s." % datetime.now().strftime("%Y-%m-%d %H:%M"))
    add("")
    add("Each static mesh piece under a hangout prefix is traced down at its centre and four footprint corners "
        "(instanced meshes one instance at a time). A piece is listed when its bottom is more than %.0f cm above the "
        "ground under it or more than %.0f cm below it. Pools, ponds and anything on water are skipped."
        % (FLOAT_CM, SINK_CM))
    add("")
    add("- hangout prefixes read from SWARM.md rows %d-%d: %d" % (FIRST_ROW, LAST_ROW, prefix_count))
    add("- pieces scanned: %d" % pieces)
    add("- floating: %d, sunk: %d" % (floats, sinks))
    add("- skipped on water: %d" % water)
    add("- no ground found under: %d (listed at the end)" % noground)
    add("- overhead above the ground by design (wire, bulb, sign, awning...): %d inst in %d actors, not listed"
        % (hang, hang_actors))
    add("- hidden components skipped: %d" % hidden)
    add("")
    if shown:
        add("## Summary")
        add("")
        add("| job | prefix | float | sunk | worst float | worst sunk |")
        add("|-----|--------|-------|------|-------------|------------|")
        for n, j in shown:
            add("| %d | `%s` | %d | %d | %s | %s |"
                % (n, j["prefix"], j["float"], j["sunk"],
                   "+%.1f cm" % j["worst_float"] if j["worst_float"] else "-",
                   "%.1f cm" % j["worst_sunk"] if j["worst_sunk"] else "-"))
        add("")
    for n, j in shown:
        add("## %d `%s`" % (n, j["id"]))
        add("")
        if j["hang"]:
            parts = ", ".join(sorted(j["hang_names"])[:8])
            add("- overhead above ground (expected, not listed): %d inst in %d actors%s"
                % (j["hang"], j["hang_actors"], " (" + parts + ")" if parts else ""))
        for r in sorted(j["recs"], key=rec_worst, reverse=True):
            bits = []
            if r["floats"]:
                g = max(r["floats"], key=lambda x: x[0])
                bits.append("float %d inst, worst +%.1f cm (bottom %.1f, ground %.1f at (%.0f, %.0f))"
                            % (len(r["floats"]), g[0], g[3], g[4], g[1], g[2]))
            if r["sinks"]:
                g = min(r["sinks"], key=lambda x: x[0])
                bits.append("sunk %d inst, worst %.1f cm (bottom %.1f, ground %.1f at (%.0f, %.0f))"
                            % (len(r["sinks"]), g[0], g[3], g[4], g[1], g[2]))
            add("- `%s`: %s" % (r["label"], "; ".join(bits)))
        add("")
    if noground:
        add("## No ground found under it")
        add("")
        for r in recs:
            if r["noground"]:
                x, y, z = r["noground"][0]
                add("- `%s`: %d inst, e.g. at (%.0f, %.0f) z %.1f" % (r["label"], len(r["noground"]), x, y, z))

    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    log("wrote " + REPORT_PATH)


# ================================================================== run
def run():
    prefixes, rows = read_prefixes(SWARM_PATH)
    if not prefixes:
        raise RuntimeError("no hangout prefixes read from " + SWARM_PATH)
    log("SWARM.md rows %d-%d: %d rows, %d prefixes" % (FIRST_ROW, LAST_ROW, rows, len(prefixes)))
    by_first = {}
    for p in prefixes:
        by_first.setdefault(p[0], []).append(p)
    for ps in by_first.values():
        ps.sort(key=len, reverse=True)

    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    recs = []
    actors = 0
    pieces = 0
    own = 0
    for a in eas.get_all_level_actors():
        label = a.get_actor_label()
        if label.startswith(P):
            own += 1
            continue
        prefix = None
        for p in by_first.get(label[:1], ()):
            if label.startswith(p):
                prefix = p
                break
        if prefix is None:
            continue
        actors += 1
        rec = new_rec(label, prefix, prefixes[prefix])
        audit_actor(world, a, rec)
        recs.append(rec)
        pieces += rec["pieces"]
        if actors % 200 == 0:
            log("  ... %d hangout actors, %d pieces" % (actors, pieces))
    log("audited %d actors, %d pieces (own %d actors skipped)" % (actors, pieces, own))
    floats = sum(len(r["floats"]) for r in recs)
    sinks = sum(len(r["sinks"]) for r in recs)
    water = sum(r["water"] for r in recs)
    noground = sum(len(r["noground"]) for r in recs)
    hang = sum(r["hang"] for r in recs)
    log("found: %d floating, %d sunk, %d no ground, %d on water skipped, %d overhead; report: %s"
        % (floats, sinks, noground, water, hang, REPORT_PATH))
    write_report(recs, len(prefixes))


try:
    run()
except Exception as e:  # noqa: BLE001
    log("FAILED: %s\n%s" % (e, traceback.format_exc()[-1800:]))
try:
    with open(LOG_PATH, "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
unreal.log("AUDITGROUND " + " | ".join(L[-6:]))
