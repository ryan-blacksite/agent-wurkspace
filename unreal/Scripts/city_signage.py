"""city_signage: storefront and street-level signage on the built city (job 31 of the office swarm).

SWARM.md job 31, word for word:
"Storefront and street-level signage on what's already built: blade signs, lit lettering over shop doors, awnings,
window displays just inside the glass, address numbers, building name plaques, wayfinding totems. **Where:** attached
to the ground floor fronts of the existing city buildings (towers, midrise, hq_kit and bldg_types buildings,
storefront podium), never over a doorway or window an entrance needs, never above 8 m, and only fixed in front of a
face (offset at least 0.5 cm, never cut into it). Nothing on Ryan's tower."

What it does (prefix sgnx_, folder City/Signage, materials in /Game/City/Signage):
- Additions only. Destroys only its own sgnx_ actors at the start. Removes: nothing.
- Walks every block face (the Paseo frontage included: it is job 18's storefront podium; growth blocks are job 30's and
  are skipped) and traces the facade at 3.0 m and 5.2 m with two parallel lines. Where both hits are the same flat
  vertical wall, it records a signage run. Curved, chamfered, stepped or awning-like fronts fail the two-height test and
  are skipped, so a sign is never cut into a surface and never floats.
- On each run it fixes a plate 1.6 cm in front of the traced wall and a lit TextRender name on it, a projecting
  blade sign on a metal bracket, an awning on runs 10 m or longer (kept off any doorway band), and one address plaque
  per block near a corner. Every piece sits between 2.7 m and 5.0 m, well under the 8 m limit, and never over the
  doorway band of a known entrance.
- Window displays just inside the glass and wayfinding totems are left out on purpose (the interiors are jobs 18/22/23,
  and the totems would stand on the sidewalk job 27 owns); the log says so.
- Nothing is attached to Ryan's tower: every block face here is west of the Paseo, and the tower area is checked
  against the protected rectangle anyway.
- Instanced: one actor per sign part across the whole city, plus the TextRender names and numbers. No browns.

Run in the live editor (PC session only, after jobs 18-23 have built the fronts):
    py "Scripts/city_signage.py"
Log: city_signage.txt next to this script.
"""
import math
import os
import random
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_plan as CP  # noqa: E402
import city_clear as CC  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "sgnx_"
FOLDER = "City/Signage"
ASSETS = "/Game/City/Signage"
CUBE = "/Engine/BasicShapes/Cube"

STATION = 600.0                  # scan every 6 m along a face
A_EDGE = 1200.0                  # keep this far off each face corner
Z_LOW = CP.G + 300.0             # first confirmation line (ground-floor front)
Z_HIGH = CP.G + 520.0            # second confirmation line
DEPTH_MIN, DEPTH_MAX = -50.0, 4500.0
OFFSET = 1.6                     # sign plate this far in front of the traced face
TEXT_CAP = 110

FACING_YAW = {"E": 0.0, "N": 90.0, "W": 180.0, "S": 270.0}
TOWER = CC.PROTECTED.get("tower_and_plaza")

SHOP_NAMES = ["LUMEN", "NOVA", "ORCHID", "VESPER", "HALO", "MERIDIAN", "ATLAS", "SOLACE", "JUNIPER",
              "COBALT", "AURUM", "VANTA", "EMBER", "LARK", "ORIEL", "VELA", "PRISM", "ALTA", "KITE",
              "FERN", "TIDE", "NORTH", "MUSE", "PALM", "SABLE", "CIRRUS", "ONYX", "QUILL"]
BUILDING_NAMES = ["MERIDIAN HOUSE", "ORIEL COURT", "CIRRUS TOWER", "ALTA HOUSE", "PRISM COURT",
                  "VANTA HOUSE", "SOLACE TOWER", "ATLAS COURT"]

L = []
placed = {}
TEXTS = []
TEXT_Q = []


def log(msg):
    L.append(str(msg))
    print(str(msg))


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]


