"""par_flamingo_gardens: Pink flamingo gardens (SWARM.md job 1102 of the office swarm).

SWARM.md job table, row 1102, word for word:
"| 1102 | `par_flamingo_gardens` | Pink flamingo gardens: lagoon gardens with flamingo statues, pink
pavilions and a juice bar | `pfg2x_` | `City/Paradise/FlamingoGardens` |  | open |"

Governing text (SWARM.md, the add-only paradise rules and Ryan's utopia rule): additions only, your
own prefix and folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`,
and where that finds nothing usable, skip the spot and log it. Invented names, no people, no real
brands, no browns on furniture, never build on Ryan's tower or inside another job's footprint. Every
RULES.md pass holds. No final pass.

What it builds (label prefix pfg2x_, folder City/Paradise/FlamingoGardens; existing materials and
engine shapes plus a few flat materials of its own in that folder, nothing hidden, nothing removed
except its own prefix):
- Up to three flamingo gardens on clear blocks: two in the Garden District (ring 2 west,
  `outskirts_plan` district "gardens") and one at the Lagoon Resort (ring 3 south, district
  "resort"), each on the first block whose centre fits a clear flat 56 x 40 m site (traced land,
  clear of buildings, clear of the River Walk keep-out, never in bay water).
- Each garden: a lawn pad with a stone-kerbed, hedged perimeter and a gate; a raised oval lagoon
  basin (two-course stone rim with a cap, dark floor, still water, lily pads, shoreline boulders);
  five pink flamingo statues on stone plinths round the lagoon (legs, body, S-curved neck, head,
  black-tipped beak, folded wings), one of them drinking at the water's edge; three pink pavilions
  (pink columns, white head beam, pink hipped roof, hanging lanterns, stone benches, cafe tables
  with pink chairs); and a juice bar in the largest pavilion (pink counter, brass taps, juice
  dispensers, lit back bar with bottles and glasses, stools, a striped awning, an invented-name lit
  sign). Palms, planters, flower beds, lantern posts, bollards and stepping-stone paths round it.
  Repeated parts are instanced (one ISM actor per part); point lights cast no shadows and are
  capped, the rest of the glow is emissive. No people, no real brands.

Run in the live editor (PC session only, after the ring 2 / ring 3 districts 115 and 198):
    py "Scripts/par_flamingo_gardens.py"
Log: par_flamingo_gardens.txt next to this script. Safe to re-run: it loads every material first (so
a missing asset stops the run before anything is destroyed), then destroys every pfg2x_ actor and
rebuilds the same gardens on the same blocks.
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

P = "pfg2x_"
FOLDER = "City/Paradise/FlamingoGardens"
ASSETS = "/Game/City/Paradise/FlamingoGardens"

LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
BAY = "/Game/Bay/"
PLZ = "/Game/City/Plazas/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

# Existing materials only, first choice first. Every path is one a merged city script already uses.
MATS = {
    "stone": [PLZ + "M_PLZ_Stone", RB + "M_RB_PathGranite"],
    "palestone": [SF + "M_SF_PaleStone", PLZ + "M_PLZ_White"],
    "stonedark": [PLZ + "M_PLZ_StoneDark", PLZ + "M_PLZ_Black"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "water": [PLZ + "M_PLZ_Water", BAY + "M_Bay_Water"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "grass": [PD + "MI_ParkX_Grass"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_Shrub"],
    "flower": [LX + "M_Lifex_FlowerRed", PD + "M_ParkX_Bloom"],
    "flowerw": [LX + "M_Lifex_FlowerWhite"],
    "bark": [PD + "M_ParkX_Bark", PLZ + "M_PLZ_Trunk"],
    "glass": [SF + "M_SF_Glass", RB + "M_RB_Glass"],
    "brass": [SF + "M_SF_BrassGold"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "glowwarm": [SG + "M_SGN_GlowWarm"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "counterglow": [LX + "M_Lifex_CounterGlow", SG + "M_SGN_GlowWarm"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "cushion": [LX + "M_Lifex_UmbCream"],
}

# The garden's own flat materials (created in ASSETS): (rgb, roughness, metallic, emissive glow)
MAT_SPECS = {
    "pink": ((0.98, 0.55, 0.68), 0.65, 0.0, 0.0),
    "pink_deep": ((0.85, 0.28, 0.46), 0.55, 0.0, 0.0),
    "pink_pale": ((1.00, 0.80, 0.86), 0.70, 0.0, 0.0),
    "white": ((0.96, 0.95, 0.93), 0.80, 0.0, 0.0),
    "glow_pink": ((1.00, 0.52, 0.68), 0.45, 0.0, 1.7),
}

GARDEN_NAMES = ["Flamingo Lagoon", "Pink Wing Gardens", "Rosewater Lagoon",
                "The Flamingo Court", "Plume & Petal Gardens", "Laguna Flamenco"]
NAME_STEMS = ["Flamingo", "Pink", "Rosewater", "Plume", "Lagoon", "Petal",
              "Coral", "Sunset", "Magnolia", "Wing"]
NAME_TAILS = ["Gardens", "Lagoon", "Court", "Grove", "Terrace", "Pavilion"]
JUICE_NAMES = ["Flamingo Juice Co.", "Pink Plume Juicery", "Lagoon Squeeze",
               "The Rosy Beak", "Palm & Petal Juice Bar", "Sunset Sipper"]

PLAN = [("gardens", 2), ("resort", 1)]

SITE_W, SITE_D = 5600.0, 4000.0     # one garden's site, 56 x 40 m
FLAT_TOL = 300.0                   # max traced ground spread under a site (cm)
WATER_TOL = 5.0
MAX_LIGHTS = 8
PAV_H = 252.0                     # pavilion column height above its floor

LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0}
M = {}
_capped = [False]

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
MP = unreal.MaterialProperty


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


# ------------------------------------------------------------------ materials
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
    log(f"materials: {len(M)} existing assets loaded")


def flat_material(name, rgb, rough, metal, glow=0.0):
    """A plain material in ASSETS, rebuilt on every run."""
    path = "%s/%s" % (ASSETS, name)
    m = unreal.load_asset(path) if eal.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    else:
        mel.delete_all_material_expressions(m)
    if m is None:
        raise RuntimeError("could not create material " + path)
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    c.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    for row, (value, prop) in enumerate(((rough, MP.MP_ROUGHNESS), (metal, MP.MP_METALLIC))):
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 200 + 100 * row)
        e.set_editor_property("r", float(value))
        mel.connect_material_property(e, "", prop)
    if glow > 0.0:
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 400)
        e.set_editor_property("constant",
                              unreal.LinearColor(rgb[0] * glow, rgb[1] * glow, rgb[2] * glow, 1.0))
        mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def make_materials():
    for key, (rgb, rough, metal, glow) in MAT_SPECS.items():
        M[key] = flat_material("M_PFG_" + key, rgb, rough, metal, glow)
    log("materials: %d created in %s" % (len(MAT_SPECS), ASSETS))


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
            n = "The %s %s" % (self.rng.choice(self.stems), self.rng.choice(NAME_TAILS))
            if n not in self.used:
                self.used.add(n)
                return n
        raise RuntimeError("no free name")


# ------------------------------------------------------------------ instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        raise RuntimeError("mesh did not load for %s: %s" % (label, mesh))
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
    for _m in comp.get_materials():
        if _m is None:
            continue
        base = _m.get_base_material()
        if base is not None and base.get_path_name() not in _flagged:
            _flagged.add(base.get_path_name())
            try:
                mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
            except Exception as e:  # noqa: BLE001
                log("  note: ISM usage not flagged on %s: %s" % (base.get_name(), e))
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glow", "bulb", "glass", "bottle", "counter", "candle", "flower")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A garden builds into its own Batch, merged only
    when the whole garden succeeds."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in M:
            raise KeyError("material key %r is not made" % mk)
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

    def bar(self, label, mk, p0, p1, w, h=None):
        """A straight square-section bar from world point p0 to p1."""
        h = w if h is None else h
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.5 or min(w, h) < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
        self._put(label, CUBE, mk,
                  xform((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0,
                        yaw, pitch, 0.0, ln / 100.0, w / 100.0, h / 100.0))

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
            ism_actor("%s_%s_%s" % (label, mk, mesh.rsplit("/", 1)[-1]), mesh, M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log("instanced %d pieces in %d actors; %d signs; %d lights" %
            (n, len(self.q), len(self.texts), len(self.lights)))
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, words, x, y, z, yaw, size, rgb):
    """A TextRender sign (its own actor). yaw is the way the sign faces."""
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
        log("  text alignment not set for %s: %s" % (label, e))
    a.set_actor_label(P + "%s_%d" % (label, SEQ["text"]))
    SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
        if not _capped[0]:
            _capped[0] = True
            log("  light cap reached (%d): the rest of the lights are emissive only" % MAX_LIGHTS)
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
    a.set_actor_label(P + "%s_%d" % (label, SEQ["light"]))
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

    def bar(self, label, mk, lxa, lya, za, lxb, lyb, zb, w, h=None):
        xa, ya = self.world(lxa, lya)
        xb, yb = self.world(lxb, lyb)
        self.b.bar(label, mk, (xa, ya, self.oz + za), (xb, yb, self.oz + zb), w, h)

    def text(self, label, words, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, words, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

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
def palm(f, rng, lx, ly, z0, s=1.0):
    """A palm: a tall ringed trunk, a crown of drooping fronds (many flattened leaf pieces)
    and coconuts. Foot at (lx, ly, z0)."""
    tf = f.sub(lx, ly, rng.uniform(0.0, 360.0), z0)
    h = 420.0 * s
    tf.cyl("palm_trunk", "bark", 0.0, 0.0, -2.0, h, 15.0 * s)
    for i in range(5):
        tf.cyl("palm_ring", "bark", 0.0, 0.0, 30.0 + i * 78.0 * s, 34.0 + i * 78.0 * s, 18.0 * s)
    tf.ell("palm_crown", "leaf", 0.0, 0.0, h + 8.0, 26.0 * s, 26.0 * s, 20.0 * s)
    for k in range(9):
        a = k * 40.0 + rng.uniform(-8.0, 8.0)
        r = math.radians(a)
        for (dist, dz, sc) in ((75.0, 26.0, 1.0), (155.0, 4.0, 0.85), (222.0, -38.0, 0.7)):
            fx, fy = math.cos(r) * dist * s, math.sin(r) * dist * s
            tf.ell("palm_frond", "leaf", fx, fy, h + dz, 72.0 * s * sc, 17.0 * s * sc,
                   6.0 * s * sc, yaw=a)
    for _ in range(3):
        tf.ell("palm_coco", "stonedark", rng.uniform(-12.0, 12.0), rng.uniform(-12.0, 12.0),
               h - 8.0, 7.0, 7.0, 7.0)
    bump("palms")


def flamingo(f, lx, ly, z0, yaw, drinking=False):
    """A pink flamingo statue on a stone plinth: two legs, an oval body with folded wings and a
    tail, an S-curved neck, a small head, a black-tipped beak. Drinking ones bend to the water."""
    ff = f.sub(lx, ly, yaw, z0)
    ff.ell("fl_plinth", "stone", 0.0, 0.0, 11.0, 42.0, 32.0, 13.0)
    ff.cyl("fl_plinth_top", "palestone", 0.0, 0.0, 23.0, 27.0, 30.0)
    base = 27.0
    if drinking:
        body_z = base + 62.0
        ff.cyl("fl_leg_a", "pink_deep", -12.0, 0.0, base, body_z + 8.0, 3.2)
        ff.cyl("fl_leg_b", "pink_deep", 12.0, 0.0, base, body_z + 4.0, 3.2)
        ff.ell("fl_body", "pink", 0.0, 0.0, body_z + 18.0, 38.0, 24.0, 26.0)
        for sy in (-15.0, 15.0):
            ff.ell("fl_wing", "pink_deep", -4.0, sy, body_z + 22.0, 24.0, 7.0, 17.0)
        ff.ell("fl_tail", "pink_deep", -34.0, 0.0, body_z + 24.0, 14.0, 14.0, 9.0)
        ff.bar("fl_neck", "pink", 18.0, 0.0, body_z + 24.0, 36.0, 0.0, body_z + 40.0, 8.0)
        ff.bar("fl_neck", "pink", 36.0, 0.0, body_z + 40.0, 44.0, 0.0, body_z + 18.0, 8.0)
        ff.bar("fl_neck", "pink", 44.0, 0.0, body_z + 18.0, 52.0, 0.0, base - 4.0, 8.0)
        ff.ell("fl_head", "pink", 53.0, 0.0, base + 2.0, 10.0, 8.0, 9.0)
        ff.bar("fl_beak", "black", 58.0, 0.0, base + 4.0, 66.0, 0.0, base - 6.0, 5.0)
    else:
        body_z = base + 80.0
        ff.cyl("fl_leg_a", "pink_deep", -12.0, 0.0, base, body_z + 12.0, 3.2)
        ff.cyl("fl_leg_b", "pink_deep", 12.0, 0.0, base, body_z + 8.0, 3.2)
        ff.ell("fl_knee_a", "pink_deep", -12.0, 0.0, base + 40.0, 4.5, 4.5, 5.5)
        ff.ell("fl_knee_b", "pink_deep", 12.0, 0.0, base + 36.0, 4.5, 4.5, 5.5)
        ff.ell("fl_body", "pink", 0.0, 0.0, body_z + 20.0, 40.0, 24.0, 27.0)
        for sy in (-15.0, 15.0):
            ff.ell("fl_wing", "pink_deep", -4.0, sy, body_z + 24.0, 26.0, 8.0, 18.0)
        ff.ell("fl_tail", "pink_deep", -36.0, 0.0, body_z + 26.0, 14.0, 14.0, 9.0)
        ff.bar("fl_neck", "pink", 18.0, 0.0, body_z + 26.0, 30.0, 0.0, body_z + 48.0, 8.0)
        ff.bar("fl_neck", "pink", 30.0, 0.0, body_z + 48.0, 26.0, 0.0, body_z + 70.0, 8.0)
        ff.bar("fl_neck", "pink", 26.0, 0.0, body_z + 70.0, 36.0, 0.0, body_z + 90.0, 8.0)
        ff.bar("fl_neck", "pink", 36.0, 0.0, body_z + 90.0, 30.0, 0.0, body_z + 104.0, 8.0)
        ff.ell("fl_head", "pink", 30.0, 0.0, body_z + 112.0, 10.0, 8.0, 9.0)
        ff.ell("fl_eye", "white", 34.0, -6.0, body_z + 114.0, 2.6, 2.6, 2.6)
        ff.bar("fl_beak", "black", 36.0, 0.0, body_z + 110.0, 54.0, 0.0, body_z + 96.0, 6.0)
        ff.ell("fl_beak_tip", "black", 54.0, 0.0, body_z + 96.0, 4.0, 3.0, 3.0)
    bump("flamingo statues")


def lantern_post(f, lx, ly, z0):
    """A pink lantern post: stone base, pink pole, brass collar, glowing globe and cap."""
    f.box("lamp_base", "stonedark", lx, ly, z0 + 0.5, z0 + 6.0, 26.0, 26.0)
    f.cyl("lamp_pole", "pink_deep", lx, ly, z0 + 6.0, z0 + 180.0, 5.0)
    f.cyl("lamp_collar", "brass", lx, ly, z0 + 178.0, z0 + 184.0, 7.0)
    f.ell("lamp_globe", "glow_pink", lx, ly, z0 + 196.0, 13.0, 13.0, 16.0)
    f.cyl("lamp_cap", "pink_deep", lx, ly, z0 + 208.0, z0 + 214.0, 9.0)
    bump("lantern posts")


def bollard(f, lx, ly, z0):
    """A slim pink path bollard with a glowing head under a cap."""
    f.box("boll_base", "stonedark", lx, ly, z0 + 0.5, z0 + 3.0, 18.0, 18.0)
    f.cyl("boll_pole", "pink_deep", lx, ly, z0 + 3.0, z0 + 60.0, 5.0)
    f.cyl("boll_glow", "glow_pink", lx, ly, z0 + 60.0, z0 + 76.0, 5.5)
    f.cyl("boll_cap", "pink_deep", lx, ly, z0 + 76.0, z0 + 82.0, 7.0)
    bump("bollards")


def planter(f, rng, lx, ly, z0):
    """A round stone planter with soil, a clipped shrub and a ring of pink flowers."""
    f.cyl("pl_body", "stone", lx, ly, z0, z0 + 54.0, 38.0)
    f.cyl("pl_lip", "palestone", lx, ly, z0 + 54.0, z0 + 62.0, 42.0)
    f.cyl("pl_soil", "soil", lx, ly, z0 + 62.0, z0 + 64.0, 34.0)
    f.ell("pl_shrub", "shrub", lx, ly, z0 + 92.0, 34.0, 34.0, 28.0)
    for k in range(5):
        x, y = rel(lx, ly, k * 72.0, 26.0, 0.0)
        f.ell("pl_flower", "flower", x, y, z0 + 67.0, 7.0, 7.0, 5.0)
    bump("planters")


def bench(f, lx, ly, z0, yaw):
    """A stone bench with a cream cushion and a pink back, facing local +x of its turn."""
    bf = f.sub(lx, ly, yaw, z0)
    for sy in (-70.0, 70.0):
        bf.box("bench_leg", "stonedark", 0.0, sy, 0.5, 42.0, 34.0, 26.0)
    bf.box("bench_seat", "palestone", 0.0, 0.0, 42.5, 52.0, 62.0, 190.0)
    bf.box("bench_cushion", "cushion", 0.0, 0.0, 52.5, 60.0, 56.0, 180.0)
    for sy in (-80.0, 80.0):
        bf.box("bench_post", "pink", -26.0, sy, 52.0, 118.0, 8.0, 8.0)
    bf.box("bench_back", "pink", -26.0, 0.0, 96.0, 112.0, 6.0, 176.0)
    bf.box("bench_back_top", "pink_pale", -26.0, 0.0, 112.0, 118.0, 10.0, 184.0)
    bump("benches")


def cafe_set(f, rng, lx, ly, z0):
    """A round cafe table with two pink chairs facing it."""
    tf = f.sub(lx, ly, rng.uniform(-20.0, 20.0), z0)
    tf.cyl("cafe_top", "palestone", 0.0, 0.0, 68.0, 74.0, 42.0)
    tf.cyl("cafe_edge", "pink", 0.0, 0.0, 64.0, 68.0, 43.0)
    tf.cyl("cafe_ped", "stonedark", 0.0, 0.0, 2.0, 64.0, 5.0)
    tf.cyl("cafe_foot", "stonedark", 0.0, 0.0, 2.0, 6.0, 22.0)
    for (cx, cy, cyaw) in ((74.0, 0.0, 180.0), (-74.0, 0.0, 0.0)):
        cf = tf.sub(cx, cy, cyaw, 0.0)
        cf.box("chair_seat", "pink", 0.0, 0.0, 42.0, 50.0, 40.0, 40.0)
        cf.box("chair_back", "pink_deep", -18.0, 0.0, 50.0, 100.0, 8.0, 40.0)
        for sx in (-14.0, 14.0):
            cf.box("chair_leg", "stonedark", 0.0, sx, 0.5, 42.0, 36.0, 6.0)
    bump("cafe sets")


# ------------------------------------------------------------------ lagoon
LAG_RX, LAG_RY = 900.0, 560.0
LAG_CY = 180.0


def lagoon(f, rng, pz):
    """A raised oval lagoon basin: a two-course stone rim with a cap, a dark floor, still water
    below the cap, lily pads and lotus, and shoreline boulders. Returns nothing."""
    lf = f.sub(0.0, LAG_CY, 0.0, 0.0)
    n = 24
    ring = [(math.cos(math.radians(k * 360.0 / n)) * LAG_RX,
             math.sin(math.radians(k * 360.0 / n)) * LAG_RY) for k in range(n)]
    for k in range(n):
        x0, y0 = ring[k]
        x1, y1 = ring[(k + 1) % n]
        x, y = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
        seg = math.hypot(x1 - x0, y1 - y0)
        lf.boxc("lag_rim", "stone", x, y, pz + 8.0, seg + 8.0, 64.0, 16.0, yaw=yaw)
    for k in range(n):      # cap course, half a segment round so the joints do not line up
        x0, y0 = ring[k]
        x1, y1 = ring[(k + 1) % n]
        x, y = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
        seg = math.hypot(x1 - x0, y1 - y0)
        lf.boxc("lag_cap", "palestone", x, y, pz + 20.0, seg + 8.0, 74.0, 8.0, yaw=yaw)
    lf.ell("lag_floor", "stonedark", 0.0, 0.0, pz + 2.0, LAG_RX - 40.0, LAG_RY - 40.0, 4.0)
    lf.ell("lag_water", "water", 0.0, 0.0, pz + 5.5, LAG_RX - 52.0, LAG_RY - 52.0, 2.0)
    for _ in range(12):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(0.2, 0.72)
        px = math.cos(math.radians(a)) * (LAG_RX - 100.0) * rr
        py = math.sin(math.radians(a)) * (LAG_RY - 100.0) * rr
        lf.cyl("lily", "leaf", px, py, pz + 6.0, pz + 8.0, rng.uniform(10.0, 20.0))
        if rng.random() < 0.4:
            lf.ell("lotus", "flowerw", px + 4.0, py + 2.0, pz + 11.0, 5.0, 5.0, 4.0)
        elif rng.random() < 0.3:
            lf.ell("lotus_pink", "flower", px - 3.0, py, pz + 11.0, 5.0, 5.0, 4.0)
    for k in range(10):
        a = k * 36.0 + rng.uniform(-10.0, 10.0)
        bx = math.cos(math.radians(a)) * (LAG_RX + 55.0)
        by = math.sin(math.radians(a)) * (LAG_RY + 55.0)
        lf.ell("lag_boulder", "stone", bx, by, pz + 6.0, rng.uniform(18.0, 30.0),
               rng.uniform(16.0, 26.0), rng.uniform(8.0, 14.0), yaw=rng.uniform(0.0, 360.0))
    bump("lagoons")


# ------------------------------------------------------------------ pavilion
def pavilion(f, rng, lx, ly, pz, name, w, d, juice=False):
    """A pink pavilion: stone platform with a pink trim, pink columns, a white head beam, a pink
    hipped roof with a finial, hanging lanterns, benches and a cafe table. The juice bar version
    gets the full bar: counter, taps, juice dispensers, lit back bar, stools and an awning."""
    pf = f.sub(lx, ly, 0.0, pz)
    pf.box("pav_base", "stone", 0.0, 0.0, -30.0, 12.0, w + 60.0, d + 60.0)
    pf.box("pav_trim", "pink", 0.0, 0.0, 12.5, 18.0, w + 76.0, d + 76.0)
    pf.box("pav_floor", "palestone", 0.0, 0.0, 18.5, 22.0, w, d)
    ft = 22.0
    for gx in (-w / 2.0 + 11.0, w / 2.0 - 11.0):
        for gy in (-d / 2.0 + 11.0, d / 2.0 - 11.0):
            pf.box("pav_post", "pink", gx, gy, ft, PAV_H, 22.0, 22.0)
    for gy in (-d / 2.0 + 11.0, d / 2.0 - 11.0):
        pf.box("pav_beam", "white", 0.0, gy, PAV_H + 0.5, PAV_H + 12.0, w, 22.0)
    for gx in (-w / 2.0 + 11.0, w / 2.0 - 11.0):
        pf.box("pav_beam_side", "white", gx, 0.0, PAV_H + 0.5, PAV_H + 12.0, 22.0, d - 44.0)
    pf.box("pav_ceiling", "white", 0.0, 0.0, PAV_H - 6.0, PAV_H - 3.0, w - 80.0, d - 80.0)
    pf.box("pav_roof", "pink", 0.0, 0.0, PAV_H + 12.5, PAV_H + 28.0, w + 140.0, d + 140.0)
    pf.box("pav_roof2", "pink_deep", 0.0, 0.0, PAV_H + 28.5, PAV_H + 40.0, w * 0.62, d * 0.62)
    pf.ell("pav_finial", "brass", 0.0, 0.0, PAV_H + 46.0, 9.0, 9.0, 11.0)
    # hanging lanterns under the roof
    for (gx, gy) in ((-w / 4.0, 0.0), (w / 4.0, 0.0)):
        pf.cyl("pav_lantern_cord", "black", gx, gy, PAV_H - 26.0, PAV_H - 3.0, 0.8)
        pf.ell("pav_lantern", "glow_pink", gx, gy, PAV_H - 38.0, 15.0, 15.0, 18.0)
        pf.cyl("pav_lantern_cap", "brass", gx, gy, PAV_H - 57.0, PAV_H - 54.0, 6.0)
    if juice:
        juice_bar(pf, rng, name, w, d, ft)
    else:
        bench(pf, 0.0, d / 2.0 - 90.0, ft, 0.0)
        bench(pf, 0.0, -d / 2.0 + 90.0, ft, 180.0)
        cafe_set(pf, rng, 0.0, 0.0, ft)
        planter(pf, rng, -w / 2.0 + 70.0, -d / 2.0 + 70.0, ft)
        planter(pf, rng, w / 2.0 - 70.0, -d / 2.0 + 70.0, ft)
    pf.light("pav_light", 0.0, 0.0, PAV_H - 40.0, 120.0, 800.0, (255, 190, 205))
    bump("pavilions")


def juice_bar(pf, rng, name, w, d, ft):
    """The juice bar inside a pavilion: counter with a brass rail, taps, juice dispensers,
    a lit back bar with bottles and glasses, stools, and an invented-name sign."""
    yc = d / 2.0 - 120.0
    pf.box("bar_front", "pink", 0.0, yc, ft, 112.0, w - 160.0, 62.0)
    pf.box("bar_panel", "pink_pale", 0.0, yc + 32.5, 40.0, 96.0, w - 220.0, 2.0)
    pf.box("bar_top", "palestone", 0.0, yc - 4.0, 112.5, 118.0, w - 120.0, 84.0)
    pf.box("bar_rail", "brass", 0.0, yc + 34.0, 26.0, 30.0, w - 200.0, 4.0)
    # back bar against the north wall
    yb = -d / 2.0 + 46.0
    pf.box("bar_back", "white", 0.0, yb, ft, 210.0, w - 220.0, 26.0)
    pf.box("bar_back_glow", "counterglow", 0.0, yb + 14.0, 96.0, 190.0, 1.5, w - 280.0)
    for sz in (100.0, 150.0):
        pf.box("bar_shelf", "glass", 0.0, yb + 20.0, sz, sz + 3.0, w - 300.0, 20.0)
    for i in range(12):
        bx = -w / 2.0 + 150.0 + i * ((w - 300.0) / 11.0)
        pf.cyl("bar_bottle", "bottle", bx, yb + 20.0, 103.0 if i % 2 else 153.0,
               (117.0 if i % 2 else 167.0) + rng.choice((0.0, 4.0, 8.0)), 4.5)
    # juice dispensers on the counter: glass jars over bright juice, brass taps
    for i, mk in enumerate(("pink_pale", "flower", "glowwarm")):
        jx = -160.0 + i * 160.0
        pf.cyl("juice_jar", "glass", jx, yc - 6.0, 118.5, 168.0, 17.0)
        pf.cyl("juice_fill", mk, jx, yc - 6.0, 120.0, 146.0, 14.5)
        pf.cyl("juice_lid", "brass", jx, yc - 6.0, 168.0, 173.0, 15.0)
        pf.cyl("juice_tap", "brass", jx, yc + 14.0, 112.0, 124.0, 2.2)
    # a stack of cups and a menu board
    for i in range(4):
        pf.cyl("juice_cup", "white", -w / 2.0 + 120.0, yc - 10.0, 118.5 + i * 9.0,
               126.5 + i * 9.0, 6.0 - i * 0.6)
    pf.box("juice_menu", "stonedark", w / 2.0 - 150.0, yc - 4.0, 118.5, 196.0, 90.0, 7.0)
    pf.text("juice_menu_text", "JUICE", w / 2.0 - 150.0, yc + 1.5, 176.0, 16.0, (255, 235, 240), yaw=-90.0)
    # stools in front of the counter
    for i in range(3):
        sx = -140.0 + i * 140.0
        pf.cyl("stool_seat", "pink", sx, yc + 95.0, 58.0, 66.0, 17.0)
        pf.cyl("stool_stem", "black", sx, yc + 95.0, 0.5, 58.0, 2.6)
        pf.cyl("stool_foot", "steel", sx, yc + 95.0, 0.5, 10.0, 14.0)
    # the sign over the bar: black board, lit pink face, the invented name
    pf.box("bar_sign", "black", 0.0, yb + 14.0, 214.0, 250.0, w - 240.0, 8.0)
    pf.box("bar_sign_face", "glow_pink", 0.0, yb + 18.5, 218.0, 246.0, 1.0, w - 280.0)
    pf.text("bar_sign_text", name, 0.0, yb + 20.0, 232.0, 20.0, (80, 20, 40), yaw=90.0)
    # striped awning over the counter
    n = 10
    sw = (w - 100.0) / n
    for i in range(n):
        ax = -(w - 100.0) / 2.0 + sw * (i + 0.5)
        pf.box("bar_awning", "pink" if i % 2 == 0 else "white", ax, yc - 30.0, 236.0, 242.0,
               sw - 1.0, 150.0)
    pf.box("bar_awning_fascia", "pink_deep", 0.0, yc + 45.0, 202.0, 236.0, w - 90.0, 8.0)
    bump("juice bars")


# ------------------------------------------------------------------ one garden
def lawn(f, pz, hw, hd):
    """The garden's ground: a soil base and a grass skin, so the garden reads as a lawn pad."""
    f.b.box("lawn_soil", 0.0, 0.0, pz - 40.0, pz + 4.0, 2 * hw, 2 * hd)
    f.b.box("lawn_grass", 0.0, 0.0, pz + 4.0, pz + 10.0, 2 * hw - 10.0, 2 * hd - 10.0)


