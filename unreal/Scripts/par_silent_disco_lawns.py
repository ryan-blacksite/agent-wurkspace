"""par_silent_disco_lawns: silent disco lawns (SWARM.md job 1126).

SWARM.md job table, row 1126, word for word:
"| 1126 | `par_silent_disco_lawns` | Silent disco lawns: glowing lawns with DJ pods, light poles
and lounge beanbags | `psdlx_` | `City/Paradise/SilentDisco` |  | open |"

Governing text (unreal/Jobs/RULES.md and the SWARM.md build-out rules, which bind this job):
- Additions only. Nothing already built is replaced, moved, hidden or destroyed. The only actors
  destroyed are this script's own `psdlx_` prefix, at the start of the run. Removes: nothing.
- Every spot is checked first with `city_clear.Clearance(own_prefix="psdlx_")`; a spot that is not
  clear is skipped and logged. Everything stands on `clear.ground(x, y)`, never on a guessed height.
- Stay in the job's places: open lawn sites on empty block centres in the park-friendly outskirts
  districts (found at run time from `outskirts_plan.py`, so nothing lands on a street), clear of the
  River Walk keep-out, clear of Ryan's tower and the bay water (both inside city_clear's protected
  checks), and clear of the three empty downtown lots reserved for later towers (no downtown block
  is ever tried). Keep out of the tower and office folders entirely.
- No level file is saved by this script and it never destroys an asset. New materials are this job's
  own, created only under /Game/City/Paradise/SilentDisco/Materials; no shared material is edited.
- Look: pale stone, dark metal, glass and glowing lawns in teal, cyan, pink and violet; no browns,
  no wood, real proportions, invented names only, no people, no real brands.

What it builds (label prefix psdlx_, actor folder City/Paradise/SilentDisco; engine shapes and this
job's own materials only, repeated parts instanced one ISM actor per part):
- Up to three silent disco lawns, one per district at most, on the first empty block centre found at
  run time in the districts tried in this order: gardens, campus, lakeside, wellness, resort,
  southwest, music, oldtown, northwest, west. A site is a level paved terrace 56 x 40 m centred in a
  90 m block, traced dry land varying at most 150 cm, fully clear over its checked apron, and clear
  of the River Walk keep-out. A district with no fitting block is logged and the next is tried; a
  lawn that cannot be built is skipped whole.
- Each lawn: a stone terrace with a kerb ring, a gated south entrance (stone gate piers with warm
  lanterns, steps down to the traced ground outside the gate, a lit entrance sign with the lawn's
  invented name) and a gravel entrance walk; one big glowing lawn (emissive turf with lighter mowing
  stripes and a neon edge strip in the site's accent colour) with beanbag lounge clusters and low
  drinks tables on it, all facing the DJ pod; a dark tiled dance apron between the lawn and the pod
  with lit seams; a raised DJ pod at the east end (riser deck, counter with a lit front and two
  platters and a mixer, two speaker stacks angled in at the front corners, stools, and a back glow
  wall with the DJ's lit invented name under a brass cap); six tall light poles round the lawn with
  glowing heads, festoon strings between their tops, and a small light rig on the pod; a headphone
  hire kiosk at the west end (posts, glass sides, counter, shelves of headphone boxes with glowing
  dots, a lit name fascia); benches facing the pod, slim bollard path lights, two shrub planters by
  the gate path, litter bins, and four shade trees in stone pits at the corners. A capped few
  shadowless point lights; the rest of the glow is emissive only. The accent colour rotates per lawn
  (cyan, pink, violet).

Run in the live editor (PC session only):
    py "Scripts/par_silent_disco_lawns.py"
Log: par_silent_disco_lawns.txt next to this script. Safe to re-run: it builds this job's own
materials first (so a failure there stops the run before anything is destroyed), then destroys every
psdlx_ actor and rebuilds the same lawns on the same blocks.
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
import outskirts_plan as OP  # noqa: E402

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "psdlx_"
FOLDER = "City/Paradise/SilentDisco"
ASSETS = "/Game/City/Paradise/SilentDisco/Materials"

SITE_W, SITE_D = 5600.0, 4000.0        # one lawn terrace, 56 x 40 m
FLAT_TOL = 150.0                       # max traced ground spread under a site (cm)
WATER_TOL = 5.0
MAX_LAWNS = 3
MAX_LIGHTS = 12

LAWN_NAMES = ["HUSHGROVE LAWN", "QUIET PULSE FIELD", "THE MOONLIT HUSH"]
DJ_NAMES = ["DJ LUMEN", "DJ VELVET HUSH", "DJ NIGHT GLOW"]
KIOSK_NAMES = ["HEADPHONE HIRE", "GLOW BANDS", "SILENT DISCO DESK"]
ACCENTS = ["neon_cyan", "neon_pink", "neon_violet"]
DISTRICT_ORDER = ["gardens", "campus", "lakeside", "wellness", "resort", "southwest", "music",
                  "oldtown", "northwest", "west"]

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
    """This job's own material under SilentDisco/Materials. An existing one is reused as created; a
    new one is built once (base colour, roughness, metallic, optional emissive wash and translucency)
    and flagged for instanced use."""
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
        "stone": make_mat("M_PSDLX_Stone", (0.66, 0.66, 0.64), 0.75),            # pale terrace stone
        "paving": make_mat("M_PSDLX_Paving", (0.54, 0.55, 0.54), 0.82),          # terrace field
        "band": make_mat("M_PSDLX_Band", (0.15, 0.16, 0.17), 0.60),              # dark bands, dance apron
        "stonedark": make_mat("M_PSDLX_StoneDark", (0.27, 0.28, 0.29), 0.55),    # coping, caps, edging
        "gravel": make_mat("M_PSDLX_Gravel", (0.60, 0.60, 0.58), 0.95),          # pale grey paths
        "lawn_glow": make_mat("M_PSDLX_LawnGlow", (0.05, 0.30, 0.16), 0.85, 0.0, emit=0.35),
        "turf": make_mat("M_PSDLX_Turf", (0.10, 0.42, 0.22), 0.85, 0.0, emit=0.18),
        "soil": make_mat("M_PSDLX_Soil", (0.030, 0.031, 0.031), 0.95),
        "white": make_mat("M_PSDLX_White", (0.84, 0.84, 0.82), 0.35),
        "black": make_mat("M_PSDLX_Black", (0.020, 0.021, 0.023), 0.50, 0.30),
        "darkmetal": make_mat("M_PSDLX_DarkMetal", (0.080, 0.085, 0.090), 0.40, 0.85),
        "steel": make_mat("M_PSDLX_Steel", (0.60, 0.63, 0.66), 0.12, 1.0),
        "brass": make_mat("M_PSDLX_Brass", (0.62, 0.45, 0.18), 0.30, 1.0),
        "bark": make_mat("M_PSDLX_Bark", (0.085, 0.086, 0.088), 0.90),           # charcoal bark, no browns
        "leaf": make_mat("M_PSDLX_Leaf", (0.075, 0.195, 0.060), 0.85),
        "leaf2": make_mat("M_PSDLX_LeafLime", (0.120, 0.260, 0.070), 0.85),
        "leaf3": make_mat("M_PSDLX_LeafDeep", (0.050, 0.140, 0.050), 0.85),
        "glass": make_mat("M_PSDLX_Glass", (0.68, 0.83, 0.88), 0.08, 0.0, emit=0.06, opacity=0.30),
        "neon_cyan": make_mat("M_PSDLX_NeonCyan", (0.15, 0.80, 0.90), 0.40, 0.0, emit=2.2),
        "neon_pink": make_mat("M_PSDLX_NeonPink", (0.95, 0.25, 0.55), 0.40, 0.0, emit=2.2),
        "neon_violet": make_mat("M_PSDLX_NeonViolet", (0.55, 0.30, 0.95), 0.40, 0.0, emit=2.2),
        "glow_warm": make_mat("M_PSDLX_GlowWarm", (1.00, 0.82, 0.55), 0.40, 0.0, emit=2.0),
        "glow_white": make_mat("M_PSDLX_GlowWhite", (0.95, 0.95, 0.92), 0.50, 0.0, emit=1.1),
        "lens": make_mat("M_PSDLX_Lens", (1.00, 0.86, 0.62), 0.30, 0.0, emit=1.6),
        "fabric_cream": make_mat("M_PSDLX_FabricCream", (0.82, 0.78, 0.68), 0.90),
        "fabric_navy": make_mat("M_PSDLX_FabricNavy", (0.10, 0.14, 0.30), 0.90),
        "fabric_teal": make_mat("M_PSDLX_FabricTeal", (0.055, 0.34, 0.37), 0.90),
        "fabric_sage": make_mat("M_PSDLX_FabricSage", (0.42, 0.50, 0.43), 0.90),
        "fabric_coral": make_mat("M_PSDLX_FabricCoral", (0.70, 0.28, 0.24), 0.90),
        "panel": make_mat("M_PSDLX_Panel", (0.045, 0.048, 0.052), 0.45, 0.40),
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
    a.set_actor_label(P + label)          # set first: a failure below still leaves a psdlx_ actor to clean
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


NO_SHADOW = ("glow", "lens", "glass", "neon")


class Batch:
    """Instances queued by (part label, mesh, material key). box/cyl/ell/cone take centre positions
    and full sizes on the 100 cm engine shapes; bar/seg join two world points."""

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
    a.set_actor_label(P + f"{label}_{SEQ['text']}")   # set first: a failure below still leaves a psdlx_ actor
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
    a.set_actor_label(P + f"{label}_{SEQ['light']}")   # set first: a failure below still leaves a psdlx_ actor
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
    """A slatted bench facing `face_yaw`: five graphite seat slats and two back slats on black steel
    sled frames, standing on a dark stone foot pad. Backrest on the frame's -lx side, so it faces +lx."""
    bf = f.sub(lx, ly, face_yaw, z0)
    for k in range(5):
        bf.box("bench_seat", "panel", 18.0 - k * 9.0, 0.0, 43.0, 46.8, 7.0, 190.0)
    for k in range(2):
        bf.box("bench_back", "panel", -24.0 - k * 2.0, 0.0, 62.0 + k * 17.0, 68.0 + k * 17.0, 3.0, 190.0, pitch=12.0)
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
    recessed foot uplights. z0 is the paving top the pit stands on."""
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


def festoon(b, p0, p1, sag=55.0, step=260.0):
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


# ------------------------------------------------------------------ disco pieces
def beanbag(f, lx, ly, ztop, yaw, mk):
    """One lounge beanbag facing local +lx of its own frame (the DJ pod): a squashed fabric seat,
    a raised back blob behind the sitter (west side) and a small button on top. The seat ell sinks
    3 cm into the lawn top so it never floats."""
    bf = f.sub(lx, ly, yaw, ztop)
    bf.ell("bag_seat", mk, 0.0, 0.0, 37.0, 95.0, 85.0, 40.0)
    bf.ell("bag_back", mk, -58.0, 0.0, 72.0, 52.0, 78.0, 52.0)
    bf.ell("bag_button", "darkmetal", -8.0, 0.0, 76.0, 16.0, 16.0, 7.0)
    bump("beanbags")


def low_table(f, lx, ly, ztop):
    """A low round drinks table between beanbags: stone top, steel post and foot, two glasses."""
    f.cyl("bagtable_top", "white", lx, ly, ztop + 40.0, ztop + 45.0, 48.0)
    f.cyl("bagtable_post", "darkmetal", lx, ly, ztop + 2.0, ztop + 40.0, 4.0)
    f.cyl("bagtable_foot", "darkmetal", lx, ly, ztop, ztop + 4.0, 26.0)
    f.cyl("bagtable_glass", "glass", lx + 16.0, ly + 12.0, ztop + 45.0, ztop + 57.0, 4.0)
    f.cyl("bagtable_glass", "glass", lx - 14.0, ly - 16.0, ztop + 45.0, ztop + 57.0, 4.0)
    bump("beanbag tables")


def beanbag_cluster(f, rng, cx, cy):
    """A ring of beanbags round a low table on the lawn, backs turned outward from the table."""
    mk_cycle = ("fabric_teal", "fabric_coral", "fabric_navy", "fabric_cream", "fabric_sage")
    for k, ang in enumerate((180.0, 225.0, 270.0, 315.0, 0.0)):
        bx, by = rel(cx, cy, ang, 210.0, 0.0)
        # each beanbag faces the table centre: its back blob sits away from the table
        beanbag(f, bx, by, 5.0, ang + 180.0, mk_cycle[(k + int(abs(cx)) // 100) % len(mk_cycle)])
    low_table(f, cx, cy, 5.0)
    bump("beanbag clusters")


def light_pole(f, lx, ly, accent):
    """A tall light pole on the terrace paving: stone foot, black pole with a brass collar, a cross
    arm and three glowing heads (accent centre, warm sides). Top at z 445."""
    f.cyl("pole_foot", "stonedark", lx, ly, 0.0, 18.0, 26.0)
    f.cyl("pole", "black", lx, ly, 0.0, 420.0, 6.0)
    f.cyl("pole_collar", "brass", lx, ly, 398.0, 414.0, 9.0)
    f.box("pole_arm", "black", lx, ly, 418.0, 428.0, 16.0, 110.0)
    f.ell("pole_head", accent, lx, ly, 436.0, 13.0, 13.0, 11.0)
    for s in (-1.0, 1.0):
        f.ell("pole_head_side", "glow_warm", lx, ly + s * 42.0, 430.0, 9.0, 9.0, 8.0)
    bump("light poles")


def speaker_stack(f, lx, ly, z0):
    """A two-box PA stack on the DJ deck, cones facing -lx (west, over the lawn)."""
    f.box("spk_plinth", "darkmetal", lx, ly, z0, z0 + 8.0, 130.0, 100.0)
    f.box("spk_low", "black", lx, ly, z0 + 8.0, z0 + 100.0, 110.0, 85.0)
    f.box("spk_up", "black", lx, ly, z0 + 100.0, z0 + 192.0, 110.0, 85.0)
    for zc in (54.0, 146.0):
        f.rod("spk_cone", "darkmetal", lx - 58.0, ly, z0 + zc, 8.0, 26.0, pitch=90.0)
        f.rod("spk_dust", "panel", lx - 63.0, ly, z0 + zc, 4.0, 11.0, pitch=90.0)
    bump("speaker stacks")


def dj_pod(f, accent, dj_name):
    """The raised DJ pod at the east end of the lawn, facing west (-lx): riser deck, counter with
    lit front, two platters, a mixer and knobs, speaker stacks at the front corners, stools behind
    the counter, a back glow wall with the DJ's lit name, and a three-head light rig on posts."""
    f.box("pod_deck", "stonedark", 2050.0, 0.0, 0.0, 25.0, 1100.0, 2600.0)
    f.box("pod_decktop", "stone", 2050.0, 0.0, 25.0, 29.0, 1060.0, 2560.0)
    # neon strip proud of the deck's west face (lx 1500)
    f.box("pod_nose", accent, 1497.0, 0.0, 8.0, 20.0, 6.0, 2400.0)
    # counter, its service face west
    f.box("dj_counter", "black", 1950.0, 0.0, 29.0, 124.0, 80.0, 1400.0)
    f.box("dj_countertop", "white", 1950.0, 0.0, 124.0, 134.0, 120.0, 1500.0)
    f.box("dj_frontglow", "glow_white", 1908.0, 0.0, 50.0, 110.0, 4.0, 1300.0)
    f.box("dj_kick", "darkmetal", 1912.0, 0.0, 29.0, 45.0, 4.0, 1400.0)
    for sy in (-350.0, 350.0):                     # platters with glowing labels on the counter top
        f.cyl("dj_platter", "darkmetal", 1950.0, sy, 134.0, 140.0, 32.0)
        f.cyl("dj_label", accent, 1950.0, sy, 140.0, 142.0, 10.0)
    f.box("dj_mixer", "darkmetal", 1950.0, 0.0, 134.0, 148.0, 60.0, 180.0)
    for k in range(4):
        f.cyl("dj_knob", "brass", 1950.0, -60.0 + k * 40.0, 148.0, 153.0, 4.0)
    for sy in (-450.0, 450.0):                     # stools behind the counter (east side)
        f.cyl("dj_stool_seat", "fabric_navy", 2150.0, sy, 93.0, 101.0, 24.0)
        f.cyl("dj_stool_post", "steel", 2150.0, sy, 29.0, 93.0, 3.5)
        f.cyl("dj_stool_foot", "steel", 2150.0, sy, 29.0, 33.0, 18.0)
    speaker_stack(f, 1680.0, -1050.0, 29.0)
    speaker_stack(f, 1680.0, 1050.0, 29.0)
    # back glow wall at the east edge of the deck, DJ name facing west over the counter
    for sy in (-1200.0, 1200.0):
        f.box("dj_wall_post", "black", 2550.0, sy, 29.0, 329.0, 14.0, 14.0)
    f.box("dj_wall", "black", 2556.0, 0.0, 29.0, 309.0, 12.0, 2400.0)
    f.box("dj_wallglow", "glow_white", 2549.0, 0.0, 80.0, 280.0, 2.0, 2200.0)
    f.box("dj_wallcap", "brass", 2550.0, 0.0, 309.0, 319.0, 30.0, 2480.0)
    f.text("dj_name", dj_name, 2540.0, 0.0, 180.0, 70.0, (40, 40, 48), yaw=180.0)
    # light rig: two posts, a cross bar along ly, three heads
    for sy in (-1150.0, 1150.0):
        f.cyl("rig_post", "black", 2450.0, sy, 29.0, 429.0, 6.0)
        f.cyl("rig_foot", "darkmetal", 2450.0, sy, 29.0, 43.0, 22.0)
    f.rod("rig_bar", "black", 2450.0, 0.0, 424.0, 2360.0, 5.0, roll=90.0)
    for sy in (-700.0, 0.0, 700.0):
        f.ell("rig_head", accent, 2450.0, sy, 410.0, 12.0, 12.0, 10.0)
    f.light("dj_light", 2200.0, 0.0, 320.0, 120.0, 1400.0, (255, 230, 200))
    bump("DJ pods")


