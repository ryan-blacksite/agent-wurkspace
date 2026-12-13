"""par_whiskey_lounges: Whiskey and cocktail lounges in Old Town and the bougie districts (job 647).

SWARM.md job row 647, word for word:
"| 647 | `par_whiskey_lounges` | Whiskey and cocktail lounges in Old Town and the bougie districts: "
"a back-lit bottle wall, leather club chairs, a long bar, low lamps, a fireplace | `pwkx_` | "
"`City/Paradise/WhiskeyLounges` |  | open |"

Governing text (SWARM.md, "Passes on 550-592 and paradise layer 3 (593-649, Dec 13)" and the utopia rule):
Ryan's utopia rule, in new places only. Additions only, your own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where that
finds nothing usable. Invented names, no people, no real brands, no browns on furniture. Never build
on Ryan's tower or inside another job's footprint; skip and log instead. Clear of every earlier
job's pieces, off the River Walk keep-out, off shipping lanes and the port, never cutting a beach
from 318-323. Every RULES.md pass holds (bug pass, cleanup pass, photoreal bar, cross-check by
another AI family). No final pass.

What it builds (label prefix pwkx_, folder City/Paradise/WhiskeyLounges; existing materials and
engine shapes only, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to three whiskey lounges, one per district (tried in order: Old Town, Uptown, the Estates,
  Fashion Row), on the first block whose centre fits a clear 48 x 32 m site (traced land, clear of
  buildings, clear of the River Walk keep-out, never in bay water).
- Each lounge: a stone terrace pad with a lawn edge and kerb ring; a low lounge hall (dark stone
  end walls, full-height glass fronts with slim black mullions, deep roof slab with a lit name
  band) holding a long bar with a back-lit bottle wall (glowing amber backing, glass shelves, rows
  of bottles), leather-look club chairs in facing pairs round low tables, low table lamps with warm
  shades, booths on the back wall, and a stone fireplace with an ember bed and brass mantel; an
  outdoor terrace with club chairs, a fire pit, planters and string lights; and a lit entry canopy
  with a blade sign carrying the lounge's invented name. Repeated parts are instanced (one ISM
  actor per part); lights cast no shadows. No people, no real brands, no browns.

Run in the live editor (PC session only, after the districts it sits between):
    py "Scripts/par_whiskey_lounges.py"
Log: par_whiskey_lounges.txt next to this script. Safe to re-run: it destroys every pwkx_ actor first.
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

P = "pwkx_"
FOLDER = "City/Paradise/WhiskeyLounges"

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
    "stone_dark": [PLZ + "M_PLZ_StoneDark", PLZ + "M_PLZ_Stone"],
    "stone_white": [PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "dark_metal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "M_SF_BrassGold"],
    "bronze": [SF + "M_SF_Bronze", LX + "M_Lifex_Bronze"],
    "glass": [SF + "M_SF_Glass", SF + "M_SF_GlassUpper"],
    "amber": [SF + "M_SF_Amber"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "glow_warm": [SG + "M_SGN_GlowWarm", SF + "M_SF_DrumGlow"],
    "glow_white": [SG + "M_SGN_GlowWhite"],
    "shelf_glow": [LX + "M_Lifex_ShelfGlow", LX + "M_Lifex_CounterGlow"],
    "wire": [LX + "M_Lifex_Black"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_sage": [LX + "M_Lifex_UmbSage"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": [PD + "MI_ParkX_Leaf_lime"],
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

CLUB_NAMES = ["The Copper Still", "Rye & Reverie", "Ash & Amber",
              "The Peated Malt", "Smoked Honey", "The Nightcap Room"]
CLUB_STEMS = ["Copper", "Rye", "Amber", "Malt", "Ember", "Vellum",
              "Juniper", "Wren", "Sable", "Marlowe"]
CLUB_TAILS = ["Still Room", "Lounge", "House", "Club", "Cellar"]

DISTRICT_ORDER = ["oldtown", "north", "estates", "fashion"]
SITE_W, SITE_D = 4800.0, 3200.0
FLAT_TOL = 300.0
WATER_TOL = 5.0
MAX_LOUNGES = 3
MAX_LIGHTS = 30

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


NO_SHADOW = ("glow", "bulb", "glass", "wire", "bloom", "flower", "candle", "counter", "shelf", "amber")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A lounge builds into its own Batch, merged only
    when the whole lounge succeeds."""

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

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 195, 130)):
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

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 195, 130)):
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


