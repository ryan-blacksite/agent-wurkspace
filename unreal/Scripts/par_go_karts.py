"""par_go_karts: A go-kart track at the edge of ring 3 (job 388 of the office swarm).

SWARM.md job row 388, word for word:
"| 388 | `par_go_karts` | A go-kart track at the edge of ring 3: curbed track with barriers,
a pit lane, a grandstand, and a clubhouse bar overlooking it | `pgkx_` |
`City/Paradise/GoKarts` |  | open |"

Governing text (SWARM.md, "Play and wonder (386-395, Dec 13): add-only"): still
Ryan's utopia rule, in new places only. Additions only, your own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)` (on the
water's surface for 394), and where that finds nothing usable, skip the spot and log
it. Invented names, no people, no real brands, no browns on furniture. Never build on
Ryan's tower or inside another job's footprint; skip and log instead. 386, 389, 392
and 394 stay off the River Walk keep-out (`rw_keepout.py`), shipping lanes, the port
piers and the marina berths; 392's pier is a new piece and never cuts a beach built
by 318-323. 391 and 393 find towers and roofs the way `city_rooftops.py` does, never
Ryan's tower, never a roof or wall another job already dressed (skybridges 327, sky
pools 369, rooftop cinemas 382); 393's decks meet the wall cleanly, no gaps and no
poking through. 387, 388 and 390 read blocks from `outskirts_plan.py` and stay off
asphalt. 395 keeps clear of the lookouts from 373 and the cliff bars from 383. Every
RULES.md pass holds (bug pass, cleanup pass, photoreal bar, cross-check by another
AI family).

What it builds (label prefix pgkx_, folder City/Paradise/GoKarts; existing materials
and engine shapes only, no new assets, nothing hidden, nothing removed except its own
prefix):
- One go-kart facility on the first fitting outer-edge ring 3 block tried in order
  (K-S10, J-S10, D-S10, K-N9, J-N9, D-N9, K-S9, C-S10, K-N8, B-S10, B-N9, J-S9): a
  72 x 62 m site centred in its 90 m block (5 m+ inside the block line, so by
  construction off the avenues and cross streets, which run between blocks), traced
  dry ground everywhere under it (spread at most 300 cm), clear of every existing
  building with `city_clear.Clearance`, and clear of the River Walk keep-out. A block
  with no land, water under it, or too much slope is logged and the next is tried.
- A rounded-rectangle kart circuit (~140 m lap): asphalt ribbon with a painted edge
  line, alternating red/white kerbs round both edges, tyre-stack barriers and white
  concrete walls outside the corners and straights, a start/finish gantry with a lit
  invented name, and a painted grid plus five karts.
- A pit lane parallel to the home straight with angled entry/exit tapers, a pit wall,
  six marked pit boxes, a canopied pit building (columns, roof, lit fascia, tool
  chests, tyre stacks, drums, workbench) and two karts.
- A six-tier grandstand facing the track (concrete steps, navy seats, stepped aisles
  with rails, front glass railing, sloped steel canopy roof, lit name board) and a
  two-storey glass clubhouse bar ("APEX LAP CLUB") with a roof terrace and deck,
  glass rails, an indoor bar with stools and lit bottles, dining tables with
  parasols, string lights and an internal stair.
- Night light: four floodlight poles with emissive panels, warm terrace, pit, stand
  and gate lights (capped count, cast no shadows); the rest is emissive. Perimeter
  fence with a south gate, gate pylons with the lit name, a ticket kiosk, paved
  walkways, palms in stone planters, shrubs and flower dots. No people, no brands.

Run in the live editor (PC session only):
    py "Scripts/par_go_karts.py"
Log: par_go_karts.txt next to this script. Safe to re-run: it destroys every pgkx_
actor first (after every reused asset path has been loaded, so a missing asset stops
the run before anything is destroyed) and then rebuilds on the same block.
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

P = "pgkx_"
FOLDER = "City/Paradise/GoKarts"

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
    "grass": [PD + "MI_ParkX_Grass"],
    "asphalt": [GD + "M_Grid_Asphalt"],
    "paint": [GD + "MI_Grid_PaintWhite"],
    "kerb_white": [PLZ + "M_PLZ_White"],
    "kerb_red": [SF + "M_SF_AwningRed", LX + "M_Lifex_AwningRed"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "soil": [LX + "M_Lifex_Soil"],
    "pave": [PD + "MI_ParkX_Pave"],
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
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "fabric_sage": [LX + "M_Lifex_UmbSage"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "bloom": [PD + "M_ParkX_Bloom"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "kart_blue": [TR + "M_Traf_Paint_blue"],
    "kart_red": [TR + "M_Traf_Paint_red"],
    "kart_green": [TR + "M_Traf_Paint_green"],
    "kart_yellow": [TR + "M_Traf_Paint_champagne"],
    "kart_white": [TR + "M_Traf_Paint_white"],
    "kart_graphite": [TR + "M_Traf_Paint_graphite"],
    "kart_navy": [TR + "M_Traf_Paint_navy"],
    "tyre": [TR + "M_Traf_Paint_black"],
    "hub": [TR + "M_Traf_Chrome", TR + "M_Traf_Paint_argento"],
}
MESHES = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
    "leaf": "/Game/Bay/ParkDetail/SM_ParkX_LeafA",
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

TRACK_NAME = "VOLTA KARTWAY"
CLUB_NAME = "APEX LAP CLUB"
EDGE_BLOCKS = ["K-S10", "J-S10", "D-S10", "K-N9", "J-N9", "D-N9",
               "K-S9", "C-S10", "K-N8", "B-S10", "B-N9", "J-S9"]

SITE_W, SITE_D = 7200.0, 6200.0   # one facility's site, 72 x 62 m
FLAT_TOL = 300.0                   # max traced ground spread under a site (cm)
WATER_TOL = 5.0
MAX_LIGHTS = 20

# Track geometry (local frame, centre 0,0): rounded rectangle, straights along x.
SL = 4000.0        # straight centreline length
TR = 900.0         # end-cap centreline radius
TW = 700.0         # track width
TRACK_TOP = 10.0   # asphalt top above the pad top
PIT_Y = -1950.0    # pit lane centreline y
PIT_W = 500.0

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


NO_SHADOW = ("glow", "bulb", "glass", "wire", "water", "bloom", "flower", "foam")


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
        y (kart wheels), pitch 90 along local x (steering wheels, exhausts)."""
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


