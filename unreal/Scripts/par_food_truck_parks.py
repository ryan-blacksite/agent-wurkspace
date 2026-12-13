"""par_food_truck_parks: Food truck parks in ring 2 and ring 3 (job 374 of the office swarm).

SWARM.md job row 374, word for word:
"| 374 | `par_food_truck_parks` | Food truck parks in ring 2 and ring 3: trucks, shared tables, string lights,
a small stage, lawn games | `pftx_` | `City/Paradise/FoodTrucks` |  | open |"

Governing text (SWARM.md, "Paradise hangouts (369-375, Dec 13)"): more of Ryan's utopia rule
("Dubai + Vegas + Miami + bougie Chicago + Rodeo Drive + Hawaii paradise ... loaded with places to
hang out"), in new places only. Additions only, your own prefix and folder, `city_clear.Clearance`
before every piece, stand on `clear.ground(x, y)`, invented names, no people, no real brands, no
browns on furniture. Never build on Ryan's tower or inside another job's footprint; skip and log
instead. Every RULES.md pass holds (bug pass, cleanup pass, photoreal bar, cross-check by another
AI family).

What it builds (label prefix pftx_, folder City/Paradise/FoodTrucks; existing materials and
engine shapes only, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to four food truck parks: two in ring 2 (gardens, techpark, wellness, oldtown, sports tried
  in that order) and two in ring 3 (campus, market, music, lakeside, cinema, fashion tried in
  that order), one park per district at most, on the first block whose centre fits a clear
  42 x 30 m site (24 m+ inside the block line, flat traced ground, clear of buildings, clear
  of the River Walk keep-out, never in bay water).
- Each park: a grass apron with a paved pad and a kerb ring; three food trucks (cab, box body,
  wheels, lit service window with counter, striped awning with bulbs, menu board, roof plant,
  lit invented name) facing a dining court; long shared tables with benches and parasols;
  string lights between posts over the court; a small stage (platform with steps, finned back
  wall, speaker stacks, light bar, mic stands, lit park name); lawn games (a bocce court and
  two cornhole boards); planters, bins and bollard lights; a lit pylon sign with the park's
  invented name. Repeated parts are instanced (one ISM actor per part); lights cast no
  shadows. No people, no real brands.

Run in the live editor (PC session only, after the ring 2 / ring 3 districts it sits between):
    py "Scripts/par_food_truck_parks.py"
Log: par_food_truck_parks.txt next to this script. Safe to re-run: it destroys every pftx_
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

P = "pftx_"
FOLDER = "City/Paradise/FoodTrucks"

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
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "dark_metal": [PLZ + "M_PLZ_DarkMetal", SF + "MI_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "MI_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass", SF + "M_SF_GlassUpper"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm", SG + "M_SGN_GlowWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "glow_warm": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "glow_white": [SG + "M_SGN_GlowWhite"],
    "wire": [LX + "M_Lifex_Black"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_sage": [LX + "M_Lifex_UmbSage"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "fabric_red": [SF + "MI_SF_AwningRed"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": [PD + "MI_ParkX_Leaf_lime"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_Shrub"],
    "bloom": [PD + "M_ParkX_Bloom"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "bottle": [SF + "MI_SF_Bottle", SF + "M_SF_Glass"],
    "ball_cream": [LX + "M_Lifex_UmbCream"],
    "ball_navy": [LX + "M_Lifex_UmbNavy"],
}

PARK_NAMES = ["Emberline Yard", "Cinder & Clover", "The Copper Fork", "Lantern Row",
              "Saffron Court", "The Night Ladle"]
TRUCK_NAMES = ["The Copper Ladle", "Ember & Rye", "Moonlight Noodles", "Salt & Citrus",
               "Smoke & Honey", "The Paper Cone", "Juniper Fry", "Golden Hour Grill",
               "The Little Ember", "Porch & Pepper", "Cinder Cart", "The Sable Skillet",
               "Wren & Rye", "Fig Leaf Fry", "Tamarind Truck", "The Gilded Bun"]
TRUCK_STEMS = ["Alder", "Copper", "Ember", "Juniper", "Marlow", "Nettle", "Saffron",
               "Vellum", "Quince", "Halcyon", "Orchard", "Sable", "Wren", "Cinder"]
TRUCK_TAILS = ["Grill", "Cart", "Ladle", "Oven", "Canteen", "Kitchen"]
ACCENTS = ["fabric_navy", "fabric_sage", "fabric_red"]
AWNINGS = ["fabric_navy", "fabric_cream", "fabric_sage"]

RING2_ORDER = ["gardens", "techpark", "wellness", "oldtown", "sports"]
RING3_ORDER = ["campus", "market", "music", "lakeside", "cinema", "fashion"]
SITE_W, SITE_D = 4200.0, 3000.0   # one park's site, 42 x 30 m
FLAT_TOL = 200.0                  # max ground spread under a park (cm)
WATER_TOL = 5.0
MAX_PARKS = 4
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
            n = f"The {self.rng.choice(self.stems)} {self.rng.choice(TRUCK_TAILS)}"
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


NO_SHADOW = ("glow", "bulb", "glass", "wire", "bloom", "flower", "ball_")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A park builds into its own Batch, merged only
    when the whole park succeeds."""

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
    """A market parasol: a black pole, four sloped fabric panels and a brass finial."""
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


