"""par_sculpture_garden_plazas_v2: sculpture garden plazas (requeued) (SWARM.md job 1088).

SWARM.md job table, row 1088, word for word:
"| 1088 | `par_sculpture_garden_plazas_v2` | Sculpture garden plazas (requeued): open plazas with large
abstract sculptures, benches, shade trees and a kiosk cafe | `psgp2x_` |
`City/Paradise/SculptureGardens2` |  | open |"

Governing text (unreal/Jobs/RULES.md and the SWARM.md build-out rules, which bind this job):
- Additions only. Nothing already built is replaced, moved, hidden or destroyed. The only actors
  destroyed are this script's own `psgp2x_` prefix, at the start of the run. Removes: nothing.
- Every spot is checked first with `city_clear.Clearance(own_prefix="psgp2x_")`; a spot that is not
  clear is skipped and logged. Everything stands on `clear.ground(x, y)`, never on a guessed height.
- Stay in the job's places: open plaza sites on empty block centres in the park-friendly outskirts
  districts (found at run time from `outskirts_plan.py`, so nothing lands on a street), clear of the
  River Walk keep-out, clear of Ryan's tower and the bay water (both inside city_clear's protected
  checks), and clear of the three empty downtown lots reserved for later towers (no downtown block
  is ever tried). Keep out of the tower and office folders entirely.
- No level or asset file is written by this script apart from the log text file next to it, and this
  script never destroys an asset. New materials are this job's own, created only under
  /Game/City/Paradise/SculptureGardens2/Materials; no shared material is edited.
- Look: pale and dark stone, steel, brass, glass, marble-white and black sculpture work, greens for
  planting; no browns, no wood, real proportions, invented names only, no people, no real brands.

What it builds (label prefix psgp2x_, actor folder City/Paradise/SculptureGardens2; engine shapes
and this job's own materials only, repeated parts instanced one ISM actor per part):
- Up to three open sculpture garden plazas, one per district at most, on the first empty block centre
  found at run time in the districts tried in this order: gardens, campus, lakeside, wellness,
  estates, oldtown, southwest, north, west, sports, resort, hillside, techpark, northwest. A site is
  a level stone terrace 64 x 46 m centred in a 90 m block, traced dry land varying at most 100 cm,
  fully clear over its checked apron, and clear of the River Walk keep-out. A district with no
  fitting block is logged and the next is tried; a plaza that cannot be built is skipped whole.
- Each plaza: a paved stone field inside a granite kerb ring with a dark coping and a gated south
  entrance (stone gate piers with brass caps and warm lanterns, steps down to the traced ground
  outside the gate, a lit entrance monument sign with the plaza's invented name); flush dark paving
  bands; a gravel spine and cross path (tops held clear of the paving tops) between four raised lawn
  panels with stone edging; seven large abstract sculptures on paved pads and moulded plinths with
  dark cap slabs, brass cap edges, ground uplights and a framed title plaque each - a twisting stack
  of marble slabs, a steel ring round a stem, a marble arch, a black orb with a brass equator on a
  drum, three fanned glass sails in a steel rail, offset alternating marble and black cubes split by
  brass slabs, a wave of stone fins, and three tall steel discs on rods (kinds rotate per plaza);
  a centre medallion with a brass compass star and a wayfinding totem; slatted benches facing the
  inner sculptures and the gate path; slim bollard path lights; six shade trees in stone-and-soil
  tree pits (tapered trunks, forked limbs, layered ellipsoid crowns, foot uplights); two shrub
  planters flanking the gate path; litter bins; and a kiosk cafe at the north-east lawn facing the
  cross path - stone pad, black posts, glass side walls, a stone-and-marble counter with a back bar,
  lit bottle shelves and stools, two round terrace tables with chairs (one under an umbrella), a
  dark fascia with a lit invented-name sign under a pale stone roof, and a festoon span between two
  poles clear of the umbrella. A capped few shadowless warm point lights; the rest is emissive only.

Run in the live editor (PC session only):
    py "Scripts/par_sculpture_garden_plazas_v2.py"
Log: par_sculpture_garden_plazas_v2.txt next to this script. Safe to re-run: it builds this job's own
materials first (so a failure there stops the run before anything is destroyed), then destroys every
psgp2x_ actor and rebuilds the same plazas on the same blocks.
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
import city_plan as CP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "psgp2x_"
FOLDER = "City/Paradise/SculptureGardens2"
ASSETS = "/Game/City/Paradise/SculptureGardens2/Materials"

SITE_W, SITE_D = 6400.0, 4600.0        # one plaza terrace, 64 x 46 m
FLAT_TOL = 100.0                       # max traced ground spread under a site (cm)
WATER_TOL = 5.0
MAX_PLAZAS = 3
MAX_LIGHTS = 12

PLAZA_NAMES = ["ATELIER FIELD", "LUMEN GARDEN PLAZA", "THE ARC GREEN"]
CAFE_NAMES = ["THE SCULPTURE CAFE", "GRAVEL CAFE", "UPLIGHT KIOSK CAFE"]
SCULPT_TITLES = [
    ("Salt Column", "A. Hobryn"), ("Hollow Choir", "S. Prill"), ("Iron Bloom", "E. Undrell"),
    ("Glass Tide", "T. Callish"), ("Nine Turns", "R. Vexley"), ("Quiet Engine", "J. Fennick"),
    ("Paper Sea", "C. Brax"), ("Tide Bell", "M. Sollow"), ("Stone Accord", "L. Marren"),
    ("Counterweight", "D. Ilves"), ("North Figure", "P. Amara"), ("Field Harmonic", "N. Quill"),
    ("Low Veil", "H. Sorren"), ("Third Shore", "I. Vane"),
]
DISTRICT_ORDER = ["gardens", "campus", "lakeside", "wellness", "estates", "oldtown", "southwest",
                  "north", "west", "sports", "resort", "hillside", "techpark", "northwest"]

LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0}
M = {}
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


# ------------------------------------------------------------------ own materials
def make_mat(name, rgb, rough=0.6, metal=0.0, emit=None, opacity=None):
    """This job's own material under SculptureGardens2/Materials. An existing one is reused as
    created; a new one is built once (base colour, roughness, metallic, optional emissive wash
    and translucency) and flagged for instanced use."""
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is not None:
        return m
    m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log(f"  note: {name}: used_with_instanced_static_meshes not set ({e})")
    if opacity is not None:
        m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
        m.set_editor_property("two_sided", True)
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
    if opacity is not None:
        o = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 450)
        o.set_editor_property("r", float(opacity))
        mel.connect_material_property(o, "", MP.MP_OPACITY)
    mel.recompile_material(m)
    return m


def build_materials():
    """All materials for this job, made fresh in this job's own folder. None is shared."""
    M.update({
        "stone": make_mat("M_PSGP_Stone", (0.66, 0.66, 0.64), 0.75),            # pale terrace stone
        "paving": make_mat("M_PSGP_Paving", (0.54, 0.55, 0.54), 0.82),          # plaza field
        "band": make_mat("M_PSGP_Band", (0.15, 0.16, 0.17), 0.60),              # flush dark bands
        "stonedark": make_mat("M_PSGP_StoneDark", (0.27, 0.28, 0.29), 0.55),    # coping, caps, edging
        "gravel": make_mat("M_PSGP_Gravel", (0.60, 0.60, 0.58), 0.95),          # pale grey paths
        "lawn": make_mat("M_PSGP_Lawn", (0.065, 0.155, 0.050), 0.90),
        "soil": make_mat("M_PSGP_Soil", (0.030, 0.031, 0.031), 0.95),
        "marble": make_mat("M_PSGP_Marble", (0.84, 0.84, 0.82), 0.35),
        "black": make_mat("M_PSGP_Black", (0.020, 0.021, 0.023), 0.50, 0.30),
        "darkmetal": make_mat("M_PSGP_DarkMetal", (0.080, 0.085, 0.090), 0.40, 0.85),
        "steel": make_mat("M_PSGP_Steel", (0.60, 0.63, 0.66), 0.12, 1.0),
        "brass": make_mat("M_PSGP_Brass", (0.62, 0.45, 0.18), 0.30, 1.0),
        "teal": make_mat("M_PSGP_TealPaint", (0.055, 0.34, 0.37), 0.32, 0.60),   # painted steel accent
        "coral": make_mat("M_PSGP_CoralPaint", (0.62, 0.30, 0.23), 0.38, 0.50),  # painted steel accent
        "slat": make_mat("M_PSGP_Slat", (0.055, 0.058, 0.062), 0.55),           # bench slats
        "bark": make_mat("M_PSGP_Bark", (0.085, 0.086, 0.088), 0.90),           # charcoal bark
        "leaf": make_mat("M_PSGP_Leaf", (0.075, 0.195, 0.060), 0.85),
        "leaf2": make_mat("M_PSGP_LeafLime", (0.120, 0.260, 0.070), 0.85),
        "leaf3": make_mat("M_PSGP_LeafDeep", (0.050, 0.140, 0.050), 0.85),
        "glass": make_mat("M_PSGP_Glass", (0.68, 0.83, 0.88), 0.08, 0.0, emit=0.06, opacity=0.30),
        "bottle": make_mat("M_PSGP_Bottle", (0.10, 0.30, 0.18), 0.15, 0.0, opacity=0.65),
        "glow_warm": make_mat("M_PSGP_GlowWarm", (1.00, 0.82, 0.55), 0.40, 0.0, emit=2.0),
        "glow_white": make_mat("M_PSGP_GlowWhite", (0.95, 0.95, 0.92), 0.50, 0.0, emit=1.1),
        "lens": make_mat("M_PSGP_Lens", (1.00, 0.86, 0.62), 0.30, 0.0, emit=1.6),
        "fabric_cream": make_mat("M_PSGP_FabricCream", (0.82, 0.78, 0.68), 0.90),
        "fabric_sage": make_mat("M_PSGP_FabricSage", (0.42, 0.50, 0.43), 0.90),
        "panel": make_mat("M_PSGP_Panel", (0.045, 0.048, 0.052), 0.45, 0.40),
    })
    log(f"materials: {len(M)} own materials ready in {ASSETS}")
    return M