def parasol(f, lx, ly, z0, mk="fabric_cream"):
    """A market parasol: a black pole, four sloped fabric panels and a brass finial."""
    f.cyl("par_pole", "black", lx, ly, z0, z0 + 240.0, 2.5)
    for k in range(4):
        a = k * 90.0
        cx, cy = rel(lx, ly, a, 70.0, 0.0)
        px, py = f.world(cx, cy)
        f.b.box("par_panel", mk, px, py, f.oz + z0 + 232.0 + k * 0.12, 150.0, 200.0, 2.0,
                f.yaw + a, -12.0)
    f.cyl("par_finial", "brass", lx, ly, z0 + 240.0, z0 + 254.0, 3.0)
    bump("parasols")


def sofa(f, lx, ly, z0, yaw):
    """A low lounge sofa: concrete base, pale cushion, navy pillows (no browns)."""
    sf = f.sub(lx, ly, yaw, z0)
    sf.box("sofa_base", "concrete", 0.0, 0.0, 0.0, 45.0, 220.0, 84.0)
    sf.box("sofa_back", "concrete", 0.0, -33.0, 45.0, 105.0, 220.0, 18.0)
    sf.box("sofa_cushion", "fabric_cream", 0.0, 4.0, 45.0, 63.0, 200.0, 72.0)
    sf.box("sofa_pillow", "fabric_navy", -52.0, -12.0, 63.0, 88.0, 84.0, 30.0)
    sf.box("sofa_pillow_b", "fabric_cream", 52.0, -12.0, 63.0, 88.0, 84.0, 30.0)
    bump("sofas")


def chair(f, lx, ly, z0, yaw):
    """A dining chair facing local +x of its own frame."""
    cf = f.sub(lx, ly, yaw, z0)
    cf.box("chair_seat", "fabric_cream", 0.0, 0.0, 45.0, 50.0, 46.0, 44.0)
    cf.box("chair_back", "fabric_cream", -21.0, 0.0, 50.0, 92.0, 5.0, 44.0)
    for sx in (-18.0, 18.0):
        for sy in (-18.0, 18.0):
            cf.cyl("chair_leg", "darkmetal", sx, sy, -2.0, 45.0, 2.2)
    bump("chairs")


def dining_table(f, lx, ly, z0, mk):
    f.cyl("dtab_top", "stonewhite", lx, ly, z0 + 72.0, z0 + 78.0, 62.0)
    f.cyl("dtab_post", "darkmetal", lx, ly, z0, z0 + 72.0, 5.0)
    f.cyl("dtab_foot", "darkmetal", lx, ly, z0, z0 + 6.0, 30.0)
    for a in (45.0, 135.0, 225.0, 315.0):
        cx, cy = rel(lx, ly, a, 105.0, 0.0)
        chair(f, cx, cy, z0, a + 180.0)
    parasol(f, lx, ly, z0 + 78.0, mk)
    for a in (0.0, 120.0, 240.0):
        cx, cy = rel(lx, ly, a, 34.0, 0.0)
        f.cyl("dtab_glass", "glass", cx, cy, z0 + 78.0, z0 + 90.0, 3.4)
    bump("dining tables")


def coffee_table(f, lx, ly, z0):
    f.box("ctab_top", "stonewhite", lx, ly, z0 + 36.0, z0 + 42.0, 130.0, 65.0)
    for sx in (-52.0, 52.0):
        for sy in (-22.0, 22.0):
            f.box("ctab_leg", "darkmetal", lx + sx, ly + sy, z0, z0 + 36.0, 6.0, 6.0)
    f.cyl("ctab_vase", "glass", lx, ly, z0 + 42.0, z0 + 58.0, 7.0)
    f.ell("ctab_bloom", "bloom", lx, ly, z0 + 62.0, 12.0, 12.0, 9.0)
    bump("coffee tables")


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


def tyre_stack(f, lx, ly, z0, high=2):
    """A stack of kart tyres: dark rings with a light hub cap on top."""
    for k in range(high):
        f.cyl("tyre_ring", "tyre", lx, ly, z0 + k * 26.0, z0 + (k + 1) * 26.0, 34.0)
    f.cyl("tyre_cap", "hub", lx, ly, z0 + high * 26.0, z0 + high * 26.0 + 3.0, 20.0)
    bump("tyre stacks")


