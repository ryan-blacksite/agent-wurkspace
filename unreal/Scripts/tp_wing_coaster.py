"""1174 tp_wing_coaster (prefix tpvx_, folder City/Attractions/ThemePark/Wing).

SWARM.md row 1174, word for word:
    "Theme park plot `wing`: a wing coaster, seats beside the rail, diving over a lake this job builds
    and through keyholes in themed towers. A `track` ride."

Governing text, the "Everything works" contract (SWARM.md, Dec 17), the part that binds this job,
word for word: "**Rides:** every actor of one ride carries `ride:<id>` (id starts with your prefix). One
WurkRideStation box where you press E and get off, tagged `type:track`, `type:wheel`, `type:tower`,
`type:cable` or `type:balloon` (add `slide` on water slides). Path: point actors labelled
`<prefix>trk_<ride>_<0000>`, tagged WurkRidePoint and `i:<n>`, every 2-5 m (closer on curves; the point's
roll is the track's bank), with `lift`, `launch:<km/h>` or `brake` on the point where that segment starts.
Cars, cabins and baskets: tagged WurkRideCar and `car:<n>`, `seat:<cm>` for seat height." Plus: "Same
add-only rules as every city job: own prefix and folder, `city_clear.Clearance` before every piece,
invented names, no real brands, no browns on furniture, never Ryan's tower or the three empty downtown
lots."

What it builds and where: the `wing` plot of the theme park site (read at run time from
unreal/Scripts/attractions_sites.json, written by job 1162; the wing plot is the third column of the north
row of the 600 x 600 m theme park, 150 x 300 m). On that plot it builds, as new ground over the ocean:
- a paved plot deck 150 x 300 m on a pile ring over the water, with a low perimeter curb,
- WING LAKE, a 90 x 100 m lake sunk into the deck with stone banks and boulders,
- WINGSPEAR, a wing coaster: a closed steel circuit (about 1.2 km) with a station at the south edge,
  a chain lift up the east side to 44 m, a first dive across the lake at 6 m, a low west run through
  the keyhole of THE NEEDLE tower, a second dive across the lake, the WING GATE tower keyhole on the
  run home, a brake run and back into the station. Seats hang beside the rail (wing cars, three cars
  per train). Supports are paired columns with rungs and diagonals, standing on the deck or the lake
  floor,
- the station: platform, canopy, boarding gates, queue switchback, plaza and entry arch,
- planting, bollard lamps, benches and warm point lights.
The ride is wired to the contract above: one WurkRideStation (type:track), a WurkRidePoint actor every
2.5-4.5 m along the whole circuit (roll = bank, `lift` and `brake` tagged), three WurkRideCar actors
(`car:<n>`, `seat:120`), all tagged `ride:tpvx_wing`.

Run in the live editor (PC session only):
    py "Scripts/tp_wing_coaster.py"
Log: tp_wing_coaster.txt next to this script. Never saves. Safe to re-run: it destroys only tpvx_*
actors first. Units are cm, z is up. Ocean surface z -3750.
Model: SubQ Savant 1.4
"""

import json
import math
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "tpvx_"
FOLDER = "City/Attractions/ThemePark/Wing"
GAME = "/Game/City/Attractions/ThemePark/Wing"
RIDE_ID = "tpvx_wing"
SITES_JSON = os.path.join(HERE, "attractions_sites.json")
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt" if "__file__" in globals() else None

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

WATER_Z = -3750.0            # ocean / bay surface
THEME_CAND = (-230000.0, -170000.0, 20000.0, 80000.0)  # sys_attraction_sites THEME_CANDS[0]
DECK_RISE = 250.0            # deck top above the site datum
PLOT_HX, PLOT_HY = 7500.0, 15000.0   # wing plot half extents (150 x 300 m)

LAKE = (-4500.0, 4500.0, -3500.0, 6500.0)   # lx0, lx1, ly0, ly1
LAKE_FLOOR = -300.0          # below deck top
LAKE_WATER = -70.0           # below deck top

GAUGE = 120.0               # rail spacing
RAIL_R = 13.0
RAIL_H = -15.0               # rails below the path point
SPINE_D = 62.0
SPINE_R = 24.0
TRACK_STEP = 150.0          # geometry sampling
POINT_MIN, POINT_MAX = 250.0, 450.0
BANK_K = 1800.0
BANK_MAX = 50.0
SUPPORT_EVERY = 900.0

# Coaster circuit control points, local (lx, ly, z above deck top), in travel order.
# The loop starts on the station straight heading +x and closes back onto it.
CTRL = [
    (-3600.0, -14300.0, 300.0),
    (3600.0, -14300.0, 300.0),
    (5400.0, -13600.0, 420.0),
    (6600.0, -11500.0, 550.0),
    (6800.0, -6000.0, 700.0),
    (6800.0, 0.0, 1800.0),
    (6600.0, 6000.0, 3000.0),
    (6200.0, 9500.0, 3900.0),
    (4800.0, 12000.0, 4300.0),
    (2500.0, 12900.0, 4400.0),
    (0.0, 12900.0, 4300.0),
    (-2000.0, 12000.0, 3900.0),
    (-3200.0, 9800.0, 2900.0),
    (-3600.0, 7000.0, 1700.0),
    (-3700.0, 4500.0, 1000.0),
    (-3400.0, 2000.0, 620.0),
    (-2600.0, -500.0, 950.0),
    (-2000.0, -3000.0, 1200.0),
    (-2600.0, -5200.0, 1350.0),
    (-4200.0, -6500.0, 1400.0),
    (-5800.0, -5600.0, 1550.0),
    (-6400.0, -4000.0, 1750.0),
    (-6200.0, -1500.0, 1950.0),
    (-6200.0, 1500.0, 2200.0),
    (-5800.0, 4500.0, 2400.0),
    (-5000.0, 7500.0, 2500.0),
    (-3000.0, 9500.0, 2550.0),
    (-500.0, 9800.0, 2600.0),
    (1200.0, 8500.0, 2200.0),
    (2200.0, 6000.0, 1400.0),
    (2800.0, 3500.0, 850.0),
    (3200.0, 1200.0, 800.0),
    (3500.0, -1000.0, 1300.0),
    (3900.0, -3000.0, 1500.0),
    (3900.0, -5000.0, 1500.0),
    (3200.0, -7000.0, 1200.0),
    (1500.0, -10000.0, 600.0),
    (500.0, -10800.0, 450.0),
    (-1500.0, -11400.0, 420.0),
    (-3500.0, -11900.0, 400.0),
    (-4900.0, -12100.0, 400.0),
    (-6100.0, -12600.0, 420.0),
    (-6700.0, -13300.0, 450.0),
    (-6300.0, -14000.0, 480.0),
    (-5100.0, -14300.0, 500.0),
    (-4000.0, -14300.0, 340.0),
]

TOWER1 = (-6200.0, 0.0)      # THE NEEDLE, keyhole on the west run
TOWER2 = (3900.0, -5000.0)   # WING GATE, keyhole on the run home

