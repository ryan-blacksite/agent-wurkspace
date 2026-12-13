"""night_riverwalk: night lights for the River Walk (job 333 of the office swarm). Label prefix nl333x_, folder
City/Night/Riverwalk, new materials (fallbacks only) in /Game/City/Night/Riverwalk.

SWARM.md row 333, word for word: "Night lights for the River Walk: string lights over patios, uplit palms and
trees, lit pool edges, lanterns, warm window glow on hangout spots". Section 332-338: festoon strings between
posts or buildings over patios and terraces, uplights at the foot of palms and trees, lit edges on pools and
water features, lanterns on paths, warm emissive glow on windows of bars and restaurants that read flat at
night. Lights cast no shadows, and each job places at most 150 real light actors; the rest is emissive.

What is already there (so this layer adds, never duplicates): rw_life (rwx_) strung catenaries across the river
at street level, uplit the walls, its palms and the other jobs' trees, and put downlights under the bridges;
rw_banks (rwb_) lit the stair nosings, terrace steps, bridge undersides and the plunge deck edges; rw_island
(rwi_) lit its pergola patios, the promenade lanterns, the fountain and The Halo; rw_streets (rws_) lit the
street-level promenade with a lamp every 25 m. None of them lit the water's edge itself, hung festoon lights
low over the patios, washed the river-level shopfront glass warm, or lantern-lit the falls viewing bay from
the overlook bridge. Those four gaps are this job:

- Lit water edges: a continuous warm LED strip in the paving 48 cm behind the kerb lip, following both
  river-level walkways the whole loop (outer bank and island), and along the inlet wall coping from the falls
  lip north to the bay. Emissive only. Every segment's ground is traced just above the walkway and must land
  on it (within a few cm, level across the segment), and a segment blocked by a small piece is skipped.
- Festoon poles over the walkways and patios: slim black steel poles (3.4 m, bolted base, warm glass globe)
  at the water's edge of both walkways, about every 11 m, each standing on traced walkway, clear of bridges
  and the falls. Swags run pole to pole along each walkway, and a second swag runs from a pole back to a
  traced shopfront face (job 56 outer / job 57 island) where one stands behind it, so a canopy of bulbs
  hangs over the patios at the river-level fronts. Every strand's path is probe-traced (awnings, pergolas,
  bridges and balconies reject it), sags stay above head height, and the walking lane stays 5+ m wide.
- Facade lanterns: a black wall lantern on a short arm, about every 4.4 m along the river-level fronts of
  jobs 56 and 57, mounted only where a trace at lantern height finds that job's own front within reach of the
  wall line. The warm lens is the glow on the bar and restaurant glass; the arm and backplate sit off the
  traced face, never through it.
- The falls overlook: two lantern posts on the viewing bay of the overlook bridge over the inlet, inset from
  its glass, with a swag between them framing the falls, and two real point lights at their heads.
- Island plaza swags: bulb swags between the island promenade lanterns (job 57's, traced at head height),
  following the plaza ring at street level. Emissive only; those lanterns already carry their own lights.

Rules kept:
- Additions only. At the start it destroys only its own nl333x_ actors. Nothing else is moved, hidden,
  re-materialled or deleted, and no asset is deleted.
- city_clear.Clearance with allow_water=True (the River Walk sits inside city_clear's coarse bay-water
  rectangle, so the water guard is replaced by this job's own: every piece's plan box must lie inside
  RW_SITE, or inside the inlet corridor x 7300..9300, y FALLS_Y..-9100, and every ground is traced).
  Curved River Walk pieces of the other jobs (any box over 2.5 m across) are tested with line traces
  through each footprint instead of their bounding boxes, as rw_life.py does; small pieces block by box.
- Every repeated part is instanced (one InstancedStaticMeshComponent actor per part and material).
  Real lights: shadowless point lights only, counted against a 150 budget (the falls posts first, then
  facade lanterns and poles); everything else is emissive material. No people, no real brands, no browns.
- Units cm, z up, +y north, +x toward the bay. Walkway top is RW_WALK_Z + 2 (rw_banks), street G, the
  overlook deck top G + 140.5 (rw_banks OV_TOP), inlet coping top G + 100.

Builders (Batch, Frame, World traces, spot_ok) are adapted from rw_life.py under this job's prefix.

Photoreal pass (pass_night_riverwalk, job 503), editing this script in place: same nl333x_ prefix, folder,
light budget and every placement (nothing moved, nothing hidden, nothing destroyed beyond nl333x_*).
Bug fixes: the falls lantern head floated - the post stopped 3 cm under the globe (post now runs into the
globe as a socket, as the festoon poles always did); the facade lantern's solid lens box filled the same
space as its four corner posts (the glass is now 9 cm between the posts, butting the caps) and the posts
ran 1 cm into the caps (now 20 cm, butting them).
Look: the lit pieces are lit glass, not solid emissive lumps - festoon and falls globes are opal glass
shells (new M_Nl333x_GlobeGlass, translucent) over warm filament cores, and the facade lanterns are clear
warm glass (new M_Nl333x_LantGlass) in their black frames with a filament core and a steel finial on the
cap. The water-edge and inlet strips are now recessed profiles: dark metal channel rails butting the
paving edge to edge with the warm diffuser 0.5 cm below the rail tops, so they read as trimmed LED
profiles in the paving instead of glowing slabs lying on it. Festoon and falls posts get anchor bolts on
their base plates. Glass, cores and diffusers cast no shadows. No browns, no people; the tubular poles and
hardware stay as turned cylinders and boxes (real proportions, real materials - there are no street-furniture
meshes in the project for these pieces, the same call the merged photoreal passes made).

Run in the live editor (PC session only, after jobs 54-59 and 201 are in the level):
    py "Scripts/night_riverwalk.py"
Log: night_riverwalk.txt next to this script.
Model: Qwen4 35B A3B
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

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "nl333x_"
FOLDER = "City/Night/Riverwalk"
ASSETS = "/Game/City/Night/Riverwalk"
RW_OTHERS = ("rwr_", "rwb_", "rwl_", "rwi_", "rws_", "rwx_", "rwf_", "hrwx_")   # the other River Walk jobs
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

# ------------------------------------------------------------------ the plan (district_plan)
G = DP.G                                  # street, -3800
WALK_Z = DP.RW_WALK_Z                     # river walkways, -4260
WALK_TOP = WALK_Z + 2.0                   # walkway paving top (rw_banks), -4258
HALF_CH = DP.CHANNEL_W / 2.0              # 900: water edge offset from the centreline
W_OFF = HALF_CH + DP.WALK_W               # 1500: the wall line (walls and shopfronts)
COPING_Z = G + 100.0                      # inlet wall coping top (rw_banks PARAPET_TOP), -3700
OV_TOP = G + 140.5                        # overlook deck top (rw_banks OV_TOP), -3659.5
OV_Y = DP.FALLS_OVERLOOK_Y                # -14800
INLET_X = (DP.INLET[0], DP.INLET[1])      # 7500, 9100
ROAD_Y = (-11900.0, -10300.0)             # road_bay_drive over the inlet (tower_city_bay.py)

STRIP_OFF = HALF_CH + 48.0                # lit strip centre: 48 cm behind the water edge, on the paving
POLE_OFF = HALF_CH + 75.0                 # festoon pole centre: 75 cm behind the water edge
POLE_H = 340.0                            # pole top (globe centre)
POLE_PITCH = 1100.0                       # poles along each walkway
POLE_ATTACH = POLE_H - 8.0                # swag height on the pole, just under the globe
RADIAL_Z = 302.0                          # facade anchor height over the walkway
LANTERN_Z = 265.0                         # facade lantern centre height over the walkway
LANTERN_PITCH = 440.0
PLAZA_BACK = DP.RING["island_ring"]       # -2900 (rw_island BACK)
PLAZA_LANTERN_OFF = PLAZA_BACK - 90.0     # job 57's promenade lantern ring
SMALL = 250.0                             # River Walk boxes larger than this are trace-tested, not box-tested
MAX_LIGHTS = 150                          # SWARM.md 332-338: at most 150 real light actors

L = []
placed = {}
LIGHTS = {"point": 0}
OWN = []                  # this run's footprints: (cx, cy, yaw, hx, hy, z0, z1)
SKIPS = {}


def log(msg):
    L.append(str(msg))
    print(str(msg))


def count(key, n=1):
    placed[key] = placed.get(key, 0) + n


def skip(why):
    SKIPS[why] = SKIPS.get(why, 0) + 1


# ------------------------------------------------------------------ ring geometry
def rp(th, off):
    x, y, _ = DP.at(th, off)
    return x, y


def nyaw(th, off=0.0):
    return DP.at(th, off)[2]


def cm_per_deg(th, off):
    a, b = DP.ring(off)
    t = math.radians(th)
    return math.hypot(a * math.sin(t), b * math.cos(t)) * math.pi / 180.0


def deg_for(th, off, cm):
    return cm / max(cm_per_deg(th, off), 1.0)


def angdiff(a, b):
    return (a - b + 180.0) % 360.0 - 180.0


def in_site(x, y):
    s = DP.RW_SITE
    if s[0] <= x <= s[1] and s[2] <= y <= s[3]:
        return True
    return 7300.0 <= x <= 9300.0 and DP.FALLS_Y - 100.0 <= y <= -9100.0     # the inlet corridor


def near_bridge(th, side, off, keep):
    return any(abs(angdiff(th, b)) * cm_per_deg(th, off) < keep for b in DP.BRIDGES)


def xform(x, y, z, yaw=0.0, pitch=0.0, sx=1.0, sy=None, sz=None, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


# ------------------------------------------------------------------ instancing (adapted from rw_life.py)
_sds = [None]


def ism_actor(label, sm, mat, transforms, shadow=True):
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    if sm is None:
        raise RuntimeError(f"mesh for {label} did not load")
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
    if mat is not None:
        comp.set_material(0, mat)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts the attach
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            mel.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    if not shadow:
        comp.set_editor_property("cast_shadow", False)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("bulb", "wire", "led", "lens", "glow")
# Lit glass shells and filament cores never cast either: they are light, not geometry.
NO_SHADOW_SUFFIX = ("_glass", "_core")


class Batch:
    """Queues instances by (part, mesh, material) and turns each queue into one ISM actor at the end."""

    def __init__(self):
        self.q = {}
        self.warned = 0

    def _add(self, key, mesh, mat, t):
        mname = mat.get_name() if mat is not None else "-"
        self.q.setdefault((key, mesh, mname), (mat, []))[1].append(t)

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if sx < 0.3 or sy < 0.3 or sz < 0.3:
            if self.warned < 20:
                log(f"WARNING: degenerate box {key} at ({x:.0f},{y:.0f},{z:.0f}) {sx:.1f}x{sy:.1f}x{sz:.1f}, skipped")
            self.warned += 1
            return
        self._add(key, CUBE, mat, xform(x, y, z, yaw, pitch, sx / 100.0, sy / 100.0, sz / 100.0, roll))

    def cyl(self, key, mat, x, y, z0, z1, r, yaw=0.0, pitch=0.0, roll=0.0):
        h = abs(z1 - z0)
        if h < 0.3 or r < 0.3:
            return
        self._add(key, CYL, mat, xform(x, y, (z0 + z1) / 2.0, yaw, pitch, r / 50.0, r / 50.0, h / 100.0, roll))

    def ell(self, key, mat, x, y, z, rx, ry, rz, yaw=0.0):
        if rx < 0.3 or ry < 0.3 or rz < 0.3:
            return
        self._add(key, SPHERE, mat, xform(x, y, z, yaw, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def flush(self):
        n = 0
        names = {}
        for (key, mesh, mname), (mat, ts) in self.q.items():
            names[key] = names.get(key, 0) + 1
            label = key if names[key] == 1 else f"{key}_{mname}"
            ism_actor(label, mesh, mat, ts,
                      shadow=not (key.startswith(NO_SHADOW) or key.endswith(NO_SHADOW_SUFFIX)))
            n += len(ts)
        log(f"instanced {n} pieces in {len(self.q)} actors")
        count("instances", n)
        count("ism_actors", len(self.q))
        self.q = {}


class Frame:
    """A local frame: +x forward, +y to its left, z up from oz; yaw is the frame's heading in the world."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw
        r = math.radians(yaw)
        self.c, self.s = math.cos(r), math.sin(r)

    def w(self, lx, ly):
        return self.ox + self.c * lx - self.s * ly, self.oy + self.s * lx + self.c * ly

    def sub(self, lx, ly, yaw=0.0, dz=0.0):
        x, y = self.w(lx, ly)
        return Frame(self.b, x, y, self.oz + dz, self.yaw + yaw)

    def box(self, key, mat, lx, ly, lz, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        """A box centred at local (lx, ly, lz) with local sizes (sx, sy, sz)."""
        x, y = self.w(lx, ly)
        self.b.box(key, mat, x, y, self.oz + lz, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, key, mat, lx, ly, z0, z1, r):
        x, y = self.w(lx, ly)
        self.b.cyl(key, mat, x, y, self.oz + z0, self.oz + z1, r)

    def ell(self, key, mat, lx, ly, lz, rx, ry, rz, yaw=0.0):
        x, y = self.w(lx, ly)
        self.b.ell(key, mat, x, y, self.oz + lz, rx, ry, rz, self.yaw + yaw)

    def rod(self, key, mat, a, b, w, h=None):
        """A straight bar of square section w (x h) from local point a to b (each (lx, ly, lz))."""
        h = w if h is None else h
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.3:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
        self.box(key, mat, (a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0, (a[2] + b[2]) / 2.0, ln, w, h, yaw, pitch)

    def obb(self, x0, x1, y0, y1):
        """(cx, cy, yaw, hx, hy) of a local rectangle, for the own-piece check."""
        cx, cy = self.w((x0 + x1) / 2.0, (y0 + y1) / 2.0)
        return cx, cy, self.yaw, abs(x1 - x0) / 2.0, abs(y1 - y0) / 2.0

    def aabb(self, x0, x1, y0, y1):
        pts = [self.w(a, b) for a in (x0, x1) for b in (y0, y1)]
        return min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)


def world_rod(b, key, mat, p, q, w):
    Frame(b, 0.0, 0.0, 0.0).rod(key, mat, p, q, w)


# ------------------------------------------------------------------ real lights (shadowless, budgeted)
def point_light(label, x, y, z, cd, radius, temp=2700.0):
    """A shadowless point light, if the 150-light budget allows. Returns True when placed."""
    if LIGHTS["point"] >= MAX_LIGHTS:
        skip("real-light budget (150) used up")
        return False
    try:
        a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
        c = a.point_light_component
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
        c.set_editor_property("intensity", float(cd))
        c.set_editor_property("attenuation_radius", float(radius))
        c.set_editor_property("use_temperature", True)
        c.set_editor_property("temperature", float(temp))
        c.set_editor_property("cast_shadows", False)
        a.set_actor_label(P + label)
        a.set_folder_path(FOLDER + "/Lights")
        LIGHTS["point"] += 1
        return True
    except Exception as e:  # noqa: BLE001
        log(f"light {label} not made: {e}")
        return False


# ------------------------------------------------------------------ materials (existing first, as rw_life)
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/MI/"
# key: (existing asset or None, fallback name, rgb, roughness, metallic, emissive)
MAT_SPEC = {
    "led": (SF + "MI_SF_WarmStrip", "M_Nl333x_WarmStrip", (1.0, 0.6, 0.28), 0.5, 0.0, 10.0),
    "bulb": (LX + "M_Lifex_BulbWarm", "M_Nl333x_Bulb", (1.0, 0.78, 0.5), 0.4, 0.0, 12.0),
    "bmetal": (SF + "MI_SF_BlackMetal", "M_Nl333x_BlackMetal", (0.02, 0.02, 0.022), 0.40, 0.85, 0.0),
    "black": (LX + "M_Lifex_Black", "M_Nl333x_Black", (0.012, 0.012, 0.013), 0.40, 0.0, 0.0),
    "steel": (LX + "M_Lifex_BrushedSteel", "M_Nl333x_Steel", (0.56, 0.56, 0.57), 0.32, 1.0, 0.0),
    "wire": (LX + "M_Lifex_Wire", "M_Nl333x_Wire", (0.02, 0.02, 0.02), 0.5, 0.0, 0.0),
    "granite": (SF + "MI_SF_BlackStone", "M_Nl333x_Granite", (0.025, 0.024, 0.026), 0.18, 0.0, 0.0),
}


def make_mat(name, rgb, rough, metal, emit, opacity=None):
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
    if opacity is not None:
        m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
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
    if opacity is not None:
        o = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 450)
        o.set_editor_property("r", float(opacity))
        mel.connect_material_property(o, "", MP.MP_OPACITY)
    mel.recompile_material(m)
    return m


