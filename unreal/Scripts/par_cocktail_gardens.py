"""par_cocktail_gardens: garden cocktail bars in the park edges (SWARM.md job 590 of the office swarm).

SWARM.md job table, row 590, word for word:
"| 590 | `par_cocktail_gardens` | Garden cocktail bars in the park edges: a glasshouse bar, hedged lawn
rooms with lounge sets, fairy lights in the trees, a fountain | `pcgdx_` | `City/Paradise/CocktailGardens`
|  | open |"

Governing text (SWARM.md, "More utopia (573-592, Dec 13): add-only"): additions only, your own prefix and
folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, and where that finds
nothing usable, skip the spot and log it. Invented names, no people, no real brands, no browns on
furniture, never Ryan's tower, never inside another job's footprint, clear of every earlier hangout and
paradise job's pieces. Every RULES.md pass holds. No final pass. The "City build-out" and "Outside
cleanup" rules also govern: whites, greys, glass, dark metal, real proportions, no browns.

What it builds (label prefix pcgdx_, folder City/Paradise/CocktailGardens; existing materials, kit meshes
and engine shapes only, instanced one actor per part, no new assets, nothing hidden, nothing removed
except its own prefix):
- Up to three garden cocktail bars, at most one per park-rich district, tried in order: gardens (ring 2),
  wellness, campus, lakeside, estates. Each site is a 42 x 30 m garden on one block, placed on its park
  edge: candidate centres are the block centre and the four edge-centred spots (the site always stays at
  least 15 m, `outskirts_plan.EDGE_KEEP`, inside the block line, so never on a street, sidewalk or
  crossing), tried in a seeded order per block. A candidate must stand on dry traced land varying at most
  200 cm (16-point sample, never water, never the River Walk keep-out) and pass `Clearance.is_clear` over
  the whole site and its full height (fairy-light trees included), then the site is claimed. A district
  with no fitting spot logs that and moves on; a site that fails while building is skipped whole, never
  half-built.
- Each site stands on a stone plinth from under the lowest traced ground: a paved entrance path and
  fountain court (individual paver tiles with real joints), two hedged lawn rooms opening off the court
  (clipped hedges on three sides, a fire-pit lounge set in the west room, umbrella dining sets in the
  east room, topiary planters and flower beds), a two-course stone fountain with tiered bowl, still jets
  and foam, and a glasshouse cocktail bar on the north side: black-steel posts and slim mullions, full
  glass walls (double glass doors in the south face, never a solid panel over the glass), a flat
  overhanging roof with skylight strips, a bar counter with brass footrail and stools, a back bar with
  two lit bottle shelves, cocktail tables, pendant lanterns and planted corners inside. Six garden trees
  planted round the site carry fairy lights: festoon strings span between the trees and the court
  festoon poles, with warm bulbs in the crowns. Benches face the fountain, bollard
  and lamp-post lights mark the path, and each garden has a lit entrance sign and a lit glasshouse name
  (invented names). Point lights cast no shadows and are capped at 12 for the whole job; the rest of the
  night glow is emissive. No people, no real brands, no browns.

Photoreal pass (SWARM.md job 627, a different AI family from the author; edits this script in place, same
prefix, folder and placements): real kit meshes where the project has one - ParkX leaf-card clusters
(SM_ParkX_LeafA/B) stand in for every tree crown, hedge top, topiary ball, bed shrub and glasshouse
shrub, benches are ParkX slat/bar meshes on steel frames, and the garden trees use the ParkX flare and
tapered trunk meshes. The glasshouse gets a warm interior ceiling cove and downlights behind the glass
(lit glass at night), the bar and tables get edge profiles and thicker tops, the parasols get ribs and a
scalloped canopy, and bark is pale grey instead of brown. Bug fixes in the same pass: the skylight
strips were sunk into the roof slab, the under-fascia glow strip was embedded in the fascia, and the
tree uplight was a solid disc cutting through the trunk flare. Placement fixes, each logged at run
time: the north flower bed overlapped the glasshouse slab (moved 36 cm north and narrowed 10 cm), the
east room's north dining set ran through the hedge (moved 160 cm south), a corner topiary overlapped the
court tiles (moved 30 cm out), and the two mid fairy-light trees moved 2 m outward so no long festoon
span can clip the glasshouse roof. The perimeter kerb now rings the true site edge with a 360 cm
entrance gap, so it no longer runs through the entrance paving or the lawn-room hedges.

Run in the live editor (PC session only):
    py "Scripts/par_cocktail_gardens.py"
Log: par_cocktail_gardens.txt next to this script. Safe to re-run: it destroys every pcgdx_ actor first
(after every reused asset path has been loaded and engine meshes checked, so a missing asset stops the
run before anything is destroyed) and then rebuilds the same gardens on the same blocks.
Model: Muse Ember 1.1 Free
Photoreal pass (job 627): SubQ Savant 1.4 Free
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

P = "pcgdx_"
FOLDER = "City/Paradise/CocktailGardens"

PD = "/Game/Bay/ParkDetail/"
BAY = "/Game/Bay/"
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
SFMI = "/Game/City/Storefronts/MI/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
# Existing materials only, first choice first. Every path was checked against unreal/Content/ on this branch.
MATS = {
    "grass": [PD + "MI_ParkX_Grass"],
    "pave": [PD + "MI_ParkX_Pave", LX + "M_Lifex_PaverField"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "border": [LX + "M_Lifex_PaverBorder", PD + "MI_ParkX_Border"],
    "stone": [PLZ + "M_PLZ_Stone", RB + "M_RB_PathGranite"],
    "stonedark": [PLZ + "M_PLZ_StoneDark", PLZ + "M_PLZ_Black"],
    "palestone": [SFMI + "MI_SF_PaleStone", PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "darkmetal": [SFMI + "MI_SF_BlackMetal", PLZ + "M_PLZ_DarkMetal"],
    "brass": [SFMI + "MI_SF_BrassGold"],
    "glass": [SFMI + "MI_SF_Glass", SF + "M_SF_Glass"],
    "water": [PLZ + "M_PLZ_Water", BAY + "M_Bay_Water"],
    "jet": [PLZ + "M_PLZ_Jet", PLZ + "M_PLZ_Water"],
    "foam": [PLZ + "M_PLZ_White"],
    "glow": [SG + "M_SGN_GlowWarm"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "lantern": [RB + "M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "shelfglow": [LX + "M_Lifex_ShelfGlow", SG + "M_SGN_GlowWarm"],
    "bottle": [SF + "M_SF_Bottle", SFMI + "MI_SF_Glass"],
    "wire": [LX + "M_Lifex_Wire"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": [PD + "MI_ParkX_Leaf_lime", PD + "MI_ParkX_Leaf_plane"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_b", PD + "MI_ParkX_Leaf_shrub_a"],
    "hedgecore": [PD + "M_ParkX_HedgeCore", PD + "MI_ParkX_Leaf_shrub_b"],
    "shrub_a": [PD + "MI_ParkX_Leaf_shrub_a"],
    "bloom": [PD + "M_ParkX_Bloom"],
    "flowerwhite": [LX + "M_Lifex_FlowerWhite"],
    "flowergold": [LX + "M_Lifex_FlowerGold"],
    "flowerred": [LX + "M_Lifex_FlowerRed"],
    "bark": [PD + "MI_ParkX_BarkPale", PD + "M_ParkX_Bark", PLZ + "M_PLZ_Shrub"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "cushion_sage": [LX + "M_Lifex_UmbSage"],
    "cushion_cream": [LX + "M_Lifex_UmbCream"],
    "cushion_navy": [LX + "M_Lifex_UmbNavy"],
    "bench_slat": [PD + "M_ParkX_BenchSlat", PLZ + "M_PLZ_Concrete"],
    "bench_metal": [PD + "M_ParkX_BlackMetal", LX + "M_Lifex_Black"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

# Existing kit meshes (all under unreal/Content on this branch). Their bounds are read at run time so
# each one is scaled to the piece it replaces; when a mesh is missing the engine shape is used instead.
MESHES = {
    "leaf_a": PD + "SM_ParkX_LeafA",          # crossed leaf cards in a ~1 m ball, centred
    "leaf_b": PD + "SM_ParkX_LeafB",
    "slat_seat": PD + "SM_ParkX_SlatSeat",    # 180 long (y) x 9 deep (x) x 4 thick (z), centred
    "slat_back": PD + "SM_ParkX_SlatBack",    # 180 long (y) x 3 deep (x) x 8 tall (z), centred
    "bar": PD + "SM_ParkX_Bar",               # 100 cm chamfered bar, centred
    "tree_flare": PD + "SM_ParkX_Flare",      # root flare, z axis, 100 cm tall at scale 1
    "tree_trunk": PD + "SM_ParkX_Trunk",      # tapered trunk, z axis
}
MESH_BOUNDS = {}          # mesh key -> (bounds size, bounds centre) at scale 1
LEAF_MESH = {"leaf": "leaf_a", "leaf2": "leaf_b", "shrub": "leaf_a", "shrub_a": "leaf_b"}

GARDEN_NAMES = ["FERN FOUNTAIN GARDEN", "MOONLIT ORANGERY GARDEN", "THE TOPIARY LAWN"]
BAR_NAMES = ["THE GLASSHOUSE BAR", "ORANGERY COCKTAIL BAR", "BOTANICA BAR"]
DISTRICT_ORDER = ["gardens", "wellness", "campus", "lakeside", "estates"]
SITE_W, SITE_D = 4200.0, 3000.0        # one garden, 42 x 30 m
FLAT_TOL = 200.0                       # max traced ground spread under a site (cm)
WATER_TOL = 5.0
MAX_SITES = 3
MAX_LIGHTS = 12
SITE_TOP = 780.0                       # clearance ticket height over the plinth base (tallest tree)

LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0}
M = {}
_capped = [False]
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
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


def load_materials():
    """Existing materials only. A key with nothing loadable stops the run before anything is destroyed."""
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
    if not eal.does_asset_exist(TEXT_MAT):
        raise RuntimeError(f"required text material missing: {TEXT_MAT}")
    for key, path in MESHES.items():
        sm = unreal.load_asset(path) if eal.does_asset_exist(path) else None
        if sm is None:
            raise RuntimeError(f"required kit mesh missing: {key} {path}")
        try:
            bb = sm.get_bounding_box()
            MESH_BOUNDS[key] = ((bb.max.x - bb.min.x, bb.max.y - bb.min.y, bb.max.z - bb.min.z),
                                ((bb.max.x + bb.min.x) / 2.0, (bb.max.y + bb.min.y) / 2.0,
                                 (bb.max.z + bb.min.z) / 2.0))
        except Exception as e:  # noqa: BLE001
            log(f"mesh {key}: bounds not read ({e}); the engine-shape fallback is used")
    for path in (CUBE, CYL, SPHERE, CONE):
        if unreal.load_asset(path) is None:
            raise RuntimeError(f"missing engine mesh (should be on main): {path}")
    log(f"materials: {len(M)} existing materials and {len(MESHES)} kit meshes loaded, none created")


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
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glow", "bulb", "glass", "jet", "foam", "wire", "bloom", "flower", "lantern", "shelf", "water")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A site builds into its own Batch, merged only
    when the whole site succeeds.

    NOTE: box/cyl/ell/cone take centre positions and full sizes (engine-centred 100 cm shapes),
    while Frame.box/cyl take bottom/top heights above the frame. They must not be mixed up.
    """

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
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

    def cone(self, label, mk, x, y, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, zc, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, zc, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, key, x, y, z, yaw, scale, sy=None, sz=None, mk=None):
        sy = scale if sy is None else sy
        sz = scale if sz is None else sz
        self._put(label, MESHES[key], mk, xform(x, y, z, yaw, 0.0, 0.0, scale, sy, sz))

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
            ism_actor(f"{label}_{mk or 'mesh'}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      M[mk] if mk else None, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


_text_mat = [None, False]   # (asset, tried): loaded once, then reused for every sign


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (0 faces +x, -90 faces -y)."""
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
        if not _capped[0]:
            _capped[0] = True
            log(f"  light cap reached ({MAX_LIGHTS}): the rest of the lights are emissive only")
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


def leaf_mass(f, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
    """A foliage mass: the real ParkX leaf-card cluster scaled to the ellipsoid it replaces (same
    centre and size), or the ellipsoid itself when the mesh bounds could not be read."""
    key = LEAF_MESH.get(mk)
    if key is not None and key in MESH_BOUNDS:
        size, centre = MESH_BOUNDS[key]
        if min(size) > 1.0:
            sx, sy, sz = 2.0 * rx / size[0], 2.0 * ry / size[1], 2.0 * rz / size[2]
            x, y = f.world(lx, ly)
            r = math.radians(f.yaw + yaw)
            ox, oy = centre[0] * sx, centre[1] * sy
            f.b.mesh(label, key, x - (math.cos(r) * ox - math.sin(r) * oy),
                     y - (math.sin(r) * ox + math.cos(r) * oy), f.oz + zc - centre[2] * sz,
                     f.yaw + yaw, sx, sy=sy, sz=sz, mk=mk)
            return
    f.ell(label, mk, lx, ly, zc, rx, ry, rz, yaw=yaw)


def mesh_column(f, label, key, mk, lx, ly, z0, z1, r):
    """A vertical kit mesh fitted to a cylinder (bottom z0, top z1, radius r), or that cylinder."""
    if key in MESH_BOUNDS:
        size, centre = MESH_BOUNDS[key]
        if min(size) > 1.0:
            sx = sy = 2.0 * r / size[0]
            sz = (z1 - z0) / size[2]
            x, y = f.world(lx, ly)
            zc = f.oz + z0 - (centre[2] - size[2] / 2.0) * sz
            f.b.mesh(label, key, x, y, zc, f.yaw, sx, sy=sy, sz=sz, mk=mk)
            return
    f.cyl(label, mk, lx, ly, z0, z1, r)


class Frame:
    """A local frame: lx forward (+x at yaw 0), ly left (+y at yaw 0), z up from oz.
    box()/cyl() take bottom/top heights above the frame; boxc()/ell() take a centre height."""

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

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def cone(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw, pitch, roll)

    def mesh(self, label, key, lx, ly, z, yaw, scale, sy=None, sz=None, mk=None):
        x, y = self.world(lx, ly)
        self.b.mesh(label, key, x, y, self.oz + z, self.yaw + yaw, scale, sy=sy, sz=sz, mk=mk)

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
def tile_rect(f, x0, x1, y0, y1, mk="pave", tile=220.0, z0=0.5, z1=6.5):
    """Individual paver tiles with 3 cm joints, butted edge to edge over a rectangle (local coords)."""
    w, d = x1 - x0, y1 - y0
    nx = max(1, int(round(w / tile)))
    ny = max(1, int(round(d / tile)))
    tx, ty = w / nx, d / ny
    for i in range(nx):
        for j in range(ny):
            f.box("paver", mk, x0 + tx * (i + 0.5), y0 + ty * (j + 0.5), z0, z1, tx - 3.0, ty - 3.0)
    bump("paver tiles", nx * ny)


def hedge_run(f, lx, ly, z0, length, yaw=0.0, height=95.0, width=70.0):
    """A clipped hedge along local x of its turn: solid body, rounded top row and end caps.
    z0 is the surface height above f's origin; the body is buried 5 cm into that surface."""
    hf = f.sub(lx, ly, yaw, z0)
    hf.box("hedge_body", "hedgecore", 0.0, 0.0, -5.0, height, length, width)
    n = max(2, int((length - 60.0) / 55.0) + 1)
    for i in range(n):
        u = -length / 2.0 + 30.0 + (length - 60.0) * i / max(1, n - 1)
        leaf_mass(hf, "hedge_top", "shrub", u, 0.0, height, 30.0, width * 0.58, width * 0.30)
    for u in (-length / 2.0 + 6.0, length / 2.0 - 6.0):
        leaf_mass(hf, "hedge_end", "shrub_a", u, 0.0, height * 0.72,
                  width * 0.42, width * 0.48, height * 0.34)
    bump("hedge runs")


def flower_bed(f, rng, lx, ly, z0, length, width, yaw=0.0):
    """A low stone-edged flower bed: curb, soil just under its top, shrubs and flower drifts."""
    bf = f.sub(lx, ly, yaw, z0)
    bf.box("bed_curb", "planter", 0.0, 0.0, -4.0, 38.0, length, width)
    bf.box("bed_soil", "soil", 0.0, 0.0, 28.0, 36.0, length - 16.0, width - 16.0)
    n = max(3, int(length / 60.0))
    for i in range(n):
        u = -length / 2.0 + 30.0 + (length - 60.0) * i / max(1, n - 1)
        leaf_mass(bf, "bed_shrub", "shrub_a", u, rng.uniform(-width * 0.18, width * 0.18),
                  52.0, 24.0, 22.0, 17.0)
        for _ in range(3):
            bf.ell("bed_flower", rng.choice(("flowerwhite", "flowerred", "flowergold", "bloom")),
                   u + rng.uniform(-17.0, 17.0), rng.uniform(-width * 0.26, width * 0.26),
                   rng.uniform(44.0, 54.0), 9.0, 8.0, 7.0)
    bump("flower beds")


def topiary(f, lx, ly, z0, kind=0):
    """A stone planter with a clipped topiary: a ball, a cone or a two-ball stack on a stem."""
    f.box("planter_base", "planter", lx, ly, z0 - 2.0, z0 + 12.0, 104.0, 104.0)
    f.box("planter_body", "planter", lx, ly, z0 + 12.0, z0 + 66.0, 84.0, 84.0)
    f.box("planter_lip", "planter", lx, ly, z0 + 66.0, z0 + 76.0, 96.0, 96.0)
    f.box("planter_soil", "soil", lx, ly, z0 + 70.0, z0 + 74.0, 76.0, 76.0)
    top = z0 + 74.0
    if kind == 0:
        f.cyl("topiary_stem", "bark", lx, ly, top - 4.0, top + 22.0, 4.0)
        leaf_mass(f, "topiary", "shrub_a", lx, ly, top + 62.0, 50.0, 50.0, 48.0)
    elif kind == 1:
        for k in range(4):
            rr = 44.0 * (1.0 - 0.18 * k)
            leaf_mass(f, "topiary", "shrub_a", lx, ly, top + 26.0 + k * 32.0, rr, rr, 26.0)
    else:
        f.cyl("topiary_stem", "bark", lx, ly, top - 4.0, top + 96.0, 3.5)
        leaf_mass(f, "topiary", "shrub_a", lx, ly, top + 38.0, 34.0, 34.0, 34.0)
        leaf_mass(f, "topiary", "shrub_a", lx, ly, top + 112.0, 26.0, 26.0, 26.0)
    bump("topiaries")


def garden_tree(f, rng, lx, ly, z0, h):
    """A garden tree for the fairy lights: flared tapered trunk, limbs, and a crown of many
    overlapping leaf masses (never one ball), with warm bulbs nestled in the crown."""
    mesh_column(f, "tree_flare", "tree_flare", "bark", lx, ly, z0 - 6.0, z0 + 30.0, 28.0)
    mesh_column(f, "tree_trunk", "tree_trunk", "bark", lx, ly, z0 + 24.0, z0 + h * 0.40, 17.0)
    mesh_column(f, "tree_trunk", "tree_trunk", "bark", lx, ly, z0 + h * 0.38, z0 + h * 0.60, 11.0)
    for k in range(4):
        a = k * 90.0 + rng.uniform(-18.0, 18.0)
        ln = h * rng.uniform(0.26, 0.36)
        dx, dy = rel(0.0, 0.0, a, ln * 0.32, 0.0)
        f.rod("tree_limb", "bark", lx + dx, ly + dy, z0 + h * rng.uniform(0.48, 0.58), ln, 6.0,
              yaw=a, pitch=-52.0 + rng.uniform(-8.0, 8.0))
    crown_r = h * 0.30
    centres = [(0.0, 0.0, h * 0.84)]
    for k in range(7):
        a = k * 360.0 / 7.0 + rng.uniform(-14.0, 14.0)
        rr = crown_r * rng.uniform(0.45, 0.85)
        dx, dy = rel(0.0, 0.0, a, rr, 0.0)
        centres.append((dx, dy, h * rng.uniform(0.66, 0.92)))
    for dx, dy, hz in centres:
        sc = crown_r * rng.uniform(0.42, 0.58)
        leaf_mass(f, "tree_crown", rng.choice(("leaf", "leaf", "leaf2")), lx + dx, ly + dy,
                  z0 + hz, sc, sc * rng.uniform(0.82, 1.08), sc * 0.72,
                  yaw=rng.uniform(0.0, 360.0))
    for _ in range(8):      # fairy bulbs glowing inside the crown
        dx, dy, hz = centres[rng.randrange(len(centres))]
        a = rng.uniform(0.0, 360.0)
        rr = crown_r * rng.uniform(0.3, 0.62)
        bx, by = rel(0.0, 0.0, a, rr, 0.0)
        f.ell("crown_bulb", "bulb", lx + dx + bx, ly + dy + by, z0 + hz + rng.uniform(-30.0, 30.0),
              3.4, 3.4, 4.2)
    for k in range(12):      # a lit ring round the flare (segments, so no disc cuts the trunk)
        a = k * 30.0
        px, py = rel(lx, ly, a, 30.0, 0.0)
        f.boxc("tree_uplight", "bulb", px, py, z0 + 4.0, 2.5, 14.0, 2.5, yaw=a)
    bump("fairy trees")
    return z0 + h * 0.80


def string_between(f, p0, p1, sag=60.0, bulbs=8):
    """A sagging festoon wire with warm bulbs between two points in the frame's local space
    (p = (lx, ly, z above the frame origin)). Site frames are unturned, so local == world-plan."""
    pts = []
    for i in range(bulbs + 1):
        t = i / float(bulbs)
        pts.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
                    p0[2] + (p1[2] - p0[2]) * t - sag * 4.0 * t * (1.0 - t)))
    for i in range(bulbs):
        ax, ay, az = pts[i]
        bx, by, bz = pts[i + 1]
        dx, dy, dz = bx - ax, by - ay, bz - az
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1.0:
            continue
        yaw = math.degrees(math.atan2(dy, dx))
        # Negative pitch: local +z tips toward +x under positive pitch, so a sloped wire needs
        # the negative angle to keep its high end up (the convention hang_gardens.py ships).
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        wx, wy = f.world((ax + bx) / 2.0, (ay + by) / 2.0)
        f.b.cyl("string_wire", "wire", wx, wy, f.oz + (az + bz) / 2.0, ln, 0.8, yaw, pitch, 0.0)
        if i:
            f.ell("string_bulb", "bulb", ax, ay, az - 5.0, 3.2, 3.2, 4.5)
    bump("festoon spans")