REUSED = {
    "white": "/Game/City/Plazas/M_PLZ_White",
    "steel": "/Game/City/Plazas/M_PLZ_Steel",
    "stone": "/Game/City/Plazas/M_PLZ_Stone",
    "black": "/Game/City/Plazas/M_PLZ_Black",
    "darkmetal": "/Game/City/Plazas/M_PLZ_DarkMetal",
    "concrete": "/Game/City/Plazas/M_PLZ_Concrete",
    "water": "/Game/Bay/M_Bay_Water",
    "glass": "/Game/City/Furniture/M_Furn_Glass",
    "glowwarm": "/Game/City/Signage/M_SGN_GlowWarm",
    "glowwhite": "/Game/City/Signage/M_SGN_GlowWhite",
    "benchslat": "/Game/Bay/ParkDetail/M_ParkX_BenchSlat",
    "benchmetal": "/Game/Bay/ParkDetail/M_ParkX_BlackMetal",
    "green": "/Game/City/Furniture/M_Furn_Green",
}
PALM = "/Game/Exterior/Props/SM_ext_palm"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

OWN_MATS = {
    "track": ((0.55, 0.10, 0.08), 0.45, 0.35, 0.0),
    "rail": ((0.88, 0.89, 0.92), 0.22, 0.90, 0.0),
    "tower": ((0.72, 0.62, 0.47), 0.85, 0.0, 0.0),
    "towerdark": ((0.15, 0.16, 0.19), 0.60, 0.25, 0.0),
    "lakebed": ((0.04, 0.09, 0.11), 0.35, 0.0, 0.0),
    "glowteal": ((0.10, 0.72, 0.66), 0.30, 0.0, 4.0),
    "glowamber": ((1.00, 0.52, 0.10), 0.30, 0.0, 4.0),
    "car": ((0.80, 0.18, 0.07), 0.35, 0.30, 0.0),
    "seat": ((0.05, 0.05, 0.06), 0.75, 0.0, 0.0),
}

L = []
CNT = {}
MAT = {}
CLEAR = None
PLOT = None
TEXTS = []
LIGHTS = []


def log(msg):
    L.append(str(msg))
    print("[tpvx] " + str(msg))


def bump(key, n=1):
    CNT[key] = CNT.get(key, 0) + n


def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(float(sx), float(sy), float(sz)))


def norm(v):
    ln = math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2])
    return (v[0] / ln, v[1] / ln, v[2] / ln) if ln > 1e-9 else (0.0, 0.0, 1.0)


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def wrap_deg(d):
    while d > 180.0:
        d -= 360.0
    while d < -180.0:
        d += 360.0
    return d


# ------------------------------------------------------------------ materials
_pos = [0]


