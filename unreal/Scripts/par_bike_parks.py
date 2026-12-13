"""par_bike_parks: Pump-track bike parks on the outskirts (job 658 of the office swarm).

SWARM.md job row 658, word for word:
"| 658 | `par_bike_parks` | Pump-track bike parks on the outskirts: dirt rollers and berms,
a start ramp, a bike hut, benches and shade sails | `pbkpx_` |
`City/Paradise/BikeParks` |  | open |"

Governing text (SWARM.md, "Paradise layer 4 (650-669, Dec 13): add-only"): same rules
as 630-649: your own prefix and folder, `city_clear.Clearance` before every piece, stand
on `clear.ground(x, y)`, skip and log where that finds nothing, invented names, no people,
no real brands, no browns on furniture, never Ryan's tower, clear of every earlier job's
pieces. Every RULES.md pass holds. No final pass.

Ryan's utopia rule (top of SWARM.md): tons of places to hang out ... loaded with places to
enjoy the ambiance while talking to others. This is a virtual world.

What it builds (label prefix pbkpx_, folder City/Paradise/BikeParks; existing materials
and engine shapes only, no new assets, nothing hidden, nothing removed except its own
prefix):
- Up to two dirt pump-track parks on outer-edge ring 3 blocks, tried in EDGE_BLOCKS
  order (resort south edge first, then the campus/estates north edge, then fallbacks).
  Each park takes the first block whose centre fits a 68 x 56 m site (5 m+ inside the
  block line, so by construction off the avenues and cross streets, which run between
  blocks), traced dry land everywhere under it (spread at most 250 cm), clear of every
  existing building with `city_clear.Clearance`, and clear of the River Walk keep-out.
  A block with no land, water under it, or too much slope is logged and the next is
  tried.
- Per park, on a grass apron with a compacted-dirt work pad:
  - a main pump loop (rounded rectangle, ~30 m straights, dirt ribbon with a darker
    worn riding line and white edge dashes, roller sequences on both straights,
    stepped banked berm corners, one tabletop jump on the back straight);
  - a beginner loop (smaller oval, lower rollers, low stepped berms);
  - a stepped dirt start hill with a gate banner carrying the park's invented name,
  a smooth roll-in ramp down to the track and a side stair with parapets;
  - a bike hut ("SPOKE SHED" style invented name): open-front hut with a counter,
    tool board, pump, barrels, an A-frame rack with four BMX bikes, a repair stand
    with a fifth bike clamped in it;
  - a shade-sail plaza (butterfly sails on tall posts) with benches, a bin, planting
    and festoon lights; an entry court at the south gate with a lit pylon sign, an
    info board, benches and a bike wash; two floodlight poles, a perimeter fence with
    a south gate gap, palms, shrubs and flower dots.
- Repeated parts are instanced (one ISM actor per part); point lights cast no shadows
  and are capped (the rest of the glow is emissive). No people, no real brands.

Run in the live editor (PC session only):
    py "Scripts/par_bike_parks.py"
Log: par_bike_parks.txt next to this script. Safe to re-run: it destroys every pbkpx_
actor first (after every reused asset path has loaded, so a missing asset stops the
run before anything is destroyed) and then rebuilds on the same blocks.
Model: Muse Spark 1.3 (Contributor)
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

P = "pbkpx_"
FOLDER = "City/Paradise/BikeParks"

PD = "/Game/Bay/ParkDetail/"
BAY = "/Game/Bay/"
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
GD = "/Game/City/Grid/"
TR = "/Game/City/Traffic/"
# Existing materials only, first choice first. All paths verified in unreal/Content.
MATS = {
    "dirt": [LX + "M_Lifex_Soil"],
    "dirt_dark": [PLZ + "M_PLZ_Soil"],
    "grass": [PD + "MI_ParkX_Grass"],
    "soil": [LX + "M_Lifex_Soil"],
    "pave": [PD + "MI_ParkX_Pave"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "stone": [PLZ + "M_PLZ_Stone"],
    "stonewhite": [BAY + "MI_Bay_StoneWhite", PLZ + "M_PLZ_White"],
    "white": [PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "black": [LX + "M_Lifex_Black"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel"],
    "chrome": [TR + "M_Traf_Chrome"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass"],
    "bottle": [SF + "M_SF_Bottle"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "glow_warm": [SG + "M_SGN_GlowWarm"],
    "glow_white": [SG + "M_SGN_GlowWhite"],
    "paint": [GD + "MI_Grid_PaintWhite"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "fabric_sage": [LX + "M_Lifex_UmbSage"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "bloom": [PD + "M_ParkX_Bloom"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "bike_blue": [TR + "M_Traf_Paint_blue"],
    "bike_red": [TR + "M_Traf_Paint_red"],
    "bike_green": [TR + "M_Traf_Paint_green"],
    "bike_white": [TR + "M_Traf_Paint_argento"],
    "tyre": [TR + "M_Traf_Paint_black"],
    "hub": [TR + "M_Traf_Chrome", TR + "M_Traf_Paint_argento"],
}
MESHES = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

PARK_NAMES = ["Berm Garden", "The Dirt Lab", "Roller Yard", "Pump House Park",
              "The Berm Shed", "Dirt Church", "Roll & Flow", "The Pump Yard"]
HUT_NAMES = ["Spoke Shed", "The Pump Room", "Berm Supply", "Chain & Dirt",
             "The Repair Den", "Tube & Tire"]
EDGE_BLOCKS = ["F-S10", "G-S10", "H-S10", "I-S10", "E-S10",
               "G-N9", "F-N9", "H-N9", "I-N9", "E-N9",
               "J-S10", "K-S10", "J-N9", "K-N9"]

SITE_W, SITE_D = 6800.0, 5600.0   # one park's site, 68 x 56 m
FLAT_TOL = 250.0                   # max traced ground spread under a site (cm)
WATER_TOL = 5.0
MAX_PARKS = 2
MAX_LIGHTS = 12

# Track geometry (local coords, site centre 0, 0): main loop west, beginner loop east.
ML_CX, ML_CY = -600.0, 600.0      # main loop centre
ML_SL, ML_R, ML_W = 3000.0, 800.0, 320.0
BG_CX, BG_CY = 1900.0, -1500.0    # beginner loop centre
BG_SL, BG_R, BG_W = 1200.0, 550.0, 240.0
TRACK_TOP = 12.0                   # dirt ribbon top above the pad top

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
                    mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                except Exception as e:  # noqa: BLE001
                    log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glow", "bulb", "glass", "paint", "bloom", "flower", "fabric")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue."""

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

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, 0.0, 0.0, r / 50.0, ry / 50.0, length / 100.0))

    def wheel(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=90.0):
        """A cylinder with an arbitrary orientation: roll 90 lays its axis along local
        y (bike wheels), pitch 90 along local x."""
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, r / 50.0,
                                        length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, key, x, y, z, yaw, scale):
        self._put(label, MESHES[key], None,
                  xform(x, y, z, yaw, 0.0, 0.0, scale, scale, scale))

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
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, ry)

    def wheel(self, label, mk, lx, ly, zc, length, r, pitch=0.0, roll=90.0):
        x, y = self.world(lx, ly)
        self.b.wheel(label, mk, x, y, self.oz + zc, length, r, self.yaw, pitch, roll)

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


