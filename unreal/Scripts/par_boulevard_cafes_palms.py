"""par_boulevard_cafes_palms (job 870): Palm boulevard cafes.

SWARM.md job table, row 870, word for word:
"| 870 | `par_boulevard_cafes_palms` | Palm boulevard cafes: a wide palm-lined boulevard with cafe
terraces down both sides and a central fountain walk | `pbcpx_` |
`City/Paradise/PalmBoulevardCafes` |  | open |"

Governing text (RULES.md "City build-out rules" and SWARM.md Dec 13 utopia / paradise layer 9,
jobs 838-880, which carries the rules of layers 739-758): additions only, never touch what is built;
the ONLY actors destroyed are this job's own `pbcpx_` prefix, at the start of the run, and this job
lists no hide-not-delete actors, so nothing is hidden. Every spot is checked first with
`city_clear.Clearance(own_prefix="pbcpx_")`, stands on `clear.ground(x, y)` (never a guessed height),
is claimed once placed, and is skipped and logged when blocked, steep or ungrounded. Own prefix and
folder, invented names, no people, no real brands, no browns on furniture or facades, never Ryan's
tower, clear of every earlier job's pieces, clear of the River Walk keep-out. No final pass.

What it builds and where (runtime-checked, nothing guessed in advance): one cross street dressed as a
palm boulevard. The street is picked at run time from `outskirts_plan.NEW_CROSS_STREETS`: the streets
that run the whole width of the Northwest blocks (`district_plan.theme_blocks("northwest")`, E-G x
N3-N5), lying between its rows, nearest the district centre -- never the y 34500..37500 street, which
job 68 (`uptown_blvd`, prefix upbx_) already dressed inside Uptown, and never the Strip boulevard.
On the current plan that is the cross street y 46500..49500 (centre 48000) between rows N4 and N5;
its runs inside Northwest are dressed, between the avenues that cross it. Only job 34's sidewalks
(`oroadx_walk_*`, `oroadx_corner_pad`, `oroadx_fillet_pad`) and the centre line of its carriageway
(the median, standing on `oroadx_asph_*` tops) are used, each verified by a downward trace that reads
what the trace stands on; a stretch where job 34's sidewalk or asphalt is not there is skipped and
logged. Job 34's asphalt, kerbs, lamps and trees and job 38's buildings are never touched: a street
slab whose box tops out within 25 cm of a piece's foot is not counted as an obstacle (city_clear
indexes grade slabs by their high end), everything else is checked with city_clear and claimed.

Each run gets, on both sidewalks: a row of tall palms (SM_ext_palm where the mesh loads, a built
leaning trunk-and-fronds palm otherwise) about 12 m apart in stone-framed grates with an in-grade
uplight lens and a narrow shadowless spot washing the trunk; between the palms, alternating black
lantern posts with warm glass and stone-edged clipped hedge beds; and cafe terraces on the back strip
of the sidewalk (a freestanding black pergola with a cream canvas top, a dark stone counter with a
brass foot rail and a lit menu board under an invented name, three marble bistro tables with paired
chairs under cream umbrellas, carved planters with topiary at both ends, an A-frame menu stand, and
festoon lights on sagging wires over the terrace where the air above is clear), leaving a 2.75 m
walking lane by the kerb. Down the carriageway centre runs the fountain walk: a raised pale-stone
median promenade in short level chunks following the asphalt, alternating rectangular fountain
basins (stone rim built as four side pieces round an open centre, dark floor, water filling them,
a centre jet with a foam collar and deck jets, lit from below by emissive lenses) with bench bays
facing the water, small palms in planters between the basins, festoon poles along both edges with
lit wires over the walk, and black bollards closing each median end clear of the crossings. At the
start of the first run, a stone pylon pair carries the boulevard's invented name. Repeated parts are
instanced (one ISM actor per part, mesh and material); existing materials and the one real palm mesh
only, all checked before anything is destroyed, so a missing material stops the run with the old
pbcpx_ build intact and a missing palm mesh only falls back to the built palm.

Run in the live editor (PC session only, after jobs 34 and 38):
    py "Scripts/par_boulevard_cafes_palms.py"
Log: par_boulevard_cafes_palms.txt next to this script. Never saves. Safe to re-run.
Units are cm, z is up.
Model: Muse Ember 1.1 Free.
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
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "pbcpx_"
FOLDER = "City/Paradise/PalmBoulevardCafes"
THEME = "northwest"

PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
# Existing materials only, first choice first. A key with no loadable path stops the run before
# anything is destroyed (RULES.md checklist item 8). Every path was checked under unreal/Content/.
MATS = {
    "pave": [PD + "MI_ParkX_Pave", LX + "M_Lifex_PaverField"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "stone": [PLZ + "M_PLZ_Stone", SF + "MI_SF_Stone"],
    "white": [PLZ + "M_PLZ_White", SF + "MI_SF_PaleStone"],
    "lime": [RB + "M_RBT_Limestone", PLZ + "M_PLZ_Stone"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "black": [LX + "M_Lifex_Black"],
    "dark_metal": [SF + "MI_SF_BlackMetal", PLZ + "M_PLZ_DarkMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "soil": [PLZ + "M_PLZ_Soil", LX + "M_Lifex_Soil"],
    "grass": [PD + "MI_ParkX_Grass"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_Shrub"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "bark": [PD + "MI_ParkX_Bark", PLZ + "M_PLZ_Trunk"],
    "canvas": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "umb_navy": [LX + "M_Lifex_UmbNavy"],
    "umb_sage": [LX + "M_Lifex_UmbSage"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "water": [PLZ + "M_PLZ_Water"],
    "jet": [PLZ + "M_PLZ_Jet"],
    "pool_floor": [SF + "MI_SF_IntDark", PLZ + "M_PLZ_StoneDark"],
    "glow_warm": [SG + "M_SGN_GlowWarm"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "wire": [LX + "M_Lifex_Wire"],
    "charcoal": [SG + "M_SGN_Charcoal"],
    "bench_slat": [PD + "M_ParkX_BenchSlat"],
    "bloom_white": [LX + "M_Lifex_FlowerWhite"],
    "bloom_gold": [LX + "M_Lifex_FlowerGold"],
    "glass": [SF + "MI_SF_Glass"],
    "lantern_glass": [RB + "M_RB_Lantern", SF + "MI_SF_Glass"],
    "lens": [LX + "M_Lifex_BulbWarm"],
}
PALM_MESH = "/Game/Exterior/Props/SM_ext_palm"   # ~9.5 m royal palm, pivot at the base
REAL = {}                                        # mesh key -> StaticMesh, only the ones that exist

# Invented cafe names only (never a real street or business).
CAFE_NAMES = ["CAFE PALMAREAL", "TERRAZZA LUME", "CAFE DELLE PALME", "ALBARE DAWN CAFE",
              "GIARDINO CAFE", "OMBRA CAFE", "LIDO TERRAZZA", "CAFE SOLAIRE",
              "TERRASSE VERDE", "BIANCO BAR", "CAFE MIRASOLE", "OMBRETTA CAFE"]
BLVD_NAME = "PALMAREAL BOULEVARD"

# Job 34's street section (out_roads.py reads the same numbers off city_plan/city_grid).
ROADS = "oroadx_"
WALK_LABELS = tuple(ROADS + k for k in ("walk_x", "walk_y", "corner_pad", "fillet_pad"))
ASPH_LABEL = ROADS + "asph_"
STREET_LABELS = WALK_LABELS + (ASPH_LABEL,)
SURF_TOL = 25.0
HALF_ROAD = 1000.0
WALK_W = 500.0
D_WALK0 = HALF_ROAD + 25.0          # 1025: sidewalk from here ...
D_WALK1 = HALF_ROAD + WALK_W        # 1500: ... to the block line
D_PROBE = 1275.0                    # where the sidewalk is read (its middle)

# The boulevard's own section.
D_TREE = 1150.0                     # palm / lantern / hedge line, the furniture strip by the kerb
D_TER_F, D_TER_B = 1270.0, 1500.0   # cafe terraces: front..back (2.45 m clear to walk by the kerb)
PALM_GAP = 1200.0
PALM_S = (1.35, 1.58)               # SM_ext_palm scale: 13-15 m
PALM_H0, PALM_R0 = 950.0, 230.0     # the mesh's height and crown radius at scale 1 (clearance boxes)
MED_HALF = 210.0                    # fountain-walk median half width
MED_CHUNK = 600.0                   # one level median chunk
MED_FLAT = 30.0                     # max asphalt spread under one chunk (cm)
MED_FROM_JUNCTION = 1400.0          # from a junction edge, clear of zebra and stop bar
MED_FROM_END = 900.0                # at a run end (no junction): bollards close the walk there
SIDE_FROM_JUNCTION = 600.0
SIDE_FROM_END = 400.0
BASIN_EVERY = 2                     # one fountain basin every two chunks (12 m)
TER_LEN = 900.0                     # pergola terrace length: end planters, 3 tables at 240 pitch
TER_PITCH = 240.0
TER_TABLES = 3
TER_GAP = 1600.0                    # at least 16 m between two terraces on one side
TER_MAX = 2                         # per side per run
MAX_SPOTS = 120                     # real spot lights (palm uplights); the rest stays emissive

LOG = []
COUNT = {}
SKIPPED = []
M = {}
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


def load_materials():
    """Existing materials only (and the optional palm mesh). A key with nothing loadable stops the
    run before anything is destroyed; a missing palm mesh only falls back to the built palm."""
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
    if eal.does_asset_exist(PALM_MESH):
        sm = unreal.load_asset(PALM_MESH)
        if sm is not None:
            REAL["palm"] = sm
        else:
            log(f"  note: palm mesh did not load ({PALM_MESH}): built palm used instead")
    else:
        log(f"  note: palm mesh missing ({PALM_MESH}): built palm used instead")
    log(f"materials: {len(M)} existing assets loaded, none created; palm mesh: {'loaded' if 'palm' in REAL else 'built fallback'}")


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
        raise RuntimeError(f"mesh did not load: {mesh} (actor {label})")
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
    if mat is not None:      # a real kit mesh (the palm) keeps its own materials
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    base = mat.get_base_material() if mat is not None and hasattr(mat, "get_base_material") else None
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


NO_SHADOW = ("pave", "glow", "bulb", "lens", "wire", "glass", "lantern", "water", "jet", "bloom", "walk")


class Batch:
    """Queues instances by (part label, mesh, material key), plus its text signs and lights. A run
    builds into its own Batch, merged only when the run finished without an error."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []      # (label, x, y, z, intensity, radius, rgb, cone_degrees)

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, zc, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def bx(self, label, mk, x, y, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        """A box from bottom z0 to top z1 (centre x, y): the usual standing-on-the-walk form."""
        if z1 - z0 < 0.5:
            return
        self.box(label, mk, x, y, (z0 + z1) / 2.0, sx, sy, z1 - z0, yaw, pitch, roll)

    def cyl(self, label, mk, x, y, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, zc, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def cylz(self, label, mk, x, y, z0, z1, r, ry=None):
        self.cyl(label, mk, x, y, (z0 + z1) / 2.0, z1 - z0, r, ry=ry)

    def cone(self, label, mk, x, y, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, zc, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def seg(self, label, mk, p0, p1, r):
        """A z-up cylinder mesh stretched from world point p0 to world point p1 (festoon wires)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1e-6 or r < 0.2:
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self._put(label, CYL, mk, xform((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0,
                                        yaw, pitch, 0.0, r / 50.0, r / 50.0, ln / 100.0))

    def text(self, label, text, x, y, z, yaw, size, rgb=(244, 236, 220)):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        """A warm point light (umbrellas aside, only fountains get these; palms get spots)."""
        self.lights.append((label, x, y, z, float(intensity), float(radius), rgb, None))

    def spot_up(self, label, x, y, z, cd, radius, cone=16.0, color=(255, 196, 130)):
        """An upward spot (street_life's recipe) for a palm trunk wash."""
        self.lights.append((label, x, y, z, float(cd), float(radius), color, float(cone)))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights
        other.q, other.texts, other.lights = {}, [], []

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not (mk is not None and any(w in mk for w in NO_SHADOW))
            ism_actor(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      None if mk is None else M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []
        return n


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (its front is local +x)."""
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


def light_now(label, x, y, z, intensity, radius, rgb, cone):
    """A shadowless warm light. cone None: a point light in a fountain basin; otherwise an upward spot."""
    if cone is None:
        a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
        c = a.point_light_component
        try:
            c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
        except Exception:  # noqa: BLE001
            pass
        folder = FOLDER + "/Lights"
    else:
        a = ea.spawn_actor_from_class(unreal.SpotLight, unreal.Vector(x, y, z),
                                      unreal.Rotator(roll=0.0, pitch=90.0, yaw=0.0))
        c = a.spot_light_component
        for prop, val in (("outer_cone_angle", float(cone)), ("inner_cone_angle", float(cone) * 0.5)):
            try:
                c.set_editor_property(prop, val)
            except Exception as e:  # noqa: BLE001
                log(f"  note: {label}: {prop} not set ({e})")
        folder = FOLDER + "/Lights"
    for prop, val in (("intensity", float(intensity)), ("attenuation_radius", float(radius)),
                      ("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255)),
                      ("cast_shadows", False)):
        try:
            c.set_editor_property(prop, val)
        except Exception as e:  # noqa: BLE001
            log(f"  note: {label}: {prop} not set ({e})")
    a.set_actor_label(P + label)
    a.set_folder_path(folder)
    bump("lights")


# ------------------------------------------------------------------ which street, and its runs
def district_bounds():
    rects = [OP.block(b) for b in DP.theme_blocks(THEME)]
    return (min(r[0] for r in rects), max(r[1] for r in rects), min(r[2] for r in rects), max(r[3] for r in rects))


def pick_street():
    """The Northwest cross street nearest the district centre (run-time pick, logged). Job 68's
    street (y 34500..37500) and the Strip boulevard (y -49500..-46500) are never candidates."""
    x0, x1, y0, y1 = district_bounds()
    cy = DP.DISTRICTS[THEME]["centre"][1]
    cands = [c for c in OP.NEW_CROSS_STREETS
             if c[0] <= x0 + 1.0 and c[1] >= x1 - 1.0 and y0 < (c[2] + c[3]) / 2.0 < y1
             and not (abs(c[2] - 34500.0) < 1.0 and abs(c[3] - 37500.0) < 1.0)
             and not (abs(c[2] + 49500.0) < 1.0 and abs(c[3] + 46500.0) < 1.0)]
    log(f"Northwest blocks span x {x0:.0f}..{x1:.0f}, y {y0:.0f}..{y1:.0f} (centre y {cy:.0f}); "
        "cross streets through them (job 68's and the Strip's excluded): " +
        (", ".join(f"y {c[2]:.0f}..{c[3]:.0f}" for c in cands) or "none"))
    if not cands:
        return None
    c = min(cands, key=lambda s: abs((s[2] + s[3]) / 2.0 - cy))
    log(f"boulevard: NEW_CROSS_STREETS y {c[2]:.0f}..{c[3]:.0f} (centre {(c[2] + c[3]) / 2.0:.0f}), "
        f"the one nearest the district centre; dressed inside Northwest, x {x0:.0f}..{x1:.0f}")
    return c, (x0, x1)


def runs_of(street, span):
    """The street's runs inside the district, split at the avenues that cross it:
    [(s0, s1, at_junction_west, at_junction_east), ...] west to east."""
    vc = (street[2] + street[3]) / 2.0
    cuts = sorted((a[0], a[1]) for a in OP.NEW_AVENUES if a[2] <= vc <= a[3] and a[1] > span[0] and a[0] < span[1])
    out = []
    s = span[0]
    at_west = False
    for a0, a1 in cuts:
        if a0 > s + 1.0:
            out.append((s, a0, at_west, True))
        s = max(s, a1)
        at_west = True
    if span[1] > s + 1.0:
        out.append((s, min(span[1], street[1]), at_west, False))
    return out


def yr(vc, sg, d0, d1):
    a, b = vc + sg * d0, vc + sg * d1
    return (min(a, b), max(a, b))


def in_riverwalk(x0, x1, y0, y1):
    r = DP.RW_SITE
    return x0 < r[1] and r[0] < x1 and y0 < r[3] and r[2] < y1


# ------------------------------------------------------------------ ground and clearance
class Site:
    """Reads job 34's street (the label a downward trace stands on) and wraps city_clear for this run."""

    def __init__(self, C, vc):
        self.C = C
        self.vc = vc
        self._g = {}
        self._w = {}
        self._a = {}
        self._ign = None
        self.world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
        self.spots_used = 0

    def ground(self, x, y):
        k = (int(round(x / 5.0)), int(round(y / 5.0)))
        if k not in self._g:
            self._g[k] = self.C.ground(k[0] * 5.0, k[1] * 5.0)
        return self._g[k]

    def under(self, x, y, top):
        """The label of the actor whose top face is the surface at x, y (top z), or None. Read from a short
        downward trace through that surface (20 cm above to 20 cm below): city_clear leaves every box under
        40 cm tall out of its obstacle index, so job 34's slabs are never in it. Own actors, HLOD stand-ins
        and landscape proxies are traced through, as city_clear's ground() does."""
        if self._ign is None:
            self._ign = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
        ignore = list(self._ign)
        for _ in range(6):
            r = unreal.SystemLibrary.line_trace_single(self.world, unreal.Vector(x, y, top + 20.0),
                                                       unreal.Vector(x, y, top - 20.0),
                                                       unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
                                                       unreal.DrawDebugTrace.NONE, True)
            h = CC.hit_of(r)
            if h is None:
                return None
            t = h.to_tuple()
            if not t[0]:
                return None
            a = t[9] if len(t) > 9 else None
            if a is None:
                return None
            lab = a.get_actor_label()
            if "HLOD" in lab or a.get_class().get_name().startswith("Landscape"):
                ignore.append(a)
                continue
            return lab
        return None

    def walk(self, x, sg):
        """Top of job 34's sidewalk on side sg (-1/+1) at x, or None where it isn't there."""
        k = (int(round(x / 25.0)), sg)
        if k not in self._w:
            xx, y = k[0] * 25.0, self.vc + sg * D_PROBE
            g = self.ground(xx, y)
            lab = self.under(xx, y, g) if g is not None else None
            self._w[k] = g if (lab or "").startswith(WALK_LABELS) else None
        return self._w[k]

    def asph(self, x, v=0.0):
        """(top, label) of job 34's carriageway or junction slab at x, v off the centre line, or (None, why)."""
        k = (int(round(x / 25.0)), int(round(v / 25.0)))
        if k not in self._a:
            xx, y = k[0] * 25.0, self.vc + k[1] * 25.0
            g = self.ground(xx, y)
            lab = self.under(xx, y, g) if g is not None else None
            ok = (lab or "").startswith(ASPH_LABEL)
            self._a[k] = (g, lab) if ok else (None, lab or ("no ground" if g is None else "bare ground"))
        return self._a[k]

    def why(self, x0, x1, y0, y1, z0, z1, on_street=True):
        """What city_clear finds in the box (margin 0), or None. On a street piece (z0 just above the traced
        sidewalk/asphalt top), job 34 slabs of the street whose box tops out within SURF_TOL of z0 are not
        obstacles: on a grade a slab with fill under it is one tall box topping out at its high end."""
        if RWK is not None and RWK.rw_keepout((x0 + x1) / 2.0, (y0 + y1) / 2.0):
            return "River Walk keep-out"
        if in_riverwalk(x0, x1, y0, y1):
            return "River Walk ground"
        why = self.C.blocked_by(x0, x1, y0, y1, z0, z1, margin=0.0)
        if why is None or not on_street or not str(why).startswith(STREET_LABELS):
            return why
        q = (min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1))
        for i in self.C._hits(q, 0.0):
            b, who = self.C.boxes[i]
            if str(who).startswith(STREET_LABELS) and b[5] <= q[4] + SURF_TOL:
                continue
            return who
        return None

    def free(self, x0, x1, y0, y1, z0, z1, on_street=True):
        return self.why(x0, x1, y0, y1, z0, z1, on_street) is None

    def claim(self, x0, x1, y0, y1, z0, z1):
        self.C.claim(x0, x1, y0, y1, z0, z1)


# ------------------------------------------------------------------ small pieces (world axes: the street runs along x)
def palm(B, S, rng, x, y, wt, sg, idx, scale=None):
    """A tall palm in a stone-framed grate with an in-grade uplight on the walkway side; one narrow
    shadowless spot washes the trunk (capped across the run)."""
    s = scale if scale is not None else rng.uniform(*PALM_S)
    B.bx("palm_frame", "lime", x, y, wt - 1.0, wt + 1.2, 136.0, 136.0)
    B.cylz("palm_grate", "black", x, y, wt, wt + 1.8, 56.0)
    if "palm" in REAL:
        # the real mesh carries its own bark/leaf materials (mk None: no slot is overridden)
        B._put("palm", PALM_MESH, None, xform(x, y, wt + 1.0, rng.uniform(0.0, 360.0), 0.0, 0.0, s, s, s))
    else:
        h = PALM_H0 * s
        lean = rng.uniform(-14.0, 14.0)
        B.seg("palm_trunk", "bark", (x, y, wt), (x + lean, y, wt + h), 16.0 * s)
        for j in range(11):
            a = j * (360.0 / 11.0) + rng.uniform(-8.0, 8.0)
            ln = 320.0 * s
            cx = x + lean + math.cos(math.radians(a)) * ln * 0.45
            cy = y + math.sin(math.radians(a)) * ln * 0.45
            B.box("palm_frond", "leaf", cx, cy, wt + h - 40.0, ln, 32.0, 3.0, a, -22.0)
        B.ell("palm_crown", "leaf", x + lean, y, wt + h, 42.0 * s, 42.0 * s, 32.0 * s)
    ly = y + sg * 46.0
    B.cylz("grade_uplight_rim", "black", x, ly, wt + 0.5, wt + 2.2, 7.5)
    B.cylz("grade_uplight_lens", "lens", x, ly, wt + 2.2, wt + 2.4, 5.5)
    if S.spots_used < MAX_SPOTS:
        B.spot_up(f"palm_{idx}", x, ly, wt + 8.0, 220.0, 1600.0, cone=16.0)
        S.spots_used += 1
    return s


def lantern_post(B, x, y, wt):
    """A black classical lantern post, about 4.1 m: square plinth, shaft with collars, warm glass head."""
    B.bx("lantern_plinth", "black", x, y, wt, wt + 32.0, 34.0, 34.0)
    B.ell("lantern_base", "black", x, y, wt + 38.0, 14.0, 14.0, 10.0)
    B.cylz("lantern_shaft", "black", x, y, wt + 32.0, wt + 330.0, 6.5)
    for zc in (wt + 80.0, wt + 300.0):
        B.cylz("lantern_collar", "black", x, y, zc, zc + 7.0, 9.5)
    B.ell("lantern_neck", "black", x, y, wt + 334.0, 9.0, 9.0, 6.0)
    z = wt + 336.0
    B.cylz("lantern_seat", "black", x, y, z, z + 6.0, 9.0)
    B.bx("lantern_floor", "black", x, y, z + 6.0, z + 9.0, 30.0, 30.0)
    B.bx("lantern_glass", "lantern_glass", x, y, z + 9.0, z + 49.0, 27.0, 27.0)
    B.bx("lantern_core", "bulb_warm", x, y, z + 14.0, z + 42.0, 12.0, 12.0)
    for dx in (-14.0, 14.0):
        for dy in (-14.0, 14.0):
            B.cylz("lantern_frame", "black", x + dx, y + dy, z + 6.0, z + 52.0, 1.4)
    B.bx("lantern_cap", "black", x, y, z + 49.0, z + 54.0, 36.0, 36.0)
    B.ell("lantern_roof", "black", x, y, z + 58.0, 17.0, 17.0, 11.0)
    B.ell("lantern_finial", "black", x, y, z + 71.0, 3.5, 3.5, 5.0)


def hedge_bed(B, x, y, wt, length):
    B.bx("bed_edge", "lime", x, y, wt - 2.0, wt + 10.0, length + 16.0, 76.0)
    B.bx("bed_soil", "soil", x, y, wt + 10.0, wt + 11.0, length, 60.0)
    B.bx("bed_hedge", "shrub", x, y, wt + 11.0, wt + 56.0, length - 8.0, 46.0)
    B.bx("bed_hedge_top", "shrub", x, y, wt + 56.0, wt + 60.0, length - 16.0, 38.0)


def topiary(B, x, y, z0, kind, s=1.0):
    if kind == "ball":
        B.cylz("topiary_stem", "bark", x, y, z0, z0 + 18.0 * s, 2.5)
        B.ell("topiary", "shrub", x, y, z0 + 50.0 * s, 32.0 * s, 32.0 * s, 32.0 * s)
    elif kind == "spiral":
        B.cylz("topiary_stem", "bark", x, y, z0, z0 + 132.0 * s, 2.0)
        n = 24
        for i in range(n):
            t = i / (n - 1.0)
            a = t * 3.5 * 2.0 * math.pi
            rh = 20.0 * (1.0 - 0.7 * t) * s
            r = 14.0 * (1.0 - 0.6 * t) * s
            B.ell("topiary", "shrub", x + rh * math.cos(a), y + rh * math.sin(a),
                  z0 + (12.0 + t * 118.0) * s, r, r, r * 0.9)
    elif kind == "cone":
        for r, zc in ((30.0, 26.0), (24.0, 56.0), (17.0, 84.0), (10.0, 106.0), (5.0, 120.0)):
            B.ell("topiary", "shrub", x, y, z0 + zc * s, r * s, r * s, r * s * 1.05)
    else:  # double ball
        B.cylz("topiary_stem", "bark", x, y, z0, z0 + 98.0 * s, 2.5)
        B.ell("topiary", "shrub", x, y, z0 + 30.0 * s, 27.0 * s, 27.0 * s, 25.0 * s)
        B.ell("topiary", "shrub", x, y, z0 + 98.0 * s, 19.0 * s, 19.0 * s, 18.0 * s)


def carved_planter(B, x, y, wt, kind, s=1.0):
    """A carved limestone planter (plinth, panelled body, cornice) with topiary."""
    B.bx("planter_plinth", "lime", x, y, wt, wt + 8.0 * s, 76.0 * s, 76.0 * s)
    B.bx("planter_body", "lime", x, y, wt + 8.0 * s, wt + 58.0 * s, 64.0 * s, 64.0 * s)
    for ux, uy in ((1.0, 0.0), (-1.0, 0.0), (0.0, 1.0), (0.0, -1.0)):
        B.box("planter_panel", "concrete", x + ux * 32.6 * s, y + uy * 32.6 * s, wt + 33.0 * s,
              (1.2 if ux else 44.0) * s, (1.2 if uy else 44.0) * s, 32.0 * s)
    B.bx("planter_cornice", "lime", x, y, wt + 58.0 * s, wt + 65.0 * s, 74.0 * s, 74.0 * s)
    B.bx("planter_soil", "soil", x, y, wt + 66.0 * s, wt + 68.6 * s, 62.0 * s, 62.0 * s)
    topiary(B, x, y, wt + 68.0 * s, kind, s)


def bistro_chair(B, x, y, wt, f):
    """A cream and black bistro chair facing +x (f=+1) or -x (f=-1)."""
    for dx in (-17.0, 17.0):
        for dy in (-17.0, 17.0):
            top = wt + (88.0 if dx * f < 0 else 45.0)
            B.cylz("chair_leg", "black", x + dx, y + dy, wt, top, 1.3)
    B.bx("chair_seat", "canvas", x, y, wt + 44.0, wt + 49.0, 42.0, 42.0)
    B.box("chair_back", "canvas", x - f * 18.0, y, wt + 72.0, 3.0, 38.0, 30.0)
    B.box("chair_rail", "black", x - f * 18.0, y, wt + 88.0, 3.0, 40.0, 2.5)


def bistro_table(B, x, y, wt):
    B.cylz("table_foot", "black", x, y, wt, wt + 2.0, 21.0)
    B.cylz("table_column", "black", x, y, wt + 2.0, wt + 72.0, 3.0)
    B.cylz("table_top", "table_top", x, y, wt + 72.0, wt + 75.0, 30.0)
    B.cylz("table_plate", "white", x - 12.0, y + 14.0, wt + 74.5, wt + 76.5, 11.0)
    B.cylz("table_cup", "white", x + 14.0, y - 12.0, wt + 75.0, wt + 82.0, 3.8)


def umbrella(B, x, y, wt, mk="canvas"):
    """A square market umbrella, 2.3 m, apex 2.55 m up, pole through a weighted base under the table."""
    apex = wt + 255.0
    B.bx("umbrella_base", "black", x, y, wt, wt + 8.0, 44.0, 44.0)
    B.cylz("umbrella_pole", "black", x, y, wt + 8.0, apex + 4.0, 2.4)
    t = math.tan(math.radians(14.0))
    for k in range(4):
        a = math.radians(90.0 * k)
        cx, cy = x + math.cos(a) * 57.5, y + math.sin(a) * 57.5
        B.box("umbrella_canopy", mk, cx, cy, apex - 57.5 * t, 115.0 / math.cos(math.radians(14.0)), 230.0,
              2.5, 90.0 * k, -14.0)
    B.ell("umbrella_finial", "black", x, y, apex + 6.0, 4.0, 4.0, 5.0)


def festoon(B, stats, p0, p1, sag):
    """One sagging run of string lights: a thin black cable in short straight pieces, a warm bulb
    in a black holder every ~40 cm."""
    n = 12
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        pts.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
                    p0[2] + (p1[2] - p0[2]) * t - 4.0 * sag * t * (1.0 - t)))
    for a, b in zip(pts, pts[1:]):
        B.seg("festoon_cable", "wire", a, b, 0.45)
    ln = math.dist(p0[:2], p1[:2])
    nb = max(2, int(ln / 40.0))
    for i in range(1, nb):
        t = i / float(nb)
        x = p0[0] + (p1[0] - p0[0]) * t
        y = p0[1] + (p1[1] - p0[1]) * t
        z = p0[2] + (p1[2] - p0[2]) * t - 4.0 * sag * t * (1.0 - t)
        B.cylz("festoon_holder", "black", x, y, z - 4.0, z, 1.1)
        B.ell("festoon_bulb", "bulb_warm", x, y, z - 7.5, 2.6, 2.6, 3.4)
        stats["festoon_bulbs"] = stats.get("festoon_bulbs", 0) + 1


def pergola_post(B, x, y, wt):
    B.bx("pergola_plate", "black", x, y, wt, wt + 1.5, 22.0, 22.0)
    B.bx("pergola_post", "black", x, y, wt + 1.5, wt + 330.0, 7.0, 7.0)
    B.cylz("pergola_post_ring", "black", x, y, wt + 318.0, wt + 321.0, 5.0)
    B.ell("pergola_post_finial", "black", x, y, wt + 334.0, 5.0, 5.0, 5.0)


def stone_bench(B, x, y, g, along_y):
    sx, sy = (50.0, 180.0) if along_y else (180.0, 50.0)
    for k in (-1.0, 1.0):
        px, py = (x, y + k * 62.0) if along_y else (x + k * 62.0, y)
        B.box("bench_support", "lime", px, py, g + 20.0, (40.0 if along_y else 14.0),
              (14.0 if along_y else 40.0), 40.0)
    B.box("bench_seat", "lime", x, y, g + 45.0, sx, sy, 10.0)


def bollard(B, x, y, g):
    B.cylz("bollard", "black", x, y, g, g + 80.0, 11.0)
    B.cylz("bollard_collar", "brass", x, y, g + 62.0, g + 66.0, 12.2)
    B.ell("bollard_cap", "black", x, y, g + 80.0, 11.0, 11.0, 6.0)


# ------------------------------------------------------------------ cafe terraces
def terrace(S, B, rng, x0, x1, sg, name, wt0, stats, lights):
    """A freestanding pergola cafe terrace on the back strip of one sidewalk. ymid is its table line;
    the counter stands at the back. Chairs face their table along the terrace."""
    vc = S.vc

    def w(x):
        v = S.walk(x, sg)
        return v if v is not None and abs(v - wt0) <= 15.0 else wt0

    ymid = vc + sg * 1380.0
    yback = vc + sg * 1472.0
    yfront = vc + sg * 1312.0
    kinds = ("spiral", "ball", "double", "cone")
    for i, px in enumerate((x0 + 35.0, x1 - 35.0)):
        carved_planter(B, px, ymid, w(px), kinds[(stats.get("terraces", 0) * 2 + i) % 4], 0.9)
        stats["planters"] = stats.get("planters", 0) + 1
    # pergola: four posts, side beams, canvas slats across the top (2.5 cm gaps show the sky)
    for px in (x0 + 12.0, x1 - 12.0):
        for py in (yfront, yback):
            pergola_post(B, px, py, w(px))
    ztop = wt0 + 330.0
    for py in (yfront, yback):
        B.bx("pergola_beam", "black", (x0 + x1) / 2.0, py, ztop, ztop + 8.0, x1 - x0, 6.0)
    nslat = max(3, int((yback - yfront) / 55.0))
    for i in range(nslat):
        py = yfront + (yback - yfront) * (i + 0.5) / nslat if sg > 0 else yback - (yback - yfront) * (i + 0.5) / nslat
        B.bx("pergola_slat", "canvas", (x0 + x1) / 2.0, py, ztop + 8.0, ztop + 10.5, x1 - x0 - 20.0, 34.0)
    # counter at the back, facing the street: dark stone front, pale top, brass rail, menu board
    cx = (x0 + x1) / 2.0
    B.bx("counter_front", "dark_metal", cx, yback - sg * 22.0, wt0, wt0 + 104.0, 520.0, 44.0)
    B.bx("counter_top", "white", cx, yback - sg * 22.0, wt0 + 104.0, wt0 + 110.0, 540.0, 60.0)
    B.bx("counter_rail", "brass", cx, yback - sg * 48.0, wt0 + 20.0, wt0 + 26.0, 500.0, 4.0)
    B.bx("counter_back", "concrete", cx, yback + sg * 2.0, wt0, wt0 + 240.0, 520.0, 4.0)
    my = yback - sg * 3.0
    B.bx("menu_board", "charcoal", cx, my, wt0 + 130.0, wt0 + 205.0, 340.0, 3.0)
    face = -90.0 if sg > 0 else 90.0     # the board's front looks toward the carriageway
    ty = my - sg * 3.2
    B.text("menu", name, cx, ty, wt0 + 168.0, face, 22.0, rgb=(244, 236, 220))
    for gx in (cx - 180.0, cx, cx + 180.0):
        B.cylz("counter_cup", "white", gx, yback - sg * 22.0, wt0 + 109.5, wt0 + 116.5, 3.8)
    # tables, two chairs each facing in along x, an umbrella over every table
    tx = [x0 + 70.0 + TER_PITCH / 2.0 + i * TER_PITCH for i in range(TER_TABLES)]
    umb_mks = ("canvas", "umb_navy", "umb_sage")
    for i, x in enumerate(tx):
        bistro_table(B, x, ymid, w(x))
        for f in (1.0, -1.0):
            ccx = x - f * 52.0
            bistro_chair(B, ccx, ymid + rng.uniform(-4.0, 4.0), w(ccx), f)
        umbrella(B, x, ymid, w(x), umb_mks[i % 3])
        stats["tables"] = stats.get("tables", 0) + 1
    # A-frame menu stand at the front corner, facing the lane
    ax = x0 + 60.0
    ay = yfront - sg * 30.0
    B.box("aframe_board", "charcoal", ax - 15.0, ay, wt0 + 45.0, 4.0, 55.0, 90.0, 0.0, 12.0)
    B.box("aframe_board2", "charcoal", ax + 15.0, ay, wt0 + 45.0, 4.0, 55.0, 90.0, 0.0, -12.0)
    B.text("aframe", name, ax - 20.0, ay, wt0 + 52.0, 180.0, 13.0, rgb=(244, 236, 220))
    # festoon wires on the pergola posts where the air above was checked clear
    if lights:
        def top_at(px, py):
            return w(px) + 319.0
        xa, xb = x0 + 12.0, x1 - 12.0
        for a, b in (((xa, yfront), (xb, yfront)), ((xa, yback), (xb, yback)),
                     ((xa, yfront), (xb, yback)), ((xa, yback), (xb, yfront))):
            festoon(B, stats, (a[0], a[1], top_at(a[0], a[1])), (b[0], b[1], top_at(b[0], b[1])), 30.0)
        stats["festoon_terraces"] = stats.get("festoon_terraces", 0) + 1
    stats["terraces"] = stats.get("terraces", 0) + 1


# ------------------------------------------------------------------ the sidewalks
def dress_side(S, B, rng, run, sg, names, stats, run_name):
    vc = S.vc
    lo, hi = run[0], run[1]
    inset_w = SIDE_FROM_JUNCTION if run[2] else SIDE_FROM_END
    inset_e = SIDE_FROM_JUNCTION if run[3] else SIDE_FROM_END
    zlo, zhi = lo + inset_w, hi - inset_e
    yt = vc + sg * D_TREE
    smax = PALM_S[1]
    R = PALM_R0 * smax
    H = PALM_H0 * smax
    side = "north" if sg > 0 else "south"
    # palms: greedy from the west, about PALM_GAP apart, trunk and crown both clear
    palms = []
    t = zlo + 70.0
    no_walk = 0
    while t <= zhi - 70.0:
        if palms and t - palms[-1] < PALM_GAP:
            t += 50.0
            continue
        wt = S.walk(t, sg)
        if wt is None:
            no_walk += 1
            t += 50.0
            continue
        if S.free(t - 70.0, t + 70.0, yt - 70.0, yt + 70.0, wt + 2.0, wt + 0.62 * H) and \
                S.free(t - R, t + R, yt - R, yt + R, wt + 0.62 * H, wt + H + 60.0):
            stats["palm_idx"] = stats.get("palm_idx", 0) + 1
            palm(B, S, rng, t, yt, wt, sg, stats["palm_idx"])
            S.claim(t - 70.0, t + 70.0, yt - 70.0, yt + 70.0, wt + 2.0, wt + 0.62 * H)
            S.claim(t - R, t + R, yt - R, yt + R, wt + 0.62 * H, wt + H + 60.0)
            palms.append(t)
            stats["palms"] = stats.get("palms", 0) + 1
            t += PALM_GAP
        else:
            t += 50.0
    if no_walk:
        log(f"  {run_name} {side} side: no job 34 sidewalk at {no_walk} points tried for palms")
    # between the palms: lanterns and hedge beds, alternating; long gaps get two or three spots
    spots = []
    for a, b in zip(palms, palms[1:]):
        gap = b - a
        n = 1 if gap < 1800.0 else (2 if gap < 2800.0 else 3)
        spots += [(a + gap * (i + 1) / (n + 1), gap / (n + 1)) for i in range(n)]
    k = 0
    for m, room in spots:
        kind = "lantern" if k % 2 == 0 else "bed"
        done = False
        for off in (0.0, 120.0, -120.0, 240.0, -240.0):
            x = m + off
            wt = S.walk(x, sg)
            if wt is None:
                continue
            if kind == "lantern":
                if S.free(x - 25.0, x + 25.0, yt - 25.0, yt + 25.0, wt + 2.0, wt + 420.0):
                    lantern_post(B, x, yt, wt)
                    S.claim(x - 25.0, x + 25.0, yt - 25.0, yt + 25.0, wt + 2.0, wt + 420.0)
                    stats["lanterns"] = stats.get("lanterns", 0) + 1
                    done = True
            else:
                ln = min(2.0 * room - 2.0 * 68.0 - 2.0 * abs(off) - 60.0, 320.0)
                if ln >= 140.0 and S.free(x - ln / 2.0 - 8.0, x + ln / 2.0 + 8.0, yt - 38.0, yt + 38.0,
                                          wt + 2.0, wt + 62.0):
                    hedge_bed(B, x, yt, wt, ln)
                    S.claim(x - ln / 2.0 - 8.0, x + ln / 2.0 + 8.0, yt - 38.0, yt + 38.0, wt + 2.0, wt + 62.0)
                    stats["hedge_beds"] = stats.get("hedge_beds", 0) + 1
                    done = True
            if done:
                break
        if done:
            k += 1
        else:
            stats["furniture_skipped"] = stats.get("furniture_skipped", 0) + 1
    # cafe terraces on the back strip
    ty0, ty1 = yr(vc, sg, D_TER_F, D_TER_B)
    uy0, uy1 = yr(vc, sg, 1240.0, 1560.0)      # the umbrellas' canopies
    made = 0
    last_end = -1e9
    t = zlo
    while t + TER_LEN <= zhi and made < TER_MAX:
        x0, x1 = t, t + TER_LEN
        if x0 < last_end + TER_GAP:
            t += 100.0
            continue
        w0, w1, wm = S.walk(x0, sg), S.walk(x1, sg), S.walk((x0 + x1) / 2.0, sg)
        if None in (w0, w1, wm) or max(w0, w1, wm) - min(w0, w1, wm) > 12.0:
            t += 100.0
            continue
        wt = max(w0, w1, wm)
        if not (S.free(x0, x1, ty0, ty1, wt + 2.0, wt + 345.0) and
                S.free(x0 + 50.0, x1 - 50.0, uy0, uy1, wt + 200.0, wt + 275.0)):
            t += 100.0
            continue
        name = names.pop(0) if names else "CAFE"
        terrace(S, B, rng, x0, x1, sg, name, wt, stats, lights=True)
        S.claim(x0, x1, ty0, ty1, wt + 2.0, wt + 345.0)
        S.claim(x0 + 50.0, x1 - 50.0, uy0, uy1, wt + 200.0, wt + 275.0)
        log(f"  {run_name} {side} side: terrace '{name}' at x {x0:.0f}..{x1:.0f}")
        made += 1
        last_end = x1
        t = x1 + TER_GAP
    stats["terraces_side"] = stats.get("terraces_side", 0) + made
    return palms


# ------------------------------------------------------------------ the fountain walk (median)
def fountain_basin(B, S, rng, cx, top, stats, tag):
    """One rectangular fountain basin on the median: rim from four side pieces round an open centre,
    dark floor, water below the rim top, a centre jet and four deck jets, foam collars, uplight lenses."""
    vc = S.vc
    L, Wd, rim_h, wall = 520.0, 340.0, 55.0, 26.0
    z0 = top
    # rim walls (open centre: the water and floor show)
    B.bx(f"basin_rim_n_{tag}", "lime", cx, vc + Wd / 2.0 - wall / 2.0, z0 - 6.0, z0 + rim_h, L, wall)
    B.bx(f"basin_rim_s_{tag}", "lime", cx, vc - Wd / 2.0 + wall / 2.0, z0 - 6.0, z0 + rim_h, L, wall)
    B.bx(f"basin_rim_e_{tag}", "lime", cx + L / 2.0 - wall / 2.0, vc, z0 - 6.0, z0 + rim_h, wall, Wd - 2.0 * wall)
    B.bx(f"basin_rim_w_{tag}", "lime", cx - L / 2.0 + wall / 2.0, vc, z0 - 6.0, z0 + rim_h, wall, Wd - 2.0 * wall)
    # coping stones on the rim tops, 0.5 cm proud
    for sgn in (1.0, -1.0):
        B.bx(f"basin_cope_{tag}", "white", cx, vc + sgn * (Wd / 2.0 - wall / 2.0), z0 + rim_h,
             z0 + rim_h + 4.0, L + 8.0, wall + 6.0)
    # dark floor and the water surface inside (water top 8 cm below the rim top, never a hidden slab)
    B.bx(f"basin_floor_{tag}", "pool_floor", cx, vc, z0 - 2.0, z0 + 10.0, L - 2.0 * wall, Wd - 2.0 * wall)
    B.bx(f"basin_water_{tag}", "water", cx, vc, z0 + 8.0, z0 + rim_h - 8.0, L - 2.0 * wall - 4.0,
         Wd - 2.0 * wall - 4.0)
    wz = z0 + rim_h - 8.0
    # centre jet: nozzle ring, a crown of leaning jets and a tall centre shoot, foam collar at the water
    B.cylz(f"basin_nozzle_{tag}", "dark_metal", cx, vc, wz - 4.0, wz + 14.0, 14.0)
    B.ell(f"basin_foam_{tag}", "jet", cx, vc, wz + 1.0, 52.0, 52.0, 5.0)
    for j in range(8):
        a = j * 45.0 + rng.uniform(-5.0, 5.0)
        ar = math.radians(a)
        B.seg(f"basin_arc_{tag}", "jet", (cx, vc, wz + 10.0),
              (cx + math.cos(ar) * 95.0, vc + math.sin(ar) * 95.0, wz + 78.0), 2.2)
        B.ell(f"basin_foam_{tag}", "jet", cx + math.cos(ar) * 95.0, vc + math.sin(ar) * 95.0, wz + 1.0,
              16.0, 16.0, 3.5)
    B.cylz(f"basin_shoot_{tag}", "jet", cx, vc, wz + 10.0, wz + 150.0, 3.2)
    B.ell(f"basin_crown_{tag}", "jet", cx, vc, wz + 152.0, 26.0, 26.0, 12.0)
    # four deck jets near the corners, with foam rings
    for dx in (-L / 2.0 + wall + 45.0, L / 2.0 - wall - 45.0):
        for dy in (-Wd / 2.0 + wall + 45.0, Wd / 2.0 - wall - 45.0):
            B.cylz(f"basin_deckjet_{tag}", "jet", cx + dx, vc + dy, wz + 6.0, wz + 62.0, 2.4)
            B.ell(f"basin_foam_{tag}", "jet", cx + dx, vc + dy, wz + 1.0, 13.0, 13.0, 3.0)
    # submerged uplight lenses on the floor corners (emissive) + one warm point light over the water
    for dx in (-L / 2.0 + wall + 30.0, L / 2.0 - wall - 30.0):
        for dy in (-Wd / 2.0 + wall + 30.0, Wd / 2.0 - wall - 30.0):
            B.cylz(f"basin_lens_{tag}", "lens", cx + dx, vc + dy, wz - 2.0, wz + 0.5, 6.0)
    B.light(f"basin_{tag}", cx, vc, z0 + rim_h + 60.0, 260.0, 1400.0, rgb=(170, 215, 235))
    stats["basins"] = stats.get("basins", 0) + 1


def dress_median(S, B, rng, run, stats, run_name):
    """The central fountain walk: raised stone chunks on the carriageway centre line, fountain basins
    every other chunk, bench bays between them, small median palms in planters, festoon poles and
    wires along both edges, bollards at the ends. Every chunk stands on traced asphalt."""
    vc = S.vc
    inset_w = MED_FROM_JUNCTION if run[2] else MED_FROM_END
    inset_e = MED_FROM_JUNCTION if run[3] else MED_FROM_END
    lo, hi = run[0] + inset_w, run[1] - inset_e
    if hi - lo < MED_CHUNK:
        log(f"  {run_name}: median run too short ({hi - lo:.0f} cm), no fountain walk")
        return
    chunks = []
    x = lo
    while x + MED_CHUNK <= hi + 1.0:
        samples = []
        ok = True
        for sx in (x + 60.0, x + MED_CHUNK / 2.0, x + MED_CHUNK - 60.0):
            top, lab = S.asph(sx, 0.0)
            if top is None:
                ok = False
                samples.append(None)
            else:
                samples.append(top)
        if not ok or max(samples) - min(samples) > MED_FLAT:
            x += MED_CHUNK / 2.0
            continue
        chunks.append((x, x + MED_CHUNK, max(samples) + 18.0, min(samples)))
        x += MED_CHUNK
    if not chunks:
        log(f"  {run_name}: no level asphalt chunk for the fountain walk (traced tops vary or are missing)")
        SKIPPED.append(f"{run_name} median (no level asphalt)")
        return
    # check and claim every chunk first (basin chunks checked to jet height), then build them in one pass
    built = []
    for i, (cx0, cx1, top, low) in enumerate(chunks):
        is_basin = (i % BASIN_EVERY == 0)
        z1 = top + 220.0 if is_basin else top + 90.0
        if not S.free(cx0, cx1, vc - MED_HALF, vc + MED_HALF, low - 20.0, z1):
            log(f"  {run_name}: median chunk at x {cx0:.0f}..{cx1:.0f} not clear "
                f"({S.why(cx0, cx1, vc - MED_HALF, vc + MED_HALF, low - 20.0, z1)})")
            continue
        built.append((cx0, cx1, top, low, is_basin, i))
    for cx0, cx1, top, low, is_basin, i in built:
        z1 = top + 220.0 if is_basin else top + 90.0
        S.claim(cx0, cx1, vc - MED_HALF, vc + MED_HALF, low - 20.0, z1)
        cxm = (cx0 + cx1) / 2.0
        # raised stone walk slab with a granite kerb edge, skirted down past the lowest asphalt sample
        B.bx("median_slab", "pave", cxm, vc, low - 20.0, top, cx1 - cx0, 2.0 * MED_HALF - 12.0)
        for sgn in (1.0, -1.0):
            B.bx("median_kerb", "kerb", cxm, vc + sgn * (MED_HALF - 6.0), low - 20.0, top + 2.0,
                 cx1 - cx0, 12.0)
        stats["median_chunks"] = stats.get("median_chunks", 0) + 1
        if is_basin:
            fountain_basin(B, S, rng, cxm, top, stats, f"{run_name}_{i}")
        else:
            # bench bay facing the next basin: two stone benches on the walk, a planter palm between
            stone_bench(B, cx0 + 150.0, vc - 110.0, top, along_y=False)
            stone_bench(B, cx0 + 150.0, vc + 110.0, top, along_y=False)
            px = cxm + 120.0
            B.bx("median_planter", "lime", px, vc, top, top + 62.0, 110.0, 110.0)
            B.bx("median_planter_soil", "soil", px, vc, top + 56.0, top + 63.0, 92.0, 92.0)
            # small palm in the planter (its crown is inside the chunk's claimed air: checked to +90 only
            # for the bench bay, so the palm's trunk sleeve is claimed separately below)
            if "palm" in REAL:
                s = 0.95
                B._put("median_palm", PALM_MESH, None,
                       xform(px, vc, top + 62.0, rng.uniform(0.0, 360.0), 0.0, 0.0, s, s, s))
                S.claim(px - 60.0, px + 60.0, vc - 60.0, vc + 60.0, top + 62.0, top + 1150.0)
            else:
                h = PALM_H0 * 0.95
                lean = rng.uniform(-10.0, 10.0)
                B.seg("median_palm_trunk", "bark", (px, vc, top + 62.0), (px + lean, vc, top + 62.0 + h), 15.0)
                for j in range(9):
                    a = j * 40.0 + rng.uniform(-8.0, 8.0)
                    ln = 300.0
                    B.box("median_palm_frond", "leaf", px + lean + math.cos(math.radians(a)) * ln * 0.45,
                          vc + math.sin(math.radians(a)) * ln * 0.45, top + 62.0 + h - 38.0, ln, 30.0, 3.0,
                          a, -22.0)
                B.ell("median_palm_crown", "leaf", px + lean, vc, top + 62.0 + h, 40.0, 40.0, 30.0)
                S.claim(px - 60.0, px + 60.0, vc - 60.0, vc + 60.0, top + 62.0, top + 62.0 + h + 60.0)
            if S.spots_used < MAX_SPOTS:
                B.cylz("median_uplight_lens", "lens", px, vc + 52.0, top + 62.0, top + 64.0, 5.5)
                B.spot_up(f"median_palm_{run_name}_{i}", px, vc + 52.0, top + 70.0, 200.0, 1500.0, cone=16.0)
                S.spots_used += 1
            stats["median_palms"] = stats.get("median_palms", 0) + 1
    # festoon poles along both edges of the built walk, wires along each edge and across between basins
    pole_xs = []
    for cx0, cx1, top, low, is_basin, i in built:
        pole_xs.append(((cx0 + cx1) / 2.0, top))
    for (px, top) in pole_xs:
        for sgn in (1.0, -1.0):
            py = vc + sgn * (MED_HALF - 24.0)
            B.cylz("festoon_pole", "black", px, py, top, top + 330.0, 3.5)
            B.cylz("festoon_pole_base", "black", px, py, top, top + 14.0, 9.0)
            B.ell("festoon_pole_finial", "black", px, py, top + 334.0, 5.0, 5.0, 5.0)
            S.claim(px - 8.0, px + 8.0, py - 8.0, py + 8.0, top, top + 340.0)
    for (cx0a, cx1a, _ta, _la, _ia, _na), (cx0b, _cx1b, _tb, _lb, _ib, _nb) in zip(built, built[1:]):
        if cx0b - cx1a > 1.0:      # a skipped chunk: no wire floats over the gap in the walk
            continue
        a = ((cx0a + cx1a) / 2.0, _ta)
        b = ((cx0b + _cx1b) / 2.0, _tb)
        for sgn in (1.0, -1.0):
            py = vc + sgn * (MED_HALF - 24.0)
            z0, z1 = a[1] + 316.0, b[1] + 316.0
            if not S.free(a[0], b[0], py - 12.0, py + 12.0, min(z0, z1) - 40.0, max(z0, z1) + 15.0,
                          on_street=False):
                continue
            S.claim(a[0], b[0], py - 12.0, py + 12.0, min(z0, z1) - 40.0, max(z0, z1) + 15.0)
            festoon(B, stats, (a[0], py, z0), (b[0], py, z1), 26.0)
            stats["median_wires"] = stats.get("median_wires", 0) + 1
        # one cross wire over the walk between the two poles
        py0, py1 = vc - (MED_HALF - 24.0), vc + (MED_HALF - 24.0)
        zm = (a[1] + b[1]) / 2.0 + 316.0
        if S.free(a[0], b[0], py0 - 12.0, py1 + 12.0, zm - 40.0, zm + 15.0, on_street=False):
            S.claim(a[0], b[0], py0 - 12.0, py1 + 12.0, zm - 40.0, zm + 15.0)
            festoon(B, stats, (a[0], py0, a[1] + 316.0), (a[0], py1, a[1] + 316.0), 18.0)
            stats["median_wires"] = stats.get("median_wires", 0) + 1
    # bollards closing both ends of the walk
    for ex, top in ((built[0][0] + 40.0, built[0][2]), (built[-1][1] - 40.0, built[-1][2])):
        for dy in (-120.0, 0.0, 120.0):
            B.cylz("median_bollard", "black", ex, vc + dy, top, top + 80.0, 11.0)
            B.cylz("median_bollard_collar", "brass", ex, vc + dy, top + 62.0, top + 66.0, 12.2)
            B.ell("median_bollard_cap", "black", ex, vc + dy, top + 80.0, 11.0, 11.0, 6.0)
        stats["median_ends"] = stats.get("median_ends", 0) + 1


def name_pylons(S, B, runs, stats):
    """A stone pylon pair with the boulevard's name at the start of the longest run (both faces)."""
    if not runs:
        return
    run = max(runs, key=lambda r: r[1] - r[0])
    vc = S.vc
    for sg in (1.0, -1.0):
        x = run[0] + (SIDE_FROM_JUNCTION if run[2] else SIDE_FROM_END) + 300.0
        y = vc + sg * 1420.0
        wt = S.walk(x, sg)
        if wt is None:
            log(f"  name pylon ({'north' if sg > 0 else 'south'}): no job 34 sidewalk there")
            continue
        if not S.free(x - 20.0, x + 20.0, y - 75.0, y + 75.0, wt + 2.0, wt + 270.0):
            log(f"  name pylon ({'north' if sg > 0 else 'south'}): blocked "
                f"({S.why(x - 20.0, x + 20.0, y - 75.0, y + 75.0, wt + 2.0, wt + 270.0)})")
            continue
        B.bx("pylon_base", "lime", x, y, wt, wt + 14.0, 52.0, 170.0)
        B.bx("pylon_body", "lime", x, y, wt + 14.0, wt + 240.0, 40.0, 150.0)
        B.bx("pylon_cap", "white", x, y, wt + 240.0, wt + 258.0, 52.0, 170.0)
        B.bx("pylon_panel", "charcoal", x, y, wt + 60.0, wt + 200.0, 44.0, 120.0)
        for sgn, yaw in ((1.0, 0.0), (-1.0, 180.0)):
            B.text("pylon", BLVD_NAME, x + sgn * 23.2, y, wt + 130.0, yaw, 10.0, rgb=(244, 236, 220))
        S.claim(x - 26.0, x + 26.0, y - 85.0, y + 85.0, wt + 2.0, wt + 264.0)
        stats["pylons"] = stats.get("pylons", 0) + 1


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched, nothing hidden)")
    clear = CC.Clearance(own_prefix=P, log=log)
    picked = pick_street()
    if picked is None:
        log("no cross street through Northwest to dress; nothing built.")
        return
    street, span = picked
    vc = (street[2] + street[3]) / 2.0
    runs = runs_of(street, span)
    log(f"street runs inside {THEME}: " +
        ", ".join(f"x {a:.0f}..{b:.0f}" for a, b, _, _ in runs))
    S = Site(clear, vc)
    rng = random.Random(OP.seed(P + "boulevard"))
    names = list(CAFE_NAMES)
    rng.shuffle(names)
    batch = Batch()
    stats = {}
    for ri, run_rect in enumerate(runs):
        run_name = f"run{ri + 1}"
        lb = Batch()
        try:
            dress_median(S, lb, rng, run_rect, stats, run_name)
            dress_side(S, lb, rng, run_rect, 1.0, names, stats, run_name)
            dress_side(S, lb, rng, run_rect, -1.0, names, stats, run_name)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED {run_name} (x {run_rect[0]:.0f}..{run_rect[1]:.0f}), nothing from it kept: {e}\n"
                f"{traceback.format_exc()[-1200:]}")
            SKIPPED.append(f"{run_name} (error)")
            continue
        batch.merge(lb)
        log(f"{run_name}: x {run_rect[0]:.0f}..{run_rect[1]:.0f} dressed")
    # name pylons go in their own small batch on the longest run
    pb = Batch()
    try:
        name_pylons(S, pb, runs, stats)
    except Exception as e:  # noqa: BLE001
        log(f"FAILED name pylons, nothing from them kept: {e}\n{traceback.format_exc()[-800:]}")
        pb = Batch()
    batch.merge(pb)
    batch.flush()
    log(f"runs dressed: {len(runs)}; street centre y {vc:.0f}")
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(stats.items())) or "nothing"))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear (city_clear): {clear.skipped}")
    if stats.get("palms", 0) == 0 and stats.get("median_chunks", 0) == 0:
        log("Northwest's street has no traced job 34 sidewalk/asphalt to stand on right now; nothing built.")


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
