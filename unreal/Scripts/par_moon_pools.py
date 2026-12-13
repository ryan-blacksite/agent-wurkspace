"""par_moon_pools: moon pools with night lighting (SWARM.md job 758).

SWARM.md job table, row 758, word for word:
"| 758 | `par_moon_pools` | Moon pools with night lighting: round lit pools in the resort "
"gardens with swim-up seats and a bar | `pmplx_` | `City/Paradise/MoonPools` |  | open |"

SWARM.md, "### Passes on 662-711 and paradise layer 6 (717-758, Dec 13)", word for word
(the part that governs this job):
"739-758 are add-only hangouts for every family, with the same rules as 697-716: own
prefix and folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`,
skip and log where that finds nothing, invented names, no people, no real brands, no browns
on furniture, never Ryan's tower, clear of every earlier job's pieces. ... Every RULES.md
pass holds. No final pass."

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons
of places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!)..."

What it builds (label prefix pmplx_, folder City/Paradise/MoonPools; engine shapes and
existing project materials only, no new assets, nothing hidden, nothing removed except its
own prefix):
- Up to 3 round moon-pool clubs on dry, flat, clear ground in the Lagoon Resort district
  gardens (ring 3 southwest E-K x S9-S10, DP.theme_blocks("resort")), one per block, at
  least 40 m apart, each an invented named place ("MOON TIDE", "LUNA COVE", "NOCTURNE").
- Each moon pool is one designed composition on a round paver deck (32 m across):
  - a round pool basin (14 m across): pale tiled floor, submerged entry steps, a
    submerged bench ledge, stone ring walls built from short butt-jointed segments with
    limestone coping (open joints, never coplanar faces), dark water lit from below by
    underwater glow lenses and floor uplights plus a cool light over the water, so the
    pool glows at night;
  - a swim-up bar island at the pool's west edge: a stone counter with a pale top
    standing in the water, a submerged bartender platform behind it, four submerged
    swim-up stools facing it, a brass foot rail in the water, a back shelf on the deck
    with three shelves of lit bottles, pendant glows and a warm shadowless light;
  - a moon globe: a glowing white sphere on a dark pole at the deck rim with cool
    uplights, the night-lighting marker for each pool;
  - a sun deck ring round the pool: loungers facing the water with side tables and
    umbrellas, a fire bowl, square planters with palms and shrubs, festoon strings on
    poles, bollard lights, a lit sign on the bar back panel, and a warm light over
    the deck.
- Repeated parts are instanced (one ISM actor per part); point lights cast no shadows and
  are capped, the rest of the night glow is emissive. No people, no real brands, no browns
  on furniture (bark/soil only inside planters).

Where (found at run time, nothing guessed in advance): candidate centres on resort
blocks, centre-out per block nearest the resort centre first, yaw facing the district
centre. Every candidate must pass, in order: River Walk keep-out clear at centre and
deck rim samples, dry traced land (never water) at every sample of a polar grid with at
most 200 cm of spread, at least 40 m from a moon pool already built this run, and a
clear 3D box from 2 m under to 9 m over the ground. The footprint is claimed before
building. Anything failing is skipped and logged.

Run in the live editor (PC session only, after the resort district 198 is built):
    py "Scripts/par_moon_pools.py"
Log: par_moon_pools.txt next to this script. Safe to re-run: it destroys every pmplx_
actor first (after every reused asset path has loaded, so a missing asset stops the run
before anything is destroyed).
Model: Muse Spark 1.3 (Qwen-local builder).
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
import district_plan as DP  # noqa: E402 -- import-safe, no Unreal calls
import outskirts_plan as OP  # noqa: E402 -- import-safe, no Unreal calls

try:
    import rw_keepout as RWK  # noqa: E402 -- import-safe
except Exception:  # noqa: BLE001
    RWK = None

P = "pmplx_"
FOLDER = "City/Paradise/MoonPools"

LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
BAY = "/Game/Bay/"
RB = "/Game/City/RealBuildings/"
# Existing materials only, first choice first. All paths verified under unreal/Content/.
MATS = {
    "pavers": [LX + "M_Lifex_PaverField"],
    "paveedge": [LX + "M_Lifex_PaverBorder"],
    "stone": [PLZ + "M_PLZ_Stone"],
    "stonedark": [PLZ + "M_PLZ_StoneDark", BAY + "M_Bay_Coast"],
    "palestone": [BAY + "MI_Bay_StoneWhite", PLZ + "M_PLZ_White"],
    "white": [PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "water": [PLZ + "M_PLZ_Water", BAY + "M_Bay_Water"],
    "foam": [PLZ + "M_PLZ_Glow", SG + "M_SGN_GlowWhite"],
    "glowwarm": [SG + "M_SGN_GlowWarm"],
    "glowcool": [SG + "M_SGN_GlowCool"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "glass": [SF + "M_SF_Glass"],
    "black": [LX + "M_Lifex_Black", SF + "M_SF_Black"],
    "blackmetal": [SF + "M_SF_BlackMetal"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "M_SF_BrassGold"],
    "teak": [LX + "M_Lifex_Teak"],
    "rattan": [LX + "M_Lifex_Rattan"],
    "umbrellacream": [LX + "M_Lifex_UmbCream"],
    "countertop": [RB + "M_RB_PathGranite", PLZ + "M_PLZ_StoneDark"],
    "foliage": [SF + "M_SF_Foliage", LX + "M_Lifex_LeafA"],
    "leaf": [LX + "M_Lifex_LeafA", PD + "MI_ParkX_Leaf_shrub_a"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_Shrub"],
    "bark": [PD + "MI_ParkX_BarkDark", LX + "M_Lifex_Bark"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "M_SF_BlackStone"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "shelfglow": [LX + "M_Lifex_ShelfGlow", SG + "M_SGN_GlowWarm"],
    "sand": [BAY + "M_Bay_Sand"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

NAMES = ["MOON TIDE", "LUNA COVE", "NOCTURNE"]

DECK_R = 1600.0               # deck field radius, cm
SITE_HALF = 1900.0            # clearance half-extent (deck + rim margin)
POOL_R = 700.0                # pool basin outer radius
POOL_WALL_OUT = 760.0         # ring-wall outer face (wall centre 730, 60 thick)
DECK_INNER = 770.0             # deck field starts here, butted to the coping
WATER_R = 694.0               # water slab radius (6 cm off the ring walls)
FLOOR_TOP = -150.0            # basin floor top, local z (deck paving top is 0)
WATER_BOT, WATER_TOP = -38.0, -30.0
FLAT_TOL = 200.0              # max traced ground spread under a site, cm
WATER_TOL = 5.0
WANT = 3
MIN_SPACING = 4000.0          # cm between built moon-pool centres
CLAIM_TOP = 900.0             # claim/check this far over the ground (pergola-free, festoon, moon pole)
MAX_LIGHTS = 12
N_RING = 28                   # pool ring-wall segments (butt-jointed, read as round)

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
    """Existing materials only. A missing path stops the run before anything is
    destroyed (RULES.md checklist item 8)."""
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
    if not eal.does_asset_exist(TEXT_MAT):
        raise RuntimeError(f"required asset missing: {TEXT_MAT}")
    log(f"materials: {len(M)} existing assets loaded, none created; sign text material present")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an ISM component)."""
    sm = unreal.load_asset(mesh)
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                                            new_class=unreal.InstancedStaticMeshComponent,
                                                            blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", shadow)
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


