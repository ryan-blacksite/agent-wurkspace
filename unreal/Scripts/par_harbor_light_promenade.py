"""1063. par_harbor_light_promenade (prefix phlpx_, folder City/Paradise/HarborLights).

SWARM.md table row 1063, word for word:
"| 1063 | `par_harbor_light_promenade` | Harbor light promenade: a lit harbor walk with
light art, kiosks and benches | `phlpx_` | `City/Paradise/HarborLights` |  | open |"

Governing text read in full: unreal/Jobs/RULES.md (the two rules, the style of an
existing script, and the City build-out rules at the end: additions only, one
city_clear.Clearance before every piece, stand on clear.ground(x, y), skip and log
where blocked, stay in your job's places), and the row above in SWARM.md. Structure
copied from the finished scripts par_light_tunnel_walks.py (Batch/Frame, entry
signs, uplights) and par_marina_boardwalk.py (own flat materials in the job folder,
festoon strands, kiosk/cart counters).

What it builds: a lit harbor promenade in 12 m segments along the existing harbor
decks (tower_city_bay.shore: west bank x 5600..6500, north bank y 5600..6500,
south bank y -9900..-9000, deck top z -3700, promenade paving top about -3698.6).
The walk strip is 6.5 m wide, kept landward of the coping and railing so nothing
touches them. Each segment that passes its checks gets:
- a pale stone path inlay with dark cross bands and two glowing edge strips
  (aqua and amber alternating down the walk);
- one light arch across the walk at the segment centre: dark posts with brass
  collars and a dotted arc of warm/amber glow globes, uplights at its feet, and a
  small shadowless warm point light at the crown;
- one light-art sculpture on the landward side, rotating through three types with
  the segment number: a glowing orb on a stem with four satellite orbs, a twisted
  ribbon stack of lit slats on a stone plinth, and a halo ring of globes on legs;
- two slat benches on the water side facing the water;
- a stone planter with shrubs on alternate segments and a litter bin on every
  segment;
- a sagging festoon strand of bulbs between this arch crown and the previous
  segment's, when the previous segment on the same run was built and the strand
  corridor is clear;
- every fourth built segment, a serving kiosk on the landward side in place of the
  planter: stone plinth, glass-and-stone walls, counter with a lit strip, back
  cabinet and shelves with bottles, a pergola canopy with a lit name sign
  ("HARBOR GLOW TEA" / "TIDE LIGHT JUICE", invented names), a menu board, two
  stools and one warm point light. Tea kiosks carry urns, cups and a pastry case;
  juice kiosks carry bottles and a crate of oranges.
The first and last built segments of the west run carry a hanging
"HARBOR LIGHT PROMENADE" sign under the arch, facing along the walk.

Where (found at run time, nothing guessed in advance): three candidate runs along
the decks, centreline traced with city_clear: the west bank (x 6050, y -8400
running north, yaw 90), the north bank (y 6050, x -2000 running east, yaw 0) and
the south bank (y -9475, x 7600 running east, yaw 0). A segment is built only when
every ground sample (centre and four corners, traced from just above the deck at
z -2500) lands on the flat dry deck band (z -3720..-3660, within 30 cm of the
centre), no sample is inside the River Walk keep-out (rw_keepout), and the whole
segment box (gz-5 .. gz+445) is clear under city_clear.Clearance(own_prefix=
"phlpx_", allow_water=True). allow_water=True is needed because city_clear's bay
water plan rectangle (x >= 6500, all y) covers the south bank deck; the traced
deck-band samples are the real water guard (open water traces at -3750 and fails).
The festoon corridor between arch crowns is checked the same way. Blocked
segments are skipped whole and logged; the run caps are 10 west + 4 north + 6
south, at most 18 built in all, and at most 24 point lights.

Rules kept: additions only. At the start it destroys only actors whose label
starts with phlpx_, and nothing else; it never moves, hides, re-materials or
deletes anything it did not make, and there are no "Removes" actors. Existing
materials are loaded and checked before anything is destroyed, so a missing
material stops the run with the old build intact. New materials are flat colours
only, created in this job's own folder /Game/City/Paradise/HarborLights (three
emissive glow tones, pale paver, dark soil, shrub green, fruit orange). Repeated
parts are instanced, one ISM actor per part/material/mesh. No people, no real
brands, no browns, point lights cast no shadows, nothing over the water, nothing
in the tower or office areas, and no piece stands on a guessed height.

Run in the live editor (PC session only):
    py "Scripts/par_harbor_light_promenade.py"
Log: par_harbor_light_promenade.txt next to this script. Never saves. Safe to re-run.
Units are cm, z is up. Deck top z -3700, water z -3750.
Model: Muse Ember 1.1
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
import rw_keepout as RWK  # noqa: E402 -- import-safe: the audit only runs as __main__

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "phlpx_"
FOLDER = "City/Paradise/HarborLights"
GAME = "/Game/City/Paradise/HarborLights"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

TRACE_TOP = -2500.0        # ground traces start just above the deck, never from the sky
DECK_BAND = (-3720.0, -3660.0)   # dry harbor deck (top about -3700); water traces -3750
GROUND_TOL = 30.0          # corner samples must sit this close to the centre height
SEG = 1200.0               # segment length along the walk
STRIP_HALF = 325.0         # walk strip half width (6.5 m), inside the coping/railing
ARCH_HALF = 290.0
ARCH_POST_TOP = 300.0
ARCH_CROWN = 392.0
MAX_SEGMENTS = 18
MAX_LIGHTS = 24
SEG_TOP = 445.0            # segment clearance box top over the deck

# Candidate runs: (name, centreline start x, y, yaw deg, land_sign, segments, built cap).
# land_sign is +1 when land is at local +ly, -1 when land is at local -ly (water is the other side).
# West bank: x 5600..6500 deck, water east (local -ly at yaw 90), land west (+ly).
# North bank: y 5600..6500 deck, water north (+y = +ly), land south (-ly).
# South bank: y -9900..-9000 deck, water north (+y = +ly), land south (-ly).
RUNS = (
    ("west", 6050.0, -8400.0, 90.0, 1, 13, 10),
    ("north", -2000.0, 6050.0, 0.0, -1, 6, 4),
    ("south", 7600.0, -9475.0, 0.0, -1, 13, 6),
)

KIOSK_NAMES = ("HARBOR GLOW TEA", "TIDE LIGHT JUICE")
ENTRY_TEXT = "HARBOR LIGHT PROMENADE"

# Existing materials only (every path checked under unreal/Content on this branch).
REUSED = {
    "stone": "/Game/City/Plazas/M_PLZ_Stone",
    "white": "/Game/City/Plazas/M_PLZ_White",
    "darkstone": "/Game/City/Plazas/M_PLZ_StoneDark",
    "blackmetal": "/Game/Bay/ParkDetail/M_ParkX_BlackMetal",
    "benchslat": "/Game/Bay/ParkDetail/M_ParkX_BenchSlat",
    "steel": "/Game/City/StreetLife/M_Lifex_BrushedSteel",
    "brass": "/Game/City/Storefronts/M_SF_BrassGold",
    "glass": "/Game/City/Storefronts/M_SF_Glass",
    "planter": "/Game/City/StreetLife/M_Lifex_PlanterStone",
    "cream": "/Game/City/StreetLife/M_Lifex_UmbCream",
    "teal": "/Game/City/StreetLife/M_Lifex_AwningTeal",
    "wire": "/Game/City/StreetLife/M_Lifex_Wire",
    "lens": "/Game/City/StreetLife/M_Lifex_UplightLens",
}

# Own flat materials in this job's folder: (key, name, rgb, rough, metal, emissive scale).
OWN_MATS = (
    ("glow_aqua", "M_Phlpx_GlowAqua", (0.20, 0.85, 0.80), 0.35, 0.0, 2.4),
    ("glow_amber", "M_Phlpx_GlowAmber", (1.0, 0.60, 0.20), 0.35, 0.0, 2.4),
    ("glow_violet", "M_Phlpx_GlowViolet", (0.52, 0.34, 1.0), 0.35, 0.0, 2.0),
    ("paverlight", "M_Phlpx_PaverLight", (0.74, 0.72, 0.67), 0.9, 0.0, 0.0),
    ("soildark", "M_Phlpx_SoilDark", (0.15, 0.17, 0.14), 1.0, 0.0, 0.0),
    ("shrubgreen", "M_Phlpx_ShrubGreen", (0.16, 0.36, 0.17), 0.95, 0.0, 0.0),
    ("orange", "M_Phlpx_Orange", (0.74, 0.32, 0.05), 0.55, 0.0, 0.0),
)

NO_SHADOW = ("glow", "glass", "wire", "lens")

L = []
CNT = {}
M = {}
SEQ = {"text": 0, "light": 0}


def log(msg):
    L.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    CNT[key] = CNT.get(key, 0) + n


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
    """A flat material in this job's folder, loaded if it exists (the par_marina_boardwalk recipe)."""
    path = "%s/%s" % (GAME, name)
    m = unreal.load_asset(path) if eal.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, GAME, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError("could not create material %s" % path)
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as ex:  # noqa: BLE001
        log("material %s: used_with_instanced_static_meshes not set (%s)" % (name, ex))
    mel.connect_material_property(_const3(m, rgb), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(_const(m, rough), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(_const(m, metal), "", MP.MP_METALLIC)
    if emit:
        mel.connect_material_property(_const3(m, (rgb[0] * emit, rgb[1] * emit, rgb[2] * emit)), "",
                                      MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def load_materials():
    """Existing materials are checked first; a missing one stops the run BEFORE anything is destroyed."""
    for key, path in REUSED.items():
        if not eal.does_asset_exist(path):
            raise RuntimeError("material path missing on main: %s (key %s)" % (path, key))
        mat = unreal.load_asset(path)
        if mat is None:
            raise RuntimeError("material did not load: %s (key %s)" % (path, key))
        M[key] = mat
    for key, name, rgb, rough, metal, emit in OWN_MATS:
        M[key] = make_mat(name, rgb, rough=rough, metal=metal, emit=emit)
    log("materials: %d existing assets loaded, %d made in %s" % (len(REUSED), len(OWN_MATS), GAME))


# ------------------------------------------------------------------ instancing
def _xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(float(sx), float(sy), float(sz)))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh) if isinstance(mesh, str) else mesh
    if sm is None:
        raise RuntimeError("mesh for %s did not load: %s" % (label, mesh))
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a phlpx_ actor to clean up next run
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
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():  # Map Check: ISM use flagged, or it warns the material is missing
        if _m is not None:
            base = _m.get_base_material()
            if base is not None and base.get_path_name() not in _flagged:
                _flagged.add(base.get_path_name())
                try:
                    mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                except Exception as ex:  # noqa: BLE001
                    log("  note: ISM usage not flagged on %s: %s" % (base.get_name(), ex))
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


def mesh_tag(mesh):
    name = mesh if isinstance(mesh, str) else mesh.get_name()
    return name.rstrip("/").rsplit("/", 1)[-1]


class Batch:
    """Queues instances by (part key, mesh, material key), plus text signs and point lights."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, key, mesh, mk, t, shadow):
        self.q.setdefault((key, mesh, mk), [mesh, None if mk is None else M[mk], [], shadow])[2].append(t)

    def mesh(self, key, mesh, mk, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None, shadow=None):
        if shadow is None:
            shadow = not any(w in (mk or "") for w in NO_SHADOW)
        self._put(key, mesh, mk, _xform(x, y, z, yaw, pitch, roll, sx, sy if sy is not None else sx,
                                        sz if sz is not None else sx), shadow)

    def box(self, key, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, shadow=None):
        """A box centred at (x, y, z) with full sizes along its turned axes."""
        if min(sx, sy, sz) < 0.4:
            bump("degenerate_skipped")
            return
        self.mesh(key, CUBE, mk, x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0, shadow)

    def cyl(self, key, mk, x, y, zc, length, r, yaw=0.0, ry=None, shadow=None):
        """A cylinder centred on (x, y, zc), its axis along local z before the turn."""
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.4:
            bump("degenerate_skipped")
            return
        self.mesh(key, CYL, mk, x, y, zc, yaw, 0.0, 0.0, r / 50.0, ry / 50.0, length / 100.0, shadow)

    def ell(self, key, mk, x, y, z, rx, ry, rz, yaw=0.0, shadow=None):
        if min(rx, ry, rz) < 0.3:
            bump("degenerate_skipped")
            return
        self.mesh(key, SPHERE, mk, x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0, shadow)

    def text(self, label, txt, x, y, z, yaw, size, rgb):
        self.texts.append((label, txt, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        if len(self.lights) >= MAX_LIGHTS:
            return
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def flush(self):
        n = 0
        for (key, mesh, mk), (_, mat, ts, shadow) in sorted(self.q.items(), key=lambda kv: str(kv[0])):
            if not ts:
                continue
            ism_actor("%s_%s_%s" % (key, mk or "own", mesh_tag(mesh)), mesh, mat, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log("instanced %d pieces in %d actors; %d signs; %d lights" % (n, len(self.q), len(self.texts), len(self.lights)))
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, txt, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor); yaw is the way the sign faces (the face normal)."""
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                   unreal.Rotator(roll=0.0, pitch=0.0, yaw=float(yaw)))
    c = a.text_render
    try:
        c.set_editor_property("text", txt)
    except Exception:  # noqa: BLE001
        c.set_text(txt)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as ex:  # noqa: BLE001
        log("  text alignment not set for %s: %s" % (label, ex))
    try:
        c.set_editor_property("text_material", unreal.load_asset("/Game/City/Storefronts/M_SF_Text"))
    except Exception as ex:  # noqa: BLE001
        log("  text material not set for %s: %s" % (label, ex))
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + "%s_%d" % (label, SEQ["text"]))
    SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if CNT.get("lights", 0) >= MAX_LIGHTS:
        return
    a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + "%s_%d" % (label, SEQ["light"]))
    SEQ["light"] += 1
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