def club_chair(f, lx, ly, z0, yaw=0.0):
    """A leather-look club chair in near-black with brass feet: seat, tilted back, rolled arms."""
    cf = f.sub(lx, ly, yaw, z0)
    cf.box("chair_seat", "black", 0.0, 0.0, 38.0, 52.0, 76.0, 72.0)
    cf.box("chair_cushion", "dark_metal", 0.0, 2.0, 52.0, 60.0, 64.0, 60.0)
    cf.box("chair_back", "black", 0.0, -36.0, 52.0, 116.0, 76.0, 14.0, pitch=-8.0)
    cf.box("chair_back_pad", "dark_metal", 0.0, -29.0, 62.0, 106.0, 60.0, 9.0, pitch=-8.0)
    for sx in (-1.0, 1.0):
        cf.box("chair_arm", "black", sx * 41.0, 2.0, 52.0, 82.0, 12.0, 72.0)
        cf.box("chair_arm_top", "dark_metal", sx * 41.0, 2.0, 82.0, 88.0, 14.0, 74.0)
        for sy in (-26.0, 28.0):
            cf.cyl("chair_foot", "brass", sx * 34.0, sy, -2.0, 6.0, 3.0)
    # brass stud row along the back top
    for i in range(5):
        cf.ell("chair_stud", "brass", -24.0 + i * 12.0, -43.0, 108.0, 1.6, 1.6, 1.6)
    bump("club chairs")


def low_table(f, lx, ly, z0, rng):
    """A low round cocktail table: black pedestal, stone top, candle and two glasses."""
    tf = f.sub(lx, ly, 0.0, z0)
    tf.cyl("lot_foot", "black", 0.0, 0.0, -2.0, 2.0, 30.0)
    tf.cyl("lot_stem", "black", 0.0, 0.0, 2.0, 44.0, 4.0)
    tf.cyl("lot_top", "stone", 0.0, 0.0, 44.0, 50.0, 52.0)
    tf.cyl("lot_rim", "brass", 0.0, 0.0, 42.0, 45.0, 53.0)
    tf.cyl("lot_candle", "candle", 12.0, -6.0, 50.0, 62.0, 2.8)
    tf.ell("lot_flame", "bulb_warm", 12.0, -6.0, 65.0, 1.8, 1.8, 2.8)
    for i in range(2):
        a = 140.0 + i * 80.0
        gx, gy = rel(0.0, 0.0, a, 26.0, 0.0)
        tf.cyl("lot_glass", "glass", gx, gy, 50.0, 60.0, 3.0)
        tf.cyl("lot_pour", "amber", gx, gy, 50.0, 55.0, 2.2)
    bump("low tables")


def table_lamp(f, lx, ly, z0):
    """A low table lamp: brass stem, glowing drum shade, warm bulb inside."""
    f.cyl("lamp_base", "brass", lx, ly, z0, z0 + 4.0, 10.0)
    f.cyl("lamp_stem", "brass", lx, ly, z0 + 4.0, z0 + 34.0, 1.8)
    f.cyl("lamp_shade", "glow_warm", lx, ly, z0 + 34.0, z0 + 52.0, 13.0)
    f.cyl("lamp_cap", "black", lx, ly, z0 + 52.0, z0 + 55.0, 13.5)
    f.ell("lamp_bulb", "bulb_warm", lx, ly, z0 + 42.0, 3.0, 3.0, 4.0)
    bump("table lamps")


def side_table_with_lamp(f, lx, ly, z0):
    """A small side table between two chairs with a low lamp on top."""
    f.box("side_top", "stone", lx, ly, z0 + 44.0, z0 + 49.0, 44.0, 44.0)
    f.box("side_body", "black", lx, ly, z0 - 2.0, z0 + 44.0, 30.0, 30.0)
    f.box("side_trim", "brass", lx, ly, z0 + 40.0, z0 + 44.0, 32.0, 32.0)
    table_lamp(f, lx, ly, z0 + 49.0)
    bump("side tables")


def chair_pair(f, lx, ly, z0, yaw, rng):
    """Two club chairs facing each other across a low table, with a lamp side table."""
    pf = f.sub(lx, ly, yaw, 0.0)
    club_chair(pf, 0.0, -95.0, z0, yaw=0.0)
    club_chair(pf, 0.0, 95.0, z0, yaw=180.0)
    low_table(pf, 0.0, 0.0, z0, rng)
    side_table_with_lamp(pf, 95.0, 0.0, z0)
    bump("chair pairs")


