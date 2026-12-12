"""Import the bots' floors 8/9 kit pieces (kit/f89/*, jobs 72-78) into /Game/Floors89/Kit and report their size,
pivot and material slots. Re-running replaces the meshes in place, so placed actors keep their references.

Run from the editor: py "<repo>/unreal/Scripts/floors89_v2_kit_import.py". Results go to the output log and to
Saved/f89_kit_import.txt."""
import os
import unreal

REPO = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", ".."))
DEST = "/Game/Floors89/Kit"
PIECES = [
    "moss_arch/f89.arch.moss_arch.fernwall_410",
    "stage/f89.arch.stage.curved_440",
    "planter/f89.decor.planter.round_260",
    "cove/f89.arch.cove.straight_120",
    "cove/f89.arch.cove.straight_060",
    "cove/f89.arch.cove.convex_r4000",
    "cove/f89.arch.cove.concave_r4000",
]
# optional pieces: imported when their job has merged
LATER = ["glass8", "glass9", "reception"]


def asset_name(stem):
    return "SM_" + stem.replace("f89.", "").replace(".", "_")


def main():
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    out = []
    pieces = list(PIECES)
    for d in LATER:
        folder = os.path.join(REPO, "kit", "f89", d)
        if os.path.isdir(folder):
            pieces += [f"{d}/{f[:-4]}" for f in sorted(os.listdir(folder)) if f.endswith(".glb")]
    for p in pieces:
        src = os.path.join(REPO, "kit", "f89", *p.split("/")) + ".glb"
        name = asset_name(p.split("/")[1])
        t = unreal.AssetImportTask()
        t.filename = src
        t.destination_path = f"{DEST}/{p.split('/')[0]}"
        t.destination_name = name
        t.automated, t.replace_existing, t.save = True, True, True
        tools.import_asset_tasks([t])
        paths = list(t.get_editor_property("imported_object_paths") or [])
        meshes = [x for x in paths if unreal.load_asset(x) and isinstance(unreal.load_asset(x), unreal.StaticMesh)]
        if not meshes:
            out.append(f"FAIL {p}: imported {paths}")
            continue
        for mp in meshes:
            m = unreal.load_asset(mp)
            b = m.get_bounding_box()
            slots = [(str(s.get_editor_property("material_slot_name")),
                      s.get_editor_property("material_interface").get_path_name()
                      if s.get_editor_property("material_interface") else None)
                     for s in m.get_editor_property("static_materials")]
            out.append(f"OK {p} -> {mp} min {b.min} max {b.max} slots {slots}")
    txt = "\n".join(out)
    unreal.log("F89KIT\n" + txt)
    with open(os.path.join(unreal.Paths.project_saved_dir(), "f89_kit_import.txt"), "w") as f:
        f.write(txt + "\nDONE\n")


main()
