"""cl_dt_lane_posts: Downtown avenue A: move the two dark posts out of the traffic lanes (job 218).

SWARM.md job 218, word for word:
"Cleanup: Downtown avenue A: move the two dark posts out of the traffic lanes"
(City cleanup 209-262, Dec 13; label prefix cl218x_, folder City/Cleanup/Downtown.)

unreal/Jobs/CLEANUP_NOTES.md, word for word for this job:
"Downtown: Dark posts stand in the traffic lanes
- Where: avenue x -19330..-16330, about y -18000..-14000. Shot 14_dt_avenueA_north.jpg.
- What's wrong: Two dark slab-like posts stand inside the lanes, next to moving cars.
- Done looks like: Nothing solid stands in a traffic lane. The posts sit on the pavement or the median."

What this script does, and where:
- Avenue A is city_plan.AVENUES[0] (x -19330..-16330); its carriageway is the
  street minus the 5 m sidewalks on both sides. The noted span is y -18000..-14000.
- Idempotent cleanup: destroys only its own cl218x_ actors, then rebuilds nothing.
- Read-only survey: scans the carriageway over the noted span (plus a 2 m margin)
  with city_clear.Clearance and logs every solid standing in the lanes (label,
  bounds, size, class), with post-like solids separated from vehicles and planting.
- Relocation plan: for every post-like solid it probes the ground at the two
  kerb-side pavement spots (60 cm in from each kerb face, same y, the lamp
  convention from street_traffic.py) and logs the ground height and whether that
  spot is clear, so the owning job (or the PC session) can move each post in one
  shot. This script itself moves, hides and destroys nothing but its own prefix:
  the posts belong to another job's script, and under the swarm's additions-only
  and SAFETY rules only that script (or the PC) may move them.
- No new geometry, no new materials, no assets touched, never saves the level.

Run in the live editor (PC session only):
    py "Scripts/cl_dt_lane_posts.py"
Log: cl_dt_lane_posts.txt next to this script.
"""
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import city_plan as CP  # noqa: E402

P = "cl218x_"
FOLDER = "City/Cleanup/Downtown"

BASE = os.path.splitext(os.path.abspath(__file__))[0]
LOG_PATH = BASE + ".txt"

LINES = []


def log(msg):
    LINES.append(msg)


def run():
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

    # ---- 1. idempotent cleanup: only our own prefix, never anything else.
    removed = 0
    for a in eas.get_all_level_actors():
        try:
            label = a.get_actor_label()
        except Exception:
            continue
        if label.startswith(P):
            eas.destroy_actor(a)
            removed += 1
    log("cl_dt_lane_posts: removed %d own-prefix (%s) actors" % (removed, P))

    # ---- 2. geometry of the search, straight from city_plan (nothing invented).
    ave = CP.AVENUES[0]  # (x0, x1, y0, y1) of avenue A
    ax0, ax1 = ave[0], ave[1]
    cx0, cx1 = ax0 + CP.SIDEWALK, ax1 - CP.SIDEWALK  # carriageway between the kerbs
    NY0, NY1 = -18000.0, -14000.0  # the noted span ("about y -18000..-14000")
    MY0, MY1 = NY0 - 200.0, NY1 + 200.0  # survey margin for posts at the span edges
    G = CP.G  # street level
    log("avenue A x %.0f..%.0f, carriageway x %.0f..%.0f, noted span y %.0f..%.0f "
        "(survey y %.0f..%.0f), street z %.0f" % (ax0, ax1, cx0, cx1, NY0, NY1, MY0, MY1, G))

    clear = CC.Clearance(own_prefix=P, log=log)

    # ---- 3. every solid standing in the lanes.
    cands = []
    for i, entry in enumerate(clear.boxes):
        b, who = entry
        if b is None:
            continue
        if not (b[0] < cx1 and cx0 < b[1] and b[2] < MY1 and MY0 < b[3]):
            continue
        if b[4] > G + 400.0:
            # bottom more than 4 m over the street (high beams, gantry arms, signs):
            # not a solid in anyone's way at lane level.
            continue
        if b[5] < G - 100.0:
            continue
        dx, dy, dz = b[1] - b[0], b[3] - b[2], b[5] - b[4]
        ref = clear.refs[i]
        veg = ref is not None and ref[3]
        if veg:
            kind = "vegetation"
        elif max(dx, dy) <= 150.0 and dz >= 100.0:
            kind = "post-like"
        elif max(dx, dy) >= 250.0 and dz <= 260.0:
            kind = "vehicle-like"
        else:
            kind = "structure"
        cands.append({"who": who, "b": b, "dx": dx, "dy": dy, "dz": dz, "kind": kind})
    cands.sort(key=lambda c: (c["b"][2] + c["b"][3]) / 2.0)
    log("lane solids in carriageway x %.0f..%.0f, y %.0f..%.0f: %d "
        "(post-like %d, vehicle-like %d, structure %d, vegetation %d)"
        % (cx0, cx1, MY0, MY1, len(cands),
           sum(1 for c in cands if c["kind"] == "post-like"),
           sum(1 for c in cands if c["kind"] == "vehicle-like"),
           sum(1 for c in cands if c["kind"] == "structure"),
           sum(1 for c in cands if c["kind"] == "vegetation")))
    for c in cands:
        b = c["b"]
        log("  [%s] %s x %.0f..%.0f (%.0f) y %.0f..%.0f (%.0f) z %.0f..%.0f (h %.0f)"
            % (c["kind"], c["who"], b[0], b[1], c["dx"], b[2], b[3], c["dy"],
               b[4], b[5], c["dz"]))

    # ---- 4. relocation plan for each post-like solid: same y, 60 cm in from each
    # kerb face onto the pavement (the street_traffic lamp convention), checked
    # against the ground and against Clearance. Read-only: nothing is moved here.
    posts = [c for c in cands if c["kind"] == "post-like"]
    for c in posts:
        b = c["b"]
        px, py = (b[0] + b[1]) / 2.0, (b[2] + b[3]) / 2.0
        in_span = "inside" if NY0 <= py <= NY1 else "outside (margin)"
        here = clear.ground(px, py)
        log("post %s at x %.0f y %.0f (%s noted span; ground under it %.0f, street %.0f)"
            % (c["who"], px, py, in_span, here if here is not None else float("nan"), G))
        for side, tx in (("west-pavement", cx0 - 60.0), ("east-pavement", cx1 + 60.0)):
            g = clear.ground(tx, py)
            if g is None:
                log("  -> %s x %.0f: no ground (skipped)" % (side, tx))
                continue
            why = clear.blocked_by(tx - 60.0, tx + 60.0, py - 60.0, py + 60.0,
                                   g, g + 320.0, 50.0)
            if why is None:
                log("  -> %s x %.0f: CLEAR, ground z %.0f (move the post here)" % (side, tx, g))
            else:
                log("  -> %s x %.0f: blocked by %s (ground z %.0f)" % (side, tx, why, g))

    log("done: survey-only by design. This script builds no geometry: the posts above "
        "belong to another job's script, and under the additions-only / SAFETY rules only "
        "that script (or the PC session) may move, hide or remove them. Fix at source: "
        "move each post-like solid to the CLEAR pavement spot logged for it, then re-run "
        "this script to confirm zero post-like solids remain in the lanes.")
    log("folder for these actors if any are ever placed: %s" % FOLDER)


try:
    run()
except Exception:
    log("ERROR: cl_dt_lane_posts failed")
    log(traceback.format_exc())
finally:
    with open(LOG_PATH, "w") as f:
        f.write("\n".join(LINES) + "\n")