def hedge_ring(f, rng, pz, hw, hd):
    """A clipped hedge round the site with a gate gap on the south side."""
    hx, hy = hw - 70.0, hd - 70.0
    step = 220.0
    x = -hx
    while x <= hx + 1.0:
        for sy in (-1.0, 1.0):
            if sy < 0 and abs(x) < 320.0:
                continue
            f.ell("hedge", "shrub", x, sy * hy, pz + 50.0, 62.0, 52.0, 52.0)
            if int((x + hx) / step) % 3 == 0:
                f.ell("hedge_flower", "flower", x, sy * (hy - 26.0), pz + 78.0, 16.0, 14.0, 12.0)
        x += step
    y = -hy
    while y <= hy + 1.0:
        for sx in (-1.0, 1.0):
            f.ell("hedge", "shrub", sx * hx, y, pz + 50.0, 52.0, 62.0, 52.0)
            if int((y + hy) / step) % 4 == 0:
                f.ell("hedge_flower", "flowerv", sx * (hx - 26.0), y, pz + 78.0, 14.0, 16.0, 12.0)
        y += step
    bump("hedges")


def gate(f, pz, hw, hd, name):
    """Two pink gate pillars with a beam and the garden's name on a lit sign."""
    gy = -hd + 70.0
    for gx in (-300.0, 300.0):
        f.box("gate_pillar", "pink", gx, gy, pz, pz + 230.0, 60.0, 60.0)
        f.box("gate_cap", "pink_deep", gx, gy, pz + 230.0, pz + 246.0, 78.0, 78.0)
        f.ell("gate_finial", "brass", gx, gy, pz + 256.0, 10.0, 10.0, 12.0)
    f.box("gate_beam", "pink_deep", 0.0, gy, pz + 226.0, pz + 242.0, 660.0, 24.0)
    f.box("gate_sign", "black", 0.0, gy - 14.0, pz + 160.0, pz + 216.0, 420.0, 8.0)
    f.box("gate_sign_face", "glow_pink", 0.0, gy - 18.5, pz + 166.0, pz + 210.0, 1.0, 390.0)
    f.text("gate_name", name, 0.0, gy - 20.0, pz + 188.0, 22.0, (80, 20, 40), yaw=-90.0)
    bump("gates")


