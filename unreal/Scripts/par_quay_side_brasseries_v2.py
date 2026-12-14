"""par_quay_side_brasseries_v2: Quay-side brasseries on the old harbor quay (SWARM.md job 1085).

SWARM.md job table, row 1085, word for word:
"| 1085 | `par_quay_side_brasseries_v2` | Quay-side brasseries (requeued): glass-fronted brasseries on the old harbor quay with awnings and terrace tables | `pqbr2x_` | `City/Paradise/QuayBrasseries2` |  | open |"

Governing text (SWARM.md and RULES.md, word for word where they bind):
- "Additions only. Never replace, move, hide or delete anything already built... The only actors
  you destroy are your own prefix's, at the start of your run."
- "Import `unreal/Scripts/city_clear.py`, make one `Clearance(own_prefix=P, log=log)` at the
  start, and call `is_clear(...)` before you place each piece (or each group)... After you place
  something big, `claim(...)` its box. Stand things on `clear.ground(x, y)`, never on a guessed
  height." "Stay in your job's places."
- Paradise layer: "your own prefix and folder, `city_clear.Clearance` before every piece, stand on
  `clear.ground(x, y)`, skip and log where that finds nothing, invented names, no people, no real
  brands, no browns on furniture, never Ryan's tower, clear of every earlier job's pieces."
- Utopia rule (SWARM.md top): places to hang out and talk, added on top of what is built.

What it builds (label prefix pqbr2x_, folder City/Paradise/QuayBrasseries2; engine shapes and
existing materials only, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to three glass-fronted brasseries in a row on the land side of the old west harbor quay
  (tower_city_bay's west bank: boardwalk deck x 5600..6500, water east of x 6500), each facing
  east over the quay. Candidate centres run along the quay at x 3750 (building back x 2550,
  glass front x 4050, terrace edge x 4950, clear of the promenade palms at x 5300), tried
  south to north with two x fallbacks; at most three are built, each on dry traced land varying
  at most 250 cm, checked whole with `Clearance.is_clear` before anything is built and claimed
  after, so the boardwalk, railings, palms, Ryan's tower and every earlier job's pieces are
  never touched. A site that fails while building is skipped whole, never half-built.
- Each brasserie: a stone plinth and slab terrace; cream render walls with a dark stone base
  course; a full glass front (sill band, six navy-mullioned bays, a central double glass door,
  warm interior glow with a counter, stools, pendants and back-bar bottles visible through the
  glass); side windows in navy frames; a flat roof with parapet, planted roof boxes and a vent;
  a lit invented-name sign on the front fascia; a striped cream-and-navy awning on steel arms
  over the terrace; eight round terrace tables with chairs facing them, candles and glasses;
  planter trees and shrub planters at the terrace corners; a menu board by the door; bollard
  lanterns; festoon string lights sagging between the terrace posts; and two capped warm point
  lights with no shadows. Repeated parts are instanced (one ISM actor per part). No people, no
  real brands, no browns anywhere.

Run in the live editor (PC session only, after tower_city_bay and the quay detail):
    py "Scripts/par_quay_side_brasseries_v2.py"
Log: par_quay_side_brasseries_v2.txt next to this script. Safe to re-run: every reused material
path is loaded first (a missing asset stops the run before anything is destroyed), then every
pqbr2x_ actor is destroyed and the same brasseries are rebuilt on the same quay spots.
Model: Muse Ember 1.1 Free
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

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "pqbr2x_"
FOLDER = "City/Paradise/QuayBrasseries2"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
PL = "/Game/City/Plazas/"
PD = "/Game/Bay/ParkDetail/"
SG = "/Game/City/Signage/"
EXISTING = "/Game/City/RealBuildings/"
# Existing materials only, first choice first. Every path is one already used by the finished
# scripts par_courtyard_jazz.py and par_wine_bar_courtyards.py; each is re-checked at run time
# and a missing set stops the run before anything is destroyed (RULES.md checklist item 8).
MATS = {
    "stone": [SF + "MI_SF_Stone", PL + "M_PLZ_Stone"],
    "stonelight": [SF + "MI_SF_StoneLight", PL + "M_PLZ_White"],
    "palestone": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "stonedark": [PL + "M_PLZ_StoneDark"],
    "white": [PL + "M_PLZ_White"],
    "black": [LX + "M_Lifex_Black"],
    "darkmetal": [SF + "MI_SF_BlackMetal", PL + "M_PLZ_DarkMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel"],
    "brass": [SF + "MI_SF_BrassGold"],
    "glass": [SF + "MI_SF_Glass"],
    "tabletop": [LX + "M_Lifex_TableTop", PL + "M_PLZ_White"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "soil": [LX + "M_Lifex_Soil", PL + "M_PLZ_Soil"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a", PD + "MI_ParkX_Leaf_shrub_b"],
    "bark": [PD + "M_ParkX_Bark"],
    "flowerwhite": [LX + "M_Lifex_FlowerWhite"],
    "flowerred": [LX + "M_Lifex_FlowerRed"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "lantern": [EXISTING + "M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "shelfglow": [LX + "M_Lifex_ShelfGlow", SG + "M_SGN_GlowWarm"],
    "bottle": [SF + "MI_SF_Bottle", SF + "MI_SF_Glass"],
    "awning": [SF + "MI_SF_AwningCream"],
    "navy": ["/Game/City/Storefronts/M_SF_PlasterNavy"],
    "wire": [LX + "M_Lifex_Wire"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

BRASSERIE_NAMES = ["BRASSERIE VICTORINE", "MAISON DU PORT", "LE QUAI ARGENT"]
SITE_W, SITE_D = 2400.0, 3000.0       # one brasserie site, 24 x 30 m (local x by y at yaw 0)
MARGIN = 150.0                        # extra clear box round the site (checked and claimed)
FLAT_TOL = 250.0                      # max traced ground spread under a site (cm)
WATER_Z = -3750.0                     # bay water surface (tower_city_bay.WZ)
WATER_TOL = 5.0
MAX_BUILDINGS = 3
MAX_LIGHTS = 6
WALL_H = 430.0                        # brasserie wall height above the terrace slab

LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0}
M = {}
_capped = [False]
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only. A key with nothing loadable stops the run before anything is
    destroyed (RULES.md checklist item 8)."""
    for key, paths in MATS.items():
        for i, path in enumerate(paths):
            if not eal.does_asset_exist(path):
                continue
            mat = unreal.load_asset(path)
            if mat is not None:
                M[key] = mat
                if i:
                    log("material " + key + ": first choice missing, using " + path)
                break
        else:
            raise RuntimeError("no existing material for '" + key + "' (tried " + ", ".join(paths) + ")")
    if not eal.does_asset_exist(TEXT_MAT):
        raise RuntimeError("required text material missing: " + TEXT_MAT)
    for mesh in (CUBE, CYL, SPHERE):
        if unreal.load_asset(mesh) is None:
            raise RuntimeError("required engine mesh missing: " + mesh)
    log("materials: " + str(len(M)) + " existing materials loaded, none created")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        log("mesh " + mesh + " did not load: " + label + " skipped")
        return None
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a pqbr2x_ actor to clean up next run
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
    for _m in comp.get_materials():
        if _m is None:
            continue
        try:
            base = _m.get_base_material()
        except Exception:  # noqa: BLE001
            continue
        if base is not None and base.get_path_name() not in _flagged:
            _flagged.add(base.get_path_name())
            try:
                mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
            except Exception as e:  # noqa: BLE001
                log("  note: ISM usage not flagged on " + base.get_name() + ": " + str(e))
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glow", "bulb", "glass", "lantern", "shelfglow", "wire")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A brasserie builds into its own Batch, merged
    into the run batch only when the whole brasserie succeeds.

    NOTE: box/cyl/ell/cone take centre positions and full sizes (engine-centred shapes:
    cube 100 cm, cylinder 100 cm tall and across, sphere 100 cm, cone 100 cm across and
    tall), while Frame.box takes bottom/top heights above the frame. They must not be mixed up.
    """

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in MATS:
            raise KeyError("material key " + repr(mk) + " is not in MATS")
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

    def ell(self, label, mk, x, y, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, zc, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def cone(self, label, mk, x, y, zc, diam, height, yaw=0.0, pitch=0.0, roll=0.0):
        if min(diam, height) < 0.5:
            return
        self._put(label, CONE, mk, xform(x, y, zc, yaw, pitch, roll, diam / 100.0, diam / 100.0, height / 100.0))

    def seg(self, label, mk, p1, p2, thick=2.2):
        """A thin straight bar between two world points (string-light wire runs).
        Positive pitch raises local +x."""
        dx, dy, dz = p2[0] - p1[0], p2[1] - p1[1], p2[2] - p1[2]
        length = math.sqrt(dx * dx + dy * dy + dz * dz)
        if length < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
        self.box(label, mk, (p1[0] + p2[0]) / 2.0, (p1[1] + p2[1]) / 2.0, (p1[2] + p2[2]) / 2.0,
                 length, thick, thick, yaw, pitch, 0.0)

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
            shadow = not (mk and any(w in mk for w in NO_SHADOW))
            ism_actor(label + "_" + (mk or "mesh") + "_" + mesh.rsplit("/", 1)[-1], mesh,
                      M[mk] if mk else None, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log("instanced " + str(n) + " pieces in " + str(len(self.q)) + " actors; "
            + str(len(self.texts)) + " signs; " + str(len(self.lights)) + " lights")
        self.q, self.texts, self.lights = {}, [], []


_text_mat = [None, False]


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (0 faces +x, 90 faces +y)."""
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                   unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", text)
    except Exception:  # noqa: BLE001
        c.set_text(text)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log("  text alignment not set for " + label + ": " + str(e))
    if not _text_mat[1]:
        _text_mat[1] = True
        if eal.does_asset_exist(TEXT_MAT):
            _text_mat[0] = unreal.load_asset(TEXT_MAT)
    if _text_mat[0] is not None:
        try:
            c.set_editor_property("text_material", _text_mat[0])
        except Exception:  # noqa: BLE001
            pass
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + label + "_" + str(SEQ["text"]))
    SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
        if not _capped[0]:
            _capped[0] = True
            log("  light cap reached (" + str(MAX_LIGHTS) + "): the rest of the lights are emissive only")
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
    a.set_actor_label(P + label + "_" + str(SEQ["light"]))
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

    def cylc(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll, ry)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw, pitch, roll)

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
    if z is None or abs(z - WATER_Z) <= WATER_TOL:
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


