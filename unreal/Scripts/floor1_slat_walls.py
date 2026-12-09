"""Floor 1: Eli's walnut slat wall in the offices that are not glass on all four sides (2026-12-08).

Ryan: "That brown panel wall in Elis office in the few offices that don't have windows on all 4 sides... only
thinking on the wall behind the chairs if is not glass." Taylor's office included; the CEO office and Eli's skipped.

Measured on the level, the desk chair has a solid wall behind it in seven offices:
- Bridget, Max, Zane, Derek: the north wall (wall_solid_10, face y 457.5), chair at y 325 facing the glass.
- Trinity, Grady: the east wall (wall_solid_14, face x 592.5), chair at x 460.
- Taylor: wall_solid_15 (face y -22) from her slat wall to the glass; the rest of that side is glass.
Kori, Katrina and the open office have their chair against the window; Alex and Quinn are glass all round.

Each gets the #74 panel (walnut slats on black felt, warm LED channel at the ends, 2.1 cm deep) floor to ceiling
between the glass posts, and two warm ceiling spots grazing it like Eli's. The art, the built-in bookshelf and its
books come 2.5 cm off the wall onto the slats.

Meshes: blender/bridget/slat_walls_build.py (set SLAT_FBX to its output folder).
    py "Scripts/floor1_slat_walls.py"     Safe to run again.
Heights updated Dec 9 for the 3.8 m storeys (walls to 380, ceiling items and lights +25).
"""
import os

import unreal

FBX = os.environ.get("SLAT_FBX", "")
DEST = "/Game/FurnitureHQ/kt_furn_ceo"
P = "slat_"
OFF = 2.5                                   # how far wall pieces come forward onto the slats
# Dec 9 height change (tower_levels.py): storeys 320 -> 380, walls run up into the roof slab to 380
RAISE = 60.0                                # panels reaching the old ceiling keep their bottom and grow this much
LIGHT_SHIFT = 25.0                          # lights at 240+ moved up this much
SLAT_H = 318.0                              # panel height as built (slat_walls_build.py H); stretched by RAISE

# name: (origin x, origin y, yaw, length cm, front (dx, dy)); a panel runs along local +X and faces local +Y
WALLS = {
    "bridget": (-289.5, 457.5, 180.0, 431.0, (0.0, -1.0)),
    "max": (155.5, 457.5, 180.0, 436.0, (0.0, -1.0)),
    "zane": (595.5, 457.5, 180.0, 431.0, (0.0, -1.0)),
    "derek": (1041.5, 457.5, 180.0, 437.0, (0.0, -1.0)),
    "trinity": (592.5, 473.5, 90.0, 422.0, (-1.0, 0.0)),
    "grady": (592.5, 904.5, 90.0, 425.0, (-1.0, 0.0)),
    "taylor": (1060.0, -22.0, 0.0, 199.0, (0.0, 1.0)),
}
DIR = {180.0: (-1.0, 0.0), 90.0: (0.0, 1.0), 0.0: (1.0, 0.0)}

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
tools = unreal.AssetToolsHelpers.get_asset_tools()
L = []


def import_panel(name):
    t = unreal.AssetImportTask()
    t.filename = os.path.join(FBX, f"slats_{name}.fbx")
    t.destination_path, t.destination_name = DEST, f"kt_furn_ceo_slats_{name}"
    t.automated, t.replace_existing, t.save = True, True, True
    ui = unreal.FbxImportUI()
    ui.import_mesh, ui.import_materials, ui.import_textures, ui.import_animations = True, False, False, False
    ui.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH
    ui.static_mesh_import_data.combine_meshes = True
    ui.static_mesh_import_data.auto_generate_collision = True
    t.options = ui
    tools.import_asset_tasks([t])
    mesh = unreal.load_asset(f"{DEST}/kt_furn_ceo_slats_{name}")
    if mesh is None:
        raise RuntimeError(f"slats_{name}.fbx did not import")
    slots = {"oak": "/Game/Materials/Kitchen/M_Kitchen_Walnut", "felt": "/Game/Materials/CEO/M_CEO_Felt",
             "black": "/Game/Materials/M_Frame", "led": "/Game/Materials/CEO/M_CEO_LED"}
    for i, sm in enumerate(mesh.get_editor_property("static_materials")):
        slot = str(sm.get_editor_property("material_slot_name"))
        for key, path in slots.items():
            if slot.startswith(key):
                mesh.set_material(i, unreal.load_asset(path))
    unreal.EditorAssetLibrary.save_loaded_asset(mesh)
    return mesh


