"""par_vegas_wedding_chapels: Wedding chapel row with garden arches and a champagne lounge (job 1098).

SWARM.md job table row 1098, word for word:
"| 1098 | `par_vegas_wedding_chapels` | Wedding chapel row: little neon wedding chapels with garden arches and a champagne lounge | `pvwcx_` | `City/Paradise/WeddingChapels` |  | open |"

Governing text (SWARM.md paradise rows and the utopia rule, Dec 13): Ryan's utopia rule,
in new places only. Additions only, your own prefix and folder, `city_clear.Clearance`
before every piece, stand on `clear.ground(x, y)`, and where that finds nothing usable, skip
the spot and log it. Invented names, no people, no real brands, no browns on furniture. Never
build on Ryan's tower or inside another job's footprint; skip and log instead. Every RULES.md
pass holds (bug pass, cleanup pass, photoreal bar, cross-check by another AI family). No final
pass.

What it builds (label prefix pvwcx_, folder City/Paradise/WeddingChapels; engine shapes and
existing kit materials plus seven flat/neon materials made in this job's folder at run time,
no new meshes, nothing hidden, nothing removed except its own prefix): up to three little
neon wedding chapels on clear blocks of the Lagoon Resort district (ring 3 `resort`, job 198's
hotels and lagoons are the neighbours), each with a flower-arch garden walk to its door and
a champagne lounge pavilion beside it. Each chapel is a white 12 m x 16 m nave with a pitched
roof, neon-trimmed eaves and ridge, a steeple with a glowing belfry and a neon heart, a lit
invented-name board, glass double doors and warm glowing windows. The garden walk is a paver
path under four flower arches with shrubs, planters, string lights and entry lanterns. The
champagne lounge is a canopy deck with a bar (lit back shelf, bottles, brass rail), stools,
tables with champagne buckets, and warm shadowless night lights.

Where (found at run time, nothing guessed in advance): block centres in the resort district,
first clear block per seeded order. Every candidate must pass, in order: River Walk keep-out
(rw_keepout.py, cheap insurance this far out), traced land (never water) with a 3 x 3 ground
sample inside a 400 cm spread, and city_clear.Clearance over the whole site footprint up 22 m
before anything is queued, claimed afterwards. A block that fails any check is skipped and
logged. Built sites keep one per block.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with pvwcx_, and
  nothing else. It never moves, hides, re-materials or deletes anything it did not make. Its
  "Removes" is nothing; it hides nothing. Materials are all loaded (or made in its own
  folder) and checked before anything is destroyed.
- Every footprint is checked with city_clear.Clearance.is_clear before anything is placed for
  that site and claimed afterwards. Ground comes from clear.ground traces, never a guess.
  Repeated parts share one InstancedStaticMeshComponent actor across all sites (one queue per
  part and material).
- Units are centimetres, z is up. No people, no real brands, invented names only, no browns.
  No two surfaces share a height over the same ground. Point lights cast no shadows.

Run in the live editor (PC session only):
    py "Scripts/par_vegas_wedding_chapels.py"
Log: par_vegas_wedding_chapels.txt next to this script. Safe to re-run: it destroys every
pvwcx_ actor first.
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
import city_plan as CP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "pvwcx_"
FOLDER = "City/Paradise/WeddingChapels"
GAME = "/Game/City/Paradise/WeddingChapels"

# Existing kit materials only, first choice first. Every path below is used by an existing
# script on main. A key with no loadable path stops the run before anything is destroyed.
LX = "/Game/City/StreetLife/"
PLZ = "/Game/City/Plazas/"
SFM = "/Game/City/Storefronts/MI/"
SF = "/Game/City/Storefronts/"
MATS = {
    "glass": [SF + "M_SF_Glass"],
    "steel": [LX + "M_Lifex_BrushedSteel"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "soil": [LX + "M_Lifex_Soil"],
    "leaf": [LX + "M_Lifex_LeafA", LX + "M_Lifex_Leaf"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "wire": [LX + "M_Lifex_Wire", LX + "M_Lifex_Black"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "paver": [PLZ + "M_PLZ_Stone", PLZ + "M_PLZ_Concrete"],
    "kerb": [PLZ + "M_PLZ_Concrete"],
}

M = {}
LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0}
_capped = [False]
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

CHAPELS = [
    ("THE NEON VOW", "neonpink"),
    ("CUPID'S ARROW", "neoncyan"),
    ("FOREVER & A DAY", "neongold"),
]

SITE_LX = 2300.0          # site half-length along the row (chapel + garden walk)
SITE_LY = 1500.0          # site half-width (chapel, walk and lounge side by side)
MARGIN = 300.0
CLEAR_TOP = 2200.0        # steeple heart tops out near 20 m; checked from the foot up
FLAT_TOL = 400.0
WATER_TOL = 5.0
MAX_LIGHTS = 24


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only; a key with nothing loadable stops the run before any destroy."""
    for key, paths in MATS.items():
        for i, path in enumerate(paths):
            if not eal.does_asset_exist(path):
                continue
            mat = unreal.load_asset(path)
            if mat is not None:
                M[key] = mat
                if i:
                    log(f"material {key}: first choice missing, using {path}")
                break
        else:
            raise RuntimeError(f"no existing material for '{key}' (tried {', '.join(paths)})")
    log(f"materials: {len(M)} existing assets loaded, none created yet")


