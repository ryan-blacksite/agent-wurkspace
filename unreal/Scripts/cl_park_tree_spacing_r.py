"""cl_park_tree_spacing_r (SWARM.md job 234 of the office swarm, re-issued Dec 13
12:50 UTC: the earlier claim never handed in).

Ryan's request, word for word (SWARM.md row 234): "Cleanup: Bayfront park:
space the trees so crowns stand clear" (label prefix `cl234x_`, folder
`City/Cleanup/Bayfront`).

CLEANUP_NOTES.md heading, word for word: "Bayfront park: Trees are bunched
into one mass"
- Where: the lawns south of the tower, x -3200..5500, y -12200..-3800.
  Shot `37_bayfront_quay.jpg`.
- What's wrong: Many trees stand so close that their crowns pass through
  each other.
- Done looks like: Trees are spaced so each crown stands clear of the next.

What this script does and why it places nothing: the bunched crowns belong to
`out_park.py` (job 9, label prefix `parkx_`): one instanced actor per tree
part shared across every park tree, so separating two crowns means rebuilding
those actors' instances. The SAFETY rules for this worker forbid destroying,
moving, re-materialling, editing or hiding any actor that is not its own, and
forbid editing any file but this script, so the re-plant has to happen at the
source (`out_park.py`, keeping its `parkx_` prefix, seeds, materials and
meshes), not here. The precedent is `rw_keepout.py` (job 339): when the fix
belongs to another script, this script audits the level and logs exact,
re-runnable measurements instead of placing pieces. Concretely, this script:

- Destroys only its own `cl234x_*` actors at the start (the idempotent
  cleanup), then builds nothing: 0 actors placed, 0 assets or materials
  loaded (only `city_clear.py` and `rw_keepout.py` are imported).
- Finds every tree in and around the note's rect at run time: trunk-base
  instances (flare/trunk/stem) are clustered into one anchor per tree, and
  every leaf/frond instance is given to its nearest anchor, whose crown radius
  is measured from its own leaves (no plan numbers are assumed, so re-runs of
  other jobs show up as they stand).
- Logs every pair of crowns that touch or overlap (plan gap under 100 cm),
  banded deep / overlap / touching, with trunk positions, measured radii, the
  overlap depth in cm, whether the leaf ranges overlap in z, and the owner
  prefix on each side (so the source fix knows whose trees collide).
- Logs non-park trees standing inside the out_park lawn rect (out_park.py
  removes `treex_*` instances inside x -3000..5600, y -12400..-3900 on its
  run, so any found here mean a street-tree script re-ran after it and the
  fix is to re-run out_park.py), trunk positions inside the River Walk
  keep-out, and trunks floating over or buried under the traced ground.
- Checks nothing destructively: one `city_clear.Clearance(own_prefix="cl234x_")`
  is made at the start and used read-only (`ground()` traces only); `is_clear`
  is never needed because nothing is placed, so `claim()`/`commit()` are never
  called and no other job's vegetation can be cleared by this run.

Where: only inside x -3200..5500, y -12200..-3800 (trunks collected in that
rect grown by 1600 cm, past the biggest park crown, so an edge tree's outside
partner is always measured too; a pair is reported when either trunk stands in
the note's rect).

Run in the live editor (PC session only):
    py "Scripts/cl_park_tree_spacing_r.py"
Log: cl_park_tree_spacing_r.txt next to this script.
Safe to re-run: it destroys every cl234x_ actor first, then audits again.
"""

import math
import os
import re
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402 -- import-safe; is_vegetation() and read-only ground() traces
import rw_keepout as RWK  # noqa: E402 -- import-safe; the level audit only runs as __main__

P = "cl234x_"
FOLDER = "City/Cleanup/Bayfront"  # no actors are placed, so the folder stays empty by design

# The note's rect (world cm, z up). Trunks are collected in SCAN, grown past the
# biggest park crown (~750 cm shell) so an edge tree's outside partner is always
# measured too; a pair is reported when either trunk is inside AREA.
AREA = (-3200.0, 5500.0, -12200.0, -3800.0)
SCAN_PAD = 1600.0
SCAN = (AREA[0] - SCAN_PAD, AREA[1] + SCAN_PAD, AREA[2] - SCAN_PAD, AREA[3] + SCAN_PAD)
# out_park.py's lawn rect: treex_ instances inside it were removed by out_park.py,
# so any non-parkx_ tree found standing here means a re-run is owed, not new art.
LAWN = (-3000.0, 5600.0, -12400.0, -3900.0)

