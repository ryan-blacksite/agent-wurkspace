"""par_supper_clubs: Bougie Chicago-style supper clubs in ring 2 (job 409 of the office swarm).

SWARM.md job row 409, word for word:
"| 409 | `par_supper_clubs` | Bougie Chicago-style supper clubs: low glass pavilions with terraces,
a piano lounge inside, a lit drive-up canopy, set in ring 2 | `pscx_` | `City/Paradise/SupperClubs` |  | open |"

Governing text (SWARM.md, "Island evenings (406-415, Dec 13)" and the utopia rule): Ryan's utopia rule,
in new places only. Additions only, your own prefix and folder, `city_clear.Clearance` before every
piece, stand on `clear.ground(x, y)`, and where that finds nothing usable, skip the spot and log it.
Invented names, no people, no real brands, no browns on furniture. Never build on Ryan's tower or inside
another job's footprint; skip and log instead. 409 reads blocks from `outskirts_plan.py` and stays off
asphalt. Every RULES.md pass holds (bug pass, cleanup pass, photoreal bar, cross-check by another AI family).

What it builds (label prefix pscx_, folder City/Paradise/SupperClubs; existing materials and engine
shapes only, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to three supper clubs, one per ring 2 district (tried in order: oldtown, gardens, techpark,
  wellness, sports, hillside), on the first block whose centre fits a clear 56 x 36 m site (flat
  traced land, clear of buildings, clear of the River Walk keep-out, never in bay water).
- Each club: a stone terrace pad with a lawn edge and kerb ring; a low glass pavilion (cream stone
  end walls, full-height glass fronts with slim black mullions, deep roof slab with a lit name band)
  with a piano lounge inside (a black grand piano on a riser, a bar with a lit back-bar and bottles,
  booths, dining tables with candles, warm pendants); an outdoor terrace with dining tables, parasols,
  a fire pit, planters and string lights; and a lit drive-up canopy with a valet stand, two parked
  cars and a pylon sign carrying the club's invented name. Repeated parts are instanced (one ISM actor
  per part); lights cast no shadows. No people, no real brands.

Run in the live editor (PC session only, after the ring 2 districts it sits between):
    py "Scripts/par_supper_clubs.py"
Log: par_supper_clubs.txt next to this script. Safe to re-run: it destroys every pscx_ actor first.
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

P = "pscx_"
FOLDER = "City/Paradise/SupperClubs"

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
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass", SF + "M_SF_GlassUpper"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "glow_warm": [SG + "M_SGN_GlowWarm", SF + "M_SF_DrumGlow"],
    "glow_white": [SG + "M_SGN_GlowWhite"],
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
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "candle": [LX + "M_Lifex_Candle"],
    "counter_glow": [LX + "M_Lifex_CounterGlow", SG + "M_SGN_GlowWarm"],
}

CLUB_NAMES = ["The Velvet Hour", "Marlowe & Rye", "The Gilded Booth",
              "Candlewick Club", "The Brass Fork", "Velvet & Vine"]
CLUB_STEMS = ["Velvet", "Marlowe", "Gilded", "Candlewick", "Brass", "Sable",
              "Juniper", "Wren", "Ember", "Vellum"]
CLUB_TAILS = ["Supper Club", "Room", "House", "Club", "Table"]

RING2_ORDER = ["oldtown", "gardens", "techpark", "wellness", "sports", "hillside"]
SITE_W, SITE_D = 5600.0, 3600.0
FLAT_TOL = 250.0
WATER_TOL = 5.0
MAX_CLUBS = 3
MAX_LIGHTS = 30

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


NO_SHADOW = ("glow", "bulb", "glass", "wire", "bloom", "flower", "candle", "counter")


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
    """A dark-metal litter bin with a lid, beside the terrace."""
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


def dining_set(f, lx, ly, z0, rng, yaw=0.0, umbrella=True):
    """A round dining table for four: a stone top, four chairs, candles and glasses."""
    tf = f.sub(lx, ly, yaw, z0)
    tf.cyl("din_base", "black", 0.0, 0.0, -2.0, 68.0, 6.0)
    tf.cyl("din_foot", "black", 0.0, 0.0, -2.0, 2.0, 34.0)
    tf.cyl("din_top", "stone_white", 0.0, 0.0, 68.0, 73.0, 62.0)
    tf.cyl("din_rim", "brass", 0.0, 0.0, 66.0, 69.0, 63.0)
    for k in range(4):
        a = k * 90.0 + 45.0
        px, py = rel(0.0, 0.0, a, 105.0, 0.0)
        tf.boxc("din_seat", "dark_metal", px, py, 45.0, 46.0, 46.0, 5.0, yaw=a)
        tf.boxc("din_back", "dark_metal", px + 0.0, py + 0.0, 82.0, 46.0, 5.0, 55.0, yaw=a)
        for sx in (-18.0, 18.0):
            lx2, ly2 = rel(px, py, a, 0.0, sx)
            tf.box("din_leg", "black", lx2, ly2, -2.0, 45.0, 4.0, 4.0)
    for i in range(3):
        a = i * 120.0
        gx, gy = rel(0.0, 0.0, a, 30.0, 0.0)
        tf.cyl("din_glass", "glass", gx, gy, 73.0, 84.0, 3.2)
    tf.cyl("din_candle", "candle", 10.0, -8.0, 73.0, 86.0, 3.0)
    tf.ell("din_flame", "bulb_warm", 10.0, -8.0, 89.0, 2.0, 2.0, 3.0)
    if umbrella:
        tf.cyl("din_umb_pole", "black", 0.0, 0.0, 73.0, 308.0, 2.2)
        for k in range(4):
            a = k * 90.0
            cx, cy = rel(0.0, 0.0, a, 66.0, 0.0)
            tf.boxc("din_umb_panel", rng.choice(("fabric_cream", "fabric_navy", "fabric_sage")),
                    cx, cy, 296.0 + k * 0.12, 140.0, 190.0, 2.0, yaw=a, pitch=-12.0)
        tf.cyl("din_umb_finial", "brass", 0.0, 0.0, 308.0, 320.0, 3.0)
    bump("dining sets")


def booth(f, lx, ly, z0, yaw=0.0):
    """A supper-club booth: a charcoal banquette U round a stone table, with a pendant above."""
    bf = f.sub(lx, ly, yaw, z0)
    W, D = 260.0, 150.0
    bf.box("booth_back", "black", 0.0, -D / 2.0, -2.0, 110.0, W, 24.0)
    bf.box("booth_back_top", "dark_metal", 0.0, -D / 2.0, 110.0, 118.0, W, 28.0)
    for sx in (-1.0, 1.0):
        bf.box("booth_side", "black", sx * (W / 2.0 - 12.0), 20.0, -2.0, 100.0, 24.0, D - 24.0)
    bf.box("booth_seat", "dark_metal", 0.0, -10.0, 40.0, 52.0, W - 48.0, D - 60.0)
    bf.box("booth_table", "stone_white", 0.0, 45.0, 70.0, 75.0, 150.0, 70.0)
    bf.box("booth_ped", "black", 0.0, 45.0, -2.0, 70.0, 10.0, 10.0)
    bf.cyl("booth_candle", "candle", -30.0, 45.0, 75.0, 88.0, 3.0)
    bf.ell("booth_flame", "bulb_warm", -30.0, 45.0, 91.0, 2.0, 2.0, 3.0)
    bf.cyl("booth_glass", "glass", 30.0, 45.0, 75.0, 86.0, 3.2)
    bf.cyl("booth_cord", "black", 0.0, 10.0, 296.0, 424.0, 1.2)
    bf.cyl("booth_shade", "brass", 0.0, 10.0, 272.0, 300.0, 22.0)
    bf.ell("booth_bulb", "bulb_warm", 0.0, 10.0, 268.0, 4.0, 4.0, 6.0)
    bump("booths")


def grand_piano(f, lx, ly, z0, yaw=0.0):
    """A black grand piano on a low riser: body, raised lid, keys, legs, bench. No people."""
    pf = f.sub(lx, ly, yaw, z0)
    pf.box("piano_riser", "dark_metal", 0.0, 0.0, -2.0, 12.0, 420.0, 360.0)
    pf.box("piano_riser_top", "black", 0.0, 0.0, 12.0, 15.0, 412.0, 352.0)
    H = 0.0  # heights below are relative to the riser top (15 cm above the room floor)
    pf.box("piano_body", "black", -20.0, 0.0, H + 62.0, H + 92.0, 220.0, 150.0)
    pf.ell("piano_bout", "black", -120.0, 0.0, H + 77.0, 60.0, 75.0, 15.0)
    # raised lid: a thin slab tilted open over the body, held by a prop stick
    pf.box("piano_lid", "black", -30.0, 0.0, H + 120.0, H + 125.0, 230.0, 150.0, pitch=24.0)
    pf.rod("piano_stick", "brass", -60.0, 40.0, H + 105.0, 46.0, 1.6, pitch=55.0)
    pf.box("piano_keys", "stone_white", 105.0, 0.0, H + 62.0, H + 68.0, 30.0, 120.0)
    for i in range(8):
        pf.box("piano_key_b", "black", 112.0, -52.0 + i * 15.0, H + 68.0, H + 72.0, 14.0, 6.0)
    for sx, sy in ((-90.0, -60.0), (-90.0, 60.0), (80.0, 0.0)):
        pf.cyl("piano_leg", "black", sx, sy, H + 15.0, H + 62.0, 4.5)
    for sx, sy in ((-90.0, -60.0), (-90.0, 60.0), (80.0, 0.0)):
        pf.cyl("piano_cup", "brass", sx, sy, H + 12.0, H + 16.0, 7.0)
    pf.box("piano_bench", "black", 170.0, 0.0, H + 40.0, H + 48.0, 70.0, 34.0)
    for sx in (-26.0, 26.0):
        pf.box("piano_bench_leg", "black", 170.0 + sx, 0.0, H + 15.0, H + 40.0, 4.0, 30.0)
    pf.cyl("piano_lamp", "brass", -10.0, -50.0, H + 92.0, H + 130.0, 1.8)
    pf.ell("piano_lamp_glow", "bulb_warm", -10.0, -50.0, H + 132.0, 4.0, 4.0, 5.0)
    bump("grand pianos")


def club_bar(f, lx, ly, z0, yaw=0.0):
    """The lounge bar: a long counter with a brass foot rail, a lit back-bar with bottles,
    glass shelves, bar stools and two warm pendants."""
    bf = f.sub(lx, ly, yaw, z0)
    W = 700.0
    bf.box("bar_front", "black", 0.0, 0.0, -2.0, 108.0, W, 60.0)
    bf.box("bar_face_panel", "dark_metal", 0.0, 30.5, 10.0, 96.0, W - 40.0, 2.0)
    bf.box("bar_top", "stone_white", 0.0, 0.0, 108.0, 114.0, W + 20.0, 90.0)
    bf.box("bar_rail", "brass", 0.0, 48.0, 18.0, 24.0, W - 20.0, 4.0)
    bf.box("bar_back", "black", 0.0, -260.0, -2.0, 260.0, W, 30.0)
    bf.box("bar_back_glow", "counter_glow", 0.0, -243.0, 30.0, 240.0, 1.5, W - 60.0)
    for sz in (90.0, 160.0):
        bf.box("bar_shelf", "glass", 0.0, -240.0, sz, sz + 3.0, W - 80.0, 16.0)
    rng_b = random.Random(7)
    for i in range(18):
        bx = -W / 2.0 + 60.0 + i * ((W - 120.0) / 17.0)
        bf.cyl("bar_bottle", "bottle", bx, -240.0, 93.0 if i % 2 else 163.0,
               (105.0 if i % 2 else 175.0) + rng_b.choice((0.0, 4.0, 8.0)), 4.5)
    bf.box("bar_mirror", "glass", 0.0, -272.0, 60.0, 220.0, 2.0, W - 100.0)
    for i in range(5):
        sx = -W / 2.0 + 90.0 + i * ((W - 180.0) / 4.0)
        bf.cyl("bar_stool", "dark_metal", sx, 110.0, 58.0, 64.0, 17.0)
        bf.cyl("bar_stool_stem", "black", sx, 110.0, -2.0, 58.0, 2.6)
        bf.cyl("bar_stool_foot", "steel", sx, 110.0, 12.0, 15.0, 14.0)
    for sx in (-180.0, 180.0):
        bf.cyl("bar_cord", "black", sx, 0.0, 296.0, 424.0, 1.2)
        bf.cyl("bar_shade", "brass", sx, 0.0, 272.0, 300.0, 26.0)
        bf.ell("bar_bulb", "bulb_warm", sx, 0.0, 268.0, 4.5, 4.5, 6.5)
    bump("bars")


def fire_pit(f, lx, ly, z0):
    """A round stone fire pit: kerb ring, dark coals, an emissive ember bed and seat ring."""
    f.cyl("fire_base", "stone", lx, ly, z0 - 4.0, z0 + 6.0, 130.0)
    f.cyl("fire_wall", "stone", lx, ly, z0 + 6.0, z0 + 52.0, 120.0)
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


def parked_car(f, lx, ly, z0, yaw, body_mk, rng):
    """A simple parked luxury sedan: lower body, tapered nose, glass cabin, four wheels,
    emissive head and tail lights. Stands on the drive (z0 is the drive top)."""
    cf = f.sub(lx, ly, yaw, z0)
    L, W = 470.0, 190.0
    cf.box("car_body", body_mk, 0.0, 0.0, 42.0, 96.0, L, W)
    cf.box("car_nose", body_mk, L / 2.0 - 30.0, 0.0, 42.0, 78.0, 90.0, W - 20.0)
    cf.box("car_tail", body_mk, -L / 2.0 + 25.0, 0.0, 42.0, 90.0, 70.0, W - 12.0)
    cf.box("car_cabin", "glass", -20.0, 0.0, 96.0, 148.0, 240.0, W - 30.0)
    cf.box("car_roof", body_mk, -20.0, 0.0, 148.0, 156.0, 200.0, W - 44.0)
    cf.box("car_skirt", "black", 0.0, 0.0, 30.0, 44.0, L - 40.0, W + 4.0)
    for sx in (-150.0, 150.0):
        for sy in (-1.0, 1.0):
            cf.rod("car_tyre", "black", sx, sy * (W / 2.0 - 6.0), 36.0, 26.0, 36.0, pitch=90.0)
            cf.rod("car_hub", "steel", sx, sy * (W / 2.0 + 2.0), 36.0, 6.0, 16.0, pitch=90.0)
    for sy in (-1.0, 1.0):
        cf.box("car_head", "glow_white", L / 2.0 + 12.0, sy * 62.0, 56.0, 70.0, 3.0, 30.0)
        cf.box("car_tail_l", "glow_warm", -L / 2.0 - 8.0, sy * 62.0, 58.0, 72.0, 3.0, 26.0)
    cf.box("car_plate", "glow_white", -L / 2.0 - 10.0, 0.0, 50.0, 60.0, 1.5, 34.0)
    bump("parked cars")


def drive_canopy(f, lx, ly, z0, yaw, club_name, rng):
    """The lit drive-up canopy: four slim columns, a deep roof slab with a glowing edge,
    a lit club-name band, a valet stand and two parked cars."""
    cf = f.sub(lx, ly, yaw, z0)
    W, D, H = 1400.0, 700.0, 380.0
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            cf.cyl("can_col", "steel", sx * (W / 2.0 - 60.0), sy * (D / 2.0 - 60.0),
                   -2.0, H, 14.0)
            cf.cyl("can_foot", "dark_metal", sx * (W / 2.0 - 60.0), sy * (D / 2.0 - 60.0),
                   -2.0, 10.0, 24.0)
    cf.box("can_roof", "concrete", 0.0, 0.0, H, H + 40.0, W, D)
    cf.box("can_fascia", "black", 0.0, D / 2.0 - 6.0, H - 54.0, H, W, 12.0)
    cf.box("can_glow", "glow_warm", 0.0, D / 2.0 + 0.5, H - 48.0, H - 6.0, 1.5, W - 120.0)
    cf.text("can_name", club_name, 0.0, D / 2.0 + 3.0, H - 27.0, 18.0, (66, 40, 14), yaw=90.0)
    cf.box("can_edge", "glow_warm", 0.0, -D / 2.0 + 6.0, H + 2.0, H + 6.0, W - 40.0, 4.0)
    for sx in (-320.0, 0.0, 320.0):
        cf.cyl("can_down", "steel", sx, 0.0, H - 54.0, H - 6.0, 3.0)
        cf.ell("can_down_glow", "bulb_warm", sx, 0.0, H - 58.0, 5.0, 5.0, 4.0)
    # valet stand at the canopy's east end
    vf = cf.sub(W / 2.0 - 180.0, -D / 2.0 - 100.0)
    vf.box("valet_base", "black", 0.0, 0.0, -2.0, 110.0, 120.0, 60.0)
    vf.box("valet_top", "stone_white", 0.0, 0.0, 110.0, 116.0, 130.0, 70.0)
    vf.box("valet_sign", "black", 0.0, 0.0, 200.0, 260.0, 8.0, 120.0)
    vf.box("valet_face", "glow_warm", 4.5, 0.0, 208.0, 252.0, 1.0, 108.0)
    vf.text("valet_text", "VALET", 6.5, 0.0, 230.0, 13.0, (60, 38, 14), yaw=0.0)
    for sx in (-1.0, 1.0):
        vf.cyl("valet_post", "steel", sx * 50.0, 0.0, 116.0, 200.0, 2.5)
    # two parked cars under the canopy
    parked_car(cf, -260.0, -40.0, 0.0, 0.0, rng.choice(("black", "steel", "dark_metal")), rng)
    parked_car(cf, 300.0, 60.0, 0.0, 3.0, rng.choice(("black", "steel", "stone_white")), rng)
    bump("drive canopies")


def pylon(f, lx, ly, z0, club_name):
    """A lit pylon sign at the club's street corner: two posts and a glow-faced board."""
    sf = f.sub(lx, ly, 0.0, z0)
    for sy in (-130.0, 130.0):
        sf.box("py_post", "black", 0.0, sy, -2.0, 260.0, 10.0, 10.0)
    sf.box("py_board", "black", 0.0, 0.0, 258.0, 330.0, 10.0, 300.0)
    sf.box("py_face", "glow_warm", 5.5, 0.0, 266.0, 322.0, 1.0, 286.0)
    sf.text("py_name", club_name, 7.5, 0.0, 294.0, 15.0, (60, 38, 14), yaw=0.0)
    bump("pylon signs")


