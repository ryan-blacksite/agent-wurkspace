"""rw_keepout: the River Walk keep-out helper and audit (job 339 of the office swarm; renamed from fix_rw_keepout by Bridget).

Ryan's request (SWARM.md row 339, word for word): "River Walk keep-out: no trees or
palms in the river channel, walkways or inlet, and nothing on Bay Drive where the road
bridge lands".

SWARM.md section 339, word for word: "(a) Add to `district_plan.py` one helper,
`rw_keepout(x, y)`, True inside the River Walk dig as `rw_river.py`'s docstring lists it
(the river channel and plunge pool, both river-level walkways, the inlet north of
`FALLS_Y` to y -9000, and the OUTER_PLOTS and ISLAND_PLOTS arcs), and inside the road
bridge box that `rw_banks.road_bridge()` needs on road_bay_drive (`ROAD_X`, `ROAD_Y`
from `rw_banks.py`, with 3 m extra each side). Use the same constants those scripts use;
don't copy numbers by hand where a constant exists. (b) In every script that places
trees, palms or shrubs in or near the River Walk site, skip any spot where
`DP.rw_keepout(x, y)` is True and log the count skipped. Check at least
`bay_trees_detail.py`, `city_trees.py`, `street_life.py`, `cl_palms.py`,
`cl_bay_drive.py`, `out_park.py`, `out_promenade.py` and the bay/bayx street scripts;
change only the placement checks, nothing else in them. The rw_ scripts plant their own
trees outside the cut and stay as they are. Hand in one branch with all the edits and
list each script changed. Why: the PC found street trees standing in the dry river
channel, and bay shore palms on Bay Drive stopped rw_banks building the road bridge."

What this script builds and where: nothing visible is placed, by design. The keep-out
must stay empty (any piece placed there would itself violate the keep-out and could
block the rw_ builds), and the SAFETY rules for this worker forbid editing any file
other than this script, so the multi-file edit in (a)+(b) above is NOT done here.
Instead this script is the single-script, additions-only enforcement of the same rule:

- It defines `rw_keepout(x, y)` / `rw_keepout_why(x, y)` here, from the same constants
  those scripts use (`district_plan.INLET/FALLS_Y/RING/LOOP_C/OUTER_PLOTS/ISLAND_PLOTS`
  and `rw_banks.ROAD_X/ROAD_Y`, cited not imported: importing `rw_banks.py` would run
  its whole build on import). Owner scripts `import rw_keepout as RWK` and call
  `RWK.rw_keepout(x, y)` with no side effects (the audit below only runs as
  `__main__`).
- When run, it audits the level: every visible vegetation instance (tree/palm/shrub,
  whatever its prefix) and every actor standing in the road-bridge box is tested
  against the keep-out, and each violation is logged with its exact label and position
  so the owner script's re-run (job 341) can be verified. It destroys, hides, moves
  and re-materials nothing except its own `rwkx_` actors from an earlier run.

Where: the River Walk dig in `RW_SITE` (x -3290..20000, y -40000..-12400) plus the road
bridge box on road_bay_drive (x 5800..11200, y -12200..-10000 with the 3 m margin).

Label prefix `rwkx_`, no level folder (row 339: `none (script fixes)`).

Run in the live editor (PC session only):
    py "Scripts/rw_keepout.py"
Log: rw_keepout.txt next to this script.
"""

import math
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import district_plan as DP  # noqa: E402 -- import-safe (no Unreal calls, no build on import)
import city_clear as CC  # noqa: E402 -- import-safe; reused only for is_vegetation()

P = "rwkx_"

# The road bridge box comes from rw_banks.py (ROAD_X/ROAD_Y there). Those names are
# cited, not imported: rw_banks.py builds the whole River Walk on import, so importing
# it here would run its build. Values checked against rw_banks.py on this branch.
ROAD_X = (6100.0, 10900.0)    # rw_banks.ROAD_X: bridge + approach ramps along the road
ROAD_Y = (-11900.0, -10300.0)  # rw_banks.ROAD_Y: road_bay_drive (tower_city_bay.py)
BRIDGE_PAD = 300.0             # 3 m extra each side, per the job text

# Outer lounge-plot ring reaches offset 3080 (rw_river.py OUTER_PLOT_RING there; cited,
# not imported, for the same on-import-build reason as above).
OUTER_PLOT_OUTER = 3080.0

LOG_LINES = []
VIOLATION_DETAIL_CAP = 50


def log(msg):
    LOG_LINES.append(str(msg))


def _inside(x, y, off):
    """True when (x, y) is inside the loop ellipse at ring offset off (rw_river.inside)."""
    a, b = DP.ring(off)
    cx, cy = DP.LOOP_C
    return ((x - cx) / a) ** 2 + ((y - cy) / b) ** 2 <= 1.0


def _offset_theta(x, y):
    """Ring offset and angle (deg 0..360) of (x, y) (rw_river.offset_theta)."""
    cx, cy = DP.LOOP_C
    lo, hi = -DP.LOOP_B + 1.0, 30000.0
    for _ in range(40):
        m = (lo + hi) / 2
        a, b = DP.ring(m)
        if ((x - cx) / a) ** 2 + ((y - cy) / b) ** 2 > 1.0:
            lo = m
        else:
            hi = m
    a, b = DP.ring(hi)
    return hi, math.degrees(math.atan2((y - cy) / b, (x - cx) / a)) % 360.0


