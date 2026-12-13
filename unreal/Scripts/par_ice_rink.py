"""par_ice_rink: An open-air ice rink plaza in ring 2 (job 387 of the office swarm).

SWARM.md job row 387, word for word:
"| 387 | `par_ice_rink` | An open-air ice rink plaza in ring 2: lit rink with rails, a glass lodge bar,
fire pits, benches, string lights | `pirx_` | `City/Paradise/IceRink` |  | open |"

Governing text (SWARM.md, "Play and wonder (386-395, Dec 13): add-only"): still Ryan's utopia
rule, in new places only. Additions only, your own prefix and folder, `city_clear.Clearance`
before every piece, stand on `clear.ground(x, y)`, and where that finds nothing usable, skip the
spot and log it. Invented names, no people, no real brands, no browns on furniture. Never build on
Ryan's tower or inside another job's footprint; skip and log instead. 387, 388 and 390 read blocks
from `outskirts_plan.py` and stay off asphalt. Every RULES.md pass holds (bug pass, cleanup pass,
photoreal bar, cross-check by another AI family).

Photoreal pass (job 523, pass_par_ice_rink): the plaza rebuilt from real kit meshes and honest
pieces instead of engine shapes, in the same footprint on the same block.
- Benches are SM_ParkX_SlatSeat / SlatBack slats on SM_ParkX_Bar black steel legs and rails
  (M_ParkX_BenchSlat pale grey composite, M_ParkX_BlackMetal), not engine boxes: the spectator
  benches, the team benches and the penalty-box benches all go through one slat_bank().
- Corner trees are real: SM_ParkX_Flare root flare, SM_ParkX_Trunk tapered trunk, SM_ParkX_Limb
  scaffold limbs rooted through the trunk and SM_ParkX_LeafA / LeafB leaf-card crowns sized from
  their own bounds (MI_ParkX_Bark, MI_ParkX_Leaf_plane / _lime); the grate and soil stay. This also
  fixes a placement bug: the limbs and crowns were built by adding the frame origin to offsets that
  were already frame-relative, so on any turned frame the whole crown sat hundreds of metres away
  from its trunk. Everything is now placed in frame-local space.
- Entrance palms stand in the lathe-turned SM_Lifex_RoundPlanter (scaled to r 78, a soil disc just
  under the rim) instead of a 16 cm engine cylinder ring; a clipped shrub still sits at each foot.
- Fire pits: the stone ring now stands *outside* the steel bowl (16 butted courses, pale cap
  course proud of the wall, the bowl butting into the ring so there is no slot between them) with a
  steel lip, a coal bed under five grate bars and three amber flame tongues; the terrace pit takes a
  smaller ring so its sofas still clear it.
- Lodge: a black knee wall closes the 72 cm slot that used to run under the glass walls (split
  at the doors so the threshold stays open), the eave LED strip is a soffit downlight flush under
  the roof instead of a strip hanging in mid-air, the bar and back-bar glow strips sit flush on
  the faces they light, the back-bar strip is under the top shelf where it belongs, the walls are
  M_RB_LobbyGlass (translucent, two-sided) and the sign fascia is deep enough to carry the name at
  a readable size instead of the 20 cm it had to fit under the roof edge.
- Kiosk: skate blades are under the boots (they used to sit on top), the counter glow strip is
  flush to the counter face and the fascia now stands clear of the roof slab.
- Rink boards: the LED strips are flush to the board face they light (they floated 3.5 cm off, and
  on the north and east runs they faced away from the ice) and the gate leaves get a kickplate;
  floodlight heads aim at the rink centre instead of all four facing the same way.
- Sofas are built with real proportions (steel feet, base, arms, two seat cushions, pillows against
  the back instead of one sunk into it), dining chairs get a steel back frame, the coffee table is
  built in its own frame so its legs stay under the top, and the kiosk's rental benches stand on the
  plaza instead of floating 12 cm above it.
- Two moves: the west spectator bench on the north side stood on the pergola terrace's own stone
  deck inside its seating, so it now stands in the free strip west of the pergola, still facing ice;
  the north-west corner tree stood with its grate buried in that same deck, so it moved 180 cm west
  (its crown still shades the terrace). Nothing else moved.
Every mesh above is an existing asset on main; if one is missing the pass logs it and falls back
to the engine shape it replaces, so the rink still builds. Never creates, saves or destroys
anything outside its own prefix.

What it builds (label prefix pirx_, folder City/Paradise/IceRink; existing materials and engine
shapes only, no new assets, nothing hidden, nothing removed except its own prefix):
- One ice rink plaza ("FROST HOLLOW") on the first ring 2 block centre that fits a clear
  70 x 58 m site (5 m inside the block line, flat traced ground, clear of every existing
  building with `city_clear.Clearance`, clear of the River Walk keep-out, never in bay water,
  never on asphalt: only block interiors from `outskirts_plan.py` are tried). Districts tried in
  this order: sports, wellness, gardens, oldtown, techpark. A district with no fitting block is
  logged and the next is tried; a rink that cannot be built is skipped whole, never half.
- A 56 x 28 m lit rink: a concrete slab, a glossy ice sheet with painted lines (red centre
  line, two blue lines, centre circle and dot, four faceoff circles and dots), white boards with
  a gold kickplate and a steel cap rail, tempered glass above on steel posts, rounded corners
  built from short diagonal segments with closed joints, two team gates and a wide east
  resurfacer gate, team benches and penalty boxes behind the south glass, a lit scoreboard at
  the east end, and four floodlight masts (emissive heads; one real shadowless light each).
- A glass lodge bar ("THE EMBER LODGE") along the north edge: a stone deck, black posts and
  mullions, full-height glass walls, a warm interior (bar counter with stools and a brass rail,
  back bar with lit bottles, a stone fireplace, dining tables with chairs, a rug, pendant
  lights), a solid roof with a lit fascia sign, and a pergola terrace with sofas and string
  lights at its west end.
- A skate hire kiosk near the south-east corner (counter, skate shelves, lit sign), three fire
  pits with seat rings, spectator benches on both long sides, a gated south entrance with a lit
  name sign, string lights between posts over the south terrace and the entrance walk, bollard
  path lights, stone planters with shrubs and flowers, leafy trees in grates at the plaza
  corners and two palms flanking the entrance. Repeated parts are instanced (one ISM actor per
  part); point lights cast no shadows and are capped, the rest of the night glow is emissive.
  No people, no real brands.

Run in the live editor (PC session only, after the ring 2 districts it sits between):
    py "Scripts/par_ice_rink.py"
Log: par_ice_rink.txt next to this script. Safe to re-run: it destroys every pirx_ actor first
(after every reused asset path has been loaded, so a missing asset stops the run before anything
is destroyed) and then rebuilds the same rink on the same block.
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

P = "pirx_"
FOLDER = "City/Paradise/IceRink"

PD = "/Game/Bay/ParkDetail/"
BAY = "/Game/Bay/"
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
# Existing materials only, first choice first. All paths verified under unreal/Content/.
MATS = {
    "grass": [PD + "MI_ParkX_Grass"],
    "pave": [PD + "MI_ParkX_Pave"],
    "field": [LX + "M_Lifex_PaverField"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "mulch": [PD + "MI_ParkX_Mulch"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "stone": [PLZ + "M_PLZ_Stone"],
    "stonewhite": [PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass"],
    "ice": [SG + "M_SGN_ReflWhite", PLZ + "M_PLZ_White"],
    "line_blue": [BAY + "MI_Bay_GlassBlue"],
    "line_red": [LX + "M_Lifex_AwningRed"],
    "kick": [LX + "M_Lifex_FlowerGold"],
    "litwarm": [RB + "M_RB_LitWarm"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "glow_warm": [SG + "M_SGN_GlowWarm"],
    "glow_white": [SG + "M_SGN_GlowWhite"],
    "glow_cool": [SG + "M_SGN_GlowCool"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "fabric_sage": [LX + "M_Lifex_UmbSage"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "bench_slat": [PD + "M_ParkX_BenchSlat", PLZ + "M_PLZ_White"],
    "bench_metal": [PD + "M_ParkX_BlackMetal", PLZ + "M_PLZ_Black"],
    "bark": [PD + "MI_ParkX_Bark", PD + "M_ParkX_Bark", PLZ + "M_PLZ_Trunk"],
    "lobbyglass": [RB + "M_RB_LobbyGlass", SF + "M_SF_Glass"],
    "trunk": [PLZ + "M_PLZ_Trunk"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": [PD + "MI_ParkX_Leaf_lime"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_Shrub"],
    "bloom": [PD + "M_ParkX_Bloom"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
}
MESHES = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
    "leaf": "/Game/Bay/ParkDetail/SM_ParkX_LeafA",
}

# photoreal pass: real kit meshes. Optional, because the rink has to build even where one of them
# is missing: each key falls back to the engine shape it replaces, and says so in the log.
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
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

RINK_NAME = "FROST HOLLOW"
LODGE_NAME = "THE EMBER LODGE"
DISTRICT_ORDER = ["sports", "wellness", "gardens", "oldtown", "techpark"]
SITE_W, SITE_D = 7000.0, 5800.0    # one rink plaza site, 70 x 58 m
FLAT_TOL = 250.0                    # max traced ground spread under a site (cm)
WATER_TOL = 5.0
MAX_RINKS = 1
MAX_LIGHTS = 20

# Rink geometry (local to the rink frame, whose origin is the pad centre + RINK_CY).
RINK_CY = 200.0
RINK_HX, RINK_HY = 2800.0, 1400.0  # ice half extents: 56 x 28 m
SLAB_HX, SLAB_HY = 3100.0, 1700.0  # concrete slab half extents under the ice
CORNER_CUT = 500.0                 # boards turn the corners on 45-degree diagonals
BOARD_KICK = 18.0
BOARD_TOP = 128.0
CAP_TOP = 136.0
GLASS_TOP = 296.0
GATE_HALF = 120.0                   # team gate half width (240 cm gates)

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
    if not eal.does_asset_exist(TEXT_MAT):
        raise RuntimeError(f"required text material missing: {TEXT_MAT}")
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


NO_SHADOW = ("glow", "bulb", "glass", "ice", "wire", "bloom", "flower", "line_")


def seg_transform(p, q, r):
    """A transform for a tapered project mesh whose own size is 100 cm tall along +z and r 50 at its
    foot (SM_ParkX_Trunk / Limb / Flare): it runs from world point p to world point q at foot radius
    r. The pitch is negative for a z-up piece (positive pitch raises local +x, so a +z piece needs
    the opposite sign) -- the same form out_park.py and arts_life.py use for their segs."""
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


def chair(f, lx, ly, z0, yaw):
    """A dining chair facing local +x of its own frame: pale seat and back pad on a black steel
    frame, the rear legs carrying the back posts."""
    cf = f.sub(lx, ly, yaw, z0)
    for sx in (-21.5, 21.5):
        for sy in (-18.0, 18.0):
            cf.cyl("chair_leg", "darkmetal", sx, sy, -2.0, 44.0, 2.2)
    cf.box("chair_seat", "fabric_cream", 0.0, 0.0, 44.0, 52.0, 44.0, 42.0)
    cf.box("chair_back_frame", "darkmetal", -24.0, 0.0, 44.0, 106.0, 4.0, 42.0)
    cf.box("chair_back", "fabric_cream", -19.5, 0.0, 56.0, 102.0, 5.0, 36.0)
    bump("chairs")


def dining_table(f, lx, ly, z0, mk):
    f.cyl("dtab_top", "stonewhite", lx, ly, z0 + 72.0, z0 + 78.0, 62.0)
    f.cyl("dtab_post", "darkmetal", lx, ly, z0, z0 + 72.0, 5.0)
    f.cyl("dtab_foot", "darkmetal", lx, ly, z0, z0 + 6.0, 30.0)
    for a in (45.0, 135.0, 225.0, 315.0):
        cx, cy = rel(lx, ly, a, 105.0, 0.0)
        chair(f, cx, cy, z0, a + 180.0)
    for a in (0.0, 120.0, 240.0):
        cx, cy = rel(lx, ly, a, 34.0, 0.0)
        f.cyl("dtab_candle", "bulb_warm", cx, cy, z0 + 78.0, z0 + 92.0, 3.0)
    bump("dining tables")


def coffee_table(f, lx, ly, z0):
    """A low stone-top coffee table on four steel legs. Built in its own turned frame so the legs
    stay under the top on a turned frame too (the offsets used to be added to the raw position)."""
    tf = f.sub(lx, ly, 0.0, z0)
    tf.box("ctab_top", "stonewhite", 0.0, 0.0, 36.0, 42.0, 130.0, 65.0)
    for sx in (-52.0, 52.0):
        for sy in (-22.0, 22.0):
            tf.box("ctab_leg", "darkmetal", sx, sy, 0.0, 36.0, 6.0, 6.0)
    tf.cyl("ctab_vase", "glass", 0.0, 0.0, 42.0, 58.0, 7.0)
    tf.ell("ctab_bloom", "bloom", 0.0, 0.0, 62.0, 12.0, 12.0, 9.0)
    bump("coffee tables")


def firepit(f, lx, ly, z0, ring_ri=115.0, light_it=True):
    """An open fire pit: a stone seat ring standing *outside* the steel bowl (16 butted courses with
    a pale cap course proud of the wall), the bowl butting into the ring so there is no slot between
    them, a coal bed under five grate bars and three amber flame tongues. ring_ri is the ring's inner
    radius, so a tight terrace takes a smaller pit (its outer radius is ring_ri + 46)."""
    rm = ring_ri + 23.0
    n = 16
    chord = 2.0 * rm * math.tan(math.pi / n) + 2.0        # a touch long so the joints close
    for k in range(n):
        a = 360.0 * k / n
        cx, cy = rel(lx, ly, a, rm, 0.0)
        f.boxc("fire_stone", "stone", cx, cy, z0 + 20.0, chord, 46.0, 40.0, yaw=a + 90.0)
        f.boxc("fire_cap", "stonewhite", cx, cy, z0 + 43.0, chord + 4.0, 52.0, 6.0, yaw=a + 90.0)
    bowl_r = ring_ri + 4.0                                # 4 cm into the ring's inner face
    f.cyl("fire_bowl", "black", lx, ly, z0, z0 + 26.0, bowl_r)
    f.cyl("fire_lip", "steel", lx, ly, z0 + 25.0, z0 + 31.0, bowl_r - 7.0)
    f.cyl("fire_coal", "black", lx, ly, z0 + 26.0, z0 + 32.0, bowl_r - 16.0)
    for k in range(5):
        gy = (k - 2) * (bowl_r - 26.0) / 2.0
        half = math.sqrt(max(0.0, (bowl_r - 20.0) ** 2 - gy * gy))
        if half > 10.0:
            f.box("fire_grate", "darkmetal", lx, ly + gy, z0 + 31.0, z0 + 35.0, half * 2.0, 5.0)
    for k in range(3):
        fx, fy = rel(lx, ly, 30.0 + k * 120.0, 26.0, 0.0)
        fr = (34.0, 25.0, 17.0)[k]
        fh = (62.0, 46.0, 32.0)[k]
        f.ell("fire_flame", "bulb_amber" if k < 2 else "bulb_warm", fx, fy,
              z0 + 35.0 + fh / 2.0, fr, fr, fh / 2.0)
    bump("fire pits")
    if light_it:
        f.light("fire_light", lx, ly, z0 + 150.0, 45.0, 750.0, (255, 150, 80))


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
    """A festoon/lamp post: dark pole on a square plate with a brass collar near the top.
    Batch.box/cyl take centre positions and full sizes (never z0/z1)."""
    b.box("post_plate", "black", ox, oy, oz + 1.0, 26.0, 26.0, 4.0)
    pole_len = top_z - 8.0 - oz
    b.cyl("post_pole", "black", ox, oy, (oz + top_z - 8.0) / 2.0, pole_len, 5.0)
    b.cyl("post_collar", "brass", ox, oy, top_z - 10.0, 8.0, 6.5)
    b.cyl("post_cap", "black", ox, oy, top_z - 4.0, 8.0, 7.0)
    bump("festoon posts")


def mast_aim(lx, ly):
    """The turn that points a floodlight mast's heads at the rink centre, in the plaza frame:
    flood_mast's heads face local +y of a frame turned by the return value (bearing less 90 degrees).
    The heads stay level -- a pitch that tips them over the ice would need a roll whose sign this
    script has no proven use for, and level heads read fine at 11 m."""
    return math.degrees(math.atan2(RINK_CY - ly, -lx)) - 90.0


def flood_mast(f, lx, ly, z0, aim=0.0):
    """A 12 m floodlight mast: dark tapered pole, a crossbar turned to `aim` and three glowing heads
    on it, all facing the rink centre instead of one fixed bearing."""
    f.box("mast_base", "concrete", lx, ly, z0 - 2.0, z0 + 30.0, 90.0, 90.0)
    f.cyl("mast_pole", "darkmetal", lx, ly, z0 + 30.0, z0 + 1150.0, 22.0)
    f.cyl("mast_collar", "brass", lx, ly, z0 + 180.0, z0 + 200.0, 26.0)
    mf = f.sub(lx, ly, aim)        # the heads face local +y of the turned frame
    mf.box("mast_bar", "darkmetal", 0.0, 0.0, z0 + 1130.0, z0 + 1150.0, 340.0, 18.0)
    for sx in (-140.0, 0.0, 140.0):
        mf.box("mast_head", "black", sx, 0.0, z0 + 1080.0, z0 + 1130.0, 64.0, 40.0)
        mf.box("mast_lens", "glow_white", sx, 21.0, z0 + 1092.0, z0 + 1118.0, 52.0, 3.0)
    f.light("mast_light", lx, ly, z0 + 1050.0, 90.0, 2600.0, (235, 242, 255))
    bump("floodlight masts")


# ------------------------------------------------------------------ the rink
def board_run(f, r, cx, cy, x0, x1, horizontal=True, side=1.0):
    """One straight run of boards + glass along local line cy (horizontal) or cx (vertical),
    from x0 to x1 in the run direction. side is the way the board faces the ice (+-1), so the LED
    strip sits on the face that looks onto the rink. Base heights are above the rink frame
    (ice top = 14)."""
    ln = x1 - x0
    if ln < 60.0:
        return
    mx = (x0 + x1) / 2.0
    if horizontal:
        f.box("board_kick", "kick", mx, cy, 14.0, 32.0, ln, 10.0)
        f.box("board_white", "stonewhite", mx, cy, 32.0, BOARD_TOP + 14.0, ln, 10.0)
        f.box("board_cap", "steel", mx, cy, BOARD_TOP + 14.0, CAP_TOP + 14.0, ln, 14.0)
        f.box("board_led", "bulb_warm", mx, cy + side * 5.0, BOARD_TOP + 8.0, BOARD_TOP + 13.0,
              ln - 20.0, 2.0)
        f.box("glass", "glass", mx, cy, CAP_TOP + 14.0, GLASS_TOP + 14.0, ln, 3.0)
        n = max(2, int(math.ceil(ln / 240.0)))
        for k in range(n + 1):
            px = x0 + ln * k / n
            f.box("glass_post", "steel", px, cy, 14.0, GLASS_TOP + 14.0, 8.0, 8.0)
    else:
        f.box("board_kick_v", "kick", cx, mx, 14.0, 32.0, 10.0, ln)
        f.box("board_white_v", "stonewhite", cx, mx, 32.0, BOARD_TOP + 14.0, 10.0, ln)
        f.box("board_cap_v", "steel", cx, mx, BOARD_TOP + 14.0, CAP_TOP + 14.0, 14.0, ln)
        f.box("board_led_v", "bulb_warm", cx + side * 5.0, mx, BOARD_TOP + 8.0, BOARD_TOP + 13.0,
              2.0, ln - 20.0)
        f.box("glass_v", "glass", cx, mx, CAP_TOP + 14.0, GLASS_TOP + 14.0, 3.0, ln)
        n = max(2, int(math.ceil(ln / 240.0)))
        for k in range(n + 1):
            py = x0 + ln * k / n
            f.box("glass_post_v", "steel", cx, py, 14.0, GLASS_TOP + 14.0, 8.0, 8.0)
    bump("board runs")


def board_corner(f, r, sx, sy):
    """One rounded corner: a 45-degree diagonal closing the boards and glass between the
    straight runs. sx, sy are the corner signs (+-1)."""
    hx, hy = RINK_HX, RINK_HY
    cut = CORNER_CUT
    mx, my = sx * (hx - cut / 2.0), sy * (hy - cut / 2.0)
    yaw = math.degrees(math.atan2(-sy, sx))
    ln = cut * math.sqrt(2.0) + 14.0  # a touch long so the joints close
    f.box("board_kick_c", "kick", mx, my, 14.0, 32.0, ln, 10.0, yaw=yaw)
    f.box("board_white_c", "stonewhite", mx, my, 32.0, BOARD_TOP + 14.0, ln, 10.0, yaw=yaw)
    f.box("board_cap_c", "steel", mx, my, BOARD_TOP + 14.0, CAP_TOP + 14.0, ln, 14.0, yaw=yaw)
    f.box("glass_c", "glass", mx, my, CAP_TOP + 14.0, GLASS_TOP + 14.0, ln, 3.0, yaw=yaw)
    for e in (-1.0, 1.0):
        ex = mx + math.cos(math.radians(yaw)) * e * ln / 2.0
        ey = my + math.sin(math.radians(yaw)) * e * ln / 2.0
        f.box("glass_post_c", "steel", ex, ey, 14.0, GLASS_TOP + 14.0, 8.0, 8.0)
    bump("board corners")


def build_rink(f, rng):
    """The ice sheet, markings, boards, gates, benches, scoreboard and floodlights."""
    hx, hy = RINK_HX, RINK_HY
    cut = CORNER_CUT
    # concrete slab under the ice, then the ice sheet (tops 0.6+ apart, never coplanar)
    f.box("slab", "concrete", 0.0, 0.0, 0.0, 8.0, 2 * SLAB_HX, 2 * SLAB_HY)
    f.box("slab_edge", "stone", 0.0, SLAB_HY - 12.0, 8.0, 16.0, 2 * SLAB_HX, 24.0)
    f.box("slab_edge_s", "stone", 0.0, -SLAB_HY + 12.0, 8.0, 16.0, 2 * SLAB_HX, 24.0)
    f.box("ice", "ice", 0.0, 0.0, 8.0, 14.0, 2 * hx, 2 * hy)
    # painted lines sit 0.6 above the ice (no flicker)
    f.box("line_centre", "line_red", 0.0, 0.0, 14.6, 15.6, 30.0, 2 * hy - 40.0)
    for bx in (-1000.0, 1000.0):
        f.box("line_blue", "line_blue", bx, 0.0, 14.6, 15.6, 40.0, 2 * hy - 40.0)
    f.cyl("circle_centre", "line_blue", 0.0, 0.0, 14.6, 15.6, 450.0)
    f.cyl("circle_ice", "ice", 0.0, 0.0, 14.6, 15.7, 410.0)
    f.cyl("dot_centre", "line_red", 0.0, 0.0, 14.6, 15.8, 45.0)
    for fx in (-1900.0, 1900.0):
        for fy in (-700.0, 700.0):
            f.cyl("circle_face", "line_red", fx, fy, 14.6, 15.6, 300.0)
            f.cyl("circle_face_ice", "ice", fx, fy, 14.6, 15.7, 262.0)
            f.cyl("dot_face", "line_red", fx, fy, 14.6, 15.8, 30.0)
    bump("ice markings")
    # boards: north run whole, south run split for two team gates, ends whole, corners diagonal
    edge = hx - cut
    board_run(f, rng, 0.0, hy, -edge, edge, horizontal=True, side=-1.0)
    board_run(f, rng, 0.0, -hy, -edge, -900.0 - GATE_HALF, horizontal=True)
    board_run(f, rng, 0.0, -hy, -900.0 + GATE_HALF, 900.0 - GATE_HALF, horizontal=True)
    board_run(f, rng, 0.0, -hy, 900.0 + GATE_HALF, edge, horizontal=True)
    board_run(f, rng, hx, 0.0, -hy + cut, -170.0, horizontal=False, side=-1.0)
    board_run(f, rng, hx, 0.0, 170.0, hy - cut, horizontal=False, side=-1.0)
    board_run(f, rng, -hx, 0.0, -hy + cut, hy - cut, horizontal=False)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            board_corner(f, rng, sx, sy)
    # team gates: posts plus glass doors swung open onto the ice
    for gx in (-900.0, 900.0):
        for s in (-1.0, 1.0):
            f.box("gate_post", "steel", gx + s * GATE_HALF, -hy, 14.0, GLASS_TOP + 14.0, 10.0, 10.0)
        door = f.sub(gx - GATE_HALF, -hy, 28.0)
        door.box("gate_door", "glass", 110.0, 0.0, CAP_TOP + 14.0, GLASS_TOP + 14.0, 220.0, 3.0)
        door.box("gate_door_kick", "kick", 110.0, 0.0, 14.0, 32.0, 220.0, 8.0)
        door.box("gate_door_frame", "steel", 110.0, 0.0, 32.0, BOARD_TOP + 14.0, 228.0, 6.0)
    bump("team gates", 2)
    # wide resurfacer gate centred on the east end: two open steel-framed glass leaves
    f.box("gate_post_e", "steel", hx, -160.0, 14.0, GLASS_TOP + 14.0, 10.0, 10.0)
    f.box("gate_post_e", "steel", hx, 160.0, 14.0, GLASS_TOP + 14.0, 10.0, 10.0)
    for s in (-1.0, 1.0):
        leaf = f.sub(hx, s * 160.0, s * 55.0)
        leaf.box("gate_leaf", "glass", 130.0, 0.0, CAP_TOP + 14.0, GLASS_TOP + 14.0, 260.0, 3.0)
        leaf.box("gate_leaf_kick", "kick", 130.0, 0.0, 14.0, 32.0, 260.0, 8.0)
        leaf.box("gate_leaf_frame", "steel", 130.0, 0.0, 32.0, BOARD_TOP + 14.0, 268.0, 6.0)
    bump("resurfacer gates", 1)
    # team benches and penalty boxes behind the south glass, facing the ice (+y)
    for gx in (-900.0, 900.0):
        bf = f.sub(gx, -hy - 420.0, 0.0)
        bf.box("team_shelter_roof", "darkmetal", 0.0, 0.0, 250.0, 262.0, 560.0, 200.0)
        for px in (-260.0, 260.0):
            bf.box("team_shelter_post", "steel", px, -85.0, 0.0, 250.0, 10.0, 10.0)
            bf.box("team_shelter_post_f", "steel", px, 85.0, 0.0, 250.0, 10.0, 10.0)
        if not slat_bank(bf, 480.0, seat_ly=-20.0, back_ly=-44.0, legs=(-200.0, 200.0)):
            bf.box("team_bench", "concrete", 0.0, -20.0, 44.0, 52.0, 480.0, 40.0)
            for px in (-200.0, 200.0):
                bf.box("team_bench_leg", "darkmetal", px, -20.0, 0.0, 44.0, 10.0, 36.0)
            bf.box("team_bench_back", "darkmetal", 0.0, -48.0, 52.0, 120.0, 480.0, 8.0)
        bf.box("team_shelf", "darkmetal", 0.0, 60.0, 90.0, 96.0, 480.0, 30.0)
    for px in (-320.0, 320.0):
        bf = f.sub(px, -hy - 420.0, 0.0)
        if not slat_bank(bf, 220.0, seat_ly=0.0, back_ly=-24.0, legs=(-80.0, 80.0)):
            bf.box("pen_bench", "concrete", 0.0, 0.0, 44.0, 52.0, 220.0, 40.0)
            for qx in (-80.0, 80.0):
                bf.box("pen_bench_leg", "darkmetal", qx, 0.0, 0.0, 44.0, 10.0, 36.0)
            bf.box("pen_back", "darkmetal", 0.0, -28.0, 52.0, 120.0, 220.0, 8.0)
        bf.box("pen_roof", "glass", 0.0, 0.0, 250.0, 258.0, 260.0, 160.0)
        for qx in (-120.0, 120.0):
            bf.box("pen_post", "steel", qx, -70.0, 0.0, 250.0, 8.0, 8.0)
    bump("team benches", 2)
    bump("penalty boxes", 2)


def build_scoreboard(f):
    """A lit scoreboard past the east end, facing the rink (-x)."""
    sb = f.sub(RINK_HX + 560.0, 0.0, 0.0)
    for s in (-1.0, 1.0):
        sb.box("score_post", "darkmetal", 0.0, s * 190.0, 0.0, 480.0, 24.0, 24.0)
    sb.box("score_panel", "black", 0.0, 0.0, 480.0, 720.0, 60.0, 560.0)
    sb.box("score_face", "glass", -32.0, 0.0, 490.0, 710.0, 4.0, 540.0)
    sb.box("score_glow", "glow_cool", -30.0, 0.0, 495.0, 705.0, 2.0, 530.0)
    sb.text("score_home", "FROST  2", -36.0, 0.0, 660.0, 30.0, (235, 242, 255), yaw=180.0)
    sb.text("score_away", "EMBER  1", -36.0, 0.0, 600.0, 30.0, (255, 214, 170), yaw=180.0)
    sb.text("score_clock", "12:00", -36.0, 0.0, 540.0, 26.0, (255, 236, 205), yaw=180.0)
    bump("scoreboards", 1)


# ------------------------------------------------------------------ the lodge
def build_lodge(f, rng):
    """The glass lodge bar along the north edge: deck, glass pavilion, bar, fireplace."""
    lodge = f.sub(0.0, 2300.0, 0.0)
    # stone deck (steps down to the rink path on its south side)
    lodge.box("lodge_deck", "concrete", 0.0, 0.0, -30.0, 10.0, 3600.0, 760.0)
    lodge.box("lodge_deck_top", "stone", 0.0, 0.0, 10.0, 18.0, 3600.0, 760.0)
    # one step strip butted between the rink slab edge and the deck (no gaps, no overlap)
    lodge.box("lodge_step", "stone", 0.0, -390.0, 0.0, 9.0, 3400.0, 20.0)
    # glass pavilion: black corner posts, mullions, glass walls, solid roof
    for px in (-1700.0, 1700.0):
        for py in (-300.0, 300.0):
            lodge.box("lodge_post", "black", px, py, 18.0, 338.0, 24.0, 24.0)
    for gx in range(-1500, 1501, 250):
        lodge.box("lodge_mullion_s", "black", float(gx), -300.0, 18.0, 300.0, 10.0, 10.0)
        lodge.box("lodge_mullion_n", "black", float(gx), 300.0, 18.0, 300.0, 10.0, 10.0)
    lodge.box("lodge_glass_s", "lobbyglass", 0.0, -300.0, 90.0, 300.0, 3400.0, 6.0)
    lodge.box("lodge_glass_n", "lobbyglass", 0.0, 300.0, 90.0, 300.0, 3400.0, 6.0)
    lodge.box("lodge_glass_e", "lobbyglass", 1700.0, 0.0, 90.0, 300.0, 6.0, 600.0)
    lodge.box("lodge_glass_w", "lobbyglass", -1700.0, 0.0, 90.0, 300.0, 6.0, 600.0)
    # knee walls closing the deck-to-glass slot (split at the doors, so the threshold stays open)
    lodge.box("lodge_knee_sw", "black", -908.0, -300.0, 18.0, 90.0, 1584.0, 12.0)
    lodge.box("lodge_knee_se", "black", 908.0, -300.0, 18.0, 90.0, 1584.0, 12.0)
    lodge.box("lodge_knee_n", "black", 0.0, 300.0, 18.0, 90.0, 3400.0, 12.0)
    lodge.box("lodge_knee_e", "black", 1700.0, 0.0, 18.0, 90.0, 12.0, 600.0)
    lodge.box("lodge_knee_w", "black", -1700.0, 0.0, 18.0, 90.0, 12.0, 600.0)
    lodge.box("lodge_head", "black", 0.0, 0.0, 300.0, 312.0, 3448.0, 648.0)
    lodge.box("lodge_roof", "concrete", 0.0, 0.0, 312.0, 336.0, 3520.0, 720.0)
    # a deeper sign fascia on all four sides: at 292..336 the roof edge only left a 20 cm band to
    # hang the name in, which is why the sign was tiny. 272..336 gives it room at a readable size.
    lodge.box("lodge_fascia", "black", 0.0, -352.0, 272.0, 336.0, 3520.0, 12.0)
    lodge.box("lodge_fascia_n", "black", 0.0, 352.0, 272.0, 336.0, 3520.0, 12.0)
    lodge.box("lodge_fascia_e", "black", 1752.0, 0.0, 272.0, 336.0, 12.0, 720.0)
    lodge.box("lodge_fascia_w", "black", -1752.0, 0.0, 272.0, 336.0, 12.0, 720.0)
    # soffit downlight on the rink side, flush to the roof soffit (no strip hanging in mid-air)
    lodge.box("lodge_eave_led", "bulb_warm", 0.0, -340.0, 309.0, 312.0, 3200.0, 6.0)
    lodge.text("lodge_name", LODGE_NAME, 0.0, -360.0, 292.0, 34.0, (255, 236, 205), yaw=270.0)
    bump("lodge shells", 1)
    # double doors centred on the rink face, glass leaves standing open
    for s in (-1.0, 1.0):
        lodge.box("lodge_door_post", "steel", s * 110.0, -300.0, 18.0, 300.0, 12.0, 12.0)
    for s in (-1.0, 1.0):
        leaf = lodge.sub(s * 110.0, -300.0, s * 38.0, z=18.0)
        leaf.box("lodge_door", "glass", 95.0, 0.0, 0.0, 262.0, 190.0, 4.0)
        leaf.box("lodge_door_rail", "steel", 95.0, 0.0, 96.0, 104.0, 198.0, 8.0)
    # the bar along the north wall: plinth, counter, brass rail, stools, back bar
    lodge.box("bar_plinth", "black", 0.0, 190.0, 18.0, 28.0, 2200.0, 90.0)
    lodge.box("bar_base", "darkmetal", 0.0, 190.0, 28.0, 122.0, 2140.0, 76.0)
    lodge.box("bar_top", "stonewhite", 0.0, 190.0, 122.0, 130.0, 2240.0, 102.0)
    lodge.box("bar_led", "bulb_warm", 0.0, 150.0, 112.0, 118.0, 2140.0, 4.0)
    for i in range(6):
        sx = -875.0 + i * 350.0
        lodge.cyl("bar_stool_seat", "fabric_navy", sx, 90.0, 80.0, 90.0, 24.0)
        lodge.cyl("bar_stool_post", "steel", sx, 90.0, 22.0, 80.0, 3.5)
        lodge.cyl("bar_stool_foot", "steel", sx, 90.0, 18.0, 22.0, 16.0)
    lodge.boxc("bar_rail", "brass", 0.0, 130.0, 34.0, 2140.0, 4.0, 4.0)
    for zi in (150.0, 205.0, 260.0):
        lodge.box("backbar_shelf", "darkmetal", 0.0, 272.0, zi, zi + 6.0, 2200.0, 30.0)
        for i in range(12):
            bx = -990.0 + i * 180.0 + (30.0 if int(zi) % 2 else 0.0)
            mk = "bottle" if (i + int(zi)) % 3 else "glass"
            lodge.cyl("backbar_bottle", mk, bx, 272.0, zi + 6.0, zi + 32.0, 4.6)
    lodge.box("backbar_led", "bulb_warm", 0.0, 272.0, 254.0, 260.0, 2200.0, 6.0)
    lodge.box("bar_backglow", "litwarm", 0.0, 295.5, 120.0, 270.0, 2200.0, 3.0)
    bump("lodge bars", 1)
    # stone fireplace on the east end, hearth, amber fire, steel flue through the roof
    lodge.box("fire_hearth", "stone", 1400.0, 0.0, 18.0, 60.0, 320.0, 200.0)
    lodge.box("fire_back", "stone", 1520.0, 0.0, 60.0, 300.0, 80.0, 220.0)
    lodge.box("fire_side_l", "stone", 1380.0, -110.0, 60.0, 190.0, 200.0, 24.0)
    lodge.box("fire_side_r", "stone", 1380.0, 110.0, 60.0, 190.0, 200.0, 24.0)
    lodge.box("fire_flame", "bulb_amber", 1440.0, 0.0, 60.0, 130.0, 60.0, 120.0)
    lodge.boxc("fire_flame_hi", "bulb_warm", 1440.0, 0.0, 145.0, 30.0, 60.0, 34.0)
    lodge.cyl("fire_flue", "black", 1520.0, 0.0, 300.0, 420.0, 26.0)
    lodge.light("fireplace_light", 1400.0, 0.0, 200.0, 50.0, 900.0, (255, 150, 80))
    # west end seating: rug, sofas, coffee table, dining set, pendants
    lodge.box("lounge_rug", "fabric_navy", -1100.0, 0.0, 18.0, 20.5, 900.0, 520.0)
    sofa(lodge, -1250.0, -140.0, 20.0, 270.0)
    sofa(lodge, -950.0, 150.0, 20.0, 90.0)
    coffee_table(lodge, -1100.0, 0.0, 20.0)
    dining_table(lodge, -500.0, -80.0, 18.0, "fabric_cream")
    dining_table(lodge, -500.0, 160.0, 18.0, "fabric_sage")
    for px in (-1300.0, -900.0, -500.0):
        lodge.cyl("pendant_rod", "black", px, 0.0, 270.0, 312.0, 1.8)
        lodge.ell("pendant_bulb", "bulb_warm", px, 0.0, 264.0, 9.0, 9.0, 12.0)
    lodge.light("lodge_light_w", -900.0, 0.0, 280.0, 55.0, 1100.0)
    lodge.light("lodge_light_e", 600.0, 100.0, 280.0, 55.0, 1100.0)
    # pergola terrace on the lodge's west end: posts, beams, slats, sofas, string lights
    perg = f.sub(-2600.0, 2300.0, 0.0)
    perg_top = 308.0
    for px in (-450.0, 0.0, 450.0):
        for py in (-330.0, 330.0):
            perg.box("perg_post", "black", px, py, 8.0, perg_top, 16.0, 16.0)
    for py in (-330.0, 330.0):
        perg.box("perg_beam", "black", 0.0, py, perg_top, perg_top + 16.0, 980.0, 16.0)
    for i in range(5):
        perg.box("perg_slat", "concrete", -400.0 + i * 200.0, 0.0, perg_top + 17.0, perg_top + 23.0,
                 60.0, 720.0)
    perg.box("perg_deck", "stone", 0.0, 0.0, 0.0, 8.0, 1000.0, 760.0)
    sofa(perg, -150.0, -150.0, 8.0, 270.0)
    sofa(perg, 150.0, 150.0, 8.0, 90.0)
    coffee_table(perg, 0.0, 0.0, 8.0)
    # the terrace pit takes a small ring: its outer radius is ring_ri + 46 = 100, which clears the
    # sofas either side (their nearest corners are 108 cm from the pit centre)
    firepit(perg, 0.0, -260.0, 8.0, ring_ri=54.0)
    wx0, wy0 = perg.world(-450.0, -330.0)
    wx1, wy1 = perg.world(450.0, -330.0)
    festoon(f.b, wx0, wy0, perg.oz + perg_top - 10.0, wx1, wy1, perg.oz + perg_top - 10.0)
    vx0, vy0 = perg.world(-450.0, 330.0)
    vx1, vy1 = perg.world(450.0, 330.0)
    festoon(f.b, vx0, vy0, perg.oz + perg_top - 10.0, vx1, vy1, perg.oz + perg_top - 10.0)
    bump("pergolas", 1)


# ------------------------------------------------------------------ kiosk, plaza
def build_kiosk(f, rng):
    """Skate hire kiosk near the south-east corner: hut, counter, skate shelves, lit sign."""
    k = f.sub(2700.0, -2300.0, 0.0)
    k.box("kiosk_floor", "concrete", 0.0, 0.0, -6.0, 12.0, 460.0, 340.0)
    k.box("kiosk_back", "stonewhite", 0.0, 160.0, 12.0, 300.0, 460.0, 20.0)
    k.box("kiosk_side_l", "stonewhite", -220.0, 0.0, 12.0, 300.0, 20.0, 340.0)
    k.box("kiosk_side_r", "stonewhite", 220.0, 0.0, 12.0, 300.0, 20.0, 340.0)
    k.box("kiosk_roof", "darkmetal", 0.0, 0.0, 300.0, 322.0, 520.0, 400.0)
    k.box("kiosk_fascia", "black", 0.0, -192.0, 272.0, 322.0, 520.0, 12.0)
    k.text("kiosk_name", "SKATE HIRE", 0.0, -200.0, 286.0, 20.0, (255, 236, 205), yaw=270.0)
    k.box("kiosk_counter", "stonewhite", 0.0, -140.0, 92.0, 100.0, 400.0, 60.0)
    k.box("kiosk_counter_base", "darkmetal", 0.0, -140.0, 12.0, 92.0, 380.0, 50.0)
    k.box("kiosk_counter_glow", "glow_warm", 0.0, -166.5, 60.0, 88.0, 380.0, 3.0)
    for zi in (130.0, 185.0, 240.0):
        k.box("kiosk_shelf", "darkmetal", 0.0, 130.0, zi, zi + 5.0, 400.0, 40.0)
        for i in range(8):
            bx = -175.0 + i * 50.0
            k.box("kiosk_blade", "steel", bx, 130.0, zi + 5.0, zi + 9.0, 34.0, 3.0)
            k.box("kiosk_skate", "black", bx, 130.0, zi + 9.0, zi + 26.0, 34.0, 12.0)
    k.cyl("kiosk_pendant_rod", "black", 0.0, -40.0, 262.0, 300.0, 1.8)
    k.ell("kiosk_pendant", "bulb_warm", 0.0, -40.0, 256.0, 9.0, 9.0, 12.0)
    k.light("kiosk_light", 0.0, -40.0, 250.0, 35.0, 700.0)
    # rental benches outside the hatch, on the plaza (the kiosk floor stops at ly -170), facing
    # the rink (+y)
    bench(k, -160.0, -320.0, 0.0, yaw=0.0)
    bench(k, 160.0, -320.0, 0.0, yaw=0.0)
    bump("kiosks", 1)


def build_plaza(b, cx, cy, gz, foot, hw, hd, rng):
    """The plaza ground and everything that stands on it. Returns the pad frame."""
    # grass apron, pad body and paved top: built through a Frame so z0/z1 stay honest
    # (Batch.box takes centre z, never z0/z1).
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
    build_rink(rink, rng)
    build_scoreboard(rink)
    build_lodge(f, rng)
    build_kiosk(f, rng)

    # entrance walk from the south kerb gap to the rink slab, with a darker centre band
    f.box("walk", "field", 0.0, -2150.0, 0.0, 4.0, 700.0, 1300.0)
    f.box("walk_band", "stone", 0.0, -2150.0, 4.0, 6.5, 200.0, 1300.0)
    # entrance gate: stone pylons, steel beam, lit name sign facing south, warm downlight
    for s in (-1.0, 1.0):
        f.box("gate_pylon", "stone", s * 380.0, -hd + 60.0, 0.0, 260.0, 60.0, 60.0)
        f.box("gate_cap", "black", s * 380.0, -hd + 60.0, 260.0, 276.0, 76.0, 76.0)
        f.boxc("gate_lamp", "bulb_warm", s * 380.0, -hd + 60.0, 250.0, 30.0, 12.0, 14.0)
    f.box("gate_beam", "black", 0.0, -hd + 60.0, 260.0, 282.0, 840.0, 20.0)
    f.box("gate_sign", "black", 0.0, -hd + 48.0, 282.0, 340.0, 720.0, 10.0)
    f.text("gate_name", RINK_NAME, 0.0, -hd + 40.0, 311.0, 34.0, (255, 236, 205), yaw=270.0)
    f.light("gate_light", 0.0, -hd + 60.0, 300.0, 40.0, 900.0)
    palm_at(f, rng, -750.0, -hd + 200.0, 0.0, scale=1.1)
    palm_at(f, rng, 750.0, -hd + 200.0, 0.0, scale=1.0)
    bump("entrance gates", 1)

    # floodlight masts at the rink corners (inside the pad, clear of the slab and lodge)
    flood_mast(f, -3300.0, RINK_CY - 1500.0, 0.0, mast_aim(-3300.0, RINK_CY - 1500.0))
    flood_mast(f, 3300.0, RINK_CY - 1500.0, 0.0, mast_aim(3300.0, RINK_CY - 1500.0))
    flood_mast(f, -3300.0, RINK_CY + 1500.0, 0.0, mast_aim(-3300.0, RINK_CY + 1500.0))
    flood_mast(f, 3300.0, RINK_CY + 1500.0, 0.0, mast_aim(3300.0, RINK_CY + 1500.0))

    # fire pits with seat rings on the south terrace (clear of the entrance walk)
    for fx in (-2200.0, 2200.0):
        firepit(f, fx, -1950.0, 0.0)
        sofa(f, fx - 260.0, -1950.0, 0.0, 270.0)
        sofa(f, fx + 260.0, -1950.0, 0.0, 90.0)
        bench(f, fx, -1680.0, 0.0, yaw=180.0)
        bench(f, fx, -2220.0, 0.0, yaw=0.0)

    # spectator benches: south side facing the ice (+y), north side flanks facing it (-y)
    for sx in (-2800.0, -1400.0, 1400.0, 2800.0):
        bench(f, sx, -1850.0, 0.0, yaw=0.0)
    # the west north bench moved from x -2500 to x -3300 (logged in the header): at -2500 it stood
    # on the pergola terrace's own stone deck (x -3100..-2100, y 1920..2680). Out here it is clear
    # of the pergola edge, the west kerb (x -3500..-3470) and the north-west floodlight mast, and
    # it still faces the ice.
    bench(f, -3300.0, 2010.0, 0.0, yaw=180.0)
    bench(f, 2500.0, 2010.0, 0.0, yaw=180.0)

    # string lights over the south terrace and the entrance walk
    for (px0, py0, px1, py1) in ((-2600.0, -1900.0, -1400.0, -1900.0),
                                 (1400.0, -1900.0, 2600.0, -1900.0)):
        mast_post(b, cx + px0, cy + py0, pz, pz + 340.0)
        mast_post(b, cx + px1, cy + py1, pz, pz + 340.0)
        festoon(b, cx + px0, cy + py0, pz + 332.0, cx + px1, cy + py1, pz + 332.0)
    mast_post(b, cx - 400.0, cy - 2500.0, pz, pz + 340.0)
    mast_post(b, cx + 400.0, cy - 2500.0, pz, pz + 340.0)
    mast_post(b, cx - 400.0, cy - 1700.0, pz, pz + 340.0)
    mast_post(b, cx + 400.0, cy - 1700.0, pz, pz + 340.0)
    festoon(b, cx - 400.0, cy - 2500.0, pz + 332.0, cx - 400.0, cy - 1700.0, pz + 332.0)
    festoon(b, cx + 400.0, cy - 2500.0, pz + 332.0, cx + 400.0, cy - 1700.0, pz + 332.0)

    # planting: corner trees, edge planters, bollards along the entrance walk
    # the north-west tree moved from x -3100 to x -3280 (logged in the header): at -3100 its grate
    # (r 78) was buried in the pergola terrace deck, whose west edge is at x -3100. Out here it is
    # clear of the deck, the west kerb and the north-west mast, and its crown still shades the
    # terrace.
    leaf_tree(f, rng, -3280.0, 2500.0, 0.0)
    leaf_tree(f, rng, 3100.0, 2500.0, 0.0)
    leaf_tree(f, rng, -3100.0, -2500.0, 0.0)
    leaf_tree(f, rng, 3100.0, -2500.0, 0.0)
    for (px, py) in ((-3200.0, 0.0), (3200.0, 0.0), (-3200.0, 1200.0), (3200.0, 1200.0),
                     (-1500.0, 2500.0), (1500.0, 2500.0)):
        planter_bed(f, rng, px, py, 0.0, 420.0, 140.0)
    for (bx, by) in ((-500.0, -2300.0), (500.0, -2300.0), (-500.0, -1900.0), (500.0, -1900.0)):
        bollard(f, bx, by, 0.0)
    return f


def try_block(b, clear, block, district, rng):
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
                           what=f"ice rink {block} ({district})"):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        build_plaza(local, cx, cy, gz, foot, hw, hd, rng)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"rink FAILED on {block} ({district}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 1400.0)
    b.merge(local)
    log(f"built {RINK_NAME} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, pad {gz + 14.0:.0f})")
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
            rng = random.Random(OP.seed("pirx-" + block))
            at = try_block(batch, clear, block, district, rng)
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
        (", ".join(f"{RINK_NAME} ({d} {blk})" for d, blk, _, _ in built) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if len(built) < MAX_RINKS:
        log("ERROR: no rink built; job 387 asks for one open-air ice rink plaza "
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
