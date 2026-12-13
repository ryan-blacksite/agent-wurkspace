"""par_driving_range: a golf driving range and lounge on the outskirts (job 587 of the office swarm).

SWARM.md job row 587, word for word:
"| 587 | `par_driving_range` | A golf driving range and lounge on the outskirts: a two-level hitting
deck with bays, a target field, a rooftop bar, lights | `pdrx_` | `City/Paradise/DrivingRange` |  | open |"

Governing text (SWARM.md, "More utopia (573-592, Dec 13): add-only"): Ryan (Dec 13):
"Apartments can't be normal apartments... absurd amenities like lagunas/wave pools with beaches and water parks (that
the user can actually go on)... And everything beautiful!" Same rules as 550-569: additions only, your own prefix and
folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where that finds
nothing usable. Invented names, no people, no real brands, no browns on furniture, never Ryan's tower, never inside
another job's footprint, clear of every earlier hangout and paradise job's pieces. Every RULES.md pass holds
(bug pass, cleanup pass, photoreal bar, cross-check by another AI family). No final pass.

What it builds (label prefix pdrx_, folder City/Paradise/DrivingRange; existing materials and engine shapes only,
no new assets, nothing hidden, nothing removed except its own prefix):
- One "FAIRWAY HOUSE" range-and-lounge on the first fitting outer-edge ring 3 block tried in order: a 68 x 74 m
  site centred in its 90 m block (5 m+ inside the block line, so by construction off the avenues and cross
  streets, which run between blocks), traced dry land everywhere under it (spread at most 300 cm), clear of every
  existing building with `city_clear.Clearance`, and clear of the River Walk keep-out. A block with no land,
  water under it, or too much slope is logged and the next is tried.
- A two-level hitting deck (48 m wide, 10 bays per level facing the field): divider screens, turf mats, tees,
  ball trays with ball pyramids, stools, columns on the bay lines, a serviced back strip (check-in counter,
  ball dispenser, club rack, doors), and an external stair tower to the upper deck and the roof.
- A striped target field (46 m deep): mowed stripe bands, four target greens with flagsticks and rings, metre
  boards at honest distances, scattered range balls, tall netting on poles round the sides and far end, and
  four floodlight poles (two with real lights, two emissive only).
- A rooftop "SKY TEE BAR" on the deck roof: bar counter with stools and lit bottles, lounge sofas, dining
  tables with parasols, planters with palms, festoon strings, glass rails, and a lit fascia sign.
- A short-game green beside the deck (cups, flags, bench), a south entry gate with pylons and the lit name,
  a check-in kiosk, paved walks, a perimeter fence with a gate gap, palms in stone planters, shrubs and
  flower dots. No people, no brands, no browns.

Run in the live editor (PC session only):
    py "Scripts/par_driving_range.py"
Log: par_driving_range.txt next to this script. Safe to re-run: it destroys every pdrx_ actor first (after every
reused asset path has been loaded, so a missing asset stops the run before anything is destroyed) and then
rebuilds on the same block.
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

P = "pdrx_"
FOLDER = "City/Paradise/DrivingRange"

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
    "grass_b": [PD + "M_ParkX_Grass"],
    "asphalt": [GD + "M_Grid_Asphalt"],
    "paint": [GD + "MI_Grid_PaintWhite"],
    "pave": [PD + "MI_ParkX_Pave"],
    "stone": [PLZ + "M_PLZ_Stone"],
    "stonewhite": [BAY + "MI_Bay_StoneWhite"],
    "white": [PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "black": [PLZ + "M_PLZ_Black"],
    "blinds": [LX + "M_Lifex_Black"],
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
    "fabric_red": [SF + "M_SF_AwningRed"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "soil": [LX + "M_Lifex_Soil"],
    "bloom": [PD + "M_ParkX_Bloom"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "ball": [PLZ + "M_PLZ_White"],
}
MESHES = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
    "leaf": "/Game/Bay/ParkDetail/SM_ParkX_LeafA",
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

RANGE_NAME = "FAIRWAY HOUSE"
BAR_NAME = "SKY TEE BAR"
EDGE_BLOCKS = ["K-N9", "J-N9", "K-N8", "J-N8", "K-S9", "J-S9",
               "D-N9", "C-N9", "B-N9", "K-S10", "J-S10", "D-S10"]

SITE_W, SITE_D = 6800.0, 7400.0   # one facility's site, 68 x 74 m
APRON = 250.0                      # grass apron past the site edge
FLAT_TOL = 300.0                   # max traced ground spread under a site (cm)
WATER_TOL = 5.0
MAX_LIGHTS = 20

# Facility frame (origin at deck-front centre, +y toward the field; deck front fy = -600).
DECK_HW = 2400.0     # deck half width (48 m, 10 bays of 4.8 m)
DECK_BACK = -1700.0  # back wall
DECK_MID = -1350.0   # bays end / service strip starts
DECK_FRONT = -600.0  # open bay fronts
BAY_W = 480.0
FIELD_Y0 = -500.0    # field start line (paver band between deck and turf)
FIELD_Y1 = 4100.0    # far end of the turf
NET_X = 2600.0       # side nets
NET_Y1 = 4200.0      # far net
GREEN_X0, GREEN_X1 = -3200.0, -2550.0   # short-game green (west of the deck)
STAIR_X0, STAIR_X1 = 2500.0, 3050.0     # stair tower (east of the deck)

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


NO_SHADOW = ("glow", "bulb", "glass", "wire", "bloom", "flower")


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
            f.box("ctab_leg", "darkmetal", sx, sy, z0, z0 + 36.0, 6.0, 6.0)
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
        b.box("fest_wire", "blinds", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, dz), 1.0, 1.0, math.degrees(math.atan2(dy, dx)),
              -math.degrees(math.atan2(dz, hl)))
    for i, pt in enumerate(pts[1:-1]):
        b.cyl("fest_holder", "blinds", pt[0], pt[1], pt[2] - 0.25, 3.5, 1.2)
        b.ell("fest_bulb", "bulb_warm" if i % 3 else "bulb_amber", pt[0], pt[1], pt[2] - 7.0,
              3.6, 3.6, 5.0)
    bump("festoon spans")


# ------------------------------------------------------------------ deck levels
FL0_RISE = 40.0     # plinth: pad top to ground-deck floor
STOREY = 396.0      # floor to floor (360 clear + 36 slab)
ROOF_RISE = 756.0   # floor of ground deck to roof terrace


def build_bay_level(f, rng, floor, upper):
    """Ten hitting bays on one deck floor: dividers, mats, tees, ball trays with
    pyramids, stools. `floor` is the floor top; `upper` True adds the overlook rail
    at the back instead of the service counter side."""
    for k in range(10):
        bx = -DECK_HW + BAY_W * (k + 0.5)
        # divider screens between bays (11 lines shared: each bay builds its west screen)
        xw = -DECK_HW + BAY_W * k
        f.box("bay_screen", "glass", xw, -975.0, floor, floor + 150.0, 6.0, 700.0)
        f.box("bay_rail", "steel", xw, -975.0, floor + 150.0, floor + 158.0, 8.0, 700.0)
        f.box("bay_post", "darkmetal", xw, -1325.0, floor, floor + 160.0, 10.0, 10.0)
        f.box("bay_post_f", "darkmetal", xw, -625.0, floor, floor + 160.0, 10.0, 10.0)
        # turf mat, tee, tray, ball pyramid, stool
        f.box("bay_mat", "grass_b", bx, -900.0, floor, floor + 4.0, 160.0, 160.0)
        f.cyl("bay_tee", "ball", bx, -900.0, floor + 4.0, floor + 10.0, 1.0)
        f.ell("bay_ball_tee", "ball", bx, -900.0, floor + 12.0, 2.2, 2.2, 2.2)
        f.box("bay_tray", "blinds", bx, -1150.0, floor, floor + 10.0, 46.0, 32.0)
        for row, n, zz in ((0, 3, 12.0), (1, 2, 15.8), (2, 1, 19.6)):
            for j in range(n):
                f.ell("bay_ball", "ball", bx + (j - (n - 1) / 2.0) * 4.8, -1150.0 + row * 4.4,
                      floor + zz, 2.2, 2.2, 2.2)
        f.cyl("bay_stool_seat", "fabric_navy", bx, -1280.0, floor + 62.0, floor + 72.0, 24.0)
        f.cyl("bay_stool_post", "darkmetal", bx, -1280.0, floor, floor + 62.0, 3.5)
        bump("bays", 1)
    # east end screen closes the last bay
    f.box("bay_screen", "glass", DECK_HW, -975.0, floor, floor + 150.0, 6.0, 700.0)
    f.box("bay_rail", "steel", DECK_HW, -975.0, floor + 150.0, floor + 158.0, 8.0, 700.0)
    if upper:
        # overlook rail above the ground bays' back line so the lounge looks down
        f.box("bay_rail_top", "steel", 0.0, DECK_MID, floor, floor + 100.0, 2 * DECK_HW, 6.0)
        f.box("bay_rail_glass", "glass", 0.0, DECK_MID, floor + 12.0, floor + 96.0,
              2 * DECK_HW - 12.0, 3.0)


def build_service_strip(f, rng, floor):
    """Ground back strip: check-in counter, dispenser, club rack, doors, benches."""
    # check-in counter with stone top, LED strip, stools, bottle shelf behind
    f.box("svc_counter", "darkmetal", 0.0, -1525.0, floor, floor + 104.0, 1200.0, 70.0)
    f.box("svc_top", "stonewhite", 0.0, -1525.0, floor + 104.0, floor + 112.0, 1240.0, 96.0)
    f.box("svc_led", "bulb_warm", 0.0, -1488.0, floor + 94.0, floor + 100.0, 1200.0, 4.0)
    for k in range(4):
        sx = (-560.0, -240.0, 240.0, 560.0)[k]
        f.cyl("svc_stool_seat", "fabric_sage", sx, -1430.0, floor + 62.0, floor + 72.0, 24.0)
        f.cyl("svc_stool_post", "darkmetal", sx, -1430.0, floor, floor + 62.0, 3.5)
    f.box("svc_shelf", "darkmetal", 0.0, -1660.0, floor + 130.0, floor + 136.0, 1200.0, 30.0)
    for k in range(8):
        mk = "bottle" if k % 3 else "glass"
        f.cyl("svc_bottle", mk, -525.0 + k * 150.0, -1660.0, floor + 136.0, floor + 162.0, 4.6)
    # lit sign band on the back wall above the shelf (board proud of the wall, text proud of it)
    f.box("svc_sign_bg", "blinds", 0.0, -1684.0, floor + 200.0, floor + 260.0, 700.0, 4.0)
    f.text("svc_sign", "CHECK-IN", 0.0, -1681.0, floor + 230.0, 30.0, (255, 236, 205), yaw=90.0)
    # ball dispenser with glowing slot
    f.box("svc_disp", "darkmetal", 1050.0, -1525.0, floor, floor + 190.0, 120.0, 90.0)
    f.box("svc_disp_face", "steel", 1050.0, -1478.0, floor + 40.0, floor + 170.0, 100.0, 4.0)
    f.box("svc_slot", "glow_warm", 1050.0, -1475.0, floor + 60.0, floor + 80.0, 60.0, 3.0)
    f.text("svc_balls", "BALLS", 1050.0, -1472.0, floor + 150.0, 18.0, (255, 236, 205), yaw=90.0)
    # club rack: bar, eight shafts, heads
    f.box("svc_rack", "darkmetal", -1050.0, -1620.0, floor + 80.0, floor + 90.0, 500.0, 24.0)
    for k in range(8):
        cx = -1250.0 + k * 58.0
        f.cyl("svc_shaft", "steel", cx, -1620.0, floor, floor + 150.0, 1.6)
        f.box("svc_head", "darkmetal", cx, -1612.0, floor + 2.0, floor + 14.0, 10.0, 16.0)
    # back wall doors with fanlights (dark insets proud of the wall face, never cut in;
    # at bay-line midpoints so no pier runs through them)
    for dx in (-1680.0, 1680.0):
        f.box("svc_door", "darkmetal", dx, -1694.0, floor, floor + 210.0, 110.0, 6.0)
        f.box("svc_handle", "chrome", dx + 38.0, -1690.0, floor + 95.0, floor + 115.0, 4.0, 4.0)
        f.box("svc_fan", "glass", dx, -1696.0, floor + 220.0, floor + 280.0, 150.0, 4.0)
    bench(f, -720.0, -1560.0, floor, yaw=90.0)
    bench(f, 720.0, -1560.0, floor, yaw=270.0)
    f.light("svc_light", 0.0, -1525.0, floor + 300.0, 50.0, 1000.0)
    bump("service strips", 1)


def build_upper_lounge(f, rng, floor):
    """Upper back strip: sofas and tables overlooking the ground bays (no parasols:
    the roof slab is only 324 above this floor)."""
    sofa(f, -1500.0, -1525.0, floor, 90.0)
    coffee_table(f, -1500.0, -1330.0, floor)
    sofa(f, 1500.0, -1525.0, floor, 270.0)
    coffee_table(f, 1500.0, -1330.0, floor)
    sofa(f, 0.0, -1525.0, floor, 0.0)
    coffee_table(f, 0.0, -1330.0, floor)
    palm_at(f, rng, -2200.0, -1525.0, floor, scale=0.9)
    palm_at(f, rng, 2200.0, -1525.0, floor, scale=0.9)
    f.light("upr_light", 0.0, -1525.0, floor + 300.0, 45.0, 1000.0)
    bump("upper lounges", 1)


def build_deck_shell(f, rng, fl0, fl1, rf):
    """Plinth, slabs, columns, walls, fascia and signs of the two-level deck."""
    f.box("deck_plinth", "stone", 330.0, -1150.0, -40.0, 40.0, 5580.0, 1180.0)
    # mid and roof slabs with a stair opening at the tower bridge (x 2250..2430, y -900..-700).
    # The deck's east edge is DECK_HW + 30; the opening runs to it, so no east piece is needed.
    for (slab, z0, z1) in (("deck_mid", fl0 + 360.0, fl0 + 396.0), ("deck_roof", fl0 + 720.0, fl0 + 756.0)):
        fx0 = -DECK_HW - 30.0
        fy0, fy1 = DECK_BACK - 30.0, DECK_FRONT + 30.0
        ox0, ox1, oy0, oy1 = 2250.0, 2430.0, -900.0, -700.0
        f.box(slab, "concrete", (fx0 + ox0) / 2.0, -1150.0, z0, z1, ox0 - fx0, fy1 - fy0)
        f.box(slab, "concrete", (ox0 + ox1) / 2.0, (fy0 + oy0) / 2.0, z0, z1,
              ox1 - ox0, oy0 - fy0)
        f.box(slab, "concrete", (ox0 + ox1) / 2.0, (oy1 + fy1) / 2.0, z0, z1,
              ox1 - ox0, fy1 - oy1)
    # columns on the bay lines, front row and mid row, both storeys
    for k in range(11):
        xw = -DECK_HW + BAY_W * k
        for yy in (DECK_FRONT - 50.0, DECK_MID):
            f.box("deck_col", "darkmetal", xw, yy, fl0, fl0 + 360.0, 22.0, 22.0)
            f.box("deck_col", "darkmetal", xw, yy, fl1, fl1 + 324.0, 22.0, 22.0)
    # back wall: white piers with a lit glass band on each storey
    for (wz0, wz1, gz0, gz1) in ((fl0, fl0 + 360.0, fl0 + 120.0, fl0 + 300.0),
                                 (fl1, fl1 + 324.0, fl1 + 110.0, fl1 + 270.0)):
        for k in range(11):
            xw = -DECK_HW + BAY_W * k
            f.box("deck_pier", "white", xw, DECK_BACK, wz0, wz1, 30.0, 24.0)
        f.box("deck_wall_lo", "white", 0.0, DECK_BACK, wz0, gz0, 2 * DECK_HW, 24.0)
        f.box("deck_wall_hi", "white", 0.0, DECK_BACK, gz1, wz1, 2 * DECK_HW, 24.0)
        f.box("deck_glass", "glass", 0.0, DECK_BACK, gz0 + 2.0, gz1 - 2.0, 2 * DECK_HW, 4.0)
    # side walls: white with a glass strip; the east wall splits round the tower
    # bridge opening (y -900..-700) so the bridge walks through, not into a wall
    for sx in (-1.0, 1.0):
        for (wz0, wz1, gz0, gz1) in ((fl0, fl0 + 360.0, fl0 + 120.0, fl0 + 300.0),
                                     (fl1, fl1 + 324.0, fl1 + 110.0, fl1 + 270.0)):
            if sx < 0:
                f.box("deck_side_lo", "white", sx * DECK_HW, -1150.0, wz0, gz0, 24.0, 1100.0)
                f.box("deck_side_hi", "white", sx * DECK_HW, -1150.0, gz1, wz1, 24.0, 1100.0)
                f.box("deck_side_gl", "glass", sx * DECK_HW, -1150.0, gz0 + 2.0, gz1 - 2.0,
                      4.0, 1100.0)
            else:
                for (sy0, sy1) in ((-1700.0, -900.0), (-700.0, -600.0)):
                    syc, syd = (sy0 + sy1) / 2.0, sy1 - sy0
                    f.box("deck_side_lo", "white", sx * DECK_HW, syc, wz0, gz0, 24.0, syd)
                    f.box("deck_side_hi", "white", sx * DECK_HW, syc, gz1, wz1, 24.0, syd)
                    f.box("deck_side_gl", "glass", sx * DECK_HW, syc, gz0 + 2.0, gz1 - 2.0,
                          4.0, syd)
    # fascia with the lit name facing the field
    f.box("deck_fascia", "blinds", 0.0, DECK_FRONT + 34.0, rf, rf + 110.0, 2 * DECK_HW, 12.0)
    f.text("deck_name", RANGE_NAME, 0.0, DECK_FRONT + 42.0, rf + 55.0, 60.0,
           (255, 214, 140), yaw=90.0)
    f.box("deck_fascia_b", "blinds", 0.0, DECK_BACK - 34.0, rf, rf + 110.0, 1600.0, 12.0)
    f.text("deck_name_b", RANGE_NAME, 0.0, DECK_BACK - 42.0, rf + 55.0, 48.0,
           (255, 214, 140), yaw=270.0)
    bump("deck shells", 1)


def build_stair_tower(f, rng, fl0, fl1, rf):
    """External stair tower east of the deck: solid stepped masses, rails, landings,
    bridge plates into each level, walls with slit windows, cap and sign."""
    tx0, tx1 = STAIR_X0, STAIR_X1
    tyc, ty0, ty1 = -1150.0, -1700.0, -600.0
    # tower walls with slit windows (west wall leaves the bridge gaps at each level)
    for (wz0, wz1) in ((fl0, fl1), (fl1, rf)):
        f.box("stair_east", "white", tx1, tyc, wz0, wz1, 24.0, ty1 - ty0)
        f.box("stair_north", "white", (tx0 + tx1) / 2.0, ty1, wz0, wz1, tx1 - tx0, 24.0)
        f.box("stair_south", "white", (tx0 + tx1) / 2.0, ty0, wz0, wz1, tx1 - tx0, 24.0)
        # slit window as a dark inset proud of the outer face (never buried in the wall)
        f.box("stair_slit", "blinds", tx1 + 13.0, tyc, wz0 + 120.0, wz0 + 260.0, 2.0, 600.0)
    # west wall pieces around the two bridge openings (y -900..-700 at fl1 and rf)
    for (wz0, wz1) in ((fl0, fl1), (fl1, rf)):
        f.box("stair_west_s", "white", tx0, -1300.0, wz0, wz1, 24.0, 800.0)
        f.box("stair_west_n", "white", tx0, -650.0, wz0, wz1, 24.0, 100.0)
    # solid stepped flights (no sloped pieces: each tread sits on its own mass)
    for (base, top, n) in ((fl0, fl1, 12), (fl1, rf, 12)):
        rise = (top - base) / n
        for k in range(n):
            ty = -1550.0 + (k + 0.5) * 65.0
            f.box("stair_step", "stone", (tx0 + tx1) / 2.0, ty, base, base + (k + 1) * rise,
                  200.0, 65.0)
            f.box("stair_rail", "steel", tx0 + 40.0, ty, base + (k + 1) * rise,
                  base + (k + 1) * rise + 95.0, 6.0, 65.0)
            f.box("stair_rail_b", "steel", tx1 - 40.0, ty, base + (k + 1) * rise,
                  base + (k + 1) * rise + 95.0, 6.0, 65.0)
    # bridge plates into the deck at each upper level (tops 12 proud of the slabs)
    for bz in (fl1, rf):
        f.box("stair_bridge", "concrete", 2425.0, -800.0, bz, bz + 12.0, 350.0, 200.0)
        f.box("stair_bridge_rail", "steel", 2425.0, -700.0, bz + 12.0, bz + 112.0, 350.0, 6.0)
    f.box("stair_cap", "concrete", (tx0 + tx1) / 2.0, tyc, rf + 100.0, rf + 130.0,
          tx1 - tx0 + 60.0, ty1 - ty0 + 60.0)
    f.box("stair_sign_bg", "blinds", (tx0 + tx1) / 2.0, ty0 - 15.0, fl0 + 220.0, fl0 + 300.0,
          200.0, 4.0)
    f.text("stair_sign", "UP", (tx0 + tx1) / 2.0, ty0 - 18.0, fl0 + 260.0, 26.0,
           (255, 236, 205), yaw=270.0)
    f.light("stair_light", (tx0 + tx1) / 2.0, tyc, fl1 + 200.0, 35.0, 700.0)
    bump("stair towers", 1)


def build_roof_bar(f, rng, rf):
    """The rooftop SKY TEE BAR: counter, stools, bottle shelf, sofas, tables with
    parasols, planters, festoons, glass rails and the lit bar sign."""
    # bar counter at the back with stone top, LED strip, stools, bottle shelf
    f.box("bar_counter", "darkmetal", -600.0, -1450.0, rf, rf + 104.0, 900.0, 70.0)
    f.box("bar_top", "stonewhite", -600.0, -1450.0, rf + 104.0, rf + 112.0, 940.0, 96.0)
    f.box("bar_led", "bulb_warm", -600.0, -1413.0, rf + 94.0, rf + 100.0, 900.0, 4.0)
    for k in range(6):
        sx = -950.0 + k * 140.0
        f.cyl("bar_stool_seat", "fabric_navy", sx, -1360.0, rf + 62.0, rf + 72.0, 24.0)
        f.cyl("bar_stool_post", "steel", sx, -1360.0, rf, rf + 62.0, 3.5)
    for zi in (rf + 130.0, rf + 185.0):
        f.box("bar_shelf", "darkmetal", -600.0, -1640.0, zi, zi + 6.0, 900.0, 30.0)
        for k in range(9):
            mk = "bottle" if (k + int(zi)) % 3 else "glass"
            f.cyl("bar_bottle", mk, -960.0 + k * 90.0, -1640.0, zi + 6.0, zi + 32.0, 4.6)
    f.light("bar_light", -600.0, -1450.0, rf + 300.0, 50.0, 1000.0)
    # lounge and dining sets on the open terrace
    sofa(f, 900.0, -1400.0, rf, 180.0)
    coffee_table(f, 900.0, -1150.0, rf)
    sofa(f, 1700.0, -900.0, rf, 270.0)
    coffee_table(f, 1450.0, -900.0, rf)
    dining_table(f, -1400.0, -900.0, rf, "fabric_cream")
    dining_table(f, 300.0, -850.0, rf, "fabric_sage")
    bench(f, 1900.0, -1500.0, rf, yaw=180.0)
    palm_at(f, rng, -2150.0, -1500.0, rf, scale=0.9)
    palm_at(f, rng, 2150.0, -700.0, rf, scale=0.9)
    palm_at(f, rng, -2150.0, -700.0, rf, scale=0.85)
    # sign board facing the field on two posts, and festoons over the terrace
    for pxx in (250.0, 950.0):
        f.box("bar_sign_post", "darkmetal", pxx, DECK_FRONT + 34.0, rf + 110.0, rf + 200.0,
              10.0, 10.0)
    f.box("bar_sign", "blinds", 600.0, DECK_FRONT + 34.0, rf + 200.0, rf + 300.0, 900.0, 12.0)
    f.text("bar_name", BAR_NAME, 600.0, DECK_FRONT + 42.0, rf + 250.0, 40.0,
           (255, 214, 140), yaw=90.0)
    # festoon posts at the four wire ends so nothing floats
    for (fx, fy) in ((-2100.0, -700.0), (2100.0, -700.0), (-2100.0, -1400.0), (2100.0, -1400.0)):
        f.box("fest_post", "darkmetal", fx, fy, rf, rf + 360.0, 12.0, 12.0)
        f.cyl("fest_lamp", "bulb_warm", fx, fy, rf + 360.0, rf + 378.0, 8.0)
    wx0, wy0 = f.world(-2100.0, -700.0)
    wx1, wy1 = f.world(2100.0, -700.0)
    festoon(f.b, wx0, wy0, f.oz + rf + 340.0, wx1, wy1, f.oz + rf + 340.0)
    wx2, wy2 = f.world(-2100.0, -1400.0)
    wx3, wy3 = f.world(2100.0, -1400.0)
    festoon(f.b, wx2, wy2, f.oz + rf + 340.0, wx3, wy3, f.oz + rf + 340.0)
    f.light("bar_terrace", 0.0, -1050.0, rf + 300.0, 45.0, 1100.0)
    # a steel cap rail on the fascia doubles as the front parapet; glass rails
    # round the other terrace edges (set inside the slab edge, never overhanging)
    f.box("bar_rail_f", "steel", 0.0, DECK_FRONT + 34.0, rf + 110.0, rf + 118.0,
          2 * DECK_HW, 16.0)
    for sx in (-1.0, 1.0):
        # the east rail splits round the stair bridge landing (y -900..-700)
        segs = ((-1730.0, -570.0),) if sx < 0 else ((-1730.0, -900.0), (-694.0, -570.0))
        for (ry0, ry1) in segs:
            ryc, ryd = (ry0 + ry1) / 2.0, ry1 - ry0
            f.box("bar_rail_s", "steel", sx * 2424.0, ryc, rf, rf + 100.0, 6.0, ryd)
            f.box("bar_glass_s", "glass", sx * 2424.0, ryc, rf + 12.0, rf + 94.0, 3.0,
                  ryd - 12.0)
    f.box("bar_rail_b", "steel", 0.0, -1724.0, rf, rf + 100.0, 2 * DECK_HW + 60.0, 6.0)
    f.box("bar_glass_b", "glass", 0.0, -1724.0, rf + 12.0, rf + 94.0, 2 * DECK_HW + 48.0,
          3.0)
    bump("roof bars", 1)


# ------------------------------------------------------------------ field
def build_field(f, rng):
    """Striped turf, start line, target greens with flags, metre boards, balls."""
    # mowed stripes: alternate two greens in 300 cm bands, butted edge to edge.
    # The frame sits on the pad grass top, so turf 2..8 rides 2 proud of it.
    y = FIELD_Y0
    k = 0
    while y < FIELD_Y1:
        y1 = min(y + 300.0, FIELD_Y1)
        mk = "grass" if k % 2 == 0 else "grass_b"
        f.box("field_turf", mk, 0.0, (y + y1) / 2.0, 2.0, 8.0, 5000.0, y1 - y)
        y, k = y1, k + 1
    bump("turf bands", k)
    f.box("field_line", "paint", 0.0, FIELD_Y0, 8.0, 9.0, 5000.0, 12.0)
    # target greens: pale rings, flagstick, coloured pennant
    greens = [(-1200.0, 1300.0, 350.0, "fabric_red"), (1000.0, 2100.0, 420.0, "fabric_navy"),
              (-600.0, 2900.0, 380.0, "fabric_cream"), (1400.0, 3600.0, 450.0, "fabric_sage")]
    for (gx, gy, gr, flag) in greens:
        f.cyl("green_disc", "grass", gx, gy, 8.0, 12.0, gr)
        f.cyl("green_ring", "paint", gx, gy, 12.0, 13.0, gr - 40.0)
        f.cyl("green_cup", "blinds", gx, gy, 10.0, 13.0, 6.0)
        f.cyl("green_stick", "steel", gx, gy, 12.0, 260.0, 2.0)
        f.box("green_flag", flag, gx + 30.0, gy, 210.0, 250.0, 60.0, 2.0)
    bump("target greens", len(greens))
    # metre boards at honest distances from the deck front, facing the golfers
    for (my, label) in ((1000.0, "15 M"), (2000.0, "25 M"), (3000.0, "35 M"), (3900.0, "45 M")):
        f.box("dist_post", "darkmetal", -2250.0, my, 8.0, 120.0, 10.0, 10.0)
        f.box("dist_board", "blinds", -2250.0, my, 120.0, 180.0, 90.0, 6.0)
        f.text("dist_sign", label, -2250.0, my - 5.0, 150.0, 24.0, (255, 236, 205), yaw=270.0)
    bump("metre boards", 4)
    # scattered range balls resting on the turf
    for _ in range(48):
        f.ell("field_ball", "ball", rng.uniform(-2400.0, 2400.0),
              rng.uniform(FIELD_Y0 + 200.0, FIELD_Y1 - 100.0), 10.0, 2.2, 2.2, 2.2)
    bump("range balls", 48)


def build_nets(f, rng):
    """Tall netting round the field sides and far end: poles, cables, dark mesh."""
    for sx in (-1.0, 1.0):
        y = FIELD_Y0
        while y < NET_Y1:
            y1 = min(y + 1000.0, NET_Y1)
            py = (y + y1) / 2.0
            f.box("net_foot", "concrete", sx * NET_X, py, 0.0, 40.0, 130.0, 130.0)
            f.cyl("net_pole", "darkmetal", sx * NET_X, py, 0.0, 1800.0, 14.0)
            f.box("net_mesh", "blinds", sx * NET_X, py, 10.0, 1700.0, 2.0, y1 - y - 8.0)
            y = y1
        f.box("net_cable", "steel", sx * NET_X, (FIELD_Y0 + NET_Y1) / 2.0, 1700.0, 1712.0,
              6.0, NET_Y1 - FIELD_Y0)
    x = -NET_X
    while x < NET_X:
        x1 = min(x + 1000.0, NET_X)
        px = (x + x1) / 2.0
        f.box("net_foot", "concrete", px, NET_Y1, 0.0, 40.0, 130.0, 130.0)
        f.cyl("net_pole", "darkmetal", px, NET_Y1, 0.0, 1800.0, 14.0)
        f.box("net_mesh", "blinds", px, NET_Y1, 10.0, 1700.0, x1 - x - 8.0, 2.0)
        x = x1
    f.box("net_cable", "steel", 0.0, NET_Y1, 1700.0, 1712.0, 2 * NET_X, 6.0)
    for sx in (-1.0, 1.0):
        f.box("net_foot", "concrete", sx * NET_X, NET_Y1, 0.0, 40.0, 130.0, 130.0)
        f.cyl("net_pole", "darkmetal", sx * NET_X, NET_Y1, 0.0, 1800.0, 14.0)
    bump("net runs", 3)


def build_floodlights(f, rng):
    """Four floodlight poles round the field; two carry real lights, two are emissive."""
    spots = [(-2950.0, 400.0, True), (2950.0, 400.0, True),
             (-2950.0, 3700.0, False), (2950.0, 3700.0, False)]
    for (px, py, real) in spots:
        f.box("flood_foot", "concrete", px, py, 0.0, 40.0, 130.0, 130.0)
        f.cyl("flood_pole", "darkmetal", px, py, 0.0, 1400.0, 16.0)
        f.box("flood_bar", "darkmetal", px, py, 1360.0, 1400.0, 420.0, 24.0, yaw=30.0)
        for k in range(4):
            off = -150.0 + k * 100.0
            # panels sit on the bar (bottoms on its top face: no coplanar overlap)
            f.box("flood_panel", "glow_white", px + off * 0.866 - 8.0, py + off * 0.5 + 13.9,
                  1400.0, 1440.0, 80.0, 4.0, yaw=30.0)
        if real:
            f.light("flood_light", px, py, 1350.0, 60.0, 2600.0, (235, 242, 255))
    bump("floodlights", 4)


def build_short_game(f, rng):
    """Practice green west of the deck: turf, three cups with flags, bench, sign."""
    f.box("putt_base", "soil", (GREEN_X0 + GREEN_X1) / 2.0, -1100.0, 0.0, 6.0,
          GREEN_X1 - GREEN_X0, 1000.0)
    f.box("putt_turf", "grass", (GREEN_X0 + GREEN_X1) / 2.0, -1100.0, 6.0, 12.0,
          GREEN_X1 - GREEN_X0, 1000.0)
    for (hx, hy, flag) in ((-3100.0, -1400.0, "fabric_red"), (-2950.0, -1100.0, "fabric_navy"),
                           (-2800.0, -850.0, "fabric_sage")):
        f.cyl("putt_cup", "blinds", hx, hy, 10.0, 13.0, 6.0)
        f.cyl("putt_stick", "steel", hx, hy, 12.0, 200.0, 2.0)
        f.box("putt_flag", flag, hx + 24.0, hy, 160.0, 192.0, 48.0, 2.0)
    # sign and bench sit on the pad south of the green, facing it
    f.box("putt_sign_post", "darkmetal", -2620.0, -1700.0, 0.0, 120.0, 10.0, 10.0)
    f.box("putt_sign", "blinds", -2620.0, -1700.0, 120.0, 180.0, 200.0, 6.0)
    f.text("putt_name", "SHORT GAME", -2620.0, -1695.0, 150.0, 22.0, (255, 236, 205), yaw=90.0)
    bench(f, -2950.0, -1720.0, 2.0, yaw=0.0)
    bump("short-game greens", 1)


def build_gate(f, rng):
    """South entry: pylons with the lit name, check-in kiosk, paths, bollards."""
    f.box("path_gate", "pave", 0.0, -2400.0, -2.0, 6.0, 700.0, 500.0)
    f.box("path_deck", "pave", 0.0, -1980.0, -2.0, 6.0, 4800.0, 360.0)
    f.box("path_putt", "pave", -2850.0, -2050.0, -2.0, 6.0, 220.0, 900.0)
    for s in (-1.0, 1.0):
        f.box("gate_pylon", "stone", s * 420.0, -2550.0, 0.0, 260.0, 60.0, 60.0)
        f.box("gate_cap", "blinds", s * 420.0, -2550.0, 260.0, 276.0, 76.0, 76.0)
        f.cyl("gate_lamp", "bulb_warm", s * 420.0, -2550.0, 276.0, 300.0, 12.0)
    f.box("gate_beam", "darkmetal", 0.0, -2550.0, 300.0, 330.0, 900.0, 24.0)
    f.box("gate_sign", "blinds", 0.0, -2550.0, 330.0, 400.0, 760.0, 10.0)
    f.text("gate_name", RANGE_NAME, 0.0, -2542.0, 365.0, 30.0, (255, 214, 140), yaw=90.0)
    f.light("gate_light", 0.0, -2550.0, 360.0, 35.0, 800.0, (255, 214, 140))
    f.box("kiosk_body", "white", -1100.0, -2380.0, 0.0, 260.0, 260.0, 220.0)
    # glass band sunk 2 into the body so its outer face reads proud, never coplanar
    f.box("kiosk_glass", "glass", -971.0, -2380.0, 110.0, 220.0, 6.0, 160.0)
    f.box("kiosk_roof", "blinds", -1100.0, -2380.0, 260.0, 284.0, 320.0, 280.0)
    f.text("kiosk_sign", "CHECK-IN", -960.0, -2380.0, 240.0, 20.0, (255, 236, 205), yaw=0.0)
    for bx in (-700.0, 100.0, 700.0):
        bollard(f, bx, -2160.0, 6.0)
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
    for x in (-3000.0, -2250.0, 2250.0, 3000.0):
        palm_at(f, rng, x, 4400.0, 0.0)
    for (px, py) in ((-3100.0, 2000.0), (-3100.0, 3200.0), (3100.0, 2000.0), (3100.0, 3200.0),
                     (-1800.0, -2900.0), (1800.0, -2900.0)):
        palm_at(f, rng, px, py, 0.0, scale=1.05)
    for x in (-2000.0, -1650.0, -1300.0, 1300.0, 1650.0, 2000.0):
        shrub_at(f, rng, x, -3050.0, 0.0, scale=0.85)
        flower_dot(f, rng, x + 90.0, -2940.0, 0.0)
    for qx, qy in ((-3150.0, 800.0), (-3150.0, 1150.0), (3150.0, 800.0), (3150.0, 1150.0)):
        shrub_at(f, rng, qx, qy, 0.0, scale=0.75)
    bump("planting beds", 1)


def pad(b, cx, cy, gz, foot, hw, hd):
    """The facility ground: grass apron, pad body, grass skin. Returns the pad top."""
    gx, gd = hw + APRON, hd + APRON                     # grass apron past the fence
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
    gx, gd = hw + APRON, hd + APRON
    if (cx - gx < x0 + 500.0 or cx + gx > x1 - 500.0
            or cy - gd < y0 + 500.0 or cy + gd > y1 - 500.0):
        return None
    for qx, qy in ((cx - gx, cy - gd), (cx + gx, cy - gd), (cx - gx, cy + gd),
                   (cx + gx, cy + gd), (cx, cy)):
        if keepout(qx, qy):
            log(f"skip {block}: inside the River Walk keep-out")
            return None
    pts = [(cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd), (cx + hw, cy + hd),
           (cx, cy), (cx - hw, cy), (cx + hw, cy), (cx, cy - hd), (cx, cy + hd),
           (cx - 2600.0, cy + 3100.0), (cx + 2600.0, cy + 3100.0)]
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
    if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 2100.0,
                          what=f"driving range {block}"):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        pz = pad(local, cx, cy, gz, foot, hw, hd)
        # facility frame: deck front sits 1100 south of the site centre so the
        # field (to +4800) and gate (to -2600) both land inside the site
        f = Frame(local, cx, cy - 1100.0, pz, 0.0)
        fl0 = FL0_RISE
        fl1 = FL0_RISE + STOREY
        rf = FL0_RISE + ROOF_RISE
        build_deck_shell(f, rng, fl0, fl1, rf)
        build_bay_level(f, rng, fl0, False)
        build_bay_level(f, rng, fl1, True)
        build_service_strip(f, rng, fl0)
        build_upper_lounge(f, rng, fl1)
        build_stair_tower(f, rng, fl0, fl1, rf)
        build_roof_bar(f, rng, rf)
        build_field(f, rng)
        build_nets(f, rng)
        build_floodlights(f, rng)
        build_short_game(f, rng)
        build_gate(f, rng)
        build_fence(f, rng)
        build_planting(f, rng)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"facility FAILED on {block}, nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 2100.0)
    b.merge(local)
    log(f"built {RANGE_NAME} + {BAR_NAME} on {block} at ({cx:.0f}, {cy:.0f}, pad {pz:.0f})")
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
        rng = random.Random(OP.seed("pdrx-" + block))
        at = try_block(batch, clear, block, rng)
        if at is not None:
            built = (block, at[0], at[1])
            break
        SKIPPED.append(block)
    if built is None:
        log("ERROR: no edge-of-ring-3 block had room for the driving range "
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
