"""Batch runner with the apply gate (unreal/PIPELINE.md). Normally started by Tools/run_batch.ps1.

Start the editor with -ExecCmds="py <this file>". Runs on the Slate post-tick so the editor stays responsive
between scripts. The script list is order.txt in the runner folder (one script name per line); progress goes to
batch_progress.log there. Runner folder: WURKIT_RUNNER_DIR, default C:/Projects/wurkit/_runner.

Saving (Dec 13): after each script it saves only what that script changed. Packages already dirty before the
script ran (materials Unreal marks dirty on load, for example) are never saved: the Dec 13 batch saved every
dirty package and wrote a broken M_CEO_Walnut while the Fab textures it uses were missing.

Apply gate: before each script it snapshots every actor (label, transform, meshes, materials). After the script:
- an actor whose label prefix the script didn't create this run was deleted, moved or re-materialed, or
- the script's own source names a protected asset folder (PROTECTED) and dirtied an asset there
fails the script. Nothing from it is saved; the runner writes restart.flag so run_batch.ps1 restarts the editor
from disk (throwing the script's changes away), records the failure in apply_failures.tsv and goes on.
At the end it takes the fixed screenshots (SHOTS) into shots/<batch>/ for run_batch.ps1 to compare.
"""
import collections
import os, time, traceback
import unreal

HERE = os.environ.get("WURKIT_RUNNER_DIR", "C:/Projects/wurkit/_runner")
LOG = os.path.join(HERE, "batch_progress.log")
NEXT = os.path.join(HERE, "next_index.txt")
ASYNC_CVAR = "Editor.AsyncStaticMeshCompilation"
PROJ = "C:/Projects/wurkit/bridget/agent-wurkspace/unreal"
SCRIPTS = PROJ + "/Scripts"
CONTENT = PROJ + "/Content"

FAILS = os.path.join(HERE, "apply_failures.tsv")
OWNED = os.path.join(HERE, "owned_prefixes.txt")
FLAG = os.path.join(HERE, "restart.flag")
BATCH = os.environ.get("WURKIT_BATCH", time.strftime("%Y%m%d-%H%M"))
# The tower, the office and their materials: scripts never edit these.
PROTECTED = ("/Game/Materials/", "/Game/Maps/", "/Game/Fab/", "/Game/Furniture/", "/Game/FurnitureHQ/",
             "/Game/Floors89/", "/Game/Art/", "/Game/Kitchen/", "/Game/Lobby/", "/Game/MetaHumans/")
# Fixed camera spots for the before/after screenshots: name, location, (pitch, yaw).
SHOTS = [] if os.environ.get("WURKIT_SHOTS") != "1" else [  # off by default (Ryan, Dec 14: speed first)
    ("ceo_office", (950, 1100, 160), (-10, -125)),
    ("ceo_desk", (700, 1350, 170), (-8, -95)),
    ("downtown", (14000, -6000, 6000), (-22, 15)),
    ("riverwalk", (8300, -19800, -2900), (-22, 90)),
    ("seawall", (30000, -2000, 2500), (-40, -90)),
    ("promenade", (43614, -24800, 2600), (-22, 90)),
    ("trails", (-1300, -14500, -1800), (-28, 90)),
]

ORDER = [l.strip() for l in open(os.path.join(HERE, "order.txt")) if l.strip() and not l.startswith("#")]


def log(msg):
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(time.strftime("%H:%M:%S ") + msg + "\n")


def dirty_names():
    U = unreal.EditorLoadingAndSavingUtils
    return {p.get_name(): p for p in list(U.get_dirty_content_packages()) + list(U.get_dirty_map_packages())}


def owned(name, src):
    """Level actors and maps always; other assets only in a folder the script names in its source."""
    if "/__ExternalActors__/" in name or "/__ExternalObjects__/" in name or name.startswith("/Game/Maps/"):
        return True
    return name.rsplit("/", 1)[0] in src


def save_changed(before, src):
    """Save the packages that became dirty while the script ran and belong to it. Leave everything else alone."""
    now = dirty_names()
    new = {n: p for n, p in now.items() if n not in before}
    keep = [p for n, p in new.items() if owned(n, src)]
    for n in sorted(n for n in new if not owned(n, src))[:20]:
        log("  NOT SAVED (not in a folder this script names) %s" % n)
    for n in sorted(set(now) & set(before))[:20]:
        log("  NOT SAVED (dirty before the script ran) %s" % n)
    ok = unreal.EditorLoadingAndSavingUtils.save_packages(keep, True) if keep else True
    left = len(dirty_names())
    return ok, left, len(keep)


