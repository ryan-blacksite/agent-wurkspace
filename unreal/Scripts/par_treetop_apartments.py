"""par_treetop_apartments (SWARM.md job 1129, label prefix ptax_, folder City/Paradise/TreetopApartments).

SWARM.md row 1129, word for word:
"| 1129 | `par_treetop_apartments` | Treetop apartments: apartment pods in giant trees linked by rope
bridges, with a canopy bar | `ptax_` | `City/Paradise/TreetopApartments` |  | open |"

What it builds (add-only; found at run time, nothing guessed in advance):
- One grove found by scanning on a grid and keeping the first spot whose whole footprint
  (five tree spots, the patio and the crowns) is clear under city_clear.Clearance, stands on
  traced land (never water), is outside the River Walk keep-out and off flat ground
  (under 0.8 m of fall across the grove). Search order: the bayfront park lawns west then
  east of the plaza rect (the par_canopy_walks split), then the open west meadow. If no
  spot passes, it builds nothing and logs why, instead of touching anything built.
- Five giant trees of its own (ptax_): tapered stacked trunks with root flares, radiating
  limbs and leaf masses in two greens. The centre tree is the tallest.
- Four apartment pods, one hugging each outer tree: a round cabin wrapped round the trunk
  (stone lower band, warm glass band with mullions, timber upper band, cone roof with a
  lantern finial), a door opening onto the ring deck facing the centre tree, a real bed,
  table and floor lamp inside the glass, and two loungers on the deck opposite the door.
  Each pod stands on a round plank deck on timber posts with foot plates and X-braces,
  with a rope railing that leaves a gap where the bridge lands.
- Rope bridges from the centre tree to every pod: separated slats that sag between the
  decks, bearer beams under the edges, two sagging rope levels per side with hangers down
  to the deck edge, and portal posts with lanterns and a lintel at both ends.
- A canopy bar on the centre tree's big deck: a counter with a pale top, brass foot rail
  and four stools, a lit back shelf with bottles, two cafe tables, a daybed, four shade-sail
  poles with two fabric panels, festoon lights, a lit invented-name sign and two warm
  point lights. The grove entry sign reads THE SKYROOST and the bar sign SKYROOST CANOPY BAR.
- A spiral stair (centre pole, one tread per ~19 cm of rise, sloped double outer rails)
  gives ground access to the bar deck, landing on a stone patio with benches, planters,
  path lamps, a short slab path and an entry sign.

Materials are its own, created in /Game/City/Paradise/TreetopApartments (never edits a
shared material): flat PBR timber/stone/metal/leaf/fabric colours plus a warm translucent
glass and two emissive glows. Repeated parts are instanced (one ISM actor per part and
material, the par_canopy_walks.py Batch pattern). At most 12 real point lights in the run
(2 bar, 4 pod interiors, stair, patio and entry), none casting shadows; every other light
cue is an emissive globe or strip. No people, no real brands, invented names only.

Safety: the only actors ever destroyed are ptax_* from a previous run of this script,
destroyed after its materials load, so a failure leaves the old build intact. Nothing
existing is moved, hidden, re-materialled or deleted. It never builds in the tower or
office areas (Clearance's protected area covers the tower and plaza, and the search rects
are the bayfront park lawns and the west meadow).

Run in the live editor (PC session only):
    py "Scripts/par_treetop_apartments.py"
Log: par_treetop_apartments.txt next to this script. Safe to re-run (destroys ptax_* first).
Model: Muse Ember 1.1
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

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "ptax_"
FOLDER = "City/Paradise/TreetopApartments"
ASSETS = "/Game/City/Paradise/TreetopApartments"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

GROVE_YAW = 20.0
POD_RING_R = 1750.0        # outer tree centres from the centre tree (cm)
POD_DECK_R = 340.0
POD_DECK_H = 600.0         # pod deck top above the traced ground at the grove centre
BAR_DECK_R = 520.0
BAR_DECK_H = 680.0
SITE_HALF = 2900.0         # half-size of the searched grove box (cm)
SITE_TOP = 2150.0          # crown top over the grove ground (cm)
GROVE_FALL = 80.0          # most ground fall allowed across the five tree spots (cm)
BRIDGE_W = 140.0
RAIL_H = 105.0
MAX_LIGHTS = 12
WATER_Z = -3750.0
WATER_TOL = 5.0

# (label, x0, x1, y0, y1, grid step) - bayfront park lawns either side of the plaza
# rect first (par_canopy_walks.py's split), then the open west meadow grass.
SEARCH_RECTS = [
    ("bayfront west", -2600.0, 400.0, -11800.0, -4500.0, 650.0),
    ("bayfront east", 2000.0, 5200.0, -11800.0, -4500.0, 650.0),
    ("west meadow", -3000.0, 26000.0, -92000.0, -46000.0, 1600.0),
]

POD_LOCAL = [(POD_RING_R * math.cos(math.radians(a)), POD_RING_R * math.sin(math.radians(a)))
             for a in (30.0, 120.0, 210.0, 300.0)]
POD_NAMES = ["POD ONE", "POD TWO", "POD THREE", "POD FOUR"]
GROVE_NAME = "THE SKYROOST"
BAR_NAME = "SKYROOST CANOPY BAR"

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

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
CONE = "/Engine/BasicShapes/Cone"
SPHERE = "/Engine/BasicShapes/Sphere"

# name -> (rgb linear, roughness, metallic, emissive strength or None)
MAT_DEFS = {
    "timber": ((0.30, 0.20, 0.12), 0.8, 0.0, None),
    "timber_dark": ((0.16, 0.12, 0.09), 0.85, 0.0, None),
    "bark": ((0.13, 0.10, 0.08), 0.95, 0.0, None),
    "leaf": ((0.05, 0.22, 0.05), 0.9, 0.0, None),
    "leaf_b": ((0.12, 0.32, 0.09), 0.9, 0.0, None),
    "stone": ((0.62, 0.60, 0.55), 0.85, 0.0, None),
    "pave": ((0.55, 0.53, 0.48), 0.9, 0.0, None),
    "concrete": ((0.45, 0.45, 0.44), 0.9, 0.0, None),
    "black": ((0.03, 0.03, 0.035), 0.55, 0.6, None),
    "steel": ((0.45, 0.47, 0.50), 0.35, 0.9, None),
    "brass": ((0.55, 0.38, 0.12), 0.35, 0.9, None),
    "roof": ((0.08, 0.09, 0.10), 0.6, 0.2, None),
    "rope": ((0.10, 0.09, 0.07), 0.9, 0.0, None),
    "soil": ((0.10, 0.08, 0.05), 1.0, 0.0, None),
    "cream": ((0.78, 0.72, 0.60), 0.95, 0.0, None),
    "sage": ((0.35, 0.45, 0.32), 0.95, 0.0, None),
    "fabric": ((0.80, 0.73, 0.58), 0.95, 0.0, None),
    "fabric_sage": ((0.42, 0.52, 0.38), 0.95, 0.0, None),
    "bottle": ((0.05, 0.18, 0.08), 0.15, 0.0, None),
    "glow": ((1.0, 0.72, 0.38), 0.4, 0.0, 2.2),
    "bulb": ((1.0, 0.80, 0.50), 0.3, 0.0, 3.0),
}


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


# ------------------------------------------------------------------ materials (own folder)
def _mat_asset(name):
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) if eal.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log(f"  note: {name}: used_with_instanced_static_meshes not set ({e})")
    return m


def make_flat(name, rgb, rough, metal, emit=None):
    m = _mat_asset(name)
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
        e.set_editor_property("constant",
                              unreal.LinearColor(rgb[0] * emit, rgb[1] * emit, rgb[2] * emit, 1.0))
        mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def make_glass_warm():
    """Warm translucent glass for the pod window bands (its own material, own folder)."""
    m = _mat_asset("M_Ptax_GlassWarm")
    try:
        m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
        m.set_editor_property("two_sided", True)
    except Exception as e:  # noqa: BLE001
        log(f"  note: glass blend/two-sided not set ({e})")
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -500, 0)
    c.set_editor_property("constant", unreal.LinearColor(1.0, 0.75, 0.45, 1.0))
    mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    o = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -500, 150)
    o.set_editor_property("r", 0.38)
    mel.connect_material_property(o, "", MP.MP_OPACITY)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -500, 250)
    r.set_editor_property("r", 0.08)
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -500, 350)
    e.set_editor_property("constant", unreal.LinearColor(0.85, 0.55, 0.25, 1.0))
    mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


TEXT_MAT_OK = [False]


def load_materials():
    """Its own materials in its own folder; created before anything is destroyed, so a
    failure stops the run with the old build intact (RULES.md checklist item 8)."""
    for key, (rgb, rough, metal, emit) in MAT_DEFS.items():
        M[key] = make_flat("M_Ptax_" + key.capitalize(), rgb, rough, metal, emit)
    M["glass"] = make_glass_warm()
    TEXT_MAT_OK[0] = eal.does_asset_exist(TEXT_MAT)
    if not TEXT_MAT_OK[0]:
        log(f"  note: sign text material {TEXT_MAT} not found; signs keep their boards, no text")
    log(f"materials: {len(M)} own materials ready in {ASSETS}")


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an ISM). The label is
    set first, so a failure below still leaves a ptax_ actor the next run removes."""
    sm = unreal.load_asset(mesh)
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
    return a


