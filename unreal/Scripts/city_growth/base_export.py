import os
"""Run twice. 1: hide edit layers 1 and 2, export the heightmap (= the base layer alone), show them again.
2: read it into base.bin. Visibility is restored in step 1 right after the export is queued, and checked in step 2."""
import unreal, builtins, traceback, time
G = os.environ.get("GRADE_DIR") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Saved", "Grade") + "/"
N = 2017
out = []
try:
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    RL = unreal.RenderingLibrary
    land = [a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if isinstance(a, unreal.Landscape)][0]
    ls = land.get_edit_layers_bp()
    st = getattr(builtins, "_grade_base", None)
    if st is None:
        rt = RL.create_render_target2d(world, N, N, unreal.TextureRenderTargetFormat.RTF_RGBA8, unreal.LinearColor(0, 0, 0, 1), False)
        for l in ls[1:]:
            l.set_editor_property("visible", False)
        land.force_layers_full_update()
        builtins._grade_base = {"rt": rt, "stage": "hidden"}
        out.append("hid layers 1-2: %s" % [l.get_editor_property("visible") for l in ls])
    elif st["stage"] == "hidden":
        ok = land.landscape_export_heightmap_to_render_target(st["rt"], True, True)
        st["stage"] = "exported"
        out.append("exported with base only: %s" % ok)
    elif st["stage"] == "exported":
        raw = RL.read_render_target_raw(world, st["rt"], False)
        buf = bytearray(N * N * 2)
        for i, c in enumerate(raw):
            h = int(c.r) * 256 + int(c.g)
            buf[2 * i] = h & 255
            buf[2 * i + 1] = h >> 8
        open(G + "base.bin", "wb").write(bytes(buf))
        for l in ls[1:]:
            l.set_editor_property("visible", True)
        land.force_layers_full_update()
        del builtins._grade_base
        out.append("base.bin written; layers visible again: %s" % [l.get_editor_property("visible") for l in ls])
except Exception:
    out.append(traceback.format_exc())
    try:
        for l in [a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if isinstance(a, unreal.Landscape)][0].get_edit_layers_bp():
            l.set_editor_property("visible", True)
        out.append("visibility restored after the error")
    except Exception:
        out.append("COULD NOT RESTORE VISIBILITY: " + traceback.format_exc())
open(G + "base_export.txt", "a").write("\n".join(out) + "\n")