# ------------------------------------------------------------------ instancing
_sds = [None]


def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one engine mesh in one material."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        log(f"mesh {mesh} did not load: {label} skipped")
        return None
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)          # set first: a failure below still leaves a psgp2x_ actor to clean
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
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    try:
        for _m in comp.get_materials():
            if _m is not None:
                mel.set_base_material_usage(_m.get_base_material(),
                                            unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    except Exception as e:  # noqa: BLE001
        log(f"  note: ISM usage flag not set on {label}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("glow", "lens", "glass", "bottle")


class Batch:
    """Instances queued by (part label, mesh, material key). box/cyl/ell/cone take centre
    positions and full sizes on the 100 cm engine shapes; bar/seg join two world points."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in M:
            raise KeyError(f"material key {mk!r} is not a known material")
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

    def cone(self, label, mk, x, y, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, zc, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def bar(self, label, mk, p0, p1, w, h=None):
        """A straight square-section bar from world point p0 to p1 (positive pitch raises local +x)."""
        h = w if h is None else h
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.5 or min(w, h) < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
        self._put(label, CUBE, mk, xform((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0,
                                         yaw, pitch, 0.0, ln / 100.0, w / 100.0, h / 100.0))

    def seg(self, label, mk, p0, p1, r):
        """A cylinder (100 cm tall, axis z) stretched from world point p0 to p1."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.5 or r < 0.3:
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

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items(), key=lambda kv: (kv[0][0], kv[0][1], kv[0][2] or "")):
            shadow = not (mk and any(w in mk for w in NO_SHADOW))
            ism_actor(f"{label}_{mk or 'plain'}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      M[mk] if mk else None, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights queued")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (0 faces +x, -90 faces -y)."""
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                   unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_label(P + f"{label}_{SEQ['text']}")   # set first: a failure below still leaves a psgp2x_ actor
    SEQ["text"] += 1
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
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light does not need)."""
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
        return
    a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    a.set_actor_label(P + f"{label}_{SEQ['light']}")   # set first: a failure below still leaves a psgp2x_ actor
    SEQ["light"] += 1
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
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward (+x at yaw 0), ly left (+y at yaw 0), z up from oz.
    box()/cyl()/cone() take bottom/top heights above the frame; boxc()/ell()/rod() take a centre height."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0,
                   self.yaw + yaw, pitch, roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw + yaw, pitch, roll, ry)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred at (lx, ly, zc); pitch 90 lays its axis along local x."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def cone(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def seg(self, label, mk, p0, p1, r):
        """A cylinder between two frame-local points (lx, ly, z-above-oz)."""
        x0, y0 = self.world(p0[0], p0[1])
        x1, y1 = self.world(p1[0], p1[1])
        self.b.seg(label, mk, (x0, y0, self.oz + p0[2]), (x1, y1, self.oz + p1[2]), r)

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


