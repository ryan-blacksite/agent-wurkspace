"""par_roller_rinks_neon: Neon roller rinks (job 946 of the office swarm).

SWARM.md job row 946, word for word:
"| 946 | `par_roller_rinks_neon` | Neon roller rinks: open-air rinks with neon trim, a DJ booth
and rinkside seating | `prrnx_` | `City/Paradise/RollerRinks` |  | open |"

Governing text (SWARM.md, "Passes on 825-917 and paradise layer 11 (918-958, Dec 14)"):
941-958 are add-only hangouts for every family: own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log
where that finds nothing, invented names, no people, no real brands, no browns on
furniture, never Ryan's tower, clear of every earlier job's pieces and every boat lane.
Every merge gate and RULES.md rule holds. No final pass.

What it builds (label prefix prrnx_, folder City/Paradise/RollerRinks; existing materials
and meshes only, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to two open-air neon roller rink plazas on the first empty ring blocks that fit a
  clear 70 x 54 m site (5 m inside the block line, flat traced ground, clear of every
  existing building with `city_clear.Clearance`, clear of the River Walk keep-out, never
  in bay water, never on asphalt: only block interiors from `outskirts_plan.py` are
  tried). Districts tried in this order: sports (ring 2), south (the Strip, ring 1),
  wellness (ring 2). A district with no fitting block is logged and the next is tried; a
  rink that cannot be built is skipped whole, never half.
- Each rink: a polished oval roller floor (43 x 23 m ellipse) with glowing centre circle
  and lane arcs, a low white board ring with a dark cap rail, gold kickplate and a neon
  trim strip on the face that looks onto the floor, a wide south entrance gap and a
  staff gap behind the DJ booth.
- A raised DJ booth at the north end: platform, front counter with a neon strip, two
  speaker stacks with cone grilles, a light truss with coloured cans and a lit name
  panel facing the floor.
- Rinkside seating all round: slat benches on the south and north sides facing the
  floor, lounge sofas at the east and west ends, a skate rental kiosk (counter, shelves
  of roller skates, lockers, rental benches, lit sign) at the south-east corner and a
  small drinks bar with stools and a lit sign on the west side.
- A gated south entrance with a lit neon name sign ("NEON LOOP", "STARLIGHT ROLL"),
  palms flanking it, an entrance walk with bollard lights, festoon string lights over
  the south seating, four neon light poles at the rink corners, stone planters with
  shrubs and flowers, and leafy trees in grates at the plaza corners. Repeated parts are
  instanced (one ISM actor per part); point lights cast no shadows and are capped, the
  rest of the night glow is emissive. No people, no real brands.

Run in the live editor (PC session only, after the districts it sits between):
    py "Scripts/par_roller_rinks_neon.py"
Log: par_roller_rinks_neon.txt next to this script. Safe to re-run: it destroys every
prrnx_ actor first (after every reused asset path has been loaded, so a missing asset
stops the run before anything is destroyed) and then rebuilds the same rinks on the
same blocks.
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

P = "prrnx_"
FOLDER = "City/Paradise/RollerRinks"

PD = "/Game/Bay/ParkDetail/"
BAY = "/Game/Bay/"
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
HN = "/Game/City/Hangout/Neon/"
RB = "/Game/City/RealBuildings/"
# Existing materials only, first choice first. All paths verified under unreal/Content/.
MATS = {
    "grass": [PD + "MI_ParkX_Grass"],
    "pave": [PD + "MI_ParkX_Pave"],
    "field": [LX + "M_Lifex_PaverField"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "stone": [PLZ + "M_PLZ_Stone"],
    "stonewhite": [PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass"],
    "lobbyglass": [RB + "M_RB_LobbyGlass", SF + "M_SF_Glass"],
    "floor": [SG + "M_SGN_ReflWhite", PLZ + "M_PLZ_White"],
    "line_blue": [BAY + "MI_Bay_GlassBlue"],
    "line_red": [LX + "M_Lifex_AwningRed"],
    "neon_pink": [SF + "M_SF_NeonPink", HN + "M_Hnex_NeonPink"],
    "neon_cyan": [SF + "M_SF_NeonCyan", HN + "M_Hnex_NeonTeal"],
    "neon_violet": [HN + "M_Hnex_NeonViolet", SF + "M_SF_NeonPink"],
    "neon_amber": [SF + "M_SF_NeonAmber"],
    "litwarm": [RB + "M_RB_LitWarm"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "glow_white": [SG + "M_SGN_GlowWhite"],
    "glow_cool": [SG + "M_SGN_GlowCool"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "fabric_sage": [LX + "M_Lifex_UmbSage"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "bench_slat": [PD + "M_ParkX_BenchSlat", PLZ + "M_PLZ_White"],
    "bench_metal": [PD + "M_ParkX_BlackMetal", PLZ + "M_PLZ_Black"],
    "bark": [PD + "MI_ParkX_Bark", PD + "M_ParkX_Bark", PLZ + "M_PLZ_Trunk"],
    "trunk": [PLZ + "M_PLZ_Trunk"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": [PD + "MI_ParkX_Leaf_lime"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_Shrub"],
    "bloom": [PD + "M_ParkX_Bloom"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "kick": [LX + "M_Lifex_FlowerGold"],
}
MESHES = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
    "leaf": "/Game/Bay/ParkDetail/SM_ParkX_LeafA",
}

# Real kit meshes, optional: each falls back to the engine shape it replaces, logged.
REAL = {
    "leaf_b": "/Game/Bay/ParkDetail/SM_ParkX_LeafB",
    "trunk": "/Game/Bay/ParkDetail/SM_ParkX_Trunk",
    "limb": "/Game/Bay/ParkDetail/SM_ParkX_Limb",
    "flare": "/Game/Bay/ParkDetail/SM_ParkX_Flare",
    "bench_seat": "/Game/Bay/ParkDetail/SM_ParkX_SlatSeat",
    "bench_back": "/Game/Bay/ParkDetail/SM_ParkX_SlatBack",
    "bench_bar": "/Game/Bay/ParkDetail/SM_ParkX_Bar",
    "round_planter": "/Game/City/StreetLife/SM_Lifex_RoundPlanter",
}

MESH_PATHS = dict(MESHES)          # key -> asset path, for the REAL keys that are present
MESH_BOUNDS = {}                   # leaf cluster key -> ((sx, sy, sz), (cx, cy, cz)) at scale 1
TEXT_MATS = ["/Game/City/Storefronts/M_SF_TextNeon", "/Game/City/Storefronts/M_SF_Text"]

RINK_NAMES = ["NEON LOOP", "STARLIGHT ROLL"]
NEON_PAIRS = [("neon_pink", "neon_cyan"), ("neon_cyan", "neon_violet")]
DISTRICT_ORDER = ["sports", "south", "wellness"]
SITE_W, SITE_D = 7000.0, 5400.0    # one rink plaza site, 70 x 54 m
FLAT_TOL = 250.0                    # max traced ground spread under a site (cm)
WATER_TOL = 5.0
MAX_RINKS = 2
MAX_LIGHTS = 24

# Rink geometry (local to the rink frame, whose origin sits RINK_CY north of pad centre).
RINK_CY = 300.0
RINK_A, RINK_B = 2150.0, 1150.0     # oval floor half extents: 43 x 23 m
SLAB_HX, SLAB_HY = 2450.0, 1450.0   # concrete apron half extents under the floor
BOARD_TOP = 105.0                   # board top above the floor sheet (floor top = 16)
BOARD_SEGMENTS = 44
GAP_SOUTH = 0.24                    # half-angle (rad) of the south entrance gap
GAP_NORTH = 0.10                    # half-angle of the DJ staff gap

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


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials and meshes only. A key with nothing loadable stops the run before
    anything is destroyed (RULES.md checklist item 8)."""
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
    for key, path in MESHES.items():
        if not eal.does_asset_exist(path) or unreal.load_asset(path) is None:
            raise RuntimeError(f"required mesh missing: {key} {path}")
    for key, path in REAL.items():
        if eal.does_asset_exist(path) and unreal.load_asset(path) is not None:
            MESH_PATHS[key] = path
        else:
            log(f"pass mesh {key} ({path}) is missing: the engine-shape fallback is used")
    for key in ("leaf", "leaf_b"):     # leaf clusters are sized from their own bounds, not guessed
        path = MESH_PATHS.get(key)     # leaf_b is optional, so a missing one is just skipped
        sm = unreal.load_asset(path) if path is not None else None
        if sm is None:
            continue
        try:
            bb = sm.get_bounding_box()
            MESH_BOUNDS[key] = ((bb.max.x - bb.min.x, bb.max.y - bb.min.y, bb.max.z - bb.min.z),
                                ((bb.max.x + bb.min.x) / 2.0, (bb.max.y + bb.min.y) / 2.0,
                                 (bb.max.z + bb.min.z) / 2.0))
        except Exception as e:  # noqa: BLE001
            MESH_BOUNDS.pop(key, None)
            log(f"mesh {key}: bounds not read ({e}); the ellipsoid foliage fallback is used")
    if not any(eal.does_asset_exist(p) for p in TEXT_MATS):
        raise RuntimeError(f"no text material found (tried {', '.join(TEXT_MATS)})")
    log(f"materials: {len(M)} existing materials, {len(MESHES)} required meshes and "
        f"{len(MESH_PATHS) - len(MESHES)} of {len(REAL)} pass meshes loaded, none created")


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
        if _m is not None:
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


