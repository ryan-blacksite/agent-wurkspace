"""par_rooftop_mini_golf_east: east rooftop mini golf on east-side towers (job 956).

SWARM.md job table, row 956, word for word:
"| 956 | `par_rooftop_mini_golf_east` | East rooftop mini golf: 9-hole rooftop courses with a bar and lounge seating on east-side towers | `prmex_` | `City/Paradise/EastMiniGolf` |  | open |"

Governing text read in full: RULES.md (including the Dec 14 merge gate and the City
build-out rules), the SWARM.md intro notes (Dec 13 utopia rule: hangout places added
everywhere, nothing torn out; additions only, every spot checked clear with
city_clear, invented names, no people, no real brands, no browns on furniture, never
Ryan's tower, clear of every earlier job's pieces, no final pass) and the "City
build-out" / "Outside cleanup" / "Wave 2" sections with the same rules. This row lists
no "Removes" and no hide-not-delete actors, so this script hides nothing and destroys
only its own `prmex_` actors, at the start of the run.

What it builds (label prefix prmex_, folder City/Paradise/EastMiniGolf; existing
materials and meshes only, no new assets created):
- Up to two 9-hole rooftop mini-golf courses on east-side tower roofs, found at run
  time (nothing guessed in advance), the way par_rooftop_mini_golf.py (job 792) and
  par_skyline_rooftop_pools_east.py (job 898) find roofs: a lattice of downward traces
  past HLOD stand-ins and hidden actors, flat points grouped into connected roof planes
  on one host actor at one height. The east search covers (a) the Neon District towers
  on the east pad across the bay - bxet_/neix_ roofs on job 42's SW, SE and NW blocks
  (bayx_east_blocks.json, read at run time; the NE globe block is never tried), at
  least 14 m over the lot, with `allow_water=True` because the whole pad sits inside
  city_clear's coarse bay-water rectangle (the hang_neon / job 635 precedent; the
  dense roof trace below is the real water guard); and (b) the downtown east skyline,
  column A - shopx_ podium roof slabs and the hqk_/bldk_/entx_ "_rooftop" slabs in
  column A (x -16330..-7330, the towers facing the Paseo and the bay), at least 12 m
  over street datum G. Ryan's tower is in neither search area and is a protected
  area to Clearance anyway.
- One course per roof plane and per host actor per block, course centres at least
  80 m apart, largest traced planes first. Every candidate spot must pass all of:
  a dense trace grid over the whole deck (plus a 2 m ring outside it) landing on the
  host roof actor at the one height (parapets, plant, dressed decks and slab edges
  reject the spot); `city_clear.Clearance.is_clear` over the footprint with a 4 m
  margin from the roof surface to 7 m over it; and no piece from an earlier dressed-
  roof job within 4 m of the footprint at deck height. The validated box is claimed
  before building. Anything not validated is skipped and logged; a course that fails
  to build is dropped whole, never half-built.
- Each course, on a 34 x 24 m paver deck laid over the roof slab (dark sub-slab,
  pale jointed pavers, dark border course, every top offset so nothing is coplanar):
  three rows of three turf lanes in serpentine order with stone edging, backstops,
  tee mats, brass-rimmed cups, flagsticks, numbered tee plates, and one obstacle per
  hole cycling rock tunnels, boulder chicanes, sand bunkers and stone bridges;
  a clubhouse bar along the east edge (stone counter with brass footrail, back bar
  with lit bottle shelves, stools, a pergola with festoon lights and the bar name);
  a lounge strip along the north edge (sofas facing the course over coffee tables,
  cafe tables with parasols, a fire bowl, planters, a double-faced club name sign);
  a south entrance gate with the club name and a totem, a putter rack and ball
  dispenser by the bar, benches, lanterns and a glass balustrade round the deck.
  The course reads playable (putters, balls, cups, flags). Accents follow the area:
  neon cyan on the east pad (pink flags on alternate holes), sage/navy downtown.
- Instanced: one ISM actor per part and material across the job. Point lights cast
  no shadows and are capped (4 per course, 8 for the job); the rest of the night
  glow is emissive. No people, no real brands, no browns.

Run in the live editor (PC session only, after jobs 42-44 on the east pad):
    py "Scripts/par_rooftop_mini_golf_east.py"
Log: par_rooftop_mini_golf_east.txt next to this script. Safe to re-run: every asset
path is loaded and checked before anything is destroyed (a missing asset stops the
run with a previous build intact), then every prmex_ actor is destroyed and the same
courses are rebuilt on the same roofs.
Model: Muse Ember 1.1 Free
"""

import json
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

P = "prmex_"
FOLDER = "City/Paradise/EastMiniGolf"
BLOCKS_JSON = os.path.join(HERE, "bayx_east_blocks.json")