def in_keepout(x, y):
    """True when x, y is inside the River Walk keep-out (never build there)."""
    if RWK is None:
        return False
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception:  # noqa: BLE001
        return False


# ------------------------------------------------------------------ small parts
def bollard(f, lx, ly, z0):
    """A slim black path bollard: foot plate, pole, brass collar, warm glowing head and steel cap."""
    f.box("boll_base", "black", lx, ly, z0 - 1.0, z0 + 2.0, 18.0, 18.0)
    f.cyl("boll_pole", "black", lx, ly, z0, z0 + 66.0, 5.5)
    f.cyl("boll_band", "brass", lx, ly, z0 + 59.0, z0 + 67.0, 6.5)
    f.cyl("boll_glass", "lens", lx, ly, z0 + 66.0, z0 + 83.0, 5.0)
    f.cyl("boll_cap", "black", lx, ly, z0 + 82.0, z0 + 89.0, 7.0)
    f.ell("boll_finial", "steel", lx, ly, z0 + 91.0, 4.0, 4.0, 2.5)
    bump("bollard lights")


def bench(f, lx, ly, z0, face_yaw):
    """A slatted bench facing `face_yaw`: five graphite seat slats and two back slats on black
    steel sled frames, standing on a dark stone foot pad. Legs bury 2 cm into their surface."""
    bf = f.sub(lx, ly, face_yaw, z0)
    for k in range(5):
        bf.box("bench_seat", "slat", 18.0 - k * 9.0, 0.0, 43.0, 46.8, 7.0, 190.0)
    for k in range(2):
        bf.box("bench_back", "slat", -24.0 - k * 2.0, 0.0, 62.0 + k * 17.0, 68.0 + k * 17.0, 3.0, 190.0, pitch=12.0)
    for yy in (-80.0, 80.0):
        bf.box("bench_frame", "darkmetal", 0.0, yy, -2.0, 44.0, 48.0, 6.0)
        bf.box("bench_frame", "darkmetal", 18.0, yy, 0.0, 43.0, 4.0, 4.0)
        bf.box("bench_frame", "darkmetal", -18.0, yy, 0.0, 43.0, 4.0, 4.0)
        bf.box("bench_frame", "darkmetal", -26.0, yy, 43.0, 82.0, 4.0, 4.0, pitch=12.0)
        bf.box("bench_frame", "darkmetal", 0.0, yy, 40.0, 43.0, 42.0, 3.0)
    bf.box("bench_foot", "stonedark", 0.0, 0.0, -2.0, 1.0, 56.0, 176.0)
    bump("benches")


def litter_bin(f, lx, ly, z0):
    """A round black litter bin with a steel rim and a domed lid."""
    f.cyl("bin_body", "black", lx, ly, z0 - 2.0, z0 + 70.0, 28.0)
    f.cyl("bin_rim", "steel", lx, ly, z0 + 68.0, z0 + 74.0, 30.0)
    f.ell("bin_lid", "darkmetal", lx, ly, z0 + 80.0, 30.0, 30.0, 10.0)
    f.box("bin_chute", "panel", lx + 26.0, ly, z0 + 54.0, z0 + 68.0, 4.0, 22.0)
    bump("litter bins")


def shrub_planter(f, rng, lx, ly, z0, yaw=0.0):
    """A low stone planter (four walls round visible soil) with a dark coping and shrub mounds."""
    pf = f.sub(lx, ly, yaw, z0)
    for s in (-1.0, 1.0):
        pf.box("planter_wall", "stone", 0.0, s * 49.0, 0.0, 38.0, 220.0, 12.0)
        pf.box("planter_wall", "stone", s * 104.0, 0.0, 0.0, 38.0, 12.0, 86.0)
        pf.box("planter_cope", "stonedark", 0.0, s * 49.0, 38.0, 42.0, 228.0, 16.0)
        pf.box("planter_cope", "stonedark", s * 104.0, 0.0, 38.0, 42.0, 16.0, 94.0)
    pf.box("planter_soil", "soil", 0.0, 0.0, 28.0, 39.0, 196.0, 86.0)
    for i in range(3):
        pf.ell("planter_shrub", rng.choice(("leaf", "leaf2", "leaf3")),
               -70.0 + i * 70.0, rng.choice((-22.0, 22.0)), 62.0, 42.0, 36.0, 30.0)
    bump("shrub planters")


def shade_tree(f, rng, lx, ly, z0, s=1.0):
    """A shade tree in a stone tree pit: soil disc in a stone ring with a dark coping, a leaning
    tapered trunk forking into three limbs, and a layered crown of ellipsoid leaf masses with
    recessed foot uplights. z0 is the lawn top the pit stands on."""
    f.cyl("tree_ring", "stone", lx, ly, z0, z0 + 16.0, 98.0)
    f.cyl("tree_cope", "stonedark", lx, ly, z0 + 16.0, z0 + 20.0, 102.0)
    f.cyl("tree_soil", "soil", lx, ly, z0 + 14.0, z0 + 19.0, 84.0)
    fork = (lx + rng.uniform(-12.0, 12.0) * s, ly + rng.uniform(-12.0, 12.0) * s, z0 + 235.0 * s)
    f.seg("tree_trunk", "bark", (lx, ly, z0 + 10.0), fork, 20.0 * s)
    f.seg("tree_trunk", "bark", (lx, ly, z0 + 110.0 * s),
          ((lx + fork[0]) / 2.0, (ly + fork[1]) / 2.0, z0 + 165.0 * s), 15.0 * s)
    for k in range(3):
        a = k * 120.0 + rng.uniform(-25.0, 25.0)
        ex, ey = rel(fork[0], fork[1], a, rng.uniform(120.0, 165.0) * s, 0.0)
        f.seg("tree_limb", "bark", fork, (ex, ey, fork[2] + rng.uniform(95.0, 130.0) * s), 8.0 * s)
    crown = [(0.0, 0.0, 405.0, 185.0, 170.0, 120.0), (-120.0, 60.0, 350.0, 130.0, 120.0, 95.0),
             (125.0, -55.0, 360.0, 135.0, 120.0, 95.0), (30.0, 130.0, 340.0, 120.0, 110.0, 90.0),
             (-40.0, -125.0, 345.0, 120.0, 110.0, 90.0)]
    for (dx, dy, dz, rx, ry, rz) in crown:
        f.ell("tree_crown", rng.choice(("leaf", "leaf2", "leaf3")),
              lx + dx * s, ly + dy * s, z0 + dz * s, rx * s, ry * s, rz * s, yaw=rng.uniform(0.0, 180.0))
    for k in range(2):
        ux, uy = rel(lx, ly, k * 180.0 + rng.uniform(-30.0, 30.0), 130.0, 0.0)
        f.cyl("tree_uplight", "darkmetal", ux, uy, z0, z0 + 5.0, 10.0)
        f.cyl("tree_lens", "lens", ux, uy, z0 + 5.0, z0 + 7.0, 7.0)
    bump("shade trees")