def build_materials():
    M = {}
    reused = made = 0
    for key, (path, name, rgb, rough, metal, emit) in MAT_SPEC.items():
        mat = None
        if path and unreal.EditorAssetLibrary.does_asset_exist(path):
            mat = unreal.load_asset(path)
        if mat is None:
            if path:
                log(f"  material {key}: {path} missing, making {name}")
            mat = make_mat(name, rgb, rough, metal, emit)
            made += 1
        else:
            reused += 1
        M[key] = mat
    # Lit glass: opal globes on the festoon and falls posts, and clear warm glass in the facade lanterns,
    # each over a glowing filament core (an opaque emissive solid reads as a lump, not as a lit lamp).
    M["globe_glass"] = make_mat("M_Nl333x_GlobeGlass", (0.95, 0.87, 0.72), 0.30, 0.0, 0.5, opacity=0.40)
    M["lant_glass"] = make_mat("M_Nl333x_LantGlass", (0.95, 0.85, 0.68), 0.12, 0.0, 0.0, opacity=0.30)
    made += 2
    log(f"materials: {reused} reused from the street-life and storefront kits, {made} made in {ASSETS}")
    return M


# ------------------------------------------------------------------ traces and checks (adapted from rw_life.py)
class World:
    """Line traces through the level that skip this job's own pieces and HLOD stand-ins."""

    def __init__(self, clear):
        self.clear = clear
        self.world = clear.world
        self.n = 0

    def hit(self, p, q, skip_veg=False):
        """First hit on the segment p -> q: (x, y, z, label) or None."""
        ignore = []
        for _ in range(10):
            self.n += 1
            r = unreal.SystemLibrary.line_trace_single(self.world, unreal.Vector(*p), unreal.Vector(*q),
                                                       unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
                                                       unreal.DrawDebugTrace.NONE, True)
            h = CC.hit_of(r)
            if h is None:
                return None
            t = h.to_tuple()
            if not t[0]:
                return None
            pt = t[5]
            a = t[9] if len(t) > 9 else None
            label = a.get_actor_label() if a is not None else ""
            if a is not None and (a.get_class().get_name().startswith("WorldPartitionHLOD") or "HLOD" in label
                                  or label.startswith(P) or (skip_veg and CC.is_vegetation(label))):
                ignore.append(a)
                continue
            return pt.x, pt.y, pt.z, label
        return None

    def down(self, x, y, z_top, z_bot, skip_veg=True):
        h = self.hit((x, y, z_top), (x, y, z_bot), skip_veg)
        return None if h is None else (h[2], h[3])


