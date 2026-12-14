"""par_cigar_lounges_uptown_v2 (job 1071): Uptown cigar lounges with humidor walls and sidewalk terraces.

SWARM.md job row 1071, word for word:
"| 1071 | `par_cigar_lounges_uptown_v2` | Uptown cigar lounges (requeued): leather-and-walnut lounges with humidor walls and a sidewalk terrace | `pcl3x_` | `City/Paradise/CigarLoungesUptown2` |  | open |"

The governing text (copied from RULES.md / SWARM.md Dec 11-14, kept word for word where it binds):
- RULES.md, "City build-out rules (Dec 11, jobs 24-33)": "Additions only. Never replace, move, hide or delete
  anything already built... The only actors you destroy are your own prefix's, at the start of your run."
  "Check every spot first. Import `unreal/Scripts/city_clear.py`, make one `Clearance(own_prefix=P, log=log)`
  at the start, and call `is_clear(...)` before you place each piece (or each group). If it isn't clear, skip
  it and log what was in the way. After you place something big, `claim(...)` its box. Stand things on
  `clear.ground(x, y)`, never on a guessed height." "Stay in your job's places (the "Where" line in
  `SWARM.md`)." "Scripts only, one shared checkout... Don't add big files... build from engine shapes and
  the existing materials."
- SWARM.md top (Dec 13, utopia): "We need to remember this needs to be utopia. Tons of places to hang out like
  clubs, bars, pubs, lounges rooftop views (like Athens!)... all loaded with places to hang out and enjoy the
  ambiance of that place while talking to others." So: add places to sit and talk, never tear out.
- SWARM.md, Uptown (job 35, out_north.py, onorx_): luxury towers over a street wall of white and cream
  classical stone buildings with striped awnings over lit boutiques and cafes. This job adds freestanding
  leather-and-walnut cigar lounges into the forecourt band only, at block corners and face spots near
  corners, and never touches a facade, awning or window of job 35's buildings (the par_streetside_bistros_uptown
  pattern): every wall, post and sign stands on the lounge's own paving inside its own claimed footprint.

What it builds (label prefix pcl3x_, folder City/Paradise/CigarLoungesUptown2; engine shapes only, its own
materials made in /Game/City/Paradise/CigarLoungesUptown2 plus one existing glass fallback, no people, no
real brands, invented names only, nothing saved):
Uptown is the twelve outskirts_plan "north" blocks A-D x N3-N5 (district_plan.theme_blocks("uptown")),
already built by out_north.py (onorx_), dressed by out_roads.py (job 34) and hang_uptown.py (hupx_). This
script finds corner spots at run time with city_clear.Clearance and adds, inside those blocks' forecourts
only, up to eight cigar lounges (at most one per block). Each lounge is a 14 m x 10 m dressed terrace turned
diagonally toward its block corner (face-near-corner fallbacks are turned square to their street):
- dressed paving: a structural stone slab reaching past the lowest ground sample, with individual 1 m
  paver flags on top (2 cm joints, tops staggered so nothing flickers);
- a low walnut lounge hall at the back: a panelled walnut back wall with brass inlay strips and a lit
  fascia carrying the lounge's invented name, walnut side cheeks, and a dark roof slab on black steel
  posts over the front half (an open pergola canopy, not a closed room);
- a glass-fronted humidor wall against the back wall: a charcoal carcass, warm glow backing, steel shelves
  with rows of cigars, walnut boxes with brass bands and cream labels, and a steel humidifier cabinet;
- oxblood leather club chairs in facing pairs round walnut low tables (with a cigar ashtray, glasses and a
  candle glow on each top), side tables with low lamps, and a small walnut bar counter with a brass foot
  rail, stools, and a back-lit bottle shelf;
- a sidewalk terrace in front: more leather chair pairs, a stone fire pit with an ember bed, planters,
  festoon spans on black posts, a lit blade sign on the entry walk, and bollards at the paving edge.
Every footprint is checked with is_clear() (and kept inside its own block, at least 60 cm inside the block
line so job 34's sidewalk and base course stay clear), stands on clear.ground() samples (the paving top
sits 2 cm above the highest sample, ground spread over 60 cm is skipped), and is claimed after. A spot
that is blocked, steep or has no ground is skipped and logged; if nothing fits, the district logs that
and ends cleanly.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with pcl3x_, and nothing else.
  It hides nothing and never moves, rotates, rescales, re-materials or edits any other job's actor.
- Materials are its own, made in /Game/City/Paradise/CigarLoungesUptown2 (one existing glass asset reused
  with an own-made fallback, so a missing asset never stops the run). No people, no real brands.
- Repeated parts are instanced: one InstancedStaticMeshComponent actor per part, mesh and material.
  Real point lights are few (one per lounge) and cast no shadows; bulbs, glow and glass are emissive.

Run in the live editor (PC session only, after jobs 34 out_roads and 35 out_north):
    py "Scripts/par_cigar_lounges_uptown_v2.py"
Log: par_cigar_lounges_uptown_v2.txt next to this script. Safe to re-run: it destroys every pcl3x_ actor first.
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
import outskirts_plan as OP  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary

P = "pcl3x_"
FOLDER = "City/Paradise/CigarLoungesUptown2"
ASSETS = "/Game/City/Paradise/CigarLoungesUptown2"
THEME = "uptown"

GLASS_PATH = "/Game/City/Storefronts/MI/MI_SF_Glass"

LOUNGE_NAMES = ["The Velvet Humidor", "Ash & Oak", "Cinder & Rye", "The Walnut Cellar",
                "Smoke & Leather", "The Gilded Cinder", "Ember & Hide", "The Nightcap Room",
                "Cinder Hall", "The Marlowe Lounge", "Sable & Smoke", "The Wren Humidor"]
SIGN_SUFFIX = ["CIGAR LOUNGE", "HUMIDOR & BAR", "CIGARS · COGNAC"]

LOG = []
COUNT = {}
SKIPPED = []
M = {}
SEQ = {"text": 0, "light": 0}
BLOCKS_INFO = {}

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

PAD_W, PAD_D = 1400.0, 1000.0   # dressed terrace (lx along the frontage, ly toward the street)
MAX_LOUNGES = 8
PER_BLOCK = 1
MAX_SLOPE = 60.0
MAX_LIGHTS = 16


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


# ------------------------------------------------------------------ own materials
def make_mat(name, rgb, rough=0.5, metal=0.0, emit=None):
    path = "%s/%s" % (ASSETS, name)
    m = unreal.load_asset(path) if eal.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError("could not create material %s" % path)
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log("note: %s ISM flag not set (%s)" % (name, e))
    col = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    col.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 150)
    r.set_editor_property("r", float(rough))
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mt = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 250)
    mt.set_editor_property("r", float(metal))
    mel.connect_material_property(mt, "", MP.MP_METALLIC)
    if emit:
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 350)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * emit, rgb[1] * emit, rgb[2] * emit, 1.0))
        mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def build_materials():
    mats = {
        "walnut": make_mat("M_Pcl3x_Walnut", (0.23, 0.12, 0.06), 0.55, 0.0),
        "walnut_dark": make_mat("M_Pcl3x_WalnutDark", (0.13, 0.07, 0.04), 0.60, 0.0),
        "leather": make_mat("M_Pcl3x_Leather", (0.35, 0.12, 0.08), 0.70, 0.0),
        "leather_dark": make_mat("M_Pcl3x_LeatherDark", (0.20, 0.08, 0.05), 0.75, 0.0),
        "brass": make_mat("M_Pcl3x_Brass", (0.55, 0.38, 0.16), 0.35, 0.9),
        "black": make_mat("M_Pcl3x_Black", (0.030, 0.032, 0.036), 0.45, 0.7),
        "steel": make_mat("M_Pcl3x_Steel", (0.52, 0.54, 0.56), 0.35, 0.9),
        "paving": make_mat("M_Pcl3x_Paving", (0.55, 0.53, 0.50), 0.90, 0.0),
        "stone_dark": make_mat("M_Pcl3x_StoneDark", (0.16, 0.16, 0.17), 0.70, 0.0),
        "cream": make_mat("M_Pcl3x_Cream", (0.80, 0.75, 0.66), 0.95, 0.0),
        "leaf": make_mat("M_Pcl3x_Leaf", (0.10, 0.26, 0.09), 0.90, 0.0),
        "soil": make_mat("M_Pcl3x_Soil", (0.040, 0.038, 0.036), 0.95, 0.0),
        "charcoal": make_mat("M_Pcl3x_Charcoal", (0.05, 0.05, 0.055), 0.80, 0.0),
        "cigar": make_mat("M_Pcl3x_Cigar", (0.30, 0.16, 0.08), 0.80, 0.0),
        "label": make_mat("M_Pcl3x_Label", (0.85, 0.80, 0.68), 0.90, 0.0),
        "glow": make_mat("M_Pcl3x_GlowWarm", (1.0, 0.62, 0.28), 0.5, 0.0, emit=6.0),
        "bulb": make_mat("M_Pcl3x_BulbWarm", (1.0, 0.75, 0.45), 0.6, 0.0, emit=4.0),
        "amber": make_mat("M_Pcl3x_Amber", (0.90, 0.45, 0.15), 0.4, 0.0, emit=1.2),
        "counter_glow": make_mat("M_Pcl3x_CounterGlow", (1.0, 0.55, 0.22), 0.5, 0.0, emit=2.5),
    }
    if eal.does_asset_exist(GLASS_PATH) and unreal.load_asset(GLASS_PATH) is not None:
        mats["glass"] = unreal.load_asset(GLASS_PATH)
        log("glass: existing %s" % GLASS_PATH)
    else:
        mats["glass"] = make_mat("M_Pcl3x_Glass", (0.35, 0.42, 0.48), 0.1, 0.0)
        log("glass: existing missing, own dark glass made instead")
    log("materials: %d own materials in %s" % (len(mats), ASSETS))
    return mats


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM, or PIE aborts
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:     # Map Check: ISM use flagged on the base material
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log("note: ISM usage not flagged on %s: %s" % (base.get_name(), e))
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glow", "bulb", "amber", "glass", "counter")


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights that go with them.
    flush() makes one ISM actor per queue. A lounge builds into its own Batch, merged only if it succeeds."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in M:
            raise KeyError("material key %r is not in M" % mk)
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        """A cylinder centred on x, y, z, its axis along local z before the turn."""
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def seg(self, label, mk, p0, p1, r):
        """A z-up cylinder mesh stretched from world point p0 to world point p1."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1e-6 or r < 0.2:
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self._put(label, CYL, mk, xform((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0,
                                        yaw, pitch, 0.0, r / 50.0, r / 50.0, ln / 100.0))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def count(self):
        return sum(len(ts) for ts in self.q.values())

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
        log("instanced %d pieces in %d actors; %d signs; %d lights" % (n, len(self.q), len(self.texts),
                                                                       len(self.lights)))
        self.q, self.texts, self.lights = {}, [], []
        return n


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (its front is local +x)."""
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", text)
    except Exception:  # noqa: BLE001
        c.set_text(text)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log("text alignment not set for %s: %s" % (label, e))
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
        log("light cap reached (%d): %s is emissive only" % (MAX_LIGHTS, label))
        return
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + "%s_%d" % (label, SEQ["light"]))
    SEQ["light"] += 1
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward (toward the street), ly left, z up from oz. Parts take z0..z1 unless *c."""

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
        """A frame at a local spot, turned yaw degrees more."""
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def in_block(block, x0, x1, y0, y1, keep=60.0):
    """True when the box is inside its own Uptown block, `keep` cm inside the block line (never in a
    street, a sidewalk or another district)."""
    r = BLOCKS_INFO.get(block)
    return (r is not None and x0 >= r[0] + keep and x1 <= r[1] - keep
            and y0 >= r[2] + keep and y1 <= r[3] - keep)


def sample_deck(clear, cx, cy, w, d, yaw, what, max_slope=MAX_SLOPE):
    """Deck top z for a w x d footprint at (cx, cy) turned yaw: 2 cm above the highest of five ground
    samples (centre + inset corners), or None (logged) when a sample has no ground or the ground varies
    by more than max_slope. The caller checks and claims the box."""
    zs = []
    for lx, ly in ((0.0, 0.0), (-w / 2.0 + 40.0, -d / 2.0 + 40.0), (w / 2.0 - 40.0, -d / 2.0 + 40.0),
                   (w / 2.0 - 40.0, d / 2.0 - 40.0), (-w / 2.0 + 40.0, d / 2.0 - 40.0)):
        x, y = rel(cx, cy, yaw, lx, ly)
        z = clear.ground(x, y)
        if z is None:
            log("skip %s: no ground" % what)
            return None
        zs.append(z)
    span = max(zs) - min(zs)
    if span > max_slope:
        log("skip %s: ground varies %.0f cm" % (what, span))
        return None
    return max(zs) + 2.0, min(zs)


def deck_box(clear, block, cx, cy, w, d, yaw, h, what, margin=10.0):
    """(deck_top, ground_low) for a checked, claimed footprint w x d x h at (cx, cy), or None (logged).
    The box starts 20 cm under the lowest sampled ground so the stone skirt slab is inside it."""
    s = sample_deck(clear, cx, cy, w, d, yaw, what)
    if s is None:
        return None
    top, low = s
    x0, x1, y0, y1 = rect_bounds(cx, cy, w, d, yaw)
    if not in_block(block, x0, x1, y0, y1):
        log("skip %s: outside block %s" % (what, block))
        return None
    if not clear.is_clear(x0, x1, y0, y1, low - 20.0, top + h, margin=margin, what=what):
        return None
    clear.claim(x0, x1, y0, y1, low - 20.0, top + h)
    return top, low


def laid_flags(f, w, d, mk="paving", flag=100.0, joint=2.0):
    """Individual 1 m dressing flags over a structural slab, in frame f (origin at the footprint centre,
    oz at the flag top). Each flag overlaps the slab 0.5 cm, so no two tops share a height (no flicker);
    the visible 2 cm joint shows the slab beneath. Flags butt edge to edge in plan."""
    nx = max(1, int(round(w / flag)))
    ny = max(1, int(round(d / flag)))
    fx, fy = w / nx, d / ny
    for i in range(nx):
        for j in range(ny):
            lx = -w / 2.0 + fx * (i + 0.5)
            ly = -d / 2.0 + fy * (j + 0.5)
            f.box("flag", mk, lx, ly, -3.5, 0.5, fx - joint, fy - joint)
    bump("paving flags", nx * ny)


def dress_slab(f, w, d, low_rel):
    """The structural stone slab under the flags, reaching down past the lowest sampled ground (low_rel
    is relative to the flag top), so its stone face closes the low side. Nothing floats."""
    f.box("deck_slab", "stone_dark", 0.0, 0.0, low_rel - 20.0, -3.0, w, d)


# ------------------------------------------------------------------ small pieces (in a Frame, z from oz)
def club_chair(ff, facing=0.0):
    """An oxblood leather club chair facing local +x of its frame (turn `facing` to aim it): a deep
    leather seat with a cushion seated 0.5 cm into it, a rolled back and rolled arms, a walnut plinth
    base, and brass studs along the arm fronts."""
    cf = ff.sub(0.0, 0.0, facing)
    cf.box("chair_plinth", "walnut_dark", 0.0, 0.0, 0.0, 10.0, 66.0, 66.0)
    cf.box("chair_seat", "leather", 2.0, 0.0, 10.0, 44.0, 56.0, 56.0)
    cf.box("chair_cushion", "leather_dark", 4.0, 0.0, 43.5, 54.0, 48.0, 48.0)  # 0.5 into the seat
    cf.box("chair_back", "leather", -30.0, 0.0, 40.0, 96.0, 12.0, 62.0)
    cf.cyl("chair_roll", "leather_dark", -30.0, 0.0, 96.0, 104.0, 7.0, ry=31.0)
    for sy in (-31.0, 31.0):
        cf.box("chair_arm", "leather", 2.0, sy, 40.0, 72.0, 56.0, 10.0)
        cf.cyl("chair_armroll", "leather_dark", 2.0, sy, 72.0, 80.0, 6.0, ry=28.0)
        for dx in (-18.0, -2.0, 14.0):
            cf.ell("chair_stud", "brass", 30.5, sy + (5.0 if sy > 0 else -5.0), 56.0, 1.6, 1.6, 1.6)
    bump("club chairs")


def low_table(ff, rng):
    """A walnut low table: a slab top with a brass edge, a pedestal running into the top, a weighted
    foot, a glass ashtray, two glasses and a candle glow on the top."""
    ff.box("table_foot", "black", 0.0, 0.0, 0.0, 3.0, 60.0, 40.0)
    ff.box("table_ped", "walnut_dark", 0.0, 0.0, 3.0, 36.0, 10.0, 10.0)
    ff.box("table_edge", "brass", 0.0, 0.0, 36.0, 38.5, 92.0, 62.0)
    ff.box("table_top", "walnut", 0.0, 0.0, 38.0, 42.0, 90.0, 60.0)
    ff.cyl("table_ashtray", "glass", -22.0, -12.0, 42.0, 46.0, 7.0)
    ff.cyl("table_glass", "amber", 18.0, 14.0, 42.0, 52.0, 3.5)
    ff.cyl("table_glass", "amber", 24.0, 6.0, 42.0, 51.0, 3.5)
    ff.cyl("table_candle", "cream", 0.0, -18.0, 42.0, 50.0, 2.5)
    ff.ell("table_flame", "glow", 0.0, -18.0, 52.0, 2.0, 2.0, 3.0)
    bump("low tables")


def chair_pair(f, lx, ly, yaw, rng):
    """Two club chairs facing each other across a low table."""
    cf = f.sub(lx, ly, yaw)
    club_chair(cf.sub(-75.0, 0.0, 90.0))
    club_chair(cf.sub(75.0, 0.0, -90.0))
    low_table(cf.sub(0.0, 0.0, rng.choice((0.0, 90.0))), rng)
    bump("chair pairs")


def side_lamp(f, lx, ly):
    """A walnut side table with a low lamp: the shade glows warm and the stem runs into the table top."""
    sf = f.sub(lx, ly, 0.0)
    sf.cyl("lamp_tabletop", "walnut", 0.0, 0.0, 46.0, 50.0, 26.0)
    sf.cyl("lamp_ped", "walnut_dark", 0.0, 0.0, 0.0, 46.5, 4.0)  # 0.5 into the top
    sf.cyl("lamp_foot", "black", 0.0, 0.0, 0.0, 3.0, 16.0)
    sf.cyl("lamp_stem", "brass", 0.0, 0.0, 50.0, 78.0, 1.8)
    sf.cyl("lamp_shade", "cream", 0.0, 0.0, 78.0, 98.0, 14.0)
    sf.ell("lamp_glow", "bulb", 0.0, 0.0, 88.0, 10.0, 10.0, 8.0)
    bump("side lamps")


def humidor_wall(f, lx, ly, yaw):
    """A glass-fronted humidor wall: a charcoal carcass with a warm glow backing, four steel shelves
    carrying rows of cigars, walnut boxes with brass bands and cream labels, glass doors with brass
    frames and pulls, and a steel humidifier cabinet beside it."""
    hf = f.sub(lx, ly, yaw)
    hf.box("hum_carcass", "charcoal", 0.0, 0.0, 0.0, 260.0, 26.0, 420.0)
    hf.box("hum_backglow", "counter_glow", 6.0, 0.0, 20.0, 244.0, 3.0, 396.0)
    hf.box("hum_crown", "walnut_dark", 0.0, 0.0, 260.0, 272.0, 34.0, 428.0)
    hf.box("hum_plinth", "walnut_dark", 0.0, 0.0, 0.0, 14.0, 34.0, 428.0)
    for s in range(4):
        z0 = 30.0 + s * 56.0
        hf.box("hum_shelf", "steel", 0.0, 0.0, z0, z0 + 3.0, 22.0, 400.0)
        for i in range(9):
            u = -176.0 + i * 44.0
            if (i + s) % 3 == 2:
                hf.box("hum_box", "walnut", 0.0, u, z0 + 3.0, z0 + 21.0, 20.0, 36.0)
                hf.box("hum_band", "brass", 0.0, u, z0 + 10.0, z0 + 14.0, 21.0, 37.0)
                hf.box("hum_label", "label", 11.0, u, z0 + 6.0, z0 + 18.0, 0.6, 22.0)
            else:
                for k in range(3):
                    hf.rod("hum_cigar", "cigar", -4.0 + k * 4.5, u - 8.0, z0 + 6.0, 19.0, 1.6,
                           yaw=0.0, pitch=90.0)
    for sy in (-204.0, 204.0):
        hf.box("hum_doorframe", "brass", 14.0, sy, 14.0, 260.0, 2.5, 8.0)
    hf.box("hum_doorglass", "glass", 14.0, 0.0, 14.0, 260.0, 1.5, 400.0)
    for sy in (-60.0, 60.0):
        hf.cyl("hum_pull", "brass", 16.0, sy, 110.0, 150.0, 1.5)
    hf.box("hum_unit", "steel", 0.0, 252.0, 0.0, 120.0, 26.0, 76.0)  # beside the carcass, on the plinth line
    hf.box("hum_unitface", "black", 14.0, 252.0, 20.0, 100.0, 1.5, 56.0)
    hf.ell("hum_unitlight", "glow", 15.0, 252.0, 88.0, 1.5, 3.0, 3.0)
    bump("humidor walls")


def bar_counter(f, lx, ly, yaw, rng):
    """A small walnut bar: a counter with a brass foot rail, back-lit bottle shelves behind it, three
    stools with leather tops, and decanters and glasses on the counter."""
    bf = f.sub(lx, ly, yaw)
    bf.box("bar_body", "walnut", 0.0, 0.0, 0.0, 108.0, 60.0, 300.0)
    bf.box("bar_top", "walnut_dark", 0.0, 0.0, 108.0, 113.0, 70.0, 310.0)
    bf.box("bar_rail", "brass", 38.0, 0.0, 22.0, 26.0, 4.0, 280.0)
    for i in range(3):
        u = -90.0 + i * 90.0
        bf.cyl("bar_stoolfoot", "black", 62.0, u, 0.0, 3.0, 18.0)
        bf.cyl("bar_stoolpole", "black", 62.0, u, 3.0, 72.0, 2.5)
        bf.cyl("bar_stoolseat", "leather", 62.0, u, 72.0, 82.0, 19.0)
    bf.box("bar_back", "walnut_dark", -80.0, 0.0, 0.0, 220.0, 24.0, 300.0)
    for s in range(3):
        z0 = 60.0 + s * 52.0
        bf.box("bar_shelf", "steel", -66.0, 0.0, z0, z0 + 3.0, 20.0, 280.0)
        bf.box("bar_shelfglow", "counter_glow", -66.0, 0.0, z0 + 3.0, z0 + 5.0, 18.0, 276.0)
        for i in range(8):
            u = -119.0 + i * 34.0
            bf.cyl("bar_bottle", "amber", -66.0, u, z0 + 5.0, z0 + 29.0, 3.6)
    bf.cyl("bar_decanter", "amber", -10.0, -60.0, 113.0, 133.0, 5.0)
    bf.cyl("bar_decanter", "amber", 8.0, 40.0, 113.0, 131.0, 4.5)
    bf.cyl("bar_glass", "glass", -14.0, 60.0, 113.0, 121.0, 3.0)
    bf.cyl("bar_glass", "glass", 14.0, -20.0, 113.0, 121.0, 3.0)
    bump("bar counters")


def planter(f, lx, ly):
    """A round stone planter with soil, a clipped shrub and a ring of warm-lit blooms."""
    pf = f.sub(lx, ly, 0.0)
    pf.cyl("pl_plinth", "stone_dark", 0.0, 0.0, -2.0, 8.0, 44.0)
    pf.cyl("pl_body", "stone_dark", 0.0, 0.0, 8.0, 62.0, 38.0)
    pf.cyl("pl_lip", "stone_dark", 0.0, 0.0, 62.0, 70.0, 42.0)
    pf.cyl("pl_soil", "soil", 0.0, 0.0, 70.0, 72.0, 34.0)
    pf.ell("pl_shrub", "leaf", 0.0, 0.0, 100.0, 34.0, 34.0, 28.0)
    bump("planters")


def bollard(f, lx, ly):
    """A slim black path bollard with a brass band and a warm glowing head under a cap."""
    f.box("boll_base", "black", lx, ly, -1.0, 2.0, 18.0, 18.0)
    f.cyl("boll_pole", "black", lx, ly, 2.0, 66.0, 5.5)
    f.cyl("boll_band", "brass", lx, ly, 62.0, 68.0, 6.5)
    f.cyl("boll_glass", "bulb", lx, ly, 67.5, 84.0, 5.0)
    f.cyl("boll_cap", "black", lx, ly, 83.5, 90.0, 7.0)
    bump("bollards")


def fire_pit(f, lx, ly):
    """A round stone fire pit: a stone ring with a steel rim, dark coals, ember glows and a warm light."""
    ff = f.sub(lx, ly, 0.0)
    ff.cyl("fire_ring", "stone_dark", 0.0, 0.0, 0.0, 46.0, 52.0)
    ff.cyl("fire_rim", "steel", 0.0, 0.0, 46.0, 50.0, 52.0)
    ff.cyl("fire_coals", "charcoal", 0.0, 0.0, 30.0, 44.0, 44.0)
    for a in range(6):
        x, y = rel(0.0, 0.0, a * 60.0, 18.0, 0.0)
        ff.ell("fire_ember", "glow", x, y, 46.0, 6.0, 6.0, 4.0)
    ff.ell("fire_flame", "amber", 0.0, 0.0, 62.0, 10.0, 10.0, 16.0)
    bump("fire pits")


def festoon_span(f, p0, p1, sag=45.0, step=230.0):
    """A sagging wire with warm bulbs between two frame-local points (x, y, z above f.oz)."""
    ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
                    p0[2] + (p1[2] - p0[2]) * t - sag * 4.0 * t * (1.0 - t)))
    wpts = [f.world(px, py) + (f.oz + pz,) for px, py, pz in pts]
    for a, c in zip(wpts, wpts[1:]):
        f.b.seg("fst_wire", "black", a, c, 0.5)
    for i, p in enumerate(pts[1:-1]):
        f.cyl("fst_holder", "black", p[0], p[1], p[2] - 2.7, p[2] - 0.2, 1.6)
        f.ell("fst_bulb", "bulb", p[0], p[1], p[2] - 9.0, 4.0, 4.0, 5.5)
    bump("festoon spans")