# ------------------------------------------------------------------ small parts
def planter_tree(f, rng, lx, ly, z0, s=1.0):
    """A small leafy tree in a square stone planter: planter, soil, tapered trunk and
    layered irregular leaf clusters (never one ball) with a few blooms."""
    f.box("tree_planter", "planter", lx, ly, z0, z0 + 55.0, 150.0, 150.0)
    f.box("tree_planter_rim", "stonedark", lx, ly, z0 + 48.0, z0 + 56.0, 160.0, 160.0)
    f.box("tree_soil", "soil", lx, ly, z0 + 53.0, z0 + 56.0, 132.0, 132.0)
    f.cyl("tree_trunk", "bark", lx, ly, z0 + 48.0, z0 + 300.0 * s, 12.0 * s)
    f.cyl("tree_limb", "bark", lx, ly, z0 + 230.0 * s, z0 + 320.0 * s, 6.0 * s)
    blobs = [(0.0, 0.0, 360.0, 125.0), (85.0, 45.0, 305.0, 78.0),
             (-80.0, -40.0, 315.0, 72.0), (30.0, -85.0, 290.0, 60.0)]
    for dx, dy, hz, r in blobs:
        f.ell("tree_leaf", rng.choice(("leaf", "leaf", "shrub")),
              lx + dx * s, ly + dy * s, z0 + hz * s,
              r * s, r * 0.82 * s, r * 0.52 * s, yaw=rng.uniform(0.0, 360.0))
    f.ell("tree_bloom", rng.choice(("flowerwhite", "flowerred")),
          lx + 45.0 * s, ly - 25.0 * s, z0 + 385.0 * s, 32.0 * s, 26.0 * s, 19.0 * s)
    bump("planter trees")