NO_SHADOW = ("glowwarm", "glowcool", "bulb", "foam", "glass", "water", "shelfglow")


class Batch:
    """Queues instances by (part label, mesh, material key). flush() makes one ISM actor
    per queue. NOTE: box/cyl/ell all take centre z plus full sizes; frames convert z0/z1
    to centres, so callers never mix conventions."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in MATS:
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
        self._put(label, CYL, mk, x, y, zc, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0)

    def ell(self, label, mk, x, y, zc, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, zc, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 190, 120)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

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
    try:
        c.set_editor_property("text_material", unreal.load_asset(TEXT_MAT))
    except Exception as e:  # noqa: BLE001
        log(f"  text material not set for {label}: {e}")
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + f"{label}_{SEQ['text']}")
    SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small point light, no shadows (Map Check: no shadows a light doesn't need)."""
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
    """A local frame: lx forward, ly left, oz the height the parts stand on.
    Parts take z0..z1 (heights above oz) unless *c (a centre height above oz)."""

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

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll, ry)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 190, 120)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


def land(clear, x, y):
    """Top z of dry land at x, y: clear.ground, but None over water (or no ground)."""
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
def lantern_bollard(b, x, y, z, r=7.0):
    """A slim black bollard with a warm glowing globe under a cap (emissive, never a
    real light). The pole buries 190 cm, so it stands on paving or bare ground alike."""
    b.cyl("bol_pole", "black", x, y, z - 60.0, 260.0, 4.5)
    b.ell("bol_globe", "glowwarm", x, y, z + 78.0, r, r, r + 2.0)
    b.cyl("bol_cap", "black", x, y, z + 88.0, 5.0, r * 0.75)
    bump("bollards")


