"""par_piano_bars_strip: Piano bars on The Strip (job 1036).

SWARM.md job row 1036, word for word:
"| 1036 | `par_piano_bars_strip` | Piano bars on The Strip: dueling-piano bars with stage lights, booths and marquee signs | `ppbsx_` | `City/Paradise/PianoBarsStrip` |  | open |"

Governing text (the Paradise add-only hangout rules in SWARM.md): own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where
that finds nothing, invented names, no people, no real brands, no browns on furniture, never
Ryan's tower, clear of every earlier job's pieces. Every RULES.md pass holds. No final pass.

What it builds (label prefix ppbsx_, folder City/Paradise/PianoBarsStrip; existing materials
and engine shapes only, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to two dueling-piano bars on the Strip (outskirts_plan "south" district, cols A-D,
  rows S4-S6), one per block, on the first blocks whose interior fits a clear 42 x 36 m site
  (flat traced land within SLOPE_BUILD, clear of buildings and of every earlier job's pieces,
  clear of the River Walk keep-out, never in bay water).
- Each bar: a stone pad with a kerb ring and grass apron; a low glass hall (cream render end
  walls and a solid north wall, full-height glass along the south front with slim black
  mullions, double doors opening onto a terrace walkway, a deep roof slab with plant); a stage
  across the hall's north end with two black grand pianos facing each other (benches and
  keyboards toward the centre, lids raised), mic stands, side tables and a stage light rig:
  posts, a two-rail truss over the pianos and five coloured lamp cans with glowing lenses,
  plus two coloured spot lights; a long back bar down the west wall (counter, stone top,
  brass foot rail, shelves of bottles, pendants, stools) and velvet booths along the east
  wall; a dance floor; a street-side terrace south of the hall with cafe sets, parasols,
  planters, bollards, festoon lights and a host stand; a lit marquee band over the entrance
  with a bulb border and the bar's invented name, and a tall two-faced street marquee pylon.
  Repeated parts are instanced (one ISM actor per part); lights cast no shadows. No people,
  no real brands.

Run in the live editor (PC session only, after the Strip district is built):
    py "Scripts/par_piano_bars_strip.py"
Log: par_piano_bars_strip.txt next to this script. Safe to re-run: it destroys every ppbsx_
actor first.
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

P = "ppbsx_"
FOLDER = "City/Paradise/PianoBarsStrip"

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
    "concrete": [PLZ + "M_PLZ_Concrete", SF + "M_SF_Concrete"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "dark_metal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass", SF + "M_SF_GlassUpper"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "neon_pink": [SF + "MI/MI_SF_NeonPink", SF + "M_SF_NeonPink", SG + "M_SGN_GlowWarm"],
    "neon_cyan": [SF + "MI/MI_SF_NeonCyan", SF + "M_SF_NeonCyan", SG + "M_SGN_GlowCool"],
    "wire": [LX + "M_Lifex_Black", LX + "M_Lifex_Wire"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_sage": [LX + "M_Lifex_UmbSage"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "velvet_green": [SF + "M_SF_ClothC", SF + "M_SF_PlasterSage"],
    "velvet_navy": [SF + "M_SF_PlasterNavy", SF + "M_SF_ClothA"],
    "velvet_plum": [SF + "M_SF_ClothB"],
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

BAR_NAMES = ["THE IVORY SALOON", "TWO GRANDS", "KEY AT MIDNIGHT", "THE DUELING OCTAVE",
             "EBONY AND HIGH NOON", "THE SALOON OF SONG", "88 AT THE STRIP", "THE GOLDEN KEY"]
BAR_STEMS = ["Ivory", "Midnight", "Golden", "Velvet", "Crescent", "Neon", "High Noon", "Ebony"]
BAR_TAILS = ["Duel", "Keys", "Octave", "Grand", "Piano Room", "Key Saloon"]

SITE_HALF = 2100.0      # half the site box checked clear (the grass apron)
PAD_HW = 1800.0         # paved pad half width
PAD_HD = 1500.0         # paved pad half depth
HALL_W, HALL_D, HALL_H = 2400.0, 1400.0, 500.0
HALL_CY = 300.0         # the hall sits north of the pad centre; the terrace south
FLAT_TOL = OP.SLOPE_BUILD
WATER_TOL = 5.0
MAX_BARS = 2
MAX_LIGHTS = 12

LOG = []
COUNT = {}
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

    def __init__(self, pool, stems, tails, tag):
        self.pool = list(pool)
        random.Random(OP.seed(tag + "-names")).shuffle(self.pool)
        self.stems = list(stems)
        self.tails = list(tails)
        self.rng = random.Random(OP.seed(tag + "-more"))
        self.used = set()

    def pop(self):
        while self.pool:
            n = self.pool.pop()
            if n not in self.used:
                self.used.add(n)
                return n
        for _ in range(1000):
            n = f"The {self.rng.choice(self.stems)} {self.rng.choice(self.tails)}"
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


NO_SHADOW = ("glow", "bulb", "glass", "wire", "bloom", "flower", "candle", "counter", "neon")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A bar builds into its own Batch, merged only
    when the whole bar succeeds."""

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
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (its front is local +x)."""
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
    bf.cyl("booth_cord", "black", 0.0, 10.0, 300.0, HALL_H - 26.0, 1.2)   # up to the roof-edge underside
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
        pf.cyl("piano_cup", "brass", sx, sy, H - 3.0, H + 1.0, 7.0)
    pf.box("piano_bench", "velvet_navy", 170.0, 0.0, H + 25.0, H + 33.0, 70.0, 34.0)
    for sx in (-26.0, 26.0):
        pf.box("piano_bench_leg", "black", 170.0 + sx, 0.0, H + 0.0, H + 25.0, 4.0, 30.0)
    bump("grand pianos")


def mic_stand(f, lx, ly, z0):
    """A mic stand: a weighted base, a slim pole, a boom angled out from the pole top
    and a mic head on the boom's far end."""
    f.cyl("mic_base", "black", lx, ly, z0 - 2.0, z0 + 4.0, 20.0)
    f.cyl("mic_pole", "steel", lx, ly, z0 + 4.0, z0 + 150.0, 1.8)
    # boom: a 70 cm rod pitched 55 deg from vertical, so its far end is 35*sin(55) out
    # along yaw 35 and 35*cos(55) above the rod centre
    f.rod("mic_boom", "steel", lx, ly, z0 + 150.0, 70.0, 1.5, yaw=35.0, pitch=55.0)
    bx, by = rel(lx, ly, 35.0, 29.0, 0.0)
    f.ell("mic_head", "black", bx, by, z0 + 172.0, 5.0, 5.0, 8.0)
    f.cyl("mic_band", "brass", bx, by, z0 + 164.0, z0 + 170.0, 5.5)
    bump("mic stands")


