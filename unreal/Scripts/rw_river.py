"""Job 54 rw_river (PC Claude session only): the River Walk dig. Only the landscape dig and the hide-and-re-lay of the
ground planes; the water and the falls are job 201 (rw_water_falls).

Run it repeatedly in the editor: it is a small state machine, one step per run, a frame apart (render targets need a
frame to read back). Log: rw_river.txt (appended). Working files: unreal/Saved/RiverWalk/.
  0. export the merged heightmap (all edit layers)
  1. read it; hide landscape edit layers 1-2, so the next export is the base layer alone
  2. export the base layer to a render target
  3. read it back, show layers 1-2 again, save base_before_rw.png (undo), compute the dig, draw it into a render target
  4. read that back and compare every sample with the dig; stop if any differ
  5. import it into the base edit layer (index 0)
  6. ground planes: hide bay_ground_mid and bay_ground_south (hide, never delete) and lay rwr_ground_mid and
     rwr_ground_south at the same height and material covering exactly what they covered, minus the cut
`py rw_river.py UNDO` (run it 3 times) writes base_before_rw.png back; unhide the two planes and delete rwr_* by hand.

The dig (district_plan), nothing outside these shapes. The MERGED ground is set to these heights (base = base + target -
merged), because edit layers 1-2 add offsets over this area too; where the old bay floor under bay_ground_south was
deeper than the walkway or river bed it is raised to it. The inlet only ever deepens.
  - river channel (RING inner_edge..outer_edge) and the plunge pool (INLET x, south of FALLS_Y): RW_FLOOR_Z
  - river-level walkways (outer_edge..outer_walk, inner_walk..inner_edge): RW_WALK_Z - 10 (job 55 lays the paving)
  - the inlet north of FALLS_Y up to y -9000: WATER_Z - 200 (2 m of water at bay level)
  - the plots the rw_lounges and rw_island headers ask the PC to dig: OUTER_PLOTS arcs between outer_walk and offset
    3080, and ISLAND_PLOTS arcs between island_ring and inner_walk, to RW_WALK_Z - 10. The street planes stay over the
    outer plots (the street over the rooms) and are cut over the island plots (rw_island roofs them with terraces).
Why the base layer and not a new edit layer: this engine's Python has no call to add an edit layer. base_before_rw.png
is the undo.
"""
import builtins, importlib, math, os, struct, sys, traceback, zlib
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import district_plan as DP  # noqa: E402
importlib.reload(DP)

W = os.path.join(HERE, "..", "Saved", "RiverWalk") + "/"
LOG = os.path.join(HERE, "rw_river.txt")
N, X0, STEP = 2017, -100800.0, 100.0
P = "rwr_"
FOLDER = "City/RiverWalk/River"
ASSETS = "/Game/City/RiverWalk/River"
PLANE_Z = -3799.3
OLD_PLANES = ("bay_ground_mid", "bay_ground_south")
CELL = 100.0
log = []


def z2h(z):
    return max(0, min(65535, int(round(32768 + (z + 3700.0) * 128.0 / 100.0))))


def h2z(h):
    return -3700.0 + (h - 32768) * 100.0 / 128.0


def inside(x, y, off):
    a, b = DP.ring(off)
    cx, cy = DP.LOOP_C
    return ((x - cx) / a) ** 2 + ((y - cy) / b) ** 2 <= 1.0


OUTER_PLOT_RING = (DP.RING["outer_walk"], 3080.0)   # rw_lounges: rooms reach offset 2995 (padded: the landscape is 1 m
                                                     # samples, so a dig edge is a 1 m slope); outer_bank 3100 stays
ISLAND_PLOT_RING = (DP.RING["island_ring"], DP.RING["inner_walk"])  # rw_island: -2900..-1500 (its terraces roof that)
PAD_DEG = 1.2                                        # plot arcs padded for the same reason; the gaps stay over 9 deg