def _in_arcs(th, arcs):
    """True when angle th is inside one of the (a0, a1) plot arcs (rw_river.in_arcs)."""
    return any(a0 <= th <= a1 or a0 <= th + 360.0 <= a1 for a0, a1 in arcs)


def rw_keepout_why(x, y):
    """Reasons (x, y) is inside the River Walk keep-out; empty list when it is not."""
    why = []
    # Road bridge box on road_bay_drive, 3 m extra each side.
    if (ROAD_X[0] - BRIDGE_PAD <= x <= ROAD_X[1] + BRIDGE_PAD
            and ROAD_Y[0] - BRIDGE_PAD <= y <= ROAD_Y[1] + BRIDGE_PAD):
        why.append("road_bridge")
    # Inlet north of FALLS_Y up to y -9000 (district_plan.INLET).
    x0, x1, _y0, y1 = DP.INLET
    if x0 <= x <= x1 and DP.FALLS_Y <= y <= y1:
        why.append("inlet")
    # Plunge pool: inlet x, south of FALLS_Y down to the loop, outside the island
    # (rw_river.target digs it only where not inside inner_walk; the island plaza
    # inside inner_walk is job 57's garden, not the dig).
    if x0 <= x <= x1 and DP.LOOP_C[1] <= y <= DP.FALLS_Y \
            and not _inside(x, y, DP.RING["inner_walk"]):
        why.append("plunge_pool")
    # River channel plus both river-level walkways: inside outer_walk, outside
    # inner_walk (covers water inner_edge..outer_edge and walkways either side).
    if _inside(x, y, DP.RING["outer_walk"]) and not _inside(x, y, DP.RING["inner_walk"]):
        why.append("channel_or_walkway")
    # Building plots the PC digs to the walkway (rw_river.plot_dig ranges).
    try:
        o, th = _offset_theta(x, y)
    except Exception:  # noqa: BLE001 -- math failure: treat as outside the plots
        o, th = None, None
    if o is not None:
        if DP.RING["outer_walk"] <= o <= OUTER_PLOT_OUTER and _in_arcs(th, DP.OUTER_PLOTS):
            why.append("outer_plot")
        if DP.RING["island_ring"] <= o <= DP.RING["inner_walk"] and _in_arcs(th, DP.ISLAND_PLOTS):
            why.append("island_plot")
    return why


def rw_keepout(x, y):
    """True inside the River Walk keep-out (the helper SWARM 339 asks for on district_plan)."""
    return bool(rw_keepout_why(x, y))


def _actor_label(a):
    try:
        return a.get_actor_label()
    except Exception:  # noqa: BLE001
        return ""