def headphone_kiosk(f, rng, lx, ly, yaw, name, accent):
    """The headphone hire kiosk at the west end, front (+lx local) facing `yaw` toward the lawn:
    stone pad, black posts, glass sides, a counter with a shelf of headphone boxes (glowing dots),
    two stools, a dark fascia with a lit invented-name sign under a pale stone roof."""
    kf = f.sub(lx, ly, yaw, 0.0)
    kf.box("kiosk_pad", "paving", 0.0, 0.0, 0.0, 6.0, 1000.0, 800.0)
    for s in (-1.0, 1.0):
        kf.box("kiosk_padband", "band", 0.0, s * 392.0, 6.0, 8.5, 1000.0, 16.0)
    for px in (190.0, -190.0):
        for py in (150.0, -150.0):
            kf.box("kiosk_foot", "stonedark", px, py, 6.0, 18.0, 40.0, 40.0)
            kf.box("kiosk_post", "black", px, py, 18.0, 314.0, 12.0, 12.0)
    kf.box("kiosk_back", "white", -198.0, 0.0, 6.0, 300.0, 8.0, 300.0)
    # counter along the front (east) side with a headphone shelf behind it
    kf.box("kiosk_counter", "stone", 60.0, 0.0, 6.0, 104.0, 44.0, 300.0)
    kf.box("kiosk_countertop", "white", 60.0, 0.0, 104.0, 112.0, 64.0, 316.0)
    kf.box("kiosk_shelf", "darkmetal", -150.0, 0.0, 150.0, 156.0, 36.0, 260.0)
    kf.box("kiosk_shelfglow", "glow_warm", -150.0, 0.0, 156.0, 159.0, 30.0, 250.0)
    for k in range(6):
        by = -110.0 + k * 44.0
        kf.box("kiosk_phone", "black", -150.0, by, 159.0, 187.0, 22.0, 24.0)
        kf.cyl("kiosk_phonedot", accent, -138.0, by, 168.0, 178.0, 3.0, pitch=90.0)
    for yy in (-90.0, 90.0):
        kf.cyl("kiosk_stool_seat", "fabric_teal", 150.0, yy, 62.0, 70.0, 23.0)
        kf.cyl("kiosk_stool_stem", "darkmetal", 150.0, yy, 6.0, 62.0, 4.0)
        kf.cyl("kiosk_stool_base", "darkmetal", 150.0, yy, 6.0, 10.0, 18.0)
    for s in (-1.0, 1.0):                          # glass side walls with rails
        kf.box("kiosk_glass", "glass", -55.0, s * 150.0, 66.0, 266.0, 270.0, 3.0)
        kf.box("kiosk_glassrail", "black", -55.0, s * 150.0, 50.0, 66.0, 280.0, 10.0)
        kf.box("kiosk_glassrail", "black", -55.0, s * 150.0, 266.0, 282.0, 280.0, 10.0)
    kf.box("kiosk_fascia", "black", 225.0, 0.0, 292.0, 314.0, 10.0, 380.0)
    kf.box("kiosk_fascia", "black", -225.0, 0.0, 292.0, 314.0, 10.0, 380.0)
    for s in (-1.0, 1.0):
        kf.box("kiosk_fascia", "black", 0.0, s * 195.0, 292.0, 314.0, 440.0, 10.0)
    kf.box("kiosk_roof", "white", 0.0, 0.0, 314.0, 328.0, 480.0, 400.0)
    kf.box("kiosk_roofedge", "brass", 0.0, 0.0, 328.0, 330.5, 466.0, 386.0)
    kf.cyl("kiosk_can", "black", 0.0, 0.0, 292.0, 314.0, 18.0)
    kf.cyl("kiosk_lens", "lens", 0.0, 0.0, 288.0, 292.0, 14.0)
    kf.light("kiosk_light", 0.0, 0.0, 270.0, 90.0, 900.0)
    kf.box("kiosk_signface", "glow_white", 232.0, 0.0, 294.0, 312.0, 3.0, 310.0)
    kf.text("kiosk_name", name, 235.0, 0.0, 303.0, 18.0, (52, 52, 56))
    bump("headphone kiosks")