NO_SHADOW = ("glow", "bulb", "glass", "wire", "bloom", "flower", "line_", "neon", "floor")


def seg_transform(p, q, r):
    """A transform for a tapered project mesh whose own size is 100 cm tall along +z and r 50 at its
    foot (SM_ParkX_Trunk / Limb / Flare): it runs from world point p to world point q at foot radius
    r. The pitch is negative for a z-up piece (positive pitch raises local +x, so a +z piece needs
    the opposite sign)."""
    dx, dy, dz = q[0] - p[0], q[1] - p[1], q[2] - p[2]
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    if ln < 1.0:
        return None
    pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
    yaw = math.degrees(math.atan2(dy, dx))
    return unreal.Transform(unreal.Vector((p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0, (p[2] + q[2]) / 2.0),
                            unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw),
                            unreal.Vector(r / 50.0, r / 50.0, ln / 100.0))


def leaf_mass(b, label, mk, x, y, z, rx, ry, rz, yaw=0.0, key="leaf"):
    """A mass of foliage in world coords: the real ParkX leaf-card cluster (SM_ParkX_LeafA / LeafB)
    scaled to the ellipsoid it replaces, when its mesh bounds read; otherwise the ellipsoid itself.
    Same centre and size either way."""
    if MESH_BOUNDS.get(key):
        size, centre = MESH_BOUNDS[key]
        if min(size) > 1.0:
            sx, sy, sz = 2.0 * rx / size[0], 2.0 * ry / size[1], 2.0 * rz / size[2]
            r = math.radians(yaw)
            ox, oy = centre[0] * sx, centre[1] * sy
            b.mesh(label, key, x - (math.cos(r) * ox - math.sin(r) * oy),
                   y - (math.sin(r) * ox + math.cos(r) * oy), z - centre[2] * sz,
                   yaw, sx, sy=sy, sz=sz, mk=mk)
            return
    b.ell(label, mk, x, y, z, rx, ry, rz, yaw)


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A rink builds into its own Batch, merged only
    when the whole rink succeeds.

    NOTE: box/cyl/ell take centre positions and full sizes (engine-centred 100 cm shapes),
    while Frame.box/boxc take bottom/top heights above the frame. They must not be mixed up:
    passing z0/z1 to Batch.box silently drops the piece (negative size guard).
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

    def mesh(self, label, key, x, y, z, yaw, scale, sy=None, sz=None, mk=None):
        """An instance of a project mesh at (x, y, z) turned yaw. scale is uniform; sy/sz override
        it for meshes that are not the same in every axis. mk overrides the material the mesh carries
        (the saved kit meshes hold a stand-in slot)."""
        path = MESH_PATHS.get(key)
        if path is None:
            log(f"mesh {key} did not load: {label} skipped")
            return
        sy = scale if sy is None else sy
        sz = scale if sz is None else sz
        if min(scale, sy, sz) < 0.01:
            return
        self._put(label, path, mk, xform(x, y, z, yaw, 0.0, 0.0, scale, sy, sz))

    def seg(self, label, key, mk, p, q, r):
        """A tapered project mesh (trunk, limb, flare) running from world p to world q, radius r."""
        path = MESH_PATHS.get(key)
        if path is None:
            log(f"mesh {key} did not load: {label} skipped")
            return
        t = seg_transform(p, q, r)
        if t is not None:
            self._put(label, path, mk, t)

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


_text_mat = [None, False]   # (asset, tried): loaded once, then reused for every sign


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
        for path in TEXT_MATS:
            if eal.does_asset_exist(path):
                _text_mat[0] = unreal.load_asset(path)
                break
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

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def mesh(self, label, key, lx, ly, z, yaw, scale, sy=None, sz=None, mk=None):
        x, y = self.world(lx, ly)
        self.b.mesh(label, key, x, y, self.oz + z, self.yaw + yaw, scale, sy=sy, sz=sz, mk=mk)

    def seg(self, label, key, mk, a, b, r):
        """A tapered project mesh (trunk, limb, flare) from local point a to local point b, radius r
        at its foot. Each point is (lx, ly, lz) in this frame."""
        pa = self.world(a[0], a[1])
        pb = self.world(b[0], b[1])
        self.b.seg(label, key, mk, (pa[0], pa[1], self.oz + a[2]), (pb[0], pb[1], self.oz + b[2]), r)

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


