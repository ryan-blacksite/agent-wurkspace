"""par_rain_gardens_spas (SWARM.md job 877, label prefix prgsx_, folder City/Paradise/RainGardenSpas):
Rain garden spas: a glass spa pavilion with a rain wall, warm pools, a quiet garden and loungers.

Ryan's request (SWARM.md job table row 877, word for word): "Rain garden spas: a glass spa
pavilion with a rain wall, warm pools, a quiet garden and loungers".

Governing sections (SWARM.md): the Dec 13 utopia rule (add places to hang out and talk, never
tear out what is built), the City build-out rules (RULES.md: additions only, every spot checked
with city_clear.py, stay in your job's places, scripts only, one shared checkout, no big files),
the Wave 2 model rule (bulk city work runs on Haiku, Luna, OpenCode Go free, Muse Spark and the
local Qwen; photoreal bar, invented names, no people, no real brands), and the look for all of
them (modern Dubai-style downtown: whites, light and mid greys, glass, brushed and dark metal,
dark greys and blacks; no browns on anything new). No final pass.

What it builds and where (found at run time, nothing guessed in advance): up to two walled
rain-garden spas, one per district at most, tried in order: wellness, gardens, lakeside, resort,
campus, estates (ring 2 / ring 3 park districts from outskirts_plan.py). A site is a
60 x 44 m walled garden on a block interior (at least 5 m inside the block line, so never on
asphalt), on dry traced land varying at most 250 cm, fully clear of every existing actor, and
clear of the River Walk keep-out. A district with no fitting block is logged and the next is
tried; a spa that cannot be built is skipped whole, never half-built.
Each spa (local cm, site 6000 x 4400, terrace top pz):
- a stone terrace platform with pale paving and a darker border inlay;
- a pale stone perimeter wall with coping, taller corner piers with lantern globes, and an
  open gate on the east side with dark posts, a lintel, the spa's lit invented name and
  hanging lanterns;
- a glass spa pavilion (stone platform, dark posts, full glass walls with slim mullion bars
  and a mid rail, deep overhanging white roof with dark fascia, lit invented-name fascia):
  a tea counter with stools, a back shelf with lit bottles, a lounge corner with a low table
  and floor cushions, a bench with folded towels, hanging paper lanterns and warm light;
- a rain wall: a tall dark stone wall with pale coping and vertical fins, a glassy falling
  sheet on its garden face breaking into foam lines, and a long basin with stone rims,
  coping, open water and foam at the sheet foot, plus a lit plaque;
- two warm pools (stone rims and coping, dark floors, open water, a warm LED strip at the
  waterline, entry steps, steam wisps), loungers with side tables, drinks and books, and a
  towel bench;
- a quiet garden: lawn panels, a paved central walk with kerb borders and spurs to the
  pavilion door and the pools, planting beds with soil, shrubs, ferns and a bamboo screen,
  cloud-pruned pines, maples with fallen leaves, moss mounds, boulders, stone lanterns,
  stone benches, festoon spans on dark posts, bollard lanterns along the walk and warm
  shadowless point lights (capped, the rest of the glow is emissive).
Repeated parts are instanced (one ISM actor per part). No people, no real brands, no browns:
stone, pale stone, white, concrete, black, dark metal, brushed steel and glass, with green
planting, cream cushions and warm light.

Helpers read and reused: city_clear.py (Clearance for every box; stand on clear.ground),
city_plan.py (WATER_Z to tell land from water), outskirts_plan.py (ring 2 / ring 3 districts,
block rects, deterministic seeds), rw_keepout.py (never build in the River Walk keep-out),
and the part builders of par_tea_gardens.py (Batch/Frame instancing, pine, maple, bamboo,
fern, moss, stone lantern, festoon and bollard pieces, TextRender signs, shadowless lights,
and the check-then-claim-together habit), cross-checked against par_floating_spas.py
(own-prefix destroy after materials load, label-first actors, edge-on boxes). Every material
and mesh path reused was checked under unreal/Content/ on this branch; new assets: none.

Safety: the ONLY actors ever destroyed are prgsx_* from a previous run of this script
(destroyed after every material path has loaded, so a missing asset stops the run before
anything is destroyed). Nothing existing is moved, rotated, rescaled, re-materialled, hidden
or deleted; nothing is hidden by this job.

Run in the live editor (PC session only):  py "Scripts/par_rain_gardens_spas.py"
Log: par_rain_gardens_spas.txt next to this script. Never saves. Safe to re-run (destroys
only prgsx_* first). Units are cm, z is up.
Model: Muse Spark 1.3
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

P = "prgsx_"
FOLDER = "City/Paradise/RainGardenSpas"

PD = "/Game/Bay/ParkDetail/"
BAY = "/Game/Bay/"
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
# Existing materials only, first choice first. All paths verified under unreal/Content/.
MATS = {
    "grass": [RB + "M_RBT_Lawn", PD + "MI_ParkX_Grass"],
    "pave": [PD + "MI_ParkX_Pave"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "stone": [PLZ + "M_PLZ_Stone", RB + "M_RB_PathGranite"],
    "stonedark": [PLZ + "M_PLZ_StoneDark", PLZ + "M_PLZ_Black"],
    "palestone": [SF + "M_SF_PaleStone", PLZ + "M_PLZ_White"],
    "white": [PLZ + "M_PLZ_White"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass", RB + "M_RB_Glass"],
    "water": [PLZ + "M_PLZ_Water", BAY + "M_Bay_Water"],
    "foam": [PLZ + "M_PLZ_White"],
    "glow": [SG + "M_SGN_GlowWarm"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "lantern": [RB + "M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "shelfglow": [LX + "M_Lifex_ShelfGlow", SG + "M_SGN_GlowWarm"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "counterglow": [LX + "M_Lifex_CounterGlow", LX + "M_Lifex_BulbWarm"],
    "soil": [PLZ + "M_PLZ_Soil", LX + "M_Lifex_Soil"],
    "moss": [PD + "MI_ParkX_Grass"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": [PD + "MI_ParkX_Leaf_lime"],
    "pine": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_Shrub"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_b", PD + "MI_ParkX_Leaf_shrub_c"],
    "maple": [LX + "M_Lifex_FlowerRed", PD + "M_ParkX_Bloom"],
    "maplegold": [LX + "M_Lifex_FlowerGold", LX + "M_Lifex_Bloom"],
    "bloom": [PD + "M_ParkX_Bloom"],
    "bark": [PD + "M_ParkX_Bark", PLZ + "M_PLZ_Trunk"],
    "bamboo": [PD + "MI_ParkX_Leaf_lime", PD + "MI_ParkX_Leaf_plane"],
    "cushion_sage": [LX + "M_Lifex_UmbSage"],
    "cushion_navy": [LX + "M_Lifex_UmbNavy"],
    "cushion_cream": [LX + "M_Lifex_UmbCream"],
    "tabletop": [LX + "M_Lifex_TableTop", SF + "M_SF_PaleStone"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

SPA_NAMES = ["RAINFALL GARDEN SPA", "MONSOON HOUSE SPA"]
PAVILION_NAMES = ["RAIN TEA COUNTER", "MIST TEA COUNTER"]
DISTRICT_ORDER = ["wellness", "gardens", "lakeside", "resort", "campus", "estates"]
SITE_W, SITE_D = 6000.0, 4400.0   # one spa's walled site, 60 x 44 m
FLAT_TOL = 250.0                  # max traced ground spread under a site (cm)
WATER_TOL = 5.0
MAX_SPAS = 2
MAX_LIGHTS = 16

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
    """Existing materials only. A key with nothing loadable stops the run before anything is
    destroyed (RULES.md checklist item 8)."""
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
    if not eal.does_asset_exist(TEXT_MAT):
        raise RuntimeError(f"required text material missing: {TEXT_MAT}")
    for path in (CUBE, CYL, SPHERE):
        if unreal.load_asset(path) is None:
            raise RuntimeError(f"missing engine mesh (should be on main): {path}")
    log(f"materials: {len(M)} existing materials loaded, none created")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)  # first: a failure below is still cleaned up on the next run
    a.set_folder_path(FOLDER)
    sm = unreal.load_asset(mesh)
    if sm is None:
        raise RuntimeError(f"mesh did not load: {mesh}")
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
    return a


NO_SHADOW = ("glow", "bulb", "glass", "foam", "lantern", "bloom", "maple", "counter", "water")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A spa builds into its own Batch, merged only
    when the whole spa succeeds.

    NOTE: box/cyl/ell take centre positions and full sizes (engine-centred 100 cm shapes),
    while Frame.box/boxc take bottom/top heights above the frame. They must not be mixed up.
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


class Frame:
    """A local frame: lx along world +x at yaw 0, ly along world +y, z up from oz.
    box() takes bottom/top heights above the frame; boxc() takes a centre height."""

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
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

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


# ------------------------------------------------------------------ spa layout (local cm, site 6000 x 4400)
# Gate on the east wall (lx 2900, opening ly -325..325, met by the gate posts).
# Central walk along ly 0. Pavilion west (centre -1400, 900, 1200 x 800, door on its south face). Rain wall and
# basin east of centre (wall plane lx 700, wall spans site ly 200..1600; basin
# west of the wall, spanning site ly 150..1650). Warm pools south (P1 centre 300,-1000; P2 centre 1700,-950,
# each 640 x 480 outer).
PAV_CX, PAV_CY, PAV_W, PAV_D = -1400.0, 900.0, 1200.0, 800.0
RAIN_LX = 700.0
POOL1_CX, POOL1_CY = 300.0, -1000.0
POOL2_CX, POOL2_CY = 1700.0, -950.0
POOL_W, POOL_D = 640.0, 480.0


# ------------------------------------------------------------------ small parts
def boulder(f, rng, lx, ly, z0, s):
    """A half-buried irregular rock."""
    f.ell("boulder", rng.choice(("stone", "stonedark", "stone")), lx, ly, z0 + s * 0.28,
          s * rng.uniform(0.85, 1.2), s * rng.uniform(0.7, 1.05), s * rng.uniform(0.42, 0.62),
          yaw=rng.uniform(0.0, 360.0))
    bump("boulders")


def stone_lantern(f, rng, lx, ly, z0, s=1.0, lit=True):
    """A Japanese stone lantern (toro): base, stem, firebox with warm panes, cap and jewel."""
    f.cyl("toro_base", "stone", lx, ly, z0, z0 + 22.0 * s, 30.0 * s)
    f.cyl("toro_stem", "stone", lx, ly, z0 + 20.0 * s, z0 + 92.0 * s, 12.0 * s)
    f.box("toro_box", "stone", lx, ly, z0 + 92.0 * s, z0 + 132.0 * s, 44.0 * s, 44.0 * s)
    if lit:
        for dx, dy in ((22.5 * s, 0.0), (-22.5 * s, 0.0), (0.0, 22.5 * s), (0.0, -22.5 * s)):
            if dx:
                f.box("toro_pane", "lantern", lx + dx, ly + dy, z0 + 100.0 * s, z0 + 124.0 * s,
                      3.0, 20.0 * s)
            else:
                f.box("toro_pane", "lantern", lx + dx, ly + dy, z0 + 100.0 * s, z0 + 124.0 * s,
                      20.0 * s, 3.0)
            # NOTE: panes sit just proud of the firebox faces (box is 44 wide, panes at +-22.5).
        f.ell("toro_glow", "bulb", lx, ly, z0 + 112.0 * s, 8.0 * s, 8.0 * s, 8.0 * s)
    f.box("toro_cap", "stonedark", lx, ly, z0 + 132.0 * s, z0 + 150.0 * s, 64.0 * s, 64.0 * s)
    f.ell("toro_jewel", "stone", lx, ly, z0 + 158.0 * s, 8.0 * s, 8.0 * s, 10.0 * s)
    bump("stone lanterns")


def niwaki(f, rng, lx, ly, z0, s=1.0):
    """A cloud-pruned pine: short trunk with bark plates and layered foliage pads."""
    f.cyl("pine_trunk", "bark", lx, ly, z0 - 6.0, z0 + 150.0 * s, 16.0 * s)
    f.cyl("pine_limb", "bark", lx, ly, z0 + 130.0 * s, z0 + 210.0 * s, 9.0 * s)
    pads = [(0.0, 0.0, 215.0, 95.0, 80.0), (55.0, 30.0, 175.0, 70.0, 60.0), (-50.0, -25.0, 180.0, 62.0, 55.0)]
    for i, (dx, dy, hz, rx, ry) in enumerate(pads):
        qx, qy = lx + dx * s, ly + dy * s
        f.ell("pine_pad", "pine", qx, qy, z0 + hz * s, rx * s, ry * s, 16.0 * s,
              yaw=rng.uniform(0.0, 360.0))
        f.ell("pine_pad_top", "leaf2", qx, qy, z0 + (hz + 10.0) * s, rx * 0.7 * s, ry * 0.7 * s,
              10.0 * s, yaw=rng.uniform(0.0, 360.0))
    bump("pines")


def maple(f, rng, lx, ly, z0, s=1.0):
    """A small maple: slim dark trunk and foliage in red, gold and bloom, with fallen leaves."""
    f.cyl("maple_trunk", "bark", lx, ly, z0 - 4.0, z0 + 190.0 * s, 10.0 * s)
    f.cyl("maple_limb_a", "bark", lx, ly, z0 + 150.0 * s, z0 + 240.0 * s, 6.0 * s)
    blobs = [(0.0, 0.0, 260.0, 110.0), (70.0, 40.0, 220.0, 70.0), (-65.0, -30.0, 225.0, 66.0),
             (10.0, -60.0, 205.0, 55.0)]
    for dx, dy, hz, r in blobs:
        f.ell("maple_leaf", rng.choice(("maple", "maple", "maplegold", "bloom")),
              lx + dx * s, ly + dy * s, z0 + hz * s, r * s, r * 0.85 * s, r * 0.55 * s,
              yaw=rng.uniform(0.0, 360.0))
    for _ in range(10):      # fallen leaves on the grass below
        a = rng.uniform(0.0, 360.0)
        f.ell("fallen_leaf", rng.choice(("maple", "maplegold")),
              lx + math.cos(math.radians(a)) * rng.uniform(60.0, 190.0) * s,
              ly + math.sin(math.radians(a)) * rng.uniform(60.0, 190.0) * s, z0 + 2.0,
              rng.uniform(5.0, 9.0), rng.uniform(5.0, 9.0), 1.6)
    bump("maples")


def bamboo_clump(f, rng, lx, ly, z0, s=1.0, n=5):
    """A bamboo clump: thin green canes with small leaf tops."""
    for _ in range(n):
        a = rng.uniform(0.0, 360.0)
        dx, dy = rel(0.0, 0.0, a, rng.uniform(0.0, 40.0) * s, 0.0)
        h = rng.uniform(220.0, 380.0) * s
        f.cyl("bamboo_cane", "bamboo", lx + dx, ly + dy, z0 - 3.0, z0 + h, rng.uniform(2.2, 3.4))
        f.ell("bamboo_top", "bamboo", lx + dx, ly + dy, z0 + h - 12.0, rng.uniform(18.0, 28.0),
              rng.uniform(18.0, 28.0), rng.uniform(12.0, 18.0), yaw=a)
    bump("bamboo clumps")


def shrub(f, rng, lx, ly, z0, s=1.0):
    """A rounded clipped shrub with a lighter top."""
    f.ell("shrub", rng.choice(("shrub", "shrub", "leaf", "leaf2")), lx, ly, z0 + 26.0 * s,
          34.0 * s, 30.0 * s, 26.0 * s, yaw=rng.uniform(0.0, 360.0))
    f.ell("shrub_top", "leaf2", lx, ly, z0 + 44.0 * s, 20.0 * s, 17.0 * s, 12.0 * s,
          yaw=rng.uniform(0.0, 360.0))
    bump("shrubs")


def fern_clump(f, rng, lx, ly, z0, s=1.0):
    for _ in range(4):
        a = rng.uniform(0.0, 360.0)
        dx, dy = rel(0.0, 0.0, a, rng.uniform(0.0, 20.0) * s, 0.0)
        f.ell("fern", rng.choice(("leaf", "leaf2", "pine")), lx + dx, ly + dy,
              z0 + rng.uniform(10.0, 22.0) * s, rng.uniform(16.0, 26.0) * s,
              rng.uniform(16.0, 26.0) * s, rng.uniform(8.0, 13.0) * s, yaw=a)
    bump("ferns")


def moss_mound(f, rng, lx, ly, z0, s=1.0):
    f.ell("moss", "moss", lx, ly, z0 + 2.0, rng.uniform(40.0, 80.0) * s,
          rng.uniform(35.0, 70.0) * s, rng.uniform(7.0, 13.0) * s, yaw=rng.uniform(0.0, 360.0))
    bump("moss mounds")


def lounger(f, lx, ly):
    """A pool lounger 176 long: feet toward +lx, stepped reclined back at -lx, a towel on the pad."""
    for u in (-68.0, 68.0):
        for v in (-24.0, 24.0):
            f.box("lounger_leg", "black", lx + u, ly + v, 0.0, 26.0, 6.0, 6.0)
    f.box("lounger_frame", "black", lx, ly, 26.0, 34.0, 176.0, 64.0)
    f.box("lounger_pad", "cushion_cream", lx + 6.0, ly, 34.0, 44.0, 164.0, 58.0)
    f.box("lounger_back", "cushion_sage", lx - 80.0, ly, 34.0, 62.0, 16.0, 58.0)
    f.box("lounger_back", "cushion_sage", lx - 94.0, ly, 58.0, 88.0, 12.0, 58.0)
    f.box("lounger_towel", "cushion_cream", lx + 34.0, ly, 44.0, 47.0, 100.0, 40.0)
    bump("loungers")


def side_table(f, lx, ly):
    """A small pedestal side table with two drinks and a book."""
    f.cyl("side_table_foot", "black", lx, ly, 0.0, 6.0, 14.0)
    f.cyl("side_table_stem", "steel", lx, ly, 6.0, 52.0, 3.0)
    f.cyl("side_table_top", "tabletop", lx, ly, 52.0, 58.0, 26.0)
    f.cyl("side_table_glass", "bottle", lx - 10.0, ly + 8.0, 58.0, 70.0, 3.5)
    f.cyl("side_table_glass", "bottle", lx + 8.0, ly - 10.0, 58.0, 68.0, 3.5)
    f.box("side_table_book", "cushion_navy", lx + 2.0, ly + 2.0, 58.0, 62.0, 26.0, 20.0)
    bump("side tables")


def stone_bench(f, lx, ly, yaw=0.0):
    """A stone bench 200 long facing +lx at yaw 0: legs, seat, backrest, a folded towel stack."""
    g = f.sub(lx, ly, yaw)
    for dy in (-70.0, 70.0):
        g.box("bench_leg", "stonedark", 0.0, dy, 0.0, 42.0, 40.0, 24.0)
    g.box("bench_seat", "palestone", 0.0, 0.0, 42.0, 52.0, 60.0, 200.0)
    g.box("bench_back", "palestone", -27.0, 0.0, 52.0, 110.0, 6.0, 200.0)
    for k in range(3):
        g.box("bench_towel", "cushion_cream", 8.0, -50.0, 52.0 + k * 8.0, 59.0 + k * 8.0, 36.0, 44.0)
    bump("stone benches")


def bollard(f, lx, ly):
    """A short walk bollard lantern: dark base, steel post, warm globe, dark cap."""
    f.cyl("bollard_base", "black", lx, ly, 0.0, 8.0, 13.0)
    f.cyl("bollard_post", "steel", lx, ly, 8.0, 78.0, 4.5)
    f.ell("bollard_globe", "bulb", lx, ly, 88.0, 10.0, 10.0, 12.0)
    f.box("bollard_cap", "black", lx, ly, 96.0, 110.0, 22.0, 22.0)
    bump("bollard lanterns")


def festoon(f, p0, p1, sag=45.0):
    """A sagging festoon wire with warm bulbs between two frame-local points (lx, ly, lz)."""
    w0 = f.at3(*p0)
    w1 = f.at3(*p1)
    ln = math.hypot(w1[0] - w0[0], w1[1] - w0[1])
    n = max(4, int(math.ceil(ln / 260.0)))
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        pts.append((w0[0] + (w1[0] - w0[0]) * t, w0[1] + (w1[1] - w0[1]) * t,
                    w0[2] + (w1[2] - w0[2]) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        hl = math.hypot(c[0] - a[0], c[1] - a[1])
        if hl < 0.5:
            continue
        f.b.box("festoon_wire", "black", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
                math.hypot(hl, c[2] - a[2]), 1.4, 1.4, math.degrees(math.atan2(c[1] - a[1], c[0] - a[0])),
                -math.degrees(math.atan2(c[2] - a[2], hl)), 0.0)
    for p in pts[1:-1]:
        f.b.cyl("festoon_drop", "black", p[0], p[1], p[2] - 4.5, 9.0, 1.6)
        f.b.ell("festoon_bulb", "bulb", p[0], p[1], p[2] - 11.0, 4.2, 4.2, 5.8, yaw=0.0)
    bump("festoon spans")


def festoon_post(f, lx, ly):
    """A dark festoon post with a finial ball, carrying wires at 330."""
    f.box("festoon_post_base", "black", lx, ly, 0.0, 10.0, 30.0, 30.0)
    f.cyl("festoon_post", "darkmetal", lx, ly, 10.0, 330.0, 5.0)
    f.ell("festoon_finial", "brass", lx, ly, 338.0, 9.0, 9.0, 9.0)
    bump("festoon posts")


# ------------------------------------------------------------------ terrace, wall, gate
def build_platform(f, cx, cy, gz, foot, hw, hd):
    """Stone terrace: a dark plinth from the lowest ground, pale paving on top with a
    darker border inlay. Returns the walking-surface height pz."""
    pz = gz + 30.0
    # plinth top (pz-2) sits 2 cm under the paving bottom so no faces are coplanar
    f.box("terrace_plinth", "stonedark", cx, cy, foot, pz - 2.0, hw * 2.0, hd * 2.0)
    f.box("terrace_pave", "pave", cx, cy, pz - 2.0, pz, hw * 2.0 - 60.0, hd * 2.0 - 60.0)
    # border inlay strips sit ON the paving (bottom at pz, top 2 cm proud)
    f.box("terrace_border_n", "kerb", cx, cy + hd - 90.0, pz, pz + 2.0, hw * 2.0 - 120.0, 60.0)
    f.box("terrace_border_s", "kerb", cx, cy - hd + 90.0, pz, pz + 2.0, hw * 2.0 - 120.0, 60.0)
    f.box("terrace_border_w", "kerb", cx - hw + 90.0, cy, pz, pz + 2.0, 60.0, hd * 2.0 - 120.0)
    f.box("terrace_border_e", "kerb", cx + hw - 90.0, cy, pz, pz + 2.0, 60.0, hd * 2.0 - 120.0)
    bump("terrace")
    return pz


def build_wall_gate(f, cx, cy, pz, hw, hd, spa_name, rng):
    """Perimeter wall with coping, taller corner piers with lantern globes, and an open gate
    on the east side carrying the spa's lit name."""
    g = f.sub(cx, cy, 0.0, pz)
    wx, wy = hw - 100.0, hd - 100.0      # wall lines: lx +-2900, ly +-2100
    # north / south runs
    for sgn in (1.0, -1.0):
        g.box("wall", "stone", 0.0, sgn * wy, 0.0, 240.0, wx * 2.0, 40.0)
        g.box("wall_coping", "palestone", 0.0, sgn * wy, 240.0, 254.0, wx * 2.0, 56.0)
    # west run
    g.box("wall", "stone", -wx, 0.0, 0.0, 240.0, 40.0, wy * 2.0)
    g.box("wall_coping", "palestone", -wx, 0.0, 240.0, 254.0, 56.0, wy * 2.0)
    # east run in two leaves (gate gap ly -325..325, met by the gate posts at +-360)
    for (ly0, ly1) in ((-wy, -325.0), (325.0, wy)):
        mid, ln = (ly0 + ly1) / 2.0, ly1 - ly0
        g.box("wall", "stone", wx, mid, 0.0, 240.0, 40.0, ln)
        g.box("wall_coping", "palestone", wx, mid, 240.0, 254.0, 56.0, ln)
    # corner piers with caps and lantern globes
    for sx in (-wx, wx):
        for sy in (-wy, wy):
            g.box("pier", "stone", sx, sy, 0.0, 300.0, 80.0, 80.0)
            g.box("pier_cap", "palestone", sx, sy, 300.0, 318.0, 100.0, 100.0)
            g.ell("pier_globe", "bulb", sx, sy, 332.0, 13.0, 13.0, 15.0)
            g.box("pier_globe_cap", "black", sx, sy, 344.0, 356.0, 26.0, 26.0)
    bump("perimeter wall")
    # gate posts, lintel (its bottom beds on the post caps) and the spa name facing +x
    for sy in (-360.0, 360.0):
        g.box("gate_post", "stonedark", wx, sy, 0.0, 330.0, 70.0, 70.0)
        g.box("gate_post_cap", "palestone", wx, sy, 330.0, 346.0, 90.0, 90.0)
    g.box("gate_lintel", "darkmetal", wx, 0.0, 344.0, 374.0, 70.0, 900.0)
    for sy in (-200.0, 200.0):       # hanging lanterns under the lintel
        g.cyl("gate_drop", "black", wx, sy, 310.0, 344.0, 1.6)
        g.ell("gate_lantern", "lantern", wx, sy, 298.0, 12.0, 12.0, 15.0)
    size = min(22.0, 760.0 / max(1.0, len(spa_name) * 0.72))
    g.text("gate_name", spa_name, wx + 40.0, 0.0, 359.0, size, (255, 238, 205))
    g.light("gate_light", wx - 120.0, 0.0, 300.0, 120.0, 1200.0)
    # threshold slab across the gate gap and planters flanking it inside
    g.box("gate_threshold", "kerb", wx, 0.0, 0.0, 10.0, 120.0, 660.0)
    for sy in (-480.0, 480.0):
        g.box("gate_planter", "palestone", wx - 260.0, sy, 0.0, 46.0, 90.0, 90.0)
        g.box("gate_soil", "soil", wx - 260.0, sy, 46.0, 54.0, 74.0, 74.0)
        shrub(g, rng, wx - 260.0, sy, 54.0, 0.9)
    bump("gate")