def bar_stool(f, lx, ly, z0):
    """One bar stool: a round seat on a stem with a foot disc, standing on the floor."""
    f.cyl("hs_stool_seat", "dark_metal", lx, ly, z0 + 58.0, z0 + 64.0, 17.0)
    f.cyl("hs_stool_rim", "brass", lx, ly, z0 + 55.0, z0 + 58.0, 17.5)
    f.cyl("hs_stool_stem", "black", lx, ly, z0 - 2.0, z0 + 58.0, 2.6)
    f.cyl("hs_stool_foot", "steel", lx, ly, z0 + 10.0, z0 + 14.0, 14.0)
    bump("bar stools")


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
    # rope between the posts: a near-horizontal rod, ends at the posts
    hf.rod("host_rope", "velvet_plum", 0.0, 90.0, 88.0, 240.0, 2.5, yaw=0.0, pitch=87.0)
    bump("host stands")


# ------------------------------------------------------------------ stage lights
def stage_truss(f):
    """The stage light rig: two posts on the stage, a two-rail truss over the pianos and
    five lamp cans with coloured glowing lenses, angled down at the keys."""
    for sx in (-1.0, 1.0):
        f.box("truss_foot", "steel", sx * 740.0, 470.0, 52.0, 56.0, 60.0, 60.0)
        f.box("truss_post", "dark_metal", sx * 740.0, 470.0, 56.0, 420.0, 10.0, 10.0)
    f.box("truss_beam", "dark_metal", 0.0, 470.0, 396.0, 420.0, 1540.0, 10.0)
    f.box("truss_beam2", "dark_metal", 0.0, 470.0, 372.0, 388.0, 1540.0, 8.0)
    for i, fx in enumerate((-500.0, -250.0, 0.0, 250.0, 500.0)):
        mk = ("neon_pink", "neon_cyan", "bulb_amber")[i % 3]
        f.box("lamp_yoke", "black", fx, 470.0, 372.0, 380.0, 8.0, 6.0)
        f.rod("lamp_body", "black", fx, 470.0, 356.0, 30.0, 13.0)
        f.ell("lamp_lens", mk, fx, 470.0, 338.0, 9.0, 9.0, 4.0)
    bump("stage light rigs")


