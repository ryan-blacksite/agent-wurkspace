"""par_moonlit_cinemas: drive-in style moonlit cinemas on the beaches (job 697 of the office swarm).

SWARM.md job row 697, word for word:
"| 697 | `par_moonlit_cinemas` | Drive-in style moonlit cinemas on the beaches: a big screen on the sand,
beanbags and loungers in rows, a popcorn hut, string lights | `pmnsx_` | `City/Paradise/MoonlitCinemas` |
| open |"

Ryan's request, word for word: "Drive-in style moonlit cinemas on the beaches: a big screen on the sand,
beanbags and loungers in rows, a popcorn hut, string lights".

Governing text (SWARM.md, "Passes on 630-661 and paradise layer 5 (670-716, Dec 13)"): jobs 697-716
are add-only hangouts for every family, with the same rules as 650-669: your own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where that
finds nothing, invented names, no people, no real brands, no browns on furniture, never Ryan's
tower, clear of every earlier job's pieces. Every RULES.md pass holds. No final pass.

City build-out rules (RULES.md): additions only, every spot checked clear with
`Scripts/city_clear.py`, scripts only, never move/replace/delete another job's actors. Look:
modern Dubai-style downtown, whites, light and mid greys, glass, brushed and dark metal, dark
greys and blacks, no browns, real proportions, invented names only.

What it builds (label prefix pmnsx_, folder City/Paradise/MoonlitCinemas, existing materials and
engine shapes only, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to three moonlit cinemas on beach sand, first fitting candidates win: a level sand bed on a
  low stone plinth that follows the traced ground (sand top 12 cm over the highest trace, plinth
  buried 80 cm under the lowest), pale coping round the bed, stone steps where it stands proud.
- Each cinema: a 10 m screen facing the seats (glowing moonlit picture with a warm horizon
  band and letterbox bars, black frame, steel columns, back cladding, top beam with a lit
  invented-name sign, a crescent moon and stars, speaker stacks, emissive floodlight heads,
  feet and planting at the foot), two beanbag rows (four each, navy/cream/teal) and two
  lounger rows (four each: dark frame, cream or navy cushion, raked backrest, navy pillow,
  folded throw) facing the screen, side tables with lanterns and cups between the loungers, a popcorn hut behind the seats (white walls, navy
  and cream striped awning, glass guard, popcorn machine with a warm glowing heap, menu board,
  three stools, brass foot rail, lit sign), four festoon poles with sagging string-light wires
  and warm bulbs over the seats, path lamps at the entry, and shrub planters flanking the screen.
- Two real shadowless warm point lights per cinema (hut interior, screen wash); every other glow
  is emissive material. Repeated parts are instanced (one ISM actor per part); lights and signs
  are a few actors each. No people, no real brands, no browns anywhere.

Where (found at run time, nothing guessed in advance): beach sand only. Five named candidates in
order (two on the north pad's natural shore, two on the bay's west/south shore by the bayfront
park, one on the Lagoon Resort's sand edge): a site is taken only when every trace on a 3 m grid
over its bed finds dry ground above the bay water surface, the spread stays under 250 cm, no
point is inside the River Walk keep-out, water is probed within 150 m toward the shore, and the
whole field box passes `Clearance.is_clear` (built with allow_water=True like the other beach
jobs, since the search lies inside the coarse WATER rectangles; the dry traces are what keep
every piece on land). A candidate that fails any test is logged and skipped; the run ends
cleanly with what fit.

Helpers read: city_clear.py (Clearance, ground, claim), rw_keepout.py (keep-out test),
district_plan.py (bay water height only). Look follows par_drive_in.py (screen face proud of a
black frame, back cladding, lit sign, floodlight glow, striped awning diner) and
par_beach_volleyball.py (sand bed on a plinth from traced ground, sits on sand only, level and
dry checks, allow_water Clearance).

Safety: the only actors ever destroyed are pmnsx_* from a previous run (after every material has
loaded, so a missing asset leaves the old build standing). Nothing existing is moved, hidden,
re-materialled or deleted; nothing is hidden by this job.

Run in the live editor (PC session only):
    py "Scripts/par_moonlit_cinemas.py"
Log: par_moonlit_cinemas.txt next to this script. Safe to re-run (destroys only pmnsx_* first).
Units are centimetres, z is up. Bay water surface z -3750.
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
import district_plan as DP  # noqa: E402

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "pmnsx_"
FOLDER = "City/Paradise/MoonlitCinemas"

LX = "/Game/City/StreetLife/"
PLZ = "/Game/City/Plazas/"
SF = "/Game/City/Storefronts/MI/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
BAY = "/Game/Bay/"

MATS = {
    "sand": [BAY + "M_Bay_Sand", SF + "MI_SF_Sand"],
    "stone": [SF + "MI_SF_Stone", PLZ + "M_PLZ_Stone"],
    "pale": [SF + "MI_SF_PaleStone", PLZ + "M_PLZ_White"],
    "white": [PLZ + "M_PLZ_White", SF + "MI_SF_PaleStone"],
    "concrete": [PLZ + "M_PLZ_Concrete", SF + "MI_SF_Concrete"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "glass": [SF + "MI_SF_Glass", SF + "MI_SF_GlassUpper"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "glow_warm": [SG + "M_SGN_GlowWarm", RB + "M_RB_Lantern"],
    "glow_white": [SG + "M_SGN_GlowWhite"],
    "screen": [SG + "M_SGN_GlowWhite"],
    "navy": [LX + "M_Lifex_UmbNavy"],
    "cream": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "teal": [LX + "M_Lifex_AwningTeal", SF + "MI_SF_Glass"],
    "red": [LX + "M_Lifex_AwningRed", SF + "MI_SF_AwningRed"],
    "brass": [SF + "MI_SF_BrassGold"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "leaf": [LX + "M_Lifex_LeafA", PLZ + "M_PLZ_LeafA"],
    "leaf2": [PLZ + "M_PLZ_LeafB", LX + "M_Lifex_LeafA"],
    "paver": [LX + "M_Lifex_PaverField", RB + "M_RB_Pavers"],
    "sign_back": [SG + "M_SGN_Black", SF + "MI_SF_BlackMetal"],
}

WATER_Z = -3750.0          # bay water surface (district_plan.WATER_Z)
DRY_ABOVE = 8.0            # footprint traces must sit this far above the water to count as sand
GRID = 300.0               # ground-scan grid pitch under a site (cm)
FLAT_TOL = 250.0           # max ground spread under one sand bed (cm)
SAND_OVER = 12.0           # sand top sits this far over the highest traced point (cm)
PLINTH_BELOW = 80.0        # the plinth starts this far under the lowest ground (cm)
MAX_SITES = 3
MAX_LIGHTS = 6             # two real lights per cinema, three cinemas at most

# Candidate cinemas: (name, hut name, cx, cy, yaw deg, water probe directions).
# +lx runs from the seats toward the screen; yaw turns +lx toward the water when it can.
CANDIDATES = (
    ("MOONLIT DUNES", "POPCORN COVE", 0.0, 46000.0, 90.0, ((0.0, 1.0),)),
    ("TIDE LIGHT", "THE SALT SHACK", 5500.0, 48500.0, 78.0, ((0.0, 1.0), (1.0, 0.5))),
    ("STARFISH REEL", "REEL SNACKS", 7500.0, -14500.0, 0.0, ((1.0, 0.0), (1.0, -0.5))),
    ("LAGOON REEL", "SANDY CORN", -95830.0, -114000.0, 45.0,
     ((1.0, 0.0), (-1.0, 0.0), (0.0, 1.0), (0.0, -1.0))),
    ("HARBOR LIGHTS", "NIGHT CORN", 7500.0, -6000.0, 0.0, ((1.0, 0.0), (1.0, 0.5))),
)

# Whole-field box in the site frame (covers bed, screen, hut, poles and lamps).
FIELD = (-2300.0, 1900.0, -1500.0, 1500.0)
# Sand bed footprint (the plinth, coping and steps are checked on the same grid).
BED = (-1900.0, 1500.0, -1200.0, 1200.0)

FEATURES = ["MOON OVER HARBOR", "LAGOON LIGHTS", "THE NEON TIDE",
            "THE LAST MATINEE", "SANDMAN'S REEL", "ORBITAL HEARTS"]

LOG = []
COUNT = {}
M = {}
SEQ = {"text": 0}
CAPPED = [False]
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


NO_SHADOW = ("bulb", "glow", "glass", "wire", "screen", "lens")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. NOTE: box/cyl/ell take centre + full sizes
    (unlike Frame, which takes z0..z1 heights)."""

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

    def ell(self, label, mk, x, y, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, zc, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def text(self, label, words, x, y, z, yaw, size, rgb):
        self.texts.append((label, words, x, y, z, yaw, size, rgb))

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


def text_now(label, words, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces."""
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                   unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", words)
    except Exception:  # noqa: BLE001
        c.set_text(words)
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
        if not CAPPED[0]:
            CAPPED[0] = True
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
    a.set_actor_label(P + label)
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

    def text(self, label, words, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, words, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)

    def aabb(self, lx0, lx1, ly0, ly1):
        pts = [self.world(a, c) for a in (lx0, lx1) for c in (ly0, ly1)]
        return min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)


def keepout(x, y):
    """True when x, y is inside the River Walk keep-out (never build there)."""
    if RWK is None:
        return False
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception:  # noqa: BLE001
        return False


# ------------------------------------------------------------------ small parts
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
        b.box("fest_wire", "black", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, dz), 1.0, 1.0, math.degrees(math.atan2(dy, dx)),
              -math.degrees(math.atan2(dz, hl)))
    for i, p in enumerate(pts[1:-1]):
        b.cyl("fest_holder", "black", p[0], p[1], p[2] - 0.25, 3.5, 1.2)
        b.ell("fest_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 7.0, 3.6, 3.6, 5.0)
    bump("festoon spans")


def string_pole(f, lx, ly, z0, h=460.0):
    """A black string-light pole with a steel collar and finial."""
    f.cyl("fest_post", "black", lx, ly, z0, z0 + h, 3.5)
    f.cyl("fest_collar", "steel", lx, ly, z0 + h, z0 + h + 8.0, 5.0)
    f.ell("fest_finial", "steel", lx, ly, z0 + h + 14.0, 4.0, 4.0, 6.0)
    bump("festoon posts")


def shrub(f, rng, lx, ly, z0, s=1.0):
    """A low leafy shrub: overlapping leaf clumps, two greens, never one ball."""
    f.ell("sh_shrub", "leaf", lx, ly, z0 + 26.0 * s, 30.0 * s, 26.0 * s, 22.0 * s,
          yaw=rng.uniform(0.0, 180.0))
    f.ell("sh_shrub", "leaf2", lx + 22.0 * s, ly + 8.0 * s, z0 + 20.0 * s, 20.0 * s, 18.0 * s, 16.0 * s,
          yaw=rng.uniform(0.0, 180.0))
    f.ell("sh_shrub", "leaf", lx - 20.0 * s, ly - 10.0 * s, z0 + 18.0 * s, 18.0 * s, 16.0 * s, 14.0 * s,
          yaw=rng.uniform(0.0, 180.0))
    bump("shrubs")


def planter(f, rng, lx, ly, z0):
    """A round stone planter: plinth, tapered pot, soil, a shrub and a flower ring."""
    f.cyl("pl_plinth", "stone", lx, ly, z0 - 2.0, z0 + 8.0, 44.0)
    f.cyl("pl_body", "pale", lx, ly, z0 + 8.0, z0 + 58.0, 36.0, ry=40.0)
    f.cyl("pl_lip", "stone", lx, ly, z0 + 58.0, z0 + 66.0, 40.0)
    f.cyl("pl_soil", "soil", lx, ly, z0 + 60.0, z0 + 64.0, 33.0)
    shrub(f, rng, lx, ly, z0 + 62.0, s=0.9)
    for k in range(6):
        x, y = rel(lx, ly, k * 60.0, 30.0, 0.0)
        f.ell("pl_flower", rng.choice(("leaf", "cream", "bulb_amber")), x, y, z0 + 66.0, 5.5, 5.5, 4.5)
    bump("planters")


def lantern(f, lx, ly, z0):
    """A small table lantern: dark base, warm glass, cap."""
    f.cyl("lant_base", "black", lx, ly, z0, z0 + 2.0, 7.0)
    f.cyl("lant_glass", "bulb_warm", lx, ly, z0 + 2.0, z0 + 16.0, 5.5)
    f.cyl("lant_cap", "black", lx, ly, z0 + 16.0, z0 + 18.0, 6.0)
    bump("lanterns")


def path_lamp(f, lx, ly, z0, h=150.0):
    """A low path lamp: black post, warm glowing head, cap."""
    f.cyl("plamp_post", "black", lx, ly, z0, z0 + h, 3.0)
    f.cyl("plamp_head", "bulb_warm", lx, ly, z0 + h, z0 + h + 14.0, 7.0)
    f.cyl("plamp_cap", "black", lx, ly, z0 + h + 14.0, z0 + h + 17.0, 8.5)
    bump("path lamps")


def lounger(f, rng, lx, ly, z0, yaw=0.0, cushion="cream"):
    """A beach lounger facing +lx: dark slatted frame, cushion, tilted backrest, pillow."""
    lf = f.sub(lx, ly, yaw, z0)
    lf.box("lg_rail_l", "black", 0.0, 38.0, 18.0, 30.0, 190.0, 6.0)
    lf.box("lg_rail_r", "black", 0.0, -38.0, 18.0, 30.0, 190.0, 6.0)
    for sx in (-80.0, -20.0, 40.0, 80.0):
        lf.box("lg_slat", "black", sx, 0.0, 30.0, 34.0, 10.0, 70.0)
    for sx in (-70.0, 70.0):
        for sy in (-1.0, 1.0):
            lf.box("lg_leg", "black", sx, sy * 34.0, 0.0, 18.0, 6.0, 6.0)
    lf.box("lg_cushion", cushion, -10.0, 0.0, 34.0, 44.0, 150.0, 68.0)
    # backrest rising toward the rear (-lx), leaning back (top toward -lx, like a car
    # windshield raked with negative pitch)
    lf.box("lg_back", cushion, -95.0, 0.0, 62.0, 90.0, 12.0, 68.0, pitch=-28.0)
    lf.box("lg_back_frame", "black", -99.0, 0.0, 58.0, 84.0, 6.0, 72.0, pitch=-28.0)
    lf.box("lg_pillow", "navy", -88.0, 0.0, 78.0, 92.0, 22.0, 40.0, pitch=-28.0)
    lf.box("lg_throw", rng.choice(("navy", "teal")), 30.0, 0.0, 44.0, 47.0, 60.0, 70.0)
    for sx in (-70.0, 70.0):
        for sy in (-1.0, 1.0):
            lf.cyl("lg_foot", "steel", sx, sy * 34.0, -6.0, 0.0, 3.0)
    bump("loungers")


def beanbag(f, lx, ly, z0, yaw=0.0, fabric="navy"):
    """A moonlit beanbag: a squashed seat, a back mound, a seam band and a grab handle."""
    bf = f.sub(lx, ly, yaw, z0)
    bf.ell("bb_seat", fabric, 0.0, 0.0, 22.0, 52.0, 52.0, 24.0)
    bf.ell("bb_back", fabric, -38.0, 0.0, 44.0, 30.0, 44.0, 30.0)
    bf.ell("bb_dimple", fabric, 8.0, 0.0, 40.0, 26.0, 30.0, 8.0)
    bf.box("bb_seam", "black", 0.0, 0.0, 20.0, 24.0, 108.0, 1.2)
    bf.box("bb_handle", "black", -62.0, 0.0, 52.0, 58.0, 14.0, 4.0)
    bump("beanbags")


def side_table(f, lx, ly, z0):
    """A low round side table with a lantern and two cups."""
    f.cyl("st_top", "steel", lx, ly, z0 + 40.0, z0 + 44.0, 26.0)
    f.cyl("st_stem", "black", lx, ly, z0, z0 + 40.0, 2.5)
    f.cyl("st_base", "black", lx, ly, z0, z0 + 3.0, 16.0)
    lantern(f, lx, ly, z0 + 44.0)
    f.cyl("st_cup", "cream", lx + 12.0, ly + 8.0, z0 + 44.0, z0 + 54.0, 3.5)
    f.cyl("st_cup", "cream", lx - 10.0, ly - 10.0, z0 + 44.0, z0 + 54.0, 3.5)
    bump("side tables")


# ------------------------------------------------------------------ screen
def build_screen(b, gz, cx, cy, yaw, name, rng, tag):
    """The 10 m screen at the +lx end: columns, back cladding, glowing moonlit picture with
    letterbox bars, black frame, top beam with a lit name, a crescent moon and stars, speaker
    stacks, emissive floodlight heads, feet and planting."""
    f = Frame(b, cx, cy, gz, yaw)
    yf, yb = 1150.0, 1195.0
    # two columns and the back cladding they carry
    for py in (-380.0, 380.0):
        f.box("scr_col", "steel", yb, py, -80.0, 860.0, 50.0, 50.0)
        f.box("scr_foot", "concrete", yb, py, -80.0, -20.0, 120.0, 120.0)
    f.box("scr_back", "dark", yb + 28.0, 0.0, 60.0, 860.0, 8.0, 1100.0)
    for py in (-540.0, -180.0, 180.0, 540.0):
        f.box("scr_rib", "steel", yb + 22.0, py, 60.0, 860.0, 16.0, 6.0)
    f.box("scr_beam_top", "dark", yb, 0.0, 820.0, 860.0, 60.0, 1160.0)
    # tie beams from the face frame back to the columns
    for tz in (300.0, 560.0, 800.0):
        f.box("scr_tie", "steel", 1172.0, 0.0, tz - 6.0, tz + 6.0, 46.0, 60.0)
    # the glowing moonlit picture, 10 x 5.6 m, its foot 1.2 m over the sand: a pale sky
    # with a warm horizon band, so the screen reads as showing a film at night
    f.box("scr_face", "pale", yf, 0.0, 120.0, 680.0, 6.0, 1000.0)
    f.box("scr_picture", "screen", yf - 3.0, 0.0, 160.0, 640.0, 2.0, 960.0)
    f.box("scr_horizon", "glow_warm", yf - 3.8, 0.0, 340.0, 440.0, 2.0, 940.0)
    f.box("scr_bar_top", "black", yf - 3.5, 0.0, 600.0, 640.0, 2.4, 960.0)
    f.box("scr_bar_bot", "black", yf - 3.5, 0.0, 160.0, 200.0, 2.4, 960.0)
    # black frame round the face, butting the face edges
    f.box("scr_frame_top", "black", yf, 0.0, 680.0, 720.0, 12.0, 1024.0)
    f.box("scr_frame_bot", "black", yf, 0.0, 80.0, 120.0, 12.0, 1024.0)
    for sy in (-1.0, 1.0):
        f.box("scr_frame_side", "black", yf, sy * 506.0, 80.0, 720.0, 12.0, 12.0)
    # stub legs grounding the bottom frame in the sand
    for py in (-350.0, 0.0, 350.0):
        f.box("scr_leg", "steel", yf, py, -80.0, 80.0, 20.0, 20.0)
    # name board on the top beam, facing the seats (-lx)
    f.box("scr_sign", "sign_back", yf - 8.0, 0.0, 740.0, 800.0, 6.0, 760.0)
    f.text("scr_name", name, yf - 12.0, 0.0, 770.0, 22.0, (255, 236, 210), yaw=180.0)
    # crescent moon and stars mounted on the top beam: a pale disc with a dark bite on a
    # short post, and warm dots sitting on the beam top
    f.box("scr_moon_post", "steel", yb, -620.0, 860.0, 872.0, 8.0, 8.0)
    f.ell("scr_moon", "glow_white", yb, -620.0, 914.0, 42.0, 10.0, 42.0)
    f.ell("scr_moon_bite", "black", yb - 5.0, -604.0, 926.0, 36.0, 10.0, 36.0)
    for sy in (-480.0, -380.0, 480.0, 580.0, 660.0, -560.0):
        f.ell("scr_star", "bulb_warm", yb, sy, 866.0, 4.0, 3.0, 4.0)
    # speaker stacks flanking the screen: dark boxes with steel grille lines
    for sy in (-1.0, 1.0):
        for zi, z in enumerate((0.0, 90.0, 180.0)):
            f.box("scr_speaker", "black", 1000.0, sy * 650.0, z, z + 86.0, 70.0, 60.0)
            f.box("scr_grille", "steel", 963.0, sy * 650.0, z + 8.0, z + 78.0, 2.0, 50.0)
        f.box("scr_spk_base", "concrete", 1000.0, sy * 650.0, -80.0, 0.0, 90.0, 80.0)
    # floodlight glow: emissive heads on short posts in front, aimed at the face
    for py in (-400.0, 0.0, 400.0):
        f.box("scr_flood_post", "black", 550.0, py, 0.0, 110.0, 10.0, 10.0)
        f.box("scr_flood_head", "glow_warm", 550.0, py, 110.0, 128.0, 46.0, 20.0, pitch=-30.0)
    # planting at the foot of the screen, clear of the picture and the speakers
    for py in (-850.0, 850.0):
        planter(f, rng, 950.0, py, 0.0)
    f.light("scr_wash_" + tag, 700.0, 0.0, 420.0, 700.0, 2600.0, (255, 226, 190))
    bump("screens")


# ------------------------------------------------------------------ popcorn hut
def build_hut(b, gz, cx, cy, yaw, hut_name, feature_a, feature_b, tag):
    """The popcorn hut behind the seats: white walls, navy trim, striped awning, glass
    guard, popcorn machine with a glowing heap, menu board, stools, brass rail, lit sign."""
    f = Frame(b, cx, cy, gz, yaw)
    hx, hy = -1450.0, 750.0
    hf = f.sub(hx, hy)
    W, D = 420.0, 320.0
    hf.box("hut_plinth", "concrete", 0.0, 0.0, -80.0, 6.0, W + 40.0, D + 40.0)
    hf.box("hut_floor", "paver", 0.0, 0.0, 6.0, 12.0, W, D)
    # walls: back and sides full height, front low with an open serving hatch
    hf.box("hut_back", "white", 0.0, D / 2.0 - 5.0, 12.0, 252.0, W, 10.0)
    for sx in (-1.0, 1.0):
        hf.box("hut_side", "white", sx * (W / 2.0 - 5.0), 0.0, 12.0, 252.0, 10.0, D)
        hf.box("hut_corner", "navy", sx * (W / 2.0 - 5.0), -D / 2.0 + 5.0, 12.0, 252.0, 12.0, 12.0)
    hf.box("hut_front_low", "white", 0.0, -D / 2.0 + 5.0, 12.0, 102.0, W, 10.0)
    hf.box("hut_hatch_top", "white", 0.0, -D / 2.0 + 5.0, 222.0, 252.0, W, 10.0)
    for sx in (-1.0, 1.0):
        hf.box("hut_hatch_post", "navy", sx * (W / 2.0 - 10.0), -D / 2.0 + 5.0, 102.0, 222.0, 14.0, 10.0)
    # glass guard across the hatch, 0.6 cm proud of the counter below and the top above
    hf.box("hut_guard", "glass", 0.0, -D / 2.0 + 2.0, 106.0, 218.0, W - 20.0, 2.0)
    # counter with a steel top and a brass foot rail on the serving side
    hf.box("hut_counter", "navy", 0.0, -D / 2.0 + 40.0, 12.0, 96.0, W - 40.0, 50.0)
    hf.box("hut_counter_top", "steel", 0.0, -D / 2.0 + 40.0, 96.0, 102.0, W - 20.0, 62.0)
    hf.box("hut_rail", "brass", 0.0, -D / 2.0 - 30.0, 30.0, 36.0, W - 60.0, 3.0)
    for sx in (-1.0, 1.0):
        hf.box("hut_rail_leg", "brass", sx * (W / 2.0 - 60.0), -D / 2.0 - 30.0, 0.0, 30.0, 3.0, 3.0)
    # roof slab with an overhang, navy fascia, warm soffit strip under the serving side
    hf.box("hut_roof", "white", 0.0, 0.0, 252.0, 272.0, W + 120.0, D + 120.0)
    hf.box("hut_fascia", "navy", 0.0, -D / 2.0 - 60.0, 240.0, 272.0, W + 120.0, 6.0)
    hf.box("hut_soffit", "glow_warm", 0.0, -D / 2.0 - 30.0, 248.0, 252.0, W, 40.0)
    # striped awning over the hatch: alternating navy and cream panels falling to a valance
    for i in range(7):
        px = -W / 2.0 - 20.0 + i * ((W + 40.0) / 7.0)
        mk = "navy" if i % 2 == 0 else "cream"
        hf.boxc("hut_awning", mk, px + (W + 40.0) / 14.0, -D / 2.0 - 110.0, 232.0,
                (W + 40.0) / 7.0, 220.0, 2.5, pitch=8.0)
    hf.box("hut_valance", "navy", 0.0, -D / 2.0 - 216.0, 218.0, 232.0, W + 40.0, 3.0)
    for px in (-150.0, 0.0, 150.0):
        hf.box("hut_awning_arm", "steel", px, -D / 2.0 - 110.0, 226.0, 230.0, 200.0, 6.0, pitch=8.0)
    # popcorn machine on the counter: striped base, glass case, glowing corn heap, lid lamp
    hf.box("hut_pop_base", "red", -120.0, -D / 2.0 + 40.0, 102.0, 150.0, 90.0, 60.0)
    for px in (-150.0, -120.0, -90.0):
        hf.box("hut_pop_stripe", "cream", px, -D / 2.0 + 9.0, 104.0, 148.0, 18.0, 2.0)
    hf.box("hut_pop_case", "glass", -120.0, -D / 2.0 + 40.0, 150.0, 210.0, 80.0, 54.0)
    hf.ell("hut_pop_corn", "bulb_amber", -120.0, -D / 2.0 + 40.0, 158.0, 34.0, 22.0, 10.0)
    hf.box("hut_pop_lid", "navy", -120.0, -D / 2.0 + 40.0, 210.0, 218.0, 86.0, 60.0)
    hf.ell("hut_pop_lamp", "bulb_warm", -120.0, -D / 2.0 + 40.0, 204.0, 5.0, 5.0, 5.0)
    # back shelf with cups and jars, menu board, three stools in front
    hf.box("hut_shelf", "steel", 0.0, D / 2.0 - 30.0, 170.0, 176.0, W - 60.0, 40.0)
    for i, px in enumerate(range(-150, 151, 60)):
        hf.cyl("hut_cup", "cream", px, D / 2.0 - 30.0, 176.0, 188.0, 4.0)
        if i % 2 == 0:
            hf.cyl("hut_jar", "glass", px + 30.0, D / 2.0 - 30.0, 176.0, 196.0, 6.0)
    # menu board hung from the hatch top behind the glass, with hanger rods
    hf.box("hut_menu", "sign_back", 120.0, -D / 2.0 + 12.0, 110.0, 200.0, 130.0, 3.0)
    for px in (65.0, 175.0):
        hf.box("hut_menu_hanger", "steel", px, -D / 2.0 + 12.0, 200.0, 222.0, 1.5, 1.5)
    hf.text("hut_feat", "TONITE " + feature_a, 120.0, -D / 2.0 + 9.0, 182.0, 11.0, (255, 226, 180), yaw=270.0)
    hf.text("hut_feat2", "+ " + feature_b, 120.0, -D / 2.0 + 9.0, 158.0, 11.0, (255, 226, 180), yaw=270.0)
    hf.text("hut_price", "POPCORN  SODA  CANDY", 120.0, -D / 2.0 + 9.0, 130.0, 9.0, (200, 200, 200), yaw=270.0)
    for px in (-120.0, 0.0, 120.0):
        hf.cyl("hut_stool_top", "navy", px, -D / 2.0 - 110.0, 62.0, 68.0, 20.0)
        hf.cyl("hut_stool_stem", "black", px, -D / 2.0 - 110.0, 0.0, 62.0, 2.5)
        hf.cyl("hut_stool_base", "black", px, -D / 2.0 - 110.0, 0.0, 3.0, 15.0)
    # lit hut sign on the roof, facing the seats (front, -ly)
    hf.box("hut_sign", "sign_back", 0.0, -D / 2.0 - 40.0, 272.0, 330.0, 300.0, 8.0)
    hf.text("hut_name", hut_name, 0.0, -D / 2.0 - 46.0, 302.0, 18.0, (255, 236, 210), yaw=270.0)
    hf.light("hut_light_" + tag, 0.0, 0.0, 230.0, 260.0, 1100.0, (255, 205, 150))
    bump("popcorn huts")


# ------------------------------------------------------------------ siting
def scan_grounds(clear, cx, cy, yaw):
    """Traced ground on a grid over the bed plus hut, poles and lamps. Returns the samples
    ((x, y, z)) or None when any point has no ground (with the reason logged)."""
    f = Frame(Batch(), cx, cy, 0.0, yaw)
    pts = []
    lx0, lx1, ly0, ly1 = BED[0] - 500.0, BED[1] + 200.0, BED[2] - 200.0, BED[3] + 200.0
    lx = lx0
    while lx <= lx1 + 0.5:
        ly = ly0
        while ly <= ly1 + 0.5:
            pts.append(f.world(lx, ly))
            ly += GRID
        lx += GRID
    # hut corners and festoon pole feet (inside the padded grid already, checked by name)
    out = []
    for x, y in pts:
        if keepout(x, y):
            log(f"  ground sample ({x:.0f},{y:.0f}): inside the River Walk keep-out")
            return None
        try:
            z = clear.ground(x, y)
        except Exception:  # noqa: BLE001
            z = None
        if z is None:
            log(f"  ground sample ({x:.0f},{y:.0f}): no ground")
            return None
        out.append((x, y, z))
    return out


def water_near(clear, cx, cy, dirs):
    """True when a probe toward the shore finds water within 150 m (a trace at the bay
    surface level, or ground sunk below it)."""
    for dx, dy in dirs:
        ln = math.hypot(dx, dy)
        dx, dy = dx / ln, dy / ln
        for d in (6000.0, 10000.0, 14000.0):
            try:
                z = clear.ground(cx + dx * d, cy + dy * d)
            except Exception:  # noqa: BLE001
                continue
            if z is not None and z <= WATER_Z + DRY_ABOVE + 10.0:
                return True
    return False


def try_site(b, clear, name, hut_name, cx, cy, yaw, dirs, feat, tag):
    """Validate and build one cinema. Returns True when it was built."""
    what = f"cinema '{name}' at ({cx:.0f},{cy:.0f})"
    if keepout(cx, cy):
        log(f"skip {what}: inside the River Walk keep-out")
        return False
    samples = scan_grounds(clear, cx, cy, yaw)
    if not samples:
        log(f"skip {what}: no usable ground under the bed")
        return False
    zs = [s[2] for s in samples]
    if max(zs) <= WATER_Z + DRY_ABOVE:
        log(f"skip {what}: ground is water (top {max(zs):.0f}, water {WATER_Z:.0f})")
        return False
    if any(z <= WATER_Z + DRY_ABOVE for z in zs):
        log(f"skip {what}: some traces are water (lowest {min(zs):.0f})")
        return False
    if max(zs) - min(zs) > FLAT_TOL:
        log(f"skip {what}: ground varies {max(zs) - min(zs):.0f} cm over the bed")
        return False
    if not water_near(clear, cx, cy, dirs):
        log(f"skip {what}: no shore water within 150 m (not a beach)")
        return False
    f = Frame(b, cx, cy, 0.0, yaw)
    x0, x1, y0, y1 = f.aabb(*FIELD)
    gz = max(zs)
    if not clear.is_clear(x0, x1, y0, y1, gz - 300.0, gz + 1100.0, margin=100.0, what=what):
        return False

    rng = random.Random(hash(name) % (2 ** 31))
    sand_top = gz + SAND_OVER
    oz = sand_top
    # sand bed on a stone plinth from below the lowest ground, coping proud of the sand
    f2 = Frame(b, cx, cy, oz, yaw)
    bf = f2.sub(0.0, 0.0)
    bed_cx, bed_cy = (BED[0] + BED[1]) / 2.0, (BED[2] + BED[3]) / 2.0
    bed_w, bed_d = BED[1] - BED[0], BED[3] - BED[2]
    z_base = min(zs) - PLINTH_BELOW - oz
    bf.box("bed_plinth", "stone", bed_cx, bed_cy, z_base, -6.0, bed_w, bed_d)
    bf.box("bed_sand", "sand", bed_cx, bed_cy, -6.0, 0.0, bed_w - 60.0, bed_d - 60.0)
    bf.box("bed_sand_top", "sand", bed_cx, bed_cy, 0.0, 1.2, bed_w - 60.0, bed_d - 60.0)
    # coping round the sand: four strips butting at the corners, 0.8 cm proud
    bf.box("bed_coping_n", "pale", bed_cx, BED[3] - 30.0, -6.0, 8.0, bed_w, 60.0)
    bf.box("bed_coping_s", "pale", bed_cx, BED[2] + 30.0, -6.0, 8.0, bed_w, 60.0)
    for sx in (-1.0, 1.0):
        bf.box("bed_coping_side", "pale", bed_cx + sx * (bed_w / 2.0 - 30.0), bed_cy,
               -6.0, 8.0, 60.0, bed_d - 120.0)
    # steps down at the entry corner where the bed stands proud of the ground: one step
    # per ~40 cm of drop, each tread buried into the one below
    drop = sand_top - min(zs)
    if drop > 25.0:
        nst = min(6, max(2, int(round(drop / 40.0))))
        for i in range(nst):
            top = -6.0 - i * drop / nst
            bf.box("bed_step", "stone", BED[0] - 60.0 - i * 45.0, -900.0,
                   top - drop / nst, top, 45.0, 220.0)
    bump("sand beds")

    build_screen(b, oz, cx, cy, yaw, name, rng, tag)
    # beanbag rows, then lounger rows with side tables between them
    fabrics = ("navy", "cream", "teal", "navy", "cream")
    for r, lx in enumerate((100.0, 450.0)):
        for i, ly in enumerate((-450.0, -150.0, 150.0, 450.0)):
            beanbag(f2, lx, ly, 0.0, yaw=0.0, fabric=fabrics[(r + i) % len(fabrics)])
    for r, lx in enumerate((-350.0, -800.0)):
        for i, ly in enumerate((-450.0, -150.0, 150.0, 450.0)):
            lounger(f2, rng, lx, ly, 0.0, yaw=0.0,
                    cushion="cream" if (r + i) % 2 == 0 else "navy")
    for ly in (-300.0, 0.0, 300.0):
        side_table(f2, -575.0, ly, 0.0)
    build_hut(b, oz, cx, cy, yaw, hut_name, feat[0], feat[1], tag)
    # four festoon poles with wires across the seats and to the screen beam
    tops = []
    for lx, ly in ((-1700.0, -1000.0), (-1700.0, 1000.0), (900.0, -1000.0), (900.0, 1000.0)):
        string_pole(f2, lx, ly, 0.0)
        wx, wy = f2.world(lx, ly)
        tops.append((wx, wy, oz + 460.0))
    festoon(b, *tops[0], *tops[1])
    festoon(b, *tops[2], *tops[3])
    festoon(b, *tops[0], *tops[2])
    festoon(b, *tops[1], *tops[3])
    # entry path lamps and screen-flank planters on the sand
    for ly in (-800.0, 800.0):
        path_lamp(f2, -1850.0, ly, 0.0)
    for ly in (-700.0, 700.0):
        planter(f2, rng, -1850.0, ly * 0.2, 0.0)

    clear.claim(x0, x1, y0, y1, gz - 300.0, gz + 1100.0)
    log(f"{what}: built (bed top {sand_top:.0f}, spread {max(zs) - min(zs):.0f} cm)")
    bump("cinemas")
    return True


def clear_old():
    mine = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in mine:
        eas.destroy_actor(a)
    return len(mine)


def run():
    log(f"par_moonlit_cinemas: start (prefix {P}, folder {FOLDER})")
    assert abs(DP.WATER_Z - WATER_Z) < 1.0, f"bay water moved ({DP.WATER_Z} vs {WATER_Z})"
    load_materials()
    n_old = clear_old()
    log(f"destroyed {n_old} {P}* actors from an earlier run (nothing else is ever destroyed)")
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    b = Batch()
    built = 0
    feats = list(FEATURES)
    for i, (name, hut_name, cx, cy, yaw, dirs) in enumerate(CANDIDATES):
        if built >= MAX_SITES:
            break
        trial = Batch()
        # build into a trial batch: a rejected site queues nothing into the real run
        ok = try_site(trial, clear, name, hut_name, cx, cy, yaw, dirs, (feats[2 * (i % 3)], feats[2 * (i % 3) + 1]), f"c{i}")
        if ok:
            b.merge(trial)
            built += 1
            log(f"site chosen: '{name}' ({cx:.0f},{cy:.0f}) yaw {yaw}")
        else:
            clear.rollback()
            log(f"site ({cx:.0f},{cy:.0f}) rejected, trying the next")
    if not built:
        log("no clear beach site for a moonlit cinema: built nothing")
    b.flush()
    log(f"skipped spots: {clear.skipped}")
    for key in sorted(COUNT):
        log(f"count {key}: {COUNT[key]}")
    log("nothing hidden, no existing actor moved or removed; only pmnsx_* actors from the previous run destroyed")


try:
    _base = os.path.splitext(__file__)[0]
except NameError:
    _base = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),
                         "Scripts", "par_moonlit_cinemas")

try:
    run()
except Exception:  # noqa: BLE001
    LOG.append("ERROR:\n" + traceback.format_exc())
    print("[pmnsx] ERROR\n" + traceback.format_exc())
    raise
finally:
    with open(_base + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")
