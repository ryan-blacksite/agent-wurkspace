"""par_arcade_lounges_retro: Retro arcade lounges (job 958).

SWARM.md job row 958, word for word:
"| 958 | `par_arcade_lounges_retro` | Retro arcade lounges: open-front arcade halls with
cabinets, a bar and street-side seating | `parlx_` | `City/Paradise/ArcadeLounges` |  | open |"

Governing text (SWARM.md, "Passes on 825-917 and paradise layer 11 (918-958, Dec 14)"),
word for word, the part that binds this job: "941-958 are add-only hangouts for every
family: own prefix and folder, `city_clear.Clearance` before every piece, stand on
`clear.ground(x, y)`, skip and log where that finds nothing, invented names, no people,
no real brands, no browns on furniture, never Ryan's tower, clear of every earlier
job's pieces and every boat lane. ... Every merge gate and RULES.md rule holds. No
final pass." The City build-out and Outside cleanup texts govern too: additions only,
real proportions, whites/greys/glass/dark metal, no browns, every spot checked with
city_clear, invented names only. Nothing in the bay is built, so no boat lane is touched.

What it builds (label prefix parlx_, folder City/Paradise/ArcadeLounges; existing
materials, engine shapes and the existing shrub mesh only, instanced one actor per
part, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to four open-front retro arcade halls of one chain design (different invented
  name and neon colour each): two on the Strip's boulevard frontages (one on the
  S4/north side facing the boulevard, one on the S5/south side) and two on the Neon
  District's canal promenades (one per bank, facing the canal), the same frontage
  sweep par_karaoke_lounges.py uses. Each hall is a 26 m wide, 5.6 m deep colonnade:
  dark back and side walls (exterior battens, exterior glass ribbon), an OPEN front
  on six steel posts (no glass door line: you walk straight in between the posts),
  a marquee beam over the front carrying the lit invented name and neon edge strips,
  a roof slab with overhang, steel fascia and set-back roof plant (HVAC box, vent,
  glazed skylight).
- Inside, seen straight through the open front: two facing rows of arcade cabinets
  (21 a row; painted bodies in car-paint red/blue/black/white/yellow/silver, glowing
  screens in four neon colours, marquee header strips, control-panel ledges with
  joystick balls and buttons, coin doors, rear service panels) sharing a standing
  aisle, a "GAMES" neon strip on the back wall, a token machine at the west end with
  a lit TOKENS header, and at the east end a bar (back bar with a warm glow panel,
  two lit bottle shelves, a stone-topped counter with menu panel, steel foot rail,
  tap towers, glasses and an ice bucket, four stools, pendant globes).
- Street-side seating on the hall's own deck: on the deep Strip forecourts, two
  sofa groups (legs, seat and back cushions, throw pillows, stone coffee table with
  bottles and a glass) flanking a clear entry lane; on the tight Neon promenades,
  two high tables with stools. Plus festoon string lights on two posts across the
  front, entry lanterns, corner planters with real shrubs and two warm shadowless
  point lights per hall. The deck sits on a stone skirt from below the lowest traced
  ground, with paver field, kerb ring, neon toe strips and two
  flat stone entry steps down to the swept front ground (no pitched slab, so the
  steps face the right way on both yaw-0 and yaw-180 sites).
- Placement is found at run time: candidate centres swept along each
  frontage/promenade (Strip avenue junctions, arena/theater blocks and grid edges
  cut out; Neon promenade ends kept clear), each checked with ground samples from
  `clear.ground(x, y)` over the real world AABB of the deck (corners rotated into
  world space, so yaw-180 sites check the front they actually build on, never water,
  spread within the district limit) and `Clearance.is_clear` over the whole deck
  footprint including the entry steps, up to sign height. Blocked or ungrounded
  candidates are skipped and logged (blocking job named where known), and the first
  clear candidate per frontage is built and claimed. A frontage with no clear
  stretch is skipped and logged.

Safety: additions only. The only actors destroyed are this job's own parlx_* actors
at the start (idempotent re-run), and only after every reused asset path has loaded
and the promenade data has read, so a missing asset stops the run before anything is
destroyed. Nothing existing is moved, hidden, re-materialed or deleted; no level or
asset is saved. Clearance is created with allow_water=True only to waive the coarse
bay-water plan rectangle (as par_karaoke_lounges.py does on the canal promenades);
real water is still refused by the ground samples and Ryan's tower stays a
Clearance protected area.

Run in the live editor (PC session only):
    py "Scripts/par_arcade_lounges_retro.py"
Log: par_arcade_lounges_retro.txt next to this script.
Model: Muse Ember 1.1 Free
"""

import json
import math
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import district_plan as DP  # noqa: E402

P = "parlx_"
FOLDER = "City/Paradise/ArcadeLounges"
BLOCKS_JSON = os.path.join(HERE, "bayx_east_blocks.json")
SWARM_MD = os.path.join(HERE, "..", "Jobs", "SWARM.md")
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"

