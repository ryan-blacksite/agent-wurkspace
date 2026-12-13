import os
"""grade_c: write a heightmap PNG into the landscape. Run with an argument: the PNG name (graded.png or original.png).
Run it repeatedly; it is a small state machine (one step per run, a frame apart):
  1. load the PNG as a texture, draw it 1:1 into an RGBA8 render target
  2. read the render target back and compare EVERY sample with the PNG's heights; stop if any differ
  3. (only after a clean step 2, and only with the word IMPORT as the second argument) import into the landscape
State lives in builtins._grade_c. Log: grade_c.txt."""
import unreal, builtins, sys, struct, zlib, traceback
G = os.environ.get("GRADE_DIR") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Saved", "Grade") + "/"
N = 2017
log = []


def png_heights(path):
    """uint16 heights (R<<8|G) from our own RGBA8 PNG (filter byte 0 on every row)."""
    d = open(path, "rb").read()
    pos, idat = 8, b""
    while pos < len(d):
        ln = struct.unpack(">I", d[pos:pos + 4])[0]
        t = d[pos + 4:pos + 8]
        if t == b"IDAT":
            idat += d[pos + 8:pos + 8 + ln]
        pos += 12 + ln
    raw = zlib.decompress(idat)
    row = 1 + N * 4
    out = bytearray(N * N * 2)
    for y in range(N):
        r = raw[y * row + 1:(y + 1) * row]
        out[y * N * 2:(y + 1) * N * 2] = bytes(v for i in range(N) for v in (r[4 * i + 1], r[4 * i]))
    return out


try:
    name = sys.argv[1] if len(sys.argv) > 1 else "graded.png"
    do_import = len(sys.argv) > 2 and sys.argv[2] == "IMPORT"
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    RL = unreal.RenderingLibrary
    st = getattr(builtins, "_grade_c", None)
    if st is None or st.get("name") != name:
        data = open(G + name, "rb").read()
        tex = RL.import_buffer_as_texture2d(world, data)
        tex.set_editor_property("srgb", False)
        tex.set_editor_property("filter", unreal.TextureFilter.TF_NEAREST)
        rt = RL.create_render_target2d(world, N, N, unreal.TextureRenderTargetFormat.RTF_RGBA8, unreal.LinearColor(0, 0, 0, 1), False)
        canvas, size, ctx = RL.begin_draw_canvas_to_render_target(world, rt)
        canvas.draw_texture(tex, unreal.Vector2D(0, 0), unreal.Vector2D(N, N), unreal.Vector2D(0, 0), unreal.Vector2D(1, 1),
                            unreal.LinearColor(1, 1, 1, 1), unreal.BlendMode.BLEND_OPAQUE, 0.0, unreal.Vector2D(0.5, 0.5))
        RL.end_draw_canvas_to_render_target(world, ctx)
        builtins._grade_c = {"name": name, "tex": tex, "rt": rt, "verified": False}
        log.append("step 1: %s drawn into the render target (texture %dx%d); run again to verify" % (name, tex.blueprint_get_size_x(), tex.blueprint_get_size_y()))
    elif not st["verified"]:
        raw = RL.read_render_target_raw(world, st["rt"], False)
        want = png_heights(G + name)
        bad = 0
        first = None
        for i, c in enumerate(raw):
            h = int(c.r) * 256 + int(c.g)
            if h != want[2 * i] | (want[2 * i + 1] << 8):
                bad += 1
                if first is None:
                    first = (i % N, i // N, h, want[2 * i] | (want[2 * i + 1] << 8))
        st["verified"] = bad == 0
        log.append("step 2: %s: %d of %d samples differ%s" % (name, bad, N * N, "" if not first else " (first at x %d y %d: got %d want %d)" % first))
    elif do_import:
        eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
        land = [a for a in eas.get_all_level_actors() if isinstance(a, unreal.Landscape)][0]
        ok = land.landscape_import_heightmap_from_render_target(st["rt"], True)
        log.append("step 3: import %s into the landscape: %s" % (name, ok))
        del builtins._grade_c
    else:
        log.append("verified; pass IMPORT to write it into the landscape. import doc: %s" % (unreal.Landscape.landscape_import_heightmap_from_render_target.__doc__,))
except Exception:
    log.append(traceback.format_exc())
open(G + "grade_c.txt", "a").write("\n".join(log) + "\n")