# ------------------------------------------------------------------ small parts
def bollard(f, lx, ly, z0):
    """A slim black path bollard with a brass band and a warm glowing head under a cap."""
    f.box("boll_base", "black", lx, ly, z0 - 1.0, z0 + 2.0, 18.0, 18.0)
    f.cyl("boll_pole", "black", lx, ly, z0, z0 + 66.0, 5.5)
    f.cyl("boll_band", "brass", lx, ly, z0 + 62.0, z0 + 68.0, 6.5)
    f.cyl("boll_glass", "bulb_warm", lx, ly, z0 + 67.5, z0 + 84.0, 5.0)
    f.cyl("boll_cap", "black", lx, ly, z0 + 83.5, z0 + 90.0, 7.0)
    bump("bollard lights")


def leaf_tree(f, rng, lx, ly, z0, scale=None):
    """A small leafy tree in a round stone grate: root flare, tapered trunk, scaffold limbs rooted
    through the trunk and a crown of leaf-card clusters (SM_ParkX meshes when they load, the same
    tree in engine shapes otherwise). Everything is placed in the frame's own local space, so a
    turned frame still puts the crown over the trunk."""
    s = scale or rng.uniform(0.9, 1.25)
    f.cyl("tree_grate", "darkmetal", lx, ly, z0, z0 + 8.0, 78.0)
    f.cyl("tree_soil", "soil", lx, ly, z0 + 8.0, z0 + 13.0, 66.0)
    base = z0 + 13.0
    trunk_h = 190.0 * s
    trunk_r = 11.0 * s
    if "trunk" in MESH_PATHS:      # these meshes are 100 cm tall with r 50 at the foot at scale 1
        flare_h = 44.0 * s
        f.mesh("tree_flare", "flare", lx, ly, base - 4.0 + flare_h / 2.0, rng.uniform(0.0, 360.0),
               trunk_r * 1.7 / 86.0, sy=trunk_r * 1.7 / 86.0, sz=flare_h / 100.0, mk="bark")
        f.mesh("tree_trunk", "trunk", lx, ly, base + trunk_h / 2.0, rng.uniform(0.0, 360.0),
               trunk_r / 50.0, sy=trunk_r / 50.0, sz=trunk_h / 100.0, mk="bark")
    else:
        f.cyl("tree_trunk", "bark", lx, ly, base, base + trunk_h, trunk_r)
    fork = (lx, ly, base + trunk_h * 0.72)
    for k in range(4):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(70.0, 120.0) * s
        tip = rel(lx, ly, a, rr, 0.0)
        cz = z0 + rng.uniform(215.0, 300.0) * s
        if "limb" in MESH_PATHS:
            f.seg("tree_limb", "limb", "bark", fork, (tip[0], tip[1], cz), 6.5 * s)
        else:
            bx, by = rel(lx, ly, a, rr * 0.5, 0.0)
            f.boxc("tree_limb", "bark", bx, by, (fork[2] + cz) / 2.0,
                   math.hypot(rr, cz - fork[2]), 7.0 * s, 7.0 * s, yaw=a,
                   pitch=math.degrees(math.atan2(cz - fork[2], rr)))
    for k in range(8):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(20.0, 95.0) * s
        cx, cy = rel(lx, ly, a, rr, rng.uniform(-30.0, 30.0) * s)
        wx, wy = f.world(cx, cy)
        mk = "leaf" if k % 2 == 0 else "leaf2"
        leaf_mass(f.b, "tree_crown", mk, wx, wy,
                  f.oz + z0 + rng.uniform(205.0, 300.0) * s,
                  rng.uniform(55.0, 88.0) * s, rng.uniform(50.0, 78.0) * s,
                  rng.uniform(45.0, 68.0) * s, yaw=f.yaw + rng.uniform(0.0, 180.0),
                  key="leaf" if k % 2 == 0 else "leaf_b")
    bump("trees")


def palm_at(f, rng, lx, ly, z0, scale=None):
    """A palm in a lathe-turned stone planter (SM_Lifex_RoundPlanter, r 61 at scale 1) with soil
    under the rim and a shrub at its foot; the low engine ring it used to stand in when the pot is
    missing."""
    s = scale or rng.uniform(0.95, 1.25)
    if "round_planter" in MESH_PATHS:   # foot z 0, rim top z 50, r 61 at scale 1 -> scaled to r 78
        rs = 78.0 / 61.0
        rim = 50.0 * rs
        f.mesh("palm_planter", "round_planter", lx, ly, z0, rng.uniform(0.0, 360.0), rs, mk="planter")
        soil = z0 + rim - 6.0             # a soil disc just under the rim, as the kit planters do
        f.cyl("palm_soil", "soil", lx, ly, soil, z0 + rim - 2.0, 68.0)
    else:
        f.cyl("palm_ring", "planter", lx, ly, z0, z0 + 16.0, 78.0)
        f.cyl("palm_soil", "soil", lx, ly, z0 + 16.0, z0 + 20.0, 66.0)
        soil = z0 + 18.0
    f.mesh("palm", "palm", lx, ly, soil, rng.uniform(0.0, 360.0), s)
    f.mesh("shrub", "shrub", lx + 105.0, ly + 40.0, z0, rng.uniform(0.0, 360.0),
           rng.uniform(0.55, 0.75))
    bump("palms")


def shrub_at(f, rng, lx, ly, z0, scale=0.8):
    f.mesh("shrub", "shrub", lx, ly, z0, rng.uniform(0.0, 360.0), scale * rng.uniform(0.9, 1.15))
    bump("shrubs")


def flower_dot(f, rng, lx, ly, z0):
    mk = rng.choice(("bloom", "flower_white", "flower_red", "flower_gold"))
    f.ell("flower", mk, lx, ly, z0 + 7.0, 9.0, 9.0, 7.0)
    bump("flower dots")


def planter_bed(f, rng, lx, ly, z0, sx, sy):
    """A low stone planter with soil, shrubs and flower dots (no two surfaces coplanar)."""
    f.box("plant_wall", "planter", lx, ly, z0, z0 + 42.0, sx, sy)
    f.box("plant_soil", "soil", lx, ly, z0 + 42.0, z0 + 48.0, sx - 24.0, sy - 24.0)
    nx = max(1, int(sx / 220.0))
    for i in range(nx):
        px = lx - sx / 2.0 + (i + 0.5) * (sx / nx)
        shrub_at(f, rng, px, ly, z0 + 48.0, scale=rng.uniform(0.7, 0.95))
        if (i + int(abs(ly))) % 2 == 0:
            flower_dot(f, rng, px + 70.0, ly + 20.0, z0 + 48.0)
    bump("planter beds")