SF = "/Game/City/Storefronts/"
SFM = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
CAR = "/Game/Bay/CarsDetail/"
# Existing materials only, first choice first. Every path was checked against
# unreal/Content on this branch. A key with no loadable path stops the run before
# anything is destroyed (RULES.md checklist item 8).
MATS = {
    "glass": [SF + "M_SF_Glass"],
    "black": [SFM + "MI_SF_BlackMetal", SF + "M_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel"],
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
    "fabric_a": [LX + "M_Lifex_UmbCream"],
    "fabric_b": [LX + "M_Lifex_UmbNavy"],
    "fabric_c": [LX + "M_Lifex_UmbSage"],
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

# One hall per frontage at most (name, neon key, sofa fabric). Names are invented
# and collide with no Strip, Neon, hangout or paradise name on main (checked by
# grep over unreal/Scripts on this branch).
LOUNGES = [
    ("strip_n", "TOKEN PALMS", "neon_pink", "fabric_b"),
    ("strip_s", "QUARTERLOUNGE", "neon_amber", "fabric_a"),
    ("neon_s", "PIXEL VERANDA", "neon_teal", "fabric_c"),
    ("neon_n", "JOYSTICK CLUB", "neon_violet", "fabric_a"),
]

BLDG_L, BLDG_D = 2600.0, 560.0    # hall: 26 m along the frontage, 5.6 m deep
FRONT_LY = 300.0                  # front colonnade line (posts), local +ly
DECK_L = 2900.0                   # deck length along the frontage
DECK_BACK = 300.0                 # deck behind the hall back wall centre line
DECK_FRONT_STRIP = 900.0          # deep forecourt on the Strip (sofa groups)
DECK_FRONT_NEON = 530.0           # tight forecourt on the canal promenade (steps stay off the canal edge)
CLEAR_TOP = 620.0                 # footprint checked from the ground up to this height
STRIP_FLAT = 80.0                 # max ground spread under a Strip deck (plinth lots)
NEON_FLAT = 25.0                  # max ground spread under a Neon deck (paved promenade)
WATER_TOL = 5.0
END_INSET = 1550.0                # deck half-length + 100: candidates keep the whole deck on the promenade segment
JUNCTION_KEEP = 2200.0            # candidates keep this clear of the Strip's avenue junctions
MAX_LIGHTS = 12

# Strip avenue bands (city_plan avenues carried south across S4/S5): candidates keep
# JUNCTION_KEEP clear of each in x (the same bands par_karaoke_lounges.py sweeps).
AVENUES_X = [(-19330.0, -16330.0), (-31330.0, -28330.0), (-43330.0, -40330.0),
             (-55330.0, -52330.0)]
# Strip sweep ranges in x: arena D blocks and theater B-S5 excluded, avenue junctions
# (AVENUES_X, JUNCTION_KEEP edge-to-edge from the 2900 cm deck) and the grid edge cut out.
STRIP_N_RANGES = [(-12780.0, -8740.0), (-24780.0, -22880.0), (-36780.0, -34880.0)]
STRIP_S_RANGES = [(-12780.0, -8740.0), (-36780.0, -34880.0)]
STRIP_N_Y, STRIP_S_Y = -45800.0, -50200.0   # hall centres inside the block lines

LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0}
M = {}
PREFIX_JOB = {}    # other jobs' label prefixes -> job id, read from SWARM.md at run time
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
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns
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


NO_SHADOW = ("neon_", "glass_", "warmstrip_", "bulb_", "wire_", "scr_", "cabbutton_")


class Batch:
    """Queues instances by (part label, mesh, material key or None, shadow); flush makes one ISM
    actor per queue. A None material keeps the mesh's own materials (e.g. the shrub). Sizes in cm."""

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

    def mesh(self, label, mk, path, x, y, z, yaw=0.0, s=1.0, sz=None, shadow=True):
        self._put(label, path, mk, xform(x, y, z, yaw, 0.0, 0.0, s, s, s if sz is None else sz), shadow)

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
            # the material key joins the label: one part in several fabrics/paints
            # (stool seats, sofa cushions, cabinet bodies) makes several queues,
            # and every actor label must still be unique under the one prefix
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
            log(f"  light cap reached ({MAX_LIGHTS}): the rest of the lounges are emissive only")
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
    """A local frame: lx along the frontage, ly across it (front is +ly), z up from oz (deck top)."""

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

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0, shadow=True):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw, shadow)

    def mesh(self, label, mk, path, lx, ly, zc, yaw=0.0, s=1.0, shadow=True):
        x, y = self.world(lx, ly)
        self.b.mesh(label, mk, path, x, y, self.oz + zc, self.yaw + yaw, s, shadow=shadow)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)


# ------------------------------------------------------------------ deck
def deck(f, min_under, neon, deck_front, front_rel):
    """The hall's own stone deck: a skirt from under the lowest traced ground (the
    swept ground in front of the entry included) to 1.5 cm under the paver top,
    pavers inset 60, an inlay strip before the open front, a kerb ring flush with
    the pavers at the entry lane, neon toe strips on both long faces, and two
    flat stone entry steps outside the front kerb descending toward the front
    ground. Steps are flat boxes run down into the ground, never pitched, so they
    face correctly on yaw-0 and yaw-180 sites alike."""
    depth = DECK_BACK + deck_front
    cy = (deck_front - DECK_BACK) / 2.0
    f.box("deck_base", "stone", 0.0, cy, min_under, -1.5, DECK_L, depth)
    f.box("deck_pave", "pave", 0.0, cy, -1.5, 0.0, DECK_L - 120.0, depth - 120.0)
    f.box("deck_inlay", "inlay", 0.0, BLDG_D / 2.0 + 70.0, 0.0, 1.2, BLDG_L - 240.0, 44.0, shadow=False)
    edge = cy + depth / 2.0          # = deck_front
    seg_len = (DECK_L - 340.0) / 2.0
    for ex in (-1.0, 1.0):           # front kerb segments either side of the entry
        f.box("deck_kerb", "stone", ex * (170.0 + seg_len / 2.0), edge - 30.0, -1.5, 0.0, seg_len, 60.0)
    f.box("deck_kerb", "stone", 0.0, edge - 30.0, -1.5, 0.0, 340.0, 60.0)   # centre kerb, flush with the pavers
    for ex in (-1.0, 1.0):           # end kerbs
        f.box("deck_kerb", "stone", ex * (DECK_L / 2.0 - 30.0), cy, -1.5, 0.0, 60.0, depth)
    for sy in (-1.0, 1.0):           # neon toe strips proud of both long faces
        f.box("neon_toe", neon, 0.0, cy + sy * (depth / 2.0 + 0.5), -6.0, -4.5,
              DECK_L - 240.0, 3.0, shadow=False)
    # two flat entry steps at the front centre, tops stepping down toward the ground
    f.box("deck_step", "stone", 0.0, edge + 22.5, min_under - 10.0, -2.0, 300.0, 45.0)
    top2 = min(front_rel / 2.0 - 1.0, -3.0)
    f.box("deck_step", "stone", 0.0, edge + 67.5, min_under - 10.0, top2, 300.0, 45.0)
    bump("decks")
    bump("entry steps", 2)


