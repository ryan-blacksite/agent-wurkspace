"""par_axe_throwing_bars_v2 (SWARM.md job 1064, label prefix patb2x_, folder City/Paradise/AxeThrowingBars2).

Ryan's request, word for word (SWARM.md row 1064, requeued from row 967):
"Axe and darts bars (requeued): lanes behind netting, high-top tables and a long bar".

Ryan (Dec 13, utopia rule, word for word): "We need to remember this needs to be
utopia. Tons of places to hang out like clubs, bars, pubs, lounges rooftop views
(like Athens!). Dubai + Vegas + Miami + bougie Chicago + Rodeo drive + Hawaii
paradise ... all loaded with places to hang out and enjoy the ambiance of that place
while talking to others. This is a virtual world!"

Rules that bind this job: RULES.md (two rules then build; additions only, never
delete or rename, only touch actors carrying this prefix, make our own materials,
no save/delete/shell calls) and SWARM.md's city build-out rules. Every spot is
checked with city_clear.Clearance(own_prefix="patb2x_") before a piece goes down,
everything stands on clear.ground(x, y), the box is claimed after building, and
the build stays in the Lagoon Resort blocks (ring 3 southwest, the job's district,
which is where the free hangout jobs have room). Invented names only, no people,
no real brands.

The look: a modern axe-and-darts lounge, so dark charcoal and black metal, warm
brushed steel, pale stone, brass, and warm amber light; no browns (no wood, tan or
terracotta), so the "boards" are charcoal composite on pale stone and the bar is
black metal with a stone top.

What it builds (found at run time, nothing guessed): up to 4 axe-and-darts bars, one
per Lagoon Resort block (district_plan.theme_blocks("resort")), centre-out per
block, skipped and logged where the ground is wet, steep, or blocked. Each bar is a
stone-edged floor pad (26 x 30 m) on a stone skirt following the traced ground, its
front turned toward the nearest lagoon/pool water (probed; else an open side), with:
  - a long bar down one side: a black metal front with pale stone top, a brass foot
    rail and a warm LED shadow line, a back-bar wall of shelves stacked with bottles
    under a glow strip, six stools, and glasses and taps on the top;
  - four netted lanes: three axe lanes (pale ringed board with a brass bullseye) and
    one darts lane (a dark bristle-look board with its rings), each on a charcoal
    backstop wall with side wings, an oche line, floor guides and a lane number;
  - high-top tables: round stone tops on steel posts with four stools each, three of
    them, plus a lounge with two low sofas and a coffee table;
  - entrance arch with a lit invented name, a menu board, path lamps, planter palms
    at the corners, and a warm point light over the floor (no shadows).
Repeated parts are instanced: one InstancedStaticMeshComponent per part and material
on one actor (the par_tiki_bars.py Batch pattern). Materials are made by this job in
its own folder (M_patb2x_*) from constant colours: nothing shared is edited.

Safety: the only actors ever destroyed are patb2x_* from a previous run of this
script. Nothing existing is moved, hidden, re-materialled or deleted.

Run in the live editor (PC session only):
    py "Scripts/par_axe_throwing_bars_v2.py"
Log: par_axe_throwing_bars_v2.txt next to this script. Safe to re-run.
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
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402
import rw_keepout as RWK  # noqa: E402

P = "patb2x_"
FOLDER = "City/Paradise/AxeThrowingBars2"
ASSETS = "/Game/City/Paradise/AxeThrowingBars2"

LOG = []
COUNT = {}
SKIPPED = []
M = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
MP = unreal.MaterialProperty

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"

# Own materials, made here (constant colours, so no texture or shared asset is needed).
MATS = {
    "stone": ("M_patb2x_Stone", (0.60, 0.59, 0.56), 0.65, 0.0, None),
    "stone_pale": ("M_patb2x_StonePale", (0.78, 0.77, 0.74), 0.50, 0.0, None),
    "charcoal": ("M_patb2x_Charcoal", (0.055, 0.055, 0.060), 0.45, 0.0, None),
    "black_metal": ("M_patb2x_BlackMetal", (0.020, 0.020, 0.024), 0.35, 0.85, None),
    "steel": ("M_patb2x_Steel", (0.55, 0.56, 0.57), 0.30, 1.0, None),
    "brass": ("M_patb2x_Brass", (0.52, 0.40, 0.17), 0.35, 1.0, None),
    "glass": ("M_patb2x_Glass", (0.42, 0.52, 0.55), 0.10, 0.0, 0.15),
    "glow": ("M_patb2x_GlowWarm", (1.00, 0.66, 0.30), 0.40, 0.0, 3.0),
    "fabric": ("M_patb2x_Fabric", (0.30, 0.33, 0.37), 0.92, 0.0, None),
    "cushion": ("M_patb2x_Cushion", (0.62, 0.63, 0.62), 0.90, 0.0, None),
    "bottle": ("M_patb2x_Bottle", (0.10, 0.24, 0.18), 0.15, 0.0, 0.35),
    "soil": ("M_patb2x_Soil", (0.030, 0.030, 0.030), 0.95, 0.0, None),
    "leaf": ("M_patb2x_Leaf", (0.045, 0.13, 0.06), 0.80, 0.0, None),
    "bark": ("M_patb2x_Bark", (0.16, 0.15, 0.14), 0.85, 0.0, None),
}

NAMES = ["IRONHAND AXE CLUB", "THE HATCHET ROOM", "SPLIT & BULL", "MERIDIAN THROW HOUSE"]


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def make_mat(name, rgb, rough=0.5, metal=0.0, emit=None):
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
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
    for key, (name, rgb, rough, metal, emit) in MATS.items():
        M[key] = make_mat(name, rgb, rough, metal, emit)
    log(f"materials: {len(M)} made in {ASSETS} (M_patb2x_*), none shared edited")


# ---------------------------------------------------------------- transforms and instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]


def ism_actor(label, mesh, mat, transforms, shadow=True):
    sm = unreal.load_asset(mesh)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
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
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(transforms, False, True)
    return a


NO_SHADOW = ("glow", "bulb", "bottle", "glass", "led")


def rel(ox, oy, yaw, lx, ly):
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Batch:
    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def snapshot(self):
        return ({k: len(v) for k, v in self.q.items()}, len(self.texts), len(self.lights))

    def rollback(self, snap):
        counts, nt, nl = snap
        for k in [k for k in self.q if k not in counts]:
            del self.q[k]
        for k, n in counts.items():
            del self.q[k][n:]
        del self.texts[nt:]
        del self.lights[nl:]

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor(uniq(f"{label}_{mk}"), mesh, M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


_USED = set()


def uniq(label):
    n, k = label, 2
    while n in _USED:
        n = f"{label}_{k}"
        k += 1
    _USED.add(n)
    return n


def text_now(label, text, x, y, z, yaw, size, rgb):
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", text)
    except Exception:  # noqa: BLE001
        c.set_text(text)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log(f"  text alignment not set for {label}: {e}")
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + uniq(label))
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + uniq(label))
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


class Frame:
    """A local frame: lx forward, ly left, z up from oz.
    box() takes lx, ly, z0 (bottom), z1 (top), sx (along x), sy (along y)."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def bar(self, label, mk, lx0, ly0, z0, lx1, ly1, z1, thick):
        x0, y0 = self.world(lx0, ly0)
        x1, y1 = self.world(lx1, ly1)
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        hl = math.hypot(dx, dy)
        ln = math.hypot(hl, dz)
        if ln < 0.5 or thick < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, hl)) if hl > 0.01 else (-90.0 if dz < 0 else 90.0)
        self.b.box(label, mk, (x0 + x1) / 2.0, (y0 + y1) / 2.0, self.oz + (z0 + z1) / 2.0,
                   ln, thick, thick, yaw, pitch)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


