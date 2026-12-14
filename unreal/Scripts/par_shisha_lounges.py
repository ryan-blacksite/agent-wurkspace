"""par_shisha_lounges: Shisha lounges (SWARM.md job 1110).

SWARM.md job table, row 1110, word for word:
"| 1110 | `par_shisha_lounges` | Shisha lounges: Arabic courtyard lounges with low sofas, rugs,
lanterns and fountains | `pslx_` | `City/Paradise/ShishaLounges` |  | open |"

Governing rules (RULES.md and SWARM.md city build-out): additions only; own prefix pslx_ and
folder City/Paradise/ShishaLounges; one `city_clear.Clearance` before every piece; stand on
`clear.ground(x, y)`; skip and log where that finds nothing; invented names, no people, no real
brands, no browns on furniture; never Ryan's tower or the office; never inside another job's
pieces; clear of the River Walk keep-out. No final pass.

What it builds (label prefix pslx_, folder City/Paradise/ShishaLounges; engine shapes and
existing project materials/meshes only, no new assets, nothing hidden, nothing removed except
its own prefix):
- Up to three shisha lounge courtyards, one per block, tried on Old Town's blocks first (its
  stone courts suit them) and the Night Market's blocks after, in `outskirts_plan.seed` order,
  at yaw 0 and 90 on a small offset grid. Each is a 30 x 23 m walled court whose checked box
  stays 15 m inside the block line (off the streets and sidewalks), on dry traced land flat to
  300 cm, cleared whole with `city_clear.Clearance` and claimed after building.
- Each court: a stone-paved floor with a butted teal inlay ring; walls on all four sides with a
  dark plinth, stone body, pale band, dark coping and stepped merlons, pilasters, mashrabiya
  lattice panels framed by horseshoe arch rings, and wall lanterns; a south gate with stone
  pylons, lit brass caps, a horseshoe arch, a lintel and a signed panel reading an invented
  lounge name on both faces, with an interior sill and stepping stones to the fountain.
- In the middle, an octagonal stone fountain: a tiled basin, water, a segment rim with a cap
  course, floating candles, a brass-edged two-tier centre with falling water curtains and a jet.
- Around it: three majlis nooks, each on a layered rug (base, cream border, charcoal field) with
  a U-corner low sofa (charcoal frames, cream cushions, navy/teal pillows) facing a low tray
  table with a working-looking hookah and a mint-tea set, floor cushions and a floor lantern;
  a tea counter against the south wall (stone body, pale top, back shelves with lit bottles and
  a glow strip, samovar, glasses, stools, hanging lanterns and a MINT TEA sign); palms in stone
  planters, flower beds along the walls, a small wall fountain, floor lanterns, hanging lanterns
  on sagging wires with string bulbs, and capped warm shadowless point lights.
Repeated parts are instanced (one ISM actor per part and material). No people, no real brands.

Safety: the ONLY actors ever destroyed are pslx_* from a previous run of this script, and that
happens only after every reused asset path has loaded (a missing asset stops the run first).
Nothing existing is moved, hidden or re-materialled. Every site passes `Clearance.is_clear`
before it is built and is claimed after.

Run in the live editor (PC session only):
    py "Scripts/par_shisha_lounges.py"
Log: par_shisha_lounges.txt next to this script. Never saves. Safe to re-run.
Units are centimetres, z is up.
Model: SubQ Savant 1.4 (free model)
"""

import math
import os
import random
import sys
import traceback

import unreal

_F = globals().get("__file__")
HERE = os.path.dirname(os.path.abspath(_F)) if _F else os.getcwd()
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import city_plan as CP  # noqa: E402
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "pslx_"
FOLDER = "City/Paradise/ShishaLounges"

