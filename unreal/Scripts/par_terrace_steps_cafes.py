"""1059. par_terrace_steps_cafes (label prefix ptscx_, folder City/Paradise/StepCafes).

SWARM.md table row 1059, word for word:
    "| 1059 | `par_terrace_steps_cafes` | Terrace step cafes: wide public steps lined with cafes
     and seating looking over the bay | `ptscx_` | `City/Paradise/StepCafes` |  | open |"

Governing rules (RULES.md "City build-out rules" and the SWARM.md paradise-layer add-only
rules, which hold for every family): additions only, never move, hide or delete anything
already built; the only actors destroyed are this job's own `ptscx_` prefix at the start of
the run; own prefix and folder; `city_clear.Clearance` before every piece and claim the box
after; stand on traced ground (`clear.ground(x, y)`), never a guessed height, skip and log
where that finds nothing usable; invented names, no people, no real brands, no browns on
furniture; never Ryan's tower (sites keep clear of the tower-view corridor |y| < 2000) and
clear of the River Walk keep-out, every earlier job's pieces and every boat lane (nothing
stands in the bay: each site ends on dry land landward of the shore edge, with open water
just seaward of its front). Ryan's utopia rule (top of SWARM.md): "We need to remember this
needs to be utopia. Tons of places to hang out like clubs, bars, pubs, lounges rooftop
views (like Athens!) ... This is a virtual world!" Every RULES.md pass holds. No final pass.

What it builds and where (found at run time, nothing guessed in advance): up to two
terraced-step cafe sites on the mainland bay shore (the x 6500 water edge west of the bay,
per tower_city_bay.py WATER_A), each facing east over open water. A site needs continuous
dry traced ground under its 44.2 x 42 m footprint (spread at most 200 cm, frame datum at
the highest sample so nothing floats), open water just seaward of its front, no River Walk
keep-out at any sample, and a clear city_clear footprint box; anything failing is skipped
and logged. The first two candidates that pass, at least 200 m apart and outside the
tower-view corridor, are built. If none passes, nothing is built and the log says so.

Each site (label prefix ptscx_, folder City/Paradise/StepCafes; existing materials and
meshes only, no new assets, nothing hidden, nothing removed except its own prefix):
- a stepped terrace stack of four levels (top terrace, two mid landings, bottom promenade,
  22 cm risers) with three flights of four wide public steps (60 cm treads, 24 m across)
  down the centre, dark nosings, warm LED nosing strips, stepped stone cheeks and fabric
  seat pads on some treads, so the steps themselves are seating looking over the bay;
- six small glass cafe kiosks lining the steps - two on the top terrace back corners and
  two on the side terrace of each mid landing - each with a stone counter and stools facing
  the bay, glass walls with mullions, a dark roof with a lit invented-name fascia, bottle
  shelves and cup stacks inside, a fabric canopy on poles, a menu board and two round
  tables with stools in front;
- seating and planting on every level: built stone-and-slat benches facing the water on
  the landings and promenade, leafy trees in grates at the top corners, palms in stone
  rings at the bottom corners, planter beds with shrubs and flower dots along the back
  parapet and the landing edges;
- festoon strings on poles and globe lamp posts over the terrace and landings, bollard
  lights on the promenade, a name plaque at the front, and shadowless warm point lights
  (four per site; the rest of the night glow is emissive). No people, no real brands,
  no browns.

Safety: the ONLY actors ever destroyed are ptscx_* from a previous run of this script
(destroyed only after every reused material has loaded, so a missing asset leaves a
previous build intact). Nothing existing is moved, hidden, re-materialled or destroyed.
Every footprint passes Clearance.is_clear (allow_water=True: the shore sits inside
city_clear's coarse bay-water rectangles, and the dry-ground plus open-water sampling
above is the real water guard) before a site is queued, and the site box is claimed
afterwards. Built centres keep 200 m apart.

Run in the live editor (PC session only):
    py "Scripts/par_terrace_steps_cafes.py"
Log: par_terrace_steps_cafes.txt next to this script. Safe to re-run.
Units are centimetres, z is up. Bay water z -3750 (tower_city_bay.WZ).
Local frame per site: origin at the terrace back-centre on the traced ground, +lx east
toward the water, +ly along the shore, lz up from the ground.
Model: Muse Spark 1.1
"""

import math
import os
import random
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else None
if HERE and HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import rw_keepout as RWK  # noqa: E402

P = "ptscx_"
FOLDER = "City/Paradise/StepCafes"

WZ = -3750.0                       # bay water surface
MAX_SITES = 2
MIN_SEP = 20000.0                  # built centres keep this far apart (cm)
MAX_SPREAD = 200.0                 # max traced ground spread under a site (cm)
VIEW_Y = 2000.0                    # Ryan's tower-view corridor half-width: no site with |y| below this
SHORE_X = 6500.0                   # mainland water edge (tower_city_bay WATER_A)
SITE_W = 4200.0                    # site width along the shore (cm)
STAIR_W = 2400.0                   # central public-step width (cm)
RISE = 22.0
TREAD = 60.0
FLIGHT_STEPS = 4
N_FLIGHTS = 3
TOP_H = N_FLIGHTS * FLIGHT_STEPS * RISE   # top terrace top over the frame datum (264 cm)

# Level layout along lx (cm), back to front. Level tops step down by 4 risers per flight.
TOP_D = 1300.0                     # top terrace depth: lx 0 .. TOP_D, top TOP_H
LAND_D = 900.0                     # each mid landing depth
BOT_D = 600.0                      # bottom promenade depth
FLIGHT_D = FLIGHT_STEPS * TREAD    # one flight's run (240 cm)

L1_X0 = TOP_D + FLIGHT_D                       # 1540
L1_TOP = TOP_H - FLIGHT_STEPS * RISE           # 176
L2_X0 = L1_X0 + LAND_D + FLIGHT_D              # 2680
L2_TOP = L1_TOP - FLIGHT_STEPS * RISE          # 88
BOT_X0 = L2_X0 + LAND_D + FLIGHT_D             # 3820
SITE_D = BOT_X0 + BOT_D                        # 4420

