"""cl_dt_big_bricks: Downtown A-N1 corner wall, bricks at real size (job 222 of the office swarm).

SWARM.md job 222, word for word:
"Cleanup: Downtown A-N1 corner wall: bricks at real size"

unreal/Jobs/CLEANUP_NOTES.md ("Downtown: Bricks are far too big on a corner wall"), word for word:
- Where: the wall at the south-east corner of A-N1, about x -8000, y 1600. Shot 13_dt_axis_street.jpg.
- What's wrong: The brick pattern is stretched, so each brick looks several times too large.
- Done looks like: Bricks on that wall are normal brick size next to a car or a door.

What this script does (label prefix cl222x_, folder City/Cleanup/Downtown):
- Destroys only its own cl222x_* actors at the start, then rebuilds. Safe to re-run. It never destroys,
  moves, re-scales, re-materials or hides any other actor, and it never deletes assets. Additions only.
- Scans the south-east corner of A-N1 (x -9900..-7230, y 1400..2600 with city_clear.Clearance) for the wall
  the note describes: tall wall boxes whose face material reads as brick (a brick texture stretched over a
  big face). Every candidate box is logged with its owner label and face material.
- Re-faces every confirmed brick wall face with true-scale running-bond brickwork (22 cm stretchers,
  7.5 cm courses, 1 cm mortar joints): a generated brick texture mapped from world position, so the scale
  is exact by construction whatever the face size. Grey-buff brick (no browns), per-brick tone variation,
  speckle and recessed mortar joints, so it holds up close next to a car or a door.
- Each veneer piece is verified before it is built: the wall must actually be there (the sliver just inside
  the face is blocked, and the blocker label is logged), and the 2 cm-proud veneer slot must be clear
  (margin 0, so the wall itself never blocks its own veneer). Door, glass and window spans in the face are
  carved out with a margin, so no doorway or real glazing is ever covered. Anything not clear is skipped
  and logged. Veneer pieces butt edge to edge (no overlaps, no coplanar faces: 2 cm proud, 0.5 cm under
  the wall top, buried at the foot).
- If no brick-faced wall is found in the corner zone (stale actor already gone, or the note's wall carries
  a non-brick material on this branch), the script logs every candidate it checked and builds nothing
  rather than cladding a good facade or floating panels in mid-air.
- New assets (textures T_Cl222_Brick, material M_Cl222_Brick) go in /Game/City/Cleanup/Downtown, the job's
  own folder. The PNG source goes in <project>/SourceArt/CleanupDowntown (cached; CL222_REGEN=1 remakes it).

Run in the live editor (PC session only):
    py "Scripts/cl_dt_big_bricks.py"
Log: cl_dt_big_bricks.txt next to this script.
"""

import math
import os
import random
import struct
import sys
import traceback
import zlib

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
PROJECT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())

P = "cl222x_"
FOLDER = "City/Cleanup/Downtown"
GAME = "/Game/City/Cleanup/Downtown"
TEXD = GAME + "/Textures"
SRC = os.path.join(PROJECT, "SourceArt", "CleanupDowntown")
CUBE = "/Engine/BasicShapes/Cube"
REGEN = os.environ.get("CL222_REGEN") == "1"

LOG = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
L = []


def log(msg):
    L.append(str(msg))


# ------------------------------------------------------------------ the corner zone (cm, z up, ground/street G -3800)
# SE corner of A-N1 (city_plan: A = x -16330..-7330, N1 = y 1500..10500). The zone covers the whole south
# return of the NORDEN GOODS podium composition (core south face y 1500, end pier, corner drum south) plus
# a margin, so a confirmed brick face is clad in full and nothing outside the corner is touched.
ZX0, ZX1 = -9900.0, -7230.0
ZY0, ZY1 = 1400.0, 2600.0
ZZ0, ZZ1 = -3950.0, -2150.0

# True-scale brick: 22 cm stretchers, 7.5 cm courses, 1 cm joints. One texture tile holds 16 x 8 bricks.
BRICK_L, BRICK_H, JOINT = 22.0, 7.5, 1.0
TILE_U, TILE_V = 16 * BRICK_L, 8 * BRICK_H  # 352 x 60 cm
TEX_W, TEX_H = 2048, 352  # ~5.8 px per cm: crisp brick edges in a close-up