LEAF_REACH = 1500.0   # a leaf belongs to the nearest trunk anchor inside this plan distance
CLUSTER_R = 150.0     # trunk instances inside this plan distance are one tree
LEAF_PAD = 50.0       # crown radius = farthest leaf + this (leaf-card half size)
PAIR_GAP = 100.0      # report a pair when plan gap (dist - RA - RB) is under this
GROUND_TOP = -1500.0  # ground traces start just above the tallest park crown, never from the sky
GROUND_TOL = 60.0     # trunk bases further than this from the traced ground are flagged

DETAIL_CAP = 300      # pair lines in the log; totals always logged
SHORT_CAP = 30        # secondary lists (non-park in lawn, keep-out, float/buried)

TRUNK_RE = re.compile(r"(?<![a-z])(trunk|flare|stem|bole|stump|sleeve|shaft)")
LEAF_RE = re.compile(r"leaf|leaves|frond|cluster|canopy|foliage|crown|needle")
IGNORE_RE = re.compile(r"limb|branch|twig|mulch|grate|planter|pot|fruit|ring\b|bollard|lamp|light|bench|sign")

L = []


def log(msg):
    L.append(str(msg))
    print(str(msg))


def _label(a):
    try:
        return a.get_actor_label()
    except Exception:  # noqa: BLE001
        return ""


def _prefix(label):
    return label.split("_")[0] + "_" if "_" in label else label + "_"


def _is_tree_part(label, sm_name, comp_name):
    """True for instances that belong to a tree: vegetation per city_clear, or a
    trunk-named part (parkx_ flare/trunk and cl235x_ sleeve/shaft instances name no
    plant word, so the plain vegetation test misses them), minus city_clear's exact
    man-made exclusion (planters, grates, glass, frames, walls and the like)."""
    t = " ".join(n.lower() for n in (label, sm_name, comp_name) if n)
    if CC.NOT_VEG_WORDS.search(t):
        return False
    return bool(CC.VEG_WORDS.search(t) or TRUNK_RE.search(t))


def _bucket(label, sm_name, comp_name):
    """trunk, leaf, ignore or other for one vegetation component (names lower-cased)."""
    t = " ".join(n.lower() for n in (label, sm_name, comp_name) if n)
    if IGNORE_RE.search(t):
        return "ignore"
    is_trunk = bool(TRUNK_RE.search(t))
    is_leaf = bool(LEAF_RE.search(t))
    if is_leaf and not is_trunk:
        return "leaf"
    if is_trunk and not is_leaf:
        return "trunk"
    if is_trunk and is_leaf:
        return "leaf"  # crown/trunk combo names (treex_ crowns) read as crown
    return "other"


def _in_rect(x, y, r):
    return r[0] <= x <= r[1] and r[2] <= y <= r[3]


