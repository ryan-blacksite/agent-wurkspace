"""par_courtyard_jazz: Courtyard jazz gardens in the old town (SWARM.md job 822).

SWARM.md job table, row 822, word for word:
"| 822 | `par_courtyard_jazz` | Courtyard jazz gardens in the old town: a walled garden with a
little bandstand, bistro tables, string lights | `pcjzx_` | `City/Paradise/CourtyardJazz` |  | open |"

Governing text (SWARM.md "City build-out", "Outside cleanup" and "Wave 2 (Ryan, Dec 12 night):
jobs 80-111", plus the paradise-layer-8 rules that govern jobs 818-837, word for word where they bind):
- City build-out rules (RULES.md): "Additions only. Never replace, move, hide or delete anything
  already built... The only actors you destroy are your own prefix's, at the start of your run."
  "Import `unreal/Scripts/city_clear.py`, make one `Clearance(own_prefix=P, log=log)` at the
  start, and call `is_clear(...)` before you place each piece (or each group)... After you place
  something big, `claim(...)` its box. Stand things on `clear.ground(x, y)`, never on a guessed
  height." "Stay in your job's places."
- Look (City build-out / Outside cleanup): "whites, greys, glass, brushed and dark metal, no
  browns, real proportions, invented names"; Old Town itself (job 113): "stone and white-render
  three to five storey buildings round cobbled squares, wine bar rows with lit awnings and
  terraces, bistro courts with trees and string lights... Warm lit windows; stone, cream render,
  dark metal; no browns on facades."
- Paradise layer 8 (818-837): "own prefix and folder, `city_clear.Clearance` before every piece,
  stand on `clear.ground(x, y)`, skip and log where that finds nothing, invented names, no
  people, no real brands, no browns on furniture, never Ryan's tower, clear of every earlier
  job's pieces."
- Utopia rule (SWARM.md top): places to hang out and talk, added on top of what is built.

What it builds (label prefix pcjzx_, folder City/Paradise/CourtyardJazz; engine shapes and
existing materials only, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to three walled courtyard jazz gardens in Old Town (the eight ring-2-south blocks
  A-D x S7-S8, `district_plan.theme_blocks("oldtown")`), at most one per block, tried in
  `outskirts_plan.seed(block)` order. Each is a 32 x 24 m courtyard whose walls stay at least
  20 m inside its block line (never on a street, sidewalk or crossing), on dry traced land varying at most
  300 cm, checked whole with `Clearance.is_clear` before anything is built and claimed after.
  A site that fails while building is skipped whole, never half-built; a block with no clear
  interior spot is logged and passed.
- Each garden: pale-stone perimeter walls with a dark cap and a south gate (pillars, beam,
  hanging lit name sign, flanking lanterns); a gravel court with a cross of pale paver paths;
  a little bandstand at the west end (octagonal raised stage, ring of posts, conical roof with
  finial lantern, rear railing, entry steps, music stands, an upright piano and a small drum
  kit); six round bistro table sets (stone top, pedestal, three chairs facing their table,
  candle and glasses); a small drinks bar against the east wall (stone counter, brass rail,
  stools, canopy, back shelf with lit bottles); planters with small trees, shrubs and flowers
  along the walls; stone benches; string lights sagging across the court on segmented wires;
  lantern path lights and two capped warm point lights. Repeated parts are instanced (one ISM
  actor per part). No people, no real brands, no browns.

Run in the live editor (PC session only, after jobs 113/143 Old Town and its life):
    py "Scripts/par_courtyard_jazz.py"
Log: par_courtyard_jazz.txt next to this script. Safe to re-run: every reused material path is
loaded first (a missing asset stops the run before anything is destroyed), then every pcjzx_
actor is destroyed and the same gardens are rebuilt on the same blocks.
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
import city_plan as CP  # noqa: E402
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "pcjzx_"
FOLDER = "City/Paradise/CourtyardJazz"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
PL = "/Game/City/Plazas/"
PD = "/Game/Bay/ParkDetail/"
SG = "/Game/City/Signage/"
EXISTING = "/Game/City/RealBuildings/"
# Existing materials only, first choice first. Every path checked under unreal/Content/ on this branch.
MATS = {
    "gravel": ["/Game/Bay/M_Bay_Sand"],
    "pave": [LX + "M_Lifex_PaverField"],
    "paverborder": [PL + "M_PLZ_StoneDark"],
    "joint": [PL + "M_PLZ_StoneDark"],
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
    "wire": [LX + "M_Lifex_Wire"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

GARDEN_NAMES = ["MIDNIGHT BLUE COURT", "THE VELVET HORN GARDEN", "SABLE NOTE COURT"]
BAR_NAMES = ["HORN & HONEY", "THE VELVET NOTE", "MOONLIT HORN"]
SITE_W, SITE_D = 3200.0, 2400.0     # one courtyard, 32 x 24 m (local x by y at yaw 0)
MARGIN = 400.0                      # extra clear box round the walls (checked and claimed)
BLOCK_KEEP = 1700.0                 # keep the claimed box this far inside the block line (walls >= 21 m in)
FLAT_TOL = 300.0                    # max traced ground spread under a site (cm)
WATER_TOL = 5.0
MAX_GARDENS = 3
MAX_LIGHTS = 6
WALL_H = 260.0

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
                    log(f"material {key}: first choice missing, using {path}")
                break
        else:
            raise RuntimeError(f"no existing material for '{key}' (tried {', '.join(paths)})")
    if not eal.does_asset_exist(TEXT_MAT):
        raise RuntimeError(f"required text material missing: {TEXT_MAT}")
    for mesh in (CUBE, CYL, SPHERE, CONE):
        if unreal.load_asset(mesh) is None:
            raise RuntimeError(f"required engine mesh missing: {mesh}")
    log(f"materials: {len(M)} existing materials loaded, none created")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        log(f"mesh {mesh} did not load: {label} skipped")
        return None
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
        try:
            base = _m.get_base_material()
        except Exception:  # noqa: BLE001
            continue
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


NO_SHADOW = ("glow", "bulb", "glass", "lantern", "shelfglow", "wire", "gravel")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A garden builds into its own Batch, merged
    into the run batch only when the whole garden succeeds.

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
            raise KeyError(f"material key {mk!r} is not in MATS")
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
        Positive pitch raises local +x, as the fix notes for the city scripts record."""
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
            ism_actor(f"{label}_{mk or 'mesh'}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      M[mk] if mk else None, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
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
        log(f"  text alignment not set for {label}: {e}")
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
    c.set_editor_property("light_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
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

    def cone(self, label, mk, lx, ly, zc, diam, height, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + zc, diam, height, self.yaw + yaw, pitch, roll)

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
    """True when x, y is inside the River Walk keep-out (never build there). Old Town is far
    from it, but the check costs nothing and a moved district must stay safe."""
    if RWK is None:
        return False
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception:  # noqa: BLE001
        return False


# ------------------------------------------------------------------ small parts
def garden_tree(f, rng, lx, ly, z0, s=1.0):
    """A small leafy tree in a square stone planter: tapered-segment trunk, layered
    irregular leaf clusters (never one ball) with a few blooms."""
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


def flower_bed(f, rng, lx, ly, z0, length, width):
    """A low stone bed along a wall: soil, shrubs and flower edges."""
    f.box("bed_wall", "planter", lx, ly, z0, z0 + 42.0, length, width)
    f.box("bed_soil", "soil", lx, ly, z0 + 37.0, z0 + 41.0, length - 16.0, width - 16.0)
    n = max(2, int(length / 75.0))
    for i in range(n):
        x = lx - length / 2.0 + 38.0 + (length - 76.0) * i / max(1, n - 1)
        f.ell("bed_shrub", "shrub", x, ly + rng.uniform(-8.0, 8.0), z0 + 64.0, 34.0, width * 0.30, 29.0)
        f.ell("bed_flower", rng.choice(("flowerwhite", "flowerred")),
              x + (18.0 if i % 2 == 0 else -18.0), ly + (width * 0.28 if i % 2 else -width * 0.28),
              z0 + 46.0, 12.0, 10.0, 7.0)
    bump("flower beds")


def stone_bench(f, lx, ly, z0, yaw):
    """A stone garden bench: two supports and a slab seat, facing its local +x of turn."""
    bf = f.sub(lx, ly, yaw, 0.0)
    for sy in (-70.0, 70.0):
        bf.box("bench_leg", "stonedark", 0.0, sy, z0, z0 + 42.0, 40.0, 30.0)
    bf.box("bench_seat", "palestone", 0.0, 0.0, z0 + 42.0, z0 + 54.0, 60.0, 190.0)
    bump("benches")


def bistro_set(f, rng, lx, ly, z0, chairs=3):
    """A round bistro table with chairs facing it: stone top on a slim pedestal,
    candle and glasses on top. Chairs sit on the court (z0) and face the table centre."""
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


# ------------------------------------------------------------------ the garden pieces
def string_span(f, p1_local, p2_local, pz, sag=42.0, step=95.0):
    """One sagging festoon span between two local points at height pz: segmented wire
    through points on a sine sag, with a warm bulb at each step. World points come from
    the frame, so a turned garden carries its wires correctly."""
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


def build_garden_inframe(b, rng, cx, cy, ground_z, foot, garden_name, bar_name, yaw):
    """Queue one full jazz courtyard. Everything is placed through a single Frame at the
    garden centre, so yaw 0 and yaw 90 gardens are the same code path."""
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    f = Frame(b, cx, cy, 0.0, yaw)
    # terrace body and gravel court (local -hw..hw, -hd..hd), top of gravel = ground_z + 2
    f.box("terrace_body", "stone", 0.0, 0.0, foot, ground_z - 2.0, 2 * hw, 2 * hd)
    f.box("terrace_gravel", "gravel", 0.0, 0.0, ground_z - 2.0, ground_z + 2.0, 2 * hw, 2 * hd)
    court = ground_z + 2.0
    _paths_inframe(f, court, hw, hd)
    _walls_inframe(f, court, hw, hd, garden_name)
    _bandstand_inframe(f, rng, court)
    _bar_inframe(f, rng, court, hw, hd, bar_name)
    _string_inframe(f, court, hw, hd)
    # planter trees in the four corners, clear of the bandstand deck and the bar
    for (tx, ty) in ((-hw + 330.0, -hd + 330.0), (-hw + 330.0, hd - 330.0),
                     (hw - 330.0, -hd + 330.0), (hw - 330.0, hd - 330.0)):
        garden_tree(f, rng, tx, ty, court, rng.uniform(0.85, 1.05))
    # flower beds along the north and south inner walls, clear of the gate swing
    flower_bed(f, rng, -480.0, -hd + 240.0, court, 1500.0, 170.0)
    flower_bed(f, rng, 520.0, hd - 240.0, court, 1500.0, 170.0)
    # benches facing the court from the side walls
    stone_bench(f, -hw + 300.0, 0.0, court, 0.0)
    stone_bench(f, hw - 300.0, 0.0, court, 180.0)
    # six bistro sets off the paths, chairs facing their tables
    for (tx, ty) in ((-420.0, -580.0), (-420.0, 580.0), (280.0, -580.0),
                     (280.0, 580.0), (980.0, -580.0), (980.0, 580.0)):
        bistro_set(f, rng, tx, ty, court, chairs=3)
    for (bx2, by2) in ((-800.0, 185.0), (800.0, 185.0), (-800.0, -185.0), (800.0, -185.0)):
        f.box("path_bollard", "black", bx2, by2, court, court + 68.0, 12.0, 12.0)
        f.boxc("path_bollard_lantern", "lantern", bx2, by2, court + 78.0, 17.0, 17.0, 20.0)
        f.boxc("path_bollard_cap", "darkmetal", bx2, by2, court + 90.0, 21.0, 21.0, 4.0)
    bump("path bollards", 4)
    # lanterns on the north wall's court face
    for lx in (-hw + 520.0, hw - 520.0):
        f.boxc("wall_lantern", "lantern", lx, hd - 44.0, court + 190.0, 14.0, 14.0, 24.0)
        f.boxc("wall_lantern_cap", "darkmetal", lx, hd - 44.0, court + 210.0, 18.0, 18.0, 4.0)


def _paths_inframe(f, court, hw, hd):
    pw = 240.0
    f.box("path_base", "pave", 0.0, 0.0, court, court + 3.0, 2 * hw, pw)
    for by in (-pw / 2.0, pw / 2.0):
        f.box("path_border", "paverborder", 0.0, by, court, court + 4.0, 2 * hw, 14.0)
    x = -hw + 150.0
    while x <= hw - 60.0:
        if abs(x) > 420.0:
            f.box("path_joint", "joint", x, 0.0, court + 3.0, court + 4.2, 3.0, pw - 28.0)
        x += 150.0
    f.box("path_base", "pave", 0.0, 0.0, court + 0.6, court + 3.6, pw, 2 * hd)
    for bx in (-pw / 2.0, pw / 2.0):
        f.box("path_border", "paverborder", bx, 0.0, court + 0.6, court + 4.6, 14.0, 2 * hd)
    y = -hd + 150.0
    while y <= hd - 60.0:
        if abs(y) > 420.0:
            f.box("path_joint", "joint", 0.0, y, court + 3.6, court + 4.8, pw - 28.0, 3.0)
        y += 150.0
    bump("paths")


def _walls_inframe(f, court, hw, hd, name):
    wt = 40.0
    f.box("wall", "palestone", -hw + wt / 2.0, 0.0, court, court + WALL_H, wt, 2 * hd)
    f.box("wall_cap", "stonedark", -hw + wt / 2.0, 0.0, court + WALL_H, court + WALL_H + 8.0, wt + 8.0, 2 * hd + 8.0)
    f.box("wall", "palestone", hw - wt / 2.0, 0.0, court, court + WALL_H, wt, 2 * hd)
    f.box("wall_cap", "stonedark", hw - wt / 2.0, 0.0, court + WALL_H, court + WALL_H + 8.0, wt + 8.0, 2 * hd + 8.0)
    f.box("wall", "palestone", 0.0, hd - wt / 2.0, court, court + WALL_H, 2 * hw - 80.0, wt)
    f.box("wall_cap", "stonedark", 0.0, hd - wt / 2.0, court + WALL_H, court + WALL_H + 8.0, 2 * hw - 72.0, wt + 8.0)
    for gx0, gx1 in ((-hw + 40.0, -250.0), (250.0, hw - 40.0)):
        gx = (gx0 + gx1) / 2.0
        f.box("wall", "palestone", gx, -hd + wt / 2.0, court, court + WALL_H, gx1 - gx0, wt)
        f.box("wall_cap", "stonedark", gx, -hd + wt / 2.0, court + WALL_H, court + WALL_H + 8.0, gx1 - gx0 + 8.0, wt + 8.0)
    for gx in (-250.0, 250.0):
        f.box("gate_pillar", "stone", gx, -hd + wt / 2.0, court, court + WALL_H + 60.0, 60.0, 60.0)
        f.box("gate_cap", "stonedark", gx, -hd + wt / 2.0, court + WALL_H + 60.0, court + WALL_H + 72.0, 76.0, 76.0)
        f.boxc("gate_lantern", "lantern", gx, -hd + wt / 2.0, court + WALL_H + 91.0, 15.0, 15.0, 24.0)
        f.boxc("gate_lantern_cap", "darkmetal", gx, -hd + wt / 2.0, court + WALL_H + 105.0, 19.0, 19.0, 4.0)
    f.boxc("gate_beam", "darkmetal", 0.0, -hd + wt / 2.0, court + WALL_H + 44.0, 560.0, 22.0, 22.0)
    f.boxc("gate_sign", "black", 0.0, -hd + wt / 2.0, court + WALL_H - 30.0, 400.0, 12.0, 54.0)
    for hx in (-160.0, 160.0):
        f.box("gate_hanger", "darkmetal", hx, -hd + wt / 2.0, court + WALL_H - 24.0, court + WALL_H + 36.0, 4.0, 4.0)
    f.text("garden_name", name, 0.0, -hd + wt / 2.0 - 8.0, court + WALL_H - 30.0, 24.0, (255, 244, 224), yaw=-90.0)
    f.box("gate_step", "palestone", 0.0, -hd - 70.0, court - 30.0, court + 4.0, 500.0, 140.0)
    bump("gates")


def _bandstand_inframe(f, rng, court):
    """Bandstand in garden-local coords: centre (-1020, 0), stage facing +lx (the court)."""
    bf = f.sub(-1020.0, 0.0, 0.0)
    r = 380.0
    seg = 2 * math.pi * r / 8.0
    for k in range(8):
        a = k * 45.0 + 22.5
        bx = math.cos(math.radians(a)) * r
        by = math.sin(math.radians(a)) * r
        bf.boxc("stage_wall", "stone", bx, by, court + 35.0, seg + 3.0, 55.0, 70.0, yaw=a + 90.0)
        bf.boxc("stage_rim", "stonedark", bx, by, court + 73.0, seg + 3.0, 64.0, 8.0, yaw=a + 90.0)
    bf.cyl("stage_deck", "stonelight", 0.0, 0.0, court + 70.0, court + 79.0, r - 18.0)
    deck = court + 79.0
    for i in range(3):
        bf.boxc("stage_step", "palestone", r + 18.0 + i * 34.0, 0.0, deck - 24.0 - i * 24.0,
                36.0, 200.0, 14.0)
    for k in range(6):
        a = k * 60.0 + 30.0
        px = math.cos(math.radians(a)) * (r - 45.0)
        py = math.sin(math.radians(a)) * (r - 45.0)
        bf.cyl("stand_post", "darkmetal", px, py, deck, deck + 250.0, 6.0)
        bf.cyl("stand_post_base", "black", px, py, deck, deck + 10.0, 11.0)
    bf.cyl("stand_roof_ring", "darkmetal", 0.0, 0.0, deck + 250.0, deck + 262.0, r - 45.0)
    bf.cone("stand_roof", "darkmetal", 0.0, 0.0, deck + 262.0 + 105.0, 2 * (r + 30.0), 210.0)
    bf.cyl("stand_finial", "brass", 0.0, 0.0, deck + 472.0, deck + 496.0, 5.0)
    bf.boxc("stand_finial_lantern", "lantern", 0.0, 0.0, deck + 500.0, 20.0, 20.0, 28.0)
    bf.boxc("stand_finial_cap", "darkmetal", 0.0, 0.0, deck + 516.0, 26.0, 26.0, 5.0)
    # railing round the back (-lx) half, leaving the court side open
    pts = []
    for k in range(11):
        a = math.radians(95.0 + k * 17.0)
        pts.append((math.cos(a) * (r - 30.0), math.sin(a) * (r - 30.0)))
    for (px, py) in pts:
        bf.cyl("stand_rail_post", "darkmetal", px, py, deck, deck + 95.0, 2.5)
    for i in range(len(pts) - 1):
        for (label, dz, th) in (("stand_rail_top", deck + 95.0, 3.0), ("stand_rail_mid", deck + 50.0, 2.0)):
            p1l = (-1020.0 + pts[i][0], pts[i][1])
            p2l = (-1020.0 + pts[i + 1][0], pts[i + 1][1])
            x1, y1 = f.world(p1l[0], p1l[1])
            x2, y2 = f.world(p2l[0], p2l[1])
            f.b.seg(label, "darkmetal", (x1, y1, dz), (x2, y2, dz), th)
    for (mx, my) in ((120.0, -120.0), (150.0, 0.0), (120.0, 120.0)):
        bf.cyl("music_stand_pole", "black", mx, my, deck, deck + 108.0, 1.6)
        bf.cyl("music_stand_base", "black", mx, my, deck, deck + 4.0, 14.0)
        bf.boxc("music_stand_desk", "darkmetal", mx, my, deck + 118.0, 46.0, 34.0, 1.6, yaw=0.0, pitch=38.0)
    pf = bf.sub(-230.0, -60.0, 0.0)
    pf.box("piano_body", "black", 0.0, 0.0, deck, deck + 125.0, 55.0, 145.0)
    pf.box("piano_top", "darkmetal", 0.0, 0.0, deck + 125.0, deck + 131.0, 60.0, 150.0)
    pf.box("piano_keybed", "black", 42.0, 0.0, deck + 62.0, deck + 74.0, 30.0, 130.0)
    pf.box("piano_keys", "white", 56.0, 0.0, deck + 74.0, deck + 77.0, 12.0, 120.0)
    pf.box("piano_bench", "black", 95.0, 0.0, deck, deck + 48.0, 34.0, 90.0)
    bf.cylc("drum_bass", "black", -90.0, 150.0, deck + 34.0, 46.0, 34.0, yaw=0.0, pitch=90.0)
    bf.cylc("drum_bass_head", "white", -66.0, 150.0, deck + 34.0, 3.0, 30.0, yaw=0.0, pitch=90.0)
    bf.cyl("drum_tom", "darkmetal", -130.0, 110.0, deck + 62.0, deck + 86.0, 16.0)
    bf.cyl("drum_tom2", "darkmetal", -60.0, 195.0, deck + 62.0, deck + 86.0, 14.0)
    bf.cyl("cymbal_pole", "steel", -40.0, 210.0, deck, deck + 105.0, 1.8)
    bf.cylc("cymbal", "brass", -40.0, 210.0, deck + 108.0, 3.0, 24.0)
    bf.light("bandstand_glow", 40.0, 0.0, deck + 200.0, 320.0, 1100.0, (255, 205, 150))
    bump("bandstands")


def _bar_inframe(f, rng, court, hw, hd, bar_name):
    """Drinks bar against the east (+lx) wall, counter facing the court (-lx)."""
    bw, bd = 150.0, 1050.0
    bf = f.sub(hw - 430.0, 0.0, 0.0)
    for py in (-bd / 2.0 + 40.0, bd / 2.0 - 40.0):
        bf.box("bar_post", "black", -bw / 2.0 - 60.0, py, court, court + 260.0, 14.0, 14.0)
    bf.boxc("bar_canopy", "awning", -bw / 2.0 - 30.0, 0.0, court + 265.0, 190.0, bd + 120.0, 10.0)
    bf.boxc("bar_fascia", "black", -bw / 2.0 - 82.0, 0.0, court + 225.0, 10.0, bd + 40.0, 46.0)
    bf.text("bar_name", bar_name, -bw / 2.0 - 90.0, 0.0, court + 225.0, 23.0, (255, 244, 224), yaw=180.0)
    bf.box("bar_body", "stone", 0.0, 0.0, court, court + 105.0, bw, bd)
    bf.box("bar_top", "palestone", -6.0, 0.0, court + 105.0, court + 114.0, bw + 24.0, bd + 30.0)
    bf.boxc("bar_footrail", "brass", -bw / 2.0 - 22.0, 0.0, court + 31.0, 6.0, bd - 120.0, 6.0)
    for sy in (-320.0, 0.0, 320.0):
        bf.cyl("bar_stool_seat", "darkmetal", -bw / 2.0 - 85.0, sy, court + 62.0, court + 70.0, 22.0)
        bf.cyl("bar_stool_pole", "black", -bw / 2.0 - 85.0, sy, court + 6.0, court + 58.0, 3.0)
        bf.cyl("bar_stool_base", "black", -bw / 2.0 - 85.0, sy, court, court + 9.0, 20.0)
    wf = f.sub(hw - 75.0, 0.0, 0.0)
    wf.box("bar_cabinet", "black", 0.0, 0.0, court, court + 165.0, 55.0, bd - 140.0)
    for k in range(2):
        sz = court + 70.0 + k * 55.0
        wf.box("bar_shelf", "glass", -34.0, 0.0, sz - 2.0, sz + 2.0, 24.0, bd - 200.0)
        wf.box("bar_glow", "shelfglow", -34.0, 0.0, sz + 3.5, sz + 6.5, 18.0, bd - 210.0)
        for j in range(9):
            boty = -((bd - 260.0) / 2.0) + j * ((bd - 260.0) / 8.0) + rng.uniform(-6.0, 6.0)
            bh = rng.uniform(18.0, 28.0)
            wf.cyl("bar_bottle", rng.choice(("bottle", "bottle", "glass", "glow")),
                   -34.0, boty, sz + 2.0, sz + 2.0 + bh, rng.uniform(3.2, 4.4))
    for py in (-260.0, 260.0):
        bf.box("bar_pendant_wire", "darkmetal", -bw / 2.0 - 30.0, py, court + 200.0, court + 260.0, 2.0, 2.0)
        bf.boxc("bar_pendant", "lantern", -bw / 2.0 - 30.0, py, court + 189.0, 16.0, 16.0, 22.0)
    bf.light("bar_light", -bw / 2.0 - 60.0, 0.0, court + 225.0, 300.0, 1000.0, (255, 205, 150))
    bump("courtyard bars")


def _string_inframe(f, court, hw, hd):
    top = court + WALL_H + 8.0
    for lx in (-520.0, 260.0, 1040.0):
        string_span(f, (lx, -hd + 20.0), (lx, hd - 20.0), top, sag=46.0)
    # one short span across the bandstand front, pole to pole at deck-roof height
    string_span(f, (-1020.0, -335.0), (-1020.0, 335.0), court + 79.0 + 250.0, sag=22.0)


# ------------------------------------------------------------------ one garden on one block
def try_block(b, clear, block, garden_name, bar_name, rng):
    """Try block interiors (two turns, a small offset grid) as a garden site.
    Returns the centre or None; a garden that fails mid-build contributes nothing."""
    x0, x1, y0, y1 = OP.block(block)
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    offsets = [(0.0, 0.0), (600.0, -450.0), (-600.0, 450.0), (600.0, 450.0),
               (-600.0, -450.0), (0.0, 800.0), (0.0, -800.0)]
    for yaw in (0.0, 90.0):
        gx, gd = (hw + MARGIN, hd + MARGIN) if yaw == 0.0 else (hd + MARGIN, hw + MARGIN)
        for (ox, oy) in offsets:
            cx, cy = (x0 + x1) / 2.0 + ox, (y0 + y1) / 2.0 + oy
            if not (x0 + BLOCK_KEEP <= cx - gx and cx + gx <= x1 - BLOCK_KEEP
                    and y0 + BLOCK_KEEP <= cy - gd and cy + gd <= y1 - BLOCK_KEEP):
                continue  # keep clear of streets, sidewalks and the block's street wall
            if keepout(cx - hw, cy - hd) or keepout(cx + hw, cy + hd) or keepout(cx, cy):
                continue
            f = Frame(b, cx, cy, 0.0, yaw)
            pts_local = [(-hw, -hd), (hw, -hd), (-hw, hd), (hw, hd), (0.0, 0.0),
                         (-hw, 0.0), (hw, 0.0), (0.0, -hd), (0.0, hd)]
            zs = []
            ok = True
            for (lx, ly) in pts_local:
                qx, qy = f.world(lx, ly)
                if keepout(qx, qy):
                    ok = False
                    break
                z = land(clear, qx, qy)
                if z is None:
                    ok = False
                    break
                zs.append(z)
            if not ok or len(zs) != len(pts_local):
                continue
            if max(zs) - min(zs) > FLAT_TOL:
                continue
            gz = max(zs)
            foot = min(zs) - 120.0
            if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 1700.0,
                                  what=f"jazz courtyard {block}"):
                continue
            local = Batch()
            snap = dict(COUNT)
            try:
                build_garden_inframe(local, rng, cx, cy, gz, foot, garden_name, bar_name, yaw)
            except Exception as e:  # noqa: BLE001
                COUNT.clear()
                COUNT.update(snap)
                log(f"garden FAILED on {block}, nothing from it kept: {e}\n"
                    f"{traceback.format_exc()[-1200:]}")
                return None
            clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 1700.0)
            b.merge(local)
            log(f"built {garden_name} on {block} at ({cx:.0f}, {cy:.0f}, court {gz + 2.0:.0f}, yaw {yaw:.0f})")
            return (cx, cy)
    log(f"skip {block}: no interior spot with room for a courtyard")
    return None


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing asset stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    built = []                  # (block, cx, cy)

    blocks = DP.theme_blocks("oldtown")
    for block in sorted(blocks, key=OP.seed):
        if len(built) >= MAX_GARDENS:
            break
        rng = random.Random(OP.seed("pcjzx-" + block))
        garden_name = GARDEN_NAMES[len(built) % len(GARDEN_NAMES)]
        bar_name = BAR_NAMES[len(built) % len(BAR_NAMES)]
        at = try_block(batch, clear, block, garden_name, bar_name, rng)
        if at is not None:
            built.append((block, at[0], at[1]))
    if not built:
        SKIPPED.append("oldtown (nothing fitted)")
        log("oldtown: no block had room for a courtyard")
    else:
        log(f"oldtown: {len(built)} courtyard(s) placed")

    batch.flush()
    log(f"gardens built: {len(built)}/{MAX_GARDENS} " +
        (", ".join(f"{GARDEN_NAMES[i % len(GARDEN_NAMES)]} ({blk})"
                   for i, (blk, _, _) in enumerate(built)) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if len(built) < 2:
        log(f"ERROR: only {len(built)} garden(s) built; job 822 asks for courtyard jazz gardens "
            "in the old town (every block was tried; see the skip lines above)")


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