VENEER_PROUD = 2.0    # veneer outer face stands this far off the wall face (no coplanar flicker)
VENEER_IN = 0.5       # ... and bites this far into the wall (no floating edge)
TOP_GAP = 0.5         # veneer stops this far under the wall top (a shadow gap, never coplanar)
END_INSET = 1.0       # veneer stops this far short of each face end (reads as a panel joint)
MAX_SEG = 300.0       # longest single veneer piece (butt joints on one plane are invisible)
MIN_SEG = 20.0        # shorter remainders are skipped, not slivered in
OPEN_MARGIN = 5.0     # veneer keeps this clear of any door / glass / window span in the face
OPEN_WORDS = ("door", "glass", "window", "louvre", "vent", "grille", "shutter")


# ------------------------------------------------------------------ tiny PNG toolkit (no PIL needed)
class Img:
    def __init__(self, w, h, rgba=(0, 0, 0, 255)):
        self.w, self.h = w, h
        self.buf = bytearray(bytes(rgba) * (w * h))

    def put(self, x, y, r, g, b):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 4
            self.buf[i] = max(0, min(255, int(r)))
            self.buf[i + 1] = max(0, min(255, int(g)))
            self.buf[i + 2] = max(0, min(255, int(b)))
            self.buf[i + 3] = 255

    def rect(self, x0, y0, x1, y1, col):
        for y in range(max(0, int(y0)), min(self.h, int(y1))):
            for x in range(max(0, int(x0)), min(self.w, int(x1))):
                self.put(x, y, *col)

    def save(self, path):
        raw = b"".join(b"\x00" + bytes(self.buf[y * self.w * 4:(y + 1) * self.w * 4]) for y in range(self.h))

        def chunk(t, d):
            c = struct.pack(">I", len(d)) + t + d
            return c + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
        with open(path, "wb") as f:
            f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", self.w, self.h, 8, 6, 0, 0, 0))
                    + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))