def shrub_planter(f, rng, lx, ly, z0, length, width):
    """A low stone planter with shrubs and flower edges: soil top, shrub row, blooms."""
    f.box("planter_box", "planter", lx, ly, z0, z0 + 42.0, length, width)
    f.box("planter_soil", "soil", lx, ly, z0 + 37.0, z0 + 41.0, length - 16.0, width - 16.0)
    n = max(2, int(length / 75.0))
    for i in range(n):
        x = lx - length / 2.0 + 38.0 + (length - 76.0) * i / max(1, n - 1)
        f.ell("planter_shrub", "shrub", x, ly + rng.uniform(-8.0, 8.0), z0 + 64.0, 34.0, width * 0.30, 29.0)
        f.ell("planter_flower", rng.choice(("flowerwhite", "flowerred")),
              x + (18.0 if i % 2 == 0 else -18.0), ly + (width * 0.28 if i % 2 else -width * 0.28),
              z0 + 46.0, 12.0, 10.0, 7.0)
    bump("shrub planters")


def bistro_set(f, rng, lx, ly, z0, chairs=3):
    """A round bistro table with chairs facing it: stone top on a slim pedestal,
    candle and glasses on top. Chairs sit on the terrace (z0) and face the table centre."""
    f.cyl("table_top", "tabletop", lx, ly, z0 + 71.0, z0 + 76.0, 46.0)
    f.cyl("table_rim", "darkmetal", lx, ly, z0 + 68.0, z0 + 71.0, 47.0)
    f.cyl("table_pole", "black", lx, ly, z0 + 8.0, z0 + 68.0, 4.0)
    f.cyl("table_base", "black", lx, ly, z0, z0 + 8.0, 26.0)
    f.cyl("table_candle", "lantern", lx + rng.uniform(-8.0, 8.0), ly + rng.uniform(-8.0, 8.0),
          z0 + 76.0, z0 + 88.0, 4.0)
    for k in range(2):
        a = rng.uniform(0.0, 360.0)
        gx, gy = lx + 24.0 * math.cos(math.radians(a)), ly + 24.0 * math.sin(math.radians(a))
        f.cyl("table_glass", "glass", gx, gy, z0 + 76.0, z0 + 88.0, 3.2)
    start = rng.uniform(0.0, 360.0)
    for k in range(chairs):
        a = math.radians(start + k * 360.0 / chairs)
        cx, cyy = lx + 82.0 * math.cos(a), ly + 82.0 * math.sin(a)
        yaw = math.degrees(math.atan2(-math.sin(a), -math.cos(a)))  # chair faces the table
        cf = f.sub(cx, cyy, yaw, 0.0)
        cf.box("chair_seat", "black", 0.0, 0.0, z0 + 44.0, z0 + 48.0, 44.0, 42.0)
        cf.box("chair_back", "black", -20.0, 0.0, z0 + 44.0, z0 + 88.0, 4.0, 42.0)
        cf.box("chair_back_top", "darkmetal", -20.0, 0.0, z0 + 82.0, z0 + 88.0, 5.0, 44.0)
        for (lx2, ly2) in ((-17.0, -17.0), (-17.0, 17.0), (17.0, -17.0), (17.0, 17.0)):
            cf.cyl("chair_leg", "darkmetal", lx2, ly2, z0, z0 + 44.0, 1.8)
    bump("bistro sets")