# ------------------------------------------------------------------ the long bar
def long_bar(f, rng):
    """The long bar down the west wall: back bar with shelves and bottles against the
    wall, the counter and stone top, a brass foot rail, pendants over it and stools on
    the room side."""
    # back bar against the west end wall (inner face x -1140)
    f.box("back_bar", "dark_metal", -1120.0, -30.0, 4.0, 180.0, 40.0, 700.0)
    f.box("back_shelf", "brass", -1115.0, -30.0, 180.0, 186.0, 46.0, 700.0)
    f.box("back_shelf2", "brass", -1113.0, -30.0, 300.0, 306.0, 42.0, 700.0)
    f.box("back_mirror", "glass", -1139.0, -30.0, 186.0, 296.0, 2.0, 680.0)
    for i in range(14):
        f.cyl("back_bottle", "bottle", -1115.0, -330.0 + i * 48.0, 186.0,
              200.0 + rng.choice((0.0, 4.0, 8.0)), 4.5)
    for i in range(10):
        f.cyl("back_bottle2", "bottle", -1113.0, -300.0 + i * 66.0, 306.0, 318.0, 4.0)
    # counter: x -1000..-900, y -380..320, z 4..108
    f.box("bar_body", "black", -950.0, -30.0, 4.0, 108.0, 100.0, 700.0)
    f.box("bar_panel", "dark_metal", -898.0, -30.0, 14.0, 96.0, 2.0, 660.0)
    f.box("bar_neon", "neon_pink", -898.0, -30.0, 96.0, 104.0, 2.0, 660.0)
    f.box("bar_top", "stone_white", -1000.0, -30.0, 108.0, 114.0, 140.0, 720.0)
    f.box("bar_rail", "brass", -870.0, -30.0, 18.0, 24.0, 4.0, 640.0)
    by = -300
    while by <= 300:
        f.box("bar_rail_br", "brass", -880.0, float(by), 20.0, 24.0, 20.0, 5.0)
        by += 150
    # bottles and glasses on the counter top (top 114)
    for i in range(10):
        f.cyl("bar_bottle", "bottle", -950.0, -320.0 + i * 72.0, 114.0, 126.0 + rng.choice((0.0, 4.0)), 4.5)
    for i in range(8):
        f.cyl("bar_glass", "glass", -980.0, -290.0 + i * 84.0, 114.0, 125.0, 3.2)
    # stools on the room side
    by = -320
    while by <= 280:
        bar_stool(f, -820.0, float(by), 4.0)
        by += 100
    # pendants over the counter
    for py in (-250.0, 30.0, 250.0):
        f.cyl("bar_cord", "black", -950.0, py, 330.0, HALL_H - 26.0, 1.2)
        f.cyl("bar_shade", "brass", -950.0, py, 300.0, 330.0, 24.0)
        f.ell("bar_bulb", "bulb_warm", -950.0, py, 296.0, 4.5, 4.5, 6.5)
    bump("long bars")