def waste_bin(f, lx, ly, z0):
    """A dark-metal litter bin with a lid, beside the tables."""
    f.cyl("bin_body", "dark_metal", lx, ly, z0, z0 + 84.0, 26.0)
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


def long_table(f, lx, ly, z0, yaw=0.0, umbrella=True):
    """A long shared table: a stone top on steel frames, bench seats both sides, an
    optional parasol, plates and cups down its length."""
    tf = f.sub(lx, ly, yaw, z0)
    W, D, H = 360.0, 110.0, 75.0
    tf.box("table_top", "stone_white", 0.0, 0.0, H, H + 5.0, W, D)
    tf.box("table_edge", "dark_metal", 0.0, 0.0, H - 4.0, H, W + 4.0, D + 4.0)
    for sx in (-1.0, 1.0):
        tf.box("table_leg", "black", sx * (W / 2.0 - 14.0), 0.0, -2.0, H - 4.0, 6.0, D - 12.0)
    tf.box("table_stretcher", "black", 0.0, 0.0, 20.0, 24.0, W - 28.0, 5.0)
    for sy in (-1.0, 1.0):                          # bench seats, 45 cm high
        tf.box("table_bench", "steel", 0.0, sy * (D / 2.0 + 32.0), 43.0, 48.0, W - 20.0, 34.0)
        for sx in (-1.0, 1.0):
            tf.box("table_bench_leg", "black", sx * (W / 2.0 - 30.0), sy * (D / 2.0 + 32.0),
                   -2.0, 43.0, 6.0, 28.0)
    for i in range(4):                              # place settings down the table
        px = -135.0 + i * 90.0
        for py in (-28.0, 28.0):
            tf.cyl("table_plate", "stone_white", px, py, H + 5.0, H + 6.5, 13.0)
            tf.cyl("table_cup", "glass", px + 18.0, py, H + 5.0, H + 14.0, 3.4)
    if umbrella:
        tf.cyl("table_umb_pole", "black", 0.0, 0.0, H + 5.0, H + 235.0, 2.2)
        for k in range(4):
            a = k * 90.0
            cx, cy = rel(0.0, 0.0, a, 66.0, 0.0)
            tf.boxc("table_umb_panel", "fabric_cream", cx, cy, H + 223.0 + k * 0.12,
                    140.0, 190.0, 2.0, yaw=a, pitch=-12.0)
        tf.cyl("table_umb_finial", "brass", 0.0, 0.0, H + 235.0, H + 247.0, 3.0)
    bump("shared tables")