# ------------------------------------------------------------------ track
def arc_pieces(f, cx, cy, radius, a0, a1, step_deg, width, z_top):
    """One curved ribbon of asphalt round (cx, cy) from a0 to a1 degrees, with
    alternating red/white kerbs and a painted edge line on both edges."""
    n = max(2, int(math.ceil(abs(a1 - a0) / step_deg)))
    pts = []
    for k in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * k / n)
        pts.append((cx + radius * math.cos(a), cy + radius * math.sin(a)))
    seg_len = radius * math.radians(abs(a1 - a0)) / n
    for k in range(n):
        (xa, ya), (xb, yb) = pts[k], pts[k + 1]
        mx, my = (xa + xb) / 2.0, (ya + yb) / 2.0
        yaw = math.degrees(math.atan2(yb - ya, xb - xa))
        ca = math.cos(math.radians(yaw + 90.0))
        sa = math.sin(math.radians(yaw + 90.0))
        f.box("track_asph", "asphalt", mx, my, z_top - TRACK_TOP, z_top, seg_len, width,
              yaw=yaw)
        for s in (-1.0, 1.0):
            mk = "kerb_red" if (k + (0 if s > 0 else 1)) % 2 == 0 else "kerb_white"
            f.box("track_kerb", mk, mx + ca * s * (width / 2.0 + 30.0),
                  my + sa * s * (width / 2.0 + 30.0), z_top, z_top + 12.0,
                  seg_len - 20.0, 60.0, yaw=yaw)
            f.box("track_edge", "paint", mx + ca * s * (width / 2.0 - 55.0),
                  my + sa * s * (width / 2.0 - 55.0), z_top, z_top + 1.0,
                  seg_len - 30.0, 12.0, yaw=yaw)
    bump("track segments", n)
    return pts


def straight_pieces(f, x0, x1, y, width, z_top):
    """One straight asphalt ribbon from x0 to x1 (a single box: no joints to flicker),
    with segmented kerbs and edge paint butted with small joint gaps."""
    f.box("track_asph", "asphalt", (x0 + x1) / 2.0, y, z_top - TRACK_TOP, z_top,
          abs(x1 - x0), width)
    n = max(1, int(math.ceil(abs(x1 - x0) / 500.0)))
    seg = abs(x1 - x0) / n
    for k in range(n):
        mx = x0 + (x1 - x0) * (k + 0.5) / n
        for s in (-1.0, 1.0):
            mk = "kerb_red" if (k + (0 if s > 0 else 1)) % 2 == 0 else "kerb_white"
            f.box("track_kerb", mk, mx, y + s * (width / 2.0 + 30.0), z_top, z_top + 12.0,
                  seg - 12.0, 60.0)
            f.box("track_edge", "paint", mx, y + s * (width / 2.0 - 55.0), z_top,
                  z_top + 1.0, seg - 20.0, 12.0)
    bump("track segments", n + 1)


def build_track(f, rng):
    """The circuit: two straights and two 180-degree end caps, start gantry, grid."""
    hw = SL / 2.0
    straight_pieces(f, -hw, hw, TR, TW, TRACK_TOP)
    straight_pieces(f, -hw, hw, -TR, TW, TRACK_TOP)
    arc_pieces(f, hw, 0.0, TR, -90.0, 90.0, 12.0, TW, TRACK_TOP)
    arc_pieces(f, -hw, 0.0, TR, 90.0, 270.0, 12.0, TW, TRACK_TOP)
    for k in range(14):
        mk = "white" if k % 2 == 0 else "black"
        f.box("start_line", mk, -105.0 + k * 15.0, -TR, TRACK_TOP, TRACK_TOP + 1.0,
              15.0, TW - 110.0)
    bump("start lines", 1)
    for s in (-1.0, 1.0):
        gx = s * (TW / 2.0 + 120.0)
        f.box("gantry_post", "darkmetal", gx, -TR, TRACK_TOP, TRACK_TOP + 520.0, 40.0, 40.0)
        f.box("gantry_foot", "concrete", gx, -TR, 0.0, TRACK_TOP + 30.0, 120.0, 120.0)
    f.box("gantry_truss", "darkmetal", 0.0, -TR, TRACK_TOP + 480.0, TRACK_TOP + 560.0,
          TW + 320.0, 60.0)
    f.box("gantry_board", "black", 0.0, -TR + 36.0, TRACK_TOP + 420.0, TRACK_TOP + 480.0,
          TW - 60.0, 8.0)
    f.text("gantry_name", TRACK_NAME, 0.0, -TR + 42.0, TRACK_TOP + 450.0, 34.0,
           (255, 214, 140), yaw=90.0)
    f.box("gantry_board_b", "black", 0.0, -TR - 36.0, TRACK_TOP + 420.0, TRACK_TOP + 480.0,
          TW - 60.0, 8.0)
    f.text("gantry_name_b", TRACK_NAME, 0.0, -TR - 42.0, TRACK_TOP + 450.0, 34.0,
           (255, 214, 140), yaw=270.0)
    f.light("gantry_light", 0.0, -TR, TRACK_TOP + 440.0, 40.0, 900.0, (255, 214, 140))
    bump("start gantries", 1)


