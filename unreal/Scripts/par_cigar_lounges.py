"""par_cigar_lounges: Cigar and cognac lounges with terraces (job 741).

SWARM.md job row 741, word for word:
"| 741 | `par_cigar_lounges` | Cigar and cognac lounges with terraces: club chairs in grey and black, "
"a humidor wall, a terrace over the river | `pcgrx_` | `City/Paradise/CigarLounges` |  | open |"

Governing text (SWARM.md "City build-out", "Outside cleanup" and "Wave 2 (Ryan, Dec 12 night):
jobs 80-111", plus the utopia rule at the top of SWARM.md): additions only, your own prefix and
folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log
where that finds nothing usable. The look: whites, greys, glass, brushed and dark metal, blacks;
no browns on anything new (no wood, terracotta, tan or bronze-brown furniture), real proportions,
invented names, no people, no real brands. Never build on Ryan's tower or inside another job's
footprint; clear of the River Walk keep-out (`rw_keepout.py`) and of the River Walk street ring,
promenade, paths and west plaza (`rw_streets.py` plan). Every RULES.md pass holds (bug pass,
cleanup pass, photoreal bar, cross-check by another AI family). No final pass.

Placement (the job row names no coordinates, so the spots are found at run time, as job 647
`par_whiskey_lounges` does, and every candidate is checked before anything is built there):
- One river terrace: a compact open pavilion (2850 x 1650 cm pad -- a full hall footprint cannot
  fit inside RW_SITE clear of the street ring, so the river piece is the terrace itself, as the
  job row reads). Candidate centres are searched on the River Walk loop rings tangent to the loop
  (`district_plan.at()`, offsets 5500/5900/6300 cm from the centreline, thetas every 5 degrees
  tried from the south-east diagonal (315 degrees) outward, where the site corners give the room;
  verified against `district_plan` that the first candidate passes the site and offset guards). A
  candidate is built only if its whole grass-apron footprint is inside `district_plan.RW_SITE`,
  every apron sample point is outside the `rw_keepout` keep-out and at ring offset >= 3750 cm
  (off the street ring at outer_bank..+600 and its lamps/trees), its footprint box does not meet
  the park spine path or either inlet path (`rw_streets.PATHS`), the traced ground is land within
  400 cm of street level under all 9 sample points and varies by at most 300 cm, and
  `Clearance.is_clear` passes over the whole footprint. The pavilion stands on a 260 cm stone
  podium reached by steps at the back, its glass rail on the river side looking over the street
  ring toward the water; a candidate that fails any test is skipped and logged with the reason.
- Up to two more lounges in Uptown (the north district, `outskirts_plan` district "north" -- the
  district SWARM.md themes as "lounges, cigar and jazz"): the centre of each block, tried in
  `outskirts_plan.seed(block)` order, with the same ground, flatness, keep-out and clearance
  tests. If the river site fits nothing, a third Uptown lounge is built instead and the miss is
  logged, so the job still delivers three lounges.
- `city_clear` runs with allow_water=True (the east half of the River Walk sits inside its coarse
  bay-water rectangles, as jobs 55/58/267 do); the ground test still rejects every point whose
  traced top is the bay water surface, and the ring-offset test rejects the river channel itself.

What it builds (label prefix pcgrx_, folder City/Paradise/CigarLounges; existing materials and
engine shapes only, every path checked under unreal/Content before anything is destroyed, no new
assets, nothing hidden, nothing removed except its own prefix):
- Up to three full Uptown lounges (two when the river pavilion builds), each: a grass apron,
  paved pad and kerb ring (with a gap at the entry walk); a low hall (dark stone end walls,
  full-height glass fronts with slim black
  mullions and brass kick plates, double glass doors front and back, deep roof slab whose front
  and back fascias carry the lounge's invented name in lit bands, roof plant, a stone fireplace
  with an ember bed and a brass mantel whose chimney breast rises through the roof); a
  glass-fronted humidor wall (charcoal panel, warm glow backing, steel shelves with horizontal
  cigar bundles, brass-banded charcoal boxes with cream labels, a steel humidifier unit beside
  it); a cognac bar (stone-dark counter with a brass foot rail, a back-lit bottle wall behind it,
  snifters and a decanter on the top, stools in grey and black); club chairs in facing grey and
  black pairs round low tables with candles and glasses, side tables with low lamps, and two
  window booths; and a front terrace with more grey/black chair pairs, a fire pit, planters,
  festoon strings and bollards, plus a lit entry canopy and a blade sign on the walk.
- The river terrace pavilion: a raised stone podium deck under an open pergola (steel posts,
  beams and rafters, festoon strings under the front beam), with the same glass-fronted humidor
  cabinet against the back, a small cognac bar counter with snifters, a decanter, stools and a
  bottle shelf behind it, grey/black club chair pairs, a lamp side table, a fire pit, planters,
  a glass rail with a steel shoe and cap on the river side, stone steps at the back between two
  bollards, and a blade sign on the entry walk carrying its invented name.
Repeated parts are instanced (one ISM actor per part); point lights cast no shadows. No people,
no real brands, no browns.

Run in the live editor (PC session only, after the districts it sits between):
    py "Scripts/par_cigar_lounges.py"
Log: par_cigar_lounges.txt next to this script. Safe to re-run: it destroys every pcgrx_ actor first.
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
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

try:
    import rw_keepout as RWK  # noqa: E402 -- import-safe: defines rw_keepout(), audits only as __main__
except Exception:  # noqa: BLE001
    RWK = None

P = "pcgrx_"
FOLDER = "City/Paradise/CigarLounges"

LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
# Existing materials only, first choice first. Every path was checked against unreal/Content on
# this branch. A key with no loadable path stops the run before anything is destroyed (item 8).
MATS = {
    "grass": [PD + "MI_ParkX_Grass"],
    "pave": [PD + "MI_ParkX_Pave"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "field": [LX + "M_Lifex_PaverField", PD + "MI_ParkX_Pave"],
    "stone": [PLZ + "M_PLZ_Stone", RB + "M_RB_PathGranite"],
    "stone_dark": [PLZ + "M_PLZ_StoneDark", PLZ + "M_PLZ_Stone"],
    "stone_white": [PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "charcoal": [SG + "M_SGN_Charcoal", PLZ + "M_PLZ_StoneDark"],
    "grey_cushion": [PLZ + "M_PLZ_Concrete"],
    "dark_metal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass", SF + "M_SF_GlassUpper"],
    "amber": [SF + "M_SF_Amber"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "glow_warm": [SG + "M_SGN_GlowWarm", SF + "M_SF_DrumGlow"],
    "shelf_glow": [LX + "M_Lifex_ShelfGlow", LX + "M_Lifex_CounterGlow"],
    "counter_glow": [LX + "M_Lifex_CounterGlow", SG + "M_SGN_GlowWarm"],
    "warmstrip": [SF + "M_SF_WarmStrip", LX + "M_Lifex_CounterGlow"],
    "wire": [LX + "M_Lifex_Black"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_Shrub"],
    "bloom": [PD + "M_ParkX_Bloom"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "candle": [LX + "M_Lifex_Candle"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

CLUB_NAMES = ["The Velvet Humidor", "Ash & Amber", "Cinder & Rye",
              "The Cognac Cellar", "Smoke & Velvet", "The Gilded Cinder",
              "Ember Hall", "The Nightcap Humidor"]
CLUB_STEMS = ["Cinder", "Ember", "Velvet", "Ashen", "Smoked",
              "Gilded", "Sable", "Marlowe", "Wren", "Juniper"]
CLUB_TAILS = ["Humidor", "Lounge", "Cellar", "Club", "Hall"]
RIVER_NAME = "RIVERBEND HUMIDOR"

SITE_W, SITE_D = 4600.0, 2800.0      # paved pad of a full lounge, cm (lx x ly in the lounge frame)
PAV_W, PAV_D = 2850.0, 1650.0        # paved pad of the compact river terrace pavilion
APRON = 300.0                        # grass apron past the kerb, each side
HALL_W, HALL_D, HALL_H = 2600.0, 1300.0, 400.0
HALL_LY = -250.0                     # hall centre, ly in the site frame (terrace in front at +ly)
PODIUM_RIVER = 260.0                 # stone podium height for the river terrace pavilion
FLAT_TOL = 300.0
WATER_TOL = 5.0
RIVER_MIN_OFF = 3750.0               # inner sample points stay this far off the loop centreline
RIVER_OFFSETS = (5500.0, 5900.0, 6300.0)
MAX_LOUNGES = 3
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
    for path in (CUBE, CYL, SPHERE):
        if unreal.load_asset(path) is None:
            raise RuntimeError(f"missing engine mesh: {path}")
    if not eal.does_asset_exist(TEXT_MAT):
        log(f"  note: text material {TEXT_MAT} missing; signs use the default text material")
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


NO_SHADOW = ("glow", "bulb", "glass", "wire", "bloom", "flower", "candle", "counter", "shelf", "amber", "warmstrip")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A lounge builds into its own Batch, merged only
    when the whole lounge succeeds."""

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

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 195, 130)):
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


