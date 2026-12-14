"""par_neon_rooftop_skate: Neon rooftop rink (job 1046 of the office swarm).

SWARM.md job row 1046, word for word:
"| 1046 | `par_neon_rooftop_skate` | Neon rooftop rink: a glowing rooftop roller rink with a DJ booth
and a snack bar | `pnrsx_` | `City/Paradise/NeonRink` |  | open |"

What it builds (label prefix pnrsx_, folder City/Paradise/NeonRink; its own materials in that folder,
engine shapes instanced one ISM actor per part, nothing hidden, nothing removed except its own prefix):
- Up to two glowing rooftop roller rinks: one on a Neon District tower roof (bxet_ slabs on the east
  pad blocks SW/SE/NW, never the NE globe block) and one on a Strip hotel roof (osoux_ slabs, rows
  S4/S5). Roofs are found at run time with downward traces the way par_rooftop_dj_decks.py does: flat
  points at least 14 m over the lot/street, then a dense trace grid over the whole deck footprint (plus
  a ring 2 m outside it) that must land on the one host roof at the one height, and a
  city_clear.Clearance check over the footprint with a 4 m margin. Deck sizes are tried largest first
  (30x24 m, then 26x21 m, then 23x18.5 m) at the yaw that faces the district centre / boulevard. One
  rink per host roof, rink centres at least 80 m apart. Anything that cannot be validated is skipped
  and logged whole, never half built.
- Each rink on a paver deck with a granite border (all tops offset so nothing is coplanar): a glass
  windbreak rail round the edge with a neon under-rail strip and a gate gap on the south (stair) side;
  a polished oval roller floor with glowing centre circle, centre and end dots and two lane arcs, a low
  white board ring with a gold kickplate, a dark cap rail and a neon trim strip on the face that looks
  onto the floor, a wide south entrance gap and a staff gap behind the DJ booth; skate rental kiosk on
  the west side (counter, shelves of roller skates, lockers, rental benches, lit sign; skipped whole on
  the smallest deck, where the west strip is too narrow for it); benches south of the rink facing the
  floor and two more facing in from the west rail.
- A raised DJ booth at the north end: platform and step, counter with a neon strip, two platters and a
  mixer, two speaker stacks flanking it with cone grilles on the baffles, a light truss behind with
  coloured cans and a lit name panel facing the floor.
- A snack bar pavilion along the east side: pad, back wall, side walls, roof, counter facing the rink
  with stools, a brass footrail line of taps, lit bottle shelves on the back wall, a glass pastry case,
  cups, pendants and a lit fascia name facing the floor.
- A gated south entrance with a lit neon name sign ("SKYROLL ROOFTOP", "NEON LOOP ROOF"), palms
  flanking it, a walk with bollard lights up to the board gap, festoon string lights over the south
  benches, four neon light poles at the deck corners, stone planters with shrubs and flower dots.
  Point lights cast no shadows and are capped; the rest of the glow is emissive. No people, no real
  brands, no browns on furniture. Additions only; re-running destroys every pnrsx_ actor first (after
  its own materials are made, so a failure stops the run before anything is destroyed) and rebuilds
  the same rinks on the same roofs.

Run in the live editor (PC session only, after jobs 36 out_south and 43 bayx_east_towers):
    py "Scripts/par_neon_rooftop_skate.py"
Log: par_neon_rooftop_skate.txt next to this script. Safe to re-run.
Model: Muse Ember 1.1
"""

import json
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

P = "pnrsx_"
FOLDER = "City/Paradise/NeonRink"
ASSETS = "/Game/City/Paradise/NeonRink"
BLOCKS_JSON = os.path.join(HERE, "bayx_east_blocks.json")

SIZES = [(3000.0, 2400.0), (2600.0, 2100.0), (2300.0, 1850.0)]  # deck sizes tried, largest first
CHECK_H = 700.0          # clearance height over the roof (DJ sign top is deck + ~650)
ROOF_MIN_UP = 1400.0     # roof at least 14 m over the lot/street
FLAT_TOL = 60.0
MARGIN = 400.0           # keep 4 m clear of roof plant, parapets, cores, hatches
MIN_SEP = 8000.0         # rink centres at least 80 m apart
MAX_RINKS = 2            # one Neon District roof, one Strip roof
MAX_LIGHTS = 12
DECK_T = 12.0            # paver top over the host roof surface

NAMES = [
    ("SKYROLL ROOFTOP", "DJ LUMEN SKY", "THE GLOW SNACK BAR"),
    ("NEON LOOP ROOF", "DJ PALM STATIC", "SKATE & SHAKE SNACKS"),
]
NEON_PAIRS = [("neon_pink", "neon_cyan"), ("neon_cyan", "neon_violet")]
NEON_RGB = {
    "neon_pink": (255, 150, 210),
    "neon_cyan": (150, 225, 255),
    "neon_violet": (205, 170, 255),
    "neon_amber": (255, 205, 150),
}

# Optional existing project meshes (palms, shrubs): used when present, engine-shape fallbacks otherwise.
PALM_MESH = "/Game/Exterior/Props/SM_ext_palm"
SHRUB_MESH = "/Game/Exterior/Props/SM_ext_shrub"
TEXT_CANDIDATES = ["/Game/City/Storefronts/M_SF_TextNeon", "/Game/City/Storefronts/M_SF_Text"]

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
NO_SHADOW = ("glow", "bulb", "glass", "neon", "line_", "bloom", "flower")

LOG = []
COUNT = {}
SEQ = {"text": 0, "light": 0}
M = {}
MESH_PATHS = {}
TEXT_MAT = [None]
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