# ------------------------------------------------------------------ one club
def pavilion(b, cx, cy, pz, club_name, rng):
    """The low glass pavilion with its piano lounge inside, on the pad frame."""
    f = Frame(b, cx, cy, pz, 0.0)
    W, D, H = 3000.0, 1400.0, 420.0
    # floor slab and roof slab with an overhang; fascia carries the lit name band
    f.box("pav_floor", "stone", 0.0, 0.0, -6.0, 0.5, W + 120.0, D + 120.0)
    f.box("pav_floor_in", "concrete", 0.0, 0.0, 0.5, 4.5, W, D)
    f.box("pav_roof", "concrete", 0.0, 0.0, H, H + 36.0, W + 160.0, D + 160.0)
    f.box("pav_roof_edge", "black", 0.0, 0.0, H - 26.0, H, W + 164.0, D + 164.0)
    f.box("pav_fascia", "black", 0.0, D / 2.0 + 76.0, H - 78.0, H - 26.0, W - 200.0, 6.0)
    f.box("pav_band", "glow_warm", 0.0, D / 2.0 + 79.5, H - 70.0, H - 34.0, W - 280.0, 1.5)
    f.text("pav_name", club_name, 0.0, D / 2.0 + 82.0, H - 52.0, 20.0, (66, 40, 14), yaw=90.0)
    # cream stone end walls; glass long sides with slim black mullions
    for sx in (-1.0, 1.0):
        f.box("pav_end", "stone_white", sx * (W / 2.0 - 30.0), 0.0, 4.0, H - 26.0, 60.0, D)
        f.box("pav_end_cap", "brass", sx * (W / 2.0 - 30.0), 0.0, H - 40.0, H - 26.0, 64.0, D + 4.0)
    for sy in (-1.0, 1.0):
        f.box("pav_glass", "glass", 0.0, sy * (D / 2.0 - 4.0), 4.0, H - 26.0, W - 120.0, 3.0)
        f.box("pav_sill", "black", 0.0, sy * (D / 2.0 - 4.0), 4.0, 22.0, W - 120.0, 8.0)
        f.box("pav_head", "black", 0.0, sy * (D / 2.0 - 4.0), H - 44.0, H - 26.0, W - 120.0, 8.0)
        # interior glow plane just inside the glass so the room reads warm at night
        f.box("pav_glow", "counter_glow", 0.0, sy * (D / 2.0 - 40.0), 40.0, 300.0, W - 200.0, 1.5)
        n = 12
        for i in range(n + 1):
            mx = -W / 2.0 + 60.0 + i * ((W - 120.0) / n)
            f.box("pav_mull", "black", mx, sy * (D / 2.0 - 4.0), 22.0, H - 44.0, 10.0, 8.0)
    # entry doors centred on the front glass
    f.box("pav_door_l", "glass", -90.0, D / 2.0 - 4.0, 4.0, 300.0, 84.0, 3.0)
    f.box("pav_door_r", "glass", 90.0, D / 2.0 - 4.0, 4.0, 300.0, 84.0, 3.0)
    f.box("pav_door_frame", "brass", 0.0, D / 2.0 - 4.0, 4.0, 306.0, 8.0, 8.0)
    for dx in (-180.0, 180.0):
        f.box("pav_pull", "brass", dx, D / 2.0 + 4.0, 120.0, 220.0, 4.0, 4.0)
    # the piano lounge inside: piano west, bar east, booths on the back wall
    grand_piano(f, -850.0, -100.0, 4.0, yaw=90.0)
    club_bar(f, 750.0, -250.0, 4.0, yaw=0.0)
    booth(f, -250.0, -480.0, 4.0, yaw=0.0)
    booth(f, 150.0, -480.0, 4.0, yaw=0.0)
    dining_set(f, -450.0, 250.0, 4.0, rng, yaw=15.0, umbrella=False)
    dining_set(f, 150.0, 300.0, 4.0, rng, yaw=-12.0, umbrella=False)
    # two real lights: one over the piano, one over the bar (the rest is emissive)
    b.light("pav_light_piano", cx - 850.0, cy - 100.0, pz + 340.0, 220.0, 900.0, (255, 205, 150))
    b.light("pav_light_bar", cx + 750.0, cy - 250.0, pz + 340.0, 220.0, 900.0, (255, 205, 150))
    bump("pavilions")