SF = "/Game/City/Storefronts/MI/"
SF0 = "/Game/City/Storefronts/"
LX = "/Game/City/StreetLife/"
PL = "/Game/City/Plazas/"
PD = "/Game/Bay/ParkDetail/"
RWL = "/Game/City/RiverWalk/Lounges/"
SG = "/Game/City/Signage/"
# Existing materials only, first choice first. Every path is already used by a finished
# script in this repo (par_courtyard_pools_old_town_v2.py, par_dubai_dune_lounges_v2.py),
# all of them merged and run by the PC. A key with nothing loadable stops the run before
# anything is destroyed (RULES.md checklist item 8). No browns on furniture.
MATS = {
    "stone": [SF + "MI_SF_Stone", PL + "M_PLZ_Stone"],
    "palestone": [SF + "MI_SF_PaleStone", SF + "MI_SF_StoneLight"],
    "stonedark": [PL + "M_PLZ_StoneDark", SF + "MI_SF_BlackStone"],
    "pavers": [LX + "M_Lifex_PaverField", "/Game/City/RealBuildings/M_RB_Pavers"],
    "paverlight": [PD + "MI_ParkX_Pave", LX + "M_Lifex_PaverField"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "darkmetal": [SF + "MI_SF_BlackMetal", PL + "M_PLZ_DarkMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "water": [PL + "M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "glass": [SF + "MI_SF_Glass", SF0 + "M_SF_Glass"],
    "bottle": [SF + "MI_SF_Bottle", SF + "MI_SF_Glass"],
    "cream": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "navy": [LX + "M_Lifex_UmbNavy"],
    "teal": [LX + "M_Lifex_AwningTeal"],
    "sage": [LX + "M_Lifex_UmbSage"],
    "charcoal": [RWL + "M_RWL_Charcoal"],
    "ivory": [RWL + "M_RWL_Ivory"],
    "linen": [RWL + "M_RWL_Linen"],
    "tabletop": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", PL + "M_PLZ_Soil"],
    "leaf": [PD + "MI_ParkX_Leaf_shrub_a", PD + "MI_ParkX_Leaf_plane"],
    "flowerwhite": [LX + "M_Lifex_FlowerWhite"],
    "flowerred": [LX + "M_Lifex_FlowerRed"],
    "bulbwarm": [LX + "M_Lifex_BulbWarm"],
    "bulbamber": [LX + "M_Lifex_BulbAmber"],
    "lantern": ["/Game/City/RealBuildings/M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "glow": [LX + "M_Lifex_ShelfGlow", SG + "M_SGN_GlowWarm"],
    "wire": [LX + "M_Lifex_Wire", PL + "M_PLZ_DarkMetal"],
}
MESHES = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",   # 470 cm tall at scale 1, pivot at the base
}
TEXT_MAT = SF0 + "M_SF_Text"

LOUNGE_NAMES = ["THE MINT & NARGILA", "CASA LANTERNA", "SHISHA COURT", "THE AMBER HOOKAH"]

SITE_W, SITE_D = 3000.0, 2300.0      # one courtyard, 30 x 23 m (local x by y at yaw 0)
MARGIN = 350.0                       # extra clear box round the walls (checked and claimed)
BLOCK_KEEP = 1500.0                  # keep the claimed box this far inside the block line
FLAT_TOL = 300.0                     # max traced ground spread under a site (cm)
WATER_TOL = 5.0
MAX_LOUNGES = 3
MAX_LIGHTS = 12                     # four per lounge: gate, fountain, tea counter, north nook

WALL_T = 44.0                       # wall thickness
WALL_MAIN = 260.0                   # wall body top above the court
WALL_BAND = 280.0                   # pale band top
WALL_CAP = 296.0                    # dark coping top
WALL_MER = 326.0                    # merlon top
WALL_MER2 = 336.0                   # merlon step top
GATE_W = 320.0                      # gate opening width
FLOOR_TOP = 6.0                     # court floor top above the highest traced ground

LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0}
M = {}
MS = {}
_capped = [False]
_text_mat = [None]
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"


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
        MS[key] = unreal.load_asset(path)
    if not eal.does_asset_exist(TEXT_MAT) or unreal.load_asset(TEXT_MAT) is None:
        raise RuntimeError(f"required text material missing: {TEXT_MAT}")
    _text_mat[0] = unreal.load_asset(TEXT_MAT)
    for mesh in (CUBE, CYL, SPHERE, CONE):
        if unreal.load_asset(mesh) is None:
            raise RuntimeError(f"required engine mesh missing: {mesh}")
    log(f"materials: {len(M)} existing materials, {len(MS)} existing meshes loaded, none created")


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent).
    mesh is a content path or an already-loaded mesh object; mat None keeps the mesh's own materials."""
    sm = unreal.load_asset(mesh) if isinstance(mesh, str) else mesh
    if sm is None:
        log(f"mesh {mesh} did not load: {label} skipped")
        return None
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a pslx_ actor to clean up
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
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glow", "bulb", "glass", "lantern", "water", "wire")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A lounge builds into its own Batch, merged into the
    run batch only when the whole lounge succeeds.

    NOTE: box/cyl/ell/cone take centre positions and full sizes here (engine-centred shapes:
    cube 100 cm, cylinder 100 cm tall and across, sphere 100 cm, cone 100 cm across and tall),
    while Frame.box takes bottom/top heights above the frame. They must not be mixed up.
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
        """A cylinder centred on x, y, zc, its axis along local z before the turn."""
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, zc, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def cone(self, label, mk, x, y, zc, diam, height, yaw=0.0, pitch=0.0, roll=0.0):
        if min(diam, height) < 0.5:
            return
        self._put(label, CONE, mk, xform(x, y, zc, yaw, pitch, roll, diam / 100.0, diam / 100.0,
                                         height / 100.0))

    def ell(self, label, mk, x, y, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, zc, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, key, x, y, z, yaw=0.0, scale=1.0, mk=None):
        """One instance of a real project mesh (MESHES[key]); False when it didn't load."""
        if key not in MS:
            return False
        self._put(label, MS[key], mk, xform(x, y, z, yaw, 0.0, 0.0, scale, scale, scale))
        return True

    def seg(self, label, mk, p1, p2, thick=2.0):
        """A thin straight bar between two world points (string-light wire runs).
        Positive pitch raises local +x, as the city scripts record."""
        dx, dy, dz = p2[0] - p1[0], p2[1] - p1[1], p2[2] - p1[2]
        length = math.sqrt(dx * dx + dy * dy + dz * dz)
        if length < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
        self.box(label, mk, (p1[0] + p2[0]) / 2.0, (p1[1] + p2[1]) / 2.0, (p1[2] + p2[2]) / 2.0,
                 length, thick, thick, yaw, pitch, 0.0)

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
        for (label, mesh, mk), ts in sorted(
                self.q.items(),
                key=lambda kv: (kv[0][0], kv[0][2] or "",
                                kv[0][1] if isinstance(kv[0][1], str) else kv[0][1].get_name())):
            shadow = not any(w in (mk or "") for w in NO_SHADOW)
            mname = mesh.rsplit("/", 1)[-1] if isinstance(mesh, str) else mesh.get_name()
            ism_actor(f"{label}_{mk or 'mesh'}_{mname}", mesh, M[mk] if mk else None, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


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

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred at (lx, ly, zc); pitch 90 lays it along local x, roll 90 along local y."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def bar(self, label, mk, lx0, ly0, z0, lx1, ly1, z1, thick):
        """A straight square beam between two local points (hoses, wires, guy ropes)."""
        x0, y0 = self.world(lx0, ly0)
        x1, y1 = self.world(lx1, ly1)
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        hl = math.hypot(dx, dy)
        ln = math.hypot(hl, dz)
        if ln < 0.5 or thick < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = -math.degrees(math.atan2(dz, hl)) if hl > 0.01 else (90.0 if dz < 0 else -90.0)
        self.b.box(label, mk, (x0 + x1) / 2.0, (y0 + y1) / 2.0, self.oz + (z0 + z1) / 2.0,
                   ln, thick, thick, yaw, pitch)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw, pitch, roll)

    def cone(self, label, mk, lx, ly, zc, diam, height, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + zc, diam, height, self.yaw + yaw, pitch, roll)

    def mesh(self, label, key, lx, ly, z, yaw=0.0, scale=1.0, mk=None):
        x, y = self.world(lx, ly)
        return self.b.mesh(label, key, x, y, self.oz + z, self.yaw + yaw, scale, mk)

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