# ------------------------------------------------------------------ the food truck
def food_truck(f, lx, ly, z0, name, accent, awning):
    """A food truck: cab, box body, wheels, a lit service window with a counter, an
    awning with bulbs, a menu board, roof vents and a lit name sign. Its service side
    faces local -x (turn the frame yaw 90 so it faces the dining court)."""
    tf = f.sub(lx, ly, 0.0, z0)
    W = 230.0
    hx = W / 2.0
    for wy in (-190.0, 205.0):                      # wheels, axis along x
        for wx in (-hx + 12.0, hx - 12.0):
            tf.rod("trk_tyre", "black", wx, wy, 34.0, 24.0, 34.0, pitch=90.0)
            tf.rod("trk_hub", "steel", wx + (14.0 if wx > 0 else -14.0), wy, 34.0, 6.0, 15.0,
                   pitch=90.0)
    tf.box("trk_chassis", "dark_metal", 0.0, -20.0, 40.0, 58.0, W - 26.0, 570.0)
    tf.box("trk_body", "stone_white", 0.0, -75.0, 58.0, 282.0, W, 450.0)
    tf.box("trk_roof", "steel", 0.0, -75.0, 282.0, 294.0, W - 8.0, 442.0)
    tf.box("trk_skirt", "dark_metal", 0.0, -75.0, 58.0, 86.0, W + 4.0, 446.0)
    tf.box("trk_band", accent, 0.0, -75.0, 90.0, 116.0, W + 4.0, 446.0)
    tf.box("trk_cab", "stone_white", 0.0, 225.0, 58.0, 196.0, W - 20.0, 150.0)
    tf.box("trk_cab_roof", "steel", 0.0, 225.0, 196.0, 206.0, W - 26.0, 142.0)
    tf.box("trk_hood", "stone_white", 0.0, 292.0, 58.0, 92.0, W - 20.0, 24.0)
    tf.boxc("trk_windshield", "glass", 0.0, 301.0, 160.0, W - 40.0, 3.0, 62.0, pitch=-12.0)
    for sx in (-1.0, 1.0):
        tf.boxc("trk_cab_win", "glass", sx * (hx - 7.0), 228.0, 152.0, 2.0, 74.0, 52.0)
    tf.box("trk_bumper", "dark_metal", 0.0, 303.0, 46.0, 66.0, W - 8.0, 10.0)
    tf.box("trk_grille", "black", 0.0, 301.0, 70.0, 88.0, 90.0, 5.0)
    for k in range(3):
        tf.box("trk_grille_slat", "steel", 0.0, 304.0, 72.0 + k * 5.0, 75.0 + k * 5.0, 86.0, 2.0)
    for sx in (-1.0, 1.0):
        tf.box("trk_headlight", "glow_white", sx * 72.0, 304.0, 74.0, 86.0, 22.0, 3.0)
    # the service window, counter and interior glow
    sy0, sy1 = -250.0, -30.0
    tf.box("trk_win", "glow_warm", -hx - 1.5, (sy0 + sy1) / 2.0, 148.0, 236.0, 2.0, sy1 - sy0)
    tf.box("trk_win_head", "black", -hx - 3.0, (sy0 + sy1) / 2.0, 236.0, 244.0, 4.0, sy1 - sy0 + 14.0)
    tf.box("trk_win_sill", "black", -hx - 3.0, (sy0 + sy1) / 2.0, 140.0, 148.0, 4.0, sy1 - sy0 + 14.0)
    for sy in (sy0 - 4.0, sy1 + 4.0):
        tf.box("trk_win_jamb", "black", -hx - 3.0, sy, 148.0, 236.0, 4.0, 8.0)
    for sy in (-180.0, -106.0):
        tf.box("trk_win_mull", "black", -hx - 4.0, sy, 148.0, 236.0, 3.0, 5.0)
    tf.box("trk_counter", "steel", -hx - 14.0, (sy0 + sy1) / 2.0, 140.0, 147.0, 30.0,
            sy1 - sy0 + 20.0)
    for i in range(6):                              # bottles on the counter, lit from behind
        sy = sy0 + 22.0 + i * 33.0
        tf.cyl("trk_bottle", "bottle", -hx - 20.0, sy, 147.0, 171.0, 4.5)
    # awning, bulbs and valance
    n = 6
    for i in range(n):
        sy = sy0 + (i + 0.5) * (sy1 - sy0) / n
        mk = awning if i % 2 == 0 else "fabric_cream"
        tf.boxc("trk_awning", mk, -hx - 56.0, sy, 246.0, 112.0, (sy1 - sy0) / n, 2.0, pitch=10.0)
    tf.box("trk_valance", awning, -hx - 112.0, (sy0 + sy1) / 2.0, 228.0, 236.0, 2.0, sy1 - sy0)
    for i in range(7):
        sy = sy0 + 16.0 + i * (sy1 - sy0 - 32.0) / 6.0
        tf.ell("trk_bulb", "bulb_warm", -hx - 104.0, sy, 228.0, 3.0, 3.0, 4.0)
    # menu board on the body, beside the window: butts the body face, lines butt the board
    tf.box("trk_menu", "black", -hx - 2.0, 55.0, 150.0, 226.0, 4.0, 70.0)
    for i in range(4):
        tf.box("trk_menu_line", "glow_white", -hx - 4.5, 55.0, 196.0 - i * 14.0, 199.0 - i * 14.0,
               1.0, 46.0)
    # roof plant and the lit name sign
    tf.box("trk_vent", "steel", 40.0, 40.0, 294.0, 316.0, 40.0, 40.0)
    tf.box("trk_vent", "steel", 40.0, -20.0, 294.0, 310.0, 36.0, 36.0)
    tf.box("trk_ac", "steel", 20.0, 100.0, 294.0, 322.0, 70.0, 54.0)
    tf.box("trk_sign_frame", "black", -40.0, -160.0, 294.0, 330.0, 6.0, 200.0)
    tf.box("trk_sign_face", "glow_warm", -43.5, -160.0, 298.0, 326.0, 1.0, 190.0)
    tf.text("trk_name", name, -46.0, -160.0, 312.0, 13.0, (70, 42, 16), yaw=180.0)
    # stools at the counter, an A-frame menu on the ground, a warm light
    for sy in (-190.0, -110.0):
        tf.cyl("trk_stool", "steel", -hx - 60.0, sy, 60.0, 64.0, 15.0)
        tf.cyl("trk_stool_stem", "black", -hx - 60.0, sy, -2.0, 60.0, 3.0)
        tf.cyl("trk_stool_foot", "black", -hx - 60.0, sy, -2.0, 1.0, 11.0)
    af = tf.sub(-hx - 170.0, 80.0)
    for sx in (-1.0, 1.0):
        af.boxc("trk_aframe", "black", sx * 7.0, 0.0, 45.0, 3.0, 50.0, 88.0, pitch=sx * 10.0)
    af.box("trk_aframe_face", "glow_white", -9.0, 0.0, 12.0, 78.0, 1.0, 40.0)
    tf.light("trk_light", -hx - 90.0, -140.0, 250.0, 220.0, 650.0, (255, 200, 140))
    bump("food trucks")


