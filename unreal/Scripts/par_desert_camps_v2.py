"""par_desert_camps_v2: desert camp lounges on the dry outskirts slopes (job 1074).

SWARM.md job row 1074, word for word:
"| 1074 | `par_desert_camps_v2` | Desert camp lounges on the dry outskirts slopes (requeued):
low tents with open sides, rugs and floor cushions, fire bowls, lanterns, a dune viewing
deck | `pdc2x_` | `City/Paradise/DesertCamps2` |  | open |"

Governing rules (unreal/Jobs/RULES.md, Dec 14): additions only, never delete or rename a
file, never touch anything that is not pdc2x_*, own materials in this job's folder only,
keep out of the tower and the office. City build-out rules: check every spot with
city_clear.Clearance before placing, stand on traced ground (clear.ground), skip and log
a spot that is not clear. Invented names only, no people, no real brands, no browns on
furniture. No final pass.

Ryan's utopia rule (SWARM.md top): the city is a utopia loaded with places to hang out --
"tons of places to hang out like clubs, bars, pubs, lounges rooftop views ... just add
that stuff in everywhere". These camps are that hangout layer on the dry outer slopes:
places to sit on rugs round a fire bowl, drink tea under a canopy, and watch the sunset
from the dune deck.

What it builds (label prefix pdc2x_, folder City/Paradise/DesertCamps2; engine shapes and
own flat materials in /Game/City/Paradise/DesertCamps2 only, no new meshes, nothing hidden,
nothing removed except its own prefix). Up to two camps; each camp is a complete place:
- a lit entrance gate with an invented name ("SABLE DUNE CAMP" / "EMBER DUNE CAMP") and a
  stepping-stone path with bollard lanterns running the length of the camp;
- three low lounge tents with open sides on stone decks on posts: pitched canvas roofs
  with seam battens, valances and rolled-up side canvas, a back wall and low side walls,
  the front fully open with tied-back curtains, guy ropes to brass stakes, a big rug with
  a bordered edge, a ring of floor cushions round a brass tray table with bottles and
  glasses, a back sofa, floor lanterns and a hanging lantern under the ridge;
- a central fire-bowl lounge: a round stone pad, a steel fire bowl with a brass rim,
  char, logs, embers and cone flames behind a curved glass wind guard, ring stones,
  three cushioned benches and floor cushions facing the fire, a rug-and-sofa side with a
  coffee table, four lantern posts and festoon string lights on poles;
- a tea cart under a flat canopy beside the fire: stone counter with a marble top and a
  lit "DUNE TEA" sign, back shelves with bottles, three stools, crates and drums;
- a dune viewing deck at the downhill edge: a raised stone deck on piers with glass
  rails, steps down the front and up the back, two loungers, a bench pair, a side table
  with a lantern, a flat shade canopy, tall corner lantern posts and the camp name sign
  at its foot, looking out over the slope;
- dry scrub tufts, half-buried rocks and (where the mesh loads) a planter palm at the
  gate. Warm shadowless point lights are capped; the rest of the glow is emissive.

Where (found at run time, nothing guessed in advance): the dry southern and western
outer-edge ring 3 blocks, tried in order (A-S10, E-S10, D-S9, C-S9, B-S9, A-S9, K-S9,
J-S9, I-S10, H-S10, J-S10, D-S10, K-S10, K-N9, then ring 1/2 outer blocks G-S6, I-N7,
K-N8, A-S6, G-N5). Each camp site is 56 x 44 m centred in its 90 m block, turned to face
downhill (the steepest descent traced at its centre), so by construction it stops inside
the block line, off every avenue and cross street. A candidate passes only with: dry
traced ground at a 5 x 5 sample grid over the whole site (no water, no gaps), a ground
spread that reads as a slope (a flat block is deferred and used only if no slope block
clears), outside the River Walk keep-out, at least 9 km from a camp already built, and a
clear city_clear.Clearance box over the whole site. Every structure then stands on its
own 3 x 3 traced patch (a level top over the patch's highest ground, posts and plinths
reaching its lowest), so nothing floats or sinks on the slope. Failures are logged and
the next block is tried. Nothing is built if no block clears.

Safety: materials are made (in this job's own folder) before anything is destroyed. The
ONLY actors ever destroyed are pdc2x_* from a previous run of this script. Nothing
existing is moved, hidden, re-materialled or deleted; this job's "Removes" is nothing.

Run in the live editor (PC session only):
    py "Scripts/par_desert_camps_v2.py"
Log: par_desert_camps_v2.txt next to this script. Safe to re-run (destroys only pdc2x_*
first). Units are centimetres, z is up.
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
import outskirts_plan as OP  # noqa: E402

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "pdc2x_"
FOLDER = "City/Paradise/DesertCamps2"
ASSETS = "/Game/City/Paradise/DesertCamps2"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

WATER_Z = -3750.0          # bay water surface; a trace this close to it reads as water
MAX_CAMPS = 2
SITE_LX, SITE_LY = 5600.0, 4400.0      # camp site, 56 x 44 m, centred in a 90 m block
MAX_SLOPE_RANGE = 4200.0               # widest traced spread under a site still stepped into
MIN_SLOPE_RANGE = 80.0                 # a "slope" candidate: spread at least this (else deferred)
MIN_SPACING = 9000.0                   # cm between built camp centres
MAX_LIGHTS = 16

# Dry outer-edge blocks in the order tried: ring 3 south/west edges first (the dune-buggy
# park's list), then outer ring 1/2 blocks. Clearance skips any block another job built on.
CANDIDATE_BLOCKS = [
    "A-S10", "E-S10", "D-S9", "C-S9", "B-S9", "A-S9", "K-S9", "J-S9",
    "I-S10", "H-S10", "J-S10", "D-S10", "K-S10", "K-N9",
    "G-S6", "I-N7", "K-N8", "A-S6", "G-N5",
]
CAMP_NAMES = ["SABLE DUNE CAMP", "EMBER DUNE CAMP"]

# Camp layout in the site frame (+lx downhill front, +ly left, metres in cm below):
#   entrance gate (-2680, 0); path spine along ly 0 to the deck steps;
#   tea cart (-2050, -1250);  fire lounge (-400, -1250);
#   tents (-1500, 1500), (900, 1450), (1000, -1400), all opening toward the fire;
#   viewing deck (1900, 0) at the front edge.
FIRE_C = (-400.0, -1250.0)
CART_C = (-2050.0, -1250.0)
TENT_SPECS = [   # (cx, cy, length lx, width ly, roof material key, cushion cycle start)
    (-1500.0, 1500.0, 620.0, 660.0, "cream", 0),
    (900.0, 1450.0, 560.0, 620.0, "navy", 1),
    (1000.0, -1400.0, 600.0, 640.0, "sage", 2),
]
DECK_C = (1900.0, 0.0)
DECK_W, DECK_D = 1450.0, 1950.0

LOG = []
COUNT = {}
M = {}
SEQ = {"text": 0, "light": 0}
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary
MP = unreal.MaterialProperty

PALM_PATH = "/Game/Exterior/Props/SM_ext_palm"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"
PALM_OK = [False]
_text_mat = [None, False]

# ------------------------------------------------------------------ materials (own folder only)
# key: (material name, rgb linear, roughness, metallic, emissive strength). No browns on
# furniture: cloth is cream, ivory, navy, sage, rust and charcoal; frames black metal.
MAT_SPEC = {
    "sand": ("M_Pdc2_Sand", (0.62, 0.54, 0.40), 0.95, 0.0, 0.0),
    "stone": ("M_Pdc2_Stone", (0.44, 0.44, 0.43), 0.80, 0.0, 0.0),
    "pale": ("M_Pdc2_PaleStone", (0.76, 0.75, 0.71), 0.65, 0.0, 0.0),
    "stonedark": ("M_Pdc2_StoneDark", (0.17, 0.17, 0.18), 0.85, 0.0, 0.0),
    "cream": ("M_Pdc2_CreamCanvas", (0.82, 0.77, 0.66), 0.90, 0.0, 0.0),
    "ivory": ("M_Pdc2_IvoryLinen", (0.88, 0.85, 0.77), 0.95, 0.0, 0.0),
    "navy": ("M_Pdc2_NavyCanvas", (0.030, 0.055, 0.140), 0.85, 0.0, 0.0),
    "sage": ("M_Pdc2_SageCanvas", (0.34, 0.42, 0.33), 0.85, 0.0, 0.0),
    "rust": ("M_Pdc2_RustCushion", (0.56, 0.18, 0.10), 0.90, 0.0, 0.0),
    "charcoal": ("M_Pdc2_CharcoalCloth", (0.055, 0.055, 0.060), 0.95, 0.0, 0.0),
    "blackmetal": ("M_Pdc2_BlackMetal", (0.020, 0.020, 0.024), 0.40, 0.60, 0.0),
    "steel": ("M_Pdc2_Steel", (0.56, 0.57, 0.59), 0.35, 1.0, 0.0),
    "brass": ("M_Pdc2_Brass", (0.66, 0.46, 0.18), 0.35, 1.0, 0.0),
    "marble": ("M_Pdc2_Marble", (0.85, 0.83, 0.78), 0.25, 0.0, 0.0),
    "char": ("M_Pdc2_Char", (0.012, 0.012, 0.013), 0.98, 0.0, 0.0),
    "soil": ("M_Pdc2_Soil", (0.16, 0.14, 0.11), 0.98, 0.0, 0.0),
    "leafdry": ("M_Pdc2_DryScrub", (0.32, 0.36, 0.19), 0.90, 0.0, 0.0),
    "leaf": ("M_Pdc2_Leaf", (0.09, 0.17, 0.06), 0.80, 0.0, 0.0),
    "bottle": ("M_Pdc2_Bottle", (0.05, 0.13, 0.09), 0.20, 0.10, 0.4),
    "glasslit": ("M_Pdc2_GlassLit", (0.70, 0.82, 0.85), 0.20, 0.0, 0.7),
    "warmglass": ("M_Pdc2_WarmGlass", (1.00, 0.80, 0.54), 0.40, 0.0, 2.0),
    "glowwarm": ("M_Pdc2_GlowWarm", (1.00, 0.72, 0.42), 0.40, 0.0, 3.0),
    "bulb": ("M_Pdc2_BulbWarm", (1.00, 0.78, 0.50), 0.40, 0.0, 10.0),
    "ember": ("M_Pdc2_Ember", (1.00, 0.35, 0.08), 0.60, 0.0, 6.0),
    "signback": ("M_Pdc2_SignBack", (0.020, 0.022, 0.028), 0.45, 0.20, 0.0),
}


def log(msg):
    LOG.append(str(msg))
    print("[pdc2x] " + str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def make_mat(name, rgb, rough, metal, emit):
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) if eal.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception:  # noqa: BLE001
        pass
    try:
        m.set_editor_property("two_sided", True)
    except Exception:  # noqa: BLE001
        pass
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
    for key, (name, rgb, rough, metal, emit) in MAT_SPEC.items():
        M[key] = make_mat(name, rgb, rough, metal, emit)
    PALM_OK[0] = bool(eal.does_asset_exist(PALM_PATH) and unreal.load_asset(PALM_PATH) is not None)
    log(f"materials: {len(M)} own flat materials made in {ASSETS}; "
        f"palm mesh {'present' if PALM_OK[0] else 'missing (palms skipped)'}")


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        log(f"mesh {mesh} did not load: {label} skipped")
        return None
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a pdc2x_ actor to clean up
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM, or PIE aborts
    for _m in comp.get_materials():                                   # Map Check: ISM use flagged, or it warns
        if _m is not None:
            base = _m.get_base_material()
            if base is not None and base.get_path_name() not in _flagged:
                _flagged.add(base.get_path_name())
                try:
                    mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                except Exception as e:  # noqa: BLE001
                    log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("glow", "bulb", "glasslit", "warmglass", "ember")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. All coordinates are world."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in MAT_SPEC:
            raise KeyError(f"material key {mk!r} is not in MAT_SPEC")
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

    def cone(self, label, mk, x, y, z0, z1, r0, r1, n=6, yaw=0.0, pitch=0.0, roll=0.0, ry0=None, ry1=None):
        """A tapered stack of n cylinders from (r0, ry0) at z0 to (r1, ry1) at z1: the engine
        cylinder can't taper, so a cone is a stack of short ones (flames, lantern caps)."""
        ry0 = r0 if ry0 is None else ry0
        ry1 = r1 if ry1 is None else ry1
        if z1 <= z0 or n < 1:
            return
        for i in range(n):
            t0, t1 = i / float(n), (i + 1) / float(n)
            za = z0 + (z1 - z0) * t0 - (0.5 if i else 0.0)
            zb = z0 + (z1 - z0) * t1 + (0.5 if i < n - 1 else 0.0)
            tm = (t0 + t1) / 2.0
            self.cyl(label, mk, x, y, (za + zb) / 2.0, zb - za, r0 + (r1 - r0) * tm,
                     yaw=yaw, pitch=pitch, roll=roll, ry=ry0 + (ry1 - ry0) * tm)

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, mesh, x, y, z, yaw, s):
        self._put(label, mesh, None, xform(x, y, z, yaw, 0.0, 0.0, s, s, s))

    def rodw(self, label, mk, ax, ay, az, bx, by, bz, r):
        """A thin cylinder from world point a to world point b (guy ropes)."""
        dx, dy, dz = bx - ax, by - ay, bz - az
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1.0 or r < 0.3:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        self.cyl(label, mk, (ax + bx) / 2.0, (ay + by) / 2.0, (az + bz) / 2.0, ln, r, yaw=yaw, pitch=pitch)

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items(), key=lambda it: str(it[0])):
            shadow = not (mk and any(w in mk for w in NO_SHADOW))
            ism_actor(f"{label}_{mk or 'mesh'}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      M[mk] if mk else None, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (0 faces +x)."""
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
    if not _text_mat[1]:
        _text_mat[1] = True
        if eal.does_asset_exist(TEXT_MAT):
            _text_mat[0] = unreal.load_asset(TEXT_MAT)
        else:
            log(f"  note: text material {TEXT_MAT} missing; signs keep the default material")
    if _text_mat[0] is not None:
        try:
            c.set_editor_property("text_material", _text_mat[0])
        except Exception:  # noqa: BLE001
            pass
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + f"{label}_{SEQ['text']}")
    SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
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
    """A local frame: lx forward (+x at yaw 0), ly left (+y at yaw 0), z up from oz.
    Parts take z0..z1 (heights above the frame) unless *c (a centre height)."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0,
                   yaw=self.yaw + yaw, pitch=pitch, roll=roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + zc, sx, sy, sz,
                   yaw=self.yaw + yaw, pitch=pitch, roll=roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, yaw=self.yaw, ry=ry)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred at (lx, ly, zc); pitch 90 lays it along local x, roll 90 along local y."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r,
                   yaw=self.yaw + yaw, pitch=pitch, roll=roll)

    def cone(self, label, mk, lx, ly, z0, z1, r0, r1, n=6, ry0=None, ry1=None):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + z0, self.oz + z1, r0, r1, n, yaw=self.yaw, ry0=ry0, ry1=ry1)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, yaw=self.yaw + yaw)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


# ------------------------------------------------------------------ ground helpers
def ground_at(clear, f, lx, ly):
    """Traced ground under a site-local point, or None on water/gaps."""
    x, y = f.world(lx, ly)
    z = clear.ground(x, y)
    if z is None or abs(z - WATER_Z) <= 8.0:
        return None
    return z


def sample_grid(clear, f, lx0, lx1, ly0, ly1, nx=3, ny=3):
    """Ground z list and miss count over a site-local rect (water/no-ground counts a miss)."""
    zs, misses = [], 0
    for i in range(nx):
        lx = lx0 + (lx1 - lx0) * i / max(1, nx - 1)
        for j in range(ny):
            ly = ly0 + (ly1 - ly0) * j / max(1, ny - 1)
            z = ground_at(clear, f, lx, ly)
            if z is None:
                misses += 1
            else:
                zs.append(z)
    return zs, misses


def patch_top(clear, f, cx, cy, hx, hy, lift, sink, max_range, what=""):
    """A level top over a structure patch: (top, zlo) from traced ground, or None."""
    zs, misses = sample_grid(clear, f, cx - hx, cx + hx, cy - hy, cy + hy, 3, 3)
    if misses:
        log(f"skip {what}: {misses}/9 patch samples water or no ground")
        return None
    if max(zs) - min(zs) > max_range:
        log(f"skip {what}: patch ground spread {max(zs) - min(zs):.0f} cm over the {max_range:.0f} cm the posts can step into")
        return None
    return max(zs) + lift, min(zs) - sink


def world_aabb(ox, oy, yaw, lx0, lx1, ly0, ly1):
    xs, ys = [], []
    for lx in (lx0, lx1):
        for ly in (ly0, ly1):
            x, y = rel(ox, oy, yaw, lx, ly)
            xs.append(x)
            ys.append(y)
    return min(xs), max(xs), min(ys), max(ys)


def keepout(x, y):
    if RWK is None:
        return False
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception:  # noqa: BLE001
        return False


# ------------------------------------------------------------------ small parts
def festoon(b, ax, ay, az, bx, by, bz, sag=80.0, step=260.0):
    """A sagging wire with warm bulbs between two world points (above head height)."""
    ln = math.hypot(bx - ax, by - ay)
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        pts.append((ax + (bx - ax) * t, ay + (by - ay) * t,
                    az + (bz - az) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        hl = math.hypot(dx, dy)
        if hl < 0.5:
            continue
        b.box("fest_wire", "blackmetal", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0,
              (a[2] + c[2]) / 2.0, math.hypot(hl, dz), 1.2, 1.2,
              yaw=math.degrees(math.atan2(dy, dx)), pitch=-math.degrees(math.atan2(dz, hl)))
    for i, pt in enumerate(pts[1:-1]):
        b.cyl("fest_holder", "blackmetal", pt[0], pt[1], pt[2] - 3.5, 3.5, 1.2)
        b.ell("fest_bulb", "bulb" if i % 3 else "glowwarm", pt[0], pt[1], pt[2] - 8.0,
              3.6, 3.6, 5.0)
    bump("festoon spans")


def step_run(clear, g, tag, lx_edge, step_width, side):
    """Solid stone steps from a deck frame's edge (side +1 = +lx front, -1 = back) down to the
    traced ground beside it, with nosings and a landing slab. g.oz is the deck top."""
    gz = None
    x, y = g.world(side * (abs(lx_edge) + 90.0), 0.0)
    z = clear.ground(x, y)
    if z is not None and abs(z - WATER_Z) > 8.0:
        gz = z
    h = g.oz - gz if gz is not None else 0.0
    if gz is None or h <= 10.0:
        return
    n = max(1, min(6, int(math.ceil(h / 24.0))))
    rise = h / (n + 1.0)
    for k in range(1, n + 1):
        tx = side * (abs(lx_edge) + 20.0 + 58.0 * (k - 0.5))
        tk = -rise * k                      # tread top, relative to the deck top
        zb = (gz - g.oz) - 10.0
        g.box(f"{tag}_step", "pale", tx, 0.0, zb, tk, 58.0, step_width)
        g.box(f"{tag}_stepnose", "stonedark", tx + side * 26.0, 0.0, tk - 2.4, tk + 0.6, 6.0, step_width + 2.0)
    lx = side * (abs(lx_edge) + 20.0 + 58.0 * n + 55.0)
    x, y = g.world(lx, 0.0)
    lz = clear.ground(x, y)
    if lz is not None and abs(lz - WATER_Z) > 8.0:
        g.box(f"{tag}_landing", "stone", lx, 0.0, (lz - g.oz) - 10.0, (lz - g.oz) + 4.0, 110.0, step_width + 60.0)


def deck_platform(clear, f, cx, cy, w, d, top, zlo, yaw=0.0, steps=True, step_width=300.0):
    """A stone-board deck on posts at (cx, cy) in frame f: dark rim and sub-deck, boards with
    1.2 cm shadow gaps inside a picture-frame border, front steps to the traced ground.
    Returns the deck frame (oz = top) so the caller builds on it with z0 = deck top."""
    g = f.sub(cx, cy, yaw, top)
    zlo_rel = zlo - top
    for px in (-(w / 2 - 70.0), 0.0, w / 2 - 70.0):
        for py in (-(d / 2 - 70.0), d / 2 - 70.0):
            g.cyl("deck_post", "blackmetal", px, py, zlo_rel, -18.0, 10.0)
    g.box("deck_rim_f", "blackmetal", w / 2 - 5.0, 0.0, -26.0, -8.0, 10.0, d)
    g.box("deck_rim_b", "blackmetal", -(w / 2 - 5.0), 0.0, -26.0, -8.0, 10.0, d)
    g.box("deck_rim_l", "blackmetal", 0.0, d / 2 - 5.0, -26.0, -8.0, w - 20.0, 10.0)
    g.box("deck_rim_r", "blackmetal", 0.0, -(d / 2 - 5.0), -26.0, -8.0, w - 20.0, 10.0)
    g.box("deck_sub", "stonedark", 0.0, 0.0, -18.0, -9.0, w - 24.0, d - 24.0)
    bord = 12.0
    pitch, gap = 15.0, 1.2
    nb = max(1, int((d - 2 * bord + gap) / pitch))
    span = nb * pitch - gap
    for i in range(nb):
        yy = -span / 2.0 + i * pitch + (pitch - gap) / 2.0
        g.box("deck_board", "stone", 0.0, yy, -8.0, 0.0, w - 2 * bord, pitch - gap)
    g.box("deck_border_f", "stonedark", w / 2 - bord / 2.0, 0.0, -9.0, 0.8, bord, d)
    g.box("deck_border_b", "stonedark", -(w / 2 - bord / 2.0), 0.0, -9.0, 0.8, bord, d)
    g.box("deck_border_l", "stonedark", 0.0, d / 2 - bord / 2.0, -9.0, 0.8, w - 2 * bord, bord)
    g.box("deck_border_r", "stonedark", 0.0, -(d / 2 - bord / 2.0), -9.0, 0.8, w - 2 * bord, bord)
    if steps:
        step_run(clear, g, "deck", w / 2, step_width, +1.0)
    bump("decks")
    return g


def railing_run(g, tag, x0, y0, x1, y1):
    """A glass balustrade in a metal shoe with a cap rail along a straight run (g frame, z0 = deck top)."""
    ln = math.hypot(x1 - x0, y1 - y0)
    if ln < 10.0:
        return
    ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
    mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    n = max(1, int(math.ceil(ln / 170.0)))
    for i in range(n + 1):
        t = i / float(n)
        g.box(f"{tag}_post", "blackmetal", x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, -2.0, 108.0, 5.0, 5.0, yaw=ang)
    g.box(f"{tag}_shoe", "blackmetal", mx, my, 0.0, 12.0, ln, 8.0, yaw=ang)
    g.box(f"{tag}_glass", "glasslit", mx, my, 12.0, 98.0, ln - 6.0, 1.2, yaw=ang)
    g.box(f"{tag}_cap", "blackmetal", mx, my, 98.0, 108.0, ln + 8.0, 10.0, yaw=ang)


def lantern_on(g, lx, ly, z0, s=1.0):
    """A standing lantern: brass base, glowing glass body, cone cap and a warm bulb inside."""
    g.box("lant_base", "brass", lx, ly, z0, z0 + 6.0 * s, 22.0 * s, 22.0 * s)
    g.box("lant_glass", "glowwarm", lx, ly, z0 + 6.0 * s, z0 + 34.0 * s, 16.0 * s, 16.0 * s)
    g.ell("lant_bulb", "bulb", lx, ly, z0 + 20.0 * s, 4.0 * s, 4.0 * s, 6.0 * s)
    g.cone("lant_cap", "brass", lx, ly, z0 + 34.0 * s, z0 + 44.0 * s, 14.0 * s, 5.0 * s, 3)
    bump("lanterns")


def bottle_at(g, lx, ly, z0, mk="bottle"):
    g.cyl("bottle", mk, lx, ly, z0, z0 + 28.0, 4.6)
    g.cyl("bottleneck", "brass", lx, ly, z0 + 27.0, z0 + 37.0, 2.0)


# ------------------------------------------------------------------ tents
CUSHION_CYCLE = ["ivory", "rust", "navy", "sage", "charcoal", "cream"]


def lounge_tent(clear, f, cx, cy, yaw_rel, length, width, roof_mk, cyc):
    """A low open-sided lounge tent on its own deck: pitched canvas roof, low side walls,
    open front with tied-back curtains, rug and floor cushions round a tray table inside."""
    dw, dd = length + 380.0, width + 280.0
    got = patch_top(clear, f, cx, cy, dw / 2.0, dd / 2.0, 45.0, 80.0, 1100.0, "tent")
    if got is None:
        return False
    top, zlo = got
    g = deck_platform(clear, f, cx, cy, dw, dd, top, zlo, yaw_rel, steps=True, step_width=260.0)
    eave, ridge_h = 215.0, 335.0
    half = width / 2.0
    run = half - 6.0
    rise = ridge_h - eave
    plen = math.sqrt(run * run + rise * rise)
    ang = math.degrees(math.atan2(rise, run))
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    accent = "navy" if roof_mk != "navy" else "rust"
    for sx in (-1.0, 1.0):
        for px in (-(length / 2 - 25.0), length / 2 - 25.0):
            g.cyl("tent_pole", "blackmetal", px, sx * (half - 8.0), 0.0, eave - 10.0, 7.0)
            g.cyl("tent_polecollar", "brass", px, sx * (half - 8.0), 28.0, 36.0, 9.0)
    for sx in (-1.0, 1.0):
        g.cyl("tent_midpole", "blackmetal", 0.0, sx * (half - 8.0), 0.0, eave - 10.0, 6.0)
    for sgn, rl in ((1.0, -ang), (-1.0, ang)):
        zc = eave + rise / 2.0
        g.box("tent_roof", roof_mk, 0.0, sgn * run / 2.0, zc - 4.0, zc + 4.0,
              length + 100.0, plen + 26.0, roll=rl)
        for xs in (-length / 4.0, 0.0, length / 4.0):
            g.box("tent_seam", accent, xs, sgn * (run / 2.0 + sa * 4.6), zc + ca * 4.6 - 0.9,
                  zc + ca * 4.6 + 0.9, 3.0, plen + 22.0, roll=rl)
        # rolled-up side canvas under the eave, with straps, and a valance with a trim line
        g.rod("tent_sideroll", roof_mk, 0.0, sgn * (half - 4.0), eave - 16.0, length - 30.0, 10.0, pitch=90.0)
        for xs in (-length / 4.0, 0.0, length / 4.0):
            g.box("tent_rollstrap", accent, xs, sgn * (half - 4.0), eave - 30.0, eave - 4.0, 5.0, 22.0)
        g.box("tent_valance", roof_mk, 0.0, sgn * (run + 9.0), eave - 34.0, eave - 4.0, length + 100.0, 2.0)
        g.box("tent_valtrim", accent, 0.0, sgn * (run + 9.5), eave - 36.0, eave - 31.0, length + 100.0, 2.6)
        # low side wall with a cap rail and an accent band at its foot (open above it)
        g.box("tent_sidewall", "ivory", 0.0, sgn * (half - 4.0), -3.0, 98.0, length - 24.0, 10.0)
        g.box("tent_sidecap", "blackmetal", 0.0, sgn * (half - 4.0), 98.0, 107.0, length - 24.0, 16.0)
        g.box("tent_sideband", accent, 0.0, sgn * (half - 3.4), -3.0, 20.0, length - 24.0, 12.0)
    g.rod("tent_ridgecap", accent, 0.0, 0.0, ridge_h + 5.0, length + 150.0, 11.0, pitch=90.0)
    for sgn in (-1.0, 1.0):
        g.ell("tent_finial", "brass", sgn * (length + 150.0) / 2.0, 0.0, ridge_h + 5.0, 10.0, 10.0, 10.0)
    g.box("tent_beam", "blackmetal", 0.0, 0.0, ridge_h - 28.0, ridge_h - 8.0, length + 10.0, 14.0)
    # back wall and its exact triangular gable (the front gable stays open)
    g.box("tent_backwall", "ivory", -(length / 2 + 2.0), 0.0, -3.0, eave, 12.0, width - 16.0)
    g.box("tent_backband", accent, -(length / 2 + 2.0), 0.0, -3.0, 38.0, 14.0, width - 16.0)
    nsl = 14
    for gi in range(nsl):
        t0, t1 = gi / float(nsl), (gi + 1) / float(nsl)
        wid = (width - 16.0) * (1.0 - (t0 + t1) / 2.0)
        g.box("tent_gable", "ivory", -(length / 2 + 2.0), 0.0, eave + rise * t0 - 1.0,
              eave + rise * t1 + 1.0, 12.0, wid)
    # open front: a valance across the eave line, tied-back curtains at the corners, a rolled front canvas
    g.box("tent_frontval", roof_mk, length / 2 + 44.0, 0.0, eave - 32.0, eave - 4.0, 2.4, width - 20.0)
    g.box("tent_fronttrim", accent, length / 2 + 44.6, 0.0, eave - 34.0, eave - 29.0, 3.0, width - 20.0)
    for sgn in (-1.0, 1.0):
        g.box("tent_curtain", roof_mk, length / 2 - 6.0, sgn * (half - 58.0), 0.0, eave - 10.0, 2.0, 104.0)
        g.box("tent_tie", "brass", length / 2 - 6.0, sgn * (half - 58.0), 88.0, 96.0, 6.0, 108.0)
    g.rod("tent_frontroll", roof_mk, length / 2 - 4.0, 0.0, eave - 14.0, width - 24.0, 10.0, roll=90.0)
    # guy ropes from the eave corners out to brass stakes on the deck
    for ex, sx in ((length / 2 - 25.0, 1.0), (-(length / 2 - 25.0), 1.0),
                   (length / 2 - 25.0, -1.0), (-(length / 2 - 25.0), -1.0)):
        ax, ay = g.world(ex, sx * (half - 8.0))
        stx = (60.0 if ex > 0 else -60.0) + ex
        bx, by = g.world(stx, sx * (dd / 2 - 18.0))
        f.b.rodw("tent_rope", "blackmetal", ax, ay, g.oz + eave - 8.0, bx, by, g.oz + 4.0, 1.8)
        g.cyl("tent_stake", "brass", stx, sx * (dd / 2 - 18.0), 0.0, 10.0, 3.0)
        bump("guy ropes")
    # runner from the open front to the rug, then the rug with a bordered edge
    g.box("tent_runner", accent, length / 2 - 80.0, 0.0, 0.6, 2.4, 200.0, 110.0)
    rug_mk = CUSHION_CYCLE[(cyc + 3) % len(CUSHION_CYCLE)]
    g.box("tent_rug", rug_mk, 20.0, 0.0, 0.8, 3.2, 430.0, 340.0)
    for sgn in (-1.0, 1.0):
        g.box("tent_rugborder", "ivory", 20.0, sgn * 166.0, 3.0, 3.7, 442.0, 9.0)
        g.box("tent_rugborder", "ivory", 20.0 + sgn * 212.0, 0.0, 3.0, 3.7, 9.0, 341.0)
    # a ring of floor cushions round a low brass tray table with bottles and glasses
    g.cyl("tent_trayfoot", "blackmetal", 10.0, 0.0, 0.0, 6.0, 26.0)
    g.cyl("tent_traypost", "blackmetal", 10.0, 0.0, 4.0, 36.0, 6.0)
    g.cyl("tent_traytop", "marble", 10.0, 0.0, 34.0, 40.0, 62.0)
    g.cyl("tent_tray", "brass", 10.0, 0.0, 40.0, 44.0, 40.0)
    bottle_at(g, 32.0, 14.0, 44.0)
    for (gx, gy) in ((-14.0, -20.0), (-6.0, 24.0), (24.0, -26.0)):
        g.cyl("tent_glass", "glasslit", 10.0 + gx, gy, 44.0, 55.0, 4.0)
    for i in range(6):
        a = math.radians(i * 60.0 + 15.0)
        cxp, cyp = 10.0 + 125.0 * math.cos(a), 125.0 * math.sin(a)
        mk = CUSHION_CYCLE[(cyc + i) % len(CUSHION_CYCLE)]
        g.boxc("tent_cushion", mk, cxp, cyp, 13.0, 105.0, 105.0, 20.0, yaw=math.degrees(a))
        g.ell("tent_pillow", "ivory" if i % 2 else "cream", cxp, cyp, 26.0, 36.0, 36.0, 10.0,
              yaw=math.degrees(a))
    # back sofa facing the open front
    bx = -(length / 2 - 115.0)
    g.box("tent_sofabase", "charcoal", bx, 0.0, 2.0, 42.0, 78.0, 300.0)
    g.box("tent_sofaback", "charcoal", bx - 33.0, 0.0, 42.0, 96.0, 14.0, 300.0)
    g.box("tent_sofacushion", "ivory", bx + 4.0, 0.0, 42.0, 56.0, 68.0, 284.0)
    for sgn in (-1.0, 1.0):
        g.box("tent_sofapillow", accent, bx - 24.0, sgn * 72.0, 56.0, 92.0, 20.0, 132.0)
    g.ell("tent_sofastack", "cream", bx - 10.0, -110.0, 66.0, 30.0, 26.0, 12.0)
    # floor lanterns flanking the opening, and one hanging under the ridge
    for sgn in (-1.0, 1.0):
        lantern_on(g, length / 2 - 45.0, sgn * (half - 70.0), 0.0, 1.0)
    g.cyl("tent_lantcord", "blackmetal", 40.0, 0.0, ridge_h - 92.0, ridge_h - 14.0, 1.6)
    g.cone("tent_lantcap", "brass", 40.0, 0.0, ridge_h - 104.0, ridge_h - 92.0, 13.0, 4.0, 3)
    g.ell("tent_lantglobe", "warmglass", 40.0, 0.0, ridge_h - 116.0, 11.0, 11.0, 13.0)
    g.ell("tent_lantbulb", "bulb", 40.0, 0.0, ridge_h - 116.0, 5.0, 5.0, 6.0)
    g.light("tent_light", 40.0, 0.0, ridge_h - 120.0, 22.0, 1100.0)
    bump("tents")
    return True


# ------------------------------------------------------------------ fire lounge
def fire_lounge(clear, f, cx, cy):
    """The fire-bowl lounge: stone pad, steel bowl with brass rim, logs/embers/flames behind
    glass, benches and floor cushions round it, a sofa side, lantern posts and festoons."""
    got = patch_top(clear, f, cx, cy, 850.0, 850.0, 28.0, 90.0, 1400.0, "fire lounge")
    if got is None:
        return False
    top, zlo = got
    g = f.sub(cx, cy, 0.0, top)
    zlo_rel = zlo - top
    g.cyl("fire_pad", "stonedark", 0.0, 0.0, zlo_rel, 0.0, 540.0)
    g.cyl("fire_padedge", "stone", 0.0, 0.0, -34.0, 3.0, 556.0)
    for i in range(12):
        a = math.radians(i * 30.0)
        g.boxc("fire_padseam", "stonedark", 472.0 * math.cos(a), 472.0 * math.sin(a), 3.6,
               90.0, 2.0, 1.4, yaw=math.degrees(a))
    g.cyl("fire_bowl", "blackmetal", 0.0, 0.0, -20.0, 26.0, 132.0)
    g.cyl("fire_bowlrim", "brass", 0.0, 0.0, 24.0, 32.0, 142.0)
    g.cyl("fire_char", "char", 0.0, 0.0, 26.0, 33.0, 120.0)
    for i in range(12):
        a = math.radians(i * 30.0 + 8.0)
        g.boxc("fire_ringstone", "stone", 168.0 * math.cos(a), 168.0 * math.sin(a), 13.0,
               52.0, 34.0, 26.0, yaw=math.degrees(a) + 90.0)
    for i in range(10):
        a = math.radians(i * 36.0 + 20.0)
        rr = 38.0 + 52.0 * ((i * 37) % 10) / 10.0
        g.ell("fire_ember", "ember" if i % 2 else "glowwarm", rr * math.cos(a), rr * math.sin(a),
              34.0, 12.0, 9.0, 4.0, yaw=math.degrees(a))
    for a_deg, zz in ((15.0, 38.0), (75.0, 44.0), (135.0, 41.0), (195.0, 47.0)):
        gg = g.sub(0.0, 0.0, a_deg)
        gg.rod("fire_log", "char", 0.0, 0.0, zz, 210.0, 9.0, pitch=90.0)
    g.cone("fire_flame", "glowwarm", 0.0, 0.0, 32.0, 94.0, 21.0, 3.0, 5, ry0=15.0, ry1=2.0)
    g.cone("fire_flamein", "bulb", 4.0, -4.0, 32.0, 72.0, 12.0, 2.0, 4, ry0=8.0, ry1=1.5)
    for i in range(6):
        a = math.radians(i * 60.0 + 30.0)
        g.box("fire_guardglass", "glasslit", 205.0 * math.cos(a), 205.0 * math.sin(a),
              30.0, 78.0, 190.0, 1.6, yaw=math.degrees(a) + 90.0)
        pa = a - math.radians(30.0)
        g.cyl("fire_guardpost", "brass", 205.0 * math.cos(pa), 205.0 * math.sin(pa), 30.0, 80.0, 2.4)
    for bi, ba in enumerate((90.0, 210.0, 330.0)):
        gg = g.sub(0.0, 0.0, ba)
        gg.box("fire_benchseat", "charcoal", 300.0, 0.0, 20.0, 34.0, 52.0, 250.0)
        gg.box("fire_benchcushion", CUSHION_CYCLE[bi % len(CUSHION_CYCLE)], 300.0, 0.0, 33.0, 42.0, 48.0, 242.0)
        gg.box("fire_benchback", "charcoal", 324.0, 0.0, 34.0, 78.0, 12.0, 250.0)
        for se in (-92.0, 92.0):
            gg.box("fire_benchleg", "blackmetal", 300.0, se, -3.0, 21.0, 30.0, 30.0)
        bump("benches")
    for i, adeg in enumerate((30.0, 150.0, 270.0)):
        a = math.radians(adeg)
        px, py = 335.0 * math.cos(a), 335.0 * math.sin(a)
        mk = CUSHION_CYCLE[(i + 2) % len(CUSHION_CYCLE)]
        g.boxc("fire_floorcushion", mk, px, py, 11.0, 102.0, 102.0, 18.0, yaw=adeg)
        g.ell("fire_floorpillow", "ivory", px, py, 23.0, 34.0, 34.0, 9.0, yaw=adeg)
    # sofa side on a rug, facing the fire, with a coffee table and a lantern
    sg = g.sub(430.0, 0.0, 180.0)
    sg.box("fire_rug", "rust", 60.0, 0.0, 0.6, 2.6, 340.0, 300.0)
    sg.box("fire_sofabase", "charcoal", 0.0, 0.0, 0.0, 45.0, 84.0, 220.0)
    sg.box("fire_sofaback", "charcoal", -33.0, 0.0, 45.0, 105.0, 18.0, 220.0)
    sg.box("fire_sofacushion", "ivory", 4.0, 0.0, 45.0, 63.0, 72.0, 200.0)
    for sgn in (-1.0, 1.0):
        sg.box("fire_sofapillow", "sage", -14.0, sgn * 52.0, 63.0, 88.0, 26.0, 80.0)
    sg.box("fire_tabletop", "marble", 118.0, 0.0, 38.0, 45.0, 62.0, 140.0)
    for sx in (96.0, 140.0):
        for sy in (-56.0, 56.0):
            sg.box("fire_tableleg", "blackmetal", sx, sy, 0.0, 38.0, 8.0, 8.0)
    lantern_on(sg, 118.0, -40.0, 45.0, 1.15)
    bottle_at(sg, 118.0, 38.0, 45.0)
    # lantern posts round the pad
    for adeg in (45.0, 135.0, 225.0, 315.0):
        a = math.radians(adeg)
        px, py = 482.0 * math.cos(a), 482.0 * math.sin(a)
        g.cyl("fire_lantpost", "blackmetal", px, py, 0.0, 196.0, 4.0)
        lantern_on(g, px, py, 196.0, 1.05)
    g.light("fire_light", 0.0, 0.0, 160.0, 55.0, 1700.0, rgb=(255, 190, 120))
    # festoon poles on the traced ground outside the pad, wired in a square
    pole_tops = []
    for adeg in (45.0, 135.0, 225.0, 315.0):
        a = math.radians(adeg)
        px, py = cx + 640.0 * math.cos(a), cy + 640.0 * math.sin(a)
        gz = ground_at(clear, f, px, py)
        if gz is None:
            pole_tops.append(None)
            continue
        f.cyl("fire_festpole", "blackmetal", px, py, gz - 5.0, gz + 430.0, 5.0)
        f.ell("fire_festcap", "brass", px, py, gz + 436.0, 6.0, 6.0, 6.0)
        wx, wy = f.world(px, py)
        pole_tops.append((wx, wy, gz + 436.0))
        bump("festoon poles")
    for i in range(4):
        a1, a2 = pole_tops[i], pole_tops[(i + 1) % 4]
        if a1 is not None and a2 is not None:
            festoon(f.b, a1[0], a1[1], a1[2], a2[0], a2[1], a2[2], sag=85.0)
    bump("fire lounges")
    return True


# ------------------------------------------------------------------ tea cart
def tea_cart(clear, f, cx, cy):
    """Tea cart beside the fire: canopy on posts, counter facing +lx, back shelves with
    bottles, stools, crates and a lit sign."""
    got = patch_top(clear, f, cx, cy, 420.0, 320.0, 25.0, 70.0, 900.0, "tea cart")
    if got is None:
        return False
    top, zlo = got
    g = f.sub(cx, cy, 0.0, top)
    zlo_rel = zlo - top
    for px in (-320.0, 320.0):
        for py in (-200.0, 200.0):
            g.box("cart_leg", "blackmetal", px, py, zlo_rel, -8.0, 42.0, 42.0)
    g.box("cart_slab", "stonedark", 0.0, 0.0, -16.0, -2.0, 760.0, 500.0)
    g.box("cart_slabtop", "pale", 0.0, 0.0, -2.0, 4.0, 740.0, 480.0)
    g.box("cart_counter", "charcoal", 120.0, 0.0, 4.0, 106.0, 70.0, 420.0)
    g.box("cart_ctop", "marble", 120.0, 0.0, 104.0, 114.0, 94.0, 444.0)
    g.box("cart_led", "glowwarm", 158.0, 0.0, 70.0, 76.0, 4.0, 400.0)
    g.rod("cart_footrail", "brass", 172.0, 0.0, 30.0, 400.0, 3.0, roll=90.0)
    g.box("cart_backcab", "navy", -215.0, 0.0, 4.0, 152.0, 56.0, 420.0)
    for zi in (108.0, 148.0):
        g.box("cart_shelf", "stone", -180.0, 0.0, zi, zi + 6.0, 46.0, 400.0)
        for j in range(7):
            mk = "bottle" if (j + int(zi)) % 2 else "glasslit"
            bottle_at(g, -180.0, -168.0 + j * 56.0, zi + 6.0, mk)
    for (px, py) in ((-300.0, -210.0), (300.0, -210.0), (-300.0, 210.0), (300.0, 210.0)):
        g.cyl("cart_post", "blackmetal", px, py, 4.0, 268.0, 5.0)
    g.boxc("cart_canopy", "cream", 0.0, 0.0, 276.0, 780.0, 580.0, 4.0)
    for by in (-190.0, 0.0, 190.0):
        g.boxc("cart_batten", "navy", 0.0, by, 269.4, 780.0, 9.0, 4.0)
    for px in (-160.0, 160.0):
        g.cyl("cart_lantcord", "blackmetal", px, 0.0, 228.0, 266.0, 1.6)
        g.cone("cart_lantcap", "brass", px, 0.0, 218.0, 228.0, 12.0, 4.0, 3)
        g.ell("cart_lantglobe", "glowwarm", px, 0.0, 206.0, 10.0, 10.0, 12.0)
    for i, sy in enumerate((-140.0, 0.0, 140.0)):
        g.cyl("cart_stoolbase", "blackmetal", 238.0, sy, 4.0, 12.0, 20.0)
        g.cyl("cart_stoolpost", "steel", 238.0, sy, 10.0, 66.0, 3.5)
        g.cyl("cart_stoolring", "brass", 238.0, sy, 28.0, 31.0, 17.0)
        g.cyl("cart_stoolseat", CUSHION_CYCLE[i % len(CUSHION_CYCLE)], 238.0, sy, 64.0, 74.0, 22.0)
        g.box("cart_stoolback", "blackmetal", 260.0, sy, 74.0, 114.0, 5.0, 40.0)
    for sy in (-272.0, 272.0):
        g.box("cart_crate", "stone", -250.0, sy, 4.0, 48.0, 130.0, 110.0)
    g.box("cart_crate2", "stonedark", -250.0, -272.0, 48.0, 88.0, 120.0, 100.0)
    bottle_at(g, -250.0, -272.0, 88.0)
    for sy in (-60.0, 60.0):
        g.cyl("cart_drum", "brass", -330.0, sy, 4.0, 88.0, 26.0)
        g.cyl("cart_drumlid", "blackmetal", -330.0, sy, 88.0, 94.0, 28.0)
    g.box("cart_signpanel", "signback", 394.0, 0.0, 196.0, 252.0, 12.0, 360.0)
    g.text("cart_sign", "DUNE TEA", 403.0, 0.0, 224.0, 34.0, (255, 214, 150))
    g.light("cart_light", 40.0, 0.0, 225.0, 28.0, 1200.0)
    bump("tea carts")
    return True


# ------------------------------------------------------------------ dune viewing deck
def viewing_deck(clear, f, cx, cy, camp_name):
    """The dune viewing deck at the downhill edge: raised stone deck on piers, glass rails,
    steps front and back, loungers, a shade canopy, corner lanterns and the name sign."""
    got = patch_top(clear, f, cx, cy, DECK_W / 2.0, DECK_D / 2.0, 190.0, 120.0, 1700.0, "viewing deck")
    if got is None:
        return False
    top, zlo = got
    g = deck_platform(clear, f, cx, cy, DECK_W, DECK_D, top, zlo, 0.0, steps=True, step_width=340.0)
    step_run(clear, g, "deckback", DECK_W / 2.0, 340.0, -1.0)
    hx, hy = DECK_W / 2.0 - 8.0, DECK_D / 2.0 - 8.0
    railing_run(g, "deck_rail_f1", hx, -hy, hx, -170.0)
    railing_run(g, "deck_rail_f2", hx, 170.0, hx, hy)
    railing_run(g, "deck_rail_l", -hx, hy, hx, hy)
    railing_run(g, "deck_rail_r", hx, -hy, -hx, -hy)
    railing_run(g, "deck_rail_b1", -hx, -hy, -hx, -170.0)
    railing_run(g, "deck_rail_b2", -hx, 170.0, -hx, hy)
    # flat shade canopy over the rear half of the deck
    for px in (-620.0, -80.0):
        for py in (-790.0, 790.0):
            g.cyl("deck_canopypost", "blackmetal", px, py, 0.0, 262.0, 6.0)
            g.ell("deck_canopycap", "brass", px, py, 266.0, 7.0, 7.0, 7.0)
    g.box("deck_canopy", "cream", -350.0, 0.0, 258.0, 264.0, 620.0, 1660.0)
    g.box("deck_canopyedge_f", "navy", -42.0, 0.0, 232.0, 258.0, 3.0, 1660.0)
    g.box("deck_canopyedge_b", "navy", -658.0, 0.0, 232.0, 258.0, 3.0, 1660.0)
    # two loungers facing the view (+lx), a shared side table with a lantern between them
    for sy, mk in ((-480.0, "rust"), (480.0, "sage")):
        lg = g.sub(150.0, sy, 0.0)
        for ry in (-26.0, 26.0):
            lg.box("lounge_rail", "blackmetal", 0.0, ry, 0.0, 10.0, 190.0, 6.0)
        lg.box("lounge_base", "charcoal", 0.0, 0.0, 8.0, 22.0, 190.0, 62.0)
        lg.box("lounge_cushion", mk, 0.0, 0.0, 22.0, 34.0, 185.0, 58.0)
        lg.box("lounge_back", "charcoal", -95.0, 0.0, 30.0, 118.0, 130.0, 58.0, pitch=-28.0)
        lg.box("lounge_backcushion", "ivory", -95.0, 0.0, 40.0, 126.0, 125.0, 54.0, pitch=-28.0)
        lg.ell("lounge_pillow", "cream", -120.0, 0.0, 108.0, 26.0, 24.0, 10.0)
    g.cyl("deck_tablefoot", "blackmetal", 60.0, 0.0, 0.0, 6.0, 22.0)
    g.cyl("deck_tablepost", "blackmetal", 60.0, 0.0, 4.0, 48.0, 4.0)
    g.cyl("deck_tabletop", "marble", 60.0, 0.0, 46.0, 53.0, 34.0)
    lantern_on(g, 60.0, 0.0, 53.0, 0.9)
    # a low bench pair at the front corners, facing the view through the glass
    for sy in (-700.0, 700.0):
        bg = g.sub(DECK_W / 2.0 - 120.0, sy, 0.0)
        bg.box("deck_benchseat", "charcoal", 0.0, 0.0, 0.0, 42.0, 55.0, 200.0)
        bg.box("deck_benchcushion", "ivory", 0.0, 0.0, 42.0, 54.0, 52.0, 192.0)
        bg.box("deck_benchback", "charcoal", -28.0, 0.0, 42.0, 86.0, 12.0, 200.0)
        bg.box("deck_benchpillow", "rust", -20.0, -40.0, 54.0, 80.0, 18.0, 84.0)
    # tall lantern posts at the front corners, lanterns hanging toward the deck centre
    for sy in (-1.0, 1.0):
        px, py = DECK_W / 2.0 - 40.0, sy * (DECK_D / 2.0 - 40.0)
        g.cyl("deck_lantpost", "blackmetal", px, py, 0.0, 300.0, 5.0)
        g.box("deck_lantarm", "blackmetal", px, py - sy * 40.0, 292.0, 300.0, 8.0, 80.0)
        hy2 = py - sy * 72.0
        g.cyl("deck_lantcord", "blackmetal", px, hy2, 262.0, 292.0, 1.6)
        g.cone("deck_lantcap", "brass", px, hy2, 252.0, 262.0, 13.0, 4.0, 3)
        g.ell("deck_lantglobe", "glowwarm", px, hy2, 240.0, 11.0, 11.0, 13.0)
        g.ell("deck_lantbulb", "bulb", px, hy2, 240.0, 5.0, 5.0, 6.0)
    g.light("deck_light", -100.0, 0.0, 240.0, 38.0, 1400.0)
    # the name sign at the foot of the back steps, facing into the camp (-lx)
    sx = cx - DECK_W / 2.0 - 260.0
    gz = ground_at(clear, f, sx, 0.0)
    if gz is not None:
        for sy in (-190.0, 190.0):
            f.cyl("deck_signpost", "blackmetal", sx, sy, gz - 5.0, gz + 248.0, 6.0)
        f.box("deck_signpanel", "signback", sx, 0.0, gz + 178.0, gz + 250.0, 10.0, 470.0)
        f.text("deck_sign", camp_name, sx - 9.0, 0.0, gz + 214.0, 30.0, (255, 214, 150), yaw=180.0)
    bump("viewing decks")
    return True


# ------------------------------------------------------------------ gate, path, planting
def entrance_gate(clear, f, camp_name):
    lx = -2680.0
    gz_c = ground_at(clear, f, lx, 0.0)
    if gz_c is None:
        log("skip entrance gate: no dry ground at the camp rear")
        return
    gz_lo = gz_c
    for sy in (-260.0, 260.0):
        gz = ground_at(clear, f, lx, sy)
        if gz is not None:
            gz_lo = min(gz_lo, gz)
            f.box("gate_pylon", "stone", lx, sy, gz - 8.0, gz + 252.0, 56.0, 56.0)
            f.box("gate_pyloncap", "stonedark", lx, sy, gz + 252.0, gz + 266.0, 72.0, 72.0)
            f.ell("gate_lant", "glowwarm", lx, sy, gz + 282.0, 13.0, 13.0, 15.0)
            f.cone("gate_lantcap", "brass", lx, sy, gz + 294.0, gz + 306.0, 15.0, 5.0, 3)
    f.box("gate_beam", "blackmetal", lx, 0.0, gz_lo + 248.0, gz_lo + 284.0, 34.0, 640.0)
    f.box("gate_signpanel", "signback", lx - 24.0, 0.0, gz_lo + 188.0, gz_lo + 248.0, 8.0, 540.0)
    f.text("gate_sign", camp_name, lx - 31.0, 0.0, gz_lo + 218.0, 30.0, (255, 214, 150), yaw=180.0)
    f.light("gate_light", lx - 60.0, 0.0, gz_lo + 230.0, 26.0, 1000.0)
    bump("entrance gates")


def path_run(clear, f, pts, width=200.0):
    """Stepping slabs along a site-local polyline, each standing on its traced centre."""
    slabs = 0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        seg = math.hypot(x1 - x0, y1 - y0)
        n = max(1, int(seg // 235.0))
        ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
        for i in range(n + 1):
            if slabs and i == 0:
                continue    # joint slab already laid by the previous segment
            t = i / float(n)
            lx, ly = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            gz = ground_at(clear, f, lx, ly)
            if gz is None:
                continue
            mk = "pale" if slabs % 3 == 2 else "stone"
            f.box("path_slab", mk, lx, ly, gz - 14.0, gz + 7.0, 205.0, width, yaw=ang)
            slabs += 1
    bump("path slabs", slabs)
    return slabs


def bollard_lanterns(clear, f):
    for lx, side in ((-2200.0, 1.0), (-1100.0, -1.0), (0.0, 1.0), (1100.0, -1.0)):
        ly = side * 190.0
        gz = ground_at(clear, f, lx, ly)
        if gz is None:
            continue
        f.box("boll_base", "blackmetal", lx, ly, gz - 2.0, gz + 6.0, 20.0, 20.0)
        f.cyl("boll_pole", "blackmetal", lx, ly, gz, gz + 66.0, 5.0)
        f.cyl("boll_glass", "glowwarm", lx, ly, gz + 64.0, gz + 84.0, 6.5)
        f.cyl("boll_band", "brass", lx, ly, gz + 58.0, gz + 64.0, 7.0)
        f.cone("boll_cap", "brass", lx, ly, gz + 84.0, gz + 94.0, 10.0, 3.0, 3)
        bump("bollard lanterns")


def planting(clear, f, rng):
    spots = [(-2400.0, 1950.0), (-2400.0, -1950.0), (-200.0, 2020.0), (250.0, -2080.0),
             (2350.0, 1750.0), (2350.0, -1750.0), (-1200.0, -2000.0), (1700.0, 1500.0)]
    for (lx0, ly0) in spots:
        lx, ly = lx0 + rng.uniform(-120.0, 120.0), ly0 + rng.uniform(-120.0, 120.0)
        gz = ground_at(clear, f, lx, ly)
        if gz is None:
            continue
        s = rng.uniform(0.8, 1.3)
        f.cone("scrub", "leafdry", lx, ly, gz - 5.0, gz + 52.0 * s, 44.0 * s, 16.0 * s, 4)
        f.cone("scrub_top", "leaf", lx + 26.0 * s, ly + 14.0, gz + 18.0 * s, gz + 68.0 * s,
               28.0 * s, 9.0 * s, 4)
        bump("scrub tufts")
    rock_spots = [(-2550.0, 1200.0), (-2550.0, -1200.0), (300.0, 2050.0), (-350.0, -2050.0),
                  (2450.0, 1100.0), (2450.0, -1100.0)]
    for (lx0, ly0) in rock_spots:
        lx, ly = lx0 + rng.uniform(-100.0, 100.0), ly0 + rng.uniform(-100.0, 100.0)
        gz = ground_at(clear, f, lx, ly)
        if gz is None:
            continue
        s = rng.uniform(0.8, 1.4)
        yaw = rng.uniform(0.0, 360.0)
        f.ell("rock", "stone", lx, ly, gz + 4.0 * s, 74.0 * s, 50.0 * s, 32.0 * s, yaw=yaw)
        f.ell("rock_b", "stonedark", lx + 60.0 * s, ly - 22.0 * s, gz + 2.0 * s,
              42.0 * s, 30.0 * s, 20.0 * s, yaw=yaw + 40.0)
        f.ell("dune_drift", "sand", lx - 130.0 * s, ly + 55.0 * s, gz - 6.0 * s,
              120.0 * s, 70.0 * s, 26.0 * s, yaw=yaw + 80.0)
        bump("rocks")
    if PALM_OK[0]:
        for (lx, ly, s) in ((-2520.0, 620.0, 0.95), (-2520.0, -620.0, 1.05)):
            gz = ground_at(clear, f, lx, ly)
            if gz is None:
                continue
            f.cyl("palm_planter", "stonedark", lx, ly, gz - 4.0, gz + 22.0, 84.0)
            f.cyl("palm_soil", "soil", lx, ly, gz + 20.0, gz + 26.0, 70.0)
            wx, wy = f.world(lx, ly)
            f.b.mesh("palm", PALM_PATH, wx, wy, gz + 20.0, rng.uniform(0.0, 360.0), s)
            bump("palms")


# ------------------------------------------------------------------ camp assembly
def build_camp(clear, cx, cy, yaw, camp_name, rng):
    b = Batch()
    f = Frame(b, cx, cy, 0.0, yaw)
    entrance_gate(clear, f, camp_name)
    path_run(clear, f, [(-2550.0, 0.0), (750.0, 0.0)])
    path_run(clear, f, [(-400.0, 0.0), (-400.0, -640.0)])
    path_run(clear, f, [(-1900.0, 0.0), (-1850.0, -700.0), (-1820.0, -1180.0)])
    bollard_lanterns(clear, f)
    for (tx, ty, tlen, twid, roof_mk, cyc) in TENT_SPECS:
        dx, dy = FIRE_C[0] - tx, FIRE_C[1] - ty
        yaw_rel = math.degrees(math.atan2(dy, dx))
        lounge_tent(clear, f, tx, ty, yaw_rel, tlen, twid, roof_mk, cyc)
    fire_lounge(clear, f, FIRE_C[0], FIRE_C[1])
    tea_cart(clear, f, CART_C[0], CART_C[1])
    viewing_deck(clear, f, DECK_C[0], DECK_C[1], camp_name)
    planting(clear, f, rng)
    b.flush()
    bump("camps")


def downhill_yaw(clear, cx, cy):
    """Site yaw facing downhill: steepest descent traced 25 m either side of the centre."""
    ze = clear.ground(cx + 2500.0, cy)
    zw = clear.ground(cx - 2500.0, cy)
    zn = clear.ground(cx, cy + 2500.0)
    zs = clear.ground(cx, cy - 2500.0)
    if None in (ze, zw, zn, zs):
        return 180.0
    dx, dy = -(ze - zw), -(zn - zs)
    if math.hypot(dx, dy) < 30.0:
        return 180.0
    yaw = math.degrees(math.atan2(dy, dx))
    return round(yaw / 10.0) * 10.0


def try_candidate(clear, block_name, require_slope, built_centres):
    """Returns 'built', 'flat' (deferred) or 'skip' for one candidate block."""
    x0, x1, y0, y1 = OP.block(block_name)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    for (bx, by) in built_centres:
        if math.hypot(cx - bx, cy - by) < MIN_SPACING:
            log(f"skip {block_name}: too close to a camp already built")
            return "skip"
    yaw = downhill_yaw(clear, cx, cy)
    f0 = Frame(Batch(), cx, cy, 0.0, yaw)
    if any(keepout(*rel(cx, cy, yaw, lx, ly))
           for lx in (-SITE_LX / 2, SITE_LX / 2) for ly in (-SITE_LY / 2, SITE_LY / 2)):
        log(f"skip {block_name}: inside the River Walk keep-out")
        return "skip"
    zs, misses = sample_grid(clear, f0, -SITE_LX / 2, SITE_LX / 2, -SITE_LY / 2, SITE_LY / 2, 5, 5)
    if misses or not zs:
        log(f"skip {block_name}: {misses}/25 site samples water or no ground")
        return "skip"
    spread = max(zs) - min(zs)
    if spread > MAX_SLOPE_RANGE:
        log(f"skip {block_name}: ground spread {spread:.0f} cm too steep to terrace (>{MAX_SLOPE_RANGE:.0f})")
        return "skip"
    if spread < MIN_SLOPE_RANGE and require_slope:
        log(f"defer {block_name}: flat pad (spread {spread:.0f} cm), not a slope; used only if no slope clears")
        return "flat"
    box = world_aabb(cx, cy, yaw, -SITE_LX / 2 - 100.0, SITE_LX / 2 + 100.0,
                     -SITE_LY / 2 - 100.0, SITE_LY / 2 + 100.0)
    zlo, zhi = min(zs) - 150.0, max(zs) + 650.0
    if not clear.is_clear(box[0], box[1], box[2], box[3], zlo, zhi, what=f"{block_name} camp site"):
        return "skip"
    name = CAMP_NAMES[len(built_centres) % len(CAMP_NAMES)]
    log(f"building '{name}' on {block_name}: centre ({cx:.0f}, {cy:.0f}), facing downhill yaw {yaw:.0f}, "
        f"ground {min(zs):.0f}..{max(zs):.0f} ({spread:.0f} cm slope)")
    rng = random.Random(OP.seed(block_name))
    build_camp(clear, cx, cy, yaw, name, rng)
    clear.claim(box[0], box[1], box[2], box[3], zlo, zhi)
    built_centres.append((cx, cy))
    return "built"


def main():
    built = []
    deferred = []
    try:
        build_materials()
        clear = CC.Clearance(own_prefix=P, log=log)
        own = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
        for a in own:
            eas.destroy_actor(a)
        if own:
            log(f"removed {len(own)} pdc2x_ actors from a previous run")
        for block_name in CANDIDATE_BLOCKS:
            if len(built) >= MAX_CAMPS:
                break
            res = try_candidate(clear, block_name, True, built)
            if res == "flat":
                deferred.append(block_name)
        if len(built) < MAX_CAMPS:
            for block_name in deferred:
                if len(built) >= MAX_CAMPS:
                    break
                log(f"{block_name}: no slope block cleared, using the flat pad as the campsite")
                try_candidate(clear, block_name, False, built)
        log("done: " + str(len(built)) + " desert camp(s) built; counts: "
            + (", ".join(f"{k}={v}" for k, v in sorted(COUNT.items())) or "none"))
        if not built:
            log("no candidate block cleared: nothing built (see skips above)")
    except Exception:
        log("FAILED:\n" + traceback.format_exc())


if __name__ == "__main__":
    main()
    try:
        with open(os.path.splitext(__file__)[0] + ".txt", "w") as fh:
            fh.write("\n".join(LOG) + "\n")
    except Exception:  # noqa: BLE001
        pass