def offset_theta(x, y):
    """Ring offset (district_plan.ring) through (x, y) and the angle (deg, 0..360) of at() there."""
    cx, cy = DP.LOOP_C
    lo, hi = -DP.LOOP_B + 1.0, 30000.0
    for _ in range(40):
        m = (lo + hi) / 2
        a, b = DP.ring(m)
        if ((x - cx) / a) ** 2 + ((y - cy) / b) ** 2 > 1.0:
            lo = m
        else:
            hi = m
    a, b = DP.ring(hi)
    return hi, math.degrees(math.atan2((y - cy) / b, (x - cx) / a)) % 360.0


def in_arcs(th, arcs):
    return any(a0 - PAD_DEG <= th <= a1 + PAD_DEG or a0 - PAD_DEG <= th + 360.0 <= a1 + PAD_DEG for a0, a1 in arcs)


def plot_dig(x, y):
    """'outer' or 'island' when (x, y) is in a lounge / island-shop plot the PC digs to the walkway (the rw_lounges
    and rw_island headers), else None."""
    o, th = offset_theta(x, y)
    if OUTER_PLOT_RING[0] <= o <= OUTER_PLOT_RING[1] and in_arcs(th, DP.OUTER_PLOTS):
        return "outer"
    if ISLAND_PLOT_RING[0] <= o <= ISLAND_PLOT_RING[1] and in_arcs(th, DP.ISLAND_PLOTS):
        return "island"
    return None


def target(x, y):
    """Dig height at (x, y), or None outside the dig."""
    R = DP.RING
    x0, x1, y0, y1 = DP.INLET
    best = None
    if plot_dig(x, y):
        best = DP.RW_WALK_Z - 10.0
    if inside(x, y, R["outer_walk"]) and not inside(x, y, R["inner_walk"]):
        if inside(x, y, R["outer_edge"]) and not inside(x, y, R["inner_edge"]):
            best = DP.RW_FLOOR_Z
        else:
            best = DP.RW_WALK_Z - 10.0
    if x0 <= x <= x1 and y <= y1:
        if y <= DP.FALLS_Y and y >= DP.LOOP_C[1] and not inside(x, y, R["inner_walk"]):
            best = DP.RW_FLOOR_Z if best is None else min(best, DP.RW_FLOOR_Z)
        elif y > DP.FALLS_Y:
            t = DP.WATER_Z - 200.0
            best = t if best is None else min(best, t)
    return best


def plane_cut(x, y):
    """Cells the new ground planes leave open: the loop between the walkways' back edges, the pool and the inlet."""
    R = DP.RING
    x0, x1, y0, y1 = DP.INLET
    if inside(x, y, R["outer_walk"]) and not inside(x, y, R["inner_walk"]):
        return True
    if plot_dig(x, y) == "island":           # island plots are open; rw_island roofs each one with its terrace
        return True
    return x0 <= x <= x1 and DP.LOOP_C[1] <= y <= y1 and not inside(x, y, R["inner_walk"])


def bbox():
    a, b = DP.ring(OUTER_PLOT_RING[1])
    cx, cy = DP.LOOP_C
    return (min(cx - a, DP.INLET[0]) - 200, max(cx + a, DP.INLET[1]) + 200, cy - b - 200, max(cy + b, DP.INLET[3]) + 200)


def write_png(path, heights):
    rows = []
    for y in range(N):
        r = bytearray(1 + N * 4)
        base = y * N
        for x in range(N):
            h = heights[base + x]
            r[1 + 4 * x] = h >> 8
            r[2 + 4 * x] = h & 255
            r[4 + 4 * x] = 255
        rows.append(bytes(r))
    raw = zlib.compress(b"".join(rows), 6)

    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    open(path, "wb").write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", N, N, 8, 6, 0, 0, 0))
                           + chunk(b"IDAT", raw) + chunk(b"IEND", b""))