def slat_bank(bf, length, seat_ly=-20.0, back_ly=-26.0, legs=(-98.0, 98.0), back=True):
    """A bench of real composite slats (SM_ParkX_SlatSeat / SlatBack stretched to `length` along
    bf's x, five seat slats and two back slats) on chamfered black steel end frames, with a back rail
    that reaches both end frames. Returns False when the meshes are missing, so the caller can fall
    back to engine shapes."""
    if "bench_seat" not in MESH_PATHS:
        return False
    sy = length / 180.0              # the slat meshes are 180 cm along their y, so y is the length
    rail = (abs(legs[0]) + abs(legs[-1]) + 4.0) / 100.0   # the back rail reaches both end frames
    for k in range(5):
        bf.mesh("bench_seat", "bench_seat", 0.0, seat_ly + (k - 2.0) * 10.5, 46.0, 90.0, 1.0,
                sy=sy, mk="bench_slat")
    if back:
        for k in range(2):
            bf.mesh("bench_back", "bench_back", 0.0, back_ly, 64.0 + k * 11.0, 90.0, 1.0,
                    sy=sy, mk="bench_slat")
        bf.mesh("bench_backrail", "bench_bar", 0.0, back_ly - 3.0, 76.0, 0.0, rail, sy=0.035,
                sz=0.04, mk="bench_metal")
    for sx in legs:
        bf.mesh("bench_leg", "bench_bar", sx, seat_ly + 2.0, 22.0, 0.0, 0.06, sy=0.05, sz=0.44,
                mk="bench_metal")
        if back:
            bf.mesh("bench_post", "bench_bar", sx, back_ly, 39.0, 0.0, 0.06, sy=0.05, sz=0.78,
                    mk="bench_metal")
        bf.mesh("bench_rail", "bench_bar", sx, seat_ly, 42.0, 0.0, 0.04, sy=0.52, sz=0.04,
                mk="bench_metal")
    return True


def bench(f, lx, ly, z0, yaw=0.0):
    """A spectator bench: pale composite slats on black steel (SM_ParkX meshes through slat_bank,
    otherwise pale stone slats on dark steel). Backrest on the -ly side, so it faces the frame's
    +ly; 220 cm long."""
    bf = f.sub(lx, ly, yaw, z0)
    if not slat_bank(bf, 220.0):
        for sy in (-24.0, 0.0, 24.0):
            bf.box("bench_seat", "concrete", 0.0, sy, 44.0, 49.0, 220.0, 18.0)
        for zb, zt in ((68.0, 76.0), (92.0, 100.0)):
            bf.box("bench_back", "concrete", 0.0, -36.0, zb, zt, 220.0, 6.0)
        for sx in (-98.0, 98.0):
            bf.box("bench_leg", "darkmetal", sx, 0.0, -2.0, 44.0, 8.0, 62.0)
            bf.box("bench_backpost", "darkmetal", sx, -36.0, 44.0, 100.0, 6.0, 6.0)
    bump("benches")


def sofa(f, lx, ly, z0, yaw):
    """A low lounge sofa on black steel feet: base, back and arms, two seat cushions and two
    pillows leaning on the back rather than sunk into it (no browns)."""
    sf = f.sub(lx, ly, yaw, z0)
    for sx in (-92.0, 92.0):
        for sy in (-30.0, 30.0):
            sf.box("sofa_foot", "darkmetal", sx, sy, -1.0, 12.0, 8.0, 8.0)
    sf.box("sofa_base", "concrete", 0.0, 0.0, 12.0, 38.0, 220.0, 84.0)
    sf.box("sofa_back", "concrete", 0.0, -36.0, 38.0, 108.0, 192.0, 12.0)
    for sx in (-103.0, 103.0):
        sf.box("sofa_arm", "concrete", sx, 0.0, 38.0, 72.0, 14.0, 84.0)
    for sx in (-49.0, 49.0):
        sf.box("sofa_cushion", "fabric_cream", sx, 4.0, 38.0, 58.0, 92.0, 68.0)
    sf.box("sofa_pillow", "fabric_navy", -56.0, -23.0, 58.0, 100.0, 44.0, 14.0)
    sf.box("sofa_pillow_b", "fabric_cream", 56.0, -23.0, 58.0, 100.0, 44.0, 14.0)
    bump("sofas")


def coffee_table(f, lx, ly, z0):
    """A low stone-top coffee table on four steel legs, built in its own frame."""
    tf = f.sub(lx, ly, 0.0, z0)
    tf.box("ctab_top", "stonewhite", 0.0, 0.0, 36.0, 42.0, 130.0, 65.0)
    for sx in (-52.0, 52.0):
        for sy in (-22.0, 22.0):
            tf.box("ctab_leg", "darkmetal", sx, sy, 0.0, 36.0, 6.0, 6.0)
    tf.cyl("ctab_vase", "glass", 0.0, 0.0, 42.0, 58.0, 7.0)
    tf.ell("ctab_bloom", "bloom", 0.0, 0.0, 62.0, 12.0, 12.0, 9.0)
    bump("coffee tables")


def festoon(b, x0, y0, z0, x1, y1, z1, sag=70.0, step=260.0):
    """A sagging wire with warm bulbs between two points (above head height)."""
    ln = math.hypot(x1 - x0, y1 - y0)
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                    z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        hl = math.hypot(dx, dy)
        if hl < 0.5:
            continue
        b.box("fest_wire", "black", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, dz), 1.0, 1.0, math.degrees(math.atan2(dy, dx)),
              -math.degrees(math.atan2(dz, hl)))
    for i, p in enumerate(pts[1:-1]):
        b.cyl("fest_holder", "black", p[0], p[1], p[2] - 0.25, 3.5, 1.2)
        b.ell("fest_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 7.0,
              3.6, 3.6, 5.0)
    bump("festoon spans")


def mast_post(b, ox, oy, oz, top_z):
    """A festoon post: dark pole on a square plate with a brass collar near the top."""
    b.box("post_plate", "black", ox, oy, oz + 1.0, 26.0, 26.0, 4.0)
    pole_len = top_z - 8.0 - oz
    b.cyl("post_pole", "black", ox, oy, (oz + top_z - 8.0) / 2.0, pole_len, 5.0)
    b.cyl("post_collar", "brass", ox, oy, top_z - 10.0, 8.0, 6.5)
    b.cyl("post_cap", "black", ox, oy, top_z - 4.0, 8.0, 7.0)
    bump("festoon posts")


def neon_pole(f, lx, ly, z0, mk, rgb):
    """A 5.5 m neon light pole at the rink corners: tapered dark pole, a glowing neon
    head band and one shadowless point light."""
    f.box("neonpole_base", "concrete", lx, ly, z0 - 2.0, z0 + 26.0, 64.0, 64.0)
    f.cyl("neonpole_pole", "darkmetal", lx, ly, z0 + 26.0, z0 + 520.0, 9.0)
    f.box("neonpole_head", "black", lx, ly, z0 + 500.0, z0 + 548.0, 46.0, 46.0)
    f.box("neonpole_band", mk, lx, ly, z0 + 512.0, z0 + 524.0, 50.0, 50.0)
    f.box("neonpole_lens", "glow_white", lx, ly, z0 + 488.0, z0 + 500.0, 34.0, 34.0)
    f.light("neonpole_light", lx, ly, z0 + 480.0, 70.0, 2200.0, rgb)
    bump("neon poles")


