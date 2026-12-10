"""Job 15, city_grid: the streets of the new city, and the removal of the old one.

Ryan (Dec 9): "This whole city is going to be like dubai ... just way better! Think the coolest downtown areas in the
world. ... a virtual city that is going to continually grow as users start using it more. ... we can have some empty
buildings downtown that people start to occupy ... we're going to need to pretty much redo the entire city because the
buildings that are built around are tiny little buildings."

Run in the live editor (no save step: whoever reviews the result saves it):
    py "Scripts/city_grid.py"
Safe to run again: it destroys every gridx_* actor first, then rebuilds. Imports unreal/Scripts/city_plan.py for the
layout (PASEO_*, AVENUES, CROSS_STREETS, COLS, ROWS, G); nothing of the grid is redefined here.

Label prefix gridx_, folder City/Grid. New materials, textures and meshes: /Game/City/Grid (PNG sources in
Content/City/Grid/Source). Log: city_grid.txt next to this script. Terrain: city_grid_terrain.json next to this script.

Removes (every label is logged):
- every actor whose folder is Bay/City (the old towers, and their roof plant, cranes, spires),
- the old road grid: bay_road_* (folder Bay/Ground) and the old lot plinths bay_lot_plinth* (folder Bay/Ground; they
  stood 14 cm proud of the ground on every old lot and would sit inside the new sidewalks),
- the old front street (tower_exterior.py): ext_street, ext_kerb, ext_kerb_far, ext_sidewalk_far, ext_dash0..26
  (ext_dash10 never existed: the crossing gap), ext_zebra0..14. On the FIRST run (no gridx_ actor in the level) every
  one of those that is missing is an error and nothing is touched; on a re-run they are already gone, which is fine.
Never touched: Bay/FarShore, Bay/Shore, Bay/Ground planes (ground_*, plaza_*, lawn*), the tower, the plaza (ext_plaza_*).
Left for job 20: carx_*, lampx_*, treex_* (the log counts how many of their instances stand on the old roads).

Builds (all with a measured, world-aligned look; ~15 instanced actors in total):
- asphalt on every street: Paseo carriageway (two halves around a planted median with granite kerbs, soil, shrubs),
  AVENUES, CROSS_STREETS (incl. the AXIS boulevard). Wet dark asphalt: generated aggregate texture + normal map + a
  macro texture that varies brightness and roughness (puddled, shiny patches), so it reflects the lights.
- lane lines: yellow double centre line, white dashed lane lines, solid white parking edge lines and parking ticks;
  Paseo: parking edge lines and dashed lane lines. Stop bars on every approach to a junction, 17-bar zebra crossings on
  every junction leg, with a sloped dropped-kerb ramp at both ends of every crossing.
- 25 cm granite kerbs (15 cm reveal) and 5 m sidewalks (475 cm pale stone pavers 60 x 30 in running bond + 25 cm
  kerb) on every block side that faces a street, rounded kerb returns (r 5 m) at every block corner, simple drain
  grates in the gutters.
- terrain: 9 line traces per block (corners, edge middles, centre) against the landscape only.
- lot pads: 1 cm on every flat block.
Heights (cm): landscape/ground planes -3800 / -3799.3, lot pad top -3798.8, asphalt top -3798.0, paint top -3797.5,
kerb and sidewalk top -3783.0 (15 cm reveal). No two tops over the same ground are within 0.5 cm of each other.
Dev aid: set GRID_REGEN=1 to regenerate the PNGs (otherwise existing ones are reused).
"""
import json
import math
import os
import random
import struct
import sys
import traceback
import zlib

import unreal

PROJECT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
try:
    _HERE = os.path.abspath(__file__)
except NameError:
    _HERE = os.path.join(PROJECT, "Scripts", "city_grid.py")
HERE = os.path.dirname(_HERE)          # the folder this script lives in (has city_plan.py), not the project's Scripts
sys.path.insert(0, HERE)
import city_plan as CP  # noqa: E402

try:
    import importlib
    importlib.reload(CP)
except Exception:  # noqa: BLE001
    pass

LOG_PATH = os.path.splitext(_HERE)[0] + ".txt"
JSON_PATH = os.path.splitext(_HERE)[0] + "_terrain.json"

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
L = []

P = "gridx_"
FOLDER = "City/Grid"
GAME = "/Game/City/Grid"
MESHD = GAME + "/Meshes"
SRC = os.path.join(PROJECT, "Content", "City", "Grid", "Source")
CUBE, SPHERE = "/Engine/BasicShapes/Cube", "/Engine/BasicShapes/Sphere"
FLIP = True        # triangle winding of generated meshes, same convention as tower_city_bay.py

# ------------------------------------------------------------------ heights (cm)
GZ = -3799.3                     # the old ground planes (Bay/Ground), which stay
PAD_BOT, PAD_TOP = -3799.8, -3798.8      # 1 cm lot pad (0.5 cm over GZ)
ASPH_BOT, ASPH_TOP = -3799.0, -3798.0
PAINT_BOT, PAINT_TOP = -3798.2, -3797.5
REVEAL = 15.0
SW_TOP = ASPH_TOP + REVEAL       # kerb top = sidewalk top = -3783.0
SW_BOT = -3799.0
SOIL_TOP = SW_TOP - 2.0
GRADING_Z = -3700.0              # a block whose ground is above this needs grading

KERB_W = 25.0
SIDEWALK_W = CP.SIDEWALK         # 500
PAVER_W = SIDEWALK_W - KERB_W    # 475
ROAD_HALF = 1000.0               # grid street carriageway half width (30 m - 2 x 5 m sidewalk = 20 m)
LANE = 375.0

# the old front street, tower_exterior.py: STREET_X (-4900, -3330), dashes every 900 from y -12000 (none at -3000)
EXT_REQUIRED = (["ext_street", "ext_kerb", "ext_kerb_far", "ext_sidewalk_far"]
                + [f"ext_dash{i}" for i in range(27) if i != 10] + [f"ext_zebra{i}" for i in range(15)])
EXT_PREFIXES = ("ext_dash", "ext_zebra")
EXT_EXACT = ("ext_street", "ext_kerb", "ext_kerb_far", "ext_sidewalk_far")


# ------------------------------------------------------------------ small helpers
def log(s):
    L.append(s)


def folder_of(a):
    try:
        return str(a.get_folder_path())
    except Exception:  # noqa: BLE001
        return ""


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw), unreal.Vector(sx, sy, sz))


_sds = [None]
made = []


