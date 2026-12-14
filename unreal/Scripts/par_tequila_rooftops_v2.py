"""par_tequila_rooftops_v2: tequila rooftops on the downtown roofs (job 1093 of the office swarm).

SWARM.md job table, row 1093, word for word:
"| 1093 | `par_tequila_rooftops_v2` | Tequila rooftops (requeued): rooftop bars with agave planters, firepits and sunset seating | `ptr2x_` | `City/Paradise/TequilaRooftops2` |  | open |"

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of places to
hang out like clubs, bars, pubs, lounges rooftop views (like Athens!)..." The paradise-layer rules
govern this job: own prefix and folder, `city_clear.Clearance` before every piece, stand on
`clear.ground(x, y)` / the traced roof, skip and log where that finds nothing, invented names, no
people, no real brands, no browns on furniture, never Ryan's tower, clear of every earlier job's
pieces. Every RULES.md rule holds. No final pass.

What it builds (label prefix ptr2x_, folder City/Paradise/TequilaRooftops2; engine shapes, existing
project materials and four of its own materials in /Game/City/Paradise/TequilaRooftops2):
up to 5 tequila rooftop bars, one per validated downtown roof plane, at least 80 m apart:
- a jointed paver deck on a dark sub-slab with a dark border course and a glass balustrade round the
  edge (gate gap in the north rail);
- a tequila bar along the east edge: dark finned counter with a stone top and a brass foot rail, a warm
  lit back shelf stocked with tequila bottles, stools, and a lit invented-name sign;
- agave planters (stone plinth, terracotta pot, stone lip, soil, a rosette of thick blue-green leaves)
  at the corners and along the edges, as many as fit;
- firepits: a round stone bowl with coal and flames ringed by low benches, and a second smaller bowl
  with lounge chairs at the north end;
- sunset seating: a row of loungers facing the west rail with side tables, plus round cocktail
  tables with stools;
- a shade pergola over the bar (posts, beams, slats, canvas sail), festoon poles with sagging lit
  wires and warm bulbs, planter troughs with shrubs and flowers, and two warm shadowless night lights.

Where (found at run time, nothing guessed): downtown roofs only, the way city_rooftops.py finds them:
a 6 m lattice of downward traces past World Partition HLOD stand-ins and hidden actors over every
downtown block (city_plan.blocks()). A point counts only on a real building's own "_rooftop" slab
(hqk_/bldk_/entx_, never a terrace deck, lawn, pergola or plant box on it), at least 8 m over street
datum, flat against its eight neighbours; flat points are grouped into roof planes per host slab.
A spot is searched centre-out inside each plane, largest size first, and accepted only when
city_clear.Clearance.is_clear passes over the whole footprint (4 m margin), no already-dressed roof
piece is within 4 m, and a dense trace grid over the deck plus a ring outside it lands on that host
slab at the one height. The validated box is claimed. Everything else is skipped and logged.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with ptr2x_, and nothing else.
  It never moves, hides, re-materials or deletes anything it did not make. Its "Removes" is nothing.
- Materials are loaded and checked before anything is destroyed; a missing one stops the run.
- Repeated parts are instanced (one ISM actor per part, mesh and material). Lights cast no shadows.
- Units are centimetres, z is up. No save, no delete, no shell calls in the script.

Run in the live editor (PC session only):
    py "Scripts/par_tequila_rooftops_v2.py"
Log: par_tequila_rooftops_v2.txt next to this script.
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

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "ptr2x_"
FOLDER = "City/Paradise/TequilaRooftops2"
ASSETS = "/Game/City/Paradise/TequilaRooftops2"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

SHRUB = "/Game/Exterior/Props/SM_ext_shrub"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

# Existing project materials only (every path checked under unreal/Content on main). First choice
# first; a key with no loadable path stops the run before anything is destroyed.
MATS = {
    "pave": ["/Game/City/StreetLife/M_Lifex_PaverField"],
    "pave_border": ["/Game/City/StreetLife/M_Lifex_PaverBorder"],
    "stone": ["/Game/City/Plazas/M_PLZ_Stone"],
    "stone_dark": ["/Game/City/Plazas/M_PLZ_StoneDark"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete"],
    "white": ["/Game/City/Plazas/M_PLZ_White"],
    "black": ["/Game/City/StreetLife/M_Lifex_Black", "/Game/City/Plazas/M_PLZ_Black"],
    "dark_metal": ["/Game/City/Plazas/M_PLZ_DarkMetal", "/Game/City/StreetLife/M_Lifex_Black"],
    "steel": ["/Game/City/Plazas/M_PLZ_Steel", "/Game/City/Plazas/M_PLZ_DarkMetal"],
    "glass": ["/Game/City/Storefronts/MI/MI_SF_Glass"],
    "brass": ["/Game/City/Storefronts/MI/MI_SF_BrassGold"],
    "amber": ["/Game/City/Storefronts/MI/MI_SF_Amber"],
    "leaf": ["/Game/City/StreetLife/M_Lifex_LeafA", "/Game/City/StreetLife/M_Lifex_Leaf"],
    "soil": ["/Game/City/StreetLife/M_Lifex_Soil"],
    "planter": ["/Game/City/StreetLife/M_Lifex_PlanterStone"],
    "terra": ["/Game/City/RealBuildings/M_RBT_Terracotta"],
    "cream": ["/Game/City/StreetLife/M_Lifex_UmbCream"],
    "canvas": ["/Game/City/RiverWalk/Life/M_Rwx_CanvasWhite"],
    "slate": ["/Game/City/RiverWalk/Life/M_Rwx_CushionCharcoal"],
    "flower_red": ["/Game/City/StreetLife/M_Lifex_FlowerRed"],
    "flower_gold": ["/Game/City/StreetLife/M_Lifex_FlowerGold"],
    "flower_white": ["/Game/City/StreetLife/M_Lifex_FlowerWhite"],
    "coal": ["/Game/City/Hangout/BeachClub/M_Hbcx_Coal"],
    "flame": ["/Game/City/Hangout/BeachClub/M_Hbcx_FlameOrange"],
    "flame_y": ["/Game/City/Hangout/BeachClub/M_Hbcx_FlameYellow"],
    "warm": ["/Game/City/RealBuildings/M_RB_LitWarm"],
    "glow": ["/Game/City/Shops/M_SHOP_Glow"],
    "bulb": ["/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "lawn": ["/Game/City/RealBuildings/M_RBT_Lawn"],
}

# This job's own materials (name, rgb, roughness, metallic, emissive multiplier) made in ASSETS.
OWN = {
    "agave": ("M_Ptr2x_Agave", (0.13, 0.30, 0.22), 0.65, 0.0, None),
    "agave_light": ("M_Ptr2x_AgaveEdge", (0.26, 0.44, 0.30), 0.55, 0.0, None),
    "sunset": ("M_Ptr2x_Sunset", (0.86, 0.38, 0.16), 0.90, 0.0, None),
    "tequila": ("M_Ptr2x_Tequila", (0.78, 0.55, 0.16), 0.18, 0.0, None),
}

# ------------------------------------------------------------------ roof finding (city_rooftops.py's method)
STEP = 600.0             # scan lattice (6 m)
SCAN_INSET = 500.0       # stay inside the block line
ROOF_MIN = 800.0         # a roof must be at least this far above street datum G (8 m)
FLAT_TOL = 60.0          # neighbours count as the same roof within this
FLAT_R = 320.0           # neighbour sampling radius for the flat test
FLAT_NEED = 6            # of the 8 neighbours
MARGIN = 400.0           # clearance margin round the deck box
RING = 100.0             # support-grid ring outside the deck that must also land on the slab
CHECK_H = 700.0          # clearance height over the deck (festoon cap top is deck + 344)
MAX_VENUES = 5
MAX_LIGHTS = 10          # two per venue
MIN_SEP = 8000.0         # venues at least 80 m apart centre to centre
SEED = 109317

REAL_PREFIXES = ("hqk_", "bldk_", "entx_")     # downtown builders whose roofs carry a "_rooftop" slab
ROOF_SURFACE = re.compile(r"_rooftop(_\d+)?$")

# Prefixes of jobs that dress roofs: a tequila venue never lands within 4 m of one of their pieces.
# The regex covers the common shapes (hangouts h..x_, amenities am..x_, night nl/nr, paradise p..x_,
# wonders w..x_); the tuple keeps the odd ones that do not fit it.
DRESSED_PREFIXES = (
    "hrtx_", "hbzx_", "hrwx_", "hstx_", "hnex_", "hmrx_", "hbcx_", "hupx_", "hartx_", "hnwx_", "hnbx_",
    "hotx_", "hspx_", "hgdx_", "htpx_", "hhlx_", "hwlx_", "hlkx_", "hcpx_", "hesx_", "hfsx_", "hmkx_",
    "hmux_", "hcnx_", "hrsx_", "hr3rx_",
    "amrx_", "amnwx_", "amnbx_", "amgdx_", "amhlx_", "amesx_", "amlkx_", "amupx_", "amdtx_", "amwpx_",
    "amcpx_", "amfsx_", "ammkx_", "ammux_", "amcix_", "amrsx_", "amolx_", "amtpx_", "amspx_", "rtopx_",
    "obsx_", "ptr1x_", "wsbx_", "wwhx_", "wccx_", "wspx_", "wlax_",
    "nl332x_", "nl333x_", "nl334x_", "nl335x_", "nl336x_", "nl337x_", "nl338x_", "nr3lx_",
)
DRESSED_RE = re.compile(r"^(?:h[a-z0-9]*x_|am[a-z0-9]*x_|p[a-z0-9]+x_|w[a-z0-9]+x_|nl\d+x_|nr\d*x_)")
DressedBox = []          # filled in run(): [(box, label)] for those prefixes, from the Clearance scan

SIZES = ((2200.0, 1500.0, "full"), (1800.0, 1250.0, "mid"), (1500.0, 1050.0, "compact"))
NAMES = ["CASA AGAVE", "SUNSET Y SAL", "LA TERRAZA DEL SOL", "EL MIRADOR", "AGAVE DORADO"]

L = []
placed = {}
LIGHTS = [0]
SKIPPED = [0]


def log(msg):
    L.append(str(msg))
    print(str(msg))


def count(key, n=1):
    placed[key] = placed.get(key, 0) + n


def local(x, y, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (x, y) turned yaw, in world x, y."""
    r = math.radians(yaw)
    return x + math.cos(r) * lx - math.sin(r) * ly, y + math.sin(r) * lx + math.cos(r) * ly