def collect(eas):
    """Read-only scan: trunk points, leaf points and unclassed vegetation in SCAN.

    Returns (trunks, leaves, others, counts) where trunks are
    (x, y, z, owner) and leaves are (x, y, z, owner). Nothing is changed.
    """
    trunks, leaves, others = [], [], []
    counts = {"actors": 0, "instances": 0, "hidden_veg": 0, "terrain_skipped": 0,
              "unclassed": 0, "nonveg": 0, "ignored": 0}
    try:
        actors = eas.get_all_level_actors()
    except Exception as ex:  # noqa: BLE001
        raise RuntimeError("could not list level actors: %s" % ex)
    for a in actors:
        label = _label(a)
        if not label or label.startswith(P):
            continue
        if "HLOD" in label:
            continue
        try:
            comps = a.get_components_by_class(unreal.StaticMeshComponent)
        except Exception:  # noqa: BLE001
            continue
        if not comps:
            continue
        counts["actors"] += 1
        owner = _prefix(label)
        for c in comps:
            try:
                visible = c.is_visible()
            except Exception:  # noqa: BLE001
                visible = True
            try:
                sm = c.static_mesh
                sm_name = sm.get_name() if sm else ""
            except Exception:  # noqa: BLE001
                sm_name = ""
            try:
                comp_name = c.get_name()
            except Exception:  # noqa: BLE001
                comp_name = ""
            if not _is_tree_part(label, sm_name, comp_name):
                counts["nonveg"] += 1
                continue
            if not visible:
                counts["hidden_veg"] += 1
                continue  # hidden pieces are not in the visual mass (city_clear skips them too)
            bucket = _bucket(label, sm_name, comp_name)
            if bucket == "ignore":
                counts["ignored"] += 1
                continue
            if isinstance(c, unreal.InstancedStaticMeshComponent):
                try:
                    n = c.get_instance_count()
                except Exception:  # noqa: BLE001
                    continue
                for i in range(n):
                    try:
                        t = c.get_instance_transform(i, True)
                        px, py, pz = float(t.translation.x), float(t.translation.y), float(t.translation.z)
                    except Exception:  # noqa: BLE001
                        continue
                    counts["instances"] += 1
                    pad = LEAF_REACH if bucket == "leaf" else 0.0
                    if not _in_rect(px, py, (SCAN[0] - pad, SCAN[1] + pad, SCAN[2] - pad, SCAN[3] + pad)):
                        continue
                    if bucket == "trunk":
                        trunks.append((px, py, pz, owner))
                    elif bucket == "leaf":
                        leaves.append((px, py, pz, owner))
                    else:
                        others.append((px, py, pz, owner, label))
                        counts["unclassed"] += 1
            else:
                try:
                    _o, _e = unreal.SystemLibrary.get_component_bounds(c)[:2]
                    px, py, pz = float(_o.x), float(_o.y), float(_o.z)
                    ex2, ey2 = 2.0 * float(_e.x), 2.0 * float(_e.y)
                except Exception:  # noqa: BLE001
                    continue
                # One terrain-scale single mesh (a kilometre-wide ground bank) would
                # swallow the whole rect: skip it, the way city_clear does. (Instanced
                # comps need no such check: every instance is rect-tested below, and a
                # comp whose instances span the city must not be dropped as a whole.)
                if ex2 > CC.TERRAIN_SPAN and ey2 > CC.TERRAIN_SPAN:
                    counts["terrain_skipped"] += 1
                    continue
                counts["instances"] += 1
                pad = LEAF_REACH if bucket == "leaf" else 0.0
                if not _in_rect(px, py, (SCAN[0] - pad, SCAN[1] + pad, SCAN[2] - pad, SCAN[3] + pad)):
                    continue
                if bucket == "trunk":
                    trunks.append((px, py, pz, owner))
                elif bucket == "leaf":
                    leaves.append((px, py, pz, owner))
                else:
                    others.append((px, py, pz, owner, label))
                    counts["unclassed"] += 1
    return trunks, leaves, others, counts


def cluster_trunks(trunks):
    """Single-link clustering of trunk points inside CLUSTER_R: one tree per cluster.

    Returns anchors: dicts with x, y, zmin, owners {prefix: n}, n_parts.
    """
    clusters = []  # [members], members are trunk tuples
    for pt in trunks:
        x, y = pt[0], pt[1]
        hit = None
        for cl in clusters:
            if any(math.hypot(x - m[0], y - m[1]) <= CLUSTER_R for m in cl):
                hit = cl
                break
        if hit is None:
            clusters.append([pt])
        else:
            hit.append(pt)
    anchors = []
    for cl in clusters:
        owners = {}
        for m in cl:
            owners[m[3]] = owners.get(m[3], 0) + 1
        anchors.append({"x": sum(m[0] for m in cl) / len(cl),
                        "y": sum(m[1] for m in cl) / len(cl),
                        "zmin": min(m[2] for m in cl),
                        "owners": owners,
                        "owner": max(owners, key=owners.get),
                        "n_parts": len(cl),
                        "leaves": [], "R": 0.0, "z0": 0.0, "z1": 0.0})
    return anchors


def assign_leaves(anchors, leaves):
    """Give each leaf to its nearest anchor inside LEAF_REACH; measure crown shells.

    The shell is an upper bound where crowns interleave (a shared leaf counts for
    every anchor near it). Returns the count of stray leaves (no anchor near enough).
    """
    stray = 0
    for lx, ly, lz, _owner in leaves:
        best, bd = None, LEAF_REACH
        for an in anchors:
            d = math.hypot(lx - an["x"], ly - an["y"])
            if d <= bd:
                best, bd = an, d
        if best is None:
            stray += 1
        else:
            best["leaves"].append((lx, ly, lz))
    for an in anchors:
        if an["leaves"]:
            an["R"] = max(math.hypot(lx - an["x"], ly - an["y"]) for lx, ly, _lz in an["leaves"]) + LEAF_PAD
            an["z0"] = min(lz for _lx, _ly, lz in an["leaves"])
            an["z1"] = max(lz for _lx, _ly, lz in an["leaves"])
    return stray