def ism_actor(label, sm, mat_list, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.InstancedStaticMeshComponent,
                                                             blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    for i, m_ in enumerate(mat_list):
        if m_ is not None:
            comp.set_material(i, m_)
    comp.set_editor_property("cast_shadow", shadow)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    made.append(a)
    return a


class Batch:
    """Queues instances by key and turns each queue into one ISM actor."""
    def __init__(self):
        self.q = {}
        self.counts = {}

    def add(self, key, sm, mat, t, shadow=True):
        self.q.setdefault(key, (sm, [mat], [], shadow))[2].append(t)

    def box(self, key, x0, x1, y0, y1, z0, z1, mat):
        x0, x1 = sorted((x0, x1))
        y0, y1 = sorted((y0, y1))
        z0, z1 = sorted((z0, z1))
        if x1 - x0 < 0.01 or y1 - y0 < 0.01:
            return
        self.add(key, CUBE, mat, xform((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, 0.0,
                                       (x1 - x0) / 100, (y1 - y0) / 100, (z1 - z0) / 100))

    def ell(self, key, x, y, z, rx, ry, rz, mat, yaw=0.0):
        self.add(key, SPHERE, mat, xform(x, y, z, yaw, rx / 50, ry / 50, rz / 50))

    def flush(self):
        for key, (sm, mat_list, ts, shadow) in self.q.items():
            ism_actor(key, sm, mat_list, ts, shadow)
            self.counts[key] = len(ts)
        n = sum(len(v[2]) for v in self.q.values())
        k = len(self.q)
        self.q = {}
        return k, n


# ------------------------------------------------------------------ generated meshes
def build_mesh(name, verts, uvs, groups):
    """A static mesh asset in /Game/City/Grid/Meshes. A triangle faces the way (b - a) x (c - a) points."""
    sm = unreal.load_asset(f"{MESHD}/{name}") or tools.create_asset(name, MESHD, unreal.StaticMesh, None)
    d = unreal.StaticMesh.create_static_mesh_description(sm)
    d.reserve_new_vertices(len(verts))
    d.reserve_new_vertex_instances(len(verts))
    d.reserve_new_triangles(sum(len(t) for _, t in groups))
    vi = []
    for (x, y, z), (u, v) in zip(verts, uvs):
        vid = d.create_vertex()
        d.set_vertex_position(vid, unreal.Vector(x, y, z))
        ins = d.create_vertex_instance(vid)
        d.set_vertex_instance_uv(ins, unreal.Vector2D(u, v), 0)
        vi.append(ins)
    for slot, tris in groups:
        pg = d.create_polygon_group()
        d.set_polygon_group_material_slot_name(pg, slot)
        for a, b, c in tris:
            d.create_triangle(pg, [vi[a], vi[c], vi[b]] if FLIP else [vi[a], vi[b], vi[c]])
    sm.build_from_static_mesh_descriptions([d], False, False)
    return sm


class Geo:
    def __init__(self):
        self.v, self.uv, self.g = [], [], {}

    def _add(self, p, uv=(0.0, 0.0)):
        self.v.append(p)
        self.uv.append(uv)
        return len(self.v) - 1

    def quad(self, slot, a, b, c, d):
        i = [self._add(p, t) for p, t in zip((a, b, c, d), ((0, 0), (1, 0), (1, 1), (0, 1)))]
        self.g.setdefault(slot, []).extend([(i[0], i[1], i[2]), (i[0], i[2], i[3])])

    def tri(self, slot, a, b, c):
        i = [self._add(p) for p in (a, b, c)]
        self.g.setdefault(slot, []).append((i[0], i[1], i[2]))

    def build(self, name):
        return build_mesh(name, self.v, self.uv, list(self.g.items()))


def make_meshes():
    """Local origin at the kerb/pad corner, top at z = 0 (placed at SW_TOP)."""
    meshes = {}
    n = 16
    # quarter-disc sidewalk corner (pavers r = PAVER_W) centred on the block corner, quadrant +x +y
    g = Geo()
    r = PAVER_W
    for i in range(n):
        a0, a1 = 0.5 * math.pi * i / n, 0.5 * math.pi * (i + 1) / n
        g.tri("m", (0.0, 0.0, 0.0), (r * math.cos(a0), r * math.sin(a0), 0.0), (r * math.cos(a1), r * math.sin(a1), 0.0))
    meshes["cornerpad"] = g.build("SM_Grid_CornerPad")
    # quarter ring of kerb, radii PAVER_W .. SIDEWALK_W, 15 cm reveal (+1 cm buried)
    g = Geo()
    ri, ro, zb = PAVER_W, SIDEWALK_W, -(REVEAL + 1.0)
    for i in range(n):
        a0, a1 = 0.5 * math.pi * i / n, 0.5 * math.pi * (i + 1) / n
        c0, s0, c1, s1 = math.cos(a0), math.sin(a0), math.cos(a1), math.sin(a1)
        g.quad("m", (ri * c0, ri * s0, 0.0), (ro * c0, ro * s0, 0.0), (ro * c1, ro * s1, 0.0), (ri * c1, ri * s1, 0.0))
        g.quad("m", (ro * c0, ro * s0, zb), (ro * c1, ro * s1, zb), (ro * c1, ro * s1, 0.0), (ro * c0, ro * s0, 0.0))
    meshes["kerbarc"] = g.build("SM_Grid_KerbArc")
    # dropped-kerb ramp: 150 cm long (local +x, away from the kerb), 300 cm wide, falls 15 cm to the asphalt
    g = Geo()
    hw, ln = 150.0, 150.0
    g.quad("m", (0, -hw, 0), (ln, -hw, -REVEAL), (ln, hw, -REVEAL), (0, hw, 0))
    g.quad("m", (0, -hw, 0), (0, -hw, zb), (ln, -hw, zb), (ln, -hw, -REVEAL))
    g.quad("m", (0, hw, 0), (ln, hw, -REVEAL), (ln, hw, zb), (0, hw, zb))
    meshes["ramp"] = g.build("SM_Grid_KerbRamp")
    return meshes


# ------------------------------------------------------------------ PNG / texture generation
def _png(path, w, h, rows):
    raw = b"".join(b"\x00" + bytes(r) for r in rows)

    def chunk(t, d):
        c = struct.pack(">I", len(d)) + t + d
        return c + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    data = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)


def _s(v):
    """linear 0..1 -> sRGB byte"""
    return int(255.0 * max(0.0, min(1.0, v)) ** (1.0 / 2.2) + 0.5)


def _b(v):
    return int(255.0 * max(0.0, min(1.0, v)) + 0.5)


class Noise:
    """Tileable value noise on a size x size grid."""
    def __init__(self, rng, size, cells):
        self.size, self.cells = size, cells
        self.g = [[rng.random() for _ in range(cells)] for _ in range(cells)]

    def at(self, x, y):
        c = self.cells
        fx, fy = x / self.size * c, y / self.size * c
        x0, y0 = int(fx) % c, int(fy) % c
        x1, y1 = (x0 + 1) % c, (y0 + 1) % c
        tx, ty = fx - int(fx), fy - int(fy)
        tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
        g = self.g
        return (g[y0][x0] * (1 - tx) + g[y0][x1] * tx) * (1 - ty) + (g[y1][x0] * (1 - tx) + g[y1][x1] * tx) * ty


def _write_micro(name, S, R, G, B, A, H, normal_k):
    """Colour+roughness PNG (linear values in R,G,B; roughness in A) and a normal map from the height field H."""
    rows, nrows = [], []
    for y in range(S):
        row, nrow = bytearray(), bytearray()
        ym, yp = ((y - 1) % S) * S, ((y + 1) % S) * S
        for x in range(S):
            i = y * S + x
            row += bytes((_s(R[i]), _s(G[i]), _s(B[i]), _b(A[i])))
            dx = H[y * S + (x + 1) % S] - H[y * S + (x - 1) % S]
            dy = H[yp + x] - H[ym + x]
            nx, ny, nz = -dx * normal_k, dy * normal_k, 1.0
            ln = math.sqrt(nx * nx + ny * ny + nz * nz)
            nrow += bytes((_b(nx / ln * 0.5 + 0.5), _b(ny / ln * 0.5 + 0.5), _b(nz / ln * 0.5 + 0.5), 255))
        rows.append(row)
        nrows.append(nrow)
    _png(os.path.join(SRC, f"{name}.png"), S, S, rows)
    _png(os.path.join(SRC, f"{name}_n.png"), S, S, nrows)


def gen_micro(kind, seed, S):
    """Fine surface textures. asphalt: 120 cm tile (0.23 cm/px); pavers: 240 cm tile (4 x 8 pavers of 60 x 30)."""
    if os.path.exists(os.path.join(SRC, f"micro_{kind}_n.png")) and not os.environ.get("GRID_REGEN"):
        return
    rng = random.Random(seed)
    n1, n2, n3 = Noise(rng, S, max(4, S // 32)), Noise(rng, S, S // 8), Noise(rng, S, S // 2)
    N = S * S
    R, G, B, A, H = [0.0] * N, [0.0] * N, [0.0] * N, [0.5] * N, [0.0] * N
    if kind == "asphalt":
        for y in range(S):
            for x in range(S):
                i = y * S + x
                n = n1.at(x, y) * 0.35 + n2.at(x, y) * 0.35 + n3.at(x, y) * 0.3
                g = 0.030 + 0.034 * n               # bitumen with fine grit (linear)
                R[i], G[i], B[i] = g, g, g * 1.05
                A[i] = 0.30 + 0.35 * n3.at(x + 7, y + 3)
                H[i] = n3.at(x, y) * 0.35 + n2.at(x, y) * 0.15
        for _ in range(N // 22):                     # exposed aggregate chips
            cx, cy = rng.randrange(S), rng.randrange(S)
            r = rng.choice((1, 1, 1, 1, 2, 2, 3))
            tone = rng.uniform(0.06, 0.30) * (0.55 if rng.random() < 0.5 else 1.0)
            tint = rng.choice(((1.0, 1.0, 1.02), (1.05, 0.98, 0.94), (0.95, 0.98, 1.05)))
            for dy in range(-r, r + 1):
                for dx in range(-r, r + 1):
                    d2 = dx * dx + dy * dy
                    if d2 <= r * r + 0.5:
                        j = ((cy + dy) % S) * S + (cx + dx) % S
                        k = 1.0 - d2 / (r * r + 1.0)
                        R[j] = R[j] * (1 - k) + tone * tint[0] * k
                        G[j] = G[j] * (1 - k) + tone * tint[1] * k
                        B[j] = B[j] * (1 - k) + tone * tint[2] * k
                        A[j] = A[j] * (1 - k) + 0.62 * k
                        H[j] += 0.8 * k * (0.5 + r * 0.3)
        k_norm = 2.4
    elif kind == "pavers":
        PW, PH = S // 4, S // 8
        tints = [[rng.uniform(0.84, 1.14) for _ in range(4)] for _ in range(8)]
        warm = [[rng.uniform(-0.04, 0.05) for _ in range(4)] for _ in range(8)]
        rgh = [[rng.uniform(0.0, 0.25) for _ in range(4)] for _ in range(8)]
        for y in range(S):
            row = y // PH
            off = (row % 2) * (PW // 2)
            py = y % PH
            for x in range(S):
                i = y * S + x
                xx = (x + off) % S
                col, px = xx // PW, xx % PW
                d = min(px, PW - 1 - px, py, PH - 1 - py)
                n = n2.at(x, y) * 0.5 + n3.at(x, y) * 0.5
                if d < 1:                           # 2 px joint (about 1 cm), dark sand
                    v = 0.07 + 0.05 * n3.at(x + 5, y)
                    R[i], G[i], B[i] = v, v * 0.97, v * 0.9
                    A[i], H[i] = 0.9, -1.2
                else:
                    t = tints[row % 8][col]
                    v = 0.46 * t * (0.88 + 0.24 * n) * (0.94 + 0.12 * rng.random())
                    w = warm[row % 8][col]
                    R[i], G[i], B[i] = v * (1.0 + w), v * (0.985 + w * 0.4), v * (0.95 - w)
                    A[i] = 0.50 + rgh[row % 8][col] + 0.12 * n3.at(x, y + 9)
                    H[i] = min(1.0, d / 3.0) * 0.9 + n3.at(x, y) * 0.25
        k_norm = 1.4
    elif kind == "granite":
        for y in range(S):
            for x in range(S):
                i = y * S + x
                n = n2.at(x, y) * 0.5 + n3.at(x, y) * 0.5
                v = 0.26 * (0.85 + 0.3 * n)
                R[i], G[i], B[i] = v * 1.02, v, v * 0.98
                A[i] = 0.32 + 0.2 * n3.at(x + 3, y + 1)
                H[i] = n3.at(x, y) * 0.25
        for _ in range(N // 14):                      # speckle: black mica, white quartz, pink feldspar
            j = rng.randrange(N)
            c = rng.random()
            if c < 0.4:
                R[j], G[j], B[j] = 0.03, 0.03, 0.035
            elif c < 0.7:
                R[j], G[j], B[j] = 0.62, 0.62, 0.6
            else:
                R[j], G[j], B[j] = 0.40, 0.27, 0.25
            A[j] = 0.2
        k_norm = 0.8
    elif kind == "soil":
        for y in range(S):
            for x in range(S):
                i = y * S + x
                n = n1.at(x, y) * 0.3 + n2.at(x, y) * 0.4 + n3.at(x, y) * 0.3
                k = 0.35 + 1.1 * n
                R[i], G[i], B[i] = 0.052 * k, 0.034 * k, 0.022 * k
                A[i] = 0.88
                H[i] = n3.at(x, y) * 0.7 + n2.at(x, y) * 0.4
        k_norm = 2.0
    else:  # leaf
        for y in range(S):
            for x in range(S):
                i = y * S + x
                n = n2.at(x, y) * 0.4 + n3.at(x, y) * 0.6
                k = 0.45 + 1.2 * n
                R[i], G[i], B[i] = 0.030 * k, 0.085 * k, 0.020 * k
                A[i] = 0.62 + 0.15 * n
                H[i] = n3.at(x, y) * 0.8
        k_norm = 2.0
    _write_micro(f"micro_{kind}", S, R, G, B, A, H, k_norm)


def gen_macro(path, seed=77, S=256):
    """R: brightness patches (0.5 = neutral); G: dryness (0 = wet and shiny, 1 = dry). Tile 1800 cm."""
    if os.path.exists(path) and not os.environ.get("GRID_REGEN"):
        return
    rng = random.Random(seed)
    ns = [Noise(rng, S, c) for c in (4, 8, 16, 32)]
    nw = [Noise(rng, S, c) for c in (6, 12, 24)]
    rows = []
    for y in range(S):
        row = bytearray()
        for x in range(S):
            p = ns[0].at(x, y) * 0.35 + ns[1].at(x, y) * 0.3 + ns[2].at(x, y) * 0.2 + ns[3].at(x, y) * 0.15
            w = nw[0].at(x, y) * 0.5 + nw[1].at(x, y) * 0.3 + nw[2].at(x, y) * 0.2
            t = max(0.0, min(1.0, (w - 0.52) / 0.2))
            dry = t * t * (3 - 2 * t) * 0.9 + 0.08        # mostly wet, with dry patches
            row += bytes((_b(p), _b(dry), 0, 255))
        rows.append(row)
    _png(path, S, S, rows)


def import_tex(png, name, srgb=True, normal=False):
    t = unreal.AssetImportTask()
    t.filename = os.path.join(SRC, png)
    t.destination_path, t.destination_name = GAME, name
    t.automated, t.replace_existing, t.save = True, True, False
    tools.import_asset_tasks([t])
    tex = unreal.load_asset(f"{GAME}/{name}")
    tex.set_editor_property("srgb", srgb and not normal)
    if normal:
        tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
    return tex


# ------------------------------------------------------------------ material graph helpers
_pos = [0]


def node(m, cls, props=None, **ins):
    _pos[0] += 1
    e = mel.create_material_expression(m, cls, -1400 + (_pos[0] % 12) * 130, (_pos[0] // 12) * 130)
    for k, v in (props or {}).items():
        e.set_editor_property(k, v)
    for pin, v in ins.items():
        pn = "" if pin in ("Input", "VectorInput") else pin
        if isinstance(v, (int, float)):
            c = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -1500, _pos[0] * 20)
            c.set_editor_property("r", float(v))
            mel.connect_material_expressions(c, "", e, pn)
        elif isinstance(v, tuple):
            mel.connect_material_expressions(v[0], v[1], e, pn)
        else:
            mel.connect_material_expressions(v, "", e, pn)
    return e


def mask(m, src, ch):
    props = {k: (k == ch) for k in "rgba"}
    return node(m, unreal.MaterialExpressionComponentMask, props, Input=src)


def const3(m, r, g, b):
    e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -1500, _pos[0] * 20)
    e.set_editor_property("constant", unreal.LinearColor(r, g, b, 1.0))
    _pos[0] += 1
    return e


def vparam(m, name, r, g, b):
    e = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -1500, _pos[0] * 20)
    e.set_editor_property("parameter_name", name)
    e.set_editor_property("default_value", unreal.LinearColor(r, g, b, 1.0))
    _pos[0] += 1
    return e


def sparam(m, name, v):
    e = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -1500, _pos[0] * 20)
    e.set_editor_property("parameter_name", name)
    e.set_editor_property("default_value", float(v))
    _pos[0] += 1
    return e


def tparam(m, name, uvs, tex=None, sampler=None):
    e = mel.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -1000, _pos[0] * 20)
    e.set_editor_property("parameter_name", name)
    if sampler is not None:
        e.set_editor_property("sampler_type", sampler)
    if tex is not None:
        e.set_editor_property("texture", tex)
    mel.connect_material_expressions(uvs, "", e, "UVs")
    _pos[0] += 1
    return e


def new_material(name):
    m = unreal.load_asset(f"{GAME}/{name}") or tools.create_asset(name, GAME, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    return m


def new_mic(name, parent, scalars=None, vectors=None, textures=None):
    mi = unreal.load_asset(f"{GAME}/{name}") or tools.create_asset(name, GAME, unreal.MaterialInstanceConstant,
                                                                   unreal.MaterialInstanceConstantFactoryNew())
    mi.set_editor_property("parent", parent)
    for k, v in (scalars or {}).items():
        mel.set_material_instance_scalar_parameter_value(mi, k, v)
    for k, v in (vectors or {}).items():
        mel.set_material_instance_vector_parameter_value(mi, k, unreal.LinearColor(*v, 1.0))
    for k, v in (textures or {}).items():
        mel.set_material_instance_texture_parameter_value(mi, k, v)
    mel.update_material_instance(mi)
    return mi


def world_uv(m):
    """u, v for a surface: planar world x,y on tops, wall-aligned (x or y across, -z down) on vertical faces."""
    wp = node(m, unreal.MaterialExpressionWorldPosition)
    nrm = node(m, unreal.MaterialExpressionVertexNormalWS)
    wx, wy, wz = mask(m, wp, "r"), mask(m, wp, "g"), mask(m, wp, "b")
    ax = node(m, unreal.MaterialExpressionAbs, Input=mask(m, nrm, "r"))
    ay = node(m, unreal.MaterialExpressionAbs, Input=mask(m, nrm, "g"))
    az = node(m, unreal.MaterialExpressionAbs, Input=mask(m, nrm, "b"))
    wall_u = node(m, unreal.MaterialExpressionAdd, A=node(m, unreal.MaterialExpressionMultiply, A=wx, B=ay),
                  B=node(m, unreal.MaterialExpressionMultiply, A=wy, B=ax))
    wall_v = node(m, unreal.MaterialExpressionMultiply, A=wz, B=-1.0)
    top = node(m, unreal.MaterialExpressionSaturate, Input=node(
        m, unreal.MaterialExpressionMultiply, A=node(m, unreal.MaterialExpressionSubtract, A=az, B=0.6), B=8.0))
    u = node(m, unreal.MaterialExpressionLinearInterpolate, A=wall_u, B=wx, Alpha=top)
    v = node(m, unreal.MaterialExpressionLinearInterpolate, A=wall_v, B=wy, Alpha=top)
    return node(m, unreal.MaterialExpressionAppendVector, A=u, B=v)


def build_materials():
    os.makedirs(SRC, exist_ok=True)
    gen_micro("asphalt", 101, 512)
    gen_micro("pavers", 102, 512)
    gen_micro("granite", 103, 256)
    gen_micro("soil", 104, 256)
    gen_micro("leaf", 105, 256)
    gen_macro(os.path.join(SRC, "macro.png"))
    tex = {}
    for kind in ("asphalt", "pavers", "granite", "soil", "leaf"):
        tex[kind] = import_tex(f"micro_{kind}.png", f"T_Grid_{kind.capitalize()}")
        tex[kind + "_n"] = import_tex(f"micro_{kind}_n.png", f"T_Grid_{kind.capitalize()}_N", normal=True)
    tex["macro"] = import_tex("macro.png", "T_Grid_Macro", srgb=False)

    # --- surface master: world-aligned micro texture (colour + roughness in alpha + normal) x a big macro texture that
    # varies brightness and wetness, so nothing visibly repeats and the shiny patches catch the lights
    m = new_material("M_Grid_Surface")
    uv = world_uv(m)
    uv_micro = node(m, unreal.MaterialExpressionDivide, A=uv, B=sparam(m, "TileMicro", 120.0))
    uv_macro = node(m, unreal.MaterialExpressionDivide, A=uv, B=sparam(m, "TileMacro", 1800.0))
    micro = tparam(m, "Micro", uv_micro, tex["asphalt"])
    nrm_t = tparam(m, "Normal", uv_micro, tex["asphalt_n"], unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    macro = tparam(m, "Macro", uv_macro, tex["macro"], unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    ms = sparam(m, "MacroStrength", 0.3)
    bright = node(m, unreal.MaterialExpressionLinearInterpolate,
                  A=node(m, unreal.MaterialExpressionOneMinus, Input=ms),
                  B=node(m, unreal.MaterialExpressionAdd, A=1.0, B=ms), Alpha=(macro, "R"))
    base = node(m, unreal.MaterialExpressionMultiply, A=node(m, unreal.MaterialExpressionMultiply, A=(micro, "RGB"), B=bright),
                B=vparam(m, "Tint", 1, 1, 1))
    mel.connect_material_property(base, "", MP.MP_BASE_COLOR)
    wet = node(m, unreal.MaterialExpressionLinearInterpolate, A=sparam(m, "RoughLo", 0.12), B=sparam(m, "RoughHi", 0.5), Alpha=(macro, "G"))
    grain = node(m, unreal.MaterialExpressionAdd, A=0.6, B=node(m, unreal.MaterialExpressionMultiply, A=(micro, "A"), B=0.8))
    mel.connect_material_property(node(m, unreal.MaterialExpressionSaturate, Input=node(
        m, unreal.MaterialExpressionMultiply, A=wet, B=grain)), "", MP.MP_ROUGHNESS)
    flat = const3(m, 0.0, 0.0, 1.0)
    mel.connect_material_property(node(m, unreal.MaterialExpressionLinearInterpolate, A=flat, B=(nrm_t, "RGB"),
                                       Alpha=sparam(m, "NormalStrength", 1.0)), "", MP.MP_NORMAL)
    mel.recompile_material(m)
    surf = m

    def sm(name, kind, tile, rough_lo, rough_hi, tint=(1, 1, 1), macro_s=0.3, nstr=1.0):
        return new_mic(name, surf, {"TileMicro": tile, "RoughLo": rough_lo, "RoughHi": rough_hi, "MacroStrength": macro_s,
                                    "NormalStrength": nstr},
                       {"Tint": tint}, {"Micro": tex[kind], "Normal": tex[kind + "_n"], "Macro": tex["macro"]})
    mats = {
        "asphalt": sm("MI_Grid_Asphalt", "asphalt", 120.0, 0.10, 0.52, (1.0, 1.0, 1.0), 0.32, 1.0),
        "pavers": sm("MI_Grid_Pavers", "pavers", 240.0, 0.34, 0.62, (1.0, 1.0, 1.0), 0.14, 0.8),
        "granite": sm("MI_Grid_Granite", "granite", 160.0, 0.30, 0.45, (1.1, 1.1, 1.12), 0.1, 0.5),
        "pad": sm("MI_Grid_LotPad", "asphalt", 120.0, 0.55, 0.75, (3.0, 3.0, 2.9), 0.2, 0.6),
        "soil": sm("MI_Grid_Soil", "soil", 100.0, 0.8, 0.95, (1, 1, 1), 0.25, 1.0),
        "leaf": sm("MI_Grid_Shrub", "leaf", 60.0, 0.55, 0.75, (1, 1, 1), 0.35, 1.0),
    }

    # --- paint master: white / yellow road paint, slightly worn by the macro texture, a little glossy
    m = new_material("M_Grid_Paint")
    uvp = node(m, unreal.MaterialExpressionDivide, A=world_uv(m), B=sparam(m, "TileMacro", 1800.0))
    mac = tparam(m, "Macro", uvp, tex["macro"], unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    wear = node(m, unreal.MaterialExpressionLinearInterpolate, A=0.62, B=1.0, Alpha=(mac, "R"))
    mel.connect_material_property(node(m, unreal.MaterialExpressionMultiply, A=wear, B=vparam(m, "Tint", 0.95, 0.95, 0.92)),
                                  "", MP.MP_BASE_COLOR)
    mel.connect_material_property(node(m, unreal.MaterialExpressionLinearInterpolate, A=0.32, B=0.6, Alpha=(mac, "G")),
                                  "", MP.MP_ROUGHNESS)
    mel.recompile_material(m)
    mats["white"] = new_mic("MI_Grid_PaintWhite", m, {}, {"Tint": (0.95, 0.95, 0.92)}, {"Macro": tex["macro"]})
    mats["yellow"] = new_mic("MI_Grid_PaintYellow", m, {}, {"Tint": (0.9, 0.62, 0.06)}, {"Macro": tex["macro"]})

    # --- drain grate: dark cast iron
    m = new_material("M_Grid_Drain")
    mel.connect_material_property(const3(m, 0.02, 0.02, 0.022), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(node(m, unreal.MaterialExpressionConstant, {"r": 0.45}), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(node(m, unreal.MaterialExpressionConstant, {"r": 0.9}), "", MP.MP_METALLIC)
    mel.recompile_material(m)
    mats["drain"] = m
    return mats


# ------------------------------------------------------------------ removals
def _instances_in_rects(a, rects):
    """(total instances, instances inside any of the rects) of an actor."""
    try:
        comp = a.get_component_by_class(unreal.InstancedStaticMeshComponent)
    except Exception:  # noqa: BLE001
        comp = None
    pts = []
    if comp is not None:
        for i in range(comp.get_instance_count()):
            t = comp.get_instance_transform(i, True)
            pts.append((t.translation.x, t.translation.y))
    else:
        loc = a.get_actor_location()
        pts.append((loc.x, loc.y))
    on = sum(1 for (x, y) in pts if any(r[0] <= x <= r[1] and r[2] <= y <= r[3] for r in rects))
    return len(pts), on


def removals():
    acts = list(ea.get_all_level_actors())
    labels = {a.get_actor_label(): a for a in acts}
    first_run = not any(lb.startswith(P) for lb in labels)
    missing = [lb for lb in EXT_REQUIRED if lb not in labels]
    if first_run and missing:
        raise RuntimeError(f"first run, but these old street pieces from tower_exterior.py are missing "
                           f"({len(missing)}): {', '.join(missing)}. Nothing was changed.")
    log(f"first run: {first_run}; old front street pieces missing: {missing if missing else 'none'}")

    old_roads = [a for lb, a in labels.items() if lb.startswith("bay_road_")]
    rects = []
    for a in old_roads:
        o, e = a.get_actor_bounds(False)
        rects.append((o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y))
    for pre in ("carx_", "lampx_", "treex_"):
        mine = [a for lb, a in labels.items() if lb.startswith(pre)]
        if not rects:
            log(f"{pre}: {len(mine)} actors; old roads already removed on an earlier run, on-road count not available")
            continue
        tot = on = 0
        for a in mine:
            t, o_ = _instances_in_rects(a, rects)
            tot += t
            on += o_
        log(f"{pre}: {len(mine)} actors, {tot} instances, {on} stand on the old road grid ({len(rects)} road pieces)")

    doomed = []
    for a in acts:
        lb = a.get_actor_label()
        f = folder_of(a)
        if lb.startswith(P):
            doomed.append((lb, a, "own"))
        elif f == "Bay/City" or f.startswith("Bay/City/"):
            doomed.append((lb, a, "Bay/City"))
        elif lb.startswith("bay_road_"):
            doomed.append((lb, a, "old road"))
        elif lb.startswith("bay_lot_plinth"):
            doomed.append((lb, a, "old lot plinth"))
        elif lb in EXT_EXACT or any(lb.startswith(p) for p in EXT_PREFIXES):
            doomed.append((lb, a, "old front street"))
    kinds = {}
    for lb, a, why in doomed:
        kinds[why] = kinds.get(why, 0) + 1
        if why != "own":
            log(f"removed [{why}] {lb}")
        ea.destroy_actor(a)
    log("removals: " + ", ".join(f"{k} {v}" for k, v in sorted(kinds.items())) + f" (total {len(doomed)})")
    # a marker so that a run that fails half way is still a "re-run" afterwards
    mk = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    mk.set_actor_label(P + "marker")
    mk.set_folder_path(FOLDER)


# ------------------------------------------------------------------ terrain
def _hit_of(r):
    """The HitResult inside a trace result (a HitResult, or a tuple holding one)."""
    if isinstance(r, unreal.HitResult):
        return r
    if isinstance(r, (tuple, list)):
        for x in r:
            h = _hit_of(x)
            if h is not None:
                return h
    return None


_shape_logged = [False]


def terrain():
    """Max landscape z at the corners, edge middles and centre of every block, from line traces. Returns a dict.
    Trace: line_trace_single, trace_complex True, from z 60000 down to -20000. A hit counts when its actor is a
    LandscapeProxy; if something else is hit first (an old building), the trace restarts just below that hit."""
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    cache = {}

    def ground_z(x, y):
        key = (round(x), round(y))
        if key in cache:
            return cache[key]
        z0, res = 60000.0, None
        for _ in range(16):
            r = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, z0), unreal.Vector(x, y, -20000.0),
                                                       unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [],
                                                       unreal.DrawDebugTrace.NONE, True)
            if not _shape_logged[0]:
                _shape_logged[0] = True
                log(f"first trace raw result: type {type(r).__name__}; {str(r)[:300]}")
            h = _hit_of(r)
            if h is None:
                break
            t = h.to_tuple()
            if not t[0]:
                break
            act, pt = t[9], t[5]
            if isinstance(act, unreal.LandscapeProxy):
                res = pt.z
                break
            z0 = pt.z - 1.0
        cache[key] = res
        return res

    out = {}
    unmeasured = 0
    for name in CP.blocks():
        x0, x1, y0, y1 = CP.block(name)
        xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
        pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (xm, ym), (xm, y0), (xm, y1), (x0, ym), (x1, ym)]
        zs = [ground_z(x, y) for x, y in pts]
        got = [z for z in zs if z is not None]
        mx = max(got) if got else None
        if mx is None:
            unmeasured += 1
        out[name] = {"zone": CP.ZONE.get(name), "hits": len(got), "samples": [None if z is None else round(z, 1) for z in zs],
                     "max_z": None if mx is None else round(mx, 1),
                     "needs_grading": False if mx is None else mx > GRADING_Z,
                     "measured": mx is not None}
    log(f"terrain: {len(out)} blocks, {len(cache)} traces, {unmeasured} blocks with no landscape hit "
        f"(needs_grading false, measured false); hits per block: " + ", ".join(f"{k}={v['hits']}/9" for k, v in out.items()))
    return out


# ------------------------------------------------------------------ the build
def lines_along(b, key, mat, axis, c, a0, a1, w, dashed=False, dash=300.0, gap=600.0):
    """A line (solid or dashed) of width w centred at c across, from a0 to a1 along `axis` ('y' = running along y)."""
    segs = []
    if dashed:
        s = a0
        while s + dash <= a1:
            segs.append((s, s + dash))
            s += dash + gap
    else:
        segs.append((a0, a1))
    for s0, s1 in segs:
        if axis == "y":
            b.box(key, c - w / 2, c + w / 2, s0, s1, PAINT_BOT, PAINT_TOP, mat)
        else:
            b.box(key, s0, s1, c - w / 2, c + w / 2, PAINT_BOT, PAINT_TOP, mat)
    return len(segs)


def street_marks(b, mats, axis, c, a0, a1, tick_ends=1500.0):
    """Markings of one grid street segment: centre = c (the street's centre line across), usable length a0..a1."""
    W, Y = mats["white"], mats["yellow"]
    lines_along(b, "paint_yellow", Y, axis, c - 20, a0, a1, 12.0)
    lines_along(b, "paint_yellow", Y, axis, c + 20, a0, a1, 12.0)
    for s in (-1, 1):
        lines_along(b, "paint_white", W, axis, c + s * LANE, a0, a1, 12.0, dashed=True)
        lines_along(b, "paint_white", W, axis, c + s * 2 * LANE, a0, a1, 15.0)
        t = a0 + tick_ends - 300.0
        while t + 12 <= a1 - tick_ends + 300.0:           # parking bay ticks across the 250 cm parking lane
            lo, hi = sorted((c + s * (2 * LANE + 8.0), c + s * ROAD_HALF))
            if axis == "y":
                b.box("paint_white", lo, hi, t, t + 12.0, PAINT_BOT, PAINT_TOP, W)
            else:
                b.box("paint_white", t, t + 12.0, lo, hi, PAINT_BOT, PAINT_TOP, W)
            t += 600.0


def build(mats, meshes, terr):
    avs = sorted(CP.AVENUES, key=lambda r: r[0])
    crs = sorted(CP.CROSS_STREETS, key=lambda r: r[2])
    B = Batch()
    A_, W_, Y_ = mats["asphalt"], mats["white"], mats["yellow"]
    PV, GR = mats["pavers"], mats["granite"]
    nxing = nramp = ndrain = 0

    # ---------- asphalt (no two slabs overlap: cross streets whole, avenues between them)
    n_asph = 0
    for (x0, x1, y0, y1) in crs:
        B.box("asphalt", x0, x1, y0, y1, ASPH_BOT, ASPH_TOP, A_)
        n_asph += 1
    gaps = [(crs[j][3], crs[j + 1][2]) for j in range(len(crs) - 1)]
    for (ax0, ax1, ay0, ay1) in avs:
        for g0, g1 in gaps:
            B.box("asphalt", ax0, ax1, g0, g1, ASPH_BOT, ASPH_TOP, A_)
            n_asph += 1

    # ---------- Paseo carriageway: two halves around a planted median
    px0, px1, py0, py1 = CP.PASEO_ROAD
    m0, m1 = CP.PASEO_MEDIAN
    B.box("asphalt", px0 + KERB_W, m0, py0, py1, ASPH_BOT, ASPH_TOP, A_)
    B.box("asphalt", m1, px1 - KERB_W, py0, py1, ASPH_BOT, ASPH_TOP, A_)
    n_asph += 2
    for (k0, k1) in ((px0, px0 + KERB_W), (px1 - KERB_W, px1), (m0, m0 + KERB_W), (m1 - KERB_W, m1)):
        B.box("kerb", k0, k1, py0, py1, SW_BOT, SW_TOP, GR)
    B.box("soil", m0 + KERB_W, m1 - KERB_W, py0, py1, SW_BOT, SOIL_TOP, mats["soil"])
    rng = random.Random(CP.seed("PASEO"))
    y = py0 + 60.0
    nshrub = 0
    mc = (m0 + m1) / 2
    while y < py1 - 60.0:                                   # low clipped shrubs along the median
        r = rng.uniform(48.0, 62.0)
        B.ell("shrub", mc + rng.uniform(-14, 14), y, SOIL_TOP + 8.0, r, r * rng.uniform(0.9, 1.1), rng.uniform(34.0, 46.0),
              mats["leaf"], rng.uniform(0, 360))
        nshrub += 1
        y += rng.uniform(120.0, 150.0)
    # Paseo markings: parking edge lines (solid), lane lines (dashed), parking ticks, drains
    lane_lo, lane_hi = py0 + 600.0, py1 - 600.0
    for (kx, s, med) in ((px0 + KERB_W, 1, m0), (px1 - KERB_W, -1, m1)):
        edge = kx + s * 250.0
        lines_along(B, "paint_white", W_, "y", edge, lane_lo, lane_hi, 15.0)
        lines_along(B, "paint_white", W_, "y", edge + s * 325.0, lane_lo, lane_hi, 12.0, dashed=True)
        t = lane_lo
        while t + 12 <= lane_hi:
            lo, hi = sorted((kx, edge - s * 8.0))
            B.box("paint_white", lo, hi, t, t + 12.0, PAINT_BOT, PAINT_TOP, W_)
            t += 600.0
        t = py0 + 2000.0
        while t < py1 - 1000.0:
            lo = kx + s * 30.0 if s > 0 else kx - 30.0 - 60.0
            B.box("drain", min(lo, lo + 60.0), max(lo, lo + 60.0), t, t + 90.0, ASPH_TOP - 0.5, ASPH_TOP + 1.0, mats["drain"])
            ndrain += 1
            t += 4000.0

    # ---------- block sidewalks, kerbs, corners, drains, lot pads
    colA_east = CP.COLS["A"][1]
    npads = nstrip = ncorner = 0
    for name in CP.blocks():
        x0, x1, y0, y1 = CP.block(name)
        col = name.split("-")[0]
        sides = {
            "N": ((x0, x1, y1, y1 + PAVER_W), (x0, x1, y1 + PAVER_W, y1 + SIDEWALK_W)),
            "S": ((x0, x1, y0 - PAVER_W, y0), (x0, x1, y0 - SIDEWALK_W, y0 - PAVER_W)),
            "E": ((x1, x1 + PAVER_W, y0, y1), (x1 + PAVER_W, x1 + SIDEWALK_W, y0, y1)),
            "W": ((x0 - PAVER_W, x0, y0, y1), (x0 - SIDEWALK_W, x0 - PAVER_W, y0, y1)),
        }
        for side, (pv, kb) in sides.items():
            if side == "E" and col == "A":
                continue                                    # faces the Paseo promenade (job 19)
            B.box("pavers", pv[0], pv[1], pv[2], pv[3], SW_BOT, SW_TOP, PV)
            B.box("kerb", kb[0], kb[1], kb[2], kb[3], SW_BOT, SW_TOP, GR)
            nstrip += 1
            # two drain grates in the gutter at 1/4 and 3/4 of the side
            for f in (0.25, 0.75):
                if side in ("N", "S"):
                    cx = x0 + (x1 - x0) * f
                    yy = y1 + SIDEWALK_W + 20.0 if side == "N" else y0 - SIDEWALK_W - 80.0
                    B.box("drain", cx - 45, cx + 45, yy, yy + 60.0, ASPH_TOP - 0.5, ASPH_TOP + 1.0, mats["drain"])
                else:
                    cy = y0 + (y1 - y0) * f
                    xx = x1 + SIDEWALK_W + 20.0 if side == "E" else x0 - SIDEWALK_W - 80.0
                    B.box("drain", xx, xx + 60.0, cy - 45, cy + 45, ASPH_TOP - 0.5, ASPH_TOP + 1.0, mats["drain"])
                ndrain += 1
        # kerb returns at the four block corners: quadrant (+x,+y) is yaw 0, (-x,+y) 90, (-x,-y) 180, (+x,-y) 270
        for (cx, cy, yaw, is_east) in ((x1, y1, 0.0, True), (x0, y1, 90.0, False), (x0, y0, 180.0, False), (x1, y0, 270.0, True)):
            if is_east and col == "A":
                continue
            B.add("cornerpad", meshes["cornerpad"], PV, xform(cx, cy, SW_TOP, yaw))
            B.add("kerbarc", meshes["kerbarc"], GR, xform(cx, cy, SW_TOP, yaw))
            ncorner += 1
        z = terr[name]
        if not z["needs_grading"]:
            B.box("lotpad", x0, x1, y0, y1, PAD_BOT, PAD_TOP, mats["pad"])
            npads += 1

    # ---------- markings along the street segments
    # avenues: between consecutive cross streets
    for (ax0, ax1, ay0, ay1) in avs:
        cx = (ax0 + ax1) / 2
        for g0, g1 in gaps:
            street_marks(B, mats, "y", cx, g0 + 700.0, g1 - 700.0)
    # cross streets: between consecutive avenues, and from the last avenue to the promenade
    for (x0, x1, cy0, cy1) in crs:
        cy = (cy0 + cy1) / 2
        xs = []
        for i in range(len(avs) - 1):
            xs.append((avs[i][1], avs[i + 1][0]))
        xs.append((avs[-1][1], x1))
        for k, (s0, s1) in enumerate(xs):
            end = 300.0 if k == len(xs) - 1 else 700.0
            street_marks(B, mats, "x", cy, s0 + 700.0, s1 - end)

    # ---------- junctions: stop bars, zebra crossings with dropped-kerb ramps
    for i, (ax0, ax1, ay0, ay1) in enumerate(avs):
        for j, (cx0, cx1, cy0, cy1) in enumerate(crs):
            cx, cy = (ax0 + ax1) / 2, (cy0 + cy1) / 2
            legs = []
            if ax0 > cx0 + 1:
                legs.append("W")
            if ax1 < cx1 - 1:
                legs.append("E")
            if cy0 > ay0 + 1:
                legs.append("S")
            if cy1 < ay1 - 1:
                legs.append("N")
            for side in legs:
                def R(a0, a1, l0, l1, side=side):
                    if side == "W":
                        return (ax0 - a1, ax0 - a0, cy + l0, cy + l1)
                    if side == "E":
                        return (ax1 + a0, ax1 + a1, cy + l0, cy + l1)
                    if side == "S":
                        return (cx + l0, cx + l1, cy0 - a1, cy0 - a0)
                    return (cx + l0, cx + l1, cy1 + a0, cy1 + a1)
                sgn = {"W": -1, "E": 1, "S": 1, "N": -1}[side]
                for k in range(17):                         # zebra: 17 bars 50 wide, 100 pitch, 400 long
                    l0 = -825.0 + 100.0 * k
                    r = R(100.0, 500.0, l0, l0 + 50.0)
                    B.box("paint_white", r[0], r[1], r[2], r[3], PAINT_BOT, PAINT_TOP, W_)
                lo, hi = (30.0, 735.0) if sgn > 0 else (-735.0, -30.0)
                r = R(620.0, 660.0, lo, hi)                 # stop bar across the approaching lanes
                B.box("paint_white", r[0], r[1], r[2], r[3], PAINT_BOT, PAINT_TOP, W_)
                nxing += 1
                # ramps at both ends of the crossing (road is on the +x side of the ramp's local x)
                if side in ("W", "E"):
                    px = ax0 - 300.0 if side == "W" else ax1 + 300.0
                    B.add("kerbramp", meshes["ramp"], PV, xform(px, cy - ROAD_HALF, SW_TOP, 90.0))
                    B.add("kerbramp", meshes["ramp"], PV, xform(px, cy + ROAD_HALF, SW_TOP, 270.0))
                else:
                    py = cy0 - 300.0 if side == "S" else cy1 + 300.0
                    B.add("kerbramp", meshes["ramp"], PV, xform(cx - ROAD_HALF, py, SW_TOP, 0.0))
                    B.add("kerbramp", meshes["ramp"], PV, xform(cx + ROAD_HALF, py, SW_TOP, 180.0))
                nramp += 2

    k, n = B.flush()
    log(f"built: {k} instanced actors, {n} instances: " + ", ".join(f"{a}={c}" for a, c in sorted(B.counts.items())))
    log(f"asphalt slabs {n_asph}, shrubs {nshrub}, sidewalk strips {nstrip}, kerb returns {ncorner}, zebra legs {nxing}, "
        f"ramps {nramp}, drains {ndrain}, lot pads {npads}")


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    removals()
    terr = terrain()
    with open(JSON_PATH, "w", encoding="utf-8") as f:
        json.dump({"threshold_z": GRADING_Z, "ground_z": CP.G, "method": "line_trace_multi, landscape actors only, "
                   "9 points per block (corners, edge middles, centre)",
                   "needs_grading": [k for k, v in terr.items() if v["needs_grading"]], "blocks": terr}, f, indent=1)
    log("terrain json: " + JSON_PATH + "; needs_grading: " + ", ".join(k for k, v in terr.items() if v["needs_grading"]))
    mats = build_materials()
    meshes = make_meshes()
    build(mats, meshes, terr)
    log(f"made {len(made)} actors")


try:
    run()
except Exception as e:   # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
unreal.log("MCPGRID " + " | ".join(L))
try:
    with open(LOG_PATH, "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