def build_barriers(f, rng):
    """Tyre stacks round the outside of both end caps, white walls along the straights
    (with gaps where the pit entry/exit tapers cross) and at each cap's apex."""
    hw = SL / 2.0
    for ecx in (hw, -hw):
        for k in range(21):
            if k < 2 or k > 18 or k == 10:
                continue  # transitions (walls cover them) and the apex (wall piece)
            a = math.radians(-90.0 + k * 9.0) if ecx > 0 else math.radians(90.0 + k * 9.0)
            rr = TR + TW / 2.0 + 150.0
            tyre_stack(f, ecx + rr * math.cos(a), rr * math.sin(a), TRACK_TOP, high=2)
        apex = 0.0 if ecx > 0 else 180.0
        ax = ecx + 1420.0 * math.cos(math.radians(apex))
        ay = 1420.0 * math.sin(math.radians(apex))
        # yaw 0: the wall runs along y across the apex (x-thin, y-long)
        f.box("wall_apex", "white", ax, ay, TRACK_TOP, TRACK_TOP + 80.0, 25.0, 220.0)
    for k in range(20):
        mx = -hw - 400.0 + (2 * hw + 800.0) * (k + 0.5) / 20.0
        f.box("wall_north", "white", mx, TR + TW / 2.0 + 120.0, TRACK_TOP,
              TRACK_TOP + 80.0, (2 * hw + 800.0) / 20.0 - 6.0, 25.0)
        if -2600.0 <= mx <= -1700.0 or 1700.0 <= mx <= 2600.0:
            continue  # pit taper gaps in the home-straight wall
        f.box("wall_south", "white", mx, -TR - TW / 2.0 - 120.0, TRACK_TOP,
              TRACK_TOP + 80.0, (2 * hw + 800.0) / 20.0 - 6.0, 25.0)
    for k in range(20):
        mx = -hw + (2 * hw) * (k + 0.5) / 20.0
        f.box("wall_pit", "white", mx, PIT_Y - PIT_W / 2.0 - 60.0, TRACK_TOP,
              TRACK_TOP + 80.0, 2 * hw / 20.0 - 6.0, 25.0)
    bump("barrier walls", 1)


def build_pit(f, rng):
    """Pit lane south of the home straight: asphalt, angled tapers, boxes, canopy."""
    hw = SL / 2.0
    f.box("pit_asph", "asphalt", 0.0, PIT_Y, TRACK_TOP - 10.0, TRACK_TOP,
          2 * hw + 400.0, PIT_W)
    f.box("pit_line", "paint", 0.0, PIT_Y + PIT_W / 2.0 - 40.0, TRACK_TOP,
          TRACK_TOP + 1.0, 2 * hw + 400.0, 12.0)
    for (ax0, ay0, ax1, ay1) in ((-2600.0, -TR - TW / 2.0, -1850.0, PIT_Y),
                                 (1850.0, PIT_Y, 2600.0, -TR - TW / 2.0)):
        mx, my = (ax0 + ax1) / 2.0, (ay0 + ay1) / 2.0
        ln = math.hypot(ax1 - ax0, ay1 - ay0)
        yaw = math.degrees(math.atan2(ay1 - ay0, ax1 - ax0))
        # top 1 cm proud of the track and lane slabs so nothing flickers
        f.b.box("pit_taper", "asphalt", f.ox + mx, f.oy + my, f.oz + TRACK_TOP - 4.0,
                ln, 420.0, 10.0, yaw)
    bump("pit tapers", 2)
    for k in range(6):
        bx = -1650.0 + k * 660.0
        f.box("pitbox_edge", "paint", bx - 190.0, PIT_Y - 60.0, TRACK_TOP, TRACK_TOP + 1.0,
              8.0, 380.0)
        f.box("pitbox_edge", "paint", bx + 190.0, PIT_Y - 60.0, TRACK_TOP, TRACK_TOP + 1.0,
              8.0, 380.0)
        f.box("pitbox_back", "paint", bx, PIT_Y - 250.0, TRACK_TOP, TRACK_TOP + 1.0,
              388.0, 8.0)
    cy = PIT_Y - 620.0
    for px in (-1980.0, -660.0, 660.0, 1980.0):
        for py in (cy - 260.0, cy + 260.0):
            f.box("pit_post", "darkmetal", px, py, TRACK_TOP, TRACK_TOP + 420.0, 24.0, 24.0)
            f.box("pit_foot", "concrete", px, py, 0.0, TRACK_TOP + 30.0, 90.0, 90.0)
    f.box("pit_roof", "concrete", 0.0, cy, TRACK_TOP + 420.0, TRACK_TOP + 452.0, 4300.0, 700.0)
    f.box("pit_fascia", "black", 0.0, cy + 352.0, TRACK_TOP + 380.0, TRACK_TOP + 452.0,
          4300.0, 12.0)
    f.text("pit_name", "PIT LANE", 0.0, cy + 360.0, TRACK_TOP + 416.0, 30.0,
           (255, 236, 205), yaw=90.0)
    for k in range(6):
        bx = -1650.0 + k * 660.0
        f.box("pit_chest", "darkmetal", bx - 120.0, cy - 120.0, TRACK_TOP,
              TRACK_TOP + 110.0, 150.0, 70.0)
        tyre_stack(f, bx + 150.0, cy - 150.0, TRACK_TOP, high=2)
        f.cyl("pit_drum", "steel", bx + 60.0, cy + 240.0, TRACK_TOP, TRACK_TOP + 90.0, 30.0)
    f.box("pit_bench", "steel", 0.0, cy + 120.0, TRACK_TOP, TRACK_TOP + 90.0, 900.0, 60.0)
    f.light("pit_light", -1000.0, cy, TRACK_TOP + 390.0, 50.0, 1100.0)
    f.light("pit_light_b", 1000.0, cy, TRACK_TOP + 390.0, 50.0, 1100.0)
    bump("pit buildings", 1)


