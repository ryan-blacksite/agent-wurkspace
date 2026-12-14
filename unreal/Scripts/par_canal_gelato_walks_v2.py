"""1066. par_canal_gelato_walks_v2 (prefix pcgw2x_, folder City/Paradise/GelatoWalks2).

Job (unreal/Jobs/SWARM.md table row 1066, word for word): "Canal gelato walks (requeued):
canal-side promenades with gelato kiosks, cafe tables under awnings and little footbridges".

Where: the east pad canal corridor (pad x 24000..40000, banks y +/-1100..2000, water band
y -1100..1100 between them). This job builds only the life on the banks and small spans over
the water; it never touches job 42's streets and promenades, job 71's canal cut, bridges and
railings, or jobs 43/44/69 and pcgx_/pclx_ pieces (every spot is clearance-checked first).

What it builds (each piece checked with city_clear.Clearance(own_prefix="pcgw2x_",
allow_water=True) first, claimed after, skipped and logged when blocked; the corridor sits
inside city_clear's bay-water rectangle, so allow_water is on and the bank/strip bounds below
are what keep the job inside its area):
- Promenade pads: stone slabs (1300 x 700 cm) on both banks, five per bank, each holding either
  a gelato kiosk or a cafe set under an awning, plus stone planters with shrubs.
- Gelato kiosks: a cream stucco hut with a timber counter, six pastel gelato tubs, a menu board,
  a flat striped slat awning (terracotta/cream) on steel posts, two stools, a lit GELATO fascia
  sign and one warm point light.
- Cafe sets under awnings: a flat striped slat awning (teal/cream) on four steel posts, two round
  tables with pedestals, six chairs, planters behind.
- Little footbridges over the canal at candidate spans: five stepped slabs rising to a crown,
  stepped stone parapets with cap rails, stone abutments at both landings, brass lantern posts
  with glowing globes at the crown, one warm point light, and an invented bridge-name sign on
  each face (PONTE GELATO, PONTE LIMONE, PONTE MENTA, PONTE PANNA, PONTE CIOCCOLATO).
  A span builds only where the channel reads as cut (the centre trace hits at least 120 cm below
  the landing level, or hits nothing over open water); otherwise it is skipped and logged.

Rules kept: additions only; destroys only pcgw2x_* actors at the start, hides/moves/edits
nothing else; no people, no real brands (all names invented); point lights cast no shadows
(capped at 12, the rest would be emissive only); repeated parts are instanced (one ISM actor
per part/material/mesh); new flat materials live in /Game/City/Paradise/GelatoWalks2 only;
engine shapes only, all axis-aligned (rails use bar(), which aims itself); every new top sits
at least 1 cm above the surface it touches, never coplanar.

Run in the live editor (PC session only):
    py "Scripts/par_canal_gelato_walks_v2.py"
Log: par_canal_gelato_walks_v2.txt next to this script. Never saves. Safe to re-run: destroys
every pcgw2x_* actor first, then rebuilds to the same result.
Units are cm, z is up. Model: Muse Spark 1.3.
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

P = "pcgw2x_"
FOLDER = "City/Paradise/GelatoWalks2"
ASSETS = "/Game/City/Paradise/GelatoWalks2"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
MP = unreal.MaterialProperty

# (base rgb 0..1, roughness, metallic, emissive glow, opacity)
MAT_SPECS = {
    "pave": ((0.62, 0.60, 0.57), 0.90, 0.0, 0.0, 1.0),
    "stucco": ((0.93, 0.90, 0.84), 0.85, 0.0, 0.0, 1.0),
    "wood": ((0.45, 0.30, 0.18), 0.70, 0.0, 0.0, 1.0),
    "metal_dark": ((0.08, 0.08, 0.09), 0.50, 0.8, 0.0, 1.0),
    "steel": ((0.75, 0.77, 0.80), 0.35, 0.9, 0.0, 1.0),
    "brass": ((0.85, 0.62, 0.25), 0.35, 1.0, 0.0, 1.0),
    "awn_red": ((0.75, 0.25, 0.20), 0.80, 0.0, 0.0, 1.0),
    "awn_teal": ((0.15, 0.50, 0.50), 0.80, 0.0, 0.0, 1.0),
    "canvas": ((0.95, 0.92, 0.82), 0.90, 0.0, 0.0, 1.0),
    "pink": ((0.96, 0.65, 0.75), 0.60, 0.0, 0.0, 1.0),
    "lemon": ((0.98, 0.90, 0.55), 0.60, 0.0, 0.0, 1.0),
    "mint": ((0.65, 0.90, 0.75), 0.60, 0.0, 0.0, 1.0),
    "sky": ((0.60, 0.80, 0.95), 0.60, 0.0, 0.0, 1.0),
    "leaf": ((0.25, 0.50, 0.25), 0.90, 0.0, 0.0, 1.0),
    "soil": ((0.20, 0.15, 0.10), 1.00, 0.0, 0.0, 1.0),
    "stone_dark": ((0.25, 0.25, 0.28), 0.80, 0.0, 0.0, 1.0),
    "glow": ((1.00, 0.75, 0.45), 0.60, 0.0, 1.5, 1.0),
}
TUB_MATS = ["pink", "lemon", "mint", "sky", "pink", "lemon"]

# Pads: five per bank. South bank faces the water at +y (yaw 0); north bank at -y (yaw 180).
PAD_XS = [25000.0, 29000.0, 32200.0, 34600.0, 37800.0]
PAD_Y = 1550.0            # pad centre |y| (strip |y| 1100..2000)
PAD_W, PAD_D = 1300.0, 700.0
BRIDGE_XS = [26200.0, 28600.0, 30600.0, 33600.0, 36200.0]
BRIDGE_NAMES = ["PONTE GELATO", "PONTE LIMONE", "PONTE MENTA", "PONTE PANNA", "PONTE CIOCCOLATO"]

MAX_LIGHTS = 12

LOG = []
COUNT = {}
SEQ = {"text": 0, "light": 0}
M = {}
_capped = [False]


def log(msg):
    LOG.append(str(msg))
    print("[pcgw2x] " + str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


# ------------------------------------------------------------------ materials
def flat_material(name, rgb, rough, metal, glow=0.0, opacity=1.0):
    """A plain material in ASSETS. Rebuilt on every run. Two sided."""
    path = "%s/%s" % (ASSETS, name)
    m = unreal.load_asset(path) if eal.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    else:
        mel.delete_all_material_expressions(m)
    if m is None:
        raise RuntimeError("could not create material " + path)
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    c.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    for row, (value, prop) in enumerate(((rough, MP.MP_ROUGHNESS), (metal, MP.MP_METALLIC))):
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 200 + 100 * row)
        e.set_editor_property("r", float(value))
        mel.connect_material_property(e, "", prop)
    if glow > 0.0:
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 400)
        e.set_editor_property("constant",
                              unreal.LinearColor(rgb[0] * glow, rgb[1] * glow, rgb[2] * glow, 1.0))
        mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    if opacity < 1.0:
        m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 600)
        e.set_editor_property("r", float(opacity))
        mel.connect_material_property(e, "", MP.MP_OPACITY)
    try:
        m.set_editor_property("two_sided", True)
    except Exception:  # noqa: BLE001
        log("%s: could not set two_sided" % name)
    mel.recompile_material(m)
    return m


def make_materials():
    for key, (rgb, rough, metal, glow, opacity) in MAT_SPECS.items():
        M[key] = flat_material("M_GW2_" + key, rgb, rough, metal, glow, opacity)
    log("materials: %d created in %s" % (len(M), ASSETS))


# ------------------------------------------------------------------ instancing
def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(float(sx), float(sy), float(sz)))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        raise RuntimeError("mesh did not load for %s: %s" % (label, mesh))
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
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
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():
        if _m is None:
            continue
        base = _m.get_base_material()
        if base is not None and base.get_path_name() not in _flagged:
            _flagged.add(base.get_path_name())
            try:
                mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
            except Exception as e:  # noqa: BLE001
                log("  note: ISM usage not flagged on %s: %s" % (base.get_name(), e))
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glow",)


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in M:
            raise KeyError("material key %r is not made" % mk)
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0):
        """A vertical cylinder centred on x, y, z."""
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, 0.0, 0.0, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def bar(self, label, mk, p0, p1, w, h=None):
        """A straight square-section bar from world point p0 to p1."""
        h = w if h is None else h
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.5 or min(w, h) < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
        self._put(label, CUBE, mk,
                  xform((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0,
                        yaw, pitch, 0.0, ln / 100.0, w / 100.0, h / 100.0))

    def text(self, label, words, x, y, z, yaw, size, rgb):
        self.texts.append((label, words, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items(),
                                            key=lambda kv: (kv[0][0], kv[0][1], kv[0][2] or "")):
            shadow = not any(w in (mk or "") for w in NO_SHADOW)
            ism_actor("%s_%s_%s" % (label, mk or "own", mesh.rsplit("/", 1)[-1]), mesh, M.get(mk), ts,
                      shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log("instanced %d pieces in %d actors; %d signs; %d lights" %
            (n, len(self.q), len(self.texts), len(self.lights)))
        self.q, self.texts, self.lights = {}, [], []


B = Batch()


def text_now(label, words, x, y, z, yaw, size, rgb):
    """A TextRender sign (its own actor). yaw is the way the sign faces."""
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                   unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", words)
    except Exception:  # noqa: BLE001
        c.set_text(words)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log("  text alignment not set for %s: %s" % (label, e))
    a.set_actor_label(P + "%s_%d" % (label, SEQ["text"]))
    SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows."""
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
        if not _capped[0]:
            _capped[0] = True
            log("  light cap reached (%d): further lights skipped" % MAX_LIGHTS)
        return
    a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + "%s_%d" % (label, SEQ["light"]))
    SEQ["light"] += 1
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward, ly toward the water, z up from oz. Parts take z0..z1."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw)

    def cyl(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r)

    def ell(self, label, mk, lx, ly, z, rx, ry, rz):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + z, rx, ry, rz, self.yaw)

    def bar(self, label, mk, lxa, lya, za, lxb, lyb, zb, w, h=None):
        xa, ya = self.world(lxa, lya)
        xb, yb = self.world(lxb, lyb)
        self.b.bar(label, mk, (xa, ya, self.oz + za), (xb, yb, self.oz + zb), w, h)

    def text(self, label, words, lx, ly, z, yaw, size, rgb):
        x, y = self.world(lx, ly)
        self.b.text(label, words, x, y, self.oz + z, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, z, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + z, intensity, radius, rgb)