def festoon_pole(f, lx, ly, z0, h=330.0):
    f.cyl("fest_base", "black", lx, ly, z0 - 2.0, z0 + 20.0, 12.0)
    f.cyl("fest_pole", "black", lx, ly, z0 + 18.0, z0 + h, 4.0)
    f.box("fest_cap", "brass", lx, ly, z0 + h, z0 + h + 10.0, 8.0, 8.0)
    f.ell("fest_globe", "bulb", lx, ly, z0 + h + 18.0, 5.5, 5.5, 7.0)
    bump("festoon poles")


def bollard(f, lx, ly, z0):
    f.cyl("bollard_base", "darkmetal", lx, ly, z0 - 2.0, z0 + 5.0, 11.0)
    f.cyl("bollard_body", "darkmetal", lx, ly, z0 + 3.0, z0 + 74.0, 7.5)
    f.cyl("bollard_glow", "glow", lx, ly, z0 + 72.0, z0 + 80.0, 6.8)
    f.cyl("bollard_cap", "darkmetal", lx, ly, z0 + 79.0, z0 + 84.0, 9.0)
    bump("bollards")


def lamp_post(f, lx, ly, z0, h=420.0):
    f.cyl("lamp_base", "black", lx, ly, z0 - 2.0, z0 + 38.0, 16.0)
    f.cyl("lamp_pole", "black", lx, ly, z0 + 36.0, z0 + h - 44.0, 6.0)
    f.cyl("lamp_collar", "brass", lx, ly, z0 + h - 50.0, z0 + h - 42.0, 8.0)
    f.cyl("lamp_lantern", "lantern", lx, ly, z0 + h - 40.0, z0 + h + 12.0, 13.0)
    for k in range(4):
        a = k * 90.0
        px, py = rel(lx, ly, a, 13.0, 0.0)
        f.box("lamp_mullion", "black", px, py, z0 + h - 42.0, z0 + h + 16.0, 3.0, 3.0, yaw=a)
    f.cyl("lamp_ring_bot", "black", lx, ly, z0 + h - 44.0, z0 + h - 38.0, 15.0)
    f.cyl("lamp_ring_top", "black", lx, ly, z0 + h + 12.0, z0 + h + 16.0, 15.0)
    f.cone("lamp_cap", "black", lx, ly, z0 + h + 14.0, z0 + h + 42.0, 26.0)
    bump("lamp posts")