def string_span(f, p1_local, p2_local, pz, sag=42.0, step=95.0):
    """One sagging festoon span between two local points at height pz: segmented wire
    through points on a sine sag, with a warm bulb at each step. World points come from
    the frame, so a turned brasserie carries its wires correctly."""
    x1, y1 = f.world(p1_local[0], p1_local[1])
    x2, y2 = f.world(p2_local[0], p2_local[1])
    span = math.hypot(x2 - x1, y2 - y1)
    n = max(2, int(span / step))
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        x = x1 + (x2 - x1) * t
        y = y1 + (y2 - y1) * t
        z = pz - sag * math.sin(math.pi * t)
        pts.append((x, y, z))
    for i in range(n):
        f.b.seg("string_wire", "wire", pts[i], pts[i + 1], 2.2)
    for i in range(1, n):
        x, y, z = pts[i]
        f.b.ell("string_bulb", "bulb", x, y, z - 9.0, 4.5, 4.5, 6.5)
        bump("string bulbs")
    bump("string spans")


# ------------------------------------------------------------------ one brasserie
def build_brasserie_inframe(b, rng, cx, cy, ground_z, foot, name):
    """Queue one full quay-side brasserie. Everything is placed through a single Frame at
    the site centre (yaw 0: +lx east toward the bay, +ly north)."""
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    f = Frame(b, cx, cy, 0.0, 0.0)
    court = ground_z + 6.0                      # top of the terrace slab
    # plinth body under the whole site, then the pale terrace slab 2 cm proud of it
    f.box("plinth_body", "stone", 0.0, 0.0, foot, court - 4.0, 2 * hw, 2 * hd)
    f.box("terrace_slab", "stonelight", 0.0, 0.0, court - 4.0, court, 2 * hw, 2 * hd)
    # dark stone base course round the building footprint, walls stand on the slab
    f.box("base_course", "stonedark", -450.0, 0.0, court, court + 30.0, 1560.0, 3060.0)
    # back and side walls (cream render), front is glass (built below)
    wt = 30.0
    f.box("wall_back", "palestone", -1200.0 + wt / 2.0, 0.0, court, court + WALL_H, wt, 2 * hd)
    for sy in (-1.0, 1.0):
        f.box("wall_side", "palestone", -450.0, sy * (hd - wt / 2.0), court, court + WALL_H,
              1500.0, wt)
        # two side windows per side: navy frame proud of the wall, glass pane, sill
        for wx in (-880.0, -140.0):
            f.boxc("side_window_frame", "navy", wx, sy * (hd + 2.0), court + 200.0, 320.0, 8.0, 180.0)
            f.boxc("side_window_glass", "glass", wx, sy * (hd + 1.0), court + 200.0, 290.0, 6.0, 155.0)
            f.boxc("side_window_sill", "stonedark", wx, sy * (hd + 6.0), court + 104.0, 340.0, 20.0, 8.0)
    # front: stone sill band, navy mullions, glass panes, stone lintel (lx = 300 plane)
    front = 300.0
    f.box("front_sill", "stone", front, 0.0, court, court + 55.0, 34.0, 2 * hd)
    f.box("front_lintel", "palestone", front, 0.0, court + 305.0, court + WALL_H, 34.0, 2 * hd)
    for my in (-1500.0, -1000.0, -500.0, 0.0, 500.0, 1000.0, 1500.0):
        f.box("front_mullion", "darkmetal", front, my, court + 55.0, court + 305.0, 26.0, 12.0)
    for bay in (-1250.0, -750.0, -250.0, 250.0, 750.0, 1250.0):
        f.box("front_glass", "glass", front, bay, court + 58.0, court + 302.0, 4.0, 484.0)
    # central double glass door in the middle two bays, darkmetal frame and handles
    for dy in (-250.0, 250.0):
        f.box("door_frame", "darkmetal", front + 4.0, dy, court + 58.0, court + 298.0, 10.0, 496.0)
        hy = -40.0 if dy < 0 else 40.0   # handle near the centre post
        f.box("door_handle", "steel", front + 12.0, hy, court + 130.0, court + 190.0, 5.0, 5.0)
    f.box("door_centre_post", "darkmetal", front + 4.0, 0.0, court + 58.0, court + 298.0, 12.0, 10.0)
    # door lanterns flanking the entrance
    for ly in (-640.0, 640.0):
        f.boxc("door_lantern", "lantern", front + 26.0, ly, court + 232.0, 18.0, 18.0, 30.0)
        f.boxc("door_lantern_cap", "darkmetal", front + 26.0, ly, court + 252.0, 24.0, 24.0, 5.0)
    # lit name sign on a black board proud of the lintel
    f.boxc("sign_board", "black", front + 22.0, 0.0, court + 368.0, 14.0, 2200.0, 76.0)
    f.text("brasserie_name", name, front + 32.0, 0.0, court + 368.0, 34.0, (255, 244, 224), yaw=0.0)
    # flat roof slab, parapet rim, planted roof boxes and a vent
    f.box("roof_slab", "stonedark", -450.0, 0.0, court + WALL_H, court + WALL_H + 22.0, 1580.0, 3080.0)
    for sy in (-1.0, 1.0):
        f.box("parapet_side", "palestone", -450.0, sy * (hd + 10.0), court + WALL_H + 22.0,
              court + WALL_H + 58.0, 1580.0, 24.0)
    f.box("parapet_back", "palestone", -1200.0, 0.0, court + WALL_H + 22.0, court + WALL_H + 58.0,
          24.0, 3080.0)
    f.box("parapet_front", "palestone", front + 40.0, 0.0, court + WALL_H + 22.0, court + WALL_H + 58.0,
          24.0, 3080.0)
    for rx in (-950.0, -450.0, 50.0):
        f.box("roof_planter", "planter", rx, -1100.0, court + WALL_H + 22.0, court + WALL_H + 64.0,
              330.0, 520.0)
        f.ell("roof_shrub", "shrub", rx, -1100.0, court + WALL_H + 92.0, 150.0, 230.0, 42.0)
    f.cyl("roof_vent", "darkmetal", -1000.0, 1200.0, court + WALL_H + 22.0, court + WALL_H + 110.0, 22.0)
    f.cyl("roof_vent_cap", "black", -1000.0, 1200.0, court + WALL_H + 110.0, court + WALL_H + 122.0, 34.0)
    _interior_inframe(f, rng, court)
    _awning_inframe(f, court)
    _terrace_inframe(f, rng, court, name)
    bump("brasseries")


