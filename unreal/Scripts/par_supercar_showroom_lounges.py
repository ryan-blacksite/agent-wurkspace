"""par_supercar_showroom_lounges: supercar showroom lounges (job 975 of the office swarm).

SWARM.md job row 975, word for word:
"| 975 | `par_supercar_showroom_lounges` | Supercar showroom lounges: glass showrooms with cars on
plinths, a bar and a mezzanine lounge | `psslx_` | `City/Paradise/SupercarShowroomLounges` |  | open |"

Governing text (SWARM.md "City build-out", "Outside cleanup", "Wave 2 (Ryan, Dec 12 night)" and the
utopia rule at the top of SWARM.md): additions only, your own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where that
finds nothing usable. The look: whites, light and mid greys, glass, brushed and dark metal, blacks;
no browns on anything new, real proportions, invented names, no people, no real brands. Never build
on Ryan's tower or inside another job's footprint. Every RULES.md rule holds; no final pass.

Placement (the job row names no coordinates, so the spots are found at run time as the other
"par_" hangouts do, and every candidate is checked before anything is built there):
- Block-interior sites in the paradise districts, tried in this order: fashion (ring 3), oldtown,
  sports, wellness, gardens, techpark, hillside, resort (ring 2), north (Uptown) and south (the
  Strip) in ring 1. Up to two showrooms, one per district.
- For each block, three candidate centres (the block centre, then +-1800 along y) are tried. A
  candidate is taken only if its whole site stays 5 m inside the block line, is outside the River
  Walk keep-out (`rw_keepout.py`), has traced land (never the bay water) under a sample grid
  (flat to within 250 cm at the quick check, 600 cm over the full 5 x 5 grid), and
  `city_clear.Clearance` finds the whole footprint clear. The building is turned to face the
  block's nearest street.

What it builds (label prefix psslx_, folder City/Paradise/SupercarShowroomLounges; existing project
materials and kit meshes only, no new assets, nothing hidden, nothing removed except its own prefix):
- Each showroom: a stone entrance pad with a kerb ring, grass apron, four palms, hedge planters,
  bollards, a lit pylon sign and a glass entrance canopy with downlights.
- The showroom hall: a full-height glass curtain wall on the front and both side fronts (slim black
  mullions, a transom at mezzanine height, brass door frames), a stone back wall with a
  lit brand niche, a white roof with a raised glazed skylight over the display floor, a polished
  dark-stone floor with a pale runway band and brass inlays, and warm ceiling coves and track spots.
- Three lit circular plinths, each with a hand-built supercar on it (low wedge body in real car
  paint, bubble glass canopy, four wheels with rims, side intakes, splitter, diffuser, twin
  exhausts, rear wing, headlights and a tail-light bar), each with a lit name plaque.
- A reception pod: marble counter with brass fins, a credenza, a screen and a brass sculpture.
- A lounge bar under the mezzanine: marble-topped counter with a brass foot rail, a lit back bar
  with glass shelves and bottles, pendant lights and drum stools.
- A mezzanine over the back of the hall: glass railing with a steel top rail and brass cap, a stone
  stair with floating treads and handrails, and a lounge upstairs (two sofa groups, armchairs
  facing the showroom, marble coffee tables, a champagne bar with a bottle display, planters,
  candles and pendant lights).
Repeated parts are instanced (one ISM actor per part). Point lights cast no shadows. No people, no
real brands, no browns.

Run in the live editor (PC session only, after the districts it sits between):
    py "Scripts/par_supercar_showroom_lounges.py"
Log: par_supercar_showroom_lounges.txt next to this script. Safe to re-run: it destroys every
psslx_ actor first (after every reused asset path has been loaded, so a missing asset stops the run
before anything is destroyed) and rebuilds on the same sites.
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

P = "psslx_"
FOLDER = "City/Paradise/SupercarShowroomLounges"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
SF = "/Game/City/Storefronts/"
SGM = SF + "MI/"
SG = "/Game/City/Signage/"
LX = "/Game/City/StreetLife/"
CD = "/Game/Bay/CarsDetail/"

# Existing materials only, first choice first. Every path checked under unreal/Content/ on main.
MATS = {
    "grass": [PD + "MI_ParkX_Grass"],
    "pave": [PD + "MI_ParkX_Pave"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "white": [PLZ + "M_PLZ_White"],
    "stone": [PLZ + "M_PLZ_Stone"],
    "stone_dark": [PLZ + "M_PLZ_StoneDark"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "black": [PLZ + "M_PLZ_Black"],
    "dark_metal": [PLZ + "M_PLZ_DarkMetal"],
    "steel": [PLZ + "M_PLZ_Steel"],
    "leaf": [PLZ + "M_PLZ_LeafA"],
    "shrub": [PLZ + "M_PLZ_Shrub"],
    "trunk": [PLZ + "M_PLZ_Trunk"],
    "soil": [PLZ + "M_PLZ_Soil"],
    "glass": [SF + "M_SF_Glass"],
    "lobby_glass": ["/Game/City/RealBuildings/M_RB_LobbyGlass", SF + "M_SF_Glass"],
    "black_metal": [SF + "M_SF_BlackMetal"],
    "brass": [SF + "M_SF_BrassGold"],
    "marble": [SF + "M_SF_PaleStone"],
    "bottle": [SF + "M_SF_Bottle"],
    "int_dark": [SF + "M_SF_IntDark"],
    "neon": [SF + "M_SF_NeonCyan"],
    "neon_pink": [SF + "M_SF_NeonPink"],
    "int_cream": [SGM + "MI_SF_IntCream"],
    "ceiling": [SGM + "MI_SF_Ceiling"],
    "paving": [SGM + "MI_SF_Paving"],
    "granite": ["/Game/City/RealBuildings/M_RB_PathGranite"],
    "glow_warm": [SG + "M_SGN_GlowWarm"],
    "glow_white": [SG + "M_SGN_GlowWhite"],
    "glow_cool": [SG + "M_SGN_GlowCool"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "lifex_black": [LX + "M_Lifex_Black"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "fabric_sage": [LX + "M_Lifex_UmbSage"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "candle": [LX + "M_Lifex_Candle"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "paint_red": [CD + "M_CarsDetail_Paint_r"],
    "paint_silver": [CD + "M_CarsDetail_Paint_s"],
    "paint_black": [CD + "M_CarsDetail_Paint_k"],
    "paint_white": [CD + "M_CarsDetail_Paint_w"],
    "tyre": [CD + "M_CarsDetail_Tyre"],
    "rim": [CD + "M_CarsDetail_Rim"],
    "head": [CD + "M_CarsDetail_Head"],
    "tail": [CD + "M_CarsDetail_Tail"],
    "car_glass": [CD + "M_Bay_CarGlass"],
}
TEXT_MAT = SF + "M_SF_Text"

# Real kit meshes (their own materials): scaled by their bounds at run time.
MESH_PATHS = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
    "planter": LX + "SM_Lifex_RoundPlanter",
    "pendant": "/Game/Floors89/V2/SM_F89V2_globe_pendant",
    "stool": "/Game/Floors89/V2/SM_F89V2_stool_drum",
    "bench": PD + "SM_ParkX_SlatSeat",
}

# Site and building sizes, cm.
SITE_HW, SITE_HD = 2800.0, 2000.0     # the checked footprint (5 m inside a 90 m block leaves room)
PAD_HW, PAD_HD = 2300.0, 1500.0       # stone pad
APRON_HW, APRON_HD = 2550.0, 1750.0   # grass apron round the pad
PAD_TOP = 16.0                       # pad top over street-level gz
W, D, H = 4200.0, 2600.0, 780.0       # the hall
HW, HD = W / 2.0, D / 2.0
FL = 1.0                             # interior floor top
MEZZ_Z, MEZZ_TOP = 360.0, 400.0
WALK_HW = 290.0

DISTRICTS = ["fashion", "oldtown", "sports", "wellness", "gardens", "techpark", "hillside",
             "resort", "north", "south"]
MAX_SHOWROOMS = 2
MAX_LIGHTS = 24
FLAT_TOL = 250.0
WATER_TOL = 5.0

SHOWROOM_NAMES = ["VELOCE ATELIER", "AURELIA MOTORS", "NOVARA GT", "MERIDIAN COACHWORKS"]
CAR_SETS = [
    [("AURELIA GT", "paint_silver", -72.0), ("NOVARA S", "paint_red", -90.0),
     ("VELOCE R", "paint_black", -108.0)],
    [("MERIDIAN GT", "paint_white", -78.0), ("STRADA V12", "paint_red", -96.0),
     ("AURUM S", "paint_silver", -66.0)],
]

LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0, "ism": 0}
M = {}
MESH = {}
_sds = [None]
_flagged = set()
_capped = [False]

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


# ------------------------------------------------------------------ assets
def load_assets():
    """Existing materials and kit meshes only. A material key with no existing path stops the run
    before anything is destroyed (RULES.md checklist item 8)."""
    for key, paths in MATS.items():
        for i, path in enumerate(paths):
            if not eal.does_asset_exist(path):
                continue
            mat = unreal.load_asset(path)
            if mat is not None:
                M[key] = mat
                if i:
                    log("material %s: first choice missing, using %s" % (key, path))
                break
        else:
            raise RuntimeError("no existing material for '%s' (tried %s)" % (key, ", ".join(paths)))
    if not eal.does_asset_exist(TEXT_MAT):
        raise RuntimeError("required asset missing: %s" % TEXT_MAT)
    M["text"] = unreal.load_asset(TEXT_MAT)
    for key, path in sorted(MESH_PATHS.items()):
        if not eal.does_asset_exist(path):
            log("kit mesh %s (%s) is missing: its engine-shape fallback is used" % (key, path))
            continue
        sm = unreal.load_asset(path)
        if sm is None:
            log("kit mesh %s (%s) did not load: fallback" % (key, path))
            continue
        try:
            bb = sm.get_bounding_box()
            MESH[key] = {"sm": sm,
                         "bounds": ((bb.max.x - bb.min.x, bb.max.y - bb.min.y, bb.max.z - bb.min.z),
                                    ((bb.max.x + bb.min.x) / 2.0, (bb.max.y + bb.min.y) / 2.0,
                                     (bb.max.z + bb.min.z) / 2.0))}
        except Exception as e:  # noqa: BLE001
            log("kit mesh %s: bounds not read (%s): fallback" % (key, e))
    log("assets: %d existing materials loaded (none created), text material present, %d kit meshes"
        % (len(M) - 1, len(MESH)))


# ------------------------------------------------------------------ instancing
def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def ism_actor(label, mesh, mats, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an ISM component). The label is set first,
    so a failure below still leaves a psslx_ actor the next run cleans."""
    sm = unreal.load_asset(mesh) if isinstance(mesh, str) else mesh
    if sm is None:
        log("mesh %s did not load: %s skipped" % (mesh, label))
        return None
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)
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
    for i, mat in enumerate(mats):
        if mat is None:
            continue
        try:
            comp.set_material(i, mat)
        except Exception as e:  # noqa: BLE001
            log("  note: %s: material slot %d not set (%s)" % (label, i, e))
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for mat in mats:
        base = mat.get_base_material() if mat is not None and hasattr(mat, "get_base_material") else None
        if base is not None and base.get_path_name() not in _flagged:
            _flagged.add(base.get_path_name())
            try:
                mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
            except Exception as e:  # noqa: BLE001
                log("  note: ISM usage not flagged on %s: %s" % (base.get_name(), e))
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("glass", "glow", "bulb", "neon", "head", "tail", "candle", "counter", "lit")