def festoon(f, lx0, ly0, lx1, ly1, zc, sag=60.0, step=240.0):
    """A sagging wire with warm bulbs between two local points (above head height)."""
    x0, y0 = f.world(lx0, ly0)
    x1, y1 = f.world(lx1, ly1)
    z0 = f.oz + zc
    z1 = f.oz + zc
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
        f.b.box("fest_wire", "black", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
                math.hypot(hl, dz), 1.2, 1.2, math.degrees(math.atan2(dy, dx)),
                math.degrees(math.atan2(dz, hl)))
    for p in pts[1:-1]:
        f.b.cyl("fest_holder", "black", p[0], p[1], p[2] - 0.25, 3.5, 1.2)
        f.b.ell("fest_bulb", "bulb", p[0], p[1], p[2] - 7.0, 3.4, 3.4, 4.6)
    bump("festoon spans")


def planter_palm(f, rng, lx, ly):
    """A square stone planter with soil and a small palm: trunk plus five fronds."""
    f.box("pln_n", "planter", lx, ly - 55.0, 0.0, 55.0, 130.0, 10.0)
    f.box("pln_s", "planter", lx, ly + 55.0, 0.0, 55.0, 130.0, 10.0)
    f.box("pln_w", "planter", lx - 55.0, ly, 0.0, 55.0, 10.0, 100.0)
    f.box("pln_e", "planter", lx + 55.0, ly, 0.0, 55.0, 10.0, 100.0)
    f.box("pln_soil", "soil", lx, ly, 6.0, 44.0, 100.0, 100.0)
    lean = rng.uniform(-6.0, 6.0)
    f.box("pln_trunk", "bark", lx, ly, 44.0, 330.0, 16.0, 16.0, yaw=lean)
    for k in range(5):
        a = 360.0 * k / 5.0 + rng.uniform(-12.0, 12.0)
        f.ell("pln_frond", "leaf", lx + math.cos(math.radians(a)) * 70.0,
              ly + math.sin(math.radians(a)) * 70.0, 345.0, 62.0, 26.0, 10.0, yaw=a)
    f.ell("pln_heart", "leaf", lx, ly, 360.0, 30.0, 30.0, 22.0)
    bump("planters")


def shrub_clump(f, rng, lx, ly, r=45.0):
    """A low leafy shrub pair with a soil hummock (no pot: reads planted)."""
    f.ell("shrub_soil", "soil", lx, ly, 8.0, r, r, 12.0)
    f.ell("shrub_leaf", "shrub", lx, ly, 45.0, r, r, 38.0)
    f.ell("shrub_leaf2", "shrub", lx + rng.uniform(-20.0, 20.0), ly + rng.uniform(-20.0, 20.0),
          70.0, r * 0.6, r * 0.6, 28.0)
    bump("shrubs")


