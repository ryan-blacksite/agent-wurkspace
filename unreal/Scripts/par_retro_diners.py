"""par_retro_diners: Retro diners (job 1118).

SWARM.md job row 1118, word for word:
"| 1118 | `par_retro_diners` | Retro diners: chrome fifties diners with neon, booths, jukeboxes and a parking lot hangout | `prdx_` | `City/Paradise/RetroDiners` |  | open |"

What it builds (label prefix prdx_, folder City/Paradise/RetroDiners; existing materials,
engine shapes, the existing shrub mesh and the Traffic tyre/rim kit meshes only, instanced
one actor per part, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to three chrome fifties diners of one chain design (different invented name and neon
  colour each), sited by a clearance sweep along the Strip's boulevard frontages (the same
  frontage sweep par_arcade_lounges_retro.py uses: one on the S4/north side facing the
  boulevard, one on the S5/south side, then a second north-side spot if the ground takes it).
  Each diner is a 25 m stainless streamliner on its own 38 m asphalt lot: chrome lower band,
  a full glass window band with black mullions, a white roof slab with chrome fascia and a
  neon strip, a stepped red-and-cream awning with a valance over the front, a roof sign with
  the invented name in lit letters, and a tall roadside pylon sign by the entry lane.
- Inside, seen through the glass: four window booths (red bench seats facing each other
  across a white table), a long counter with six red stools, chrome pendants, a glass pie
  case and a back bar with lit bottle shelves and a menu board, ceiling glow strips, and a
  lit jukebox by the door. A second jukebox stands on the patio.
- The parking lot hangout in front: six marked stalls with two-tone 50s classics parked
  nose-in (tailfins, chrome bumpers and spears, ring tyres with hubcaps, lit lamps; every
  third a convertible), wheel stops, entry/exit lane dashes in the front kerb, a patio along
  the diner front with checker tiles, umbrella tables, planters and a second jukebox,
  string lights over the patio and over the lot front, and two shadowless warm point lights
  per diner (interior and patio) plus one over the lot.
- Placement is found at run time: candidate centres swept along each frontage (Strip avenue
  junctions, arena/theater blocks and grid edges kept clear, as in the arcade sweep), each
  checked with ground samples from `clear.ground(x, y)` over the real lot rectangle (corners
  rotated into world space, so yaw-180 sites stand on the ground they actually build on,
  never on water) and `Clearance.is_clear` over the whole lot footprint up to sign height.
  Blocked or ungrounded candidates are skipped and logged (blocking job named where known),
  and the first clear candidate per diner is built and claimed.

Safety: additions only. The only actors destroyed are this job's own prdx_* actors at the
start (idempotent re-run), and only after every reused asset path has loaded and SWARM.md
has read, so a missing asset stops the run before anything is destroyed. Nothing existing
is moved, hidden, re-materialed or deleted; no level or asset is saved; the tower and the
office are never touched (Clearance keeps Ryan's tower protected).

Run in the live editor (PC session only):
    py "Scripts/par_retro_diners.py"
Log: par_retro_diners.txt next to this script.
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

P = "prdx_"
FOLDER = "City/Paradise/RetroDiners"
SWARM_MD = os.path.join(HERE, "..", "Jobs", "SWARM.md")
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"
TYRE_KIT = "/Game/City/Traffic/SM_Traf_Tyre_std"
RIM_KIT = "/Game/City/Traffic/SM_Traf_Rim_std"
WATER_Z = -3750.0

SF = "/Game/City/Storefronts/"
SFM = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
CAR = "/Game/Bay/CarsDetail/"
TR = "/Game/City/Traffic/"
# Existing materials only, first choice first. Every path was checked against
# unreal/Content on this branch (git ls-files, Content is sparse-excluded here).
# A key with no loadable path stops the run before anything is destroyed.
MATS = {
    "glass": [SF + "M_SF_Glass"],
    "black": [SFM + "MI_SF_BlackMetal", SF + "M_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel"],
    "chrome": [TR + "M_Traf_Chrome"],
    "brass": [SF + "M_SF_BrassGold"],
    "bottle": [SF + "M_SF_Bottle"],
    "warmstrip": [SF + "M_SF_WarmStrip"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "wire": [LX + "M_Lifex_Wire"],
    "pave": [LX + "M_Lifex_PaverField"],
    "inlay": [LX + "M_Lifex_PaverBorder"],
    "stone": ["/Game/City/Plazas/M_PLZ_Stone"],
    "darkmetal": ["/Game/City/Plazas/M_PLZ_DarkMetal"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "soil": [LX + "M_Lifex_Soil"],
    "white": ["/Game/City/Plazas/M_PLZ_White"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete"],
    "asphalt": ["/Game/City/RealBuildings/M_RB_PlazaDark"],
    "red": [SF + "M_SF_AwningRed"],
    "cream": [LX + "M_Lifex_UmbCream"],
    "navy": [LX + "M_Lifex_UmbNavy"],
    "sage": [LX + "M_Lifex_UmbSage"],
    "sign_back": ["/Game/City/Signage/M_SGN_Black"],
    "glow_warm": ["/Game/City/Signage/M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "tyre": [TR + "M_Traf_Tyre"],
    "trim": [TR + "M_Traf_Trim"],
    "head": [TR + "M_Traf_Head"],
    "tail": [TR + "M_Traf_Tail"],
    "plate": [TR + "M_Traf_Plate"],
    "leaf": [TR + "M_Traf_LeafMid"],
    "bark": [TR + "M_Traf_Bark"],
    "neon_teal": [SF + "M_SF_NeonCyan"],
    "neon_pink": [SF + "M_SF_NeonPink"],
    "neon_amber": [SF + "M_SF_NeonAmber"],
    "neon_violet": ["/Game/Bay/East/Infill/M_Neix_NeonViolet"],
    "paint_red": [CAR + "M_CarsDetail_Paint_r"],
    "paint_blue": [CAR + "M_CarsDetail_Paint_b"],
    "paint_black": [CAR + "M_CarsDetail_Paint_k"],
    "paint_white": [CAR + "M_CarsDetail_Paint_w"],
    "paint_yellow": [CAR + "M_CarsDetail_Paint_y"],
    "paint_silver": [CAR + "M_CarsDetail_Paint_s"],
}
TEXT_NEON = "/Game/City/Storefronts/M_SF_TextNeon"
TEXT_PLAIN = "/Game/City/Storefronts/M_SF_Text"
KITM = {}

# One diner per frontage pass (name, neon key, neon text colour, umbrella fabric).
DINERS = [
    ("strip_n", "NEON NOVA DINER", "neon_pink", (255, 130, 215), "cream"),
    ("strip_s", "TURBO PALMS DINER", "neon_teal", (140, 240, 255), "navy"),
    ("strip_n2", "ROCKETBELT DINER", "neon_amber", (255, 205, 115), "sage"),
]

LOT_L = 3800.0       # lot length along the frontage, cm
LOT_BACK = -1500.0   # lot back edge, local ly (front is +ly, toward the street)
LOT_FRONT = 1650.0   # lot front edge, local ly
BLDG_W, BLDG_D = 2500.0, 900.0   # diner: 25 m wide, 9 m deep
BLDG_CY = -950.0     # diner centre in local ly (front face at -500, back at -1400)
CLEAR_TOP = 1250.0   # footprint checked from the ground up to the pylon sign top
FLAT_TOL = 150.0     # max ground spread under a lot (the plinth skirt takes the rest)
WATER_TOL = 5.0
JUNCTION_KEEP = 1200.0
MAX_LIGHTS = 9

# Strip avenue bands (city_plan avenues carried south across S4/S5): candidates keep
# JUNCTION_KEEP clear of each in x (the same bands par_arcade_lounges_retro.py sweeps).
AVENUES_X = [(-19330.0, -16330.0), (-31330.0, -28330.0), (-43330.0, -40330.0),
             (-55330.0, -52330.0)]
# Strip sweep ranges in x: arena D blocks and theater B-S5 excluded, avenue junctions and
# the grid edge cut out (the arcade sweep ranges).
STRIP_N_RANGES = [(-12780.0, -8740.0), (-24780.0, -22880.0), (-36780.0, -34880.0)]
STRIP_S_RANGES = [(-12780.0, -8740.0), (-36780.0, -34880.0)]
# Lot centres: Strip north blocks (S4, y -46500..-37500) face the boulevard to the south, so
# the lot front edge sits on the block's south line; south blocks (S5, y -58500..-49500) face
# it to the north. Front edges: -46500 + 1650 and -49500 - 1650.
STRIP_N_Y, STRIP_S_Y = -44850.0, -51150.0

LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0}
M = {}
PREFIX_JOB = {}
_capped = [False]
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. A missing key stops the run before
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
    for path in (SHRUB, CUBE, CYL, SPHERE):
        if unreal.load_asset(path) is None:
            raise RuntimeError(f"missing mesh (should be on main): {path}")
    for key, path in (("tyre", TYRE_KIT), ("rim", RIM_KIT)):
        sm = unreal.load_asset(path) if eal.does_asset_exist(path) else None
        if sm is None:
            log(f"  note: kit mesh {key} missing ({path}): engine cylinder wheel stands in")
            continue
        KITM[key] = sm
    if unreal.load_asset(TEXT_NEON) is None and unreal.load_asset(TEXT_PLAIN) is None:
        raise RuntimeError("no existing sign text material (tried both storefront text materials)")
    log(f"materials: {len(M)} existing assets loaded, none created")


def read_prefix_jobs():
    """Other jobs' label prefixes from SWARM.md's job table, so a blocked spot logs which
    job is in the way. Never fails the run: an empty map just means plainer skip logs."""
    try:
        with open(SWARM_MD, encoding="utf-8") as fh:
            for line in fh:
                parts = [c.strip() for c in line.strip().split("|")]
                if len(parts) < 6 or not parts[1].strip().isdigit():
                    continue
                job_id, prefix = parts[2].strip("`"), parts[4].strip("`")
                if prefix and prefix not in (P, "none"):
                    PREFIX_JOB[prefix] = job_id
        log(f"prefix map: {len(PREFIX_JOB)} other job prefixes read from SWARM.md")
    except Exception as e:  # noqa: BLE001
        log(f"prefix map unread ({e}); skip logs will name blockers without job ids")


def job_of(label):
    """The owning job id for a blocking actor label, if its prefix is in the map."""
    for prefix, job_id in PREFIX_JOB.items():
        if label.startswith(prefix):
            return job_id
    return ""


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mats, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    if sm is None and mesh in (TYRE_KIT, RIM_KIT):
        sm = unreal.load_asset(CYL)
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
    for i, m_ in enumerate(mats):
        if m_ is not None:
            comp.set_material(i, m_)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():
        if _m is not None:
            base = _m.get_base_material() if hasattr(_m, "get_base_material") else None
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


NO_SHADOW = ("neon_", "glass_", "warmstrip_", "bulb_", "wire_", "scr_", "head_", "tail_", "plate_")


class Batch:
    """Queues instances by (part label, mesh, material key or None, shadow); flush makes one ISM
    actor per queue. A None material keeps the mesh's own materials (e.g. the shrub)."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t, shadow):
        if mk is not None and mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk, shadow), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0),
                  shadow and not label.startswith(NO_SHADOW))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None, shadow=True):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0),
                  shadow and not label.startswith(NO_SHADOW))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, shadow=True):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0),
                  shadow and not label.startswith(NO_SHADOW))

    def mesh(self, label, mk, path, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None,
             shadow=True):
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        if min(sx, sy, sz) < 0.01:
            return
        self._put(label, path, mk, xform(x, y, z, yaw, pitch, roll, sx, sy, sz), shadow)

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
        for (label, mesh, mk, shadow), ts in sorted(self.q.items(), key=lambda kv: (kv[0][0], kv[0][1])):
            suffix = f"_{mk}" if mk else ""
            ism_actor(f"{label}{suffix}_{mesh.rsplit('/', 1)[-1]}", mesh, [M[mk]] if mk else [], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


_text_mat = [None]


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
    c.set_editor_property("text_render_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log(f"  text alignment not set for {label}: {e}")
    if _text_mat[0] is None:
        _text_mat[0] = unreal.load_asset(TEXT_NEON) or unreal.load_asset(TEXT_PLAIN)
        if _text_mat[0] is None:
            log("  text materials missing: signs use the default text material")
    if _text_mat[0] is not None:
        c.set_editor_property("text_material", _text_mat[0])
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
            log(f"  light cap reached ({MAX_LIGHTS}): the rest of the diners are emissive only")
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
    a.set_actor_label(P + f"{label}_{SEQ['light']}")
    SEQ["light"] += 1
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx along the frontage, ly across it (front is +ly), z up from oz (lot top)."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll,
                   shadow)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll, shadow)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None, shadow=True):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry, shadow)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll, shadow=False)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0, shadow=True):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw, shadow)

    def mesh(self, label, mk, path, lx, ly, zc, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None,
             shadow=True):
        x, y = self.world(lx, ly)
        self.b.mesh(label, mk, path, x, y, self.oz + zc, self.yaw + yaw, pitch, roll, sx, sy, sz, shadow)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


