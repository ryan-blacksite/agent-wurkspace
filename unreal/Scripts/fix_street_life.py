"""Job 343 `fix_kp_street_life`: River Walk keep-out fix on `street_life.py` (base: main).

Ryan (Dec 13, SWARM.md row 339, word for word): "River Walk keep-out: no trees or
palms in the river channel, walkways or inlet, and nothing on Bay Drive where the road
bridge lands".

SWARM.md rows 342-347, word for word: "Each hands in `fix_<script>.py`: a copy of that
script from main whose only change is, at every point where it places a tree, palm,
shrub or planting, `import rw_keepout as RWK` and skip the spot when
`RWK.rw_keepout(x, y)` is True, counting the skips and logging the total. Keep the
original's prefix, folder, seeds and everything else the same. Bridget moves each over
its original on merge."

This file is that copy of job 19 `street_life.py` from main. The ONLY change is the
keep-out check below: at every point where it places a tree, palm, shrub or planting
(the promenade tree row, the median palms, the long planters, the cafe hedge
planters and the seating pockets) it skips the spot when `RWK.rw_keepout(x, y)` is
True, and logs the total. Prefix (`lifex_`), folder (`City/StreetLife`), seeds and
everything else are unchanged. Bridget moves this over `street_life.py` on merge;
the PC re-runs it under job 341.

Original job 19 `street_life`: dress the Paseo promenade and its median so the street
feels busy and festive. Ryan (Dec 9): "This whole city is going to be like dubai ...
just way better! Think the coolest downtown areas in the world." His street photos:
an upscale downtown promenade at dusk, warm light everywhere, palms and trees, cafe
tables, market stalls, string lights.
SWARM.md job 19: "The Paseo promenade (PASEO_WALK) and median: patterned pavers,
bollards, slim modern light poles with a warm glow, palms and canopy trees wrapped in
string lights, string lights overhead between poles, cafe tables and chairs with
umbrellas, a few market stalls with awnings, planters, benches. Busy and festive,
like the photos."

Run in the live editor (no save here: Bridget saves):
    py "Scripts/fix_street_life.py"
Log: fix_street_life.txt next to this script.
Safe to re-run: it destroys every actor labelled `lifex_*` first, then rebuilds. It
removes nothing else. It hides nothing, and moves, re-materials or edits nothing
that isn't its own.
Needs `unreal/Scripts/city_plan.py` and `unreal/Scripts/rw_keepout.py` (both
import-safe) from this folder. Uses the palm from tower_exterior.py
(/Game/Exterior/Props/SM_ext_palm) when it exists, and builds a stand-in palm when
it does not.

Layout (cm; promenade x -7330 (shopfronts) .. -5330 (kerb), y -37500 .. 25500; ground
G = -3800, job 15's sidewalk top is about -3788):
(same as street_life.py on main: herringbone paver field with granite borders and
bluestone bands, bronze inlay lines; cafe clusters, stalls and bench-and-planter
pockets x -7230 .. -6450; festoon posts x -6450; palms and canopy trees x -6100;
light poles x -5700; bollards x -5420; median palms and twin-arm poles x -4330;
string-light runs pole to pole, post to pole and across the carriageway, plus helix
wraps on every trunk. Full detail in street_life.py.)
Labels `lifex_*`, folder City/StreetLife, new assets in /Game/City/StreetLife.
"""
import math
import os
import random
import struct
import sys
import zlib

import unreal

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else None
if HERE and HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_plan as CP  # noqa: E402
import rw_keepout as RWK  # noqa: E402 -- import-safe: defines rw_keepout(), audits only as __main__

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
L = []
P = "lifex_"
FOLDER = "City/StreetLife"
GAME = "/Game/City/StreetLife"
TEXD = GAME + "/Textures"
PROJECT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
SRC = os.path.join(PROJECT, "SourceArt", "StreetLife")
CUBE, CYL, SPHERE, CONE = ("/Engine/BasicShapes/Cube", "/Engine/BasicShapes/Cylinder", "/Engine/BasicShapes/Sphere",
                           "/Engine/BasicShapes/Cone")
PALM = "/Game/Exterior/Props/SM_ext_palm"

G = CP.G                       # -3800
ZW = -3787.2                   # paver field top (job 15 sidewalk top is about -3788)
ZB = -3786.6                   # bands, borders and inlay lines (0.6 cm over the field)
ZM = G + 12.0                  # top of the median kerb (assumed 12 cm like the kerbs)
WX0, WX1, WY0, WY1 = CP.PASEO_WALK
MED_X = (CP.PASEO_MEDIAN[0] + CP.PASEO_MEDIAN[1]) / 2.0

X_POST, X_TREE, X_POLE, X_BOLL = -6450.0, -6100.0, -5700.0, -5420.0
STATION_Y = [750.0 + 3000.0 * k for k in range(-12, 9)]       # poles, posts, bands (21)
TREE_Y = [1500.0 * k for k in range(-24, 17)]                   # trees (41)
GAPS = [(c[2], c[3]) for c in CP.CROSS_STREETS]                 # y ranges where a cross street meets the promenade
rng = random.Random(1909)


def in_gap(y, margin=0.0):
    return any(g0 - margin < y < g1 + margin for g0, g1 in GAPS)


KEEPOUT_SKIPPED = [0]      # tree/palm/planter spots skipped inside the River Walk keep-out (job 343)


def kept_out(x, y, what):
    """True when (x, y) is inside the River Walk keep-out: the spot is skipped and counted."""
    if RWK.rw_keepout(x, y):
        KEEPOUT_SKIPPED[0] += 1
        try:
            why = "+".join(RWK.rw_keepout_why(x, y)) or "keep-out"
        except Exception:  # noqa: BLE001 -- log text only; the skip itself stands
            why = "keep-out"
        L.append("skip %s at (%.0f, %.0f): inside the River Walk keep-out (%s)" % (what, x, y, why))
        return True
    return False


def to_world(ox, oy, yaw, lx, ly):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return ox + c * lx - s * ly, oy + s * lx + c * ly


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw), unreal.Vector(sx, sy, sz))


# ------------------------------------------------------------------ instancing
_sds = [None]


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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts the attach
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


SHAPE = {"cube": CUBE, "cyl": CYL, "sph": SPHERE, "cone": CONE}