def lounger(f, rng, lx, ly, yaw):
    """A teak sun lounger: frame, slatted top, reclined back, cushion roll."""
    g = f.sub(lx, ly, yaw)
    g.box("lng_frame", "teak", 0.0, 0.0, 18.0, 42.0, 190.0, 70.0)
    for i in range(6):
        g.box("lng_slat", "teak", -75.0 + i * 30.0, 0.0, 42.0, 46.0, 26.0, 66.0)
    g.box("lng_back", "teak", 115.0, 0.0, 42.0, 95.0, 60.0, 66.0, pitch=28.0)
    g.box("lng_roll", "umbrellacream", 88.0, 0.0, 62.0, 80.0, 22.0, 60.0)
    g.box("lng_legs_f", "blackmetal", -70.0, 0.0, 0.0, 18.0, 8.0, 64.0)
    g.box("lng_legs_b", "blackmetal", 70.0, 0.0, 0.0, 18.0, 8.0, 64.0)
    bump("loungers")


def side_table(f, lx, ly):
    """A small round stone side table with a lantern glass."""
    f.cyl("tbl_top", "palestone", lx, ly, 52.0, 58.0, 30.0)
    f.cyl("tbl_base", "stonedark", lx, ly, 0.0, 52.0, 20.0)
    # Lantern glass sitting on the table top (its base laps 2 cm into the top).
    f.ell("tbl_glow", "glowwarm", lx, ly, 66.0, 8.0, 8.0, 10.0)
    bump("side tables")


def umbrella(f, lx, ly, yaw):
    """A cream shade umbrella on a black pole with a stone foot."""
    f.box("umb_foot", "stonedark", lx, ly, 0.0, 14.0, 60.0, 60.0)
    f.cyl("umb_pole", "blackmetal", lx, ly, 14.0, 250.0, 4.0)
    f.cyl("umb_canopy", "umbrellacream", lx, ly, 250.0, 292.0, 150.0)
    f.cyl("umb_canopy_cap", "umbrellacream", lx, ly, 292.0, 312.0, 55.0)
    f.cyl("umb_tip", "brass", lx, ly, 312.0, 326.0, 3.0)
    bump("umbrellas")


# ------------------------------------------------------------------ moon pool build
# Local layout (lx forward toward the district centre, ly left):
#   back bar x -1150..-800 | round pool centre (0,0) r 700 | sun deck ring r 700..1600


def deck_bands(f):
    """The round deck as annular bands of butt-jointed arc boxes with a central hole
    for the pool (solid discs would bury the basin: the pool floor and water sit below
    the deck top). Each band is (inner r, outer r, material); segments butt edge to
    edge, never lapped (lapped tops flicker), with hairline joints reading as paving.
    Sx is radial, sy tangential, yaw=+a like out_north.py's basin rim."""
    bands = [(DECK_INNER, 850.0, "paveedge"),
             (850.0, 1050.0, "pavers"),
             (1050.0, 1250.0, "pavers"),
             (1250.0, 1450.0, "pavers"),
             (1450.0, DECK_R, "paveedge")]
    for (r0, r1, mk) in bands:
        rm = (r0 + r1) / 2.0
        n = max(12, int(math.ceil(2.0 * math.pi * rm / 240.0)))
        seg = 2.0 * math.pi * rm / n  # exact butt joints, no overlap
        for i in range(n):
            a = 360.0 * i / n
            lx = math.cos(math.radians(a)) * rm
            ly = math.sin(math.radians(a)) * rm
            # Foundation course (dark stone) with the field course (pavers) on top;
            # different tops, so the foundation's 20 cm proud outer ring reads as an edge.
            f.box("deck_base", "stonedark", lx, ly, -40.0, -14.0, (r1 - r0), seg, yaw=a)
            f.box("deck_field", mk, lx, ly, -14.0, 0.0, (r1 - r0), seg, yaw=a)
    # Foundation drum under the field edge, segmented (a solid drum would span the pool).
    n = 40
    seg = 2.0 * math.pi * DECK_R / n
    for i in range(n):
        a = 360.0 * i / n
        f.box("deck_skirt", "stonedark", math.cos(math.radians(a)) * DECK_R,
              math.sin(math.radians(a)) * DECK_R, -420.0, -40.0, 24.0, seg, yaw=a)
    bump("deck")


def build_deck(f):
    deck_bands(f)