def bar_stool(f, lx, ly, z0):
    f.cyl("stool_seat", "fabric_navy", lx, ly, z0 + 78.0, z0 + 90.0, 24.0)
    f.cyl("stool_post", "steel", lx, ly, z0 + 20.0, z0 + 78.0, 3.5)
    f.cyl("stool_foot", "steel", lx, ly, z0 + 2.0, z0 + 20.0, 16.0)
    f.cyl("stool_base", "darkmetal", lx, ly, z0, z0 + 4.0, 20.0)
    bump("bar stools")


# ------------------------------------------------------------------ the rink
def ellipse_point(t):
    return (RINK_A * math.cos(t), RINK_B * math.sin(t))


def angle_gap(t, centre, half):
    """True when param angle t is within half (rad) of centre, wrapping at +-pi."""
    d = abs((t - centre + math.pi) % (2.0 * math.pi) - math.pi)
    return d < half


def build_rink(f, rng, mk_a, mk_b, name):
    """The oval floor, its markings, the board ring with neon trim, and the gates."""
    # concrete apron, then the polished oval floor sheet (tops 6 cm apart, never coplanar)
    f.box("apron", "concrete", 0.0, 0.0, 0.0, 10.0, 2 * SLAB_HX, 2 * SLAB_HY)
    f.cyl("floor", "floor", 0.0, 0.0, 10.0, 16.0, RINK_A, ry=RINK_B)
    # glowing centre circle and dots, layered discs just above the floor (no flicker)
    f.cyl("mark_centre", mk_a, 0.0, 0.0, 16.6, 17.6, 420.0)
    f.cyl("mark_centre_in", "floor", 0.0, 0.0, 16.6, 17.7, 360.0)
    f.cyl("mark_dot", mk_b, 0.0, 0.0, 16.6, 17.8, 60.0)
    for s in (-1.0, 1.0):
        f.cyl("mark_dot_end", mk_b, s * 1500.0, 0.0, 16.6, 17.8, 55.0)
    # lane arcs: two thin elliptical rings just inside the boards, built from short segments
    for k in range(36):
        t0 = 2.0 * math.pi * k / 36.0
        t1 = 2.0 * math.pi * (k + 1) / 36.0
        if angle_gap((t0 + t1) / 2.0, -math.pi / 2.0, GAP_SOUTH + 0.05):
            continue
        for rr, mk in ((0.86, mk_b), (0.72, "line_blue")):
            ax, ay = RINK_A * rr * math.cos(t0), RINK_B * rr * math.sin(t0)
            bx, by = RINK_A * rr * math.cos(t1), RINK_B * rr * math.sin(t1)
            ln = math.hypot(bx - ax, by - ay) * 1.05
            yaw = math.degrees(math.atan2(by - ay, bx - ax))
            f.boxc("lane_arc", mk, (ax + bx) / 2.0, (ay + by) / 2.0, 17.1, ln, 14.0, 1.0, yaw=yaw)
    bump("lane arcs")
    # board ring: short tangent segments closing joint to joint, gaps at south and north
    n = BOARD_SEGMENTS
    pts = [ellipse_point(2.0 * math.pi * k / n) for k in range(n)]
    for k in range(n):
        tmid = 2.0 * math.pi * (k + 0.5) / n
        if angle_gap(tmid, -math.pi / 2.0, GAP_SOUTH) or angle_gap(tmid, math.pi / 2.0, GAP_NORTH):
            continue
        p0 = pts[k]
        p1 = pts[(k + 1) % n]
        mx, my = (p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0
        ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1]) * 1.14   # a touch long so joints close
        yaw = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
        # inward normal (toward the rink centre) for the neon strip on the ice face
        dx, dy = mx, my
        dl = math.hypot(dx, dy) or 1.0
        nx, ny = -dx / dl, -dy / dl
        f.box("board_kick", "black", mx, my, 16.0, 34.0, ln, 13.0, yaw=yaw)
        f.box("board_gold", "kick", mx, my, 34.0, 40.0, ln, 13.5, yaw=yaw)
        f.box("board_white", "stonewhite", mx, my, 40.0, 16.0 + BOARD_TOP, ln, 12.0, yaw=yaw)
        f.box("board_cap", "darkmetal", mx, my, 16.0 + BOARD_TOP, 16.0 + BOARD_TOP + 9.0,
              ln, 17.0, yaw=yaw)
        f.box("board_neon", mk_a, mx + nx * 8.0, my + ny * 8.0, 16.0 + BOARD_TOP - 20.0,
              16.0 + BOARD_TOP - 9.0, ln - 8.0, 3.0, yaw=yaw)
        if k % 4 == 0:      # an outer steel post every fourth joint, foot on the apron (top z 10)
            f.box("board_post", "steel", p0[0] + dx / dl * 10.0, p0[1] + dy / dl * 10.0,
                  10.0, 16.0 + BOARD_TOP + 5.0, 9.0, 9.0, yaw=yaw)
        bump("board segments")
    # gate posts at the two gap edges (south entrance, north staff gap)
    for centre, half in ((-math.pi / 2.0, GAP_SOUTH), (math.pi / 2.0, GAP_NORTH)):
        for s in (-1.0, 1.0):
            gx, gy = ellipse_point(centre + s * half)
            f.box("gate_post", "darkmetal", gx, gy, 16.0, 16.0 + BOARD_TOP + 9.0, 14.0, 14.0)
            f.ell("gate_cap", mk_b, gx, gy, 16.0 + BOARD_TOP + 14.0, 10.0, 10.0, 7.0)
    bump("rink gates", 2)