# ------------------------------------------------------------------ wall ornaments
def arch_ring(sf, cx, y, z_spring, r, mk, segs=11, thick=16.0, depth=10.0):
    """A horseshoe arch ring on a wall face (in a wall sub-frame): tilted voussoir stones
    from -12 to 192 degrees round the centre (cx, z_spring), standing proud at depth y."""
    for j in range(segs):
        a = -12.0 + j * (204.0 / (segs - 1))
        ar = math.radians(a)
        ux = cx + r * math.cos(ar)
        uz = z_spring + r * math.sin(ar)
        seg = math.pi * r / (segs - 1) * 1.12
        sf.boxc("arch_stone", mk, ux, y, uz, seg, depth, thick, pitch=a - 90.0)
        bump("arch stones")


def mashrabiya(sf, cx, y, width, z0, z1):
    """A lattice screen panel on a wall face at y: a dark backing with pale horizontal and
    vertical bars, a pale frame and a horseshoe arch ring over it."""
    sf.box("mash_back", "charcoal", cx, y, z0, z1, width, 6.0)
    sf.box("mash_frame", "palestone", cx, y + 3.0, z0 - 14.0, z0, width + 28.0, 12.0)
    for sgn in (-1.0, 1.0):
        sf.box("mash_frame", "palestone", cx + sgn * (width / 2.0 + 7.0), y + 3.0, z0, z1, 14.0, 12.0)
    nx = max(2, int(width / 60.0))
    for i in range(nx - 1):
        lx = cx - width / 2.0 + (i + 1) * width / nx
        sf.box("mash_bar_v", "cream", lx, y + 5.0, z0, z1, 3.0, 5.0)
    nz = max(2, int((z1 - z0) / 45.0))
    for j in range(nz - 1):
        lz = z0 + (j + 1) * (z1 - z0) / nz
        sf.box("mash_bar_h", "cream", cx, y + 5.0, lz - 1.5, lz + 1.5, width, 5.0)
    arch_ring(sf, cx, y + 4.0, z1 + 8.0, width / 2.0 + 12.0, "palestone", segs=9, thick=14.0, depth=9.0)
    bump("mashrabiya panels")


def wall_lamp(sf, court, lx, y):
    """A sconce lantern on a wall face at y (in the wall sub-frame), warm glass and a brass cap."""
    sf.box("wl_arm", "darkmetal", lx, y + 6.0, court + 212.0, court + 218.0, 10.0, 14.0)
    sf.box("wl_glass", "lantern", lx, y + 16.0, court + 192.0, court + 228.0, 18.0, 18.0)
    sf.ell("wl_bulb", "bulbwarm", lx, y + 16.0, court + 210.0, 5.0, 5.0, 8.0)
    sf.box("wl_cap", "darkmetal", lx, y + 16.0, court + 228.0, court + 234.0, 24.0, 24.0)
    sf.cone("wl_top", "brass", lx, y + 16.0, court + 240.0, 20.0, 12.0)
    bump("wall lamps")


# ------------------------------------------------------------------ the walls
def wall_side(f, court, ox, oy, yaw, length, gate=False):
    """One courtyard wall in a sub-frame whose local +x runs along the wall and whose local +y
    points into the court. Dark plinth, stone body, pale band, dark coping, stepped merlons,
    pilasters, mashrabiya panels with arch rings, and wall lamps on alternate piers.
    gate: leave a GATE_W opening in the middle (the gate structure covers it)."""
    sf = f.sub(ox, oy, yaw, 0.0)
    t = WALL_T
    y_in = t / 2.0
    if gate:
        half = GATE_W / 2.0
        spans = [(-length / 2.0, -half), (half, length / 2.0)]
    else:
        spans = [(-length / 2.0, length / 2.0)]
    for (a, b) in spans:
        cx, ln = (a + b) / 2.0, b - a
        if ln < 60.0:
            continue
        sf.box("wall_plinth", "stonedark", cx, 0.0, court, court + 40.0, ln, t)
        sf.box("wall_body", "stone", cx, 0.0, court + 40.0, court + WALL_MAIN, ln, t)
        sf.box("wall_band", "palestone", cx, 0.0, court + WALL_MAIN, court + WALL_BAND, ln, t + 10.0)
        sf.box("wall_cap", "stonedark", cx, 0.0, court + WALL_BAND, court + WALL_CAP, ln, t + 18.0)
        nm = max(2, int(ln / 190.0))
        for i in range(nm):
            mx = a + (i + 0.5) * ln / nm
            sf.box("merlon", "stone", mx, 0.0, court + WALL_CAP, court + WALL_MER, 100.0, t + 10.0)
            sf.box("merlon_top", "stonedark", mx, 0.0, court + WALL_MER, court + WALL_MER2, 56.0, t + 16.0)
        nb = max(1, int(round(ln / 720.0)))
        bay = ln / nb
        for i in range(nb + 1):
            px = a + i * bay
            sf.box("pilaster", "palestone", px, y_in + 11.0, court, court + 290.0, 34.0, 22.0)
            sf.box("pilaster_cap", "stonedark", px, y_in + 13.0, court + 276.0, court + 290.0, 46.0, 28.0)
            if i % 2 == 0 and abs(px) > abs(px - bay * 0) + 0.0 and abs(px) < length / 2.0 - 60.0:
                wall_lamp(sf, court, px, y_in + 20.0)
        for i in range(nb):
            bc = a + (i + 0.5) * bay
            mashrabiya(sf, bc, y_in + 2.0, min(bay - 80.0, 460.0), court + 76.0, court + 234.0)
        bump("courtyard walls")