# ------------------------------------------------------------------ shell
def shell(f, neon):
    """Hall shell with an open front: dark back wall (exterior battens, brass skirt),
    side walls with an exterior glass ribbon, a dark interior floor,
    six open-front colonnade posts on base plates, the marquee beam they carry
    (neon strips on its street face), a roof slab with steel fascia, ceiling light
    bars, a neon strip and GAMES lettering on the back wall, and set-back roof plant."""
    back, front = -BLDG_D / 2.0, BLDG_D / 2.0     # -280 .. +280
    # back wall: dark panels on a brass skirt, battens outside (the roof slab caps it)
    f.box("wall_back", "black", 0.0, back + 7.0, 0.0, 390.0, BLDG_L, 14.0)
    f.box("wall_skirt", "brass", 0.0, back + 1.0, 0.0, 26.0, BLDG_L, 16.0)
    for bx in range(-1200, 1201, 300):
        f.box("wall_batten", "darkmetal", float(bx), back - 4.0, 20.0, 360.0, 10.0, 8.0)
    # neon accent strip on the back wall's inner face, over the cabinet row
    f.box("neon_backwall", neon, -400.0, back + 15.5, 300.0, 306.0, 1700.0, 3.0, shadow=False)
    f.text("games_name", "GAMES", -400.0, back + 22.5, 272.0, 36.0, (255, 244, 225), yaw=90.0)
    # side walls with an exterior glass ribbon between steel trims
    for ex in (-1.0, 1.0):
        f.box("wall_side", "black", ex * (BLDG_L / 2.0 - 5.0), 7.0, 0.0, 300.0, 10.0, 546.0)
        f.box("glass_side", "glass", ex * (BLDG_L / 2.0 + 2.0), 0.0, 180.0, 300.0, 4.0, 360.0,
              shadow=False)
        f.box("side_trim", "steel", ex * (BLDG_L / 2.0 + 2.0), 0.0, 300.0, 308.0, 8.0, 380.0)
        f.box("side_trim", "steel", ex * (BLDG_L / 2.0 + 2.0), 0.0, 172.0, 180.0, 8.0, 380.0)
        f.box("wall_side_top", "black", ex * (BLDG_L / 2.0 - 5.0), 7.0, 300.0, 382.0, 10.0, 546.0)
        f.box("wall_sidecope", "brass", ex * (BLDG_L / 2.0 - 5.0), 7.0, 382.0, 390.0, 12.0, 546.0)
    # dark interior floor on the deck pavers, threshold strip at the open front
    f.box("hall_floor", "darkmetal", 0.0, 7.0, 0.0, 6.0, BLDG_L - 20.0, 546.0, shadow=False)
    f.box("front_threshold", "steel", 0.0, front + 12.0, 0.0, 2.0, BLDG_L, 24.0, shadow=False)
    # open-front colonnade: posts on the pave just outside the front line, base and
    # capital plates, carrying the marquee beam (no glass, no doors: fully open)
    for lx in (-1300.0, -867.0, -433.0, 433.0, 867.0, 1300.0):
        f.box("post_base", "black", lx, FRONT_LY, 0.0, 5.0, 24.0, 24.0)
        f.box("front_post", "black", lx, FRONT_LY, 0.0, 300.0, 12.0, 12.0)
        f.box("post_cap", "steel", lx, FRONT_LY, 288.0, 300.0, 20.0, 20.0)
    # marquee beam on the post tops: street face at ly +318, neon strips proud of it
    f.box("marquee_beam", "black", 0.0, FRONT_LY, 300.0, 390.0, BLDG_L + 120.0, 36.0)
    f.box("neon_beam_top", neon, 0.0, 319.5, 378.0, 381.0, BLDG_L + 120.0, 3.0, shadow=False)
    f.box("neon_beam_low", neon, 0.0, 319.5, 306.0, 309.0, BLDG_L + 120.0, 3.0, shadow=False)
    for ex in (-1.0, 1.0):
        f.box("neon_beam_end", neon, ex * (BLDG_L / 2.0 + 58.5), 319.5, 306.0, 381.0, 3.0, 3.0,
              shadow=False)
    # roof slab with overhang on all sides, steel fascia on its front edge face, and
    # a neon strip under the front overhang (on the slab's underside face)
    f.box("roof_slab", "black", 0.0, 20.0, 390.0, 406.0, BLDG_L + 120.0, 720.0)
    f.box("roof_fascia", "steel", 0.0, 381.0, 390.0, 406.0, BLDG_L + 120.0, 6.0)
    f.box("neon_eave", neon, 0.0, 360.0, 386.0, 390.0, BLDG_L + 40.0, 10.0, shadow=False)
    # roof plant, set back from the edges: HVAC box and a vent stack with a cap disc
    f.box("roof_hvac", "darkmetal", -700.0, -120.0, 406.0, 476.0, 400.0, 200.0)
    f.cyl("roof_vent", "steel", 900.0, -100.0, 406.0, 470.0, 35.0)
    f.cyl("roof_ventcap", "darkmetal", 900.0, -100.0, 470.0, 474.0, 44.0)
    # a glazed skylight mid-roof so the slab is not bare from the towers: dark frame
    # on the slab, glass pane seated on its top face
    f.box("roof_skylight", "darkmetal", 300.0, -50.0, 406.0, 428.0, 500.0, 240.0)
    f.box("glass_skylight", "glass", 300.0, -50.0, 428.0, 432.0, 460.0, 200.0, shadow=False)
    # ceiling light bars under the roof slab: black housing against the slab, warm
    # strip hanging 2 cm under it (never a coplanar face with the slab)
    for (lx_c, ly_c, ln) in ((-400.0, -110.0, 1700.0), (0.0, 170.0, 2500.0), (880.0, -120.0, 760.0)):
        f.box("ceil_house", "black", lx_c, ly_c, 388.0, 390.0, ln, 14.0, shadow=False)
        f.box("warmstrip_ceil", "warmstrip", lx_c, ly_c, 384.0, 388.0, ln - 20.0, 10.0, shadow=False)
    bump("shells")
    bump("front posts", 6)


