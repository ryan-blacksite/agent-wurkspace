"""cl_dt_debug_text: hide the city-wide floating debug label text (job 215 of the office swarm).

SWARM.md job 215, word for word:
"Cleanup: City-wide: hide the floating debug label text (XWXX_TEXT_...) and stop the script that makes it"

CLEANUP_NOTES.md ("Downtown: Debug text labels show in the scene"), word for word:
- Where: all over downtown and the harbor, for example the sign gantry at about x -17800, y -22000, the Paseo
  shopfronts and the north pad shops.
- What's wrong: White-on-black text such as "XWXX_TEXT_016_SOUTH_GATE_ROAD @(-169,-227,-31)" floats over signs,
  shops, lights and roofs.
- Done looks like: No label text shows in any capture of the city.

What the labels are: unreal/Scripts/city_crossings.py spawns one TextRenderActor per street-name plate
(street_name(): label "xwkx_text_<NNN>_<STREET_NAME>", for example "xwkx_text_016_SOUTH_GATE_ROAD") on the mast
arm of every signalised junction. The notes redact the job prefix as XWXX. In captures they read as floating
white-on-black debug labels, so this job hides every one of them.

What it does (label prefix cl215x_, folder City/Cleanup/Labels):
- Destroys only its own cl215x_* actors at the start, then proceeds (safe to re-run; this script spawns none,
  so there are normally no cl215x_* actors at all).
- Hides every actor whose label starts with "xwkx_text_": actor hidden in game and hidden in the editor,
  component visibility off, collision off. Nothing is destroyed, moved, re-scaled or re-materialled, and no
  other actor is touched: shop signs, BUS STOP blades, marquees and every other legit TextRender sign keep
  showing, because none of them uses the xwkx_text_ label scheme (only city_crossings.py does).
- Needs city_crossings.py to have run in the level: it raises when no xwkx_text_* actor is found at all,
  instead of passing silently over an empty level.
- No Clearance scan and no ground traces: nothing is placed, so there is nothing to clear first.
- Re-running city_crossings.py respawns the texts (it rebuilds its own prefix), so run this script after
  city_crossings whenever crossings re-runs. The permanent stop (no longer spawning floating texts at source)
  belongs in city_crossings.py's street_name() and is not done here: this job never edits another script.

Run in the live editor (PC session only):
    py "Scripts/cl_dt_debug_text.py"
Log: cl_dt_debug_text.txt next to this script.
"""
import os
import traceback

import unreal

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

P = "cl215x_"
LOG = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
TEXT_PREFIX = "xwkx_text_"  # city_crossings.py street_name() labels; the notes redact this prefix as XWXX

L = []


def log(msg):
    L.append(str(msg))


def hide_text_actor(a):
    """Hide one debug label actor: visibility off, hidden in game and in the editor. Never destroyed."""
    lab = a.get_actor_label()
    try:
        loc = a.get_actor_location()
        where = "(%.0f, %.0f, %.0f)" % (loc.x, loc.y, loc.z)
    except Exception:  # noqa: BLE001
        where = "(no location)"
    problems = []
    for what, fn in (("hidden in game", lambda: a.set_actor_hidden_in_game(True)),
                     ("hidden in editor", lambda: a.set_is_temporarily_hidden_in_editor(True)),
                     ("collision off", lambda: a.set_actor_enable_collision(False))):
        try:
            fn()
        except Exception as e:  # noqa: BLE001
            problems.append("%s failed (%s)" % (what, e))
    notes = []
    try:
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            c.set_visibility(False)
            c.set_hidden_in_game(True)
    except Exception as e:  # noqa: BLE001
        notes.append("static mesh components failed (%s)" % e)
    try:
        a.text_render.set_visibility(False)
        a.text_render.set_hidden_in_game(True)
    except Exception as e:  # noqa: BLE001
        notes.append("text component failed (%s)" % e)
    if problems:
        log("HIDE-FAILED %s at %s: %s" % (lab, where, "; ".join(problems)))
        return False
    extra = " [%s]" % "; ".join(notes) if notes else ""
    log("HID %s at %s (not destroyed)%s" % (lab, where, extra))
    return True


def run():
    mine = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in mine:
        ea.destroy_actor(a)
    log("removed %d old %s* actors" % (len(mine), P))

    texts = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(TEXT_PREFIX)]
    if not texts:
        raise RuntimeError("no %s* actors found: run city_crossings.py first (its street_name() texts are "
                           "what this job hides)" % TEXT_PREFIX)
    kinds = {}
    for a in texts:
        try:
            cls = a.get_class().get_name()
        except Exception:  # noqa: BLE001
            cls = "<unknown>"
        kinds[cls] = kinds.get(cls, 0) + 1
    log("found %d %s* actors (%s)" % (len(texts), TEXT_PREFIX,
                                      ", ".join("%s %s" % (v, k) for k, v in sorted(kinds.items()))))
    ok = sum(1 for a in sorted(texts, key=lambda x: x.get_actor_label()) if hide_text_actor(a))
    log("hidden (not destroyed): %d of %d %s* debug labels" % (ok, len(texts), TEXT_PREFIX))
    if ok != len(texts):
        raise RuntimeError("%d of %d debug labels could not be hidden (see HIDE-FAILED lines above)"
                           % (len(texts) - ok, len(texts)))


try:
    run()
except Exception as e:  # noqa: BLE001
    L.append("FAILED: %s" % e)
    L.append(traceback.format_exc()[-1800:])
try:
    with open(LOG, "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