def build_gate(f, court, name, hd):
    """The south gate: stone pylons with pale caps and lit brass tops, a horseshoe arch in the
    opening, a dark lintel, a signed panel with the invented lounge name on both faces, an
    interior marble sill and stepping stones to the fountain."""
    y = -hd + WALL_T / 2.0
    for sgn in (-1.0, 1.0):
        px = sgn * (GATE_W / 2.0 + 45.0)
        f.box("gate_pylon", "stone", px, y, court, court + 330.0, 90.0, 100.0)
        f.box("gate_pylon_cap", "palestone", px, y, court + 330.0, court + 346.0, 106.0, 114.0)
        f.box("gate_pylon_top", "stonedark", px, y, court + 346.0, court + 356.0, 66.0, 76.0)
        f.cyl("gate_lamp", "bulbwarm", px, y, court + 356.0, court + 386.0, 11.0)
        f.cone("gate_lamp_cap", "brass", px, y, court + 396.0, 26.0, 20.0)
        f.ell("gate_lamp_finial", "brass", px, y, court + 408.0, 4.0, 4.0, 5.0)
    f.box("gate_lintel", "stonedark", 0.0, y, court + 270.0, court + 300.0, 480.0, 74.0)
    f.box("gate_sign", "charcoal", 0.0, y, court + 300.0, court + 402.0, 560.0, 14.0)
    f.box("gate_sign_frame", "brass", 0.0, y, court + 398.0, court + 404.0, 570.0, 18.0)
    f.text("gate_name_out", name, 0.0, y - 12.0, court + 352.0, 30.0, (255, 226, 180), yaw=270.0)
    f.text("gate_name_in", name, 0.0, y + 12.0, court + 352.0, 30.0, (255, 226, 180), yaw=90.0)
    arch_ring(f.sub(0.0, y, 0.0), 0.0, 0.0, court + 100.0, GATE_W / 2.0 + 12.0, "palestone",
              segs=11, thick=18.0, depth=56.0)
    f.box("gate_sill", "palestone", 0.0, y, court, court + 2.5, GATE_W, 62.0)
    for k, sy in enumerate((-960.0, -760.0, -560.0, -360.0)):
        f.box("gate_step", "paverlight", 70.0 if k % 2 else -70.0, sy, court + 0.5, court + 3.0,
              180.0, 104.0)
    bump("gates")


# ------------------------------------------------------------------ the fountain
def fountain(f, rng):
    """The central octagonal fountain standing on the court floor: tiled basin floor, water,
    a segment rim with a cap course, floating candles, and a two-tier brass-edged centre with
    falling water curtains and a jet on top."""
    z0 = 0.0
    f.cyl("ftn_floor", "stonedark", 0.0, 0.0, z0, z0 + 6.0, 300.0)
    f.cyl("ftn_water", "water", 0.0, 0.0, z0 + 6.0, z0 + 16.0, 285.0)
    n = 14
    for i in range(n):
        a = i * 360.0 / n
        ar = math.radians(a)
        x, y = 330.0 * math.cos(ar), 330.0 * math.sin(ar)
        f.boxc("ftn_rim", "stone", x, y, z0 + 18.0, 152.0, 46.0, 36.0, yaw=a + 90.0)
        f.boxc("ftn_rim_cap", "palestone", x, y, z0 + 39.0, 150.0, 54.0, 6.0, yaw=a + 90.0)
    for i in range(6):
        a = math.radians(i * 60.0 + 15.0)
        f.cyl("ftn_candle", "cream", 230.0 * math.cos(a), 230.0 * math.sin(a), z0 + 16.0,
              z0 + 20.0, 5.0)
        f.ell("ftn_flame", "bulbamber", 230.0 * math.cos(a), 230.0 * math.sin(a), z0 + 23.0,
              2.0, 2.0, 3.5)
    bump("fountains")
    f.cyl("ftn_plinth", "stone", 0.0, 0.0, z0 + 16.0, z0 + 40.0, 85.0)
    f.cyl("ftn_plinth_cap", "palestone", 0.0, 0.0, z0 + 40.0, z0 + 46.0, 95.0)
    f.cyl("ftn_column", "stonedark", 0.0, 0.0, z0 + 46.0, z0 + 190.0, 10.0)
    f.cyl("ftn_bowl_low", "stone", 0.0, 0.0, z0 + 190.0, z0 + 202.0, 130.0)
    f.cyl("ftn_bowl_low_in", "water", 0.0, 0.0, z0 + 202.0, z0 + 205.0, 120.0)
    f.cyl("ftn_ring_low", "brass", 0.0, 0.0, z0 + 202.0, z0 + 206.0, 148.0)
    f.cyl("ftn_column_b", "stonedark", 0.0, 0.0, z0 + 206.0, z0 + 282.0, 8.0)
    f.cyl("ftn_bowl_up", "stone", 0.0, 0.0, z0 + 282.0, z0 + 294.0, 80.0)
    f.cyl("ftn_bowl_up_in", "water", 0.0, 0.0, z0 + 294.0, z0 + 297.0, 72.0)
    f.cyl("ftn_ring_up", "brass", 0.0, 0.0, z0 + 294.0, z0 + 298.0, 96.0)
    f.cyl("ftn_spire", "brass", 0.0, 0.0, z0 + 298.0, z0 + 322.0, 5.0)
    f.ell("ftn_finial", "brass", 0.0, 0.0, z0 + 328.0, 8.0, 8.0, 10.0)
    f.cone("ftn_jet", "glass", 0.0, 0.0, z0 + 350.0, 7.0, 34.0)
    for i in range(10):
        a = math.radians(i * 36.0)
        f.cyl("ftn_fall_low", "glass", 145.0 * math.cos(a), 145.0 * math.sin(a),
              z0 + 22.0, z0 + 204.0, 1.4)
    for i in range(8):
        a = math.radians(i * 45.0 + 10.0)
        f.cyl("ftn_fall_up", "glass", 90.0 * math.cos(a), 90.0 * math.sin(a),
              z0 + 207.0, z0 + 296.0, 1.2)
    for i in range(8):
        a = math.radians(i * 45.0 + 30.0)
        f.ell("ftn_splash", "glass", 145.0 * math.cos(a), 145.0 * math.sin(a), z0 + 18.0,
              5.0, 5.0, 3.0)
    bump("water curtains", 18)
    f.light("ftn_light", 0.0, 0.0, z0 + 260.0, 46.0, 1300.0, (255, 198, 140))