# ------------------------------------------------------------------ the stage
def stage(f, rng):
    """The stage across the north end: platform, brass edge, slatted backdrop with a warm
    glow panel, two dueling grand pianos, mic stands, side tables and the light rig."""
    f.box("stage_body", "dark_metal", 0.0, 440.0, 4.0, 48.0, 1600.0, 380.0)
    f.box("stage_edge", "brass", 0.0, 252.0, 8.0, 44.0, 1600.0, 2.0)
    f.box("stage_top", "black", 0.0, 440.0, 48.0, 52.0, 1560.0, 340.0)
    # backdrop ledge on the floor behind the stage, then the slats and the glow panel
    f.box("stage_ledge", "black", 0.0, 645.0, 4.0, 52.0, 1560.0, 30.0)
    for i in range(13):
        f.box("stage_slat", "black", -600.0 + i * 100.0, 645.0, 52.0, 340.0, 14.0, 10.0)
    f.box("stage_glow", "counter_glow", 0.0, 652.0, 120.0, 260.0, 1150.0, 2.0)
    # dueling grand pianos: keyboards and benches face each other across the centre
    grand_piano(f, -270.0, 440.0, 52.0, yaw=0.0)
    grand_piano(f, 270.0, 440.0, 52.0, yaw=180.0)
    mic_stand(f, -150.0, 180.0, 4.5)
    mic_stand(f, 150.0, 180.0, 4.5)
    for s in (-1.0, 1.0):
        f.cyl("stage_table_leg", "black", s * 620.0, 330.0, 52.0, 76.0, 3.0)
        f.cyl("stage_table_top", "stone_white", s * 620.0, 330.0, 73.0, 76.0, 28.0)
        f.cyl("stage_table_glass", "glass", s * 620.0 - 8.0, 338.0, 76.0, 87.0, 3.0)
    stage_truss(f)
    bump("stages")


# ------------------------------------------------------------------ the marquees
def marquee_band(f, name):
    """The lit marquee over the entrance: a black board on the roof edge with brass caps,
    a bulb border top and bottom, and the bar's invented name in warm letters."""
    y0 = -(HALL_D / 2.0 + 82.0)
    f.box("marq_board", "black", 0.0, y0, 386.0, 462.0, 1700.0, 8.0)
    f.box("marq_edge_t", "brass", 0.0, y0, 462.0, 468.0, 1710.0, 10.0)
    f.box("marq_edge_b", "brass", 0.0, y0, 380.0, 386.0, 1710.0, 10.0)
    for i in range(18):
        bx = -850.0 + i * 100.0
        f.ell("marq_bulb_t", "bulb_warm" if i % 2 else "bulb_amber", bx, y0 - 5.0, 450.0, 5.0, 5.0, 5.0)
        f.ell("marq_bulb_b", "bulb_amber" if i % 2 else "bulb_warm", bx, y0 - 5.0, 396.0, 5.0, 5.0, 5.0)
    for i in range(3):
        for s in (-1.0, 1.0):
            f.ell("marq_bulb_s", "bulb_warm", s * 858.0, y0 - 5.0, 404.0 + i * 20.0, 5.0, 5.0, 5.0)
    f.text("marq_name", name, 0.0, y0 - 12.0, 424.0, 30.0, (255, 215, 160), yaw=-90.0)
    bump("marquee bands")


def marquee_pylon(f, name):
    """A tall two-faced street marquee by the terrace: a post, a sign box with a bulb
    border and the name on both faces."""
    px, py = 1500.0, -1360.0
    f.box("pyl_base", "black", px, py, -2.0, 8.0, 90.0, 90.0)
    f.box("pyl_post", "dark_metal", px, py, 8.0, 300.0, 24.0, 24.0)
    f.box("pyl_box", "black", px, py, 300.0, 430.0, 360.0, 14.0)
    f.box("pyl_cap", "brass", px, py, 430.0, 438.0, 370.0, 20.0)
    for i in range(6):
        bx = px - 150.0 + i * 60.0
        for bz in (312.0, 418.0):
            mk_a = "bulb_warm" if (i + int(bz)) % 2 else "bulb_amber"
            mk_b = "bulb_amber" if mk_a == "bulb_warm" else "bulb_warm"
            f.ell("pyl_bulb_s", mk_a, bx, py - 9.0, bz, 4.5, 4.5, 4.5)
            f.ell("pyl_bulb_n", mk_b, bx, py + 9.0, bz, 4.5, 4.5, 4.5)
    f.text("pyl_name_s", name, px, py - 16.0, 365.0, 16.0, (255, 225, 190), yaw=-90.0)
    f.text("pyl_name_n", name, px, py + 16.0, 365.0, 16.0, (255, 225, 190), yaw=90.0)
    bump("marquee pylons")


