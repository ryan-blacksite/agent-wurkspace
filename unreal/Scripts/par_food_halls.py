"""par_food_halls: Open-sided food halls in ring 2 (job 582 of the office swarm).

SWARM.md job row 582, word for word:
"| 582 | `par_food_halls` | Open-sided food halls in ring 2: a steel and glass shed, counters with invented
names, long shared tables, a central bar, string lights, a terrace | `pfhx_` | `City/Paradise/FoodHalls` |
|  | open |"

Governing text (SWARM.md, "More utopia (573-592, Dec 13): add-only", plus the City build-out rules):
Ryan's utopia rule: tons of places to hang out, added in everywhere, nothing torn out. Additions only,
your own prefix and folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`,
skip and log where that finds nothing usable. Invented names, no people, no real brands, no browns on
furniture, never Ryan's tower, never inside another job's footprint, clear of every earlier hangout and
paradise job's pieces. Every RULES.md pass holds. No final pass.

What it builds (label prefix pfhx_, folder City/Paradise/FoodHalls; existing materials and engine shapes
only, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to three open-sided food halls in ring 2 (techpark, oldtown, sports tried first, then gardens,
  wellness; hillside is left out: its lots are too steep for a flat shed floor), one hall per district
  at most, on the first block whose centre fits a clear apron (46 x 42 m, well inside the block line,
  flat traced ground, clear of buildings, clear of the River Walk keep-out, never in bay water).
- Each hall: a paved pad on a stone plinth with a kerb ring and grass apron; a steel-and-glass shed
  (eight square steel columns plus two south edge posts, beams, a flat roof slab with glass skylights,
  a lit name fascia on the south face, glass wind screens on the north and short east/west ends, the
  south side open to the terrace); six food counters (four along the north wall, one at each short
  end) with stone bodies, steel tops, finned fronts, lit fascia names, menu boards and rear shelves
  with bottles and jars; a central bar island (stone base, dark top, foot rail, bottle shelves,
  pendant bulbs, stools, a lit bar name); long shared tables with benches, plates and cups inside;
  string lights under the roof and over the terrace; a south terrace deck with a glass rail, three
  umbrella tables, planters, bollard lights and bins; a lit pylon sign with the hall's invented name
  at the apron corner. Repeated parts are instanced (one ISM actor per part); lights cast no
  shadows. No people, no real brands, no browns.

Run in the live editor (PC session only, after the ring 2 districts it sits between):
    py "Scripts/par_food_halls.py"
Log: par_food_halls.txt next to this script. Safe to re-run: it destroys every pfhx_ actor first.
Model: Muse Ember 1.1 Free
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

P = "pfhx_"
FOLDER = "City/Paradise/FoodHalls"

LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
# Every path below was checked against unreal/Content/ on this branch. First choice first;
# load_materials() stops the run before anything is destroyed if a key has no existing asset.
MATS = {
    "grass": [PD + "MI_ParkX_Grass"],
    "pave": [PD + "MI_ParkX_Pave"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "stone": [PLZ + "M_PLZ_Stone", RB + "M_RB_PathGranite"],
    "stone_white": [PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "dark_metal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass", SF + "M_SF_GlassUpper"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm", SG + "M_SGN_GlowWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "glow_warm": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "glow_white": [SG + "M_SGN_GlowWhite"],
    "wire": [LX + "M_Lifex_Wire", LX + "M_Lifex_Black"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_sage": [LX + "M_Lifex_UmbSage"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_Shrub"],
    "bloom": [PD + "M_ParkX_Bloom"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
}

HALL_NAMES = ["The Ember Hall", "Saffron Exchange", "Lantern Pantry", "The Gilded Ladle",
              "Cinder Commons", "Marlow Market Hall", "The Copper Fork Hall",
              "Halcyon Larder"]
BAR_NAMES = ["The Copper Bar", "Ember Bar", "The Night Ladle Bar", "Porch Bar",
             "Saffron Bar", "The Little Ember Bar"]
COUNTER_NAMES = ["Salt & Citrus", "Ember & Rye", "Moonlight Noodles", "Smoke & Honey",
                 "The Paper Cone", "Juniper Fry", "Golden Hour Grill", "Fig Leaf Fry",
                 "Porch & Pepper", "Cinder Cart", "Wren & Rye", "Tamarind Truck",
                 "The Gilded Bun", "Sable Skillet", "Quince & Co", "Marlow Oven"]
COUNTER_STEMS = ["Alder", "Copper", "Ember", "Juniper", "Marlow", "Nettle", "Saffron",
                 "Vellum", "Quince", "Halcyon", "Orchard", "Sable", "Wren", "Cinder"]
COUNTER_TAILS = ["Grill", "Kitchen", "Pantry", "Ladle", "Oven", "Canteen"]

RING2_ORDER = ["techpark", "oldtown", "sports", "gardens", "wellness"]
SITE_HW, SITE_HD = 2300.0, 2100.0     # apron half extents (46 x 42 m site)
PAD_HW, PAD_HD, PAD_Y = 2000.0, 1800.0, 100.0   # paved pad, centre offset north of the site centre
HALL_Y = 650.0                        # hall centre offset north of the site centre
HALL_HW, HALL_HD = 1800.0, 1200.0     # shed footprint (36 x 24 m)
FLAT_TOL = 300.0                      # max ground spread under a site (cm)
WATER_TOL = 5.0
MAX_HALLS = 3
MAX_LIGHTS = 24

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
            n = f"{self.rng.choice(self.stems)} {self.rng.choice(self.tails)}"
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


NO_SHADOW = ("glow", "bulb", "glass", "wire", "bloom", "flower")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A hall builds into its own Batch, merged only
    when the whole hall succeeds."""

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
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (0 faces +x)."""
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
def planter(f, rng, lx, ly, z0):
    """A round stone planter with soil and an irregular shrub (three offset clumps)."""
    f.cyl("pl_plinth", "stone", lx, ly, z0 - 2.0, z0 + 8.0, 44.0)
    f.cyl("pl_body", "planter", lx, ly, z0 + 8.0, z0 + 62.0, 38.0)
    f.cyl("pl_lip", "planter", lx, ly, z0 + 62.0, z0 + 70.0, 42.0)
    f.cyl("pl_soil", "soil", lx, ly, z0 + 70.0, z0 + 72.0, 34.0)
    f.ell("pl_shrub", "shrub", lx, ly, z0 + 100.0, 34.0, 34.0, 28.0)
    f.ell("pl_shrub2", "shrub", lx + 18.0, ly + 10.0, z0 + 92.0, 24.0, 24.0, 20.0)
    f.ell("pl_shrub3", "shrub", lx - 16.0, ly - 12.0, z0 + 94.0, 22.0, 22.0, 19.0)
    for k in range(6):
        x, y = rel(lx, ly, k * 60.0 + rng.uniform(-8.0, 8.0), 27.0, 0.0)
        f.ell("pl_flower", rng.choice(("flower_white", "flower_red", "flower_gold", "bloom")), x, y,
              z0 + 76.0, 7.0, 7.0, 5.0)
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
    """A dark-metal litter bin with a lid."""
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


def shared_table(f, lx, ly, z0, yaw=0.0, umbrella=False, mk="fabric_cream"):
    """A long shared table: a pale stone top on dark steel frames, bench seats both
    sides, plates and cups down its length, and an optional parasol."""
    tf = f.sub(lx, ly, yaw, z0)
    W, D, H = 360.0, 110.0, 75.0
    tf.box("table_top", "stone_white", 0.0, 0.0, H, H + 5.0, W, D)
    tf.box("table_edge", "dark_metal", 0.0, 0.0, H - 4.0, H, W + 4.0, D + 4.0)
    for sx in (-1.0, 1.0):
        tf.box("table_leg", "black", sx * (W / 2.0 - 14.0), 0.0, -2.0, H - 4.0, 6.0, D - 12.0)
    tf.box("table_stretcher", "black", 0.0, 0.0, 20.0, 24.0, W - 28.0, 5.0)
    for sy in (-1.0, 1.0):                          # bench seats, 43..48 cm high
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
            tf.boxc("table_umb_panel", mk, cx, cy, H + 223.0 + k * 0.12,
                    140.0, 190.0, 2.0, yaw=a, pitch=-12.0)
        tf.cyl("table_umb_finial", "brass", 0.0, 0.0, H + 235.0, H + 247.0, 3.0)
    bump("shared tables")


# ------------------------------------------------------------------ counters and bar
def counter(cf, name, rng):
    """One food counter in its own frame: local +x along the counter, the serving front
    faces local -y, the kitchen shelf stands behind it at local +y. cf sits on the floor."""
    W, D = 680.0, 95.0
    fy = -D / 2.0                                   # front face
    cf.box("cnt_kick", "black", 0.0, fy + 7.0, 0.0, 12.0, W - 40.0, 3.0)
    cf.box("cnt_body", "stone_white", 0.0, 0.0, 12.0, 102.0, W, D)
    cf.box("cnt_top", "concrete", 0.0, 0.0, 102.0, 110.0, W + 24.0, D + 24.0)
    cf.box("cnt_edge", "dark_metal", 0.0, fy - 12.0, 98.0, 102.0, W + 24.0, 3.0)
    for i in range(5):                              # finned front, butt on the front face
        fx = -W / 2.0 + 70.0 + i * ((W - 140.0) / 4.0)
        cf.box("cnt_fin", "steel", fx, fy - 1.0, 12.0, 98.0, 8.0, 2.0)
    # lit fascia name on the front face: board, glow face, text just off the face
    cf.box("cnt_sign", "black", -30.0, fy - 1.5, 76.0, 100.0, W - 160.0, 3.0)
    cf.box("cnt_sign_face", "glow_warm", -30.0, fy - 3.5, 79.0, 97.0, W - 190.0, 1.0)
    cf.text("cnt_name", name, -30.0, fy - 5.0, 88.0, 12.0, (62, 40, 16), yaw=270.0)
    # menu board on the front face, lit lines butt the board face
    cf.box("cnt_menu", "black", W / 2.0 - 62.0, fy - 2.0, 30.0, 70.0, 90.0, 4.0)
    for i in range(3):
        cf.box("cnt_menu_line", "glow_white", W / 2.0 - 62.0, fy - 4.5,
               60.0 - i * 11.0, 62.5 - i * 11.0, 64.0, 1.0)
    # bottles along the back of the counter top, and jars on the rear shelves
    for i in range(6):
        bx = -W / 2.0 + 60.0 + i * ((W - 200.0) / 5.0)
        cf.cyl("cnt_bottle", "bottle", bx, 18.0, 110.0, 132.0, 4.5)
    for sx in (-1.0, 1.0):
        cf.box("cnt_upright", "dark_metal", sx * (W / 2.0 - 24.0), 150.0, 0.0, 196.0, 8.0, 30.0)
    for sz in (112.0, 154.0):
        cf.box("cnt_shelf", "steel", 0.0, 150.0, sz, sz + 5.0, W - 40.0, 34.0)
        cf.box("cnt_shelf_glow", "glow_warm", 0.0, 150.0 - 17.5, sz - 3.0, sz - 1.5, W - 60.0, 1.0)
        for i in range(7):
            jx = -W / 2.0 + 50.0 + i * ((W - 100.0) / 6.0)
            cf.cyl("cnt_jar", rng.choice(("bottle", "glass")), jx, 150.0, sz + 5.0, sz + 23.0, 6.0)
    cf.box("cnt_back_low", "dark_metal", 0.0, 150.0, 12.0, 112.0, W - 40.0, 26.0)
    bump("counters")


def central_bar(f, bar_name):
    """The central bar island. f is the hall frame (floor at local z 0)."""
    bf = f.sub(0.0, 150.0, 0.0, 0.0)
    W, D = 1500.0, 620.0
    fy = -D / 2.0
    bf.box("bar_kick", "black", 0.0, fy + 7.0, 0.0, 12.0, W - 40.0, 3.0)
    bf.box("bar_body", "stone", 0.0, 0.0, 12.0, 100.0, W, D)
    bf.box("bar_top", "dark_metal", 0.0, 0.0, 100.0, 110.0, W + 80.0, D + 80.0)
    for i in range(7):                              # finned front (south face)
        fx = -W / 2.0 + 100.0 + i * ((W - 200.0) / 6.0)
        bf.box("bar_fin", "steel", fx, fy - 1.0, 12.0, 96.0, 10.0, 2.0)
    # lit bar name on the front fascia
    bf.box("bar_sign", "black", 0.0, fy - 1.5, 66.0, 92.0, 700.0, 3.0)
    bf.box("bar_sign_face", "glow_warm", 0.0, fy - 3.5, 69.0, 89.0, 670.0, 1.0)
    bf.text("bar_name", bar_name, 0.0, fy - 5.0, 79.0, 13.0, (62, 40, 16), yaw=270.0)
    # foot rail along the south face on brackets
    for sx in (-600.0, -200.0, 200.0, 600.0):
        bf.box("bar_rail_brk", "steel", sx, fy - 22.0, 22.0, 28.0, 6.0, 44.0)
    bf.rod("bar_footrail", "brass", 0.0, fy - 44.0, 25.0, W - 100.0, 3.0, yaw=0.0, pitch=90.0)
    # standing ledge along the north face
    bf.box("bar_ledge", "steel", 0.0, D / 2.0 + 18.0, 104.0, 112.0, W - 60.0, 36.0)
    # bottle shelf gantry rising from the top: posts, two shelves, bottles, pendants
    for sx in (-1.0, 1.0):
        bf.cyl("bar_post", "black", sx * 650.0, 0.0, 110.0, 315.0, 5.0)
    bf.box("bar_gantry_top", "black", 0.0, 0.0, 308.0, 320.0, 1400.0, 14.0)
    for sz in (205.0, 262.0):
        bf.box("bar_shelf", "steel", 0.0, 0.0, sz, sz + 5.0, 1350.0, 90.0)
        bf.box("bar_shelf_glow", "glow_warm", 0.0, -45.5, sz - 3.0, sz - 1.5, 1300.0, 1.0)
        for i in range(9):
            bx = -600.0 + i * 150.0
            bf.cyl("bar_bottle", "bottle" if i % 2 else "glass", bx, 0.0, sz + 5.0, sz + 29.0, 5.0)
    for i in range(5):                              # pendant bulbs over the bar
        px = -520.0 + i * 260.0
        bf.cyl("bar_pendant_wire", "wire", px, 0.0, 285.0, 308.0, 1.2)
        bf.ell("bar_pendant", "bulb_warm", px, 0.0, 276.0, 6.0, 6.0, 9.0)
    # stools along the south face
    for i in range(6):
        sx = -625.0 + i * 250.0
        sy = fy - 85.0
        bf.cyl("bar_stool_seat", "dark_metal", sx, sy, 74.0, 80.0, 17.0)
        bf.cyl("bar_stool_stem", "black", sx, sy, 2.0, 74.0, 3.0)
        bf.cyl("bar_stool_foot", "black", sx, sy, 0.0, 4.0, 12.0)
    bump("central bars")


# ------------------------------------------------------------------ one hall
def build_hall(b, cx, cy, pz, hall_name, bar_name, counter_names, rng):
    """The whole hall on its pad frame (axis-aligned, site centre cx, cy, pad top pz).
    Local axes: hall centre at (0, HALL_Y); terrace to the south (-y)."""
    f = Frame(b, cx, cy, pz, 0.0)
    hy = HALL_Y
    # ---- shed structure: columns, beams, roof
    col_x = (-1600.0, -550.0, 550.0, 1600.0)
    for px in col_x:
        for py in (hy - 1050.0, hy + 1050.0):
            f.box("shed_col_base", "black", px, py, 0.0, 10.0, 44.0, 44.0)
            f.box("shed_col", "dark_metal", px, py, 10.0, 520.0, 24.0, 24.0)
            f.box("shed_col_trim", "steel", px, py, 505.0, 520.0, 30.0, 30.0)
    for px in (-1720.0, 1720.0):                    # south edge posts carrying the fascia beam
        f.box("shed_col_base", "black", px, hy - 1185.0, 0.0, 10.0, 44.0, 44.0)
        f.box("shed_col", "dark_metal", px, hy - 1185.0, 10.0, 520.0, 24.0, 24.0)
    for py in (hy - 1050.0, hy + 1050.0):           # long beams on the column rows
        f.box("shed_beam", "dark_metal", 0.0, py, 520.0, 560.0, 3450.0, 30.0)
    for px in col_x:                                # cross beams butt the long beams' inner faces
        f.box("shed_cross", "dark_metal", px, hy, 520.0, 560.0, 26.0, 2070.0)
    f.box("shed_fascia_beam", "dark_metal", 0.0, hy - 1185.0, 520.0, 580.0, 3600.0, 65.0)
    f.box("shed_roof", "concrete", 0.0, hy, 560.0, 578.0, 3640.0, 2440.0)
    f.box("shed_roof_rail", "steel", 0.0, hy - 1210.0, 578.0, 590.0, 3640.0, 24.0)
    for px in (-1100.0, 0.0, 1100.0):               # skylights on black curbs
        f.box("sky_curb", "black", px, hy + 420.0, 578.0, 584.0, 940.0, 540.0)
        f.box("sky_glass", "glass", px, hy + 420.0, 584.0, 591.0, 900.0, 500.0)
    f.box("roof_plant", "steel", -1350.0, hy - 700.0, 578.0, 640.0, 260.0, 160.0)
    f.box("roof_plant", "steel", 1250.0, hy - 650.0, 578.0, 626.0, 200.0, 140.0)
    f.cyl("roof_vent", "dark_metal", 300.0, hy - 800.0, 578.0, 660.0, 26.0)
    # lit hall name on the south fascia face (beam front at hy-1217.5)
    f.box("hall_sign", "black", 0.0, hy - 1219.0, 528.0, 572.0, 2100.0, 3.0)
    f.box("hall_sign_face", "glow_warm", 0.0, hy - 1221.0, 532.0, 568.0, 2040.0, 1.0)
    f.text("hall_name", hall_name, 0.0, hy - 1223.0, 550.0, 26.0, (62, 40, 16), yaw=270.0)
    # ---- glass wind screens: north wall segments and short end returns (south stays open)
    def screen_y(y, xsegs):
        for xa, xb in xsegs:
            f.box("scr_sill", "stone_white", (xa + xb) / 2.0, y, 0.0, 100.0, xb - xa, 10.0)
            f.box("scr_glass", "glass", (xa + xb) / 2.0, y, 120.0, 380.0, xb - xa, 2.0)
            f.box("scr_shoe", "black", (xa + xb) / 2.0, y, 100.0, 120.0, xb - xa, 8.0)
            f.box("scr_rail", "steel", (xa + xb) / 2.0, y, 380.0, 392.0, xb - xa, 8.0)
            n = max(1, int((xb - xa) // 700.0))
            for i in range(n + 1):
                mx = xa + i * (xb - xa) / n
                f.box("scr_mull", "black", mx, y, 100.0, 380.0, 7.0, 7.0)
    screen_y(hy + 1150.0, [(-1650.0, -700.0), (-350.0, 350.0), (700.0, 1650.0)])
    for sx in (-1.0, 1.0):                          # end screens in short segments, on sill walls
        for ya, yb in ((hy + 250.0, hy + 1050.0), (hy - 1050.0, hy - 400.0)):
            f.box("scr_sill_e", "stone_white", sx * 1720.0, (ya + yb) / 2.0, 0.0, 100.0, 10.0, yb - ya)
            f.box("scr_glass_e", "glass", sx * 1720.0, (ya + yb) / 2.0, 120.0, 380.0, 2.0, yb - ya)
            f.box("scr_shoe_e", "black", sx * 1720.0, (ya + yb) / 2.0, 100.0, 120.0, 8.0, yb - ya)
            f.box("scr_rail_e", "steel", sx * 1720.0, (ya + yb) / 2.0, 380.0, 392.0, 8.0, yb - ya)
    # ---- counters: four along the north wall, one at each short end
    for px in (-1350.0, -450.0, 450.0, 1350.0):
        counter(f.sub(px, hy + 950.0, 0.0, 0.0), counter_names.pop(), rng)
    counter(f.sub(-1620.0, hy + 450.0, 90.0, 0.0), counter_names.pop(), rng)
    counter(f.sub(1620.0, hy + 450.0, -90.0, 0.0), counter_names.pop(), rng)
    # ---- central bar and seating inside
    central_bar(f, bar_name)
    shared_table(f, -1000.0, hy - 550.0, 0.0)
    shared_table(f, 1000.0, hy - 550.0, 0.0)
    shared_table(f, 0.0, hy - 900.0, 0.0)
    waste_bin(f, -1725.0, hy - 300.0, 0.0)
    waste_bin(f, 1725.0, hy - 300.0, 0.0)
    # ---- string lights under the roof, column to column along both rows and across
    def wz(lx, ly):
        return f.world(lx, ly)
    ztop = pz + 480.0
    for ly in (hy - 1050.0, hy + 1050.0):
        (ax, ay) = wz(-1600.0, ly)
        (bx2, by2) = wz(1600.0, ly)
        festoon(b, ax, ay, ztop, bx2, by2, ztop, sag=60.0)
    for lx in (-550.0, 550.0):
        (ax, ay) = wz(lx, hy - 1050.0)
        (bx2, by2) = wz(lx, hy + 1050.0)
        festoon(b, ax, ay, ztop, bx2, by2, ztop, sag=60.0)
    f.light("hall_light", 0.0, hy, 420.0, 260.0, 2000.0, (255, 210, 160))
    # ---- terrace (south deck): slab, glass rail with a centre gap, umbrella tables
    # deck rect in hall-frame coords: y from hy-1200 down to hy-2100, x -1800..1800
    f.box("ter_deck", "concrete", 0.0, hy - 1650.0, 0.0, 3.0, 3600.0, 900.0)
    rail_y = hy - 2070.0
    for xa, xb in ((-1800.0, -350.0), (350.0, 1800.0)):
        f.box("ter_rail_glass", "glass", (xa + xb) / 2.0, rail_y, 13.0, 113.0, xb - xa, 2.0)
        f.box("ter_rail_top", "steel", (xa + xb) / 2.0, rail_y, 113.0, 121.0, xb - xa, 10.0)
        f.box("ter_rail_shoe", "black", (xa + xb) / 2.0, rail_y, 3.0, 13.0, xb - xa, 10.0)
        n = max(1, int((xb - xa) // 900.0))
        for i in range(n + 1):
            mx = xa + i * (xb - xa) / n
            f.box("ter_rail_post", "black", mx, rail_y, 3.0, 113.0, 8.0, 8.0)
    for px in (-1200.0, 0.0, 1200.0):
        shared_table(f, px, hy - 1650.0, 3.0, umbrella=True,
                     mk=("fabric_cream", "fabric_sage", "fabric_navy")[int((px + 1200.0) // 1200.0) % 3])
    posts = []
    for px, py in ((-1700.0, hy - 2000.0), (1700.0, hy - 2000.0), (-1700.0, hy - 1350.0), (1700.0, hy - 1350.0)):
        f.cyl("ter_post", "black", px, py, 3.0, 463.0, 3.5)
        f.cyl("ter_post_cap", "brass", px, py, 456.0, 462.0, 5.0)
        f.ell("ter_post_finial", "brass", px, py, 468.0, 4.0, 4.0, 6.0)
        (wx, wy) = f.world(px, py)
        posts.append((wx, wy))
    bump("terrace posts", 4)
    festoon(b, posts[0][0], posts[0][1], pz + 460.0, posts[1][0], posts[1][1], pz + 460.0, sag=60.0)
    festoon(b, posts[2][0], posts[2][1], pz + 460.0, posts[3][0], posts[3][1], pz + 460.0, sag=60.0)
    festoon(b, posts[2][0], posts[2][1], pz + 460.0, posts[0][0], posts[0][1], pz + 460.0, sag=60.0)
    festoon(b, posts[3][0], posts[3][1], pz + 460.0, posts[1][0], posts[1][1], pz + 460.0, sag=60.0)
    f.light("ter_light", 0.0, hy - 1650.0, 320.0, 180.0, 1400.0, (255, 205, 150))
    # ---- planting and path lights on the pad
    for px, py in ((-1900.0, hy - 1950.0), (1900.0, hy - 1950.0),
                   (-1900.0, hy + 1150.0), (1900.0, hy + 1150.0)):
        planter(f, rng, px, py, 0.0)
    for px in (-1500.0, -750.0, 750.0, 1500.0):     # flanking the terrace entrance gap
        bollard(f, px, PAD_Y - PAD_HD + 120.0, 0.0)
    # ---- pylon sign at the south-east apron corner, on the grass (4 cm below pad top),
    # faces east (+x) to the street and west (-x) back to the hall
    pf = f.sub(SITE_HW - 250.0, -SITE_HD + 350.0, 0.0, -4.0)
    for sy in (-110.0, 110.0):
        pf.box("py_post", "black", 0.0, sy, -2.0, 209.0, 8.0, 8.0)
    pf.box("py_board", "black", 0.0, 0.0, 208.0, 262.0, 8.0, 250.0)
    pf.box("py_face_s", "glow_warm", 4.5, 0.0, 214.0, 256.0, 1.0, 238.0)
    pf.text("py_name_s", hall_name, 6.5, 0.0, 235.0, 14.0, (60, 38, 14), yaw=0.0)
    pf.box("py_face_n", "glow_warm", -4.5, 0.0, 214.0, 256.0, 1.0, 238.0)
    pf.text("py_name_n", hall_name, -6.5, 0.0, 235.0, 14.0, (60, 38, 14), yaw=180.0)
    bump("pylon signs")


def pad(b, cx, cy, gz, hw, hd, off_y):
    """The hall's ground: a grass apron with a paved pad and a kerb ring.
    Returns the pad top height the hall stands on."""
    x0, x1 = cx - hw, cx + hw
    y0, y1 = cy + off_y - hd, cy + off_y + hd
    pcx, pcy = cx, cy + off_y
    b.box("grass_soil", "soil", cx, cy, gz - 40.0, gz + 6.0, 2 * SITE_HW, 2 * SITE_HD)
    b.box("grass_top", "grass", cx, cy, gz + 6.0, gz + 12.0, 2 * SITE_HW, 2 * SITE_HD)
    b.box("pad_body", "soil", pcx, pcy, gz - 40.0, gz + 10.0, 2 * hw, 2 * hd)
    b.box("pad_top", "pave", pcx, pcy, gz + 10.0, gz + 16.0, 2 * hw, 2 * hd)
    b.box("kerb_n", "kerb", pcx, y1 - 15.0, gz - 40.0, gz + 41.0, 2 * hw, 30.0)
    b.box("kerb_s", "kerb", pcx, y0 + 15.0, gz - 40.0, gz + 41.0, 2 * hw, 30.0)
    b.box("kerb_e", "kerb", x1 - 15.0, pcy, gz - 40.0, gz + 41.0, 30.0, 2 * hd)
    b.box("kerb_w", "kerb", x0 + 15.0, pcy, gz - 40.0, gz + 41.0, 30.0, 2 * hd)
    return gz + 16.0


def try_block(b, clear, block, district, hall_name, bar_name, counter_names, rng):
    """Try the block's centre as a hall site. Returns the site centre or None."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    if (cx - SITE_HW < x0 + 500.0 or cx + SITE_HW > x1 - 500.0
            or cy - SITE_HD < y0 + 500.0 or cy + SITE_HD > y1 - 500.0):
        return None
    for qx, qy in ((cx - SITE_HW, cy - SITE_HD), (cx + SITE_HW, cy - SITE_HD),
                   (cx - SITE_HW, cy + SITE_HD), (cx + SITE_HW, cy + SITE_HD), (cx, cy)):
        if keepout(qx, qy):
            log(f"skip {block} ({district}): inside the River Walk keep-out")
            return None
    pts = [(cx - SITE_HW, cy - SITE_HD), (cx + SITE_HW, cy - SITE_HD),
           (cx - SITE_HW, cy + SITE_HD), (cx + SITE_HW, cy + SITE_HD), (cx, cy),
           (cx - SITE_HW, cy), (cx + SITE_HW, cy), (cx, cy - SITE_HD), (cx, cy + SITE_HD),
           (cx - HALL_HW, cy + HALL_Y - HALL_HD), (cx + HALL_HW, cy + HALL_Y + HALL_HD)]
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
    if not clear.is_clear(cx - SITE_HW, cx + SITE_HW, cy - SITE_HD, cy + SITE_HD,
                          foot, gz + 700.0, what=f"hall {block} ({district})"):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        pz = pad(local, cx, cy, gz, PAD_HW, PAD_HD, PAD_Y)
        build_hall(local, cx, cy, pz, hall_name, bar_name, counter_names, rng)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"hall FAILED on {block} ({district}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - SITE_HW, cx + SITE_HW, cy - SITE_HD, cy + SITE_HD, foot, gz + 700.0)
    b.merge(local)
    log(f"built {hall_name} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, pad {pz:.0f})")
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
    hall_names = Names(HALL_NAMES, COUNTER_STEMS, ["Hall", "Exchange", "Commons", "Pantry"], "pfhx-hall")
    bar_names = Names(BAR_NAMES, COUNTER_STEMS, ["Bar", "Counter"], "pfhx-bar")
    counter_names = Names(COUNTER_NAMES, COUNTER_STEMS, COUNTER_TAILS, "pfhx-counter")
    built = []                  # (district, block, cx, cy)

    for district in RING2_ORDER:
        if len(built) >= MAX_HALLS:
            break
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        placed_here = False
        for block in sorted(blocks, key=OP.seed):
            rng = random.Random(OP.seed("pfhx-" + block))
            hall_name = hall_names.pop()
            bar_name = bar_names.pop()
            at = try_block(batch, clear, block, district, hall_name, bar_name, counter_names, rng)
            if at is not None:
                built.append((district, block, at[0], at[1]))
                placed_here = True
                break
        if not placed_here:
            SKIPPED.append(f"{district} (nothing fitted)")
            log(f"{district}: no block had room for a hall")

    batch.flush()
    log(f"halls built: {len(built)}/{MAX_HALLS} " +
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
