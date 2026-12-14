"""par_lagoon_swim_up_suites: lagoon swim-up apartments (SWARM.md job 1038).

SWARM.md job table, row 1038, word for word:
"| 1038 | `par_lagoon_swim_up_suites` | Lagoon swim-up apartments (rideable): apartment blocks
whose ground floors open onto a swimmable lagoon with a beach | `plsux_` |
`City/Paradise/LagoonSwimUp` |  | open |"

Governing text: the city build-out rules in RULES.md and the utopia rule at the top of
SWARM.md (Ryan, Dec 13: "We need to remember this needs to be utopia ... places to hang
out ... This is a virtual world!"), plus the apartments rule (Dec 13: "Apartments can't be
normal apartments... they have to be fucking awesome to explore and have absurd amenities
like lagunas/wave pools with beaches and water parks (that the user can actually go on)").
So this is additions only: never replace, move, hide or delete anything already built;
every spot is checked with Scripts/city_clear.py before placing; the job stays in its own
places; the only actors destroyed are this script's own plsux_ actors from an earlier run.

What it builds (label prefix plsux_, folder City/Paradise/LagoonSwimUp): up to three
"lagoon swim-up apartment" clusters, one per fitting block of the Lagoon Resort
(district_plan.theme_blocks("resort")) and then the Neighborhoods ("neighborhoods"), each
on its own stone plinth:
  - a swimmable lagoon in the courtyard: a pale tiled bed, open water (the city's pool
    water), a stone rim with coping, a sand beach sloping into the water on one side with
    a wet band and foam, a stone entry stair and a steel swim ladder, underwater glow
    lights, floating rings and a little bridging jetty;
  - two L-shaped apartment wings (three storeys) framing the lagoon: a white render and
    glass front with black mullions and balcony bands, a warm lit ground-floor colonnade
    whose doors open onto the pool terrace, a flat roof with a dark fascia, a parapet and a
    rooftop lounge deck (loungers, an umbrella, planters, festoon lights), letterbox
    windows on the upper floors, a lit lobby entrance with an invented name sign;
  - the pool terrace and a ring of planting between the wings and the lagoon: palms,
    clipped shrubs, flower beds, loungers under umbrellas, a swim-up pool bar tucked in a
    terrace corner, lanterns and warm/cool point lights.

Where (found at run time, nothing guessed): candidate centres on a 3 m lattice inside the
districts' blocks, the footprint and its plinth rim kept at least OP.EDGE_KEEP (15 m)
inside the block line. Every spot must pass: ground traced at a 5 x 5 grid under footprint
and rim with at most 300 cm of spread, no River Walk keep-out point, and a clear
city_clear.Clearance box from under the ground to palm-crown height. The footprint is
claimed before the next site is searched. Sizes fall back 62 x 40 m, 56 x 38 m, 50 x 34 m;
a district with no fitting spot is logged and skipped, and the run ends cleanly.

Materials: existing project materials only, reused from the city kits (checked under
unreal/Content/ on this branch); no new assets. Real kit meshes (the exterior palm and
shrub) are used when they load, with a built fallback otherwise.

Run in the live editor (PC session only), after the resort and neighborhoods districts:
    py "Scripts/par_lagoon_swim_up_suites.py"
Log: par_lagoon_swim_up_suites.txt next to this script. Safe to re-run (destroys only
plsux_* first, after materials and meshes have loaded).
Model: SubQ Savant 1.4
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

try:
    import rw_keepout as RWK  # noqa: E402 -- import-safe
except Exception:  # noqa: BLE001
    RWK = None

P = "plsux_"
FOLDER = "City/Paradise/LagoonSwimUp"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
PLZ = "/Game/City/Plazas/"
RB = "/Game/City/RealBuildings/"
SG = "/Game/City/Signage/"
# Existing materials only, first choice first (each path checked under unreal/Content/ on
# this branch). A key with no loadable path stops the run before anything is destroyed.
MATS = {
    "stone_white": [SF + "MI_SF_PaleStone", PLZ + "M_PLZ_White"],
    "stone_cream": [SF + "MI_SF_StoneLight", SF + "MI_SF_PaleStone"],
    "plinth": [SF + "MI_SF_Stone", PLZ + "M_PLZ_Stone"],
    "plinth_cap": [RB + "M_RB_PathGranite", SF + "MI_SF_Stone"],
    "deck": [RB + "M_RB_Pavers", LX + "M_Lifex_PaverField"],
    "basin_wall": [PLZ + "M_PLZ_White", SF + "MI_SF_PaleStone"],
    "basin_floor": [PLZ + "M_PLZ_Concrete", RB + "M_RB_PathGranite"],
    "coping": [SF + "MI_SF_PaleStone", PLZ + "M_PLZ_White"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "glass": [SF + "MI_SF_Glass"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "bulb": [LX + "M_Lifex_BulbWarm", SG + "M_SGN_GlowWarm"],
    "glow": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "uplight": [LX + "M_Lifex_UplightLens", SG + "M_SGN_GlowWarm"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Stone"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "pool_water": [PLZ + "M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "sand": ["/Game/Bay/M_Bay_Sand", SF + "MI_SF_Sand"],
    "sand_wet": [RB + "M_RB_PathGranite", SF + "MI_SF_Paving"],
    "white_panel": [PLZ + "M_PLZ_White", SF + "MI_SF_PaleStone"],
    "awning_cream": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "awning_teal": [LX + "M_Lifex_AwningTeal", SF + "MI_SF_AwningGreen"],
    "awning_navy": [LX + "M_Lifex_UmbNavy", LX + "M_Lifex_AwningTeal"],
    "awning_red": [LX + "M_Lifex_AwningRed", SF + "MI_SF_AwningRed"],
    "umbrella": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "leaf": [LX + "M_Lifex_LeafA", LX + "M_Lifex_LeafB"],
    "bark": [LX + "MI_Lifex_BarkDark", "/Game/Bay/ParkDetail/MI_ParkX_BarkDark"],
    "frond": [LX + "M_Lifex_LeafA", LX + "M_Lifex_LeafB"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed", LX + "M_Lifex_FruitRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold", LX + "M_Lifex_FruitYellow"],
    "tube_teal": [LX + "M_Lifex_AwningTeal", LX + "M_Lifex_FruitGreen"],
    "tube_coral": [LX + "M_Lifex_AwningRed", LX + "M_Lifex_FruitRed"],
    "tube_sun": [LX + "M_Lifex_FruitYellow", LX + "M_Lifex_FlowerGold"],
    "tube_navy": [LX + "M_Lifex_UmbNavy", LX + "M_Lifex_AwningTeal"],
    "int_lobby": [SF + "MI_SF_Panel_upper", SF + "MI_SF_Glass"],
    "interior_floor": [RB + "M_RB_PathGranite", RB + "M_RB_Pavers"],
    "soffit_glow": ["/Game/Materials/Exterior/M_Ext_WarmDownlight", RB + "M_RB_DownlightDim"],
}

# Real kit meshes (paths checked under unreal/Content/): exterior palm and shrub, pivots
# at their bases. Heights at scale 1 are read from their bounds in load_meshes.
MESH_PATHS = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
}
REAL = {}
PALM_H = [950.0]
SHRUB_H = [100.0]

CUSHIONS = ("awning_cream", "awning_teal", "awning_navy")
THROWS = ("awning_teal", "awning_red", "awning_navy")
TUBES = ("tube_teal", "tube_coral", "tube_sun", "tube_navy")
FLOWERS = ("flower_white", "flower_red", "flower_gold")
# (district theme, per-site invented names, how many clusters to try there)
PLAN = [
    ("resort", ["Lagoon Steps Residences", "The Blue Court", "Palmwater Suites"], 2),
    ("neighborhoods", ["Lagoon Row Apartments", "The Terrace Court"], 1),
]

LOG = []
COUNT = {}
SKIPPED = []
SITES_BUILT = []
M = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

RIM = 150.0            # a plinth runs this far past its footprint on every side (cm)
Z_STEP = 20.0          # a plinth top sits this far above the highest ground under it (cm)
PLINTH_BELOW = 100.0   # a plinth starts this far under the lowest ground, so nothing floats (cm)
CHECK_H = 1250.0       # clearance height over the base (the wings are 3 storeys: ~1150)
INSET = OP.EDGE_KEEP   # buildings stay this far inside the block line (15 m)

# Site levels (site-local z, plinth cap top is 0.5):
DECK_TOP = 10.0        # terrace / courtyard paver top
BED_TOP = 16.0         # lagoon bed top
WATER_TOP = 100.0      # lagoon water surface (84 cm of swimmable water)
WALL_TOP = 108.0       # lagoon rim wall tops
COPING_TOP = 115.0     # coping ring top
TERRACE_TOP = 20.0     # pool terrace walk top (a step above the deck)
BEACH_TOP = 70.0       # top of the sand beach at the back of the lagoon
FLOOR_H = 380.0        # one apartment storey
WING_D = 900.0         # wing depth (suite depth)
WING_W = 2400.0       # wing length along the lagoon side
WALL = 60.0           # lagoon rim wall thickness


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. A key with nothing loadable stops the
    run before anything is destroyed (RULES checklist item 8)."""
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
    log(f"materials: {len(M)} existing assets loaded, none created")


