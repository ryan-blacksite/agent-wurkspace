"""1112. par_italian_piazzas (prefix pipx_, folder City/Paradise/ItalianPiazzas).

Job (unreal/Jobs/SWARM.md table row 1112, word for word): "Italian piazzas: stone piazzas
with a central fountain, gelato and wine bar terraces".

Where: Old Town (district_plan theme "oldtown": outskirts blocks A-D x S7-S8, centre
(-30000, -85500)). Up to three piazzas, tried nearest the Old Town centre first. Each piazza
is one clear, flat, dry 26 m x 26 m site inside its block (at least 3 m inside the block
line, off every street), checked with city_clear.Clearance(own_prefix="pipx_") before it is
built, claimed after, and skipped whole (never half) and logged when blocked, steep, wet or
inside the River Walk keep-out. Candidates per block are tried in a fixed order (centre,
then offsets out to the block quarters and edges); nothing existing is moved, hidden or
removed, and every piece stands on clear.ground(x, y).

What each piazza builds:
- A travertine stone pad: structural slab reaching past the lowest ground sample, individual
  paving flags on it (2 cm joints showing the slab below, tops staggered so nothing is
  coplanar), a darker stone border band just inside the edge, and a stepped stone medallion
  disc round the fountain.
- A central fountain: a round basin wall of 24 arc segments with a wide coping ring (you can
  sit on it), still water below the rim, a tiered pedestal with two bowls, an urn finial, a
  still centre jet and eight bowl nozzles.
- A gelato terrace on the north edge: a raised stone platform with a step, a cream stucco
  gelateria hut (clay roof slab, lit name fascia, invented names only) with a serving
  counter, six pastel gelato tubs, a striped slat awning on steel posts, stools and a menu
  board, plus two cafe tables on the platform.
- A wine bar terrace on the south edge (enoteca): a raised platform under a pergola with
  festoon string lights, a back-bar shelf unit with bottle rows and a lit name fascia, a
  long counter with wine glasses and stools facing the bartender, three banded barrels and
  two high tables.
- Eight stone benches facing the fountain, two cafe sets with chairs facing their tables
  (one under a cream umbrella) on the east and west edges, four cypress trees in terracotta
  pots at the corners, two olive trees in stone grates, four iron lamp posts with warm
  globes, and a lit piazza-name sign on stone pylons at the west entrance.
Real point lights are capped at three per piazza (fountain, gelato, wine bar), all casting
no shadows; the rest of the night glow is emissive. No people, no real brands.

Rules kept: additions only; the only actors destroyed are pipx_* from an earlier run of this
script, after every new material has been made (a failure there stops the run before
anything is destroyed); new materials live only in /Game/City/Paradise/ItalianPiazzas;
repeated parts are instanced (one ISM actor per part/material/mesh); every new exposed top
sits at least 1 cm above or below the surface it touches, never coplanar; nothing is saved,
deleted or shelled from the script.

Run in the live editor (PC session only):
    py "Scripts/par_italian_piazzas.py"
Log: par_italian_piazzas.txt next to this script. Never saves. Safe to re-run: destroys every
pipx_* actor first, then rebuilds to the same result.
Units are cm, z is up. Model: Muse Ember 1.1.
"""

import math
import os
import random
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "pipx_"
FOLDER = "City/Paradise/ItalianPiazzas"
ASSETS = "/Game/City/Paradise/ItalianPiazzas"
THEME = "oldtown"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
MP = unreal.MaterialProperty