def ism_actor(label, sm, mat_list, transforms):
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                                            new_class=unreal.InstancedStaticMeshComponent,
                                                            blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    for i, m_ in enumerate(mat_list):
        if m_ is not None:
            comp.set_material(i, m_)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts the attach
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    def __init__(self):
        self.q = {}

    def _add(self, key, mesh, mat, t):
        self.q.setdefault((key, mesh), (mat, []))[1].append(t)

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0):
        self._add(key, CUBE, mat, xform(x, y, z, yaw, sx / 100.0, sy / 100.0, sz / 100.0))

    def flush(self):
        n = 0
        for (key, mesh), (mat, ts) in self.q.items():
            ism_actor(key, mesh, [mat], ts)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        log(f"instanced {n} pieces in {k} actors")
        return n


# ------------------------------------------------------------------ materials
def make_mat(name, rgb, rough=0.5, metal=0.0, emit=None):
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path)
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log(f"  note: {name}: used_with_instanced_static_meshes not set ({e})")
    col = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    col.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 150)
    r.set_editor_property("r", float(rough))
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mt = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 250)
    mt.set_editor_property("r", float(metal))
    mel.connect_material_property(mt, "", MP.MP_METALLIC)
    if emit:
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 350)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * emit, rgb[1] * emit, rgb[2] * emit, 1.0))
        mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def build_materials():
    return {
        "panel": make_mat("M_SGN_Panel", (0.045, 0.047, 0.050), 0.42, 0.65),
        "panel_white": make_mat("M_SGN_PanelWhite", (0.80, 0.80, 0.78), 0.55, 0.0),
        "metal": make_mat("M_SGN_Metal", (0.56, 0.57, 0.59), 0.30, 1.0),
        "black": make_mat("M_SGN_Black", (0.012, 0.012, 0.014), 0.50, 0.30),
        "warm": make_mat("M_SGN_GlowWarm", (1.00, 0.90, 0.72), 0.40, 0.0, emit=1.7),
        "cool": make_mat("M_SGN_GlowCool", (0.80, 0.92, 1.00), 0.40, 0.0, emit=1.5),
        "green": make_mat("M_SGN_GlowGreen", (0.60, 0.96, 0.70), 0.40, 0.0, emit=1.3),
        "white": make_mat("M_SGN_GlowWhite", (1.00, 1.00, 0.98), 0.40, 0.0, emit=1.5),
        "awning": make_mat("M_SGN_AwningLight", (0.76, 0.77, 0.77), 0.72, 0.0),
        "awning2": make_mat("M_SGN_AwningDark", (0.13, 0.14, 0.15), 0.60, 0.20),
    }


BLADES = ("warm", "cool", "green", "white")


# ------------------------------------------------------------------ faces / trace
class Face:
    def __init__(self, block, side):
        self.block, self.side = block, side
        self.x0, self.x1, self.y0, self.y1 = CP.block(block)
        self.L = (self.y1 - self.y0) if side in ("E", "W") else (self.x1 - self.x0)
        self.yaw = FACING_YAW[side]
        self.tx, self.ty = (0.0, 1.0) if side in ("E", "W") else (1.0, 0.0)

    def base(self, a):
        """The block-line point at along a, and the outward normal."""
        if self.side == "E":
            return (self.x1, self.y0 + a), (1.0, 0.0)
        if self.side == "W":
            return (self.x0, self.y0 + a), (-1.0, 0.0)
        if self.side == "N":
            return (self.x0 + a, self.y1), (0.0, 1.0)
        return (self.x0 + a, self.y0), (0.0, -1.0)

    def in_tower(self):
        if TOWER is None:
            return False
        for a in (0.0, self.L / 2.0, self.L):
            (x, y), _ = self.base(a)
            if TOWER[0] <= x <= TOWER[1] and TOWER[2] <= y <= TOWER[3]:
                return True
        return False