def load_meshes():
    """The real kit meshes that exist (loaded before anything is destroyed). A missing
    mesh is logged once here and its builder falls back to a built piece, so a missing
    mesh only loses its upgrade, never the build."""
    for key, path in MESH_PATHS.items():
        if not eal.does_asset_exist(path):
            log(f"  note: real mesh {key} missing ({path}): built piece used instead")
            continue
        REAL[key] = True
        try:
            bb = unreal.load_asset(path).get_bounding_box()
            h = max(bb.max.z - bb.min.z, 1.0)
            if key == "palm":
                PALM_H[0] = h
            else:
                SHRUB_H[0] = h
        except Exception as e:  # noqa: BLE001
            log(f"  note: {key} bounds not read ({e}); assuming the default height")
    log(f"real meshes: {len(REAL)} of {len(MESH_PATHS)} loaded"
        + (f"; palm {PALM_H[0]:.0f} cm, shrub {SHRUB_H[0]:.0f} cm tall at scale 1" if REAL else ""))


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
    if mat is not None:      # None keeps the mesh's own slot materials (the real kit meshes)
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM, or PIE aborts
    try:
        slot_mats = comp.get_materials()          # Map Check: ISM use flagged on each base material
    except Exception:  # noqa: BLE001
        slot_mats = [mat] if mat is not None else []
    for slot_mat in slot_mats:
        base = slot_mat.get_base_material() if slot_mat is not None and hasattr(slot_mat, "get_base_material") else None
        if base is None or base.get_path_name() in _flagged:
            continue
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


