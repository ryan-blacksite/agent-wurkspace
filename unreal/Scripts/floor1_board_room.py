"""Floor 10 (the Floor1 layout): make the board room an executive board room (2026-12-09).

Ryan: "This wall in the top conference room needs to be the nice wood walls like Eli's office, and it needs to have
a large TV screen on it. The opposite wall (which is currently glass) needs to also have that wood, along with the
portion of the wall where the elevator is. The ceiling needs to be spiced up as well. This is the executive board
room. It needs to look like it."

Room: x -1475..-1060, y -1325..-525 (room_boardroom). Exterior windows on the west stay as they are.
- Walnut slat walls (Eli's #74 panel, felt + slats + warm LED ends; blender/bridget/board_room_build.py):
  north end wall (wall_solid_18, face y -532), the south window wall (wall_window_3, face y -1332) and the elevator
  wall: wall_solid_17 (face x -1068) and the hall glass in front of the lift, from the south corner to the door post
  at y -918. The glass door and the glass beyond it stay.
- A 90-inch TV centred on the north wall over the head of the table. The small Wurkit sign on that wall is parked
  (hidden, folder Floor1/Parked; Ryan: "The Wurkit sign needs to be taken down off of the wall").
- Ceiling: a 28 cm dropped soffit around the room with a warm LED line along its inner edge and up-lights washing
  the tray, a walnut panel in the tray over the table (the two downlights move to its underside), and a long black
  linear pendant over the table with two warm down-spots.
- The canvas on the elevator wall and the two planters against the north and south walls step out onto the slats.

Table, chairs and windows are untouched. Sets every piece by label, so it is safe to run again. Saves only the
packages of the actors it makes or moves (other unsaved editor work is left alone).
    py "Scripts/floor1_board_room.py" "<folder with board_room_build's .fbx files>"
"""
import os
import sys

import unreal

FBX = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("BOARD_FBX", "")
DEST = "/Game/FurnitureHQ/kt_furn_ceo"
FOLDER = "Floor1/Rooms/Board"
P = "brd_"
CUBE = "/Engine/BasicShapes/Cube"
SLAT_H, WALL_TOP = 318.0, 378.0
WALNUT, LED, BLACK = "/Game/Materials/Kitchen/M_Kitchen_Walnut", "/Game/Materials/CEO/M_CEO_LED", "/Game/Materials/M_Frame"

# name: (origin x, origin y, yaw, LED ends); panels run along local +X from the origin and face local +Y
PANELS = {
    "n": (-1064.0, -532.0, 180.0),    # faces -Y into the room, runs west to the window
    "s": (-1481.0, -1332.0, 0.0),     # faces +Y, runs east to the elevator wall
    "e": (-1068.0, -1330.0, 90.0),    # faces -X, runs north over the lift glass to the door post (y -918)
}
SLAT_D = 2.1
X0, X1, Y0, Y1 = -1481.0, -1064.0, -1330.0, -534.0      # room inside the slats
SOFFIT_W, Z_SOFFIT, Z_CEIL = 75.0, 316.0, 344.0
TX0, TX1, TY0, TY1 = X0 + SOFFIT_W, -1140.0, Y0 + SOFFIT_W, Y1 - SOFFIT_W   # the tray opening

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
tools = unreal.AssetToolsHelpers.get_asset_tools()
acts = {a.get_actor_label(): a for a in ea.get_all_level_actors()}
touched, L = [], []