def build_dj_booth(f, mk_a, mk_b, name):
    """The raised DJ booth at the north end: platform, counter, speakers, light truss."""
    dj = f.sub(0.0, RINK_B + 620.0, 0.0)
    dj.box("dj_platform", "darkmetal", 0.0, 0.0, 0.0, 92.0, 1040.0, 300.0)
    dj.box("dj_platform_top", "concrete", 0.0, 0.0, 92.0, 100.0, 1060.0, 320.0)
    dj.box("dj_step", "concrete", 0.0, -200.0, 0.0, 50.0, 320.0, 80.0)   # staff step up from the rink side
    # counter on the platform's rink face (south, -y), neon strip flush to its front
    dj.box("dj_counter", "black", 0.0, -70.0, 100.0, 212.0, 760.0, 70.0)
    dj.box("dj_counter_top", "stonewhite", 0.0, -70.0, 212.0, 220.0, 800.0, 86.0)
    dj.box("dj_counter_neon", mk_a, 0.0, -106.5, 150.0, 162.0, 740.0, 3.0)
    # decks and a mixer on the counter
    for sx in (-240.0, 240.0):
        dj.box("dj_deck", "darkmetal", sx, -60.0, 220.0, 238.0, 290.0, 46.0)
        dj.cyl("dj_platter", "steel", sx, -60.0, 238.0, 244.0, 52.0)
        dj.cyl("dj_platter_in", "black", sx, -60.0, 238.0, 246.0, 18.0)
    dj.box("dj_mixer", "black", 0.0, -62.0, 220.0, 252.0, 180.0, 38.0)
    dj.box("dj_mixer_neon", mk_b, 0.0, -62.0, 252.0, 255.0, 150.0, 20.0)
    # speaker stacks flanking the booth, cone grilles facing the rink (-y)
    for sx in (-720.0, 720.0):
        dj.box("spk_stack", "black", sx, -30.0, 0.0, 250.0, 150.0, 120.0)
        dj.box("spk_top", "black", sx, -30.0, 250.0, 390.0, 130.0, 104.0)
        dj.ell("spk_cone_low", "darkmetal", sx, -93.0, 120.0, 52.0, 8.0, 52.0)
        dj.ell("spk_cone_hi", "darkmetal", sx, -85.0, 320.0, 40.0, 7.0, 40.0)
        dj.ell("spk_cone_in", "steel", sx, -98.0, 120.0, 20.0, 5.0, 20.0)
    # light truss behind the booth: two posts, a crossbar, coloured cans and the name panel
    for sx in (-560.0, 560.0):
        dj.box("truss_post", "darkmetal", sx, 120.0, 0.0, 560.0, 16.0, 16.0)
    dj.box("truss_bar", "darkmetal", 0.0, 120.0, 540.0, 562.0, 1200.0, 14.0)
    for i, sx in enumerate((-420.0, -140.0, 140.0, 420.0)):
        mk = mk_a if i % 2 == 0 else mk_b
        dj.boxc("truss_can", mk, sx, 104.0, 520.0, 34.0, 30.0, 40.0, pitch=28.0)
    dj.box("dj_sign_panel", "black", 0.0, 128.0, 562.0, 660.0, 820.0, 10.0)
    dj.box("dj_sign_neon", mk_a, 0.0, 122.0, 600.0, 608.0, 760.0, 3.0)
    dj.text("dj_name", name, 0.0, 116.0, 632.0, 52.0, (255, 214, 240), yaw=270.0)
    dj.light("dj_light", 0.0, -40.0, 320.0, 80.0, 2400.0, (255, 190, 220))
    dj.light("dj_light_back", 0.0, 60.0, 420.0, 50.0, 1800.0, (170, 220, 255))
    bump("DJ booths", 1)


def build_rental(f, rng, mk_a, mk_b):
    """Skate rental kiosk at the south-east corner: hut, counter, skate shelves, lockers."""
    k = f.sub(2900.0, -2250.0, 0.0)
    k.box("rent_floor", "concrete", 0.0, 0.0, -6.0, 12.0, 480.0, 360.0)
    k.box("rent_back", "stonewhite", 0.0, 170.0, 12.0, 300.0, 480.0, 20.0)
    k.box("rent_side_l", "stonewhite", -230.0, 0.0, 12.0, 300.0, 20.0, 360.0)
    k.box("rent_side_r", "stonewhite", 230.0, 0.0, 12.0, 300.0, 20.0, 360.0)
    k.box("rent_roof", "darkmetal", 0.0, 0.0, 300.0, 322.0, 540.0, 420.0)
    k.box("rent_fascia", "black", 0.0, -202.0, 272.0, 322.0, 540.0, 12.0)
    k.box("rent_fascia_neon", mk_a, 0.0, -209.0, 284.0, 290.0, 500.0, 3.0)
    k.text("rent_name", "SKATE RENTAL", 0.0, -214.0, 298.0, 30.0, (255, 236, 205), yaw=270.0)
    k.box("rent_counter", "stonewhite", 0.0, -150.0, 92.0, 100.0, 420.0, 60.0)
    k.box("rent_counter_base", "darkmetal", 0.0, -150.0, 12.0, 92.0, 400.0, 50.0)
    k.box("rent_counter_neon", mk_b, 0.0, -181.5, 60.0, 66.0, 400.0, 3.0)
    # shelves of roller skates against the back wall: boot, toe and four wheels each
    for zi in (130.0, 185.0, 240.0):
        k.box("rent_shelf", "darkmetal", 0.0, 140.0, zi, zi + 5.0, 420.0, 40.0)
        for i in range(5):          # five pairs of skates, side by side on each shelf
            for bx in (-180.0 + i * 90.0 - 14.0, -180.0 + i * 90.0 + 14.0):
                k.box("rent_boot", "black", bx, 140.0, zi + 14.0, zi + 36.0, 13.0, 30.0)
                k.box("rent_boot_toe", "black", bx, 122.0, zi + 14.0, zi + 24.0, 13.0, 18.0)
                k.box("rent_boot_strap", mk_a if i % 2 else mk_b, bx, 140.0, zi + 29.0, zi + 33.0, 15.0, 32.0)
                for wx in (-3.0, 3.0):
                    for wy in (128.0, 152.0):
                        k.ell("rent_wheel", "stonewhite", bx + wx, wy, zi + 9.5, 4.5, 2.0, 4.5)
    # locker bank beside the kiosk (east), doors facing the plaza (-x)
    lk = k.sub(380.0, 60.0, 0.0)
    lk.box("locker_body", "darkmetal", 0.0, 0.0, 0.0, 210.0, 70.0, 420.0)
    for row in range(4):
        lz = 12.0 + row * 50.0
        for ly in (-105.0, 105.0):
            lk.box("locker_door", "steel", -36.5, ly, lz, lz + 42.0, 3.0, 190.0)
            lk.box("locker_slot", "black", -38.5, ly, lz + 30.0, lz + 35.0, 2.0, 60.0)
    # rental benches outside the hatch, on the plaza, facing the rink (+y)
    bench(k, -150.0, -330.0, 0.0, yaw=0.0)
    bench(k, 150.0, -330.0, 0.0, yaw=0.0)
    k.cyl("rent_pendant_rod", "black", 0.0, -60.0, 262.0, 300.0, 1.8)
    k.ell("rent_pendant", "bulb_warm", 0.0, -60.0, 256.0, 9.0, 9.0, 12.0)
    k.light("rent_light", 0.0, -60.0, 250.0, 40.0, 800.0)
    bump("rental kiosks", 1)