def bench(f, lx, ly, z0, yaw):
    """A garden bench facing local -x of its turn: real ParkX composite seat and back slats on
    chamfered steel bar frames (engine boxes when a kit mesh is missing)."""
    bf = f.sub(lx, ly, yaw, z0)
    for k in range(4):
        bf.mesh("bench_seat", "slat_seat", -16.5 + k * 10.0, 0.0, 44.0, 0.0, 1.0, mk="bench_slat")
    for k in range(2):
        bf.mesh("bench_back", "slat_back", 22.0, 0.0, 62.0 + k * 16.0, 0.0, 1.0, mk="bench_slat")
    for sy in (-80.0, 80.0):
        for sx in (-19.0, 14.0):
            bf.mesh("bench_leg", "bar", sx, sy, 21.0, 0.0, 0.05, sy=0.05, sz=0.42, mk="bench_metal")
        bf.mesh("bench_backpost", "bar", 22.0, sy, 64.0, 0.0, 0.05, sy=0.05, sz=0.50, mk="bench_metal")
        bf.mesh("bench_arm", "bar", 0.0, sy, 60.0, 0.0, 0.40, sy=0.05, sz=0.04, mk="bench_metal")
    bump("benches")


def sofa(f, lx, ly, z0, yaw, width=210.0, cushion="cushion_sage"):
    """A garden sofa facing local +x of its turn, standing on z0 (its legs reach z0)."""
    sf = f.sub(lx, ly, yaw, z0)
    sf.box("sofa_base", "darkmetal", 0.0, 0.0, 14.0, 38.0, 84.0, width)
    sf.box("sofa_back", "darkmetal", -48.0, 0.0, 38.0, 82.0, 16.0, width)
    for ey in (-1.0, 1.0):
        sf.box("sofa_arm", "darkmetal", 0.0, ey * (width / 2.0 - 7.0), 38.0, 62.0, 84.0, 14.0)
        sf.box("sofa_cushion", cushion, 2.0, ey * width * 0.25, 38.0, 52.0, 76.0, width * 0.46)
    sf.ell("sofa_pillow", "cushion_cream", -36.0, -width * 0.25, 60.0, 7.0, 20.0, 12.0)
    sf.ell("sofa_pillow", "cushion_navy", -36.0, width * 0.25, 60.0, 7.0, 20.0, 12.0)
    for sx in (-34.0, 34.0):
        for sy in (-width / 2.0 + 12.0, width / 2.0 - 12.0):
            sf.box("sofa_leg", "black", sx, sy, 0.0, 14.0, 6.0, 6.0)
    bump("sofas")


