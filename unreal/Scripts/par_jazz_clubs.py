"""par_jazz_clubs: Jazz and piano clubs in Old Town, Uptown and the Arts District (job 550).

SWARM.md job row 550, word for word:
"| 550 | `par_jazz_clubs` | Jazz and piano clubs in Old Town, Uptown and the Arts District: a low stage, a grand piano, velvet booths, a long bar, warm lamps, a street-side terrace | `pjzx_` | `City/Paradise/JazzClubs` |  | open |"

Governing text (SWARM.md, "Utopia nights out (550-569, Dec 13)" and the utopia rule): add-only,
your own prefix and folder, `city_clear.Clearance` before every piece, stand on
`clear.ground(x, y)`, and where that finds nothing usable skip the spot and log it. Invented
names, no people, no real brands, no browns on furniture, never Ryan's tower, never inside
another job's footprint, and keep clear of every earlier paradise and hangout job's pieces
(read their prefixes at run time). 551, 562 and 569 sit on sand only and never cut a beach
from 318-323. Every RULES.md pass holds (bug pass, cleanup pass, photoreal bar, cross-check
by another AI family). No final pass.

What it builds (label prefix pjzx_, folder City/Paradise/JazzClubs; existing materials and
engine shapes only, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to three jazz clubs, one per district area (tried in order: oldtown ring-2 blocks,
  uptown ring-1 "north" blocks, arts ring-1 "west" blocks), on the first block whose
  interior fits a clear 42 x 42 m site (flat traced land, clear of buildings, clear of the
  River Walk keep-out, never in bay water).
- Each club: a stone pad with a kerb ring and grass apron; a low hall (cream render end
  walls, dark rear wall, full-height glass front with slim black mullions, deep roof slab
  with a lit name band); a low stage with a black grand piano and a mic stand under a warm
  spot; a long bar with a lit back-bar and bottles, glass shelves and stools; two velvet
  booths (deep green / navy cloth, no browns) with stone tables, candles and pendants; a
  street-side terrace with cafe sets, parasols, planters, bollards and festoon lights; and
  a lit blade sign carrying the club's invented name. Repeated parts are instanced (one ISM
  actor per part); lights cast no shadows. No people, no real brands.

Run in the live editor (PC session only, after the districts it sits between):
    py "Scripts/par_jazz_clubs.py"
Log: par_jazz_clubs.txt next to this script. Safe to re-run: it destroys every pjzx_ actor first.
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

P = "pjzx_"
FOLDER = "City/Paradise/JazzClubs"

LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
MATS = {
    "grass": [PD + "MI_ParkX_Grass"],
    "pave": [PD + "MI_ParkX_Pave"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "field": [LX + "M_Lifex_PaverField", PD + "MI_ParkX_Pave"],
    "stone": [PLZ + "M_PLZ_Stone", RB + "M_RB_PathGranite"],
    "stone_white": [PLZ + "M_PLZ_White"],
    "pale": [SF + "M_SF_PaleStone"],
    "concrete": [PLZ + "M_PLZ_Concrete", SF + "M_SF_Concrete"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "dark_metal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass", SF + "M_SF_GlassUpper"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "glow_warm": [SG + "M_SGN_GlowWarm", SF + "M_SF_DrumGlow"],
    "glow_white": [SG + "M_SGN_GlowWhite"],
    "wire": [LX + "M_Lifex_Black", LX + "M_Lifex_Wire"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_sage": [LX + "M_Lifex_UmbSage"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "velvet_green": [SF + "M_SF_ClothC", SF + "M_SF_PlasterSage"],
    "velvet_navy": [SF + "M_SF_PlasterNavy", SF + "M_SF_ClothA"],
    "velvet_plum": [SF + "M_SF_ClothB"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_Shrub"],
    "bloom": [PD + "M_ParkX_Bloom"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "candle": [LX + "M_Lifex_Candle"],
    "counter_glow": [LX + "M_Lifex_CounterGlow", SG + "M_SGN_GlowWarm"],
}

CLUB_NAMES = ["The Velvet Reed", "Brass & Moon", "The Indigo Key",
              "Satin Syncopation", "The Gilded Reed", "Nocturne House"]
CLUB_STEMS = ["Velvet", "Indigo", "Satin", "Gilded", "Nocturne", "Moonlit",
              "Crescent", "Ebony", "Ivory", "Cadence"]
CLUB_TAILS = ["Reed Room", "Key Club", "Syncopation Hall", "Note Room", "Blue Hour", "After Hours"]

DISTRICT_ORDER = [("oldtown", "oldtown"), ("uptown", "north"), ("arts", "west")]
SITE_HALF = 2100.0
FLAT_TOL = 600.0
WATER_TOL = 5.0
MAX_CLUBS = 3
MAX_LIGHTS = 12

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
    """Existing materials only, first choice first. A missing key stops the run before
    anything is destroyed (RULES.md checklist item 8)."""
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
    log(f"materials: {len(M)} existing assets loaded, none created")


class Names:
    """Invented names that never run dry and never repeat (seeded, so a re-run matches)."""

    def __init__(self, pool, stems, tag):
        self.pool = list(pool)
        random.Random(OP.seed(tag + "-names")).shuffle(self.pool)
        self.stems = list(stems)
        self.rng = random.Random(OP.seed(tag + "-more"))
        self.used = set()

    def pop(self):
        while self.pool:
            n = self.pool.pop()
            if n not in self.used:
                self.used.add(n)
                return n
        for _ in range(1000):
            n = f"The {self.rng.choice(self.stems)} {self.rng.choice(CLUB_TAILS)}"
            if n not in self.used:
                self.used.add(n)
                return n
        raise RuntimeError("no free name")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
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
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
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


NO_SHADOW = ("glow", "bulb", "glass", "wire", "bloom", "flower", "candle", "counter")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A club builds into its own Batch, merged only
    when the whole club succeeds."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in MATS:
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
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1]}", mesh, M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces."""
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
    """A local frame: lx forward, ly left, z up from oz. Parts take z0..z1 (heights above
    the frame) unless *c (a centre height). World pieces are axis-aligned to the frame yaw."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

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


# ------------------------------------------------------------------ small parts
def parasol(f, lx, ly, z0, h=240.0, mk="fabric_cream"):
    """A dining parasol: a black pole, four sloped fabric panels and a brass finial."""
    f.cyl("par_pole", "black", lx, ly, z0, z0 + h, 2.5)
    for k in range(4):
        a = k * 90.0
        cx, cy = rel(lx, ly, a, 70.0, 0.0)
        # each panel a hair above the last: four coplanar panels flicker at the centre
        f.boxc("par_panel", mk, cx, cy, h - 8.0 + k * 0.12, 150.0, 200.0, 2.0, yaw=a, pitch=-12.0)
    f.cyl("par_finial", "brass", lx, ly, z0 + h, z0 + h + 14.0, 3.0)
    bump("parasols")


def planter(f, rng, lx, ly, z0):
    """A round stone planter with soil, a clipped shrub and a ring of flowers."""
    f.cyl("pl_plinth", "stone", lx, ly, z0 - 2.0, z0 + 8.0, 44.0)
    f.cyl("pl_body", "planter", lx, ly, z0 + 8.0, z0 + 62.0, 38.0)
    f.cyl("pl_lip", "planter", lx, ly, z0 + 62.0, z0 + 70.0, 42.0)
    f.cyl("pl_soil", "soil", lx, ly, z0 + 70.0, z0 + 72.0, 34.0)
    f.ell("pl_shrub", "shrub", lx, ly, z0 + 100.0, 34.0, 34.0, 28.0)
    for k in range(6):
        x, y = rel(lx, ly, k * 60.0, 26.0, 0.0)
        f.ell("pl_flower", rng.choice(("flower_white", "flower_red", "flower_gold", "bloom")), x, y,
              z0 + 75.0, 7.0, 7.0, 5.0)
    bump("planters")


def bollard(f, lx, ly, z0):
    """A slim black path bollard with a brass band and a warm glowing head under a cap."""
    f.box("boll_base", "black", lx, ly, z0 - 1.0, z0 + 2.0, 18.0, 18.0)
    f.cyl("boll_pole", "black", lx, ly, z0, z0 + 66.0, 5.5)
    f.cyl("boll_band", "brass", lx, ly, z0 + 62.0, z0 + 68.0, 6.5)
    f.cyl("boll_glass", "bulb_warm", lx, ly, z0 + 67.5, z0 + 84.0, 5.0)
    f.cyl("boll_cap", "black", lx, ly, z0 + 83.5, z0 + 90.0, 7.0)
    bump("bollards")


def festoon(b, x0, y0, z0, x1, y1, z1, sag=70.0, step=260.0):
    """A sagging wire with warm bulbs between two points (above head height)."""
    ln = math.hypot(x1 - x0, y1 - y0)
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        hl = math.hypot(dx, dy)
        if hl < 0.5:
            continue
        b.box("fest_wire", "wire", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, dz), 1.0, 1.0, math.degrees(math.atan2(dy, dx)),
              -math.degrees(math.atan2(dz, hl)))
    for i, p in enumerate(pts[1:-1]):
        b.cyl("fest_holder", "black", p[0], p[1], p[2] - 2.0, p[2] + 1.5, 1.2)
        b.ell("fest_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 7.0, 3.6, 3.6, 5.0)
    bump("festoon spans")


def cafe_set(f, lx, ly, z0, rng, yaw=0.0, umbrella=True):
    """A small round cafe table for two or three with chairs, glasses and a candle."""
    tf = f.sub(lx, ly, yaw, z0)
    tf.cyl("cafe_base", "black", 0.0, 0.0, -2.0, 68.0, 5.0)
    tf.cyl("cafe_foot", "black", 0.0, 0.0, -2.0, 2.0, 30.0)
    tf.cyl("cafe_top", "stone_white", 0.0, 0.0, 68.0, 72.0, 48.0)
    tf.cyl("cafe_rim", "brass", 0.0, 0.0, 66.0, 69.0, 49.0)
    for k in range(3):
        a = k * 120.0 + 30.0
        px, py = rel(0.0, 0.0, a, 92.0, 0.0)
        tf.boxc("cafe_seat", "dark_metal", px, py, 45.0, 42.0, 42.0, 5.0, yaw=a)
        tf.boxc("cafe_back", "dark_metal", px, py, 80.0, 42.0, 5.0, 50.0, yaw=a)
        for sx in (-15.0, 15.0):
            ex, ey = rel(px, py, a, 0.0, sx)
            tf.box("cafe_leg", "black", ex, ey, -2.0, 45.0, 4.0, 4.0)
    tf.cyl("cafe_glass", "glass", 12.0, 6.0, 72.0, 83.0, 3.2)
    tf.cyl("cafe_glass2", "glass", -14.0, -4.0, 72.0, 82.0, 3.2)
    tf.cyl("cafe_candle", "candle", 0.0, 14.0, 72.0, 84.0, 3.0)
    tf.ell("cafe_flame", "bulb_warm", 0.0, 14.0, 87.0, 2.0, 2.0, 3.0)
    if umbrella:
        tf.cyl("cafe_umb_pole", "black", 0.0, 0.0, 72.0, 300.0, 2.2)
        for k in range(4):
            a = k * 90.0
            cx, cy = rel(0.0, 0.0, a, 62.0, 0.0)
            tf.boxc("cafe_umb_panel", rng.choice(("fabric_cream", "fabric_navy", "fabric_sage")),
                    cx, cy, 288.0 + k * 0.12, 132.0, 180.0, 2.0, yaw=a, pitch=-12.0)
        tf.cyl("cafe_umb_finial", "brass", 0.0, 0.0, 300.0, 312.0, 3.0)
    bump("cafe sets")


def booth(f, lx, ly, z0, yaw, velvet):
    """A velvet booth: a cloth banquette U round a stone table, with a warm pendant above."""
    bf = f.sub(lx, ly, yaw, z0)
    W, D = 260.0, 150.0
    bf.box("booth_back", velvet, 0.0, -D / 2.0, -2.0, 110.0, W, 24.0)
    # back cushions split into three so the long face never reads as one flat slab
    for i in (-1.0, 0.0, 1.0):
        bf.box("booth_cushion", velvet, i * (W / 3.0), -D / 2.0 + 14.0, 30.0, 96.0, W / 3.0 - 12.0, 6.0)
    bf.box("booth_back_top", "dark_metal", 0.0, -D / 2.0, 110.0, 118.0, W, 28.0)
    for sx in (-1.0, 1.0):
        bf.box("booth_side", velvet, sx * (W / 2.0 - 12.0), 20.0, -2.0, 100.0, 24.0, D - 24.0)
    bf.box("booth_seat", velvet, 0.0, -10.0, 40.0, 52.0, W - 48.0, D - 60.0)
    bf.box("booth_table", "stone_white", 0.0, 45.0, 70.0, 75.0, 150.0, 70.0)
    bf.box("booth_ped", "black", 0.0, 45.0, -2.0, 70.0, 10.0, 10.0)
    bf.cyl("booth_candle", "candle", -30.0, 45.0, 75.0, 88.0, 3.0)
    bf.ell("booth_flame", "bulb_warm", -30.0, 45.0, 91.0, 2.0, 2.0, 3.0)
    bf.cyl("booth_glass", "glass", 30.0, 45.0, 75.0, 86.0, 3.2)
    bf.cyl("booth_glass2", "glass", 52.0, 30.0, 75.0, 85.0, 3.2)
    bf.cyl("booth_cord", "black", 0.0, 10.0, 296.0, 424.0, 1.2)
    bf.cyl("booth_shade", "brass", 0.0, 10.0, 272.0, 300.0, 22.0)
    bf.ell("booth_bulb", "bulb_warm", 0.0, 10.0, 268.0, 4.0, 4.0, 6.0)
    bump("booths")


def grand_piano(f, lx, ly, z0, yaw=0.0):
    """A black grand piano on a low riser: body, raised lid, keys, legs, bench. No people."""
    pf = f.sub(lx, ly, yaw, z0)
    pf.box("piano_riser", "dark_metal", 0.0, 0.0, -2.0, 12.0, 420.0, 360.0)
    pf.box("piano_riser_top", "black", 0.0, 0.0, 12.0, 15.0, 412.0, 352.0)
    H = 15.0  # heights below are relative to the riser top
    pf.box("piano_body", "black", -20.0, 0.0, H + 47.0, H + 77.0, 220.0, 150.0)
    pf.ell("piano_bout", "black", -120.0, 0.0, H + 62.0, 60.0, 75.0, 15.0)
    # raised lid: a thin slab tilted open over the body, held by a prop stick
    pf.box("piano_lid", "black", -30.0, 0.0, H + 105.0, H + 110.0, 230.0, 150.0, pitch=24.0)
    pf.rod("piano_stick", "brass", -60.0, 40.0, H + 90.0, 46.0, 1.6, pitch=55.0)
    pf.box("piano_keys", "stone_white", 105.0, 0.0, H + 47.0, H + 53.0, 30.0, 120.0)
    for i in range(8):
        pf.box("piano_key_b", "black", 112.0, -52.0 + i * 15.0, H + 53.0, H + 57.0, 14.0, 6.0)
    for sx, sy in ((-90.0, -60.0), (-90.0, 60.0), (80.0, 0.0)):
        pf.cyl("piano_leg", "black", sx, sy, H + 0.0, H + 47.0, 4.5)
    for sx, sy in ((-90.0, -60.0), (-90.0, 60.0), (80.0, 0.0)):
        pf.cyl("piano_cup", "brass", sx, sy, H - 3.0, H + 1.0, 7.0)
    pf.box("piano_bench", "velvet_navy", 170.0, 0.0, H + 25.0, H + 33.0, 70.0, 34.0)
    for sx in (-26.0, 26.0):
        pf.box("piano_bench_leg", "black", 170.0 + sx, 0.0, H + 0.0, H + 25.0, 4.0, 30.0)
    bump("grand pianos")


def mic_stand(f, lx, ly, z0):
    """A mic stand beside the piano: a weighted base, a slim pole, a boom and a mic."""
    f.cyl("mic_base", "black", lx, ly, z0 - 2.0, z0 + 4.0, 20.0)
    f.cyl("mic_pole", "steel", lx, ly, z0 + 4.0, z0 + 150.0, 1.8)
    f.rod("mic_boom", "steel", lx, ly, z0 + 148.0, 70.0, 1.5, yaw=35.0, pitch=28.0)
    bx, by = rel(lx, ly, 35.0, 62.0, 0.0)
    f.ell("mic_head", "black", bx, by, z0 + 182.0, 5.0, 5.0, 8.0)
    f.cyl("mic_band", "brass", bx, by, z0 + 176.0, z0 + 182.0, 5.5)
    bump("mic stands")


def club_bar(f, lx, ly, z0, yaw=0.0):
    """The long bar: a counter with a brass foot rail, a lit back-bar with bottles,
    glass shelves, bar stools and two warm pendants."""
    bf = f.sub(lx, ly, yaw, z0)
    W = 560.0
    bf.box("bar_front", "black", 0.0, 0.0, -2.0, 108.0, W, 60.0)
    bf.box("bar_face_panel", "dark_metal", 0.0, 30.5, 10.0, 96.0, W - 40.0, 2.0)
    bf.box("bar_top", "stone_white", 0.0, 0.0, 108.0, 114.0, W + 20.0, 90.0)
    bf.box("bar_rail", "brass", 0.0, 48.0, 18.0, 24.0, W - 20.0, 4.0)
    bf.box("bar_back", "black", 0.0, -260.0, -2.0, 260.0, W, 30.0)
    bf.box("bar_back_glow", "counter_glow", 0.0, -243.0, 30.0, 240.0, W - 60.0, 1.5)
    for sz in (90.0, 160.0):
        bf.box("bar_shelf", "glass", 0.0, -240.0, sz, sz + 3.0, W - 80.0, 16.0)
    rng_b = random.Random(7)
    for i in range(20):
        bx = -W / 2.0 + 60.0 + i * ((W - 120.0) / 19.0)
        bf.cyl("bar_bottle", "bottle", bx, -240.0, 93.0 if i % 2 else 163.0,
               (105.0 if i % 2 else 175.0) + rng_b.choice((0.0, 4.0, 8.0)), 4.5)
    for i in range(6):
        sx = -W / 2.0 + 80.0 + i * ((W - 160.0) / 5.0)
        bf.cyl("bar_stool", "dark_metal", sx, 110.0, 58.0, 64.0, 17.0)
        bf.cyl("bar_stool_stem", "black", sx, 110.0, -2.0, 58.0, 2.6)
        bf.cyl("bar_stool_foot", "steel", sx, 110.0, 12.0, 15.0, 14.0)
    for sx in (-160.0, 160.0):
        bf.cyl("bar_cord", "black", sx, 0.0, 296.0, 424.0, 1.2)
        bf.cyl("bar_shade", "brass", sx, 0.0, 272.0, 300.0, 26.0)
        bf.ell("bar_bulb", "bulb_warm", sx, 0.0, 268.0, 4.5, 4.5, 6.5)
    bump("bars")


def blade_sign(f, lx, ly, z0, club_name):
    """A lit blade sign at the terrace corner: a post, a glow-faced board, the club name."""
    sf = f.sub(lx, ly, 0.0, z0)
    sf.box("blade_post", "black", 0.0, 0.0, -2.0, 340.0, 12.0, 12.0)
    sf.box("blade_cap", "brass", 0.0, 0.0, 340.0, 348.0, 16.0, 16.0)
    sf.box("blade_board", "black", 0.0, 60.0, 220.0, 320.0, 10.0, 150.0)
    sf.box("blade_face_a", "glow_warm", 5.5, 60.0, 228.0, 312.0, 1.0, 138.0)
    sf.box("blade_face_b", "glow_warm", -5.5, 60.0, 228.0, 312.0, 1.0, 138.0)
    sf.text("blade_name", club_name, 7.5, 60.0, 270.0, 13.0, (60, 38, 14), yaw=0.0)
    bump("blade signs")


def host_stand(f, lx, ly, z0, yaw=0.0):
    """A small host stand at the terrace entry: a lectern, a lamp and a rope line."""
    hf = f.sub(lx, ly, yaw, z0)
    hf.box("host_body", "black", 0.0, 0.0, -2.0, 112.0, 60.0, 50.0)
    hf.box("host_top", "stone_white", 0.0, 0.0, 112.0, 117.0, 66.0, 56.0)
    hf.cyl("host_lamp", "brass", 0.0, 0.0, 117.0, 150.0, 1.8)
    hf.ell("host_glow", "bulb_warm", 0.0, 0.0, 153.0, 4.0, 4.0, 5.0)
    for sx in (-120.0, 120.0):
        hf.cyl("host_post", "brass", sx, 90.0, -2.0, 96.0, 3.0)
        hf.ell("host_knob", "brass", sx, 90.0, 98.0, 4.5, 4.5, 4.5)
    hf.rod("host_rope", "velvet_plum", 0.0, 90.0, 88.0, 240.0, 2.5, yaw=90.0, pitch=8.0)
    bump("host stands")


# ------------------------------------------------------------------ one club
def hall(b, cx, cy, pz, club_name, rng):
    """The low hall: stage and piano west, long bar east, velvet booths on the back wall."""
    f = Frame(b, cx, cy, pz, 0.0)
    W, D, H = 2200.0, 1400.0, 460.0
    f.box("hall_floor", "stone", 0.0, 0.0, -6.0, 0.5, W + 120.0, D + 120.0)
    f.box("hall_floor_in", "concrete", 0.0, 0.0, 0.5, 4.5, W, D)
    # rug under the booth tables, half a cm above the floor so nothing flickers
    f.box("hall_rug", "velvet_plum", 100.0, -380.0, 5.0, 6.0, 900.0, 420.0)
    f.box("hall_roof", "concrete", 0.0, 0.0, H, H + 36.0, W + 160.0, D + 160.0)
    f.box("hall_roof_edge", "black", 0.0, 0.0, H - 26.0, H, W + 164.0, D + 164.0)
    f.box("hall_fascia", "black", 0.0, D / 2.0 + 76.0, H - 78.0, H - 26.0, W - 200.0, 6.0)
    f.box("hall_band", "glow_warm", 0.0, D / 2.0 + 79.5, H - 70.0, H - 34.0, W - 280.0, 1.5)
    f.text("hall_name", club_name, 0.0, D / 2.0 + 84.0, H - 52.0, 20.0, (66, 40, 14), yaw=90.0)
    # cream render end walls with a brass cap; glass long sides with slim black mullions
    for sx in (-1.0, 1.0):
        f.box("hall_end", "stone_white", sx * (W / 2.0 - 30.0), 0.0, 4.0, H - 26.0, 60.0, D)
        f.box("hall_end_cap", "brass", sx * (W / 2.0 - 30.0), 0.0, H - 40.0, H - 26.0, 64.0, D + 4.0)
    for sy in (-1.0, 1.0):
        f.box("hall_glass", "glass", 0.0, sy * (D / 2.0 - 4.0), 4.0, H - 26.0, W - 120.0, 3.0)
        f.box("hall_sill", "black", 0.0, sy * (D / 2.0 - 4.0), 4.0, 22.0, W - 120.0, 8.0)
        f.box("hall_head", "black", 0.0, sy * (D / 2.0 - 4.0), H - 44.0, H - 26.0, W - 120.0, 8.0)
        # interior glow plane just inside the glass so the room reads warm at night
        f.box("hall_glow", "counter_glow", 0.0, sy * (D / 2.0 - 40.0), 40.0, 320.0, W - 200.0, 1.5)
        n = 10
        for i in range(n + 1):
            mx = -W / 2.0 + 60.0 + i * ((W - 120.0) / n)
            f.box("hall_mull", "black", mx, sy * (D / 2.0 - 4.0), 22.0, H - 44.0, 10.0, 8.0)
    # entry doors centred on the front glass
    f.box("hall_door_l", "glass", -90.0, D / 2.0 - 4.0, 4.0, 300.0, 84.0, 3.0)
    f.box("hall_door_r", "glass", 90.0, D / 2.0 - 4.0, 4.0, 300.0, 84.0, 3.0)
    f.box("hall_door_frame", "brass", 0.0, D / 2.0 - 4.0, 4.0, 306.0, 8.0, 8.0)
    for dx in (-180.0, 180.0):
        f.box("hall_pull", "brass", dx, D / 2.0 + 4.0, 120.0, 220.0, 4.0, 4.0)
    # the low stage on the west end: platform, slatted backdrop, piano, mic stand
    f.box("stage_floor", "dark_metal", -750.0, 0.0, 4.0, 48.0, 620.0, 900.0)
    f.box("stage_edge", "brass", -440.0, 0.0, 4.0, 48.0, 6.0, 900.0)
    for i in range(9):
        f.box("stage_slat", "black", -1030.0, -400.0 + i * 100.0, 48.0, 340.0, 10.0, 14.0)
    f.box("stage_glow", "counter_glow", -1028.0, 0.0, 120.0, 200.0, 1.5, 780.0)
    grand_piano(f, -740.0, 0.0, 48.0, yaw=90.0)
    mic_stand(f, -520.0, 300.0, 48.0)
    # the long bar on the east end
    club_bar(f, 700.0, -280.0, 4.0, yaw=0.0)
    # two velvet booths along the back wall, clear of the stage (west) and the bar (east)
    velvets = ["velvet_green", "velvet_navy", "velvet_plum"]
    rng.shuffle(velvets)
    for i, vx in enumerate((-260.0, 120.0)):
        booth(f, vx, -430.0, 4.0, yaw=0.0, velvet=velvets[i % 3])
    # two cafe tables near the front glass
    cafe_set(f, -350.0, 380.0, 4.0, rng, yaw=15.0, umbrella=False)
    cafe_set(f, 200.0, 400.0, 4.0, rng, yaw=-12.0, umbrella=False)
    # two real lights: a spot over the stage, one over the bar (the rest is emissive)
    b.light("hall_light_stage", cx - 740.0, cy, pz + 400.0, 260.0, 900.0, (255, 205, 150))
    b.light("hall_light_bar", cx + 700.0, cy - 280.0, pz + 400.0, 220.0, 900.0, (255, 205, 150))
    bump("halls")


def terrace(b, cx, cy, pz, rng):
    """The street-side terrace south of the hall: cafe sets, parasols, planters,
    bollards, festoon lights and a host stand."""
    f = Frame(b, cx, cy, pz, 0.0)
    f.box("ter_stone", "stone", 0.0, 1250.0, -2.0, 4.0, 2600.0, 700.0)
    f.box("ter_band", "field", 0.0, 1250.0, 4.0, 7.0, 2600.0, 100.0)
    cafe_set(f, -800.0, 1250.0, 7.0, rng, yaw=8.0, umbrella=True)
    cafe_set(f, -80.0, 1250.0, 7.0, rng, yaw=-6.0, umbrella=True)
    cafe_set(f, 640.0, 1250.0, 7.0, rng, yaw=5.0, umbrella=(rng.random() < 0.5))
    parasol(f, 1050.0, 1250.0, 7.0, mk="fabric_navy")
    for px, py in ((-1250.0, 980.0), (1250.0, 980.0), (-1250.0, 1520.0), (1250.0, 1520.0)):
        planter(f, rng, px, py, 4.0)
    for px in (-600.0, 0.0, 600.0):
        bollard(f, px, 1560.0, 4.0)
    host_stand(f, -1150.0, 1250.0, 7.0, yaw=90.0)
    posts = []
    for px, py in ((-1270.0, 970.0), (1270.0, 970.0), (-1270.0, 1530.0), (1270.0, 1530.0)):
        f.cyl("ter_post", "black", px, py, 3.0, 465.0, 3.5)
        f.cyl("ter_cap", "brass", px, py, 461.0, 467.0, 5.0)
        posts.append((cx + px, cy + py, pz + 465.0))
    bump("terrace posts", 4)
    festoon(b, posts[0][0], posts[0][1], posts[0][2], posts[1][0], posts[1][1], posts[1][2])
    festoon(b, posts[2][0], posts[2][1], posts[2][2], posts[3][0], posts[3][1], posts[3][2])
    b.light("ter_light", cx, cy + 1250.0, pz + 320.0, 200.0, 1100.0, (255, 205, 150))
    bump("terraces")


def build_club(b, cx, cy, pz, club_name, rng):
    """The whole club on its pad frame (axis-aligned, centre cx, cy, pad top pz)."""
    f = Frame(b, cx, cy, pz, 0.0)
    hall(b, cx, cy - 350.0, pz, club_name, rng)
    terrace(b, cx, cy - 350.0, pz, rng)
    blade_sign(f, 1500.0, 1050.0, 0.0, club_name)
    for px, py in ((-1650.0, 1350.0), (1650.0, 1350.0), (-1650.0, -1350.0), (1650.0, -1350.0)):
        planter(f, rng, px, py, 0.0)
    for px in (-900.0, -300.0, 300.0, 900.0):
        bollard(f, px, -1350.0, 0.0)
    b.light("club_light", cx, cy - 350.0, pz + 500.0, 220.0, 1300.0, (255, 200, 140))


def pad(b, cx, cy, gz, hw, hd):
    """The club's ground: a grass apron with a paved pad and a kerb ring. pz is the
    pad top the club stands on."""
    x0, x1, y0, y1 = cx - hw, cx + hw, cy - hd, cy + hd
    gx, gd = hw + 300.0, hd + 300.0                      # grass apron past the kerb
    b.box("grass_soil", "soil", cx, cy, gz - 40.0, gz + 6.0, 2 * gx, 2 * gd)
    b.box("grass_top", "grass", cx, cy, gz + 6.0, gz + 12.0, 2 * gx, 2 * gd)
    b.box("pad_body", "soil", cx, cy, gz - 40.0, gz + 10.0, 2 * hw, 2 * hd)
    b.box("pad_top", "pave", cx, cy, gz + 10.0, gz + 16.0, 2 * hw, 2 * hd)
    b.box("kerb_n", "kerb", cx, y1 - 15.0, gz - 40.0, gz + 41.0, 2 * hw, 30.0)
    b.box("kerb_s", "kerb", cx, y0 + 15.0, gz - 40.0, gz + 41.0, 2 * hw, 30.0)
    b.box("kerb_e", "kerb", x1 - 15.0, cy, gz - 40.0, gz + 41.0, 30.0, 2 * hd)
    b.box("kerb_w", "kerb", x0 + 15.0, cy, gz - 40.0, gz + 41.0, 30.0, 2 * hd)
    return gz + 16.0


CANDIDATE_OFFSETS = ((0.0, 0.0), (-600.0, 0.0), (600.0, 0.0), (0.0, -600.0), (0.0, 600.0),
                     (-600.0, -600.0), (600.0, -600.0), (-600.0, 600.0), (600.0, 600.0))


def try_block(b, clear, block, district, club_name, rng):
    """Try candidate sites inside the block. Returns the club centre or None."""
    x0, x1, y0, y1 = OP.block(block)
    bx, by = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    for dx, dy in CANDIDATE_OFFSETS:
        cx, cy = bx + dx, by + dy
        hw = hd = SITE_HALF
        if (cx - hw < x0 + OP.EDGE_KEEP or cx + hw > x1 - OP.EDGE_KEEP
                or cy - hd < y0 + OP.EDGE_KEEP or cy + hd > y1 - OP.EDGE_KEEP):
            continue
        if keepout(cx, cy):
            continue
        pts = [(cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd),
               (cx + hw, cy + hd), (cx, cy)]
        zs = []
        ok = True
        for (qx, qy) in pts:
            z = land(clear, qx, qy)
            if z is None:
                ok = False
                break
            zs.append(z)
        if not ok:
            continue
        if max(zs) - min(zs) > FLAT_TOL:
            continue
        gz = max(zs)
        foot = min(zs) - 40.0
        gx = hw + 300.0
        if not clear.is_clear(cx - gx, cx + gx, cy - gx, cy + gx, foot, gz + 1100.0,
                               what=f"club {block} ({district})"):
            continue
        local = Batch()
        snap = dict(COUNT)
        try:
            pz = pad(local, cx, cy, gz, 1800.0, 1500.0)
            build_club(local, cx, cy, pz, club_name, rng)
        except Exception as e:  # noqa: BLE001
            COUNT.clear()
            COUNT.update(snap)
            log(f"club FAILED on {block} ({district}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
            return None
        clear.claim(cx - gx, cx + gx, cy - gx, cy + gx, foot, gz + 1100.0)
        b.merge(local)
        log(f"built {club_name} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, pad {pz:.0f})")
        return (cx, cy)
    return None


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    club_names = Names(CLUB_NAMES, CLUB_STEMS, "pjzx-club")
    built = []                  # (district, block, cx, cy)

    for district, op_district in DISTRICT_ORDER:
        if len(built) >= MAX_CLUBS:
            break
        try:
            blocks = OP.district_blocks(op_district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        placed_here = False
        for block in sorted(blocks, key=OP.seed):
            rng = random.Random(OP.seed("pjzx-" + block))
            name = club_names.pop()
            at = try_block(batch, clear, block, district, name, rng)
            if at is not None:
                built.append((district, block, at[0], at[1]))
                placed_here = True
                break
        if not placed_here:
            SKIPPED.append(f"{district} (nothing fitted)")
            log(f"{district}: no block had room for a club")

    batch.flush()
    log(f"clubs built: {len(built)}/{MAX_CLUBS} " +
        (", ".join(f"{b} ({d})" for d, b, _, _ in built) or "none"))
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