def build_bar(f, mk_a, mk_b):
    """A small drinks bar pavilion on the west side, counter facing the rink (+x)."""
    bar = f.sub(-2950.0, 500.0, 0.0)
    bar.box("bar_floor", "concrete", 0.0, 0.0, -6.0, 12.0, 380.0, 560.0)
    bar.box("bar_back", "stonewhite", -170.0, 0.0, 12.0, 300.0, 20.0, 560.0)
    bar.box("bar_side_n", "stonewhite", 0.0, 270.0, 12.0, 300.0, 380.0, 20.0)
    bar.box("bar_side_s", "stonewhite", 0.0, -270.0, 12.0, 300.0, 380.0, 20.0)
    bar.box("bar_roof", "darkmetal", 0.0, 0.0, 300.0, 322.0, 440.0, 640.0)
    bar.box("bar_fascia", "black", 202.0, 0.0, 272.0, 322.0, 12.0, 640.0)
    bar.box("bar_fascia_neon", mk_b, 209.0, 0.0, 284.0, 290.0, 3.0, 600.0)
    bar.text("bar_name", "ROLL BAR", 214.0, 0.0, 298.0, 30.0, (255, 236, 205), yaw=0.0)
    bar.box("bar_counter", "stonewhite", 140.0, 0.0, 92.0, 100.0, 60.0, 440.0)
    bar.box("bar_counter_base", "darkmetal", 140.0, 0.0, 12.0, 92.0, 50.0, 420.0)
    bar.box("bar_counter_neon", mk_a, 171.5, 0.0, 60.0, 66.0, 3.0, 420.0)
    for zi in (150.0, 205.0, 260.0):
        bar.box("bar_shelf", "darkmetal", -140.0, 0.0, zi, zi + 6.0, 30.0, 440.0)
        for i in range(7):
            by = -180.0 + i * 60.0 + (20.0 if int(zi) % 2 else 0.0)
            mk = "bottle" if (i + int(zi)) % 3 else "glass"
            bar.cyl("bar_bottle", mk, -140.0, by, zi + 6.0, zi + 32.0, 4.6)
    bar.box("bar_backglow", "litwarm", -158.5, 0.0, 120.0, 270.0, 3.0, 440.0)
    for i in range(4):
        bar_stool(bar, 260.0, -165.0 + i * 110.0, 0.0)
    bar.cyl("bar_pendant_rod", "black", 60.0, 0.0, 262.0, 300.0, 1.8)
    bar.ell("bar_pendant", "bulb_warm", 60.0, 0.0, 256.0, 9.0, 9.0, 12.0)
    bar.light("bar_light", 60.0, 0.0, 250.0, 40.0, 850.0)
    bump("drinks bars", 1)


def build_plaza(b, cx, cy, gz, foot, hw, hd, rng, variant):
    """The plaza ground and everything that stands on it. Returns the pad frame."""
    name = RINK_NAMES[variant % len(RINK_NAMES)]
    mk_a, mk_b = NEON_PAIRS[variant % len(NEON_PAIRS)]
    rgb_a = (255, 170, 220) if mk_a == "neon_pink" else (170, 225, 255)
    rgb_b = (170, 225, 255) if mk_b == "neon_cyan" else (205, 170, 255)
    # grass apron, pad body and paved top: built through a Frame so z0/z1 stay honest
    tmp = Batch()
    apron = Frame(tmp, cx, cy, 0.0, 0.0)
    gx, gd = hw + 300.0, hd + 300.0
    apron.box("apron_soil", "soil", 0.0, 0.0, foot, gz + 5.0, 2 * gx, 2 * gd)
    apron.box("apron_grass", "grass", 0.0, 0.0, gz + 5.0, gz + 11.0, 2 * gx, 2 * gd)
    apron.box("pad_body", "soil", 0.0, 0.0, foot, gz + 12.0, 2 * hw, 2 * hd)
    apron.box("pad_pave", "pave", 0.0, 0.0, gz + 12.0, gz + 14.0, 2 * hw, 2 * hd)
    pz = gz + 14.0
    # stone border inside the pad edge; kerb ring with a south entrance gap (x -350..350)
    apron.box("border_n", "stone", 0.0, hd - 90.0, gz + 14.0, gz + 17.0, 2 * hw - 120.0, 120.0)
    apron.box("border_s_w", "stone", -(350.0 + (hw - 350.0) / 2.0), -hd + 90.0, gz + 14.0, gz + 17.0,
              hw - 350.0, 120.0)
    apron.box("border_s_e", "stone", (350.0 + (hw - 350.0) / 2.0), -hd + 90.0, gz + 14.0, gz + 17.0,
              hw - 350.0, 120.0)
    for (lx, ly, sx, sy) in ((0.0, hd - 15.0, 2 * hw, 30.0),
                             (-hw + 15.0, 0.0, 30.0, 2 * hd),
                             (hw - 15.0, 0.0, 30.0, 2 * hd)):
        apron.box("kerb", "kerb", lx, ly, foot, pz + 25.0, sx, sy)
    apron.box("kerb_s_w", "kerb", (-hw - 350.0) / 2.0, -hd + 15.0, foot, pz + 25.0, hw - 350.0, 30.0)
    apron.box("kerb_s_e", "kerb", (hw + 350.0) / 2.0, -hd + 15.0, foot, pz + 25.0, hw - 350.0, 30.0)
    b.merge(tmp)
    bump("plaza pads", 1)

    f = Frame(b, cx, cy, pz, 0.0)
    rink = f.sub(0.0, RINK_CY, 0.0)
    build_rink(rink, rng, mk_a, mk_b, name)
    build_dj_booth(rink, mk_a, mk_b, name)
    build_rental(f, rng, mk_a, mk_b)
    build_bar(f, mk_a, mk_b)

    # entrance walk from the south kerb gap (y -2700) butted to the rink apron edge (y -1150),
    # dark centre band with neon edges
    f.box("walk", "field", 0.0, -1925.0, 0.0, 4.0, 700.0, 1550.0)
    f.box("walk_band", "stone", 0.0, -1925.0, 4.0, 6.5, 200.0, 1550.0)
    for s in (-1.0, 1.0):
        f.box("walk_neon", mk_a, s * 330.0, -1925.0, 4.0, 6.5, 8.0, 1550.0)
    # entrance gate: stone pylons, steel beam, lit neon name sign facing south
    for s in (-1.0, 1.0):
        f.box("gate_pylon", "stone", s * 380.0, -hd + 60.0, 0.0, 300.0, 60.0, 60.0)
        f.box("gate_cap", "black", s * 380.0, -hd + 60.0, 300.0, 316.0, 76.0, 76.0)
        f.boxc("gate_lamp", "bulb_warm", s * 380.0, -hd + 60.0, 288.0, 30.0, 12.0, 14.0)
    f.box("gate_beam", "black", 0.0, -hd + 60.0, 300.0, 322.0, 840.0, 20.0)
    f.box("gate_sign", "black", 0.0, -hd + 48.0, 322.0, 392.0, 720.0, 10.0)
    f.box("gate_neon_top", mk_a, 0.0, -hd + 42.0, 384.0, 390.0, 680.0, 3.0)
    f.box("gate_neon_bot", mk_b, 0.0, -hd + 42.0, 328.0, 334.0, 680.0, 3.0)
    f.text("gate_name", name, 0.0, -hd + 40.0, 357.0, 44.0, (255, 214, 240), yaw=270.0)
    f.light("gate_light", 0.0, -hd + 120.0, 340.0, 45.0, 1000.0)
    palm_at(f, rng, -760.0, -hd + 220.0, 0.0, scale=1.1)
    palm_at(f, rng, 760.0, -hd + 220.0, 0.0, scale=1.0)
    bump("entrance gates", 1)

    # neon poles at the rink corners, aimed over the floor
    for i, (px, py) in enumerate(((-2700.0, RINK_CY - 1350.0), (2700.0, RINK_CY - 1350.0),
                                  (-2700.0, RINK_CY + 1350.0), (2700.0, RINK_CY + 1350.0))):
        neon_pole(f, px, py, 0.0, mk_a if i % 2 == 0 else mk_b, rgb_a if i % 2 == 0 else rgb_b)

    # rinkside seating: south benches facing the floor (+y), north benches facing it (-y),
    # clear of the south entrance gap (x -350..350 at the board)
    for sx in (-1750.0, -950.0, 950.0, 1750.0):
        bench(f, sx, RINK_CY - RINK_B - 330.0, 0.0, yaw=0.0)
    for sx in (-1500.0, 1500.0):
        bench(f, sx, RINK_CY + RINK_B + 300.0, 0.0, yaw=180.0)
    # lounge sofas at the east and west ends, facing the floor
    sofa(f, 2750.0, RINK_CY - 420.0, 0.0, 90.0)
    coffee_table(f, 2520.0, RINK_CY - 420.0, 0.0)
    sofa(f, 2750.0, RINK_CY + 420.0, 0.0, 90.0)
    coffee_table(f, 2520.0, RINK_CY + 420.0, 0.0)
    sofa(f, -2750.0, RINK_CY - 1100.0, 0.0, 270.0)
    coffee_table(f, -2520.0, RINK_CY - 1100.0, 0.0)

    # string lights over the south seating terrace and the entrance walk
    for (px0, py0, px1, py1) in ((-2300.0, RINK_CY - RINK_B - 520.0, -800.0, RINK_CY - RINK_B - 520.0),
                                 (800.0, RINK_CY - RINK_B - 520.0, 2300.0, RINK_CY - RINK_B - 520.0)):
        mast_post(b, cx + px0, cy + py0, pz, pz + 340.0)
        mast_post(b, cx + px1, cy + py1, pz, pz + 340.0)
        festoon(b, cx + px0, cy + py0, pz + 332.0, cx + px1, cy + py1, pz + 332.0)
    mast_post(b, cx - 400.0, cy - 2450.0, pz, pz + 340.0)
    mast_post(b, cx + 400.0, cy - 2450.0, pz, pz + 340.0)
    mast_post(b, cx - 400.0, cy - 1700.0, pz, pz + 340.0)
    mast_post(b, cx + 400.0, cy - 1700.0, pz, pz + 340.0)
    festoon(b, cx - 400.0, cy - 2450.0, pz + 332.0, cx - 400.0, cy - 1700.0, pz + 332.0)
    festoon(b, cx + 400.0, cy - 2450.0, pz + 332.0, cx + 400.0, cy - 1700.0, pz + 332.0)

    # planting: corner trees, edge planters, bollards along the entrance walk
    leaf_tree(f, rng, -3250.0, 2350.0, 0.0)
    leaf_tree(f, rng, 3250.0, 2350.0, 0.0)
    leaf_tree(f, rng, -3250.0, -2350.0, 0.0)
    leaf_tree(f, rng, 3250.0, -2350.0, 0.0)
    for (px, py) in ((-3250.0, 0.0), (3250.0, 900.0), (-2100.0, 2400.0), (2100.0, 2400.0)):
        planter_bed(f, rng, px, py, 0.0, 420.0, 140.0)
    for (bx, by) in ((-500.0, -2250.0), (500.0, -2250.0), (-500.0, -1850.0), (500.0, -1850.0)):
        bollard(f, bx, by, 0.0)
    return f