def spot(label, folder, x, y, z, target):
    rot = unreal.MathLibrary.find_look_at_rotation(unreal.Vector(x, y, z), unreal.Vector(*target))
    a = ea.spawn_actor_from_class(unreal.SpotLight, unreal.Vector(x, y, z), rot)
    c = a.spot_light_component
    c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    c.set_editor_property("intensity", 25.0)
    c.set_editor_property("outer_cone_angle", 35.0)
    c.set_editor_property("inner_cone_angle", 21.0)
    c.set_editor_property("attenuation_radius", 450.0)
    c.set_editor_property("use_temperature", True)
    c.set_editor_property("temperature", 2900.0)
    a.set_actor_label(label)
    a.set_folder_path(folder)


def move_once(a, dx, dy):
    if unreal.Name("slat_moved") in list(a.tags):
        return 0
    a.modify()
    p = a.get_actor_location()
    a.set_actor_location(unreal.Vector(p.x + dx, p.y + dy, p.z), False, False)
    a.set_editor_property("tags", list(a.tags) + [unreal.Name("slat_moved")])
    return 1


def run():
    if not FBX or not os.path.isdir(FBX):
        raise RuntimeError("set SLAT_FBX to the folder with slat_walls_build's .fbx files")
    acts = list(ea.get_all_level_actors())
    for a in acts:
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
    acts = [a for a in ea.get_all_level_actors() if not a.is_hidden_ed()]
    moved = 0
    for name, (x0, y0, yaw, length, front) in WALLS.items():
        folder = "Floor1/Rooms/Taylor" if name == "taylor" else f"Floor1/Rooms/{name.capitalize()}"
        mesh = import_panel(name)
        a = ea.spawn_actor_from_object(mesh, unreal.Vector(x0, y0, 0.0), unreal.Rotator(0.0, 0.0, yaw))
        a.set_actor_scale3d(unreal.Vector(1.0, 1.0, (SLAT_H + RAISE) / SLAT_H))   # still floor to ceiling, bottom kept
        a.set_actor_label(f"{P}{name}")
        a.set_folder_path(folder)
        d = DIR[yaw]
        x1, y1 = x0 + d[0] * length, y0 + d[1] * length
        for i, t in enumerate((0.25, 0.75)):
            px, py = x0 + d[0] * length * t, y0 + d[1] * length * t
            # moved up with the ceiling on Dec 9 without turning: the aim point moves up with it
            spot(f"{P}{name}_light_{i}", folder, px + front[0] * 83.0, py + front[1] * 83.0, 305.0 + LIGHT_SHIFT,
                 (px, py, 110.0 + LIGHT_SHIFT))

        # pieces standing against this wall: the art, the built-in shelf and the books on it
        lo_x, hi_x = sorted((x0, x1))
        lo_y, hi_y = sorted((y0, y1))
        dx, dy = front[0] * OFF, front[1] * OFF
        shelves = []
        for b in acts:
            lab = b.get_actor_label()
            if not (lab.startswith("art_office_") or "shelf.builtin" in lab):
                continue
            c, e = b.get_actor_bounds(False)
            if front[1]:
                gap = abs((c.y - front[1] * e.y) - y0)
                inside = lo_x < c.x < hi_x
            else:
                gap = abs((c.x - front[0] * e.x) - x0)
                inside = lo_y < c.y < hi_y
            if inside and gap < 4.0:
                moved += move_once(b, dx, dy)
                if "shelf" in lab:
                    shelves.append((c, e))
        for b in acts:
            if not b.get_actor_label().startswith("book_"):
                continue
            c = b.get_actor_location()
            for sc, se in shelves:
                if abs(c.x - sc.x) < se.x and abs(c.y - sc.y) < se.y and c.z < sc.z + se.z:
                    moved += move_once(b, dx, dy)
                    break
    L.append(f"{len(WALLS)} slat walls, {2 * len(WALLS)} spots; moved {moved} art/shelf/book actors")
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    L.append("saved")


try:
    run()
except Exception:
    import traceback
    L.append(traceback.format_exc())
unreal.log("MCPSLAT " + " | ".join(L))
