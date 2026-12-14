"""par_gold_souk_arcades_v2 (job 1077): covered gold-trim shopping arcades with tea stalls and benches.

SWARM.md job table row 1077, word for word:
"| 1077 | `par_gold_souk_arcades_v2` | Gold arcades (requeued): covered gold-trim shopping arcades with tea stalls
and benches | `pgsa2x_` | `City/Paradise/GoldSoukArcades2` |  | open |"

The governing text (RULES.md and SWARM.md, Dec 11-14; quoted where it binds):
- RULES.md, "City build-out rules (Dec 11, jobs 24-33)": "Additions only. Never replace, move, hide or delete anything
  already built..." "The only actors you destroy are your own prefix's, at the start of your run." "Check every spot
  first. Import `unreal/Scripts/city_clear.py`, make one `Clearance(own_prefix=P, log=log)` at the start, and call
  `is_clear(...)` before you place each piece (or each group). If it isn't clear, skip it and log what was in the way.
  After you place something big, `claim(...)` its box. Stand things on `clear.ground(x, y), never on a guessed height."
  "Stay in your job's places..." "Scripts only, one shared checkout... Don't add big files... build from engine shapes
  and the existing materials."
- RULES.md, "Two rules, then delete nothing" (Ryan, Dec 14: "build the motherfucker out"). Rule 1: never delete or
  rename a file. Rule 2: never change or destroy anything that isn't yours; spawn and change only actors whose label
  starts with your job's prefix, make your own materials, keep out of the tower and the office
  (`/Game/Tower`, `/Game/Lobby`, `/Game/Reception`, `/Game/Floors89`, `/Game/FurnitureHQ`, `/Game/Furniture/`,
  `/Game/Branding`, `/Game/Interact`, `/Game/Maps`, `/Game/Minimap`). No save, delete or shell calls in a script.
- SWARM.md top (Dec 13, Ryan): "We need to remember this needs to be utopia. Tons of places to hang out like clubs,
  bars, pubs, lounges rooftop views (like Athens!)... all loaded with places to hang out and enjoy the ambiance of
  that place while talking to others." So every arcade is a place to sit, sip tea and talk; nothing is torn out.
- SWARM.md, "More utopia (573-592, Dec 13)" and "Water and Vegas touches" layer rules: add-only, your own prefix and
  folder, `city_clear.Clearance` before every piece, stand on traced ground, invented names, no people, no real
  brands, no browns. "Outside cleanup" look: whites, greys, glass, brushed and dark metal, real proportions.
- This row is a requeue of job 978 (`par_gold_souk_arcades`, prefix `pgsax_`), which failed on claim only and never
  built. Nothing of its exists, so there is nothing to avoid; this script still checks every spot with city_clear,
  so it also stays clear of the earlier souks (`par_souks.py`, prefix `psqx_`).

Where it builds: this row has no "Where" line, so the job's places are fixed here, one arcade per district, tried
in this order: Fashion Row (ring 3 fashion, luxury shopping that a gold arcade belongs in), Uptown (ring-1 north
luxury boulevard district) and the Night Market (ring 3 market). Every site is a whole 90 m block from
`district_plan.theme_blocks(...)`, and every footprint stays at least 5 m inside that block's line, so nothing
ever lands in a street, on a sidewalk or in another district. River Walk ground is refused via rw_keepout.

What it builds (label prefix pgsa2x_, folder City/Paradise/GoldSoukArcades2; engine shapes only and new
materials made by this script in its own folder, instanced one actor per part, no other assets, nothing hidden,
nothing removed except its own prefix):
- Up to three covered gold-trim shopping arcades, one per district on the first block with a clear, flat site.
- Each arcade is a 46 x 29 m roofed hall on a tiled stone pad with a kerb ring: two colonnades of pale stone
  piers with gold collars and capitals, dark beams with proud gold fascia, transverse beams, a dark panel roof
  with a glass skylight strip and gold flashing, gold-capped entry portals at both ends carrying a hanging
  double-sided blade with the arcade's invented name, and six hanging brass cage lanterns down the aisle.
- Twelve shop bays (six a side, alternating spice, fabric and brassware stalls with invented names): dark
  counter with a pale stone top and brass foot rail, back shelves with bowls, spice mounds, folded cloth,
  bolts and brass pots, dark dividers, and a lit name board on posts.
- Two aisle tea kiosks: rug with a gold border, a brass samovar table with a teapot and tea glasses, four
  stools, a gold-trimmed canopy and a hanging TEA sign.
- Dressing: slatted benches facing the aisle, stone planters with shrubs and blooms at the pad corners and
  portal flanks, festoon spans under the roof, and three warm shadowless point lights per arcade.
- Every text is an invented name or a generic word (TEA): no real brand, no person, no brown furniture:
  counters are dark metal and pale stone, piers are pale stone, trim is gold metal.

Run in the live editor (PC session only, after the districts it sits in):
    py "Scripts/par_gold_souk_arcades_v2.py"
Log: par_gold_souk_arcades_v2.txt next to this script. Safe to re-run: it destroys every pgsa2x_ actor first.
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
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "pgsa2x_"
FOLDER = "City/Paradise/GoldSoukArcades2"
GAME = "/Game/City/Paradise/GoldSoukArcades2"

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

LOG = []
COUNT = {}
SKIPPED = []
M = {}
SEQ = {"text": 0, "light": 0}
_capped = [False]
_lights = [0]

ARCADE_NAMES = ["The Gilded Aisle", "Aurum Court", "Saffron Row", "The Golden Lattice",
                "Zafar Arcade", "Dune Gold Hall", "The Brass Gate", "Amber Court"]
ARCADE_STEMS = ["Gilt", "Saffron", "Amber", "Brass", "Zafar", "Dune", "Auric", "Honey"]
ARCADE_TAILS = ["Arcade", "Aisle", "Court", "Hall", "Row", "Bazaar"]
STALL_NAMES = ["Saffron & Smoke", "Brass & Bloom", "The Mint Glass", "Cardamom House",
               "Amber Thread", "The Gilded Cup", "Rosewater Row", "Copper Moon",
               "Pistachio & Honey", "The Saffron Pot", "Jasmine & Gold", "The Date Palm",
               "Myrrh & Mint", "The Lantern Shelf"]
STALL_STEMS = ["Saffron", "Cardamom", "Amber", "Brass", "Rose", "Jasmine",
               "Honey", "Mint", "Copper", "Pistachio"]
STALL_TAILS = ["House", "Stall", "Corner", "Shelf", "Counter", "Trading Post"]

DISTRICT_ORDER = ["fashion", "uptown", "market"]
MAX_ARCADES = 3
MAX_LIGHTS = 30

SITE_HW, SITE_HD = 2900.0, 1900.0
PAD_HW, PAD_HD = 2600.0, 1600.0
FLAT_TOL = 300.0
WATER_TOL = 5.0
HALL_TOP = 950.0
KEEP_BLOCK = 500.0
GOLD_TEXT = (255, 215, 140)


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


# ------------------------------------------------------------------ own materials (this job's folder only)
_pos = [0]


def _node(mat, cls):
    _pos[0] += 1
    return mel.create_material_expression(mat, cls, -1200 + (_pos[0] % 10) * 140, (_pos[0] // 10) * 120)


def _const3(mat, rgb):
    e = _node(mat, unreal.MaterialExpressionConstant3Vector)
    e.set_editor_property("constant", unreal.LinearColor(float(rgb[0]), float(rgb[1]), float(rgb[2]), 1.0))
    return e


def _const(mat, value):
    e = _node(mat, unreal.MaterialExpressionConstant)
    e.set_editor_property("r", float(value))
    return e


def make_mat(name, rgb, rough=0.8, metal=0.0, emit=0.0):
    """A flat material in this job's folder, loaded if a previous run made it (the beach_bayfront recipe)."""
    path = "%s/%s" % (GAME, name)
    m = unreal.load_asset(path) if eal.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, GAME, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError("could not create material %s" % path)
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as ex:  # noqa: BLE001
        log("material %s: used_with_instanced_static_meshes not set (%s)" % (name, ex))
    mel.connect_material_property(_const3(m, rgb), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(_const(m, rough), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(_const(m, metal), "", MP.MP_METALLIC)
    if emit:
        mel.connect_material_property(_const3(m, (rgb[0] * emit, rgb[1] * emit, rgb[2] * emit)), "",
                                      MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def build_materials():
    specs = [
        ("stone", "M_Pgsa2x_Stone", (0.62, 0.61, 0.58), 0.85, 0.0, 0.0),
        ("pale", "M_Pgsa2x_Pale", (0.90, 0.89, 0.86), 0.7, 0.0, 0.0),
        ("dark", "M_Pgsa2x_Dark", (0.10, 0.10, 0.12), 0.6, 0.3, 0.0),
        ("darkmetal", "M_Pgsa2x_DarkMetal", (0.12, 0.13, 0.15), 0.5, 0.6, 0.0),
        ("gold", "M_Pgsa2x_Gold", (0.95, 0.72, 0.30), 0.35, 1.0, 0.0),
        ("brass", "M_Pgsa2x_Brass", (0.80, 0.60, 0.28), 0.4, 1.0, 0.0),
        ("glass", "M_Pgsa2x_Glass", (0.45, 0.70, 0.72), 0.1, 0.1, 0.0),
        ("glow", "M_Pgsa2x_GlowWarm", (1.0, 0.72, 0.42), 0.5, 0.0, 2.2),
        ("bulb", "M_Pgsa2x_BulbWarm", (1.0, 0.80, 0.55), 0.4, 0.0, 3.0),
        ("cream", "M_Pgsa2x_Cream", (0.88, 0.82, 0.68), 0.75, 0.0, 0.0),
        ("sage", "M_Pgsa2x_Sage", (0.55, 0.65, 0.55), 0.8, 0.0, 0.0),
        ("navy", "M_Pgsa2x_Navy", (0.15, 0.20, 0.35), 0.8, 0.0, 0.0),
        ("red", "M_Pgsa2x_Red", (0.62, 0.16, 0.14), 0.8, 0.0, 0.0),
        ("spice_red", "M_Pgsa2x_SpiceRed", (0.55, 0.15, 0.10), 0.9, 0.0, 0.0),
        ("spice_gold", "M_Pgsa2x_SpiceGold", (0.85, 0.60, 0.20), 0.9, 0.0, 0.0),
        ("spice_green", "M_Pgsa2x_SpiceGreen", (0.20, 0.40, 0.18), 0.9, 0.0, 0.0),
        ("leaf", "M_Pgsa2x_Leaf", (0.16, 0.42, 0.18), 0.9, 0.0, 0.0),
        ("bloom_red", "M_Pgsa2x_BloomRed", (0.75, 0.20, 0.18), 0.7, 0.0, 0.0),
        ("bloom_white", "M_Pgsa2x_BloomWhite", (0.92, 0.90, 0.86), 0.7, 0.0, 0.0),
        ("bloom_gold", "M_Pgsa2x_BloomGold", (0.95, 0.75, 0.35), 0.7, 0.0, 0.0),
        ("soil", "M_Pgsa2x_Soil", (0.16, 0.15, 0.16), 1.0, 0.0, 0.0),
        ("planter", "M_Pgsa2x_Planter", (0.45, 0.44, 0.42), 0.9, 0.0, 0.0),
    ]
    for key, name, rgb, rough, metal, emit in specs:
        M[key] = make_mat(name, rgb, rough=rough, metal=metal, emit=emit)
        bump("materials_made")
    log("materials: %d made in %s" % (len(specs), GAME))


class Names:
    """Invented names that never run dry and never repeat (seeded, so a re-run matches)."""

    def __init__(self, pool, stems, tails, tag):
        self.pool = list(pool)
        random.Random(OP.seed(tag + "-names")).shuffle(self.pool)
        self.stems, self.tails = list(stems), list(tails)
        self.rng = random.Random(OP.seed(tag + "-more"))
        self.used = set()

    def pop(self):
        while self.pool:
            n = self.pool.pop()
            if n not in self.used:
                self.used.add(n)
                return n
        for _ in range(1000):
            n = "The %s %s" % (self.rng.choice(self.stems), self.rng.choice(self.tails))
            if n not in self.used:
                self.used.add(n)
                return n
        raise RuntimeError("no free arcade name")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        raise RuntimeError("mesh for %s did not load: %s" % (label, mesh))
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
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
            log("  note: ISM usage not flagged on %s: %s" % (base.get_name(), e))
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glow", "bulb", "glass", "bloom", "wire")


class Batch:
    """Queues instances by (part label, mesh, material key, shadow); flush() makes one ISM actor per queue."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t, shadow=True):
        if mk is not None and mk not in M:
            raise KeyError("material key %r is not made" % (mk,))
        self.q.setdefault((label, mesh, mk, bool(shadow)), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0),
                  shadow=not any(w in mk for w in NO_SHADOW))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0),
                  shadow=not any(w in mk for w in NO_SHADOW))

    def cone(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, z, yaw, pitch, 0.0, r / 50.0, r / 50.0, length / 100.0),
                  shadow=not any(w in mk for w in NO_SHADOW))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0),
                  shadow=not any(w in mk for w in NO_SHADOW))

    def seg(self, label, mk, p0, p1, r):
        """A z-up cylinder stretched from world point p0 to p1 (wires between bulb points)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1e-6 or r < 0.2:
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self._put(label, CYL, mk, xform((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0,
                                       (p0[2] + p1[2]) / 2.0, yaw, pitch, 0.0, r / 50.0, r / 50.0, ln / 100.0),
                  shadow=False)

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
        for (label, mesh, mk, shadow), ts in sorted(
                self.q.items(), key=lambda kv: (kv[0][0], kv[0][1], str(kv[0][2]), kv[0][3])):
            ism_actor("%s_%s_%s" % (label, mk or "own", mesh.rsplit("/", 1)[-1]), mesh,
                      M[mk] if mk else None, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log("instanced %d pieces in %d actors; %d signs; %d lights" % (n, len(self.q), len(self.texts),
                                                                      len(self.lights)))
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A TextRender sign (its own actor). yaw is the way the sign faces (0 = +x, 90 = +y)."""
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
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
    a.set_actor_label(P + "%s_%d" % (label, SEQ["text"]))
    SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if _lights[0] >= MAX_LIGHTS:
        if not _capped[0]:
            _capped[0] = True
            log("  light cap reached (%d): the rest of the lights are emissive only" % MAX_LIGHTS)
        return
    _lights[0] += 1
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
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
    """A local frame: lx forward, ly left, z up from oz. Parts take z0..z1 (heights above the frame)."""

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
        """A cylinder centred at (lx, ly, zc); pitch 90 lays it along local x, roll 90 along local y."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def cone(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw)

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


def in_block(block, x0, x1, y0, y1, keep=KEEP_BLOCK):
    """True when the box is inside its own block, `keep` cm inside the block line (never in a street)."""
    r = OP.block(block)
    return (x0 >= r[0] + keep and x1 <= r[1] - keep and y0 >= r[2] + keep and y1 <= r[3] - keep)


# ================================================================== small parts (in a Frame, z from frame oz)
def planter(f, rng, lx, ly, z0, width=150.0):
    """A stone planter: body, a lip overlapping it 1 cm, soil below the lip top, leaves and blooms."""
    pf = f.sub(lx, ly, 0.0, z0)
    pf.box("pl_body", "planter", 0.0, 0.0, -2.0, 40.0, 44.0, width)
    pf.box("pl_lip", "pale", 0.0, 0.0, 39.0, 45.0, 50.0, width + 8.0)
    pf.box("pl_soil", "soil", 0.0, 0.0, 41.0, 44.5, 36.0, width - 12.0)
    n = max(2, int(width / 28.0))
    blooms = ("bloom_red", "bloom_white", "bloom_gold")
    for i in range(n):
        u = -width / 2.0 + 14.0 + (width - 28.0) * i / (n - 1) if n > 1 else 0.0
        zz = 48.0 + rng.uniform(0.0, 8.0)
        pf.ell("pl_leaf", "leaf", rng.uniform(-4.0, 4.0), u, zz, 14.0, 14.0, 10.0)
        if i % 2 == 0:
            pf.ell("pl_flower", blooms[(i // 2) % 3], 0.0, u, zz + 6.0, 7.0, 7.0, 6.0)
    bump("planters")


def bench(f, lx, ly, yaw):
    """A street bench: dark-metal seat slats on two end frames, its back at local +x (faces -x)."""
    bf = f.sub(lx, ly, yaw)
    for k in range(3):
        bf.box("bench_slat", "darkmetal", -18.0 + k * 14.0, 0.0, 42.0, 46.0, 11.0, 180.0)
    for k in range(2):
        bf.box("bench_backslat", "darkmetal", 22.0 + k * 2.0, 0.0, 58.0 + k * 16.0, 68.0 + k * 16.0, 3.0, 180.0)
    for sy in (-80.0, 80.0):
        bf.box("bench_frame", "dark", 0.0, sy, 0.0, 46.0, 46.0, 6.0)
        bf.box("bench_frame", "dark", 24.0, sy, 46.0, 86.0, 5.0, 6.0)
    bump("benches")


def lantern_post(f, lx, ly, h=300.0):
    """A classic black lantern post with a brass collar; returns its lantern top for a festoon span."""
    f.cyl("lp_base", "dark", lx, ly, -2.0, 40.0, 16.0)
    f.cyl("lp_base", "dark", lx, ly, 40.0, 60.0, 11.0)
    f.cyl("lp_pole", "dark", lx, ly, 58.0, h - 50.0, 6.0)
    f.cyl("lp_collar", "gold", lx, ly, h - 52.0, h - 44.0, 8.0)
    f.box("lp_lantern", "glow", lx, ly, h - 42.0, h + 14.0, 26.0, 26.0)
    f.box("lp_frame", "dark", lx, ly, h - 46.0, h - 42.0, 32.0, 32.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("lp_frame", "dark", lx + sx * 13.5, ly + sy * 13.5, h - 44.0, h + 16.0, 3.0, 3.0)
    f.box("lp_frame", "dark", lx, ly, h + 14.0, h + 18.0, 31.0, 31.0)
    f.cone("lp_cap", "dark", lx, ly, h + 16.0, h + 46.0, 26.0)
    f.cyl("lp_finial", "gold", lx, ly, h + 42.0, h + 52.0, 4.0)
    bump("lantern posts")
    return lx, ly, h + 10.0


def festoon(f, p0, p1, sag=45.0, step=220.0):
    """A sagging wire with warm bulbs between two frame-local points (x, y, z above f.oz)."""
    p0w = f.world(p0[0], p0[1])
    p1w = f.world(p1[0], p1[1])
    z0, z1 = f.oz + p0[2], f.oz + p1[2]
    ln = math.hypot(p1w[0] - p0w[0], p1w[1] - p0w[1])
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((p0w[0] + (p1w[0] - p0w[0]) * t, p0w[1] + (p1w[1] - p0w[1]) * t,
                    z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        f.b.seg("fst_wire", "dark", a, c, 0.5)
    for i, p in enumerate(pts[1:-1]):
        f.b.cyl("fst_holder", "dark", p[0], p[1], p[2] - 2.0, 4.0, 1.5)
        f.b.ell("fst_bulb", "bulb" if i % 3 else "glow", p[0], p[1], p[2] - 9.0, 4.0, 4.0, 5.5)
    bump("festoon spans")


def stool(f, lx, ly, z0, yaw=0.0):
    """A small round tea stool: dark foot and stem, cream cushion top with a brass rim."""
    sf = f.sub(lx, ly, yaw, z0)
    sf.cyl("ts_foot", "dark", 0.0, 0.0, 0.0, 3.0, 16.0)
    sf.cyl("ts_stem", "dark", 0.0, 0.0, 3.0, 40.0, 3.0)
    sf.cyl("ts_rim", "gold", 0.0, 0.0, 40.0, 43.0, 20.0)
    sf.cyl("ts_cushion", "cream", 0.0, 0.0, 43.0, 52.0, 19.0)
    bump("stools")


def hanging_lantern(f, lx, ly, z_hang=462.0):
    """A brass cage lantern hung from the aisle beams: rod, cage bars, glowing core, finial."""
    f.cyl("hl_rod", "dark", lx, ly, z_hang - 82.0, z_hang + 4.0, 2.0)
    f.box("hl_top", "gold", lx, ly, z_hang - 88.0, z_hang - 80.0, 30.0, 30.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("hl_bar", "gold", lx + sx * 12.0, ly + sy * 12.0, z_hang - 122.0, z_hang - 86.0, 3.0, 3.0)
    f.box("hl_glass", "glow", lx, ly, z_hang - 120.0, z_hang - 88.0, 20.0, 20.0)
    f.box("hl_base", "gold", lx, ly, z_hang - 126.0, z_hang - 120.0, 28.0, 28.0)
    f.ell("hl_finial", "gold", lx, ly, z_hang - 130.0, 5.0, 5.0, 5.0)
    bump("hanging lanterns")


# ================================================================== shop stalls and tea kiosks
BAY_XS = (-1600.0, -960.0, -320.0, 320.0, 960.0, 1600.0)
BAY_KINDS = ("spice", "fabric", "brass", "spice", "fabric", "brass")
SPICE_KEYS = ("spice_red", "spice_gold", "spice_green", "cream")
FABRIC_KEYS = ("cream", "sage", "navy", "red")


def spice_shelf(f, rng, bx, sy, shelf_z):
    """Brass bowls with domed spice mounds and small glass jars along one shelf."""
    for k in range(4):
        gx = bx - 210.0 + k * 140.0 + rng.uniform(-8.0, 8.0)
        f.cyl("sp_bowl", "brass", gx, sy, shelf_z, shelf_z + 12.0, 20.0)
        f.ell("sp_mound", rng.choice(SPICE_KEYS), gx, sy, shelf_z + 14.0, 15.0, 15.0, 9.0)
    for k in range(3):
        gx = bx - 140.0 + k * 140.0 + rng.uniform(-8.0, 8.0)
        f.cyl("sp_jar", "glass", gx, sy + 12.0, shelf_z, shelf_z + 22.0, 6.0)
        f.cyl("sp_jar_lid", "gold", gx, sy + 12.0, shelf_z + 22.0, shelf_z + 26.0, 6.5)
    bump("spice shelves")


def fabric_shelf(f, rng, bx, sy, shelf_z, bolts):
    """Folded cloth stacks in varied colours, and rolled cloth bolts on the top shelf."""
    for k in range(4):
        gx = bx - 195.0 + k * 130.0
        for layer in range(3):
            f.boxc("fb_fold", rng.choice(FABRIC_KEYS), gx, sy, shelf_z + 7.0 + layer * 14.0,
                   92.0, 52.0, 13.0, yaw=rng.uniform(-4.0, 4.0))
    if bolts:
        for k in range(3):
            gx = bx - 160.0 + k * 160.0
            f.rod("fb_bolt", rng.choice(FABRIC_KEYS), gx, sy, shelf_z + 42.0, 120.0, 10.0,
                  yaw=0.0, pitch=90.0)
            f.cyl("fb_bolt_end", "gold", gx - 62.0, sy, shelf_z + 36.0, shelf_z + 48.0, 10.5)
    bump("fabric shelves")


def brass_shelf(f, rng, bx, sy, shelf_z):
    """Rows of small brass and gold pots, cups and bowls."""
    for k in range(5):
        gx = bx - 220.0 + k * 110.0 + rng.uniform(-6.0, 6.0)
        f.cyl("bw_pot", "brass", gx, sy, shelf_z, shelf_z + 20.0, 12.0)
        f.ell("bw_lid", "gold", gx, sy, shelf_z + 22.0, 12.0, 12.0, 6.0)
        f.cyl("bw_cup", "gold", gx + 44.0, sy + 14.0, shelf_z, shelf_z + 12.0, 6.0)
    bump("brass shelves")


def stall(f, rng, bx, side, kind, name):
    """One shop bay facing the aisle: counter, back shelves with goods, dividers, lit name board."""
    sy = float(side)
    # Counter: dark front, pale stone top with a brass front edge, brass foot rail.
    f.box("st_counter", "dark", bx, sy * 860.0, 0.0, 95.0, 560.0, 120.0)
    f.box("st_top", "pale", bx, sy * 860.0, 95.0, 105.0, 600.0, 160.0)
    f.box("st_trim", "gold", bx, sy * 782.0, 93.0, 103.0, 600.0, 8.0)
    f.rod("st_rail", "brass", bx, sy * 748.0, 25.0, 560.0, 3.0, yaw=0.0, pitch=90.0)
    for ex in (-240.0, 0.0, 240.0):
        f.cyl("st_rail_post", "dark", bx + ex, sy * 748.0, 0.0, 25.0, 2.5)
    # Back shelf unit: dark uprights, three shelves, goods by kind.
    for ex in (-270.0, 270.0):
        f.box("st_upright", "dark", bx + ex, sy * 1240.0, 0.0, 220.0, 12.0, 44.0)
    f.box("st_cornice", "gold", bx, sy * 1240.0, 218.0, 230.0, 560.0, 50.0)
    for i, shelf_z in enumerate((70.0, 130.0, 190.0)):
        f.box("st_shelf", "dark", bx, sy * 1240.0, shelf_z, shelf_z + 6.0, 540.0, 60.0)
        if kind == "spice":
            spice_shelf(f, rng, bx, sy * 1240.0, shelf_z + 6.0)
        elif kind == "fabric":
            fabric_shelf(f, rng, bx, sy * 1240.0, shelf_z + 6.0, bolts=(i == 2))
        else:
            brass_shelf(f, rng, bx, sy * 1240.0, shelf_z + 6.0)
    # Divider on the bay's west edge (the east edge is the next bay's west edge, except at the ends).
    f.box("st_divider", "dark", bx - 320.0, sy * 1060.0, 0.0, 240.0, 8.0, 500.0)
    f.cyl("st_divider_cap", "gold", bx - 320.0, sy * 1060.0, 238.0, 248.0, 7.0)
    # Name board on posts above the counter, text facing the aisle.
    for ex in (-260.0, 260.0):
        f.box("st_post", "dark", bx + ex, sy * 950.0, 0.0, 254.0, 10.0, 10.0)
    f.box("st_board", "dark", bx, sy * 950.0, 250.0, 340.0, 560.0, 10.0)
    f.box("st_board_top", "gold", bx, sy * 950.0, 332.0, 340.0, 570.0, 16.0)
    f.box("st_board_bot", "gold", bx, sy * 950.0, 250.0, 258.0, 570.0, 16.0)
    f.box("st_board_glow", "glow", bx, sy * 944.0, 258.0, 264.0, 540.0, 2.0)
    f.text("stall_sign", name, bx, sy * 938.0, 299.0, 44.0, GOLD_TEXT, yaw=-90.0 * sy)
    bump("stalls")


def samovar(f, lx, ly, z0):
    """A brass samovar with a teapot on top and a tray of tea glasses beside it."""
    f.cyl("sm_tray", "brass", lx + 60.0, ly, z0, z0 + 4.0, 30.0)
    for k in range(5):
        a = k * 72.0
        gx, gy = lx + 60.0 + 18.0 * math.cos(math.radians(a)), ly + 18.0 * math.sin(math.radians(a))
        f.cyl("sm_glass", "glass", gx, gy, z0 + 4.0, z0 + 14.0, 3.5)
    f.cyl("sm_base", "brass", lx - 40.0, ly, z0, z0 + 8.0, 20.0)
    f.ell("sm_body", "brass", lx - 40.0, ly, z0 + 24.0, 17.0, 17.0, 17.0)
    f.cyl("sm_neck", "brass", lx - 40.0, ly, z0 + 38.0, z0 + 46.0, 7.0)
    f.cone("sm_lid", "gold", lx - 40.0, ly, z0 + 46.0, z0 + 54.0, 8.0)
    f.cyl("sm_tap", "gold", lx - 40.0, ly - 20.0, z0 + 18.0, z0 + 24.0, 3.0)
    bump("samovars")


def tea_kiosk(f, rng, lx):
    """An aisle tea kiosk: rug with a gold border, samovar table, stools, canopy and TEA sign."""
    kf = f.sub(lx, 0.0)
    kf.box("tk_rug", "navy", 0.0, 0.0, 0.0, 5.0, 420.0, 320.0)
    kf.box("tk_rug_mid", "red", 0.0, 0.0, 5.0, 7.5, 360.0, 260.0)
    kf.box("tk_rug_in", "cream", 0.0, 0.0, 7.5, 9.5, 300.0, 200.0)
    for sx in (-1.0, 1.0):
        for syy in (-1.0, 1.0):
            kf.box("tk_post", "dark", sx * 190.0, syy * 140.0, 9.5, 260.0, 10.0, 10.0)
            kf.cyl("tk_post_cap", "gold", sx * 190.0, syy * 140.0, 260.0, 268.0, 7.0)
    kf.box("tk_canopy", "dark", 0.0, 0.0, 260.0, 274.0, 440.0, 340.0)
    kf.box("tk_fascia", "gold", 0.0, 0.0, 274.0, 288.0, 448.0, 348.0)
    kf.cone("tk_finial", "gold", 0.0, 0.0, 288.0, 330.0, 26.0)
    kf.box("tk_glow", "glow", 0.0, 0.0, 240.0, 258.0, 60.0, 60.0)
    kf.cyl("tk_drop", "dark", 0.0, 0.0, 258.0, 262.0, 2.5)
    kf.cyl("tk_table_stem", "dark", 0.0, 0.0, 9.5, 62.0, 5.0)
    kf.cyl("tk_table_top", "brass", 0.0, 0.0, 62.0, 68.0, 46.0)
    samovar(kf, -100.0, 0.0, 68.0)
    for sx, syy in ((-150.0, -110.0), (150.0, -110.0), (-150.0, 110.0), (150.0, 110.0)):
        stool(kf, sx, syy, 9.5)
    kf.box("tk_sign", "dark", 0.0, 0.0, 196.0, 240.0, 130.0, 4.0)
    kf.box("tk_sign_trim", "gold", 0.0, 0.0, 236.0, 242.0, 136.0, 8.0)
    kf.text("tea_sign", "TEA", 0.0, 3.0, 218.0, 40.0, GOLD_TEXT, yaw=90.0)
    kf.text("tea_sign", "TEA", 0.0, -3.0, 218.0, 40.0, GOLD_TEXT, yaw=-90.0)
    bump("tea kiosks")


# ================================================================== the covered hall
def colonnade(f):
    """Two colonnades of pale stone piers with gold collars and capitals, carrying the roof beams."""
    for side in (-1.0, 1.0):
        for k in range(12):
            lx = -2200.0 + k * 400.0
            f.box("col_plinth", "stone", lx, side * 650.0, 0.0, 70.0, 130.0, 130.0)
            f.box("col_shaft", "pale", lx, side * 650.0, 68.0, 430.0, 84.0, 84.0)
            f.box("col_collar", "gold", lx, side * 650.0, 426.0, 442.0, 104.0, 104.0)
            f.box("col_capital", "gold", lx, side * 650.0, 438.0, 462.0, 112.0, 112.0)
    bump("colonnade piers")


def roof(f):
    """Dark panel roof with proud gold fascia, transverse beams, a glass skylight and gold flashing."""
    for side in (-1.0, 1.0):
        f.box("roof_beam", "dark", 0.0, side * 650.0, 463.0, 522.0, 4600.0, 110.0)
        f.box("roof_fascia", "gold", 0.0, side * 650.0, 470.0, 510.0, 4610.0, 118.0)
    for k in range(6):
        lx = -2000.0 + k * 800.0
        f.box("roof_cross", "dark", lx, 0.0, 462.0, 520.0, 100.0, 1520.0)
        f.box("roof_cross_cap", "gold", lx, 0.0, 508.0, 516.0, 108.0, 1530.0)
    for side in (-1.0, 1.0):
        f.box("roof_panel", "dark", 0.0, side * 800.0, 518.0, 532.0, 4600.0, 1300.0)
        f.box("roof_edge", "gold", 0.0, side * 1444.0, 512.0, 560.0, 4610.0, 12.0)
        f.box("roof_flash", "gold", 0.0, side * 145.0, 530.0, 535.0, 4600.0, 30.0)
    f.box("roof_skylight", "glass", 0.0, 0.0, 533.0, 547.0, 4600.0, 260.0)
    for k in range(12):
        lx = -2200.0 + k * 400.0
        f.box("roof_ridge", "gold", lx, 0.0, 545.0, 555.0, 24.0, 280.0)
    f.box("roof_end_n", "dark", 2300.0, 0.0, 463.0, 522.0, 12.0, 1420.0)
    f.box("roof_end_s", "dark", -2300.0, 0.0, 463.0, 522.0, 12.0, 1420.0)
    bump("roof")


def portal(f, lx_end, name):
    """A gold-trimmed entry portal: two pylons, a spanning beam, a hanging double-sided name blade."""
    for side in (-1.0, 1.0):
        f.box("por_pylon", "stone", lx_end, side * 950.0, 0.0, 600.0, 150.0, 150.0)
        f.box("por_band_lo", "gold", lx_end, side * 950.0, 200.0, 214.0, 158.0, 158.0)
        f.box("por_band_hi", "gold", lx_end, side * 950.0, 540.0, 556.0, 158.0, 158.0)
        f.cone("por_cap", "gold", lx_end, side * 950.0, 600.0, 690.0, 110.0)
        f.box("por_lamp", "glow", lx_end, side * 950.0, 440.0, 480.0, 40.0, 40.0)
    f.box("por_beam", "dark", lx_end, 0.0, 600.0, 660.0, 180.0, 2120.0)
    f.box("por_fascia", "gold", lx_end, 0.0, 606.0, 654.0, 190.0, 2130.0)
    f.box("por_glow", "glow", lx_end, 0.0, 592.0, 599.0, 170.0, 1900.0)
    for side in (-1.0, 1.0):
        f.cyl("por_hanger", "dark", lx_end, side * 120.0, 540.0, 604.0, 2.5)
    f.box("por_blade", "dark", lx_end, 0.0, 420.0, 540.0, 12.0, 420.0)
    f.box("por_blade_trim", "gold", lx_end, 0.0, 532.0, 542.0, 16.0, 430.0)
    f.text("portal_sign", name, lx_end - 8.0, 0.0, 480.0, 64.0, GOLD_TEXT, yaw=180.0)
    f.text("portal_sign", name, lx_end + 8.0, 0.0, 480.0, 64.0, GOLD_TEXT, yaw=0.0)
    bump("portals")


def slab(b, label, mk, x0, x1, y0, y1, z0, z1):
    """An axis-aligned box from its two corners (Batch.box takes a centre and sizes)."""
    b.box(label, mk, (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0,
          x1 - x0, y1 - y0, z1 - z0)


def pad(b, cx, cy, gz, zbase, hw, hd):
    """Paved pad with a stone apron and a kerb ring. Returns the pad top."""
    gx, gd = hw + 250.0, hd + 250.0
    for (x0, x1, y0, y1) in ((cx - gx, cx + gx, cy + hd + 30.0, cy + gd),
                            (cx - gx, cx + gx, cy - gd, cy - hd - 30.0),
                            (cx - gx, cx - hw - 30.0, cy - hd - 30.0, cy + hd + 30.0),
                            (cx + hw + 30.0, cx + gx, cy - hd - 30.0, cy + hd + 30.0)):
        slab(b, "apron_soil", "soil", x0, x1, y0, y1, zbase, gz + 4.0)
        slab(b, "apron_stone", "stone", x0, x1, y0, y1, gz + 3.0, gz + 12.0)
    slab(b, "pad_body", "soil", cx - hw, cx + hw, cy - hd, cy + hd, zbase, gz + 8.0)
    slab(b, "pad_bed", "stone", cx - hw, cx + hw, cy - hd, cy + hd, gz + 7.0, gz + 12.0)
    tile = 300.0
    nx = max(1, int(round(2 * hw / tile)))
    ny = max(1, int(round(2 * hd / tile)))
    fx, fy = 2 * hw / nx, 2 * hd / ny
    for ix in range(nx):
        for iy in range(ny):
            tx = cx - hw + (ix + 0.5) * fx
            ty = cy - hd + (iy + 0.5) * fy
            h = (ix * 7 + iy * 13 + ix * iy) % 23
            mk = "pale" if h == 0 else ("cream" if h in (5, 17) else "stone")
            b.box("pad_tile", mk, tx, ty, gz + 12.95, fx - 1.0, fy - 1.0, 1.5)
    for (mx, my, sx, sy) in ((cx, cy + hd + 15.0, 2 * hw + 60.0, 30.0), (cx, cy - hd - 15.0, 2 * hw + 60.0, 30.0),
                            (cx - hw - 15.0, cy, 30.0, 2 * hd), (cx + hw + 15.0, cy, 30.0, 2 * hd)):
        b.box("kerb_base", "stone", mx, my, (zbase + gz + 12.0) / 2.0, sx, sy, gz + 12.0 - zbase)
    for (mx, my, sx, sy) in ((cx, cy + hd + 17.0, 2 * hw + 64.0, 34.0), (cx, cy - hd - 17.0, 2 * hw + 64.0, 34.0),
                            (cx - hw - 17.0, cy, 34.0, 2 * hd), (cx + hw + 17.0, cy, 34.0, 2 * hd)):
        b.box("kerb_cap", "stone", mx, my, gz + 15.0, sx, sy, 6.0)
    return gz + 13.7


def build_arcade(b, cx, cy, pz, yaw, arcade_name, stall_names, rng):
    """The whole arcade on its pad (centre cx, cy, pad top pz, turned yaw)."""
    f = Frame(b, cx, cy, pz, yaw)
    colonnade(f)
    roof(f)
    portal(f, 2300.0, arcade_name)
    portal(f, -2300.0, arcade_name)
    for lx in (-2000.0, -1200.0, -400.0, 400.0, 1200.0, 2000.0):
        hanging_lantern(f, lx, 0.0)
    for i, bx in enumerate(BAY_XS):
        for side in (-1, 1):
            stall(f, rng, bx, side, BAY_KINDS[i], stall_names.pop())
    for side in (-1.0, 1.0):
        f.box("st_divider", "dark", 1920.0, side * 1060.0, 0.0, 240.0, 8.0, 500.0)
        f.cyl("st_divider_cap", "gold", 1920.0, side * 1060.0, 238.0, 248.0, 7.0)
    tea_kiosk(f, rng, -1100.0)
    tea_kiosk(f, rng, 1100.0)
    for lx in (-1500.0, -500.0, 500.0, 1500.0):
        bench(f, lx, 380.0, 90.0)
        bench(f, lx, -380.0, -90.0)
    for lx0, lx1 in ((-2200.0, 0.0), (0.0, 2200.0)):
        for ly in (-400.0, 400.0):
            festoon(f, (lx0, ly, 430.0), (lx1, ly, 430.0))
    for (px, py) in ((-2400.0, 1400.0), (2400.0, 1400.0), (-2400.0, -1400.0), (2400.0, -1400.0)):
        planter(f, rng, px, py, 0.0, width=150.0)
    for side in (-1.0, 1.0):
        for ex in (2450.0, -2450.0):
            planter(f, rng, ex, side * 300.0, 0.0, width=120.0)
    for lx in (-1800.0, 0.0, 1800.0):
        f.light("aisle", lx, 0.0, 420.0, 60.0, 1200.0)
    bump("arcades")


# ================================================================== siting and run
def try_block(b, clear, block, district, arcade_name, stall_names, rng):
    """Try a clear, flat site in the block (several offsets and both turns). Returns the centre or None."""
    x0, x1, y0, y1 = OP.block(block)
    cx0, cy0 = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    w0, d0 = 2.0 * SITE_HW, 2.0 * SITE_HD
    for ox, oy, yaw in ((0.0, 0.0, 0.0), (-800.0, 0.0, 90.0), (800.0, 0.0, 90.0),
                       (0.0, -800.0, 0.0), (0.0, 800.0, 0.0), (-800.0, -800.0, 90.0),
                       (800.0, 800.0, 90.0)):
        cx, cy = cx0 + ox, cy0 + oy
        w, d = (w0, d0) if yaw % 180.0 == 0.0 else (d0, w0)
        xa, xb, ya, yb = cx - w / 2.0, cx + w / 2.0, cy - d / 2.0, cy + d / 2.0
        if not in_block(block, xa, xb, ya, yb):
            continue
        pts = [(xa, ya), (xb, ya), (xa, yb), (xb, yb), (cx, cy), (cx, ya), (cx, yb), (xa, cy), (xb, cy)]
        zs = []
        for (qx, qy) in pts:
            if RWK is not None and RWK.rw_keepout(qx, qy):
                zs = None
                break
            z = land(clear, qx, qy)
            if z is None:
                zs = None
                break
            zs.append(z)
        if zs is None:
            log("skip %s (%s) at (%.0f, %.0f): no land (water, nothing under it, or River Walk keep-out)"
                % (block, district, cx, cy))
            continue
        if max(zs) - min(zs) > FLAT_TOL:
            log("skip %s (%s) at (%.0f, %.0f): ground varies %.0f cm"
                % (block, district, cx, cy, max(zs) - min(zs)))
            continue
        gz, zbase = max(zs), min(zs) - 40.0
        top = gz + HALL_TOP + 140.0
        if not clear.is_clear(xa, xb, ya, yb, zbase, top, margin=10.0,
                              what="arcade %s (%s) at (%.0f, %.0f)" % (block, district, cx, cy)):
            continue
        hw, hd = (PAD_HW, PAD_HD) if yaw % 180.0 == 0.0 else (PAD_HD, PAD_HW)
        local = Batch()
        snap = dict(COUNT)
        try:
            pz = pad(local, cx, cy, gz, zbase, hw, hd)
            build_arcade(local, cx, cy, pz, yaw, arcade_name, stall_names, rng)
        except Exception as e:  # noqa: BLE001
            COUNT.clear()
            COUNT.update(snap)
            log("arcade FAILED on %s (%s), nothing from it kept: %s\n%s"
                % (block, district, e, traceback.format_exc()[-1200:]))
            continue
        clear.claim(xa, xb, ya, yb, zbase, top)
        b.merge(local)
        log("built '%s' on %s (%s) at (%.0f, %.0f) yaw %.0f (pad %.0f, ground %.0f, base %.0f)"
            % (arcade_name, block, district, cx, cy, yaw, pz, gz, zbase))
        return cx, cy
    return None


def run():
    build_materials()             # own materials first: creating them touches no actor
    for path, what in ((CUBE, "cube"), (CYL, "cylinder"), (SPHERE, "sphere"), (CONE, "cone")):
        if not eal.does_asset_exist(path) or unreal.load_asset(path) is None:
            raise RuntimeError("missing engine shape %s on main (RULES.md checklist item 8): %s" % (what, path))
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log("removed %d old %s* actors (no other actor touched)" % (len(gone), P))

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    arcade_names = Names(ARCADE_NAMES, ARCADE_STEMS, ARCADE_TAILS, "pgsa2x")
    stall_names = Names(STALL_NAMES, STALL_STEMS, STALL_TAILS, "pgsa2x-stalls")
    built = []
    for district in DISTRICT_ORDER:
        if len(built) >= MAX_ARCADES:
            break
        try:
            blocks = DP.theme_blocks(district)
        except Exception as e:  # noqa: BLE001
            log("skip district %s: %s" % (district, e))
            SKIPPED.append("%s (no blocks)" % district)
            continue
        placed = False
        for block in sorted(blocks, key=OP.seed):
            rng = random.Random(OP.seed(P + block))
            name = arcade_names.pop()
            try:
                at = try_block(batch, clear, block, district, name, stall_names, rng)
            except Exception as e:  # noqa: BLE001
                log("FAILED site hunt on %s (%s): %s\n%s"
                    % (block, district, e, traceback.format_exc()[-1200:]))
                SKIPPED.append("%s (%s, error)" % (block, district))
                continue
            if at is not None:
                built.append((district, block, name, at[0], at[1]))
                placed = True
                break
        if not placed:
            SKIPPED.append("%s (nothing fitted)" % district)
            log("%s: no block had room for a gold arcade" % district)
    batch.flush()
    log("arcades built: %d/%d " % (len(built), MAX_ARCADES) +
        (", ".join("'%s' on %s (%s)" % (n, b, d) for d, b, n, _, _ in built) or "none"))
    log("placed: " + (", ".join("%s %s" % (k, v) for k, v in sorted(COUNT.items())) or "nothing"))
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