def side_table(f, lx, ly, z0):
    f.cyl("side_top", "palestone", lx, ly, z0 + 52.0, z0 + 57.0, 30.0)
    f.cyl("side_stem", "black", lx, ly, z0 + 4.0, z0 + 52.0, 4.0)
    f.cyl("side_base", "black", lx, ly, z0, z0 + 6.0, 19.0)
    bump("side tables")


def chair(f, lx, ly, z0, yaw):
    """A garden chair facing local +x of its turn, standing on surface z0 above f's origin."""
    cf = f.sub(lx, ly, yaw, z0)
    cf.box("chair_seat", "darkmetal", 0.0, 0.0, 44.0, 48.0, 42.0, 42.0)
    cf.box("chair_cushion", "cushion_cream", 2.0, 0.0, 48.0, 51.0, 36.0, 36.0)
    cf.box("chair_back", "darkmetal", -20.0, 0.0, 48.0, 88.0, 3.0, 40.0)
    cf.box("chair_backrail", "brass", -21.5, 0.0, 84.0, 88.0, 2.0, 40.0)
    for dx in (-18.0, 18.0):
        for dy in (-18.0, 18.0):
            cf.box("chair_leg", "black", dx, dy, 0.0, 44.0, 2.5, 2.5)
    bump("chairs")


def bar_stool(f, lx, ly, z0, back=True):
    f.cyl("stool_base", "black", lx, ly, z0, z0 + 7.0, 24.0)
    f.cyl("stool_pole", "black", lx, ly, z0 + 6.0, z0 + 74.0, 4.5)
    f.cyl("stool_ring", "brass", lx, ly, z0 + 72.0, z0 + 75.0, 7.0)
    f.cyl("stool_seat", "cushion_cream", lx, ly, z0 + 75.0, z0 + 84.0, 21.0)
    for k in range(10):      # brass footrest ring
        a = k * 36.0
        px, py = rel(lx, ly, a, 15.0, 0.0)
        f.boxc("stool_footrest", "brass", px, py, z0 + 30.0, 2.0, 11.0, 2.0, yaw=a)
    if back:
        for sx in (-14.0, 14.0):
            f.box("stool_backpost", "darkmetal", lx + sx, ly - 18.0, z0 + 84.0, z0 + 106.0, 4.0, 4.0)
        f.box("stool_backtop", "darkmetal", lx, ly - 18.0, z0 + 102.0, z0 + 108.0, 36.0, 6.0)
    bump("bar stools")


# ------------------------------------------------------------------ site pieces (local cm, site 4200 x 3000)
COURT = (-1100.0, 1100.0, -920.0, 520.0)       # x0, x1, y0, y1 paved court (north edge at the glasshouse slab)
PATH = (-150.0, 150.0, -1500.0, -920.0)        # entrance path
FOUNT_X, FOUNT_Y = 0.0, 60.0
GH_X, GH_Y = 0.0, 950.0                        # glasshouse centre
GH_W, GH_D = 1800.0, 760.0
ROOM_W_CX, ROOM_E_CX = -1600.0, 1600.0         # lawn room centres (x)
ROOM_Y0, ROOM_Y1 = -1050.0, 350.0
LAWN_TOP = 4.0
TILE_TOP = 6.5
GH_FLOOR = 10.0


def build_pad(f, foot, base):
    """Stone plinth from below the lowest ground to the plinth cap (frame oz == cap top),
    with a kerb ring on the site edge and a gap at the entrance path."""
    f.box("plinth", "stone", 0.0, 0.0, foot - base, -6.0, SITE_W + 40.0, SITE_D + 40.0)
    f.box("plinth_cap", "stone", 0.0, 0.0, -6.0, 0.0, SITE_W + 48.0, SITE_D + 48.0)
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    f.box("perim_kerb", "kerb", 0.0, hd, 0.0, 14.0, 2 * (hw - 15.0), 30.0)
    f.box("perim_kerb", "kerb", -hw + 15.0, 0.0, 0.0, 14.0, 30.0, 2 * hd)
    f.box("perim_kerb", "kerb", hw - 15.0, 0.0, 0.0, 14.0, 30.0, 2 * hd)
    # south kerb in two runs, leaving the 360 cm entrance (tiles + sett borders) open
    gap = 180.0
    run = (hw - 15.0) - gap
    f.box("perim_kerb", "kerb", -(gap + run / 2.0), -hd, 0.0, 14.0, run, 30.0)
    f.box("perim_kerb", "kerb", (gap + run / 2.0), -hd, 0.0, 14.0, run, 30.0)
    bump("plinth pads")