# Candidate shore positions (y along the water edge); the tower-view corridor
# (|y| < VIEW_Y) is excluded in evaluate_candidate.
CANDIDATE_YS = (-8200.0, -7400.0, -6600.0, -5800.0, -5000.0, -4200.0, -3400.0,
                2600.0, 3400.0, 4200.0, 5000.0, 5800.0)

SITE_NAMES = ["HALCYON TERRACE", "DUSKLEDGE STEPS"]
CAFE_NAMES = [
    ["TERRAZZA NOVE", "SALT LEDGE CAFE", "EMBER STEP", "DUNE CUP", "GULLWING KIOSK", "COASTAL CRUMB"],
    ["LUMEN STEPS CAFE", "FOAM & FABLE", "TIERRAZUL", "BRINE ROAST", "SKYLINE TREAD", "HARBOR NINE"],
]
ACCENTS = ["fabric_sage", "fabric_navy"]

PD = "/Game/Bay/ParkDetail/"
BAY = "/Game/Bay/"
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
SFM = SF + "MI/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
# Existing materials only, first choice first (the set used by par_waterfront_steps and
# par_street_cafes). Every path was checked under unreal/Content on this branch. A key with
# no loadable path stops the run before anything is destroyed (RULES checklist item 8).
MATS = {
    "white": [PLZ + "M_PLZ_White", SF + "M_SF_StoneLight"],
    "stonewhite": [BAY + "MI_Bay_StoneWhite", PLZ + "M_PLZ_White"],
    "stone": [PLZ + "M_PLZ_Stone", SF + "M_SF_StoneLight"],
    "stonelight": [SF + "M_SF_StoneLight", PLZ + "M_PLZ_Stone"],
    "concrete": [PLZ + "M_PLZ_Concrete", PLZ + "M_PLZ_Stone"],
    "pave": [PD + "MI_ParkX_Pave", LX + "M_Lifex_PaverField", SFM + "MI_SF_Paving"],
    "darkstone": [RB + "M_RB_DarkStone", PLZ + "M_PLZ_StoneDark"],
    "black": [PLZ + "M_PLZ_Black", SF + "M_SF_BlackMetal"],
    "blackmetal": [SF + "M_SF_BlackMetal", PLZ + "M_PLZ_DarkMetal"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", SF + "M_SF_BlackMetal"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass", SFM + "MI_SF_Glass"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm", SG + "M_SGN_GlowWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber", LX + "M_Lifex_BulbWarm"],
    "glow_warm": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "fabric_cream": [LX + "M_Lifex_UmbCream", SFM + "MI_SF_AwningCream"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy", LX + "M_Lifex_UmbSage"],
    "fabric_sage": [LX + "M_Lifex_UmbSage", LX + "M_Lifex_UmbCream"],
    "awning_teal": [LX + "M_Lifex_AwningTeal", LX + "M_Lifex_UmbSage"],
    "planter": [LX + "M_Lifex_PlanterStone", SFM + "MI_SF_PaleStone"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "trunk": [PLZ + "M_PLZ_Trunk", LX + "M_Lifex_PlanterStone"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA", LX + "M_Lifex_Leaf"],
    "leaf2": [PD + "MI_ParkX_Leaf_lime", LX + "M_Lifex_LeafA"],
    "bloom": [PD + "M_ParkX_Bloom", LX + "M_Lifex_FlowerWhite"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "bench_slat": [PD + "M_ParkX_BenchSlat", LX + "M_Lifex_TableTop"],
    "bench_metal": [PD + "M_ParkX_BlackMetal", SF + "M_SF_BlackMetal"],
}
# Optional real meshes (par_waterfront_steps' set). A missing one only drops that piece to
# its built fallback; it never stops the run.
MESHES = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
}
TEXT_MATS = [SF + "M_SF_Text", SF + "M_SF_TextNeon"]

LOG = []
COUNT = {}
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

M = {}
MESH_PATH = {}          # optional mesh key -> path (only the meshes that loaded)
TEXT_MAT = [None]


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only. A key with nothing loadable stops the run before anything
    is destroyed (RULES checklist item 8)."""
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
    for path in (CUBE, CYL, SPHERE):
        if unreal.load_asset(path) is None:
            raise RuntimeError(f"missing engine mesh (should always exist): {path}")
    for key, path in MESHES.items():
        if eal.does_asset_exist(path) and unreal.load_asset(path) is not None:
            MESH_PATH[key] = path
        else:
            log(f"optional mesh {key}: {path} missing; the built fallback is used")
    for path in TEXT_MATS:
        if eal.does_asset_exist(path):
            TEXT_MAT[0] = unreal.load_asset(path)
            if TEXT_MAT[0] is not None:
                break
    if TEXT_MAT[0] is None:
        raise RuntimeError(f"no existing text material (tried {', '.join(TEXT_MATS)})")
    log(f"materials: {len(M)} existing materials loaded, none created; "
        f"optional meshes: {', '.join(sorted(MESH_PATH)) or 'none'}")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        raise RuntimeError(f"mesh {mesh} did not load for {label}")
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM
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
    comp.add_instances(transforms, False, True)
    a.set_actor_label(label if label.startswith(P) else P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glow", "bulb", "glass", "wire", "bloom", "flower")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    NOTE: box/cyl/ell take CENTRE positions and full sizes (engine-centred 100 cm
    shapes); Frame.box/cyl below take bottom/top heights. They must not be mixed up."""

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
        self._put(label, CYL, mk, xform(x, y, zc, yaw, pitch, roll, r / 50.0, ry / 50.0,
                                                  length / 100.0))

    def ell(self, label, mk, x, y, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, zc, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, key, x, y, z, yaw, scale, sy=None, sz=None, mk=None):
        """A kit mesh instance in world coords (z is the mesh origin height)."""
        if key not in MESH_PATH:
            return False
        sy = scale if sy is None else sy
        sz = scale if sz is None else sz
        self._put(label, MESH_PATH[key], mk, xform(x, y, z, yaw, 0.0, 0.0, scale, sy, sz))
        return True

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def snapshot(self):
        return {k: len(v) for k, v in self.q.items()}

    def rollback(self, snap):
        for k in list(self.q):
            if k not in snap:
                del self.q[k]
            else:
                del self.q[k][snap[k]:]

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


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces
    (0 faces +x, 90 faces +y)."""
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
    try:
        c.set_editor_property("text_material", TEXT_MAT[0])
    except Exception as e:  # noqa: BLE001
        log(f"  text material not set for {label}: {e}")
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(label if label.startswith(P) else P + label)
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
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
    a.set_actor_label(label if label.startswith(P) else P + label)
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward (toward the water), ly left, z up from oz.
    box/cyl take local bottom/top heights (z0..z1); boxc/cylc/rod take a centre
    height. Sizes sx (local x) and sy (local y) are full sizes in cm."""

    def __init__(self, b, ox, oy, yaw=0.0, oz=0.0):
        self.b, self.ox, self.oy, self.yaw, self.oz = b, ox, oy, yaw, oz

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred at (lx, ly, zc): pitch 90 lays it along local x,
        roll 90 along local y."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def mesh(self, label, key, lx, ly, zc, yaw=0.0, scale=1.0, sy=None, sz=None, mk=None):
        x, y = self.world(lx, ly)
        return self.b.mesh(label, key, x, y, self.oz + zc, self.yaw + yaw, scale, sy=sy, sz=sz, mk=mk)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, dz=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.yaw + yaw, self.oz + dz)


# ------------------------------------------------------------------ small builders
def festoon(b, p0, p1, sag=70.0, step=260.0):
    """A sagging wire with warm bulbs between two world points (above head height)."""
    ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
                    p0[2] + (p1[2] - p0[2]) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        hl = math.hypot(dx, dy)
        if hl < 0.5:
            continue
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, hl))
        b.box("fest_wire", "black", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, dz), 1.0, 1.0, yaw, pitch)
    for i, p in enumerate(pts[1:-1]):
        b.cyl("fest_holder", "black", p[0], p[1], p[2] - 0.25, 3.5, 1.2)
        b.ell("fest_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 7.0,
              3.6, 3.6, 5.0)
    bump("festoon spans")


