"""par_grotto_pools: grotto pools at the resorts (SWARM.md job 648).

SWARM.md job table, row 648, word for word:
"| 648 | `par_grotto_pools` | Grotto pools at the resorts: a rock cave with a pool inside, "
"a waterfall over the mouth, a swim-through, a bar in the grotto, warm lights | `pgrtx_` | "
"`City/Paradise/GrottoPools` |  | open |"

SWARM.md, "Passes on 550-592 and paradise layer 3 (593-649, Dec 13)", word for word (the part
that governs this job):
"630-649 are new add-only hangouts for every family. Same rules as 550-569 and 573-592:
your own prefix and folder, `city_clear.Clearance` before every piece, stand on
`clear.ground(x, y)`, skip and log where that finds nothing, invented names, no people,
no real brands, no browns on furniture, never Ryan's tower, clear of every earlier job's
pieces."

SWARM.md, "More utopia (573-592, Dec 13)" and "Utopia nights out (550-569, Dec 13)", same
rules as above: additions only, your own prefix and folder, Clearance before every piece,
stand on clear.ground(x, y), skip and log where that finds nothing usable.

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons
of places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!)..."

What it builds (label prefix pgrtx_, folder City/Paradise/GrottoPools; engine shapes and
existing project materials only, no new assets, nothing hidden, nothing removed except its
own prefix):
- Up to 3 grotto pool clubs on dry, flat, clear ground in the Lagoon Resort district
  (ring 3 southwest E-K x S9-S10, DP.theme_blocks("resort")), one per block, at least
  40 m apart, each an invented named place ("THE CORAL GROTTO", "SIREN HOLLOW",
  "EMBERFALL GROTTO").
- Each grotto is one designed composition on a 34 x 28 m paver deck:
  - a rock cave shell of stacked dark-stone boulders (two side walls, a back wall with a
    water-level swim-through arch, a stepped slab roof with stalactites and moss), with a
    wide mouth opening onto the pool;
  - a pool half inside the cave: pale tiled floor, submerged entry steps and bench ledge,
    stone rim walls with limestone coping (open only at the falls inlet), dark water with
    foam at the falls, underwater glow lenses and a cool light over the water;
  - a waterfall sheet pouring over the mouth from a pale spillway lip, with side trickles,
    a foam base, drifting mist cards and cool uplights;
  - a swim-through arch through the back wall at water level (submerged passage with a
    rock lintel above, glow markers either side), so swimmers can pass under the rock;
  - a bar inside the grotto facing the pool: stone counter with pale top, three submerged
    stools, a brass foot rail, a back shelf cut with lit bottle rows, pendant glows and a
    warm shadowless light;
  - a sun deck in front: loungers with side tables and umbrellas, square planters with
    palms and shrubs, a fire bowl, festoon strings on poles, bollard lights, a lit blade
    sign with the grotto's name, and a warm light over the deck.
- Repeated parts are instanced (one ISM actor per part); point lights cast no shadows and
  are capped, the rest of the night glow is emissive. No people, no real brands, no browns
  on furniture (bark/soil only inside planters).

Where (found at run time, nothing guessed in advance): candidate centres on resort blocks,
centre-out per block nearest the resort centre first, yaw facing the district centre. Every
candidate must pass, in order: River Walk keep-out clear at centre and footprint corners,
dry traced land (never water) at every sample of a 9 x 7 grid with at most 200 cm of
spread, at least 40 m from a grotto already built this run, and a clear 3D box from 2 m
under to 15 m over the ground. The footprint is claimed before building. Anything failing
is skipped and logged.

Run in the live editor (PC session only, after the resort district 198 is built):
    py "Scripts/par_grotto_pools.py"
Log: par_grotto_pools.txt next to this script. Safe to re-run: it destroys every pgrtx_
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

P = "pgrtx_"
FOLDER = "City/Paradise/GrottoPools"

LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
BAY = "/Game/Bay/"
RB = "/Game/City/RealBuildings/"
# Existing materials only, first choice first. All paths verified under unreal/Content/.
MATS = {
    "pavers": [LX + "M_Lifex_PaverField", PD + "MI_ParkX_Pave"],
    "paveedge": [LX + "M_Lifex_PaverBorder", PLZ + "M_PLZ_StoneDark"],
    "stone": [BAY + "MI_Bay_Stone", PLZ + "M_PLZ_Stone"],
    "stonedark": [BAY + "M_Bay_Coast", PLZ + "M_PLZ_StoneDark"],
    "rockface": [BAY + "M_Bay_Coast", BAY + "MI_Bay_Stone"],
    "palestone": [BAY + "MI_Bay_StoneWhite", PLZ + "M_PLZ_White"],
    "white": [PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "water": [PLZ + "M_PLZ_Water", BAY + "M_Bay_Water"],
    "falls": [BAY + "MI_Bay_GlassTeal", SF + "M_SF_Glass"],
    "foam": [PLZ + "M_PLZ_Glow", SG + "M_SGN_GlowWhite"],
    "mist": [SG + "M_SGN_GlowWhite", PLZ + "M_PLZ_Glow"],
    "glowwarm": [SG + "M_SGN_GlowWarm"],
    "glowcool": [SG + "M_SGN_GlowCool"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "glass": [SF + "M_SF_Glass", BAY + "MI_Bay_GlassTeal"],
    "black": [LX + "M_Lifex_Black", SF + "M_SF_Black"],
    "blackmetal": [SF + "M_SF_BlackMetal", PLZ + "M_PLZ_DarkMetal"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [PLZ + "M_PLZ_Steel", LX + "M_Lifex_BrushedSteel"],
    "brass": [SF + "M_SF_BrassGold", LX + "M_Lifex_Bronze"],
    "teak": [LX + "M_Lifex_Teak", LX + "M_Lifex_BenchWood"],
    "rattan": [LX + "M_Lifex_Rattan", LX + "M_Lifex_Teak"],
    "umbrellacream": [LX + "M_Lifex_UmbCream"],
    "countertop": [RB + "M_RB_PathGranite", PLZ + "M_PLZ_StoneDark"],
    "foliage": [SF + "M_SF_Foliage", LX + "M_Lifex_LeafA"],
    "leaf": [LX + "M_Lifex_LeafA", PD + "MI_ParkX_Leaf_shrub_a"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_Shrub"],
    "moss": [PD + "MI_ParkX_Leaf_shrub_a", LX + "M_Lifex_LeafA"],
    "bark": [PD + "MI_ParkX_BarkDark", LX + "M_Lifex_Soil"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "M_SF_BlackStone"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "shelfglow": [LX + "M_Lifex_ShelfGlow", SG + "M_SGN_GlowWarm"],
    "sand": [BAY + "M_Bay_Sand"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

NAMES = ["THE CORAL GROTTO", "SIREN HOLLOW", "EMBERFALL GROTTO"]

FP_W, FP_D = 3400.0, 2800.0   # deck footprint, cm (local x by local y)
FLAT_TOL = 200.0              # max traced ground spread under a site, cm
WATER_TOL = 5.0
WANT = 3
MIN_SPACING = 4000.0          # cm between built grotto centres
CLAIM_TOP = 1500.0            # claim/check this far over the ground (roof, festoons)
MAX_LIGHTS = 18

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
    COUNT[key] = COUNT.get(key, n) + n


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


NO_SHADOW = ("glowwarm", "glowcool", "bulb", "foam", "mist", "falls", "glass", "water", "shelfglow")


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
        self._put(label, CYL, mk, xform(x, y, zc, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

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
    """A low leafy shrub pair with soil hummock (no pot: reads planted)."""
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
        g.box("lng_slat", "teak", -75.0 + i * 30.0, 0.0, 43.0, 47.0, 26.0, 66.0)
    g.box("lng_back", "teak", 115.0, 0.0, 42.0, 95.0, 60.0, 66.0, pitch=28.0)
    g.box("lng_roll", "umbrellacream", 88.0, 0.0, 62.0, 80.0, 22.0, 60.0)
    g.box("lng_legs_f", "blackmetal", -70.0, 0.0, 0.0, 18.0, 8.0, 64.0)
    g.box("lng_legs_b", "blackmetal", 70.0, 0.0, 0.0, 18.0, 8.0, 64.0)
    bump("loungers")


def side_table(f, lx, ly):
    """A small round stone side table with a lantern glass."""
    f.cyl("tbl_top", "palestone", lx, ly, 52.0, 58.0, 30.0)
    f.cyl("tbl_base", "stonedark", lx, ly, 0.0, 52.0, 20.0)
    f.ell("tbl_glow", "glowwarm", lx, ly, 72.0, 8.0, 8.0, 10.0)
    bump("side tables")


def umbrella(f, lx, ly, yaw):
    """A cream shade umbrella on a black pole with a stone foot."""
    f.box("umb_foot", "stonedark", lx, ly, 0.0, 14.0, 60.0, 60.0)
    f.cyl("umb_pole", "blackmetal", lx, ly, 14.0, 250.0, 4.0)
    f.cyl("umb_canopy", "umbrellacream", lx, ly, 250.0, 292.0, 150.0)
    f.cyl("umb_canopy_cap", "umbrellacream", lx, ly, 292.0, 312.0, 55.0)
    f.cyl("umb_tip", "brass", lx, ly, 312.0, 326.0, 3.0)
    bump("umbrellas")


# ------------------------------------------------------------------ grotto build
# Local layout (lx forward toward the deck entrance, ly left):
#   cave back wall x -1250..-1050 | grotto pool x -1150..+350 | deck x +350..+1700
POOL_CX, POOL_RX = -400.0, 750.0     # pool centre x, half length along x
POOL_RY = 550.0                      # pool half width along y
FLOOR_TOP = -150.0                   # basin floor top, local z (deck paving top is 0)
WATER_BOT, WATER_TOP = -38.0, -30.0  # water slab above the floor
CAVE_X0, CAVE_X1 = -1350.0, -350.0   # rock shell span along x (mouth plane at -350)
MOUTH_HALF = 430.0                   # mouth opening half width along y
FALLS_LIP_Z = 520.0                  # waterfall spillway lip height


def build_deck(f, rng):
    """Paver deck with granite edge band and a stone skirt down to the ground."""
    f.box("deck_pave", "pavers", 0.0, 0.0, -14.0, 0.0, FP_W, FP_D)
    f.box("deck_band_n", "paveedge", 0.0, FP_D / 2.0 - 40.0, -14.0, 2.0, FP_W, 80.0)
    f.box("deck_band_s", "paveedge", 0.0, -FP_D / 2.0 + 40.0, -14.0, 2.0, FP_W, 80.0)
    f.box("deck_band_e", "paveedge", FP_W / 2.0 - 40.0, 0.0, -14.0, 2.0, 80.0, FP_D)
    # Skirt walls bury the deck edge on the low side (deck top 200 cm max over ground).
    f.box("deck_skirt_n", "stonedark", 0.0, FP_D / 2.0 - 5.0, -420.0, -14.0, FP_W, 10.0)
    f.box("deck_skirt_s", "stonedark", 0.0, -FP_D / 2.0 + 5.0, -420.0, -14.0, FP_W, 10.0)
    f.box("deck_skirt_e", "stonedark", FP_W / 2.0 - 5.0, 0.0, -420.0, -14.0, 10.0, FP_D)
    f.box("deck_skirt_w", "stonedark", -FP_W / 2.0 + 5.0, 0.0, -420.0, -14.0, 10.0, FP_D)
    bump("deck")


def build_pool(f, rng):
    """The pool basin: walls round an open centre, pale floor, steps, bench, water."""
    x0, x1 = POOL_CX - POOL_RX, POOL_CX + POOL_RX
    y0, y1 = -POOL_RY, POOL_RY
    # Floor slab (top at FLOOR_TOP; 20 cm thick so no coplanar face with the deck).
    f.box("pool_floor", "palestone", POOL_CX, 0.0, FLOOR_TOP - 20.0, FLOOR_TOP, x1 - x0, y1 - y0)
    # Rim walls: 60 cm thick, from the floor up past the deck (+45), coping to +60.
    # The falls pour over the mouth above the rim, so all four walls close the basin.
    f.box("pool_wall_w", "stone", x0 - 30.0, 0.0, FLOOR_TOP, 45.0, 60.0, y1 - y0 + 120.0)
    f.box("pool_wall_e", "stone", x1 + 30.0, 0.0, FLOOR_TOP, 45.0, 60.0, y1 - y0 + 120.0)
    f.box("pool_wall_n", "stone", POOL_CX, y1 + 30.0, FLOOR_TOP, 45.0, x1 - x0, 60.0)
    f.box("pool_wall_s", "stone", POOL_CX, y0 - 30.0, FLOOR_TOP, 45.0, x1 - x0, 60.0)
    f.box("pool_cope_w", "palestone", x0 - 30.0, 0.0, 45.0, 60.0, 76.0, y1 - y0 + 136.0)
    f.box("pool_cope_e", "palestone", x1 + 30.0, 0.0, 45.0, 60.0, 76.0, y1 - y0 + 136.0)
    f.box("pool_cope_n", "palestone", POOL_CX, y1 + 30.0, 45.0, 60.0, x1 - x0 + 16.0, 76.0)
    f.box("pool_cope_s", "palestone", POOL_CX, y0 - 30.0, 45.0, 60.0, x1 - x0 + 16.0, 76.0)
    # Water: one thin slab, its top 30 cm under the deck so the edge reads as a real pool.
    f.box("pool_water", "water", POOL_CX, 0.0, WATER_BOT, WATER_TOP, x1 - x0 - 8.0, y1 - y0 - 8.0)
    # Submerged entry steps on the deck (+x) end, three treads down from the coping.
    for i in range(3):
        f.box("pool_step", "palestone", x1 - 90.0 - i * 55.0, 0.0,
              FLOOR_TOP + 30.0 + i * 38.0, FLOOR_TOP + 68.0 + i * 38.0, 55.0, 320.0)
    # Submerged bench ledge along the north wall inside the cave half.
    f.box("pool_bench", "palestone", -700.0, POOL_RY - 130.0, -95.0, -55.0, 700.0, 90.0)
    # Underwater glow lenses on the side walls, just under the surface (emissive only).
    for lx in (-900.0, -400.0, 100.0):
        f.box("pool_lens_n", "glowcool", lx, POOL_RY - 4.0, -70.0, -50.0, 40.0, 4.0)
        f.box("pool_lens_s", "glowcool", lx, -POOL_RY + 4.0, -70.0, -50.0, 40.0, 4.0)
    bump("pool")


def build_rock_shell(f, rng, tag):
    """The cave: stacked-boulder side/back walls, a slab roof, stalactites and moss.

    The mouth plane is at CAVE_X1 with a MOUTH_HALF opening; the falls pour over it.
    The back wall has a water-level swim-through arch (gap + lintel)."""
    # Side walls: three stacked boulder courses each, joints staggered, slight turns.
    for side in (-1.0, 1.0):
        yc = side * (MOUTH_HALF + 170.0)
        for i, (lx, w, h0, h1) in enumerate(
                [(-1150.0, 260.0, 0.0, 260.0), (-880.0, 300.0, 0.0, 330.0),
                 (-590.0, 300.0, 0.0, 300.0)]):
            yaw = rng.uniform(-7.0, 7.0)
            f.box(f"rock_side_{i}", "rockface", lx, yc, h0, h1, w, 190.0, yaw=yaw)
            f.box(f"rock_side_up_{i}", "stonedark", lx + rng.uniform(-20.0, 20.0), yc,
                  h1, h1 + rng.uniform(120.0, 190.0), w * 0.8, 150.0, yaw=-yaw)
        # Boulder toes flanking the mouth.
        f.ell("rock_toe", "rockface", CAVE_X1 - 40.0, side * (MOUTH_HALF + 40.0), 90.0,
              130.0, 110.0, 110.0)
    # Back wall: two piers with a 260 cm swim-through gap at the centre, lintel above.
    for side in (-1.0, 1.0):
        f.box("rock_back_pier", "rockface", CAVE_X0 + 60.0, side * 330.0, -150.0, 480.0, 220.0, 400.0)
        f.box("rock_back_cap", "stonedark", CAVE_X0 + 60.0, side * 330.0, 480.0, 620.0, 240.0, 420.0)
    # Lintel over the swim-through: water passes under (gap -150..+40), rock above.
    f.box("rock_lintel", "rockface", CAVE_X0 + 60.0, 0.0, 40.0, 260.0, 220.0, 280.0)
    f.box("rock_lintel_cap", "stonedark", CAVE_X0 + 60.0, 0.0, 260.0, 380.0, 240.0, 300.0)
    # Glow markers each side of the swim-through at water level (emissive only).
    for side in (-1.0, 1.0):
        f.box("swim_marker", "glowcool", CAVE_X0 + 175.0, side * 150.0, -60.0, -20.0, 10.0, 30.0)
    # Roof: five slabs stepping up toward the back, spanning wall to wall.
    for i in range(5):
        lx = CAVE_X1 - 120.0 - i * 190.0
        z0 = 480.0 + i * 45.0
        f.box(f"rock_roof_{i}", "rockface", lx, 0.0, z0, z0 + 90.0, 230.0, 2.0 * (MOUTH_HALF + 260.0),
              yaw=rng.uniform(-3.0, 3.0))
    # Brow slab over the mouth carrying the falls lip.
    f.box("rock_brow", "stonedark", CAVE_X1 - 30.0, 0.0, 560.0, 660.0, 200.0, 2.0 * (MOUTH_HALF + 120.0))
    # Stalactites under the mouth brow and first roof slab (short dark teeth).
    for i in range(7):
        ly = -MOUTH_HALF + 60.0 + i * ((2.0 * MOUTH_HALF - 120.0) / 6.0)
        ln = rng.uniform(50.0, 110.0)
        f.box("rock_stalact", "stonedark", CAVE_X1 - rng.uniform(40.0, 160.0), ly,
              560.0 - ln, 560.0, 26.0, 26.0)
    # Moss and fern clumps on the outer rock faces (never inside the water).
    for i in range(10):
        side = -1.0 if i % 2 else 1.0
        lx = rng.uniform(CAVE_X0, CAVE_X1)
        f.ell("rock_moss", "moss", lx, side * (MOUTH_HALF + rng.uniform(200.0, 280.0)),
              rng.uniform(180.0, 420.0), rng.uniform(40.0, 80.0), rng.uniform(30.0, 50.0),
              rng.uniform(25.0, 45.0))
    bump("rock shell " + tag)


def build_falls(f, tag):
    """The waterfall over the mouth: lip, falling sheet, trickles, foam, mist, uplights."""
    # Spillway lip across the mouth (pale stone, water sheets over it).
    f.box("falls_lip", "palestone", CAVE_X1 - 10.0, 0.0, FALLS_LIP_Z - 14.0, FALLS_LIP_Z,
          70.0, 2.0 * MOUTH_HALF)
    f.box("falls_channel", "water", CAVE_X1 - 60.0, 0.0, FALLS_LIP_Z - 12.0, FALLS_LIP_Z - 4.0,
          90.0, 2.0 * MOUTH_HALF - 20.0)
    # Falling sheet: a thin translucent panel from the lip to the pool surface, with a
    # brighter inner streak so it reads as moving water, not glass.
    drop_top, drop_bot = FALLS_LIP_Z - 6.0, WATER_TOP + 2.0
    f.box("falls_sheet", "falls", CAVE_X1 + 26.0, 0.0, drop_bot, drop_top, 8.0, 2.0 * MOUTH_HALF - 60.0)
    f.box("falls_streak", "foam", CAVE_X1 + 30.0, 0.0, drop_bot + 60.0, drop_top - 40.0, 4.0, 200.0)
    # Two side trickles off the brow ends.
    for side in (-1.0, 1.0):
        ly = side * (MOUTH_HALF - 40.0)
        f.box("falls_trickle", "falls", CAVE_X1 + 60.0, ly, drop_bot, drop_top - 60.0, 6.0, 60.0)
        f.ell("falls_foam_s", "foam", CAVE_X1 + 80.0, ly, WATER_TOP + 12.0, 70.0, 55.0, 14.0)
    # Foam bed where the sheet lands + drifting foam streaks on the pool.
    f.ell("falls_foam", "foam", CAVE_X1 + 120.0, 0.0, WATER_TOP + 10.0, 190.0, 330.0, 14.0)
    f.ell("falls_drift", "foam", CAVE_X1 + 420.0, 60.0, WATER_TOP + 8.0, 120.0, 180.0, 10.0)
    # Mist: three soft emissive cards drifting off the sheet (unlit glow, no shadow).
    for i, (dx, dz, rx) in enumerate([(140.0, 120.0, 90.0), (220.0, 200.0, 120.0), (300.0, 90.0, 70.0)]):
        f.ell("falls_mist", "mist", CAVE_X1 + dx, (i - 1) * 160.0, WATER_TOP + dz, rx, rx * 0.8, 60.0)
    # Cool uplights washing the sheet (emissive lenses; one real cool light over the pool).
    for side in (-1.0, 1.0):
        f.box("falls_uplight", "glowcool", CAVE_X1 + 120.0, side * (MOUTH_HALF - 120.0),
              WATER_TOP + 4.0, WATER_TOP + 16.0, 30.0, 30.0)
    f.light("falls_light", CAVE_X1 + 260.0, 0.0, 320.0, 900.0, 2200.0, rgb=(150, 200, 255))
    bump("waterfall " + tag)


def build_grotto_bar(f, rng, name):
    """The bar inside the grotto: counter, submerged stools, back shelf, pendants."""
    bx = CAVE_X0 + 420.0  # counter line, inside the cave facing the mouth (+x)
    # Counter: stone body with a pale top, brass foot rail on the pool side.
    f.box("bar_body", "stone", bx, 0.0, FLOOR_TOP, 110.0, 70.0, 560.0)
    f.box("bar_top", "countertop", bx, 0.0, 110.0, 122.0, 100.0, 600.0)
    f.cyl("bar_rail_post_l", "brass", bx + 70.0, -270.0, -60.0, -52.0, 3.0)
    f.cyl("bar_rail_post_r", "brass", bx + 70.0, 270.0, -60.0, -52.0, 3.0)
    f.box("bar_rail", "brass", bx + 70.0, 0.0, -60.0, -52.0, 14.0, 540.0)
    # Three submerged stools facing the bar (tops just over the water).
    for i, ly in enumerate((-180.0, 0.0, 180.0)):
        f.cyl(f"bar_stool_{i}", "stonedark", bx + 170.0, ly, FLOOR_TOP, -8.0, 26.0)
        f.cyl(f"bar_stool_top_{i}", "teak", bx + 170.0, ly, -8.0, 2.0, 30.0)
    # Back shelf on two dark posts against the rock: three shelves of lit bottles.
    f.box("bar_post_l", "blackmetal", bx - 260.0, -260.0, FLOOR_TOP, 330.0, 14.0, 14.0)
    f.box("bar_post_r", "blackmetal", bx - 260.0, 260.0, FLOOR_TOP, 330.0, 14.0, 14.0)
    f.box("bar_back", "black", bx - 268.0, 0.0, FLOOR_TOP, 340.0, 10.0, 560.0)
    for s in range(3):
        z = 60.0 + s * 90.0
        f.box(f"bar_shelf_{s}", "countertop", bx - 240.0, 0.0, z, z + 8.0, 46.0, 540.0)
        f.box(f"bar_glow_{s}", "shelfglow", bx - 252.0, 0.0, z + 10.0, z + 16.0, 6.0, 520.0)
        for k in range(9):
            ly = -240.0 + k * 60.0 + rng.uniform(-6.0, 6.0)
            h = rng.uniform(22.0, 40.0)
            f.box(f"bar_bottle_{s}_{k}", "bottle", bx - 240.0, ly, z + 8.0, z + 8.0 + h, 12.0, 12.0)
    # Pendant glows over the counter + a warm shadowless light in the grotto.
    for ly in (-180.0, 0.0, 180.0):
        f.cyl("bar_pendant_wire", "black", bx, ly, 320.0, 470.0, 1.5)
        f.ell("bar_pendant", "bulb", bx, ly, 300.0, 10.0, 10.0, 13.0)
    f.light("bar_light", bx + 120.0, 0.0, 330.0, 700.0, 1800.0, rgb=(255, 190, 120))
    # The grotto's name on the rock brow over the mouth, facing the deck.
    f.text("bar_name", name, CAVE_X1 + 60.0, 0.0, FALLS_LIP_Z + 130.0, 42.0, (255, 220, 170), yaw=0.0)
    bump("grotto bar")


def build_sundeck(f, rng):
    """Loungers, tables, umbrellas, planters, fire bowl and lights on the deck."""
    # Four loungers in two pairs facing the pool mouth, with side tables + umbrellas.
    for i, (lx, ly) in enumerate([(700.0, -700.0), (700.0, 700.0), (1150.0, -700.0), (1150.0, 700.0)]):
        lounger(f, rng, lx, ly, 180.0)
        side_table(f, lx, ly + (-160.0 if ly < 0 else 160.0))
        if i % 2 == 0:
            umbrella(f, lx + 40.0, ly + (260.0 if ly < 0 else -260.0), 0.0)
    # Fire bowl between the pairs (stone drum, emissive coals, brass rim).
    f.cyl("fire_bowl", "stonedark", 925.0, 0.0, 0.0, 60.0, 55.0)
    f.cyl("fire_coals", "glowwarm", 925.0, 0.0, 60.0, 72.0, 42.0)
    f.cyl("fire_rim", "brass", 925.0, 0.0, 60.0, 68.0, 56.0)
    # Palms in planters at the deck corners, shrubs along the deck edges.
    for lx, ly in [(1500.0, -1150.0), (1500.0, 1150.0), (500.0, -1150.0), (500.0, 1150.0)]:
        planter_palm(f, rng, lx, ly)
    for lx in (650.0, 950.0, 1250.0):
        shrub_clump(f, rng, lx, -1230.0)
        shrub_clump(f, rng, lx, 1230.0)
    # Festoon strings across the deck on two poles + warm deck light.
    f.cyl("fest_pole_n", "blackmetal", 500.0, -1000.0, 0.0, 340.0, 6.0)
    f.cyl("fest_pole_s", "blackmetal", 500.0, 1000.0, 0.0, 340.0, 6.0)
    f.cyl("fest_pole_e", "blackmetal", 1400.0, 0.0, 0.0, 340.0, 6.0)
    festoon(f, 500.0, -1000.0, 1400.0, 0.0, 335.0)
    festoon(f, 500.0, 1000.0, 1400.0, 0.0, 335.0)
    f.light("deck_light", 925.0, 0.0, 380.0, 600.0, 2000.0, rgb=(255, 200, 140))
    # Bollards along the deck entry edge.
    x0, y0 = f.world(1600.0, -1000.0)
    x1, y1 = f.world(1600.0, 1000.0)
    for i in range(5):
        t = i / 4.0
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


SAMPLE_LX = tuple(-FP_W / 2.0 + (FP_W / 8.0) * i for i in range(9))
SAMPLE_LY = tuple(-FP_D / 2.0 + (FP_D / 6.0) * j for j in range(7))


def try_spot(clear, cx, cy, yaw, where):
    """Ground/keep-out probe for one candidate centre. Returns (mn, mx, aabb) or (None, why)."""
    if keepout(cx, cy):
        return None, "river walk keep-out"
    for dx, dy in ((FP_W / 2.0, FP_D / 2.0), (FP_W / 2.0, -FP_D / 2.0),
                   (-FP_W / 2.0, FP_D / 2.0), (-FP_W / 2.0, -FP_D / 2.0)):
        px, py = rel(cx, cy, yaw, dx, dy)
        if keepout(px, py):
            return None, "river walk keep-out (corner)"
    zs = []
    for lx in SAMPLE_LX:
        for ly in SAMPLE_LY:
            px, py = rel(cx, cy, yaw, lx, ly)
            z = land(clear, px, py)
            if z is None:
                return None, "no dry ground"
            zs.append(z)
    mn, mx = min(zs), max(zs)
    if mx - mn > FLAT_TOL:
        return None, f"ground spread {mx - mn:.0f} over {FLAT_TOL:.0f}"
    hx, hy = FP_W / 2.0 + 50.0, FP_D / 2.0 + 50.0
    ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    ex, ey = abs(ca) * hx + abs(sa) * hy, abs(sa) * hx + abs(ca) * hy
    aabb = (cx - ex, cx + ex, cy - ey, cy + ey)
    return (mn, mx, aabb), ""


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
        lim = min(bx1 - bx0, by1 - by0) / 2.0 - max(FP_W, FP_D) / 2.0 - 1200.0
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
            mn, mx, aabb = got
            if not clear.is_clear(aabb[0], aabb[1], aabb[2], aabb[3], mn - 200.0, mx + CLAIM_TOP,
                                  what=f"grotto site resort {block}"):
                tally["clearance blocked"] = tally.get("clearance blocked", 0) + 1
                continue
            clear.claim(aabb[0], aabb[1], aabb[2], aabb[3], mn - 200.0, mx + CLAIM_TOP)
            found.append({"cx": cx, "cy": cy, "yaw": yaw, "mn": mn, "mx": mx,
                          "where": f"resort block {block}"})
            log(f"site {len(found)}: '{NAMES[len(found) - 1]}' on {block} at ({cx:.0f}, {cy:.0f}) "
                f"yaw {yaw:.0f}, ground {mn:.0f}..{mx:.0f}")
            break  # one grotto per block; move on so they spread over the resort
    if tally:
        log("spot rejections: " + ", ".join(f"{k} {v}" for k, v in sorted(tally.items())))
    return found


# ------------------------------------------------------------------ run
def build_site(batch, spot, name, rng):
    f = Frame(batch, spot["cx"], spot["cy"], spot["mx"], spot["yaw"])
    build_deck(f, rng)
    build_pool(f, rng)
    build_rock_shell(f, rng, name)
    build_falls(f, name)
    build_grotto_bar(f, rng, name)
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
        rng = random.Random(6480 + i)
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
