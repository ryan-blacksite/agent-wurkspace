"""par_courtyard_pools_old_town_v2: Courtyard pools in old town hotels (requeued) (SWARM.md job 1072).

SWARM.md job table, row 1072, word for word:
"| 1072 | `par_courtyard_pools_old_town_v2` | Courtyard pools in old town hotels (requeued): arched stone
courtyards around a tiled pool with palms and a bar | `pcpo2x_` | `City/Paradise/OldTownPools2` |  | open |"

The earlier attempt at this job handed in nothing, so this is the requeued row under a new id, prefix and
folder; there is no earlier script to start from.

Governing text (SWARM.md top / paradise-layer rules and RULES.md "City build-out rules"):
"add-only hangouts for every family: own prefix and folder, `city_clear.Clearance` before every piece,
stand on `clear.ground(x, y)`, skip and log where that finds nothing, invented names, no people, no real
brands, no browns on furniture, never Ryan's tower, clear of every earlier job's pieces... Every merge
gate and RULES.md rule holds. No final pass."
RULES.md: "Additions only. Never replace, move, hide or delete anything already built... The only actors
you destroy are your own prefix's, at the start of your run." "Import `unreal/Scripts/city_clear.py`,
make one `Clearance(own_prefix=P, log=log)` at the start, and call `is_clear(...)` before you place each
piece (or each group)... After you place something big, `claim(...)` its box. Stand things on
`clear.ground(x, y)`, never on a guessed height." "Stay in your job's places."
Old Town's own look (job 113): "stone and white-render three to five storey buildings round cobbled
squares, wine bar rows with lit awnings and terraces, bistro courts with trees and string lights...
Warm lit windows; stone, cream render, dark metal; no browns on facades." This job matches it: pale
stone, dark stone caps, black marble tile, dark metal, brass, warm light, green planting. No browns.

What it builds (label prefix pcpo2x_, folder City/Paradise/OldTownPools2; engine shapes, existing
materials and the city's real palm mesh only, no new assets, nothing hidden, nothing removed except
its own prefix, no save/delete/shell calls):
- Up to three hotel courtyard pools in Old Town (the eight ring-2-south blocks A-D x S7-S8,
  `district_plan.theme_blocks("oldtown")`), at most one per block, tried in `outskirts_plan.seed(block)`
  order at yaw 0 and 90 on a small offset grid. Each is a 34 x 26 m walled court whose claimed box stays
  at least 17 m inside its block line (never on a street, sidewalk or crossing), on dry traced land
  varying at most 300 cm, checked whole with `Clearance.is_clear` before anything is built and claimed
  after. A site that fails while building is skipped whole, never half-built.
- Each court is ringed by an arched stone arcade on all four sides of it: stone piers with bases and
  capitals, a voussoir arch ring over every bay (stepped spandrel fill above the ring, a pale
  entablature band and a dark coping course), and a low stone balustrade wall with a dark cap between
  the piers. The south middle bay is the gate: taller gate opening with a hanging lit invented hotel
  name sign, hangers and a threshold step outside. The east middle bay opens onto the bar.
- In the middle, a tiled pool built as deck strips round an OPEN basin (never water inside a solid
  slab): black-marble tiled floor and inner walls, the city's water plane 45 cm below the deck, proud
  pale-stone coping (two stepped courses) round the water edge, submerged entry steps at the west end
  and an underwater bench ledge along the north wall that reads through the surface, and a pale paver
  path from the gate to the pool.
- Around it: the real palm mesh in square stone planters (four corners, two flanking the gate),
  loungers on the south and north decks facing the water, two bistro sets (one with a market umbrella)
  with chairs facing their tables, flower beds along the north and south arcade walls, topiary at the
  bar front, two lantern posts, festoon string lights sagging across the pool between the arcades, and
  three capped warm point lights (pool, bar, gate).
- A bar against the east arcade facing the pool: stone counter with a pale top and brass foot rail,
  three stools, a slanted cream canopy on four posts with pendants, a back-bar cabinet against the
  arcade with two glass shelves, a warm glow strip and bottles, and the lit invented bar name on the
  canopy fascia.
Repeated parts are instanced (one ISM actor per part and material). No people, no real brands, no browns.

Run in the live editor (PC session only, after jobs 113/143 Old Town and its life):
    py "Scripts/par_courtyard_pools_old_town_v2.py"
Log: par_courtyard_pools_old_town_v2.txt next to this script. Safe to re-run: it loads every material
and the palm mesh first (a missing asset stops the run before anything is destroyed), then destroys
only pcpo2x_ actors and rebuilds the same courtyards on the same blocks.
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

P = "pcpo2x_"
FOLDER = "City/Paradise/OldTownPools2"

SF = "/Game/City/Storefronts/MI/"
SF0 = "/Game/City/Storefronts/"
LX = "/Game/City/StreetLife/"
PL = "/Game/City/Plazas/"
PD = "/Game/Bay/ParkDetail/"
EX = "/Game/Materials/Exterior/"
# Existing materials only, first choice first. Every path checked under unreal/Content/ on this branch
# (the same choices as amen_oldtown.py and par_courtyard_jazz.py, both merged and run by the PC).
# A key with nothing loadable stops the run before anything is destroyed (RULES checklist item 8).
MATS = {
    "stone": [SF + "MI_SF_Stone", PL + "M_PLZ_Stone"],
    "palestone": [SF + "MI_SF_PaleStone", SF + "MI_SF_StoneLight"],
    "stonedark": [PL + "M_PLZ_StoneDark", SF + "MI_SF_BlackStone"],
    "basin_tile": [EX + "M_Ext_BlackMarble", SF + "MI_SF_BlackStone"],
    "pavers": [LX + "M_Lifex_PaverField", "/Game/City/RealBuildings/M_RB_Pavers"],
    "pavers_light": [PD + "MI_ParkX_Pave", LX + "M_Lifex_PaverField"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", PL + "M_PLZ_DarkMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "water": [PL + "M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "glass": [SF + "MI_SF_Glass", SF0 + "M_SF_Glass"],
    "bottle": [SF + "MI_SF_Bottle", SF + "MI_SF_Glass"],
    "awning": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "umbrella": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "cushion": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", PL + "M_PLZ_Soil"],
    "leaf": [PD + "MI_ParkX_Leaf_shrub_a", PD + "MI_ParkX_Leaf_plane"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "lantern": ["/Game/City/RealBuildings/M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "shelf_glow": [LX + "M_Lifex_ShelfGlow", "/Game/City/Signage/M_SGN_GlowWarm"],
    "wire": [LX + "M_Lifex_Wire", PL + "M_PLZ_DarkMetal"],
}
TEXT_MAT = SF0 + "M_SF_Text"
MESHES = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",   # 470 cm tall at scale 1, pivot at the base
}

HOTEL_NAMES = ["HOTEL MERROW COURT", "THE PLAKA HOTEL", "HOTEL VELVET ARCH", "CASA MERIDIAN"]
BAR_NAMES = ["CASK & CITRUS", "THE ARCH BAR", "MERROW SOCIAL", "PLAKA TAVERNA BAR"]

SITE_W, SITE_D = 3400.0, 2600.0     # one courtyard, 34 x 26 m (local x by y at yaw 0)
MARGIN = 400.0                      # extra clear box round the walls (checked and claimed)
BLOCK_KEEP = 1700.0                 # keep the claimed box this far inside the block line (walls >= 21 m in)
FLAT_TOL = 300.0                    # max traced ground spread under a site (cm)
WATER_TOL = 5.0
MAX_COURTS = 3
MAX_LIGHTS = 9                      # three per court: pool, bar, gate
WALL_TOP = 440.0                    # arcade top above the court (cm); band and coping sit at its top
SPRING = 225.0                      # arch springing height above the court
POOL_W, POOL_D = 1800.0, 1100.0     # pool basin opening (x by y)
POOL_CX = -200.0                    # pool centre offset west, leaving room for the bar at the east end

LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0}
M = {}
MS = {}
_capped = [False]
_text_mat = [None]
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
    """Existing materials only. A key with nothing loadable stops the run before anything is destroyed."""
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
    if not eal.does_asset_exist(TEXT_MAT) or unreal.load_asset(TEXT_MAT) is None:
        raise RuntimeError(f"required text material missing: {TEXT_MAT}")
    _text_mat[0] = unreal.load_asset(TEXT_MAT)
    for key, path in MESHES.items():
        if not eal.does_asset_exist(path):
            raise RuntimeError(f"required mesh missing: {key} {path}")
        sm = unreal.load_asset(path)
        if sm is None:
            raise RuntimeError(f"required mesh did not load: {key} {path}")
        MS[key] = sm
    for mesh in (CUBE, CYL, SPHERE, CONE):
        if unreal.load_asset(mesh) is None:
            raise RuntimeError(f"required engine mesh missing: {mesh}")
    log(f"materials: {len(M)} existing materials, {len(MS)} existing meshes loaded, none created")


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent).
    mesh is a content path or an already-loaded mesh object; mat None keeps the mesh's own materials."""
    sm = unreal.load_asset(mesh) if isinstance(mesh, str) else mesh
    if sm is None:
        log(f"mesh {mesh} did not load: {label} skipped")
        return None
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    if _sds[0] is None:
        _sds[0] = unreal.get_editor_subsystem(unreal.SubobjectDataSubsystem)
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


