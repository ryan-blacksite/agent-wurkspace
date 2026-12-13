"""audit_overlaps: read-only overlap audit of the hangout layer (job 416 of the office swarm).

SWARM.md job table, row 416, word for word:
"Read-only audit script for the PC: find hangout pieces (jobs 265-423) that overlap another job's pieces, and
write `unreal/Jobs/AUDIT_OVERLAPS.md`"

SWARM.md, "Audits and more hangouts (416-423, Dec 13)", the part that binds this job, word for word:
"416-417 are read-only audits. They make no actors and change nothing in the level: no spawn, no destroy, no move, no
material change, no save. Read the prefix column of every SWARM.md row from 265 to 423 at run time (parse the table,
don't hard-code), so new jobs are covered. 416: for each actor with one of those prefixes, compare its bounds with the
actors of every other prefix (skip landscape, water surfaces, roads and kerbs) and list each overlap deeper than 10 cm:
both labels, both job ids, where, and how deep. Group by job, worst first. ... Both write only their own `.md` file
under `unreal/Jobs/` and their own log. The PC runs them after the hangout scripts; I turn the reports into fix jobs."

What it does: nothing in the level. It reads the loaded level's actors and their bounds, finds hangout pieces
(SWARM.md rows 265-423) that interpenetrate another job's pieces deeper than 10 cm, and writes a markdown report.
- Read-only: no spawn, no destroy, no move, no rotate, no rescale, no material change, no hide, no save. It never
  opens or saves a level or an asset. It only reads: EditorActorSubsystem.get_all_level_actors(), the editor
  world's name, and component bounds.
- Own prefix audovx_: nothing of this job's is ever built, so nothing of its is destroyed (read-only wins over the
  usual "destroy your own prefix first" rule; there is no cleanup pass here). Actors that did start with audovx_
  would be left alone and logged.
- Where it looks: every actor in the loaded level, with the hangout actors (rows 265-423) as the subject and every
  other prefix as the thing it might overlap. Landscape (including HLOD stand-ins and terrain-ring meshes), water
  surfaces, roads and kerbs are skipped as the job says.
- How bounds are read: a static mesh component's bounds; for an InstancedStaticMeshComponent, each instance is a
  piece with its own box, because the actor's bounds is the union of every instance in the district and would
  overlap half the city. Each instance is still reported under its actor's label.
- An overlap counts when the two boxes intersect on all three axes and the shallowest overlap is deeper than 10 cm.

Writes:
- unreal/Jobs/AUDIT_OVERLAPS.md: the report, grouped by hangout job, worst first.
- unreal/Scripts/audit_overlaps.txt: the run log (counts, skips, any traceback).

Run in the live editor (PC session only, after the hangout scripts):
    py "Scripts/audit_overlaps.py"
"""
import math
import os
import re
import traceback
from datetime import datetime

import unreal

P = "audovx_"  # this job's label prefix (nothing is ever built with it: read-only)
HERE = os.path.dirname(os.path.abspath(__file__))
SWARM_MD = os.path.normpath(os.path.join(HERE, "..", "Jobs", "SWARM.md"))
MD_OUT = os.path.normpath(os.path.join(HERE, "..", "Jobs", "AUDIT_OVERLAPS.md"))
LOG_OUT = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

HANG_MIN, HANG_MAX = 265, 423
DEPTH_MIN = 10.0          # an overlap counts only when it is deeper than this (cm)
TERRAIN_SPAN = 20000.0    # same as city_clear.TERRAIN_SPAN: a mesh this wide both ways is terrain, not a piece
CELL = 2000.0             # spatial hash cell (20 m), as in city_clear

# Classes (and label hints) that are landscape or render stand-ins, never pieces.
SKIP_CLASSES = ("Landscape", "LandscapeProxy", "LandscapeStreamingProxy", "WorldPartitionHLOD")

# Name-based classification of what the job says to skip. A piece counts as water / road only when the words say
# so and nothing says it is the man-made thing next to it (a waterfront walk, a road lamp).
WATER = re.compile(r"(?<![a-z])(water|ocean|sea|wave|waves|lagoon|pond|lake|river|canal|basin|fount|fountain)"
                   r"(?![a-z])", re.I)
WATER_NOT = re.compile(r"(?<![a-z])(walk|pier|dock|deck|quay|board|bridge|rail|front|edge|line|wall|bank|fall|falls"
                       r"|taxi|jet|pad|bar|club|lounge|cafe|seat|table|bed|umbrella|cabana|tower|hotel|house|villa"
                       r"|sign)(?![a-z])", re.I)