NO_SHADOW = ("glow", "lit", "water", "jet", "lens", "neon", "screen", "glass", "bulb", "uplight", "soffit", "foam")


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights
    that go with them. flush() makes one ISM actor per queue. A site builds into its own
    Batch, merged only if it succeeds."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is None:       # a real kit mesh keeps its own slot materials
            mk = "-"
        elif mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def mesh(self, label, mesh, mk, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        """One instance of a real kit mesh (its own size/pivot, scale factors about that pivot)."""
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        if min(sx, sy, sz) < 0.01:
            return
        self._put(label, mesh, mk, xform(x, y, z, yaw, pitch, roll, sx, sy, sz))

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

    def cone(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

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
            ism_actor(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      None if mk == "-" else M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


_USED_LABELS = set()


def uniq(label):
    """A label unique in the run (a re-run destroys all plsux_ actors first, so per-run is enough)."""
    n, k = label, 2
    while n in _USED_LABELS:
        n = f"{label}_{k}"
        k += 1
    _USED_LABELS.add(n)
    return n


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
    a.set_actor_label(P + uniq(label))
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm (or cool, over water) point light, no shadows (Map Check)."""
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
    a.set_actor_label(P + uniq(label))
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward, ly left, z up from oz. Parts take z0..z1 (bottom and top) unless named *c."""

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

    def cone(self, label, mk, lx, ly, z0, z1, r, pitch=0.0):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, pitch)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def mesh(self, label, mesh, mk, lx, ly, zc, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        """An instance of a real kit mesh at a local spot, turned with the frame."""
        x, y = self.world(lx, ly)
        self.b.mesh(label, mesh, mk, x, y, self.oz + zc, self.yaw + yaw, pitch, roll, sx, sy, sz)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        """A frame at a local spot, turned yaw degrees more (lx, ly in this frame's coords)."""
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)

    def at3(self, lx, ly, lz):
        x, y = self.world(lx, ly)
        return x, y, self.oz + lz


# ------------------------------------------------------------------ ground, sites, plinths
def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def sample_ground(clear, cx, cy, w, d, yaw=0.0, n=5):
    """(lowest, highest) ground over an n x n grid across a w x d rectangle, or None if any sample has no ground."""
    zs = []
    for i in range(n):
        for j in range(n):
            x, y = rel(cx, cy, yaw, (i / (n - 1.0) - 0.5) * w, (j / (n - 1.0) - 0.5) * d)
            z = clear.ground(x, y)
            if z is None:
                return None
            zs.append(z)
    return min(zs), max(zs)


def find_site(clear, spots, w, d, h, what, slope, max_tries):
    """The first spot (cx, cy, yaw, block) where a w x d footprint (turned yaw) and its
    plinth rim stand on dry ground that varies by no more than slope, no River Walk
    keep-out point, and nothing in the way up to h above the base. None (logged) if
    none of the first max_tries spots fits."""
    reasons = {}
    tries = 0
    for (cx, cy, yaw, block) in spots:
        if tries >= max_tries:
            break
        tries += 1
        gs = sample_ground(clear, cx, cy, w + 2 * RIM, d + 2 * RIM, yaw)
        if gs is None:
            why = "no ground"
        elif gs[1] - gs[0] > slope:
            why = f"ground varies more than {slope:.0f} cm"
        else:
            mn, mx = gs
            base = mx + Z_STEP
            x0, x1, y0, y1 = rect_bounds(cx, cy, w + 2 * RIM, d + 2 * RIM, yaw)
            why = clear.blocked_by(x0, x1, y0, y1, mn - PLINTH_BELOW, base + h)
            if why is not None:
                why = f"blocked by {why}"
            elif RWK is not None and (RWK.rw_keepout(cx, cy)
                                      or RWK.rw_keepout(x0, y0) or RWK.rw_keepout(x0, y1)
                                      or RWK.rw_keepout(x1, y0) or RWK.rw_keepout(x1, y1)):
                why = "river walk keep-out"
            else:
                return {"cx": cx, "cy": cy, "mn": mn, "mx": mx, "base": base, "w": w, "d": d,
                        "h": h, "yaw": yaw, "block": block}
        reasons[why] = reasons.get(why, 0) + 1
    detail = "; ".join(f"{k} ({v} spots)" for k, v in sorted(reasons.items())) or "no spot"
    log(f"skip {what}: tried {tries} spots: {detail}")
    return None


def claim_site(clear, s, margin=0.0):
    x0, x1, y0, y1 = rect_bounds(s["cx"], s["cy"], s["w"] + 2 * (RIM + margin), s["d"] + 2 * (RIM + margin), s["yaw"])
    clear.claim(x0, x1, y0, y1, s["mn"] - PLINTH_BELOW, s["base"] + s["h"])


def site_frame(b, s):
    return Frame(b, s["cx"], s["cy"], s["base"], s["yaw"])


def plinth(f, s):
    """A stone plinth from under the lowest ground up to the base, with a 6 cm proud cap
    course on top. The cap top is local z 0.5: the deck everything stands on."""
    w, d = s["w"] + 2 * RIM, s["d"] + 2 * RIM
    f.box("plinth", "plinth", 0.0, 0.0, s["mn"] - PLINTH_BELOW - s["base"], -6.0, w, d)
    f.box("plinth_cap", "plinth_cap", 0.0, 0.0, -6.0, 0.5, w + 8.0, d + 8.0)


def steps_down(f, clear, s, side_y, width, lx=0.0, what="steps"):
    """Steps from the plinth edge at local y = side_y (the -y or +y face) down to the
    ground in front, when the base stands more than 25 cm above it. Treads 34 cm,
    risers up to 17 cm. More than 24 risers: logged and skipped."""
    sgn = -1.0 if side_y < 0 else 1.0
    edge = sgn * (s["d"] / 2.0 + RIM)
    gz = None
    n = run = 0
    foot = edge + sgn * 120.0
    for _ in range(6):                        # foot of the flight <-> its length, until they agree
        x, y = f.world(lx, foot)
        g = clear.ground(x, y)
        if g is None:
            return 0
        if gz is not None and abs(g - gz) < 2.0:
            gz = min(g, gz)
            break
        gz = g if gz is None else min(g, gz)
        drop = s["base"] - gz
        if drop < 25.0:
            return 0
        n = int(math.ceil(drop / 17.0))
        run = 34.0 * (n - 1)
        foot = edge + sgn * (run + 17.0)
    drop = s["base"] - gz
    if drop < 25.0:
        return 0
    n = int(math.ceil(drop / 17.0))
    if n > 24:
        log(f"  {what}: ground falls {drop:.0f} cm in front, more than 24 risers; not joined, skipped")
        SKIPPED.append(what)
        return 0
    rise = drop / n
    run = 34.0 * (n - 1)
    if run < 34.0:
        return 0
    zlo = gz                                  # lowest ground under the flight: treads and cheeks go down past it
    for k in range(5):
        x, y = f.world(lx, edge + sgn * run * k / 4.0)
        g = clear.ground(x, y)
        if g is not None:
            zlo = min(zlo, g)
    x0, x1, y0, y1 = rect_bounds(*f.world(lx, edge + sgn * (run / 2.0 + 2.0)), width + 40.0, run - 4.0, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, zlo - 30.0, s["base"], margin=0.0, what=what):
        return 0
    for k in range(n - 1):                    # tread k stands (k + 1) risers below the base; the last one is the ground
        ly = edge + sgn * (34.0 * k + 17.0)
        f.box("step", "plinth_cap", lx, ly, zlo - s["base"] - 30.0, -rise * (k + 1), width, 34.0)
    for sx in (-1.0, 1.0):                    # cheek walls
        f.box("step_cheek", "plinth", lx + sx * (width / 2.0 + 20.0), edge + sgn * run / 2.0, zlo - s["base"] - 30.0,
              8.0, 40.0, run)
    clear.claim(x0, x1, y0, y1, zlo - 30.0, s["base"])
    bump("step flights down from plinth")
    return n


def gen_spots(blocks, w, d):
    """Candidate centres (cx, cy, yaw, block) inside each block for a w x d footprint, on
    a 3 m lattice, keeping the footprint and its plinth rim at least INSET (15 m) inside
    the block line. The front (+ly local) faces the nearest block edge and the courtyard
    axis runs parallel to it. Sorted most interior first, with a seeded shuffle breaking
    ties."""
    rng = random.Random(OP.seed("par_lagoon_swim_up_suites-spots"))
    spots = []
    step = 300.0
    for block in blocks:
        x0, x1, y0, y1 = OP.block(block)
        reach = max(w, d) / 2.0 + RIM + INSET
        cx = x0 + reach
        while cx <= x1 - reach:
            cy = y0 + reach
            while cy <= y1 - reach:
                edges = ((x1 - cx, 0.0), (y1 - cy, 90.0), (cx - x0, 180.0), (cy - y0, 270.0))   # east, north, west, south
                edge_dist, edge_ang = min(edges)
                yaw = edge_ang - 90.0               # local +ly (front) toward the nearest edge
                hx, hy = (abs(math.cos(math.radians(yaw))) * (w + 2 * RIM)
                          + abs(math.sin(math.radians(yaw))) * (d + 2 * RIM)) / 2.0, \
                         (abs(math.sin(math.radians(yaw))) * (w + 2 * RIM)
                          + abs(math.cos(math.radians(yaw))) * (d + 2 * RIM)) / 2.0
                if cx - hx >= x0 + INSET and cx + hx <= x1 - INSET and cy - hy >= y0 + INSET and cy + hy <= y1 - INSET:
                    spots.append((cx, cy, yaw, block, edge_dist, rng.random()))
                cy += step
            cx += step
    spots.sort(key=lambda s: (-int(s[4] // 1200.0), s[5]))
    return [(s[0], s[1], s[2], s[3]) for s in spots]


# ------------------------------------------------------------------ small parts (all in a Frame)
def rect_ring(f, label, mk, x0, x1, y0, y1, z0, z1, t):
    """Four walls round a rectangle in frame-local coords: the two along x full length, the
    two along y inset, so corners butt instead of overlapping (no coplanar faces)."""
    f.box(label, mk, (x0 + x1) / 2.0, y0 + t / 2.0, z0, z1, x1 - x0, t)
    f.box(label, mk, (x0 + x1) / 2.0, y1 - t / 2.0, z0, z1, x1 - x0, t)
    f.box(label, mk, x0 + t / 2.0, (y0 + y1) / 2.0, z0, z1, t, (y1 - y0) - 2.0 * t)
    f.box(label, mk, x1 - t / 2.0, (y0 + y1) / 2.0, z0, z1, t, (y1 - y0) - 2.0 * t)


def palm(f, rng, lx, ly, z0, h, uplight=True):
    """A palm: the real SM_ext_palm mesh scaled to h when it loads (consuming the
    fallback's exact rng draws, so layouts stay put), else a slim ringed trunk with a
    crown of drooping fronds."""
    if "palm" in REAL:
        rng.uniform(-4.0, 4.0)         # the fallback's lean draw (the mesh stands straight)
        la = rng.uniform(0.0, 360.0)   # ...and its lean direction becomes the mesh's turn
        for k in range(10):            # the fallback's per-frond draws, consumed to keep the layout
            rng.uniform(-8.0, 8.0)
            rng.uniform(320.0, 400.0)
            if k % 3 == 0:
                rng.uniform(-5.0, 30.0)
            else:
                rng.uniform(5.0, 30.0)
            rng.uniform(25.0, 40.0)
            rng.uniform(-12.0, 12.0)
        s = h / PALM_H[0]
        f.mesh("palm", MESH_PATHS["palm"], None, lx, ly, z0, yaw=la, sx=s, sy=s, sz=s)
        if uplight:
            f.cyl("palm_uplight", "uplight", lx, ly, z0 - 1.0, z0 + 4.0, 18.0)
        bump("palms")
        return
    lean = rng.uniform(-4.0, 4.0)
    la = rng.uniform(0.0, 360.0)
    segs = 6
    sh = (h - 50.0) / segs
    x, y = lx, ly
    for k in range(segs):
        r = 20.0 - k * 1.2
        dx, dy = rel(0.0, 0.0, la, math.sin(math.radians(lean)) * sh, 0.0)
        f.cyl("palm_trunk", "bark", x + dx / 2.0, y + dy / 2.0, z0 + k * sh - 2.0, z0 + (k + 1) * sh, r)
        f.cyl("palm_ring", "bark", x + dx, y + dy, z0 + (k + 1) * sh - 6.0, z0 + (k + 1) * sh, r + 2.5)
        x, y = x + dx, y + dy
    top = z0 + h - 50.0
    f.ell("palm_head", "bark", x, y, top + 18.0, 32.0, 32.0, 50.0)
    for k in range(10):
        a = k * 36.0 + rng.uniform(-8.0, 8.0)
        ln = rng.uniform(320.0, 400.0)
        p = rng.uniform(-5.0, 30.0) if k % 3 == 0 else -rng.uniform(5.0, 30.0)
        p2 = p - rng.uniform(25.0, 40.0)
        l1, l2 = ln * 0.52, ln * 0.52
        rl = rng.uniform(-12.0, 12.0)
        cx, cy = rel(x, y, a, math.cos(math.radians(p)) * l1 / 2.0, 0.0)
        f.boxc("palm_frond", "frond", cx, cy, top + 36.0 + math.sin(math.radians(p)) * l1 / 2.0, l1, 32.0, 2.5,
               yaw=a, pitch=p, roll=rl)
        ex = math.cos(math.radians(p)) * l1
        ez = top + 36.0 + math.sin(math.radians(p)) * l1
        cx, cy = rel(x, y, a, ex + math.cos(math.radians(p2)) * l2 / 2.0, 0.0)
        f.boxc("palm_frond", "frond", cx, cy, ez + math.sin(math.radians(p2)) * l2 / 2.0, l2, 20.0, 2.5,
               yaw=a, pitch=p2, roll=rl)
    if uplight:
        f.cyl("palm_uplight", "uplight", lx, ly, z0 - 1.0, z0 + 4.0, 18.0)
    bump("palms")


def shrub(f, lx, ly, z0, h=95.0, yaw=0.0):
    """A clipped shrub: the real SM_ext_shrub mesh scaled to h when it loads, else three
    layered leaf ellipsoids (never one smooth ball)."""
    if "shrub" in REAL:
        s = h / SHRUB_H[0]
        f.mesh("shrub", MESH_PATHS["shrub"], None, lx, ly, z0, yaw=yaw, sx=s, sy=s, sz=s)
    else:
        f.ell("shrub", "leaf", lx, ly, z0 + h * 0.42, h * 0.55, h * 0.5, h * 0.45)
        f.ell("shrub", "leaf", lx + h * 0.3, ly + h * 0.18, z0 + h * 0.62, h * 0.36, h * 0.34, h * 0.32)
        f.ell("shrub", "leaf", lx - h * 0.32, ly - h * 0.15, z0 + h * 0.6, h * 0.34, h * 0.36, h * 0.3)
    bump("shrubs")


def planter(f, lx, ly, yaw, length, width, kind="shrub", rng=None, z0=0.0):
    """A hollow stone planter (walled body and lip round visible soil) along local x.
    kind 'shrub' a row of shrubs. z0 raises it onto a deck."""
    pf = f.sub(lx, ly, yaw, z=z0)
    rect_ring(pf, "planter_wall", "planter", -length / 2.0, length / 2.0, -width / 2.0, width / 2.0,
              -2.0, 42.0, 10.0)
    rect_ring(pf, "planter_lip", "plinth_cap", -length / 2.0 - 5.0, length / 2.0 + 5.0,
              -width / 2.0 - 5.0, width / 2.0 + 5.0, 42.0, 50.0, 12.0)
    pf.box("planter_soil", "soil", 0.0, 0.0, 34.0, 42.0, length - 16.0, width - 16.0)
    if kind == "shrub":
        n = max(2, int(length / 85.0))
        for i in range(n):
            x = -length / 2.0 + 40.0 + (length - 80.0) * i / max(1, n - 1)
            shrub(pf, x, 0.0, 42.0, h=88.0, yaw=(x * 7.0) % 360.0)
            if i % 2 == 0:      # a flower head at each shrub's south shoulder
                pf.ell("planter_flower", FLOWERS[i % 3], x + 16.0, -width * 0.3, 112.0, 13.0, 11.0, 9.0)
    bump("planters")


def lounger(f, lx, ly, z0, face_yaw, cushion="awning_cream"):
    """A pool lounger 176 long: feet toward +lx of its frame, stepped reclined back at -lx, a towel."""
    lf = f.sub(lx, ly, face_yaw, z=z0)
    for u in (-68.0, 68.0):
        for v in (-24.0, 24.0):
            lf.box("lounger_leg", "black", u, v, 0.0, 30.0, 6.0, 6.0)
    lf.box("lounger_frame", "black", 0.0, 0.0, 30.0, 38.0, 176.0, 64.0)
    lf.box("lounger_pad", cushion, 6.0, 0.0, 38.0, 48.0, 164.0, 58.0)
    lf.box("lounger_back", cushion, -82.0, 0.0, 38.0, 66.0, 14.0, 58.0)     # stepped back, lower step
    lf.box("lounger_back", cushion, -90.0, 0.0, 66.0, 94.0, 14.0, 58.0)     # stepped back, upper step
    lf.box("lounger_towel", "white_panel", 34.0, 0.0, 48.0, 51.0, 100.0, 40.0)
    bump("loungers")


def umbrella(f, lx, ly, z0, mk="umbrella"):
    """A parasol: weighted base, slim pole, cone canopy and a finial ball."""
    f.cyl("umb_base", "black", lx, ly, z0, z0 + 9.0, 26.0)
    f.cyl("umb_pole", "black", lx, ly, z0 + 9.0, z0 + 242.0, 2.5)
    f.cone("umb_canopy", mk, lx, ly, z0 + 242.0, z0 + 296.0, 145.0)
    f.ell("umb_finial", "black", lx, ly, z0 + 300.0, 5.0, 5.0, 5.0)
    bump("umbrellas")


def side_table(f, lx, ly, z0):
    f.cyl("side_top", "table_top", lx, ly, z0 + 52.0, z0 + 56.0, 30.0)
    f.cyl("side_stem", "black", lx, ly, z0 + 3.0, z0 + 52.0, 3.0)
    f.cyl("side_foot", "black", lx, ly, z0, z0 + 4.0, 20.0)
    f.cyl("side_glass", "glass", lx + 9.0, ly - 6.0, z0 + 56.0, z0 + 68.0, 3.5)
    bump("side tables")


def bar_stool(f, lx, ly, z0, seat_h=70.0):
    f.cyl("barstool_seat", "dark_metal", lx, ly, z0 + seat_h - 8.0, z0 + seat_h, 26.0)
    f.cyl("barstool_stem", "steel", lx, ly, z0 + 4.0, z0 + seat_h - 8.0, 4.0)
    f.cyl("barstool_foot", "black", lx, ly, z0, z0 + 4.0, 18.0)
    bump("bar stools")


def floating_tube(f, lx, ly, zc, mk, yaw0=0.0):
    """An inflatable ring: ten squashed spheres round a ring, sunk so its belly sits in the water."""
    for k in range(10):
        a = yaw0 + k * 36.0 + 18.0
        cx, cy = rel(lx, ly, a, 60.0, 0.0)
        f.ell("tube", mk, cx, cy, zc, 36.0, 34.0, 22.0, yaw=a)
    bump("floating tubes")


def festoon(b, p0, p1, sag=55.0, step=270.0):
    """A sagging festoon wire with warm bulbs between two world points (hangs above head height)."""
    ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        pts.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
                    p0[2] + (p1[2] - p0[2]) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        hl = math.hypot(c[0] - a[0], c[1] - a[1])
        if hl < 0.5:
            continue
        b.box("festoon_wire", "black", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, c[2] - a[2]), 1.4, 1.4, math.degrees(math.atan2(c[1] - a[1], c[0] - a[0])),
              -math.degrees(math.atan2(c[2] - a[2], hl)), 0.0)
    for p in pts[1:-1]:
        b.cyl("festoon_drop", "black", p[0], p[1], p[2] - 6.0, 6.0, 1.6)
        b.ell("festoon_bulb", "bulb", p[0], p[1], p[2] - 10.0, 4.2, 4.2, 5.8, yaw=0.0)
    bump("festoon spans")


def lantern_post(f, lx, ly, z0):
    f.cyl("lantern_base", "black", lx, ly, z0, z0 + 6.0, 14.0)
    f.cyl("lantern_pole", "black", lx, ly, z0 + 6.0, z0 + 168.0, 3.0)
    f.ell("lantern_globe", "bulb", lx, ly, z0 + 178.0, 11.0, 11.0, 12.0)
    f.cone("lantern_cap", "black", lx, ly, z0 + 186.0, z0 + 200.0, 17.0)
    bump("lanterns")


def entrance_sign(f, name, lx, ly):
    """A lit entrance name sign on two stone posts, board facing site-local +ly (the
    street side): dark board with a brass cap, lettering on both faces 5 cm in front
    of each face (never inside the board)."""
    size = 34.0
    width = min(1200.0, max(520.0, len(name) * size * 0.74 + 120.0))
    for sgn in (-1.0, 1.0):
        f.box("sign_post", "stone_white", lx + sgn * (width / 2.0 - 20.0), ly, 0.5, 225.0, 17.0, 17.0)
    f.box("sign_board", "dark_metal", lx, ly, 150.0, 235.0, width, 14.0)
    f.box("sign_cap", "brass", lx, ly, 235.0, 241.0, width + 6.0, 20.0)
    f.text("sign_text", name, lx, ly + 12.0, 192.0, size, (255, 238, 205), yaw=90.0)
    f.text("sign_text_b", name, lx, ly - 12.0, 192.0, size, (255, 238, 205), yaw=-90.0)
    bump("entrance signs")


# ------------------------------------------------------------------ lagoon and wings
def build_lagoon(f, clear, s, rng):
    """The courtyard lagoon: bed, open water, rim walls and coping, a sand beach sloping
    in at one end, an entry stair, a swim ladder, underwater glows, floating rings and a
    little bridging jetty. Interior dimensions come from the footprint."""
    w, d = s["w"], s["d"]
    lw = w - 2.0 * (WING_D + 700.0)                 # lagoon width between the wing fronts and planting
    ld = d - 2200.0
    if lw < 1400.0 or ld < 1400.0:
        lw, ld = max(1400.0, lw), max(1400.0, ld)
    # the lagoon sits a little toward the street end, the beach at the -x end
    lx0, ly0 = -lw / 2.0 + 200.0, 240.0
    # bed under the whole lagoon, a touch wider than the water (carries the walls)
    f.box("lagoon_bed", "basin_floor", lx0, ly0, DECK_TOP, BED_TOP, lw + 2.0 * WALL, ld + 2.0 * WALL)
    for _ in range(9):                              # darker wet patches on the bed, under the water
        px = lx0 + rng.uniform(-lw / 2.0 + 250.0, lw / 2.0 - 250.0)
        py = ly0 + rng.uniform(-ld / 2.0 + 250.0, ld / 2.0 - 250.0)
        f.ell("lagoon_patch", "sand_wet", px, py, BED_TOP + 1.0,
              rng.uniform(60.0, 150.0), rng.uniform(50.0, 110.0), 3.0, yaw=rng.uniform(0.0, 180.0))
    # rim walls (x runs full length, y runs butt between them) and open water inside
    f.box("lagoon_wall", "basin_wall", lx0 - lw / 2.0 + WALL / 2.0, ly0, DECK_TOP, WALL_TOP, WALL, ld)
    f.box("lagoon_wall", "basin_wall", lx0 + lw / 2.0 - WALL / 2.0, ly0, DECK_TOP, WALL_TOP, WALL, ld)
    f.box("lagoon_wall", "basin_wall", lx0, ly0 - ld / 2.0 + WALL / 2.0, DECK_TOP, WALL_TOP, lw - 2.0 * WALL, WALL)
    f.box("lagoon_wall", "basin_wall", lx0, ly0 + ld / 2.0 - WALL / 2.0, DECK_TOP, WALL_TOP, lw - 2.0 * WALL, WALL)
    f.box("lagoon_water", "pool_water", lx0, ly0, BED_TOP, WATER_TOP, lw - 2.0 * WALL, ld - 2.0 * WALL)
    # coping ring proud of the walls (x runs cover the corners, y runs butt between them)
    cop_w = 64.0
    for sgn in (-1.0, 1.0):
        f.box("lagoon_coping", "coping", lx0 + sgn * (lw / 2.0 - WALL / 2.0), ly0,
              WALL_TOP, COPING_TOP, cop_w, ld + 2.0 * cop_w)
        f.box("lagoon_coping", "coping", lx0, ly0 + sgn * (ld / 2.0 - WALL / 2.0),
              WALL_TOP, COPING_TOP, lw - WALL - cop_w, cop_w)
    # sand beach sloping in at the -x end: three sand steps down into the water, a wet band
    # on the top step and foam strips where the lowest step meets the water
    beach_x = lx0 - lw / 2.0 + WALL + 700.0
    for k, top in enumerate((BEACH_TOP, BEACH_TOP - 40.0, BEACH_TOP - 80.0)):
        f.box("beach_step", "sand", beach_x, ly0 - ld / 2.0 + WALL + 240.0 + k * 220.0, BED_TOP, top,
              1400.0 - k * 120.0, 220.0)
    f.box("beach_wet", "sand_wet", beach_x, ly0 - ld / 2.0 + WALL + 240.0, BEACH_TOP, BEACH_TOP + 2.0,
          1360.0, 190.0)
    for i in range(4):
        bx = beach_x - 560.0 + i * 373.0 + rng.uniform(-25.0, 25.0)
        f.box("beach_foam", "white_panel", bx, ly0 - ld / 2.0 + WALL + 660.0 + rng.uniform(-12.0, 12.0),
              WATER_TOP, WATER_TOP + 3.0, 190.0, 22.0, yaw=rng.uniform(-8.0, 8.0))
    # entry stair over the +x end wall at the terrace: coping treads down from the terrace
    # into the water, a landing sill
    ex = lx0 + lw / 2.0
    ey = ly0 + ld / 2.0 - 420.0
    for k, top in enumerate((TERRACE_TOP, TERRACE_TOP - 45.0)):
        f.box("entry_step", "coping", ex + 120.0 - k * 48.0, ey, BED_TOP, top, 48.0, 320.0)
    f.box("entry_sill", "basin_floor", ex, ey, BED_TOP, TERRACE_TOP - 90.0, 120.0, 320.0)
    for sgn in (-1.0, 1.0):
        f.box("entry_cheek", "plinth", ex + 60.0, ey + sgn * 175.0, DECK_TOP, TERRACE_TOP, 160.0, 24.0)
    # swim ladder just inside the wall off the beach side
    for sy in (-60.0, 60.0):
        f.cyl("lagoon_ladder", "steel", lx0 - lw / 2.0 + WALL + 26.0, ly0 + ld / 2.0 - 420.0 + sy,
              BED_TOP, WALL_TOP + 60.0, 4.0)
    for z in (BED_TOP + 20.0, BED_TOP + 50.0, WALL_TOP - 10.0):
        f.rod("lagoon_rung", "steel", lx0 - lw / 2.0 + WALL + 26.0, ly0 + ld / 2.0 - 420.0, z, 120.0, 3.0,
              pitch=0.0, roll=90.0)
    # underwater glow lights round the water edge
    for (gx, gy) in ((lx0 - lw / 2.0 + 200.0, ly0 - ld / 2.0 + 200.0),
                     (lx0 - lw / 2.0 + 200.0, ly0 + ld / 2.0 - 200.0),
                     (lx0 + lw / 2.0 - 200.0, ly0 - ld / 2.0 + 200.0),
                     (lx0 + lw / 2.0 - 200.0, ly0 + ld / 2.0 - 200.0),
                     (lx0, ly0)):
        f.cyl("lagoon_glow", "glow", gx, gy, BED_TOP, BED_TOP + 4.0, 9.0)
    # floating rings, clear of the beach and the entry stair
    for j, (rx, ry) in enumerate(((lx0 - 400.0, ly0 - 300.0), (lx0 + 500.0, ly0 + 250.0))):
        floating_tube(f, rx, ry, WATER_TOP - 4.0, TUBES[j % len(TUBES)], yaw0=(j * 71.0) % 360.0)
    # a little bridging jetty over the water at the +y side, on two posts
    jx = lx0 + 200.0
    for px in (jx - 220.0, jx + 220.0):
        f.cyl("jetty_post", "steel", px, ly0 + 100.0, BED_TOP, WATER_TOP + 90.0, 8.0)
    f.box("jetty_deck", "deck", jx, ly0 + 100.0, WATER_TOP + 80.0, WATER_TOP + 90.0, 520.0, 170.0)
    for px in (jx - 220.0, jx + 220.0):
        for sy in (-70.0, 70.0):
            f.box("jetty_rail_post", "steel", px, ly0 + 100.0 + sy, WATER_TOP + 90.0, WATER_TOP + 180.0, 5.0, 5.0)
    f.box("jetty_rail", "steel", jx, ly0 + 30.0, WATER_TOP + 174.0, WATER_TOP + 180.0, 440.0, 5.0)
    bump("lagoons")


def window_band(f, lx0, lx1, ly, z0, z1, mk_glass="glass", mk_frame="dark_metal"):
    """A run of letterbox windows along local x at ly: glass panes between black frames."""
    n = max(1, int((lx1 - lx0) // 220.0))
    span = (lx1 - lx0) / n
    for k in range(n):
        cx = lx0 + span * (k + 0.5)
        f.box("win_glass", mk_glass, cx, ly, z0, z1, span - 24.0, 4.0)
        f.box("win_frame", mk_frame, cx - span / 2.0 + 6.0, ly, z0, z1, 12.0, 10.0)
        f.box("win_frame", mk_frame, cx + span / 2.0 - 6.0, ly, z0, z1, 12.0, 10.0)
        f.box("win_sill", mk_frame, cx, ly + 4.0, z0 - 6.0, z0, span - 16.0, 12.0)


def build_wing(f, clear, s, rng, lx_c, ly_c, length, yaw, idx):
    """One three-storey apartment wing: glass colonnade at ground level opening onto the
    pool terrace, two upper floors with balcony bands and letterbox windows, a flat roof
    with a parapet and a rooftop lounge. length runs along local x of the wing frame."""
    wf = f.sub(lx_c, ly_c, yaw)
    depth = WING_D
    total_h = FLOOR_H * 3.0
    # ground floor: floor slab, interior, colonnade of glass bays with mullions and a
    # recessed lit lobby panel behind
    wf.box("wing_floor", "interior_floor", 0.0, 0.0, DECK_TOP, TERRACE_TOP, length, depth)
    wf.box("wing_int_panel", "int_lobby", 0.0, -depth / 2.0 + 40.0, TERRACE_TOP, TERRACE_TOP + FLOOR_H - 30.0,
           length - 120.0, 8.0)
    nbay = max(3, int(length // 400.0))
    span = length / nbay
    for k in range(nbay):
        cx = -length / 2.0 + span * (k + 0.5)
        wf.box("wing_glass", "glass", cx, depth / 2.0 - 6.0, TERRACE_TOP + 10.0, TERRACE_TOP + FLOOR_H - 40.0,
               span - 26.0, 4.0)
        wf.box("wing_mullion", "dark_metal", cx - span / 2.0 + 8.0, depth / 2.0 - 6.0, TERRACE_TOP,
               TERRACE_TOP + FLOOR_H - 30.0, 16.0, 12.0)
        if k == nbay // 2:                       # a door handle on the middle bay
            for hx in (-14.0, 14.0):
                wf.box("wing_handle", "steel", cx + hx, depth / 2.0 + 2.0, TERRACE_TOP + 150.0,
                       TERRACE_TOP + 195.0, 5.0, 5.0)
    wf.box("wing_lintel", "stone_cream", 0.0, depth / 2.0 - 6.0, TERRACE_TOP + FLOOR_H - 40.0,
           TERRACE_TOP + FLOOR_H - 10.0, length, 22.0)
    # upper floors: solid white render wall, balcony band, windows
    for fl in (1, 2):
        z0 = TERRACE_TOP + fl * FLOOR_H
        wf.box("wing_wall", "stone_white", 0.0, 0.0, z0 - 10.0, z0 + FLOOR_H, length, depth)
        wf.box("wing_balcony", "stone_cream", 0.0, depth / 2.0 + 40.0, z0 + 10.0, z0 + 34.0, length - 60.0, 96.0)
        wf.box("wing_balcony_rail", "glass", 0.0, depth / 2.0 + 82.0, z0 + 34.0, z0 + 130.0, length - 80.0, 6.0)
        wf.box("wing_balcony_rail_top", "dark_metal", 0.0, depth / 2.0 + 82.0, z0 + 130.0, z0 + 138.0,
               length - 80.0, 10.0)
        window_band(wf, -length / 2.0 + 80.0, length / 2.0 - 80.0, depth / 2.0 + 4.0,
                    z0 + 90.0, z0 + FLOOR_H - 70.0)
        # a dark reveal line between floors
        wf.box("wing_floor_line", "dark_metal", 0.0, depth / 2.0 + 2.0, z0 - 10.0, z0, length, 8.0)
    # flat roof: slab, dark fascia, parapet and a rooftop lounge
    roof_z = TERRACE_TOP + total_h
    wf.box("wing_roof", "stone_white", 0.0, 0.0, roof_z, roof_z + 20.0, length + 40.0, depth + 120.0)
    wf.box("wing_fascia", "dark_metal", 0.0, depth / 2.0 + 50.0, roof_z - 14.0, roof_z, length + 40.0, 14.0)
    for sgn in (-1.0, 1.0):
        wf.box("wing_parapet", "stone_cream", 0.0, sgn * (depth / 2.0 + 50.0), roof_z + 20.0, roof_z + 90.0,
               length + 40.0, 20.0)
    wf.box("wing_parapet", "stone_cream", -length / 2.0 - 10.0, 0.0, roof_z + 20.0, roof_z + 90.0, 20.0, depth + 120.0)
    wf.box("wing_parapet", "stone_cream", length / 2.0 + 10.0, 0.0, roof_z + 20.0, roof_z + 90.0, 20.0, depth + 120.0)
    # rooftop lounge: loungers, an umbrella, planters, festoon between two poles
    for j, lx in enumerate((-length / 4.0, length / 4.0)):
        lounger(wf, lx, 0.0, roof_z + 20.0, 90.0, CUSHIONS[(idx + j) % len(CUSHIONS)])
    umbrella(wf, 0.0, 0.0, roof_z + 20.0)
    planter(wf, -length / 2.0 + 120.0, -depth / 4.0, 90.0, 200.0, 90.0, z0=roof_z + 20.0)
    planter(wf, length / 2.0 - 120.0, -depth / 4.0, 90.0, 200.0, 90.0, z0=roof_z + 20.0)
    pole_a = wf.at3(-length / 2.0 + 90.0, depth / 2.0 - 30.0, roof_z + 320.0)
    pole_b = wf.at3(length / 2.0 - 90.0, depth / 2.0 - 30.0, roof_z + 320.0)
    for p in (pole_a, pole_b):
        wf.cyl("roof_pole", "black", 0.0, 0.0, roof_z + 20.0, roof_z + 330.0, 3.0) if False else None
    for lx in (-length / 2.0 + 90.0, length / 2.0 - 90.0):
        wf.cyl("roof_pole", "black", lx, depth / 2.0 - 30.0, roof_z + 20.0, roof_z + 330.0, 3.0)
    festoon(wf.b, pole_a, pole_b, sag=50.0)
    bump("apartment wings")


def build_bar(f, rng, lx, ly, yaw):
    """A swim-up pool bar at the terrace edge: a stone counter rising out of the water, a
    back bar with shelves and bottles, a canopy on posts and stools in the water."""
    bf = f.sub(lx, ly, yaw)
    bf.box("bar_counter", "stone_white", 0.0, 0.0, BED_TOP, WATER_TOP + 60.0, 900.0, 120.0)
    bf.box("bar_top", "table_top", 0.0, 0.0, WATER_TOP + 60.0, WATER_TOP + 68.0, 960.0, 150.0)
    bf.box("bar_back", "stone_cream", 0.0, -240.0, BED_TOP, WATER_TOP + 40.0, 900.0, 100.0)
    bf.box("bar_back_top", "table_top", 0.0, -240.0, WATER_TOP + 40.0, WATER_TOP + 48.0, 960.0, 130.0)
    for k, z in enumerate((WATER_TOP + 90.0, WATER_TOP + 150.0)):
        bf.box("bar_shelf", "dark_metal", 0.0, -236.0, z, z + 4.0, 820.0, 60.0)
        for i in range(7):
            mk = ("tube_teal", "tube_coral", "tube_sun", "tube_navy")[i % 4]
            bf.cyl("bar_bottle", mk, -330.0 + i * 110.0, -236.0, z + 4.0, z + 44.0, 9.0)
    for px in (-380.0, 380.0):
        bf.cyl("bar_post", "steel", px, -260.0, BED_TOP, WATER_TOP + 320.0, 5.0)
    bf.box("bar_canopy", "awning_cream", 0.0, -120.0, WATER_TOP + 320.0, WATER_TOP + 332.0, 980.0, 420.0)
    bf.box("bar_canopy_fascia", "dark_metal", 0.0, 80.0, WATER_TOP + 300.0, WATER_TOP + 320.0, 980.0, 12.0)
    for i in range(4):
        bar_stool(bf, -300.0 + i * 200.0, 160.0, BED_TOP - 60.0)
    bf.light("bar_light", 0.0, 20.0, WATER_TOP + 250.0, 240.0, 650.0, rgb=(255, 190, 130))
    bump("pool bars")


def build_site(b, clear, s, rng, name):
    """One lagoon swim-up apartment cluster on its plinth: the courtyard lagoon, two
    L-shaped wings round it, the pool terrace, planting, loungers, a pool bar, a rooftop
    lounge per wing, the entrance sign and lights."""
    f = site_frame(b, s)
    w, d = s["w"], s["d"]
    plinth(f, s)
    # terrace and courtyard deck (terrace a step above the deck, butted edge to edge)
    f.box("terrace", "deck", 0.0, 0.0, 0.5, TERRACE_TOP, w, d)
    build_lagoon(f, clear, s, rng)
    # two L-shaped wings: a long wing along +y (facing the lagoon on its -x side), a long
    # wing along -y, and a short return wing closing the street end (+x). Each wing's
    # glass face looks into the courtyard.
    wing_len = (w - 2.0 * (WING_D + 500.0))
    wy = d / 2.0 - WING_D / 2.0 - 300.0
    # +y wing: glass faces -y (toward the lagoon): yaw 180 puts local +y toward -y
    build_wing(f, clear, s, rng, 0.0, wy, wing_len, 180.0, 0)
    # -y wing: glass faces +y
    build_wing(f, clear, s, rng, 0.0, -wy, wing_len, 0.0, 1)
    # return wing at the street end (+x), glass faces -x: yaw 90 puts local +y toward -x
    ret_len = d - 2.0 * (WING_D + 600.0)
    build_wing(f, clear, s, rng, w / 2.0 - WING_D / 2.0 - 200.0, 0.0, ret_len, 90.0, 2)
    # pool terrace loungers and umbrellas along the lagoon's long side
    for j, ly in enumerate((-d / 2.0 + 1300.0, d / 2.0 - 1300.0)):
        for k, lx in enumerate((-w / 2.0 + 1200.0, -w / 2.0 + 2200.0)):
            lounger(f, lx, ly, TERRACE_TOP, -90.0 if ly > 0 else 90.0, CUSHIONS[(j + k) % len(CUSHIONS)])
        umbrella(f, -w / 2.0 + 1700.0, ly, TERRACE_TOP)
    side_table(f, -w / 2.0 + 1700.0, -d / 2.0 + 1550.0, TERRACE_TOP)
    side_table(f, -w / 2.0 + 1700.0, d / 2.0 - 1550.0, TERRACE_TOP)
    # swim-up pool bar in a terrace corner by the lagoon's +x end
    build_bar(f, rng, w / 2.0 - WING_D - 900.0, -d / 2.0 + 1900.0, 180.0)
    # planting beds between the wings and the lagoon: palms, shrubs, flowers
    for j, ly in enumerate((-d / 2.0 + 900.0, d / 2.0 - 900.0)):
        for k in range(3):
            lx = -w / 2.0 + 1000.0 + k * 900.0
            palm(f, rng, lx, ly, TERRACE_TOP, rng.uniform(620.0, 760.0))
    planter(f, -w / 2.0 + 700.0, 0.0, 90.0, 1200.0, 130.0, z0=TERRACE_TOP)
    for j, ly in enumerate((-d / 2.0 + 700.0, d / 2.0 - 700.0)):
        for k in range(5):
            lx = -w / 2.0 + 600.0 + k * 700.0
            shrub(f, lx, ly, TERRACE_TOP, h=rng.uniform(80.0, 110.0), yaw=(lx * 3.0) % 360.0)
            if rng.random() < 0.5:
                f.ell("bed_flower", FLOWERS[k % 3], lx + 30.0, ly - 40.0, TERRACE_TOP + 105.0, 13.0, 11.0, 9.0)
    # lanterns at the terrace corners
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            lantern_post(f, sx * (w / 2.0 - 300.0), sy * (d / 2.0 - 300.0), TERRACE_TOP)
    # entrance: steps down to the street on the -y side, the name sign beside them, lights
    steps_down(f, clear, s, -1.0, 420.0, lx=-w / 2.0 + 900.0, what=f"{name} plinth steps")
    sign_ly = -d / 2.0 - RIM + 130.0
    entrance_sign(f, name, w / 2.0 - 1400.0, sign_ly)
    f.light("court_light", 0.0, 0.0, 420.0, 620.0, 1900.0, rgb=(200, 228, 255))
    f.light("terrace_light_w", -w / 2.0 + 900.0, 0.0, 330.0, 320.0, 1150.0)
    f.light("terrace_light_e", w / 2.0 - 900.0, 0.0, 330.0, 320.0, 1150.0)
    f.light("sign_light", w / 2.0 - 1400.0, sign_ly - 90.0, 240.0, 220.0, 750.0)
    SITES_BUILT.append(f"{name} on {s['block']} at ({s['cx']:.0f},{s['cy']:.0f}) yaw {s['yaw']:.0f} "
                       f"({w / 100:.0f} x {d / 100:.0f} m)")
    log(f"  lagoon swim-up apartments '{name}' on {s['block']} at ({s['cx']:.0f},{s['cy']:.0f}) "
        f"yaw {s['yaw']:.0f} ({w / 100:.0f} x {d / 100:.0f} m)")


def build_place(b, clear, blocks, names, kind):
    """Find and build one lagoon swim-up cluster in this district into batch b (its own
    Batch first, merged on success). Sizes fall back in steps; every failed search is
    logged by find_site. A builder that fails leaves its spot claimed, so the next
    cluster does not retry the same ground, and its partial counts are rolled back.
    Returns "built", "nospace" (every size searched, nothing fit) or "error"."""
    sizes = [(6200.0, 4000.0), (5600.0, 3800.0), (5000.0, 3400.0)]
    for (w, d) in sizes:
        s = find_site(clear, gen_spots(blocks, w, d), w, d, CHECK_H,
                      f"lagoon swim-up {kind} {w / 100:.0f} x {d / 100:.0f} m", 300.0, 120)
        if s is None:
            continue
        local = Batch()
        rng = random.Random(OP.seed(f"par_lagoon_swim_up_suites-{s['block']}-{s['cx']:.0f}-{s['cy']:.0f}"))
        nm = names.pop() if names else "The Lagoon Court Apartments"
        snap = dict(COUNT)
        built_before = len(SITES_BUILT)
        try:
            build_site(local, clear, s, rng, nm)
            claim_site(clear, s)
        except Exception as e:  # noqa: BLE001
            COUNT.clear()
            COUNT.update(snap)
            del SITES_BUILT[built_before:]
            log(f"FAILED lagoon swim-up '{nm}' on {s['block']}: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"lagoon swim-up {kind} '{nm}' (error)")
            clear.claim(*rect_bounds(s["cx"], s["cy"], s["w"] + 2 * RIM, s["d"] + 2 * RIM, s["yaw"]),
                        s["mn"] - PLINTH_BELOW, s["base"] + s["h"])
            return "error"
        b.merge(local)
        return "built"
    SKIPPED.append(f"lagoon swim-up {kind} (no clear spot)")
    return "nospace"


def write_log():
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


def run():
    load_materials()            # before anything is destroyed: a missing material stops the run with the old build intact
    load_meshes()               # likewise: a missing kit mesh only loses its upgrade (built fallback), never the build
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    for (kind, names, count) in PLAN:
        try:
            blocks = DP.theme_blocks(kind)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED listing {kind} blocks: {e}")
            SKIPPED.append(f"lagoon swim-up {kind} (no blocks)")
            continue
        log(f"district {kind}: blocks {', '.join(blocks)}")
        pool_names = list(names)
        random.Random(OP.seed("par_lagoon_swim_up_suites-names-" + kind)).shuffle(pool_names)
        for _ in range(count):
            try:
                got = build_place(batch, clear, blocks, pool_names, kind)
            except Exception as e:  # noqa: BLE001
                log(f"FAILED searching for lagoon swim-up in {kind}: {e}\n{traceback.format_exc()[-1500:]}")
                SKIPPED.append(f"lagoon swim-up {kind} (search error)")
                got = "error"
            if got == "nospace":
                log(f"no clear spot for another lagoon swim-up in {kind} (see skip lines above); "
                    f"stopping this district rather than re-searching the same ground")
                break
            if got == "error":
                log(f"a lagoon swim-up cluster failed in {kind} (see above); trying the next on other ground")
    batch.flush()
    log("built sites: " + ("; ".join(SITES_BUILT) if SITES_BUILT else "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-2000:]}")
try:
    write_log()
except Exception:  # noqa: BLE001
    pass