# ------------------------------------------------------------------ builders
def build_slab(f, gz):
    f.box("pad_slab", "pave", 0.0, 0.0, -2.0, 10.0, PAD_W, PAD_D)


def build_planter(f, lx, ly):
    f.box("planter_box", "pave", lx, ly, 10.0, 65.0, 100.0, 100.0)
    f.box("planter_trim", "stone_dark", lx, ly, 65.0, 73.0, 108.0, 108.0)
    f.box("planter_soil", "soil", lx, ly, 60.0, 68.0, 88.0, 88.0)
    f.ell("planter_shrub", "leaf", lx, ly, 115.0, 42.0, 42.0, 48.0)
    f.ell("planter_tuft", "leaf", lx + 25.0, ly - 15.0, 95.0, 25.0, 25.0, 28.0)


def build_chair(f, lx, ly, yaw):
    r = math.radians(f.yaw + yaw)
    fx, fy = math.cos(r), math.sin(r)
    f.box("chair_seat", "wood", lx, ly, 46.0, 54.0, 46.0, 46.0, yaw)
    f.box("chair_back", "wood", lx - fx * 20.0, ly - fy * 20.0, 54.0, 108.0, 8.0, 46.0, yaw)
    f.box("chair_leg", "metal_dark", lx, ly, 10.0, 46.0, 10.0, 10.0)