# ------------------------------------------------------------------ sculptures
def sculpture(f, lx, ly, facing, kind, title, artist):
    """One large abstract sculpture on a paved pad and a moulded plinth (f is the plaza frame, oz at
    the paving top; the lawn top is 4 cm above it and the pad top 10 cm above it). The plaque faces
    `facing` degrees, toward the paths; the piece itself is turned the way its profile reads best."""
    pad_top = 10.0
    f.box("sculp_pad", "stone", lx, ly, -2.0, pad_top, 560.0, 560.0)
    sf0 = f.sub(lx, ly, 0.0, pad_top)
    for s in (-1.0, 1.0):                        # dark pad edge strips, butted at the corners
        sf0.box("sculp_pad_edge", "stonedark", 0.0, s * 268.0, 0.0, 3.5, 560.0, 24.0)
        sf0.box("sculp_pad_edge", "stonedark", s * 268.0, 0.0, 0.0, 3.5, 24.0, 512.0)
    off = 90.0 if kind in (2, 6) else 0.0        # arch and fin wave read from the side
    sf = f.sub(lx, ly, facing + off, pad_top)
    sf.box("sculp_plinth_base", "stonedark", 0.0, 0.0, 0.0, 10.0, 320.0, 320.0)
    sf.box("sculp_plinth", "marble", 0.0, 0.0, 10.0, 86.0, 280.0, 280.0)
    sf.box("sculp_plinth_cornice", "marble", 0.0, 0.0, 86.0, 96.0, 300.0, 300.0)
    sf.box("sculp_cap", "stonedark", 0.0, 0.0, 96.0, 108.0, 300.0, 300.0)
    sf.box("sculp_cap_edge", "brass", 0.0, 0.0, 108.0, 110.0, 284.0, 284.0)
    t = 110.0
    if kind == 0:                                # a twisting stack of shrinking marble slabs
        w = 215.0
        for k in range(5):
            mk = "marble" if k % 2 == 0 else "teal"
            sf.boxc("sculp_twist", mk, 0.0, 0.0, t + 45.0, w, w * 0.72, 90.0, yaw=k * 16.0)
            sf.boxc("sculp_spacer", "steel", 0.0, 0.0, t + 91.5, w * 0.5, w * 0.36, 3.0, yaw=k * 16.0)
            t += 93.0
            w *= 0.82
        sf.ell("sculp_tip", "brass", 0.0, 0.0, t + 14.0, 16.0, 16.0, 16.0)
    elif kind == 1:                              # a standing steel ring in the y-z plane on a stem
        r, n, cz = 175.0, 14, t + 305.0
        sf.cyl("sculp_collar", "stonedark", 0.0, 0.0, t, t + 22.0, 70.0)
        sf.cyl("sculp_collar2", "brass", 0.0, 0.0, t + 22.0, t + 30.0, 52.0)
        sf.cyl("sculp_stem", "steel", 0.0, 0.0, t + 30.0, t + 135.0, 10.0)
        for k in range(n):
            a0 = math.radians(360.0 * k / n)
            a1 = math.radians(360.0 * (k + 1) / n)
            p0 = (0.0, r * math.cos(a0), cz + r * math.sin(a0))
            p1 = (0.0, r * math.cos(a1), cz + r * math.sin(a1))
            wx0, wy0 = sf.world(p0[0], p0[1])
            wx1, wy1 = sf.world(p1[0], p1[1])
            wz0, wz1 = sf.oz + p0[2], sf.oz + p1[2]
            dx, dy, dz = wx1 - wx0, wy1 - wy0, wz1 - wz0
            ln = math.sqrt(dx * dx + dy * dy + dz * dz)
            if ln < 1e-6:
                continue
            ux, uy, uz = dx / ln, dy / ln, dz / ln
            ext = 13.0                           # stretch each chord past both ends: joints stay closed
            f.b.bar("sculp_ring", "steel",
                    (wx0 - ux * ext, wy0 - uy * ext, wz0 - uz * ext),
                    (wx1 + ux * ext, wy1 + uy * ext, wz1 + uz * ext), 13.0)
    elif kind == 2:                              # a marble arch: two piers, mouldings and a lintel
        for s in (-1.0, 1.0):
            sf.box("sculp_pierbase", "stonedark", s * 105.0, 0.0, t, t + 12.0, 120.0, 120.0)
            sf.box("sculp_pier", "marble", s * 105.0, 0.0, t + 12.0, t + 408.0, 90.0, 90.0)
            sf.box("sculp_piercap", "marble", s * 105.0, 0.0, t + 408.0, t + 424.0, 110.0, 110.0)
        sf.box("sculp_lintel", "marble", 0.0, 0.0, t + 424.0, t + 514.0, 480.0, 96.0)
        sf.box("sculp_keystone", "marble", 0.0, 0.0, t + 424.0, t + 530.0, 60.0, 100.0)
        sf.ell("sculp_boss", "brass", 0.0, 0.0, t + 544.0, 18.0, 18.0, 18.0)
    elif kind == 3:                              # a black orb on a drum with a brass equator band
        sf.cyl("sculp_drum", "black", 0.0, 0.0, t, t + 110.0, 92.0)
        sf.cyl("sculp_drumring", "brass", 0.0, 0.0, t + 110.0, t + 120.0, 94.0)
        sf.ell("sculp_orb", "black", 0.0, 0.0, t + 272.0, 152.0, 152.0, 152.0)
        sf.cyl("sculp_band", "brass", 0.0, 0.0, t + 264.0, t + 280.0, 154.0)
    elif kind == 4:                              # three fanned glass sails in a steel base rail
        sf.box("sculp_sailrail", "steel", 0.0, 0.0, t, t + 36.0, 90.0, 350.0)
        sf.box("sculp_sailcap", "brass", 0.0, 0.0, t + 36.0, t + 42.0, 76.0, 330.0)
        for a in (-18.0, 0.0, 18.0):
            vf = sf.sub(0.0, 0.0, a, t)
            vf.box("sculp_sail", "glass", 0.0, 0.0, 42.0, 440.0, 12.0, 270.0)
            wx0, wy0 = vf.world(0.0, -136.0)
            wx1, wy1 = vf.world(0.0, -136.0)
            f.b.bar("sculp_sailframe", "steel", (wx0, wy0, vf.oz + 42.0), (wx1, wy1, vf.oz + 440.0), 8.0)
            wx0, wy0 = vf.world(0.0, 136.0)
            wx1, wy1 = vf.world(0.0, 136.0)
            f.b.bar("sculp_sailframe", "steel", (wx0, wy0, vf.oz + 42.0), (wx1, wy1, vf.oz + 440.0), 8.0)
            wx, wy = vf.world(0.0, 0.0)
            f.b.box("sculp_sailtop", "steel", wx, wy, vf.oz + 440.0, 18.0, 284.0, 8.0, yaw=vf.yaw)
    elif kind == 5:                              # alternating marble and black cubes split by brass slabs
        y = t
        s = 152.0
        offs = ((0.0, 0.0), (22.0, -16.0), (-18.0, 14.0), (14.0, 10.0), (-10.0, -8.0), (6.0, 4.0))
        for k, (ox, oy) in enumerate(offs):
            mk = "marble" if k % 2 == 0 else "black"
            sf.boxc("sculp_cube", mk, ox, oy, y + s / 2.0, s, s, s)
            y += s
            sf.box("sculp_slab", "brass", ox, oy, y, y + 8.0, s + 12.0, s + 12.0)
            y += 8.0
            s *= 0.88
        sf.ell("sculp_cubetip", "steel", offs[-1][0], offs[-1][1], y + 10.0, 9.0, 9.0, 9.0)
    elif kind == 6:                              # a wave of stone fins on a dark base block
        sf.box("sculp_finbase", "stonedark", 0.0, 0.0, 0.0, t + 20.0, 560.0, 110.0)
        sf.box("sculp_finrail", "brass", 0.0, 0.0, t + 20.0, t + 24.0, 540.0, 70.0)
        for k in range(7):
            h = 210.0 + 230.0 * math.sin(math.pi * k / 6.0)
            mk = "marble" if k % 2 else "teal"
            sf.box("sculp_fin", mk, -240.0 + k * 80.0, 0.0, t + 24.0, t + 24.0 + h, 42.0, 66.0)
    else:                                        # three steel discs of rising height on rods
        for dy, h, r in ((-128.0, 300.0, 96.0), (0.0, 392.0, 116.0), (128.0, 326.0, 102.0)):
            sf.cyl("sculp_rod", "steel", 0.0, dy, t, t + h - r + 12.0, 7.0)
            sf.cyl("sculp_rodbase", "stonedark", 0.0, dy, t, t + 10.0, 20.0)
            sf.rod("sculp_disc", "steel", 0.0, dy, t + h, 18.0, r, pitch=90.0)
            sf.rod("sculp_dischub", "brass", 0.0, dy, t + h, 20.0, 16.0, pitch=90.0)
    # plaque on the plinth face toward the paths, with its title just in front of the face
    pf = f.sub(lx, ly, facing, pad_top)
    pf.box("sculp_plaqframe", "brass", 141.0, 0.0, 26.0, 60.0, 2.5, 184.0)
    pf.box("sculp_plaque", "panel", 143.0, 0.0, 28.0, 58.0, 2.0, 176.0)
    pf.text("sculp_title", f"{title} - {artist}", 145.0, 0.0, 43.0, 12.0, (238, 238, 240))
    for s in (-1.0, 1.0):                        # ground uplights flanking the plaque face
        pf.cyl("sculp_uplight", "darkmetal", 225.0, s * 95.0, -6.0, 2.0, 14.0)
        pf.cyl("sculp_lens", "lens", 225.0, s * 95.0, 2.0, 4.5, 10.0)
    bump("sculptures")


