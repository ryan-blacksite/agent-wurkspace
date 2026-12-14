"""par_glow_beach_nights (SWARM.md job 1058, label prefix pgbnx_, folder City/Paradise/GlowBeach):
Glow beach: a beach with glowing paths, light-up loungers and a night bar.

Job row, word for word: "| 1058 | `par_glow_beach_nights` | Glow beach: a beach with glowing
paths, light-up loungers and a night bar | `pgbnx_` | `City/Paradise/GlowBeach` |  | open |"

Ryan (Dec 13, utopia rule, word for word): "We need to remember this needs to be utopia. Tons of
places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai + Vegas +
Miami + bougie Chicago + Rodeo drive + Hawaii paradise ... all loaded with places to hang out and
enjoy the ambiance of that place while talking to others. This is a virtual world!"
Ryan (Dec 13, beaches, word for word): "Get some nice beaches with all kinds of nice beach side
pools with bars in the pools and seating area's and gazebos and cabanas and that nice shit on
the beaches."

Governing rules (paradise layer, add-only): additions only, never move, hide or delete anything
already built; the only actors destroyed are this job's own `pgbnx_` prefix at the start of the
run; every spot is checked first with `city_clear.Clearance` and stands on `clear.ground(x, y)`,
never a guessed height; skip and log where that finds nothing usable. Invented names, no people,
no real brands, no browns on furniture, never Ryan's tower, never inside another job's footprint,
and keep clear of every earlier paradise and hangout job's pieces. Nothing is hidden on this job.
Every RULES.md pass holds. No final pass.

What it builds: up to two glow-beach clubs (one on a Lagoon Resort block, one on the north
pad's natural shore), each an invented named place ("GLOW TIDE", "NEON SHORE"). Each site is a
level sand field (48 m x 32 m) on a pale stone plinth whose top follows the traced ground, with:
  - glowing paths: a winding dark-paver walk from the landward entry to the water side and a
    spur to the bar, edged both sides with emissive cool strips butted into the pavers, glowing
    trail discs set into the sand, and emissive bollards along it;
  - light-up loungers: six reclined loungers facing the water in two rows, each with an
    emissive under-glow bar, plus two daybeds with glowing trim and glowing side tables;
  - a night bar on the landward side: a stone counter with a glowing front strip and pale top,
    a brass foot rail, stools, a back bar with three lit bottle shelves, a canopy on steel
    posts, pendant glows, festoon strings and the club's lit invented-name sign;
  - dressing: a glowing entry arch on the landward path, a fire bowl lounge, shade umbrellas,
    planter palms and shrubs, tiki-style path torches with warm bulbs, and a warm shadowless
    light at the bar, a cool one over the loungers and one at the fire (capped; the rest of
    the night glow is emissive).
All repeated parts are instanced (one actor per part+material, the Batch pattern); point lights
cast no shadows and are capped. Existing materials only, first choice first, every path checked
before anything is destroyed; a missing one stops the run with the old build intact.

Where (found at run time, nothing guessed in advance): candidate centres on resort blocks
(district_plan.theme_blocks("resort")) with lagoon water probed within 150 m in the facing
direction, and on the north pad's natural shore band (x -4250..8450, y 42500..49500, the
job 226/319 ground) with bay water probed within 150 m to the north. A candidate is accepted
only when every traced point under the field is trusted dry land level to 200 cm, never water,
a road, a roof or furniture, clear of the River Walk keep-out (rw_keepout) at its centre and
corners, and clear of every other job's footprint (city_clear.Clearance.is_clear over the whole
field, allow_water=True on the shore band per the beach-job precedent; the dry traces, the
level check and the water probes keep every piece out of the water and on land). One club per
system, at least 40 m apart; a system that finds nothing is logged and skipped, and the run
ends cleanly with what fit.

Safety: the only actors ever destroyed are pgbnx_* from a previous run of this script
(destroyed after every material has loaded, so a missing asset leaves the old build intact).
Nothing existing is moved, hidden, re-materialled or deleted; nothing is hidden by this job.

Run in the live editor (PC session only):
    py "Scripts/par_glow_beach_nights.py"
Log: par_glow_beach_nights.txt next to this script. Safe to re-run (destroys only pgbnx_* first).
Units are centimetres, z is up. Bay water surface z -3750 (city_plan.WATER_Z / RULES.md).
Model: Muse Spark 1.3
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
import city_plan as CP  # noqa: E402 -- import-safe, no Unreal calls
import district_plan as DP  # noqa: E402 -- import-safe, no Unreal calls
import outskirts_plan as OP  # noqa: E402 -- import-safe, no Unreal calls

try:
    import rw_keepout as RWK  # noqa: E402 -- import-safe
except Exception:  # noqa: BLE001
    RWK = None

P = "pgbnx_"
FOLDER = "City/Paradise/GlowBeach"

LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
BAY = "/Game/Bay/"
RB = "/Game/City/RealBuildings/"
# Existing materials only, first choice first. All paths follow the beach/paradise jobs
# already on main; a missing one stops the run before anything is destroyed.
MATS = {
    "sand": [BAY + "M_Bay_Sand"],
    "stone": [PLZ + "M_PLZ_Stone"],
    "palestone": [BAY + "MI_Bay_StoneWhite", PLZ + "M_PLZ_White"],
    "white": [PLZ + "M_PLZ_White"],
    "pavers": [LX + "M_Lifex_PaverField"],
    "paveedge": [LX + "M_Lifex_PaverBorder"],
    "pavedark": [RB + "M_RB_Pavers", LX + "M_Lifex_PaverField"],
    "stonedark": [PLZ + "M_PLZ_StoneDark"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "glowcool": [SG + "M_SGN_GlowCool"],
    "glowwarm": [SG + "M_SGN_GlowWarm"],
    "glowwhite": [SG + "M_SGN_GlowWhite"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "glass": [SF + "M_SF_Glass"],
    "black": [LX + "M_Lifex_Black"],
    "blackmetal": [SF + "M_SF_BlackMetal"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "M_SF_BrassGold"],
    "cream": [LX + "M_Lifex_UmbCream"],
    "teal": [LX + "M_Lifex_AwningTeal"],
    "navy": [LX + "M_Lifex_UmbNavy"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "shelfglow": [LX + "M_Lifex_ShelfGlow", SG + "M_SGN_GlowWarm"],
    "teak": [LX + "M_Lifex_Teak"],
    "rattan": [LX + "M_Lifex_Rattan"],
    "bark": [PD + "MI_ParkX_BarkDark", LX + "M_Lifex_Bark"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "leaf": [LX + "M_Lifex_LeafA", PD + "MI_ParkX_Leaf_shrub_a"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_Shrub"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "M_SF_BlackStone"],
    "countertop": [RB + "M_RB_PathGranite", PLZ + "M_PLZ_StoneDark"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

NAMES = ["GLOW TIDE", "NEON SHORE"]

SITE_HX = 2400.0            # sand field half-extent along shore (ly), cm
SITE_HY = 1600.0            # sand field half-extent toward water (lx), cm
FLAT_TOL = 200.0            # max traced ground spread under a site, cm
WATER_TOL = 5.0
WATER_PROBE = 15000.0       # water must be found within this, cm, past the site edge
WANT = 2
MIN_SPACING = 4000.0        # cm between built glow-beach centres
CLAIM_TOP = 900.0           # claim/check this far over the ground
MAX_LIGHTS = 12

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


NO_SHADOW = ("glowcool", "glowwarm", "glowwhite", "bulb", "glass", "shelfglow")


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
    """A local frame: lx forward (seaward), ly left (along shore), oz the height the
    parts stand on. Parts take z0..z1 (heights above oz) unless *c (a centre height)."""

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
# Sand top is oz + 16 everywhere; plinth stone runs 0..8, sand 8..16.
def glow_bollard(b, x, y, z, cool=True):
    """A slim dark bollard with a glowing globe under a cap (emissive, never a real
    light). The pole buries 190 cm, so it stands on sand or paving alike."""
    mk = "glowcool" if cool else "glowwarm"
    b.cyl("bol_pole", "black", x, y, z - 60.0, 260.0, 4.5)
    b.ell("bol_globe", mk, x, y, z + 78.0, 7.0, 7.0, 9.0)
    b.cyl("bol_cap", "black", x, y, z + 88.0, 5.0, 5.5)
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
    f.box("pln_n", "planter", lx, ly - 55.0, 16.0, 71.0, 130.0, 10.0)
    f.box("pln_s", "planter", lx, ly + 55.0, 16.0, 71.0, 130.0, 10.0)
    f.box("pln_w", "planter", lx - 55.0, ly, 16.0, 71.0, 10.0, 100.0)
    f.box("pln_e", "planter", lx + 55.0, ly, 16.0, 71.0, 10.0, 100.0)
    f.box("pln_soil", "soil", lx, ly, 22.0, 60.0, 100.0, 100.0)
    lean = rng.uniform(-6.0, 6.0)
    f.box("pln_trunk", "bark", lx, ly, 60.0, 346.0, 16.0, 16.0, yaw=lean)
    for k in range(5):
        a = 360.0 * k / 5.0 + rng.uniform(-12.0, 12.0)
        f.ell("pln_frond", "leaf", lx + math.cos(math.radians(a)) * 70.0,
              ly + math.sin(math.radians(a)) * 70.0, 361.0, 62.0, 26.0, 10.0, yaw=a)
    f.ell("pln_heart", "leaf", lx, ly, 376.0, 30.0, 30.0, 22.0)
    bump("planters")


def shrub_clump(f, rng, lx, ly, r=45.0):
    """A low leafy shrub pair with a soil hummock (no pot: reads planted)."""
    f.ell("shrub_soil", "soil", lx, ly, 24.0, r, r, 12.0)
    f.ell("shrub_leaf", "shrub", lx, ly, 61.0, r, r, 38.0)
    f.ell("shrub_leaf2", "shrub", lx + rng.uniform(-20.0, 20.0), ly + rng.uniform(-20.0, 20.0),
          86.0, r * 0.6, r * 0.6, 28.0)
    bump("shrubs")


def torch_post(f, lx, ly):
    """A tiki-style path torch: dark pole, collar, warm glowing bulb under a cap."""
    f.cyl("tor_pole", "black", lx, ly, 16.0, 210.0, 4.0)
    f.cyl("tor_collar", "brass", lx, ly, 210.0, 222.0, 7.0)
    f.ell("tor_bulb", "glowwarm", lx, ly, 236.0, 9.0, 9.0, 12.0)
    f.cyl("tor_cap", "black", lx, ly, 248.0, 256.0, 12.0)
    bump("torches")


# ------------------------------------------------------------------ beach build
# Local layout (lx forward toward the water, ly left along the shore; sand top oz+16):
#   entry arch at lx -1600 | winding main path lx -1600..+1400 | bar west (-1100, -1400)
#   lounger rows lx 300 / 900 | daybeds near water (1250, +/-1400) | fire lounge (-300, 1400)
def build_field(f, mn):
    """Stone plinth, sand field and coping ring. Plinth top follows the traced max."""
    base = mn - 100.0 - f.oz
    f.box("field_plinth", "stone", 0.0, 0.0, base, 8.0, 2 * SITE_HY, 2 * SITE_HX)
    f.box("field_sand", "sand", 0.0, 0.0, 8.0, 16.0, 2 * SITE_HY, 2 * SITE_HX)
    # Coping ring: butt-jointed pale segments proud of the sand (reads as the edge).
    for side, (cx, cy, sx, sy) in (("n", (0.0, SITE_HX, 2 * SITE_HY + 24.0, 24.0)),
                                   ("s", (0.0, -SITE_HX, 2 * SITE_HY + 24.0, 24.0)),
                                   ("e", (SITE_HY, 0.0, 24.0, 2 * SITE_HX + 24.0)),
                                   ("w", (-SITE_HY, 0.0, 24.0, 2 * SITE_HX + 24.0))):
        n = max(6, int((sx if sx > sy else sy) / 300.0))
        seg = (sx if sx > sy else sy) / n
        for i in range(n):
            t = -((sx if sx > sy else sy) / 2.0) + seg * (i + 0.5)
            lx = cx + (t if side in ("n", "s") else 0.0)
            ly = cy + (t if side in ("e", "w") else 0.0)
            f.box(f"field_cope_{side}", "palestone", lx, ly, 0.0, 22.0,
                  seg - 2.0 if side in ("n", "s") else 24.0,
                  seg - 2.0 if side in ("e", "w") else 24.0)
    bump("field")


def path_seg(f, lx, ly, yaw, length=300.0):
    """One dark paver band with emissive cool strips butted along both edges."""
    g = f.sub(lx, ly, yaw)
    g.box("path_band", "pavedark", 0.0, 0.0, 16.0, 20.0, length, 300.0)
    g.box("path_edge_l", "glowcool", 0.0, 150.0, 20.0, 25.0, length, 10.0)
    g.box("path_edge_r", "glowcool", 0.0, -150.0, 20.0, 25.0, length, 10.0)


def build_paths(f, rng):
    """Winding main walk (landward entry to water side) plus a spur to the bar."""
    lx = -SITE_HY
    step = 260.0
    prev = None
    cx = lx
    while cx <= 1400.0:
        cy = 250.0 * math.sin(cx / 900.0)
        if prev is not None:
            mx, my = (prev[0] + cx) / 2.0, (prev[1] + cy) / 2.0
            yaw = math.degrees(math.atan2(cy - prev[1], cx - prev[0]))
            seglen = math.hypot(cx - prev[0], cy - prev[1]) + 8.0
            path_seg(f, mx, my, yaw, seglen)
        prev = (cx, cy)
        cx += step
    # Spur south to the bar front (straight, along -ly at lx -500; butted to the
    # main walk's edge, never lapped over it).
    for i in range(5):
        path_seg(f, -500.0, -420.0 - i * 260.0, -90.0, 268.0)
    # Glowing trail discs set into the sand beside the main walk.
    for i in range(10):
        cx = -1300.0 + i * 280.0
        cy = 250.0 * math.sin(cx / 900.0) + (300.0 if i % 2 == 0 else -300.0)
        f.cyl("trail_disc", "glowwhite", cx, cy, 16.0, 19.0, 18.0)
    # Cool bollards along the walk, warm ones flanking the bar spur.
    for i in range(6):
        cx = -1300.0 + i * 520.0
        cy = 250.0 * math.sin(cx / 900.0)
        x0, y0 = f.world(cx, cy + 320.0)
        glow_bollard(f.b, x0, y0, f.oz + 16.0, cool=True)
        x1, y1 = f.world(cx + 260.0, cy - 320.0)
        glow_bollard(f.b, x1, y1, f.oz + 16.0, cool=True)
    for ly in (-500.0, -1020.0, -1540.0):
        for dx in (260.0, -260.0):
            x, y = f.world(-500.0 + dx, ly)
            glow_bollard(f.b, x, y, f.oz + 16.0, cool=False)
    bump("paths")


def glow_lounger(f, rng, lx, ly, yaw):
    """A reclined lounger with an emissive under-glow bar and glowing side table."""
    g = f.sub(lx, ly, yaw)
    g.box("lng_glow", "glowcool", 0.0, 0.0, 16.0, 24.0, 200.0, 76.0)
    g.box("lng_frame", "blackmetal", 0.0, 0.0, 24.0, 48.0, 200.0, 76.0)
    for i in range(6):
        g.box("lng_slat", "teak", -75.0 + i * 30.0, 0.0, 48.0, 52.0, 26.0, 72.0)
    g.box("lng_back", "teak", 118.0, 0.0, 48.0, 101.0, 62.0, 72.0, pitch=28.0)
    g.box("lng_cushion", "cream", -20.0, 0.0, 52.0, 62.0, 150.0, 68.0)
    g.box("lng_pillow", "navy", 88.0, 0.0, 62.0, 78.0, 30.0, 56.0)
    g.box("lng_legs_f", "blackmetal", -70.0, 0.0, 16.0, 24.0, 8.0, 70.0)
    g.box("lng_legs_b", "blackmetal", 70.0, 0.0, 16.0, 24.0, 8.0, 70.0)
    bump("glow loungers")


def glow_table(f, lx, ly):
    """A glowing side table: stone drum with a lit top disc (emissive, no light)."""
    f.cyl("tbl_base", "stonedark", lx, ly, 16.0, 52.0, 24.0)
    f.cyl("tbl_glow", "glowwarm", lx, ly, 51.0, 58.0, 26.0)
    f.cyl("tbl_rim", "brass", lx, ly, 46.0, 52.0, 27.0)
    bump("glow tables")


def build_loungers(f, rng):
    """Six light-up loungers in two rows facing the water, plus two glowing daybeds."""
    for i, ly in enumerate((-1000.0, 0.0, 1000.0)):
        glow_lounger(f, rng, 300.0, ly, 0.0)
        glow_table(f, 300.0, ly + 220.0)
    for i, ly in enumerate((-1000.0, 0.0, 1000.0)):
        glow_lounger(f, rng, 900.0, ly, 0.0)
        glow_table(f, 900.0, ly - 220.0)
    # Daybeds near the water corners: pale base, teal mattress, glowing trim.
    for lx, ly in ((1300.0, -1350.0), (1300.0, 1350.0)):
        f.box("day_base", "palestone", lx, ly, 16.0, 60.0, 220.0, 220.0)
        f.box("day_trim", "glowcool", lx, ly, 60.0, 66.0, 228.0, 228.0)
        f.box("day_mattress", "teal", lx, ly, 66.0, 92.0, 200.0, 200.0)
        for px, py in ((-80.0, -60.0), (80.0, 60.0)):
            f.box("day_pillow", "cream", lx + px, ly + py, 92.0, 112.0, 50.0, 60.0)
    # Cool shadowless light over the lounger rows.
    f.light("lounge_light", 600.0, 0.0, 420.0, 800.0, 2400.0, rgb=(150, 200, 255))
    bump("lounger rows")


def build_bar(f, rng, name):
    """The night bar: counter with a glowing front, stools, lit back shelves,
    canopy with pendants, and the club's lit name sign. Customers face the water."""
    b2 = f.sub(-1100.0, -1400.0, 0.0)
    # Counter: recessed dark plinth, three stone panels, pale top with an
    # emissive strip on the customer (seaward, +bx) face.
    b2.box("bar_plinth", "black", 0.0, 0.0, 16.0, 60.0, 80.0, 480.0)
    for i, by in enumerate((-160.0, 0.0, 160.0)):
        b2.box(f"bar_body_{i}", "stone", 0.0, by, 60.0, 150.0, 76.0, 150.0)
    b2.box("bar_top", "countertop", 0.0, 0.0, 150.0, 162.0, 120.0, 540.0)
    b2.box("bar_top_glow", "shelfglow", 62.0, 0.0, 140.0, 150.0, 6.0, 500.0)
    b2.box("bar_rail", "brass", 95.0, 0.0, 30.0, 38.0, 10.0, 440.0)
    for by in (-210.0, 210.0):
        b2.box("bar_rail_arm", "brass", 78.0, by, 30.0, 38.0, 44.0, 8.0)
    # Four stools facing the counter (drums with cream cushions).
    for i, by in enumerate((-180.0, -60.0, 60.0, 180.0)):
        b2.cyl(f"bar_stool_{i}", "stonedark", 190.0, by, 16.0, 78.0, 26.0)
        b2.cyl(f"bar_stool_top_{i}", "cream", 190.0, by, 78.0, 92.0, 30.0)
    # Back bar on the landward side: posts, dark panel, stone cap, three shelves
    # of bottles with glow strips butted on the shelf tops.
    for by in (-260.0, 260.0):
        b2.box("bar_post", "blackmetal", -350.0, by, 16.0, 346.0, 14.0, 14.0)
    b2.box("bar_back", "black", -358.0, 0.0, 16.0, 356.0, 10.0, 560.0)
    b2.box("bar_back_cap", "countertop", -358.0, 0.0, 356.0, 364.0, 22.0, 572.0)
    for s in range(3):
        z = 76.0 + s * 90.0
        b2.box(f"bar_shelf_{s}", "countertop", -330.0, 0.0, z, z + 8.0, 46.0, 540.0)
        b2.box(f"bar_glow_{s}", "shelfglow", -312.0, 0.0, z + 8.0, z + 14.0, 6.0, 520.0)
        for k in range(9):
            by = -240.0 + k * 60.0 + rng.uniform(-6.0, 6.0)
            h = rng.uniform(22.0, 40.0)
            b2.box(f"bar_bottle_{s}_{k}", "bottle", -330.0, by, z + 8.0, z + 8.0 + h, 12.0, 12.0)
    # Canopy on four steel posts, cream slab, teal valance, glow strip under it.
    for bx, by in ((260.0, 320.0), (260.0, -320.0), (-380.0, 320.0), (-380.0, -320.0)):
        b2.box("bar_canopy_post", "steel", bx, by, 16.0, 436.0, 16.0, 16.0)
    b2.box("bar_canopy", "cream", -60.0, 0.0, 436.0, 456.0, 760.0, 760.0)
    for bx, by, sx, sy in ((320.0, 0.0, 20.0, 760.0), (-440.0, 0.0, 20.0, 760.0),
                           (-60.0, 370.0, 780.0, 20.0), (-60.0, -370.0, 780.0, 20.0)):
        b2.box("bar_valance", "teal", bx, by, 396.0, 436.0, sx, sy)
    b2.box("bar_valance_glow", "glowwarm", 320.0, 0.0, 388.0, 396.0, 8.0, 740.0)
    # Pendant glows over the counter + a warm shadowless light at the bar.
    for by in (-150.0, 0.0, 150.0):
        b2.cyl("bar_pendant_wire", "black", 0.0, by, 329.0, 436.0, 1.5)
        b2.ell("bar_pendant", "bulb", 0.0, by, 316.0, 10.0, 10.0, 13.0)
    b2.light("bar_light", 0.0, 0.0, 380.0, 700.0, 2000.0, rgb=(255, 190, 120))
    # The club's name on the back panel, facing the customers (+bx).
    b2.text("bar_name", name, -350.0, 0.0, 300.0, 42.0, (255, 220, 170), yaw=0.0)
    bump("night bar")


