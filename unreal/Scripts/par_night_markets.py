"""par_night_markets: Night market lanes on plazas and pedestrian streets (job 385 of the office swarm).

SWARM.md job row 385, word for word:
"| 385 | `par_night_markets` | Night market lanes on plazas and pedestrian streets (never on roads): stalls,
lantern strings overhead, long shared tables, a stage | `pnmx_` | `City/Paradise/NightMarkets` |  | open |"

Governing text (SWARM.md, "Ring 3 nights and more paradise (376-385, Dec 13)"): more of Ryan's utopia rule,
additions only, your own prefix and folder, `city_clear.Clearance` before every piece, stand on
`clear.ground(x, y)`, and where that finds nothing or only water, skip the spot and log it. Invented names,
no people, no real brands, no browns on furniture. Never build on Ryan's tower or inside another job's
footprint; skip and log instead. "379, 382 and 385 read blocks and avenues from `outskirts_plan.py`;
385 never sits on asphalt." Every RULES.md pass holds. The "City build-out" and "Outside cleanup" texts
also govern: additions only, real proportions, whites/greys/glass/dark metal, no browns, every spot
checked with city_clear.

Photoreal pass (job 529, the detail-and-props pass on job 385's script, edited in place -- same
prefix pnmx_, same folder City/Paradise/NightMarkets, every placement kept): real kit meshes under
unreal/Content replace the hand-built stand-ins where the kit has the part (load_meshes(), and a
missing mesh always leaves the hand-built version in place): the lantern poles become the
street-lamp kit (stone pad, base plate, flared foot, tapered pole, brass collar band, lamp cap,
brass finial -- the lantern strings still hang from z 430); the parasols get the food-truck pass's
real eight-sided cone canopy with brass ribs, scalloped drops, hub and finial instead of four flat
panels that sat a hair apart and z-flickered at the centre; the planters become the lifex
round-planter kit drum with a real pruned shrub mesh sitting in the soil; the bench seats become
the park slat-seat kit mesh on a steel rail; the gateway board and the stall name boards become
real city-signage plate blanks (scaled from their runtime bounds), the gateway one with a light
bar under it. Bugs fixed: the planter's main shrub floated 8 cm over the soil; the table
stretcher ran into both legs; the stage skirt intersected the first step; place settings gained
a napkin and a fork. The run stays safe to re-run (own actors only, no level or asset writes,
everything checked with city_clear).

What it builds (label prefix pnmx_, folder City/Paradise/NightMarkets; existing materials and engine
shapes only, instanced one actor per part, no new assets, nothing hidden, nothing removed except its
own prefix):
- Up to four night market lanes (two in ring 2: oldtown, gardens tried in that order; two in ring 3:
  market, music, campus, cinema tried in that order), at most one lane per district, on the first block
  with a candidate spot that fits a 56 x 26 m pedestrian lane: inside the block line by 6 m on every
  side (so never on a street, sidewalk or crossing), overlapping no avenue or cross-street rectangle
  from city_plan / outskirts_plan (checked explicitly, all rings), flat traced land (spread at most
  80 cm, never water, never the River Walk keep-out), and Clearance.is_clear over the whole lane and
  its full height, then claimed. Candidate centres on offset grids inside the block, both lane
  orientations, in a seeded order per block. A district with no fitting spot logs that and moves on.
- Each lane stands on a raised stone-and-paver pedestrian pad on a plinth skirt from under the lowest
  traced ground, so nothing floats: kerb ring with an entry gap and traced entry steps at the west
  end, a lit gateway board with the lane's invented name, stall rows on both sides (four stalls a
  side: posts, sloped canopies with striped valances, counters with crates of produce, bowls,
  back-shelf jars, hanging lit name boards, downlight strips), three long shared tables with benches, place settings
  and a table lantern each, two parasols, lantern poles with sagging paper-lantern strings across and
  along the lane, a small stage at the east end (platform, west steps, finned back wall with the lit
  lane name, speaker stacks, light truss, mic stands), planters, bins and bollard lights, and three
  warm shadowless point lights per lane. No people, no real brands, no browns on furniture.

Run in the live editor (PC session only, after the ring 2 / ring 3 districts it sits between):
    py "Scripts/par_night_markets.py"
Log: par_night_markets.txt next to this script. Safe to re-run: it destroys every pnmx_ actor first.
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

P = "pnmx_"
FOLDER = "City/Paradise/NightMarkets"

LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
SFMI = "/Game/City/Storefronts/MI/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
LM = "/Game/Bay/LampsDetail/"
# Existing materials only, first choice first. Every path was checked against unreal/Content on this
# branch. A key with no loadable path stops the run before anything is destroyed (RULES.md item 8).
MATS = {
    "pave": [PD + "MI_ParkX_Pave", LX + "M_Lifex_PaverField"],
    "pave_border": [LX + "M_Lifex_PaverBorder", PD + "MI_ParkX_Border"],
    "stone": [PLZ + "M_PLZ_Stone", RB + "M_RB_PathGranite"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "stone_white": [PLZ + "M_PLZ_White"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "soil": [LX + "M_Lifex_Soil"],
    "black": [LX + "M_Lifex_Black"],
    "dark_metal": [SFMI + "MI_SF_BlackMetal", PLZ + "M_PLZ_DarkMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SFMI + "MI_SF_BrassGold", LX + "M_Lifex_Bronze"],
    "glass": [SFMI + "MI_SF_Glass"],
    "bottle": [SFMI + "MI_SF_Bottle", SFMI + "MI_SF_Glass"],
    "crate": [LX + "M_Lifex_PlanterConcrete", PLZ + "M_PLZ_Concrete"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "glow_warm": [SG + "M_SGN_GlowWarm"],
    "glow_white": [SG + "M_SGN_GlowWhite"],
    "wire": [LX + "M_Lifex_Wire"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_sage": [LX + "M_Lifex_UmbSage"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "canopy_red": [SFMI + "MI_SF_AwningRed", LX + "M_Lifex_AwningRed"],
    "canopy_teal": [LX + "M_Lifex_AwningTeal", SFMI + "MI_SF_AwningGreen"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a"],
    "bloom": [PD + "M_ParkX_Bloom"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "panel": [SG + "M_SGN_Charcoal"],
    "pole": ["/Game/Bay/M_Bay_LampPole", LX + "M_Lifex_Black"],
    "bench_slat": [PD + "M_ParkX_BenchSlat", LX + "M_Lifex_BrushedSteel"],
    "goods_green": [LX + "M_Lifex_FruitGreen"],
    "goods_orange": [LX + "M_Lifex_FruitOrange"],
    "goods_red": [LX + "M_Lifex_FruitRed"],
}

LANE_NAMES = ["Lantern Row", "Saffron Lane", "Ember Court", "Moonlit Row", "Cinder Lane",
              "The Night Ladder", "Pomelo Court", "Amber Row"]
STALL_NAMES = ["The Copper Ladle", "Moon Noodles", "Salt & Citrus", "Juniper Fry", "Fig & Ember",
               "The Paper Cone", "Golden Hour Grill", "Pomelo Cart", "Anise & Ash", "Wren & Rye",
               "Cinder Skewer", "Lychee & Lime", "The Sable Spoon", "Peppermint Tea", "Amber Bao",
               "The Gilded Bun", "Smoke & Honey", "The Little Ember", "Porch & Pepper", "Tamarind Cart",
               "Golden Bowl", "The Hungry Fox", "Plum & Pepper", "The Jade Cup"]
NAME_STEMS = ["Alder", "Copper", "Ember", "Juniper", "Marlow", "Nettle", "Saffron", "Vellum", "Quince",
              "Halcyon", "Orchard", "Sable", "Wren", "Cinder", "Amber", "Pomelo"]
LANE_TAILS = ["Lane", "Row", "Court"]
STALL_TAILS = ["Cart", "Kitchen", "Noodles", "Grill", "Tea Room", "Bakery"]
GOODS = ["goods_green", "goods_orange", "goods_red", "flower_gold"]
CANOPIES = ["canopy_red", "canopy_teal", "fabric_navy", "fabric_cream"]

RING2_ORDER = ["oldtown", "gardens"]
RING3_ORDER = ["market", "music", "campus", "cinema"]
SITE_L, SITE_W = 5600.0, 2600.0     # one lane's pad, 56 x 26 m (length along local x)
BLOCK_MARGIN = 600.0                # lane stays this far inside the block line (off street and sidewalk)
FLAT_TOL = 80.0                     # max ground spread under a lane (cm)
WATER_TOL = 5.0
ROAD_PAD = 100.0                    # lane must clear every road rectangle by this much
MAX_LANES = 4
MAX_LIGHTS = 20

MESH_PATHS = {
    # Real kit meshes under unreal/Content, verified on this branch. A missing one leaves the
    # hand-built version below in place (never a crash; this job never creates an asset).
    "slat_seat": PD + "SM_ParkX_SlatSeat",       # 180 cm long (local Y), 9 wide, 4 thick, centre pivot
    "round_planter": LX + "SM_Lifex_RoundPlanter",   # stone drum, pivot at the foot, lip top z 50, r 61
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",    # a real pruned shrub ~1 m, pivot at the soil
    "lamp_base": LM + "SM_LampX_Base",           # 90 x 90 plate, 16 thick, pivot at its bottom
    "lamp_foot": LM + "SM_LampX_Foot",           # 34 tall, pivot at its bottom
    "lamp_pole": LM + "SM_LampX_Pole",           # 800 tall tapered, pivot at its bottom
    "lamp_collar": LM + "SM_LampX_Collar",       # 22 tall, pivot at its bottom
    "lamp_cap": LM + "SM_LampX_Cap",             # 6.8 tall, pivot at its bottom
    "sgn_plate": "/Game/City/Signage/Meshes/SM_SGN_Plate_40x3200x500",  # sign blank, faces +-x, centre pivot
}

LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0}
M = {}
MS = {}
PLATE_SZ = [None]        # real bounds of the signage blank, read at run time
_capped = [False]
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

# Every carriageway rectangle in the plan (downtown, outskirts, ring 2, ring 3): a lane site must not
# overlap any of them, grown by ROAD_PAD. This is the "never on roads" check, on top of staying inside
# a block (blocks already exclude streets and sidewalks).
ROADS = (list(CP.AVENUES) + list(CP.CROSS_STREETS) + [CP.PASEO_ROAD, OP.PASEO_NORTH]
         + list(OP.NEW_AVENUES) + list(OP.NEW_CROSS_STREETS)
         + list(OP.RING2_AVENUES) + list(OP.RING2_CROSS_STREETS)
         + list(OP.RING3_AVENUES) + list(OP.RING3_CROSS_STREETS))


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


def mesh_size(path):
    sm = unreal.load_asset(path) if path else None
    if sm is None:
        return None
    bb = sm.get_bounding_box()
    return bb.max.x - bb.min.x, bb.max.y - bb.min.y, bb.max.z - bb.min.z


def load_meshes():
    """The project's real kit meshes this pass reuses, when they exist on main. A missing one
    leaves its hand-built fallback in place (never a crash). The signage blank is measured at
    run time so its scale factors come from its real bounds, not from its file name."""
    for key, path in MESH_PATHS.items():
        if eal.does_asset_exist(path):
            MS[key] = path
    if "sgn_plate" in MS:
        sz = mesh_size(MS["sgn_plate"])
        if sz and min(sz) > 0.0:
            PLATE_SZ[0] = sz
        else:
            MS.pop("sgn_plate")
            log("  note: signage blank bounds unreadable -- the hand-built boards are used")
    missing = sorted(k for k in MESH_PATHS if k not in MS)
    log(f"real meshes: {len(MS)}/{len(MESH_PATHS)} loaded" +
        (f" (fallbacks: {', '.join(missing)})" if missing else ""))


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
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    base = mat.get_base_material() if mat is not None and hasattr(mat, "get_base_material") else None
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


NO_SHADOW = ("glow", "bulb", "glass", "wire", "bloom", "flower", "bottle")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A lane builds into its own Batch, merged only
    when the whole lane succeeds."""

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
            shadow = mk is None or not any(w in mk for w in NO_SHADOW)
            ism_actor(f"{label}_{mk or 'own'}_{mesh.rsplit('/', 1)[-1]}",
                      mesh, M[mk] if mk is not None else None, ts, shadow)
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
    """A local frame: lx along the lane, ly across it, z up from oz. Parts take z0..z1 (heights above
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

    def cone(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll, ry)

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


def on_road(x0, x1, y0, y1):
    """True when the rect (grown by ROAD_PAD) overlaps any plan carriageway rectangle."""
    for (rx0, rx1, ry0, ry1) in ROADS:
        if x0 - ROAD_PAD < rx1 and rx0 - ROAD_PAD < x1 and y0 - ROAD_PAD < ry1 and ry0 - ROAD_PAD < y1:
            return True
    return False


# ------------------------------------------------------------------ small parts
def canopy(f, label, lx, ly, ztop, r, mk, panels=8):
    """An umbrella canopy (the food-truck pass's, ported in): a shallow fabric cone with the
    apex at the pole top, a rim disc, brass ribs fanning under it and scalloped drops round
    the edge. No overlapping panels, no seams, nothing coplanar."""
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


def parasol(f, lx, ly, mk="fabric_cream"):
    """A freestanding market parasol between the shared tables: weighted base, pole and the
    real eight-sided cone canopy above. The old four flat panels sat a hair apart and
    z-flickered at the centre; the cone is one solid. The spot never moves."""
    f.cyl("par_base", "dark_metal", lx, ly, 0.0, 8.0, 16.0)
    f.cyl("par_pole", "black", lx, ly, 8.0, 248.0, 2.5)
    canopy(f, "par", lx, ly, 248.0, 118.0, mk)
    bump("parasols")


def planter(f, rng, lx, ly):
    """A round planter with soil, a shrub and a ring of flowers, on the pad. The real lifex
    round-planter kit drum and a real pruned shrub mesh when they are under Content, else the
    hand-built drum and clumps; the shrub sits in the soil, not over it."""
    s = 0.80
    if MS.get("round_planter"):
        # kit drum (built by street_life.py): vertices z -0.5..50 about a pivot at the foot, r 61
        # at scale 1 -- so it is placed on the pad with its foot a hair under it, and the lip
        # top lands at 50 * s
        top = 50.0 * s
        f.mesh("pl_body", "round_planter", "planter", lx, ly, 0.0, sx=s, sy=s, sz=s)
        f.cyl("pl_soil", "soil", lx, ly, top - 1.5, top + 0.8, 34.0)
        if MS.get("shrub"):
            f.mesh("pl_shrub", "shrub", "shrub", lx, ly, top + 0.8, sx=0.65, sy=0.65, sz=0.65)
        else:
            f.ell("pl_shrub", "shrub", lx, ly, top + 24.0, 24.0, 24.0, 24.0)
        for a, d, r in ((35.0, 17.0, 16.0), (215.0, 17.0, 15.0)):
            x, y = rel(lx, ly, a, d, 0.0)
            f.ell("pl_shrub", "shrub", x, y, top + r - 4.0, r, r, r - 2.0)
        for k in range(6):
            x, y = rel(lx, ly, k * 60.0, 26.0, 0.0)
            f.ell("pl_flower", rng.choice(("flower_white", "flower_red", "flower_gold", "bloom")), x, y,
                  top + 3.0, 7.0, 7.0, 5.0)
        bump("planters")
        return
    f.cyl("pl_plinth", "stone", lx, ly, -2.0, 8.0, 44.0)
    f.cyl("pl_body", "planter", lx, ly, 8.0, 62.0, 38.0)
    f.cyl("pl_lip", "planter", lx, ly, 62.0, 70.0, 42.0)
    f.cyl("pl_soil", "soil", lx, ly, 70.0, 72.0, 34.0)
    f.ell("pl_shrub", "shrub", lx, ly, 94.0, 26.0, 26.0, 24.0)          # was 104: it floated over the soil
    for a, d, zc, r in ((35.0, 17.0, 89.0, 19.0), (215.0, 17.0, 88.0, 18.0)):
        x, y = rel(lx, ly, a, d, 0.0)
        f.ell("pl_shrub", "shrub", x, y, zc, r, r, r - 2.0)
    for k in range(6):
        x, y = rel(lx, ly, k * 60.0, 26.0, 0.0)
        f.ell("pl_flower", rng.choice(("flower_white", "flower_red", "flower_gold", "bloom")), x, y,
              75.0, 7.0, 7.0, 5.0)
    bump("planters")


def bollard(f, lx, ly):
    """A slim black path bollard with a brass band and a warm glowing head under a cap."""
    f.box("boll_base", "black", lx, ly, -1.0, 2.0, 18.0, 18.0)
    f.cyl("boll_pole", "black", lx, ly, 0.0, 66.0, 5.5)
    f.cyl("boll_band", "brass", lx, ly, 62.0, 68.0, 6.5)
    f.cyl("boll_glass", "bulb_warm", lx, ly, 67.5, 84.0, 5.0)
    f.cyl("boll_cap", "black", lx, ly, 83.5, 90.0, 7.0)
    bump("bollards")


def waste_bin(f, lx, ly):
    """A dark-metal litter bin with a lid, beside the tables."""
    f.cyl("bin_body", "dark_metal", lx, ly, 0.0, 84.0, 26.0)
    f.cyl("bin_lid", "black", lx, ly, 84.0, 96.0, 30.0)
    f.cyl("bin_rim", "steel", lx, ly, 80.0, 86.0, 27.5)
    bump("bins")


def lantern_string(b, p0, p1, sag=55.0, step=250.0):
    """A sagging wire with glowing paper lanterns between two world points (over head height)."""
    ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
                    p0[2] + (p1[2] - p0[2]) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        hl = math.hypot(dx, dy)
        if hl < 0.5:
            continue
        b.box("lant_wire", "wire", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, dz), 1.2, 1.2, math.degrees(math.atan2(dy, dx)),
              -math.degrees(math.atan2(dz, hl)))
    for i, p in enumerate(pts[1:-1]):
        b.cyl("lant_holder", "black", p[0], p[1], p[2] - 2.0, 6.0, 1.0)
        b.ell("lant_globe", "bulb_warm" if i % 2 == 0 else "bulb_amber", p[0], p[1], p[2] - 18.0,
              11.0, 11.0, 13.0)
    bump("lantern spans")
    bump("paper lanterns", max(0, len(pts) - 2))


def long_table(f, lx, ly):
    """A long shared table: a stone top on steel frames, real slat-seat benches both sides,
    place settings down its length and a lit lantern at its centre. The bench seats are the
    park slat-seat kit mesh (two slats along the bench, three across the seat, on a steel
    rail) when it is under Content, else the old steel slab. The stretcher now stops short of
    the legs instead of running into them."""
    tf = f.sub(lx, ly, 0.0, 0.0)
    W, D, H = 420.0, 110.0, 75.0
    tf.box("table_top", "stone_white", 0.0, 0.0, H, H + 5.0, W, D)
    tf.box("table_edge", "dark_metal", 0.0, 0.0, H - 4.0, H, W + 4.0, D + 4.0)
    for sx in (-1.0, 1.0):
        tf.box("table_leg", "black", sx * (W / 2.0 - 14.0), 0.0, -2.0, H - 4.0, 6.0, D - 12.0)
    tf.box("table_stretcher", "black", 0.0, 0.0, 20.0, 24.0, W - 44.0, 5.0)
    for sy in (-1.0, 1.0):                          # bench seats, 45 cm high
        by = sy * (D / 2.0 + 32.0)
        for sx in (-1.0, 1.0):
            tf.box("table_bench_leg", "black", sx * (W / 2.0 - 30.0), by, -2.0, 41.0, 6.0, 28.0)
        tf.box("table_bench_rail", "steel", 0.0, by, 38.0, 42.0, W - 30.0, 32.0)
        if MS.get("slat_seat"):
            for sx in (-1.0, 1.0):                  # two slats along, three across the seat
                for off in (-11.0, 0.0, 11.0):
                    tf.mesh("table_bench_slat", "slat_seat", "bench_slat", sx * 100.0, by + off,
                            44.5, yaw=90.0, sy=(W - 20.0) / 2.0 / 180.0)
        else:
            tf.box("table_bench", "steel", 0.0, by, 43.0, 48.0, W - 20.0, 34.0)
    for px in (-140.0, 0.0, 140.0):                 # place settings down the table
        for py in (-28.0, 28.0):
            tf.cyl("table_plate", "stone_white", px, py, H + 5.0, H + 6.5, 13.0)
            tf.cyl("table_cup", "glass", px + 18.0, py, H + 5.0, H + 14.0, 3.4)
            tf.box("table_napkin", "fabric_cream", px - 21.0, py, H + 5.0, H + 6.0, 14.0, 8.0)
            tf.box("table_fork", "steel", px - 32.0, py, H + 5.0, H + 5.6, 1.0, 7.0)
    tf.cyl("table_lant_base", "black", 0.0, 0.0, H + 5.0, H + 9.0, 7.0)      # centre lantern
    tf.cyl("table_lant_stem", "black", 0.0, 0.0, H + 9.0, H + 13.0, 1.5)
    tf.ell("table_lant_globe", "bulb_amber", 0.0, 0.0, H + 19.0, 7.0, 7.0, 9.0)
    bump("shared tables")


# ------------------------------------------------------------------ the market stall
def stall(f, lx, ly, side, name, canopy_mk, rng):
    """One market stall, front facing the lane centre. `side` is +1 on the north row
    (ly +880) and -1 on the south row; the front faces -side in local ly. The canopy
    slopes down toward the front: front posts meet its underside at 272, back posts
    at 310 (underside at ly is 291 - fs*ly*38/220, so roll = fs * 9.8 degrees, and
    positive roll lowers local +y)."""
    fs = -side                                     # front direction in local ly
    gi = rng.randrange(len(GOODS))
    sf = f.sub(lx, ly, 0.0, 0.0)
    for px in (-165.0, 165.0):
        sf.box("stall_post", "black", px, fs * 110.0, 0.0, 272.0, 8.0, 8.0)
        sf.box("stall_post", "black", px, -fs * 110.0, 0.0, 310.0, 8.0, 8.0)
    sf.boxc("stall_canopy", canopy_mk, 0.0, 0.0, 293.0, 390.0, 310.0, 4.0, roll=fs * 9.8)
    stripe_mk = "fabric_cream" if canopy_mk != "fabric_cream" else "canopy_red"
    for vi in range(5):                            # striped valance, segments butted edge to edge
        sf.box("stall_valance", canopy_mk if vi % 2 == 0 else stripe_mk,
               -156.0 + vi * 78.0, fs * 157.0, 224.0, 264.0, 78.0, 3.0)
    # counter: stone top, dark front and end panels, open at the back for the vendor
    sf.box("stall_counter", "stone_white", 0.0, fs * 55.0, 100.0, 108.0, 300.0, 110.0)
    sf.box("stall_front", "dark_metal", 0.0, fs * 103.0, 6.0, 100.0, 300.0, 6.0)
    for px in (-147.0, 147.0):
        sf.box("stall_end", "dark_metal", px, fs * 55.0, 6.0, 100.0, 6.0, 104.0)
    sf.box("stall_kick", "black", 0.0, fs * 100.0, 0.0, 6.0, 292.0, 4.0)
    # crates of produce on the counter, steel bowls along its front edge
    for i, px in enumerate((-100.0, 0.0, 100.0)):
        sf.box("stall_crate", "crate", px, fs * 42.0, 108.0, 134.0, 72.0, 56.0)
        sf.ell("stall_goods", GOODS[(gi + i) % len(GOODS)], px, fs * 42.0, 138.0, 26.0, 19.0, 10.0)
    for px in (-50.0, 50.0):
        sf.cyl("stall_bowl", "steel", px, fs * 92.0, 108.0, 116.0, 11.0)
    # back shelf on two uprights, with jars
    for px in (-142.0, 142.0):
        sf.box("stall_shelf_leg", "black", px, -fs * 85.0, 0.0, 138.0, 8.0, 8.0)
    sf.box("stall_shelf", "stone", 0.0, -fs * 85.0, 132.0, 138.0, 292.0, 36.0)
    for i in range(5):
        sf.cyl("stall_jar", "bottle", -120.0 + i * 60.0, -fs * 85.0, 138.0, 154.0, 5.0)
    # hanging lit name board under the valance, bulbs along the valance foot
    if MS.get("sgn_plate"):
        # a real signage blank as the board (the city-signage plate mesh, turned to face the
        # lane and scaled from its real bounds); same place, same size as the old box
        bs = PLATE_SZ[0]
        sf.mesh("stall_board", "sgn_plate", "panel", 0.0, fs * 157.0, 200.0, yaw=90.0,
                sx=3.0 / bs[0], sy=260.0 / bs[1], sz=36.0 / bs[2])
    else:
        sf.box("stall_board", "black", 0.0, fs * 157.0, 182.0, 218.0, 260.0, 3.0)
    for px in (-100.0, 100.0):
        sf.box("stall_hanger", "black", px, fs * 157.0, 218.0, 240.0, 4.0, 2.0)
    sf.box("stall_signface", "glow_white", 0.0, fs * 159.5, 187.0, 213.0, 240.0, 2.0)
    sf.text("stall_name", name, 0.0, fs * 162.0, 200.0, 12.0, (48, 34, 16), yaw=90.0 * fs)
    for px in (-120.0, -40.0, 40.0, 120.0):
        sf.ell("stall_bulb", "bulb_warm", px, fs * 160.0, 218.0, 4.0, 4.0, 6.0)
    # warm strip hung under the canopy centre over the vendor space
    sf.box("stall_strip", "glow_warm", 0.0, 0.0, 284.0, 288.0, 260.0, 4.0)
    for px in (-100.0, 100.0):
        sf.box("stall_striphang", "black", px, 0.0, 288.0, 291.0, 4.0, 4.0)
    # a stacked pair of crates on the ground at the stall's east side
    sf.box("stall_sidecrate", "crate", 205.0, -fs * 30.0, 0.0, 32.0, 70.0, 70.0)
    sf.box("stall_sidecrate", "crate", 205.0, -fs * 30.0, 32.0, 62.0, 62.0, 62.0, yaw=8.0)
    bump("market stalls")


# ------------------------------------------------------------------ gateway and stage
def gateway(f, lane_name):
    """The west entry: two posts on plinths, a header board with the lit lane name
    facing the entry (-lx), and a hanging lantern at each side of the board."""
    for sy in (-1.0, 1.0):
        f.box("gw_base", "dark_metal", -2680.0, sy * 980.0, 0.0, 10.0, 30.0, 30.0)
        f.box("gw_post", "black", -2680.0, sy * 980.0, 10.0, 360.0, 18.0, 18.0)
        f.box("gw_collar", "brass", -2680.0, sy * 980.0, 336.0, 360.0, 24.0, 24.0)
    if MS.get("sgn_plate"):
        # a real signage blank as the board (scaled from its real bounds), with a light bar
        # under it; the lit face and the letters stay exactly where they were
        gs = PLATE_SZ[0]
        f.mesh("gw_board", "sgn_plate", "panel", -2680.0, 0.0, 336.0,
               sx=12.0 / gs[0], sy=2080.0 / gs[1], sz=72.0 / gs[2])
        f.box("gw_lightbar", "black", -2680.0, 0.0, 294.0, 300.0, 20.0, 1980.0)
        f.box("gw_lightbar_glow", "glow_warm", -2680.0, 0.0, 289.0, 294.0, 14.0, 1900.0)
    else:
        f.box("gw_board", "black", -2680.0, 0.0, 300.0, 372.0, 12.0, 2080.0)
    f.box("gw_face", "glow_warm", -2687.0, 0.0, 308.0, 364.0, 2.0, 1980.0)
    f.text("gw_name", lane_name, -2690.0, 0.0, 336.0, 30.0, (52, 36, 16), yaw=180.0)
    for ly in (-650.0, 650.0):
        f.cyl("gw_rod", "black", -2680.0, ly, 266.0, 300.0, 1.2)
        f.ell("gw_lantern", "bulb_amber", -2680.0, ly, 252.0, 11.0, 11.0, 14.0)
    f.light("gw_light", -2500.0, 0.0, 300.0, 180.0, 900.0)
    bump("gateway signs")


def stage(f, lane_name):
    """The east-end stage, front facing -lx down the lane: a stone platform with two
    west steps, a finned back wall (fins to 360, lit name band 360..416, steel cap),
    speaker stacks at both ends, a light truss over the front corners, mic stands."""
    f.box("stg_deck", "stone", 2350.0, 0.0, -2.0, 60.0, 700.0, 1600.0)
    f.box("stg_deck_top", "concrete", 2350.0, 0.0, 60.0, 63.0, 684.0, 1584.0)
    f.box("stg_step", "stone", 1985.0, 0.0, -2.0, 40.0, 30.0, 600.0)
    f.box("stg_step", "stone", 1955.0, 0.0, -2.0, 20.0, 30.0, 600.0)
    f.box("stg_skirt", "dark_metal", 1998.0, 0.0, 40.5, 60.0, 4.0, 1600.0)
    f.box("stg_wall", "concrete", 2670.0, 0.0, 60.0, 420.0, 24.0, 1600.0)
    for i in range(9):
        f.box("stg_fin", "dark_metal", 2653.0, -720.0 + i * 180.0, 60.0, 360.0, 10.0, 18.0)
    f.box("stg_band", "black", 2653.0, 0.0, 360.0, 416.0, 10.0, 1560.0)
    f.box("stg_bandface", "glow_warm", 2647.0, 0.0, 366.0, 410.0, 2.0, 1440.0)
    f.box("stg_cap", "steel", 2653.0, 0.0, 416.0, 424.0, 14.0, 1640.0)
    f.text("stg_name", lane_name, 2644.0, 0.0, 388.0, 24.0, (52, 36, 16), yaw=180.0)
    for sy in (-1.0, 1.0):
        f.box("stg_spk_lo", "black", 2400.0, sy * 950.0, -2.0, 130.0, 90.0, 90.0)
        f.box("stg_spk_hi", "black", 2400.0, sy * 950.0, 130.0, 220.0, 80.0, 80.0)
        f.box("stg_spk_cone", "dark_metal", 2353.0, sy * 950.0, 30.0, 90.0, 3.0, 50.0)
        f.box("stg_spk_cone", "dark_metal", 2358.0, sy * 950.0, 150.0, 195.0, 3.0, 44.0)
        f.cyl("stg_post", "black", 2050.0, sy * 720.0, 63.0, 483.0, 5.0)
    f.box("stg_truss", "dark_metal", 2050.0, 0.0, 470.0, 486.0, 12.0, 1440.0)
    for ly in (-480.0, 0.0, 480.0):
        f.cyl("stg_can", "black", 2080.0, ly, 430.0, 470.0, 11.0)
        f.cyl("stg_canglow", "bulb_warm", 2080.0, ly, 424.0, 431.0, 9.0)
    for sy in (-1.0, 1.0):
        f.cyl("stg_mic_base", "black", 2250.0, sy * 200.0, 63.0, 66.0, 16.0)
        f.cyl("stg_mic_pole", "black", 2250.0, sy * 200.0, 66.0, 213.0, 2.0)
        f.rod("stg_micboom", "black", 2250.0, sy * 200.0, 213.0, 60.0, 1.6, pitch=70.0)
        f.ell("stg_mic", "dark_metal", 2278.0, sy * 200.0, 224.0, 5.0, 5.0, 8.0)
    f.light("stg_light", 2200.0, 0.0, 380.0, 260.0, 900.0)
    bump("stage")


# ------------------------------------------------------------------ one lane
STALL_LXS = (-2200.0, -1400.0, -600.0, 200.0)
TABLE_LXS = (-1900.0, -200.0, 1200.0)
POLE_LXS = (-1800.0, -1000.0, -200.0, 600.0, 1400.0)
POLE_LY = 700.0


def build_lane(b, cx, cy, pz, yaw, lane_name, stall_names, rng, west_z, foot):
    """The whole lane on its pad frame (centre cx, cy, pad top pz)."""
    f = Frame(b, cx, cy, pz, yaw)
    hl, hw = SITE_L / 2.0, SITE_W / 2.0
    # the pad: plinth skirt from under the lowest ground to 6 cm under the paver top,
    # pavers inset 60, a dark inlay down the centre, kerb ring (entry gap at the west end)
    base_bot = foot - pz
    f.box("lane_base", "concrete", 0.0, 0.0, base_bot, -6.0, SITE_L, SITE_W)
    f.box("lane_pave", "pave", 0.0, 0.0, -6.0, 0.0, SITE_L - 120.0, SITE_W - 120.0)
    f.box("lane_inlay", "pave_border", 0.0, 0.0, 0.0, 1.2, SITE_L - 600.0, 120.0)
    for sy in (-1.0, 1.0):
        f.box("kerb_side", "kerb", 0.0, sy * (hw - 15.0), -6.0, 24.0, SITE_L, 30.0)
        f.box("kerb_west", "kerb", -(hl - 15.0), sy * 810.0, -6.0, 24.0, 30.0, 920.0)
    f.box("kerb_east", "kerb", hl - 15.0, 0.0, -6.0, 24.0, 30.0, SITE_W - 60.0)
    # entry steps west, from the pad down toward the traced ground at the lane's west edge
    rise = pz - west_z
    n_steps = int(rise // 18.0)
    step_bot = (west_z - 50.0) - pz
    for i in range(n_steps):
        f.box("entry_step", "stone", -(hl + 15.0 + 30.0 * i), 0.0, step_bot, -18.0 * (i + 1),
              30.0, 700.0)
    bump("lanes")
    bump("pad pieces", 8 + n_steps)
    gateway(f, lane_name)
    # stall rows facing the centre, then the shared tables and parasols between them
    order = 0
    for side in (1.0, -1.0):
        for sx_ in STALL_LXS:
            stall(f, sx_, side * 880.0, side, stall_names.pop(), CANOPIES[order % len(CANOPIES)], rng)
            order += 1
    for tx in TABLE_LXS:
        long_table(f, tx, 0.0)
    parasol(f, -1050.0, 0.0, mk="fabric_sage")
    parasol(f, 500.0, 0.0, mk="fabric_cream")
    # lantern poles in the gaps between stalls, strings across and along the lane
    tops = {}
    for pi, px in enumerate(POLE_LXS):
        for si, sy in enumerate((1.0, -1.0)):
            if all(MS.get(k) for k in ("lamp_base", "lamp_foot", "lamp_pole", "lamp_collar", "lamp_cap")):
                # the real street-lamp kit: stone pad, base plate, flared foot, tapered pole,
                # a brass collar band at the top and the lamp cap with a brass finial. The
                # lantern strings still hang from z 430, exactly where they hung before.
                f.cyl("fest_pad", "stone", px, sy * POLE_LY, -2.0, 4.0, 30.0)
                f.mesh("fest_base", "lamp_base", "pole", px, sy * POLE_LY, 4.0)
                f.mesh("fest_foot", "lamp_foot", "pole", px, sy * POLE_LY, 14.0)
                f.mesh("fest_post", "lamp_pole", "pole", px, sy * POLE_LY, 16.0,
                       sz=(430.0 - 16.0) / 800.0)
                f.mesh("fest_collar", "lamp_collar", "brass", px, sy * POLE_LY, 408.0)
                f.mesh("fest_cap", "lamp_cap", "black", px, sy * POLE_LY, 430.5)
                f.ell("fest_finial", "brass", px, sy * POLE_LY, 442.3, 5.0, 5.0, 5.0)
            else:
                f.cyl("fest_base", "dark_metal", px, sy * POLE_LY, 0.0, 8.0, 14.0)
                f.cyl("fest_post", "black", px, sy * POLE_LY, 8.0, 430.0, 3.5)
                f.cyl("fest_collar", "brass", px, sy * POLE_LY, 404.0, 430.0, 5.0)
                f.ell("fest_finial", "brass", px, sy * POLE_LY, 436.0, 4.0, 4.0, 6.0)
            wx, wy = f.world(px, sy * POLE_LY)
            tops[(pi, si)] = (wx, wy, pz + 430.0)
    bump("lantern poles", len(POLE_LXS) * 2)
    for pi in range(len(POLE_LXS)):
        lantern_string(b, tops[(pi, 0)], tops[(pi, 1)])
    for si in (0, 1):
        for pi in range(len(POLE_LXS) - 1):
            lantern_string(b, tops[(pi, si)], tops[(pi + 1, si)])
    stage(f, lane_name)
    for px, py in ((-2450.0, 1050.0), (-2450.0, -1050.0), (1850.0, 1050.0), (1850.0, -1050.0)):
        planter(f, rng, px, py)
    for px, py in ((-1550.0, 330.0), (150.0, -330.0), (1450.0, 330.0)):
        waste_bin(f, px, py)
    bollard(f, -2550.0, 1150.0)
    bollard(f, -2550.0, -1150.0)
    f.light("court_light", -200.0, 0.0, 340.0, 220.0, 1400.0)


def candidate_rect(cx, cy, yaw):
    """World rect of the lane site (plus the 2 m west of it the entry steps stand on)."""
    if yaw == 0.0:
        hl, hw = SITE_L / 2.0, SITE_W / 2.0
        return (cx - hl - 200.0, cx + hl, cy - hw, cy + hw)
    hl, hw = SITE_W / 2.0, SITE_L / 2.0      # lane length runs along world y
    return (cx - hl, cx + hl, cy - hw - 200.0, cy + hw)


def try_candidate(clear, block_rect, cx, cy, yaw):
    """(ok, reason, info). info is (pz, west_z, foot, claim_box) when the site fits and is clear."""
    x0, x1, y0, y1 = candidate_rect(cx, cy, yaw)
    bx0, bx1, by0, by1 = block_rect
    if x0 < bx0 + BLOCK_MARGIN or x1 > bx1 - BLOCK_MARGIN or y0 < by0 + BLOCK_MARGIN or y1 > by1 - BLOCK_MARGIN:
        return False, "outside block margin", None
    if on_road(x0, x1, y0, y1):
        return False, "on a road rectangle", None
    # keep-out and ground samples at the lane's lane-local corners, edge midpoints and centre,
    # turned into world points (indices 0, 2, 5 are the three west-edge samples)
    ll, lw = SITE_L / 2.0, SITE_W / 2.0
    local_pts = [(-ll, -lw), (ll, -lw), (-ll, lw), (ll, lw), (0.0, 0.0),
                 (-ll, 0.0), (ll, 0.0), (0.0, -lw), (0.0, lw)]
    zs = []
    west = []
    for li, (lx_, ly_) in enumerate(local_pts):
        qx, qy = rel(cx, cy, yaw, lx_, ly_)
        if keepout(qx, qy):
            return False, "inside the River Walk keep-out", None
        z = land(clear, qx, qy)
        if z is None:
            return False, "no land (water or nothing under it)", None
        zs.append(z)
        if li in (0, 2, 5):
            west.append(z)
    if max(zs) - min(zs) > FLAT_TOL:
        return False, f"ground varies {max(zs) - min(zs):.0f} cm over limit {FLAT_TOL:.0f}", None
    pz = max(zs) + 14.0
    foot = min(zs) - 60.0
    top = pz + 520.0
    if not clear.is_clear(x0, x1, y0, y1, foot, top):
        why = clear.blocked_by(x0, x1, y0, y1, foot, top) or "blocked"
        return False, f"blocked by {why}", None
    west_z = sum(west) / len(west) if west else min(zs)
    return True, "", (pz, west_z, foot, (x0, x1, y0, y1, foot, top))


def try_block(b, clear, block, district, lane_name, stall_names):
    """Try the block's candidate lane spots. Returns the lane centre or None."""
    bx0, bx1, by0, by1 = OP.block(block)
    rect = (bx0, bx1, by0, by1)
    bcx, bcy = (bx0 + bx1) / 2.0, (by0 + by1) / 2.0
    cands = []
    for yaw in (0.0, 90.0):
        for ox in (-900.0, 0.0, 900.0):
            for oy in (-1800.0, 0.0, 1800.0):
                cands.append((bcx + ox, bcy + oy, yaw))
    # yaw-90 lanes are long in y, so their x offsets can reach further; add those too
    for oy in (-900.0, 0.0, 900.0):
        for ox in (-1800.0, 1800.0):
            cands.append((bcx + ox, bcy + oy, 90.0))
    random.Random(OP.seed("pnmx-" + block)).shuffle(cands)
    reasons = {}
    for (cx, cy, yaw) in cands:
        ok, reason, info = try_candidate(clear, rect, cx, cy, yaw)
        if not ok:
            reasons[reason] = reasons.get(reason, 0) + 1
            continue
        pz, west_z, foot, claim_box = info
        local = Batch()
        snap = dict(COUNT)
        rng = random.Random(OP.seed("pnmx-build-" + block))
        try:
            build_lane(local, cx, cy, pz, yaw, lane_name, stall_names, rng, west_z, foot)
        except Exception as e:  # noqa: BLE001
            COUNT.clear()
            COUNT.update(snap)
            log(f"lane FAILED on {block} ({district}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
            return None
        clear.claim(*claim_box)
        b.merge(local)
        log(f"built {lane_name} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, pad {pz:.0f}, yaw {yaw:.0f})")
        return (cx, cy)
    summary = ", ".join(f"{k} x{v}" for k, v in sorted(reasons.items(), key=lambda kv: -kv[1]))
    log(f"skip {block} ({district}): no lane fitted ({summary or 'no candidates'})")
    return None


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run
    load_meshes()               # real kit meshes with hand-built fallbacks; never stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    stall_names = Names(STALL_NAMES, NAME_STEMS, STALL_TAILS, "pnmx-stall")
    lane_names = Names(LANE_NAMES, NAME_STEMS, LANE_TAILS, "pnmx-lane")
    built = []                  # (district, block, cx, cy)

    for order, ring in ((RING2_ORDER, "ring 2"), (RING3_ORDER, "ring 3")):
        want = 2
        have = sum(1 for d, _, _, _ in built if d in order)
        for district in order:
            if have >= want or len(built) >= MAX_LANES:
                break
            try:
                blocks = OP.district_blocks(district)
            except Exception as e:  # noqa: BLE001
                log(f"skip district {district}: {e}")
                SKIPPED.append(f"{district} (no blocks)")
                continue
            placed_here = False
            for block in sorted(blocks, key=OP.seed):
                name = lane_names.pop()
                at = try_block(batch, clear, block, district, name, stall_names)
                if at is not None:
                    built.append((district, block, at[0], at[1]))
                    have += 1
                    placed_here = True
                    break
            if not placed_here:
                SKIPPED.append(f"{district} (nothing fitted)")
                log(f"{district}: no block had room for a lane")
        log(f"{ring}: {sum(1 for d, _, _, _ in built if d in order)} lanes")

    batch.flush()
    log(f"lanes built: {len(built)}/{MAX_LANES} " +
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
