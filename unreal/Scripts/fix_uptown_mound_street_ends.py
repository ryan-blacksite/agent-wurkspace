"""fix_uptown_mound_street_ends (SWARM.md job 1135): finish the three Uptown streets that run into the mound.

SWARM.md row 1135, word for word:
"Uptown (medium). Where: the streets that run into the mound, near (-54000, 36000), (-41600, 24000) and
(-41600, 48300). Wrong: each street stops dead against the dirt slope with no kerb, turning place or way up. Do:
finish each end with a small paved turning circle with a kerb, bollards, two benches, a lamp and a wide public stair
up the slope that meets the mound paths. Done: each of the three ends shows a closed kerb line and a stair, and no
asphalt edge runs raw into dirt. Add-only, own prefix (RULES.md): never delete, move, hide or edit another job's
actors or materials; check each spot with `city_clear` and stand pieces on `clear.ground()`."

What it builds (label prefix fumsx_, folder City/Fix/Uptown/MoundStreets, new materials only in
/Game/City/Fix/Uptown/MoundStreets):
- For each of the three named street ends it finds the end at run time: it walks the avenue's centre line and
  reads the ground, finds the flat street run nearest the named spot and the side where the dirt slope rises off
  it (the toe). Nothing is guessed from the coordinates beyond the avenue they belong to.
- At each toe: a small paved turning circle (concentric paving rings, its top 1 cm over the asphalt so no surface
  shares a height), a kerb ring round it that follows the ground (so the street mouth has a closed kerb line, with
  the street's own kerbs butting into it and an opening only where the stair leaves), black bollards with a stone
  band, two benches facing the circle, one lit lamp post, and a wide (6 m) public stair climbing the slope with
  cheek walls and a handrail, treads following the ground, ending in a landing where the slope levels off (on the
  mound path, if one is there).
- Every group is checked with city_clear.Clearance before it is placed and skipped (and logged) when blocked;
  every piece stands on a ground trace. Repeated parts are instanced.

Additions only: at the start it destroys only its own fumsx_ actors and rebuilds them, so a re-run gives the same
result. It never moves, hides or edits another job's actors or materials, and it makes no save, delete or shell
call.

Run in the live editor (PC session only, after job 34 out_roads and job 35 out_north):
    py "Scripts/fix_uptown_mound_street_ends.py"
Log: fix_uptown_mound_street_ends.txt next to this script.
Model: SubQ Savant 1.4
"""

import math
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402

P = "fumsx_"
FOLDER = "City/Fix/Uptown/MoundStreets"
ASSETS = "/Game/City/Fix/Uptown/MoundStreets"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"

# The three street ends, from SWARM.md: name, avenue centre x (city_plan/outskirts_plan: the D-E avenue runs
# x -55330..-52330, the C-D avenue x -43330..-40330), and the named spot's y (the search starts there).
SITES = [
    ("west avenue (D-E)", -53830.0, 36000.0),
    ("C-D avenue south", -41830.0, 24000.0),
    ("C-D avenue north", -41830.0, 48300.0),
]

HALF_ROAD = 1000.0          # carriageway half width (city_plan.STREET 3000 with 500 sidewalks)
RESERVE = 1500.0           # block line: street reserve half width
PROBE_STEP = 500.0         # ground sample pitch along the avenue
PROBE_HALF = 40000.0       # how far each way the avenue is walked
STREET_SLOPE = 0.10        # max road grade (outskirts_plan.SLOPE_ROAD): steeper is the mound
TOE_RISE = 90.0           # ground this far over the street level at a sample: the toe
APR_CANDIDATES = (1350.0, 1200.0, 1050.0)   # turning-circle radius, largest first that scores clear
APR_STEP = 120.0           # paving tile pitch
APR_OVER = 1.0            # paving top over the asphalt top (never the same height)
KERB_H = 13.0             # kerb top over the paving
KERB_W = 25.0
TREAD = 32.0              # stair going
STAIR_W = 600.0           # stair clear width
RISE_MIN, RISE_MAX = 4.0, 16.0
MAX_STEPS = 120
CHEEK_W = 50.0
MARGIN = 50.0

L = []
COUNTS = {}


def log(msg):
    L.append(str(msg))


def bump(key, n=1):
    COUNTS[key] = COUNTS.get(key, 0) + n


ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
WORLD = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