def sign_text(f, name):
    """The hall name in lit letters on the marquee beam's street face, 8.5 cm proud
    of the face (never buried in it, never coplanar with it)."""
    size = min(56.0, 1800.0 / max(1, len(name)))
    f.text("sign_name", name, 0.0, 326.5, 345.0, size, (255, 244, 225), yaw=90.0)
    bump("sign blades")


# ------------------------------------------------------------------ cabinets
PAINTS = ("paint_red", "paint_blue", "paint_black", "paint_white", "paint_yellow", "paint_silver")
SCREENS = ("neon_teal", "neon_pink", "neon_amber", "neon_violet")


def cabinet(f, lx, ly, face, idx):
    """One arcade cabinet at (lx, ly), 68 wide x 72 deep, 164 tall on the hall floor
    top (z 6), facing +ly (face +1) or -ly (face -1): painted body, bezel and glowing
    screen proud of the front face, marquee header with a glow strip, a control-panel
    ledge with a joystick ball and buttons, a coin door low on the face, and a rear
    service panel on the back face (what you see from the front circulation)."""
    body_k = PAINTS[idx % len(PAINTS)]
    scr_k = SCREENS[(idx * 3 + 1) % len(SCREENS)]
    f.box(f"cabbod_{body_k}", body_k, lx, ly, 6.0, 170.0, 68.0, 72.0)
    front = ly + face * 36.0
    f.boxc("cabezel", "black", lx, front + face * 2.0, 132.0, 56.0, 4.0, 62.0, shadow=False)
    f.boxc(f"scr_{scr_k}", scr_k, lx, front + face * 5.0, 128.0, 48.0, 2.0, 50.0, shadow=False)
    inner_k = SCREENS[(idx * 3 + 2) % len(SCREENS)]   # a brighter "game picture" inset on the screen
    f.boxc(f"scrin_{inner_k}", inner_k, lx, front + face * 6.5, 130.0, 34.0, 1.0, 28.0, shadow=False)
    f.boxc("cabheader", "black", lx, front + face * 4.0, 162.0, 60.0, 8.0, 14.0, shadow=False)
    f.boxc(f"scr_{scr_k}", scr_k, lx, front + face * 9.0, 162.0, 52.0, 2.0, 9.0, shadow=False)
    f.boxc("cabpanel", "black", lx, front + face * 14.0, 98.0, 58.0, 28.0, 6.0, shadow=False)
    f.cyl("cabstick", "steel", lx - 14.0, front + face * 20.0, 101.0, 117.0, 1.3, shadow=False)
    f.ell(f"cabball_{body_k}", body_k, lx - 14.0, front + face * 20.0, 120.0, 4.5, 4.5, 4.5, shadow=False)
    for bx in (8.0, 20.0):
        f.cyl(f"cabbutton_{scr_k}", scr_k, lx + bx, front + face * 14.0, 101.0, 104.0, 3.0, shadow=False)
    f.boxc("cabcoin", "darkmetal", lx, front + face * 2.0, 45.0, 26.0, 4.0, 34.0, shadow=False)
    f.boxc("cabcoinslot", "steel", lx, front + face * 5.0, 56.0, 10.0, 2.0, 3.0, shadow=False)
    f.boxc("cabrear", "darkmetal", lx, ly - face * 37.0, 110.0, 48.0, 2.0, 70.0, shadow=False)
    bump("cabinets")


def cabinet_rows(f):
    """Two facing rows sharing a standing aisle: a back row against the back wall
    facing the open front, and an island row facing the back wall. 21 a row, the
    east end of the hall left clear for the bar."""
    idx = 0
    for i in range(21):
        cabinet(f, -1210.0 + i * 78.0, -226.0, +1, idx)
        idx += 1
    for i in range(21):
        cabinet(f, -1210.0 + i * 78.0, 6.0, -1, idx)
        idx += 1
    bump("cabinet rows", 2)


