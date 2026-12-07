"""Dress Floor1 from layout/floor1.json: import the furniture GLBs and place every item.

Run in the Unreal editor on the PC, after floor1_stairs.py and floor1_finish.py:
    py "Scripts/dress_offices.py"

What it does, and it is safe to run again:
- Imports each GLB the layout uses into /Game/FurnitureHQ/<piece>/ (skips ones already there; set REIMPORT = True
  to bring in fresh copies after the GLBs change). It takes the photoreal set from blender/katrina/assets_hq/ and
  falls back to Katrina's first pass in blender/katrina/assets/ (into /Game/Furniture/) for any piece not there.
- Deletes what it placed last time (outliner folder Floor1/Furniture), then places all layout items fresh.
- Layout-only pieces ("@conf_table", "@counter") become dark wood boxes of the layout's size.
- Old graybox furniture (labels like chair, desk, table, sofa outside Floor1/Furniture) is hidden, not deleted,
  and listed in the log, so the white placeholders stop showing.

Axes: UE X = layout y * 100, UE Y = layout x * 100 (same as the other floor1 scripts). A piece's front is -Y in
Blender; the layout's rot turns that front, so the actor's yaw is 90 - rot. If every piece faces the wrong way in
the editor, change YAW_OFFSET below (90, 180 or 270) and run the script again.
"""
import json
import os
import re

import unreal

LEVEL = "/Game/Maps/Floor1"
DEST = "/Game/Furniture"          # Katrina's first pass
DEST_HQ = "/Game/FurnitureHQ"     # the photoreal set
REIMPORT = False                  # True: delete and reimport each piece's meshes, e.g. after new GLBs land
FOLDER = "Floor1/Furniture"
LABEL = "furn_"
YAW_OFFSET = 0.0
CUBE = "/Engine/BasicShapes/Cube"
WOOD = "/Game/Materials/M_Floor_Wood"   # made by floor1_finish.py
OLD_PLACEHOLDER = re.compile(r"(chair|desk|table|sofa|couch|lamp|shelf|rug|planter|plant|monitor|bin|counter|cabinet)",
                             re.IGNORECASE)

actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
assets = unreal.EditorAssetLibrary
registry = unreal.AssetRegistryHelpers.get_asset_registry()


def repo_dir():
    project = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
    return os.path.normpath(os.path.join(project, ".."))


def ue(x, y, z=0.0):
    return unreal.Vector(y * 100.0, x * 100.0, z * 100.0)


def yaw(rot):
    return 90.0 - rot + YAW_OFFSET


def folder_for(piece, hq):
    return f"{DEST_HQ if hq else DEST}/{re.sub(r'[^A-Za-z0-9_]', '_', piece)}"


def find_mesh(folder):
    for data in registry.get_assets_by_path(folder, recursive=True):
        if str(data.asset_class_path.asset_name) == "StaticMesh":
            return unreal.load_asset(f"{data.package_name}.{data.asset_name}")
    return None


def import_piece(piece, glb, hq):
    folder = folder_for(piece, hq)
    if REIMPORT and assets.does_directory_exist(folder):
        assets.delete_directory(folder)
    mesh = find_mesh(folder)
    if mesh:
        return mesh, False
    task = unreal.AssetImportTask()
    task.filename = glb
    task.destination_path = folder
    task.automated = True
    task.replace_existing = True
    task.save = True
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    return find_mesh(folder), True


def clear_previous():
    removed = hidden = 0
    names = []
    for a in actors.get_all_level_actors():
        label = a.get_actor_label()
        path = str(a.get_folder_path())
        if path == FOLDER or label.startswith(LABEL):
            actors.destroy_actor(a)
            removed += 1
        elif isinstance(a, unreal.StaticMeshActor) and OLD_PLACEHOLDER.search(label) \
                and not label.startswith(("wall_", "stairs", "elevator", "room_", "floor_", "office_")):
            a.set_actor_hidden_in_game(True)
            a.set_is_temporarily_hidden_in_editor(True)
            hidden += 1
            names.append(label)
    if names:
        unreal.log_warning("dress_offices: hid old placeholders: " + ", ".join(sorted(names)))
    return removed, hidden


def place_box(item, cube, wood):
    w, d = item["size"][0], item["size"][1]
    h = item["size"][2] if len(item["size"]) > 2 else 0.74
    if round(item.get("rot", 0)) % 180 == 90:
        w, d = d, w
    x, y, z = item["pos"]
    a = actors.spawn_actor_from_object(cube, ue(x, y, z + h / 2), unreal.Rotator(0, 0, 0))
    a.set_actor_scale3d(unreal.Vector(d, w, h))   # cube X runs along layout y, Y along layout x
    if wood:
        a.static_mesh_component.set_material(0, wood)
    return a


def main():
    levels.load_level(LEVEL)
    L = json.load(open(os.path.join(repo_dir(), "layout", "floor1.json")))
    katrina = os.path.join(repo_dir(), "blender", "katrina")
    removed, hidden = clear_previous()

    meshes, imported, missing, first_pass = {}, 0, set(), []
    for piece in sorted({it["piece"] for it in L["items"] if not it["piece"].startswith("@")}):
        glb = os.path.join(katrina, "assets_hq", f"{piece}.glb")
        hq = os.path.exists(glb)
        if not hq:
            glb = os.path.join(katrina, "assets", f"{piece}.glb")
            first_pass.append(piece)
        if not os.path.exists(glb):
            missing.add(piece)
            continue
        mesh, new = import_piece(piece, glb, hq)
        if mesh is None:
            unreal.log_error(f"dress_offices: importing {glb} gave no static mesh")
            missing.add(piece)
            continue
        meshes[piece] = mesh
        imported += new

    cube = unreal.load_asset(CUBE)
    wood = unreal.load_asset(WOOD) if assets.does_asset_exist(WOOD) else None
    placed = 0
    for i, it in enumerate(L["items"]):
        piece = it["piece"]
        if piece.startswith("@"):
            a = place_box(it, cube, wood)
        elif piece in meshes:
            x, y, z = it["pos"]
            a = actors.spawn_actor_from_object(meshes[piece], ue(x, y, z), unreal.Rotator(0, 0, yaw(it.get("rot", 0))))
        else:
            continue
        a.set_actor_label(f"{LABEL}{i:03d}_{piece.lstrip('@')}")
        a.set_folder_path(FOLDER)
        if it.get("room"):
            a.set_editor_property("tags", [unreal.Name(it["room"]), unreal.Name("furniture")])
        placed += 1

    levels.save_current_level()
    unreal.log(f"dress_offices: {placed}/{len(L['items'])} items placed, {imported} pieces imported, "
               f"{removed} old furniture removed, {hidden} placeholders hidden, missing GLBs: {sorted(missing) or 'none'}, "
             f"first-pass (not photoreal) pieces: {sorted(set(first_pass) - missing) or 'none'}")


main()
