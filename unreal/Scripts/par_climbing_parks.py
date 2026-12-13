"""par_climbing_parks: Outdoor climbing and bouldering parks in ring 2 and ring 3 (job 420 of the office swarm).

SWARM.md job row 420, word for word:
"| 420 | `par_climbing_parks` | Outdoor climbing and bouldering parks: sculpted climbing walls, soft-fall ground, a cafe deck, lights | `pclx_` | `City/Paradise/ClimbingParks` |  | open |"

Governing text (SWARM.md, "Audits and more hangouts (416-423, Dec 13)"): more of Ryan's utopia rule
("Dubai + Vegas + Miami + bougie Chicago + Rodeo Drive + Hawaii paradise ... loaded with places to
hang out"), in new places only. Additions only, your own prefix and folder, `city_clear.Clearance`
before every piece, stand on `clear.ground(x, y)` (and where that finds nothing usable, skip the spot
and log it), invented names, no people, no real brands, no browns on furniture. Never build on Ryan's
tower or inside another job's footprint; skip and log instead. 419, 420 and 422 read blocks from
`outskirts_plan.py` and stay off asphalt. 420 goes on open ground in its blocks. Every RULES.md pass
holds (bug pass, cleanup pass, photoreal bar, cross-check by another AI family).

City build-out rules (RULES.md): additions only, every spot checked clear with `Scripts/city_clear.py`,
scripts only, never move/replace/delete another job's actors. Look: modern Dubai-style downtown, whites,
light and mid greys, glass, brushed and dark metal, dark greys and blacks, no browns, real proportions,
invented names only.

What it builds (label prefix pclx_, folder City/Paradise/ClimbingParks; existing materials and engine
shapes only, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to four climbing parks: two in ring 2 (wellness, gardens, sports, techpark, oldtown tried in that
  order) and two in ring 3 (campus, resort, market, music, fashion, lakeside tried in that order), one
  park per district at most, on the first block whose centre fits a clear 52 x 38 m site (5 m+ inside
  the block line, flat traced land, clear of buildings, clear of the River Walk keep-out, never in bay
  water, never on asphalt).
- Each park is at grade (no podium): a grass apron, a kerbed stone plaza slab, and coloured soft-fall
  rubber mats under every wall (each layer a few cm proud of the last, never coplanar).
- A sculpted lead-climbing tower (two tall angled panels meeting at an arete, 9.5-11 m, with an
  overhanging prow, panel seams, steel edges, hundreds of bright bolted holds in route colours, route
  marker discs, top anchors); a bouldering traverse circuit (three low walls in a U, 3.8-4.2 m, with
  volumes and holds); a kids' wall (5 m, big bright jugs); crash-pad fields, a locker and chalk
  station, benches.
- A cafe kiosk with a lit glass serving front, striped awning, stools and a roof sign, plus a deck
  with shared tables, parasols and shade sails; string lights over the terrace and floodlight masts
  over the walls for night sessions (at most two real point lights per park, the rest emissive);
  planters, bins and bollards; and at the south edge a lit pylon sign with the park's invented name.
  Repeated parts are instanced (one ISM actor per part); lights cast no shadows. No people, no real
  brands, no browns.

Run in the live editor (PC session only, after the ring 2 / ring 3 districts it sits between):
    py "Scripts/par_climbing_parks.py"
Log: par_climbing_parks.txt next to this script. Safe to re-run: it destroys every pclx_ actor first.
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

P = "pclx_"
FOLDER = "City/Paradise/ClimbingParks"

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
    "stone_dark": [PLZ + "M_PLZ_StoneDark"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "dark_metal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [PLZ + "M_PLZ_Steel", LX + "M_Lifex_BrushedSteel"],
    "brass": [SF + "M_SF_BrassGold", LX + "M_Lifex_Bronze"],
    "glass": [SF + "M_SF_Glass", SF + "M_SF_GlassUpper"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm", SG + "M_SGN_GlowWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "glow_warm": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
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
}

PARK_NAMES = ["The Crux", "Overhang Yard", "Chalk & Stone", "The Arete",
              "Grip House", "The Prow", "Send Station", "Vertical Green"]
CAFE_NAMES = ["The Chalk Bar", "Grip & Grind", "The Belay Room", "Chalk Culture Coffee",
              "The Crash Pad Cafe", "Send & Sip", "The Topout", "Anchor & Cup",
              "The Jug House", "Beta Brews"]
CAFE_STEMS = ["Alder", "Copper", "Ember", "Juniper", "Marlow", "Nettle", "Saffron",
              "Vellum", "Quince", "Halcyon", "Orchard", "Sable", "Wren", "Cinder"]
CAFE_TAILS = ["Grill", "Cart", "Ladle", "Oven", "Canteen", "Kitchen"]
AWNINGS = ["fabric_navy", "fabric_cream", "fabric_sage", "fabric_red"]
HOLD_COLOURS = ["flower_red", "flower_gold", "flower_white", "bloom",
                "fabric_navy", "fabric_sage", "fabric_cream"]

RING2_ORDER = ["wellness", "gardens", "sports", "techpark", "oldtown"]
RING3_ORDER = ["campus", "resort", "market", "music", "fashion", "lakeside"]
SITE_W, SITE_D = 5200.0, 3800.0   # one park's site, 52 x 38 m
FLAT_TOL = 200.0                  # max ground spread under a park (cm)
WATER_TOL = 5.0
MAX_PARKS = 4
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
        self.counts = {}

    def pop(self):
        while self.pool:
            n = self.pool.pop()
            if n not in self.used:
                self.used.add(n)
                return n
        while True:
            base = f"The {self.rng.choice(self.stems)} {self.rng.choice(CAFE_TAILS)}"
            c = self.counts.get(base, 0) + 1
            self.counts[base] = c
            n = base if c == 1 else f"{base} {c}"
            if n not in self.used:
                self.used.add(n)
                return n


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


NO_SHADOW = ("glow", "bulb", "glass", "wire", "bloom", "flower", "fabric")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. NOTE: box/cyl take centre + full sizes."""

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
    """A market parasol: a black pole, four sloped fabric panels and a brass finial."""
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
    """A dark-metal litter bin with a lid, beside the tables."""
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
        tf.cyl("table_umb_finial", "brass", 0.0, 0.0, H + 235.0, H + 247.0, 3.0)
    bump("shared tables")