# ------------------------------------------------------------------ own materials
def make_mat(name, rgb, rough=0.65, metal=0.0, emit=None, opacity=None):
    """One material of this job's own, in ASSETS: flat colour, roughness, metal, optional emissive glow
    (emit is a multiplier on rgb) and optional opacity (translucent). Rebuilt in place on a re-run."""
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
    if opacity is not None:
        try:
            m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
        except Exception as e:  # noqa: BLE001
            log(f"  note: {name}: blend mode not set ({e})")
    col = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    col.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 150)
    r.set_editor_property("r", float(rough))
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mt = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 250)
    mt.set_editor_property("r", float(metal))
    mel.connect_material_property(mt, "", MP.MP_METALLIC)
    if opacity is not None:
        o = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 320)
        o.set_editor_property("r", float(opacity))
        mel.connect_material_property(o, "", MP.MP_OPACITY)
    if emit:
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 420)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * emit, rgb[1] * emit, rgb[2] * emit, 1.0))
        mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def make_materials():
    """This job's own materials in its own folder plus the optional meshes/text material lookups.
    Called before anything is destroyed, so a failure stops the run with the old rink untouched."""
    specs = {
        "deck_dark": ("M_Pnrsx_DeckDark", (0.070, 0.070, 0.080), 0.80, 0.0, None, None),
        "pave": ("M_Pnrsx_Pave", (0.500, 0.500, 0.480), 0.85, 0.0, None, None),
        "border": ("M_Pnrsx_Border", (0.300, 0.300, 0.320), 0.70, 0.0, None, None),
        "floor": ("M_Pnrsx_RinkFloor", (0.780, 0.790, 0.800), 0.25, 0.0, None, None),
        "apron": ("M_Pnrsx_Apron", (0.420, 0.420, 0.410), 0.75, 0.0, None, None),
        "board_white": ("M_Pnrsx_BoardWhite", (0.860, 0.860, 0.850), 0.40, 0.0, None, None),
        "black": ("M_Pnrsx_BlackMetal", (0.030, 0.030, 0.035), 0.40, 0.80, None, None),
        "darkmetal": ("M_Pnrsx_DarkMetal", (0.120, 0.130, 0.150), 0.45, 0.60, None, None),
        "steel": ("M_Pnrsx_Steel", (0.560, 0.570, 0.580), 0.32, 1.0, None, None),
        "brass": ("M_Pnrsx_Brass", (0.700, 0.520, 0.180), 0.35, 1.0, None, None),
        "stonewhite": ("M_Pnrsx_StoneWhite", (0.780, 0.770, 0.740), 0.55, 0.0, None, None),
        "planter": ("M_Pnrsx_Planter", (0.440, 0.440, 0.430), 0.80, 0.0, None, None),
        "soil": ("M_Pnrsx_Soil", (0.030, 0.030, 0.030), 0.95, 0.0, None, None),
        "trunk": ("M_Pnrsx_Trunk", (0.230, 0.210, 0.190), 0.90, 0.0, None, None),
        "leaf": ("M_Pnrsx_Leaf", (0.100, 0.320, 0.120), 0.90, 0.0, None, None),
        "leaf_lime": ("M_Pnrsx_LeafLime", (0.250, 0.470, 0.150), 0.90, 0.0, None, None),
        "fabric_navy": ("M_Pnrsx_FabricNavy", (0.080, 0.100, 0.200), 0.95, 0.0, None, None),
        "fabric_cream": ("M_Pnrsx_FabricCream", (0.800, 0.780, 0.720), 0.95, 0.0, None, None),
        "glass": ("M_Pnrsx_Glass", (0.350, 0.500, 0.580), 0.08, 0.0, None, 0.35),
        "line_blue": ("M_Pnrsx_LineBlue", (0.150, 0.350, 0.750), 0.40, 0.0, 0.4, None),
        "neon_pink": ("M_Pnrsx_NeonPink", (1.000, 0.250, 0.650), 0.40, 0.0, 3.5, None),
        "neon_cyan": ("M_Pnrsx_NeonCyan", (0.200, 0.850, 1.000), 0.40, 0.0, 3.5, None),
        "neon_violet": ("M_Pnrsx_NeonViolet", (0.550, 0.300, 1.000), 0.40, 0.0, 3.2, None),
        "neon_amber": ("M_Pnrsx_NeonAmber", (1.000, 0.620, 0.150), 0.40, 0.0, 3.0, None),
        "glow_warm": ("M_Pnrsx_GlowWarm", (1.000, 0.720, 0.380), 0.40, 0.0, 2.5, None),
        "bulb_warm": ("M_Pnrsx_BulbWarm", (1.000, 0.750, 0.420), 0.40, 0.0, 2.8, None),
        "bulb_amber": ("M_Pnrsx_BulbAmber", (1.000, 0.580, 0.180), 0.40, 0.0, 2.8, None),
        "glow_white": ("M_Pnrsx_GlowWhite", (0.920, 0.950, 1.000), 0.40, 0.0, 2.2, None),
        "bottle_blue": ("M_Pnrsx_BottleBlue", (0.060, 0.120, 0.260), 0.15, 0.0, 0.3, None),
        "bottle_green": ("M_Pnrsx_BottleGreen", (0.050, 0.220, 0.100), 0.15, 0.0, 0.35, None),
        "cup_white": ("M_Pnrsx_CupWhite", (0.900, 0.900, 0.900), 0.50, 0.0, None, None),
        "bloom_pink": ("M_Pnrsx_BloomPink", (0.900, 0.450, 0.650), 0.80, 0.0, 0.3, None),
        "bloom_gold": ("M_Pnrsx_BloomGold", (0.900, 0.700, 0.200), 0.80, 0.0, 0.3, None),
    }
    for key, (name, rgb, rough, metal, emit, opacity) in specs.items():
        M[key] = make_mat(name, rgb, rough, metal, emit, opacity)
    for key, path in (("palm", PALM_MESH), ("shrub", SHRUB_MESH)):
        if eal.does_asset_exist(path) and unreal.load_asset(path) is not None:
            MESH_PATHS[key] = path
        else:
            log(f"mesh {key} ({path}) missing: the engine-shape fallback is used")
    for path in TEXT_CANDIDATES:
        if eal.does_asset_exist(path):
            TEXT_MAT[0] = unreal.load_asset(path)
            break
    if TEXT_MAT[0] is None:
        log("no text material found: signs keep the default TextRender material")
    log(f"materials: {len(M)} own materials made in {ASSETS}; "
        f"{len(MESH_PATHS)} optional project meshes present")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


