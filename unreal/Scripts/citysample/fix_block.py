"""Block A-S1, stage 2, in the test level only (after build_block.py):
 1. parks the old single-piece glass tower and the loose lights and lamps left inside the new buildings (moved down, nothing deleted),
 2. rebuilds the north building taller, so the block keeps its place in the skyline,
 3. trims Epic's ground to our block: our own sidewalks, kerbs, lamps and cars stay; Epic's paving is kept inside the block line only,
    with its small street furniture set down on our sidewalk.
Output: Saved/citysample/build/fix.log, parked2.json."""
import json
import os
import sys
import time
import traceback

import unreal

sys.path.insert(0, os.environ["CITYSAMPLE_SCRIPTS"])
import csx_lib as L  # noqa: E402

LEVEL = "/Game/Maps/L_Downtown_CitySample_Test"
OUT = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()), "citysample", "build")
DOWN, WALK_Z = 200000.0, -3783.0
X0, X1, Y0, Y1 = -16330.0, -9850.0, -10500.0, -1500.0
CAFE = (-16330.0, -15530.0, -6880.0, -5120.0)
BOXES = [(-15300, -10500, -5400, -1900), (-15300, -13000, -10200, -6900), (-12700, -10500, -10200, -6900)]
NORTH_H = float(os.environ.get("CITYSAMPLE_NORTH_H", "15000"))
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
S = {"phase": "warm", "t": time.time(), "fired": False, "dirty": [], "rec": []}
open(OUT + "/fix.log", "w").close()


def log(m):
    with open(OUT + "/fix.log", "a") as f:
        f.write(time.strftime("%H:%M:%S ") + str(m) + "\n")


def end(m):
    log(m)
    if "h" in S:
        unreal.unregister_slate_post_tick_callback(S["h"])
    if os.environ.get("CITYSAMPLE_QUIT") == "1":
        unreal.SystemLibrary.quit_editor()


def go(p):
    S["phase"], S["t"] = p, time.time()


def inside(p):
    return any(b[0] < p.x < b[1] and b[2] < p.y < b[3] for b in BOXES)


def drop(a, c, k, t, dz=DOWN):
    p = t.translation
    S["rec"].append([a.get_path_name(), a.get_actor_label(), c.get_name(), k, round(p.x, 2), round(p.y, 2), round(p.z, 2), dz])
    t.translation = unreal.Vector(p.x, p.y, p.z - dz)
    c.update_instance_transform(k, t, True, False, True)


def park():
    for a in L.eas.get_all_level_actors():
        lab = a.get_actor_label()
        if lab == "towx_A_S1" or (lab.startswith(("hbzx_", "nl332x_")) and isinstance(a, (unreal.Light, unreal.TextRenderActor)) and inside(a.get_actor_location())):
            p = a.get_actor_location()
            if p.z < -10000:
                continue
            S["rec"].append([a.get_path_name(), lab, "", -1, p.x, p.y, p.z, DOWN])
            a.set_actor_location(unreal.Vector(p.x, p.y, p.z - DOWN), False, True)
            a.modify(True)
            S["dirty"].append(a)
        elif lab.startswith("nl332x_"):
            hit = False
            for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
                for k in range(c.get_instance_count()):
                    t = c.get_instance_transform(k, True)
                    if inside(t.translation) and t.translation.z > -10000:
                        drop(a, c, k, t)
                        hit = True
            if hit:
                a.modify(True)
                S["dirty"].append(a)
    log("parked: %s" % [(r[1], r[3]) for r in S["rec"]])


