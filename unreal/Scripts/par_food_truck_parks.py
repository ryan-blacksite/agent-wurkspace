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

What it builds (label prefix pftx_, folder City/Paradise/FoodTrucks; existing materials, engine
shapes and the project's real kit meshes only, no new assets, nothing hidden, nothing removed
except its own prefix):
- Up to four food truck parks: two in ring 2 (gardens, techpark, wellness, oldtown, sports tried
  in that order) and two in ring 3 (campus, market, music, lakeside, cinema, fashion tried in
  that order), one park per district at most, on the first block whose centre fits a clear
  42 x 30 m site (5 m inside the block line, 24 m on a full 90 m block; flat traced ground,
  clear of buildings, clear of the River Walk keep-out, never in bay water).
- Each park: a grass apron with a paved pad, a granite kerb ring and a paver border; three food
  trucks (cab, box body, wheels, lit service window with glass and counter, striped awning with
  bulbs, menu board, roof plant, lit invented name) facing a dining court; long shared tables
  with slatted benches and parasols; string lights between lamp posts over the court; a small
  stage (platform with steps, finned back wall, speaker stacks, light bar, mic stands, lit park
  name); lawn games (a bocce court and two cornhole boards); palm beds, flower planters, bins
  and bollard lights; a lit pylon sign with the park's invented name. Repeated parts are
  instanced (one ISM actor per part); lights cast no shadows. No people, no real brands.

Photoreal pass (SWARM.md job 517, Dec 13; original job 374 by Muse Spark). Edited in place, same
pftx_ prefix and City/Paradise/FoodTrucks folder; every park, truck, table, stage and game keeps
its spot unless listed below. What this pass changed:
- Bugs: two material paths pointed at storefront MIs that do not exist (brass, awning red; the
  black metal and bottle ones too), which would abort the first run; the pad/grass substrate
  started at the highest ground sample, so a park on a sloped block could float up to FLAT_TOL
  above the low corner (it now runs down to the lowest one); the four kerb runs overlapped at
  every corner (now butt); the cornhole board sloped the opposite way from its legs (pitch sign);
  the south-east festoon post stood inside the stage steps and the cornhole boards clipped the
  shared tables' benches (both moved, logged); the site test sampled only nine points and the
  pad (not the apron) for the River Walk keep-out (now the apron perimeter is sampled too).
  Found reading it line by line: the festoon bulb holders were built with two z heights in a
  centre/length call, so every bulb sat on a 4 m pole; the pylon's lit face was buried inside a
  solid frame plate; the windshield sat inside the cab volume and the wiper behind it; the
  table centrepiece stood inside the umbrella pole; the truck counter overlapped its window
  sill; the awning bulbs were inside the valance; the stage can yokes ran through the truss.
- Look: real project meshes instead of engine cubes where the kit has one: ParkX slat seat for
  every bench, the Lifex round planter for every planter bed, SM_ext_palm and SM_ext_shrub for
  the greenery, the LampX pole/foot/collar/cap/arm/housing/lens for the festoon posts and two
  path lamps, and Traffic-kit tyres and rims on the trucks. Everything else gets real thickness
  and layering: truck bodies with skirts, rub rails, seams, a domed roof edge, framed lit glass,
  a glazed service hatch with a sliding pane, awning arms and scalloped valance, louvred roof
  plant, underbody propane; tables with a stone slab on a steel frame, slatted benches,
  cone-canopy umbrellas, place settings and a candle lamp; a stage with a stone deck, nosing, stepped cheeks,
  a layered back wall, real speaker cones, a braced truss and yoked cans; a bocce court with
  groomed infill, end lines and a scoreboard; cornhole boards with a real opening, rim and legs;
  a pylon with steel posts, collars, a layered lit face and downlights. No browns on the
  furniture, no people, no real brands.

