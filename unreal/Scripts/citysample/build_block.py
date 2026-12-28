"""Block A-S1, stage 1, in the test level only: parks the old look-only pieces far below ground (nothing is deleted; every
move is written to parked.json), then runs Epic's ground and buildings+rooftops graphs on our outlines.
Checks that every generated piece stays inside the block. Output: Saved/citysample/build/ (build.log, parked.json, ground_floor.json)."""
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
os.makedirs(OUT, exist_ok=True)
Z = -3800.0
DOWN = 200000.0
WEST = (-16330.0, -9850.0, -10500.0, -1500.0)  # x0, x1, y0, y1: the block without the Paseo shops
OLD = ("towx_", "plzx_", "hbzx_", "carx_", "treex_")
BLDGS = [  # name, x0, x1, y0, y1, height, style, seed
    ("north", -15200, -10600, -5300, -2000, 8000, "CHJ", 3),
    ("southwest", -15200, -13100, -10100, -7000, 5200, "SFD", 5),
    ("southeast", -12600, -10600, -10100, -7000, 3600, "SFE", 9),
]
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
S = {"phase": "warm", "t": time.time(), "i": 0, "jobs": [], "fired": set(), "dirty": []}
open(OUT + "/build.log", "w").close()


def log(m):
    with open(OUT + "/build.log", "a") as f:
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