def terrace(b, cx, cy, pz, club_name, rng):
    """The outdoor terrace north of the pavilion: dining sets, parasols, a fire pit,
    planters, string lights and bollards."""
    f = Frame(b, cx, cy, pz, 0.0)
    # terrace stone sits on the pad top
    f.box("ter_stone", "stone", 0.0, 1400.0, -2.0, 4.0, 3400.0, 900.0)
    f.box("ter_band", "field", 0.0, 1400.0, 4.0, 7.0, 3400.0, 120.0)
    dining_set(f, -1100.0, 1400.0, 7.0, rng, yaw=8.0, umbrella=True)
    dining_set(f, -350.0, 1400.0, 7.0, rng, yaw=-6.0, umbrella=True)
    dining_set(f, 450.0, 1400.0, 7.0, rng, yaw=5.0, umbrella=(rng.random() < 0.5))
    parasol(f, 1100.0, 1400.0, 7.0, mk="fabric_navy")
    fire_pit(f, 1100.0, 1400.0, 7.0)
    for px, py in ((-1650.0, 1050.0), (1650.0, 1050.0), (-1650.0, 1750.0), (1650.0, 1750.0)):
        planter(f, rng, px, py, 4.0)
    waste_bin(f, -1500.0, 1750.0, 4.0)
    for px in (-800.0, 0.0, 800.0):
        bollard(f, px, 1750.0, 4.0)
    posts = []
    for px, py in ((-1700.0, 1000.0), (1700.0, 1000.0), (-1700.0, 1800.0), (1700.0, 1800.0)):
        f.cyl("ter_post", "black", px, py, 5.0, 465.0, 3.5)
        f.cyl("ter_cap", "brass", px, py, 461.0, 467.0, 5.0)
        posts.append((cx + px, cy + py, pz + 465.0))
    bump("terrace posts", 4)
    festoon(b, posts[0][0], posts[0][1], posts[0][2], posts[1][0], posts[1][1], posts[1][2])
    festoon(b, posts[2][0], posts[2][1], posts[2][2], posts[3][0], posts[3][1], posts[3][2])
    b.light("ter_light", cx, cy + 1400.0, pz + 320.0, 200.0, 1100.0, (255, 205, 150))
    bump("terraces")