def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


# ------------------------------------------------------------------ materials
M = {}
MAT_OK = {}


def make_mat(name, rgb, rough=0.5, metal=0.0, emit=None):
    """One of this job's own flat PBR materials in ASSETS (agave leaf, agave edge, sunset cloth, tequila glass)."""
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log(f"  note: {name}: used_with_instanced_static_meshes not set ({e})")
    col = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    col.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 150)
    r.set_editor_property("r", float(rough))
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mt = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 250)
    mt.set_editor_property("r", float(metal))
    mel.connect_material_property(mt, "", MP.MP_METALLIC)
    if emit:
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 350)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * emit, rgb[1] * emit, rgb[2] * emit, 1.0))
        mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def build_materials():
    for key, paths in MATS.items():
        for i, path in enumerate(paths):
            if not unreal.EditorAssetLibrary.does_asset_exist(path):
                continue
            mat = unreal.load_asset(path)
            if mat is not None:
                M[key] = mat
                if i:
                    log(f"material {key}: first choice missing, using {path}")
                break
        else:
            raise RuntimeError(f"no existing material for '{key}' (tried {', '.join(paths)})")
    for key, (name, rgb, rough, metal, emit) in OWN.items():
        M[key] = make_mat(name, rgb, rough, metal, emit)
    MAT_OK["shrub"] = unreal.EditorAssetLibrary.does_asset_exist(SHRUB)
    if not MAT_OK["shrub"]:
        log(f"{SHRUB} not found: planters get soil and leaves only")
    log(f"materials: {len(MATS)} existing project materials reused, {len(OWN)} own made in {ASSETS}")