def booth(f, lx, ly, z0, yaw=0.0):
    """A leather-look booth: a charcoal banquette U round a stone table, with a pendant above."""
    bf = f.sub(lx, ly, yaw, z0)
    W, D = 260.0, 150.0
    bf.box("booth_back", "black", 0.0, -D / 2.0, -2.0, 110.0, W, 24.0)
    bf.box("booth_back_top", "dark_metal", 0.0, -D / 2.0, 110.0, 118.0, W, 28.0)
    for sx in (-1.0, 1.0):
        bf.box("booth_side", "black", sx * (W / 2.0 - 12.0), 20.0, -2.0, 100.0, 24.0, D - 24.0)
    bf.box("booth_seat", "dark_metal", 0.0, -10.0, 40.0, 52.0, W - 48.0, D - 60.0)
    bf.box("booth_table", "stone", 0.0, 45.0, 70.0, 75.0, 150.0, 70.0)
    bf.box("booth_ped", "black", 0.0, 45.0, -2.0, 70.0, 10.0, 10.0)
    bf.cyl("booth_candle", "candle", -30.0, 45.0, 75.0, 88.0, 3.0)
    bf.ell("booth_flame", "bulb_warm", -30.0, 45.0, 91.0, 2.0, 2.0, 3.0)
    bf.cyl("booth_glass", "glass", 30.0, 45.0, 75.0, 86.0, 3.2)
    bf.cyl("booth_cord", "black", 0.0, 10.0, 296.0, 424.0, 1.2)
    bf.cyl("booth_shade", "brass", 0.0, 10.0, 272.0, 300.0, 22.0)
    bf.ell("booth_bulb", "bulb_warm", 0.0, 10.0, 268.0, 4.0, 4.0, 6.0)
    bump("booths")


def bottle_wall(f, lx, ly, z0, yaw=0.0, width=700.0):
    """The back-lit bottle wall: black panel, amber glow backing, glass shelves, bottle rows."""
    bf = f.sub(lx, ly, yaw, z0)
    bf.box("bw_panel", "black", 0.0, -14.0, -2.0, 280.0, width, 28.0)
    bf.box("bw_glow", "counter_glow", 0.0, 1.0, 30.0, 250.0, 1.5, width - 60.0)
    bf.box("bw_mirror", "glass", 0.0, -4.0, 60.0, 220.0, 1.0, width - 100.0)
    rng_b = random.Random(47)
    for s, sz in enumerate((86.0, 156.0, 226.0)):
        bf.box("bw_shelf", "glass", 0.0, 8.0, sz, sz + 3.0, width - 80.0, 16.0)
        bf.box("bw_shelf_light", "shelf_glow", 0.0, 8.0, sz - 5.0, sz - 2.0, width - 84.0, 2.0)
        n = 12
        for i in range(n):
            bx = -width / 2.0 + 70.0 + i * ((width - 140.0) / (n - 1))
            tall = rng_b.random() < 0.3
            h = (34.0 if tall else 22.0) + rng_b.choice((0.0, 3.0, 6.0))
            mk = rng_b.choice(("bottle", "bottle", "glass", "amber"))
            bf.cyl("bw_bottle", mk, bx, 8.0, sz + 3.0, sz + 3.0 + h, 4.2)
            bf.cyl("bw_neck", mk, bx, 8.0, sz + 3.0 + h, sz + 7.0 + h, 1.6)
    # brass frame round the glowing wall
    bf.box("bw_frame_top", "brass", 0.0, 0.0, 252.0, 260.0, width - 40.0, 6.0)
    for sx in (-1.0, 1.0):
        bf.box("bw_frame_side", "brass", sx * (width / 2.0 - 20.0), 0.0, 20.0, 260.0, 6.0, 6.0)
    bump("bottle walls")