def build_kart(f, rng, lx, ly, z0, yaw, paint):
    """One go-kart facing local +x of its own frame: pan, nose, pods, seat, engine,
    steering wheel and four wheels with hubs. No driver (no people)."""
    kf = f.sub(lx, ly, yaw, z0)
    kf.box("kart_pan", "black", 0.0, 0.0, 8.0, 16.0, 190.0, 120.0)
    kf.box("kart_nose", paint, 78.0, 0.0, 16.0, 44.0, 70.0, 90.0)
    kf.box("kart_roundel", "white", 78.0, 0.0, 44.0, 46.0, 40.0, 50.0)
    for s in (-1.0, 1.0):
        kf.box("kart_pod", paint, 10.0, s * 78.0, 14.0, 40.0, 90.0, 34.0)
    kf.box("kart_seatbase", "black", -45.0, 0.0, 16.0, 28.0, 60.0, 56.0)
    kf.box("kart_seatback", "black", -68.0, 0.0, 28.0, 78.0, 14.0, 56.0)
    kf.box("kart_engine", "steel", -30.0, 42.0, 16.0, 52.0, 44.0, 30.0)
    kf.wheel("kart_exhaust", "chrome", -62.0, 42.0, 46.0, 44.0, 5.0, pitch=90.0, roll=0.0)
    kf.box("kart_column", "darkmetal", 38.0, 0.0, 20.0, 52.0, 5.0, 5.0)
    kf.wheel("kart_steer", "black", 30.0, 0.0, 54.0, 4.0, 22.0, pitch=65.0, roll=0.0)
    for (wx, wy, wr, ww) in ((62.0, 62.0, 13.0, 16.0), (62.0, -62.0, 13.0, 16.0),
                             (-52.0, 72.0, 17.0, 22.0), (-52.0, -72.0, 17.0, 22.0)):
        kf.wheel("kart_tyre", "tyre", wx, wy, wr, ww, wr)
        kf.wheel("kart_hub", "hub", wx, wy, wr, ww + 1.6, wr * 0.55)
    bump("karts", 1)


def place_karts(f, rng):
    paints = ["kart_blue", "kart_red", "kart_green", "kart_yellow", "kart_white"]
    for k in range(5):
        gx = -1400.0 + k * 380.0
        gy = -TR + (120.0 if k % 2 == 0 else -120.0)
        build_kart(f, rng, gx, gy, TRACK_TOP, 0.0, paints[k % len(paints)])
    build_kart(f, rng, -700.0, PIT_Y - 60.0, TRACK_TOP, 0.0, "kart_graphite")
    build_kart(f, rng, 900.0, PIT_Y - 60.0, TRACK_TOP, 0.0, "kart_navy")


def build_grandstand(f, rng):
    """Six-tier grandstand north of the track, facing south over the home straight."""
    gy = TR + TW / 2.0 + 1050.0
    tiers, depth, rise = 6, 90.0, 48.0
    width = 3000.0
    for i in range(tiers):
        z0 = TRACK_TOP + i * rise
        f.box("stand_step", "concrete", 0.0, gy + i * depth, z0, z0 + rise, width, depth)
        for k in range(int(width / 62.0)):
            sx = -width / 2.0 + 31.0 + k * 62.0
            f.box("stand_seat", "fabric_navy", sx, gy + i * depth + 8.0, z0 + rise,
                  z0 + rise + 42.0, 46.0, 18.0)
    bump("grandstand seats", tiers * int(width / 62.0))
    top = TRACK_TOP + tiers * rise
    for ax in (-750.0, 750.0):
        for i in range(tiers):
            z0 = TRACK_TOP + i * rise
            # inset 2 cm front/back so no face is coplanar with the steps (no flicker)
            f.boxc("stand_stair", "stone", ax, gy + i * depth, z0 + (rise + 2.0) / 2.0,
                   120.0, depth - 4.0, rise + 2.0)
        f.box("stand_rail", "steel", ax - 70.0, gy + tiers * depth / 2.0, TRACK_TOP,
              top + 100.0, 6.0, 6.0)
        f.box("stand_rail", "steel", ax + 70.0, gy + tiers * depth / 2.0, TRACK_TOP,
              top + 100.0, 6.0, 6.0)
    f.box("stand_frail", "steel", 0.0, gy - 60.0, TRACK_TOP, TRACK_TOP + 105.0, width, 6.0)
    f.box("stand_fglass", "glass", 0.0, gy - 60.0, TRACK_TOP + 20.0, TRACK_TOP + 100.0,
          width - 40.0, 3.0)
    for px in (-1400.0, -470.0, 470.0, 1400.0):
        f.box("stand_post", "darkmetal", px, gy + tiers * depth - 40.0, top, top + 620.0,
              26.0, 26.0)
    # roll tips the slab around x so its back (north) edge sits higher
    f.box("stand_roof", "white", 0.0, gy + tiers * depth / 2.0 - 60.0, top + 600.0,
          top + 640.0, width + 200.0, tiers * depth + 320.0, roll=6.0)
    f.box("stand_fascia", "black", 0.0, gy - 40.0, top + 560.0, top + 620.0, width, 10.0)
    f.text("stand_name", TRACK_NAME, 0.0, gy - 32.0, top + 590.0, 30.0,
           (255, 236, 205), yaw=270.0)
    f.light("stand_light", -800.0, gy + 200.0, top + 520.0, 45.0, 1200.0)
    f.light("stand_light_b", 800.0, gy + 200.0, top + 520.0, 45.0, 1200.0)
    bump("grandstands", 1)