_text_mat = [None]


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
    if _text_mat[0] is None and eal.does_asset_exist(TEXT_MAT):
        _text_mat[0] = unreal.load_asset(TEXT_MAT)
    if _text_mat[0] is not None:
        try:
            c.set_editor_property("text_material", _text_mat[0])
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
    """A local frame: lx along the lounge frontage, ly toward the terrace/front, z up from oz.
    Parts take z0..z1 (heights above the frame) unless *c (a centre height)."""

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

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 195, 130)):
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


def in_river_keepout(x, y):
    """True when x, y is inside the River Walk keep-out (never build there)."""
    if RWK is None:
        return False
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception:  # noqa: BLE001
        return False


def ring_offset(x, y):
    """Ring offset of (x, y) from the River Walk loop centreline (rw_keepout's method)."""
    cx, cy = DP.LOOP_C
    lo, hi = -DP.LOOP_B + 1.0, 30000.0
    for _ in range(40):
        m = (lo + hi) / 2.0
        a, b = DP.ring(m)
        if ((x - cx) / a) ** 2 + ((y - cy) / b) ** 2 > 1.0:
            lo = m
        else:
            hi = m
    return hi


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


def club_chair(f, lx, ly, z0, yaw=0.0, grey=False):
    """A club chair in black or grey: seat, tilted back, rolled arms, brass feet and studs.
    The sitter faces the sub-frame's +ly."""
    cf = f.sub(lx, ly, yaw, z0)
    body = "charcoal" if grey else "black"
    cush = "grey_cushion" if grey else "dark_metal"
    cf.box("chair_seat", body, 0.0, 0.0, 38.0, 52.0, 76.0, 72.0)
    cf.box("chair_cushion", cush, 0.0, 2.0, 52.0, 60.0, 64.0, 60.0)
    cf.box("chair_back", body, 0.0, -36.0, 52.0, 116.0, 76.0, 14.0, pitch=-8.0)
    cf.box("chair_back_pad", cush, 0.0, -29.0, 62.0, 106.0, 60.0, 9.0, pitch=-8.0)
    for sx in (-1.0, 1.0):
        cf.box("chair_arm", body, sx * 41.0, 2.0, 52.0, 82.0, 12.0, 72.0)
        cf.box("chair_arm_top", cush, sx * 41.0, 2.0, 82.0, 88.0, 14.0, 74.0)
        for sy in (-26.0, 28.0):
            cf.cyl("chair_foot", "brass", sx * 34.0, sy, -2.0, 6.0, 3.0)
    for i in range(5):
        cf.ell("chair_stud", "brass", -24.0 + i * 12.0, -47.0, 108.0, 1.6, 1.6, 1.6)
    bump("club chairs")


def low_table(f, lx, ly, z0, rng):
    """A low round cocktail table: black pedestal, stone top, candle and two glasses."""
    tf = f.sub(lx, ly, 0.0, z0)
    tf.cyl("lot_foot", "black", 0.0, 0.0, -2.0, 2.0, 30.0)
    tf.cyl("lot_stem", "black", 0.0, 0.0, 2.0, 44.0, 4.0)
    tf.cyl("lot_top", "stone", 0.0, 0.0, 44.0, 50.0, 52.0)
    tf.cyl("lot_rim", "brass", 0.0, 0.0, 42.0, 45.0, 53.0)
    tf.cyl("lot_candle", "candle", 12.0, -6.0, 50.0, 62.0, 2.8)
    tf.ell("lot_flame", "bulb_warm", 12.0, -6.0, 65.0, 1.8, 1.8, 2.8)
    for i in range(2):
        a = 140.0 + i * 80.0
        gx, gy = rel(0.0, 0.0, a, 26.0, 0.0)
        tf.cyl("lot_glass", "glass", gx, gy, 50.0, 60.0, 3.0)
        tf.cyl("lot_pour", "amber", gx, gy, 50.0, 55.0, 2.2)
    bump("low tables")


def table_lamp(f, lx, ly, z0):
    """A low table lamp: brass stem, glowing drum shade, warm bulb inside."""
    f.cyl("lamp_base", "brass", lx, ly, z0, z0 + 4.0, 10.0)
    f.cyl("lamp_stem", "brass", lx, ly, z0 + 4.0, z0 + 34.0, 1.8)
    f.cyl("lamp_shade", "glow_warm", lx, ly, z0 + 34.0, z0 + 52.0, 13.0)
    f.cyl("lamp_cap", "black", lx, ly, z0 + 52.0, z0 + 55.0, 13.5)
    f.ell("lamp_bulb", "bulb_warm", lx, ly, z0 + 42.0, 3.0, 3.0, 4.0)
    bump("table lamps")


def side_table_with_lamp(f, lx, ly, z0):
    """A small side table between two chairs with a low lamp on top."""
    f.box("side_top", "stone", lx, ly, z0 + 44.0, z0 + 49.0, 44.0, 44.0)
    f.box("side_body", "black", lx, ly, z0 - 2.0, z0 + 44.0, 30.0, 30.0)
    f.box("side_trim", "brass", lx, ly, z0 + 40.0, z0 + 44.0, 32.0, 32.0)
    table_lamp(f, lx, ly, z0 + 49.0)
    bump("side tables")


def chair_pair(f, lx, ly, z0, yaw, rng):
    """A black club chair and a grey club chair facing each other across a low table,
    with a lamp side table to one side."""
    pf = f.sub(lx, ly, yaw, 0.0)
    club_chair(pf, 0.0, -95.0, z0, yaw=0.0, grey=False)
    club_chair(pf, 0.0, 95.0, z0, yaw=180.0, grey=True)
    low_table(pf, 0.0, 0.0, z0, rng)
    side_table_with_lamp(pf, 95.0, 0.0, z0)
    bump("chair pairs")


