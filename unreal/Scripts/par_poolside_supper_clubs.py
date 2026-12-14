"""par_poolside_supper_clubs: Poolside supper clubs (job 1056 of the office swarm).

SWARM.md job row 1056, word for word:
"| 1056 | `par_poolside_supper_clubs` | Poolside supper clubs: dinner terraces around lit pools with a band stage | `ppscx2_` | `City/Paradise/PoolsideSupper` |  | open |"

Governing text (RULES.md and the utopia rule): additions only, your own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where
that finds nothing usable. Invented names, no people, no real brands. Never build on Ryan's
tower or inside another job's footprint; skip and log instead. New materials live in this
job's folder. No save, delete or shell calls.

What it builds (label prefix ppscx2_, folder City/Paradise/PoolsideSupper; own materials and
engine shapes only, nothing hidden, nothing removed except its own prefix):
- Up to two supper clubs on clear ring 2 / ring 3 blocks (tried in order: resort, lakeside,
  wellness, gardens), each on a flat site about 52 x 34 m clear of buildings, water and the
  River Walk keep-out.
- Each club: a stone pad with a grass apron and kerb ring; a central lit pool (translucent
  water over a deep floor, glowing edge strip, coping, steps, underwater glow disks); dinner
  terraces on both long sides (dining tables with chairs, candles, parasols, booths, planters,
  palms, festoon lights); a band stage at the east end (platform, curtain back wall with a
  glow band, drum kit, mic stands, speaker stacks, dance floor, stage lights); a bar pavilion
  at the west end (counter, lit back-bar with bottles, stools, canopy); a lit name sign on
  the stage wall and an entry pylon. Repeated parts are instanced (one ISM actor per part);
  point lights cast no shadows. No people, no real brands.

Run in the live editor (PC session only):
    py "Scripts/par_poolside_supper_clubs.py"
Log: par_poolside_supper_clubs.txt next to this script. Safe to re-run: it destroys every
ppscx2_ actor first. Units are cm, z is up.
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
import city_plan as CP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "ppscx2_"
FOLDER = "City/Paradise/PoolsideSupper"
ASSETS = "/Game/" + FOLDER

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

CLUB_NAMES = ["The Lagoon Supper Club", "Marlowe by the Water", "The Gilded Pool Room",
              "Candlewick Lido", "The Brass Diving Bell", "Velvet & Vine Pool Club"]
CLUB_STEMS = ["Lagoon", "Marlowe", "Gilded", "Candlewick", "Brass", "Sable",
              "Juniper", "Wren", "Ember", "Vellum", "Cove", "Tidewater"]
CLUB_TAILS = ["Supper Club", "Pool Room", "Lido", "Dining Pool", "Club", "Terrace"]

DISTRICT_ORDER = ["resort", "lakeside", "wellness", "gardens"]
SITE_W, SITE_D = 5200.0, 3400.0
FLAT_TOL = 250.0
WATER_TOL = 5.0
MAX_CLUBS = 2
MAX_LIGHTS = 30

LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0, "ism": 0}
M = {}
_capped = [False]
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


# ------------------------------------------------------------------ own materials
def _asset(name, cls, factory):
    path = "%s/%s" % (ASSETS, name)
    m = unreal.load_asset(path)
    if m is None:
        m = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, ASSETS, cls, factory)
    if m is None:
        raise RuntimeError("could not create %s" % path)
    return m


def make_flat(name, rgb, rough, metal=0.0, glow=0.0):
    m = _asset(name, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -500, 0)
    c.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR)
    if glow:
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -500, 200)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * glow, rgb[1] * glow,
                                                             rgb[2] * glow, 1.0))
        mel.connect_material_property(e, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    for val, prop, y in ((rough, unreal.MaterialProperty.MP_ROUGHNESS, 400),
                         (metal, unreal.MaterialProperty.MP_METALLIC, 500)):
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -250, y)
        k.set_editor_property("r", float(val))
        mel.connect_material_property(k, "", prop)
    mel.recompile_material(m)
    return m


def make_water(name, rgb, lo=0.35, hi=0.92, glow=0.55):
    """Translucent pool water: tinted base, Fresnel-weighted opacity, a soft emissive lift
    so the pool glows at night (the bayx house glass recipe plus emissive)."""
    m = _asset(name, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property("two_sided", True)
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -700, 0)
    c.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR)
    e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -700, 150)
    e.set_editor_property("constant", unreal.LinearColor(rgb[0] * glow, rgb[1] * glow,
                                                         rgb[2] * glow, 1.0))
    mel.connect_material_property(e, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    fr = mel.create_material_expression(m, unreal.MaterialExpressionFresnel, -700, 300)
    fr.set_editor_property("exponent", 3.0)
    a = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 450)
    a.set_editor_property("r", float(lo))
    b = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 520)
    b.set_editor_property("r", float(hi))
    lerp = mel.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -450, 400)
    mel.connect_material_expressions(a, "", lerp, "A")
    mel.connect_material_expressions(b, "", lerp, "B")
    mel.connect_material_expressions(fr, "", lerp, "Alpha")
    mel.connect_material_property(lerp, "", unreal.MaterialProperty.MP_OPACITY)
    for val, prop, y in ((0.05, unreal.MaterialProperty.MP_ROUGHNESS, 200),
                         (0.0, unreal.MaterialProperty.MP_METALLIC, 300)):
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -450, y)
        k.set_editor_property("r", float(val))
        mel.connect_material_property(k, "", prop)
    mel.recompile_material(m)
    return m


def make_text_material(name="M_PPSCX2_SignText", mult=14.0):
    """The engine's default text material, duplicated once with an emissive term (vertex
    colour x mult), so sign letters glow in their own colour."""
    path = "%s/%s" % (ASSETS, name)
    m = unreal.load_asset(path)
    if m is None:
        src = unreal.load_asset("/Engine/EngineMaterials/DefaultTextMaterialOpaque")
        m = unreal.AssetToolsHelpers.get_asset_tools().duplicate_asset(name, ASSETS, src)
        vc = mel.create_material_expression(m, unreal.MaterialExpressionVertexColor, -600, 500)
        mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -300, 500)
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -600, 600)
        k.set_editor_property("r", float(mult))
        mel.connect_material_expressions(vc, "", mul, "A")
        mel.connect_material_expressions(k, "", mul, "B")
        mel.connect_material_property(mul, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
        mel.recompile_material(m)
    return m


FLATS = {
    # key: (asset suffix, rgb, roughness, metallic, emissive multiplier)
    "grass": ("Grass", (0.16, 0.32, 0.12), 0.95, 0.0, 0.0),
    "soil": ("Soil", (0.23, 0.17, 0.11), 0.95, 0.0, 0.0),
    "stone": ("Stone", (0.62, 0.60, 0.55), 0.80, 0.0, 0.0),
    "deck": ("Deck", (0.45, 0.31, 0.18), 0.70, 0.0, 0.0),
    "marble": ("Marble", (0.87, 0.85, 0.80), 0.25, 0.0, 0.0),
    "dark_metal": ("DarkMetal", (0.05, 0.05, 0.06), 0.45, 0.80, 0.0),
    "brass": ("Brass", (0.72, 0.52, 0.20), 0.30, 1.00, 0.0),
    "cream": ("Cream", (0.90, 0.85, 0.74), 0.85, 0.0, 0.0),
    "navy": ("Navy", (0.10, 0.14, 0.28), 0.85, 0.0, 0.0),
    "curtain": ("Curtain", (0.38, 0.07, 0.09), 0.90, 0.0, 0.0),
    "leaf": ("Leaf", (0.13, 0.35, 0.12), 0.90, 0.0, 0.0),
    "pool_floor": ("PoolFloor", (0.02, 0.16, 0.28), 0.60, 0.0, 0.0),
    "bulb_warm": ("BulbWarm", (1.00, 0.80, 0.55), 0.40, 0.0, 6.0),
    "pool_glow": ("PoolGlow", (0.30, 0.85, 0.95), 0.40, 0.0, 5.0),
    "glow_amber": ("GlowAmber", (1.00, 0.62, 0.25), 0.40, 0.0, 4.0),
    "candle": ("Candle", (0.95, 0.88, 0.75), 0.60, 0.0, 2.0),
}


def load_materials():
    """Create this job's own materials in its folder (before anything is destroyed: a
    failure here stops the run with the level untouched)."""
    for key, (suffix, rgb, rough, metal, glow) in FLATS.items():
        M[key] = make_flat("M_PPSCX2_" + suffix, rgb, rough, metal, glow)
    M["pool_water"] = make_water("M_PPSCX2_PoolWater", (0.10, 0.45, 0.60))
    M["text"] = make_text_material()
    log("materials: made %d flat/emissive + pool water + sign text in %s" % (len(FLATS), ASSETS))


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
            n = "The %s %s" % (self.rng.choice(self.stems), self.rng.choice(CLUB_TAILS))
            if n not in self.used:
                self.used.add(n)
                return n
        raise RuntimeError("no free name")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mats, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an ISM component). The label is set
    first, so a failure below still leaves a ppscx2_ actor that the next run cleans."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        log("mesh %s did not load: %s skipped" % (mesh, label))
        return None
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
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
    for i, mat in enumerate(mats):
        if mat is None:
            continue
        try:
            comp.set_material(i, mat)
        except Exception as e:  # noqa: BLE001
            log("  note: %s: material slot %d not set (%s)" % (label, i, e))
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for mat in mats:
        base = mat.get_base_material() if mat is not None and hasattr(mat, "get_base_material") else None
        if base is not None and base.get_path_name() not in _flagged:
            _flagged.add(base.get_path_name())
            try:
                mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
            except Exception as e:  # noqa: BLE001
                log("  note: ISM usage not flagged on %s (%s)" % (base.get_name(), e))
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("bulb", "glow", "candle", "water")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A club builds into its own Batch, merged only
    when the whole club succeeds."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mks, t):
        for mk in mks:
            if mk not in M:
                raise KeyError("material key %r is not made" % mk)
        self.q.setdefault((label, mesh, tuple(mks)), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, [mk], xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def slab(self, label, mk, x, y, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        """A world-space piece from z0 to z1."""
        self.box(label, mk, x, y, (z0 + z1) / 2.0, sx, sy, z1 - z0, yaw, pitch, roll)

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, [mk], xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, [mk], xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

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
        for (label, mesh, mks), ts in sorted(self.q.items()):
            shadow = not any(w in mks[0] for w in NO_SHADOW)
            tag = "%03d" % SEQ["ism"]
            SEQ["ism"] += 1
            ism_actor("%s_%s_%s_%s" % (label, mks[0], mesh.rsplit("/", 1)[-1], tag),
                      mesh, [M[mk] for mk in mks], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log("instanced %d pieces in %d actors; %d signs; %d lights" % (n, len(self.q),
                                                                       len(self.texts), len(self.lights)))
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
        log("  text alignment not set for %s: %s" % (label, e))
    try:
        c.set_editor_property("text_material", M.get("text"))
    except Exception as e:  # noqa: BLE001
        log("  text material not set for %s: %s" % (label, e))
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + "%s_%d" % (label, SEQ["text"]))
    SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no light casts shadows it needs)."""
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
    the frame) unless *c (a centre height)."""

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
def parasol(f, lx, ly, z0, h=240.0, mk="cream"):
    """A dining parasol: a dark pole, a shallow fabric dome with a rim and valance,
    a brass hub and finial."""
    f.cyl("par_pole", "dark_metal", lx, ly, z0, z0 + h, 2.5)
    zt = z0 + h
    f.ell("par_canopy", mk, lx, ly, zt - 18.0, 100.0, 100.0, 18.0)
    f.cyl("par_rim", mk, lx, ly, zt - 24.0, zt - 20.0, 100.0)
    f.cyl("par_valance", mk, lx, ly, zt - 40.0, zt - 24.0, 96.0)
    f.cyl("par_hub", "brass", lx, ly, zt - 4.0, zt + 3.0, 4.0)
    f.cyl("par_finial", "brass", lx, ly, zt + 3.0, zt + 12.0, 2.5)
    bump("parasols")


def planter(f, rng, lx, ly, z0):
    """A round stone planter with soil, a clipped shrub and a ring of blooms."""
    f.cyl("pl_plinth", "stone", lx, ly, z0 - 2.0, z0 + 8.0, 44.0)
    f.cyl("pl_body", "stone", lx, ly, z0 + 8.0, z0 + 62.0, 38.0)
    f.cyl("pl_lip", "marble", lx, ly, z0 + 62.0, z0 + 70.0, 42.0)
    f.cyl("pl_soil", "soil", lx, ly, z0 + 70.0, z0 + 72.0, 34.0)
    f.ell("pl_shrub", "leaf", lx, ly, z0 + 100.0, 34.0, 34.0, 28.0)
    for k in range(6):
        x, y = rel(lx, ly, k * 60.0, 26.0, 0.0)
        f.ell("pl_bloom", rng.choice(("bulb_warm", "glow_amber", "candle")), x, y,
              z0 + 79.0, 4.5, 4.5, 4.0)
    bump("planters")


def palm(f, lx, ly, z0, height=520.0):
    """A stylised palm: a tapered trunk and seven fronds (engine shapes only)."""
    f.cyl("palm_trunk", "deck", lx, ly, z0, z0 + height * 0.62, 12.0)
    f.cyl("palm_crown", "deck", lx, ly, z0 + height * 0.60, z0 + height * 0.68, 16.0)
    for k in range(7):
        a = k * 51.4
        fx, fy = rel(lx, ly, a, height * 0.16, 0.0)
        f.boxc("palm_frond", "leaf", fx, fy, z0 + height * 0.66, height * 0.34, 26.0, 3.0,
               yaw=a, pitch=-18.0)
    bump("palms")


def bollard(f, lx, ly, z0):
    """A slim path bollard with a brass band and a warm glowing head under a cap."""
    f.box("boll_base", "dark_metal", lx, ly, z0 - 1.0, z0 + 2.0, 18.0, 18.0)
    f.cyl("boll_pole", "dark_metal", lx, ly, z0, z0 + 66.0, 5.5)
    f.cyl("boll_band", "brass", lx, ly, z0 + 62.0, z0 + 68.0, 6.5)
    f.cyl("boll_glass", "bulb_warm", lx, ly, z0 + 67.5, z0 + 84.0, 5.0)
    f.cyl("boll_cap", "dark_metal", lx, ly, z0 + 83.5, z0 + 90.0, 7.0)
    bump("bollards")


def dining_set(f, lx, ly, z0, rng, yaw=0.0, umbrella=True):
    """A round dining table for four: a marble top on a brass collar and a dark pedestal,
    four chairs facing the table, glasses and a candle."""
    tf = f.sub(lx, ly, yaw, z0)
    tf.cyl("din_foot", "dark_metal", 0.0, 0.0, -2.0, 3.0, 31.0)
    tf.cyl("din_stem", "dark_metal", 0.0, 0.0, 3.0, 64.0, 6.5)
    tf.cyl("din_collar", "brass", 0.0, 0.0, 58.0, 66.0, 9.0)
    tf.cyl("din_apron", "dark_metal", 0.0, 0.0, 66.0, 70.0, 40.0)
    tf.cyl("din_top", "marble", 0.0, 0.0, 70.0, 75.0, 62.0)
    tf.cyl("din_edge", "brass", 0.0, 0.0, 68.0, 70.5, 63.0)
    for k in range(4):
        a = k * 90.0 + 45.0
        px, py = rel(0.0, 0.0, a, 112.0, 0.0)
        tf.boxc("din_seat", "navy", px, py, 45.0, 46.0, 46.0, 5.0, yaw=a)
        bx, by = rel(px, py, a, 20.0, 0.0)
        tf.boxc("din_back", "navy", bx, by, 82.0, 5.0, 46.0, 55.0, yaw=a)
        for sx in (-18.0, 18.0):
            lx2, ly2 = rel(px, py, a + 90.0, 0.0, sx)
            tf.box("din_leg", "dark_metal", lx2, ly2, -2.0, 45.0, 4.0, 4.0)
    for i in range(3):
        a = i * 120.0
        gx, gy = rel(0.0, 0.0, a, 30.0, 0.0)
        tf.cyl("din_glass", "pool_water", gx, gy, 75.0, 86.0, 3.2)
    tf.cyl("din_candle", "candle", 10.0, -8.0, 75.0, 88.0, 3.0)
    tf.ell("din_flame", "bulb_warm", 10.0, -8.0, 91.0, 2.0, 2.0, 3.0)
    if umbrella:
        parasol(tf, 0.0, 0.0, 75.0, h=245.0, mk=rng.choice(("cream", "navy", "cream")))
    bump("dining sets")


def booth(f, lx, ly, z0, yaw=0.0):
    """A supper-club booth: an upholstered banquette round a marble table, a brass-trimmed
    back, and a candle on the table."""
    bf = f.sub(lx, ly, yaw, z0)
    W, D = 260.0, 170.0
    bf.box("booth_base", "dark_metal", 0.0, -D / 2.0, -2.0, 8.0, W, 22.0)
    bf.box("booth_back", "navy", 0.0, -D / 2.0 + 5.0, 8.0, 104.0, W - 8.0, 14.0)
    bf.box("booth_roll", "navy", 0.0, -D / 2.0 + 3.0, 104.0, 112.0, W - 2.0, 18.0)
    bf.box("booth_trim", "brass", 0.0, -D / 2.0 + 2.0, 100.0, 102.0, W - 2.0, 1.5)
    for sx in (-1.0, 1.0):
        bf.box("booth_side", "navy", sx * (W / 2.0 - 8.0), 4.0, 8.0, 100.0, 16.0, D - 30.0)
    bf.box("booth_seat", "navy", 0.0, -30.0, 36.0, 50.0, W - 40.0, 60.0)
    bf.box("booth_seat_edge", "brass", 0.0, 0.5, 46.0, 49.0, W - 44.0, 2.0)
    bf.box("booth_ped", "dark_metal", 0.0, 52.0, -2.0, 70.0, 12.0, 12.0)
    bf.box("booth_table", "marble", 0.0, 52.0, 72.0, 77.0, 150.0, 70.0)
    bf.cyl("booth_candle", "candle", -30.0, 52.0, 77.0, 90.0, 3.0)
    bf.ell("booth_flame", "bulb_warm", -30.0, 52.0, 93.0, 2.0, 2.0, 3.0)
    bump("booths")


def fire_pit(f, lx, ly, z0):
    """A round fire pit with a stone rim, glowing coals and four stools round it."""
    f.cyl("fire_base", "stone", lx, ly, z0 - 2.0, z0 + 6.0, 70.0)
    f.cyl("fire_rim", "dark_metal", lx, ly, z0 + 28.0, z0 + 40.0, 62.0)
    f.cyl("fire_bowl", "dark_metal", lx, ly, z0 + 6.0, z0 + 30.0, 52.0)
    f.ell("fire_coals", "glow_amber", lx, ly, z0 + 32.0, 40.0, 40.0, 8.0)
    f.ell("fire_flame", "bulb_warm", lx, ly, z0 + 52.0, 18.0, 18.0, 26.0)
    for k in range(4):
        a = k * 90.0 + 45.0
        sx, sy = rel(lx, ly, a, 130.0, 0.0)
        f.cyl("fire_stool", "deck", sx, sy, z0, z0 + 42.0, 24.0)
        f.cyl("fire_stool_leg", "dark_metal", sx, sy, z0 - 2.0, z0 + 2.0, 26.0)
    bump("fire pits")


def lounger(f, lx, ly, z0, yaw=0.0, mk="cream"):
    """A poolside lounger: a low deck frame, a fabric pad and a raised backrest."""
    lf = f.sub(lx, ly, yaw, z0)
    lf.box("lou_frame", "deck", 0.0, 0.0, 18.0, 30.0, 200.0, 70.0)
    lf.box("lou_pad", mk, 0.0, 0.0, 30.0, 40.0, 190.0, 64.0)
    lf.box("lou_back", mk, -80.0, 0.0, 40.0, 95.0, 40.0, 64.0, pitch=-25.0)
    for sx, sy in ((-80.0, -28.0), (80.0, -28.0), (-80.0, 28.0), (80.0, 28.0)):
        lf.box("lou_leg", "dark_metal", sx, sy, -2.0, 18.0, 6.0, 6.0)
    bump("loungers")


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
        b.box("fest_wire", "dark_metal", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0,
              (a[2] + c[2]) / 2.0, math.hypot(hl, dz), 1.0, 1.0, math.degrees(math.atan2(dy, dx)),
              -math.degrees(math.atan2(dz, hl)))
    for i, p in enumerate(pts[1:-1]):
        b.cyl("fest_holder", "dark_metal", p[0], p[1], p[2] - 2.0, p[2] + 1.5, 1.2)
        b.ell("fest_bulb", "bulb_warm" if i % 3 else "glow_amber", p[0], p[1], p[2] - 7.0, 3.6, 3.6, 5.0)
    bump("festoon spans")


# ------------------------------------------------------------------ the lit pool
def pool(f, rng):
    """The central lit pool: a raised shell with a deep floor, translucent glowing water,
    a lit coping edge, steps at the west end and underwater glow disks."""
    PW, PD = 1600.0, 900.0
    # basin floor and water sit above the pad top (no coplanar surfaces)
    f.box("pool_floor", "pool_floor", 0.0, 0.0, 0.6, 8.0, PW - 60.0, PD - 60.0)
    f.box("pool_water", "pool_water", 0.0, 0.0, 8.6, 10.0, PW - 60.0, PD - 60.0)
    # shell walls and marble coping
    for sx, sy, w, d in ((0.0, PD / 2.0, PW, 30.0), (0.0, -PD / 2.0, PW, 30.0),
                         (PW / 2.0, 0.0, 30.0, PD), (-PW / 2.0, 0.0, 30.0, PD)):
        f.box("pool_wall", "dark_metal", sx, sy, 0.0, 55.0, w, d)
        f.box("pool_coping", "marble", sx, sy, 55.0, 65.0, w + 30.0, d + 30.0)
    for sx, sy, w, d in ((0.0, (PD - 60.0) / 2.0, PW - 60.0, 4.0),
                         (0.0, -(PD - 60.0) / 2.0, PW - 60.0, 4.0),
                         ((PW - 60.0) / 2.0, 0.0, 4.0, PD - 60.0),
                         (-(PW - 60.0) / 2.0, 0.0, 4.0, PD - 60.0)):
        f.box("pool_glowline", "pool_glow", sx, sy, 46.0, 50.0, w, d)
    # west-end steps cascading into the water (butted edge to edge, never overlapping)
    for i, top in enumerate((45.0, 30.0, 15.0)):
        f.box("pool_step", "deck", -PW / 2.0 + 90.0 + i * 60.0, 0.0, top - 12.0, top,
              60.0, 300.0)
    for gx, gy in ((-600.0, -200.0), (0.0, 200.0), (600.0, -200.0), (300.0, 0.0)):
        f.ell("pool_uplight", "pool_glow", gx, gy, 12.0, 12.0, 12.0, 3.0)
    bump("pools")


# ------------------------------------------------------------------ the band stage
def band_stage(f, club_name, b, cx, cy, pz):
    """The band stage at the east end: platform, curtain back wall with a glow band and the
    club name, drum kit, mic stands, speaker stacks, dance floor and stage lights."""
    sf = f.sub(1900.0, 0.0, 0.0, 0.0)
    sf.box("stage_platform", "deck", 0.0, 0.0, 0.0, 90.0, 1000.0, 700.0)
    sf.box("stage_nosing", "brass", -495.0, 0.0, 84.0, 90.0, 10.0, 700.0)
    # back wall: stone piers, a curtain panel, a glow band and the name
    for py in (-330.0, 330.0):
        sf.box("stage_pier", "stone", 430.0, py, 90.0, 560.0, 60.0, 60.0)
        sf.box("stage_pier_cap", "marble", 430.0, py, 560.0, 575.0, 70.0, 70.0)
    sf.box("stage_curtain", "curtain", 440.0, 0.0, 90.0, 540.0, 24.0, 600.0)
    sf.box("stage_valance", "curtain", 410.0, 0.0, 500.0, 560.0, 60.0, 660.0)
    sf.box("stage_glowband", "glow_amber", 415.0, 0.0, 470.0, 486.0, 8.0, 620.0)
    sf.text("stage_name", club_name, 400.0, 0.0, 330.0, 90.0, (255, 214, 150), yaw=180.0)
    # drum kit centre stage
    dk = sf.sub(60.0, -80.0, 0.0, 90.0)
    dk.rod("drum_bass", "curtain", 0.0, 0.0, 46.0, 50.0, 46.0, pitch=90.0)
    dk.cyl("drum_bass_rim", "brass", 0.0, 0.0, 46.0, 52.0, 47.0)
    dk.cyl("drum_snare", "cream", -70.0, 40.0, 55.0, 70.0, 20.0)
    dk.cyl("drum_tom", "cream", -20.0, -50.0, 80.0, 98.0, 16.0)
    for cxp, cyp in ((-90.0, -60.0), (60.0, 60.0)):
        dk.cyl("drum_cymbal_stand", "dark_metal", cxp, cyp, 0.0, 130.0, 2.0)
        dk.cyl("drum_cymbal", "brass", cxp, cyp, 130.0, 133.0, 30.0)
    dk.box("drum_throne", "navy", 90.0, 0.0, 0.0, 55.0, 40.0, 40.0)
    # three mic stands across the front
    for mx in (-260.0, -140.0, -20.0):
        sf.cyl("mic_pole", "dark_metal", mx, 180.0, 90.0, 240.0, 2.0)
        sf.rod("mic_boom", "dark_metal", mx, 205.0, 235.0, 60.0, 1.5, yaw=90.0, pitch=70.0)
        sf.ell("mic_head", "dark_metal", mx, 228.0, 248.0, 5.0, 5.0, 7.0)
    # speaker stacks flanking the stage
    for sx in (-460.0, 460.0):
        for i, top in enumerate((150.0, 260.0)):
            sf.box("spk_cab", "dark_metal", -420.0, sx, 90.0 + i * 115.0, top, 90.0, 90.0)
            sf.ell("spk_cone", "glow_amber", -466.0, sx, 120.0 + i * 115.0, 4.0, 26.0, 26.0, yaw=90.0)
    # lighting truss with glowing cans
    for sx in (-380.0, 380.0):
        sf.cyl("stage_truss", "dark_metal", -380.0, sx, 90.0, 560.0, 5.0)
    sf.box("stage_crossbar", "dark_metal", -380.0, 0.0, 545.0, 560.0, 12.0, 780.0)
    for i, sx in enumerate((-260.0, 0.0, 260.0)):
        sf.cyl("stage_can", "dark_metal", -380.0, sx, 500.0, 545.0, 12.0)
        sf.ell("stage_can_glow", "bulb_warm" if i % 2 else "glow_amber",
               -380.0, sx, 494.0, 9.0, 9.0, 6.0)
    # dance floor west of the stage with a brass inlay
    f.box("dance_floor", "marble", 1200.0, 0.0, 0.6, 3.0, 600.0, 700.0)
    for ix in range(3):
        f.box("dance_inlay", "brass", 950.0 + ix * 250.0, 0.0, 3.0, 3.8, 8.0, 700.0)
    b.light("stage_light", cx + 1900.0, cy, pz + 420.0, 260.0, 1300.0, (255, 200, 140))
    b.light("dance_light", cx + 1200.0, cy, pz + 300.0, 180.0, 1000.0, (255, 214, 170))
    bump("stages")


# ------------------------------------------------------------------ the bar pavilion
def bar(f, rng):
    """The bar at the west end: counter with a marble top, a lit back-bar with bottles,
    stools and a canopy with hanging pendants."""
    bf = f.sub(-1900.0, 0.0, 0.0, 0.0)
    bf.box("bar_counter", "deck", 0.0, 0.0, 0.0, 110.0, 320.0, 80.0)
    bf.box("bar_top", "marble", 0.0, 0.0, 110.0, 116.0, 340.0, 96.0)
    bf.box("bar_footrail", "brass", 0.0, 48.0, 22.0, 26.0, 300.0, 4.0)
    # back bar: panel, three shelves, bottles, glow strips
    bf.box("bar_back", "stone", -220.0, 0.0, 0.0, 300.0, 24.0, 420.0)
    for sz in (120.0, 190.0, 260.0):
        bf.box("bar_shelf", "deck", -200.0, 0.0, sz - 5.0, sz, 40.0, 400.0)
        for k in range(7):
            by = -165.0 + k * 55.0
            bx = -200.0
            bf.cyl("bar_bottle", rng.choice(("pool_glow", "glow_amber", "candle", "bulb_warm")),
                   bx, by, sz, sz + 22.0, 4.5)
    bf.box("bar_glow", "glow_amber", -206.0, 0.0, 296.0, 304.0, 4.0, 420.0)
    for k in range(4):
        sx = -135.0 + k * 90.0
        bf.cyl("bar_stool_pole", "dark_metal", sx, 110.0, 0.0, 72.0, 3.0)
        bf.cyl("bar_stool_seat", "navy", sx, 110.0, 72.0, 84.0, 20.0)
    # canopy on four posts with a glowing edge and pendants
    for px, py in ((-180.0, -180.0), (180.0, -180.0), (-180.0, 180.0), (180.0, 180.0)):
        bf.cyl("bar_post", "dark_metal", px, py, 0.0, 300.0, 5.0)
        bf.cyl("bar_post_base", "stone", px, py, -2.0, 6.0, 10.0)
    bf.box("bar_roof", "dark_metal", 0.0, 0.0, 300.0, 312.0, 460.0, 460.0)
    bf.box("bar_roof_edge", "glow_amber", 0.0, -228.0, 300.0, 308.0, 460.0, 4.0)
    bf.box("bar_roof_edge", "glow_amber", 0.0, 228.0, 300.0, 308.0, 460.0, 4.0)
    for px, py in ((-120.0, -120.0), (120.0, -120.0), (-120.0, 120.0), (120.0, 120.0), (0.0, 0.0)):
        bf.cyl("bar_pendant_cord", "dark_metal", px, py, 270.0, 300.0, 1.0)
        bf.ell("bar_pendant", "bulb_warm", px, py, 262.0, 5.0, 5.0, 7.0)
    bump("bars")


def terrace(f, b, cx, cy, pz, rng, side):
    """One dinner terrace along the pool: deck, dining sets, booths, planters and a quiet
    corner (fire pit north, loungers south). side is +1 north, -1 south."""
    ty = side * 1050.0
    f.box("ter_deck", "deck", 0.0, ty, 0.6, 4.0, 3600.0, 900.0)
    f.box("ter_edge", "brass", 0.0, ty - side * 448.0, 4.0, 5.0, 3600.0, 4.0)
    for dx in (-1100.0, 0.0, 1100.0):
        dining_set(f, dx, ty, 4.0, rng, yaw=rng.uniform(-10.0, 10.0),
                   umbrella=(dx <= 0.0 or rng.random() < 0.5))
    for dx in (-1500.0, 1500.0):
        booth(f, dx, ty + side * 330.0, 4.0, yaw=0.0 if side < 0 else 180.0)
    for dx, dy in ((-1650.0, ty - side * 300.0), (1650.0, ty - side * 300.0),
                   (-1740.0, ty + side * 300.0), (1740.0, ty + side * 300.0)):
        planter(f, rng, dx, dy, 4.0)
    if side > 0:
        fire_pit(f, 0.0, ty + 330.0, 4.0)
        lounger(f, -700.0, ty + 250.0, 4.0, yaw=180.0, mk="navy")
        lounger(f, 700.0, ty + 250.0, 4.0, yaw=180.0, mk="navy")
    else:
        lounger(f, -700.0, ty - 250.0, 4.0, yaw=0.0)
        lounger(f, 700.0, ty - 250.0, 4.0, yaw=0.0)
    b.light("ter_light", cx, cy + ty, pz + 320.0, 200.0, 1100.0, (255, 205, 150))
    bump("terraces")


def build_club(b, cx, cy, pz, club_name, rng):
    """The whole club on its pad frame (axis-aligned, centre cx, cy, pad top pz)."""
    f = Frame(b, cx, cy, pz, 0.0)
    pool(f, rng)
    terrace(f, b, cx, cy, pz, rng, +1)
    terrace(f, b, cx, cy, pz, rng, -1)
    band_stage(f, club_name, b, cx, cy, pz)
    bar(f, rng)
    # walk from the west edge to the bar, entry pylon with the name
    f.box("walk_path", "stone", -2375.0, 0.0, 0.0, 2.0, 250.0, 260.0)
    f.box("walk_edge", "brass", -2375.0, 128.0, 2.0, 2.8, 250.0, 4.0)
    f.box("walk_edge", "brass", -2375.0, -128.0, 2.0, 2.8, 250.0, 4.0)
    for px in (-2500.0, -2200.0):
        bollard(f, px, 200.0, 0.0)
        bollard(f, px, -200.0, 0.0)
    f.box("pylon_post", "dark_metal", -2400.0, -500.0, 0.0, 380.0, 24.0, 24.0)
    f.box("pylon_cab", "dark_metal", -2400.0, -500.0, 300.0, 460.0, 320.0, 30.0)
    f.box("pylon_glow", "glow_amber", -2400.0, -484.0, 310.0, 450.0, 300.0, 2.0)
    f.text("pylon_name", club_name, -2400.0, -480.0, 385.0, 60.0, (255, 214, 150), yaw=90.0)
    # corner palms and festoon poles with strings across the terraces
    posts = []
    for px, py in ((-2300.0, -1400.0), (2300.0, -1400.0), (-2300.0, 1400.0), (2300.0, 1400.0)):
        palm(f, px, py, -4.0, height=560.0)
        f.cyl("fest_post", "dark_metal", px * 0.9, py * 0.9, 0.0, 465.0, 3.5)
        f.cyl("fest_cap", "brass", px * 0.9, py * 0.9, 461.0, 467.0, 5.0)
        posts.append((cx + px * 0.9, cy + py * 0.9, pz + 465.0))
    bump("festoon posts", 4)
    festoon(b, posts[0][0], posts[0][1], posts[0][2], posts[2][0], posts[2][1], posts[2][2])
    festoon(b, posts[1][0], posts[1][1], posts[1][2], posts[3][0], posts[3][1], posts[3][2])
    b.light("pool_light", cx, cy, pz + 260.0, 220.0, 1200.0, (190, 230, 255))
    b.light("bar_light", cx - 1900.0, cy, pz + 380.0, 200.0, 1000.0, (255, 200, 140))


def pad(b, cx, cy, gz, hw, hd, foot=None):
    """The club's ground: a grass apron, a paved pad with a kerb ring, all carried down to
    the lowest ground under the site (no floating edge). Returns the pad top."""
    x0, x1, y0, y1 = cx - hw, cx + hw, cy - hd, cy + hd
    gx, gd = hw + 300.0, hd + 300.0                      # grass apron past the kerb
    base = (gz - 40.0) if foot is None else min(foot - 20.0, gz - 40.0)
    b.slab("grass_soil", "soil", cx, cy, base, gz + 6.0, 2 * gx, 2 * gd)
    b.slab("grass_top", "grass", cx, cy, gz + 6.0, gz + 12.0, 2 * gx, 2 * gd)
    b.slab("pad_body", "soil", cx, cy, base, gz + 10.0, 2 * hw, 2 * hd)
    b.slab("pad_top", "stone", cx, cy, gz + 10.0, gz + 16.0, 2 * hw, 2 * hd)
    return gz + 16.0


def try_block(b, clear, block, district, club_name, names, rng):
    """Try the block's centre as a club site. Returns the club centre or None."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    gx, gd = hw + 300.0, hd + 300.0
    if (cx - gx < x0 + 500.0 or cx + gx > x1 - 500.0
            or cy - gd < y0 + 500.0 or cy + gd > y1 - 500.0):
        return None
    for qx, qy in ((cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd),
                   (cx + hw, cy + hd), (cx, cy)):
        if keepout(qx, qy):
            log("skip %s (%s): inside the River Walk keep-out" % (block, district))
            return None
    pts = [(cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd), (cx + hw, cy + hd),
           (cx, cy), (cx - hw, cy), (cx + hw, cy), (cx, cy - hd), (cx, cy + hd)]
    for i in range(1, 4):                       # a 4 x 4 grid: the pad is carried to the lowest ground
        for j in range(1, 4):
            pts.append((cx - hw + i * (2 * hw / 4.0), cy - hd + j * (2 * hd / 4.0)))
    zs = []
    for (qx, qy) in pts:
        z = land(clear, qx, qy)
        if z is None:
            log("skip %s (%s): no land (water or nothing under it)" % (block, district))
            return None
        zs.append(z)
    if max(zs) - min(zs) > FLAT_TOL:
        log("skip %s (%s): ground varies %.0f cm over limit %.0f"
            % (block, district, max(zs) - min(zs), FLAT_TOL))
        return None
    gz = max(zs)
    foot = min(zs) - 40.0
    if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 650.0,
                           what="club %s (%s)" % (block, district)):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        pz = pad(local, cx, cy, gz, hw, hd, foot=min(zs))
        build_club(local, cx, cy, pz, club_name, rng)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log("club FAILED on %s (%s), nothing from it kept: %s\n%s"
            % (block, district, e, traceback.format_exc()[-1200:]))
        return None
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 650.0)
    b.merge(local)
    log("built %s on %s (%s) at (%.0f, %.0f, pad %.0f)" % (club_name, block, district, cx, cy, pz))
    return (cx, cy)


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a failure stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log("removed %d old %s* actors (no other actor touched)" % (len(gone), P))

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    club_names = Names(CLUB_NAMES, CLUB_STEMS, "ppscx2-club")
    built = []                  # (district, block, cx, cy)

    for district in DISTRICT_ORDER:
        if len(built) >= MAX_CLUBS:
            break
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log("skip district %s: %s" % (district, e))
            SKIPPED.append("%s (no blocks)" % district)
            continue
        placed_here = False
        for block in sorted(blocks, key=OP.seed):
            rng = random.Random(OP.seed("ppscx2-" + block))
            name = club_names.pop()
            at = try_block(batch, clear, block, district, name, club_names, rng)
            if at is not None:
                built.append((district, block, at[0], at[1]))
                placed_here = True
                break
        if not placed_here:
            SKIPPED.append("%s (nothing fitted)" % district)
            log("%s: no block had room for a club" % district)

    batch.flush()
    log("clubs built: %d/%d " % (len(built), MAX_CLUBS) +
        (", ".join("%s (%s)" % (b, d) for d, b, _, _ in built) or "none"))
    log("placed: " + ", ".join("%s %s" % (k, v) for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + "; spots not clear: %d" % clear.skipped)


def write_log():
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


try:
    run()
except Exception as e:  # noqa: BLE001
    log("FAILED: %s\n%s" % (e, traceback.format_exc()[-2000:]))
try:
    write_log()
except Exception:  # noqa: BLE001
    pass