def umbrella(f, lx, ly):
    """A cream shade umbrella on a black pole with a stone foot (stands on sand)."""
    f.box("umb_foot", "stonedark", lx, ly, 16.0, 30.0, 60.0, 60.0)
    f.cyl("umb_pole", "blackmetal", lx, ly, 30.0, 280.0, 4.0)
    f.cyl("umb_canopy", "cream", lx, ly, 262.0, 282.0, 150.0)
    f.cyl("umb_canopy_cap", "cream", lx, ly, 282.0, 302.0, 55.0)
    f.cyl("umb_tip", "brass", lx, ly, 302.0, 316.0, 3.0)
    bump("umbrellas")


def build_dressing(f, rng, name):
    """Entry arch, fire lounge, umbrellas, planting, torches and festoons."""
    # Glowing entry arch over the landward path start; the name faces landward (-lx).
    f.box("arch_post_l", "blackmetal", -1550.0, 220.0, 16.0, 396.0, 18.0, 18.0)
    f.box("arch_post_r", "blackmetal", -1550.0, -220.0, 16.0, 396.0, 18.0, 18.0)
    f.box("arch_beam", "blackmetal", -1550.0, 0.0, 396.0, 414.0, 24.0, 458.0)
    f.box("arch_glow", "glowwhite", -1550.0, 0.0, 370.0, 382.0, 10.0, 430.0)
    f.text("arch_name", name, -1562.0, 0.0, 330.0, 40.0, (170, 220, 255), yaw=180.0)
    # Fire bowl lounge: stone drum, emissive coals, brass rim, three low seats.
    f.cyl("fire_bowl", "stonedark", -300.0, 1400.0, 16.0, 76.0, 55.0)
    f.cyl("fire_coals", "glowwarm", -300.0, 1400.0, 76.0, 88.0, 42.0)
    f.cyl("fire_rim", "brass", -300.0, 1400.0, 76.0, 84.0, 56.0)
    for i, a in enumerate((30.0, 150.0, 270.0)):
        lx = -300.0 + math.cos(math.radians(a)) * 220.0
        ly = 1400.0 + math.sin(math.radians(a)) * 220.0
        f.box("fire_seat", "stonedark", lx, ly, 16.0, 60.0, 90.0, 90.0)
        f.box("fire_cushion", "navy", lx, ly, 60.0, 76.0, 80.0, 80.0)
    f.light("fire_light", -300.0, 1400.0, 200.0, 500.0, 1600.0, rgb=(255, 170, 110))
    # Shade umbrellas clear of the loungers, bar and path.
    umbrella(f, -700.0, 1700.0)
    umbrella(f, 1100.0, -1700.0)
    # Palms in planters at the field corners, shrubs along the landward edge.
    for lx, ly in ((1400.0, 2100.0), (1400.0, -2100.0), (-1400.0, 2100.0), (-1400.0, -2100.0)):
        planter_palm(f, rng, lx, ly)
    for ly in (-900.0, -600.0, 600.0, 900.0):
        shrub_clump(f, rng, -1400.0, ly)
    # Tiki torches along the main walk.
    for i, cx in enumerate((-1000.0, -200.0, 600.0, 1200.0)):
        cy = 250.0 * math.sin(cx / 900.0) + (420.0 if i % 2 == 0 else -420.0)
        torch_post(f, cx, cy)
    # Festoon strings: bar canopy to two poles, and across the fire lounge.
    f.cyl("fest_pole_a", "blackmetal", -200.0, -900.0, 16.0, 356.0, 6.0)
    f.cyl("fest_pole_b", "blackmetal", -200.0, 900.0, 16.0, 356.0, 6.0)
    festoon(f, -840.0, -1080.0, -200.0, -900.0, 350.0)
    festoon(f, -840.0, -1720.0, -200.0, 900.0, 350.0)
    f.cyl("fest_pole_c", "blackmetal", -700.0, 1100.0, 16.0, 356.0, 6.0)
    f.cyl("fest_pole_d", "blackmetal", 100.0, 1700.0, 16.0, 356.0, 6.0)
    festoon(f, -700.0, 1100.0, 100.0, 1700.0, 350.0)
    bump("dressing")