def booth(f, lx, ly, z0, yaw=0.0):
    """A booth: a black banquette U with a grey seat round a stone table, pendant above.
    The sitter faces the sub-frame's +ly."""
    bf = f.sub(lx, ly, yaw, z0)
    W, D = 260.0, 150.0
    bf.box("booth_back", "black", 0.0, -D / 2.0, -2.0, 110.0, W, 24.0)
    bf.box("booth_back_top", "dark_metal", 0.0, -D / 2.0, 110.0, 118.0, W, 28.0)
    for sx in (-1.0, 1.0):
        bf.box("booth_side", "black", sx * (W / 2.0 - 12.0), 20.0, -2.0, 100.0, 24.0, D - 24.0)
    bf.box("booth_seat", "grey_cushion", 0.0, -10.0, 40.0, 52.0, W - 48.0, D - 60.0)
    bf.box("booth_table", "stone", 0.0, 45.0, 70.0, 75.0, 150.0, 70.0)
    bf.box("booth_ped", "black", 0.0, 45.0, -2.0, 70.0, 10.0, 10.0)
    bf.cyl("booth_candle", "candle", -30.0, 45.0, 75.0, 88.0, 3.0)
    bf.ell("booth_flame", "bulb_warm", -30.0, 45.0, 91.0, 2.0, 2.0, 3.0)
    bf.cyl("booth_glass", "glass", 30.0, 45.0, 75.0, 86.0, 3.2)
    bf.cyl("booth_cord", "black", 0.0, 10.0, 296.0, 424.0, 1.2)
    bf.cyl("booth_shade", "brass", 0.0, 10.0, 272.0, 300.0, 22.0)
    bf.ell("booth_bulb", "bulb_warm", 0.0, 10.0, 268.0, 4.0, 4.0, 6.0)
    bump("booths")


# ------------------------------------------------------------------ humidor and bar
def humidor_wall(f, lx, ly, z0):
    """The humidor wall: a charcoal cabinet with a glass front (three framed panes), a warm
    glow backing, steel shelves of horizontal cigar bundles (charcoal sticks with brass bands,
    laid along lx), brass-banded charcoal boxes with cream labels on the bottom shelf, and a
    steel humidifier unit with glowing slots standing beside it. Faces +ly."""
    bf = f.sub(lx, ly, 0.0, z0)
    W = 900.0
    bf.box("hum_panel", "charcoal", 0.0, -18.0, 0.0, 282.0, W, 12.0)
    bf.box("hum_floor", "steel", 0.0, 0.0, 18.0, 24.0, W - 40.0, 40.0)
    bf.box("hum_plinth", "black", 0.0, 0.0, -2.0, 18.0, W + 20.0, 52.0)
    bf.box("hum_glow", "counter_glow", 0.0, -12.0, 28.0, 272.0, W - 60.0, 1.5)
    for sx in (-1.0, 1.0):
        bf.box("hum_cheek", "black", sx * (W / 2.0 - 6.0), 0.0, 0.0, 292.0, 12.0, 48.0)
    bf.box("hum_cornice", "brass", 0.0, 8.0, 282.0, 294.0, W + 16.0, 44.0)
    bf.text("hum_label", "HUMIDOR", 0.0, 31.0, 288.0, 10.0, (66, 40, 14), yaw=90.0)
    # bottom shelf: brass-banded charcoal boxes with cream labels
    for i in range(8):
        bx = -W / 2.0 + 95.0 + i * 102.0
        bf.box("hum_box", "charcoal", bx, 2.0, 24.0, 52.0, 30.0, 24.0)
        bf.box("hum_box_band", "brass", bx, 2.0, 36.0, 39.0, 30.6, 24.6)
        bf.box("hum_box_label", "stone_white", bx, 14.4, 41.0, 49.0, 16.0, 1.2)
    # two shelves of cigar bundles: three horizontal sticks (along lx) per bundle, brass band
    for sz in (68.0, 138.0):
        bf.box("hum_shelf", "steel", 0.0, 2.0, sz, sz + 3.0, W - 40.0, 34.0)
        bf.box("hum_shelf_light", "shelf_glow", 0.0, 18.0, sz - 3.0, sz, W - 60.0, 2.0)
        top = sz + 3.0
        for i in range(12):
            bx = -W / 2.0 + 80.0 + i * 68.0
            for dy in (-2.6, 0.0, 2.6):
                bf.rod("hum_cigar", "charcoal", bx, 2.0 + dy, top + 1.3, 17.0, 1.15, pitch=90.0)
            bf.rod("hum_cigar_band", "brass", bx, 2.0, top + 1.3, 2.0, 1.45, pitch=90.0)
    # glass front: three framed panes, brass stiles/rails and vertical pulls
    for px in (-300.0, 0.0, 300.0):
        bf.box("hum_glass", "glass", px, 24.0, 20.0, 274.0, 293.0, 2.5)
    bf.box("hum_rail_top", "brass", 0.0, 24.0, 268.0, 276.0, W - 20.0, 5.0)
    bf.box("hum_rail_bot", "brass", 0.0, 24.0, 18.0, 26.0, W - 20.0, 5.0)
    for mx in (-450.0, -150.0, 150.0, 450.0):
        bf.box("hum_stile", "brass", mx, 24.0, 18.0, 276.0, 7.0, 6.0)
    for mx in (-150.0, 150.0):
        bf.cyl("hum_pull", "brass", mx, 30.0, 110.0, 200.0, 1.8)
        bf.box("hum_pull_mount", "steel", mx, 27.0, 128.0, 132.0, 4.0, 5.0)
        bf.box("hum_pull_mount", "steel", mx, 27.0, 180.0, 184.0, 4.0, 5.0)
    # humidifier unit beside the cabinet: steel body, three glowing slots, black vent
    uf = bf.sub(W / 2.0 + 105.0, 0.0, 0.0, 0.0)
    uf.box("humid_body", "steel", 0.0, 0.0, -2.0, 162.0, 80.0, 44.0)
    uf.box("humid_top", "black", 0.0, 0.0, 162.0, 170.0, 84.0, 48.0)
    for vz in (42.0, 82.0, 122.0):
        uf.box("humid_slot", "bulb_warm", 0.0, 22.4, vz, vz + 6.0, 56.0, 1.2)
    for i in range(4):
        uf.box("humid_vent", "black", -24.0 + i * 16.0, 22.4, 148.0, 152.0, 6.0, 1.2)
    bump("humidor walls")


def bottle_wall(f, lx, ly, z0, yaw=0.0, width=700.0):
    """The back-lit bottle wall behind the bar: charcoal panel, warm glow backing, steel
    shelves with bottle rows, and a brass frame."""
    bf = f.sub(lx, ly, yaw, z0)
    bf.box("bw_panel", "charcoal", 0.0, -14.0, -2.0, 280.0, width, 28.0)
    bf.box("bw_glow", "counter_glow", 0.0, 0.5, 30.0, 250.0, 1.5, width - 60.0)
    rng_b = random.Random(741)
    for sz in (86.0, 156.0, 226.0):
        bf.box("bw_shelf", "steel", 0.0, 8.0, sz, sz + 3.0, width - 80.0, 16.0)
        bf.box("bw_shelf_light", "shelf_glow", 0.0, 8.0, sz - 3.0, sz, width - 84.0, 2.0)
        n = 12
        for i in range(n):
            bx = -width / 2.0 + 70.0 + i * ((width - 140.0) / (n - 1))
            tall = rng_b.random() < 0.3
            h = (34.0 if tall else 22.0) + rng_b.choice((0.0, 3.0, 6.0))
            mk = rng_b.choice(("bottle", "bottle", "glass", "amber"))
            bf.cyl("bw_bottle", mk, bx, 8.0, sz + 3.0, sz + 3.0 + h, 4.2)
            bf.cyl("bw_neck", mk, bx, 8.0, sz + 3.0 + h, sz + 7.0 + h, 1.6)
    bf.box("bw_frame_top", "brass", 0.0, 0.0, 252.0, 260.0, width - 40.0, 6.0)
    for sx in (-1.0, 1.0):
        bf.box("bw_frame_side", "brass", sx * (width / 2.0 - 20.0), 0.0, 20.0, 260.0, 6.0, 6.0)
    bf.text("bw_label", "COGNAC", 0.0, 5.0, 256.0, 8.0, (66, 40, 14), yaw=90.0)
    bump("bottle walls")


