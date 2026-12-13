"""par_skate_bowls: Skate and BMX bowl plazas in ring 2 and ring 3 (job 379 of the office swarm).

SWARM.md job row 379, word for word:
"| 379 | `par_skate_bowls` | Skate and BMX bowl plazas in ring 2 and ring 3: concrete bowls and rails,
a cafe with a terrace, bleachers, string lights | `pskbx_` | `City/Paradise/SkateBowls` |  | open |"

Governing text (SWARM.md, "Ring 3 nights and more paradise (376-385, Dec 13)"): more of Ryan's utopia rule
("Dubai + Vegas + Miami + bougie Chicago + Rodeo Drive + Hawaii paradise ... loaded with places to
hang out"), in new places only. Additions only, your own prefix and folder, `city_clear.Clearance`
before every piece, stand on `clear.ground(x, y)` (and where that finds nothing or only water, skip
the spot and log it), invented names, no people, no real brands, no browns on furniture. Never build
on Ryan's tower or inside another job's footprint; skip and log instead. Jobs 379, 382 and 385 read
blocks and avenues from `outskirts_plan.py`. Every RULES.md pass holds (bug pass, cleanup pass,
photoreal bar, cross-check by another AI family).

City build-out rules (RULES.md): additions only, every spot checked clear with `Scripts/city_clear.py`,
scripts only, never move/replace/delete another job's actors. Look: modern Dubai-style downtown, whites,
light and mid greys, glass, brushed and dark metal, dark greys and blacks, no browns, real proportions,
invented names only.

Photoreal pass (job 534, Dec 13): the same plazas, held to the photo bar. Real project meshes replace the
engine-shape stand-ins wherever the kit has one (round planter, strap-leaf shrub, palm, bench slats); the bowl
wall is a smooth elliptical transition of rolled concrete slabs with real thickness instead of three stepped
rings; the square deck holes round the bowls are closed at the corners so no pit shows; the podium core now
reaches the ground (a negative height skipped it); the cafe has lit glass and interior pendants; sign
lettering is graphite, not brown; brass accents are brushed steel (no browns). Nothing moves: same plaza
sites, same bowl centres and rims, same cafe, course, bleachers and lights. Only pskbx_ actors are destroyed;
no other actor is touched.

What it builds (label prefix pskbx_, folder City/Paradise/SkateBowls; existing materials, project meshes and
engine shapes only, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to four skate/BMX bowl plazas: two in ring 2 (sports, gardens, techpark, wellness, oldtown tried
  in that order) and two in ring 3 (campus, market, music, resort, lakeside, fashion tried in that
  order), one plaza per district at most, on the first block whose centre fits a clear 56 x 40 m site
  (5 m+ inside the block line, flat traced ground, clear of buildings, clear of the River Walk
  keep-out, never in bay water).
- Each plaza is a raised concrete podium (the bowls cannot be dug: the landscape sheet would lid over
  anything below grade): a clad podium block with pilasters and a tile band, its deck about 3 m up,
  two access stairs with handrails, and a guard rail round the deck. On the deck: a big smooth
  concrete bowl (17 m across, 3 m deep, pool coping and a tile line, drain) and a smaller mini bowl,
  both opening through the deck; a street course (two ledges, two flat rails, a quarter pipe with
  platform and coping, a funbox, a manual pad); a cafe kiosk with a lit glass front, striped awning,
  stools and a roof sign plus a terrace with shared tables and parasols; bleachers with bench tops
  and a rear guard rail facing the main bowl; string lights between posts over the course and
  terrace; planters (two with palms), bins and bollard lights; and at grade by the main stair, a lit
  pylon sign with the plaza's invented name. Repeated parts are instanced (one ISM actor per part);
  lights cast no shadows. No people, no real brands.

Run in the live editor (PC session only, after the ring 2 / ring 3 districts it sits between):
    py "Scripts/par_skate_bowls.py"
Log: par_skate_bowls.txt next to this script. Safe to re-run: it destroys every pskbx_ actor first.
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

P = "pskbx_"
FOLDER = "City/Paradise/SkateBowls"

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
    "dark_metal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [PLZ + "M_PLZ_Steel", LX + "M_Lifex_BrushedSteel"],
    "glass": [SF + "M_SF_Glass", SF + "M_SF_GlassUpper"],
    "glass_lit": [SF + "M_SF_GlassUpper", SF + "M_SF_Glass"],
    "bench_slat": [PD + "M_ParkX_BenchSlat", LX + "M_Lifex_BrushedSteel"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm", SG + "M_SGN_GlowWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "glow_warm": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "glow_white": [SG + "M_SGN_GlowWhite"],
    "tile": [PLZ + "M_PLZ_White", SG + "M_SGN_GlowWhite"],
    "wire": [LX + "M_Lifex_Black"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_sage": [LX + "M_Lifex_UmbSage"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "fabric_red": [SF + "M_SF_AwningRed"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": [PD + "MI_ParkX_Leaf_lime"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_Shrub"],
    "bloom": [PD + "M_ParkX_Bloom"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "bottle": [SF + "M_SF_Glass", SF + "M_SF_Bottle"],
    "ball_cream": [LX + "M_Lifex_UmbCream"],
    "ball_navy": [LX + "M_Lifex_UmbNavy"],
}

# Existing project meshes this pass reuses instead of engine-shape stand-ins. Every path is under
# unreal/Content on this branch; sizes as the scripts that made them document.
MESH_PATHS = {
    "round_planter": LX + "SM_Lifex_RoundPlanter",    # foot z 0, rim top z 50, r 61 at scale 1
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",      # ~1 m strap-leaf shrub, pivot at the soil
    "palm": "/Game/Exterior/Props/SM_ext_palm",        # pivot at its foot; height read from its bounds
    "bench_seat": PD + "SM_ParkX_SlatSeat",            # 180 long (local Y), 9 wide, 4 thick, centre pivot
    "lamp_base": "/Game/Bay/LampsDetail/SM_LampX_Base",      # 90 x 90 plate, 16 thick, pivot at its bottom
    "lamp_foot": "/Game/Bay/LampsDetail/SM_LampX_Foot",      # cast flare, 34 tall, pivot at its bottom
    "lamp_pole": "/Game/Bay/LampsDetail/SM_LampX_Pole",      # 800 tall tapered, pivot at its bottom
    "lamp_collar": "/Game/Bay/LampsDetail/SM_LampX_Collar",  # 22 tall, pivot at its bottom
    "lamp_cap": "/Game/Bay/LampsDetail/SM_LampX_Cap",        # 6.8 tall, pivot at its bottom
    "stool": "/Game/FurnitureHQ/bsl_floor9/SM_f9_stool_back",  # faces +x at yaw 0, pivot at the floor
}
MS = {}
PALM_H = [470.0]

PARK_NAMES = ["Coping Stone Yard", "The Deep End", "Push & Carve", "Grindhouse Green",
              "The Concrete Wave", "Kickflip Court", "Axle & Anchor", "Switchback Park"]
CAFE_NAMES = ["The Grindhouse", "Coping Cafe", "Push Culture Coffee", "The Axle Room",
              "Wax & Wheels", "Bowlside Brews", "The Backside Bar", "Carve & Cup",
              "The Concrete Cup", "Tail Slide Tea"]
CAFE_STEMS = ["Alder", "Copper", "Ember", "Juniper", "Marlow", "Nettle", "Saffron",
              "Vellum", "Quince", "Halcyon", "Orchard", "Sable", "Wren", "Cinder"]
CAFE_TAILS = ["Grill", "Cart", "Ladle", "Oven", "Canteen", "Kitchen"]
AWNINGS = ["fabric_navy", "fabric_cream", "fabric_sage", "fabric_red"]

RING2_ORDER = ["sports", "gardens", "techpark", "wellness", "oldtown"]
RING3_ORDER = ["campus", "market", "music", "resort", "lakeside", "fashion"]
SITE_W, SITE_D = 5600.0, 4000.0   # one plaza's site, 56 x 40 m
FLAT_TOL = 200.0                  # max ground spread under a plaza (cm)
WATER_TOL = 5.0
MAX_PARKS = 4
MAX_LIGHTS = 30

# plaza layout, local coords (site centre 0, 0): main bowl, mini bowl, street course,
# bleachers, cafe kiosk, terrace, stairs. Bowl holes (half side) cut in the podium slabs.
MAIN_BOWL = (-1500.0, 650.0, 850.0, 300.0)    # cx, cy, top radius, depth
MINI_BOWL = (1400.0, 1100.0, 550.0, 180.0)
HOLE_PAD = 40.0                               # slab hole margin past the bowl rim
DECK_UP = 316.0                               # podium deck above site ground (main depth + 16 cm slab)
STAIR_RUN = 1300.0                           # southward apron reserved for stairs + landing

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


def mesh_size(path):
    sm = unreal.load_asset(path) if path else None
    if sm is None:
        return None
    bb = sm.get_bounding_box()
    return bb.max.x - bb.min.x, bb.max.y - bb.min.y, bb.max.z - bb.min.z


def load_meshes():
    """The project's real kit meshes this pass reuses, when they exist on main. A missing one
    leaves the hand-built fallback in place (never a crash)."""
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
            n = f"The {self.rng.choice(self.stems)} {self.rng.choice(CAFE_TAILS)}"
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
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent).
    mat None keeps the kit mesh's own material slots."""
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