def _interior_inframe(f, rng, court):
    """Interior seen through the glass front: warm back glow, back-bar with bottles,
    a stone counter with stools and pendants, two set tables."""
    f.box("interior_carpet", "navy", -450.0, 0.0, court + 0.6, court + 3.0, 1440.0, 2880.0)
    f.boxc("back_glow", "shelfglow", -1160.0, 0.0, court + 210.0, 12.0, 1900.0, 260.0)
    f.box("back_bar", "black", -1120.0, 0.0, court, court + 120.0, 70.0, 1900.0)
    for k in range(2):
        sz = court + 95.0 + k * 70.0
        f.box("back_shelf", "glass", -1090.0, 0.0, sz - 2.0, sz + 2.0, 26.0, 1700.0)
        for j in range(11):
            boty = -760.0 + j * 152.0 + rng.uniform(-6.0, 6.0)
            bh = rng.uniform(20.0, 30.0)
            f.cyl("back_bottle", rng.choice(("bottle", "bottle", "glass")),
                  -1090.0, boty, sz + 2.0, sz + 2.0 + bh, rng.uniform(3.4, 4.6))
    # counter along the south half of the front, stools facing it, pendants above
    f.box("counter_body", "stone", 90.0, 650.0, court, court + 105.0, 170.0, 1300.0)
    f.box("counter_top", "palestone", 84.0, 650.0, court + 105.0, court + 115.0, 200.0, 1340.0)
    f.boxc("counter_footrail", "brass", -2.0, 650.0, court + 30.0, 6.0, 1100.0, 6.0)
    for sy in (250.0, 650.0, 1050.0):
        f.cyl("counter_stool_seat", "darkmetal", -45.0, sy, court + 62.0, court + 70.0, 22.0)
        f.cyl("counter_stool_pole", "black", -45.0, sy, court + 6.0, court + 58.0, 3.0)
        f.cyl("counter_stool_base", "black", -45.0, sy, court, court + 9.0, 20.0)
    for py in (250.0, 650.0, 1050.0):
        f.box("pendant_wire", "darkmetal", 90.0, py, court + 300.0, court + WALL_H, 3.0, 3.0)
        f.boxc("pendant_lamp", "lantern", 90.0, py, court + 282.0, 20.0, 20.0, 32.0)
    # two set tables inside, chairs facing them
    bistro_set(f, rng, -520.0, -820.0, court + 3.0, chairs=3)
    bistro_set(f, rng, -520.0, -140.0, court + 3.0, chairs=3)
    f.light("interior_glow", -300.0, 0.0, court + 330.0, 280.0, 1100.0, (255, 205, 150))
    bump("interiors")