# ------------------------------------------------------------------ stage, games, sign
def stage(f, lx, ly, z0, park_name):
    """A small stage: a stone platform with steps, a finned back wall with the park's
    lit name, speaker stacks, a light bar with glowing cans, and two mic stands."""
    sf = f.sub(lx, ly, 0.0, z0)
    W, D, H = 700.0, 500.0, 60.0
    sf.box("stg_deck", "stone", 0.0, 0.0, -2.0, H, W, D)
    sf.box("stg_deck_top", "concrete", 0.0, 0.0, H, H + 3.0, W - 8.0, D - 8.0)
    sf.box("stg_skirt", "dark_metal", 0.0, D / 2.0, -2.0, H, W, 6.0)
    for i in range(3):                              # steps up the front, each 20 cm
        sf.box("stg_step", "stone", 0.0, D / 2.0 + 30.0 + i * 30.0, -2.0, 20.0 * (i + 1),
               200.0, 30.0)
    # back wall: dark fins with pale panels between, a lit name band on top
    for i in range(7):
        fx = -W / 2.0 + 40.0 + i * ((W - 80.0) / 6.0)
        sf.box("stg_fin", "dark_metal", fx, -D / 2.0 + 10.0, H, H + 380.0, 14.0, 24.0)
    sf.box("stg_wall", "concrete", 0.0, -D / 2.0 - 4.0, H, H + 360.0, W - 40.0, 12.0)
    # the name band butts the wall's front face (-D/2 + 2): no floating gap
    sf.box("stg_band", "black", 0.0, -D / 2.0 + 6.0, H + 300.0, H + 356.0, W - 80.0, 8.0)
    sf.box("stg_band_face", "glow_warm", 0.0, -D / 2.0 + 10.5, H + 306.0, H + 350.0, 1.0,
            W - 120.0)
    # the name sits just off the band face, turned to face the dining court (+y)
    sf.text("stg_name", park_name, 0.0, -D / 2.0 + 12.0, H + 328.0, 22.0, (66, 40, 14), yaw=90.0)
    # speaker stacks flanking the deck
    for sx in (-1.0, 1.0):
        sf.box("stg_spk_lo", sx * (W / 2.0 + 90.0), -D / 2.0 + 120.0, -2.0, 130.0, 90.0, 90.0)
        sf.box("stg_spk_hi", sx * (W / 2.0 + 90.0), -D / 2.0 + 120.0, 130.0, 220.0, 80.0, 80.0)
        sf.box("stg_spk_cone", sx * (W / 2.0 + 90.0), -D / 2.0 + 165.0, 40.0, 100.0, 50.0, 3.0)
        sf.box("stg_spk_cone", sx * (W / 2.0 + 90.0), -D / 2.0 + 160.5, 150.0, 195.0, 44.0, 3.0)
    # light bar over the deck: a truss with three glowing cans and one real light
    for sx in (-1.0, 1.0):
        sf.cyl("stg_post", "black", sx * (W / 2.0 - 40.0), -D / 2.0 + 40.0, H, H + 420.0, 5.0)
    sf.box("stg_truss", "dark_metal", 0.0, -D / 2.0 + 40.0, H + 400.0, H + 430.0, W - 80.0, 12.0)
    for i, mk in enumerate(("bulb_warm", "bulb_amber", "bulb_warm")):
        sf.cyl("stg_can", "black", -200.0 + i * 200.0, -D / 2.0 + 60.0, H + 360.0, H + 400.0, 12.0)
        sf.cyl("stg_can_glow", mk, -200.0 + i * 200.0, -D / 2.0 + 60.0, H + 356.0, H + 362.0, 10.0)
    sf.light("stg_light", 0.0, 60.0, H + 380.0, 260.0, 900.0, (255, 214, 170))
    # two mic stands on the deck (no people, no instruments left out)
    for sx in (-1.0, 1.0):
        sf.cyl("stg_mic_base", "black", sx * 120.0, 60.0, H + 3.0, H + 6.0, 16.0)
        sf.cyl("stg_mic_pole", "black", sx * 120.0, 60.0, H + 6.0, H + 150.0, 2.0)
        sf.rod("stg_mic_boom", "black", sx * 120.0, 60.0, H + 150.0, 60.0, 1.6, pitch=70.0)
        sf.ell("stg_mic", "dark_metal", sx * 120.0 + 28.0, 60.0, H + 161.0, 5.0, 5.0, 8.0)
    bump("stages")