# ------------------------------------------------------------------ cafe kiosk
def cafe_table(f, lx, ly, z0, yaw, umbrella=False):
    """A round cafe table with two chairs facing it and an optional umbrella."""
    tf = f.sub(lx, ly, yaw, z0)
    tf.cyl("ctab_base", "darkmetal", 0.0, 0.0, 0.0, 4.0, 26.0)
    tf.cyl("ctab_stem", "darkmetal", 0.0, 0.0, 4.0, 70.0, 5.0)
    tf.cyl("ctab_top", "marble", 0.0, 0.0, 70.0, 76.0, 46.0)
    for a in (0.0, 180.0):
        cf = tf.sub(0.0, 0.0, a, 0.0)
        cf.box("chair_seat", "fabric_sage", 100.0, 0.0, 42.0, 48.0, 42.0, 42.0)
        cf.box("chair_back", "fabric_sage", 122.0, 0.0, 48.0, 92.0, 4.0, 42.0)
        for dy in (-16.0, 16.0):
            cf.box("chair_leg", "darkmetal", 86.0, dy, 0.0, 42.0, 4.0, 4.0)
            cf.box("chair_leg", "darkmetal", 114.0, dy, 0.0, 42.0, 4.0, 4.0)
    if umbrella:
        tf.cyl("umb_pole", "darkmetal", 0.0, 0.0, 70.0, 238.0, 3.5)
        tf.cone("umb_cloth", "fabric_cream", 0.0, 0.0, 196.0, 240.0, 125.0)
        tf.ell("umb_finial", "brass", 0.0, 0.0, 246.0, 6.0, 6.0, 6.0)
    tf.cyl("ctab_candle", "lens", 14.0, -10.0, 76.0, 84.0, 4.0)
    bump("cafe tables")


def festoon(b, p0, p1, sag=45.0, step=260.0):
    """A sagging festoon wire with warm bulbs between two world points (above head height)."""
    ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
                    p0[2] + (p1[2] - p0[2]) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        b.bar("fest_wire", "black", a, c, 2.0)
    for i, p in enumerate(pts[1:-1]):
        b.ell("fest_bulb", "glow_warm" if i % 3 else "lens", p[0], p[1], p[2] - 9.0, 4.0, 4.0, 5.5)
    bump("festoon spans")