def lounge_bar(f, lx, ly, z0, yaw=0.0):
    """The long bar: counter with brass foot rail, stools, the back-lit bottle wall behind,
    glass shelves, two warm pendants."""
    bf = f.sub(lx, ly, yaw, z0)
    W = 700.0
    bf.box("bar_front", "stone_dark", 0.0, 0.0, -2.0, 108.0, W, 60.0)
    bf.box("bar_face_panel", "black", 0.0, 30.5, 10.0, 96.0, W - 40.0, 2.0)
    bf.box("bar_face_trim", "brass", 0.0, 30.5, 92.0, 96.0, W - 40.0, 2.5)
    bf.box("bar_top", "stone", 0.0, 0.0, 108.0, 114.0, W + 20.0, 90.0)
    bf.box("bar_rail", "brass", 0.0, 48.0, 18.0, 24.0, W - 20.0, 4.0)
    bottle_wall(bf, 0.0, -190.0, 0.0, yaw=0.0, width=W)
    for i in range(5):
        sx = -W / 2.0 + 90.0 + i * ((W - 180.0) / 4.0)
        bf.cyl("bar_stool", "dark_metal", sx, 110.0, 58.0, 64.0, 17.0)
        bf.cyl("bar_stool_stem", "black", sx, 110.0, -2.0, 58.0, 2.6)
        bf.cyl("bar_stool_foot", "brass", sx, 110.0, 12.0, 15.0, 14.0)
    for i in range(3):
        gx = -200.0 + i * 200.0
        bf.cyl("bar_glass", "glass", gx, 10.0, 114.0, 124.0, 3.2)
        bf.cyl("bar_pour", "amber", gx, 10.0, 114.0, 119.0, 2.2)
    for sx in (-180.0, 180.0):
        bf.cyl("bar_cord", "black", sx, 0.0, 296.0, 424.0, 1.2)
        bf.cyl("bar_shade", "brass", sx, 0.0, 272.0, 300.0, 26.0)
        bf.ell("bar_bulb", "bulb_warm", sx, 0.0, 268.0, 4.5, 4.5, 6.5)
    bump("bars")


def fireplace(f, lx, ly, z0, yaw=0.0):
    """A stone fireplace: hearth, piers, lintel with a brass mantel, ember bed, chimney breast."""
    ff = f.sub(lx, ly, yaw, z0)
    W = 420.0
    ff.box("fp_hearth", "stone", 0.0, 60.0, -2.0, 10.0, W + 60.0, 170.0)
    for sx in (-1.0, 1.0):
        ff.box("fp_pier", "stone_dark", sx * (W / 2.0 - 30.0), 0.0, 10.0, 190.0, 60.0, 90.0)
    ff.box("fp_lintel", "stone_dark", 0.0, 0.0, 190.0, 230.0, W, 90.0)
    ff.box("fp_mantel", "brass", 0.0, 0.0, 230.0, 238.0, W + 20.0, 100.0)
    ff.box("fp_back", "black", 0.0, -60.0, 10.0, 190.0, W - 120.0, 20.0)
    ff.box("fp_floor", "black", 0.0, -10.0, 10.0, 16.0, W - 120.0, 100.0)
    ff.box("fp_logs", "black", 0.0, -10.0, 16.0, 30.0, 120.0, 40.0)
    ff.cyl("fp_embers", "counter_glow", 0.0, -10.0, 30.0, 35.0, 70.0)
    for k in range(4):
        fx = -51.0 + k * 34.0
        ff.ell("fp_flame", "bulb_amber", fx, -10.0, 48.0, 7.0, 7.0, 16.0)
    # chimney breast rises through the roof line
    ff.box("fp_breast", "stone_dark", 0.0, -40.0, 230.0, 470.0, 200.0, 60.0)
    ff.box("fp_breast_cap", "brass", 0.0, -40.0, 458.0, 470.0, 210.0, 70.0)
    # andirons and a log basket beside it
    for sx in (-60.0, 60.0):
        ff.cyl("fp_dog", "brass", sx, 20.0, 10.0, 44.0, 2.5)
    ff.box("fp_basket", "black", W / 2.0 + 80.0, 0.0, -2.0, 40.0, 70.0, 70.0)
    for i in range(3):
        ff.rod("fp_log", "black", W / 2.0 + 80.0, 0.0, 46.0 + i * 10.0, 60.0, 5.0, yaw=i * 30.0)
    bump("fireplaces")