# ------------------------------------------------------------------ glass spa pavilion
def glass_run(g, lx0, lx1, ly, door=None):
    """A glass wall run at fixed ly from lx0 to lx1: sill, glass bays between posts, header.
    door=(lo, hi): a glass door bay with rails and a handle instead of fixed glass there.
    Wide fixed bays get a centre post; the mid rail runs the whole length."""
    edges = [lx0, lx1]
    if door is not None:
        edges += [door[0], door[1]]
    edges = sorted(set(edges))
    posts = list(edges)
    for a, b in zip(edges, edges[1:]):
        is_door = door is not None and abs(a - door[0]) < 1.0 and abs(b - door[1]) < 1.0
        if not is_door and (b - a) > 320.0:
            posts.append((a + b) / 2.0)
    posts = sorted(set(posts))
    for px in posts:
        g.box("pav_post", "darkmetal", px, ly, 24.0, 320.0, 16.0, 16.0)
    g.box("pav_sill", "stonedark", (lx0 + lx1) / 2.0, ly, 24.0, 44.0, lx1 - lx0, 20.0)
    g.box("pav_header", "darkmetal", (lx0 + lx1) / 2.0, ly, 296.0, 320.0, lx1 - lx0, 20.0)
    for a, b in zip(posts, posts[1:]):
        mid, w = (a + b) / 2.0, (b - a) - 16.0
        if w < 20.0:
            continue
        if door is not None and abs(a - door[0]) < 1.0 and abs(b - door[1]) < 1.0:
            g.box("pav_door_glass", "glass", mid, ly, 48.0, 288.0, w, 4.0)
            g.box("pav_door_rail", "steel", mid, ly, 48.0, 58.0, w + 6.0, 10.0)
            g.box("pav_door_rail", "steel", mid, ly, 278.0, 288.0, w + 6.0, 10.0)
            hx = mid + w / 2.0 - 14.0
            g.cyl("pav_door_handle", "steel", hx, ly + 8.0, 130.0, 190.0, 2.5)
            for hz in (140.0, 180.0):     # mount stubs tying the handle back to the glass
                g.box("pav_handle_mount", "steel", hx, ly + 3.5, hz - 2.5, hz + 2.5, 6.0, 7.0)
        else:
            g.box("pav_glass", "glass", mid, ly, 44.0, 296.0, w, 4.0)
            # slim mullion bars splitting wide bays, butted to sill and header
            n = max(1, int(round(w / 150.0)))
            for i in range(1, n):
                mx = a + 8.0 + (w - 16.0) * i / float(n)
                g.box("pav_mullion", "steel", mx, ly, 44.0, 296.0, 8.0, 8.0)
    # mid rail across the whole run, proud of the glass faces
    g.box("pav_midrail", "steel", (lx0 + lx1) / 2.0, ly, 148.0, 156.0, lx1 - lx0, 10.0)
    bump("pavilion glass")