ROAD = re.compile(r"(?<![a-z])(road|roads|asphalt|kerb|kerbs|curb|curbs|blacktop|tarmac)(?![a-z])", re.I)
ROAD_NOT = re.compile(r"(?<![a-z])(lamp|lamps|light|lights|sign|signs|tree|trees|palm|palms|planter|bench|rail"
                      r"|marking|markings|paint|line|lines)(?![a-z])", re.I)

LOG = []


def log(msg):
    LOG.append(msg)
    print(msg)


# ------------------------------------------------------------------ SWARM.md
def read_swarm(path):
    """Rows with a label prefix, straight from the table: [(job number, job id, prefix)], and rows lacking a prefix."""
    rows = []
    no_prefix = 0
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line.startswith("|"):
                continue
            cells = [c.strip() for c in line.strip("|").split("|")]
            if len(cells) < 4:
                continue
            try:
                num = int(cells[0])
            except ValueError:
                continue
            job = cells[1].strip("`").strip()
            m = re.search(r"`([^`]+)`", cells[3])
            if not m:
                no_prefix += 1
                continue
            pref = m.group(1).strip()
            if not pref or pref.lower().startswith("none") or pref == "-":
                no_prefix += 1
                continue
            rows.append((num, job, pref))
    return rows, no_prefix


def build_index(rows):
    """(prefix -> [(num, job)] for the whole table, prefix -> (num, job) for the hangout range 265-423)."""
    all_jobs = {}
    hang = {}
    for num, job, pref in sorted(rows):
        all_jobs.setdefault(pref, []).append((num, job))
        if HANG_MIN <= num <= HANG_MAX:
            hang.setdefault(pref, (num, job))
    for jobs in all_jobs.values():
        jobs.sort()
    return all_jobs, hang


def match_prefix(label, prefixes):
    """The longest known prefix the label starts with (None when no job owns it)."""
    for pref in prefixes:
        if label.startswith(pref):
            return pref
    return None


def jobs_tag(jobs):
    """'114/304' for a prefix several jobs share, '?' when no SWARM.md row owns it."""
    return "/".join(str(num) for num, _ in jobs) if jobs else "?"


# ------------------------------------------------------------------ actors
class Info:
    """One actor that took part in the audit."""
    __slots__ = ("label", "prefix", "jobs", "hang", "hang_num", "hang_job", "boxes")

    def __init__(self, label, prefix, jobs, hang, hang_num, hang_job, boxes):
        self.label = label
        self.prefix = prefix
        self.jobs = jobs
        self.hang = hang
        self.hang_num = hang_num
        self.hang_job = hang_job
        self.boxes = boxes


def is_hidden(a):
    try:
        return bool(a.is_hidden())
    except Exception:
        return False


def actor_text(a, comps):
    """The actor's label and its mesh/component names, for the water / road classification."""
    words = [a.get_actor_label()]
    for c in comps:
        try:
            sm = c.static_mesh
            if sm is not None:
                words.append(sm.get_name())
        except Exception:
            pass
        try:
            words.append(c.get_name())
        except Exception:
            pass
    return " ".join(words)


def skip_kind(text):
    if WATER.search(text) and not WATER_NOT.search(text):
        return "water surfaces"
    if ROAD.search(text) and not ROAD_NOT.search(text):
        return "roads and kerbs"
    return None