# ------------------------------------------------------------------ the hall
DOOR_X = (450.0, -450.0)     # door pair centres on the south glass (hall local)


def hall(b, cx, cy, pz, name, rng):
    """The low glass hall: stage, light rig and long bar inside, booths along the east
    wall, the marquee band on the south roof face."""
    f = Frame(b, cx, cy, pz, 0.0)
    W, D, H = HALL_W, HALL_D, HALL_H
    f.box("hall_floor", "stone", 0.0, 0.0, -6.0, 0.5, W + 120.0, D + 120.0)
    f.box("hall_floor_in", "concrete", 0.0, 0.0, 0.5, 4.5, W, D)
    f.box("dance_floor", "field", 75.0, -220.0, 4.5, 6.0, 1350.0, 520.0)
    f.box("hall_roof", "concrete", 0.0, 0.0, H, H + 36.0, W + 160.0, D + 160.0)
    f.box("hall_roof_edge", "black", 0.0, 0.0, H - 26.0, H, W + 164.0, D + 164.0)
    # roof plant set back from every edge, so the slab reads finished from the air
    f.box("roof_plant", "dark_metal", 700.0, 460.0, H + 36.0, H + 116.0, 320.0, 210.0)
    f.box("roof_plant_lid", "steel", 700.0, 460.0, H + 116.0, H + 122.0, 336.0, 226.0)
    f.cyl("roof_vent", "steel", -740.0, 440.0, H + 36.0, H + 96.0, 26.0)
    f.cyl("roof_vent_cap", "dark_metal", -740.0, 440.0, H + 96.0, H + 104.0, 34.0)
    # solid north wall (render) and cream render end walls with brass caps
    f.box("hall_north", "stone_white", 0.0, D / 2.0 + 30.0, 4.0, H - 26.0, W, 60.0)
    f.box("hall_north_cap", "brass", 0.0, D / 2.0 + 30.0, H - 40.0, H - 26.0, W + 4.0, 64.0)
    for sx in (-1.0, 1.0):
        f.box("hall_end", "stone_white", sx * (W / 2.0 - 30.0), 0.0, 4.0, H - 26.0, 60.0, D)
        f.box("hall_end_cap", "brass", sx * (W / 2.0 - 30.0), 0.0, H - 40.0, H - 26.0, 64.0, D + 4.0)
    # south glass in three segments, with door openings at x +-450
    segs = [(-1080.0, -545.0), (-355.0, 355.0), (545.0, 1080.0)]
    for (gx0, gx1) in segs:
        gcx, gw = (gx0 + gx1) / 2.0, gx1 - gx0
        f.box("hall_glass_s", "glass", gcx, -(D / 2.0 - 4.0), 4.0, H - 26.0, gw, 3.0)
        f.box("hall_sill_s", "black", gcx, -(D / 2.0 - 4.0), 4.0, 22.0, gw, 8.0)
        f.box("hall_head_s", "black", gcx, -(D / 2.0 - 4.0), H - 44.0, H - 26.0, gw, 8.0)
    for i in range(11):
        mx = -1080.0 + i * 216.0
        if any(abs(mx - dx) < 130.0 for dx in DOOR_X):
            continue
        f.box("hall_mull_s", "black", mx, -(D / 2.0 - 4.0), 22.0, H - 44.0, 10.0, 8.0)
    # door pairs in the openings: glass leaves, brass frames and pulls on the terrace side
    for dx in DOOR_X:
        for s in (-1.0, 1.0):
            f.box("hall_door", "glass", dx + s * 47.5, -(D / 2.0 - 4.0), 4.0, 300.0, 85.0, 3.0)
            f.box("hall_pull", "brass", dx + s * 14.0, -(D / 2.0 + 4.0), 120.0, 220.0, 4.0, 4.0)
        f.box("hall_door_frame", "brass", dx, -(D / 2.0 - 4.0), 4.0, 306.0, 8.0, 8.0)
        f.box("hall_door_head", "brass", dx, -(D / 2.0 - 4.0), 300.0, 308.0, 190.0, 8.0)
    stage(f, rng)
    long_bar(f, rng)
    # velvet booths along the east wall, and one at the south-west corner
    velvets = ["velvet_green", "velvet_navy", "velvet_plum"]
    rng.shuffle(velvets)
    booth(f, 1040.0, -180.0, 4.0, yaw=90.0, velvet=velvets[0])
    booth(f, 1040.0, 260.0, 4.0, yaw=90.0, velvet=velvets[1])
    booth(f, -860.0, -560.0, 4.0, yaw=0.0, velvet=velvets[2])
    marquee_band(f, name)
    # two coloured stage spots and one warm light over the bar (the rest is emissive)
    b.light("stage_spot_pink", cx - 300.0, cy + 470.0, pz + 380.0, 240.0, 800.0, (255, 120, 200))
    b.light("stage_spot_amber", cx + 300.0, cy + 470.0, pz + 380.0, 240.0, 800.0, (255, 190, 120))
    b.light("hall_light_bar", cx - 900.0, cy - 30.0, pz + 380.0, 200.0, 900.0, (255, 205, 180))
    bump("halls")


