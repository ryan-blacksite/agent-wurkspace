"""Floor 10 (level Floor1): rearrange Taylor's office (2026-12-09).

Ryan: "Taylor's office needs major rearranging. Right now, her chair is literally in the door of the room.
Her desk and chair need to be facing the window with her back against that interior wall. Where the bookshelf is.
The couch Needs to have its back against the window. The two chairs that are in there need to be replaced with
nicer waiting chairs by the couch, and there needs to be a small coffee table between them all. Taylor doesn't need
to have two chairs in front of her desk. The bookshelf needs to shift so that Taylor is sitting right in front of it."

The room runs x 1057 (the built-in on the interior west wall) to the window at x ~1488, y -22 (glass wall and hall
door, x 1310..1430) to 780 (CEO wall; the CEO door is on the diagonal in the north-west corner).

- Desk and chair turn to face the window, centred on the built-in's lit shelf section (y 103..297), so Taylor sits
  right in front of the shelves with her back to the interior wall. Her desk things turn and move with the desk.
- The two chrome guest chairs go.
- The velvet sofa moves to the window, its back against the glass, between the window posts and clear of the planter.
- Two velvet lounge chairs (blender/bridget/taylor_lounge_build.py, the sofa's family) sit at either end of a small
  round marble coffee table in front of the sofa. The old glass coffee table goes; its vase and armillary move onto
  the new table. The marble plinth stays where it is, now beside the sofa.
- The desk and lounge downlights follow the desk and the table.
Walls, built-in, floor and finishes are untouched.

Set TAYLOR_LOUNGE_FBX to taylor_lounge_build's output folder, then:  py "Scripts/floor1_taylor_rearrange.py"
Saves only the actors it touches and the two new meshes. Safe to run again.
"""
import math
import os

import unreal

FBX = os.environ.get("TAYLOR_LOUNGE_FBX", "")
DEST = "/Game/FurnitureHQ/kt_furn_ceo"
FOLDER = "Floor1/Rooms/Taylor"
P = "tayo_"
OLD_DESK = (1260.0, 110.0)            # floor1_taylor_office.py's DESK, desk yaw 0, chair at -y
DESK = (1252.0, 200.0)                # new desk centre: on the niche centre line (y 200)
DESK_YAW = -90.0                      # sitter faces +x, the window
SOFA = (1431.0, 586.0, 90.0)          # back against the glass at x ~1478
TABLE = (1310.0, 586.0)
CHAIRS = ((1300.0, 478.0, 0.0), (1300.0, 695.0, 180.0))   # either end of the table, facing it
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
tools = unreal.AssetToolsHelpers.get_asset_tools()
L = []
touched = {}
gone_pkgs = []


def keep(a):
    touched[a.get_package().get_name()] = a


def import_mesh(name, slots):
    path = f"{DEST}/kt_furn_ceo_{name}"
    if FBX:
        t = unreal.AssetImportTask()
        t.filename = os.path.join(FBX, f"{name}.fbx")
        t.destination_path, t.destination_name = DEST, f"kt_furn_ceo_{name}"
        t.automated, t.replace_existing, t.save = True, True, True
        ui = unreal.FbxImportUI()
        ui.import_mesh, ui.import_materials, ui.import_textures, ui.import_animations = True, False, False, False
        ui.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH
        ui.static_mesh_import_data.combine_meshes = True
        ui.static_mesh_import_data.auto_generate_collision = True
        ui.static_mesh_import_data.normal_import_method = unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
        t.options = ui
        tools.import_asset_tasks([t])
    mesh = unreal.load_asset(path)
    if mesh is None:
        raise RuntimeError(f"taylor rearrange: {path} missing; set TAYLOR_LOUNGE_FBX")
    for i, sm in enumerate(mesh.get_editor_property("static_materials")):
        slot = str(sm.get_editor_property("material_slot_name"))
        hit = [m for k, m in slots.items() if slot.startswith(k)]
        if not hit:
            raise RuntimeError(f"taylor rearrange: {name} slot {slot} unmapped")
        mesh.set_material(i, hit[0])
    unreal.EditorAssetLibrary.save_loaded_asset(mesh)
    return mesh


def one(acts, label):
    got = acts.get(label, [])
    if len(got) != 1:
        raise RuntimeError(f"taylor rearrange: expected one {label}, found {len(got)}")
    return got[0]


