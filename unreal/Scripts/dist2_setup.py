"""District 2 placeholders (job dist2_setup, label prefix DIST2_).

Ryan (Dec 14): a new district on new land, just outside the old town, inland in the middle of the island, 20-30 floor
towers, skybridges, elevated tram, underground parking, basement jazz club. This lays out the footprint, streets, tram
path, skybridge levels, parking ramps and club stairs as plain grey placeholder boxes from dist2_layout.py, so the
build (DISTRICT2_BUILD_PLAN.md) has named things to replace. Adds actors only; touches nothing that isn't DIST2_.
Runs again safely: it destroys DIST2_ placeholders with the same labels first.   py "Scripts/dist2_setup.py"
"""
import os
import math

import unreal

_here = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "Scripts")
exec(compile(open(os.path.join(_here, "dist2_layout.py"), encoding="utf-8").read().split('if __name__')[0],
             "dist2_layout.py", "exec"))

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
CUBE = unreal.load_asset("/Engine/BasicShapes/Cube")
FOLDER = "District2"

for a in eas.get_all_level_actors():
    if a.get_actor_label().startswith("DIST2_"):
        a.destroy_actor()


def box(label, x0, x1, y0, y1, z0, z1, yaw=0.0, sub=""):
    a = eas.spawn_actor_from_class(unreal.StaticMeshActor,
                                   unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2),
                                   unreal.Rotator(0.0, 0.0, yaw))
    a.static_mesh_component.set_static_mesh(CUBE)
    a.set_actor_scale3d(unreal.Vector(abs(x1 - x0) / 100.0, abs(y1 - y0) / 100.0, abs(z1 - z0) / 100.0))
    a.set_actor_label(label)
    a.set_folder_path(FOLDER + sub)
    return a


d = build()
p = d["pad"]
box("DIST2_Pad", p["x0"], p["x1"], p["y0"], p["y1"], p["bottom"], p["top"], sub="/Land")
for s in d["streets"]:
    box(s["name"], s["x0"], s["x1"], s["y0"], s["y1"], s["z"], s["z"] + 20.0, sub="/Streets")
for l in d["lots"]:
    box(l["name"], l["x0"], l["x1"], l["y0"], l["y1"], PAD_TOP, l["top_z"], sub="/Lots")
t = d["tram"]
for i in range(len(t) - 1):
    (ax, ay, az), (bx, by, bz) = t[i], t[i + 1]
    ln = math.hypot(bx - ax, by - ay)
    yaw = math.degrees(math.atan2(by - ay, bx - ax))
    cx, cy = (ax + bx) / 2, (ay + by) / 2
    a = box("DIST2_TramPath_%02d" % i, cx - ln / 2, cx + ln / 2, cy - 150.0, cy + 150.0, az - 60.0, az, yaw, "/Tram")
for sb in d["skybridges"]:
    box(sb["name"], sb["x0"], sb["x1"], sb["y0"], sb["y1"], sb["z"], sb["z"] + 330.0, sub="/Skybridges")
for cs in d["club_stairs"]:
    box(cs["name"], cs["x0"], cs["x1"], cs["y_top"], cs["y_bottom"], cs["z_bottom"], cs["z_top"], sub="/Club")
for r in d["parking_ramps"]:
    y_a = r["y_top"]
    y_b = y_a + (r["length"] if r["dir"] == "north" else -r["length"])
    box(r["name"], r["x"] - 350.0, r["x"] + 350.0, min(y_a, y_b), max(y_a, y_b), PAD_TOP + r["depth"], PAD_TOP,
        sub="/Parking")
c = d["connector"]
for i in range(len(c) - 1):
    a, b = c[i], c[i + 1]
    box("DIST2_Connector_%02d" % i, min(a["x"], b["x"]) - 750.0, max(a["x"], b["x"]) + 750.0,
        min(a["y"], b["y"]) - 750.0, max(a["y"], b["y"]) + 750.0, min(a["z"], b["z"]) - 40.0,
        max(a["z"], b["z"]), sub="/Connector")
unreal.log("dist2_setup: placeholders done")
