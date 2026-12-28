"""One sample building per Epic style in a blank level (/Game/CitySampleBlock/L_StyleSheet, kept off GitHub), so the modern
styles can be picked by eye and the buildings graph is proved in our project. Never opens our city levels.
Output: Saved/citysample/styles/ (style_<n>.png, styles.log)."""
import os
import sys
import time
import traceback

import unreal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.environ["CITYSAMPLE_SCRIPTS"])
import csx_lib as L  # noqa: E402

OUT = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()), "citysample", "styles")
os.makedirs(OUT, exist_ok=True)
STYLES = os.environ.get("CITYSAMPLE_STYLES", "CHA,CHB,CHC,CHD,CHE,CHF,CHG,CHH,CHI,CHJ,NYAA,NYG,NYGA,NYH,QBA,QBAA,SFA,SFB,SFC,SFD,SFE,SFJ").split(",")
PER_ROW, STEP, SIDE, HIGH = 4, 5500.0, 3000.0, 4000.0
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
S = {"phase": "warm", "t": time.time(), "i": 0, "vols": [], "fired": set()}
open(OUT + "/styles.log", "w").close()


def log(m):
    with open(OUT + "/styles.log", "a") as f:
        f.write(time.strftime("%H:%M:%S ") + str(m) + "\n")


def end(m):
    log(m)
    open(OUT + "/done.txt", "w").write(m)
    if "h" in S:
        unreal.unregister_slate_post_tick_callback(S["h"])
    if os.environ.get("CITYSAMPLE_QUIT") == "1":
        unreal.SystemLibrary.quit_editor()


def go(p):
    S["phase"], S["t"] = p, time.time()


def spot(k):
    return (k % PER_ROW) * STEP, (k // PER_ROW) * STEP * 3


def setup():
    if not les.new_level(L.DIR + "/L_StyleSheet"):
        raise RuntimeError("could not make the blank level")
    sun = L.eas.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 5000), unreal.Rotator(roll=0, pitch=-42, yaw=65))
    sun.get_component_by_class(unreal.DirectionalLightComponent).set_editor_property("atmosphere_sun_light", True)
    L.eas.spawn_actor_from_class(unreal.SkyAtmosphere, unreal.Vector(0, 0, 0))
    sky = L.eas.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 3000))
    sky.get_component_by_class(unreal.SkyLightComponent).set_editor_property("real_time_capture", True)
    fl = L.eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(8000, 40000, -10))
    fl.static_mesh_component.set_static_mesh(unreal.load_asset("/Engine/BasicShapes/Plane"))
    fl.set_actor_scale3d(unreal.Vector(1500, 1500, 1))
    for k, st in enumerate(STYLES):
        x, y = spot(k)
        h = SIDE / 2
        tag = "csx_style_" + st
        L.footprint("foot_" + st, [(x - h, y - h), (x + h, y - h), (x + h, y + h), (x - h, y + h)], 0.0, [tag, "BuildableFootprints"])
        g = L.copy_graph("5_Buildings", "Style_" + st)
        a = L.read_by_tag(g, "Get Lots", tag)
        b = L.set_buildings(g, st, HIGH, 7)
        if k == 0:
            log("first graph settings: %s | %s" % (a[:250], b))
        S["vols"].append((st,) + L.volume("gen_" + st, g, (x, y, 2500), (SIDE + 1000, SIDE + 1000, 6000)))


def tick(_dt):
    try:
        age = time.time() - S["t"]
        if S["phase"] == "warm" and age > 5:
            go("gen")
        elif S["phase"] == "gen":
            if S["i"] >= len(S["vols"]):
                S["i"] = 0
                made = [s for s, v, _c in S["vols"] if L.pieces(v)]
                log("made %d of %d: %s" % (len(made), len(STYLES), ",".join(made)))
                return go("move") if made else end("NOTHING GENERATED")
            st, _v, c = S["vols"][S["i"]]
            try:
                c.on_pcg_graph_generated_external.add_callable(finished(st))
            except Exception as x:
                log("signal: " + str(x)[:120])
            go("wait")
            c.generate_local(True)
        elif S["phase"] == "wait":
            st, v, _c = S["vols"][S["i"]]
            if (st in S["fired"] and age > 2) or age > 90:
                log("%s %.0fs pieces=%d signal=%s" % (st, age, L.pieces(v), st in S["fired"]))
                S["i"] += 1
                go("gen")
        elif S["phase"] == "move":
            if S["i"] * PER_ROW >= len(STYLES):
                return end("ok")
            y = S["i"] * STEP * 3
            S["loc"], S["rot"] = unreal.Vector(1.5 * STEP, y - 10500, 1500), unreal.Rotator(roll=0, pitch=3, yaw=90)
            ues.set_level_viewport_camera_info(S["loc"], S["rot"])
            go("settle")
        elif S["phase"] == "settle" and age > (60 if S["i"] == 0 else 15):
            cam = L.eas.spawn_actor_from_class(unreal.CameraActor, S["loc"], S["rot"])
            cam.camera_component.set_editor_property("field_of_view", 95.0)
            S["p"] = "%s/style_%d.png" % (OUT, S["i"] + 1)
            if os.path.exists(S["p"]):
                os.remove(S["p"])
            go("shot")
            S["task"] = unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, S["p"], camera=cam)
        elif S["phase"] == "shot" and ((os.path.exists(S["p"]) and age > 3) or age > 90):
            log("shot %d saved=%s: %s" % (S["i"] + 1, os.path.exists(S["p"]), ",".join(STYLES[S["i"] * PER_ROW:(S["i"] + 1) * PER_ROW])))
            S["i"] += 1
            go("move")
    except Exception:
        end(traceback.format_exc())


def finished(st):
    def f(_component):
        S["fired"].add(st)
    return f


try:
    setup()
    for c in ("t.IdleWhenNotForeground 0", "pcg.Cache.EditorMemoryBudgetMB 1024"):
        unreal.SystemLibrary.execute_console_command(ues.get_editor_world(), c)
    les.editor_set_viewport_realtime(True)
    les.editor_set_game_view(True)
    S["t"] = time.time()
    S["h"] = unreal.register_slate_post_tick_callback(tick)
except Exception:
    end(traceback.format_exc())