def prefix(label):
    import re
    return re.split(r"[_\d]", label, maxsplit=1)[0] or label


def snapshot():
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    snap = {}
    for a in eas.get_all_level_actors():
        t = a.get_actor_transform()
        l, r, sc = t.translation, t.rotation.rotator(), t.scale3d
        refs = []
        for c in a.get_components_by_class(unreal.PrimitiveComponent):
            if isinstance(c, unreal.StaticMeshComponent) and c.static_mesh:
                refs.append(c.static_mesh.get_path_name())
            try:
                refs.extend(m.get_path_name() for m in c.get_materials() if m)
            except Exception:
                pass
        snap[a.get_path_name()] = (a.get_actor_label(), tuple(round(v, 1) for v in (l.x, l.y, l.z, r.pitch, r.yaw, r.roll, sc.x, sc.y, sc.z)), tuple(refs))
    return snap


def gate(before, after, src, dirty_new):
    """Problems that fail the script, and the prefixes it owns this run."""
    own = {prefix(after[k][0]) for k in after if k not in before}
    probs = []
    for k, v in before.items():
        if prefix(v[0]) in own:
            continue
        if k not in after:
            probs.append("deleted %s" % v[0])
        elif after[k][1] != v[1]:
            probs.append("moved %s" % v[0])
        elif after[k][2] != v[2]:
            probs.append("changed meshes/materials on %s" % v[0])
    # A script may rebuild its own actors, but not end up with much less than it had (Dec 14: a re-run of
    # city_enterable cleared its 377 entx_ tower actors and rebuilt none, and three downtown towers were lost).
    cb = collections.Counter(prefix(v[0]) for v in before.values())
    ca = collections.Counter(prefix(v[0]) for v in after.values())
    for p in own:
        if cb[p] >= 10 and ca[p] < 0.9 * cb[p]:
            probs.append("rebuilt %s smaller: %d -> %d actors" % (p, cb[p], ca[p]))
    for n in dirty_new:
        if n.startswith(PROTECTED) and n.rsplit("/", 1)[0] in src:
            probs.append("edited protected asset %s" % n)
    return probs, own


def pkg_file(pkg):
    if pkg.startswith("/Game/"):
        base = CONTENT + pkg[len("/Game"):]
        return base
    return None


def check_refs():
    """Every mesh/material on a level actor must be a saved asset on disk (or engine content)."""
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    missing, transient, checked = {}, {}, set()
    actors = eas.get_all_level_actors()
    for a in actors:
        for c in a.get_components_by_class(unreal.PrimitiveComponent):
            objs = []
            if isinstance(c, unreal.StaticMeshComponent):
                objs.append(c.static_mesh)
            try:
                objs.extend(c.get_materials())
            except Exception:
                pass
            for o in objs:
                if o is None:
                    continue
                path = o.get_path_name()
                pkg = path.split(".")[0]
                if pkg.startswith("/Engine/Transient") or pkg.startswith("/Temp/"):
                    transient.setdefault(a.get_actor_label(), path)
                    continue
                if pkg in checked:
                    continue
                f = pkg_file(pkg)
                if f is not None and not (os.path.exists(f + ".uasset") or os.path.exists(f + ".umap")):
                    missing.setdefault(pkg, a.get_actor_label())
                checked.add(pkg)
    log("CHECK actors=%d packages=%d missing=%d transient_refs=%d" % (len(actors), len(checked), len(missing), len(transient)))
    for p, lbl in list(missing.items())[:200]:
        log("  MISSING %s (e.g. %s)" % (p, lbl))
    for lbl, p in list(transient.items())[:50]:
        log("  TRANSIENT %s -> %s" % (lbl, p))
    return len(missing), len(transient)


state = {"i": 0, "wait": 0, "done": False, "handle": None, "busy": False, "restart": False, "shot": 0}