def terrace_post(f, lx, ly, h=300.0):
    """A black steel terrace post with a brass collar and a warm lantern head. Returns its top point."""
    f.cyl("post_foot", "black", lx, ly, -3.0, 5.0, 11.0)
    f.cyl("post_pole", "black", lx, ly, 5.0, h - 30.0, 5.0)
    f.cyl("post_collar", "brass", lx, ly, h - 32.0, h - 24.0, 7.0)
    f.box("post_lantern", "bulb", lx, ly, h - 24.0, h + 12.0, 18.0, 18.0)
    f.box("post_cap", "black", lx, ly, h + 12.0, h + 18.0, 24.0, 24.0)
    bump("terrace posts")
    return lx, ly, h + 10.0


def blade_sign(f, lx, ly, name, tag):
    """A lit blade sign on two posts at the terrace entry, facing the street (+lx)."""
    for sy in (-110.0, 110.0):
        f.cyl("sign_post", "black", lx, ly + sy, -2.0, 282.0, 4.0)
        f.cyl("sign_foot", "black", lx, ly + sy, -3.0, 4.0, 10.0)
    f.box("sign_board", "walnut_dark", lx, ly, 230.0, 282.0, 5.0, 320.0)
    f.box("sign_edge", "brass", lx, ly, 230.0, 238.0, 7.0, 320.0)
    f.text("lounge_sign_%d" % tag, name, lx + 3.4, ly, 257.0, 13.0, (255, 214, 170), yaw=0.0)