def crash_pad(f, lx, ly, z0, yaw=0.0, mk="fabric_navy"):
    """A portable crash pad: a thick fabric pad with a dark base and a strap line."""
    cf = f.sub(lx, ly, yaw, z0)
    cf.box("pad_base", "black", 0.0, 0.0, -1.0, 3.0, 200.0, 120.0)
    cf.box("pad_top", mk, 0.0, 0.0, 3.0, 21.0, 196.0, 116.0)
    cf.box("pad_strap", "black", 0.0, 0.0, 21.0, 24.0, 60.0, 116.0)
    bump("crash pads")


# ------------------------------------------------------------------ climbing walls
def wall_panel(f, lx, ly, z0, yaw, width, height, lean=0.0, thick=70.0, tag="wall", rng=None):
    """One sculpted climbing panel: a concrete slab whose top is offset `lean` cm toward
    local +y (positive leans back like a slab, negative looms over like an overhang),
    panel seams every ~120 cm, steel edge angles, a top coping rail with anchor hangers,
    and a field of bright bolted holds on its front face (local -y). Every tall piece
    shares the same lean roll so faces stay flush. Returns the sub-frame at the base."""
    wf = f.sub(lx, ly, yaw, z0)
    roll = -math.degrees(math.atan2(lean, height)) if height else 0.0
    mid = lean / 2.0
    face = -thick / 2.0
    wf.box(f"{tag}_foot", "concrete", 0.0, 0.0, -46.0, 8.0, width + 60.0, thick + 120.0)
    wf.box(f"{tag}_slab", "concrete", 0.0, mid, 0.0, height, width, thick, roll=roll)
    # panel seams: thin dark recessed strips, every ~120 cm, rolled with the slab
    nseam = max(2, int(width / 120.0))
    for i in range(nseam + 1):
        px = -width / 2.0 + width * i / nseam
        wf.box(f"{tag}_seam", "dark_metal", px, mid + face - 0.6, 8.0, height - 8.0, 3.0, 1.6,
               roll=roll)
    # steel edge angles up both sides and a coping rail along the top
    for sx in (-1.0, 1.0):
        wf.box(f"{tag}_edge", "steel", sx * (width / 2.0 - 2.0), mid, 0.0, height, 5.0,
               thick + 6.0, roll=roll)
    wf.box(f"{tag}_cope", "steel", 0.0, lean, height - 4.0, height + 8.0, width + 12.0,
           thick + 12.0, roll=roll)
    # anchor hangers under the coping, one per route, shifted with the lean at the top
    nroute = max(2, int(width / 300.0))
    for i in range(nroute):
        px = -width / 2.0 + width * (i + 0.5) / nroute
        wf.box(f"{tag}_hanger", "dark_metal", px, lean + face - 2.0, height - 60.0, height - 20.0,
               8.0, 4.0)
        wf.cyl(f"{tag}_ring", "brass", px, lean + face - 4.0, height - 66.0, height - 46.0, 3.0)
    if rng is not None:
        holds_on_face(wf, width, height, thick, tag, rng, lean, roll)
    bump("wall panels")
    return wf


