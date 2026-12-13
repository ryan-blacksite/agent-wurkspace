import os
"""grade_a: read-only. Run twice. 1st run exports the landscape heightmap to a render target; 2nd run (a frame later)
reads it into heights.bin (uint16 LE, row-major [iy][ix], 2017x2017) and dumps every visible mesh footprint in the
graded region to boxes.json (thin things included, so roads and paving count)."""
import unreal, builtins, json, struct, sys, time, traceback
G = os.environ.get("GRADE_DIR") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Saved", "Grade") + "/"
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
N = 2017
REGION = (-116000.0, -6000.0, -98500.0, 86500.0)
log = []
try:
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    RL = unreal.RenderingLibrary
    land = [a for a in eas.get_all_level_actors() if isinstance(a, unreal.Landscape)][0]
    rt = getattr(builtins, "_grade_rt", None)
    if rt is None:
        rt = RL.create_render_target2d(world, N, N, unreal.TextureRenderTargetFormat.RTF_RGBA8, unreal.LinearColor(0, 0, 0, 1), False)
        log.append("export %s" % land.landscape_export_heightmap_to_render_target(rt, True, True))
        builtins._grade_rt = rt
        log.append("STEP1 done; run again")
    else:
        t = time.time()
        raw = RL.read_render_target_raw(world, rt, False)
        assert raw is not None and len(raw) == N * N, "raw read failed"
        buf = bytearray(N * N * 2)
        for i, c in enumerate(raw):
            h = int(c.r) * 256 + int(c.g)
            buf[2 * i] = h & 255
            buf[2 * i + 1] = h >> 8
        open(G + "heights.bin", "wb").write(bytes(buf))
        log.append("heights.bin written %.1fs; centre %d" % (time.time() - t, struct.unpack_from("<H", buf, 2 * (1008 * N + 1008))[0]))
        del builtins._grade_rt
        import importlib, city_clear as CC
        importlib.reload(CC)
        CC.SURFACE_H = -1.0
        t = time.time()
        cl = CC.Clearance("gradex_", log=log.append)
        out = []
        for b, who in cl.boxes:
            if b is None:
                continue
            if b[1] < REGION[0] or b[0] > REGION[1] or b[3] < REGION[2] or b[2] > REGION[3]:
                continue
            out.append([round(b[0]), round(b[1]), round(b[2]), round(b[3]), round(b[4]), round(b[5]), who])
        json.dump(out, open(G + "boxes.json", "w"))
        log.append("boxes in region: %d (%.1fs)" % (len(out), time.time() - t))
except Exception:
    log.append(traceback.format_exc())
open(G + "grade_a.txt", "a").write("\n".join(str(x) for x in log) + "\n")