# ---------------------------------------------------------------- site numbers
FP_LX, FP_LY = 2600.0, 3000.0   # floor pad: lx the depth, ly across the front
RIM = 100.0
FLOOR_OVER = 4.0
SKIRT_BELOW = 60.0
GRID = 250.0
MARGIN = 100.0
SITE_H = 700.0
MAX_RANGE = 150.0
INNER_HALF = 3000.0

ROAD_RECTS = [
    (-139330.0, -7330.0, -106500.0, -103500.0),    # cross street between S9 and S10
    (-118500.0, -115500.0, -121500.0, 109500.0),   # avenue between J and S9/S10 blocks
    (-139330.0, -136330.0, -121500.0, 109500.0),   # outer (west) edge road
    (-121500.0, -118500.0, -121500.0, 109500.0),   # avenue east of the resort (I-J street)
]


def rect_bounds(cx, cy, w, d, yaw):
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def trace_point(x, y):
    key = (int(round(x / 100.0)), int(round(y / 100.0)))
    if key in _tcache:
        return _tcache[key]
    if _world[0] is None:
        _world[0] = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    ignore = []
    out = (None, "")
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(
            _world[0], unreal.Vector(x, y, 60000.0), unreal.Vector(x, y, -20000.0),
            unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
            unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            break
        t = h.to_tuple()
        if not t[0]:
            break
        actor = t[9] if len(t) > 9 and isinstance(t[9], unreal.Actor) else next(
            (v for v in t if isinstance(v, unreal.Actor)), None)
        if actor is not None and ("HLOD" in actor.get_actor_label()
                                  or "HLOD" in actor.get_class().get_name()):
            ignore.append(actor)
            continue
        if actor is not None and actor.get_class().get_name().startswith("Landscape"):
            out = (t[5].z, "landscape")
        else:
            out = (t[5].z, (actor.get_actor_label() if actor is not None else ""))
        break
    _tcache[key] = out
    return out


_world = [None]
_tcache = {}

GROUND_WORDS = ("sand", "beach", "shore", "coast", "dune", "lawn", "grass", "ground",
                "terrain", "lot", "pad")
BLOCK_WORDS = ("water", "pool", "lagoon", "roof", "podium", "glass", "umb", "cabana",
               "canopy", "pergola", "wall", "rail", "sign", "house", "gar_slab",
               "rt_deck", "htl_", "villa_body", "villa_core", "bc_house", "sofa",
               "chair", "lounger", "daybed", "table", "bench", "fire", "fountain",
               "lamp", "stool", "dj_", "curtain", "cushion", "pillow", "towel",
               "palm", "frond", "tree", "leaf", "shrub", "hedge", "bush", "flower",
               "topiary", "counter", "bar_", "road", "street", "avenue", "asphalt",
               "kerb", "curb", "lane", "junction", "crossing", "tram", "car_", "veh_",
               "slab", "apron", "walkway", "sidewalk", P)


def is_dry(label):
    if label == "landscape":
        return True
    low = label.lower()
    if low.startswith("gridx_") and "lot_pad" in low:
        return True
    if any(w in low for w in BLOCK_WORDS):
        return False
    return any(w in low for w in GROUND_WORDS)


def try_spot(clear, cx, cy, yaw):
    ahw = (FP_LX + 2 * RIM) / 2.0
    ahd = (FP_LY + 2 * RIM) / 2.0
    quick = [(0.0, 0.0), (ahw - 200.0, ahd - 200.0), (-(ahw - 200.0), ahd - 200.0),
             (ahw - 200.0, -(ahd - 200.0)), (-(ahw - 200.0), -(ahd - 200.0))]
    probes = [(cx, cy)] + [rel(cx, cy, yaw, dx, dy) for dx, dy in
                           ((ahw, ahd), (-ahw, ahd), (ahw, -ahd), (-ahw, -ahd))]
    if any(RWK.rw_keepout(px, py) for (px, py) in probes):
        return None, "inside the River Walk keep-out"
    qz = []
    for dx, dy in quick:
        wx, wy = rel(cx, cy, yaw, dx, dy)
        z, label = trace_point(wx, wy)
        if z is None:
            return None, "no ground under the footprint"
        if not is_dry(label):
            return None, f"not dry trusted ground ({label})"
        qz.append(z)
    if max(qz) - min(qz) > MAX_RANGE + 100.0:
        return None, "ground varies too much"
    zs = []
    labels = {}
    nx = max(3, int(round((FP_LX + 2 * RIM) / GRID)))
    ny = max(3, int(round((FP_LY + 2 * RIM) / GRID)))
    for i in range(nx + 1):
        for j in range(ny + 1):
            dx = -ahw + (FP_LX + 2 * RIM) * i / nx
            dy = -ahd + (FP_LY + 2 * RIM) * j / ny
            wx, wy = rel(cx, cy, yaw, dx, dy)
            if RWK.rw_keepout(wx, wy):
                return None, "inside the River Walk keep-out"
            z, label = trace_point(wx, wy)
            if z is None:
                return None, "no ground under the footprint"
            if not is_dry(label):
                return None, f"not dry trusted ground ({label})"
            labels[label] = labels.get(label, 0) + 1
            zs.append(z)
    mn, mx = min(zs), max(zs)
    if mx - mn > MAX_RANGE:
        return None, f"ground varies over {MAX_RANGE:.0f} cm"
    x0, x1, y0, y1 = rect_bounds(cx, cy, FP_LX + 2 * RIM, FP_LY + 2 * RIM, yaw)
    why = clear.blocked_by(x0, x1, y0, y1, mn - SKIRT_BELOW - 20.0, mx + FLOOR_OVER + SITE_H,
                           margin=MARGIN)
    if why is not None:
        return None, f"blocked by {why}"
    for dx, dy in quick:
        wx, wy = rel(cx, cy, yaw, dx, dy)
        gz = clear.ground(wx, wy)
        if gz is None or gz < mn - 80.0 or gz > mx + 80.0:
            return None, "city_clear ground disagrees with the scan"
    top = ", ".join(f"{k} ({v})" for k, v in sorted(labels.items(), key=lambda kv: -kv[1])[:3])
    return (mn, mx, (x0, x1, y0, y1), top), None


def water_dir(cx, cy):
    dirs = ((1.0, 0.0), (-1.0, 0.0), (0.0, 1.0), (0.0, -1.0))
    for want_lagoon in (True, False):
        k = 1000.0
        while k <= 12000.0:
            for dx, dy in dirs:
                for lat in (-1500.0, 0.0, 1500.0):
                    x = cx + dx * k - dy * lat
                    y = cy + dy * k + dx * lat
                    if RWK.rw_keepout(x, y):
                        continue
                    z, label = trace_point(x, y)
                    if z is None:
                        continue
                    low = label.lower()
                    if "water" not in low and "ocean" not in low:
                        continue
                    if want_lagoon and "lagoon" not in low:
                        continue
                    return math.degrees(math.atan2(dy, dx)), label
            k += 1000.0
    return None, ""


def clear_of_roads(cx, cy, yaw):
    x0, x1, y0, y1 = rect_bounds(cx, cy, FP_LX + 2 * RIM + 1000.0, FP_LY + 2 * RIM + 1000.0, yaw)
    for rx0, rx1, ry0, ry1 in ROAD_RECTS:
        if x0 < rx1 and rx0 < x1 and y0 < ry1 and ry0 < y1:
            return False
    return True


def block_centre(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def block_offsets(lim):
    offs = [(0.0, 0.0)]
    for step in (500.0, 1000.0):
        if lim >= step:
            for dx, dy in ((step, 0.0), (-step, 0.0), (0.0, step), (0.0, -step),
                           (step, step), (-step, step), (step, -step), (-step, -step)):
                offs.append((dx, dy))
    return offs


# ---------------------------------------------------------------- parts
def floor_platform(b, f, mn):
    top = f.oz
    ptop = top - 6.0
    b.box("skirt", "stone", f.ox, f.oy, (mn - SKIRT_BELOW + ptop) / 2.0,
          FP_LX + 2 * RIM, FP_LY + 2 * RIM, ptop - (mn - SKIRT_BELOW), f.yaw)
    f.box("floor_pad", "charcoal", 0.0, 0.0, -7.0, 0.0, FP_LX - 60.0, FP_LY - 60.0)
    for lx, ly, sx, sy in ((FP_LX / 2.0 - 15.0, 0.0, 30.0, FP_LY - 60.0),
                           (-(FP_LX / 2.0 - 15.0), 0.0, 30.0, FP_LY - 60.0),
                           (0.0, FP_LY / 2.0 - 15.0, FP_LX - 60.0, 30.0),
                           (0.0, -(FP_LY / 2.0 - 15.0), FP_LX - 60.0, 30.0)):
        f.box("coping", "stone_pale", lx, ly, -1.0, 8.0, sx, sy)
    bump("floor pads")


def stool(f, lx, ly, yaw=0.0):
    f.cyl("stool_base", "black_metal", lx, ly, 0.0, 4.0, 20.0)
    f.cyl("stool_post", "steel", lx, ly, 4.0, 68.0, 3.0)
    f.cyl("stool_ring", "brass", lx, ly, 30.0, 33.0, 17.0)
    f.cyl("stool_seat", "cushion", lx, ly, 68.0, 77.0, 20.0)
    bump("stools")


def high_top(f, lx, ly, n_stools=4):
    f.cyl("table_post", "steel", lx, ly, -2.0, 100.0, 5.0)
    f.cyl("table_foot", "black_metal", lx, ly, -2.0, 4.0, 26.0)
    f.cyl("table_top", "stone_pale", lx, ly, 100.0, 106.0, 32.0)
    for k in range(n_stools):
        a = k * 360.0 / n_stools + 20.0
        sx, sy = rel(lx, ly, a, 62.0, 0.0)
        stool(f, sx, sy, yaw=a + 180.0)
    bump("high-top tables")


def netting(f, lx, ly, length, h=240.0):
    """Steel-mesh safety netting in a frame along local ly: posts, top and bottom rails,
    and a cross-hatch mesh. Call it in a frame turned so ly runs the way the net should."""
    for ey in (-length / 2.0 + 8.0, length / 2.0 - 8.0):
        f.cyl("net_post", "black_metal", lx, ly + ey, -2.0, h + 20.0, 5.0)
    for zc in (h, 20.0):
        f.rod("net_rail", "black_metal", lx, ly, zc, length - 16.0, 3.0, roll=90.0)
    n = max(2, int(length / 45.0))
    for i in range(n + 1):
        yy = -length / 2.0 + 8.0 + (length - 16.0) * i / n
        f.box("net_wire_v", "steel", lx, ly + yy, 20.0, h, 1.2, 1.2)
    m = max(2, int(h / 45.0))
    for j in range(m + 1):
        zz = 20.0 + (h - 20.0) * j / m
        f.box("net_wire_h", "steel", lx, ly, zz, zz + 1.2, 1.2, length - 16.0)
    bump("netting frames")


def lane_stall(f, lx0, ly, lane_no, board_kind):
    """One lane behind netting: the stall runs lx0-520..lx0 along the pad edge, its
    backstop wall at the back (lx0-500) and its netting at the front (lx0). Boards face
    the thrower (+lx), so every board layer is turned 90 degrees to stand on the wall."""
    back_lx = lx0 - 500.0
    f.box("backstop_wall", "charcoal", back_lx, ly, -2.0, 330.0, 26.0, 280.0)
    f.box("backstop_wing", "charcoal", back_lx, ly - 150.0, -2.0, 300.0, 26.0, 40.0)
    f.box("backstop_wing", "charcoal", back_lx, ly + 150.0, -2.0, 300.0, 26.0, 40.0)
    # a board on the wall: layers stack out along +lx, each smaller, never coplanar
    if board_kind == "axe":
        for off, mk, r in ((13.0, "stone_pale", 58.0), (17.0, "charcoal", 40.0),
                           (21.0, "stone_pale", 24.0), (25.0, "brass", 9.0)):
            f.rod("axe_board", mk, back_lx + off, ly, 220.0, 8.0, r, pitch=90.0)
    else:
        for off, mk, r in ((13.0, "charcoal", 62.0), (17.0, "stone_pale", 50.0),
                           (21.0, "black_metal", 38.0), (25.0, "stone_pale", 26.0),
                           (29.0, "brass", 9.0)):
            f.rod("dart_board", mk, back_lx + off, ly, 240.0, 8.0, r, pitch=90.0)
    f.box("oche_line", "brass", lx0 - 160.0, ly, -7.0, -5.0, 6.0, 250.0)
    for sy in (-135.0, 135.0):
        f.box("lane_guide", "steel", lx0 - 330.0, ly + sy, -7.0, -5.0, 320.0, 4.0)
    f.text("lane_no", lane_no, back_lx + 16.0, ly, 310.0, 13.0, (255, 220, 170), yaw=0.0)
    netting(f, lx0 - 10.0, ly, 280.0)             # across the front of the lane
    for s in (-1.0, 1.0):                          # the two sides, along lx (frame turned 90)
        netting(f.sub(lx0 - 255.0, ly + s * 140.0, yaw=90.0), 0.0, 0.0, 500.0)
    bump("lanes")


def long_bar(f):
    """The long bar down the local -ly side: black metal front, stone top, brass rail,
    a warm LED line, a back-bar wall of shelves stacked with bottles under a glow strip,
    six stools on the inside, taps and glasses on the top."""
    bx, ly0 = -650.0, -940.0
    f.box("bar_front", "black_metal", bx, ly0, -2.0, 108.0, 70.0, 1400.0)
    f.box("bar_top", "stone_pale", bx, ly0, 108.0, 116.0, 96.0, 1460.0)
    f.box("bar_led", "glow", bx + 36.0, ly0, 100.0, 103.0, 3.0, 1380.0)
    f.rod("bar_rail", "brass", bx + 60.0, ly0, 26.0, 1400.0, 3.0, roll=90.0)
    for k in range(7):
        yy = -600.0 + 200.0 * k
        f.box("bar_brace", "brass", bx + 44.0, ly0 + yy, 22.0, 26.0, 18.0, 4.0)
    # back bar against the pad's back edge
    f.box("backbar_wall", "charcoal", -1190.0, ly0, -2.0, 300.0, 30.0, 1500.0)
    f.box("backbar_glow", "glow", -1173.0, ly0, 180.0, 184.0, 3.0, 1400.0)
    for zz in (70.0, 140.0, 210.0):
        f.box("backbar_shelf", "stone_pale", -1160.0, ly0, zz, zz + 6.0, 60.0, 1400.0)
        for k in range(14):
            yy = -630.0 + 97.0 * k
            mk = ("bottle", "glass")[k % 2]
            f.cyl("shelf_bottle", mk, -1140.0, ly0 + yy, zz + 6.0, zz + 32.0 + (k % 4) * 4.0, 4.0)
            f.cyl("shelf_bottle_neck", mk, -1140.0, ly0 + yy, zz + 32.0, zz + 38.0 + (k % 4) * 4.0, 1.6)
    for k in range(4):
        yy = -480.0 + 280.0 * k
        f.cyl("tap_post", "brass", bx - 5.0, ly0 + yy, 116.0, 140.0, 2.6)
        f.cyl("tap_handle", "black_metal", bx - 5.0, ly0 + yy, 138.0, 144.0, 6.0, ry=2.4)
    for k in range(5):
        yy = -400.0 + 200.0 * k
        f.cyl("bar_glass", "glass", bx + 10.0, ly0 + yy, 116.0, 128.0, 4.2)
    for k in range(6):
        yy = -620.0 + 248.0 * k
        stool(f, bx + 105.0, ly0 + yy, yaw=-90.0)
    f.light("bar_light", bx, ly0, 250.0, 420.0, 1200.0)
    bump("long bars")


def lounge(f, lx, ly):
    """Two low sofas facing each other across a glass coffee table."""
    for s in (-1.0, 1.0):
        f.box("sofa_base", "fabric", lx, ly + s * 130.0, -2.0, 40.0, 220.0, 90.0)
        f.box("sofa_seat", "cushion", lx, ly + s * 130.0, 40.0, 56.0, 210.0, 82.0)
        f.box("sofa_back", "fabric", lx - 92.0, ly + s * 130.0, 40.0, 96.0, 24.0, 90.0)
    f.box("coffee_table", "glass", lx + 100.0, ly, 40.0, 44.0, 90.0, 160.0)
    f.box("coffee_table_base", "black_metal", lx + 100.0, ly, -2.0, 40.0, 10.0, 10.0)
    bump("lounges")


def entrance(f, name):
    """The arrival arch on the pad's +lx front: posts, a beam, a lit name board facing
    out (+lx), stone path slabs in, a menu board and two path lamps."""
    gx = FP_LX / 2.0 - 40.0
    for s in (-1.0, 1.0):
        f.cyl("gate_post", "black_metal", gx, s * 250.0, -2.0, 320.0, 8.0)
        f.cyl("gate_post_cap", "brass", gx, s * 250.0, 320.0, 328.0, 10.0)
    f.box("gate_beam", "black_metal", gx, 0.0, 320.0, 336.0, 14.0, 560.0)
    f.box("gate_panel", "charcoal", gx, 0.0, 236.0, 318.0, 6.0, 430.0)
    f.box("gate_trim", "glow", gx + 4.0, 0.0, 238.0, 242.0, 3.0, 410.0)
    f.text("gate_text", name, gx + 5.0, 0.0, 278.0, 24.0, (255, 226, 180), yaw=0.0)
    for lx in (gx - 100.0, gx - 200.0):
        f.box("path_slab", "stone_pale", lx, 0.0, -2.0, 4.0, 72.0, 200.0)
    f.box("menu_panel", "black_metal", gx - 300.0, -1250.0, 100.0, 190.0, 4.0, 110.0)
    f.text("menu_text", "AXES & ALES", gx - 297.0, -1250.0, 158.0, 9.0, (255, 226, 180), yaw=0.0)
    f.text("menu_text2", "DARTS NIGHTLY", gx - 297.0, -1250.0, 140.0, 9.0, (255, 226, 180), yaw=0.0)
    for ly in (-1150.0, 1150.0):
        f.cyl("lamp_base", "black_metal", gx - 420.0, ly, -2.0, 12.0, 15.0)
        f.cyl("lamp_pole", "black_metal", gx - 420.0, ly, 10.0, 262.0, 4.5)
        f.box("lamp_head", "brass", gx - 420.0, ly, 258.0, 272.0, 24.0, 24.0)
        f.box("lamp_glow", "glow", gx - 420.0, ly, 256.0, 258.0, 20.0, 20.0)
    bump("entrances")


def palm(f, lx, ly, h):
    segs = 7
    sh = (h - 60.0) / segs
    for k in range(segs):
        r = 20.0 - k * 1.2
        f.cyl("palm_trunk", "bark", lx, ly, 40.0 + k * sh - 2.0, 40.0 + (k + 1) * sh, r)
    top = 40.0 + h - 60.0
    for k in range(9):
        a = k * 40.0
        ex, ey = rel(lx, ly, a, 180.0, 0.0)
        f.box("palm_frond", "leaf", (lx + ex) / 2.0, (ly + ey) / 2.0, top + 18.0, top + 22.0,
              200.0, 30.0, yaw=a, pitch=-14.0)
    bump("palms")


def planter(f, lx, ly, h=140.0):
    size = 160.0
    t = 16.0
    x0, x1, y0, y1 = lx - size / 2.0, lx + size / 2.0, ly - size / 2.0, ly + size / 2.0
    for a0, a1, b0, b1 in ((x0, x1, y0, y0 + t), (x0, x1, y1 - t, y1),
                          (x0, x0 + t, y0 + t, y1 - t), (x1 - t, x1, y0 + t, y1 - t)):
        f.box("planter_wall", "stone", (a0 + a1) / 2.0, (b0 + b1) / 2.0, -2.0, h, a1 - a0, b1 - b0)
    f.box("planter_soil", "soil", lx, ly, h - 8.0, h, size - 2 * t, size - 2 * t)
    palm(f, lx, ly, 620.0)
    bump("planters")


def build_room(b, spot, name):
    """One bar on the 26 x 30 m pad (lx depth x ly width), its entrance on +lx:
    the long bar and back bar down -ly, the lounge at the back, four netted lanes
    (three axe, one darts) along +ly, and three high-top tables in the middle aisle."""
    f = Frame(b, spot["cx"], spot["cy"], spot["mx"] + FLOOR_OVER, spot["yaw"])
    floor_platform(b, f, spot["mn"])
    entrance(f, name)
    long_bar(f)
    for i, ly in enumerate((-850.0, -250.0, 350.0)):
        lane_stall(f, 990.0, ly, "LANE %d" % (i + 1), "axe")
    lane_stall(f, 990.0, 950.0, "DARTS", "darts")
    for ly in (-380.0, 180.0, 740.0):
        high_top(f, -80.0, ly)
    lounge(f, -350.0, -1250.0)
    for lx, ly in ((1150.0, -1350.0), (1150.0, 1350.0), (-1150.0, 1350.0), (-1150.0, -1350.0)):
        planter(f, lx, ly)
    f.light("floor_light", -100.0, 0.0, 320.0, 380.0, 1500.0, (255, 210, 160))
    bump("axe and darts bars")


# ---------------------------------------------------------------- run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    load_materials()
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
    log(f"destroyed previous {P}* actors (this run only)")
    clear = CC.Clearance(own_prefix=P, log=log)
    blocks = DP.theme_blocks("resort")
    centre = DP.DISTRICTS["resort"]["centre"]
    block_order = sorted(blocks, key=lambda bl: math.hypot(block_centre(bl)[0] - centre[0],
                                                           block_centre(bl)[1] - centre[1]))
    lim = INNER_HALF - 100.0 - max(FP_LX, FP_LY) / 2.0 - RIM
    offs = block_offsets(lim)
    found = []
    tally = {}
    want = 4
    for block in block_order:
        if len(found) >= want:
            break
        cxb, cyb = block_centre(block)
        for dx, dy in offs:
            if len(found) >= want:
                break
            cx, cy = cxb + dx, cyb + dy
            if any(math.hypot(cx - s["cx"], cy - s["cy"]) < 5000.0 for s in found):
                continue
            yaw, wlabel = water_dir(cx, cy)
            if yaw is None:
                yaw, wlabel = 0.0, "no water nearby"
            if not clear_of_roads(cx, cy, yaw):
                tally["too near a ring-3 road"] = tally.get("too near a ring-3 road", 0) + 1
                continue
            got, reason = try_spot(clear, cx, cy, yaw)
            if got is None:
                tally[reason] = tally.get(reason, 0) + 1
                continue
            mn, mx, aabb, top = got
            found.append({"cx": cx, "cy": cy, "yaw": yaw, "mn": mn, "mx": mx, "aabb": aabb,
                          "labels": top, "where": f"resort block {block}, water {wlabel}"})
            break
    log(f"resort blocks: {len(found)} spot(s) found of {want} wanted")

    built = []
    for i, spot in enumerate(found):
        name = NAMES[i % len(NAMES)]
        x0, x1, y0, y1 = spot["aabb"]
        if not clear.is_clear(x0, x1, y0, y1, spot["mn"] - SKIRT_BELOW - 20.0,
                              spot["mx"] + FLOOR_OVER + SITE_H, margin=MARGIN,
                              what=f"{name} final check"):
            SKIPPED.append(name)
            continue
        b = Batch()
        snap = b.snapshot()
        try:
            build_room(b, spot, name)
        except Exception:
            b.rollback(snap)
            log(f"builder failed for {name} (discarded, nothing merged)\n{traceback.format_exc()}")
            SKIPPED.append(name)
            continue
        b.flush()
        clear.claim(x0, x1, y0, y1, spot["mn"] - SKIRT_BELOW - 20.0, spot["mx"] + FLOOR_OVER + SITE_H)
        built.append(name)
        log(f"built {name} at ({spot['cx']:.0f}, {spot['cy']:.0f}) yaw {spot['yaw']:.0f}, "
            f"{spot['where']}, ground {spot['mn']:.0f}..{spot['mx']:.0f}, traces: {spot['labels']}")
    log(f"axe and darts bars built: {len(built)} ({', '.join(built) or 'none'})")
    log(f"skipped: {len(SKIPPED)} ({', '.join(SKIPPED) or 'none'})")
    if tally:
        log("skip reasons: " + "; ".join(f"{k} ({v})" for k, v in sorted(tally.items())))
    for key in sorted(COUNT):
        log(f"  {key}: {COUNT[key]}")
    log(f"clearance skips: {clear.skipped}")


LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
try:
    run()
except Exception:
    LOG.append("FATAL\n" + traceback.format_exc())
    print("FATAL\n" + traceback.format_exc())
finally:
    with open(LOG_PATH, "w") as fh:
        fh.write("\n".join(LOG) + "\n")
    print(f"wrote {LOG_PATH}")