# ------------------------------------------------------------------ site search
def footprint_hw(yaw):
    """World axis half-extents of the sand field at a facing yaw (plus margin)."""
    r = math.radians(yaw)
    c, s = abs(math.cos(r)), abs(math.sin(r))
    return SITE_HY * c + SITE_HX * s + 50.0, SITE_HY * s + SITE_HX * c + 50.0


def water_near(clear, cx, cy, yaw):
    """True when open water is found past the site edge in the facing direction."""
    r = math.radians(yaw)
    dx, dy = math.cos(r), math.sin(r)
    edge = SITE_HY + 200.0
    d = edge
    while d <= edge + WATER_PROBE:
        z = clear.ground(cx + dx * d, cy + dy * d)
        if z is None or abs(z - CP.WATER_Z) <= WATER_TOL:
            return True
        d += 1000.0
    return False


def try_spot(clear, cx, cy, yaw, where):
    """Ground/keep-out/water probe for one candidate centre. Returns (mn, mx) or
    (None, why)."""
    hx, hy = footprint_hw(yaw)
    if keepout(cx, cy):
        return None, "river walk keep-out"
    for sx in (-hx, hx):
        for sy in (-hy, hy):
            if keepout(cx + sx, cy + sy):
                return None, "river walk keep-out (corner)"
    zs = []
    nx = max(2, int(2 * hx / 800.0))
    ny = max(2, int(2 * hy / 800.0))
    for i in range(nx + 1):
        for j in range(ny + 1):
            x = cx - hx + 50.0 + (2 * hx - 100.0) * i / nx
            y = cy - hy + 50.0 + (2 * hy - 100.0) * j / ny
            z = land(clear, x, y)
            if z is None:
                return None, "no dry ground"
            zs.append(z)
    mn, mx = min(zs), max(zs)
    if mx - mn > FLAT_TOL:
        return None, f"ground spread {mx - mn:.0f} over {FLAT_TOL:.0f}"
    if not water_near(clear, cx, cy, yaw):
        return None, "no water in facing direction"
    return (mn, mx), ""