def trim(v):
    n = dict(kept=0, outside=0, cafe=0, on_our_walk=0)
    left = {}
    for c in v.get_components_by_class(unreal.StaticMeshComponent):
        m = c.get_editor_property("static_mesh")
        if not m:
            continue
        name, b = m.get_path_name(), m.get_bounding_box()
        if not isinstance(c, unreal.InstancedStaticMeshComponent):
            log("ground piece that is not instanced, left alone: " + name)
            continue
        paving = any(s in name for s in ("Plaza", "Sidewalk", "Curb", "curb"))
        for k in range(c.get_instance_count()):
            t = c.get_instance_transform(k, True)
            if t.translation.z < -10000:
                continue
            w = [unreal.MathLibrary.transform_location(t, unreal.Vector(x, y, z)) for x in (b.min.x, b.max.x) for y in (b.min.y, b.max.y) for z in (b.min.z, b.max.z)]
            lo = [min(getattr(q, i) for q in w) for i in "xyz"]
            hi = [max(getattr(q, i) for q in w) for i in "xyz"]
            cx, cy = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
            if hi[0] > CAFE[0] and lo[0] < CAFE[1] - 40 and hi[1] > CAFE[2] + 40 and lo[1] < CAFE[3] - 40:
                drop(v, c, k, t)
                n["cafe"] += 1
            elif lo[0] > X0 - 60 and hi[0] < X1 + 60 and lo[1] > Y0 - 60 and hi[1] < Y1 + 60 and "/Vehicle/" not in name:
                n["kept"] += 1
                left[name.split(".")[-1]] = left.get(name.split(".")[-1], 0) + 1
            elif (not paving and "/Vehicle/" not in name and "Lamp" not in name and max(hi[i] - lo[i] for i in range(3)) < 250 and cx < X1
                  and X0 - 440 < cx and Y0 - 440 < cy < Y1 + 440):
                drop(v, c, k, t, round(lo[2] - WALK_Z, 2))
                n["on_our_walk"] += 1
            else:
                drop(v, c, k, t)
                n["outside"] += 1
    log("ground: %s; kept %s" % (n, left))
    v.modify(True)
    S["dirty"].append(v)


def tick(_dt):
    try:
        age = time.time() - S["t"]
        if S["phase"] == "warm" and age > 15:
            go("busy")
            acts = {a.get_actor_label(): a for a in L.eas.get_all_level_actors() if a.get_actor_label().startswith("csx_")}
            park()
            trim(acts["csx_ground"])
            v = S["v"] = acts["csx_bldg_north"]
            g = L.copy_graph("5_Buildings", "Block_Building_north")
            L.read_by_tag(g, "Get Lots", "csx_foot_north")
            log(L.set_buildings(g, "CHJ", NORTH_H, 3))
            log("graph copy saved: %s" % unreal.EditorAssetLibrary.save_loaded_asset(g, False))
            p, s = v.get_actor_location(), v.get_actor_scale3d()
            v.set_actor_location(unreal.Vector(p.x, p.y, -3800 + NORTH_H / 2), False, True)
            v.set_actor_scale3d(unreal.Vector(s.x, s.y, (NORTH_H + 2000) / 200.0))
            c = S["c"] = v.get_component_by_class(unreal.PCGComponent)

            def f(_component):
                S["fired"] = True
            S["f"] = f
            c.set_graph(g)  # the copies made by build_block.py were not saved, so the volume came back without one
            for lab in ("csx_bldg_southwest", "csx_bldg_southeast"):  # finished pieces stay as they are; saving again drops the dead link
                acts[lab].modify(True)
                S["dirty"].append(acts[lab])
            c.on_pcg_graph_generated_external.add_callable(f)
            go("wait")
            c.generate_local(True)
        elif S["phase"] == "wait" and ((S["fired"] and age > 20) or age > 600):
            v = S["v"]
            log("north: %.0fs signal=%s pieces=%d" % (age, S["fired"], L.pieces(v)))
            if not S["fired"]:
                return end("STOPPED: the north building did not finish, nothing saved")
            o, e = v.get_actor_bounds(False)
            log("north limits x %.0f..%.0f y %.0f..%.0f z ..%.0f" % (o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, o.z + e.z))
            S["dirty"].append(v)
            json.dump(dict(columns=["actor", "label", "component", "index (-1 = whole actor)", "x", "y", "z before", "moved down cm"], rows=S["rec"]), open(OUT + "/parked2.json", "w"))
            pk = {a.get_outermost().get_name(): a.get_outermost() for a in S["dirty"]}
            wrong = [q for q in pk if "L_Downtown_CitySample_Test" not in q]
            if wrong:
                return end("STOPPED, would save outside the test level: " + str(wrong[:3]))
            end("saved %d packages: %s" % (len(pk), unreal.EditorLoadingAndSavingUtils.save_packages(list(pk.values()), False)))
    except Exception:
        end(traceback.format_exc())


try:
    if not les.load_level(LEVEL):
        raise RuntimeError("could not load " + LEVEL)
    unreal.SystemLibrary.execute_console_command(ues.get_editor_world(), "t.IdleWhenNotForeground 0")
    S["t"] = time.time()
    S["h"] = unreal.register_slate_post_tick_callback(tick)
except Exception:
    end(traceback.format_exc())