NO_SHADOW = ("glow", "bulb", "glass", "wire", "bloom", "flower", "ball_", "tile",
             "lens", "lit", "candle", "uplight")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A plaza builds into its own Batch, merged only
    when the whole plaza succeeds. NOTE: box/cyl take centre + full sizes (unlike Frame,
    which takes z0..z1 heights)."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, zc, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, zc, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, zc, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, mesh, mk, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        """One instance of a real kit mesh (its own pivot, scale factors about it). mk None keeps the
        mesh's own material slots."""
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
            shadow = not any(w in f"{label} {mk or ''}" for w in NO_SHADOW)
            ism_actor(f"{label}_{mk or 'own'}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      M[mk] if mk is not None else None, ts, shadow)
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
def parasol(f, lx, ly, z0, h=240.0, mk="fabric_cream"):
    """A market parasol: a black pole, four sloped fabric panels and a steel finial."""
    f.cyl("par_pole", "black", lx, ly, z0, z0 + h, 2.5)
    for k in range(4):
        a = k * 90.0
        cx, cy = rel(lx, ly, a, 70.0, 0.0)
        # each panel a hair above the last: four coplanar panels flicker at the centre
        f.boxc("par_panel", mk, cx, cy, z0 + h - 8.0 + k * 0.12, 150.0, 200.0, 2.0, yaw=a, pitch=-12.0)
    f.cyl("par_finial", "steel", lx, ly, z0 + h, z0 + h + 14.0, 3.0)
    bump("parasols")


def planter(f, rng, lx, ly, z0):
    """A round stone planter: the lathe-turned kit pot when it loads (foot z 0, rim z 50, r 61),
    else stone drums; soil under the rim, a real strap-leaf shrub and a ring of flowers."""
    if "round_planter" in MS:
        rs = 0.9
        f.mesh("pl_body", "round_planter", "planter", lx, ly, z0, sx=rs, sy=rs, sz=rs)
        top = z0 + 50.0 * rs
        f.cyl("pl_soil", "soil", lx, ly, top - 6.0, top - 2.0, 46.0)
    else:
        f.cyl("pl_plinth", "stone", lx, ly, z0 - 2.0, z0 + 8.0, 44.0)
        f.cyl("pl_body", "planter", lx, ly, z0 + 8.0, z0 + 62.0, 38.0)
        f.cyl("pl_lip", "planter", lx, ly, z0 + 62.0, z0 + 70.0, 42.0)
        f.cyl("pl_soil", "soil", lx, ly, z0 + 70.0, z0 + 72.0, 34.0)
        top = z0 + 70.0
    if "shrub" in MS:
        f.mesh("pl_shrub", "shrub", None, lx, ly, top - 4.0, yaw=rng.uniform(0.0, 360.0), sx=0.62)
    else:
        f.ell("pl_shrub", "shrub", lx, ly, top + 30.0, 34.0, 34.0, 28.0)
    for k in range(6):
        x, y = rel(lx, ly, k * 60.0, 32.0, 0.0)
        f.ell("pl_flower", rng.choice(("flower_white", "flower_red", "flower_gold", "bloom")), x, y,
              top + 3.0, 7.0, 7.0, 5.0)
    bump("planters")


def palm_bed(f, rng, lx, ly, z0, h=520.0):
    """A palm in a big round planter with an uplight lens: the real palm mesh scaled to h above
    its foot when it loads, else a ringed trunk with a frond crown. Never a block."""
    rs = 1.15
    if "round_planter" in MS:
        f.mesh("pb_body", "round_planter", "planter", lx, ly, z0, sx=rs, sy=rs, sz=rs)
        top = z0 + 50.0 * rs
    else:
        f.cyl("pb_body", "planter", lx, ly, z0, z0 + 58.0, 70.0)
        f.cyl("pb_lip", "stone", lx, ly, z0 + 58.0, z0 + 64.0, 74.0)
        top = z0 + 64.0
    f.cyl("pb_soil", "soil", lx, ly, top - 6.0, top - 2.0, 58.0)
    if "palm" in MS:
        s = h / max(PALM_H[0], 1.0)
        f.mesh("pb_palm", "palm", None, lx, ly, top - 2.0, yaw=rng.uniform(0.0, 360.0), sx=s, sy=s, sz=s)
    else:
        f.cyl("pb_trunk", "planter", lx, ly, top, top + h - 60.0, 12.0)
        for k in range(9):
            a = k * 40.0 + rng.uniform(-8.0, 8.0)
            cx, cy = rel(lx, ly, a, 55.0, 0.0)
            f.boxc("pb_frond", "leaf", cx, cy, top + h - 30.0, 130.0, 22.0, 2.5, yaw=a, pitch=-18.0)
        f.ell("pb_crown", "leaf2", lx, ly, top + h, 28.0, 28.0, 20.0)
    f.cyl("pb_uplight", "black", lx + 32.0, ly, top - 2.0, top + 2.0, 7.0)
    f.cyl("pb_lens", "bulb_warm", lx + 32.0, ly, top + 2.0, top + 4.0, 5.0)
    bump("palm beds")


def bollard(f, lx, ly, z0):
    """A slim black path bollard with a steel band and a warm glowing head under a cap."""
    f.box("boll_base", "black", lx, ly, z0 - 1.0, z0 + 2.0, 18.0, 18.0)
    f.cyl("boll_pole", "black", lx, ly, z0, z0 + 66.0, 5.5)
    f.cyl("boll_band", "steel", lx, ly, z0 + 62.0, z0 + 68.0, 6.5)
    f.cyl("boll_glass", "bulb_warm", lx, ly, z0 + 67.5, z0 + 84.0, 5.0)
    f.cyl("boll_cap", "black", lx, ly, z0 + 83.5, z0 + 90.0, 7.0)
    bump("bollards")


def waste_bin(f, lx, ly, z0):
    """A dark-metal litter bin: a tapered body on feet, a steel band, a domed lid and a
    bag ring, beside the tables."""
    f.cyl("bin_body", "dark_metal", lx, ly, z0 + 4.0, z0 + 84.0, 26.0)
    f.cyl("bin_taper", "dark_metal", lx, ly, z0 + 84.0, z0 + 90.0, 24.0)
    f.cyl("bin_band", "steel", lx, ly, z0 + 70.0, z0 + 76.0, 27.0)
    f.cyl("bin_lid", "black", lx, ly, z0 + 90.0, z0 + 98.0, 29.0)
    f.ell("bin_dome", "black", lx, ly, z0 + 98.0, 29.0, 29.0, 6.0)
    f.box("bin_slot", "black", lx, ly + 27.0, z0 + 82.0, z0 + 88.0, 30.0, 3.0)
    for sx in (-1.0, 1.0):
        f.box("bin_foot", "black", lx + sx * 14.0, ly, z0, z0 + 4.0, 8.0, 8.0)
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
        b.cyl("fest_holder", "black", p[0], p[1], p[2] - 0.25, 3.5, 1.2)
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
        if "bench_seat" in MS:
            for sx in (-1.0, 1.0):
                tf.mesh("table_bench", "bench_seat", "bench_slat", sx * 85.0,
                        sy * (D / 2.0 + 32.0), 45.0, yaw=90.0, sx=3.0, sy=0.93)
        else:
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
        tf.cyl("table_umb_finial", "steel", 0.0, 0.0, H + 235.0, H + 247.0, 3.0)
    bump("shared tables")


# ------------------------------------------------------------------ the bowls
def bowl_rim_outer(rt):
    """Outer radius of a bowl's rim wall at the deck: the hole fill in podium() butts it."""
    return 0.45 * rt + 0.55 * rt * math.sin(math.radians(80.0)) + 22.0


def bowl(b, cx, cy, pz, Rt, depth, nseg, tag):
    """A skate bowl: a flat bottom with a drain, a smooth quarter-ellipse transition of
    rolled concrete slabs (real thickness, not stacked steps), a vertical rim wall and a
    steel coping ring proud of the deck. pz is the deck (podium top); the bowl descends
    depth below it into the square shaft left open in the podium slabs (see podium())."""
    Rb = Rt * 0.45
    zb = pz - depth
    nring = 10
    t = 22.0                       # slab thickness
    a_max = 80.0                   # transition stops just short of vertical; the rim wall finishes it
    for i in range(nring):
        a0, a1 = a_max * i / nring, a_max * (i + 1) / nring
        r0 = Rb + (Rt - Rb) * math.sin(math.radians(a0))
        z0 = zb + depth * (1.0 - math.cos(math.radians(a0)))
        r1 = Rb + (Rt - Rb) * math.sin(math.radians(a1))
        z1 = zb + depth * (1.0 - math.cos(math.radians(a1)))
        rm = (r0 + r1) / 2.0
        am = math.radians((a0 + a1) / 2.0)
        # tangent angle of the ellipse at the ring midpoint, from horizontal
        psi = math.degrees(math.atan2(depth * math.sin(am), (Rt - Rb) * math.cos(am)))
        ps = math.radians(psi)
        w = math.hypot(r1 - r0, z1 - z0) + 16.0     # chord plus overlap: joints stay closed
        # the slab's top face is tangent at the ellipse point (not at the chord midpoint, which
        # sits inside the curve): centre under that face so the face is the bowl
        ra = Rb + (Rt - Rb) * math.sin(am)
        za = zb + depth * (1.0 - math.cos(am))
        rs = ra + math.sin(ps) * t / 2.0
        zs = za - math.cos(ps) * t / 2.0
        for k in range(nseg):
            th = 2.0 * math.pi * k / nseg
            lt = 2.0 * rm * math.tan(math.pi / nseg) * 1.18
            b.box(f"{tag}_wall", "concrete", cx + rs * math.cos(th), cy + rs * math.sin(th),
                  zs, lt, w, t, yaw=math.degrees(th) + 90.0, roll=-psi)
    # vertical rim wall from the transition up to the deck
    r_top = Rb + (Rt - Rb) * math.sin(math.radians(a_max))
    z_top = zb + depth * (1.0 - math.cos(math.radians(a_max)))
    h = pz - z_top
    if h > 1.0:
        for k in range(nseg):
            th = 2.0 * math.pi * k / nseg
            lt = 2.0 * (r_top + 11.0) * math.tan(math.pi / nseg) * 1.18
            b.box(f"{tag}_rim", "concrete", cx + (r_top + 11.0) * math.cos(th),
                  cy + (r_top + 11.0) * math.sin(th), z_top + h / 2.0, lt, 22.0, h,
                  yaw=math.degrees(th) + 90.0)
    # flat bottom, drain and grate
    b.cyl(f"{tag}_floor", "concrete", cx, cy, zb - 7.0, 14.0, Rb + 15.0)
    b.cyl(f"{tag}_drain", "dark_metal", cx, cy, zb + 0.5, 2.0, 26.0)
    b.cyl(f"{tag}_drain_rim", "steel", cx, cy, zb + 1.5, 1.0, 30.0)
    for i in range(4):
        b.box(f"{tag}_drain_slot", "black", cx, cy, zb + 1.7, 46.0, 3.0, 0.6, yaw=i * 45.0)
    # pale tile band on the inside of the rim, under the coping
    Lt_tile = 2.0 * (r_top - 0.4) * math.tan(math.pi / nseg) * 1.15
    for k in range(nseg):
        th = 2.0 * math.pi * k / nseg
        b.box(f"{tag}_tile", "tile", cx + (r_top - 0.4) * math.cos(th),
              cy + (r_top - 0.4) * math.sin(th), pz - 14.0, Lt_tile, 1.0, 12.0,
              yaw=math.degrees(th) + 90.0)
    # steel coping: a wide lower ring and a narrower rounded cap proud of the deck
    Rc = Rt + 4.0
    Lc = 2.0 * Rc * math.tan(math.pi / nseg) * 1.12
    for k in range(nseg):
        th = 2.0 * math.pi * k / nseg
        px, py = cx + Rc * math.cos(th), cy + Rc * math.sin(th)
        b.box(f"{tag}_coping", "steel", px, py, pz + 2.0, Lc, 34.0, 12.0,
              math.degrees(th) + 90.0)
        b.box(f"{tag}_coping_cap", "steel", px, py, pz + 10.0, Lc * 0.98, 24.0, 6.0,
              math.degrees(th) + 90.0)
    bump("bowls")


# ------------------------------------------------------------------ street course
def ledge(f, lx, ly, z0, yaw=0.0, length=420.0):
    """A skateable concrete ledge: a low block with steel edge angles on both top edges."""
    lf = f.sub(lx, ly, yaw, z0)
    W, H = 70.0, 45.0
    lf.box("ldg_body", "concrete", 0.0, 0.0, -2.0, H, length, W)
    lf.box("ldg_cap", "concrete", 0.0, 0.0, H, H + 2.0, length, W)
    for sy in (-1.0, 1.0):
        lf.box("ldg_edge", "steel", 0.0, sy * (W / 2.0 - 2.0), H - 1.0, H + 2.0, length, 4.0)
    bump("ledges")


def flat_rail(f, lx, ly, z0, yaw=0.0, length=400.0):
    """A flat skate rail: a square steel tube at shin height on three posts with feet."""
    rf = f.sub(lx, ly, yaw, z0)
    H = 35.0
    rf.box("rail_bar", "steel", 0.0, 0.0, H - 4.0, H + 4.0, length, 8.0)
    for px in (-length / 2.0 + 20.0, 0.0, length / 2.0 - 20.0):
        rf.box("rail_post", "steel", px, 0.0, -2.0, H - 4.0, 6.0, 6.0)
        rf.box("rail_foot", "dark_metal", px, 0.0, -2.0, 2.0, 30.0, 30.0)
    bump("flat rails")


def manual_pad(f, lx, ly, z0, yaw=0.0):
    """A low manual pad: a flat concrete slab with a steel edge, barely off the deck."""
    mf = f.sub(lx, ly, yaw, z0)
    mf.box("man_slab", "concrete", 0.0, 0.0, -2.0, 13.0, 300.0, 150.0)
    mf.box("man_edge", "steel", 0.0, 73.0, 11.0, 14.0, 300.0, 4.0)
    bump("manual pads")


def steps_under_slab(f, x0, x1, nsteps, surf, yc, thick, zbase, label):
    """Stepped concrete cheeks under a sloped riding surface: each step is a box from
    zbase up to 8 cm under the surface at its low edge, so the slab never floats and no
    cheek ever pokes through. surf(x) is the surface centre height at local x."""
    for j in range(nsteps):
        xj0 = x0 + (x1 - x0) * j / nsteps
        xj1 = x0 + (x1 - x0) * (j + 1) / nsteps
        top = min(surf(xj0), surf(xj1)) - 10.0
        if top - zbase < 0.5:
            continue
        f.box(label, "concrete", (xj0 + xj1) / 2.0, yc, zbase, top, xj1 - xj0 + 4.0, thick)


def quarterpipe(f, lx, ly, z0, yaw=0.0, width=600.0):
    """A quarter pipe: a sloped concrete transition (positive pitch lowers local +x, so
    the low edge is at local +x) rising to a platform with a steel coping along the lip,
    stepped concrete cheeks closing the sides."""
    qf = f.sub(lx, ly, yaw, z0)
    H, RUN = 150.0, 300.0
    ramp_len = math.hypot(RUN, H)
    ang = math.degrees(math.atan2(H, RUN))
    # platform behind the lip (local -x), ramp descending toward local +x
    qf.box("qp_plat", "concrete", -150.0, 0.0, -2.0, H, 220.0, width)
    qf.box("qp_plat_cap", "concrete", -150.0, 0.0, H, H + 4.0, 220.0, width)
    qf.box("qp_ramp", "concrete", 110.0, 0.0, 65.0, 81.0, ramp_len, width, pitch=ang)
    # the ramp's top edge meets the platform cap face; the coping covers the seam
    qf.box("qp_cope", "steel", -40.0, 0.0, H - 4.0, H + 8.0, 10.0, width + 32.0)
    surf = lambda x: 73.0 - 0.5 * (x - 110.0)   # ramp surface centre height at local x
    for sy in (-1.0, 1.0):
        steps_under_slab(qf, -40.0, 260.0, 6, surf, sy * (width / 2.0 + 4.0), 16.0, -2.0,
                         "qp_cheek")
    bump("quarter pipes")


def funbox(f, lx, ly, z0, yaw=0.0):
    """A funbox: a centre platform with a ramp each side, a steel edge on each lip and
    stepped concrete cheeks closing the ramp sides."""
    ff = f.sub(lx, ly, yaw, z0)
    H = 60.0
    ang = math.degrees(math.atan2(66.0, 198.0))
    ff.box("fb_plat", "concrete", 0.0, 0.0, -2.0, H, 240.0, 240.0)
    ff.box("fb_cap", "concrete", 0.0, 0.0, H, H + 2.0, 240.0, 240.0)
    for sx in (-1.0, 1.0):
        # the slab is symmetric about its centre, so yaw 180 + pitch still drops the
        # outer edge: the top edge lands flush on the platform face, the foot embeds
        ff.box("fb_ramp", "concrete", sx * 219.0, 0.0, 21.0, 37.0, 208.7, 240.0,
               yaw=(0.0 if sx > 0 else 180.0), pitch=ang)
        ff.box("fb_edge", "steel", sx * 120.0, 0.0, H - 1.0, H + 2.0, 8.0, 244.0)
        surf = lambda x, s=sx: 29.0 + (219.0 - abs(x)) / 3.0 if s * x > 0 else 29.0
        for sy in (-1.0, 1.0):
            steps_under_slab(ff, sx * 120.0, sx * 300.0, 6, surf, sy * 124.0, 16.0, -2.0,
                             "fb_cheek")
    bump("funboxes")


# ------------------------------------------------------------------ cafe, bleachers, stairs, sign
def cafe(f, lx, ly, z0, name, awning):
    """A skate cafe kiosk: plinth, walled back with a lit glass serving front and a glass entry
    door, counter with stools and pendants, striped awning, menu board, roof plant, fascia name
    and a warm light. The serving front faces local -y (the terrace)."""
    kf = f.sub(lx, ly, 0.0, z0)
    kf.box("cafe_slab", "concrete", 0.0, 0.0, -2.0, 12.0, 540.0, 460.0)
    kf.box("cafe_back", "stone_white", 0.0, 190.0, 12.0, 252.0, 520.0, 60.0)
    kf.box("cafe_side", "stone_white", -245.0, 0.0, 12.0, 252.0, 30.0, 380.0)
    # east wall split round a glass entry door (y 30..130)
    for ya, yb in ((-190.0, 30.0), (130.0, 190.0)):
        kf.box("cafe_side", "stone_white", 245.0, (ya + yb) / 2.0, 12.0, 252.0, 30.0, yb - ya)
    kf.box("cafe_door_head", "stone_white", 245.0, 80.0, 216.0, 252.0, 30.0, 100.0)
    for yy in (30.0, 130.0):
        kf.box("cafe_door_jamb", "black", 245.0, yy, 12.0, 216.0, 34.0, 6.0)
    kf.box("cafe_door", "glass_lit", 247.0, 80.0, 14.0, 216.0, 3.0, 94.0)
    kf.box("cafe_door_stile", "black", 247.0, 80.0, 14.0, 212.0, 4.0, 6.0)
    kf.box("cafe_door_bar", "steel", 250.0, 80.0, 100.0, 106.0, 4.0, 76.0)
    kf.box("cafe_door_kick", "black", 248.0, 80.0, 14.0, 30.0, 2.0, 94.0)
    kf.box("cafe_door_step", "pave", 276.0, 80.0, -2.0, 8.0, 62.0, 100.0)
    # counter and the lit glass serving front above it
    kf.box("cafe_counter", "concrete", 0.0, -170.0, 12.0, 102.0, 420.0, 50.0)
    kf.box("cafe_counter_top", "steel", 0.0, -170.0, 102.0, 108.0, 440.0, 70.0)
    kf.box("cafe_glass", "glass", 0.0, -186.0, 130.0, 210.0, 400.0, 4.0)
    kf.box("cafe_sill", "black", 0.0, -186.0, 122.0, 130.0, 410.0, 10.0)
    kf.box("cafe_head", "black", 0.0, -186.0, 210.0, 218.0, 410.0, 10.0)
    for sx in (-150.0, -50.0, 50.0, 150.0):
        kf.box("cafe_mull", "black", sx, -186.0, 130.0, 210.0, 6.0, 6.0)
    # warm interior cove, pendants over the counter, machines and the back-bar shelves
    kf.box("cafe_int_glow", "glow_warm", 0.0, 120.0, 236.0, 240.0, 360.0, 6.0)
    for px in (-140.0, 0.0, 140.0):
        kf.cyl("cafe_pend_cord", "black", px, -120.0, 228.0, 252.0, 0.5)
        kf.cyl("cafe_pend_shade", "black", px, -120.0, 212.0, 228.0, 9.0)
        kf.ell("cafe_pend_bulb", "bulb_warm", px, -120.0, 208.0, 4.0, 4.0, 4.0)
    kf.box("cafe_machine", "steel", -120.0, -170.0, 108.0, 160.0, 70.0, 52.0)
    kf.box("cafe_grinder", "black", 120.0, -160.0, 108.0, 135.0, 24.0, 27.0)
    for sz in (140.0, 180.0):
        kf.box("cafe_shelf", "dark_metal", 0.0, 155.0, sz, sz + 4.0, 300.0, 24.0)
        for i in range(6):
            kf.cyl("cafe_bottle", "bottle", -125.0 + i * 50.0, 155.0, sz + 4.0, sz + 28.0, 4.5)
    # roof slab with overhang, fascia board and the lit name facing the terrace (-y)
    kf.box("cafe_roof", "dark_metal", 0.0, 0.0, 252.0, 266.0, 580.0, 500.0)
    kf.box("cafe_fascia", "black", 0.0, -245.0, 216.0, 252.0, 580.0, 10.0)
    kf.box("cafe_fascia_face", "glow_warm", 0.0, -250.5, 222.0, 246.0, 1.0, 560.0)
    kf.text("cafe_name", name, 0.0, -252.0, 234.0, 20.0, (24, 24, 26), yaw=270.0)
    # striped awning sloping down and out from the fascia (positive roll raises local
    # +y, so the wall edge stays high and the outer edge falls)
    for i in range(5):
        mk = awning if i % 2 == 0 else "fabric_cream"
        kf.boxc("cafe_awning", mk, -184.0 + i * 92.0, -335.0, 232.0, 90.0, 170.0, 2.0, roll=12.0)
    kf.box("cafe_valance", awning, 0.0, -418.0, 208.0, 220.0, 460.0, 2.0)
    for i in range(6):
        kf.ell("cafe_bulb", "bulb_warm", -190.0 + i * 76.0, -410.0, 206.0, 3.0, 3.0, 4.0)
    # menu board on the east wall, stools at the counter, roof plant, one warm light
    kf.box("cafe_menu", "black", 262.0, -80.0, 120.0, 210.0, 4.0, 120.0)
    for i in range(4):
        kf.box("cafe_menu_line", "glow_white", 264.5, -80.0, 188.0 - i * 20.0, 191.0 - i * 20.0,
               1.0, 90.0)
    for sx in (-140.0, 0.0, 140.0):
        if "stool" in MS:
            kf.mesh("cafe_stool", "stool", None, sx, -260.0, 0.0, yaw=90.0)
        else:
            kf.cyl("cafe_stool_top", "steel", sx, -260.0, 58.0, 63.0, 16.0)
            kf.cyl("cafe_stool_stem", "black", sx, -260.0, -2.0, 58.0, 3.0)
            kf.cyl("cafe_stool_foot", "black", sx, -260.0, -2.0, 1.0, 11.0)
    kf.box("cafe_vent", "steel", -120.0, 80.0, 266.0, 292.0, 44.0, 44.0)
    kf.box("cafe_ac", "steel", 60.0, 60.0, 266.0, 290.0, 70.0, 54.0)
    kf.light("cafe_light", 0.0, -300.0, 240.0, 220.0, 700.0, (255, 200, 140))
    bump("cafes")


def bleachers(f, lx, ly, z0, yaw=0.0, width=1200.0):
    """Bleachers facing local +y: four concrete tiers with real bench slats and a rear
    guard rail of dark posts (standing on the deck) and a steel top rail."""
    bf = f.sub(lx, ly, yaw, z0)
    for i in range(4):
        y0, y1 = -95.0 * (i + 1), -95.0 * i
        top = 48.0 * (i + 1)
        bf.box("bl_tier", "concrete", 0.0, (y0 + y1) / 2.0, -2.0, top, width, 95.0)
        if "bench_seat" in MS:
            n = max(1, int((width - 80.0) // 180.0))
            span = (width - 80.0) / n
            for k in range(n):
                bf.mesh("bl_bench", "bench_seat", "bench_slat", -span * (n - 1) / 2.0 + k * span,
                        y0 + 20.0, top + 2.0, yaw=90.0, sx=3.0)
        else:
            bf.box("bl_bench", "stone_white", 0.0, y0 + 20.0, top, top + 6.0, width - 20.0, 40.0)
    top = 48.0 * 4
    for k in range(7):
        px = -width / 2.0 + 40.0 + k * ((width - 80.0) / 6.0)
        bf.box("bl_rail_post", "dark_metal", px, -395.0, -2.0, top + 108.0, 8.0, 8.0)
    bf.box("bl_rail_top", "steel", 0.0, -395.0, top + 104.0, top + 112.0, width, 10.0)
    bump("bleachers")


def _stair_rail_seg(sf, px, ya, za, yb, zb):
    """One sloped handrail segment between (ya, za) and (yb, zb) with no posts (posts
    go up once per joint, since segments share joints). The rail runs along local y:
    yaw 270 turns local +x onto -y (downhill) and positive pitch drops it toward the
    downhill end."""
    ln = math.hypot(yb - ya, zb - za)
    if ln < 0.5:
        return
    yc, zc = (ya + yb) / 2.0, (za + zb) / 2.0
    ang = math.degrees(math.atan2(za - zb, ya - yb))
    sf.boxc("st_rail", "steel", px, yc, zc, ln + 20.0, 8.0, 8.0, yaw=270.0, pitch=ang)


def pylon(f, lx, ly, z0, park_name, yaw=0.0):
    """A lit pylon sign: two posts on base plates and a framed board glowing on both faces.
    yaw faces it at the street."""
    sf = f.sub(lx, ly, yaw, z0)
    for sy in (-110.0, 110.0):
        sf.box("py_base", "dark_metal", 0.0, sy, -4.0, 4.0, 26.0, 26.0)
        sf.box("py_post", "black", 0.0, sy, -220.0, 209.0, 8.0, 8.0)
    sf.box("py_board", "black", 0.0, 0.0, 208.0, 262.0, 10.0, 250.0)
    sf.box("py_trim", "steel", 0.0, 0.0, 262.0, 268.0, 14.0, 258.0)
    for sx in (-1.0, 1.0):
        sf.box("py_face", "glow_warm", sx * 5.4, 0.0, 214.0, 256.0, 1.0, 238.0)
        sf.text("py_name", park_name, sx * 7.0, 0.0, 235.0, 16.0, (24, 24, 26),
                yaw=0.0 if sx > 0 else 180.0)
    bump("pylon signs")


# ------------------------------------------------------------------ podium + plaza
def hole_corners(b, cx, cy, h, R, deck, nseg=16, over=1.8):
    """Pave a square hole (half side h) round a circle of radius R < h: a fan of boxes
    tangent to the circle covers the whole corner region (the inner faces sit under the
    bowl coping), so no pit shows between a round bowl and its square shaft. The fan is
    1 cm under the deck top, so where it runs on under the surrounding deck it is hidden."""
    if R >= h:
        return
    reach = h * math.sqrt(2.0) - R + 30.0
    for q in range(4):
        for k in range(nseg):
            th = math.radians(90.0 * q + (k + 0.5) * 90.0 / nseg)
            w = 2.0 * over * R * math.tan(math.radians(45.0 / nseg))
            rmid = R + reach / 2.0
            b.box("pod_hole_fill", "pave", cx + rmid * math.cos(th), cy + rmid * math.sin(th),
                  deck - 9.0, w, reach, 16.0, yaw=math.degrees(th) + 90.0)
    bump("hole corner fills")


def podium(b, cx, cy, gz, hw, hd, holes, deck, base=None):
    """The raised podium the plaza stands on: a bottom slab on the ground, a solid core
    from the lowest ground to the deck with square shafts left open round the bowls, a
    deck slab with the same holes closed at the corners, a kerb ring and grass apron at
    grade, pilaster cladding and a tile band outside, and a guard rail round the deck
    (stair heads stay open). deck is the podium top z; base is the lowest ground under it."""
    base = gz if base is None else base
    x0, x1, y0, y1 = cx - hw, cx + hw, cy - hd, cy + hd
    gx, gd = hw + 300.0, hd + 300.0                      # grass apron past the kerb
    b.box("grass_soil", "soil", cx, cy, base - 17.0, 2 * gx, 2 * gd, 46.0)
    b.box("grass_top", "grass", cx, cy, base + 3.0, 2 * gx, 2 * gd, 18.0)
    b.box("pod_foot", "soil", cx, cy, base - 15.0, 2 * hw, 2 * hd, 50.0)
    # core and deck tiles: split the slabs on the hole edges so the bowls open through
    xs = sorted(set([x0, x1] + [h[0] for h in holes] + [h[1] for h in holes]))
    ys = sorted(set([y0, y1] + [h[2] for h in holes] + [h[3] for h in holes]))
    core_z0, core_z1 = base - 10.0, deck - 16.0
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            tx0, tx1, ty0, ty1 = xs[i], xs[i + 1], ys[j], ys[j + 1]
            if tx1 - tx0 < 0.5 or ty1 - ty0 < 0.5:
                continue
            midx, midy = (tx0 + tx1) / 2.0, (ty0 + ty1) / 2.0
            if any(h[0] <= midx <= h[1] and h[2] <= midy <= h[3] for h in holes):
                continue
            b.box("pod_core", "concrete", midx, midy, (core_z0 + core_z1) / 2.0,
                  tx1 - tx0, ty1 - ty0, core_z1 - core_z0)
            b.box("pod_deck", "pave", midx, midy, deck - 8.0, tx1 - tx0, ty1 - ty0, 16.0)
    # close the corners of each square shaft round the round bowl (no open pit at the corners)
    for h in holes:
        hole_corners(b, (h[0] + h[1]) / 2.0, (h[2] + h[3]) / 2.0, (h[1] - h[0]) / 2.0, h[4], deck)
    # kerb ring at the podium foot
    b.box("kerb_n", "kerb", cx, y1 - 15.0, base + 0.5, 2 * hw, 30.0, 81.0)
    b.box("kerb_s", "kerb", cx, y0 + 15.0, base + 0.5, 2 * hw, 30.0, 81.0)
    b.box("kerb_e", "kerb", x1 - 15.0, cy, base + 0.5, 30.0, 2 * hd, 81.0)
    b.box("kerb_w", "kerb", x0 + 15.0, cy, base + 0.5, 30.0, 2 * hd, 81.0)
    # pilaster cladding on the podium faces, with a tile band and a dark base
    for x in frange(x0 + 200.0, x1 - 100.0, 400.0):
        for yy in (y0, y1):
            b.box("pod_pil", "stone", x, yy, (base - 40.0 + deck - 16.0) / 2.0, 60.0, 20.0,
                  deck - 16.0 - (base - 40.0))
    for y in frange(y0 + 200.0, y1 - 100.0, 400.0):
        for xx in (x0, x1):
            b.box("pod_pil", "stone", xx, y, (base - 40.0 + deck - 16.0) / 2.0, 20.0, 60.0,
                  deck - 16.0 - (base - 40.0))
    b.box("pod_band_n", "tile", cx, y1, deck - 60.0, 2 * hw, 2.0, 24.0)
    b.box("pod_band_s", "tile", cx, y0, deck - 60.0, 2 * hw, 2.0, 24.0)
    b.box("pod_band_e", "tile", x1, cy, deck - 60.0, 2.0, 2 * hd, 24.0)
    b.box("pod_band_w", "tile", x0, cy, deck - 60.0, 2.0, 2 * hd, 24.0)
    return deck


def frange(a, b, step):
    """Float range for pilaster spacing."""
    out = []
    x = a
    while x <= b + 0.01:
        out.append(x)
        x += step
    return out


def guard_rail(b, cx, cy, hw, hd, deck, gaps):
    """A 110 cm guard rail round the deck edge: dark posts, a steel top rail and a mid
    rail. gaps are (x0, x1) stair-head openings on the south edge, in world x."""
    inset = 30.0
    x0, x1, y0, y1 = cx - hw + inset, cx + hw - inset, cy - hd + inset, cy + hd - inset
    # posts and rails along each edge; the south edge skips the stair gaps
    xs = frange(x0, x1, 200.0)
    ys = frange(y0, y1, 200.0)
    for px in xs:
        b.box("gr_post_n", "dark_metal", px, y1, deck + 55.0, 8.0, 8.0, 110.0)
    for py in ys:
        b.box("gr_post_e", "dark_metal", x1, py, deck + 55.0, 8.0, 8.0, 110.0)
        b.box("gr_post_w", "dark_metal", x0, py, deck + 55.0, 8.0, 8.0, 110.0)
    for px in xs:
        if any(g[0] - 60.0 <= px <= g[1] + 60.0 for g in gaps):
            continue
        b.box("gr_post_s", "dark_metal", px, y0, deck + 55.0, 8.0, 8.0, 110.0)
    b.box("gr_top_n", "steel", cx, y1, deck + 108.0, x1 - x0, 10.0, 8.0)
    b.box("gr_mid_n", "steel", cx, y1, deck + 60.0, x1 - x0, 6.0, 6.0)
    b.box("gr_top_e", "steel", x1, cy, deck + 108.0, 10.0, y1 - y0, 8.0)
    b.box("gr_mid_e", "steel", x1, cy, deck + 60.0, 6.0, y1 - y0, 6.0)
    b.box("gr_top_w", "steel", x0, cy, deck + 108.0, 10.0, y1 - y0, 8.0)
    b.box("gr_mid_w", "steel", x0, cy, deck + 60.0, 6.0, y1 - y0, 6.0)
    # south edge rails in runs between the gaps
    edges = sorted([x0] + [v for g in gaps for v in g] + [x1])
    for a, c in zip(edges[0::2], edges[1::2]):
        if c - a < 0.5:
            continue
        b.box("gr_top_s", "steel", (a + c) / 2.0, y0, deck + 108.0, c - a, 10.0, 8.0)
        b.box("gr_mid_s", "steel", (a + c) / 2.0, y0, deck + 60.0, c - a, 6.0, 6.0)
    bump("guard rails")


def build_plaza(b, cx, cy, pz, park_name, cafe_name, awning, rng, zfoot1, zfoot2):
    """Everything on the podium deck (axis-aligned frame, centre cx, cy, deck top pz),
    plus the stairs and pylon at grade. pz is the deck the pieces stand on."""
    f = Frame(b, cx, cy, pz, 0.0)
    mcout, mcout_y = cx + MAIN_BOWL[0], cy + MAIN_BOWL[1]
    ncout, ncout_y = cx + MINI_BOWL[0], cy + MINI_BOWL[1]
    bowl(b, mcout, mcout_y, pz, MAIN_BOWL[2], MAIN_BOWL[3], 24, "bowl_main")
    bowl(b, ncout, ncout_y, pz, MINI_BOWL[2], MINI_BOWL[3], 16, "bowl_mini")
    # bleachers south of the main bowl, facing it (+y)
    bleachers(f, -1500.0, -260.0, 0.0, yaw=0.0, width=1300.0)
    # street course on the east half: ledges, rails, quarter pipe, funbox, manual pad
    ledge(f, 700.0, -600.0, 0.0, yaw=0.0)
    ledge(f, 700.0, -1100.0, 0.0, yaw=90.0)
    flat_rail(f, 1500.0, -600.0, 0.0, yaw=0.0)
    flat_rail(f, 1500.0, -1100.0, 0.0, yaw=90.0)
    manual_pad(f, 2200.0, -600.0, 0.0, yaw=0.0)
    funbox(f, 1100.0, 100.0, 0.0, yaw=0.0)
    quarterpipe(f, 2450.0, 300.0, 0.0, yaw=180.0, width=600.0)
    # cafe kiosk in the south-east, terrace with shared tables facing it
    cafe(f, 2050.0, -1500.0, 0.0, cafe_name, awning)
    long_table(f, 900.0, -1620.0, 0.0, yaw=0.0, umbrella=True)
    long_table(f, 200.0, -1620.0, 0.0, yaw=0.0, umbrella=(rng.random() < 0.5))
    parasol(f, 1400.0, -1620.0, 0.0, mk="fabric_sage")
    # string lights over the course and the terrace
    posts = []
    real_post = all(k in MS for k in ("lamp_base", "lamp_foot", "lamp_pole", "lamp_collar", "lamp_cap"))
    post_top = 4480.0 if real_post else 460.0
    for px, py in ((300.0, -200.0), (1500.0, -200.0), (2500.0, -200.0),
                   (300.0, -1400.0), (1500.0, -1400.0), (2500.0, -1100.0)):
        if real_post:
            f.mesh("fest_base", "lamp_base", "black", px, py, 0.0)
            f.mesh("fest_foot", "lamp_foot", "black", px, py, 16.0)
            f.mesh("fest_pole", "lamp_pole", "black", px, py, 50.0, sz=5.55)
            f.mesh("fest_collar", "lamp_collar", "black", px, py, 4490.0)
            f.mesh("fest_cap", "lamp_cap", "black", px, py, 4512.0)
            f.ell("fest_finial", "steel", px, py, 4524.0, 4.0, 4.0, 6.0)
        else:
            f.cyl("fest_post", "black", px, py, -2.0, 460.0, 3.5)
            f.cyl("fest_cap", "steel", px, py, 456.0, 462.0, 5.0)
            f.ell("fest_finial", "steel", px, py, 468.0, 4.0, 4.0, 6.0)
        posts.append((cx + px, cy + py, pz + post_top))
    bump("festoon posts", 6)
    festoon(b, posts[0][0], posts[0][1], posts[0][2], posts[1][0], posts[1][1], posts[1][2])
    festoon(b, posts[1][0], posts[1][1], posts[1][2], posts[2][0], posts[2][1], posts[2][2])
    festoon(b, posts[3][0], posts[3][1], posts[3][2], posts[4][0], posts[4][1], posts[4][2])
    festoon(b, posts[4][0], posts[4][1], posts[4][2], posts[5][0], posts[5][1], posts[5][2])
    # planting, bins and bollards on the deck
    for px, py in ((-2620.0, 1820.0), (2620.0, 1820.0), (-2620.0, -1820.0), (-1200.0, -1820.0)):
        if py > 0.0:
            palm_bed(f, rng, px, py, 0.0)
        else:
            planter(f, rng, px, py, 0.0)
    waste_bin(f, 500.0, -1500.0, 0.0)
    waste_bin(f, 1700.0, -1200.0, 0.0)
    # stairs down at grade (foot heights sampled per site) and the deck guard rail
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    stairs_at(b, cx - 1500.0, cy - hd, pz, 360.0, zfoot1)
    stairs_at(b, cx + 1500.0, cy - hd, pz, 300.0, zfoot2)
    guard_rail(b, cx, cy, hw, hd, pz, [(cx - 1680.0, cx - 1320.0), (cx + 1350.0, cx + 1650.0)])
    b.light("plaza_light", cx + 1100.0, cy - 600.0, pz + 300.0, 220.0, 1400.0, (255, 205, 150))


def stairs_at(b, wx, wy_edge, ztop, width, zfoot):
    """One stair at world (wx, deck south edge wy_edge), running south (local -y) down
    to the sampled foot height zfoot: solid stepped treads, stepped parapet walls both
    sides and sloped steel handrails. The riser count keeps each riser near 17 cm."""
    sf = Frame(b, wx, wy_edge, 0.0, 0.0)
    n = max(8, int(round((ztop - zfoot) / 17.0)))
    rise = (ztop - zfoot) / n
    run = 32.0
    for j in range(n):
        top = ztop - rise * j
        # full-height tread slabs overlapping the one below: a solid staircase mass
        # (hollow slabs would leave an open wedge visible from the sides)
        sf.box("st_tread", "concrete", 0.0, -j * run - run / 2.0, zfoot - 64.0, top, width,
               run + 2.0)
        sf.box("st_nose", "dark_metal", 0.0, -j * run - run + 3.0, top - 1.5, top, width, 6.0)
    for sx in (-1.0, 1.0):
        px = sx * (width / 2.0 + 8.0)
        for j in range(n):
            top = ztop - rise * j
            sf.box("st_para", "concrete", px, -j * run - run / 2.0, top - 130.0, top + 42.0,
                   16.0, run + 2.0)
        # entry pier under the head parapet: the first parapet would hang in air
        # south of the podium face, so it bears on a pier sunk past the foot ground
        sf.box("st_pier", "concrete", px, -16.0, zfoot - 260.0, ztop + 42.0, 120.0, 48.0)
        # handrail joints (one post each: segments share joints, so posts go up once)
        joints = [(-j * run, ztop - rise * j + 100.0) for j in range(0, n, 3)]
        if joints[-1][0] > -n * run + 0.5:
            joints.append((-n * run, zfoot + 100.0))
        for (ya, za), (yb, zb) in zip(joints, joints[1:]):
            _stair_rail_seg(sf, px, ya, za, yb, zb)
        for yy, zz in joints:
            sf.box("st_rail_post", "dark_metal", px, yy, zz - 100.0, zz, 6.0, 6.0)
    # landing pad at the foot, top a few cm proud of the sampled ground
    sf.box("st_land", "pave", 0.0, -n * run - 60.0, zfoot - 64.0, zfoot + 6.0, width + 120.0,
           160.0)
    bump("stairs")


def try_block(b, clear, block, district, park_name, cafe_name, awning, rng):
    """Try the block's centre as a plaza site. Returns the plaza centre or None."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    if (cx - hw < x0 + 500.0 or cx + hw > x1 - 500.0
            or cy - hd < y0 + 500.0 or cy + hd > y1 - 500.0):
        return None
    if cy - hd - STAIR_RUN < y0 + 500.0:
        log(f"skip {block} ({district}): no room for the stair run south of the site")
        return None
    for qx, qy in ((cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd),
                    (cx + hw, cy + hd), (cx, cy),
                    (cx - 1500.0, cy - hd - 700.0),
                    (cx + 1500.0, cy - hd - 700.0)):
        if keepout(qx, qy):
            log(f"skip {block} ({district}): inside the River Walk keep-out")
            return None
    pts = [(cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd), (cx + hw, cy + hd),
           (cx, cy), (cx - hw, cy), (cx + hw, cy), (cx, cy - hd), (cx, cy + hd),
           (cx - 1500.0, cy - hd - 700.0),
           (cx + 1500.0, cy - hd - 700.0)]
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
    zlo = min(zs)
    deck = gz + DECK_UP
    gx = hw + 300.0
    y_lo, y_hi = cy - hd - STAIR_RUN, cy + hd + 300.0
    if not clear.is_clear(cx - gx, cx + gx, y_lo, y_hi, gz - 300.0, deck + 900.0,
                           what=f"plaza {block} ({district})"):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        holes = []
        for bx, by, rt, _dp in (MAIN_BOWL, MINI_BOWL):
            hx, hy = cx + bx, cy + by
            holes.append((hx - rt - HOLE_PAD, hx + rt + HOLE_PAD,
                          hy - rt - HOLE_PAD, hy + rt + HOLE_PAD, bowl_rim_outer(rt)))
        podium(local, cx, cy, gz, hw, hd, holes, deck, base=zlo)
        # stair feet and grade dressing spots: sampled ground each (stairs reject the
        # block on no land; dressing pieces are skipped individually)
        zfoot = {}
        for key, qx, qy in (("s1", cx - 1500.0, cy - hd - 700.0),
                            ("s2", cx + 1500.0, cy - hd - 700.0),
                            ("py", cx, cy - hd - 480.0),
                            ("pl1", cx - 450.0, cy - hd - 480.0),
                            ("pl2", cx + 450.0, cy - hd - 480.0)):
            if keepout(qx, qy):
                log(f"skip {block} ({district}): grade spot in the River Walk keep-out")
                return None
            z = land(clear, qx, qy)
            if z is None and key in ("s1", "s2"):
                log(f"skip {block} ({district}): stair foot has no land")
                return None
            zfoot[key] = z
        build_plaza(local, cx, cy, deck, park_name, cafe_name, awning, rng,
                    zfoot["s1"], zfoot["s2"])
        # pylon sign at grade between the stairs, facing the street (-y)
        g = Frame(local, 0.0, 0.0, 0.0, 0.0)
        if zfoot["py"] is not None:
            pylon(g.sub(cx, cy - hd - 480.0, 270.0, zfoot["py"]), 0.0, 0.0, 0.0, park_name)
        else:
            log(f"  pylon on {block} skipped: no land")
        for key, dx in (("pl1", -450.0), ("pl2", 450.0)):
            if zfoot[key] is not None:
                planter(g.sub(cx + dx, cy - hd - 480.0, 0.0, zfoot[key]), rng, 0.0, 0.0, 0.0)
            else:
                log(f"  grade planter {key} on {block} skipped: no land")
        for px in (-1200.0, -600.0, 0.0, 600.0, 1200.0):
            if keepout(cx + px, cy - hd - 200.0):
                log(f"  grade bollard at ({cx + px:.0f}) skipped: keep-out")
                continue
            zb = land(clear, cx + px, cy - hd - 200.0)
            if zb is None:
                log(f"  grade bollard at ({cx + px:.0f}) skipped: no land")
                continue
            bollard(g.sub(cx + px, cy - hd - 200.0, 0.0, zb), 0.0, 0.0, 0.0)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"plaza FAILED on {block} ({district}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - gx, cx + gx, y_lo, y_hi, gz - 300.0, deck + 900.0)
    b.merge(local)
    log(f"built {park_name} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, deck {deck:.0f}, "
        f"base {zlo:.0f}, ground spread {gz - zlo:.0f} cm)")
    return (cx, cy)


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run
    load_meshes()               # real kit meshes replace the engine-shape stand-ins where they exist
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    cafe_names = Names(CAFE_NAMES, CAFE_STEMS, "pskbx-cafe")
    park_names = Names(PARK_NAMES, CAFE_STEMS, "pskbx-park")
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
            rng = random.Random(OP.seed("pskbx-" + district))
            awning = AWNINGS[rng.randrange(len(AWNINGS))]
            placed_here = False
            for block in sorted(blocks, key=OP.seed):
                name = park_names.pop()
                cafe_name = cafe_names.pop()
                at = try_block(batch, clear, block, district, name, cafe_name, awning, rng)
                if at is not None:
                    built.append((district, block, at[0], at[1]))
                    have += 1
                    placed_here = True
                    break
            if not placed_here:
                SKIPPED.append(f"{district} (nothing fitted)")
                log(f"{district}: no block had room for a plaza")
        log(f"{ring}: {sum(1 for d, _, _, _ in built if d in order)} plazas")

    batch.flush()
    log(f"plazas built: {len(built)}/{MAX_PARKS} " +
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