def find_pairs(anchors):
    """Crown pairs whose plan shells touch or overlap (gap under PAIR_GAP).

    Returns (pairs, in_area) where pairs are (i, j, gap, z_overlap) and in_area
    counts anchors with trunks inside the note's rect.
    """
    pairs = []
    in_area = sum(1 for an in anchors if _in_rect(an["x"], an["y"], AREA))
    for i in range(len(anchors)):
        ai = anchors[i]
        if ai["R"] <= 0.0:
            continue
        for j in range(i + 1, len(anchors)):
            aj = anchors[j]
            if aj["R"] <= 0.0:
                continue
            if not (_in_rect(ai["x"], ai["y"], AREA) or _in_rect(aj["x"], aj["y"], AREA)):
                continue
            dist = math.hypot(ai["x"] - aj["x"], ai["y"] - aj["y"])
            gap = dist - ai["R"] - aj["R"]
            if gap < PAIR_GAP:
                z_overlap = not (ai["z1"] < aj["z0"] or aj["z1"] < ai["z0"])
                pairs.append((i, j, gap, z_overlap))
    pairs.sort(key=lambda p: p[2])
    return pairs, in_area


def band(gap):
    if gap <= -300.0:
        return "deep"
    if gap <= 0.0:
        return "overlap"
    return "touching"


