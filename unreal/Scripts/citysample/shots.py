"""Six street-level cameras round block A-S1 in the test level: makes them once (labels csx_cam_*), then takes one
2560x1440 picture and a frame-time reading from each. Set CITYSAMPLE_SHOTS to the output name ("before", "after1" ...).
Saves only the camera actors. Output: Saved/citysample/shots/<name>/."""
import json
import os
import statistics
import time
import traceback

import unreal

TEST = "/Game/Maps/L_Downtown_CitySample_Test"
LEVEL = os.environ.get("CITYSAMPLE_LEVEL_PATH", TEST)  # the main level can be photographed too; it is never saved
NAME = os.environ.get("CITYSAMPLE_SHOTS", "before")
OUT = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()), "citysample", "shots", NAME)
os.makedirs(OUT, exist_ok=True)
EYE = -3800.0 + 170.0
CAMS = [  # name, x, y, pitch, yaw
    ("1_paseo_north_corner", -5650, -500, 9, -139),
    ("2_paseo_south_corner", -5650, -11900, 9, 136),
    ("3_axis_facing_block", -12600, 1750, 14, -90),
    ("4_axis_west_corner", -17700, 300, 9, -49),
    ("5_south_west_corner", -17700, -12100, 9, 45),
    ("6_paseo_shopfronts", -6250, -10200, 3, 101),
]
if os.environ.get("CITYSAMPLE_SET") == "places":  # each walk-in place: from the pavement, then from inside looking back at the door
    CAMS = [
        ("p1_cafe_street", -11700, -1350, 3, -115), ("p1_cafe_inside", -12560, -2900, -4, 40),
        ("p2_lobby_street", -13500, -1350, 3, -115), ("p2_lobby_inside", -13250, -2900, -4, 140),
        ("p3_shop_street", -14359, -10950, 4, 90), ("p3_shop_inside", -13760, -8850, -4, -130),
        ("p4_books_street", -11600, -10800, 3, 120), ("p4_books_inside", -11250, -9150, -4, -130),
    ]
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)


def cmd(c):
    unreal.SystemLibrary.execute_console_command(ues.get_editor_world(), c)


def cameras():
    have = {a.get_actor_label(): a for a in eas.get_all_level_actors() if a.get_actor_label().startswith("csx_cam_")}
    new = []
    for n, x, y, pitch, yaw in CAMS:
        lab = "csx_cam_" + n
        if lab not in have:
            a = eas.spawn_actor_from_class(unreal.CameraActor, unreal.Vector(x, y, EYE), unreal.Rotator(roll=0, pitch=pitch, yaw=yaw))
            a.set_actor_label(lab)
            a.set_folder_path("CitySample/Cameras")
            a.camera_component.set_editor_property("field_of_view", 80.0)
            have[lab] = a
            new.append(a.get_outermost())
        elif abs(have[lab].get_actor_location().x - x) + abs(have[lab].get_actor_location().y - y) > 1:
            have[lab].set_actor_location_and_rotation(unreal.Vector(x, y, EYE), unreal.Rotator(roll=0, pitch=pitch, yaw=yaw), False, True)
            new.append(have[lab].get_outermost())
    if new and LEVEL == TEST:
        unreal.EditorLoadingAndSavingUtils.save_packages(new, True)
    return [have["csx_cam_" + c[0]] for c in CAMS]


PINNED = ("ViewDistance", "AntiAliasing", "Shadow", "GlobalIllumination", "Reflection", "PostProcess", "Texture", "Effects", "Foliage", "Shading")
NO_PICTURES = os.environ.get("CITYSAMPLE_NOPICS") == "1"  # frame times only
ONLY = [n for n in os.environ.get("CITYSAMPLE_ONLY", "").split(",") if n]  # e.g. "3_axis_facing_block" retakes just that one
if ONLY:
    CAMS = [c for c in CAMS if c[0] in ONLY]
if os.path.exists(OUT + "/done.txt"):
    open(OUT + "/done.txt", "w").write("running")