# ------------------------------------------------------------------ one lawn
def build_lawn(local, cx, cy, pz_top, foot, gz_out, lawn_name, dj_name, kiosk_name, accent, rng):
    """Build one whole silent disco lawn into the sub-batch `local` (the caller claimed the site).
    Frame oz is the paving top; the glowing lawn top is 5 cm above it."""
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    f = Frame(local, cx, cy, pz_top, 0.0)
    foot_rel = foot - pz_top
    # terrace body and the paved field on it (paving top is the frame's z 0)
    f.box("terrace_body", "stone", 0.0, 0.0, foot_rel, -10.0, 2 * hw, 2 * hd)
    f.box("pave_field", "paving", 0.0, 0.0, -10.0, 0.0, 2 * hw, 2 * hd)
    # dark bands along the north and south walks, tops 1.5 cm over the field
    for by in (-1550.0, 1550.0):
        f.box("pave_band", "band", 0.0, by, -1.0, 1.5, 2 * hw - 60.0, 28.0)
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
    # gate piers flanking the south opening, with warm lanterns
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
    # entrance walk from the gate to the south edge of the glowing lawn, and a west path to the kiosk
    f.box("walk_in", "gravel", 0.0, -1665.0, 0.0, 4.0, 500.0, 670.0)
    f.box("walk_west", "gravel", -2400.0, -132.0, 0.0, 3.5, 300.0, 3065.0)
    # entrance sign just inside the gate, facing the arriving visitor (south)
    f.box("sign_base", "stone", -900.0, -1850.0, 0.0, 90.0, 700.0, 80.0)
    for sx in (-1240.0, -560.0):
        f.box("sign_post", "darkmetal", sx, -1841.0, 90.0, 168.0, 14.0, 14.0)
    f.box("sign_panel", "panel", -900.0, -1830.0, 100.0, 168.0, 680.0, 8.0)
    f.box("sign_glowband", accent, -900.0, -1835.0, 90.0, 100.0, 680.0, 2.0)
    f.text("sign_name", lawn_name, -900.0, -1837.0, 134.0, 30.0, (255, 244, 224), yaw=-90.0)
    f.box("sign_cap", "stone", -900.0, -1830.0, 168.0, 180.0, 780.0, 80.0)
    for sx in (-1240.0, -560.0):
        f.cyl("sign_uplight", "darkmetal", sx, -1894.0, 0.0, 8.0, 13.0)
        f.cyl("sign_lens", "lens", sx, -1894.0, 8.0, 10.5, 9.0)
    bump("entrance signs")

    # ---- the glowing lawn: emissive turf, lighter mowing stripes, neon edge ring
    f.box("lawn", "lawn_glow", -600.0, 0.0, -2.0, 5.0, 3000.0, 2600.0)
    for i in range(5):
        if i % 2 == 1:
            f.box("lawn_stripe", "turf", -1800.0 + i * 600.0, 0.0, 5.0, 5.6, 600.0, 2600.0)
    # neon edging just outside the lawn, on the paving (north/south runs full length,
    # east/west runs butted between them so the corners never overlap)
    for s in (-1.0, 1.0):
        f.box("lawn_neon_ns", accent, -600.0, s * 1330.0, 0.0, 6.0, 3060.0, 30.0)
        f.box("lawn_neon_ew", accent, -600.0 + s * 1530.0, 0.0, 0.0, 6.0, 30.0, 2630.0)
    bump("glowing lawns")

    # ---- dark tiled dance apron between the lawn and the DJ pod, lit seams
    f.box("apron", "band", 1215.0, 0.0, 0.0, 3.0, 570.0, 2600.0)
    for i in range(4):
        f.box("apron_seam", accent, 1020.0 + i * 130.0, 0.0, 3.0, 3.8, 4.0, 2600.0)
    for j in range(7):
        f.box("apron_seam_x", "glow_warm", 1215.0, -1170.0 + j * 390.0, 3.0, 3.8, 570.0, 4.0)
    bump("dance aprons")

    # ---- beanbag lounge clusters on the lawn, facing the pod (east)
    beanbag_cluster(f, rng, -1650.0, -820.0)
    beanbag_cluster(f, rng, -1650.0, 820.0)
    beanbag_cluster(f, rng, -500.0, -950.0)
    beanbag_cluster(f, rng, -500.0, 950.0)
    beanbag_cluster(f, rng, 350.0, 0.0)
    f.light("lawn_light", -600.0, 0.0, 260.0, 110.0, 1500.0, (210, 255, 230))

    # ---- DJ pod and headphone kiosk
    dj_pod(f, accent, dj_name)
    headphone_kiosk(f, rng, -2250.0, 750.0, 0.0, kiosk_name, accent)

    # ---- six light poles round the lawn, festoon strings between their tops
    pole_spots = [(-2250.0, -1450.0), (-2250.0, 1450.0), (-600.0, -1450.0), (-600.0, 1450.0),
                  (1100.0, -1450.0), (1100.0, 1450.0)]
    for (px, py) in pole_spots:
        light_pole(f, px, py, accent)

    def top_pt(lx, ly, z):
        x, y = f.world(lx, ly)
        return (x, y, f.oz + z)
    festoon(local, top_pt(-2250.0, -1450.0, 438.0), top_pt(-600.0, -1450.0, 438.0))
    festoon(local, top_pt(-600.0, -1450.0, 438.0), top_pt(1100.0, -1450.0, 438.0))
    festoon(local, top_pt(-2250.0, 1450.0, 438.0), top_pt(-600.0, 1450.0, 438.0))
    festoon(local, top_pt(-600.0, 1450.0, 438.0), top_pt(1100.0, 1450.0, 438.0))
    festoon(local, top_pt(-2250.0, -1450.0, 438.0), top_pt(-2250.0, 1450.0, 438.0))
    festoon(local, top_pt(1100.0, -1450.0, 438.0), top_pt(1100.0, 1450.0, 438.0))

    # ---- benches facing the pod, bollards along the entrance walk, planters, bins, trees
    bench(f, -2350.0, -600.0, 0.0, 0.0)
    bench(f, -2350.0, 600.0, 0.0, 0.0)
    for (bx, by) in ((-320.0, -1800.0), (320.0, -1800.0), (-320.0, -1500.0), (320.0, -1500.0)):
        bollard(f, bx, by, 4.0)
    shrub_planter(f, rng, -650.0, -1750.0, 0.0)
    shrub_planter(f, rng, 650.0, -1750.0, 0.0)
    litter_bin(f, -460.0, -1780.0, 0.0)
    litter_bin(f, 460.0, -1780.0, 0.0)
    shade_tree(f, rng, -2450.0, -1650.0, 0.0, rng.uniform(0.90, 1.08))
    shade_tree(f, rng, -2450.0, 1650.0, 0.0, rng.uniform(0.92, 1.10))
    shade_tree(f, rng, 2450.0, -1650.0, 0.0, rng.uniform(0.88, 1.02))
    shade_tree(f, rng, 2450.0, 1650.0, 0.0, rng.uniform(0.90, 1.08))
    bump("silent disco lawns")