def cognac_bar(f, lx, ly, z0):
    """The cognac bar: stone-dark counter with brass foot rail, back-lit bottle wall behind,
    snifters and a decanter on the top, alternating grey/black stools, two pendants."""
    bf = f.sub(lx, ly, 0.0, z0)
    W = 700.0
    bf.box("bar_front", "stone_dark", 0.0, 0.0, -2.0, 108.0, W, 60.0)
    bf.box("bar_face_panel", "black", 0.0, 30.5, 10.0, 96.0, W - 40.0, 2.0)
    bf.box("bar_face_trim", "brass", 0.0, 30.5, 92.0, 96.0, W - 40.0, 2.5)
    bf.box("bar_top", "stone", 0.0, 0.0, 108.0, 114.0, W + 20.0, 90.0)
    bf.box("bar_rail", "brass", 0.0, 48.0, 18.0, 24.0, W - 20.0, 4.0)
    bottle_wall(bf, 0.0, -200.0, 0.0, yaw=0.0, width=W)
    for i in range(5):
        sx = -W / 2.0 + 90.0 + i * ((W - 180.0) / 4.0)
        seat = "grey_cushion" if i % 2 else "dark_metal"
        bf.cyl("bar_stool", seat, sx, 110.0, 58.0, 64.0, 17.0)
        bf.cyl("bar_stool_stem", "black", sx, 110.0, -2.0, 58.0, 2.6)
        bf.cyl("bar_stool_foot", "brass", sx, 110.0, 12.0, 15.0, 14.0)
    # snifters: short stem, wide glass bowl, amber pour inside
    for gx in (-220.0, -60.0, 120.0):
        bf.cyl("bar_snift_stem", "glass", gx, 12.0, 114.0, 120.0, 1.2)
        bf.ell("bar_snift_bowl", "glass", gx, 12.0, 126.0, 5.5, 5.5, 7.0)
        bf.ell("bar_snift_pour", "amber", gx, 12.0, 124.0, 3.8, 3.8, 4.5)
    # decanter: cylindrical glass base with amber liquid inside, domed shoulder, neck, stopper
    bf.cyl("bar_decant_base", "glass", 240.0, -8.0, 114.0, 124.0, 7.5)
    bf.cyl("bar_decant_liquid", "amber", 240.0, -8.0, 114.0, 122.0, 6.0)
    bf.ell("bar_decant_shoulder", "glass", 240.0, -8.0, 124.0, 7.5, 7.5, 3.0)
    bf.cyl("bar_decant_neck", "glass", 240.0, -8.0, 125.0, 139.0, 2.0)
    bf.ell("bar_decant_stop", "brass", 240.0, -8.0, 142.0, 3.2, 3.2, 3.2)
    for sx in (-180.0, 180.0):
        bf.cyl("bar_cord", "black", sx, 0.0, 296.0, 424.0, 1.2)
        bf.cyl("bar_shade", "brass", sx, 0.0, 272.0, 300.0, 26.0)
        bf.ell("bar_bulb", "bulb_warm", sx, 0.0, 268.0, 4.5, 4.5, 6.5)
    bump("cognac bars")


def fireplace(f, lx, ly, z0, yaw=0.0):
    """A stone fireplace: hearth, piers, lintel with a brass mantel, ember bed, chimney breast."""
    ff = f.sub(lx, ly, yaw, z0)
    W = 420.0
    ff.box("fp_hearth", "stone", 0.0, 60.0, -2.0, 10.0, W + 60.0, 170.0)
    for sx in (-1.0, 1.0):
        ff.box("fp_pier", "stone_dark", sx * (W / 2.0 - 30.0), 0.0, 10.0, 190.0, 60.0, 90.0)
    ff.box("fp_lintel", "stone_dark", 0.0, 0.0, 190.0, 230.0, W, 90.0)
    ff.box("fp_mantel", "brass", 0.0, 0.0, 230.0, 238.0, W + 20.0, 100.0)
    ff.box("fp_back", "black", 0.0, -60.0, 10.0, 190.0, W - 120.0, 20.0)
    ff.box("fp_floor", "black", 0.0, -10.0, 10.0, 16.0, W - 120.0, 100.0)
    ff.box("fp_logs", "black", 0.0, -10.0, 16.0, 30.0, 120.0, 40.0)
    ff.cyl("fp_embers", "counter_glow", 0.0, -10.0, 30.0, 35.0, 70.0)
    for k in range(4):
        fx = -51.0 + k * 34.0
        ff.ell("fp_flame", "bulb_amber", fx, -10.0, 48.0, 7.0, 7.0, 16.0)
    ff.box("fp_breast", "stone_dark", 0.0, -40.0, 230.0, 470.0, 200.0, 60.0)
    ff.box("fp_breast_cap", "brass", 0.0, -40.0, 458.0, 470.0, 210.0, 70.0)
    for sx in (-60.0, 60.0):
        ff.cyl("fp_dog", "brass", sx, 20.0, 10.0, 44.0, 2.5)
    ff.box("fp_basket", "black", W / 2.0 + 80.0, 0.0, -2.0, 40.0, 70.0, 70.0)
    for i in range(3):
        ff.rod("fp_log", "charcoal", W / 2.0 + 80.0, 0.0, 44.0 + i * 9.5, 60.0, 5.0, pitch=90.0)
    bump("fireplaces")


def fire_pit(f, lx, ly, z0):
    """A round stone fire pit: kerb ring, dark coals, an emissive ember bed and seat ring."""
    f.cyl("fire_base", "stone", lx, ly, z0 - 4.0, z0 + 6.0, 130.0)
    f.cyl("fire_wall", "stone_dark", lx, ly, z0 + 6.0, z0 + 52.0, 120.0)
    f.cyl("fire_coals", "black", lx, ly, z0 + 52.0, z0 + 58.0, 96.0)
    f.cyl("fire_embit", "counter_glow", lx, ly, z0 + 58.0, z0 + 62.0, 70.0)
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


def entry_canopy(f, lx, ly, z0, yaw, lounge_name, height=340.0):
    """The lit entry canopy over the back walk: two slim columns, a deep roof slab with a
    glowing edge, a lit name band on the approach face (-ly), and a blade sign at the path."""
    cf = f.sub(lx, ly, yaw, z0)
    W, D, H = 900.0, 420.0, height
    for sx in (-1.0, 1.0):
        cf.cyl("ent_col", "steel", sx * (W / 2.0 - 60.0), 0.0, -2.0, H, 12.0)
        cf.cyl("ent_foot", "dark_metal", sx * (W / 2.0 - 60.0), 0.0, -2.0, 10.0, 22.0)
    cf.box("ent_roof", "concrete", 0.0, 0.0, H, H + 36.0, W, D)
    cf.box("ent_fascia", "black", 0.0, -D / 2.0 - 6.0, H - 50.0, H, W, 12.0)
    cf.box("ent_glow", "glow_warm", 0.0, -D / 2.0 - 12.5, H - 44.0, H - 6.0, 1.5, W - 100.0)
    cf.text("ent_name", lounge_name, 0.0, -D / 2.0 - 15.0, H - 25.0, 16.0, (66, 40, 14), yaw=-90.0)
    cf.box("ent_edge", "glow_warm", 0.0, -D / 2.0 + 6.0, H + 2.0, H + 6.0, W - 40.0, 4.0)
    bf = cf.sub(W / 2.0 + 300.0, D / 2.0 + 60.0)
    for sy in (-110.0, 110.0):
        bf.box("blade_post", "black", 0.0, sy, -2.0, 250.0, 10.0, 10.0)
    bf.box("blade_board", "black", 0.0, 0.0, 240.0, 320.0, 10.0, 260.0)
    bf.box("blade_face", "glow_warm", 5.5, 0.0, 248.0, 312.0, 1.0, 246.0)
    bf.text("blade_name", lounge_name, 7.5, 0.0, 280.0, 13.0, (60, 38, 14), yaw=0.0)
    bump("entry canopies")


