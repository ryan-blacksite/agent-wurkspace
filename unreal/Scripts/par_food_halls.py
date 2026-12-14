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

What it builds (label prefix pfhx_, folder City/Paradise/FoodHalls; existing kit meshes, engine shapes
and existing materials only, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to three open-sided food halls in ring 2 (techpark, oldtown, sports tried first, then gardens,
  wellness; hillside is left out: its lots are too steep for a flat shed floor), one hall per district
  at most, on the first block whose centre fits a clear apron (46 x 42 m, well inside the block line,
  flat traced ground, clear of buildings, clear of the River Walk keep-out, never in bay water).
- Each hall: a paved pad on a stone plinth with a kerb ring and grass apron; a steel-and-glass shed
  (eight steel columns plus two south edge posts, beams, a flat roof slab with glass skylights, a lit
  name fascia on the south face, glass wind screens on the north and short east/west ends, the south
  side open to the terrace); six food counters (four along the north wall, one at each short end) with
  stone bodies, steel tops, finned fronts, lit fascia names, menu boards and rear shelves with bottles
  and jars; a central bar island (stone base, dark top, foot rail, bottle shelves, pendant bulbs,
  stools, a lit bar name); long shared tables with benches, plates and cups inside; string lights
  under the roof and over the terrace; a south terrace deck with a glass rail, three umbrella tables,
  planters, bollard lights and bins; a lit pylon sign with the hall's invented name at the apron
  corner. Repeated parts are instanced (one ISM actor per part); lights cast no shadows. No people,
  no real brands, no browns.

Run in the live editor (PC session only, after the ring 2 districts it sits between):
    py "Scripts/par_food_halls.py"
Log: par_food_halls.txt next to this script. Safe to re-run: it destroys every pfhx_ actor first.

PHOTOREAL PASS 619 (Dec 13) note, kept at the top of the script: same prefix pfhx_, same folder, the
same site search and the same hall placements; the rng draw order is unchanged, so every seeded piece
keeps its spot. What the pass fixed and raised:
- P1s: the pad layers were passed with Frame.box's (z0, z1, sx, sy) argument order to Batch.box,
  which takes (z, sx, sy, sz), so the grass apron, pad and kerbs were built as vertical slabs, not
  flat ground; they are flat layers now (the pad top stays at the same z). The two short-end counters
  stood with their kitchen shelving outside the side glass walls (shelf x +-1770 against the screens
  at +-1720); they are moved in to +-1450. The waste bins sat half in the side-screen openings; they
  moved 75 cm in to +-1650. The third shared table's north bench sat under the bar's counter
  overhang; it moved 1 m south. The pylon sign's posts started 2 cm above the grass apron (they
  floated); the sign now stands on a buried stone foot. The kerb ring's runs overlapped at the
  corners with coplanar tops (z-fighting); they now straddle the pad edge and butt cleanly, with the
  pad layers ending inside them. On a sloped site the grass apron and pad body floated above the
  lowest traced ground (up to the 300 cm flat tolerance); the plinth now closes down to that lowest
  ground. The south kerb walled off the terrace's entrance gap; it is split at the gap and a
  threshold bridges it. Every sign's lettering was brown (62,40,16); it is now a neutral near-black
  (24,22,20). The River Walk keep-out was sampled at five points; it now samples the pad, shed and
  terrace corners too (no ring 2 site is inside it, so no hall moves). Coplanar faces found by an
  offline box-by-box check are fixed (posts, shelves, clamps, trims, case glass, hatch and skylight).
- Real kit meshes instead of engine primitives where the project kit has one, each loaded before
  anything is destroyed and each with the built piece as its fallback: the round stone planter
  (SM_Lifex_RoundPlanter) with a real shrub (SM_ext_shrub) in it, the terrace umbrella (SM_Hwlx_UmbBase,
  UmbPole, UmbCanopy: a proper 12-sided canopy with a liner instead of four tilted slabs), the bar
  stools (SM_Hwlx_StoolMetal, StoolSeat, StoolBack), the string-light bulbs (SM_Hwlx_Bulb) and the
  bottles (SM_Hwlx_Bottle).
- Real thickness and detail: I-beam columns and beams with base plates, anchor bolts, cap plates,
  knee braces, purlins, standing-seam roof ribs, edge trim, skylight curb rings and caps, roof plant
  with a fan grille, a vent stack and a hatch; paver courses with tight joints over a dark bedding
  slab and a darker border course; a kerbed entrance with a threshold; counters with a recessed plinth,
  a framed face panel, a stone top on a dark edge band, an under-top LED, a glass pastry case with a
  lit shelf, a POS terminal, pendant shades and a slatted back panel; a bar with a paneled base, a
  black stone top, a tap tower, glassware, a fruit bowl, pendant shades on a rail and a bottle gantry;
  shared tables with an apron, steel C-frame legs, slatted benches, rimmed plates, cups with saucers,
  cutlery, napkins and a flower vase; terrace planks, rail clamps, lantern posts and a bin with slats.
- No browns, no people: the sign lettering is neutral, the umbrella canopies are cream/sage/navy
  fabric, the planters are stone, and nothing here is a person.