def terrace(b, cx, cy, pz, rng):
    """The street-side terrace south of the hall: cafe sets, parasols, planters, festoon
    posts and a host stand by the west door lane."""
    f = Frame(b, cx, cy, pz, 0.0)
    f.box("ter_stone", "stone", 0.0, -1090.0, -2.0, 4.0, 2600.0, 620.0)
    f.box("ter_band", "field", 0.0, -1335.0, 4.0, 7.0, 2600.0, 90.0)
    cafe_set(f, -800.0, -1050.0, 4.0, rng, yaw=8.0, umbrella=True)
    cafe_set(f, 0.0, -1110.0, 4.0, rng, yaw=-6.0, umbrella=True)
    cafe_set(f, 800.0, -1050.0, 4.0, rng, yaw=5.0, umbrella=False)
    parasol(f, 1180.0, -870.0, 4.0, mk="fabric_navy")
    for px in (-1180.0, 1180.0):
        planter(f, rng, px, -1335.0, 7.0)
    host_stand(f, -760.0, -640.0, 0.0, yaw=-90.0)   # west of the west door lane
    posts = []
    for px, py in ((-1270.0, -1370.0), (1270.0, -1370.0), (-1270.0, -730.0), (1270.0, -730.0)):
        f.cyl("ter_post", "black", px, py, 4.0, 465.0, 3.5)
        f.cyl("ter_cap", "brass", px, py, 461.0, 467.0, 5.0)
        posts.append((cx + px, cy + py, pz + 465.0))
    bump("terrace posts", 4)
    festoon(b, posts[0][0], posts[0][1], posts[0][2], posts[1][0], posts[1][1], posts[1][2])
    festoon(b, posts[0][0], posts[0][1], posts[0][2], posts[2][0], posts[2][1], posts[2][2])
    festoon(b, posts[1][0], posts[1][1], posts[1][2], posts[3][0], posts[3][1], posts[3][2])
    b.light("ter_light", cx, cy - 1050.0, pz + 320.0, 200.0, 1100.0, (255, 205, 150))
    bump("terraces")