def fire_pit(f, lx, ly, z0):
    """A round stone fire pit: kerb ring, dark coals, an emissive ember bed and seat ring."""
    f.cyl("fire_base", "stone", lx, ly, z0 - 4.0, z0 + 6.0, 130.0)
    f.cyl("fire_wall", "stone_dark", lx, ly, z0 + 6.0, z0 + 52.0, 120.0)
    f.cyl("fire_coals", "black", lx, ly, z0 + 52.0, z0 + 58.0, 96.0)
    f.cyl("fire_embit", "counter_glow", lx, ly, z0 + 58.0, z0 + 62.0, 70.0)
    for k in range(5):
        a = k * 72.0
        fx, fy = rel(lx, ly, a, 34.0, 0.0)
        f.ell("fire_flame", "bulb_amber", fx, fy, z0 + 72.0, 7.0, 7.0, 14.0)
    for k in range(6):
        a = k * 60.0
        bx, by = rel(lx, ly, a, 210.0, 0.0)
        f.boxc("fire_seat", "dark_metal", bx, by, z0 + 45.0, 60.0, 60.0, 6.0, yaw=a)
        for sx in (-22.0, 22.0):
            ex, ey = rel(bx, by, a, 0.0, sx)
            f.box("fire_seat_leg", "black", ex, ey, z0 - 2.0, z0 + 45.0, 5.0, 5.0)
    bump("fire pits")


def entry_canopy(f, lx, ly, z0, yaw, lounge_name):
    """The lit entry canopy: two slim columns, a deep roof slab with a glowing edge,
    a lit lounge-name band, and a blade sign at the path."""
    cf = f.sub(lx, ly, yaw, z0)
    W, D, H = 900.0, 420.0, 340.0
    for sx in (-1.0, 1.0):
        cf.cyl("ent_col", "steel", sx * (W / 2.0 - 60.0), 0.0, -2.0, H, 12.0)
        cf.cyl("ent_foot", "dark_metal", sx * (W / 2.0 - 60.0), 0.0, -2.0, 10.0, 22.0)
    cf.box("ent_roof", "concrete", 0.0, 0.0, H, H + 36.0, W, D)
    cf.box("ent_fascia", "black", 0.0, -D / 2.0 + 6.0, H - 50.0, H, W, 12.0)
    cf.box("ent_glow", "glow_warm", 0.0, -D / 2.0 - 0.5, H - 44.0, H - 6.0, 1.5, W - 100.0)
    cf.text("ent_name", lounge_name, 0.0, -D / 2.0 - 3.0, H - 25.0, 16.0, (66, 40, 14), yaw=-90.0)
    cf.box("ent_edge", "glow_warm", 0.0, -D / 2.0 + 6.0, H + 2.0, H + 6.0, W - 40.0, 4.0)
    # blade sign on two posts beside the path
    bf = cf.sub(W / 2.0 + 260.0, D / 2.0 + 60.0)
    for sy in (-110.0, 110.0):
        bf.box("blade_post", "black", 0.0, sy, -2.0, 250.0, 10.0, 10.0)
    bf.box("blade_board", "black", 0.0, 0.0, 240.0, 320.0, 10.0, 260.0)
    bf.box("blade_face", "glow_warm", 5.5, 0.0, 248.0, 312.0, 1.0, 246.0)
    bf.text("blade_name", lounge_name, 7.5, 0.0, 280.0, 13.0, (60, 38, 14), yaw=0.0)
    bump("entry canopies")