Model: Muse Ember 1.1 Free (job 582 author); photoreal pass 619 by SubQ Savant 1.4 Free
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
    "stone_dark": [PLZ + "M_PLZ_StoneDark", SF + "M_SF_BlackMetal"],
    "granite": [RB + "M_RB_PathGranite", PLZ + "M_PLZ_StoneDark"],
    "stone_white": [PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "jet": [PLZ + "M_PLZ_Jet", PLZ + "M_PLZ_Black"],
    "dark_metal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "M_SF_BrassGold"],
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

# Existing kit meshes only, checked under unreal/Content/ on this branch. A key that is missing at run
# time is logged and its builder falls back to the engine-shape piece (nothing is created).
MESH_PATHS = {
    "round_planter": LX + "SM_Lifex_RoundPlanter",          # foot z 0, top z 50, r 61 at scale 1
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",            # ~1 m strap-leaf shrub, pivot at the soil
    "umb_base": "/Game/City/Hangout/Wellness/SM_Hwlx_UmbBase",
    "umb_pole": "/Game/City/Hangout/Wellness/SM_Hwlx_UmbPole",
    "umb_canopy": "/Game/City/Hangout/Wellness/SM_Hwlx_UmbCanopy",
    "stool_metal": "/Game/City/Hangout/Wellness/SM_Hwlx_StoolMetal",
    "stool_seat": "/Game/City/Hangout/Wellness/SM_Hwlx_StoolSeat",
    "stool_back": "/Game/City/Hangout/Wellness/SM_Hwlx_StoolBack",
    "bulb": "/Game/City/Hangout/Wellness/SM_Hwlx_Bulb",
    "bottle": "/Game/City/Hangout/Wellness/SM_Hwlx_Bottle",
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
PAVE, JOINT = 200.0, 0.6              # paver module and joint width (cm)
TEXT_DARK = (24, 22, 20)              # sign lettering: neutral near-black, never brown

LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0}
M = {}
MESHES = {}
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


def load_meshes():
    """Existing kit meshes only, loaded before anything is destroyed. A missing one is logged and
    its builder keeps the engine-shape fallback; nothing is created."""
    for key, path in MESH_PATHS.items():
        try:
            if eal.does_asset_exist(path):
                sm = unreal.load_asset(path)
                if sm is not None:
                    MESHES[key] = sm
                    continue
            log(f"mesh {key}: {path} is not on this branch, its built fallback is used")
        except Exception as e:  # noqa: BLE001
            log(f"mesh {key}: {path} did not load ({e}), its built fallback is used")
    log(f"meshes: {len(MESHES)}/{len(MESH_PATHS)} existing kit meshes loaded, none created")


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


NO_SHADOW = ("glow", "bulb", "glass", "wire", "bloom", "flower", "pave")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A hall builds into its own Batch, merged only
    when the whole hall succeeds."""

    def __init__(self):
        self.q = {}
        self.meshes = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        path = mesh if isinstance(mesh, str) else mesh.get_path_name()
        if not isinstance(mesh, str):
            self.meshes[path] = mesh
        self.q.setdefault((label, path, mk), []).append(t)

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

    def mesh(self, label, mk, key, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        """A real kit mesh instance; False when that mesh is not on this branch (use the fallback)."""
        sm = MESHES.get(key)
        if sm is None:
            return False
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        self._put(label, sm, mk, xform(x, y, z, yaw, pitch, roll, sx, sy, sz))
        return True

    def fit(self, label, mk, key, x, y, z0, tx, ty, tz, yaw=0.0):
        """A real kit mesh scaled from its own bounds to tx x ty x tz, bottom centred on z0."""
        sm = MESHES.get(key)
        if sm is None:
            return False
        bb = sm.get_bounding_box()
        lo, hi = bb.min, bb.max
        w = max(hi.x - lo.x, 0.01)
        d = max(hi.y - lo.y, 0.01)
        h = max(hi.z - lo.z, 0.01)
        sx, sy, sz = tx / w, ty / d, tz / h
        ox, oy = rel(0.0, 0.0, yaw, (lo.x + hi.x) / 2.0 * sx, (lo.y + hi.y) / 2.0 * sy)
        self._put(label, sm, mk, xform(x - ox, y - oy, z0 - lo.z * sz, yaw, 0.0, 0.0, sx, sy, sz))
        return True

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
        self.meshes.update(other.meshes)
        self.texts += other.texts
        self.lights += other.lights

    def flush(self):
        n = 0
        for (label, path, mk), ts in sorted(self.q.items()):
            mesh = self.meshes[path] if path in self.meshes else unreal.load_asset(path)
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor(f"{label}_{mk}_{path.rsplit('/', 1)[-1].split('.')[0]}", mesh, M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.meshes, self.texts, self.lights = {}, {}, [], []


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

    def mesh(self, label, mk, key, lx, ly, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        x, y = self.world(lx, ly)
        return self.b.mesh(label, mk, key, x, y, self.oz + z, self.yaw + yaw, pitch, roll, sx, sy, sz)

    def fit(self, label, mk, key, lx, ly, z0, tx, ty, tz, yaw=0.0):
        x, y = self.world(lx, ly)
        return self.b.fit(label, mk, key, x, y, self.oz + z0, tx, ty, tz, self.yaw + yaw)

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
    """A round stone planter with soil and a real shrub (three leaf clumps if it isn't there),
    ringed with flowers. Same centre as before; the real pot is wider and taller than the old one."""
    top = 62.0
    if not f.fit("pl_pot", "planter", "round_planter", lx, ly, z0, 110.0, 110.0, top):
        f.cyl("pl_plinth", "stone", lx, ly, z0 - 2.0, z0 + 8.0, 44.0)
        f.cyl("pl_body", "planter", lx, ly, z0 + 8.0, z0 + 62.0, 38.0)
        f.cyl("pl_lip", "planter", lx, ly, z0 + 62.0, z0 + 70.0, 42.0)
        top = 70.0
    f.cyl("pl_soil", "soil", lx, ly, z0 + top - 10.0, z0 + top - 4.0, 46.0)
    if not f.mesh("pl_shrub", "shrub", "shrub", lx, ly, z0 + top - 6.0,
                  yaw=(abs(lx) * 3.0 + abs(ly) * 7.0) % 360.0, sx=0.55):
        f.ell("pl_shrub", "shrub", lx, ly, z0 + top + 30.0, 34.0, 34.0, 28.0)
        f.ell("pl_shrub2", "shrub", lx + 18.0, ly + 10.0, z0 + top + 22.0, 24.0, 24.0, 20.0)
        f.ell("pl_shrub3", "shrub", lx - 16.0, ly - 12.0, z0 + top + 24.0, 22.0, 22.0, 19.0)
    for k in range(6):
        x, y = rel(lx, ly, k * 60.0 + rng.uniform(-8.0, 8.0), 27.0, 0.0)
        f.ell("pl_flower", rng.choice(("flower_white", "flower_red", "flower_gold", "bloom")), x, y,
              z0 + top - 1.0, 7.0, 7.0, 5.0)
    bump("planters")


def bollard(f, lx, ly, z0):
    """A slim black path bollard with a steel collar and a warm glowing head under a cap."""
    f.box("boll_base", "black", lx, ly, z0 - 1.0, z0 + 2.0, 22.0, 22.0)
    f.cyl("boll_pole", "black", lx, ly, z0 + 2.0, z0 + 62.0, 5.0)
    f.cyl("boll_band", "steel", lx, ly, z0 + 58.0, z0 + 63.0, 6.2)
    f.cyl("boll_glass", "bulb_warm", lx, ly, z0 + 63.0, z0 + 80.0, 4.4)
    f.cyl("boll_cage", "black", lx, ly, z0 + 76.0, z0 + 79.0, 5.6)
    f.cyl("boll_cap", "black", lx, ly, z0 + 80.0, z0 + 87.0, 7.0)
    f.ell("boll_top", "black", lx, ly, z0 + 86.5, 6.5, 6.5, 2.5)
    bump("bollards")


def waste_bin(f, lx, ly, z0):
    """A dark-metal litter bin with steel slats, a rim and a domed lid."""
    f.cyl("bin_foot", "black", lx, ly, z0, z0 + 10.0, 18.0)
    f.cyl("bin_body", "dark_metal", lx, ly, z0 + 10.0, z0 + 84.0, 26.0)
    for k in range(10):
        a = k * 36.0
        x, y = rel(lx, ly, a, 26.0, 0.0)
        f.box("bin_slat", "steel", x, y, z0 + 12.0, z0 + 80.0, 4.0, 3.0, yaw=a)
    f.cyl("bin_rim", "steel", lx, ly, z0 + 80.0, z0 + 86.0, 27.5)
    f.cyl("bin_lid", "black", lx, ly, z0 + 86.0, z0 + 94.0, 30.0)
    f.ell("bin_dome", "black", lx, ly, z0 + 93.0, 29.0, 29.0, 5.0)
    bump("bins")


def festoon(b, x0, y0, z0, x1, y1, z1, sag=70.0, step=260.0):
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
        b.cyl("fest_holder", "black", p[0], p[1], p[2] - 2.0, p[2] + 1.5, 1.2)
        if not b.mesh("fest_bulb", "bulb_warm" if i % 3 else "bulb_amber", "bulb",
                      p[0], p[1], p[2] - 9.5, sx=0.7):
            b.ell("fest_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 7.0,
                  3.6, 3.6, 5.0)
    bump("festoon spans")


def shared_table(f, lx, ly, z0, yaw=0.0, umbrella=False, mk="fabric_cream"):
    """A long shared table: a pale stone top on a steel edge frame and C-legs, slatted benches
    both sides, set places down its length, and an optional parasol (the real umbrella kit)."""
    tf = f.sub(lx, ly, yaw, z0)
    W, D, H = 360.0, 110.0, 75.0
    tf.box("table_edge", "dark_metal", 0.0, 0.0, H - 2.0, H, W, D)
    if umbrella:                                    # the top is built round a parasol pole hole
        hw = 6.0
        tw, td = W - 6.0, D - 6.0
        tf.box("table_top", "stone_white", -(tw / 4.0 + hw / 2.0), 0.0, H, H + 5.0, tw / 2.0 - hw, td)
        tf.box("table_top", "stone_white", tw / 4.0 + hw / 2.0, 0.0, H, H + 5.0, tw / 2.0 - hw, td)
        tf.box("table_top", "stone_white", 0.0, -(td / 4.0 + hw / 2.0), H, H + 5.0, 2 * hw, td / 2.0 - hw)
        tf.box("table_top", "stone_white", 0.0, td / 4.0 + hw / 2.0, H, H + 5.0, 2 * hw, td / 2.0 - hw)
    else:
        tf.box("table_top", "stone_white", 0.0, 0.0, H, H + 5.0, W - 6.0, D - 6.0)
    for sy in (-1.0, 1.0):                          # apron under the top
        tf.box("table_apron", "black", 0.0, sy * (D / 2.0 - 10.0), H - 12.0, H - 2.0, W - 40.0, 3.0)
    for sx in (-1.0, 1.0):                          # C-frame legs at the ends
        for sy in (-1.0, 1.0):
            tf.box("table_leg", "steel", sx * (W / 2.0 - 34.0), sy * (D / 2.0 - 9.0), -2.0, H - 2.0, 8.0, 6.0)
        tf.box("table_foot", "steel", sx * (W / 2.0 - 34.0), 0.0, -2.0, 2.0, 10.0, D - 4.0)
    if umbrella:                                    # the stretcher splits round the parasol pole
        for sx in (-1.0, 1.0):
            tf.box("table_stretcher", "steel", sx * (W - 60.0) / 4.0 + sx * 3.0, 0.0, 24.0, 28.0,
                   (W - 60.0) / 2.0 - 6.0, 6.0)
    else:
        tf.box("table_stretcher", "steel", 0.0, 0.0, 24.0, 28.0, W - 60.0, 6.0)
    for sy in (-1.0, 1.0):                          # bench seats, 43..48 cm high, four slats
        by = sy * (D / 2.0 + 32.0)
        for k in range(4):
            tf.box("table_bench", "stone_white", 0.0, by + (k - 1.5) * 12.4, 43.0, 47.0, W - 20.0, 10.6)
        tf.box("table_bench_rail", "black", 0.0, by, 40.0, 43.0, W - 60.0, 4.0)
        for sx in (-1.0, 1.0):
            tf.box("table_bench_leg", "black", sx * (W / 2.0 - 30.0), by, -2.0, 43.0, 6.0, 30.0)
    for i in range(4):                              # place settings down the table
        px = -135.0 + i * 90.0
        for py in (-28.0, 28.0):
            tf.cyl("table_plate_rim", "stone_white", px, py, H + 5.0, H + 6.0, 14.0)
            tf.cyl("table_plate_well", "stone_white", px, py, H + 6.0, H + 6.4, 10.0)
            tf.box("table_napkin", "stone_white", px, py, H + 6.4, H + 7.0, 7.0, 5.0)
            tf.box("table_fork", "steel", px - 17.0, py, H + 5.0, H + 5.6, 1.5, 10.0)
            tf.box("table_knife", "steel", px + 15.0, py, H + 5.0, H + 5.6, 1.5, 10.0)
            tf.cyl("table_cup_saucer", "stone_white", px + 25.0, py, H + 5.0, H + 5.8, 6.5)
            tf.cyl("table_cup", "glass", px + 25.0, py, H + 5.8, H + 13.5, 3.4)
    if not umbrella:
        tf.cyl("table_vase", "glass", 0.0, 0.0, H + 5.0, H + 17.0, 3.5)
        tf.cyl("table_stem", "shrub", 0.0, 0.0, H + 17.0, H + 28.0, 0.6)
        tf.ell("table_bloom", "flower_white", 0.0, 0.0, H + 31.0, 4.0, 4.0, 4.5)
    if umbrella:                                    # freestanding parasol through the table hole
        if tf.mesh("table_umb_base", "dark_metal", "umb_base", 0.0, 0.0, 0.0):
            tf.mesh("table_umb_pole", "steel", "umb_pole", 0.0, 0.0, 0.0)
            tf.mesh("table_umb_canopy", mk, "umb_canopy", 0.0, 0.0, 0.0)
        else:
            tf.cyl("table_umb_base", "dark_metal", 0.0, 0.0, 0.0, 10.0, 27.0)
            tf.cyl("table_umb_pole", "black", 0.0, 0.0, 8.0, 240.0, 2.2)
            for k in range(8):
                a = k * 45.0
                cx, cy = rel(0.0, 0.0, a, 80.0, 0.0)
                tf.boxc("table_umb_panel", mk, cx, cy, 228.0 + (k % 2) * 0.15,
                        170.0, 80.0, 2.0, yaw=a, pitch=-14.0)
            tf.cyl("table_umb_finial", "steel", 0.0, 0.0, 240.0, 252.0, 3.0)
    bump("shared tables")


# ------------------------------------------------------------------ counters and bar
def counter(cf, name, rng):
    """One food counter in its own frame: local +x along the counter, the serving front
    faces local -y, the kitchen shelving stands behind it at local +y. cf sits on the floor."""
    W, D = 680.0, 95.0
    fy = -D / 2.0                                   # front face
    cf.box("cnt_plinth", "dark_metal", 0.0, 0.0, 0.0, 8.0, W - 30.0, D - 16.0)
    cf.box("cnt_kick", "black", 0.0, 0.0, 8.0, 12.0, W - 24.0, D - 12.0)   # shadow gap over the plinth
    cf.box("cnt_body", "stone_white", 0.0, 0.0, 12.0, 96.0, W, D)
    cf.box("cnt_face", "stone_white", 0.0, fy - 2.0, 16.0, 92.0, W - 60.0, 4.0)
    cf.box("cnt_band", "dark_metal", 0.0, 0.0, 96.0, 102.0, W + 6.0, D + 6.0)
    cf.box("cnt_top_edge", "dark_metal", 0.0, 0.0, 102.0, 107.0, W + 24.0, D + 24.0)
    cf.box("cnt_top", "concrete", 0.0, 0.0, 107.0, 110.0, W + 16.0, D + 16.0)
    for i in range(4):                              # finned lower front, proud of the face
        fx = -270.0 + i * 135.0
        cf.box("cnt_fin", "steel", fx, fy - 5.0, 20.0, 58.0, 8.0, 2.0)
    cf.box("cnt_led", "glow_warm", 0.0, fy - 13.0, 100.5, 102.0, W - 40.0, 1.0)
    # lit fascia name over the face: board 0.2 into the face, glow face butted, text off the glow
    cf.box("cnt_sign", "black", -30.0, fy - 4.8, 62.0, 94.0, W - 180.0, 2.0)
    cf.box("cnt_sign_face", "glow_warm", -30.0, fy - 6.2, 66.0, 90.0, W - 210.0, 0.8)
    cf.text("cnt_name", name, -30.0, fy - 7.0, 78.0, 16.0, TEXT_DARK, yaw=270.0)
    # menu board at the right end, lit lines butting the board face
    cf.box("cnt_menu", "black", 250.0, fy - 4.5, 26.0, 58.0, 92.0, 2.0)
    for i in range(3):
        cf.box("cnt_menu_line", "glow_white", 250.0, fy - 6.0,
               52.0 - i * 9.0, 54.5 - i * 9.0, 64.0, 1.0)
    # bottles along the back of the counter top, and jars on the rear shelves
    for i in range(6):
        bx = -W / 2.0 + 60.0 + i * ((W - 200.0) / 5.0)
        if not cf.mesh("cnt_bottle", "bottle", "bottle", bx, 18.0, 110.0, sx=0.7):
            cf.cyl("cnt_bottle", "bottle", bx, 18.0, 110.0, 132.0, 4.5)
    for sx in (-1.0, 1.0):
        cf.box("cnt_upright", "dark_metal", sx * (W / 2.0 - 24.0), 150.0, 0.0, 210.0, 8.0, 30.0)
    cf.box("cnt_back_panel", "dark_metal", 0.0, 162.0, 12.0, 210.0, W - 60.0, 4.0)
    for k in range(6):                              # slats over the back panel, shadow gaps between
        cf.box("cnt_back_slat", "steel", 0.0, 159.0, 20.0 + k * 32.0, 23.0 + k * 32.0, W - 70.0, 2.0)
    for sz in (112.0, 154.0):
        cf.box("cnt_shelf", "steel", 0.0, 150.0, sz, sz + 5.0, W - 56.0, 34.0)
        cf.box("cnt_shelf_glow", "glow_warm", 0.0, 150.0 - 17.5, sz - 3.0, sz - 1.5, W - 80.0, 1.0)
        for i in range(7):
            jx = -W / 2.0 + 50.0 + i * ((W - 100.0) / 6.0)
            cf.cyl("cnt_jar", rng.choice(("bottle", "glass")), jx, 150.0, sz + 5.0, sz + 23.0, 6.0)
    cf.box("cnt_back_low", "dark_metal", 0.0, 150.0, 12.0, 112.0, W - 56.0, 26.0)
    # glass pastry case on the top: steel frame, glass sides, a lit shelf, pastries
    cx, cy = -60.0, 4.0
    CW, CD, CH = 360.0, 100.0, 202.0
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            cf.box("case_post", "steel", cx + sx * (CW / 2.0 - 3.0), cy + sy * (CD / 2.0 - 3.0),
                   110.0, 110.0 + CH + 2.0, 4.0, 4.0)
    cf.box("case_glass_f", "glass", cx, cy - CD / 2.0, 130.0, 310.0, CW - 8.0, 0.6)
    cf.box("case_glass_b", "glass", cx, cy + CD / 2.0, 130.0, 310.0, CW - 8.0, 0.6)
    cf.box("case_glass_t", "glass", cx, cy, 310.0, 312.0, CW - 8.0, CD - 8.0)
    cf.box("case_base", "jet", cx, cy, 110.0, 130.0, CW - 10.0, CD - 10.0)
    cf.box("case_shelf", "glass", cx, cy, 220.0, 221.0, CW - 12.0, CD - 12.0)
    cf.box("case_glow", "glow_warm", cx, cy, 306.0, 308.0, CW - 20.0, CD - 20.0)
    for k, (px, py, pz) in enumerate(((-110.0, -22.0, 138.0), (-20.0, -22.0, 138.0), (70.0, -22.0, 138.0),
                                     (-70.0, 22.0, 138.0), (20.0, 22.0, 138.0),
                                     (-90.0, 0.0, 229.0), (0.0, 0.0, 229.0), (90.0, 0.0, 229.0))):
        cf.ell("case_pastry" if k % 2 else "case_tart", "bloom" if k % 2 else "flower_gold",
               cx + px, cy + py, pz, 16.0, 16.0, 8.0)
    # POS terminal on the top
    cf.box("pos_stand", "black", 230.0, 0.0, 110.0, 128.0, 10.0, 10.0)
    cf.box("pos_screen", "dark_metal", 230.0, -3.0, 128.0, 158.0, 26.0, 3.0)
    cf.box("pos_glow", "glow_white", 230.0, -4.7, 132.0, 154.0, 20.0, 0.4)
    # two pendant shades over the counter, wired from the roof (clear of the pastry case)
    for px in (-300.0, 300.0):
        cf.cyl("cnt_pendant_wire", "wire", px, -30.0, 330.0, 560.0, 0.8)
        cf.cyl("cnt_pendant_shade", "black", px, -30.0, 318.0, 330.0, 12.0)
        cf.cyl("cnt_pendant_shade2", "black", px, -30.0, 312.0, 318.0, 16.0)
        cf.ell("cnt_pendant_bulb", "bulb_warm", px, -30.0, 306.0, 5.0, 5.0, 6.0)
    bump("counters")


def central_bar(f, bar_name):
    """The central bar island. f is the hall frame (floor at local z 0)."""
    bf = f.sub(0.0, 150.0, 0.0, 0.0)
    W, D = 1500.0, 620.0
    fy = -D / 2.0
    bf.box("bar_plinth", "dark_metal", 0.0, 0.0, 0.0, 8.0, W - 40.0, D - 24.0)
    bf.box("bar_kick", "black", 0.0, 0.0, 8.0, 12.0, W - 32.0, D - 16.0)   # shadow gap over the plinth
    bf.box("bar_body", "stone", 0.0, 0.0, 12.0, 96.0, W, D)
    bf.box("bar_panel", "stone_white", 0.0, fy - 2.0, 20.0, 90.0, W - 80.0, 4.0)
    bf.box("bar_band", "dark_metal", 0.0, 0.0, 96.0, 102.0, W + 6.0, D + 6.0)
    bf.box("bar_top_edge", "dark_metal", 0.0, 0.0, 102.0, 106.0, W + 80.0, D + 80.0)
    bf.box("bar_top", "jet", 0.0, 0.0, 106.0, 110.0, W + 64.0, D + 64.0)
    for i in range(7):                              # finned lower front (south face), under the name
        fx = -W / 2.0 + 100.0 + i * ((W - 200.0) / 6.0)
        bf.box("bar_fin", "steel", fx, fy - 4.0, 22.0, 52.0, 10.0, 2.0)
    # lit bar name on the front fascia
    bf.box("bar_sign", "black", 0.0, fy - 4.0, 60.0, 92.0, 700.0, 2.0)
    bf.box("bar_sign_face", "glow_warm", 0.0, fy - 5.4, 64.0, 88.0, 670.0, 0.8)
    bf.text("bar_name", bar_name, 0.0, fy - 6.4, 76.0, 15.0, TEXT_DARK, yaw=270.0)
    # foot rail along the south face on brackets
    for sx in (-600.0, -200.0, 200.0, 600.0):
        bf.box("bar_rail_brk", "steel", sx, fy - 22.0, 18.0, 28.0, 6.0, 44.0)
    bf.rod("bar_footrail", "brass", 0.0, fy - 44.0, 25.0, W - 100.0, 3.0, yaw=0.0, pitch=90.0)
    # standing ledge along the north face
    bf.box("bar_ledge", "steel", 0.0, D / 2.0 + 18.0, 104.0, 112.0, W - 60.0, 36.0)
    bf.box("bar_ledge_glow", "glow_warm", 0.0, D / 2.0 + 35.0, 108.0, 109.5, W - 80.0, 1.0)
    # bottle shelf gantry rising from the top: posts, two shelves, bottles, pendants
    for sx in (-1.0, 1.0):
        bf.cyl("bar_post", "black", sx * 650.0, 0.0, 110.0, 308.0, 5.0)
    bf.box("bar_gantry_top", "black", 0.0, 0.0, 308.0, 320.0, 1400.0, 14.0)
    for sz in (190.0, 244.0):
        bf.box("bar_shelf", "steel", 0.0, 0.0, sz, sz + 5.0, 1350.0, 90.0)
        bf.box("bar_shelf_glow", "glow_warm", 0.0, -45.5, sz - 3.0, sz - 1.5, 1300.0, 1.0)
        for i in range(9):
            bx = -600.0 + i * 150.0
            if not bf.mesh("bar_bottle", "bottle" if i % 2 else "glass", "bottle",
                           bx, 0.0, sz + 5.0, sx=0.9):
                bf.cyl("bar_bottle", "bottle" if i % 2 else "glass", bx, 0.0, sz + 5.0, sz + 34.0, 5.0)
    # pendant shades on a rail over the bar front
    bf.box("bar_pendant_rail", "steel", 0.0, -200.0, 316.0, 320.0, 1400.0, 4.0)
    for sx in (-1.0, 1.0):
        bf.cyl("bar_rail_post", "black", sx * 660.0, -200.0, 110.0, 316.0, 3.0)
    for i in range(5):
        px = -520.0 + i * 260.0
        bf.cyl("bar_pendant_wire", "wire", px, -200.0, 280.0, 316.0, 1.0)
        bf.cyl("bar_pendant_shade", "black", px, -200.0, 268.0, 280.0, 12.0)
        bf.cyl("bar_pendant_shade2", "black", px, -200.0, 262.0, 268.0, 16.0)
        bf.ell("bar_pendant", "bulb_warm", px, -200.0, 256.0, 5.5, 5.5, 7.0)
    # beer taps on the top
    bf.box("bar_tap_base", "steel", 300.0, -120.0, 110.0, 114.0, 96.0, 26.0)
    bf.cyl("bar_tap_col", "steel", 300.0, -120.0, 114.0, 152.0, 4.0)
    for k in range(4):
        tx = 300.0 - 33.0 + k * 22.0
        bf.cyl("bar_tap", "steel", tx, -120.0, 114.0, 146.0, 2.6)
        bf.box("bar_tap_handle", "black", tx, -134.0, 146.0, 158.0, 4.0, 16.0)
    # glassware, a fruit bowl and mats on the bar top
    for i in range(5):
        gx = -500.0 + i * 60.0
        bf.cyl("bar_glass", "glass", gx, 120.0, 110.0, 124.0, 3.2)
    bf.cyl("bar_bowl", "stone_white", -120.0, 120.0, 110.0, 118.0, 16.0)
    for k in range(5):
        a = k * 72.0
        fx, fy2 = rel(-120.0, 120.0, a, 8.0, 0.0)
        bf.ell("bar_fruit", ("flower_gold", "flower_red", "bloom")[k % 3], fx, fy2, 118.0, 5.0, 5.0, 4.5)
    bf.box("bar_mat", "black", 0.0, -250.0, 110.0, 111.0, 240.0, 36.0)
    # stools along the south face (the real kit stool when it loads)
    for i in range(6):
        sx = -625.0 + i * 250.0
        sy = fy - 85.0
        if bf.mesh("bar_stool_metal", "dark_metal", "stool_metal", sx, sy, 0.0, yaw=90.0):
            bf.mesh("bar_stool_seat", "fabric_sage", "stool_seat", sx, sy, 0.0, yaw=90.0)
            bf.mesh("bar_stool_back", "dark_metal", "stool_back", sx, sy, 0.0, yaw=90.0)
        else:
            bf.cyl("bar_stool_foot", "black", sx, sy, 0.0, 4.0, 22.0)
            bf.cyl("bar_stool_stem", "black", sx, sy, 4.0, 74.0, 4.0)
            for k in range(8):
                a = k * 45.0
                px, py = rel(sx, sy, a, 16.0, 0.0)
                bf.box("bar_stool_ring", "steel", px, py, 27.0, 30.0, 13.0, 2.0, yaw=a + 90.0)
            bf.cyl("bar_stool_seat", "dark_metal", sx, sy, 74.0, 80.0, 17.0)
            bf.cyl("bar_stool_cushion", "fabric_sage", sx, sy, 80.0, 84.0, 19.0)
    bump("central bars")


# ------------------------------------------------------------------ the shed structure
def column(f, px, py, h=520.0, base=True):
    """A steel I-section column with a grouted base plate, anchor bolts and a cap plate."""
    if base:
        f.box("col_plate", "steel", px, py, 0.0, 2.0, 40.0, 40.0)
        f.box("col_grout", "black", px, py, 2.0, 4.0, 30.0, 30.0)
        for k in range(4):
            bx, by = rel(px, py, k * 90.0 + 45.0, 15.0, 0.0)
            f.cyl("col_bolt", "steel", bx, by, 0.0, 2.8, 1.6)
    f.box("col_flange", "dark_metal", px, py - 11.0, 4.0, h - 20.0, 30.0, 6.0)
    f.box("col_flange", "dark_metal", px, py + 11.0, 4.0, h - 20.0, 30.0, 6.0)
    f.box("col_web", "dark_metal", px, py, 4.0, h - 20.0, 6.0, 16.0)
    f.box("col_cap", "steel", px, py, h - 20.0, h, 34.0, 34.0)


def ibeam_x(f, lx, ly, z0, span, h=40.0, w=30.0):
    """An I-section beam running along local x: bottom flange, web, top flange."""
    f.box("beam_bf", "dark_metal", lx, ly, z0, z0 + 3.0, span, w)
    f.box("beam_web", "dark_metal", lx, ly, z0 + 3.0, z0 + h - 3.0, span, 8.0)
    f.box("beam_tf", "dark_metal", lx, ly, z0 + h - 3.0, z0 + h, span, w)


def ibeam_y(f, lx, ly, z0, span, h=40.0, w=30.0):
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
    # ---- shed structure: I-section columns, plates, beams, braces, roof
    col_x = (-1600.0, -550.0, 550.0, 1600.0)
    for px in col_x:
        for py in (hy - 1050.0, hy + 1050.0):
            column(f, px, py)
    for px in (-1720.0, 1720.0):                    # south edge posts carrying the fascia beam
        column(f, px, hy - 1185.0)
    for py in (hy - 1050.0, hy + 1050.0):           # long beams on the column rows
        ibeam_x(f, 0.0, py, 520.0, 3450.0)
    for px in col_x:                                # cross beams butt the long beams' inner faces
        ibeam_y(f, px, hy, 520.0, 2070.0)
    for px in (-1720.0, 1720.0):                     # end ties from the south posts to the long beams
        ibeam_y(f, px, hy - 1125.0, 530.0, 120.0, h=30.0, w=20.0)
    for px in col_x:                                # knee braces at every column, in the long walls
        for py in (hy - 1050.0, hy + 1050.0):
            f.rod("shed_brace", "steel", px + 55.0, py, 480.0, 130.0, 3.2, yaw=0.0, pitch=48.0)
            f.rod("shed_brace", "steel", px - 55.0, py, 480.0, 130.0, 3.2, yaw=0.0, pitch=-48.0)
    f.box("shed_fascia_beam", "dark_metal", 0.0, hy - 1185.0, 520.0, 580.0, 3600.0, 65.0)
    f.box("shed_fascia_cap", "steel", 0.0, hy - 1185.0, 580.0, 584.0, 3620.0, 70.0)
    f.box("shed_roof", "concrete", 0.0, hy, 560.0, 578.0, 3640.0, 2440.0)
    for k in range(5):                              # purlins under the roof deck, seen from below
        f.box("roof_purlin", "dark_metal", 0.0, hy - 700.0 + k * 350.0, 548.0, 560.0, 3440.0, 8.0)
    for k in range(61):                             # standing-seam roof ribs, 60 cm apart
        rx = -1800.0 + k * 60.0
        f.box("roof_rib", "steel", rx, hy, 578.0, 580.0, 2.5, 2420.0)
    for sy in (-1.0, 1.0):                           # roof edge trim (wrapping the roof edge)
        f.box("roof_edge", "steel", 0.0, hy + sy * 1223.0, 568.0, 580.0, 3632.0, 4.0)
    for sx in (-1.0, 1.0):
        f.box("roof_edge_y", "steel", sx * 1821.0, hy, 568.0, 580.0, 4.0, 2438.0)
    for sx in (-1.0, 1.0):                           # downpipes on the north corners
        f.cyl("downpipe", "steel", sx * 1725.0, hy + 1155.0, 0.0, 548.0, 5.0)
        f.box("downpipe_hopper", "steel", sx * 1725.0, hy + 1155.0, 548.0, 560.0, 18.0, 18.0)
    for px in (-1100.0, 0.0, 1100.0):               # skylights: curb ring, cap, lit glass
        sky_w, sky_d = 940.0, 540.0
        for sx in (-1.0, 1.0):
            f.box("sky_curb", "black", px + sx * (sky_w / 2.0 - 4.0), hy + 420.0, 578.0, 586.0, 8.0, sky_d)
        for sy in (-1.0, 1.0):
            f.box("sky_curb", "black", px, hy + 420.0 + sy * (sky_d / 2.0 - 4.0), 578.0, 586.0, sky_w - 16.0, 8.0)
        for sx in (-1.0, 1.0):
            f.box("sky_cap", "steel", px + sx * (sky_w / 2.0 + 1.0), hy + 420.0, 586.0, 588.0, 6.0, sky_d + 10.0)
        for sy in (-1.0, 1.0):
            f.box("sky_cap", "steel", px, hy + 420.0 + sy * (sky_d / 2.0 + 1.0), 586.0, 588.0, sky_w - 8.0, 6.0)
        f.box("sky_glass", "glass_upper", px, hy + 420.0, 586.0, 590.0, sky_w - 10.0, sky_d - 10.0)
        f.box("sky_glow", "glow_white", px, hy + 420.0 - sky_d / 2.0 + 8.0, 584.0, 586.0, sky_w - 40.0, 1.0)
    f.box("roof_plant", "steel", -1350.0, hy - 700.0, 578.0, 640.0, 260.0, 160.0)
    for k in range(6):                              # fan grille on the plant's south face
        f.box("roof_grille", "black", -1350.0, hy - 781.0, 602.0 + k * 6.0, 606.0 + k * 6.0, 200.0, 2.0)
    f.box("roof_plant2", "steel", 1250.0, hy - 650.0, 578.0, 626.0, 200.0, 140.0)
    f.cyl("roof_vent", "dark_metal", 300.0, hy - 800.0, 578.0, 660.0, 26.0)
    f.cyl("roof_vent_cap", "steel", 300.0, hy - 800.0, 660.0, 672.0, 32.0)
    f.box("roof_hatch", "steel", 900.0, hy + 900.0, 578.0, 584.0, 90.0, 70.0)
    f.box("roof_hatch_rim", "black", 900.0, hy + 900.0, 584.0, 588.0, 100.0, 80.0)
    # lit hall name on the south fascia face (beam front at hy-1217.5)
    f.box("hall_sign", "black", 0.0, hy - 1219.0, 528.0, 572.0, 2100.0, 3.0)
    f.box("hall_sign_face", "glow_warm", 0.0, hy - 1221.0, 532.0, 568.0, 2040.0, 1.0)
    f.text("hall_name", hall_name, 0.0, hy - 1223.0, 550.0, 26.0, TEXT_DARK, yaw=270.0)
    # ---- glass wind screens: north wall segments and short end returns (south stays open)
    def screen_y(y, xsegs):
        for xa, xb in xsegs:
            f.box("scr_sill", "stone_white", (xa + xb) / 2.0, y, 0.0, 100.0, xb - xa, 10.0)
            f.box("scr_glass", "glass", (xa + xb) / 2.0, y, 120.0, 258.0, xb - xa, 2.0)
            f.box("scr_glass_up", "glass_upper", (xa + xb) / 2.0, y, 262.0, 380.0, xb - xa, 2.0)
            f.box("scr_shoe", "black", (xa + xb) / 2.0, y, 100.0, 120.0, xb - xa, 8.0)
            f.box("scr_rail", "steel", (xa + xb) / 2.0, y, 380.0, 392.0, xb - xa, 8.0)
            f.box("scr_transom", "steel", (xa + xb) / 2.0, y, 258.0, 262.0, xb - xa, 5.0)
            f.box("scr_glow", "glow_warm", (xa + xb) / 2.0, y - 4.4, 118.0, 120.0, xb - xa - 10.0, 1.0)
            n = max(2, int(math.ceil((xb - xa) / 240.0)))
            for i in range(n + 1):
                mx = xa + i * (xb - xa) / n
                f.box("scr_mull", "black", mx, y, 100.0, 380.0, 7.0, 7.0)
                f.box("scr_clamp", "steel", mx, y, 118.0, 126.0, 11.0, 6.0)
    screen_y(hy + 1150.0, [(-1650.0, -700.0), (-350.0, 350.0), (700.0, 1650.0)])
    for xa, xb in ((-700.0, -350.0), (350.0, 700.0)):   # framed service doors in the two gaps
        for sx in (-1.0, 1.0):
            f.box("door_stile", "dark_metal", (xa + xb) / 2.0 + sx * ((xb - xa) / 2.0 - 5.0),
                  hy + 1150.0, 0.0, 380.0, 10.0, 12.0)
        f.box("door_header", "dark_metal", (xa + xb) / 2.0, hy + 1150.0, 380.0, 392.0, xb - xa, 12.0)
        f.box("door_glass", "glass", (xa + xb) / 2.0, hy + 1150.0, 12.0, 380.0, xb - xa - 12.0, 2.0)
        f.box("door_handle", "steel", (xa + xb) / 2.0 + 40.0, hy + 1148.5, 95.0, 125.0, 3.0, 4.0)
    for sx in (-1.0, 1.0):                          # end screens in short segments, on sill walls
        for ya, yb in ((hy + 250.0, hy + 1050.0), (hy - 1050.0, hy - 400.0)):
            f.box("scr_sill_e", "stone_white", sx * 1720.0, (ya + yb) / 2.0, 0.0, 100.0, 10.0, yb - ya)
            f.box("scr_glass_e", "glass", sx * 1720.0, (ya + yb) / 2.0, 120.0, 258.0, 2.0, yb - ya)
            f.box("scr_glass_up_e", "glass_upper", sx * 1720.0, (ya + yb) / 2.0, 262.0, 380.0, 2.0, yb - ya)
            f.box("scr_shoe_e", "black", sx * 1720.0, (ya + yb) / 2.0, 100.0, 120.0, 8.0, yb - ya)
            f.box("scr_rail_e", "steel", sx * 1720.0, (ya + yb) / 2.0, 380.0, 392.0, 8.0, yb - ya)
            f.box("scr_transom_e", "steel", sx * 1720.0, (ya + yb) / 2.0, 258.0, 262.0, 5.0, yb - ya)
            f.box("scr_glow_e", "glow_warm", sx * 1720.0 - sx * 4.4, (ya + yb) / 2.0, 118.0, 120.0, 1.0, yb - ya - 10.0)
            n = max(2, int(math.ceil((yb - ya) / 240.0)))
            for i in range(n + 1):
                my = ya + i * (yb - ya) / n
                f.box("scr_mull_e", "black", sx * 1720.0, my, 100.0, 380.0, 7.0, 7.0)
    # ---- counters: four along the north wall, one at each short end (moved in from +-1620 so
    # their kitchen shelving stands inside the side screens, not outside them)
    for px in (-1350.0, -450.0, 450.0, 1350.0):
        counter(f.sub(px, hy + 950.0, 0.0, 0.0), counter_names.pop(), rng)
    counter(f.sub(-1450.0, hy + 450.0, 90.0, 0.0), counter_names.pop(), rng)
    counter(f.sub(1450.0, hy + 450.0, -90.0, 0.0), counter_names.pop(), rng)
    # ---- central bar and seating inside
    central_bar(f, bar_name)
    shared_table(f, -1000.0, hy - 550.0, 0.0)
    shared_table(f, 1000.0, hy - 550.0, 0.0)
    shared_table(f, -1000.0, hy - 900.0, 0.0)   # more seating: a food hall is full of tables
    shared_table(f, 1000.0, hy - 900.0, 0.0)
    shared_table(f, 0.0, hy - 1000.0, 0.0)   # 1 m south: its north bench sat under the bar top
    waste_bin(f, -1650.0, hy - 300.0, 0.0)   # moved in from +-1725, clear of the side screens
    waste_bin(f, 1650.0, hy - 300.0, 0.0)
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
    for py in (hy - 1050.0, hy + 1050.0):           # linear LED tucked under both long beams
        f.box("beam_glow", "glow_warm", 0.0, py, 519.0, 520.5, 3100.0, 2.0)
    f.light("hall_light", 0.0, hy, 420.0, 260.0, 2000.0, (255, 210, 160))
    # ---- terrace (south deck): planked deck, glass rail with a centre gap, umbrella tables
    # deck rect in hall-frame coords: y from hy-1200 down to hy-2100, x -1800..1800
    f.box("ter_base", "concrete", 0.0, hy - 1650.0, 0.0, 1.5, 3600.0, 900.0)
    n_pl = 48                                      # stone deck boards, staggered joints, shadow gaps
    pitch = 900.0 / n_pl
    for k in range(n_pl):
        yy = hy - 2100.0 + (k + 0.5) * pitch
        off = ((k % 3) - 1) * 300.0
        cuts = (-1800.0, -600.0 + off, 600.0 + off, 1800.0)
        for s in range(3):
            xa, xb = cuts[s], cuts[s + 1]
            f.box("ter_board", "granite", (xa + xb) / 2.0, yy, 1.5, 3.0, xb - xa - 0.8, pitch - 1.2)
    f.box("ter_fascia", "dark_metal", 0.0, hy - 2100.0, 0.0, 3.4, 3606.0, 4.0)
    rail_y = hy - 2070.0
    for xa, xb in ((-1800.0, -350.0), (350.0, 1800.0)):
        f.box("ter_rail_glass", "glass", (xa + xb) / 2.0, rail_y, 13.0, 113.0, xb - xa, 2.0)
        f.box("ter_rail_top", "steel", (xa + xb) / 2.0, rail_y, 113.0, 121.0, xb - xa, 10.0)
        f.box("ter_rail_shoe", "black", (xa + xb) / 2.0, rail_y, 3.0, 13.0, xb - xa, 10.0)
        n = max(2, int(math.ceil((xb - xa) / 240.0)))
        for i in range(n + 1):
            mx = xa + i * (xb - xa) / n
            f.box("ter_rail_post", "black", mx, rail_y, 3.0, 113.0, 8.0, 8.0)
            f.box("ter_rail_clamp", "steel", mx, rail_y, 11.0, 19.0, 12.0, 6.0)
    for px in (-1200.0, 0.0, 1200.0):
        shared_table(f, px, hy - 1650.0, 3.0, umbrella=True,
                     mk=("fabric_cream", "fabric_sage", "fabric_navy")[int((px + 1200.0) // 1200.0) % 3])
    posts = []
    for px, py in ((-1700.0, hy - 2000.0), (1700.0, hy - 2000.0), (-1700.0, hy - 1350.0), (1700.0, hy - 1350.0)):
        f.box("ter_post_plate", "steel", px, py, 3.0, 5.0, 26.0, 26.0)
        f.cyl("ter_post", "black", px, py, 5.0, 455.0, 5.0)
        f.cyl("ter_post_collar", "steel", px, py, 448.0, 456.0, 6.5)
        f.cyl("ter_lantern_base", "black", px, py, 456.0, 462.0, 9.0)
        f.box("ter_lantern_glass", "glass", px, py, 462.0, 498.0, 14.0, 14.0)
        f.ell("ter_lantern_glow", "bulb_warm", px, py, 480.0, 4.5, 4.5, 6.0)
        for k in range(4):
            mx, my = rel(px, py, k * 90.0, 6.4, 0.0)
            f.box("ter_lantern_mull", "black", mx, my, 460.0, 500.0, 2.0, 2.0)
        f.box("ter_lantern_cap", "black", px, py, 498.0, 504.0, 16.0, 16.0)
        f.cyl("ter_lantern_finial", "steel", px, py, 504.0, 512.0, 2.5)
        (wx, wy) = f.world(px, py)
        posts.append((wx, wy))
    bump("terrace posts", 4)
    festoon(b, posts[0][0], posts[0][1], pz + 450.0, posts[1][0], posts[1][1], pz + 450.0, sag=60.0)
    festoon(b, posts[2][0], posts[2][1], pz + 450.0, posts[3][0], posts[3][1], pz + 450.0, sag=60.0)
    festoon(b, posts[2][0], posts[2][1], pz + 450.0, posts[0][0], posts[0][1], pz + 450.0, sag=60.0)
    festoon(b, posts[3][0], posts[3][1], pz + 450.0, posts[1][0], posts[1][1], pz + 450.0, sag=60.0)
    f.light("ter_light", 0.0, hy - 1650.0, 180.0, 180.0, 1400.0, (255, 205, 150))
    # ---- planting and path lights on the pad
    for px, py in ((-1900.0, hy - 1950.0), (1900.0, hy - 1950.0),
                   (-1900.0, hy + 1150.0), (1900.0, hy + 1150.0)):
        planter(f, rng, px, py, 0.0)
    for px in (-1500.0, -750.0, 750.0, 1500.0):     # along the pad's south edge
        bollard(f, px, PAD_Y - PAD_HD + 120.0, 0.0)
    for px in (-430.0, 430.0):                      # flanking the terrace entrance path
        bollard(f, px, hy - 2260.0, 0.0)
    # ---- pylon sign at the south-east apron corner, on the grass (its foot buried to the grass)
    # faces east (+x) to the street and west (-x) back to the hall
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


def pad(b, cx, cy, gz, low, hw, hd, off_y):
    """The hall's ground: a grass apron round a paved pad with a kerbed edge (butt-jointed and
    open at the terrace entrance) on a plinth that closes down to the lowest ground under it.
    Returns the pad top height the hall stands on."""
    x0, x1 = cx - hw, cx + hw
    y0, y1 = cy + off_y - hd, cy + off_y + hd
    pcx, pcy = cx, cy + off_y
    base = min(low, gz) - 40.0
    # PASS 619 P1: these layers used to be passed as (x, y, z0, z1, sx, sy) to Batch.box, whose
    # signature is (x, y, z, sx, sy, sz) - so the apron and pad were built as vertical slabs.
    flat(b, "grass_soil", "soil", cx, cy, base, gz + 6.0, 2 * SITE_HW, 2 * SITE_HD)
    flat(b, "grass_top", "grass", cx, cy, gz + 6.0, gz + 10.0, 2 * SITE_HW, 2 * SITE_HD)
    flat(b, "pad_body", "stone_dark", pcx, pcy, base, gz + 10.0, 2 * hw, 2 * hd)
    # paving: a dark bedding slab under large-format pavers with tight joints, a darker border course
    flat(b, "pad_bed", "jet", pcx, pcy, gz + 10.0, gz + 11.0, 2 * hw, 2 * hd)
    nx = max(1, int(2 * hw // (PAVE + JOINT)))
    ny = max(1, int(2 * hd // (PAVE + JOINT)))
    tw = (2 * hw - (nx - 1) * JOINT) / nx
    td = (2 * hd - (ny - 1) * JOINT) / ny
    for i in range(nx):
        for j in range(ny):
            tx = x0 + tw / 2.0 + i * (tw + JOINT)
            ty = y0 + td / 2.0 + j * (td + JOINT)
            edge = i in (0, nx - 1) or j in (0, ny - 1)
            flat(b, "pad_paver_edge" if edge else "pad_paver", "stone_dark" if edge else "pave",
                 tx, ty, gz + 11.0, gz + 16.0, tw, td)
    # kerb ring straddling the pad edge (the pad layers end inside it, so no face is coplanar with
    # it); east/west run through the corners, north/south butt between them; the south side opens
    # at the terrace entrance path
    for sx in (-1.0, 1.0):
        kx = pcx + sx * hw
        flat(b, "kerb_body", "kerb", kx, pcy, gz - 40.0, gz + 38.0, 36.0, 2 * hd + 72.0)
        flat(b, "kerb_cap", "kerb", kx, pcy, gz + 38.0, gz + 41.0, 32.0, 2 * hd + 68.0)
    flat(b, "kerb_body", "kerb", pcx, y1, gz - 40.0, gz + 38.0, 2 * hw - 36.0, 36.0)
    flat(b, "kerb_cap", "kerb", pcx, y1, gz + 38.0, gz + 41.0, 2 * hw - 40.0, 32.0)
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
              (cx - PAD_HW, cy + PAD_Y - PAD_HD), (cx + PAD_HW, cy + PAD_Y - PAD_HD),
              (cx - PAD_HW, cy + PAD_Y + PAD_HD), (cx + PAD_HW, cy + PAD_Y + PAD_HD),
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
           (cx - PAD_HW, cy + PAD_Y - PAD_HD), (cx + PAD_HW, cy + PAD_Y + PAD_HD)]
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
        pz = pad(local, cx, cy, gz, min(zs), PAD_HW, PAD_HD, PAD_Y)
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
    load_meshes()               # same: a missing kit mesh only drops to its fallback, it never stops the run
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