def token_machine(f, neon):
    """Change machine against the west side wall in the front circulation: dark body
    on the hall floor, steel front panel facing east into the hall, a neon header
    strip and TOKENS lettering proud of that face, coin slot and return cup."""
    f.box("token_body", "black", -1245.0, 140.0, 6.0, 196.0, 70.0, 130.0)
    f.box("token_panel", "steel", -1208.5, 140.0, 20.0, 150.0, 3.0, 100.0, shadow=False)
    f.box(f"token_header_{neon}", neon, -1208.0, 140.0, 160.0, 185.0, 4.0, 110.0, shadow=False)
    f.box("token_slot", "darkmetal", -1206.0, 140.0, 120.0, 132.0, 2.0, 10.0, shadow=False)
    f.box("token_cup", "darkmetal", -1206.0, 140.0, 42.0, 58.0, 2.0, 44.0, shadow=False)
    f.text("token_name", "TOKENS", -1200.5, 140.0, 172.0, 22.0, (255, 244, 225), yaw=0.0)
    bump("token machines")


# ------------------------------------------------------------------ bar
def bar(f, neon):
    """The bar at the east end: back bar on the back wall with a warm glow panel and
    two lit bottle shelves, a stone-topped counter facing the open front with a menu
    panel and a steel foot rail on brackets, tap towers, glasses and an ice bucket
    on the top, four stools with low backs, and three pendant globes."""
    cx = 850.0
    back_inner = -BLDG_D / 2.0 + 14.0        # inner face of the back wall, -266
    f.box("bar_backbar", "black", cx, back_inner + 7.0, 6.0, 240.0, 760.0, 14.0)
    f.box("warmstrip_backbar", "warmstrip", cx, back_inner + 14.75, 18.0, 232.0, 720.0, 1.5, shadow=False)
    for i, sz in enumerate((86.0, 166.0)):   # shelves pass the glow panel the way real shelves do
        f.box("bar_shelf", "steel", cx, back_inner + 28.0, sz, sz + 3.0, 700.0, 24.0)
        for k in range(11):
            h = 22.0 + ((i * 5 + k * 3) % 9)
            f.cyl("bottle_row", "bottle", cx - 300.0 + k * 60.0, back_inner + 28.0, sz + 3.0,
                  sz + 3.0 + h, 3.0, shadow=False)
    f.box("neon_bartop", neon, cx, back_inner + 7.0, 240.0, 243.0, 760.0, 16.0, shadow=False)
    # counter: body, stone top overhanging the customer face, menu panel, foot rail
    f.box("bar_counter", "black", cx, -70.0, 6.0, 110.0, 760.0, 60.0)
    f.box("bar_top", "stone", cx, -70.0, 110.0, 114.0, 780.0, 84.0)
    f.box("warmstrip_menu", "warmstrip", cx, -39.25, 40.0, 100.0, 500.0, 1.5, shadow=False)
    f.box("bar_footrail", "steel", cx, -22.0, 26.0, 30.0, 680.0, 4.0, shadow=False)
    for bx in (cx - 300.0, cx, cx + 300.0):
        f.box("bar_railbracket", "steel", bx, -31.0, 26.0, 30.0, 6.0, 18.0, shadow=False)
    # taps on the counter top: tower, spout toward the customer, lever handle
    for tx in (cx - 180.0, cx, cx + 180.0):
        f.cyl("tap_tower", "steel", tx, -92.0, 114.0, 138.0, 2.5, shadow=False)
        f.box("tap_spout", "steel", tx, -82.0, 134.0, 138.0, 4.0, 20.0, shadow=False)
        f.box("tap_lever", "black", tx, -92.0, 138.0, 146.0, 3.0, 3.0, shadow=False)
    for gx, gy in ((cx - 120.0, -55.0), (cx + 40.0, -60.0), (cx + 220.0, -52.0), (cx - 300.0, -58.0)):
        f.cyl("glass_top", "glass", gx, gy, 114.0, 122.0, 2.5, shadow=False)
    # ice bucket with a bottle standing in it, on the counter top
    f.cyl("ice_bucket", "steel", cx - 260.0, -60.0, 114.0, 132.0, 10.0, shadow=False)
    f.cyl("bottle_bucket", "bottle", cx - 260.0, -60.0, 128.0, 152.0, 3.0, shadow=False)
    f.cyl("bottle_neck", "bottle", cx - 260.0, -60.0, 152.0, 164.0, 1.8, shadow=False)
    # stools along the customer face, low backs on the room side
    for i, sx in enumerate((-270.0, -90.0, 90.0, 270.0)):
        f.cyl("stool_base", "darkmetal", cx + sx, 35.0, 6.0, 10.0, 14.0)
        f.cyl("stool_leg", "black", cx + sx, 35.0, 10.0, 72.0, 2.5)
        f.cyl("stool_seat", ("fabric_a", "fabric_b", "fabric_c")[i % 3], cx + sx, 35.0, 72.0, 78.0, 19.0)
        f.box("stool_back", ("fabric_a", "fabric_b", "fabric_c")[i % 3], cx + sx, 53.0, 78.0, 106.0,
              36.0, 5.0, shadow=False)
    # pendant globes over the counter, rods up to the roof slab underside
    for px in (cx - 200.0, cx, cx + 200.0):
        f.cyl("pendant_rod", "black", px, -70.0, 268.0, 390.0, 1.5, shadow=False)
        f.ell("bulb_pendant", "bulb", px, -70.0, 258.0, 7.0, 7.0, 9.0, shadow=False)
    bump("bars")
    bump("bar stools", 4)