def take_shots():
    """One shot per tick: move the viewport camera, then HighResShot on the next frame."""
    d = os.path.join(HERE, "shots", BATCH).replace("\\", "/")
    os.makedirs(d, exist_ok=True)
    i = state["shot"]
    if i >= 2 * len(SHOTS):
        # HighResShot writes a few frames later, and only while the editor keeps ticking: wait (up to ~20 tries)
        # until every file is there.
        missing = [n for n, _, _ in SHOTS if not os.path.exists(os.path.join(d, n + ".png"))]
        if missing and i < 2 * len(SHOTS) + 20:
            state["shot"] += 1
            state["wait"] = 120
            return False
        if missing:
            log("  SHOTS MISSING %s" % ", ".join(missing))
        return True
    name, loc, rot = SHOTS[i // 2]
    if i % 2 == 0:
        unreal.EditorLevelLibrary.set_level_viewport_camera_info(unreal.Vector(*loc), unreal.Rotator(roll=0, pitch=rot[0], yaw=rot[1]))
    else:
        unreal.SystemLibrary.execute_console_command(None, "HighResShot 1600x900 filename=%s/%s.png" % (d, name))
    state["shot"] += 1
    state["wait"] = 120
    return False


def run_one(name):
    path = SCRIPTS + "/" + name + ".py"
    before = dirty_names()
    snap0 = snapshot()
    t0 = time.time()
    res = unreal.PythonScriptLibrary.execute_python_command_ex(
        path, unreal.PythonCommandExecutionMode.EXECUTE_FILE,
        unreal.PythonFileExecutionScope.PUBLIC)
    ok = res[0] if isinstance(res, tuple) else res
    out = res[1] if isinstance(res, tuple) and len(res) > 1 else ""
    errs = []
    try:
        for e in (res[2] if isinstance(res, tuple) and len(res) > 2 else []):
            if e.type == unreal.PythonLogOutputType.ERROR:
                errs.append(str(e.output)[:400])
    except Exception:
        pass
    dt = time.time() - t0
    src = open(path, encoding="utf-8").read()
    probs, own = gate(snap0, snapshot(), src, [n for n in dirty_names() if n not in before])
    if probs:
        log("FAILED GATE %s: %d problems, nothing saved; restarting the editor from disk" % (name, len(probs)))
        for p in probs[:20]:
            log("  " + p)
        with open(FAILS, "a", encoding="utf-8") as f:
            f.write("%s\t%s\t%s\n" % (time.strftime("%Y-%m-%d %H:%M"), name, "; ".join(probs[:5])))
        state["restart"] = True
        return
    with open(OWNED, "a") as f:
        f.write("\n".join(sorted(own)) + "\n")
    sok, left, saved = save_changed(before, src)
    log("RAN %d/%d %s ok=%s %.0fs saved=%d save_ok=%s dirty_left=%d errors=%d" % (
        state["i"] + 1, len(ORDER), name, ok, dt, saved, sok, left, len(errs)))
    for e in errs[:5]:
        log("  ERR " + e.replace("\n", " | "))


def tick(_dt):
    # Scripts pump Slate while they work, which fires this callback again: never re-enter.
    if state["done"] or state["busy"]:
        return
    if state["wait"] > 0:
        state["wait"] -= 1
        return
    try:
        if state["i"] < len(ORDER):
            state["busy"] = True
            try:
                run_one(ORDER[state["i"]])
            finally:
                state["i"] += 1
                with open(NEXT, "w") as f:
                    f.write(str(state["i"]))
                state["wait"] = 30
                state["busy"] = False
            if state["restart"]:
                state["done"] = True
                open(FLAG, "w").write(ORDER[state["i"] - 1])
                unreal.unregister_slate_post_tick_callback(state["handle"])
        elif not take_shots():
            return
        else:
            state["done"] = True
            state["busy"] = True
            log("FINAL dirty_left=%d (not saved; check them by hand)" % len(dirty_names()))
            check_refs()
            unreal.SystemLibrary.execute_console_command(None, "%s %d" % (ASYNC_CVAR, state["async_was"]))
            log("DONE")
            unreal.unregister_slate_post_tick_callback(state["handle"])
    except Exception:
        log("RUNNER EXCEPTION at %d: %s" % (state["i"], traceback.format_exc().replace("\n", " | ")))
        state["busy"] = False
        state["wait"] = 30


def start():
    if os.path.exists(NEXT):
        state["i"] = int(open(NEXT).read().strip() or 0)
    # Same fix as #802: a mesh rebuilt while still in an async build crashes the editor
    # (RenderResource.cpp, "FRenderResource was deleted without being released first").
    state["async_was"] = unreal.SystemLibrary.get_console_variable_int_value(ASYNC_CVAR)
    unreal.SystemLibrary.execute_console_command(None, "%s 0" % ASYNC_CVAR)
    log("START runner at %d/%d (%s), %s was %d, now 0" % (state["i"] + 1, len(ORDER), ORDER[state["i"]] if state["i"] < len(ORDER) else "-", ASYNC_CVAR, state["async_was"]))
    state["wait"] = 600  # let the level and shaders settle first
    state["handle"] = unreal.register_slate_post_tick_callback(tick)


start()