# ------------------------------------------------------------------ instancing (engine shapes)
_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a ptr2x_ actor to clean up next run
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
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM, or PIE aborts
    for _m in comp.get_materials():                                   # Map Check: ISM use flagged, or it warns
        if _m is not None:
            base = _m.get_base_material()
            if base is not None and base.get_path_name() not in _flagged:
                _flagged.add(base.get_path_name())
                try:
                    mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                except Exception as e:  # noqa: BLE001
                    log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("glow", "bulb", "flame", "flame_y", "warm", "amber", "tequila")


class Batch:
    """Queues instances by (part label, mesh, material key). flush() makes one ISM actor per queue."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in M:
            raise KeyError(f"material key {mk!r} is not loaded")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        """A cylinder centred on x, y, z, its axis along local z before the turn."""
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def shrub(self, label, x, y, z, s=1.0, yaw=0.0):
        if s <= 0.0 or not MAT_OK.get("shrub"):
            return
        self._put(label, SHRUB, None, xform(x, y, z, yaw, 0.0, 0.0, s, s, s))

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
            shadow = not any(word in (mk or "") for word in NO_SHADOW)
            ism_actor(f"{label}_{(mk or 'own')}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      M[mk] if mk is not None else None, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces."""
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_label(P + label)   # first: a failure below still leaves a ptr2x_ actor to clean up next run
    a.set_folder_path(FOLDER + "/Signs")
    c = a.text_render
    try:
        c.set_editor_property("text", text)
    except Exception:  # noqa: BLE001
        c.set_text(text)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log(f"  text alignment not set for {label}: {e}")
    try:
        c.set_editor_property("text_material", unreal.load_asset(TEXT_MAT))
    except Exception as e:  # noqa: BLE001
        log(f"  text material not set for {label}: {e}")
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    count("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if LIGHTS[0] >= MAX_LIGHTS:
        log(f"  light budget used up: {label} skipped")
        return
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    a.set_actor_label(P + label)   # first: a failure below still leaves a ptr2x_ actor to clean up next run
    a.set_folder_path(FOLDER + "/Lights")
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    c.set_editor_property("cast_shadows", False)
    LIGHTS[0] += 1
    count("lights")


class Frame:
    """A local frame on the deck: lx, ly in cm, z absolute. Parts take z0..z1."""

    def __init__(self, b, ox, oy, yaw=0.0):
        self.b, self.ox, self.oy, self.yaw = b, ox, oy, yaw

    def world(self, lx, ly):
        return local(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred at (lx, ly, zc); pitch 90 lays it along local x, roll 90 along local y."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, zc, length, r, self.yaw + yaw, pitch, roll)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, zc, rx, ry, rz, self.yaw + yaw)

    def shrub(self, label, lx, ly, zc, s=1.0):
        x, y = self.world(lx, ly)
        self.b.shrub(label, x, y, zc, s, self.yaw)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.yaw + yaw)


# ------------------------------------------------------------------ roof finding
_IGN = []


def hidden_actors():
    """Actors the roof traces look through: every actor whose meshes are all hidden."""
    out = []
    for a in ea.get_all_level_actors():
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            out.append(a)
    return out


def roof_at(clear, x, y):
    """(top z, label of the actor hit) under (x, y): a downward complex trace past HLOD stand-ins and
    hidden actors (city_rooftops.py's method)."""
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


def is_host_roof(label):
    """A real building's own roof slab (never a terrace deck, lawn, pergola roof or plant box on it)."""
    return label.startswith(REAL_PREFIXES) and ROOF_SURFACE.search(label) is not None


def scan_planes(clear):
    """Flat host-roof points over every downtown block, grouped into roof planes per slab and height."""
    cand = []
    blocks = CP.blocks()
    for bl in blocks:
        x0, x1, y0, y1 = CP.block(bl)
        nx = int((x1 - x0 - 2 * SCAN_INSET) // STEP) + 1
        ny = int((y1 - y0 - 2 * SCAN_INSET) // STEP) + 1
        for i in range(nx):
            x = x0 + SCAN_INSET + i * STEP
            for j in range(ny):
                y = y0 + SCAN_INSET + j * STEP
                z, who = roof_at(clear, x, y)
                if z is None or z < CP.G + ROOF_MIN or not is_host_roof(who):
                    continue
                good = 0
                for k in range(8):
                    a = math.radians(k * 45.0)
                    zn, wn = roof_at(clear, x + FLAT_R * math.cos(a), y + FLAT_R * math.sin(a))
                    if zn is not None and wn == who and abs(zn - z) <= FLAT_TOL:
                        good += 1
                if good < FLAT_NEED:
                    continue
                cand.append((who, z, x, y))
    log(f"flat host-roof points over {len(blocks)} downtown blocks: {len(cand)}")
    planes = {}
    for (who, z, x, y) in cand:
        planes.setdefault((who, round(z / FLAT_TOL)), []).append((x, y, z))
    out = []
    for (who, _zb), pts in planes.items():
        if len(pts) < 6:
            continue
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        zs = sorted(p[2] for p in pts)
        out.append({"label": who, "z": zs[len(zs) // 2], "n": len(pts),
                    "x0": min(xs), "x1": max(xs), "y0": min(ys), "y1": max(ys)})
    out.sort(key=lambda c: (-(c["x1"] - c["x0"]) * (c["y1"] - c["y0"]), c["label"]))
    log(f"roof planes: {len(out)} on {', '.join(REAL_PREFIXES)} roofs")
    for c in out[:12]:
        log(f"  {c['label']} z {c['z']:.0f}, {c['x1'] - c['x0']:.0f} x {c['y1'] - c['y0']:.0f} cm traced, "
            f"{c['n']} flat points")
    return out


def is_dressed(label):
    return label.startswith(DRESSED_PREFIXES) or DRESSED_RE.match(label) is not None


def dressed_near(x0, x1, y0, y1, z):
    """An already-dressed roof piece within 4 m of the footprint, or None (another job owns that roof)."""
    for (box, label) in DressedBox:
        if box[0] < x1 + 400.0 and x0 - 400.0 < box[1] and box[2] < y1 + 400.0 and y0 - 400.0 < box[3] \
                and box[4] < z + CHECK_H and z < box[5]:
            return label
    return None


def support_ok(clear, plane, cx, cy, w, d, yaw):
    """Dense trace grid over the deck plus a ring outside it: every sample must land on this host
    slab at the one height, so parapets, penthouses, plant bases and slab edges reject the spot."""
    hw, hd = w / 2.0, d / 2.0
    pts = []
    ap = RING
    for i in range(9):
        t = i / 8.0
        pts.append((-hw - ap + (w + 2 * ap) * t, -hd - ap))
        pts.append((-hw - ap + (w + 2 * ap) * t, hd + ap))
        pts.append((-hw - ap, -hd - ap + (d + 2 * ap) * t))
        pts.append((hw + ap, -hd - ap + (d + 2 * ap) * t))
    lx = -hw + 100.0
    while lx <= hw - 99.0:
        ly = -hd + 100.0
        while ly <= hd - 99.0:
            pts.append((lx, ly))
            ly += 200.0
        lx += 200.0
    for (gx, gy) in pts:
        wx, wy = local(cx, cy, yaw, gx, gy)
        zn, who = roof_at(clear, wx, wy)
        if zn is None or abs(zn - plane["z"]) > FLAT_TOL or who != plane["label"]:
            return False
    return True


def try_spot(clear, plane, w, d, yaw):
    """Centre-out search inside the plane for one validated venue spot (cx, cy) or None."""
    hw, hd = (w / 2.0, d / 2.0) if int(round(yaw / 90.0)) % 2 == 0 else (d / 2.0, w / 2.0)
    cx0 = (plane["x0"] + plane["x1"]) / 2.0
    cy0 = (plane["y0"] + plane["y1"]) / 2.0
    lim_x = (plane["x1"] - plane["x0"]) / 2.0 - hw + 600.0
    lim_y = (plane["y1"] - plane["y0"]) / 2.0 - hd + 600.0
    if lim_x < 0.0 or lim_y < 0.0:
        return None
    rings = [(0.0, 0.0)]
    step = 400.0
    kx = int(lim_x // step)
    ky = int(lim_y // step)
    for r in range(1, max(kx, ky) + 1):
        for ix in range(-min(r, kx), min(r, kx) + 1):
            for iy in (-min(r, ky), min(r, ky)):
                rings.append((ix * step, iy * step))
        for iy in range(-min(r, ky) + 1, min(r, ky)):
            for ix in (-min(r, kx), min(r, kx)):
                rings.append((ix * step, iy * step))
    z = plane["z"]
    for (ox, oy) in rings:
        cx, cy = cx0 + ox, cy0 + oy
        x0, x1, y0, y1 = cx - hw, cx + hw, cy - hd, cy + hd
        if not clear.is_clear(x0, x1, y0, y1, z + 1.0, z + CHECK_H, margin=MARGIN,
                              what=f"tequila deck at ({cx:.0f},{cy:.0f},{z:.0f})"):
            SKIPPED[0] += 1
            continue
        hit = dressed_near(x0, x1, y0, y1, z)
        if hit is not None:
            log(f"skip deck at ({cx:.0f},{cy:.0f}): dressed roof piece {hit} within 4 m")
            SKIPPED[0] += 1
            continue
        if not support_ok(clear, plane, cx, cy, w, d, yaw):
            SKIPPED[0] += 1
            continue
        if not clear.claim(x0, x1, y0, y1, z + 1.0, z + CHECK_H):
            SKIPPED[0] += 1
            continue
        return (cx, cy)
    return None


# ------------------------------------------------------------------ the venue (deck-local frame)
def build_deck(f, w, d, z):
    """Jointed pavers on a dark sub-slab, dark border course; returns the deck top z."""
    hw, hd = w / 2.0, d / 2.0
    f.box("deck_sub", "stone_dark", 0.0, 0.0, z, z + 8.0, w, d)
    bw = 26.0
    f.box("deck_border_s", "pave_border", 0.0, -hd + bw / 2.0, z + 8.0, z + 14.0, w, bw)
    f.box("deck_border_n", "pave_border", 0.0, hd - bw / 2.0, z + 8.0, z + 14.0, w, bw)
    f.box("deck_border_w", "pave_border", -hw + bw / 2.0, 0.0, z + 8.0, z + 14.0, bw, d - 2 * bw)
    f.box("deck_border_e", "pave_border", hw - bw / 2.0, 0.0, z + 8.0, z + 14.0, bw, d - 2 * bw)
    iw, idp = w - 2 * bw, d - 2 * bw
    nx = max(1, int(round(iw / 110.0)))
    ny = max(1, int(round(idp / 110.0)))
    for i in range(nx):
        for j in range(ny):
            f.box("deck_paver", "pave", -iw / 2.0 + (i + 0.5) * iw / nx, -idp / 2.0 + (j + 0.5) * idp / ny,
                  z + 8.0, z + 13.4, iw / nx - 2.0, idp / ny - 2.0)
    return z + 14.0


def build_rail(f, hw, hd, zt):
    """Glass balustrade round the deck edge: posts, shoe, glass, top rail; gate gap in the north rail."""
    ix, iy = hw - 14.0, hd - 14.0
    gw = 85.0
    runs = [((-ix, -iy), (ix, -iy)), ((ix, -iy), (ix, iy)), ((ix, iy), (gw, iy)),
            ((-gw, iy), (-ix, iy)), ((-ix, iy), (-ix, -iy))]
    posts = set()
    for (ax, ay), (bx, by) in runs:
        ln = math.hypot(bx - ax, by - ay)
        if ln < 1.0:
            continue
        horiz = abs(bx - ax) > abs(by - ay)
        n = max(1, int(round(ln / 145.0)))
        for i in range(n + 1):
            posts.add((round(ax + (bx - ax) * i / n, 1), round(ay + (by - ay) * i / n, 1)))
        for k in range(n):
            t0, t1 = k / n, (k + 1) / n
            if horiz:
                x0 = ax + (bx - ax) * t0 + 4.0
                x1 = ax + (bx - ax) * t1 - 4.0
                if x1 - x0 < 4.0:
                    continue
                f.box("rail_shoe", "black", (x0 + x1) / 2.0, ay, zt, zt + 13.0, x1 - x0, 8.0)
                f.box("rail_glass", "glass", (x0 + x1) / 2.0, ay, zt + 13.0, zt + 106.0, x1 - x0, 1.4)
                f.box("rail_top", "steel", (x0 + x1) / 2.0, ay, zt + 106.0, zt + 113.0, x1 - x0, 9.0)
            else:
                y0 = ay + (by - ay) * t0 + 4.0
                y1 = ay + (by - ay) * t1 - 4.0
                if y1 - y0 < 4.0:
                    continue
                f.box("rail_shoe", "black", ax, (y0 + y1) / 2.0, zt, zt + 13.0, 8.0, y1 - y0)
                f.box("rail_glass", "glass", ax, (y0 + y1) / 2.0, zt + 13.0, zt + 106.0, 1.4, y1 - y0)
                f.box("rail_top", "steel", ax, (y0 + y1) / 2.0, zt + 106.0, zt + 113.0, 9.0, y1 - y0)
    for (lx, ly) in sorted(posts):
        f.box("rail_post", "black", lx, ly, zt, zt + 106.0, 6.0, 6.0)
    for gx in (-gw, gw):
        f.box("rail_gatecap", "glow", gx + (6.0 if gx > 0 else -6.0), iy, zt + 113.0, zt + 117.0, 10.0, 10.0)


def build_bar(f, hw, zt, BL, name):
    """Tequila bar along the east edge: finned counter, stone top, stocked lit shelf, stools, sign."""
    bx = hw - 250.0
    f.box("bar_plinth", "black", bx, 0.0, zt, zt + 8.0, 56.0, BL - 24.0)
    f.box("bar_body", "black", bx, 0.0, zt + 8.0, zt + 104.0, 70.0, BL)
    f.box("bar_top", "stone", bx, 0.0, zt + 104.0, zt + 111.0, 84.0, BL + 12.0)
    yy = -BL / 2.0 + 20.0
    while yy <= BL / 2.0 - 20.0:                       # brass fins proud of the west face
        f.box("bar_fin", "brass", bx - 38.0, yy, zt + 12.0, zt + 100.0, 6.0, 4.0)
        yy += 36.0
    f.rod("bar_footrail", "brass", bx - 52.0, 0.0, zt + 26.0, BL - 40.0, 3.0, roll=90.0)
    f.box("bar_back", "black", hw - 110.0, 0.0, zt, zt + 210.0, 12.0, BL)
    f.box("bar_backglass", "warm", hw - 118.0, 0.0, zt + 60.0, zt + 210.0, 4.0, BL - 20.0)
    bottle_mats = ("tequila", "flower_gold", "amber", "tequila")
    for si, sz in enumerate((zt + 80.0, zt + 140.0)):
        f.box("bar_shelf", "white", hw - 130.0, 0.0, sz, sz + 5.0, 20.0, BL - 30.0)
        f.box("bar_strip", "glow", hw - 141.0, 0.0, sz - 3.0, sz, 2.0, BL - 34.0)
        n = max(4, int((BL - 80.0) / 44.0))
        for k in range(n):
            by = -(n - 1) * 22.0 + k * 44.0
            mk = bottle_mats[(k + si) % len(bottle_mats)]
            f.cyl("bar_bottle", mk, hw - 125.0, by, sz + 5.0, sz + 30.0, 5.5)
            f.cyl("bar_bottlecap", "black", hw - 125.0, by, sz + 30.0, sz + 34.0, 2.0)
    for sy in (-BL / 4.0 - 65.0, -BL / 4.0 + 65.0, BL / 4.0 - 65.0, BL / 4.0 + 65.0):
        f.cyl("bar_stoolfoot", "black", bx - 85.0, sy, zt, zt + 4.0, 18.0)
        f.cyl("bar_stoolstem", "black", bx - 85.0, sy, zt + 4.0, zt + 58.0, 3.0)
        f.cyl("bar_stoolseat", "slate", bx - 85.0, sy, zt + 58.0, zt + 66.0, 20.0)
    # sign fascia on top of the back bar, lit face toward the deck (west)
    f.box("bar_sign", "black", hw - 110.0, 0.0, zt + 210.0, zt + 300.0, 12.0, BL - 30.0)
    f.box("bar_signface", "amber", hw - 117.0, 0.0, zt + 216.0, zt + 294.0, 2.0, BL - 44.0)
    f.text("bar_name", name, hw - 122.0, 0.0, zt + 255.0, 34.0, (255, 214, 160), yaw=180.0)


def build_pergola(f, x0, x1, y0, y1, zt):
    """Shade pergola: four posts, beams, slats and a canvas sail."""
    for (px, py) in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        f.box("perg_post", "black", px, py, zt, zt + 300.0, 10.0, 10.0)
    for py in (y0, y1):
        f.box("perg_beam", "black", (x0 + x1) / 2.0, py, zt + 300.0, zt + 314.0, x1 - x0 + 20.0, 10.0)
    for px in (x0, x1):
        f.box("perg_beam2", "black", px, (y0 + y1) / 2.0, zt + 300.0, zt + 314.0, 10.0, y1 - y0)
    n = max(3, int((y1 - y0) / 90.0))
    for i in range(n):
        py = y0 + (i + 0.5) * (y1 - y0) / n
        f.box("perg_slat", "white", (x0 + x1) / 2.0, py, zt + 314.0, zt + 322.0, x1 - x0, 6.0)
    f.box("perg_sail", "canvas", (x0 + x1) / 2.0, (y0 + y1) / 2.0, zt + 322.0, zt + 328.0,
          x1 - x0 - 40.0, y1 - y0 - 40.0)


def build_firepit(f, lx, ly, zt, r, benches, rng):
    """Round stone fire bowl: plinth, bowl, lip, coal, flames; two low benches or two chairs."""
    f.cyl("fp_plinth", "stone", lx, ly, zt, zt + 10.0, r + 12.0)
    f.cyl("fp_bowl", "black", lx, ly, zt + 10.0, zt + 52.0, r)
    f.cyl("fp_lip", "stone", lx, ly, zt + 52.0, zt + 58.0, r + 6.0)
    f.cyl("fp_coal", "coal", lx, ly, zt + 58.0, zt + 62.0, r - 8.0)
    for k in range(6):
        a = math.radians(k * 60.0 + rng.uniform(-12.0, 12.0))
        ox = lx + (r * 0.45) * math.cos(a)
        oy = ly + (r * 0.45) * math.sin(a)
        rz = rng.uniform(14.0, 26.0)
        f.ell("fp_flame", "flame" if k % 2 else "flame_y", ox, oy, zt + 62.0 + rz, 13.0, 10.0, rz)
    for s in (-1.0, 1.0):
        bx = lx + s * (r + 130.0)
        f.box("fb_base", "black", bx, ly, zt, zt + 34.0, 50.0, 170.0)
        f.box("fb_seat", "slate", bx, ly, zt + 34.0, zt + 44.0, 60.0, 190.0)
        f.box("fb_cushion", "sunset", bx, ly, zt + 44.0, zt + 54.0, 54.0, 180.0)
        if not benches:
            f.box("fb_back", "black", bx + s * 26.0, ly, zt + 54.0, zt + 84.0, 4.0, 150.0)


def build_lounger(f, lx, ly, zt, yaw):
    """A sunset lounger: frame, legs, mattress, tilted back, pillow (built facing +x, turned by yaw)."""
    g = f.sub(lx, ly, yaw)
    for sx in (-70.0, 70.0):
        for sy in (-24.0, 24.0):
            g.box("lng_leg", "black", sx, sy, zt, zt + 10.0, 6.0, 6.0)
    g.box("lng_base", "black", 0.0, 0.0, zt + 10.0, zt + 18.0, 174.0, 64.0)
    g.box("lng_mat", "cream", 0.0, 0.0, zt + 18.0, zt + 36.0, 170.0, 58.0)
    g.box("lng_back", "cream", -52.0, 0.0, zt + 36.0, zt + 92.0, 20.0, 54.0, pitch=-28.0)
    g.box("lng_pillow", "sunset", 6.0, 0.0, zt + 36.0, zt + 48.0, 38.0, 42.0)


def build_side_table(f, lx, ly, zt):
    f.cyl("st_base", "black", lx, ly, zt, zt + 4.0, 14.0)
    f.cyl("st_stem", "black", lx, ly, zt + 4.0, zt + 50.0, 3.0)
    f.cyl("st_top", "stone", lx, ly, zt + 50.0, zt + 56.0, 26.0)


def build_cocktail(f, lx, ly, zt):
    """A round cocktail table with three stools."""
    f.cyl("ct_base", "black", lx, ly, zt, zt + 5.0, 22.0)
    f.cyl("ct_stem", "black", lx, ly, zt + 5.0, zt + 96.0, 4.0)
    f.cyl("ct_top", "stone", lx, ly, zt + 96.0, zt + 103.0, 32.0)
    for k in range(3):
        a = math.radians(120.0 * k)
        sx, sy = lx + 70.0 * math.cos(a), ly + 70.0 * math.sin(a)
        f.cyl("ct_sfoot", "black", sx, sy, zt, zt + 4.0, 14.0)
        f.cyl("ct_sstem", "black", sx, sy, zt + 4.0, zt + 56.0, 3.0)
        f.cyl("ct_sseat", "slate", sx, sy, zt + 56.0, zt + 64.0, 16.0)


def build_agave(f, lx, ly, zt, rng, big=True):
    """An agave in a terracotta pot on a stone plinth: soil and a rosette of thick blue-green leaves."""
    r = 42.0 if big else 34.0
    f.cyl("ag_plinth", "stone", lx, ly, zt, zt + 8.0, r + 8.0)
    f.cyl("ag_pot", "terra", lx, ly, zt + 8.0, zt + 50.0, r)
    f.cyl("ag_lip", "stone", lx, ly, zt + 50.0, zt + 58.0, r + 6.0)
    f.cyl("ag_soil", "soil", lx, ly, zt + 58.0, zt + 60.0, r - 6.0)
    f.ell("ag_core", "agave_light", lx, ly, zt + 76.0, 16.0, 16.0, 16.0)
    for k in range(9):
        a = math.radians(k * 40.0 + rng.choice((0.0, 10.0, -8.0)))
        ox = lx + 28.0 * math.cos(a)
        oy = ly + 28.0 * math.sin(a)
        f.ell("ag_leaf", "agave" if k % 2 else "agave_light", ox, oy, zt + 68.0, 22.0, 9.0, 8.0,
              yaw=math.degrees(a))


def build_trough(f, x0, x1, ly, zt, rng):
    """A stone trough with soil, shrubs and flowers along x0..x1."""
    cxm = (x0 + x1) / 2.0
    f.box("tr_pot", "planter", cxm, ly, zt, zt + 52.0, x1 - x0, 60.0)
    f.box("tr_soil", "soil", cxm, ly, zt + 52.0, zt + 56.0, x1 - x0 - 14.0, 46.0)
    n = max(1, int((x1 - x0) / 90.0))
    for k in range(n):
        px = x0 + (k + 0.5) * (x1 - x0) / n
        f.shrub("tr_shrub", px, ly, zt + 56.0, s=0.7)
        f.ell("tr_flower", rng.choice(("flower_red", "flower_gold", "flower_white")),
              px + 18.0, ly + 12.0, zt + 70.0, 8.0, 8.0, 5.0)


def build_festoon(f, corners, zt):
    """Poles at the corners with sagging wires between consecutive pairs and warm bulbs."""
    tops = []
    for (lx, ly) in corners:
        f.cyl("fest_pole", "black", lx, ly, zt, zt + 330.0, 4.0)
        f.ell("fest_cap", "glow", lx, ly, zt + 337.0, 6.0, 6.0, 7.0)
        tops.append((lx, ly, zt + 330.0))
    for k in range(len(corners)):
        p0, p1 = tops[k], tops[(k + 1) % len(corners)]
        n = max(6, int(math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / 110.0))
        prev = None
        for i in range(n + 1):
            t = i / float(n)
            sag = 40.0 * math.sin(math.pi * t)
            pt = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, p0[2] - sag)
            if prev is not None:
                mx, my, mz = (prev[0] + pt[0]) / 2.0, (prev[1] + pt[1]) / 2.0, (prev[2] + pt[2]) / 2.0
                ln = math.hypot(pt[0] - prev[0], pt[1] - prev[1])
                ang = math.degrees(math.atan2(pt[1] - prev[1], pt[0] - prev[0]))
                f.box("fest_wire", "black", mx, my, mz - 1.2, mz + 1.2, ln + 3.0, 1.6, yaw=ang)
            if 0 < i < n and i % 2 == 0:
                f.ell("fest_bulb", "glow", pt[0], pt[1], pt[2] - 8.0, 3.5, 3.5, 4.5)
            prev = pt


def build_venue(f, w, d, variant, name, idx, rng, z):
    """One whole tequila rooftop on a validated deck (z = traced roof slab top). Every zone claims
    its box first; a piece that would share space with one already placed is skipped and logged, so
    two pieces never end up in the same spot. Returns the number of queued pieces."""
    hw, hd = w / 2.0, d / 2.0
    full = variant == "full"
    occ = []

    def spot(label, x0, x1, y0, y1):
        for (a0, a1, b0, b1) in occ:
            if x0 < a1 and a0 < x1 and y0 < b1 and b0 < y1:
                log(f"  {label}: no room at ({x0:.0f}..{x1:.0f}, {y0:.0f}..{y1:.0f}); skipped")
                return False
        occ.append((x0, x1, y0, y1))
        return True

    def spot_many(items):
        for (_l, x0, x1, y0, y1) in items:
            for (a0, a1, b0, b1) in occ:
                if x0 < a1 and a0 < x1 and y0 < b1 and b0 < y1:
                    return False
        for (_l, x0, x1, y0, y1) in items:
            occ.append((x0, x1, y0, y1))
        return True

    zt = build_deck(f, w, d, z)
    build_rail(f, hw, hd, zt)

    # tequila bar and its shade pergola along the east edge
    BL = min(700.0, d - 400.0)
    if spot("tequila bar", hw - 420.0, hw - 20.0, -BL / 2.0 - 90.0, BL / 2.0 + 90.0):
        build_bar(f, hw, zt, BL, name)
        build_pergola(f, hw - 400.0, hw - 70.0, -BL / 2.0 - 80.0, BL / 2.0 + 80.0, zt)

    # fire terrace: the big bowl ringed by benches, a second smaller one at the north end
    fy = -hd + 330.0
    r1 = 100.0 if full else 90.0
    if spot("firepit", -r1 - 170.0, r1 + 170.0, fy - 115.0, fy + 115.0):
        build_firepit(f, 0.0, fy, zt, r1, True, rng)
    fy2 = hd - 330.0
    r2 = 80.0
    if spot("firepit north", -r2 - 170.0, r2 + 170.0, fy2 - 110.0, fy2 + 110.0):
        build_firepit(f, 0.0, fy2, zt, r2, False, rng)

    # sunset seating: loungers facing the west rail, side tables between them
    n_l = 4 if full else (3 if variant == "mid" else 2)
    lx_l = -hw + 250.0
    spacing = 320.0
    y_start = -(n_l - 1) * spacing / 2.0
    made = 0
    for i in range(n_l):
        ly = y_start + i * spacing
        if not spot("sunset lounger", lx_l - 95.0, lx_l + 95.0, ly - 36.0, ly + 36.0):
            continue
        build_lounger(f, lx_l, ly, zt, 180.0)
        made += 1
    for i in range(made):
        ly = y_start + (i + 0.5) * spacing
        if spot("side table", lx_l + 90.0, lx_l + 150.0, ly - 30.0, ly + 30.0):
            build_side_table(f, lx_l + 120.0, ly, zt)

    # cocktail tables with stools near the bar
    for sy in (-1.0, 1.0):
        tx, ty = hw - 600.0, sy * (hd - 220.0)
        if spot("cocktail table", tx - 105.0, tx + 105.0, ty - 105.0, ty + 105.0):
            build_cocktail(f, tx, ty, zt)

    # festoon: four poles round the deck (all four or none), sagging lit wires between them
    corners = [(-(hw - 120.0), -(hd - 120.0)), (-(hw - 120.0), hd - 120.0),
               (hw - 480.0, hd - 120.0), (hw - 480.0, -(hd - 120.0))]
    if spot_many([("festoon pole", px - 10.0, px + 10.0, py - 10.0, py + 10.0) for (px, py) in corners]):
        build_festoon(f, corners, zt)
    else:
        log("  festoon: a pole spot was taken; skipped")

    # agave planters at the corners and along the edges, as many as fit
    max_agave = 6 if full else (5 if variant == "mid" else 4)
    cands = [(-hw + 160.0, -hd + 160.0), (-hw + 160.0, hd - 160.0), (0.0, hd - 160.0),
             (-400.0, hd - 160.0), (hw - 560.0, -hd + 160.0), (hw - 560.0, hd - 160.0),
             (-hw + 160.0, 0.0), (0.0, -hd + 160.0), (-600.0, -hd + 160.0), (400.0, -hd + 160.0)]
    n_ag = 0
    for (ax, ay) in cands:
        if n_ag >= max_agave:
            break
        if not spot("agave planter", ax - 52.0, ax + 52.0, ay - 52.0, ay + 52.0):
            continue
        build_agave(f, ax, ay, zt, rng, big=(n_ag < 2))
        n_ag += 1

    # planter trough along the south edge
    ty = -hd + 80.0
    if spot("planter trough", -310.0, 310.0, ty - 40.0, ty + 40.0):
        build_trough(f, -300.0, 300.0, ty, zt, rng)

    # two warm shadowless lights: over the bar and over the fire terrace
    f.light("teq_bar", hw - 250.0, 0.0, zt + 260.0, 60.0, 1500.0, (255, 190, 130))
    f.light("teq_fire", 0.0, fy, zt + 140.0, 45.0, 1100.0, (255, 160, 90))

    n = sum(len(ts) for ts in f.b.q.values()) + len(f.b.texts) + len(f.b.lights)
    return n


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    build_materials()                      # fail fast (before anything is destroyed) on a missing asset
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")

    clear = CC.Clearance(own_prefix=P, log=log)
    _IGN[:] = hidden_actors()
    log(f"roof traces look through {len(_IGN)} hidden actors (and HLOD stand-ins)")
    DressedBox.extend((box, who) for (box, who) in clear.boxes if box is not None and is_dressed(who))
    log(f"dressed-roof pieces to keep clear of: {len(DressedBox)}")

    planes = scan_planes(clear)
    if not planes:
        log("no downtown roof planes found: nothing built")
        return

    b = Batch()
    built = []
    for plane in planes:
        if len(built) >= MAX_VENUES:
            break
        if any(math.hypot((plane["x0"] + plane["x1"]) / 2.0 - q[0], (plane["y0"] + plane["y1"]) / 2.0 - q[1])
               < MIN_SEP for q in built):
            log(f"skip roof plane {plane['label']}: within {MIN_SEP / 100.0:.0f} m of a venue already placed")
            continue
        spot = None
        sw, sd, svariant, syaw = SIZES[0][0], SIZES[0][1], SIZES[0][2], 0.0
        for (w, d, variant) in SIZES:
            for yaw in (0.0, 90.0):
                spot = try_spot(clear, plane, w, d, yaw)
                if spot is not None:
                    sw, sd, svariant, syaw = w, d, variant, yaw
                    break
            if spot is not None:
                break
        if spot is None:
            log(f"skip roof plane {plane['label']}: no {SIZES[-1][0] / 100.0:.0f}x{SIZES[-1][1] / 100.0:.0f} m+ "
                f"clear deck fits")
            SKIPPED[0] += 1
            continue
        cx, cy = spot
        rng = random.Random(SEED + len(built) * 977 + int(round(cx)) + int(round(cy)))
        vb = Batch()
        f = Frame(vb, cx, cy, syaw)
        try:
            n = build_venue(f, sw, sd, svariant, NAMES[len(built) % len(NAMES)], len(built), rng, plane["z"])
        except Exception as e:  # noqa: BLE001
            log(f"venue on {plane['label']} failed ({e}); its queued pieces were dropped\n"
                f"{traceback.format_exc()[-1200:]}")
            continue
        b.merge(vb)
        built.append((cx, cy))
        log(f"venue {len(built)}: '{NAMES[(len(built) - 1) % len(NAMES)]}' on {plane['label']} roof at "
            f"({cx:.0f},{cy:.0f}) z {plane['z']:.0f}, {sw / 100:.0f} x {sd / 100:.0f} m ({svariant}), "
            f"yaw {syaw:.0f}: {n} pieces")

    if built:
        b.flush()
    log("placed counts: " + (", ".join(f"{k} {v}" for k, v in sorted(placed.items())) or "nothing"))
    log(f"venues built: {len(built)} (target up to {MAX_VENUES} tequila rooftops)")
    log(f"skipped {SKIPPED[0]} roofs/spots that were not clear or not validated; "
        f"clearance skipped {clear.skipped} spot checks")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