def build_cafe(f, rng, lx, ly, yaw, name):
    """A kiosk cafe on the north-east lawn, front (+lx local) facing `yaw` toward the cross path:
    posts and glass sides, a stone counter with a back bar, lit bottle shelves, stools, two terrace
    tables with chairs (one under an umbrella), a dark fascia with a lit name sign under a pale
    stone roof, and a festoon span. f is the plaza frame (oz at the paving top); the lawn top is
    4 cm above it and the cafe pad top 10 cm above it."""
    kf = f.sub(lx, ly, yaw, 4.0)
    kf.box("cafe_pad", "paving", 0.0, 0.0, -4.0, 6.0, 1080.0, 800.0)
    for s in (-1.0, 1.0):                        # pad band, butted at the corners
        kf.box("cafe_padband", "band", 0.0, s * 392.0, 6.0, 8.5, 1080.0, 16.0)
        kf.box("cafe_padband", "band", s * 532.0, 0.0, 6.0, 8.5, 16.0, 768.0)
    for px in (190.0, -190.0):
        for py in (150.0, -150.0):
            kf.box("cafe_foot", "stonedark", px, py, 6.0, 18.0, 40.0, 40.0)
            kf.box("cafe_post", "black", px, py, 18.0, 314.0, 12.0, 12.0)
            kf.box("cafe_postcap", "brass", px, py, 308.0, 314.0, 16.0, 16.0)
    # back wall, steel mirror plate and rail behind the back bar
    kf.box("cafe_back", "marble", -198.0, 0.0, 6.0, 300.0, 8.0, 300.0)
    kf.box("cafe_backmirror", "steel", -193.0, 0.0, 250.0, 296.0, 2.0, 260.0)
    kf.box("cafe_backrail", "black", -188.0, 0.0, 100.0, 108.0, 16.0, 300.0)
    # counter: stone body, marble top, dark kick and a brass strip; back bar with lit shelves
    kf.box("cafe_counter", "stone", 60.0, 0.0, 6.0, 104.0, 44.0, 300.0)
    kf.box("cafe_countertop", "marble", 60.0, 0.0, 104.0, 112.0, 64.0, 316.0)
    kf.box("cafe_kick", "darkmetal", 84.0, 0.0, 6.0, 22.0, 4.0, 296.0)
    kf.box("cafe_strip", "brass", 83.0, 0.0, 96.0, 104.0, 3.0, 300.0)
    kf.box("cafe_backbar", "darkmetal", -150.0, 0.0, 6.0, 120.0, 36.0, 280.0)
    for z in (70.0, 118.0):
        kf.box("cafe_shelf", "steel", -150.0, 0.0, z, z + 4.0, 30.0, 260.0)
        kf.box("cafe_shelfglow", "glow_warm", -150.0, 0.0, z + 4.0, z + 6.0, 22.0, 250.0)
        for k in range(6):
            kf.cyl("cafe_bottle", "bottle" if k % 2 else "teal", -150.0, -110.0 + k * 44.0, z + 6.0, z + 34.0, 6.0)
    for yy in (-100.0, 0.0, 100.0):
        kf.cyl("cafe_stool_seat", "fabric_sage", 150.0, yy, 62.0, 70.0, 23.0)
        kf.cyl("cafe_stool_stem", "darkmetal", 150.0, yy, 8.0, 62.0, 4.0)
        kf.cyl("cafe_stool_base", "darkmetal", 150.0, yy, 6.0, 10.0, 18.0)
        kf.cyl("cafe_goblet", "glass", 62.0, yy + 42.0, 112.0, 124.0, 7.0)
    # glass side walls with rails and mullions; the front bays stay open
    for s in (-1.0, 1.0):
        kf.box("cafe_glass", "glass", -55.0, s * 150.0, 66.0, 266.0, 270.0, 3.0)
        kf.box("cafe_glassrail", "black", -55.0, s * 150.0, 50.0, 66.0, 280.0, 10.0)
        kf.box("cafe_glassrail", "black", -55.0, s * 150.0, 266.0, 282.0, 280.0, 10.0)
        for mx in (-140.0, -40.0, 60.0):
            kf.box("cafe_mullion", "darkmetal", mx, s * 150.0, 66.0, 266.0, 6.0, 8.0)
    # roof: dark fascia band under a pale stone slab, one warm light inside
    kf.box("cafe_fascia", "black", 225.0, 0.0, 292.0, 314.0, 10.0, 380.0)
    kf.box("cafe_fascia", "black", -225.0, 0.0, 292.0, 314.0, 10.0, 380.0)
    for s in (-1.0, 1.0):
        kf.box("cafe_fascia", "black", 0.0, s * 195.0, 292.0, 314.0, 440.0, 10.0)
    kf.box("cafe_roof", "marble", 0.0, 0.0, 314.0, 328.0, 480.0, 400.0)
    kf.box("cafe_roofedge", "brass", 0.0, 0.0, 328.0, 330.5, 466.0, 386.0)
    kf.cyl("cafe_can", "black", 0.0, 0.0, 292.0, 314.0, 18.0)
    kf.cyl("cafe_lens", "lens", 0.0, 0.0, 288.0, 292.0, 14.0)
    kf.light("cafe_light", 0.0, 0.0, 270.0, 200.0, 950.0)
    kf.box("cafe_signface", "glow_white", 232.0, 0.0, 294.0, 312.0, 3.0, 310.0)
    kf.text("cafe_name", name, 235.0, 0.0, 303.0, 15.0, (52, 52, 56))
    # terrace tables in front of the counter, one under an umbrella; festoon poles clear of it
    cafe_table(kf, 350.0, -170.0, 6.0, 20.0, umbrella=True)
    cafe_table(kf, 350.0, 170.0, 6.0, -20.0)
    tops = []
    for sy in (-330.0, 330.0):
        kf.cyl("fest_pole", "black", 500.0, sy, 6.0, 270.0, 4.0)
        kf.ell("fest_polefin", "glow_warm", 500.0, sy, 276.0, 6.0, 6.0, 6.0)
        wx, wy = kf.world(500.0, sy)
        tops.append((wx, wy, kf.oz + 270.0))
    festoon(f.b, tops[0], tops[1], sag=40.0)
    bump("cafe kiosks")