def bocce(f, lx, ly, z0, yaw=0.0):
    """A bocce court: a kerb border, pale gravel infill, and four balls (two a side)."""
    bf = f.sub(lx, ly, yaw, z0)
    W, D = 1200.0, 300.0
    bf.box("boc_soil", "soil", 0.0, 0.0, -8.0, 0.0, W + 60.0, D + 60.0)
    bf.box("boc_infill", "field", 0.0, 0.0, 0.0, 4.0, W, D)
    bf.box("boc_kerb_n", "kerb", 0.0, D / 2.0 + 15.0, -8.0, 22.0, W + 60.0, 30.0)
    bf.box("boc_kerb_s", "kerb", 0.0, -D / 2.0 - 15.0, -8.0, 22.0, W + 60.0, 30.0)
    bf.box("boc_kerb_e", "kerb", W / 2.0 + 15.0, 0.0, -8.0, 22.0, 30.0, D + 60.0)
    bf.box("boc_kerb_w", "kerb", -W / 2.0 - 15.0, 0.0, -8.0, 22.0, 30.0, D + 60.0)
    for i, (mk, bx) in enumerate((("ball_cream", -320.0), ("ball_cream", -260.0),
                                  ("ball_navy", 240.0), ("ball_navy", 310.0))):
        bf.ell("boc_ball", mk, bx, -40.0 + i * 30.0, 13.0, 9.0, 9.0, 9.0)
    bf.ell("boc_jack", "flower_red", 20.0, 10.0, 9.0, 5.0, 5.0, 5.0)
    bump("bocce courts")