def set_xy_yaw(a, x, y, yaw=None):
    a.modify()
    p = a.get_actor_location()
    a.set_actor_location(unreal.Vector(x, y, p.z), False, False)
    if yaw is not None:
        r = a.get_actor_rotation()
        a.set_actor_rotation(unreal.Rotator(roll=r.roll, pitch=r.pitch, yaw=yaw), False)
    keep(a)


def spawn(mesh, label, x, y, z, yaw):
    a = ea.spawn_actor_from_object(mesh, unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    keep(a)
    return a


def run():
    ld = unreal.load_asset
    mats = {"black": ld("/Game/Materials/Eli/M_Eli_MatteBlack"), "velvet": ld("/Game/Materials/CEO/M_CEO_Velvet"),
            "pillow_gold": ld("/Game/Materials/CEO/M_CEO_VelvetGold"),
            "marble": ld("/Game/Materials/CEO/M_CEO_MarbleBlack"), "chrome": ld("/Game/Materials/CEO/M_CEO_Chrome")}
    if any(v is None for v in mats.values()):
        raise RuntimeError(f"taylor rearrange: material missing {[k for k, v in mats.items() if v is None]}")
    chair_m = import_mesh("lounge_chair", mats)
    table_m = import_mesh("round_table", mats)

    acts = {}
    for a in ea.get_all_level_actors():
        acts.setdefault(a.get_actor_label(), []).append(a)

    # ---- desk: turn to face the window and centre on the niche; her things turn and move with it
    desk = one(acts, P + "desk")
    if abs(desk.get_actor_rotation().yaw - DESK_YAW) > 1.0:
        ox, oy = OLD_DESK
        c, s = math.cos(math.radians(DESK_YAW)), math.sin(math.radians(DESK_YAW))
        for lab in (P + "chair", P + "lamp", P + "pens", P + "laptop", P + "dish", "prop_12_desk"):
            a = one(acts, lab)
            p = a.get_actor_location()
            rx, ry = p.x - ox, p.y - oy
            set_xy_yaw(a, DESK[0] + rx * c - ry * s, DESK[1] + rx * s + ry * c, a.get_actor_rotation().yaw + DESK_YAW)
        set_xy_yaw(desk, DESK[0], DESK[1], DESK_YAW)
        L.append("desk turned")
    else:
        L.append("desk already turned")

    # ---- out: the two guest chairs and the glass coffee table
    gone = 0
    for lab in (P + "guest_0", P + "guest_1", P + "coffee_table"):
        for a in acts.get(lab, []):
            gone_pkgs.append(a.get_package())
            ea.destroy_actor(a)
            gone += 1
    L.append(f"removed {gone}")

    # ---- sofa to the window
    set_xy_yaw(one(acts, P + "sofa"), SOFA[0], SOFA[1], SOFA[2])

    # ---- small round table and two lounge chairs (replaced if the script runs again)
    for lab in (P + "round_table", P + "lounge_0", P + "lounge_1"):
        for a in acts.get(lab, []):
            gone_pkgs.append(a.get_package())
            ea.destroy_actor(a)
    spawn(table_m, P + "round_table", TABLE[0], TABLE[1], 0.0, 0.0)
    for i, (x, y, yaw) in enumerate(CHAIRS):
        spawn(chair_m, f"{P}lounge_{i}", x, y, 0.0, yaw)
    top = 40.0
    for lab, dx, dy in ((P + "table_vase", -12.0, -10.0), (P + "table_sphere", 14.0, 12.0)):
        a = one(acts, lab)
        a.modify()
        a.set_actor_location(unreal.Vector(TABLE[0] + dx, TABLE[1] + dy, top + (a.get_actor_location().z - 41.3)),
                             False, False)
        keep(a)

    # ---- downlights over the desk and the table (they point straight down, so only x / y move)
    set_xy_yaw(one(acts, P + "spot_desk"), DESK[0], DESK[1])
    set_xy_yaw(one(acts, P + "spot_lounge"), TABLE[0], TABLE[1])

    # the moved and new actors, plus the packages of the removed ones (saving those deletes their files)
    pkgs = [a.get_package() for a in touched.values()] + gone_pkgs
    ok = unreal.EditorLoadingAndSavingUtils.save_packages(pkgs, False)
    L.append(f"saved {len(pkgs)} actor packages ok={ok}")
    L.append(f"dirty map packages left {len(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages())}")


try:
    run()
except Exception:
    import traceback
    L.append(traceback.format_exc())
unreal.log("MCPTAYRE " + " | ".join(L))
open(os.path.join(unreal.Paths.project_saved_dir(), "taylor_rearrange.txt"), "w").write(" | ".join(L) + "\nDONE\n")