def glass_rail(f, z0, half_w=1500.0, front_ly=1345.0, return_len=285.0):
    """A glass rail in the site frame: steel posts, glass panes in a steel shoe, and a cap rail
    along the front edge (ly front_ly, half-width half_w) with returns down both sides.
    z0 is the deck top in the site frame."""
    ly = front_ly
    nseg = max(2, int(round((2.0 * half_w) / 250.0)))
    step = (2.0 * half_w) / nseg
    for i in range(nseg + 1):
        px = -half_w + i * step
        f.box("rail_post", "steel", px, ly, z0, z0 + 105.0, 6.0, 6.0)
        if i < nseg:
            f.box("rail_glass", "glass", px + step / 2.0, ly, z0 + 8.0, z0 + 98.0, step - 12.0, 2.5)
    f.box("rail_cap", "steel", 0.0, ly, z0 + 105.0, z0 + 111.0, 2.0 * half_w + 12.0, 9.0)
    f.box("rail_shoe", "steel", 0.0, ly, z0, z0 + 10.0, 2.0 * half_w + 12.0, 9.0)
    for ex in (-(half_w - 3.0), half_w - 3.0):
        cy_side = ly - return_len / 2.0
        f.box("rail_glass_side", "glass", ex, cy_side, z0 + 8.0, z0 + 98.0, 2.5, return_len - 12.0)
        for py in (ly, ly - return_len):
            f.box("rail_post_side", "steel", ex, py, z0, z0 + 105.0, 6.0, 6.0)
        f.box("rail_cap_side", "steel", ex, cy_side, z0 + 105.0, z0 + 111.0, 9.0, return_len + 12.0)
        f.box("rail_shoe_side", "steel", ex, cy_side, z0, z0 + 10.0, 9.0, return_len + 12.0)
    bump("glass rails")


# ------------------------------------------------------------------ one lounge
def hall(b, hf, lounge_name, rng):
    """The low hall in its own frame hf (oz at the pad top under the hall floor):
    shell, humidor wall, cognac bar, fireplace, chairs, booths and lights."""
    W, D, H = HALL_W, HALL_D, HALL_H
    f = hf
    f.box("hall_floor", "stone", 0.0, 0.0, -6.0, 0.5, W + 120.0, D + 120.0)
    f.box("hall_floor_in", "concrete", 0.0, 0.0, 0.5, 4.5, W, D)
    f.box("hall_rug", "black", -350.0, 150.0, 4.5, 6.0, 1100.0, 700.0)
    f.box("hall_rug_trim", "brass", -350.0, 490.0, 6.0, 7.0, 1120.0, 20.0)
    f.box("hall_roof", "concrete", 0.0, 0.0, H, H + 36.0, W + 160.0, D + 160.0)
    f.box("hall_roof_edge", "black", 0.0, 0.0, H - 26.0, H, W + 164.0, D + 164.0)
    for sx in (-1.0, 1.0):
        f.box("hall_end", "stone_dark", sx * (W / 2.0 - 30.0), 0.0, 4.0, H - 26.0, 60.0, D)
        f.box("hall_end_cap", "brass", sx * (W / 2.0 - 30.0), 0.0, H - 40.0, H - 26.0, 64.0, D + 4.0)
    # roof plant: a steel HVAC box and vent on the back half of the roof, clear of the chimney
    f.box("hall_hvac", "steel", 800.0, -330.0, H + 36.0, H + 116.0, 260.0, 170.0)
    f.box("hall_hvac_grille", "black", 800.0, -243.0, H + 56.0, H + 96.0, 200.0, 4.0)
    f.cyl("hall_vent", "dark_metal", 450.0, -380.0, H + 36.0, H + 110.0, 22.0)
    f.cyl("hall_vent_cap", "black", 450.0, -380.0, H + 110.0, H + 118.0, 28.0)
    # glass long sides in two panes each side of the central doors; mullions close the joints
    for sy in (-1.0, 1.0):
        gy = sy * (D / 2.0 - 4.0)
        for px in (-710.0, 710.0):
            f.box("hall_glass", "glass", px, gy, 22.0, 290.0, 1060.0, 3.0)
        f.box("hall_sill", "black", 0.0, gy, 4.0, 22.0, W - 120.0, 8.0)
        f.box("hall_kick", "brass", 0.0, gy + sy * 5.5, 4.0, 22.0, W - 300.0, 3.0)
        f.box("hall_head", "black", 0.0, gy, H - 44.0, H - 26.0, W - 120.0, 8.0)
        f.box("hall_header", "black", 0.0, gy, 290.0, 310.0, 372.0, 12.0)
        # warm cove strip under the roof edge inside the glass (the room itself is lit by the
        # point lights and the bar/humidor glow, so the glass stays see-through)
        f.box("hall_cove", "warmstrip", 0.0, sy * (D / 2.0 - 50.0), H - 34.0, H - 26.0, W - 200.0, 3.0)
        for mx in (-1240.0, -975.0, -710.0, -445.0, -180.0, 180.0, 445.0, 710.0, 975.0, 1240.0):
            f.box("hall_mull", "black", mx, gy, 22.0, 290.0, 10.0, 8.0)
        # double glass doors in the centre bay, brass rails, standoff pulls, threshold
        for dx in (-90.0, 90.0):
            f.box("hall_door", "glass", dx, gy, 4.0, 290.0, 180.0, 3.0)
            f.box("hall_door_rail", "brass", dx, gy + sy * 1.0, 96.0, 112.0, 180.0, 5.0)
            for mz in (100.0, 140.0):
                f.box("hall_door_mount", "steel", dx * 0.28, gy + sy * 3.5, mz - 2.0, mz + 2.0, 4.0, 4.0)
            f.cyl("hall_door_pull", "steel", dx * 0.28, gy + sy * 6.0, 90.0, 150.0, 1.8)
        f.box("hall_door_step", "stone", 0.0, gy + sy * 30.0, 0.0, 4.5, 340.0, 56.0)
    # name fascias: front (terrace side, +ly) and back (entry side), lit band plus text
    f.box("hall_fascia_f", "black", 0.0, D / 2.0 + 85.0, H - 78.0, H - 26.0, W - 200.0, 6.0)
    f.box("hall_band_f", "glow_warm", 0.0, D / 2.0 + 88.5, H - 70.0, H - 34.0, W - 280.0, 1.5)
    f.text("hall_name_f", lounge_name, 0.0, D / 2.0 + 91.0, H - 52.0, 20.0, (66, 40, 14), yaw=90.0)
    f.box("hall_fascia_b", "black", 0.0, -D / 2.0 - 85.0, H - 78.0, H - 26.0, W - 200.0, 6.0)
    f.box("hall_band_b", "glow_warm", 0.0, -D / 2.0 - 88.5, H - 70.0, H - 34.0, W - 280.0, 1.5)
    f.text("hall_name_b", lounge_name, 0.0, -D / 2.0 - 91.0, H - 52.0, 20.0, (66, 40, 14), yaw=-90.0)
    # inside: humidor wall and humidifier on the back wall west half, cognac bar east half,
    # fireplace on the west end wall, chair pairs in the middle, booths facing in from the front glass
    humidor_wall(f, -400.0, -565.0, 4.0)
    cognac_bar(f, 700.0, -380.0, 4.0)
    fireplace(f, -W / 2.0 + 190.0, -80.0, 4.0, yaw=-90.0)
    chair_pair(f, -350.0, 180.0, 4.0, 90.0, rng)
    chair_pair(f, 450.0, 220.0, 4.0, 90.0, rng)
    booth(f, -800.0, 500.0, 4.0, yaw=180.0)
    booth(f, 750.0, 500.0, 4.0, yaw=180.0)
    f.light("hall_light_bar", 700.0, -380.0, 330.0, 220.0, 900.0, (255, 195, 130))
    f.light("hall_light_fire", -W / 2.0 + 190.0, -80.0, 300.0, 200.0, 800.0, (255, 170, 110))
    bump("halls")