def _node(mat, cls):
    _pos[0] += 1
    return mel.create_material_expression(mat, cls, -1200 + (_pos[0] % 10) * 140, (_pos[0] // 10) * 120)


def _const3(mat, rgb):
    e = _node(mat, unreal.MaterialExpressionConstant3Vector)
    e.set_editor_property("constant", unreal.LinearColor(float(rgb[0]), float(rgb[1]), float(rgb[2]), 1.0))
    return e


def _const(mat, value):
    e = _node(mat, unreal.MaterialExpressionConstant)
    e.set_editor_property("r", float(value))
    return e


def make_mat(name, rgb, rough=0.8, metal=0.0, emit=0.0):
    path = f"{GAME}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, GAME, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as ex:  # noqa: BLE001
        log(f"material {name}: used_with_instanced_static_meshes not set ({ex})")
    mel.connect_material_property(_const3(m, rgb), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(_const(m, rough), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(_const(m, metal), "", MP.MP_METALLIC)
    if emit:
        mel.connect_material_property(_const3(m, (rgb[0] * emit, rgb[1] * emit, rgb[2] * emit)), "",
                                      MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def build_materials():
    for key, path in REUSED.items():
        MAT[key] = unreal.load_asset(path)
        bump("materials_reused")
    for key, (rgb, rough, metal, emit) in OWN_MATS.items():
        MAT[key] = make_mat("M_Tpvx_" + key.capitalize(), rgb, rough, metal, emit)
        bump("materials_made")
    log(f"materials: {CNT.get('materials_reused', 0)} reused from main, "
        f"{CNT.get('materials_made', 0)} made in {GAME}")


# ------------------------------------------------------------------ instancing
_sds = [None]


def _subobject_subsystem():
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    return _sds[0]


def _add_component(actor, cls):
    so = _subobject_subsystem()
    root = so.k2_gather_subobject_data_for_instance(actor)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(
        parent_handle=root, new_class=cls, blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    return unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))


def ism_actor(label, sm, mat, transforms, shadow=True, folder=None):
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    if sm is None:
        raise RuntimeError(f"mesh for {label} did not load")
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(label if label.startswith(P) else P + label)
    a.set_folder_path(folder or FOLDER)
    comp = _add_component(a, unreal.InstancedStaticMeshComponent)
    comp.set_static_mesh(sm)
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for m_ in comp.get_materials():
        if m_ is not None:
            try:
                mel.set_base_material_usage(m_.get_base_material(),
                                            unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
            except Exception:  # noqa: BLE001
                pass
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


def part_actor(label, parts, tags, folder=None, loc=(0.0, 0.0, 0.0), yaw=0.0):
    """One movable actor made of several static mesh components (the coaster cars)."""
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(*loc), unreal.Rotator(yaw=yaw))
    a.set_actor_label(label if label.startswith(P) else P + label)
    a.set_folder_path(folder or FOLDER)
    try:
        a.root_component.set_mobility(unreal.ComponentMobility.MOVABLE)
    except Exception:  # noqa: BLE001
        pass
    for (mesh, mat, (px, py, pz), (ry, rp, rr), (sx, sy, sz)) in parts:
        comp = _add_component(a, unreal.StaticMeshComponent)
        comp.set_static_mesh(unreal.load_asset(mesh) if isinstance(mesh, str) else mesh)
        if mat is not None:
            comp.set_material(0, mat)
        comp.set_mobility(unreal.ComponentMobility.MOVABLE)
        comp.set_relative_location(unreal.Vector(px, py, pz), False, False)
        comp.set_relative_rotation(unreal.Rotator(roll=rr, pitch=rp, yaw=ry), False, False)
        comp.set_relative_scale3d(unreal.Vector(sx, sy, sz))
    a.set_editor_property("tags", [unreal.Name(t) for t in tags])
    return a


class Batch:
    """Queues instances by part key (one mesh + one material + one folder per key)."""

    def __init__(self):
        self.q = {}

    def add(self, key, mesh, mat, t, shadow=True, folder=None):
        e = self.q.setdefault(key, [mesh, mat, [], shadow, folder or FOLDER])
        if e[0] != mesh:
            raise ValueError(f"{P}part {key} mixes meshes")
        if e[1] is not mat:
            raise ValueError(f"{P}part {key} mixes materials")
        e[2].append(t)

    def flush(self):
        actors = instances = 0
        for key in sorted(self.q):
            mesh, mat, ts, shadow, folder = self.q[key]
            if not ts:
                continue
            ism_actor(P + key, mesh, mat, ts, shadow, folder)
            actors += 1
            instances += len(ts)
        self.q = {}
        return actors, instances


BT = Batch()


def box(key, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, shadow=True, folder=None):
    if min(sx, sy, sz) < 0.5:
        bump("degenerate_skipped")
        return
    BT.add(key, CUBE, MAT[mat], xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0),
           shadow, folder)


def bar(key, mat, a, b, r, mesh=CYL, elong=0.0, shadow=True, folder=None):
    dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    if ln < 1.0 or r < 0.4:
        bump("degenerate_skipped")
        return
    pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
    yaw = math.degrees(math.atan2(dy, dx))
    BT.add(key, mesh, MAT[mat],
           xform((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0, (a[2] + b[2]) / 2.0,
                 yaw=yaw, pitch=pitch, sx=r / 50.0, sy=r / 50.0, sz=(ln + elong) / 100.0),
           shadow, folder)


# ------------------------------------------------------------------ site
class Plot:
    def __init__(self, rect, z):
        self.x0, self.x1, self.y0, self.y1 = rect
        self.cx = (self.x0 + self.x1) / 2.0
        self.cy = (self.y0 + self.y1) / 2.0
        self.site_z = z
        self.z0 = z + DECK_RISE

    def w2(self, lx, ly):
        return (self.cx + lx, self.cy + ly)

    def w3(self, lx, ly, lz):
        return (self.cx + lx, self.cy + ly, self.z0 + lz)


def load_site():
    rect, z, note = None, WATER_Z, ""
    try:
        with open(SITES_JSON, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        wing = (((data.get("sites") or {}).get("theme_park") or {}).get("plots") or {}).get("wing") or {}
        if all(k in wing for k in ("x0", "x1", "y0", "y1", "z")):
            rect = (float(wing["x0"]), float(wing["x1"]), float(wing["y0"]), float(wing["y1"]))
            z = float(wing["z"])
            note = "from attractions_sites.json (job 1162)"
    except Exception as ex:  # noqa: BLE001
        note = f"attractions_sites.json not read ({ex})"
    if rect is None:
        x0, x1, y0, y1 = THEME_CAND
        w = (x1 - x0) / 4.0
        ym = (y0 + y1) / 2.0
        rect = (x0 + 2.0 * w, x0 + 3.0 * w, ym, y1)
        z = WATER_Z
        note = (note + "; " if note else "") + "fallback: THEME_CANDS[0] wing plot"
    if rect[1] - rect[0] < 9000.0 or rect[3] - rect[2] < 9000.0:
        raise RuntimeError(f"wing plot too small: {rect}")
    log(f"site: wing plot ({rect[0]:.0f}..{rect[1]:.0f}, {rect[2]:.0f}..{rect[3]:.0f}) "
        f"datum z {z:.0f} ({note})")
    return rect, z


def sample_ground(plot):
    zs = []
    for lx, ly in ((0.0, 0.0), (-6000.0, -12000.0), (6000.0, -12000.0),
                   (-6000.0, 12000.0), (6000.0, 12000.0), (-6000.0, 0.0), (6000.0, 0.0)):
        x, y = plot.w2(lx, ly)
        try:
            g = CLEAR.ground(x, y)
        except Exception:  # noqa: BLE001
            g = None
        if g is not None:
            zs.append(g)
    zs.sort()
    base = zs[len(zs) // 2] if zs else plot.site_z
    base = max(base, plot.site_z, WATER_Z)
    log(f"ground samples under the plot: {[round(v) for v in zs]} -> base {base:.0f}, "
        f"deck top {base + DECK_RISE:.0f}")
    return base


def clear_ok(x0, x1, y0, y1, z0, z1, what):
    why = CLEAR.blocked_by(x0, x1, y0, y1, z0, z1)
    if why is None or str(why).startswith(P):
        return True
    log(f"skip {what}: blocked by {why}")
    return False


# ------------------------------------------------------------------ track math
class Track:
    def __init__(self, ctrl, step):
        poly = cr_closed(ctrl, 40)
        seg = [math.dist(poly[i], poly[(i + 1) % len(poly)]) for i in range(len(poly))]
        total = sum(seg)
        n = max(60, int(round(total / step)))
        self.step = total / n
        pts = []
        acc = 0.0
        idx = 0
        for k in range(n):
            target = k * self.step
            while idx < len(seg) - 1 and acc + seg[idx] < target:
                acc += seg[idx]
                idx += 1
            t = (target - acc) / seg[idx]
            a, b = poly[idx], poly[(idx + 1) % len(poly)]
            pts.append(tuple(a[j] + (b[j] - a[j]) * t for j in range(3)))
        self.pts = pts
        self.n = n
        self.total = n * self.step
        tan, head, pitch = [], [], []
        for i in range(n):
            nx = pts[(i + 1) % n]
            pv = pts[(i - 1) % n]
            t = norm((nx[0] - pv[0], nx[1] - pv[1], nx[2] - pv[2]))
            tan.append(t)
            head.append(math.degrees(math.atan2(t[1], t[0])))
            pitch.append(math.degrees(math.atan2(t[2], math.hypot(t[0], t[1]))))
        self.tan, self.head, self.pitch = tan, head, pitch
        raw = []
        for i in range(n):
            dh = wrap_deg(head[(i + 1) % n] - head[(i - 1) % n])
            k = math.radians(dh) / (2.0 * self.step)
            raw.append(max(-BANK_MAX, min(BANK_MAX, math.degrees(-k) * BANK_K)))
        win = 9
        bank = []
        for i in range(n):
            tot = 0.0
            for j in range(-win, win + 1):
                tot += raw[(i + j) % n]
            bank.append(tot / (2 * win + 1))
        self.bank = bank
        self.up, self.right = [], []
        for i in range(n):
            t = tan[i]
            zc = dot((0.0, 0.0, 1.0), t)
            up0 = norm((0.0 - t[0] * zc, 0.0 - t[1] * zc, 1.0 - t[2] * zc))
            right0 = norm(cross(up0, t))
            br = math.radians(bank[i])
            cb, sb = math.cos(br), math.sin(br)
            self.up.append(tuple(cb * up0[j] - sb * right0[j] for j in range(3)))
            self.right.append(tuple(cb * right0[j] + sb * up0[j] for j in range(3)))

    def at(self, i):
        i %= self.n
        return self.pts[i], self.up[i], self.right[i]

    def nearest_i(self, lx, ly):
        best, bi = 1e18, 0
        for i, p in enumerate(self.pts):
            d = (p[0] - lx) ** 2 + (p[1] - ly) ** 2
            if d < best:
                best, bi = d, i
        return bi


def cr_closed(ctrl, per_seg):
    out = []
    n = len(ctrl)
    for i in range(n):
        p0, p1, p2, p3 = ctrl[(i - 1) % n], ctrl[i], ctrl[(i + 1) % n], ctrl[(i + 2) % n]
        for k in range(per_seg):
            t = k / float(per_seg)
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * (2.0 * p1[j] + (-p0[j] + p2[j]) * t
                                    + (2.0 * p0[j] - 5.0 * p1[j] + 4.0 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3.0 * p1[j] - 3.0 * p2[j] + p3[j]) * t3)
                             for j in range(3)))
    return out


# ------------------------------------------------------------------ ground and lake
def build_ground(plot):
    z0 = plot.z0
    rects = [
        ("deck_s", (-PLOT_HX, PLOT_HX, -PLOT_HY, LAKE[2])),
        ("deck_n", (-PLOT_HX, PLOT_HX, LAKE[3], PLOT_HY)),
        ("deck_w", (-PLOT_HX, LAKE[0], LAKE[2], LAKE[3])),
        ("deck_e", (LAKE[1], PLOT_HX, LAKE[2], LAKE[3])),
    ]
    for key, (x0, x1, y0, y1) in rects:
        wx0, wy0 = plot.w2(x0, y0)
        wx1, wy1 = plot.w2(x1, y1)
        if not clear_ok(wx0, wx1, wy0, wy1, z0 - 120.0, z0 + 60.0, f"deck {key}"):
            continue
        box(key, "concrete", (wx0 + wx1) / 2.0, (wy0 + wy1) / 2.0, z0 - 40.0,
            wx1 - wx0, wy1 - wy0, 80.0, folder=FOLDER + "/Ground")
        CLEAR.claim(wx0, wx1, wy0, wy1, z0 - 120.0, z0 + 60.0)
        bump("deck_tiles")
    # perimeter curb, with a gap on the south side for the entry path
    zc = z0 + 30.0
    curbs = [
        ((-PLOT_HX, PLOT_HX, PLOT_HY - 40.0, PLOT_HY), "n"),
        ((-PLOT_HX, PLOT_HX, -PLOT_HY, -PLOT_HY + 40.0), "s"),
        ((-PLOT_HX, -PLOT_HX + 40.0, -PLOT_HY, PLOT_HY), "w"),
        ((PLOT_HX - 40.0, PLOT_HX, -PLOT_HY, PLOT_HY), "e"),
    ]
    for (x0, x1, y0, y1), side in curbs:
        wx0, wy0 = plot.w2(x0, y0)
        wx1, wy1 = plot.w2(x1, y1)
        if side == "s":
            continue  # open to the park path
        box("curb_" + side, "stone", (wx0 + wx1) / 2.0, (wy0 + wy1) / 2.0, zc,
            wx1 - wx0, wy1 - wy0, 60.0, folder=FOLDER + "/Ground")
    # pile ring under the deck edge
    for side in range(4):
        for t in range(-14000, 14001, 2500):
            if side < 2:
                lx, ly = t, (PLOT_HY - 200.0) * (1 if side == 0 else -1)
            else:
                lx, ly = (PLOT_HX - 200.0) * (1 if side == 2 else -1), t
            x, y = plot.w2(lx, ly)
            bar("deck_pile", "darkmetal", (x, y, z0 - 90.0), (x, y, z0 - 650.0), 22.0,
                folder=FOLDER + "/Ground")
    bump("pile_ring")
    log(f"deck: {CNT.get('deck_tiles', 0)} slabs, curb, pile ring; top z {z0:.0f}")


def build_lake(plot):
    z0 = plot.z0
    x0, x1, y0, y1 = LAKE
    wx0, wy0 = plot.w2(x0, y0)
    wx1, wy1 = plot.w2(x1, y1)
    if not clear_ok(wx0, wx1, wy0, wy1, z0 + LAKE_FLOOR - 60.0, z0 + 40.0, "lake"):
        log("lake skipped (blocked); the coaster will still be built")
        return False
    CLEAR.claim(wx0, wx1, wy0, wy1, z0 + LAKE_FLOOR - 60.0, z0 + 40.0)
    box("lake_floor", "lakebed", (wx0 + wx1) / 2.0, (wy0 + wy1) / 2.0, z0 + LAKE_FLOOR - 30.0,
        wx1 - wx0, wy1 - wy0, 60.0, folder=FOLDER + "/Lake")
    box("lake_water", "water", (wx0 + wx1) / 2.0, (wy0 + wy1) / 2.0, z0 + LAKE_WATER - 8.0,
        wx1 - wx0 - 40.0, wy1 - wy0 - 40.0, 16.0, shadow=False, folder=FOLDER + "/Lake")
    wall_h = LAKE_WATER - LAKE_FLOOR
    zw = z0 + (LAKE_FLOOR + LAKE_WATER) / 2.0
    for key, (bx0, bx1, by0, by1) in {
        "lake_wall_s": (wx0, wx1, wy0, wy0 + 60.0),
        "lake_wall_n": (wx0, wx1, wy1 - 60.0, wy1),
        "lake_wall_w": (wx0, wx0 + 60.0, wy0, wy1),
        "lake_wall_e": (wx1 - 60.0, wx1, wy0, wy1),
    }.items():
        box(key, "stone", (bx0 + bx1) / 2.0, (by0 + by1) / 2.0, zw,
            bx1 - bx0, by1 - by0, wall_h, folder=FOLDER + "/Lake")
    # coping ring just above the deck
    box("lake_coping_s", "white", (wx0 + wx1) / 2.0, wy0 + 20.0, z0 + 8.0, wx1 - wx0, 60.0, 16.0,
        folder=FOLDER + "/Lake")
    box("lake_coping_n", "white", (wx0 + wx1) / 2.0, wy1 - 20.0, z0 + 8.0, wx1 - wx0, 60.0, 16.0,
        folder=FOLDER + "/Lake")
    box("lake_coping_w", "white", wx0 + 20.0, (wy0 + wy1) / 2.0, z0 + 8.0, 60.0, wy1 - wy0, 16.0,
        folder=FOLDER + "/Lake")
    box("lake_coping_e", "white", wx1 - 20.0, (wy0 + wy1) / 2.0, z0 + 8.0, 60.0, wy1 - wy0, 16.0,
        folder=FOLDER + "/Lake")
    # boulders round the banks
    for i, (bx, by) in enumerate(((-3600.0, 2600.0), (-900.0, 4300.0), (1700.0, -2300.0),
                                 (3300.0, 3200.0), (-2500.0, -2700.0), (600.0, 5400.0))):
        wx, wy = plot.w2(bx, by)
        bump("lake_boulder")
        BT.add("lake_boulder", SPHERE, MAT["stone"],
               xform(wx, wy, z0 + 30.0, yaw=i * 37.0, sx=1.6, sy=1.1, sz=0.8), True,
               FOLDER + "/Lake")
    bump("lake")
    log(f"lake: {wx1 - wx0:.0f} x {wy1 - wy0:.0f} cm basin, water at z {z0 + LAKE_WATER:.0f}")
    return True


# ------------------------------------------------------------------ track
def build_track(plot, trk):
    folder = FOLDER + "/Track"
    for i in range(trk.n):
        j = (i + 1) % trk.n
        p0, u0, r0 = trk.at(i)
        p1, u1, r1 = trk.at(j)
        w0 = plot.w3(*p0)
        w1 = plot.w3(*p1)
        for side, key in ((-1.0, "track_rail_l"), (1.0, "track_rail_r")):
            a = tuple(w0[k] + r0[k] * GAUGE / 2.0 * side + u0[k] * RAIL_H for k in range(3))
            b = tuple(w1[k] + r1[k] * GAUGE / 2.0 * side + u1[k] * RAIL_H for k in range(3))
            bar(key, "rail", a, b, RAIL_R, elong=12.0, folder=folder)
        a = tuple(w0[k] - u0[k] * SPINE_D for k in range(3))
        b = tuple(w1[k] - u1[k] * SPINE_D for k in range(3))
        bar("track_spine", "track", a, b, SPINE_R, elong=14.0, folder=folder)
        bump("track_segments")
        if i % 2 == 0:
            wc = plot.w3(p0[0], p0[1], p0[2] - 24.0)
            box("track_tie", "darkmetal", wc[0], wc[1], wc[2], 22.0, GAUGE + 80.0, 10.0,
                yaw=trk.head[i], pitch=trk.pitch[i], roll=trk.bank[i], folder=folder)
            bump("track_ties")
    log(f"track: {trk.n} segments, {trk.total / 100.0:.0f} m loop, step {trk.step:.1f} cm")


def in_lake(lx, ly):
    return LAKE[0] <= lx <= LAKE[1] and LAKE[2] <= ly <= LAKE[3]


def build_supports(plot, trk):
    z0 = plot.z0
    folder = FOLDER + "/Track"
    s = 0.0
    nxt = SUPPORT_EVERY * 0.5
    while s < trk.n * trk.step - 1.0:
        i = int(s / trk.step) % trk.n
        p, _u, r = trk.at(i)
        lx, ly, lz = p
        skip = abs(lx) < 4300.0 and ly < -13300.0
        skip = skip or (lx - TOWER1[0]) ** 2 + (ly - TOWER1[1]) ** 2 < 1300.0 ** 2
        skip = skip or (lx - TOWER2[0]) ** 2 + (ly - TOWER2[1]) ** 2 < 1300.0 ** 2
        over_lake = in_lake(lx, ly)
        ground = z0 + LAKE_FLOOR if over_lake else z0
        if not skip and lz > 520.0:
            wx, wy = plot.w2(lx, ly)
            x0, x1 = wx - 180.0, wx + 180.0
            y0, y1 = wy - 180.0, wy + 180.0
            if clear_ok(x0, x1, y0, y1, ground - 40.0, z0 + lz, f"support at ({lx:.0f},{ly:.0f})"):
                tops = []
                for side in (-1.0, 1.0):
                    bx = wx + r[0] * 120.0 * side
                    by = wy + r[1] * 120.0 * side
                    bz = z0 + lz - 90.0
                    bar("support_col", "white", (bx, by, ground), (bx, by, bz), 15.0, folder=folder)
                    box("support_foot", "concrete", bx, by, ground + 15.0, 110.0, 110.0, 30.0,
                        folder=folder)
                    tops.append((bx, by, bz))
                box("support_cap", "darkmetal", wx, wy, tops[0][2] - 10.0, 340.0, 90.0, 30.0,
                    yaw=trk.head[i], folder=folder)
                zz = ground + 900.0
                k = 0
                while zz < tops[0][2] - 400.0:
                    bar("support_rung", "steel", (tops[0][0], tops[0][1], zz),
                        (tops[1][0], tops[1][1], zz), 5.0, folder=folder)
                    if k % 2 == 0:
                        bar("support_brace", "steel", (tops[0][0], tops[0][1], zz),
                            (tops[1][0], tops[1][1], min(zz + 900.0, tops[0][2] - 200.0)), 5.0,
                            folder=folder)
                    else:
                        bar("support_brace", "steel", (tops[1][0], tops[1][1], zz),
                            (tops[0][0], tops[0][1], min(zz + 900.0, tops[0][2] - 200.0)), 5.0,
                            folder=folder)
                    zz += 900.0
                    k += 1
                bump("supports")
        s = nxt
        nxt += SUPPORT_EVERY
    log(f"supports: {CNT.get('supports', 0)} paired column bents")


# ------------------------------------------------------------------ towers
def tower(plot, centre, zopen, height, style, name, face_yaw):
    z0 = plot.z0
    ox, oy = centre
    folder = FOLDER + "/Towers"
    half = 900.0
    wall = 260.0
    inner = half - wall

    def tp(tx, ty):
        x, y = plot.w2(ox, oy)
        c, s = math.cos(math.radians(face_yaw)), math.sin(math.radians(face_yaw))
        return (x + c * tx - s * ty, y + s * tx + c * ty)

    def tbox(key, mat, tx, ty, tz, sx, sy, sz, shadow=True):
        x, y = tp(tx, ty)
        box(key, mat, x, y, z0 + tz, sx, sy, sz, yaw=face_yaw, shadow=shadow, folder=folder)

    h = zopen + height
    wx, wy = tp(0.0, 0.0)
    if not clear_ok(wx - 1300.0, wx + 1300.0, wy - 1300.0, wy + 1300.0, z0, z0 + h + 1000.0,
                    f"tower {name}"):
        return None
    CLEAR.claim(wx - 1300.0, wx + 1300.0, wy - 1300.0, wy + 1300.0, z0, z0 + h + 1000.0)
    tbox("tower_base", "stone", 0.0, 0.0, 40.0, 2.0 * half + 300.0, 2.0 * half + 300.0, 80.0)
    for sgn in (-1.0, 1.0):
        tbox("tower_wall", "tower", sgn * (inner + wall / 2.0), 0.0, h / 2.0, wall, 2.0 * half, h)
        tbox("tower_wall", "tower", 0.0, sgn * (inner + wall / 2.0), (zopen - 450.0) / 2.0,
             2.0 * inner, wall, zopen - 450.0)
        tbox("tower_wall", "tower", 0.0, sgn * (inner + wall / 2.0), (zopen + 450.0 + h) / 2.0,
             2.0 * inner, wall, h - zopen - 450.0)
        # opening frame: jambs and lintel/sill, proud of the face, never across the hole
        tbox("tower_trim", "towerdark", 0.0, sgn * (half + 8.0), zopen + 470.0,
             2.0 * inner + 140.0, 16.0, 40.0)
        tbox("tower_trim", "towerdark", 0.0, sgn * (half + 8.0), zopen - 470.0,
             2.0 * inner + 140.0, 16.0, 40.0)
        for side in (-1.0, 1.0):
            tbox("tower_trim", "towerdark", side * (inner - 20.0), sgn * (half + 8.0), zopen,
                 40.0, 16.0, 900.0)
        tbox("tower_glow", "glowteal", 0.0, sgn * (half + 18.0), zopen - 430.0, 2.0 * inner + 100.0,
             10.0, 20.0, shadow=False)
        tbox("tower_glow", "glowteal", 0.0, sgn * (half + 18.0), zopen + 430.0, 2.0 * inner + 100.0,
             10.0, 20.0, shadow=False)
    tbox("tower_cornice", "towerdark", 0.0, 0.0, h + 60.0, 2.0 * half + 260.0, 2.0 * half + 260.0, 120.0)
    for k in range(4):
        a = -1.0 if k % 2 == 0 else 1.0
        b = -1.0 if k < 2 else 1.0
        tbox("tower_merlon", "tower", a * (half - 60.0), b * (half - 60.0), h + 190.0, 260.0, 260.0, 140.0)
    if style == "spire":
        sx_, sy_ = tp(0.0, 0.0)
        BT.add("tower_spire", CONE, MAT["glowteal"],
               xform(sx_, sy_, z0 + h + 420.0, yaw=face_yaw,
                     sx=2.0 * half / 100.0, sy=2.0 * half / 100.0, sz=6.0), True, folder)
        BT.add("tower_orb", SPHERE, MAT["glowamber"],
               xform(sx_, sy_, z0 + h + 780.0, sx=0.9, sy=0.9, sz=0.9), True, folder)
    else:
        tbox("tower_roof", "towerdark", 0.0, 0.0, h + 150.0, 2.0 * half + 100.0, 2.0 * half + 100.0, 60.0)
        for k in range(4):
            a = -0.5 if k % 2 == 0 else 0.5
            b = -0.5 if k < 2 else 0.5
            tbox("tower_beacon", "glowamber", a * half, b * half, h + 230.0, 90.0, 90.0, 90.0,
                 shadow=False)
    # windows
    for wz in (700.0, zopen + 900.0, h - 400.0):
        for sgn in (-1.0, 1.0):
            for off in (-420.0, 420.0):
                tbox("tower_window", "glowwarm", off, sgn * (half + 4.0), wz, 160.0, 8.0, 300.0,
                     shadow=False)
    tbox("tower_banner", "track", 0.0, -(half + 6.0), h - 500.0, 500.0, 10.0, 700.0)
    log(f"tower {name}: at ({ox:.0f},{oy:.0f}) yaw {face_yaw:.0f}, opening z {zopen:.0f}, top {z0 + h:.0f}")
    return h


def build_towers(plot, trk):
    i1 = trk.nearest_i(TOWER1[0], TOWER1[1])
    i2 = trk.nearest_i(TOWER2[0], TOWER2[1])
    p1, _, _ = trk.at(i1)
    p2, _, _ = trk.at(i2)
    h1 = tower(plot, TOWER1, p1[2], 1300.0, "spire", "THE NEEDLE", trk.head[i1])
    h2 = tower(plot, TOWER2, p2[2], 1500.0, "battlement", "WING GATE", trk.head[i2])
    return (i1, p1[2], h1), (i2, p2[2], h2)


# ------------------------------------------------------------------ station, plaza, queue
def queue_rail(plot, x0, y0, x1, y1, z=8.0):
    xa, ya = plot.w2(x0, y0)
    xb, yb = plot.w2(x1, y1)
    ln = math.hypot(xb - xa, yb - ya)
    n = max(1, int(ln / 220.0))
    for k in range(n + 1):
        t = k / float(n)
        x, y = xa + (xb - xa) * t, ya + (yb - ya) * t
        bar("queue_post", "steel", (x, y, plot.z0 + z), (x, y, plot.z0 + z + 110.0), 4.0,
            folder=FOLDER + "/Station")
    bar("queue_rail", "steel", (xa, ya, plot.z0 + z + 108.0), (xb, yb, plot.z0 + z + 108.0), 4.5,
        folder=FOLDER + "/Station")


def build_station(plot):
    z0 = plot.z0
    folder = FOLDER + "/Station"
    ly = -14300.0
    px0, px1 = -3600.0, 3600.0
    # platform (north of the track)
    wax0, way0 = plot.w2(px0, ly + 250.0)
    wax1, way1 = plot.w2(px1, ly + 800.0)
    if not clear_ok(wax0, wax1, way0, way1, z0, z0 + 700.0, "station platform"):
        log("station skipped (blocked)")
        return
    box("station_platform", "concrete", (wax0 + wax1) / 2.0, (way0 + way1) / 2.0, z0 + 100.0,
        wax1 - wax0, way1 - way0, 200.0, folder=folder)
    CLEAR.claim(wax0, wax1, way0, way1, z0, z0 + 700.0)
    box("station_edge", "white", (wax0 + wax1) / 2.0, way0 + 12.0, z0 + 205.0,
        wax1 - wax0, 24.0, 10.0, shadow=False, folder=folder)
    # canopy over the platform
    for k in range(-4, 5):
        lx = k * 800.0
        for yy in (ly + 350.0, ly + 720.0):
            x, y = plot.w2(lx, yy)
            bar("station_post", "steel", (x, y, z0 + 200.0), (x, y, z0 + 520.0), 7.0, folder=folder)
    wcx, wcy = plot.w2(0.0, ly + 535.0)
    box("station_canopy", "white", wcx, wcy, z0 + 534.0, px1 - px0 + 200.0, 650.0, 28.0,
        folder=folder)
    box("station_fascia", "track", wcx, wcy, z0 + 560.0, px1 - px0 + 200.0, 660.0, 24.0,
        folder=folder)
    # boarding gates along the platform edge
    for k in range(-3, 4):
        lx = k * 900.0 + 450.0
        x, y = plot.w2(lx, ly + 280.0)
        bar("gate_post", "darkmetal", (x, y, z0 + 200.0), (x, y, z0 + 320.0), 5.0, folder=folder)
    # plaza north of the platform
    pax0, pay0 = plot.w2(-3600.0, -13500.0)
    pax1, pay1 = plot.w2(3600.0, -12200.0)
    box("plaza_pave", "stone", (pax0 + pax1) / 2.0, (pay0 + pay1) / 2.0, z0 + 4.0,
        pax1 - pax0, pay1 - pay0, 8.0, folder=folder)
    # queue switchback on the plaza
    for k in range(4):
        yy = ly + 1550.0 + k * 300.0
        xa = -1400.0 if k % 2 == 0 else 1400.0
        xb = 1400.0 if k % 2 == 0 else -1400.0
        queue_rail(plot, xa, yy, xb, yy)
        if k < 3:
            queue_rail(plot, xb, yy, xb, yy + 300.0)
    # entry walk west of the platform, from the south edge up to the plaza
    ex0, ey0 = plot.w2(-4300.0, -PLOT_HY)
    ex1, ey1 = plot.w2(-3800.0, -12300.0)
    box("entry_path", "stone", (ex0 + ex1) / 2.0, (ey0 + ey1) / 2.0, z0 + 4.0,
        ex1 - ex0, ey1 - ey0, 8.0, folder=folder)
    # entry arch over the path start
    for sgn in (-1.0, 1.0):
        x, y = plot.w2(-4050.0 + sgn * 350.0, -14800.0)
        bar("arch_post", "white", (x, y, z0), (x, y, z0 + 520.0), 14.0, folder=folder)
    x0a, y0a = plot.w2(-4400.0, -14800.0)
    x1a, y1a = plot.w2(-3700.0, -14800.0)
    bar("arch_beam", "track", (x0a, y0a, z0 + 540.0), (x1a, y1a, z0 + 540.0), 18.0, folder=folder)
    TEXTS.append(("station_sign", "WINGSPEAR", *plot.w3(0.0, -13850.0, 640.0), 90.0, 90.0))
    TEXTS.append(("arch_sign", "WINGSPEAR COASTER", *plot.w3(-4050.0, -14740.0, 450.0), 90.0, 52.0))
    TEXTS.append(("height_sign", "44 M", *plot.w3(2200.0, -13400.0, 300.0), 90.0, 40.0))
    LIGHTS.append(("station", *plot.w3(0.0, -13600.0, 500.0), 80.0, 1500.0, (255, 206, 150)))
    LIGHTS.append(("plaza", *plot.w3(0.0, -12600.0, 420.0), 60.0, 1200.0, (255, 214, 160)))
    LIGHTS.append(("entry", *plot.w3(-4050.0, -14600.0, 400.0), 45.0, 1000.0, (210, 240, 255)))
    bump("station")
    log("station: platform, canopy, gates, queue switchback, plaza, entry walk and arch")


def build_ride_actors(plot, trk):
    z0 = plot.z0
    folder = FOLDER + "/Ride"
    tags_base = ["ride:" + RIDE_ID]
    # station
    sx, sy = plot.w2(0.0, -14020.0)
    a = eas.spawn_actor_from_object(unreal.load_asset(CUBE), unreal.Vector(sx, sy, z0 + 210.0),
                                   unreal.Rotator())
    a.set_actor_label(P + "station")
    a.set_folder_path(folder)
    a.set_actor_scale3d(unreal.Vector(9.0, 3.0, 0.2))
    a.static_mesh_component.set_material(0, MAT["black"])
    a.set_editor_property("tags", [unreal.Name(t) for t in tags_base + ["WurkRideStation", "type:track"]])
    log(f"ride station actor at ({sx:.0f},{sy:.0f},{z0 + 210.0:.0f}) tag type:track")
    # path points
    sel = []
    acc = 0.0
    for i in range(trk.n):
        if i == 0:
            sel.append(0)
            acc = 0.0
            continue
        acc += trk.step
        spacing = POINT_MIN if abs(trk.bank[i]) > 12.0 else POINT_MAX
        if acc >= spacing - 1.0:
            sel.append(i)
            acc = 0.0
    gap = (trk.n - sel[-1]) * trk.step
    if gap > 240.0:
        mid = ((sel[-1] + trk.n) // 2) % trk.n
        if mid not in sel:
            sel.append(mid)
            sel.sort()
    n_lift = n_brake = 0
    for n, i in enumerate(sel):
        p = trk.pts[i]
        wx, wy, wz = plot.w3(*p)
        a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(wx, wy, wz),
                                       unreal.Rotator(roll=trk.bank[i], pitch=trk.pitch[i],
                                                      yaw=trk.head[i]))
        a.set_actor_label(f"{P}trk_wing_{n:04d}")
        a.set_folder_path(folder)
        tags = tags_base + ["WurkRidePoint", f"i:{n}"]
        if p[0] > 5000.0 and -6500.0 < p[1] < 9000.0 and trk.pitch[i] > 2.0 and p[2] < 4250.0:
            tags.append("lift")
            n_lift += 1
        if n >= len(sel) - 8:   # the last points, running into the station
            tags.append("brake")
            n_brake += 1
        a.set_editor_property("tags", [unreal.Name(t) for t in tags])
    bump("ride_points", len(sel))
    log(f"ride path: {len(sel)} WurkRidePoint actors (i:0..{len(sel) - 1}), {n_lift} lift, {n_brake} brake")
    # cars: one three-car train standing on the station straight
    for n, lx in enumerate((300.0, 40.0, -220.0)):
        wx, wy = plot.w2(lx, -14300.0)
        parts = [
            (CUBE, MAT["car"], (0.0, 0.0, -10.0), (0.0, 0.0, 0.0), (2.4, 1.2, 0.36)),
            (CUBE, MAT["car"], (150.0, 0.0, -6.0), (0.0, 0.0, 0.0), (1.0, 0.9, 0.4)),
            (CUBE, MAT["track"], (-120.0, 0.0, -20.0), (0.0, 0.0, 0.0), (0.7, 0.9, 0.3)),
        ]
        for sgn in (-1.0, 1.0):
            parts += [
                (CUBE, MAT["seat"], (20.0, sgn * 135.0, 10.0), (0.0, 0.0, 0.0), (0.8, 0.8, 0.14)),
                (CUBE, MAT["seat"], (-30.0, sgn * 135.0, -6.0), (0.0, 0.0, 0.0), (0.5, 0.5, 0.1)),
                (CUBE, MAT["seat"], (-32.0, sgn * 135.0, 55.0), (0.0, -12.0, 0.0), (0.14, 0.8, 0.7)),
                (CUBE, MAT["seat"], (-32.0, sgn * 135.0, 100.0), (0.0, -12.0, 0.0), (0.14, 0.34, 0.22)),
                (CUBE, MAT["seat"], (35.0, sgn * 135.0, 32.0), (0.0, 0.0, 0.0), (0.1, 0.9, 0.08)),
                (CUBE, MAT["track"], (0.0, sgn * 90.0, -4.0), (0.0, 0.0, 0.0), (0.7, 0.5, 0.1)),
            ]
        for wx2 in (-85.0, 85.0):
            for wy2 in (-45.0, 45.0):
                parts.append((CUBE, MAT["seat"], (wx2, wy2, -38.0), (0.0, 0.0, 0.0), (0.3, 0.16, 0.2)))
        part_actor(f"car_{n}", parts,
                   tags_base + ["WurkRideCar", f"car:{n}", "seat:120"], folder,
                   loc=(wx, wy, z0 + 300.0), yaw=0.0)
    bump("ride_cars", 3)
    log("ride cars: 3 wing cars (car:0..2, seat:120), two seats beside the rail each")


# ------------------------------------------------------------------ planting and light
def build_planting(plot):
    z0 = plot.z0
    folder = FOLDER + "/Planting"
    palms = []
    shrubs = []
    beds = [(-6600.0, -9000.0, 8), (-6600.0, 9000.0, 6), (6600.0, -13000.0, 5),
            (6600.0, 11000.0, 6), (-2000.0, 10500.0, 5), (2000.0, 11000.0, 5),
            (-6600.0, 3000.0, 4), (5200.0, -8500.0, 4)]
    for bx, by, count in beds:
        for k in range(count):
            lx = bx + ((k * 137) % 700) - 350.0
            ly = by + ((k * 251) % 700) - 350.0
            if in_lake(lx, ly):
                continue
            wx, wy = plot.w2(lx, ly)
            if not clear_ok(wx - 250.0, wx + 250.0, wy - 250.0, wy + 250.0, z0, z0 + 900.0, "palm"):
                continue
            palms.append(xform(wx, wy, z0, yaw=(k * 47) % 360, sx=0.9, sy=0.9, sz=0.9 + (k % 3) * 0.1))
            shrubs.append(xform(wx + 120.0, wy + 90.0, z0, yaw=(k * 61) % 360, sx=0.7, sy=0.7, sz=0.6))
    if palms:
        BT.add("palm", PALM, None, palms, True, folder)
    if shrubs:
        BT.add("shrub", SHRUB, None, shrubs, True, folder)
    bump("palms", len(palms))
    log(f"planting: {len(palms)} palms, {len(shrubs)} shrubs in beds round the plot")

    # bollard lamps along the entry path and plaza
    lamps = []
    for lx, ly in ((-700.0, -14800.0), (700.0, -14800.0), (-700.0, -13900.0), (700.0, -13900.0),
                   (-2400.0, -12700.0), (2400.0, -12700.0), (-2400.0, -11900.0),
                   (2400.0, -11900.0), (-5200.0, 6500.0), (5200.0, 6500.0)):
        wx, wy = plot.w2(lx, ly)
        bar("lamp_post", "darkmetal", (wx, wy, z0 + 8.0), (wx, wy, z0 + 300.0), 6.0, folder=folder)
        BT.add("lamp_head", SPHERE, MAT["glowwarm"],
               xform(wx, wy, z0 + 320.0, sx=0.38, sy=0.38, sz=0.38), False, folder)
        lamps.append((lx, ly))
    bump("lamps", len(lamps))
    # benches facing the lake
    for lx, ly, yaw in ((-5000.0, -2500.0, 90.0), (5000.0, 2500.0, -90.0),
                        (-500.0, -3800.0, 0.0), (0.0, 6800.0, 180.0)):
        wx, wy = plot.w2(lx, ly)
        box("bench_seat", "benchslat", wx, wy, z0 + 46.0, 180.0, 60.0, 8.0, yaw=yaw, folder=folder)
        box("bench_back", "benchslat", wx, wy, z0 + 78.0, 180.0, 8.0, 50.0, yaw=yaw, folder=folder)
        for sgn in (-1.0, 1.0):
            ox = math.cos(math.radians(yaw)) * sgn * 75.0
            oy = math.sin(math.radians(yaw)) * sgn * 75.0
            box("bench_leg", "benchmetal", wx + ox, wy + oy, z0 + 22.0, 10.0, 50.0, 44.0,
                yaw=yaw, folder=folder)
    bump("benches", 4)
    for lx, ly, col in ((-5800.0, 0.0, (90, 220, 255)), (3300.0, -4200.0, (255, 190, 120)),
                        (-300.0, 1500.0, (120, 220, 255)), (4200.0, 5000.0, (255, 190, 120))):
        LIGHTS.append((f"park_{len(LIGHTS)}", *plot.w3(lx, ly, 600.0), 55.0, 1300.0, col))


# ------------------------------------------------------------------ texts and lights
def spawn_texts():
    text_mat = unreal.load_asset(TEXT_MAT) if unreal.EditorAssetLibrary.does_asset_exist(TEXT_MAT) else None
    n = 0
    for (label, text, x, y, z, yaw, size) in TEXTS:
        try:
            a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                           unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
            a.set_actor_label(P + label)
            a.set_folder_path(FOLDER + "/Signs")
            c = a.text_render
            try:
                c.set_editor_property("text", text)
            except Exception:  # noqa: BLE001
                c.set_text(text)
            c.set_editor_property("world_size", float(size))
            c.set_editor_property("text_render_color", unreal.Color(r=255, g=238, b=210, a=255))
            try:
                c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
                c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
            except Exception as ex:  # noqa: BLE001
                log(f"text {label}: alignment not set ({ex})")
            if text_mat is not None:
                c.set_editor_property("text_material", text_mat)
            try:
                c.set_editor_property("cast_shadow", False)
            except Exception:  # noqa: BLE001
                pass
            n += 1
        except Exception as ex:  # noqa: BLE001
            log(f"text {label} not made: {ex}")
    log(f"texts: {n} lit invented-name signs")


def spawn_lights():
    n = 0
    for (label, x, y, z, cd, radius, color) in LIGHTS:
        try:
            lamp = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
            lamp.set_actor_label(P + label)
            lamp.set_folder_path(FOLDER + "/Lights")
            c = lamp.point_light_component
            try:
                c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
            except Exception:  # noqa: BLE001
                pass
            c.set_editor_property("intensity", float(cd))
            c.set_editor_property("attenuation_radius", float(radius))
            c.set_editor_property("light_color",
                                  unreal.Color(r=int(color[0]), g=int(color[1]), b=int(color[2]), a=255))
            c.set_editor_property("cast_shadows", False)
            n += 1
        except Exception as ex:  # noqa: BLE001
            log(f"light {label} failed: {ex}")
    log(f"lights: {n} point lights (no shadows)")


# ------------------------------------------------------------------ run
def run():
    global CLEAR, PLOT
    log("tp_wing_coaster: start (prefix %s, folder %s)" % (P, FOLDER))
    missing = []
    for key, path in REUSED.items():
        if not unreal.EditorAssetLibrary.does_asset_exist(path):
            missing.append(f"{key}: {path}")
    for what, path in (("palm", PALM), ("shrub", SHRUB), ("cube", CUBE), ("cylinder", CYL),
                       ("sphere", SPHERE), ("cone", CONE)):
        if not unreal.EditorAssetLibrary.does_asset_exist(path):
            missing.append(f"{what}: {path}")
    if missing:
        raise RuntimeError("missing assets on main (RULES.md checklist 8): " + ", ".join(missing))

    prior = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in prior:
        eas.destroy_actor(a)
    log(f"destroyed {len(prior)} old {P}* actors (only {P}* actors are ever destroyed)")

    build_materials()

    CLEAR = CC.Clearance(own_prefix=P, log=log)
    rect, z = load_site()
    PLOT = Plot(rect, z)
    PLOT.z0 = sample_ground(PLOT) + DECK_RISE

    build_ground(PLOT)
    build_lake(PLOT)

    trk = Track(CTRL, TRACK_STEP)
    log(f"track math: {trk.n} samples, loop {trk.total / 100.0:.0f} m, "
        f"z {min(p[2] for p in trk.pts):.0f}..{max(p[2] for p in trk.pts):.0f} above deck")
    build_track(PLOT, trk)
    build_towers(PLOT, trk)
    build_supports(PLOT, trk)
    build_station(PLOT)
    build_ride_actors(PLOT, trk)
    build_planting(PLOT)

    actors, instances = BT.flush()
    bump("ism_actors", actors)
    bump("instances", instances)
    spawn_texts()
    spawn_lights()

    # plan self-clearance: report crossings that are too close in both plan and height
    bad = 0
    r = 900.0
    for i in range(0, trk.n, 2):
        pi = trk.pts[i]
        for j in range(i + 30, trk.n, 2):
            if i + trk.n - j < 30:
                continue
            pj = trk.pts[j]
            if (pi[0] - pj[0]) ** 2 + (pi[1] - pj[1]) ** 2 < r * r and abs(pi[2] - pj[2]) < 800.0:
                bad += 1
                log(f"tight pass: samples {i} ({pi[0]:.0f},{pi[1]:.0f},{pi[2]:.0f}) and "
                    f"{j} ({pj[0]:.0f},{pj[1]:.0f},{pj[2]:.0f})")
    log(f"self-clearance: {bad} tight passes (plan < 9 m and height < 8 m)")

    log(f"tp_wing_coaster: done: {actors} ISM actors, {instances} instances, "
        f"{CNT.get('ride_points', 0)} ride points, {CNT.get('ride_cars', 0)} cars, "
        f"{len(TEXTS)} signs, {len(LIGHTS)} lights, {CLEAR.skipped} is_clear refusals")
    log(f"counts: {dict(sorted(CNT.items()))}")
    return True


try:
    run()
except Exception:  # noqa: BLE001
    log("FAILED:\n" + traceback.format_exc()[-2500:])
    raise
finally:
    if LOG_PATH:
        try:
            with open(LOG_PATH, "w", encoding="utf-8") as _f:
                _f.write("\n".join(L) + "\n")
        except Exception:  # noqa: BLE001
            pass