def blockers(clear, box, margin):
    """Labels of the obstacle boxes that count against box: large River Walk boxes of the other jobs are left
    to the traces, everything else (and their small pieces) blocks by its box."""
    out = []
    for i in clear._hits(box, margin):
        b, lb = clear.boxes[i]
        if lb.startswith(RW_OTHERS) and max(b[1] - b[0], b[3] - b[2]) > SMALL:
            continue
        out.append(lb)
    return out


def _obb_overlap(a, b):
    """Rotated rectangles (cx, cy, yaw, hx, hy, z0, z1) overlap? (separating axis test, plus the height range)."""
    if a[5] >= b[6] or b[5] >= a[6]:
        return False

    def axes(o):
        r = math.radians(o[2])
        return ((math.cos(r), math.sin(r)), (-math.sin(r), math.cos(r)))

    def corners(o):
        (ux, uy), (vx, vy) = axes(o)
        return [(o[0] + sx * o[3] * ux + sy * o[4] * vy, o[1] + sx * o[3] * uy + sy * o[4] * vy)
                for sx in (-1, 1) for sy in (-1, 1)]

    ca, cb = corners(a), corners(b)
    for ax, ay in axes(a) + axes(b):
        pa = [ax * x + ay * y for x, y in ca]
        pb = [ax * x + ay * y for x, y in cb]
        if max(pa) <= min(pb) or max(pb) <= min(pa):
            return False
    return True