def wall_fountain(f, lx, ly, z0, yaw):
    """A small wall fountain: stone plaque with a teal tile inset, a stone trough with water,
    a brass spout and a falling stream. Faces local +x of its own frame."""
    wf = f.sub(lx, ly, yaw, z0)
    wf.box("wf_plaque", "palestone", 6.0, 0.0, 96.0, 240.0, 20.0, 220.0)
    wf.box("wf_tile", "teal", 17.0, 0.0, 112.0, 224.0, 2.0, 160.0)
    wf.box("wf_trough", "stone", 45.0, 0.0, 0.0, 10.0, 90.0, 280.0)
    for (ox, oy, sx, sy) in ((45.0, 135.0, 90.0, 20.0), (45.0, -135.0, 90.0, 20.0),
                            (85.0, 0.0, 20.0, 250.0)):
        wf.box("wf_wall", "stonedark", ox, oy, 10.0, 50.0, sx, sy)
    wf.box("wf_rim", "palestone", 45.0, 0.0, 50.0, 58.0, 104.0, 296.0)
    wf.box("wf_water", "water", 45.0, 0.0, 30.0, 33.0, 66.0, 244.0)
    wf.rod("wf_spout", "brass", 28.0, 0.0, 150.0, 36.0, 3.0, pitch=90.0)
    wf.cyl("wf_stream", "glass", 46.0, 0.0, 90.0, 120.0, 1.2)
    wf.ell("wf_splash", "glass", 46.0, 0.0, 36.0, 8.0, 8.0, 4.0)
    bump("wall fountains")


# ------------------------------------------------------------------ furniture
def rug(f, lx, ly, z0, w, d, mk, yaw=0.0):
    """A layered rug: base, cream border, dark field and a small diamond medallion.
    Tops step up so no two faces share a height."""
    rf = f.sub(lx, ly, yaw, z0)
    rf.box("rug_base", mk, 0.0, 0.0, 0.0, 1.6, w, d)
    rf.box("rug_border", "cream", 0.0, 0.0, 1.6, 2.6, w - 50.0, d - 50.0)
    rf.box("rug_field", "charcoal" if mk != "charcoal" else "teal", 0.0, 0.0, 2.6, 3.4,
           w - 110.0, d - 110.0)
    rf.boxc("rug_medallion", "teal" if mk != "teal" else "navy", 0.0, 0.0, 3.7, 90.0, 90.0, 0.6,
            yaw=45.0)
    bump("rugs")


def low_sofa(f, lx, ly, z0, yaw, pillow="navy"):
    """A low majlis sofa facing local +x of its own frame: charcoal base, arms and low back on
    the -x side, cream seat and back cushions, two throw pillows."""
    sf = f.sub(lx, ly, yaw, z0)
    sf.box("sofa_base", "charcoal", 0.0, 0.0, 0.0, 30.0, 90.0, 230.0)
    sf.box("sofa_back", "charcoal", -38.0, 0.0, 28.0, 72.0, 16.0, 230.0)
    sf.box("sofa_arm", "charcoal", 0.0, -108.0, 30.0, 58.0, 90.0, 16.0)
    sf.box("sofa_arm", "charcoal", 0.0, 108.0, 30.0, 58.0, 90.0, 16.0)
    sf.box("sofa_seat", "cream", 8.0, 0.0, 30.0, 48.0, 74.0, 196.0)
    sf.box("sofa_backcush", "cream", -26.0, 0.0, 48.0, 70.0, 12.0, 196.0)
    sf.box("sofa_pillow", pillow, -14.0, -56.0, 48.0, 72.0, 22.0, 74.0, yaw=8.0)
    sf.box("sofa_pillow_b", "cream" if pillow == "navy" else "navy", -14.0, 56.0, 48.0, 72.0,
           22.0, 74.0, yaw=-8.0)
    bump("low sofas")


def floor_cushion(f, lx, ly, z0, yaw, mk):
    """A square floor cushion on a low charcoal plinth, dressed with a top pad."""
    cf = f.sub(lx, ly, yaw, z0)
    cf.box("cush_plinth", "charcoal", 0.0, 0.0, 0.0, 14.0, 78.0, 78.0)
    cf.box("cush_body", mk, 0.0, 0.0, 14.0, 32.0, 84.0, 84.0)
    cf.box("cush_top", "cream" if mk != "cream" else "navy", 0.0, 0.0, 32.0, 38.0, 64.0, 64.0)
    bump("floor cushions")


def low_table(f, lx, ly, z0, r=58.0):
    """A low round tray table: pale top, dark leg and foot."""
    f.cyl("ltab_top", "tabletop", lx, ly, z0 + 42.0, z0 + 48.0, r)
    f.cyl("ltab_leg", "darkmetal", lx, ly, z0, z0 + 42.0, 6.0)
    f.cyl("ltab_foot", "black", lx, ly, z0 - 1.0, z0 + 4.0, 28.0)
    bump("low tables")


def hookah(f, lx, ly, z0, yaw=0.0):
    """A shisha pipe standing on z0: brass base and glass bulb, stem, tray, clay bowl with an
    ember, and a hose drooping down onto the table."""
    hf = f.sub(lx, ly, yaw, z0)
    hf.cyl("hk_foot", "brass", 0.0, 0.0, 0.0, 4.0, 15.0)
    hf.ell("hk_base", "brass", 0.0, 0.0, 17.0, 15.0, 15.0, 14.0)
    hf.ell("hk_glass", "glass", 0.0, 0.0, 32.0, 16.0, 16.0, 13.0)
    hf.cyl("hk_stem", "brass", 0.0, 0.0, 28.0, 82.0, 3.2)
    hf.cyl("hk_tray", "brass", 0.0, 0.0, 62.0, 65.0, 21.0)
    hf.cone("hk_bowl", "stonedark", 0.0, 0.0, 91.0, 18.0, 18.0)
    hf.ell("hk_ember", "bulbamber", 0.0, 0.0, 100.0, 4.0, 4.0, 2.5)
    hf.cyl("hk_chimney", "brass", 0.0, 0.0, 98.0, 110.0, 2.0)
    hf.rod("hk_port", "brass", 12.0, 0.0, 58.0, 22.0, 2.4, pitch=90.0)
    pts = [(22.0, 0.0, 58.0), (38.0, 8.0, 44.0), (44.0, 14.0, 24.0), (36.0, 18.0, 8.0),
           (24.0, 20.0, 3.0)]
    for a, b in zip(pts, pts[1:]):
        hf.bar("hk_hose", "black", a[0], a[1], a[2], b[0], b[1], b[2], 2.4)
    hf.cyl("hk_mouth", "brass", 24.0, 20.0, 3.0, 15.0, 2.0)
    bump("hookahs")