def stool(f, lx, ly, z0, mk, face=-1.0):
    """A bar stool: fabric seat, steel post, disc foot, low backrest behind the
    sitter. face -1 sits facing local -lx (backrest on the +lx side); face +1 the
    other way round."""
    f.cyl("stool_seat", mk, lx, ly, z0 + 62.0, z0 + 70.0, 24.0)
    f.cyl("stool_post", "steel", lx, ly, z0 + 6.0, z0 + 62.0, 4.0)
    f.cyl("stool_foot", "steel", lx, ly, z0, z0 + 6.0, 19.0)
    f.box("stool_back", mk, lx - face * 26.0, ly, z0 + 70.0, z0 + 104.0, 6.0, 44.0)
    bump("stools")


def bench(f, lx, ly, z0):
    """A built stone-and-slat bench facing local +lx (the bay): two stone end legs,
    three dark seat slats, a tilted back slab on two steel posts. 210 cm long."""
    bf = f.sub(lx, ly, 0.0, z0)
    for sy in (-88.0, 88.0):
        bf.box("bench_leg", "stone", 0.0, sy, 0.0, 42.0, 48.0, 16.0)
    for k in range(3):
        bf.box("bench_slat", "bench_slat", -14.0 + k * 14.0, 0.0, 42.0, 49.0, 11.0, 210.0)
    for sy in (-88.0, 88.0):
        bf.cyl("bench_post", "bench_metal", -24.0, sy, 42.0, 92.0, 3.5)
    bf.boxc("bench_back", "bench_slat", -27.0, 0.0, 78.0, 6.0, 210.0, 52.0, pitch=-10.0)
    bf.box("bench_footrail", "bench_metal", 20.0, 0.0, 8.0, 13.0, 5.0, 190.0)
    bump("benches")


def palm_at(f, rng, lx, ly, z0, scale=None):
    """A palm in a low round stone planter ring, with a shrub at its foot. The real
    palm/shrub meshes when they load; a built trunk-and-crown palm otherwise."""
    s = scale or rng.uniform(0.95, 1.25)
    f.cyl("palm_ring", "planter", lx, ly, z0, z0 + 16.0, 78.0)
    f.cyl("palm_soil", "soil", lx, ly, z0 + 16.0, z0 + 20.0, 66.0)
    if f.mesh("palm", "palm", lx, ly, z0 + 18.0, rng.uniform(0.0, 360.0), s):
        if not f.mesh("shrub", "shrub", lx + 105.0, ly + 40.0, z0, rng.uniform(0.0, 360.0),
                      rng.uniform(0.55, 0.75)):
            f.ell("shrub", "leaf", lx + 105.0, ly + 40.0, z0 + 55.0, 62.0, 62.0, 55.0)
    else:
        f.cyl("palm_trunk", "trunk", lx, ly, z0 + 18.0, z0 + 330.0 * s, 10.0 * s)
        for k in range(6):
            a = 60.0 * k + rng.uniform(-12.0, 12.0)
            cx, cy = rel(0.0, 0.0, a, 95.0 * s, 0.0)
            wx, wy = f.world(lx + cx, ly + cy)
            f.b.box("palm_frond", "leaf" if k % 2 else "leaf2", wx, wy,
                    f.oz + z0 + 345.0 * s, 190.0 * s, 30.0 * s, 4.0, yaw=f.yaw + a, pitch=-32.0)
        f.ell("palm_crown", "leaf2", lx, ly, z0 + 322.0 * s, 42.0 * s, 42.0 * s, 36.0 * s)
    bump("palms")


def shrub_at(f, rng, lx, ly, z0, scale=0.8):
    if not f.mesh("shrub", "shrub", lx, ly, z0, rng.uniform(0.0, 360.0),
                  scale * rng.uniform(0.9, 1.15)):
        f.ell("shrub", "leaf", lx, ly, z0 + 52.0, 58.0, 58.0, 52.0)
    bump("shrubs")


