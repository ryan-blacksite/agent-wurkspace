"""fix_ne_empty_blocks: hangout venues on the eight empty north-east blocks (SWARM row 1156).

SWARM.md job table, row 1156, word for word:
"Northeast / Wellness (high). Where: the north-east blocks, x -52000..-12000, y 55000..86000. Wrong: eight
blocks are lawn with one small object each, so the whole quarter reads empty. Do: on the clear part of each
block build one hangout venue fitting the Wellness Quarter: a thermal pool garden, a tea house, a yoga lawn
with a juice bar, a rooftop-style pergola lounge, each with seating for 20 or more, lights and planting.
Done: from (-30000, 56000, 8000) looking +y every block shows a venue and no block is more than half empty
lawn. Add-only, own prefix (RULES.md): never delete, move, hide or edit another job's actors or materials;
check each spot with `city_clear` and stand pieces on `clear.ground()`."
Label prefix fnebx_, folder City/Fix/Northeast/Blocks.

The eight blocks are the Wellness Quarter blocks of outskirts_plan (cols A-D x rows N6-N7, 90 m blocks):
A-N6, A-N7, B-N6, B-N7, C-N6, C-N7, D-N6, D-N7 (x -52330..-7330, y 61500..82500).

What it builds (add-only, engine shapes instanced, this job's own materials in
/Game/City/Fix/Northeast/Blocks, invented names only, no people): one venue per block on a stone terrace,
the kind cycling thermal / tea / yoga / pergola so each kind appears twice:
- thermal pool garden (x2): an open rectangular soaking pool (stone rim and butt-jointed coping, tiled
  basin floor, water tucked under the rim, entry steps and a steel ladder, steam wisps) plus a smaller
  plunge pool, 12 loungers, 2 curtained cabanas, 4 benches, parasols, a fire pit, hedges, planter beds,
  4 trees, lamps, bollards, string lights and a lit name sign. Seating 24.
- tea house (x2): a glass-fronted tea house (stone piers, lit room behind the glass, door, stepped awning,
  fascia name sign, cornice, parapet, skylight) with 8 low tea tables and cushions, 2 benches, stone
  lanterns, a small fountain, a pergola with cafe tables, stepping-stone path, trees, hedges, lamps and
  string lights. Seating 24.
- yoga lawn with juice bar (x2): a kerbed yoga lawn with 12 mats and rolled-mat stacks, a juice bar
  (finned stone counter, stools, back-bar shelves with bottles, cold-press machine, fruit crates, canopy
  with its name), benches round the lawn, bistro sets, loungers, a pergola, festoon poles over the lawn,
  trees, planting, lamps, bollards and a lit name sign. Seating 24.
- rooftop-style pergola lounge (x2): a raised stone deck (steps up, glass rail round the edge) carrying a
  big pergola with two 3-seat sofas facing each other, 2 armchairs and a fire bowl, topiary planters on
  the deck, and at ground level 4 bistro sets, 5 benches, a lounge bar counter with 4 stools, trees,
  planting, lamps and string lights from the pergola to the lamp posts. Seating 30.

Rules this script keeps (unreal/Jobs/RULES.md):
- Additions only. At the start it destroys only actors whose label starts with fnebx_, and nothing else.
  It never moves, hides, deletes or re-materials another actor and edits no shared material: every
  material it uses is its own, created (or reused if a re-run left it) under
  /Game/City/Fix/Northeast/Blocks.
- Every venue footprint (plus plinth rim, the south steps and the full build height) is checked with
  city_clear.Clearance before anything is placed there and claimed after, so a block's existing small
  object (and anything built by earlier jobs) is built around, never touched. Spots are searched per
  block on a 5 m lattice, preferred slightly south of block centre so the venue reads from the viewpoint
  at (-30000, 56000, 8000) looking +y; a spot with no ground, only water, ground varying more than
  OP.SLOPE_BUILD, or something in the way is skipped and logged. If no full-size spot passes, a 0.85
  footprint is tried (same furniture, positions drawn in) before the block is given up and logged.
- Everything stands on the terrace plinth (from under the lowest sampled ground to above the highest),
  or on the traced ground under the plinth; nothing floats, and no two surfaces share a height over the
  same ground (paver field, inlay strips, coping and lawn tops are all stepped).
- Venues stay inside their own block, KEEP_IN (6 m, the hangout layer's setback; hang_wellness uses 3 m)
  plus the plinth rim inside the block line, so streets, sidewalks and the neighbouring blocks stay clear.
  A 6 m setback (not the buildings' 15 m EDGE_KEEP) is what leaves a 56 m terrace enough sideways room to
  find the clear part of the block round its existing small object. Repeated parts are instanced (one
  InstancedStaticMeshComponent actor per part, mesh and material).

Run in the live editor (PC session only):
    py "Scripts/fix_ne_empty_blocks.py"
Log: fix_ne_empty_blocks.txt next to this script. Safe to re-run (destroys only fnebx_* first).
Model: Muse Spark (meta/muse-ember-1.1:free), SWARM row 1156.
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

P = "fnebx_"
FOLDER = "City/Fix/Northeast/Blocks"
ASSETS = "/Game/" + FOLDER
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

# The eight Wellness blocks, in plan order (west column last). Venue kinds cycle thermal/tea/yoga/pergola.
BLOCKS = ("A-N6", "A-N7", "B-N6", "B-N7", "C-N6", "C-N7", "D-N6", "D-N7")
KINDS = ("thermal", "tea", "yoga", "pergola", "thermal", "tea", "yoga", "pergola")
NAMES = (
    "Aurelia Thermal Garden", "The Stillwater Tea House", "Solace Yoga Lawn", "The High Pergola Lounge",
    "Marisol Thermal Pools", "Juniper Tea House", "The Dawn Yoga Lawn", "Skylark Pergola Lounge",
)

RIM = 150.0              # a plinth runs this far past its footprint on every side (cm)
Z_STEP = 20.0            # plinth top sits this far above the highest ground under it (cm)
PLINTH_BELOW = 100.0     # plinth starts this far under the lowest ground, so nothing floats (cm)
STEP_EXTRA = 250.0       # extra checked/claimed ground south of the footprint for the entry steps (cm)
FZ = 6.0                 # terrace floor top, relative to the site base (paver field top)
GRID_STEP = 500.0        # venue spot search lattice (5 m)
KEEP_IN = 600.0          # plinth edge stays this far inside the block line (6 m; see module docstring)

# Full-size terrace footprint (w x d) and clearance height above the base, per venue kind.
FOOTPRINT = {
    "thermal": (5600.0, 4400.0, 1050.0),
    "tea": (5600.0, 4400.0, 1450.0),
    "yoga": (6000.0, 4800.0, 1150.0),
    "pergola": (5600.0, 4400.0, 1250.0),
}
BASE_SIZE = {"thermal": (5600.0, 4400.0), "tea": (5600.0, 4400.0), "yoga": (6000.0, 4800.0),
             "pergola": (5600.0, 4400.0)}

# This job's own materials: flat colours made under /Game/City/Fix/Northeast/Blocks (reused on a re-run,
# never edited shared ones). (asset name, linear rgb, roughness, metallic, emissive multiplier or None)
MATS = {
    "stone_white": ("M_Fnebx_StonePale", (0.62, 0.60, 0.55), 0.80, 0.0, None),
    "stone_mid": ("M_Fnebx_StoneMid", (0.44, 0.43, 0.41), 0.85, 0.0, None),
    "stone_dark": ("M_Fnebx_StoneDark", (0.13, 0.13, 0.14), 0.70, 0.0, None),
    "white": ("M_Fnebx_White", (0.85, 0.85, 0.83), 0.60, 0.0, None),
    "pavers": ("M_Fnebx_Pavers", (0.55, 0.53, 0.48), 0.90, 0.0, None),
    "paver_dark": ("M_Fnebx_PaverDark", (0.27, 0.27, 0.26), 0.90, 0.0, None),
    "capstone": ("M_Fnebx_Capstone", (0.34, 0.34, 0.33), 0.85, 0.0, None),
    "black": ("M_Fnebx_BlackMetal", (0.030, 0.030, 0.035), 0.50, 0.80, None),
    "steel": ("M_Fnebx_Steel", (0.55, 0.56, 0.57), 0.35, 1.0, None),
    "brass": ("M_Fnebx_Brass", (0.50, 0.38, 0.16), 0.35, 1.0, None),
    "glass": ("M_Fnebx_Glass", (0.040, 0.070, 0.090), 0.08, 0.40, 0.60),
    "lit_warm": ("M_Fnebx_LitWarm", (1.00, 0.72, 0.42), 0.50, 0.0, 2.5),
    "glow_warm": ("M_Fnebx_GlowWarm", (1.00, 0.68, 0.36), 0.50, 0.0, 3.0),
    "lantern": ("M_Fnebx_LanternGlow", (1.00, 0.74, 0.46), 0.50, 0.0, 1.8),
    "lawn": ("M_Fnebx_Lawn", (0.075, 0.215, 0.045), 0.95, 0.0, None),
    "leaf": ("M_Fnebx_Leaf", (0.060, 0.200, 0.050), 0.90, 0.0, None),
    "leaf2": ("M_Fnebx_LeafLime", (0.120, 0.280, 0.070), 0.90, 0.0, None),
    "hedge": ("M_Fnebx_Hedge", (0.050, 0.160, 0.040), 0.95, 0.0, None),
    "bark": ("M_Fnebx_Bark", (0.160, 0.110, 0.070), 0.95, 0.0, None),
    "soil": ("M_Fnebx_Soil", (0.050, 0.035, 0.025), 1.00, 0.0, None),
    "planter": ("M_Fnebx_Planter", (0.48, 0.46, 0.42), 0.90, 0.0, None),
    "water": ("M_Fnebx_PoolWater", (0.020, 0.220, 0.300), 0.08, 0.0, 0.50),
    "tile": ("M_Fnebx_PoolTile", (0.100, 0.350, 0.400), 0.30, 0.0, None),
    "steam": ("M_Fnebx_Steam", (0.950, 0.970, 0.970), 0.90, 0.0, 0.20),
    "curtain": ("M_Fnebx_CreamFabric", (0.820, 0.780, 0.680), 0.95, 0.0, None),
    "cushion_sage": ("M_Fnebx_SageFabric", (0.350, 0.450, 0.350), 0.95, 0.0, None),
    "cushion_cream": ("M_Fnebx_CreamCushion", (0.850, 0.820, 0.740), 0.95, 0.0, None),
    "fabric_teal": ("M_Fnebx_TealFabric", (0.080, 0.320, 0.330), 0.90, 0.0, None),
    "flower_white": ("M_Fnebx_FlowerWhite", (0.900, 0.900, 0.850), 0.80, 0.0, 0.10),
    "flower_red": ("M_Fnebx_FlowerRed", (0.550, 0.080, 0.080), 0.80, 0.0, None),
    "flower_gold": ("M_Fnebx_FlowerGold", (0.650, 0.450, 0.080), 0.80, 0.0, 0.10),
    "fruit_orange": ("M_Fnebx_FruitOrange", (0.600, 0.250, 0.020), 0.60, 0.0, None),
    "fruit_green": ("M_Fnebx_FruitGreen", (0.250, 0.450, 0.080), 0.60, 0.0, None),
    "fruit_red": ("M_Fnebx_FruitRed", (0.550, 0.060, 0.080), 0.50, 0.0, None),
    "bottle_teal": ("M_Fnebx_BottleTeal", (0.050, 0.300, 0.300), 0.20, 0.0, 0.30),
}

LOG = []
COUNT = {}
SKIPPED = []
M = {}                   # material key -> loaded/created material
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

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

def make_mat(key, name, rgb, rough, metal, emit):
    """One of this job's own materials under ASSETS: loaded if a re-run left it, else created flat."""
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
        em = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 350)
        em.set_editor_property("constant", unreal.LinearColor(rgb[0] * emit, rgb[1] * emit, rgb[2] * emit, 1.0))
        mel.connect_material_property(em, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def build_materials():
    for key, (name, rgb, rough, metal, emit) in MATS.items():
        M[key] = make_mat(key, name, rgb, rough, metal, emit)
    log(f"materials: {len(M)} own materials ready under {ASSETS} (none shared edited)")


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


NO_SHADOW = ("glow", "lit", "water", "steam", "glass", "lantern")   # material keys that never cast shadows


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights."""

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

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred on x, y, z, its axis along local z before the turn."""
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def cone(self, label, mk, x, y, z, length, r, yaw=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, z, yaw, 0.0, 0.0, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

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
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (the facade's outward normal)."""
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
        log(f"  text alignment not set for {label}: {e}")
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light does not need)."""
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
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward, ly left, z up from oz. Parts take z0..z1 (bottom and top).

    k scales local positions (not piece sizes): a venue drawn into a 0.85 footprint keeps full-size
    furniture on a slightly tighter plan. Sub-frames inherit k, so a bench's own offsets scale too."""

    def __init__(self, b, ox, oy, oz, yaw=0.0, k=1.0):
        self.b, self.ox, self.oy, self.oz, self.yaw, self.k = b, ox, oy, oz, yaw, k

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx * self.k, ly * self.k)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0)

    def cone(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred at (lx, ly, zc); pitch 90 lays it along local x, roll 90 along local y."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        """A frame at a local spot, turned yaw degrees more."""
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw, self.k)


def rod_between(f, label, mk, p0, p1, r):
    """A cylinder between two points in f's local space (ladders, string wires, tree limbs)."""
    mx, my, mz = (p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0
    dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    if ln < 1.0:
        return
    yaw = math.degrees(math.atan2(dy, dx))
    pitch = math.degrees(math.atan2(math.hypot(dx, dy), dz))
    f.rod(label, mk, mx, my, mz, ln, r, yaw=yaw, pitch=pitch)


# ------------------------------------------------------------------ ground, spot search

def rect_bounds(cx, cy, w, d):
    return cx - w / 2.0, cx + w / 2.0, cy - d / 2.0, cy + d / 2.0


def sample_ground(clear, cx, cy, w, d, n=5):
    """(lowest, highest) ground over an n x n grid across a w x d rectangle, or None if any sample has
    no land (no hit, or at/below the bay water surface)."""
    zs = []
    for i in range(n):
        for j in range(n):
            x = cx + (i / (n - 1.0) - 0.5) * w
            y = cy + (j / (n - 1.0) - 0.5) * d
            z = clear.ground(x, y)
            if z is None or z <= CP.WATER_Z + 5.0:
                return None
            zs.append(z)
    return min(zs), max(zs)


def find_spot(clear, block, kind):
    """First clear spot for this venue kind inside block: full footprint first, then 0.85, on a 5 m
    lattice ordered by distance to a point slightly south of block centre (reads from the viewpoint).
    Returns the site dict or None (logged)."""
    x0, x1, y0, y1 = OP.block(block)
    bw, bd, bh = FOOTPRINT[kind]
    pref_y = y0 + (y1 - y0) * 0.40
    for scale in (1.0, 0.85):
        w, d, h = bw * scale, bd * scale, bh
        keep = KEEP_IN + RIM
        cx_lo, cx_hi = x0 + keep + w / 2.0, x1 - keep - w / 2.0
        cy_lo, cy_hi = y0 + keep + d / 2.0, y1 - keep - d / 2.0
        if cx_hi < cx_lo or cy_hi < cy_lo:
            continue
        cands = []
        cx = cx_lo
        while cx <= cx_hi + 1.0:
            cy = cy_lo
            while cy <= cy_hi + 1.0:
                cands.append((cx, cy))
                cy += GRID_STEP
            cx += GRID_STEP
        ccx, ccy = (x0 + x1) / 2.0, pref_y
        cands.sort(key=lambda c: (c[0] - ccx) ** 2 + (c[1] - ccy) ** 2)
        for cx, cy in cands:
            gs = sample_ground(clear, cx, cy, w + 2 * RIM, d + 2 * RIM)
            if gs is None:
                continue
            mn, mx = gs
            if mx - mn > OP.SLOPE_BUILD:
                continue
            base = mx + Z_STEP
            bx0, bx1, by0, by1 = rect_bounds(cx, cy, w + 2 * RIM, d + 2 * RIM + STEP_EXTRA)
            by0 -= STEP_EXTRA / 2.0
            why = clear.blocked_by(bx0, bx1, by0, by1, mn - PLINTH_BELOW, base + h)
            if why is None:
                log(f"{kind} {block}: spot at ({cx:.0f}, {cy:.0f}), terrace {w:.0f}x{d:.0f} cm "
                    f"(scale {scale}), ground {mn:.0f}..{mx:.0f}")
                return {"cx": cx, "cy": cy, "mn": mn, "mx": mx, "base": base, "w": w, "d": d, "h": h,
                        "scale": scale, "block": block, "kind": kind}
    log(f"skip {kind} {block}: no clear flat spot in the block at full or 0.85 size")
    return None


def claim_site(clear, s):
    x0, x1, y0, y1 = rect_bounds(s["cx"], s["cy"], s["w"] + 2 * RIM, s["d"] + 2 * RIM + STEP_EXTRA)
    y0 -= STEP_EXTRA / 2.0
    clear.claim(x0, x1, y0, y1, s["mn"] - PLINTH_BELOW, s["base"] + s["h"])


# ------------------------------------------------------------------ terrace and small parts
# All parts work in a terrace Frame t (oz = site base, yaw 0): local x east, local y north,
# floor top at FZ. Bench/chair/sofa facing conventions are noted per part.

def terrace(t, s):
    """Stone plinth from under the lowest ground to the base, cap course, paver field with a darker
    border inlay (inlay top above the field, so nothing shares a height), and two entry steps on the
    south plinth face (step masses run down past the lowest ground, so they never float)."""
    w, d = s["w"] + 2 * RIM, s["d"] + 2 * RIM
    zb = s["mn"] - PLINTH_BELOW - s["base"]
    t.box("terrace_plinth", "stone_mid", 0.0, 0.0, zb, -10.0, w, d)
    t.box("terrace_cap", "capstone", 0.0, 0.0, -10.0, 0.0, w + 8.0, d + 8.0)
    t.box("terrace_pavers", "pavers", 0.0, 0.0, 0.0, FZ, s["w"] - 40.0, s["d"] - 40.0)
    for sy in (-1.0, 1.0):
        t.box("terrace_inlay", "paver_dark", 0.0, sy * (s["d"] / 2.0 - 150.0), FZ, FZ + 1.5,
              s["w"] - 300.0, 60.0)
    face = -(d / 2.0)
    t.box("entry_step_low", "capstone", 0.0, face - 95.0, zb, -14.0, 1500.0, 90.0)
    t.box("entry_step_high", "capstone", 0.0, face - 40.0, zb, -4.0, 1500.0, 60.0)
    bump("terraces")


def tree(f, rng, lx, ly, z0, h, leaf="leaf"):
    """A leafy tree: tapering trunk with root flare, four limbs climbing into a layered crown of
    overlapping leaf masses (never one ball)."""
    r0 = 13.0 + h / 110.0
    f.cyl("tree_trunk", "bark", lx, ly, z0 - 20.0, z0 + h * 0.34, r0)
    f.cyl("tree_trunk", "bark", lx, ly, z0 + h * 0.32, z0 + h * 0.55, r0 * 0.68)
    for k in range(4):
        a = k * 90.0 + rng.uniform(-25.0, 25.0)
        ln = h * 0.30
        dx, dy = rel(0.0, 0.0, a, ln * 0.35, 0.0)
        f.rod("tree_limb", "bark", lx + dx, ly + dy, z0 + h * 0.52, ln, r0 * 0.38, yaw=a, pitch=55.0)
    crown = h * 0.33
    for _ in range(9):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(0.15, 0.62) * crown
        dx, dy = rel(0.0, 0.0, a, rr, 0.0)
        zc = z0 + h * rng.uniform(0.62, 0.9)
        sz = crown * rng.uniform(0.42, 0.62)
        f.ell("tree_crown", leaf, lx + dx, ly + dy, zc, sz, sz * rng.uniform(0.85, 1.1), sz * 0.72, yaw=a)
    f.ell("tree_crown", leaf, lx, ly, z0 + h * 0.93, crown * 0.55, crown * 0.55, crown * 0.42)
    bump("trees")


def hedge_run(f, lx0, lx1, ly, z0, h=70.0, depth=60.0):
    """A clipped hedge between two local x points: soil rim, leafy body, foliage masses on top and sides."""
    mid, ln = (lx0 + lx1) / 2.0, abs(lx1 - lx0) + 30.0
    f.box("hedge_soil", "soil", mid, ly, z0 - 2.0, z0 + 8.0, ln, depth + 20.0)
    f.box("hedge_body", "hedge", mid, ly, z0 + 6.0, z0 + h - 10.0, ln - 20.0, depth - 16.0)
    n = max(2, int(abs(lx1 - lx0) / 60.0) + 1)
    for i in range(n):
        u = min(lx0, lx1) + abs(lx1 - lx0) * i / max(1, n - 1)
        f.ell("hedge_top", "hedge", u, ly, z0 + h - 10.0, 30.0, depth * 0.30, 15.0)
        for sy in (-1.0, 1.0):
            f.ell("hedge_side", "hedge", u, ly + sy * (depth / 2.0 - 14.0), z0 + h * 0.55,
                  26.0, 14.0, h * 0.28)
    bump("hedges")


def planter_bed(f, rng, lx, ly, z0, length, width):
    """A hollow stone planter bed: four walls with a coping lip proud of them, visible soil inside,
    clipped shrubs and a flower edge. Local x is the length."""
    t_w = 16.0
    zw = z0 + 37.0
    f.box("bed_wall", "planter", lx, ly - (width / 2.0 - t_w / 2.0), z0 - 2.0, zw, length, t_w)
    f.box("bed_wall", "planter", lx, ly + (width / 2.0 - t_w / 2.0), z0 - 2.0, zw, length, t_w)
    f.box("bed_wall", "planter", lx - (length / 2.0 - t_w / 2.0), ly, z0 - 2.0, zw, t_w, width - 2.0 * t_w)
    f.box("bed_wall", "planter", lx + (length / 2.0 - t_w / 2.0), ly, z0 - 2.0, zw, t_w, width - 2.0 * t_w)
    sw = t_w + 5.0
    f.box("bed_lip", "capstone", lx, ly - (width - t_w + 5.0) / 2.0, zw, z0 + 45.0, length + 10.0, sw)
    f.box("bed_lip", "capstone", lx, ly + (width - t_w + 5.0) / 2.0, zw, z0 + 45.0, length + 10.0, sw)
    f.box("bed_lip", "capstone", lx - (length - t_w + 5.0) / 2.0, ly, zw, z0 + 45.0, sw, width - 2.0 * t_w)
    f.box("bed_lip", "capstone", lx + (length - t_w + 5.0) / 2.0, ly, zw, z0 + 45.0, sw, width - 2.0 * t_w)
    f.box("bed_soil", "soil", lx, ly, z0 + 30.0, z0 + 37.0, length - 2.0 * t_w - 2.0, width - 2.0 * t_w - 2.0)
    n = max(2, int(length / 70.0))
    flowers = ("flower_white", "flower_red", "flower_gold")
    for i in range(n):
        x = lx - length / 2.0 + 35.0 + (length - 70.0) * i / max(1, n - 1)
        f.ell("bed_shrub", "hedge", x, ly + rng.uniform(-8.0, 8.0), z0 + 69.0, 38.0, width * 0.36, 34.0)
        if i % 2 == 0:
            f.ell("bed_flower", flowers[i % 3], x + 18.0, ly - width * 0.32, z0 + 45.0, 14.0, 12.0, 8.0)
    bump("planter beds")


def topiary(f, lx, ly, z0, kind=0, size=1.0):
    """A stone planter (hollow, soil visible) with a clipped topiary: ball, cone or two-ball stack."""
    sz = 80.0 * size
    f.box("planter_base", "planter", lx, ly, z0 - 2.0, z0 + 10.0, sz + 16.0, sz + 16.0)
    t_w = 14.0
    zw = z0 + 64.0 * size
    f.box("planter_wall", "planter", lx, ly - (sz / 2.0 - t_w / 2.0), z0 + 10.0, zw, sz, t_w)
    f.box("planter_wall", "planter", lx, ly + (sz / 2.0 - t_w / 2.0), z0 + 10.0, zw, sz, t_w)
    f.box("planter_wall", "planter", lx - (sz / 2.0 - t_w / 2.0), ly, z0 + 10.0, zw, t_w, sz - 2.0 * t_w)
    f.box("planter_wall", "planter", lx + (sz / 2.0 - t_w / 2.0), ly, z0 + 10.0, zw, t_w, sz - 2.0 * t_w)
    f.box("planter_lip", "capstone", lx, ly, zw, z0 + 72.0 * size, sz + 10.0, sz + 10.0)
    f.box("planter_soil", "soil", lx, ly, z0 + 57.0 * size, z0 + 64.0 * size, sz - 2.0 * t_w - 2.0, sz - 2.0 * t_w - 2.0)
    top = z0 + 64.0 * size
    if kind == 0:
        f.ell("topiary", "hedge", lx, ly, top + 48.0 * size, 50.0 * size, 50.0 * size, 50.0 * size)
    elif kind == 1:
        f.cone("topiary", "hedge", lx, ly, top - 5.0, top + 150.0 * size, 42.0 * size)
    else:
        f.cyl("topiary_stem", "bark", lx, ly, top - 5.0, top + 70.0 * size, 3.0)
        f.ell("topiary", "hedge", lx, ly, top + 40.0 * size, 34.0 * size, 34.0 * size, 34.0 * size)
        f.ell("topiary", "hedge", lx, ly, top + 115.0 * size, 26.0 * size, 26.0 * size, 26.0 * size)
    bump("topiaries")


def bench(f, lx, ly, z0, yaw):
    """A park bench, 1.8 m: three seat slats, two back slats, black end frames. It faces local -x of its
    turn (so yaw 270 faces +y/north, yaw 90 faces -y/south, yaw 0 faces -x/west, yaw 180 faces +x/east).
    Seats 2."""
    bf = f.sub(lx, ly, yaw, z0)
    for k in range(3):
        bf.box("bench_slat", "stone_mid", -18.0 + k * 14.0, 0.0, 42.0, 46.0, 11.0, 180.0)
    for zz in (63.0, 79.0):
        bf.box("bench_back", "stone_mid", 28.0, 0.0, zz - 5.0, zz + 5.0, 3.0, 180.0)
    bf.box("bench_backrail", "black", 29.0, 0.0, 58.0, 84.0, 4.0, 168.0)
    for sy in (-80.0, 80.0):
        bf.box("bench_leg", "black", -14.0, sy, 0.0, 42.0, 8.0, 8.0)
        bf.box("bench_leg", "black", 34.0, sy, 0.0, 86.0, 8.0, 6.0)
        bf.box("bench_rail", "black", 0.0, sy, 38.0, 44.0, 68.0, 7.0)
    bump("benches")


def lamp_post(f, lx, ly, z0, h=420.0):
    """A garden lamp post: stepped base, pole, brass collar, framed warm lantern with a cone cap."""
    top = z0 + h - 46.0
    f.cyl("lamp_base", "black", lx, ly, z0 - 2.0, z0 + 40.0, 16.0)
    f.cyl("lamp_base", "black", lx, ly, z0 + 40.0, z0 + 60.0, 11.0)
    f.cyl("lamp_pole", "black", lx, ly, z0 + 58.0, top, 6.0)
    f.cyl("lamp_collar", "brass", lx, ly, top - 8.0, top, 8.0)
    lz0, lz1 = z0 + h - 44.0, z0 + h + 16.0
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("lamp_frame", "black", lx + sx * 12.0, ly + sy * 12.0, lz0, lz1, 4.0, 4.0)
    for zz in (lz0, lz1 - 4.0):
        f.box("lamp_frame", "black", lx, ly, zz, zz + 4.0, 32.0, 32.0)
    f.box("lamp_glass", "lantern", lx, ly, lz0 + 4.0, lz1 - 4.0, 24.0, 24.0)
    f.ell("lamp_bulb", "glow_warm", lx, ly, (lz0 + lz1) / 2.0, 5.0, 5.0, 9.0)
    f.box("lamp_roof", "black", lx, ly, lz1, lz1 + 5.0, 36.0, 36.0)
    f.cone("lamp_cap", "black", lx, ly, lz1 + 4.0, lz1 + 26.0, 24.0)
    f.ell("lamp_finial", "brass", lx, ly, lz1 + 30.0, 6.0, 6.0, 6.0)
    bump("lamps")


def bollard(f, lx, ly, z0):
    """A low path bollard with a warm glowing top band."""
    f.cyl("bollard_base", "black", lx, ly, z0 - 2.0, z0 + 4.0, 11.0)
    f.cyl("bollard_body", "black", lx, ly, z0 + 2.0, z0 + 76.0, 7.5)
    f.cyl("bollard_glow", "glow_warm", lx, ly, z0 + 74.0, z0 + 82.0, 6.8)
    f.cyl("bollard_cap", "black", lx, ly, z0 + 81.0, z0 + 86.0, 9.0)
    bump("bollards")


def pole(f, lx, ly, z0, h=340.0):
    """A slim festoon pole with a small glowing finial ball (string-light anchor)."""
    f.cyl("festoon_base", "black", lx, ly, z0 - 2.0, z0 + 26.0, 13.0)
    f.cyl("festoon_pole", "black", lx, ly, z0 + 24.0, z0 + h, 3.5)
    f.ell("festoon_tip", "glow_warm", lx, ly, z0 + h + 4.0, 5.0, 5.0, 5.0)
    bump("festoon poles")


def string_lights(f, p0, p1, sag=70.0, bulbs=8):
    """A sagging string of small warm bulbs between two points (frame local space)."""
    pts = []
    for i in range(bulbs + 1):
        tt = i / float(bulbs)
        pts.append((p0[0] + (p1[0] - p0[0]) * tt, p0[1] + (p1[1] - p0[1]) * tt,
                    p0[2] + (p1[2] - p0[2]) * tt - sag * 4.0 * tt * (1.0 - tt)))
    for i in range(bulbs):
        rod_between(f, "string_wire", "black", pts[i], pts[i + 1], 0.8)
        if i:
            f.ell("string_bulb", "lantern", pts[i][0], pts[i][1], pts[i][2] - 4.0, 3.2, 3.2, 4.5)
    bump("string spans")


def sign_totem(f, lx, ly, z0, name):
    """A slim dark sign totem on a stone foot: stone head cap, and the lit name on its south face."""
    f.box("sign_foot", "stone_mid", lx, ly, z0 - 2.0, z0 + 24.0, 120.0, 580.0)
    for sx in (-232.0, 232.0):
        f.box("sign_post", "black", lx + sx, ly, z0 + 24.0, z0 + 210.0, 10.0, 10.0)
    f.box("sign_panel", "black", lx, ly, z0 + 110.0, z0 + 200.0, 6.0, 500.0)
    f.box("sign_head", "capstone", lx, ly, z0 + 200.0, z0 + 212.0, 12.0, 524.0)
    f.text("sign_name", name.upper(), lx, ly - 8.0, z0 + 155.0, 30.0, (255, 205, 150), yaw=270.0)
    bump("signs")


def parasol(f, lx, ly, z0):
    """A cream parasol: pole, one cone canopy with ribs under it, finial."""
    f.cyl("parasol_pole", "black", lx, ly, z0 - 2.0, z0 + 252.0, 2.5)
    f.cone("parasol_canopy", "curtain", lx, ly, z0 + 222.0, z0 + 262.0, 145.0)
    for k in range(8):
        a = k * 45.0
        ex, ey = rel(lx, ly, a, 138.0, 0.0)
        rod_between(f, "parasol_rib", "black", (lx, ly, z0 + 258.0), (ex, ey, z0 + 226.0), 1.2)
    f.cyl("parasol_finial", "black", lx, ly, z0 + 260.0, z0 + 274.0, 4.0)
    bump("parasols")


def bistro_set(f, rng, lx, ly, z0, chairs=2, umbrella=True):
    """A round cafe table with chairs facing it; a parasol over it when asked. Seats `chairs`."""
    f.cyl("cafe_top", "white", lx, ly, z0 + 72.0, z0 + 75.0, 36.0)
    f.cyl("cafe_rim", "black", lx, ly, z0 + 69.0, z0 + 72.0, 37.0)
    f.cyl("cafe_stem", "black", lx, ly, z0, z0 + 69.0, 3.0)
    f.cyl("cafe_foot", "black", lx, ly, z0 - 1.0, z0 + 2.0, 24.0)
    for k in range(chairs):
        a = k * 360.0 / chairs + rng.uniform(-10.0, 10.0)
        cf = f.sub(*rel(lx, ly, a, 62.0, 0.0), yaw=a + 180.0, z=z0)
        for dx, dy in ((-18.0, -18.0), (-18.0, 18.0), (18.0, -18.0), (18.0, 18.0)):
            cf.box("chair_leg", "black", dx, dy, 0.0, 40.0, 3.0, 3.0)
        cf.box("chair_frame", "black", 0.0, 0.0, 40.0, 46.0, 44.0, 44.0)
        cf.box("chair_pad", "cushion_sage", 0.0, 0.0, 46.0, 52.0, 42.0, 42.0)
        cf.box("chair_back", "black", -21.0, 0.0, 48.0, 90.0, 3.0, 40.0)
        cf.box("chair_backpad", "cushion_sage", -18.5, 0.0, 54.0, 86.0, 3.0, 36.0)
    if umbrella:
        parasol(f, lx, ly, z0)
    bump("cafe tables")
    return chairs


def stool(f, lx, ly, z0):
    """A bar stool: round seat, stem, foot disc. Seats 1."""
    f.cyl("stool_seat", "stone_white", lx, ly, z0 + 72.0, z0 + 82.0, 23.0)
    f.cyl("stool_pad", "cushion_sage", lx, ly, z0 + 82.0, z0 + 88.0, 21.0)
    f.cyl("stool_stem", "black", lx, ly, z0 + 8.0, z0 + 72.0, 3.0)
    f.cyl("stool_foot", "black", lx, ly, z0, z0 + 6.0, 19.0)
    bump("stools")
    return 1


def lounger(f, lx, ly, z0, yaw):
    """A poolside lounger facing local +x: rails on legs, frame and cushion deck, raised backrest with
    pillow at the -x end, towel, wheels. Seats 1."""
    lf = f.sub(lx, ly, yaw, z0)
    for dx in (-85.0, 85.0):
        for dy in (-26.0, 26.0):
            lf.box("lounger_leg", "black", dx, dy, 0.0, 20.0, 6.0, 6.0)
    for dy in (-30.0, 30.0):
        lf.box("lounger_rail", "black", 0.0, dy, 16.0, 22.0, 186.0, 5.0)
    lf.box("lounger_frame", "steel", 0.0, 0.0, 20.0, 27.0, 195.0, 66.0)
    lf.box("lounger_cushion", "cushion_cream", 8.0, 0.0, 27.0, 36.0, 180.0, 58.0)
    lf.boxc("lounger_back", "cushion_cream", -108.0, 0.0, 66.0, 125.0, 58.0, 9.0, yaw=180.0, pitch=36.0)
    lf.box("lounger_pillow", "white", -78.0, 0.0, 36.0, 44.0, 26.0, 46.0)
    lf.box("lounger_towel", "curtain", 60.0, 0.0, 36.0, 42.0, 44.0, 40.0)
    for dy in (-28.0, 28.0):
        lf.rod("lounger_wheel", "black", -92.0, dy, 8.0, 7.0, 8.0, yaw=90.0, pitch=90.0)
    bump("loungers")
    return 1


def cabana(f, lx, ly, z0, yaw):
    """A curtained poolside cabana: four posts on stone pads, a flat stone roof with a dark fascia on all
    four sides (butt-jointed corners), back and half-open side curtains inside the posts, and a daybed
    with pillows and a throw. Faces local -x. Seats 2."""
    cf = f.sub(lx, ly, yaw, z0)
    for dx in (-135.0, 135.0):
        for dy in (-115.0, 115.0):
            cf.box("cabana_pad", "capstone", dx, dy, 0.0, 6.0, 26.0, 26.0)
            cf.cyl("cabana_post", "steel", dx, dy, 4.0, 242.0, 6.0)
    cf.box("cabana_roof", "stone_white", 0.0, 0.0, 242.0, 258.0, 340.0, 300.0)
    for (fx, fy, sx, sy) in ((0.0, -149.0, 332.0, 6.0), (0.0, 149.0, 332.0, 6.0),
                             (-169.0, 0.0, 6.0, 304.0), (169.0, 0.0, 6.0, 304.0)):
        cf.box("cabana_fascia", "black", fx, fy, 232.0, 260.0, sx, sy)
    cf.box("cabana_curtain", "curtain", 120.0, 0.0, 118.0, 242.0, 4.0, 220.0)
    cf.box("cabana_curtain", "curtain", -20.0, -104.0, 150.0, 242.0, 150.0, 4.0)
    cf.box("cabana_curtain", "curtain", -20.0, 104.0, 150.0, 242.0, 150.0, 4.0)
    cf.box("cabana_bed_base", "black", 10.0, 0.0, 6.0, 24.0, 190.0, 130.0)
    cf.box("cabana_bed", "white", 10.0, 0.0, 24.0, 32.0, 210.0, 150.0)
    cf.box("cabana_bed_pad", "cushion_sage", 10.0, 0.0, 32.0, 44.0, 200.0, 140.0)
    cf.box("cabana_pillow", "white", -78.0, -35.0, 44.0, 56.0, 30.0, 50.0)
    cf.box("cabana_pillow", "white", -78.0, 35.0, 44.0, 56.0, 30.0, 50.0)
    cf.box("cabana_throw", "cushion_cream", 40.0, 0.0, 44.0, 46.0, 90.0, 138.0)
    bump("cabanas")
    return 2


def pergola(f, rng, lx, ly, z0, w, d, h=300.0):
    """A pergola: posts on foot plates, paired beams, cross slats, hanging lanterns, climbing vines."""
    pf = f.sub(lx, ly, 0.0, z0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            pf.box("perg_postfoot", "black", sx * (w / 2.0 - 8.0), sy * (d / 2.0 - 8.0), 0.0, 5.0, 22.0, 22.0)
            pf.box("perg_post", "white", sx * (w / 2.0 - 8.0), sy * (d / 2.0 - 8.0), 5.0, h, 12.0, 12.0)
    for sy in (-1.0, 1.0):
        pf.box("perg_beam", "white", 0.0, sy * (d / 2.0 - 8.0), h - 14.0, h, w, 10.0)
    n = max(3, int(w / 55.0))
    for i in range(n):
        x = -w / 2.0 + 25.0 + (w - 50.0) * i / max(1, n - 1)
        pf.box("perg_slat", "white", x, 0.0, h, h + 8.0, 6.0, d)
    for i in range(3):
        x = -w / 4.0 + i * w / 4.0
        pf.cyl("perg_cord", "black", x, 0.0, h - 40.0, h + 8.0, 1.2)
        pf.box("perg_lantern", "lantern", x, 0.0, h - 78.0, h - 40.0, 22.0, 22.0)
    for _ in range(7):
        x = rng.uniform(-w / 2.0, w / 2.0)
        for _k in range(4):
            pf.ell("perg_vine", "hedge", x + rng.uniform(-6.0, 6.0), rng.uniform(-d / 2.0, d / 2.0),
                   h + rng.uniform(0.0, 20.0), 16.0, 20.0, 10.0)
    bump("pergolas")


def fire_pit(f, lx, ly, z0):
    """A stone fire bowl with a warm glow filler."""
    f.cyl("fire_base", "stone_mid", lx, ly, z0 - 2.0, z0 + 16.0, 62.0)
    f.cyl("fire_bowl", "black", lx, ly, z0 + 16.0, z0 + 44.0, 48.0)
    f.cyl("fire_rim", "stone_dark", lx, ly, z0 + 40.0, z0 + 48.0, 52.0)
    f.ell("fire_glow", "glow_warm", lx, ly, z0 + 46.0, 30.0, 30.0, 9.0)
    bump("fire pits")


def lawn_panel(f, lx, ly, z0, length, width):
    """A lawn panel edged with a low stone kerb: kerb walls, soil, grass top just under the kerb lip."""
    f.box("lawn_kerb_n", "capstone", lx, ly + width / 2.0 - 8.0, z0 - 2.0, z0 + 16.0, length, 16.0)
    f.box("lawn_kerb_s", "capstone", lx, ly - width / 2.0 + 8.0, z0 - 2.0, z0 + 16.0, length, 16.0)
    f.box("lawn_kerb_e", "capstone", lx + length / 2.0 - 8.0, ly, z0 - 2.0, z0 + 16.0, 16.0, width)
    f.box("lawn_kerb_w", "capstone", lx - length / 2.0 + 8.0, ly, z0 - 2.0, z0 + 16.0, 16.0, width)
    f.box("lawn_soil", "soil", lx, ly, z0 - 2.0, z0 + 9.0, length - 20.0, width - 20.0)
    f.box("lawn_grass", "lawn", lx, ly, z0 + 9.0, z0 + 13.0, length - 20.0, width - 20.0)
    bump("lawns")
    return z0 + 13.0


def sofa(f, lx, ly, z0, yaw):
    """A 3-seat lounge sofa facing local +x: base, three seat and back cushions, arms at both ends."""
    sf = f.sub(lx, ly, yaw, z0)
    sf.box("sofa_base", "black", 0.0, 0.0, 18.0, 34.0, 92.0, 212.0)
    sf.box("sofa_seatdeck", "white", 4.0, 0.0, 34.0, 40.0, 80.0, 200.0)
    for i in range(3):
        yy = -66.0 + i * 66.0
        sf.box("sofa_cushion", "cushion_sage", 16.0, yy, 40.0, 54.0, 62.0, 60.0)
        sf.boxc("sofa_backcushion", "cushion_sage", -32.0, yy, 72.0, 16.0, 60.0, 52.0, pitch=14.0)
    for sy in (-102.0, 102.0):
        sf.box("sofa_arm", "white", 0.0, sy, 34.0, 72.0, 92.0, 16.0)
    for dx in (-38.0, 38.0):
        for sy in (-96.0, 96.0):
            sf.box("sofa_leg", "black", dx, sy, 0.0, 18.0, 8.0, 8.0)
    bump("sofas")
    return 3


def armchair(f, lx, ly, z0, yaw):
    """A single lounge armchair facing local +x. Seats 1."""
    sf = f.sub(lx, ly, yaw, z0)
    sf.box("chair_base", "black", 0.0, 0.0, 18.0, 34.0, 88.0, 82.0)
    sf.box("chair_seat", "cushion_cream", 12.0, 0.0, 34.0, 50.0, 60.0, 62.0)
    sf.boxc("chair_back", "cushion_cream", -32.0, 0.0, 72.0, 16.0, 62.0, 54.0, pitch=14.0)
    for sy in (-36.0, 36.0):
        sf.box("chair_arm", "white", 0.0, sy, 34.0, 68.0, 88.0, 14.0)
    for dx in (-36.0, 36.0):
        for sy in (-32.0, 32.0):
            sf.box("chair_leg", "black", dx, sy, 0.0, 18.0, 8.0, 8.0)
    bump("armchairs")
    return 1


def tea_table(f, lx, ly, z0, cushion_mk):
    """A low round tea table with a teapot and two cups, and a floor cushion on each side (east/west).
    Seats 2."""
    f.cyl("tea_top", "white", lx, ly, z0 + 38.0, z0 + 42.0, 48.0)
    f.cyl("tea_rim", "stone_dark", lx, ly, z0 + 34.0, z0 + 38.0, 49.0)
    f.cyl("tea_stem", "black", lx, ly, z0, z0 + 34.0, 5.0)
    f.cyl("tea_foot", "black", lx, ly, z0 - 1.0, z0 + 2.0, 28.0)
    f.ell("teapot", "steel", lx, ly, z0 + 54.0, 16.0, 16.0, 12.0)
    f.ell("teapot_lid", "steel", lx, ly, z0 + 66.0, 6.0, 6.0, 5.0)
    for dx in (-30.0, 30.0):
        f.cyl("tea_cup", "white", lx + dx, ly, z0 + 42.0, z0 + 49.0, 6.0)
    for sx in (-1.0, 1.0):
        f.box("tea_cushion", cushion_mk, lx + sx * 92.0, ly, z0, z0 + 14.0, 58.0, 58.0)
    bump("tea tables")
    return 2


def stone_lantern(f, lx, ly, z0):
    """A short stone garden lantern: foot, pillar, glowing chamber in a stone frame, cap and jewel."""
    f.box("slan_foot", "stone_mid", lx, ly, z0, z0 + 14.0, 44.0, 44.0)
    f.cyl("slan_pillar", "stone_mid", lx, ly, z0 + 14.0, z0 + 78.0, 11.0)
    f.box("slan_chamber", "lantern", lx, ly, z0 + 84.0, z0 + 118.0, 30.0, 30.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("slan_frame", "stone_dark", lx + sx * 15.0, ly + sy * 15.0, z0 + 82.0, z0 + 122.0, 5.0, 5.0)
    f.box("slan_slab", "stone_mid", lx, ly, z0 + 120.0, z0 + 130.0, 52.0, 52.0)
    f.cone("slan_cap", "stone_dark", lx, ly, z0 + 130.0, z0 + 152.0, 30.0)
    f.ell("slan_jewel", "stone_white", lx, ly, z0 + 158.0, 7.0, 7.0, 7.0)
    bump("stone lanterns")


def fountain(f, lx, ly, z0, half=300.0):
    """A small square fountain as a rim ring so the water shows: basin, centre column and bowl, lit jet."""
    for sx, sy, horiz in ((0.0, 1.0, True), (0.0, -1.0, True), (1.0, 0.0, False), (-1.0, 0.0, False)):
        w = half * 2.0 if horiz else 40.0
        d = 40.0 if horiz else half * 2.0
        f.box("fountain_rim", "stone_white", lx + sx * (half - 20.0), ly + sy * (half - 20.0), z0, z0 + 70.0, w, d)
    f.box("fountain_basin", "tile", lx, ly, z0 - 6.0, z0 + 20.0, half * 2.0 - 60.0, half * 2.0 - 60.0)
    f.box("fountain_water", "water", lx, ly, z0 + 20.0, z0 + 48.0, half * 2.0 - 80.0, half * 2.0 - 80.0)
    f.cyl("fountain_column", "stone_white", lx, ly, z0 + 20.0, z0 + 190.0, 36.0)
    f.cyl("fountain_bowl", "stone_white", lx, ly, z0 + 190.0, z0 + 228.0, 130.0)
    f.cyl("fountain_jet", "steam", lx, ly, z0 + 228.0, z0 + 360.0, 5.0)
    f.light("fountain_light", lx, ly, z0 + 300.0, 600.0, 1000.0)
    bump("fountains")


def pool_basin(f, cx, cy, ow, od, z0):
    """An open rectangular pool: stone rim walls, butt-jointed coping proud on top, tiled basin floor,
    water tucked under the rim inner faces (water top 15 cm below the rim top, never a slab over a solid)."""
    hw, hd = ow / 2.0, od / 2.0
    for sy in (-1.0, 1.0):
        f.box("pool_rim", "stone_white", cx, cy + sy * (hd - 20.0), z0, z0 + 75.0, ow, 40.0)
    for sx in (-1.0, 1.0):
        f.box("pool_rim", "stone_white", cx + sx * (hw - 20.0), cy, z0, z0 + 75.0, 40.0, od - 80.0)
    for sy in (-1.0, 1.0):   # coping: N/S strips full width, E/W strips between them (no shared plan area)
        f.box("pool_coping", "stone_mid", cx, cy + sy * (hd - 35.0), z0 + 75.0, z0 + 83.0, ow + 80.0, 70.0)
    for sx in (-1.0, 1.0):
        f.box("pool_coping", "stone_mid", cx + sx * (hw - 35.0), cy, z0 + 75.0, z0 + 83.0, 70.0, od - 140.0)
    f.box("pool_floor", "tile", cx, cy, z0, z0 + 18.0, ow - 80.0, od - 80.0)
    f.box("pool_water", "water", cx, cy, z0 + 18.0, z0 + 60.0, ow - 60.0, od - 60.0)
    bump("pools")


def crate_fruit(f, lx, ly, z0, mat):
    """An open fruit crate: slatted base and low walls, fruit heaped just inside the rim."""
    f.box("crate_base", "stone_mid", lx, ly, z0, z0 + 6.0, 120.0, 84.0)
    for sy in (-1.0, 1.0):
        f.box("crate_wall", "stone_mid", lx, ly + sy * 38.0, z0 + 6.0, z0 + 34.0, 120.0, 8.0)
    for sx in (-1.0, 1.0):
        f.box("crate_wall", "stone_mid", lx + sx * 56.0, ly, z0 + 6.0, z0 + 34.0, 8.0, 68.0)
    for i, (dx, dy) in enumerate(((-36.0, -18.0), (0.0, -20.0), (36.0, -16.0), (-18.0, 14.0), (20.0, 16.0))):
        f.ell("crate_fruit", mat, lx + dx, ly + dy, z0 + 36.0, 15.0, 15.0, 13.0)
    bump("fruit crates")


# ------------------------------------------------------------------ the four venues

def build_thermal(t, rng, name):
    """Thermal pool garden: main soaking pool + plunge pool, loungers, cabanas, benches to 24 seats."""
    seats = 0
    pool_basin(t, -750.0, 350.0, 2700.0, 1450.0, FZ)
    pool_basin(t, 1750.0, -950.0, 1000.0, 800.0, FZ)
    # entry steps west of the main pool, descending away from its rim
    t.box("pool_step", "capstone", -2180.0, 350.0, FZ, FZ + 50.0, 120.0, 600.0)
    t.box("pool_step", "capstone", -2300.0, 350.0, FZ, FZ + 25.0, 120.0, 600.0)
    # steel ladder mounted on the south rim of the main pool (rails rise through the coping line)
    for lx in (-350.0, -150.0):
        t.cyl("pool_ladder_rail", "steel", lx, -360.0, FZ - 10.0, FZ + 108.0, 3.0)
    for zz in (40.0, 72.0, 104.0):
        t.rod("pool_ladder_rung", "steel", -250.0, -360.0, FZ + zz, 210.0, 2.5, yaw=0.0, pitch=90.0)
    for _ in range(6):   # steam wisps over the hot water
        t.ell("steam_wisp", "steam", rng.uniform(-1900.0, 400.0), rng.uniform(-200.0, 900.0),
              FZ + rng.uniform(150.0, 230.0), 125.0, 62.0, 26.0, yaw=rng.uniform(0.0, 180.0))
    for i in range(8):   # south lounger row, facing the pool (north)
        seats += lounger(t, -2350.0 + i * 480.0, -1250.0, FZ, 90.0)
    for i in range(4):   # east lounger row, facing the pool (west)
        seats += lounger(t, 2250.0, -100.0 + i * 480.0, FZ, 180.0)
    seats += cabana(t, -1950.0, 1550.0, FZ, 90.0)    # NW and NE cabanas, facing south to the pool
    seats += cabana(t, 1950.0, 1550.0, FZ, 90.0)
    for lx in (-1800.0, -600.0, 600.0, 1800.0):       # south benches facing the pool
        bench(t, lx, -1750.0, FZ, 270.0)
        seats += 2
    parasol(t, -1800.0, -1450.0, FZ)
    parasol(t, -420.0, -1450.0, FZ)
    fire_pit(t, 2350.0, -1750.0, FZ)
    for i in range(5):   # stepping stones from the south steps toward the pool ladder
        t.cyl("stepping_stone", "capstone", -250.0, -1850.0 + i * 300.0, FZ, FZ + 8.0, 55.0)
    hedge_run(t, -2600.0, 2600.0, 1980.0, FZ)
    planter_bed(t.sub(-2550.0, 300.0, 90.0), rng, 0.0, 0.0, FZ, 1600.0, 120.0)
    planter_bed(t.sub(2550.0, 300.0, 90.0), rng, 0.0, 0.0, FZ, 1600.0, 120.0)
    for i, (lx, ly) in enumerate(((-2450.0, 1850.0), (2450.0, 1850.0), (-2450.0, -1850.0), (2450.0, -1850.0))):
        tree(t, rng, lx, ly, FZ, 700.0 + (i % 3) * 80.0, leaf="leaf" if i % 2 == 0 else "leaf2")
    for lx, ly in ((0.0, 1980.0), (-2550.0, -600.0), (2550.0, -600.0), (0.0, -1980.0)):
        lamp_post(t, lx, ly, FZ)
    for i in range(7):
        bollard(t, -2400.0 + i * 800.0, -2050.0, FZ)
    pole(t, -2600.0, -1600.0, FZ)
    pole(t, 2600.0, -1600.0, FZ)
    string_lights(t, (-2600.0, -1600.0, FZ + 340.0), (2600.0, -1600.0, FZ + 340.0), sag=90.0, bulbs=11)
    sign_totem(t, -1200.0, -1980.0, FZ, name)
    t.light("thermal_light", -750.0, 350.0, FZ + 420.0, 1400.0, 3200.0)
    return seats


def build_tea(t, rng, name):
    """Tea house: pavilion on the north side, tea tables and cushions on the terrace, pergola cafe corner,
    fountain and stone lanterns in the garden. Seating: 8 tea tables (16) + 2 benches (4) + 2 cafe tables (4)."""
    seats = 0
    # --- the tea house (front faces south/-y) ---
    gh = 500.0
    t.box("tea_back", "stone_white", 0.0, 1760.0, FZ, FZ + gh, 2600.0, 30.0)
    t.box("tea_room", "lit_warm", 0.0, 1605.0, FZ + 20.0, FZ + 470.0, 2540.0, 6.0)
    t.box("tea_floor", "stone_mid", 0.0, 1250.0, FZ - 2.0, FZ + 3.0, 2600.0, 1050.0)
    t.box("tea_ceiling", "white", 0.0, 1250.0, FZ + 470.0, FZ + 476.0, 2560.0, 1010.0)
    for sx in (-1.0, 1.0):
        t.box("tea_side", "stone_white", sx * 1285.0, 1250.0, FZ, FZ + gh, 30.0, 1050.0)
    for i in range(6):   # front piers
        t.box("tea_pier", "stone_white", -1300.0 + i * 520.0, 750.0, FZ, FZ + gh, 55.0, 70.0)
    for i in range(5):   # glass between piers, stone sill below, slim head frame above
        cx = -1040.0 + i * 520.0
        t.box("tea_glass", "glass", cx, 758.0, FZ + 60.0, FZ + 460.0, 465.0, 4.0)
        t.box("tea_sill", "stone_white", cx, 752.0, FZ, FZ + 60.0, 465.0, 16.0)
        t.box("tea_headframe", "black", cx, 756.0, FZ + 460.0, FZ + 474.0, 465.0, 8.0)
    t.box("tea_door", "black", 0.0, 742.0, FZ + 5.0, FZ + 300.0, 150.0, 6.0)
    t.box("tea_door_grip", "brass", 55.0, 736.0, FZ + 148.0, FZ + 154.0, 40.0, 4.0)
    t.box("tea_fascia", "stone_white", 0.0, 738.0, FZ + gh, FZ + gh + 75.0, 2600.0, 20.0)
    t.text("tea_sign", name.upper(), 0.0, 724.0, FZ + gh + 37.0, 34.0, (255, 220, 170), yaw=270.0)
    t.box("tea_cornice", "capstone", 0.0, 1250.0, FZ + gh + 75.0, FZ + gh + 103.0, 2680.0, 1130.0)
    t.box("tea_roof", "stone_dark", 0.0, 1250.0, FZ + gh + 103.0, FZ + gh + 115.0, 2560.0, 1010.0)
    for sy in (-1.0, 1.0):   # roof parapet N/S, then E/W between them (butt-jointed corners)
        t.box("tea_parapet", "stone_white", 0.0, 1250.0 + sy * 503.0, FZ + gh + 115.0, FZ + gh + 175.0, 2560.0, 14.0)
    for sx in (-1.0, 1.0):
        t.box("tea_parapet", "stone_white", sx * 1273.0, 1250.0, FZ + gh + 115.0, FZ + gh + 175.0, 14.0, 992.0)
    t.box("tea_skylight", "glass", 0.0, 1250.0, FZ + gh + 115.0, FZ + gh + 145.0, 1200.0, 500.0)
    for k in range(3):   # stepped awning strips descending south from the front, on two posts
        top = FZ + 430.0 - k * 35.0
        t.box("tea_awning", "curtain", 0.0, 690.0 - k * 110.0, top - 8.0, top, 2400.0, 120.0)
    for sx in (-1150.0, 1150.0):
        t.cyl("tea_awning_post", "steel", sx, 560.0, FZ, FZ + 390.0, 5.0)
    t.light("tea_house_light", 0.0, 1250.0, FZ + gh - 60.0, 1500.0, 2400.0)
    bump("tea houses")
    # --- terrace seating ---
    cush = ("cushion_sage", "cushion_cream")
    k = 0
    for ly in (150.0, -850.0):
        for lx in (-2000.0, -700.0, 700.0, 2000.0):
            seats += tea_table(t, lx, ly, FZ, cush[k % 2])
            k += 1
    for lx in (-1500.0, 1500.0):   # benches flanking the door path, facing south over the tables
        bench(t, lx, 450.0, FZ, 90.0)
        seats += 2
    pergola(t, rng, -2050.0, -1350.0, FZ, 1500.0, 850.0)
    seats += bistro_set(t, rng, -2400.0, -1350.0, FZ, chairs=2, umbrella=False)
    seats += bistro_set(t, rng, -1700.0, -1350.0, FZ, chairs=2, umbrella=False)
    fountain(t, 2050.0, -1350.0, FZ)
    for i in range(7):   # stepping-stone path from the south steps to the door
        t.cyl("stepping_stone", "capstone", 0.0, -1850.0 + i * 400.0, FZ, FZ + 8.0, 60.0)
    stone_lantern(t, 2350.0, 200.0, FZ)
    stone_lantern(t, 2350.0, -900.0, FZ)
    topiary(t, -1550.0, 650.0, FZ, kind=0)
    topiary(t, 1550.0, 650.0, FZ, kind=1)
    hedge_run(t, -2600.0, -400.0, -2050.0, FZ)
    hedge_run(t, 400.0, 2600.0, -2050.0, FZ)
    planter_bed(t.sub(2500.0, 1250.0, 90.0), rng, 0.0, 0.0, FZ, 1200.0, 120.0)
    planter_bed(t.sub(-2500.0, 1250.0, 90.0), rng, 0.0, 0.0, FZ, 1200.0, 120.0)
    for i, (lx, ly) in enumerate(((-2450.0, 1850.0), (2450.0, 1850.0), (-2450.0, -1850.0), (2450.0, -1850.0))):
        tree(t, rng, lx, ly, FZ, 680.0 + (i % 3) * 80.0, leaf="leaf" if i % 2 == 0 else "leaf2")
    for lx, ly in ((-2550.0, 500.0), (2550.0, 500.0), (-2550.0, -1600.0), (2550.0, -1600.0)):
        lamp_post(t, lx, ly, FZ)
    for sx, sy in ((-2400.0, 800.0), (2400.0, 800.0), (-2400.0, -1800.0), (2400.0, -1800.0)):
        pole(t, sx, sy, FZ)
    string_lights(t, (-2400.0, 800.0, FZ + 340.0), (2400.0, 800.0, FZ + 340.0), sag=80.0, bulbs=10)
    string_lights(t, (-2400.0, -1800.0, FZ + 340.0), (2400.0, -1800.0, FZ + 340.0), sag=80.0, bulbs=10)
    string_lights(t, (-2400.0, -1800.0, FZ + 340.0), (-2400.0, 800.0, FZ + 340.0), sag=80.0, bulbs=10)
    string_lights(t, (2400.0, -1800.0, FZ + 340.0), (2400.0, 800.0, FZ + 340.0), sag=80.0, bulbs=10)
    for i in range(7):
        bollard(t, -2400.0 + i * 800.0, -2050.0, FZ)
    sign_totem(t, -1500.0, -1850.0, FZ, name)
    t.light("tea_garden_light", 0.0, -400.0, FZ + 420.0, 1200.0, 3000.0)
    return seats


def build_yoga(t, rng, name):
    """Yoga lawn with a juice bar: kerbed lawn with 12 mats, juice counter with stools and back bar,
    benches round the lawn, bistro sets and loungers. Seating: 6 stools + 4 bistro + 4 loungers + 5 benches (10)."""
    seats = 0
    lawn_top = lawn_panel(t, -1250.0, -500.0, FZ, 3000.0, 2100.0)
    mat_mks = ("cushion_sage", "fabric_teal", "cushion_cream")
    mi = 0
    for ly in (-1250.0, -500.0, 250.0):
        for lx in (-2400.0, -1600.0, -800.0, 0.0):
            t.box("yoga_mat", mat_mks[mi % 3], lx, ly, lawn_top, lawn_top + 5.0, 180.0, 60.0)
            mi += 1
    for i, mk in enumerate(("cushion_sage", "fabric_teal", "cushion_cream")):   # rolled mats, stacked
        t.cyl("rolled_mat", mk, -150.0, 250.0 + i * 60.0, lawn_top, lawn_top + 95.0, 17.0)
    bump("yoga mats", 12)
    # --- juice bar (NE): finned counter, canopy, back bar with bottle shelves ---
    t.box("juice_backbar", "stone_mid", 1800.0, 1750.0, FZ, FZ + 95.0, 1900.0, 300.0)
    for lx in (950.0, 1800.0, 2650.0):   # shelf uprights from the back bar up to the top shelf
        t.box("juice_shelf_upright", "steel", lx, 1780.0, FZ + 95.0, FZ + 268.0, 8.0, 8.0)
    for zz in (190.0, 260.0):
        t.box("juice_shelf", "steel", 1800.0, 1780.0, FZ + zz, FZ + zz + 8.0, 1800.0, 40.0)
    bottle_mks = ("fruit_green", "bottle_teal", "fruit_orange", "fruit_red")
    bi = 0
    for zz in (198.0, 268.0):
        for i in range(8):
            t.cyl("juice_bottle", bottle_mks[bi % 4], 950.0 + i * 240.0, 1780.0, FZ + zz, FZ + zz + 34.0, 9.0)
            bi += 1
    t.box("juice_shelf_light", "glow_warm", 1800.0, 1755.0, FZ + 246.0, FZ + 252.0, 1800.0, 10.0)
    for sx in (750.0, 2850.0):
        for sy in (1150.0, 1850.0):
            t.cyl("juice_canopy_post", "steel", sx, sy, FZ, FZ + 315.0, 6.0)
    t.box("juice_canopy", "stone_white", 1800.0, 1500.0, FZ + 315.0, FZ + 327.0, 2300.0, 800.0)
    t.box("juice_canopy_fascia", "black", 1800.0, 1094.0, FZ + 300.0, FZ + 327.0, 2300.0, 12.0)
    t.text("juice_sign", "FRESH PRESSED", 1800.0, 1084.0, FZ + 313.0, 30.0, (255, 220, 170), yaw=270.0)
    t.box("juice_counter", "stone_white", 1800.0, 1250.0, FZ, FZ + 110.0, 1900.0, 90.0)
    t.box("juice_counter_top", "white", 1800.0, 1250.0, FZ + 110.0, FZ + 122.0, 2000.0, 170.0)
    for i in range(9):   # dark fins on the counter's south face
        t.box("juice_fin", "black", 1000.0 + i * 200.0, 1200.0, FZ, FZ + 105.0, 14.0, 8.0)
    for i in range(6):   # stools along the counter
        seats += stool(t, 1050.0 + i * 300.0, 950.0, FZ)
    t.box("press_stand", "black", 650.0, 1450.0, FZ, FZ + 80.0, 320.0, 260.0)
    t.cyl("press_tank", "steel", 650.0, 1450.0, FZ + 80.0, FZ + 175.0, 70.0)
    t.cyl("press_cap", "black", 650.0, 1450.0, FZ + 175.0, FZ + 190.0, 40.0)
    crate_fruit(t, 680.0, 980.0, FZ, "fruit_orange")
    crate_fruit(t, 680.0, 1180.0, FZ, "fruit_green")
    crate_fruit(t, 680.0, 1380.0, FZ, "fruit_red")
    t.light("juice_light", 1800.0, 1500.0, FZ + 280.0, 1200.0, 2200.0)
    bump("juice bars")
    # --- seating round the lawn ---
    bench(t, -2820.0, -500.0, FZ, 180.0)     # west bench facing east onto the lawn
    bench(t, 450.0, -500.0, FZ, 0.0)         # east bench facing west
    bench(t, -1800.0, -1850.0, FZ, 270.0)    # south benches facing north
    bench(t, -600.0, -1850.0, FZ, 270.0)
    bench(t, -1800.0, 950.0, FZ, 90.0)       # north bench facing south, under its pergola
    seats += 10
    pergola(t, rng, -1800.0, 1050.0, FZ, 1100.0, 800.0)
    seats += bistro_set(t, rng, 1900.0, 300.0, FZ, chairs=2, umbrella=True)
    seats += bistro_set(t, rng, 2550.0, 300.0, FZ, chairs=2, umbrella=True)
    for i in range(4):
        seats += lounger(t, 1200.0 + i * 500.0, -1600.0, FZ, 90.0)
    for sx, sy in ((-2550.0, -1350.0), (50.0, -1350.0), (-2550.0, 350.0), (50.0, 350.0)):
        pole(t, sx, sy, lawn_top)
    string_lights(t, (-2550.0, -1350.0, lawn_top + 330.0), (50.0, -1350.0, lawn_top + 330.0), sag=60.0, bulbs=9)
    string_lights(t, (-2550.0, 350.0, lawn_top + 330.0), (50.0, 350.0, lawn_top + 330.0), sag=60.0, bulbs=9)
    string_lights(t, (-2550.0, -1350.0, lawn_top + 330.0), (-2550.0, 350.0, lawn_top + 330.0), sag=60.0, bulbs=9)
    string_lights(t, (50.0, -1350.0, lawn_top + 330.0), (50.0, 350.0, lawn_top + 330.0), sag=60.0, bulbs=9)
    planter_bed(t, rng, -1250.0, -2050.0, FZ, 2600.0, 130.0)
    planter_bed(t.sub(2780.0, 900.0, 90.0), rng, 0.0, 0.0, FZ, 1000.0, 120.0)
    topiary(t, 150.0, 650.0, FZ, kind=2)
    topiary(t, -400.0, -1650.0, FZ, kind=0)
    for i, (lx, ly) in enumerate(((-2650.0, 2050.0), (2650.0, 2050.0), (-2650.0, -2050.0), (2650.0, -2050.0))):
        tree(t, rng, lx, ly, FZ, 720.0 + (i % 3) * 80.0, leaf="leaf" if i % 2 == 0 else "leaf2")
    for lx, ly in ((-2700.0, 1200.0), (2700.0, -300.0), (-2700.0, -1800.0), (900.0, -2150.0)):
        lamp_post(t, lx, ly, FZ)
    for i in range(7):
        bollard(t, -2400.0 + i * 800.0, -2250.0, FZ)
    sign_totem(t, -1200.0, -2180.0, FZ, name)
    t.light("yoga_light", -1250.0, -500.0, lawn_top + 380.0, 1200.0, 3000.0)
    return seats


def rail_run(f, x0, y0, x1, y1, z0):
    """One straight glass rail run (axis-aligned): glass panel, steel top rail, posts every ~5.5 m."""
    horiz = abs(x1 - x0) >= abs(y1 - y0)
    ln = abs(x1 - x0) if horiz else abs(y1 - y0)
    mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    if horiz:
        f.box("deck_rail_glass", "glass", mx, my, z0, z0 + 95.0, ln, 4.0)
        f.box("deck_rail_top", "steel", mx, my, z0 + 95.0, z0 + 103.0, ln, 10.0)
    else:
        f.box("deck_rail_glass", "glass", mx, my, z0, z0 + 95.0, 4.0, ln)
        f.box("deck_rail_top", "steel", mx, my, z0 + 95.0, z0 + 103.0, 10.0, ln)
    n = max(2, int(ln / 550.0) + 1)
    for i in range(n):
        u = i / float(n - 1)
        f.cyl("deck_rail_post", "steel", x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, z0, z0 + 100.0, 4.0)
    bump("rail runs")


def build_pergola_lounge(t, rng, name):
    """Rooftop-style pergola lounge: raised deck with glass rail and big pergola (sofas facing a fire bowl)
    over ground-level bistro sets, benches and a lounge bar. Seating: deck 8 + ground 22."""
    seats = 0
    # --- raised deck ---
    t.box("deck_body", "stone_mid", 0.0, 400.0, FZ, FZ + 180.0, 3400.0, 2300.0)
    t.box("deck_top", "pavers", 0.0, 400.0, FZ + 180.0, FZ + 192.0, 3480.0, 2380.0)
    pz = FZ + 192.0
    t.box("deck_step", "capstone", 0.0, -990.0, FZ, FZ + 64.0, 1300.0, 120.0)
    t.box("deck_step", "capstone", 0.0, -870.0, FZ, FZ + 128.0, 1300.0, 120.0)
    t.box("deck_step", "capstone", 0.0, -780.0, FZ, FZ + 176.0, 1300.0, 60.0)
    rail_run(t, -1660.0, -710.0, -680.0, -710.0, pz)
    rail_run(t, 680.0, -710.0, 1660.0, -710.0, pz)
    rail_run(t, -1660.0, 1510.0, 1660.0, 1510.0, pz)
    rail_run(t, -1660.0, -710.0, -1660.0, 1510.0, pz)
    rail_run(t, 1660.0, -710.0, 1660.0, 1510.0, pz)
    # --- pergola and lounge furniture on the deck ---
    pergola(t, rng, 0.0, 700.0, pz, 2500.0, 1500.0, h=330.0)
    seats += sofa(t, -700.0, 700.0, pz, 0.0)      # facing east
    seats += sofa(t, 700.0, 700.0, pz, 180.0)     # facing west, across the fire bowl
    t.box("lounge_table_top", "white", 0.0, 700.0, pz + 36.0, pz + 44.0, 520.0, 680.0)
    t.box("lounge_table_base", "black", 0.0, 700.0, pz, pz + 36.0, 380.0, 520.0)
    t.cyl("lounge_fire_bowl", "black", 0.0, 700.0, pz + 44.0, pz + 74.0, 90.0)
    t.ell("lounge_fire_glow", "glow_warm", 0.0, 700.0, pz + 74.0, 55.0, 55.0, 14.0)
    seats += armchair(t, 0.0, 150.0, pz, 90.0)    # facing north
    seats += armchair(t, 0.0, 1250.0, pz, 270.0)  # facing south
    topiary(t, -1450.0, 1300.0, pz, kind=0)
    topiary(t, 1450.0, 1300.0, pz, kind=1)
    topiary(t, -1450.0, -450.0, pz, kind=2)
    topiary(t, 1450.0, -450.0, pz, kind=0)
    t.light("deck_light", 0.0, 700.0, pz + 300.0, 1500.0, 2600.0)
    bump("decks")
    # --- ground level around the deck ---
    for lx, ly in ((-2250.0, 1350.0), (2250.0, 1350.0), (-2250.0, -1350.0), (2250.0, -1350.0)):
        seats += bistro_set(t, rng, lx, ly, FZ, chairs=2, umbrella=True)
    bench(t, 0.0, 1850.0, FZ, 90.0)          # north bench facing south to the deck
    bench(t, 2050.0, 400.0, FZ, 0.0)         # east bench facing west
    bench(t, -2050.0, 400.0, FZ, 180.0)      # west bench facing east
    bench(t, -1400.0, -1850.0, FZ, 270.0)    # south benches facing north
    bench(t, -300.0, -1850.0, FZ, 270.0)
    seats += 10
    # lounge bar counter (SE), stools on its north face
    t.box("bar_counter", "stone_white", 1850.0, -1850.0, FZ, FZ + 110.0, 1500.0, 80.0)
    t.box("bar_counter_top", "white", 1850.0, -1850.0, FZ + 110.0, FZ + 122.0, 1600.0, 150.0)
    t.box("bar_back", "stone_mid", 1850.0, -2050.0, FZ, FZ + 95.0, 1500.0, 140.0)
    for lx in (1150.0, 2550.0):   # shelf uprights from the back bar to the bottle shelf
        t.box("bar_shelf_upright", "steel", lx, -2070.0, FZ + 95.0, FZ + 158.0, 8.0, 8.0)
    t.box("bar_back_shelf", "steel", 1850.0, -2070.0, FZ + 150.0, FZ + 158.0, 1400.0, 30.0)
    for i in range(6):
        t.cyl("bar_bottle", ("bottle_teal", "fruit_orange", "fruit_green")[i % 3],
              1200.0 + i * 240.0, -2070.0, FZ + 158.0, FZ + 192.0, 9.0)
    t.text("bar_sign", "SKYLINE BAR", 1850.0, -1795.0, FZ + 86.0, 26.0, (255, 220, 170), yaw=90.0)
    for i in range(4):
        seats += stool(t, 1300.0 + i * 300.0, -1650.0, FZ)
    fire_pit(t, -2350.0, -1850.0, FZ)
    planter_bed(t, rng, 0.0, 2050.0, FZ, 2000.0, 120.0)
    planter_bed(t.sub(-2580.0, -200.0, 90.0), rng, 0.0, 0.0, FZ, 900.0, 120.0)
    for i, (lx, ly) in enumerate(((-2450.0, 1850.0), (2450.0, 1850.0), (-2450.0, -1850.0), (2580.0, 300.0))):
        tree(t, rng, lx, ly, FZ, 700.0 + (i % 3) * 80.0, leaf="leaf" if i % 2 == 0 else "leaf2")
    for lx, ly in ((-2550.0, 750.0), (2550.0, 750.0), (-2550.0, -750.0), (2550.0, -750.0)):
        lamp_post(t, lx, ly, FZ)
    top = pz + 330.0
    string_lights(t, (-1250.0, -50.0, top), (-2550.0, -750.0, FZ + 420.0), sag=110.0, bulbs=9)
    string_lights(t, (1250.0, -50.0, top), (2550.0, -750.0, FZ + 420.0), sag=110.0, bulbs=9)
    string_lights(t, (-1250.0, 1450.0, top), (-2550.0, 750.0, FZ + 420.0), sag=110.0, bulbs=9)
    string_lights(t, (1250.0, 1450.0, top), (2550.0, 750.0, FZ + 420.0), sag=110.0, bulbs=9)
    for i in range(7):
        bollard(t, -2400.0 + i * 800.0, -2050.0, FZ)
    sign_totem(t, -1400.0, -1980.0, FZ, name)
    t.light("lounge_light", 0.0, 400.0, FZ + 500.0, 1300.0, 3400.0)
    return seats


BUILDERS = {"thermal": build_thermal, "tea": build_tea, "yoga": build_yoga, "pergola": build_pergola_lounge}


def build_venue(clear, master, block, kind, name):
    """One venue on block, or False (logged) when the block has no clear spot."""
    s = find_spot(clear, block, kind)
    if s is None:
        SKIPPED.append(f"{block} ({kind})")
        return False
    claim_site(clear, s)
    b = Batch()
    t = Frame(b, s["cx"], s["cy"], s["base"], 0.0, s["scale"])
    terrace(t, s)
    rng = random.Random(OP.seed(block) + 1156)
    seats = BUILDERS[kind](t, rng, name)
    master.merge(b)
    log(f"venue {block} '{name}' ({kind}): terrace {s['w']:.0f}x{s['d']:.0f} cm at ({s['cx']:.0f}, {s['cy']:.0f}), "
        f"base {s['base']:.0f}, seating for {seats}")
    if seats < 20:
        log(f"WARNING {block}: seating counted {seats} (< 20)")
    bump("venues " + kind)
    bump("seats counted", seats)
    return True


def main():
    try:
        build_materials()
    except Exception as ex:  # noqa: BLE001
        log(f"FATAL before any destroy: {ex}\n{traceback.format_exc()}")
        write_log()
        raise

    removed = 0
    for a in list(ea.get_all_level_actors()):
        try:
            if a.get_actor_label().startswith(P):
                ea.destroy_actor(a)
                removed += 1
        except Exception as ex:  # noqa: BLE001
            log(f"could not remove {a}: {ex}")
    log(f"removed {removed} actors with prefix {P}")

    try:
        clear = CC.Clearance(own_prefix=P, log=log)
        built = Batch()
        for block, kind, name in zip(BLOCKS, KINDS, NAMES):
            try:
                build_venue(clear, built, block, kind, name)
            except Exception as ex:  # noqa: BLE001
                log(f"venue {block} failed: {ex}\n{traceback.format_exc()}")
                SKIPPED.append(block + " (error)")
        built.flush()
        log(f"done: venues built on the blocks above; skipped: {SKIPPED or 'none'}")
        for k in sorted(COUNT):
            log(f"count {k}: {COUNT[k]}")
        log(f"clearance skips: {clear.skipped}; vegetation cleared: {clear.cleared}")
    except Exception as ex:  # noqa: BLE001
        log(f"FATAL: {ex}\n{traceback.format_exc()}")
    write_log()


def write_log():
    try:
        path = os.path.splitext(os.path.abspath(__file__)) + ".txt"
        with open(path, "w") as fh:
            fh.write("\n".join(LOG) + "\n")
        print(f"log written to {path}")
    except Exception as ex:  # noqa: BLE001
        print(f"could not write log: {ex}")


main()