def holds_on_face(wf, width, height, thick, tag, rng, lean, roll):
    """Bolted holds scattered on the panel's front face: ellipsoids half-buried in the
    concrete, in route colours, denser low and sparser high, plus a few big volumes.
    Every hold is shifted with the lean at its height so it always touches the face."""
    face = -thick / 2.0
    # big bolt-on volumes first (flat-backed blocks the small holds butt against)
    for _ in range(max(3, int(width / 300.0))):
        px = rng.uniform(-width / 2.0 + 60.0, width / 2.0 - 60.0)
        pz = rng.uniform(height * 0.25, height * 0.85)
        vw = rng.uniform(36.0, 70.0)
        wf.boxc(f"{tag}_vol", "stone_dark", px, face + lean * pz / height - vw / 4.0, pz, vw,
                vw / 2.0, rng.uniform(30.0, 55.0), roll=roll)
    n = int(width * height / 8000.0)
    for i in range(n):
        px = rng.uniform(-width / 2.0 + 30.0, width / 2.0 - 30.0)
        # sparser near the top: rejection sampling on height
        pz = rng.uniform(40.0, height - 30.0)
        if rng.random() < (pz / height) * 0.55:
            continue
        mk = HOLD_COLOURS[(i + int(width)) % len(HOLD_COLOURS)]
        r = rng.uniform(4.5, 8.5) if pz > height * 0.55 else rng.uniform(6.0, 11.0)
        wf.ell(f"{tag}_hold", mk, px, face + lean * pz / height - r * 0.25, pz, r, r * 0.75,
               r * 0.9)
    # route marker discs on the mat at the wall base, one colour per route
    nroute = max(2, int(width / 300.0))
    for i in range(nroute):
        px = -width / 2.0 + width * (i + 0.5) / nroute
        wf.cyl(f"{tag}_route", HOLD_COLOURS[i % len(HOLD_COLOURS)], px, face - 60.0, 5.0, 9.0,
               12.0)
    bump("holds", n)