def own_clash(o):
    return any(_obb_overlap(o, q) for q in OWN)


def probe(W, f, x0, x1, y0, y1, z0, z1):
    """Line traces through a local box of frame f: anything solid inside it (a wall, a step, a post) is a label.
    The traces run 3 cm inside the box, so a face the box only touches (a wall behind a bench) doesn't count."""
    x0, x1, y0, y1 = x0 + 3.0, x1 - 3.0, y0 + 3.0, y1 - 3.0
    xm, ym = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    lines = (((x0, y0), (x1, y1)), ((x0, y1), (x1, y0)), ((x0, ym), (x1, ym)), ((xm, y0), (xm, y1)),
             ((x0, y0), (x1, y0)), ((x0, y1), (x1, y1)), ((x0, y0), (x0, y1)), ((x1, y0), (x1, y1)))
    for z in (z0 + min(25.0, (z1 - z0) / 3.0), z0 + 0.8 * (z1 - z0)):
        for (ax, ay), (bx, by) in lines:
            pa, pb = f.w(ax, ay), f.w(bx, by)
            h = W.hit((pa[0], pa[1], f.oz + z), (pb[0], pb[1], f.oz + z))
            if h is not None:
                return h[3] or "something solid"
    for lx, ly in ((xm, ym), (x0 + 4, y0 + 4), (x0 + 4, y1 - 4), (x1 - 4, y0 + 4), (x1 - 4, y1 - 4)):
        px, py = f.w(lx, ly)
        h = W.hit((px, py, f.oz + z1), (px, py, f.oz + z0 + 4.0))
        if h is not None:
            return h[3] or "something overhead"
    return None


def spot_ok(clear, W, f, x0, x1, y0, y1, z0, z1, margin=8.0):
    """None when the local box of frame f (z0..z1 relative to f.oz) is free, else why not."""
    ax0, ax1, ay0, ay1 = f.aabb(x0, x1, y0, y1)
    if not (in_site(ax0, ay0) and in_site(ax1, ay1)):
        return "outside the River Walk site"
    o = f.obb(x0, x1, y0, y1) + (f.oz + z0, f.oz + z1)
    if own_clash(o):
        return "one of this run's own pieces"
    b = blockers(clear, (ax0, ax1, ay0, ay1, f.oz + z0, f.oz + z1), margin)
    if b:
        return b[0]
    return probe(W, f, x0, x1, y0, y1, z0, z1)


def take(f, x0, x1, y0, y1, z0, z1):
    OWN.append(f.obb(x0, x1, y0, y1) + (f.oz + z0, f.oz + z1))


def flat_ground(W, f, pts, lo, hi, tol):
    """Trace each local point down (starting just above hi); all must land between lo and hi within tol of
    each other. The highest is returned, or None."""
    zs = []
    for lx, ly in pts:
        x, y = f.w(lx, ly)
        h = W.down(x, y, hi + 120.0, lo - 150.0)
        if h is None or not (lo <= h[0] <= hi):
            return None
        zs.append(h[0])
    if max(zs) - min(zs) > tol:
        return None
    return max(zs)


