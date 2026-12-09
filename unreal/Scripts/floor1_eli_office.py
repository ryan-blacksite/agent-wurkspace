"""Floor 1: Eli's office upgrades (2026-12-08). Ryan: "maybe even Eli's as well", my call on what.

To match the dark, warm-lit look of Ryan's inspiration photos without copying the CEO office:
- A dark walnut slat accent wall, floor to ceiling, on Eli's solid west wall (x 1057.5), with a warm LED channel at
  each end; his framed photo moves forward onto it.
- Two warm ceiling spots grazing the slats.
- A whisky decanter and two rocks glasses on a black tray on the side table by the wall (its bowl moves to the top
  of the bookshelf).

Meshes: slats_eli from blender/bridget/ceo_walls_build.py (set CEO_FBX) and the bar pieces already imported by
floor1_ceo_decor.py. Run after floor1_ceo_decor.py:  py "Scripts/floor1_eli_office.py"   Safe to run again.
Heights updated Dec 9 for the 3.8 m storeys (walls to 380, ceiling items and lights +25).
"""
import os

import unreal

FBX = os.environ.get("CEO_FBX", "")
DEST = "/Game/FurnitureHQ/kt_furn_ceo"
FOLDER = "Floor1/Rooms/Eli"
P = "eli_"
WALL_X = 1057.5                    # Eli's face of wall_solid_4
Y_START, Y_END = -691.0, -1331.0   # glass front to the window frame
# Dec 9 height change (tower_levels.py): storeys 320 -> 380, walls run up into the roof slab to 380
RAISE = 60.0                       # pieces reaching the old ceiling keep their bottom and grow this much
LIGHT_SHIFT = 25.0                 # lights at 240+ moved up this much
SLAT_H = 318.0                     # slats_eli's height as built (ceo_walls_build.py PANELS); stretched by RAISE

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
tools = unreal.AssetToolsHelpers.get_asset_tools()
L = []


def import_slats():
    t = unreal.AssetImportTask()
    t.filename = os.path.join(FBX, "slats_eli.fbx")
    t.destination_path, t.destination_name = DEST, "kt_furn_ceo_slats_eli"
    t.automated, t.replace_existing, t.save = True, True, True
    ui = unreal.FbxImportUI()
    ui.import_mesh, ui.import_materials, ui.import_textures, ui.import_animations = True, False, False, False
    ui.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH
    ui.static_mesh_import_data.combine_meshes = True
    ui.static_mesh_import_data.auto_generate_collision = True
    t.options = ui
    tools.import_asset_tasks([t])
    mesh = unreal.load_asset(f"{DEST}/kt_furn_ceo_slats_eli")
    if mesh is None:
        raise RuntimeError("eli: slats_eli.fbx did not import")
    slots = {"oak": "/Game/Materials/Kitchen/M_Kitchen_Walnut", "felt": "/Game/Materials/CEO/M_CEO_Felt",
             "black": "/Game/Materials/M_Frame", "led": "/Game/Materials/CEO/M_CEO_LED"}
    for i, sm in enumerate(mesh.get_editor_property("static_materials")):
        slot = str(sm.get_editor_property("material_slot_name"))
        for key, path in slots.items():
            if slot.startswith(key):
                mesh.set_material(i, unreal.load_asset(path))
    unreal.EditorAssetLibrary.save_loaded_asset(mesh)
    return mesh


def place(mesh, label, x, y, z, yaw):
    a = ea.spawn_actor_from_object(mesh, unreal.Vector(x, y, z), unreal.Rotator(0.0, 0.0, yaw))
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    return a


def move_once(a, dx=0.0, dy=0.0, dz=0.0, to=None):
    if unreal.Name("eli_moved") in list(a.tags):
        return 0
    a.modify()
    p = a.get_actor_location()
    n = to if to else unreal.Vector(p.x + dx, p.y + dy, p.z + dz)
    a.set_actor_location(n, False, False)
    a.set_editor_property("tags", list(a.tags) + [unreal.Name("eli_moved")])
    return 1


def spot(label, x, y, z, target, cd, angle):
    rot = unreal.MathLibrary.find_look_at_rotation(unreal.Vector(x, y, z), unreal.Vector(*target))
    a = ea.spawn_actor_from_class(unreal.SpotLight, unreal.Vector(x, y, z), rot)
    c = a.spot_light_component
    c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    c.set_editor_property("intensity", cd)
    c.set_editor_property("outer_cone_angle", angle)
    c.set_editor_property("inner_cone_angle", angle * 0.6)
    c.set_editor_property("attenuation_radius", 450.0)
    c.set_editor_property("use_temperature", True)
    c.set_editor_property("temperature", 2900.0)
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)


def run():
    if not FBX or not os.path.isdir(FBX):
        raise RuntimeError("eli: set CEO_FBX to the folder with ceo_walls_build's .fbx files")
    slats = import_slats()
    acts = {a.get_actor_label(): a for a in ea.get_all_level_actors()}
    for k in [k for k in acts if k.startswith(P)]:
        ea.destroy_actor(acts[k])

    # slats run along local +X from the glass end towards the window and face +X (yaw -90 turns local +Y to world +X)
    a = place(slats, P + "slats", WALL_X, Y_START, 0.0, -90.0)
    a.set_actor_scale3d(unreal.Vector(1.0, 1.0, (SLAT_H + RAISE) / SLAT_H))   # still floor to ceiling, bottom kept
    # moved up with the ceiling on Dec 9 without turning: the aim points move up with them
    for i, y in enumerate((-820.0, -1200.0)):
        spot(f"{P}light_slats_{i}", 1140.0, y, 305.0 + LIGHT_SHIFT, (WALL_X, y, 110.0 + LIGHT_SHIFT), 25.0, 35.0)

    moved = move_once(acts["art_office_eli_0_photo_ridges"], dx=2.5)
    # decanter set on the side table by the wall; its bowl goes up onto the bookshelf
    table = acts["furn_200_kt.furn.table.side"]
    c, e = table.get_actor_bounds(False)
    top = c.z + e.z
    bowl = acts.get("prop_25_table")
    if bowl:
        moved += move_once(bowl, to=unreal.Vector(1215.0, -1318.0, 200.5))
    for label, name, dx, dy, dz in (("tray", "tray", 0, 0, 0.0), ("decanter", "decanter", -8, 3, 0.6),
                                    ("rocks_0", "glass_rocks", 10, 6, 0.6), ("rocks_1", "glass_rocks", 12, -6, 0.6)):
        mesh = unreal.load_asset(f"{DEST}/kt_furn_ceo_{name}")
        place(mesh, P + label, c.x + dx, c.y + dy, top + dz, 0.0 if name == "tray" else 90.0)
    L.append(f"slats, 2 spots, decanter set placed; moved {moved}")
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    L.append("saved")


try:
    run()
except Exception:
    import traceback
    L.append(traceback.format_exc())
unreal.log("MCPELI " + " | ".join(L))