# ------------------------------------------------------------------ small parts
def bollard(f, lx, ly, z0):
    """A slim black path bollard with a brass band and a warm glowing head under a cap."""
    f.box("boll_base", "black", lx, ly, z0 - 1.0, z0 + 2.0, 18.0, 18.0)
    f.cyl("boll_pole", "black", lx, ly, z0, z0 + 66.0, 5.5)
    f.cyl("boll_band", "brass", lx, ly, z0 + 62.0, z0 + 68.0, 6.5)
    f.cyl("boll_glass", "bulb_warm", lx, ly, z0 + 67.5, z0 + 84.0, 5.0)
    f.cyl("boll_cap", "black", lx, ly, z0 + 83.5, z0 + 90.0, 7.0)
    bump("bollard lights")


def palm_at(f, rng, lx, ly, z0, scale=None):
    """A palm in a low round stone planter ring, with a shrub at its foot."""
    s = scale or rng.uniform(0.95, 1.35)
    f.cyl("palm_ring", "planter", lx, ly, z0, z0 + 16.0, 78.0)
    f.cyl("palm_soil", "soil", lx, ly, z0 + 16.0, z0 + 20.0, 66.0)
    f.mesh("palm", "palm", lx, ly, z0 + 18.0, rng.uniform(0.0, 360.0), s)
    f.mesh("shrub", "shrub", lx + 105.0, ly + 40.0, z0, rng.uniform(0.0, 360.0),
           rng.uniform(0.55, 0.75))
    bump("palms")


def shrub_at(f, rng, lx, ly, z0, scale=0.8):
    f.mesh("shrub", "shrub", lx, ly, z0, rng.uniform(0.0, 360.0), scale * rng.uniform(0.9, 1.15))
    bump("shrubs")


def flower_dot(f, rng, lx, ly, z0):
    mk = rng.choice(("bloom", "flower_white", "flower_red", "flower_gold"))
    f.ell("flower", mk, lx, ly, z0 + 7.0, 9.0, 9.0, 7.0)
    bump("flower dots")


def bench(f, lx, ly, z0, yaw=0.0):
    """A stone bench: pale slats on steel end frames, backrest on the -ly side."""
    bf = f.sub(lx, ly, yaw, z0)
    for sy in (-24.0, 0.0, 24.0):
        bf.box("bench_seat", "concrete", 0.0, sy, 44.0, 49.0, 200.0, 18.0)
    for z0b, z1b in ((68.0, 76.0), (92.0, 100.0)):
        bf.box("bench_back", "concrete", 0.0, -36.0, z0b, z1b, 200.0, 6.0)
    for sx in (-88.0, 88.0):
        bf.box("bench_leg", "darkmetal", sx, 0.0, -2.0, 44.0, 8.0, 62.0)
        bf.box("bench_backpost", "darkmetal", sx, -36.0, 44.0, 100.0, 6.0, 6.0)
    bump("benches")


def waste_bin(f, lx, ly, z0):
    """A dark-metal litter bin with a lid."""
    f.cyl("bin_body", "darkmetal", lx, ly, z0, z0 + 84.0, 26.0)
    f.cyl("bin_lid", "black", lx, ly, z0 + 84.0, z0 + 96.0, 30.0)
    f.cyl("bin_rim", "steel", lx, ly, z0 + 80.0, z0 + 86.0, 27.5)
    bump("bins")


def festoon(b, x0, y0, z0, x1, y1, z1, sag=70.0, step=260.0):
    """A sagging wire with warm bulbs between two points (above head height)."""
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
    for i, pt in enumerate(pts[1:-1]):
        b.cyl("fest_holder", "black", pt[0], pt[1], pt[2] - 0.25, 3.5, 1.2)
        b.ell("fest_bulb", "bulb_warm" if i % 3 else "bulb_amber", pt[0], pt[1], pt[2] - 7.0,
              3.6, 3.6, 5.0)
    bump("festoon spans")


def pylon(f, lx, ly, z0, park_name, yaw=0.0):
    """A lit pylon sign: two posts and a glow-faced board. yaw faces it at the street."""
    sf = f.sub(lx, ly, yaw, z0)
    for sy in (-110.0, 110.0):
        sf.box("py_post", "black", 0.0, sy, -220.0, 209.0, 8.0, 8.0)
    sf.box("py_board", "black", 0.0, 0.0, 208.0, 262.0, 8.0, 250.0)
    sf.box("py_face", "glow_warm", 4.5, 0.0, 214.0, 256.0, 1.0, 238.0)
    sf.text("py_name", park_name, 6.5, 0.0, 235.0, 16.0, (60, 38, 14), yaw=0.0)
    bump("pylon signs")