# ------------------------------------------------------------------ one lounge
def hall(b, cx, cy, pz, lounge_name, rng):
    """The low lounge hall with its bar, bottle wall, chairs, lamps and fireplace."""
    f = Frame(b, cx, cy, pz, 0.0)
    W, D, H = 2600.0, 1300.0, 400.0
    # floor slab and inner floor; roof slab with an overhang; fascia carries the lit name band
    f.box("hall_floor", "stone", 0.0, 0.0, -6.0, 0.5, W + 120.0, D + 120.0)
    f.box("hall_floor_in", "concrete", 0.0, 0.0, 0.5, 4.5, W, D)
    f.box("hall_rug", "black", -350.0, 150.0, 4.5, 6.0, 1100.0, 700.0)
    f.box("hall_rug_trim", "brass", -350.0, 150.0, 6.0, 7.0, 1120.0, 20.0)
    f.box("hall_roof", "concrete", 0.0, 0.0, H, H + 36.0, W + 160.0, D + 160.0)
    f.box("hall_roof_edge", "black", 0.0, 0.0, H - 26.0, H, W + 164.0, D + 164.0)
    f.box("hall_fascia", "black", 0.0, D / 2.0 + 76.0, H - 78.0, H - 26.0, W - 200.0, 6.0)
    f.box("hall_band", "glow_warm", 0.0, D / 2.0 + 79.5, H - 70.0, H - 34.0, W - 280.0, 1.5)
    f.text("hall_name", lounge_name, 0.0, D / 2.0 + 82.0, H - 52.0, 20.0, (66, 40, 14), yaw=90.0)
    # dark stone end walls; glass long sides with slim black mullions
    for sx in (-1.0, 1.0):
        f.box("hall_end", "stone_dark", sx * (W / 2.0 - 30.0), 0.0, 4.0, H - 26.0, 60.0, D)
        f.box("hall_end_cap", "brass", sx * (W / 2.0 - 30.0), 0.0, H - 40.0, H - 26.0, 64.0, D + 4.0)
    for sy in (-1.0, 1.0):
        f.box("hall_glass", "glass", 0.0, sy * (D / 2.0 - 4.0), 4.0, H - 26.0, W - 120.0, 3.0)
        f.box("hall_sill", "black", 0.0, sy * (D / 2.0 - 4.0), 4.0, 22.0, W - 120.0, 8.0)
        f.box("hall_head", "black", 0.0, sy * (D / 2.0 - 4.0), H - 44.0, H - 26.0, W - 120.0, 8.0)
        # interior glow plane just inside the glass so the room reads warm at night
        f.box("hall_glow", "counter_glow", 0.0, sy * (D / 2.0 - 40.0), 40.0, 280.0, W - 200.0, 1.5)
        n = 11
        for i in range(n + 1):
            mx = -W / 2.0 + 60.0 + i * ((W - 120.0) / n)
            f.box("hall_mull", "black", mx, sy * (D / 2.0 - 4.0), 22.0, H - 44.0, 10.0, 8.0)
    # entry doors centred on the front glass, set 2.5 cm proud so no face is coplanar
    f.box("hall_door_l", "glass", -90.0, D / 2.0 - 1.5, 4.0, 290.0, 84.0, 3.0)
    f.box("hall_door_r", "glass", 90.0, D / 2.0 - 1.5, 4.0, 290.0, 84.0, 3.0)
    f.box("hall_door_frame", "brass", 0.0, D / 2.0 - 1.5, 4.0, 296.0, 8.0, 8.0)
    for dx in (-180.0, 180.0):
        f.box("hall_pull", "brass", dx, D / 2.0 + 4.0, 120.0, 220.0, 4.0, 4.0)
    # inside: fireplace on the west wall (facing east into the room), bar with bottle wall
    # on the east, chairs between
    fireplace(f, -W / 2.0 + 190.0, -80.0, 4.0, yaw=-90.0)
    lounge_bar(f, 650.0, -280.0, 4.0, yaw=0.0)
    chair_pair(f, -550.0, 200.0, 4.0, 90.0, rng)
    chair_pair(f, 50.0, 250.0, 4.0, 90.0, rng)
    booth(f, -300.0, -480.0, 4.0, yaw=0.0)
    booth(f, -700.0, -480.0, 4.0, yaw=0.0)
    # two real lights: one over the bar, one at the fireplace (the rest is emissive)
    b.light("hall_light_bar", cx + 650.0, cy - 280.0, pz + 330.0, 220.0, 900.0, (255, 195, 130))
    b.light("hall_light_fire", cx - W / 2.0 + 190.0, cy - 80.0, pz + 300.0, 200.0, 800.0, (255, 170, 110))
    bump("halls")