def build_pool(f):
    """The round basin: floor, ring walls from butt-jointed segments, coping ring,
    water, steps, bench, underwater glow."""
    # Floor slab (top at FLOOR_TOP; spans under the walls to their outer faces).
    f.cyl("pool_floor", "palestone", 0.0, 0.0, FLOOR_TOP - 20.0, FLOOR_TOP, POOL_WALL_OUT)
    # Ring walls: N_RING short boxes on the circle, joints staggered course by course,
    # butt-jointed edge to edge (lapped tops flicker); yaw=+a like out_north's rim.
    for course, (z0, z1) in enumerate(((FLOOR_TOP, -60.0), (-60.0, 30.0))):
        n = N_RING
        for i in range(n):
            a = 360.0 * (i + 0.5 * course) / n
            r = POOL_R + 30.0
            lx = math.cos(math.radians(a)) * r
            ly = math.sin(math.radians(a)) * r
            seg = 2.0 * math.pi * r / n  # exact butt joints, no overlap
            f.box(f"pool_wall_{course}", "stone", lx, ly, z0, z1, 60.0, seg, yaw=a)
    # Coping ring: individual limestone caps with 2 cm shadow joints.
    for i in range(N_RING):
        a = 360.0 * i / N_RING
        r = POOL_R + 30.0
        lx = math.cos(math.radians(a)) * r
        ly = math.sin(math.radians(a)) * r
        seg = 2.0 * math.pi * r / N_RING - 2.0
        f.box("pool_cope", "palestone", lx, ly, 30.0, 44.0, 76.0, seg, yaw=a)
    # Water: one slab, its top 30 cm under the deck so the edge reads as a real pool.
    f.cyl("pool_water", "water", 0.0, 0.0, WATER_BOT, WATER_TOP, WATER_R)
    # Submerged entry steps on the east (+lx) side: treads step down toward the
    # pool centre from the coping (outer tread highest, inner tread lowest).
    for i in range(3):
        f.box("pool_step", "palestone", POOL_R - 120.0 - i * 55.0, 0.0,
              FLOOR_TOP + 30.0 + (2 - i) * 38.0, FLOOR_TOP + 68.0 + (2 - i) * 38.0, 55.0, 320.0)
    # Submerged bench ledge along the south side inside the pool (corners clear of
    # the ring walls).
    f.box("pool_bench", "palestone", -80.0, -POOL_R + 160.0, -95.0, -55.0, 560.0, 80.0)
    # Underwater glow lenses on the ring walls just under the surface (emissive only),
    # lapped 1 cm into the wall so they never float off its face.
    for i in range(8):
        a = 360.0 * i / 8.0 + 11.0
        r = POOL_R - 2.0
        f.box("pool_lens", "glowcool", math.cos(math.radians(a)) * r,
              math.sin(math.radians(a)) * r, -70.0, -50.0, 6.0, 40.0, yaw=a)
    # Floor uplights: cool discs glowing through the water.
    for lx, ly in ((200.0, 200.0), (-200.0, -100.0), (100.0, -300.0)):
        f.cyl("pool_up", "glowcool", lx, ly, FLOOR_TOP, FLOOR_TOP + 3.0, 10.0)
    bump("pool")