def flower_dot(f, rng, lx, ly, z0):
    mk = rng.choice(("bloom", "flower_white", "flower_red", "flower_gold"))
    f.ell("flower", mk, lx, ly, z0 + 7.0, 9.0, 9.0, 7.0)
    bump("flower dots")


def leaf_tree(f, rng, lx, ly, z0, scale=None):
    """A small leafy tree in a round stone grate: trunk, limbs and a crown of leaf blobs."""
    s = scale or rng.uniform(0.9, 1.2)
    f.cyl("tree_grate", "darkmetal", lx, ly, z0, z0 + 8.0, 78.0)
    f.cyl("tree_soil", "soil", lx, ly, z0 + 8.0, z0 + 12.0, 66.0)
    f.cyl("tree_trunk", "trunk", lx, ly, z0 + 12.0, z0 + 190.0 * s, 11.0 * s)
    for a in (30.0, 150.0, 270.0):
        cx, cy = rel(0.0, 0.0, a, 55.0 * s, 0.0)
        wx, wy = f.world(lx + cx, ly + cy)
        f.b.box("tree_limb", "trunk", wx, wy, f.oz + z0 + 150.0 * s, 7.0 * s, 7.0 * s,
                90.0 * s, yaw=f.yaw + a, pitch=-28.0)
    for k in range(6):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(30.0, 95.0) * s
        cx, cy = rel(0.0, 0.0, a, rr, rng.uniform(-30.0, 30.0))
        wx, wy = f.world(lx + cx, ly + cy)
        f.b.ell("tree_crown", "leaf" if k % 2 == 0 else "leaf2", wx, wy,
                f.oz + z0 + rng.uniform(210.0, 300.0) * s,
                rng.uniform(55.0, 85.0) * s, rng.uniform(50.0, 75.0) * s,
                rng.uniform(45.0, 65.0) * s, yaw=rng.uniform(0.0, 180.0))
    bump("trees")


def planter_bed(f, rng, lx, ly, z0, sx, sy):
    """A low stone planter with soil, shrubs and flower dots (no two surfaces coplanar).
    Shrubs run along the longer side."""
    f.box("plant_wall", "planter", lx, ly, z0, z0 + 42.0, sx, sy)
    f.box("plant_soil", "soil", lx, ly, z0 + 42.0, z0 + 48.0, sx - 24.0, sy - 24.0)
    if sx >= sy:
        n = max(1, int(sx / 220.0))
        for i in range(n):
            px = lx - sx / 2.0 + (i + 0.5) * (sx / n)
            shrub_at(f, rng, px, ly, z0 + 48.0, scale=rng.uniform(0.7, 0.95))
            flower_dot(f, rng, px + 70.0, ly + 20.0, z0 + 48.0)
    else:
        n = max(1, int(sy / 220.0))
        for i in range(n):
            py = ly - sy / 2.0 + (i + 0.5) * (sy / n)
            shrub_at(f, rng, lx, py, z0 + 48.0, scale=rng.uniform(0.7, 0.95))
            flower_dot(f, rng, lx + 20.0, py + 70.0, z0 + 48.0)
    bump("planter beds")


def lamp_post(f, tag, lx, ly, z0, h=420.0):
    """A globe lamp post: stone foot, dark pole, warm emissive globe."""
    f.cyl(f"{tag}lamp_base", "stone", lx, ly, z0, z0 + 14.0, 17.0)
    f.cyl(f"{tag}lamp_pole", "blackmetal", lx, ly, z0 + 14.0, z0 + h, 5.0)
    f.cyl(f"{tag}lamp_collar", "brass", lx, ly, z0 + h - 8.0, z0 + h, 8.0)
    f.ell(f"{tag}lamp_globe", "bulb_warm", lx, ly, z0 + h + 16.0, 15.0, 15.0, 17.0)
    f.cyl(f"{tag}lamp_cap", "blackmetal", lx, ly, z0 + h + 32.0, z0 + h + 38.0, 6.0)
    bump("lamp posts")


def bollard(f, tag, lx, ly, z0):
    """A short dark bollard with a warm lit cap."""
    f.cyl(f"{tag}bol_base", "darkmetal", lx, ly, z0, z0 + 62.0, 9.0)
    f.cyl(f"{tag}bol_cap", "bulb_warm", lx, ly, z0 + 62.0, z0 + 70.0, 9.5)
    bump("bollards")