def build_table(f, lx, ly):
    f.cyl("table_top", "stucco", lx, ly, 72.0, 80.0, 55.0)
    f.cyl("table_edge", "brass", lx, ly, 68.0, 72.0, 56.0)
    f.cyl("table_ped", "metal_dark", lx, ly, 10.0, 72.0, 7.0)
    f.cyl("table_foot", "metal_dark", lx, ly, 10.0, 14.0, 30.0)


def build_stool(f, lx, ly):
    f.cyl("stool_seat", "wood", lx, ly, 55.0, 63.0, 22.0)
    f.cyl("stool_leg", "metal_dark", lx, ly, 10.0, 55.0, 5.0)


def build_awning(f, w, d, h, slat_a, slat_b, ly0):
    """Flat striped slat roof w (lx) by d (ly) at height h, front edge at ly0 + d."""
    n = 14
    sw = w / n
    for i in range(n):
        lx = -w / 2.0 + sw * (i + 0.5)
        f.box("awning_slat", slat_a if i % 2 == 0 else slat_b, lx, ly0 + d / 2.0, h, h + 6.0, sw - 1.0,
              d)
    f.box("awning_fascia", slat_a, 0.0, ly0 + d - 4.0, h - 34.0, h, w, 8.0)
    for sx in (-w / 2.0 + 20.0, w / 2.0 - 20.0):
        for sy in (ly0 + 20.0, ly0 + d - 20.0):
            f.cyl("awning_post", "steel", sx, sy, 10.0, h, 6.0)