def cornhole(f, lx, ly, z0, yaw=0.0):
    """A cornhole board: a sloped pale board on legs with a dark hole inset near the
    raised end, and two toss bags on the pad. The board slopes from 34 cm at local
    -x down to 12 cm at local +x (positive pitch lowers local +x)."""
    cf = f.sub(lx, ly, yaw, z0)
    ang = 9.6                                   # atan2(34 - 12, 130)
    cf.box("cor_base", "dark_metal", 0.0, 0.0, -2.0, 8.0, 130.0, 70.0)
    cf.box("cor_board", "stone_white", 0.0, 0.0, 21.0, 25.0, 130.0, 70.0, pitch=ang)
    # hole on the raised half, flush with the sloped top: top plane at lx -28 is
    # 23 + tan(9.6) * 28 + 2 ~= 29.7, so the inset sits 29.5..30.0 with the same pitch
    cf.box("cor_hole", "black", -28.0, 0.0, 29.5, 30.0, 20.0, 20.0, pitch=ang)
    cf.box("cor_leg_hi", "black", -52.0, 0.0, 8.0, 30.0, 5.0, 60.0)
    cf.box("cor_leg_lo", "black", 52.0, 0.0, 8.0, 14.0, 5.0, 60.0)
    for i, mk in enumerate(("fabric_navy", "fabric_red")):
        cf.box("cor_bag", mk, 90.0 + i * 26.0, -14.0 + i * 28.0, 8.0, 15.0, 22.0, 22.0,
               yaw=12.0 * (i - 0.5))
    bump("cornhole boards")


def pylon(f, lx, ly, z0, park_name):
    """A lit pylon sign at the park's street corner: two posts and a glow-faced board."""
    sf = f.sub(lx, ly, 0.0, z0)
    for sy in (-110.0, 110.0):
        sf.box("py_post", "black", 0.0, sy, -2.0, 209.0, 8.0, 8.0)
    sf.box("py_board", "black", 0.0, 0.0, 208.0, 262.0, 8.0, 250.0)
    sf.box("py_face", "glow_warm", 4.5, 0.0, 214.0, 256.0, 1.0, 238.0)
    sf.text("py_name", park_name, 6.5, 0.0, 235.0, 14.0, (60, 38, 14), yaw=0.0)
    bump("pylon signs")