def slab_with_opening(f, label, mk, x0, x1, y0, y1, z0, z1, ox0, ox1, oy0, oy1):
    """A flat slab with a rectangular opening (stairwell): the ring round the hole."""
    if ox0 > x0:
        f.box(label, mk, (x0 + ox0) / 2.0, (y0 + y1) / 2.0, z0, z1, ox0 - x0, y1 - y0)
    if ox1 < x1:
        f.box(label, mk, (ox1 + x1) / 2.0, (y0 + y1) / 2.0, z0, z1, x1 - ox1, y1 - y0)
    if oy0 > y0:
        f.box(label, mk, (ox0 + ox1) / 2.0, (y0 + oy0) / 2.0, z0, z1, ox1 - ox0, oy0 - y0)
    if oy1 < y1:
        f.box(label, mk, (ox0 + ox1) / 2.0, (oy1 + y1) / 2.0, z0, z1, ox1 - ox0, y1 - oy1)


def build_clubhouse(f, rng):
    """Two-storey glass clubhouse bar south-east of the track with a roof terrace."""
    hx, hy = 2750.0, -2500.0
    w, d = 1200.0, 800.0
    x0, x1, y0, y1 = hx - w / 2.0, hx + w / 2.0, hy - d / 2.0, hy + d / 2.0
    f.box("club_plinth", "stone", hx, hy, 0.0, TRACK_TOP + 24.0, w + 120.0, d + 120.0)
    g0 = TRACK_TOP + 24.0
    for gx in (-w / 2.0, -w / 4.0, 0.0, w / 4.0, w / 2.0):
        f.box("club_mullion", "black", hx + gx, hy + d / 2.0, g0, g0 + 300.0, 12.0, 12.0)
        f.box("club_mullion", "black", hx + gx, hy - d / 2.0, g0, g0 + 300.0, 12.0, 12.0)
    for gy in (-d / 2.0, 0.0, d / 2.0):
        f.box("club_mullion", "black", hx - w / 2.0, hy + gy, g0, g0 + 300.0, 12.0, 12.0)
        f.box("club_mullion", "black", hx + w / 2.0, hy + gy, g0, g0 + 300.0, 12.0, 12.0)
    f.box("club_glass_n", "glass", hx, hy + d / 2.0, g0 + 2.0, g0 + 290.0, w, 4.0)
    # south glass leaves a doorway at the stair (door_x +- 80)
    door_x = hx + 300.0
    f.box("club_glass_s_w", "glass", (x0 + door_x - 80.0) / 2.0, hy - d / 2.0, g0 + 2.0,
          g0 + 290.0, door_x - 80.0 - x0, 4.0)
    f.box("club_glass_s_e", "glass", (door_x + 80.0 + x1) / 2.0, hy - d / 2.0, g0 + 2.0,
          g0 + 290.0, x1 - door_x - 80.0, 4.0)
    f.box("club_glass_e", "glass", hx + w / 2.0, hy, g0 + 2.0, g0 + 290.0, 4.0, d)
    f.box("club_glass_w", "glass", hx - w / 2.0, hy, g0 + 2.0, g0 + 290.0, 4.0, d)
    # mid slab and roof slab (west half roofed; east half is the open terrace deck,
    # which butts the roof's east edge with no overlap so nothing flickers)
    sx0, sx1, sy0, sy1 = door_x - 90.0, door_x + 90.0, y0 - 60.0, y0 + 760.0
    slab_with_opening(f, "club_mid", "concrete", x0 - 30.0, x1 + 30.0, y0 - 30.0, y1 + 30.0,
                      g0 + 300.0, g0 + 336.0, sx0, sx1, sy0, sy1)
    roof_e = hx - w / 4.0 + (w / 2.0 + 60.0) / 2.0   # roof slab's east edge
    f.box("club_roof", "concrete", hx - w / 4.0, hy, g0 + 636.0, g0 + 672.0,
          w / 2.0 + 60.0, d + 60.0)
    t0 = g0 + 672.0
    slab_with_opening(f, "club_deck", "concrete", roof_e, x1 + 30.0, y0 - 30.0,
                      y1 + 30.0, t0 - 36.0, t0, sx0, sx1, sy0, sy1)
    # ground-floor columns carrying the mid slab (clear of the bar and shelves)
    for cxx in (hx - 520.0, hx + 520.0):
        for cyy in (hy - 300.0, hy + 300.0):
            f.box("club_gcolumn", "darkmetal", cxx, cyy, g0, g0 + 300.0, 22.0, 22.0)
    # deck support columns from the mid slab (clear of the stairwell)
    for cxx in (hx + 100.0, hx + 550.0):
        for cyy in (hy - 340.0, hy + 340.0):
            f.box("club_column", "darkmetal", cxx, cyy, g0 + 336.0, t0 - 36.0, 22.0, 22.0)
    # internal stair up the east half through both openings, entered at the doorway
    for k in range(11):
        f.box("club_stair", "stone", door_x, y0 + 10.0 + (k + 0.5) * 62.0,
              g0 + k * 61.0, g0 + (k + 1) * 61.0, 150.0, 62.0)
    # lit fascia sign facing the track (north face)
    f.box("club_sign", "black", hx, hy + d / 2.0 + 34.0, g0 + 560.0, g0 + 636.0,
          900.0, 12.0)
    f.text("club_name", CLUB_NAME, hx, hy + d / 2.0 + 42.0, g0 + 598.0, 36.0,
           (255, 214, 140), yaw=90.0)
    f.box("club_up_glass", "glass", hx - w / 4.0, hy + d / 2.0, g0 + 338.0, g0 + 634.0,
          w / 2.0, 4.0)
    # the bar counter inside the ground floor, stools, back bar with lit bottles
    f.box("club_bar", "darkmetal", hx - 200.0, hy + 40.0, g0, g0 + 104.0, 700.0, 70.0)
    f.box("club_bartop", "stonewhite", hx - 200.0, hy + 40.0, g0 + 104.0, g0 + 112.0,
          740.0, 96.0)
    f.box("club_barled", "bulb_warm", hx - 200.0, hy + 77.0, g0 + 94.0, g0 + 100.0,
          700.0, 4.0)
    for k in range(5):
        sx = hx - 480.0 + k * 140.0
        f.cyl("club_stool_seat", "fabric_navy", sx, hy + 130.0, g0 + 62.0, g0 + 72.0, 24.0)
        f.cyl("club_stool_post", "steel", sx, hy + 130.0, g0, g0 + 62.0, 3.5)
    for zi in (g0 + 130.0, g0 + 185.0):
        f.box("club_shelf", "darkmetal", hx - 200.0, hy - 330.0, zi, zi + 6.0, 700.0, 30.0)
        for k in range(7):
            mk = "bottle" if (k + int(zi)) % 3 else "glass"
            f.cyl("club_bottle", mk, hx - 470.0 + k * 90.0, hy - 330.0, zi + 6.0, zi + 32.0,
                  4.6)
    f.light("club_bar_light", hx - 200.0, hy, g0 + 260.0, 50.0, 900.0)
    # terrace rails and glass on the open deck and roof edges
    f.box("club_rail_e", "steel", x1 + 30.0, hy, t0, t0 + 100.0, 6.0, d + 60.0)
    deck_cx = (roof_e + x1 + 30.0) / 2.0
    deck_w = x1 + 30.0 - roof_e
    f.box("club_rail_n", "steel", deck_cx, y1 + 30.0, t0, t0 + 100.0, deck_w, 6.0)
    f.box("club_rail_s", "steel", deck_cx, y0 - 30.0, t0, t0 + 100.0, deck_w, 6.0)
    f.box("club_railglass_n", "glass", deck_cx, y1 + 30.0, t0 + 15.0, t0 + 95.0,
          deck_w - 6.0, 3.0)
    # terrace furniture: sofas and tables on the roof half, planters on the deck
    sofa(f, hx - 120.0, hy - 170.0, t0, 90.0)
    coffee_table(f, hx - 120.0, hy + 30.0, t0)
    dining_table(f, hx - 120.0, hy + 250.0, t0, "fabric_sage")
    dining_table(f, hx - w / 4.0, hy - 150.0, t0, "fabric_cream")
    palm_at(f, rng, hx + 130.0, hy - 330.0, t0, scale=0.9)
    palm_at(f, rng, x1 - 60.0, hy + 330.0, t0, scale=0.9)
    bench(f, hx + 130.0, hy + 250.0, t0, yaw=180.0)
    wx0, wy0 = f.world(roof_e - 300.0, y0 - 30.0)
    wx1, wy1 = f.world(x1 + 30.0, y0 - 30.0)
    festoon(f.b, wx0, wy0, f.oz + t0 + 300.0, wx1, wy1, f.oz + t0 + 300.0)
    f.light("club_terrace", hx, hy, t0 + 260.0, 45.0, 1000.0)
    bump("clubhouses", 1)


