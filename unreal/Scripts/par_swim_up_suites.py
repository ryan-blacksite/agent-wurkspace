"""par_swim_up_suites: swim-up suites at the resorts (SWARM.md job 667).

SWARM.md job table, row 667, word for word:
"| 667 | `par_swim_up_suites` | Swim-up suites at the resorts: ground-floor rooms with private
terraces that step straight into a long winding pool, loungers, palms | `pswpx_` |
`City/Paradise/SwimUpSuites` |  | open |"

Governing text (the parts that bind this job): the city build-out rules in RULES.md and
SWARM.md "City build-out" / "Outside cleanup" / "Wave 2 (jobs 80-111)" – additions only,
never replace, move, hide or delete anything already built; every spot checked with
`Scripts/city_clear.py` before placing; stay in the job's own places; whites, light/mid
greys, glass, brushed/dark metal, no browns, real proportions, invented names, no people.
The utopia rule (SWARM.md top): add places where people hang out; this job's suites and
their terraces stepping into the pool are exactly that hangout layer. "At the resorts"
is read the way par_grotto_pools and par_cabana_rows read it: the Lagoon Resort district
(ring 3 southwest, `district_plan.theme_blocks("resort")`, job 198's ground) first, then
the Neighborhoods resort apartments (`theme_blocks("neighborhoods")`, job 39 / amenity
job 292's ground). Nothing is hidden by this job (its section lists no hide-not-delete
actors) and the only actors destroyed are this script's own `pswpx_` actors from a
previous run, after every reused material/mesh path has loaded.

What it builds (label prefix pswpx_, folder City/Paradise/SwimUpSuites; existing project
materials and kit meshes only, no new assets): up to five swim-up suite rows – three at
the Lagoon Resort, two in the Neighborhoods – each row on its own stone plinth:
  - a long winding pool (about 34-42 m): pale tiled bed, open water (the city's pool
    water, surface 88 cm over the deck against a 111 cm terrace), stone near/far/end
    walls with pale coping, underwater glow discs, floating rings, a west-end entry
    stair over the end wall with steel rails;
  - a row of ground-floor suites (3-5 per row by size) fronting the pool: white party
    walls, full glass fronts with black mullions, sills, transoms and door handles, a
    warm lit interior panel, bed with pillows/throw, bedside table and lamp globe and a
    sheer curtain seen through the glass, a flat roof slab (dark fascia, soffit glow
    strip underneath) with a plant box and vent per suite, and SUITE n lettering on the
    header facing the pool;
  - a private terrace per suite on a stone podium: privacy fins on the party lines
    (with a shrub planter at each fin foot), aluminium shade slats on posts over the
    terrace front, two loungers facing the water with a side table between them, and
    three pale steps from the terrace edge straight down into the water (the near wall
    and coping are left out over each stair; stone stairs at both podium ends, past
    shortened end fins, give dry access from the decks);
  - round the pool: a paver far deck and end decks, a soil planting strip with palms
    (the real palm mesh when it loads, a built ringed palm otherwise), shrubs and
    flowers, festoon strings on poles along the far deck, far-deck loungers and an
    umbrella facing the water, lanterns at the deck corners, a fire pit with a bench
    on the west end deck, a towel station on the east end deck, a lit name sign by the
    entrance steps down from the plinth, and shadowless warm/cool point lights.

Where (found at run time, nothing guessed): candidate centres on a 3 m lattice inside
the two resort districts' blocks, keeping the footprint and its plinth rim at least
OP.EDGE_KEEP (15 m) inside the block line, the row running parallel to the nearest
block edge so the front faces that street. Spots nearest an existing resort/amenity
water actor (rsrx_/amrsx_/amnbx_/hrsx_/rsrl_/bchrx_/amwpx_/pgrtx_ "water" instances) are
tried first, so each row joins a resort pool neighbourhood that is already there.
Every spot must pass, in order: ground traced at a 4x4 grid under footprint and rim
with at most 300 cm of spread, no existing water under the footprint (centre-distance
check plus a wet-surface trace), no River Walk keep-out point, and a clear
city_clear.Clearance box from under the ground to palm-crown height. The footprint is
claimed before the next site is searched. Sizes fall back 50x23 m, 46x22.5 m, 42x22 m;
a district with no fitting spot is logged and skipped, and the run ends cleanly.

Run in the live editor (PC session only, after the resort districts are built):
    py "Scripts/par_swim_up_suites.py"
Log: par_swim_up_suites.txt next to this script. Safe to re-run (destroys only pswpx_*
first, after materials and meshes have loaded).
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
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

try:
    import rw_keepout as RWK  # noqa: E402 -- import-safe
except Exception:  # noqa: BLE001
    RWK = None

P = "pswpx_"
FOLDER = "City/Paradise/SwimUpSuites"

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
    "bottle_clear": [SF + "MI_SF_Panel_upper", SF + "MI_SF_Glass"],
    "int_lobby": [SF + "MI_SF_Panel_upper", SF + "MI_SF_Glass"],
    "interior_floor": [RB + "M_RB_PathGranite", RB + "M_RB_Pavers"],
    "soffit_glow": ["/Game/Materials/Exterior/M_Ext_WarmDownlight",
                   RB + "M_RB_DownlightDim"],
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
# (district theme, per-site invented names, how many rows to try to build there)
PLAN = [
    ("resort", ["Coral Steps Suites", "The Long Float Suites", "Palma Swim Suites"], 3),
    ("neighborhoods", ["Lagoon Row Suites", "The Terrace Steps"], 2),
]
WATER_PREFIXES = ("rsrx_", "amrsx_", "amnbx_", "hrsx_", "rsrl_", "bchrx_", "amwpx_", "pgrtx_")

LOG = []
COUNT = {}
SKIPPED = []
SITES_BUILT = []
M = {}
WORLD = [None]
WATER_PTS = []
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
CHECK_H = 850.0        # clearance height over the base (palm crowns are the tallest piece)
INSET = OP.EDGE_KEEP   # buildings stay this far inside the block line (15 m)

# Site levels (site-local z, plinth cap top is 0.5): raised wet channel beside a podium
# terrace, the established pattern of the resort pool scripts, tuned so a terrace guest
# steps DOWN into the water.
DECK_TOP = 10.0        # far/end paver decks
BED_TOP = 14.0         # pool bed top
WATER_TOP = 88.0       # water surface (74 cm deep over the bed, 8 cm under the wall tops)
WALL_TOP = 96.0        # pool wall tops (end walls 97, their coping 104: no coplanar laps)
COPING_TOP = 103.0
TERRACE_TOP = 111.0    # podium paver top / suite floor threshold
# Site cross-section (site-local ly, suites at the back, pool in front of them):
SUITE_BACK = -1080.0
SUITE_FRONT = -460.0   # glass line (620 cm suite depth)
TERRACE_EDGE = -140.0  # podium front face = outer face of the near pool wall (320 terrace)
WATER_NEAR = -80.0     # water near edge (near wall is -140..-80, 60 thick)
WALL = 60.0
SW = 780.0             # suite width along the row
STEP_W = 270.0         # terrace stair opening width over the near wall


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


def discover_water():
    """Instance centres of every other resort job's "water" actors, so spots nearest an
    existing resort pool are tried first and spots over existing water are refused.
    Read-only; empty in a level where no resort job has run yet."""
    pts = []
    for a in ea.get_all_level_actors():
        label = a.get_actor_label()
        if not label.startswith(WATER_PREFIXES) or "water" not in label.lower():
            continue
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            try:
                n = c.get_instance_count()
            except Exception:  # noqa: BLE001
                continue
            for i in range(n):
                try:
                    p = c.get_instance_transform(i, True).transform_location(unreal.Vector(0.0, 0.0, 0.0))
                except Exception:  # noqa: BLE001
                    continue
                pts.append((p.x, p.y))
    if len(pts) > 400:
        step = int(math.ceil(len(pts) / 400.0))
        pts = pts[::step]
    WATER_PTS.extend(pts)
    log(f"existing resort water found in level: {len(WATER_PTS)} water instance centres"
        + (" (spots nearest one are tried first)" if pts else "; none found, interior spots first"))


def wet_at(x, y):
    """True when the first real surface traced at (x, y) is water (its actor names water,
    a lagoon or a jet). Own actors are not spawned yet during the search (the batch
    flushes once at the end), so nothing needs ignoring but HLOD stand-ins, skipped here
    the way city_clear.ground skips them. Trace starts at the sky like CC.ground's does
    (that helper is the vetted one for ground height; this only reads the label)."""
    if WORLD[0] is None:
        return False
    ignore = []
    for _ in range(6):
        r = unreal.SystemLibrary.line_trace_single(WORLD[0], unreal.Vector(x, y, 60000.0),
                                                   unreal.Vector(x, y, -20000.0),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
                                                   unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return False
        t = h.to_tuple()
        if not t[0]:
            return False
        a = t[9] if len(t) > 9 else None
        if a is None:
            return False
        if a.get_class().get_name().startswith("WorldPartitionHLOD") or "HLOD" in a.get_actor_label():
            ignore.append(a)
            continue
        lab = a.get_actor_label().lower()
        return ("water" in lab or "lagoon" in lab or "jet" in lab)
    return False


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


NO_SHADOW = ("glow", "lit", "water", "jet", "lens", "neon", "screen", "glass", "bulb", "uplight", "soffit")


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
    """A label unique in the run (a re-run destroys all pswpx_ actors first, so per-run is enough)."""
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


def half_extents(w, d, yaw):
    r = math.radians(yaw)
    return (abs(math.cos(r)) * w + abs(math.sin(r)) * d) / 2.0, (abs(math.sin(r)) * w + abs(math.cos(r)) * d) / 2.0


def sample_ground(clear, cx, cy, w, d, yaw=0.0, n=4):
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
    plinth rim stand on dry ground that varies by no more than slope, no existing water
    under it, no River Walk keep-out point, and nothing in the way up to h above the
    base. None (logged) if none of the first max_tries spots fits."""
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
            elif any(x0 - 300.0 <= px <= x1 + 300.0 and y0 - 300.0 <= py <= y1 + 300.0
                     for (px, py) in WATER_PTS):
                why = "existing water under footprint"
            elif RWK is not None and (RWK.rw_keepout(cx, cy)
                                      or RWK.rw_keepout(x0, y0) or RWK.rw_keepout(x0, y1)
                                      or RWK.rw_keepout(x1, y0) or RWK.rw_keepout(x1, y1)):
                why = "river walk keep-out"
            else:
                wet = False
                for fx in (-0.33, 0.0, 0.33):
                    for fy in (-0.33, 0.0, 0.33):
                        wx, wy = rel(cx, cy, yaw, fx * w, fy * d)
                        if wet_at(wx, wy):
                            wet = True
                            break
                    if wet:
                        break
                if wet:
                    why = "wet surface under footprint"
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
    the block line. The front (+ly local, the pool side) faces the nearest block edge
    and the row runs parallel to it. Sorted nearest an existing resort water centre
    first (buckets of 30 m), then most interior, with a seeded shuffle breaking ties."""
    rng = random.Random(OP.seed("par_swim_up_suites-spots"))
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
                hx, hy = half_extents(w + 2 * RIM, d + 2 * RIM, yaw)
                if cx - hx >= x0 + INSET and cx + hx <= x1 - INSET and cy - hy >= y0 + INSET and cy + hy <= y1 - INSET:
                    if WATER_PTS:
                        near = min(math.hypot(cx - px, cy - py) for (px, py) in WATER_PTS)
                    else:
                        near = 0.0
                    spots.append((cx, cy, yaw, block, edge_dist, rng.random(), near))
                cy += step
            cx += step
    spots.sort(key=lambda s: (int(s[6] // 3000.0), -int(s[4] // 1200.0), s[5]))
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
        flowers = ("flower_white", "flower_red", "flower_gold")
        for i in range(n):
            x = -length / 2.0 + 40.0 + (length - 80.0) * i / max(1, n - 1)
            shrub(pf, x, 0.0, 42.0, h=88.0, yaw=(x * 7.0) % 360.0)
            if i % 2 == 0:      # a flower head at each shrub's south shoulder
                pf.ell("planter_flower", flowers[i % 3], x + 16.0, -width * 0.3, 112.0, 13.0, 11.0, 9.0)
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


def bench(f, lx, ly, z0, face_yaw):
    """A park bench 180 long facing face_yaw: steel slats on black frames, feet on the deck."""
    bf = f.sub(lx, ly, face_yaw + 180.0, z=z0)      # in bf, the sitter faces -x, the back is at +x
    for k in range(3):
        bf.box("bench_seat", "steel", -16.0 + k * 13.0, 0.0, 42.0, 46.0, 10.0, 180.0)
    for k in range(2):
        bf.box("bench_back", "steel", 21.0, 0.0, 58.0 + k * 16.0, 68.0 + k * 16.0, 3.0, 180.0)
    for sy in (-78.0, 78.0):
        bf.box("bench_leg", "black", -14.0, sy, 0.0, 42.0, 7.0, 7.0)
        bf.box("bench_post", "black", 28.0, sy, 0.0, 82.0, 7.0, 7.0)     # behind the back slats
        bf.box("bench_rail", "black", 0.0, sy, 38.0, 44.0, 52.0, 6.0)
    bump("benches")


def side_table(f, lx, ly, z0):
    f.cyl("side_top", "table_top", lx, ly, z0 + 52.0, z0 + 56.0, 30.0)
    f.cyl("side_stem", "black", lx, ly, z0 + 3.0, z0 + 52.0, 3.0)
    f.cyl("side_foot", "black", lx, ly, z0, z0 + 4.0, 20.0)
    f.cyl("side_glass", "bottle_clear", lx + 9.0, ly - 6.0, z0 + 56.0, z0 + 68.0, 3.5)
    bump("side tables")


def fire_pit(f, lx, ly, z0):
    """A stone fire-pit bowl with glowing coals and three round stools facing it."""
    for k in range(10):
        a = k * 36.0
        cx, cy = rel(lx, ly, a, 56.0, 0.0)
        f.boxc("pit_stone", "plinth", cx, cy, z0 + 18.0, 64.0, 16.0, 36.0, yaw=a + 90.0)
    f.cyl("pit_bowl", "black", lx, ly, z0 + 2.0, z0 + 14.0, 46.0)
    f.cyl("pit_coals", "glow", lx, ly, z0 + 14.0, z0 + 22.0, 38.0)
    for k in range(3):
        a = k * 120.0 + 40.0
        cx, cy = rel(lx, ly, a, 118.0, 0.0)
        f.cyl("pit_stool_seat", "dark_metal", cx, cy, z0 + 62.0, z0 + 70.0, 26.0)
        f.cyl("pit_stool_stem", "black", cx, cy, z0 + 4.0, z0 + 62.0, 4.0)
        f.cyl("pit_stool_foot", "black", cx, cy, z0, z0 + 4.0, 18.0)
    f.light("pit_light", lx, ly, z0 + 110.0, 260.0, 700.0, rgb=(255, 190, 120))
    bump("fire pits")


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


# ------------------------------------------------------------------ one swim-up suite row
def pool_width_at(lx, lp):
    """Water width at site-local lx: 400 cm at both ends, two gentle bulges to 490/310
    between, so the far edge winds while the near edge stays straight against the
    terraces (the terraces step straight in)."""
    u = (lx + lp / 2.0) / lp
    return 400.0 + 90.0 * math.sin(4.0 * math.pi * u)


def pool_centre_ly(lx, lp):
    return WATER_NEAR + pool_width_at(lx, lp) / 2.0


def far_edge_ly(lx, lp):
    return WATER_NEAR + pool_width_at(lx, lp)


def build_suite(f, rng, lx_c, idx, cushion):
    """One ground-floor suite and its private terrace, in the site frame (local +lx along
    the row, +ly toward the pool). The suite floor is the podium top (TERRACE_TOP); the
    terrace stair at its centre drops from the terrace edge into the water."""
    sf = f.sub(lx_c, 0.0, 0.0)
    glass_w = SW - 36.0
    # interior first, so the glass sits in front of it with a clear air gap
    sf.box("suite_int_panel", "int_lobby", 0.0, SUITE_BACK + 28.0, TERRACE_TOP, 351.0, SW - 120.0, 8.0)
    sf.box("suite_int_floor", "interior_floor", 0.0, (SUITE_BACK + SUITE_FRONT) / 2.0, TERRACE_TOP - 3.0,
           TERRACE_TOP, SW - 36.0, SUITE_FRONT - SUITE_BACK)
    sf.box("suite_bed_frame", "black", -140.0, SUITE_FRONT - 230.0, TERRACE_TOP, TERRACE_TOP + 25.0, 300.0, 380.0)
    sf.box("suite_bed_mat", "white_panel", -140.0, SUITE_FRONT - 230.0, TERRACE_TOP + 25.0, TERRACE_TOP + 41.0,
           288.0, 368.0)
    for px in (-210.0, -70.0):
        sf.box("suite_pillow", "white_panel", px, SUITE_FRONT - 370.0, TERRACE_TOP + 41.0, TERRACE_TOP + 57.0,
               110.0, 60.0)
    sf.box("suite_throw", THROWS[idx % len(THROWS)], -140.0, SUITE_FRONT - 140.0, TERRACE_TOP + 41.0,
           TERRACE_TOP + 49.0, 288.0, 150.0)
    sf.cyl("suite_side_table", "dark_metal", 120.0, SUITE_FRONT - 330.0, TERRACE_TOP, TERRACE_TOP + 41.0, 26.0)
    sf.ell("suite_lamp", "bulb", 120.0, SUITE_FRONT - 330.0, TERRACE_TOP + 49.0, 10.0, 10.0, 12.0)
    sf.box("suite_curtain", "awning_cream", -(SW / 2.0 - 130.0), SUITE_FRONT - 30.0, TERRACE_TOP + 9.0, 348.0,
           110.0, 6.0)
    # glass front: sill, three panes, mullions, transom, header, door handles
    sf.box("suite_sill", "dark_metal", 0.0, SUITE_FRONT - 4.0, TERRACE_TOP, TERRACE_TOP + 10.0, glass_w, 20.0)
    for k in range(3):
        off = (k - 1) * glass_w / 3.0
        sf.box("suite_glass", "glass", off, SUITE_FRONT - 2.0, TERRACE_TOP + 10.0, 351.0,
               glass_w / 3.0 - 12.0, 4.0)
    for mx in (-glass_w / 2.0, -glass_w / 6.0, 0.0, glass_w / 6.0, glass_w / 2.0):
        sf.box("suite_mullion", "dark_metal", mx, SUITE_FRONT - 4.0, TERRACE_TOP, 351.0, 10.0, 12.0)
    sf.box("suite_transom", "dark_metal", 0.0, SUITE_FRONT - 4.0, 343.0, 351.0, glass_w, 12.0)
    sf.box("suite_header", "stone_cream", 0.0, SUITE_FRONT - 12.0, 351.0, 441.0, glass_w, 28.0)
    for hx in (-18.0, 18.0):                        # door handles on the centre stile, touching the glass
        sf.box("suite_handle", "steel", hx, SUITE_FRONT + 2.0, 200.0, 245.0, 5.0, 5.0)
    f.text("suite_text", f"SUITE {idx + 1}", lx_c, SUITE_FRONT + 14.0, 405.0, 24.0, (255, 238, 205), yaw=90.0)
    # terrace shade: a beam on the fin-end posts carries four aluminium slats; the beam
    # sits under the slats' front ends (slats end at ly -188, beam centre -193)
    sf.box("shade_beam", "dark_metal", 0.0, -193.0, 330.0, 338.0, SW - 12.0, 12.0)
    for k in range(4):
        ly_c = SUITE_FRONT + 42.0 + k * 68.0
        sf.box("shade_slat", "stone_white", 0.0, ly_c, 338.0, 344.0, SW - 12.0, 52.0)
    # terrace stair straight into the water (the near wall/coping gap is built by the
    # pool pieces around STEP_W at this centre): terrace 111 -> 92 -> 64 -> 36 -> bed 14;
    # the treads butt edge to edge from the terrace face (ly -140) into the water
    f.box("terrace_step_top", "coping", lx_c, (TERRACE_EDGE + WATER_NEAR) / 2.0 - 15.0, BED_TOP, 92.0, STEP_W, 90.0)
    f.box("terrace_step_mid", "basin_floor", lx_c, WATER_NEAR + 24.0, BED_TOP, 64.0, STEP_W, 48.0)
    f.box("terrace_step_low", "basin_floor", lx_c, WATER_NEAR + 72.0, BED_TOP, 36.0, STEP_W, 48.0)
    for sx in (-1.0, 1.0):                       # handrails flanking the stair: terrace post, bed post, top bar
        rx = lx_c + sx * (STEP_W / 2.0 + 20.0)
        f.box("step_rail_post", "steel", rx, TERRACE_EDGE - 10.0, TERRACE_TOP, 210.0, 6.0, 6.0)
        f.box("step_rail_post", "steel", rx, WATER_NEAR + 40.0, BED_TOP, 210.0, 6.0, 6.0)
        f.box("step_rail", "steel", rx, (TERRACE_EDGE - 10.0 + WATER_NEAR + 40.0) / 2.0, 204.0, 210.0, 6.0,
              (WATER_NEAR + 40.0) - (TERRACE_EDGE - 10.0))
    # terrace furniture: two loungers facing the water, side table between their heads
    lounger(f, lx_c - 230.0, -300.0, TERRACE_TOP, 90.0, cushion)
    lounger(f, lx_c + 230.0, -300.0, TERRACE_TOP, 90.0, CUSHIONS[(idx + 1) % len(CUSHIONS)])
    side_table(f, lx_c, -345.0, TERRACE_TOP)
    bump("suites")


def build_site(b, clear, s, rng, name):
    """One swim-up suite row on its plinth: winding pool, suite row with private
    terraces stepping in, far deck planting, end decks, sign and lights."""
    f = site_frame(b, s)
    w, d = s["w"], s["d"]
    plinth(f, s)
    lp = w - 800.0                                   # pool length (end decks take the rest)
    n_suites = max(3, min(5, int((lp - 300.0) // SW)))
    rowlen = n_suites * SW
    suite_cx = [-rowlen / 2.0 + SW * (i + 0.5) for i in range(n_suites)]

    # ---- pool channel: bed, open water, far wall+coping, far deck and planting strip,
    # all segmented along the winding centreline (near edge straight, far edge winding)
    nseg = 20
    pts = []
    for i in range(nseg + 1):
        lx = -lp / 2.0 + lp * i / nseg
        pts.append((lx, pool_centre_ly(lx, lp), pool_width_at(lx, lp)))
    for i in range(nseg):
        ax, ay, aw = pts[i]
        bx, by, bw = pts[i + 1]
        mx, my = (ax + bx) / 2.0, (ay + by) / 2.0
        yaw = math.degrees(math.atan2(by - ay, bx - ax))
        seg = math.hypot(bx - ax, by - ay) + 12.0    # 6 cm past each joint: joints closed
        wavg = (aw + bw) / 2.0
        tx, ty = (bx - ax), (by - ay)
        tl = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / tl, tx / tl                   # left of travel: the far (+ly) side
        f.boxc("pool_bed", "basin_floor", mx, my, (0.5 + BED_TOP) / 2.0, seg, wavg + 2 * WALL, BED_TOP - 0.5, yaw=yaw)
        f.boxc("pool_water", "pool_water", mx, my, (BED_TOP + WATER_TOP) / 2.0, seg, wavg, WATER_TOP - BED_TOP, yaw=yaw)
        off = wavg / 2.0 + WALL / 2.0
        f.boxc("pool_wall_far", "basin_wall", mx + nx * off, my + ny * off, (0.5 + WALL_TOP) / 2.0,
               seg, WALL, WALL_TOP - 0.5, yaw=yaw)
        off = wavg / 2.0 + WALL - 5.0
        f.boxc("pool_coping_far", "coping", mx + nx * off, my + ny * off, (WALL_TOP + COPING_TOP) / 2.0,
               seg, 120.0, COPING_TOP - WALL_TOP, yaw=yaw)
        off = wavg / 2.0 + WALL + 210.0
        f.boxc("far_deck", "deck", mx + nx * off, my + ny * off, (0.5 + DECK_TOP) / 2.0,
               seg, 420.0, DECK_TOP - 0.5, yaw=yaw)
        off = wavg / 2.0 + WALL + 420.0 + 130.0
        f.boxc("planting_strip", "soil", mx + nx * off, my + ny * off, (0.5 + 20.0) / 2.0,
               seg, 260.0, 19.5, yaw=yaw)
        gx, gy = mx + nx * (wavg / 2.0 - 25.0), my + ny * (wavg / 2.0 - 25.0)
        f.cyl("pool_glow", "glow", gx, gy, BED_TOP, BED_TOP + 4.0, 8.0)
    bump("pool segments", nseg)

    # ---- near wall and coping: straight pieces between the terrace stair openings
    openings = sorted((cx - STEP_W / 2.0, cx + STEP_W / 2.0) for cx in suite_cx)
    pieces = []
    cur = -lp / 2.0 + WALL
    for (o0, o1) in openings:
        if o0 > cur + 5.0:
            pieces.append((cur, o0))
        cur = max(cur, o1)
    if lp / 2.0 - WALL > cur + 5.0:
        pieces.append((cur, lp / 2.0 - WALL))
    for (a0, a1) in pieces:
        mid = (a0 + a1) / 2.0
        f.box("pool_wall_near", "basin_wall", mid, (TERRACE_EDGE + WATER_NEAR) / 2.0, 0.5, WALL_TOP,
              a1 - a0, WATER_NEAR - TERRACE_EDGE)
        f.box("pool_coping_near", "coping", mid, (TERRACE_EDGE + WATER_NEAR) / 2.0 - 15.0, WALL_TOP, COPING_TOP,
              a1 - a0, 120.0)

    # ---- end walls (tops 1 cm over the side walls, so their laps never flicker) and copings
    far_end = far_edge_ly(lp / 2.0, lp)              # 320: width at the ends is 400
    # west end wall, split for the entry stair gap (ly -15..255); its coping pieces butt
    # the gap and overhang the wall ends (near end to -170, far end to far_end+90)
    for (ly0, ly1) in ((TERRACE_EDGE, -15.0), (255.0, far_end + WALL)):
        f.box("pool_wall_end_w", "basin_wall", -lp / 2.0 + WALL / 2.0, (ly0 + ly1) / 2.0, 0.5, WALL_TOP + 1.0,
              WALL, ly1 - ly0)
    for (cy0, cy1) in ((TERRACE_EDGE - 30.0, -15.0), (255.0, far_end + WALL + 30.0)):
        f.box("pool_coping_end_w", "coping", -lp / 2.0 + WALL / 2.0, (cy0 + cy1) / 2.0, WALL_TOP + 1.0,
              COPING_TOP + 1.0, WALL + 60.0, cy1 - cy0)
    f.box("pool_wall_end_e", "basin_wall", lp / 2.0 - WALL / 2.0, (TERRACE_EDGE + far_end + WALL) / 2.0,
          0.5, WALL_TOP + 1.0, WALL, far_end + WALL - TERRACE_EDGE)
    f.box("pool_coping_end_e", "coping", lp / 2.0 - WALL / 2.0,
          ((TERRACE_EDGE - 30.0) + (far_end + WALL + 30.0)) / 2.0,
          WALL_TOP + 1.0, COPING_TOP + 1.0, WALL + 60.0, far_end + WALL - TERRACE_EDGE + 60.0)
    # west entry stair over the end wall gap: up from the end deck, down into the water
    ey = 120.0                                       # gap centre ly
    f.box("entry_step", "coping", -lp / 2.0 - 117.0, ey, DECK_TOP + 1.0, 24.0, 48.0, STEP_W)
    f.box("entry_step", "coping", -lp / 2.0 - 69.0, ey, DECK_TOP + 1.0, 44.0, 48.0, STEP_W)
    f.box("entry_sill", "basin_floor", -lp / 2.0, ey, DECK_TOP + 1.0, 68.0, 90.0, STEP_W)
    f.box("entry_step_dn", "basin_floor", -lp / 2.0 + 69.0, ey, BED_TOP, 44.0, 48.0, STEP_W)
    for gy in (-9.0, 249.0):
        f.box("entry_rail_post", "steel", -lp / 2.0 - 110.0, gy, DECK_TOP + 1.0, 190.0, 6.0, 6.0)
        f.box("entry_rail_post", "steel", -lp / 2.0 + 40.0, gy, 68.0, 190.0, 6.0, 6.0)
        f.box("entry_rail", "steel", -lp / 2.0 - 35.0, gy, 184.0, 190.0, 300.0, 6.0)
    bump("pool entry stairs")

    # ---- end decks (1 cm over the far deck top, a threshold lip, never coplanar) and
    # the near-side deck strips beyond the podium ends
    for sgn in (-1.0, 1.0):
        f.box("end_deck", "deck", sgn * (lp / 2.0 + 160.0), 220.0, 0.5, DECK_TOP + 1.0, 320.0, 1360.0)
        if (lp - rowlen) / 2.0 > 25.0:
            f.box("near_deck", "deck", sgn * (rowlen / 2.0 + (lp - rowlen) / 4.0), (SUITE_FRONT + TERRACE_EDGE) / 2.0,
                  0.5, DECK_TOP, (lp - rowlen) / 2.0, TERRACE_EDGE - SUITE_FRONT)

    # ---- podium, terrace/interior floor finishes, suite row roof
    f.box("suite_podium", "plinth", 0.0, (SUITE_BACK + TERRACE_EDGE) / 2.0, 0.5, TERRACE_TOP - 3.0,
          rowlen, TERRACE_EDGE - SUITE_BACK)
    f.box("terrace_floor", "deck", 0.0, (SUITE_FRONT + TERRACE_EDGE) / 2.0, TERRACE_TOP - 3.0, TERRACE_TOP,
          rowlen, TERRACE_EDGE - SUITE_FRONT)
    f.box("suite_back_wall", "stone_cream", 0.0, SUITE_BACK + 12.0, TERRACE_TOP, 441.0, rowlen - 18.0, 24.0)
    # dry access to the terraces: stone stairs down both podium ends (the end fins stop
    # short at ly -280, leaving the front corner of each end terrace open to its stair)
    for sgn in (-1.0, 1.0):
        for k in range(4):
            top = TERRACE_TOP - 21.0 * (k + 1)
            f.box("podium_end_step", "plinth_cap", sgn * (rowlen / 2.0 + 17.0 + 34.0 * k),
                  (SUITE_FRONT + TERRACE_EDGE) / 2.0, 0.5, top, 34.0, TERRACE_EDGE - SUITE_FRONT)
        bump("podium end stairs")
    roof_ly0, roof_ly1 = SUITE_BACK - 20.0, SUITE_FRONT + 70.0
    f.box("suite_roof", "stone_white", 0.0, (roof_ly0 + roof_ly1) / 2.0, 441.0, 455.0, rowlen + 90.0,
          roof_ly1 - roof_ly0)
    f.box("roof_fascia", "dark_metal", 0.0, roof_ly1 - 4.0, 430.0, 441.0, rowlen + 90.0, 8.0)
    f.box("soffit_glow", "soffit_glow", 0.0, SUITE_FRONT + 58.0, 436.0, 441.0, rowlen, 10.0)
    for i, lx_c in enumerate(suite_cx):
        sf = f.sub(lx_c, 0.0, 0.0)
        sf.box("roof_plant", "plinth_cap", -180.0, -820.0, 455.0, 498.0, 150.0, 110.0)
        sf.cyl("roof_vent", "dark_metal", 180.0, -700.0, 455.0, 505.0, 22.0)
        sf.cyl("roof_vent_cap", "black", 180.0, -700.0, 505.0, 512.0, 30.0)
        build_suite(f, rng, lx_c, i, CUSHIONS[i % len(CUSHIONS)])
    # party walls, privacy fins, shade posts and fin planters on the boundaries
    for bi in range(n_suites + 1):
        bx = -rowlen / 2.0 + bi * SW
        # at the row ends every piece sits fully on the podium (podium ends at bx): the
        # party wall, fin, shade post and planter shift inward so nothing cantilevers
        # past the podium end over the end-stair treads
        inward = 1.0 if bi == 0 else -1.0 if bi == n_suites else 0.0
        # party walls butt the back wall's front face (ly SUITE_BACK+24), so no rear
        # faces are coplanar; the back wall (rowlen-18) ends inside the end party walls
        f.box("suite_party", "stone_white", bx + inward * 9.0, (SUITE_BACK + 24.0 + SUITE_FRONT) / 2.0, TERRACE_TOP,
              441.0, 18.0, SUITE_FRONT - SUITE_BACK - 24.0)
        fin_front = -280.0 if bi in (0, n_suites) else TERRACE_EDGE   # end fins stop short of the end stairs
        fin_lx = bx + inward * 7.0
        f.box("privacy_fin", "stone_white", fin_lx, (SUITE_FRONT + fin_front) / 2.0, TERRACE_TOP, 301.0, 14.0,
              fin_front - SUITE_FRONT)
        f.box("fin_cap", "dark_metal", fin_lx, (SUITE_FRONT + fin_front) / 2.0, 301.0, 308.0, 22.0,
              fin_front - SUITE_FRONT)
        f.box("shade_post", "dark_metal", bx + inward * 12.0, -193.0, TERRACE_TOP, 338.0, 12.0, 12.0)
        planter(f, bx + inward * 85.0, -200.0, 0.0, 170.0, 110.0, kind="shrub", rng=rng, z0=TERRACE_TOP)
        if bi in (0, n_suites):                     # end walls get a window facing out along the row
            f.box("suite_end_glass", "glass", bx - inward * 2.0, -750.0, 200.0, 330.0, 4.0, 200.0)
            f.box("suite_end_mullion", "dark_metal", bx - inward * 2.0, -750.0, 200.0, 330.0, 6.0, 10.0)
    bump("privacy fins", n_suites + 1)

    # ---- floating rings between the suites, clear of the terrace stairs
    for j, bi in enumerate(range(1, n_suites)):
        lx = -rowlen / 2.0 + bi * SW
        if abs(lx) < lp / 2.0 - 400.0:
            floating_tube(f, lx, pool_centre_ly(lx, lp), WATER_TOP - 4.0, TUBES[j % len(TUBES)], yaw0=lx % 360.0)

    # ---- far deck: loungers facing the water, an umbrella, palms/shrubs in the strip,
    # festoon poles along the deck back edge, corner lanterns
    for j, lx in enumerate((-1400.0, 0.0, 1400.0)):
        lx = max(-lp / 2.0 + 500.0, min(lp / 2.0 - 500.0, lx))
        lounger(f, lx, far_edge_ly(lx, lp) + 270.0, DECK_TOP, -90.0, CUSHIONS[j % len(CUSHIONS)])
    umbrella(f, 700.0, far_edge_ly(700.0, lp) + 270.0, DECK_TOP)
    palm_lxs = [v for v in (-1800.0, -600.0, 600.0, 1800.0) if abs(v) < lp / 2.0 - 350.0]
    for lx in palm_lxs:
        palm(f, rng, lx, far_edge_ly(lx, lp) + 610.0, 20.0, rng.uniform(620.0, 760.0))   # base on the soil top (20)
    sx = -lp / 2.0 + 450.0
    si = 0
    flowers = ("flower_white", "flower_red", "flower_gold")
    while sx < lp / 2.0 - 400.0:
        if all(abs(sx - px) > 320.0 for px in palm_lxs):
            ly = far_edge_ly(sx, lp) + 610.0
            shrub(f, sx, ly, 20.0, h=rng.uniform(80.0, 110.0), yaw=(sx * 7.0) % 360.0)
            if rng.random() < 0.5:
                f.ell("strip_flower", flowers[si % 3], sx + 30.0, ly - 40.0, 105.0, 13.0, 11.0, 9.0)
            si += 1
        sx += 460.0
    pole_lxs = sorted({-lp / 2.0 + 350.0, -lp / 2.0 + 1400.0, lp / 2.0 - 1400.0, lp / 2.0 - 350.0})
    pole_tops = []
    for lx in pole_lxs:
        ly = far_edge_ly(lx, lp) + 455.0
        f.cyl("festoon_pole_base", "black", lx, ly, DECK_TOP, DECK_TOP + 6.0, 13.0)
        f.cyl("festoon_pole", "black", lx, ly, DECK_TOP + 6.0, 380.0, 4.5)
        pole_tops.append(f.at3(lx, ly, 380.0))
        bump("festoon poles")
    for i in range(len(pole_tops) - 1):
        festoon(b, pole_tops[i], pole_tops[i + 1])
    for sgn in (-1.0, 1.0):
        lantern_post(f, sgn * (lp / 2.0 + 220.0), -380.0, DECK_TOP + 1.0)
        lantern_post(f, sgn * (lp / 2.0 + 220.0), 820.0, DECK_TOP + 1.0)

    # ---- west end deck fire pit and bench; east end deck towel station
    fire_pit(f, -lp / 2.0 - 170.0, 480.0, DECK_TOP + 1.0)
    bench(f, -lp / 2.0 - 170.0, 740.0, DECK_TOP + 1.0, -90.0)
    tx, ty = lp / 2.0 + 170.0, 600.0
    for px in (-70.0, 70.0):
        for py in (-130.0, 130.0):
            f.box("towel_post", "black", tx + px, ty + py, DECK_TOP + 1.0, 230.0, 10.0, 10.0)
    f.box("towel_roof", "stone_white", tx, ty, 230.0, 238.0, 210.0, 310.0)
    f.box("towel_counter", "stone_cream", tx, ty, DECK_TOP + 1.0, 96.0, 120.0, 260.0)
    f.box("towel_counter_top", "table_top", tx, ty, 96.0, 103.0, 150.0, 290.0)
    for k in range(3):
        f.box("towel_stack", "white_panel" if k % 2 == 0 else "awning_teal", tx, ty - 80.0 + k * 80.0, 103.0, 129.0,
              56.0, 62.0)
    bump("towel stations")

    # ---- entrance: steps down the far side, name sign on the plinth walkway beside
    # them (past the planting strip's back edge), lights
    steps_down(f, clear, s, 1.0, 420.0, lx=850.0, what=f"{name} plinth steps")
    sign_ly = d / 2.0 + RIM - 130.0
    entrance_sign(f, name, 1350.0, sign_ly)
    f.light("pool_light", 0.0, 120.0, 430.0, 520.0, 1700.0, rgb=(190, 225, 255))
    f.light("terrace_light_w", -rowlen / 4.0, -260.0, 330.0, 320.0, 1150.0)
    f.light("terrace_light_e", rowlen / 4.0, -260.0, 330.0, 320.0, 1150.0)
    f.light("sign_light", 1350.0, sign_ly - 90.0, 240.0, 220.0, 750.0)
    SITES_BUILT.append(f"{name} on {s['block']} at ({s['cx']:.0f},{s['cy']:.0f}) yaw {s['yaw']:.0f} "
                       f"({w / 100:.0f} x {d / 100:.0f} m, {n_suites} suites, pool {lp / 100:.0f} m)")
    log(f"  swim-up suites '{name}' on {s['block']} at ({s['cx']:.0f},{s['cy']:.0f}) yaw {s['yaw']:.0f} "
        f"({w / 100:.0f} x {d / 100:.0f} m, {n_suites} suites, pool {lp / 100:.0f} m)")


def build_place(b, clear, blocks, names, kind):
    """Find and build one swim-up suite row in this district into batch b (its own Batch
    first, merged on success). Sizes fall back in steps; every failed search is logged
    by find_site. A builder that fails leaves its spot claimed, so the next row does
    not retry the same ground, and its partial counts are rolled back. Returns "built",
    "nospace" (every size searched, nothing fit: the caller stops this district rather
    than re-searching the same ground) or "error" (a builder failed on a found spot)."""
    sizes = [(5000.0, 2300.0), (4600.0, 2250.0), (4200.0, 2200.0)]
    for (w, d) in sizes:
        s = find_site(clear, gen_spots(blocks, w, d), w, d, CHECK_H,
                      f"swim-up suites {kind} {w / 100:.0f} x {d / 100:.0f} m", 300.0, 120)
        if s is None:
            continue
        local = Batch()
        rng = random.Random(OP.seed(f"par_swim_up_suites-{s['block']}-{s['cx']:.0f}-{s['cy']:.0f}"))
        nm = names.pop() if names else "The Swim-Up Suites"
        snap = dict(COUNT)
        built_before = len(SITES_BUILT)
        try:
            build_site(local, clear, s, rng, nm)
            claim_site(clear, s)
        except Exception as e:  # noqa: BLE001
            COUNT.clear()
            COUNT.update(snap)
            del SITES_BUILT[built_before:]
            log(f"FAILED swim-up suites '{nm}' on {s['block']}: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"swim-up suites {kind} '{nm}' (error)")
            clear.claim(*rect_bounds(s["cx"], s["cy"], s["w"] + 2 * RIM, s["d"] + 2 * RIM, s["yaw"]),
                        s["mn"] - PLINTH_BELOW, s["base"] + s["h"])
            return "error"
        b.merge(local)
        return "built"
    SKIPPED.append(f"swim-up suites {kind} (no clear spot)")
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
    WORLD[0] = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    clear = CC.Clearance(own_prefix=P, log=log)
    discover_water()
    batch = Batch()
    for (kind, names, count) in PLAN:
        try:
            blocks = DP.theme_blocks(kind)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED listing {kind} blocks: {e}")
            SKIPPED.append(f"swim-up suites {kind} (no blocks)")
            continue
        log(f"district {kind}: blocks {', '.join(blocks)}")
        pool_names = list(names)
        random.Random(OP.seed("par_swim_up_suites-names-" + kind)).shuffle(pool_names)
        for _ in range(count):
            try:
                got = build_place(batch, clear, blocks, pool_names, kind)
            except Exception as e:  # noqa: BLE001
                log(f"FAILED searching for swim-up suites in {kind}: {e}\n{traceback.format_exc()[-1500:]}")
                SKIPPED.append(f"swim-up suites {kind} (search error)")
                got = "error"
            if got == "nospace":
                log(f"no clear spot for another swim-up suite row in {kind} (see skip lines above); "
                    f"stopping this district rather than re-searching the same ground")
                break
            if got == "error":
                log(f"a swim-up suite row failed in {kind} (see above); trying the next row on other ground")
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
