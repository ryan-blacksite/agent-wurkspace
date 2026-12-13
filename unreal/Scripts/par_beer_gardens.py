"""par_beer_gardens: Beer gardens in Old Town and the hill parks (job 650 of the office swarm).

SWARM.md job row 650, word for word:
"| 650 | `par_beer_gardens` | Beer gardens in Old Town and the hill parks: long timber tables under
chestnut-style trees, a bar hut, festoon lights, a gravel yard, a small band stage | `pbgdx_` |
`City/Paradise/BeerGardens` |  | open |"

Governing text (SWARM.md, "Paradise layer 4 (650-669, Dec 13)" and the utopia rule): Ryan's utopia rule,
in new places only. Additions only, your own prefix and folder, `city_clear.Clearance` before every
piece, stand on `clear.ground(x, y)`, and where that finds nothing usable, skip the spot and log it.
Invented names, no people, no real brands, no browns on furniture. Never build on Ryan's tower or inside
another job's footprint; skip and log instead. Every RULES.md pass holds (bug pass, cleanup pass,
photoreal bar, cross-check by another AI family). No final pass.

What it builds (label prefix pbgdx_, folder City/Paradise/BeerGardens; existing materials and engine
shapes plus the project's own generated tree meshes only, no new assets, nothing hidden, nothing
removed except its own prefix):
- Up to three beer gardens: two on clear blocks in Old Town (ring 2 district `oldtown`, jobs 113's
  cobbled squares and wine-bar rows are the neighbours) and one on a clear block in the hill parks
  (ring 2 district `hillside`, job 117's terraces are the neighbours). Tried in that order; each on
  the first block whose centre fits a clear flat 46 x 32 m site (traced land, clear of buildings,
  clear of the River Walk keep-out, never in bay water).
- Each garden: a pale gravel yard with a stone kerb ring and a grass apron; nine
  chestnut-style trees (tapered bark trunk with root flare, scaffold limbs, crowns of many small
  leaf-card clusters, mulch ring at the foot) shading the tables; three long timber trestle tables
  (pale timber tops and benches on dark steel trestles, stone-look table numbers, mugs and a candle
  on each); a bar hut (white-render counter hut under a dark metal canopy roof, timber bar top with
  brass rail, lit back-bar with bottles on glass shelves, stools, an invented-name sign board); warm
  festoon lights on black posts over the yard; a small band stage (black base with a pale
  timber deck top, black backdrop with the garden's name on a lit band, canopy roof, speaker
  stacks, mic stands, a drum riser); stone planters,
  litter bins and low bollard path lights round the edges. Repeated parts are instanced (one ISM
  actor per part); lights cast no shadows. No people, no real brands. Timber tops use the pale
  timber material (no dark-brown furniture).

Run in the live editor (PC session only, after the ring 2 districts it sits between):
    py "Scripts/par_beer_gardens.py"
Log: par_beer_gardens.txt next to this script. Safe to re-run: it destroys every pbgdx_ actor first.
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

P = "pbgdx_"
FOLDER = "City/Paradise/BeerGardens"

LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
MATS = {
    "gravel": [PLZ + "M_PLZ_Stone", PLZ + "M_PLZ_Concrete"],
    "pave": [PLZ + "M_PLZ_Concrete", PLZ + "M_PLZ_Stone"],
    "kerb": [PLZ + "M_PLZ_Concrete"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "grass": [PD + "MI_ParkX_Grass"],
    "stone": [PLZ + "M_PLZ_Stone"],
    "stone_white": [PLZ + "M_PLZ_White"],
    "render": [PLZ + "M_PLZ_White"],
    "timber": [LX + "M_Lifex_WoodLight"],
    "timber_dark": [LX + "M_Lifex_WoodDark", LX + "M_Lifex_Teak"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "dark_metal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass", SF + "M_SF_GlassUpper"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "glow_warm": [SG + "M_SGN_GlowWarm", SF + "M_SF_DrumGlow"],
    "glow_white": [SG + "M_SGN_GlowWhite"],
    "wire": [LX + "M_Lifex_Wire", LX + "M_Lifex_Black"],
    "bark": [LX + "M_Lifex_Bark"],
    "leaf": [LX + "M_Lifex_LeafA", LX + "M_Lifex_LeafB"],
    "shrub": [PLZ + "M_PLZ_Shrub"],
    "flower": [LX + "M_Lifex_FlowerWhite", LX + "M_Lifex_FlowerGold"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "candle": [LX + "M_Lifex_Candle"],
    "counter_glow": [LX + "M_Lifex_CounterGlow", SG + "M_SGN_GlowWarm"],
    "canvas": [LX + "M_Lifex_UmbCream"],
}
LEAF_MESHES = [LX + "SM_Lifex_LeafA", LX + "SM_Lifex_LeafB"]

GARDEN_NAMES = ["The Chestnut Crown", "Alder & Ash Garden", "The Copper Stein",
                "Crown & Kernel", "The Hop Pole Garden", "Malt & Meadow"]
NAME_STEMS = ["Chestnut", "Alder", "Copper", "Hop", "Malt", "Barley",
              "Acorn", "Willow", "Cinder", "Ember"]
NAME_TAILS = ["Garden", "Yard", "Grove", "Arms", "House", "Hall"]

WANT_DISTRICTS = ["oldtown", "hillside"]
PER_DISTRICT = {"oldtown": 2, "hillside": 1}
SITE_W, SITE_D = 4600.0, 3200.0
FLAT_TOL = 300.0
WATER_TOL = 5.0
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
    for mp in LEAF_MESHES:
        if not eal.does_asset_exist(mp):
            raise RuntimeError(f"missing leaf mesh {mp}")
    log(f"materials: {len(M)} existing assets loaded, none created")


class Names:
    """Invented garden names that never run dry and never repeat (seeded, so a re-run matches)."""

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
            n = f"The {self.rng.choice(self.stems)} {self.rng.choice(NAME_TAILS)}"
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


NO_SHADOW = ("glow", "bulb", "glass", "wire", "candle", "counter", "flower", "canvas")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A garden builds into its own Batch, merged only
    when the whole garden succeeds."""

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

    def put(self, label, mesh, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        """An instance of any mesh (engine shape or a generated part like a leaf cluster)."""
        if min(sx, sy, sz) <= 0.0:
            return
        self._put(label, mesh, mk, xform(x, y, z, yaw, pitch, roll, sx, sy, sz))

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

    def put(self, label, mesh, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.put(label, mesh, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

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
def chestnut_tree(f, rng, lx, ly, z0, s=1.0):
    """A chestnut-style shade tree: root flare, a leaning trunk, three scaffold limbs and
    a crown of many small leaf-card clusters (never one ball). Foot at (lx, ly, z0)."""
    tf = f.sub(lx, ly, 0.0, z0)
    la = rng.uniform(0.0, 360.0)
    # root flare and trunk (about 4.6 m tall at s 1)
    tf.cyl("tree_flare", "bark", 0.0, 0.0, -2.0, 60.0 * s, 58.0 * s)
    tf.cyl("tree_trunk", "bark", 0.0, 0.0, 40.0 * s, 460.0 * s, 30.0 * s)
    # three scaffold limbs leaning out of the trunk head
    tops = []
    for k in range(3):
        a = la + k * 120.0 + rng.uniform(-14.0, 14.0)
        r = math.radians(a)
        bx, by = math.cos(r) * 190.0 * s, math.sin(r) * 190.0 * s
        tf.box("tree_limb", "bark", bx / 2.0, by / 2.0, 400.0 * s, 560.0 * s, 420.0 * s, 22.0 * s,
               yaw=a, pitch=38.0)
        tops.append((bx, by, 580.0 * s, a))
    # crown: clusters along the limbs and a loose crown head above (gaps between them)
    spots = list(tops)
    for (bx, by, bz, _a) in tops:
        for j in range(2):
            spots.append((bx * rng.uniform(0.45, 0.8), by * rng.uniform(0.45, 0.8),
                          bz * rng.uniform(0.72, 0.9) + j * 60.0 * s, rng.uniform(0.0, 360.0)))
    for j in range(4):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(20.0, 210.0) * s
        spots.append((math.cos(math.radians(a)) * rr, math.sin(math.radians(a)) * rr,
                      rng.uniform(560.0, 760.0) * s, a))
    for (sx, sy, sz, _a) in spots:
        mesh = LEAF_MESHES[rng.randrange(len(LEAF_MESHES))]
        sc = rng.uniform(2.0, 3.1) * s
        tf.put("tree_leaf", mesh, rng.choice(("leaf", "leaf")), sx, sy, sz, sc, sc, sc,
               yaw=rng.uniform(0.0, 360.0), pitch=rng.uniform(-18.0, 18.0))
    # mulch ring at the foot (a hair above the yard so it never shares a surface)
    tf.cyl("tree_mulch", "soil", 0.0, 0.0, 0.5, 7.0, 150.0 * s)
    bump("chestnut trees")


def trestle_table(f, rng, lx, ly, z0, yaw=0.0, number=1):
    """A long timber table for eight: a pale timber top on two dark steel trestles,
    timber benches both sides, mugs and a candle on top."""
    tf = f.sub(lx, ly, yaw, z0)
    L, W = 320.0, 95.0
    tf.box("tab_top", "timber", 0.0, 0.0, 72.0, 80.0, L, W)
    # black edge line under the pale top: a shadow gap, never a brown trim
    tf.box("tab_edge", "black", 0.0, 0.0, 68.0, 72.0, L + 4.0, W + 4.0)
    for sx in (-110.0, 110.0):
        tf.box("tab_leg_a", "dark_metal", sx, -30.0, 0.0, 68.0, 8.0, 8.0)
        tf.box("tab_leg_b", "dark_metal", sx, 30.0, 0.0, 68.0, 8.0, 8.0)
        tf.box("tab_foot", "dark_metal", sx, 0.0, 0.0, 8.0, 10.0, 90.0)
        tf.box("tab_cross", "dark_metal", sx, 0.0, 30.0, 38.0, 8.0, 68.0)
    tf.box("tab_stretcher", "dark_metal", 0.0, 0.0, 24.0, 30.0, 220.0, 8.0)
    for sy in (-1.0, 1.0):
        tf.box("bench_seat", "timber", 0.0, sy * 105.0, 44.0, 50.0, L - 20.0, 32.0)
        for sx in (-110.0, 110.0):
            tf.box("bench_leg", "dark_metal", sx, sy * 105.0, 0.0, 44.0, 8.0, 28.0)
    # table number stone, mugs and a candle on the top
    tf.box("tab_number", "stone_white", -L / 2.0 + 30.0, 0.0, 80.0, 108.0, 4.0, 26.0)
    # text just off the stone's +y face (inside the stone it would be hidden)
    tf.text("tab_num", str(number), -L / 2.0 + 30.0, 14.0, 94.0, 9.0, (40, 30, 20), yaw=90.0)
    for i in range(4):
        mx = -90.0 + i * 60.0 + rng.uniform(-8.0, 8.0)
        tf.cyl("tab_mug", "canvas", mx, rng.choice((-22.0, 22.0)), 80.0, 94.0, 5.5)
        tf.cyl("tab_mug_band", "brass", mx, 0.0, 86.0, 90.0, 6.0)
    tf.cyl("tab_candle", "candle", 60.0, 0.0, 80.0, 93.0, 3.0)
    tf.ell("tab_flame", "bulb_warm", 60.0, 0.0, 96.0, 2.0, 2.0, 3.0)
    bump("trestle tables")


def bar_hut(b, cx, cy, pz, garden_name, yaw, rng):
    """The bar hut on the yard's east side: white-render counter hut under a dark metal
    canopy roof, timber bar top with brass rail, lit back-bar with bottles, stools,
    and the garden's name on a board. Faces -x (toward the tables)."""
    f = Frame(b, cx, cy, pz, yaw)
    W, D, H = 900.0, 420.0, 300.0
    # counter hut body (open at the front: counter wall only to 110, glow band above it)
    f.box("hut_back", "render", 0.0, -D / 2.0 + 15.0, 0.0, H, W, 30.0)
    for sx in (-1.0, 1.0):
        f.box("hut_side", "render", sx * (W / 2.0 - 15.0), 0.0, 0.0, H, 30.0, D)
        f.box("hut_side_cap", "dark_metal", sx * (W / 2.0 - 15.0), 0.0, H, H + 10.0, 34.0, D + 4.0)
    f.box("hut_counter", "render", 0.0, D / 2.0 - 30.0, 0.0, 108.0, W - 60.0, 50.0)
    f.box("hut_counter_top", "timber", 0.0, D / 2.0 - 22.0, 108.0, 115.0, W - 20.0, 80.0)
    # brass foot rail on the counter's front face (never floating off it)
    f.box("hut_rail", "brass", 0.0, D / 2.0 - 30.0 + 27.0, 30.0, 36.0, W - 80.0, 4.0)
    # back-bar: dark recess with a lit band, glass shelves and bottles
    f.box("hut_backbar", "black", 0.0, -D / 2.0 + 60.0, 40.0, H - 20.0, W - 160.0, 24.0)
    f.box("hut_backbar_glow", "counter_glow", 0.0, -D / 2.0 + 73.0, 60.0, H - 40.0, 1.5, W - 200.0)
    for sz in (120.0, 190.0):
        f.box("hut_shelf", "glass", 0.0, -D / 2.0 + 84.0, sz, sz + 3.0, W - 200.0, 20.0)
    for i in range(14):
        bx = -W / 2.0 + 120.0 + i * ((W - 240.0) / 13.0)
        f.cyl("hut_bottle", "bottle", bx, -D / 2.0 + 84.0, 123.0 if i % 2 else 193.0,
              (137.0 if i % 2 else 207.0) + rng.choice((0.0, 4.0, 8.0)), 4.5)
    # canopy roof on four steel posts, glowing edge, name board on the front fascia
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.cyl("hut_post", "steel", sx * (W / 2.0 + 90.0), sy * (D / 2.0 + 90.0), 0.0, H + 120.0, 9.0)
    f.box("hut_roof", "dark_metal", 0.0, 0.0, H + 120.0, H + 140.0, W + 260.0, D + 260.0)
    f.box("hut_roof_edge", "black", 0.0, D / 2.0 + 128.0, H + 96.0, H + 120.0, W + 264.0, 8.0)
    f.box("hut_roof_glow", "glow_warm", 0.0, D / 2.0 + 132.5, H + 102.0, H + 114.0, 1.5, W + 120.0)
    f.box("hut_sign", "black", 0.0, D / 2.0 + 128.0, H + 30.0, H + 92.0, W - 160.0, 8.0)
    f.box("hut_sign_face", "glow_warm", 0.0, D / 2.0 + 132.5, H + 38.0, H + 84.0, 1.0, W - 180.0)
    f.text("hut_name", garden_name, 0.0, D / 2.0 + 134.5, H + 61.0, 15.0, (60, 38, 14), yaw=90.0)
    # taps on the counter and stools in front
    for i in range(3):
        tx = -120.0 + i * 120.0
        f.cyl("hut_tap", "brass", tx, D / 2.0 - 40.0, 115.0, 155.0, 2.5)
        f.box("hut_tap_handle", "black", tx, D / 2.0 - 40.0, 150.0, 162.0, 4.0, 10.0)
    for i in range(4):
        sx = -W / 2.0 + 150.0 + i * ((W - 300.0) / 3.0)
        # pale timber stool tops (no brown furniture); dark stems, steel feet
        f.cyl("hut_stool", "timber", sx, D / 2.0 + 110.0, 58.0, 64.0, 17.0)
        f.cyl("hut_stool_stem", "black", sx, D / 2.0 + 110.0, 0.0, 58.0, 2.6)
        f.cyl("hut_stool_foot", "steel", sx, D / 2.0 + 110.0, 12.0, 15.0, 14.0)
    b.light("hut_light", cx, cy, pz + H + 60.0, 220.0, 1100.0, (255, 205, 150))
    bump("bar huts")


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


def festoon_posts(b, cx, cy, pz, hw, hd):
    """Six black posts round the yard with festoon spans over the tables."""
    posts = []
    for (px, py) in ((-hw + 200.0, -hd + 200.0), (0.0, -hd + 150.0), (hw - 200.0, -hd + 200.0),
                     (-hw + 200.0, hd - 200.0), (0.0, hd - 150.0), (hw - 200.0, hd - 200.0)):
        b.cyl("fest_post", "black", cx + px, cy + py, pz, pz + 460.0, 4.5)
        b.cyl("fest_cap", "brass", cx + px, cy + py, pz + 456.0, pz + 464.0, 6.0)
        posts.append((cx + px, cy + py, pz + 458.0))
    bump("festoon posts", 6)
    festoon(b, posts[0][0], posts[0][1], posts[0][2], posts[3][0], posts[3][1], posts[3][2])
    festoon(b, posts[1][0], posts[1][1], posts[1][2], posts[4][0], posts[4][1], posts[4][2])
    festoon(b, posts[2][0], posts[2][1], posts[2][2], posts[5][0], posts[5][1], posts[5][2])
    festoon(b, posts[3][0], posts[3][1], posts[3][2], posts[4][0], posts[4][1], posts[4][2])
    festoon(b, posts[4][0], posts[4][1], posts[4][2], posts[5][0], posts[5][1], posts[5][2])


def band_stage(b, cx, cy, pz, garden_name, yaw, rng):
    """A small band stage at the yard's north end: low timber deck, timber backdrop with
    the garden's name, canopy roof on posts, speaker stacks, mic stands, a drum riser."""
    f = Frame(b, cx, cy, pz, yaw)
    W, D = 1200.0, 600.0
    # black stage base (a stained-timber read without brown) with a pale timber deck top
    f.box("stg_deck", "black", 0.0, 0.0, 0.0, 60.0, W, D)
    f.box("stg_deck_top", "timber", 0.0, 0.0, 60.0, 66.0, W - 20.0, D - 20.0)
    f.box("stg_skirt", "black", 0.0, D / 2.0 - 4.0, 0.0, 60.0, W, 8.0)
    # backdrop wall with a lit name band
    f.box("stg_back", "black", 0.0, -D / 2.0 + 20.0, 66.0, 420.0, W, 24.0)
    f.box("stg_back_trim", "brass", 0.0, -D / 2.0 + 33.0, 400.0, 420.0, W - 40.0, 3.0)
    f.box("stg_band", "glow_warm", 0.0, -D / 2.0 + 33.5, 300.0, 360.0, W - 200.0, 1.5)
    f.text("stg_name", garden_name, 0.0, -D / 2.0 + 36.0, 330.0, 15.0, (60, 38, 14), yaw=90.0)
    # canopy roof on four posts with a glowing front edge
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.cyl("stg_post", "black", sx * (W / 2.0 - 40.0), sy * (D / 2.0 - 40.0), 66.0, 520.0, 7.0)
    f.box("stg_roof", "dark_metal", 0.0, 0.0, 520.0, 544.0, W + 120.0, D + 120.0)
    f.box("stg_roof_glow", "glow_warm", 0.0, D / 2.0 + 58.0, 524.0, 532.0, W - 40.0, 2.0)
    # speaker stacks flanking the deck
    for sx in (-1.0, 1.0):
        f.box("stg_speaker", "black", sx * (W / 2.0 + 130.0), 0.0, 66.0, 330.0, 110.0, 110.0)
        f.box("stg_cone_a", "dark_metal", sx * (W / 2.0 + 130.0), 60.0, 200.0, 280.0, 70.0, 2.0)
        f.box("stg_cone_b", "dark_metal", sx * (W / 2.0 + 130.0), 60.0, 100.0, 170.0, 50.0, 2.0)
    # three mic stands and a drum riser with a kick drum hint (no people)
    for i, mx in enumerate((-300.0, 0.0, 300.0)):
        f.cyl("stg_mic_pole", "steel", mx, 60.0, 66.0, 66.0 + 160.0, 2.2)
        f.rod("stg_mic_boom", "steel", mx, 60.0, 66.0 + 158.0, 60.0, 1.8, yaw=55.0 + i * 10.0, pitch=68.0)
        f.ell("stg_mic", "black", mx + 26.0, 60.0, 66.0 + 172.0, 4.0, 4.0, 6.0)
    f.box("stg_riser", "black", -350.0, -140.0, 66.0, 96.0, 260.0, 200.0)
    # an upright kick drum on the riser (a low drum with a brass rim, no rotation tricks)
    f.cyl("stg_kick", "canvas", -350.0, -140.0, 96.0, 150.0, 42.0)
    f.cyl("stg_kick_rim", "brass", -350.0, -140.0, 148.0, 154.0, 43.5)
    b.light("stg_light", cx, cy, pz + 480.0, 220.0, 1100.0, (255, 205, 150))
    bump("band stages")


def planter(f, rng, lx, ly, z0):
    """A round stone planter with soil, a clipped shrub and a ring of flowers."""
    f.cyl("pl_body", "planter", lx, ly, z0, z0 + 54.0, 38.0)
    f.cyl("pl_lip", "planter", lx, ly, z0 + 54.0, z0 + 62.0, 42.0)
    f.cyl("pl_soil", "soil", lx, ly, z0 + 62.0, z0 + 64.0, 34.0)
    f.ell("pl_shrub", "shrub", lx, ly, z0 + 92.0, 34.0, 34.0, 28.0)
    for k in range(5):
        x, y = rel(lx, ly, k * 72.0, 26.0, 0.0)
        f.ell("pl_flower", "flower", x, y, z0 + 67.0, 7.0, 7.0, 5.0)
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
    """A dark-metal litter bin with a lid, beside the yard."""
    f.cyl("bin_body", "dark_metal", lx, ly, z0, z0 + 84.0, 26.0)
    f.cyl("bin_lid", "black", lx, ly, z0 + 84.0, z0 + 96.0, 30.0)
    f.cyl("bin_rim", "steel", lx, ly, z0 + 80.0, z0 + 86.0, 27.5)
    bump("bins")


# ------------------------------------------------------------------ one garden
def yard(b, cx, cy, gz, hw, hd):
    """The garden's ground: a grass apron, a pale gravel yard, and a stone kerb ring.
    Returns the yard top the garden stands on."""
    x0, x1, y0, y1 = cx - hw, cx + hw, cy - hd, cy + hd
    gx, gd = hw + 300.0, hd + 300.0
    b.box("grass_soil", "soil", cx, cy, gz - 40.0, gz + 4.0, 2 * gx, 2 * gd)
    b.box("grass_top", "grass", cx, cy, gz + 4.0, gz + 10.0, 2 * gx, 2 * gd)
    b.box("yard_body", "soil", cx, cy, gz - 40.0, gz + 10.0, 2 * hw, 2 * hd)
    b.box("yard_gravel", "gravel", cx, cy, gz + 10.0, gz + 16.0, 2 * hw, 2 * hd)
    # kerb ring: north/south tops at one height, east/west 0.6 higher so corners never share a surface
    b.box("kerb_n", "kerb", cx, y1 - 15.0, gz - 40.0, gz + 41.0, 2 * hw, 30.0)
    b.box("kerb_s", "kerb", cx, y0 + 15.0, gz - 40.0, gz + 41.0, 2 * hw, 30.0)
    b.box("kerb_e", "kerb", x1 - 15.0, cy, gz - 40.0, gz + 41.6, 30.0, 2 * hd)
    b.box("kerb_w", "kerb", x0 + 15.0, cy, gz - 40.0, gz + 41.6, 30.0, 2 * hd)
    return gz + 16.0


def build_garden(b, cx, cy, pz, garden_name, rng):
    """The whole garden on its yard frame (axis-aligned, centre cx, cy, yard top pz).
    Stage north, tables in the middle facing it, bar hut east, trees shading the tables."""
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    f = Frame(b, cx, cy, pz, 0.0)
    # band stage at the north end, facing south over the tables
    band_stage(b, cx, cy + hd - 450.0, pz, garden_name, 180.0, rng)
    # three long tables in rows facing the stage, chestnut trees between and around them
    rows = [-950.0, -150.0, 550.0]
    for i, ry in enumerate(rows):
        trestle_table(f, rng, -450.0, ry, 0.0, yaw=0.0, number=i + 1)
    trees = [(-1450.0, -700.0, 1.0), (-1450.0, 100.0, 1.1), (-1450.0, 900.0, 0.95),
             (600.0, -700.0, 1.05), (100.0, 700.0, 1.0), (100.0, -150.0, 1.0),
             (1500.0, 100.0, 1.15), (1500.0, -1150.0, 1.0), (-450.0, -1250.0, 0.9)]
    for (tx, ty, s) in trees:
        chestnut_tree(f, rng, tx, ty, 0.0, s)
    # bar hut on the east side, counter facing west toward the tables
    bar_hut(b, cx + hw - 800.0, cy - 200.0, pz, garden_name, 90.0, rng)
    # festoon posts and spans over the yard
    festoon_posts(b, cx - 200.0, cy, pz, hw - 300.0, hd - 300.0)
    # edging: planters, bins and bollards round the yard
    for (px, py) in ((-hw + 250.0, -hd + 250.0), (hw - 250.0, -hd + 250.0),
                     (-hw + 250.0, hd - 250.0), (hw - 250.0, hd - 250.0)):
        planter(f, rng, px, py, 0.0)
    waste_bin(f, hw - 350.0, -hd + 450.0, 0.0)
    waste_bin(f, -hw + 350.0, hd - 450.0, 0.0)
    for px in (-1200.0, -400.0, 400.0, 1200.0):
        bollard(f, px, -hd + 120.0, 0.0)
    b.light("garden_light", cx - 200.0, cy, pz + 420.0, 200.0, 1300.0, (255, 205, 150))
    bump("gardens")


def try_block(b, clear, block, district, garden_name, rng):
    """Try the block's centre as a garden site. Returns the garden centre or None."""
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
    # the box covers the tallest crowns (about 10.5 m) so nothing lands in them
    if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 1100.0,
                           what=f"garden {block} ({district})"):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        pz = yard(local, cx, cy, gz, hw, hd)
        build_garden(local, cx, cy, pz, garden_name, rng)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"garden FAILED on {block} ({district}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 1100.0)
    b.merge(local)
    log(f"built {garden_name} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, yard {pz:.0f})")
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
    garden_names = Names(GARDEN_NAMES, NAME_STEMS, "pbgdx-garden")
    built = []                  # (district, block, cx, cy)

    for district in WANT_DISTRICTS:
        want = PER_DISTRICT.get(district, 1)
        made = 0
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        for block in sorted(blocks, key=OP.seed):
            if made >= want:
                break
            rng = random.Random(OP.seed("pbgdx-" + block))
            name = garden_names.pop()
            at = try_block(batch, clear, block, district, name, rng)
            if at is not None:
                built.append((district, block, at[0], at[1]))
                made += 1
        if made < want:
            SKIPPED.append(f"{district} ({made}/{want} fitted)")
            log(f"{district}: only {made} of {want} gardens fitted")

    batch.flush()
    log(f"gardens built: {len(built)}/3 " +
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