class Batch:
    """Queues instances by (part label, mesh, material keys), plus text signs and lights.
    flush() makes one ISM actor per queue. A showroom builds into its own Batch, merged only
    when the whole showroom succeeds."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mks, t):
        for mk in mks:
            if mk not in M:
                raise KeyError("material key %r is not loaded" % (mk,))
        self.q.setdefault((label, mesh, tuple(mks)), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, (mk,),
                  xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, z, length, r, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, (mk,), xform(x, y, z, 0.0, 0.0, 0.0, r / 50.0, ry / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, (mk,), xform(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, key, t):
        if key not in MESH:
            raise KeyError("kit mesh %r is not loaded" % (key,))
        self.q.setdefault((label, key, ()), []).append(t)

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
        for (label, mesh, mks), ts in sorted(self.q.items()):
            if mesh in MESH:
                shadow = True
                sm, mats = MESH[mesh]["sm"], []
            else:
                shadow = not any(w in mks[0] for w in NO_SHADOW)
                sm, mats = mesh, [M[mk] for mk in mks]
            tag = "%03d" % SEQ["ism"]
            SEQ["ism"] += 1
            ism_actor("%s_%s_%s" % (label, mks[0] if mks else mesh, tag), sm, mats, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log("instanced %d pieces in %d actors; %d signs; %d lights"
            % (n, len(self.q), len(self.texts), len(self.lights)))
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (0 = +x)."""
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                   unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", text)
    except Exception:  # noqa: BLE001
        c.set_text(text)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color",
                          unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log("  text alignment not set for %s: %s" % (label, e))
    try:
        c.set_editor_property("text_material", M.get("text"))
    except Exception as e:  # noqa: BLE001
        log("  text material not set for %s: %s" % (label, e))
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + "%s_%d" % (label, SEQ["text"]))
    SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
        if not _capped[0]:
            _capped[0] = True
            log("  light cap reached (%d): the rest of the lights are emissive only" % MAX_LIGHTS)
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
    a.set_actor_label(P + "light_%d" % SEQ["light"])
    SEQ["light"] += 1
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward, ly left, z up from oz. Parts take z0..z1 (heights above the
    frame) unless *c (a centre height). World pieces are turned with the frame yaw."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, ry)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        t = xform(x, y, self.oz + zc, self.yaw + yaw, pitch, roll,
                  r / 50.0, r / 50.0, length / 100.0)
        self.b._put(label, CYL, (mk,), t)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def mesh(self, label, key, lx, ly, z, sx=1.0, sy=None, sz=None, yaw=0.0, hang=False):
        """A real kit mesh standing on z (or hanging from it, its top at z), centred on lx, ly."""
        m = MESH.get(key)
        if m is None:
            return False
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        (bx, by, bz), (cx, cy, cz) = m["bounds"]
        x, y = self.world(lx, ly)
        zz = z - (cz + bz / 2.0) * sz if hang else z - (cz - bz / 2.0) * sz
        self.b.mesh(label, key, xform(x - cx * sx, y - cy * sy, zz, self.yaw + yaw, 0.0, 0.0, sx, sy, sz))
        return True

    def mesh_h(self, label, key, lx, ly, z, height, yaw=0.0, hang=False):
        """A real kit mesh scaled to a height in cm (its own aspect kept)."""
        m = MESH.get(key)
        if m is None:
            return False
        bz = m["bounds"][0][2]
        if bz < 1.0:
            return False
        return self.mesh(label, key, lx, ly, z, sx=height / bz, yaw=yaw, hang=hang)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)


# ------------------------------------------------------------------ planting and street bits
def palm(f, lx, ly, z, height=580.0):
    if f.mesh_h("palm", "palm", lx, ly, z, height):
        bump("palms")
        return
    f.cyl("palm_trunk", "trunk", lx, ly, z, z + height * 0.62, 12.0)
    for k in range(7):
        a = k * 51.4
        fx, fy = rel(lx, ly, a, height * 0.16, 0.0)
        f.box("palm_frond", "leaf", fx, fy, z + height * 0.62, z + height * 0.70,
              height * 0.34, 26.0, yaw=a, pitch=-18.0)
    bump("palms")


def shrub_planter(f, lx, ly, z, r=58.0, flowers=True):
    if f.mesh_h("planter", "planter", lx, ly, z, 58.0):
        top = z + 54.0
    else:
        f.cyl("planter_base", "planter", lx, ly, z, z + 8.0, r + 4.0)
        f.cyl("planter_body", "planter", lx, ly, z + 8.0, z + 52.0, r)
        f.cyl("planter_lip", "planter", lx, ly, z + 52.0, z + 58.0, r + 4.0)
        top = z + 55.0
    f.cyl("planter_soil", "soil", lx, ly, top - 2.0, top, r - 8.0)
    if not f.mesh_h("planter_shrub", "shrub", lx, ly, top, 64.0):
        f.ell("planter_shrub", "shrub", lx, ly, top + 30.0, r - 18.0, r - 18.0, 28.0)
    if flowers:
        for k in range(5):
            fx, fy = rel(lx, ly, k * 72.0, r - 16.0, 0.0)
            f.ell("planter_flower", "flower_gold", fx, fy, top + 6.0, 5.0, 5.0, 4.0)
    bump("planters")


def bollard(f, lx, ly, z):
    f.cyl("bollard_base", "dark_metal", lx, ly, z, z + 3.0, 11.0)
    f.cyl("bollard_pole", "lifex_black", lx, ly, z + 3.0, z + 64.0, 5.0)
    f.cyl("bollard_band", "brass", lx, ly, z + 58.0, z + 63.0, 5.6)
    f.cyl("bollard_glow", "bulb_warm", lx, ly, z + 63.0, z + 70.0, 4.0)
    f.cyl("bollard_cap", "dark_metal", lx, ly, z + 70.0, z + 74.0, 6.0)
    bump("bollards")