def lockers(f, lx, ly, z0, yaw=0.0):
    """A locker and chalk station: dark cubbies with a bench and a chalk tray."""
    lf = f.sub(lx, ly, yaw, z0)
    lf.box("lock_plinth", "concrete", 0.0, 0.0, -2.0, 8.0, 360.0, 90.0)
    for i, px in enumerate((-120.0, 0.0, 120.0)):
        lf.box("lock_body", "dark_metal", px, 0.0, 8.0, 188.0, 110.0, 80.0)
        lf.box("lock_door", "steel", px, -41.0, 14.0, 182.0, 100.0, 2.0)
        lf.box("lock_vent", "black", px, -42.5, 150.0, 170.0, 70.0, 1.5)
        if i == 1:
            lf.box("lock_chalk", "stone_white", px, -60.0, 60.0, 72.0, 60.0, 30.0)
    lf.box("lock_bench", "stone_white", 0.0, -110.0, 43.0, 48.0, 340.0, 36.0)
    for sx in (-1.0, 1.0):
        lf.box("lock_bench_leg", "black", sx * 150.0, -110.0, -2.0, 43.0, 6.0, 30.0)
    bump("locker stations")


def flood_mast(f, lx, ly, z0, yaw=0.0, h=1000.0, lit=True):
    """A floodlight mast: a tapered black column on a concrete footing, a head bar with
    four emissive lamp faces aimed at the walls, and optionally one real light."""
    mf = f.sub(lx, ly, yaw, z0)
    mf.box("mast_foot", "concrete", 0.0, 0.0, -30.0, 10.0, 120.0, 120.0)
    mf.cyl("mast_pole", "black", 0.0, 0.0, 0.0, h, 9.0)
    mf.cyl("mast_collar", "steel", 0.0, 0.0, h - 120.0, h - 100.0, 12.0)
    mf.box("mast_bar", "dark_metal", 0.0, 0.0, h - 30.0, h - 10.0, 220.0, 16.0)
    for px in (-75.0, -25.0, 25.0, 75.0):
        mf.box("mast_head", "black", px, -12.0, h - 70.0, h - 30.0, 40.0, 30.0)
        mf.box("mast_lens", "glow_white", px, -28.5, h - 64.0, h - 36.0, 34.0, 1.5)
    if lit:
        mf.light("mast_light", 0.0, -60.0, h - 50.0, 260.0, 2600.0, (235, 240, 255))
    bump("flood masts")


def shade_sail(f, corners, z, mk):
    """A triangular fabric shade sail between three posts: posts stand on the deck, the
    sail is three thin panels a hair apart in height (no flicker), with cable edges."""
    (x0, y0), (x1, y1), (x2, y2) = corners
    for qx, qy in ((x0, y0), (x1, y1), (x2, y2)):
        f.cyl("sail_post", "black", qx, qy, -2.0, z + 40.0, 5.0)
        f.cyl("sail_collar", "brass", qx, qy, z - 10.0, z + 40.0, 6.5)
    cx, cy = (x0 + x1 + x2) / 3.0, (y0 + y1 + y2) / 3.0
    for k, (ax, ay, bx, by) in enumerate(((x0, y0, x1, y1), (x1, y1, x2, y2), (x2, y2, x0, y0))):
        ln = math.hypot(bx - ax, by - ay)
        ang = math.degrees(math.atan2(by - ay, bx - ax))
        drop = 26.0 + k * 0.15
        f.box("sail_cloth", mk, (ax + bx) / 2.0 * 0.85 + cx * 0.15, (ay + by) / 2.0 * 0.85 + cy * 0.15,
              z - drop, ln * 0.8, 2.0, 2.0, yaw=ang, pitch=8.0)
    bump("shade sails")


