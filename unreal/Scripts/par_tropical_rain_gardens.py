"""par_tropical_rain_gardens: tropical rain gardens, misty glass-roof gardens with palms,
waterfalls and a lounge cafe (SWARM.md job 1043 of the office swarm).

SWARM.md job table row 1043, word for word:
"| 1043 | `par_tropical_rain_gardens` | Tropical rain gardens: misty glass-roof gardens with
palms, waterfalls and a lounge cafe | `ptrgx_` | `City/Paradise/RainGardens` |  | open |"

Governing rules (unreal/Jobs/RULES.md, read in full, and the Dec 13 utopia rule at the top of
SWARM.md): additions only - never delete or rename a file, never change anything that is not
this job's; spawn and change only actors whose label starts with ptrgx_; make this job's own
materials in its own folder rather than editing shared ones; keep out of the tower and the
office (/Game/Tower, /Game/Lobby, /Game/Reception, /Game/Floors89, /Game/FurnitureHQ,
/Game/Furniture/, /Game/Branding, /Game/Interact, /Game/Maps, /Game/Minimap); no save, asset
delete or shell calls in the script. Every spot is checked first with city_clear.Clearance and
claimed after it is built; things stand on clear.ground(x, y), never on a guessed height; the
River Walk keep-out (rw_keepout.py) is never entered. Invented names only, no people, no real
brands, no browns on furniture. It never builds on Ryan's tower (protected in city_clear) or
inside another job's footprint - a blocked spot is skipped and logged, never half-built.

What it builds (label prefix ptrgx_, folder City/Paradise/RainGardens): up to TWO tropical
rain gardens (misty glass-roof garden pavilions), one per district at most, found at run time
on the first clear flat block centre in each district tried, in order: gardens, wellness,
lakeside, campus, resort, techpark, estates, hillside, oldtown, sports (ring 2 / ring 3 park
districts from outskirts_plan.py). A site is a 52 x 38 m stone terrace (guard-checked 3 m
beyond) on dry traced land varying at most 250 cm, fully clear of every existing actor.
- the glasshouse: a low stone stem wall with a dark sill, corner and bay posts, full glass
  wall panels with a glazed double door on the south face under a transom, and a pitched
  glass roof (8 faceted glass bays a slope, dark rafters at every bay line, eave beams, a
  ridge beam with brass cap and end finials, tiered glass gables east and west). Mist nozzles
  hang under the ridge with soft mist banks below them.
- inside: a three-step rock waterfall in the west end (boulder-capped steps, a top pool,
  three falling water sheets with foam where each lands, splash mist) falling into an
  elliptical koi pond (stone rim with pale coping, dark floor, open water, koi under the
  surface, lily pads with blooms) crossed by a railed footbridge; a paved loop walk round
  the pond with spur paths to the door, the beds and the cafe; planted soil beds along the
  north and south glass with palms (the real SM_ext_palm mesh where present, a turned
  engine-shape palm as fallback), two broadleaf trees, banana plants, shrub and fern clumps
  and flower clumps; mist banks drifting low over the pond and beds.
- the lounge cafe in the east end: a counter with a pale top, a warm glow strip under the
  lip, a brass foot rail and four stools, a back-bar shelf unit with three lit bottle rows
  and a sign panel carrying the cafe's invented name, a slatted pergola canopy overhead
  with pendant lanterns, three round cafe tables with drinks and chairs facing them, and
  festoon spans under the ridge and across the door. Warm and cool point lights, no shadow
  casting lights (the rest of the glow is emissive).
- round the glasshouse on its terrace: four planted corner planters with palms and shrubs,
  bollard lanterns along the entrance approach, entrance steps at the terrace edge, and a
  pylon sign with the garden's invented name. Repeated parts share one
  InstancedStaticMeshComponent actor per part and material across both gardens.

Materials: mostly existing project materials (first choice first; a key with nothing loadable
stops the run before anything is destroyed), plus three flat materials made in this job's
folder (/Game/City/Paradise/RainGardens): M_Ptrgx_Mist, M_Ptrgx_Fallsheet and
M_Ptrgx_DeepLeaf. No other new assets; engine shapes only apart from the palm mesh.

Safety: the ONLY actors ever destroyed are ptrgx_* from a previous run of this script
(destroyed after every existing material has loaded and the own materials are made, so a
missing asset stops the run first). Nothing existing is moved, hidden, re-materialled or
deleted; nothing is hidden by this job.

Run in the live editor (PC session only):
    py "Scripts/par_tropical_rain_gardens.py"
Log: par_tropical_rain_gardens.txt next to this script. Never saves. Safe to re-run
(destroys only ptrgx_* first). Units are cm, z is up.
Model: Muse Ember 1.1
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

P = "ptrgx_"
FOLDER = "City/Paradise/RainGardens"
GAME = "/Game/City/Paradise/RainGardens"

PD = "/Game/Bay/ParkDetail/"
BAY = "/Game/Bay/"
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
PALM = "/Game/Exterior/Props/SM_ext_palm"   # ~9.5 m palm, pivot at the base; optional (fallback below)
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

# Existing materials only, first choice first. Every path below is one already used by a merged
# swarm script (par_botanic_dome, par_rain_gardens_spas, par_tropical_trails) on this branch.
MATS = {
    "pave": [PD + "MI_ParkX_Pave"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "grass": [RB + "M_RBT_Lawn", PD + "MI_ParkX_Grass"],
    "soil": [PLZ + "M_PLZ_Soil", LX + "M_Lifex_Soil"],
    "stone": [PLZ + "M_PLZ_Stone", RB + "M_RB_PathGranite"],
    "stonedark": [PLZ + "M_PLZ_StoneDark", PLZ + "M_PLZ_Black"],
    "palestone": [SF + "M_SF_PaleStone", PLZ + "M_PLZ_White"],
    "white": [PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "M_SF_BrassGold", LX + "M_Lifex_Bronze"],
    "glass": [SF + "M_SF_Glass", RB + "M_RB_Glass"],
    "water": [PLZ + "M_PLZ_Water", BAY + "M_Bay_Water"],
    "foam": [PLZ + "M_PLZ_White"],
    "glow": [SG + "M_SGN_GlowWarm"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "lantern": [RB + "M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": [PD + "MI_ParkX_Leaf_lime"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_b", PD + "MI_ParkX_Leaf_shrub_c"],
    "bloom": [PD + "M_ParkX_Bloom"],
    "flower_white": [LX + "M_Lifex_FlowerWhite", PD + "M_ParkX_Bloom"],
    "flower_red": [LX + "M_Lifex_FlowerRed", PD + "M_ParkX_Bloom"],
    "flower_gold": [LX + "M_Lifex_FlowerGold", PD + "M_ParkX_Bloom"],
    "bark": [PD + "M_ParkX_Bark", PLZ + "M_PLZ_Trunk"],
    "fabric": [LX + "M_Lifex_UmbCream"],
    "tabletop": [LX + "M_Lifex_TableTop", SF + "M_SF_PaleStone"],
    "cushion_sage": [LX + "M_Lifex_UmbSage"],
    "cushion_cream": [LX + "M_Lifex_UmbCream"],
    "cushion_navy": [LX + "M_Lifex_UmbNavy"],
}

GARDEN_NAMES = ["THE MIST GARDENS", "VERDANT GLASSHOUSE"]
CAFE_NAMES = ["MISTLEAF CAFE", "THE FERNSIDE CAFE"]
DISTRICT_ORDER = ["gardens", "wellness", "lakeside", "campus", "resort",
                  "techpark", "estates", "hillside", "oldtown", "sports"]

SITE_HW, SITE_HD = 2600.0, 1900.0     # terrace half sizes: a 52 x 38 m site
GHX, GHY = 1700.0, 1100.0             # glasshouse half length (x) and half depth (y)
EAVE_Z, RIDGE_Z = 380.0, 620.0        # glasshouse wall top and roof ridge, above the terrace
FLAT_TOL = 250.0                      # max traced ground spread under a site (cm)
WATER_TOL = 5.0
MAX_GARDENS = 2
MAX_LIGHTS = 20

LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0}
M = {}
PALM_OK = [False]
_capped = [False]
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


# ------------------------------------------------------------------ assets
def load_materials():
    """Existing materials only, first choice first. A key with nothing loadable stops the run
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
    for path in (CUBE, CYL, SPHERE):
        if unreal.load_asset(path) is None:
            raise RuntimeError(f"missing engine mesh (should be on main): {path}")
    PALM_OK[0] = eal.does_asset_exist(PALM)
    log(f"materials: {len(M)} existing materials loaded, none created yet; "
        f"palm mesh {'present' if PALM_OK[0] else 'MISSING - turned engine palms instead'}")