def run():
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    # Idempotent cleanup: only our own prefix, nothing else touched.
    removed = 0
    try:
        own = [a for a in eas.get_all_level_actors() if _label(a).startswith(P)]
    except Exception as ex:  # noqa: BLE001
        raise RuntimeError("could not list level actors: %s" % ex)
    for a in own:
        try:
            eas.destroy_actor(a)
            removed += 1
        except Exception as ex:  # noqa: BLE001
            log("warning: could not destroy %s: %s" % (_label(a), ex))
    log("removed %d %s* actors (own prefix cleanup)" % (removed, P))

    trunks, leaves, others, counts = collect(eas)
    log("scan: %d actors, %d instances; terrain-scale single meshes skipped %d; hidden vegetation %d; "
        "non-tree comps %d; ignored parts (limbs, mulch, grates) %d; unclassed vegetation instances %d"
        % (counts["actors"], counts["instances"], counts["terrain_skipped"],
           counts["hidden_veg"], counts["nonveg"], counts["ignored"], counts["unclassed"]))
    anchors = cluster_trunks(trunks)
    stray = assign_leaves(anchors, leaves)
    with_leaves = sum(1 for an in anchors if an["R"] > 0.0)
    log("trees: %d trunk anchors from %d trunk instances; %d have measured crowns from %d leaf "
        "instances (%d stray leaves past %.0f cm of any trunk)"
        % (len(anchors), len(trunks), with_leaves, len(leaves), stray, LEAF_REACH))

    pairs, in_area = find_pairs(anchors)
    log("trees standing in the note's rect x %.0f..%.0f y %.0f..%.0f: %d of %d anchors"
        % (AREA[0], AREA[1], AREA[2], AREA[3], in_area, len(anchors)))
    by_band = {"deep": 0, "overlap": 0, "touching": 0}
    by_owner = {}
    worst = None
    for i, j, gap, _z in pairs:
        by_band[band(gap)] += 1
        key = "+".join(sorted((anchors[i]["owner"], anchors[j]["owner"])))
        by_owner[key] = by_owner.get(key, 0) + 1
        if worst is None or gap < worst[2]:
            worst = (i, j, gap)
    log("crown pairs touching or overlapping (plan gap under %.0f cm): %d "
        "(deep <= -300 cm: %d; overlap: %d; touching: %d)"
        % (PAIR_GAP, len(pairs), by_band["deep"], by_band["overlap"], by_band["touching"]))
    for key in sorted(by_owner):
        log("  owners %s: %d pairs" % (key, by_owner[key]))
    if worst is not None:
        i, j, gap = worst
        ai, aj = anchors[i], anchors[j]
        log("worst pair: trunks (%.0f, %.0f) R %.0f cm [%s] and (%.0f, %.0f) R %.0f cm [%s]: "
            "crowns cross by %.0f cm"
            % (ai["x"], ai["y"], ai["R"], ai["owner"], aj["x"], aj["y"], aj["R"], aj["owner"], -gap))
    for i, j, gap, z_overlap in pairs[:DETAIL_CAP]:
        ai, aj = anchors[i], anchors[j]
        log("  pair %s: (%.0f, %.0f) R %.0f [%s] <-> (%.0f, %.0f) R %.0f [%s]: gap %.0f cm%s"
            % (band(gap), ai["x"], ai["y"], ai["R"], ai["owner"],
               aj["x"], aj["y"], aj["R"], aj["owner"], gap,
               "" if z_overlap else " (leaf ranges clear in z)"))
    if len(pairs) > DETAIL_CAP:
        log("  ... and %d more pairs (counts above)" % (len(pairs) - DETAIL_CAP))

    # Non-park trees inside the out_park lawn: out_park.py removes treex_ instances
    # here, so any found standing were planted by a later re-run and the remedy is
    # to re-run out_park.py, not new art from this job. Palm wraps (cl235x_) only
    # dress the palms already there, so they are listed apart, not as offenders.
    lawn_guests = [an for an in anchors
                   if an["owner"] != "parkx_" and _in_rect(an["x"], an["y"], LAWN)]
    wraps = [an for an in lawn_guests if an["owner"] == "cl235x_"]
    guests = [an for an in lawn_guests if an["owner"] != "cl235x_"]
    log("non-parkx_ trunk anchors standing inside the out_park lawn rect: %d (%d palm wraps, %d other)"
        % (len(lawn_guests), len(wraps), len(guests)))
    guest_owners = {}
    for an in guests:
        guest_owners[an["owner"]] = guest_owners.get(an["owner"], 0) + 1
    for owner in sorted(guest_owners):
        log("  owner %s: %d anchors" % (owner, guest_owners[owner]))
    for an in guests[:SHORT_CAP]:
        log("  guest tree: trunk (%.0f, %.0f) R %.0f cm [%s, %d parts]"
            % (an["x"], an["y"], an["R"], an["owner"], an["n_parts"]))
    if len(guests) > SHORT_CAP:
        log("  ... and %d more guest trees" % (len(guests) - SHORT_CAP))
    if wraps:
        log("  palm-wrap anchors (dressed palms, not spacing offenders): %d" % len(wraps))

    # Trunks inside the River Walk keep-out (the 346 guard only covers new runs).
    keepout = [(an["x"], an["y"], an["owner"]) for an in anchors if RWK.rw_keepout(an["x"], an["y"])]
    log("trunk anchors inside the River Walk keep-out: %d" % len(keepout))
    for x, y, owner in keepout[:SHORT_CAP]:
        log("  keepout tree: trunk (%.0f, %.0f) [%s]" % (x, y, owner))
    if len(keepout) > SHORT_CAP:
        log("  ... and %d more" % (len(keepout) - SHORT_CAP))

    # Trunks floating over or buried under the traced ground (read-only traces).
    try:
        clear = CC.Clearance(own_prefix=P, log=log)
        bad = []
        ground_fail = 0
        for an in anchors:
            try:
                g = clear.ground(an["x"], an["y"], z_top=GROUND_TOP)
            except Exception:  # noqa: BLE001
                ground_fail += 1
                continue
            if g is None:
                bad.append((an, None))
            elif abs(an["zmin"] - g) > GROUND_TOL:
                bad.append((an, g))
        log("trunk anchors floating over or buried under the traced ground: %d (%d trace failures)"
            % (len(bad), ground_fail))
        for an, g in bad[:SHORT_CAP]:
            if g is None:
                log("  no ground: trunk (%.0f, %.0f) base z %.0f [%s]"
                    % (an["x"], an["y"], an["zmin"], an["owner"]))
            else:
                log("  off ground: trunk (%.0f, %.0f) base z %.0f, ground %.0f [%s]"
                    % (an["x"], an["y"], an["zmin"], g, an["owner"]))
        if len(bad) > SHORT_CAP:
            log("  ... and %d more" % (len(bad) - SHORT_CAP))
    except Exception as ex:  # noqa: BLE001
        log("ground check skipped: clearance scan failed: %s" % ex)

    bare = sum(1 for an in anchors if an["R"] <= 0.0)
    if bare:
        log("anchors with no measured crown (no leaves near the trunk): %d" % bare)
    if counts["unclassed"]:
        seen = {}
        for _x, _y, _z, owner, _lab in others:
            seen[owner] = seen.get(owner, 0) + 1
        for owner in sorted(seen):
            log("  unclassed vegetation owner %s: %d instances (sleeves, shafts, whole-palm meshes)" % (owner, seen[owner]))
    log("loaded 0 assets and 0 materials: this script reads instance transforms and traces ground only.")
    log("placed 0 actors in folder %s, which stays empty by design: spacing the crowns means "
        "rebuilding the parkx_ tree instances at the source (out_park.py), which SAFETY forbids "
        "this script from touching; the measured pairs above are the work list for that source fix."
        % FOLDER)
    log("done: no level change except the own-prefix cleanup; nothing saved.")


if __name__ == "__main__":
    try:
        run()
    except Exception as e:  # noqa: BLE001
        log("FAILED: %s\n%s" % (e, traceback.format_exc()[-2400:]))
    try:
        with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
            _f.write("\n".join(L) + "\n")
    except Exception:  # noqa: BLE001
        pass