# ------------------------------------------------------------------ one park
def build_park(b, cx, cy, pz, park_name, names, rng):
    """The whole park on its pad frame (axis-aligned, centre cx, cy, pad top pz)."""
    f = Frame(b, cx, cy, pz, 0.0)
    # the truck row along the north half, service sides facing the court (frame yaw 90
    # turns each truck's local -x to world -y, i.e. toward the tables)
    for i, u in enumerate((-1200.0, 0.0, 1200.0)):
        food_truck(Frame(b, cx + u, cy + 700.0, pz, 90.0), 0.0, 0.0, 0.0, names.pop(),
                   ACCENTS[i % len(ACCENTS)], AWNINGS[i % len(AWNINGS)])
    # the dining court: shared tables under string lights
    long_table(f, -650.0, -150.0, 0.0, yaw=0.0, umbrella=True)
    long_table(f, 650.0, -150.0, 0.0, yaw=0.0, umbrella=(rng.random() < 0.5))
    parasol(f, 0.0, -150.0, 0.0, mk="fabric_sage")
    posts = []
    for px, py in ((-1500.0, -650.0), (1500.0, -650.0), (-1500.0, 350.0), (1500.0, 350.0)):
        f.cyl("fest_post", "black", px, py, -2.0, 460.0, 3.5)
        f.cyl("fest_cap", "brass", px, py, 456.0, 462.0, 5.0)
        f.ell("fest_finial", "brass", px, py, 468.0, 4.0, 4.0, 6.0)
        posts.append((cx + px, cy + py, pz + 460.0))
    bump("festoon posts", 4)
    festoon(b, posts[0][0], posts[0][1], posts[0][2], posts[1][0], posts[1][1], posts[1][2])
    festoon(b, posts[2][0], posts[2][1], posts[2][2], posts[3][0], posts[3][1], posts[3][2])
    # stage east, lawn games west
    stage(f, 1400.0, -950.0, 0.0, park_name)
    bocce(f, -1350.0, -950.0, 0.0)
    cornhole(f, -1900.0, -150.0, 0.0, yaw=90.0)
    cornhole(f, -800.0, -150.0, 0.0, yaw=90.0)
    # planting, bins and bollards
    for px, py in ((-1950.0, 1250.0), (1950.0, 1250.0), (-1950.0, -1350.0), (1950.0, -1350.0)):
        planter(f, rng, px, py, 0.0)
    waste_bin(f, -1050.0, -150.0, 0.0)
    waste_bin(f, 1050.0, -150.0, 0.0)
    for px in (-900.0, -300.0, 300.0, 900.0):
        bollard(f, px, -1350.0, 0.0)
    # the pylon sign at the south-east corner, facing the street
    pylon(f, 1850.0, -1350.0, 0.0, park_name)
    b.light("park_light", cx, cy - 150.0, pz + 300.0, 220.0, 1400.0, (255, 205, 150))


def pad(b, cx, cy, gz, hw, hd):
    """The park's ground: a grass apron with a paved pad and a kerb ring. pz is the
    pad top the park stands on."""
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


def try_block(b, clear, block, district, park_name, names, rng):
    """Try the block's centre as a park site. Returns the park centre or None."""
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
                          what=f"park {block} ({district})"):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        pz = pad(local, cx, cy, gz, hw, hd)
        build_park(local, cx, cy, pz, park_name, names, rng)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"park FAILED on {block} ({district}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 650.0)
    b.merge(local)
    log(f"built {park_name} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, pad {pz:.0f})")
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
    truck_names = Names(TRUCK_NAMES, TRUCK_STEMS, "pftx-truck")
    park_names = Names(PARK_NAMES, TRUCK_STEMS, "pftx-park")
    built = []                  # (district, block, cx, cy)

    for order, ring in ((RING2_ORDER, "ring 2"), (RING3_ORDER, "ring 3")):
        want = 2
        have = sum(1 for d, _, _, _ in built if d in order)
        for district in order:
            if have >= want or len(built) >= MAX_PARKS:
                break
            try:
                blocks = OP.district_blocks(district)
            except Exception as e:  # noqa: BLE001
                log(f"skip district {district}: {e}")
                SKIPPED.append(f"{district} (no blocks)")
                continue
            placed_here = False
            for block in sorted(blocks, key=OP.seed):
                rng = random.Random(OP.seed("pftx-" + block))
                name = park_names.pop()
                at = try_block(batch, clear, block, district, name, truck_names, rng)
                if at is not None:
                    built.append((district, block, at[0], at[1]))
                    have += 1
                    placed_here = True
                    break
            if not placed_here:
                SKIPPED.append(f"{district} (nothing fitted)")
                log(f"{district}: no block had room for a park")
        log(f"{ring}: {sum(1 for d, _, _, _ in built if d in order)} parks")

    batch.flush()
    log(f"parks built: {len(built)}/{MAX_PARKS} " +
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