def tea_set(f, lx, ly, z0):
    """A brass tray with a teapot, its lid, and three small mint-tea glasses."""
    f.cyl("tea_tray", "brass", lx, ly, z0, z0 + 2.5, 30.0)
    f.ell("tea_pot", "brass", lx - 9.0, ly + 7.0, z0 + 15.0, 13.0, 13.0, 12.0)
    f.cyl("tea_pot_lid", "darkmetal", lx - 9.0, ly + 7.0, z0 + 26.0, z0 + 30.0, 5.0)
    f.ell("tea_pot_knob", "brass", lx - 9.0, ly + 7.0, z0 + 32.0, 2.5, 2.5, 2.5)
    for dx, dy in ((10.0, -8.0), (17.0, 5.0), (4.0, -17.0)):
        f.cyl("tea_glass", "glass", lx + dx, ly + dy, z0 + 2.5, z0 + 12.0, 4.0)
        f.ell("tea_mint", "leaf", lx + dx, ly + dy, z0 + 10.0, 2.5, 2.5, 1.5)
    bump("tea sets")


def hanging_lantern(f, lx, ly, z_top):
    """A glass hanging lantern under a point at z_top: cord, brass cone cap, lit globe, finial."""
    f.cyl("hang_cord", "black", lx, ly, z_top - 44.0, z_top, 1.6)
    f.cone("hang_cap", "brass", lx, ly, z_top - 51.0, 30.0, 14.0)
    f.ell("hang_glass", "glass", lx, ly, z_top - 66.0, 11.0, 11.0, 14.0)
    f.ell("hang_bulb", "bulbwarm", lx, ly, z_top - 66.0, 5.0, 5.0, 7.0)
    f.ell("hang_finial", "brass", lx, ly, z_top - 84.0, 4.0, 4.0, 6.0)
    bump("hanging lanterns")


def floor_lantern(f, lx, ly, z0):
    """A standing lantern on the floor: dark base, four corner posts, a warm bulb under a cap."""
    f.cyl("lant_base", "darkmetal", lx, ly, z0 - 2.0, z0 + 6.0, 18.0)
    for a in (-12.0, 12.0):
        for b in (-12.0, 12.0):
            f.box("lant_post", "black", lx + a, ly + b, z0 + 6.0, z0 + 44.0, 3.5, 3.5)
    f.ell("lant_bulb", "bulbwarm", lx, ly, z0 + 26.0, 9.0, 9.0, 12.0)
    f.box("lant_cap", "darkmetal", lx, ly, z0 + 44.0, z0 + 52.0, 34.0, 34.0)
    f.cone("lant_top", "brass", lx, ly, z0 + 58.0, 26.0, 12.0)
    bump("floor lanterns")


def palm_at(f, rng, lx, ly, z0):
    """A palm in a square stone planter standing on the court at z0."""
    f.box("palm_planter", "planter", lx, ly, z0 - 2.0, z0 + 52.0, 170.0, 170.0)
    f.box("palm_lip", "palestone", lx, ly, z0 + 52.0, z0 + 62.0, 186.0, 186.0)
    f.box("palm_soil", "soil", lx, ly, z0 + 54.0, z0 + 60.0, 154.0, 154.0)
    f.mesh("palm", "palm", lx, ly, z0 + 58.0, rng.uniform(0.0, 360.0), rng.uniform(1.2, 1.45))
    bump("palms")


def flower_bed(f, rng, lx, ly, z0, length, yaw=0.0):
    """A long low stone bed with soil, shrubs and alternating white and red flowers."""
    bf = f.sub(lx, ly, yaw, z0)
    bf.box("bed_wall", "planter", 0.0, 0.0, -2.0, 40.0, length, 120.0)
    bf.box("bed_soil", "soil", 0.0, 0.0, 34.0, 38.0, length - 16.0, 104.0)
    n = max(2, int(length / 90.0))
    for i in range(n):
        x = -length / 2.0 + 50.0 + (length - 100.0) * i / max(1, n - 1)
        bf.ell("bed_leaf", "leaf", x, rng.uniform(-10.0, 10.0), 58.0, 32.0, 32.0, 26.0)
        bf.ell("bed_flower", "flowerwhite" if i % 2 == 0 else "flowerred",
               x + 12.0, rng.uniform(-8.0, 8.0), 52.0, 9.0, 9.0, 6.0)
    bump("flower beds")