def _awning_inframe(f, court):
    """Striped cream-and-navy awning over the terrace: sloped stripes from the front wall
    down to the terrace posts, steel arms underneath, a dark edge bar."""
    # slope: high at the wall (lx 300, z court+335) to low at the posts (lx 1150, z court+262)
    pitch = -math.degrees(math.atan2(335.0 - 262.0, 1150.0 - 300.0))
    for i in range(10):
        ly = -1350.0 + i * 300.0
        mk = "awning" if i % 2 == 0 else "navy"
        f.boxc("awning_stripe", mk, 725.0, ly, court + 298.0, 880.0, 300.0, 4.0, pitch=pitch)
    f.boxc("awning_edge", "darkmetal", 1152.0, 0.0, court + 258.0, 10.0, 3020.0, 12.0)
    for py in (-1400.0, -470.0, 470.0, 1400.0):
        x1, y1 = f.world(300.0, py)
        x2, y2 = f.world(1140.0, py)
        f.b.seg("awning_arm", "steel", (x1, y1, court + 320.0), (x2, y2, court + 256.0), 3.0)
        f.cyl("terrace_post", "black", 1150.0, py, court, court + 262.0, 5.0)
        f.cyl("terrace_post_base", "darkmetal", 1150.0, py, court, court + 8.0, 14.0)
    bump("awnings")