# ------------------------------------------------------------------ the cigar lounge
def build_lounge(b, clear, rng, block, cx, cy, yaw, name, tag, what):
    """One cigar lounge on a 14 m x 10 m terrace turned yaw (lx toward the street): a walnut hall at
    the back with a humidor wall and a bar, leather chair clusters, and a sidewalk terrace in front
    with a fire pit, planters, festoon posts and a blade sign. Returns True when built (the footprint
    is checked and claimed; nothing is queued on failure)."""
    r = deck_box(clear, block, cx, cy, PAD_W, PAD_D, yaw, 420.0, what, margin=10.0)
    if r is None:
        return False
    top, low = r
    f = Frame(b, cx, cy, top, yaw)
    dress_slab(f, PAD_W, PAD_D, low - top)
    laid_flags(f, PAD_W, PAD_D)
    # walnut hall at the back (-lx): panelled back wall with brass inlay, side cheeks, roof slab on
    # black posts over the front half, and a lit fascia with the lounge name.
    for i in range(7):
        u = -600.0 + i * 200.0
        f.box("hall_panel", "walnut", -620.0, u, 0.0, 300.0, 14.0, 190.0)
        f.box("hall_inlay", "brass", -612.0, u, 40.0, 260.0, 1.5, 8.0)
    f.box("hall_backing", "walnut_dark", -628.0, 0.0, 0.0, 300.0, 6.0, 1300.0)
    f.box("hall_fascia", "walnut_dark", -600.0, 0.0, 300.0, 348.0, 40.0, 1300.0)
    f.box("hall_fascia_glow", "counter_glow", -578.0, 0.0, 312.0, 336.0, 2.0, 1240.0)
    f.text("lounge_name_%d" % tag, name.upper(), -576.0, 0.0, 324.0, 11.0, (255, 224, 180), yaw=0.0)
    for sy in (-620.0, 620.0):
        f.box("hall_cheek", "walnut", -380.0, sy, 0.0, 300.0, 480.0, 14.0)
        f.box("hall_cheek_trim", "brass", -140.0, sy, 286.0, 300.0, 8.0, 16.0)
    for sx in (-140.0, 260.0):
        for sy in (-620.0, 620.0):
            f.cyl("hall_post", "black", sx, sy, -2.0, 352.0, 6.0)
            f.cyl("hall_collar", "brass", sx, sy, 330.0, 340.0, 8.5)
    f.box("hall_roof", "walnut_dark", -240.0, 0.0, 352.0, 372.0, 800.0, 1300.0)
    f.box("hall_roof_edge", "brass", 160.0, 0.0, 352.0, 360.0, 6.0, 1300.0)
    humidor_wall(f, -560.0, -80.0, 0.0)
    bar_counter(f, -420.0, 330.0, 180.0, rng)
    # leather clusters under the canopy and on the open terrace.
    chair_pair(f, -280.0, -330.0, rng.choice((0.0, 90.0)), rng)
    chair_pair(f, -80.0, 180.0, rng.choice((0.0, 90.0)), rng)
    side_lamp(f, -560.0, -480.0)
    side_lamp(f, -560.0, 560.0)
    chair_pair(f, 330.0, -260.0, rng.choice((0.0, 90.0)), rng)
    chair_pair(f, 330.0, 260.0, rng.choice((0.0, 90.0)), rng)
    fire_pit(f, 60.0, 0.0)
    f.light("lounge_light_%d" % tag, -160.0, 0.0, 330.0, 200.0, 1100.0, (255, 198, 132))
    # sidewalk terrace dressing: planters, festoon posts, blade sign, bollards.
    planter(f, 620.0, -430.0)
    planter(f, 620.0, 430.0)
    planter(f, 620.0, 0.0)
    tops = []
    for sy in (-430.0, 430.0):
        tops.append(terrace_post(f, 560.0, sy))
    festoon_span(f, tops[0], tops[1], sag=55.0)
    blade_sign(f, 560.0, -300.0, "%s · %s" % (name.upper(), SIGN_SUFFIX[tag % len(SIGN_SUFFIX)]), tag)
    for lx in (300.0, 100.0, -100.0, -300.0, -500.0):
        bollard(f, lx, -470.0)
        bollard(f, lx, 470.0)
    bump("cigar lounges")
    log("lounge '%s' on %s at (%.0f, %.0f) yaw %.0f" % (name, block, cx, cy, yaw))
    return True