def try_block(b, clear, block, district, rng, variant):
    """Try the block's centre as the rink plaza site. Returns the plaza centre or None."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    gx, gd = hw + 300.0, hd + 300.0
    if (cx - gx < x0 + 500.0 or cx + gx > x1 - 500.0
            or cy - gd < y0 + 500.0 or cy + gd > y1 - 500.0):
        return None
    for qx, qy in ((cx - gx, cy - gd), (cx + gx, cy - gd), (cx - gx, cy + gd),
                   (cx + gx, cy + gd), (cx, cy)):
        if keepout(qx, qy):
            log(f"skip {block} ({district}): inside the River Walk keep-out")
            return None
    pts = [(cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd), (cx + hw, cy + hd),
           (cx, cy), (cx - hw, cy), (cx + hw, cy), (cx, cy - hd), (cx, cy + hd)]
    zs = []
    for (qx, qy) in pts:
        z = land(clear, qx, qy)
        if z is None:
            log(f"skip {block} ({district}): no land (water or nothing under it)")
            return None
        zs.append(z)
    if max(zs) - min(zs) > FLAT_TOL:
        log(f"skip {block} ({district}): ground varies {max(zs) - min(zs):.0f} cm over limit {FLAT_TOL:.0f}")
        return None
    gz = max(zs)
    foot = min(zs) - 100.0
    # Block interiors only: streets (asphalt) sit outside OP.block rects, so the site stays off them.
    if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 1400.0,
                           what=f"roller rink {block} ({district})"):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        build_plaza(local, cx, cy, gz, foot, hw, hd, rng, variant)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"rink FAILED on {block} ({district}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 1400.0)
    b.merge(local)
    log(f"built {RINK_NAMES[variant % len(RINK_NAMES)]} on {block} ({district}) "
        f"at ({cx:.0f}, {cy:.0f}, pad {gz + 14.0:.0f})")
    return (cx, cy)


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing asset stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    built = []                  # (district, block, cx, cy)

    for district in DISTRICT_ORDER:
        if len(built) >= MAX_RINKS:
            break
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        placed_here = False
        for block in sorted(blocks, key=OP.seed):
            rng = random.Random(OP.seed("prrnx-" + block))
            at = try_block(batch, clear, block, district, rng, len(built))
            if at is not None:
                built.append((district, block, at[0], at[1]))
                placed_here = True
                break
        if not placed_here:
            SKIPPED.append(f"{district} (nothing fitted)")
            log(f"{district}: no block had room for a rink")
        else:
            log(f"{district}: rink placed ({len(built)}/{MAX_RINKS})")

    batch.flush()
    log(f"rinks built: {len(built)}/{MAX_RINKS} " +
        (", ".join(f"{RINK_NAMES[i % len(RINK_NAMES)]} ({d} {blk})"
                   for i, (d, blk, _, _) in enumerate(built)) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if len(built) < MAX_RINKS:
        log("ERROR: fewer than two rinks built; job 946 asks for neon roller rinks "
            "(every district was tried; see the skip lines above)")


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