def build_club(b, cx, cy, pz, club_name, names_rng, rng):
    """The whole club on its pad frame (axis-aligned, centre cx, cy, pad top pz)."""
    f = Frame(b, cx, cy, pz, 0.0)
    pavilion(b, cx, cy - 100.0, pz, club_name, rng)
    terrace(b, cx, cy - 100.0, pz, club_name, rng)
    # drive loop south of the pavilion: asphalt loop, canopy, valet, pylon
    f.box("drv_loop", "dark_metal", 0.0, -1250.0, -4.0, 1.5, 4200.0, 600.0)
    f.box("drv_line", "stone_white", 0.0, -1250.0, 1.5, 2.5, 4200.0, 8.0)
    drive_canopy(f, -600.0, -1250.0, 0.0, 0.0, club_name, rng)
    pylon(f, 1900.0, -1250.0, 0.0, club_name)
    # lawn edging and planting round the pad
    for px, py in ((-2400.0, 1500.0), (2400.0, 1500.0), (-2400.0, -1500.0), (2400.0, -1500.0)):
        planter(f, rng, px, py, 0.0)
    for px in (-1200.0, -400.0, 400.0, 1200.0):
        bollard(f, px, -920.0, 0.0)
    b.light("club_light", cx - 600.0, cy - 1250.0, pz + 420.0, 220.0, 1200.0, (255, 200, 140))


def pad(b, cx, cy, gz, hw, hd):
    """The club's ground: a grass apron with a paved pad and a kerb ring. pz is the
    pad top the club stands on."""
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


def try_block(b, clear, block, district, club_name, names, rng):
    """Try the block's centre as a club site. Returns the club centre or None."""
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
    if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 650.0,
                           what=f"club {block} ({district})"):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        pz = pad(local, cx, cy, gz, hw, hd)
        build_club(local, cx, cy, pz, club_name, names, rng)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"club FAILED on {block} ({district}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 650.0)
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
    club_names = Names(CLUB_NAMES, CLUB_STEMS, "pscx-club")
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
            rng = random.Random(OP.seed("pscx-" + block))
            name = club_names.pop()
            at = try_block(batch, clear, block, district, name, club_names, rng)
            if at is not None:
                built.append((district, block, at[0], at[1]))
                placed_here = True
                break
        if not placed_here:
            SKIPPED.append(f"{district} (nothing fitted)")
            log(f"{district}: no block had room for a club")

    batch.flush()
    log(f"clubs built: {len(built)}/{MAX_CLUBS} " +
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