NO_SHADOW = ("glow", "bulb", "glass")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. box/cyl/cone/ell take centre z plus full sizes;
    frames convert z0/z1 to centres, so callers never mix conventions."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in M:
            raise KeyError(f"material key {mk!r} is not loaded")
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

    def cone(self, label, mk, x, y, zc, length, r):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, zc, 0.0, 0.0, 0.0, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, zc, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, zc, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def beam(self, label, mk, x0, y0, z0, x1, y1, z1, thick):
        """A straight square beam between two world points (limbs, braces, rails, ropes)."""
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        hl = math.hypot(dx, dy)
        ln = math.hypot(hl, dz)
        if ln < 0.5 or thick < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, hl)) if hl > 0.01 else (-90.0 if dz < 0 else 90.0)
        self.box(label, mk, (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0, ln, thick, thick, yaw, pitch)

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
    """A lit TextRender sign (its own actor). yaw is the way the sign faces. Skipped (and
    logged) when the text material is missing: the board still stands."""
    if not TEXT_MAT_OK[0]:
        bump("signs skipped (no text material)")
        return
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                   unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_label(P + f"{label}_{SEQ['text']}")
    a.set_folder_path(FOLDER + "/Signs")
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
    SEQ["text"] += 1
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
        if not _capped[0]:
            _capped[0] = True
            log(f"  light cap reached ({MAX_LIGHTS}): the rest of the lights are emissive only")
        return
    a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    a.set_actor_label(P + f"{label}_{SEQ['light']}")
    a.set_folder_path(FOLDER + "/Lights")
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    c.set_editor_property("cast_shadows", False)
    SEQ["light"] += 1
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward, ly left, oz the deck/ground height the parts stand on.
    box()/cyl() take z0..z1 (heights above oz) unless *c (a centre height above oz)."""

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


def keepout(x, y):
    """True when x, y is inside the River Walk keep-out (never build there)."""
    if RWK is None:
        return False
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception:  # noqa: BLE001
        return False


def land(clear, x, y):
    """Top z of the land at x, y: clear.ground, but None over water (or no ground)."""
    z = clear.ground(x, y)
    if z is None or abs(z - WATER_Z) <= WATER_TOL:
        return None
    return z


# ------------------------------------------------------------------ small parts
def lantern_globe(b, x, y, z, r=7.0):
    """A warm lantern globe on a short stem with a cap (emissive, never a real light)."""
    b.cyl("lant_stem", "black", x, y, z + 5.0, 10.0, 1.6)
    b.ell("lant_globe", "bulb", x, y, z + 17.0, r, r, r + 2.0)
    b.cyl("lant_cap", "black", x, y, z + 26.5, 5.0, r * 0.7)
    bump("lanterns")


def festoon(b, x0, y0, z0, x1, y1, z1, sag=55.0, step=240.0):
    """A sagging wire with warm bulbs between two points (above head height)."""
    ln = math.hypot(x1 - x0, y1 - y0)
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                    z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        b.beam("fest_wire", "rope", a[0], a[1], a[2], c[0], c[1], c[2], 1.4)
    for i, p in enumerate(pts[1:-1]):
        b.cyl("fest_holder", "black", p[0], p[1], p[2] - 0.25, 3.5, 1.2)
        b.ell("fest_bulb", "bulb" if i % 3 else "glow", p[0], p[1], p[2] - 7.0, 3.4, 3.4, 4.6)
    bump("festoon spans")


def deck_railing(b, tag, cx, cy, deck_z, radius, gap_deg, inset=16.0):
    """Post-and-rope railing round a round deck, leaving a gap at each angle in gap_deg
    (a single angle or a list, where bridges and the stair land). Posts every 45 degrees,
    two sagging rope levels; a post within 28 degrees of a gap is left out."""
    gaps = [gap_deg] if isinstance(gap_deg, (int, float)) else list(gap_deg)
    r = radius - inset
    tops = []
    for k in range(8):
        a = k * 45.0
        if any(abs((a - g + 180.0) % 360.0 - 180.0) < 28.0 for g in gaps):
            tops.append(None)
            continue
        px = cx + r * math.cos(math.radians(a))
        py = cy + r * math.sin(math.radians(a))
        b.box(f"{tag}rpost", "timber_dark", px, py, deck_z + RAIL_H / 2.0, 9.0, 9.0, RAIL_H)
        tops.append((px, py))
    for lvl in (55.0, RAIL_H - 4.0):
        for k in range(8):
            a, c = tops[k], tops[(k + 1) % 8]
            if a is None or c is None:
                continue
            mx, my = (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0
            b.beam(f"{tag}ra", "rope", a[0], a[1], deck_z + lvl, mx, my, deck_z + lvl - 7.0, 2.8)
            b.beam(f"{tag}ra", "rope", mx, my, deck_z + lvl - 7.0, c[0], c[1], deck_z + lvl, 2.8)
    bump("deck railings")


def deck_supports(b, tag, cx, cy, gz, deck_z, radius):
    """Four timber posts with foot plates and X-braces carrying a round deck."""
    posts = []
    for k in range(4):
        a = 45.0 + k * 90.0
        px = cx + (radius - 80.0) * math.cos(math.radians(a))
        py = cy + (radius - 80.0) * math.sin(math.radians(a))
        b.box(f"{tag}post", "timber", px, py, (gz - 10.0 + deck_z - 20.0) / 2.0,
              24.0, 24.0, deck_z - 20.0 - (gz - 10.0))
        b.box(f"{tag}foot", "concrete", px, py, gz + 3.0, 62.0, 62.0, 26.0)
        posts.append((px, py))
    for k in range(4):
        ax, ay = posts[k]
        bx, by = posts[(k + 1) % 4]
        mx, my = (ax + bx) / 2.0, (ay + by) / 2.0
        z_lo, z_hi = gz + 70.0, deck_z - 90.0
        b.beam(f"{tag}brace", "black", ax, ay, z_lo, bx, by, z_hi, 8.0)
        b.beam(f"{tag}brace", "black", bx, by, z_lo, ax, ay, z_hi, 8.0)
        b.box(f"{tag}ring", "timber_dark", mx, my, (z_lo + z_hi) / 2.0,
              math.hypot(bx - ax, by - ay), 8.0, 8.0,
              yaw=math.degrees(math.atan2(by - ay, bx - ax)))
    bump("deck support posts", 4)


# ------------------------------------------------------------------ trees
def build_giant_tree(b, tag, cx, cy, gz, crown_base, rng, mulch=True):
    """A giant tree: root flare, tapered trunk up to the crown base, five two-segment
    limbs and leaf masses in two greens above (clear of every roof below)."""
    # mulch ring (skipped on the patio, where it would be buried) and root flare
    if mulch:
        b.cyl(f"{tag}mulch", "soil", cx, cy, gz + 1.0, 6.0, 190.0)
    b.cone(f"{tag}flare", "bark", cx, cy, gz + 45.0, 150.0, 105.0)
    top = crown_base + 620.0
    segs = 18
    lean_a = rng.uniform(0.0, 360.0)
    lean_step = rng.uniform(0.0, 90.0) / segs
    x, y = cx, cy
    dx, dy = rel(0.0, 0.0, lean_a, lean_step, 0.0)
    for k in range(segs):
        z0 = gz - 30.0 + (top - (gz - 30.0)) * k / segs
        z1 = gz - 30.0 + (top - (gz - 30.0)) * (k + 1) / segs
        r = 68.0 - 38.0 * k / segs
        b.cyl(f"{tag}trunk", "bark", x + dx / 2.0, y + dy / 2.0, (z0 + z1) / 2.0, z1 - z0 + 2.0, r)
        x, y = x + dx, y + dy
    bump("giant trunks")
    for k in range(5):
        a = k * 72.0 + rng.uniform(-10.0, 10.0)
        ln = rng.uniform(380.0, 520.0)
        mx = x + math.cos(math.radians(a)) * ln * 0.55
        my = y + math.sin(math.radians(a)) * ln * 0.55
        mz = crown_base + rng.uniform(60.0, 140.0)
        tx = x + math.cos(math.radians(a)) * ln
        ty = y + math.sin(math.radians(a)) * ln
        tz = mz + rng.uniform(150.0, 260.0)
        b.beam(f"{tag}limb", "bark", x, y, crown_base, mx, my, mz, 24.0)
        b.beam(f"{tag}limb2", "bark", mx, my, mz, tx, ty, tz, 13.0)
        bump("limbs", 2)
    for k in range(9):
        a = k * 40.0 + rng.uniform(-14.0, 14.0)
        rr = rng.uniform(220.0, 560.0)
        lx = x + math.cos(math.radians(a)) * rr
        ly = y + math.sin(math.radians(a)) * rr
        lz = crown_base + rng.uniform(260.0, 640.0)
        mk = "leaf" if k % 2 == 0 else "leaf_b"
        b.ell(f"{tag}crown", mk, lx, ly, lz,
              rng.uniform(190.0, 290.0), rng.uniform(180.0, 260.0), rng.uniform(140.0, 200.0),
              yaw=rng.uniform(0.0, 180.0))
    bump("leaf masses", 9)
    bump("giant trees")
    return (x, y)


# ------------------------------------------------------------------ pods
def build_pod(b, tag, idx, cx, cy, gz, deck_z, door_deg, rng):
    """One apartment pod wrapped round its tree trunk (cabin on the trunk axis, the tree
    grows through it): stone band, warm glass band, timber band, cone roof, door facing
    the centre tree, furniture inside the glass, loungers on the ring deck."""
    # support posts, deck disc and fascia (fascia top 6 cm under the deck: never coplanar)
    deck_supports(b, f"{tag}sup_", cx, cy, gz, deck_z, POD_DECK_R)
    b.cyl(f"{tag}deck", "timber", cx, cy, deck_z - 13.0, 26.0, POD_DECK_R)
    b.cyl(f"{tag}fascia", "timber_dark", cx, cy, deck_z - 20.0, 30.0, POD_DECK_R + 7.0)
    # plank seams on the ring deck (thin strips proud of the deck, radial)
    for k in range(8):
        a = k * 45.0 + 22.5
        mx = cx + (POD_DECK_R - 70.0) * math.cos(math.radians(a))
        my = cy + (POD_DECK_R - 70.0) * math.sin(math.radians(a))
        b.box(f"{tag}seam", "timber_dark", mx, my, deck_z + 0.4, 480.0, 3.0, 0.8, yaw=a)
    deck_railing(b, f"{tag}rail_", cx, cy, deck_z, POD_DECK_R, door_deg)
    # cabin bands round the trunk
    b.cyl(f"{tag}band_lo", "stone", cx, cy, deck_z + 45.0, 90.0, 210.0)
    b.cyl(f"{tag}band_glass", "glass", cx, cy, deck_z + 155.0, 130.0, 214.0)
    b.cyl(f"{tag}band_hi", "timber", cx, cy, deck_z + 260.0, 80.0, 210.0)
    b.cyl(f"{tag}trim_lo", "black", cx, cy, deck_z + 92.0, 8.0, 222.0)
    b.cyl(f"{tag}trim_hi", "black", cx, cy, deck_z + 222.0, 8.0, 222.0)
    b.cyl(f"{tag}trim_top", "timber_dark", cx, cy, deck_z + 302.0, 8.0, 224.0)
    # mullions over the glass band (skipping the door sector)
    for k in range(8):
        a = k * 45.0
        diff = abs((a - door_deg + 180.0) % 360.0 - 180.0)
        if diff < 30.0:
            continue
        px = cx + 216.0 * math.cos(math.radians(a))
        py = cy + 216.0 * math.sin(math.radians(a))
        b.box(f"{tag}mull", "black", px, py, deck_z + 155.0, 7.0, 5.0, 132.0, yaw=a + 90.0)
    # cone roof and lantern finial (the crown starts well above the ridge)
    b.cone(f"{tag}roof", "roof", cx, cy, deck_z + 385.0, 170.0, 268.0)
    b.cyl(f"{tag}finial", "brass", cx, cy, deck_z + 478.0, 18.0, 4.0)
    b.ell(f"{tag}finlamp", "bulb", cx, cy, deck_z + 496.0, 9.0, 9.0, 11.0)
    # door on the centre-tree side: surface-mounted leaf, knob, threshold step, number sign
    dx, dy = math.cos(math.radians(door_deg)), math.sin(math.radians(door_deg))
    door_cx, door_cy = cx + dx * 214.0, cy + dy * 214.0
    b.box(f"{tag}door", "timber_dark", door_cx, door_cy, deck_z + 105.0, 110.0, 7.0, 210.0, yaw=door_deg + 90.0)
    b.box(f"{tag}doorwin", "glass", door_cx + dx * 4.0, door_cy + dy * 4.0, deck_z + 160.0, 44.0, 2.0, 60.0,
          yaw=door_deg + 90.0)
    b.ell(f"{tag}knob", "brass", door_cx + dx * 8.0 - dy * 38.0, door_cy + dy * 8.0 + dx * 38.0,
          deck_z + 102.0, 4.5, 4.5, 4.5)
    b.box(f"{tag}step", "stone", cx + dx * 242.0, cy + dy * 242.0, deck_z + 3.0, 92.0, 150.0, 6.0,
          yaw=door_deg + 90.0)
    b.box(f"{tag}dsignbd", "black", cx + dx * 208.0 - dy * 88.0, cy + dy * 208.0 + dx * 88.0,
          deck_z + 196.0, 6.0, 96.0, 30.0, yaw=door_deg + 90.0)
    b.text(f"{tag}dsign", POD_NAMES[idx % len(POD_NAMES)],
           cx + dx * 218.0 - dy * 88.0, cy + dy * 218.0 + dx * 88.0, deck_z + 196.0,
           door_deg, 11.0, (255, 226, 180))
    # interior seen through the glass: floor disc proud of the deck, bed, table, lamp, shelf
    b.cyl(f"{tag}floor", "timber_dark", cx, cy, deck_z + 3.0, 6.0, 200.0)
    back = door_deg + 180.0
    bx = cx + math.cos(math.radians(back)) * 118.0
    by = cy + math.sin(math.radians(back)) * 118.0
    b.box(f"{tag}bedbase", "timber", bx, by, deck_z + 22.0, 150.0, 95.0, 32.0, yaw=back + 90.0)
    b.box(f"{tag}bedtop", "cream", bx, by, deck_z + 44.0, 145.0, 90.0, 14.0, yaw=back + 90.0)
    b.box(f"{tag}pillow", "sage", bx - math.cos(math.radians(back)) * 48.0,
          by - math.sin(math.radians(back)) * 48.0, deck_z + 58.0, 60.0, 70.0, 14.0, yaw=back + 90.0)
    side = door_deg + 90.0
    tx, ty = cx + math.cos(math.radians(side)) * 128.0, cy + math.sin(math.radians(side)) * 128.0
    b.cyl(f"{tag}table", "stone", tx, ty, deck_z + 68.0, 8.0, 36.0)
    b.cyl(f"{tag}tableleg", "black", tx, ty, deck_z + 32.0, 64.0, 5.0)
    lx2, ly2 = cx + math.cos(math.radians(side + 180.0)) * 128.0, cy + math.sin(math.radians(side + 180.0)) * 128.0
    b.cyl(f"{tag}lampstem", "brass", lx2, ly2, deck_z + 70.0, 140.0, 3.0)
    b.ell(f"{tag}lampglobe", "bulb", lx2, ly2, deck_z + 148.0, 9.0, 9.0, 11.0)
    b.light(f"{tag}light", cx + math.cos(math.radians(back)) * 80.0, cy + math.sin(math.radians(back)) * 80.0,
            deck_z + 235.0, 450.0, 950.0)
    # two loungers on the ring deck opposite the door, with a side table
    for off in (-58.0, 58.0):
        lx_ = cx + math.cos(math.radians(back)) * 265.0 - math.sin(math.radians(back)) * off
        ly_ = cy + math.sin(math.radians(back)) * 265.0 + math.cos(math.radians(back)) * off
        f = Frame(b, lx_, ly_, deck_z, back)
        f.box(f"{tag}lounge", "sage", 0.0, 0.0, 24.0, 40.0, 110.0, 62.0)
        f.boxc(f"{tag}loungeback", "sage", -48.0, 0.0, 62.0, 24.0, 62.0, 52.0, pitch=-38.0)
        f.box(f"{tag}loungeleg", "black", 42.0, 0.0, 0.0, 24.0, 10.0, 54.0)
    b.cyl(f"{tag}sidetable", "cream", cx + math.cos(math.radians(back)) * 265.0,
          cy + math.sin(math.radians(back)) * 265.0, deck_z + 26.0, 52.0, 22.0)
    bump("apartment pods")
    return deck_z + 560.0


# ------------------------------------------------------------------ bridges
def build_bridge(b, tag, ax, ay, az, bx, by, bz):
    """Rope bridge between two deck edges: separated slats sagging between the decks,
    bearer beams under the edges, two sagging rope levels per side with hangers, and
    portal posts with lanterns and a lintel at both ends."""
    dx, dy = bx - ax, by - ay
    leng = math.hypot(dx, dy)
    if leng < 50.0:
        return
    yaw = math.degrees(math.atan2(dy, dx))
    ux, uy = dx / leng, dy / leng

    def sag_z(t, z0, z1):
        return z0 + (z1 - z0) * t - 26.0 * 4.0 * t * (1.0 - t)

    n = max(3, int(leng / 48.0))
    for i in range(n):
        t = (i + 0.5) / n
        b.box(f"{tag}slat", "timber", ax + dx * t, ay + dy * t, sag_z(t, az, bz) - 2.5,
              leng / n - 4.0, BRIDGE_W, 5.0, yaw=yaw)
    bump("bridge slats", n)
    for s in (-1.0, 1.0):
        mz0, mz1 = az - 10.0, bz - 10.0
        b.beam(f"{tag}bearer", "timber_dark", ax + uy * s * (BRIDGE_W / 2.0 - 10.0),
               ay - ux * s * (BRIDGE_W / 2.0 - 10.0), mz0,
               bx + uy * s * (BRIDGE_W / 2.0 - 10.0), by - ux * s * (BRIDGE_W / 2.0 - 10.0), mz1, 10.0)
    for s in (-1.0, 1.0):
        ox, oy = uy * s * (BRIDGE_W / 2.0 - 5.0), -ux * s * (BRIDGE_W / 2.0 - 5.0)
        for lvl in (55.0, RAIL_H):
            segs = max(2, int(leng / 170.0))
            prev = None
            for i in range(segs + 1):
                t = i / segs
                px, py = ax + dx * t + ox, ay + dy * t + oy
                pz = sag_z(t, az, bz) + lvl - 13.0 * 4.0 * t * (1.0 - t)
                if prev is not None:
                    b.beam(f"{tag}rope", "rope", prev[0], prev[1], prev[2], px, py, pz, 2.8)
                prev = (px, py, pz)
            if lvl > 100.0:
                for i in range(1, segs):
                    t = i / segs
                    hx, hy = ax + dx * t + ox, ay + dy * t + oy
                    topz = sag_z(t, az, bz) + lvl - 13.0 * 4.0 * t * (1.0 - t)
                    basez = sag_z(t, az, bz)
                    b.cyl(f"{tag}hanger", "rope", hx, hy, (basez + topz) / 2.0, topz - basez, 1.5)
    for (ex, ey, ez) in ((ax, ay, az), (bx, by, bz)):
        for s in (-1.0, 1.0):
            px, py = ex + uy * s * (BRIDGE_W / 2.0 + 16.0), ey - ux * s * (BRIDGE_W / 2.0 + 16.0)
            b.box(f"{tag}portal", "timber_dark", px, py, ez + 85.0, 11.0, 11.0, 290.0)
            lantern_globe(b, px, py, ez + 230.0)
        b.box(f"{tag}lintel", "timber_dark", ex, ey, ez + 222.0, 10.0, BRIDGE_W + 42.0, 10.0, yaw=yaw + 90.0)
    bump("rope bridges")


# ------------------------------------------------------------------ spiral stair
def build_stair(b, tag, cx, cy, deck_z, radius, gz, yaw_out_deg):
    """Spiral stair up to the bar deck: centre pole, one tread per ~19 cm of rise turning
    30 degrees a step, outer posts with sloped double rails, footing plate. The top tread
    butts the deck fascia."""
    r = math.radians(yaw_out_deg)
    sx, sy = cx + math.cos(r) * (radius + 127.0), cy + math.sin(r) * (radius + 127.0)
    H = deck_z - gz
    n = max(8, int(math.ceil(H / 19.0)))
    rise = H / n
    b.cyl(f"{tag}pole", "steel", sx, sy, (gz - 20.0 + deck_z) / 2.0, deck_z - (gz - 20.0), 12.0)
    b.box(f"{tag}footing", "concrete", sx, sy, gz + 1.0, 58.0, 58.0, 22.0)
    to_plat = math.degrees(math.atan2(cy - sy, cx - sx))
    posts = []
    for i in range(n):
        a = to_plat + (n - 1 - i) * 30.0
        rr = math.radians(a)
        px, py = sx + math.cos(rr) * 70.0, sy + math.sin(rr) * 70.0
        top = gz + (i + 1) * rise
        b.box(f"{tag}tread", "timber", px, py, top - 4.0, 110.0, 100.0, 8.0, yaw=a + 90.0)
        if i % 2 == 0 or i == n - 1:
            ox, oy = sx + math.cos(rr) * 165.0, sy + math.sin(rr) * 165.0
            b.box(f"{tag}railpost", "black", ox, oy, top + 52.0, 7.0, 7.0, 104.0)
            posts.append((ox, oy, top + 104.0))
    for a, c in zip(posts, posts[1:]):
        b.beam(f"{tag}rail", "steel", a[0], a[1], a[2], c[0], c[1], c[2], 3.2)
        b.beam(f"{tag}railmid", "steel", a[0], a[1], a[2] - 50.0, c[0], c[1], c[2] - 50.0, 2.4)
    lantern_globe(b, sx, sy, deck_z + 6.0)
    bump("spiral stair")
    return (sx, sy)


# ------------------------------------------------------------------ canopy bar
def build_canopy_bar(b, tag, cx, cy, gz, deck_z, rng):
    """The canopy bar on the centre deck: counter with stools facing the trunk, lit back
    shelf against the deck edge, cafe tables and a daybed on the far side, shade sails,
    festoons, the lit name sign on the deck edge and two warm lights. The deck is in the
    grove frame (ly negative is the stair side, where the shelf and sign sit)."""
    deck_supports(b, f"{tag}sup_", cx, cy, gz, deck_z, BAR_DECK_R)
    b.cyl(f"{tag}deck", "timber", cx, cy, deck_z - 13.0, 26.0, BAR_DECK_R)
    b.cyl(f"{tag}fascia", "timber_dark", cx, cy, deck_z - 20.0, 30.0, BAR_DECK_R + 7.0)
    for k in range(10):
        a = k * 36.0 + 18.0
        mx = cx + (BAR_DECK_R - 90.0) * math.cos(math.radians(a))
        my = cy + (BAR_DECK_R - 90.0) * math.sin(math.radians(a))
        b.box(f"{tag}seam", "timber_dark", mx, my, deck_z + 0.4, 760.0, 3.0, 0.8, yaw=a)
    # railing gaps: the four bridge landings (at the pod angles) and the stair (local -ly)
    rail_gaps = [GROVE_YAW + a for a in (30.0, 120.0, 210.0, 300.0)] + [GROVE_YAW - 90.0]
    deck_railing(b, f"{tag}rail_", cx, cy, deck_z, BAR_DECK_R, rail_gaps)
    f = Frame(b, cx, cy, deck_z, GROVE_YAW)
    # counter along local x on the stair-side chord, stools between counter and trunk
    f.box(f"{tag}counter", "black", -120.0, -250.0, 0.0, 102.0, 380.0, 92.0)
    f.box(f"{tag}ctop", "stone", -120.0, -246.0, 102.0, 112.0, 400.0, 104.0)
    f.box(f"{tag}cglow", "glow", -120.0, -202.0, 84.0, 90.0, 340.0, 3.0)
    f.box(f"{tag}kick", "steel", -120.0, -196.0, 6.0, 30.0, 340.0, 3.0)
    for j in (-140.0, -48.0, 48.0, 140.0):
        f.cyl(f"{tag}stool", "sage", -120.0 + j, -168.0, 66.0, 74.0, 21.0)
        f.cyl(f"{tag}sstem", "black", -120.0 + j, -168.0, 2.0, 66.0, 3.0)
        f.cyl(f"{tag}sfoot", "black", -120.0 + j, -168.0, 0.0, 4.0, 17.0)
    # cocktails on the counter
    for j in (-90.0, 30.0, 120.0):
        f.cyl(f"{tag}glass", "glass", -120.0 + j, -252.0, 112.0, 122.0, 4.0)
        f.cyl(f"{tag}drink", "glow", -120.0 + j, -252.0, 113.0, 118.0, 3.2)
    # back shelf against the deck edge behind the counter
    f.box(f"{tag}bb_back", "black", -120.0, -348.0, 0.0, 236.0, 380.0, 8.0)
    for z in (64.0, 138.0):
        f.box(f"{tag}bb_shelf", "timber", -120.0, -332.0, z, z + 5.0, 360.0, 36.0)
        f.box(f"{tag}bb_glow", "glow", -120.0, -318.0, z - 5.0, z - 2.0, 330.0, 3.0)
        for j in range(8):
            lx = -120.0 - 140.0 + j * 40.0
            mk = ("bottle", "glass", "glow")[j % 3]
            f.cyl(f"{tag}bottle", mk, lx, -332.0, z + 5.0, z + 31.0, 4.5)
            f.cyl(f"{tag}bneck", mk, lx, -332.0, z + 31.0, z + 38.0, 1.6)
    f.box(f"{tag}bb_topglow", "glow", -120.0, -340.0, 224.0, 230.0, 360.0, 6.0)
    # cafe tables and chairs on the far side of the trunk
    for lx, ly in ((-270.0, 210.0), (240.0, 230.0)):
        f.cyl(f"{tag}tabletop", "stone", lx, ly, 70.0, 76.0, 42.0)
        f.cyl(f"{tag}tablestem", "black", lx, ly, 0.0, 70.0, 4.0)
        for a in (40.0, 160.0, 280.0):
            px, py = rel(lx, ly, 0.0, 78.0 * math.cos(math.radians(a)), 78.0 * math.sin(math.radians(a)))
            f.box(f"{tag}chair", "sage", px, py, 0.0, 46.0, 44.0, 44.0, yaw=a + 90.0)
            f.box(f"{tag}chairback", "sage", px, py, 46.0, 88.0, 44.0, 6.0, yaw=a + 90.0)
    # daybed along the north edge
    f.box(f"{tag}daybase", "timber", 60.0, 360.0, 0.0, 38.0, 230.0, 80.0)
    f.box(f"{tag}daymat", "cream", 60.0, 360.0, 38.0, 52.0, 225.0, 76.0)
    f.box(f"{tag}daypillow", "sage", -30.0, 360.0, 52.0, 74.0, 60.0, 70.0, yaw=-10.0)
    f.box(f"{tag}daypillow2", "fabric_sage", 150.0, 360.0, 52.0, 74.0, 55.0, 66.0, yaw=8.0)
    # shade sails on four poles, festoon across, and the lit sign at the stair-side edge
    for px, py in ((-330.0, -330.0), (330.0, -330.0), (-330.0, 330.0), (330.0, 330.0)):
        f.cyl(f"{tag}sailpole", "black", px, py, 0.0, 310.0, 5.0)
        wx, wy = f.world(px, py)
        lantern_globe(b, wx, wy, deck_z + 310.0, r=6.0)
    f.boxc(f"{tag}sail_a", "fabric", 0.0, -170.0, 302.0, 680.0, 330.0, 2.0, pitch=7.0)
    f.boxc(f"{tag}sail_b", "fabric_sage", 0.0, 170.0, 296.0, 680.0, 330.0, 2.0, pitch=-7.0)
    x0, y0 = f.world(-330.0, -330.0)
    x1, y1 = f.world(330.0, 330.0)
    festoon(b, x0, y0, deck_z + 302.0, x1, y1, deck_z + 302.0, sag=70.0)
    x2, y2 = f.world(-330.0, 330.0)
    x3, y3 = f.world(330.0, -330.0)
    festoon(b, x2, y2, deck_z + 302.0, x3, y3, deck_z + 302.0, sag=70.0)
    # sign facing the stair (local -ly): a frame turned to face that way
    sf = f.sub(-120.0, -452.0, yaw=-90.0)
    for py in (-150.0, 150.0):
        sf.box(f"{tag}signpost", "black", 0.0, py, 0.0, 250.0, 8.0, 8.0)
    sf.box(f"{tag}signboard", "black", -2.0, 0.0, 150.0, 238.0, 8.0, 330.0)
    sf.box(f"{tag}signface", "cream", 3.0, 0.0, 158.0, 230.0, 2.0, 316.0)
    sf.text(f"{tag}signtext", BAR_NAME, 6.0, 0.0, 194.0, 17.0, (58, 40, 20), yaw=0.0)
    f.light(f"{tag}barlight_a", -120.0, -260.0, 270.0, 850.0, 1450.0)
    f.light(f"{tag}barlight_b", 120.0, 120.0, 270.0, 650.0, 1250.0)
    bump("canopy bar decks")
    bump("bar counters")
    bump("bar stools", 4)


# ------------------------------------------------------------------ groundworks
def build_ground(b, tag, cx, cy, gz, rng):
    """Stone patio under the centre tree (top 14 cm over the traced ground, its underside
    buried 50 cm so no two faces share a height), benches, planters, path slabs, path
    lamps and the grove entry sign on the way to the stair."""
    f = Frame(b, cx, cy, gz, GROVE_YAW)
    f.box(f"{tag}patio", "pave", 0.0, -320.0, -50.0, 14.0, 2500.0, 2100.0)
    f.box(f"{tag}patioedge", "stone", 0.0, -1395.0, -50.0, 18.0, 2500.0, 60.0)
    # benches facing the centre tree
    for lx in (-700.0, 700.0):
        f.box(f"{tag}benchseat", "timber", lx, -1050.0, 42.0, 52.0, 200.0, 52.0)
        f.box(f"{tag}benchback", "timber", lx, -1080.0, 52.0, 96.0, 200.0, 8.0)
        for px in (-80.0, 80.0):
            f.box(f"{tag}benchleg", "black", lx + px, -1050.0, 6.0, 42.0, 10.0, 44.0)
    # planters with shrubs at the patio corners
    for lx, ly in ((-1050.0, -1150.0), (1050.0, -1150.0), (-1050.0, 520.0), (1050.0, 520.0)):
        f.box(f"{tag}planter", "stone", lx, ly, 0.0, 48.0, 230.0, 70.0)
        f.box(f"{tag}psoil", "soil", lx, ly, 44.0, 50.0, 216.0, 58.0)
        for k in range(3):
            f.ell(f"{tag}pshrub", "leaf" if k % 2 == 0 else "leaf_b",
                  lx - 70.0 + k * 70.0, ly, 86.0, 42.0, 40.0, 38.0)
    # slab path from the patio edge toward the stair side, lamps alternating
    for i, ly in enumerate((-1520.0, -1840.0, -2160.0)):
        f.box(f"{tag}pathslab", "stone", 0.0, ly, -12.0, 8.0, 420.0, 260.0)
        side = 300.0 if i % 2 == 0 else -300.0
        f.box(f"{tag}pathpost", "black", side, ly, 0.0, 118.0, 8.0, 8.0)
        wx, wy = f.world(side, ly)
        lantern_globe(b, wx, wy, gz + 118.0, r=8.0)
    sx, sy = f.world(0.0, -1520.0)
    b.light(f"{tag}patio_light", sx, sy, gz + 320.0, 600.0, 1300.0)
    # entry sign facing the path (local -ly)
    sf = f.sub(0.0, -1500.0, yaw=-90.0)
    for py in (-110.0, 110.0):
        sf.box(f"{tag}epost", "black", 0.0, py, 0.0, 240.0, 9.0, 9.0)
    sf.box(f"{tag}eboard", "black", -2.0, 0.0, 140.0, 232.0, 8.0, 250.0)
    sf.box(f"{tag}eface", "cream", 3.0, 0.0, 148.0, 224.0, 2.0, 238.0)
    sf.text(f"{tag}ename", GROVE_NAME, 6.0, 0.0, 182.0, 15.0, (58, 40, 20), yaw=0.0)
    sf.box(f"{tag}elamp_post", "black", 0.0, -150.0, 0.0, 126.0, 7.0, 7.0)
    wx, wy = sf.world(0.0, -150.0)
    lantern_globe(b, wx, wy, gz + 126.0, r=6.0)
    bump("patios")
    bump("entry signs")


# ------------------------------------------------------------------ siting
def tree_spots(cx, cy):
    """World (x, y) of the five trees for a grove centred at cx, cy (centre first)."""
    pts = [(cx, cy)]
    for lx, ly in POD_LOCAL:
        pts.append(rel(cx, cy, GROVE_YAW, lx, ly))
    return pts


def find_site(clear):
    """First grid centre whose whole grove box is clear, on land, off the keep-out, with
    under GROVE_FALL of ground fall across the five tree spots. Returns (label, cx, cy, gz)."""
    for label, x0, x1, y0, y1, step in SEARCH_RECTS:
        nx = max(2, int((x1 - x0) / step) + 1)
        ny = max(2, int((y1 - y0) / step) + 1)
        tried = 0
        for i in range(nx):
            for j in range(ny):
                cx = x0 + (x1 - x0) * i / max(1, nx - 1)
                cy = y0 + (y1 - y0) * j / max(1, ny - 1)
                if keepout(cx, cy):
                    continue
                gz = land(clear, cx, cy)
                if gz is None:
                    continue
                if clear.blocked_by(cx - SITE_HALF, cx + SITE_HALF, cy - SITE_HALF, cy + SITE_HALF,
                                    gz - 60.0, gz + SITE_TOP) is not None:
                    continue
                tried += 1
                spots = tree_spots(cx, cy)
                if any(keepout(x, y) for x, y in spots):
                    continue
                zs = [land(clear, x, y) for x, y in spots]
                if any(z is None for z in zs):
                    continue
                if max(zs) - min(zs) > GROVE_FALL:
                    SKIPPED.append(f"{label} ({cx:.0f}, {cy:.0f}): ground falls {max(zs) - min(zs):.0f} cm")
                    continue
                log(f"site: grove at ({cx:.0f}, {cy:.0f}) in {label}, ground z {gz:.0f}, "
                    f"ground fall across trees {max(zs) - min(zs):.0f} cm")
                return (label, cx, cy, gz)
        log(f"site {label}: no clear grove spot on a {nx}x{ny} grid ({tried} land centres passed the box check)")
    return None


def try_build(batch, clear, site):
    """Verify the whole grove box with is_clear, claim it, then build into a local Batch.
    Returns True on success (merged into batch), False when the spot fails its check."""
    label, cx, cy, gz = site
    if not clear.is_clear(cx - SITE_HALF, cx + SITE_HALF, cy - SITE_HALF, cy + SITE_HALF,
                          gz - 60.0, gz + SITE_TOP, what=f"treetop grove at ({cx:.0f}, {cy:.0f})"):
        return False
    spots = tree_spots(cx, cy)
    zs = []
    for x, y in spots:
        z = land(clear, x, y)
        zs.append(gz if z is None else z)
    bar_deck = gz + BAR_DECK_H
    local = Batch()
    snap = dict(COUNT)
    try:
        rng = random.Random(1129)
        build_ground(local, "gr_", cx, cy, gz, rng)
        # centre tree and its canopy bar deck (no mulch ring: it stands on the patio)
        build_giant_tree(local, "t0_", cx, cy, gz, bar_deck + 560.0, rng, mulch=False)
        build_canopy_bar(local, "bar_", cx, cy, gz, bar_deck, rng)
        # spiral stair on the local -ly side, landing by the entry sign and path
        stair_deg = GROVE_YAW - 90.0
        sr = math.radians(stair_deg)
        stair_gz = land(clear, cx + math.cos(sr) * (BAR_DECK_R + 127.0),
                        cy + math.sin(sr) * (BAR_DECK_R + 127.0))
        sx, sy = build_stair(local, "stair_", cx, cy, bar_deck, BAR_DECK_R,
                             stair_gz if stair_gz is not None else gz, stair_deg)
        local.light("stair_light", sx, sy, gz + 300.0, 550.0, 1200.0)
        # four pod trees with their pods (each on its own traced ground), then the bridges
        for idx, (px, py) in enumerate(spots[1:]):
            tag = f"t{idx + 1}_"
            pgz = zs[idx + 1]
            door_deg = math.degrees(math.atan2(cy - py, cx - px))
            crown_base = build_pod(local, f"pod{idx}_", idx, px, py, pgz, pgz + POD_DECK_H, door_deg, rng)
            build_giant_tree(local, tag, px, py, pgz, crown_base, rng)
        for idx, (px, py) in enumerate(spots[1:]):
            a = math.atan2(py - cy, px - cx)
            ax, ay = cx + math.cos(a) * (BAR_DECK_R + 6.0), cy + math.sin(a) * (BAR_DECK_R + 6.0)
            bx, by = px - math.cos(a) * (POD_DECK_R + 6.0), py - math.sin(a) * (POD_DECK_R + 6.0)
            build_bridge(local, f"br{idx}_", ax, ay, bar_deck, bx, by, zs[idx + 1] + POD_DECK_H)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"grove FAILED during build, nothing from it kept: {e}")
        return False
    clear.claim(cx - SITE_HALF, cx + SITE_HALF, cy - SITE_HALF, cy + SITE_HALF, gz - 60.0, gz + SITE_TOP)
    batch.merge(local)
    bump("groves")
    return True


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a failure stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    site = find_site(clear)
    batch = Batch()
    if site is None:
        SKIPPED.append("no clear grove site in any search rect")
    elif try_build(batch, clear, site):
        log(f"built treetop grove: {GROVE_NAME} in {site[0]} at ({site[1]:.0f}, {site[2]:.0f})")
    else:
        SKIPPED.append(f"site in {site[0]} failed its final check")
    batch.flush()
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + ("; ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if not COUNT.get("groves"):
        log("WARNING: no treetop grove built this run (no clear site); nothing was placed")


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