def build_pavilion(f, cx, cy, pz, pav_name, rng):
    """The glass spa pavilion west of centre: platform, posts, glass walls with a door on the
    south face, overhanging roof with fascia and lit name, tea counter, shelf, lounge, bench."""
    g = f.sub(cx + PAV_CX, cy + PAV_CY, 0.0, pz)
    hw, hd = PAV_W / 2.0, PAV_D / 2.0
    # platform and its entry step on the south side
    g.box("pav_platform", "palestone", 0.0, 0.0, 0.0, 24.0, PAV_W + 60.0, PAV_D + 60.0)
    g.box("pav_step", "kerb", -100.0, -hd - 70.0, 0.0, 12.0, 240.0, 80.0)
    # glass walls (runs at fixed ly / lx); door bay in the south run
    glass_run(g, -hw, hw, -hd, door=(-100.0, 100.0))
    glass_run(g, -hw, hw, hd)
    for sgn in (-1.0, 1.0):  # short runs: centre post only (corners come from the long runs)
        g.box("pav_post", "darkmetal", sgn * hw, 0.0, 24.0, 320.0, 16.0, 16.0)
        # NOTE: glass ends embed 8 cm into the long runs' sills (no corner slots); the sill,
        # header and mid rail span ly -390..390 so they butt the long sills' inner faces
        # instead of overlapping them (no coplanar tops).
        for (a, b) in ((-398.0, 0.0), (0.0, 398.0)):
            mid, w = (a + b) / 2.0, (b - a) - 16.0
            g.box("pav_glass", "glass", sgn * hw, mid, 44.0, 296.0, 4.0, w)
            n = max(1, int(round(w / 150.0)))
            for i in range(1, n):
                my = a + 8.0 + (w - 16.0) * i / float(n)
                g.box("pav_mullion", "steel", sgn * hw, my, 44.0, 296.0, 8.0, 8.0)
        g.box("pav_sill", "stonedark", sgn * hw, 0.0, 24.0, 44.0, 20.0, 780.0)
        g.box("pav_header", "darkmetal", sgn * hw, 0.0, 296.0, 320.0, 20.0, 780.0)
        g.box("pav_midrail", "steel", sgn * hw, 0.0, 148.0, 156.0, 10.0, 780.0)
    bump("pavilion walls")
    # roof: slab with overhang, dark fascia proud of the slab faces, glow strip under the edge
    g.box("pav_roof", "white", 0.0, 0.0, 320.0, 344.0, PAV_W + 280.0, PAV_D + 280.0)
    oh_w, oh_d = (PAV_W + 280.0) / 2.0, (PAV_D + 280.0) / 2.0
    for (lx0, lx1, ly0, ly1, sx, sy) in ((0.0, 0.0, oh_d, oh_d, (PAV_W + 280.0), 8.0),
                                        (0.0, 0.0, -oh_d, -oh_d, (PAV_W + 280.0), 8.0),
                                        (oh_w, oh_w, 0.0, 0.0, 8.0, (PAV_D + 280.0)),
                                        (-oh_w, -oh_w, 0.0, 0.0, 8.0, (PAV_D + 280.0))):
        g.box("pav_fascia", "black", (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0, 318.0, 350.0, sx, sy)
    g.box("pav_glow_n", "glow", 0.0, oh_d - 30.0, 316.0, 320.0, PAV_W + 120.0, 4.0)
    g.box("pav_glow_s", "glow", 0.0, -oh_d + 30.0, 316.0, 320.0, PAV_W + 120.0, 4.0)
    # lit fascia name on the east face (toward the garden), facing +x
    size = min(20.0, 560.0 / max(1.0, len(pav_name) * 0.72))
    g.text("pav_name", pav_name, oh_w + 8.0, 0.0, 334.0, size, (255, 238, 205))
    bump("pavilion roof")
    # tea counter along the north glass, stools in front
    g.box("counter_front", "black", -200.0, 180.0, 24.0, 108.0, 800.0, 50.0)
    g.box("counter_top", "palestone", -200.0, 180.0, 108.0, 116.0, 840.0, 90.0)
    g.box("counter_glow", "counterglow", -200.0, 154.5, 60.0, 68.0, 760.0, 3.0)
    for sx in (-450.0, -200.0, 50.0):
        g.cyl("stool_base", "black", sx, 60.0, 24.0, 30.0, 20.0)
        g.cyl("stool_stem", "steel", sx, 60.0, 30.0, 66.0, 3.0)
        g.cyl("stool_seat", "cushion_sage", sx, 60.0, 66.0, 78.0, 22.0)
    # back shelf with bottles on every board and a lit strip behind the top board
    g.box("shelf_unit", "darkmetal", -200.0, 268.0, 24.0, 220.0, 700.0, 30.0)
    for hz, nb in ((90.0, 12), (140.0, 9), (190.0, 7)):
        g.box("shelf_board", "darkmetal", -200.0, 268.0, hz, hz + 6.0, 700.0, 34.0)
        for i in range(nb):
            bx = -200.0 - (nb - 1) * 32.5 + i * 65.0
            g.cyl("shelf_bottle", "bottle", bx, 268.0, hz + 6.0,
                  hz + 28.0 + (i % 3) * 6.0, 5.0)
    g.box("shelf_glow", "shelfglow", -200.0, 252.0, 200.0, 208.0, 680.0, 3.0)
    # lounge corner: low table and floor cushions south-west inside
    g.box("tea_table_top", "tabletop", -350.0, -160.0, 56.0, 64.0, 200.0, 120.0)
    for (dx, dy) in ((-80.0, -40.0), (80.0, -40.0), (-80.0, 40.0), (80.0, 40.0)):
        g.box("tea_table_leg", "black", -350.0 + dx, -160.0 + dy, 24.0, 56.0, 8.0, 8.0)
    for (dx, dy, mk) in ((-190.0, 0.0, "cushion_navy"), (190.0, 0.0, "cushion_sage"),
                         (0.0, -130.0, "cushion_cream"), (0.0, 130.0, "cushion_navy")):
        g.box("floor_cushion", mk, -350.0 + dx, -160.0 + dy, 24.0, 42.0, 64.0, 64.0)
    # bench with folded towels along the south glass
    g.box("pav_bench_seat", "palestone", 300.0, -300.0, 60.0, 72.0, 320.0, 60.0)
    for dx in (-130.0, 130.0):
        g.box("pav_bench_leg", "stonedark", 300.0 + dx, -300.0, 24.0, 60.0, 24.0, 48.0)
    for k in range(3):
        g.box("pav_towel", "cushion_cream", 220.0, -300.0, 72.0 + k * 8.0, 79.0 + k * 8.0, 60.0, 44.0)
    # hanging lanterns from the roof
    for hx in (-350.0, -100.0, 150.0):
        g.cyl("hang_cord", "black", hx, -40.0, 250.0, 320.0, 1.5)
        g.ell("hang_lantern", "lantern", hx, -40.0, 236.0, 13.0, 13.0, 16.0)
    g.light("pav_light_a", -200.0, 0.0, 280.0, 140.0, 1400.0)
    g.light("pav_light_b", 300.0, -200.0, 260.0, 90.0, 1000.0)
    bump("pavilion interior")


# ------------------------------------------------------------------ rain wall and basin
def build_rain_wall(f, cx, cy, pz):
    """The rain wall east of centre: a dark finned wall with a spill lip, a falling sheet on
    its garden face dropping into a long basin with rims, coping, water and foam."""
    g = f.sub(cx + RAIN_LX, cy, 0.0, pz)
    # NOTE: g local ly 0 is the site centre line; the wall spans ly 200..1600 (toward +ly),
    # the garden and basin lie toward -lx. All ly centres below are absolute in this frame.
    # plinth and wall (wall plane at local lx 0)
    g.box("rain_plinth", "stonedark", -15.0, 900.0, 0.0, 40.0, 90.0, 1500.0)
    g.box("rain_wall", "stonedark", 0.0, 900.0, 40.0, 460.0, 60.0, 1400.0)
    for i in range(8):                    # vertical fins proud of the west (garden) face
        fy = 287.5 + i * 175.0
        g.box("rain_fin", "stone", -38.0, fy, 40.0, 460.0, 16.0, 20.0)
    g.box("rain_coping", "palestone", -25.0, 900.0, 460.0, 478.0, 150.0, 1420.0)
    # spill lip under the coping's west edge; the sheet hangs off it into the open water
    g.box("rain_lip", "stonedark", -118.0, 900.0, 448.0, 460.0, 40.0, 1280.0)
    g.box("rain_sheet", "water", -135.0, 900.0, 60.0, 452.0, 6.0, 1280.0)
    for hz in (140.0, 260.0, 380.0):      # foam lines breaking across the sheet
        g.box("rain_foamline", "foam", -141.0, 900.0, hz, hz + 5.0, 4.0, 1280.0)
    bump("rain wall")
    # basin west of the wall: rims, coping, dark floor, open water, foam where the sheet lands
    bx, bw, bd = -256.0, 300.0, 1500.0   # basin centre, width (lx -406..-106), depth (ly 150..1650)
    g.box("basin_rim_n", "stone", bx, 1638.0, 0.0, 60.0, bw, 24.0)
    g.box("basin_rim_s", "stone", bx, 162.0, 0.0, 60.0, bw, 24.0)
    g.box("basin_rim_w", "stone", -394.0, 900.0, 0.0, 60.0, 24.0, bd - 48.0)
    g.box("basin_rim_e", "stone", -118.0, 900.0, 0.0, 60.0, 24.0, bd - 48.0)
    g.box("basin_cope_n", "palestone", bx, 1642.0, 60.0, 72.0, bw + 32.0, 48.0)
    g.box("basin_cope_s", "palestone", bx, 158.0, 60.0, 72.0, bw + 32.0, 48.0)
    g.box("basin_cope_w", "palestone", -398.0, 900.0, 60.0, 72.0, 48.0, bd - 32.0)
    g.box("basin_floor", "stonedark", bx, 900.0, 8.0, 18.0, bw - 48.0, bd - 48.0)
    g.box("basin_water", "water", bx, 900.0, 30.0, 44.0, bw - 48.0, bd - 48.0)
    g.box("basin_foam", "foam", -170.0, 900.0, 44.0, 50.0, 60.0, 1240.0)
    for i in range(6):                    # glow discs in the basin water
        g.cyl("basin_light_disc", "glow", -316.0 + (i % 3) * 60.0, 500.0 + (i // 3) * 800.0,
              44.0, 47.0, 9.0)
    # lit plaque on the east face (toward the gate walk) + uplight strip west of the basin
    g.box("rain_plaque", "darkmetal", 33.0, 900.0, 120.0, 200.0, 6.0, 300.0)
    g.text("rain_name", "THE RAIN WALL", 39.0, 900.0, 160.0, 14.0, (255, 238, 205))
    g.box("rain_uplight", "glow", -450.0, 900.0, 0.0, 5.0, 40.0, 200.0)
    g.light("rain_light", -256.0, 900.0, 220.0, 120.0, 1300.0)
    bump("rain basin")


# ------------------------------------------------------------------ warm pools
def warm_pool(f, cx, cy, pz, tag):
    """One warm pool: stone rims and coping, dark floor, open water, LED strip, steps, steam."""
    g = f.sub(cx, cy, 0.0, pz)
    hw, hd = POOL_W / 2.0, POOL_D / 2.0
    g.box(f"{tag}_rim_n", "stone", 0.0, hd - 12.0, 0.0, 72.0, POOL_W, 24.0)
    g.box(f"{tag}_rim_s", "stone", 0.0, -hd + 12.0, 0.0, 72.0, POOL_W, 24.0)
    g.box(f"{tag}_rim_w", "stone", -hw + 12.0, 0.0, 0.0, 72.0, 24.0, POOL_D - 48.0)
    g.box(f"{tag}_rim_e", "stone", hw - 12.0, 0.0, 0.0, 72.0, 24.0, POOL_D - 48.0)
    g.box(f"{tag}_cope_n", "palestone", 0.0, hd - 8.0, 72.0, 84.0, POOL_W + 32.0, 48.0)
    g.box(f"{tag}_cope_s", "palestone", 0.0, -hd + 8.0, 72.0, 84.0, POOL_W + 32.0, 48.0)
    g.box(f"{tag}_cope_w", "palestone", -hw + 8.0, 0.0, 72.0, 84.0, 48.0, POOL_D - 32.0)
    g.box(f"{tag}_cope_e", "palestone", hw - 8.0, 0.0, 72.0, 84.0, 48.0, POOL_D - 32.0)
    g.box(f"{tag}_floor", "stonedark", 0.0, 0.0, 8.0, 18.0, POOL_W - 48.0, POOL_D - 48.0)
    g.box(f"{tag}_water", "water", 0.0, 0.0, 44.0, 56.0, POOL_W - 48.0, POOL_D - 48.0)
    # warm LED strips on the north/south inner faces, tops 2 cm proud of the water
    g.box(f"{tag}_led_n", "glow", 0.0, hd - 27.0, 54.0, 58.0, POOL_W - 60.0, 3.0)
    g.box(f"{tag}_led_s", "glow", 0.0, -hd + 27.0, 54.0, 58.0, POOL_W - 60.0, 3.0)
    # entry steps in the south-east corner, rising past the water surface
    g.box(f"{tag}_step_low", "palestone", hw - 120.0, -hd + 95.0, 18.0, 40.0, 130.0, 130.0)
    g.box(f"{tag}_step_high", "palestone", hw - 95.0, -hd + 70.0, 40.0, 62.0, 70.0, 70.0)
    # steam wisps over the water
    for dx, dy, rx in ((0.0, 0.0, 110.0), (-120.0, 90.0, 70.0), (130.0, -90.0, 65.0)):
        g.ell(f"{tag}_steam", "foam", dx, dy, 66.0, rx, rx * 0.7, 6.0)
    g.light(f"{tag}_light", 0.0, 0.0, 200.0, 100.0, 1100.0)
    bump("warm pools")


# ------------------------------------------------------------------ garden, paths, furniture
def build_garden(f, cx, cy, pz, rng):
    """Lawns, paved walks, planting beds, trees, boulders, benches, festoons and bollards."""
    g = f.sub(cx, cy, 0.0, pz)
    # lawn panels (thin grass slabs on the terrace; footprints avoid pavilion/rain/pools/paths)
    for (lx0, lx1, ly0, ly1) in ((-2800.0, -2150.0, 300.0, 1900.0),     # west-north lawn
                                 (850.0, 2800.0, 300.0, 1650.0),       # east-north lawn
                                 (-2800.0, 2800.0, 1700.0, 2000.0),     # north strip behind pavilion/rain
                                 (-2800.0, -150.0, -1900.0, -300.0),    # west-south lawn
                                 (700.0, 1300.0, -1900.0, -300.0),      # middle-south lawn
                                 (2100.0, 2800.0, -1900.0, -300.0)):    # east-south lawn
        g.box("lawn", "grass", (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0, 0.0, 6.0, lx1 - lx0, ly1 - ly0)
    bump("lawns")
    # central walk + spurs (paving on the terrace, kerb borders proud of it)
    for (lx0, lx1, ly0, ly1) in ((-2900.0, 2900.0, -110.0, 110.0),      # main walk gate to west wall
                                 (-1500.0, -1300.0, 110.0, 500.0),      # spur to the pavilion door
                                 (100.0, 300.0, -760.0, -110.0),        # spur to pool P1
                                 (620.0, 1380.0, -1050.0, -850.0)):     # deck walk between the pools
        mx, my = (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0
        g.box("walk", "pave", mx, my, 0.0, 8.0, lx1 - lx0, ly1 - ly0)
        if lx1 - lx0 >= ly1 - ly0:
            g.box("walk_edge_n", "kerb", mx, ly1 - 8.0, 0.0, 12.0, lx1 - lx0, 16.0)
            g.box("walk_edge_s", "kerb", mx, ly0 + 8.0, 0.0, 12.0, lx1 - lx0, 16.0)
        else:
            g.box("walk_edge_w", "kerb", lx0 + 8.0, my, 0.0, 12.0, 16.0, ly1 - ly0)
            g.box("walk_edge_e", "kerb", lx1 - 8.0, my, 0.0, 12.0, 16.0, ly1 - ly0)
    bump("walks")
    # planting beds: soil strips with shrubs, ferns and a bamboo screen
    for (lx0, lx1, ly0, ly1) in ((-2800.0, 2800.0, 1880.0, 2040.0),     # north bed
                                 (-2800.0, 2800.0, -2040.0, -1880.0),   # south bed
                                 (-2870.0, -2750.0, -1800.0, 1800.0)):  # west bed
        mx, my = (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0
        g.box("bed_soil", "soil", mx, my, 0.0, 36.0, lx1 - lx0, ly1 - ly0)
    x = -2600.0
    while x <= 2600.0:
        bamboo_clump(g, rng, x + rng.uniform(-30.0, 30.0), 1960.0, 36.0, s=0.9, n=5)
        x += 260.0
    for sx in (-2400.0, -1600.0, -800.0, 0.0, 800.0, 1600.0, 2400.0):
        shrub(g, rng, sx, -1960.0, 36.0, s=rng.uniform(0.8, 1.1))
        if abs(sx) > 300.0:
            shrub(g, rng, sx + 90.0, 1960.0, 36.0, s=rng.uniform(0.8, 1.1))
    for i in range(14):
        fern_clump(g, rng, -2810.0, -1600.0 + i * 245.0, 36.0, s=0.9)
    bump("beds")
    # trees, boulders, moss on the lawns
    niwaki(g, rng, -2450.0, 1450.0, 6.0, s=1.1)
    niwaki(g, rng, 2450.0, 1200.0, 6.0, s=0.95)
    maple(g, rng, -2450.0, -1500.0, 6.0, s=1.0)
    maple(g, rng, 2450.0, -1500.0, 6.0, s=1.15)
    for (bx, by, bs) in ((-1800.0, 1500.0, 55.0), (-2300.0, 600.0, 40.0), (1200.0, 1300.0, 48.0),
                         (2400.0, 600.0, 38.0), (-1200.0, -1500.0, 50.0), (1000.0, -1600.0, 42.0)):
        boulder(g, rng, bx, by, 6.0, bs)
        moss_mound(g, rng, bx + bs, by + bs * 0.6, 6.0, s=0.9)
    bump("garden planting")
    # stone lanterns at the garden corners and by the basin
    stone_lantern(g, rng, -2500.0, 1750.0, 6.0, s=1.0)
    stone_lantern(g, rng, 2500.0, -1700.0, 6.0, s=1.0)
    stone_lantern(g, rng, -500.0, 1750.0, 6.0, s=0.85)
    # stone benches: one facing the rain basin, one in the west lawn
    stone_bench(g, 60.0, 900.0, yaw=0.0)
    stone_bench(g, -2400.0, -600.0, yaw=0.0)
    # loungers south of the pools (feet east) with side tables
    for (lx, table_dx) in ((0.0, 130.0), (400.0, -130.0)):
        lounger(g, POOL1_CX - 300.0 + lx, -1520.0)
        side_table(g, POOL1_CX - 300.0 + lx + table_dx, -1520.0)
    for (lx, table_dx) in ((1400.0, 130.0), (1800.0, -130.0)):
        lounger(g, lx, -1520.0)
        side_table(g, lx + table_dx, -1520.0)
    # towel bench east of pool P2
    g.box("towel_bench_leg", "stonedark", 2320.0, -1090.0, 0.0, 42.0, 8.0, 8.0)
    g.box("towel_bench_leg", "stonedark", 2320.0, -810.0, 0.0, 42.0, 8.0, 8.0)
    g.box("towel_bench_seat", "palestone", 2320.0, -950.0, 42.0, 52.0, 52.0, 320.0)
    for dy in (-1050.0, -980.0, -910.0):
        g.rod("towel_roll", "cushion_cream", 2320.0, dy, 62.0, 64.0, 10.0, roll=90.0)
    bump("garden furniture")
    # festoon posts and spans over the walk
    festoon_post(g, -600.0, 300.0)
    festoon_post(g, 600.0, 300.0)
    festoon_post(g, 600.0, -300.0)
    festoon(g, (-600.0, 300.0, 330.0), (600.0, 300.0, 330.0))
    festoon(g, (600.0, 300.0, 330.0), (600.0, -300.0, 330.0))
    # bollards along the main walk
    for bx in range(-2400, 2401, 600):
        bollard(g, float(bx), 170.0)
        bollard(g, float(bx), -170.0)
    g.light("garden_light_w", -2400.0, 0.0, 220.0, 90.0, 1000.0)
    g.light("garden_light_e", 2400.0, 1500.0, 220.0, 90.0, 1000.0)
    bump("garden lights")


# ------------------------------------------------------------------ one spa on one block
def try_block(b, clear, block, district, spa_name, pav_name, rng):
    """Try the block's centre as a rain-garden spa site. Returns the centre or None."""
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
    if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 900.0,
                          what=f"rain garden spa {block} ({district})"):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        f = Frame(local, 0.0, 0.0, 0.0)
        pz = build_platform(f, cx, cy, gz, foot, hw, hd)
        pf = Frame(local, cx, cy, pz)   # site frame: terrace top, yaw 0
        build_wall_gate(pf, 0.0, 0.0, 0.0, hw, hd, spa_name, rng)
        build_pavilion(pf, 0.0, 0.0, 0.0, pav_name, rng)
        build_rain_wall(pf, 0.0, 0.0, 0.0)
        warm_pool(pf, POOL1_CX, POOL1_CY, 0.0, "pool1")
        warm_pool(pf, POOL2_CX, POOL2_CY, 0.0, "pool2")
        build_garden(pf, 0.0, 0.0, 0.0, rng)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"spa FAILED on {block} ({district}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 900.0)
    b.merge(local)
    log(f"built {spa_name} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, terrace {pz:.0f})")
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
        if len(built) >= MAX_SPAS:
            break
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        placed_here = False
        for block in sorted(blocks, key=OP.seed):
            rng = random.Random(OP.seed("prgsx-" + block))
            spa_name = SPA_NAMES[len(built) % len(SPA_NAMES)]
            pav_name = PAVILION_NAMES[len(built) % len(PAVILION_NAMES)]
            at = try_block(batch, clear, block, district, spa_name, pav_name, rng)
            if at is not None:
                built.append((district, block, at[0], at[1]))
                placed_here = True
                break
        if not placed_here:
            SKIPPED.append(f"{district} (nothing fitted)")
            log(f"{district}: no block had room for a spa")
        else:
            log(f"{district}: spa placed ({len(built)}/{MAX_SPAS})")

    batch.flush()
    log(f"spas built: {len(built)}/{MAX_SPAS} " +
        (", ".join(f"{SPA_NAMES[i % len(SPA_NAMES)]} ({d} {blk})"
                   for i, (d, blk, _, _) in enumerate(built)) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if len(built) < 1:
        log("ERROR: no spa built; job 877 asks for rain garden spas in ring 2 and ring 3 "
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