# ------------------------------------------------------------------ cafe, bleachers, sign
def cafe(f, lx, ly, z0, name, awning):
    """A climb cafe kiosk: plinth, walled back with a lit glass serving front, counter
    with stools, striped awning, menu board, fascia name and a warm light.
    The serving front faces local -y (the terrace)."""
    kf = f.sub(lx, ly, 0.0, z0)
    kf.box("cafe_slab", "concrete", 0.0, 0.0, -2.0, 12.0, 540.0, 460.0)
    kf.box("cafe_back", "stone_white", 0.0, 190.0, 12.0, 252.0, 520.0, 60.0)
    for sx in (-1.0, 1.0):
        kf.box("cafe_side", "stone_white", sx * 245.0, 0.0, 12.0, 252.0, 30.0, 380.0)
    kf.box("cafe_counter", "concrete", 0.0, -170.0, 12.0, 102.0, 420.0, 50.0)
    kf.box("cafe_counter_top", "steel", 0.0, -170.0, 102.0, 108.0, 440.0, 70.0)
    kf.box("cafe_glass", "glow_warm", 0.0, -186.0, 129.5, 210.5, 400.0, 4.0)
    kf.box("cafe_sill", "black", 0.0, -186.0, 122.0, 130.0, 410.0, 10.0)
    kf.box("cafe_head", "black", 0.0, -186.0, 210.0, 218.0, 410.0, 10.0)
    for sx in (-150.0, -50.0, 50.0, 150.0):
        kf.box("cafe_mull", "black", sx, -186.0, 130.0, 210.0, 6.0, 6.0)
    for sz in (140.0, 180.0):
        kf.box("cafe_shelf", "dark_metal", 0.0, 155.0, sz, sz + 4.0, 300.0, 24.0)
        for i in range(6):
            kf.cyl("cafe_bottle", "bottle", -125.0 + i * 50.0, 155.0, sz + 4.0, sz + 28.0, 4.5)
    kf.box("cafe_roof", "dark_metal", 0.0, 0.0, 252.0, 266.0, 580.0, 500.0)
    kf.box("cafe_fascia", "black", 0.0, -245.0, 216.0, 252.0, 580.0, 10.0)
    kf.box("cafe_fascia_face", "glow_warm", 0.0, -251.0, 222.0, 246.0, 1.0, 560.0)
    kf.text("cafe_name", name, 0.0, -252.0, 234.0, 20.0, (66, 40, 14), yaw=270.0)
    for i in range(5):
        mk = awning if i % 2 == 0 else "fabric_cream"
        kf.boxc("cafe_awning", mk, -184.0 + i * 92.0, -335.0, 232.0, 90.0, 170.0, 2.0, roll=12.0)
    kf.box("cafe_valance", awning, 0.0, -418.0, 208.0, 220.0, 460.0, 2.0)
    for i in range(6):
        kf.ell("cafe_bulb", "bulb_warm", -190.0 + i * 76.0, -410.0, 206.0, 3.0, 3.0, 4.0)
    kf.box("cafe_menu", "black", 263.0, 40.0, 120.0, 210.0, 4.0, 120.0)
    for i in range(4):
        kf.box("cafe_menu_line", "glow_white", 266.0, 40.0, 188.0 - i * 20.0, 191.0 - i * 20.0,
               1.0, 90.0)
    for sx in (-140.0, 0.0, 140.0):
        kf.cyl("cafe_stool_top", "steel", sx, -260.0, 58.0, 63.0, 16.0)
        kf.cyl("cafe_stool_stem", "black", sx, -260.0, -2.0, 58.0, 3.0)
        kf.cyl("cafe_stool_foot", "black", sx, -260.0, -2.0, 1.0, 11.0)
    kf.box("cafe_vent", "steel", -120.0, 80.0, 266.0, 292.0, 44.0, 44.0)
    kf.box("cafe_ac", "steel", 60.0, 60.0, 266.0, 290.0, 70.0, 54.0)
    kf.light("cafe_light", 0.0, -300.0, 240.0, 220.0, 700.0, (255, 200, 140))
    bump("cafes")


def bench_row(f, lx, ly, z0, yaw=0.0, n=3):
    """Low stone benches where belayers and watchers sit, facing the walls."""
    bf = f.sub(lx, ly, yaw, z0)
    for i in range(n):
        px = (i - (n - 1) / 2.0) * 260.0
        bf.box("bnch_seat", "stone_white", px, 0.0, 43.0, 48.0, 220.0, 46.0)
        for sx in (-1.0, 1.0):
            bf.box("bnch_leg", "dark_metal", px + sx * 90.0, 0.0, -2.0, 43.0, 8.0, 40.0)
    bump("benches")