S = {"i": 0, "phase": "warm", "t": time.time(), "dt": [], "cams": None, "task": None, "res": {}}


def finish(msg):
    open(OUT + "/done.txt", "w").write(msg)
    unreal.unregister_slate_post_tick_callback(S["h"])
    if os.environ.get("CITYSAMPLE_QUIT") == "1":
        unreal.SystemLibrary.quit_editor()


def go(phase):
    S["phase"], S["t"], S["dt"] = phase, time.time(), []


def tick(dt):
    try:
        age = time.time() - S["t"]
        if S["phase"] == "warm":
            if age > 20:
                go("move")
            return
        if S["i"] >= len(S["cams"]):
            old = json.load(open(OUT + "/frames.json")) if ONLY and os.path.exists(OUT + "/frames.json") else {}
            iv = unreal.SystemLibrary.get_console_variable_int_value
            S["res"]["_settings"] = dict({q: iv("sg.%sQuality" % q) for q in PINNED}, gi=iv("r.DynamicGlobalIlluminationMethod"), reflections=iv("r.ReflectionMethod"),
                                         max_fps=iv("t.MaxFPS"), view=str(ues.get_level_viewport_size().to_tuple()) if hasattr(ues, "get_level_viewport_size") else "?")
            json.dump(dict(old, **S["res"]), open(OUT + "/frames.json", "w"), indent=1)
            return finish("ok")
        cam, name = S["cams"][S["i"]], CAMS[S["i"]][0]
        if S["phase"] == "move":
            ues.set_level_viewport_camera_info(cam.get_actor_location(), cam.get_actor_rotation())
            go("settle")
        elif S["phase"] == "settle":
            busy = unreal.AssetRegistryHelpers.get_asset_registry().is_loading_assets()
            if (age > (75 if S["i"] == 0 else 15) and not busy) or age > 120:
                go("time")
        elif S["phase"] == "time":
            S["dt"].append(dt)
            if age > 5 and len(S["dt"]) > 20:
                d = sorted(S["dt"])
                S["res"][name] = dict(at=time.strftime("%H:%M:%S"), frames=len(d), median_ms=round(1000 * statistics.median(d), 1), p95_ms=round(1000 * d[int(len(d) * .95)], 1),
                                      fps=round(len(d) / sum(d), 1))
                if NO_PICTURES:
                    S["i"] += 1
                    go("move")
                    return
                go("shot")
                png = OUT + "/" + name + ".png"
                if os.path.exists(png):  # keep the older picture, and never mistake it for the new one
                    os.replace(png, "%s/%s.old%d.png" % (OUT, name, int(time.time())))
                S["task"] = unreal.AutomationLibrary.take_high_res_screenshot(2560, 1440, OUT + "/" + name + ".png", camera=cam)
        elif S["phase"] == "shot":
            if (os.path.exists(OUT + "/" + name + ".png") and age > 3) or age > 180:
                if not os.path.exists(OUT + "/" + name + ".png"):
                    return finish("no picture for " + name)
                S["i"] += 1
                go("move")
    except Exception:
        finish(traceback.format_exc())


try:
    if not ues.get_editor_world().get_path_name().startswith(LEVEL + "."):
        if not les.load_level(LEVEL):
            raise RuntimeError("could not load " + LEVEL)
    for c in ("t.MaxFPS 0", "r.VSync 0", "r.VSyncEditor 0", "t.IdleWhenNotForeground 0", "r.ScreenPercentage 100", "r.HighResScreenshotDelay 90") + tuple("sg.%sQuality 3" % q for q in PINNED):
        cmd(c)
    les.editor_set_viewport_realtime(True)
    les.editor_set_game_view(True)
    S["cams"] = cameras()
    S["h"] = unreal.register_slate_post_tick_callback(tick)
except Exception:
    open(OUT + "/done.txt", "w").write(traceback.format_exc())
    if os.environ.get("CITYSAMPLE_QUIT") == "1":
        unreal.SystemLibrary.quit_editor()
