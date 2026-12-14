"""Batch runner: re-run the city batch, one script per step, saving every dirty package after each.

Start the editor with -ExecCmds="py <this file>". Runs on the Slate post-tick so the editor stays responsive
between scripts. The script list is order.txt in the runner folder (one script name per line); progress goes to
batch_progress.log there. Runner folder: WURKIT_RUNNER_DIR, default C:/Projects/wurkit/_runner.

Saving (Dec 13): after each script it saves only what that script changed. Packages already dirty before the
script ran (materials Unreal marks dirty on load, for example) are never saved: the Dec 13 batch saved every
dirty package and wrote a broken M_CEO_Walnut while the Fab textures it uses were missing.
"""
import os, time, traceback
import unreal

HERE = os.environ.get("WURKIT_RUNNER_DIR", "C:/Projects/wurkit/_runner")
LOG = os.path.join(HERE, "batch_progress.log")
NEXT = os.path.join(HERE, "next_index.txt")
ASYNC_CVAR = "Editor.AsyncStaticMeshCompilation"
PROJ = "C:/Projects/wurkit/bridget/agent-wurkspace/unreal"
SCRIPTS = PROJ + "/Scripts"
CONTENT = PROJ + "/Content"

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


state = {"i": 0, "wait": 0, "done": False, "handle": None, "busy": False}


def run_one(name):
    path = SCRIPTS + "/" + name + ".py"
    before = dirty_names()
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
    sok, left, saved = save_changed(before, open(path, encoding="utf-8").read())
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