# ------------------------------------------------------------------ forecourt
def sofa_group(f, cx, fabric):
    """One outdoor sofa group on a deep Strip forecourt, facing the street (+ly):
    legged seat base, backrest, arms, seat cushions and throw pillows, with a
    stone coffee table in front carrying bottles and a glass."""
    alt = "fabric_a" if fabric != "fabric_a" else "fabric_b"
    for lx, ly in ((cx - 92.0, 490.0), (cx + 92.0, 490.0), (cx - 92.0, 550.0), (cx + 92.0, 550.0)):
        f.cyl("sofa_leg", "black", lx, ly, 0.0, 18.0, 3.0)
    f.box("sofa_base", fabric, cx, 520.0, 18.0, 48.0, 210.0, 85.0)
    f.box("sofa_back", fabric, cx, 482.0, 48.0, 105.0, 210.0, 30.0)
    for ex in (-1.0, 1.0):
        f.box("sofa_arm", fabric, cx + ex * 93.0, 520.0, 48.0, 78.0, 24.0, 85.0)
    for ex in (-1.0, 1.0):
        f.box("sofa_cushion", alt, cx + ex * 45.0, 508.0, 48.0, 82.0, 78.0, 22.0, shadow=False)
        f.box("sofa_pillow", "fabric_c" if fabric != "fabric_c" else "fabric_b", cx + ex * 45.0, 505.0,
              82.0, 108.0, 36.0, 14.0, shadow=False)
    f.box("sofa_tabletop", "stone", cx, 640.0, 40.0, 45.0, 150.0, 55.0)
    f.box("sofa_tableleg", "steel", cx, 640.0, 4.0, 40.0, 12.0, 12.0)
    f.box("sofa_tablebase", "steel", cx, 640.0, 0.0, 4.0, 90.0, 35.0)
    for bx in (-35.0, 30.0):
        f.cyl("bottle_table", "bottle", cx + bx, 640.0, 45.0, 68.0, 3.0, shadow=False)
        f.cyl("bottle_table_neck", "bottle", cx + bx, 640.0, 68.0, 78.0, 1.5, shadow=False)
    f.cyl("glass_table", "glass", cx, 625.0, 45.0, 53.0, 2.5, shadow=False)
    bump("sofa groups")


def high_table(f, cx, fabric):
    """One high table with two stools on a tight Neon forecourt, stools along lx so
    the walk from the promenade to the open front passes in front of and behind it."""
    f.cyl("hightable_base", "darkmetal", cx, 460.0, 0.0, 8.0, 24.0)
    f.cyl("hightable_leg", "black", cx, 460.0, 8.0, 76.0, 6.0)
    f.cyl("hightable_top", "stone", cx, 460.0, 76.0, 80.0, 38.0)
    for gx, gy in ((cx - 14.0, 448.0), (cx + 16.0, 474.0)):
        f.cyl("glass_hightable", "glass", gx, gy, 80.0, 88.0, 2.5, shadow=False)
    for sx in (-62.0, 62.0):
        f.cyl("stool_base", "darkmetal", cx + sx, 460.0, 0.0, 4.0, 14.0)
        f.cyl("stool_leg", "black", cx + sx, 460.0, 4.0, 70.0, 2.5)
        f.cyl("stool_seat", fabric, cx + sx, 460.0, 70.0, 75.0, 19.0)
    bump("high tables")


def forecourt_seating(f, deck_front, fabric):
    """Street-side seating on the deck forecourt, flanking a clear entry lane at
    the centre: sofa groups where the forecourt is deep (Strip), high tables where
    it is tight (Neon promenades)."""
    if deck_front >= 800.0:
        sofa_group(f, -820.0, fabric)
        sofa_group(f, 820.0, fabric)
    else:
        high_table(f, -780.0, fabric)
        high_table(f, 780.0, fabric)