# ------------------------------------------------------------------ the cafe kiosk
def cafe(bt, f, rng, tag, cx, cy, z0, name, accent):
    """One small glass cafe kiosk lining the steps (origin at its platform centre-ish,
    z0 at the level top): stone platform, counter with stools facing the bay, glass
    kiosk with roof and lit fascia, bottle shelves and cups inside, menu board, fabric
    canopy on poles, two round tables with stools in front on the platform."""
    cf = f.sub(cx, cy, 0.0, z0)
    # platform lx -330..560, ly +-320 (centre offset +115 in lx)
    cf.box(f"{tag}cafe_plat", "stonelight", 115.0, 0.0, 0.0, 12.0, 890.0, 640.0)
    cf.box(f"{tag}cafe_plat_edge", "stone", 555.0, 0.0, 0.0, 12.0, 10.0, 640.0)
    # counter at the water side, stools facing back toward the kiosk (-lx)
    cf.box(f"{tag}cafe_counter", "stonewhite", 230.0, 0.0, 12.0, 102.0, 70.0, 440.0)
    cf.box(f"{tag}cafe_ctop", "black", 230.0, 0.0, 102.0, 110.0, 85.0, 460.0)
    cf.box(f"{tag}cafe_cled", "bulb_warm", 268.0, 0.0, 94.0, 100.0, 6.0, 400.0)
    cf.rod(f"{tag}cafe_rail", "brass", 288.0, 0.0, 44.0, 440.0, 3.0, roll=90.0)
    for sy in (-140.0, 0.0, 140.0):
        stool(cf, 360.0, sy, 12.0, accent)
    # glass kiosk: corner posts, glass back and sides with mullions, dark roof
    for px in (-260.0, 140.0):
        for py in (-240.0, 240.0):
            cf.box(f"{tag}cafe_post", "blackmetal", px, py, 12.0, 252.0, 10.0, 10.0)
    cf.box(f"{tag}cafe_glass_b", "glass", -260.0, 0.0, 12.0, 252.0, 4.0, 480.0)
    for sgn in (-1.0, 1.0):
        cf.box(f"{tag}cafe_glass_s", "glass", -60.0, sgn * 240.0, 12.0, 252.0, 400.0, 4.0)
        for off in (-150.0, -50.0, 50.0):
            cf.box(f"{tag}cafe_mull", "blackmetal", off, sgn * 240.0, 12.0, 252.0, 8.0, 10.0)
    for off in (-160.0, 0.0, 160.0):
        cf.box(f"{tag}cafe_mull", "blackmetal", -260.0, off, 12.0, 252.0, 10.0, 8.0)
    cf.box(f"{tag}cafe_roof", "black", -55.0, 0.0, 252.0, 268.0, 500.0, 560.0)
    cf.box(f"{tag}cafe_fascia", "black", 202.0, 0.0, 210.0, 268.0, 8.0, 540.0)
    cf.box(f"{tag}cafe_fascia_led", "bulb_warm", 194.0, 0.0, 202.0, 210.0, 6.0, 480.0)
    cf.text(f"{tag}cafe_name", name, 210.0, 0.0, 239.0, 27.0, (255, 236, 205), yaw=0.0)
    cf.box(f"{tag}cafe_roof_led", "bulb_warm", 140.0, 0.0, 244.0, 252.0, 6.0, 500.0)
    # inside: back counter, worktop bottles, shelves with bottles, cup stacks
    cf.box(f"{tag}cafe_back", "darkmetal", -210.0, 0.0, 12.0, 102.0, 50.0, 420.0)
    cf.box(f"{tag}cafe_bwork", "stonewhite", -210.0, 0.0, 102.0, 110.0, 62.0, 440.0)
    for i in range(9):
        by = -176.0 + i * 44.0
        cf.cyl(f"{tag}cafe_bottle", "bottle" if i % 3 else "glass", -210.0, by, 110.5, 134.5, 4.5)
    for zi in (140.0, 184.0):
        cf.box(f"{tag}cafe_shelf", "darkmetal", -238.0, 0.0, zi, zi + 6.0, 30.0, 420.0)
        for i in range(9):
            by = -176.0 + i * 44.0 + (22.0 if int(zi) % 2 else 0.0)
            cf.cyl(f"{tag}cafe_bottle", "glass" if (i + int(zi)) % 3 else "bottle",
                   -238.0, by, zi + 6.5, zi + 30.5, 4.5)
    for i in range(3):
        cf.cyl(f"{tag}cafe_cup", "fabric_cream", -170.0, -120.0 + i * 44.0, 110.0, 122.0, 7.0)
    # menu board beside the counter, facing the bay (+lx)
    mside = 1.0 if cy < 0.0 else -1.0
    cf.box(f"{tag}cafe_menu", "glow_warm", 300.0, mside * 285.0, 12.0, 102.0, 5.0, 130.0)
    cf.box(f"{tag}cafe_menu_leg", "blackmetal", 300.0, mside * 285.0, 0.0, 12.0, 26.0, 140.0)
    cf.text(f"{tag}cafe_menu_text", "COFFEE CAKES", 306.0, mside * 285.0, 57.0, 12.0,
            (60, 38, 20), yaw=0.0)
    # flat fabric canopy over the counter and stools on two poles, LED under its front edge
    for py in (-260.0, 260.0):
        cf.cyl(f"{tag}cafe_awpole", "blackmetal", 490.0, py, 12.0, 250.0, 4.0)
    cf.box(f"{tag}cafe_canopy", accent, 315.0, 0.0, 244.0, 250.0, 380.0, 560.0)
    cf.box(f"{tag}cafe_canopy_led", "bulb_warm", 503.0, 0.0, 238.0, 244.0, 6.0, 520.0)
    cf.box(f"{tag}cafe_awval", accent, 508.0, 0.0, 220.0, 244.0, 6.0, 560.0)
    # two round tables with stools in front of the kiosk (on the platform)
    for ty in (-170.0, 170.0):
        tf = cf.sub(470.0, ty, 0.0, 12.0)
        tf.cyl(f"{tag}table_top", "stonewhite", 0.0, 0.0, 100.0, 106.0, 55.0)
        tf.cyl(f"{tag}table_ped", "steel", 0.0, 0.0, 0.0, 100.0, 5.0)
        tf.cyl(f"{tag}table_foot", "steel", 0.0, 0.0, 0.0, 6.0, 28.0)
        for a in (90.0, 210.0, 330.0):
            sx, sy = rel(0.0, 0.0, a, 105.0, 0.0)
            stool(tf, sx, sy, 0.0, accent, face=1.0 if a == 90.0 else -1.0)
    bump("cafes")


# ------------------------------------------------------------------ level builders
def pave_level(f, tag, x0, x1, top, full_width=True):
    """One level block: buried mass, paver deck on top, front retaining face."""
    depth = x1 - x0
    f.box(f"{tag}mass", "concrete", (x0 + x1) / 2.0, 0.0, -280.0, top - 5.0, depth, SITE_W)
    nx = max(1, int(round(depth / 110.0)))
    ny = max(1, int(round(SITE_W / 110.0)))
    for i in range(nx):
        for j in range(ny):
            f.boxc(f"{tag}paver", "pave", x0 + (i + 0.5) * (depth / nx),
                   -SITE_W / 2.0 + (j + 0.5) * (SITE_W / ny),
                   top - 2.5, depth / nx - 2.0, SITE_W / ny - 2.0, 5.0)
    f.box(f"{tag}front_face", "stone", x1 - 10.0, 0.0, top - 120.0, top - 5.0, 24.0, SITE_W)
    bump("levels")


def parapet(f, tag, lx, ly, z0, length, along_y=True):
    """A low stone parapet with a dark cap. along_y: runs along the shore (ly)."""
    if along_y:
        f.box(f"{tag}par", "stonewhite", lx, ly, z0, z0 + 55.0, 24.0, length)
        f.box(f"{tag}par_cap", "darkmetal", lx, ly, z0 + 55.0, z0 + 63.0, 32.0, length + 8.0)
    else:
        f.box(f"{tag}par", "stonewhite", lx, ly, z0, z0 + 55.0, length, 24.0)
        f.box(f"{tag}par_cap", "darkmetal", lx, ly, z0 + 55.0, z0 + 63.0, length + 8.0, 32.0)