class Batch:
    """Queues instances by (mesh, material) and turns each queue into one ISM actor. Sizes are in cm."""
    def __init__(self, name):
        self.name, self.q = name, {}

    def add(self, shape, mat, t, shadow=True, mesh=None):
        key = (shape, mat.get_name() if mat is not None else "default")
        self.q.setdefault(key, (mesh or SHAPE[shape], mat, [], shadow))[2].append(t)

    def box(self, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        """Cube centred at (x, y, z), full size sx (along its own x) by sy by sz."""
        self.add("cube", mat, xform(x, y, z, yaw, sx / 100.0, sy / 100.0, sz / 100.0, pitch, roll), shadow)

    def cyl(self, mat, x, y, z0, z1, r, shadow=True):
        self.add("cyl", mat, xform(x, y, (z0 + z1) / 2.0, 0.0, r / 50.0, r / 50.0, abs(z1 - z0) / 100.0), shadow)

    def cone(self, mat, x, y, z, dia, h, shadow=True):
        self.add("cone", mat, xform(x, y, z, 0.0, dia / 100.0, dia / 100.0, h / 100.0), shadow)

    def ell(self, mat, x, y, z, rx, ry, rz, yaw=0.0, shadow=True):
        self.add("sph", mat, xform(x, y, z, yaw, rx / 50.0, ry / 50.0, rz / 50.0), shadow)

    def addk(self, key, sm, mat_list, t, shadow=True):
        self.q.setdefault(("raw", key), (sm, mat_list, [], shadow))[2].append(t)

    def seg(self, key, p0, p1, r, sm, mat):
        """A z-up, 100 cm tall, 50 cm radius mesh stretched from p0 (its bottom) to p1 (its top)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1e-6:
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self.addk(key, sm, [mat], xform((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2, yaw, r / 50, r / 50, ln / 100, pitch=pitch))

    def mesh(self, path, mat_list, x, y, z, yaw, scale):
        sm = unreal.load_asset(path)
        key = ("mesh", path.split("/")[-1])
        self.q.setdefault(key, (sm, mat_list, [], True))[2].append(xform(x, y, z, yaw, scale))

    def flush(self):
        n = 0
        for key, (sm, mat, ts, shadow) in self.q.items():
            ml = mat if isinstance(mat, list) else [mat]
            ism_actor(f"{self.name}_{key[0]}_{key[1]}", sm, ml, ts, shadow)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        L.append(f"{self.name}: {n} instances in {k} actors")
        return n


class Frame:
    """Local frame (origin, yaw) so a piece is described with lx forward, ly left, lz up."""
    def __init__(self, b, ox, oy, oz, yaw):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def box(self, mat, lx, ly, lz, sx, sy, sz, pitch=0.0, shadow=True):
        x, y = to_world(self.ox, self.oy, self.yaw, lx, ly)
        self.b.box(mat, x, y, self.oz + lz, sx, sy, sz, self.yaw, pitch, 0.0, shadow)

    def cyl(self, mat, lx, ly, z0, z1, r, shadow=True):
        x, y = to_world(self.ox, self.oy, self.yaw, lx, ly)
        self.b.cyl(mat, x, y, self.oz + z0, self.oz + z1, r, shadow)

    def cone(self, mat, lx, ly, lz, dia, h, shadow=True):
        x, y = to_world(self.ox, self.oy, self.yaw, lx, ly)
        self.b.cone(mat, x, y, self.oz + lz, dia, h, shadow)

    def ell(self, mat, lx, ly, lz, rx, ry, rz, shadow=True):
        x, y = to_world(self.ox, self.oy, self.yaw, lx, ly)
        self.b.ell(mat, x, y, self.oz + lz, rx, ry, rz, self.yaw, shadow)

    def mesh(self, key, sm, mat, lx, ly, lz):
        """A generated mesh (built at its real size, so scale 1) placed in this frame."""
        x, y = to_world(self.ox, self.oy, self.yaw, lx, ly)
        self.b.addk(key, sm, [mat], xform(x, y, self.oz + lz, self.yaw))

    def clump(self, r, lk, lx, ly, lz, s, sz):
        """A leaf-card clump (about 100 cm * s across) of leaf material key lk."""
        x, y = to_world(self.ox, self.oy, self.yaw, lx, ly)
        mesh = TMESH["leafA"] if r.random() < 0.5 else TMESH["leafB"]
        tag = "A" if mesh is TMESH["leafA"] else "B"
        self.b.addk("leaf_%s_%s" % (lk, tag), mesh, [TMATS["leaf_" + lk]],
                    xform(x, y, self.oz + lz, r.uniform(0, 360), s, s * r.uniform(0.9, 1.1), sz,
                          pitch=r.uniform(-14, 14), roll=r.uniform(-14, 14)))


# ------------------------------------------------------------------ real lights
LIGHTS = [0, 0]


def _tag(a, label):
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


def point(label, x, y, z, cd, radius, color=(255, 190, 120)):
    lamp = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = lamp.point_light_component
    c.set_editor_property("intensity", cd)
    c.set_editor_property("attenuation_radius", radius)
    c.set_editor_property("light_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255))
    c.set_editor_property("cast_shadows", False)
    LIGHTS[0] += 1
    return _tag(lamp, label)


def spot_up(label, x, y, z, cd, radius, cone=18.0, color=(255, 196, 130)):
    lamp = ea.spawn_actor_from_class(unreal.SpotLight, unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=90.0, yaw=0.0))
    c = lamp.spot_light_component
    c.set_editor_property("intensity", cd)
    c.set_editor_property("attenuation_radius", radius)
    c.set_editor_property("outer_cone_angle", cone)
    c.set_editor_property("inner_cone_angle", cone * 0.5)
    c.set_editor_property("light_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255))
    c.set_editor_property("cast_shadows", False)
    LIGHTS[1] += 1
    return _tag(lamp, label)


# ------------------------------------------------------------------ textures (generated PNGs, imported)
def _png(path, w, h, rows):
    raw = b"".join(b"\x00" + bytes(r) for r in rows)

    def chunk(t, d):
        c = struct.pack(">I", len(d)) + t + d
        return c + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    data = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)


def _s(v):
    return int(255.0 * max(0.0, min(1.0, v)) ** (1.0 / 2.2) + 0.5)


def import_png(path, tname):
    t = unreal.AssetImportTask()
    t.filename, t.destination_path, t.destination_name = path, TEXD, tname
    t.automated, t.replace_existing, t.save = True, True, False
    tools.import_asset_tasks([t])
    tex = unreal.load_asset(f"{TEXD}/{tname}")
    if tex is None:
        raise RuntimeError(f"texture import failed: {tname}")
    tex.set_editor_property("srgb", True)
    return tex


def herringbone_texture():
    """512 px = 16 cells of 10 cm = 160 cm, 90-degree herringbone of 20 x 10 cm pavers; tiles in both directions.
    Albedo is a cool grey-beige (linear about 0.25-0.35, red only ~15 % over blue) so the warm lights don't push it
    hot. Alpha carries roughness: per-paver variation (0.36-0.54), rough grout."""
    N, C = 512, 32
    r = random.Random(77)
    tones = [(0.305, 0.290, 0.262), (0.325, 0.308, 0.280), (0.280, 0.268, 0.245), (0.340, 0.322, 0.292),
             (0.262, 0.252, 0.234), (0.296, 0.288, 0.270)]
    bright = {}
    rows = []
    for py in range(N):
        row = bytearray()
        for px in range(N):
            cx, cy = px // C, py // C
            m = (cx - cy) % 4
            if m < 2:                       # horizontal paver: two cells along x
                ax, ay, w, h = cx - m, cy, 2, 1
            else:                           # vertical paver: two cells along y
                ax, ay, w, h = cx, cy - (m == 2), 1, 2
            bid = (ax % 16, ay % 16)
            if bid not in bright:
                bright[bid] = (r.choice(tones), 0.94 + 0.12 * r.random(), 0.36 + 0.18 * r.random())
            tone, k, rough = bright[bid]
            dx = min(px - ax * C, (ax + w) * C - 1 - px)
            dy = min(py - ay * C, (ay + h) * C - 1 - py)
            d = min(dx, dy)
            if d < 2:
                col, rg = (0.055, 0.052, 0.049), 0.9          # grout
            else:
                n = 1.0 + (r.random() - 0.5) * 0.07
                shade = 0.82 + 0.18 * min(1.0, (d - 2) / 5.0)    # faint darkening toward each joint
                col = (tone[0] * k * n * shade, tone[1] * k * n * shade, tone[2] * k * n * shade)
                rg = rough + (r.random() - 0.5) * 0.06
            row += bytes((_s(col[0]), _s(col[1]), _s(col[2]), int(max(0.0, min(1.0, rg)) * 255)))
        rows.append(row)
    path = os.path.join(SRC, "lifex_herringbone_v3.png")
    _png(path, N, N, rows)
    return import_png(path, "T_Lifex_Herringbone")


def band_texture():
    """Dark bluestone for the band across the walk. 1024 x 256 px = 640 x 160 cm (0.625 cm/px), laid by world x, y.
    Slabs are 80 cm long (x) with 1.25 cm dark joints running across the band; each slab has its own tone and
    roughness. Cool-neutral grey, linear about 0.09-0.15, with cloudy mottling, fine speckle and a few thin pale
    veins. Alpha carries roughness 0.42-0.58 (joints 0.85)."""
    W, H, SL = 1024, 256, 128
    r = random.Random(91)
    mott, fine = TNoise(r, 16, 4), TNoise(r, 128, 32)
    warp, vmask = TNoise(r, 24, 6), TNoise(r, 12, 3)
    slabs = [(0.108 + 0.03 * r.random(), r.uniform(-1.0, 1.0), 0.45 + 0.1 * r.random(), r.uniform(0.0, 2.0 * math.pi))
             for _ in range(W // SL)]
    rows = []
    for py in range(H):
        row = bytearray()
        v = py / float(H)
        for px in range(W):
            u = px / float(W)
            base, warm, rough, ph = slabs[px // SL]
            d = min(px % SL, SL - 1 - px % SL)          # px to the nearest joint
            if d < 1:
                col, rg = (0.022, 0.022, 0.024), 0.85
            else:
                k = base * (0.8 + 0.4 * mott.at(u, v)) * (0.92 + 0.16 * fine.at(u, v))
                sp = r.random()
                if sp < 0.012:
                    k *= 0.62                            # dark fleck
                elif sp > 0.992:
                    k *= 1.45                            # pale fleck
                # thin wandering diagonal veins (tile-safe integer frequencies), a different phase in every slab,
                # shown only in patches so most of the stone is plain
                s_ = math.sin(2.0 * math.pi * (3.0 * u + 2.0 * v) + ph + 2.2 * warp.at(u, v))
                vk = max(0.0, 1.0 - abs(s_) / 0.05) * max(0.0, min(1.0, (vmask.at(u, v) - 0.55) * 3.0))
                k *= (1.0 + 0.5 * vk) * (0.9 + 0.1 * min(1.0, (d - 1) / 3.0))   # vein; slight darkening at the arris
                col = (k * (0.97 + 0.02 * warm), k, k * (1.045 - 0.02 * warm))
                rg = rough + (r.random() - 0.5) * 0.05 - 0.04 * vk
            row += bytes((_s(col[0]), _s(col[1]), _s(col[2]), int(max(0.0, min(1.0, rg)) * 255)))
        rows.append(row)
    path = os.path.join(SRC, "lifex_bluestone_band_v1.png")
    _png(path, W, H, rows)
    return import_png(path, "T_Lifex_BluestoneBand")


def concrete_texture():
    """Honed warm-grey precast concrete, 512 px = 120 cm, tiles. Soft mottling, fine aggregate speckle, small
    pinholes and faint vertical weathering streaks. Linear about 0.18-0.25; alpha carries roughness 0.74-0.86."""
    N = 512
    r = random.Random(61)
    mott, cloud, streak = TNoise(r, 6, 6), TNoise(r, 24, 24), TNoise(r, 48, 3)
    rows = []
    holes = set()
    for _ in range(520):
        hx, hy, hr = r.randrange(N), r.randrange(N), r.choice((1, 1, 1, 2))
        for ox in range(-hr + 1, hr):
            for oy in range(-hr + 1, hr):
                holes.add(((hx + ox) % N, (hy + oy) % N))
    for py in range(N):
        row = bytearray()
        v = py / float(N)
        for px in range(N):
            u = px / float(N)
            k = (0.88 + 0.22 * mott.at(u, v)) * (0.95 + 0.1 * cloud.at(u, v)) * (0.97 + 0.06 * streak.at(u, v))
            k *= 0.96 + 0.08 * r.random()
            if (px, py) in holes:
                k *= 0.5
            col = (0.218 * k, 0.204 * k, 0.186 * k)
            rg = 0.8 + 0.06 * (mott.at(u + 0.37, v + 0.21) - 0.5) * 2.0 + (r.random() - 0.5) * 0.03
            row += bytes((_s(col[0]), _s(col[1]), _s(col[2]), int(max(0.0, min(1.0, rg)) * 255)))
        rows.append(row)
    path = os.path.join(SRC, "lifex_planter_concrete_v1.png")
    _png(path, N, N, rows)
    return import_png(path, "T_Lifex_PlanterConcrete")


def wood_texture():
    """Weathered hardwood for the bench slats, 256 px, tiles. Isotropic fine noise: the slats are stretched cubes, so
    their 0..1 face UVs pull it into grain along each slat. Mid brown (linear about 0.10-0.15) with soft silvering;
    alpha carries roughness 0.55-0.68."""
    N = 256
    r = random.Random(53)
    g1, g2, g3 = TNoise(r, 64, 64), TNoise(r, 16, 16), TNoise(r, 5, 5)
    rows = []
    for py in range(N):
        row = bytearray()
        v = py / float(N)
        for px in range(N):
            u = px / float(N)
            a = g1.at(u, v)
            k = (0.74 + 0.4 * a + 0.18 * (g2.at(u, v) - 0.5)) * (0.97 + 0.06 * r.random())
            sv = max(0.0, g3.at(u, v) - 0.4) * 0.8                       # silvering, 0..0.48
            col = (0.135 * k * (1 - sv) + 0.14 * k * sv, 0.094 * k * (1 - sv) + 0.13 * k * sv,
                   0.066 * k * (1 - sv) + 0.12 * k * sv)
            rg = 0.6 + 0.1 * (a - 0.5) + 0.06 * sv
            row += bytes((_s(col[0]), _s(col[1]), _s(col[2]), int(max(0.0, min(1.0, rg)) * 255)))
        rows.append(row)
    path = os.path.join(SRC, "lifex_bench_wood_v1.png")
    _png(path, N, N, rows)
    return import_png(path, "T_Lifex_BenchWood")


def stripe_texture(name, ca, cb):
    """4 px wide, 64 rows: 32 rows colour A then 32 rows colour B. The material maps world y onto the rows, so
    stripes run down the awning."""
    rows = []
    for py in range(64):
        c = ca if py < 32 else cb
        rows.append(bytes((_s(c[0]), _s(c[1]), _s(c[2]), 255)) * 4)
    path = os.path.join(SRC, f"lifex_{name}.png")
    _png(path, 4, 64, rows)
    return import_png(path, f"T_Lifex_{name}")


# ------------------------------------------------------------------ street trees and leaf clumps
# Ported from the park job's tree builder (trunk with root flare, limbs, sub-limbs and twigs, leaf-card clusters):
# the functions below are copies, nothing is imported across jobs.
_pos = [0]
FLIP = True      # triangle winding of the generated meshes
REGEN = bool(os.environ.get("LIFEX_REGEN"))
PNG_DIR = SRC
SPECIES_ST = dict(H=(600, 900), crown=0.40, rz=0.30, fork=(0.36, 0.44), scaf=(4, 5), n=130, bark="bark_dark")
TMATS = {}
TMESH = {}


def _png_buf(path, w, h, buf):
    raw = b"".join(b"\x00" + bytes(buf[y * w * 4:(y + 1) * w * 4]) for y in range(h))

    def chunk(t, d):
        c = struct.pack(">I", len(d)) + t + d
        return c + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    data = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)


class Img:
    """w x h RGBA8 image, wraps at the edges (so every texture tiles)."""
    def __init__(self, w, h, fill=(0, 0, 0)):
        self.w, self.h = w, h
        self.b = bytearray(w * h * 4)
        n = w * h
        self.b[0::4] = bytes([fill[0]]) * n
        self.b[1::4] = bytes([fill[1]]) * n
        self.b[2::4] = bytes([fill[2]]) * n
        self.b[3::4] = b"\xff" * n

    def put(self, x, y, r, g, b):
        i = ((y % self.h) * self.w + (x % self.w)) * 4
        bb = self.b
        bb[i] = 0 if r < 0 else (255 if r > 255 else int(r))
        bb[i + 1] = 0 if g < 0 else (255 if g > 255 else int(g))
        bb[i + 2] = 0 if b < 0 else (255 if b > 255 else int(b))

    def blend(self, x, y, r, g, b, a):
        i = ((y % self.h) * self.w + (x % self.w)) * 4
        bb = self.b
        bb[i] = int(bb[i] * (1 - a) + r * a)
        bb[i + 1] = int(bb[i + 1] * (1 - a) + g * a)
        bb[i + 2] = int(bb[i + 2] * (1 - a) + b * a)

    def get(self, x, y):
        i = ((y % self.h) * self.w + (x % self.w)) * 4
        return self.b[i], self.b[i + 1], self.b[i + 2]

    def save(self, path):
        _png_buf(path, self.w, self.h, self.b)


class TNoise:
    """Tileable value noise: cx x cy random cells over the unit square."""
    def __init__(self, rng, cx, cy):
        self.cx, self.cy = cx, cy
        self.g = [[rng.random() for _ in range(cx)] for _ in range(cy)]

    def at(self, u, v):
        fx, fy = (u % 1.0) * self.cx, (v % 1.0) * self.cy
        x0, y0 = int(fx), int(fy)
        tx, ty = fx - x0, fy - y0
        tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
        x1, y1 = (x0 + 1) % self.cx, (y0 + 1) % self.cy
        g = self.g
        return (g[y0][x0] * (1 - tx) + g[y0][x1] * tx) * (1 - ty) + (g[y1][x0] * (1 - tx) + g[y1][x1] * tx) * ty


def _need(path):
    return REGEN or not os.path.exists(path)


def gen_bark(path, seed=76, S=256):
    """Grey-brown bark with long vertical furrows, tiles; the trunk meshes carry the UVs. Ridges are a cool grey,
    furrows a darker brown-grey, with a little lichen-grey on some ridges."""
    if not _need(path):
        return
    rng = random.Random(seed)
    fur = TNoise(rng, 22, 3)
    det = TNoise(rng, 70, 9)
    pl = TNoise(rng, 7, 2)
    im = Img(S, S)
    for y in range(S):
        for x in range(S):
            u, v = x / float(S), y / float(S)
            r = 1.0 - abs(2.0 * fur.at(u, v) - 1.0)
            val = 0.30 + 0.70 * r ** 1.6
            d = 0.8 + 0.4 * det.at(u, v)
            p = 0.9 + 0.2 * pl.at(u, v)
            k = val * d * p * (0.92 + 0.16 * rng.random())
            w = r ** 2                                  # 1 on the ridges, 0 in the furrows
            li = max(0.0, pl.at(u + 0.31, v + 0.17) - 0.6) * 2.0 * w
            im.put(x, y, (84 + 18 * w + 20 * li) * k, (78 + 20 * w + 22 * li) * k, (70 + 24 * w + 18 * li) * k)
    im.save(path)


def gen_leaf(path_col, path_mask, seed=77, S=512):
    """One leaf sprig on a card: a curved main stem with leaf pairs, two side stems, a few extra leaves. Colour has
    per-leaf variation and a lighter midrib; the mask is white on leaves and stems, soft at the edges. Background
    colour is the mean leaf green so mip levels do not get dark fringes."""
    if not (_need(path_col) or _need(path_mask)):
        return
    rng = random.Random(seed)
    col = Img(S, S, (54, 84, 30))
    msk = Img(S, S, (0, 0, 0))

    def leaf(cx, cy, ang, ln, shade):
        wd = ln * rng.uniform(0.42, 0.5)
        ca, sa = math.cos(ang), math.sin(ang)
        base = (rng.uniform(40, 62), rng.uniform(70, 104), rng.uniform(22, 38))
        rad = int(ln * 0.62) + 3
        for py in range(int(cy) - rad, int(cy) + rad + 1):
            for px in range(int(cx) - rad, int(cx) + rad + 1):
                dx, dy = px - cx, py - cy
                u = dx * ca + dy * sa              # along the leaf, 0 at the stem end
                v = -dx * sa + dy * ca
                if u < -1.0 or u > ln + 1.0:
                    continue
                t = max(0.0, min(1.0, u / ln))
                hw = 0.5 * wd * math.sin(math.pi * t) ** 0.8
                cov = max(0.0, min(1.0, (hw - abs(v)) / 1.4 + 0.5))
                if cov <= 0.0:
                    continue
                side = 0.9 + 0.2 * (v / (hw + 1.0)) * 0.5
                k = shade * side * (1.0 + 0.5 * (1.0 if abs(v) < 1.4 else 0.0) * 0.5)
                rr, gg, bb = base[0] * k, base[1] * k, base[2] * k
                if abs(v) < 1.4:
                    rr, gg, bb = rr * 1.5 + 14, gg * 1.35 + 14, bb * 1.3 + 8
                i = ((py % S) * S + (px % S)) * 4
                old = msk.b[i]
                a = cov
                col.blend(px, py, rr, gg, bb, a)
                if cov * 255 > old:
                    msk.b[i] = msk.b[i + 1] = msk.b[i + 2] = int(cov * 255)

    def stem(x0, y0, x1, y1, w):
        n = int(math.hypot(x1 - x0, y1 - y0))
        for s in range(n + 1):
            t = s / float(max(1, n))
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            for ox in range(-w, w + 1):
                for oy in range(-w, w + 1):
                    if ox * ox + oy * oy <= w * w:
                        col.put(int(x) + ox, int(y) + oy, 70, 56, 40)
                        i = (((int(y) + oy) % S) * S + ((int(x) + ox) % S)) * 4
                        msk.b[i] = msk.b[i + 1] = msk.b[i + 2] = 255

    def sprig(x0, y0, ang0, length, pairs, bend):
        x, y, a = x0, y0, ang0
        step = length / float(pairs)
        for k in range(pairs):
            nx, ny = x + math.cos(a) * step, y + math.sin(a) * step
            stem(x, y, nx, ny, 1)
            sz = 66 * (1.0 - 0.28 * k / float(pairs)) * rng.uniform(0.9, 1.15)
            for sgn in (-1, 1):
                leaf(nx, ny, a + sgn * rng.uniform(0.75, 1.1), sz, rng.uniform(0.85, 1.15))
            x, y, a = nx, ny, a + bend
        leaf(x, y, a, 70, rng.uniform(0.9, 1.15))

    sprig(S * 0.5, S * 0.96, -math.pi / 2 + 0.05, S * 0.80, 9, 0.035)
    sprig(S * 0.5 + 6, S * 0.60, -math.pi / 2 - 0.65, S * 0.36, 5, 0.06)
    sprig(S * 0.5 - 4, S * 0.44, -math.pi / 2 + 0.7, S * 0.34, 5, -0.06)
    for _ in range(14):
        leaf(rng.uniform(S * 0.12, S * 0.88), rng.uniform(S * 0.12, S * 0.9), rng.uniform(0, 2 * math.pi),
             rng.uniform(46, 66), rng.uniform(0.75, 1.05))
    col.save(path_col)
    msk.save(path_mask)


def node(m, cls, props=None, **ins):
    _pos[0] += 1
    e = mel.create_material_expression(m, cls, -1400 + (_pos[0] % 12) * 130, (_pos[0] // 12) * 130)
    for k, v in (props or {}).items():
        e.set_editor_property(k, v)
    for pin, v in ins.items():
        p_ = "" if pin in ("Input", "VectorInput") else pin
        if isinstance(v, (int, float)):
            c = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -1500, _pos[0] * 20)
            c.set_editor_property("r", float(v))
            mel.connect_material_expressions(c, "", e, p_)
        elif isinstance(v, tuple):
            mel.connect_material_expressions(v[0], v[1], e, p_)
        else:
            mel.connect_material_expressions(v, "", e, p_)
    return e


def cmask(m, src, ch):
    return node(m, unreal.MaterialExpressionComponentMask, {k: (k == ch) for k in "rgba"}, Input=src)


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


def new_material(name):
    m = unreal.load_asset("%s/%s" % (GAME, name)) or tools.create_asset(name, GAME, unreal.Material,
                                                                          unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError("could not create material %s/%s" % (GAME, name))
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        L.append("%s: used_with_instanced_static_meshes not set (%s)" % (name, e))
    return m


def new_mic(name, parent, scalars=None, vectors=None, textures=None):
    mi = unreal.load_asset("%s/%s" % (GAME, name)) or tools.create_asset(
        name, GAME, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    if mi is None:
        raise RuntimeError("could not create material instance %s" % name)
    mi.set_editor_property("parent", parent)
    for k, v in (scalars or {}).items():
        mel.set_material_instance_scalar_parameter_value(mi, k, v)
    for k, v in (vectors or {}).items():
        mel.set_material_instance_vector_parameter_value(mi, k, unreal.LinearColor(v[0], v[1], v[2], 1.0))
    for k, v in (textures or {}).items():
        mel.set_material_instance_texture_parameter_value(mi, k, v)
    mel.update_material_instance(mi)
    return mi


def _const(m, v):
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -500, 300 + _pos[0] * 10)
    _pos[0] += 1
    c.set_editor_property("r", float(v))
    return c


def build_bark_material(tex, name="M_ParkX_Bark"):
    m = new_material(name)
    props = {}
    try:
        props = {"u_tiling": 2.0, "v_tiling": 1.0}
        uvs = node(m, unreal.MaterialExpressionTextureCoordinate, props)
    except Exception as e:  # noqa: BLE001
        L.append("bark tiling not set (%s)" % e)
        uvs = node(m, unreal.MaterialExpressionTextureCoordinate)
    t = node(m, unreal.MaterialExpressionTextureSample, {"texture": tex}, UVs=uvs)
    mel.connect_material_property(node(m, unreal.MaterialExpressionMultiply, A=(t, "RGB"),
                                       B=vparam(m, "Tint", 1.0, 1.0, 1.0)), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(sparam(m, "Rough", 0.92), "", MP.MP_ROUGHNESS)
    mel.recompile_material(m)
    return m


def build_leaf_material(tcol, tmask, name="M_ParkX_Leaf", flat=False):
    m = new_material(name)
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
    m.set_editor_property("two_sided", True)
    uvs = node(m, unreal.MaterialExpressionTextureCoordinate)
    tc = node(m, unreal.MaterialExpressionTextureSample, {"texture": tcol}, UVs=uvs)
    tm = node(m, unreal.MaterialExpressionTextureSample, {"texture": tmask}, UVs=uvs)
    tint = None
    bright = None
    try:
        rnd = node(m, unreal.MaterialExpressionPerInstanceRandom)
        tint = node(m, unreal.MaterialExpressionLinearInterpolate, A=vparam(m, "TintA", 1.0, 1.0, 1.0),
                    B=vparam(m, "TintB", 1.1, 1.1, 0.8), Alpha=rnd)
        fr = node(m, unreal.MaterialExpressionFrac, Input=node(m, unreal.MaterialExpressionMultiply, A=rnd, B=13.7))
        bright = node(m, unreal.MaterialExpressionAdd, A=0.86, B=node(m, unreal.MaterialExpressionMultiply, A=fr, B=0.24))
    except Exception as e:  # noqa: BLE001
        L.append("leaf per-instance variation not built (%s)" % e)
        tint = vparam(m, "TintA", 1.0, 1.0, 1.0)
    if flat:    # blossom: the tint is the colour, the sprig texture only shades it
        shade = node(m, unreal.MaterialExpressionAdd, A=0.55, B=node(m, unreal.MaterialExpressionMultiply, A=(tc, "G"), B=3.0))
        base = node(m, unreal.MaterialExpressionMultiply, A=shade, B=tint)
    else:
        base = node(m, unreal.MaterialExpressionMultiply, A=(tc, "RGB"), B=tint)
    if bright is not None:
        base = node(m, unreal.MaterialExpressionMultiply, A=base, B=bright)
    mel.connect_material_property(base, "", MP.MP_BASE_COLOR)
    mel.connect_material_property(tm, "R", MP.MP_OPACITY_MASK)
    mel.connect_material_property(_const(m, 0.72), "", MP.MP_ROUGHNESS)
    try:
        m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
        # weak transmission: a strong subsurface colour makes backlit leaves glow lime under the warm lights
        mel.connect_material_property(node(m, unreal.MaterialExpressionMultiply, A=base, B=0.3), "",
                                      MP.MP_SUBSURFACE_COLOR)
    except Exception as e:  # noqa: BLE001
        L.append("two-sided foliage shading not set, default lit used (%s)" % e)
    mel.recompile_material(m)
    return m


def build_wood_material(tex, name="M_Lifex_BenchWood"):
    """Bench slats: the wood texture on the cube's own UVs (stretched into grain along each slat), shifted and toned
    per instance so no two slats match. Roughness from the texture alpha (about 0.6)."""
    m = new_material(name)
    uvs = node(m, unreal.MaterialExpressionTextureCoordinate)
    tone = None
    try:
        rnd = node(m, unreal.MaterialExpressionPerInstanceRandom)
        uvs = node(m, unreal.MaterialExpressionAdd, A=uvs, B=node(m, unreal.MaterialExpressionMultiply, A=rnd, B=7.37))
        fr = node(m, unreal.MaterialExpressionFrac, Input=node(m, unreal.MaterialExpressionMultiply, A=rnd, B=5.3))
        tone = node(m, unreal.MaterialExpressionAdd, A=0.88, B=node(m, unreal.MaterialExpressionMultiply, A=fr, B=0.22))
    except Exception as e:  # noqa: BLE001
        L.append("bench wood per-slat variation not built (%s)" % e)
    t = node(m, unreal.MaterialExpressionTextureSample, {"texture": tex}, UVs=uvs)
    base = node(m, unreal.MaterialExpressionMultiply, A=(t, "RGB"), B=vparam(m, "Tint", 1.0, 1.0, 1.0))
    if tone is not None:
        base = node(m, unreal.MaterialExpressionMultiply, A=base, B=tone)
    mel.connect_material_property(base, "", MP.MP_BASE_COLOR)
    mel.connect_material_property(t, "A", MP.MP_ROUGHNESS)
    mel.recompile_material(m)
    return m


def build_concrete_material(tex, base_z, name="M_Lifex_PlanterConcrete"):
    """Planter concrete laid by world position: vertical faces use (x + y, z), top faces (x, y), picked by the vertex
    normal. Grime darkens the last ~18 cm above the paving (and a little up to ~55 cm); a small per-instance tone
    shift so neighbouring precast pieces differ."""
    m = new_material(name)
    wp = node(m, unreal.MaterialExpressionWorldPosition)
    wx, wy, wz = cmask(m, wp, "r"), cmask(m, wp, "g"), cmask(m, wp, "b")
    side = node(m, unreal.MaterialExpressionAppendVector, A=node(m, unreal.MaterialExpressionAdd, A=wx, B=wy), B=wz)
    top = node(m, unreal.MaterialExpressionAppendVector, A=wx, B=wy)
    nz = node(m, unreal.MaterialExpressionAbs, Input=cmask(m, node(m, unreal.MaterialExpressionVertexNormalWS), "b"))
    uv = node(m, unreal.MaterialExpressionMultiply, A=node(m, unreal.MaterialExpressionLinearInterpolate, A=side, B=top,
                                                           Alpha=nz), B=1.0 / 120.0)
    t = node(m, unreal.MaterialExpressionTextureSample, {"texture": tex}, UVs=uv)
    base = node(m, unreal.MaterialExpressionMultiply, A=(t, "RGB"), B=vparam(m, "Tint", 1.0, 1.0, 1.0))
    try:
        rnd = node(m, unreal.MaterialExpressionPerInstanceRandom)
        base = node(m, unreal.MaterialExpressionMultiply, A=base, B=node(m, unreal.MaterialExpressionAdd, A=0.94,
                    B=node(m, unreal.MaterialExpressionMultiply, A=rnd, B=0.1)))
    except Exception as e:  # noqa: BLE001
        L.append("planter per-instance tone not built (%s)" % e)
    hgt = node(m, unreal.MaterialExpressionSubtract, A=wz, B=sparam(m, "BaseZ", base_z))
    near = node(m, unreal.MaterialExpressionSaturate,
                Input=node(m, unreal.MaterialExpressionDivide, A=hgt, B=sparam(m, "GrimeHeight", 18.0)))
    wide = node(m, unreal.MaterialExpressionSaturate, Input=node(m, unreal.MaterialExpressionDivide, A=hgt, B=55.0))
    grime = node(m, unreal.MaterialExpressionMultiply,
                 A=node(m, unreal.MaterialExpressionLinearInterpolate, A=sparam(m, "GrimeDark", 0.55), B=1.0, Alpha=near),
                 B=node(m, unreal.MaterialExpressionLinearInterpolate, A=0.84, B=1.0, Alpha=wide))
    base = node(m, unreal.MaterialExpressionMultiply, A=base, B=grime)
    mel.connect_material_property(base, "", MP.MP_BASE_COLOR)
    mel.connect_material_property(t, "A", MP.MP_ROUGHNESS)
    mel.recompile_material(m)
    return m


def chamfer_box_data(sx, sy, sz, e):
    """A box sx x sy x sz centred on the origin with every edge chamfered by e: 6 faces, 12 edge strips, 8 corner
    triangles, each with its own vertices so the edges stay hard (the chamfers catch a thin line of light)."""
    a, b, c = sx / 2.0, sy / 2.0, sz / 2.0
    A, B, C = a - e, b - e, c - e
    verts, uvs, tris = [], [], []

    def quad(ps):
        i = len(verts)
        verts.extend(ps)
        uvs.extend([(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)])
        tris.extend([(i, i + 1, i + 2), (i, i + 2, i + 3)])

    for s in (-1.0, 1.0):
        quad([(s * a, -B, -C), (s * a, B, -C), (s * a, B, C), (s * a, -B, C)])
        quad([(-A, s * b, -C), (A, s * b, -C), (A, s * b, C), (-A, s * b, C)])
        quad([(-A, -B, s * c), (A, -B, s * c), (A, B, s * c), (-A, B, s * c)])
    for s1 in (-1.0, 1.0):
        for s2 in (-1.0, 1.0):
            quad([(s1 * a, s2 * B, -C), (s1 * A, s2 * b, -C), (s1 * A, s2 * b, C), (s1 * a, s2 * B, C)])   # along z
            quad([(s1 * a, -B, s2 * C), (s1 * A, -B, s2 * c), (s1 * A, B, s2 * c), (s1 * a, B, s2 * C)])   # along y
            quad([(-A, s1 * b, s2 * C), (-A, s1 * B, s2 * c), (A, s1 * B, s2 * c), (A, s1 * b, s2 * C)])   # along x
    for s1 in (-1.0, 1.0):
        for s2 in (-1.0, 1.0):
            for s3 in (-1.0, 1.0):
                i = len(verts)
                verts.extend([(s1 * a, s2 * B, s3 * C), (s1 * A, s2 * b, s3 * C), (s1 * A, s2 * B, s3 * c)])
                uvs.extend([(0.0, 0.0), (1.0, 0.0), (0.0, 1.0)])
                tris.append((i, i + 1, i + 2))
    return verts, uvs, tris


PMESH = {}


def chamfer_mesh(sx, sy, sz, e):
    """(key, mesh) of a chamfered box at its real size, built once per size."""
    key = "cb_%d_%d_%d_%d" % tuple(int(round(v * 10)) for v in (sx, sy, sz, e))
    if key not in PMESH:
        verts, uvs, tris = chamfer_box_data(sx, sy, sz, e)
        PMESH[key] = build_mesh("SM_Lifex_" + key, verts, uvs, tris, lambda c: (0.0, 0.0, 0.0))
        L.append("mesh SM_Lifex_%s: %d triangles" % (key, len(tris)))
    return key, PMESH[key]


def round_planter_mesh():
    """The pocket's round planter (foot at z 0, r 61): plain drum, a coping lip 3.5 cm proud with a bevelled top
    edge, top at z 50."""
    if "round" not in PMESH:
        verts, uvs, tris = taper_data([(-0.5, 61.0), (43.5, 61.0), (44.2, 64.5), (49.0, 64.5), (50.0, 63.5)], 36, 1.0)
        PMESH["round"] = build_mesh("SM_Lifex_RoundPlanter", verts, uvs, tris, lambda c: (0.0, 0.0, c[2]))
        L.append("mesh SM_Lifex_RoundPlanter: %d triangles" % len(tris))
    return PMESH["round"]


def build_mesh(name, verts, uvs, tris, centre_of):
    """A static mesh asset GAME/name from raw triangles (recipe of build_mesh in bay_trees_detail.py, plus UVs).
    Every triangle is turned to face away from centre_of(its centroid), so the caller need not care about winding."""
    sm = unreal.load_asset("%s/%s" % (GAME, name)) or tools.create_asset(name, GAME, unreal.StaticMesh, None)
    if sm is None:
        raise RuntimeError("could not create mesh %s/%s" % (GAME, name))
    d = unreal.StaticMesh.create_static_mesh_description(sm)
    d.reserve_new_vertices(len(verts))
    d.reserve_new_vertex_instances(len(verts))
    d.reserve_new_triangles(len(tris))
    vi = []
    for (x, y, z), (u, v) in zip(verts, uvs):
        vid = d.create_vertex()
        d.set_vertex_position(vid, unreal.Vector(x, y, z))
        ins = d.create_vertex_instance(vid)
        d.set_vertex_instance_uv(ins, unreal.Vector2D(u, v), 0)
        vi.append(ins)
    pg = d.create_polygon_group()
    d.set_polygon_group_material_slot_name(pg, "m")
    for a, b, c in tris:
        pa, pb, pc = verts[a], verts[b], verts[c]
        u = (pb[0] - pa[0], pb[1] - pa[1], pb[2] - pa[2])
        v = (pc[0] - pa[0], pc[1] - pa[1], pc[2] - pa[2])
        nrm = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        cen = ((pa[0] + pb[0] + pc[0]) / 3.0, (pa[1] + pb[1] + pc[1]) / 3.0, (pa[2] + pb[2] + pc[2]) / 3.0)
        o = centre_of(cen)
        if nrm[0] * (cen[0] - o[0]) + nrm[1] * (cen[1] - o[1]) + nrm[2] * (cen[2] - o[2]) < 0.0:
            b, c = c, b
        d.create_triangle(pg, [vi[a], vi[c], vi[b]] if FLIP else [vi[a], vi[b], vi[c]])
    sm.build_from_static_mesh_descriptions([d], False, False)
    # one material slot per section/group (stand-in material: the components carry the real ones as
    # overrides). Without slots Map Check warns 'More overridden materials' on every actor using the mesh.
    _gc = d.get_polygon_group_count() if hasattr(d, "get_polygon_group_count") else 0
    for _ in range(max(sm.get_num_sections(0), _gc) - len(sm.static_materials)):
        sm.add_material(unreal.load_asset("/Engine/EngineMaterials/DefaultMaterial"))
    return sm


def taper_data(rings, sides, vrep=1.0):
    """A z-up round bar; rings [(z, radius)] bottom to top, smooth sides, seam vertices doubled for UVs
    (u round the bar 0..1, v along 0..vrep), flat top cap."""
    verts, uvs, tris = [], [], []
    n = len(rings)
    zlo, zhi = rings[0][0], rings[-1][0]
    for (z, r) in rings:
        for j in range(sides + 1):
            a = 2.0 * math.pi * (j % sides) / sides
            verts.append((r * math.cos(a), r * math.sin(a), z))
            uvs.append((j / float(sides), vrep * (z - zlo) / (zhi - zlo)))
    w = sides + 1
    for i in range(n - 1):
        for j in range(sides):
            a, b = i * w + j, i * w + j + 1
            c, e = a + w, b + w
            tris.append((a, b, e))
            tris.append((a, e, c))
    zt, rt = rings[-1]
    base = len(verts)
    verts.append((0.0, 0.0, zt + 0.02 * rt))
    uvs.append((0.5, vrep))
    for j in range(sides):
        a = 2.0 * math.pi * j / sides
        verts.append((rt * math.cos(a), rt * math.sin(a), zt))
        uvs.append((0.5 + 0.5 * math.cos(a), vrep))
    for j in range(sides):
        tris.append((base, base + 1 + j, base + 1 + (j + 1) % sides))
    return verts, uvs, tris


def leaf_cluster_data(seed, cards=18):
    """A ball of crossed leaf cards about 100 cm across: each card 42 cm, random facing, centres in a shell."""
    r_ = random.Random(seed)
    verts, uvs, tris = [], [], []
    for k in range(cards):
        for _ in range(20):
            d = (r_.gauss(0, 1), r_.gauss(0, 1), r_.gauss(0, 1) * 0.85)
            ln = math.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2)
            if ln > 1e-3:
                break
        rad = 31.0 * r_.uniform(0.18, 1.0) ** 0.7
        c = (d[0] / ln * rad, d[1] / ln * rad, d[2] / ln * rad)
        n = (r_.gauss(0, 1), r_.gauss(0, 1), r_.gauss(0, 1))
        nl = math.sqrt(n[0] ** 2 + n[1] ** 2 + n[2] ** 2) or 1.0
        n = (n[0] / nl, n[1] / nl, n[2] / nl)
        up = (0.0, 0.0, 1.0) if abs(n[2]) < 0.9 else (1.0, 0.0, 0.0)
        t1 = (n[1] * up[2] - n[2] * up[1], n[2] * up[0] - n[0] * up[2], n[0] * up[1] - n[1] * up[0])
        tl = math.sqrt(t1[0] ** 2 + t1[1] ** 2 + t1[2] ** 2) or 1.0
        t1 = (t1[0] / tl, t1[1] / tl, t1[2] / tl)
        t2 = (n[1] * t1[2] - n[2] * t1[1], n[2] * t1[0] - n[0] * t1[2], n[0] * t1[1] - n[1] * t1[0])
        h = 21.0 * r_.uniform(0.92, 1.1)
        corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        quv = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
        rot = r_.randrange(4)
        flip = r_.random() < 0.5
        b0 = len(verts)
        for q, (sx, sy) in enumerate(corners):
            verts.append((c[0] + (t1[0] * sx + t2[0] * sy) * h, c[1] + (t1[1] * sx + t2[1] * sy) * h,
                          c[2] + (t1[2] * sx + t2[2] * sy) * h))
            u, v = quv[(q + rot) % 4]
            uvs.append((1.0 - u if flip else u, v))
        tris.append((b0, b0 + 1, b0 + 2))
        tris.append((b0, b0 + 2, b0 + 3))
    return verts, uvs, tris


def make_meshes():
    out = {}
    z_axis = lambda c: (0.0, 0.0, c[2])         # noqa: E731
    origin = lambda c: (0.0, 0.0, 0.0)          # noqa: E731
    rho_trunk, rho_limb = 0.80, 0.62
    specs = (
        ("flare", "SM_Lifex_Flare", lambda: taper_data([(-50.0, 86.0), (-34.0, 62.0), (-8.0, 52.0), (50.0, 50.0)],
                                                         12, 1.0), z_axis),
        ("trunk", "SM_Lifex_Trunk", lambda: taper_data([(-50.0, 50.0), (0.0, 50.0 * (1 + rho_trunk) / 2 * 0.99),
                                                         (50.0, 50.0 * rho_trunk)], 12, 2.0), z_axis),
        ("limb", "SM_Lifex_Limb", lambda: taper_data([(-50.0, 50.0), (0.0, 50.0 * (1 + rho_limb) / 2 * 0.98),
                                                       (50.0, 50.0 * rho_limb)], 8, 1.0), z_axis),
        ("leafA", "SM_Lifex_LeafA", lambda: leaf_cluster_data(11), origin),
        ("leafB", "SM_Lifex_LeafB", lambda: leaf_cluster_data(29), origin),
    )
    for key, name, data, centre_of in specs:
        verts, uvs, tris = data()
        out[key] = build_mesh(name, verts, uvs, tris, centre_of)
        L.append("mesh %s: %d triangles" % (name, len(tris)))
    out["rho_trunk"], out["rho_limb"] = rho_trunk, rho_limb
    try:
        sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
        sub.add_simple_collisions(out["trunk"], unreal.ScriptingCollisionShapeType.NDOP10_Z)
    except Exception as e:  # noqa: BLE001
        L.append("trunk has no collision (%s)" % e)
    return out


def _add(p, v, k=1.0):
    return (p[0] + v[0] * k, p[1] + v[1] * k, p[2] + v[2] * k)


def _lerp(p, q, t):
    return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, p[2] + (q[2] - p[2]) * t)


def chain(bt, key, mesh, pts, r0, rho, mat):
    """Limb pieces through pts, radius shrinking by rho per piece (the mesh tapers by the same ratio), each
    piece run 3 % past its end so the joints close."""
    r = r0
    for i in range(len(pts) - 1):
        p0, p1 = pts[i], pts[i + 1]
        bt.seg(key, p0, _lerp(p0, p1, 1.03), r, mesh, mat)
        r *= rho


def build_tree(bt, mats, meshes, x, y, g, rng, sp, H, lk):
    """One tree with its foot at (x, y, g): root flare, forked leaning trunk, scaffold limbs with sub-limbs and
    twigs, and leaf clusters on the twigs and through the crown. Returns the number of leaf clusters."""
    R = H * sp["crown"] * rng.uniform(0.92, 1.08)
    Rz = H * sp["rz"]
    zc = g + H - Rz
    az = rng.uniform(0.0, 2.0 * math.pi)
    fork_h = H * rng.uniform(*sp["fork"])
    lean = fork_h * math.tan(math.radians(rng.uniform(0.8, 3.2)))
    F = (x + math.cos(az) * lean, y + math.sin(az) * lean, g + fork_h)
    cx, cy = F[0], F[1]
    rb = H * 0.0215 * rng.uniform(0.86, 1.14)
    bark = mats[sp["bark"]]
    # root flare and trunk
    kb = sp["bark"]
    bt.seg("flare_" + kb, (x, y, g - 10.0), (x, y, g + 60.0), rb * 0.98, meshes["flare"], bark)
    mid = (x + (F[0] - x) * 0.5 + rng.uniform(-1, 1) * H * 0.008, y + (F[1] - y) * 0.5 + rng.uniform(-1, 1) * H * 0.008,
           g + fork_h * 0.5)
    chain(bt, "trunk_" + kb, meshes["trunk"], [(x, y, g + 55.0), mid, F], rb, meshes["rho_trunk"], bark)
    r_fork = rb * meshes["rho_trunk"] ** 2

    clusters = []           # (x, y, z, scale)

    def clamp_in(p):
        q = ((p[0] - cx) / R, (p[1] - cy) / R, (p[2] - zc) / Rz)
        d = math.sqrt(q[0] * q[0] + q[1] * q[1] + q[2] * q[2])
        if d <= 0.95:
            return p
        f = 0.95 / d
        return (cx + q[0] * f * R, cy + q[1] * f * R, zc + q[2] * f * Rz)

    ns = rng.randint(*sp["scaf"])
    a0 = rng.uniform(0.0, 2.0 * math.pi)
    for i in range(ns):
        a = a0 + 2.0 * math.pi * i / ns + rng.uniform(-0.4, 0.4)
        h = rng.uniform(0.55, 0.9)
        tz = zc + Rz * rng.uniform(0.0, 0.85) * math.sqrt(max(0.05, 1.0 - h * h))
        tip = (cx + math.cos(a) * R * h, cy + math.sin(a) * R * h, tz)
        ln = math.sqrt((tip[0] - F[0]) ** 2 + (tip[1] - F[1]) ** 2 + (tip[2] - F[2]) ** 2)
        p1 = _add(_lerp(F, tip, 0.38), (rng.uniform(-1, 1) * ln * 0.07, rng.uniform(-1, 1) * ln * 0.07, ln * 0.06))
        p2 = _add(_lerp(F, tip, 0.72), (rng.uniform(-1, 1) * ln * 0.06, rng.uniform(-1, 1) * ln * 0.06, ln * 0.02))
        pts = [F, p1, p2, tip]
        rs = max(r_fork * rng.uniform(0.62, 0.78), 3.0)
        chain(bt, "limb_" + kb, meshes["limb"], pts, rs, meshes["rho_limb"], bark)
        clusters.append((tip[0], tip[1], tip[2] + 10.0, rng.uniform(1.0, 1.3)))
        for _s in range(rng.randint(2, 4)):                    # sub-limbs
            t = rng.uniform(0.45, 0.85)
            seg_i = min(2, int(t * 3.0))
            st = _lerp(pts[seg_i], pts[seg_i + 1], t * 3.0 - seg_i)
            out = (st[0] - cx, st[1] - cy, 0.0)
            ol = math.hypot(out[0], out[1]) or 1.0
            rd = (rng.gauss(0, 1), rng.gauss(0, 1), abs(rng.gauss(0, 1)) * 0.7)
            rl = math.sqrt(rd[0] ** 2 + rd[1] ** 2 + rd[2] ** 2) or 1.0
            ln2 = rng.uniform(0.22, 0.4) * R
            d = (out[0] / ol * 0.6 + rd[0] / rl * 0.8, out[1] / ol * 0.6 + rd[1] / rl * 0.8, rd[2] / rl * 0.8 + 0.1)
            dl = math.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2) or 1.0
            end = clamp_in(_add(st, d, ln2 / dl))
            m1 = _add(_lerp(st, end, 0.5), (rng.uniform(-1, 1) * ln2 * 0.1, rng.uniform(-1, 1) * ln2 * 0.1, ln2 * 0.05))
            rr = max(rs * (meshes["rho_limb"] ** (seg_i + 1)) * 0.6, 2.4)
            chain(bt, "limb_" + kb, meshes["limb"], [st, m1, end], rr, meshes["rho_limb"], bark)
            for _k in range(rng.randint(1, 2)):               # twigs carrying the clusters
                tl = rng.uniform(45.0, 90.0)
                td = (rng.gauss(0, 1), rng.gauss(0, 1), abs(rng.gauss(0, 1)) * 0.5)
                tdl = math.sqrt(td[0] ** 2 + td[1] ** 2 + td[2] ** 2) or 1.0
                te = clamp_in(_add(end, td, tl / tdl))
                chain(bt, "limb_" + kb, meshes["limb"], [end, te], max(rr * 0.5, 1.8), meshes["rho_limb"], bark)
                clusters.append((te[0], te[1], te[2] + 8.0, rng.uniform(0.85, 1.2)))
    # fill the crown: clusters scattered through the shell of the ellipsoid, fewer underneath
    guard = 0
    while len(clusters) < sp["n"] and guard < 4000:
        guard += 1
        d = (rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))
        dl = math.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2)
        if dl < 1e-3:
            continue
        rf = rng.uniform(0.62, 1.0) ** 0.35
        p = (cx + d[0] / dl * R * rf, cy + d[1] / dl * R * rf, zc + d[2] / dl * Rz * rf)
        if p[2] < zc - Rz * 0.55 and rng.random() < 0.8:
            continue
        clusters.append((p[0], p[1], p[2], rng.uniform(1.0, 1.5)))
    sz = math.sqrt(H / 900.0)
    for (px, py, pz, s) in clusters:
        s = s * sz
        mesh = meshes["leafA"] if rng.random() < 0.5 else meshes["leafB"]
        tag = "A" if mesh is meshes["leafA"] else "B"
        bt.addk("leaf_%s_%s" % (lk, tag), mesh, [mats["leaf_" + lk]],
               xform(px, py, pz, rng.uniform(0.0, 360.0), s, s * rng.uniform(0.9, 1.1), s * rng.uniform(0.62, 0.86),
                     pitch=rng.uniform(-22.0, 22.0), roll=rng.uniform(-22.0, 22.0)))
    return len(clusters), rb, fork_h


# ------------------------------------------------------------------ materials
def _mat(name):
    path = f"{GAME}/{name}"
    m = unreal.load_asset(path) or tools.create_asset(name, GAME, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    return m


def _consts(m, rough, metal=0.0):
    for val, prop_, y in ((rough, MP.MP_ROUGHNESS, 400), (metal, MP.MP_METALLIC, 500)):
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -250, y)
        k.set_editor_property("r", val)
        mel.connect_material_property(k, "", prop_)


def flat(name, rgb, rough, metal=0.0, glow=0.0, two_sided=False):
    m = _mat(name)
    m.set_editor_property("two_sided", two_sided)
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -500, 0)
    c.set_editor_property("constant", unreal.LinearColor(*rgb, 1.0))
    mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    if glow:
        g = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -250, 200)
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -500, 250)
        k.set_editor_property("r", glow)
        mel.connect_material_expressions(c, "", g, "A")
        mel.connect_material_expressions(k, "", g, "B")
        mel.connect_material_property(g, "", MP.MP_EMISSIVE_COLOR)
    _consts(m, rough, metal)
    mel.recompile_material(m)
    return m


def world_mat(name, tex, ku, kv, rough, rough_alpha=False):
    """Texture laid by world position: UV = (world x, world y) * (ku, kv). Independent of mesh scale and UVs."""
    m = _mat(name)
    wp = mel.create_material_expression(m, unreal.MaterialExpressionWorldPosition, -1300, 0)
    mask = mel.create_material_expression(m, unreal.MaterialExpressionComponentMask, -1100, 0)
    mask.set_editor_property("r", True)
    mask.set_editor_property("g", True)
    mask.set_editor_property("b", False)
    mask.set_editor_property("a", False)
    mel.connect_material_expressions(wp, "", mask, "")
    k = mel.create_material_expression(m, unreal.MaterialExpressionConstant2Vector, -1100, 200)
    k.set_editor_property("r", ku)
    k.set_editor_property("g", kv)
    mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -900, 100)
    mel.connect_material_expressions(mask, "", mul, "A")
    mel.connect_material_expressions(k, "", mul, "B")
    s = mel.create_material_expression(m, unreal.MaterialExpressionTextureSample, -650, 0)
    s.set_editor_property("texture", tex)
    mel.connect_material_expressions(mul, "", s, "UVs")
    mel.connect_material_property(s, "RGB", MP.MP_BASE_COLOR)
    if rough_alpha:
        mel.connect_material_property(s, "A", MP.MP_ROUGHNESS)
        k2 = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -250, 500)
        k2.set_editor_property("r", 0.0)
        mel.connect_material_property(k2, "", MP.MP_METALLIC)
    else:
        _consts(m, rough)
    mel.recompile_material(m)
    return m


def tree_assets():
    """Bark and leaf textures, bark/leaf materials (instances), and the trunk / limb / leaf-cluster meshes."""
    gen_bark(os.path.join(SRC, "lifex_bark_v1.png"))
    gen_leaf(os.path.join(SRC, "lifex_leaf_col_v1.png"), os.path.join(SRC, "lifex_leaf_mask_v1.png"))
    t_bark = import_png(os.path.join(SRC, "lifex_bark_v1.png"), "T_Lifex_Bark")
    t_leaf = import_png(os.path.join(SRC, "lifex_leaf_col_v1.png"), "T_Lifex_LeafColour")
    t_mask = import_png(os.path.join(SRC, "lifex_leaf_mask_v1.png"), "T_Lifex_LeafMask")
    bark_master = build_bark_material(t_bark, "M_Lifex_Bark")
    TMATS["bark_dark"] = new_mic("MI_Lifex_BarkDark", bark_master, {"Rough": 0.95}, {"Tint": (0.52, 0.50, 0.48)})
    leaf_master = build_leaf_material(t_leaf, t_mask, "M_Lifex_Leaf")
    bloom_master = build_leaf_material(t_leaf, t_mask, "M_Lifex_Bloom", True)
    # The sprig texture is a very saturated green (linear about 0.03, 0.09, 0.01). These tints lift red and blue and
    # pull green down, giving natural mid greens of about linear (0.036-0.048, 0.064-0.072, 0.019-0.026), from a
    # slightly cool green (s1) to a slightly olive one (s2, s3). TintA..TintB is the per-instance spread.
    for key, ta, tb in (("s0", (1.40, 0.70, 2.40), (1.52, 0.76, 2.55)), ("s1", (1.25, 0.70, 2.75), (1.36, 0.76, 2.90)),
                        ("s2", (1.62, 0.74, 2.25), (1.74, 0.79, 2.40)), ("s3", (1.55, 0.69, 2.15), (1.66, 0.74, 2.30)),
                        ("shrub_a", (1.38, 0.72, 2.50), (1.50, 0.78, 2.65)), ("shrub_c", (1.48, 0.78, 2.40), (1.60, 0.84, 2.55))):
        TMATS["leaf_" + key] = new_mic("MI_Lifex_Leaf_" + key, leaf_master, None, {"TintA": ta, "TintB": tb})
    for key, ta, tb in (("bloomp", (0.70, 0.46, 0.54), (0.84, 0.60, 0.68)), ("bloomw", (0.84, 0.82, 0.78), (0.96, 0.94, 0.90)),
                        ("bloomv", (0.52, 0.46, 0.72), (0.66, 0.58, 0.84))):
        TMATS["leaf_" + key] = new_mic("MI_Lifex_Leaf_" + key, bloom_master, None, {"TintA": ta, "TintB": tb})
    TMESH.update(make_meshes())
    L.append("street trees: bark/leaf textures, 11 leaf instances, trunk/limb/leaf-cluster meshes in " + GAME)


def reuse(path, fallback):
    return unreal.load_asset(path) or fallback


def materials():
    M = {}
    M["field"] = world_mat("M_Lifex_PaverField", herringbone_texture(), 1.0 / 160.0, 1.0 / 160.0, 0.33, rough_alpha=True)
    M["border"] = flat("M_Lifex_PaverBorder", (0.045, 0.045, 0.05), 0.3)
    M["band"] = world_mat("M_Lifex_PaverBand", band_texture(), 1.0 / 640.0, 1.0 / 160.0, 0.5, rough_alpha=True)
    M["inlay"] = flat("M_Lifex_PaverInlay", (0.45, 0.32, 0.21), 0.38, metal=1.0)      # aged bronze
    M["black"] = reuse("/Game/Materials/Exterior/M_Ext_Black", flat("M_Lifex_Black", (0.012, 0.012, 0.013), 0.35))
    M["bronze"] = reuse("/Game/Materials/Exterior/M_Ext_Bronze", flat("M_Lifex_Bronze", (0.62, 0.42, 0.24), 0.3, metal=1.0))
    M["bark"] = reuse("/Game/Materials/Exterior/M_Ext_PalmBark", flat("M_Lifex_Bark", (0.36, 0.33, 0.28), 0.9))
    M["leaf_a"] = flat("M_Lifex_LeafA", (0.040, 0.064, 0.024), 0.6, two_sided=True)
    M["leaf_b"] = flat("M_Lifex_LeafB", (0.048, 0.072, 0.026), 0.6, two_sided=True)
    M["steel"] = flat("M_Lifex_BrushedSteel", (0.42, 0.42, 0.44), 0.35, metal=1.0)
    M["lamp"] = flat("M_Lifex_LampGlow", (1.0, 0.78, 0.5), 0.4, glow=12.0)
    M["collar"] = flat("M_Lifex_PoleCollar", (1.0, 0.7, 0.35), 0.4, glow=8.0)
    M["bulb_a"] = flat("M_Lifex_BulbWarm", (1.0, 0.72, 0.38), 0.3, glow=22.0)
    M["bulb_b"] = flat("M_Lifex_BulbAmber", (1.0, 0.52, 0.2), 0.3, glow=22.0)
    M["cap"] = flat("M_Lifex_BollardCap", (1.0, 0.82, 0.58), 0.5, glow=8.0)
    M["wire"] = flat("M_Lifex_Wire", (0.01, 0.01, 0.01), 0.5)
    M["slat"] = build_wood_material(wood_texture())
    M["wood_dark"] = flat("M_Lifex_WoodDark", (0.07, 0.045, 0.03), 0.55)
    M["wood_light"] = flat("M_Lifex_WoodLight", (0.25, 0.175, 0.11), 0.65)
    M["rattan"] = flat("M_Lifex_Rattan", (0.25, 0.165, 0.095), 0.75)
    M["tabletop"] = flat("M_Lifex_TableTop", (0.025, 0.025, 0.028), 0.25, metal=0.6)
    M["concrete"] = build_concrete_material(concrete_texture(), ZW)
    M["soil"] = flat("M_Lifex_Soil", (0.03, 0.022, 0.017), 0.95)
    M["lens"] = flat("M_Lifex_UplightLens", (1.0, 0.8, 0.55), 0.3, glow=2.0)
    M["candle"] = flat("M_Lifex_Candle", (1.0, 0.65, 0.3), 0.4, glow=14.0)
    M["counter"] = flat("M_Lifex_CounterGlow", (1.0, 0.62, 0.3), 0.5, glow=3.0)
    M["shelf_glow"] = flat("M_Lifex_ShelfGlow", (1.0, 0.7, 0.4), 0.5, glow=10.0)
    M["umbrella"] = [flat("M_Lifex_UmbCream", (0.62, 0.55, 0.40), 0.7, two_sided=True),
                     flat("M_Lifex_UmbTerracotta", (0.40, 0.11, 0.05), 0.7, two_sided=True),
                     flat("M_Lifex_UmbSage", (0.14, 0.24, 0.13), 0.7, two_sided=True),
                     flat("M_Lifex_UmbNavy", (0.02, 0.05, 0.14), 0.7, two_sided=True)]
    M["flower"] = [flat("M_Lifex_FlowerRed", (0.55, 0.03, 0.06), 0.6), flat("M_Lifex_FlowerGold", (0.8, 0.42, 0.03), 0.6),
                   flat("M_Lifex_FlowerWhite", (0.8, 0.78, 0.72), 0.6)]
    M["fruit"] = [flat("M_Lifex_FruitOrange", (0.7, 0.2, 0.02), 0.5), flat("M_Lifex_FruitRed", (0.5, 0.03, 0.03), 0.4),
                  flat("M_Lifex_FruitGreen", (0.15, 0.4, 0.04), 0.5), flat("M_Lifex_FruitYellow", (0.8, 0.6, 0.04), 0.5)]
    cream = (0.8, 0.72, 0.55)
    M["awning"] = [world_mat("M_Lifex_AwningRed", stripe_texture("AwningRed", (0.5, 0.045, 0.04), cream), 0.0, 1.0 / 40.0, 0.75),
                   world_mat("M_Lifex_AwningTeal", stripe_texture("AwningTeal", (0.03, 0.26, 0.26), cream), 0.0, 1.0 / 40.0, 0.75),
                   world_mat("M_Lifex_AwningGold", stripe_texture("AwningGold", (0.6, 0.36, 0.04), cream), 0.0, 1.0 / 40.0, 0.75)]
    return M


# ------------------------------------------------------------------ builders
def seg_edges():
    return [WY0 + 200.0] + STATION_Y + [WY1 - 200.0]


def pavers(M):
    b = Batch("pavers")
    x0, x1 = WX0 + 20.0, WX1 - 40.0           # field edges: 20 cm off the shopfronts, 40 cm off the kerb
    ed = seg_edges()
    for i, (a, c) in enumerate(zip(ed[:-1], ed[1:])):
        # field slab, buried down to the ground so it never floats if the sidewalk isn't under it
        b.box(M["field"], (x0 + x1) / 2, (a + c) / 2, (G + ZW) / 2, x1 - x0, c - a, ZW - G, shadow=False)
        # granite border strips on both long edges
        for ex in (x0 + 20.0, x1 - 20.0):
            b.box(M["border"], ex, (a + c) / 2, ZB - 3.0, 40.0, c - a, 6.0, shadow=False)
        # two 3 cm aged-bronze inlay lines along the walk, 0.3 cm proud of the field. Each run stops 1 cm inside the
        # band (or end cap) at either end, so it never lies on the stone and never shares a face with it.
        ia = a + (19.0 if i == 0 else 54.0)
        ic = c - (19.0 if i == len(ed) - 2 else 54.0)
        for lx in (-6480.0, -5560.0):
            b.box(M["inlay"], lx, (ia + ic) / 2, ZW + 0.3 - 1.0, 3.0, ic - ia, 2.0, shadow=False)
    for y in (ed[0], ed[-1]):              # end caps, 1 mm under the long borders so their tops don't fight
        b.box(M["border"], (x0 + x1) / 2, y, ZB - 3.1, x1 - x0, 40.0, 6.0, shadow=False)
    for y in STATION_Y:                    # dark bluestone band across the walk (world-mapped slabs and joints)
        b.box(M["band"], (x0 + 60 + x1 - 60) / 2, y, ZB - 3.0, (x1 - 60) - (x0 + 60), 110.0, 6.0, shadow=False)
    b.flush()


def attach_pts():
    return {"walk_pole": [], "post": [], "med_pole": []}


def poles(M, A):
    b = Batch("poles")
    n = 0

    def pole(x, y, z0, arms, light):
        b.cyl(M["black"], x, y, z0, z0 + 5.0, 16.0)
        b.cyl(M["black"], x, y, z0 + 5.0, z0 + 380.0, 6.5)
        b.cyl(M["black"], x, y, z0 + 380.0, z0 + 650.0, 4.8)
        b.cyl(M["collar"], x, y, z0 + 250.0, z0 + 272.0, 6.8, shadow=False)
        b.ell(M["black"], x, y, z0 + 654.0, 6.0, 6.0, 6.0)
        for d in arms:
            b.box(M["black"], x + d * 55.0, y, z0 + 650.0, 110.0, 4.0, 4.0)
            b.box(M["black"], x + d * 110.0, y, z0 + 650.0, 92.0, 24.0, 5.0)
            b.box(M["lamp"], x + d * 110.0, y, z0 + 646.9, 84.0, 18.0, 1.5, shadow=False)
        if light:
            xl = x + (arms[0] * 110.0 if arms else 0.0)
            point(f"polelight_{int(x)}_{int(y)}", xl, y, z0 + 625.0, 900.0, 1800.0)

    for i, y in enumerate(STATION_Y):
        pole(X_POLE, y, ZW, (-1.0,), i % 3 == 0)
        A["walk_pole"].append((X_POLE, y, ZW + 620.0))
        pole(MED_X, y, ZM, (-1.0, 1.0), i % 3 == 1)
        A["med_pole"].append((MED_X, y, ZM + 620.0))
        n += 2
    # slim festoon posts (no lamp head) on the cafe side, each with a warm finial
    for y in STATION_Y:
        b.cyl(M["black"], X_POST, y, ZW, ZW + 4.0, 12.0)
        b.cyl(M["black"], X_POST, y, ZW + 4.0, ZW + 570.0, 4.0)
        b.ell(M["bulb_a"], X_POST, y, ZW + 578.0, 6.0, 6.0, 6.0, shadow=False)
        A["post"].append((X_POST, y, ZW + 555.0))
    b.flush()
    L.append(f"poles: {n} light poles ({len(STATION_Y)} promenade, {len(STATION_Y)} median), {len(STATION_Y)} festoon posts")


def bollards(M):
    b = Batch("bollards")
    n = 0
    y = WY0 + 400.0
    while y < WY1 - 300.0:
        if not in_gap(y, 450.0):
            b.cyl(M["black"], X_BOLL, y, ZW, ZW + 90.0, 9.0)
            b.cyl(M["bronze"], X_BOLL, y, ZW + 62.0, ZW + 66.0, 9.6)
            b.cyl(M["cap"], X_BOLL, y, ZW + 78.0, ZW + 88.0, 9.4, shadow=False)
            b.cyl(M["black"], X_BOLL, y, ZW + 88.0, ZW + 90.5, 9.0)
            n += 1
        y += 450.0
    b.flush()
    L.append(f"bollards: {n}")


def wire_run(b, M, p0, p1, sag, k=[0]):
    """Catenary (parabola) of wire with a warm bulb about every 70 cm."""
    ln = math.dist(p0, p1)
    n = max(4, int(math.ceil(ln / 70.0)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
                    p0[2] + (p1[2] - p0[2]) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts[:-1], pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        h = math.hypot(dx, dy)
        b.box(M["wire"], (a[0] + c[0]) / 2, (a[1] + c[1]) / 2, (a[2] + c[2]) / 2, math.sqrt(h * h + dz * dz) + 0.4, 0.9, 0.9,
              math.degrees(math.atan2(dy, dx)), math.degrees(math.atan2(dz, h)), 0.0, shadow=False)
    for i, p in enumerate(pts[1:-1]):
        k[0] += 1
        b.ell(M["bulb_a"] if k[0] % 3 else M["bulb_b"], p[0], p[1], p[2] - 4.0, 3.5, 3.5, 3.5, shadow=False)
    return n


def string_lights(M, A):
    b = Batch("stringlights")
    wp, po, md = A["walk_pole"], A["post"], A["med_pole"]
    runs = 0
    for a, c in zip(wp[:-1], wp[1:]):
        wire_run(b, M, a, c, 70.0)
        runs += 1
    for a, c in zip(po[:-1], po[1:]):
        wire_run(b, M, a, c, 60.0)
        runs += 1
    for a, c in zip(md[:-1], md[1:]):
        wire_run(b, M, a, c, 70.0)
        runs += 1
    for a, c in zip(po, wp):                      # across the walk, over the gaps between the trees
        wire_run(b, M, a, c, 55.0)
        runs += 1
    for a, c in zip(wp, md):                      # across the carriageway
        wire_run(b, M, a, c, 90.0)
        runs += 1
    b.flush()
    L.append(f"string light runs: {runs}")


def wrap(b, M, x, y, z0, h, r, turns=4.0, n=26):
    for i in range(n):
        t = i / (n - 1.0)
        a = t * turns * 2.0 * math.pi
        b.ell(M["bulb_a"] if i % 3 else M["bulb_b"], x + r * math.cos(a), y + r * math.sin(a), z0 + 20.0 + t * (h - 20.0),
              2.8, 2.8, 2.8, shadow=False)


def trees(M, A):
    b = Batch("trees")
    sm = unreal.load_asset(PALM)
    palms = canopy = 0
    r = random.Random(4242)

    def palm(x, y, z, med):
        s = r.uniform(0.95, 1.2)
        if sm is not None:
            b.mesh(PALM, [], x, y, z, r.uniform(0, 360), s)
            h = 470.0 * s
        else:                                    # stand-in palm: leaning trunk and a crown of drooping fronds
            h = 520.0 * s
            b.cyl(M["bark"], x, y, z, z + h, 16.0 * s)
            for j in range(9):
                a = j * 40.0 + r.uniform(-8, 8)
                lx, ly = 150.0 * math.cos(math.radians(a)) * s, 150.0 * math.sin(math.radians(a)) * s
                b.box(M["leaf_a"], x + lx / 2, y + ly / 2, z + h - 10.0 - 30.0, 320.0 * s, 26.0, 3.0, a, -18.0, 0.0)
            b.ell(M["leaf_b"], x, y, z + h, 40.0 * s, 40.0 * s, 28.0 * s)
        wrap(b, M, x, y, z, h, 25.0 * s)
        return s

    for i, y in enumerate(TREE_Y):
        x = X_TREE
        if kept_out(x, y, "promenade tree"):
            continue
        if i % 2 == 0:
            palm(x, y, ZW, False)
            palms += 1
            if i % 4 == 0:
                # 200 cd (was 360): the narrow cone hits the trunk about 1.7 m up and made a hot band there.
                spot_up(f"palmup_{int(y)}", x - 50.0, y, ZW + 8.0, 200.0, 1500.0, cone=16.0)
                # in-grade fixture set in the tree-pit grate (grate top is ZW + 1.8): rim 0.5 cm proud, dim lens
                b.cyl(M["black"], x - 50.0, y, ZW + 1.0, ZW + 2.3, 7.5, shadow=False)
                b.cyl(M["lens"], x - 50.0, y, ZW + 2.3, ZW + 2.5, 5.5, shadow=False)
        else:
            canopy += 1
            H = r.uniform(*SPECIES_ST["H"])
            lk = r.choice(("s0", "s1", "s2", "s3"))
            _n, rb, fork_h = build_tree(b, TMATS, TMESH, x, y, ZW, r, SPECIES_ST, H, lk)
            wrap(b, M, x, y, ZW + 55.0, fork_h - 55.0, rb * 1.05 + 2.5, turns=3.0, n=18)
            for _ in range(24):                  # lights scattered through the crown
                a, e = r.uniform(0, 2 * math.pi), r.uniform(-0.2, 1.0)
                R = 0.40 * H * 0.85
                b.ell(M["bulb_a"] if r.random() < 0.7 else M["bulb_b"], x + R * math.cos(a) * math.cos(e),
                      y + R * math.sin(a) * math.cos(e), ZW + H - 0.3 * H + 0.3 * H * 0.85 * math.sin(e), 3.2, 3.2, 3.2, shadow=False)
        # tree pit: bronze ring and black grate
        b.cyl(M["bronze"], x, y, ZW, ZW + 1.0, 64.0, shadow=False)
        b.cyl(M["black"], x, y, ZW, ZW + 1.8, 52.0, shadow=False)
    for i, y in enumerate(TREE_Y):               # median: palms only
        if kept_out(MED_X, y, "median palm"):
            continue
        palm(MED_X, y, ZM, True)
        palms += 1
    b.flush()
    L.append(f"trees: {palms} palms ({len(TREE_Y)} median + {len([1 for i in range(len(TREE_Y)) if i % 2 == 0])} promenade), "
             f"{canopy} canopy trees; palm mesh {'SM_ext_palm' if sm is not None else 'stand-in (SM_ext_palm missing)'}")


def planter_plants(f, M, lx, ly, length, width, top, r):
    """Leaf-clump shrubs (park-style leaf cards) on a planter, local to frame f; a few muted flowering clumps."""
    n = max(3, int(length / 44.0))
    rows = (-1.0, 1.0) if width > 60.0 else (0.0,)
    for i in range(n):
        py = ly - length / 2 + (i + 0.5) * length / n
        for row in rows:
            s_ = r.uniform(0.46, 0.64)
            lk = "shrub_a" if r.random() < 0.8 else "shrub_c"
            f.clump(r, lk, lx + row * width * 0.2 + r.uniform(-4, 4), py + r.uniform(-8, 8), top + r.uniform(8, 18), s_, s_ * r.uniform(0.7, 0.9))
        s_ = r.uniform(0.5, 0.66)
        f.clump(r, "shrub_a", lx + r.uniform(-5, 5), py + r.uniform(-8, 8), top + r.uniform(22, 30), s_, s_ * 0.75)
    for _ in range(max(1, n // 4)):               # sparing flowering accents
        s_ = r.uniform(0.3, 0.4)
        f.clump(r, r.choice(("bloomp", "bloomw", "bloomv")), lx + r.uniform(-width / 4, width / 4),
                ly + r.uniform(-length / 2.4, length / 2.4), top + r.uniform(28, 38), s_, s_ * 0.8)


def planter_box(f, M, lx, ly, length, width, h, r):
    """Precast concrete planter, width along frame x, length along frame y, top at h. A chamfered body, a coping
    of four chamfered rails 6 cm deep that overhang the body 3 cm all round, and soil 2.5 cm below the coping top.
    Pieces overlap by 0.5 cm so no faces are shared."""
    cw, ch, ov = 9.0, 6.0, 3.0
    mat = M["concrete"]
    bh = h - ch + 0.5                                   # body from 0.5 cm under the paving to 0.5 cm into the coping
    k, sm = chamfer_mesh(width, length, bh + 0.5, 1.0)
    f.mesh(k, sm, mat, lx, ly, bh / 2.0 - 0.25)
    k, sm = chamfer_mesh(cw, length + 2.0 * ov, ch, 0.8)          # long rails
    for s in (-1.0, 1.0):
        f.mesh(k, sm, mat, lx + s * (width / 2.0 + ov - cw / 2.0), ly, h - ch / 2.0)
    k, sm = chamfer_mesh(width + 2.0 * ov - 2.0 * cw, cw, ch, 0.8)  # short rails, butted between the long ones
    for s in (-1.0, 1.0):
        f.mesh(k, sm, mat, lx, ly + s * (length / 2.0 + ov - cw / 2.0), h - ch / 2.0)
    iw, il = width + 2.0 * ov - 2.0 * cw + 1.0, length + 2.0 * ov - 2.0 * cw + 1.0   # tucks 0.5 cm under the rails
    f.box(M["soil"], lx, ly, h - ch + 0.25 + (ch - 2.75) / 2.0, iw, il, ch - 2.75, shadow=False)
    planter_plants(f, M, lx, ly, length, iw, h, r)


def bench(f, M, lx, ly):
    """A slatted hardwood bench with a dark metal frame, centred at (lx, ly) of the frame, seat facing +x."""
    for dx in (-18.0, -9.0, 0.0, 9.0, 18.0):                 # five thin seat slats
        f.box(M["slat"], lx + dx, ly, 45.0, 7.5, 190.0, 2.2)
    for z in (60.0, 70.0, 80.0):                              # three thin back slats, leaning back
        f.box(M["slat"], lx - 24.0 - (z - 60.0) * 0.17, ly, z, 2.0, 190.0, 7.0, pitch=10.0)
    for s_ in (-86.0, 86.0):                                  # dark metal sled frames
        f.box(M["black"], lx + 20.0, ly + s_, 21.75, 3.0, 3.5, 44.0)               # front leg (0.25 cm into the paving)
        f.box(M["black"], lx - 20.0, ly + s_, 21.75, 3.0, 3.5, 44.0)               # rear leg
        f.box(M["black"], lx - 28.0, ly + s_, 62.0, 3.0, 3.5, 36.0, pitch=10.0)     # back post
        f.box(M["black"], lx, ly + s_, 42.0, 44.0, 3.5, 3.0)                        # seat rail
        f.box(M["black"], lx + 6.0, ly + s_, 63.0, 44.0, 3.5, 2.5)                  # armrest
        f.box(M["black"], lx + 22.0, ly + s_, 54.0, 2.5, 3.5, 20.0)                 # arm post
    f.box(M["black"], lx - 20.0, ly, 8.0, 3.0, 172.0, 3.0)                          # stretcher bar


def furniture(M):
    """Benches and planters between the trees, on the tree row."""
    b = Batch("benches")
    pb = Batch("planters")
    r = random.Random(808)
    nb = npl = 0
    for i, y in enumerate(STATION_Y):
        # a back-to-back bench pair on the station gap
        fa = Frame(b, X_TREE - 28.0, y, ZW, 180.0)       # faces the shops (west)
        bench(fa, M, 0.0, 0.0)
        fb = Frame(b, X_TREE + 28.0, y, ZW, 0.0)         # faces the road (east)
        bench(fb, M, 0.0, 0.0)
        nb += 2
    for k in range(-12, 8):                              # planters on the other gaps (y = 2250 + 3000 k)
        y = 2250.0 + 3000.0 * k
        if kept_out(X_TREE, y, "planter"):
            continue
        f = Frame(pb, X_TREE, y, ZW, 0.0)
        planter_box(f, M, 0.0, 0.0, 320.0, 95.0, 55.0, r)
        npl += 1
    b.flush()
    pb.flush()
    L.append(f"benches: {nb}; long planters: {npl}")


def cafe(b, M, cx, cy, r):
    nt = nc = nu = 0
    for col in (-7000.0, -6650.0):
        for dy in (-520.0, 0.0, 520.0):
            tx, ty = col + r.uniform(-12, 12), cy + dy + r.uniform(-12, 12)
            b.cyl(M["steel"], tx, ty, ZW, ZW + 2.0, 24.0)
            b.cyl(M["steel"], tx, ty, ZW + 2.0, ZW + 73.0, 3.0)
            b.cyl(M["tabletop"], tx, ty, ZW + 73.0, ZW + 76.0, 40.0)
            b.ell(M["candle"], tx, ty, ZW + 79.0, 2.4, 2.4, 2.4, shadow=False)
            nt += 1
            a0 = r.uniform(0, 360)
            for j in range(r.choice((2, 3, 3, 4))):
                a = a0 + j * 90.0 + r.uniform(-12, 12)
                cxp = tx + 56.0 * math.cos(math.radians(a))
                cyp = ty + 56.0 * math.sin(math.radians(a))
                f = Frame(b, cxp, cyp, ZW, a + 180.0)     # chair front (+x) faces the table
                f.box(M["rattan"], 0.0, 0.0, 45.0, 40.0, 40.0, 4.0)
                f.box(M["rattan"], -18.0, 0.0, 66.0, 3.0, 40.0, 38.0)
                for s in (-18.0, 18.0):
                    f.box(M["black"], 0.0, s, 22.0, 3.0, 3.0, 45.0)
                    f.box(M["black"], -18.0, s, 22.0, 3.0, 3.0, 45.0)
                nc += 1
            um = r.choice(M["umbrella"])
            b.cyl(M["black"], tx, ty, ZW, ZW + 235.0, 2.0)
            b.cone(um, tx, ty, ZW + 246.0, 310.0, 44.0)
            b.ell(M["bronze"], tx, ty, ZW + 270.0, 4.0, 4.0, 4.0)
            nu += 1
    return nt, nc, nu


def stall(b, M, cx, cy, awning, r):
    f = Frame(b, cx, cy, ZW, 0.0)           # faces +x, the promenade
    f.box(M["wood_dark"], 75.0, 0.0, 46.0, 70.0, 280.0, 92.0)                     # counter
    f.box(M["counter"], 75.0, 0.0, 93.2, 74.0, 284.0, 2.5, shadow=False)          # lit counter top
    f.box(M["shelf_glow"], 110.6, 0.0, 74.0, 1.5, 270.0, 4.0, shadow=False)       # glowing lip on the counter front
    f.box(M["wood_dark"], -105.0, 0.0, 105.0, 6.0, 290.0, 210.0)                  # back wall
    for z in (115.0, 155.0, 195.0):
        f.box(M["wood_light"], -92.0, 0.0, z, 22.0, 270.0, 3.0)
        f.box(M["shelf_glow"], -88.0, 0.0, z - 2.1, 14.0, 266.0, 1.4, shadow=False)   # tucked 0.1 cm into the shelf
    for lx in (-105.0, 110.0):
        for ly in (-145.0, 145.0):
            f.cyl(M["black"], lx, ly, 0.0, 262.0 if lx < 0 else 238.0, 4.0)
    f.box(awning, 8.0, 0.0, 252.0, 252.0, 312.0, 3.0, pitch=-8.5)                 # striped awning, sloping to the front
    f.box(awning, 133.0, 0.0, 224.0, 2.5, 312.0, 24.0)                            # scalloped valance (flat band)
    for k in range(13):
        f.ell(M["bulb_a"] if k % 2 else M["bulb_b"], 136.0, -144.0 + k * 24.0, 209.0, 3.6, 3.6, 3.6, shadow=False)
    for ly in (-90.0, 90.0):
        f.ell(M["bulb_b"], 60.0, ly, 195.0, 9.0, 9.0, 9.0, shadow=False)          # hanging lanterns
        f.cyl(M["black"], 60.0, ly, 200.0, 245.0, 0.6)
    for k in range(10):                                                           # goods on the counter
        ly = -125.0 + k * 28.0 + r.uniform(-5, 5)
        if k % 3 == 0:
            f.box(M["wood_light"], 78.0, ly, 101.2, 28.0, 36.0, 14.0)     # crate sits on the counter top (94.45)
            f.ell(r.choice(M["fruit"]), 78.0, ly, 112.0, 10.0, 10.0, 6.0)
        else:
            for _ in range(3):
                f.ell(r.choice(M["fruit"]), 78.0 + r.uniform(-12, 12), ly + r.uniform(-10, 10), 101.0, 7.0, 7.0, 7.0)
    x, y = to_world(cx, cy, 0.0, 30.0, 0.0)
    # 280 cd (was 480): about 1 m over the lit counter it made a hot spot on the counter and goods
    point(f"stalllight_{int(cy)}", x, y, ZW + 190.0, 280.0, 700.0, color=(255, 170, 100))


def pocket(b, pb, M, cx, cy, r):
    """A seating pocket: two benches facing each other around a round planter, two tall planters at the ends."""
    f = Frame(b, cx, cy, ZW, 0.0)
    fa = Frame(b, cx, cy - 330.0, ZW, 90.0)
    bench(fa, M, 0.0, 0.0)
    fb = Frame(b, cx, cy + 330.0, ZW, -90.0)
    bench(fb, M, 0.0, 0.0)
    pf = Frame(pb, cx, cy, ZW, 0.0)
    pb.addk("roundplanter", round_planter_mesh(), [M["concrete"]], xform(cx, cy, ZW, rng.uniform(0.0, 360.0)))
    # soil mounded just over the lip's inner edge; its top clears the cap's 1.3 cm raised centre
    pb.cyl(M["soil"], cx, cy, ZW + 49.6, ZW + 51.8, 57.0, shadow=False)
    planter_plants(pf, M, 0.0, 0.0, 100.0, 100.0, 50.0, r)
    for dy in (-700.0, 700.0):
        planter_box(Frame(pb, cx, cy + dy, ZW, 0.0), M, 0.0, 0.0, 110.0, 70.0, 70.0, r)


def street_scene(M):
    cb, sb, bb, pb = Batch("cafes"), Batch("stalls"), Batch("seating"), Batch("pockets")
    r = random.Random(1234)
    kinds = ["cafe", "cafe", "stall", "cafe", "cafe", "seat"]
    ncl = nt = nc = nu = nst = nse = 0
    i = 0
    y = -36400.0
    while y < WY1 - 700.0:
        kind = kinds[i % 6]
        if not in_gap(y, 800.0):
            if kind == "cafe":
                t, c, u = cafe(cb, M, -6825.0, y, r)
                nt, nc, nu, ncl = nt + t, nc + c, nu + u, ncl + 1
                # low hedge planter along the edge of the cafe zone
                if not kept_out(-6495.0, y, "cafe hedge planter"):
                    planter_box(Frame(pb, -6495.0, y, ZW, 0.0), M, 0.0, 0.0, 900.0, 44.0, 42.0, r)
                if ncl % 2 == 0:
                    # 200 cd (was 300): it hangs ~60 cm from two umbrella rims and spotted their canopies
                    point(f"cafelight_{int(y)}", -6825.0, y, ZW + 280.0, 200.0, 1000.0, color=(255, 175, 105))
            elif kind == "stall":
                stall(sb, M, -6900.0, y, M["awning"][nst % 3], r)
                nst += 1
            else:
                if not kept_out(-6900.0, y, "seating pocket"):
                    pocket(bb, pb, M, -6900.0, y, r)
                    nse += 1
        i += 1
        y += 1800.0
    for bt in (cb, sb, bb, pb):
        bt.flush()
    L.append(f"cafe clusters: {ncl} ({nt} tables, {nc} chairs, {nu} umbrellas); market stalls: {nst}; seating pockets: {nse}")


# ------------------------------------------------------------------ run
def clear():
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    L.append(f"cleared {len(gone)} old {P}* actors")


def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    clear()
    M = materials()
    A = attach_pts()
    tree_assets()
    pavers(M)
    poles(M, A)
    bollards(M)
    string_lights(M, A)
    trees(M, A)
    furniture(M)
    street_scene(M)
    L.append(f"River Walk keep-out: skipped {KEEPOUT_SKIPPED[0]} tree/palm/planter spots inside the keep-out")
    L.append(f"real lights: {LIGHTS[0]} point + {LIGHTS[1]} spot")
    mine = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    L.append(f"made {len(mine)} actors")


try:
    run()
except Exception as e:   # noqa: BLE001 - report into the log
    import traceback
    L.append(f"FAILED: {e} {traceback.format_exc()[-1200:]}")
try:
    with open(os.path.splitext(__file__)[0] + ".txt", "w") as _f:
        _f.write("\n".join(L))
except Exception:   # noqa: BLE001
    pass
unreal.log("STREETLIFE " + " | ".join(L))