def accept_spot(clear, cx, cy, yaw, mn, mx, where, found):
    """Clearance check + claim for a probed spot. Returns the spot dict or None."""
    if any(math.hypot(cx - s["cx"], cy - s["cy"]) < MIN_SPACING for s in found):
        return None
    hx, hy = footprint_hw(yaw)
    if not clear.is_clear(cx - hx, cx + hx, cy - hy, cy + hy, mn - 200.0, mx + CLAIM_TOP,
                          what=f"glow beach {where}"):
        return None
    clear.claim(cx - hx, cx + hx, cy - hy, cy + hy, mn - 200.0, mx + CLAIM_TOP)
    return {"cx": cx, "cy": cy, "yaw": yaw, "mn": mn, "mx": mx, "where": where}


def find_resort_spot(clear, found, tally):
    """First fitting spot on the Lagoon Resort blocks, centre-out, facing water."""
    blocks = DP.theme_blocks("resort")
    centre = DP.DISTRICTS["resort"]["centre"]
    order = sorted(blocks, key=lambda bl: math.hypot(
        (OP.block(bl)[0] + OP.block(bl)[1]) / 2.0 - centre[0],
        (OP.block(bl)[2] + OP.block(bl)[3]) / 2.0 - centre[1]))
    for block in order:
        bx0, bx1, by0, by1 = OP.block(block)
        for yaw in (0.0, 90.0, 180.0, -90.0):
            hx, hy = footprint_hw(yaw)
            if bx1 - bx0 < 2 * hx + 2400.0 or by1 - by0 < 2 * hy + 2400.0:
                continue
            for dx in (-1200.0, 0.0, 1200.0):
                for dy in (-1200.0, 0.0, 1200.0):
                    cx = (bx0 + bx1) / 2.0 + dx
                    cy = (by0 + by1) / 2.0 + dy
                    if not (bx0 + hx < cx < bx1 - hx and by0 + hy < cy < by1 - hy):
                        continue
                    got, reason = try_spot(clear, cx, cy, yaw, f"resort block {block}")
                    if got is None:
                        tally[reason] = tally.get(reason, 0) + 1
                        continue
                    spot = accept_spot(clear, cx, cy, yaw, got[0], got[1],
                                       f"resort block {block}", found)
                    if spot is None:
                        tally["clearance blocked"] = tally.get("clearance blocked", 0) + 1
                        continue
                    return spot
    return None