def piece_boxes(a, comps, counts):
    """Axis-aligned boxes for the actor's visible pieces: one per ISM instance, one per other mesh component.
    Drops terrain-sized pieces and degenerate boxes. Falls back to the actor bounds for visual non-mesh actors
    (TextRender signs); lights have no geometry and are dropped."""
    boxes = []
    for c in comps:
        try:
            if not c.is_visible():
                continue
            if isinstance(c, unreal.InstancedStaticMeshComponent):
                sm = c.static_mesh
                if sm is None:
                    continue
                bb = sm.get_bounding_box()
                lo, hi = bb.min, bb.max
                corners = [unreal.Vector(x, y, z) for x in (lo.x, hi.x) for y in (lo.y, hi.y)
                           for z in (lo.z, hi.z)]
                for i in range(c.get_instance_count()):
                    t = c.get_instance_transform(i, True)
                    pts = [t.transform_location(p) for p in corners]
                    boxes.append((min(p.x for p in pts), max(p.x for p in pts),
                                  min(p.y for p in pts), max(p.y for p in pts),
                                  min(p.z for p in pts), max(p.z for p in pts)))
            else:
                o, e = unreal.SystemLibrary.get_component_bounds(c)[:2]
                boxes.append((o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, o.z - e.z, o.z + e.z))
        except Exception as ex:  # noqa: BLE001 - one bad component must not stop the audit
            counts["bad pieces"] += 1
            LOG.append(f"  bounds failed on {a.get_actor_label()}: {ex}")
    if not boxes:
        if a.get_components_by_class(unreal.LightComponent):
            return []
        try:
            o, e = a.get_actor_bounds(False)[:2]
            if e.x > 0.0 or e.y > 0.0 or e.z > 0.0:
                boxes.append((o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, o.z - e.z, o.z + e.z))
        except Exception as ex:  # noqa: BLE001
            counts["bad pieces"] += 1
            LOG.append(f"  actor bounds failed on {a.get_actor_label()}: {ex}")
    out = []
    for b in boxes:
        if b[1] <= b[0] or b[3] <= b[2] or b[5] <= b[4]:
            counts["degenerate pieces"] += 1
            continue
        if b[1] - b[0] > TERRAIN_SPAN and b[3] - b[2] > TERRAIN_SPAN:
            counts["terrain pieces"] += 1
            continue
        out.append(b)
    return out


def collect(ea, all_jobs, hang):
    """Every loaded actor that can take part: own prefix and skipped kinds left out."""
    counts = {"own prefix": 0, "landscape": 0, "hidden": 0, "water surfaces": 0, "roads and kerbs": 0,
              "no bounds": 0, "terrain pieces": 0, "degenerate pieces": 0, "bad pieces": 0}
    prefixes = sorted(all_jobs, key=len, reverse=True)
    actors = []
    for a in ea.get_all_level_actors():
        try:
            label = a.get_actor_label()
        except Exception:  # noqa: BLE001
            continue
        if label.startswith(P):
            counts["own prefix"] += 1
            continue
        cls = a.get_class().get_name()
        if cls.startswith(SKIP_CLASSES) or "HLOD" in label:
            counts["landscape"] += 1
            continue
        if is_hidden(a):
            counts["hidden"] += 1
            continue
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        kind = skip_kind(actor_text(a, comps))
        if kind:
            counts[kind] += 1
            continue
        boxes = piece_boxes(a, comps, counts)
        if not boxes:
            counts["no bounds"] += 1
            continue
        pref = match_prefix(label, prefixes)
        hg = hang.get(pref) if pref else None
        actors.append(Info(label, pref, all_jobs.get(pref, ()), hg is not None,
                           hg[0] if hg else 0, hg[1] if hg else "", boxes))
    return actors, counts


# ------------------------------------------------------------------ overlaps
def overlap(a, b, min_depth):
    """(depth, intersection box) when a and b interpenetrate deeper than min_depth on all three axes, else None."""
    x0, x1 = max(a[0], b[0]), min(a[1], b[1])
    if x1 <= x0:
        return None
    y0, y1 = max(a[2], b[2]), min(a[3], b[3])
    if y1 <= y0:
        return None
    z0, z1 = max(a[4], b[4]), min(a[5], b[5])
    if z1 <= z0:
        return None
    depth = min(x1 - x0, y1 - y0, z1 - z0)
    if depth <= min_depth:
        return None
    return depth, (x0, x1, y0, y1, z0, z1)