# ------------------------------------------------------------------ lot
def lot(f, min_under, neon):
    """The diner's own asphalt lot: a skirt from under the lowest traced ground to 2 cm
    under the asphalt top, an asphalt pad inset 60, a paver inlay before the front edge,
    a kerb ring with gaps at the entry/exit lanes on the front, neon toe strips on the
    long faces, marked stalls, wheel stops and entry-lane dashes. The diner plinth and
    the patio sit on the pad top (z 0 in the frame)."""
    depth = LOT_FRONT - LOT_BACK
    cy = (LOT_FRONT + LOT_BACK) / 2.0
    f.box("lot_base", "stone", 0.0, cy, min_under, -2.0, LOT_L, depth)
    f.box("lot_asphalt", "asphalt", 0.0, cy, -2.0, 0.0, LOT_L - 120.0, depth - 120.0)
    f.box("lot_inlay", "inlay", 0.0, LOT_FRONT - 95.0, 0.0, 1.2, LOT_L - 240.0, 40.0, shadow=False)
    # kerb ring flush with the pad top; front kerb leaves gaps at the in/out lanes
    gap = 500.0
    spans = [(-LOT_L / 2.0, -900.0 - gap / 2.0), (-900.0 + gap / 2.0, 900.0 - gap / 2.0),
             (900.0 + gap / 2.0, LOT_L / 2.0)]
    for a, c in spans:
        if c - a > 20.0:
            f.box("lot_kerb", "stone", (a + c) / 2.0, LOT_FRONT - 30.0, -2.0, 0.0, c - a, 60.0)
    f.box("lot_kerb", "stone", 0.0, LOT_BACK + 30.0, -2.0, 0.0, LOT_L, 60.0)
    for ex in (-1.0, 1.0):
        f.box("lot_kerb", "stone", ex * (LOT_L / 2.0 - 30.0), cy, -2.0, 0.0, 60.0, depth)
    for sy in (LOT_FRONT + 1.5, LOT_BACK - 1.5):
        f.box("neon_toe", neon, 0.0, sy, -12.0, -8.0, LOT_L - 240.0, 3.0, shadow=False)
    # stall lines and wheel stops: six nose-in stalls facing the diner (fronts at ly 115)
    for i in range(7):
        f.box("lot_stall_line", "white", -1650.0 + i * 550.0, 350.0, 0.4, 1.2, 6.0, 470.0, shadow=False)
    for i in range(6):
        f.box("lot_wheel_stop", "concrete", -1375.0 + i * 550.0, 145.0, 0.0, 14.0, 170.0, 18.0)
    # aisle centre dashes and the in/out lane dividers to the front kerb gaps
    for i in range(13):
        f.box("lot_aisle_dash", "white", -1560.0 + i * 260.0, 850.0, 0.4, 1.2, 120.0, 8.0, shadow=False)
    for lx in (-900.0, 0.0, 900.0):
        for ly in (1050.0, 1300.0):
            f.box("lot_lane_dash", "white", lx, ly, 0.4, 1.2, 8.0, 120.0, shadow=False)
    bump("lots")
    bump("stalls", 6)