def _node(mat, cls):
    return mel.create_material_expression(mat, cls, -400, -200)


def _const3(mat, rgb):
    e = _node(mat, unreal.MaterialExpressionConstant3Vector)
    e.set_editor_property("constant", unreal.LinearColor(float(rgb[0]), float(rgb[1]),
                                                        float(rgb[2]), 1.0))
    return e


def _const(mat, value):
    e = _node(mat, unreal.MaterialExpressionConstant)
    e.set_editor_property("r", float(value))
    return e


def make_mat(name, rgb, rough=0.65, metal=0.0, emit=0.0):
    """A flat material in this job's folder, loaded if a previous run made it."""
    path = f"{GAME}/{name}"
    m = unreal.load_asset(path) if eal.does_asset_exist(path) else None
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
        mel.connect_material_property(_const3(m, (rgb[0] * emit, rgb[1] * emit,
                                                  rgb[2] * emit)), "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def build_materials():
    M["chapelwhite"] = make_mat("M_Pvwcx_ChapelWhite", (0.94, 0.93, 0.90), rough=0.8)
    M["blush"] = make_mat("M_Pvwcx_Blush", (0.96, 0.72, 0.78), rough=0.7)
    M["ivory"] = make_mat("M_Pvwcx_Ivory", (0.99, 0.96, 0.90), rough=0.7)
    M["gold"] = make_mat("M_Pvwcx_Gold", (0.85, 0.65, 0.30), rough=0.35, metal=0.85)
    M["neonpink"] = make_mat("M_Pvwcx_NeonPink", (1.0, 0.15, 0.55), rough=0.4, emit=3.0)
    M["neoncyan"] = make_mat("M_Pvwcx_NeonCyan", (0.25, 0.95, 1.0), rough=0.4, emit=3.0)
    M["neongold"] = make_mat("M_Pvwcx_NeonGold", (1.0, 0.75, 0.30), rough=0.4, emit=2.6)
    M["warmglow"] = make_mat("M_Pvwcx_WarmGlow", (1.0, 0.82, 0.55), rough=0.5, emit=2.0)
    log(f"chapel materials made in {GAME}: chapelwhite, blush, ivory, gold, neonpink, "
        f"neoncyan, neongold, warmglow (+ {len(M) - 8} reused)")


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material."""
    sm = unreal.load_asset(mesh)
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
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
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


NO_SHADOW = ("glow", "neon", "bulb", "glass", "wire", "gold")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in MATS and mk not in ("chapelwhite", "blush", "ivory", "gold", "neonpink",
                                          "neoncyan", "neongold", "warmglow"):
            raise KeyError(f"material key {mk!r} is not known")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def put(self, label, mesh, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) <= 0.0:
            return
        self._put(label, mesh, mk, xform(x, y, z, yaw, pitch, roll, sx, sy, sz))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1]}", mesh, M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces."""
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                   unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", text)
    except Exception:  # noqa: BLE001
        c.set_text(text)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]),
                                                            b=int(rgb[2]), a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log(f"  text alignment not set for {label}: {e}")
    a.set_actor_label(P + f"{label}_{SEQ['text']}")
    SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
        if not _capped[0]:
            _capped[0] = True
            log(f"  light cap reached ({MAX_LIGHTS}): the rest of the lights are emissive only")
        return
    a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]),
                                                      b=int(rgb[2]), a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + f"{label}_{SEQ['light']}")
    SEQ["light"] += 1
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward, ly left, z up from oz. Parts take z0..z1 heights above oz."""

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

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


def land(clear, x, y):
    """Top z of the land at x, y: clear.ground, but None over water (or no ground)."""
    z = clear.ground(x, y)
    if z is None or abs(z - CP.WATER_Z) <= WATER_TOL:
        return None
    return z


def keepout(x, y):
    """True when x, y is inside the River Walk keep-out (never build there)."""
    if RWK is None:
        return False
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception:  # noqa: BLE001
        return False


# ------------------------------------------------------------------ wire spans
def wire_span(f, ax, ay, az, bx, by, bz, sag, bulbs, label):
    """A sagging wire with warm bulbs between two frame-local points (festoon recipe)."""
    mx, my = (ax + bx) / 2.0, (ay + by) / 2.0
    mz = (az + bz) / 2.0 - sag
    for (sx, sy, sz), (ex, ey, ez) in (((ax, ay, az), (mx, my, mz)),
                                       ((mx, my, mz), (bx, by, bz))):
        dx, dy, dz = ex - sx, ey - sy, ez - sz
        hl = math.hypot(dx, dy)
        if hl < 0.5:
            continue
        ln = math.hypot(hl, dz)
        f.box(label + "_wire", "wire", (sx + ex) / 2.0, (sy + ey) / 2.0,
              (sz + ez) / 2.0 - 1.0, (sz + ez) / 2.0 + 1.0, ln, 1.6,
              yaw=math.degrees(math.atan2(dy, dx)), pitch=-math.degrees(math.atan2(dz, hl)))
    for k in range(bulbs):
        t = (k + 1.0) / (bulbs + 1.0)
        f.ell(label + "_bulb", "bulb", ax + (bx - ax) * t, ay + (by - ay) * t,
              az + (bz - az) * t - sag * 4.0 * t * (1.0 - t) - 8.0, 5.0, 5.0, 7.0)


# ------------------------------------------------------------------ the chapel
def build_chapel(f, name, neon, rng):
    """A little white neon wedding chapel. Front door at local lx 0, nave runs back to -1600.

    Width 1200 (ly +-600), wall top 640, ridge 940, steeple to ~1560 with a neon heart.
    """
    W, D = 1200.0, 1600.0
    # plinth slab (sunk 30 into the ground, top 40 above it) and front steps
    f.box("chap_plinth", "paver", -D / 2.0, 0.0, -30.0, 40.0, D + 200.0, W + 200.0)
    f.box("chap_plinth_edge", "kerb", -D / 2.0, 0.0, 30.0, 44.0, D + 204.0, W + 204.0)
    for lx, z0, sz in ((130.0, 20.0, 60.0), (190.0, 0.0, 60.0)):
        f.box("chap_step", "paver", lx, 0.0, z0, 40.0, sz, W * 0.42)
    # side walls and back wall (front wall is built round the door below)
    for sy in (-1.0, 1.0):
        f.box("chap_wall", "chapelwhite", -D / 2.0, sy * (W / 2.0 - 20.0), 40.0, 640.0, D, 40.0)
        f.box("chap_base", "kerb", -D / 2.0, sy * (W / 2.0 - 20.0), 40.0, 90.0, D + 8.0, 48.0)
        f.box("chap_cornice", "ivory", -D / 2.0, sy * (W / 2.0 - 20.0), 600.0, 640.0, D + 24.0, 56.0)
    f.box("chap_wall_back", "chapelwhite", -D + 20.0, 0.0, 40.0, 640.0, 40.0, W - 40.0)
    # front wall: two cheeks, a blush arch band over the door, header above to the gable
    f.box("chap_front_l", "chapelwhite", 0.0, -390.0, 40.0, 640.0, 40.0, 420.0)
    f.box("chap_front_r", "chapelwhite", 0.0, 390.0, 40.0, 640.0, 40.0, 420.0)
    f.box("chap_arch", "blush", 0.0, 0.0, 400.0, 470.0, 44.0, 420.0)
    f.box("chap_front_top", "chapelwhite", 0.0, 0.0, 470.0, 640.0, 40.0, W - 40.0)
    # dark open doorway with glass double doors and gold pulls
    f.box("chap_door_dark", "black", -6.0, 0.0, 40.0, 400.0, 24.0, 360.0)
    for sy in (-1.0, 1.0):
        f.box("chap_door_glass", "glass", 8.0, sy * 88.0, 60.0, 380.0, 6.0, 168.0)
        f.cyl("chap_door_pull", "gold", 12.0, sy * 18.0, 140.0, 260.0, 3.0)
    f.box("chap_door_neon", neon, 0.0, 0.0, 404.0, 414.0, 48.0, 380.0)
    # glowing side windows: warm glass bedded into the walls with white sills
    for sx in (-1150.0, -800.0, -450.0):
        for sy in (-1.0, 1.0):
            f.box("chap_win_glow", "warmglow", sx, sy * (W / 2.0 + 1.0), 220.0, 480.0, 200.0, 6.0)
            f.box("chap_win_sill", "ivory", sx, sy * (W / 2.0 + 8.0), 200.0, 220.0, 240.0, 40.0)
            f.box("chap_win_head", "ivory", sx, sy * (W / 2.0 + 8.0), 480.0, 500.0, 240.0, 40.0)
    # pitched roof: two blush panels, ridge cap, neon eave strips and ridge light
    rise, half = 300.0, 760.0
    ang = math.degrees(math.atan2(rise, half))
    plen = math.sqrt(rise * rise + half * half)
    for sy in (-1.0, 1.0):
        f.box("chap_roof", "blush", -D / 2.0, sy * half / 2.0, 630.0, 650.0, D + 160.0, plen,
              pitch=sy * ang)
        f.box("chap_eave_neon", neon, -D / 2.0, sy * (half + 6.0), 638.0, 648.0, D + 164.0, 4.0)
    f.box("chap_ridge", "ivory", -D / 2.0, 0.0, 936.0, 956.0, D + 170.0, 60.0)
    f.box("chap_ridge_neon", neon, -D / 2.0, 0.0, 958.0, 966.0, D + 170.0, 6.0)
    # front gable: three stepped white boxes over the front wall up to the ridge
    f.box("chap_gable1", "chapelwhite", 0.0, 0.0, 640.0, 740.0, 40.0, 880.0)
    f.box("chap_gable2", "chapelwhite", 0.0, 0.0, 740.0, 840.0, 40.0, 560.0)
    f.box("chap_gable3", "chapelwhite", 0.0, 0.0, 840.0, 936.0, 40.0, 240.0)
    # steeple over the front: white tower, glowing belfry, blush spire cap, neon heart
    f.box("chap_tower", "chapelwhite", -60.0, 0.0, 936.0, 1330.0, 220.0, 220.0)
    f.box("chap_tower_band", "gold", -60.0, 0.0, 1310.0, 1330.0, 228.0, 228.0)
    f.box("chap_belfry", "chapelwhite", -60.0, 0.0, 1330.0, 1420.0, 200.0, 200.0)
    for sxn in (-1.0, 1.0):
        f.box("chap_belfry_glow", "warmglow", -60.0 + sxn * 101.0, 0.0, 1355.0, 1395.0, 4.0, 110.0)
        f.box("chap_belfry_glow", "warmglow", -60.0, sxn * 101.0, 1355.0, 1395.0, 110.0, 4.0)
    f.box("chap_spire", "blush", -60.0, 0.0, 1420.0, 1470.0, 190.0, 190.0)
    f.box("chap_spire2", "blush", -60.0, 0.0, 1470.0, 1510.0, 120.0, 120.0)
    heart_z = 1560.0
    f.ell("chap_heart_l", neon, -60.0 - 26.0, 0.0, heart_z, 30.0, 30.0, 30.0)
    f.ell("chap_heart_r", neon, -60.0 + 26.0, 0.0, heart_z, 30.0, 30.0, 30.0)
    f.box("chap_heart_v", neon, -60.0, 0.0, heart_z - 62.0, heart_z - 8.0, 44.0, 44.0, yaw=45.0)
    f.rod("chap_heart_post", "gold", -60.0, 0.0, 1525.0, 40.0, 4.0)
    # lit name board on the front wall + floating text sign
    f.box("chap_sign", "black", 22.0, 0.0, 520.0, 590.0, 8.0, 560.0)
    f.box("chap_sign_face", neon, 26.0, 0.0, 528.0, 582.0, 2.0, 544.0)
    f.text("chap_name", name, 30.0, 0.0, 555.0, 13.0, (255, 240, 220), yaw=0.0)
    f.light("chap_door", 120.0, 0.0, 420.0, 2600.0, 1600.0, (255, 190, 220))
    f.light("chap_hall", -D / 2.0, 0.0, 500.0, 1800.0, 1500.0, (255, 205, 150))
    bump("chapels")


# ------------------------------------------------------------------ garden arches
def flower_arch(f, rng, lx, ly, neon):
    """One garden arch over the walk: white posts, a blush beam, flower clusters, glow strip."""
    for sy in (-1.0, 1.0):
        f.box("arch_post", "chapelwhite", lx, ly + sy * 190.0, 0.0, 340.0, 26.0, 26.0)
        f.box("arch_foot", "planter", lx, ly + sy * 190.0, 0.0, 40.0, 90.0, 90.0)
        f.cyl("arch_soil", "soil", lx, ly + sy * 190.0, 30.0, 44.0, 38.0)
        for _ in range(3):
            f.ell("arch_bloom", rng.choice(("blush", "ivory", "warmglow")), lx + rng.uniform(-28.0, 28.0),
                  ly + sy * 190.0 + rng.uniform(-28.0, 28.0), 52.0 + rng.uniform(0.0, 14.0),
                  9.0, 9.0, 7.0)
    f.box("arch_beam", "blush", lx, ly, 330.0, 362.0, 30.0, 430.0)
    f.box("arch_beam_neon", neon, lx, ly, 364.0, 372.0, 32.0, 434.0)
    for q in (-120.0, 0.0, 120.0):
        f.ell("arch_leaf", "leaf", lx + rng.uniform(-14.0, 14.0), ly + q, 380.0,
              26.0, 20.0, 18.0, yaw=rng.uniform(0.0, 360.0))
        f.ell("arch_bloom_top", rng.choice(("blush", "ivory")), lx + rng.uniform(-20.0, 20.0),
              ly + q + rng.uniform(-14.0, 14.0), 392.0, 10.0, 10.0, 8.0)
    bump("arches")


def shrub(f, rng, lx, ly, s=1.0):
    tf = f.sub(lx, ly, rng.uniform(0.0, 360.0), 0.0)
    tf.box("shrub_pot", "planter", 0.0, 0.0, 0.0, 44.0 * s, 80.0 * s, 80.0 * s)
    tf.cyl("shrub_soil", "soil", 0.0, 0.0, 34.0 * s, 46.0 * s, 32.0 * s)
    for _ in range(5):
        tf.ell("shrub_leaf", "leaf", rng.uniform(-26.0, 26.0) * s, rng.uniform(-26.0, 26.0) * s,
               (70.0 + rng.uniform(0.0, 46.0)) * s, 24.0 * s, 24.0 * s, 20.0 * s,
               yaw=rng.uniform(0.0, 360.0))
    for _ in range(2):
        tf.ell("shrub_bloom", rng.choice(("blush", "ivory")), rng.uniform(-20.0, 20.0) * s,
               rng.uniform(-20.0, 20.0) * s, (96.0 + rng.uniform(0.0, 20.0)) * s, 8.0, 8.0, 7.0)


def build_garden(f, rng, neon):
    """Paver walk from the row to the chapel door under four flower arches, edged with
    shrubs, planters, string lights and entry lanterns. Walk centre line is ly 0."""
    door_lx, walk_end = -600.0, 2300.0
    f.box("walk", "paver", (door_lx + walk_end) / 2.0, 0.0, -6.0, 6.0, walk_end - door_lx, 360.0)
    for sy in (-1.0, 1.0):
        f.box("walk_kerb", "kerb", (door_lx + walk_end) / 2.0, sy * 196.0, -6.0, 14.0,
              walk_end - door_lx, 32.0)
    for lx in (200.0, 800.0, 1400.0, 2000.0):
        flower_arch(f, rng, lx, 0.0, neon)
    # string lights slung between the arch tops
    for a, b in ((200.0, 800.0), (800.0, 1400.0), (1400.0, 2000.0)):
        wire_span(f, a, 0.0, 350.0, b, 0.0, 350.0, 30.0, 7, "walk")
    f.light("walk_mid", 1100.0, 0.0, 380.0, 1500.0, 1400.0, (255, 200, 230))
    # shrubs and lantern posts along both sides
    for lx in (-300.0, 500.0, 1100.0, 1700.0):
        for sy in (-1.0, 1.0):
            shrub(f, rng, lx, sy * 420.0, s=rng.uniform(0.9, 1.2))
    for sy in (-1.0, 1.0):
        f.cyl("walk_lantern_post", "darkmetal", walk_end - 60.0, sy * 260.0, 0.0, 260.0, 6.0)
        f.ell("walk_lantern", "warmglow", walk_end - 60.0, sy * 260.0, 278.0, 14.0, 14.0, 18.0)
    f.light("walk_gate", walk_end - 60.0, 0.0, 300.0, 1500.0, 1200.0)
    bump("gardens")


# ------------------------------------------------------------------ champagne lounge
def build_lounge(f, rng, neon):
    """An open champagne lounge beside the chapel: canopy deck, bar with lit back shelf,
    stools, tables with champagne buckets, planters, string lights. Deck centre (-200, 1050)."""
    cx, cy, W, D = -200.0, 1050.0, 1400.0, 800.0
    f.box("lounge_deck", "paver", cx, cy, -6.0, 18.0, W, D)
    for sx in (-1.0, 1.0):
        f.box("lounge_kerb", "kerb", cx + sx * (W / 2.0 - 16.0), cy, -6.0, 30.0, 32.0, D)
    # canopy roof on four steel posts with a neon edge
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.cyl("lounge_post", "steel", cx + sx * (W / 2.0 - 80.0), cy + sy * (D / 2.0 - 80.0),
                  18.0, 420.0, 9.0)
    f.box("lounge_roof", "ivory", cx, cy, 420.0, 446.0, W + 120.0, D + 120.0)
    f.box("lounge_roof_neon", neon, cx, cy + D / 2.0 + 58.0, 424.0, 434.0, W + 124.0, 4.0)
    f.box("lounge_roof_neon_b", neon, cx, cy - D / 2.0 - 58.0, 424.0, 434.0, W + 124.0, 4.0)
    # bar counter with brass rail, back bar, lit shelf and bottles
    bx, by = cx - 250.0, cy - 180.0
    f.box("lounge_bar", "chapelwhite", bx, by, 18.0, 128.0, 560.0, 90.0)
    f.box("lounge_bar_top", "ivory", bx, by, 128.0, 140.0, 600.0, 130.0)
    f.box("lounge_bar_rail", "gold", bx, by + 70.0, 48.0, 56.0, 520.0, 5.0)
    f.box("lounge_backbar", "black", bx, by - 120.0, 18.0, 340.0, 560.0, 24.0)
    f.box("lounge_backbar_glow", "warmglow", bx, by - 106.0, 60.0, 300.0, 2.0, 520.0)
    for sz in (150.0, 230.0):
        f.box("lounge_shelf", "glass", bx, by - 96.0, sz, sz + 4.0, 520.0, 26.0)
    for i in range(10):
        px = bx - 230.0 + i * 51.0
        f.cyl("lounge_bottle", "glass", px, by - 96.0, 154.0 if i % 2 else 234.0,
              172.0 if i % 2 else 252.0, 5.0)
        f.cyl("lounge_bottle_foil", "gold", px, by - 96.0, 166.0 if i % 2 else 246.0,
              174.0 if i % 2 else 254.0, 5.2)
    for i in range(4):
        sx = bx - 210.0 + i * 140.0
        f.cyl("lounge_stool", "ivory", sx, by + 190.0, 66.0, 74.0, 20.0)
        f.cyl("lounge_stool_stem", "darkmetal", sx, by + 190.0, 18.0, 66.0, 3.0)
        f.cyl("lounge_stool_foot", "darkmetal", sx, by + 190.0, 18.0, 24.0, 16.0)
    # tables with champagne buckets
    for (tx, ty) in ((cx + 320.0, cy - 160.0), (cx + 320.0, cy + 220.0)):
        f.cyl("lounge_table_top", "ivory", tx, ty, 96.0, 104.0, 55.0)
        f.cyl("lounge_table_stem", "darkmetal", tx, ty, 18.0, 96.0, 4.0)
        f.cyl("lounge_table_foot", "darkmetal", tx, ty, 18.0, 24.0, 30.0)
        f.cyl("lounge_bucket", "steel", tx + 20.0, ty, 104.0, 140.0, 16.0)
        f.cyl("lounge_champagne", "gold", tx + 20.0, ty, 132.0, 168.0, 4.5)
        for k in range(2):
            f.cyl("lounge_flute", "glass", tx - 30.0 + k * 18.0, ty + 20.0, 104.0, 122.0, 3.0)
        f.ell("lounge_table_glow", "warmglow", tx, ty, 150.0, 6.0, 6.0, 8.0)
    # string lights across the deck on two posts, planters at the corners, lounge sign
    for sx in (-1.0, 1.0):
        f.cyl("lounge_wire_post", "darkmetal", cx + sx * (W - 100.0) / 2.0, cy, 18.0, 410.0, 5.0)
    wire_span(f, cx - (W - 100.0) / 2.0, cy, 404.0, cx + (W - 100.0) / 2.0, cy, 404.0,
              30.0, 9, "lounge")
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            shrub(f, rng, cx + sx * (W / 2.0 - 60.0), cy + sy * (D / 2.0 - 60.0), s=0.9)
    for sx in (-150.0, 150.0):
        f.cyl("lounge_sign_post", "darkmetal", cx + sx, cy - D / 2.0 - 44.0, 0.0, 184.0, 5.0)
    f.box("lounge_sign", "black", cx, cy - D / 2.0 - 44.0, 180.0, 260.0, 420.0, 8.0)
    f.box("lounge_sign_face", neon, cx, cy - D / 2.0 - 40.0, 188.0, 252.0, 404.0, 2.0)
    f.text("lounge_name", "CHAMPAGNE LOUNGE", cx, cy - D / 2.0 - 36.0, 224.0, 12.0,
           (255, 240, 220), yaw=270.0)
    f.light("lounge_bar", bx, by + 60.0, 320.0, 2200.0, 1500.0)
    f.light("lounge_deck", cx + 200.0, cy, 380.0, 1500.0, 1400.0, (255, 200, 230))
    bump("lounges")


# ------------------------------------------------------------------ site selection
def try_block(batch, clear, block, name, neon, rng):
    """Build one chapel + garden + lounge on the block centre when the ground and the
    clearance check allow it. Returns the centre or None (skip, logged)."""
    try:
        x0, x1, y0, y1 = OP.block(block)
    except Exception as e:  # noqa: BLE001
        SKIPPED.append(f"{block} (no rect: {e})")
        return None
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    for (qx, qy) in ((cx, cy), (cx - SITE_LX, cy), (cx + SITE_LX, cy),
                     (cx, cy - SITE_LY), (cx, cy + SITE_LY)):
        if keepout(qx, qy):
            log(f"skip {block}: inside the River Walk keep-out")
            SKIPPED.append(f"{block} (keep-out)")
            return None
    pts = [(cx + dx, cy + dy) for dx in (-SITE_LX, 0.0, SITE_LX)
           for dy in (-SITE_LY, 0.0, SITE_LY)]
    zs = []
    for (qx, qy) in pts:
        z = land(clear, qx, qy)
        if z is None:
            log(f"skip {block} (resort): no land (water or nothing under it)")
            SKIPPED.append(f"{block} (no land)")
            return None
        zs.append(z)
    if max(zs) - min(zs) > FLAT_TOL:
        log(f"skip {block} (resort): ground varies {max(zs) - min(zs):.0f} cm over limit {FLAT_TOL:.0f}")
        SKIPPED.append(f"{block} (slope)")
        return None
    gz = max(zs)
    foot = min(zs) - 40.0
    gx, gd = SITE_LX + MARGIN, SITE_LY + MARGIN
    yaw = rng.choice((0.0, 90.0, 180.0, 270.0))
    # the box covers the steeple heart (about 16 m) so nothing lands in it
    if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + CLEAR_TOP,
                           what=f"chapel row {block} (resort)"):
        SKIPPED.append(f"{block} (blocked)")
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        f = Frame(local, cx, cy, gz, yaw)
        chap = f.sub(-600.0, 0.0, 0.0, 0.0)   # chapel: door faces +lx down the walk
        build_chapel(chap, name, neon, rng)
        build_garden(f, rng, neon)
        build_lounge(f, rng, neon)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"chapel row FAILED on {block}, nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        SKIPPED.append(f"{block} (error)")
        return None
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + CLEAR_TOP)
    batch.merge(local)
    log(f"built {name} on {block} (resort) at ({cx:.0f}, {cy:.0f}, yard {gz:.0f}, yaw {yaw:.0f})")
    return (cx, cy)


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run
    build_materials()           # this job's own materials, in its own folder
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    built = []                  # (chapel name, block, cx, cy)

    try:
        blocks = OP.district_blocks("resort")
    except Exception as e:  # noqa: BLE001
        log(f"no resort blocks: {e}")
        blocks = []
    for i, block in enumerate(sorted(blocks, key=OP.seed)):
        if len(built) >= 3:
            break
        name, neon = CHAPELS[i % len(CHAPELS)]
        rng = random.Random(OP.seed("pvwcx-" + block))
        at = try_block(batch, clear, block, name, neon, rng)
        if at is not None:
            built.append((name, block, at[0], at[1]))
    if len(built) < 3:
        SKIPPED.append(f"row short ({len(built)}/3 fitted)")
        log(f"resort: only {len(built)} of 3 chapel sites fitted")

    batch.flush()
    log(f"chapels built: {len(built)}/3 " +
        (", ".join(f"{n} ({b})" for n, b, _, _ in built) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")


def write_log():
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-2000:]}")
try:
    write_log()
except Exception:  # noqa: BLE001
    pass