# Existing materials and meshes only, first choice first. Every path checked under
# unreal/Content/ on this branch; load_materials() stops the run before anything is
# destroyed when a key has nothing loadable (RULES.md checklist item 8).
MATS = {
    "pave": ["/Game/Bay/ParkDetail/MI_ParkX_Pave"],
    "turf": ["/Game/City/RealBuildings/M_RBT_Lawn", "/Game/Bay/ParkDetail/MI_ParkX_Grass"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete"],
    "white": ["/Game/City/Plazas/M_PLZ_White"],
    "stone": ["/Game/City/Plazas/M_PLZ_Stone"],
    "stonewhite": ["/Game/City/Plazas/M_PLZ_White"],
    "stonedark": ["/Game/City/Plazas/M_PLZ_StoneDark"],
    "black": ["/Game/City/StreetLife/M_Lifex_Black"],
    "darkmetal": ["/Game/City/Plazas/M_PLZ_DarkMetal"],
    "steel": ["/Game/City/Plazas/M_PLZ_Steel", "/Game/City/StreetLife/M_Lifex_BrushedSteel"],
    "brass": ["/Game/City/Storefronts/M_SF_BrassGold"],
    "glass": ["/Game/City/Storefronts/M_SF_Glass"],
    "bottle": ["/Game/City/Storefronts/M_SF_Bottle"],
    "bulb_warm": ["/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "bulb_amber": ["/Game/City/StreetLife/M_Lifex_BulbAmber"],
    "glow_warm": ["/Game/City/Signage/M_SGN_GlowWarm"],
    "wire": ["/Game/City/StreetLife/M_Lifex_Wire"],
    "fabric_cream": ["/Game/City/StreetLife/M_Lifex_UmbCream"],
    "fabric_navy": ["/Game/City/StreetLife/M_Lifex_UmbNavy"],
    "fabric_sage": ["/Game/City/StreetLife/M_Lifex_UmbSage"],
    "fabric_teal": ["/Game/City/StreetLife/M_Lifex_AwningTeal"],
    "planter": ["/Game/City/StreetLife/M_Lifex_PlanterStone"],
    "soil": ["/Game/City/StreetLife/M_Lifex_Soil", "/Game/City/Shops/M_SHOP_Soil"],
    "bloom": ["/Game/Bay/ParkDetail/M_ParkX_Bloom"],
    "flower_white": ["/Game/City/StreetLife/M_Lifex_FlowerWhite"],
    "flower_red": ["/Game/City/StreetLife/M_Lifex_FlowerRed"],
    "flower_gold": ["/Game/City/StreetLife/M_Lifex_FlowerGold"],
    "sand": ["/Game/City/Storefronts/M_SF_Sand", "/Game/Bay/M_Bay_Sand"],
    "neon_cyan": ["/Game/City/Storefronts/M_SF_NeonCyan"],
    "neon_pink": ["/Game/City/Storefronts/M_SF_NeonPink"],
}
MESHES = {
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
    "rock1": "/Game/Bay/TerrainDetail/SM_Terrx_Rock1",
    "rock2": "/Game/Bay/TerrainDetail/SM_Terrx_Rock2",
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

CLUB_NAMES = ["EASTWIND PUTT CLUB", "SKYLINE EAST GREENS"]
BAR_NAMES = ["THE EAST NINETEENTH", "PAR AND TONIC"]
# Accent (flag cloths, tee markers, parasol canvas) per area: the Neon pad glows,
# the downtown skyline stays quiet.
ACCENTS = {"pad": ("neon_cyan", "fabric_teal"), "downtown": ("fabric_sage", "fabric_navy")}

# ------------------------------------------------------------------ search constants
STEP = 600.0               # scan lattice (6 m)
FLAT_TOL = 60.0            # neighbours count as the same roof within this (cm)
FLAT_R = 320.0             # neighbour sampling radius for the flat test
FLAT_NEED = 6              # of the 8 neighbours
MARGIN = 400.0             # keep 4 m clear of roof plant, parapets, cores and hatches
CHECK_H = 700.0            # clearance height over the roof (gate tops at deck + ~340)
ROOF_MIN_DT = 1200.0       # downtown roof at least this far over street datum G
ROOF_MIN_PAD = 1400.0      # east-pad roof at least this far over the lot top
MAX_COURSES = 2
MAX_LIGHTS = 8             # four per course
MIN_SEP = 8000.0           # course centres at least 80 m apart
SEED = 95623
SPOT_TRIES = 24            # centre-out spots tried per roof plane per orientation

DECK_W, DECK_D = 3400.0, 2400.0    # one course deck, 34 x 24 m (x by y local)
PZ = 12.0                          # paver top over the roof slab
TZ = 18.0                          # turf top over the roof slab (6 cm turf on the pavers)

# One course's lanes: three segments along x, three rows along y, serpentine play.
LANE_LEN, LANE_W = 680.0, 140.0
SEG_CX = (-1150.0, -250.0, 650.0)          # segment centres (span -1490..990 in all)
ROWS_Y = (-700.0, -180.0, 340.0)           # row centres (lane edges -770..410 in all)
BAR_CY = -100.0                            # bar counter centre y (east strip)
GATE_X = -1150.0                           # south gate centre x

ROOF_WORD = re.compile(r"roof|slab|podium", re.IGNORECASE)
ROOF_EXCLUDE = ("terrace", "deck", "bar", "pool", "lounge", "cinema", "cabana",
                "pergola", "lawn", "green", "plant", "glass", "rib", "edge",
                "parapet", "shrub", "light", "sign", "vent", "pipe",
                "rail", "canopy", "screen", "stage", "cafe", "halltop", "court",
                "turf", "fence", "net", "chair", "sofa", "table", "tent",
                "awning", "balcon", "window", "door", "shopfront")
ROOF_SURFACE = re.compile(r"_rooftop(_\d+)?$")   # real buildings' own roof slab
REAL_PREFIXES = ("hqk_", "bldk_", "entx_")
PAD_SKIP_BLOCKS = ("NE",)                        # the globe block (job 69)
# Jobs that dress roofs: a course never lands within 4 m of one of their pieces.
DRESSED_PREFIXES = (
    "hrtx_", "hbzx_", "hrwx_", "hstx_", "hnex_", "hmrx_", "hbcx_", "hupx_",
    "hartx_", "hnwx_", "hnbx_", "hotx_", "hspx_", "hgdx_", "htpx_", "hhlx_",
    "hwlx_", "hlkx_", "hcpx_", "hesx_", "hfsx_", "hmkx_", "hmux_", "hcnx_",
    "hrsx_", "hr3rx_",
    "amrx_", "amnwx_", "amnbx_", "amgdx_", "amhlx_", "amesx_", "amlkx_",
    "amupx_", "amdtx_", "amwpx_", "amcpx_", "amfsx_", "ammkx_", "ammux_",
    "amcix_", "amrsx_", "amolx_", "amtpx_", "amspx_",
    "pskx_", "ptrx_", "pisx_", "pbgx_", "phlx_", "pftx_", "pgax_",
    "nl332x_", "nl333x_", "nl334x_", "nl335x_", "nl336x_", "nl337x_", "nl338x_",
    "nr3lx_", "rtopx_", "obsx_", "wsbx_", "ncwx_",
    "prmgx_", "psrex_", "pdjx_", "prkdx_", "prlwx_", "pgldx_",
)

LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0}
M = {}
_capped = [False]
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials and meshes only. A key with nothing loadable stops the run
    before anything is destroyed (RULES.md checklist item 8)."""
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
    if not eal.does_asset_exist(TEXT_MAT):
        raise RuntimeError(f"required text material missing: {TEXT_MAT}")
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
    for _mat in comp.get_materials():
        if _mat is not None:
            try:
                base = _mat.get_base_material()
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


NO_SHADOW = ("glow", "bulb", "glass", "wire", "neon", "bloom")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A course builds into its own Batch, merged
    only when the whole course succeeds."""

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

    def mesh3(self, label, key, x, y, z, yaw, sx, sy, sz, pitch=0.0, roll=0.0, mk=None):
        """One real mesh with a separate scale per axis (rocks, shrubs)."""
        if min(sx, sy, sz) <= 0.0:
            return
        self._put(label, MESHES[key], mk, xform(x, y, z, yaw, pitch, roll, sx, sy, sz))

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
        for (label, mesh, mk), ts in sorted(self.q.items(),
                                            key=lambda kv: (kv[0][0], kv[0][1], kv[0][2] or "")):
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

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def mesh3(self, label, key, lx, ly, z, yaw, sx, sy, sz, pitch=0.0, roll=0.0, mk=None):
        x, y = self.world(lx, ly)
        self.b.mesh3(label, key, x, y, self.oz + z, self.yaw + yaw, sx, sy, sz, pitch, roll, mk)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


# ------------------------------------------------------------------ small parts
def boulder(f, rng, lx, ly, z0, rx, ry, rz):
    """One weathered boulder: a real lumpy rock mesh, turned and seated into z0."""
    key = "rock1" if (int(abs(lx)) + int(abs(ly))) % 2 else "rock2"
    f.mesh3("boulder", key, lx, ly, z0 + rz * 0.72, rng.uniform(0.0, 180.0),
            rx / 50.0 * rng.uniform(0.9, 1.1), ry / 50.0 * rng.uniform(0.9, 1.1),
            rz / 42.0, mk="stone")
    bump("boulders")


def flower_dot(f, rng, lx, ly, z0):
    mk = rng.choice(("bloom", "flower_white", "flower_red", "flower_gold"))
    f.ell("flower", mk, lx, ly, z0 + 7.0, 9.0, 9.0, 7.0)
    bump("flower dots")


def planter_box(f, rng, lx, ly, z0, yaw=0.0):
    """A stone planter with soil and three shrubs (shrubs stand on the soil top)."""
    pf = f.sub(lx, ly, yaw, z0)
    pf.box("plant_body", "planter", 0.0, 0.0, 0.0, 44.0, 64.0, 200.0)
    pf.box("plant_soil", "soil", 0.0, 0.0, 43.5, 47.0, 52.0, 188.0)
    for v in (-60.0, 0.0, 60.0):
        pf.mesh3("shrub", "shrub", 0.0, v, 47.0, rng.uniform(0.0, 360.0), 1.15, 1.15, 1.15)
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
    """A stone bench facing local +lx: seat slab on two leg slabs, back slab on the -lx side."""
    bf = f.sub(lx, ly, yaw, z0)
    bf.box("bench_seat", "white", 0.0, 0.0, 44.0, 54.0, 58.0, 210.0)
    for sy in (-85.0, 85.0):
        bf.box("bench_leg", "darkmetal", 0.0, sy, 0.0, 44.0, 46.0, 12.0)
    bf.box("bench_back", "white", -29.0, 0.0, 56.0, 96.0, 6.0, 210.0)
    for sy in (-85.0, 85.0):
        bf.box("bench_backpost", "darkmetal", -29.0, sy, 44.0, 96.0, 4.0, 6.0)
    bump("benches")


def parasol(f, lx, ly, z0, mk="fabric_cream"):
    """A market parasol: a black pole, a ribbed fabric cone and a brass finial."""
    f.cyl("par_pole", "black", lx, ly, z0, z0 + 240.0, 2.5)
    for k in range(8):
        a = k * 45.0
        cx, cy = rel(lx, ly, a, 78.0, 0.0)
        f.boxc("par_panel", mk, cx, cy, z0 + 228.0, 130.0, 1.8, 96.0, yaw=a, pitch=-24.0)
    f.boxc("par_cap", mk, lx, ly, z0 + 252.0, 20.0, 20.0, 8.0)
    f.cyl("par_finial", "brass", lx, ly, z0 + 238.0, z0 + 258.0, 3.0)
    bump("parasols")


def cafe_table(f, lx, ly, z0, mk, para=True):
    """A round cafe table with two stools and (optionally) a parasol."""
    f.cyl("cafe_base", "black", lx, ly, z0, z0 + 3.0, 26.0)
    f.cyl("cafe_post", "black", lx, ly, z0 + 3.0, z0 + 74.0, 3.0)
    f.cyl("cafe_top", "stonewhite", lx, ly, z0 + 72.0, z0 + 76.0, 40.0)
    for sgn, dyaw in ((1.0, 180.0), (-1.0, 0.0)):
        cf = f.sub(lx + sgn * 82.0, ly, dyaw, z0)
        cf.box("stool_seat", mk, 0.0, 0.0, 62.0, 70.0, 44.0, 44.0)
        cf.cyl("stool_post", "steel", 0.0, 0.0, 4.0, 64.0, 3.5)
        cf.cyl("stool_foot", "steel", 0.0, 0.0, 0.0, 4.0, 16.0)
    if para:
        parasol(f, lx, ly, z0 + 75.0, mk)
    for a in (0.0, 120.0, 240.0):
        cx, cy = rel(lx, ly, a, 30.0, 0.0)
        f.cyl("cafe_glass", "glass", cx, cy, z0 + 75.5, z0 + 88.0, 3.4)
    bump("cafe tables")


def lounge_sofa(f, lx, ly, z0, yaw=0.0, mk="fabric_navy"):
    """A low outdoor sofa facing local -ly: dark base, cushioned seat, accent pillows,
    back on +ly, arms."""
    sf = f.sub(lx, ly, yaw, z0)
    sf.box("sofa_base", "darkmetal", 0.0, 0.0, 6.0, 24.0, 224.0, 92.0)
    sf.box("sofa_seat", "fabric_cream", 0.0, -10.0, 24.0, 42.0, 208.0, 66.0)
    sf.box("sofa_back", "fabric_cream", 0.0, 36.0, 40.0, 84.0, 208.0, 22.0)
    for sx in (-68.0, 68.0):
        sf.box("sofa_pillow", mk, sx, 18.0, 42.0, 72.0, 38.0, 16.0, yaw=15.0 if sx < 0 else -15.0)
    for sx in (-103.0, 103.0):
        sf.box("sofa_arm", "fabric_cream", sx, 0.0, 24.0, 58.0, 18.0, 92.0)
    for sx in (-95.0, 95.0):
        for sy in (-38.0, 38.0):
            sf.box("sofa_leg", "black", sx, sy, 0.0, 8.0, 8.0, 8.0)
    bump("lounge sofas")


def fire_bowl(f, lx, ly, z0):
    """A black fire bowl with an ember glow and low flame tongues."""
    f.cyl("fire_base", "stonedark", lx, ly, z0, z0 + 10.0, 52.0)
    f.cyl("fire_bowl", "black", lx, ly, z0 + 9.0, z0 + 40.0, 45.0)
    f.ell("fire_glow", "bulb_amber", lx, ly, z0 + 44.0, 37.0, 37.0, 8.0)
    for i in range(5):
        px, py = rel(lx, ly, i * 72.0, 28.0, 0.0)
        f.ell("fire_flame", "bulb_amber", px, py, z0 + 54.0, 5.0, 5.0, 12.0)
    bump("fire bowls")


def festoon(b, x0, y0, z0, x1, y1, z1, sag=40.0, step=240.0):
    """A sagging wire with warm bulbs between two points (world coordinates)."""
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
        b.box("fest_wire", "wire", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, dz), 1.0, 1.0, math.degrees(math.atan2(dy, dx)),
              -math.degrees(math.atan2(dz, hl)))
    for i, p in enumerate(pts[1:-1]):
        b.cyl("fest_holder", "black", p[0], p[1], p[2] - 0.25, 3.5, 1.2)
        b.ell("fest_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 7.0, 3.6, 3.6, 5.0)
    bump("festoon spans")


def lantern(f, lx, ly, z0):
    """A garden lantern: black post, warm globe, cap."""
    f.cyl("lant_base", "black", lx, ly, z0, z0 + 6.0, 14.0)
    f.cyl("lant_post", "black", lx, ly, z0 + 5.0, z0 + 168.0, 3.0)
    f.ell("lant_globe", "bulb_warm", lx, ly, z0 + 180.0, 11.0, 11.0, 12.0)
    f.cyl("lant_cap", "black", lx, ly, z0 + 192.0, z0 + 205.0, 15.0)
    bump("lanterns")


# ------------------------------------------------------------------ hole obstacles
def rock_tunnel(f, rng, xc, yc):
    """A rock tunnel across the lane: two boulder pillars at the lane edge and a
    stone lintel slab the ball putts under (about 135 cm of clear tunnel)."""
    for s in (-1.0, 1.0):
        py = yc + s * (LANE_W / 2.0 + 52.0)
        boulder(f, rng, xc, py, PZ, 80.0, 54.0, 62.0)
        boulder(f, rng, xc + rng.uniform(-10.0, 10.0), py + s * 18.0, PZ + 66.0,
                74.0, 50.0, 54.0)
    f.boxc("tunnel_lintel", "stone", xc, yc, TZ + 158.0, 160.0, LANE_W + 190.0, 52.0)
    f.boxc("tunnel_ceiling", "black", xc, yc, TZ + 131.0, 130.0, LANE_W + 50.0, 2.0)
    f.mesh3("tunnel_key", "rock1", xc, yc, TZ + 196.0, 15.0, 1.05, 1.05, 0.65, mk="stone")
    bump("rock tunnels")


def chicane(f, rng, xc, yc):
    """Two boulders nudging the line left then right, leaving a puttable gap each time."""
    boulder(f, rng, xc - 145.0, yc - 30.0, TZ, 62.0, 40.0, 48.0)
    boulder(f, rng, xc + 145.0, yc + 30.0, TZ, 62.0, 40.0, 48.0)
    bump("boulder chicanes")


def sand_bunker(f, rng, xc, yc):
    """A sand bunker across the south half of the lane, rimmed with stone."""
    f.box("bunker_sand", "sand", xc, yc - 26.0, TZ + 0.5, TZ + 3.5, 240.0, 84.0)
    f.box("bunker_rim", "stone", xc, yc + 22.0, TZ, TZ + 10.0, 256.0, 14.0)
    for s in (-1.0, 1.0):
        f.box("bunker_rim_end", "stone", xc + s * 128.0, yc - 26.0, TZ, TZ + 10.0, 14.0, 84.0)
    for k in range(4):
        f.box("bunker_rake", "sand", xc - 72.0 + 48.0 * k, yc - 52.0 + 8.0 * k,
              TZ + 3.5, TZ + 4.1, 30.0, 6.0)
    bump("sand bunkers")


def stone_bridge(f, xc, yc):
    """A flat stone bridge slab across the lane on two abutments; the ball putts under it."""
    for s in (-1.0, 1.0):
        f.box("bridge_abut", "stone", xc, yc + s * (LANE_W / 2.0 + 52.0), PZ, PZ + 118.0, 150.0, 44.0)
        f.box("bridge_abut_cap", "stonedark", xc, yc + s * (LANE_W / 2.0 + 52.0), PZ + 118.0, PZ + 126.0, 166.0, 56.0)
    f.boxc("bridge_deck", "stonewhite", xc, yc, TZ + 124.0, 170.0, LANE_W + 150.0, 10.0)
    for s in (-1.0, 1.0):
        f.boxc("bridge_rail", "brass", xc + s * 70.0, yc, TZ + 142.0, 8.0, LANE_W + 120.0, 5.0)
        for sy in (-52.0, 0.0, 52.0):
            f.boxc("bridge_railpost", "darkmetal", xc + s * 70.0, yc + sy, TZ + 132.0, 6.0, 6.0, 18.0)
    bump("stone bridges")


# ------------------------------------------------------------------ one hole
def build_hole(f, rng, number, xc, yc, play_dir, accent):
    """One numbered hole: turf lane, stone edging, tee mat and plate, cup and flag, obstacle."""
    x0, x1 = xc - LANE_LEN / 2.0, xc + LANE_LEN / 2.0
    f.box("turf", "turf", xc, yc, PZ, TZ, LANE_LEN, LANE_W)
    for s in (-1.0, 1.0):
        ey = yc + s * (LANE_W / 2.0 + 9.0)
        n = 5
        seg = LANE_LEN / n
        for k in range(n):
            f.box("lane_edge", "stonewhite", x0 + seg * (k + 0.5), ey, PZ, PZ + 14.0, seg, 18.0)
    back_x = x1 - 8.0 if play_dir > 0 else x0 + 8.0
    f.box("lane_backstop", "stonewhite", back_x, yc, PZ, PZ + 14.0, 16.0, LANE_W + 36.0)
    if play_dir > 0:
        tee_x, cup_x = x0 + 105.0, x1 - 120.0
    else:
        tee_x, cup_x = x1 - 105.0, x0 + 120.0
    f.box("tee_mat", "stonedark", tee_x, yc, TZ + 0.5, TZ + 3.5, 190.0, LANE_W - 24.0)
    for s in (-1.0, 1.0):
        f.ell("tee_marker", accent, tee_x - play_dir * 80.0, yc + s * (LANE_W / 2.0 - 14.0),
              TZ + 4.0, 5.0, 5.0, 4.0)
    f.cyl("cup_apron", "turf", cup_x, yc, TZ + 0.5, TZ + 0.8, 22.0)
    f.cyl("cup_rim", "white", cup_x, yc, TZ + 0.1, TZ + 0.9, 15.0)
    f.cyl("cup_collar", "brass", cup_x, yc, TZ + 0.8, TZ + 1.6, 13.5)
    f.cyl("cup_dark", "black", cup_x, yc, TZ + 1.6, TZ + 2.2, 11.0)
    f.cyl("flag_pole", "steel", cup_x, yc, TZ + 1.0, TZ + 148.0, 1.9)
    f.ell("flag_cap", "brass", cup_x, yc, TZ + 151.0, 3.0, 3.0, 4.0)
    flag_mk = "neon_pink" if accent == "neon_cyan" and number % 2 == 0 else accent
    f.boxc("flag_cloth", flag_mk, cup_x + play_dir * 27.0, yc, TZ + 130.0, 54.0, 2.0, 28.0)
    sign_x, sign_y = tee_x, yc + LANE_W / 2.0 + 46.0
    f.cyl("tee_post", "black", sign_x, sign_y, PZ, PZ + 62.0, 3.2)
    f.box("tee_plate", "black", sign_x, sign_y, PZ + 62.0, PZ + 92.0, 4.0, 44.0)
    if play_dir > 0:
        f.text("tee_num", str(number), sign_x - 4.0, sign_y, PZ + 77.0, 16.0,
               (255, 236, 205), yaw=180.0)
    else:
        f.text("tee_num", str(number), sign_x + 4.0, sign_y, PZ + 77.0, 16.0,
               (255, 236, 205), yaw=0.0)
    kind = (number - 1) % 4
    if kind == 0:
        rock_tunnel(f, rng, x0 + LANE_LEN * 0.55, yc)
    elif kind == 1:
        chicane(f, rng, xc, yc)
    elif kind == 2:
        sand_bunker(f, rng, x0 + LANE_LEN * 0.52, yc)
    else:
        stone_bridge(f, x0 + LANE_LEN * 0.55, yc)
    bump("holes")


# ------------------------------------------------------------------ bar and lounge
def club_bar(f, rng, lx, ly, z0, bar_name, accent):
    """The clubhouse bar along the east edge: counter facing west (-lx) over the course,
    back bar with lit bottle shelves on the deck edge, stools, a pergola and festoons."""
    tf = f.sub(lx, ly, 0.0, z0)
    tf.box("bar_body", "stone", 0.0, 0.0, 0.0, 105.0, 140.0, 800.0)
    tf.box("bar_top", "stonewhite", -10.0, 0.0, 105.0, 113.0, 180.0, 860.0)
    tf.box("bar_rail", "brass", -72.5, 0.0, 92.0, 97.0, 5.0, 720.0)
    tf.box("bar_kick", "black", -68.0, 0.0, 0.0, 12.0, 12.0, 720.0)
    tf.text("bar_name", bar_name, -72.0, 0.0, 66.0, 17.0, (255, 236, 205), yaw=180.0)
    # back bar: frame on the east edge, shelves and bottles on its west face
    tf.box("bbar_frame", "stonedark", 175.0, 0.0, 0.0, 242.0, 80.0, 720.0)
    tf.box("bbar_crown", "black", 170.0, 0.0, 242.0, 256.0, 96.0, 740.0)
    tf.box("bbar_glow", "bulb_warm", 134.0, 0.0, 232.0, 236.0, 3.0, 640.0)
    for zi in (104.0, 152.0, 200.0):
        tf.box("bbar_shelf", "darkmetal", 122.0, 0.0, zi, zi + 5.0, 26.0, 640.0)
        for i in range(7):
            by = -270.0 + i * 90.0
            mk = "bottle" if (i + int(zi)) % 3 else "glass"
            tf.cyl("bbar_bottle", mk, 122.0, by, zi + 4.5, zi + 34.0, 4.6)
    for sy in (-190.0, 190.0):   # beer taps on the counter top, spouts over the front
        tf.cyl("bar_tap", "steel", 35.0, sy, 113.0, 140.0, 2.5)
        tf.box("bar_tap_spout", "steel", 22.0, sy, 136.0, 140.0, 28.0, 4.0)
        tf.ell("bar_tap_knob", "brass", 48.0, sy, 143.0, 3.0, 3.0, 3.0)
    for sy in (-250.0, 0.0, 250.0):   # pendant shades hanging from the pergola slats
        tf.cyl("pend_rod", "black", -20.0, sy, 242.0, 270.0, 1.2)
        tf.cyl("pend_shade", "darkmetal", -20.0, sy, 230.0, 242.0, 9.0)
        tf.ell("pend_bulb", "bulb_warm", -20.0, sy, 226.0, 5.0, 5.0, 6.0)
    for sy in (-250.0, 0.0, 250.0):
        tf.cyl("bar_stool_seat", accent, -180.0, sy, 60.0, 68.0, 20.0)
        tf.cyl("bar_stool_post", "steel", -180.0, sy, 0.0, 62.0, 3.5)
        tf.cyl("bar_stool_foot", "steel", -180.0, sy, 4.0, 8.0, 14.0)
    for px in (-290.0, 190.0):
        for py in (-480.0, 480.0):
            tf.cyl("perg_post", "darkmetal", px, py, 0.0, 260.0, 5.0)
            tf.box("perg_foot", "darkmetal", px, py, 0.0, 6.0, 22.0, 22.0)
    for px in (-290.0, 190.0):
        tf.box("perg_beam", "darkmetal", px, 0.0, 258.0, 270.0, 10.0, 990.0)
    for i in range(9):
        tf.box("perg_slat", "darkmetal", -50.0, -440.0 + i * 110.0, 270.0, 278.0, 500.0, 8.0)
    wx0, wy0 = tf.world(-290.0, -480.0)
    wx1, wy1 = tf.world(-290.0, 480.0)
    festoon(f.b, wx0, wy0, tf.oz + 252.0, wx1, wy1, tf.oz + 252.0)
    tf.light("bar_light", -60.0, 0.0, 245.0, 40.0, 900.0)
    bump("clubhouse bars")


def lounge_strip(f, rng, z0, accent):
    """Shaded seating along the north edge: two sofas facing the course over coffee
    tables, two cafe tables with parasols, a fire bowl, planters and the name sign."""
    for sx in (-1050.0, -350.0):
        lounge_sofa(f, sx, 880.0, z0, 0.0, accent)
        f.box("coffee_table", "stonedark", sx, 715.0, z0, z0 + 30.0, 130.0, 54.0)
        f.box("coffee_top", "stonewhite", sx, 715.0, z0 + 29.5, z0 + 35.0, 142.0, 62.0)
        f.box("coffee_book", "white", sx - 28.0, 712.0, z0 + 35.0, z0 + 39.0, 34.0, 24.0, yaw=20.0)
        f.cyl("coffee_glass", "glass", sx + 38.0, 706.0, z0 + 35.0, z0 + 47.0, 3.4)
        f.cyl("coffee_glass", "glass", sx + 48.0, 726.0, z0 + 35.0, z0 + 47.0, 3.4)
    cafe_table(f, -1500.0, 760.0, z0, accent)
    cafe_table(f, 480.0, 820.0, z0, accent)
    fire_bowl(f, -700.0, 640.0, z0)
    for ang in (90.0, 210.0, 330.0):   # stone stools round the fire bowl
        px, py = rel(-700.0, 640.0, ang, 115.0, 0.0)
        f.cyl("fire_stool", "stonedark", px, py, z0, z0 + 42.0, 19.0)
        f.cyl("fire_stool_top", "stonewhite", px, py, z0 + 42.0, z0 + 46.0, 20.0)
    for px in (-1200.0, -800.0, -100.0, 600.0):
        low_planter(f, rng, px, 1075.0, z0)
    planter_box(f, rng, -1560.0, 1030.0, z0, yaw=90.0)
    planter_box(f, rng, 920.0, 1030.0, z0, yaw=90.0)
    # double-faced club name sign over the lounge (faces stamped by build_course)
    for sx in (-150.0, 450.0):
        f.cyl("sign_post", "darkmetal", sx, 1028.0, z0, z0 + 155.0, 4.0)
    f.box("sign_panel", "black", 150.0, 1028.0, z0 + 150.0, z0 + 232.0, 760.0, 8.0)
    f.box("sign_glow", "glow_warm", 150.0, 1028.0, z0 + 232.0, z0 + 236.0, 760.0, 10.0)
    for py in (620.0, 1080.0):
        f.cyl("fest_post", "darkmetal", -1620.0, py, z0, z0 + 262.0, 4.0)
        f.box("fest_foot", "darkmetal", -1620.0, py, z0, z0 + 6.0, 20.0, 20.0)
    festoon(f.b, *f.world(-1620.0, 620.0), f.oz + z0 + 256.0, *f.world(-1620.0, 1080.0), f.oz + z0 + 256.0)
    bump("lounge strips")


def putter_rack(f, lx, ly, z0):
    """A putter rack and ball dispenser south of the bar so the course reads playable."""
    for py in (-105.0, 105.0):
        f.box("rack_side", "black", lx, ly + py, z0, z0 + 105.0, 60.0, 10.0)
    f.box("rack_rail", "steel", lx, ly, z0 + 96.0, z0 + 104.0, 8.0, 230.0)
    for i in range(4):
        py = ly - 75.0 + i * 50.0
        f.cyl("putter_shaft", "steel", lx, py, z0 + 4.0, z0 + 118.0, 1.7)
        f.cyl("putter_grip", "black", lx, py, z0 + 96.0, z0 + 122.0, 2.6)
        f.box("putter_head", "black", lx, py, z0, z0 + 7.0, 6.0, 16.0)
    f.box("ball_dispenser", "black", lx, ly + 220.0, z0, z0 + 150.0, 60.0, 80.0)
    f.box("ball_slot", "glow_warm", lx - 32.0, ly + 220.0, z0 + 90.0, z0 + 115.0, 4.0, 56.0)
    f.box("ball_tray", "darkmetal", lx - 62.0, ly + 220.0, z0, z0 + 6.0, 56.0, 110.0)
    for i in range(3):
        f.ell("golf_ball", "white", lx - 62.0, ly + 195.0 + i * 25.0, z0 + 12.0, 4.0, 4.0, 4.0)
    bump("putter racks")


def gate(f, lx, ly, z0, title, mk="neon_cyan"):
    """A lit entrance gate on the south walkway: stone posts, beam, double-faced sign."""
    gf = f.sub(lx, ly, 0.0, z0)
    for sgn in (-1.0, 1.0):
        gf.box("gate_post", "stone", sgn * 150.0, 0.0, 0.0, 272.0, 24.0, 24.0)
        gf.box("gate_post_base", "stonedark", sgn * 150.0, 0.0, 0.0, 12.0, 38.0, 38.0)
        gf.box("gate_post_cap", "stonedark", sgn * 150.0, 0.0, 258.0, 272.0, 34.0, 34.0)
    gf.box("gate_beam", "black", 0.0, 0.0, 270.0, 292.0, 340.0, 14.0)
    gf.box("gate_beam_neon", mk, 0.0, -7.4, 271.0, 275.0, 336.0, 1.2)
    gf.box("gate_sign", "black", 0.0, -4.0, 292.0, 338.0, 300.0, 8.0)
    gf.box("gate_glow", "glow_warm", 0.0, -8.4, 288.0, 292.0, 280.0, 1.2)
    gf.text("gate_name", title, 0.0, -11.0, 315.0, 18.0, (255, 236, 205), yaw=270.0)
    gf.text("gate_name_b", title, 0.0, 2.0, 315.0, 18.0, (255, 236, 205), yaw=90.0)
    gf.boxc("gate_lamp", "bulb_warm", 0.0, 0.0, 266.0, 30.0, 12.0, 14.0)
    gf.light("gate_light", 0.0, 0.0, 256.0, 30.0, 650.0)
    bump("gates")


def totem(f, lx, ly, z0, title):
    """A standing totem with the club name by the gate (faces south and north)."""
    for sx in (-80.0, 80.0):
        f.box("totem_post", "darkmetal", lx + sx, ly, z0, z0 + 280.0, 10.0, 10.0)
    f.box("totem_panel", "black", lx, ly, z0 + 205.0, z0 + 288.0, 220.0, 8.0)
    f.box("totem_glow", "glow_warm", lx, ly, z0 + 288.0, z0 + 292.0, 220.0, 10.0)
    f.text("club_name", title, lx, ly - 7.0, z0 + 247.0, 12.0, (255, 236, 205), yaw=270.0)
    f.text("club_name_b", title, lx, ly + 7.0, z0 + 247.0, 12.0, (255, 236, 205), yaw=90.0)
    bump("totems")


def rail_run(f, ax, ay, bx, by, z0, gap=None, first=True, last=True):
    """One glass balustrade run: posts, a shoe, glass panes and a steel top rail.
    gap is (t0, t1) along the run in cm left open as the deck gate."""
    ln = math.hypot(bx - ax, by - ay)
    if ln < 1.0:
        return
    n = max(1, int(round(ln / 145.0)))
    ux, uy = (bx - ax) / ln, (by - ay) / ln
    pts = [(ax + ux * ln * i / n, ay + uy * ln * i / n) for i in range(n + 1)]
    post_pts = pts if first else pts[1:]
    if not last:
        post_pts = post_pts[:-1]
    for (x, y) in post_pts:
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


def deck_rail(f, hw, hd, z0):
    """Glass balustrade round the deck edge, inset 12 cm, with a gate gap on the south
    run where the entrance lands. Corner posts are placed once (first=False after)."""
    x0, x1 = -hw + 12.0, hw - 12.0
    y0, y1 = -hd + 12.0, hd - 12.0
    ln = x1 - x0
    gt = GATE_X - x0
    gap = (max(0.0, gt - 80.0), min(ln, gt + 80.0))
    rail_run(f, x0, y0, x1, y0, z0, gap=gap)                 # south, with the gate
    rail_run(f, x1, y0, x1, y1, z0, first=False)             # east
    rail_run(f, x1, y1, x0, y1, z0, first=False)             # north
    rail_run(f, x0, y1, x0, y0, z0, first=False, last=False)  # west (both corners already posted)
    bump("deck railings")


def deck_slab(f, w, d, z0):
    """Paver deck over the roof slab: a dark sub-slab, pale pavers with joints, and a
    dark border course at the edge (border tops stand proud of the pavers)."""
    f.box("deck_sub", "stonedark", 0.0, 0.0, z0, z0 + 6.0, w, d)
    nx = max(1, int(round(w / 220.0)))
    ny = max(1, int(round(d / 220.0)))
    pw, pd = w / nx, d / ny
    for i in range(nx):
        for j in range(ny):
            px = -w / 2 + i * pw
            py = -d / 2 + j * pd
            f.box("deck_pave", "pave", px + pw / 2, py + pd / 2, z0 + 6.0, z0 + PZ,
                  pw - 3.0, pd - 3.0)
    bw = 24.0
    f.box("deck_bord", "stonedark", 0.0, -d / 2 + bw / 2, z0 + PZ - 0.5, z0 + PZ + 1.5, w, bw)
    f.box("deck_bord", "stonedark", 0.0, d / 2 - bw / 2, z0 + PZ - 0.5, z0 + PZ + 1.5, w, bw)
    f.box("deck_bord", "stonedark", -w / 2 + bw / 2, 0.0, z0 + PZ - 0.5, z0 + PZ + 1.5, bw, d - 2 * bw)
    f.box("deck_bord", "stonedark", w / 2 - bw / 2, 0.0, z0 + PZ - 0.5, z0 + PZ + 1.5, bw, d - 2 * bw)
    bump("decks")


# ------------------------------------------------------------------ one whole course
def build_course(b, cx, cy, gz, name, bar, area, rng, rot):
    """A rooftop mini-golf course: nine holes west and centre, bar east, lounge north."""
    f = Frame(b, cx, cy, gz, 90.0 if rot else 0.0)
    accent, canvas = ACCENTS[area]
    hw, hd = DECK_W / 2.0, DECK_D / 2.0
    deck_slab(f, DECK_W, DECK_D, 0.0)
    number = 0
    for ri, yc in enumerate(ROWS_Y):
        play_dir = 1 if ri % 2 == 0 else -1
        order = range(3) if ri % 2 == 0 else (2, 1, 0)
        for si in order:
            number += 1
            build_hole(f, rng, number, SEG_CX[si], yc, play_dir, accent)
    deck_rail(f, hw, hd, PZ)
    club_bar(f, rng, 1450.0, BAR_CY, PZ, bar, canvas)
    lounge_strip(f, rng, PZ, canvas)
    # club name on the lounge sign, both faces proud of the panel (south face -y, north +y)
    f.text("club_name", name, 150.0, 1028.0 - 7.0, PZ + 191.0, 26.0, (255, 236, 205), yaw=270.0)
    f.text("club_name_b", name, 150.0, 1028.0 + 7.0, PZ + 191.0, 26.0, (255, 236, 205), yaw=90.0)
    putter_rack(f, 1150.0, -860.0, PZ)
    gate(f, GATE_X, -(hd - 120.0), PZ, "HOLE 1", accent)
    f.box("gate_mat", "stonedark", GATE_X, -975.0, PZ, PZ + 1.6, 320.0, 170.0)
    for py in (-950.0, 620.0):   # a festoon span over the middle of the course
        f.cyl("course_fest_post", "darkmetal", -250.0, py, PZ, PZ + 262.0, 4.0)
        f.box("course_fest_foot", "darkmetal", -250.0, py, PZ, PZ + 6.0, 20.0, 20.0)
    festoon(f.b, *f.world(-250.0, -950.0), f.oz + PZ + 256.0,
            *f.world(-250.0, 620.0), f.oz + PZ + 256.0, sag=55.0)
    totem(f, -780.0, -1050.0, PZ, name)
    bench(f, -1610.0, ROWS_Y[1], PZ, yaw=0.0)
    lantern(f, -1610.0, -950.0, PZ)
    lantern(f, 950.0, -950.0, PZ)
    lantern(f, 950.0, 620.0, PZ)
    planter_box(f, rng, 1570.0, -1080.0, PZ, yaw=90.0)
    f.light("club_light", 1450.0, BAR_CY, PZ + 240.0, 40.0, 950.0)
    f.light("course_light", -250.0, -180.0, PZ + 260.0, 35.0, 1200.0)
    bump("golf courses")


# ------------------------------------------------------------------ roof finding
_IGN = []
DressedBox = None  # filled in run(): [(box, label)] for earlier dressed-roof prefixes


def hidden_actors():
    """Actors the roof traces look through: every actor whose meshes are all hidden
    (earlier jobs hide old pieces and keep their collision on)."""
    out = []
    for a in eas.get_all_level_actors():
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            out.append(a)
    return out


def roof_at(clear, x, y):
    """(top z, label of the actor hit) under (x, y): a downward complex trace past
    World Partition HLOD stand-ins and the hidden actors in _IGN."""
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


def host_key(label, area):
    """The host identity a flat point must match, or None when the surface is not a
    bare east tower roof this job may build on."""
    if area == "pad":
        if label.startswith(("bxet_", "neix_")):
            return ("exact", label)
        return None
    # downtown column A: shopx_ podium roof slabs (job 792's rule) and the real
    # buildings' own rooftop slabs. Generated towx_ towers are not used: their
    # whole-tower mesh has no bare slab a 34 m deck can stand on, and their own
    # bounding box would block every footprint.
    if label.startswith("shopx_"):
        core = label[len("shopx_"):].lower()
        if any(w in core for w in ROOF_EXCLUDE):
            return None
        if ROOF_WORD.search(core):
            return ("exact", label)
        return None
    if label.startswith(REAL_PREFIXES) and ROOF_SURFACE.search(label):
        return ("exact", label)
    return None


def scan_rect(clear, area, name, rect, datum, min_up):
    """Flat roof points on one block, grouped into connected planes (same host actor,
    same height). Returns plane dicts with a bounding box around the traced points."""
    x0, x1, y0, y1 = rect
    pts = {}
    ni = int((x1 - x0) / STEP)
    nj = int((y1 - y0) / STEP)
    for i in range(ni):
        x = x0 + (i + 0.5) * STEP
        for j in range(nj):
            y = y0 + (j + 0.5) * STEP
            z, who = roof_at(clear, x, y)
            if z is None or z < datum + min_up:
                continue
            hk = host_key(who, area)
            if hk is None:
                continue
            good = 0
            for k in range(8):
                a = math.radians(k * 45.0)
                zn, wn = roof_at(clear, x + FLAT_R * math.cos(a), y + FLAT_R * math.sin(a))
                if zn is not None and abs(zn - z) <= FLAT_TOL and host_key(wn, area) == hk:
                    good += 1
            if good < FLAT_NEED:
                continue
            pts[(i, j)] = (x, y, z, who, hk)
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
            _x, _y, z, who, hk = pts[cur]
            for nb in ((ci + 1, cj), (ci - 1, cj), (ci, cj + 1), (ci, cj - 1)):
                if nb in seen or nb not in pts:
                    continue
                _nx, _ny, nz, _nwho, nhk = pts[nb]
                if nhk == hk and abs(nz - z) <= FLAT_TOL:
                    seen.add(nb)
                    stack.append(nb)
        xs = [pts[k][0] for k in comp]
        ys = [pts[k][1] for k in comp]
        zs = sorted(pts[k][2] for k in comp)
        zmed = zs[len(zs) // 2]
        bb = (min(xs) - STEP / 2, max(xs) + STEP / 2, min(ys) - STEP / 2, max(ys) + STEP / 2)
        bw, bh = bb[1] - bb[0], bb[3] - bb[2]
        if not ((bw >= DECK_W + 2 * MARGIN and bh >= DECK_D + 2 * MARGIN) or
                (bw >= DECK_D + 2 * MARGIN and bh >= DECK_W + 2 * MARGIN)):
            continue
        out.append({"label": pts[comp[0]][3], "area": area, "block": name,
                    "z": zmed, "bbox": bb, "area_m2": bw * bh, "npts": len(comp)})
    return out


def search_areas(clear):
    """Every east roof plane that could take a course, largest first."""
    planes = []
    # (a) the east pad (Neon District): SW/SE/NW blocks, never the NE globe block
    try:
        with open(BLOCKS_JSON, encoding="utf-8") as fh:
            data = json.load(fh)
        blocks = data["blocks"]
        lot_z = float(data.get("levels", {}).get("lot_top", -3720.0))
    except Exception as e:  # noqa: BLE001
        log(f"east-pad blocks not loaded ({e}): pad roofs skipped")
        blocks, lot_z = [], -3720.0
    for b in blocks:
        if b["name"] in PAD_SKIP_BLOCKS:
            log(f"pad block {b['name']}: skipped (globe block, job 69)")
            continue
        # keep scan samples half a step inside the block lines; the host filter
        # (bxet_/neix_ only) keeps streets and walks out, and the dense support
        # trace rejects any spot that runs past the roof edge
        rect = (float(b["x0"]) + 300.0, float(b["x1"]) - 300.0,
                float(b["y0"]) + 300.0, float(b["y1"]) - 300.0)
        try:
            planes.extend(scan_rect(clear, "pad", f"pad-{b['name']}", rect, lot_z, ROOF_MIN_PAD))
        except Exception as e:  # noqa: BLE001
            log(f"pad scan of block {b['name']} failed ({e}): skipped")
    # (b) the downtown east skyline: column A blocks (city_plan COLS["A"])
    ax0, ax1 = CP.COLS["A"]
    for row in sorted(CP.ROWS):
        ry0, ry1 = CP.ROWS[row]
        try:
            planes.extend(scan_rect(clear, "downtown", f"A-{row}", (ax0, ax1, ry0, ry1), CP.G, ROOF_MIN_DT))
        except Exception as e:  # noqa: BLE001
            log(f"downtown scan of block A-{row} failed ({e}): skipped")
    planes.sort(key=lambda c: -c["area_m2"])
    log(f"roof planes: {len(planes)}")
    for c in planes[:12]:
        log(f"  plane {c['block']} {c['label']} z {c['z']:.0f} "
            f"bbox {c['bbox'][1] - c['bbox'][0]:.0f}x{c['bbox'][3] - c['bbox'][2]:.0f} ({c['npts']} flat points)")
    return planes


def dressed_near(x0, x1, y0, y1, z):
    """An earlier dressed-roof piece within 4 m of the footprint, or None."""
    if not DressedBox:
        return None
    for (box, label) in DressedBox:
        if box[0] < x1 + MARGIN and x0 - MARGIN < box[1] and box[2] < y1 + MARGIN and y0 - MARGIN < box[3] \
                and box[4] < z + CHECK_H and z < box[5]:
            return label
    return None


def support_ok(clear, cluster, cx, cy, w, d, yaw):
    """Dense trace grid over the deck plus a 2 m ring outside it: every sample must
    land on this host roof actor at the one height, so parapet tops, plant bases,
    dressed decks and slab edges also reject the spot."""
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


def try_spot(clear, cluster, yaw):
    """Centre-out search inside one plane for one validated spot at this orientation.
    Returns ((cx, cy), (fw, fd)) world footprint size, or None."""
    bb = cluster["bbox"]
    rot = int(round(yaw / 90.0)) % 2 == 1
    fw, fd = (DECK_D, DECK_W) if rot else (DECK_W, DECK_D)
    # the 2 m ring outside the deck must also land on the roof, so keep the deck
    # centre at least the ring width inside the traced flat area (the 4 m margin
    # is already guaranteed by the plane size filter in scan_rect)
    cx_lo, cx_hi = bb[0] + fw / 2 + 200.0, bb[1] - fw / 2 - 200.0
    cy_lo, cy_hi = bb[2] + fd / 2 + 200.0, bb[3] - fd / 2 - 200.0
    if cx_hi < cx_lo or cy_hi < cy_lo:
        return None
    mx, my = (bb[0] + bb[1]) / 2.0, (bb[2] + bb[3]) / 2.0
    cands = []
    gx = cx_lo
    while gx <= cx_hi + 1:
        gy = cy_lo
        while gy <= cy_hi + 1:
            cands.append((math.hypot(gx - mx, gy - my), gx, gy))
            gy += 250.0
        gx += 250.0
    cands.sort()
    what = f"course on {cluster['label']} block {cluster['block']}"
    for _dist, gx, gy in cands[:SPOT_TRIES]:
        x0, x1 = gx - fw / 2, gx + fw / 2
        y0, y1 = gy - fd / 2, gy + fd / 2
        if not clear.is_clear(x0, x1, y0, y1, cluster["z"] + 1.0, cluster["z"] + CHECK_H, MARGIN, what):
            continue
        dn = dressed_near(x0, x1, y0, y1, cluster["z"])
        if dn:
            log(f"skip {what}: dressed roof piece {dn} within 4 m")
            continue
        ok, bad = support_ok(clear, cluster, gx, gy, DECK_W, DECK_D, yaw)
        if not ok:
            wx, wy, z, who = bad
            log(f"skip {what}: support fails at ({wx:.0f}, {wy:.0f}) z {z} on {who}")
            continue
        return (gx, gy), (fw, fd)
    return None


# ------------------------------------------------------------------ run
def run():
    global DressedBox
    load_materials()            # before anything is destroyed: a missing asset stops the run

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
    # allow_water=True: the east pad sits inside city_clear's coarse bay-water
    # rectangle (hang_neon precedent); the dense roof traces are the water guard,
    # and downtown column A is dry land either way.
    clear = CC.Clearance(own_prefix=P, allow_water=True, log=log)
    DressedBox = [(b, w) for (b, w) in clear.boxes
                  if b is not None and any(w.startswith(p) for p in DRESSED_PREFIXES)]
    log(f"dressed-roof keep-out boxes: {len(DressedBox)}")

    planes = search_areas(clear)

    built = []           # (what, cx, cy, z)
    used_hosts = set()   # (area, block, host label): one course per host actor per block
    job = Batch()
    for c in planes:
        if len(built) >= MAX_COURSES:
            break
        hkey = (c["area"], c["block"], c["label"])
        if hkey in used_hosts:
            continue
        bw = c["bbox"][1] - c["bbox"][0]
        bh = c["bbox"][3] - c["bbox"][2]
        # try the orientation whose long axis matches the plane's long axis first
        yaws = (90.0, 0.0) if bh > bw else (0.0, 90.0)
        spot = None
        chosen_yaw = yaws[0]
        for yaw in yaws:
            spot = try_spot(clear, c, yaw)
            if spot:
                chosen_yaw = yaw
                break
        if not spot:
            SKIPPED.append(f"{c['label']} block {c['block']}")
            continue
        (cx, cy), (fw, fd) = spot
        if any(math.hypot(cx - bx, cy - by) < MIN_SEP for _w, bx, by, _z in built):
            log(f"skip course on {c['label']}: too close to an earlier course")
            SKIPPED.append(f"{c['label']} spacing")
            continue
        idx = len(built)
        what = f"course {idx} on {c['label']} block {c['block']}"
        if not clear.claim(cx - fw / 2, cx + fw / 2, cy - fd / 2, cy + fd / 2,
                           c["z"] + 1.0, c["z"] + CHECK_H):
            clear.rollback()
            SKIPPED.append(f"{what} claim")
            continue
        saved = dict(COUNT)
        rng = random.Random(SEED + idx * 977)
        cb = Batch()
        try:
            build_course(cb, cx, cy, c["z"], CLUB_NAMES[idx % len(CLUB_NAMES)],
                         BAR_NAMES[idx % len(BAR_NAMES)], c["area"], rng, chosen_yaw == 90.0)
        except Exception as e:  # noqa: BLE001
            log(f"course FAILED on {c['label']} block {c['block']} ({e}); its queued pieces were dropped\n"
                f"{traceback.format_exc()[-1200:]}")
            COUNT.clear()
            COUNT.update(saved)
            SKIPPED.append(f"{what} build")
            continue
        job.merge(cb)
        used_hosts.add(hkey)
        built.append((what, cx, cy, c["z"]))
        log(f"built {what} at ({cx:.0f}, {cy:.0f}, {c['z']:.0f}) yaw {chosen_yaw:.0f} area {c['area']}")

    if not built:
        log("no validated east roof plane: nothing built")
    if built:
        job.flush()
    log(f"courses: {len(built)}; skipped planes/spots: {len(SKIPPED)}")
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