# ------------------------------------------------------------------ diner shell
def shell(f, neon, name, rgb):
    """The streamliner shell: plinth and floor, chrome lower band, white walls, a glass
    window band with black mullions, double doors, a white roof slab with chrome fascia
    and a front neon strip, a stepped striped awning with valance, roof plant, the roof
    sign with the lit name, and set-back ceiling glow strips. Front is +ly."""
    W, D, cy = BLDG_W, BLDG_D, BLDG_CY
    front, back = cy + D / 2.0, cy - D / 2.0      # -500 .. -1400
    f.box("din_plinth", "concrete", 0.0, cy, -1.5, 6.0, W + 40.0, D + 40.0)
    f.box("din_floor", "darkmetal", 0.0, cy, 6.0, 10.0, W - 20.0, D - 20.0, shadow=False)
    # white walls: back and sides; the front is banded (chrome, glass, white head band)
    f.box("wall_back", "white", 0.0, back + 7.0, 10.0, 340.0, W, 14.0)
    for ex in (-1.0, 1.0):
        f.box("wall_side", "white", ex * (W / 2.0 - 7.0), cy, 10.0, 340.0, 14.0, D)
    f.box("wall_front_head", "white", 0.0, front - 7.0, 232.0, 340.0, W, 14.0)
    f.box("wall_front_low", "chrome", 0.0, front - 5.0, 10.0, 122.0, W, 10.0)
    # chrome band wrapping the sides and back at the same height
    f.box("band_back", "chrome", 0.0, back + 2.0, 10.0, 122.0, W, 6.0, shadow=False)
    for ex in (-1.0, 1.0):
        f.box("band_side", "chrome", ex * (W / 2.0 + 2.0), cy, 10.0, 122.0, 6.0, D, shadow=False)
    # glass window band: front and sides, black mullions proud of the glass
    f.box("glass_front", "glass", 0.0, front - 5.0, 122.0, 232.0, W, 6.0, shadow=False)
    for ex in (-1.0, 1.0):
        f.box("glass_side", "glass", ex * (W / 2.0 - 1.0), cy, 122.0, 232.0, 6.0, D - 40.0, shadow=False)
    for i in range(13):
        mx = -W / 2.0 + 50.0 + i * ((W - 100.0) / 12.0)
        f.box("mull_front", "black", mx, front - 1.0, 122.0, 232.0, 8.0, 8.0, shadow=False)
    for i in range(5):
        my = cy - D / 2.0 + 70.0 + i * ((D - 140.0) / 4.0)
        for ex in (-1.0, 1.0):
            f.box("mull_side", "black", ex * (W / 2.0 + 3.0), my, 122.0, 232.0, 8.0, 8.0, shadow=False)
    f.box("sill_front", "steel", 0.0, front - 2.0, 116.0, 124.0, W + 8.0, 14.0, shadow=False)
    f.box("sill_head", "steel", 0.0, front - 2.0, 228.0, 236.0, W + 8.0, 14.0, shadow=False)
    # double glass doors at the centre of the front, proud of the glass line, with a step
    f.box("door_glass", "glass", 0.0, front + 3.0, 10.0, 222.0, 150.0, 6.0, shadow=False)
    f.box("door_frame_t", "black", 0.0, front + 3.0, 222.0, 234.0, 166.0, 10.0, shadow=False)
    for ex in (-1.0, 1.0):
        f.box("door_frame_s", "black", ex * 79.0, front + 3.0, 10.0, 234.0, 8.0, 10.0, shadow=False)
        f.box("door_handle", "chrome", ex * 18.0, front + 7.0, 100.0, 140.0, 4.0, 4.0, shadow=False)
    f.box("door_step", "concrete", 0.0, front + 60.0, -1.5, 6.0, 260.0, 120.0)
    f.text("door_open", "OPEN", 0.0, front + 8.0, 185.0, 18.0, rgb, yaw=90.0)
    f.text("front_diner", "DINER", -950.0, front + 8.0, 286.0, 34.0, rgb, yaw=90.0)
    # roof slab with overhang, chrome fascia on the front face, neon strip proud of it
    f.box("roof_slab", "white", 0.0, cy, 340.0, 364.0, W + 160.0, D + 160.0)
    f.box("roof_fascia", "chrome", 0.0, cy + (D + 160.0) / 2.0 + 3.0, 340.0, 364.0, W + 160.0, 6.0,
          shadow=False)
    f.box("neon_fascia", neon, 0.0, cy + (D + 160.0) / 2.0 + 7.5, 349.0, 352.0, W + 60.0, 3.0,
          shadow=False)
    f.box("neon_headband", neon, 0.0, front + 1.5, 300.0, 304.0, 2200.0, 3.0, shadow=False)
    # stepped striped awning over the front windows: three flat steps falling outward
    # (no pitch, so it reads the same from both yaws), steel arms under it, a valance
    for k, (ly_c, top) in enumerate(((-455.0, 252.0), (-365.0, 244.0), (-275.0, 236.0))):
        for i in range(10):
            mk = "red" if i % 2 == 0 else "cream"
            f.box("awning_step", mk, -1125.0 + i * 250.0, ly_c, top - 4.0, top, 250.0, 92.0,
                  shadow=False)
    for ax in (-1000.0, -350.0, 350.0, 1000.0):
        f.box("awning_arm", "steel", ax, -365.0, 228.0, 232.0, 8.0, 270.0, shadow=False)
    f.box("awning_valance", "red", 0.0, -228.5, 196.0, 236.0, 2500.0, 3.0, shadow=False)
    # roof plant set back from the edges: HVAC box and a vent stack with a cap disc
    f.box("roof_hvac", "darkmetal", -800.0, -1150.0, 364.0, 434.0, 350.0, 180.0)
    f.cyl("roof_vent", "steel", 800.0, -1150.0, 364.0, 430.0, 30.0)
    f.cyl("roof_ventcap", "darkmetal", 800.0, -1150.0, 430.0, 435.0, 38.0)
    # ceiling glow strips under the roof slab, housings against the slab
    for ly_c in (-1150.0, -750.0):
        f.box("ceil_house", "black", 0.0, ly_c, 336.0, 340.0, 1800.0, 14.0, shadow=False)
        f.box("warmstrip_ceil", "warmstrip", 0.0, ly_c, 331.0, 336.0, 1780.0, 10.0, shadow=False)
    # roof sign: posts on the slab, a black board facing the street (+ly) with neon edge
    # strips and the lit name proud of its front face
    for ex in (-600.0, 600.0):
        f.box("sign_post", "black", ex, cy, 364.0, 440.0, 14.0, 14.0)
    f.box("roofsign_board", "sign_back", 0.0, cy, 440.0, 570.0, 1400.0, 14.0)
    f.box("neon_sign_top", neon, 0.0, cy + 8.5, 556.0, 560.0, 1320.0, 3.0, shadow=False)
    f.box("neon_sign_bot", neon, 0.0, cy + 8.5, 446.0, 450.0, 1320.0, 3.0, shadow=False)
    size = min(52.0, 1700.0 / max(1, len(name)))
    f.text("sign_name", name, 0.0, cy + 12.0, 505.0, size, rgb, yaw=90.0)
    bump("diners")
    bump("booths", 4)