def string_span(f, p1, p2, pz, sag=60.0, step=150.0, lantern_every=0):
    """A sagging wire between two local points at height pz with warm bulbs, and a hanging
    lantern at every lantern_every-th point (0: no lanterns)."""
    x1, y1 = f.world(p1[0], p1[1])
    x2, y2 = f.world(p2[0], p2[1])
    span = math.hypot(x2 - x1, y2 - y1)
    n = max(2, int(span / step))
    pts = [(x1 + (x2 - x1) * i / n, y1 + (y2 - y1) * i / n,
            pz - sag * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for i in range(n):
        f.b.seg("string_wire", "wire", pts[i], pts[i + 1], 1.8)
    for i in range(1, n):
        x, y, z = pts[i]
        f.b.ell("string_bulb", "bulbwarm", x, y, z - 7.0, 3.6, 3.6, 5.0)
        bump("string bulbs")
    if lantern_every:
        for i in range(1, n, lantern_every):
            x, y, z = pts[i]
            f.b.cyl("hang_cord", "black", x, y, z - 22.0, 44.0, 1.6)
            f.b.cone("hang_cap", "brass", x, y, z - 51.0, 30.0, 14.0)
            f.b.ell("hang_glass", "glass", x, y, z - 66.0, 11.0, 11.0, 14.0)
            f.b.ell("hang_bulb", "bulbwarm", x, y, z - 66.0, 5.0, 5.0, 7.0)
            f.b.ell("hang_finial", "brass", x, y, z - 84.0, 4.0, 4.0, 6.0)
            bump("hanging lanterns")
    bump("string spans")


# ------------------------------------------------------------------ one lounge
def build_nook(f, rng, lx, ly, yaw, rug_mk, pillow_mk):
    """One majlis nook: a rug, a low sofa with its back to the wall facing local +x, a low
    table with a hookah and mint tea, floor cushions and a floor lantern."""
    g = f.sub(lx, ly, yaw, 0.0)
    rug(g, 0.0, 0.0, 0.0, 460.0, 360.0, rug_mk)
    low_sofa(g, -55.0, 0.0, 3.4, 0.0, pillow_mk)
    low_table(g, 150.0, 0.0, 3.4)
    hookah(g, 148.0, -6.0, 51.4)
    tea_set(g, 152.0, 34.0, 51.4)
    floor_cushion(g, 265.0, -135.0, 3.4, 180.0, "teal" if pillow_mk == "navy" else "navy")
    floor_cushion(g, 265.0, 135.0, 3.4, 180.0, pillow_mk)
    floor_lantern(g, 195.0, -200.0, 3.4)
    bump("majlis nooks")


def build_tea_counter(f, court, name):
    """The tea counter against the south wall, east of the gate, facing north: stone body,
    pale top, back shelves with lit bottles and a glow strip, a samovar, glasses, stools,
    hanging lanterns and a MINT TEA sign."""
    cx, cy = 800.0, -1040.0
    f.box("tea_kick", "black", cx, cy, court, court + 8.0, 500.0, 80.0)
    f.box("tea_body", "stone", cx, cy, court + 8.0, court + 96.0, 520.0, 90.0)
    f.box("tea_top", "palestone", cx, cy, court + 96.0, court + 104.0, 560.0, 116.0)
    f.boxc("tea_rail", "brass", cx, cy + 62.0, court + 30.0, 500.0, 6.0, 6.0)
    # back bar on the wall: cabinet, two glass shelves, glow strip, bottles
    f.box("tea_cab", "black", cx, cy - 44.0, court, court + 150.0, 520.0, 56.0)
    for k in range(2):
        sz = court + 74.0 + k * 46.0
        f.box("tea_shelf", "glass", cx, cy - 54.0, sz, sz + 3.0, 480.0, 32.0)
        f.box("tea_glow", cx != cx and "" or "glow", cx, cy - 40.0, sz + 4.0, sz + 7.0, 460.0, 8.0)
        for j in range(8):
            bx = cx - 210.0 + j * 60.0
            bh = 20.0 + (j % 3) * 5.0
            f.cyl("tea_bottle", "bottle" if j % 3 else "glass", bx, cy - 54.0, sz + 3.0,
                  sz + 3.0 + bh, 4.0)
    # samovar and glasses on the counter
    f.ell("tea_samovar", "brass", cx - 170.0, cy, court + 120.0, 20.0, 20.0, 18.0)
    f.cone("tea_samovar_top", "brass", cx - 170.0, cy, court + 146.0, 16.0, 22.0)
    f.cyl("tea_samovar_lid", "darkmetal", cx - 170.0, cy, court + 156.0, court + 160.0, 6.0)
    for dx in (-40.0, 30.0, 100.0, 170.0):
        f.cyl("tea_cup", "glass", cx + dx, cy, court + 104.0, court + 113.0, 4.0)
    # stools north of the counter, facing it
    for dx in (-170.0, 0.0, 170.0):
        f.cyl("tea_stool_base", "darkmetal", cx + dx, cy + 165.0, court, court + 5.0, 19.0)
        f.cyl("tea_stool_post", "black", cx + dx, cy + 165.0, court + 4.0, court + 58.0, 3.0)
        f.cyl("tea_stool_seat", "cream", cx + dx, cy + 165.0, court + 56.0, court + 64.0, 21.0)
        bump("tea stools")
    # beam with two hanging lanterns over the counter, and the lit sign on the wall
    f.box("tea_beam", "black", cx, cy + 44.0, court + 240.0, court + 250.0, 560.0, 8.0)
    for dx in (-150.0, 150.0):
        f.cyl("hang_cord", "black", cx + dx, cy + 44.0, court + 194.0, court + 240.0, 1.6)
        f.cone("hang_cap", "brass", cx + dx, cy + 44.0, court + 187.0, 30.0, 14.0)
        f.ell("hang_glass", "glass", cx + dx, cy + 44.0, court + 172.0, 11.0, 11.0, 14.0)
        f.ell("hang_bulb", "bulbwarm", cx + dx, cy + 44.0, court + 172.0, 5.0, 5.0, 7.0)
        f.ell("hang_finial", "brass", cx + dx, cy + 44.0, court + 154.0, 4.0, 4.0, 6.0)
    f.text("tea_name", "MINT TEA", cx, cy + 56.0, court + 272.0, 26.0, (255, 226, 180), yaw=90.0)
    f.light("tea_light", cx, cy + 30.0, court + 220.0, 30.0, 850.0, (255, 202, 148))
    bump("tea counters")


def build_lounge_inframe(b, rng, cx, cy, gz, foot, name, yaw):
    """Queue one complete shisha courtyard. Everything goes through one Frame at the court
    centre, so yaw 0 and yaw 90 lounges are the same code path. gz is the highest traced ground
    under the site; foot is the lowest, 120 cm below grade."""
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    court = gz + FLOOR_TOP
    f = Frame(b, cx, cy, gz, yaw)
    # floor: thick body under a paver slab, with a butted teal inlay ring
    f.box("yard_body", "stone", 0.0, 0.0, -120.0 - gz + gz, FLOOR_TOP - 5.0, SITE_W, SITE_D)
    f.box("yard_pave", "pavers", 0.0, 0.0, FLOOR_TOP - 5.0, FLOOR_TOP, SITE_W, SITE_D)
    f.box("yard_inlay", "teal", 0.0, hd - 60.0, FLOOR_TOP, FLOOR_TOP + 0.6, SITE_W - 200.0, 46.0)
    f.box("yard_inlay", "teal", 0.0, -(hd - 60.0), FLOOR_TOP, FLOOR_TOP + 0.6, SITE_W - 200.0, 46.0)
    f.box("yard_inlay", "teal", hw - 60.0, 0.0, FLOOR_TOP, FLOOR_TOP + 0.6, 46.0, SITE_D - 300.0)
    f.box("yard_inlay", "teal", -(hw - 60.0), 0.0, FLOOR_TOP, FLOOR_TOP + 0.6, 46.0, SITE_D - 300.0)
    # walls: south gate wall, north, east and west butt between them
    wall_side(f, court, 0.0, -hd + WALL_T / 2.0, 0.0, SITE_W, gate=True)
    wall_side(f, court, 0.0, hd - WALL_T / 2.0, 180.0, SITE_W)
    wall_side(f, court, -hw + WALL_T / 2.0, 0.0, -90.0, SITE_D - 2 * WALL_T)
    wall_side(f, court, hw - WALL_T / 2.0, 0.0, 90.0, SITE_D - 2 * WALL_T)
    build_gate(f, court, name, hd)
    fountain(f, rng)
    # three majlis nooks round the fountain, sofas facing inward
    build_nook(f, rng, 0.0, 760.0, -90.0, "navy", "navy")       # north, facing south
    build_nook(f, rng, -1020.0, -300.0, 0.0, "teal", "teal")     # west, facing east
    build_nook(f, rng, 1020.0, -300.0, 180.0, "navy", "teal")    # east, facing west
    build_tea_counter(f, court, name)
    wall_fountain(f, 480.0, hd - WALL_T - 4.0, court, -90.0)
    # palms at the four corners, flower beds along three walls
    palm_at(f, rng, -1310.0, 850.0, court)
    palm_at(f, rng, 1310.0, 850.0, court)
    palm_at(f, rng, -1310.0, -900.0, court)
    palm_at(f, rng, 1310.0, -950.0, court)
    flower_bed(f, rng, -1000.0, hd - WALL_T - 60.0, court, 500.0)
    flower_bed(f, rng, 1000.0, hd - WALL_T - 60.0, court, 500.0)
    flower_bed(f, rng, -hw + WALL_T + 60.0, 500.0, court, 400.0, yaw=90.0)
    flower_bed(f, rng, hw - WALL_T - 60.0, 500.0, court, 400.0, yaw=90.0)
    # floor lanterns at the fountain corners
    for (sx, sy) in ((-640.0, -640.0), (640.0, -640.0), (-640.0, 640.0), (640.0, 640.0)):
        floor_lantern(f, sx, sy, court)
    # sagging string lights across the court with hanging lanterns
    string_span(f, (-500.0, -1050.0), (-500.0, 1050.0), court + 300.0, sag=55.0, lantern_every=3)
    string_span(f, (500.0, -1050.0), (500.0, 1050.0), court + 300.0, sag=55.0, lantern_every=4)
    string_span(f, (-1400.0, -420.0), (1400.0, -420.0), court + 300.0, sag=55.0, lantern_every=4)
    string_span(f, (-1400.0, 420.0), (1400.0, 420.0), court + 300.0, sag=55.0, lantern_every=4)
    f.light("gate_light", 0.0, -hd + 260.0, court + 330.0, 34.0, 1000.0, (255, 214, 160))
    f.light("nook_light", 0.0, 700.0, court + 230.0, 30.0, 900.0, (255, 202, 148))
    bump("courtyard lounges")


# ------------------------------------------------------------------ one lounge on one block
def try_block(b, clear, block, name, rng):
    """Try block interiors (two turns, a small offset grid) as a lounge site. Returns the centre
    or None; a lounge that fails mid-build contributes nothing."""
    x0, x1, y0, y1 = OP.block(block)
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    offsets = [(0.0, 0.0), (550.0, -420.0), (-550.0, 420.0), (550.0, 420.0),
               (-550.0, -420.0), (0.0, 760.0), (0.0, -760.0)]
    for yaw in (0.0, 90.0):
        gx, gd = (hw + MARGIN, hd + MARGIN) if yaw == 0.0 else (hd + MARGIN, hw + MARGIN)
        for (ox, oy) in offsets:
            cx, cy = (x0 + x1) / 2.0 + ox, (y0 + y1) / 2.0 + oy
            if not (x0 + BLOCK_KEEP <= cx - gx and cx + gx <= x1 - BLOCK_KEEP
                    and y0 + BLOCK_KEEP <= cy - gd and cy + gd <= y1 - BLOCK_KEEP):
                continue  # keep clear of streets, sidewalks and the block's street wall
            f = Frame(b, cx, cy, 0.0, yaw)
            pts_local = [(-hw, -hd), (hw, -hd), (-hw, hd), (hw, hd), (0.0, 0.0),
                         (-hw, 0.0), (hw, 0.0), (0.0, -hd), (0.0, hd)]
            zs = []
            ok = True
            for (lx, ly) in pts_local:
                qx, qy = f.world(lx, ly)
                if keepout(qx, qy):
                    ok = False
                    break
                z = land(clear, qx, qy)
                if z is None:
                    ok = False
                    break
                zs.append(z)
            if not ok or len(zs) != len(pts_local):
                continue
            if max(zs) - min(zs) > FLAT_TOL:
                continue
            gz = max(zs)
            foot = min(zs) - 120.0
            if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 1700.0,
                                  what=f"shisha lounge {block}"):
                continue
            local = Batch()
            snap = dict(COUNT)
            try:
                build_lounge_inframe(local, rng, cx, cy, gz, foot, name, yaw)
            except Exception as e:  # noqa: BLE001
                COUNT.clear()
                COUNT.update(snap)
                log(f"lounge FAILED on {block}, nothing from it kept: {e}\n"
                    f"{traceback.format_exc()[-1200:]}")
                return None
            clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 1700.0)
            b.merge(local)
            log(f"built {name} on {block} at ({cx:.0f}, {cy:.0f}, court {gz + FLOOR_TOP:.0f}, yaw {yaw:.0f})")
            return (cx, cy)
    log(f"skip {block}: no interior spot with room for a lounge")
    return None


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing asset stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    built = []                  # (block, cx, cy)

    blocks = DP.theme_blocks("oldtown") + DP.theme_blocks("market")
    for block in sorted(blocks, key=lambda blk: OP.seed(P + blk)):
        if len(built) >= MAX_LOUNGES:
            break
        rng = random.Random(OP.seed(P + block))
        name = LOUNGE_NAMES[len(built) % len(LOUNGE_NAMES)]
        at = try_block(batch, clear, block, name, rng)
        if at is not None:
            built.append((block, at[0], at[1]))
        else:
            SKIPPED.append(block)

    batch.flush()
    if not built:
        log("ERROR: no block had room for a shisha lounge (every block was tried; see the skip lines above)")
    else:
        log(f"shisha lounges built: {len(built)}/{MAX_LOUNGES} " +
            ", ".join(f"{LOUNGE_NAMES[i % len(LOUNGE_NAMES)]} ({blk})" for i, (blk, _, _) in enumerate(built)))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")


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