def flight(f, tag, x0, top0, accent, pads=()):
    """Four wide public steps from level top0 down by RISE each, central width, with
    dark nosings, LED nosing strips, stepped cheeks and optional fabric seat pads."""
    for i in range(FLIGHT_STEPS):
        top = top0 - RISE * (i + 1)
        xc = x0 + TREAD * (i + 0.5)
        f.box(f"{tag}step", "stone", xc, 0.0, top - RISE - 260.0, top, TREAD, STAIR_W)
        f.box(f"{tag}step_nose", "darkstone", x0 + TREAD * (i + 1) - 12.5, 0.0,
              top - 6.0, top + 1.5, 25.0, STAIR_W)
        f.box(f"{tag}step_led", "bulb_warm", x0 + TREAD * (i + 1) - 12.5, 0.0,
              top + 1.5, top + 6.5, 8.0, STAIR_W - 320.0)
        for sgn in (-1.0, 1.0):
            f.box(f"{tag}cheek", "stone", xc, sgn * (STAIR_W / 2.0 + 40.0),
                  top - RISE - 260.0, top, TREAD, 80.0)
    for si, ly0 in pads:
        top = top0 - RISE * (si + 1)
        f.boxc(f"{tag}pad", accent, x0 + TREAD * (si + 0.5), ly0, top + 6.0, 54.0, 110.0, 12.0)
    bump("flights")
    bump("steps", FLIGHT_STEPS)
    bump("seat pads", len(pads))