def _terrace_inframe(f, rng, court, name):
    """Terrace furniture: eight round table sets under the awning, planter trees and shrub
    planters at the corners, a menu board by the door, bollard lanterns, festoon strings."""
    for (tx, ty) in ((640.0, -1120.0), (640.0, -380.0), (640.0, 380.0), (640.0, 1120.0)):
        bistro_set(f, rng, tx, ty, court, chairs=3)
    for (tx, ty) in ((960.0, -1120.0), (960.0, -380.0), (960.0, 380.0), (960.0, 1120.0)):
        bistro_set(f, rng, tx, ty, court, chairs=2)
    planter_tree(f, rng, 1060.0, 1330.0, court, rng.uniform(0.9, 1.05))
    planter_tree(f, rng, 1060.0, -1330.0, court, rng.uniform(0.9, 1.05))
    shrub_planter(f, rng, 460.0, 1330.0, court, 420.0, 170.0)
    shrub_planter(f, rng, 460.0, -1330.0, court, 420.0, 170.0)
    # menu A-board by the door: sloped dark board with a pale face, two feet
    mf = f.sub(480.0, -430.0, 18.0, 0.0)
    mf.boxc("menu_board", "black", 0.0, 0.0, court + 40.0, 62.0, 78.0, 4.0, pitch=-18.0)
    mf.boxc("menu_face", "white", 3.0, 0.0, court + 42.0, 52.0, 66.0, 3.0, pitch=-18.0)
    mf.box("menu_foot", "darkmetal", -18.0, -30.0, court, court + 6.0, 10.0, 12.0)
    mf.box("menu_foot", "darkmetal", -18.0, 30.0, court, court + 6.0, 10.0, 12.0)
    # bollard lanterns along the terrace's east edge
    for by in (-935.0, 0.0, 935.0):
        f.box("terrace_bollard", "black", 1140.0, by, court, court + 68.0, 12.0, 12.0)
        f.boxc("bollard_lantern", "lantern", 1140.0, by, court + 78.0, 17.0, 17.0, 20.0)
        f.boxc("bollard_cap", "darkmetal", 1140.0, by, court + 90.0, 21.0, 21.0, 4.0)
    bump("terrace bollards", 3)
    # festoon strings: across the post line, and diagonally back to the front corners
    string_span(f, (1150.0, -1400.0), (1150.0, 1400.0), court + 262.0, sag=48.0)
    string_span(f, (1150.0, -1400.0), (330.0, -1420.0), court + 318.0, sag=30.0)
    string_span(f, (1150.0, 1400.0), (330.0, 1420.0), court + 318.0, sag=30.0)
    f.light("terrace_glow", 800.0, 0.0, court + 230.0, 200.0, 900.0, (255, 205, 150))
    bump("terraces")