def build_swimup_bar(f, rng, name):
    """The swim-up bar island at the pool's west edge: counter in the water, submerged
    stools, bartender platform, back shelf with lit bottles, pendants, name sign."""
    # Counter island standing in the water near the west edge (top above the surface):
    # a recessed dark plinth, three stone panels with open joints, a pale top.
    f.box("bar_plinth", "black", -480.0, 0.0, FLOOR_TOP, -110.0, 66.0, 476.0)
    for i, yc in enumerate((-160.0, 0.0, 160.0)):
        f.box(f"bar_body_{i}", "stone", -480.0, yc, -110.0, 110.0, 70.0, 156.0)
    f.box("bar_top", "countertop", -480.0, 0.0, 110.0, 122.0, 110.0, 540.0)
    # Lit strip on the swimmer-side face of the counter top (proud of the face).
    f.box("bar_top_glow", "shelfglow", -422.0, 0.0, 112.0, 118.0, 6.0, 500.0)
    # Brass foot rail on the swimmer (east) side, in the water.
    f.box("bar_rail", "brass", -400.0, 0.0, -60.0, -52.0, 12.0, 440.0)
    for ly in (-210.0, 210.0):
        f.box("bar_rail_arm", "brass", -440.0, ly, -60.0, -52.0, 90.0, 8.0)
    # Four submerged swim-up stools facing the counter (tops just over the water).
    for i, ly in enumerate((-165.0, -55.0, 55.0, 165.0)):
        f.cyl(f"bar_stool_{i}", "stonedark", -280.0, ly, FLOOR_TOP, -8.0, 26.0)
        f.cyl(f"bar_stool_top_{i}", "rattan", -280.0, ly, -8.0, 2.0, 30.0)
    # Submerged bartender platform behind (west of) the counter; corners stay inside
    # the basin (max r 694) so it never touches the ring walls.
    f.box("bar_stand", "palestone", -620.0, 0.0, -95.0, -85.0, 100.0, 360.0)
    # Back shelf on the deck: two dark posts, a back panel, three shelves of bottles.
    f.box("bar_post_l", "blackmetal", -950.0, -260.0, 0.0, 330.0, 14.0, 14.0)
    f.box("bar_post_r", "blackmetal", -950.0, 260.0, 0.0, 330.0, 14.0, 14.0)
    f.box("bar_back", "black", -958.0, 0.0, 0.0, 340.0, 10.0, 560.0)
    # Stone cap on the back panel so its top edge reads finished, not cut off.
    f.box("bar_back_cap", "countertop", -958.0, 0.0, 340.0, 348.0, 22.0, 572.0)
    for s in range(3):
        z = 60.0 + s * 90.0
        f.box(f"bar_shelf_{s}", "countertop", -930.0, 0.0, z, z + 8.0, 46.0, 540.0)
        # Glow strip butted on the shelf top (a gap would read as floating).
        f.box(f"bar_glow_{s}", "shelfglow", -912.0, 0.0, z + 8.0, z + 14.0, 6.0, 520.0)
        for k in range(9):
            ly = -240.0 + k * 60.0 + rng.uniform(-6.0, 6.0)
            h = rng.uniform(22.0, 40.0)
            f.box(f"bar_bottle_{s}_{k}", "bottle", -930.0, ly, z + 8.0, z + 8.0 + h, 12.0, 12.0)
    # Pendant bar over the counter on two posts, so the pendant wires hang from
    # something real instead of the sky.
    f.box("bar_post_w_l", "blackmetal", -480.0, -260.0, 110.0, 470.0, 14.0, 14.0)
    f.box("bar_post_w_r", "blackmetal", -480.0, 260.0, 110.0, 470.0, 14.0, 14.0)
    f.box("bar_pendant_bar", "blackmetal", -480.0, 0.0, 464.0, 472.0, 20.0, 534.0)
    # Pendant glows over the counter + a warm shadowless light at the bar.
    for ly in (-150.0, 0.0, 150.0):
        f.cyl("bar_pendant_wire", "black", -480.0, ly, 320.0, 470.0, 1.5)
        f.ell("bar_pendant", "bulb", -480.0, ly, 300.0, 10.0, 10.0, 13.0)
    f.light("bar_light", -480.0, 0.0, 330.0, 700.0, 1800.0, rgb=(255, 190, 120))
    # The pool's name on the back panel, facing the deck and pool (+lx).
    f.text("bar_name", name, -950.0, 0.0, 292.0, 42.0, (255, 220, 170), yaw=0.0)
    bump("swim-up bar")


def build_moon_globe(f):
    """The moon marker: a glowing white sphere on a dark pole with cool uplights."""
    f.cyl("moon_pole", "blackmetal", 1060.0, -1060.0, 0.0, 420.0, 10.0)
    f.cyl("moon_collar", "brass", 1060.0, -1060.0, 420.0, 436.0, 16.0)
    f.ell("moon_globe", "foam", 1060.0, -1060.0, 520.0, 85.0, 85.0, 85.0)
    for dx, dy in ((140.0, 0.0), (0.0, 140.0), (-140.0, 0.0)):
        f.box("moon_uplight", "glowcool", 1060.0 + dx, -1060.0 + dy, 2.0, 14.0, 30.0, 30.0)
    bump("moon globe")