def build_paths(f):
    tile_rect(f, COURT[0], COURT[1], COURT[2], COURT[3])
    tile_rect(f, PATH[0], PATH[1], PATH[2], PATH[3])
    # granite sett borders flanking the entrance path (tops below the tiles, on the cap)
    for sx in (-1.0, 1.0):
        f.box("path_border", "border", sx * 163.0, (PATH[2] + PATH[3]) / 2.0, 0.0, 5.0,
              26.0, PATH[3] - PATH[2])
        # court border runs just south of the tiles, butting their edge, in two runs clear of the path
        f.box("court_border", "border", sx * (150.0 + (1100.0 - 150.0) / 2.0), COURT[2] - 14.0, 0.0, 5.0,
              1100.0 - 150.0, 28.0)
    bump("paths")


def build_fountain(f, rng):
    """Two-course stone fountain: segmented rim, dark basin, still water, tiered bowl,
    frozen jet cones with foam where they land. Sits on the court tiles (top 6.5)."""
    pf = f.sub(FOUNT_X, FOUNT_Y, 0.0, TILE_TOP)
    R, N = 380.0, 28
    chord = 2.0 * R * math.sin(math.pi / N)
    ring = [(math.cos(2.0 * math.pi * k / N) * R, math.sin(2.0 * math.pi * k / N) * R) for k in range(N)]
    for k in range(N):
        x0, y0 = ring[k]
        x1, y1 = ring[(k + 1) % N]
        mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
        pf.boxc("fount_rim", "stone", mx, my, 20.0, chord + 4.0, 64.0, 40.0, yaw=yaw)
        pf.boxc("fount_cap", "palestone", mx, my, 46.0, chord + 4.0, 84.0, 12.0, yaw=yaw)
    pf.cyl("fount_basin", "stonedark", 0.0, 0.0, 0.0, 10.0, 350.0)
    pf.cyl("fount_glow", "glow", 0.0, 0.0, 16.0, 20.0, 346.0)
    pf.cyl("fount_water", "water", 0.0, 0.0, 20.0, 24.0, 342.0)
    pf.cyl("fount_pedestal", "stone", 0.0, 0.0, 8.0, 118.0, 46.0)
    pf.cyl("fount_pedestal", "palestone", 0.0, 0.0, 100.0, 122.0, 60.0)
    pf.cyl("fount_bowl", "palestone", 0.0, 0.0, 122.0, 140.0, 155.0)
    pf.cyl("fount_bowl_water", "water", 0.0, 0.0, 140.0, 144.0, 146.0)
    pf.cyl("fount_stem", "stone", 0.0, 0.0, 140.0, 176.0, 17.0)
    pf.ell("fount_finial", "palestone", 0.0, 0.0, 190.0, 20.0, 20.0, 24.0)
    pf.cone("fount_jet", "jet", 0.0, 0.0, 176.0, 252.0, 13.0)
    for k in range(6):      # jets from the bowl rim falling to the water, frozen mid-arc cones
        a = k * 60.0 + 15.0
        jx, jy = rel(0.0, 0.0, a, 118.0, 0.0)
        pf.cone("fount_arcjet", "jet", jx, jy, 30.0, 150.0, 7.0)
        fx, fy = rel(0.0, 0.0, a, 165.0, 0.0)
        for _ in range(3):
            pf.ell("fount_foam", "foam", fx + rng.uniform(-14.0, 14.0), fy + rng.uniform(-14.0, 14.0),
                   27.0, rng.uniform(7.0, 13.0), rng.uniform(6.0, 11.0), 3.0)
    pf.ell("fount_foam", "foam", 24.0, -10.0, 27.0, 15.0, 11.0, 3.2)
    pf.light("fountain_light", 0.0, 0.0, 285.0, 260.0, 950.0, (190, 220, 255))
    bump("fountains")