def hedge(f, lx, ly, z, length):
    f.box("hedge_kerb", "stone", lx, ly, z, z + 14.0, length, 90.0)
    f.box("hedge_soil", "soil", lx, ly, z + 14.0, z + 16.0, length - 10.0, 80.0)
    f.box("hedge_body", "shrub", lx, ly, z + 16.0, z + 62.0, length - 20.0, 70.0)
    f.box("hedge_top", "leaf", lx, ly, z + 62.0, z + 68.0, length - 34.0, 58.0)
    bump("hedges")


def bench(f, lx, ly, z, yaw=0.0):
    """A park bench facing -y of the frame: real slat seat and back when the kit has them."""
    bf = f.sub(lx, ly, yaw, z)
    if bf.mesh_h("bench", "bench", 0.0, 0.0, 0.0, 90.0):
        bump("benches")
        return
    for sy in (-14.0, 0.0, 14.0):
        bf.box("bench_seat", "lifex_black", 0.0, sy, 42.0, 46.0, 170.0, 12.0)
    for bz in (54.0, 66.0, 78.0):
        bf.box("bench_back", "lifex_black", 0.0, -22.0, bz, bz + 6.0, 170.0, 8.0)
    for sx in (-70.0, 70.0):
        bf.box("bench_leg", "dark_metal", sx, 0.0, 0.0, 42.0, 8.0, 60.0)
    bump("benches")


# ------------------------------------------------------------------ the supercar
def supercar(f, lx, ly, z, yaw, paint):
    """A low, wide mid-engine supercar from engine shapes: wedge hull, bubble canopy, four wheels
    with rims and brass hubs, side intakes, splitter, diffuser, twin exhausts, rear wing and thin
    head/tail lights. Local +x is the nose."""
    cf = f.sub(lx, ly, yaw, z)
    # wheels: tyre, rim face and caliper; the axle runs along local y (roll 90)
    for wx in (-148.0, 142.0):
        for sy in (-1.0, 1.0):
            cf.rod("wheel_tyre", "tyre", wx, sy * 92.0, 36.0, 27.0, 36.0, roll=90.0)
            cf.rod("wheel_rim", "rim", wx, sy * 105.0, 36.0, 2.0, 21.0, roll=90.0)
            cf.rod("wheel_hub", "brass", wx, sy * 106.5, 36.0, 1.5, 6.0, roll=90.0)
    # hull: stacked wedge boxes, widest and tallest at the tail
    cf.box("car_hull", paint, 0.0, 0.0, 24.0, 62.0, 380.0, 172.0)
    cf.box("car_nose", paint, 200.0, 0.0, 24.0, 48.0, 80.0, 150.0)
    cf.box("car_nose_tip", paint, 232.0, 0.0, 22.0, 40.0, 24.0, 120.0)
    cf.box("car_tail", paint, -195.0, 0.0, 24.0, 54.0, 70.0, 182.0)
    cf.box("car_deck", paint, -110.0, 0.0, 62.0, 70.0, 170.0, 168.0)
    cf.box("car_hood", paint, 120.0, 0.0, 62.0, 66.0, 150.0, 158.0)
    cf.box("car_belt", "black", -20.0, 0.0, 60.0, 64.0, 210.0, 140.0)
    cf.ell("car_canopy", "car_glass", -20.0, 0.0, 78.0, 105.0, 66.0, 24.0)
    cf.box("car_canopy_edge", "black", -20.0, 0.0, 66.0, 68.0, 200.0, 120.0)
    for sy in (-1.0, 1.0):
        cf.box("car_sill", "black", 0.0, sy * 88.0, 14.0, 28.0, 300.0, 6.0)
        cf.box("car_intake", "black", -50.0, sy * 87.0, 36.0, 54.0, 50.0, 4.0)
        cf.box("car_mirror", paint, 55.0, sy * 88.0, 72.0, 78.0, 14.0, 8.0)
    # rear wing, splitter and diffuser
    cf.box("car_wing", "black", -205.0, 0.0, 92.0, 98.0, 18.0, 170.0)
    for sy in (-1.0, 1.0):
        cf.box("car_wing_post", "black", -195.0, sy * 55.0, 70.0, 92.0, 6.0, 6.0)
        cf.rod("car_exhaust", "steel", -244.0, sy * 34.0, 30.0, 8.0, 5.0, pitch=90.0)
        cf.box("car_head", "head", 245.0, sy * 55.0, 30.0, 38.0, 4.0, 26.0)
        cf.box("car_tail", "tail", -232.0, sy * 60.0, 38.0, 48.0, 3.0, 30.0)
    cf.box("car_splitter", "black", 225.0, 0.0, 12.0, 18.0, 50.0, 190.0)
    cf.box("car_diffuser", "black", -222.0, 0.0, 12.0, 26.0, 40.0, 176.0)
    cf.box("car_tail_bar", "tail", -232.0, 0.0, 44.0, 47.0, 3.0, 90.0)
    bump("supercars")


def car_display(f, lx, ly, z, car_name, paint, car_yaw):
    """A lit circular plinth with the supercar on it and a lit name plaque in front."""
    f.cyl("plinth_base", "dark_metal", lx, ly, z, z + 8.0, 360.0)
    f.cyl("plinth_glow", "glow_white", lx, ly, z + 8.0, z + 9.0, 352.0)
    f.cyl("plinth_body", "stone_dark", lx, ly, z + 9.0, z + 28.0, 344.0)
    f.cyl("plinth_top", "stone", lx, ly, z + 28.0, z + 31.0, 336.0)
    f.cyl("plinth_reveal", "brass", lx, ly, z + 31.0, z + 32.2, 330.0)
    supercar(f, lx, ly, z + 32.2, car_yaw, paint)
    f.box("plaque_post", "brass", lx, ly - 400.0, z, z + 58.0, 6.0, 6.0)
    f.box("plaque_frame", "dark_metal", lx, ly - 400.0, z + 58.0, z + 96.0, 96.0, 3.0)
    f.box("plaque_face", "glow_warm", lx, ly - 402.0, z + 61.0, z + 93.0, 86.0, 1.2)
    f.text("plaque_name", car_name, lx, ly - 404.5, z + 77.0, 10.0, (30, 28, 26), yaw=-90.0)
    bump("display plinths")


# ------------------------------------------------------------------ furniture
def sofa(f, lx, ly, z, yaw=0.0, length=240.0, mk="fabric_cream"):
    """A modern low sofa: plinth base, seat cushions, back and arms, brass feet. Faces -y."""
    sf = f.sub(lx, ly, yaw, z)
    L = length
    sf.box("sofa_base", "black", 0.0, 0.0, 6.0, 30.0, L - 10.0, 84.0)
    sf.box("sofa_seat", mk, 0.0, -6.0, 30.0, 44.0, L - 20.0, 74.0)
    for i in range(2):
        sf.box("sofa_cushion", mk, -L / 4.0 + i * L / 2.0, -8.0, 44.0, 56.0, L / 2.0 - 12.0, 68.0)
    sf.box("sofa_back", mk, 0.0, 32.0, 24.0, 86.0, L - 10.0, 18.0)
    sf.box("sofa_back_pad", mk, 0.0, 21.0, 30.0, 78.0, L - 20.0, 12.0)
    for sx in (-1.0, 1.0):
        sf.box("sofa_arm", mk, sx * (L / 2.0 - 8.0), 0.0, 24.0, 62.0, 16.0, 88.0)
        sf.box("sofa_arm_pad", mk, sx * (L / 2.0 - 8.0), -4.0, 62.0, 68.0, 14.0, 82.0)
        for sy in (-1.0, 1.0):
            sf.cyl("sofa_leg", "brass", sx * (L / 2.0 - 14.0), sy * 32.0, 0.0, 6.0, 3.0)
    bump("sofas")


