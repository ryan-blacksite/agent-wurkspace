"""par_champagne_bars_skyline_v2: champagne bars on downtown tower roofs (job 1069).

SWARM.md job 1069, word for word:
"Champagne bars (requeued): high-rise glass bars with gold accents, velvet seating and skyline views"

What it builds and where (label prefix pcbs2x_, folder City/Paradise/ChampagneBarsSkyline2,
materials in /Game/City/Paradise/ChampagneBarsSkyline2, made fresh in this job's own folder):
- Up to three high-rise champagne bars, each seated wholly on the traced flat roof of an existing tall
  downtown tower (tallest first, one per tower, at least 50 m between bar centres). No tower is built,
  moved or edited, and Ryan's tower is never touched (it is outside the downtown scan area and a
  protected area to city_clear anyway).
- Each bar is an 18 m x 12.5 m stone deck with a gold-trimmed border and a glass balustrade (gold top
  rail, west arrival gate), carrying a floor-to-ceiling glass pavilion: stone sill, gold mullions and
  head beam, warm cove strips inside, and a flat stone roof slab on a gold fascia band with a small
  plant cabinet. Sliding-door gaps west (arrival) and east (onto the open terrace).
- Inside, the champagne bar itself runs along the north wall: a dark counter with gold fluting, a
  marble top and a gold footrail, a stocked back-bar with three lit shelves and gold trim, four velvet
  bar stools, gold-stemmed globe pendants, ice buckets with bottles, a row of coupes on the counter and
  a lit invented-name sign over the back-bar. The seating is velvet: a burgundy velvet sofa with gilt
  legs facing the skyline over a coffee table, two emerald velvet armchairs facing it, side tables, and
  a round marble table carrying a three-tier champagne coupe tower with two velvet chairs. On the east
  terrace, outside the glass: a stone bench facing the view, two velvet daybeds and long planters.
  Invented names only, no people, no real brands, no browns on furniture (soil is black, cushions are
  cream, bottles are green, gold and clear).
- Roofs are found the city_rooftops.py way (as par_sky_observatories.py and par_sky_lounges.py do it):
  a downward complex-trace lattice over the downtown grid past HLOD stand-ins and hidden actors,
  keeping flat points at least 60 m over street datum G on a generated tower (towx_) or on a real
  building's own "_rooftop" slab (hqk_/bldk_/entx_). A roof plane another job already dressed
  (rtopx_, hrtx_, amdtx_, pskx_, wsbx_, prcx_, prgx_, nl332x_, obsx_, psgdx_, prhtx_, phpx_, pinfx_,
  hstx_, pdjx_, nl334x_, pgsbx_, pobx_, psobx_, pcbsx_) is skipped whole and logged. A spot must also
  pass city_clear.Clearance over the deck footprint with a 3 m margin and a dense trace grid over the
  deck landing on the one host roof at the one height; the validated box is then claimed. Heights
  come from traces, never a guess.

Safety: additions only. Materials are built first (a failure stops the run before anything is
touched), then the only actors destroyed are this job's own pcbs2x_* actors at the start (idempotent
re-run). Every piece is an engine shape instanced by part and material (one ISM actor per part), own
materials only. Nothing existing is moved, hidden, re-materialed or deleted; no level or asset is
saved. Point lights cast no shadows.

Units are centimetres, z up. Run in the live editor (PC session only):
    py "Scripts/par_champagne_bars_skyline_v2.py"
Log: par_champagne_bars_skyline_v2.txt next to this script.
Model: Muse Ember 1.1 Free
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
import city_plan as CP  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "pcbs2x_"
FOLDER = "City/Paradise/ChampagneBarsSkyline2"
ASSETS = "/Game/City/Paradise/ChampagneBarsSkyline2"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

G = CP.G

# ------------------------------------------------------------------ roof finding (city_rooftops.py's method)
STEP = 800.0               # downtown scan lattice (8 m)
ROOF_MIN = 6000.0          # at least 60 m over street datum G (tall towers, not podiums)
FLAT_TOL = 60.0            # neighbours count as the same roof within this (cm)
FLAT_R = 320.0             # neighbour sampling radius
FLAT_NEED = 6              # of the 8 neighbours
MARGIN = 300.0             # keep 3 m clear of rooftop plant, parapets, cores and crowns
CHECK_H = 500.0            # clearance height over the roof slab (pavilion roof plant tops out near +430)
DECK_TOP = 13.0            # paver tops over the roof slab (sub-slab stands 1 cm proud of it)
MAX_BARS = 3               # up to three champagne bars
MIN_SEP = 5000.0           # bar centres at least 50 m apart
MAX_LIGHTS = 9             # three per bar, three bars

DECK_W = 1800.0            # deck along x (west arrival to east terrace)
DECK_D = 1250.0            # deck along y
# glass pavilion rectangle (local to the deck centre, z over the paver tops)
PX0, PX1 = -800.0, 350.0
PY0, PY1 = -520.0, 520.0
GLASS_TOP = 300.0
HEAD_TOP = 325.0
ROOF_TOP = 352.0

TOWER_PREFIXES = ("towx_", "hqk_", "bldk_", "entx_")
# jobs that already dress downtown roofs: a roof plane carrying any of their pieces is skipped whole
DRESSED_PREFIXES = ("rtopx_", "hrtx_", "amdtx_", "pskx_", "wsbx_", "prcx_", "prgx_", "nl332x_", "obsx_",
                    "psgdx_", "prhtx_", "phpx_", "pinfx_", "hstx_", "pdjx_", "nl334x_", "pgsbx_", "pobx_",
                    "psobx_", "pcbsx_")

NAMES = ("AURELIA CHAMPAGNE BAR", "VELOUR CIEL", "ORO SKY BAR")

L = []
COUNT = {}
LIGHTS = [0]
M = {}


def log(msg):
    L.append(str(msg))
    print(str(msg))


def count(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


# ------------------------------------------------------------------ own materials (this job's folder only)
def _mat_asset(name):
    path = f"{ASSETS}/{name}"
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        m = unreal.load_asset(path)
        if m is not None:
            return m, True
    m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log(f"  note: {name}: used_with_instanced_static_meshes not set ({e})")
    return m, False


def make_mat(name, rgb, rough=0.5, metal=0.0, emit=None):
    """Flat PBR material. An existing one from an earlier run is reused as it stands."""
    m, existed = _mat_asset(name)
    if existed:
        return m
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


def make_glass(name, rgb, lo, hi, rough=0.03):
    """Two-sided translucent glass, Fresnel-weighted opacity (the house recipe)."""
    m, existed = _mat_asset(name)
    if existed:
        return m
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property("two_sided", True)
    for prop, val in (("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING),
                      ("screen_space_reflections", False), ("allow_front_layer_translucency", False)):
        try:
            m.set_editor_property(prop, val)
        except Exception as e:  # noqa: BLE001
            log(f"  note: {name}: {prop} not set ({e})")
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -700, 0)
    c.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    fr = mel.create_material_expression(m, unreal.MaterialExpressionFresnel, -700, 300)
    fr.set_editor_property("exponent", 3.0)
    a = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 450)
    a.set_editor_property("r", float(lo))
    b = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 520)
    b.set_editor_property("r", float(hi))
    lerp = mel.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -450, 400)
    mel.connect_material_expressions(a, "", lerp, "A")
    mel.connect_material_expressions(b, "", lerp, "B")
    mel.connect_material_expressions(fr, "", lerp, "Alpha")
    mel.connect_material_property(lerp, "", MP.MP_OPACITY)
    for val, prop, y in ((rough, MP.MP_ROUGHNESS, 200), (0.0, MP.MP_METALLIC, 300), (0.9, MP.MP_SPECULAR, 100)):
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -450, y)
        k.set_editor_property("r", float(val))
        mel.connect_material_property(k, "", prop)
    mel.recompile_material(m)
    return m


def build_materials():
    specs = {
        "deck": ("M_Pcbs2x_DeckStone", (0.62, 0.61, 0.58), 0.62, 0.0, None),
        "deck_dark": ("M_Pcbs2x_DeckDark", (0.08, 0.08, 0.09), 0.55, 0.15, None),
        "stone": ("M_Pcbs2x_WhiteStone", (0.80, 0.80, 0.78), 0.35, 0.0, None),
        "marble": ("M_Pcbs2x_WhiteMarble", (0.84, 0.83, 0.81), 0.22, 0.0, None),
        "gold": ("M_Pcbs2x_BrushedGold", (0.83, 0.62, 0.25), 0.28, 1.0, None),
        "gold_dark": ("M_Pcbs2x_OldGold", (0.55, 0.40, 0.16), 0.38, 1.0, None),
        "steel": ("M_Pcbs2x_Steel", (0.56, 0.56, 0.58), 0.32, 1.0, None),
        "black": ("M_Pcbs2x_BlackMetal", (0.035, 0.035, 0.040), 0.40, 0.85, None),
        "plant": ("M_Pcbs2x_PlantGrey", (0.58, 0.59, 0.60), 0.50, 0.30, None),
        "velvet_red": ("M_Pcbs2x_VelvetBurgundy", (0.36, 0.05, 0.13), 0.95, 0.0, None),
        "velvet_green": ("M_Pcbs2x_VelvetEmerald", (0.02, 0.28, 0.20), 0.95, 0.0, None),
        "fabric": ("M_Pcbs2x_CreamFabric", (0.80, 0.77, 0.71), 0.92, 0.0, None),
        "rug": ("M_Pcbs2x_RugPlum", (0.16, 0.07, 0.14), 0.95, 0.0, None),
        "soil": ("M_Pcbs2x_BlackStone", (0.030, 0.030, 0.030), 0.95, 0.0, None),
        "leaf": ("M_Pcbs2x_LeafA", (0.08, 0.28, 0.10), 0.80, 0.0, None),
        "leaf2": ("M_Pcbs2x_LeafB", (0.12, 0.36, 0.13), 0.80, 0.0, None),
        "glow": ("M_Pcbs2x_GlowWarm", (1.00, 0.62, 0.30), 0.40, 0.0, 3.2),
        "glow_white": ("M_Pcbs2x_GlowWhite", (0.95, 0.92, 0.85), 0.40, 0.0, 2.0),
        "bottle_green": ("M_Pcbs2x_BottleGreen", (0.05, 0.20, 0.08), 0.15, 0.0, 0.3),
        "bottle_clear": ("M_Pcbs2x_BottleClear", (0.55, 0.60, 0.60), 0.10, 0.0, 0.2),
        "coupe": ("M_Pcbs2x_CoupePour", (0.92, 0.85, 0.62), 0.15, 0.0, 0.35),
    }
    for key, (name, rgb, rough, metal, emit) in specs.items():
        M[key] = make_mat(name, rgb, rough, metal, emit)
    M["glass"] = make_glass("M_Pcbs2x_Glass", (0.55, 0.65, 0.65), 0.10, 0.72)
    log(f"materials: {len(M)} in {ASSETS} (this job's own)")
    return M


# ------------------------------------------------------------------ instancing (one ISM actor per part/material)
_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    sm = unreal.load_asset(mesh)
    if sm is None:
        raise RuntimeError(f"mesh for {label} did not load: {mesh}")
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
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM
    for m_ in comp.get_materials():
        if m_ is not None:
            base = m_.get_base_material()
            if base is not None and base.get_path_name() not in _flagged:
                _flagged.add(base.get_path_name())
                try:
                    mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                except Exception as e:  # noqa: BLE001
                    log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW_MATS = ("glass", "glow", "coupe")


class Batch:
    """Queues instances by (part label, mesh, material key); flush makes one ISM actor per queue."""

    def __init__(self):
        self.q = {}
        self.warned = 0

    def _put(self, label, mesh, mk, t):
        if mk not in M:
            raise KeyError(f"material key {mk!r} is not loaded")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def _shadow(self, mk):
        return not any(s in mk for s in NO_SHADOW_MATS)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(abs(sx), abs(sy), abs(sz)) < 0.4:
            if self.warned < 20:
                log(f"WARNING: degenerate box {label} at ({x:.0f},{y:.0f},{z:.0f}) {sx:.1f}x{sy:.1f}x{sz:.1f}, skipped")
            self.warned += 1
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, z0, z1, r):
        h = abs(z1 - z0)
        if h < 0.4 or r < 0.4:
            return
        self._put(label, CYL, mk, xform(x, y, (z0 + z1) / 2.0, 0.0, 0.0, 0.0, r / 50.0, r / 50.0, h / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.4:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def bar(self, label, mk, p0, p1, w):
        """A straight square-section bar from p0 to p1 (rails, footrails, legs)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.5 or w < 0.4:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
        self.box(label, mk, (p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0,
                 ln, w, w, yaw=yaw, pitch=pitch)

    def flush(self):
        for (label, mesh, mk) in sorted(self.q):
            ism_actor(label, mesh, M[mk], self.q[(label, mesh, mk)], shadow=self._shadow(mk))
        n = sum(len(ts) for ts in self.q.values())
        k = len(self.q)
        self.q = {}
        log(f"instanced {n} pieces in {k} ISM actors")
        count("instances", n)
        count("ism_actors", k)
        return n


class Frame:
    """A local frame on a deck: centre at (ox, oy), z up from the paver tops (oz). Axis-aligned."""

    def __init__(self, b, ox, oy, oz):
        self.b, self.ox, self.oy, self.oz = b, ox, oy, oz

    def box(self, key, mat, lx, ly, lz, sx, sy, sz):
        self.b.box(key, mat, self.ox + lx, self.oy + ly, self.oz + lz, sx, sy, sz)

    def slab(self, key, mat, lx0, lx1, ly0, ly1, lz0, lz1):
        self.box(key, mat, (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0, (lz0 + lz1) / 2.0,
                 abs(lx1 - lx0), abs(ly1 - ly0), abs(lz1 - lz0))

    def cyl(self, key, mat, lx, ly, z0, z1, r):
        self.b.cyl(key, mat, self.ox + lx, self.oy + ly, self.oz + z0, self.oz + z1, r)

    def ell(self, key, mat, lx, ly, lz, rx, ry, rz, yaw=0.0):
        self.b.ell(key, mat, self.ox + lx, self.oy + ly, self.oz + lz, rx, ry, rz, yaw)

    def bar(self, key, mat, p0, p1, w):
        self.b.bar(key, mat, (self.ox + p0[0], self.oy + p0[1], self.oz + p0[2]),
                   (self.ox + p1[0], self.oy + p1[1], self.oz + p1[2]), w)


# ------------------------------------------------------------------ lights and text
def point_light(label, x, y, z, cd, radius, temp=2700.0):
    if LIGHTS[0] >= MAX_LIGHTS:
        log(f"  light budget used up: {label} skipped")
        return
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
        LIGHTS[0] += 1
        count("light")
    except Exception as e:  # noqa: BLE001
        log(f"light {label} not made: {e}")


def spawn_text(label, text, x, y, z, yaw, size):
    try:
        a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                      unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
        c = a.text_render
        try:
            c.set_editor_property("text", text)
        except Exception:  # noqa: BLE001
            c.set_text(text)
        c.set_editor_property("world_size", float(size))
        c.set_editor_property("text_render_color", unreal.Color(r=255, g=222, b=178, a=255))
        try:
            c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
            c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
        except Exception as e:  # noqa: BLE001
            log(f"  text alignment not set for {label}: {e}")
        try:
            c.set_editor_property("cast_shadow", False)
        except Exception:  # noqa: BLE001
            pass
        a.set_actor_label(P + label)
        a.set_folder_path(FOLDER + "/Text")
        count("sign_text")
    except Exception as e:  # noqa: BLE001
        log(f"text {label} not made: {e}")


# ------------------------------------------------------------------ roof finding (city_rooftops.py's method)
_IGN = []


def hidden_actors():
    out = []
    for a in ea.get_all_level_actors():
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            out.append(a)
    return out


def roof_at(clear, x, y):
    """(top z, label hit) under x, y: downward complex trace past HLOD stand-ins and hidden actors."""
    ignore = list(_IGN)
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(clear.world, unreal.Vector(x, y, 60000.0),
                                                   unreal.Vector(x, y, -20000.0),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                                   True, ignore, unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None, ""
        t = h.to_tuple()
        if not t[0]:
            return None, ""
        actor = t[9] if len(t) > 9 and isinstance(t[9], unreal.Actor) else next(
            (v for v in t if isinstance(v, unreal.Actor)), None)
        if actor is not None and ("HLOD" in actor.get_actor_label()
                                  or "HLOD" in actor.get_class().get_name()):
            ignore.append(actor)
            continue
        return t[5].z, (actor.get_actor_label() if actor is not None else "")
    return None, ""


def is_roof(label):
    if label.startswith(TOWER_PREFIXES[0]):
        return True
    return label.startswith(TOWER_PREFIXES[1:]) and "rooftop" in label


def same_host(label, host):
    """Whether a trace hit belongs to the candidate's host roof."""
    if host.startswith("towx_") or label.startswith("towx_"):
        return label.startswith("towx_") and host.startswith("towx_")
    return label == host


def scan(clear):
    x0, x1 = -55330.0, -7330.0
    y0, y1 = -37500.0, 25500.0
    cand = []
    nx = int((x1 - x0) / STEP)
    ny = int((y1 - y0) / STEP)
    for i in range(nx):
        x = x0 + (i + 0.5) * STEP
        for j in range(ny):
            y = y0 + (j + 0.5) * STEP
            z, who = roof_at(clear, x, y)
            if z is None or z < G + ROOF_MIN or not is_roof(who):
                continue
            good = 0
            for k in range(8):
                ang = math.radians(k * 45.0)
                zn = roof_at(clear, x + FLAT_R * math.cos(ang), y + FLAT_R * math.sin(ang))[0]
                if zn is not None and abs(zn - z) <= FLAT_TOL:
                    good += 1
            if good >= FLAT_NEED:
                cand.append((z, x, y, who))
    cand.sort(key=lambda c: (-c[0], c[1], c[2]))
    log(f"roof candidates: {len(cand)} flat points at least {ROOF_MIN / 100.0:.0f} m up on tower roofs")
    return cand


def dressed_boxes(clear):
    out = []
    for box, who in clear.boxes:
        if box is not None and who.startswith(DRESSED_PREFIXES):
            out.append((box, who))
    return out


def overlaps_dressed(dressed, x0, x1, y0, y1, z0, z1):
    for box, who in dressed:
        if (box[0] < x1 and x0 < box[1] and box[2] < y1 and y0 < box[3]
                and box[4] < z1 and z0 < box[5]):
            return who
    return None


# ------------------------------------------------------------------ furniture (local cm, base z = deck top unless noted)
def bottle(f, mat, lx, ly, lz):
    f.cyl("bottle", mat, lx, ly, lz, lz + 24.0, 3.4)
    f.cyl("bottle_neck", mat, lx, ly, lz + 24.0, lz + 33.0, 1.3)


def coupe(f, lx, ly, lz):
    """A champagne coupe: gold foot and stem, a wide shallow bowl with a pale pour."""
    f.cyl("coupe_foot", "gold", lx, ly, lz, lz + 1.2, 4.0)
    f.cyl("coupe_stem", "gold", lx, ly, lz + 1.2, lz + 7.0, 0.9)
    f.ell("coupe_bowl", "coupe", lx, ly, lz + 8.5, 6.0, 6.0, 2.6)


def ice_bucket(f, lx, ly, lz):
    """A gold ice bucket on the bar top with a bottle standing in it, foil showing."""
    f.cyl("bucket", "gold", lx, ly, lz, lz + 18.0, 11.0)
    f.cyl("bucket_rim", "gold_dark", lx, ly, lz + 18.0, lz + 20.0, 11.6)
    f.cyl("bucket_ice", "glow_white", lx, ly, lz + 20.0, lz + 21.0, 9.5)
    f.cyl("bucket_bottle", "bottle_green", lx, ly, lz + 12.0, lz + 44.0, 3.6)
    f.cyl("bucket_foil", "gold", lx, ly, lz + 36.0, lz + 46.0, 3.9)


def stool(f, lx, ly):
    """A velvet bar stool facing the bar (+y): gold base disc and stem, burgundy seat, back on the south."""
    f.cyl("stool_base", "gold_dark", lx, ly, 0.0, 5.0, 20.0)
    f.cyl("stool_stem", "gold", lx, ly, 5.0, 74.0, 3.0)
    f.cyl("stool_ring", "gold_dark", lx, ly, 28.0, 31.0, 15.0)
    f.cyl("stool_seat", "velvet_red", lx, ly, 74.0, 85.0, 22.0)
    f.box("stool_back", "velvet_red", lx, ly - 21.0, 97.0, 38.0, 6.0, 26.0)
    f.box("stool_backstay", "gold", lx, ly - 19.0, 86.0, 4.0, 4.0, 10.0)


def sofa_east(f, lx, ly, base=0.0):
    """Two-seat burgundy velvet sofa facing +x (east): gilt feet, cream seat cushions, emerald pillows."""
    for sx in (-34.0, 30.0):
        for sy in (-98.0, 98.0):
            f.box("sofa_foot", "gold", lx + sx, ly + sy, base + 6.0, 9.0, 9.0, 12.0)
    f.box("sofa_base", "velvet_red", lx - 2.0, ly, base + 30.0, 88.0, 222.0, 36.0)
    f.box("sofa_back", "velvet_red", lx - 38.0, ly, base + 76.0, 18.0, 222.0, 64.0)
    for s in (-1.0, 1.0):
        f.box("sofa_arm", "velvet_red", lx - 2.0, ly + s * 104.0, base + 46.0, 88.0, 16.0, 60.0)
        f.box("sofa_seat", "fabric", lx + 2.0, ly + s * 53.0, base + 53.0, 74.0, 96.0, 14.0)
        f.box("sofa_backcushion", "velvet_red", lx - 27.0, ly + s * 53.0, base + 79.0, 16.0, 82.0, 40.0)
        f.box("sofa_pillow", "velvet_green", lx - 14.0, ly + s * 76.0, base + 64.0, 22.0, 36.0, 36.0)


def armchair(f, lx, ly, face, mat="velvet_green", base=0.0):
    """A velvet lounge armchair: face +1 looks +x (back on the west), face -1 looks -x (back on the east)."""
    s = float(face)
    for sx in (-30.0, 24.0):
        for sy in (-38.0, 38.0):
            f.box("chair_foot", "gold", lx + sx, ly + sy, base + 6.0, 9.0, 9.0, 12.0)
    f.box("chair_base", mat, lx - 2.0 * s, ly, base + 28.0, 80.0, 92.0, 32.0)
    f.box("chair_back", mat, lx - 37.0 * s, ly, base + 72.0, 16.0, 92.0, 62.0)
    for sy in (-1.0, 1.0):
        f.box("chair_arm", mat, lx - 2.0 * s, ly + sy * 41.0, base + 42.0, 80.0, 14.0, 52.0)
    f.box("chair_seat", "fabric", lx, ly, base + 50.0, 66.0, 64.0, 13.0)
    f.box("chair_cushion", "velvet_red" if mat == "velvet_green" else "velvet_green",
          lx - 26.0 * s, ly, base + 74.0, 14.0, 58.0, 36.0)


def coffee_table(f, lx, ly, base=0.0):
    f.box("ctable_top", "marble", lx, ly, base + 41.0, 130.0, 64.0, 6.0)
    f.box("ctable_trim", "gold", lx, ly, base + 37.0, 134.0, 68.0, 3.0)
    for sx in (-52.0, 52.0):
        for sy in (-22.0, 22.0):
            f.box("ctable_leg", "gold_dark", lx + sx, ly + sy, base + 18.0, 5.0, 5.0, 36.0)


def side_table(f, lx, ly, base=0.0):
    f.cyl("stable_base", "gold_dark", lx, ly, base, base + 5.0, 18.0)
    f.cyl("stable_stem", "gold", lx, ly, base + 5.0, base + 52.0, 3.0)
    f.cyl("stable_top", "marble", lx, ly, base + 52.0, base + 57.0, 27.0)
    coupe(f, lx + 8.0, ly - 6.0, base + 57.0)


def planter(f, lx, ly, ln=240.0):
    """A long stone planter along x with gold coping and three shrubs."""
    f.slab("planter_body", "stone", lx - ln / 2, lx + ln / 2, ly - 30.0, ly + 30.0, 0.0, 52.0)
    f.slab("planter_cope", "gold_dark", lx - ln / 2 - 4.0, lx + ln / 2 + 4.0, ly - 34.0, ly + 34.0, 52.0, 57.0)
    f.slab("planter_soil", "soil", lx - ln / 2 + 5.0, lx + ln / 2 - 5.0, ly - 25.0, ly + 25.0, 54.0, 57.0)
    for i, dx in enumerate((-ln * 0.32, 0.0, ln * 0.32)):
        f.ell("planter_shrub", "leaf" if i % 2 else "leaf2", lx + dx, ly, 82.0, 32.0, 26.0, 34.0)
    count("planter")


def rail_run(f, p0, p1):
    """One straight balustrade run: gold-capped posts, glass panes and a gold top rail.
    The west side is built as two runs so the arrival gate stays open between them."""
    ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    n = max(1, int(round(ln / 145.0)))
    pts = [(p0[0] + (p1[0] - p0[0]) * i / n, p0[1] + (p1[1] - p0[1]) * i / n) for i in range(n + 1)]
    for (x, y) in pts:
        f.box("rail_post", "black", x, y, 56.0, 7.0, 7.0, 112.0)
    for a, bb in zip(pts[:-1], pts[1:]):
        mx, my = (a[0] + bb[0]) / 2.0, (a[1] + bb[1]) / 2.0
        if abs(bb[0] - a[0]) > abs(bb[1] - a[1]):   # runs along x
            seg = abs(bb[0] - a[0]) - 8.0
            if seg < 4.0:
                continue
            f.box("rail_glass", "glass", mx, my, 62.0, seg, 1.6, 88.0)
            f.bar("rail_top", "gold", (a[0], a[1], 108.0), (bb[0], bb[1], 108.0), 9.0)
        else:                                       # runs along y
            seg = abs(bb[1] - a[1]) - 8.0
            if seg < 4.0:
                continue
            f.box("rail_glass", "glass", mx, my, 62.0, 1.6, seg, 88.0)
            f.bar("rail_top", "gold", (a[0], a[1], 108.0), (bb[0], bb[1], 108.0), 9.0)


# ------------------------------------------------------------------ one champagne bar
def build_bar(b, idx, name, cx, cy, roof_z):
    f = Frame(b, cx, cy, roof_z + DECK_TOP)
    hw, hd = DECK_W / 2.0, DECK_D / 2.0

    # ---- deck: dark sub-slab, stone pavers with joints, gold border course 1 cm proud
    f.slab("deck_sub", "deck_dark", -hw, hw, -hd, hd, -DECK_TOP, -6.0)
    nx, ny = 16, 11
    pw, pd = DECK_W / nx, DECK_D / ny
    for i in range(nx):
        for j in range(ny):
            f.slab("deck_paver", "deck", -hw + i * pw + 1.5, -hw + (i + 1) * pw - 1.5,
                   -hd + j * pd + 1.5, -hd + (j + 1) * pd - 1.5, -6.0, 0.0)
    count("deck_paver", nx * ny)
    bw = 24.0
    f.slab("deck_border", "deck_dark", -hw, hw, -hd, -hd + bw, -6.0, 1.0)
    f.slab("deck_border", "deck_dark", -hw, hw, hd - bw, hd, -6.0, 1.0)
    f.slab("deck_border", "deck_dark", -hw, -hw + bw, -hd + bw, hd - bw, -6.0, 1.0)
    f.slab("deck_border", "deck_dark", hw - bw, hw, -hd + bw, hd - bw, -6.0, 1.0)
    f.slab("deck_goldline", "gold", -hw + bw + 2.0, hw - bw - 2.0, -hd + bw + 2.0, -hd + bw + 8.0, -6.0, 1.4)
    f.slab("deck_goldline", "gold", -hw + bw + 2.0, hw - bw - 2.0, hd - bw - 8.0, hd - bw - 2.0, -6.0, 1.4)
    f.slab("deck_goldline", "gold", hw - bw - 8.0, hw - bw - 2.0, -hd + bw + 2.0, hd - bw - 2.0, -6.0, 1.4)
    f.slab("deck_goldline", "gold", -hw + bw + 2.0, -hw + bw + 8.0, -hd + bw + 2.0, hd - bw - 2.0, -6.0, 1.4)

    # ---- glass balustrade round the deck edge, west gate aligned with the pavilion door
    ix, iy = hw - 55.0, hd - 55.0
    rail_run(f, (-ix, -iy), (-ix, -85.0))          # west, south of the arrival gate
    rail_run(f, (-ix, 85.0), (-ix, iy))            # west, north of the arrival gate
    f.box("rail_gatecap", "glow", -ix, -85.0, 118.0, 10.0, 10.0, 10.0)
    f.box("rail_gatecap", "glow", -ix, 85.0, 118.0, 10.0, 10.0, 10.0)
    rail_run(f, (-ix, iy), (ix, iy))
    rail_run(f, (ix, iy), (ix, -iy))
    rail_run(f, (ix, -iy), (-ix, -iy))
    count("balustrade_run", 5)

    # ---- glass pavilion: stone sill, gold mullions, head beam, warm cove, roof slab on a gold fascia
    def wall_h(y, x0, x1):
        f.slab("pav_sill", "stone", x0, x1, y - 7.0, y + 7.0, 0.0, 28.0)
        f.slab("pav_head", "gold_dark", x0, x1, y - 8.0, y + 8.0, GLASS_TOP, HEAD_TOP)
        n = max(1, int(round((x1 - x0) / 190.0)))
        for i in range(n + 1):
            px = x0 + (x1 - x0) * i / n
            f.box("pav_mullion", "gold", px, y, (28.0 + GLASS_TOP) / 2.0, 7.0, 10.0, GLASS_TOP - 28.0)
        for i in range(n):
            xa = x0 + (x1 - x0) * i / n + 5.0
            xb = x0 + (x1 - x0) * (i + 1) / n - 5.0
            if xb - xa > 4.0:
                f.slab("pav_glass", "glass", xa, xb, y - 0.8, y + 0.8, 28.0, GLASS_TOP)

    def wall_v(x, y0, y1):
        f.slab("pav_sill", "stone", x - 7.0, x + 7.0, y0, y1, 0.0, 28.0)
        f.slab("pav_head", "gold_dark", x - 8.0, x + 8.0, y0, y1, GLASS_TOP, HEAD_TOP)
        n = max(1, int(round((y1 - y0) / 190.0)))
        for i in range(n + 1):
            py = y0 + (y1 - y0) * i / n
            f.box("pav_mullion", "gold", x, py, (28.0 + GLASS_TOP) / 2.0, 10.0, 7.0, GLASS_TOP - 28.0)
        for i in range(n):
            ya = y0 + (y1 - y0) * i / n + 5.0
            yb = y0 + (y1 - y0) * (i + 1) / n - 5.0
            if yb - ya > 4.0:
                f.slab("pav_glass", "glass", x - 0.8, x + 0.8, ya, yb, 28.0, GLASS_TOP)

    def door_header_v(x, ya, yb):
        """Glass header pane and head channel continued over a door gap in a vertical wall."""
        f.slab("pav_header_glass", "glass", x - 0.8, x + 0.8, ya + 4.0, yb - 4.0, 232.0, GLASS_TOP)
        f.slab("pav_header_bar", "gold", x - 6.0, x + 6.0, ya, yb, 222.0, 234.0)
        f.slab("pav_head", "gold_dark", x - 8.0, x + 8.0, ya, yb, GLASS_TOP, HEAD_TOP)

    wall_h(PY1, PX0, PX1)                       # north wall (behind the bar)
    wall_h(PY0, PX0, PX1)                       # south wall
    wall_v(PX0, PY0, -55.0)                     # west wall, one arrival door gap centred y 0
    wall_v(PX0, 55.0, PY1)
    door_header_v(PX0, -55.0, 55.0)
    wall_v(PX1, PY0, -245.0)                    # east wall, two door gaps onto the terrace
    wall_v(PX1, -135.0, 135.0)
    wall_v(PX1, 245.0, PY1)
    door_header_v(PX1, -245.0, -135.0)
    door_header_v(PX1, 135.0, 245.0)
    for (gx, gy) in ((PX0, PY0), (PX0, PY1), (PX1, PY0), (PX1, PY1)):
        f.box("pav_cornerpost", "gold_dark", gx, gy, (28.0 + HEAD_TOP) / 2.0, 12.0, 12.0, HEAD_TOP - 28.0)
    # slid-aside door panels on tracks outside the fixed glass
    f.slab("door_panel", "glass", PX0 - 9.0, PX0 - 7.0, 55.0, 205.0, 30.0, 222.0)
    f.slab("door_panel", "glass", PX1 + 7.0, PX1 + 9.0, -245.0, -50.0, 30.0, 222.0)
    f.slab("door_panel", "glass", PX1 + 7.0, PX1 + 9.0, 50.0, 245.0, 30.0, 222.0)
    f.box("door_pull", "gold", PX0 - 12.0, 65.0, 105.0, 5.0, 5.0, 60.0)
    f.box("door_pull", "gold", PX1 + 12.0, -60.0, 105.0, 5.0, 5.0, 60.0)
    f.box("door_pull", "gold", PX1 + 12.0, 60.0, 105.0, 5.0, 5.0, 60.0)
    # warm cove strips inside the head, round all four walls
    f.slab("pav_cove", "glow", PX0 + 10.0, PX1 - 10.0, PY1 - 14.0, PY1 - 11.0, 286.0, 290.0)
    f.slab("pav_cove", "glow", PX0 + 10.0, PX1 - 10.0, PY0 + 11.0, PY0 + 14.0, 286.0, 290.0)
    f.slab("pav_cove", "glow", PX0 + 11.0, PX0 + 14.0, PY0 + 10.0, PY1 - 10.0, 286.0, 290.0)
    f.slab("pav_cove", "glow", PX1 - 14.0, PX1 - 11.0, PY0 + 10.0, PY1 - 10.0, 286.0, 290.0)
    # roof slab on a gold fascia band, plant cabinet on top
    f.slab("pav_fascia", "gold", PX0 - 56.0, PX1 + 56.0, PY0 - 56.0, PY1 + 56.0, HEAD_TOP - 7.0, HEAD_TOP + 6.0)
    f.slab("pav_roof", "stone", PX0 - 50.0, PX1 + 50.0, PY0 - 50.0, PY1 + 50.0, HEAD_TOP + 6.0, ROOF_TOP)
    f.slab("pav_coping", "gold_dark", PX0 - 56.0, PX1 + 56.0, PY0 - 56.0, PY0 - 50.0, ROOF_TOP, ROOF_TOP + 4.0)
    f.slab("pav_coping", "gold_dark", PX0 - 56.0, PX1 + 56.0, PY1 + 50.0, PY1 + 56.0, ROOF_TOP, ROOF_TOP + 4.0)
    f.slab("pav_coping", "gold_dark", PX0 - 56.0, PX0 - 50.0, PY0 - 50.0, PY1 + 50.0, ROOF_TOP, ROOF_TOP + 4.0)
    f.slab("pav_coping", "gold_dark", PX1 + 50.0, PX1 + 56.0, PY0 - 50.0, PY1 + 50.0, ROOF_TOP, ROOF_TOP + 4.0)
    f.box("roof_plant", "plant", -620.0, 380.0, ROOF_TOP + 29.0, 190.0, 120.0, 58.0)
    f.cyl("roof_fan", "black", -620.0, 380.0, ROOF_TOP + 58.0, ROOF_TOP + 66.0, 27.0)
    f.bar("roof_fanbar", "black", (-647.0, 380.0, ROOF_TOP + 66.0), (-593.0, 380.0, ROOF_TOP + 66.0), 2.0)
    f.bar("roof_fanbar", "black", (-620.0, 353.0, ROOF_TOP + 66.0), (-620.0, 407.0, ROOF_TOP + 66.0), 2.0)

    # ---- the bar along the north wall: gold-fluted counter, marble top, back-bar, stools, pendants
    f.slab("bar_kick", "black", -606.0, 166.0, 368.0, 422.0, 0.0, 12.0)
    f.slab("bar_body", "black", -620.0, 180.0, 350.0, 430.0, 12.0, 104.0)
    for gx in range(-600, 181, 40):
        f.slab("bar_flute", "gold", float(gx - 3), float(gx + 3), 344.0, 350.0, 16.0, 98.0)
    f.slab("bar_top", "marble", -634.0, 194.0, 338.0, 442.0, 104.0, 112.0)
    f.slab("bar_topgold", "gold", -634.0, 194.0, 338.0, 344.0, 112.0, 113.0)
    f.bar("bar_footrail", "gold", (-600.0, 312.0, 27.0), (160.0, 312.0, 27.0), 5.0)
    for bx in (-560.0, -220.0, 120.0):
        f.slab("bar_railbracket", "gold", bx - 2.0, bx + 2.0, 312.0, 350.0, 25.0, 29.0)
    f.slab("backbar_back", "black", -600.0, 160.0, 502.0, 510.0, 0.0, 212.0)
    f.slab("backbar_end", "black", -600.0, -590.0, 470.0, 510.0, 0.0, 212.0)
    f.slab("backbar_end", "black", 150.0, 160.0, 470.0, 510.0, 0.0, 212.0)
    f.slab("backbar_top", "black", -600.0, 160.0, 470.0, 510.0, 206.0, 214.0)
    bottle_mats = ("bottle_green", "gold", "bottle_clear")
    for si, zs in enumerate((64.0, 114.0, 164.0)):
        f.slab("backbar_shelf", "deck_dark", -590.0, 150.0, 466.0, 505.0, zs, zs + 4.0)
        f.slab("backbar_shelftrim", "gold", -590.0, 150.0, 462.0, 466.0, zs, zs + 4.0)
        f.slab("backbar_strip", "glow", -590.0, 150.0, 470.0, 473.0, zs + 44.0, zs + 47.0)
        for k in range(13):
            bx = -555.0 + k * 57.0
            bottle(f, bottle_mats[(k + si) % 3], bx, 488.0, zs + 4.0)
    count("backbar_bottle", 39)
    for px in (-450.0, -220.0, 10.0):
        f.cyl("pendant_rod", "gold", px, 390.0, 214.0, HEAD_TOP, 1.4)
        f.cyl("pendant_cap", "gold_dark", px, 390.0, 202.0, 214.0, 6.0)
        f.ell("pendant_globe", "glow", px, 390.0, 186.0, 17.0, 17.0, 17.0)
    for sx in (-520.0, -340.0, -160.0, 20.0):
        stool(f, sx, 292.0)
    count("stool", 4)
    ice_bucket(f, -420.0, 392.0, 112.0)
    ice_bucket(f, -40.0, 392.0, 112.0)
    for k, bx in enumerate((-560.0, -300.0, 120.0)):
        bottle(f, bottle_mats[k % 3], bx, 418.0, 112.0)
    for cxp in (-250.0, -230.0, 60.0, 80.0):
        coupe(f, cxp, 362.0, 112.0)
    f.cyl("shaker", "steel", -120.0, 400.0, 112.0, 128.0, 4.0)
    # lit name sign hung over the back-bar, facing the stools (south)
    f.cyl("sign_rod", "black", -500.0, 458.0, 278.0, HEAD_TOP, 1.2)
    f.cyl("sign_rod", "black", 60.0, 458.0, 278.0, HEAD_TOP, 1.2)
    f.slab("sign_panel", "black", -540.0, 100.0, 455.0, 461.0, 228.0, 278.0)
    f.slab("sign_trim", "gold", -540.0, 100.0, 452.0, 455.0, 228.0, 278.0)
    spawn_text(f"sign{idx}", name, cx - 220.0, cy + 446.0, roof_z + DECK_TOP + 253.0, -90.0, 30.0)

    # ---- lounge group south-west: burgundy sofa facing the view, two emerald chairs facing back
    f.slab("rug", "rug", -640.0, -60.0, -480.0, -80.0, 0.0, 2.0)
    sofa_east(f, -510.0, -280.0, base=2.0)
    count("sofa")
    coffee_table(f, -330.0, -280.0, base=2.0)
    armchair(f, -140.0, -395.0, -1, base=2.0)
    armchair(f, -140.0, -165.0, -1, base=2.0)
    count("armchair", 2)
    side_table(f, -140.0, -280.0, base=2.0)
    coupe(f, -395.0, -310.0, 46.0)
    coupe(f, -365.0, -250.0, 46.0)

    # ---- champagne coupe tower table, south-east inside near the terrace doors
    f.cyl("tower_table_base", "gold_dark", 120.0, -320.0, 0.0, 5.0, 30.0)
    f.cyl("tower_table_stem", "gold", 120.0, -320.0, 5.0, 74.0, 4.0)
    f.cyl("tower_table_top", "marble", 120.0, -320.0, 74.0, 79.0, 58.0)
    f.cyl("tower_pole", "gold", 120.0, -320.0, 79.0, 152.0, 2.0)
    for (tz, tr) in ((82.0, 44.0), (108.0, 34.0), (134.0, 24.0)):
        f.cyl("tower_tray", "gold", 120.0, -320.0, tz, tz + 2.5, tr)
    for k in range(8):
        ang = math.radians(k * 45.0)
        coupe(f, 120.0 + 32.0 * math.cos(ang), -320.0 + 32.0 * math.sin(ang), 84.5)
    for k in range(6):
        ang = math.radians(k * 60.0 + 30.0)
        coupe(f, 120.0 + 24.0 * math.cos(ang), -320.0 + 24.0 * math.sin(ang), 110.5)
    coupe(f, 120.0, -320.0, 136.5)
    bottle(f, "gold", 162.0, -352.0, 79.0)
    count("coupe_tower")
    armchair(f, 10.0, -320.0, 1, mat="velvet_red")
    armchair(f, 230.0, -320.0, -1, mat="velvet_red")
    count("armchair", 2)

    # ---- welcome planters flanking the west door, terrace daybeds, bench and planters
    planter(f, -720.0, -260.0, ln=150.0)
    planter(f, -720.0, 260.0, ln=150.0)
    for dy in (-390.0, 390.0):
        f.box("daybed_base", "black", 650.0, dy, 16.0, 200.0, 90.0, 32.0)
        f.box("daybed_cushion", "velvet_green", 650.0, dy, 40.0, 190.0, 80.0, 16.0)
        f.box("daybed_pillow", "fabric", 585.0, dy - 18.0, 52.0, 30.0, 40.0, 14.0)
        f.box("daybed_pillow", "velvet_red", 585.0, dy + 24.0, 52.0, 30.0, 34.0, 14.0)
        for sx in (565.0, 735.0):
            for sy in (-32.0, 32.0):
                f.box("daybed_foot", "gold", sx, dy + sy, 6.0, 8.0, 8.0, 12.0)
    count("daybed", 2)
    f.box("bench_seat", "stone", 795.0, 0.0, 45.0, 44.0, 320.0, 7.0)
    f.box("bench_back", "stone", 778.0, 0.0, 56.0, 14.0, 320.0, 26.0)
    for sy in (-130.0, 130.0):
        f.box("bench_leg", "black", 795.0, sy, 21.0, 36.0, 50.0, 42.0)
    planter(f, 620.0, 515.0, ln=420.0)
    planter(f, 620.0, -515.0, ln=420.0)
    coupe(f, 650.0, -390.0, 48.0)
    coupe(f, 660.0, 405.0, 48.0)

    # ---- warm light over the bar, the lounge and the terrace; no shadows
    point_light(f"bar{idx}", cx - 220.0, cy + 360.0, roof_z + DECK_TOP + 210.0, 1500.0, 1250.0)
    point_light(f"lounge{idx}", cx - 330.0, cy - 280.0, roof_z + DECK_TOP + 230.0, 1100.0, 1150.0)
    point_light(f"terrace{idx}", cx + 620.0, cy, roof_z + DECK_TOP + 240.0, 900.0, 1200.0)

    count("bar")
    log(f"bar {name}: roof ({cx:.0f}, {cy:.0f}, {roof_z:.0f}), deck {DECK_W / 100.0:.0f} x {DECK_D / 100.0:.0f} m, "
        f"glass pavilion with gold mullions, velvet seating and coupe tower")


# ------------------------------------------------------------------ run
def run():
    build_materials()   # first, so a failure stops the run before anything is touched
    gone = 0
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            gone += 1
    log(f"removed {gone} old {P}* actors")

    clear = CC.Clearance(own_prefix=P, log=log)
    _IGN[:] = hidden_actors()
    log(f"roof traces look through {len(_IGN)} hidden actors (and HLOD stand-ins)")
    dressed = dressed_boxes(clear)
    log(f"dressed roof pieces from earlier jobs: {len(dressed)} boxes")

    cand = scan(clear)
    b = Batch()
    built = []
    for (z, x, y, who) in cand:
        if len(built) >= MAX_BARS:
            break
        if any(math.hypot(x - bx, y - by) < MIN_SEP for bx, by in built):
            continue
        x0, x1 = x - DECK_W / 2.0 - MARGIN, x + DECK_W / 2.0 + MARGIN
        y0, y1 = y - DECK_D / 2.0 - MARGIN, y + DECK_D / 2.0 + MARGIN
        why = clear.blocked_by(x0, x1, y0, y1, z + 1.0, z + CHECK_H, margin=0.0)
        if why is not None:
            log(f"skip roof at ({x:.0f}, {y:.0f}, {z:.0f}): blocked by {why}")
            continue
        dw = overlaps_dressed(dressed, x0, x1, y0, y1, z + 1.0, z + CHECK_H)
        if dw is not None:
            log(f"skip roof at ({x:.0f}, {y:.0f}, {z:.0f}): roof already dressed by {dw}")
            continue
        # the whole deck must sit on the one host roof at the one height
        ok = True
        for fx in (-0.85, -0.42, 0.0, 0.42, 0.85):
            for fy in (-0.85, -0.42, 0.0, 0.42, 0.85):
                px = x + fx * (DECK_W / 2.0 - 120.0)
                py = y + fy * (DECK_D / 2.0 - 120.0)
                zn, lab = roof_at(clear, px, py)
                if zn is None or abs(zn - z) > FLAT_TOL or not same_host(lab, who):
                    log(f"skip roof at ({x:.0f}, {y:.0f}, {z:.0f}): deck grid misses the host roof "
                        f"at offset ({fx:.2f}, {fy:.2f})")
                    ok = False
                    break
            if not ok:
                break
        if not ok:
            continue
        idx = len(built)
        build_bar(b, idx, NAMES[idx % len(NAMES)], x, y, z)
        clear.claim(x0, x1, y0, y1, z + 1.0, z + CHECK_H)
        built.append((x, y))

    b.flush()
    log(f"built {len(built)} champagne bars, {COUNT.get('instances', 0)} instanced pieces, "
        f"{COUNT.get('light', 0)} lights, {COUNT.get('sign_text', 0)} name signs; "
        f"skipped {clear.skipped} blocked spots")
    if not built:
        log("WARNING: no flat clear tower roof found; logged every skip above")


def main():
    try:
        run()
    except Exception as e:  # noqa: BLE001
        log(f"FAILED: {e}\n{traceback.format_exc()}")
    try:
        with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as fh:
            fh.write("\n".join(L) + "\n")
    except Exception:  # noqa: BLE001
        pass
    unreal.log("CHAMPAGNEBARS2 " + " | ".join(L)[-1500:])


main()