def wall_frame(B, th, side, d, z):
    """Frame d cm off the wall line on the walkway side, +x toward the wall (out of the river), +y along it."""
    o = side * (W_OFF - d)
    x, y = rp(th, o)
    yaw = nyaw(th, o) if side > 0 else nyaw(th, o) + 180.0
    return Frame(B, x, y, z, yaw)


def face_hit(W, f, ly, lz, reach):
    """(distance, label) along the frame's +x from (0, ly, lz) to the first solid face, or None within reach."""
    pa, pb = f.w(0.0, ly), f.w(reach, ly)
    h = W.hit((pa[0], pa[1], f.oz + lz), (pb[0], pb[1], f.oz + lz))
    if h is None:
        return None
    return math.hypot(h[0] - pa[0], h[1] - pa[1]), h[3]


# ------------------------------------------------------------------ festoon strands
def strand(W, B, M, a, b, min_z, sag_frac=0.06):
    """One catenary of wire and bulbs from a to b (world points), or why not. The wire's path is traced in
    eight stretches (leaving 30 cm at each end, where a bracket or pole head legitimately sits), so a strand
    that would cross an awning, a pergola, a bridge or a balcony is left out whole."""
    ax, ay, az = a
    bx, by, bz = b
    span = math.hypot(bx - ax, by - ay)
    if span < 300.0 or span > 2600.0:
        return "span out of range"
    sag = min(sag_frac * span, min(az, bz) - min_z)
    if sag < 30.0:
        return "too low"
    n = max(6, int(span / 55.0))
    pts = []
    for j in range(n + 1):
        t = j / float(n)
        pts.append((ax + (bx - ax) * t, ay + (by - ay) * t, az + (bz - az) * t - sag * 4.0 * t * (1.0 - t)))
    m = 8
    for j in range(m):
        p = pts[int(j * n / m)]
        q = pts[int((j + 1) * n / m)]
        if j == 0:
            p = _toward(p, q, 30.0)
        if j == m - 1:
            q = _toward(q, p, 30.0)
        if W.hit(p, q) is not None:
            return "path crosses something solid"
    for j in range(n):
        world_rod(B, "wire", M["wire"], pts[j], pts[j + 1], 0.7)
        if 0 < j:
            x, y, z = pts[j]
            B.ell("bulb", M["bulb"], x, y, z - 5.0, 2.8, 2.8, 3.8)
            B.cyl("bulb_socket", M["black"], x, y, z - 2.0, z, 1.1)
            count("bulbs")
    count("strands")
    return None


def _toward(p, q, d):
    dx, dy, dz = q[0] - p[0], q[1] - p[1], q[2] - p[2]
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    t = min(d / max(ln, 1.0), 0.5)
    return p[0] + dx * t, p[1] + dy * t, p[2] + dz * t


# ------------------------------------------------------------------ 1. lit water edges
def edge_strips(clear, W, B, M):
    made = skipped = 0
    dth = 2.0
    for side in (1.0, -1.0):
        off = side * STRIP_OFF
        th = 0.0
        while th < 360.0:
            t1 = min(th + dth, 360.0)
            p0 = rp(th, off)
            pm = rp((th + t1) / 2.0, off)
            p1 = rp(t1, off)
            zs = []
            ok = True
            for (x, y) in (p0, pm, p1):
                h = W.down(x, y, WALK_TOP + 120.0, WALK_TOP - 120.0)
                if h is None or not (WALK_TOP - 6.0 <= h[0] <= WALK_TOP + 8.0):
                    ok = False
                    break
                zs.append(h[0])
            if not ok or max(zs) - min(zs) > 4.0:
                skip("water-edge strip: walkway not traced level under it")
                skipped += 1
                th = t1
                continue
            xs = (min(p0[0], p1[0], pm[0]), max(p0[0], p1[0], pm[0]))
            ys = (min(p0[1], p1[1], pm[1]), max(p0[1], p1[1], pm[1]))
            ztop = max(zs)
            # the check box covers the whole profile (rails reach 4.3 cm off the chord line), not just the chord
            bad = blockers(clear, (xs[0] - 6.0, xs[1] + 6.0, ys[0] - 6.0, ys[1] + 6.0, ztop, ztop + 3.0), 3.0)
            if bad:
                skip(f"water-edge strip: {bad[0]} in the way")
                skipped += 1
                th = t1
                continue
            chord = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
            yaw = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
            # A recessed LED profile, not a glowing slab on the paving: dark metal channel rails butting the
            # paving edge to edge, the warm diffuser between them 0.5 cm below the rail tops. 4 cm short of
            # the chord: neighbours butt without overlapping (no coplanar top faces).
            pr = math.radians(yaw)
            nx, ny = -math.sin(pr), math.cos(pr)          # unit vector across the run
            B.box("led_diff", M["led"], pm[0], pm[1], ztop + 0.7, chord - 4.0, 5.4, 2.6, yaw=yaw)
            for sgn in (-1.0, 1.0):
                B.box("strip_rail", M["bmetal"], pm[0] + sgn * 3.5 * nx, pm[1] + sgn * 3.5 * ny,
                      ztop + 0.75, chord - 4.0, 1.6, 3.5, yaw=yaw)
            made += 1
            th = t1
        log(f"water-edge strip ({'outer bank' if side > 0 else 'island'}): {made} segments so far")
    count("edge_strips", made)
    count("edge_strips_skipped", skipped)