# ------------------------------------------------------------------ candidate spots
def candidates(block, rng):
    """(cx, cy, yaw) terrace centres for one Uptown block, corner spots first: the four block corners
    turned diagonally toward the corner (centre 1100 cm inside both block lines, so the turned 14 m x
    10 m terrace stays at least ~60 cm inside the block line), then face spots near each corner turned
    square to their street (centre 1000 cm inside the line). Order within each group is shuffled with
    the block's seed so a re-run gives the same district."""
    x0, x1, y0, y1 = OP.block(block)
    corners = [(x1 - 1100.0, y1 - 1100.0, 45.0), (x0 + 1100.0, y1 - 1100.0, 135.0),
               (x0 + 1100.0, y0 + 1100.0, 225.0), (x1 - 1100.0, y0 + 1100.0, -45.0)]
    faces = [(x1 - 1000.0, y0 + 1500.0, 0.0), (x1 - 1000.0, y1 - 1500.0, 0.0),
             (x0 + 1000.0, y0 + 1500.0, 180.0), (x0 + 1000.0, y1 - 1500.0, 180.0),
             (x0 + 1500.0, y1 - 1000.0, 90.0), (x1 - 1500.0, y1 - 1000.0, 90.0),
             (x0 + 1500.0, y0 + 1000.0, -90.0), (x1 - 1500.0, y0 + 1000.0, -90.0)]
    rng.shuffle(corners)
    rng.shuffle(faces)
    return corners + faces