def build_sundeck(f, rng):
    """Loungers facing the water, tables, umbrellas, planters, fire bowl and lights.
    Lounger backs point outward (yaw=a) so feet and faces turn toward the pool."""
    # Five loungers on the east arc facing the pool, with side tables + umbrellas.
    for i, a in enumerate((-50.0, -25.0, 0.0, 25.0, 50.0)):
        lx = math.cos(math.radians(a)) * 1150.0
        ly = math.sin(math.radians(a)) * 1150.0
        lounger(f, rng, lx, ly, a)
        side_table(f, lx + math.cos(math.radians(a)) * 170.0, ly + math.sin(math.radians(a)) * 170.0)
        if i % 2 == 0:
            umbrella(f, lx + math.cos(math.radians(a)) * 300.0, ly + math.sin(math.radians(a)) * 300.0, 0.0)
    # Fire bowl on the front deck (stone drum, emissive coals, brass rim).
    f.cyl("fire_bowl", "stonedark", 1250.0, 550.0, 0.0, 60.0, 55.0)
    f.cyl("fire_coals", "glowwarm", 1250.0, 550.0, 60.0, 72.0, 42.0)
    f.cyl("fire_rim", "brass", 1250.0, 550.0, 60.0, 68.0, 56.0)
    # Palms in planters at the deck rim, shrubs along the rim (all fully on the deck).
    for lx, ly in [(1450.0, 480.0), (-300.0, 1440.0), (-300.0, -1440.0), (870.0, -1210.0)]:
        planter_palm(f, rng, lx, ly)
    for lx, ly in [(1400.0, -600.0), (580.0, 1400.0), (580.0, -1400.0)]:
        shrub_clump(f, rng, lx, ly)
    # Festoon strings across the deck on three poles + warm deck light.
    f.cyl("fest_pole_a", "blackmetal", -1200.0, -900.0, 0.0, 340.0, 6.0)
    f.cyl("fest_pole_b", "blackmetal", -1200.0, 900.0, 0.0, 340.0, 6.0)
    f.cyl("fest_pole_c", "blackmetal", 1300.0, 0.0, 0.0, 340.0, 6.0)
    festoon(f, -1200.0, -900.0, 1300.0, 0.0, 335.0)
    festoon(f, -1200.0, 900.0, 1300.0, 0.0, 335.0)
    f.light("deck_light", 400.0, 0.0, 380.0, 600.0, 2200.0, rgb=(255, 200, 140))
    f.light("water_light", 0.0, 0.0, 320.0, 900.0, 2200.0, rgb=(150, 200, 255))
    # Bollards along the deck entry edge (world-space line behind the bar).
    x0, y0 = f.world(-1350.0, -600.0)
    x1, y1 = f.world(-1350.0, 600.0)
    for i in range(4):
        t = i / 3.0
        lantern_bollard(f.b, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, f.oz)
    bump("sun deck")