def inlet_strips(clear, W, B, M):
    """The same strip along the inlet walls' coping, from the falls lip north to the bay, stopping short of
    the overlook and road bridges that bear on the coping."""
    made = 0
    for xs_ in (INLET_X[0] - 30.0, INLET_X[1] + 30.0):
        y = DP.FALLS_Y + 250.0
        while y < -9200.0:
            y1 = y + 400.0
            ym = (y + y1) / 2.0
            if (y < OV_Y + 550.0 and y1 > OV_Y - 550.0) or \
                    (y < ROAD_Y[1] + 250.0 and y1 > ROAD_Y[0] - 250.0):
                y = y1
                continue
            h = W.down(xs_, ym, COPING_Z + 150.0, COPING_Z - 120.0)
            if h is None or not (COPING_Z - 8.0 <= h[0] <= COPING_Z + 10.0):
                skip("inlet strip: coping not traced where the plan puts it")
                y = y1
                continue
            bad = blockers(clear, (xs_ - 6.0, xs_ + 6.0, y + 4.0, y1 - 4.0, h[0], h[0] + 3.0), 3.0)
            if bad:
                skip(f"inlet strip: {bad[0]} in the way")
                y = y1
                continue
            # The same recessed profile as the walkways: channel rails with the diffuser 0.5 cm below them
            B.box("led_diff", M["led"], xs_, ym, h[0] + 0.7, 5.4, 392.0, 2.6)
            for sgn in (-1.0, 1.0):
                B.box("strip_rail", M["bmetal"], xs_ + sgn * 3.5, ym, h[0] + 0.75, 1.6, 392.0, 3.5)
            made += 1
            y = y1
    count("inlet_strips", made)
    log(f"inlet coping strips: {made} segments")


# ------------------------------------------------------------------ 2. festoon poles, walkway swags, patio swags
def festoon_poles(clear, W, B, M):
    """Poles at the water's edge of both walkways; returns the built poles per side for the swags."""
    poles = {}
    for side in (1.0, -1.0):
        off = side * POLE_OFF
        built = []
        th = 0.0
        while th < 360.0:
            step = deg_for(th, off, POLE_PITCH)
            if 360.0 - th < step * 0.55:      # the closing gap back to the first pole is too short for another
                break
            t = th % 360.0
            if near_bridge(t, side, off, 700.0) or (side > 0 and abs(angdiff(t, 90.0)) * cm_per_deg(t, off) < 1200.0):
                skip("festoon pole: too close to a bridge or the falls")
                th += step
                continue
            x, y = rp(t, off)
            f0 = Frame(B, x, y, WALK_TOP, nyaw(t, off))
            zg = flat_ground(W, f0, ((0, 0), (18, 18), (18, -18), (-18, 18), (-18, -18)),
                             WALK_TOP - 8.0, WALK_TOP + 14.0, 3.0)
            if zg is None:
                skip("festoon pole: walkway not traced level under it")
                th += step
                continue
            f = Frame(B, x, y, zg, nyaw(t, off))
            why = spot_ok(clear, W, f, -18.0, 18.0, -18.0, 18.0, 0.0, POLE_H + 8.0, margin=6.0)
            if why:
                skip(f"festoon pole: {why}")
                th += step
                continue
            take(f, -18.0, 18.0, -18.0, 18.0, 0.0, POLE_H + 8.0)
            g = f.sub(0.0, 0.0)
            g.cyl("pole_base", M["granite"], 0.0, 0.0, 0.0, 3.0, 14.0)
            # anchor bolts standing on the base plate, clear of the pole sleeve
            for k in range(4):
                ba = math.radians(45.0 + k * 90.0)
                g.cyl("base_bolt", M["steel"], 10.0 * math.cos(ba), 10.0 * math.sin(ba), 3.0, 4.6, 1.0)
            g.cyl("festoon_pole", M["bmetal"], 0.0, 0.0, 3.0, 12.0, 7.0)
            g.cyl("festoon_pole", M["bmetal"], 0.0, 0.0, 12.0, POLE_ATTACH + 4.0, 3.2)
            g.cyl("pole_collar", M["steel"], 0.0, 0.0, POLE_ATTACH - 4.0, POLE_ATTACH + 4.0, 4.4)
            # opal glass globe over a warm filament core: lit glass, not a solid emissive ball
            g.ell("globe_glass", M["globe_glass"], 0.0, 0.0, POLE_H, 6.5, 6.5, 6.5)
            g.ell("bulb_core", M["bulb"], 0.0, 0.0, POLE_H, 3.2, 3.2, 3.2)
            g.cyl("pole_cap", M["bmetal"], 0.0, 0.0, POLE_H + 5.0, POLE_H + 9.0, 3.0)
            built.append((x, y, zg))
            if len(built) % 2 == 1:      # a real light at every second standing pole; the rest are emissive
                point_light(f"festoon_{'o' if side > 0 else 'i'}{len(built)}", x, y, zg + POLE_H, 55.0, 1000.0)
            count("festoon_poles")
            th += step
        poles[side] = built
        log(f"festoon poles ({'outer bank' if side > 0 else 'island'}): {len(built)} standing")
    return poles


def walkway_swags(W, B, M, poles):
    """Pole-to-pole swags along each walkway (the closing span included when it is one pitch long)."""
    made = 0
    for side, built in poles.items():
        pairs = [(built[i], built[i + 1]) for i in range(len(built) - 1)]
        if len(built) > 2:
            pairs.append((built[-1], built[0]))
        for (ax, ay, az), (bx, by, bz) in pairs:
            span = math.hypot(bx - ax, by - ay)
            if span > 1700.0:
                skip("walkway swag: gap too long (a pole is missing, or a bridge gap) - run broken on purpose")
                continue
            why = strand(W, B, M, (ax, ay, az + POLE_ATTACH), (bx, by, bz + POLE_ATTACH),
                         min(az, bz) + 250.0)
            if why:
                skip(f"walkway swag: {why}")
            else:
                made += 1
    log(f"walkway swags: {made}")
    return made


