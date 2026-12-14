"""par_rooftop_basketball: rooftop basketball courts with bleachers, a juice bar and skyline views (job 1120).

SWARM.md job row 1120, word for word:
"| 1120 | `par_rooftop_basketball` | Rooftop courts: basketball courts on rooftops with bleachers, a juice bar
and skyline views | `prb2x_` | `City/Paradise/RooftopCourts` |  | open |"

Governing text: the City build-out rules in RULES.md, plus Ryan's utopia rule (Dec 13): new hangout
places only, never tear out or move anything built. Additions only, own prefix and folder,
`city_clear.Clearance` before every piece, stand on the traced roof slab, skip and log where that
finds nothing usable. Invented names, no people, no real brands, no browns on furniture. Never
Ryan's tower, clear of every earlier job's pieces, keep out of the three empty downtown lots and
the River Walk keep-out. One site per roof plane, sites at least 150 m apart.

What it builds (label prefix prb2x_, folder City/Paradise/RooftopCourts; existing materials and
engine shapes only, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to 3 rooftop clubs on podium / tower roofs found the way par_rooftop_tennis.py and
  city_rooftops.py find roofs: a downward trace past HLOD stand-ins and hidden actors that lands
  on a bare roof or slab surface of a downtown podium building (hqk_/bldk_/entx_/shopx_) or a
  ring 2 / ring 3 district building, at least 12 m over the street, flat around it. The first
  club is a full court on the largest fitting roof; the next two are half courts. Each deck is
  validated centre-out: a dense trace grid over the whole deck plus a 2 m ring outside it must
  land on the same building's roof surface at the one height; `city_clear` must be clear over the
  footprint with a 4 m margin; no hangout / amenity / night / paradise / rooftop-job piece may
  sit within 4 m of it.
- A full-court club: one regulation court (28 x 15 m painted boundary, navy play paint, green
  surround, full white lines: centre line and circle, both keys with free-throw circles,
  three-point arcs and restricted arcs), a portable hoop at each end (padded base, support post
  and arm, glass-white backboard with target square, a segmented rim, a two-tier net and a shot
  clock), three-tier shaded bleachers along the north side, a juice bar along the south side
  (stone counter with brass rail, back bar with lit juice bottles and glasses, blenders, stools,
  fruit crates of oranges, a pergola with festoon lights and menu board), cafe tables with
  parasols, loose sofas on the east perch facing the bay skyline, team benches, a water station,
  a ball cart and a ball rack, four floodlight masts, lanterns, planters, festoon strings and a
  glass balustrade round the deck edge with a lit gate on the east run.
- A half-court club: the same treatment at half size (one hoop, centre-circle arc at the far
  line), bleachers along the north side, the juice bar across the east end facing the court,
  cafe tables and a fire bowl flanking it, a skyline bench on the east rail, and the same
  furniture, planting and lighting on its own paver deck.
- Every club sits on a pale paver deck with a dark border on a dark sub-slab laid over the roof
  slab (nothing cut into the building). Point lights cast no shadows and are capped (16 for the
  whole job); the rest of the night glow is emissive. No people, no brands.

Run in the live editor (PC session only):
    py "Scripts/par_rooftop_basketball.py"
Log: par_rooftop_basketball.txt next to this script. Safe to re-run: it destroys every prb2x_
actor first (after every reused asset path has been loaded, so a missing asset stops the run
before anything is destroyed) and then rebuilds the same clubs.
"""

import math
import os
import random
import re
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

P = "prb2x_"
FOLDER = "City/Paradise/RooftopCourts"

