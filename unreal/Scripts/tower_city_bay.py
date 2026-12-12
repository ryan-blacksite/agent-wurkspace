"""A city and an ocean bay around the tower, for the view out of Ryan's office (floor 10, the +x/+y corner).

Ryan: "I want to be able to see the ocean out of my office window."

Run in the live editor (no save step here: whoever reviews the result saves it):
    py "Scripts/tower_city_bay.py"
Safe to re-run: it destroys every bay_* actor first, then rebuilds. It also destroys the old cartoon background towers
(ext_tower0..6 and their ext_towerN_crown caps, folder Exterior/City) that this replaces. It touches nothing else (no
tower, plaza, street, palms, interiors, sun, sky or landscape).

Layout (Unreal cm, z up; ground / plaza / the landscape top are all z -3800, so the water sits 20 cm above them):
- The bay is every water plane (Bay/Water): A = x >= 6500, y >= -9000 and B = -2500 <= x <= 6500, y >= 6500, running 4 km
  out. The level's own landscape is a ring of hills that starts about 450 m out; it is covered by the coast below.
- Coast (Bay/Coast): one generated terrain mesh (/Game/Bay/Meshes/SM_Bay_CoastTerrain) that follows the landscape's real
  shoreline, adds wooded foothills and taller hazy ridges behind them, and carries a few instanced houses. Unlit: its
  material bakes the level sun and the aerial haze, and it casts no shadow.
- Shore (Bay/Shore): a raised boardwalk deck with a railing and stairs down to the land, a stone sea wall, a promenade
  with palms, a bayfront lawn, two piers with moored boats, a rock beach strip, a far-shore peninsula with a skyline.
- City (Bay/City): ~70 lots on a 48 m grid west and south of the tower with podium + tower + setback + roof plant, all on
  one world-aligned facade material (curtain wall / dark glass / concrete / stone / brick) with per-building tint.
  The street-side (-x) view from the street is kept clear: nothing stands between x -9800 and the street.
- Textures are generated here as PNGs into Content/Bay/Source and imported to /Game/Bay/Textures; materials in /Game/Bay;
  generated meshes in /Game/Bay/Meshes.
- Dev aids (environment variables, both unset for a normal run): BAY_ONLY="Coast,Boats" rebuilds only those stages;
  BAY_MATS="M_Bay_Water,M_Bay_Coast" rebuilds only those materials / textures and keeps the rest (4 minutes -> seconds).
"""
import math
import os
import random
import struct
import sys
import zlib

import unreal

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
L = []
touched = []
P = "bay_"
FOLDER = "Bay"
CUBE, CYL, PLANE, SPHERE = ("/Engine/BasicShapes/Cube", "/Engine/BasicShapes/Cylinder", "/Engine/BasicShapes/Plane",
                            "/Engine/BasicShapes/Sphere")
CONE = "/Engine/BasicShapes/Cone"
GAME = "/Game/Bay"
MATS = GAME
TEXD = GAME + "/Textures"
PROJECT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
SRC = os.path.join(PROJECT, "Content", "Bay", "Source")

G = -3800.0            # plaza / landscape level
GZ = -3799.3           # my ground planes (0.7 cm over the landscape, under the existing plaza pavers at -3798.5)
WZ = -3750.0            # water surface (8 cm above the far-shore slabs' coast, 28 cm over the ground; swallows the landscape's -3779 flats)
DECK = -3700.0         # boardwalk top
BASE = -4400.0         # bottom of every building (buried)
FAR = 400000.0         # how far out the water runs

def _sun_dir():
    """Unit vector towards the level's sun (read, never changed), for the baked shading of the unlit coast."""
    try:
        for a in ea.get_all_level_actors():
            if a.get_class().get_name() == "DirectionalLight":
                f = unreal.MathLibrary.conv_rotator_to_vector(a.get_actor_rotation())
                return (-f.x, -f.y, -f.z)
    except Exception:  # noqa: BLE001
        pass
    return (0.919, -0.335, 0.208)


SUN = _sun_dir()

# ------------------------------------------------------------------ actor helpers
def tag(a, label, folder):
    a.set_actor_label(P + label)
    a.set_folder_path(f"{FOLDER}/{folder}")
    a.tags = []
    try:
        a.static_mesh_component.set_mobility(unreal.ComponentMobility.STATIC)
    except Exception:  # noqa: BLE001
        pass
    touched.append(a)
    return a


def _spawn(path, x, y, z, sx, sy, sz, mat, yaw=0.0):
    a = ea.spawn_actor_from_object(unreal.load_asset(path), unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_scale3d(unreal.Vector(sx, sy, sz))
    a.static_mesh_component.set_material(0, mat)
    return a


def box(label, x0, x1, y0, y1, z0, z1, mat, folder, yaw=0.0):
    x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
    return tag(_spawn(CUBE, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, (x1 - x0) / 100, (y1 - y0) / 100, (z1 - z0) / 100, mat, yaw),
               label, folder)


def cyl(label, x, y, z0, z1, r, mat, folder):
    return tag(_spawn(CYL, x, y, (z0 + z1) / 2, r / 50, r / 50, (z1 - z0) / 100, mat), label, folder)


def ellipsoid(label, x, y, z, rx, ry, rz, mat, folder, yaw=0.0):
    return tag(_spawn(SPHERE, x, y, z, rx / 50, ry / 50, rz / 50, mat, yaw), label, folder)


def rect(label, x0, x1, y0, y1, z, mat, folder):
    """A horizontal plane facing up."""
    x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1))
    return tag(_spawn(PLANE, (x0 + x1) / 2, (y0 + y1) / 2, z, (x1 - x0) / 100, (y1 - y0) / 100, 1.0, mat), label, folder)


def mesh(path, label, x, y, z, yaw, folder, scale=1.0):
    a = ea.spawn_actor_from_object(unreal.load_asset(path), unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_scale3d(unreal.Vector(scale, scale, scale))
    return tag(a, label, folder)


# ------------------------------------------------------------------ generated meshes and instancing
MESHD = GAME + "/Meshes"
FLIP = True             # triangle winding of the generated meshes (set once, by looking at the result)


def build_mesh(name, verts, uvs, groups, mat_list=None):
    """A static mesh asset in /Game/Bay/Meshes from raw data. verts [(x, y, z)], uvs [(u, v)] per vertex,
    groups [(slot name, [(a, b, c), ...])]. Shared vertices shade smooth; duplicate them for a hard edge. A triangle
    faces the way (b - a) x (c - a) points.
    Materials are set on the component that uses it (mesh_actor / ism_actor). After the build the mesh gets one
    stand-in slot per section via add_material, so Map Check sees as many slots as overrides. Do NOT set
    `static_materials` on the asset before this build: doing so on the already-built terrain crashed the editor
    ("FRenderResource was deleted without being released", inside build_from_static_mesh_descriptions). mat_list is
    accepted and ignored."""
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
    # one material slot per section/group (stand-in material: the components carry the real ones as
    # overrides). Without slots Map Check warns 'More overridden materials' on every actor using the mesh.
    _gc = d.get_polygon_group_count() if hasattr(d, "get_polygon_group_count") else 0
    for _ in range(max(sm.get_num_sections(0), _gc) - len(sm.static_materials)):
        sm.add_material(unreal.load_asset("/Engine/EngineMaterials/DefaultMaterial"))
    return sm


class Geo:
    """Collects triangles for build_mesh. Every face gets its own vertices unless `smooth` rings are used."""
    def __init__(self):
        self.v, self.uv, self.g = [], [], {}

    def _add(self, p, uv=(0.0, 0.0)):
        self.v.append(p); self.uv.append(uv)
        return len(self.v) - 1

    def quad(self, slot, a, b, c, d, uvs=((0, 0), (1, 0), (1, 1), (0, 1))):
        i = [self._add(p, t) for p, t in zip((a, b, c, d), uvs)]
        self.g.setdefault(slot, []).extend([(i[0], i[1], i[2]), (i[0], i[2], i[3])])

    def tri(self, slot, a, b, c):
        i = [self._add(p) for p in (a, b, c)]
        self.g.setdefault(slot, []).append((i[0], i[1], i[2]))

    def box(self, slot, x0, x1, y0, y1, z0, z1):
        p = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            self.quad(slot, *(p[q] for q in f))

    def rings(self, slot, rings, cap0=True, cap1=True):
        """Skin a list of closed rings (each a list of points, same count, counter-clockwise seen from the far end).
        Smooth around each ring and along the skin."""
        n = len(rings[0])
        idx = [[self._add(p, (j / n, i / max(1, len(rings) - 1))) for j, p in enumerate(r)] for i, r in enumerate(rings)]
        t = self.g.setdefault(slot, [])
        for i in range(len(rings) - 1):
            for j in range(n):
                a, b, c, d = idx[i][j], idx[i][(j + 1) % n], idx[i + 1][(j + 1) % n], idx[i + 1][j]
                t.extend([(a, b, c), (a, c, d)])
        for on, r, rev in ((cap0, rings[0], True), (cap1, rings[-1], False)):
            if on:
                cx, cy, cz = (sum(p[q] for p in r) / n for q in range(3))
                ci = self._add((cx, cy, cz))
                ri = [self._add(p) for p in r]
                for j in range(n):
                    t.append((ci, ri[(j + 1) % n], ri[j]) if rev else (ci, ri[j], ri[(j + 1) % n]))

    def build(self, name, mats_by_slot):
        return build_mesh(name, self.v, self.uv, list(self.g.items()), [mats_by_slot[k] for k in self.g])


def circle(cx, cy, z, r, n, ry=None):
    ry = r if ry is None else ry
    return [(cx + r * math.cos(2 * math.pi * j / n), cy + ry * math.sin(2 * math.pi * j / n), z) for j in range(n)]


def mesh_actor(sm, label, folder, mat_list, x=0.0, y=0.0, z=0.0, yaw=0.0, shadow=True):
    a = ea.spawn_actor_from_object(sm, unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    for i, m_ in enumerate(mat_list):
        a.static_mesh_component.set_material(i, m_)
    a.static_mesh_component.set_editor_property("cast_shadow", shadow)
    return tag(a, label, folder)


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw), unreal.Vector(sx, sy, sz))


_sds = [None]


def ism_actor(label, folder, sm, mat_list, transforms, shadow=True):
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts the attach
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(f"{FOLDER}/{folder}")
    touched.append(a)
    return a