def build_bar(b, cx, cy, pz, name, rng):
    """The whole bar on its pad frame (axis-aligned, centre cx, cy, pad top pz).
    Hall centre at ly +HALL_CY, terrace on the south side."""
    f = Frame(b, cx, cy, pz, 0.0)
    hall(b, cx, cy + HALL_CY, pz, name, rng)
    terrace(b, cx, cy, pz, rng)
    marquee_pylon(f, name)
    for px, py in ((-1650.0, 1350.0), (1650.0, 1350.0), (-1650.0, -1350.0), (1650.0, -1350.0)):
        planter(f, rng, px, py, 0.0)
    for px in (-900.0, -300.0, 300.0, 900.0):
        bollard(f, px, -1450.0, 0.0)
    b.light("bar_light", cx, cy + HALL_CY, pz + 460.0, 220.0, 1300.0, (255, 200, 170))


def pad(b, cx, cy, gz, foot, hw, hd):
    """The bar's ground: a grass apron with a paved pad and a kerb ring, on a soil
    plinth from the lowest traced ground (foot) to the pad top, so no edge floats on
    a slope. pz is the pad top the bar stands on."""
    x0, x1, y0, y1 = cx - hw, cx + hw, cy - hd, cy + hd
    gx, gd = hw + 300.0, hd + 300.0                      # grass apron past the kerb
    b.box("grass_soil", "soil", cx, cy, foot, gz + 6.0, 2 * gx, 2 * gd)
    b.box("grass_top", "grass", cx, cy, gz + 6.0, gz + 12.0, 2 * gx, 2 * gd)
    b.box("pad_body", "soil", cx, cy, foot, gz + 10.0, 2 * hw, 2 * hd)
    b.box("pad_top", "pave", cx, cy, gz + 10.0, gz + 16.0, 2 * hw, 2 * hd)
    b.box("kerb_n", "kerb", cx, y1 - 15.0, foot, gz + 41.0, 2 * hw, 30.0)
    b.box("kerb_s", "kerb", cx, y0 + 15.0, foot, gz + 41.0, 2 * hw, 30.0)
    b.box("kerb_e", "kerb", x1 - 15.0, cy, foot, gz + 41.0, 30.0, 2 * hd)
    b.box("kerb_w", "kerb", x0 + 15.0, cy, foot, gz + 41.0, 30.0, 2 * hd)
    return gz + 16.0


CANDIDATE_OFFSETS = ((0.0, 0.0), (-700.0, 0.0), (700.0, 0.0), (0.0, -700.0), (0.0, 700.0),
                     (-700.0, -700.0), (700.0, -700.0), (-700.0, 700.0), (700.0, 700.0))


def try_block(b, clear, block, name, rng):
    """Try candidate sites inside the block. Returns the bar centre or None."""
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
        gx = hw
        if not clear.is_clear(cx - gx, cx + gx, cy - hd, cy + hd, foot, gz + 1100.0,
                              what=f"piano bar {block} (the Strip)"):
            continue
        local = Batch()
        snap = dict(COUNT)
        try:
            pz = pad(local, cx, cy, gz, foot, PAD_HW, PAD_HD)
            build_bar(local, cx, cy, pz, name, rng)
        except Exception as e:  # noqa: BLE001
            COUNT.clear()
            COUNT.update(snap)
            log(f"piano bar FAILED on {block} (the Strip), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
            return None
        clear.claim(cx - gx, cx + gx, cy - hd, cy + hd, foot, gz + 1100.0)
        b.merge(local)
        log(f"built {name} on {block} (the Strip) at ({cx:.0f}, {cy:.0f}, pad {pz:.0f})")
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
    names = Names(BAR_NAMES, BAR_STEMS, BAR_TAILS, "ppbsx-bar")
    built = []                  # (block, cx, cy)

    try:
        blocks = OP.district_blocks("south")      # the Strip
    except Exception as e:  # noqa: BLE001
        log(f"skip the Strip: {e}")
        blocks = []
    for block in sorted(blocks, key=OP.seed):
        if len(built) >= MAX_BARS:
            break
        rng = random.Random(OP.seed(P + block))
        name = names.pop()
        at = try_block(batch, clear, block, name, rng)
        if at is not None:
            built.append((block, at[0], at[1]))

    batch.flush()
    log(f"piano bars built: {len(built)}/{MAX_BARS} " +
        (", ".join(f"{b}" for b, _, _ in built) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log(f"spots not clear: {clear.skipped}")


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