# ------------------------------------------------------------------ interior
def booth(f, lx):
    """One window booth: two red benches facing each other across a white table, the
    window bench against the front glass so it reads from the street."""
    ly = -720.0
    f.box("booth_seat_w", "red", lx, ly + 100.0, 10.0, 48.0, 180.0, 45.0)
    f.box("booth_back_w", "red", lx, ly + 128.0, 10.0, 105.0, 180.0, 12.0, shadow=False)
    f.box("booth_seat_i", "red", lx, ly - 100.0, 10.0, 48.0, 180.0, 45.0)
    f.box("booth_back_i", "red", lx, ly - 128.0, 10.0, 105.0, 180.0, 12.0, shadow=False)
    f.box("booth_table", "white", lx, ly, 62.0, 68.0, 130.0, 70.0)
    f.box("booth_table_leg", "steel", lx, ly, 10.0, 62.0, 12.0, 12.0, shadow=False)
    bump("booths tables")


def jukebox(f, lx, ly, neon):
    """One lit jukebox facing +ly: chrome base, red body with an arched top, a warm
    glow panel and a neon tube strip on its front face."""
    f.box("juke_base", "chrome", lx, ly, 0.0, 20.0, 90.0, 65.0)
    f.box("juke_body", "red", lx, ly, 20.0, 105.0, 82.0, 58.0)
    f.ell("juke_arch", "red", lx, ly, 108.0, 41.0, 29.0, 22.0, shadow=False)
    f.box("warmstrip_juke", "warmstrip", lx, ly + 30.5, 45.0, 115.0, 46.0, 3.0, shadow=False)
    f.boxc(f"neon_juke_{neon}", neon, lx, ly + 31.0, 128.0, 60.0, 2.0, 5.0, shadow=False)
    bump("jukeboxes")