def patio_swags(clear, W, B, M, poles):
    """One swag from each pole top back to the shopfront face behind it, only where a trace finds job 56's /
    57's own front at swag height: a canopy over that front's patio. The bracket plate sits on the traced
    face; the strand path is probe-traced, so awnings and pergolas reject theirs."""
    made = 0
    for side in (1.0, -1.0):
        owner = "rwl_" if side > 0 else "rwi_"
        for (x, y, zg) in poles.get(side, []):
            # recover this pole's theta from its offset ring point (the poles were placed on it)
            th = math.degrees(math.atan2((y - DP.LOOP_C[1]) / (DP.ring(side * POLE_OFF)[1]),
                                         (x - DP.LOOP_C[0]) / (DP.ring(side * POLE_OFF)[0]))) % 360.0
            pa = rp(th, side * POLE_OFF)
            pb = rp(th, side * (W_OFF + 320.0))
            z = zg + RADIAL_Z
            h = W.hit((pa[0], pa[1], z), (pb[0], pb[1], z))
            if h is None:
                continue
            d = math.hypot(h[0] - pa[0], h[1] - pa[1])
            if not (350.0 <= d <= 720.0) or not h[3].startswith(owner):
                continue
            ux, uy = (pb[0] - pa[0]) / max(math.hypot(pb[0] - pa[0], pb[1] - pa[1]), 1.0), \
                     (pb[1] - pa[1]) / max(math.hypot(pb[0] - pa[0], pb[1] - pa[1]), 1.0)
            eye = (h[0] - ux * 12.0, h[1] - uy * 12.0, z)
            top = (x, y, zg + POLE_ATTACH)
            why = strand(W, B, M, top, eye, zg + 255.0, sag_frac=0.07)
            if why:
                skip(f"patio swag: {why}")
                continue
            yaw = math.degrees(math.atan2(y - h[1], x - h[0]))     # frame +x from the face back toward the pole
            fr = Frame(B, h[0], h[1], z, yaw)
            fr.box("swag_bracket", M["bmetal"], 1.0, 0.0, 0.0, 3.0, 12.0, 16.0)
            fr.rod("swag_bracket", M["bmetal"], (2.0, 0.0, 0.0), (12.0, 0.0, 0.0), 1.8)
            fr.cyl("swag_bracket", M["bmetal"], 12.0, 0.0, -3.0, 3.0, 1.6)
            take(fr, -2.0, 14.0, -7.0, 7.0, -9.0, 9.0)
            made += 1
            count("patio_swags")
    log(f"patio swags to shopfronts: {made}")
    return made


# ------------------------------------------------------------------ 3. facade lanterns (warm glow on the glass)
def facade_lanterns(clear, W, B, M):
    made = 0
    for side, plots, owner in ((1.0, DP.OUTER_PLOTS, "rwl_"), (-1.0, DP.ISLAND_PLOTS, "rwi_")):
        o = side * W_OFF
        n_side = 0
        for (a0, a1) in plots:
            th = a0 + deg_for(a0, o, 220.0)
            while th <= a1 - deg_for(a1, o, 220.0):
                t = th % 360.0
                f = wall_frame(B, t, side, 6.0, WALK_TOP)     # origin 6 cm off the wall line, +x toward the wall
                fh = face_hit(W, f, 0.0, LANTERN_Z, 200.0)
                if fh is None or not fh[1].startswith(owner) or fh[0] > 130.0:
                    skip("facade lantern: no front of job 56 / 57 traced at lantern height")
                    th += deg_for(th, o, LANTERN_PITCH)
                    continue
                dface = fh[0]
                lx = dface - 13.0                              # lantern centre, 13 cm off the traced face
                why = spot_ok(clear, W, f, lx - 11.0, dface + 2.0, -13.0, 13.0,
                              LANTERN_Z - 18.0, LANTERN_Z + 22.0, margin=4.0)
                if why:
                    skip(f"facade lantern: {why}")
                    th += deg_for(th, o, LANTERN_PITCH)
                    continue
                take(f, lx - 11.0, dface + 2.0, -13.0, 13.0, LANTERN_Z - 18.0, LANTERN_Z + 22.0)
                # backplate on the face, arm out, framed lantern: clear warm glass between the corner posts
                # (butting the caps, clear of the posts), a filament core inside, steel finial on the cap
                f.box("lantern_plate", M["bmetal"], dface - 1.0, 0.0, LANTERN_Z, 3.0, 10.0, 26.0)
                f.rod("lantern_arm", M["bmetal"], (dface - 2.0, 0.0, LANTERN_Z + 12.0), (lx, 0.0, LANTERN_Z + 12.0), 1.8)
                f.box("lant_glass", M["lant_glass"], lx, 0.0, LANTERN_Z, 9.0, 9.0, 20.0)
                f.ell("bulb_core", M["bulb"], lx, 0.0, LANTERN_Z, 2.4, 2.4, 4.5)
                f.box("lantern_cap", M["bmetal"], lx, 0.0, LANTERN_Z + 11.5, 15.0, 15.0, 3.0)
                f.box("lantern_cap", M["bmetal"], lx, 0.0, LANTERN_Z - 11.5, 13.0, 13.0, 3.0)
                f.cyl("lantern_finial", M["steel"], lx, 0.0, LANTERN_Z + 13.0, LANTERN_Z + 17.0, 1.2)
                f.ell("lantern_finial", M["steel"], lx, 0.0, LANTERN_Z + 18.6, 1.6, 1.6, 1.6)
                for sx in (-5.5, 5.5):
                    for sy in (-5.5, 5.5):
                        f.box("lantern_post", M["bmetal"], lx + sx, 0.0 + sy, LANTERN_Z, 1.6, 1.6, 20.0)
                made += 1
                n_side += 1
                if made % 3 == 0:      # a real light at every third lantern; the rest are emissive
                    px, py = f.w(lx - 18.0, 0.0)
                    point_light(f"facade_{made}", px, py, WALK_TOP + LANTERN_Z, 50.0, 900.0)
                count("facade_lanterns")
                th += deg_for(th, o, LANTERN_PITCH)
        log(f"facade lanterns ({'outer bank' if side > 0 else 'island'} fronts): {n_side}")
    return made