def rect(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def park():
    rec, n = [], {}
    for a in L.eas.get_all_level_actors():
        lab = a.get_actor_label()
        if not lab.startswith(OLD):
            continue
        hit = False
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            for k in range(c.get_instance_count()):
                t = c.get_instance_transform(k, True)
                p = t.translation
                if WEST[0] <= p.x <= WEST[1] and WEST[2] <= p.y <= WEST[3] and p.z > -10000:
                    rec.append([a.get_path_name(), lab, c.get_name(), k, round(p.x, 2), round(p.y, 2), round(p.z, 2)])
                    t.translation = unreal.Vector(p.x, p.y, p.z - DOWN)
                    c.update_instance_transform(k, t, True, False, True)
                    hit = True
                    g = lab.split("_")[0]
                    n[g] = n.get(g, 0) + 1
            if hit:
                c.mark_render_state_dirty() if hasattr(c, "mark_render_state_dirty") else None
        if hit:
            a.modify(True)
            S["dirty"].append(a)
    json.dump(dict(moved_down_cm=DOWN, columns=["actor", "label", "component", "index", "x", "y", "z before"], rows=rec), open(OUT + "/parked.json", "w"))
    log("parked %d pieces from %d actors: %s" % (len(rec), len(S["dirty"]), n))


def setup():
    old = [a for a in L.eas.get_all_level_actors() if a.get_actor_label().startswith("csx_") and not a.get_actor_label().startswith("csx_cam_")]
    if old:
        raise RuntimeError("block already built: %d csx_ actors" % len(old))
    park()
    x0, x1, y0, y1 = WEST
    S["dirty"].append(L.footprint("csx_lot", rect(*WEST), Z + 2, ["csx_lots", "Lots"]))
    g = L.copy_graph("4_Ground", "Block_Ground")
    L.read_by_tag(g, "Get Lots PCG actor", "csx_lots")
    L.read_by_tag(g, "Get Districts PCG Actor", "csx_no_districts")
    S["jobs"].append(("csx_ground",) + L.volume("csx_ground", g, ((x0 + x1) / 2, (y0 + y1) / 2, Z), (x1 - x0, y1 - y0, 2000)))
    for n, bx0, bx1, by0, by1, h, st, seed in BLDGS:
        tag = "csx_foot_" + n
        S["dirty"].append(L.footprint(tag, rect(bx0, bx1, by0, by1), Z, [tag, "BuildableFootprints"]))
        g = L.copy_graph("5_Buildings", "Block_Building_" + n)
        L.read_by_tag(g, "Get Lots", tag)
        log("%s %s" % (n, L.set_buildings(g, st, h, seed)))
        S["jobs"].append(("csx_bldg_" + n,) + L.volume("csx_bldg_" + n, g, ((bx0 + bx1) / 2, (by0 + by1) / 2, Z + h / 2), (bx1 - bx0 + 400, by1 - by0 + 400, h + 2000)))


def report():
    """Outer limits of everything generated, anything outside the block, and what makes up each ground floor."""
    floor, bad = {}, {}
    for lab, v, _c in S["jobs"]:
        lo, hi, n = [9e9] * 3, [-9e9] * 3, 0
        rows = []
        for c in v.get_components_by_class(unreal.StaticMeshComponent):
            m = c.get_editor_property("static_mesh")
            if not m:
                continue
            b = m.get_bounding_box()
            inst = isinstance(c, unreal.InstancedStaticMeshComponent)
            for k in range(c.get_instance_count() if inst else 1):
                t = c.get_instance_transform(k, True) if inst else c.get_world_transform()
                w = [unreal.MathLibrary.transform_location(t, unreal.Vector(x, y, z)) for x in (b.min.x, b.max.x) for y in (b.min.y, b.max.y) for z in (b.min.z, b.max.z)]
                l3 = [min(getattr(q, ax) for q in w) for ax in "xyz"]
                h3 = [max(getattr(q, ax) for q in w) for ax in "xyz"]
                lo, hi, n = [min(p, q) for p, q in zip(lo, l3)], [max(p, q) for p, q in zip(hi, h3)], n + 1
                if l3[0] < WEST[0] - 600 or h3[0] > WEST[1] + 100 or l3[1] < WEST[2] - 600 or h3[1] > WEST[3] + 600:
                    bad.setdefault(lab + ":" + m.get_name(), []).append([round(x) for x in l3 + h3])
                if "bldg" in lab and l3[2] < Z + 700:
                    rows.append([m.get_name(), c.get_name(), k] + [round(x) for x in l3 + h3])
        floor[lab] = rows
        log("%s: %d pieces, x %.0f..%.0f y %.0f..%.0f z %.0f..%.0f" % (lab, n, lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))
    json.dump(floor, open(OUT + "/ground_floor.json", "w"))
    log("outside the block: " + str({k: (len(v), v[0]) for k, v in bad.items()}))


def finished(n):
    def f(_component):
        S["fired"].add(n)
    return f


def tick(_dt):
    try:
        age = time.time() - S["t"]
        if S["phase"] == "warm" and age > 15:
            go("busy")
            setup()
            go("gen")
        elif S["phase"] == "gen":
            if S["i"] >= len(S["jobs"]):
                go("busy")
                report()
                for q in ["Block_Ground"] + ["Block_Building_" + b[0] for b in BLDGS]:  # or the volumes lose their graphs on reload
                    unreal.EditorAssetLibrary.save_asset(L.DIR + "/" + q, False)
                pk = {a.get_outermost().get_name(): a.get_outermost() for a in S["dirty"] + [j[1] for j in S["jobs"]]}
                wrong = [p for p in pk if "L_Downtown_CitySample_Test" not in p]
                if wrong:
                    return end("STOPPED, would save outside the test level: " + str(wrong[:3]))
                ok = unreal.EditorLoadingAndSavingUtils.save_packages(list(pk.values()), False)
                return end("saved %d packages: %s" % (len(pk), ok))
            lab, _v, c = S["jobs"][S["i"]]
            c.on_pcg_graph_generated_external.add_callable(finished(lab))
            go("wait")
            c.generate_local(True)
        elif S["phase"] == "wait":
            lab, v, _c = S["jobs"][S["i"]]
            if (lab in S["fired"] and age > 4) or age > 240:
                log("%s %.0fs pieces=%d signal=%s" % (lab, age, L.pieces(v), lab in S["fired"]))
                S["i"] += 1
                go("gen")
    except Exception:
        end(traceback.format_exc())


try:
    if not les.load_level(LEVEL):
        raise RuntimeError("could not load " + LEVEL)
    for c in ("t.IdleWhenNotForeground 0", "pcg.Cache.EditorMemoryBudgetMB 1024"):
        unreal.SystemLibrary.execute_console_command(ues.get_editor_world(), c)
    S["t"] = time.time()
    S["h"] = unreal.register_slate_post_tick_callback(tick)
except Exception:
    end(traceback.format_exc())