# ------------------------------------------------------------------ site search
def block_centre(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def front_yaw(block):
    """The cardinal yaw facing the district centre (r3_resort's convention)."""
    cx, cy = block_centre(block)
    tx, ty = DP.DISTRICTS["resort"]["centre"]
    dx, dy = tx - cx, ty - cy
    if abs(dx) >= abs(dy):
        return 0.0 if dx > 0 else 180.0
    return 90.0 if dy > 0 else -90.0


SAMPLE_RINGS = (0.0, 500.0, 1000.0, 1450.0, 1600.0)
SAMPLE_SPOKES = 8


def try_spot(clear, cx, cy, yaw, where):
    """Ground/keep-out probe for one candidate centre. Returns (mn, mx) or (None, why)."""
    if keepout(cx, cy):
        return None, "river walk keep-out"
    for r in (DECK_R,):
        for k in range(8):
            a = 45.0 * k + yaw
            if keepout(cx + math.cos(math.radians(a)) * r, cy + math.sin(math.radians(a)) * r):
                return None, "river walk keep-out (rim)"
    zs = []
    for r in SAMPLE_RINGS:
        spokes = 1 if r == 0.0 else SAMPLE_SPOKES
        for k in range(spokes):
            a = math.radians(360.0 * k / spokes)
            z = land(clear, cx + math.cos(a) * r, cy + math.sin(a) * r)
            if z is None:
                return None, "no dry ground"
            zs.append(z)
    mn, mx = min(zs), max(zs)
    if mx - mn > FLAT_TOL:
        return None, f"ground spread {mx - mn:.0f} over {FLAT_TOL:.0f}"
    return (mn, mx), ""


def find_spots(clear):
    """The first WANT accepted spots on resort blocks, one per block, centre-out."""
    found = []
    tally = {}
    blocks = DP.theme_blocks("resort")
    centre = DP.DISTRICTS["resort"]["centre"]
    order = sorted(blocks, key=lambda bl: math.hypot(block_centre(bl)[0] - centre[0],
                                                     block_centre(bl)[1] - centre[1]))
    for block in order:
        if len(found) >= WANT:
            break
        yaw = front_yaw(block)
        cxb, cyb = block_centre(block)
        bx0, bx1, by0, by1 = OP.block(block)
        lim = min(bx1 - bx0, by1 - by0) / 2.0 - SITE_HALF - 1200.0
        offs = [(0.0, 0.0)]
        for step in (1200.0, 2400.0):
            if lim >= step:
                for dx, dy in ((step, 0.0), (-step, 0.0), (0.0, step), (0.0, -step)):
                    offs.append((dx, dy))
        for dx, dy in offs:
            if len(found) >= WANT:
                break
            cx, cy = cxb + dx, cyb + dy
            if any(math.hypot(cx - s["cx"], cy - s["cy"]) < MIN_SPACING for s in found):
                continue
            got, reason = try_spot(clear, cx, cy, yaw, f"resort block {block}")
            if got is None:
                tally[reason] = tally.get(reason, 0) + 1
                continue
            mn, mx = got
            ex = SITE_HALF + 50.0
            if not clear.is_clear(cx - ex, cx + ex, cy - ex, cy + ex, mn - 200.0, mx + CLAIM_TOP,
                                  what=f"moon pool site resort {block}"):
                tally["clearance blocked"] = tally.get("clearance blocked", 0) + 1
                continue
            clear.claim(cx - ex, cx + ex, cy - ex, cy + ex, mn - 200.0, mx + CLAIM_TOP)
            found.append({"cx": cx, "cy": cy, "yaw": yaw, "mn": mn, "mx": mx,
                          "where": f"resort block {block}"})
            log(f"site {len(found)}: '{NAMES[len(found) - 1]}' on {block} at ({cx:.0f}, {cy:.0f}) "
                f"yaw {yaw:.0f}, ground {mn:.0f}..{mx:.0f}")
            break  # one moon pool per block; move on so they spread over the resort
    if tally:
        log("spot rejections: " + ", ".join(f"{k} {v}" for k, v in sorted(tally.items())))
    return found


# ------------------------------------------------------------------ run
def build_site(batch, spot, name, rng):
    f = Frame(batch, spot["cx"], spot["cy"], spot["mx"], spot["yaw"])
    build_deck(f)
    build_pool(f)
    build_swimup_bar(f, rng, name)
    build_moon_globe(f)
    build_sundeck(f, rng)
    log(f"built '{name}' at ({spot['cx']:.0f}, {spot['cy']:.0f}) yaw {spot['yaw']:.0f} "
        f"on {spot['where']}: deck top {spot['mx']:.1f}")


def run():
    load_materials()            # before anything is destroyed: a missing asset stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    spots = find_spots(clear)
    if not spots:
        SKIPPED.append("no clear site: nothing built")
        log("WARNING: no candidate site passed; nothing was built")
        return

    batch = Batch()
    for i, spot in enumerate(spots):
        rng = random.Random(7580 + i)
        build_site(batch, spot, NAMES[i], rng)
    batch.flush()
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + ("; ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")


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