def import_panel(name):
    t = unreal.AssetImportTask()
    t.filename = os.path.join(FBX, f"slats_board_{name}.fbx")
    t.destination_path, t.destination_name = DEST, f"kt_furn_ceo_slats_board_{name}"
    t.automated, t.replace_existing, t.save = True, True, True
    ui = unreal.FbxImportUI()
    ui.import_mesh, ui.import_materials, ui.import_textures, ui.import_animations = True, False, False, False
    ui.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH
    ui.static_mesh_import_data.combine_meshes = True
    ui.static_mesh_import_data.auto_generate_collision = True
    t.options = ui
    tools.import_asset_tasks([t])
    mesh = unreal.load_asset(f"{DEST}/kt_furn_ceo_slats_board_{name}")
    if mesh is None:
        raise RuntimeError(f"slats_board_{name}.fbx did not import")
    slots = {"oak": WALNUT, "felt": "/Game/Materials/CEO/M_CEO_Felt", "black": BLACK, "led": LED}
    for i, sm in enumerate(mesh.get_editor_property("static_materials")):
        slot = str(sm.get_editor_property("material_slot_name"))
        for key, path in slots.items():
            if slot.startswith(key):
                mesh.set_material(i, unreal.load_asset(path))
    unreal.EditorAssetLibrary.save_loaded_asset(mesh)
    return mesh


def mesh_actor(label, mesh, loc, rot=unreal.Rotator(0, 0, 0), scale=unreal.Vector(1, 1, 1), mat=None):
    a = acts.get(label)
    if a is None:
        a = ea.spawn_actor_from_object(mesh, loc, rot)
        a.set_actor_label(label)
        acts[label] = a
    else:
        a.static_mesh_component.set_static_mesh(mesh)
        a.set_actor_location(loc, False, False)
        a.set_actor_rotation(rot, False)
    a.set_actor_scale3d(scale)
    if mat:
        a.static_mesh_component.set_material(0, mat)
    a.set_folder_path(FOLDER)
    touched.append(a)
    return a


def box(name, x0, x1, y0, y1, z0, z1, mat):
    return mesh_actor(P + name, unreal.load_asset(CUBE),
                      unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), unreal.Rotator(0, 0, 0),
                      unreal.Vector(abs(x1 - x0) / 100, abs(y1 - y0) / 100, abs(z1 - z0) / 100), mat)


def light(cls, name, loc, rot):
    a = acts.get(P + name)
    if a is None:
        a = ea.spawn_actor_from_class(cls, loc, rot)
        a.set_actor_label(P + name)
        acts[P + name] = a
    else:
        a.set_actor_location(loc, False, False)
        a.set_actor_rotation(rot, False)
    a.set_folder_path(FOLDER)
    touched.append(a)
    return a


def warm(c, intensity, radius):
    c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    c.set_editor_property("intensity", intensity)
    c.set_editor_property("attenuation_radius", radius)
    c.set_editor_property("use_temperature", True)
    c.set_editor_property("temperature", 2900.0)


def place(label, x=None, y=None, z=None, yaw=None):
    a = acts.get(label)
    if a is None:
        L.append(f"{label} MISSING")
        return
    p = a.get_actor_location()
    a.set_actor_location(unreal.Vector(p.x if x is None else x, p.y if y is None else y, p.z if z is None else z),
                         False, False)
    if yaw is not None:
        r = a.get_actor_rotation()
        a.set_actor_rotation(unreal.Rotator(roll=r.roll, pitch=r.pitch, yaw=yaw), False)
    touched.append(a)


def park(label):
    a = acts.get(label)
    if a is None:
        L.append(f"{label} MISSING")
        return
    a.modify()
    p = a.get_actor_location()
    if p.z > -500:
        a.set_actor_location(unreal.Vector(p.x, p.y, p.z - 1000.0), False, False)
    a.set_actor_hidden_in_game(True)
    a.set_is_temporarily_hidden_in_editor(True)
    a.set_folder_path("Floor1/Parked")
    touched.append(a)