# Own flat materials only, in this row's folder: (base rgb 0..1, roughness, metallic, emissive, opacity)
MAT_SPECS = {
    "pave": ((0.72, 0.68, 0.61), 0.90, 0.0, 0.0, 1.0),          # travertine flags
    "stone_pale": ((0.85, 0.81, 0.73), 0.85, 0.0, 0.0, 1.0),    # slab under the joints, coping
    "stone_dark": ((0.42, 0.40, 0.37), 0.85, 0.0, 0.0, 1.0),    # border band, medallion disc
    "stucco": ((0.93, 0.89, 0.81), 0.85, 0.0, 0.0, 1.0),        # gelateria hut
    "clay": ((0.70, 0.32, 0.21), 0.80, 0.0, 0.0, 1.0),          # roof slab, awning stripes, pots
    "cream": ((0.95, 0.92, 0.83), 0.85, 0.0, 0.0, 1.0),         # awning stripes, umbrella
    "metal_dark": ((0.09, 0.09, 0.10), 0.50, 0.8, 0.0, 1.0),    # iron lamps, pergola, barrel bands
    "steel": ((0.72, 0.75, 0.78), 0.35, 0.9, 0.0, 1.0),         # awning posts, table stems
    "brass": ((0.82, 0.60, 0.26), 0.35, 1.0, 0.0, 1.0),         # lamp collars, fascia edges
    "countertop": ((0.94, 0.93, 0.90), 0.45, 0.0, 0.0, 1.0),    # counters, cafe tables
    "black": ((0.07, 0.07, 0.08), 0.60, 0.2, 0.0, 1.0),         # back bar, sign boards
    "glass": ((0.70, 0.85, 0.90), 0.15, 0.0, 0.0, 0.35),        # wine glasses
    "water": ((0.22, 0.52, 0.62), 0.15, 0.0, 0.0, 1.0),         # fountain water
    "jet": ((0.82, 0.92, 0.97), 0.40, 0.0, 0.35, 1.0),          # still jets and spray
    "leaf": ((0.24, 0.48, 0.25), 0.90, 0.0, 0.0, 1.0),          # olive crown, shrubs
    "leaf_dark": ((0.13, 0.32, 0.16), 0.90, 0.0, 0.0, 1.0),     # cypress
    "trunk": ((0.38, 0.32, 0.26), 0.90, 0.0, 0.0, 1.0),         # tree trunks
    "soil": ((0.22, 0.17, 0.12), 1.00, 0.0, 0.0, 1.0),          # pot soil, grates
    "barrel": ((0.40, 0.33, 0.26), 0.85, 0.0, 0.0, 1.0),        # wine barrels
    "bottle": ((0.10, 0.28, 0.16), 0.25, 0.0, 0.0, 1.0),        # wine bottles
    "amber": ((0.55, 0.32, 0.10), 0.25, 0.0, 0.0, 1.0),         # bottles, tub alternate
    "glow": ((1.00, 0.76, 0.46), 0.60, 0.0, 1.6, 1.0),          # lamp globes, festoon bulbs
    "tub_pink": ((0.95, 0.63, 0.72), 0.55, 0.0, 0.0, 1.0),
    "tub_lemon": ((0.97, 0.88, 0.50), 0.55, 0.0, 0.0, 1.0),
    "tub_mint": ((0.62, 0.88, 0.72), 0.55, 0.0, 0.0, 1.0),
    "tub_sky": ((0.58, 0.79, 0.94), 0.55, 0.0, 0.0, 1.0),
    "tub_cream": ((0.96, 0.91, 0.79), 0.55, 0.0, 0.0, 1.0),
    "tub_choco": ((0.32, 0.20, 0.13), 0.55, 0.0, 0.0, 1.0),
}
TUB_MATS = ["tub_pink", "tub_lemon", "tub_mint", "tub_sky", "tub_cream", "tub_choco"]

PIAZZA_NAMES = ["PIAZZA LUMI", "PIAZZA SOLARE", "PIAZZA VITE"]
GELATO_NAMES = ["GELATERIA LUCE", "GELATERIA SOLE", "GELATERIA VENTO"]
WINE_NAMES = ["ENOTECA VITE", "CANTINA LUME", "ENOTECA OLIVA"]

SITE = 2600.0              # one piazza's pad, 26 m x 26 m
FLAT_TOL = 250.0           # max traced ground spread under a site (cm)
WATER_TOL = 5.0
WATER_Z = -3750.0          # bay water surface (city_plan.WATER_Z): a site on it is never land
MAX_PIAZZAS = 3
BUILD_H = 800.0            # clearance box height over the pad top (covers the cypress tops)
MAX_LIGHTS = 12            # three real lights per piazza at most; the rest is emissive
EDGE_IN = 300.0            # pad kept at least this far inside its block line

# Candidate offsets from a block centre, in the order tried (centre first, then nearer rings;
# the furthest keeps the 26 m pad inside the 90 m block with EDGE_IN to spare).
CANDIDATES = [(0.0, 0.0), (1700.0, 1700.0), (-1700.0, 1700.0), (1700.0, -1700.0),
              (-1700.0, -1700.0), (2900.0, 0.0), (-2900.0, 0.0), (0.0, 2900.0), (0.0, -2900.0),
              (2900.0, 2900.0), (-2900.0, -2900.0), (2900.0, -1700.0), (-2900.0, 1700.0)]

LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0}
M = {}
_capped = [False]