def coffee_table(f, lx, ly, z, w=130.0, d=70.0):
    f.box("ct_top", "marble", lx, ly, z + 34.0, z + 38.0, w, d)
    f.box("ct_edge", "brass", lx, ly, z + 38.0, z + 39.0, w - 4.0, d - 4.0)
    f.box("ct_shelf", "glass", lx, ly, z + 12.0, z + 13.5, w - 22.0, d - 22.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("ct_leg", "brass", lx + sx * (w / 2.0 - 5.0), ly + sy * (d / 2.0 - 5.0), z, z + 34.0, 4.0, 4.0)
    candle(f, lx, ly, z + 39.0)
    bump("coffee tables")


def candle(f, lx, ly, z, n=2):
    for i in range(n):
        cx = lx - 12.0 + i * 24.0
        f.cyl("candle_glass", "glass", cx, ly, z, z + 12.0, 3.6)
        f.cyl("candle_wax", "candle", cx, ly, z + 1.0, z + 9.0, 2.8)
        f.ell("candle_flame", "bulb_amber", cx, ly, z + 11.5, 1.6, 1.6, 3.0)


def rug(f, lx, ly, z, w, d, mk="fabric_cream"):
    f.box("rug_border", "fabric_navy" if mk != "fabric_navy" else "fabric_cream", lx, ly, z, z + 0.8, w, d)
    f.box("rug_field", mk, lx, ly, z + 0.8, z + 1.4, w - 26.0, d - 26.0)


def stool(f, lx, ly, z):
    if f.mesh_h("stool", "stool", lx, ly, z, 74.0):
        bump("stools")
        return
    f.cyl("stool_seat", "fabric_navy", lx, ly, z + 66.0, z + 74.0, 18.0)
    f.cyl("stool_stem", "brass", lx, ly, z + 4.0, z + 66.0, 2.6)
    f.cyl("stool_foot", "steel", lx, ly, z, z + 4.0, 14.0)
    bump("stools")


def pendant(f, lx, ly, z_top, drop=80.0, size=34.0):
    f.cyl("pendant_cord", "lifex_black", lx, ly, z_top - drop, z_top, 0.8)
    if f.mesh_h("pendant", "pendant", lx, ly, z_top - drop, size, hang=True):
        bump("pendants")
        return
    f.cyl("pendant_shade", "brass", lx, ly, z_top - drop - 16.0, z_top - drop, size * 0.36)
    f.ell("pendant_bulb", "bulb_warm", lx, ly, z_top - drop - 20.0, 4.5, 4.5, 6.5)
    bump("pendants")


def bottle_row(f, lx, ly, z, n, span):
    for i in range(n):
        bx = lx - span / 2.0 + (i + 0.5) * span / n
        h = 20.0 + (i * 7) % 12
        f.cyl("bottle", "bottle", bx, ly, z, z + h, 4.0)
        f.cyl("bottle_neck", "bottle", bx, ly, z + h, z + h + 5.0, 1.5)
        f.cyl("bottle_cap", "brass", bx, ly, z + h + 5.0, z + h + 7.0, 1.8)


def art_panel(f, lx, ly, z, w, h, yaw=0.0, mk="neon"):
    """A framed abstract panel, its face toward -y of the frame (turned by yaw)."""
    af = f.sub(lx, ly, yaw)
    af.box("art_frame", "black_metal", 0.0, 1.5, z, z + h, w, 3.0)
    af.box("art_canvas", "int_cream", 0.0, -0.6, z + 5.0, z + h - 5.0, w - 8.0, 1.2)
    af.box("art_stroke_a", mk, -w / 6.0, -1.6, z + h * 0.30, z + h * 0.78, w / 4.0, 0.8)
    af.box("art_stroke_b", "brass", w / 5.0, -1.6, z + h * 0.18, z + h * 0.52, w / 5.0, 0.8)
    af.box("art_stroke_c", "black_metal", 0.0, -1.6, z + h * 0.16, z + h * 0.20, w * 0.55, 0.8)
    bump("art panels")


# ------------------------------------------------------------------ bars and reception
def lounge_bar(f, name, z):
    """The ground-floor lounge bar under the mezzanine: marble counter, brass rail, lit back bar."""
    bf = f.sub(-1200.0, 800.0, 0.0, z)
    BW = 700.0
    bf.box("bar_kick", "black", 0.0, 0.0, 0.0, 7.0, BW, 52.0)
    bf.box("bar_body", "dark_metal", 0.0, 0.0, 7.0, 100.0, BW, 58.0)
    for i in range(15):
        bx = -BW / 2.0 + 30.0 + i * (BW - 60.0) / 14.0
        bf.box("bar_fin", "brass", bx, -29.5, 7.0, 96.0, 3.0, 2.0)
    bf.box("bar_top", "marble", 0.0, 0.0, 100.0, 106.0, BW + 24.0, 70.0)
    bf.box("bar_edge", "brass", 0.0, -34.5, 100.0, 106.5, BW + 24.0, 2.0)
    bf.rod("bar_rail", "brass", 0.0, -46.0, 18.0, BW - 60.0, 2.0, pitch=90.0)
    for i in range(6):
        bx = -BW / 2.0 + 45.0 + i * (BW - 90.0) / 5.0
        bf.box("bar_rail_bracket", "brass", bx, -38.0, 12.0, 22.0, 4.0, 18.0)
    # back bar: cabinet, marble top, dark panel, glass shelves, bottles
    bf.box("bar_back_body", "black", 0.0, 430.0, 0.0, 86.0, BW, 38.0)
    bf.box("bar_back_top", "marble", 0.0, 430.0, 86.0, 90.0, BW + 10.0, 48.0)
    bf.box("bar_back_panel", "int_dark", 0.0, 446.0, 92.0, 250.0, BW - 40.0, 4.0)
    bf.box("bar_back_glow", "glow_warm", 0.0, 443.5, 246.0, 250.0, BW - 60.0, 1.5)
    for sz in (120.0, 180.0):
        bf.box("bar_shelf", "glass", 0.0, 438.0, sz, sz + 2.5, BW - 80.0, 16.0)
        bf.box("bar_shelf_edge", "brass", 0.0, 430.0, sz, sz + 2.5, BW - 80.0, 1.5)
        bottle_row(bf, 0.0, 438.0, sz + 2.5, 16, BW - 120.0)
    for px in (-200.0, 200.0):
        pendant(bf, px, -40.0, 358.0, drop=110.0, size=26.0)
    for i in range(5):
        stool(bf, -BW / 2.0 + 70.0 + i * (BW - 140.0) / 4.0, -95.0, 0.0)
    bf.box("bar_sign", "dark_metal", 0.0, 466.0, 260.0, 300.0, 260.0, 4.0)
    bf.text("bar_name", name, 0.0, 462.5, 280.0, 12.0, (240, 232, 216), yaw=-90.0)
    bump("bar counters")


def champagne_bar(f, name, z):
    """The mezzanine champagne bar against the back wall: slim counter, bottle display, pendants."""
    bf = f.sub(300.0, 1150.0, 0.0, z)
    CW = 560.0
    bf.box("ch_body", "dark_metal", 0.0, 0.0, 0.0, 100.0, CW, 44.0)
    bf.box("ch_top", "marble", 0.0, 0.0, 100.0, 105.0, CW + 20.0, 56.0)
    bf.box("ch_edge", "brass", 0.0, -27.5, 100.0, 105.5, CW + 20.0, 2.0)
    for i in range(11):
        bx = -CW / 2.0 + 24.0 + i * (CW - 48.0) / 10.0
        bf.box("ch_fin", "brass", bx, -22.5, 0.0, 96.0, 3.0, 2.0)
    bf.rod("ch_rail", "brass", 0.0, -36.0, 16.0, CW - 40.0, 1.8, pitch=90.0)
    # bottle display on the back wall
    bf.box("ch_back", "int_dark", 0.0, 105.0, 90.0, 260.0, CW + 40.0, 4.0)
    bf.box("ch_back_glow", "glow_warm", 0.0, 102.5, 256.0, 260.0, CW + 20.0, 1.5)
    for sz in (130.0, 190.0):
        bf.box("ch_shelf", "glass", 0.0, 98.0, sz, sz + 2.5, CW + 10.0, 16.0)
        bottle_row(bf, 0.0, 98.0, sz + 2.5, 13, CW - 30.0)
    for px in (-150.0, 150.0):
        pendant(bf, px, -30.0, 370.0, drop=95.0, size=24.0)
    bf.text("ch_name", name, 0.0, 101.5, 238.0, 11.0, (240, 232, 216), yaw=-90.0)
    bump("champagne bars")


def reception(f, name, z):
    """The reception pod: a marble counter with brass fins, a credenza, a lit screen and a
    brass sculpture."""
    rf = f.sub(-1550.0, -1000.0, 0.0, z)
    RW_ = 420.0
    rf.box("rec_kick", "black", 0.0, 0.0, 0.0, 6.0, RW_, 54.0)
    rf.box("rec_body", "stone_dark", 0.0, 0.0, 6.0, 100.0, RW_, 60.0)
    for i in range(13):
        bx = -RW_ / 2.0 + 18.0 + i * (RW_ - 36.0) / 12.0
        rf.box("rec_fin", "brass", bx, -30.5, 6.0, 96.0, 2.5, 2.0)
    rf.box("rec_top", "marble", 0.0, 0.0, 100.0, 106.0, RW_ + 24.0, 74.0)
    rf.box("rec_top_edge", "brass", 0.0, -36.5, 100.0, 106.5, RW_ + 24.0, 2.0)
    rf.box("rec_cred", "black", 0.0, 120.0, 0.0, 90.0, 260.0, 40.0)
    rf.box("rec_cred_top", "marble", 0.0, 120.0, 90.0, 94.0, 270.0, 50.0)
    rf.box("rec_screen", "int_dark", 0.0, 131.0, 94.0, 250.0, 240.0, 3.0)
    rf.box("rec_screen_glow", "glow_cool", 0.0, 128.5, 104.0, 242.0, 220.0, 0.8)
    rf.text("rec_name", name, 0.0, 126.5, 172.0, 14.0, (240, 232, 216), yaw=-90.0)
    # brass sculpture on the credenza
    rf.cyl("sc_base", "black", 60.0, 120.0, 94.0, 98.0, 22.0)
    for i in range(3):
        rf.ell("sc_ring", "brass", 60.0, 120.0, 112.0 + i * 26.0, 16.0 - i * 3.0, 16.0 - i * 3.0, 5.0,
               yaw=30.0 * i)
    rf.cyl("sc_post", "brass", 60.0, 120.0, 98.0, 176.0, 1.8)
    bump("reception desks")


# ------------------------------------------------------------------ the building
def pad(f, base):
    """The site pad in a frame whose origin is street level gz: grass apron, stone pad, kerb ring
    (with a gap at the entrance walk), all carried down to base (the lowest ground minus a bit)."""
    for (xs, ys, sx, sy) in (
            (-(APRON_HW + PAD_HW) / 2.0, 0.0, APRON_HW - PAD_HW, 2 * APRON_HD),
            ((APRON_HW + PAD_HW) / 2.0, 0.0, APRON_HW - PAD_HW, 2 * APRON_HD),
            (0.0, (APRON_HD + PAD_HD) / 2.0, 2 * PAD_HW, APRON_HD - PAD_HD),
            (0.0, -(APRON_HD + PAD_HD) / 2.0, 2 * PAD_HW, APRON_HD - PAD_HD)):
        f.box("apron_soil", "soil", xs, ys, base, 6.0, sx, sy)
        f.box("apron_grass", "grass", xs, ys, 6.0, 12.0, sx, sy)
    f.box("pad_body", "concrete", 0.0, 0.0, base, 10.0, 2 * PAD_HW, 2 * PAD_HD)
    f.box("pad_top", "pave", 0.0, 0.0, 10.0, PAD_TOP, 2 * PAD_HW, 2 * PAD_HD)
    f.box("pad_inlay", "granite", 0.0, -(PAD_HD - 90.0), PAD_TOP, PAD_TOP + 0.6, 2 * PAD_HW - 160.0, 120.0)
    # kerb ring, 30 wide, centred on the pad edge (overhangs 15 out), gap at the entrance walk
    for (xs, ys, sx, sy) in (
            (-(PAD_HW + WALK_HW + 20.0) / 2.0, -PAD_HD, PAD_HW - WALK_HW - 20.0, 30.0),
            ((PAD_HW + WALK_HW + 20.0) / 2.0, -PAD_HD, PAD_HW - WALK_HW - 20.0, 30.0),
            (0.0, PAD_HD, 2 * PAD_HW, 30.0),
            (-PAD_HW, 0.0, 30.0, 2 * PAD_HD - 60.0),
            (PAD_HW, 0.0, 30.0, 2 * PAD_HD - 60.0)):
        f.box("kerb", "kerb", xs, ys, base, 24.0, sx, sy)
    bump("pads")


def entrance_walk(f):
    """The walk from the kerb gap to the doors: pale stone with brass edges and a threshold."""
    f.box("walk_field", "paving", 0.0, -1400.0, 0.0, 1.2, 2 * WALK_HW, 200.0)
    for sx in (-1.0, 1.0):
        f.box("walk_edge", "brass", sx * (WALK_HW - 4.0), -1400.0, 0.0, 1.6, 6.0, 200.0)
    f.box("walk_threshold", "brass", 0.0, -1302.0, 0.0, 2.4, 420.0, 10.0)
    bump("walks")


def canopy(f):
    """The glass entrance canopy: a dark roof blade on stone posts, brass edges and downlights."""
    CW, CD = 520.0, 258.0
    cy = -HD - CD / 2.0
    f.box("can_roof", "dark_metal", 0.0, cy, 320.0, 344.0, 2 * CW, CD)
    f.box("can_roof_top", "white", 0.0, cy, 344.0, 346.0, 2 * CW - 20.0, CD - 20.0)
    for (yy, sy) in ((-HD - 1.5, 3.0), (-HD - CD, 6.0)):
        f.box("can_edge", "brass", 0.0, yy, 320.0, 326.0, 2 * CW, sy)
    for sx in (-1.0, 1.0):
        f.box("can_edge", "brass", sx * CW, cy, 320.0, 326.0, 6.0, CD)
        f.box("can_post", "steel", sx * (CW - 60.0), -1490.0, 0.0, 320.0, 10.0, 10.0)
        f.box("can_post_base", "dark_metal", sx * (CW - 60.0), -1490.0, 0.0, 6.0, 22.0, 22.0)
    for px in (-360.0, -180.0, 0.0, 180.0, 360.0):
        f.cyl("can_down", "dark_metal", px, cy, 314.0, 320.0, 7.0)
        f.ell("can_down_glow", "bulb_warm", px, cy, 312.0, 5.0, 5.0, 1.5)
    bump("canopies")


def shell(f, name):
    """The hall's shell: floor, glass curtain walls, stone back wall, roof with skylight, coves."""
    # floor: stone field, a pale runway under the plinths, brass inlays
    f.box("floor_field", "granite", 0.0, 0.0, 0.0, FL, W - 40.0, D - 40.0)
    f.box("floor_runway", "white", 0.0, -350.0, FL, FL + 0.6, 3600.0, 940.0)
    for sy in (-1.0, 1.0):
        f.box("runway_brass", "brass", 0.0, sy * 472.0, FL + 0.6, FL + 1.4, 3600.0, 4.0)
    # back wall with wainscot and the brand niche
    f.box("back_wall", "white", 0.0, HD - 15.0, 0.0, H, W, 30.0)
    f.box("back_wainscot", "int_dark", 0.0, HD - 32.0, 0.0, 120.0, W - 100.0, 4.0)
    f.box("back_wainscot_cap", "brass", 0.0, HD - 32.0, 120.0, 122.0, W - 100.0, 5.0)
    f.box("brand_back", "int_dark", 0.0, HD - 34.0, 124.0, 340.0, 1500.0, 4.0)
    f.box("brand_glow", "glow_warm", 0.0, HD - 36.5, 336.0, 340.0, 1460.0, 1.5)
    f.text("brand_name", name, 0.0, HD - 39.0, 230.0, 44.0, (245, 240, 230), yaw=-90.0)
    # corner piers
    for sx in (-1.0, 1.0):
        f.box("corner_pier", "dark_metal", sx * (HW - 30.0), -HD + 30.0, 0.0, H, 60.0, 60.0)
    # side fronts: glass to y 300, stone behind the mezzanine
    sy_mid, sy_len = (-1290.0 + 305.0) / 2.0, 1595.0
    for sx in (-1.0, 1.0):
        f.box("side_stone", "white", sx * (HW - 15.0), (300.0 + HD) / 2.0, 0.0, H, 30.0, HD - 300.0)
        f.box("side_stone_cap", "brass", sx * (HW - 15.0), (300.0 + HD) / 2.0, 120.0, 122.0, 32.0, HD - 300.0)
        f.box("side_glass", "glass", sx * (HW - 1.5), sy_mid, 0.0, H, 3.0, sy_len)
        f.box("side_sill", "black_metal", sx * HW, sy_mid, 0.0, 18.0, 10.0, sy_len)
        for i in range(6):
            py = -HD + 30.0 + i * (HD + 300.0 - 30.0) / 5.0
            f.box("side_mullion", "black_metal", sx * HW, py, 18.0, H - 60.0, 10.0, 8.0)
        f.box("side_transom", "black_metal", sx * HW, sy_mid, 396.0, 404.0, 8.0, sy_len)
        f.box("side_head", "black_metal", sx * HW, sy_mid, H - 60.0, H, 8.0, sy_len)
    # front glass wall: split at the doors, ends set inside the corner piers
    f.box("front_sill", "black_metal", -1132.5, -HD, 0.0, 18.0, 1825.0, 8.0)
    f.box("front_sill", "black_metal", 1132.5, -HD, 0.0, 18.0, 1825.0, 8.0)
    f.box("front_glass", "glass", -1132.5, -HD, 18.0, 700.0, 1825.0, 3.0)
    f.box("front_glass", "glass", 1132.5, -HD, 18.0, 700.0, 1825.0, 3.0)
    f.box("front_head", "black_metal", 0.0, -HD, 700.0, H, 2 * HW - 60.0, 8.0)
    f.box("front_transom", "black_metal", 0.0, -HD, 396.0, 404.0, 2 * HW - 60.0, 8.0)
    f.box("front_transom2", "black_metal", 0.0, -HD, 636.0, 642.0, 2 * HW - 60.0, 8.0)
    n = 12
    for i in range(n + 1):
        mx = -2025.0 + i * 4050.0 / n
        if abs(mx) < 260.0:
            continue                       # door frame stands there
        f.box("front_mullion", "black_metal", mx, -HD, 18.0, 700.0, 10.0, 8.0)
    # doors: brass frame, glass leaves, pulls
    for sx in (-1.0, 1.0):
        f.box("door_frame", "brass", sx * 214.0, -HD, 0.0, 320.0, 16.0, 10.0)
        f.box("door_glass", "lobby_glass", sx * 105.0, -HD - 1.0, 2.0, 300.0, 204.0, 5.0)
        f.box("door_stile", "brass", sx * 204.0, -HD - 1.0, 2.0, 300.0, 6.0, 6.0)
        f.box("door_pull", "brass", sx * 160.0, -HD - 4.0, 120.0, 220.0, 4.0, 4.0)
    f.box("door_header", "brass", 0.0, -HD, 300.0, 318.0, 460.0, 10.0)
    # facade name band on the front head
    f.box("fascia_band", "dark_metal", 0.0, -HD - 2.0, 706.0, 770.0, 1800.0, 4.0)
    f.box("fascia_glow", "glow_warm", 0.0, -HD - 4.5, 712.0, 764.0, 1760.0, 1.2)
    f.text("fascia_name", name, 0.0, -HD - 6.0, 738.0, 32.0, (30, 28, 26), yaw=-90.0)
    # roof round the skylight opening (x -1200..1200, y -900..-300)
    f.box("roof_s", "white", 0.0, -1150.0, H, H + 60.0, 2 * HW + 200.0, 500.0)
    f.box("roof_n", "white", 0.0, 550.0, H, H + 60.0, 2 * HW + 200.0, 1700.0)
    f.box("roof_w", "white", -1700.0, -600.0, H, H + 60.0, 1000.0, 600.0)
    f.box("roof_e", "white", 1700.0, -600.0, H, H + 60.0, 1000.0, 600.0)
    # skylight curb, glazing, mullions and brass edge bars
    f.box("sky_curb_s", "white", 0.0, -915.0, H + 60.0, H + 100.0, 2430.0, 30.0)
    f.box("sky_curb_n", "white", 0.0, -285.0, H + 60.0, H + 100.0, 2430.0, 30.0)
    f.box("sky_curb_w", "white", -1215.0, -600.0, H + 60.0, H + 100.0, 30.0, 600.0)
    f.box("sky_curb_e", "white", 1215.0, -600.0, H + 60.0, H + 100.0, 30.0, 600.0)
    f.box("sky_glass", "glass", 0.0, -600.0, H + 100.0, H + 103.0, 2460.0, 660.0)
    for i in range(5):
        f.box("sky_mullion", "black_metal", -960.0 + i * 480.0, -600.0, H + 103.0, H + 106.0, 8.0, 660.0)
    for sy in (-1.0, 1.0):
        f.box("sky_trim", "brass", 0.0, -600.0 + sy * 322.0, H + 103.0, H + 105.0, 2460.0, 8.0)
    for sx in (-1.0, 1.0):
        f.box("sky_trim", "brass", sx * 1222.0, -600.0, H + 103.0, H + 105.0, 8.0, 660.0)
    # parapet and cap
    f.box("para_s", "white", 0.0, -HD - 100.0 + 15.0, H + 60.0, H + 120.0, 2 * HW + 200.0, 30.0)
    f.box("para_n", "white", 0.0, HD + 100.0 - 15.0, H + 60.0, H + 120.0, 2 * HW + 200.0, 30.0)
    f.box("para_w", "white", -HW - 85.0, 0.0, H + 60.0, H + 120.0, 30.0, 2 * HD + 140.0)
    f.box("para_e", "white", HW + 85.0, 0.0, H + 60.0, H + 120.0, 30.0, 2 * HD + 140.0)
    f.box("para_cap_s", "brass", 0.0, -HD - 100.0 + 15.0, H + 120.0, H + 123.0, 2 * HW + 220.0, 50.0)
    f.box("para_cap_n", "brass", 0.0, HD + 100.0 - 15.0, H + 120.0, H + 123.0, 2 * HW + 220.0, 50.0)
    f.box("para_cap_w", "brass", -HW - 85.0, 0.0, H + 120.0, H + 123.0, 50.0, 2 * HD + 140.0)
    f.box("para_cap_e", "brass", HW + 85.0, 0.0, H + 120.0, H + 123.0, 50.0, 2 * HD + 140.0)
    # ceiling coves and track spots
    for sy in (-1.0, 1.0):
        f.box("cove_channel", "dark_metal", 0.0, sy * (HD - 120.0), H - 10.0, H, 2 * HW - 260.0, 30.0)
        f.box("cove_glow", "glow_warm", 0.0, sy * (HD - 120.0), H - 14.0, H - 10.0, 2 * HW - 300.0, 20.0)
    for sx in (-1.0, 1.0):
        f.box("cove_channel", "dark_metal", sx * (HW - 120.0), 0.0, H - 10.0, H, 30.0, 2 * HD - 300.0)
        f.box("cove_glow", "glow_warm", sx * (HW - 120.0), 0.0, H - 14.0, H - 10.0, 20.0, 2 * HD - 340.0)
    track(f, -1800.0, 1800.0, -900.0, H)
    track(f, -1800.0, 1800.0, 120.0, H)
    roof_plant(f)
    bump("shells")


def roof_plant(f):
    """HVAC units, a lift overrun and a vent stack on the roof, behind the skylight."""
    for (px, py, w, d) in ((-1500.0, 700.0, 420.0, 260.0), (1300.0, 700.0, 360.0, 240.0)):
        f.box("hvac_base", "concrete", px, py, H + 60.0, H + 66.0, w + 20.0, d + 20.0)
        f.box("hvac_body", "steel", px, py, H + 66.0, H + 148.0, w, d)
        f.box("hvac_louver", "dark_metal", px, py - d / 2.0 - 1.0, H + 78.0, H + 136.0, w - 40.0, 2.0)
        f.cyl("hvac_fan", "dark_metal", px, py, H + 148.0, H + 154.0, min(w, d) * 0.28)
        f.box("hvac_grille", "black_metal", px, py, H + 154.0, H + 156.0, min(w, d) * 0.5, min(w, d) * 0.5)
    f.box("lift_box", "white", -1700.0, 1000.0, H + 60.0, H + 180.0, 260.0, 220.0)
    f.box("lift_cap", "brass", -1700.0, 1000.0, H + 180.0, H + 183.0, 270.0, 230.0)
    f.cyl("vent_stack", "steel", 1700.0, 1050.0, H + 60.0, H + 180.0, 14.0)
    f.cyl("vent_cap", "dark_metal", 1700.0, 1050.0, H + 180.0, H + 188.0, 20.0)
    bump("roof plant")


def track(f, x0, x1, y, z):
    f.box("track_rail", "black_metal", (x0 + x1) / 2.0, y, z - 4.0, z, x1 - x0, 4.0)
    n = int((x1 - x0) / 260.0)
    for i in range(n + 1):
        px = x0 + i * (x1 - x0) / max(1, n)
        f.cyl("track_head", "dark_metal", px, y, z - 18.0, z - 4.0, 6.0)
        f.ell("track_glow", "bulb_warm", px, y, z - 20.0, 4.0, 4.0, 1.5)
    bump("track lights", n + 1)


def mezzanine(f, name):
    """The mezzanine slab over the back of the hall, its glass railing, the stair up and the
    upstairs lounge."""
    f.box("mezz_slab", "concrete", 0.0, (300.0 + HD - 30.0) / 2.0, MEZZ_Z, MEZZ_TOP, W - 30.0, HD - 330.0)
    f.box("mezz_soffit", "ceiling", 0.0, (300.0 + HD - 30.0) / 2.0, MEZZ_Z - 2.0, MEZZ_Z, W - 70.0, HD - 370.0)
    f.box("mezz_top", "stone_dark", 0.0, 775.0, MEZZ_TOP, MEZZ_TOP + 1.5, W - 70.0, 950.0)
    for (x0, x1) in ((-HW + 15.0, 1740.0), (1960.0, HW - 15.0)):
        f.box("mezz_fascia", "dark_metal", (x0 + x1) / 2.0, 300.0, MEZZ_Z - 4.0, MEZZ_TOP, x1 - x0, 8.0)
        f.box("mezz_reveal", "brass", (x0 + x1) / 2.0, 296.0, MEZZ_TOP - 6.0, MEZZ_TOP - 2.0, x1 - x0, 1.0)
    for sy in (-1.0, 1.0):
        f.box("mezz_cove", "glow_warm", 0.0, 350.0 + sy * 40.0, MEZZ_Z - 4.0, MEZZ_Z - 2.0, W - 220.0, 8.0)
    railing(f, -HW + 35.0, 1740.0, 310.0, MEZZ_TOP + 1.5)
    railing(f, 1960.0, HW - 35.0, 310.0, MEZZ_TOP + 1.5)
    stair(f)
    upstairs_lounge(f, name)


def railing(f, x0, x1, y, z0):
    mid, ln = (x0 + x1) / 2.0, x1 - x0
    f.box("rail_shoe", "dark_metal", mid, y, z0, z0 + 6.0, ln, 10.0)
    n = max(1, int(ln / 300.0))
    for i in range(n + 1):
        px = x0 + i * ln / n
        f.box("rail_post", "dark_metal", px, y, z0 + 6.0, z0 + 106.0, 6.0, 6.0)
    f.box("rail_glass", "glass", mid, y, z0 + 10.0, z0 + 96.0, ln - 6.0, 2.0)
    f.box("rail_top", "steel", mid, y, z0 + 106.0, z0 + 110.0, ln + 4.0, 8.0)
    f.box("rail_cap", "brass", mid, y, z0 + 110.0, z0 + 112.0, ln + 4.0, 6.0)
    bump("railings")


def stair(f):
    """A stone stair from the showroom floor to the mezzanine: two steel stringers, floating
    treads with brass nosings, steel handrails and posts."""
    x = 1850.0
    y0, y1 = -400.0, 300.0
    z0, z1 = FL, MEZZ_TOP
    rise, run = z1 - z0, y1 - y0
    n = 20
    ang = math.degrees(math.atan2(rise, run))
    length = math.hypot(run, rise)
    for sx in (-1.0, 1.0):
        f.box("stair_stringer", "dark_metal", x + sx * 92.0, (y0 + y1) / 2.0,
              z0 + rise / 2.0 - 8.0, z0 + rise / 2.0 + 12.0, length, 10.0, yaw=90.0, pitch=ang)
        f.box("stair_rail", "steel", x + sx * 97.0, (y0 + y1) / 2.0,
              z0 + rise / 2.0 + 94.0, z0 + rise / 2.0 + 100.0, length + 30.0, 6.0, yaw=90.0, pitch=ang)
        for i in range(0, n, 4):
            py = y0 + (i + 0.5) * run / n
            pz = z0 + (i + 1) * rise / n
            f.cyl("stair_post", "steel", x + sx * 97.0, py, pz, pz + 100.0, 2.2)
    for i in range(n):
        ty = y0 + (i + 0.5) * run / n
        top = z0 + (i + 1) * rise / n
        f.box("stair_tread", "white", x, ty, top - 6.0, top, 180.0, run / n + 2.0)
        f.box("stair_nose", "brass", x, ty - run / n / 2.0 - 0.5, top - 6.0, top - 4.5, 180.0, 2.0)
    bump("stairs")


def upstairs_lounge(f, name):
    """The mezzanine lounge: two sofa groups, armchairs facing the hall, a champagne bar,
    planters, candles and pendants, on the mezzanine floor top."""
    z = MEZZ_TOP + 1.5
    rug(f, -1300.0, 800.0, z, 560.0, 420.0, "fabric_cream")
    sofa(f, -1300.0, 1000.0, z, yaw=0.0, length=240.0, mk="fabric_navy")
    sofa(f, -1300.0, 600.0, z, yaw=180.0, length=240.0, mk="fabric_cream")
    coffee_table(f, -1300.0, 800.0, z, 140.0, 76.0)
    rug(f, 1150.0, 800.0, z, 520.0, 400.0, "fabric_sage")
    sofa(f, 1150.0, 1000.0, z, yaw=0.0, length=220.0, mk="fabric_sage")
    sofa(f, 1150.0, 600.0, z, yaw=180.0, length=220.0, mk="fabric_cream")
    coffee_table(f, 1150.0, 800.0, z, 130.0, 70.0)
    for i, px in enumerate((-500.0, 0.0, 500.0)):
        sofa(f, px, 470.0, z, yaw=0.0, length=100.0, mk="fabric_cream" if i % 2 else "fabric_navy")
    for px in (-1980.0, 1980.0):
        shrub_planter(f, px, 1180.0, z, 52.0)
    champagne_bar(f, name, z)
    art_panel(f, -700.0, HD - 34.0, z + 190.0, 180.0, 130.0, yaw=0.0, mk="neon")
    art_panel(f, 1500.0, HD - 34.0, z + 190.0, 180.0, 130.0, yaw=0.0, mk="neon_pink")
    for px, py in ((-1800.0, 800.0), (-800.0, 800.0), (700.0, 800.0), (1700.0, 800.0)):
        pendant(f, px, py, H - 4.0, drop=240.0, size=30.0)
    f.text("mezz_name", "THE MEZZANINE", 0.0, HD - 38.0, z + 300.0, 12.0, (240, 232, 216), yaw=-90.0)


def ground_lounge(f, name):
    """The ground-floor pieces: bar, lounge group, reception, display wall."""
    lounge_bar(f, name, FL)
    rug(f, 900.0, 850.0, FL, 620.0, 430.0, "fabric_navy")
    sofa(f, 900.0, 1010.0, FL, yaw=0.0, length=240.0, mk="fabric_cream")
    sofa(f, 900.0, 690.0, FL, yaw=180.0, length=240.0, mk="fabric_navy")
    coffee_table(f, 900.0, 850.0, FL, 140.0, 76.0)
    sofa(f, 560.0, 850.0, FL, yaw=90.0, length=100.0, mk="fabric_sage")
    sofa(f, 1240.0, 850.0, FL, yaw=-90.0, length=100.0, mk="fabric_sage")
    reception(f, name, FL)
    # a low design table with colour samples by the east glass
    f.box("sample_table", "dark_metal", 1700.0, -700.0, FL, FL + 72.0, 160.0, 80.0)
    f.box("sample_top", "marble", 1700.0, -700.0, FL + 72.0, FL + 76.0, 180.0, 94.0)
    for i in range(6):
        f.box("sample_swatch", ["paint_red", "paint_silver", "paint_black", "paint_white",
                                "neon", "brass"][i], 1650.0 + i * 22.0, -700.0, FL + 76.0, FL + 77.2,
              16.0, 44.0)
    f.box("sample_panel", "dark_metal", 1700.0, -748.0, FL + 20.0, FL + 62.0, 130.0, 2.0)
    f.box("sample_panel_glow", "glow_warm", 1700.0, -749.4, FL + 24.0, FL + 58.0, 118.0, 0.8)
    f.text("sample_text", "SPECIFICATION", 1700.0, -751.2, FL + 41.0, 7.0, (30, 28, 26), yaw=-90.0)
    shrub_planter(f, -1980.0, 600.0, FL, 52.0)
    shrub_planter(f, 1980.0, 600.0, FL, 52.0)
    f.light("hall_light", 0.0, -350.0, 640.0, 500.0, 2200.0, (255, 236, 210))
    f.light("bar_light", -1200.0, 850.0, 300.0, 250.0, 900.0, (255, 200, 140))
    f.light("rec_light", -1550.0, -1000.0, 420.0, 180.0, 700.0, (255, 226, 190))
    f.light("mezz_light", 0.0, 780.0, 690.0, 350.0, 1600.0, (255, 214, 170))
    f.light("entry_light", 0.0, -1440.0, 300.0, 150.0, 700.0, (255, 226, 190))


def forecourt(f, name, rng):
    """Walk, canopy, palms, hedges, planters, bollards and the pylon sign round the pad."""
    entrance_walk(f)
    canopy(f)
    for px, py in ((-2450.0, -1650.0), (2450.0, -1650.0), (-2450.0, 1650.0), (2450.0, 1650.0)):
        palm(f, px, py, -4.0, height=560.0 + rng.choice((0.0, 40.0, 80.0)))
    for sx in (-1.0, 1.0):
        hedge(f, sx * 1400.0, -1610.0, -4.0, 1700.0)
        shrub_planter(f, sx * 650.0, -1420.0, 0.0, 58.0)
        for py in (-1470.0, -1390.0):
            bollard(f, sx * 340.0, py, 0.0)
    pylon(f, 2420.0, -900.0, -4.0, name)
    bench(f, -900.0, -1420.0, 0.0, yaw=0.0)
    bench(f, 900.0, -1420.0, 0.0, yaw=0.0)
    bump("forecourts")


def pylon(f, lx, ly, z, name):
    f.box("py_base", "stone", lx, ly, z, z + 16.0, 130.0, 130.0)
    f.box("py_column", "dark_metal", lx, ly, z + 16.0, z + 470.0, 60.0, 60.0)
    f.box("py_column_cap", "brass", lx, ly, z + 470.0, z + 476.0, 66.0, 66.0)
    f.box("py_board", "black_metal", lx, ly - 38.0, z + 420.0, z + 560.0, 280.0, 20.0)
    f.box("py_face", "glow_warm", lx, ly - 49.0, z + 426.0, z + 554.0, 264.0, 1.2)
    f.box("py_reveal", "brass", lx, ly - 48.2, z + 424.0, z + 428.0, 270.0, 1.6)
    f.text("py_name", name, lx, ly - 51.0, z + 490.0, 20.0, (30, 28, 26), yaw=-90.0)
    bump("pylons")


def build_showroom(b, cx, cy, gz, foot, yaw, name, cars, rng):
    """The whole showroom on its site: pad, hall, mezzanine, lounges, displays and forecourt."""
    pf = Frame(b, cx, cy, gz, yaw)
    pad(pf, foot - gz)
    f = Frame(b, cx, cy, gz + PAD_TOP, yaw)
    shell(f, name)
    mezzanine(f, name)
    ground_lounge(f, name)
    for i, (car_name, paint, cyaw) in enumerate(cars):
        car_display(f, -1400.0 + i * 1300.0, -350.0, FL, car_name, paint, cyaw)
    forecourt(f, name, rng)


# ------------------------------------------------------------------ site search
def land(clear, x, y):
    """Top z of the land at x, y: clear.ground, but None over water (or no ground)."""
    z = clear.ground(x, y)
    if z is None or abs(z - CP.WATER_Z) <= WATER_TOL:
        return None
    return z


def keepout(x, y):
    if RWK is None:
        return False
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception:  # noqa: BLE001
        return False


def sample_pts(cx, cy, yaw, hw, hd, n):
    """(n+1)^2 points across the turned rectangle centred cx, cy."""
    pts = []
    for i in range(n + 1):
        u = -1.0 + 2.0 * i / n
        for j in range(n + 1):
            v = -1.0 + 2.0 * j / n
            pts.append(rel(cx, cy, yaw, u * hw, v * hd))
    return pts


def footprint_aabb(cx, cy, yaw, hw, hd):
    xs, ys = [], []
    for lx in (-hw, hw):
        for ly in (-hd, hd):
            x, y = rel(cx, cy, yaw, lx, ly)
            xs.append(x)
            ys.append(y)
    return min(xs), max(xs), min(ys), max(ys)


def try_site(batch, clear, block, district, name, cars, rng):
    """Try the block for a showroom site. Returns (cx, cy, gz) when built, else None."""
    bx0, bx1, by0, by1 = OP.block(block)
    bcx, bcy = (bx0 + bx1) / 2.0, (by0 + by1) / 2.0
    hw, hd = SITE_HW, SITE_HD
    offsets = [(0.0, 0.0), (0.0, 1800.0), (0.0, -1800.0)]
    for (ox, oy) in offsets:
        cx, cy = bcx + ox, bcy + oy
        if (cx - hw < bx0 + 500.0 or cx + hw > bx1 - 500.0
                or cy - hd < by0 + 500.0 or cy + hd > by1 - 500.0):
            continue
        # face the nearest street of the block
        yaw = min((cy - by0, 0.0), (by1 - cy, 180.0), (cx - bx0, 270.0), (bx1 - cx, 90.0))[1]
        if any(keepout(qx, qy) for qx, qy in sample_pts(cx, cy, yaw, hw, hd, 2)):
            log("skip %s (%s): inside the River Walk keep-out" % (block, district))
            continue
        zs = []
        bad = False
        for (qx, qy) in sample_pts(cx, cy, yaw, hw - 150.0, hd - 150.0, 2):
            z = land(clear, qx, qy)
            if z is None:
                bad = True
                break
            zs.append(z)
        if bad:
            log("skip %s (%s): no land (water or nothing under it)" % (block, district))
            continue
        if max(zs) - min(zs) > FLAT_TOL:
            log("skip %s (%s): ground varies %.0f cm over limit %.0f"
                % (block, district, max(zs) - min(zs), FLAT_TOL))
            continue
        gz = max(zs)
        ax0, ax1, ay0, ay1 = footprint_aabb(cx, cy, yaw, hw, hd)
        if not clear.is_clear(ax0, ax1, ay0, ay1, gz - 40.0, gz + 1000.0,
                              what="showroom %s (%s) at (%.0f, %.0f)" % (block, district, cx, cy)):
            continue
        # dense ground check before building: the pad is carried to the lowest ground
        zs = []
        bad = False
        for (qx, qy) in sample_pts(cx, cy, yaw, hw - 100.0, hd - 100.0, 4):
            z = land(clear, qx, qy)
            if z is None:
                bad = True
                break
            zs.append(z)
        if bad:
            log("skip %s (%s): a dense ground sample found no land" % (block, district))
            continue
        if max(zs) - min(zs) > 600.0:
            log("skip %s (%s): ground varies %.0f cm under the pad"
                % (block, district, max(zs) - min(zs)))
            continue
        gz = max(zs)
        foot = min(zs) - 40.0
        top = gz + 1000.0
        if not clear.is_clear(ax0, ax1, ay0, ay1, gz - 40.0, top,
                              what="showroom %s (%s), dense ground" % (block, district)):
            continue
        local = Batch()
        snap = dict(COUNT)
        try:
            build_showroom(local, cx, cy, gz, foot, yaw, name, cars, rng)
        except Exception as e:  # noqa: BLE001
            COUNT.clear()
            COUNT.update(snap)
            log("showroom FAILED on %s (%s), nothing from it kept: %s\n%s"
                % (block, district, e, traceback.format_exc()[-1400:]))
            continue
        clear.claim(ax0, ax1, ay0, ay1, gz - 40.0, top)
        batch.merge(local)
        log("built %s on %s (%s) at (%.0f, %.0f), ground %.0f, facing yaw %.0f"
            % (name, block, district, cx, cy, gz, yaw))
        return cx, cy, gz
    return None


# ------------------------------------------------------------------ run
def run():
    load_assets()               # before anything is destroyed: a missing asset stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log("removed %d old %s* actors (no other actor touched)" % (len(gone), P))

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    built = []
    tried = 0
    for district in DISTRICTS:
        if len(built) >= MAX_SHOWROOMS:
            break
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log("skip district %s: %s" % (district, e))
            SKIPPED.append("%s (no blocks)" % district)
            continue
        placed = False
        for block in sorted(blocks, key=OP.seed)[:6]:
            if len(built) >= MAX_SHOWROOMS:
                break
            idx = len(built)
            name = SHOWROOM_NAMES[idx % len(SHOWROOM_NAMES)]
            cars = CAR_SETS[idx % len(CAR_SETS)]
            rng = random.Random(OP.seed(P + block))
            tried += 1
            at = try_site(batch, clear, block, district, name, cars, rng)
            if at is not None:
                built.append("%s (%s, %s) at (%.0f, %.0f)" % (name, district, block, at[0], at[1]))
                placed = True
                break
        if not placed:
            SKIPPED.append("%s (nothing fitted)" % district)
            log("%s: no block had room for a showroom" % district)

    batch.flush()
    log("showrooms built: %d/%d %s" % (len(built), MAX_SHOWROOMS, ", ".join(built) or "none"))
    log("blocks tried: %d" % tried)
    log("placed: " + (", ".join("%s %d" % (k, v) for k, v in sorted(COUNT.items())) or "nothing"))
    log("skipped: " + (("; ".join(SKIPPED) + f"; spots not clear: {clear.skipped}") if SKIPPED
                       else "none; spots not clear: %d" % clear.skipped))


def write_log():
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


try:
    run()
except Exception as e:  # noqa: BLE001
    log("FAILED: %s\n%s" % (e, traceback.format_exc()[-2000:]))
try:
    write_log()
except Exception:  # noqa: BLE001
    pass