def paths(f, pz, hd):
    """Stepping-stone paths: gate to the lagoon's south rim, then a ring round the lagoon."""
    def stone(x, y):
        f.cyl("step", "palestone", x, y, pz + 10.5, pz + 18.0, 38.0)

    y = -hd + 200.0
    while y < LAG_CY - LAG_RY - 90.0:
        stone(0.0, y)
        y += 150.0
    for k in range(20):
        a = math.radians(k * 18.0)
        if abs(a - math.pi * 1.5) < 0.12:
            continue
        stone(math.cos(a) * (LAG_RX + 150.0), LAG_CY + math.sin(a) * (LAG_RY + 150.0))
    bump("stepping stones")


def build_garden(b, cx, cy, pz, garden_name, juice_name, rng):
    """The whole garden on its lawn pad (centre cx, cy, lawn top pz): lagoon, flamingos, gate,
    hedge, pavilions (one is the juice bar), palms, planters, lanterns, benches, paths."""
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    f = Frame(b, cx, cy, pz, 0.0)
    gate(f, 0.0, hw, hd, garden_name)
    hedge_ring(f, rng, 0.0, hw, hd)
    lagoon(f, rng, 0.0)
    paths(f, 0.0, hd)
    # flamingos round the lagoon, one drinking at its south edge
    for i, a in enumerate((25.0, 95.0, 160.0, 230.0, 305.0)):
        fx = math.cos(math.radians(a)) * (LAG_RX + 190.0)
        fy = LAG_CY + math.sin(math.radians(a)) * (LAG_RY + 190.0)
        flamingo(f, fx, fy, 0.0, math.degrees(math.atan2(LAG_CY - fy, 0.0 - fx)))
    flamingo(f, 0.0, LAG_CY - LAG_RY - 120.0, 0.0, 90.0, drinking=True)
    # three pavilions: the juice bar on the west, two garden pavilions east
    pavilion(f, rng, -1500.0, 60.0, 0.0, juice_name, 900.0, 700.0, juice=True)
    pavilion(f, rng, 1480.0, 880.0, 0.0, garden_name, 620.0, 620.0)
    pavilion(f, rng, 1480.0, -760.0, 0.0, garden_name, 620.0, 620.0)
    # benches facing the lagoon
    bench(f, -1420.0, -620.0, 0.0, 0.0)
    bench(f, 1420.0, 60.0, 0.0, 180.0)
    # palms and planters
    for (px, py, s) in ((-2150.0, -1350.0, 1.05), (2150.0, -1280.0, 0.95), (-2160.0, 1450.0, 1.1),
                        (2180.0, 1520.0, 1.0), (520.0, -1520.0, 0.9), (-520.0, 1580.0, 1.0)):
        palm(f, rng, px, py, 0.0, s)
    for (px, py) in ((-720.0, -1180.0), (720.0, -1180.0), (-820.0, 1300.0), (820.0, 1300.0)):
        planter(f, rng, px, py, 0.0)
    # lantern posts and bollards round the lagoon and the gate path
    for k in range(4):
        a = math.radians(45.0 + k * 90.0)
        lantern_post(f, math.cos(a) * (LAG_RX + 330.0), LAG_CY + math.sin(a) * (LAG_RY + 330.0), 0.0)
    for by in (-1600.0, -1200.0, -800.0):
        for bx in (-200.0, 200.0):
            bollard(f, bx, by, 0.0)
    f.light("garden_light", 0.0, LAG_CY, 260.0, 140.0, 1400.0, (255, 190, 205))
    bump("gardens")


