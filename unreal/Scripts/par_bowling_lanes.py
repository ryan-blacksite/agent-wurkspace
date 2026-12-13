"""par_bowling_lanes: Boutique bowling lounges in ring 2 (job 559 of the office swarm).

SWARM.md job row 559, word for word:
"| 559 | `par_bowling_lanes` | Boutique bowling lounges in ring 2: eight lanes, a lounge bar,
sofas behind the lanes, a games corner, a patio | `pbwlx_` | `City/Paradise/BowlingLanes` |  | open |"

Governing text (SWARM.md, "Utopia nights out (550-569, Dec 13)" and the utopia rule): Ryan's utopia
rule, in new places only. Additions only, your own prefix and folder, `city_clear.Clearance` before
every piece, stand on `clear.ground(x, y)`, and where that finds nothing usable, skip the spot and
log it. Invented names, no people, no real brands, no browns on furniture. Never build on Ryan's
tower or inside another job's footprint; skip and log instead. Every RULES.md pass holds (bug pass,
cleanup pass, photoreal bar, cross-check by another AI family). No final pass.

What it builds (label prefix pbwlx_, folder City/Paradise/BowlingLanes; existing materials and
engine shapes only, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to two bowling lounges on ring 2 blocks (tried in order: techpark, gardens, wellness, sports,
  oldtown, hillside), on the first block centres that fit a clear 68 x 52 m site (flat traced land,
  clear of buildings, clear of the River Walk keep-out, never in bay water). Clearance already scans
  every other actor in the level, so earlier paradise, hangout, amenity and district pieces all block.
- Each lounge: a stone pad with a kerb ring; a charcoal-and-glass hall with a deep roof slab and a
  lit name band carrying the club's invented name; eight pale lanes with dark gutters, arrows and
  dots, pin decks with ten pins each, masking units with a glow strip, ball returns with glossy
  balls; lounge sofas and tables behind the lanes; a lounge bar with a lit back-bar, bottles and
  stools; a games corner (two arcade cabinets, a pool table, a dartboard); an outdoor patio with
  lounge chairs, a fire pit, planters, parasols and string lights; a lit pylon sign, bollards and a
  bike rack. Repeated parts are instanced (one ISM actor per part); lights cast no shadows.
  No people, no real brands.

Run in the live editor (PC session only, after the ring 2 districts it sits between):
    py "Scripts/par_bowling_lanes.py"
Log: par_bowling_lanes.txt next to this script. Safe to re-run: it destroys every pbwlx_ actor first.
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

P = "pbwlx_"
FOLDER = "City/Paradise/BowlingLanes"

LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
MATS = {
    "grass": [PD + "MI_ParkX_Grass"],
    "pave": [PD + "MI_ParkX_Pave"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "field": [LX + "M_Lifex_PaverField", PD + "MI_ParkX_Pave"],
    "stone": [PLZ + "M_PLZ_Stone"],
    "stone_white": [PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "dark_metal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass", SF + "M_SF_GlassUpper"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "glow_warm": [SG + "M_SGN_GlowWarm", SF + "M_SF_DrumGlow"],
    "glow_white": [SG + "M_SGN_GlowWhite"],
    "neon_cyan": [SF + "M_SF_NeonCyan"],
    "wire": [LX + "M_Lifex_Black"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "fabric_sage": [LX + "M_Lifex_UmbSage"],
    "fabric_red": [SF + "M_SF_AwningRed"],
    "teal": [LX + "M_Lifex_AwningTeal"],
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

CLUB_NAMES = ["The Golden Split", "Kingpin & Rye", "Spare Room Royale",
              "Alley Royale", "Gutter & Glow", "The Seventh Pin"]
CLUB_STEMS = ["Golden", "Kingpin", "Spare", "Gutter", "Turkey", "Brooklyn",
              "Pocket", "Anchor", "Lantern", "Velvet"]
CLUB_TAILS = ["Lanes", "Alley", "Social", "Club", "Room", "House"]

RING2_ORDER = ["techpark", "gardens", "wellness", "sports", "oldtown", "hillside"]
SITE_W, SITE_D = 6800.0, 5200.0
FLAT_TOL = 250.0
WATER_TOL = 5.0
MAX_CLUBS = 2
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


NO_SHADOW = ("glow", "bulb", "glass", "wire", "bloom", "flower", "candle", "counter", "neon")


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
    """A dark-metal litter bin with a lid, beside the patio."""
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


def lounge_sofa(f, lx, ly, z0, yaw=0.0, fabric="dark_metal"):
    """A low lounge sofa: seat block, back, two arms, two seat cushions. No people."""
    sf = f.sub(lx, ly, yaw, z0)
    W, D = 220.0, 95.0
    sf.box("sofa_base", "black", 0.0, 0.0, -2.0, 38.0, W, D)
    sf.box("sofa_back", fabric, 0.0, -D / 2.0 + 12.0, 38.0, 92.0, W, 24.0)
    for sx in (-1.0, 1.0):
        sf.box("sofa_arm", fabric, sx * (W / 2.0 - 12.0), 0.0, 38.0, 78.0, 24.0, D)
    sf.box("sofa_cush_l", "black", -W / 4.0, 8.0, 38.0, 50.0, W / 2.0 - 30.0, D - 44.0)
    sf.box("sofa_cush_r", "black", W / 4.0, 8.0, 38.0, 50.0, W / 2.0 - 30.0, D - 44.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            sf.box("sofa_leg", "steel", sx * (W / 2.0 - 10.0), sy * (D / 2.0 - 10.0),
                   -2.0, 8.0, 5.0, 5.0)
    bump("sofas")


def lane_table(f, lx, ly, z0, rng):
    """A small round lane-side table with two stools, a candle and glasses."""
    tf = f.sub(lx, ly, 0.0, z0)
    tf.cyl("tbl_base", "black", 0.0, 0.0, -2.0, 66.0, 5.0)
    tf.cyl("tbl_foot", "black", 0.0, 0.0, -2.0, 2.0, 30.0)
    tf.cyl("tbl_top", "stone_white", 0.0, 0.0, 66.0, 71.0, 55.0)
    tf.cyl("tbl_rim", "brass", 0.0, 0.0, 64.0, 67.0, 56.0)
    for k in range(2):
        a = k * 180.0 + 20.0
        sx, sy = rel(0.0, 0.0, a, 95.0, 0.0)
        tf.cyl("tbl_stool", "dark_metal", sx, sy, 56.0, 62.0, 16.0)
        tf.cyl("tbl_stem", "black", sx, sy, -2.0, 56.0, 2.4)
    tf.cyl("tbl_candle", "candle", 8.0, -6.0, 71.0, 84.0, 3.0)
    tf.ell("tbl_flame", "bulb_warm", 8.0, -6.0, 87.0, 2.0, 2.0, 3.0)
    tf.cyl("tbl_glass", "glass", -12.0, 10.0, 71.0, 82.0, 3.2)
    bump("lane tables")


def lane_pin(f, lx, ly, z0):
    """One standing pin: a white body with a red neck band, on the pin deck."""
    f.cyl("pin_foot", "stone_white", lx, ly, z0, z0 + 2.5, 6.0)
    f.cyl("pin_body", "stone_white", lx, ly, z0 + 2.5, z0 + 30.0, 5.2)
    f.cyl("pin_neck", "fabric_red", lx, ly, z0 + 22.0, z0 + 27.0, 5.6)
    f.ell("pin_head", "stone_white", lx, ly, z0 + 33.0, 4.2, 4.2, 4.5)


def bowling_ball(f, lx, ly, zc, mk):
    """One glossy bowling ball resting on a return rail."""
    f.ell("ball", mk, lx, ly, zc, 11.0, 11.0, 11.0)


def club_bar(f, lx, ly, z0, yaw=0.0):
    """The lounge bar: a long counter with a brass foot rail, a lit back-bar with bottles,
    glass shelves, bar stools and two warm pendants."""
    bf = f.sub(lx, ly, yaw, z0)
    W = 640.0
    bf.box("bar_front", "black", 0.0, 0.0, -2.0, 108.0, W, 60.0)
    bf.box("bar_face_panel", "dark_metal", 0.0, 30.5, 10.0, 96.0, W - 40.0, 2.0)
    bf.box("bar_top", "stone_white", 0.0, 0.0, 108.0, 114.0, W + 20.0, 90.0)
    bf.box("bar_rail", "brass", 0.0, 48.0, 18.0, 24.0, W - 20.0, 4.0)
    bf.box("bar_back", "black", 0.0, -260.0, -2.0, 260.0, W, 30.0)
    bf.box("bar_back_glow", "counter_glow", 0.0, -243.0, 30.0, 240.0, W - 60.0, 1.5)
    for sz in (90.0, 160.0):
        bf.box("bar_shelf", "glass", 0.0, -240.0, sz, sz + 3.0, W - 80.0, 16.0)
    rng_b = random.Random(21)
    for i in range(16):
        bx = -W / 2.0 + 60.0 + i * ((W - 120.0) / 15.0)
        bf.cyl("bar_bottle", "bottle", bx, -240.0, 93.0 if i % 2 else 163.0,
               (105.0 if i % 2 else 175.0) + rng_b.choice((0.0, 4.0, 8.0)), 4.5)
    bf.box("bar_mirror", "glass", 0.0, -272.0, 60.0, 220.0, W - 100.0, 2.0)
    for i in range(5):
        sx = -W / 2.0 + 90.0 + i * ((W - 180.0) / 4.0)
        bf.cyl("bar_stool", "dark_metal", sx, 110.0, 58.0, 64.0, 17.0)
        bf.cyl("bar_stool_stem", "black", sx, 110.0, -2.0, 58.0, 2.6)
        bf.cyl("bar_stool_foot", "steel", sx, 110.0, 12.0, 15.0, 14.0)
    for sx in (-160.0, 160.0):
        bf.cyl("bar_cord", "black", sx, 0.0, 296.0, 424.0, 1.2)
        bf.cyl("bar_shade", "brass", sx, 0.0, 272.0, 300.0, 26.0)
        bf.ell("bar_bulb", "bulb_warm", sx, 0.0, 268.0, 4.5, 4.5, 6.5)
    bump("bars")


def fire_pit(f, lx, ly, z0):
    """A round stone fire pit: kerb ring, dark coals, an emissive ember bed and seat ring."""
    f.cyl("fire_base", "stone", lx, ly, z0 - 4.0, z0 + 6.0, 130.0)
    f.cyl("fire_wall", "stone", lx, ly, z0 + 6.0, z0 + 52.0, 120.0)
    f.cyl("fire_coals", "black", lx, ly, z0 + 52.0, z0 + 58.0, 96.0)
    f.cyl("fire_ember", "counter_glow", lx, ly, z0 + 58.0, z0 + 62.0, 70.0)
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


def arcade_cabinet(f, lx, ly, z0, yaw, marquee_mk):
    """A stand-up arcade cabinet: black body, glowing screen, lit marquee, button deck."""
    cf = f.sub(lx, ly, yaw, z0)
    cf.box("arc_body", "black", 0.0, 0.0, -2.0, 170.0, 80.0, 90.0)
    cf.box("arc_screen", "neon_cyan", 0.0, 46.0, 95.0, 150.0, 62.0, 2.0)
    cf.box("arc_bezel", "black", 0.0, 44.0, 90.0, 155.0, 72.0, 6.0)
    cf.box("arc_deck", "dark_metal", 0.0, 60.0, 78.0, 86.0, 90.0, 40.0)
    for sx in (-12.0, 12.0):
        cf.cyl("arc_button", "fabric_red", sx, 60.0, 86.0, 89.0, 2.5)
    cf.box("arc_marquee", marquee_mk, 0.0, 40.0, 170.0, 200.0, 80.0, 4.0)
    cf.box("arc_top", "black", 0.0, 10.0, 200.0, 208.0, 84.0, 94.0)
    bump("arcade cabinets")


def pool_table(f, lx, ly, z0, yaw=0.0):
    """A pool table: dark body, teal felt top with white cushions, legs, a cue rack."""
    pf = f.sub(lx, ly, yaw, z0)
    L, W = 254.0, 140.0
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            pf.box("pool_leg", "black", sx * (L / 2.0 - 20.0), sy * (W / 2.0 - 20.0),
                   -2.0, 74.0, 12.0, 12.0)
    pf.box("pool_body", "dark_metal", 0.0, 0.0, 60.0, 80.0, L, W)
    pf.box("pool_felt", "teal", 0.0, 0.0, 80.0, 84.0, L - 24.0, W - 24.0)
    for sy in (-1.0, 1.0):
        pf.box("pool_cush", "stone_white", 0.0, sy * (W / 2.0 - 8.0), 84.0, 92.0, L - 8.0, 12.0)
    for sx in (-1.0, 1.0):
        pf.box("pool_cush", "stone_white", sx * (L / 2.0 - 8.0), 0.0, 84.0, 92.0, 12.0, W - 8.0)
    for i in range(3):
        pf.ell("pool_ball", "stone_white" if i else "fabric_red",
               -40.0 + i * 40.0, 10.0, 88.0, 4.0, 4.0, 4.0)
    pf.box("pool_rack", "black", L / 2.0 + 120.0, 0.0, -2.0, 150.0, 30.0, 60.0)
    pf.rod("pool_cue", "steel", L / 2.0 + 120.0, 10.0, 80.0, 145.0, 1.6)
    pf.rod("pool_cue2", "steel", L / 2.0 + 120.0, -10.0, 80.0, 145.0, 1.6)
    bump("pool tables")


def dartboard(f, lx, ly, z0, yaw=0.0):
    """A dartboard on the wall: dark board, pale rings, a lit surround and a throw line."""
    df = f.sub(lx, ly, yaw, z0)
    df.box("dart_back", "black", 0.0, 0.0, 90.0, 220.0, 90.0, 90.0)
    # round board and rings as flattened spheres (no rotated cylinders: no axis ambiguity)
    df.ell("dart_board", "black", 0.0, 46.0, 160.0, 34.0, 2.5, 34.0)
    df.ell("dart_ring", "stone_white", 0.0, 46.0, 160.0, 20.0, 2.9, 20.0)
    df.ell("dart_bull", "fabric_red", 0.0, 46.0, 160.0, 7.0, 3.3, 7.0)
    df.box("dart_oche", "brass", 0.0, 300.0, -2.0, 2.0, 120.0, 8.0)
    bump("dartboards")


def bike_rack(f, lx, ly, z0, yaw=0.0):
    """A small bike rack with three hoops (bikes themselves are street life's job)."""
    rf = f.sub(lx, ly, yaw, z0)
    for i in (-1, 0, 1):
        rf.box("rack_hoop", "steel", i * 90.0, 0.0, -2.0, 80.0, 6.0, 60.0)
    rf.box("rack_rail", "steel", 0.0, 0.0, -2.0, 6.0, 280.0, 8.0)
    bump("bike racks")


def pylon(f, lx, ly, z0, club_name):
    """A lit pylon sign at the club's street corner: two posts and a glow-faced board."""
    sf = f.sub(lx, ly, 0.0, z0)
    for sy in (-130.0, 130.0):
        sf.box("py_post", "black", 0.0, sy, -2.0, 260.0, 10.0, 10.0)
    sf.box("py_board", "black", 0.0, 0.0, 258.0, 330.0, 10.0, 300.0)
    sf.box("py_face", "glow_warm", 5.5, 0.0, 266.0, 322.0, 1.0, 286.0)
    sf.text("py_name", club_name, 7.5, 0.0, 294.0, 15.0, (60, 38, 14), yaw=0.0)
    bump("pylon signs")


# ------------------------------------------------------------------ the hall
LANES = 8
LANE_W = 150.0          # one lane plus its share of gutter, centre to centre
LANE_LEN = 1850.0       # the lane surface itself
APPR = 480.0            # the approach bowlers walk on
PIN_D = 340.0           # the pin deck past the lane end
HALL_W = 3600.0         # hall depth (y): lanes + returns + seating + bar
HALL_L = 3400.0         # hall length (x): approach + lane + pin deck + service
HALL_H = 620.0


def lanes_block(b, cx, cy, pz):
    """Eight lanes running forward +x: approach, pale lane surfaces with dark gutters,
    arrows and dots, pin decks with ten pins each, masking units with glow strips."""
    f = Frame(b, cx, cy, pz, 0.0)
    total_w = LANES * LANE_W
    # lane block fits the 3400 cm hall with room behind (seating) and ahead (service):
    # seating -1675..-1250, approach -1250..-770, lanes -770..1080, pin decks 1080..1420
    x_lane0 = -HALL_L / 2.0 + 930.0
    x_app0 = x_lane0 - APPR
    x_pin1 = x_lane0 + LANE_LEN
    y0 = -total_w / 2.0
    # approach floor and under-lane bed on the hall floor
    f.box("hall_floor", "concrete", 0.0, 0.0, 0.5, 4.5, HALL_L, HALL_W)
    f.box("appr_floor", "dark_metal", x_app0 + APPR / 2.0, 0.0, 4.5, 7.5, APPR, total_w + 500.0)
    for i in range(LANES):
        yc = y0 + LANE_W * (i + 0.5)
        # pale lane surface with a dark border; arrows and dots set 0.6 proud (no flicker)
        f.box("lane_surf", "stone_white", x_lane0 + LANE_LEN / 2.0, yc, 4.5, 7.0,
              LANE_LEN, LANE_W - 34.0)
        for sy in (-1.0, 1.0):
            f.box("lane_gut", "black", x_lane0 + LANE_LEN / 2.0, yc + sy * (LANE_W / 2.0 - 8.0),
                  4.5, 6.0, LANE_LEN, 16.0)
        for k, (ax, alen) in enumerate(((1250.0, 60.0), (1330.0, 44.0), (1410.0, 30.0))):
            f.box("lane_arrow", "black", x_lane0 + ax + k * 8.0, yc, 7.0, 7.6, alen, 5.0)
        for dx in (300.0, 1650.0):
            f.box("lane_dot", "black", x_lane0 + dx, yc, 7.0, 7.6, 8.0, 8.0)
        # pin deck past the lane end (tucked 10 cm under the lane end so the seam never
        # flickers), with a full ten-pin triangle
        f.box("pin_deck", "dark_metal", x_pin1 + PIN_D / 2.0 - 5.0, yc, 4.0, 6.4,
              PIN_D + 10.0, LANE_W - 34.0)
        f.box("pin_back", "black", x_pin1 + PIN_D - 20.0, yc, 6.4, 150.0, 40.0, LANE_W - 34.0)
        rows = (4, 3, 2, 1)
        px = x_pin1 + PIN_D - 90.0
        for r, count in enumerate(rows):
            for j in range(count):
                py = yc + (j - (count - 1) / 2.0) * 30.0
                lane_pin(f, px - r * 26.0, py, 6.4)
        # masking unit over the pins with a warm glow strip, on two support posts
        f.box("mask_unit", "black", x_pin1 + PIN_D / 2.0, yc, 150.0, 260.0, PIN_D + 30.0, LANE_W - 20.0)
        for sy in (-1.0, 1.0):
            f.box("mask_post", "black", x_pin1 + 10.0, yc + sy * (LANE_W / 2.0 - 25.0),
                  6.4, 150.0, 30.0, 12.0)
        f.box("mask_glow", "counter_glow", x_pin1 - 16.0, yc, 170.0, 200.0, 1.5, LANE_W - 60.0)
        f.box("mask_name", "glow_warm", x_pin1 - 16.0, yc, 205.0, 235.0, 1.5, 120.0)
    # ball returns between every other lane pair: a dark rail on legs with three balls
    for i in range(0, LANES, 2):
        yr = y0 + LANE_W * (i + 1)
        rx = x_app0 + APPR / 2.0 + 60.0
        f.box("ret_rail", "dark_metal", rx, yr, 60.0, 96.0, APPR - 60.0, 44.0)
        f.box("ret_cap", "black", rx, yr, 96.0, 104.0, APPR - 60.0, 50.0)
        for lx in (-170.0, 170.0):
            f.box("ret_leg", "black", rx + lx, yr, 4.5, 60.0, 8.0, 8.0)
        for k, mk in enumerate(("black", "teal", "steel")):
            bowling_ball(f, x_app0 + 140.0 + k * 90.0, yr, 115.0, mk)
    bump("lanes", LANES)


def hall_shell(b, cx, cy, pz, club_name):
    """The hall around the lanes: charcoal walls, a glass entry front with mullions, a deep
    roof slab with an overhang, and a lit name band over the door."""
    f = Frame(b, cx, cy, pz, 0.0)
    x1 = HALL_L / 2.0
    y0, y1 = -HALL_W / 2.0, HALL_W / 2.0
    f.box("hall_slab", "stone", 0.0, 0.0, -6.0, 0.5, HALL_L + 120.0, HALL_W + 120.0)
    f.box("hall_roof", "concrete", 0.0, 0.0, HALL_H, HALL_H + 36.0, HALL_L + 160.0, HALL_W + 160.0)
    f.box("hall_roof_edge", "black", 0.0, 0.0, HALL_H - 26.0, HALL_H,
          HALL_L + 164.0, HALL_W + 164.0)
    # solid back and side walls; the front (south, -y) is glass with an entry
    f.box("hall_back", "dark_metal", 0.0, y1 - 25.0, 4.0, HALL_H - 26.0, HALL_L, 50.0)
    for sx in (-1.0, 1.0):
        f.box("hall_end", "dark_metal", sx * (x1 - 25.0), 0.0, 4.0, HALL_H - 26.0, 50.0, HALL_W)
        f.box("hall_end_trim", "brass", sx * (x1 - 25.0), 0.0, HALL_H - 60.0, HALL_H - 26.0,
              54.0, HALL_W + 4.0)
    f.box("hall_glass", "glass", 0.0, y0 + 4.0, 4.0, HALL_H - 26.0, HALL_L - 120.0, 3.0)
    f.box("hall_sill", "black", 0.0, y0 + 4.0, 4.0, 26.0, HALL_L - 120.0, 8.0)
    f.box("hall_head", "black", 0.0, y0 + 4.0, HALL_H - 48.0, HALL_H - 26.0, HALL_L - 120.0, 8.0)
    f.box("hall_glow", "counter_glow", 0.0, y0 + 40.0, 40.0, 320.0, HALL_L - 200.0, 1.5)
    n = 14
    for i in range(n + 1):
        mx = -HALL_L / 2.0 + 60.0 + i * ((HALL_L - 120.0) / n)
        f.box("hall_mull", "black", mx, y0 + 4.0, 26.0, HALL_H - 48.0, 10.0, 8.0)
    # entry doors centred on the front glass, with brass pulls
    f.box("hall_door_l", "glass", -95.0, y0 + 4.0, 4.0, 300.0, 88.0, 3.0)
    f.box("hall_door_r", "glass", 95.0, y0 + 4.0, 4.0, 300.0, 88.0, 3.0)
    f.box("hall_door_frame", "brass", 0.0, y0 + 4.0, 4.0, 306.0, 8.0, 8.0)
    for dx in (-190.0, 190.0):
        f.box("hall_pull", "brass", dx, y0 + 12.0, 120.0, 220.0, 4.0, 4.0)
    # lit name band mounted on the front glass head, over the doors
    f.box("hall_fascia", "black", 0.0, y0 + 4.0, HALL_H - 104.0, HALL_H - 52.0, HALL_L - 200.0, 6.0)
    f.box("hall_band", "glow_warm", 0.0, y0 + 0.5, HALL_H - 96.0, HALL_H - 60.0,
          HALL_L - 280.0, 1.5)
    f.text("hall_name", club_name, 0.0, y0 - 2.0, HALL_H - 78.0, 22.0, (66, 40, 14), yaw=-90.0)
    bump("hall shells")


def seating_lounge(b, cx, cy, pz):
    """Sofas and tables behind the lanes (the approach end), facing the pins."""
    f = Frame(b, cx, cy, pz, 0.0)
    total_w = LANES * LANE_W
    x_seat = -HALL_L / 2.0 + 930.0 - APPR - 310.0
    for i in range(0, LANES, 2):
        yc = -total_w / 2.0 + LANE_W * (i + 1)
        lounge_sofa(f, x_seat, yc, 4.5, yaw=-90.0)
        lane_table(f, x_seat + 230.0, yc, 4.5, None)
    bump("seating lounges")


def games_corner(b, cx, cy, pz):
    """The games corner at the hall's west end: two arcade cabinets, a pool table, a dartboard."""
    f = Frame(b, cx, cy, pz, 0.0)
    xg = -HALL_L / 2.0 + 480.0
    arcade_cabinet(f, xg, -HALL_W / 2.0 + 420.0, 6.5, 90.0, "neon_cyan")
    arcade_cabinet(f, xg, -HALL_W / 2.0 + 540.0, 6.5, 90.0, "glow_warm")
    f.box("arc_carpet", "black", xg, -HALL_W / 2.0 + 480.0, 4.5, 6.5, 320.0, 320.0)
    pool_table(f, xg + 700.0, -HALL_W / 2.0 + 480.0, 6.5, yaw=0.0)
    dartboard(f, -HALL_L / 2.0 + 110.0, HALL_W / 2.0 - 420.0, 4.5, yaw=-90.0)
    bump("games corners")


def patio(b, cx, cy, pz, rng):
    """The outdoor patio north of the hall: lounge chairs, a fire pit, planters, parasols
    and string lights between four posts."""
    f = Frame(b, cx, cy, pz, 0.0)
    py = HALL_W / 2.0 + 400.0
    f.box("pat_stone", "stone", 0.0, py, -2.0, 4.0, 3600.0, 800.0)
    f.box("pat_band", "field", 0.0, py, 4.0, 7.0, 3600.0, 120.0)
    lounge_sofa(f, -900.0, py, 4.0, yaw=-90.0)
    lounge_sofa(f, 900.0, py, 4.0, yaw=90.0)
    lane_table(f, -900.0, py + 320.0, 4.0, rng)
    lane_table(f, 900.0, py + 320.0, 4.0, rng)
    fire_pit(f, 0.0, py, 4.0)
    parasol(f, -900.0, py - 260.0, 4.0, mk="fabric_navy")
    parasol(f, 900.0, py - 260.0, 4.0, mk="fabric_cream")
    for px, pyy in ((-1750.0, py - 300.0), (1750.0, py - 300.0),
                    (-1750.0, py + 300.0), (1750.0, py + 300.0)):
        planter(f, rng, px, pyy, 4.0)
    waste_bin(f, -1600.0, py + 300.0, 4.0)
    for px in (-800.0, 0.0, 800.0):
        bollard(f, px, py + 360.0, 4.0)
    posts = []
    for px, pyy in ((-1650.0, py - 360.0), (1650.0, py - 360.0),
                    (-1650.0, py + 360.0), (1650.0, py + 360.0)):
        f.cyl("pat_post", "black", px, pyy, 5.0, 465.0, 3.5)
        f.cyl("pat_cap", "brass", px, pyy, 461.0, 467.0, 5.0)
        posts.append((cx + px, cy + pyy, pz + 465.0))
    bump("patio posts", 4)
    festoon(b, posts[0][0], posts[0][1], posts[0][2], posts[1][0], posts[1][1], posts[1][2])
    festoon(b, posts[2][0], posts[2][1], posts[2][2], posts[3][0], posts[3][1], posts[3][2])
    b.light("pat_light", cx, cy + py, pz + 320.0, 200.0, 1100.0, (255, 205, 150))
    bump("patios")


def build_club(b, cx, cy, pz, club_name, rng):
    """The whole lounge on its pad frame (axis-aligned, centre cx, cy, pad top pz)."""
    f = Frame(b, cx, cy, pz, 0.0)
    hall_shell(b, cx, cy, pz, club_name)
    lanes_block(b, cx, cy, pz)
    seating_lounge(b, cx, cy, pz)
    games_corner(b, cx, cy, pz)
    # the bar along the back wall inside the hall
    club_bar(f, 500.0, HALL_W / 2.0 - 480.0, 4.5, yaw=180.0)
    b.light("hall_light_w", cx - 900.0, cy, pz + 520.0, 220.0, 1000.0, (255, 205, 150))
    b.light("hall_light_e", cx + 900.0, cy, pz + 520.0, 220.0, 1000.0, (255, 205, 150))
    patio(b, cx, cy, pz, rng)
    # forecourt south of the hall: pylon, bike rack, bollards
    pylon(f, HALL_L / 2.0 + 500.0, -HALL_W / 2.0 - 700.0, 0.0, club_name)
    bike_rack(f, HALL_L / 2.0 - 200.0, -HALL_W / 2.0 - 700.0, 0.0)
    for px in (-1200.0, -400.0, 400.0, 1200.0):
        bollard(f, px, -HALL_W / 2.0 - 560.0, 0.0)
    b.light("club_light", cx, cy - HALL_W / 2.0 - 700.0, pz + 380.0, 200.0, 1100.0, (255, 200, 140))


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


def try_block(b, clear, block, district, club_name, rng):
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
    if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 1100.0,
                           what=f"lounge {block} ({district})"):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        pz = pad(local, cx, cy, gz, hw, hd)
        build_club(local, cx, cy, pz, club_name, rng)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"lounge FAILED on {block} ({district}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 1100.0)
    b.merge(local)
    log(f"built {club_name} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, pad {pz:.0f})")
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
    club_names = Names(CLUB_NAMES, CLUB_STEMS, "pbwl-club")
    built = []                  # (district, block, cx, cy)

    for district in RING2_ORDER:
        if len(built) >= MAX_CLUBS:
            break
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        placed_here = False
        for block in sorted(blocks, key=OP.seed):
            rng = random.Random(OP.seed("pbwl-" + block))
            name = club_names.pop()
            at = try_block(batch, clear, block, district, name, rng)
            if at is not None:
                built.append((district, block, at[0], at[1]))
                placed_here = True
                break
        if not placed_here:
            SKIPPED.append(f"{district} (nothing fitted)")
            log(f"{district}: no block had room for a lounge")

    batch.flush()
    log(f"lounges built: {len(built)}/{MAX_CLUBS} " +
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