# ------------------------------------------------------------------ one lawn on one block
def try_block(b, clear, block, district, lawn_name, dj_name, kiosk_name, accent, rng):
    """Try the block's centre as a silent disco lawn site. Returns the centre or None."""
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
                          what=f"silent disco lawn {block} ({district})"):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        build_lawn(local, cx, cy, gz + 2.0, foot, zs[-1], lawn_name, dj_name, kiosk_name, accent, rng)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"lawn FAILED on {block} ({district}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 900.0)
    b.merge(local)
    log(f"built {lawn_name} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, paving {gz + 2.0:.0f})")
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
        if len(built) >= MAX_LAWNS:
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
            idx = len(built)
            at = try_block(batch, clear, block, district, LAWN_NAMES[idx % len(LAWN_NAMES)],
                           DJ_NAMES[idx % len(DJ_NAMES)], KIOSK_NAMES[idx % len(KIOSK_NAMES)],
                           ACCENTS[idx % len(ACCENTS)], rng)
            if at is not None:
                built.append((district, block, at[0], at[1]))
                placed_here = True
                break
        if not placed_here:
            SKIPPED.append(f"{district} (nothing fitted)")
            log(f"{district}: no block had room for a silent disco lawn")
        else:
            log(f"{district}: silent disco lawn placed ({len(built)}/{MAX_LAWNS})")

    batch.flush()
    log(f"lawns built: {len(built)}/{MAX_LAWNS} " +
        (", ".join(f"{LAWN_NAMES[i % len(LAWN_NAMES)]} ({d} {blk})"
                   for i, (d, blk, _, _) in enumerate(built)) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if len(built) < MAX_LAWNS:
        log(f"ERROR: only {len(built)} silent disco lawn(s) built; job 1126 asks for glowing lawns "
            "with DJ pods, light poles and lounge beanbags (every park district was tried; "
            "see the skip lines above)")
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