def log(msg):
    LOG.append(str(msg))
    print("[pipx] " + str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


# ------------------------------------------------------------------ materials (own folder only)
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
        M[key] = flat_material("M_PIPX_" + key, rgb, rough, metal, glow, opacity)
    for path in (CUBE, CYL, SPHERE, CONE):
        if unreal.load_asset(path) is None:
            raise RuntimeError("missing engine mesh (should always exist): " + path)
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


NO_SHADOW = ("glow", "jet", "water", "glass", "tub_")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    NOTE: box/cyl/cone/ell take centre positions and full sizes (engine-centred 100 cm
    shapes), while Frame.box/boxc take bottom/top or centre heights. They must not be mixed up.
    """

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in M:
            raise KeyError("material key %r is not made" % mk)
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, zc, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, zc, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def cone(self, label, mk, x, y, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, zc, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, zc, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def bar(self, label, mk, p0, p1, w, h=None):
        """A straight square-section bar from world point p0 to p1 (festoon wires)."""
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
    """A TextRender sign (its own actor). yaw is the way the sign faces (0 faces +x, 90 faces +y)."""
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
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
        if not _capped[0]:
            _capped[0] = True
            log("  light cap reached (%d): further lights skipped (emissive only)" % MAX_LIGHTS)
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
    """A local frame: lx forward (+x at yaw 0), ly left (+y at yaw 0), z up from oz.
    box() takes bottom/top heights above the frame; boxc() takes a centre height."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0,
                   self.yaw + yaw, pitch, roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def cone(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw, pitch, roll)

    def text(self, label, words, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, words, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


def keepout(x, y):
    """True when x, y is inside the River Walk keep-out (never build there)."""
    if RWK is None:
        return False
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception:  # noqa: BLE001
        return False


# ------------------------------------------------------------------ small parts (in a Frame)
def bench(f, lx, ly, yaw):
    """A stone bench facing local +x of its own frame (its back stands at -x): pale seat
    slats, two back slats, dark iron end frames. Feet are buried 1 cm in its support."""
    bf = f.sub(lx, ly, yaw)
    for dx in (-19.0, 0.0, 19.0):
        bf.box("bench_seat", "stone_pale", dx, 0.0, 42.0, 48.0, 16.0, 220.0)
    for z0 in (66.0, 90.0):
        bf.box("bench_back", "stone_pale", -30.0, 0.0, z0, z0 + 9.0, 6.0, 220.0)
    for sy in (-96.0, 96.0):
        bf.box("bench_leg", "metal_dark", 0.0, sy, -1.0, 42.0, 58.0, 9.0)
        bf.box("bench_backpost", "metal_dark", -30.0, sy, 42.0, 99.0, 7.0, 7.0)
    bump("benches")


def chair(f, lx, ly, yaw):
    """One cafe chair facing local +x of frame f (support = pad/terrace top): black legs,
    cream seat and slatted back that runs into the seat."""
    cf = f.sub(lx, ly, yaw)
    for dx in (-17.0, 17.0):
        for dy in (-18.0, 18.0):
            cf.box("chair_leg", "metal_dark", dx, dy, -0.5, 44.0, 3.0, 3.0)
    cf.box("chair_seat", "cream", 0.0, 0.0, 44.0, 48.0, 42.0, 44.0)
    for dy in (-19.0, 19.0):
        cf.box("chair_stile", "cream", -20.0, dy, 48.0, 88.0, 4.0, 3.5)
    for z0 in (58.0, 70.0, 82.0):
        cf.box("chair_slat", "cream", -20.0, 0.0, z0, z0 + 8.0, 4.0, 42.0)
    bump("chairs")


def cafe_table(f, umbrella=False):
    """One round cafe table at frame f's origin (support = its top surface): pedestal, pale
    top with a brass rim stepped under it, two cups, and optionally a cream umbrella whose
    pole foot is buried in the table top."""
    f.cyl("table_foot", "metal_dark", 0.0, 0.0, -0.5, 3.0, 24.0)
    f.cyl("table_stem", "metal_dark", 0.0, 0.0, 3.0, 68.0, 3.0)
    f.cyl("table_rim", "brass", 0.0, 0.0, 67.0, 69.0, 38.0)
    f.cyl("table_top", "countertop", 0.0, 0.0, 69.0, 73.0, 37.0)
    for (cx, cy) in ((-11.0, -13.0), (13.0, 11.0)):
        f.cyl("cup_saucer", "cream", cx, cy, 73.0, 74.0, 6.5)
        f.cyl("cup", "cream", cx, cy, 74.0, 79.5, 3.8)
    if umbrella:
        f.cyl("umb_pole", "metal_dark", 0.0, 0.0, 72.0, 252.0, 2.2)
        for k in range(4):
            a = k * 90.0 + 45.0
            cx, cy = rel(0.0, 0.0, a, 72.0, 0.0)
            f.boxc("umb_panel", "cream", cx, cy, 242.0, 155.0, 205.0, 2.0, yaw=a, pitch=-14.0)
        f.cyl("umb_finial", "metal_dark", 0.0, 0.0, 254.0, 268.0, 3.5)
    bump("cafe tables")


def cafe_set(f, lx, ly, face_yaw, umbrella=False):
    """A cafe set on the pad: a round table at (lx, ly) and two chairs pulled up on the side
    the face_yaw faces from, each chair facing its table."""
    cafe_table(f.sub(lx, ly, 0.0), umbrella)
    for s in (-1.0, 1.0):
        cx, cy = rel(lx, ly, face_yaw, -82.0, s * 30.0)
        chair(f, cx, cy, face_yaw)
    bump("cafe sets")


def stool(f, lx, ly, yaw=0.0):
    """A counter stool at (lx, ly): round cream seat on a steel post, facing local +x."""
    sf = f.sub(lx, ly, yaw)
    sf.cyl("stool_foot", "steel", 0.0, 0.0, -0.5, 3.0, 20.0)
    sf.cyl("stool_post", "steel", 0.0, 0.0, 3.0, 62.0, 3.0)
    sf.cyl("stool_seat", "clay", 0.0, 0.0, 62.0, 70.0, 21.0)
    bump("stools")


def lamp_post(f, lx, ly):
    """An Italian iron lamp post on the pad top: stepped base, fluted pole with brass
    collars, a warm glowing globe under a conical cap."""
    f.cyl("lamp_base", "metal_dark", lx, ly, -2.0, 10.0, 20.0)
    f.cyl("lamp_plinth", "metal_dark", lx, ly, 10.0, 36.0, 13.0)
    f.cyl("lamp_sleeve", "metal_dark", lx, ly, 36.0, 80.0, 8.0)
    f.cyl("lamp_pole", "metal_dark", lx, ly, 80.0, 340.0, 5.0)
    f.cyl("lamp_collar", "brass", lx, ly, 190.0, 198.0, 7.5)
    f.cyl("lamp_collar", "brass", lx, ly, 330.0, 338.0, 8.5)
    f.ell("lamp_globe", "glow", lx, ly, 372.0, 17.0, 17.0, 19.0)
    f.cone("lamp_cap", "metal_dark", lx, ly, 384.0, 424.0, 30.0)
    f.ell("lamp_finial", "brass", lx, ly, 430.0, 5.0, 5.0, 6.0)
    bump("lamp posts")


def cypress(f, lx, ly):
    """A cypress in a terracotta pot on the pad top: pot and rim, soil, a short trunk under
    a tall dark-green flame of foliage (bottom buried over the trunk top, so no gap)."""
    f.cyl("cyp_pot", "clay", lx, ly, -1.0, 48.0, 54.0)
    f.cyl("cyp_rim", "clay", lx, ly, 44.0, 56.0, 62.0)
    f.cyl("cyp_soil", "soil", lx, ly, 52.0, 58.0, 52.0)
    f.cyl("cyp_trunk", "trunk", lx, ly, 56.0, 120.0, 9.0)
    f.ell("cyp_foliage", "leaf_dark", lx, ly, 330.0, 47.0, 47.0, 245.0)
    f.cone("cyp_tip", "leaf_dark", lx, ly, 540.0, 650.0, 26.0)
    bump("cypress trees")


def olive_tree(f, rng, lx, ly):
    """A small olive tree in a round stone grate on the pad top: pale trunk, three limbs and
    a flattened, gappy crown of leaf clusters over a dark core crop."""
    f.cyl("olive_grate", "stone_dark", lx, ly, -2.0, 6.0, 85.0)
    f.cyl("olive_soil", "soil", lx, ly, 5.0, 11.0, 72.0)
    f.cyl("olive_trunk", "trunk", lx, ly, 10.0, 190.0, 14.0)
    for a in (40.0, 160.0, 280.0):
        bx, by = rel(lx, ly, a, 42.0, 0.0)
        wx, wy = f.world(bx, by)
        f.b.box("olive_limb", "trunk", wx, wy, f.oz + 215.0, 7.0, 7.0, 95.0, yaw=a + f.yaw, pitch=30.0)
    for k in range(6):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(35.0, 105.0)
        cx, cy = rel(lx, ly, a, rr, rng.uniform(-25.0, 25.0))
        f.ell("olive_crown", "leaf", cx, cy, rng.uniform(265.0, 330.0),
              rng.uniform(48.0, 72.0), rng.uniform(42.0, 62.0), rng.uniform(28.0, 40.0),
              yaw=rng.uniform(0.0, 180.0))
    f.ell("olive_core", "leaf_dark", lx, ly, 290.0, 62.0, 62.0, 34.0)
    bump("olive trees")


def festoon(f, lx0, ly0, lx1, ly1, z, sag=55.0, step=240.0):
    """A sagging wire with warm bulbs between two points in frame f (above head height)."""
    ln = math.hypot(lx1 - lx0, ly1 - ly0)
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        wx, wy = f.world(lx0 + (lx1 - lx0) * t, ly0 + (ly1 - ly0) * t)
        pts.append((wx, wy, f.oz + z - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        f.b.bar("fest_wire", "metal_dark", a, c, 1.6)
    for p in pts[1:-1]:
        f.b.ell("fest_bulb", "glow", p[0], p[1], p[2] - 8.0, 3.6, 3.6, 5.0)
    bump("festoon spans")


def wine_glass(f, lx, ly, z0):
    """One wine glass standing on a surface at height z0: stem, foot and a pale bowl."""
    f.cyl("glass_foot", "glass", lx, ly, z0, z0 + 1.2, 3.4)
    f.cyl("glass_stem", "glass", lx, ly, z0, z0 + 8.0, 0.9)
    f.cyl("glass_bowl", "glass", lx, ly, z0 + 8.0, z0 + 19.0, 3.6)
    bump("wine glasses")


def bottle(f, lx, ly, z0, mk="bottle"):
    """One wine bottle standing on a surface at height z0: body, shoulder and neck."""
    f.cyl("bottle_body", mk, lx, ly, z0, z0 + 20.0, 4.2)
    f.cyl("bottle_neck", mk, lx, ly, z0 + 20.0, z0 + 30.0, 1.6)
    bump("wine bottles")


# ------------------------------------------------------------------ the fountain (frame oz = medallion top)
def fountain(f, rng):
    """The central fountain: a round basin (24 arc wall segments so the water shows, coping
    ring on top, water below the rim), a tiered pedestal with two bowls and an urn finial,
    a still centre jet and eight nozzle jets round the lower bowl."""
    R = 330.0
    seg = 2.0 * R * math.sin(math.pi / 24.0) + 4.0
    for k in range(24):
        a = k * 15.0
        x, y = rel(0.0, 0.0, a, R, 0.0)
        f.boxc("fount_wall", "stone_pale", x, y, 27.0, seg, 42.0, 66.0, yaw=a + 90.0)
    for k in range(24):
        a = k * 15.0
        x, y = rel(0.0, 0.0, a, R + 18.0, 0.0)
        f.boxc("fount_coping", "stone_pale", x, y, 66.0, seg + 10.0, 96.0, 14.0, yaw=a + 90.0)
    f.cyl("fount_floor", "stone_dark", 0.0, 0.0, 18.0, 30.0, R - 14.0)
    f.cyl("fount_water", "water", 0.0, 0.0, 38.0, 48.0, R - 16.0)   # edge buried 5 cm in the wall
    f.cyl("fount_ped_foot", "stone_pale", 0.0, 0.0, 44.0, 96.0, 92.0)
    f.cyl("fount_ped_shaft", "stone_pale", 0.0, 0.0, 96.0, 216.0, 40.0)
    f.cyl("fount_bowl_lo", "stone_pale", 0.0, 0.0, 214.0, 232.0, 148.0)
    f.cyl("fount_bowl_lo_rim", "stone_dark", 0.0, 0.0, 232.0, 240.0, 154.0)
    f.cyl("fount_ped_mid", "stone_pale", 0.0, 0.0, 240.0, 316.0, 22.0)
    f.cyl("fount_bowl_hi", "stone_pale", 0.0, 0.0, 314.0, 332.0, 80.0)
    f.ell("fount_urn", "stone_dark", 0.0, 0.0, 344.0, 20.0, 20.0, 22.0)
    f.cyl("fount_jet", "jet", 0.0, 0.0, 352.0, 448.0, 4.5)
    f.ell("fount_spray", "jet", 0.0, 0.0, 452.0, 13.0, 13.0, 9.0)
    for k in range(8):
        a = k * 45.0 + 22.5
        x, y = rel(0.0, 0.0, a, 118.0, 0.0)
        f.ell("fount_nozzle", "jet", x, y, 252.0, 6.0, 6.0, 20.0)
    bump("fountains")


# ------------------------------------------------------------------ gelato terrace (frame f = piazza frame, oz = pad top)
def gelato_terrace(f, rng, name):
    """The gelato terrace along the north edge (+y): raised platform and step, stucco hut
    with a clay roof and lit fascia facing the fountain, serving counter with six pastel
    tubs, a striped awning, stools, a menu board and two cafe tables."""
    tf = f.sub(0.0, 1025.0, 0.0, 0.0)
    tf.box("gel_step", "stone_pale", 0.0, -235.0, -0.5, 9.0, 1850.0, 70.0)
    tf.box("gel_platform", "stone_pale", 0.0, 0.0, -0.5, 18.0, 1800.0, 450.0)
    # hut at the back of the platform (centre ly +105 rel. terrace; front face faces -y)
    tf.box("gel_hut", "stucco", -450.0, 105.0, 18.0, 262.0, 720.0, 240.0)
    tf.box("gel_roof", "clay", -450.0, 105.0, 262.0, 278.0, 800.0, 300.0)
    tf.box("gel_fascia", "black", -450.0, -18.0, 224.0, 260.0, 640.0, 6.0)
    tf.box("gel_fascia_edge", "brass", -450.0, -18.0, 224.0, 232.0, 640.0, 8.0)
    tf.text("gel_sign", name, -450.0, -23.0, 242.0, 30.0, (255, 230, 190), yaw=-90.0)
    tf.box("gel_glowstrip", "glow", -450.0, -16.0, 214.0, 220.0, 680.0, 5.0)
    # serving counter proud of the hut front, with a pale top and six pastel tubs
    tf.box("gel_counter", "stucco", -450.0, -55.0, 18.0, 112.0, 660.0, 70.0)
    tf.box("gel_counter_top", "countertop", -450.0, -52.0, 112.0, 121.0, 690.0, 84.0)
    for i, mk in enumerate(TUB_MATS):
        lx = -450.0 - 250.0 + i * 100.0
        tf.cyl("gel_tub", mk, lx, -52.0, 121.0, 139.0, 26.0, ry=20.0)
        tf.ell("gel_tub_top", mk, lx, -52.0, 140.0, 23.0, 17.0, 4.0)
    tf.box("gel_menu", "black", 30.0, -30.0, 60.0, 190.0, 8.0, 170.0)
    tf.box("gel_menu_frame", "brass", 30.0, -30.0, 56.0, 194.0, 4.0, 180.0)
    for sx in (-830.0, 830.0):
        tf.box("gel_menu_post", "metal_dark", sx, -195.0, 18.0, 120.0, 8.0, 8.0)
    # striped slat awning over the counter front, on steel posts
    n = 16
    sw = 1500.0 / n
    for i in range(n):
        lx = -450.0 - 750.0 + sw * (i + 0.5)
        tf.box("gel_awning_slat", "clay" if i % 2 == 0 else "cream", lx, -105.0, 248.0, 254.0,
               sw - 1.0, 300.0)
    tf.box("gel_awning_fascia", "clay", -450.0, 42.0, 214.0, 248.0, 1500.0, 8.0)
    for sx in (-1150.0, 250.0):
        for sy in (-240.0, 30.0):
            tf.cyl("gel_awning_post", "steel", sx, sy, 18.0, 248.0, 5.0)
    for sy in (-160.0, 30.0):
        stool(tf, -650.0, sy)
        stool(tf, -250.0, sy)
    # two cafe tables on the platform, east end, chairs facing their tables
    cafe_set(tf.sub(0.0, 0.0, 0.0, 18.0), 430.0, -60.0, 180.0)
    cafe_set(tf.sub(0.0, 0.0, 0.0, 18.0), 700.0, 90.0, -90.0)
    tf.light("gel_light", -450.0, -80.0, 230.0, 220.0, 1100.0, (255, 214, 170))
    bump("gelato terraces")


# ------------------------------------------------------------------ wine bar terrace (frame f = piazza frame, oz = pad top)
def wine_terrace(f, rng, name):
    """The enoteca terrace along the south edge (-y): raised platform and step under a
    pergola with festoon lights, back-bar shelves with bottle rows and a lit name fascia,
    a long counter with glasses and stools facing the bartender, barrels and high tables."""
    tf = f.sub(150.0, -1025.0, 0.0, 0.0)
    tf.box("wine_step", "stone_pale", 0.0, 235.0, -0.5, 9.0, 1750.0, 70.0)
    tf.box("wine_platform", "stone_pale", 0.0, 0.0, -0.5, 18.0, 1700.0, 450.0)
    # pergola: four posts, side beams and slats over the whole terrace
    for sx in (-800.0, 800.0):
        for sy in (-200.0, 200.0):
            tf.box("wine_post", "metal_dark", sx, sy, 18.0, 292.0, 14.0, 14.0)
    for sy in (-200.0, 200.0):
        tf.box("wine_beam", "metal_dark", 0.0, sy, 292.0, 306.0, 1680.0, 16.0)
    for i in range(11):
        lx = -750.0 + i * 150.0
        tf.box("wine_slat", "cream", lx, 0.0, 306.0, 312.0, 60.0, 460.0)
    festoon(tf, -800.0, 185.0, 800.0, 185.0, 288.0)
    festoon(tf, -800.0, -185.0, 800.0, -185.0, 288.0)
    # back bar at the south edge: cabinet, three shelves with bottle rows, lit fascia on top
    tf.box("wine_backbar", "black", -250.0, -175.0, 18.0, 206.0, 1150.0, 60.0)
    for sz in (96.0, 146.0, 196.0):
        tf.box("wine_shelf", "countertop", -250.0, -138.0, sz - 5.0, sz, 1100.0, 24.0)
        for k in range(9):
            bx = -250.0 - 480.0 + k * 120.0
            bottle(tf, bx, -138.0, sz, mk="bottle" if k % 3 else "amber")
    tf.box("wine_fascia", "black", -250.0, -142.0, 218.0, 254.0, 1150.0, 6.0)
    tf.box("wine_fascia_edge", "brass", -250.0, -142.0, 218.0, 226.0, 1150.0, 8.0)
    tf.text("wine_sign", name, -250.0, -137.0, 236.0, 30.0, (255, 230, 190), yaw=90.0)
    tf.box("wine_glowstrip", "glow", -250.0, -140.0, 208.0, 214.0, 1150.0, 4.0)
    # long counter between the back bar and the fountain, stools facing the bartender (-y)
    tf.box("wine_counter", "black", -250.0, -45.0, 18.0, 108.0, 1150.0, 64.0)
    tf.box("wine_counter_top", "countertop", -250.0, -42.0, 108.0, 117.0, 1200.0, 84.0)
    for k in range(4):
        stool(tf, -250.0 - 360.0 + k * 240.0, 55.0)
    for gx in (-700.0, -480.0, -260.0, -40.0, 180.0):
        wine_glass(tf, gx, -42.0, 117.0)
    bottle(tf, 320.0, -42.0, 117.0)
    # barrels at the east end of the platform, banded, one carrying a bottle and glasses
    for i, (bx, by) in enumerate(((620.0, -120.0), (620.0, 40.0), (730.0, -40.0))):
        tf.cyl("barrel", "barrel", bx, by, 18.0, 103.0, 34.0)
        for bz in (34.0, 62.0, 90.0):
            tf.cyl("barrel_band", "metal_dark", bx, by, bz, bz + 5.0, 35.5)
        if i == 0:
            bottle(tf, bx, by, 103.0)
            wine_glass(tf, bx + 16.0, by + 8.0, 103.0)
            wine_glass(tf, bx - 14.0, by - 10.0, 103.0)
    # two high tables with glasses on the west end
    for (tx, ty) in ((-680.0, 60.0), (-680.0, -110.0)):
        tf.cyl("high_stem", "metal_dark", tx, ty, 18.0, 104.0, 3.5)
        tf.cyl("high_foot", "metal_dark", tx, ty, 17.5, 21.0, 26.0)
        tf.cyl("high_top", "countertop", tx, ty, 104.0, 109.0, 40.0)
        wine_glass(tf, tx + 14.0, ty - 8.0, 109.0)
        wine_glass(tf, tx - 12.0, ty + 12.0, 109.0)
        stool(tf, tx + 62.0, ty, yaw=180.0)
        stool(tf, tx - 62.0, ty, yaw=0.0)
    tf.light("wine_light", -250.0, -80.0, 260.0, 220.0, 1100.0, (255, 212, 160))
    bump("wine bar terraces")


# ------------------------------------------------------------------ entrance sign (frame f = piazza frame, oz = pad top)
def entrance_sign(f, name):
    """The lit piazza-name sign at the west entrance: two stone pylons, a black board with a
    brass lower edge and the invented name proud of its west face (the middle of the west
    edge stays open for people to walk in)."""
    for sy in (-230.0, 230.0):
        f.box("gate_pylon", "stone_pale", -1245.0, sy, -1.0, 300.0, 70.0, 70.0)
        f.box("gate_cap", "stone_dark", -1245.0, sy, 300.0, 316.0, 84.0, 84.0)
        f.ell("gate_globe", "glow", -1245.0, sy, 332.0, 15.0, 15.0, 15.0)
    f.box("gate_board", "black", -1245.0, 0.0, 176.0, 252.0, 10.0, 420.0)
    f.box("gate_edge", "brass", -1245.0, 0.0, 176.0, 186.0, 13.0, 420.0)
    f.text("gate_name", name, -1253.0, 0.0, 214.0, 26.0, (255, 228, 188), yaw=180.0)
    bump("entrance signs")


# ------------------------------------------------------------------ one piazza
def build_piazza(b, cx, cy, gz, foot, rng, idx):
    """The whole piazza on its pad. f's oz is the flag top (gz + 12); terraces, trees, lamps
    and sign all stand on it, benches on the medallion top (+1.2), the fountain on the inner
    disc top (+2.5)."""
    half = SITE / 2.0
    pt = gz + 12.0
    f = Frame(b, cx, cy, pt, 0.0)
    # structural slab reaching past the lowest ground sample, then individual flags on it
    f.box("deck_slab", "stone_pale", 0.0, 0.0, (foot - pt) - 20.0, -3.5, SITE, SITE)
    flag = 200.0
    nx = int(round(SITE / flag))
    fx = SITE / nx
    for i in range(nx):
        for j in range(nx):
            lx = -half + fx * (i + 0.5)
            ly = -half + fx * (j + 0.5)
            f.box("flag", "pave", lx, ly, -4.0, 0.0, fx - 3.0, fx - 3.0)
    bump("paving flags", nx * nx)
    # darker stone border band just inside the pad edge (top 1.5 over the flags: no flicker)
    for (lx, ly, sx, sy) in ((0.0, half - 40.0, SITE - 60.0, 80.0), (0.0, -half + 40.0, SITE - 60.0, 80.0),
                             (half - 40.0, 0.0, 80.0, SITE - 60.0), (-half + 40.0, 0.0, 80.0, SITE - 60.0)):
        f.box("pad_border", "stone_dark", lx, ly, -0.5, 1.5, sx, sy)
    # stepped medallion discs round the fountain (tops +1.2 and +2.5 over the flags)
    f.cyl("medallion", "stone_pale", 0.0, 0.0, -0.5, 1.2, 820.0)
    f.cyl("medallion_in", "stone_dark", 0.0, 0.0, 1.2, 2.5, 440.0)
    fountain(f.sub(0.0, 0.0, z=2.5), rng)
    f.light("fountain_light", 0.0, 0.0, 420.0, 260.0, 1200.0, (205, 228, 255))
    # eight benches facing the fountain on the medallion (support +1.2; bench faces +x, so
    # its sub yaw points it at the centre)
    for k in range(8):
        a = k * 45.0 + 22.5
        x, y = rel(0.0, 0.0, a, 610.0, 0.0)
        bench(f.sub(x, y, a + 180.0, 1.2), 0.0, 0.0, 0.0)
    # the two terraces: gelato north, wine bar south
    gelato_terrace(f, rng, GELATO_NAMES[idx % len(GELATO_NAMES)])
    wine_terrace(f, rng, WINE_NAMES[idx % len(WINE_NAMES)])
    # cafe sets on the east and west edges, chairs facing their tables (one umbrella east)
    cafe_set(f, 1025.0, -520.0, 180.0, umbrella=True)
    cafe_set(f, 1025.0, 520.0, 180.0)
    cafe_set(f, -1025.0, 520.0, 0.0)
    cafe_set(f, -1025.0, -520.0, 0.0)
    # cypress trees in terracotta pots at the four corners, olive trees mid-east/west clear
    # of the cafe sets
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            cypress(f, sx * 1120.0, sy * 1120.0)
    olive_tree(f, rng, 1080.0, 120.0)
    olive_tree(f, rng, -1080.0, -120.0)
    # four iron lamp posts flanking the east and west edges (clear of terraces and corners)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            lamp_post(f, sx * 1150.0, sy * 720.0)
    # the lit name sign at the west entrance
    entrance_sign(f, PIAZZA_NAMES[idx % len(PIAZZA_NAMES)])
    bump("piazzas", 1)
    return f


def try_site(b, clear, block, cx, cy, rng, idx):
    """Try (cx, cy) as a piazza site on this block. Returns True when built and claimed."""
    x0, x1, y0, y1 = OP.block(block)
    half = SITE / 2.0
    if cx - half < x0 + EDGE_IN or cx + half > x1 - EDGE_IN or cy - half < y0 + EDGE_IN or cy + half > y1 - EDGE_IN:
        return False
    for qx, qy in ((cx - half, cy - half), (cx + half, cy - half), (cx - half, cy + half),
                   (cx + half, cy + half), (cx, cy)):
        if keepout(qx, qy):
            log("skip %s: candidate (%d, %d) inside the River Walk keep-out" % (block, cx, cy))
            return False
    pts = [(cx - half + 60.0, cy - half + 60.0), (cx + half - 60.0, cy - half + 60.0),
           (cx - half + 60.0, cy + half - 60.0), (cx + half - 60.0, cy + half - 60.0),
           (cx, cy), (cx, cy - half + 60.0), (cx, cy + half - 60.0),
           (cx - half + 60.0, cy), (cx + half - 60.0, cy)]
    zs = []
    for (qx, qy) in pts:
        z = clear.ground(qx, qy)
        if z is None or abs(z - WATER_Z) <= WATER_TOL:
            log("skip %s: candidate (%d, %d) has no land (water or nothing under it)" % (block, cx, cy))
            return False
        zs.append(z)
    if max(zs) - min(zs) > FLAT_TOL:
        log("skip %s: candidate (%d, %d) ground varies %.0f cm over limit %.0f" %
            (block, cx, cy, max(zs) - min(zs), FLAT_TOL))
        return False
    gz, foot = max(zs), min(zs) - 100.0
    top = gz + 12.0 + BUILD_H
    if not clear.is_clear(cx - half, cx + half, cy - half, cy + half, foot, top,
                          what="italian piazza %s (%s)" % (block, PIAZZA_NAMES[idx % len(PIAZZA_NAMES)])):
        return False
    local = Batch()
    snap = dict(COUNT)
    try:
        build_piazza(local, cx, cy, gz, foot, rng, idx)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log("piazza FAILED on %s, nothing from it kept: %s\n%s" % (block, e, traceback.format_exc()[-1200:]))
        SKIPPED.append("piazza %s (build error)" % block)
        return False
    clear.claim(cx - half, cx + half, cy - half, cy + half, foot, top)
    b.merge(local)
    log("built %s on %s at (%d, %d, pad %d)" %
        (PIAZZA_NAMES[idx % len(PIAZZA_NAMES)], block, cx, cy, gz + 12.0))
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
    make_materials()            # own materials first: a failure stops the run before anything is destroyed
    destroy_own()
    clear = CC.Clearance(own_prefix=P, log=log)
    built = []                  # (block, cx, cy)

    try:
        centre = DP.DISTRICTS[THEME]["centre"]
    except Exception:  # noqa: BLE001
        centre = (-30000.0, -85500.0)
    try:
        blocks = DP.theme_blocks(THEME)
    except Exception as e:  # noqa: BLE001
        log("skip oldtown blocks: %s" % e)
        blocks = []

    def _dist(block):
        x0, x1, y0, y1 = OP.block(block)
        return math.hypot((x0 + x1) / 2.0 - centre[0], (y0 + y1) / 2.0 - centre[1])

    # nearest the district centre first: that is where Old Town puts its square-like blocks
    for block in sorted(blocks, key=_dist):
        if len(built) >= MAX_PIAZZAS:
            break
        rng = random.Random(OP.seed("pipx-" + block))
        idx = len(built)
        x0, x1, y0, y1 = OP.block(block)
        bcx, bcy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        for (ox, oy) in CANDIDATES:
            if try_site(B, clear, block, bcx + ox, bcy + oy, rng, idx):
                built.append((block, bcx + ox, bcy + oy))
                log("oldtown: piazza placed on %s (%d/%d)" % (block, len(built), MAX_PIAZZAS))
                break
        else:
            log("oldtown: no clear piazza site on %s" % block)

    B.flush()
    log("piazzas built: %d/%d %s" %
        (len(built), MAX_PIAZZAS,
         ", ".join("%s (%s)" % (PIAZZA_NAMES[i % len(PIAZZA_NAMES)], blk) for i, (blk, _, _) in enumerate(built))
         or "none"))
    log("placed: " + ", ".join("%s %s" % (k, v) for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + "; spots not clear: %d" % clear.skipped)
    if not built:
        log("ERROR: no piazza built at all (every oldtown block was blocked, steep or water)")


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