def string_run(b, f, oz, lx0, lx1, ly, h):
    """One warm bulb run between two posts: a sagging stepped wire of short boxes
    (no pitch, so it reads the same from both yaws) with a bulb every 60 cm."""
    pts = []
    n = max(2, int(round((lx1 - lx0) / 60.0)))
    for i in range(n + 1):
        lx = lx0 + (lx1 - lx0) * i / n
        pts.append((lx, ly, h - 18.0 * math.sin(math.pi * i / n)))
    for a, c in zip(pts, pts[1:]):
        mx, my = (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0
        ln = math.hypot(c[0] - a[0], c[1] - a[1])
        wx, wy = f.world(mx, my)
        b.box("wire_run", "wire", wx, wy, oz + (a[2] + c[2]) / 2.0, ln, 1.2, 1.2,
              f.yaw + math.degrees(math.atan2(c[1] - a[1], c[0] - a[0])), shadow=False)
    for p in pts[1:-1]:
        wx, wy = f.world(p[0], p[1])
        b.cyl("bulb_holder", "black", wx, wy, oz + p[2] - 4.0, oz + p[2], 1.0, shadow=False)
        b.ell("bulb_globe", "bulb", wx, wy, oz + p[2] - 16.0, 4.0, 4.0, 5.5, shadow=False)
    bump("string bulbs", n - 1)


def forecourt(b, f, oz, deck_front):
    """Two light posts with a string run across the front, lantern posts flanking
    the entry lane, and planters with shrubs on the deck corners."""
    for ex in (-1.0, 1.0):
        px = ex * (DECK_L / 2.0 - 200.0)
        f.box("light_base", "black", px, deck_front - 80.0, 0.0, 6.0, 18.0, 18.0)
        f.cyl("light_post", "black", px, deck_front - 80.0, 6.0, 320.0, 3.0)
        f.ell("bulb_post_head", "bulb", px, deck_front - 80.0, 328.0, 6.0, 6.0, 7.0, shadow=False)
    string_run(b, f, oz, -DECK_L / 2.0 + 200.0, DECK_L / 2.0 - 200.0, deck_front - 80.0, 318.0)
    lantern_ly = min(BLDG_D / 2.0 + 130.0, deck_front - 90.0)
    for sx in (-1.0, 1.0):
        f.box("entry_base", "black", sx * 260.0, lantern_ly, 0.0, 6.0, 16.0, 16.0)
        f.cyl("entry_pole", "black", sx * 260.0, lantern_ly, 6.0, 170.0, 3.0)
        f.cyl("bulb_entry_head", "bulb", sx * 260.0, lantern_ly, 170.0, 184.0, 7.0, shadow=False)
        f.cyl("entry_cap", "black", sx * 260.0, lantern_ly, 184.0, 190.0, 9.0)
    for px, py in ((-DECK_L / 2.0 + 90.0, deck_front - 90.0),
                   (DECK_L / 2.0 - 90.0, deck_front - 90.0),
                   (-DECK_L / 2.0 + 90.0, -DECK_BACK + 90.0),
                   (DECK_L / 2.0 - 90.0, -DECK_BACK + 90.0)):
        f.cyl("planter_body", "planter", px, py, 0.0, 54.0, 30.0)
        f.cyl("planter_lip", "planter", px, py, 54.0, 60.0, 33.0)
        f.cyl("planter_soil", "soil", px, py, 60.0, 62.0, 26.0)
        f.mesh("planter_shrub", None, SHRUB, px, py, 62.0, yaw=15.0, s=1.0)
    bump("planters", 4)
    bump("forecourt lights")


# ------------------------------------------------------------------ siting
def read_promenades():
    """The canal promenades from job 42's json: (x0, x1, band centre y)."""
    with open(BLOCKS_JSON, encoding="utf-8") as fh:
        data = json.load(fh)
    walks = [w for w in data.get("walks", []) if w.get("kind") == "canal_promenade"]
    if len(walks) < 4:
        raise RuntimeError(f"bayx_east_blocks.json has {len(walks)} canal promenades, need 4")
    out = []
    for w in walks:
        x0, x1, y0, y1 = (float(v) for v in w["rect"])
        band = 1690.0 if (y0 + y1) / 2.0 > 0 else -1690.0
        out.append((x0, x1, band))
    log(f"promenades: {len(out)} canal promenades read from bayx_east_blocks.json")
    return out


def clear_of_junctions(cx):
    """True when cx keeps JUNCTION_KEEP clear of every Strip avenue band."""
    for ax0, ax1 in AVENUES_X:
        if cx + DECK_L / 2.0 + JUNCTION_KEEP > ax0 and ax1 > cx - DECK_L / 2.0 - JUNCTION_KEEP:
            return False
    return True


def deck_aabb(cx, cy, yaw, deck_front):
    """World AABB of the deck rectangle (local lx -DECK_L/2..DECK_L/2, ly
    -DECK_BACK..deck_front) plus the entry-step strip (to deck_front+90), by
    rotating the four corners: yaw-180 sites check the ground they really build
    on, on the front side, not its mirror image behind the hall."""
    corners = [rel(cx, cy, yaw, lx, ly)
               for lx in (-DECK_L / 2.0, DECK_L / 2.0)
               for ly in (-DECK_BACK, deck_front + 90.0)]
    xs = [c[0] for c in corners]
    ys = [c[1] for c in corners]
    return min(xs), max(xs), min(ys), max(ys)


def try_site(clear, cx, cy, yaw, deck_front, flat_tol, what):
    """(ok, reason, info). info is (pz, min_under, front_rel, claim box) when the
    site fits and is clear. Ground is sampled on a 3x3 grid over the real deck
    rectangle (steps excluded) plus the entry-step centre in front of the deck,
    whose height the steps are built down to."""
    x0, x1, y0, y1 = deck_aabb(cx, cy, yaw, deck_front)
    # deck-only rectangle for the ground grid (steps strip excluded from the spread)
    dc = [rel(cx, cy, yaw, lx, ly)
          for lx in (-DECK_L / 2.0, DECK_L / 2.0)
          for ly in (-DECK_BACK, deck_front)]
    dx0, dx1 = min(c[0] for c in dc), max(c[0] for c in dc)
    dy0, dy1 = min(c[1] for c in dc), max(c[1] for c in dc)
    zs = []
    for gx in (dx0, cx, dx1):
        for gy in (dy0, (dy0 + dy1) / 2.0, dy1):
            z = clear.ground(gx, gy)
            if z is None:
                return False, f"no ground at ({gx:.0f},{gy:.0f})", None
            if abs(z - DP.WATER_Z) <= WATER_TOL:
                return False, f"water under ({gx:.0f},{gy:.0f})", None
            zs.append(z)
    if max(zs) - min(zs) > flat_tol:
        return False, f"ground varies {max(zs) - min(zs):.0f} cm over limit {flat_tol:.0f}", None
    sx, sy = rel(cx, cy, yaw, 0.0, deck_front + 45.0)
    front_gz = clear.ground(sx, sy)
    if front_gz is None:
        return False, f"no ground at the entry steps ({sx:.0f},{sy:.0f})", None
    if abs(front_gz - DP.WATER_Z) <= WATER_TOL:
        return False, f"water under the entry steps ({sx:.0f},{sy:.0f})", None
    pz = max(zs) + 8.0
    # the skirt and steps run down to below the lowest traced ground, steps included
    min_under = min(min(zs), front_gz) - 4.0 - pz
    front_rel = front_gz - pz
    # claim/check box: deck+steps AABB grown 60 cm, and 150 cm toward the front
    fx, fy = -math.sin(math.radians(yaw)), math.cos(math.radians(yaw))   # local +ly in world
    fx, fy = round(fx), round(fy)                                        # yaws here are 0/180
    cx0, cx1 = x0 - 60.0, x1 + 60.0
    cy0, cy1 = y0 - 60.0, y1 + 60.0
    if fx > 0:
        cx1 += 150.0
    elif fx < 0:
        cx0 -= 150.0
    if fy > 0:
        cy1 += 150.0
    elif fy < 0:
        cy0 -= 150.0
    z_lo = min(min(zs), front_gz) - 10.0
    if not clear.is_clear(cx0, cx1, cy0, cy1, z_lo, pz + CLEAR_TOP, margin=100.0, what=what):
        why = clear.blocked_by(cx0, cx1, cy0, cy1, z_lo, pz + CLEAR_TOP, margin=100.0) or "blocked"
        job = job_of(why)
        return False, f"blocked by {why}" + (f" (job {job})" if job else ""), None
    return True, "", (pz, min_under, front_rel, (cx0, cx1, cy0, cy1, z_lo, pz + CLEAR_TOP))


def build_lounge(b, cx, cy, yaw, pz, min_under, front_rel, name, neon, fabric, deck_front):
    """The whole hall on its deck frame (deck top pz)."""
    f = Frame(b, cx, cy, pz, yaw)
    deck(f, min_under, neon, deck_front, front_rel)
    shell(f, neon)
    sign_text(f, name)
    cabinet_rows(f)
    token_machine(f, neon)
    bar(f, neon)
    forecourt_seating(f, deck_front, fabric)
    forecourt(b, f, pz, deck_front)
    f.light(f"{name}_in", 0.0, -40.0, 330.0, 180.0, 1400.0)
    f.light(f"{name}_court", 0.0, min(BLDG_D / 2.0 + 300.0, deck_front - 80.0), 260.0,
            120.0, 1000.0, rgb=(255, 190, 170))


# ------------------------------------------------------------------ run
def run():
    load_materials()          # before anything is destroyed: a missing material stops the run
    read_prefix_jobs()
    proms = read_promenades()  # before the destroy too: unreadable data stops the run clean
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    batch = Batch()
    built = []

    south_proms = sorted([w for w in proms if w[2] < 0], key=lambda w: w[0])
    north_proms = sorted([w for w in proms if w[2] > 0], key=lambda w: w[0])

    groups = []
    # Strip north frontage (S4 blocks face the boulevard): sweep A, B, C blocks.
    cands = []
    for rx0, rx1 in STRIP_N_RANGES:
        x = rx0
        while x <= rx1 + 1.0:
            if clear_of_junctions(x):
                cands.append((x, STRIP_N_Y, 180.0, DECK_FRONT_STRIP, STRIP_FLAT))
            x += 300.0
    groups.append(("strip_n", cands))
    # Strip south frontage (S5 blocks face the boulevard).
    cands = []
    for rx0, rx1 in STRIP_S_RANGES:
        x = rx0
        while x <= rx1 + 1.0:
            if clear_of_junctions(x):
                cands.append((x, STRIP_S_Y, 0.0, DECK_FRONT_STRIP, STRIP_FLAT))
            x += 300.0
    groups.append(("strip_s", cands))
    # Neon south bank promenades (face the canal): sweep west to east.
    cands = []
    for x0, x1, band in south_proms:
        x = x0 + END_INSET
        while x <= x1 - END_INSET + 1.0:
            cands.append((x, band, 0.0, DECK_FRONT_NEON, NEON_FLAT))
            x += 300.0
    groups.append(("neon_s", cands))
    # Neon north bank promenades (face the canal): sweep west to east.
    cands = []
    for x0, x1, band in north_proms:
        x = x0 + END_INSET
        while x <= x1 - END_INSET + 1.0:
            cands.append((x, band, 180.0, DECK_FRONT_NEON, NEON_FLAT))
            x += 300.0
    groups.append(("neon_n", cands))

    for (key, name, neon, fabric), (gkey, cands) in zip(LOUNGES, groups):
        assert key == gkey, f"lounge/group order slipped: {key} vs {gkey}"
        log(f"{name} ({key}): {len(cands)} candidates")
        placed = False
        for cx, cy, yaw, deck_front, flat_tol in cands:
            what = f"lounge {name} at ({cx:.0f},{cy:.0f})"
            ok, reason, info = try_site(clear, cx, cy, yaw, deck_front, flat_tol, what)
            if not ok:
                log(f"  candidate x {cx:.0f}: {reason}")
                continue
            pz, min_under, front_rel, claim_box = info
            local = Batch()
            snap = dict(COUNT)
            try:
                build_lounge(local, cx, cy, yaw, pz, min_under, front_rel,
                             name, neon, fabric, deck_front)
            except Exception as e:  # noqa: BLE001
                COUNT.clear()
                COUNT.update(snap)
                log(f"{name} FAILED at x {cx:.0f}, nothing from it kept: {e}\n"
                    f"{traceback.format_exc()[-1200:]}")
                continue
            clear.claim(*claim_box)
            batch.merge(local)
            built.append((name, cx, cy, pz))
            log(f"built {name} on {key} at ({cx:.0f},{cy:.0f}, deck {pz:.0f})")
            placed = True
            break
        if not placed:
            SKIPPED.append(f"{name} ({key}: nothing fitted)")
            log(f"skip {name}: no candidate fitted on {key}")

    batch.flush()
    log(f"lounges built: {len(built)}/4 " + (", ".join(f"{n} ({x:.0f},{y:.0f})" for n, x, y, _ in built)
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