# ------------------------------------------------------------------ 4. island plaza swags between job 57's lanterns
def plaza_swags(clear, W, B, M):
    """Swags between the promenade lanterns job 57 put round the island plaza (two per 45-degree sector).
    A lantern counts only where its head is traced (job 57's piece at head height) over street-level paving;
    spans with a missing lantern are left open."""
    pts = []
    for k in range(8):
        for frac in (1.0 / 3.0, 2.0 / 3.0):
            th = 45.0 * k + 45.0 * frac
            x, y = rp(th, PLAZA_LANTERN_OFF)
            h = W.down(x, y, G + 250.0, G - 120.0)
            if h is None or not (G - 15.0 <= h[0] <= G + 25.0):
                pts.append(None)
                continue
            up = W.hit((x, y, G + 380.0), (x, y, G + 505.0))
            if up is None or not up[3].startswith("rwi_"):
                pts.append(None)
                continue
            pts.append((x, y, h[0] + 445.0))
    made = 0
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        if a is None or b is None:
            continue
        why = strand(W, B, M, a, b, G + 300.0, sag_frac=0.055)
        if why:
            skip(f"plaza swag: {why}")
        else:
            made += 1
            count("plaza_swags")
    log(f"island plaza swags: {made} ({sum(1 for p in pts if p is not None)} of {len(pts)} lantern heads traced)")
    return made


# ------------------------------------------------------------------ 5. the falls overlook viewing bay
def falls_lanterns(clear, W, B, M):
    """Two lantern posts inset from the glass of the overlook bridge's viewing bay, a swag between them over
    the falls view, and a real point light at each head. The deck top and the posts' footing are traced."""
    bx0, bx1 = (INLET_X[0] + INLET_X[1]) / 2.0 - 400.0, (INLET_X[0] + INLET_X[1]) / 2.0 + 400.0
    posts = []
    for i, (x, y) in enumerate(((bx0 + 80.0, OV_Y - 530.0), (bx1 - 80.0, OV_Y - 530.0))):
        h = W.down(x, y, OV_TOP + 150.0, OV_TOP - 120.0)
        if h is None or not (OV_TOP - 6.0 <= h[0] <= OV_TOP + 6.0):
            skip("falls lantern post: overlook deck not traced where the plan puts it")
            continue
        f = Frame(B, x, y, h[0], 0.0)
        why = spot_ok(clear, W, f, -20.0, 20.0, -20.0, 20.0, 0.0, 295.0, margin=5.0)
        if why:
            skip(f"falls lantern post: {why}")
            continue
        take(f, -20.0, 20.0, -20.0, 20.0, 0.0, 295.0)
        f.cyl("falls_plinth", M["granite"], 0.0, 0.0, 0.0, 8.0, 16.0)
        # anchor bolts standing on the plinth, clear of the post
        for k in range(4):
            ba = math.radians(45.0 + k * 90.0)
            f.cyl("base_bolt", M["steel"], 12.0 * math.cos(ba), 12.0 * math.sin(ba), 8.0, 9.6, 1.0)
        # the post runs into the globe as a socket (it used to stop 3 cm under it: a floating head)
        f.cyl("falls_post", M["bmetal"], 0.0, 0.0, 8.0, 266.0, 3.4)
        f.cyl("falls_collar", M["steel"], 0.0, 0.0, 252.0, 260.0, 4.6)
        f.ell("globe_glass", M["globe_glass"], 0.0, 0.0, 274.0, 9.0, 9.0, 9.0)
        f.ell("bulb_core", M["bulb"], 0.0, 0.0, 274.0, 4.5, 4.5, 4.5)
        f.cyl("falls_cap", M["bmetal"], 0.0, 0.0, 281.0, 286.0, 4.0)
        posts.append((x, y, h[0]))
        point_light(f"falls_post_{i}", x, y, h[0] + 274.0, 110.0, 1600.0)
        count("falls_posts")
    if len(posts) == 2:
        (ax, ay, az), (bx, by, bz) = posts
        why = strand(W, B, M, (ax, ay, az + 258.0), (bx, by, bz + 258.0), min(az, bz) + 210.0, sag_frac=0.07)
        if why:
            skip(f"falls swag: {why}")
        else:
            log("falls swag: strung between the viewing-bay posts, framing the falls")
    elif posts:
        log("falls swag: left out (only one post standing)")
    return len(posts)


# ------------------------------------------------------------------ run
def run():
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")
    others = {}
    for a in ea.get_all_level_actors():
        lb = a.get_actor_label()
        for p in RW_OTHERS + ("cl232x_", "cl233x_"):
            if lb.startswith(p):
                others[p] = others.get(p, 0) + 1
    log("the River Walk jobs in the level: " + (", ".join(f"{p}* {n}" for p, n in sorted(others.items())) or "none"))
    for p, job in (("rwb_", "55 rw_banks"), ("rwl_", "56 rw_lounges"), ("rwi_", "57 rw_island")):
        if p not in others:
            log(f"note: nothing of job {job} in the level yet; its part of the River Walk gets nothing from this run")
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    W = World(clear)
    M = build_materials()
    B = Batch()
    state = {}

    def do_poles():
        state["poles"] = festoon_poles(clear, W, B, M)

    for name, fn in (("falls lanterns", lambda: falls_lanterns(clear, W, B, M)),
                     ("facade lanterns", lambda: facade_lanterns(clear, W, B, M)),
                     ("festoon poles", do_poles),
                     ("walkway swags", lambda: walkway_swags(W, B, M, state.get("poles", {}))),
                     ("patio swags", lambda: patio_swags(clear, W, B, M, state.get("poles", {}))),
                     ("plaza swags", lambda: plaza_swags(clear, W, B, M)),
                     ("water-edge strips", lambda: edge_strips(clear, W, B, M)),
                     ("inlet strips", lambda: inlet_strips(clear, W, B, M))):
        try:
            fn()
        except Exception as e:  # noqa: BLE001
            log(f"FAILED on the {name}: {e}\n{traceback.format_exc()[-1500:]}")
    B.flush()
    log(f"real lights: {LIGHTS['point']} point lights (budget {MAX_LIGHTS}), no shadows; {W.n} traces")
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(placed.items())))
    if SKIPS:
        log("left out (and why): " + "; ".join(f"{k} x{v}" for k, v in sorted(SKIPS.items(), key=lambda kv: -kv[1])))


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
unreal.log("NIGHT_RIVERWALK " + " | ".join(L)[-1500:])