# ------------------------------------------------------------------ one plaza
def build_plaza(local, cx, cy, pz_top, foot, gz_out, plaza_name, cafe_name, rng, plaza_idx):
    """Build one whole sculpture garden plaza into the sub-batch `local` (the caller claimed the site)."""
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    f = Frame(local, cx, cy, pz_top, 0.0)
    foot_rel = foot - pz_top
    # terrace body and the paved field on it (paving top is the frame's z 0)
    f.box("terrace_body", "stone", 0.0, 0.0, foot_rel, -10.0, 2 * hw, 2 * hd)
    f.box("pave_field", "paving", 0.0, 0.0, -10.0, 0.0, 2 * hw, 2 * hd)
    # flush dark paving bands, tops 1.5 cm over the field (never coplanar with it)
    for by in (-1200.0, -600.0, 600.0, 1200.0):
        f.box("pave_band", "band", 0.0, by, -1.0, 1.5, 2 * hw - 60.0, 28.0)
    for bx in (-2700.0, -1800.0, -900.0, 900.0, 1800.0, 2700.0):
        f.box("pave_band", "band", bx, 0.0, -1.0, 2.0, 28.0, 2 * hd - 60.0)
    # kerb ring on the edge with a dark coping; the south run leaves the 500 cm gate gap
    f.box("kerb_n", "stone", 0.0, hd - 15.0, 0.0, 22.0, 2 * hw, 30.0)
    f.box("kerb_s_w", "stone", (-hw - 250.0) / 2.0, -hd + 15.0, 0.0, 22.0, hw - 250.0, 30.0)
    f.box("kerb_s_e", "stone", (250.0 + hw) / 2.0, -hd + 15.0, 0.0, 22.0, hw - 250.0, 30.0)
    for s in (-1.0, 1.0):
        f.box("kerb_side", "stone", s * (hw - 15.0), 0.0, 0.0, 22.0, 30.0, 2 * hd - 60.0)
    f.box("kerb_cope_n", "stonedark", 0.0, hd - 15.0, 22.0, 26.0, 2 * hw, 34.0)
    f.box("kerb_cope_s_w", "stonedark", (-hw - 250.0) / 2.0, -hd + 15.0, 22.0, 26.0, hw - 250.0, 34.0)
    f.box("kerb_cope_s_e", "stonedark", (250.0 + hw) / 2.0, -hd + 15.0, 22.0, 26.0, hw - 250.0, 34.0)
    for s in (-1.0, 1.0):
        f.box("kerb_cope_side", "stonedark", s * (hw - 15.0), 0.0, 22.0, 26.0, 34.0, 2 * hd - 64.0)
    # gate piers flanking the south opening, with brass caps and warm lanterns
    for s in (-1.0, 1.0):
        f.box("gate_pier", "stone", s * 282.0, -hd + 15.0, 0.0, 150.0, 64.0, 64.0)
        f.box("gate_piercap", "stonedark", s * 282.0, -hd + 15.0, 150.0, 164.0, 78.0, 78.0)
        f.box("gate_pierband", "brass", s * 282.0, -hd + 15.0, 164.0, 168.0, 70.0, 70.0)
        f.box("gate_lantern", "glow_warm", s * 282.0, -hd + 15.0, 168.0, 190.0, 34.0, 34.0)
        f.box("gate_lanterncap", "darkmetal", s * 282.0, -hd + 15.0, 190.0, 196.0, 44.0, 44.0)
    # gate steps down to the traced ground outside (treads 36 cm, risers up to 17 cm)
    drop = pz_top - gz_out
    if drop >= 25.0:
        n = int(math.ceil(drop / 17.0))
        rise = drop / n
        for k in range(n):
            f.box("gate_step", "stone", 0.0, -hd - 18.0 - 36.0 * k, foot_rel,
                  -rise * (k + 1), 440.0, 36.0)
        bump("gate step flights")
    f.box("gate_threshold", "paving", 0.0, -hd + 40.0, 0.0, 5.0, 500.0, 80.0)
    # entrance sign just inside the gate, on the west lawn, facing the arriving visitor (south)
    f.box("sign_base", "stone", -750.0, -2080.0, 0.0, 90.0, 700.0, 80.0)
    for sx in (-1030.0, -470.0):
        f.box("sign_post", "darkmetal", sx, -2071.0, 90.0, 168.0, 14.0, 14.0)
    f.box("sign_panel", "panel", -750.0, -2060.0, 100.0, 168.0, 620.0, 8.0)
    f.box("sign_glowband", "glow_warm", -750.0, -2065.0, 90.0, 100.0, 620.0, 2.0)
    f.text("sign_name", plaza_name, -750.0, -2067.0, 134.0, 28.0, (255, 244, 224), yaw=-90.0)
    f.box("sign_cap", "stone", -750.0, -2060.0, 168.0, 180.0, 720.0, 80.0)
    for sx in (-1030.0, -470.0):
        f.cyl("sign_uplight", "darkmetal", sx, -2124.0, 0.0, 8.0, 13.0)
        f.cyl("sign_lens", "lens", sx, -2124.0, 8.0, 10.5, 9.0)
    bump("entrance signs")
    # gravel paths: an east-west spine and a north-south cross stopping at the spine's edges,
    # so no two gravel tops overlap. All gravel tops are 8 cm over the paving.
    f.box("path_spine", "gravel", 0.0, 0.0, 0.0, 8.0, 6340.0, 340.0)
    for s in (-1.0, 1.0):
        f.box("path_cross", "gravel", 0.0, s * 1220.0, 0.0, 8.0, 340.0, 2100.0)
    # lawn panels in the four quadrants, tops 4 cm over the paving field
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("lawn", "lawn", sx * 1635.0, sy * 1185.0, -2.0, 4.0, 2830.0, 1930.0)
            # stone edging along the path-facing edges of each lawn (tops 12 cm, over the lawn)
            f.box("lawn_edge", "stonedark", sx * 232.0, sy * 1185.0, 0.0, 12.0, 24.0, 1930.0)
            f.box("lawn_edge", "stonedark", sx * 1635.0, sy * 232.0, 0.0, 12.0, 2830.0, 24.0)
    # centre medallion and wayfinding totem at the crossing's north-east lawn corner
    f.cyl("medallion", "stonedark", 0.0, 0.0, 8.0, 11.0, 300.0)
    f.cyl("medallion_boss", "brass", 0.0, 0.0, 11.0, 11.6, 58.0)
    for k in range(8):
        rx, ry = rel(0.0, 0.0, k * 45.0, 158.0, 0.0)
        f.box("medallion_ray", "brass", rx, ry, 11.0, 11.4, 200.0, 12.0, yaw=k * 45.0)
    f.light("centre_light", 0.0, 0.0, 150.0, 140.0, 800.0)
    f.box("totem_base", "stonedark", 460.0, 460.0, 4.0, 18.0, 260.0, 60.0)
    f.box("totem_body", "black", 460.0, 460.0, 18.0, 176.0, 180.0, 22.0)
    f.box("totem_glow", "glow_white", 460.0, 447.0, 120.0, 168.0, 150.0, 3.0)
    f.text("totem_text", "SCULPTURE GARDEN", 460.0, 443.0, 144.0, 13.0, (52, 52, 56), yaw=-90.0)
    f.box("totem_cap", "brass", 460.0, 460.0, 176.0, 184.0, 200.0, 36.0)
    bump("wayfinding totems")
    # sculptures: two per quadrant except the north-east outer spot, which is the cafe kiosk
    spots = []
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            spots.append((sx * 950.0, sy * 800.0))                  # inner, facing the crossing
            if not (sx > 0 and sy > 0):
                spots.append((sx * 2100.0, sy * 1450.0))            # outer, facing the crossing
    for i, (lx, ly) in enumerate(spots):
        facing = math.degrees(math.atan2(-ly, -lx))
        kind = (i * 3 + plaza_idx * 2) % 8
        title, artist = SCULPT_TITLES[(i * 2 + plaza_idx * 3) % len(SCULPT_TITLES)]
        sculpture(f, lx, ly, facing, kind, title, artist)
    cafe_yaw = math.degrees(math.atan2(-1450.0, -2300.0))
    build_cafe(f, rng, 2300.0, 1450.0, cafe_yaw, cafe_name)
    # benches: four facing the inner sculptures across the cross/spine paths, two facing the gate
    bench(f, -950.0, 285.0, 4.0, 90.0)
    bench(f, 950.0, 285.0, 4.0, 90.0)
    bench(f, -950.0, -285.0, 4.0, -90.0)
    bench(f, 950.0, -285.0, 4.0, -90.0)
    bench(f, -420.0, -1900.0, 4.0, -90.0)
    bench(f, 420.0, -1900.0, 4.0, -90.0)
    # bollard path lights along the spine and cross paths (on the lawn edge, 4 cm over the paving)
    for by in (-1650.0, -750.0, 750.0, 1650.0):
        bollard(f, -280.0, by, 4.0)
        bollard(f, 280.0, by, 4.0)
    for bx in (-1650.0, -750.0, 750.0, 1650.0):
        bollard(f, bx, 280.0, 4.0)
        bollard(f, bx, -280.0, 4.0)
    # shade trees: the NW, SW and SE lawn corners, the east lawn edge, and two flanking the gate path
    shade_tree(f, rng, -2850.0, 1950.0, 4.0, rng.uniform(0.95, 1.12))
    shade_tree(f, rng, -2850.0, -1950.0, 4.0, rng.uniform(0.90, 1.08))
    shade_tree(f, rng, 2850.0, -1950.0, 4.0, rng.uniform(0.92, 1.10))
    shade_tree(f, rng, 2850.0, 650.0, 4.0, rng.uniform(0.88, 1.02))
    shade_tree(f, rng, -1150.0, -1950.0, 4.0, rng.uniform(0.85, 1.0))
    shade_tree(f, rng, 1150.0, -1950.0, 4.0, rng.uniform(0.85, 1.0))
    # shrub planters flanking the gate path, bins beside them
    shrub_planter(f, rng, -650.0, -1850.0, 4.0)
    shrub_planter(f, rng, 650.0, -1850.0, 4.0)
    litter_bin(f, -460.0, -1780.0, 4.0)
    litter_bin(f, 460.0, -1780.0, 4.0)
    bump("sculpture garden plazas")