def pylon(f, lx, ly, z0, park_name, yaw=0.0):
    """A lit pylon sign: two posts and a glow-faced board. yaw faces it at the street."""
    sf = f.sub(lx, ly, yaw, z0)
    for sy in (-110.0, 110.0):
        sf.box("py_post", "black", 0.0, sy, -220.0, 209.0, 8.0, 8.0)
    sf.box("py_board", "black", 0.0, 0.0, 208.0, 262.0, 8.0, 250.0)
    sf.box("py_face", "glow_warm", 5.0, 0.0, 214.0, 256.0, 1.0, 238.0)
    sf.text("py_name", park_name, 6.5, 0.0, 235.0, 16.0, (60, 38, 14), yaw=0.0)
    bump("pylon signs")


# ------------------------------------------------------------------ site + park
def site_base(b, cx, cy, gz, hw, hd):
    """Grade-level base: a soil bed, a stone plaza slab with its top 32 cm over the
    ground, a kerb ring and a grass apron. Returns the plaza top pz."""
    pz = gz + 32.0
    gx, gd = hw + 300.0, hd + 300.0
    b.box("grass_soil", "soil", cx, cy, gz - 17.0, 2 * gx, 2 * gd, 46.0)
    b.box("grass_top", "grass", cx, cy, gz + 8.5, 2 * gx, 2 * gd, 6.0)
    b.box("site_slab", "field", cx, cy, gz - 2.0, 2 * hw, 2 * hd, 40.0)
    b.box("site_pave", "pave", cx, cy, pz - 8.0, 2 * hw, 2 * hd, 16.0)
    b.box("kerb_n", "kerb", cx, cy + hd - 15.0, gz + 0.5, 2 * hw, 30.0, 81.0)
    b.box("kerb_s", "kerb", cx, cy - hd + 15.0, gz + 0.5, 2 * hw, 30.0, 81.0)
    b.box("kerb_e", "kerb", cx + hw - 15.0, cy, gz + 0.5, 30.0, 2 * hd, 81.0)
    b.box("kerb_w", "kerb", cx - hw + 15.0, cy, gz + 0.5, 30.0, 2 * hd, 81.0)
    return pz


def fall_zone(b, cx, cy, pz, w, d, border_mk="fabric_navy"):
    """A soft-fall rubber mat: a dark base a few cm proud of the plaza and a coloured
    border band proud of the base. Nothing shares a height with the plaza top."""
    b.box("fall_base", "black", cx, cy, pz + 2.5, w, d, 6.0)
    b.box("fall_edge_n", border_mk, cx, cy + d / 2.0 - 20.0, pz + 7.5, w, 40.0, 3.0)
    b.box("fall_edge_s", border_mk, cx, cy - d / 2.0 + 20.0, pz + 7.5, w, 40.0, 3.0)
    b.box("fall_edge_e", border_mk, cx + w / 2.0 - 20.0, cy, pz + 7.5, 40.0, d - 80.0, 3.0)
    b.box("fall_edge_w", border_mk, cx - w / 2.0 + 20.0, cy, pz + 7.5, 40.0, d - 80.0, 3.0)
    bump("fall zones")