def build_kiosk(f, gz):
    """Gelato kiosk at the back of the pad (hut round ly -170, serving toward the water)."""
    f.box("kiosk_hut", "stucco", 0.0, -170.0, 10.0, 260.0, 320.0, 240.0)
    f.box("kiosk_roof", "awn_red", 0.0, -170.0, 260.0, 274.0, 380.0, 300.0)
    f.box("kiosk_counter", "wood", 0.0, -20.0, 10.0, 115.0, 340.0, 80.0)
    f.box("kiosk_counter_top", "stucco", 0.0, -20.0, 115.0, 123.0, 350.0, 90.0)
    for i, mk in enumerate(TUB_MATS):
        lx = -125.0 + i * 50.0
        f.box("kiosk_tub", mk, lx, -20.0, 123.0, 141.0, 40.0, 60.0)
    f.box("kiosk_menu", "stone_dark", -190.0, -48.0, 140.0, 230.0, 8.0, 130.0)
    f.box("kiosk_menu_frame", "brass", -190.0, -48.0, 136.0, 234.0, 4.0, 138.0)
    build_awning(f, 360.0, 240.0, 240.0, "awn_red", "canvas", -110.0)
    f.text("kiosk_sign", "GELATO", 0.0, -16.0, 257.0, 90.0, 42.0, (255, 240, 220))
    f.light("kiosk_light", 0.0, 10.0, 225.0, 60.0, 900.0)
    build_stool(f, -90.0, 190.0)
    build_stool(f, 90.0, 190.0)
    bump("kiosks")


def build_cafe(f, gz):
    """Two tables under a teal/cream awning, chairs facing their tables."""
    build_awning(f, 600.0, 440.0, 250.0, "awn_teal", "canvas", -260.0)
    for tx in (-140.0, 140.0):
        build_table(f, tx, 20.0)
        build_chair(f, tx, -75.0, 0.0)
        build_chair(f, tx - 80.0, 55.0, 90.0)
        build_chair(f, tx + 80.0, 55.0, -90.0)
    bump("cafes")


def try_build_pad(clear, cx, side, idx):
    """A promenade pad: slab + kiosk (even pads) or cafe set (odd pads) + planters."""
    cy = side * PAD_Y
    yaw = 0.0 if side < 0 else 180.0
    tag = "pad s%d #%d (%d,%d)" % (side, idx, int(cx), int(cy))
    samples = []
    for lx in (-PAD_W / 2.0, PAD_W / 2.0):
        for ly in (-PAD_D / 2.0, PAD_D / 2.0):
            px, py = rel(cx, cy, 0.0, lx, ly)
            samples.append(clear.ground(px, py))
    if any(z is None for z in samples):
        log("skip %s: no ground under a corner" % tag)
        return False
    if max(samples) - min(samples) > 40.0:
        log("skip %s: ground spread too big (%s)" % (tag, ["%.0f" % z for z in samples]))
        return False
    gz = sum(samples) / len(samples)
    x0, x1 = cx - PAD_W / 2.0, cx + PAD_W / 2.0
    y0, y1 = cy - PAD_D / 2.0, cy + PAD_D / 2.0
    if not clear.is_clear(x0, x1, y0, y1, gz - 50.0, gz + 400.0, margin=20.0, what=tag):
        return False
    tmp = Batch()
    f = Frame(tmp, cx, cy, gz + 10.0, yaw)
    build_slab(Frame(tmp, cx, cy, gz, 0.0), gz)
    if idx % 2 == 0:
        build_kiosk(f, gz)
    else:
        build_cafe(f, gz)
    build_planter(f, -PAD_W / 2.0 + 90.0, -PAD_D / 2.0 + 90.0)
    build_planter(f, PAD_W / 2.0 - 90.0, -PAD_D / 2.0 + 90.0)
    B.merge(tmp)
    clear.claim(x0, x1, y0, y1, gz - 50.0, gz + 400.0)
    log("built %s at ground %.0f (%s)" % (tag, gz, "kiosk" if idx % 2 == 0 else "cafe"))
    bump("pads")
    return True