# ------------------------------------------------------------------ track ribbons
def straight_dirt(f, x0, x1, y, w):
    """One straight dirt ribbon: a soil slab, a darker worn riding line on top, white
    edge dashes. Tops stepped (slab 12, line 14, dashes 15.2) so nothing flickers."""
    f.box("trk_slab", "dirt", (x0 + x1) / 2.0, y, -2.0, TRACK_TOP, abs(x1 - x0), w)
    f.box("trk_line", "dirt_dark", (x0 + x1) / 2.0, y, TRACK_TOP, TRACK_TOP + 2.0,
          abs(x1 - x0), 120.0)
    n = max(1, int(math.ceil(abs(x1 - x0) / 500.0)))
    seg = abs(x1 - x0) / n
    for k in range(n):
        mx = x0 + (x1 - x0) * (k + 0.5) / n
        for s in (-1.0, 1.0):
            f.box("trk_dash", "paint", mx, y + s * (w / 2.0 - 30.0), TRACK_TOP + 2.0,
                  TRACK_TOP + 3.2, seg - 60.0, 10.0)
    bump("track straights", 1)


def rollers(f, x0, x1, y, w, h, pitch_len, skip=()):
    """A roller sequence along a straight: sine-profile humps, each sliced into solid
    dirt boxes (no floating, no flicker: each slice stands on the pad). The crest slice
    gets a darker cap, like packed dirt at the crown. skip is a list of (sx0, sx1)
    exclusion zones (e.g. where the tabletop sits)."""
    n = max(1, int((x1 - x0) // pitch_len))
    m = 9
    kept = 0
    for i in range(n):
        rx0 = x0 + (x1 - x0 - n * pitch_len) / 2.0 + i * pitch_len
        if any(rx0 < sx1 and rx0 + pitch_len > sx0 for (sx0, sx1) in skip):
            continue
        kept += 1
        for j in range(m):
            hj = h * math.sin(math.pi * (j + 0.5) / m)
            if hj < 4.0:
                continue
            cx = rx0 + pitch_len * (j + 0.5) / m
            # solid from the pad up through the track slab: the hump is one dirt mass
            f.box("roll_body", "dirt", cx, y, -2.0, TRACK_TOP + hj, pitch_len / m + 2.0, w)
            if j == m // 2:
                f.box("roll_crown", "dirt_dark", cx, y, TRACK_TOP + hj, TRACK_TOP + hj + 3.0,
                      pitch_len / m + 2.0, w - 20.0)
    bump("rollers", kept)


def berm(f, cx, cy, r, w, a0, a1, rings, rise):
    """A banked dirt corner: concentric solid step rings rising toward the outside
    (the proven stepped-banking read, no rolled pieces), an outer skirt wall and a
    pale gravel edge ring. Angles in degrees, same convention as arc pieces."""
    n = max(2, int(math.ceil(abs(a1 - a0) / 12.0)))
    tw = (w + 60.0) / rings
    for k in range(rings):
        rk = r - w / 2.0 - 30.0 + tw * (k + 0.5)
        top = TRACK_TOP + k * rise
        seg_len = 2.0 * rk * math.tan(math.radians(abs(a1 - a0) / n / 2.0))
        for i in range(n):
            a = math.radians(a0 + (a1 - a0) * (i + 0.5) / n)
            px, py = f.world(cx + rk * math.cos(a), cy + rk * math.sin(a))
            yaw = math.degrees(a) + 90.0
            f.b.box("berm_ring", "dirt", px, py, f.oz + (-2.0 + top) / 2.0,
                    seg_len * 1.18, tw + 30.0, top + 2.0, f.yaw + yaw)
    # outer skirt wall and gravel edge: the berm's high side never hangs in air
    ro = r + w / 2.0 + 40.0
    n2 = max(4, int(math.ceil(abs(a1 - a0) / 9.0)))
    for i in range(n2):
        a = math.radians(a0 + (a1 - a0) * (i + 0.5) / n2)
        px, py = f.world(cx + ro * math.cos(a), cy + ro * math.sin(a))
        yaw = math.degrees(a) + 90.0
        seg = 2.0 * ro * math.tan(math.radians(abs(a1 - a0) / n2 / 2.0)) * 1.15
        f.b.box("berm_skirt", "dirt_dark", px, py, f.oz + (-2.0 + TRACK_TOP + rings * rise) / 2.0,
                seg + 4.0, 24.0, TRACK_TOP + rings * rise + 2.0, f.yaw + yaw)
        gx, gy = f.world(cx + (ro + 130.0) * math.cos(a), cy + (ro + 130.0) * math.sin(a))
        f.b.box("berm_gravel", "stone", gx, gy, f.oz + 3.0, seg + 4.0, 180.0, 8.0,
                f.yaw + yaw)
    bump("berms", 1)


def tabletop(f, cx, y, w, length=700.0, h=90.0):
    """A tabletop jump: smooth pitched dirt slabs up and down, a flat top, and solid
    stepped dirt fill under each ramp so no slab floats (positive pitch lowers the
    slab's +x edge, so the approach takes negative pitch)."""
    run, land = 190.0, 230.0
    x0, x1 = cx - length / 2.0, cx + length / 2.0
    # approach slab: pad level at x0, table height where it meets the flat top
    alen = math.hypot(run + 40.0, h) + 20.0
    apitch = -math.degrees(math.atan2(h, run + 40.0))
    f.box("tbl_up", "dirt", x0 + (run + 40.0) / 2.0 - 10.0, y, -4.0, h + 4.0, alen, w,
          pitch=apitch)
    # landing slab: table height where it leaves the flat top, pad level past it
    llen = math.hypot(land + 150.0, h + 6.0) + 20.0
    lpitch = math.degrees(math.atan2(h + 6.0, land + 150.0))
    f.box("tbl_down", "dirt", x1 + 50.0, y, -4.0, h + 2.0, llen, w,
          pitch=lpitch)
    f.box("tbl_top", "dirt", cx, y, -2.0, h, length - 2 * run + 120.0, w)
    f.box("tbl_crown", "dirt_dark", cx, y, h, h + 3.0, length - 2 * run + 120.0, w - 20.0)
    # stepped fill under each ramp: solid boxes whose tops stay under the slab
    for (rx0, rx1, top0, top1) in ((x0 - 10.0, x0 + run + 30.0, 0.0, h),
                                  (x1 - 30.0, x1 + land + 30.0, h, 0.0)):
        nfill = 5
        for i in range(nfill):
            fx0 = rx0 + (rx1 - rx0) * i / nfill
            fx1 = rx0 + (rx1 - rx0) * (i + 1) / nfill
            ftop = min(top0 + (top1 - top0) * i / nfill,
                       top0 + (top1 - top0) * (i + 1) / nfill) - 10.0
            if ftop - (-2.0) < 0.5:
                continue
            f.box("tbl_fill", "dirt", (fx0 + fx1) / 2.0, y, -2.0, ftop, fx1 - fx0 + 2.0, w)
    bump("tabletops", 1)


def loop_ribbon(f, cx, cy, sl, r, w, h_roller, roller_pitch, rings, rise, skip=()):
    """A full pump loop: two dirt straights with rollers, two banked berm caps.
    skip is a list of (sx0, sx1) exclusion zones on the cy - r straight (e.g. where
    the tabletop sits); rollers keep clear of it."""
    hx = sl / 2.0
    straight_dirt(f, cx - hx, cx + hx, cy + r, w)
    straight_dirt(f, cx - hx, cx + hx, cy - r, w)
    rollers(f, cx - hx + 150.0, cx + hx - 150.0, cy + r, w - 40.0, h_roller, roller_pitch)
    rollers(f, cx - hx + 150.0, cx + hx - 150.0, cy - r, w - 40.0, h_roller, roller_pitch,
            skip=skip)
    berm(f, cx + hx, cy, r, w, -90.0, 90.0, rings, rise)
    berm(f, cx - hx, cy, r, w, 90.0, 270.0, rings, rise)
    bump("loops", 1)


# ------------------------------------------------------------------ start hill, hut, plaza
def start_hill(f, hx, hy, park_name):
    """A stepped dirt start mound south of the main loop: four shrinking tiers, a
    platform with a start gate (posts + lit banner with the park name), a smooth
    roll-in ramp down the north face toward the track, and a side stair with
    stepped parapets."""
    tiers = [(700.0, 40.0), (560.0, 80.0), (440.0, 120.0), (360.0, 150.0)]
    prev = 0.0
    for size, top in tiers:
        f.box("hill_tier", "dirt", hx, hy, prev - 2.0 if prev else -2.0, top, size, size)
        prev = top
    f.box("hill_crown", "dirt_dark", hx, hy, 150.0, 153.0, 360.0, 360.0)
    # roll-in ramp on the north face: a smooth pitched dirt slab from the platform
    # edge down to the pad (riders drop in toward the main straight), with fill under
    rf = f.sub(hx, hy - 440.0, 90.0, 0.0)
    rf.box("hill_rollin", "dirt", 0.0, 0.0, -4.0, 154.0, 560.0, 300.0, pitch=-16.1)
    for i in range(5):
        fx0 = -260.0 + 520.0 * i / 5
        fx1 = -260.0 + 520.0 * (i + 1) / 5
        ftop = 75.0 + 0.289 * fx0 - 12.0
        if ftop < 2.0:
            continue
        rf.box("hill_rollfill", "dirt", (fx0 + fx1) / 2.0, 0.0, -2.0, ftop,
               fx1 - fx0 + 2.0, 300.0)
    for sx in (-140.0, 140.0):
        f.box("gate_post", "darkmetal", hx + sx, hy - 120.0, 150.0, 470.0, 18.0, 18.0)
        f.box("gate_foot", "concrete", hx + sx, hy - 120.0, 148.0, 180.0, 70.0, 70.0)
    f.box("gate_board", "black", hx, hy - 120.0, 380.0, 460.0, 340.0, 12.0)
    f.box("gate_face", "glow_warm", hx, hy - 113.0, 388.0, 452.0, 1.0, 320.0)
    f.text("gate_name", park_name, hx, hy - 111.0, 420.0, 24.0, (66, 40, 14), yaw=90.0)
    # side stair up the east face: five solid steps with stepped concrete parapets
    for i in range(5):
        top = 150.0 * (i + 1) / 5
        yc = hy + 175.0 - (i + 0.5) * 70.0
        f.box("hill_stair", "concrete", hx + 230.0, yc, -2.0, top, 110.0, 70.0)
        for sx in (162.0, 298.0):
            f.box("hill_cheek", "concrete", hx + sx, yc, -2.0, top + 55.0, 16.0, 70.0)
    bump("start hills", 1)


def bmx(f, lx, ly, z0, yaw, paint):
    """A parked BMX facing local +x: 20-inch wheels, a low frame, fork, wide bars,
    a seat and a chainring. No rider."""
    bf = f.sub(lx, ly, yaw, z0)
    for wx in (-50.0, 50.0):
        bf.wheel("bmx_tyre", "tyre", wx, 0.0, 25.0, 7.0, 25.0)
        bf.wheel("bmx_rim", "steel", wx, 0.0, 25.0, 7.6, 14.0)
        bf.wheel("bmx_hub", "hub", wx, 0.0, 25.0, 9.0, 4.0)
    # top tube, down tube, seat stays: sloped boxes (pitch about local y;
    # negative pitch raises the box's +x edge)
    bf.box("bmx_toptube", paint, 5.0, 0.0, 60.0, 66.0, 76.0, 5.0, pitch=4.0)
    bf.box("bmx_downtube", paint, 8.0, 0.0, 38.0, 50.0, 100.0, 5.0, pitch=-22.0)
    for s in (-1.0, 1.0):
        bf.box("bmx_stay", paint, -38.0, s * 4.0, 38.0, 46.0, 40.0, 3.0, pitch=-32.0)
    bf.box("bmx_fork", "darkmetal", 50.0, 0.0, 30.0, 58.0, 36.0, 4.0, pitch=65.0)
    bf.box("bmx_stem", "darkmetal", 46.0, 0.0, 62.0, 74.0, 14.0, 4.0)
    bf.wheel("bmx_bar", "darkmetal", 46.0, 0.0, 76.0, 56.0, 2.4)
    bf.wheel("bmx_grip", "tyre", 46.0, 24.0, 76.0, 10.0, 3.2)
    bf.wheel("bmx_grip", "tyre", 46.0, -24.0, 76.0, 10.0, 3.2)
    bf.box("bmx_post", "darkmetal", -30.0, 0.0, 60.0, 78.0, 4.0, 4.0)
    bf.box("bmx_seat", "tyre", -32.0, 0.0, 78.0, 84.0, 26.0, 9.0)
    bf.wheel("bmx_ring", "steel", -38.0, 5.0, 28.0, 2.0, 11.0)
    bump("bikes", 1)


def bike_hut(f, hx, hy, yaw, hut_name, rng):
    """An open-front bike hut: slab, white back and side walls, a dark roof with a lit
    fascia name, a counter with a tool board, pump and barrels, an A-frame rack with
    four BMXs and a repair stand holding a fifth."""
    hf = f.sub(hx, hy, yaw, 0.0)
    hf.box("hut_slab", "concrete", 0.0, 0.0, -2.0, 12.0, 900.0, 700.0)
    hf.box("hut_back", "white", 0.0, 320.0, 12.0, 272.0, 900.0, 40.0)
    for sx in (-430.0, 430.0):
        hf.box("hut_side", "white", sx, 0.0, 12.0, 272.0, 40.0, 640.0)
    hf.box("hut_roof", "darkmetal", 0.0, -20.0, 272.0, 290.0, 980.0, 780.0)
    hf.box("hut_fascia", "black", 0.0, -405.0, 232.0, 290.0, 980.0, 10.0)
    hf.box("hut_face", "glow_warm", 0.0, -410.5, 240.0, 282.0, 1.0, 700.0)
    hf.text("hut_name", hut_name, 0.0, -412.0, 261.0, 26.0, (66, 40, 14), yaw=270.0)
    # counter, tool board with tool silhouettes, pump, barrels
    hf.box("hut_counter", "concrete", -200.0, 180.0, 12.0, 102.0, 420.0, 60.0)
    hf.box("hut_countertop", "steel", -200.0, 180.0, 102.0, 108.0, 440.0, 76.0)
    hf.box("hut_peg", "darkmetal", -200.0, 296.0, 130.0, 230.0, 300.0, 4.0)
    for i, (tw, th) in enumerate(((8.0, 40.0), (6.0, 56.0), (10.0, 34.0), (6.0, 48.0), (8.0, 38.0))):
        hf.box("hut_tool", "steel", -300.0 + i * 52.0, 292.0, 140.0, 140.0 + th, tw, 3.0)
    hf.cyl("hut_pump", "steel", 120.0, 240.0, 12.0, 110.0, 3.5)
    hf.box("hut_pumpbase", "black", 120.0, 240.0, 12.0, 20.0, 30.0, 16.0)
    for bx in (240.0, 320.0):
        hf.cyl("hut_barrel", "bike_blue", bx, 260.0, 12.0, 100.0, 30.0)
        hf.cyl("hut_barrel_lid", "black", bx, 260.0, 100.0, 106.0, 32.0)
    # A-frame rack with four rental BMXs facing the plaza: posts and a top bar per
    # bike, one long wheel trough under the shared wheel line
    paints = ["bike_blue", "bike_red", "bike_green", "bike_white"]
    for k in range(4):
        ly = -225.0 + k * 150.0
        hf.box("rack_post", "darkmetal", 250.0, ly - 16.0, 12.0, 94.0, 5.0, 5.0)
        hf.box("rack_post", "darkmetal", 250.0, ly + 16.0, 12.0, 94.0, 5.0, 5.0)
        hf.box("rack_top", "darkmetal", 250.0, ly, 92.0, 97.0, 5.0, 37.0)
        bmx(hf, 250.0, ly, 20.0, 270.0, paints[k % len(paints)])
    hf.box("rack_trough", "steel", 250.0, 0.0, 12.0, 22.0, 14.0, 560.0)
    # repair stand with a clamped bike (wheels clear of the slab, as in a real stand)
    hf.box("fix_post", "darkmetal", -320.0, -180.0, 12.0, 150.0, 10.0, 10.0)
    hf.box("fix_arm", "steel", -320.0, -140.0, 138.0, 146.0, 10.0, 90.0)
    bmx(hf, -320.0, -60.0, 108.0, 90.0, "bike_red")
    hf.light("hut_light", 0.0, -100.0, 250.0, 60.0, 1100.0)
    bump("bike huts", 1)


def shade_sail(f, cx, cy, yaw, mk, rng):
    """A butterfly shade sail: four tall posts, two sloped fabric panels meeting at a
    raised centre ridge (heights staggered so the panels never flicker)."""
    sf = f.sub(cx, cy, yaw, 0.0)
    corners = [(-320.0, -260.0), (320.0, -260.0), (-320.0, 260.0), (320.0, 260.0)]
    for i, (px, py) in enumerate(corners):
        sf.box("sail_post", "darkmetal", px, py, -2.0, 340.0, 14.0, 14.0)
        sf.box("sail_foot", "concrete", px, py, -2.0, 28.0, 60.0, 60.0)
        sf.ell("sail_cap", "brass", px, py, 344.0, 6.0, 6.0, 8.0)
    # west panel falls to the west, east panel to the east, ridge 40 cm above the eaves
    # (pitch about the frame's y axis: negative pitch raises the panel's +x edge)
    sf.boxc("sail_panel_w", mk, -162.0, 0.0, 318.0, 330.0, 540.0, 2.5, pitch=-9.0)
    sf.boxc("sail_panel_e", mk, 162.0, 0.0, 319.0, 330.0, 540.0, 2.5, pitch=9.0)
    bump("shade sails", 1)


def info_board(f, lx, ly, z0, yaw, lines):
    """A trailhead info board: two posts, a roofed panel, map paint and text lines."""
    bf = f.sub(lx, ly, yaw, z0)
    for side in (-90.0, 90.0):
        bf.box("info_post", "darkmetal", 0.0, side, 0.0, 220.0, 10.0, 10.0)
    bf.box("info_panel", "white", 0.0, 0.0, 90.0, 210.0, 8.0, 200.0)
    bf.box("info_loop", "bike_green", 2.5, -40.0, 130.0, 170.0, 6.0, 90.0)
    bf.box("info_loop_b", "bike_blue", 2.5, 55.0, 130.0, 170.0, 6.0, 50.0)
    bf.box("info_roof", "darkmetal", 0.0, 0.0, 210.0, 222.0, 30.0, 230.0)
    for i, (txt, z, size, col) in enumerate(lines):
        bf.text(f"info_line{i}", txt, 8.5, 0.0, z, size, col, yaw=0.0)
    bump("info boards", 1)


def bike_wash(f, lx, ly, z0, yaw):
    """A bike wash: a concrete pad, a hooped stand, a water barrel and a bucket."""
    wf = f.sub(lx, ly, yaw, z0)
    wf.box("wash_pad", "concrete", 0.0, 0.0, -2.0, 6.0, 320.0, 240.0)
    wf.box("wash_hoop", "steel", 0.0, 0.0, 6.0, 120.0, 8.0, 8.0)
    wf.box("wash_hoop_b", "steel", 0.0, 0.0, 112.0, 120.0, 8.0, 120.0)
    wf.cyl("wash_barrel", "bike_blue", 120.0, 60.0, 6.0, 94.0, 30.0)
    wf.cyl("wash_bucket", "black", -120.0, 60.0, 6.0, 34.0, 16.0)
    bump("bike washes", 1)


# ------------------------------------------------------------------ site furniture
def build_fence(f, rng):
    """Perimeter fence posts and rails, inset from the site edge, with a south gate gap."""
    hw, hd = SITE_W / 2.0 - 150.0, SITE_D / 2.0 - 150.0
    xs = [hw * -1.0 + k * 400.0 for k in range(int(2 * hw / 400.0) + 1)]
    ys = [hd * -1.0 + k * 400.0 for k in range(int(2 * hd / 400.0) + 1)]
    for x in xs:
        if abs(x) >= 480.0:
            f.box("fence_post_s", "darkmetal", x, -hd, 0.0, 150.0, 10.0, 10.0)
        f.box("fence_post_n", "darkmetal", x, hd, 0.0, 150.0, 10.0, 10.0)
    for y in ys:
        f.box("fence_post_w", "darkmetal", -hw, y, 0.0, 150.0, 10.0, 10.0)
        f.box("fence_post_e", "darkmetal", hw, y, 0.0, 150.0, 10.0, 10.0)
    for zc in (60.0, 130.0):
        f.box("fence_rail_n", "steel", 0.0, hd, zc - 3.0, zc + 3.0, 2 * hw, 4.0)
        f.box("fence_rail_w", "steel", -hw, 0.0, zc - 3.0, zc + 3.0, 4.0, 2 * hd)
        f.box("fence_rail_e", "steel", hw, 0.0, zc - 3.0, zc + 3.0, 4.0, 2 * hd)
        f.box("fence_rail_sw", "steel", (-hw - 480.0) / 2.0, -hd, zc - 3.0, zc + 3.0,
              hw - 480.0, 4.0)
        f.box("fence_rail_se", "steel", (hw + 480.0) / 2.0, -hd, zc - 3.0, zc + 3.0,
              hw - 480.0, 4.0)
    for (qx, qy) in ((-hw, -hd), (hw, -hd), (-hw, hd), (hw, hd)):
        f.box("fence_corner", "darkmetal", qx, qy, 0.0, 150.0, 14.0, 14.0)
    bump("fence runs", 1)


def build_gate(f, rng, park_name):
    """South gate: pylons with the lit name, an entry court with an info board, a
    bike wash, benches, a bin and festoon lights."""
    f.box("path_gate", "pave", 0.0, -2500.0, -2.0, 6.0, 700.0, 500.0)
    for s in (-1.0, 1.0):
        f.box("gate_pylon", "stone", s * 420.0, -2620.0, 0.0, 260.0, 60.0, 60.0)
        f.box("gate_cap", "black", s * 420.0, -2620.0, 260.0, 276.0, 76.0, 76.0)
        f.cyl("gate_lamp", "bulb_warm", s * 420.0, -2620.0, 276.0, 300.0, 12.0)
    f.box("gate_beam", "darkmetal", 0.0, -2620.0, 300.0, 330.0, 900.0, 24.0)
    f.box("gate_sign", "black", 0.0, -2620.0, 330.0, 400.0, 760.0, 10.0)
    f.text("gate_name", park_name, 0.0, -2628.0, 365.0, 30.0, (255, 214, 140), yaw=270.0)
    f.light("gate_light", 0.0, -2620.0, 360.0, 35.0, 800.0, (255, 214, 140))
    info_board(f, -700.0, -2400.0, 0.0, 270.0,
               [("PUMP TRACK", 190.0, 30.0, (40, 60, 44)), ("EASY LOOP >", 110.0, 20.0, (60, 90, 62))])
    pylon(f, 900.0, -2400.0, 0.0, park_name, 270.0)
    bike_wash(f, 700.0, -2400.0, 0.0, 0.0)
    bench(f, -350.0, -2250.0, 6.0, yaw=270.0)
    bench(f, 350.0, -2250.0, 6.0, yaw=270.0)
    waste_bin(f, 0.0, -2250.0, 6.0)
    bollard(f, -250.0, -2350.0, 6.0)
    bollard(f, 250.0, -2350.0, 6.0)
    bollard(f, -250.0, -2600.0, 6.0)
    bollard(f, 250.0, -2600.0, 6.0)
    for px in (-150.0, 150.0):
        f.cyl("fest_post", "black", px, -2250.0, 6.0, 466.0, 3.5)
        f.cyl("fest_cap", "brass", px, -2250.0, 462.0, 468.0, 5.0)
        f.ell("fest_finial", "brass", px, -2250.0, 474.0, 4.0, 4.0, 6.0)
    bump("festoon posts", 2)
    festoon(f.b, f.ox - 150.0, f.oy - 2250.0, f.oz + 466.0,
            f.ox + 150.0, f.oy - 2250.0, f.oz + 466.0)
    bump("gates", 1)


def build_floodlights(f, rng):
    """Two floodlight poles on opposite corners: dark poles, head bars, emissive panels."""
    for (px, py) in ((-2800.0, 2200.0), (2950.0, -2350.0)):
        f.box("flood_foot", "concrete", px, py, 0.0, TRACK_TOP + 40.0, 130.0, 130.0)
        f.cyl("flood_pole", "darkmetal", px, py, TRACK_TOP, TRACK_TOP + 1000.0, 16.0)
        f.box("flood_bar", "darkmetal", px, py, TRACK_TOP + 960.0, TRACK_TOP + 1000.0,
              420.0, 24.0, yaw=30.0)
        for k in range(4):
            off = -150.0 + k * 100.0
            f.box("flood_panel", "glow_white", px + off * 0.866 - 7.0, py + off * 0.5 + 12.0,
                  TRACK_TOP + 960.0, TRACK_TOP + 1000.0, 80.0, 4.0, yaw=30.0)
    f.light("flood_light", -2800.0, 2200.0, TRACK_TOP + 950.0, 60.0, 2600.0,
            (235, 242, 255))
    f.light("flood_light_b", 2950.0, -2350.0, TRACK_TOP + 950.0, 60.0, 2600.0,
            (235, 242, 255))
    bump("floodlights", 2)


def build_plaza(f, rng, mk):
    """The shade-sail plaza south-east of the main loop: paved court, two sails,
    benches, planting, a bin and festoon lights."""
    f.box("plaza_pave", "pave", 2550.0, -150.0, -2.0, 6.0, 900.0, 800.0)
    f.box("plaza_edge", "kerb", 2550.0, 255.0, -2.0, 8.0, 900.0, 12.0)
    f.box("plaza_edge", "kerb", 2550.0, -555.0, -2.0, 8.0, 900.0, 12.0)
    shade_sail(f, 2400.0, -300.0, 0.0, mk, rng)
    shade_sail(f, 2400.0, 100.0, 0.0, "fabric_cream", rng)
    bench(f, 2850.0, -300.0, 6.0, yaw=180.0)
    bench(f, 2850.0, 100.0, 6.0, yaw=180.0)
    waste_bin(f, 2620.0, -100.0, 6.0)
    palm_at(f, rng, 2150.0, -500.0, 6.0, scale=1.0)
    palm_at(f, rng, 2150.0, 200.0, 6.0, scale=1.1)
    shrub_at(f, rng, 3080.0, -500.0, 6.0, scale=0.85)
    flower_dot(f, rng, 3080.0, -380.0, 6.0)
    shrub_at(f, rng, 3080.0, 200.0, 6.0, scale=0.75)
    posts = []
    for px, py in ((2200.0, -500.0), (2600.0, -500.0), (2200.0, 200.0), (2600.0, 200.0)):
        f.cyl("fest_post", "black", px, py, 6.0, 466.0, 3.5)
        f.cyl("fest_cap", "brass", px, py, 462.0, 468.0, 5.0)
        posts.append((f.ox + px, f.oy + py, f.oz + 466.0))
    bump("festoon posts", 4)
    festoon(f.b, posts[0][0], posts[0][1], posts[0][2], posts[1][0], posts[1][1], posts[1][2])
    festoon(f.b, posts[2][0], posts[2][1], posts[2][2], posts[3][0], posts[3][1], posts[3][2])
    f.light("plaza_light", 2400.0, -100.0, 320.0, 45.0, 1200.0)
    bump("plazas", 1)


def build_planting(f, rng):
    """Palms in planters round the edges, shrubs along the fence, flower dots."""
    for x in (-3000.0, -2250.0, 2250.0, 3000.0):
        palm_at(f, rng, x, 2200.0, 0.0)
    for (px, py) in ((-2500.0, -2450.0), (2500.0, 2300.0), (-3100.0, -600.0)):
        palm_at(f, rng, px, py, 0.0, scale=1.05)
    for x in (-3000.0, -2650.0, -2300.0):
        shrub_at(f, rng, x, -2450.0, 0.0, scale=0.85)
        flower_dot(f, rng, x + 90.0, -2340.0, 0.0)
    for qx, qy in ((-2950.0, 1500.0), (-2950.0, 1850.0), (2850.0, 1500.0), (2850.0, 1850.0)):
        shrub_at(f, rng, qx, qy, 0.0, scale=0.75)
    bump("planting beds", 1)


def pad(b, cx, cy, gz, foot, hw, hd):
    """The park ground: grass apron, pad body, compacted-dirt work skin. Returns the pad top."""
    gx, gd = hw + 400.0, hd + 400.0                      # grass apron past the fence
    b.box("grass_soil", "soil", cx, cy, (foot + gz + 5.0) / 2.0, 2 * gx, 2 * gd, gz + 5.0 - foot)
    b.box("grass_top", "grass", cx, cy, gz + 8.0, 2 * gx, 2 * gd, 6.0)
    b.box("pad_body", "dirt_dark", cx, cy, (foot + gz + 12.0) / 2.0, 2 * hw, 2 * hd,
          gz + 12.0 - foot)
    # a compacted-dirt skin over the pad body (its top is pz; distinct from the apron)
    b.box("pad_dirt", "dirt", cx, cy, gz + 13.0, 2 * hw, 2 * hd, 2.0)
    return gz + 14.0


def try_block(b, clear, block, rng, park_name, hut_name, sail_mk):
    """Try the block's centre as the park site. Returns the centre or None."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    gx, gd = hw + 400.0, hd + 400.0
    if (cx - gx < x0 + 500.0 or cx + gx > x1 - 500.0
            or cy - gd < y0 + 500.0 or cy + gd > y1 - 500.0):
        return None
    for qx, qy in ((cx - gx, cy - gd), (cx + gx, cy - gd), (cx - gx, cy + gd),
                   (cx + gx, cy + gd), (cx, cy)):
        if keepout(qx, qy):
            log(f"skip {block}: inside the River Walk keep-out")
            return None
    pts = [(cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd), (cx + hw, cy + hd),
           (cx, cy), (cx - hw, cy), (cx + hw, cy), (cx, cy - hd), (cx, cy + hd)]
    zs = []
    for (qx, qy) in pts:
        z = land(clear, qx, qy)
        if z is None:
            log(f"skip {block}: no land (water or nothing under it)")
            return None
        zs.append(z)
    if max(zs) - min(zs) > FLAT_TOL:
        log(f"skip {block}: ground varies {max(zs) - min(zs):.0f} cm over limit {FLAT_TOL:.0f}")
        return None
    gz = max(zs)
    foot = min(zs) - 100.0
    if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 1400.0,
                          what=f"bike park {block}"):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        pz = pad(local, cx, cy, gz, foot, hw, hd)
        f = Frame(local, cx, cy, pz, 0.0)
        loop_ribbon(f, ML_CX, ML_CY, ML_SL, ML_R, ML_W, 60.0, 420.0, 3, 55.0,
                    skip=[(ML_CX - 600.0, ML_CX + 200.0)])
        tabletop(f, ML_CX - 200.0, ML_CY - ML_R, ML_W - 40.0)
        start_hill(f, -600.0, -1100.0, park_name)
        loop_ribbon(f, BG_CX, BG_CY, BG_SL, BG_R, BG_W, 40.0, 360.0, 2, 45.0)
        bike_hut(f, -2400.0, -1900.0, 90.0, hut_name, rng)
        build_plaza(f, rng, sail_mk)
        build_gate(f, rng, park_name)
        build_floodlights(f, rng)
        build_fence(f, rng)
        build_planting(f, rng)
        # loop marker signs: PRO LOOP by the start hill, EASY LOOP by the beginner straight
        f.box("mk_post", "darkmetal", -1150.0, -820.0, 0.0, 150.0, 8.0, 8.0)
        f.box("mk_panel", "bike_blue", -1150.0, -820.0, 108.0, 148.0, 4.0, 62.0)
        f.text("mk_sign", "PRO LOOP", -1146.0, -820.0, 128.0, 16.0,
               (255, 255, 255), yaw=0.0)
        f.box("mk_post", "darkmetal", 500.0, -800.0, 0.0, 150.0, 8.0, 8.0)
        f.box("mk_panel", "bike_green", 500.0, -800.0, 108.0, 148.0, 4.0, 62.0)
        f.text("mk_sign_b", "EASY LOOP", 504.0, -800.0, 128.0, 16.0,
               (255, 255, 255), yaw=0.0)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"park FAILED on {block}, nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 1400.0)
    b.merge(local)
    log(f"built {park_name} + {hut_name} on {block} at ({cx:.0f}, {cy:.0f}, pad {pz:.0f})")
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
    rng = random.Random(OP.seed("pbkpx-parks"))
    park_names = list(PARK_NAMES)
    rng.shuffle(park_names)
    hut_names = list(HUT_NAMES)
    random.Random(OP.seed("pbkpx-huts")).shuffle(hut_names)
    sails = ["fabric_sage", "fabric_navy"]
    built = []                  # (block, cx, cy)

    for block in EDGE_BLOCKS:
        if len(built) >= MAX_PARKS:
            break
        park_name = park_names[len(built) % len(park_names)].upper()
        hut_name = hut_names[len(built) % len(hut_names)].upper()
        at = try_block(batch, clear, block, rng, park_name, hut_name,
                       sails[len(built) % len(sails)])
        if at is not None:
            built.append((block, at[0], at[1]))
    batch.flush()
    log(f"bike parks built: {len(built)} ({', '.join(f'{b[0]}' for b in built) or 'none'})")
    if len(built) < MAX_PARKS:
        missing = [bl for bl in EDGE_BLOCKS if bl not in [b[0] for b in built]]
        SKIPPED.append(f"only {len(built)} park(s) fit (rest tried: {', '.join(missing)})")
    log(f"skipped: {len(SKIPPED)} ({', '.join(SKIPPED) or 'none'})")
    for key in ("track straights", "rollers", "berms", "tabletops", "loops", "start hills",
                "bike huts", "bikes", "shade sails", "plazas", "gates", "floodlights",
                "fence runs", "planting beds", "palms", "shrubs", "flower dots", "benches",
                "bins", "bollard lights", "info boards", "bike washes", "pylon signs",
                "festoon spans", "festoon posts", "signs", "lights"):
        if COUNT.get(key):
            log(f"  {key}: {COUNT[key]}")


LOG_PATH = os.path.splitext(__file__)[0] + ".txt"
try:
    run()
except Exception:
    LOG.append("FATAL\n" + traceback.format_exc())
    print("FATAL\n" + traceback.format_exc())
with open(LOG_PATH, "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print(f"wrote {LOG_PATH}")