def build_park(b, cx, cy, pz, park_name, cafe_name, awning, rng):
    """Everything on the plaza slab (axis-aligned frame, centre cx, cy, top pz)."""
    f = Frame(b, cx, cy, pz, 0.0)
    # --- lead tower: two tall panels meeting at an arete, faces south and west
    fall_zone(b, cx - 1400.0, cy + 700.0, pz, 2200.0, 1600.0, "fabric_navy")
    wall_panel(f, -1400.0, 1500.0, 0.0, 0.0, 1200.0, 1100.0, lean=180.0, tag="leadA", rng=rng)
    wall_panel(f, -750.0, 1000.0, 0.0, 270.0, 1000.0, 950.0, lean=60.0, tag="leadB", rng=rng)
    # nose pillar joining the arete: a vertical fin both tall panels bite into
    f.box("prow_fin", "stone_dark", -760.0, 1400.0, 620.0, 1040.0, 320.0, 320.0)
    f.box("prow_cap", "steel", -760.0, 1400.0, 1040.0, 1052.0, 344.0, 344.0)
    for i in range(10):
        hx = -890.0 + (i % 5) * 65.0
        hz = 680.0 + (i // 5) * 260.0 + (i % 3) * 30.0
        f.ell("prow_hold", HOLD_COLOURS[i % len(HOLD_COLOURS)], hx, 1237.0, hz, 7.5, 6.0, 8.5)
    lockers(f, -250.0, -500.0, 0.0, yaw=0.0)
    for i in range(3):
        crash_pad(f, -1500.0 + i * 260.0, 1100.0, 6.0, yaw=rng.uniform(-12.0, 12.0),
                  mk=rng.choice(("fabric_navy", "fabric_sage", "fabric_red")))
    bench_row(f, -1400.0, -150.0, 0.0, yaw=0.0, n=3)
    # --- bouldering traverse circuit: three low walls in a U open to the south
    fall_zone(b, cx + 1200.0, cy + 800.0, pz, 2000.0, 1600.0, "fabric_sage")
    wall_panel(f, 1200.0, 1300.0, 0.0, 0.0, 1400.0, 420.0, lean=120.0, tag="boulN", rng=rng)
    wall_panel(f, 500.0, 800.0, 0.0, 90.0, 1000.0, 380.0, lean=-150.0, tag="boulW", rng=rng)
    wall_panel(f, 1900.0, 800.0, 0.0, 270.0, 1000.0, 380.0, lean=-150.0, tag="boulE", rng=rng)
    for i in range(3):
        crash_pad(f, 800.0 + i * 400.0, 950.0, 6.0, yaw=rng.uniform(-10.0, 10.0),
                  mk=rng.choice(("fabric_sage", "fabric_cream", "fabric_navy")))
    bench_row(f, 1200.0, -200.0, 0.0, yaw=180.0, n=2)
    # --- kids' wall: a low bright wall facing south, with big jugs
    fall_zone(b, cx - 1400.0, cy - 1000.0, pz, 1600.0, 1000.0, "fabric_red")
    wall_panel(f, -1400.0, -700.0, 0.0, 0.0, 900.0, 500.0, lean=60.0, tag="kids", rng=rng)
    for i in range(2):
        crash_pad(f, -1700.0 + i * 300.0, -950.0, 6.0, yaw=rng.uniform(-10.0, 10.0),
                  mk=rng.choice(("fabric_red", "fabric_cream")))
    lockers(f, -400.0, -1100.0, 0.0, yaw=180.0)
    # --- cafe kiosk in the south-east, terrace with shared tables facing it
    cafe(f, 1300.0, -1100.0, 0.0, cafe_name, awning)
    long_table(f, 300.0, -1300.0, 0.0, yaw=0.0, umbrella=True)
    long_table(f, -300.0, -1300.0, 0.0, yaw=0.0, umbrella=(rng.random() < 0.5))
    parasol(f, 800.0, -1300.0, 0.0, mk="fabric_sage")
    shade_sail(f, ((200.0, -700.0), (1000.0, -700.0), (600.0, -1400.0)), 330.0, "fabric_cream")
    # string lights over the terrace
    posts = []
    for px, py in ((-700.0, -600.0), (0.0, -600.0), (700.0, -600.0),
                   (-700.0, -1700.0), (0.0, -1700.0), (700.0, -1700.0)):
        f.cyl("fest_post", "black", px, py, -2.0, 460.0, 3.5)
        f.cyl("fest_cap", "brass", px, py, 456.0, 462.0, 5.0)
        f.ell("fest_finial", "brass", px, py, 468.0, 4.0, 4.0, 6.0)
        posts.append((cx + px, cy + py, pz + 460.0))
    bump("festoon posts", 6)
    festoon(b, posts[0][0], posts[0][1], posts[0][2], posts[1][0], posts[1][1], posts[1][2])
    festoon(b, posts[1][0], posts[1][1], posts[1][2], posts[2][0], posts[2][1], posts[2][2])
    festoon(b, posts[3][0], posts[3][1], posts[3][2], posts[4][0], posts[4][1], posts[4][2])
    festoon(b, posts[4][0], posts[4][1], posts[4][2], posts[5][0], posts[5][1], posts[5][2])
    # floodlight masts at the corners, aimed at the walls
    flood_mast(f, -2250.0, 1550.0, 0.0, yaw=135.0, lit=True)
    flood_mast(f, 2250.0, 1550.0, 0.0, yaw=225.0, lit=False)
    flood_mast(f, -2250.0, -1550.0, 0.0, yaw=45.0, lit=False)
    flood_mast(f, 2250.0, -1550.0, 0.0, yaw=315.0, lit=True)
    # planting, bins and bollards on the plaza
    for px, py in ((-2400.0, 0.0), (2400.0, 0.0), (0.0, 1700.0), (-2400.0, 1700.0)):
        planter(f, rng, px, py, 0.0)
    waste_bin(f, -200.0, -1500.0, 0.0)
    waste_bin(f, 1500.0, -700.0, 0.0)
    b.light("park_light", cx - 1100.0, cy + 700.0, pz + 520.0, 260.0, 2400.0, (235, 240, 255))


def try_block(b, clear, block, district, park_name, cafe_name, awning, rng):
    """Try the block's centre as a park site. Returns the park centre or None."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    if (cx - hw < x0 + 500.0 or cx + hw > x1 - 500.0
            or cy - hd < y0 + 500.0 or cy + hd > y1 - 500.0):
        return None
    for qx, qy in ((cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd),
                    (cx + hw, cy + hd), (cx, cy),
                    (cx - 1400.0, cy + 700.0), (cx + 1200.0, cy + 800.0),
                    (cx - 1400.0, cy - 1000.0), (cx + 1300.0, cy - 1100.0)):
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
    gx = hw + 300.0
    y_lo, y_hi = cy - hd - 800.0, cy + hd + 300.0
    if not clear.is_clear(cx - gx, cx + gx, y_lo, y_hi, gz - 300.0, gz + 1600.0,
                           what=f"park {block} ({district})"):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        pz = site_base(local, cx, cy, gz, hw, hd)
        build_park(local, cx, cy, pz, park_name, cafe_name, awning, rng)
        g = Frame(local, 0.0, 0.0, 0.0, 0.0)
        zb = land(clear, cx, cy - hd - 480.0)
        if keepout(cx, cy - hd - 480.0):
            log(f"  pylon on {block} skipped: keep-out")
        elif zb is None:
            log(f"  pylon on {block} skipped: no land")
        else:
            pylon(g.sub(cx, cy - hd - 480.0, 270.0, zb), 0.0, 0.0, 0.0, park_name)
        for px in (-1200.0, -600.0, 0.0, 600.0, 1200.0):
            if keepout(cx + px, cy - hd - 200.0):
                log(f"  grade bollard at ({cx + px:.0f}) skipped: keep-out")
                continue
            zbb = land(clear, cx + px, cy - hd - 200.0)
            if zbb is None:
                log(f"  grade bollard at ({cx + px:.0f}) skipped: no land")
                continue
            bollard(g.sub(cx + px, cy - hd - 200.0, 0.0, zbb), 0.0, 0.0, 0.0)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"park FAILED on {block} ({district}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - gx, cx + gx, y_lo, y_hi, gz - 300.0, gz + 1600.0)
    b.merge(local)
    log(f"built {park_name} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, plaza {pz:.0f})")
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
    cafe_names = Names(CAFE_NAMES, CAFE_STEMS, "pclx-cafe")
    park_names = Names(PARK_NAMES, CAFE_STEMS, "pclx-park")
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
            rng = random.Random(OP.seed("pclx-" + district))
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
                log(f"{district}: no block had room for a park")
        log(f"{ring}: {sum(1 for d, _, _, _ in built if d in order)} parks")

    batch.flush()
    log(f"parks built: {len(built)}/{MAX_PARKS} " +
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