def run():
    if not FBX or not os.path.isdir(FBX):
        raise RuntimeError("pass the folder with board_room_build's .fbx files")
    walnut, led, black = (unreal.load_asset(p) for p in (WALNUT, LED, BLACK))
    white = acts["roof_f10_ceiling_1"].static_mesh_component.get_material(0)
    tv_frame = acts["brk_tv_frame"].static_mesh_component.get_material(0)
    tv_screen = acts["brk_tv_screen"].static_mesh_component.get_material(0)

    # 1. slat walls
    for name, (x, y, yaw) in PANELS.items():
        mesh_actor(f"{P}slats_{name}", import_panel(name), unreal.Vector(x, y, 0.0), unreal.Rotator(0, 0, yaw),
                   unreal.Vector(1.0, 1.0, WALL_TOP / SLAT_H))

    # 2. the TV on the north wall, centred on the table; the Wurkit sign that hung there is parked
    tx, tz, face = -1270.0, 165.0, -532.0 - SLAT_D
    box("tv_frame", tx - 100, tx + 100, face - 5.0, face, tz - 57.5, tz + 57.5, tv_frame)
    box("tv_screen", tx - 97, tx + 97, face - 5.4, face - 5.0, tz - 54.5, tz + 54.5, tv_screen)
    park("brand_Wurkit_1_logo")

    # 3. ceiling: soffit, LED line, up-lights, walnut tray panel, pendant
    box("soffit_n", X0, X1, TY1, Y1, Z_SOFFIT, Z_CEIL, white)
    box("soffit_s", X0, X1, Y0, TY0, Z_SOFFIT, Z_CEIL, white)
    box("soffit_w", X0, TX0, TY0, TY1, Z_SOFFIT, Z_CEIL, white)
    box("soffit_e", TX1, X1, TY0, TY1, Z_SOFFIT, Z_CEIL, white)
    lz0, lz1 = Z_SOFFIT + 0.5, Z_SOFFIT + 2.0
    box("cove_n", TX0, TX1, TY1 - 0.5, TY1, lz0, lz1, led)
    box("cove_s", TX0, TX1, TY0, TY0 + 0.5, lz0, lz1, led)
    box("cove_w", TX0, TX0 + 0.5, TY0, TY1, lz0, lz1, led)
    box("cove_e", TX1 - 0.5, TX1, TY0, TY1, lz0, lz1, led)
    for i, x in enumerate((TX0 + 12, TX1 - 12)):
        r = light(unreal.RectLight, f"cove_up_{i}", unreal.Vector(x, (TY0 + TY1) / 2, Z_SOFFIT + 4),
                  unreal.Rotator(0, 90, 0))
        c = r.rect_light_component
        warm(c, 6.0, 320.0)
        c.set_editor_property("source_width", TY1 - TY0 - 40)
        c.set_editor_property("source_height", 4.0)
    box("tray_walnut", -1370, -1170, -1225, -640, Z_CEIL - 3.0, Z_CEIL, walnut)
    for k in ("roof_f10_downlight_10", "roof_f10_downlight_10_trim", "roof_f10_downlight_20", "roof_f10_downlight_20_trim"):
        place(k, z=Z_CEIL - 3.2)
    py0, py1, pz = -1085.0, -765.0, 212.0
    box("pendant_bar", -1278, -1262, py0, py1, pz, pz + 6, black)
    box("pendant_lens", -1275, -1265, py0 + 4, py1 - 4, pz - 0.5, pz, led)
    for i, y in enumerate((py0 + 40, py1 - 40)):
        box(f"pendant_cable_{i}", -1270.3, -1269.7, y - 0.3, y + 0.3, pz + 6, Z_CEIL - 3.0, black)
        s = light(unreal.SpotLight, f"pendant_spot_{i}", unreal.Vector(-1270, y, pz - 2), unreal.Rotator(0, -90, 0))
        c = s.spot_light_component
        warm(c, 30.0, 500.0)
        c.set_editor_property("outer_cone_angle", 50.0)
        c.set_editor_property("inner_cone_angle", 30.0)

    # 4. pieces against the new walls step out onto the slats
    place("art_room_boardroom_0_canvas_forms", x=-1068.0 - SLAT_D - 0.5)
    place("furn_260_kt.furn.planter.floor", y=-1286.0)
    place("furn_261_kt.furn.planter.floor", y=-584.0)

    pkgs = list({a.get_package().get_name(): a.get_package() for a in touched}.values())
    ok = unreal.EditorLoadingAndSavingUtils.save_packages(pkgs, False)
    L.append(f"{len(touched)} actors set, {len(pkgs)} packages saved: {ok}")


try:
    run()
except Exception:
    import traceback
    L.append(traceback.format_exc())
unreal.log("MCPBOARDROOM " + " | ".join(L))