def png_heights(path):
    d = open(path, "rb").read()
    pos, idat = 8, b""
    while pos < len(d):
        ln = struct.unpack(">I", d[pos:pos + 4])[0]
        if d[pos + 4:pos + 8] == b"IDAT":
            idat += d[pos + 8:pos + 8 + ln]
        pos += 12 + ln
    raw = zlib.decompress(idat)
    row = 1 + N * 4
    return [raw[y * row + 1 + 4 * x] * 256 + raw[y * row + 2 + 4 * x] for y in range(N) for x in range(N)]


def draw(world, path):
    RL = unreal.RenderingLibrary
    tex = RL.import_buffer_as_texture2d(world, open(path, "rb").read())
    tex.set_editor_property("srgb", False)
    tex.set_editor_property("filter", unreal.TextureFilter.TF_NEAREST)
    rt = RL.create_render_target2d(world, N, N, unreal.TextureRenderTargetFormat.RTF_RGBA8, unreal.LinearColor(0, 0, 0, 1), False)
    canvas, size, ctx = RL.begin_draw_canvas_to_render_target(world, rt)
    canvas.draw_texture(tex, unreal.Vector2D(0, 0), unreal.Vector2D(N, N), unreal.Vector2D(0, 0), unreal.Vector2D(1, 1),
                        unreal.LinearColor(1, 1, 1, 1), unreal.BlendMode.BLEND_OPAQUE, 0.0, unreal.Vector2D(0.5, 0.5))
    RL.end_draw_canvas_to_render_target(world, ctx)
    return tex, rt


def hide(a):
    a.modify()
    a.set_actor_hidden_in_game(True)
    a.set_is_temporarily_hidden_in_editor(True)
    for c in a.get_components_by_class(unreal.PrimitiveComponent):
        c.modify()
        c.set_visibility(False)
        c.set_hidden_in_game(True)
    a.set_actor_enable_collision(False)


def plane_mesh(name, rect, mat):
    """Flat mesh at local z 0 covering rect minus plane_cut, world XY in the vertices. Rows of 1 m cells inside the
    cut's bounding box are merged into runs; the rest of the rect is up to four big quads. Faces up."""
    x0, x1, y0, y1 = rect
    bx0, bx1, by0, by1 = bbox()
    ix0, ix1, iy0, iy1 = max(x0, bx0), min(x1, bx1), max(y0, by0), min(y1, by1)
    quads = []
    if ix0 < ix1 and iy0 < iy1:
        for r in (x0, x1, y0, iy0), (x0, x1, iy1, y1), (x0, ix0, iy0, iy1), (ix1, x1, iy0, iy1):
            if r[1] - r[0] > 1 and r[3] - r[2] > 1:
                quads.append(r)
        ny = int(math.ceil((iy1 - iy0) / CELL))
        nx = int(math.ceil((ix1 - ix0) / CELL))
        for j in range(ny):
            ya, yb = iy0 + j * CELL, min(iy0 + (j + 1) * CELL, iy1)
            run = None
            for i in range(nx + 1):
                xa = ix0 + i * CELL
                keep = i < nx and not plane_cut(xa + CELL / 2, (ya + yb) / 2)
                if keep and run is None:
                    run = xa
                elif not keep and run is not None:
                    quads.append((run, min(xa, ix1), ya, yb))
                    run = None
    else:
        quads.append(rect)
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    path = f"{ASSETS}/{name}"
    sm = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else tools.create_asset(name, ASSETS, unreal.StaticMesh, None)
    d = unreal.StaticMesh.create_static_mesh_description(sm)
    pg = d.create_polygon_group()
    d.set_polygon_group_material_slot_name(pg, "ground")
    W_, H_ = x1 - x0, y1 - y0
    for (qa, qb, qc, qd) in quads:
        vi = []
        for (x, y) in ((qa, qc), (qb, qc), (qb, qd), (qa, qd)):
            v = d.create_vertex()
            d.set_vertex_position(v, unreal.Vector(x, y, 0.0))
            ins = d.create_vertex_instance(v)
            d.set_vertex_instance_uv(ins, unreal.Vector2D((x - x0) / W_, (y1 - y) / H_), 0)
            vi.append(ins)
        # (b - a) x (c - a) is +Z for a, b, c = 0, 1, 2; the engine gets (a, c, b), as in city_enterable's quad
        for a, b, c in ((0, 1, 2), (0, 2, 3)):
            d.create_triangle(pg, [vi[a], vi[c], vi[b]])
    sm.build_from_static_mesh_descriptions([d], False, False)
    while len(sm.static_materials) < 1:
        sm.add_material(mat)
    sm.set_material(0, mat)
    bs = sm.get_editor_property("body_setup")
    if bs:
        bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    unreal.EditorAssetLibrary.save_loaded_asset(sm, False)
    return sm, len(quads)