def find_overlaps(actors):
    """Grouped pairs: {hangout job number: [pair record, ...]}, each record one pair of actors."""
    grid = {}
    for ai, inf in enumerate(actors):
        for bi, box in enumerate(inf.boxes):
            for cx in range(int(math.floor(box[0] / CELL)), int(math.floor(box[1] / CELL)) + 1):
                for cy in range(int(math.floor(box[2] / CELL)), int(math.floor(box[3] / CELL)) + 1):
                    grid.setdefault((cx, cy), []).append((ai, bi))
    # Subject first, and for two hangout actors only the lower-numbered job looks (so a pair is counted once).
    primaries = sorted((i for i, inf in enumerate(actors) if inf.hang), key=lambda i: actors[i].hang_num)
    pairs = {}
    group_pairs = {}
    for ai in primaries:
        inf = actors[ai]
        for bi, box in enumerate(inf.boxes):
            seen = set()
            for cx in range(int(math.floor(box[0] / CELL)), int(math.floor(box[1] / CELL)) + 1):
                for cy in range(int(math.floor(box[2] / CELL)), int(math.floor(box[3] / CELL)) + 1):
                    for aj, bj in grid.get((cx, cy), ()):
                        if aj == ai:
                            continue
                        other = actors[aj]
                        if other.prefix is not None and other.prefix == inf.prefix:
                            continue
                        if other.hang and other.hang_num <= inf.hang_num:
                            continue
                        if (aj, bj) in seen:
                            continue
                        seen.add((aj, bj))
                        ov = overlap(box, other.boxes[bj], DEPTH_MIN)
                        if ov is None:
                            continue
                        depth, ob = ov
                        key = (ai, aj)
                        rec = pairs.get(key)
                        if rec is None:
                            rec = {"count": 0, "depth": 0.0, "box": ob}
                            pairs[key] = rec
                            group_pairs.setdefault(inf.hang_num, []).append(key)
                        rec["count"] += 1
                        if depth > rec["depth"]:
                            rec["depth"] = depth
                            rec["box"] = ob
    return pairs, group_pairs


# ------------------------------------------------------------------ report
def centre(box):
    return ((box[0] + box[1]) / 2.0, (box[2] + box[3]) / 2.0, (box[4] + box[5]) / 2.0)


def mentioned(actors, pairs, group_pairs):
    """Hangout job numbers that appear in the report, on either side of a pair."""
    nums = set(group_pairs)
    for ai, aj in pairs:
        for i in (ai, aj):
            if actors[i].hang:
                nums.add(actors[i].hang_num)
    return nums