NO_SHADOW = ("glow", "bulb", "glass", "lantern", "water", "wire")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A courtyard builds into its own Batch, merged
    into the run batch only when the whole courtyard succeeds.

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

    def mesh(self, label, key, x, y, z, yaw=0.0, scale=1.0, mk=None):
        """One instance of a real project mesh (MESHES[key]); False when it didn't load."""
        if key not in MS:
            return False
        self._put(label, MS[key], mk, xform(x, y, z, yaw, 0.0, 0.0, scale, scale, scale))
        return True

    def seg(self, label, mk, p1, p2, thick=2.2):
        """A thin straight bar between two world points (string-light wire runs).
        Positive pitch raises local +x, as the city scripts record."""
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
        for (label, mesh, mk), ts in sorted(
                self.q.items(),
                key=lambda kv: (kv[0][0], kv[0][2] or "",
                                kv[0][1] if isinstance(kv[0][1], str) else kv[0][1].get_name())):
            shadow = not any(w in (mk or "") for w in NO_SHADOW)
            mname = mesh.rsplit("/", 1)[-1] if isinstance(mesh, str) else mesh.get_name()
            ism_actor(f"{label}_{mk or 'mesh'}_{mname}", mesh, M[mk] if mk else None, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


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
    box() takes bottom/top heights above the frame; boxc() takes a centre height.
    Courtyard frames sit at oz 0 with absolute z heights; furniture sub-frames carry
    the deck height in oz and take small relative heights."""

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

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw, pitch, roll)

    def cone(self, label, mk, lx, ly, zc, diam, height, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + zc, diam, height, self.yaw + yaw, pitch, roll)

    def mesh(self, label, key, lx, ly, z, yaw=0.0, scale=1.0, mk=None):
        x, y = self.world(lx, ly)
        return self.b.mesh(label, key, x, y, self.oz + z, self.yaw + yaw, scale, mk)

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
def planter_palm(f, rng, lx, ly, z0, scale=1.5):
    """A square stone planter with the city's real palm in it, standing on the court at z0."""
    pf = f.sub(lx, ly, 0.0, z0)
    pf.box("palm_planter", "planter", 0.0, 0.0, -2.0, 52.0, 170.0, 170.0)
    pf.box("palm_planter_lip", "palestone", 0.0, 0.0, 52.0, 62.0, 186.0, 186.0)
    pf.box("palm_soil", "soil", 0.0, 0.0, 54.0, 60.0, 154.0, 154.0)
    pf.mesh("palm", "palm", 0.0, 0.0, 58.0, yaw=rng.uniform(0.0, 360.0), scale=scale)
    bump("palms in planters")


def topiary(f, lx, ly, z0, kind=0):
    """A carved stone planter with a clipped box topiary: a ball or a cone."""
    f.box("topiary_planter", "planter", lx, ly, z0 - 2.0, z0 + 62.0, 96.0, 96.0)
    f.box("topiary_lip", "palestone", lx, ly, z0 + 62.0, z0 + 72.0, 108.0, 108.0)
    f.box("topiary_soil", "soil", lx, ly, z0 + 66.0, z0 + 70.0, 80.0, 80.0)
    if kind == 0:
        f.ell("topiary", "leaf", lx, ly, z0 + 120.0, 50.0, 50.0, 50.0)
    else:
        f.cone("topiary", "leaf", lx, ly, z0 + 140.0, 84.0, 150.0)
    bump("topiaries")


def flower_bed(f, rng, lx, ly, z0, length, width):
    """A long low stone bed along a wall: soil, shrubs and flower edges (length along local x)."""
    f.box("bed_wall", "planter", lx, ly, z0 - 2.0, z0 + 42.0, length, width)
    f.box("bed_soil", "soil", lx, ly, z0 + 36.0, z0 + 40.0, length - 16.0, width - 16.0)
    n = max(2, int(length / 75.0))
    for i in range(n):
        x = lx - length / 2.0 + 38.0 + (length - 76.0) * i / max(1, n - 1)
        f.ell("bed_shrub", "leaf", x, ly + rng.uniform(-8.0, 8.0), z0 + 66.0, 34.0, width * 0.30, 29.0)
        f.ell("bed_flower", "flower_white" if i % 2 == 0 else "flower_red",
              x + (18.0 if i % 2 == 0 else -18.0), ly + (width * 0.28 if i % 2 else -width * 0.28),
              z0 + 46.0, 12.0, 10.0, 7.0)
    bump("flower beds")


def lamp_post(f, lx, ly, z0, h=400.0):
    """A classic black lamp post: stepped base, pole, glazed lantern in a metal frame and cap."""
    f.cyl("lamp_base", "black", lx, ly, z0 - 2.0, z0 + 40.0, 16.0)
    f.cyl("lamp_base", "black", lx, ly, z0 + 40.0, z0 + 60.0, 11.0)
    f.cyl("lamp_pole", "black", lx, ly, z0 + 58.0, z0 + h - 50.0, 6.0)
    f.cyl("lamp_collar", "brass", lx, ly, z0 + h - 52.0, z0 + h - 44.0, 8.0)
    f.box("lamp_lantern", "lantern", lx, ly, z0 + h - 42.0, z0 + h + 14.0, 26.0, 26.0)
    f.ell("lamp_glow", "bulb_warm", lx, ly, z0 + h - 14.0, 6.0, 6.0, 9.0)
    f.box("lamp_frame", "black", lx, ly, z0 + h - 46.0, z0 + h - 42.0, 32.0, 32.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("lamp_frame", "black", lx + sx * 13.5, ly + sy * 13.5, z0 + h - 44.0, z0 + h + 16.0, 3.0, 3.0)
    f.box("lamp_frame", "black", lx, ly, z0 + h + 14.0, z0 + h + 18.0, 31.0, 31.0)
    f.cone("lamp_cap", "black", lx, ly, z0 + h + 31.0, 52.0, 30.0)
    bump("lamp posts")


def bistro_set(f, rng, lx, ly, z0, umbrella=True, chairs=2):
    """A round cafe table with chairs facing it and, if umbrella, a square market umbrella over it."""
    f.cyl("cafe_top", "table_top", lx, ly, z0 + 72.0, z0 + 75.0, 36.0)
    f.cyl("cafe_stem", "black", lx, ly, z0, z0 + 72.0, 3.0)
    f.cyl("cafe_foot", "black", lx, ly, z0 - 1.0, z0 + 3.0, 24.0)
    start = rng.uniform(0.0, 360.0)
    for k in range(chairs):
        a = start + k * 360.0 / chairs + rng.uniform(-10.0, 10.0)
        cx, cy = rel(lx, ly, a, 62.0, 0.0)
        cf = f.sub(cx, cy, a + 180.0, z0)   # each chair faces the table
        cf.box("chair_seat", "black", 0.0, 0.0, 44.0, 48.0, 42.0, 42.0)
        cf.box("chair_back", "black", -20.0, 0.0, 48.0, 88.0, 3.0, 40.0)
        for dx, dy in ((-18.0, -18.0), (-18.0, 18.0), (18.0, -18.0), (18.0, 18.0)):
            cf.box("chair_leg", "dark_metal", dx, dy, 0.0, 44.0, 2.5, 2.5)
    if umbrella:
        f.cyl("umb_pole", "black", lx, ly, z0 + 75.0, z0 + 255.0, 2.5)
        for k in range(4):
            a = k * 90.0 + 45.0
            cx, cy = rel(lx, ly, a, 70.0, 0.0)
            f.boxc("umb_panel", "umbrella", cx, cy, z0 + 238.0, 150.0, 210.0, 2.0, yaw=a, pitch=-14.0)
        f.cyl("umb_finial", "brass", lx, ly, z0 + 250.0, z0 + 266.0, 4.0)
    bump("bistro sets")


def lounger(f, lx, ly, z0, yaw):
    """A poolside lounger facing local +x: low frame, cushion deck, raised backrest at the -x end."""
    lf = f.sub(lx, ly, yaw, z0)
    lf.box("lounger_frame", "dark_metal", 0.0, 0.0, 20.0, 27.0, 195.0, 66.0)
    lf.box("lounger_cushion", "cushion", 8.0, 0.0, 27.0, 36.0, 180.0, 58.0)
    lf.boxc("lounger_back", "cushion", -108.0, 0.0, 66.0, 125.0, 58.0, 9.0, yaw=180.0, pitch=36.0)
    for dx in (-85.0, 85.0):
        for dy in (-26.0, 26.0):
            lf.box("lounger_leg", "dark_metal", dx, dy, 0.0, 20.0, 6.0, 6.0)
    bump("loungers")


def string_span(f, p1_local, p2_local, pz, sag=60.0, step=110.0):
    """One sagging festoon span between two local points at absolute height pz: segmented wire
    through points on a sine sag, with a warm bulb at each step."""
    x1, y1 = f.world(p1_local[0], p1_local[1])
    x2, y2 = f.world(p2_local[0], p2_local[1])
    span = math.hypot(x2 - x1, y2 - y1)
    n = max(2, int(span / step))
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        pts.append((x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, pz - sag * math.sin(math.pi * t)))
    for i in range(n):
        f.b.seg("string_wire", "wire", pts[i], pts[i + 1], 2.0)
    for i in range(1, n):
        x, y, z = pts[i]
        f.b.ell("string_bulb", "bulb_warm", x, y, z - 9.0, 4.0, 4.0, 6.0)
        bump("string bulbs")
    bump("string spans")


# ------------------------------------------------------------------ deck and pool
def build_deck_pool(f, court, foot):
    """Deck strips round the open pool basin, tiled basin, water, coping, submerged steps and bench,
    and the gate path. court is the deck top (absolute z); the basin hangs below it."""
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    bw, bd = POOL_W, POOL_D
    px0, px1 = POOL_CX - bw / 2.0, POOL_CX + bw / 2.0
    py0, py1 = -bd / 2.0, bd / 2.0
    strips = [
        (0.0, (-hd + py0) / 2.0, 2 * hw, py0 - (-hd)),
        (0.0, (py1 + hd) / 2.0, 2 * hw, hd - py1),
        ((-hw + px0) / 2.0, 0.0, px0 - (-hw), bd),
        ((px1 + hw) / 2.0, 0.0, hw - px1, bd),
    ]
    for (sx_c, sy_c, sx_l, sy_l) in strips:
        if sx_l <= 0 or sy_l <= 0:
            continue
        f.box("deck_body", "stone", sx_c, sy_c, foot, court - 4.0, sx_l, sy_l)
        f.box("deck_slab", "pavers", sx_c, sy_c, court - 4.0, court, sx_l, sy_l)
    # basin floor and inner walls (the water sits in an open basin, never inside a solid deck)
    f.box("pool_floor", "basin_tile", POOL_CX, 0.0, court - 172.0, court - 152.0, bw + 60.0, bd + 60.0)
    f.box("pool_wall", "stonedark", POOL_CX, py0 - 10.0, court - 152.0, court - 18.0, bw + 40.0, 20.0)
    f.box("pool_wall", "stonedark", POOL_CX, py1 + 10.0, court - 152.0, court - 18.0, bw + 40.0, 20.0)
    f.box("pool_wall", "stonedark", px0 - 10.0, 0.0, court - 152.0, court - 18.0, 20.0, bd + 40.0)
    f.box("pool_wall", "stonedark", px1 + 10.0, 0.0, court - 152.0, court - 18.0, 20.0, bd + 40.0)
    # open water, its top 45 cm below deck level so the tiled edge reads in it
    f.box("pool_water", "water", POOL_CX, 0.0, court - 48.0, court - 45.0, bw - 12.0, bd - 12.0)
    # proud pale-stone coping round the water on all four sides, plus a stepped upper course
    f.box("pool_coping", "palestone", POOL_CX, py0 - 28.0, court, court + 12.0, bw + 112.0, 56.0)
    f.box("pool_coping", "palestone", POOL_CX, py1 + 28.0, court, court + 12.0, bw + 112.0, 56.0)
    f.box("pool_coping", "palestone", px0 - 28.0, 0.0, court, court + 12.0, 56.0, bd + 56.0)
    f.box("pool_coping", "palestone", px1 + 28.0, 0.0, court, court + 12.0, 56.0, bd + 56.0)
    f.box("pool_coping_top", "palestone", POOL_CX, py0 - 28.0, court + 12.0, court + 16.0, bw + 96.0, 40.0)
    f.box("pool_coping_top", "palestone", POOL_CX, py1 + 28.0, court + 12.0, court + 16.0, bw + 96.0, 40.0)
    f.box("pool_coping_top", "palestone", px0 - 28.0, 0.0, court + 12.0, court + 16.0, 40.0, bd + 40.0)
    f.box("pool_coping_top", "palestone", px1 + 28.0, 0.0, court + 12.0, court + 16.0, 40.0, bd + 40.0)
    # submerged entry steps at the west end, butting the basin wall and stepping down through the waterline
    for k in range(3):
        top_k = court - 18.0 - k * 42.0
        f.box("pool_step", "basin_tile", px0 + 30.0 + k * 62.0, 0.0, top_k - 16.0, top_k, 64.0, bd - 140.0)
    # underwater bench ledge along the north wall, its top just under the water so it reads through it
    f.box("pool_bench", "basin_tile", POOL_CX - 100.0, py1 - 65.0, court - 152.0, court - 52.0, 900.0, 130.0)
    # pale path from the gate to the pool's south coping, and a threshold step outside the gate
    f.box("gate_path", "pavers_light", 0.0, (-hd + py0 - 56.0) / 2.0, court, court + 3.0, 300.0, (py0 - 56.0) - (-hd))
    f.box("gate_step", "palestone", 0.0, -hd - 80.0, court - 40.0, court + 5.0, 520.0, 140.0)
    bump("courtyard pools")


# ------------------------------------------------------------------ the arched arcade
def build_arcade_side(f, court, ox, oy, yaw, length, n_bays, inward, skip_low_mid=False):
    """One side of the court, built in a sub-frame whose local +x runs along the wall and
    whose local +y (inward = +1) or -y (inward = -1) points into the court. Piers with bases
    and capitals, a voussoir arch ring over every bay with stepped spandrel fill above it,
    a pale entablature band and dark coping, a low balustrade wall between piers (skipped
    in the middle bay when skip_low_mid, for the gate and the bar), and two wall lanterns."""
    sf = f.sub(ox, oy, yaw, 0.0)
    bay_w = length / float(n_bays)
    pier_w = 46.0
    r = (bay_w - pier_w) / 2.0
    top = court + WALL_TOP
    mid = n_bays // 2
    for i in range(n_bays + 1):
        bx = -length / 2.0 + i * bay_w
        sf.box("pier_base", "stonedark", bx, 0.0, court, court + 24.0, 64.0, 64.0)
        sf.box("pier", "stone", bx, 0.0, court + 24.0, court + SPRING + 36.0, pier_w, pier_w)
        sf.box("pier_capital", "palestone", bx, 0.0, court + SPRING - 16.0, court + SPRING + 16.0, 62.0, 62.0)
    for i in range(n_bays):
        bc = -length / 2.0 + (i + 0.5) * bay_w
        # stepped spandrel fill above the arch: narrow columns whose foot follows the arc
        ncol = 9
        col_w = 2.0 * r / ncol
        for j in range(ncol):
            u = -r + (j + 0.5) * col_w
            z_arch = court + SPRING + math.sqrt(max(r * r - u * u, 0.0))
            sf.box("arch_fill", "stone", bc + u, 0.0, z_arch - 16.0, top - 30.0, col_w + 4.0, 40.0)
        # voussoir ring: short stones tilted along the arc, standing proud of the wall faces
        seg_len = (math.pi * (r + 17.0) / 9.0) + 10.0
        for j in range(9):
            a = 10.0 + j * 20.0
            ar = math.radians(a)
            ux = bc + (r + 17.0) * math.cos(ar)
            uz = court + SPRING + (r + 17.0) * math.sin(ar)
            sf.boxc("arch_ring", "palestone", ux, 0.0, uz, seg_len, 52.0, 34.0, pitch=a - 90.0)
        if not (skip_low_mid and i == mid):
            sf.box("balustrade", "stone", bc, 0.0, court, court + 92.0, bay_w - pier_w, 34.0)
            sf.box("balustrade_cap", "stonedark", bc, 0.0, court + 92.0, court + 100.0, bay_w - pier_w + 8.0, 44.0)
        bump("arches")
    # wall lanterns on the inner face of two piers, either side of the middle bay
    for i in (mid - 1, mid + 1):
        if 0 <= i <= n_bays:
            bx = -length / 2.0 + i * bay_w
            sf.boxc("wall_lantern", "lantern", bx, inward * 30.0, court + 205.0, 14.0, 14.0, 24.0)
            sf.boxc("wall_lantern_cap", "dark_metal", bx, inward * 30.0, court + 219.0, 18.0, 18.0, 4.0)
    # entablature band and dark coping course over the whole side
    sf.box("arcade_band", "palestone", 0.0, 0.0, top - 58.0, top, length + 56.0, 50.0)
    sf.box("arcade_cope", "stonedark", 0.0, 0.0, top, top + 14.0, length + 72.0, 64.0)


def build_gate_sign(f, court, hd, name):
    """The hanging lit hotel name over the south gate arch, facing out of the court (-y)."""
    f.boxc("gate_sign", "black", 0.0, -hd, court + 288.0, 440.0, 14.0, 56.0)
    for hx in (-170.0, 170.0):
        f.box("gate_hanger", "dark_metal", hx, -hd, court + 316.0, court + 372.0, 4.0, 4.0)
    f.text("gate_name", name, 0.0, -hd - 10.0, court + 288.0, 24.0, (255, 244, 224), yaw=-90.0)
    bump("gate signs")


# ------------------------------------------------------------------ the bar
def build_bar(f, rng, court, bar_name):
    """A poolside bar against the east arcade, counter facing west across the pool deck:
    stone counter, brass foot rail, stools, slanted canopy on posts with pendants, a back-bar
    with glass shelves, warm glow and bottles, and the lit bar name on the canopy fascia."""
    hw = SITE_W / 2.0
    cx = hw - 500.0     # counter centre x; the counter runs along y
    # counter: recessed toe kick, body, pale top, brass foot rail on the west face
    f.box("bar_kick", "black", cx, 0.0, court, court + 10.0, 90.0, 920.0)
    f.box("bar_body", "stone", cx, 0.0, court + 10.0, court + 108.0, 120.0, 980.0)
    f.box("bar_top", "palestone", cx, 0.0, court + 108.0, court + 116.0, 170.0, 1040.0)
    f.boxc("bar_footrail", "brass", cx - 82.0, 0.0, court + 30.0, 6.0, 900.0, 6.0)
    for sy in (-320.0, 0.0, 320.0):
        f.boxc("bar_rail_arm", "brass", cx - 74.0, sy, court + 30.0, 14.0, 6.0, 3.0)
        f.cyl("bar_stool_seat", "dark_metal", cx - 155.0, sy, court + 62.0, court + 70.0, 22.0)
        f.cyl("bar_stool_pole", "black", cx - 155.0, sy, court + 6.0, court + 58.0, 3.0)
        f.cyl("bar_stool_base", "black", cx - 155.0, sy, court, court + 8.0, 20.0)
        bump("bar stools")
    for cyy in (-380.0, 380.0):
        f.cyl("bar_candle", "lantern", cx, cyy, court + 116.0, court + 128.0, 4.0)
    # back bar against the east arcade: cabinet, glass shelves, glow, bottles
    bx = hw - 85.0
    f.box("bar_cabinet", "black", bx, 0.0, court, court + 172.0, 60.0, 980.0)
    for k in range(2):
        sz = court + 78.0 + k * 52.0
        f.box("bar_shelf", "glass", bx - 48.0, 0.0, sz, sz + 3.0, 36.0, 880.0)
        f.box("bar_glow", "shelf_glow", bx - 34.0, 0.0, sz + 4.0, sz + 7.0, 8.0, 860.0)
        for j in range(9):
            boty = -400.0 + j * 100.0 + rng.uniform(-6.0, 6.0)
            bh = rng.uniform(18.0, 28.0)
            f.cyl("bar_bottle", "bottle" if j % 3 else "glass", bx - 48.0, boty, sz + 3.0, sz + 3.0 + bh,
                  rng.uniform(3.2, 4.4))
    # canopy on four posts over counter and stools, tilted down toward the pool
    for px in (cx - 120.0, cx + 320.0):
        for py in (-540.0, 540.0):
            f.box("bar_post", "black", px, py, court, court + 268.0, 14.0, 14.0)
    f.boxc("bar_canopy", "awning", cx + 100.0, 0.0, court + 276.0, 580.0, 1240.0, 10.0, pitch=-7.0)
    f.boxc("bar_fascia", "black", cx - 182.0, 0.0, court + 252.0, 12.0, 1040.0, 46.0)
    f.text("bar_name", bar_name, cx - 192.0, 0.0, court + 252.0, 23.0, (255, 244, 224), yaw=180.0)
    for py in (-260.0, 260.0):
        f.box("bar_pendant_wire", "dark_metal", cx - 80.0, py, court + 215.0, court + 268.0, 2.0, 2.0)
        f.boxc("bar_pendant", "lantern", cx - 80.0, py, court + 202.0, 16.0, 16.0, 24.0)
    f.light("bar_light", cx - 60.0, 0.0, court + 225.0, 420.0, 1300.0)
    bump("courtyard bars")


# ------------------------------------------------------------------ one courtyard
def build_courtyard_inframe(b, rng, cx, cy, gz, foot, hotel_name, bar_name, yaw):
    """Queue one full hotel pool courtyard. Everything is placed through a single Frame at the
    court centre, so yaw 0 and yaw 90 courtyards are the same code path. gz is the highest traced
    ground under the site and foot the lowest, 120 cm below grade."""
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    f = Frame(b, cx, cy, 0.0, yaw)
    court = gz + 6.0        # deck top: 6 cm over the highest ground, nothing coplanar with it
    build_deck_pool(f, court, foot)
    # arcade on all four sides; the long sides run corner to corner, the short sides butt between them
    build_arcade_side(f, court, 0.0, -hd, 0.0, 2 * hw, 9, inward=1, skip_low_mid=True)    # south: the gate
    build_arcade_side(f, court, 0.0, hd, 180.0, 2 * hw, 9, inward=1)                      # north
    build_arcade_side(f, court, -hw, 0.0, 90.0, 2 * hd - 96.0, 7, inward=-1)               # west
    build_arcade_side(f, court, hw, 0.0, 270.0, 2 * hd - 96.0, 7, inward=-1, skip_low_mid=True)  # east: the bar
    build_gate_sign(f, court, hd, hotel_name)
    build_bar(f, rng, court, bar_name)
    # palms: four corners (clear of the flower beds) and two flanking the gate path
    for (tx, ty) in ((-hw + 300.0, -hd + 380.0), (hw - 300.0, -hd + 380.0),
                     (-hw + 300.0, hd - 380.0), (hw - 300.0, hd - 380.0),
                     (-420.0, -hd + 380.0), (420.0, -hd + 380.0)):
        planter_palm(f, rng, tx, ty, court, scale=rng.uniform(1.35, 1.55))
    # loungers facing the water from the south and north decks, clear of the gate path
    lounger(f, -820.0, -POOL_D / 2.0 - 330.0, court, 90.0)
    lounger(f, -260.0, -POOL_D / 2.0 - 330.0, court, 90.0)
    lounger(f, -820.0, POOL_D / 2.0 + 330.0, court, -90.0)
    lounger(f, -260.0, POOL_D / 2.0 + 330.0, court, -90.0)
    # bistro sets: one with an umbrella on the west deck, one under the north-west arcade
    bistro_set(f, rng, -1350.0, 0.0, court, umbrella=True, chairs=2)
    bistro_set(f, rng, -1350.0, 880.0, court, umbrella=False, chairs=3)
    # flower beds along the arcades: one long bed north, two shorter beds south either side of the gate swing
    flower_bed(f, rng, -300.0, hd - 200.0, court, 1400.0, 150.0)
    flower_bed(f, rng, -950.0, -hd + 200.0, court, 800.0, 150.0)
    flower_bed(f, rng, 950.0, -hd + 200.0, court, 800.0, 150.0)
    # topiary flanking the bar front
    topiary(f, hw - 430.0, -680.0, court, kind=0)
    topiary(f, hw - 430.0, 680.0, court, kind=1)
    # lantern posts at two pool corners
    lamp_post(f, -1350.0, -880.0, court)
    lamp_post(f, 1050.0, 880.0, court)
    # festoon strings across the pool, anchored under the north and south arcade bands
    string_span(f, (-700.0, -hd + 30.0), (-700.0, hd - 30.0), court + WALL_TOP - 58.0, sag=70.0)
    string_span(f, (300.0, -hd + 30.0), (300.0, hd - 30.0), court + WALL_TOP - 58.0, sag=70.0)
    f.light("pool_light", POOL_CX, 0.0, court + 340.0, 520.0, 2000.0)
    f.light("gate_light", 0.0, -hd + 220.0, court + 300.0, 340.0, 1200.0)
    bump("courtyards")


# ------------------------------------------------------------------ one courtyard on one block
def try_block(b, clear, block, hotel_name, bar_name, rng):
    """Try block interiors (two turns, a small offset grid) as a courtyard site.
    Returns the centre or None; a courtyard that fails mid-build contributes nothing."""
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
                                  what=f"hotel pool courtyard {block}"):
                continue
            local = Batch()
            snap = dict(COUNT)
            try:
                build_courtyard_inframe(local, rng, cx, cy, gz, foot, hotel_name, bar_name, yaw)
            except Exception as e:  # noqa: BLE001
                COUNT.clear()
                COUNT.update(snap)
                log(f"courtyard FAILED on {block}, nothing from it kept: {e}\n"
                    f"{traceback.format_exc()[-1200:]}")
                return None
            clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 1700.0)
            b.merge(local)
            log(f"built {hotel_name} on {block} at ({cx:.0f}, {cy:.0f}, court {gz + 6.0:.0f}, yaw {yaw:.0f})")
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
        if len(built) >= MAX_COURTS:
            break
        rng = random.Random(OP.seed("pcpo2x-" + block))
        hotel_name = HOTEL_NAMES[len(built) % len(HOTEL_NAMES)]
        bar_name = BAR_NAMES[len(built) % len(BAR_NAMES)]
        at = try_block(batch, clear, block, hotel_name, bar_name, rng)
        if at is not None:
            built.append((block, at[0], at[1]))
    if not built:
        SKIPPED.append("oldtown (nothing fitted)")
        log("oldtown: no block had room for a courtyard")
    else:
        log(f"oldtown: {len(built)} courtyard(s) placed")

    batch.flush()
    log(f"courtyards built: {len(built)}/{MAX_COURTS} " +
        (", ".join(f"{HOTEL_NAMES[i % len(HOTEL_NAMES)]} ({blk})"
                   for i, (blk, _, _) in enumerate(built)) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if len(built) < 2:
        log(f"ERROR: only {len(built)} courtyard(s) built; job 1072 asks for courtyard pools in old town "
            "hotels (every block was tried; see the skip lines above)")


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