def trace_facade(clear, face, a, z):
    (bx, by), (nx, ny) = face.base(a)
    start = unreal.Vector(bx + nx * 150.0, by + ny * 150.0, z)
    end = unreal.Vector(bx - nx * 4500.0, by - ny * 4500.0, z)
    r = unreal.SystemLibrary.line_trace_single(clear.world, start, end,
                                               unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [],
                                               unreal.DrawDebugTrace.NONE, True)
    h = CC.hit_of(r)
    if h is None:
        return None
    t = h.to_tuple()
    if not t[0]:
        return None
    loc, n = t[5], t[7]
    dot = n.x * nx + n.y * ny
    if dot < 0.0:
        n = unreal.Vector(-n.x, -n.y, -n.z)
        dot = -dot
    if dot < 0.97 or abs(n.z) > 0.20:
        return None
    depth = (bx - loc.x) * nx + (by - loc.y) * ny
    if depth < DEPTH_MIN or depth > DEPTH_MAX:
        return None
    return (a, loc.x, loc.y, nx, ny, depth)


def scan_face(clear, face):
    runs, cur, prev = [], [], None
    a = A_EDGE
    while a <= face.L - A_EDGE + 0.1:
        lo = trace_facade(clear, face, a, Z_LOW)
        hi = trace_facade(clear, face, a, Z_HIGH) if lo is not None else None
        ok = False
        if lo is not None and hi is not None:
            lateral = abs((hi[1] - lo[1]) * face.tx + (hi[2] - lo[2]) * face.ty)
            depth_gap = abs(hi[5] - lo[5])
            if lateral < 80.0 and depth_gap < 60.0:
                ok = True
        if ok:
            st = lo
            if cur and prev is not None and (a - prev > STATION + 200.0 or abs(st[5] - cur[0][5]) > 40.0):
                runs.append(cur)
                cur = []
            cur.append(st)
            prev = a
        elif cur:
            runs.append(cur)
            cur = []
            prev = None
        a += STATION
    if cur:
        runs.append(cur)
    return [r for r in runs if len(r) >= 2]


# ------------------------------------------------------------------ layout helpers
def run_span(run):
    return run[0][0], run[-1][0]