def audit_keepout(eas):
    """Scan every visible static-mesh instance; log each vegetation instance (and each
    road-bridge-box occupant) inside the keep-out. Read-only: nothing is destroyed,
    hidden, moved or changed."""
    checked_actors = 0
    checked_instances = 0
    hidden_veg = 0
    violations = []   # (label, detail, x, y, why)
    by_prefix = {}
    bridge_blockers = []  # non-vegetation actors with mass in the bridge box
    try:
        actors = eas.get_all_level_actors()
    except Exception as ex:  # noqa: BLE001
        log("audit: could not list level actors: %s" % ex)
        return
    for a in actors:
        label = _actor_label(a)
        if not label or label.startswith(P):
            continue
        try:
            comps = a.get_components_by_class(unreal.StaticMeshComponent)
        except Exception:  # noqa: BLE001
            continue
        if not comps:
            continue
        checked_actors += 1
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
            veg = CC.is_vegetation(label, sm_name, comp_name)
            if not visible:
                if veg:
                    hidden_veg += 1
                continue  # hidden pieces block nothing (city_clear skips them too)
            if isinstance(c, unreal.InstancedStaticMeshComponent):
                try:
                    n = c.get_instance_count()
                except Exception:  # noqa: BLE001
                    continue
                for i in range(n):
                    try:
                        t = c.get_instance_transform(i, True)
                        px, py = float(t.translation.x), float(t.translation.y)
                    except Exception:  # noqa: BLE001
                        continue
                    checked_instances += 1
                    # Anything at all inside the bridge box matters ("nothing on Bay
                    # Drive where the road bridge lands"); vegetation anywhere in the
                    # keep-out matters. Non-vegetation outside the bridge box is fine.
                    in_bridge = (ROAD_X[0] - BRIDGE_PAD <= px <= ROAD_X[1] + BRIDGE_PAD
                                 and ROAD_Y[0] - BRIDGE_PAD <= py <= ROAD_Y[1] + BRIDGE_PAD)
                    why = rw_keepout_why(px, py) if veg else []
                    if veg and why:
                        violations.append((label, "%s#%d" % (comp_name, i), px, py, "+".join(why)))
                        by_prefix[label.split("_")[0] + "_"] = by_prefix.get(label.split("_")[0] + "_", 0) + 1
                    elif in_bridge and not veg:
                        # Only note actors with real mass (city_clear ignores surfaces
                        # under 40 cm and terrain-spanning meshes).
                        try:
                            _o, e = unreal.SystemLibrary.get_component_bounds(c)[:2]
                            tall = 2.0 * float(e.z) >= CC.SURFACE_H
                            solid = 2.0 * float(e.x) < CC.TERRAIN_SPAN or 2.0 * float(e.y) < CC.TERRAIN_SPAN
                        except Exception:  # noqa: BLE001
                            tall, solid = True, True
                        if tall and solid:
                            bridge_blockers.append((label, comp_name, px, py))
            else:
                try:
                    _o, e = unreal.SystemLibrary.get_component_bounds(c)[:2]
                    px, py = float(_o.x), float(_o.y)
                except Exception:  # noqa: BLE001
                    continue
                checked_instances += 1
                in_bridge = (ROAD_X[0] - BRIDGE_PAD <= px <= ROAD_X[1] + BRIDGE_PAD
                             and ROAD_Y[0] - BRIDGE_PAD <= py <= ROAD_Y[1] + BRIDGE_PAD)
                why = rw_keepout_why(px, py) if veg else []
                if veg and why:
                    violations.append((label, comp_name, px, py, "+".join(why)))
                    by_prefix[label.split("_")[0] + "_"] = by_prefix.get(label.split("_")[0] + "_", 0) + 1
                elif in_bridge and not veg:
                    try:
                        tall = 2.0 * float(e.z) >= CC.SURFACE_H
                        solid = 2.0 * float(e.x) < CC.TERRAIN_SPAN or 2.0 * float(e.y) < CC.TERRAIN_SPAN
                    except Exception:  # noqa: BLE001
                        tall, solid = True, True
                    if tall and solid:
                        bridge_blockers.append((label, comp_name, px, py))
    log("audit: scanned %d actors, %d visible mesh instances/parts" % (checked_actors, checked_instances))
    if hidden_veg:
        log("audit: %d hidden vegetation parts skipped (hidden blocks nothing)" % hidden_veg)
    log("audit: %d vegetation instances inside the keep-out" % len(violations))
    for pre in sorted(by_prefix):
        log("audit:   owner prefix %s: %d keep-out violations" % (pre, by_prefix[pre]))
    for label, detail, px, py, why in violations[:VIOLATION_DETAIL_CAP]:
        log("audit:   KEEPOUT %s %s at (%.0f, %.0f): %s" % (label, detail, px, py, why))
    if len(violations) > VIOLATION_DETAIL_CAP:
        log("audit:   ... and %d more (counts above)" % (len(violations) - VIOLATION_DETAIL_CAP))
    log("audit: %d non-vegetation actors standing in the road-bridge box" % len(bridge_blockers))
    for label, detail, px, py in bridge_blockers[:VIOLATION_DETAIL_CAP]:
        log("audit:   BRIDGEBOX %s %s at (%.0f, %.0f)" % (label, detail, px, py))
    if len(bridge_blockers) > VIOLATION_DETAIL_CAP:
        log("audit:   ... and %d more" % (len(bridge_blockers) - VIOLATION_DETAIL_CAP))


def run():
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    # Idempotent cleanup: only our own prefix, nothing else touched.
    removed = 0
    try:
        own = [a for a in eas.get_all_level_actors()
               if _actor_label(a).startswith(P)]
    except Exception as ex:  # noqa: BLE001
        raise RuntimeError("could not list level actors: %s" % ex)
    for a in own:
        try:
            eas.destroy_actor(a)
            removed += 1
        except Exception as ex:  # noqa: BLE001
            log("warning: could not destroy %s: %s" % (_actor_label(a), ex))
    log("removed %d %s* actors (own prefix cleanup)" % (removed, P))
    log("keep-out: inlet x %.0f..%.0f y %.0f..%.0f; channel/walkways ring outer_walk..inner_walk "
        "round (%.0f, %.0f); plots outer %d arcs + island %d arcs; road bridge x %.0f..%.0f "
        "y %.0f..%.0f (+%.0f cm each side)"
        % (DP.INLET[0], DP.INLET[1], DP.FALLS_Y, DP.INLET[3], DP.LOOP_C[0], DP.LOOP_C[1],
           len(DP.OUTER_PLOTS), len(DP.ISLAND_PLOTS),
           ROAD_X[0], ROAD_X[1], ROAD_Y[0], ROAD_Y[1], BRIDGE_PAD))
    audit_keepout(eas)
    log("placed 0 actors: the keep-out must stay empty, and SAFETY forbids touching "
        "other jobs' actors, so this script only defines rw_keepout() and audits.")
    log("done: no level change except the own-prefix cleanup; nothing saved.")


if __name__ == "__main__":
    try:
        run()
    except Exception as e:  # noqa: BLE001
        log("FAILED: %s\n%s" % (e, traceback.format_exc()[-2400:]))
    try:
        with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
            _f.write("\n".join(LOG_LINES) + "\n")
    except Exception:  # noqa: BLE001
        pass