def build_floodlights(f, rng):
    """Four floodlight poles round the circuit: dark poles, head bars, emissive panels."""
    for (px, py) in ((-2900.0, 1900.0), (2900.0, 1900.0), (-2900.0, -1900.0), (2900.0, -1900.0)):
        f.box("flood_foot", "concrete", px, py, 0.0, TRACK_TOP + 40.0, 130.0, 130.0)
        f.cyl("flood_pole", "darkmetal", px, py, TRACK_TOP, TRACK_TOP + 1200.0, 16.0)
        f.box("flood_bar", "darkmetal", px, py, TRACK_TOP + 1160.0, TRACK_TOP + 1200.0,
              420.0, 24.0, yaw=30.0)
        # emissive panels sit on the bar, spaced along its direction
        for k in range(4):
            off = -150.0 + k * 100.0
            f.box("flood_panel", "glow_white", px + off * 0.866 - 7.0, py + off * 0.5 + 12.0,
                  TRACK_TOP + 1160.0, TRACK_TOP + 1200.0, 80.0, 4.0, yaw=30.0)
    f.light("flood_light", -2900.0, 1900.0, TRACK_TOP + 1150.0, 60.0, 2600.0,
            (235, 242, 255))
    f.light("flood_light_b", 2900.0, -1900.0, TRACK_TOP + 1150.0, 60.0, 2600.0,
            (235, 242, 255))
    bump("floodlights", 4)