def find_shore_spot(clear, found, tally):
    """First fitting spot on the north pad's natural shore, facing the bay (north)."""
    yaw = 90.0
    for cy in (44000.0, 45200.0, 46400.0, 47600.0, 48800.0):
        for cx in (-3600.0, -2400.0, -1200.0, 0.0, 1200.0, 2400.0, 3600.0,
                   4800.0, 6000.0, 7200.0, 8000.0):
            got, reason = try_spot(clear, cx, cy, yaw, "north pad shore")
            if got is None:
                tally[reason] = tally.get(reason, 0) + 1
                continue
            spot = accept_spot(clear, cx, cy, yaw, got[0], got[1], "north pad shore", found)
            if spot is None:
                tally["clearance blocked"] = tally.get("clearance blocked", 0) + 1
                continue
            return spot
    return None


def find_spots(clear):
    """Up to WANT glow-beach sites: one resort block, one north-pad shore."""
    found = []
    tally = {}
    allow = getattr(clear, "allow_water", False)
    for finder, sysname in ((find_resort_spot, "resort"), (find_shore_spot, "north shore")):
        if len(found) >= WANT:
            break
        spot = finder(clear, found, tally)
        if spot is None:
            log(f"system '{sysname}': no fitting spot (kept looking elsewhere)")
            continue
        found.append(spot)
        log(f"site {len(found)}: '{NAMES[len(found) - 1]}' on {spot['where']} "
            f"at ({spot['cx']:.0f}, {spot['cy']:.0f}) yaw {spot['yaw']:.0f}, "
            f"ground {spot['mn']:.0f}..{spot['mx']:.0f}")
    if tally:
        log("spot rejections: " + ", ".join(f"{k} {v}" for k, v in sorted(tally.items())))
    log(f"clearance allow_water={allow}")
    return found


# ------------------------------------------------------------------ run
def build_site(batch, spot, name, rng):
    f = Frame(batch, spot["cx"], spot["cy"], spot["mx"], spot["yaw"])
    build_field(f, spot["mn"])
    build_paths(f, rng)
    build_loungers(f, rng)
    build_bar(f, rng, name)
    build_dressing(f, rng, name)
    log(f"built '{name}' at ({spot['cx']:.0f}, {spot['cy']:.0f}) yaw {spot['yaw']:.0f} "
        f"on {spot['where']}: sand top {spot['mx'] + 16.0:.1f}")


def run():
    load_materials()            # before anything is destroyed: a missing asset stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    spots = find_spots(clear)
    if not spots:
        SKIPPED.append("no clear site: nothing built")
        log("WARNING: no candidate site passed; nothing was built")
        return

    batch = Batch()
    for i, spot in enumerate(spots):
        rng = random.Random(10580 + i)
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