# ------------------------------------------------------------------ one plaza on one block
def try_block(b, clear, block, district, plaza_name, cafe_name, rng, plaza_idx):
    """Try the block's centre as a sculpture garden plaza site. Returns the centre or None."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    gx, gd = hw + 300.0, hd + 300.0
    if (cx - gx < x0 + 500.0 or cx + gx > x1 - 500.0
            or cy - gd < y0 + 500.0 or cy + gd > y1 - 500.0):
        return None
    for qx, qy in ((cx - gx, cy - gd), (cx + gx, cy - gd), (cx - gx, cy + gd),
                   (cx + gx, cy + gd), (cx, cy), (cx, cy - hd - 180.0)):
        if in_keepout(qx, qy):
            log(f"skip {block} ({district}): inside the River Walk keep-out")
            return None
    pts = [(cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd), (cx + hw, cy + hd),
           (cx, cy), (cx - hw, cy), (cx + hw, cy), (cx, cy - hd), (cx, cy + hd),
           (cx, cy - hd - 180.0)]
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
    foot = min(zs) - 120.0
    if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 900.0,
                          what=f"sculpture garden plaza {block} ({district})"):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        build_plaza(local, cx, cy, gz + 2.0, foot, zs[-1], plaza_name, cafe_name, rng, plaza_idx)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"plaza FAILED on {block} ({district}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 900.0)
    b.merge(local)
    log(f"built {plaza_name} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, paving {gz + 2.0:.0f})")
    return (cx, cy)


# ------------------------------------------------------------------ run
def run():
    build_materials()             # before anything is destroyed: a failure here stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    built = []                    # (district, block, cx, cy)

    for district in DISTRICT_ORDER:
        if len(built) >= MAX_PLAZAS:
            break
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        placed_here = False
        for block in sorted(blocks, key=OP.seed):
            rng = random.Random(OP.seed(P + block))
            plaza_name = PLAZA_NAMES[len(built) % len(PLAZA_NAMES)]
            cafe_name = CAFE_NAMES[len(built) % len(CAFE_NAMES)]
            at = try_block(batch, clear, block, district, plaza_name, cafe_name, rng, len(built))
            if at is not None:
                built.append((district, block, at[0], at[1]))
                placed_here = True
                break
        if not placed_here:
            SKIPPED.append(f"{district} (nothing fitted)")
            log(f"{district}: no block had room for a sculpture garden plaza")
        else:
            log(f"{district}: sculpture garden plaza placed ({len(built)}/{MAX_PLAZAS})")

    batch.flush()
    log(f"plazas built: {len(built)}/{MAX_PLAZAS} " +
        (", ".join(f"{PLAZA_NAMES[i % len(PLAZA_NAMES)]} ({d} {blk})"
                   for i, (d, blk, _, _) in enumerate(built)) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if len(built) < MAX_PLAZAS:
        log(f"ERROR: only {len(built)} sculpture garden plaza(s) built; job 1088 asks for open plazas "
            "with large abstract sculptures, benches, shade trees and a kiosk cafe (every park "
            "district was tried; see the skip lines above)")
    log(f"nothing hidden, nothing moved, nothing removed except {P} actors from the previous run")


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