def build_lounge(b, cx, cy, pz, yaw, lounge_name, rng):
    """The whole ground-floor lounge in the site frame (pad top pz, frame yaw): the hall, the
    front terrace and the back entry walk with its canopy."""
    f = Frame(b, cx, cy, pz, yaw)
    deck_top = 4.0
    hf = f.sub(0.0, HALL_LY, 0.0, 0.0)
    hall(b, hf, lounge_name, rng)
    # front terrace deck on the pad, stone with a paver band at the front edge
    f.box("ter_stone", "stone", 0.0, 890.0, deck_top - 6.0, deck_top, 3000.0, 980.0)
    f.box("ter_band", "field", 0.0, 1340.0, deck_top, deck_top + 3.0, 3000.0, 80.0)
    chair_pair(f, -900.0, 950.0, deck_top, 0.0, rng)
    chair_pair(f, 100.0, 1000.0, deck_top, 0.0, rng)
    side_table_with_lamp(f, 420.0, 950.0, deck_top)
    fire_pit(f, 1050.0, 950.0, deck_top)
    for px, py, pz0 in ((-1380.0, 500.0, deck_top), (1380.0, 500.0, deck_top),
                        (-1380.0, 1220.0, deck_top), (1380.0, 1220.0, deck_top)):
        planter(f, rng, px, py, pz0)
    f.box("ter_kerb_f", "stone_dark", 0.0, 1390.0, deck_top, deck_top + 18.0, 3000.0, 20.0)
    for px in (-600.0, 0.0, 600.0):
        bollard(f, px, 1330.0, deck_top + 3.0)
    posts = []
    for px, py in ((-1450.0, 560.0), (1450.0, 560.0), (-1450.0, 1320.0), (1450.0, 1320.0)):
        f.cyl("ter_post", "black", px, py, deck_top, deck_top + 455.0, 3.5)
        f.cyl("ter_cap", "brass", px, py, deck_top + 451.0, deck_top + 457.0, 5.0)
        wx, wy = f.world(px, py)
        posts.append((wx, wy, pz + deck_top + 455.0))
    bump("terrace posts", 4)
    festoon(b, posts[0][0], posts[0][1], posts[0][2], posts[1][0], posts[1][1], posts[1][2])
    festoon(b, posts[2][0], posts[2][1], posts[2][2], posts[3][0], posts[3][1], posts[3][2])
    festoon(b, posts[0][0], posts[0][1], posts[0][2], posts[2][0], posts[2][1], posts[2][2])
    festoon(b, posts[1][0], posts[1][1], posts[1][2], posts[3][0], posts[3][1], posts[3][2])
    b.light("ter_light", *f.world(0.0, 950.0), pz + deck_top + 320.0, 200.0, 1100.0, (255, 195, 130))
    # entry walk behind the hall, with its lit canopy and path bollards
    f.box("ent_walk", "field", 0.0, -1250.0, -5.0, 3.0, 1200.0, 700.0)
    entry_canopy(f, -100.0, -1250.0, 0.0, 0.0, lounge_name)
    for px in (-700.0, -100.0, 500.0):
        bollard(f, px, -980.0, 0.0)
    # lawn edging and planting round the pad
    for px, py in ((-2000.0, 1250.0), (2000.0, 1250.0), (-2000.0, -1250.0), (2000.0, -1250.0)):
        planter(f, rng, px, py, 0.0)
    wx, wy = f.world(-100.0, -1400.0)
    b.light("lounge_light", wx, wy, pz + 380.0, 200.0, 1100.0, (255, 195, 130))
    bump("terraces")


def pavilion_bar(f, lx, ly, z0):
    """The pavilion's small cognac bar: stone-dark counter with a brass foot rail, snifters
    and a decanter on the top, three stools, and a steel bottle shelf on uprights behind it
    (a bartender lane between counter and shelf). Faces +ly."""
    bf = f.sub(lx, ly, 0.0, z0)
    bf.box("pbar_front", "stone_dark", 0.0, 0.0, -2.0, 108.0, 850.0, 60.0)
    bf.box("pbar_face", "black", 0.0, 30.5, 10.0, 96.0, 810.0, 2.0)
    bf.box("pbar_trim", "brass", 0.0, 30.5, 92.0, 96.0, 810.0, 2.5)
    bf.box("pbar_top", "stone", 0.0, 0.0, 108.0, 114.0, 870.0, 90.0)
    bf.box("pbar_rail", "brass", 0.0, 48.0, 18.0, 24.0, 830.0, 4.0)
    for gx in (-240.0, -80.0, 100.0):
        bf.cyl("pbar_snift_stem", "glass", gx, 12.0, 114.0, 120.0, 1.2)
        bf.ell("pbar_snift_bowl", "glass", gx, 12.0, 126.0, 5.5, 5.5, 7.0)
        bf.ell("pbar_snift_pour", "amber", gx, 12.0, 124.0, 3.8, 3.8, 4.5)
    bf.cyl("pbar_decant_base", "glass", 260.0, -8.0, 114.0, 124.0, 7.5)
    bf.cyl("pbar_decant_liquid", "amber", 260.0, -8.0, 114.0, 122.0, 6.0)
    bf.ell("pbar_decant_shoulder", "glass", 260.0, -8.0, 124.0, 7.5, 7.5, 3.0)
    bf.cyl("pbar_decant_neck", "glass", 260.0, -8.0, 125.0, 139.0, 2.0)
    bf.ell("pbar_decant_stop", "brass", 260.0, -8.0, 142.0, 3.2, 3.2, 3.2)
    for i, sx in enumerate((-260.0, 0.0, 260.0)):
        seat = "grey_cushion" if i == 1 else "dark_metal"
        bf.cyl("pbar_stool", seat, sx, 110.0, 58.0, 64.0, 17.0)
        bf.cyl("pbar_stool_stem", "black", sx, 110.0, -2.0, 58.0, 2.6)
        bf.cyl("pbar_stool_foot", "brass", sx, 110.0, 12.0, 15.0, 14.0)
    for sx in (-400.0, 400.0):
        bf.box("pbar_upright", "steel", sx, -330.0, -2.0, 210.0, 6.0, 6.0)
    bf.box("pbar_shelf", "steel", 0.0, -330.0, 150.0, 153.0, 850.0, 16.0)
    bf.box("pbar_shelf_light", "shelf_glow", 0.0, -323.0, 147.0, 150.0, 830.0, 2.0)
    for i in range(8):
        bx = -350.0 + i * 100.0
        h = 18.0 + (i % 3) * 4.0
        mk = ("bottle", "amber", "glass")[i % 3]
        bf.cyl("pbar_bottle", mk, bx, -330.0, 153.0, 153.0 + h, 4.0)
        bf.cyl("pbar_bottle_neck", mk, bx, -330.0, 153.0 + h, 156.0 + h, 1.5)
    bump("pavilion bars")


