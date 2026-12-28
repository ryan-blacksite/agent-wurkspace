"""Small-bounds version: a full-size run hung the graphics card (the 3 km Terrain graph is one compute job of over 2 s,
which is Windows' limit). So this skips terrain, background and outskirts, and shrinks the city outline and terrain reads.
Generates Epic's demo city graph by graph (in Epic's own project), then takes the three street camera shots.
Logs time and memory after each graph and stops if free memory drops under 4 GB. Saves nothing in the level.
Output: C:/EpicSamples/out/demo.log and demo_*.png."""
import ctypes
import os
import time
import traceback

import unreal

OUT = "C:/EpicSamples/out"
LEVEL = "/CitySamplePCG/Levels/L_CitySamplePCG_Demo"
os.makedirs(OUT, exist_ok=True)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
open(OUT + "/demo.log", "w").close()


def log(m):
    with open(OUT + "/demo.log", "a") as f:
        f.write(time.strftime("%H:%M:%S ") + str(m) + "\n")


class Mem(ctypes.Structure):
    _fields_ = [("n", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [(k, ctypes.c_ulonglong) for k in ("tp", "ap", "tf", "af", "tv", "av", "ex")]


def free_gb():
    m = Mem()
    m.n = ctypes.sizeof(m)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.ap / 2 ** 30


def cmd(c):
    unreal.SystemLibrary.execute_console_command(ues.get_editor_world(), c)


S = {"phase": "warm", "t": time.time(), "i": 0, "last": 0, "fired": set(), "cams": [], "comps": [], "same": 0}


RUN = ("PCG_2_1_", "PCG_3_1_1_", "PCG_3_1_2_", "PCG_3_1_4_", "PCG_3_2_1_", "PCG_3_3_1_", "PCG_3_3_2_", "PCG_4_1_")
SIZE = 45000.0


def shrink(comps):
    """In memory only: city outline scaled to about SIZE cm across round the main tower, terrain reads limited to match."""
    H = unreal.PCGGraphParametersHelpers
    for a in eas.get_all_level_actors():
        if a.actor_has_tag("City"):
            _o, e = a.get_actor_bounds(False)
            k = SIZE / 2 / max(e.x, e.y)
            a.set_actor_transform(unreal.Transform(location=unreal.Vector(0, 0, 0), rotation=a.get_actor_rotation(), scale=unreal.Vector(k, k, 1)), False, False)
            o, e = a.get_actor_bounds(False)
            log("city outline now centre (%.0f, %.0f) half-size (%.0f, %.0f)" % (o.x, o.y, e.x, e.y))
    for c in comps:
        g = c.get_graph()
        n = 0
        for node in g.get_editor_property("nodes"):
            st = node.get_settings()
            inst = st.get_editor_property("subgraph_instance") if isinstance(st, unreal.PCGSubgraphSettings) else None
            if inst is None or "MeshPartitionBoundSize" not in inst.get_editor_property("parameters_overrides").export_text():
                continue
            H.set_vector_parameter(inst, "MeshPartitionBoundSize", unreal.Vector(SIZE * 1.2, SIZE * 1.2, 30000))
            got = H.get_vector_parameter(inst, "MeshPartitionBoundSize")
            assert got.x < SIZE * 1.3, "terrain bound not applied: " + str(got)
            n += 1
        if n:
            log("%s: %d terrain bounds reduced" % (g.get_name(), n))


def quiet(comps):
    """In memory only: stop the graphs we do not run from regenerating by themselves, and keep the graph cache small."""
    keep = {c.get_path_name() for c in S["comps"]}
    n = 0
    for c in comps:
        if c.get_path_name() not in keep and "Footprint" not in c.get_owner().get_actor_label():
            c.set_editor_property("activated", False)
            n += 1
    cmd("pcg.Cache.EditorMemoryBudgetMB 1024")
    log("switched off %d unused graphs" % n)


def count():
    """What the generated volumes and actors hold, so an empty step shows up."""
    out = {}
    for a in eas.get_all_level_actors():
        k = a.get_actor_label() if isinstance(a, unreal.PCGVolume) else a.get_class().get_name()
        m = sum(c.get_instance_count() for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent))
        if m:
            out[k] = out.get(k, 0) + m
    return out


def street_cams():
    """Epic's Street_3 camera plus two of ours standing on the main roads near the tower."""
    got = [a for a in eas.get_all_level_actors() if a.get_actor_label() == "CineCameraActor_Street_3"]
    for lab, near in (("Artery_2", unreal.Vector(12000, 3000, 0)), ("Artery_1", unreal.Vector(-13000, -7000, 0))):
        sp = next(a for a in eas.get_all_level_actors() if a.get_actor_label() == lab).get_component_by_class(unreal.SplineComponent)
        w = unreal.SplineCoordinateSpace.WORLD
        q = sp.find_location_closest_to_world_location(near, w)
        d = sp.find_direction_closest_to_world_location(near, w)
        hit = unreal.SystemLibrary.line_trace_single(ues.get_editor_world(), unreal.Vector(q.x, q.y, 30000), unreal.Vector(q.x, q.y, -30000),
                                                     unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
        z = hit.to_tuple()[4].z if hit else 2000.0
        r = unreal.MathLibrary.make_rot_from_x(unreal.Vector(d.x, d.y, 0.12))
        a = eas.spawn_actor_from_class(unreal.CameraActor, unreal.Vector(q.x, q.y, z + 170), r)
        a.set_actor_label("ours_on_" + lab)
        a.camera_component.set_editor_property("field_of_view", 80.0)
        log("camera on %s at (%.0f, %.0f, %.0f), ground found=%s" % (lab, q.x, q.y, z + 170, bool(hit)))
        got.append(a)
    return got


def finished(lab):
    def f(_component):
        S["fired"].add(lab)
    return f


def go(p):
    S["phase"], S["t"], S["same"] = p, time.time(), 0


def end(msg):
    log(msg)
    open(OUT + "/demo.done", "w").write(msg)
    unreal.unregister_slate_post_tick_callback(S["h"])
    if os.environ.get("CITYSAMPLE_QUIT") == "1":
        unreal.SystemLibrary.quit_editor()


def tick(_dt):
    try:
        age = time.time() - S["t"]
        if S["phase"] == "warm" and age > 15:
            comps = [c for a in eas.get_all_level_actors() for c in a.get_components_by_class(unreal.PCGComponent)]
            S["comps"] = sorted((c for c in comps if c.get_owner().get_actor_label().startswith(RUN)), key=lambda c: c.get_owner().get_actor_label())
            quiet(comps)
            shrink(S["comps"])
            log("pcg calls: " + ", ".join(n for n in dir(unreal.PCGComponent) if "gener" in n.lower() or "clean" in n.lower()))
            go("gen")
        elif S["phase"] == "gen":
            if S["i"] >= len(S["comps"]):
                log("instances: " + str(count()))
                cmd("pcg.FlushCache")
                S["cams"] = street_cams()
                S["i"] = 0
                log("cameras: " + ", ".join(a.get_actor_label() for a in S["cams"]))
                return go("move")
            c = S["comps"][S["i"]]
            lab = c.get_owner().get_actor_label()
            try:
                c.on_pcg_graph_generated_external.add_callable(finished(lab))
            except Exception as x:
                log("no finish signal: " + str(x)[:120])
            log("start " + lab)
            c.generate_local(True)
            go("wait")
        elif S["phase"] == "wait":
            lab = S["comps"][S["i"]].get_owner().get_actor_label()
            if age < 3 or time.time() - S["last"] < 2:
                return
            S["last"] = time.time()
            n = len(eas.get_all_level_actors())
            S["same"] = S["same"] + 1 if n == S.get("n") else 0
            S["n"] = n
            if free_gb() < 4:
                return end("STOPPED: under 4 GB of memory free during " + lab)
            if (lab in S["fired"] and S["same"] >= 2) or S["same"] >= 45 or age > 900:
                log("%s %.0fs actors=%d free=%.1fGB signal=%s" % (lab, age, n, free_gb(), lab in S["fired"]))
                S["i"] += 1
                go("gen")
        elif S["phase"] == "move":
            if S["i"] >= len(S["cams"]):
                return end("ok")
            a = S["cams"][S["i"]]
            ues.set_level_viewport_camera_info(a.get_actor_location(), a.get_actor_rotation())
            go("settle")
        elif S["phase"] == "settle" and age > (60 if S["i"] == 0 else 20):
            p = "%s/demo_%s.png" % (OUT, S["cams"][S["i"]].get_actor_label())
            S["p"] = p
            go("shot")
            S["task"] = unreal.AutomationLibrary.take_high_res_screenshot(2560, 1440, p, camera=S["cams"][S["i"]])
        elif S["phase"] == "shot" and ((os.path.exists(S["p"]) and age > 4) or age > 90):
            log("shot %s %s" % (S["p"], os.path.exists(S["p"])))
            S["i"] += 1
            go("move")
    except Exception:
        end(traceback.format_exc())


try:
    les.load_level(LEVEL)
    cmd("t.IdleWhenNotForeground 0")
    les.editor_set_viewport_realtime(True)
    les.editor_set_game_view(True)
    S["t"] = time.time()
    S["h"] = unreal.register_slate_post_tick_callback(tick)
except Exception:
    log(traceback.format_exc())
    open(OUT + "/demo.done", "w").write(traceback.format_exc())
    if os.environ.get("CITYSAMPLE_QUIT") == "1":
        unreal.SystemLibrary.quit_editor()