# ------------------------------------------------------------------ instancing
_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh) if isinstance(mesh, str) else mesh
    if sm is None:
        log(f"mesh {mesh} did not load: {label} skipped")
        return None
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a pnrsx_ actor to clean up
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
    for _m in comp.get_materials():
        if _m is not None:
            try:
                base = _m.get_base_material()
            except Exception:  # noqa: BLE001
                continue
            if base is not None and base.get_path_name() not in _flagged:
                _flagged.add(base.get_path_name())
                try:
                    mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                except Exception as e:  # noqa: BLE001
                    log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    box/cyl/ell take centre positions and full sizes (engine-centred 100 cm shapes), while
    Frame.box/boxc take bottom/top heights above the frame. They must not be mixed up."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in M:
            raise KeyError(f"material key {mk!r} has no made material")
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

    def mesh(self, label, path, mk, x, y, z, yaw, sx, sy=None, sz=None):
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        if min(sx, sy, sz) < 0.01:
            return
        self._put(label, path, mk, xform(x, y, z, yaw, 0.0, 0.0, sx, sy, sz))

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
            shadow = not (mk and any(w in mk for w in NO_SHADOW))
            ism_actor(f"{label}_{mk or 'own'}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      M[mk] if mk else None, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (0 faces +x, 90 faces +y)."""
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                   unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_label(P + f"{label}_{SEQ['text']}")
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
    if TEXT_MAT[0] is not None:
        try:
            c.set_editor_property("text_material", TEXT_MAT[0])
        except Exception as e:  # noqa: BLE001
            log(f"  text material not set for {label}: {e}")
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
        if not _capped[0]:
            _capped[0] = True
            log(f"  light cap reached ({MAX_LIGHTS}): the rest of the lights are emissive only")
        return
    a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    a.set_actor_label(P + f"{label}_{SEQ['light']}")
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
    box() takes bottom/top heights above the frame; boxc() takes a centre height."""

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

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def mesh(self, label, path, mk, lx, ly, z, yaw, sx, sy=None, sz=None):
        x, y = self.world(lx, ly)
        self.b.mesh(label, path, mk, x, y, self.oz + z, self.yaw + yaw, sx, sy, sz)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


def world_bbox(cx, cy, yaw, w, d):
    """(x0, x1, y0, y1) of a w x d footprint centred at cx, cy and turned by yaw."""
    r = math.radians(yaw)
    ex = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    ey = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - ex, cx + ex, cy - ey, cy + ey


# ------------------------------------------------------------------ small parts
def bollard(f, lx, ly, z0):
    """A slim black path bollard with a brass band and a warm glowing head under a cap."""
    f.box("boll_base", "black", lx, ly, z0 - 1.0, z0 + 2.0, 18.0, 18.0)
    f.cyl("boll_pole", "black", lx, ly, z0, z0 + 66.0, 5.5)
    f.cyl("boll_band", "brass", lx, ly, z0 + 62.0, z0 + 68.0, 6.5)
    f.cyl("boll_glass", "bulb_warm", lx, ly, z0 + 67.5, z0 + 84.0, 5.0)
    f.cyl("boll_cap", "black", lx, ly, z0 + 83.5, z0 + 90.0, 7.0)
    bump("bollard lights")


def bench(f, lx, ly, z0, yaw=0.0):
    """A spectator bench facing local +ly of its own frame: pale slats on black steel legs.
    Backrest on the -ly side, so at yaw 0 it faces +y, at yaw 270 it faces +x. 220 cm long."""
    bf = f.sub(lx, ly, yaw, z0)
    for sy in (-24.0, 0.0, 24.0):
        bf.box("bench_seat", "stonewhite", 0.0, sy, 44.0, 49.0, 220.0, 18.0)
    for zb, zt in ((68.0, 76.0), (92.0, 100.0)):
        bf.box("bench_back", "stonewhite", 0.0, -36.0, zb, zt, 220.0, 6.0)
    for sx in (-98.0, 98.0):
        bf.box("bench_leg", "darkmetal", sx, 0.0, -2.0, 44.0, 8.0, 62.0)
        bf.box("bench_backpost", "darkmetal", sx, -36.0, 44.0, 100.0, 6.0, 6.0)
    bump("benches")


def bar_stool(f, lx, ly, z0):
    f.cyl("stool_seat", "fabric_navy", lx, ly, z0 + 78.0, z0 + 90.0, 24.0)
    f.cyl("stool_post", "steel", lx, ly, z0 + 20.0, z0 + 78.0, 3.5)
    f.cyl("stool_foot", "steel", lx, ly, z0 + 2.0, z0 + 20.0, 16.0)
    f.cyl("stool_base", "darkmetal", lx, ly, z0, z0 + 4.0, 20.0)
    bump("bar stools")


def shrub_at(f, rng, lx, ly, z0, scale=0.8):
    if "shrub" in MESH_PATHS:
        f.mesh("shrub", MESH_PATHS["shrub"], "leaf", lx, ly, z0, rng.uniform(0.0, 360.0), scale)
    else:
        f.ell("shrub", "leaf", lx, ly, z0 + 38.0 * scale, 62.0 * scale, 62.0 * scale, 40.0 * scale)
    bump("shrubs")


def palm_at(f, rng, lx, ly, z0, scale=None):
    """A palm in a round stone planter with soil under the rim and a shrub at its foot; the low
    engine-shapes palm (trunk and flattened crown masses) stands in when the project mesh is missing."""
    s = scale or rng.uniform(0.95, 1.2)
    f.cyl("palm_pot", "planter", lx, ly, z0, z0 + 55.0, 85.0)
    f.cyl("palm_soil", "soil", lx, ly, z0 + 50.0, z0 + 57.0, 74.0)
    if "palm" in MESH_PATHS:
        f.mesh("palm", MESH_PATHS["palm"], "leaf", lx, ly, z0 + 57.0, rng.uniform(0.0, 360.0), s)
    else:
        f.cyl("palm_trunk", "trunk", lx, ly, z0 + 57.0, z0 + 290.0 * s, 11.0)
        for k in range(6):
            a = rng.uniform(0.0, 360.0)
            dx, dy = rel(0.0, 0.0, a, 48.0 * s, 0.0)
            f.ell("palm_frond", "leaf" if k % 2 else "leaf_lime", lx + dx, ly + dy,
                  z0 + 305.0 * s, 95.0 * s, 42.0 * s, 20.0 * s, yaw=a)
    shrub_at(f, rng, lx + 105.0, ly + 40.0, z0, scale=rng.uniform(0.55, 0.75))
    bump("palms")


def planter_box(f, rng, lx, ly, z0):
    """A low stone planter with soil, a shrub and two flower dots (no two surfaces coplanar)."""
    f.box("plant_wall", "planter", lx, ly, z0, z0 + 42.0, 240.0, 240.0)
    f.box("plant_soil", "soil", lx, ly, z0 + 42.0, z0 + 48.0, 216.0, 216.0)
    shrub_at(f, rng, lx, ly, z0 + 48.0, scale=rng.uniform(0.8, 1.0))
    for dx, dy in ((-70.0, 60.0), (75.0, -55.0)):
        f.ell("flower", "bloom_pink" if dx < 0 else "bloom_gold", lx + dx, ly + dy, z0 + 58.0, 10.0, 10.0, 7.0)
    bump("planters")


def festoon(b, x0, y0, z0, x1, y1, z1, sag=60.0, step=240.0):
    """A sagging wire with warm bulbs between two world points (above head height)."""
    ln = math.hypot(x1 - x0, y1 - y0)
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                    z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        hl = math.hypot(dx, dy)
        if hl < 0.5:
            continue
        b.box("fest_wire", "black", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, dz), 1.2, 1.2, math.degrees(math.atan2(dy, dx)),
              -math.degrees(math.atan2(dz, hl)))
    for i, p in enumerate(pts[1:-1]):
        b.cyl("fest_holder", "black", p[0], p[1], p[2] - 0.25, 3.5, 1.2)
        b.ell("fest_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 8.0, 4.0, 4.0, 5.5)
    bump("festoon spans")


def mast_post(b, ox, oy, oz, top_z):
    """A festoon post: dark pole on a square plate with a brass collar near the top."""
    b.box("post_plate", "black", ox, oy, oz + 1.0, 26.0, 26.0, 4.0)
    pole_len = top_z - 8.0 - oz
    b.cyl("post_pole", "black", ox, oy, (oz + top_z - 8.0) / 2.0, pole_len, 5.0)
    b.cyl("post_collar", "brass", ox, oy, top_z - 10.0, 8.0, 6.5)
    b.cyl("post_cap", "black", ox, oy, top_z - 4.0, 8.0, 7.0)
    bump("festoon posts")


def neon_pole(f, lx, ly, z0, mk):
    """A 5.5 m neon light pole at the deck corners: concrete base, tapered dark pole, a glowing
    neon head band and one shadowless point light in the neon colour."""
    f.box("neonpole_base", "apron", lx, ly, z0 - 2.0, z0 + 26.0, 64.0, 64.0)
    f.cyl("neonpole_pole", "darkmetal", lx, ly, z0 + 26.0, z0 + 520.0, 9.0)
    f.box("neonpole_head", "black", lx, ly, z0 + 500.0, z0 + 548.0, 46.0, 46.0)
    f.box("neonpole_band", mk, lx, ly, z0 + 512.0, z0 + 524.0, 50.0, 50.0)
    f.box("neonpole_lens", "glow_white", lx, ly, z0 + 488.0, z0 + 500.0, 34.0, 34.0)
    f.light("neonpole_light", lx, ly, z0 + 480.0, 70.0, 2200.0, NEON_RGB[mk])
    bump("neon poles")


# ------------------------------------------------------------------ the rink pieces
def build_glass_rail(f, hw, hd, gate_cx, mk_neon):
    """A glass windbreak round the deck edge (posts, steel shoe, glass panes, steel top rail, a neon
    strip on the inside face) with a gate gap centred on gate_cx in the south run."""
    rx, ry = hw - 60.0, hd - 60.0
    gap = 360.0

    def run(x0, y0, x1, y1, nx, ny):
        ln = math.hypot(x1 - x0, y1 - y0)
        if ln < 20.0:
            return
        n = max(1, int(round(ln / 220.0)))
        for i in range(n + 1):
            t = i / n
            f.box("rail_post", "steel", x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 0.0, 112.0, 8.0, 8.0)
        mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        vert = abs(x1 - x0) < 0.5
        sx, sy = (10.0, ln) if vert else (ln, 10.0)
        f.box("rail_shoe", "steel", mx, my, 0.0, 12.0, sx, sy)
        gx, gy = (4.0, ln) if vert else (ln, 4.0)
        f.box("rail_glass", "glass", mx, my, 12.0, 102.0, gx, gy)
        tx, ty = (9.0, ln) if vert else (ln, 9.0)
        f.box("rail_top", "steel", mx, my, 102.0, 112.0, tx, ty)
        # neon strip just inside the glass face: proud of the pane toward the deck interior
        if vert:
            f.box("rail_neon", mk_neon, mx + nx * 4.0, my, 92.0, 98.0, 2.0, ln - 10.0)
        else:
            f.box("rail_neon", mk_neon, mx, my + ny * 4.0, 92.0, 98.0, ln - 10.0, 2.0)
        bump("rail runs")

    run(-rx, ry, rx, ry, 0.0, -1.0)      # north
    run(rx, -ry, rx, ry, -1.0, 0.0)      # east
    run(-rx, -ry, -rx, ry, 1.0, 0.0)     # west
    run(-rx, -ry, gate_cx - gap / 2.0, -ry, 0.0, 1.0)   # south, west of the gate
    run(gate_cx + gap / 2.0, -ry, rx, -ry, 0.0, 1.0)    # south, east of the gate
    for s in (-1.0, 1.0):
        f.box("gate_post", "steel", gate_cx + s * gap / 2.0, -ry, 0.0, 120.0, 12.0, 12.0)
        f.box("gate_cap", "bulb_warm", gate_cx + s * gap / 2.0, -ry, 120.0, 130.0, 14.0, 14.0)
    bump("gate posts", 2)


def build_oval_rink(rf, half_a, half_b, mk_a, mk_b):
    """The oval roller floor, its markings and the board ring with neon trim.
    rf is the rink-centre frame on the deck top; floor top is z 8 above it."""
    # concrete apron, then the polished oval floor sheet (tops offset, never coplanar)
    rf.box("apron", "apron", 0.0, 0.0, -4.0, 2.0, 2 * half_a + 500.0, 2 * half_b + 500.0)
    rf.cyl("floor", "floor", 0.0, 0.0, 2.0, 8.0, half_a, ry=half_b)
    # glowing centre circle, dots and lane arcs just above the floor (no flicker)
    cr = min(420.0, half_b * 0.62)
    rf.cyl("mark_centre", mk_a, 0.0, 0.0, 8.6, 9.6, cr)
    rf.cyl("mark_centre_in", "floor", 0.0, 0.0, 8.6, 9.7, cr * 0.86)
    rf.cyl("mark_dot", mk_b, 0.0, 0.0, 8.6, 9.8, 55.0)
    for s in (-1.0, 1.0):
        rf.cyl("mark_dot_end", mk_b, s * half_a * 0.7, 0.0, 8.6, 9.8, 50.0)

    def angle_gap(t, centre, half):
        d = abs((t - centre + math.pi) % (2.0 * math.pi) - math.pi)
        return d < half

    for k in range(36):
        t0 = 2.0 * math.pi * k / 36.0
        t1 = 2.0 * math.pi * (k + 1) / 36.0
        if angle_gap((t0 + t1) / 2.0, -math.pi / 2.0, 0.27):
            continue
        for rr, mk in ((0.86, mk_b), (0.72, "line_blue")):
            ax, ay = half_a * rr * math.cos(t0), half_b * rr * math.sin(t0)
            bx, by = half_a * rr * math.cos(t1), half_b * rr * math.sin(t1)
            ln = math.hypot(bx - ax, by - ay) * 1.05
            yaw = math.degrees(math.atan2(by - ay, bx - ax))
            rf.boxc("lane_arc", mk, (ax + bx) / 2.0, (ay + by) / 2.0, 9.0, ln, 14.0, 1.2, yaw=yaw)
    bump("lane arcs")
    # board ring: short tangent segments closing joint to joint, gaps south (entrance) and north (staff)
    gap_s, gap_n = 0.24, 0.10
    n = 44
    pts = [(half_a * math.cos(2.0 * math.pi * k / n), half_b * math.sin(2.0 * math.pi * k / n)) for k in range(n)]
    for k in range(n):
        tmid = 2.0 * math.pi * (k + 0.5) / n
        if angle_gap(tmid, -math.pi / 2.0, gap_s) or angle_gap(tmid, math.pi / 2.0, gap_n):
            continue
        p0, p1 = pts[k], pts[(k + 1) % n]
        mx, my = (p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0
        ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1]) * 1.14   # a touch long so joints close
        yaw = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
        dl = math.hypot(mx, my) or 1.0
        nx, ny = -mx / dl, -my / dl      # inward normal, toward the rink centre
        rf.box("board_kick", "black", mx, my, 8.0, 26.0, ln, 13.0, yaw=yaw)
        rf.box("board_gold", "brass", mx, my, 26.0, 32.0, ln, 13.5, yaw=yaw)
        rf.box("board_white", "board_white", mx, my, 32.0, 98.0, ln, 12.0, yaw=yaw)
        rf.box("board_cap", "darkmetal", mx, my, 98.0, 107.0, ln, 17.0, yaw=yaw)
        rf.box("board_neon", mk_a, mx + nx * 8.0, my + ny * 8.0, 78.0, 89.0, ln - 8.0, 3.0, yaw=yaw)
        if k % 4 == 0:
            rf.box("board_post", "steel", p0[0] - nx * 10.0, p0[1] - ny * 10.0, 2.0, 103.0, 9.0, 9.0, yaw=yaw)
        bump("board segments")
    for centre, half in ((-math.pi / 2.0, gap_s), (math.pi / 2.0, gap_n)):
        for s in (-1.0, 1.0):
            gx, gy = half_a * math.cos(centre + s * half), half_b * math.sin(centre + s * half)
            rf.box("gate_post", "darkmetal", gx, gy, 8.0, 107.0, 14.0, 14.0)
            rf.ell("gate_cap", mk_b, gx, gy, 114.0, 10.0, 10.0, 7.0)
    bump("rink gates", 2)


def build_dj_booth(f, cx, cy, dj_name, mk_a, mk_b, pw):
    """The raised DJ booth: platform (pw wide), counter facing the floor (-y), decks, speaker stacks
    flanking the platform, light truss with the lit DJ name behind."""
    dj = f.sub(cx, cy, 0.0)
    top_w = min(820.0, pw * 0.84)
    base_w = top_w - 40.0
    dj.box("dj_platform", "darkmetal", 0.0, 0.0, 0.0, 90.0, pw, 300.0)
    dj.box("dj_platform_top", "apron", 0.0, 0.0, 90.0, 98.0, pw + 40.0, 320.0)
    dj.box("dj_step", "apron", 0.0, -190.0, 0.0, 48.0, 340.0, 80.0)
    dj.box("dj_counter", "black", 0.0, -80.0, 98.0, 210.0, base_w, 70.0)
    dj.box("dj_counter_top", "stonewhite", 0.0, -80.0, 210.0, 218.0, top_w, 86.0)
    dj.box("dj_counter_neon", mk_a, 0.0, -116.5, 150.0, 162.0, base_w - 40.0, 3.0)
    for sx in (-240.0, 240.0):
        dj.box("dj_deck", "darkmetal", sx, -70.0, 218.0, 236.0, 290.0, 46.0)
        dj.cyl("dj_platter", "steel", sx, -70.0, 236.0, 242.0, 52.0)
        dj.cyl("dj_platter_in", "black", sx, -70.0, 236.0, 244.0, 18.0)
    dj.box("dj_mixer", "black", 0.0, -72.0, 218.0, 250.0, 180.0, 38.0)
    dj.box("dj_mixer_neon", mk_b, 0.0, -72.0, 250.0, 253.0, 150.0, 20.0)
    spk_x = pw / 2.0 + 105.0
    for sx in (-spk_x, spk_x):       # speaker stacks flanking the platform, cones facing the floor
        dj.box("spk_stack", "black", sx, -30.0, 0.0, 240.0, 150.0, 120.0)
        dj.box("spk_top", "black", sx, -30.0, 240.0, 380.0, 130.0, 104.0)
        dj.ell("spk_cone_low", "darkmetal", sx, -93.0, 120.0, 52.0, 8.0, 52.0)
        dj.ell("spk_cone_hi", "darkmetal", sx, -85.0, 310.0, 40.0, 7.0, 40.0)
        dj.ell("spk_cone_in", "steel", sx, -98.0, 120.0, 20.0, 5.0, 20.0)
    tr_x = pw / 2.0 + 10.0
    for sx in (-tr_x, tr_x):         # light truss behind the booth
        dj.box("truss_post", "darkmetal", sx, 130.0, 0.0, 540.0, 16.0, 16.0)
    dj.box("truss_bar", "darkmetal", 0.0, 130.0, 520.0, 542.0, pw + 120.0, 14.0)
    for i, sx in enumerate((-420.0, -140.0, 140.0, 420.0)):
        dj.boxc("truss_can", mk_a if i % 2 == 0 else mk_b, sx, 114.0, 500.0, 34.0, 30.0, 40.0, pitch=28.0)
    panel_w = min(840.0, pw * 0.86)
    dj.box("dj_sign_panel", "black", 0.0, 138.0, 542.0, 640.0, panel_w, 10.0)
    dj.box("dj_sign_neon", mk_a, 0.0, 131.5, 578.0, 586.0, panel_w - 80.0, 3.0)
    dj.text("dj_name", dj_name, 0.0, 127.0, 612.0, 46.0, (255, 214, 240), yaw=270.0)
    dj.light("dj_light", 0.0, -40.0, 320.0, 80.0, 2400.0, (255, 190, 220))
    dj.light("dj_light_back", 0.0, 60.0, 420.0, 50.0, 1800.0, (170, 220, 255))
    bump("DJ booths", 1)


def build_snack_bar(f, cx, cy, length, name, mk_a, mk_b):
    """The snack bar pavilion along the east side, counter facing the rink (-x): pad, back wall,
    side walls, roof, stools, taps, lit bottle shelves, pastry case and a lit fascia."""
    sn = f.sub(cx, cy, 0.0)
    sn.box("snack_pad", "border", 0.0, 0.0, -2.0, 4.0, 420.0, length + 120.0)
    sn.box("snack_back", "stonewhite", 170.0, 0.0, 4.0, 290.0, 20.0, length)
    sn.box("snack_side_n", "stonewhite", 0.0, length / 2.0, 4.0, 290.0, 360.0, 20.0)
    sn.box("snack_side_s", "stonewhite", 0.0, -length / 2.0, 4.0, 290.0, 360.0, 20.0)
    sn.box("snack_roof", "darkmetal", 0.0, 0.0, 290.0, 312.0, 460.0, length + 80.0)
    sn.box("snack_fascia", "black", -225.0, 0.0, 262.0, 312.0, 12.0, length + 80.0)
    sn.box("snack_fascia_neon", mk_b, -232.5, 0.0, 284.0, 290.0, 3.0, length - 40.0)
    sn.text("snack_name", name, -238.0, 0.0, 275.0, 30.0, (255, 214, 240), yaw=180.0)
    sn.box("snack_counter_base", "darkmetal", -140.0, 0.0, 4.0, 96.0, 50.0, length - 60.0)
    sn.box("snack_counter_top", "stonewhite", -140.0, 0.0, 96.0, 104.0, 86.0, length - 40.0)
    sn.box("snack_counter_neon", mk_a, -166.5, 0.0, 58.0, 64.0, 3.0, length - 80.0)
    sn.box("snack_footrail", "brass", -172.0, 0.0, 22.0, 26.0, 4.0, length - 80.0)
    for zi in (140.0, 195.0, 250.0):
        sn.box("snack_shelf", "darkmetal", 130.0, 0.0, zi, zi + 6.0, 30.0, length - 80.0)
        for i in range(max(2, int((length - 120.0) / 60.0))):
            by = -length / 2.0 + 90.0 + i * 60.0 + (20.0 if int(zi) % 2 else 0.0)
            mk = ("bottle_blue", "bottle_green", "cup_white")[(i + int(zi) // 5) % 3]
            sn.cyl("snack_bottle", mk, 130.0, by, zi + 6.0, zi + 32.0, 4.6)
    sn.box("snack_backglow", "glow_warm", 158.5, 0.0, 100.0, 260.0, 3.0, length - 60.0)
    n_stools = max(3, int(length / 220.0))
    for i in range(n_stools):
        bar_stool(sn, -260.0, -length / 2.0 + (i + 0.5) * length / n_stools, 0.0)
    for i in range(3):
        ty = -length / 2.0 + (i + 0.5) * length / 3.0
        sn.cyl("snack_tap", "brass", -140.0, ty, 104.0, 130.0, 2.4)
        sn.box("snack_tap_head", "black", -140.0, ty, 130.0, 142.0, 8.0, 8.0)
    # glass pastry case on the counter, south end, with amber pastries inside
    py = -length / 2.0 + 170.0
    sn.box("snack_case_base", "steel", -140.0, py, 104.0, 110.0, 62.0, 150.0)
    sn.box("snack_case_glass", "glass", -140.0, py, 110.0, 138.0, 56.0, 144.0)
    for i in range(3):
        sn.ell("snack_pastry", "neon_amber", -140.0, py - 40.0 + i * 40.0, 116.0, 9.0, 12.0, 6.0)
    for i in range(3):   # a stack of cups at the north end of the counter
        sn.cyl("snack_cup", "cup_white", -120.0, length / 2.0 - 150.0, 104.0 + i * 9.0, 112.0 + i * 9.0, 5.0)
    sn.cyl("snack_pendant_rod", "black", -40.0, 0.0, 262.0, 290.0, 1.8)
    sn.ell("snack_pendant", "bulb_warm", -40.0, 0.0, 254.0, 9.0, 9.0, 12.0)
    sn.light("snack_light", -40.0, 0.0, 250.0, 45.0, 950.0)
    bump("snack bars", 1)


def build_rental(f, cx, cy, mk_a, mk_b):
    """Skate rental kiosk on the west side, counter facing the rink (+x): hut, skate shelves,
    a locker bank to its south and rental benches outside the hatch."""
    k = f.sub(cx, cy, 0.0)
    k.box("rent_floor", "border", 0.0, 0.0, -2.0, 4.0, 420.0, 640.0)
    k.box("rent_back", "stonewhite", -170.0, 0.0, 4.0, 290.0, 20.0, 480.0)
    k.box("rent_side_n", "stonewhite", 0.0, 230.0, 4.0, 290.0, 360.0, 20.0)
    k.box("rent_side_s", "stonewhite", 0.0, -230.0, 4.0, 290.0, 360.0, 20.0)
    k.box("rent_roof", "darkmetal", 0.0, 0.0, 290.0, 312.0, 460.0, 560.0)
    k.box("rent_fascia", "black", 225.0, 0.0, 262.0, 312.0, 12.0, 560.0)
    k.box("rent_fascia_neon", mk_a, 232.5, 0.0, 284.0, 290.0, 3.0, 520.0)
    k.text("rent_name", "SKATE RENTAL", 238.0, 0.0, 275.0, 28.0, (170, 225, 255), yaw=0.0)
    k.box("rent_counter_base", "darkmetal", 140.0, 0.0, 4.0, 96.0, 50.0, 420.0)
    k.box("rent_counter_top", "stonewhite", 140.0, 0.0, 96.0, 104.0, 86.0, 440.0)
    k.box("rent_counter_neon", mk_b, 166.5, 0.0, 58.0, 64.0, 3.0, 400.0)
    for zi in (130.0, 185.0, 240.0):     # shelves of roller skates against the back wall
        k.box("rent_shelf", "darkmetal", -140.0, 0.0, zi, zi + 5.0, 40.0, 420.0)
        for i in range(5):
            for by in (-180.0 + i * 90.0 - 14.0, -180.0 + i * 90.0 + 14.0):
                k.box("rent_boot", "black", -140.0, by, zi + 14.0, zi + 36.0, 30.0, 13.0)
                k.box("rent_boot_toe", "black", -122.0, by, zi + 14.0, zi + 24.0, 18.0, 13.0)
                k.box("rent_boot_strap", mk_a if i % 2 else mk_b, -140.0, by, zi + 29.0, zi + 33.0, 32.0, 15.0)
                for wx in (-148.0, -128.0):
                    for wy in (by - 3.0, by + 3.0):
                        k.ell("rent_wheel", "cup_white", wx, wy, zi + 9.5, 2.0, 4.5, 4.5)
    lk = k.sub(0.0, -430.0, 0.0)         # locker bank south of the kiosk, doors facing the rink (+x)
    lk.box("locker_body", "darkmetal", 0.0, 0.0, 0.0, 210.0, 70.0, 420.0)
    for row in range(4):
        lz = 12.0 + row * 50.0
        for ly in (-105.0, 105.0):
            lk.box("locker_door", "steel", 36.5, ly, lz, lz + 42.0, 3.0, 190.0)
            lk.box("locker_slot", "black", 38.5, ly, lz + 30.0, lz + 35.0, 2.0, 60.0)
    bench(k, 330.0, 140.0, 0.0, yaw=270.0)    # rental benches outside the hatch, facing the rink
    bench(k, 330.0, 300.0, 0.0, yaw=270.0)
    k.cyl("rent_pendant_rod", "black", 60.0, 0.0, 262.0, 290.0, 1.8)
    k.ell("rent_pendant", "bulb_warm", 60.0, 0.0, 254.0, 9.0, 9.0, 12.0)
    k.light("rent_light", 60.0, 0.0, 250.0, 40.0, 850.0)
    bump("rental kiosks", 1)


# ------------------------------------------------------------------ one rink
def build_rink(b, cx, cy, roof_z, yaw, w, d, name, dj_name, snack_name, mk_a, mk_b, rng):
    """Queue one whole rooftop rink on its validated deck rect (deck top DECK_T over the host roof)."""
    hw, hd = w / 2.0, d / 2.0
    deckf = Frame(b, cx, cy, roof_z, yaw)
    f = Frame(b, cx, cy, roof_z + DECK_T, yaw)
    # deck: dark screed, pale paver field, granite border (tops 11 / 13 over the roof, never coplanar)
    deckf.box("deck_screed", "deck_dark", 0.0, 0.0, 1.0, 4.0, w, d)
    deckf.box("deck_field", "pave", 0.0, 0.0, 4.0, DECK_T - 1.0, w - 110.0, d - 110.0)
    deckf.box("deck_bord_n", "border", 0.0, hd - 27.0, DECK_T - 1.0, DECK_T + 1.0, w, 54.0)
    deckf.box("deck_bord_s", "border", 0.0, -hd + 27.0, DECK_T - 1.0, DECK_T + 1.0, w, 54.0)
    deckf.box("deck_bord_e", "border", hw - 27.0, 0.0, DECK_T - 1.0, DECK_T + 1.0, 54.0, d - 108.0)
    deckf.box("deck_bord_w", "border", -hw + 27.0, 0.0, DECK_T - 1.0, DECK_T + 1.0, 54.0, d - 108.0)
    bump("decks", 1)

    # layout, derived from the deck so every tried size keeps clearances (see module docstring).
    # half_a is capped so the east board tip stays 120 cm west of the snack stools on every size.
    rink_cx, rink_cy = -hw * 0.12, -hd * 0.08
    half_a = min(950.0, hw * 0.64, 1.12 * hw - 710.0)
    half_b = half_a * 0.58
    dj_cy = rink_cy + half_b + 400.0
    pw = min(1100.0, hw * 0.86)      # DJ platform width
    snack_cx, snack_len = hw - 330.0, min(1000.0, hd * 0.85)
    rent_cx, rent_cy = -hw + 270.0, hd * 0.30
    bench_y = max(-hd + 230.0, rink_cy - half_b - 330.0)
    bench_centres = []              # (x, y) of every bench, so planters never land on one

    build_glass_rail(f, hw, hd, rink_cx, mk_a)
    rf = f.sub(rink_cx, rink_cy, 0.0)
    build_oval_rink(rf, half_a, half_b, mk_a, mk_b)
    build_dj_booth(f, rink_cx, dj_cy, dj_name, mk_a, mk_b, pw)
    build_snack_bar(f, snack_cx, rink_cy, snack_len, snack_name, mk_a, mk_b)
    if w >= 2600.0:                 # the rental kiosk needs the west strip of the two larger decks
        build_rental(f, rent_cx, rent_cy, mk_a, mk_b)
        bench_centres += [(rent_cx + 330.0, rent_cy + 140.0), (rent_cx + 330.0, rent_cy + 300.0)]
    else:
        log(f"deck {w:.0f}x{d:.0f}: skate rental kiosk skipped (west strip too narrow), benches only")

    # entrance walk from the south gate gap up to the board gap, dark band with neon edges
    walk_y0, walk_y1 = -hd + 110.0, rink_cy - half_b - 10.0
    walk_cy, walk_len = (walk_y0 + walk_y1) / 2.0, walk_y1 - walk_y0
    if walk_len > 60.0:
        f.box("walk", "border", rink_cx, walk_cy, 0.0, 3.0, 340.0, walk_len)
        f.box("walk_band", "deck_dark", rink_cx, walk_cy, 3.0, 5.5, 180.0, walk_len)
        for s in (-1.0, 1.0):
            f.box("walk_neon", mk_a, rink_cx + s * 162.0, walk_cy, 3.0, 5.5, 8.0, walk_len)
        bollard(f, rink_cx - 260.0, walk_y0 + 260.0, 0.0)
        bollard(f, rink_cx + 260.0, walk_y0 + 260.0, 0.0)
        bollard(f, rink_cx - 260.0, (walk_y0 + walk_y1) / 2.0, 0.0)
        bollard(f, rink_cx + 260.0, (walk_y0 + walk_y1) / 2.0, 0.0)

    # entrance gate in the south rail: stone pylons, beam, lit neon name sign facing south
    gy = -hd + 60.0
    for s in (-1.0, 1.0):
        f.box("gate_pylon", "planter", rink_cx + s * 380.0, gy, 0.0, 300.0, 60.0, 60.0)
        f.box("gate_pylon_cap", "black", rink_cx + s * 380.0, gy, 300.0, 316.0, 76.0, 76.0)
        f.boxc("gate_lamp", "bulb_warm", rink_cx + s * 380.0, gy, 288.0, 30.0, 12.0, 14.0)
    f.box("gate_beam", "black", rink_cx, gy, 300.0, 322.0, 840.0, 20.0)
    f.box("gate_sign", "black", rink_cx, gy - 12.0, 322.0, 392.0, 720.0, 10.0)
    f.box("gate_neon_top", mk_a, rink_cx, gy - 18.5, 384.0, 390.0, 680.0, 3.0)
    f.box("gate_neon_bot", mk_b, rink_cx, gy - 18.5, 328.0, 334.0, 680.0, 3.0)
    f.text("gate_name", name, rink_cx, gy - 20.0, 357.0, 42.0, (255, 214, 240), yaw=270.0)
    f.light("gate_light", rink_cx, gy + 120.0, 340.0, 45.0, 1000.0)
    palm_at(f, rng, rink_cx - 520.0, -hd + 260.0, 0.0, scale=1.05)
    palm_at(f, rng, rink_cx + 520.0, -hd + 260.0, 0.0, scale=0.95)
    bump("entrance gates", 1)

    # south spectator benches facing the floor (+y), clear of the entrance walk (x rink_cx +-170)
    for off in (-850.0, 850.0, -1700.0, 1700.0):
        bx = rink_cx + off
        if abs(bx) + 130.0 < hw - 80.0:
            bench(f, bx, bench_y, 0.0, yaw=0.0)
            bench_centres.append((bx, bench_y))
    # two west benches facing the rink (+x), south section clear of the rental kiosk and lockers
    for wy in (-hd * 0.42, -hd * 0.42 - 320.0):
        bench(f, -hw + 260.0, wy, 0.0, yaw=270.0)
        bench_centres.append((-hw + 260.0, wy))

    # neon poles at the deck corners, alternating the pair's colours
    for i, (px, py) in enumerate(((-hw + 200.0, -hd + 200.0), (hw - 200.0, -hd + 200.0),
                                  (-hw + 200.0, hd - 200.0), (hw - 200.0, hd - 200.0))):
        neon_pole(f, px, py, 0.0, mk_a if i % 2 == 0 else mk_b)

    # planters in the free corners, clear of the poles and the snack pad, and never on a bench:
    # east planters sit 180 cm beyond the snack pad ends, south-west in the free south-west corner
    snack_edge = (snack_len + 120.0) / 2.0
    planter_spots = [
        ("se", hw - 420.0, rink_cy - snack_edge - 180.0),
        ("ne", hw - 420.0, rink_cy + snack_edge + 180.0),
        ("sw", -hw + 300.0, -hd + 500.0),
    ]
    for tag, px, py in planter_spots:
        if any(abs(px - bx) < 270.0 and abs(py - by) < 170.0 for (bx, by) in bench_centres):
            log(f"planter {tag} at ({px:.0f}, {py:.0f}) skipped: a bench stands there")
            continue
        planter_box(f, rng, px, py, 0.0)

    # festoon string lights over the south benches, between two mast posts inside the rail
    post_off = min(1100.0, hw - 260.0)
    p0 = f.world(rink_cx - post_off, bench_y - 150.0)
    p1 = f.world(rink_cx + post_off, bench_y - 150.0)
    top_z = roof_z + DECK_T + 340.0
    mast_post(b, p0[0], p0[1], roof_z + DECK_T, top_z)
    mast_post(b, p1[0], p1[1], roof_z + DECK_T, top_z)
    festoon(b, p0[0], p0[1], top_z - 8.0, p1[0], p1[1], top_z - 8.0)
    bump("rinks", 1)


# ------------------------------------------------------------------ roof finding
_IGN = []


def roof_at(clear, x, y, ignore):
    """(top z, actor label) under x, y, looking past HLOD stand-ins and hidden actors.
    Roof discovery only: every placed height still comes from the validated roof z."""
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(clear.world, unreal.Vector(x, y, 60000.0),
                                                    unreal.Vector(x, y, -20000.0),
                                                    unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                                    True, ignore, unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None, ""
        t = h.to_tuple()
        if not t[0]:
            return None, ""
        actor = t[9] if len(t) > 9 and isinstance(t[9], unreal.Actor) else next(
            (v for v in t if isinstance(v, unreal.Actor)), None)
        if actor is None:
            return t[5].z, ""
        label = actor.get_actor_label()
        if "HLOD" in label or "HLOD" in actor.get_class().get_name():
            ignore.append(actor)
            continue
        comps = actor.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            ignore.append(actor)   # a hidden old building: look through it, never stand on it
            continue
        return t[5].z, label
    return None, ""


def support_ok(clear, cx, cy, yaw, z, host_label, w, d):
    """Dense trace grid over the deck footprint plus a 2 m ring: every sample must land on the
    same host roof actor at the one height, so parapet tops, plant and slab edges reject."""
    pts = []
    ap = 200.0
    hw, hd = w / 2.0, d / 2.0
    for i in range(9):
        t = i / 8.0
        pts.append((-hw - ap + (w + 2 * ap) * t, -hd - ap))
        pts.append((-hw - ap + (w + 2 * ap) * t, hd + ap))
        pts.append((-hw - ap, -hd - ap + (d + 2 * ap) * t))
        pts.append((hw + ap, -hd - ap + (d + 2 * ap) * t))
    lx = -hw + 100.0
    while lx <= hw - 99.0:
        ly = -hd + 100.0
        while ly <= hd - 99.0:
            pts.append((lx, ly))
            ly += 250.0
        lx += 250.0
    ignore = list(_IGN)
    for (gx, gy) in pts:
        wx, wy = rel(cx, cy, yaw, gx, gy)
        zn, who = roof_at(clear, wx, wy, ignore)
        if zn is None or abs(zn - z) > FLAT_TOL or who != host_label:
            return False
    return True


def scan_candidates(clear, prefix, rects, step, min_z, what):
    """Flat roof points [(z, x, y, host)] on prefix actors at least min_z up, inside rects
    [(x0, x1, y0, y1)], tallest first. A point counts when 6 of 8 neighbours 3.2 m away
    land on the same host at the same height."""
    cands = []
    base_ignore = list(_IGN)
    for (x0, x1, y0, y1) in rects:
        x = x0 + step
        while x < x1 - step * 0.5:
            y = y0 + step
            while y < y1 - step * 0.5:
                z, who = roof_at(clear, x, y, list(base_ignore))
                if z is not None and z >= min_z and who.startswith(prefix):
                    good = 0
                    for k in range(8):
                        a = math.radians(k * 45.0)
                        zn, w2 = roof_at(clear, x + 320.0 * math.cos(a), y + 320.0 * math.sin(a),
                                         list(base_ignore))
                        if zn is not None and abs(zn - z) <= FLAT_TOL and w2 == who:
                            good += 1
                    if good >= 6:
                        cands.append((z, x, y, who))
                y += step
            x += step
    cands.sort(key=lambda c: (-c[0], c[1], c[2]))
    log(f"{what} roof candidates: {len(cands)} flat {prefix} points at least {ROOF_MIN_UP:.0f} cm up")
    return cands


def pick_spots(clear, cands, yaw_fn, want, already):
    """Centre-out validation of candidates into rink spots. Returns [(z, x, y, host, yaw, w, d)]:
    one per host roof, at least MIN_SEP from every spot in already (and each other), largest deck first."""
    picks = []
    hosts = set()
    taken = list(already)
    for (z, x, y, who) in cands:
        if len(picks) >= want:
            break
        if who in hosts:
            continue
        if any(math.hypot(x - px, y - py) < MIN_SEP for (px, py) in taken):
            continue
        yaw = yaw_fn(x, y)
        for (w, d) in SIZES:
            if not support_ok(clear, x, y, yaw, z, who, w, d):
                continue
            bx0, bx1, by0, by1 = world_bbox(x, y, yaw, w, d)
            if not clear.is_clear(bx0, bx1, by0, by1, z + 1.0, z + CHECK_H,
                                  margin=MARGIN, what=f"rooftop rink at ({x:.0f},{y:.0f},{z:.0f})"):
                continue
            picks.append((z, x, y, who, yaw, w, d))
            hosts.add(who)
            taken.append((x, y))
            break
    return picks


# ------------------------------------------------------------------ run
def run():
    make_materials()   # before anything is destroyed: a failure stops the run with the old rink untouched
    for need in (CUBE, CYL, SPHERE):
        if unreal.load_asset(need) is None:
            raise RuntimeError(f"required engine mesh missing: {need}")
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    global _IGN
    _IGN = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]

    try:
        with open(BLOCKS_JSON, encoding="utf-8") as fh:
            data = json.load(fh)
        blocks = {b["name"]: b for b in data["blocks"]}
        lot_z = float(data.get("levels", {}).get("lot_top", -3720.0))
    except Exception as e:  # noqa: BLE001
        log(f"neon blocks not loaded ({e}): neon rinks skipped")
        blocks, lot_z = {}, -3720.0

    # The whole east pad sits inside city_clear's coarse bay-water rectangle, so the clearance needs
    # allow_water=True the way par_rooftop_dj_decks.py uses it; the Strip has no water and is unaffected.
    clear = CC.Clearance(own_prefix=P, allow_water=True, log=log)
    batch = Batch()
    built = []     # (area, cx, cy, z)
    taken = []     # (x, y) of picked spots, for the 80 m separation across areas

    # --- Neon District rink first (the thematic home): face the district centre (32000, 1000) ---
    def neon_yaw(x, y):
        return math.degrees(math.atan2(1000.0 - y, 32000.0 - x)) - 90.0

    neon_rects = []
    for name in ("SW", "SE", "NW"):            # never the NE globe block
        b = blocks.get(name)
        if b is not None:
            neon_rects.append((b["x0"], b["x1"], b["y0"], b["y1"]))
    try:
        neon_cands = scan_candidates(clear, "bxet_", neon_rects, 1000.0, lot_z + ROOF_MIN_UP, "neon") if neon_rects else []
    except Exception as e:  # noqa: BLE001
        log(f"neon roof scan failed ({e}): no neon rink")
        neon_cands = []
    neon_picks = pick_spots(clear, neon_cands, neon_yaw, 1, taken)
    taken += [(p[1], p[2]) for p in neon_picks]

    # --- Strip rink (Vegas look): face the boulevard (view +y on S4, -y on S5) ---
    def strip_yaw(x, y):
        return 0.0 if y < -48000.0 else 180.0

    strip_rects = [(-52330.0, -7330.0, OP.ROWS_OUT["S4"][0], OP.ROWS_OUT["S4"][1]),
                   (-52330.0, -7330.0, OP.ROWS_OUT["S5"][0], OP.ROWS_OUT["S5"][1])]
    try:
        strip_cands = scan_candidates(clear, "osoux_", strip_rects, 1500.0, CP.G + ROOF_MIN_UP, "strip")
    except Exception as e:  # noqa: BLE001
        log(f"strip roof scan failed ({e}): no strip rink")
        strip_cands = []
    strip_picks = pick_spots(clear, strip_cands, strip_yaw, 1, taken)
    taken += [(p[1], p[2]) for p in strip_picks]

    for area, picks in (("neon", neon_picks), ("strip", strip_picks)):
        for (rz, rx, ry, who, yaw, w, d) in picks:
            idx = len(built)
            if idx >= MAX_RINKS:
                break
            name, dj_name, snack_name = NAMES[idx % len(NAMES)]
            mk_a, mk_b = NEON_PAIRS[idx % len(NEON_PAIRS)]
            rng = random.Random(104600 + idx)
            local = Batch()
            try:
                build_rink(local, rx, ry, rz, yaw, w, d, name, dj_name, snack_name, mk_a, mk_b, rng)
            except Exception as e:  # noqa: BLE001
                log(f"rink FAILED on {area} roof at ({rx:.0f},{ry:.0f}): {e}\n{traceback.format_exc()[-1200:]}")
                continue
            bx0, bx1, by0, by1 = world_bbox(rx, ry, yaw, w, d)
            clear.claim(bx0, bx1, by0, by1, rz + 1.0, rz + CHECK_H)
            batch.merge(local)
            built.append((area, rx, ry, rz))
            log(f"built {name} on {who} ({area}) at ({rx:.0f},{ry:.0f}) roof {rz:.0f}, "
                f"deck {w:.0f}x{d:.0f}, yaw {yaw:.0f}")

    batch.flush()
    log(f"rinks built: {len(built)}/{MAX_RINKS} " +
        (", ".join(f"{NAMES[i % len(NAMES)][0]} ({a} {x:.0f},{y:.0f})" for i, (a, x, y, _z) in enumerate(built)) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log(f"spots not clear: {clear.skipped}")
    if not built:
        log("WARNING: no roof in the Neon District or on the Strip passed every check this run; nothing was built")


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