def terrace(b, cx, cy, pz, lounge_name, rng):
    """The outdoor terrace north of the hall: club chairs, a fire pit, planters, string lights."""
    f = Frame(b, cx, cy, pz, 0.0)
    # terrace stone sits on the pad top, kept inside the pad edge
    f.box("ter_stone", "stone", 0.0, 1205.0, -2.0, 4.0, 3000.0, 770.0)
    f.box("ter_band", "field", 0.0, 1205.0, 4.0, 7.0, 3000.0, 110.0)
    club_chair(f, -900.0, 1250.0, 7.0, yaw=0.0)
    club_chair(f, -900.0, 1450.0, 7.0, yaw=180.0)
    low_table(f, -900.0, 1350.0, 7.0, rng)
    club_chair(f, -100.0, 1250.0, 7.0, yaw=10.0)
    club_chair(f, -100.0, 1450.0, 7.0, yaw=190.0)
    low_table(f, -100.0, 1350.0, 7.0, rng)
    side_table_with_lamp(f, 350.0, 1350.0, 7.0)
    fire_pit(f, 950.0, 1350.0, 7.0)
    for px, py in ((-1450.0, 900.0), (1450.0, 900.0), (-1450.0, 1500.0), (1450.0, 1500.0)):
        planter(f, rng, px, py, 4.0)
    for px in (-600.0, 0.0, 600.0):
        bollard(f, px, 1560.0, 4.0)
    posts = []
    for px, py in ((-1400.0, 880.0), (1400.0, 880.0), (-1400.0, 1560.0), (1400.0, 1560.0)):
        f.cyl("ter_post", "black", px, py, 0.0, 455.0, 3.5)
        f.cyl("ter_cap", "brass", px, py, 451.0, 457.0, 5.0)
        posts.append((cx + px, cy + py, pz + 455.0))
    bump("terrace posts", 4)
    festoon(b, posts[0][0], posts[0][1], posts[0][2], posts[1][0], posts[1][1], posts[1][2])
    festoon(b, posts[2][0], posts[2][1], posts[2][2], posts[3][0], posts[3][1], posts[3][2])
    b.light("ter_light", cx, cy + 1350.0, pz + 320.0, 200.0, 1100.0, (255, 195, 130))
    bump("terraces")


def build_lounge(b, cx, cy, pz, lounge_name, rng):
    """The whole lounge on its pad frame (axis-aligned, centre cx, cy, pad top pz)."""
    f = Frame(b, cx, cy, pz, 0.0)
    hall(b, cx, cy - 150.0, pz, lounge_name, rng)
    terrace(b, cx, cy - 150.0, pz, lounge_name, rng)
    # entry walk south of the hall: paved walk, canopy, blade sign (walk base sits below
    # the grass apron top so the part past the pad edge never floats)
    f.box("ent_walk", "field", 0.0, -1350.0, -5.0, 3.0, 1200.0, 700.0)
    entry_canopy(f, -100.0, -1350.0, 0.0, 0.0, lounge_name)
    # lawn edging and planting round the pad
    for px, py in ((-2000.0, 1300.0), (2000.0, 1300.0), (-2000.0, -1300.0), (2000.0, -1300.0)):
        planter(f, rng, px, py, 0.0)
    for px in (-700.0, -100.0, 500.0):
        bollard(f, px, -950.0, 0.0)
    b.light("lounge_light", cx - 100.0, cy - 1350.0, pz + 380.0, 200.0, 1100.0, (255, 195, 130))


def pad(b, cx, cy, gz, hw, hd):
    """The lounge's ground: a grass apron with a paved pad and a kerb ring. pz is the
    pad top the lounge stands on."""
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


def try_block(b, clear, block, district, lounge_name, rng):
    """Try the block's centre as a lounge site. Returns the lounge centre or None."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    if (cx - hw < x0 + 500.0 or cx + hw > x1 - 500.0
            or cy - hd < y0 + 500.0 or cy + hd > y1 - 500.0):
        return None
    for qx, qy in ((cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd),
                   (cx + hw, cy + hd), (cx, cy)):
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
    foot = min(zs) - 40.0
    gx, gd = hw + 300.0, hd + 300.0
    if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 650.0,
                           what=f"lounge {block} ({district})"):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        pz = pad(local, cx, cy, gz, hw, hd)
        build_lounge(local, cx, cy, pz, lounge_name, rng)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"lounge FAILED on {block} ({district}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 650.0)
    b.merge(local)
    log(f"built {lounge_name} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, pad {pz:.0f})")
    return (cx, cy)


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    lounge_names = Names(CLUB_NAMES, CLUB_STEMS, "pwkx-lounge")
    built = []                  # (district, block, cx, cy)

    for district in DISTRICT_ORDER:
        if len(built) >= MAX_LOUNGES:
            break
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        placed_here = False
        for block in sorted(blocks, key=OP.seed):
            rng = random.Random(OP.seed("pwkx-" + block))
            name = lounge_names.pop()
            at = try_block(batch, clear, block, district, name, rng)
            if at is not None:
                built.append((district, block, at[0], at[1]))
                placed_here = True
                break
        if not placed_here:
            SKIPPED.append(f"{district} (nothing fitted)")
            log(f"{district}: no block had room for a lounge")

    batch.flush()
    log(f"lounges built: {len(built)}/{MAX_LOUNGES} " +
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