def write_report(actors, pairs, group_pairs, counts, stats, level, stamp):
    n_hang = sum(1 for inf in actors if inf.hang)
    n_pieces = sum(len(inf.boxes) for inf in actors)
    n_hang_pieces = sum(len(inf.boxes) for inf in actors if inf.hang)
    n_overlaps = sum(rec["count"] for rec in pairs.values())
    lines = [
        "# AUDIT_OVERLAPS",
        "",
        "Read-only overlap audit of the hangout layer (SWARM.md jobs 265-423), job 416 `audit_overlaps`.",
        "",
        f"- Run: {stamp} on level `{level}` by the PC session. This script makes no actors and changes nothing.",
        "- Rule: an overlap counts when two visible pieces' bounds intersect on all three axes and the shallowest",
        "  overlap is deeper than 10 cm. Landscape, water surfaces, roads and kerbs are skipped, as the job says.",
        "- Compared: every loaded actor, with the hangout actors as the subject and every other prefix as what it",
        "  might overlap. An ISM actor is compared per instance: its actor bounds is the union of every instance in",
        "  a district and would overlap half the city; each instance is reported under its actor's label.",
        "- Actors are what the editor has loaded (World Partition streams the rest in): the audit covers the loaded set.",
        "- `[n]` after a label is the SWARM.md job number; `[114/304]` means that prefix is shared by several jobs.",
        "- Log: `unreal/Scripts/audit_overlaps.txt`.",
        "",
        f"Summary: {n_hang} hangout actors with bounds ({n_hang_pieces} pieces), {len(actors) - n_hang} other",
        f"actors ({n_pieces - n_hang_pieces} pieces); {n_overlaps} overlaps in {len(pairs)} actor pairs across",
        f"{len(group_pairs)} hangout job(s).",
        "",
        "Skipped: " + ", ".join(f"{k} {v}" for k, v in counts.items() if v) + ".",
        "",
        f"SWARM.md: {stats['rows']} rows with a prefix parsed ({stats['hang_rows']} in {HANG_MIN}-{HANG_MAX});",
        f"{stats['no_prefix']} rows without one; {len(stats['all_jobs'])} prefixes known.",
        "",
    ]
    if group_pairs:
        worst = {gn: max(pairs[k]["depth"] for k in keys) for gn, keys in group_pairs.items()}
        lines += ["| Job | Script | Pairs | Overlaps | Worst |", "|---:|---|---:|---:|---:|"]
        for gn in sorted(group_pairs, key=lambda n: (-worst[n], n)):
            keys = group_pairs[gn]
            lines.append(f"| {gn} | `{actors[keys[0][0]].hang_job}` | {len(keys)} | "
                         f"{sum(pairs[k]['count'] for k in keys)} | {worst[gn]:.0f} cm |")
        lines.append("")
        for gn in sorted(group_pairs, key=lambda n: (-worst[n], n)):
            keys = sorted(group_pairs[gn], key=lambda k: (-pairs[k]["depth"], -pairs[k]["count"],
                                                         actors[k[1]].label))
            inf = actors[keys[0][0]]
            lines.append(f"## Job {gn} `{inf.hang_job}` (`{inf.prefix}`) - {len(keys)} pair(s), "
                         f"{sum(pairs[k]['count'] for k in keys)} overlap(s), worst {worst[gn]:.0f} cm")
            lines.append("")
            for k in keys:
                rec = pairs[k]
                other = actors[k[1]]
                x, y, z = centre(rec["box"])
                lines.append(f"- `{actors[k[0]].label}` [{actors[k[0]].hang_num}] x `{other.label}` "
                             f"[{jobs_tag(other.jobs)}]: {rec['count']} piece(s), worst {rec['depth']:.0f} cm "
                             f"at ({x:.0f}, {y:.0f}, {z:.0f})")
            lines.append("")
        clean = sorted({inf.hang_num for inf in actors if inf.hang} - mentioned(actors, pairs, group_pairs))
        lines.append(f"Hangout jobs with no overlaps at all ({len(clean)}): "
                     + (", ".join(str(n) for n in clean) or "none"))
        nums = {}
        for ai, aj in pairs:
            for i in (ai, aj):
                for num, job in actors[i].jobs:
                    nums[num] = job
                if actors[i].hang:
                    nums[actors[i].hang_num] = actors[i].hang_job
        lines.append("Job numbers in this report: " + ", ".join(f"{n} `{nums[n]}`" for n in sorted(nums)))
    else:
        lines.append("No overlaps deeper than 10 cm were found.")
    lines.append("")
    with open(MD_OUT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    return n_overlaps, len(pairs), len(group_pairs)


# ------------------------------------------------------------------ main
def run():
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    try:
        world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
        level = world.get_name() if world else "?"
    except Exception:  # noqa: BLE001
        level = "?"
    rows, no_prefix = read_swarm(SWARM_MD)
    all_jobs, hang = build_index(rows)
    hang_rows = sum(1 for num, _job, _pref in rows if HANG_MIN <= num <= HANG_MAX)
    log(f"audit_overlaps (job 416): read-only overlap audit of the hangout layer (SWARM.md jobs {HANG_MIN}-{HANG_MAX})")
    log(f"level: {level}; run: {stamp}; own prefix: {P} (nothing built, nothing destroyed)")
    log(f"SWARM.md: {len(rows)} rows with a prefix parsed ({hang_rows} in range); {no_prefix} rows without one; "
        f"{len(all_jobs)} prefixes known")
    ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    actors, counts = collect(ea, all_jobs, hang)
    n_hang = sum(1 for inf in actors if inf.hang)
    log(f"actors audited: {len(actors)} ({n_hang} hangout actors, {len(actors) - n_hang} other); "
        f"{sum(len(inf.boxes) for inf in actors)} pieces")
    log("skipped: " + (", ".join(f"{k} {v}" for k, v in counts.items() if v) or "none"))
    unknown = sum(1 for inf in actors if inf.prefix is None)
    if unknown:
        log(f"note: {unknown} actors have no SWARM.md prefix; they are reported as job '?'")
    pairs, group_pairs = find_overlaps(actors)
    stats = {"rows": len(rows), "hang_rows": hang_rows, "no_prefix": no_prefix, "all_jobs": all_jobs}
    n_overlaps, n_pairs, n_groups = write_report(actors, pairs, group_pairs, counts, stats, level, stamp)
    log(f"overlaps: {n_overlaps} in {n_pairs} actor pairs across {n_groups} hangout jobs")
    for gn in sorted(group_pairs, key=lambda n: -max(pairs[k]["depth"] for k in group_pairs[n]))[:10]:
        keys = group_pairs[gn]
        log(f"  job {gn} {actors[keys[0][0]].hang_job}: {sum(pairs[k]['count'] for k in keys)} overlaps, "
            f"worst {max(pairs[k]['depth'] for k in keys):.0f} cm")
    log(f"report written to {MD_OUT}")


try:
    run()
except Exception:  # noqa: BLE001 - always write the traceback to the log
    traceback.print_exc()
    LOG.append(traceback.format_exc())

with open(LOG_OUT, "w", encoding="utf-8") as fh:
    fh.write("\n".join(LOG) + "\n")
print(f"log written to {LOG_OUT}")