class Batch:
    """Queues instances by (mesh, material) and turns each queue into one ISM actor."""
    def __init__(self, folder, prefix):
        self.folder, self.prefix, self.q = folder, prefix, {}

    def add(self, key, sm, mat_list, t, shadow=True):
        self.q.setdefault(key, (sm, mat_list, [], shadow))[2].append(t)

    def cyl(self, key, x, y, z0, z1, r, mat):
        self.add(key, CYL, [mat], xform(x, y, (z0 + z1) / 2, 0.0, r / 50, r / 50, (z1 - z0) / 100))

    def box(self, key, x0, x1, y0, y1, z0, z1, mat, yaw=0.0):
        self.add(key, CUBE, [mat], xform((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, yaw, abs(x1 - x0) / 100, abs(y1 - y0) / 100, abs(z1 - z0) / 100))

    def ell(self, key, x, y, z, rx, ry, rz, mat, yaw=0.0):
        self.add(key, SPHERE, [mat], xform(x, y, z, yaw, rx / 50, ry / 50, rz / 50))

    def flush(self):
        n = 0
        for key, (sm, mat_list, ts, shadow) in self.q.items():
            ism_actor(f"{self.prefix}_{key}", self.folder, sm, mat_list, ts, shadow)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        return k, n


def _h2(ix, iy, seed):
    n = (ix * 374761393 + iy * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


def vnoise(x, y, seed=0):
    ix, iy = math.floor(x), math.floor(y)
    tx, ty = x - ix, y - iy
    tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
    return ((_h2(ix, iy, seed) * (1 - tx) + _h2(ix + 1, iy, seed) * tx) * (1 - ty)
            + (_h2(ix, iy + 1, seed) * (1 - tx) + _h2(ix + 1, iy + 1, seed) * tx) * ty)


def fbm(x, y, octaves, seed, ridged=False):
    """0..1 fractal value noise; each octave is rotated so the lattice never lines up. ridged=True gives sharp crests."""
    tot, amp, norm = 0.0, 1.0, 0.0
    for i in range(octaves):
        n = vnoise(x, y, seed + i * 17)
        if ridged:
            n = 1.0 - abs(2.0 * n - 1.0)
            n *= n
        tot += n * amp
        norm += amp
        amp *= 0.5
        x, y = (x * 0.8 - y * 0.6) * 2.03 + 11.3, (x * 0.6 + y * 0.8) * 2.03 + 4.7
    return tot / norm


def sstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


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
    return int(255.0 * max(0.0, min(1.0, v)) ** (1.0 / 2.2) + 0.5)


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


def gen_facade(path, kind, seed):
    """512 x 1024 = 4 panes across x 4 floors (600 x 1600 cm). RGB colour, alpha 255 = frame / solid wall, 0 = glass."""
    if os.path.exists(path) and not os.environ.get("BAY_REGEN"):
        return
    rng = random.Random(seed)
    W, H = 512, 1024
    nz = Noise(rng, 512, 32)
    pv = [[rng.uniform(0.8, 1.2) for _ in range(4)] for _ in range(4)]
    blind = [[rng.random() < 0.13 for _ in range(4)] for _ in range(4)]
    blind_h = [[rng.uniform(0.3, 1.0) for _ in range(4)] for _ in range(4)]
    stain = [rng.uniform(0.85, 1.0) for _ in range(4)]
    rows = []
    for y in range(H):
        fl, fy = y // 256, y % 256
        row = bytearray()
        for x in range(W):
            col, fx = x // 128, x % 128
            n = nz.at(x, y)
            a = 0
            if kind in ("glass", "dark"):
                if kind == "glass":
                    glass, span, mull = (0.045, 0.085, 0.105), (0.02, 0.035, 0.04), (0.40, 0.41, 0.42)
                else:
                    glass, span, mull = (0.012, 0.018, 0.026), (0.008, 0.01, 0.012), (0.035, 0.036, 0.04)
                if fx < 3 or fx >= 125 or fy < 4:
                    r, g, b = mull; a = 255
                elif fy >= 186:
                    k = 0.8 + 0.4 * n
                    r, g, b = span[0] * k, span[1] * k, span[2] * k; a = 110
                else:
                    k = pv[fl][col] * (1.25 - 0.5 * fy / 186.0) * (0.9 + 0.2 * n)
                    r, g, b = glass[0] * k, glass[1] * k, glass[2] * k
                    if blind[fl][col] and fy > 186 * (1 - blind_h[fl][col]):
                        r, g, b = 0.30 * (0.8 + 0.3 * n), 0.27 * (0.8 + 0.3 * n), 0.22 * (0.8 + 0.3 * n)
            elif kind == "ribbon":
                # horizontal strip windows: a pale spandrel band per floor, continuous glass above it
                if fy >= 176:
                    k = (0.9 + 0.2 * n) * (0.82 if fy < 181 else 1.0)
                    r, g, b = 0.6 * k, 0.6 * k, 0.58 * k; a = 255
                elif fy < 5:
                    r, g, b = 0.42, 0.42, 0.41; a = 255
                elif fx % 64 < 2:
                    r, g, b = 0.35, 0.36, 0.37; a = 255
                else:
                    k = pv[fl][col] * (1.25 - 0.55 * fy / 176.0) * (0.9 + 0.2 * n)
                    r, g, b = 0.022 * k, 0.05 * k, 0.062 * k
                    if blind[fl][col] and (x // 64) % 2 == 0 and fy > 176 * 0.4:
                        r, g, b = 0.30 * (0.8 + 0.3 * n), 0.28 * (0.8 + 0.3 * n), 0.24 * (0.8 + 0.3 * n)
            elif kind == "grid":
                # deep vertical fins and slab edges (a punched modern facade), recessed glass
                k = 0.85 + 0.3 * n
                if fx < 15 or fx >= 113 or fy >= 206 or fy < 8:
                    r, g, b = 0.56 * k, 0.53 * k, 0.48 * k; a = 255
                elif fx < 22 or fx >= 106 or fy >= 198 or fy < 14:
                    r, g, b = 0.12 * k, 0.11 * k, 0.1 * k; a = 255     # shadow reveal
                else:
                    gk = pv[fl][col] * (1.2 - 0.5 * (fy - 14) / 184.0)
                    r, g, b = 0.02 * gk, 0.045 * gk, 0.06 * gk
                    if blind[fl][col]:
                        r, g, b = 0.29, 0.26, 0.21
            elif kind == "concrete":
                base = (0.34, 0.335, 0.32)
                k = (0.8 + 0.4 * n) * (stain[col] if fy > 200 else 1.0)
                win = 70 <= fy < 190 and 14 <= fx < 114
                if win:
                    edge = fy < 74 or fy >= 186 or fx < 18 or fx >= 110
                    if edge:
                        r, g, b = base[0] * 0.55, base[1] * 0.55, base[2] * 0.55; a = 255
                    else:
                        gk = pv[fl][col] * (1.2 - 0.5 * (fy - 74) / 112.0)
                        r, g, b = 0.03 * gk, 0.05 * gk, 0.065 * gk
                        if blind[fl][col]:
                            r, g, b = 0.28, 0.26, 0.22
                else:
                    r, g, b = base[0] * k, base[1] * k, base[2] * k; a = 255
            elif kind == "stone":
                base = (0.46, 0.39, 0.29)
                k = (0.82 + 0.36 * n) * (stain[col] if fy > 210 else 1.0)
                win = 52 <= fy < 206 and 30 <= fx < 98
                if win:
                    sill = fy >= 196 or fy < 58 or fx < 35 or fx >= 93
                    if sill:
                        r, g, b = base[0] * 0.5, base[1] * 0.5, base[2] * 0.5; a = 255
                    else:
                        gk = pv[fl][col] * (1.2 - 0.5 * (fy - 58) / 138.0)
                        r, g, b = 0.028 * gk, 0.045 * gk, 0.06 * gk
                        if fy in (130, 131):
                            r, g, b = base[0] * 0.5, base[1] * 0.5, base[2] * 0.5; a = 255
                        if blind[fl][col]:
                            r, g, b = 0.26, 0.23, 0.18
                else:
                    line = 1.0 - (0.18 if (fy % 32) < 2 else 0.0)
                    r, g, b = base[0] * k * line, base[1] * k * line, base[2] * k * line; a = 255
            else:  # brick
                course = y // 6
                off = 9 if course % 2 else 0
                mortar = (y % 6) == 0 or ((x + off) % 19) == 0
                bk = 0.65 + 0.7 * rng.random()
                win = 58 <= fy < 200 and 26 <= fx < 102
                if win:
                    frame = fy < 64 or fy >= 192 or fx < 32 or fx >= 96 or fy in (126, 127) or fx in (63, 64)
                    if frame:
                        r, g, b = 0.45, 0.43, 0.38; a = 255
                    else:
                        gk = pv[fl][col] * (1.2 - 0.5 * (fy - 64) / 128.0)
                        r, g, b = 0.025 * gk, 0.04 * gk, 0.05 * gk
                        if blind[fl][col]:
                            r, g, b = 0.30, 0.27, 0.23
                elif mortar:
                    r, g, b = 0.27, 0.25, 0.22; a = 255
                else:
                    kk = bk * (0.85 + 0.3 * n)
                    r, g, b = 0.20 * kk, 0.075 * kk, 0.05 * kk; a = 255
            row += bytes((_s(r), _s(g), _s(b), a))
        rows.append(row)
    _png(path, W, H, rows)


def gen_ground(path, kind, seed):
    if os.path.exists(path) and not os.environ.get("BAY_REGEN"):
        return
    rng = random.Random(seed)
    S = 256
    nz = Noise(rng, S, 8)
    nz2 = Noise(rng, S, 32)
    plank_col = [rng.uniform(0.7, 1.25) for _ in range(S // 16)]
    block_col = {}
    rows = []
    for y in range(S):
        row = bytearray()
        for x in range(S):
            n = nz.at(x, y) * 0.5 + nz2.at(x, y) * 0.5
            gr = rng.random()
            if kind == "pave":
                joint = (x % 64) < 2 or (y % 64) < 2
                t = ((x // 64) * 7 + (y // 64) * 13) % 5
                k = (0.82 + 0.36 * n) * (0.94 + 0.03 * t) * (0.94 + 0.12 * gr)
                v = 0.10 if joint else 0.30 * k
                r, g, b = v, v * 0.99, v * 0.97
            elif kind == "asphalt":
                k = 0.6 + 0.9 * (n * 0.5 + gr * 0.5)
                r, g, b = 0.034 * k, 0.034 * k, 0.036 * k
            elif kind == "wood":
                p = y // 16
                grain = 0.9 + 0.2 * nz2.at(x * 0.1, y)
                joint = (y % 16) < 1 or ((x + p * 70) % 128) < 1
                k = plank_col[p % len(plank_col)] * grain
                v = 0.3 if joint else 1.0
                r, g, b = 0.25 * k * v, 0.15 * k * v, 0.08 * k * v
            elif kind == "wall":
                rowi = y // 64
                off = 64 if rowi % 2 else 0
                mortar = (y % 64) < 3 or ((x + off) % 128) < 3
                key = (rowi, ((x + off) // 128))
                if key not in block_col:
                    block_col[key] = rng.uniform(0.75, 1.2)
                k = block_col[key] * (0.85 + 0.3 * n)
                v = 0.09 if mortar else 0.21 * k
                r, g, b = v, v, v * 1.02
            elif kind == "gravel":
                k = 0.5 + 1.0 * (gr * 0.6 + n * 0.4)
                r, g, b = 0.16 * k, 0.15 * k, 0.14 * k
            elif kind == "grass":
                k = 0.6 + 0.8 * (gr * 0.5 + n * 0.5)
                r, g, b = 0.05 * k, 0.12 * k, 0.03 * k
            elif kind == "concrete":
                k = 0.75 + 0.5 * n
                r, g, b = 0.27 * k, 0.27 * k, 0.26 * k
            else:  # rock
                k = 0.4 + 1.2 * (n * 0.7 + gr * 0.3)
                r, g, b = 0.13 * k, 0.125 * k, 0.12 * k
            row += bytes((_s(r), _s(g), _s(b), 255))
        rows.append(row)
    _png(path, S, S, rows)


def gen_wake(path, seed=41):
    """512 x 256, white with the wake in alpha. The boat sails towards +u: the bow is at u = 1, the two Kelvin arms open
    towards u = 0, faint transverse waves between them, and a churned propeller trail down the middle from the stern."""
    if os.path.exists(path) and not os.environ.get("BAY_REGEN"):
        return
    rng = random.Random(seed)
    W, H = 512, 256
    nz, nz2 = Noise(rng, 512, 40), Noise(rng, 512, 14)
    rows = []
    for py in range(H):
        sy = (py + 0.5) / H * 2.0 - 1.0
        asy = abs(sy)
        row = bytearray()
        for px in range(W):
            u = (px + 0.5) / W
            t = 1.0 - u
            n = nz.at(px, py * 2)
            n2 = nz2.at(px, py * 2)
            w = 0.018 + 0.085 * t
            arm = math.exp(-((asy - 0.86 * t) / w) ** 2) * (1.0 - t) ** 1.1 * sstep(0.0, 0.03, t)
            inside = sstep(0.0, 0.06, 0.86 * t - asy)
            trans = 0.2 * inside * (0.5 + 0.5 * math.cos(t * 75.0 + asy * 10.0)) * (1.0 - t) ** 1.7
            t2 = t - 0.2
            trail = math.exp(-(sy / (0.03 + 0.1 * t2)) ** 2) * (1.0 - t) ** 0.9 * sstep(0.0, 0.05, t2) if t2 > 0 else 0.0
            a = arm * (0.5 + 0.7 * n) + trans * (0.4 + 1.2 * n2) + trail * (0.3 + 0.9 * n) * 0.9
            a *= sstep(0.0, 0.1, u) * (1.0 - sstep(0.82, 1.0, asy))
            row += bytes((255, 255, 255, int(255 * max(0.0, min(1.0, a)))))
        rows.append(row)
    _png(path, W, H, rows)


def import_tex(png, name, srgb=True):
    if ONLY_MATS is not None and name not in ONLY_MATS:
        old = unreal.load_asset(f"{TEXD}/{name}")
        if old is not None:
            return old
    t = unreal.AssetImportTask()
    t.filename = os.path.join(SRC, png)
    t.destination_path, t.destination_name = TEXD, name
    t.automated, t.replace_existing, t.save = True, True, False
    tools.import_asset_tasks([t])
    tex = unreal.load_asset(f"{TEXD}/{name}")
    tex.set_editor_property("srgb", srgb)
    return tex


# ------------------------------------------------------------------ material graph helpers
_pos = [0]


def node(m, cls, props=None, **ins):
    _pos[0] += 1
    e = mel.create_material_expression(m, cls, -1400 + (_pos[0] % 12) * 130, (_pos[0] // 12) * 130)
    for k, v in (props or {}).items():
        e.set_editor_property(k, v)
    for pin, v in ins.items():
        if isinstance(v, (int, float)):
            c = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -1500, _pos[0] * 20)
            c.set_editor_property("r", float(v))
            mel.connect_material_expressions(c, "", e, "" if pin in ("Input", "VectorInput") else pin)
        elif isinstance(v, tuple):
            mel.connect_material_expressions(v[0], v[1], e, "" if pin in ("Input", "VectorInput") else pin)
        else:
            mel.connect_material_expressions(v, "", e, "" if pin in ("Input", "VectorInput") else pin)
    return e


def mask(m, src, ch, out=""):
    props = {k: (k == ch) for k in "rgba"}
    return node(m, unreal.MaterialExpressionComponentMask, props, Input=(src, out) if out else src)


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


def tparam(m, name, uvs, tex=None):
    e = mel.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -1000, _pos[0] * 20)
    e.set_editor_property("parameter_name", name)
    if tex is not None:
        e.set_editor_property("texture", tex)
    mel.connect_material_expressions(uvs, "", e, "UVs")
    _pos[0] += 1
    return e


def custom(m, code, out_n, **ins):
    """A Custom (HLSL) node. out_n = number of output floats; ins = named inputs (expressions, (expr, pin) or numbers)."""
    e = mel.create_material_expression(m, unreal.MaterialExpressionCustom, -700, _pos[0] * 20)
    _pos[0] += 1
    e.set_editor_property("code", code)
    e.set_editor_property("output_type", {1: unreal.CustomMaterialOutputType.CMOT_FLOAT1, 2: unreal.CustomMaterialOutputType.CMOT_FLOAT2,
                                          3: unreal.CustomMaterialOutputType.CMOT_FLOAT3, 4: unreal.CustomMaterialOutputType.CMOT_FLOAT4}[out_n])
    lst = []
    for k in ins:
        ci = unreal.CustomInput()
        ci.set_editor_property("input_name", k)
        lst.append(ci)
    e.set_editor_property("inputs", lst)
    for k, v in ins.items():
        if isinstance(v, (int, float)):
            c = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -1500, _pos[0] * 20)
            c.set_editor_property("r", float(v))
            v = c
        ok = mel.connect_material_expressions(v[0], v[1], e, k) if isinstance(v, tuple) else mel.connect_material_expressions(v, "", e, k)
        if not ok:
            L.append(f"custom node: input {k} did not connect")
    return e


class _Null:
    """Swallows every call: stands in for the material editing library while an existing material is being kept."""
    def __getattr__(self, k):
        return self

    def __call__(self, *a, **k):
        return self


_MEL = mel
# dev aid: BAY_MATS="M_Bay_Water,M_Bay_Coast" rebuilds only those materials (plus any that do not exist yet) and keeps the
# rest as they are, which turns a 4 minute material pass into seconds. Unset (the normal run) rebuilds everything.
ONLY_MATS = [x for x in os.environ.get("BAY_MATS", "").split(",") if x] if "BAY_MATS" in os.environ else None


def _keep(name, path=MATS):
    """True (and the editing library goes quiet) when this asset exists and is not being rebuilt in this run."""
    global mel
    old = unreal.load_asset(f"{path}/{name}") if ONLY_MATS is not None and name not in ONLY_MATS else None
    mel = _Null() if old is not None else _MEL
    return old


def new_material(name, path=MATS):
    old = _keep(name, path)
    if old is not None:
        return old
    m = unreal.load_asset(f"{path}/{name}") or tools.create_asset(name, path, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    return m


def new_mic(name, parent, scalars=None, vectors=None, textures=None):
    old = _keep(name)
    if old is not None:
        return old
    mi = unreal.load_asset(f"{MATS}/{name}") or tools.create_asset(name, MATS, unreal.MaterialInstanceConstant,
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


def world_mapping(m, tile):
    """u, v for a surface: planar x,y on floors and roofs, wall-aligned (x or y across, -z down) on vertical faces.
    Returns (uv, absNz)."""
    wp = node(m, unreal.MaterialExpressionWorldPosition)
    nrm = node(m, unreal.MaterialExpressionVertexNormalWS)
    wx, wy, wz = mask(m, wp, "r"), mask(m, wp, "g"), mask(m, wp, "b")
    ax = node(m, unreal.MaterialExpressionAbs, Input=mask(m, nrm, "r"))
    ay = node(m, unreal.MaterialExpressionAbs, Input=mask(m, nrm, "g"))
    az = node(m, unreal.MaterialExpressionAbs, Input=mask(m, nrm, "b"))
    wall_u = node(m, unreal.MaterialExpressionAdd, A=node(m, unreal.MaterialExpressionMultiply, A=wx, B=ay),
                  B=node(m, unreal.MaterialExpressionMultiply, A=wy, B=ax))
    wall_v = node(m, unreal.MaterialExpressionMultiply, A=wz, B=-1.0)
    roof = node(m, unreal.MaterialExpressionSaturate, Input=node(m, unreal.MaterialExpressionMultiply,
                                                                 A=node(m, unreal.MaterialExpressionSubtract, A=az, B=0.6), B=8.0))
    u = node(m, unreal.MaterialExpressionLinearInterpolate, A=wall_u, B=wx, Alpha=roof)
    v = node(m, unreal.MaterialExpressionLinearInterpolate, A=wall_v, B=wy, Alpha=roof)
    uv = node(m, unreal.MaterialExpressionAppendVector, A=u, B=v)
    return uv, roof, wp, wx, wy, wz


def build_materials():
    os.makedirs(SRC, exist_ok=True)
    tex = {}
    specs = [("T_Bay_GlassA", "glass", 1, "facade_glass.png"), ("T_Bay_GlassDark", "dark", 2, "facade_dark.png"),
             ("T_Bay_Concrete", "concrete", 3, "facade_concrete.png"), ("T_Bay_Stone", "stone", 4, "facade_stone.png"),
             ("T_Bay_Brick", "brick", 5, "facade_brick.png"),
             ("T_Bay_Ribbon", "ribbon", 6, "facade_ribbon.png"), ("T_Bay_Grid", "grid", 7, "facade_grid.png")]
    for name, kind, seed, fn in specs:
        gen_facade(os.path.join(SRC, fn), kind, seed)
        tex[kind] = import_tex(fn, name)
    for name, kind, seed in [("T_Bay_Pave", "pave", 11), ("T_Bay_Asphalt", "asphalt", 12), ("T_Bay_Wood", "wood", 13),
                             ("T_Bay_Wall", "wall", 14), ("T_Bay_Gravel", "gravel", 15), ("T_Bay_Grass", "grass", 16),
                             ("T_Bay_ConcreteG", "concrete", 17), ("T_Bay_Rock", "rock", 18)]:
        fn = f"ground_{kind}.png"
        gen_ground(os.path.join(SRC, fn), kind, seed)
        tex[kind + "_g"] = import_tex(fn, name)

    # --- facade master: world-aligned so any box gets the right pane size, per-building tint from its position
    m = new_material("M_Bay_Facade")
    uv, roof, wp, wx, wy, wz = world_mapping(m, 1.0)
    tw, th = sparam(m, "TileW", 600.0), sparam(m, "TileH", 1600.0)
    # re-derive uv with the tile size: world_mapping gave raw cm, so divide
    uvd = node(m, unreal.MaterialExpressionDivide, A=uv, B=node(m, unreal.MaterialExpressionAppendVector, A=tw, B=th))
    ft = tparam(m, "FacadeTex", uvd, tex["glass"])
    roof_uv = node(m, unreal.MaterialExpressionDivide, A=node(m, unreal.MaterialExpressionAppendVector, A=wx, B=wy), B=300.0)
    rt = tparam(m, "RoofTex", roof_uv, tex["gravel_g"])
    obj = node(m, unreal.MaterialExpressionObjectPositionWS)
    ox, oy = mask(m, obj, "r"), mask(m, obj, "g")
    h1 = node(m, unreal.MaterialExpressionFrac, Input=node(m, unreal.MaterialExpressionMultiply, A=node(
        m, unreal.MaterialExpressionSine, Input=node(m, unreal.MaterialExpressionAdd, A=node(
            m, unreal.MaterialExpressionMultiply, A=ox, B=12.9898), B=node(m, unreal.MaterialExpressionMultiply, A=oy, B=78.233))),
        B=43758.5453))
    h2 = node(m, unreal.MaterialExpressionFrac, Input=node(m, unreal.MaterialExpressionMultiply, A=h1, B=7.31))
    tint = node(m, unreal.MaterialExpressionLinearInterpolate, A=vparam(m, "TintA", 1, 1, 1), B=vparam(m, "TintB", 1, 1, 1), Alpha=h1)
    bright = node(m, unreal.MaterialExpressionLinearInterpolate, A=0.8, B=1.2, Alpha=h2)
    # per-pane variety (the texture repeats every 4 x 4 panes): x = lit pane (a few, more on the odd busy floor),
    # y = glass brightness, z = a second random number for reflectivity
    pane = custom(m, """
float2 id = floor(UV * 4.0);
float h1 = frac(sin(dot(id, float2(12.9898, 78.233))) * 43758.5453);
float h2 = frac(h1 * 7.31 + 0.37);
float hf = frac(sin(id.y * 91.7 + floor(id.x / 6.0) * 13.3) * 9137.1);
float lit = step(1.0 - (0.022 + 0.14 * step(0.9, hf)), h1);
return float3(lit, 0.72 + 0.56 * h2, frac(h1 * 3.77));
""", 3, UV=uvd)
    glassk = node(m, unreal.MaterialExpressionOneMinus, Input=(ft, "A"))
    pane_b = node(m, unreal.MaterialExpressionLinearInterpolate, A=1.0, B=mask(m, pane, "g"), Alpha=glassk)
    fac_rgb = node(m, unreal.MaterialExpressionMultiply, A=node(m, unreal.MaterialExpressionMultiply, A=node(
        m, unreal.MaterialExpressionMultiply, A=(ft, "RGB"), B=tint), B=bright), B=pane_b)
    roof_rgb = node(m, unreal.MaterialExpressionMultiply, A=(rt, "RGB"), B=vparam(m, "RoofColor", 1, 1, 1))
    mel.connect_material_property(node(m, unreal.MaterialExpressionLinearInterpolate, A=fac_rgb, B=roof_rgb, Alpha=roof), "", MP.MP_BASE_COLOR)
    a = (ft, "A")
    rough_f = node(m, unreal.MaterialExpressionLinearInterpolate, A=node(m, unreal.MaterialExpressionAdd, A=sparam(m, "GlassRough", 0.05), B=node(
        m, unreal.MaterialExpressionMultiply, A=mask(m, pane, "b"), B=0.14)), B=0.6, Alpha=a)
    mel.connect_material_property(node(m, unreal.MaterialExpressionLinearInterpolate, A=rough_f, B=0.9, Alpha=roof), "", MP.MP_ROUGHNESS)
    metal = node(m, unreal.MaterialExpressionMultiply, A=node(m, unreal.MaterialExpressionMultiply, A=a, B=sparam(m, "FrameMetal", 0.5)),
                 B=node(m, unreal.MaterialExpressionOneMinus, Input=roof))
    mel.connect_material_property(metal, "", MP.MP_METALLIC)
    # a soft sky tint on the glass (stands in for the sky reflection the far field does not trace): bluer higher up
    skyk = node(m, unreal.MaterialExpressionSaturate, Input=node(m, unreal.MaterialExpressionDivide, A=node(
        m, unreal.MaterialExpressionAdd, A=wz, B=3800.0), B=18000.0))
    sky = node(m, unreal.MaterialExpressionLinearInterpolate, A=const3(m, 0.05, 0.07, 0.085), B=const3(m, 0.16, 0.26, 0.38), Alpha=skyk)
    glow = node(m, unreal.MaterialExpressionMultiply, A=node(m, unreal.MaterialExpressionMultiply, A=sky, B=node(
        m, unreal.MaterialExpressionOneMinus, Input=a)), B=node(m, unreal.MaterialExpressionMultiply, A=sparam(m, "SkyGlow", 0.2),
                                                                B=node(m, unreal.MaterialExpressionOneMinus, Input=roof)))
    glow = node(m, unreal.MaterialExpressionMultiply, A=glow, B=node(m, unreal.MaterialExpressionAdd, A=0.55, B=node(
        m, unreal.MaterialExpressionMultiply, A=mask(m, pane, "b"), B=0.9)))
    warm = node(m, unreal.MaterialExpressionMultiply, A=node(m, unreal.MaterialExpressionMultiply, A=const3(m, 1.0, 0.55, 0.2), B=node(
        m, unreal.MaterialExpressionMultiply, A=mask(m, pane, "r"), B=sparam(m, "LitWindows", 0.17))), B=node(
            m, unreal.MaterialExpressionMultiply, A=glassk, B=node(m, unreal.MaterialExpressionOneMinus, Input=roof)))
    mel.connect_material_property(node(m, unreal.MaterialExpressionAdd, A=glow, B=warm), "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    fac = m

    def fm(name, kind, tintA, tintB, tw_=600.0, th_=1600.0, rough=0.05, roofc=(0.6, 0.6, 0.6)):
        return new_mic(name, fac, {"TileW": tw_, "TileH": th_, "GlassRough": rough, "FrameMetal": 0.5 if kind in ("glass", "dark") else 0.0},
                       {"TintA": tintA, "TintB": tintB, "RoofColor": roofc}, {"FacadeTex": tex[kind], "RoofTex": tex["gravel_g"]})
    mats = {
        "glass_blue": fm("MI_Bay_GlassBlue", "glass", (0.85, 1.0, 1.12), (1.0, 1.1, 1.2)),
        "glass_green": fm("MI_Bay_GlassGreen", "glass", (0.8, 1.15, 1.0), (0.95, 1.25, 1.05)),
        "glass_bronze": fm("MI_Bay_GlassBronze", "glass", (1.5, 1.05, 0.7), (1.8, 1.25, 0.8)),
        "glass_gray": fm("MI_Bay_GlassGray", "glass", (1.0, 1.05, 1.1), (1.3, 1.3, 1.3)),
        "dark": fm("MI_Bay_DarkGlass", "dark", (1.0, 1.0, 1.1), (1.6, 1.6, 1.8)),
        "concrete": fm("MI_Bay_Concrete", "concrete", (0.9, 0.9, 0.9), (1.15, 1.1, 1.05), rough=0.04),
        "stone": fm("MI_Bay_Stone", "stone", (0.85, 0.85, 0.85), (1.2, 1.1, 1.0), rough=0.04),
        "brick": fm("MI_Bay_Brick", "brick", (0.8, 0.8, 0.8), (1.4, 1.2, 1.1), rough=0.04),
        "glass_navy": fm("MI_Bay_GlassNavy", "glass", (0.55, 0.75, 1.25), (0.7, 0.9, 1.5), 480.0),
        "glass_teal": fm("MI_Bay_GlassTeal", "glass", (0.7, 1.25, 1.2), (0.9, 1.4, 1.35), 720.0),
        "glass_silver": fm("MI_Bay_GlassSilver", "glass", (1.5, 1.55, 1.6), (2.0, 2.0, 2.05), 540.0),
        "ribbon_white": fm("MI_Bay_RibbonWhite", "ribbon", (1.0, 1.0, 1.0), (1.2, 1.15, 1.1), 640.0, 1600.0, 0.05),
        "ribbon_blue": fm("MI_Bay_RibbonBlue", "ribbon", (0.8, 0.95, 1.2), (1.0, 1.1, 1.3), 640.0, 1600.0, 0.05),
        "grid_stone": fm("MI_Bay_GridStone", "grid", (0.9, 0.9, 0.9), (1.25, 1.2, 1.1), 600.0, 1600.0, 0.05),
        "grid_warm": fm("MI_Bay_GridWarm", "grid", (1.1, 0.9, 0.7), (1.4, 1.1, 0.8), 600.0, 1600.0, 0.05),
        "grid_gray": fm("MI_Bay_GridGray", "grid", (0.6, 0.65, 0.7), (0.9, 0.95, 1.0), 480.0, 1600.0, 0.05),
        "glass_rose": fm("MI_Bay_GlassRose", "glass", (1.3, 0.85, 0.95), (1.7, 1.0, 1.1), 560.0),
        "glass_steel": fm("MI_Bay_GlassSteel", "glass", (0.8, 1.0, 1.3), (1.0, 1.25, 1.6), 520.0),
        "grid_cream": fm("MI_Bay_GridCream", "grid", (1.25, 1.15, 0.95), (1.6, 1.45, 1.2), 540.0, 1600.0, 0.05),
        "grid_red": fm("MI_Bay_GridRed", "grid", (1.2, 0.6, 0.5), (1.5, 0.8, 0.6), 640.0, 1600.0, 0.05),
        "ribbon_dark": fm("MI_Bay_RibbonDark", "ribbon", (0.45, 0.5, 0.55), (0.75, 0.8, 0.9), 600.0, 1600.0, 0.05),
        "brick_gray": fm("MI_Bay_BrickGray", "brick", (1.0, 1.4, 1.6), (1.5, 1.9, 2.2), 560.0, 1600.0, 0.04),
        "stone_white": fm("MI_Bay_StoneWhite", "stone", (1.6, 1.6, 1.6), (2.0, 2.0, 1.9), rough=0.04),
        "concrete_white": fm("MI_Bay_ConcreteWhite", "concrete", (1.4, 1.4, 1.4), (1.9, 1.9, 1.8), rough=0.04),
    }

    # --- world-aligned surface master (paving, asphalt, wood, wall, grass, rock)
    m = new_material("M_Bay_Surface")
    uv, roof, wp, wx, wy, wz = world_mapping(m, 1.0)
    uvd = node(m, unreal.MaterialExpressionDivide, A=uv, B=sparam(m, "TileSize", 240.0))
    st = tparam(m, "Tex", uvd, tex["pave_g"])
    mel.connect_material_property(node(m, unreal.MaterialExpressionMultiply, A=(st, "RGB"), B=vparam(m, "Tint", 1, 1, 1)), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(sparam(m, "Rough", 0.6), "", MP.MP_ROUGHNESS)
    mel.recompile_material(m)
    sur = m

    def sm(name, tk, tile, rough=0.6, tint=(1, 1, 1)):
        return new_mic(name, sur, {"TileSize": tile, "Rough": rough}, {"Tint": tint}, {"Tex": tex[tk + "_g"]})
    mats["pave"] = sm("MI_Bay_Pave", "pave", 256.0, 0.45)
    mats["pave_light"] = sm("MI_Bay_PaveLight", "concrete", 300.0, 0.5, (1.4, 1.4, 1.4))
    mats["asphalt"] = sm("MI_Bay_Asphalt", "asphalt", 400.0, 0.7)
    mats["wood"] = sm("MI_Bay_Boardwalk", "wood", 200.0, 0.55)
    mats["wall"] = sm("MI_Bay_SeaWall", "wall", 320.0, 0.8)
    mats["grass"] = sm("MI_Bay_Lawn", "grass", 180.0, 0.9)
    mats["rock"] = sm("MI_Bay_Rock", "rock", 220.0, 0.85)
    mats["gravel"] = sm("MI_Bay_Gravel", "gravel", 160.0, 0.95)

    def flat(name, rgb, rough, metal=0.0):
        m = new_material(name)
        mel.connect_material_property(const3(m, *rgb), "", MP.MP_BASE_COLOR)
        mel.connect_material_property(node(m, unreal.MaterialExpressionConstant, {"r": rough}), "", MP.MP_ROUGHNESS)
        mel.connect_material_property(node(m, unreal.MaterialExpressionConstant, {"r": metal}), "", MP.MP_METALLIC)
        mel.recompile_material(m)
        return m
    mats["steel"] = flat("M_Bay_Steel", (0.18, 0.19, 0.2), 0.35, 1.0)
    mats["white"] = flat("M_Bay_BoatWhite", (0.7, 0.72, 0.75), 0.12)
    mats["boat_glass"] = flat("M_Bay_BoatGlass", (0.01, 0.015, 0.02), 0.04)
    mats["hull_dark"] = flat("M_Bay_ShipHull", (0.12, 0.02, 0.02), 0.5)
    mats["blue_c"] = flat("M_Bay_ContainerBlue", (0.03, 0.08, 0.2), 0.5, 0.3)
    mats["red_c"] = flat("M_Bay_ContainerRed", (0.3, 0.04, 0.03), 0.5, 0.3)
    mats["gray_c"] = flat("M_Bay_ContainerGray", (0.25, 0.26, 0.26), 0.5, 0.3)
    mats["plant"] = flat("M_Bay_RoofPlant", (0.36, 0.37, 0.38), 0.55, 0.6)
    mats["sand"] = flat("M_Bay_Sand", (0.42, 0.35, 0.24), 0.9)
    mats["coast_tree"] = flat("M_Bay_CoastTree", (0.012, 0.035, 0.022), 0.9)
    mats["house_a"] = flat("M_Bay_HouseA", (0.55, 0.5, 0.42), 0.8)
    mats["house_b"] = flat("M_Bay_HouseB", (0.5, 0.53, 0.56), 0.8)
    mats["house_c"] = flat("M_Bay_HouseC", (0.42, 0.26, 0.2), 0.8)
    mats["heli"] = flat("M_Bay_HeliPad", (0.7, 0.7, 0.68), 0.5)
    # boat wakes: a soft generated texture on a flat card just over the water (no more sticks)
    gen_wake(os.path.join(SRC, "wake.png"))
    wt = import_tex("wake.png", "T_Bay_Wake")
    m_ = new_material("M_Bay_Wake")
    if mel is _MEL:
        m_.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    ws = node(m_, unreal.MaterialExpressionTextureSample, {"texture": wt}, UVs=node(m_, unreal.MaterialExpressionTextureCoordinate))
    mel.connect_material_property(const3(m_, 0.72, 0.76, 0.78), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(node(m_, unreal.MaterialExpressionMultiply, A=(ws, "A"), B=sparam(m_, "Opacity", 0.7)), "", MP.MP_OPACITY)
    mel.connect_material_property(node(m_, unreal.MaterialExpressionConstant, {"r": 0.65}), "", MP.MP_ROUGHNESS)
    mel.recompile_material(m_)
    mats["wake"] = m_
    mats["trim"] = flat("M_Bay_Trim", (0.09, 0.09, 0.1), 0.45, 0.2)
    mats["copper"] = flat("M_Bay_CopperRoof", (0.09, 0.3, 0.24), 0.4, 0.6)
    mats["trunk"] = flat("M_Bay_Trunk", (0.08, 0.05, 0.03), 0.9)
    mats["leaf"] = flat("M_Bay_Leaf", (0.03, 0.12, 0.025), 0.8)
    mats["leaf2"] = flat("M_Bay_Leaf2", (0.06, 0.14, 0.03), 0.8)
    mats["lamp"] = flat("M_Bay_LampPole", (0.05, 0.055, 0.06), 0.4, 0.8)
    mats["tire"] = flat("M_Bay_CarGlass", (0.012, 0.016, 0.02), 0.08)
    for ck, rgb in (("car_w", (0.6, 0.6, 0.6)), ("car_k", (0.02, 0.02, 0.025)), ("car_r", (0.35, 0.02, 0.02)),
                    ("car_b", (0.03, 0.08, 0.25)), ("car_s", (0.28, 0.29, 0.3)), ("car_y", (0.55, 0.38, 0.02))):
        mats[ck] = flat("M_Bay_" + ck, rgb, 0.18, 0.5)

    # --- distant coast: one terrain mesh, unlit. Forest / meadow / rock / sand by height and slope, a baked low sun on the
    # vertex normal, then aerial haze that thickens with distance and pools low over the water so the ridges stack up.
    m = new_material("M_Bay_Coast")
    wp = node(m, unreal.MaterialExpressionWorldPosition)
    xy = node(m, unreal.MaterialExpressionComponentMask, {"r": True, "g": True, "b": False, "a": False}, Input=wp)

    def ctex(scale):
        return node(m, unreal.MaterialExpressionTextureSample, {"texture": tex["rock_g"]},
                    UVs=node(m, unreal.MaterialExpressionMultiply, A=xy, B=1.0 / scale))
    emi = custom(m, """
float h = WP.z + 3750.0;
n1 = saturate((n1 - 0.075) / 0.11); n2 = saturate((n2 - 0.075) / 0.11); n3 = saturate((n3 - 0.075) / 0.11);
float3 n = normalize(N);
float slope = 1.0 - saturate(n.z);
float canopy = saturate(n2 * 1.6 - 0.25);
float3 col = lerp(float3(0.010, 0.030, 0.014), float3(0.040, 0.078, 0.022), canopy) * (0.7 + 0.6 * n3) * (0.6 + 0.8 * n1);
col = lerp(col, float3(0.075, 0.085, 0.036), saturate((n1 - 0.5) * 3.5) * 0.55);
float rk = saturate((slope - 0.36) * 5.0 + (h - 21000.0) / 9000.0 + (n2 - 0.5) * 0.8);
col = lerp(col, float3(0.105, 0.098, 0.092) * (0.65 + 0.7 * n3), rk);
col = lerp(col, float3(0.13, 0.115, 0.085) * (0.8 + 0.4 * n3), saturate(1.0 - (h - 30.0) / 170.0));
col = lerp(col, FlatCol * 0.2, Flat);
float ndl = saturate(dot(n, normalize(Sun)));
col *= (Amb + SunK * ndl) * Gain;
float d = length(WP - Cam);
float f = pow(saturate((d - 45000.0) / HazeDist), 1.3) * 0.8;
float mist = saturate(1.0 - h / 9000.0);
f = saturate(f * (0.85 + 0.3 * mist));
return lerp(col, HazeCol, f);
""", 3, WP=wp, N=node(m, unreal.MaterialExpressionVertexNormalWS), Cam=node(m, unreal.MaterialExpressionCameraPositionWS),
                 n1=(ctex(9000.0), "R"), n2=(ctex(1900.0), "R"), n3=(ctex(430.0), "R"),
                 Sun=vparam(m, "SunDir", *SUN), HazeCol=vparam(m, "HazeColor", 0.33, 0.45, 0.60),
                 HazeDist=sparam(m, "HazeDist", 175000.0), Amb=sparam(m, "Ambient", 0.75), SunK=sparam(m, "SunK", 1.6),
                 Gain=sparam(m, "Gain", 0.72), Flat=sparam(m, "Flat", 0.0), FlatCol=vparam(m, "FlatColor", 0.5, 0.5, 0.5))
    if mel is _MEL:
        m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    mel.connect_material_property(emi, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    mats["coast"] = m
    for hk, rgb in (("coast_house_a", (0.62, 0.58, 0.5)), ("coast_house_b", (0.5, 0.2, 0.12)), ("coast_house_c", (0.42, 0.44, 0.46))):
        mats[hk] = new_mic("MI_Bay_" + hk, m, {"Flat": 1.0}, {"FlatColor": rgb})

    # --- water: opaque, glossy dark teal, three scales of the Water plugin's tiling normal map, sky reflected by Lumen
    m = new_material("M_Bay_Water")
    wp = node(m, unreal.MaterialExpressionWorldPosition)
    xy = node(m, unreal.MaterialExpressionComponentMask, {"r": True, "g": True, "b": False, "a": False}, Input=wp)
    time = node(m, unreal.MaterialExpressionTime)
    n1t = unreal.load_asset("/Water/Textures/Normals/T_Water_TilingNormal_Waves_02")
    n2t = n1t

    def wave(tx, scale, sx, sy, w):
        uvp = node(m, unreal.MaterialExpressionPanner, {"speed_x": sx, "speed_y": sy},
                   Coordinate=node(m, unreal.MaterialExpressionMultiply, A=xy, B=1.0 / scale), Time=time)
        s = node(m, unreal.MaterialExpressionTextureSample, {"texture": tx, "sampler_type": unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL}, UVs=uvp)
        return node(m, unreal.MaterialExpressionMultiply, A=node(m, unreal.MaterialExpressionComponentMask,
                                                                   {"r": True, "g": True, "b": False, "a": False}, Input=(s, "RGB")), B=w)
    pd = node(m, unreal.MaterialExpressionPixelDepth)
    fade = node(m, unreal.MaterialExpressionSaturate, Input=node(m, unreal.MaterialExpressionOneMinus, Input=node(
        m, unreal.MaterialExpressionDivide, A=pd, B=90000.0)))
    r1 = wave(n1t, 5200.0, 0.002, 0.001, 0.26)
    r2 = wave(n2t, 1500.0, -0.004, 0.003, 0.14)
    r3 = node(m, unreal.MaterialExpressionMultiply, A=wave(n2t, 420.0, 0.006, -0.007, 0.07), B=fade)
    r4 = wave(n1t, 26000.0, 0.0007, -0.0005, 0.13)      # long swell
    tot = node(m, unreal.MaterialExpressionAdd, A=node(m, unreal.MaterialExpressionAdd, A=node(
        m, unreal.MaterialExpressionAdd, A=r1, B=r2), B=r3), B=r4)
    nrm = node(m, unreal.MaterialExpressionNormalize, VectorInput=node(m, unreal.MaterialExpressionAppendVector, A=tot, B=1.0))
    mel.connect_material_property(nrm, "", MP.MP_NORMAL)
    wxm, wym = mask(m, wp, "r"), mask(m, wp, "g")
    # distance from the nearest built shore: the quays (land is x < 6500 & y < 6500, the south bank y < -9000, the north-west
    # bank x < -2500) and the two far-shore peninsulas with their aprons
    dsh = custom(m, """
float d = length(max(P - float2(6500.0, 6500.0), 0.0));
d = min(d, P.y + 9000.0);
d = min(d, P.x + 2500.0);
float2 q = abs(P - float2(32000.0, 1000.0)) - float2(8600.0, 11600.0);
d = min(d, length(max(q, 0.0)) + min(max(q.x, q.y), 0.0));
q = abs(P - float2(2500.0, 32000.0)) - float2(7100.0, 8600.0);
d = min(d, length(max(q, 0.0)) + min(max(q.x, q.y), 0.0));
return max(d, 0.0);
""", 1, P=xy)
    shallow = node(m, unreal.MaterialExpressionSaturate, Input=node(m, unreal.MaterialExpressionOneMinus, Input=node(
        m, unreal.MaterialExpressionDivide, A=dsh, B=2400.0)))
    # large soft colour patches so the open water is never one flat tone
    patch = node(m, unreal.MaterialExpressionMultiply, A=node(m, unreal.MaterialExpressionSine, Input=node(
        m, unreal.MaterialExpressionDivide, A=wxm, B=7500.0)), B=node(m, unreal.MaterialExpressionSine, Input=node(
            m, unreal.MaterialExpressionDivide, A=wym, B=6200.0)))
    patch01 = node(m, unreal.MaterialExpressionMultiply, A=node(m, unreal.MaterialExpressionAdd, A=patch, B=1.0), B=0.5)
    deep = node(m, unreal.MaterialExpressionLinearInterpolate, A=const3(m, 0.003, 0.022, 0.04), B=const3(m, 0.008, 0.045, 0.062), Alpha=patch01)
    col = node(m, unreal.MaterialExpressionLinearInterpolate, A=deep, B=const3(m, 0.011, 0.07, 0.08), Alpha=node(
        m, unreal.MaterialExpressionMultiply, A=shallow, B=shallow))
    # foam where the water meets a wall: a tight bright line at the stone, then a soft broken band about 8 m wide that drifts
    def ftex(scale, sx, sy):
        return node(m, unreal.MaterialExpressionTextureSample, {"texture": n1t, "sampler_type": unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL},
                    UVs=node(m, unreal.MaterialExpressionPanner, {"speed_x": sx, "speed_y": sy}, Coordinate=node(
                        m, unreal.MaterialExpressionMultiply, A=xy, B=1.0 / scale), Time=time))
    foam = custom(m, """
float band = saturate(1.0 - D / 750.0);
float pat = saturate((A * 0.9 + B * 0.9 + (band - 0.55) * 1.6) * 2.5);
float lace = saturate(band * 1.5) * pat;
float edge = saturate(1.0 - D / 120.0);
return saturate(lace * 0.8 + edge * (0.6 + 0.4 * saturate(A * 2.0 + 0.5)));
""", 1, D=dsh, A=(ftex(330.0, 0.012, 0.008), "R"), B=(ftex(790.0, -0.006, 0.01), "R"))
    capuv = node(m, unreal.MaterialExpressionPanner, {"speed_x": 0.003, "speed_y": 0.002}, Coordinate=node(
        m, unreal.MaterialExpressionMultiply, A=xy, B=1.0 / 1300.0), Time=time)
    captex = node(m, unreal.MaterialExpressionTextureSample, {"texture": n1t, "sampler_type": unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL}, UVs=capuv)
    whitecap = node(m, unreal.MaterialExpressionMultiply, A=node(m, unreal.MaterialExpressionSaturate, Input=node(
        m, unreal.MaterialExpressionMultiply, A=node(m, unreal.MaterialExpressionAdd, A=(captex, "R"), B=-0.6), B=6.0)),
        B=node(m, unreal.MaterialExpressionMultiply, A=fade, B=0.3))
    foam = node(m, unreal.MaterialExpressionSaturate, Input=node(m, unreal.MaterialExpressionAdd, A=foam, B=whitecap))
    mel.connect_material_property(node(m, unreal.MaterialExpressionLinearInterpolate, A=col, B=const3(m, 0.55, 0.58, 0.6), Alpha=foam), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(node(m, unreal.MaterialExpressionAdd, A=0.025, B=node(
        m, unreal.MaterialExpressionAdd, A=node(m, unreal.MaterialExpressionMultiply, A=node(m, unreal.MaterialExpressionSaturate, Input=node(
            m, unreal.MaterialExpressionDivide, A=pd, B=600000.0)), B=0.25), B=node(m, unreal.MaterialExpressionMultiply, A=foam, B=0.6))), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(node(m, unreal.MaterialExpressionMultiply, A=node(m, unreal.MaterialExpressionLinearInterpolate, A=const3(
        m, 0.0, 0.004, 0.0065), B=const3(m, 0.0, 0.011, 0.013), Alpha=shallow), B=1.0), "", MP.MP_EMISSIVE_COLOR)
    mel.connect_material_property(node(m, unreal.MaterialExpressionConstant, {"r": 0.8}), "", MP.MP_SPECULAR)
    mel.recompile_material(m)
    mats["water"] = m
    L.append(f"materials: {len(mats)}, textures: {len(tex)}")
    return mats


# ------------------------------------------------------------------ geometry
def overlap(a, b, pad=0.0):
    return not (a[1] + pad < b[0] or b[1] + pad < a[0] or a[3] + pad < b[2] or b[3] + pad < a[2])


BIG = 1.0e7
TOWER = (-6200.0, 6900.0, -3900.0, 6900.0)           # tower, plaza, waterfront plaza
STREETBOX = (-5800.0, -3000.0, -BIG, BIG)            # the street
PARK = (-3000.0, 6400.0, -12400.0, -3900.0)          # bayfront lawn south of the plaza
WATER_A = (6500.0, FAR, -9000.0, FAR)
WATER_B = (-2500.0, 6500.0, 6500.0, FAR)
WATER_AM = (6100.0, BIG, -9400.0, BIG)               # water plus its deck, as an exclusion
WATER_BM = (-3400.0, BIG, 6000.0, BIG)
FAR_E = (24000.0, 40000.0, -10000.0, 12000.0)          # far-shore peninsulas
FAR_N = (-4000.0, 9000.0, 24000.0, 40000.0)
RES = [TOWER, STREETBOX, PARK, WATER_AM, WATER_BM, FAR_E, FAR_N]


def clip(a0, a1, cuts):
    """Remove intervals from [a0, a1]; returns the pieces."""
    pieces = [(a0, a1)]
    for c0, c1 in cuts:
        out = []
        for p0, p1 in pieces:
            if c1 <= p0 or c0 >= p1:
                out.append((p0, p1))
            else:
                if c0 > p0:
                    out.append((p0, c0))
                if c1 < p1:
                    out.append((c1, p1))
        pieces = out
    return [(p0, p1) for p0, p1 in pieces if p1 - p0 > 200]


def cone(label, x, y, z0, z1, r, mat, folder):
    return tag(_spawn(CONE, x, y, (z0 + z1) / 2, r / 50, r / 50, (z1 - z0) / 100, mat), label, folder)


def roof_plant(rng, k, cx, cy, w, d, zt, mats, folder, lean=False):
    n = 1 if lean else rng.randint(1, 3)
    for i in range(n):
        bw, bd, bh = rng.uniform(w * 0.15, w * 0.35), rng.uniform(d * 0.15, d * 0.35), rng.uniform(250, 500)
        bx, by = cx + rng.uniform(-w * 0.3, w * 0.3), cy + rng.uniform(-d * 0.3, d * 0.3)
        box(f"b{k}_plant{i}", bx - bw / 2, bx + bw / 2, by - bd / 2, by + bd / 2, zt, zt + bh, mats["plant"], folder)
    if rng.random() < 0.55:
        cyl(f"b{k}_mast", cx + rng.uniform(-w * 0.2, w * 0.2), cy + rng.uniform(-d * 0.2, d * 0.2), zt, zt + rng.uniform(500, 2200), 25, mats["steel"], folder)


def spire(k, cx, cy, zt, base_r, height, mats, folder, lantern=True):
    """A crown on a tower top: glowing-pale lantern, a tapering mast."""
    if lantern:
        box(f"b{k}_lantern", cx - base_r, cx + base_r, cy - base_r, cy + base_r, zt, zt + base_r * 2.6, mats["glass_silver"], folder)
        box(f"b{k}_lantern_cap", cx - base_r - 30, cx + base_r + 30, cy - base_r - 30, cy + base_r + 30, zt + base_r * 2.6, zt + base_r * 2.6 + 50, mats["trim"], folder)
        zt += base_r * 2.6 + 50
    # a slim steel mast, not a cone (Dec 11 polish: cone spires read as cartoon)
    cyl(f"b{k}_spire", cx, cy, zt, zt + height * 0.8, max(12.5, base_r * 0.28 * 0.18), mats["steel"], folder)


def cap(k, i, cx, cy, w, d, z, mats, folder, grow=45.0, h=60.0, mat="trim"):
    """A thin coping slab so each setback reads as a crisp edge (a deeper pale one makes a cornice)."""
    box(f"b{k}_cap{i}", cx - w / 2 - grow, cx + w / 2 + grow, cy - d / 2 - grow, cy + d / 2 + grow, z, z + h, mats[mat], folder)


HELI = [0]


def helipad(k, cx, cy, zt, r, mats, folder):
    cyl(f"b{k}_heli", cx, cy, zt, zt + 30, r, mats["trim"], folder)
    cyl(f"b{k}_heli_ring", cx, cy, zt + 30, zt + 34, r * 0.82, mats["heli"], folder)
    cyl(f"b{k}_heli_in", cx, cy, zt + 34, zt + 38, r * 0.74, mats["trim"], folder)
    for sx_ in (-1, 1):
        box(f"b{k}_heli_h", cx + sx_ * r * 0.2 - r * 0.05, cx + sx_ * r * 0.2 + r * 0.05, cy - r * 0.3, cy + r * 0.3, zt + 38, zt + 41, mats["heli"], folder)
    box(f"b{k}_heli_h2", cx - r * 0.2, cx + r * 0.2, cy - r * 0.04, cy + r * 0.04, zt + 38, zt + 41, mats["heli"], folder)
    HELI[0] += 1


def roof_extras(rng, k, cx, cy, w, d, zt, mats, folder):
    """Water tank on legs and/or a louvred plant screen."""
    r = rng.random()
    if r < 0.4:
        tx, ty = cx + rng.uniform(-w * 0.3, w * 0.3), cy + rng.uniform(-d * 0.3, d * 0.3)
        cyl(f"b{k}_tank", tx, ty, zt + 120, zt + 520, 150, mats["house_c"], folder)
        cone(f"b{k}_tankroof", tx, ty, zt + 520, zt + 640, 165, mats["steel"], folder)
    elif r < 0.65:
        sw, sd = w * rng.uniform(0.3, 0.5), d * rng.uniform(0.3, 0.5)
        sx, sy = cx + rng.uniform(-w * 0.2, w * 0.2), cy + rng.uniform(-d * 0.2, d * 0.2)
        box(f"b{k}_screen", sx - sw / 2, sx + sw / 2, sy - sd / 2, sy + sd / 2, zt, zt + 330, mats["trim"], folder)
        box(f"b{k}_screen_in", sx - sw / 2 + 30, sx + sw / 2 - 30, sy - sd / 2 + 30, sy + sd / 2 - 30, zt + 330, zt + 345, mats["plant"], folder)


TALL = ["glass_blue", "glass_green", "glass_bronze", "glass_gray", "dark", "glass_navy", "glass_teal", "glass_silver",
        "ribbon_white", "ribbon_blue", "grid_stone", "grid_gray", "glass_blue", "glass_gray", "glass_rose", "glass_steel",
        "grid_cream", "ribbon_dark", "concrete_white", "glass_steel"]
LOW = ["brick", "stone", "concrete", "grid_warm", "grid_stone", "ribbon_white", "brick", "stone", "grid_red", "brick_gray",
       "stone_white", "grid_cream", "concrete_white", "brick_gray"]
BASES = ["dark", "stone", "concrete", "brick", "dark", "grid_stone", "stone_white", "brick_gray"]


def building(k, cx, cy, w, d, storeys, mats, rng, folder="City", lean=False, kind=None):
    H = storeys * 400.0
    zt = G + H
    # a ground-floor base in a different material, standing proud of the facade
    bm = mats[rng.choice(BASES)]
    box(f"b{k}_base", cx - w / 2 - 25, cx + w / 2 + 25, cy - d / 2 - 25, cy + d / 2 + 25, BASE, G + (480 if lean else 560), bm, folder)
    cap(k, 8, cx, cy, w + 50, d + 50, G + (480 if lean else 560), mats, folder, 15.0, 40.0, "stone_white")
    if storeys <= 14:
        body = mats[rng.choice(LOW + ["glass_gray"])]
        box(f"b{k}_body", cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2, BASE, zt, body, folder)
        cap(k, 0, cx, cy, w, d, zt, mats, folder, 70.0, 130.0, rng.choice(["stone_white", "concrete_white", "stone"]))
        r = rng.random()
        if r < 0.4 and storeys >= 6:      # penthouse floor set back
            pw, pd = w * rng.uniform(0.5, 0.75), d * rng.uniform(0.5, 0.75)
            px, py = cx + rng.uniform(-1, 1) * (w - pw) * 0.3, cy + rng.uniform(-1, 1) * (d - pd) * 0.3
            box(f"b{k}_pent", px - pw / 2, px + pw / 2, py - pd / 2, py + pd / 2, zt + 60, zt + 460, body, folder)
            cap(k, 1, px, py, pw, pd, zt + 460, mats, folder, 30.0)
            roof_plant(rng, k, px, py, pw, pd, zt + 520, mats, folder, lean)
        elif r < 0.55:                    # flat parapet cap (was a copper cone roof: cartoonish, Dec 11 polish)
            cyl(f"b{k}_roof", cx, cy, zt + 60, zt + 120, min(w, d) * 0.62 * 0.92, mats["copper"], folder)
        else:
            roof_plant(rng, k, cx, cy, w, d, zt + 130, mats, folder, lean)
        if not lean:
            roof_extras(rng, k, cx, cy, w, d, zt + 130, mats, folder)
        return
    ph = min(H * 0.35, rng.choice([1200.0, 1600.0, 2000.0, 2800.0]))
    box(f"b{k}_podium", cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2, BASE, G + ph, mats[rng.choice(LOW)], folder)
    cap(k, 9, cx, cy, w, d, G + ph, mats, folder, 60.0, 110.0, "stone_white")
    kind = kind or rng.choice(["stepped", "stepped", "stepped", "slab", "round", "round", "crown", "twin"])
    if lean and kind == "twin":
        kind = "stepped"
    tmat = rng.choice(TALL)
    z0 = G + ph + 60
    if kind == "stepped":
        tiers = rng.choice([2, 3, 3, 4])
        zs = z0
        cuts = sorted(rng.uniform(0.3, 0.92) for _ in range(tiers - 1)) + [1.0]
        fw, fd, fx_, fy_ = w * rng.uniform(0.7, 0.9), d * rng.uniform(0.7, 0.9), cx, cy
        fx_ += rng.uniform(-1, 1) * (w - fw) * 0.4; fy_ += rng.uniform(-1, 1) * (d - fd) * 0.4
        for i in range(tiers):
            z1 = zs + (zt - zs) * cuts[i]
            m_ = mats[tmat] if (i == 0 or rng.random() < 0.65) else mats[rng.choice(TALL)]
            box(f"b{k}_t{i}", fx_ - fw / 2, fx_ + fw / 2, fy_ - fd / 2, fy_ + fd / 2, z0, z1, m_, folder)
            cap(k, i, fx_, fy_, fw, fd, z1, mats, folder, 40.0)
            if not lean and i == 0 and storeys > 28:      # mechanical-floor band
                zb = z0 + (z1 - z0) * 0.5
                box(f"b{k}_band", fx_ - fw / 2 - 12, fx_ + fw / 2 + 12, fy_ - fd / 2 - 12, fy_ + fd / 2 + 12, zb, zb + 400, mats["trim"], folder)
            z0 = z1 + 60
            nw, nd = fw * rng.uniform(0.68, 0.88), fd * rng.uniform(0.68, 0.88)
            fx_ += rng.uniform(-1, 1) * (fw - nw) * 0.4; fy_ += rng.uniform(-1, 1) * (fd - nd) * 0.4
            fw, fd = nw, nd
        zc = zt + 60
        if storeys > 24 and rng.random() < 0.7:
            spire(k, fx_, fy_, zc, min(fw, fd) * 0.22, rng.uniform(1800, 4500), mats, folder, not lean)
        else:
            roof_plant(rng, k, fx_, fy_, fw, fd, zc, mats, folder, lean)
            if not lean and fw > 600:
                roof_extras(rng, k, fx_, fy_, fw, fd, zc, mats, folder)
    elif kind == "slab":
        sw, sd = w * 0.96, d * 0.36
        yaw_flip = rng.random() < 0.5
        if yaw_flip:
            sw, sd = sd, sw
        ox, oy = rng.uniform(-1, 1) * (w - sw) * 0.5, rng.uniform(-1, 1) * (d - sd) * 0.5
        box(f"b{k}_slab", cx + ox - sw / 2, cx + ox + sw / 2, cy + oy - sd / 2, cy + oy + sd / 2, z0, zt, mats[tmat], folder)
        cap(k, 0, cx + ox, cy + oy, sw, sd, zt, mats, folder)
        # a lower wing at one end, in another material
        wh = z0 + (zt - z0) * rng.uniform(0.3, 0.55)
        if yaw_flip:
            wx0, wx1, wy0, wy1 = cx - w / 2, cx + w / 2, cy + d / 2 - d * 0.4, cy + d / 2
        else:
            wx0, wx1, wy0, wy1 = cx + w / 2 - w * 0.4, cx + w / 2, cy - d / 2, cy + d / 2
        box(f"b{k}_wing", wx0, wx1, wy0, wy1, z0, wh, mats[rng.choice(TALL)], folder)
        if not lean and HELI[0] < 3 and storeys > 30 and min(sw, sd) > 800:
            helipad(k, cx + ox, cy + oy, zt + 60, min(sw, sd) * 0.4, mats, folder)
        else:
            roof_plant(rng, k, cx + ox, cy + oy, sw, sd, zt + 60, mats, folder, lean)
    elif kind == "round":
        r0 = min(w, d) * rng.uniform(0.36, 0.44)
        cyl(f"b{k}_r0", cx, cy, z0, G + H * 0.78, r0, mats[tmat], folder)
        a_ = tag(_spawn(CYL, cx, cy, G + H * 0.78 + 30, r0 / 50 * 1.04, r0 / 50 * 1.04, 0.6, mats["trim"]), f"b{k}_ring", folder)
        cyl(f"b{k}_r1", cx, cy, G + H * 0.78 + 60, zt, r0 * 0.7, mats[tmat], folder)
        if rng.random() < 0.55:
            cyl(f"b{k}_roofcone", cx, cy, zt, zt + 60, r0 * 0.72 * 0.92, mats["copper"], folder)   # flat cap, was a cone
            spire(k, cx, cy, zt + 60, r0 * 0.1, 900, mats, folder, False)
        else:
            ellipsoid(f"b{k}_dome", cx, cy, zt, r0 * 0.7, r0 * 0.7, r0 * 0.5, mats["glass_silver"], folder)
    elif kind == "crown":
        sw, sd = w * rng.uniform(0.74, 0.86), d * rng.uniform(0.74, 0.86)
        mat = mats[rng.choice(["grid_stone", "grid_warm", "ribbon_white", tmat])]
        z1 = G + H * 0.62
        box(f"b{k}_shaft", cx - sw / 2, cx + sw / 2, cy - sd / 2, cy + sd / 2, z0, z1, mat, folder)
        if not lean:                      # corner fins running up the shaft
            for sx_ in (-1, 1):
                for sy_ in (-1, 1):
                    box(f"b{k}_fin", cx + sx_ * sw / 2 - 40, cx + sx_ * sw / 2 + 40, cy + sy_ * sd / 2 - 40, cy + sy_ * sd / 2 + 40,
                        z0, z1, mats["trim"], folder)
        cap(k, 0, cx, cy, sw, sd, z1, mats, folder)
        z0 = z1 + 60
        for i in range(3):
            sw, sd = sw * 0.78, sd * 0.78
            z1 = zt - (zt - z0) * (2 - i) / 3.0 * 0.62 if i < 2 else zt
            box(f"b{k}_c{i}", cx - sw / 2, cx + sw / 2, cy - sd / 2, cy + sd / 2, z0, z1, mat, folder)
            cap(k, i + 1, cx, cy, sw, sd, z1, mats, folder, 30.0)
            z0 = z1 + 60
        spire(k, cx, cy, zt + 60, min(sw, sd) * 0.28, rng.uniform(3000, 6000), mats, folder, not lean)
    else:  # twin towers on one podium with a sky bridge
        tw_, td_ = w * 0.38, d * 0.62
        hts = (zt, G + H * rng.uniform(0.7, 0.88))
        for i, (sx_, top) in enumerate(((-1, hts[0]), (1, hts[1]))):
            tx = cx + sx_ * w * 0.28
            box(f"b{k}_tw{i}", tx - tw_ / 2, tx + tw_ / 2, cy - td_ / 2, cy + td_ / 2, z0, top, mats[tmat if i == 0 else rng.choice(TALL)], folder)
            cap(k, i, tx, cy, tw_, td_, top, mats, folder)
            roof_plant(rng, k + 1000 * (i + 1), tx, cy, tw_, td_, top + 60, mats, folder, True)
        zb = G + H * 0.55
        box(f"b{k}_bridge", cx - w * 0.28, cx + w * 0.28, cy - td_ * 0.22, cy + td_ * 0.22, zb, zb + 500, mats["glass_silver"], folder)


def landmark(k, kind, cx, cy, mats, folder="City"):
    """One-off supertall towers that anchor the skyline."""
    if kind == "twist":
        n, hseg, s0 = 22, 1500.0, 2700.0
        for i in range(n):
            s = s0 * (1.0 - 0.45 * (i / n) ** 1.3)
            box(f"b{k}_tw{i}", cx - s / 2, cx + s / 2, cy - s / 2, cy + s / 2, G + 600 + i * hseg, G + 600 + (i + 1) * hseg + 30, mats["glass_silver" if i % 2 else "glass_teal"], folder, 3.6 * i)
        box(f"b{k}_base", cx - 2200, cx + 2200, cy - 2200, cy + 2200, BASE, G + 600, mats["dark"], folder)
        spire(k, cx, cy, G + 600 + n * hseg, 220, 5500, mats, folder, False)
    elif kind == "needle":
        cyl(f"b{k}_shaft", cx, cy, BASE, G + 26000, 420, mats["concrete"], folder)
        for j, zz in enumerate((19000, 21000)):
            cyl(f"b{k}_pod{j}", cx, cy, G + zz, G + zz + 1100, 1700 - j * 500, mats["dark"], folder)
        ellipsoid(f"b{k}_ball", cx, cy, G + 26500, 1500, 1500, 1500, mats["glass_silver"], folder)
        cone(f"b{k}_mast", cx, cy, G + 27500, G + 36000, 160, mats["steel"], folder)
        for sx_, sy_ in ((-1, -1), (1, -1), (1, 1), (-1, 1)):    # three legs and a foot
            box(f"b{k}_foot", cx + sx_ * 520 - 150, cx + sx_ * 520 + 150, cy + sy_ * 520 - 150, cy + sy_ * 520 + 150, BASE, G + 3500, mats["concrete"], folder)
    elif kind == "deco":
        w = 3000.0
        z0 = G
        mat = mats["grid_stone"]
        for i, (f, hh) in enumerate(((1.0, 6000.0), (0.82, 7000.0), (0.64, 6500.0), (0.46, 5000.0), (0.3, 3500.0))):
            s = w * f
            box(f"b{k}_t{i}", cx - s / 2, cx + s / 2, cy - s / 2, cy + s / 2, z0 - (600 if i == 0 else 0), z0 + hh, mat if i != 3 else mats["grid_warm"], folder)
            cap(k, i, cx, cy, s, s, z0 + hh, mats, folder, 50.0)
            z0 += hh + 60
        spire(k, cx, cy, z0, 380, 7500, mats, folder, True)
    elif kind == "glasscone":
        r0 = 1900.0
        cyl(f"b{k}_a", cx, cy, BASE, G + 20000, r0, mats["glass_navy"], folder)
        cyl(f"b{k}_b", cx, cy, G + 20060, G + 28000, r0 * 0.72, mats["glass_navy"], folder)
        cyl(f"b{k}_ring", cx, cy, G + 20000, G + 20060, r0 * 1.06, mats["trim"], folder)
        cone(f"b{k}_c", cx, cy, G + 28000, G + 33500, r0 * 0.74, mats["glass_silver"], folder)
        cone(f"b{k}_s", cx, cy, G + 33500, G + 38000, 90, mats["steel"], folder)


def city(mats):
    rng = random.Random(7)
    lots = []
    for i in range(-9, 8):
        cx = -8400.0 + 4800.0 * i
        for j in range(-8, 8):
            cy = 4800.0 * j
            lot = (cx - 1900, cx + 1900, cy - 1900, cy + 1900)
            dist = math.hypot(cx, cy)
            if dist > 36000 or any(overlap(lot, r_, 300) for r_ in RES):
                continue
            if lot[1] > -9800 and abs(cy + 400) < max(0.0, (max(cx, -9000.0) + 9000.0)) * 1.0 + 3000:
                continue
            if dist > 26000 and rng.random() < 0.4:
                continue
            if rng.random() < 0.08:
                continue
            lots.append((cx, cy, dist))
    n = 0
    marks = {}
    for kind, (tx, ty) in (("deco", (-8400, 9600)), ("twist", (-8400, 19200)), ("glasscone", (-8400, 28800)),
                           ("needle", (10800, -14400)), ("deco2", (20400, -19200)), ("twist2", (15600, -24000))):
        best = min(range(len(lots)), key=lambda q: math.hypot(lots[q][0] - tx, lots[q][1] - ty), default=None)
        if best is not None and math.hypot(lots[best][0] - tx, lots[best][1] - ty) < 6000 and best not in marks:
            marks[best] = kind.rstrip("2")
    for q, (cx, cy, dist) in enumerate(lots):
        if q in marks:
            landmark(n, marks[q], cx, cy, mats)
            n += 1
            continue
        near = dist < 14000
        top = 24 if near else 64
        storeys = int(min(top, max(7, rng.gauss(24 if not near else 14, 15))))
        if rng.random() < 0.18:
            storeys = rng.randint(6, 12)
        if dist > 20000 and storeys < 20 and rng.random() < 0.7:
            storeys += rng.randint(8, 24)
        w, d = rng.uniform(2600, 3500), rng.uniform(2600, 3500)
        ox, oy = rng.uniform(-150, 150), rng.uniform(-150, 150)
        box(f"lot_plinth{n}", cx - 1960, cx + 1960, cy - 1960, cy + 1960, GZ - 20, G + 14, mats["pave_light"], "Ground")
        if storeys <= 10 and rng.random() < 0.5:   # two smaller buildings on the lot
            building(n, cx - 900 + ox, cy + oy, w * 0.5, d * 0.9, storeys, mats, rng)
            building(n + 500, cx + 900 + ox, cy + oy, w * 0.5, d * 0.9, rng.randint(5, 14), mats, rng)
        else:
            building(n, cx + ox, cy + oy, w, d, storeys, mats, rng)
        n += 1
    L.append(f"city: {n} lots, landmarks {sorted(marks.values())}")
    return n


def roads(mats):
    n = 0
    for i in range(-9, 8):
        x = -8400.0 + 4800.0 * i + 2400.0
        for p0, p1 in clip(-36000.0, 36000.0, [(r_[2], r_[3]) for r_ in RES if r_[0] - 600 < x < r_[1] + 600]):
            rect(f"road_x{n}", x - 600, x + 600, p0, p1, -3798.6, mats["asphalt"], "Ground")
            n += 1
    for j in range(-8, 8):
        y = 4800.0 * j + 2400.0
        for p0, p1 in clip(-52000.0, 36000.0, [(r_[0], r_[1]) for r_ in RES if r_[2] - 600 < y < r_[3] + 600]):
            rect(f"road_y{n}", p0, p1, y - 600, y + 600, -3798.6, mats["asphalt"], "Ground")
            n += 1
    rect("road_bay_drive", 6100.0, 24000.0, -11900.0, -10300.0, -3798.6, mats["asphalt"], "Ground")
    L.append(f"roads: {n + 1}")


def ground(mats):
    folder = "Ground"
    rect("ground_west", -52000.0, -5560.0, -40000.0, 40000.0, GZ, mats["pave"], folder)
    rect("ground_mid", -3290.0, 6500.0, -40000.0, 6500.0, GZ, mats["pave"], folder)
    rect("ground_south", 6500.0, 30000.0, -40000.0, -9000.0, GZ, mats["pave"], folder)
    rect("ground_nw", -3290.0, -2500.0, 6500.0, 40000.0, GZ, mats["pave"], folder)
    # waterfront plaza beside the tower and the bayfront lawn
    rect("plaza_east", 1560.0, 5600.0, -3400.0, 5600.0, -3799.0, mats["pave_light"], folder)
    rect("plaza_north", -2500.0, 1560.0, 3400.0, 5600.0, -3799.0, mats["pave_light"], folder)
    rect("plaza_gap", -3000.0, 5600.0, -3900.0, -3400.0, -3799.0, mats["pave_light"], folder)
    rect("lawn", -3000.0, 5600.0, -12400.0, -3900.0, -3799.0, mats["grass"], folder)
    rect("lawn_north", -3290.0, -2500.0, 5600.0, 30000.0, -3799.0, mats["grass"], folder)
    L.append("ground planes and lawn")


def water(mats):
    folder = "Water"
    rect("water_A", WATER_A[0], WATER_A[1], WATER_A[2], WATER_A[3], WZ, mats["water"], folder)
    rect("water_B", WATER_B[0], WATER_B[1], WATER_B[2], WATER_B[3], WZ, mats["water"], folder)
    L.append("water: 2 planes out to 4 km")


def railing(label, x0, y0, x1, y1, z, mats, folder, step=300.0, bt=None):
    """Posts every `step` along a straight line plus two rails. With a Batch the posts become instances."""
    length = math.hypot(x1 - x0, y1 - y0)
    n = max(1, int(length // step))
    for i in range(n + 1):
        t = i / n
        if bt is not None:
            bt.cyl("posts", x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z, z + 105, 3.5, mats["steel"])
        else:
            cyl(f"{label}_post{i}", x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z, z + 105, 3.5, mats["steel"], folder)
    for hz in (95.0, 55.0):
        if abs(x1 - x0) > abs(y1 - y0):
            box(f"{label}_rail{int(hz)}", x0, x1, y0 - 2.5, y0 + 2.5, z + hz, z + hz + 4, mats["steel"], folder)
        else:
            box(f"{label}_rail{int(hz)}", x0 - 2.5, x0 + 2.5, y0, y1, z + hz, z + hz + 4, mats["steel"], folder)


def shore(mats):
    f = "Shore"
    bt = Batch(f, "shore")      # posts, bollards, palms, rocks and piles: one instanced actor per kind
    # each bank: a stone sea wall block down into the water, a plank deck on top, and 2 steps down to the land
    banks = {"west": (5600, 6500, -9900, 6500), "north": (-3290, 5600, 5600, 6500), "nw": (-3290, -2500, 6500, 30000),
             "south": (6500, 24000, -9900, -9000)}
    for nm, (x0, x1, y0, y1) in banks.items():
        box(f"wall_{nm}", x0, x1, y0, y1, -3950, DECK, mats["wall"], f)
        rect(f"deck_{nm}", x0, x1, y0, y1, DECK + 0.6, mats["wood"], f)
    for k, z in enumerate((DECK - 33, DECK - 66)):
        o = 80 * (k + 1)
        box(f"steps_west{k}", 5600 - o, 5600 - o + 80, -9900, 5600, G, z, mats["pave_light"], f)
        box(f"steps_north{k}", -2500, 5600 - o, 5600 - o, 5600 - o + 80, G, z, mats["pave_light"], f)
        box(f"steps_south{k}", 6500, 24000, -9900 - o, -9900 - o + 80, G, z, mats["pave_light"], f)
    # a stone coping line along every water edge (pale, proud of the deck), with bollards on the long quays
    for nm, (x0, x1, y0, y1) in (("west", (6440, 6500, -9900, 6500)), ("north", (-3290, 6500, 6440, 6500)),
                                 ("nw", (-2560, -2500, 6500, 30000)), ("south", (6500, 24000, -9060, -9000))):
        box(f"coping_{nm}", x0, x1, y0, y1, DECK, DECK + 22, mats["stone_white"], f)
    for i, yb in enumerate(range(-9000, 6200, 1900)):
        bt.cyl("bollards", 6460.0, float(yb), DECK, DECK + 45, 9, mats["steel"])
    # railings along the water edges
    railing("rail_west", 6485, -9900, 6485, 6485, DECK, mats, f, bt=bt)
    railing("rail_north", -2500, 6485, 6485, 6485, DECK, mats, f, bt=bt)
    railing("rail_nw", -2515, 6500, -2515, 12000, DECK, mats, f, bt=bt)
    railing("rail_south", 6500, -9015, 24000, -9015, DECK, mats, f, bt=bt)
    # palms along the promenade
    palm = "/Game/Exterior/Props/SM_ext_palm"
    rng = random.Random(3)
    k = 0
    for y in range(-8200, 5400, 780):
        bt.add("palms", palm, [], xform(5300.0, float(y), G, rng.uniform(0, 360), rng.uniform(0.95, 1.2))); k += 1
    for x in range(-2000, 5200, 780):
        bt.add("palms", palm, [], xform(float(x), 5350.0, G, rng.uniform(0, 360), rng.uniform(0.95, 1.2))); k += 1
    for x in range(7000, 23000, 900):
        bt.add("palms", palm, [], xform(float(x), -10400.0, G, rng.uniform(0, 360), rng.uniform(0.95, 1.2))); k += 1
    # rock beach strip by the west deck's south end
    for i in range(70):
        x = 6560 + rng.uniform(0, 380) + (i % 7) * 20
        y = rng.uniform(-9900, -6200)
        s = rng.uniform(40, 130)
        bt.ell("rocks", x, y, WZ - 5, s * rng.uniform(0.9, 1.6), s * rng.uniform(0.9, 1.5), s * rng.uniform(0.5, 0.9), mats["rock"], rng.uniform(0, 180))
    # piers
    for name, py, ln in (("pier1", 1700.0, 4200.0), ("pier2", -4300.0, 3400.0)):
        box(f"{name}_deck", 6500, 6500 + ln, py - 200, py + 200, DECK - 25, DECK, mats["wood"], f)
        for i in range(0, int(ln // 500) + 1):
            for yy in (py - 190, py + 190):
                bt.cyl("piles", 6600 + i * 500, yy, -4100, DECK - 25, 14, mats["steel"])
        railing(f"{name}_rail_a", 6500, py - 195, 6500 + ln, py - 195, DECK, mats, f, 400, bt=bt)
        railing(f"{name}_rail_b", 6500, py + 195, 6500 + ln, py + 195, DECK, mats, f, 400, bt=bt)
    ka, ni = bt.flush()
    L.append(f"shore: decks, sea walls, steps, railings, piers; {ni} posts / bollards / palms / rocks / piles in {ka} instanced actors")


QUAD = [None]
WAKE_CARDS = False      # off: the generated card has no material slot, so its translucent wake is not drawn (see build_mesh)


def boat(label, x, y, yaw, length, mats, folder="Boats", cabin=True, wake=False):
    r = length / 2
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    ellipsoid(f"{label}_hull", x - c * r * 0.15, y - s * r * 0.15, WZ + r * 0.02, r * 0.85, r * 0.27, r * 0.15, mats["white"], folder, yaw)
    ellipsoid(f"{label}_bow", x + c * r * 0.62, y + s * r * 0.62, WZ + r * 0.07, r * 0.45, r * 0.15, r * 0.11, mats["white"], folder, yaw)
    ellipsoid(f"{label}_stripe", x - c * r * 0.15, y - s * r * 0.15, WZ + r * 0.04, r * 0.86, r * 0.275, r * 0.045, mats["boat_glass"], folder, yaw)
    if wake and WAKE_CARDS:   # under way: one soft wake card, its apex at the bow, 4x the hull long
        ln = length * 4.2
        bx, by = x + c * r * 0.95, y + s * r * 0.95
        q = mesh_actor(QUAD[0], f"{label}_wake", folder, [mats["wake"]], bx - c * ln / 2, by - s * ln / 2, WZ + 3.0, yaw, False)
        q.set_actor_scale3d(unreal.Vector(ln / 100, ln * 0.8 / 100, 1.0))
    if cabin:
        cx, cy = x - c * r * 0.25, y - s * r * 0.25
        box(f"{label}_cabin", cx - r * 0.3, cx + r * 0.3, cy - r * 0.15, cy + r * 0.15, WZ + r * 0.12, WZ + r * 0.3, mats["white"], folder, yaw)
        box(f"{label}_glass", cx - r * 0.1, cx + r * 0.32, cy - r * 0.155, cy + r * 0.155, WZ + r * 0.18, WZ + r * 0.26, mats["boat_glass"], folder, yaw)
        box(f"{label}_top", cx - r * 0.32, cx + r * 0.2, cy - r * 0.16, cy + r * 0.16, WZ + r * 0.3, WZ + r * 0.33, mats["white"], folder, yaw)


def boats(mats):
    rng = random.Random(5)
    # a 1 m card with u along +x (0 at the back, 1 at the front) for the wakes
    if WAKE_CARDS:
        QUAD[0] = build_mesh("SM_Bay_Quad", [(-50, -50, 0), (50, -50, 0), (50, 50, 0), (-50, 50, 0)], [(0, 0), (1, 0), (1, 1), (0, 1)],
                             [("wake", [(0, 1, 2), (0, 2, 3)])], [mats["wake"]])
    bt = Batch("Boats", "ship")
    for i, (x, y, yaw, ln) in enumerate([(7000, 2000, 0, 1300), (7900, 1400, 0, 900), (8800, 2000, 0, 1100), (7300, -4500, 0, 1500),
                                         (8400, -3800, 0, 800), (9300, -4700, 0, 1000), (10500, 6900, 90, 1200),
                                         (13000, 3500, 40, 2200), (16500, -2500, 75, 1800), (19000, 11000, 20, 2600)]):
        boat(f"boat{i}", x, y, yaw, ln, mats, wake=i >= 6)     # the six at the piers are moored: no wake
    # a cargo ship out in the bay mouth
    sx, sy, yaw = 60000.0, 42000.0, 28.0
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    box("ship_hull", sx - 16000, sx + 16000, sy - 2200, sy + 2200, WZ - 300, WZ + 1500, mats["hull_dark"], "Boats", yaw)
    for r_ in range(3):
        for q in range(14):
            lx = -13000 + q * 1900
            ox, oy = sx + c * lx - s * (r_ - 1) * 1250, sy + s * lx + c * (r_ - 1) * 1250
            hh = rng.choice((0, 1, 1, 2))
            mat = rng.choice([mats["blue_c"], mats["red_c"], mats["gray_c"]])
            bt.box("cont_" + mat.get_name()[-4:].strip("_"), ox - 900, ox + 900, oy - 600, oy + 600, WZ + 1500, WZ + 1500 + 260 * (1 + hh), mat, yaw)
    bx, by = sx + c * 14500, sy + s * 14500
    box("ship_bridge", bx - 600, bx + 600, by - 1800, by + 1800, WZ + 1500, WZ + 3400, mats["white"], "Boats", yaw)
    bt.flush()
    L.append(f"boats: 6 moored, 4 under way (wake cards {'on' if WAKE_CARDS else 'off'}), 1 cargo ship")


def far_shore(mats):
    f = "FarShore"
    rng = random.Random(21)
    for name, r_ in (("e", FAR_E), ("n", FAR_N)):
        box(f"slab_{name}", r_[0], r_[1], r_[2], r_[3], -4100, -3740, mats["wall"], f)
        # low beach apron around the slab so it does not end in a hard wall
        box(f"apron_{name}", r_[0] - 600, r_[1] + 600, r_[2] - 600, r_[3] + 600, -4100, -3746, mats["rock"], f)
    # skyline: tall in the middle, low at the edges, one landmark each
    k = 1000
    for name, r_, landmark_kind in (("e", FAR_E, "glasscone"), ("n", FAR_N, "deco")):
        x0, x1, y0, y1 = r_
        na, nb = (4, 6) if name == "e" else (6, 4)
        cw, cd = (x1 - x0) / na, (y1 - y0) / nb
        for a in range(na):
            for b in range(nb):
                cx, cy = x0 + cw * (a + 0.5) + rng.uniform(-150, 150), y0 + cd * (b + 0.5) + rng.uniform(-150, 150)
                if rng.random() < 0.12:
                    continue
                mid = 1.0 - max(abs((a + 0.5) / na - 0.5), abs((b + 0.5) / nb - 0.5)) * 2        # 1 centre, 0 edge
                if a == na // 2 and b == nb // 2 - 1 + (name == "n"):
                    landmark(k, landmark_kind, cx, cy, mats, f); k += 1
                    continue
                st = int(6 + mid * rng.uniform(14, 60)) if mid > 0.2 else rng.randint(5, 14)
                building(k, cx, cy, rng.uniform(cw * 0.55, cw * 0.8), rng.uniform(cd * 0.55, cd * 0.8), st, mats, rng, f, lean=True); k += 1
    L.append(f"far shore: {k - 1000} buildings")


LAND_EDGE = 100300.0      # the level's landscape is a 2 km square; samples beyond it reuse the edge height


def coast(mats):
    """The far coast: ONE terrain mesh (a polar grid around the tower, 0.5 degrees x 80 rings, 410 m - 2.5 km out) that
    covers the level's own landscape hills. Each vertex takes the landscape height under it (line trace) plus a margin,
    then fractal mountains are added that grow with distance: low wooded foothills at the water, taller broken ridges and
    a few peaks behind. Where the landscape is under water the mesh dives under it too, so the shoreline is the real one.
    The mesh is unlit (its material bakes the sun and the haze) and casts no shadow, so it can never shade the bay."""
    world = unreal.EditorLevelLibrary.get_editor_world()
    ign = [a for a in ea.get_all_level_actors() if "HLOD" in a.get_class().get_name() or a.get_actor_label().startswith(P)]
    TT = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1

    def land(x, y):
        x, y = max(-LAND_EDGE, min(LAND_EDGE, x)), max(-LAND_EDGE, min(LAND_EDGE, y))
        res = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, 60000), unreal.Vector(x, y, -20000), TT, False, ign,
                                                      unreal.DrawDebugTrace.NONE, True)
        hit = res[1] if isinstance(res, tuple) else res
        if hit is None:
            return G
        t = hit.to_tuple()
        if t[10] is None or "Landscape" not in t[10].get_class().get_name():
            return G
        return t[4].z

    A0, A1, DA = -44.0, 184.0, 0.5
    NA = int((A1 - A0) / DA) + 1
    NR, R0, R1 = 80, 41000.0, 250000.0
    rad = [R0 * (R1 / R0) ** (k / (NR - 1)) for k in range(NR)]
    cs = [(math.cos(math.radians(A0 + j * DA)), math.sin(math.radians(A0 + j * DA))) for j in range(NA)]
    Lz = [[land(r * c, r * s_) for (c, s_) in cs] for r in rad]
    verts, uvs, Tz = [], [], []
    for k, r in enumerate(rad):
        row = []
        env = sstep(50000.0, 118000.0, r)
        env2 = sstep(44000.0, 62000.0, r)
        back = 1.0 - 0.65 * sstep(205000.0, 250000.0, r)
        for j, (c, s_) in enumerate(cs):
            x, y = r * c, r * s_
            nb = [Lz[kk][jj] for kk in (k - 1, k, k + 1) if 0 <= kk < NR for jj in (j - 1, j, j + 1) if 0 <= jj < NA]
            lc, lmin = max(nb), min(nb)
            on = sstep(WZ - 80.0, WZ, lc)                       # 1 where the landscape is out of the water
            base = lc + on * (160.0 + 0.5 * (lc - lmin)) - 320.0 * (1.0 - on)
            # mountains: domain-warped ridged noise, massifs and passes along the range, rougher foothills
            wx_ = x + 14000.0 * (fbm(x / 52000.0, y / 52000.0, 2, 91) - 0.5)
            wy_ = y + 14000.0 * (fbm(x / 52000.0 + 7.7, y / 52000.0 + 3.1, 2, 57) - 0.5)
            big = fbm(wx_ / 78000.0, wy_ / 78000.0, 4, 11, True)
            massif = 0.22 + 0.95 * sstep(0.28, 0.75, fbm(x / 150000.0 + 2.2, y / 150000.0 + 5.4, 2, 33))
            p_ = env * back * massif * (big ** 1.4) * 14000.0
            p_ += env2 * (1500.0 + 2200.0 * env) * fbm(x / 9000.0, y / 9000.0, 3, 71)
            p_ += env2 * 700.0 * fbm(x / 2600.0, y / 2600.0, 2, 5, True)
            z = base + on * p_
            edge = min(sstep(A0, A0 + 7.0, A0 + j * DA), 1.0 - sstep(A1 - 7.0, A1, A0 + j * DA))
            z = z * edge + (Lz[k][j] - 250.0) * (1.0 - edge)       # the two ends of the arc sink into the landscape
            row.append(z)
            verts.append((x, y, z))
            uvs.append((x / 20000.0, y / 20000.0))
        Tz.append(row)
    tris = []
    for k in range(NR - 1):
        for j in range(NA - 1):
            a, b, c, d = k * NA + j, (k + 1) * NA + j, (k + 1) * NA + j + 1, k * NA + j + 1
            tris.extend([(a, b, c), (a, c, d)])
    sm = build_mesh("SM_Bay_CoastTerrain", verts, uvs, [("coast", tris)], [mats["coast"]])
    a = mesh_actor(sm, "coast_terrain", "Coast", [mats["coast"]], shadow=False)
    hi = max(max(r_) for r_ in Tz)
    # a few houses on the first slopes above the beach: the scale cue that makes the hills read as far away
    rng = random.Random(9)
    bt = Batch("Coast", "coast")
    ok_ = {(k, j) for k in range(2, 24) for j in range(30, NA - 30) if 200.0 < Tz[k][j] - WZ < 2400.0}
    centres = sorted(ok_)
    rng.shuffle(centres)
    nh = 0
    used = set()
    for vk, vj in centres[:9]:                      # nine small villages rather than an even scatter
        for _ in range(rng.randint(9, 20)):
            k, j = vk + rng.randint(-3, 3), vj + rng.randint(-9, 9)
            if (k, j) not in ok_ or (k, j) in used:
                continue
            used.add((k, j))
            r, (c, s_) = rad[k], cs[j]
            w, d_, h_ = rng.uniform(600, 1100), rng.uniform(450, 750), rng.uniform(300, 520)
            key = rng.choice(["coast_house_a", "coast_house_a", "coast_house_b", "coast_house_c"])
            bt.add(key, CUBE, [mats[key]], xform(r * c, r * s_, Tz[k][j] + h_ / 2 - 120.0, A0 + j * DA + rng.uniform(-25, 25), w / 100, d_ / 100, h_ / 100), False)
            nh += 1
    bt.flush()
    L.append(f"coast: terrain {NA}x{NR} verts, {len(tris)} tris, top {hi - WZ:.0f} cm over the water, {nh} houses, "
             f"slots {len(sm.static_materials)}")


def streetlight(bt, x, y, yaw, mats, h=900.0, arm=180.0):
    """A pole with a short arm and a lamp head; the arm points along +yaw. Instanced."""
    bt.cyl("lamp_poles", x, y, G, G + h, 9, mats["lamp"])
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    bt.box("lamp_heads", x + c * arm - 55, x + c * arm + 55, y + s * arm - 30, y + s * arm + 30, G + h, G + h + 18, mats["lamp"], yaw)


def tree(bt, x, y, rng, mats, s=1.0):
    h = rng.uniform(260, 380) * s
    bt.cyl("trunks", x, y, G, G + h, 14 * s, mats["trunk"])
    r = rng.uniform(170, 260) * s
    lk = rng.choice(["leaf", "leaf2"])
    bt.ell("crowns_" + lk, x, y, G + h + r * 0.45, r, r, r * 0.85, mats[lk], rng.uniform(0, 90))
    if rng.random() < 0.6:
        bt.ell("crowns_leaf2", x + rng.uniform(-60, 60), y + rng.uniform(-60, 60), G + h + r * 1.0, r * 0.7, r * 0.7, r * 0.6, mats["leaf2"])


def car(bt, x, y, yaw, mats, rng):
    c = rng.choice(["car_w", "car_k", "car_r", "car_b", "car_s", "car_s", "car_k", "car_w", "car_y"])
    cs, sn = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    z = GZ + 22
    bt.box("body_" + c, x - 215, x + 215, y - 90, y + 90, z, z + 62, mats[c], yaw)
    ex, ey = x - cs * 20, y - sn * 20
    bt.box("cabs", ex - 115, ex + 115, ey - 80, ey + 80, z + 62, z + 118, mats["tire"], yaw)


def street_detail(mats):
    rng = random.Random(33)
    n0 = len(touched)
    bs, btr, bc = Batch("Street", "street"), Batch("Trees", "trees"), Batch("Cars", "cars")
    # waterfront lamps along the two decks, and street lamps on both kerbs of the main street
    k = 0
    for y in range(-8400, 6000, 1500):
        streetlight(bs, 6180.0, float(y), 0.0, mats, 800.0, -160.0); k += 1
    for x in range(-1800, 6000, 1500):
        streetlight(bs, float(x), 6180.0, 90.0, mats, 800.0, -160.0); k += 1
    # trees in the bayfront lawn
    k = 0
    for i in range(34):
        x, y = rng.uniform(-2300, 4800), rng.uniform(-12000, -4600)
        tree(btr, x, y, rng, mats, rng.uniform(0.9, 1.3)); k += 1
    for i in range(10):
        tree(btr, -2900.0 + rng.uniform(-100, 100), 7000.0 + i * 1500, rng, mats); k += 1
    # promenade along the north-west bank and the south bank: palms, trees and lamps
    palm = "/Game/Exterior/Props/SM_ext_palm"
    k = 0
    for y in range(7000, 29000, 1500):
        streetlight(bs, -2780.0, float(y), 180.0, mats, 800.0, 160.0)
        btr.add("palms", palm, [], xform(-2900.0, float(y) + 700.0, G, rng.uniform(0, 360), rng.uniform(0.95, 1.2))); k += 1
    for x in range(7000, 23500, 1500):
        streetlight(bs, float(x), -9250.0, 90.0, mats, 800.0, 160.0)
        tree(btr, float(x) + 700.0, -10300.0, rng, mats, 0.9); k += 1
    # street trees and lamps along the city's streets: not in the tower's clear zone, not on the plazas or the water
    def blocked(x, y):
        if any(r_[0] - 700 < x < r_[1] + 700 and r_[2] - 700 < y < r_[3] + 700 for r_ in RES):
            return True
        return x > -9800 and abs(y + 400) < max(0.0, (max(x, -9000.0) + 9000.0)) + 3000
    spots = []
    for i in range(-9, 8):
        xr = -8400.0 + 4800.0 * i + 2400.0
        for yy in range(-24000, 28000, 1800):
            spots.append((xr + (520 if (yy // 1800) % 2 else -520), float(yy)))
    for j in range(-8, 8):
        yr = 4800.0 * j + 2400.0
        for xx in range(-40000, 24000, 1800):
            spots.append((float(xx), yr + (520 if (xx // 1800) % 2 else -520)))
    spots = [(x, y) for x, y in spots if not blocked(x, y) and math.hypot(x, y) < 24000]
    rng.shuffle(spots)
    nt = 0
    for x, y in spots[:70]:
        if nt % 3 == 2:
            streetlight(bs, x, y, 0.0, mats, 800.0, 150.0)
        else:
            tree(btr, x, y, rng, mats, 0.75)
        nt += 1
    # cars: a few on the bay drive and on the cross streets west of the street's clear zone
    k = 0
    k = 0
    for yy in (-11250.0, -11050.0):
        x = rng.uniform(6500, 8000)
        while x < 22000:
            car(bc, x, yy, 0.0 if yy < -11100 else 180.0, mats, rng); k += 1
            x += rng.uniform(1200, 3200)
    for j in (-1, 0, 1):
        yy = 4800.0 * j + 2400.0
        for lane in (-300.0, 300.0):
            x = rng.uniform(-30000, -24000)
            while x < -6200 and k < 400:
                if not (-10200 < x < -5200):       # not in the street's clear zone
                    car(bc, x, yy + lane, 0.0 if lane < 0 else 180.0, mats, rng); k += 1
                x += rng.uniform(1500, 4500)
    ni = sum(b_.flush()[1] for b_ in (bs, btr, bc))
    L.append(f"street detail: {ni} instances in {len(touched) - n0} instanced actors ({k} cars)")



# ------------------------------------------------------------------ run
ONLY = [x for x in os.environ.get("BAY_ONLY", "").split(",") if x]   # dev aid: rebuild only these stages (folders), e.g. "Coast,City"


def clear():
    def doomed(a):
        lab = a.get_actor_label()
        if ONLY:
            return lab.startswith(P) and str(a.get_folder_path()).split("/")[-1] in ONLY
        return lab.startswith(P) or lab.startswith("ext_tower")
    gone = [a.get_actor_label() for a in ea.get_all_level_actors() if doomed(a)]
    for a in list(ea.get_all_level_actors()):
        if doomed(a):
            ea.destroy_actor(a)
    L.append(f"destroyed {len(gone)}: " + ",".join(sorted(x for x in gone if x.startswith('ext_tower'))))


def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    import time
    t0 = time.time()
    clear()
    mats = build_materials()
    L.append(f"  ({time.time() - t0:.0f} s clear + materials)")
    stages = (("Coast", coast), ("Ground", ground), ("Ground", roads), ("Water", water), ("Shore", shore), ("Boats", boats),
              ("Street", street_detail), ("FarShore", far_shore), ("City", city))
    for folder, fn in stages:
        if not ONLY or folder in ONLY:
            t1 = time.time()
            fn(mats)
            L.append(f"  ({time.time() - t1:.0f} s)")
    L.append(f"made {len(touched)} actors in {time.time() - t0:.0f} s")


try:
    run()
except Exception as e:   # noqa: BLE001
    import traceback
    L.append(f"FAILED: {e} {traceback.format_exc()[-1200:]}")
unreal.log("MCPBAY " + " | ".join(L))
try:
    with open(os.path.join(PROJECT, "Scripts", "tower_city_bay.log.txt"), "w", encoding="utf-8") as _f:
        _f.write(chr(10).join(L))
except Exception:  # noqa: BLE001
    pass