def build_gate(f, rng):
    """South gate: pylons with the lit name, a ticket kiosk and the entry walk."""
    f.box("path_gate", "pave", 0.0, -2900.0, -2.0, 6.0, 700.0, 500.0)
    for s in (-1.0, 1.0):
        f.box("gate_pylon", "stone", s * 420.0, -3050.0, 0.0, 260.0, 60.0, 60.0)
        f.box("gate_cap", "black", s * 420.0, -3050.0, 260.0, 276.0, 76.0, 76.0)
        f.cyl("gate_lamp", "bulb_warm", s * 420.0, -3050.0, 276.0, 300.0, 12.0)
    f.box("gate_beam", "darkmetal", 0.0, -3050.0, 300.0, 330.0, 900.0, 24.0)
    f.box("gate_sign", "black", 0.0, -3050.0, 330.0, 400.0, 760.0, 10.0)
    f.text("gate_name", TRACK_NAME, 0.0, -3042.0, 365.0, 30.0, (255, 214, 140), yaw=90.0)
    f.light("gate_light", 0.0, -3050.0, 360.0, 35.0, 800.0, (255, 214, 140))
    f.box("kiosk_body", "white", -700.0, -2780.0, 0.0, 260.0, 260.0, 220.0)
    f.box("kiosk_glass", "glass", -568.0, -2780.0, 110.0, 220.0, 4.0, 160.0)
    f.box("kiosk_roof", "black", -700.0, -2780.0, 260.0, 284.0, 320.0, 280.0)
    f.text("kiosk_sign", "TICKETS", -560.0, -2780.0, 240.0, 20.0, (255, 236, 205), yaw=0.0)
    f.box("path_paddock", "pave", -675.0, -2500.0, -2.0, 6.0, 3550.0, 220.0)
    f.box("path_club", "pave", 1600.0, -2500.0, -2.0, 6.0, 1000.0, 220.0)
    for bx in (-1100.0, -300.0, 500.0):
        bollard(f, bx, -2360.0, 6.0)
    bump("gates", 1)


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


def build_planting(f, rng):
    """Palms in planters round the edges, shrubs along the fence, flower dots."""
    hd = SITE_D / 2.0 - 600.0
    for x in (-3000.0, -2250.0, 2250.0, 3000.0):
        palm_at(f, rng, x, hd - 120.0, 0.0)
    for (px, py) in ((-2500.0, -hd + 200.0), (-2500.0, hd - 200.0), (2500.0, hd - 200.0)):
        palm_at(f, rng, px, py, 0.0, scale=1.05)
    for x in (-3000.0, -2650.0, -2300.0):
        shrub_at(f, rng, x, -hd + 150.0, 0.0, scale=0.85)
        flower_dot(f, rng, x + 90.0, -hd + 260.0, 0.0)
    for qx, qy in ((-2850.0, -2350.0), (-2850.0, -2000.0), (-2850.0, -1650.0),
                   (2850.0, -2000.0), (2850.0, -1650.0)):
        shrub_at(f, rng, qx, qy, 0.0, scale=0.75)
    bump("planting beds", 1)


def pad(b, cx, cy, gz, foot, hw, hd):
    """The facility ground: grass apron, pad body, grass skin. Returns the pad top."""
    gx, gd = hw + 400.0, hd + 400.0                      # grass apron past the fence
    b.box("grass_soil", "soil", cx, cy, foot, gz + 5.0, 2 * gx, 2 * gd)
    b.box("grass_top", "grass", cx, cy, gz + 5.0, gz + 11.0, 2 * gx, 2 * gd)
    b.box("pad_body", "soil", cx, cy, foot, gz + 12.0, 2 * hw, 2 * hd)
    # a grass skin over the pad body (its top is pz; distinct from the apron top below it)
    b.box("pad_grass", "grass", cx, cy, gz + 12.0, gz + 14.0, 2 * hw, 2 * hd)
    return gz + 14.0


def try_block(b, clear, block, rng):
    """Try the block's centre as the facility site. Returns the centre or None."""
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
                          what=f"go-karts {block}"):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        pz = pad(local, cx, cy, gz, foot, hw, hd)
        f = Frame(local, cx, cy, pz, 0.0)
        build_track(f, rng)
        build_barriers(f, rng)
        build_pit(f, rng)
        place_karts(f, rng)
        build_grandstand(f, rng)
        build_clubhouse(f, rng)
        build_floodlights(f, rng)
        build_gate(f, rng)
        build_fence(f, rng)
        build_planting(f, rng)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"facility FAILED on {block}, nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 1400.0)
    b.merge(local)
    log(f"built {TRACK_NAME} + {CLUB_NAME} on {block} at ({cx:.0f}, {cy:.0f}, pad {pz:.0f})")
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
    built = None

    for block in EDGE_BLOCKS:
        rng = random.Random(OP.seed("pgkx-" + block))
        at = try_block(batch, clear, block, rng)
        if at is not None:
            built = (block, at[0], at[1])
            break
        SKIPPED.append(block)
    if built is None:
        log("ERROR: no edge-of-ring-3 block had room for the go-kart track "
            "(every block was tried; see the skip lines above)")

    batch.flush()
    if built is not None:
        log(f"facility built: 1/1 on {built[0]}")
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