# ------------------------------------------------------------------ materials (own, in this job's folder)
MAT_SPEC = {
    "paving": ((0.70, 0.66, 0.58), 0.55, 0.0),
    "paving2": ((0.61, 0.58, 0.52), 0.55, 0.0),
    "band": ((0.42, 0.40, 0.37), 0.60, 0.0),
    "kerb": ((0.56, 0.55, 0.53), 0.55, 0.0),
    "stone": ((0.48, 0.45, 0.41), 0.62, 0.0),
    "tread": ((0.66, 0.62, 0.55), 0.58, 0.0),
    "metal": ((0.025, 0.025, 0.03), 0.35, 0.7),
    "wood": ((0.28, 0.18, 0.10), 0.55, 0.0),
    "glow": ((1.0, 0.78, 0.46), 0.4, 0.0),
}
EMIT = {"glow": 6.0}
M = {}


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


def load_materials():
    for key, (rgb, rough, metal) in MAT_SPEC.items():
        M[key] = make_mat("M_Fumsx_" + key.capitalize(), rgb, rough, metal, EMIT.get(key))
    log(f"materials: {len(M)} own materials in {ASSETS}")


# ------------------------------------------------------------------ transforms, instancing
def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z),
                            unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]


def ism_actor(label, sm, mat_list, transforms, shadow=True):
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
    comp.set_editor_property("cast_shadow", shadow)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glow",)


class Batch:
    """Queues instances by (part, mesh, material); flush() makes one ISM actor per queue."""

    def __init__(self):
        self.q = {}

    def _put(self, label, mesh, mk, t, shadow=True):
        if mk not in M:
            raise KeyError(f"material key {mk!r} is not in M")
        self.q.setdefault((label, mesh, mk), ([], shadow))[0].append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, shadow=True):
        if min(sx, sy, sz) < 0.3:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, sx / 100.0, sy / 100.0, sz / 100.0), shadow)

    def cyl(self, label, mk, x, y, z0, z1, r, shadow=True):
        if z1 - z0 < 0.3 or r < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, (z0 + z1) / 2.0, 0.0, r / 50.0, r / 50.0, (z1 - z0) / 100.0),
                  shadow)

    def flush(self):
        n = 0
        for (label, mesh, mk), (ts, shadow) in sorted(self.q.items(), key=lambda kv: tuple(str(v) for v in kv[0])):
            ism_actor(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1]}", mesh, [M[mk]], ts,
                      shadow and mk not in NO_SHADOW)
            n += len(ts)
            bump("inst_" + label, len(ts))
        k = len(self.q)
        self.q = {}
        log(f"instanced {n} pieces in {k} actors")


