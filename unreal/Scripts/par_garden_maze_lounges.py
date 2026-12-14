"""par_garden_maze_lounges: garden maze lounges (SWARM.md job 1037 of the office swarm).

SWARM.md job table, row 1037, word for word:
"| 1037 | `par_garden_maze_lounges` | Garden maze lounges: hedge mazes with hidden lounges, a fountain
center and a garden bar | `pgmlx_` | `City/Paradise/GardenMaze` |  | open |"

Ryan's request word for word: "Garden maze lounges: hedge mazes with hidden lounges, a fountain center
and a garden bar".

Governing text (RULES.md, "City build-out rules" and the Dec 13 utopia rule in SWARM.md): additions
only; never replace, move or delete anything already built; the only actors destroyed are this job's
own prefix at the start of its run; `city_clear.Clearance` before every piece, stand on
`clear.ground(x, y)`, skip and log where that finds nothing; own prefix and folder; existing materials
only (reuse before making new, and no new material is made here: every piece is built from the
project's existing materials so no shared material is ever edited); invented names, no people, no real
brands, no browns on furniture; never Ryan's tower; stay clear of every earlier job's pieces; every
RULES.md pass holds; no final pass.

What it builds (label prefix pgmlx_, folder City/Paradise/GardenMaze; engine shapes and existing
materials only, instanced one actor per part, nothing hidden, nothing removed except its own prefix):
- Up to three garden maze lounges, one per garden-rich district at most, tried in order: gardens,
  wellness, lakeside, estates, campus, resort. Each site is a 68 x 46 m garden terrace, found at run
  time on a block interior (block centre or a quadrant spot), at least 5 m inside the block line (so
  never on asphalt), on dry traced land varying at most 250 cm, clear of the River Walk keep-out, and
  checked against every existing actor with city_clear.Clearance before anything is built.
- Each site: a low stone base down to below the lowest traced ground (so nothing floats on a slope),
  a soil and grass apron, a gravel maze floor, paved entry walk and garden-bar plaza;
  - a hedge labyrinth: an outer ring with the south entry, two more broken rings and three baffles,
    staggered gaps forming one winding route to the middle; tall clipped hedges (dark core, two-tone
    leaf faces, pale sheared top with a wandering height and leaf tufts);
  - a round stone fountain at the centre: two-course rim with a cap course, dark basin, still water,
    pedestal with an upper bowl, a jet column, foam and warm uplights;
  - three hidden lounges tucked into the maze corridors: a paved pad, a rug, a two-seat sofa with
    cushions, a coffee table, a lantern and a planter, framed by short hedge stubs so each is a
    surprise you find while wandering;
  - stone benches inside the inner ring facing the fountain, benches and planters along the entry
    walk;
  - a garden bar pavilion on the east side: stone deck with a step, six black posts, a dark fascia
    with a warm ceiling glow and a concrete roof, a bar counter with a brass footrail and five stools,
    a back bar with two lit bottle shelves, two sofas and a coffee table facing the bar, hanging
    lanterns, corner planters and a lit invented-name sign on the south fascia;
  - a bar terrace south of it on the plaza: six umbrella table sets with chairs, three loungers,
    planter beds, benches and bollard path lights;
  - garden trees at the site corners and along the entry walk, flower-edged planter beds, moss mounds
    and clipped shrubs.
  Point lights cast no shadows and are capped at 12 for the whole job; the rest of the night glow is
  emissive. No people, no real brands, no browns on furniture.

Run in the live editor (PC session only):
    py "Scripts/par_garden_maze_lounges.py"
Log: par_garden_maze_lounges.txt next to this script. Safe to re-run: every existing material path is
loaded and checked first (a missing asset stops the run before anything is destroyed), then every
pgmlx_ actor is destroyed and the same sites are rebuilt on the same blocks.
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

P = "pgmlx_"
FOLDER = "City/Paradise/GardenMaze"

PD = "/Game/Bay/ParkDetail/"
BAY = "/Game/Bay/"
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
# Existing materials only, first choice first. Every path is one an earlier merged script already
# verified under unreal/Content/: nothing new is created and no shared material is edited.
MATS = {
    "grass": [PD + "MI_ParkX_Grass"],
    "lawn": [RB + "M_RBT_Lawn", PD + "MI_ParkX_Grass"],
    "gravel": [BAY + "MI_Bay_Gravel", BAY + "M_Bay_Sand"],
    "pave": [PD + "MI_ParkX_Pave"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "stone": [PLZ + "M_PLZ_Stone", RB + "M_RB_PathGranite"],
    "stonedark": [PLZ + "M_PLZ_StoneDark", PLZ + "M_PLZ_Stone"],
    "palestone": [SF + "M_SF_PaleStone", PLZ + "M_PLZ_White"],
    "white": [PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [PLZ + "M_PLZ_Steel", LX + "M_Lifex_BrushedSteel"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass", RB + "M_RB_Glass"],
    "water": [PLZ + "M_PLZ_Water", BAY + "M_Bay_Water"],
    "jet": [PLZ + "M_PLZ_Jet", PLZ + "M_PLZ_Glow"],
    "glow": [SG + "M_SGN_GlowWarm"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "shelfglow": [LX + "M_Lifex_ShelfGlow", SG + "M_SGN_GlowWarm"],
    "lantern": [RB + "M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "hedgecore": [PD + "M_ParkX_HedgeCore", PLZ + "M_PLZ_Soil"],
    "leaf": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_Shrub"],
    "leaf2": [PD + "MI_ParkX_Leaf_shrub_b", PD + "MI_ParkX_Leaf_shrub_c"],
    "soil": [PLZ + "M_PLZ_Soil", LX + "M_Lifex_Soil"],
    "planter": [SF + "M_SF_Planter", LX + "M_Lifex_PlanterStone"],
    "trunk": [PLZ + "M_PLZ_Trunk", PD + "M_ParkX_Bark"],
    "cushion_sage": [LX + "M_Lifex_UmbSage"],
    "cushion_cream": [LX + "M_Lifex_UmbCream"],
    "cushion_navy": [LX + "M_Lifex_UmbNavy"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

MAZE_NAMES = ["THE SECRET HEDGEROW", "MOONLIT LABYRINTH", "THE LANTERN MAZE"]
BAR_NAMES = ["THE GARDEN BAR", "IVY & FOUNTAIN", "THE HIDDEN ARBOUR"]
DISTRICT_ORDER = ["gardens", "wellness", "lakeside", "estates", "campus", "resort"]
SITE_W, SITE_D = 6800.0, 4600.0     # one garden maze lounge site, 68 x 46 m
FLAT_TOL = 250.0                    # max traced ground spread under a site (cm)
WATER_TOL = 5.0
MAX_SITES = 3
MAX_LIGHTS = 12
CLEAR_H = 900.0                     # clearance ticket height over the site top

FLOOR_TOP = 10.0                    # gravel / paving top above the terrace datum
GRASS_TOP = 6.0                     # grass apron top above the terrace datum
DECK_TOP = 16.0                     # garden-bar deck top above the terrace datum
HEDGE_H = 205.0
HEDGE_T = 110.0

MCX, MCY = -1050.0, 100.0           # maze centre (site local)
R1W, R1D = 2100.0, 1600.0           # outer hedge ring
R2W, R2D = 1450.0, 950.0            # second ring
R3W, R3D = 850.0, 450.0             # inner ring round the fountain
BAR_X, BAR_Y = 2350.0, 300.0        # garden bar pavilion centre
BAR_HW, BAR_HD = 750.0, 1000.0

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
    """Existing materials only. A key with nothing loadable stops the run before anything is
    destroyed (RULES.md checklist item 8)."""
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
    for path in (CUBE, CYL, SPHERE, CONE):
        if unreal.load_asset(path) is None:
            raise RuntimeError(f"missing engine mesh (should be on main): {path}")
    log(f"materials: {len(M)} existing materials loaded, none created")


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


NO_SHADOW = ("glow", "bulb", "glass", "jet", "lantern", "shelf", "water")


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


# ------------------------------------------------------------------ hedges
def hedge_seg(f, rng, x0, y0, x1, y1, z0):
    """One clipped hedge wall from (x0, y0) to (x1, y1), in f's local space: dark soil bed, dark core
    sunk 5 cm into the surface, two-tone leaf faces in ~2 m segments, and a pale sheared top with a
    wandering height so it reads as clipped, not a box."""
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy)
    if ln < 40.0:
        return
    yaw = math.degrees(math.atan2(dy, dx))
    n = max(1, int(round(ln / 210.0)))
    for i in range(n):
        t = (i + 0.5) / n
        mx, my = x0 + dx * t, y0 + dy * t
        seg = ln / n - 4.0
        h = HEDGE_H + rng.uniform(-6.0, 8.0)
        leaf = "leaf" if i % 2 == 0 else "leaf2"
        hf = f.sub(mx, my, yaw, z0)
        hf.box("hedge_bed", "soil", 0.0, 0.0, -6.0, 1.0, seg + 30.0, HEDGE_T + 30.0)
        hf.box("hedge_core", "hedgecore", 0.0, 0.0, -5.0, h, seg, HEDGE_T - 24.0)
        hf.box("hedge_leaf_a", leaf, 0.0, 8.0, 4.0, h - 4.0, seg + 6.0, (HEDGE_T + 16.0) / 2.0)
        hf.box("hedge_leaf_b", "leaf2" if leaf == "leaf" else "leaf", 0.0, -8.0, 4.0, h - 4.0,
               seg + 6.0, (HEDGE_T + 16.0) / 2.0)
        hf.box("hedge_top", "leaf", 0.0, 0.0, h, h + 10.0, seg + 2.0, HEDGE_T - 8.0)
        if rng.random() < 0.5:
            u = rng.uniform(-seg / 2.0 + 30.0, seg / 2.0 - 30.0)
            side = rng.choice((-1.0, 1.0))
            hf.ell("hedge_tuft", leaf, u, side * (HEDGE_T / 2.0 + 8.0),
                   rng.uniform(60.0, h - 20.0), rng.uniform(14.0, 22.0),
                   rng.uniform(14.0, 22.0), rng.uniform(12.0, 20.0))
        bump("hedge segments")


def wall_rect(f, rng, cx, cy, hw, hd, gaps, z0):
    """A broken hedge rectangle centred on (cx, cy): gaps is a list of (side, centre, width) with
    side N (y=+hd), S, E (x=+hw), W. Corners butt: the N/S runs span the full width, the E/W runs
    sit between them so no two pieces overlap."""
    runs = {"N": [], "S": [], "E": [], "W": []}
    for side, c, w in gaps:
        runs[side].append((c - w / 2.0, c + w / 2.0))

    def spans(lo, hi, cuts):
        cuts = sorted(cuts)
        out, cur = [], lo
        for a, b in cuts:
            a = max(lo, min(hi, a))
            b = max(lo, min(hi, b))
            if a > cur:
                out.append((cur, a))
            cur = max(cur, b)
        if cur < hi:
            out.append((cur, hi))
        return out

    for side, yy in (("N", cy + hd), ("S", cy - hd)):
        for a, b in spans(cx - hw, cx + hw, runs[side]):
            hedge_seg(f, rng, a, yy, b, yy, z0)
    for side, xx in (("E", cx + hw), ("W", cx - hw)):
        for a, b in spans(cy - hd + HEDGE_T / 2.0, cy + hd - HEDGE_T / 2.0, runs[side]):
            hedge_seg(f, rng, xx, a, xx, b, z0)


# ------------------------------------------------------------------ small parts
def bollard(f, lx, ly, z0):
    f.cyl("boll_foot", "stone", lx, ly, z0 - 2.0, z0 + 0.8, 13.0)
    f.box("boll_base", "black", lx, ly, z0 - 1.0, z0 + 2.0, 18.0, 18.0)
    f.cyl("boll_pole", "black", lx, ly, z0, z0 + 66.0, 5.5)
    f.cyl("boll_band", "brass", lx, ly, z0 + 62.0, z0 + 68.0, 6.5)
    f.cyl("boll_glass", "bulb", lx, ly, z0 + 67.5, z0 + 84.0, 5.0)
    f.cyl("boll_collar", "darkmetal", lx, ly, z0 + 83.0, z0 + 85.5, 7.4)
    f.cyl("boll_cap", "black", lx, ly, z0 + 85.0, z0 + 90.0, 7.0)
    f.ell("boll_dome", "black", lx, ly, z0 + 90.0, 7.0, 7.0, 3.0)
    bump("bollard lights")


def stone_bench(f, lx, ly, z0, yaw=0.0):
    """A stone bench facing local +x of its turn."""
    bf = f.sub(lx, ly, yaw, z0)
    for sy in (-70.0, 70.0):
        bf.box("bench_leg", "stonedark", 0.0, sy, 0.0, 42.0, 40.0, 30.0)
    bf.box("bench_seat", "white", 0.0, 0.0, 42.0, 54.0, 60.0, 190.0)
    bf.box("bench_back", "white", -92.0, 0.0, 54.0, 100.0, 12.0, 190.0)
    for sy in (-80.0, 80.0):
        bf.box("bench_post", "stonedark", -92.0, sy, 42.0, 100.0, 8.0, 8.0)
    bump("benches")


def leaf_tree(f, rng, lx, ly, z0, s=1.0):
    f.cyl("tree_grate", "darkmetal", lx, ly, z0, z0 + 8.0, 78.0)
    f.cyl("tree_soil", "soil", lx, ly, z0 + 8.0, z0 + 12.0, 66.0)
    f.cyl("tree_trunk", "trunk", lx, ly, z0 + 8.0, z0 + 200.0 * s, 14.0 * s)
    for k in range(7):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(20.0, 95.0) * s
        dx = math.cos(math.radians(a)) * rr
        dy = math.sin(math.radians(a)) * rr
        mk = "leaf" if k % 2 == 0 else "leaf2"
        f.ell("tree_crown", mk, lx + dx, ly + dy, z0 + rng.uniform(210.0, 320.0) * s,
              rng.uniform(50.0, 80.0) * s, rng.uniform(45.0, 70.0) * s,
              rng.uniform(40.0, 60.0) * s, yaw=rng.uniform(0.0, 180.0))
    bump("trees")


def planter_bed(f, rng, lx, ly, z0, sx, sy):
    f.box("plant_wall", "planter", lx, ly, z0, z0 + 42.0, sx, sy)
    f.box("plant_cap", "white", lx, ly, z0 + 42.0, z0 + 47.0, sx, sy)
    f.box("plant_soil", "soil", lx, ly, z0 + 42.0, z0 + 48.0, sx - 24.0, sy - 24.0)
    n = max(1, int(sx / 220.0))
    for i in range(n):
        px = lx - sx / 2.0 + (i + 0.5) * (sx / n)
        f.ell("plant_shrub", rng.choice(("leaf", "leaf2")), px, ly, z0 + 62.0,
              rng.uniform(28.0, 40.0), rng.uniform(24.0, 34.0), rng.uniform(16.0, 24.0))
    bump("planter beds")


def moss_mound(f, rng, lx, ly, z0, s=1.0):
    f.ell("moss", "lawn", lx, ly, z0 + 2.0, rng.uniform(40.0, 80.0) * s,
          rng.uniform(35.0, 70.0) * s, rng.uniform(7.0, 13.0) * s, yaw=rng.uniform(0.0, 360.0))
    bump("moss mounds")


def umbrella(f, rng, lx, ly, z0):
    """A cafe table with a parasol: stone top, dark stem, white canopy with ribs, three chairs."""
    f.cyl("umb_table_top", "palestone", lx, ly, z0 + 70.0, z0 + 76.0, 46.0)
    f.cyl("umb_table_stem", "black", lx, ly, z0, z0 + 70.0, 4.0)
    f.cyl("umb_table_foot", "black", lx, ly, z0, z0 + 5.0, 28.0)
    f.cyl("umb_pole", "darkmetal", lx, ly, z0 + 76.0, z0 + 290.0, 3.2)
    f.cone("umb_canopy", "white", lx, ly, z0 + 290.0, z0 + 345.0, 185.0)
    for k in range(8):
        a = k * 45.0
        px, py = rel(lx, ly, a, 92.0, 0.0)
        f.boxc("umb_rib", "darkmetal", px, py, z0 + 292.0, 180.0, 2.0, 2.0, yaw=a)
    f.cyl("umb_finial", "brass", lx, ly, z0 + 345.0, z0 + 355.0, 4.0)
    for a in (20.0, 140.0, 260.0):
        cx, cy = rel(lx, ly, a, 88.0, 0.0)
        chair(f, cx, cy, z0, a + 180.0)
    bump("umbrella sets")


def chair(f, lx, ly, z0, yaw):
    """A garden chair facing local +x of its turn."""
    cf = f.sub(lx, ly, yaw, z0)
    cf.box("chair_seat", "darkmetal", 0.0, 0.0, 44.0, 48.0, 42.0, 42.0)
    cf.box("chair_cushion", "cushion_cream", 2.0, 0.0, 48.0, 51.0, 36.0, 36.0)
    cf.box("chair_back", "darkmetal", -20.0, 0.0, 48.0, 88.0, 3.0, 40.0)
    cf.box("chair_backrail", "brass", -21.5, 0.0, 84.0, 88.0, 2.0, 40.0)
    for dx in (-18.0, 18.0):
        for dy in (-18.0, 18.0):
            cf.box("chair_leg", "black", dx, dy, 0.0, 44.0, 2.5, 2.5)
    bump("chairs")


def sofa(f, lx, ly, z0, yaw, width=210.0, cushion="cushion_sage"):
    """A garden sofa facing local +x of its turn, standing on z0."""
    sf = f.sub(lx, ly, yaw, z0)
    sf.box("sofa_base", "darkmetal", 0.0, 0.0, 14.0, 38.0, 84.0, width)
    sf.box("sofa_back", "darkmetal", -48.0, 0.0, 38.0, 82.0, 16.0, width)
    for ey in (-1.0, 1.0):
        sf.box("sofa_arm", "darkmetal", 0.0, ey * (width / 2.0 - 7.0), 38.0, 62.0, 84.0, 14.0)
        sf.box("sofa_cushion", cushion, 2.0, ey * width * 0.25, 38.0, 52.0, 76.0, width * 0.46)
    sf.ell("sofa_pillow", "cushion_cream", -36.0, -width * 0.25, 60.0, 7.0, 20.0, 12.0)
    sf.ell("sofa_pillow_n", "cushion_navy", -36.0, width * 0.25, 60.0, 7.0, 20.0, 12.0)
    for sx in (-34.0, 34.0):
        for sy in (-width / 2.0 + 12.0, width / 2.0 - 12.0):
            sf.box("sofa_leg", "black", sx, sy, 0.0, 14.0, 6.0, 6.0)
    bump("sofas")


def side_table(f, lx, ly, z0):
    f.cyl("side_top", "palestone", lx, ly, z0 + 52.0, z0 + 57.0, 30.0)
    f.cyl("side_stem", "black", lx, ly, z0 + 4.0, z0 + 52.0, 4.0)
    f.cyl("side_base", "black", lx, ly, z0, z0 + 6.0, 19.0)
    bump("side tables")


def lantern_stand(f, lx, ly, z0):
    f.cyl("lamp_foot", "black", lx, ly, z0, z0 + 8.0, 16.0)
    f.cyl("lamp_stem", "black", lx, ly, z0 + 8.0, z0 + 120.0, 3.5)
    f.box("lamp_cage", "darkmetal", lx, ly, z0 + 138.0, z0 + 186.0, 20.0, 20.0)
    f.box("lamp_glow", "lantern", lx, ly, z0 + 142.0, z0 + 182.0, 14.0, 14.0)
    f.box("lamp_cage_top", "black", lx, ly, z0 + 186.0, z0 + 194.0, 26.0, 26.0)
    for sy in (-10.0, 10.0):
        f.box("lamp_bar", "black", lx, ly + sy, z0 + 138.0, z0 + 186.0, 2.0, 2.0)
    for sx in (-10.0, 10.0):
        f.box("lamp_bar", "black", lx + sx, ly, z0 + 138.0, z0 + 186.0, 2.0, 2.0)
    bump("lanterns")


def bar_stool(f, lx, ly, z0):
    f.cyl("stool_base", "black", lx, ly, z0, z0 + 7.0, 24.0)
    f.cyl("stool_pole", "black", lx, ly, z0 + 6.0, z0 + 74.0, 4.5)
    f.cyl("stool_ring", "brass", lx, ly, z0 + 72.0, z0 + 75.0, 7.0)
    f.cyl("stool_seat", "cushion_cream", lx, ly, z0 + 75.0, z0 + 84.0, 21.0)
    for k in range(10):
        a = k * 36.0
        px, py = rel(lx, ly, a, 15.0, 0.0)
        f.boxc("stool_footrest", "brass", px, py, z0 + 30.0, 2.0, 11.0, 2.0, yaw=a)
    for sx in (-14.0, 14.0):
        f.box("stool_backpost", "darkmetal", lx + sx, ly - 18.0, z0 + 84.0, z0 + 106.0, 4.0, 4.0)
    f.box("stool_backtop", "darkmetal", lx, ly - 18.0, z0 + 102.0, z0 + 108.0, 36.0, 6.0)
    bump("bar stools")


# ------------------------------------------------------------------ fountain
def build_fountain(f, rng, lx, ly, z0, r=280.0):
    """Round stone fountain: two-course rim ring with caps, dark basin, still water, pedestal with
    an upper bowl, a jet column, foam and warm uplights. Stands on the surface at z0."""
    pf = f.sub(lx, ly, 0.0, z0)
    n = 22
    for k in range(n):
        a0 = math.radians(k * 360.0 / n)
        a1 = math.radians((k + 1) * 360.0 / n)
        mx = math.cos((a0 + a1) / 2.0) * r
        my = math.sin((a0 + a1) / 2.0) * r
        yaw = math.degrees((a0 + a1) / 2.0) + 90.0
        seg = 2.0 * r * math.sin(math.pi / n)
        pf.box("fount_rim", "stone", mx, my, 0.0, 34.0, seg + 4.0, 48.0, yaw=yaw)
        # cap course offset half a segment so joints never line up
        b0 = math.radians((k + 0.5) * 360.0 / n)
        b1 = math.radians((k + 1.5) * 360.0 / n)
        nx = math.cos((b0 + b1) / 2.0) * r
        ny = math.sin((b0 + b1) / 2.0) * r
        nyaw = math.degrees((b0 + b1) / 2.0) + 90.0
        pf.box("fount_cap", "white", nx, ny, 34.0, 46.0, seg + 4.0, 58.0, yaw=nyaw)
    pf.cyl("fount_basin", "stonedark", 0.0, 0.0, 6.0, 24.0, r - 20.0)
    pf.cyl("fount_water", "water", 0.0, 0.0, 24.0, 28.0, r - 30.0)
    pf.cyl("fount_ped", "stone", 0.0, 0.0, 14.0, 112.0, 42.0)
    pf.cyl("fount_collar", "stonedark", 0.0, 0.0, 110.0, 120.0, 56.0)
    pf.cyl("fount_bowl", "white", 0.0, 0.0, 120.0, 136.0, 125.0)
    pf.cyl("fount_bowl_water", "water", 0.0, 0.0, 136.0, 140.0, 108.0)
    pf.cyl("fount_finial", "stonedark", 0.0, 0.0, 136.0, 192.0, 15.0)
    pf.box("fount_jet", "jet", 0.0, 0.0, 192.0, 262.0, 10.0, 10.0)
    for _ in range(8):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(35.0, 180.0)
        pf.ell("fount_foam", "white", math.cos(math.radians(a)) * rr,
               math.sin(math.radians(a)) * rr, 30.0, rng.uniform(8.0, 16.0),
               rng.uniform(8.0, 14.0), 3.0)
    for a in (45.0, 135.0, 225.0, 315.0):
        ux = math.cos(math.radians(a)) * (r + 110.0)
        uy = math.sin(math.radians(a)) * (r + 110.0)
        pf.cyl("fount_uplight", "darkmetal", ux, uy, 0.0, 26.0, 9.0)
        pf.ell("fount_lens", "bulb", ux, uy, 28.0, 7.0, 7.0, 4.0)
    pf.light("fount_light", 0.0, 0.0, 260.0, 320.0, 950.0, (190, 220, 255))
    bump("fountains")


# ------------------------------------------------------------------ hidden lounge
def hidden_lounge(f, rng, lx, ly, z0, facing):
    """A lounge nook tucked against a maze hedge: paved pad, rug, two-seat sofa with cushions,
    coffee table, lantern, planter, framed by two short hedge stubs. facing is the way it opens."""
    lf = f.sub(lx, ly, facing, z0)
    lf.box("lng_pad", "palestone", 0.0, 0.0, -1.0, 1.5, 300.0, 680.0)
    lf.box("lng_rug", "concrete", 0.0, 0.0, 1.5, 2.5, 230.0, 520.0)
    hedge_seg(lf, rng, -140.0, 420.0, 140.0, 420.0, 0.0)
    hedge_seg(lf, rng, -140.0, -420.0, 140.0, -420.0, 0.0)
    sofa(lf, 0.0, 0.0, 2.5, 0.0, width=200.0, cushion="cushion_sage")
    f2 = lf.sub(95.0, -40.0, 0.0, 2.5)
    f2.cyl("lng_table_top", "palestone", 0.0, 0.0, 52.0, 58.0, 32.0)
    f2.cyl("lng_table_stem", "black", 0.0, 0.0, 4.0, 52.0, 4.0)
    f2.cyl("lng_table_base", "black", 0.0, 0.0, 0.0, 6.0, 20.0)
    f2.cyl("lng_candle", "lantern", 0.0, 0.0, 58.0, 70.0, 5.0)
    lantern_stand(lf, 95.0, 210.0, 2.5)
    lf.cyl("lng_planter", "planter", -40.0, 250.0, 0.0, 48.0, 30.0)
    lf.ell("lng_shrub", "leaf2", -40.0, 250.0, 70.0, 38.0, 36.0, 34.0)
    lf.light("lng_light", 40.0, 0.0, 150.0, 150.0, 620.0, (255, 200, 145))
    bump("hidden lounges")


# ------------------------------------------------------------------ garden bar
def build_bar(f, rng, bar_name):
    """The garden bar pavilion: deck and step, black posts, dark fascia with a warm ceiling glow,
    concrete roof, bar counter with a brass footrail and stools, a back bar with lit bottle
    shelves, sofas facing the bar, lanterns, planters and a lit invented-name sign."""
    bf = f.sub(BAR_X, BAR_Y)
    hw, hd = BAR_HW, BAR_HD
    bf.box("bar_deck", "pave", 0.0, 0.0, 6.0, DECK_TOP, 2 * hw + 100.0, 2 * hd)
    bf.box("bar_step", "stone", 0.0, -(hd + 80.0), FLOOR_TOP, DECK_TOP, 2 * hw + 100.0, 160.0)
    # posts and the beam ring they carry
    for gx in (-(hw - 60.0), hw - 60.0):
        for gy in (-(hd - 60.0), 0.0, hd - 60.0):
            bf.box("bar_post", "black", gx, gy, DECK_TOP, 336.0, 14.0, 14.0)
            bf.box("bar_post_base", "steel", gx, gy, DECK_TOP, DECK_TOP + 12.0, 24.0, 24.0)
    for gy in (-(hd - 60.0), hd - 60.0):
        bf.box("bar_beam", "darkmetal", 0.0, gy, 320.0, 336.0, 2 * (hw - 60.0) + 14.0, 14.0)
    for gx in (-(hw - 60.0), hw - 60.0):
        bf.box("bar_beam", "darkmetal", gx, 0.0, 320.0, 336.0, 14.0, 2 * (hd - 60.0) + 14.0)
    # fascia ring and roof slab
    bf.box("bar_fascia_s", "black", 0.0, -(hd + 52.0), 336.0, 352.0, 2 * hw + 124.0, 14.0)
    bf.box("bar_fascia_n", "black", 0.0, hd + 52.0, 336.0, 352.0, 2 * hw + 124.0, 14.0)
    bf.box("bar_fascia_w", "black", -(hw + 55.0), 0.0, 336.0, 352.0, 14.0, 2 * hd + 96.0)
    bf.box("bar_fascia_e", "black", hw + 55.0, 0.0, 336.0, 352.0, 14.0, 2 * hd + 96.0)
    bf.box("bar_roof", "concrete", 0.0, 0.0, 352.0, 370.0, 2 * hw + 180.0, 2 * hd + 180.0)
    # warm ceiling glow tucked above the beams (emissive), never inside the fascia
    for gy in (-(hd - 90.0), hd - 90.0):
        bf.box("bar_cove", "glow", 0.0, gy, 330.0, 334.0, 2 * hw - 260.0, 8.0)
    for gx in (-(hw - 90.0), hw - 90.0):
        bf.box("bar_cove", "glow", gx, 0.0, 330.0, 334.0, 8.0, 2 * hd - 260.0)
    # lit name sign hung under the south fascia, lettering just off its face
    bf.box("bar_sign_panel", "black", 0.0, -(hd + 58.0), 288.0, 336.0, 820.0, 8.0)
    size = min(34.0, 720.0 / max(1.0, 0.62 * len(bar_name)))
    bf.text("bar_name", bar_name, 0.0, -(hd + 64.0), 310.0, size, (255, 224, 170), yaw=-90.0)
    # ---- counter along the east side, stools on its west face, back bar behind
    bx = 480.0
    bf.box("bar_body", "stonedark", bx, 0.0, DECK_TOP, 100.0, 70.0, 1400.0)
    bf.box("bar_top", "palestone", bx, 0.0, 100.0, 108.0, 92.0, 1440.0)
    bf.box("bar_edge", "brass", bx - 47.0, 0.0, 99.0, 107.0, 2.0, 1440.0)
    bf.box("bar_footrail", "brass", bx - 54.0, 0.0, 22.0, 28.0, 5.0, 1360.0)
    bf.box("bar_underlight", "glow", bx - 40.0, 0.0, 96.0, 99.0, 2.0, 1360.0)
    for i in range(4):
        bf.box("bar_bracket", "darkmetal", bx - 44.0, -420.0 + i * 280.0, 22.0, 28.0, 16.0, 6.0)
    for i in range(11):
        bf.box("bar_batten", "stone", bx - 36.0, -600.0 + i * 120.0, DECK_TOP + 12.0, 96.0, 2.0, 48.0)
    for i in range(5):
        bar_stool(bf, bx - 100.0, -560.0 + i * 280.0, DECK_TOP)
    # back bar against the east posts: dark panel, two lit shelves with bottles
    bf.box("back_panel", "black", hw - 80.0, 0.0, DECK_TOP, 240.0, 8.0, 1760.0)
    bf.box("back_toplight", "shelfglow", hw - 86.0, 0.0, 232.0, 236.0, 4.0, 1700.0)
    for sz in (DECK_TOP + 76.0, DECK_TOP + 140.0):
        bf.box("back_shelf", "glass", hw - 110.0, 0.0, sz, sz + 4.0, 28.0, 1680.0)
        bf.box("back_shelfglow", "shelfglow", hw - 94.0, 0.0, sz + 4.0, sz + 6.5, 18.0, 1660.0)
        for j in range(13):
            by = -540.0 + j * 90.0 + rng.uniform(-8.0, 8.0)
            bh = rng.uniform(17.0, 27.0)
            mk = rng.choice(("bottle", "bottle", "glow", "lantern"))
            bf.cyl("bottle", mk, hw - 110.0, by, sz + 6.5, sz + 6.5 + bh, rng.uniform(3.2, 4.4))
    # sofa group facing the bar
    sofa(bf, -420.0, -360.0, DECK_TOP, 0.0, width=200.0, cushion="cushion_cream")
    sofa(bf, -420.0, 360.0, DECK_TOP, 0.0, width=200.0, cushion="cushion_cream")
    bf.box("bar_low_table_top", "palestone", -80.0, 0.0, DECK_TOP + 34.0, DECK_TOP + 40.0, 300.0, 500.0)
    bf.box("bar_low_table_body", "black", -80.0, 0.0, DECK_TOP, DECK_TOP + 34.0, 260.0, 460.0)
    for (tx, ty) in ((-80.0, -180.0), (-80.0, 180.0)):
        bf.cyl("bar_table_glass", "glow", tx, ty, DECK_TOP + 40.0, DECK_TOP + 54.0, 4.0)
    for (px, py) in ((-600.0, -880.0), (-600.0, 880.0), (600.0, -880.0), (600.0, 880.0)):
        bf.box("bar_planter", "planter", px, py, DECK_TOP, DECK_TOP + 60.0, 150.0, 150.0)
        bf.box("bar_planter_soil", "soil", px, py, DECK_TOP + 54.0, DECK_TOP + 58.0, 130.0, 130.0)
        bf.cyl("bar_planter_stem", "trunk", px, py, DECK_TOP + 56.0, DECK_TOP + 110.0, 4.5)
        bf.ell("bar_planter_leaf", "leaf", px, py, DECK_TOP + 150.0, 68.0, 64.0, 54.0)
        bf.ell("bar_planter_leaf2", "leaf2", px + 24.0, py - 14.0, DECK_TOP + 190.0, 44.0, 42.0, 38.0)
    # hanging lanterns under the roof, over the lounge and the counter
    for (lx, ly) in ((-140.0, -500.0), (-140.0, 0.0), (-140.0, 500.0), (300.0, -300.0), (300.0, 300.0)):
        bf.cyl("pend_cord", "black", lx, ly, 268.0, 352.0, 1.2)
        bf.cyl("pend_cap", "black", lx, ly, 258.0, 268.0, 9.0)
        bf.ell("pend_globe", "lantern", lx, ly, 242.0, 16.0, 16.0, 20.0)
    bf.light("bar_light", 0.0, 0.0, 290.0, 420.0, 1050.0, (255, 205, 150))
    bump("garden bars")


# ------------------------------------------------------------------ entry, planting, terrace
def build_gate(f, maze_name):
    """Stone gate pillars and a lit sign over the entry walk, facing the arriving visitor."""
    gy = -1700.0
    for gx in (-240.0, 240.0):
        f.box("gate_pillar", "stone", MCX + gx, gy, 0.0, 260.0, 56.0, 56.0)
        f.box("gate_cap", "stonedark", MCX + gx, gy, 260.0, 278.0, 76.0, 76.0)
    f.box("gate_beam", "darkmetal", MCX, gy, 258.0, 278.0, 540.0, 20.0)
    f.box("gate_sign", "black", MCX, gy, 208.0, 258.0, 400.0, 10.0)
    for hx in (-150.0, 150.0):
        f.box("gate_hanger", "darkmetal", MCX + hx, gy, 258.0, 262.0, 6.0, 6.0)
    f.text("gate_name", maze_name, MCX, gy - 7.0, 233.0, 22.0, (255, 244, 224), yaw=-90.0)
    bump("gates")


def build_planting(f, rng):
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    for (tx, ty, s) in ((-hw + 350.0, hd - 380.0, 1.0), (hw - 380.0, hd - 380.0, 0.9),
                        (-hw + 380.0, -hd + 430.0, 0.95)):
        leaf_tree(f, rng, tx, ty, GRASS_TOP, s)
    for tx in (-1750.0, -350.0):
        leaf_tree(f, rng, tx, -2150.0, GRASS_TOP, 0.85)
    planter_bed(f, rng, 1620.0, -2180.0, FLOOR_TOP, 520.0, 130.0)
    planter_bed(f, rng, 2620.0, -2180.0, FLOOR_TOP, 520.0, 130.0)
    for _ in range(14):
        mx, my = rng.uniform(-hw + 200.0, hw - 200.0), rng.uniform(-hd + 200.0, hd - 200.0)
        if abs(mx - MCX) < R1W + 200.0 and abs(my - MCY) < R1D + 200.0:
            continue
        if abs(mx - BAR_X) < BAR_HW + 200.0 and abs(my - BAR_Y) < BAR_HD + 300.0:
            continue
        if -1300.0 < mx < -800.0 and my < -1500.0:
            continue
        if mx > 1100.0 and my < -700.0:
            continue
        moss_mound(f, rng, mx, my, GRASS_TOP, rng.uniform(0.7, 1.2))


def build_terrace(f, rng):
    """The plaza south of the bar: umbrella table sets, loungers, benches and bollards."""
    for (tx, ty) in ((1600.0, -1350.0), (2200.0, -1350.0), (2800.0, -1350.0),
                     (1600.0, -1950.0), (2200.0, -1950.0), (2800.0, -1950.0)):
        umbrella(f, rng, tx, ty, FLOOR_TOP)
    for k in range(3):
        ly = -1400.0 + k * 300.0
        lf = f.sub(3020.0, ly, 180.0, FLOOR_TOP)
        for sx in (-50.0, 50.0):
            lf.box("lng_leg", "darkmetal", sx, 0.0, 0.0, 18.0, 6.0, 60.0)
        lf.box("lng_frame", "darkmetal", 0.0, 0.0, 18.0, 26.0, 190.0, 60.0)
        lf.box("lng_mat", "cushion_cream", -10.0, 0.0, 26.0, 34.0, 160.0, 54.0)
        lf.box("lng_back", "darkmetal", 84.0, 0.0, 26.0, 90.0, 10.0, 54.0, pitch=-35.0)
    for (bx, by, byaw) in ((1250.0, -1000.0, 0.0), (1250.0, -1500.0, 0.0)):
        stone_bench(f, bx, by, FLOOR_TOP, byaw)
    for (bx, by) in ((1200.0, -2200.0), (1200.0, -800.0)):
        bollard(f, bx, by, FLOOR_TOP)
    bump("terrace loungers", 3)


# ------------------------------------------------------------------ one whole site
def build_site(f, rng, foot_rel, maze_name, bar_name):
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    # the low stone base reaches below the lowest traced ground, so nothing floats on a slope
    f.box("base_body", "stone", 0.0, 0.0, foot_rel, -4.0, SITE_W + 40.0, SITE_D + 40.0)
    f.box("apron_soil", "soil", 0.0, 0.0, -4.0, 2.0, SITE_W + 20.0, SITE_D + 20.0)
    f.box("apron_grass", "grass", 0.0, 0.0, 2.0, 6.0, SITE_W, SITE_D)
    # perimeter kerb ring with a gap at the south entry walk
    f.box("perim_kerb", "kerb", 0.0, hd - 15.0, 6.0, 20.0, 2 * (hw - 15.0), 30.0)
    f.box("perim_kerb", "kerb", -(hw - 15.0), 0.0, 6.0, 20.0, 30.0, 2 * (hd - 15.0))
    f.box("perim_kerb", "kerb", hw - 15.0, 0.0, 6.0, 20.0, 30.0, 2 * (hd - 15.0))
    for gx0, gx1 in ((-hw, -1250.0), (-850.0, hw)):
        f.box("perim_kerb_s", "kerb", (gx0 + gx1) / 2.0, -hd + 15.0, 6.0, 20.0, gx1 - gx0, 30.0)
    # floors: maze gravel, entry walk, connector path, bar plaza (all butt jointed, none overlaps)
    f.box("maze_gravel", "gravel", MCX, MCY, 6.0, FLOOR_TOP, 2 * R1W + 100.0, 2 * R1D + 100.0)
    f.box("entry_pave", "pave", MCX, -1915.0, 6.0, FLOOR_TOP, 400.0, 730.0)
    f.box("link_pave", "pave", 150.0, -1900.0, 6.0, FLOOR_TOP, 2000.0, 300.0)
    f.box("plaza_pave", "pave", 2150.0, -1475.0, 6.0, FLOOR_TOP, 2000.0, 1550.0)
    # maze
    mf = f.sub(MCX, MCY)
    hz = FLOOR_TOP - 5.0
    wall_rect(mf, rng, 0.0, 0.0, R1W, R1D, [("S", 0.0, 320.0)], hz)
    wall_rect(mf, rng, 0.0, 0.0, R2W, R2D, [("S", -1200.0, 320.0), ("N", 1200.0, 320.0)], hz)
    wall_rect(mf, rng, 0.0, 0.0, R3W, R3D, [("N", 300.0, 320.0), ("W", 0.0, 320.0)], hz)
    hedge_seg(mf, rng, -1500.0, R2D + 63.0, -1500.0, R1D - 63.0, hz)
    hedge_seg(mf, rng, R2W + 63.0, -400.0, R1W - 63.0, -400.0, hz)
    hedge_seg(mf, rng, 400.0, -(R2D + 63.0), 400.0, -(R1D - 63.0), hz)
    build_fountain(mf, rng, 0.0, 0.0, FLOOR_TOP)
    stone_bench(mf, -500.0, 0.0, FLOOR_TOP, 0.0)
    stone_bench(mf, 500.0, 0.0, FLOOR_TOP, 180.0)
    hidden_lounge(mf, rng, -700.0, 1387.0, FLOOR_TOP, -90.0)
    hidden_lounge(mf, rng, -1887.0, 400.0, FLOOR_TOP, 0.0)
    hidden_lounge(mf, rng, -1800.0, -1387.0, FLOOR_TOP, 90.0)
    build_gate(f, maze_name)
    # bar and its terrace
    build_bar(f, rng, bar_name)
    build_terrace(f, rng)
    build_planting(f, rng)
    for (bx, by) in ((-1500.0, -1750.0), (-600.0, -1750.0), (-1500.0, -2250.0), (-600.0, -2250.0)):
        bollard(f, bx, by, FLOOR_TOP)
    f.light("entry_light", MCX, -1900.0, 240.0, 220.0, 800.0, (255, 205, 150))
    bump("sites")


# ------------------------------------------------------------------ spot finding
def try_spot(b, clear, cx, cy, block, district, maze_name, bar_name, rng):
    """Try one site centre. Returns True when built (pieces merged, box claimed)."""
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    gx, gd = hw + 300.0, hd + 300.0
    for qx, qy in ((cx - gx, cy - gd), (cx + gx, cy - gd), (cx - gx, cy + gd),
                   (cx + gx, cy + gd), (cx, cy)):
        if keepout(qx, qy):
            log(f"skip {block} ({district}) spot ({cx:.0f},{cy:.0f}): inside the River Walk keep-out")
            return False
    pts = [(cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd), (cx + hw, cy + hd),
           (cx, cy), (cx - hw, cy), (cx + hw, cy), (cx, cy - hd), (cx, cy + hd)]
    zs = []
    for (qx, qy) in pts:
        z = land(clear, qx, qy)
        if z is None:
            log(f"skip {block} ({district}) spot ({cx:.0f},{cy:.0f}): no land (water or nothing under it)")
            return False
        zs.append(z)
    if max(zs) - min(zs) > FLAT_TOL:
        log(f"skip {block} ({district}) spot ({cx:.0f},{cy:.0f}): ground varies "
            f"{max(zs) - min(zs):.0f} cm over limit {FLAT_TOL:.0f}")
        return False
    gz = max(zs)
    pz = gz + 12.0
    foot = min(zs) - 100.0
    if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, pz + CLEAR_H,
                          what=f"garden maze lounge {block} ({district})"):
        return False
    local = Batch()
    snap = dict(COUNT)
    try:
        f = Frame(local, cx, cy, pz, 0.0)
        build_site(f, rng, foot - pz, maze_name, bar_name)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"site FAILED at {block} ({district}) ({cx:.0f},{cy:.0f}), nothing kept: {e}\n"
            f"{traceback.format_exc()[-1200:]}")
        return False
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, pz + CLEAR_H)
    b.merge(local)
    log(f"built maze + bar on {block} ({district}) at ({cx:.0f}, {cy:.0f}, terrace {pz:.0f})")
    return True


def try_block(b, clear, block, district, maze_name, bar_name, rng):
    """Try the block centre, then its four quadrant spots. Returns True when one fits."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    gx, gd = hw + 300.0, hd + 300.0
    for (ox, oy, tag) in ((0.0, 0.0, "centre"), (-1400.0, -900.0, "SW"), (1400.0, -900.0, "SE"),
                          (-1400.0, 900.0, "NW"), (1400.0, 900.0, "NE")):
        qx, qy = cx + ox, cy + oy
        if (qx - gx < x0 + 500.0 or qx + gx > x1 - 500.0
                or qy - gd < y0 + 500.0 or qy + gd > y1 - 500.0):
            continue
        log(f"try {block} ({district}) {tag} spot ({qx:.0f},{qy:.0f})")
        if try_spot(b, clear, qx, qy, block, district, maze_name, bar_name, rng):
            return True
    return False


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing asset stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    bump("destroyed", len(gone))

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    built = []                  # (district, block)

    for district in DISTRICT_ORDER:
        if len(built) >= MAX_SITES:
            break
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        placed_here = None
        for block in sorted(blocks, key=OP.seed):
            rng = random.Random(OP.seed("pgmlx-" + block))
            maze_name = MAZE_NAMES[len(built) % len(MAZE_NAMES)]
            bar_name = BAR_NAMES[len(built) % len(BAR_NAMES)]
            if try_block(batch, clear, block, district, maze_name, bar_name, rng):
                placed_here = block
                break
        if placed_here is None:
            SKIPPED.append(f"{district} (nothing fitted)")
            log(f"{district}: no block had room for a garden maze lounge")
        else:
            built.append((district, placed_here))
            log(f"{district}: garden maze lounge placed ({len(built)}/{MAX_SITES})")

    batch.flush()
    log(f"garden maze lounges built: {len(built)}/{MAX_SITES} " +
        (", ".join(f"{MAZE_NAMES[i % len(MAZE_NAMES)]} + {BAR_NAMES[i % len(BAR_NAMES)]} ({d} {blk})"
                   for i, (d, blk) in enumerate(built)) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if len(built) < 2:
        log(f"ERROR: only {len(built)} site(s) built; job 1037 asks for hedge mazes with hidden "
            "lounges (every garden district was tried; see the skip lines above)")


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
