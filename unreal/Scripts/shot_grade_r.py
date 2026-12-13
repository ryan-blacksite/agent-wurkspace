"""shot_grade_r (job 326): grade the fixed camera shots with a cheap vision model.

SWARM.md job 326, word for word:
"Grade every shot from 325 with a cheap vision model against the photoreal bar
and the utopia rule; low scores become cleanup rows"
(prefix grdx_, folder none: no level pieces).

What this run does, and where:
- Idempotent cleanup: destroys only its own grdx_ actors (it keeps none),
  then builds nothing: no geometry, no materials, no asset loads.
- It builds nothing in the level and hides nothing: the real deliverable is
  the plain-Python grader unreal/Tools/shot_grade.py (this job's section
  asks for it by name; it is not an Unreal script and runs outside the
  editor, with the vision-model key from the worker's own environment).
- Read-only check: confirms Tools/shot_grade.py is present and reports which
  shots input exists yet (unreal/Shots/<YYYY-MM-DD>/index.json from job 325,
  else the newest origin/shots/<date> branch), so the log shows whether the
  grader has anything to grade. Nothing is graded from inside Unreal.

The grader's rubric (1-10 each, pass mark 7 on every score): photoreal (would
it pass for a photo of a real, high-end place), utopia (places to hang out in
view), finish (roads, kerbs, planting and edges finished). Each shot under the
mark gets one line in unreal/Jobs/SHOT_GRADES.md and one new SWARM.md cleanup
row after the highest job number.

Run in the live editor (PC session only):
    py "Scripts/shot_grade_r.py"
Run the grader itself (any machine with a vision-model key in its environment):
    python3 unreal/Tools/shot_grade.py [--date YYYY-MM-DD] [--dry-run]
Log: shot_grade_r.txt next to this script.
"""
import os
import re
import traceback

import unreal

P = "grdx_"
# No folder: this job places no level pieces (SWARM.md folder: none).

BASE = os.path.splitext(os.path.abspath(__file__))[0]
LOG_PATH = BASE + ".txt"

LINES = []


def log(msg):
    LINES.append(msg)


def newest_local_shots(shots_root):
    best = None
    if os.path.isdir(shots_root):
        for name in sorted(os.listdir(shots_root)):
            if re.match(r"^\d{4}-\d{2}-\d{2}$", name) and os.path.isfile(
                    os.path.join(shots_root, name, "index.json")):
                best = name
    return best


def run():
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

    # ---- 1. idempotent cleanup: only our own prefix, never anything else.
    # This job owns no persistent actors, so this is normally zero.
    removed = 0
    for a in eas.get_all_level_actors():
        try:
            label = a.get_actor_label()
        except Exception:
            continue
        if label.startswith(P):
            eas.destroy_actor(a)
            removed += 1
    log("shot_grade_r: removed %d own-prefix (%s) actors" % (removed, P))

    # ---- 2. the grader this job delivers (plain Python, runs outside Unreal).
    scripts_dir = os.path.dirname(os.path.abspath(__file__))
    unreal_dir = os.path.dirname(scripts_dir)
    tool_path = os.path.join(unreal_dir, "Tools", "shot_grade.py")
    if os.path.isfile(tool_path):
        log("grader present: unreal/Tools/shot_grade.py (%d bytes)"
            % os.path.getsize(tool_path))
    else:
        log("ERROR: unreal/Tools/shot_grade.py missing; the grader was not delivered")
        return

    # ---- 3. read-only: is there a shots input for the grader yet?
    # (Job 325 is still queued on the PC; until it hands in there is nothing
    # to grade. This changes nothing in the level either way.)
    shots_root = os.path.join(unreal_dir, "Shots")
    date = newest_local_shots(shots_root)
    if date is not None:
        try:
            import json as _json
            with open(os.path.join(shots_root, date, "index.json")) as f:
                _data = _json.load(f)
            _shots = _data.get("shots", _data) if isinstance(_data, dict) else _data
            count = len(_shots) if isinstance(_shots, list) else -1
        except (OSError, ValueError):
            count = -1
        log("shots input: unreal/Shots/%s/index.json present (about %d shots); "
            "grade with: python3 unreal/Tools/shot_grade.py --date %s"
            % (date, count, date))
    else:
        log("shots input: none yet (no unreal/Shots/<YYYY-MM-DD>/index.json and "
            "job 325 shot_cams still queued on the PC); grader will report the "
            "same and exit without writing anything.")

    log("done: no actors placed, none hidden, none destroyed but our own "
        "prefix; level untouched and never saved. The grading itself runs "
        "outside the editor via unreal/Tools/shot_grade.py with a "
        "vision-model key from the runner's own environment.")


try:
    run()
except Exception:
    log("ERROR: shot_grade_r failed")
    log(traceback.format_exc())
finally:
    with open(LOG_PATH, "w") as f:
        f.write("\n".join(LINES) + "\n")