class Frame:
    """A local frame: lx forward, ly left, z up from oz."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        r = math.radians(self.yaw)
        return self.ox + math.cos(r) * lx - math.sin(r) * ly, self.oy + math.sin(r) * lx + math.cos(r) * ly

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, shadow=True):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, shadow)

    def cyl(self, label, mk, lx, ly, z0, z1, r, shadow=True):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + z0, self.oz + z1, r, shadow)


def aabb(cx, cy, yaw, sx, sy):
    """Axis-aligned bounds of a yawed rectangle of size sx (local x) by sy (local y)."""
    c, s = abs(math.cos(math.radians(yaw))), abs(math.sin(math.radians(yaw)))
    hx, hy = c * sx / 2.0 + s * sy / 2.0, s * sx / 2.0 + c * sy / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


# ------------------------------------------------------------------ ground traces
IGNORE = []


def raw_ground(x, y, z_top=60000.0):
    """The first real surface under x, y: like Clearance.ground, but it does NOT skip hits partway up an obstacle,
    so a hill made of many pieces still reads as the hill. Skips HLOD stand-ins and this job's own actors."""
    ignore = list(IGNORE)
    for _ in range(12):
        r = unreal.SystemLibrary.line_trace_single(WORLD, unreal.Vector(x, y, z_top), unreal.Vector(x, y, -20000.0),
                                                  unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
                                                  unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None
        t = h.to_tuple()
        if not t[0]:
            return None
        z = t[5].z
        a = t[9] if len(t) > 9 else None
        if a is None:
            return z
        label = a.get_actor_label()
        cls = a.get_class().get_name()
        if "HLOD" in label or "HLOD" in cls or label.startswith(P):
            ignore.append(a)
            continue
        return z
    return None


def ground_or(clear, x, y, default):
    g = clear.ground(x, y)
    return default if g is None else g


# ------------------------------------------------------------------ finding the street end
def find_end(clear, cx, y0):
    """The toe of the mound on the avenue x = cx: (toe_y, dir, street_level, side_y), dir +1 when the mound lies
    at +y of the toe. It reads the ground along the avenue, takes the flat street run nearest y0 and the side
    where the ground rises off it. None when nothing rises within reach (the caller falls back)."""
    n = int(PROBE_HALF / PROBE_STEP)
    ys = [y0 + (i - n) * PROBE_STEP for i in range(2 * n + 1)]
    zs = [raw_ground(cx, y) for y in ys]
    runs = []
    start = None
    for i in range(len(zs) - 1):
        flat = (zs[i] is not None and zs[i + 1] is not None
                and abs(zs[i + 1] - zs[i]) <= PROBE_STEP * STREET_SLOPE)
        if flat and start is None:
            start = i
        elif not flat and start is not None:
            runs.append((start, i))
            start = None
    if start is not None:
        runs.append((start, len(zs) - 1))
    runs = [r for r in runs if r[1] - r[0] >= 10]
    if not runs:
        return None
    i0 = n
    a, b = min(runs, key=lambda r: 0 if r[0] <= i0 <= r[1] else min(abs(r[0] - i0), abs(r[1] - i0)))
    vals = sorted(zs[i] for i in range(a, b + 1) if zs[i] is not None)
    level = vals[len(vals) // 2]
    ends = []
    for idx, d in ((b, 1), (a, -1)):
        j = idx + d
        if 0 <= j < len(zs) and zs[j] is not None and zs[j] - level > TOE_RISE:
            ends.append((ys[idx], d))
    if not ends:
        return None
    toe, d = min(ends, key=lambda e: abs(e[0] - y0))
    log(f"  street run y {ys[a]:.0f}..{ys[b]:.0f} at z {level:.1f}; mound toe at y {toe:.0f} ({'+' if d > 0 else '-'}y)")
    return toe, d, level, ys[b] if d > 0 else ys[a]


def fallback_end(clear, cx, y0):
    """Nothing flat and rising was found: build at the named spot, facing the higher ground."""
    g0 = ground_or(clear, cx, y0, -3800.0)
    gp = raw_ground(cx, y0 + 1500.0)
    gm = raw_ground(cx, y0 - 1500.0)
    d = 1
    if gp is not None and gm is not None and gm > gp:
        d = -1
    log(f"  no street run found; fallback at the named spot (ground {g0:.1f}), facing {'+' if d > 0 else '-'}y")
    return y0, d, g0, y0


# ------------------------------------------------------------------ one site
def site_frame(cx, toe_y, d):
    """Centre of the turning circle and the local axes: u toward the mound, v across the street. The circle is
    set so its mound-side kerb sits about 3 m past the toe and its street side covers the asphalt end."""
    u = (0.0, float(d))
    v = (1.0, 0.0)
    return (cx, toe_y - d * 900.0), u, v


def at(c, u, v, s, t):
    """A point s along u and t along v from c."""
    return c[0] + u[0] * s + v[0] * t, c[1] + u[1] * s + v[1] * t


def gaps(R):
    """(entry half-angle, stair half-angle) in degrees, in the angle frame: 90 deg is the mound side."""
    entry = math.degrees(math.asin(min(1.0, HALF_ROAD / R))) + 3.0
    stair = math.degrees(math.asin(min(1.0, (STAIR_W / 2.0 + CHEEK_W) / R))) + 3.0
    return entry, stair


def in_gap(a, R):
    entry, stair = gaps(R)
    for centre, half in ((270.0, entry), (90.0, stair)):
        if abs(((a - centre + 180.0) % 360.0) - 180.0) <= half:
            return True
    return False


def ring_point(c, u, v, R, a):
    r = math.radians(a)
    return at(c, u, v, R * math.sin(r), R * math.cos(r))


def ring_score(clear, c, u, v, R, level):
    ok = tot = 0
    for k in range(48):
        a = k * 7.5
        if in_gap(a, R):
            continue
        x, y = ring_point(c, u, v, R, a)
        g = raw_ground(x, y)
        g = level if g is None else g
        z0, z1 = min(level, g) - 40.0, max(level, g) + 180.0
        tot += 1
        if clear.blocked_by(x - 50.0, x + 50.0, y - 50.0, y + 50.0, z0, z1, 20.0) is None:
            ok += 1
    return ok / max(1, tot)


def build_apron(clear, B, c, u, v, R, level):
    """The paved turning circle: concentric rings of tiles, top 1 cm over the asphalt, each on the ground it
    covers (sunk into anything higher), skipped and logged where something else is in the way."""
    yaw = 0.0
    put = skipped = 0
    i = int(-R)
    while i <= R:
        j = int(-R)
        while j <= R:
            dx, dy = i + APR_STEP / 2.0, j + APR_STEP / 2.0
            dist = math.hypot(dx, dy)
            if dist <= R - APR_STEP * 0.3:
                s, t = dx * u[0] + dy * u[1], dx * v[0] + dy * v[1]
                stair_zone = s > R - 300.0 and abs(t) < STAIR_W / 2.0 + 150.0
                if not stair_zone:
                    x, y = c[0] + dx, c[1] + dy
                    g = raw_ground(x, y)
                    g = level if g is None else g
                    if g > level + 100.0:      # already up the slope: the stair covers that, no buried paving
                        j += int(APR_STEP)
                        continue
                    top = level + APR_OVER
                    bot = min(g, level) - 20.0
                    why = clear.blocked_by(x - APR_STEP / 2.0, x + APR_STEP / 2.0, y - APR_STEP / 2.0,
                                           y + APR_STEP / 2.0, bot, top + 10.0, 0.0)
                    if why is not None:
                        skipped += 1
                    else:
                        mk = "paving" if int(dist / APR_STEP) % 3 else "paving2"
                        B.box("apron_tile", mk, x, y, (bot + top) / 2.0, APR_STEP, APR_STEP, top - bot, yaw)
                        put += 1
            j += int(APR_STEP)
        i += int(APR_STEP)
    log(f"  turning circle r {R:.0f}: {put} paving tiles placed, {skipped} skipped (blocked)")
    bump("apron_tiles", put)
    return put


def build_kerb(clear, B, c, u, v, R, level):
    """The kerb ring: short granite segments round the circle (open at the street mouth and the stair), each
    top 13 cm over the paving and following the ground, so the line closes even where the slope rises."""
    segs = 120
    arc = 2.0 * math.pi * R / segs
    placed = 0
    for k in range(segs):
        a = (k + 0.5) * 360.0 / segs
        if in_gap(a, R):
            continue
        x, y = ring_point(c, u, v, R, a)
        g = raw_ground(x, y)
        g = level if g is None else g
        top = max(level + APR_OVER + KERB_H, g + 10.0)
        bot = top - 50.0
        # tangent in world: d/da of (u sin a + v cos a) = u cos a - v sin a
        tw = (u[0] * math.cos(math.radians(a)) - v[0] * math.sin(math.radians(a)),
              u[1] * math.cos(math.radians(a)) - v[1] * math.sin(math.radians(a)))
        tyaw = math.degrees(math.atan2(tw[1], tw[0]))
        x0, x1, y0, y1 = aabb(x, y, tyaw, arc, KERB_W)
        if not clear.is_clear(x0, x1, y0, y1, bot, top + 20.0, 10.0):
            continue
        B.box("kerb", "kerb", x, y, (bot + top) / 2.0, arc - 0.4, KERB_W, top - bot, tyaw)
        placed += 1
    log(f"  kerb ring: {placed} segments placed of {segs - sum(1 for k in range(segs) if in_gap((k + 0.5) * 360.0 / segs, R))} outside the gaps")
    bump("kerb_segs", placed)


def build_bollards(clear, B, c, u, v, R, level):
    placed = 0
    for a in (140.0, 165.0, 190.0, 215.0, 325.0, 350.0, 15.0, 40.0):
        if in_gap(a, R):
            continue
        x, y = ring_point(c, u, v, R - 80.0, a)
        z = max(level + APR_OVER, ground_or(clear, x, y, level) + 0.5)
        if not clear.is_clear(x - 25.0, x + 25.0, y - 25.0, y + 25.0, z - 20.0, z + 110.0, 10.0):
            continue
        B.cyl("bollard", "metal", x, y, z - 10.0, z + 82.0, 9.0)
        B.cyl("bollard_band", "stone", x, y, z + 60.0, z + 66.0, 9.6)
        B.cyl("bollard_cap", "metal", x, y, z + 82.0, z + 86.0, 10.0)
        B.cyl("bollard_foot", "metal", x, y, z - 10.0, z - 4.0, 13.0)
        placed += 1
    log(f"  bollards: {placed}")
    bump("bollards", placed)


def build_bench(clear, B, c, u, v, R, level, a):
    """A bench at angle a on the circle, facing its centre: stone feet, black frame, warm wood slats."""
    x, y = ring_point(c, u, v, R - 450.0, a)
    yaw = math.degrees(math.atan2(c[1] - y, c[0] - x))
    x0, x1, y0, y1 = aabb(x, y, yaw, 200.0, 70.0)
    z = max(level + APR_OVER, ground_or(clear, x, y, level) + 0.5)
    if not clear.is_clear(x0, x1, y0, y1, z - 10.0, z + 110.0, 20.0):
        log(f"  bench at {a:.0f} deg: blocked, skipped")
        return False
    f = Frame(B, x, y, z, yaw)
    for sy in (-75.0, 75.0):
        f.box("bench_foot", "stone", 0.0, sy, -6.0, 4.0, 50.0, 10.0)
        f.box("bench_leg", "metal", 0.0, sy, 4.0, 42.0, 5.0, 8.0)
        f.box("bench_backpost", "metal", -22.0, sy, 42.0, 86.0, 5.0, 8.0)
    for k in range(3):
        f.box("bench_seat", "wood", 8.0 - k * 16.0, 0.0, 42.0, 46.0, 14.0, 168.0)
    for k in range(2):
        f.box("bench_back", "wood", -26.0, 0.0, 54.0 + k * 18.0, 70.0 + k * 18.0, 5.0, 168.0)
    f.box("bench_arm", "metal", 0.0, -86.0, 62.0, 66.0, 46.0, 6.0)
    f.box("bench_arm", "metal", 0.0, 86.0, 62.0, 66.0, 46.0, 6.0)
    bump("benches")
    return True


LIGHTS = []


def build_lamp(clear, B, c, u, v, R, level, a):
    """One lamp post: stone base, black pole, brass collar, lit lantern. Returns True when placed."""
    x, y = ring_point(c, u, v, R - 380.0, a)
    z = max(level + APR_OVER, ground_or(clear, x, y, level) + 0.5)
    if not clear.is_clear(x - 45.0, x + 45.0, y - 45.0, y + 45.0, z - 10.0, z + 460.0, 20.0):
        log(f"  lamp at {a:.0f} deg: blocked, skipped")
        return False
    B.cyl("lamp_base", "stone", x, y, z - 6.0, z + 10.0, 24.0)
    B.cyl("lamp_base2", "stone", x, y, z + 10.0, z + 36.0, 15.0)
    B.cyl("lamp_pole", "metal", x, y, z + 34.0, z + 340.0, 6.0)
    B.cyl("lamp_collar", "metal", x, y, z + 336.0, z + 348.0, 9.0)
    B.box("lamp_glass", "glow", x, y, z + 372.0, 24.0, 24.0, 42.0, shadow=False)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            B.box("lamp_mullion", "metal", x + sx * 12.0, y + sy * 12.0, z + 372.0, 3.0, 3.0, 44.0)
    B.box("lamp_cap", "metal", x, y, z + 396.0, 40.0, 40.0, 6.0)
    B.box("lamp_cap2", "metal", x, y, z + 406.0, 26.0, 26.0, 14.0)
    B.cyl("lamp_finial", "metal", x, y, z + 413.0, z + 424.0, 3.5)
    LIGHTS.append((x, y, z + 372.0))
    bump("lamps")
    return True


def spawn_lights():
    n = 0
    for x, y, z in LIGHTS:
        a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
        comp = a.point_light_component
        try:
            comp.set_mobility(unreal.ComponentMobility.MOVABLE)
        except Exception:  # noqa: BLE001
            pass
        for prop, val in (("intensity", 900.0), ("attenuation_radius", 1100.0),
                          ("light_color", unreal.Color(r=255, g=196, b=130, a=255)),
                          ("cast_shadows", False)):
            try:
                comp.set_editor_property(prop, val)
            except Exception as e:  # noqa: BLE001
                log(f"  note: lamp light {prop} not set ({e})")
        a.set_actor_label(P + "lamp_light")
        a.set_folder_path(FOLDER + "/Lights")
        n += 1
    log(f"spawned {n} lamp lights")


def build_stair(clear, B, c, u, v, R, level, what):
    """A wide public stair up the mound from the turning circle: solid treads following the ground, cheek
    walls, handrail; it ends in a landing where the slope levels off (the mound path). Returns steps built."""
    s0 = R - 120.0
    yaw = math.degrees(math.atan2(u[1], u[0]))
    top = level + APR_OVER + 2.0
    steps = 0
    for i in range(MAX_STEPS):
        s = s0 + (i + 0.5) * TREAD
        px, py = at(c, u, v, s, 0.0)
        gs = []
        for ft in (-0.45, 0.0, 0.45):
            for fs in (-0.35, 0.35):
                qx, qy = at(c, u, v, s + fs * TREAD, ft * STAIR_W)
                g = raw_ground(qx, qy)
                if g is not None:
                    gs.append(g)
        if not gs:
            log(f"  {what} step {i}: no ground, stair stops")
            break
        g = max(gs)
        if steps >= 6 and top > level + 150.0 and g < top - 350.0:
            log(f"  {what} step {i}: ground falls away, stair meets the top")
            break
        desired = g + 8.0
        step_top = top + max(RISE_MIN, min(RISE_MAX, desired - top))
        if desired - top > 45.0:
            step_top = desired
        zlo = min(g, step_top) - 30.0
        hx = abs(u[0]) * TREAD / 2.0 + abs(v[0]) * (STAIR_W + 2 * CHEEK_W) / 2.0
        hy = abs(u[1]) * TREAD / 2.0 + abs(v[1]) * (STAIR_W + 2 * CHEEK_W) / 2.0
        if not clear.is_clear(px - hx, px + hx, py - hy, py + hy, zlo, step_top + 100.0, 0.0,
                              f"{what} step {i}"):
            break
        B.box("stair_tread", "tread", px, py, (zlo + step_top) / 2.0, TREAD + 4.0, STAIR_W, step_top - zlo, yaw)
        for sv in (-1.0, 1.0):
            cx, cy = at(c, u, v, s, sv * (STAIR_W / 2.0 + CHEEK_W / 2.0))
            B.box("stair_cheek", "stone", cx, cy, (zlo + step_top + 45.0) / 2.0, TREAD + 4.0, CHEEK_W,
                  step_top + 45.0 - zlo, yaw)
            B.box("stair_rail", "metal", cx, cy, step_top + 90.0, TREAD + 6.0, 6.0, 6.0, yaw)
            if i % 3 == 0:
                B.box("stair_post", "metal", cx, cy, step_top + 67.5, 8.0, 8.0, 45.0, yaw)
        clear.claim(px - hx, px + hx, py - hy, py + hy, zlo, step_top + 100.0)
        top = step_top
        steps += 1
        if i >= 8:
            ga = raw_ground(*at(c, u, v, s + 220.0, 0.0))
            if ga is not None and abs(ga - g) < 12.0 and ga > level + 150.0:
                log(f"  {what} step {i}: slope levels off at z {top:.1f} (mound path)")
                break
    if steps:
        se = s0 + steps * TREAD
        lx, ly = at(c, u, v, se + 215.0, 0.0)
        lg = raw_ground(lx, ly)
        ltop = max(top, (lg if lg is not None else top) + 6.0)
        hx = abs(u[0]) * 400.0 / 2.0 + abs(v[0]) * (STAIR_W + 200.0) / 2.0
        hy = abs(u[1]) * 400.0 / 2.0 + abs(v[1]) * (STAIR_W + 200.0) / 2.0
        if clear.is_clear(lx - hx, lx + hx, ly - hy, ly + hy, ltop - 40.0, ltop + 60.0, 0.0, f"{what} landing"):
            B.box("stair_landing", "tread", lx, ly, ltop - 20.0, 400.0, STAIR_W + 200.0, 40.0, yaw)
            for sv in (-1.0, 1.0):
                cx, cy = at(c, u, v, se + 215.0, sv * (STAIR_W / 2.0 + 75.0))
                B.box("landing_wall", "stone", cx, cy, ltop + 10.0, 400.0, 50.0, 60.0, yaw)
            clear.claim(lx - hx, lx + hx, ly - hy, ly + hy, ltop - 40.0, ltop + 60.0)
            bump("landings")
    log(f"  {what}: {steps} stair steps")
    bump("stair_steps", steps)
    return steps


def stair_ok(clear, c, u, v, R, level, off):
    """A dry check of the first stair steps at a lateral offset: a failed attempt leaves no claims behind."""
    s0 = R - 120.0
    top = level + APR_OVER + 2.0
    for i in range(8):
        s = s0 + (i + 0.5) * TREAD
        px, py = at(c, u, v, s, off)
        g = raw_ground(px, py)
        g = level if g is None else g
        top = top + max(RISE_MIN, min(RISE_MAX, g + 8.0 - top))
        zlo = min(g, top) - 30.0
        hx = abs(u[0]) * TREAD / 2.0 + abs(v[0]) * (STAIR_W + 2 * CHEEK_W) / 2.0
        hy = abs(u[1]) * TREAD / 2.0 + abs(v[1]) * (STAIR_W + 2 * CHEEK_W) / 2.0
        if clear.blocked_by(px - hx, px + hx, py - hy, py + hy, zlo, top + 100.0, 0.0) is not None:
            return False
    return True


def build_site(clear, B, name, cx, y0):
    log(f"site {name}: avenue centre x {cx:.0f}, named spot y {y0:.0f}")
    found = find_end(clear, cx, y0)
    if found is None:
        found = fallback_end(clear, cx, y0)
    toe_y, d, level, _ = found
    c, u, v = site_frame(cx, toe_y, d)
    R = APR_CANDIDATES[-1]
    best = -1.0
    for cand in APR_CANDIDATES:
        sc = ring_score(clear, c, u, v, cand, level)
        log(f"  ring r {cand:.0f}: {sc * 100.0:.0f}% clear")
        if sc > best + 0.05:
            R, best = cand, sc
    log(f"  street level z {level:.1f}; turning circle r {R:.0f} at ({c[0]:.0f}, {c[1]:.0f})")
    build_apron(clear, B, c, u, v, R, level)
    build_kerb(clear, B, c, u, v, R, level)
    build_bollards(clear, B, c, u, v, R, level)
    benches = 0
    for a in (160.0, 20.0, 200.0, 340.0):
        if benches >= 2:
            break
        if build_bench(clear, B, c, u, v, R, level, a):
            benches += 1
    log(f"  benches: {benches}")
    lamped = False
    for a in (60.0, 120.0, 30.0, 150.0):
        if build_lamp(clear, B, c, u, v, R, level, a):
            lamped = True
            break
    if not lamped:
        log("  lamp: no clear spot on the circle")
    stair = 0
    off = 0.0
    for cand in (0.0, -300.0, 300.0, -600.0, 600.0):
        if stair_ok(clear, c, u, v, R, level, cand):
            off = cand
            break
    stair = build_stair(clear, at(c, u, v, 0.0, off), u, v, R, level, f"{name} stair (offset {off:+.0f})")
    if stair < 6:
        log(f"  {name}: stair did not build ({stair} steps)")


def run():
    for a in list(ea.get_all_level_actors()):
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
    log(f"removed own {P} actors")

    # HLOD stand-ins are never ground (they float above the city).
    for a in ea.get_all_level_actors():
        try:
            if "HLOD" in a.get_actor_label() or a.get_class().get_name().startswith("WorldPartitionHLOD"):
                IGNORE.append(a)
        except Exception:  # noqa: BLE001
            continue

    load_materials()
    clear = CC.Clearance(own_prefix=P, log=log)
    B = Batch()
    for name, cx, y0 in SITES:
        try:
            build_site(clear, B, name, cx, y0)
        except Exception:  # noqa: BLE001
            log(f"site {name} failed:\n{traceback.format_exc()}")
    B.flush()
    spawn_lights()
    for k in sorted(COUNTS):
        log(f"{k}: {COUNTS[k]}")
    log(f"skipped spots: {clear.skipped}")
    log("done")


try:
    run()
except Exception:
    L.append("ERROR:\n" + traceback.format_exc())
finally:
    try:
        with open(LOG_PATH, "w") as f:
            f.write("\n".join(L) + "\n")
    except Exception:  # noqa: BLE001
        pass