def river_pavilion(b, cx, cy, pz, yaw, lounge_name, rng):
    """The river terrace pavilion in the site frame (pad top pz): a stone podium deck under an
    open pergola, the humidor cabinet and a small cognac bar against the back, grey/black chair
    pairs, a fire pit, planters, festoon strings, a glass rail on the river side, stone steps
    at the back and a blade sign on the entry walk. The terrace faces +ly (the river)."""
    f = Frame(b, cx, cy, pz, yaw)
    pod = PODIUM_RIVER
    f.box("podium_body", "stone_dark", 0.0, 0.0, -40.0, pod - 8.0, 2700.0, 1500.0)
    f.box("podium_top", "stone", 0.0, 0.0, pod - 8.0, pod, 2740.0, 1540.0)
    # solid stone steps at the back centre, from the entry walk (top pz+3) up to the podium;
    # the top step butts the podium slab's back edge (ly -770) exactly
    n = 13
    tread = 28.0
    rise = (pod - 3.0) / n
    for i in range(n):
        top = 3.0 + (i + 1) * rise
        ly_c = -770.0 - (n - i) * tread + tread / 2.0
        f.box("podium_step", "stone", 0.0, ly_c, -40.0, top, 340.0, tread)
        f.box("podium_step_nose", "brass", 0.0, ly_c - tread / 2.0 + 3.0, top - 1.0, top + 0.6, 340.0, 4.0)
    bump("podium steps", n)
    f.box("ent_walk", "field", 0.0, -1025.0, -5.0, 3.0, 900.0, 350.0)
    # pergola: six posts, beams round the top, open rafters across
    for px in (-1200.0, 1200.0):
        for py in (-650.0, 0.0, 650.0):
            f.cyl("perg_post", "black", px, py, pod, pod + 340.0, 6.0)
            f.cyl("perg_foot", "dark_metal", px, py, pod, pod + 10.0, 11.0)
    for py in (-650.0, 650.0):
        f.box("perg_beam", "black", 0.0, py, pod + 340.0, pod + 362.0, 2520.0, 16.0)
    for px in (-1200.0, 1200.0):
        f.box("perg_beam_side", "black", px, 0.0, pod + 340.0, pod + 362.0, 16.0, 1320.0)
    for px in (-1200.0, -800.0, -400.0, 0.0, 400.0, 800.0, 1200.0):
        f.box("perg_rafter", "dark_metal", px, 0.0, pod + 362.0, pod + 378.0, 12.0, 1420.0)
    bump("pergolas")
    # humidor cabinet back-left, cognac bar back-right (lane behind its counter to the shelf)
    humidor_wall(f, -620.0, -600.0, pod)
    pavilion_bar(f, 650.0, -350.0, pod)
    # seating and fire furniture on the podium top
    chair_pair(f, -650.0, 150.0, pod, 0.0, rng)
    chair_pair(f, 650.0, 150.0, pod, 0.0, rng)
    side_table_with_lamp(f, 0.0, -60.0, pod)
    fire_pit(f, 0.0, 380.0, pod)
    for px, py in ((-1150.0, 550.0), (1150.0, 550.0), (-1150.0, -550.0), (1150.0, -550.0)):
        planter(f, rng, px, py, pod)
    glass_rail(f, pod, half_w=1350.0, front_ly=700.0, return_len=250.0)
    # festoon strings between the pergola post tops: front beam and both sides
    tops = {}
    for px in (-1200.0, 1200.0):
        for py in (-650.0, 650.0):
            wx, wy = f.world(px, py)
            tops[(px, py)] = (wx, wy, pz + pod + 340.0)
    festoon(b, *tops[(-1200.0, 650.0)], *tops[(1200.0, 650.0)])
    festoon(b, *tops[(-1200.0, -650.0)], *tops[(-1200.0, 650.0)])
    festoon(b, *tops[(1200.0, -650.0)], *tops[(1200.0, 650.0)])
    for px in (-300.0, 300.0):
        bollard(f, px, -680.0, pod)
    # blade sign on the entry walk beside the steps, facing the approach (+lx)
    bf = f.sub(420.0, -1025.0, 0.0, 3.0)
    for sy in (-110.0, 110.0):
        bf.box("blade_post", "black", 0.0, sy, -5.0, 240.0, 10.0, 10.0)
    bf.box("blade_board", "black", 0.0, 0.0, 230.0, 310.0, 10.0, 260.0)
    bf.box("blade_face", "glow_warm", 5.5, 0.0, 238.0, 302.0, 1.0, 246.0)
    bf.text("blade_name", lounge_name, 7.5, 0.0, 270.0, 13.0, (60, 38, 14), yaw=0.0)
    f.light("pav_light", 0.0, 0.0, pod + 300.0, 180.0, 1200.0, (255, 195, 130))
    wx, wy = f.world(0.0, -1000.0)
    b.light("pav_entry_light", wx, wy, pz + 320.0, 160.0, 900.0, (255, 195, 130))
    bump("river pavilions")


def pad(b, cx, cy, gz, yaw, hw, hd):
    """The lounge's ground in a frame at (cx, cy, gz): a grass apron with a paved pad and a
    kerb ring (gap in the back kerb at the entry walk). Returns pz, the pad top."""
    f = Frame(b, cx, cy, gz, yaw)
    gx, gd = hw + APRON, hd + APRON
    f.box("grass_soil", "soil", 0.0, 0.0, -40.0, 6.0, 2 * gx, 2 * gd)
    f.box("grass_top", "grass", 0.0, 0.0, 6.0, 12.0, 2 * gx, 2 * gd)
    f.box("pad_body", "soil", 0.0, 0.0, -40.0, 10.0, 2 * hw, 2 * hd)
    f.box("pad_top", "pave", 0.0, 0.0, 10.0, 16.0, 2 * hw, 2 * hd)
    f.box("kerb_f", "kerb", 0.0, hd - 15.0, -40.0, 41.0, 2 * hw, 30.0)
    gap0, gap1 = -550.0, 350.0     # back kerb gap at the entry walk (walk centred lx -100)
    f.box("kerb_b_l", "kerb", (gap0 - hw) / 2.0, -hd + 15.0, -40.0, 41.0, gap0 + hw, 30.0)
    f.box("kerb_b_r", "kerb", (gap1 + hw) / 2.0, -hd + 15.0, -40.0, 41.0, hw - gap1, 30.0)
    f.box("kerb_e", "kerb", hw - 15.0, 0.0, -40.0, 41.0, 30.0, 2 * hd)
    f.box("kerb_w", "kerb", -hw + 15.0, 0.0, -40.0, 41.0, 30.0, 2 * hd)
    return gz + 16.0


def sample_points(cx, cy, yaw, hw, hd):
    """9 ground-sample points of a footprint: corners, edge midpoints, centre (world coords)."""
    pts = []
    for lx, ly in ((-hw, -hd), (hw, -hd), (-hw, hd), (hw, hd), (0.0, -hd), (0.0, hd),
                   (-hw, 0.0), (hw, 0.0), (0.0, 0.0)):
        pts.append(rel(cx, cy, yaw, lx, ly))
    return pts


def footprint_aabb(cx, cy, yaw, hw, hd):
    """Axis-aligned bounding box (x0, x1, y0, y1) of a rotated footprint."""
    corners = [rel(cx, cy, yaw, lx, ly) for lx in (-hw, hw) for ly in (-hd, hd)]
    xs = [c[0] for c in corners]
    ys = [c[1] for c in corners]
    return min(xs), max(xs), min(ys), max(ys)


def ground_ok(clear, pts, what, reject_below=None):
    """(gz, spread) for the traced ground at pts, or None (logged) if unusable or too varied.
    gz is the highest traced ground (the pad stands on it)."""
    zs = []
    for (qx, qy) in pts:
        z = land(clear, qx, qy)
        if z is None:
            log(f"skip {what}: no land (water or nothing) at ({qx:.0f},{qy:.0f})")
            return None
        if reject_below is not None and z < reject_below:
            log(f"skip {what}: ground at ({qx:.0f},{qy:.0f}) is {z:.0f}, below {reject_below:.0f} (channel or pit)")
            return None
        zs.append(z)
    if max(zs) - min(zs) > FLAT_TOL:
        log(f"skip {what}: ground varies {max(zs) - min(zs):.0f} cm over limit {FLAT_TOL:.0f}")
        return None
    return max(zs), max(zs) - min(zs)