def build_glasshouse(f, rng, bar_name):
    """The glasshouse cocktail bar: stone floor slab, black posts and mullions, full glass walls with
    double doors in the south face, flat overhanging roof with skylight strips, bar + back bar inside."""
    gh = f.sub(GH_X, GH_Y, 0.0, 0.0)
    hw, hd = GH_W / 2.0, GH_D / 2.0
    gh.box("gh_slab", "stone", 0.0, 0.0, 0.0, GH_FLOOR, GH_W + 100.0, GH_D + 100.0)
    gh.box("gh_floor", "palestone", 0.0, 0.0, GH_FLOOR, GH_FLOOR + 2.0, GH_W + 40.0, GH_D + 40.0)
    ft = GH_FLOOR + 2.0                     # finished floor top (interior furniture stands here)
    top = ft + 330.0
    # posts: corners and bay divisions on every face
    for gx in (-hw, -hw / 2.0, hw / 2.0, hw):
        for gy in (-hd, hd):
            gh.box("gh_post", "black", gx, gy, ft, top, 14.0, 14.0)
    for gx in (-GH_W * 0.128, GH_W * 0.128):        # south door jambs
        gh.box("gh_post", "black", gx, -hd, ft, top, 14.0, 14.0)
    for gy in (-hd / 2.0, 0.0, hd / 2.0):
        for gx in (-hw, hw):
            gh.box("gh_post", "black", gx, gy, ft, top, 14.0, 14.0)
    # sill and head beams all round
    for gy in (-hd, hd):
        gh.box("gh_sill", "darkmetal", 0.0, gy, ft, ft + 14.0, GH_W, 16.0)
        gh.box("gh_head", "darkmetal", 0.0, gy, top - 14.0, top, GH_W, 16.0)
        gh.box("gh_transom", "darkmetal", 0.0, gy, ft + 200.0, ft + 206.0, GH_W, 8.0)
    for gx in (-hw, hw):
        gh.box("gh_sill", "darkmetal", gx, 0.0, ft, ft + 14.0, 16.0, GH_D)
        gh.box("gh_head", "darkmetal", gx, 0.0, top - 14.0, top, 16.0, GH_D)
    # glass panes: 2 cm inside the post faces, edges buried 3 cm into the posts (no slits)
    # north face: four full bays, split at the centre by a slim mullion (no centre post)
    gh.box("gh_mullion", "darkmetal", 0.0, hd, ft + 14.0, top - 14.0, 8.0, 10.0)
    for (x0, x1) in ((-hw, -hw / 2.0), (-hw / 2.0, 0.0), (0.0, hw / 2.0), (hw / 2.0, hw)):
        gh.box("gh_glass", "glass", (x0 + x1) / 2.0, hd - 4.0, ft + 14.0, top - 14.0, (x1 - x0) - 6.0, 2.0)
    # south face: glass bays either side of the central double doors (door span -230..230)
    for (x0, x1) in ((-hw, -hw / 2.0), (-hw / 2.0, -230.0), (230.0, hw / 2.0), (hw / 2.0, hw)):
        gh.box("gh_glass", "glass", (x0 + x1) / 2.0, -hd + 4.0, ft + 14.0, top - 14.0, (x1 - x0) - 6.0, 2.0)
    # east / west faces: four bays each between corner, mid and centre posts
    for gx in (-hw, hw):
        inset = 4.0 if gx < 0 else -4.0
        for (y0, y1) in ((-hd, -hd / 2.0), (-hd / 2.0, 0.0), (0.0, hd / 2.0), (hd / 2.0, hd)):
            gh.box("gh_glass", "glass", gx + inset, (y0 + y1) / 2.0, ft + 14.0, top - 14.0, 2.0, (y1 - y0) - 6.0)
    # double glass doors in the south centre bay: stiles, rails, brass pulls
    for sgn in (-1.0, 1.0):
        cx = sgn * 115.0
        gh.box("gh_door_glass", "glass", cx, -hd + 4.0, ft + 30.0, ft + 272.0, 216.0, 2.0)
        gh.box("gh_door_rail", "black", cx, -hd + 4.0, ft + 14.0, ft + 30.0, 230.0, 6.0)
        gh.box("gh_door_rail", "black", cx, -hd + 4.0, ft + 272.0, ft + 284.0, 230.0, 6.0)
        gh.box("gh_door_stile", "black", cx + sgn * 108.0, -hd + 4.0, ft + 14.0, ft + 284.0, 10.0, 6.0)
        gh.cyl("gh_door_pull", "brass", sgn * 26.0, -hd - 8.0, ft + 88.0, ft + 168.0, 2.2)
        for pz in (ft + 98.0, ft + 156.0):   # pull standoffs back into the glass
            gh.box("gh_door_pull_mount", "brass", sgn * 26.0, -hd - 2.0, pz, pz + 6.0, 4.0, 14.0)
    gh.box("gh_door_meeting", "black", 0.0, -hd + 4.0, ft + 14.0, ft + 284.0, 14.0, 6.0)
    gh.box("gh_door_transom", "glass", 0.0, -hd + 4.0, ft + 284.0, top - 14.0, 460.0, 2.0)
    # roof: fascia strips, overhanging slab, skylight strips, warm underglow on the south edge
    gh.box("gh_fascia", "black", 0.0, -(hd + 62.0), top, top + 16.0, GH_W + 124.0, 14.0)
    gh.box("gh_fascia", "black", 0.0, hd + 62.0, top, top + 16.0, GH_W + 124.0, 14.0)
    gh.box("gh_fascia", "black", -(hw + 62.0), 0.0, top, top + 16.0, 14.0, GH_D + 110.0)
    gh.box("gh_fascia", "black", hw + 62.0, 0.0, top, top + 16.0, 14.0, GH_D + 110.0)
    gh.box("gh_roof", "concrete", 0.0, 0.0, top + 16.0, top + 34.0, GH_W + 160.0, GH_D + 160.0)
    for sy in (-240.0, 0.0, 240.0):
        gh.box("gh_skylight", "glass", 0.0, sy, top + 34.0, top + 40.0, GH_W - 320.0, 110.0)
    # lit glass at night: a warm ceiling cove round the inside, downlights, and a soffit light line
    # under the south overhang (all emissive; the point lights stay in the budget)
    for sy in (-1.0, 1.0):
        gh.box("gh_cove", "glow", 0.0, sy * (hd - 50.0), top + 8.0, top + 14.0, GH_W - 200.0, 16.0)
    for sx in (-1.0, 1.0):
        gh.box("gh_cove", "glow", sx * (hw - 50.0), 0.0, top + 8.0, top + 14.0, 16.0, GH_D - 180.0)
    for gx in (-520.0, 520.0):
        for gy in (-230.0, 230.0):
            gh.cyl("gh_downlight", "glow", gx, gy, top + 10.0, top + 13.0, 9.0)
    gh.box("gh_soffit_light", "glow", 0.0, -(hd + 50.0), top + 12.0, top + 15.0, GH_W - 120.0, 8.0)
    # lit name panel flush-mounted on the south fascia band, lettering just off its south face
    gh.box("gh_sign_panel", "black", 0.0, -(hd + 73.0), top - 40.0, top + 16.0, 820.0, 8.0)
    size = min(40.0, 740.0 / max(1.0, 0.62 * len(bar_name)))
    gh.text("gh_name", bar_name, 0.0, -(hd + 81.0), top - 12.0, size, (255, 224, 170), yaw=-90.0)
    # ---- interior: bar counter along the north wall, stools facing it, back bar behind
    by = hd - 130.0
    gh.box("bar_body", "stonedark", 0.0, by, ft, ft + 96.0, 1200.0, 64.0)
    gh.box("bar_top", "palestone", 0.0, by, ft + 96.0, ft + 104.0, 1240.0, 80.0)
    gh.box("bar_edge", "brass", 0.0, by - 41.0, ft + 95.0, ft + 103.0, 1240.0, 2.0)
    gh.box("bar_footrail", "brass", 0.0, by - 46.0, ft + 22.0, ft + 28.0, 1160.0, 5.0)
    gh.box("bar_underlight", "glow", 0.0, by - 36.0, ft + 92.0, ft + 95.0, 1160.0, 2.0)
    for i in range(3):
        gh.box("bar_bracket", "darkmetal", -420.0 + i * 420.0, by - 38.0, ft + 22.0, ft + 28.0, 6.0, 16.0)
    for i in range(13):     # pale stone battens on the bar's dark south face
        gh.box("bar_batten", "stone", -540.0 + i * 90.0, by - 33.0, ft + 14.0, ft + 92.0, 44.0, 2.0)
    for i in range(5):
        bar_stool(gh, -440.0 + i * 220.0, by - 82.0, ft)
    # back bar against the north glass: dark panel, two lit shelves with bottles
    gh.box("back_panel", "black", 0.0, hd - 24.0, ft, ft + 224.0, 1200.0, 8.0)
    gh.box("back_toplight", "shelfglow", 0.0, hd - 30.0, ft + 216.0, ft + 220.0, 1160.0, 4.0)
    for sz in (ft + 84.0, ft + 144.0):
        gh.box("back_shelf", "glass", 0.0, hd - 42.0, sz, sz + 4.0, 1160.0, 28.0)
        gh.box("back_shelfglow", "shelfglow", 0.0, hd - 34.0, sz + 4.0, sz + 6.5, 1140.0, 18.0)
        n = 15
        for j in range(n):
            bx = -525.0 + j * 75.0 + rng.uniform(-8.0, 8.0)
            bh = rng.uniform(17.0, 27.0)
            mk = rng.choice(("bottle", "bottle", "glow", "lantern"))
            gh.cyl("bottle", mk, bx, hd - 42.0, sz + 6.5, sz + 6.5 + bh, rng.uniform(3.2, 4.4))
    # cocktail tables with stools, pendant lanterns, planted corners
    for (tx, ty) in ((-550.0, -110.0), (550.0, -110.0), (0.0, -30.0)):
        gh.cyl("cocktail_top", "palestone", tx, ty, ft + 102.0, ft + 108.0, 44.0)
        gh.cyl("cocktail_rim", "brass", tx, ty, ft + 100.5, ft + 102.0, 45.0)
        gh.cyl("cocktail_stem", "black", tx, ty, ft + 6.0, ft + 102.0, 4.0)
        gh.cyl("cocktail_foot", "black", tx, ty, ft, ft + 6.0, 27.0)
        gh.cyl("cocktail_glass", "glow", tx + 14.0, ty + 8.0, ft + 108.0, ft + 120.0, 4.0)
        for a in (30.0, 150.0, 270.0):
            sx, sy = rel(tx, ty, a, 78.0, 0.0)
            bar_stool(gh, sx, sy, ft, back=False)
    for px in (-450.0, 0.0, 450.0):
        gh.cyl("pendant_cord", "black", px, 0.0, ft + 272.0, top + 16.0, 1.2)
        gh.cyl("pendant_cap", "black", px, 0.0, ft + 262.0, ft + 272.0, 9.0)
        gh.ell("pendant_globe", "lantern", px, 0.0, ft + 246.0, 16.0, 16.0, 20.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            px, py = sx * (hw - 160.0), sy * (hd - 120.0)
            gh.box("gh_planter", "planter", px, py, ft, ft + 62.0, 190.0, 190.0)
            gh.box("gh_planter_soil", "soil", px, py, ft + 56.0, ft + 60.0, 170.0, 170.0)
            gh.cyl("gh_shrub_stem", "bark", px, py, ft + 58.0, ft + 110.0, 5.0)
            leaf_mass(gh, "gh_shrub", "leaf", px, py, ft + 150.0, 78.0, 74.0, 62.0)
            leaf_mass(gh, "gh_shrub", "leaf2", px + 30.0, py - 18.0, ft + 196.0, 52.0, 48.0, 44.0)
    gh.light("glasshouse_light", 0.0, 0.0, ft + 250.0, 430.0, 1050.0, (255, 205, 150))
    bump("glasshouse bars")


def build_rooms(f, rng):
    """The two hedged lawn rooms opening off the fountain court, plus their furniture."""
    for sgn in (-1.0, 1.0):
        cx = ROOM_W_CX if sgn < 0 else ROOM_E_CX
        # lawn slab (top at LAWN_TOP, buried 2 cm into the plinth cap)
        f.box("lawn", "grass", cx, (ROOM_Y0 + ROOM_Y1) / 2.0, -2.0, LAWN_TOP,
              900.0, ROOM_Y1 - ROOM_Y0)
        # hedges on the west/east outer side and the north and south edges; the court side stays open
        outer_x = cx + sgn * 410.0
        hedge_run(f, outer_x, (ROOM_Y0 + ROOM_Y1) / 2.0, LAWN_TOP, 1250.0, yaw=90.0)
        hedge_run(f, cx - sgn * 5.0, ROOM_Y1 - 40.0, LAWN_TOP, 855.0, yaw=0.0)
        hedge_run(f, cx - sgn * 5.0, ROOM_Y0 + 40.0, LAWN_TOP, 855.0, yaw=0.0)
        # rug set 0.5 cm into the lawn, wide enough that every leg in the room stands on it
        f.box("room_rug", "concrete", cx, (ROOM_Y0 + ROOM_Y1) / 2.0, LAWN_TOP - 0.5, LAWN_TOP + 1.5,
              740.0, 1240.0)
    # ---- west room: fire-pit lounge facing the fountain court (east)
    wx, wy = ROOM_W_CX, (ROOM_Y0 + ROOM_Y1) / 2.0
    sofa(f, wx - 300.0, wy, LAWN_TOP + 1.5, 0.0, width=300.0, cushion="cushion_sage")
    sofa(f, wx + 210.0, wy - 330.0, LAWN_TOP + 1.5, 180.0, width=150.0, cushion="cushion_cream")
    chair(f, wx + 210.0, wy + 40.0, LAWN_TOP + 1.5, 180.0)
    chair(f, wx + 210.0, wy + 330.0, LAWN_TOP + 1.5, 180.0)
    # fire pit at the room centre, standing on the rug: stone ring, coals, logs, flame, brass rim
    ff = f.sub(wx, wy, 0.0, LAWN_TOP + 1.5)
    for k in range(10):
        a = k * 36.0
        ff.boxc("fire_stone", "stone", *rel(0.0, 0.0, a, 62.0, 0.0), 20.0, 34.0, 34.0, 40.0, yaw=a)
    ff.cyl("fire_coal", "glow", 0.0, 0.0, 2.0, 14.0, 44.0)
    for a in (15.0, 75.0, 135.0):
        ff.rod("fire_log", "stonedark", 0.0, 0.0, 18.0, 68.0, 5.0, yaw=a, pitch=90.0)
    ff.cone("fire_flame", "glow", 0.0, 0.0, 12.0, 92.0, 22.0)
    for k in range(12):
        a = k * 30.0
        ff.boxc("fire_rim", "brass", *rel(0.0, 0.0, a, 70.0, 0.0), 39.0, 14.0, 38.0, 6.0, yaw=a)
    f.light("fire_light", wx, wy, LAWN_TOP + 140.0, 120.0, 800.0, (255, 185, 115))
    side_table(f, wx - 300.0, wy + 260.0, LAWN_TOP + 1.5)
    side_table(f, wx + 210.0, wy - 330.0 - 150.0, LAWN_TOP + 1.5)
    bump("fire pits")
    # ---- east room: umbrella dining sets facing the court (west)
    ex, ey = ROOM_E_CX, (ROOM_Y0 + ROOM_Y1) / 2.0
    # the north dining set moved in 160 cm (y +330 -> +170): its table and chairs ran through the north hedge
    log("moved the east room's north dining set 160 cm south (y +330 -> +170): it ran through the hedge")
    for (tx, ty) in ((ex - 60.0, ey - 330.0), (ex - 60.0, ey + 170.0)):
        f.cyl("dining_top", "palestone", tx, ty, LAWN_TOP + 73.5, LAWN_TOP + 79.5, 58.0)
        f.cyl("dining_rim", "brass", tx, ty, LAWN_TOP + 72.5, LAWN_TOP + 73.5, 59.0)
        f.cyl("dining_ped", "black", tx, ty, LAWN_TOP + 1.5, LAWN_TOP + 73.5, 9.0)
        f.cyl("dining_foot", "black", tx, ty, LAWN_TOP + 1.5, LAWN_TOP + 7.5, 30.0)
        f.cyl("dining_candle", "lantern", tx + 12.0, ty - 6.0, LAWN_TOP + 79.5, LAWN_TOP + 91.5, 4.0)
        for a in (20.0, 140.0, 260.0):
            cx2, cy2 = rel(tx, ty, a, 95.0, 0.0)
            chair(f, cx2, cy2, LAWN_TOP + 1.5, a + 180.0)
        # market umbrella over the table: pole, conical canopy, rib tips, valance and finial
        f.cyl("umb_pole", "black", tx, ty, LAWN_TOP + 79.5, LAWN_TOP + 262.0, 2.5)
        f.cone("umb_canopy", "cushion_cream", tx, ty, LAWN_TOP + 230.0, LAWN_TOP + 266.0, 116.0)
        for k in range(8):
            a = k * 45.0 + 22.5
            px2, py2 = rel(tx, ty, a, 108.0, 0.0)
            f.ell("umb_rib_tip", "black", px2, py2, LAWN_TOP + 226.0, 3.0, 3.0, 4.5)
            f.boxc("umb_valance", "cushion_cream", *rel(tx, ty, a, 112.0, 0.0), LAWN_TOP + 224.0,
                   70.0, 1.5, 12.0, yaw=a)
        f.cyl("umb_finial", "black", tx, ty, LAWN_TOP + 264.0, LAWN_TOP + 282.0, 4.0)
    bench(f, ex + 330.0, ey + 60.0, LAWN_TOP + 1.5, yaw=0.0)   # faces west, over the court
    bump("lawn rooms")


def build_planting_lighting(f, rng, garden_name):
    """Flower beds, topiary planters, benches, path lights, the entrance sign, festoon poles
    and the fairy-light trees with festoon strings between them."""
    # flower beds flanking the entrance path and along the north edge behind the glasshouse corners;
    # all of these stand on the plinth cap (z 0), not on the court tiles
    for sx in (-1.0, 1.0):
        flower_bed(f, rng, sx * 620.0, -1260.0, 0.0, 760.0, 120.0)
        flower_bed(f, rng, sx * 1500.0, 1380.0, 0.0, 900.0, 120.0)
        topiary(f, sx * 380.0, -1420.0, 0.0, kind=0)
        # x 1150 -> 1180: its 104 cm planter overlapped the court tile corner by 2 cm
        topiary(f, sx * 1180.0, 520.0, 0.0, kind=rng.choice((0, 1, 2)))
    # north flower bed moved off the glasshouse slab and the kerb: y 1395 -> 1431, width 110 -> 100
    log("moved the north flower bed 36 cm north and narrowed it 10 cm (y 1395 -> 1431): it overlapped "
        "the glasshouse slab")
    flower_bed(f, rng, 0.0, 1431.0, 0.0, 1400.0, 100.0)
    # benches facing the fountain from the court, and along the north planting
    bench(f, -720.0, -760.0, TILE_TOP, yaw=-90.0)
    bench(f, 720.0, -760.0, TILE_TOP, yaw=-90.0)
    # bollards along the path (on the cap) and on the court (on the tiles), entrance lamp posts on the cap
    for sx in (-1.0, 1.0):
        bollard(f, sx * 230.0, -1150.0, 0.0)
        bollard(f, sx * 230.0, -330.0, TILE_TOP)
        lamp_post(f, sx * 250.0, -1400.0, 0.0)
    # lit entrance sign on the court tiles west of the path mouth, facing the arriving visitor (south):
    # panel runs along x, the brass posts stand under its two ends, lettering off its south face
    sf = f.sub(-420.0, -880.0, 0.0, TILE_TOP)
    sf.box("entrance_sign", "black", 0.0, 0.0, 60.0, 168.0, 440.0, 8.0)
    for sxp in (-160.0, 160.0):
        sf.cyl("entrance_sign_post", "brass", sxp, 0.0, 0.0, 168.0, 4.0)
    size = min(30.0, 400.0 / max(1.0, 0.62 * len(garden_name)))
    sf.text("entrance_name", garden_name, 0.0, -7.0, 114.0, size, (255, 224, 170), yaw=-90.0)
    # festoon poles at the court corners, poles and strings over the court
    poles = [(-1020.0, -820.0), (1020.0, -820.0), (-1020.0, 470.0), (1020.0, 470.0)]
    for px, py in poles:
        festoon_pole(f, px, py, TILE_TOP)
    pz = TILE_TOP + 322.0
    string_between(f, (poles[0][0], poles[0][1], pz), (poles[1][0], poles[1][1], pz), sag=70.0, bulbs=10)
    string_between(f, (poles[2][0], poles[2][1], pz), (poles[3][0], poles[3][1], pz), sag=70.0, bulbs=10)
    string_between(f, (poles[0][0], poles[0][1], pz), (poles[3][0], poles[3][1], pz), sag=80.0, bulbs=12)
    string_between(f, (poles[1][0], poles[1][1], pz), (poles[2][0], poles[2][1], pz), sag=80.0, bulbs=12)
    string_between(f, (poles[0][0], poles[0][1], pz), (poles[2][0], poles[2][1], pz), sag=60.0, bulbs=8)
    string_between(f, (poles[1][0], poles[1][1], pz), (poles[3][0], poles[3][1], pz), sag=60.0, bulbs=8)
    # the fairy-light trees and the strings that tie them to the court and glasshouse
    # the two mid trees moved out 2 m (x 1300 -> 1500): a long festoon span could clip the glasshouse roof
    log("moved the two mid fairy-light trees 2 m outward (x 1300 -> 1500): a long festoon span "
        "could clip the glasshouse roof corner")
    trees = [(-1800.0, 1180.0), (1800.0, 1180.0), (-1800.0, -1260.0), (1800.0, -1260.0),
             (-1500.0, 620.0), (1500.0, 620.0)]
    attach = []
    for (tx, ty) in trees:
        h = rng.uniform(520.0, 640.0)
        topz = garden_tree(f, rng, tx, ty, 0.0, h)   # planted on the plinth cap
        attach.append((tx, ty, topz - 30.0))
    # corner trees to the nearest court poles, mid trees to the pole behind them
    string_between(f, attach[0], (poles[2][0], poles[2][1], pz), sag=70.0, bulbs=9)
    string_between(f, attach[1], (poles[3][0], poles[3][1], pz), sag=70.0, bulbs=9)
    string_between(f, attach[2], (poles[0][0], poles[0][1], pz), sag=70.0, bulbs=9)
    string_between(f, attach[3], (poles[1][0], poles[1][1], pz), sag=70.0, bulbs=9)
    string_between(f, attach[4], (poles[2][0], poles[2][1], pz), sag=45.0, bulbs=6)
    string_between(f, attach[5], (poles[3][0], poles[3][1], pz), sag=45.0, bulbs=6)
    # and a long span from each mid tree over the court to the opposite pole cluster
    string_between(f, attach[4], (poles[1][0], poles[1][1], pz), sag=90.0, bulbs=11)
    string_between(f, attach[5], (poles[0][0], poles[0][1], pz), sag=90.0, bulbs=11)
    bump("fairy-light strings")


def build_site(f, foot, base, rng, garden_name, bar_name):
    build_pad(f, foot, base)
    build_paths(f)
    build_fountain(f, rng)
    build_glasshouse(f, rng, bar_name)
    build_rooms(f, rng)
    build_planting_lighting(f, rng, garden_name)


# ------------------------------------------------------------------ one garden on one block
def try_block(b, clear, block, district, garden_name, bar_name, rng):
    """Try the block's centre and edge-centred spots as garden sites. Returns the centre or None."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    ex = (x1 - x0) / 2.0 - OP.EDGE_KEEP - hw      # east/west candidate offset (site edge at EDGE_KEEP)
    ey = (y1 - y0) / 2.0 - OP.EDGE_KEEP - hd      # north/south candidate offset
    if ex < 0 or ey < 0:
        log(f"skip {block} ({district}): block too small for a garden site with EDGE_KEEP")
        return None
    offsets = [(0.0, 0.0), (ex, 0.0), (-ex, 0.0), (0.0, ey), (0.0, -ey)]
    rng.shuffle(offsets)
    guard = 300.0
    reasons = {}
    for (ox, oy) in offsets:
        sx, sy = cx + ox, cy + oy
        if any(keepout(sx + dx, sy + dy) for dx in (-hw - guard, 0.0, hw + guard)
               for dy in (-hd - guard, 0.0, hd + guard)):
            reasons["river walk keep-out"] = reasons.get("river walk keep-out", 0) + 1
            continue
        zs = []
        bad = False
        for fx in (-0.42, -0.14, 0.14, 0.42):
            for fy in (-0.42, -0.14, 0.14, 0.42):
                z = land(clear, sx + fx * SITE_W, sy + fy * SITE_D)
                if z is None:
                    bad = True
                    break
                zs.append(z)
            if bad:
                break
        if bad:
            reasons["no dry land"] = reasons.get("no dry land", 0) + 1
            continue
        if max(zs) - min(zs) > FLAT_TOL:
            reasons[f"ground varies {max(zs) - min(zs):.0f} cm"] = \
                reasons.get(f"ground varies {max(zs) - min(zs):.0f} cm", 0) + 1
            continue
        gz = max(zs)
        foot = min(zs) - 100.0
        if not clear.is_clear(sx - hw - guard, sx + hw + guard, sy - hd - guard, sy + hd + guard,
                              foot, gz + SITE_TOP, what=f"cocktail garden {block} ({district})"):
            reasons["blocked"] = reasons.get("blocked", 0) + 1
            continue
        local = Batch()
        snap = dict(COUNT)
        try:
            base = gz + 20.0
            f = Frame(local, sx, sy, base, 0.0)
            build_site(f, foot, base, rng, garden_name, bar_name)
        except Exception as e:  # noqa: BLE001
            COUNT.clear()
            COUNT.update(snap)
            log(f"garden FAILED on {block} ({district}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
            return None
        clear.claim(sx - hw - guard, sx + hw + guard, sy - hd - guard, sy + hd + guard,
                    foot, gz + SITE_TOP)
        b.merge(local)
        log(f"built {garden_name} on {block} ({district}) at ({sx:.0f}, {sy:.0f}, plinth top {base:.0f})")
        return (sx, sy)
    detail = "; ".join(f"{k} ({v} spots)" for k, v in sorted(reasons.items())) or "no spot"
    log(f"{block} ({district}): no spot fitted a cocktail garden: {detail}")
    return None


# ------------------------------------------------------------------ run
def run():
    # a re-run in the same editor session must count from zero (the log file is per run, and the
    # light cap must not carry over from the run before)
    LOG.clear()
    COUNT.clear()
    SKIPPED.clear()
    SEQ.update(text=0, light=0)
    _capped[0] = False
    load_materials()            # before anything is destroyed: a missing asset stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    built = []                  # (district, block, cx, cy)

    for district in DISTRICT_ORDER:
        if len(built) >= MAX_SITES:
            break
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        placed_here = False
        for block in sorted(blocks, key=OP.seed):
            rng = random.Random(OP.seed("pcgdx-" + block))
            garden_name = GARDEN_NAMES[len(built) % len(GARDEN_NAMES)]
            bar_name = BAR_NAMES[len(built) % len(BAR_NAMES)]
            at = try_block(batch, clear, block, district, garden_name, bar_name, rng)
            if at is not None:
                built.append((district, block, at[0], at[1]))
                placed_here = True
                break
        if not placed_here:
            SKIPPED.append(f"{district} (nothing fitted)")
            log(f"{district}: no block had room for a cocktail garden")
        else:
            log(f"{district}: cocktail garden placed ({len(built)}/{MAX_SITES})")

    batch.flush()
    log(f"gardens built: {len(built)}/{MAX_SITES} " +
        (", ".join(f"{GARDEN_NAMES[i % len(GARDEN_NAMES)]} ({d} {blk})"
                   for i, (d, blk, _, _) in enumerate(built)) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if len(built) < 2:
        log(f"ERROR: only {len(built)} cocktail garden(s) built; job 590 asks for garden cocktail bars "
            "in the park edges (every district was tried; see the skip lines above)")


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