# ------------------------------------------------------------------ the site
def build_site(bt, plan, idx, names, accent):
    """One terrace-step cafe site in the site frame of plan: origin at the terrace
    back-centre on the traced ground (the frame oz), +lx toward the water."""
    tag = f"s{idx + 1}_"
    seed = (int(round(plan["ox"])) * 73856093 ^ int(round(plan["oy"])) * 19349663) & 0x7FFFFFFF
    rng = random.Random(seed)
    f = Frame(bt, plan["ox"], plan["oy"], plan["yaw"], plan["G"])
    T = TOP_H                     # top terrace top, local z
    side_ly = STAIR_W / 2.0 + 450.0     # 1650: cafe side-terrace centres
    lamp_ly = SITE_W / 2.0 - 70.0       # 2030: lamp line, clear of the cafe platforms

    # foundations under the back and front edges (buried skirts)
    f.box(f"{tag}found_b", "stone", 40.0, 0.0, -280.0, -100.0, 120.0, SITE_W + 240.0)
    f.box(f"{tag}found_f", "stone", SITE_D - 40.0, 0.0, -280.0, -100.0, 120.0, SITE_W + 240.0)

    # four levels, each a solid block stepping down toward the bay
    pave_level(f, tag + "top", 0.0, TOP_D, T)
    pave_level(f, tag + "l1", L1_X0, L1_X0 + LAND_D, L1_TOP)
    pave_level(f, tag + "l2", L2_X0, L2_X0 + LAND_D, L2_TOP)
    pave_level(f, tag + "bot", BOT_X0, SITE_D, 0.0)

    # parapets: back and sides of the top terrace, outer edges of the landings
    parapet(f, tag + "bk", 12.0, 0.0, T, SITE_W, along_y=True)
    for sgn in (-1.0, 1.0):
        parapet(f, tag + "ts", TOP_D / 2.0, sgn * (SITE_W / 2.0 - 12.0), T, TOP_D, along_y=False)
        parapet(f, tag + "l1s", L1_X0 + LAND_D / 2.0, sgn * (SITE_W / 2.0 - 12.0), L1_TOP,
                LAND_D, along_y=False)
        parapet(f, tag + "l2s", L2_X0 + LAND_D / 2.0, sgn * (SITE_W / 2.0 - 12.0), L2_TOP,
                LAND_D, along_y=False)
    # bottom promenade front parapet in two runs, centre left open to the shore path
    for sgn in (-1.0, 1.0):
        seg_c = sgn * (STAIR_W / 2.0 + (SITE_W - STAIR_W) / 4.0)
        parapet(f, tag + "bf", SITE_D - 12.0, seg_c, 0.0, (SITE_W - STAIR_W) / 2.0, along_y=True)
    bump("parapets")

    # the three public flights down the centre, with seat pads on two treads each
    flight(f, tag + "fa_", TOP_D, T, accent,
           pads=((1, -700.0), (1, 0.0), (1, 700.0), (3, -350.0), (3, 350.0)))
    flight(f, tag + "fb_", L1_X0 + LAND_D, L1_TOP, accent,
           pads=((1, -700.0), (1, 0.0), (1, 700.0), (3, -350.0), (3, 350.0)))
    flight(f, tag + "fc_", L2_X0 + LAND_D, L2_TOP, accent,
           pads=((1, -700.0), (1, 0.0), (1, 700.0), (3, -350.0), (3, 350.0)))

    # six cafes lining the steps: two on the top terrace, two on each mid landing
    cafe(bt, f, rng, tag + "a_", 550.0, -side_ly, T, names[0], accent)
    cafe(bt, f, rng, tag + "b_", 550.0, side_ly, T, names[1], accent)
    l1_cx = L1_X0 + 340.0            # platform lx 1550..2440, flush with the landing front
    cafe(bt, f, rng, tag + "c_", l1_cx, -side_ly, L1_TOP, names[2], accent)
    cafe(bt, f, rng, tag + "d_", l1_cx, side_ly, L1_TOP, names[3], accent)
    l2_cx = L2_X0 + 340.0
    cafe(bt, f, rng, tag + "e_", l2_cx, -side_ly, L2_TOP, names[4], accent)
    cafe(bt, f, rng, tag + "f_", l2_cx, side_ly, L2_TOP, names[5], accent)

    # seating on the landings and promenade, facing the bay
    bench(f, L1_X0 + 140.0, -700.0, L1_TOP)
    bench(f, L1_X0 + 140.0, 700.0, L1_TOP)
    bench(f, L2_X0 + 140.0, -700.0, L2_TOP)
    bench(f, L2_X0 + 140.0, 700.0, L2_TOP)
    bench(f, BOT_X0 + 140.0, -1200.0, 0.0)
    bench(f, BOT_X0 + 140.0, 0.0, 0.0)
    bench(f, BOT_X0 + 140.0, 1200.0, 0.0)

    # planting: trees at the top back corners, palms at the bottom front corners,
    # planter beds along the back parapet and the landing fronts
    leaf_tree(f, rng, 140.0, -1980.0, T, scale=0.95)
    leaf_tree(f, rng, 140.0, 1980.0, T, scale=1.05)
    palm_at(f, rng, SITE_D - 160.0, -1750.0, 0.0, scale=1.0)
    palm_at(f, rng, SITE_D - 160.0, 1750.0, 0.0, scale=1.15)
    palm_at(f, rng, L1_X0 + LAND_D - 90.0, -1150.0, L1_TOP, scale=0.9)
    palm_at(f, rng, L2_X0 + LAND_D - 90.0, 1150.0, L2_TOP, scale=0.9)
    planter_bed(f, rng, 120.0, 0.0, T, 160.0, 1500.0)
    planter_bed(f, rng, L1_X0 + 80.0, 0.0, L1_TOP, 160.0, 1100.0)
    planter_bed(f, rng, L2_X0 + 80.0, 0.0, L2_TOP, 160.0, 1100.0)

    # lamps at the front corners of each level, bollards along the promenade front
    for (lx, lz) in ((TOP_D - 120.0, T), (L1_X0 + LAND_D - 100.0, L1_TOP),
                     (L2_X0 + LAND_D - 100.0, L2_TOP), (SITE_D - 160.0, 0.0)):
        lamp_post(f, tag, lx, -lamp_ly, lz)
        lamp_post(f, tag, lx, lamp_ly, lz)
    for ly in (-1700.0, -600.0, 600.0, 1700.0):
        bollard(f, tag, SITE_D - 70.0, ly, 0.0)

    # site name plaque at the open centre of the promenade front, facing the landings
    f.box(f"{tag}plaque_l", "blackmetal", SITE_D - 90.0, -90.0, 0.0, 64.0, 8.0, 8.0)
    f.box(f"{tag}plaque_r", "blackmetal", SITE_D - 90.0, 90.0, 0.0, 64.0, 8.0, 8.0)
    f.box(f"{tag}plaque", "black", SITE_D - 90.0, 0.0, 64.0, 124.0, 6.0, 200.0)
    f.text(f"{tag}site_name", SITE_NAMES[min(idx, len(SITE_NAMES) - 1)], SITE_D - 96.0, 0.0, 94.0,
           24.0, (255, 236, 205), yaw=180.0)

    # festoon strings: across the top terrace front, down both sides over the cafes,
    # and across the promenade front
    def top_point(lx, ly, z):
        x, y = f.world(lx, ly)
        return (x, y, f.oz + z)

    tf_l = top_point(TOP_D - 120.0, -lamp_ly, T + 436.0)
    tf_r = top_point(TOP_D - 120.0, lamp_ly, T + 436.0)
    l1_l = top_point(L1_X0 + LAND_D - 100.0, -lamp_ly, L1_TOP + 436.0)
    l1_r = top_point(L1_X0 + LAND_D - 100.0, lamp_ly, L1_TOP + 436.0)
    l2_l = top_point(L2_X0 + LAND_D - 100.0, -lamp_ly, L2_TOP + 436.0)
    l2_r = top_point(L2_X0 + LAND_D - 100.0, lamp_ly, L2_TOP + 436.0)
    bt_l = top_point(SITE_D - 160.0, -lamp_ly, 436.0)
    bt_r = top_point(SITE_D - 160.0, lamp_ly, 436.0)
    for a, c in ((tf_l, tf_r), (l1_l, l1_r), (l2_l, l2_r), (bt_l, bt_r),
                 (tf_l, l1_l), (tf_r, l1_r), (l1_l, l2_l), (l1_r, l2_r)):
        festoon(bt, a, c)

    # warm light pools, one per level (cafes glow by their emissive strips)
    f.light(f"{tag}top_light", TOP_D / 2.0, 0.0, T + 340.0, 110.0, 1600.0)
    f.light(f"{tag}l1_light", L1_X0 + LAND_D / 2.0, 0.0, L1_TOP + 320.0, 90.0, 1400.0)
    f.light(f"{tag}l2_light", L2_X0 + LAND_D / 2.0, 0.0, L2_TOP + 320.0, 90.0, 1400.0)
    f.light(f"{tag}bot_light", BOT_X0 + BOT_D / 2.0, 0.0, 320.0, 80.0, 1400.0)
    bump("sites")


# ------------------------------------------------------------------ site search
def shore_edge(clear, y):
    """Easternmost dry sample x along the mainland shore at height y: the last x with
    traced ground over the water before open water. None when the strip never reads dry."""
    ex = None
    x = SHORE_X - 3300.0
    while x <= SHORE_X + 700.0:
        z = clear.ground(x, y)
        if z is not None and z > WZ + 60.0:
            ex = x
        x += 100.0
    return ex