try:
    os.makedirs(W, exist_ok=True)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    RL = unreal.RenderingLibrary
    land = [a for a in eas.get_all_level_actors() if isinstance(a, unreal.Landscape)][0]
    layers = land.get_edit_layers_bp()
    undo = "UNDO" in sys.argv
    st = getattr(builtins, "_rw_river", None)
    if undo and (st is None or st.get("mode") != "undo"):
        tex, rt = draw(world, W + "base_before_rw.png")
        builtins._rw_river = {"mode": "undo", "stage": "drawn", "rt": rt, "tex": tex, "want": png_heights(W + "base_before_rw.png")}
        log.append("UNDO 1: base_before_rw.png drawn; run again to verify")
    elif st is None:
        rtm = RL.create_render_target2d(world, N, N, unreal.TextureRenderTargetFormat.RTF_RGBA8, unreal.LinearColor(0, 0, 0, 1), False)
        ok = land.landscape_export_heightmap_to_render_target(rtm, True, True)
        builtins._rw_river = {"mode": "dig", "stage": "merged", "rtm": rtm}
        log.append("0: merged heightmap (all layers) exported: %s" % ok)
    elif st["stage"] == "merged":
        st["merged"] = [int(c.r) * 256 + int(c.g) for c in RL.read_render_target_raw(world, st["rtm"], False)]
        st["rt"] = RL.create_render_target2d(world, N, N, unreal.TextureRenderTargetFormat.RTF_RGBA8, unreal.LinearColor(0, 0, 0, 1), False)
        for l in layers[1:]:
            l.set_editor_property("visible", False)
        land.force_layers_full_update()
        st["stage"] = "hidden"
        log.append("1: merged read; edit layers 1-2 hidden for the base export: %s" % [l.get_editor_property("visible") for l in layers])
    elif st["stage"] == "hidden":
        st["ok"] = land.landscape_export_heightmap_to_render_target(st["rt"], True, True)
        st["stage"] = "exported"
        log.append("2: base layer exported: %s" % st["ok"])
    elif st["stage"] == "exported":
        raw = RL.read_render_target_raw(world, st["rt"], False)
        for l in layers[1:]:
            l.set_editor_property("visible", True)
        land.force_layers_full_update()
        log.append("3: layers visible again: %s" % [l.get_editor_property("visible") for l in layers])
        base = [int(c.r) * 256 + int(c.g) for c in raw]
        if not os.path.exists(W + "base_before_rw.png"):
            write_png(W + "base_before_rw.png", base)
            log.append("   base_before_rw.png written (undo)")
        dug = list(base)
        bx0, bx1, by0, by1 = bbox()
        n = {"floor": 0, "walk": 0, "inlet": 0}
        lo = 0.0
        for iy in range(max(0, int((by0 - X0) // STEP)), min(N, int((by1 - X0) // STEP) + 2)):
            for ix in range(max(0, int((bx0 - X0) // STEP)), min(N, int((bx1 - X0) // STEP) + 2)):
                t = target(X0 + STEP * ix, X0 + STEP * iy)
                if t is None:
                    continue
                k = iy * N + ix
                m = st["merged"][k]
                h = z2h(t)
                if t == DP.WATER_Z - 200.0 and h >= m:
                    continue                    # the inlet only ever deepens: the bay floor can stay deeper
                if h != m:
                    # the upper layers add their own offsets here, so set the base so that the MERGED ground is t
                    nb = max(0, min(65535, base[k] + h - m))
                    lo = max(lo, abs(h2z(m) - t))
                    dug[k] = nb
                    n["floor" if t == DP.RW_FLOOR_Z else "walk" if t == DP.RW_WALK_Z - 10.0 else "inlet"] += 1
        log.append("   dig: samples lowered %s (largest change %.0f cm); bbox x %.0f..%.0f y %.0f..%.0f" % (n, lo, bx0, bx1, by0, by1))
        write_png(W + "rw_dug.png", dug)
        tex, rt = draw(world, W + "rw_dug.png")
        st.update({"stage": "drawn", "rt": rt, "tex": tex, "want": dug})
        log.append("   rw_dug.png drawn into a render target; run again to verify")
    elif st["stage"] == "drawn":
        raw = RL.read_render_target_raw(world, st["rt"], False)
        bad = sum(1 for i, c in enumerate(raw) if int(c.r) * 256 + int(c.g) != st["want"][i])
        st["stage"] = "verified" if bad == 0 else "drawn"
        log.append("4: %d of %d samples differ%s" % (bad, N * N, "" if bad else "; run again to import"))
        if bad:
            del builtins._rw_river
            log.append("   STOP: not imported")
    elif st["stage"] == "verified":
        ok = land.landscape_import_heightmap_from_render_target(st["rt"], True, 0)
        log.append("5: imported into edit layer 0: %s" % ok)
        if st["mode"] == "undo":
            del builtins._rw_river
        else:
            st["stage"] = "imported"
            log.append("   run again for the ground planes")
    elif st["stage"] == "imported":
        mat = unreal.load_asset("/Game/Bay/MI_Bay_Pave")
        made = []
        for lab in OLD_PLANES:
            old = [a for a in eas.get_all_level_actors() if a.get_actor_label() == lab]
            if not old:
                log.append("6: %s not found, skipped" % lab)
                continue
            a = old[0]
            o, e = a.get_actor_bounds(False)
            rect = (o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y)
            new_lab = P + lab.replace("bay_", "")
            for b in [x for x in eas.get_all_level_actors() if x.get_actor_label() == new_lab]:
                eas.destroy_actor(b)                     # our own actor from an earlier run
            name = "SM_RWR_" + lab.replace("bay_ground_", "Ground").title().replace("_", "")
            sm, nq = plane_mesh(name, rect, mat)
            na = eas.spawn_actor_from_object(sm, unreal.Vector(0, 0, PLANE_Z), unreal.Rotator(0, 0, 0))
            na.set_actor_label(new_lab)
            na.set_folder_path(FOLDER)
            c = na.get_components_by_class(unreal.StaticMeshComponent)[0]
            c.set_material(0, mat)
            c.set_collision_profile_name("BlockAll")
            hide(a)
            made.append(new_lab)
            log.append("6: %s hidden (x %.0f..%.0f y %.0f..%.0f z %.1f); %s laid on the same extent minus the cut, %d quads, mesh %s"
                       % (lab, rect[0], rect[1], rect[2], rect[3], PLANE_Z, new_lab, nq, sm.get_path_name()))
        del builtins._rw_river
        log.append("done: %s. Nothing saved: save the level and %s." % (made, ASSETS))
except Exception:
    log.append(traceback.format_exc())
    try:
        for l in [a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
                  if isinstance(a, unreal.Landscape)][0].get_edit_layers_bp():
            l.set_editor_property("visible", True)
        log.append("layer visibility restored after the error")
    except Exception:
        log.append("COULD NOT RESTORE LAYER VISIBILITY: " + traceback.format_exc())
with open(LOG, "a") as f:
    f.write("\n".join(log) + "\n")