# Existing materials and meshes only, first choice first. Every path checked under
# unreal/Content/ on main (same list par_rooftop_tennis.py loads); load_materials() stops the run
# before anything is destroyed when a key has nothing loadable (RULES.md checklist item 8).
MATS = {
    "pave": ["/Game/Bay/ParkDetail/MI_ParkX_Pave"],
    "hard_play": ["/Game/City/Storefronts/M_SF_PlasterNavy"],
    "hard_outer": ["/Game/City/StreetLife/M_Lifex_UmbSage"],
    "accent": ["/Game/City/StreetLife/M_Lifex_AwningTeal"],
    "line": ["/Game/City/Signage/M_SGN_ReflWhite"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete"],
    "white": ["/Game/City/Plazas/M_PLZ_White"],
    "stonedark": ["/Game/City/Plazas/M_PLZ_StoneDark"],
    "stone": ["/Game/City/Plazas/M_PLZ_Stone"],
    "stonewhite": ["/Game/Bay/MI_Bay_StoneWhite"],
    "black": ["/Game/City/StreetLife/M_Lifex_Black"],
    "darkmetal": ["/Game/City/Plazas/M_PLZ_DarkMetal"],
    "steel": ["/Game/City/StreetLife/M_Lifex_BrushedSteel"],
    "brass": ["/Game/City/Storefronts/M_SF_BrassGold"],
    "glass": ["/Game/City/Storefronts/M_SF_Glass"],
    "bottle": ["/Game/City/Storefronts/M_SF_Bottle"],
    "bulb_warm": ["/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "bulb_amber": ["/Game/City/StreetLife/M_Lifex_BulbAmber"],
    "glow_warm": ["/Game/City/Signage/M_SGN_GlowWarm"],
    "glow_white": ["/Game/City/Signage/M_SGN_GlowWhite"],
    "wire": ["/Game/City/StreetLife/M_Lifex_Wire"],
    "fabric_cream": ["/Game/City/StreetLife/M_Lifex_UmbCream"],
    "fabric_navy": ["/Game/City/StreetLife/M_Lifex_UmbNavy"],
    "fabric_sage": ["/Game/City/StreetLife/M_Lifex_UmbSage"],
    "fabric_teal": ["/Game/City/StreetLife/M_Lifex_AwningTeal"],
    "planter": ["/Game/City/StreetLife/M_Lifex_PlanterStone"],
    "soil": ["/Game/City/StreetLife/M_Lifex_Soil"],
    "bloom": ["/Game/Bay/ParkDetail/M_ParkX_Bloom"],
    "flower_white": ["/Game/City/StreetLife/M_Lifex_FlowerWhite"],
    "flower_red": ["/Game/City/StreetLife/M_Lifex_FlowerRed"],
    "flower_gold": ["/Game/City/StreetLife/M_Lifex_FlowerGold"],
    "ball": ["/Game/City/StreetLife/M_Lifex_FruitYellow"],
    "neon_cyan": ["/Game/City/Storefronts/M_SF_NeonCyan"],
}
MESHES = {
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

CLUB_NAMES = ["CLOUD NINE COURTS", "SKYLINE HOOPS CLUB", "AERIE ROOFTOP COURT"]
BAR_NAMES = ["SKY PRESS JUICE", "THE ORANGE HOUR", "PRESS & POUR JUICE"]
ACCENTS = ["fabric_teal", "fabric_navy", "fabric_sage"]

# Downtown buildings with podium / tower roofs (their builders batch the bare roof
# slab under a "rooftop"/"slabtop" key) plus every ring 2 / ring 3 district.
ROOF_PREFIXES = ("hqk_", "bldk_", "entx_", "shopx_",
                 "otwx_", "sptx_", "gdnx_", "tchx_", "hilx_", "wlnx_",
                 "lakx_", "cmpx_", "estx_", "fshx_", "mktx_", "musx_",
                 "cinx_", "rsrx_")
ROOF_WORD = re.compile(r"roof|slab|podium", re.IGNORECASE)
# Surfaces that are already a finished top (a dressed roof, a deck, furniture),
# never a bare roof slab to build on.
ROOF_EXCLUDE = ("terrace", "deck", "bar", "pool", "lounge", "cinema", "cabana",
                "pergola", "lawn", "green", "plant", "glass", "rib", "edge",
                "parapet", "planter", "shrub", "light", "sign", "vent", "pipe",
                "rail", "canopy", "screen", "stage", "cafe", "halltop", "court",
                "turf", "fence", "net", "chair", "sofa", "table", "tent")
# Prefixes of jobs that dress roofs or hangouts: a club never lands within 4 m of
# one of their pieces, so it never shares a roof another job already dressed.
DRESSED_PREFIXES = (
    "hrtx_", "hbzx_", "hrwx_", "hstx_", "hnex_", "hmrx_", "hbcx_", "hupx_",
    "hartx_", "hnwx_", "hnbx_", "hotx_", "hspx_", "hgdx_", "htpx_", "hhlx_",
    "hwlx_", "hlkx_", "hcpx_", "hesx_", "hfsx_", "hmkx_", "hmux_", "hcnx_",
    "hrsx_", "hr3rx_",
    "amrx_", "amnwx_", "amnbx_", "amgdx_", "amhlx_", "amesx_", "amlkx_",
    "amupx_", "amdtx_", "amwpx_", "amcpx_", "amfsx_", "ammkx_", "ammux_",
    "amcix_", "amrsx_", "amolx_", "amtpx_", "amspx_",
    "pskx_", "ptrx_", "pisx_", "pbgx_", "phlx_", "pftx_", "pgax_", "pzlx_",
    "pskbx_", "pbdx_", "pcwx_", "pcbx_", "pmgx_", "pnmx_", "prgx_", "prkx_",
    "pinfx_", "pdjx_", "prhtx_", "prtx_", "ptcx_",
    "prtnx_", "prbqx_", "prblx_", "prcpx_", "prcx_", "prdfx_", "prghx_",
    "prhdx_", "prkdx_", "prlwx_", "prmgx_", "prmex_", "pprcx_", "prtkx_",
    "prwbx_", "pyogx_", "prgsx2_",
    "nl332x_", "nl333x_", "nl334x_", "nl335x_", "nl336x_", "nl337x_",
    "nl338x_", "nr3lx_", "rtopx_",
)
DressedBox = None  # filled in run(): [(box, label)] for those prefixes

STEP = 1000.0            # scan lattice (10 m)
ROOF_MIN = 1200.0        # a roof must be at least this far above street datum G (12 m: podiums count)
FLAT_TOL = 60.0          # neighbours / support samples count as the same roof within this (cm)
FLAT_R = 320.0           # neighbour sampling radius for the flat test
FLAT_NEED = 6            # of the 8 neighbours
MARGIN = 400.0           # keep 4 m clear of rooftop plant, parapets, cores and hatches
CHECK_H = 1100.0         # clearance height over the deck (floodlight heads top at deck + ~910)
MAX_CLUBS = 3            # one full court, then half courts, three clubs in all
MAX_LIGHTS = 16
MIN_SEP = 15000.0        # clubs at least 150 m apart
SEED = 112031

FULL_DECK = (3800.0, 3400.0)    # fenced court + north bleachers + south juice strip + east perch
HALF_DECK = (2900.0, 2700.0)    # half court + north bleachers + east juice strip
CT_L, CT_W = 2800.0, 1500.0     # regulation boundary, real size (cm)

LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0}
M = {}
_capped = [False]
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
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
    log(f"materials: {len(M)} existing materials and {len(MESHES)} existing meshes loaded, none created")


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
                    unreal.MaterialEditingLibrary.set_base_material_usage(
                        base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                except Exception as e:  # noqa: BLE001
                    log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glow", "bulb", "glass", "wire", "line", "bloom", "flower", "neon")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A club builds into its own Batch, merged only
    when the whole club succeeds."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, key, x, y, z, yaw, scale):
        self._put(label, MESHES[key], None, xform(x, y, z, yaw, 0.0, 0.0, scale, scale, scale))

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
    Parts take z0..z1 (heights above the frame) unless *c (a centre height)."""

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

    def tube(self, label, mk, a, b, r):
        """A round tube from local point a to b (each (lx, ly, lz)): rim and net cords read
        as real tube instead of square bar, on the same centrelines."""
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.5 or r < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(math.hypot(dx, dy), dz))
        x, y = self.world((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0)
        self.b.cyl(label, mk, x, y, self.oz + (a[2] + b[2]) / 2.0, ln, r,
                   self.yaw + yaw, pitch, 0.0)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def mesh(self, label, key, lx, ly, z, yaw, scale):
        x, y = self.world(lx, ly)
        self.b.mesh(label, key, x, y, self.oz + z, self.yaw + yaw, scale)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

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


# ------------------------------------------------------------------ planting and furniture
def flower_dot(f, rng, lx, ly, z0):
    mk = rng.choice(("bloom", "flower_white", "flower_red", "flower_gold"))
    f.ell("flower", mk, lx, ly, z0 + 7.0, 9.0, 9.0, 7.0)
    bump("flower dots")


def planter_box(f, rng, lx, ly, z0, yaw=0.0):
    """A stone planter with soil and three shrubs."""
    pf = f.sub(lx, ly, yaw, z0)
    pf.box("plant_body", "planter", 0.0, 0.0, 0.0, 40.0, 64.0, 180.0)
    pf.box("plant_soil", "soil", 0.0, 0.0, 39.5, 44.0, 52.0, 168.0)
    for v in (-55.0, 0.0, 55.0):
        pf.mesh("shrub", "shrub", 0.0, v, 44.0, rng.uniform(0.0, 360.0), rng.uniform(1.1, 1.35))
    bump("planters")


def low_planter(f, rng, lx, ly, z0):
    """A low stone bowl with soil and three flower dots (roof edges: no tall shrubs)."""
    f.cyl("low_planter", "planter", lx, ly, z0, z0 + 28.0, 34.0)
    f.cyl("low_soil", "soil", lx, ly, z0 + 27.5, z0 + 31.0, 28.0)
    for a in (0.0, 120.0, 240.0):
        px, py = rel(lx, ly, a, 14.0, 0.0)
        flower_dot(f, rng, px, py, z0 + 31.0)
    bump("low planters")


def bench(f, lx, ly, z0, yaw=0.0):
    """A stone bench: pale slats on steel end frames, backrest on the -ly side."""
    bf = f.sub(lx, ly, yaw, z0)
    for sy in (-24.0, 0.0, 24.0):
        bf.box("bench_seat", "concrete", 0.0, sy, 44.0, 49.0, 200.0, 18.0)
    for z0b, z1b in ((68.0, 76.0), (92.0, 100.0)):
        bf.box("bench_back", "concrete", 0.0, -40.0, z0b, z1b, 200.0, 6.0)
    for sx in (-88.0, 88.0):
        bf.box("bench_leg", "darkmetal", sx, 0.0, 0.0, 46.0, 8.0, 62.0)
        bf.box("bench_backpost", "darkmetal", sx, -40.0, 44.0, 100.0, 4.0, 2.0)
    bump("benches")


def parasol(f, lx, ly, z0, mk="fabric_cream"):
    """A market parasol: a black pole, four sloped fabric panels and a brass finial."""
    f.cyl("par_pole", "black", lx, ly, z0, z0 + 240.0, 2.5)
    for k in range(4):
        a = k * 90.0
        cx, cy = rel(lx, ly, a, 70.0, 0.0)
        f.boxc("par_panel", mk, cx, cy, z0 + 232.0 + k * 0.12, 150.0, 200.0, 2.0, yaw=a, pitch=-12.0)
    f.cyl("par_finial", "brass", lx, ly, z0 + 238.0, z0 + 254.0, 3.0)
    bump("parasols")


def cafe_table(f, lx, ly, z0, mk, para=True):
    """A round cafe table with two stools and (optionally) a parasol."""
    f.cyl("cafe_base", "black", lx, ly, z0, z0 + 3.0, 24.0)
    f.cyl("cafe_post", "black", lx, ly, z0 + 3.0, z0 + 74.0, 3.0)
    f.cyl("cafe_top", "stonewhite", lx, ly, z0 + 72.0, z0 + 76.0, 38.0)
    for sgn, dyaw in ((1.0, 180.0), (-1.0, 0.0)):
        cf = f.sub(lx + sgn * 78.0, ly, dyaw, z0)
        cf.box("stool_seat", mk, 0.0, 0.0, 62.0, 70.0, 44.0, 44.0)
        cf.cyl("stool_post", "steel", 0.0, 0.0, 4.0, 64.0, 3.5)
        cf.cyl("stool_foot", "steel", 0.0, 0.0, 0.0, 4.0, 16.0)
    if para:
        parasol(f, lx, ly, z0 + 75.0, mk)
    for a in (0.0, 120.0, 240.0):
        cx, cy = rel(lx, ly, a, 30.0, 0.0)
        f.cyl("cafe_glass", "glass", cx, cy, z0 + 75.5, z0 + 88.0, 3.4)
    bump("cafe tables")


def lounge_sofa(f, lx, ly, z0, yaw=0.0):
    """A low outdoor sofa: dark base, cushioned seat, back and arms."""
    sf = f.sub(lx, ly, yaw, z0)
    sf.box("sofa_base", "darkmetal", 0.0, 0.0, 8.0, 26.0, 220.0, 84.0)
    sf.box("sofa_seat", "fabric_cream", 0.0, 10.0, 25.0, 42.0, 206.0, 64.0)
    sf.box("sofa_back", "fabric_cream", -88.0, 10.0, 41.0, 82.0, 24.0, 64.0)
    for sy in (-60.0, 60.0):
        sf.box("sofa_arm", "fabric_cream", 0.0, sy, 25.0, 58.0, 200.0, 18.0)
    for sx in (-90.0, 90.0):
        for sy in (-28.0, 28.0):
            sf.box("sofa_leg", "black", sx, sy, 0.0, 10.0, 8.0, 8.0)
    bump("lounge sofas")


def fire_bowl(f, lx, ly, z0):
    """A black fire bowl with an ember glow and low flame tongues."""
    f.cyl("fire_base", "stonedark", lx, ly, z0, z0 + 10.0, 50.0)
    f.cyl("fire_bowl", "black", lx, ly, z0 + 9.0, z0 + 40.0, 44.0)
    f.ell("fire_glow", "bulb_amber", lx, ly, z0 + 44.0, 36.0, 36.0, 8.0)
    for i in range(5):
        px, py = rel(lx, ly, i * 72.0, 28.0, 0.0)
        f.ell("fire_flame", "bulb_amber", px, py, z0 + 54.0, 5.0, 5.0, 12.0)
    bump("fire bowls")


def festoon(b, x0, y0, z0, x1, y1, z1, sag=45.0, step=260.0):
    """A sagging wire with warm bulbs between two world points."""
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
        b.ell("fest_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 7.0, 3.6, 3.6, 5.0)
    bump("festoon spans")


def festoon_post(f, lx, ly, z0, top=260.0):
    f.cyl("fest_post", "darkmetal", lx, ly, z0, z0 + top, 4.0)
    f.box("fest_foot", "darkmetal", lx, ly, z0, z0 + 6.0, 20.0, 20.0)


def lantern(f, lx, ly, z0):
    """A garden lantern: black post, warm glass globe, cap."""
    f.cyl("lant_base", "black", lx, ly, z0, z0 + 6.0, 14.0)
    f.cyl("lant_post", "black", lx, ly, z0 + 5.0, z0 + 170.0, 3.0)
    f.ell("lant_globe", "bulb_warm", lx, ly, z0 + 182.0, 11.0, 11.0, 12.0)
    f.cyl("lant_cap", "black", lx, ly, z0 + 194.0, z0 + 207.0, 15.0)
    bump("lanterns")


def water_station(f, lx, ly, z0):
    """A drinking fountain: steel post, stone basin, tap and stacked cups."""
    f.box("ws_pad", "concrete", lx, ly, z0, z0 + 4.0, 90.0, 60.0)
    f.cyl("ws_post", "steel", lx, ly, z0 + 4.0, z0 + 100.0, 4.0)
    f.box("ws_body", "stonewhite", lx, ly, z0 + 60.0, z0 + 110.0, 54.0, 34.0)
    f.box("ws_tap", "steel", lx, ly + 20.0, z0 + 82.0, z0 + 86.0, 8.0, 10.0)
    f.ell("ws_basin", "steel", lx, ly + 24.0, z0 + 62.0, 26.0, 16.0, 4.0)
    for i in range(3):
        f.cyl("ws_cup", "white", lx - 14.0 + i * 14.0, ly - 22.0, z0 + 109.0, z0 + 122.0, 4.0)
    bump("water stations")


def ball_cart(f, lx, ly, z0):
    """A ball cart on castors with a handle and a basket of basketballs on top."""
    f.box("cart_bin", "steel", lx, ly, z0 + 10.0, z0 + 80.0, 60.0, 45.0)
    f.box("cart_rim", "darkmetal", lx, ly, z0 + 79.0, z0 + 84.0, 64.0, 49.0)
    for sx in (-22.0, 22.0):
        f.ell("cart_wheel", "black", lx + sx, ly - 18.0, z0 + 8.0, 8.0, 8.0, 8.0)
    f.cyl("cart_handle", "darkmetal", lx, ly - 30.0, z0 + 70.0, z0 + 110.0, 3.0)
    for i in range(4):
        f.ell("cart_ball", "ball", lx - 18.0 + i * 12.0, ly + 4.0, z0 + 91.0, 11.0, 11.0, 11.0)
    bump("ball carts")


def ball_rack(f, lx, ly, z0, yaw=0.0):
    """A sideline ball rack: two steel rails on end legs with three basketballs seated."""
    rf = f.sub(lx, ly, yaw, z0)
    for sx in (-88.0, 88.0):
        rf.box("rack_leg", "darkmetal", sx, 0.0, 0.0, 30.0, 6.0, 36.0)
        rf.box("rack_foot", "darkmetal", sx, 0.0, 0.0, 5.0, 24.0, 44.0)
    for sy in (-10.0, 10.0):
        rf.tube("rack_rail", "steel", (-88.0, sy, 26.0), (88.0, sy, 26.0), 2.5)
    for sx in (-55.0, 0.0, 55.0):
        rf.ell("rack_ball", "ball", sx, 0.0, 33.0, 12.0, 12.0, 12.0)
    bump("ball racks")


def fruit_crate(f, lx, ly, z0, yaw=0.0):
    """A crate of oranges by the juice bar: dark bin, steel rim, six fruit on top."""
    cf = f.sub(lx, ly, yaw, z0)
    cf.box("crate_body", "darkmetal", 0.0, 0.0, 0.0, 32.0, 85.0, 60.0)
    cf.box("crate_rim", "steel", 0.0, 0.0, 32.0, 36.0, 91.0, 66.0)
    for ix in (-25.0, 0.0, 25.0):
        for iy in (-15.0, 15.0):
            cf.ell("crate_orange", "ball", ix, iy, 40.0, 10.0, 10.0, 10.0)
    bump("fruit crates")


# ------------------------------------------------------------------ the courts
def ring(f, label, mk, cx, cy, radius, z0, z1, width=5.0, a0=-180.0, a1=180.0, step=15.0, mirror=False):
    """A painted court circle or arc as short straight segments between sampled points.
    Angles in degrees; mirror flips the arc to face -lx (the far hoop)."""
    n = max(2, int(round((a1 - a0) / step)))
    prev = None
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        if mirror:
            p = (cx - radius * math.cos(a), cy + radius * math.sin(a))
        else:
            p = (cx + radius * math.cos(a), cy + radius * math.sin(a))
        if prev is not None:
            mx, my = (prev[0] + p[0]) / 2.0, (prev[1] + p[1]) / 2.0
            ln = math.hypot(p[0] - prev[0], p[1] - prev[1])
            yaw = math.degrees(math.atan2(p[1] - prev[1], p[0] - prev[0]))
            f.box(label, mk, mx, my, z0, z1, ln + width * 0.8, width, yaw=yaw)
        prev = p


def hoop(f, bx, by, z0, facing):
    """A portable hoop standing on the court surround at baseline point (bx, by).
    facing +1: the court centre is +lx from this baseline (west hoop); -1 mirrors it.
    Board face 120 cm inside the baseline, rim centre 158 cm inside at 305 cm, real size."""
    hf = f.sub(bx, by, 0.0 if facing > 0 else 180.0, z0)
    hf.box("hoop_pad", "stonedark", -165.0, 0.0, 0.0, 6.0, 150.0, 140.0)
    hf.box("hoop_base", "darkmetal", -170.0, 0.0, 6.0, 81.0, 140.0, 110.0)
    hf.box("hoop_basecush", "black", -103.0, 0.0, 30.0, 70.0, 8.0, 110.0)
    hf.box("hoop_post", "darkmetal", -185.0, 0.0, 75.0, 355.0, 18.0, 18.0)
    hf.boxc("hoop_arm", "steel", -37.0, 0.0, 352.0, 296.0, 14.0, 12.0)
    hf.tube("hoop_brace", "steel", (-180.0, 0.0, 200.0), (-20.0, 0.0, 350.0), 4.0)
    hf.box("hoop_backframe", "darkmetal", 114.0, 0.0, 286.0, 399.0, 6.0, 188.0)
    hf.box("hoop_board", "white", 120.0, 0.0, 290.0, 395.0, 6.0, 180.0)
    hf.box("hoop_boardpad", "black", 122.0, 0.0, 282.0, 304.0, 10.0, 180.0)
    for sy in (-27.0, 27.0):
        hf.box("hoop_target", "ball", 124.0, sy, 306.0, 350.0, 3.0, 5.0)
    hf.box("hoop_target", "ball", 124.0, 0.0, 345.0, 350.0, 3.0, 59.0)
    hf.box("hoop_target", "ball", 124.0, 0.0, 306.0, 311.0, 3.0, 59.0)
    hf.box("hoop_rimarm", "steel", 140.0, 0.0, 300.0, 310.0, 36.0, 10.0)
    rim_cx, rim_z, rim_r = 158.0, 305.0, 22.5
    for i in range(12):
        a1 = 2.0 * math.pi * i / 12.0
        a2 = 2.0 * math.pi * (i + 1) / 12.0
        hf.tube("hoop_rim", "ball",
                (rim_cx + rim_r * math.cos(a1), rim_r * math.sin(a1), rim_z),
                (rim_cx + rim_r * math.cos(a2), rim_r * math.sin(a2), rim_z), 2.0)
    tiers = [(300.0, 21.0, 0.0), (281.0, 16.5, 11.0), (262.0, 12.5, 0.0)]
    for (za, ra, offa), (zb, rb, offb) in zip(tiers, tiers[1:]):
        for i in range(8):
            aa = math.radians(offa + i * 45.0)
            ab = math.radians(offb + i * 45.0)
            hf.tube("hoop_net", "wire",
                    (rim_cx + ra * math.cos(aa), ra * math.sin(aa), za),
                    (rim_cx + rb * math.cos(ab), rb * math.sin(ab), zb), 1.1)
            ab2 = math.radians(offb + (i + 1) * 45.0)
            hf.tube("hoop_net", "wire",
                    (rim_cx + ra * math.cos(aa), ra * math.sin(aa), za),
                    (rim_cx + rb * math.cos(ab2), rb * math.sin(ab2), zb), 1.1)
    hf.box("clock_mount", "steel", 111.0, 0.0, 395.0, 405.0, 6.0, 14.0)
    hf.box("shotclock", "darkmetal", 118.0, 0.0, 405.0, 437.0, 12.0, 70.0)
    hf.box("shotclock_face", "glow_warm", 125.0, 0.0, 409.0, 433.0, 2.0, 60.0)
    hf.text("shotclock_num", "24", 127.0, 0.0, 416.0, 15.0, (120, 40, 10), yaw=0.0)
    bump("hoops")


def full_court(f, cx, cy, pz):
    """One regulation full court at (cx, cy): 28 x 15 m boundary, painted keys, full lines,
    a hoop at each end, and loose basketballs."""
    cf = f.sub(cx, cy, 0.0, pz)
    cf.box("court_outer", "hard_outer", 0.0, 0.0, 0.0, 1.0, 3300.0, 1950.0)
    cf.box("court_play", "hard_play", 0.0, 0.0, 1.0, 1.8, CT_L, CT_W)
    for sgn in (-1.0, 1.0):
        cf.box("court_key", "accent", sgn * 1110.0, 0.0, 1.8, 2.1, 580.0, 490.0)
        for sy in (-245.0, 245.0):
            cf.box("court_line", "line", sgn * 1110.0, sy, 2.1, 2.7, 580.0, 5.0)
        cf.box("court_line", "line", sgn * 820.0, 0.0, 2.1, 2.7, 5.0, 490.0)
        for sy in (-660.0, 660.0):
            cf.box("court_line", "line", sgn * 1250.5, sy, 2.1, 2.7, 299.0, 5.0)
    for sy in (-750.0, 750.0):
        cf.box("court_line", "line", 0.0, sy, 2.1, 2.7, CT_L, 5.0)
    for sx in (-1400.0, 1400.0):
        cf.box("court_line", "line", sx, 0.0, 2.1, 2.7, 5.0, CT_W)
    cf.box("court_line", "line", 0.0, 0.0, 2.1, 2.7, 5.0, CT_W)
    ring(cf, "court_line", "line", 0.0, 0.0, 180.0, 2.1, 2.7, step=15.0)
    for sgn in (-1.0, 1.0):
        ring(cf, "court_line", "line", sgn * 820.0, 0.0, 180.0, 2.1, 2.7, step=15.0)
        hx = sgn * 1242.0
        ring(cf, "court_line", "line", hx, 0.0, 675.0, 2.1, 2.7,
             a0=-78.0, a1=78.0, step=6.0, mirror=(sgn > 0))
        ring(cf, "court_line", "line", hx, 0.0, 125.0, 2.1, 2.7,
             a0=-90.0, a1=90.0, step=10.0, mirror=(sgn > 0))
    hoop(cf, -1400.0, 0.0, 1.0, +1)
    hoop(cf, 1400.0, 0.0, 1.0, -1)
    for bx, by in ((-300.0, 200.0), (500.0, -300.0)):
        cf.ell("ball", "ball", bx, by, 13.8, 12.0, 12.0, 12.0)
    bump("full courts")


def half_court(f, cx, cy, pz):
    """One half court at (cx, cy): 14 x 15 m of playing surface from the west baseline to the
    centre line, one hoop, the west key and three-point arc, and the centre-circle arc."""
    cf = f.sub(cx, cy, 0.0, pz)
    cf.box("court_outer", "hard_outer", 0.0, 0.0, 0.0, 1.0, 1900.0, 1950.0)
    cf.box("court_play", "hard_play", 0.0, 0.0, 1.0, 1.8, 1400.0, CT_W)
    cf.box("court_key", "accent", -410.0, 0.0, 1.8, 2.1, 580.0, 490.0)
    for sy in (-245.0, 245.0):
        cf.box("court_line", "line", -410.0, sy, 2.1, 2.7, 580.0, 5.0)
    cf.box("court_line", "line", -120.0, 0.0, 2.1, 2.7, 5.0, 490.0)
    for sy in (-660.0, 660.0):
        cf.box("court_line", "line", -550.5, sy, 2.1, 2.7, 299.0, 5.0)
    for sy in (-750.0, 750.0):
        cf.box("court_line", "line", 0.0, sy, 2.1, 2.7, 1400.0, 5.0)
    for sx in (-700.0, 700.0):
        cf.box("court_line", "line", sx, 0.0, 2.1, 2.7, 5.0, CT_W)
    ring(cf, "court_line", "line", 700.0, 0.0, 180.0, 2.1, 2.7,
         a0=90.0, a1=270.0, step=12.0)
    ring(cf, "court_line", "line", -120.0, 0.0, 180.0, 2.1, 2.7, step=15.0)
    ring(cf, "court_line", "line", -542.0, 0.0, 675.0, 2.1, 2.7,
         a0=-78.0, a1=78.0, step=6.0)
    ring(cf, "court_line", "line", -542.0, 0.0, 125.0, 2.1, 2.7,
         a0=-90.0, a1=90.0, step=10.0)
    hoop(cf, -700.0, 0.0, 1.0, +1)
    for bx, by in ((150.0, -250.0), (450.0, 300.0)):
        cf.ell("ball", "ball", bx, by, 13.8, 12.0, 12.0, 12.0)
    bump("half courts")


def bleacher(f, lx, ly, z0, length, rows, facing_yaw=0.0, canopy=False):
    """Stepped bleacher seating on a steel frame: front row at lx 0 facing +lx, rows rising
    behind (-lx), end frames, back rail, and an optional shade canopy over it."""
    bf = f.sub(lx, ly, facing_yaw, z0)
    for k in range(rows):
        z = 45.0 + k * 45.0
        back = -k * 60.0
        bf.box("bl_riser", "concrete", back, 0.0, 0.0, z, 22.0, length)
        bf.box("bl_seat", "steel", back - 5.0, 0.0, z, z + 8.0, 46.0, length)
        bf.box("bl_nosing", "darkmetal", back + 16.5, 0.0, z + 2.0, z + 8.0, 4.0, length)
    for sy in (-length / 2.0 - 6.0, length / 2.0 + 6.0):
        bf.box("bl_side", "darkmetal", -(rows - 1) * 30.0, sy, 0.0, 45.0 + rows * 45.0,
               rows * 60.0 + 20.0, 12.0)
    for tier, ly2, mk in ((0, -length * 0.3, "fabric_teal"), (1, length * 0.15, "fabric_cream"),
                          (2, -length * 0.1, "fabric_navy")):
        zt = 45.0 + tier * 45.0 + 8.0
        bf.box("bl_towel", mk, -tier * 60.0 + 8.0, ly2, zt, zt + 7.0, 55.0, 40.0)
    bump("bleacher towels", 3)
    rail_y = -(rows - 1) * 60.0 - 40.0
    rail_z = 45.0 + (rows - 1) * 45.0 + 8.0
    bf.tube("bl_rail", "steel", (rail_y, -length / 2.0, rail_z + 3.0),
            (rail_y, length / 2.0, rail_z + 3.0), 3.0)
    for sy in range(int(-length / 2.0 + 50.0), int(length / 2.0), 200):
        bf.box("bl_rail_post", "darkmetal", rail_y, float(sy), 0.0, rail_z, 6.0, 6.0)
    if canopy:
        for sy in (-length / 2.0 + 60.0, length / 2.0 - 60.0):
            for bx in (30.0, -(rows - 1) * 60.0 - 70.0):
                bf.cyl("cnp_post", "steel", bx, sy, 0.0, 288.0, 5.0)
                bf.box("cnp_foot", "darkmetal", bx, sy, 0.0, 6.0, 22.0, 22.0)
        bf.box("cnp_beam", "darkmetal", -(rows - 1) * 30.0, 0.0, 288.0, 300.0,
               rows * 60.0 + 160.0, length + 60.0)
        bf.box("cnp_roof", "fabric_cream", -(rows - 1) * 30.0, 0.0, 300.0, 308.0,
               rows * 60.0 + 200.0, length + 100.0)
        bump("shade canopies")
    bump("bleachers")


def gate(f, lx, ly, z0, title, yaw=0.0):
    """A lit entrance gate: stone posts, beam, double-faced sign. Spans local x."""
    gf = f.sub(lx, ly, yaw, z0)
    for sgn in (-1.0, 1.0):
        gf.box("gate_post", "stone", sgn * 150.0, 0.0, 0.0, 272.0, 24.0, 24.0)
        gf.box("gate_post_base", "stonedark", sgn * 150.0, 0.0, 0.0, 12.0, 36.0, 36.0)
        gf.box("gate_post_cap", "stonedark", sgn * 150.0, 0.0, 258.0, 272.0, 32.0, 32.0)
    gf.box("gate_beam", "black", 0.0, 0.0, 270.0, 292.0, 340.0, 14.0)
    gf.box("gate_sign", "black", 0.0, -4.0, 292.0, 338.0, 300.0, 8.0)
    gf.box("gate_glow", "glow_warm", 0.0, -10.0, 288.0, 292.0, 280.0, 1.0)
    gf.text("gate_name", title, 0.0, -11.0, 315.0, 18.0, (255, 236, 205), yaw=270.0)
    gf.text("gate_name_b", title, 0.0, 2.0, 315.0, 18.0, (255, 236, 205), yaw=90.0)
    gf.boxc("gate_lamp", "bulb_warm", 0.0, 0.0, 266.0, 30.0, 12.0, 14.0)
    gf.light("gate_light", 0.0, 0.0, 258.0, 30.0, 600.0)
    bump("gates")


def light_pole(f, lx, ly, z0, banner=None, lit=True):
    """A floodlight mast: concrete footing, steel pole, cross arm, three aimed heads
    and a club banner. lit=False leaves the heads emissive-only (light budget)."""
    f.cyl("lp_base", "concrete", lx, ly, z0, z0 + 24.0, 22.0)
    f.box("lp_base_plate", "darkmetal", lx, ly, z0 + 24.0, z0 + 27.0, 30.0, 30.0)
    f.cyl("lp_pole", "steel", lx, ly, z0 + 22.0, z0 + 900.0, 8.0)
    f.box("lp_arm", "steel", lx, ly, z0 + 876.0, z0 + 892.0, 300.0, 12.0)
    for dx in (-100.0, 0.0, 100.0):
        f.box("lp_yoke", "darkmetal", lx + dx, ly, z0 + 892.0, z0 + 898.0, 6.0, 36.0)
        f.boxc("lp_head", "darkmetal", lx + dx, ly, z0 + 904.0, 54.0, 34.0, 16.0, pitch=-28.0)
        f.boxc("lp_lens", "glow_white", lx + dx, ly, z0 + 894.0, 44.0, 28.0, 4.0, pitch=-28.0)
    if banner:
        f.box("lp_banner_bar", "steel", lx + 9.0, ly, z0 + 762.0, z0 + 766.0, 3.0, 50.0)
        f.box("lp_banner", banner, lx + 9.0, ly, z0 + 620.0, z0 + 762.0, 2.0, 44.0)
        f.box("lp_banner_hem", "white", lx + 9.0, ly, z0 + 616.0, z0 + 620.0, 2.4, 44.0)
    if lit:
        f.light("court_flood", lx, ly, z0 + 880.0, 70.0, 1800.0, (255, 250, 238))
    bump("light poles")


def juice_bar(f, lx, ly, z0, rng, bar_name, accent, yaw=0.0):
    """The juice bar: a stone counter under a pergola, back bar with lit juice bottles and
    glasses, blenders on the counter, stools on the customer side (+ly local), a menu board,
    festoon lights and fruit crates at both ends. Local +ly is the customer side."""
    tf = f.sub(lx, ly, yaw, z0)
    tf.box("jbar_body", "stone", 0.0, 0.0, 0.0, 105.0, 1500.0, 110.0)
    tf.box("jbar_top", "stonewhite", 0.0, 0.0, 105.0, 113.0, 1560.0, 150.0)
    tf.box("jbar_rail", "brass", 0.0, 77.0, 100.0, 104.0, 1500.0, 4.0)
    tf.box("jbar_kick", "darkmetal", 0.0, 58.0, 0.0, 12.0, 1500.0, 6.0)
    tf.box("jbar_back", "stonedark", 0.0, -110.0, 0.0, 240.0, 1300.0, 25.0)
    for zi in (110.0, 160.0, 210.0):
        tf.box("jbar_shelf", "darkmetal", 0.0, -85.0, zi, zi + 5.0, 1240.0, 24.0)
        for i in range(11):
            bx = -550.0 + i * 110.0
            mk = ("bottle", "glass", "ball")[(i + int(zi) // 10) % 3]
            tf.cyl("jbar_bottle", mk, bx, -85.0, zi + 4.5, zi + 34.0, 4.6)
    tf.box("jbar_glow", "bulb_warm", 0.0, -69.0, 206.0, 211.0, 1240.0, 3.0)
    tf.box("jbar_neon", "neon_cyan", 0.0, -96.0, 232.0, 235.0, 900.0, 2.0)
    for i in range(6):
        sx = -625.0 + i * 250.0
        tf.cyl("jbar_stool_seat", accent, sx, 130.0, 60.0, 68.0, 20.0)
        tf.cyl("jbar_stool_post", "steel", sx, 130.0, 0.0, 62.0, 3.5)
        tf.cyl("jbar_stool_foot", "steel", sx, 130.0, 0.0, 8.0, 14.0)
    for bx in (-450.0, 0.0, 450.0):
        tf.box("blender_base", "darkmetal", bx, -20.0, 113.0, 140.0, 24.0, 24.0)
        tf.cyl("blender_jar", "glass", bx, -20.0, 140.0, 162.0, 10.0)
        tf.cyl("blender_juice", "ball", bx, -20.0, 140.0, 156.0, 8.0)
        tf.cyl("blender_lid", "black", bx, -20.0, 162.0, 166.0, 11.0)
    for bx in (-830.0, 830.0):
        fruit_crate(tf, bx, 0.0, 0.0)
    # pergola: six posts, beams and slats over the counter and stools
    for px in (-700.0, 0.0, 700.0):
        for py in (-140.0, 190.0):
            tf.cyl("perg_post", "darkmetal", px, py, 0.0, 262.0, 5.0)
            tf.box("perg_foot", "darkmetal", px, py, 0.0, 6.0, 22.0, 22.0)
    for py in (-140.0, 190.0):
        tf.box("perg_beam", "darkmetal", 0.0, py, 260.0, 272.0, 1700.0, 10.0)
    for i in range(9):
        tf.box("perg_slat", "darkmetal", -720.0 + i * 180.0, 25.0, 272.0, 280.0, 8.0, 360.0)
    tf.box("perg_sign", "black", 0.0, 190.0, 276.0, 322.0, 900.0, 8.0)
    tf.box("perg_sign_glow", "glow_warm", 0.0, 185.5, 272.0, 276.0, 880.0, 2.0)
    tf.text("jbar_name", bar_name, 0.0, 195.0, 299.0, 20.0, (255, 236, 205), yaw=90.0)
    # menu board hung from the customer-side beam
    for mx in (460.0, 580.0):
        tf.cyl("menu_hanger", "darkmetal", mx, 190.0, 246.0, 272.0, 1.5)
    tf.box("menu_board", "black", 520.0, 196.0, 180.0, 246.0, 170.0, 4.0)
    tf.text("menu_line", "ORANGE", 520.0, 199.0, 232.0, 9.0, (255, 236, 205), yaw=90.0)
    tf.text("menu_line", "GREEN PRESS", 520.0, 199.0, 214.0, 9.0, (255, 236, 205), yaw=90.0)
    tf.text("menu_line", "BERRY BLEND", 520.0, 199.0, 196.0, 9.0, (255, 236, 205), yaw=90.0)
    for px in (-400.0, 0.0, 400.0):
        tf.cyl("jbar_pendant", "brass", px, 25.0, 230.0, 272.0, 1.8)
        tf.ell("jbar_pendant_bulb", "bulb_warm", px, 25.0, 226.0, 9.0, 9.0, 7.0)
    wx0, wy0 = tf.world(-700.0, 190.0)
    wx1, wy1 = tf.world(700.0, 190.0)
    festoon(f.b, wx0, wy0, tf.oz + 256.0, wx1, wy1, tf.oz + 256.0)
    tf.light("jbar_light", 0.0, 25.0, 250.0, 40.0, 900.0)
    bump("juice bars")


def rail_run(f, ax, ay, bx, by, z0, gap=None):
    """One glass balustrade run: posts, a shoe, glass panes and a steel top rail.
    gap is (t0, t1) along the run in cm left open as the deck gate."""
    ln = math.hypot(bx - ax, by - ay)
    if ln < 1.0:
        return
    n = max(1, int(round(ln / 145.0)))
    ux, uy = (bx - ax) / ln, (by - ay) / ln
    pts = [(ax + ux * ln * i / n, ay + uy * ln * i / n) for i in range(n + 1)]
    for (x, y) in pts:
        f.box("rail_post", "darkmetal", x, y, z0, z0 + 112.0, 6.0, 6.0)
    for a, b in zip(pts[:-1], pts[1:]):
        tm = math.hypot((a[0] + b[0]) / 2.0 - ax, (a[1] + b[1]) / 2.0 - ay)
        if gap and gap[0] <= tm <= gap[1]:
            continue
        horiz = abs(b[0] - a[0]) > abs(b[1] - a[1])
        if horiz:
            x0, x1 = min(a[0], b[0]) + 4, max(a[0], b[0]) - 4
            if x1 - x0 < 4:
                continue
            f.box("rail_shoe", "darkmetal", (x0 + x1) / 2.0, a[1], z0, z0 + 13.0, x1 - x0, 8.0)
            f.box("rail_top", "steel", (x0 + x1) / 2.0, a[1], z0 + 105.5, z0 + 113.0, x1 - x0, 9.0)
            f.box("rail_glass", "glass", (x0 + x1) / 2.0, a[1], z0 + 12.5, z0 + 106.0, x1 - x0, 1.4)
        else:
            y0, y1 = min(a[1], b[1]) + 4, max(a[1], b[1]) - 4
            if y1 - y0 < 4:
                continue
            f.box("rail_shoe", "darkmetal", a[0], (y0 + y1) / 2.0, z0, z0 + 13.0, 8.0, y1 - y0)
            f.box("rail_top", "steel", a[0], (y0 + y1) / 2.0, z0 + 105.5, z0 + 113.0, 9.0, y1 - y0)
            f.box("rail_glass", "glass", a[0], (y0 + y1) / 2.0, z0 + 12.5, z0 + 106.0, 1.4, y1 - y0)
    bump("deck rails")


def deck_rail(f, hw, hd, z0, gate_y):
    """Glass balustrade round the deck edge, inset 12 cm, with a gate gap on the east
    run where the roof access lands. The glass keeps the skyline view open."""
    x0, x1 = -hw + 12.0, hw - 12.0
    y0, y1 = -hd + 12.0, hd - 12.0
    rail_run(f, x0, y0, x1, y0, z0)                                   # south
    rail_run(f, x0, y1, x1, y1, z0)                                   # north
    rail_run(f, x0, y0, x0, y1, z0)                                   # west
    ln = y1 - y0
    g = sorted((max(0.0, gate_y - 75.0 - y0), min(ln, gate_y + 75.0 - y0)))
    rail_run(f, x1, y0, x1, y1, z0, gap=(g[0], g[1]))                 # east, with the gate
    bump("deck railings")


def deck_slab(f, w, d, z0):
    """Paver deck over the roof slab: a dark sub-slab, pale 220 cm pavers with joints,
    and a dark border course 1 cm proud at the edge."""
    f.box("deck_sub", "stonedark", 0.0, 0.0, z0, z0 + 6.0, w, d)
    nx = max(1, int(round(w / 220.0)))
    ny = max(1, int(round(d / 220.0)))
    pw, pd = w / nx, d / ny
    for i in range(nx):
        for j in range(ny):
            x0 = -w / 2 + i * pw
            y0 = -d / 2 + j * pd
            f.box("deck_pave", "pave", x0 + pw / 2, y0 + pd / 2, z0 + 5.5, z0 + 12.0,
                  pw - 3.0, pd - 3.0)
    bw = 24.0
    f.box("deck_bord", "stonedark", 0.0, -d / 2 + bw / 2, z0 + 11.5, z0 + 13.0, w, bw)
    f.box("deck_bord", "stonedark", 0.0, d / 2 - bw / 2, z0 + 11.5, z0 + 13.0, w, bw)
    f.box("deck_bord", "stonedark", -w / 2 + bw / 2, 0.0, z0 + 11.5, z0 + 13.0, bw, d - 2 * bw)
    f.box("deck_bord", "stonedark", w / 2 - bw / 2, 0.0, z0 + 11.5, z0 + 13.0, bw, d - 2 * bw)
    bump("decks")


# ------------------------------------------------------------------ one whole club
def build_full_club(b, cx, cy, gz, name, bar_name, variant, rng, rot):
    """A full-court rooftop club (deck centre cx, cy; roof top gz): court centre-west, shaded
    bleachers north, the juice bar south, a sofa perch and gate on the east rail."""
    f = Frame(b, cx, cy, gz, 90.0 if rot else 0.0)
    accent = ACCENTS[variant % len(ACCENTS)]
    w, d = FULL_DECK
    hw, hd = w / 2.0, d / 2.0
    deck_slab(f, w, d, 0.0)
    pz = 13.0  # court and furniture stand on the paver tops, never coplanar
    full_court(f, -150.0, 150.0, pz)
    bleacher(f, -150.0, 1180.0, pz, 2400.0, 3, facing_yaw=-90.0, canopy=True)
    juice_bar(f, -150.0, -1400.0, pz, rng, bar_name, accent, yaw=0.0)
    deck_rail(f, hw, hd, pz, 0.0)
    gate(f, hw - 12.0, 0.0, pz, name, yaw=90.0)
    cafe_table(f, -1450.0, -1350.0, pz, accent)
    cafe_table(f, 1150.0, -1350.0, pz, accent)
    lounge_sofa(f, 1750.0, -700.0, pz, 0.0)
    lounge_sofa(f, 1750.0, 700.0, pz, 0.0)
    fire_bowl(f, -1250.0, -1050.0, pz)
    for (px, py, lit) in ((-1650.0, -1450.0, True), (1650.0, -1450.0, False),
                          (-1650.0, 1450.0, False), (1650.0, 1450.0, True)):
        light_pole(f, px, py, pz, banner=accent, lit=lit)
    bench(f, -800.0, -720.0, pz + 1.0, yaw=0.0)
    bench(f, 400.0, -720.0, pz + 1.0, yaw=0.0)
    water_station(f, 900.0, -720.0, pz + 1.0)
    ball_cart(f, -1250.0, -720.0, pz + 1.0)
    ball_rack(f, 1250.0, -1000.0, pz, yaw=0.0)
    lantern(f, -1500.0, 1250.0, pz)
    lantern(f, 1500.0, 1250.0, pz)
    planter_box(f, rng, -1250.0, -1400.0, pz, yaw=0.0)
    planter_box(f, rng, 950.0, -1400.0, pz, yaw=0.0)
    low_planter(f, rng, 1750.0, 1150.0, pz)
    low_planter(f, rng, 1750.0, -1150.0, pz)
    for py in (-400.0, 400.0):
        festoon_post(f, 1620.0, py, pz)
    festoon(f.b, *f.world(1620.0, -400.0), f.oz + pz + 256.0,
            *f.world(1620.0, 400.0), f.oz + pz + 256.0)
    bump("full-court clubs")


def build_half_club(b, cx, cy, gz, name, bar_name, variant, rng, rot):
    """A half-court rooftop club (deck centre cx, cy): half court west, bleachers north,
    the juice bar across the east end facing the court, cafe tables flanking it."""
    f = Frame(b, cx, cy, gz, 90.0 if rot else 0.0)
    accent = ACCENTS[variant % len(ACCENTS)]
    w, d = HALF_DECK
    hw, hd = w / 2.0, d / 2.0
    deck_slab(f, w, d, 0.0)
    pz = 13.0
    half_court(f, -450.0, -50.0, pz)
    bleacher(f, -450.0, 1000.0, pz, 1700.0, 3, facing_yaw=-90.0, canopy=False)
    juice_bar(f, 1050.0, 150.0, pz, rng, bar_name, accent, yaw=90.0)
    deck_rail(f, hw, hd, pz, -1150.0)
    gate(f, hw - 12.0, -1150.0, pz, name, yaw=90.0)
    cafe_table(f, 1050.0, 1120.0, pz, accent)
    cafe_table(f, 950.0, -900.0, pz, accent)
    fire_bowl(f, 1225.0, -825.0, pz)
    for (px, py, lit) in ((-1300.0, -1225.0, True), (1250.0, -1225.0, False),
                          (-1300.0, 1225.0, False), (1300.0, 1225.0, True)):
        light_pole(f, px, py, pz, banner=accent, lit=lit)
    bench(f, -800.0, -950.0, pz + 1.0, yaw=0.0)
    bench(f, -200.0, -950.0, pz + 1.0, yaw=0.0)
    bench(f, 1150.0, -1050.0, pz, yaw=-90.0)
    water_station(f, 300.0, -950.0, pz + 1.0)
    ball_cart(f, -1150.0, -950.0, pz + 1.0)
    ball_rack(f, -1250.0, 450.0, pz + 1.0, yaw=90.0)
    lantern(f, 0.0, -1200.0, pz)
    lantern(f, 650.0, -1100.0, pz)
    planter_box(f, rng, -1100.0, -1200.0, pz, yaw=0.0)
    low_planter(f, rng, 1050.0, 1250.0, pz)
    low_planter(f, rng, -1350.0, 250.0, pz + 1.0)
    for px in (-600.0, 600.0):
        festoon_post(f, px, -1200.0, pz)
    festoon(f.b, *f.world(-600.0, -1200.0), f.oz + pz + 256.0,
            *f.world(600.0, -1200.0), f.oz + pz + 256.0)
    bump("half-court clubs")


# ------------------------------------------------------------------ roof finding (par_rooftop_tennis.py's method)
_IGN = []


def hidden_actors():
    out = []
    for a in eas.get_all_level_actors():
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            out.append(a)
    return out


def roof_at(clear, x, y):
    ignore = list(_IGN)
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(clear.world, unreal.Vector(x, y, 60000.0),
                                                   unreal.Vector(x, y, -20000.0),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                                   True, ignore, unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None, ""
        t = h.to_tuple()
        if not t[0]:
            return None, ""
        actor = t[9] if len(t) > 9 and isinstance(t[9], unreal.Actor) else next(
            (v for v in t if isinstance(v, unreal.Actor)), None)
        if actor is not None and ("HLOD" in actor.get_actor_label() or "HLOD" in actor.get_class().get_name()):
            ignore.append(actor)
            continue
        return t[5].z, (actor.get_actor_label() if actor is not None else "")
    return None, ""


def roof_prefix(label):
    for p in ROOF_PREFIXES:
        if label.startswith(p):
            return p
    return None


def is_roof_candidate(label):
    """A podium or district building's bare roof or slab surface (never a dressed top)."""
    p = roof_prefix(label)
    if p is None:
        return False
    core = label[len(p):].lower()
    if any(w in core for w in ROOF_EXCLUDE):
        return False
    return ROOF_WORD.search(core) is not None


def search_blocks():
    """Every downtown block plus every ring 2 and ring 3 block, as (block name, rect)."""
    out = []
    for c in sorted(CP.COLS):
        for r in sorted(CP.ROWS):
            out.append((f"{c}-{r}", (CP.COLS[c][0], CP.COLS[c][1], CP.ROWS[r][0], CP.ROWS[r][1])))
    for ring, table in ((2, OP.DISTRICTS_RING2), (3, OP.DISTRICTS_RING3)):
        for dist in sorted(table):
            dd = table[dist]
            for c in dd["cols"]:
                for r in dd["rows"]:
                    try:
                        out.append((f"{c}-{r}", OP.block(f"{c}-{r}")))
                    except Exception:  # noqa: BLE001
                        continue
    return out


def scan_block(clear, block, rect):
    """Flat roof points on one block, grouped into connected planes (same slab actor,
    same height)."""
    x0, x1, y0, y1 = rect
    pts = {}
    ni = int((x1 - x0) / STEP)
    nj = int((y1 - y0) / STEP)
    for i in range(ni):
        x = x0 + (i + 0.5) * STEP
        for j in range(nj):
            y = y0 + (j + 0.5) * STEP
            if keepout(x, y):
                continue
            z, who = roof_at(clear, x, y)
            if z is None or z < CP.G + ROOF_MIN or not is_roof_candidate(who):
                continue
            good = 0
            for k in range(8):
                a = math.radians(k * 45.0)
                zn, wn = roof_at(clear, x + FLAT_R * math.cos(a), y + FLAT_R * math.sin(a))
                if zn is not None and abs(zn - z) <= FLAT_TOL and is_roof_candidate(wn):
                    good += 1
            if good < FLAT_NEED:
                continue
            pts[(i, j)] = (x, y, z, who)
    seen = set()
    out = []
    for key0 in sorted(pts):
        if key0 in seen:
            continue
        stack = [key0]
        seen.add(key0)
        comp = []
        while stack:
            cur = stack.pop()
            comp.append(cur)
            ci, cj = cur
            x, y, z, who = pts[cur]
            for nb in ((ci + 1, cj), (ci - 1, cj), (ci, cj + 1), (ci, cj - 1)):
                if nb in seen or nb not in pts:
                    continue
                _nx, _ny, nz, nwho = pts[nb]
                if nwho == who and abs(nz - z) <= FLAT_TOL:
                    seen.add(nb)
                    stack.append(nb)
        xs = [pts[k][0] for k in comp]
        ys = [pts[k][1] for k in comp]
        zs = sorted(pts[k][2] for k in comp)
        zmed = zs[len(zs) // 2]
        bb = (min(xs) - STEP / 2, max(xs) + STEP / 2, min(ys) - STEP / 2, max(ys) + STEP / 2)
        bw, bh = bb[1] - bb[0], bb[3] - bb[2]
        if max(bw, bh) < 3000.0 or min(bw, bh) < 2600.0:
            continue
        out.append({"label": pts[comp[0]][3], "prefix": roof_prefix(pts[comp[0]][3]),
                    "z": zmed, "bbox": bb, "area": bw * bh, "npts": len(comp),
                    "block": block})
    return out


def footprint_aabb(cx, cy, w, d, yaw):
    fw, fd = (d, w) if int(round(yaw / 90.0)) % 2 else (w, d)
    return (cx - fw / 2, cx + fw / 2, cy - fd / 2, cy + fd / 2)


def dressed_near(x0, x1, y0, y1, z):
    """A dressed-roof piece within 4 m of the footprint, or None."""
    if not DressedBox:
        return None
    for (box, label) in DressedBox:
        if box[0] < x1 + MARGIN and x0 - MARGIN < box[1] and box[2] < y1 + MARGIN and y0 - MARGIN < box[3] \
                and box[4] < z + CHECK_H and z < box[5]:
            return label
    return None


def support_ok(clear, cluster, cx, cy, w, d, yaw):
    """Dense trace grid over the venue plus a 2 m ring outside it: every sample must
    land on this building's roof surface at the one height, so parapet tops, plant
    bases and slab edges also reject."""
    pts = []
    ap = 200.0
    for i in range(9):
        t = i / 8.0
        pts.append((-w / 2 - ap + (w + 2 * ap) * t, -d / 2 - ap))
        pts.append((-w / 2 - ap + (w + 2 * ap) * t, d / 2 + ap))
        pts.append((-w / 2 - ap, -d / 2 - ap + (d + 2 * ap) * t))
        pts.append((w / 2 + ap, -d / 2 - ap + (d + 2 * ap) * t))
    nxx = max(2, int(w / 150.0))
    nyy = max(2, int(d / 150.0))
    for i in range(nxx + 1):
        for j in range(nyy + 1):
            pts.append((-w / 2 + 20 + (w - 40) * i / nxx, -d / 2 + 20 + (d - 40) * j / nyy))
    for (lx, ly) in pts:
        r = math.radians(yaw)
        wx = cx + math.cos(r) * lx - math.sin(r) * ly
        wy = cy + math.sin(r) * lx + math.cos(r) * ly
        z, who = roof_at(clear, wx, wy)
        if z is None or abs(z - cluster["z"]) > FLAT_TOL or who != cluster["label"]:
            return False, (wx, wy, z, who)
    return True, None


def try_spot(clear, cluster, cx, cy, w, d, yaw, what):
    """Validate one venue placement: support grid, clearance, dressed-roof keep-out."""
    ok, bad = support_ok(clear, cluster, cx, cy, w, d, yaw)
    if not ok:
        wx, wy, z, who = bad
        log(f"skip {what}: support fails at ({wx:.0f}, {wy:.0f}) z {z} on {who}")
        SKIPPED.append(f"{what} support")
        return False
    x0, x1, y0, y1 = footprint_aabb(cx, cy, w, d, yaw)
    if not clear.is_clear(x0, x1, y0, y1, cluster["z"], cluster["z"] + CHECK_H, MARGIN, what):
        SKIPPED.append(f"{what} clearance")
        return False
    dn = dressed_near(x0, x1, y0, y1, cluster["z"])
    if dn:
        log(f"skip {what}: dressed roof piece {dn} within 4 m")
        SKIPPED.append(f"{what} dressed")
        return False
    return True


def run():
    global DressedBox
    load_materials()

    # Destroy only our own prefix (after the asset check above, so a missing asset
    # stops the run before anything is destroyed).
    gone = 0
    for a in list(eas.get_all_level_actors()):
        try:
            label = a.get_actor_label()
        except Exception:  # noqa: BLE001
            continue
        if label.startswith(P):
            eas.destroy_actor(a)
            gone += 1
    log(f"destroyed {gone} actors with prefix {P}")

    _IGN.extend(hidden_actors())
    clear = CC.Clearance(own_prefix=P, log=log)
    DressedBox = [(b, w) for (b, w) in clear.boxes
                  if b is not None and any(w.startswith(p) for p in DRESSED_PREFIXES)]
    log(f"dressed-roof keep-out boxes: {len(DressedBox)}")

    # Scan every downtown, ring 2 and ring 3 block for flat bare roof planes.
    planes = []
    for block, rect in search_blocks():
        try:
            planes.extend(scan_block(clear, block, rect))
        except Exception as e:  # noqa: BLE001
            log(f"scan of block {block} failed: {e}")
    planes.sort(key=lambda c: c["area"], reverse=True)
    log(f"roof planes: {len(planes)}")
    for c in planes[:12]:
        log(f"  plane block {c['block']} {c['label']} z {c['z']:.0f} "
            f"bbox {c['bbox'][1] - c['bbox'][0]:.0f}x{c['bbox'][3] - c['bbox'][2]:.0f}")

    # Validate centre-out: the largest fitting plane gets the full court, the next
    # fitting planes get half courts. One club per plane, clubs 150 m apart.
    built = []          # (what, cx, cy, z, yaw)
    used_labels = set()
    job = Batch()
    rng = random.Random(SEED)

    def fits(cluster, w, d):
        bw = cluster["bbox"][1] - cluster["bbox"][0]
        bh = cluster["bbox"][3] - cluster["bbox"][2]
        return (bw >= w + 2 * MARGIN and bh >= d + 2 * MARGIN) or \
               (bw >= d + 2 * MARGIN and bh >= w + 2 * MARGIN)

    def place_cx_cy(cluster, w, d, yaw):
        x0, x1, y0, y1 = cluster["bbox"]
        fw, fd = (d, w) if int(round(yaw / 90.0)) % 2 else (w, d)
        return ((x0 + x1) / 2.0, (y0 + y1) / 2.0, fw, fd)

    def attempt(cluster, w, d, kind, name, bar_name):
        for yaw in (0.0, 90.0):
            cx, cy, fw, fd = place_cx_cy(cluster, w, d, yaw)
            what = f"{kind} court on {cluster['label']} block {cluster['block']}"
            if not try_spot(clear, cluster, cx, cy, w, d, yaw, what):
                continue
            if not clear.claim(cx - fw / 2, cx + fw / 2, cy - fd / 2, cy + fd / 2,
                               cluster["z"], cluster["z"] + CHECK_H):
                clear.rollback()
                SKIPPED.append(f"{what} claim")
                continue
            b = Batch()
            variant = len(built)
            if kind == "full":
                build_full_club(b, cx, cy, cluster["z"], name, bar_name, variant, rng, yaw == 90.0)
            else:
                build_half_club(b, cx, cy, cluster["z"], name, bar_name, variant, rng, yaw == 90.0)
            job.merge(b)
            built.append((what, cx, cy, cluster["z"], yaw))
            used_labels.add(cluster["label"])
            log(f"built {what} at ({cx:.0f}, {cy:.0f}, {cluster['z']:.0f}) yaw {yaw:.0f}")
            return True
        return False

    # --- full court on the largest fitting plane
    for c in planes:
        if fits(c, FULL_DECK[0], FULL_DECK[1]):
            if attempt(c, FULL_DECK[0], FULL_DECK[1], "full", CLUB_NAMES[0], BAR_NAMES[0]):
                break

    # --- half courts on the next fitting planes
    for c in planes:
        if len(built) >= MAX_CLUBS:
            break
        if c["label"] in used_labels:
            continue
        bcx = (c["bbox"][0] + c["bbox"][1]) / 2.0
        bcy = (c["bbox"][2] + c["bbox"][3]) / 2.0
        if any(math.hypot(bcx - b[1], bcy - b[2]) < MIN_SEP for b in built):
            continue
        if not fits(c, HALF_DECK[0], HALF_DECK[1]):
            continue
        k = min(len(built), len(CLUB_NAMES) - 1)
        attempt(c, HALF_DECK[0], HALF_DECK[1], "half", CLUB_NAMES[k], BAR_NAMES[k])

    if not built:
        log("no validated roof plane: nothing built")
    job.flush()
    log(f"clubs: {len(built)}; skipped spots: {len(SKIPPED)}")
    for k in sorted(COUNT):
        log(f"  {k}: {COUNT[k]}")


try:
    run()
except Exception:
    log(traceback.format_exc())
    raise
finally:
    path = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")
    print(f"log: {path}")