def evaluate_candidate(clear, y):
    """Test one shore position. Returns a plan dict or None (logged)."""
    tag = f"y {y:.0f}"
    if abs(y) < VIEW_Y:
        log(f"skip {tag}: inside Ryan's tower-view corridor (|y| < {VIEW_Y:.0f})")
        return None
    ex = shore_edge(clear, y)
    if ex is None:
        log(f"skip {tag}: no dry ground found scanning the shore strip")
        return None
    if ex >= SHORE_X + 699.0:
        log(f"skip {tag}: ground still dry at the east end of the scan, no shore edge found")
        return None
    # front of the bottom promenade sits 100 cm landward of the last dry sample
    ox = ex + 100.0 - SITE_D
    yaw = 0.0                       # face +x, east over the bay

    zs = []
    for lx in (0.0, 650.0, TOP_D, L1_X0 + 450.0, L1_X0 + LAND_D, L2_X0 + 450.0,
               L2_X0 + LAND_D, BOT_X0 + 300.0, SITE_D - 150.0):
        for ly in (-1900.0, -950.0, 0.0, 950.0, 1900.0):
            x, yy = ox + lx, y + ly
            if RWK.rw_keepout(x, yy):
                log(f"skip {tag}: sample ({lx:.0f},{ly:.0f}) inside the River Walk keep-out")
                return None
            z = clear.ground(x, yy)
            if z is None or z <= WZ + 60.0:
                log(f"skip {tag}: ground at sample ({lx:.0f},{ly:.0f}) is {z}, not dry land over the water")
                return None
            zs.append(z)
    if RWK.rw_keepout(ox + SITE_D / 2.0, y):
        log(f"skip {tag}: centre inside the River Walk keep-out")
        return None
    spread = max(zs) - min(zs)
    if spread > MAX_SPREAD:
        log(f"skip {tag}: ground spread {spread:.0f} cm under the footprint (> {MAX_SPREAD:.0f})")
        return None
    G = max(zs)                     # datum at the highest sample: nothing floats
    # open water just seaward of the front (at least two of three lines)
    wet = 0
    for ly in (-1400.0, 0.0, 1400.0):
        z = clear.ground(ex + 800.0, y + ly)
        if z is None or z <= WZ + 60.0:
            wet += 1
    if wet < 2:
        log(f"skip {tag}: front does not face open water ({wet} of 3 seaward samples wet)")
        return None
    x0, x1 = ox - 150.0, ox + SITE_D + 150.0
    y0, y1 = y - SITE_W / 2.0 - 200.0, y + SITE_W / 2.0 + 200.0
    z0 = min(zs) - 250.0
    if not clear.is_clear(x0, x1, y0, y1, z0, G + TOP_H + 1000.0, 50.0,
                          f"{tag} terrace-step footprint"):
        return None
    plan = {"ox": ox, "oy": y, "yaw": yaw, "G": G, "edge": ex,
            "spread": spread, "min_g": min(zs),
            "box": (x0, x1, y0, y1, z0, G + TOP_H + 1000.0)}
    log(f"candidate {tag}: edge x {ex:.0f}, terrace back x {ox:.0f}, ground {min(zs):.0f}..{max(zs):.0f} "
        f"(spread {spread:.0f}), top terrace {G + TOP_H:.1f}")
    return plan


def destroy_own():
    """Destroy only ptscx_* actors from a previous run (idempotent cleanup)."""
    own = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in own:
        eas.destroy_actor(a)
    log(f"destroyed {len(own)} old {P}* actors (only {P} actors are ever destroyed; nothing is hidden)")
    return len(own)


def run():
    load_materials()
    destroy_own()
    # allow_water: the shore sits inside city_clear's coarse bay-water rectangles; the
    # dry-ground plus open-water sampling in evaluate_candidate is the real water guard.
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    bt = Batch()
    built = []          # (plan, name)
    for y in CANDIDATE_YS:
        if len(built) >= MAX_SITES:
            break
        plan = evaluate_candidate(clear, y)
        if plan is None:
            continue
        if any(math.hypot(plan["ox"] - b[0]["ox"], plan["oy"] - b[0]["oy"]) < MIN_SEP for b in built):
            log(f"skip y {y:.0f}: within {MIN_SEP:.0f} cm of steps already built this run")
            continue
        idx = len(built)
        accent = ACCENTS[min(idx, len(ACCENTS) - 1)]
        snap = bt.snapshot()
        n_texts, n_lights = len(bt.texts), len(bt.lights)
        cnt_before = dict(COUNT)
        try:
            build_site(bt, plan, idx, CAFE_NAMES[min(idx, len(CAFE_NAMES) - 1)], accent)
        except Exception:  # noqa: BLE001
            bt.rollback(snap)
            del bt.texts[n_texts:]
            del bt.lights[n_lights:]
            COUNT.clear()
            COUNT.update(cnt_before)
            log(f"skip steps at y {y:.0f} centre {plan['ox']:.0f},{plan['oy']:.0f}: "
                f"builder failed, its pieces were dropped:\n" + traceback.format_exc()[-1200:])
            continue
        x0, x1, y0, y1, z0, z1 = plan["box"]
        if not clear.claim(x0, x1, y0, y1, z0, z1):
            bt.rollback(snap)
            del bt.texts[n_texts:]
            del bt.lights[n_lights:]
            COUNT.clear()
            COUNT.update(cnt_before)
            log(f"skip steps at y {y:.0f}: claim failed, its pieces were dropped")
            continue
        built.append((plan, SITE_NAMES[min(idx, len(SITE_NAMES) - 1)]))
        log(f"built {SITE_NAMES[min(idx, len(SITE_NAMES) - 1)]} at y {y:.0f} centre "
            f"{plan['ox']:.0f},{plan['oy']:.0f} top terrace {plan['G'] + TOP_H:.1f}; "
            f"cafes: {', '.join(CAFE_NAMES[min(idx, len(CAFE_NAMES) - 1)])}")
    bt.flush()
    if not built:
        log("WARNING: no shore candidate passed the checks this run; nothing was built "
            "(see the skip lines above)")
    bump("sites built", len(built))
    log(f"terrace-step sites built ({len(built)}): {', '.join(n for _p, n in built) or 'none'}")
    log(f"counts: {dict(sorted(COUNT.items()))}")
    log("nothing hidden, nothing moved, nothing removed except ptscx_* actors from the previous run; "
        "nothing saved")


try:
    run()
except Exception:  # noqa: BLE001
    log("FAILED:\n" + traceback.format_exc()[-2500:])
try:
    unreal.log("PTSCX " + " | ".join(LOG))
except Exception:  # noqa: BLE001
    pass
try:
    _log_path = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
    with open(_log_path, "w", encoding="utf-8") as _f:
        _f.write("\n".join(LOG) + "\n")
except Exception:  # noqa: BLE001
    pass