Method: one Clearance(own_prefix="pftx_") at the start; each park site is checked as a whole
(apron included, from the lowest ground sample to the tallest piece) before anything is built,
and claimed once built. Every reused mesh and material path below was verified under
unreal/Content/ on this branch before the old build was touched, so a missing asset aborts
before anything is destroyed.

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
SFI = "/Game/City/Storefronts/MI/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
TR = "/Game/City/Traffic/"
LM = "/Game/Bay/LampsDetail/"
MATS = {
    "grass": [PD + "MI_ParkX_Grass"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "field": [LX + "M_Lifex_PaverField", PD + "MI_ParkX_Pave"],
    "field_band": [LX + "M_Lifex_PaverBand", LX + "M_Lifex_PaverField"],
    "stone": [PLZ + "M_PLZ_Stone", RB + "M_RB_PathGranite"],
    "stone_dark": [PLZ + "M_PLZ_StoneDark", PLZ + "M_PLZ_Stone"],
    "stone_white": [PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "dark_metal": [PLZ + "M_PLZ_DarkMetal", SFI + "MI_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SFI + "MI_SF_BrassGold", LX + "M_Lifex_Bronze"],
    "glass": [SF + "M_SF_Glass", SF + "M_SF_GlassUpper"],
    "glass_lit": [SF + "M_SF_GlassUpper", SF + "M_SF_Glass"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm", SG + "M_SGN_GlowWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "glow_warm": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "glow_white": [SG + "M_SGN_GlowWhite", LX + "M_Lifex_BulbWarm"],
    "wire": [LX + "M_Lifex_Wire", LX + "M_Lifex_Black"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_sage": [LX + "M_Lifex_UmbSage"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "fabric_red": [SFI + "MI_SF_AwningRed", SF + "M_SF_AwningRed"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": [PD + "MI_ParkX_Leaf_lime"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_Shrub"],
    "bloom": [PD + "M_ParkX_Bloom"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "planter": [LX + "M_Lifex_PlanterStone", PLZ + "M_PLZ_Stone"],
    "bottle": [SFI + "MI_SF_Bottle", SF + "M_SF_Glass"],
    "ball_cream": [LX + "M_Lifex_UmbCream"],
    "ball_navy": [LX + "M_Lifex_UmbNavy"],
    "pole": ["/Game/Bay/M_Bay_LampPole", LX + "M_Lifex_Black"],
    "lamp_lens": [LM + "M_LampX_Lens", SG + "M_SGN_GlowWarm"],
    "lamp_gasket": [LM + "M_LampX_Gasket", LX + "M_Lifex_Black"],
    "bench_slat": [PD + "M_ParkX_BenchSlat", LX + "M_Lifex_BrushedSteel"],
    "tyre": [TR + "M_Traf_Tyre", LX + "M_Lifex_Black"],
    "rim": [TR + "M_Traf_Rim_std", LX + "M_Lifex_BrushedSteel"],
}
MESH_PATHS = {
    "slat_seat": PD + "SM_ParkX_SlatSeat",       # 180 cm long (local Y), 9 wide, 4 thick, centre pivot
    "round_planter": LX + "SM_Lifex_RoundPlanter",   # foot z 0, lip z 50, r 61
    "palm": "/Game/Exterior/Props/SM_ext_palm",  # pivot at its foot; height read from its bounds
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",    # ~1 m, pivot at the soil
    "lamp_base": LM + "SM_LampX_Base",           # 90 x 90 plate, 16 thick, pivot at its bottom
    "lamp_foot": LM + "SM_LampX_Foot",           # 34 tall, pivot at its bottom
    "lamp_pole": LM + "SM_LampX_Pole",           # 800 tall tapered, pivot at its bottom
    "lamp_collar": LM + "SM_LampX_Collar",       # 22 tall, pivot at its bottom
    "lamp_cap": LM + "SM_LampX_Cap",             # 6.8 tall, pivot at its bottom
    "lamp_arm": LM + "SM_LampX_Arm",             # runs local x 0..100, root at the origin
    "lamp_housing": LM + "SM_LampX_Housing",     # 150 x 46 x 14, centre pivot
    "lamp_gasket": LM + "SM_LampX_Gasket",
    "lamp_lens": LM + "SM_LampX_Lens",           # 128 x 34, centre pivot
    "tyre": TR + "SM_Traf_Tyre_std",             # 100 diameter, axis local Y
    "rim": TR + "SM_Traf_Rim_std",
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
APRON = 300.0                    # grass apron past the pad edge
FLAT_TOL = 200.0                 # max ground spread under a park (cm)
WATER_TOL = 5.0
MAX_PARKS = 4
MAX_LIGHTS = 30
PARK_TOP = 1100.0                # tallest piece above the pad (palms), for the site check and claim

LOG = []
COUNT = {}
SKIPPED = []
MOVED = []
_SEEN_MOVES = set()
SEQ = {"text": 0, "light": 0}
M = {}
MS = {}
PALM_H = [470.0]
_capped = [False]
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def moved(what, old, new, why):
    """Log a piece this pass moved (once), so the move is in the hand-in, not a silent change."""
    key = (what, old, new)
    if key in _SEEN_MOVES:
        return
    _SEEN_MOVES.add(key)
    msg = f"{what}: {old} -> {new} ({why})"
    MOVED.append(msg)
    log("moved " + msg)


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


def mesh_size(path):
    sm = unreal.load_asset(path) if path else None
    if sm is None:
        return None
    bb = sm.get_bounding_box()
    return bb.max.x - bb.min.x, bb.max.y - bb.min.y, bb.max.z - bb.min.z


def load_meshes():
    """The project's real kit meshes this pass reuses, when they exist on main. A missing one
    leaves its hand-built fallback in place (never a crash)."""
    for key, path in MESH_PATHS.items():
        if eal.does_asset_exist(path):
            MS[key] = path
    if "palm" in MS:
        sz = mesh_size(MS["palm"])
        if sz and sz[2] > 1.0:
            PALM_H[0] = sz[2]
    missing = sorted(k for k in MESH_PATHS if k not in MS)
    log(f"real meshes: {len(MS)}/{len(MESH_PATHS)} loaded" +
        (f" (fallbacks: {', '.join(missing)})" if missing else "") +
        (f"; palm {PALM_H[0]:.0f} cm tall at scale 1" if "palm" in MS else ""))


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        raise RuntimeError(f"mesh did not load: {mesh}")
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
    for m_ in comp.get_materials():          # Map Check: ISM use flagged on every base material
        if m_ is None or not hasattr(m_, "get_base_material"):
            continue
        base = m_.get_base_material()
        if base is None or base.get_path_name() in _flagged:
            continue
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


NO_SHADOW = ("glow", "bulb", "glass", "wire", "bloom", "flower", "ball_", "lens", "lit",
             "candle", "uplight")


def no_shadow(label, mk):
    t = f"{label} {mk or ''}".lower()
    return any(w in t for w in NO_SHADOW)


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A park builds into its own Batch, merged only
    when the whole park succeeds. mk None keeps a real kit mesh's own materials."""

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

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def cone(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        """A cone centred on z (base z - length/2, apex z + length/2)."""
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def mesh(self, label, mesh, mk, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        """One instance of a real kit mesh (its own pivot, scale factors about it)."""
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        if min(sx, sy, sz) < 0.01:
            return
        self._put(label, mesh, mk, xform(x, y, z, yaw, pitch, roll, sx, sy, sz))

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
        for (label, mesh, mk), ts in sorted(self.q.items(),
                                           key=lambda kv: (kv[0][0], kv[0][1], kv[0][2] or "")):
            ism_actor(f"{label}_{mk or 'own'}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      M[mk] if mk is not None else None, ts, not no_shadow(label, mk))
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

    def cone(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll, ry)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def mesh(self, label, mesh_key, mk, lx, ly, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        x, y = self.world(lx, ly)
        self.b.mesh(label, MS[mesh_key], mk, x, y, self.oz + z, self.yaw + yaw, pitch, roll, sx, sy, sz)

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
def canopy(f, label, lx, ly, ztop, r, mk, panels=8):
    """An umbrella canopy: a shallow fabric cone (apex at the pole top), a rim disc, brass
    ribs under it and scalloped drops round the edge. No overlapping panels, no seams."""
    hc = r * 0.34
    f.cone(label + "_canopy", mk, lx, ly, ztop - hc / 2.0, hc, r)
    f.cyl(label + "_rim", mk, lx, ly, ztop - hc - 0.8, ztop - hc + 0.2, r * 1.01)
    ln = math.hypot(r, hc)
    rib_pitch = 90.0 + math.degrees(math.atan2(hc, r))
    for k in range(panels):
        a = k * 360.0 / panels
        cx, cy = rel(lx, ly, a, r * 0.5, 0.0)
        f.rod(label + "_rib", "brass", cx, cy, ztop - hc / 2.0, ln, 0.7, yaw=a, pitch=rib_pitch)
        ex, ey = rel(lx, ly, a, r * 0.96, 0.0)
        f.ell(label + "_drop", mk, ex, ey, ztop - hc - 4.0, 4.0, 8.0, 5.0)
    f.cyl(label + "_hub", "brass", lx, ly, ztop - 5.0, ztop - 1.0, 4.2)
    f.cyl(label + "_finial", "brass", lx, ly, ztop + 0.5, ztop + 15.0, 2.6)


def parasol(f, lx, ly, z0, h=240.0, mk="fabric_cream"):
    """A market parasol: a stone base, a black pole, an octagonal fabric canopy, a brass finial."""
    f.cyl("par_base", "stone", lx, ly, z0 - 2.0, z0 + 7.0, 24.0)
    f.cyl("par_pole", "black", lx, ly, z0, z0 + h, 2.4)
    canopy(f, "par", lx, ly, z0 + h, 118.0, mk)
    bump("parasols")


def planter(f, rng, lx, ly, z0):
    """A round planter bed with soil, a clipped shrub and a ring of flowers. The real
    lathe-turned Lifex planter when it loads (foot z 0, lip z 50, r 61), else stone drums."""
    if "round_planter" in MS:
        s = 0.80
        f.mesh("pl_body", "round_planter", "planter", lx, ly, z0 + 25.0 * s, sx=s, sy=s, sz=s)
        top = z0 + 50.0 * s
    else:
        f.cyl("pl_plinth", "stone", lx, ly, z0 - 2.0, z0 + 8.0, 44.0)
        f.cyl("pl_body", "planter", lx, ly, z0 + 8.0, z0 + 62.0, 38.0)
        f.cyl("pl_lip", "planter", lx, ly, z0 + 62.0, z0 + 70.0, 42.0)
        top = z0 + 70.0
    f.cyl("pl_soil", "soil", lx, ly, top - 1.5, top + 0.8, 34.0)
    if "shrub" in MS:
        f.mesh("pl_shrub", "shrub", None, lx, ly, top + 0.8, sx=0.52)
    else:
        f.ell("pl_shrub", "shrub", lx, ly, top + 24.0, 34.0, 34.0, 28.0)
    for k in range(6):
        x, y = rel(lx, ly, k * 60.0, 27.0, 0.0)
        f.ell("pl_flower", rng.choice(("flower_white", "flower_red", "flower_gold", "bloom")), x, y,
              top + 4.0, 7.0, 7.0, 5.0)
    bump("planters")


def palm(f, rng, lx, ly, z0, h):
    """A palm: the real SM_ext_palm scaled to h above its foot when it loads, else a ringed
    trunk with a drooping frond crown. Never a block."""
    if "palm" in MS:
        s = h / max(PALM_H[0], 1.0)
        f.mesh("palm", "palm", None, lx, ly, z0, yaw=rng.uniform(0.0, 360.0), sx=s, sy=s, sz=s)
    else:
        f.cyl("palm_trunk", "planter", lx, ly, z0, z0 + h - 60.0, 12.0)
        for k in range(5):
            f.cyl("palm_ring", "stone_dark", lx, ly, z0 + 40.0 + k * (h - 120.0) / 5.0,
                  z0 + 50.0 + k * (h - 120.0) / 5.0, 14.0 - k)
        for k in range(9):
            a = k * 40.0 + rng.uniform(-8.0, 8.0)
            cx, cy = rel(lx, ly, a, 55.0, 0.0)
            f.boxc("palm_frond", "leaf", cx, cy, z0 + h - 30.0, 130.0, 22.0, 2.5, yaw=a, pitch=-18.0)
        f.ell("palm_crown", "leaf2", lx, ly, z0 + h, 28.0, 28.0, 20.0)
    bump("palms")


def palm_bed(f, rng, lx, ly, z0, h=650.0):
    """A palm in a big round planter with an uplight lens at its foot."""
    s = 1.15
    if "round_planter" in MS:
        f.mesh("pb_body", "round_planter", "planter", lx, ly, z0 + 25.0 * s, sx=s, sy=s, sz=s)
        top = z0 + 50.0 * s
    else:
        f.cyl("pb_body", "planter", lx, ly, z0, z0 + 58.0, 70.0)
        f.cyl("pb_lip", "stone", lx, ly, z0 + 58.0, z0 + 64.0, 74.0)
        top = z0 + 64.0
    f.cyl("pb_soil", "soil", lx, ly, top - 1.5, top + 1.0, 55.0)
    palm(f, rng, lx, ly, top + 1.0, h)
    f.cyl("pb_uplight", "black", lx + 30.0, ly, top + 1.0, top + 4.0, 7.0)
    f.cyl("pb_lens", "bulb_warm", lx + 30.0, ly, top + 4.0, top + 5.0, 5.0)
    bump("palm beds")


def bollard(f, lx, ly, z0):
    """A slim black path bollard with a brass band and a warm glowing head under a domed cap."""
    f.cyl("boll_base", "black", lx, ly, z0 - 2.0, z0 + 3.0, 10.0)
    f.cyl("boll_pole", "black", lx, ly, z0, z0 + 64.0, 5.0)
    f.cyl("boll_band", "brass", lx, ly, z0 + 60.0, z0 + 66.0, 6.2)
    f.cyl("boll_glass", "bulb_warm", lx, ly, z0 + 65.0, z0 + 82.0, 4.6)
    f.ell("boll_cap", "black", lx, ly, z0 + 84.0, 7.0, 7.0, 4.5)
    bump("bollards")


def waste_bin(f, lx, ly, z0):
    """A dark-metal litter bin with a steel band, a domed lid and a bag ring."""
    f.cyl("bin_body", "dark_metal", lx, ly, z0, z0 + 80.0, 26.0)
    f.cyl("bin_band", "steel", lx, ly, z0 + 72.0, z0 + 80.0, 27.0)
    f.cyl("bin_lid", "black", lx, ly, z0 + 80.0, z0 + 88.0, 29.0)
    f.ell("bin_dome", "black", lx, ly, z0 + 88.0, 29.0, 29.0, 7.0)
    f.box("bin_slot", "black", lx, ly + 26.0, z0 + 62.0, z0 + 72.0, 34.0, 4.0)
    f.cyl("bin_foot", "black", lx, ly, z0 - 1.0, z0 + 2.0, 22.0)
    bump("bins")


def festoon(b, x0, y0, z0, x1, y1, z1, sag=70.0, step=240.0):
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
        b.cyl("fest_holder", "black", p[0], p[1], p[2] - 0.25, 3.5, 1.2)
        b.ell("fest_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 7.0, 3.6, 3.6, 5.0)
    bump("festoon spans")


def lamp_post(f, lx, ly, z0, yaw=0.0, h=430.0, arm=True, light=False):
    """A real project lamp: LampX base, foot, tapered pole, collar and cap on a stone pad;
    optionally a 1 m arm with a housing, gasket and lens, and a warm point light."""
    pad_z = z0 + 4.0
    f.cyl("lamp_pad", "stone", lx, ly, z0 - 2.0, pad_z, 34.0)
    if "lamp_pole" in MS:
        f.mesh("lamp_base", "lamp_base", "pole", lx, ly, pad_z, yaw=yaw)
        f.mesh("lamp_foot", "lamp_foot", "pole", lx, ly, pad_z + 10.0, yaw=yaw)
        f.mesh("lamp_pole", "lamp_pole", "pole", lx, ly, pad_z + 12.0, yaw=yaw,
               sz=max(0.05, (h - pad_z - 12.0) / 800.0))
        f.mesh("lamp_collar", "lamp_collar", "pole", lx, ly, h - 16.0, yaw=yaw)
        f.mesh("lamp_cap", "lamp_cap", "pole", lx, ly, h + 1.0, yaw=yaw)
    else:
        f.cyl("lamp_base", "black", lx, ly, pad_z, pad_z + 14.0, 16.0)
        f.cyl("lamp_pole", "black", lx, ly, pad_z + 12.0, h, 5.0)
        f.cyl("lamp_collar", "brass", lx, ly, h - 10.0, h, 7.0)
        f.cyl("lamp_cap", "black", lx, ly, h, h + 7.0, 6.0)
    hx, hy = rel(lx, ly, yaw, 100.0, 0.0)
    if arm:
        if "lamp_arm" in MS:
            f.mesh("lamp_arm", "lamp_arm", "pole", lx, ly, h - 30.0, yaw=yaw, sx=1.04, pitch=21.0)
            f.mesh("lamp_housing", "lamp_housing", "pole", hx, hy, h + 8.0, yaw=yaw)
            f.mesh("lamp_gasket", "lamp_gasket", "lamp_gasket", hx, hy, h + 0.5, yaw=yaw)
            f.mesh("lamp_lens", "lamp_lens", "lamp_lens", hx, hy, h - 1.5, yaw=yaw)
        else:
            f.rod("lamp_arm", "black", lx, ly, h - 10.0, 100.0, 3.0, pitch=90.0)
            f.box("lamp_head", "dark_metal", hx, hy, h - 4.0, h + 8.0, 46.0, 20.0, yaw=yaw)
            f.box("lamp_lens", "glow_warm", hx, hy, h - 5.0, h - 4.0, 40.0, 16.0, yaw=yaw)
    if light:
        f.light("lamp_light", hx, hy, h - 20.0, 420.0, 720.0, (255, 210, 160))
    bump("lamp posts")


def ring(b, label, mk, x0, x1, y0, y1, z0, z1, t):
    """Four butting runs making a rectangular ring (no corner overlap)."""
    b.box(label + "_n", mk, (x0 + x1) / 2.0, y1 - t / 2.0, (z0 + z1) / 2.0, x1 - x0, t, z1 - z0)
    b.box(label + "_s", mk, (x0 + x1) / 2.0, y0 + t / 2.0, (z0 + z1) / 2.0, x1 - x0, t, z1 - z0)
    b.box(label + "_e", mk, x1 - t / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0, t, y1 - y0 - 2.0 * t, z1 - z0)
    b.box(label + "_w", mk, x0 + t / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0, t, y1 - y0 - 2.0 * t, z1 - z0)


def _run(b, label, mk, along, c0, c1, fixed, z0, z1, t, seg, gap):
    """One straight run split into stones of about seg with gap joints (no stretch)."""
    ln = c1 - c0
    if ln <= 0.0:
        return
    n = max(1, int((ln + gap) / (seg + gap)))
    sl = (ln - gap * (n - 1)) / n
    for i in range(n):
        a = c0 + i * (sl + gap) + sl / 2.0
        if along == "x":
            b.box(label, mk, a, fixed, (z0 + z1) / 2.0, sl, t, z1 - z0)
        else:
            b.box(label, mk, fixed, a, (z0 + z1) / 2.0, t, sl, z1 - z0)


def ring_seg(b, label, mk, x0, x1, y0, y1, z0, z1, t, seg=200.0, gap=1.2):
    """A rectangular ring laid as real stones (2 m by default) with joints, so the texture
    tiles per stone instead of stretching round the whole run. Corners butt."""
    _run(b, label + "_n", mk, "x", x0, x1, y1 - t / 2.0, z0, z1, t, seg, gap)
    _run(b, label + "_s", mk, "x", x0, x1, y0 + t / 2.0, z0, z1, t, seg, gap)
    _run(b, label + "_e", mk, "y", y0 + t, y1 - t, x1 - t / 2.0, z0, z1, t, seg, gap)
    _run(b, label + "_w", mk, "y", y0 + t, y1 - t, x0 + t / 2.0, z0, z1, t, seg, gap)


def long_table(f, lx, ly, z0, yaw=0.0, umbrella=True):
    """A long shared table: a stone slab on a steel frame, slatted benches both sides, an
    optional cone-canopy parasol, place settings, a candle lamp and a vase."""
    tf = f.sub(lx, ly, yaw, z0)
    W, D, H = 360.0, 110.0, 76.0
    tf.box("table_top", "stone_white", 0.0, 0.0, H, H + 6.0, W, D)
    tf.box("table_edge", "brass", 0.0, 0.0, H - 1.0, H, W + 2.0, D + 2.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            tf.box("table_leg", "black", sx * (W / 2.0 - 30.0), sy * (D / 2.0 - 18.0),
                   -1.0, H, 7.0, 7.0)
            tf.box("table_foot", "black", sx * (W / 2.0 - 30.0), sy * (D / 2.0 - 18.0),
                   -1.0, 2.0, 12.0, 12.0)
    tf.box("table_stretcher", "black", 0.0, 0.0, 22.0, 26.0, W - 64.0, 5.0)
    for sy in (-1.0, 1.0):                          # slatted benches, 46 cm top
        by = sy * (D / 2.0 + 34.0)
        for sx in (-1.0, 1.0):
            tf.box("tbn_leg", "black", sx * (W / 2.0 - 30.0), by, -1.0, 42.0, 5.0, 26.0)
            tf.box("tbn_foot", "black", sx * (W / 2.0 - 30.0), by, -1.0, 2.0, 10.0, 36.0)
        tf.box("tbn_rail", "steel", 0.0, by, 38.0, 42.0, W - 30.0, 4.0)
        if "slat_seat" in MS:
            for sx in (-1.0, 1.0):
                for off in (-10.0, 0.0, 10.0):       # three slats across the seat depth
                    tf.mesh("tbn_slat", "slat_seat", "bench_slat", sx * 90.0, by + off, 44.0, yaw=90.0)
        else:
            tf.box("tbn_slat", "steel", 0.0, by, 42.0, 46.0, W - 20.0, 34.0)
    for i in range(4):                              # place settings down the table
        px = -135.0 + i * 90.0
        for py in (-28.0, 28.0):
            tf.cyl("table_plate", "stone_white", px, py, H + 6.0, H + 7.5, 13.0)
            tf.cyl("table_cup", "glass", px + 18.0, py, H + 6.0, H + 15.0, 3.4)
            tf.box("table_napkin", "fabric_cream", px - 18.0, py, H + 6.0, H + 7.0, 14.0, 8.0)
            tf.box("table_fork", "steel", px - 6.0, py + 14.0, H + 6.0, H + 6.6, 1.0, 7.0)
    # centre line: candle and vase clear of the umbrella pole at (0, 0)
    tf.cyl("table_candle_base", "brass", -80.0, 0.0, H + 6.0, H + 10.0, 6.0)
    tf.cyl("table_candle_glass", "glass_lit", -80.0, 0.0, H + 10.0, H + 24.0, 4.5)
    tf.ell("table_candle_flame", "bulb_warm", -80.0, 0.0, H + 22.0, 2.0, 2.0, 3.5)
    tf.box("table_caddy", "steel", 0.0, 40.0, H + 6.0, H + 14.0, 22.0, 10.0)
    for k in range(3):
        tf.cyl("table_caddy_bottle", ("flower_white", "flower_red", "flower_gold")[k],
               -6.0 + k * 6.0, 40.0, H + 14.0, H + 20.0, 2.0)
    tf.cyl("table_vase", "glass", 80.0, 0.0, H + 6.0, H + 18.0, 4.0)
    for k in range(3):
        tf.ell("table_bloom", ("flower_white", "flower_red", "flower_gold")[k], 80.0 + (k - 1) * 4.0,
               0.0, H + 22.0, 3.5, 3.5, 5.0)
    if umbrella:
        tf.cyl("table_umb_pole", "black", 0.0, 0.0, H + 6.0, H + 232.0, 2.2)
        canopy(tf, "tumb", 0.0, 0.0, H + 232.0, 150.0, "fabric_cream")
    bump("shared tables")


# ------------------------------------------------------------------ the food truck
def food_truck(f, lx, ly, z0, name, accent, awning):
    """A food truck: cab, box body, wheels, a lit glass service hatch with a counter, a
    striped awning with bulbs and arms, a menu board, roof plant and a lit name sign. Its
    service side faces local -x (turn the frame yaw 90 so it faces the dining court)."""
    tf = f.sub(lx, ly, 0.0, z0)
    W = 230.0
    hx = W / 2.0
    for wy in (-190.0, 205.0):                      # wheels, axle along local x
        for sx in (-1.0, 1.0):
            wx = sx * (hx - 12.0)
            if "tyre" in MS and "rim" in MS:
                tf.mesh("trk_tyre", "tyre", "tyre", wx, wy, 34.0, yaw=90.0, sx=0.68, sy=0.24, sz=0.68)
                tf.mesh("trk_rim", "rim", "rim", wx, wy, 34.0, yaw=90.0, sx=0.68, sy=0.24, sz=0.68)
            else:
                tf.rod("trk_tyre", "black", wx, wy, 34.0, 24.0, 34.0, pitch=90.0)
                tf.rod("trk_hub", "steel", wx + sx * 14.0, wy, 34.0, 6.0, 15.0, pitch=90.0)
            for k in range(7):                     # wheel-arch trim, outside the body skin
                a = math.radians(18.0 + k * 24.0)
                tf.boxc("trk_arch", "dark_metal", sx * (hx + 3.0), wy + 41.0 * math.cos(a),
                        34.0 + 41.0 * math.sin(a), 8.0, 13.0, 7.0, roll=90.0 - math.degrees(a))
    for sx in (-1.0, 1.0):                          # chassis rails and axles
        tf.box("trk_rail", "dark_metal", sx * 72.0, -75.0, 34.0, 54.0, 12.0, 430.0)
    for wy in (-190.0, 205.0):
        tf.rod("trk_axle", "steel", 0.0, wy, 34.0, 206.0, 5.0, pitch=90.0)
    y0, y1 = -300.0, 150.0
    yc = (y0 + y1) / 2.0
    tf.box("trk_floor", "dark_metal", 0.0, yc, 54.0, 62.0, W - 8.0, y1 - y0)
    tf.box("trk_skirt", "dark_metal", 0.0, yc, 58.0, 88.0, W, y1 - y0)
    tf.box("trk_band", accent, 0.0, yc, 88.0, 116.0, W + 2.0, y1 - y0)
    tf.box("trk_rub", "steel", 0.0, yc, 112.0, 118.0, W + 4.0, y1 - y0)
    tf.box("trk_panel", "stone_white", 0.0, yc, 118.0, 278.0, W, y1 - y0)
    for sx in (-1.0, 1.0):                          # rounded rear body corners
        tf.cyl("trk_round", "stone_white", sx * (hx - 5.0), y0 + 5.0, 118.0, 278.0, 5.0)
    tf.box("trk_roof", "steel", 0.0, yc, 278.0, 288.0, W - 6.0, y1 - y0 - 6.0)
    for sx in (-1.0, 1.0):
        tf.rod("trk_roof_edge", "steel", sx * (hx - 3.0), yc, 282.0, y1 - y0 - 4.0, 5.0, roll=90.0)
    for sy in (-260.0, -160.0, -60.0, 40.0, 140.0):
        for sx in (-1.0, 1.0):
            tf.box("trk_seam", "dark_metal", sx * (hx + 0.6), sy, 118.0, 278.0, 1.2, 2.0)
    # rear door and lights (door in front of its frame, tails outside the door)
    tf.box("trk_rear_frame", "dark_metal", 0.0, y0 - 1.5, 92.0, 272.0, 170.0, 3.0)
    tf.box("trk_rear_door", "stone_white", 0.0, y0 - 3.5, 96.0, 268.0, 158.0, 3.0)
    tf.box("trk_rear_win", "glass", 0.0, y0 - 5.2, 190.0, 250.0, 90.0, 1.0)
    for sx in (-1.0, 1.0):
        tf.box("trk_rear_hinge", "steel", sx * 74.0, y0 - 5.4, 100.0, 112.0, 6.0, 2.0)
        tf.box("trk_rear_hinge", "steel", sx * 74.0, y0 - 5.4, 252.0, 264.0, 6.0, 2.0)
        tf.box("trk_tail", "glow_warm", sx * 92.0, y0 - 3.0, 104.0, 128.0, 18.0, 2.0)
    tf.box("trk_rear_handle", "brass", 12.0, y0 - 6.5, 160.0, 200.0, 3.0, 3.0)
    tf.box("trk_rear_bumper", "dark_metal", 0.0, y0 - 8.0, 46.0, 64.0, W - 8.0, 10.0)
    for sx in (-38.0, 38.0):                        # propane bottles in a cage, under the rear
        tf.rod("trk_propane", "steel", sx, -238.0, 44.0, 96.0, 13.0, roll=90.0)
        tf.ell("trk_propane_cap", "steel", sx, -286.0, 44.0, 13.0, 6.0, 13.0)
    tf.box("trk_propane_cage", "dark_metal", 0.0, -238.0, 30.0, 58.0, 104.0, 2.0)
    tf.box("trk_gen", "dark_metal", 0.0, 110.0, 34.0, 54.0, 70.0, 40.0)
    # cab, hood, glasshouse, mirrors
    cy0, cy1 = 150.0, 300.0
    tf.box("trk_cab", "stone_white", 0.0, (cy0 + cy1) / 2.0, 58.0, 196.0, W - 20.0, cy1 - cy0)
    tf.box("trk_cab_skirt", "dark_metal", 0.0, (cy0 + cy1) / 2.0, 58.0, 84.0, W - 16.0, cy1 - cy0)
    tf.box("trk_cab_roof", "steel", 0.0, (cy0 + cy1) / 2.0, 196.0, 206.0, W - 26.0, cy1 - cy0 - 8.0)
    for sx in (-1.0, 1.0):
        tf.cyl("trk_cab_round", "stone_white", sx * (hx - 15.0), cy1 - 5.0, 58.0, 196.0, 5.0)
    tf.box("trk_hood", "stone_white", 0.0, 309.0, 58.0, 94.0, W - 20.0, 18.0)
    tf.box("trk_ws_frame", "black", 0.0, 300.0, 112.0, 192.0, W - 32.0, 2.0, roll=12.0)
    tf.box("trk_windshield", "glass", 0.0, 301.5, 116.0, 188.0, W - 40.0, 1.0, roll=12.0)
    tf.box("trk_ws_wip", "black", -30.0, 303.0, 126.0, 130.0, 60.0, 1.2)
    for sx in (-1.0, 1.0):
        tf.box("trk_cab_win_frame", "black", sx * (hx - 9.4), 225.0, 116.0, 184.0, 1.2, 92.0)
        tf.box("trk_cab_win", "glass", sx * (hx - 8.4), 225.0, 120.0, 180.0, 0.6, 82.0)
        tf.box("trk_cab_handle", "brass", sx * (hx - 8.0), 176.0, 136.0, 142.0, 1.0, 10.0)
        tf.rod("trk_mirror_arm", "black", sx * 114.0, 282.0, 172.0, 18.0, 1.5, pitch=90.0)
        tf.box("trk_mirror", "black", sx * 126.0, 282.0, 160.0, 184.0, 4.0, 14.0)
        tf.box("trk_mirror_glass", "glass", sx * 128.3, 282.0, 163.0, 181.0, 0.6, 10.0)
    for k in range(3):                             # cab roof markers
        tf.ell("trk_marker", "bulb_amber", (k - 1) * 40.0, 292.0, 207.5, 4.0, 3.0, 2.5)
    # front face: grille, headlights, bumper, plate (each layer butts the one behind)
    tf.box("trk_grille", "black", 0.0, 319.5, 70.0, 96.0, 80.0, 3.0)
    for k in range(3):
        tf.box("trk_grille_slat", "steel", 0.0, 321.7, 74.0 + k * 7.0, 78.0 + k * 7.0, 74.0, 1.4)
    for sx in (-1.0, 1.0):
        tf.box("trk_head_frame", "black", sx * 72.0, 322.0, 68.0, 94.0, 28.0, 2.0)
        tf.box("trk_headlight", "glow_white", sx * 72.0, 324.0, 73.0, 89.0, 22.0, 1.0)
    tf.box("trk_bumper", "dark_metal", 0.0, 325.0, 46.0, 62.0, W - 4.0, 8.0)
    tf.box("trk_bumper_lip", "steel", 0.0, 329.5, 60.0, 66.0, W - 8.0, 3.0)
    tf.box("trk_plate_frame", "black", 0.0, 330.0, 66.0, 82.0, 44.0, 1.2)
    tf.box("trk_plate", "stone_white", 0.0, 331.0, 68.0, 80.0, 38.0, 0.8)
    # the service hatch: warm interior, real glass, a sliding pane, frame, counter, bottles
    sy0, sy1 = -250.0, -30.0
    sc = (sy0 + sy1) / 2.0
    tf.box("trk_win_glow", "glow_warm", -hx - 1.0, sc, 150.0, 234.0, 1.2, sy1 - sy0)
    tf.box("trk_win_shelf", "steel", -hx - 2.0, sc, 176.0, 180.0, 1.0, sy1 - sy0 - 10.0)
    tf.box("trk_win_glass", "glass", -hx - 2.6, sc, 150.0, 234.0, 0.6, sy1 - sy0)
    tf.box("trk_win_head", "black", -hx - 3.2, sc, 234.0, 242.0, 4.5, sy1 - sy0 + 18.0)
    tf.box("trk_win_sill", "black", -hx - 3.2, sc, 142.0, 150.0, 4.5, sy1 - sy0 + 18.0)
    for sy in (sy0 - 5.0, sy1 + 5.0):
        tf.box("trk_win_jamb", "black", -hx - 3.2, sy, 150.0, 234.0, 4.5, 10.0)
    for sy in (-180.0, -106.0):
        tf.box("trk_win_mull", "black", -hx - 4.45, sy, 150.0, 234.0, 1.1, 4.0)
    tf.box("trk_win_slide_frame", "black", -hx - 4.6, -72.0, 152.0, 232.0, 1.0, 106.0)
    tf.box("trk_win_slide", "glass", -hx - 5.3, -72.0, 156.0, 228.0, 0.5, 98.0)
    tf.box("trk_win_handle", "brass", -hx - 6.0, -22.0, 180.0, 186.0, 1.0, 8.0)
    tf.box("trk_counter", "steel", -hx - 16.0, sc, 136.0, 142.0, 30.0, sy1 - sy0 + 24.0)
    tf.rod("trk_counter_edge", "steel", -hx - 31.0, sc, 139.0, sy1 - sy0 + 24.0, 3.5, roll=90.0)
    tf.rod("trk_foot_rail", "brass", -hx - 24.0, sc, 18.0, sy1 - sy0, 1.5, roll=90.0)
    for i in range(6):                             # bottles on the counter, lit from behind
        sy = sy0 + 22.0 + i * 33.0
        tf.cyl("trk_bottle", "bottle", -hx - 22.0, sy, 142.0, 166.0, 4.5)
        tf.cyl("trk_bottle_cap", "brass", -hx - 22.0, sy, 166.0, 169.0, 2.0)
    # awning: alternating stripes, scalloped valance, support arms, lamps under it
    n = 8
    for i in range(n):
        sy = sy0 + (i + 0.5) * (sy1 - sy0) / n
        mk = awning if i % 2 == 0 else "fabric_cream"
        tf.boxc("trk_awning", mk, -hx - 56.0, sy, 244.0, 116.0, (sy1 - sy0) / n, 1.6, pitch=8.0)
        tf.ell("trk_val_drop", awning, -hx - 113.0, sy, 229.0, 5.0, (sy1 - sy0) / n / 2.0, 7.0)
    tf.box("trk_valance", awning, -hx - 112.5, sc, 232.0, 240.0, 1.6, sy1 - sy0)
    for i in range(5):
        sy = sy0 + 24.0 + i * (sy1 - sy0 - 48.0) / 4.0
        tf.cyl("trk_bulb_socket", "black", -hx - 10.0, sy, 236.0, 240.0, 1.8)
        tf.ell("trk_bulb", "bulb_warm", -hx - 10.0, sy, 232.0, 3.0, 3.0, 4.0)
    for sy in (sy0 + 10.0, sy1 - 10.0):
        tf.rod("trk_awn_arm", "black", -hx - 56.0, sy, 234.0, 120.0, 1.2, pitch=90.0)
    # menu board: butts the body face, lines butt the board
    tf.box("trk_menu", "black", -hx - 2.5, 60.0, 150.0, 228.0, 4.0, 76.0)
    tf.box("trk_menu_frame", "brass", -hx - 4.7, 60.0, 146.0, 232.0, 0.8, 84.0)
    for i in range(5):
        tf.box("trk_menu_line", "glow_white", -hx - 5.2, 60.0, 214.0 - i * 14.0, 216.0 - i * 14.0,
               0.6, 54.0 - (i % 2) * 14.0)
    # roof plant
    tf.box("trk_vent", "steel", 40.0, 40.0, 288.0, 310.0, 40.0, 40.0)
    tf.box("trk_vent_louvre", "dark_metal", 40.0, 40.0, 292.0, 306.0, 44.0, 1.0)
    tf.cyl("trk_stack", "steel", 90.0, 120.0, 288.0, 340.0, 4.0)
    tf.cyl("trk_stack_cap", "black", 90.0, 120.0, 340.0, 348.0, 6.0)
    tf.box("trk_ac", "steel", 20.0, 100.0, 288.0, 318.0, 70.0, 54.0)
    for k in range(5):
        tf.box("trk_ac_fin", "dark_metal", 20.0, 100.0, 292.0 + k * 5.0, 294.0 + k * 5.0, 64.0, 1.0)
    # lit name sign: dark board, glow underline, warm-white text
    tf.box("trk_sign_frame", "black", -40.0, -160.0, 288.0, 332.0, 6.0, 210.0)
    tf.box("trk_sign_face", "dark_metal", -43.5, -160.0, 294.0, 326.0, 1.0, 196.0)
    tf.box("trk_sign_glow", "glow_warm", -44.3, -160.0, 296.0, 300.0, 0.6, 180.0)
    tf.text("trk_name", name, -47.0, -160.0, 312.0, 13.0, (255, 236, 200), yaw=180.0)
    # stools, A-frame menu, warm light
    for sy in (-190.0, -110.0):
        tf.cyl("trk_stool_seat", "steel", -hx - 62.0, sy, 88.0, 92.0, 15.0)
        tf.cyl("trk_stool_stem", "black", -hx - 62.0, sy, -2.0, 88.0, 3.0)
        tf.cyl("trk_stool_foot", "black", -hx - 62.0, sy, -2.0, 1.0, 12.0)
    af = tf.sub(-hx - 175.0, 95.0)
    for sx in (-1.0, 1.0):
        af.boxc("trk_aframe", "black", sx * 7.0, 0.0, 45.0, 3.0, 56.0, 90.0, pitch=sx * 10.0)
    af.box("trk_aframe_face", "black", -9.0, 0.0, 14.0, 76.0, 0.8, 44.0)
    for i in range(4):
        af.box("trk_aframe_line", "glow_white", -9.5, 0.0, 66.0 - i * 12.0, 67.0 - i * 12.0, 0.5, 32.0)
    tf.light("trk_light", -hx - 90.0, -140.0, 250.0, 220.0, 650.0, (255, 200, 140))
    bump("food trucks")


# ------------------------------------------------------------------ stage, games, sign
def stage(f, lx, ly, z0, park_name):
    """A small stage: a stone platform with stepped cheeks, a finned back wall with the
    park's lit name, speaker stacks with real cones, a braced truss with yoked cans, two
    mic stands and two floor monitors."""
    sf = f.sub(lx, ly, 0.0, z0)
    W, D, H = 700.0, 500.0, 60.0
    sf.box("stg_sub", "dark_metal", 0.0, 0.0, -2.0, H, W, D)
    sf.box("stg_deck", "stone", 0.0, 0.0, H, H + 4.0, W - 6.0, D - 6.0)
    sf.box("stg_nose", "brass", 0.0, D / 2.0 - 1.0, H + 4.0, H + 4.6, W - 10.0, 4.0)
    sf.box("stg_skirt", "dark_metal", 0.0, D / 2.0 - 2.0, 0.0, H, W, 4.0)
    for i in range(3):                             # steps, the nearest at deck level
        top = H + 4.0 - i * (H + 4.0) / 3.0
        sy = D / 2.0 + 2.0 + 32.0 * i + 16.0
        sf.box("stg_step", "stone", 0.0, sy, -2.0, top, 220.0, 32.0)
        sf.box("stg_step_nose", "brass", 0.0, sy + 14.0, top, top + 0.6, 216.0, 3.0)
        for sx in (-1.0, 1.0):
            sf.box("stg_cheek", "concrete", sx * 118.0, sy, -2.0, top + 2.0, 14.0, 32.0)
    # back wall: fins proud, pale panels recessed between, a lit name band on the fins
    for i in range(7):
        fx = -W / 2.0 + 30.0 + i * ((W - 60.0) / 6.0)
        sf.box("stg_fin", "dark_metal", fx, -D / 2.0 + 8.0, H + 4.0, H + 380.0, 14.0, 22.0)
    sf.box("stg_wall", "concrete", 0.0, -D / 2.0 - 2.0, H + 4.0, H + 360.0, W - 40.0, 10.0)
    for i in range(6):
        fx = -W / 2.0 + 30.0 + (i + 0.5) * ((W - 60.0) / 6.0)
        sf.box("stg_panel", "stone_white", fx, -D / 2.0 + 4.0, H + 10.0, H + 350.0,
               ((W - 60.0) / 6.0) - 18.0, 1.5)
    sf.box("stg_band", "black", 0.0, -D / 2.0 + 24.0, H + 296.0, H + 352.0, W - 80.0, 10.0)
    sf.box("stg_band_face", "dark_metal", 0.0, -D / 2.0 + 29.5, H + 302.0, H + 346.0, W - 120.0, 1.0)
    sf.box("stg_band_glow", "glow_warm", 0.0, -D / 2.0 + 30.2, H + 346.0, H + 347.0, W - 130.0, 0.6)
    sf.text("stg_name", park_name, 0.0, -D / 2.0 + 31.0, H + 324.0, 20.0, (255, 236, 200), yaw=90.0)
    # speaker stacks
    for sx in (-1.0, 1.0):
        bx = sx * (W / 2.0 + 70.0)
        sf.box("stg_spk", "black", bx, -D / 2.0 + 120.0, 0.0, 220.0, 80.0, 80.0)
        sf.box("stg_spk_face", "dark_metal", bx, -D / 2.0 + 161.0, 10.0, 210.0, 76.0, 2.0)
        for k, zc in enumerate((55.0, 120.0, 185.0)):
            sf.rod("stg_spk_cone", "black", bx, -D / 2.0 + 162.5, zc, 3.0, 24.0 - k * 5.0, roll=90.0)
            sf.rod("stg_spk_dust", "steel", bx, -D / 2.0 + 164.0, zc, 1.0, 7.0, roll=90.0)
        sf.box("stg_spk_handle", "steel", bx, -D / 2.0 + 162.0, 214.0, 218.0, 22.0, 2.0)
    # truss over the deck
    for sx in (-1.0, 1.0):
        sf.cyl("stg_post", "black", sx * (W / 2.0 - 40.0), -D / 2.0 + 40.0, H + 4.0, H + 420.0, 5.0)
    for zc in (H + 400.0, H + 430.0):
        sf.rod("stg_chord", "dark_metal", 0.0, -D / 2.0 + 40.0, zc, W - 80.0, 3.0, pitch=90.0)
    for i in range(6):
        sf.rod("stg_brace", "dark_metal", -W / 2.0 + 100.0 + i * 100.0, -D / 2.0 + 40.0,
               H + 415.0, 110.0, 1.5, pitch=(40.0 if i % 2 else -40.0))
    for i, mk in enumerate(("bulb_warm", "bulb_amber", "bulb_warm")):
        cx = -200.0 + i * 200.0
        for sx in (-1.0, 1.0):
            sf.box("stg_can_yoke", "black", cx + sx * 12.5, -D / 2.0 + 60.0, H + 360.0, H + 392.0, 1.5, 3.0)
        sf.box("stg_can_yoke", "black", cx, -D / 2.0 + 60.0, H + 392.0, H + 396.0, 26.0, 3.0)
        sf.cyl("stg_can", "black", cx, -D / 2.0 + 60.0, H + 320.0, H + 360.0, 11.0)
        sf.cyl("stg_can_glow", mk, cx, -D / 2.0 + 60.0, H + 315.0, H + 321.0, 9.0)
    sf.light("stg_light", 0.0, 60.0, H + 380.0, 260.0, 900.0, (255, 214, 170))
    for sx in (-1.0, 1.0):                         # mic stands
        sf.cyl("stg_mic_base", "black", sx * 120.0, 60.0, H + 4.0, H + 7.0, 16.0)
        sf.cyl("stg_mic_pole", "black", sx * 120.0, 60.0, H + 7.0, H + 150.0, 2.0)
        sf.rod("stg_mic_boom", "black", sx * 120.0, 60.0, H + 150.0, 60.0, 1.6, pitch=70.0)
        sf.ell("stg_mic", "dark_metal", sx * 120.0 + 28.0, 60.0, H + 161.0, 5.0, 5.0, 8.0)
    for sx in (-1.0, 1.0):                         # floor monitors on the deck
        sf.box("stg_monitor", "black", sx * 180.0, D / 2.0 - 60.0, H + 4.0, H + 30.0, 70.0, 44.0)
        sf.box("stg_monitor_grille", "dark_metal", sx * 180.0, D / 2.0 - 82.5, H + 10.0, H + 26.0, 62.0, 1.5)
    bump("stages")


def bocce(f, lx, ly, z0, yaw=0.0):
    """A bocce court: a kerb border with butting runs, groomed infill, end lines, eight
    balls in two colours, a jack and a small scoreboard."""
    bf = f.sub(lx, ly, yaw, z0)
    W, D = 1200.0, 300.0
    bf.box("boc_base", "concrete", 0.0, 0.0, -10.0, 0.0, W + 70.0, D + 70.0)
    bf.box("boc_infill", "field", 0.0, 0.0, 0.0, 4.0, W, D)
    bf.box("boc_kerb_n", "kerb", 0.0, D / 2.0 + 15.0, -10.0, 20.0, W + 60.0, 30.0)
    bf.box("boc_kerb_s", "kerb", 0.0, -D / 2.0 - 15.0, -10.0, 20.0, W + 60.0, 30.0)
    bf.box("boc_kerb_e", "kerb", W / 2.0 + 15.0, 0.0, -10.0, 20.0, 30.0, D)
    bf.box("boc_kerb_w", "kerb", -W / 2.0 - 15.0, 0.0, -10.0, 20.0, 30.0, D)
    for ex in (-W / 2.0 + 80.0, W / 2.0 - 80.0):
        bf.box("boc_line", "stone_white", ex, 0.0, 4.0, 4.6, 2.0, D - 20.0)
    bf.box("boc_centre", "stone_white", 0.0, 0.0, 4.0, 4.6, 2.0, D - 20.0)
    for i, (mk, bx, by) in enumerate((("ball_cream", -330.0, -45.0), ("ball_cream", -280.0, 15.0),
                                      ("ball_cream", -230.0, -55.0), ("ball_cream", -180.0, 30.0),
                                      ("ball_navy", 210.0, -40.0), ("ball_navy", 260.0, 20.0),
                                      ("ball_navy", 310.0, -55.0), ("ball_navy", 350.0, 35.0))):
        bf.ell("boc_ball", mk, bx, by, 9.0, 5.0, 5.0, 5.0)
        bf.ell("boc_ball_hi", "stone_white", bx - 1.6, by + 1.6, 11.4, 1.3, 1.3, 1.3)
    bf.ell("boc_jack", "flower_red", 20.0, 10.0, 6.5, 2.5, 2.5, 2.5)
    # scoreboard on a post at the east end
    bf.box("boc_sb_post", "black", W / 2.0 + 55.0, 0.0, -2.0, 150.0, 6.0, 6.0)
    bf.box("boc_sb_board", "black", W / 2.0 + 55.0, 0.0, 150.0, 200.0, 4.0, 70.0)
    for k in range(3):
        bf.box("boc_sb_line", "glow_white", W / 2.0 + 57.6, 0.0, 188.0 - k * 14.0, 189.0 - k * 14.0, 0.6, 52.0)
    bump("bocce courts")


def cornhole(f, lx, ly, z0, yaw=0.0):
    """A cornhole board: a sloped pale top around a real 20 cm opening, a rim, side skirts,
    legs, and four toss bags. The board rises toward its high legs at local -x."""
    cf = f.sub(lx, ly, yaw, z0)
    L, W, T = 130.0, 70.0, 4.0
    ang = math.atan2(34.0 - 12.0, 130.0)
    zc0 = 25.0                                     # top plane at local x 0
    hx, hh = -28.0, 20.0

    def ztop(x):
        return zc0 - math.tan(ang) * x

    def piece(label, x0, x1, y0, y1):
        xc, yc = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        cf.boxc(label, "stone_white", xc, yc, ztop(xc) - T / 2.0, x1 - x0, y1 - y0, T,
                pitch=-math.degrees(ang))

    piece("cor_top_w", -L / 2.0, hx - hh / 2.0, -W / 2.0, W / 2.0)
    piece("cor_top_e", hx + hh / 2.0, L / 2.0, -W / 2.0, W / 2.0)
    piece("cor_top_n", hx - hh / 2.0, hx + hh / 2.0, hh / 2.0, W / 2.0)
    piece("cor_top_s", hx - hh / 2.0, hx + hh / 2.0, -W / 2.0, -hh / 2.0)
    cf.boxc("cor_hole", "black", hx, 0.0, ztop(hx) - T - 1.5, hh + 4.0, hh + 4.0, 2.0,
            pitch=-math.degrees(ang))
    for sy in (-1.0, 1.0):                          # rim strips round the opening
        cf.boxc("cor_rim", "brass", hx, sy * (hh / 2.0 + 0.8), ztop(hx) + 0.5, hh + 3.4, 1.6, 1.0,
                pitch=-math.degrees(ang))
    for sx in (-1.0, 1.0):
        cf.boxc("cor_rim", "brass", hx + sx * (hh / 2.0 + 0.8), 0.0, ztop(hx + sx * (hh / 2.0 + 0.8)) + 0.5,
                hh + 3.4, 1.6, 1.0, pitch=-math.degrees(ang))
    for sy in (-1.0, 1.0):                          # side skirts
        cf.box("cor_side", "stone_white", 0.0, sy * (W / 2.0 - 1.5), 8.0, 26.0, L, 3.0)
    cf.box("cor_leg_hi", "black", -52.0, 0.0, 6.0, ztop(-52.0) - T, 5.0, 60.0)
    cf.box("cor_leg_lo", "black", 52.0, 0.0, 6.0, ztop(52.0) - T, 5.0, 60.0)
    cf.box("cor_brace", "black", 0.0, 0.0, 9.0, 12.0, L - 24.0, 4.0)
    for i, mk in enumerate(("fabric_navy", "fabric_red", "fabric_navy", "fabric_red")):
        cf.box("cor_bag", mk, 78.0 + (i % 2) * 26.0, -22.0 + (i // 2) * 44.0, 0.0, 5.0, 16.0, 16.0,
               yaw=15.0 * (i - 1.5))
    bump("cornhole boards")


def pylon(f, lx, ly, z0, park_name):
    """A lit pylon sign at the park's street corner: steel posts on plinths, brass collars,
    a border frame, a recessed backlit face with the park's name, a finial and two downlights."""
    sf = f.sub(lx, ly, 0.0, z0)
    for sy in (-110.0, 110.0):
        sf.box("py_plinth", "dark_metal", 0.0, sy, -2.0, 8.0, 26.0, 26.0)
        sf.cyl("py_post", "steel", 0.0, sy, 8.0, 190.0, 5.0)
        sf.cyl("py_post_collar", "brass", 0.0, sy, 180.0, 190.0, 6.5)
    # the frame is a border, not a solid plate: the face sits recessed inside it
    for sy in (-1.0, 1.0):
        sf.box("py_frame", "black", 0.0, sy * 126.0, 190.0, 268.0, 10.0, 10.0)
    sf.box("py_frame", "black", 0.0, 0.0, 190.0, 198.0, 10.0, 242.0)
    sf.box("py_frame", "black", 0.0, 0.0, 260.0, 268.0, 10.0, 242.0)
    sf.box("py_board", "dark_metal", 0.0, 0.0, 196.0, 262.0, 4.0, 240.0)
    sf.box("py_face", "glow_warm", 3.0, 0.0, 200.0, 258.0, 1.0, 230.0)
    sf.box("py_face_band", "brass", 3.8, 0.0, 198.0, 200.0, 0.6, 232.0)
    sf.text("py_name", park_name, 4.6, 0.0, 229.0, 14.0, (22, 20, 18), yaw=0.0)
    sf.cyl("py_finial", "brass", 0.0, 0.0, 268.0, 282.0, 4.0)
    sf.ell("py_orb", "bulb_warm", 0.0, 0.0, 286.0, 5.0, 5.0, 5.0)
    for sy in (-70.0, 70.0):
        sf.rod("py_dl_arm", "black", 14.0, sy, 272.0, 28.0, 1.2, pitch=90.0)
        sf.cyl("py_dl_lens", "glow_warm", 28.0, sy, 266.0, 272.0, 4.5)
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
    # the dining court
    long_table(f, -650.0, -150.0, 0.0, yaw=0.0, umbrella=True)
    long_table(f, 650.0, -150.0, 0.0, yaw=0.0, umbrella=(rng.random() < 0.5))
    parasol(f, 0.0, -150.0, 0.0, mk="fabric_sage")
    # festoon posts: the south-east one moved off the stage steps
    moved("south-east festoon post", "(1500, -650)", "(1500, -300)", "it stood inside the stage steps")
    posts = []
    for px, py in ((-1500.0, -650.0), (1500.0, -300.0), (-1500.0, 350.0), (1500.0, 350.0)):
        lamp_post(f, px, py, 0.0, yaw=0.0, h=430.0, arm=False, light=False)
        posts.append((cx + px, cy + py, pz + 420.0))
    bump("festoon posts", 4)
    for a, c in ((posts[0], posts[1]), (posts[2], posts[3]), (posts[0], posts[2]), (posts[1], posts[3])):
        festoon(b, a[0], a[1], a[2], c[0], c[1], c[2])
    # stage east, lawn games west
    stage(f, 1400.0, -950.0, 0.0, park_name)
    bocce(f, -1350.0, -950.0, 0.0)
    # cornhole boards moved clear of the shared tables' benches (they clipped them)
    moved("cornhole boards", "(-1900, -150) and (-800, -150)", "(-1650, 420) and (1650, 420)",
          "they clipped the shared tables' benches")
    cornhole(f, -1650.0, 420.0, 0.0, yaw=90.0)
    cornhole(f, 1650.0, 420.0, 0.0, yaw=90.0)
    # palm beds in the corners (the south-east one off the pylon sign)
    moved("south-east palm bed", "(1950, -1350)", "(1950, -450)", "it stood in front of the pylon sign")
    for px, py in ((-1950.0, 1250.0), (1950.0, 1250.0), (-1950.0, -1350.0), (1950.0, -450.0)):
        palm_bed(f, rng, px, py, 0.0)
    for px, py in ((-400.0, 360.0), (400.0, 360.0)):
        planter(f, rng, px, py, 0.0)
    waste_bin(f, -1050.0, -150.0, 0.0)
    waste_bin(f, 1050.0, -150.0, 0.0)
    for px in (-900.0, -300.0, 300.0, 900.0):
        bollard(f, px, -1350.0, 0.0)
    # two real path lamps, arms into the park
    lamp_post(f, -1700.0, -1200.0, 0.0, yaw=0.0, h=430.0, arm=True, light=True)
    lamp_post(f, 1800.0, 0.0, 0.0, yaw=180.0, h=430.0, arm=True, light=True)
    # the pylon sign at the south-east corner, facing the street
    pylon(f, 1850.0, -1350.0, 0.0, park_name)
    b.light("park_light", cx, cy - 150.0, pz + 300.0, 220.0, 1400.0, (255, 205, 150))


def pad(b, cx, cy, gz, floor_z, hw, hd):
    """The park's ground: a grass apron with a paved pad, a paver border and a granite kerb
    ring. The substrate runs down to the lowest ground sample, so a park on a slope never
    floats. Returns the pad's walking surface z."""
    x0, x1, y0, y1 = cx - hw, cx + hw, cy - hd, cy + hd
    gx, gd = hw + APRON, hd + APRON
    base = floor_z - 60.0
    # grass apron: a stone edge ring, then the grass ring butting the pad (no coplanar top)
    ring_seg(b, "apron_edge", "stone_dark", cx - gx, cx + gx, cy - gd, cy + gd, gz - 2.0, gz + 12.0, 20.0)
    b.box("grass_base", "concrete", cx, cy, base, gz + 6.0, 2.0 * gx - 40.0, 2.0 * gd - 40.0)
    ring(b, "grass_top", "grass", cx - gx + 20.0, cx + gx - 20.0, cy - gd + 20.0, cy + gd - 20.0,
         gz + 6.0, gz + 12.0, APRON - 20.0)
    # the pad: substrate, paver field, border band, kerb ring
    b.box("pad_body", "concrete", cx, cy, base, gz + 12.0, 2.0 * hw, 2.0 * hd)
    ring_seg(b, "pad_band", "field_band", x0 + 30.0, x1 - 30.0, y0 + 30.0, y1 - 30.0, gz + 12.0, gz + 16.0, 50.0)
    # the field is laid as 2 m slabs with 1.2 cm joints (the concrete under them is the joint line),
    # so the paver texture tiles instead of stretching across the whole pad
    fx0, fx1, fy0, fy1 = x0 + 80.0, x1 - 80.0, y0 + 80.0, y1 - 80.0
    nx = max(1, int((fx1 - fx0 + 1.2) / 201.2))
    ny = max(1, int((fy1 - fy0 + 1.2) / 201.2))
    sx, sy = (fx1 - fx0 - 1.2 * (nx - 1)) / nx, (fy1 - fy0 - 1.2 * (ny - 1)) / ny
    for ix in range(nx):
        for iy in range(ny):
            b.box("pad_slab", "field", fx0 + sx / 2.0 + ix * (sx + 1.2),
                  fy0 + sy / 2.0 + iy * (sy + 1.2), gz + 12.0, gz + 16.0, sx, sy)
    ring_seg(b, "pad_kerb", "kerb", x0, x1, y0, y1, gz + 12.0, gz + 22.0, 30.0)
    # bench-height seat wall at two corners, for the look and for sitting
    for sx in (-1.0, 1.0):
        b.box("seat_wall", "stone_white", cx + sx * (hw - 180.0), cy + hd - 60.0, gz + 16.0, gz + 60.0, 300.0, 60.0)
        b.box("seat_wall_cap", "brass", cx + sx * (hw - 180.0), cy + hd - 60.0, gz + 60.0, gz + 62.0, 306.0, 66.0)
    return gz + 16.0


def _perimeter(cx, cy, hw, hd, step=500.0):
    """Points every step along a rectangle's perimeter, corners included."""
    pts = []
    nx = max(1, int(math.ceil(2.0 * hw / step)))
    ny = max(1, int(math.ceil(2.0 * hd / step)))
    for i in range(nx + 1):
        x = cx - hw + 2.0 * hw * i / nx
        pts.append((x, cy - hd))
        pts.append((x, cy + hd))
    for j in range(1, ny):
        y = cy - hd + 2.0 * hd * j / ny
        pts.append((cx - hw, y))
        pts.append((cx + hw, y))
    return pts


def try_block(b, clear, block, district, park_name, names, rng):
    """Try the block's centre as a park site. Returns the park centre or None."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    if (cx - hw < x0 + 500.0 or cx + hw > x1 - 500.0
            or cy - hd < y0 + 500.0 or cy + hd > y1 - 500.0):
        return None
    gx, gd = hw + APRON, hd + APRON
    for qx, qy in _perimeter(cx, cy, gx, gd):
        if keepout(qx, qy):
            log(f"skip {block} ({district}): inside the River Walk keep-out")
            return None
    pts = _perimeter(cx, cy, gx, gd, step=1000.0) + [(cx, cy)]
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
    foot = min(zs) - 60.0
    if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + PARK_TOP,
                          what=f"park {block} ({district})"):
        return None
    local = Batch()
    snap = dict(COUNT)
    snap_seq = dict(SEQ)
    try:
        pz = pad(local, cx, cy, gz, min(zs), hw, hd)
        build_park(local, cx, cy, pz, park_name, names, rng)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        SEQ.update(snap_seq)
        log(f"park FAILED on {block} ({district}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + PARK_TOP)
    b.merge(local)
    log(f"built {park_name} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, pad {pz:.0f})")
    return (cx, cy)


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing asset stops the run
    load_meshes()
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    truck_names = Names(TRUCK_NAMES, TRUCK_STEMS, "pftx-truck")
    park_names = Names(PARK_NAMES, TRUCK_STEMS, "pftx-park")
    built = []                  # (district, block, cx, cy)

    for order, ring_name in ((RING2_ORDER, "ring 2"), (RING3_ORDER, "ring 3")):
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
        log(f"{ring_name}: {sum(1 for d, _, _, _ in built if d in order)} parks")

    batch.flush()
    log(f"parks built: {len(built)}/{MAX_PARKS} " +
        (", ".join(f"{b} ({d})" for d, b, _, _ in built) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("moved: " + (", ".join(MOVED) or "none"))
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