def rot_aabb(cx, cy, yaw, hx, hy):
    """Axis-aligned box (x0, x1, y0, y1) covering a hx-by-hy half-size rect at (cx, cy) turned yaw."""
    xs, ys = [], []
    for lx in (-hx, hx):
        for ly in (-hy, hy):
            x, y = rel(cx, cy, yaw, lx, ly)
            xs.append(x)
            ys.append(y)
    return min(xs), max(xs), min(ys), max(ys)


class Frame:
    """A local frame: lx forward along the walk, ly across (landward is land_sign * +ly), z up from oz."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, key, mk, lx, ly, z0, z1, sx, sy, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.box(key, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw)

    def cyl(self, key, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(key, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, ry)

    def ell(self, key, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(key, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def text(self, label, txt, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, txt, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)


# ------------------------------------------------------------------ small pieces
def uplight(f, lx, ly):
    """A small ground uplight: black base, brass rim, emissive lens (top z 34)."""
    f.cyl("uplight_base", "blackmetal", lx, ly, 0.0, 24.0, 9.0)
    f.cyl("uplight_rim", "brass", lx, ly, 22.0, 26.0, 10.0)
    f.box("uplight_lens", "lens", lx, ly, 26.0, 34.0, 12.0, 12.0)
    bump("uplights")


def bench(f, lx, ly_c, wd):
    """A slat bench centred at (lx, ly_c), facing water direction wd in ly (+1/-1):
    three seat slats, black legs, two back posts and two back slats on the landward side."""
    for off in (-17.0, 0.0, 17.0):
        f.box("bench_seat", "benchslat", lx, ly_c + off, 44.0, 50.0, 180.0, 13.0)
    for dx in (-72.0, 72.0):
        for off in (-19.0, 19.0):
            f.box("bench_leg", "blackmetal", lx + dx, ly_c + off, 0.0, 44.0, 7.0, 7.0)
        f.box("bench_post", "blackmetal", lx + dx, ly_c - wd * 26.0, 44.0, 94.0, 7.0, 7.0)
    for z0 in (66.0, 82.0):
        f.box("bench_back", "benchslat", lx, ly_c - wd * 28.0, z0, z0 + 11.0, 180.0, 5.0)
    bump("benches")


def planter(f, lx, ly):
    """A stone planter with soil and three shrub clumps, standing on the deck (z 0)."""
    f.box("planter", "planter", lx, ly, 0.0, 54.0, 150.0, 52.0)
    f.box("planter_rim", "blackmetal", lx, ly, 54.0, 61.0, 162.0, 60.0)
    f.box("planter_soil", "soildark", lx, ly, 59.0, 65.0, 136.0, 38.0)
    for dx, dz, rx in ((-45.0, 88.0, 28.0), (0.0, 98.0, 34.0), (45.0, 88.0, 28.0)):
        f.ell("planter_shrub", "shrubgreen", lx + dx, ly, dz, rx, 20.0, 24.0)
    bump("planters")


def litter_bin(f, lx, ly):
    f.cyl("bin_body", "blackmetal", lx, ly, 0.0, 68.0, 17.0)
    f.cyl("bin_rim", "steel", lx, ly, 68.0, 75.0, 18.5)
    f.cyl("bin_top", "soildark", lx, ly, 75.0, 78.0, 13.0)
    bump("bins")


def arch(f):
    """One light arch at the segment centre: base plates, dark posts with brass/steel
    collars, and a dotted arc of glow globes (every globe on the ellipse, larger every
    fourth) from post top to post top through the crown. Uplights at the feet, diagonal."""
    for s in (-1, 1):
        f.box("arch_plate", "darkstone", 0.0, s * ARCH_HALF, 0.0, 6.0, 52.0, 52.0)
        f.box("arch_post", "blackmetal", 0.0, s * ARCH_HALF, 6.0, ARCH_POST_TOP, 13.0, 13.0)
        f.cyl("arch_collar", "brass", 0.0, s * ARCH_HALF, 252.0, 264.0, 9.0)
        f.cyl("arch_collar", "steel", 0.0, s * ARCH_HALF, 272.0, 278.0, 8.0)
    for k in range(25):
        th = math.pi * k / 24.0
        ly = ARCH_HALF * math.cos(th)
        z = ARCH_POST_TOP + (ARCH_CROWN - ARCH_POST_TOP) * math.sin(th)
        r = 9.5 if k % 4 == 0 else 6.0
        mk = "glow_aqua" if k % 2 == 0 else "glow_amber"
        f.ell("arch_globe", mk, 0.0, ly, z, r, r, r)
    uplight(f, 70.0, 312.0)
    uplight(f, -70.0, -312.0)
    bump("arches")


def sculpture(f, kind, glow_mk, land_sign):
    """One light-art sculpture at lx +185 on the landward side: orb, ribbon twist or halo ring."""
    lx = 185.0
    cy = land_sign * 235.0
    if kind == 0:
        f.cyl("orb_plinth", "darkstone", lx, cy, 0.0, 14.0, 44.0)
        f.cyl("orb_stem", "darkstone", lx, cy, 14.0, 82.0, 30.0)
        f.cyl("orb_cap", "blackmetal", lx, cy, 82.0, 90.0, 36.0)
        f.cyl("orb_rod", "steel", lx, cy, 90.0, 152.0, 4.0)
        f.ell("orb", glow_mk, lx, cy, 192.0, 40.0, 40.0, 40.0)
        other = "glow_amber" if glow_mk == "glow_aqua" else "glow_aqua"
        for dx, dy in ((70.0, 0.0), (-70.0, 0.0), (0.0, 70.0), (0.0, -70.0)):
            f.ell("orb_orbit", other, lx + dx, cy + dy, 192.0, 8.0, 8.0, 8.0)
    elif kind == 1:
        f.box("ribbon_plinth", "darkstone", lx, cy, 0.0, 30.0, 130.0, 72.0)
        f.cyl("ribbon_spine", "steel", lx, cy, 30.0, 240.0, 3.5)
        for i in range(7):
            mk = "glow_aqua" if i % 2 == 0 else "glow_violet"
            f.box("ribbon_slat", mk, lx, cy, 34.0 + i * 30.0, 58.0 + i * 30.0, 118.0, 13.0, yaw=i * 24.0)
        f.ell("ribbon_top", glow_mk, lx, cy, 246.0, 9.0, 9.0, 9.0)
    else:
        for s in (-1, 1):
            f.box("halo_leg", "blackmetal", lx, cy + s * 52.0, 0.0, 150.0, 10.0, 10.0)
            f.box("halo_foot", "darkstone", lx, cy + s * 52.0, 0.0, 8.0, 26.0, 26.0)
        for k in range(12):
            a = 2.0 * math.pi * k / 12.0
            ly = cy + 78.0 * math.cos(a)
            z = 208.0 + 78.0 * math.sin(a)
            mk = glow_mk if k % 2 == 0 else "glow_violet"
            f.ell("halo_globe", mk, lx, ly, z, 9.0, 9.0, 9.0)
        f.ell("halo_core", glow_mk, lx, cy, 208.0, 12.0, 12.0, 12.0)
    bump("sculptures")


def bottle(f, lx, ly, z_top):
    """A necked glass bottle standing on z_top."""
    f.cyl("bottle", "glass", lx, ly, z_top, z_top + 22.0, 5.0)
    f.cyl("bottle_neck", "glass", lx, ly, z_top + 22.0, z_top + 29.0, 2.0)


def kiosk(f, land_sign, kiosk_no):
    """A serving kiosk centred lx -265 on the landward side, front facing the walk centre
    (front direction -land_sign in ly). Tea (even) or juice (odd) stock, lit name sign,
    menu board, pergola canopy with slats, two stools on the path inlay."""
    L = land_sign
    name = KIOSK_NAMES[kiosk_no % 2]
    menu = "TEA - BROTH - RICE" if kiosk_no % 2 == 0 else "CITRUS - BAY - FRESH"
    kx = -265.0
    text_yaw = -90.0 * L   # face normal: local -L * (+ly) turned by the frame yaw
    f.box("kiosk_plinth", "stone", kx, L * 215.0, 0.0, 8.0, 470.0, 220.0)
    f.box("kiosk_floor", "paverlight", kx, L * 215.0, 8.0, 13.0, 450.0, 200.0)
    # Back wall: stone below, glass above; side walls the same.
    f.box("kiosk_back", "stone", kx, L * 315.0, 13.0, 108.0, 460.0, 10.0)
    f.box("kiosk_back_glass", "glass", kx, L * 315.0, 108.0, 222.0, 460.0, 6.0)
    for sx in (-225.0, 225.0):
        f.box("kiosk_side", "stone", kx + sx, L * 215.0, 13.0, 92.0, 10.0, 200.0)
        f.box("kiosk_side_glass", "glass", kx + sx, L * 215.0, 92.0, 222.0, 4.0, 200.0)
    # Counter with stone top and a lit strip proud of its front face; menu board below the strip.
    f.box("kiosk_counter", "blackmetal", kx, L * 143.0, 13.0, 96.0, 420.0, 56.0)
    f.box("kiosk_top", "white", kx, L * 140.0, 96.0, 105.0, 445.0, 74.0)
    f.box("kiosk_strip", "glow_amber", kx, L * 111.0, 87.0, 95.0, 400.0, 10.0)
    f.box("kiosk_menu", "blackmetal", kx + 140.0, L * 111.0, 28.0, 86.0, 130.0, 10.0)
    f.text("kiosk_menu", menu, kx + 140.0, L * 102.0, 57.0, 10.0, (255, 214, 160), yaw=text_yaw)
    # Back cabinet with jars, and two bottle shelves on brackets over it.
    f.box("kiosk_cabinet", "white", kx, L * 278.0, 13.0, 80.0, 400.0, 44.0)
    f.box("kiosk_cabinet_top", "stone", kx, L * 276.0, 80.0, 87.0, 420.0, 54.0)
    for i in range(5):
        f.cyl("kiosk_jar", "glass", kx - 140.0 + i * 70.0, L * 278.0, 87.0, 103.0, 6.0)
    for z_top in (133.0, 173.0):
        f.box("kiosk_shelf", "white", kx, L * 292.0, z_top - 5.0, z_top, 380.0, 30.0)
        for dx in (-150.0, 0.0, 150.0):
            f.box("kiosk_bracket", "blackmetal", kx + dx, L * 303.0, z_top - 21.0, z_top - 5.0, 6.0, 16.0)
        for i in range(6):
            bottle(f, kx - 150.0 + i * 60.0 + (25.0 if z_top > 140.0 else 0.0), L * 292.0, z_top)
    # Counter stock.
    if kiosk_no % 2 == 0:
        for ux in (kx + 80.0, kx + 170.0):
            f.cyl("kiosk_urn", "steel", ux, L * 150.0, 105.0, 140.0, 15.0)
            f.cyl("kiosk_urn_lid", "blackmetal", ux, L * 150.0, 140.0, 147.0, 16.0)
            f.box("kiosk_urn_tap", "brass", ux, L * 134.0, 112.0, 120.0, 6.0, 8.0)
        for i in range(5):
            f.cyl("kiosk_cup", "white", kx - 60.0 + i * 24.0, L * 168.0, 105.0, 113.0, 4.5)
        f.box("kiosk_case_base", "blackmetal", kx - 140.0, L * 140.0, 105.0, 110.0, 120.0, 46.0)
        f.box("kiosk_case_glass", "glass", kx - 140.0, L * 140.0, 110.0, 134.0, 116.0, 42.0)
        f.box("kiosk_case_top", "blackmetal", kx - 140.0, L * 140.0, 134.0, 138.0, 120.0, 46.0)
        for i in range(4):
            px = kx - 180.0 + i * 25.0
            f.cyl("kiosk_plate", "white", px, L * 140.0, 110.0, 112.0, 8.0)
            f.ell("kiosk_pastry", "cream", px, L * 140.0, 116.0, 6.0, 6.0, 4.5)
    else:
        for i in range(7):
            bottle(f, kx - 180.0 + i * 42.0, L * 165.0, 105.0)
        cxp, cyp = kx + 150.0, L * 145.0
        f.box("crate_floor", "blackmetal", cxp, cyp, 105.0, 109.0, 76.0, 46.0)
        for dy in (-21.0, 21.0):
            f.box("crate_wall", "blackmetal", cxp, cyp + dy, 105.0, 126.0, 76.0, 4.0)
        for dx in (-36.0, 36.0):
            f.box("crate_wall", "blackmetal", cxp + dx, cyp, 105.0, 126.0, 4.0, 46.0)
        for dx in (-24.0, 0.0, 24.0):
            for dy in (-10.0, 10.0):
                f.ell("crate_orange", "orange", cxp + dx, cyp + dy, 117.0, 8.5, 8.5, 8.0)
    f.box("kiosk_napkins", "white", kx + 205.0, L * 150.0, 105.0, 129.0, 26.0, 30.0)
    # Pergola: posts on the plinth corners (tops at the beam soffit), beams, slats, lit strip.
    for sx in (-232.0, 232.0):
        for py in (L * 118.0, L * 308.0):
            f.cyl("kiosk_post", "steel", kx + sx, py, 13.0, 272.0, 5.5)
            f.cyl("kiosk_post_flange", "blackmetal", kx + sx, py, 13.0, 19.0, 10.0)
    f.box("kiosk_beam", "blackmetal", kx, L * 118.0, 272.0, 284.0, 490.0, 12.0)
    f.box("kiosk_beam", "blackmetal", kx, L * 308.0, 272.0, 284.0, 490.0, 12.0)
    for sx in (-232.0, 232.0):
        f.box("kiosk_beam_side", "blackmetal", kx + sx, L * 213.0, 272.0, 284.0, 12.0, 202.0)
    x = kx - 228.0
    while x <= kx + 228.0:
        f.box("kiosk_slat", "white", x, L * 213.0, 284.0, 291.0, 34.0, 202.0)
        x += 46.0
    f.box("kiosk_beam_strip", "glow_amber", kx, L * 118.0, 263.0, 271.0, 440.0, 8.0)
    f.box("kiosk_valance", "teal", kx, L * 120.0, 240.0, 262.0, 440.0, 4.0)
    # Hanging name sign between the front posts, facing the walk.
    f.box("kiosk_sign", "blackmetal", kx, L * 110.0, 220.0, 266.0, 380.0, 8.0)
    for sx in (-150.0, 150.0):
        f.cyl("kiosk_sign_rod", "steel", kx + sx, L * 114.0, 266.0, 274.0, 1.6)
    f.text("kiosk_sign", name, kx, L * 100.0, 243.0, 30.0, (255, 214, 160), yaw=text_yaw)
    # Two stools on the path inlay in front of the counter.
    for sx in (-100.0, 100.0):
        f.cyl("kiosk_stool_base", "blackmetal", kx + sx, L * 88.0, 6.5, 14.0, 19.0)
        f.cyl("kiosk_stool_post", "steel", kx + sx, L * 88.0, 14.0, 66.0, 3.5)
        f.cyl("kiosk_stool_seat", "cream", kx + sx, L * 88.0, 66.0, 74.0, 20.0)
    f.light("kiosk_light", kx, L * 190.0, 225.0, 38.0, 850.0)
    bump("kiosks")
    log("kiosk %s: built in segment (local lx %d, land side), counter, shelves, pergola, sign" % (name, int(kx)))


def festoon(b, A, B, glow_mk):
    """One sagging strand between two arch crowns A and B (world points): stepped wire
    boxes in plan, a socket and a glow bulb hanging at every interior sample point."""
    span = math.hypot(B[0] - A[0], B[1] - A[1])
    if span < 300.0:
        return
    n = max(6, int(round(span / 95.0)))
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        sag = 48.0 * 4.0 * t * (1.0 - t)
        pts.append((A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t, A[2] + (B[2] - A[2]) * t - sag))
    for p0, p1 in zip(pts, pts[1:]):
        ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        yaw = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
        b.box("festoon_wire", "wire", (p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0,
              ln + 6.0, 3.0, 3.0, yaw=yaw)
    for (px, py, pz) in pts[1:-1]:
        b.cyl("festoon_socket", "blackmetal", px, py, pz - 4.0, 8.0, 2.6)
        b.ell("festoon_bulb", glow_mk, px, py, pz - 11.0, 5.5, 5.5, 7.0)
        bump("festoon_bulbs")
    bump("festoon_strands")


def entry_sign(b, plan, facing):
    """The hanging promenade name under one arch: panel across the walk at lx = facing*9
    (z 300..334, headroom kept), two hangers up to the arc, text facing along the walk."""
    f = Frame(b, plan["cx"], plan["cy"], plan["gz"], yaw=plan["yaw"])
    lx = facing * 9.0
    f.box("entry_panel", "blackmetal", lx, 0.0, 300.0, 334.0, 5.0, 460.0)
    f.box("entry_trim", "steel", lx, 0.0, 334.0, 338.0, 6.0, 466.0)
    for ly in (-180.0, 180.0):
        f.box("entry_hanger", "blackmetal", lx, ly, 336.0, 374.0, 4.0, 4.0)
    text_yaw = 0.0 if facing > 0 else 180.0
    f.text("entry_sign", ENTRY_TEXT, facing * 16.0, 0.0, 317.0, 24.0, (255, 220, 170), yaw=text_yaw)
    bump("entry_signs")


# ------------------------------------------------------------------ planning
def plan_segment(clear, run_name, idx, cx, cy, yaw):
    """Trace and clear-check one segment. Returns a plan dict, or None (skip logged)."""
    what = "%s segment %d at (%.0f, %.0f)" % (run_name, idx, cx, cy)
    samples = [(0.0, 0.0), (-540.0, -285.0), (540.0, -285.0), (-540.0, 285.0), (540.0, 285.0)]
    zs = []
    for (lx, ly) in samples:
        wx, wy = rel(cx, cy, yaw, lx, ly)
        if RWK.rw_keepout(wx, wy):
            log("skip %s: sample (%.0f, %.0f) inside the River Walk keep-out" % (what, wx, wy))
            return None
        z = clear.ground(wx, wy, TRACE_TOP)
        if z is None or not (DECK_BAND[0] <= z <= DECK_BAND[1]):
            log("skip %s: sample (%.0f, %.0f) traces %s, not the flat harbor deck"
                % (what, wx, wy, "nothing" if z is None else "%.0f" % z))
            return None
        zs.append(z)
    gz = zs[0]
    if any(abs(z - gz) > GROUND_TOL for z in zs):
        log("skip %s: deck samples range %.0f..%.0f around centre %.0f, not one flat deck"
            % (what, min(zs), max(zs), gz))
        return None
    box = rot_aabb(cx, cy, yaw, SEG / 2.0, STRIP_HALF)
    if not clear.is_clear(box[0], box[1], box[2], box[3], gz - 5.0, gz + SEG_TOP,
                          margin=20.0, what=what):
        return None
    return {"cx": cx, "cy": cy, "yaw": yaw, "gz": gz, "box": box,
            "arch": (cx, cy, gz + ARCH_CROWN)}


def festoon_corridor(clear, prev_plan, plan, run_name, idx):
    """Inset corridor box between the two arch crowns. Returns (ok, box)."""
    A, B = prev_plan["arch"], plan["arch"]
    span = math.hypot(B[0] - A[0], B[1] - A[1])
    if span < 1.0:
        return False, None
    ux, uy = (B[0] - A[0]) / span, (B[1] - A[1]) / span
    ax, ay = A[0] + ux * 70.0, A[1] + uy * 70.0
    bx, by = B[0] - ux * 70.0, B[1] - uy * 70.0
    px, py = -uy * 26.0, ux * 26.0
    corners = [(ax + px, ay + py), (ax - px, ay - py), (bx + px, by + py), (bx - px, by - py)]
    x0 = min(c[0] for c in corners)
    x1 = max(c[0] for c in corners)
    y0 = min(c[1] for c in corners)
    y1 = max(c[1] for c in corners)
    z0 = min(A[2], B[2]) - 75.0
    z1 = max(A[2], B[2]) + 30.0
    ok = clear.is_clear(x0, x1, y0, y1, z0, z1, margin=15.0,
                        what="festoon into %s segment %d" % (run_name, idx))
    return ok, (x0, x1, y0, y1, z0, z1)


def build_segment(b, plan, land_sign, built_idx, is_kiosk, prev_arch):
    """Queue one whole segment (checks already passed). Claims are made by the caller."""
    f = Frame(b, plan["cx"], plan["cy"], plan["gz"], yaw=plan["yaw"])
    L = land_sign
    W = -L
    glow_mk = "glow_aqua" if built_idx % 2 == 0 else "glow_amber"
    # Path inlay, dark cross bands, glowing edge strips.
    f.box("inlay", "paverlight", 0.0, 0.0, 0.5, 6.5, SEG - 20.0, 210.0)
    f.box("inlay_glow", glow_mk, 0.0, 112.0, 0.5, 9.5, SEG - 20.0, 7.0)
    f.box("inlay_glow", glow_mk, 0.0, -112.0, 0.5, 9.5, SEG - 20.0, 7.0)
    for lx in (-400.0, 0.0, 400.0):
        f.box("inlay_band", "darkstone", lx, 0.0, 6.5, 8.0, 8.0, 208.0)
    arch(f)
    sculpture(f, built_idx % 3, glow_mk, L)
    bench(f, -320.0, W * 235.0, W)
    bench(f, 380.0, W * 235.0, W)
    if is_kiosk:
        kiosk(f, L, built_idx // 4)
    elif built_idx % 2 == 0:
        planter(f, -470.0, L * 262.0)
    litter_bin(f, 520.0, L * 292.0)
    f.light("arch_light", 0.0, 0.0, 320.0, 18.0, 950.0)
    if prev_arch is not None:
        festoon(b, prev_arch, plan["arch"], glow_mk)
    bump("segments")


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
    load_materials()              # before anything is destroyed: a missing material stops the run intact
    destroy_own()
    # allow_water=True: city_clear's bay-water plan rectangle covers the south bank deck;
    # the traced deck-band samples in plan_segment are the real water guard.
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    b = Batch()
    built_total = 0
    west_plans = []
    for (run_name, sx, sy, yaw, land_sign, count, cap) in RUNS:
        r = math.radians(yaw)
        dx, dy = math.cos(r), math.sin(r)
        built_run = 0
        prev_plan = None
        prev_idx = None
        for idx in range(count):
            if built_total >= MAX_SEGMENTS or built_run >= cap:
                break
            cx = sx + dx * idx * SEG
            cy = sy + dy * idx * SEG
            plan = plan_segment(clear, run_name, idx, cx, cy, yaw)
            if plan is None:
                prev_plan, prev_idx = None, None
                continue
            fest_ok, fest_box = False, None
            if prev_plan is not None and prev_idx == idx - 1:
                fest_ok, fest_box = festoon_corridor(clear, prev_plan, plan, run_name, idx)
            is_kiosk = (built_total % 4 == 3)
            build_segment(b, plan, land_sign, built_total, is_kiosk,
                          prev_plan["arch"] if fest_ok else None)
            # Claim inset 30 cm along the walk (past the 20 cm check margin): adjacent
            # segment boxes touch at the joint, and an uninset claim would self-block the
            # next segment. The built pieces themselves never overlap (the inlay stops
            # 10 cm short of the joint on both sides).
            claim_box = rot_aabb(plan["cx"], plan["cy"], plan["yaw"], SEG / 2.0 - 30.0, STRIP_HALF - 25.0)
            clear.claim(claim_box[0], claim_box[1], claim_box[2], claim_box[3],
                        plan["gz"] - 5.0, plan["gz"] + SEG_TOP)
            if fest_ok and fest_box is not None:
                clear.claim(fest_box[0], fest_box[1], fest_box[2], fest_box[3], fest_box[4], fest_box[5])
            log("%s segment %d: built at (%.0f, %.0f) yaw %.0f ground z %.1f%s%s"
                % (run_name, idx, cx, cy, yaw, plan["gz"],
                   ", kiosk" if is_kiosk else "",
                   ", festoon from previous arch" if fest_ok else ""))
            if run_name == "west":
                west_plans.append(plan)
            prev_plan, prev_idx = plan, idx
            built_run += 1
            built_total += 1
        log("%s run: %d segment(s) built" % (run_name, built_run))
    if west_plans:
        entry_sign(b, west_plans[0], -1)
        if len(west_plans) > 1:
            entry_sign(b, west_plans[-1], 1)
        log("entry signs: HARBOR LIGHT PROMENADE under the first and last built west arches")
    b.flush()
    log("done: %d segments, %d arches, %d sculptures, %d benches, %d kiosks, %d planters, "
        "%d bins, %d uplights, %d festoon strands (%d bulbs), %d signs, %d point lights, "
        "%d old actors removed; clearance skipped %d spot(s), %d degenerate pieces skipped"
        % (CNT.get("segments", 0), CNT.get("arches", 0), CNT.get("sculptures", 0),
           CNT.get("benches", 0), CNT.get("kiosks", 0), CNT.get("planters", 0),
           CNT.get("bins", 0), CNT.get("uplights", 0), CNT.get("festoon_strands", 0),
           CNT.get("festoon_bulbs", 0), CNT.get("signs", 0), CNT.get("lights", 0),
           CNT.get("destroyed", 0), clear.skipped, CNT.get("degenerate_skipped", 0)))
    if not built_total:
        log("WARNING: no harbor deck segment passed every check this run; nothing was built")


def main():
    try:
        run()
    except Exception:  # noqa: BLE001
        log("ERROR:\n" + traceback.format_exc())
    finally:
        try:
            with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as fh:
                fh.write("\n".join(L) + "\n")
        except Exception:  # noqa: BLE001
            pass


if __name__ == "__main__":
    main()