def try_build_bridge(clear, bx, name):
    """A little stepped footbridge spanning the canal at x=bx."""
    tag = "bridge %s (%d)" % (name, int(bx))
    gz_s = clear.ground(bx, -1400.0)
    gz_n = clear.ground(bx, 1400.0)
    if gz_s is None or gz_n is None:
        log("skip %s: no landing ground (s=%s n=%s)" % (tag, gz_s, gz_n))
        return False
    if abs(gz_s - gz_n) > 60.0:
        log("skip %s: landings not level (s=%.0f n=%.0f)" % (tag, gz_s, gz_n))
        return False
    gz = (gz_s + gz_n) / 2.0
    zc = clear.ground(bx, 0.0)
    if zc is not None and gz - zc < 120.0:
        log("skip %s: no channel cut yet (centre ground %.0f, landings %.0f)" % (tag, zc, gz))
        return False
    zbot = min(gz - 400.0, zc if zc is not None else gz - 400.0)
    if not clear.is_clear(bx - 200.0, bx + 200.0, -1250.0, 1250.0, zbot, gz + 450.0, margin=20.0,
                          what=tag):
        return False
    tmp = Batch()
    for abut_y in (-1150.0, 1150.0):
        tmp.box("bridge_abut", "pave", bx, abut_y, zbot, gz + 20.0, 360.0, 220.0)
    tops = [40.0, 120.0, 180.0, 120.0, 40.0]
    for i, yc in enumerate([-920.0, -460.0, 0.0, 460.0, 920.0]):
        top = gz + tops[i]
        tmp.box("bridge_deck", "pave", bx, yc, top - 20.0, top, 320.0, 460.0)
        for ex in (bx - 150.0, bx + 150.0):
            tmp.box("bridge_parapet", "stucco", ex, yc, top, top + 90.0, 20.0, 460.0)
            tmp.box("bridge_rail", "brass", ex, yc, top + 90.0, top + 98.0, 24.0, 460.0)
    for ex in (bx - 140.0, bx + 140.0):
        tmp.cyl("bridge_lamp_post", "metal_dark", ex, 0.0, gz + 180.0, gz + 400.0, 5.0)
        tmp.ell("bridge_globe", "glow", ex, 0.0, gz + 415.0, 26.0, 26.0, 26.0)
    tmp.bar("bridge_chain_s", "brass", (bx - 140.0, -460.0, gz + 395.0), (bx - 140.0, 460.0, gz + 395.0),
            6.0)
    tmp.bar("bridge_chain_n", "brass", (bx + 140.0, -460.0, gz + 395.0), (bx + 140.0, 460.0, gz + 395.0),
            6.0)
    tmp.light("bridge_light", bx, 0.0, gz + 380.0, 80.0, 1200.0)
    tmp.text("bridge_sign_s", name, bx, -175.0, gz + 300.0, -90.0, 34.0, (255, 240, 220))
    tmp.text("bridge_sign_n", name, bx, 175.0, gz + 300.0, 90.0, 34.0, (255, 240, 220))
    B.merge(tmp)
    clear.claim(bx - 200.0, bx + 200.0, -1250.0, 1250.0, zbot, gz + 450.0)
    log("built %s: crown %.0f over %s" %
        (tag, gz + 180.0, "open water" if zc is None else "channel at %.0f" % zc))
    bump("bridges")
    return True


# ------------------------------------------------------------------ run
def destroy_own():
    n = 0
    for a in list(eas.get_all_level_actors()):
        if a.get_actor_label().startswith(P):
            eas.destroy_actor(a)
            n += 1
    log("destroyed %d existing %s* actors from earlier runs (own prefix only)" % (n, P))
    bump("destroyed", n)


def run():
    make_materials()
    destroy_own()
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    for i, bx in enumerate(BRIDGE_XS):
        try_build_bridge(clear, bx, BRIDGE_NAMES[i % len(BRIDGE_NAMES)])
    for side in (-1.0, 1.0):
        for idx, px in enumerate(PAD_XS):
            try_build_pad(clear, px, side, idx)
    B.flush()
    log("done: %d pads (%d kiosks, %d cafe sets), %d bridges, %d signs, %d lights; "
        "clearance skipped %d spot(s)" % (COUNT.get("pads", 0), COUNT.get("kiosks", 0),
                                          COUNT.get("cafes", 0), COUNT.get("bridges", 0),
                                          COUNT.get("signs", 0), COUNT.get("lights", 0), clear.skipped))


def main():
    try:
        run()
    except Exception:  # noqa: BLE001
        log("ERROR:\n" + traceback.format_exc())
    finally:
        if B.q or B.texts or B.lights:
            try:
                B.flush()
            except Exception:  # noqa: BLE001
                log("flush after error failed:\n" + traceback.format_exc())
        try:
            with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w",
                      encoding="utf-8") as fh:
                fh.write("\n".join(LOG) + "\n")
        except Exception:  # noqa: BLE001
            pass


if __name__ == "__main__":
    main()