def make_brick(path):
    """Grey-buff running-bond brick, one tile = 352 x 60 cm (16 stretchers of 22 cm, 8 courses of 7.5 cm,
    1 cm mortar joints). Per-brick tone and speckle, recessed mortar. Offset rows wrap in x, so the tile
    repeats seamlessly. Deterministic (seeded per brick), cached like the other city scripts' textures."""
    if os.path.exists(path) and not REGEN:
        return
    bw, bh = TEX_W // 16, TEX_H // 8  # one brick cell in px (128 x 44)
    hx = max(2, int(round(JOINT / TILE_U * TEX_W)) // 2)  # half of the 1 cm joint each side
    hy = max(2, int(round(JOINT / TILE_V * TEX_H)) // 2)
    img = Img(TEX_W, TEX_H)
    rng = random.Random(222)
    # mortar bed first (whole tile), with its own noise
    for y in range(TEX_H):
        for x in range(TEX_W):
            m = 0.92 + 0.16 * rng.random()
            img.put(x, y, 150 * m, 143 * m, 132 * m)
    # bricks on top, inset by the joint; odd rows offset half a brick, wrapping in x
    for row in range(8):
        off = bw // 2 if row % 2 else 0
        for col in range(-1, 17):
            key = (row, col % 16)
            br = random.Random(22200 + key[0] * 16 + key[1])
            tone = br.uniform(0.90, 1.10)
            if br.random() < 0.10:
                tone *= 0.85  # an occasional flashed header
            warm = br.uniform(-4.0, 4.0)
            base = (170 * tone + warm, 163 * tone + warm * 0.6, 152 * tone)
            x0 = col * bw + off
            for yy in range(row * bh + hy, (row + 1) * bh - hy):
                for xx in range(x0 + hx, x0 + bw - hx):
                    sp = rng.uniform(-6.0, 6.0)
                    edge = 0.94 if yy >= (row + 1) * bh - hy - 1 else 1.0  # recess shadow at the brick foot
                    img.put(xx % TEX_W, yy, base[0] * edge + sp, base[1] * edge + sp, base[2] * edge + sp)
    img.save(path)


def need(path):
    return REGEN or not os.path.exists(path)


def asset(path):
    return unreal.load_asset(path)


def import_png(path, name):
    old = asset("%s/%s" % (TEXD, name))
    if old is not None and not REGEN:
        return old
    if need(path) or not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        make_brick(path)
    t = unreal.AssetImportTask()
    t.filename = path
    t.destination_path, t.destination_name = TEXD, name
    t.automated, t.replace_existing, t.save = True, True, False
    tools.import_asset_tasks([t])
    tex = asset("%s/%s" % (TEXD, name))
    if tex is None:
        raise RuntimeError("texture import failed: %s" % name)
    tex.set_editor_property("srgb", True)
    return tex


def new_mat(name):
    m = asset("%s/%s" % (GAME, name)) or tools.create_asset(name, GAME, unreal.Material,
                                                            unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    return m


def const(m, v, x, y):
    k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, x, y)
    k.set_editor_property("r", v)
    return k


def build_brick_material(tex):
    """M_Cl222_Brick: the brick texture projected from world position (triplanar, one tile per 352 x 60 cm
    of wall), so every veneer face shows true-scale brickwork whatever its size. The wall this fixes got its
    giant bricks from a fixed-tiling texture on a big face; world mapping cannot stretch like that."""
    m = new_mat("M_Cl222_Brick")
    wp = mel.create_material_expression(m, unreal.MaterialExpressionWorldPosition, -1700, 0)
    nrm = mel.create_material_expression(m, unreal.MaterialExpressionVertexNormalWS, -1700, 600)

    def mask(src, r, g, b, y):
        k = mel.create_material_expression(m, unreal.MaterialExpressionComponentMask, -1400, y)
        k.set_editor_property("r", r)
        k.set_editor_property("g", g)
        k.set_editor_property("b", b)
        k.set_editor_property("a", False)
        mel.connect_material_expressions(src, "", k, "")
        return k

    def mul(a, b, y):
        k = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -1100, y)
        mel.connect_material_expressions(a, "", k, "A")
        mel.connect_material_expressions(b, "", k, "B")
        return k

    wx, wy, wz = mask(wp, True, False, False, -300), mask(wp, False, True, False, -200), mask(
        wp, False, False, True, -100)
    ax = mel.create_material_expression(m, unreal.MaterialExpressionAbs, -1200, 600)
    mel.connect_material_expressions(mask(nrm, True, False, False, 600), "", ax, "")
    ay = mel.create_material_expression(m, unreal.MaterialExpressionAbs, -1200, 700)
    mel.connect_material_expressions(mask(nrm, False, True, False, 700), "", ay, "")
    # wall_u runs across the face in cm, wall_v runs down it (-z)
    wall_u = mel.create_material_expression(m, unreal.MaterialExpressionAdd, -1000, 0)
    mel.connect_material_expressions(mul(wx, ay, -50), "", wall_u, "A")
    mel.connect_material_expressions(mul(wy, ax, -60), "", wall_u, "B")
    wall_v = mul(wz, const(m, -1.0, -1200, 100), 100)
    uu = mel.create_material_expression(m, unreal.MaterialExpressionDivide, -800, 0)
    mel.connect_material_expressions(wall_u, "", uu, "A")
    mel.connect_material_expressions(const(m, TILE_U, -1000, 50), "", uu, "B")
    vv = mel.create_material_expression(m, unreal.MaterialExpressionDivide, -800, 200)
    mel.connect_material_expressions(wall_v, "", vv, "A")
    mel.connect_material_expressions(const(m, TILE_V, -1000, 250), "", vv, "B")
    uv = mel.create_material_expression(m, unreal.MaterialExpressionAppendVector, -650, 100)
    mel.connect_material_expressions(uu, "", uv, "A")
    mel.connect_material_expressions(vv, "", uv, "B")
    s = mel.create_material_expression(m, unreal.MaterialExpressionTextureSample, -450, 100)
    s.set_editor_property("texture", tex)
    mel.connect_material_expressions(uv, "", s, "UVs")
    mel.connect_material_property(s, "RGB", MP.MP_BASE_COLOR)
    mel.connect_material_property(const(m, 0.85, -250, 400), "", MP.MP_ROUGHNESS)
    mel.recompile_material(m)
    mel.set_base_material_usage(m, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    return m


# ------------------------------------------------------------------ instancing (one actor, like city_crossings)
_sds = [None]


def xform(x, y, z, yaw=0.0, sx=1.0, sy=1.0, sz=1.0):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def ism_actor(label, mesh_path, mat, transforms):
    sm = asset(mesh_path)
    if sm is None:
        raise RuntimeError("mesh missing: %s" % mesh_path)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(
        parent_handle=root, new_class=unreal.InstancedStaticMeshComponent, blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    comp.set_material(0, mat)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(transforms, False, True)
    for _m in comp.get_materials():
        if _m is not None:
            mel.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    return a


# ------------------------------------------------------------------ finding the wall
def face_material(ref):
    """(material name, mesh name, component name) of the face's owner, for the evidence log."""
    try:
        a, c, _idx, _veg = ref
    except (TypeError, ValueError):
        return ("<no ref>", "", "")
    try:
        mats = c.get_materials()
        mn = mats[0].get_name() if mats and mats[0] is not None else "<no material>"
    except Exception:  # noqa: BLE001
        mn = "<material unreadable>"
    try:
        sm = c.static_mesh
        sn = sm.get_name() if sm is not None else "<no mesh>"
    except Exception:  # noqa: BLE001
        sn = "<mesh unreadable>"
    try:
        cn = c.get_name()
    except Exception:  # noqa: BLE001
        cn = "<comp unreadable>"
    return (mn, sn, cn)


def is_brick_material(mat_name):
    return "brick" in (mat_name or "").lower()


def is_opening_label(label):
    ll = (label or "").lower()
    return any(w in ll for w in OPEN_WORDS)


def overlaps(a0, a1, b0, b1):
    return a0 < b1 and b0 < a1


def main():
    # 1. our own actors first (idempotent re-runs)
    mine = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in mine:
        ea.destroy_actor(a)
    log("removed %d old %s* actors" % (len(mine), P))

    cube = asset(CUBE)
    if cube is None:
        raise RuntimeError("engine mesh missing: %s" % CUBE)

    # 2. texture + material (cached; scale-exact by world mapping)
    os.makedirs(SRC, exist_ok=True)
    png = os.path.join(SRC, "cl222_brick.png")
    if need(png) or not os.path.exists(png):
        make_brick(png)
        log("brick texture generated: %s (tile 352 x 60 cm: 16 x 22 cm stretchers, 8 x 7.5 cm courses)" % png)
    else:
        log("brick texture cached: %s" % png)
    tex = import_png(png, "T_Cl222_Brick")
    brick_mat = build_brick_material(tex)
    log("material ready: %s/M_Cl222_Brick (world-mapped, true-scale brickwork)" % GAME)

    # 3. clearance scan
    clear = CC.Clearance(own_prefix=P, log=log)

    # 4. candidates: tall wall boxes in the corner zone
    cands = []
    for i, (box, who) in enumerate(clear.boxes):
        if box is None:
            continue
        x0, x1, y0, y1, z0, z1 = box
        if x1 < ZX0 or x0 > ZX1 or y1 < ZY0 or y0 > ZY1 or z1 < ZZ0 or z0 > ZZ1:
            continue
        if z1 - z0 < 200.0:
            continue
        ref = clear.refs[i] if i < len(clear.refs) else None
        if ref is None:
            continue
        try:
            lab = ref[0].get_actor_label()
        except Exception:  # noqa: BLE001
            lab = who
        if lab.startswith(P):
            continue
        mn, sn, cn = face_material(ref)
        cands.append({"box": box, "label": lab, "mat": mn, "mesh": sn, "comp": cn})
    log("candidate wall boxes in the corner zone (x %.0f..%.0f, y %.0f..%.0f): %d"
        % (ZX0, ZX1, ZY0, ZY1, len(cands)))
    for c in cands:
        b = c["box"]
        log("  box x %.0f..%.0f y %.0f..%.0f z %.0f..%.0f label %s comp %s mesh %s material %s"
            % (b[0], b[1], b[2], b[3], b[4], b[5], c["label"], c["comp"], c["mesh"], c["mat"]))

    brick = [c for c in cands if is_brick_material(c["mat"])]
    other = [c for c in cands if not is_brick_material(c["mat"])]
    for c in other:
        log("skip (material %s is not brick; good facades are never re-faced): %s" % (c["mat"], c["label"]))
    if not brick:
        log("no brick-faced wall in the corner zone: nothing built (no floating panels, no good facade touched)")
        log("DONE: 0 veneer pieces (no brick wall to fix on this branch)")
        return

    # 5. openings (doors / glass / windows) in the zone: veneer keeps clear of every one of them
    openings = []
    for i, (box, who) in enumerate(clear.boxes):
        if box is None:
            continue
        x0, x1, y0, y1, z0, z1 = box
        if x1 < ZX0 or x0 > ZX1 or y1 < ZY0 or y0 > ZY1:
            continue
        ref = clear.refs[i] if i < len(clear.refs) else None
        lab = who
        if ref is not None:
            try:
                lab = ref[0].get_actor_label()
            except Exception:  # noqa: BLE001
                pass
        if is_opening_label(lab):
            openings.append((box, lab, box))
    if openings:
        for b, lab, _ob in openings:
            log("opening kept clear: %s x %.0f..%.0f y %.0f..%.0f z %.0f..%.0f"
                % (lab, b[0], b[1], b[2], b[3], b[4], b[5]))

    # 6. re-face every confirmed brick box, face by face, piece by piece
    xforms, n_face, n_skip = [], 0, 0
    brick_boxes = {c["box"] for c in brick}  # re-faced boxes never count as their own keep-outs

    def wall_behind(x0, x1, y0, y1, z0, z1, what):
        """The sliver just inside the wall face must be blocked (the wall is really there)."""
        why = clear.blocked_by(x0, x1, y0, y1, z0, z1, margin=0.0)
        if why is None:
            log("skip %s: no wall behind the face (slot empty)" % what)
            return None
        return why

    def try_piece(sx0, sx1, sy0, sy1, sz0, sz1, fx0, fx1, fy0, fy1, fz0, fz1,
                  wx0, wx1, wy0, wy1, wz0, wz1, what):
        """Build one veneer box (f) over the wall sliver (w). The slot check (s) covers only the proud part
        of the veneer, touching the wall face exactly, so the wall never blocks its own veneer (margin 0 and
        strict inequalities make touching faces pass). The wall sliver just inside the face must be blocked
        (the wall is really there); then the full box is claimed and built."""
        backer = wall_behind(wx0, wx1, wy0, wy1, wz0, wz1, what)
        if backer is None:
            return False
        if not clear.is_clear(sx0, sx1, sy0, sy1, sz0, sz1, margin=0.0, what=what):
            return False
        if not clear.claim(fx0, fx1, fy0, fy1, fz0, fz1):
            log("skip %s: claim failed" % what)
            return False
        log("veneer %s (backed by %s)" % (what, backer))
        return True

    def emit_face(axis, fixed, a0, a1, z0, z1, out_sign, lab):
        """Re-face one vertical side of a confirmed brick box. axis 'y' = face plane y == fixed (faces +-y,
        spans x); axis 'x' = face plane x == fixed (faces +-x, spans y). Veneer is 2 cm proud, 0.5 cm in,
        0.5 cm under the top, 1 cm short of each end; pieces butt, <= 300 cm each."""
        built_skipped = [0, 0]
        lo, hi = (sorted((a0, a1)))
        lo += END_INSET
        hi -= END_INSET
        z0c, z1c = z0, z1 - TOP_GAP
        if hi - lo < MIN_SEG or z1c - z0c < 100.0:
            log("skip face %s %s %.0f (too small after insets)" % (lab, axis, fixed))
            return (0, 1)
        # keep-out spans along the face from door / glass / window boxes
        # (re-faced brick boxes never carve themselves: a glass-named brick wall is trusted by its material)
        keep = []
        for (ox0, ox1, oy0, oy1, oz0, oz1), olab, obox in openings:
            if obox in brick_boxes:
                continue
            if oz1 < z0c or oz0 > z1c:
                continue
            if axis == "y":
                if oy1 < fixed - 60.0 or oy0 > fixed + 60.0:
                    continue
                if overlaps(ox0, ox1, lo, hi):
                    keep.append((max(lo, ox0) - OPEN_MARGIN, min(hi, ox1) + OPEN_MARGIN, olab))
            else:
                if ox1 < fixed - 60.0 or ox0 > fixed + 60.0:
                    continue
                if overlaps(oy0, oy1, lo, hi):
                    keep.append((max(lo, oy0) - OPEN_MARGIN, min(hi, oy1) + OPEN_MARGIN, olab))
        # face extent minus keep-outs, then <= MAX_SEG pieces
        spans, cur = [], lo
        for k0, k1, _kl in sorted(keep):
            if k0 > cur:
                spans.append((cur, min(k0, hi)))
            cur = max(cur, k1)
        if cur < hi:
            spans.append((cur, hi))
        if keep:
            log("face %s %s %.0f: %d opening span(s) carved out" % (lab, axis, fixed, len(keep)))
        for s0, s1 in spans:
            if s1 - s0 > MAX_SEG:
                # split into butt-jointed pieces (touching passes margin 0; no overlaps, no gaps)
                n = int(math.ceil((s1 - s0) / MAX_SEG))
                w = (s1 - s0) / n
                for k in range(n):
                    emit_piece(axis, fixed, s0 + k * w, s0 + (k + 1) * w, z0c, z1c, out_sign, lab, built_skipped)
            elif s1 - s0 >= MIN_SEG:
                emit_piece(axis, fixed, s0, s1, z0c, z1c, out_sign, lab, built_skipped)
            else:
                log("skip sliver %s %s %.0f %.0f..%.0f (under %g cm)" % (lab, axis, fixed, s0, s1, MIN_SEG))
                built_skipped[1] += 1
        return tuple(built_skipped)

    def emit_piece(axis, fixed, s0, s1, z0, z1, out_sign, lab, counts):
        if axis == "y":
            proud = fixed + out_sign * VENEER_PROUD
            inner = fixed + out_sign * -VENEER_IN
            fy0, fy1 = sorted((proud, inner))
            sy0, sy1 = sorted((proud, fixed))  # slot: proud part only, touching the face
            wy0, wy1 = sorted((fixed, fixed + out_sign * -30.0))  # sliver inside the wall
            what = "%s south/north face y %.0f x %.0f..%.0f" % (lab, fixed, s0, s1)
            ok = try_piece(s0, s1, sy0, sy1, z0, z1, s0, s1, fy0, fy1, z0, z1, s0, s1, wy0, wy1, z0, z1,
                           what)
            if ok:
                xforms.append(xform((s0 + s1) / 2, (fy0 + fy1) / 2, (z0 + z1) / 2, 0.0,
                                    abs(s1 - s0) / 100, abs(fy1 - fy0) / 100, abs(z1 - z0) / 100))
                counts[0] += 1
            else:
                counts[1] += 1
        else:
            proud = fixed + out_sign * VENEER_PROUD
            inner = fixed + out_sign * -VENEER_IN
            fx0, fx1 = sorted((proud, inner))
            sx0, sx1 = sorted((proud, fixed))  # slot: proud part only, touching the face
            wx0, wx1 = sorted((fixed, fixed + out_sign * -30.0))  # sliver inside the wall
            what = "%s east/west face x %.0f y %.0f..%.0f" % (lab, fixed, s0, s1)
            ok = try_piece(sx0, sx1, s0, s1, z0, z1, fx0, fx1, s0, s1, z0, z1, wx0, wx1, s0, s1, z0, z1,
                           what)
            if ok:
                xforms.append(xform((fx0 + fx1) / 2, (s0 + s1) / 2, (z0 + z1) / 2, 0.0,
                                    abs(fx1 - fx0) / 100, abs(s1 - s0) / 100, abs(z1 - z0) / 100))
                counts[0] += 1
            else:
                counts[1] += 1

    for c in brick:
        x0, x1, y0, y1, z0, z1 = c["box"]
        lab = c["label"]
        log("re-facing brick box %s x %.0f..%.0f y %.0f..%.0f z %.0f..%.0f (material %s)"
            % (lab, x0, x1, y0, y1, z0, z1, c["mat"]))
        if z1 - z0 < 100.0 or min(x1 - x0, y1 - y0) <= 0.0:
            log("skip %s: degenerate box" % lab)
            n_skip += 1
            continue
        # only faces fully inside the corner zone (never clad past the job area)
        faces = []
        if ZX0 <= x0 and x1 <= ZX1 and ZY0 <= y0 <= ZY1:
            faces.append(("y", y0, x0, x1, -1.0))
        if ZX0 <= x0 and x1 <= ZX1 and ZY0 <= y1 <= ZY1:
            faces.append(("y", y1, x0, x1, 1.0))
        if ZY0 <= y0 and y1 <= ZY1 and ZX0 <= x0 <= ZX1:
            faces.append(("x", x0, y0, y1, -1.0))
        if ZY0 <= y0 and y1 <= ZY1 and ZX0 <= x1 <= ZX1:
            faces.append(("x", x1, y0, y1, 1.0))
        if not faces:
            log("skip %s: no face fully inside the corner zone" % lab)
            n_skip += 1
            continue
        for axis, fixed, a0, a1, sign in faces:
            b, s = emit_face(axis, fixed, a0, a1, z0, z1, sign, lab)
            n_face += b
            n_skip += s

    if xforms:
        ism_actor(P + "veneer", CUBE, brick_mat, xforms)
        log("spawned %sveneer: 1 instanced actor, %d brick veneer pieces" % (P, len(xforms)))
    log("clearance skips so far: %d" % clear.skipped)
    log("DONE: %d veneer pieces on %d brick face(s); %d skipped (see skip lines above)" % (n_face, len(brick), n_skip))


try:
    main()
except Exception as e:  # noqa: BLE001
    L.append("FAILED: %s" % e)
    L.append(traceback.format_exc()[-1800:])
try:
    with open(LOG, "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