def interior(f, neon):
    """Counter with stools and pendants along the back, a back bar with lit shelves, a
    glass pie case, four booths along the front glass and a jukebox by the door."""
    # counter along the back wall, stools on its room side
    f.box("counter_body", "steel", 0.0, -1240.0, 10.0, 100.0, 1600.0, 70.0)
    f.box("counter_top", "white", 0.0, -1240.0, 100.0, 106.0, 1640.0, 92.0)
    for i in range(6):
        sx = -625.0 + i * 250.0
        f.cyl("stool_base", "black", sx, -1125.0, 10.0, 16.0, 15.0)
        f.cyl("stool_seat", "red", sx, -1125.0, 68.0, 76.0, 18.0)
        f.cyl("stool_stem", "black", sx, -1125.0, 16.0, 68.0, 3.0, shadow=False)
    # back bar: warm glow panel, two steel shelves with bottles, a menu board proud of it
    f.box("backbar", "black", 0.0, -1362.0, 10.0, 232.0, 1600.0, 24.0)
    f.box("warmstrip_backbar", "warmstrip", 0.0, -1349.25, 18.0, 224.0, 1500.0, 1.5, shadow=False)
    for sz in (120.0, 180.0):
        f.box("backbar_shelf", "steel", 0.0, -1328.0, sz, sz + 4.0, 1450.0, 40.0, shadow=False)
        for k in range(12):
            h = 22.0 + ((k * 7) % 13)
            f.cyl("bottle_row", "bottle", -660.0 + k * 120.0, -1322.0, sz + 4.0, sz + 4.0 + h, 3.5,
                  shadow=False)
    # menu board on the counter's room face, clear of the shelves behind it
    f.box("menu_board", "cream", 0.0, -1203.0, 40.0, 95.0, 700.0, 2.0, shadow=False)
    f.box("menu_trim", "black", 0.0, -1203.0, 95.0, 99.0, 720.0, 2.0, shadow=False)
    # glass pie case on the counter top, with a cream pie inside it
    f.box("pie_case", "glass", -350.0, -1240.0, 106.0, 138.0, 90.0, 55.0, shadow=False)
    f.box("pie_body", "cream", -350.0, -1240.0, 106.0, 118.0, 70.0, 40.0, shadow=False)
    # chrome pendants over the counter: a stem, a two-tier shade and a warm bulb
    for px in (-500.0, 0.0, 500.0):
        f.cyl("pend_stem", "black", px, -1240.0, 250.0, 336.0, 1.4, shadow=False)
        f.cyl("pend_shade", "chrome", px, -1240.0, 236.0, 246.0, 7.0, shadow=False)
        f.cyl("pend_shade", "chrome", px, -1240.0, 222.0, 236.0, 12.0, shadow=False)
        f.ell("bulb_pend", "bulb", px, -1240.0, 216.0, 4.5, 4.5, 5.5, shadow=False)
    for bx in (-900.0, -300.0, 300.0, 900.0):
        booth(f, bx)
    jukebox(f, 1050.0, -1050.0, neon)
    bump("counters")


# ------------------------------------------------------------------ patio and lot hangout
def planter(f, lx, ly, z0=0.0):
    f.cyl("pl_body", "planter", lx, ly, z0, z0 + 54.0, 38.0)
    f.cyl("pl_lip", "planter", lx, ly, z0 + 54.0, z0 + 60.0, 41.0)
    f.cyl("pl_soil", "soil", lx, ly, z0 + 58.0, z0 + 61.0, 33.0)
    f.mesh("pl_shrub", None, SHRUB, lx, ly, z0 + 61.0, yaw=15.0, s=1.0)
    bump("planters")


def patio_table(f, lx, ly, fabric):
    """A round patio table with an umbrella dome and three stools, facing the lot."""
    f.cyl("pt_base", "black", lx, ly, 0.0, 6.0, 28.0)
    f.cyl("pt_leg", "black", lx, ly, 6.0, 72.0, 4.0)
    f.cyl("pt_top", "white", lx, ly, 72.0, 77.0, 55.0)
    f.cyl("pt_pole", "black", lx, ly, 77.0, 235.0, 2.2)
    f.ell("pt_umbrella", fabric, lx, ly, 238.0, 98.0, 98.0, 20.0, shadow=False)
    f.cyl("pt_finial", "black", lx, ly, 256.0, 268.0, 3.0, shadow=False)
    for dx, dy in ((-95.0, 0.0), (95.0, 0.0), (0.0, 95.0)):
        f.cyl("pt_stool", "cream", lx + dx, ly + dy, 42.0, 48.0, 21.0)
        f.cyl("pt_stool_leg", "black", lx + dx, ly + dy, 0.0, 42.0, 3.0)
    f.cyl("pt_glass", "glass", lx - 18.0, ly + 12.0, 77.0, 85.0, 2.5, shadow=False)
    bump("patio tables")