def finish_lounge(batch, clear, local, claim_box, what):
    """Claim a built lounge's footprint and merge its batch. Returns True."""
    clear.claim(*claim_box)
    batch.merge(local)
    log(f"built {what}")
    return True


def try_uptown_block(batch, clear, block, lounge_name, rng):
    """Try the block's centre as a ground-floor lounge site (yaw 0). Returns True if built."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    if (cx - hw < x0 + 500.0 or cx + hw > x1 - 500.0
            or cy - hd < y0 + 500.0 or cy + hd > y1 - 500.0):
        log(f"skip {block} (uptown): pad does not fit the block with plate margin")
        return False
    for (qx, qy) in sample_points(cx, cy, 0.0, hw, hd):
        if in_river_keepout(qx, qy):
            log(f"skip {block} (uptown): inside the River Walk keep-out")
            return False
    g = ground_ok(clear, sample_points(cx, cy, 0.0, hw - 100.0, hd - 100.0),
                  f"{block} (uptown)")
    if g is None:
        return False
    gz, _spread = g
    gx, gd = hw + APRON, hd + APRON
    if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, gz - 40.0, gz + 650.0,
                          what=f"lounge {block} (uptown)"):
        return False
    local = Batch()
    snap = dict(COUNT)
    try:
        pz = pad(local, cx, cy, gz, 0.0, hw, hd)
        build_lounge(local, cx, cy, pz, 0.0, lounge_name, rng)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"lounge FAILED on {block} (uptown), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return False
    return finish_lounge(batch, clear, local,
                         (cx - gx, cx + gx, cy - gd, cy + gd, gz - 40.0, gz + 650.0),
                         f"{lounge_name} on {block} (uptown) at ({cx:.0f}, {cy:.0f}, pad {pz:.0f})")


# rw_streets.PATHS rectangles (x0, x1, y0, y1): the park spine and inlet paths stay clear.
RIVER_PATH_RECTS = [
    (900.0, 1540.0, -17400.0, -12400.0),
    (6800.0, 7435.0, -16400.0, -12400.0),
    (9165.0, 9800.0, -16400.0, -12400.0),
]


def try_river_pavilion(batch, clear, theta, off, lounge_name, rng):
    """Try one River Walk ring candidate for the terrace pavilion. Returns (built, reason)."""
    cx, cy, out_yaw = DP.at(theta, off)
    yaw = out_yaw + 90.0          # lx tangent to the loop, ly pointing in toward the river
    hw, hd = PAV_W / 2.0, PAV_D / 2.0
    ax0, ax1, ay0, ay1 = footprint_aabb(cx, cy, yaw, hw + APRON, hd + APRON)
    sx0, sx1, sy0, sy1 = DP.RW_SITE
    if ax0 < sx0 or ax1 > sx1 or ay0 < sy0 or ay1 > sy1:
        return False, "footprint outside RW_SITE"
    pts = sample_points(cx, cy, yaw, hw + APRON, hd + APRON)
    for (qx, qy) in pts:
        if in_river_keepout(qx, qy):
            return False, f"sample ({qx:.0f},{qy:.0f}) in the River Walk keep-out"
    min_off = min(ring_offset(qx, qy) for (qx, qy) in pts)
    if min_off < RIVER_MIN_OFF:
        return False, f"inner edge at ring offset {min_off:.0f} < {RIVER_MIN_OFF:.0f} (street ring)"
    for (px0, px1, py0, py1) in RIVER_PATH_RECTS:
        if ax0 - 100.0 < px1 and ax1 + 100.0 > px0 and ay0 - 100.0 < py1 and ay1 + 100.0 > py0:
            return False, "footprint meets a River Walk path (park spine or inlet)"
    g = ground_ok(clear, sample_points(cx, cy, yaw, hw - 100.0, hd - 100.0),
                  f"river theta {theta:.0f} off {off:.0f}", reject_below=CP.G - 400.0)
    if g is None:
        return False, "ground unusable"
    gz, _spread = g
    top = gz + 750.0
    if not clear.is_clear(ax0, ax1, ay0, ay1, gz - 40.0, top,
                          what=f"river pavilion theta {theta:.0f} off {off:.0f}"):
        why = clear.blocked_by(ax0, ax1, ay0, ay1, gz - 40.0, top) or "blocked"
        return False, f"blocked by {why}"
    local = Batch()
    snap = dict(COUNT)
    try:
        pz = pad(local, cx, cy, gz, yaw, hw, hd)
        river_pavilion(local, cx, cy, pz, yaw, lounge_name, rng)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"river pavilion FAILED theta {theta:.0f} off {off:.0f}, nothing kept: {e}\n"
            f"{traceback.format_exc()[-1200:]}")
        return False, "build failed"
    finish_lounge(batch, clear, local, (ax0, ax1, ay0, ay1, gz - 40.0, top),
                  f"{lounge_name} river pavilion at theta {theta:.0f} off {off:.0f} "
                  f"({cx:.0f}, {cy:.0f}, pad {pz:.0f}, podium {PODIUM_RIVER:.0f})")
    return True, ""


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run
    if RWK is None:
        log("  note: rw_keepout.py not importable; the ring-offset and RW_SITE guards still apply")
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    # allow_water=True: the east half of the River Walk sit inside city_clear's coarse
    # bay-water rectangles (as jobs 55/58/267 do); land() still rejects real water.
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    batch = Batch()
    lounge_names = Names(CLUB_NAMES, CLUB_STEMS, "pcgrx-lounge")
    built = []

    # 1) the river terrace pavilion, south-east diagonal of the loop tried first (the site
    # corners there are the only ground inside RW_SITE clear of the street ring that fits it)
    rng_river = random.Random(74101)
    thetas = sorted((float(t) for t in range(0, 360, 5)),
                    key=lambda t: abs((t - 315.0 + 180.0) % 360.0 - 180.0))
    river_done = False
    cand_log = 0
    for theta in thetas:
        if river_done:
            break
        for off in RIVER_OFFSETS:
            ok, reason = try_river_pavilion(batch, clear, theta, off, RIVER_NAME, rng_river)
            cand_log += 1
            if ok:
                built.append(f"{RIVER_NAME} (river pavilion, theta {theta:.0f} off {off:.0f})")
                river_done = True
                break
            log(f"  river candidate theta {theta:.0f} off {off:.0f}: {reason}")
    if not river_done:
        SKIPPED.append(f"{RIVER_NAME} (river pavilion: no candidate fitted in {cand_log} tries)")
        log(f"river pavilion: no candidate fitted ({cand_log} tried); a third Uptown lounge takes its place")

    # 2) Uptown lounges on north-district blocks until three lounges stand
    try:
        blocks = OP.district_blocks("north")
    except Exception as e:  # noqa: BLE001
        log(f"skip uptown district: {e}")
        blocks = []
        SKIPPED.append("uptown (no blocks)")
    for block in sorted(blocks, key=OP.seed):
        if len(built) >= MAX_LOUNGES:
            break
        rng = random.Random(OP.seed("pcgrx-" + block))
        name = lounge_names.pop()
        if try_uptown_block(batch, clear, block, name, rng):
            built.append(f"{name} ({block}, uptown)")

    batch.flush()
    log(f"lounges built: {len(built)}/{MAX_LOUNGES} " + (", ".join(built) or "none"))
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