# ------------------------------------------------------------------ one site on the quay
def try_site(b, clear, cx, cy, name, rng):
    """Try one quay-side spot as a brasserie site. Returns the centre or None; a brasserie
    that fails mid-build contributes nothing."""
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    gx, gd = hw + MARGIN, hd + MARGIN
    if keepout(cx - hw, cy - hd) or keepout(cx + hw, cy + hd) or keepout(cx, cy):
        return None
    f = Frame(b, cx, cy, 0.0, 0.0)
    pts_local = [(-hw, -hd), (hw, -hd), (-hw, hd), (hw, hd), (0.0, 0.0),
                 (-hw, 0.0), (hw, 0.0), (0.0, -hd), (0.0, hd)]
    zs = []
    for (lx, ly) in pts_local:
        qx, qy = f.world(lx, ly)
        if keepout(qx, qy):
            return None
        z = land(clear, qx, qy)
        if z is None:
            return None
        zs.append(z)
    if max(zs) - min(zs) > FLAT_TOL:
        return None
    gz = max(zs)
    foot = min(zs) - 150.0
    if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 760.0,
                          what="brasserie " + name + " at " + str(int(cx)) + "," + str(int(cy))):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        build_brasserie_inframe(local, rng, cx, cy, gz, foot, name)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log("brasserie FAILED at " + str(int(cx)) + "," + str(int(cy)) + ", nothing from it kept: "
            + str(e) + "\n" + traceback.format_exc()[-1200:])
        return None
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 760.0)
    b.merge(local)
    log("built " + name + " at (" + str(int(cx)) + ", " + str(int(cy)) + ", terrace "
        + format(gz + 6.0, ".0f") + ")")
    return (cx, cy)


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing asset stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log("removed " + str(len(gone)) + " old " + P + "* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    built = []                  # (name, cx, cy)

    # candidate centres along the west quay land side, south to north; three x fallbacks
    cys = [-9000.0 + 1500.0 * i for i in range(11)]     # -9000 .. 6000
    for cx in (3750.0, 4150.0, 3350.0):
        if len(built) >= MAX_BUILDINGS:
            break
        for cy in cys:
            if len(built) >= MAX_BUILDINGS:
                break
            rng = random.Random(P + str(int(cx)) + "-" + str(int(cy)))
            name = BRASSERIE_NAMES[len(built) % len(BRASSERIE_NAMES)]
            at = try_site(batch, clear, cx, cy, name, rng)
            if at is not None:
                built.append((name, at[0], at[1]))
    if not built:
        SKIPPED.append("west quay land side (nothing fitted)")
        log("west quay: no spot had room for a brasserie")
    else:
        log("west quay: " + str(len(built)) + " brasserie(s) placed")

    batch.flush()
    names = ", ".join(nm + " (" + str(int(x)) + "," + str(int(y)) + ")" for nm, x, y in built)
    log("brasseries built: " + str(len(built)) + "/" + str(MAX_BUILDINGS) + " " + (names or "none"))
    log("placed: " + ", ".join(k + " " + str(v) for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + "; spots not clear: " + str(clear.skipped))
    if len(built) < 2:
        log("ERROR: only " + str(len(built)) + " brasserie(s) built; job 1085 asks for quay-side "
            "brasseries on the old harbor quay (every candidate spot was tried; see the skip lines above)")


def write_log():
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


try:
    run()
except Exception as e:  # noqa: BLE001
    log("FAILED: " + str(e) + "\n" + traceback.format_exc()[-2000:])
try:
    write_log()
except Exception:  # noqa: BLE001
    pass