def string_run(b, f, lx0, lx1, ly, h):
    """One warm bulb run between two points along lx: a sagging stepped wire of short
    boxes with a bulb every 60 cm (no pitch, so it reads the same from both yaws)."""
    pts = []
    n = max(2, int(round((lx1 - lx0) / 60.0)))
    for i in range(n + 1):
        lx = lx0 + (lx1 - lx0) * i / n
        pts.append((lx, ly, h - 18.0 * math.sin(math.pi * i / n)))
    for a, c in zip(pts, pts[1:]):
        mx, my = (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0
        ln = math.hypot(c[0] - a[0], c[1] - a[1])
        wx, wy = f.world(mx, my)
        b.box("wire_run", "wire", wx, wy, f.oz + (a[2] + c[2]) / 2.0, ln, 1.2, 1.2,
              f.yaw + math.degrees(math.atan2(c[1] - a[1], c[0] - a[0])), shadow=False)
    for p in pts[1:-1]:
        wx, wy = f.world(p[0], p[1])
        b.cyl("bulb_holder", "black", wx, wy, f.oz + p[2] - 4.0, f.oz + p[2], 1.0, shadow=False)
        b.ell("bulb_globe", "bulb", wx, wy, f.oz + p[2] - 16.0, 4.0, 4.0, 5.5, shadow=False)
    bump("string bulbs", n - 1)


def string_pole(f, lx, ly, h=430.0):
    f.box("str_base", "black", lx, ly, 0.0, 6.0, 18.0, 18.0)
    f.cyl("str_post", "black", lx, ly, 6.0, h, 3.0)
    f.ell("str_finial", "brass", lx, ly, h + 8.0, 5.0, 5.0, 7.0, shadow=False)
    bump("string poles")


def patio(b, f, neon, fabric):
    """The patio along the diner front: pavers, a checker tile field at the door, umbrella
    tables, an outdoor jukebox, a fire-pit ring with benches at the east end, planters and
    string lights; plus a string-light run over the lot front and the roadside pylon sign."""
    f.box("pat_slab", "pave", 0.0, -310.0, 0.0, 1.0, LOT_L - 160.0, 380.0)
    for i in range(20):
        for j in range(6):
            f.box("pat_tile", "black" if (i + j) % 2 else "white",
                  -570.0 + i * 60.0, -470.0 + j * 60.0, 1.1, 1.8, 59.0, 59.0, shadow=False)
    for tx in (-1100.0, -400.0, 300.0):
        patio_table(f, tx, -300.0, fabric)
    jukebox(f, 850.0, -420.0, neon)
    # fire-pit ring at the east end of the patio: octagon stones, coals, amber glow, benches
    for k in range(8):
        px, py = rel(1500.0, -300.0, k * 45.0, 0.0, 95.0)
        f.box("fp_stone", "stone", px, py, 1.0, 40.0, 30.0, 75.0, yaw=k * 45.0 + 22.5)
    f.cyl("fp_coal", "trim", 1500.0, -300.0, 1.0, 18.0, 78.0)
    f.ell("fp_glow", "bulb", 1500.0, -300.0, 26.0, 55.0, 55.0, 16.0, shadow=False)
    for bx, by, byaw in ((1500.0, -95.0, 0.0), (1500.0, -475.0, 0.0)):
        f.box("fp_bench", "white", bx, by, 44.0, 49.0, 180.0, 45.0)
        for ex in (-1.0, 1.0):
            f.box("fp_bench_leg", "black", bx + ex * 70.0, by, 1.0, 44.0, 8.0, 40.0, shadow=False)
    for px, py in ((-350.0, -180.0), (350.0, -180.0), (-1750.0, -180.0), (1750.0, -180.0)):
        planter(f, px, py)
    # string poles on the patio front corners and over the lot front, runs between them
    for px in (-1750.0, 1750.0):
        string_pole(f, px, -160.0)
    string_run(b, f, -1750.0, 1750.0, -160.0, 428.0)
    for px in (-1750.0, 1750.0):
        string_pole(f, px, 1450.0)
    string_run(b, f, -1750.0, 1750.0, 1450.0, 428.0)
    # small leafy trees at the back corners of the lot
    for tx in (-1650.0, 1650.0):
        f.cyl("tree_trunk", "bark", tx, -1250.0, 0.0, 250.0, 10.0)
        f.ell("tree_crown", "leaf", tx, -1250.0, 340.0, 115.0, 110.0, 90.0)
        f.ell("tree_crown", "leaf", tx - 70.0, -1220.0, 290.0, 75.0, 70.0, 60.0)
        f.ell("tree_crown", "leaf", tx + 60.0, -1280.0, 300.0, 80.0, 75.0, 65.0)
        bump("lot trees")
    # roadside pylon sign by the entry lane (east front corner): pole, board, neon edges,
    # the lit name proud of its street face
    f.box("pylon_foot", "concrete", 1500.0, 1250.0, -2.0, 10.0, 120.0, 120.0)
    f.cyl("pylon_pole", "black", 1500.0, 1250.0, 10.0, 950.0, 11.0)
    f.box("pylon_board", "sign_back", 1500.0, 1250.0, 950.0, 1150.0, 720.0, 16.0)
    f.box("neon_pylon_top", neon, 1500.0, 1259.5, 1136.0, 1140.0, 680.0, 3.0, shadow=False)
    f.box("neon_pylon_bot", neon, 1500.0, 1259.5, 954.0, 958.0, 680.0, 3.0, shadow=False)
    bump("pylon signs")


# ------------------------------------------------------------------ classic cars
PAINTS = ("paint_red", "paint_blue", "paint_black", "paint_white", "paint_yellow", "paint_silver")


def classic_car(b, wx, wy, oz, yaw, paint, paint2, convertible):
    """A 50s classic parked facing yaw: two-tone rounded body, tailfins, chrome bumpers and
    side spears, ring tyres with chrome hubcaps, lit lamps. Built in a car frame facing
    local +x (lx forward, ly left); oz is the lot top under it."""
    cf = Frame(b, wx, wy, oz, yaw)
    pk, pk2 = paint, paint2
    cf.box("car_skirt", "trim", 0.0, 0.0, 28.0, 46.0, 470.0, 170.0)
    cf.box("car_body", pk, 0.0, 0.0, 46.0, 98.0, 420.0, 178.0)
    cf.ell("car_nose", pk, 232.0, 0.0, 72.0, 55.0, 86.0, 28.0)
    cf.ell("car_tail", pk, -228.0, 0.0, 72.0, 50.0, 86.0, 28.0)
    for sy in (-1.0, 1.0):
        cf.box("car_spear", "chrome", 0.0, sy * 90.0, 94.0, 98.0, 420.0, 2.5, shadow=False)
    if convertible:
        cf.box("car_seat", "red", -40.0, 0.0, 60.0, 95.0, 150.0, 140.0)
        cf.box("car_seatback", "red", -110.0, 0.0, 60.0, 120.0, 24.0, 140.0)
        cf.box("car_screen", "glass", 78.0, 0.0, 98.0, 140.0, 4.0, 150.0, pitch=-18.0)
        cf.box("car_boot", pk2, -165.0, 0.0, 98.0, 112.0, 100.0, 150.0)
    else:
        cf.box("car_inner", "trim", -20.0, 0.0, 60.0, 98.0, 190.0, 140.0)
        cf.box("car_glass", "glass", -20.0, 0.0, 98.0, 148.0, 200.0, 150.0, shadow=False)
        cf.box("car_roof", pk2, -20.0, 0.0, 148.0, 157.0, 210.0, 156.0)
        cf.box("car_div_f", "chrome", 78.0, 0.0, 100.0, 146.0, 5.0, 150.0, shadow=False)
        cf.box("car_div_r", "chrome", -118.0, 0.0, 100.0, 146.0, 5.0, 150.0, shadow=False)
    for sy in (-1.0, 1.0):
        cf.box("car_fin", pk, -185.0, sy * 80.0, 98.0, 136.0, 60.0, 12.0)
        cf.box("car_fin_cap", "chrome", -185.0, sy * 80.0, 136.0, 140.0, 62.0, 14.0, shadow=False)
        cf.box("car_fin_light", "tail", -216.0, sy * 80.0, 120.0, 132.0, 4.0, 10.0, shadow=False)
    cf.box("car_bump_f", "chrome", 282.0, 0.0, 40.0, 54.0, 20.0, 194.0)
    cf.box("car_bump_r", "chrome", -282.0, 0.0, 40.0, 54.0, 20.0, 194.0)
    cf.box("car_grille", "trim", 288.0, 0.0, 60.0, 85.0, 6.0, 120.0, shadow=False)
    for gz in (64.0, 72.0, 80.0):
        cf.box("car_grille_bar", "chrome", 289.0, 0.0, gz, gz + 3.0, 8.0, 118.0, shadow=False)
    for sy in (-1.0, 1.0):
        cf.rod("car_head_bezel", "chrome", 287.0, sy * 58.0, 78.0, 4.0, 11.0, pitch=90.0)
        cf.rod("car_head", "head", 289.0, sy * 58.0, 78.0, 6.0, 9.0, pitch=90.0)
        cf.box("car_tail_lamp", "tail", -276.0, sy * 70.0, 80.0, 95.0, 8.0, 16.0, shadow=False)
        cf.rod("car_exhaust", "chrome", -290.0, sy * 40.0, 30.0, 30.0, 3.5, pitch=90.0)
        cf.box("car_mirror", "chrome", 150.0, sy * 95.0, 103.0, 109.0, 10.0, 6.0, shadow=False)
        cf.box("car_handle", "chrome", 40.0, sy * 90.0, 86.0, 89.0, 14.0, 2.5, shadow=False)
    cf.box("car_plate_f", "plate", 293.0, 0.0, 56.0, 67.0, 2.0, 44.0, shadow=False)
    cf.box("car_plate_r", "plate", -293.0, 0.0, 56.0, 67.0, 2.0, 44.0, shadow=False)
    for sx in (-140.0, 140.0):
        for sy in (-80.0, 80.0):
            side = 1.0 if sy > 0 else -1.0
            if "tyre" in KITM:
                cf.mesh("car_tyre", "tyre", TYRE_KIT, sx, sy, 36.0, sx=0.72, sy=0.24, sz=0.72)
                if "rim" in KITM:
                    cf.mesh("car_rim", "chrome", RIM_KIT, sx, sy + side * 3.0, 36.0,
                            yaw=0.0 if side > 0 else 180.0, sx=0.72, sy=0.24, sz=0.72, shadow=False)
            else:
                cf.rod("car_tyre", "tyre", sx, sy, 36.0, 24.0, 36.0, roll=90.0)
                cf.rod("car_hub", "chrome", sx, sy + side * 3.0, 36.0, 28.0, 9.0, roll=90.0)
    bump("classic cars")


def parking(f):
    """Six classics nose-in to the diner: stall centres along lx, car centres at ly 350,
    each car frame turned so its nose points at the diner front (-ly in the lot frame)."""
    for i in range(6):
        paint = PAINTS[i % len(PAINTS)]
        paint2 = PAINTS[(i + 2) % len(PAINTS)]
        if paint2 == paint:
            paint2 = "paint_white"
        cx = -1375.0 + i * 550.0
        wx, wy = f.world(cx, 350.0)
        classic_car(f.b, wx, wy, f.oz, f.yaw - 90.0, paint, paint2, convertible=(i % 3 == 2))
    bump("parked cars", 6)


def pylon_text(f, name, rgb):
    size = min(38.0, 640.0 / max(1, len(name)))
    f.text("pylon_name", name, 1500.0, 1263.0, 1050.0, size, rgb, yaw=90.0)


# ------------------------------------------------------------------ siting
def clear_of_junctions(cx):
    """True when cx keeps JUNCTION_KEEP clear of every Strip avenue band."""
    for ax0, ax1 in AVENUES_X:
        if cx + LOT_L / 2.0 + JUNCTION_KEEP > ax0 and ax1 > cx - LOT_L / 2.0 - JUNCTION_KEEP:
            return False
    return True


def lot_aabb(cx, cy, yaw):
    """World AABB of the lot rectangle, by rotating its four corners."""
    corners = [rel(cx, cy, yaw, lx, ly)
               for lx in (-LOT_L / 2.0, LOT_L / 2.0)
               for ly in (LOT_BACK, LOT_FRONT)]
    xs = [c[0] for c in corners]
    ys = [c[1] for c in corners]
    return min(xs), max(xs), min(ys), max(ys)


def try_site(clear, cx, cy, yaw, what):
    """(ok, reason, info). info is (pz, min_under, claim box) when the site fits and is
    clear. Ground is sampled on a 3x3 grid over the real lot rectangle."""
    x0, x1, y0, y1 = lot_aabb(cx, cy, yaw)
    zs = []
    for lx in (-LOT_L / 2.0, 0.0, LOT_L / 2.0):
        for ly in (LOT_BACK, (LOT_BACK + LOT_FRONT) / 2.0, LOT_FRONT):
            gx, gy = rel(cx, cy, yaw, lx, ly)
            z = clear.ground(gx, gy)
            if z is None:
                return False, f"no ground at ({gx:.0f},{gy:.0f})", None
            if abs(z - WATER_Z) <= WATER_TOL:
                return False, f"water under ({gx:.0f},{gy:.0f})", None
            zs.append(z)
    if max(zs) - min(zs) > FLAT_TOL:
        return False, f"ground varies {max(zs) - min(zs):.0f} cm over limit {FLAT_TOL:.0f}", None
    pz = max(zs) + 8.0
    min_under = min(zs) - 4.0 - pz
    # claim/check box: the lot AABB grown 100 cm, and 150 cm more toward the street front
    fx, fy = -math.sin(math.radians(yaw)), math.cos(math.radians(yaw))   # local +ly in world
    cx0, cx1 = x0 - 100.0, x1 + 100.0
    cy0, cy1 = y0 - 100.0, y1 + 100.0
    if fx > 0.5:
        cx1 += 150.0
    elif fx < -0.5:
        cx0 -= 150.0
    if fy > 0.5:
        cy1 += 150.0
    elif fy < -0.5:
        cy0 -= 150.0
    z_lo = min(zs) - 10.0
    if not clear.is_clear(cx0, cx1, cy0, cy1, z_lo, pz + CLEAR_TOP, margin=100.0, what=what):
        why = clear.blocked_by(cx0, cx1, cy0, cy1, z_lo, pz + CLEAR_TOP, margin=100.0) or "blocked"
        job = job_of(why)
        return False, f"blocked by {why}" + (f" (job {job})" if job else ""), None
    return True, "", (pz, min_under, (cx0, cx1, cy0, cy1, z_lo, pz + CLEAR_TOP))


def build_diner(b, cx, cy, yaw, pz, min_under, name, neon, rgb, fabric):
    """The whole diner on its lot frame (lot top pz)."""
    f = Frame(b, cx, cy, pz, yaw)
    lot(f, min_under, neon)
    shell(f, neon, name, rgb)
    interior(f, neon)
    patio(b, f, neon, fabric)
    parking(f)
    pylon_text(f, name, rgb)
    f.light(f"{name}_in", 0.0, BLDG_CY, 290.0, 220.0, 1500.0)
    f.light(f"{name}_patio", 0.0, -300.0, 330.0, 150.0, 1100.0, rgb=(255, 205, 160))
    f.light(f"{name}_lot", 0.0, 900.0, 400.0, 160.0, 1400.0, rgb=(255, 215, 175))


# ------------------------------------------------------------------ run
def run():
    load_materials()          # before anything is destroyed: a missing material stops the run
    read_prefix_jobs()
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    built = []

    groups = []
    cands = []
    for rx0, rx1 in STRIP_N_RANGES:
        x = rx0
        while x <= rx1 + 1.0:
            if clear_of_junctions(x):
                cands.append((x, STRIP_N_Y, 180.0))
            x += 250.0
    groups.append(("strip_n", cands))
    cands = []
    for rx0, rx1 in STRIP_S_RANGES:
        x = rx0
        while x <= rx1 + 1.0:
            if clear_of_junctions(x):
                cands.append((x, STRIP_S_Y, 0.0))
            x += 250.0
    groups.append(("strip_s", cands))
    groups.append(("strip_n2", groups[0][1]))   # second north-side diner re-sweeps the frontage

    for (key, name, neon, rgb, fabric), (gkey, cands) in zip(DINERS, groups):
        assert key == gkey, f"diner/group order slipped: {key} vs {gkey}"
        log(f"{name} ({key}): {len(cands)} candidates")
        placed = False
        for cx, cy, yaw in cands:
            what = f"diner {name} at ({cx:.0f},{cy:.0f})"
            ok, reason, info = try_site(clear, cx, cy, yaw, what)
            if not ok:
                log(f"  candidate x {cx:.0f}: {reason}")
                continue
            pz, min_under, claim_box = info
            local = Batch()
            snap = dict(COUNT)
            try:
                build_diner(local, cx, cy, yaw, pz, min_under, name, neon, rgb, fabric)
            except Exception as e:  # noqa: BLE001
                COUNT.clear()
                COUNT.update(snap)
                log(f"{name} FAILED at x {cx:.0f}, nothing from it kept: {e}\n"
                    f"{traceback.format_exc()[-1200:]}")
                continue
            clear.claim(*claim_box)
            batch.merge(local)
            built.append((name, cx, cy, pz))
            log(f"built {name} on {key} at ({cx:.0f},{cy:.0f}, lot {pz:.0f})")
            placed = True
            break
        if not placed:
            SKIPPED.append(f"{name} ({key}: nothing fitted)")
            log(f"skip {name}: no candidate fitted on {key}")

    batch.flush()
    log(f"diners built: {len(built)}/3 " + (", ".join(f"{n} ({x:.0f},{y:.0f})" for n, x, y, _ in built)
                                            or "none"))
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())) or "nothing"))
    log("skipped: " + ("; ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")


def write_log():
    with open(LOG_PATH, "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-2000:]}")
try:
    write_log()
except Exception:  # noqa: BLE001
    pass