# ------------------------------------------------------------------ run
def run():
    M.update(build_materials())   # own materials first; a failure stops the run before anything is destroyed
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log("removed %d old %s* actors (no other actor touched)" % (len(gone), P))
    clear = CC.Clearance(own_prefix=P, log=log)
    blocks = DP.theme_blocks(THEME)
    for bl in blocks:
        BLOCKS_INFO[bl] = OP.block(bl)
    log("Uptown blocks %s" % sorted(blocks))
    batch = Batch()
    n_built = 0
    order = sorted(blocks, key=lambda bl: (OP.seed(bl), bl))
    for block in order:
        if n_built >= MAX_LOUNGES:
            break
        rng = random.Random(OP.seed(block) + 1071)
        placed = 0
        for cx, cy, yaw in candidates(block, rng):
            if placed >= PER_BLOCK or n_built >= MAX_LOUNGES:
                break
            name = LOUNGE_NAMES[n_built % len(LOUNGE_NAMES)]
            local = Batch()
            try:
                if build_lounge(local, clear, rng, block, cx, cy, yaw, name, n_built + 1,
                                "lounge %s" % block):
                    batch.merge(local)
                    placed += 1
                    n_built += 1
            except Exception as e:  # noqa: BLE001
                log("FAILED lounge on %s, nothing from it kept: %s\n%s"
                    % (block, e, traceback.format_exc()[-1200:]))
                SKIPPED.append("lounge %s (error)" % block)
        log("%s: %d lounges (running total %d)" % (block, placed, n_built))
    batch.flush()
    log("placed: " + (", ".join("%s %d" % (k, v) for k, v in sorted(COUNT.items())) or "nothing"))
    log("lounges: %d" % n_built)
    log("skipped: " + (", ".join(SKIPPED) or "none") + "; spots not clear: %d" % clear.skipped)
    if n_built == 0:
        log("Uptown forecourts have no clear room for cigar lounges right now; nothing built.")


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