def try_block(b, clear, block, district, garden_name, juice_name, rng):
    """Try the block's centre as a garden site. Returns the centre or None."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    gx, gd = hw + 300.0, hd + 300.0
    if (cx - gx < x0 + 500.0 or cx + gx > x1 - 500.0
            or cy - gd < y0 + 500.0 or cy + gd > y1 - 500.0):
        return None
    for qx, qy in ((cx - gx, cy - gd), (cx + gx, cy - gd), (cx - gx, cy + gd),
                   (cx + gx, cy + gd), (cx, cy)):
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
    foot = min(zs) - 100.0
    if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 900.0,
                          what=f"flamingo garden {block} ({district})"):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        lawn(Frame(local, cx, cy, 0.0), gz + 10.0, hw, hd)
        build_garden(local, cx, cy, gz + 10.0, garden_name, juice_name, rng)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"garden FAILED on {block} ({district}), nothing from it kept: {e}\n"
            f"{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 900.0)
    b.merge(local)
    log(f"built {garden_name} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, lawn {gz + 10.0:.0f})")
    return (cx, cy)


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing asset stops the run
    make_materials()
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    garden_names = Names(GARDEN_NAMES, NAME_STEMS, "pfg2x-garden")
    juice_names = Names(JUICE_NAMES, NAME_STEMS, "pfg2x-juice")
    built = []                  # (district, block, cx, cy)
    per_district = {}

    for district, want in PLAN:
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        placed_here = 0
        for block in sorted(blocks, key=OP.seed):
            if placed_here >= want:
                break
            rng = random.Random(OP.seed("pfg2x-" + block))
            at = try_block(batch, clear, block, district,
                           garden_names.pop(), juice_names.pop(), rng)
            if at is not None:
                built.append((district, block, at[0], at[1]))
                placed_here += 1
        per_district[district] = placed_here
        if placed_here:
            log(f"{district}: {placed_here} garden(s) placed ({len(built)} so far)")
        else:
            SKIPPED.append(f"{district} (nothing fitted)")
            log(f"{district}: no block had room for a flamingo garden (see the skip lines above)")

    batch.flush()
    log(f"gardens built: {len(built)} " +
        (", ".join(f"({d} {blk})" for d, blk, _, _ in built) or "none") +
        f"; per district: {per_district}")
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if not built:
        log("ERROR: no flamingo garden fitted on any block (see the skip lines above)")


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