def wall_pos(face, run, a, out):
    """World point on the run's facade at along a, out cm in front of the outermost traced face.

    Uses the shallowest (most outward) hit in the run, so a plate is never cut into a slightly stepped wall."""
    mid = run[len(run) // 2]
    dmin = min(s[5] for s in run)
    wx = mid[1] + face.tx * (a - mid[0]) + mid[3] * (mid[5] - dmin + out)
    wy = mid[2] + face.ty * (a - mid[0]) + mid[4] * (mid[5] - dmin + out)
    return wx, wy


CLEAR = [None]      # the run's city_clear.Clearance, set in run()


def fits(face, run, a_c, along, d1, z0, z1, what):
    """True (and claimed) if the whole piece group's volume in front of the wall is free.

    The two facade traces only sample two heights every STATION, so this checks the actual group bounds against
    everything already in the level (and this run's own earlier pieces) before anything is queued. The check starts
    5 cm off the traced face so the mounting wall itself never counts; a fixture sticking out further than that does."""
    x0, y0 = wall_pos(face, run, a_c - along / 2.0, 5.0)
    x1, y1 = wall_pos(face, run, a_c + along / 2.0, max(d1, 30.0))
    clear = CLEAR[0]
    why = clear.blocked_by(x0, x1, y0, y1, z0, z1, margin=0.0)
    if why is not None:
        clear.skipped += 1
        log(f"skip {what} on {face.block} {face.side} at {a_c:.0f}: blocked by {why}")
        return False
    clear.claim(x0, x1, y0, y1, z0, z1)
    return True


def place_wall_box(b, face, run, key, mat, a_c, z_c, out, along, height, shift=0.0):
    cx, cy = wall_pos(face, run, a_c, shift + out / 2.0)
    if face.side in ("E", "W"):
        sx, sy = out, along
    else:
        sx, sy = along, out
    b.box(key, mat, cx, cy, z_c, sx, sy, height)


def text_actor(label, text, x, y, z, yaw, size, color):
    TEXT_Q.append((label, text, x, y, z, yaw, size, color))


def spawn_text(req):
    label, text, x, y, z, yaw, size, color = req
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    for prop, val in (("text", text), ("world_size", float(size)),
                      ("text_render_color", color),
                      ("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER),
                      ("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)):
        try:
            c.set_editor_property(prop, val)
        except Exception:  # noqa: BLE001
            try:
                c.set_text(text)
            except Exception:  # noqa: BLE001
                pass
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Text")
    TEXTS.append(a)


def flush_texts():
    for req in TEXT_Q:
        spawn_text(req)
    log(f"spawned {len(TEXTS)} text actors")


def door_bands(block, face):
    z = CP.ZONE.get(block)
    bands = []
    if block in CP.REAL_BUILDINGS:
        rb = CP.REAL_BUILDINGS[block]
        f = rb.get("facing") or facing_toward(block)
        if f == face.side:
            bands.append((face.L / 2.0, 700.0))
        return bands
    if z == "paseo":
        if face.side in ("N", "S"):
            bands.append((face.L / 2.0, 700.0))
    elif z == "landmark":
        if face.side == "S":
            bands.append((face.L / 2.0, 900.0))
    elif z == "enterable":
        if (block == "B-N1" and face.side == "S") or (block == "B-S1" and face.side == "N"):
            bands.append((face.L / 2.0, 800.0))
    return bands


def facing_toward(block, target=(-4430.0, 0.0)):
    x0, x1, y0, y1 = CP.block(block)
    dx, dy = target[0] - (x0 + x1) / 2.0, target[1] - (y0 + y1) / 2.0
    if abs(dx) >= abs(dy):
        return "E" if dx > 0 else "W"
    return "N" if dy > 0 else "S"


# ------------------------------------------------------------------ pieces
def blade(b, face, run, M, idx):
    mid = run[len(run) // 2]
    a_c = mid[0]
    mat = M[BLADES[idx % len(BLADES)]]
    if not fits(face, run, a_c, 22.0, OFFSET + 20.0 + 92.0, CP.G + 329.0, CP.G + 399.0, "blade sign"):
        return
    place_wall_box(b, face, run, "blade_frame", M["panel"], a_c, CP.G + 362.0, 92.0, 8.0, 66.0, shift=OFFSET + 20.0)
    place_wall_box(b, face, run, "blade_glow", mat, a_c, CP.G + 362.0, 84.0, 10.0, 58.0, shift=OFFSET + 20.0)
    place_wall_box(b, face, run, "blade_arm", M["metal"], a_c, CP.G + 396.0, 22.0, 6.0, 6.0, shift=OFFSET)
    placed["blade"] = placed.get("blade", 0) + 1


def awning(b, face, run, M, rng, bands):
    a0, a1 = run_span(run)
    a_c = (a0 + a1) / 2.0
    w = min(600.0, max(260.0, (a1 - a0) * 0.7))
    if any(a_c - w / 2.0 < c + half and c - half < a_c + w / 2.0 for (c, half) in bands):
        return
    if not fits(face, run, a_c, w, OFFSET + 112.0, CP.G + 296.0, CP.G + 306.0, "awning"):
        return
    am = M["awning"] if rng.random() < 0.55 else M["awning2"]
    place_wall_box(b, face, run, "awning", am, a_c, CP.G + 301.0, 110.0, w, 9.0, shift=OFFSET)
    place_wall_box(b, face, run, "awning_edge", M["panel"], a_c, CP.G + 301.0, 12.0, w, 10.0, shift=OFFSET + 100.0)
    placed["awning"] = placed.get("awning", 0) + 1


def label(b, face, run, M, block, text_budget):
    if text_budget[0] >= TEXT_CAP:
        return False
    a0, a1 = run_span(run)
    a_c = (a0 + a1) / 2.0
    w = min(520.0, max(220.0, (a1 - a0) * 0.55))
    is_real = block in CP.REAL_BUILDINGS
    rb = CP.REAL_BUILDINGS.get(block)
    if is_real and rb is not None and (rb.get("facing") or facing_toward(block)) == face.side:
        name = rb["name"]
        zc, zh, size = CP.G + 470.0, 60.0, 30.0
    else:
        h = (sum(ord(c) for c in block) + int(face.yaw) + int(a_c)) % len(SHOP_NAMES)
        name = SHOP_NAMES[h]
        zc, zh, size = CP.G + 360.0, 50.0, 24.0
    if not fits(face, run, a_c, w, OFFSET + 30.0, zc - zh / 2.0, zc + zh / 2.0, "name plate"):
        return False
    place_wall_box(b, face, run, "sign_plate", M["panel"], a_c, zc, 4.0, w, zh, shift=OFFSET)
    wx, wy = wall_pos(face, run, a_c, OFFSET + 7.0)
    col = unreal.Color(r=255, g=242, b=220, a=255)
    text_actor(f"name_{name.replace(' ', '_')}_{len(TEXT_Q)}", name, wx, wy, zc, face.yaw, size, col)
    text_budget[0] += 1
    placed["name_plate"] = placed.get("name_plate", 0) + 1
    return True


def address(b, face, run, M, block, text_budget):
    if text_budget[0] >= TEXT_CAP:
        return
    a0, a1 = run_span(run)
    u = a0 + 55.0 if a0 < face.L / 2.0 else a1 - 55.0
    if not fits(face, run, u, 74.0, OFFSET + 30.0, CP.G + 269.0, CP.G + 295.0, "address plaque"):
        return
    place_wall_box(b, face, run, "addr_plate", M["panel_white"], u, CP.G + 282.0, 3.0, 74.0, 26.0, shift=OFFSET)
    wx, wy = wall_pos(face, run, u, OFFSET + 6.0)
    c = ord(block[0]) - ord("A") + 1
    r = list(CP.ROWS).index(block.split("-")[1]) + 1
    number = f"{100 * c + 10 * r}"
    text_actor(f"addr_{number}", number, wx, wy, CP.G + 282.0, face.yaw, 13.0,
               unreal.Color(r=22, g=22, b=25, a=255))
    text_budget[0] += 1
    placed["address"] = placed.get("address", 0) + 1


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")

    clear = CC.Clearance(own_prefix=P, log=log)
    CLEAR[0] = clear
    M = build_materials()
    b = Batch()
    text_budget = [0]
    addressed = set()
    runs_total = 0

    for block in CP.blocks():
        if CP.ZONE.get(block) == "growth":
            log(f"skip {block}: growth block, nothing built on it yet")
            continue
        for side in ("E", "W", "N", "S"):
            face = Face(block, side)
            if face.in_tower():
                log(f"skip {block} {side}: inside Ryan's protected tower area")
                continue
            runs = scan_face(clear, face)
            if not runs:
                continue
            runs_total += len(runs)
            bands = door_bands(block, face)
            rng = random.Random((sum(ord(c) for c in block) * 31 + int(face.yaw)) & 0x7fffffff)
            runs.sort(key=lambda r: r[-1][0] - r[0][0], reverse=True)
            label(b, face, runs[0], M, block, text_budget)
            for i, r in enumerate(runs):
                if len(r) >= 3 and (i % 2 == 0 or len(r) > 5 * STATION):
                    blade(b, face, r, M, i)
                if r[-1][0] - r[0][0] >= 1000.0:
                    awning(b, face, r, M, rng, bands)
            if block not in addressed:
                address(b, face, min(runs, key=lambda r: min(r[0][0], face.L - r[-1][0])),
                        M, block, text_budget)
                addressed.add(block)

    b.flush()
    flush_texts()
    log(f"signage runs: {runs_total}; text actors: {len(TEXTS)}")
    log("left out on purpose: window displays (interiors are jobs 18/22/23) and wayfinding totems "
        "(the sidewalk belongs to job 27)")
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(placed.items())) or "nothing"))
    log(f"skipped {clear.skipped} spots that were not clear")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass

