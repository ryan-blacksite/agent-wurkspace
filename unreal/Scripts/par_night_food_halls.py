"""par_night_food_halls: Night food halls with lantern ceilings (job 1040 of the office swarm).

SWARM.md job row 1040, word for word:
"| 1040 | `par_night_food_halls` | Night food halls: open-sided food halls with lantern ceilings,
communal tables and a cocktail bar | `pnfhx_` | `City/Paradise/NightFoodHalls` |  | open |"

Governing text (unreal/Jobs/RULES.md, "City build-out rules"): additions only, your own prefix and
folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where
that finds nothing usable. Invented names, no people, no real brands, no browns on furniture, never
Ryan's tower, never inside another job's footprint. Every RULES.md pass holds. No final pass.

What it builds (label prefix pnfhx_, folder City/Paradise/NightFoodHalls; engine shapes and existing
materials only, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to three open-sided night food halls, one per district at most, ring 2 (techpark, oldtown, sports,
  gardens, wellness tried in that order) then ring 3 (market, music, campus, cinema), on the first
  block whose centre fits a clear 42 x 36 m apron well inside the block line, on flat traced land,
  clear of buildings and clear of the River Walk keep-out, never in bay water.
- Each hall: a paved pad on a stone plinth with a kerbed edge open at the terrace entrance and a grass
  apron; a steel shed (eight I-section columns on base plates, beams, a flat roof slab with edge trim
  and a lit hall-name fascia on the open south face, glass wind screens on the north and short east/west
  ends); a ceiling of glowing paper lanterns on sagging wires under the roof; four food counters along
  the north wall with lit fascia names, menu boards, bottle shelves and glass pastry cases; a central
  cocktail bar island (stone base, black stone top, foot rail, bottle gantry, pendant bulbs, a row of
  stools, a lit bar name); long communal tables with benches and place settings inside; a south terrace
  deck with a glass rail, umbrella tables, planters, bollard lights and festoon strings; a lit pylon
  sign with the hall's invented name at the apron corner. Repeated parts are instanced (one ISM actor
  per part); lights cast no shadows. No people, no real brands, no browns.

Run in the live editor (PC session only, after the districts it sits between):
    py "Scripts/par_night_food_halls.py"
Log: par_night_food_halls.txt next to this script. Safe to re-run: it destroys every pnfhx_ actor first.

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

P = "pnfhx_"
FOLDER = "City/Paradise/NightFoodHalls"

LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
# Every path below was checked against unreal/Content/ on this branch (same kit paths as
# par_food_halls.py / par_night_markets.py). First choice first; load_materials() stops the run
# before anything is destroyed if a key has no existing asset.
MATS = {
    "grass": [PD + "MI_ParkX_Grass"],
    "pave": [PD + "MI_ParkX_Pave"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "stone": [PLZ + "M_PLZ_Stone", RB + "M_RB_PathGranite"],
    "stone_dark": [PLZ + "M_PLZ_StoneDark", SF + "M_SF_BlackMetal"],
    "granite": [RB + "M_RB_PathGranite", PLZ + "M_PLZ_StoneDark"],
    "stone_white": [PLZ + "M_PLZ_White"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "jet": [PLZ + "M_PLZ_Jet", PLZ + "M_PLZ_Black"],
    "dark_metal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "glass": [SF + "M_SF_Glass", SF + "M_SF_GlassUpper"],
    "glass_upper": [SF + "M_SF_GlassUpper", SF + "M_SF_Glass"],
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

HALL_NAMES = ["The Ember Hall", "Lantern Pantry", "Saffron Exchange", "Cinder Commons",
              "Marlow Night Hall", "The Gilded Ladle", "Halcyon Larder", "The Copper Fork Hall"]
BAR_NAMES = ["The Night Ladle Bar", "Lantern Bar", "The Copper Bar", "Ember Bar",
             "Saffron Night Bar", "The Little Ember Bar"]
COUNTER_NAMES = ["Moonlight Noodles", "Salt & Citrus", "Smoke & Honey", "Ember & Rye",
                 "The Paper Cone", "Juniper Fry", "Golden Hour Grill", "Fig Leaf Fry",
                 "Porch & Pepper", "Cinder Cart", "Wren & Rye", "Tamarind Truck",
                 "The Gilded Bun", "Sable Skillet", "Quince & Co", "Marlow Oven"]
COUNTER_STEMS = ["Alder", "Copper", "Ember", "Juniper", "Marlow", "Nettle", "Saffron",
                 "Vellum", "Quince", "Halcyon", "Orchard", "Sable", "Wren", "Cinder"]
COUNTER_TAILS = ["Grill", "Kitchen", "Pantry", "Ladle", "Oven", "Canteen"]

RING2_ORDER = ["techpark", "oldtown", "sports", "gardens", "wellness"]
RING3_ORDER = ["market", "music", "campus", "cinema"]
SITE_HW, SITE_HD = 2100.0, 1800.0     # apron half extents (42 x 36 m site)
PAD_HW, PAD_HD = 1900.0, 1600.0       # paved pad half extents
HALL_Y = 350.0                        # hall centre offset north of the site centre
HALL_HW, HALL_HD = 1600.0, 1100.0     # shed footprint (32 x 22 m)
FLAT_TOL = 300.0                      # max ground spread under a site (cm)
WATER_TOL = 5.0
MAX_HALLS = 3
MAX_LIGHTS = 24
TEXT_DARK = (24, 22, 20)              # sign lettering: neutral near-black, never brown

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
    sm = unreal.load_asset(mesh) if isinstance(mesh, str) else mesh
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

    def cable(self, label, mk, p0, p1, r=0.5):
        """A round cable (wire, guy, rail) between two points."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        hl = math.hypot(dx, dy)
        ln = math.hypot(hl, dz)
        if ln < 0.5:
            return
        self.cyl(label, mk, (p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0, ln, r,
                 yaw=math.degrees(math.atan2(dy, dx)), pitch=math.degrees(math.atan2(hl, dz)))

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
        for (label, path, mk), ts in sorted(self.q.items()):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor(f"{label}_{mk}_{path.rsplit('/', 1)[-1].split('.')[0]}", path, M[mk], ts, shadow)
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
    """A local frame: lx along the hall, ly across it, z up from oz. Parts take z0..z1 (heights
    above the frame) unless *c (a centre height). World pieces are axis-aligned to the frame yaw."""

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
def planter(f, rng, lx, ly, z0=0.0):
    """A round stone planter with soil, a shrub and a ring of flowers on the pad."""
    f.cyl("pl_plinth", "stone", lx, ly, z0 - 2.0, z0 + 8.0, 44.0)
    f.cyl("pl_body", "planter", lx, ly, z0 + 8.0, z0 + 62.0, 38.0)
    f.cyl("pl_lip", "planter", lx, ly, z0 + 62.0, z0 + 70.0, 42.0)
    f.cyl("pl_soil", "soil", lx, ly, z0 + 68.0, z0 + 72.0, 34.0)
    f.ell("pl_shrub", "shrub", lx, ly, z0 + 94.0, 26.0, 26.0, 24.0)
    f.ell("pl_shrub2", "shrub", lx + 18.0, ly + 10.0, z0 + 88.0, 18.0, 18.0, 16.0)
    f.ell("pl_shrub3", "shrub", lx - 16.0, ly - 12.0, z0 + 90.0, 19.0, 19.0, 17.0)
    for k in range(6):
        x, y = rel(lx, ly, k * 60.0 + rng.uniform(-8.0, 8.0), 27.0, 0.0)
        f.ell("pl_flower", rng.choice(("flower_white", "flower_red", "flower_gold", "bloom")), x, y,
              z0 + 74.0, 7.0, 7.0, 5.0)
    bump("planters")


def bollard(f, lx, ly, z0=0.0):
    """A slim black path bollard with a steel collar and a warm glowing head under a cap."""
    f.box("boll_base", "black", lx, ly, z0 - 1.0, z0 + 2.0, 22.0, 22.0)
    f.cyl("boll_pole", "black", lx, ly, z0 + 2.0, z0 + 62.0, 5.0)
    f.cyl("boll_band", "steel", lx, ly, z0 + 58.0, z0 + 63.0, 6.2)
    f.cyl("boll_glass", "bulb_warm", lx, ly, z0 + 63.0, z0 + 80.0, 4.4)
    f.cyl("boll_cap", "black", lx, ly, z0 + 80.0, z0 + 87.0, 7.0)
    bump("bollards")


def waste_bin(f, lx, ly, z0=0.0):
    """A dark-metal litter bin with a rim and a domed lid."""
    f.cyl("bin_foot", "black", lx, ly, z0, z0 + 10.0, 18.0)
    f.cyl("bin_body", "dark_metal", lx, ly, z0 + 10.0, z0 + 84.0, 26.0)
    f.cyl("bin_rim", "steel", lx, ly, z0 + 80.0, z0 + 86.0, 27.5)
    f.cyl("bin_lid", "black", lx, ly, z0 + 86.0, z0 + 94.0, 30.0)
    f.ell("bin_dome", "black", lx, ly, z0 + 93.0, 29.0, 29.0, 5.0)
    bump("bins")


def festoon(b, x0, y0, z0, x1, y1, z1, sag=60.0, step=260.0):
    """A sagging round cable with warm bulbs between two points (above head height)."""
    ln = math.hypot(x1 - x0, y1 - y0)
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        b.cable("fest_wire", "wire", a, c, 0.5)
    for i, p in enumerate(pts[1:-1]):
        b.cyl("fest_holder", "black", p[0], p[1], p[2] - 2.0, 3.5, 1.2)
        b.ell("fest_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 8.0,
              3.6, 3.6, 5.0)
    bump("festoon spans")


def lantern_row(b, p0, p1, sag=45.0, step=150.0):
    """One sagging wire with glowing paper lanterns between two world points: the lantern
    ceiling. Lanterns hang below the wire on short drops, alternating warm and amber."""
    ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    n = max(6, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
                    p0[2] + (p1[2] - p0[2]) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        b.cable("lant_wire", "wire", a, c, 0.4)
    for i, p in enumerate(pts[1:-1]):
        b.cyl("lant_drop", "black", p[0], p[1], p[2] - 16.0, 14.0, 0.9)
        b.ell("lant_globe", "bulb_warm" if i % 2 == 0 else "bulb_amber", p[0], p[1], p[2] - 26.0,
              11.0, 11.0, 13.0)
    bump("lantern rows")
    bump("paper lanterns", max(0, len(pts) - 2))


def communal_table(f, lx, ly, z0=0.0, umbrella=False, mk="fabric_cream"):
    """A long communal table: a pale stone top on a steel edge frame and legs, slatted benches
    both sides, place settings down its length, and an optional parasol through the top."""
    tf = f.sub(lx, ly, 0.0, z0)
    W, D, H = 360.0, 110.0, 75.0
    tf.box("table_edge", "dark_metal", 0.0, 0.0, H - 2.0, H, W, D)
    if umbrella:
        hw = 6.0
        tw, td = W - 6.0, D - 6.0
        tf.box("table_top", "stone_white", -(tw / 4.0 + hw / 2.0), 0.0, H, H + 5.0, tw / 2.0 - hw, td)
        tf.box("table_top", "stone_white", tw / 4.0 + hw / 2.0, 0.0, H, H + 5.0, tw / 2.0 - hw, td)
        tf.box("table_top", "stone_white", 0.0, -(td / 4.0 + hw / 2.0), H, H + 5.0, 2 * hw, td / 2.0 - hw)
        tf.box("table_top", "stone_white", 0.0, td / 4.0 + hw / 2.0, H, H + 5.0, 2 * hw, td / 2.0 - hw)
    else:
        tf.box("table_top", "stone_white", 0.0, 0.0, H, H + 5.0, W - 6.0, D - 6.0)
    for sy in (-1.0, 1.0):
        tf.box("table_apron", "black", 0.0, sy * (D / 2.0 - 10.0), H - 12.0, H - 2.0, W - 40.0, 3.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            tf.box("table_leg", "steel", sx * (W / 2.0 - 34.0), sy * (D / 2.0 - 9.0), -2.0, H - 2.0, 8.0, 6.0)
        tf.box("table_foot", "steel", sx * (W / 2.0 - 34.0), 0.0, -2.0, 2.0, 10.0, D - 4.0)
    tf.box("table_stretcher", "steel", 0.0, 0.0, 24.0, 28.0, W - 60.0, 6.0)
    for sy in (-1.0, 1.0):
        by = sy * (D / 2.0 + 32.0)
        for k in range(4):
            tf.box("table_bench", "stone_white", 0.0, by + (k - 1.5) * 12.4, 43.0, 47.0, W - 20.0, 10.6)
        tf.box("table_bench_rail", "black", 0.0, by, 40.0, 43.0, W - 60.0, 4.0)
        for sx in (-1.0, 1.0):
            tf.box("table_bench_leg", "black", sx * (W / 2.0 - 30.0), by, -2.0, 43.0, 6.0, 30.0)
    for i in range(4):
        px = -135.0 + i * 90.0
        for py in (-28.0, 28.0):
            tf.cyl("table_plate", "stone_white", px, py, H + 5.0, H + 6.5, 13.0)
            tf.cyl("table_cup", "glass", px + 18.0, py, H + 5.0, H + 14.0, 3.4)
            tf.box("table_napkin", "fabric_cream", px - 21.0, py, H + 5.0, H + 6.0, 14.0, 8.0)
    if not umbrella:
        tf.cyl("table_lant_base", "black", 0.0, 0.0, H + 5.0, H + 9.0, 7.0)
        tf.ell("table_lant_globe", "bulb_amber", 0.0, 0.0, H + 16.0, 7.0, 7.0, 9.0)
    if umbrella:
        tf.cyl("table_umb_base", "dark_metal", 0.0, 0.0, 0.0, 10.0, 27.0)
        tf.cyl("table_umb_pole", "black", 0.0, 0.0, 8.0, 240.0, 2.2)
        for k in range(8):
            a = k * 45.0
            cx, cy = rel(0.0, 0.0, a, 80.0, 0.0)
            tf.boxc("table_umb_panel", mk, cx, cy, 228.0, 170.0, 80.0, 2.0, yaw=a, pitch=-14.0)
        tf.cyl("table_umb_finial", "steel", 0.0, 0.0, 240.0, 252.0, 3.0)
    bump("communal tables")


# ------------------------------------------------------------------ counters and cocktail bar
def counter(cf, name, rng):
    """One food counter in its own frame: local +x along the counter, the serving front
    faces local -y, the kitchen shelving stands behind it at local +y. cf sits on the floor."""
    W, D = 640.0, 95.0
    fy = -D / 2.0
    cf.box("cnt_plinth", "dark_metal", 0.0, 0.0, 0.0, 8.0, W - 30.0, D - 16.0)
    cf.box("cnt_body", "stone_white", 0.0, 0.0, 8.0, 96.0, W, D)
    cf.box("cnt_band", "dark_metal", 0.0, 0.0, 96.0, 102.0, W + 6.0, D + 6.0)
    cf.box("cnt_top", "concrete", 0.0, 0.0, 102.0, 108.0, W + 16.0, D + 16.0)
    cf.box("cnt_led", "glow_warm", 0.0, fy - 10.0, 100.0, 102.0, W - 40.0, 1.0)
    cf.box("cnt_sign", "black", -30.0, fy - 2.0, 62.0, 94.0, W - 180.0, 2.0)
    cf.box("cnt_sign_face", "glow_warm", -30.0, fy - 3.4, 66.0, 90.0, W - 210.0, 0.8)
    cf.text("cnt_name", name, -30.0, fy - 4.4, 78.0, 16.0, TEXT_DARK, yaw=270.0)
    cf.box("cnt_menu", "black", 240.0, fy - 2.0, 26.0, 58.0, 92.0, 2.0)
    for i in range(3):
        cf.box("cnt_menu_line", "glow_white", 240.0, fy - 3.4, 52.0 - i * 9.0, 54.5 - i * 9.0, 64.0, 1.0)
    for i in range(6):
        bx = -W / 2.0 + 60.0 + i * ((W - 200.0) / 5.0)
        cf.cyl("cnt_bottle", "bottle", bx, 18.0, 108.0, 130.0, 4.5)
    for sx in (-1.0, 1.0):
        cf.box("cnt_upright", "dark_metal", sx * (W / 2.0 - 24.0), 140.0, 0.0, 200.0, 8.0, 30.0)
    cf.box("cnt_back_panel", "dark_metal", 0.0, 152.0, 12.0, 200.0, W - 60.0, 4.0)
    for sz in (112.0, 154.0):
        cf.box("cnt_shelf", "steel", 0.0, 140.0, sz, sz + 5.0, W - 56.0, 34.0)
        cf.box("cnt_shelf_glow", "glow_warm", 0.0, 122.5, sz - 3.0, sz - 1.5, W - 80.0, 1.0)
        for i in range(7):
            jx = -W / 2.0 + 50.0 + i * ((W - 100.0) / 6.0)
            cf.cyl("cnt_jar", rng.choice(("bottle", "glass")), jx, 140.0, sz + 5.0, sz + 23.0, 6.0)
    # glass pastry case on the top
    cx, cy = -60.0, 4.0
    CW, CD, CH = 340.0, 95.0, 190.0
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            cf.box("case_post", "steel", cx + sx * (CW / 2.0 - 3.0), cy + sy * (CD / 2.0 - 3.0),
                   108.0, 108.0 + CH + 2.0, 4.0, 4.0)
    cf.box("case_glass_f", "glass", cx, cy - CD / 2.0, 126.0, 296.0, CW - 8.0, 0.6)
    cf.box("case_glass_b", "glass", cx, cy + CD / 2.0, 126.0, 296.0, CW - 8.0, 0.6)
    cf.box("case_top", "glass", cx, cy, 296.0, 298.0, CW - 8.0, CD - 8.0)
    cf.box("case_base", "jet", cx, cy, 108.0, 126.0, CW - 10.0, CD - 10.0)
    cf.box("case_glow", "glow_warm", cx, cy, 292.0, 294.0, CW - 20.0, CD - 20.0)
    for px, py, pz in ((-90.0, -18.0, 134.0), (0.0, -18.0, 134.0), (90.0, -18.0, 134.0),
                       (-45.0, 18.0, 134.0), (55.0, 18.0, 134.0)):
        cf.ell("case_pastry", "bloom", cx + px, cy + py, pz, 15.0, 15.0, 8.0)
    cf.cyl("cnt_pendant_wire", "wire", -260.0, -30.0, 300.0, 470.0, 0.8)
    cf.cyl("cnt_pendant_shade", "black", -260.0, -30.0, 288.0, 300.0, 14.0)
    cf.ell("cnt_pendant_bulb", "bulb_warm", -260.0, -30.0, 282.0, 5.0, 5.0, 6.0)
    bump("counters")


def cocktail_bar(f, bar_name):
    """The central cocktail bar island. f is the hall frame (floor at local z 0)."""
    bf = f.sub(0.0, 150.0, 0.0, 0.0)
    W, D = 1400.0, 580.0
    fy = -D / 2.0
    bf.box("bar_plinth", "dark_metal", 0.0, 0.0, 0.0, 8.0, W - 40.0, D - 24.0)
    bf.box("bar_body", "stone", 0.0, 0.0, 8.0, 96.0, W, D)
    bf.box("bar_panel", "stone_white", 0.0, fy - 2.0, 20.0, 90.0, W - 80.0, 4.0)
    bf.box("bar_band", "dark_metal", 0.0, 0.0, 96.0, 102.0, W + 6.0, D + 6.0)
    bf.box("bar_top", "jet", 0.0, 0.0, 102.0, 108.0, W + 64.0, D + 64.0)
    bf.box("bar_sign", "black", 0.0, fy - 4.0, 60.0, 92.0, 660.0, 2.0)
    bf.box("bar_sign_face", "glow_warm", 0.0, fy - 5.4, 64.0, 88.0, 630.0, 0.8)
    bf.text("bar_name", bar_name, 0.0, fy - 6.4, 76.0, 15.0, TEXT_DARK, yaw=270.0)
    for sx in (-550.0, -200.0, 200.0, 550.0):
        bf.box("bar_rail_brk", "steel", sx, fy - 22.0, 18.0, 28.0, 6.0, 44.0)
    bf.rod("bar_footrail", "dark_metal", 0.0, fy - 44.0, 25.0, W - 100.0, 3.0, yaw=0.0, pitch=90.0)
    bf.box("bar_ledge", "steel", 0.0, D / 2.0 + 18.0, 102.0, 110.0, W - 60.0, 36.0)
    # bottle gantry rising from the top
    for sx in (-1.0, 1.0):
        bf.cyl("bar_post", "black", sx * 600.0, 0.0, 108.0, 300.0, 5.0)
    bf.box("bar_gantry_top", "black", 0.0, 0.0, 300.0, 312.0, 1300.0, 14.0)
    for sz in (185.0, 238.0):
        bf.box("bar_shelf", "steel", 0.0, 0.0, sz, sz + 5.0, 1250.0, 86.0)
        bf.box("bar_shelf_glow", "glow_warm", 0.0, -43.5, sz - 3.0, sz - 1.5, 1200.0, 1.0)
        for i in range(9):
            bx = -550.0 + i * 137.5
            bf.cyl("bar_bottle", "bottle" if i % 2 else "glass", bx, 0.0, sz + 5.0, sz + 32.0, 5.0)
    for i in range(5):  # pendant bulbs over the bar front
        px = -480.0 + i * 240.0
        bf.cyl("bar_pendant_wire", "wire", px, -190.0, 270.0, 310.0, 1.0)
        bf.cyl("bar_pendant_shade", "black", px, -190.0, 258.0, 270.0, 14.0)
        bf.ell("bar_pendant", "bulb_warm", px, -190.0, 252.0, 5.5, 5.5, 7.0)
    bf.box("bar_tap_base", "steel", 280.0, -110.0, 108.0, 113.0, 96.0, 26.0)
    bf.cyl("bar_tap_col", "steel", 280.0, -110.0, 113.0, 150.0, 4.0)
    for k in range(4):
        tx = 280.0 - 33.0 + k * 22.0
        bf.cyl("bar_tap", "steel", tx, -110.0, 113.0, 144.0, 2.6)
        bf.box("bar_tap_handle", "black", tx, -124.0, 144.0, 156.0, 4.0, 16.0)
    for i in range(5):
        gx = -460.0 + i * 60.0
        bf.cyl("bar_glass", "glass", gx, 110.0, 108.0, 122.0, 3.2)
    # stools along the south face
    for i in range(6):
        sx = -575.0 + i * 230.0
        sy = fy - 85.0
        bf.cyl("bar_stool_foot", "black", sx, sy, 0.0, 4.0, 22.0)
        bf.cyl("bar_stool_stem", "black", sx, sy, 4.0, 72.0, 4.0)
        bf.cyl("bar_stool_seat", "dark_metal", sx, sy, 72.0, 78.0, 17.0)
        bf.cyl("bar_stool_cushion", "fabric_sage", sx, sy, 78.0, 83.0, 19.0)
    bump("cocktail bars")


# ------------------------------------------------------------------ the shed structure
def column(f, px, py, h=470.0):
    """A steel I-section column with a base plate, grout pad, anchor bolts and a cap plate."""
    f.box("col_plate", "steel", px, py, 0.0, 2.0, 40.0, 40.0)
    f.box("col_grout", "black", px, py, 2.0, 4.0, 30.0, 30.0)
    for k in range(4):
        bx, by = rel(px, py, k * 90.0 + 45.0, 15.0, 0.0)
        f.cyl("col_bolt", "steel", bx, by, 0.0, 2.8, 1.6)
    f.box("col_flange", "dark_metal", px, py - 11.0, 4.0, h - 20.0, 30.0, 6.0)
    f.box("col_flange", "dark_metal", px, py + 11.0, 4.0, h - 20.0, 30.0, 6.0)
    f.box("col_web", "dark_metal", px, py, 4.0, h - 20.0, 6.0, 16.0)
    f.box("col_cap", "steel", px, py, h - 20.0, h, 34.0, 34.0)


def ibeam_x(f, lx, ly, z0, span, h=38.0, w=28.0):
    """An I-section beam running along local x."""
    f.box("beam_bf", "dark_metal", lx, ly, z0, z0 + 3.0, span, w)
    f.box("beam_web", "dark_metal", lx, ly, z0 + 3.0, z0 + h - 3.0, span, 8.0)
    f.box("beam_tf", "dark_metal", lx, ly, z0 + h - 3.0, z0 + h, span, w)


def ibeam_y(f, lx, ly, z0, span, h=38.0, w=28.0):
    """An I-section beam running along local y."""
    f.box("beam_bf", "dark_metal", lx, ly, z0, z0 + 3.0, w, span)
    f.box("beam_web", "dark_metal", lx, ly, z0 + 3.0, z0 + h - 3.0, 8.0, span)
    f.box("beam_tf", "dark_metal", lx, ly, z0 + h - 3.0, z0 + h, w, span)


# ------------------------------------------------------------------ one hall
def build_hall(b, cx, cy, pz, hall_name, bar_name, counter_names, rng):
    """The whole hall on its pad frame (axis-aligned, site centre cx, cy, pad top pz).
    Local axes: hall centre at (0, HALL_Y); terrace to the south (-y)."""
    f = Frame(b, cx, cy, pz, 0.0)
    hy = HALL_Y
    # ---- shed structure
    col_x = (-1450.0, -500.0, 500.0, 1450.0)
    for px in col_x:
        for py in (hy - 950.0, hy + 950.0):
            column(f, px, py)
    for py in (hy - 950.0, hy + 950.0):
        ibeam_x(f, 0.0, py, 470.0, 3050.0)
    for px in col_x:
        ibeam_y(f, px, hy, 470.0, 1870.0)
    f.box("shed_fascia_beam", "dark_metal", 0.0, hy - 1075.0, 470.0, 530.0, 3300.0, 60.0)
    f.box("shed_fascia_cap", "steel", 0.0, hy - 1075.0, 530.0, 534.0, 3320.0, 65.0)
    f.box("shed_roof", "concrete", 0.0, hy, 508.0, 526.0, 3340.0, 2240.0)
    for k in range(5):
        f.box("roof_purlin", "dark_metal", 0.0, hy - 640.0 + k * 320.0, 496.0, 508.0, 3160.0, 8.0)
    for sy in (-1.0, 1.0):
        f.box("roof_edge", "steel", 0.0, hy + sy * 1121.0, 516.0, 528.0, 3332.0, 4.0)
    for sx in (-1.0, 1.0):
        f.box("roof_edge_y", "steel", sx * 1671.0, hy, 516.0, 528.0, 4.0, 2238.0)
        f.cyl("downpipe", "steel", sx * 1560.0, hy + 1060.0, 0.0, 496.0, 5.0)
    f.box("roof_plant", "steel", -1200.0, hy - 600.0, 526.0, 588.0, 240.0, 150.0)
    for k in range(6):
        f.box("roof_grille", "black", -1200.0, hy - 681.0, 550.0 + k * 6.0, 554.0 + k * 6.0, 180.0, 2.0)
    f.cyl("roof_vent", "dark_metal", 1100.0, hy + 700.0, 526.0, 608.0, 24.0)
    f.cyl("roof_vent_cap", "steel", 1100.0, hy + 700.0, 608.0, 620.0, 30.0)
    # lit hall name on the south fascia face (beam front at hy-1105)
    f.box("hall_sign", "black", 0.0, hy - 1107.0, 478.0, 522.0, 1900.0, 3.0)
    f.box("hall_sign_face", "glow_warm", 0.0, hy - 1109.0, 482.0, 518.0, 1840.0, 1.0)
    f.text("hall_name", hall_name, 0.0, hy - 1111.0, 500.0, 25.0, TEXT_DARK, yaw=270.0)
    # ---- glass wind screens: north wall segments and short end returns (south stays open)
    def screen_y(y, xsegs):
        for xa, xb in xsegs:
            f.box("scr_sill", "stone_white", (xa + xb) / 2.0, y, 0.0, 100.0, xb - xa, 10.0)
            f.box("scr_glass", "glass", (xa + xb) / 2.0, y, 120.0, 258.0, xb - xa, 2.0)
            f.box("scr_glass_up", "glass_upper", (xa + xb) / 2.0, y, 262.0, 380.0, xb - xa, 2.0)
            f.box("scr_shoe", "black", (xa + xb) / 2.0, y, 100.0, 120.0, xb - xa, 8.0)
            f.box("scr_rail", "steel", (xa + xb) / 2.0, y, 380.0, 392.0, xb - xa, 8.0)
            f.box("scr_glow", "glow_warm", (xa + xb) / 2.0, y - 4.4, 118.0, 120.0, xb - xa - 10.0, 1.0)
            n = max(2, int(math.ceil((xb - xa) / 240.0)))
            for i in range(n + 1):
                mx = xa + i * (xb - xa) / n
                f.box("scr_mull", "black", mx, y, 100.0, 380.0, 7.0, 7.0)

    screen_y(hy + 1050.0, [(-1500.0, -650.0), (-300.0, 300.0), (650.0, 1500.0)])
    for sx in (-1.0, 1.0):
        for ya, yb in ((hy + 250.0, hy + 950.0), (hy - 950.0, hy - 350.0)):
            f.box("scr_sill_e", "stone_white", sx * 1560.0, (ya + yb) / 2.0, 0.0, 100.0, 10.0, yb - ya)
            f.box("scr_glass_e", "glass", sx * 1560.0, (ya + yb) / 2.0, 120.0, 258.0, 2.0, yb - ya)
            f.box("scr_glass_up_e", "glass_upper", sx * 1560.0, (ya + yb) / 2.0, 262.0, 380.0, 2.0, yb - ya)
            f.box("scr_shoe_e", "black", sx * 1560.0, (ya + yb) / 2.0, 100.0, 120.0, 8.0, yb - ya)
            f.box("scr_rail_e", "steel", sx * 1560.0, (ya + yb) / 2.0, 380.0, 392.0, 8.0, yb - ya)
            n = max(2, int(math.ceil((yb - ya) / 240.0)))
            for i in range(n + 1):
                my = ya + i * (yb - ya) / n
                f.box("scr_mull_e", "black", sx * 1560.0, my, 100.0, 380.0, 7.0, 7.0)
    # ---- counters along the north wall (kitchen shelving inside the side screens)
    for px in (-1200.0, -400.0, 400.0, 1200.0):
        counter(f.sub(px, hy + 820.0, 0.0, 0.0), counter_names.pop(), rng)
    # ---- central cocktail bar and communal seating inside
    cocktail_bar(f, bar_name)
    communal_table(f, -1050.0, hy - 550.0)
    communal_table(f, 1050.0, hy - 550.0)
    communal_table(f, -1050.0, hy - 880.0)
    communal_table(f, 1050.0, hy - 880.0)
    waste_bin(f, -1500.0, hy - 250.0)
    waste_bin(f, 1500.0, hy - 250.0)
    # ---- lantern ceiling: paper-lantern rows under the roof, across and along the hall
    ztop = pz + 470.0
    for ly in (hy - 700.0, hy - 250.0, hy + 200.0, hy + 650.0):
        (ax, ay) = f.world(-1450.0, ly)
        (bx2, by2) = f.world(1450.0, ly)
        lantern_row(b, (ax, ay, ztop), (bx2, by2, ztop), sag=50.0, step=155.0)
    for lx in (-950.0, -320.0, 320.0, 950.0):
        (ax, ay) = f.world(lx, hy - 950.0)
        (bx2, by2) = f.world(lx, hy + 950.0)
        lantern_row(b, (ax, ay, ztop), (bx2, by2, ztop), sag=45.0, step=160.0)
    f.light("hall_light", 0.0, hy, 400.0, 260.0, 2000.0, (255, 210, 160))
    # ---- terrace (south deck): planked deck, glass rail with a centre gap, umbrella tables
    f.box("ter_base", "concrete", 0.0, hy - 1500.0, 0.0, 1.5, 3300.0, 820.0)
    n_pl = 44
    pitch = 820.0 / n_pl
    for k in range(n_pl):
        yy = hy - 1910.0 + (k + 0.5) * pitch
        off = ((k % 3) - 1) * 260.0
        cuts = (-1650.0, -550.0 + off, 550.0 + off, 1650.0)
        for s in range(3):
            xa, xb = cuts[s], cuts[s + 1]
            f.box("ter_board", "granite", (xa + xb) / 2.0, yy, 1.5, 3.0, xb - xa - 0.8, pitch - 1.2)
    f.box("ter_fascia", "dark_metal", 0.0, hy - 1912.0, 0.0, 3.4, 3306.0, 4.0)
    rail_y = hy - 1880.0
    for xa, xb in ((-1650.0, -320.0), (320.0, 1650.0)):
        f.box("ter_rail_glass", "glass", (xa + xb) / 2.0, rail_y, 13.0, 113.0, xb - xa, 2.0)
        f.box("ter_rail_top", "steel", (xa + xb) / 2.0, rail_y, 113.0, 121.0, xb - xa, 10.0)
        f.box("ter_rail_shoe", "black", (xa + xb) / 2.0, rail_y, 3.0, 13.0, xb - xa, 10.0)
        n = max(2, int(math.ceil((xb - xa) / 240.0)))
        for i in range(n + 1):
            mx = xa + i * (xb - xa) / n
            f.box("ter_rail_post", "black", mx, rail_y, 3.0, 113.0, 8.0, 8.0)
    for px, mk in ((-1100.0, "fabric_cream"), (0.0, "fabric_sage"), (1100.0, "fabric_navy")):
        communal_table(f, px, hy - 1500.0, z0=3.0, umbrella=True, mk=mk)
    posts = []
    for px, py in ((-1550.0, hy - 1820.0), (1550.0, hy - 1820.0), (-1550.0, hy - 1200.0), (1550.0, hy - 1200.0)):
        f.box("ter_post_plate", "steel", px, py, 3.0, 5.0, 26.0, 26.0)
        f.cyl("ter_post", "black", px, py, 5.0, 420.0, 5.0)
        f.cyl("ter_post_collar", "steel", px, py, 413.0, 421.0, 6.5)
        f.box("ter_lantern_glass", "glass", px, py, 430.0, 466.0, 14.0, 14.0)
        f.ell("ter_lantern_glow", "bulb_warm", px, py, 448.0, 4.5, 4.5, 6.0)
        f.box("ter_lantern_cap", "black", px, py, 466.0, 472.0, 16.0, 16.0)
        (wx, wy) = f.world(px, py)
        posts.append((wx, wy))
    bump("terrace posts", 4)
    festoon(b, posts[0][0], posts[0][1], pz + 420.0, posts[1][0], posts[1][1], pz + 420.0, sag=60.0)
    festoon(b, posts[2][0], posts[2][1], pz + 420.0, posts[3][0], posts[3][1], pz + 420.0, sag=60.0)
    festoon(b, posts[2][0], posts[2][1], pz + 420.0, posts[0][0], posts[0][1], pz + 420.0, sag=60.0)
    festoon(b, posts[3][0], posts[3][1], pz + 420.0, posts[1][0], posts[1][1], pz + 420.0, sag=60.0)
    f.light("ter_light", 0.0, hy - 1500.0, 200.0, 180.0, 1400.0, (255, 205, 150))
    # ---- planting and path lights on the pad
    for px, py in ((-1750.0, hy - 1750.0), (1750.0, hy - 1750.0),
                   (-1750.0, hy + 1050.0), (1750.0, hy + 1050.0)):
        planter(f, rng, px, py)
    for px in (-1400.0, -700.0, 700.0, 1400.0):
        bollard(f, px, -PAD_HD + 120.0)
    for px in (-400.0, 400.0):
        bollard(f, px, hy - 2050.0)
    # ---- pylon sign at the south-east apron corner, on the grass (its foot buried to the grass)
    pf = f.sub(SITE_HW - 250.0, -SITE_HD + 350.0, 0.0, -4.0)
    pf.box("py_base", "concrete", 0.0, 0.0, -30.0, 8.0, 46.0, 270.0)
    pf.box("py_base_cap", "stone_dark", 0.0, 0.0, 8.0, 12.0, 50.0, 276.0)
    for sy in (-110.0, 110.0):
        pf.box("py_post", "black", 0.0, sy, 12.0, 200.0, 8.0, 8.0)
    pf.box("py_board", "black", 0.0, 0.0, 198.0, 262.0, 10.0, 250.0)
    pf.box("py_board_cap", "steel", 0.0, 0.0, 262.0, 266.0, 12.0, 256.0)
    pf.box("py_face_s", "glow_warm", 5.2, 0.0, 204.0, 256.0, 0.8, 236.0)
    pf.text("py_name_s", hall_name, 6.2, 0.0, 230.0, 20.0, TEXT_DARK, yaw=0.0)
    pf.box("py_face_n", "glow_warm", -5.2, 0.0, 204.0, 256.0, 0.8, 236.0)
    pf.text("py_name_n", hall_name, -6.2, 0.0, 230.0, 20.0, TEXT_DARK, yaw=180.0)
    pf.box("py_uplight", "glow_warm", 0.0, 0.0, 12.0, 14.0, 20.0, 8.0)
    bump("pylon signs")


def flat(b, label, mk, x, y, z0, z1, sx, sy):
    """A horizontal layer: z0..z1 tall, sx x sy in plan (Batch.box takes a centre z and sizes)."""
    b.box(label, mk, x, y, (z0 + z1) / 2.0, sx, sy, z1 - z0)


def pad(b, cx, cy, gz, low):
    """The hall's ground: a grass apron round a paved pad with a kerbed edge (butt-jointed and
    open at the south terrace entrance) on a plinth that closes down to the lowest ground under it.
    Returns the pad top height the hall stands on."""
    x0, x1 = cx - PAD_HW, cx + PAD_HW
    y0, y1 = cy - PAD_HD, cy + PAD_HD
    base = min(low, gz) - 40.0
    flat(b, "grass_soil", "soil", cx, cy, base, gz + 6.0, 2 * SITE_HW, 2 * SITE_HD)
    flat(b, "grass_top", "grass", cx, cy, gz + 6.0, gz + 10.0, 2 * SITE_HW, 2 * SITE_HD)
    flat(b, "pad_body", "stone_dark", cx, cy, base, gz + 10.0, 2 * PAD_HW, 2 * PAD_HD)
    flat(b, "pad_bed", "jet", cx, cy, gz + 10.0, gz + 11.0, 2 * PAD_HW, 2 * PAD_HD)
    # large-format pavers with tight joints over the bedding, a darker border course
    px0, px1 = x0 + 30.0, x1 - 30.0
    py0, py1 = y0 + 30.0, y1 - 30.0
    tile = 400.0
    nx = max(1, int((px1 - px0) // tile))
    ny = max(1, int((py1 - py0) // tile))
    tw = (px1 - px0) / nx
    td = (py1 - py0) / ny
    for i in range(nx):
        for j in range(ny):
            edge = i in (0, nx - 1) or j in (0, ny - 1)
            flat(b, "pad_paver_edge" if edge else "pad_paver", "stone_dark" if edge else "pave",
                 px0 + tw / 2.0 + i * tw, py0 + td / 2.0 + j * td, gz + 11.0, gz + 16.0, tw - 0.6, td - 0.6)
    # kerb ring straddling the pad edge; east/west run through the corners, north/south butt between
    for sx in (-1.0, 1.0):
        flat(b, "kerb_body", "kerb", cx + sx * PAD_HW, cy, gz - 40.0, gz + 38.0, 36.0, 2 * PAD_HD + 72.0)
        flat(b, "kerb_cap", "kerb", cx + sx * PAD_HW, cy, gz + 38.0, gz + 41.0, 32.0, 2 * PAD_HD + 68.0)
    flat(b, "kerb_body", "kerb", cx, y1, gz - 40.0, gz + 38.0, 2 * PAD_HW - 36.0, 36.0)
    flat(b, "kerb_cap", "kerb", cx, y1, gz + 38.0, gz + 41.0, 2 * PAD_HW - 40.0, 32.0)
    gap = 350.0
    for xa, xb in ((x0 + 18.0, cx - gap), (cx + gap, x1 - 18.0)):
        flat(b, "kerb_body", "kerb", (xa + xb) / 2.0, y0, gz - 40.0, gz + 38.0, xb - xa, 36.0)
        flat(b, "kerb_cap", "kerb", (xa + xb) / 2.0, y0, gz + 38.0, gz + 41.0, xb - xa - 4.0, 32.0)
    flat(b, "entry_threshold", "granite", cx, y0 - 18.0, gz + 10.0, gz + 16.0, 2 * gap, 36.0)
    return gz + 16.0


def try_block(b, clear, block, district, hall_name, bar_name, counter_names, rng):
    """Try the block's centre as a hall site. Returns the site centre or None."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    if (cx - SITE_HW < x0 + 500.0 or cx + SITE_HW > x1 - 500.0
            or cy - SITE_HD < y0 + 500.0 or cy + SITE_HD > y1 - 500.0):
        return None
    checks = [(cx - SITE_HW, cy - SITE_HD), (cx + SITE_HW, cy - SITE_HD),
              (cx - SITE_HW, cy + SITE_HD), (cx + SITE_HW, cy + SITE_HD), (cx, cy),
              (cx - PAD_HW, cy - PAD_HD), (cx + PAD_HW, cy - PAD_HD),
              (cx - PAD_HW, cy + PAD_HD), (cx + PAD_HW, cy + PAD_HD),
              (cx - HALL_HW, cy + HALL_Y - HALL_HD), (cx + HALL_HW, cy + HALL_Y - HALL_HD),
              (cx - HALL_HW, cy + HALL_Y + HALL_HD), (cx + HALL_HW, cy + HALL_Y + HALL_HD)]
    for qx, qy in checks:
        if keepout(qx, qy):
            log(f"skip {block} ({district}): inside the River Walk keep-out")
            return None
    pts = [(cx - SITE_HW, cy - SITE_HD), (cx + SITE_HW, cy - SITE_HD),
           (cx - SITE_HW, cy + SITE_HD), (cx + SITE_HW, cy + SITE_HD), (cx, cy),
           (cx - SITE_HW, cy), (cx + SITE_HW, cy), (cx, cy - SITE_HD), (cx, cy + SITE_HD),
           (cx - HALL_HW, cy + HALL_Y - HALL_HD), (cx + HALL_HW, cy + HALL_Y + HALL_HD),
           (cx - PAD_HW, cy - PAD_HD), (cx + PAD_HW, cy + PAD_HD)]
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
                          foot, gz + 650.0, what=f"hall {block} ({district})"):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        pz = pad(local, cx, cy, gz, min(zs))
        build_hall(local, cx, cy, pz, hall_name, bar_name, counter_names, rng)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"hall FAILED on {block} ({district}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - SITE_HW, cx + SITE_HW, cy - SITE_HD, cy + SITE_HD, foot, gz + 650.0)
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
    hall_names = Names(HALL_NAMES, COUNTER_STEMS, ["Hall", "Exchange", "Commons"], "pnfhx-hall")
    bar_names = Names(BAR_NAMES, COUNTER_STEMS, ["Bar", "Counter"], "pnfhx-bar")
    counter_names = Names(COUNTER_NAMES, COUNTER_STEMS, COUNTER_TAILS, "pnfhx-counter")
    built = []                  # (district, block, cx, cy)

    for district in RING2_ORDER + RING3_ORDER:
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
            rng = random.Random(OP.seed("pnfhx-" + block))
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