def _node(mat, cls):
    return mel.create_material_expression(mat, cls, -400, -200)


def _const3(mat, rgb):
    e = _node(mat, unreal.MaterialExpressionConstant3Vector)
    e.set_editor_property("constant", unreal.LinearColor(float(rgb[0]), float(rgb[1]), float(rgb[2]), 1.0))
    return e


def _const(mat, value):
    e = _node(mat, unreal.MaterialExpressionConstant)
    e.set_editor_property("r", float(value))
    return e


def make_mat(name, rgb, rough=0.85, metal=0.0, emit=0.0):
    """One flat material in this job's folder, rebuilt if a previous run made it."""
    path = f"{GAME}/{name}"
    m = unreal.load_asset(path) if eal.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, GAME, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as ex:  # noqa: BLE001
        log(f"material {name}: used_with_instanced_static_meshes not set ({ex})")
    MP = unreal.MaterialProperty
    mel.connect_material_property(_const3(m, rgb), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(_const(m, rough), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(_const(m, metal), "", MP.MP_METALLIC)
    if emit:
        mel.connect_material_property(
            _const3(m, (rgb[0] * emit, rgb[1] * emit, rgb[2] * emit)), "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def build_own_materials():
    """This job's own materials, in its own folder only: pale mist, bright falling water, deep leaf."""
    M["mist"] = make_mat("M_Ptrgx_Mist", (0.90, 0.95, 0.93), rough=1.0)
    M["fallsheet"] = make_mat("M_Ptrgx_Fallsheet", (0.55, 0.85, 0.88), rough=0.25, emit=0.35)
    M["deepleaf"] = make_mat("M_Ptrgx_DeepLeaf", (0.10, 0.32, 0.14), rough=0.9)
    log(f"own materials made in {GAME}: mist, fallsheet, deepleaf (+ {len(M) - 3} reused)")


# ------------------------------------------------------------------ instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent).
    mat None keeps the mesh's own materials (for the project palm mesh)."""
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a ptrgx_ actor to clean up
    a.set_folder_path(FOLDER)
    sm = unreal.load_asset(mesh)
    if sm is None:
        raise RuntimeError(f"mesh did not load for {label}: {mesh}")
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
    for _m in comp.get_materials():      # Map Check: ISM use flagged on the base material, or it warns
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
    return a


NO_SHADOW = ("glow", "bulb", "glass", "lantern", "bloom", "flower", "water", "mist",
             "fallsheet", "foam")


class Batch:
    """Queues instances by (part label, mesh, material key), plus project meshes under their own
    materials, text signs and point lights. box/cyl/ell take centre positions and full sizes
    (engine-centred 100 cm shapes). flush() makes one ISM actor per queue."""

    def __init__(self):
        self.q = {}
        self.qm = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in M:
            raise KeyError(f"material key {mk!r} is not loaded")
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

    def mesh_raw(self, label, meshpath, x, y, z, yaw, sx, sy=None, sz=None):
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        self.qm.setdefault((label, meshpath), []).append(xform(x, y, z, yaw, 0.0, 0.0, sx, sy, sz))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        for k, ts in other.qm.items():
            self.qm.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not (mk and any(w in mk for w in NO_SHADOW))
            ism_actor(f"{label}_{mk or 'mesh'}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      M[mk] if mk else None, ts, shadow)
            n += len(ts)
        for (label, mesh), ts in sorted(self.qm.items()):
            ism_actor(f"{label}_{mesh.rsplit('/', 1)[-1]}", mesh, None, ts, True)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q) + len(self.qm)} actors; "
            f"{len(self.texts)} signs; {len(self.lights)} lights queued")
        self.q, self.qm, self.texts, self.lights = {}, {}, [], []


_text_mat = [None, False]


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (0 faces +x)."""
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                   unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_label(P + f"{label}_{SEQ['text']}")
    a.set_folder_path(FOLDER + "/Signs")
    SEQ["text"] += 1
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
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
        if not _capped[0]:
            _capped[0] = True
            log(f"  light cap reached ({MAX_LIGHTS}): the rest of the lights are emissive only")
        return
    a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    a.set_actor_label(P + f"{label}_{SEQ['light']}")
    a.set_folder_path(FOLDER + "/Lights")
    SEQ["light"] += 1
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    c.set_editor_property("cast_shadows", False)
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


def aim(x0, y0, z0, x1, y1, z1):
    """Centre, yaw and pitch aiming a box's local +x from p0 to p1, plus its length."""
    dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
    hl = math.hypot(dx, dy)
    return ((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0,
            math.degrees(math.atan2(dy, dx)),
            math.degrees(math.atan2(-dz, hl)) if hl > 1e-6 else 0.0,
            math.sqrt(hl * hl + dz * dz))


def beam(b, label, mk, p0, p1, w, h, extra=0.0):
    """A straight bar of w x h section from world point p0 to p1 (a rafter, a water sheet)."""
    cx, cy, cz, yaw, pitch, ln = aim(p0[0], p0[1], p0[2], p1[0], p1[1], p1[2])
    b.box(label, mk, cx, cy, cz, ln + extra, w, h, yaw, pitch)


class Frame:
    """A local frame: lx along world +x at yaw 0, ly along world +y, z up from oz.
    box()/cyl() take bottom/top heights above the frame; boxc() takes a centre height."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def at3(self, lx, ly, lz):
        x, y = self.world(lx, ly)
        return x, y, self.oz + lz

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

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred at (lx, ly, zc); pitch -90 lays it along local +x, roll 90 along local +y."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw, pitch, roll)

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


# ------------------------------------------------------------------ planting and small parts
def shrub(f, rng, lx, ly, z0, s=1.0):
    f.ell("shrub", rng.choice(("shrub", "shrub", "deepleaf", "leaf")), lx, ly, z0 + 26.0 * s,
          34.0 * s, 30.0 * s, 26.0 * s, yaw=rng.uniform(0.0, 360.0))
    f.ell("shrub_top", "leaf2", lx, ly, z0 + 44.0 * s, 20.0 * s, 17.0 * s, 12.0 * s,
          yaw=rng.uniform(0.0, 360.0))
    bump("shrubs")


def fern(f, rng, lx, ly, z0, s=1.0):
    for _ in range(4):
        a = rng.uniform(0.0, 360.0)
        dx, dy = rel(0.0, 0.0, a, rng.uniform(0.0, 20.0) * s, 0.0)
        f.ell("fern", rng.choice(("leaf", "leaf2", "deepleaf")), lx + dx, ly + dy,
              z0 + rng.uniform(10.0, 22.0) * s, rng.uniform(16.0, 26.0) * s,
              rng.uniform(16.0, 26.0) * s, rng.uniform(8.0, 13.0) * s, yaw=a)
    bump("ferns")


def flower_clump(f, rng, lx, ly, z0):
    for _ in range(4):
        dx, dy = rel(0.0, 0.0, rng.uniform(0.0, 360.0), rng.uniform(0.0, 26.0), 0.0)
        h = rng.uniform(20.0, 38.0)
        f.cyl("flower_stem", "leaf2", lx + dx, ly + dy, z0 - 2.0, z0 + h, 0.9)
        f.ell("flower", rng.choice(("flower_white", "flower_red", "flower_gold", "bloom")),
              lx + dx, ly + dy, z0 + h + 2.0, rng.uniform(6.0, 10.0), rng.uniform(6.0, 10.0),
              rng.uniform(5.0, 7.0))
    bump("flower clumps")


def banana(f, rng, lx, ly, z0, s=1.0):
    """A banana plant: a short trunk with big leaves fanning out and drooping."""
    f.cyl("banana_trunk", "bark", lx, ly, z0 - 4.0, z0 + 85.0 * s, 7.0 * s)
    for k in range(rng.randint(5, 7)):
        a = k * 360.0 / 6.0 + rng.uniform(-14.0, 14.0)
        dx, dy = rel(0.0, 0.0, a, 20.0 * s, 0.0)
        f.ell("banana_leaf", rng.choice(("leaf", "deepleaf")), lx + dx, ly + dy,
              z0 + rng.uniform(90.0, 140.0) * s, 42.0 * s, 11.0 * s, 3.0 * s,
              yaw=a, pitch=rng.uniform(28.0, 52.0))
    bump("banana plants")


def palm(f, rng, lx, ly, z0, h):
    """A palm h cm tall. The project mesh (~9.5 m at scale 1, pivot at its base) where it
    loaded; otherwise a turned trunk with drooping frond masses."""
    if PALM_OK[0]:
        x, y = f.world(lx, ly)
        s = h / 950.0
        f.b.mesh_raw("palm", PALM, x, y, f.oz + z0 - 2.0, rng.uniform(0.0, 360.0),
                     s, s * rng.uniform(0.92, 1.08), s)
    else:
        r = 7.0 + h / 140.0
        f.cyl("palm_trunk", "bark", lx, ly, z0 - 4.0, z0 + h * 0.55, r)
        f.cyl("palm_trunk", "bark", lx, ly, z0 + h * 0.55 - 2.0, z0 + h * 0.88, r * 0.7)
        for k in range(9):
            a = k * 40.0 + rng.uniform(-14.0, 14.0)
            dx, dy = rel(0.0, 0.0, a, h * 0.16, 0.0)
            f.ell("palm_frond", rng.choice(("leaf", "deepleaf")), lx + dx, ly + dy,
                  z0 + h * rng.uniform(0.82, 0.97), h * 0.22, h * 0.055, h * 0.035,
                  yaw=a, pitch=rng.uniform(35.0, 55.0))
        f.ell("palm_crown", "deepleaf", lx, ly, z0 + h * 0.9, h * 0.11, h * 0.11, h * 0.07)
    bump("palms")


def broadleaf(f, rng, lx, ly, z0, h):
    """A tropical broadleaf tree under the glass: tapering trunk, limbs, layered crown."""
    r0 = 11.0 + h / 120.0
    f.cyl("tree_root", "bark", lx, ly, z0 - 16.0, z0 + 24.0, r0 * 1.55)
    f.cyl("tree_trunk", "bark", lx, ly, z0 - 16.0, z0 + h * 0.36, r0)
    f.cyl("tree_trunk", "bark", lx, ly, z0 + h * 0.36 - 2.0, z0 + h * 0.55, r0 * 0.72)
    for k in range(4):
        a = k * 90.0 + rng.uniform(-25.0, 25.0)
        dx, dy = rel(0.0, 0.0, a, h * 0.10, 0.0)
        f.rod("tree_limb", "bark", lx + dx, ly + dy, z0 + h * 0.52, h * 0.30, r0 * 0.36,
              yaw=a, pitch=-55.0)
    crown = h * 0.34
    for _ in range(8):
        a = rng.uniform(0.0, 360.0)
        dx, dy = rel(0.0, 0.0, a, rng.uniform(0.15, 0.6) * crown, 0.0)
        s = crown * rng.uniform(0.42, 0.6)
        f.ell("tree_crown", rng.choice(("leaf", "leaf2", "deepleaf")), lx + dx, ly + dy,
              z0 + h * rng.uniform(0.62, 0.88), s, s * rng.uniform(0.85, 1.1), s * 0.7, yaw=a)
    f.ell("tree_crown", "leaf", lx, ly, z0 + h * 0.9, crown * 0.52, crown * 0.52, crown * 0.4)
    bump("broadleaf trees")


def boulder(f, rng, lx, ly, z0, s):
    f.ell("boulder", rng.choice(("stone", "stonedark", "stone")), lx, ly, z0 + s * 0.28,
          s * rng.uniform(0.85, 1.2), s * rng.uniform(0.7, 1.05), s * rng.uniform(0.42, 0.62),
          yaw=rng.uniform(0.0, 360.0))
    bump("boulders")


def bollard(f, lx, ly, z0=0.0):
    f.cyl("bollard_base", "black", lx, ly, z0 - 1.0, z0 + 8.0, 13.0)
    f.cyl("bollard_post", "darkmetal", lx, ly, z0, z0 + 68.0, 4.5)
    f.ell("bollard_globe", "bulb", lx, ly, z0 + 78.0, 10.0, 10.0, 12.0)
    f.box("bollard_cap", "black", lx, ly, z0 + 86.0, z0 + 96.0, 22.0, 22.0)
    bump("bollard lanterns")


def mist_bank(f, rng, lx, ly, zc, rx, ry, n=3):
    """Soft low mist: thin pale ellipsoids stacked with jitter, sitting over water or beds."""
    for i in range(n):
        f.ell("mist", "mist", lx + rng.uniform(-rx * 0.25, rx * 0.25),
              ly + rng.uniform(-ry * 0.25, ry * 0.25), zc + i * rng.uniform(14.0, 26.0),
              rx * rng.uniform(0.7, 1.0), ry * rng.uniform(0.7, 1.0), rng.uniform(10.0, 18.0),
              yaw=rng.uniform(0.0, 360.0))
    bump("mist banks")


def festoon(f, p0, p1, sag=55.0):
    """A sagging wire with warm bulbs between two frame-local points."""
    w0, w1 = f.at3(*p0), f.at3(*p1)
    ln = math.hypot(w1[0] - w0[0], w1[1] - w0[1])
    n = max(4, int(math.ceil(ln / 260.0)))
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        pts.append((w0[0] + (w1[0] - w0[0]) * t, w0[1] + (w1[1] - w0[1]) * t,
                    w0[2] + (w1[2] - w0[2]) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        beam(f.b, "festoon_wire", "black", a, c, 1.4, 1.4)
    for p in pts[1:-1]:
        f.b.cyl("festoon_drop", "black", p[0], p[1], p[2] - 4.5, 9.0, 1.6)
        f.b.ell("festoon_bulb", "bulb", p[0], p[1], p[2] - 11.0, 4.2, 4.2, 5.8, yaw=0.0)
    bump("festoon spans")


# ------------------------------------------------------------------ terrace
def build_terrace(b, cx, cy, gz, foot):
    """Stone terrace platform: dark plinth from the lowest ground, pale paving on top with a
    darker border inlay. Returns the walking-surface height pz."""
    pz = gz + 30.0
    b.box("terrace_plinth", "stonedark", cx, cy, (foot + pz - 2.0) / 2.0,
          SITE_HW * 2.0, SITE_HD * 2.0, pz - 2.0 - foot)
    b.box("terrace_pave", "pave", cx, cy, pz - 1.0, SITE_HW * 2.0 - 60.0, SITE_HD * 2.0 - 60.0, 2.0)
    for sgn in (1.0, -1.0):
        b.box("terrace_border", "kerb", cx, cy + sgn * (SITE_HD - 90.0), pz + 1.0,
              SITE_HW * 2.0 - 120.0, 60.0, 2.0)
        b.box("terrace_border", "kerb", cx + sgn * (SITE_HW - 90.0), cy, pz + 1.0,
              60.0, SITE_HD * 2.0 - 120.0, 2.0)
    bump("terrace")
    return pz


def build_approach(f, rng):
    """Outside the glasshouse on the terrace: entrance approach, steps, corner planters,
    bollards and the pylon sign (all in the site frame, terrace top = local z 0)."""
    # approach path from the door (ly -1100) to the terrace south edge (ly -1900)
    f.box("approach_path", "pave", 0.0, -1500.0, 0.0, 6.0, 320.0, 800.0)
    f.box("approach_edge", "kerb", -168.0, -1500.0, 0.0, 9.0, 16.0, 800.0)
    f.box("approach_edge", "kerb", 168.0, -1500.0, 0.0, 9.0, 16.0, 800.0)
    # two broad steps down at the terrace south edge (foot of the plinth is buried; steps sit
    # on the terrace edge face, tops below the terrace top)
    f.box("entry_step_top", "stone", 0.0, -1935.0, -138.0, -2.0, 520.0, 70.0)
    f.box("entry_step_low", "stone", 0.0, -2005.0, -138.0, -28.0, 580.0, 70.0)
    bump("approach")
    for lx, ly in ((-260.0, -1350.0), (260.0, -1350.0), (-260.0, -1750.0), (260.0, -1750.0)):
        bollard(f, lx, ly)
    # four corner planters with a small palm and shrubs
    for sx in (-2150.0, 2150.0):
        for sy in (-1500.0, 1500.0):
            f.box("corner_planter", "stone", sx, sy, 0.0, 52.0, 600.0, 500.0)
            f.box("corner_planter_cap", "palestone", sx, sy, 52.0, 60.0, 640.0, 540.0)
            f.box("corner_soil", "soil", sx, sy, 52.0, 60.0, 540.0, 440.0)
            palm(f, rng, sx, sy, 60.0, rng.uniform(250.0, 300.0))
            shrub(f, rng, sx - 170.0, sy + 120.0, 60.0, 0.9)
            shrub(f, rng, sx + 170.0, sy - 120.0, 60.0, 0.9)
    bump("corner planters", 4)


def build_pylon(f, garden_name):
    """A pylon sign on the terrace south-east, facing the approach (south)."""
    f.box("pylon_base", "stone", 2250.0, -1620.0, 0.0, 84.0, 660.0, 90.0)
    f.box("pylon_panel", "black", 2250.0, -1620.0, 84.0, 252.0, 620.0, 12.0)
    f.box("pylon_glowband", "glow", 2250.0, -1628.0, 84.0, 96.0, 628.0, 4.0)
    size = min(30.0, 580.0 / max(1.0, len(garden_name) * 0.72))
    f.text("pylon_name", garden_name, 2250.0, -1632.0, 168.0, size, (255, 244, 224), yaw=-90.0)
    f.box("pylon_cap", "palestone", 2250.0, -1620.0, 252.0, 264.0, 680.0, 110.0)
    bump("pylon sign")


# ------------------------------------------------------------------ the glasshouse shell
def build_glasshouse(f, rng):
    """Stone stem wall, posts, glass walls with a glazed south door, and the pitched glass
    roof: faceted glass bays, rafters, eave and ridge beams, tiered gables, mist nozzles."""
    # stem wall and sill (south run leaves the door gap lx -425..425)
    runs = [(0.0, GHY, GHX * 2.0, 25.0), (-GHX, 0.0, 25.0, GHY * 2.0), (GHX, 0.0, 25.0, GHY * 2.0)]
    for (lx, ly, sx, sy) in runs:
        f.box("stem_wall", "stone", lx, ly, 0.0, 55.0, sx, sy)
        f.box("stem_sill", "darkmetal", lx, ly, 55.0, 75.0, sx, sy)
    for (lx0, lx1) in ((-GHX, -425.0), (425.0, GHX)):
        mid, ln = (lx0 + lx1) / 2.0, lx1 - lx0
        f.box("stem_wall", "stone", mid, -GHY, 0.0, 55.0, ln, 25.0)
        f.box("stem_sill", "darkmetal", mid, -GHY, 55.0, 75.0, ln, 25.0)
    bump("stem walls")
    # posts: long sides every 425 (the south centre post omitted for the door), ends at +-550, 0
    post_xs = [-GHX + i * 425.0 for i in range(9)]
    for px in post_xs:
        f.box("gh_post", "darkmetal", px, GHY, 55.0, EAVE_Z, 16.0, 16.0)
        if abs(px) > 1.0:
            f.box("gh_post", "darkmetal", px, -GHY, 55.0, EAVE_Z, 16.0, 16.0)
    for sgn in (-1.0, 1.0):
        for py in (-550.0, 0.0, 550.0):
            f.box("gh_post", "darkmetal", sgn * GHX, py, 55.0, EAVE_Z, 16.0, 16.0)
    # glass wall panels between posts, z 75..360 (a 20 cm header band closes the top)
    def long_run(south):
        ly = -GHY if south else GHY
        for a, b in zip(post_xs, post_xs[1:]):
            if south and abs((a + b) / 2.0) < 1.0:
                continue    # the door bay, glazed below as doors
            mid, w = (a + b) / 2.0, (b - a) - 18.0
            f.box("gh_glass", "glass", mid, ly, 75.0, 360.0, w, 4.0)
        f.box("gh_header", "darkmetal", 0.0, ly, 360.0, EAVE_Z, GHX * 2.0, 20.0)
    long_run(False)
    long_run(True)
    for sgn in (-1.0, 1.0):
        for a, b in ((-GHY, -550.0), (-550.0, 0.0), (0.0, 550.0), (550.0, GHY)):
            mid, w = (a + b) / 2.0, (b - a) - 18.0
            f.box("gh_glass", "glass", sgn * GHX, mid, 75.0, 360.0, 4.0, w)
        f.box("gh_header", "darkmetal", sgn * GHX, 0.0, 360.0, EAVE_Z, 20.0, GHY * 2.0)
    bump("glass walls")
    # glazed double doors in the south bay, with brass pulls, jambs and a transom over them
    for sx in (-205.0, 205.0):
        f.box("gh_door", "glass", sx, -GHY, 75.0, 300.0, 390.0, 5.0)
        f.box("gh_door_rail", "steel", sx, -GHY, 75.0, 85.0, 390.0, 11.0)
        f.box("gh_door_rail", "steel", sx, -GHY, 290.0, 300.0, 390.0, 11.0)
        f.box("gh_door_pull", "brass", sx * 0.12, -GHY + 9.0, 130.0, 200.0, 4.0, 4.0)
    for sx in (-425.0, 0.0, 425.0):
        f.box("gh_door_jamb", "darkmetal", sx, -GHY, 55.0, 360.0, 14.0, 14.0)
    f.box("gh_transom", "glass", 0.0, -GHY, 300.0, 360.0, 836.0, 4.0)
    f.box("gh_threshold", "palestone", 0.0, -GHY, 0.0, 10.0, 860.0, 60.0)
    bump("glass doors")
    # pitched glass roof: eave beams, ridge beam, rafters and faceted glass bays
    for sgn in (-1.0, 1.0):
        f.box("eave_beam", "darkmetal", 0.0, sgn * (GHY + 12.0), EAVE_Z - 18.0, EAVE_Z + 12.0,
              GHX * 2.0 + 60.0, 24.0)
    f.box("ridge_beam", "darkmetal", 0.0, 0.0, RIDGE_Z - 8.0, RIDGE_Z + 22.0, GHX * 2.0 + 60.0, 28.0)
    f.rod("ridge_cap", "brass", 0.0, 0.0, RIDGE_Z + 26.0, GHX * 2.0 + 40.0, 8.0, pitch=-90.0)
    for sx in (-GHX - 20.0, GHX + 20.0):
        f.ell("ridge_finial", "brass", sx, 0.0, RIDGE_Z + 26.0, 20.0, 20.0, 20.0)
    bump("roof beams")
    bay_xs = [-GHX + i * 425.0 for i in range(9)]
    for sgn in (-1.0, 1.0):
        for bx in bay_xs:      # rafters at every bay line, eave to ridge
            beam(f.b, "rafter", "darkmetal", f.at3(bx, sgn * (GHY + 18.0), EAVE_Z - 6.0),
                 f.at3(bx, sgn * 6.0, RIDGE_Z + 12.0), 20.0, 26.0, extra=12.0)
        for a, bnd in zip(bay_xs, bay_xs[1:]):   # one glass panel per bay, butted between rafters
            mid = (a + bnd) / 2.0
            beam(f.b, "roof_glass", "glass", f.at3(mid, sgn * GHY, EAVE_Z + 4.0),
                 f.at3(mid, 0.0, RIDGE_Z + 10.0), (bnd - a) - 20.0, 3.0, extra=8.0)
    bump("rafters", 18)
    bump("roof glass panels", 16)
    # tiered glass gables closing the roof ends (widths shrink up the slope)
    for sgn in (-1.0, 1.0):
        for (z0, z1, hw_) in ((EAVE_Z, 470.0, 940.0), (470.0, 555.0, 575.0), (555.0, RIDGE_Z - 6.0, 240.0)):
            f.box("gable_glass", "glass", sgn * GHX, 0.0, z0, z1, 4.0, hw_ * 2.0)
            f.box("gable_rail", "darkmetal", sgn * GHX, 0.0, z1 - 6.0, z1 + 2.0, 10.0, hw_ * 2.0 + 16.0)
    bump("gables")
    # mist nozzles under the ridge with small mist wisps below them
    for bx in bay_xs[1:-1]:
        f.cyl("mist_nozzle", "darkmetal", bx, 0.0, RIDGE_Z - 34.0, RIDGE_Z - 20.0, 5.0)
        f.ell("mist_wisp", "mist", bx, 0.0, RIDGE_Z - 70.0, 70.0, 55.0, 16.0)
    bump("mist nozzles", len(bay_xs) - 2)


# ------------------------------------------------------------------ waterfall and pond
POND = {"cx": -550.0, "cy": 0.0, "rx": 500.0, "ry": 460.0}


def pond_ok(x, y, pad=0.0):
    dx = (x - POND["cx"]) / (POND["rx"] + pad)
    dy = (y - POND["cy"]) / (POND["ry"] + pad)
    return dx * dx + dy * dy > 1.0


def build_falls_pond(f, rng):
    """A three-step rock waterfall at the west end falling east into an elliptical koi pond
    with a stone rim and a railed footbridge on its short axis."""
    # stepped rock mound against the west glass (each step's east face is the next fall)
    for (lx, sx, sy, zt) in ((-1420.0, 560.0, 1250.0, 170.0), (-1520.0, 360.0, 1050.0, 330.0),
                             (-1600.0, 200.0, 850.0, 470.0)):
        f.box("falls_rock", "stonedark", lx, 0.0, -4.0, zt, sx, sy)
    bump("falls steps", 3)
    for k in range(8):    # cap boulders along the top edges
        lx = -1660.0 + rng.uniform(-30.0, 60.0)
        ly = -330.0 + k * 95.0 + rng.uniform(-22.0, 22.0)
        boulder(f, rng, lx, ly, 452.0, rng.uniform(38.0, 62.0))
    for k in range(5):
        boulder(f, rng, -1480.0 + rng.uniform(-25.0, 25.0), rng.uniform(-430.0, 430.0), 312.0,
                rng.uniform(28.0, 46.0))
    bump("falls boulders", 13)
    # top pool on the highest step and the three falling sheets with foam at each landing
    f.cyl("falls_pool", "water", -1600.0, 0.0, 470.0, 484.0, 82.0, ry=300.0)
    for (p0, p1, fx, fz) in (((-1492.0, 0.0, 478.0), (-1332.0, 0.0, 336.0), -1310.0, 330.0),
                             ((-1332.0, 0.0, 336.0), (-1132.0, 0.0, 176.0), -1110.0, 170.0),
                             ((-1132.0, 0.0, 176.0), (-1020.0, 0.0, 48.0), -1005.0, 44.0)):
        beam(f.b, "falls_sheet", "fallsheet", f.at3(*p0), f.at3(*p1), 420.0, 5.0)
        f.ell("falls_foam", "foam", fx, 0.0, fz + 4.0, 42.0, 215.0, 7.0, yaw=90.0)
    bump("falls sheets", 3)
    mist_bank(f, rng, -1000.0, 0.0, 78.0, 210.0, 320.0, n=2)
    f.light("falls_light", -1050.0, 0.0, 330.0, 200.0, 1200.0, (200, 230, 255))
    # the koi pond: floor, water, two-course stone rim with pale coping
    cx, cy, rx, ry = POND["cx"], POND["cy"], POND["rx"], POND["ry"]
    f.cyl("pond_floor", "stonedark", cx, cy, 0.0, 10.0, rx + 36.0, ry + 36.0)
    f.cyl("pond_water", "water", cx, cy, 10.0, 42.0, rx - 8.0, ry - 8.0)
    n = 28
    per = math.pi * (3.0 * (rx + ry) - math.sqrt((3.0 * rx + ry) * (rx + 3.0 * ry)))
    seg = per / n - 2.0
    for k in range(n):
        a = 360.0 * k / n
        r = math.radians(a)
        x, y = cx + math.cos(r) * rx, cy + math.sin(r) * ry
        tx, ty = -math.sin(r) * rx, math.cos(r) * ry
        yaw = math.degrees(math.atan2(ty, tx))
        lf = f.sub(x - f.ox, y - f.oy, yaw - f.yaw)
        lf.box("pond_rim", "stone", 0.0, 0.0, 0.0, 62.0, seg, 64.0)
        lf.box("pond_cap", "palestone", 0.0, 0.0, 62.0, 68.0, seg, 74.0)
    bump("pond rim segments", n)
    for i in range(8):    # koi fully under the surface (water top 42, koi tops 40)
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(0.15, 0.65)
        mk = ("flower_red", "flower_white", "black")[i % 3]
        f.ell("koi", mk, cx + math.cos(math.radians(a)) * rx * rr,
              cy + math.sin(math.radians(a)) * ry * rr, 34.0, 24.0, 10.0, 6.0,
              yaw=rng.uniform(0.0, 360.0))
    bump("koi", 8)
    for i in range(5):    # lily pads proud of the surface, blooms on some
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(0.25, 0.7)
        x, y = cx + math.cos(math.radians(a)) * rx * rr, cy + math.sin(math.radians(a)) * ry * rr
        f.cyl("lily_pad", "leaf2", x, y, 42.0, 45.0, rng.uniform(20.0, 30.0))
        if i % 2 == 0:
            f.ell("lily_bloom", "flower_white" if i % 4 == 0 else "bloom", x, y, 50.0, 8.0, 8.0, 6.0)
    bump("lily pads", 5)
    # footbridge over the pond on its short axis, with steps to the loop walk at both ends
    bf = f.sub(cx, cy, 90.0)
    bf.box("bridge_deck", "palestone", 0.0, 0.0, 80.0, 92.0, 2 * ry + 340.0, 150.0)
    for sy in (-1.0, 1.0):
        bf.box("bridge_rail_top", "darkmetal", 0.0, sy * 70.0, 150.0, 157.0, 2 * ry + 340.0, 5.0)
        bf.box("bridge_rail_mid", "darkmetal", 0.0, sy * 70.0, 112.0, 117.0, 2 * ry + 340.0, 4.0)
        for k in range(8):
            lx = -(2 * ry + 340.0) / 2.0 + 70.0 + k * ((2 * ry + 200.0) / 7.0)
            bf.box("bridge_post", "darkmetal", lx, sy * 70.0, 92.0, 150.0, 5.0, 5.0)
    bump("footbridge")
    for sgn in (-1.0, 1.0):
        f.box("bridge_step", "palestone", cx, sgn * (ry + 215.0), 42.0, 74.0, 150.0, 90.0)
        f.box("bridge_step", "palestone", cx, sgn * (ry + 305.0), 0.0, 40.0, 150.0, 90.0)
        f.box("bridge_landing", "pave", cx, sgn * (ry + 395.0), 0.0, 6.0, 240.0, 180.0)
    bump("bridge steps", 4)
    mist_bank(f, rng, cx, cy, 84.0, rx * 0.55, ry * 0.5, n=3)


# ------------------------------------------------------------------ interior walks and planting
def build_walks(f):
    """The paved loop round the pond (north, south and east strips), the door spur and the
    spur east to the cafe stools. Tops sit at z 6 so beds and furniture butt on the terrace."""
    # south strip runs door-to-cafe; north strip stops at the north-east bed
    f.box("walk_south", "pave", -175.0, -660.0, 0.0, 6.0, 2650.0, 160.0)
    f.box("walk_north", "pave", -450.0, 660.0, 0.0, 6.0, 2100.0, 160.0)
    f.box("walk_east", "pave", 140.0, 0.0, 0.0, 6.0, 160.0, 1160.0)
    f.box("walk_door", "pave", 0.0, -920.0, 0.0, 6.0, 220.0, 360.0)
    f.box("walk_cafe", "pave", 570.0, -570.0, 0.0, 6.0, 1140.0, 160.0)
    bump("interior walks", 5)


def build_planting(f, rng):
    """Soil beds along the north and south glass with palms, broadleaf trees, bananas,
    shrubs, ferns and flowers; a north-east bed; mist over the beds."""
    f.box("bed_north_soil", "soil", -100.0, 900.0, 0.0, 14.0, 3200.0, 240.0)
    f.box("bed_south_soil", "soil", -950.0, -890.0, 0.0, 14.0, 1300.0, 240.0)
    f.box("bed_ne_soil", "soil", 700.0, 480.0, 0.0, 14.0, 500.0, 200.0)
    bump("planting beds", 3)
    for i, px in enumerate((-1350.0, -750.0, -150.0, 450.0, 1050.0)):
        palm(f, rng, px + rng.uniform(-30.0, 30.0), 900.0 + rng.uniform(-25.0, 25.0), 14.0,
             rng.uniform(330.0, 390.0))
        if i % 2 == 0:
            shrub(f, rng, px + 220.0, 880.0, 14.0, rng.uniform(0.9, 1.2))
    palm(f, rng, -1450.0, -890.0, 14.0, 300.0)
    palm(f, rng, -450.0, -890.0, 14.0, 320.0)
    palm(f, rng, 80.0, 300.0, 0.0, rng.uniform(440.0, 480.0))     # freestanding, by the pond's east shore
    palm(f, rng, 700.0, 480.0, 14.0, rng.uniform(400.0, 440.0))   # north-east bed
    bump("bed palms", 9)
    broadleaf(f, rng, 1400.0, 780.0, 14.0, 330.0)
    broadleaf(f, rng, -900.0, -880.0, 14.0, 320.0)
    for (lx, ly) in ((-1100.0, 900.0), (150.0, 900.0), (800.0, 910.0),
                     (-1250.0, -890.0), (-700.0, -890.0)):
        banana(f, rng, lx, ly, 14.0, rng.uniform(0.9, 1.15))
    for i in range(10):
        shrub(f, rng, -1450.0 + i * 310.0 + rng.uniform(-40.0, 40.0), -890.0 + rng.uniform(-40.0, 40.0),
              14.0, rng.uniform(0.85, 1.25)) if i % 2 else None
    for i in range(12):
        x = -1500.0 + i * 275.0 + rng.uniform(-35.0, 35.0)
        if pond_ok(x, 900.0, pad=120.0):
            fern(f, rng, x, 900.0 + rng.uniform(-45.0, 45.0), 14.0, rng.uniform(0.8, 1.2))
    for (lx, ly) in ((-1050.0, 880.0), (650.0, 920.0), (-350.0, -900.0), (900.0, 470.0)):
        flower_clump(f, rng, lx, ly, 14.0)
    for (lx, ly, s) in ((-300.0, -880.0, 55.0), (300.0, 880.0, 48.0), (-1550.0, 600.0, 42.0),
                        (1250.0, -950.0, 45.0), (550.0, -300.0, 38.0)):
        if pond_ok(lx, ly, pad=140.0):
            boulder(f, rng, lx, ly, 0.0, s)
    bump("planting")
    mist_bank(f, rng, -200.0, 880.0, 120.0, 900.0, 180.0, n=2)
    mist_bank(f, rng, -900.0, -880.0, 110.0, 600.0, 170.0, n=2)


# ------------------------------------------------------------------ the lounge cafe
def chair(f, lx, ly, yaw):
    """A cafe chair facing local +lx of its turn (back at -lx)."""
    cf = f.sub(lx, ly, yaw)
    cf.box("chair_seat", "darkmetal", 0.0, 0.0, 44.0, 49.0, 46.0, 46.0)
    cf.box("chair_back", "darkmetal", -21.0, 0.0, 49.0, 95.0, 5.0, 46.0)
    for dx in (-18.0, 18.0):
        for dy in (-18.0, 18.0):
            cf.box("chair_leg", "black", dx, dy, 0.0, 44.0, 4.0, 4.0)
    bump("cafe chairs")


def cafe_table(f, rng, lx, ly):
    f.cyl("table_base", "black", lx, ly, 0.0, 6.0, 30.0)
    f.cyl("table_post", "steel", lx, ly, 6.0, 70.0, 3.5)
    f.cyl("table_top", "tabletop", lx, ly, 70.0, 76.0, 56.0)
    for dx, dy in ((-18.0, 10.0), (14.0, -14.0)):
        f.cyl("table_drink", "bottle", lx + dx, ly + dy, 76.0, 88.0, 3.5)
    chair(f, lx, ly - 100.0, 90.0)
    chair(f, lx, ly + 100.0, -90.0)
    bump("cafe tables")


def build_cafe(f, rng, cafe_name):
    """The lounge cafe in the east end: counter with stools and a brass foot rail, back-bar
    shelves with lit bottles and the cafe name, a slatted canopy with pendant lanterns,
    three cafe tables, festoon lights and warm light."""
    bf = f.sub(1250.0, -150.0, 0.0)
    # counter: plinth, body, pale top, glow strip under the west lip, brass foot rail
    bf.box("bar_plinth", "black", 0.0, 0.0, 0.0, 10.0, 70.0, 1000.0)
    bf.box("bar_base", "concrete", 0.0, 0.0, 10.0, 100.0, 60.0, 1000.0)
    bf.box("bar_top", "palestone", 0.0, 0.0, 100.0, 108.0, 95.0, 1040.0)
    bf.box("bar_led", "bulb", -49.0, 0.0, 88.0, 95.0, 3.0, 980.0)
    for ly in (-420.0, 420.0):
        bf.box("bar_rail_arm", "steel", -62.0, ly, 36.0, 40.0, 30.0, 4.0)
    bf.rod("bar_rail", "brass", -74.0, 0.0, 38.0, 880.0, 2.2, roll=90.0)
    for i, sy in enumerate((-360.0, -120.0, 120.0, 360.0)):
        bf.cyl("bar_stool_seat", "cushion_sage", -110.0, sy, 62.0, 74.0, 23.0)
        bf.cyl("bar_stool_post", "steel", -110.0, sy, 6.0, 62.0, 3.0)
        bf.cyl("bar_stool_base", "black", -110.0, sy, 0.0, 6.0, 17.0)
        bf.cyl("bar_glass", "bottle", -20.0, sy + 30.0, 108.0, 120.0, 4.0)
    bump("bar stools", 4)
    # back bar against the east glass: shelf unit, three boards with bottles, sign panel
    bf.box("shelf_unit", "darkmetal", 250.0, 0.0, 0.0, 232.0, 35.0, 900.0)
    for hz in (104.0, 158.0, 212.0):
        bf.box("shelf_board", "darkmetal", 238.0, 0.0, hz, hz + 6.0, 55.0, 840.0)
        for i in range(9):
            by = -360.0 + i * 90.0 + rng.uniform(-10.0, 10.0)
            mk = "bulb" if i % 3 == 0 else "bottle"
            bf.cyl("shelf_bottle", mk, 238.0, by, hz + 6.0, hz + 30.0 + (i % 3) * 5.0, 4.5)
    bf.box("shelf_glow", "bulb", 226.0, 0.0, 218.0, 222.0, 4.0, 820.0)
    bf.box("bar_sign_panel", "black", 262.0, 0.0, 238.0, 298.0, 8.0, 820.0)
    size = min(28.0, 760.0 / max(1.0, len(cafe_name) * 0.72))
    bf.text("bar_sign", cafe_name, 256.0, 0.0, 268.0, size, (255, 236, 205), yaw=180.0)
    bump("back bar")
    # slatted canopy over the cafe court
    for px in (-270.0, 330.0):
        for py in (-500.0, 500.0):
            bf.box("canopy_post", "black", px, py, 0.0, 288.0, 14.0, 14.0)
    for px in (-270.0, 330.0):
        bf.box("canopy_beam", "black", px, 0.0, 288.0, 300.0, 14.0, 1030.0)
    for i in range(9):
        ly = -460.0 + i * 115.0
        bf.box("canopy_slat", "fabric", 30.0, ly, 300.0, 305.0, 620.0, 88.0)
    bump("cafe canopy")
    # pendant lanterns over the counter, hanging from the canopy beams
    for sy in (-300.0, 0.0, 300.0):
        bf.cyl("pendant_cord", "black", -40.0, sy, 252.0, 300.0, 1.5)
        bf.ell("pendant_lantern", "lantern", -40.0, sy, 240.0, 13.0, 13.0, 16.0)
    bump("pendant lanterns", 3)
    # cafe tables west of the stools and one in the south garden
    cafe_table(f, rng, 820.0, -450.0)
    cafe_table(f, rng, 820.0, 150.0)
    cafe_table(f, rng, 350.0, -750.0)
    # two stone benches by the pond, facing the water
    for (lx, ly, yaw) in ((-250.0, -760.0, 180.0), (250.0, 760.0, 0.0)):
        bf2 = f.sub(lx, ly, yaw)
        for dy in (-70.0, 70.0):
            bf2.box("bench_leg", "stonedark", 0.0, dy, 0.0, 42.0, 40.0, 24.0)
        bf2.box("bench_seat", "palestone", 0.0, 0.0, 42.0, 52.0, 60.0, 200.0)
        bf2.box("bench_back", "palestone", -27.0, 0.0, 52.0, 108.0, 6.0, 200.0)
    bump("pond benches", 2)
    f.light("cafe_light", 1250.0, -150.0, 270.0, 220.0, 1200.0, (255, 205, 150))
    festoon(f, (-1600.0, 0.0, 545.0), (1600.0, 0.0, 545.0), sag=60.0)
    festoon(f, (0.0, -1020.0, 345.0), (0.0, 1020.0, 345.0), sag=45.0)


def build_garden(b, cx, cy, gz, foot, garden_name, cafe_name, rng):
    """One whole rain garden on its terrace frame. Returns the terrace top pz."""
    pz = build_terrace(b, cx, cy, gz, foot)
    f = Frame(b, cx, cy, pz, 0.0)
    build_glasshouse(f, rng)
    build_falls_pond(f, rng)
    build_walks(f)
    build_planting(f, rng)
    build_cafe(f, rng, cafe_name)
    build_approach(f, rng)
    build_pylon(f, garden_name)
    f.light("garden_light_a", -300.0, 700.0, 420.0, 180.0, 1800.0, (255, 214, 170))
    f.light("garden_light_b", 500.0, -700.0, 420.0, 150.0, 1600.0, (255, 214, 170))
    f.light("door_light", 0.0, -900.0, 300.0, 140.0, 1100.0, (255, 214, 170))
    bump("rain gardens")
    return pz


# ------------------------------------------------------------------ site search
def try_block(b, clear, block, district, garden_name, cafe_name, rng):
    """Try the block's centre as a rain-garden site. Returns (cx, cy) or None; a garden that
    cannot be built whole is skipped whole, never half-built."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    gx, gd = SITE_HW + 300.0, SITE_HD + 300.0
    if (cx - gx < x0 + 500.0 or cx + gx > x1 - 500.0
            or cy - gd < y0 + 500.0 or cy + gd > y1 - 500.0):
        return None
    for qx, qy in ((cx - gx, cy - gd), (cx + gx, cy - gd), (cx - gx, cy + gd),
                   (cx + gx, cy + gd), (cx, cy)):
        if keepout(qx, qy):
            log(f"skip {block} ({district}): inside the River Walk keep-out")
            return None
    pts = [(cx - SITE_HW, cy - SITE_HD), (cx + SITE_HW, cy - SITE_HD),
           (cx - SITE_HW, cy + SITE_HD), (cx + SITE_HW, cy + SITE_HD),
           (cx, cy), (cx - SITE_HW, cy), (cx + SITE_HW, cy),
           (cx, cy - SITE_HD), (cx, cy + SITE_HD)]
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
    if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 900.0,
                          what=f"rain garden {block} ({district})"):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        pz = build_garden(local, cx, cy, gz, foot, garden_name, cafe_name, rng)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"garden FAILED on {block} ({district}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 900.0)
    b.merge(local)
    log(f"built {garden_name} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, terrace {pz:.0f})")
    return (cx, cy)


# ------------------------------------------------------------------ run
def run():
    load_materials()          # before anything is destroyed: a missing asset stops the run
    build_own_materials()     # this job's three materials, in its own folder only
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    built = []                # (district, block, cx, cy)

    for district in DISTRICT_ORDER:
        if len(built) >= MAX_GARDENS:
            break
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        placed_here = False
        for block in sorted(blocks, key=OP.seed):
            rng = random.Random(OP.seed("ptrgx-" + block))
            garden_name = GARDEN_NAMES[len(built) % len(GARDEN_NAMES)]
            cafe_name = CAFE_NAMES[len(built) % len(CAFE_NAMES)]
            at = try_block(batch, clear, block, district, garden_name, cafe_name, rng)
            if at is not None:
                built.append((district, block, at[0], at[1]))
                placed_here = True
                break
        if not placed_here:
            SKIPPED.append(f"{district} (nothing fitted)")
            log(f"{district}: no block had room for a rain garden")
        else:
            log(f"{district}: rain garden placed ({len(built)}/{MAX_GARDENS})")

    batch.flush()
    log(f"rain gardens built: {len(built)}/{MAX_GARDENS} " +
        (", ".join(f"{GARDEN_NAMES[i % len(GARDEN_NAMES)]} ({d} {blk})"
                   for i, (d, blk, _, _) in enumerate(built)) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if len(built) < 1:
        log("ERROR: no rain garden built; job 1043 asks for tropical rain gardens in the "
            "park districts (every district was tried; see the skip lines above)")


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
