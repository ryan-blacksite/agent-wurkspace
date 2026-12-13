"""par_belt_walks: elevated green walks over the city blocks, like a High Line (job 699).

SWARM.md job table, row 699, word for word:
"| 699 | `par_belt_walks` | Elevated green walks over the city blocks (like a high line): a planted
walkway on steel legs, benches, lookouts, a kiosk at each stair | `pbltx_` |
`City/Paradise/BeltWalks` |  | open |"

Governing text (SWARM.md top and RULES.md "City build-out rules"): Ryan's utopia rule ("tons of
places to hang out ... all loaded with places to hang out and enjoy the ambiance"), additions
only, never move/hide/delete anything already built, every spot checked with
`city_clear.Clearance(own_prefix=...)` first, stand things on `clear.ground(x, y)`, invented
names only, no people, no real brands, no browns. The look is the city build-out look: whites,
light and mid greys, glass, brushed and dark metal, no browns.

What it builds (label prefix pbltx_, folder City/Paradise/BeltWalks; engine shapes and existing
materials/meshes only, no new assets, nothing hidden, nothing removed except its own prefix):

- THE MERIDIAN BELT: one level rectangular loop over the downtown blocks (city_plan columns
  B and C, rows N1 and S1), following the street centrelines between avenue A-B and avenue C-D
  (x -17830..-41830) and the cross streets either side of the AXIS (y -12000..12000), about
  960 m round. Deck top is the traced street median + 1500 cm (about 15 m up, like the Neon
  catwalk), checked segment by segment with Clearance; a blocked segment is skipped and logged
  and its built neighbours get finished end screens, never a raw cut.
- A spur east along the AXIS boulevard from the loop's east leg to a terminus lookout over the
  Paseo promenade (its centre, x -6330, clear of the storefront podium face), looking toward
  Ryan's tower plaza (the protected rect starts at x -3330, so the spur never touches it).
- Cross-section (about 9.8 m wide overall): stone paver slab on dark steel edge girders, raised
  planted beds along both edges (steel edging, dark soil, real SM_ext_shrub planting, flower
  dots), glass balustrades with brushed-steel top rails, path bollard lights at bed level, and
  benches facing out over the street every ~24 m.
- Steel legs: portal frames every ~28 m - a pair of steel columns on the sidewalks at the
  street edges (never in a carriageway lane, never in a junction) with plinths, base plates,
  collars, haunch blocks and a crossbeam under the girders. Each footing is traced and checked;
  a blocked pair tries small shifts along the street, then is skipped and the longer span logged.
- Planted trees in the beds at the leg stations: a steel planter with a real SM_ext_palm scaled
  from its own bounds, alternating sides.
- Lookouts: the four loop corners (11 m platforms with L planters, palms, benches facing out,
  lantern posts and festoon lights), the AXIS junction platform, and the Paseo terminus
  (benches facing the promenade and tower, an overhead gateway sign "PASEO LOOKOUT").
- Three stairs (south leg, north leg, spur), each found at run time: a side landing bay off the
  deck over the outer sidewalk, then a straight flight descending along the sidewalk with real
  treads (equal risers), stringers, handrails, support posts and a bottom slab. The search
  tries shifts along the street, both sides and both descent directions; the first whose whole
  volume is clear of junctions, the River Walk keep-out and every existing obstacle wins. A kiosk at
  each stair foot (glass pavilion, serving hatch toward the stair, lit back shelf with bottles,
  invented-name fascia sign, menu board, stools, planter), also found by clearance search.
- Signs: lit TextRender names at each stair top ("TO STREET"), each stair foot, the junction
  ("THE MERIDIAN BELT"), the terminus gateway, and each kiosk fascia. Warm point lights only
  at lookouts, stair tops and kiosks: at most 12, none casting shadows; everything else is
  emissive globes and strips on the existing glow materials.

Safety (Ryan: "Be careful they don't destroy any of the city that's already built"): the only
actors destroyed are pbltx_*, at the start. Nothing existing is moved, hidden, re-materialed
or destroyed. Every segment, node, column footing, stair and kiosk is checked with
Clearance.is_clear (or blocked_by while searching) before anything is queued for it, and the
chosen boxes are claimed so this run's own later pieces do not land on them.

Run in the live editor (PC session only):
    py "Scripts/par_belt_walks.py"
Log: par_belt_walks.txt next to this script. Safe to re-run: destroys every pbltx_ actor first.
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

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "pbltx_"
FOLDER = "City/Paradise/BeltWalks"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
MESH_PALM = "/Game/Exterior/Props/SM_ext_palm"      # pivot at the base, height read from bounds
MESH_SHRUB = "/Game/Exterior/Props/SM_ext_shrub"    # planted from its own bounds, floor-anchored

LX = "/Game/City/StreetLife/"
PLZ = "/Game/City/Plazas/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
FN = "/Game/City/Furniture/"
MATS = {
    "deck": [PLZ + "M_PLZ_Stone"],
    "dark": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "black": [PLZ + "M_PLZ_Black", SF + "M_SF_BlackMetal"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "glass": [SF + "M_SF_Glass", FN + "M_Furn_Glass"],
    "flower": [LX + "M_Lifex_FlowerWhite", LX + "M_Lifex_UmbCream"],
    "planter": [LX + "M_Lifex_PlanterStone", PLZ + "M_PLZ_Stone"],
    "bulb": [LX + "M_Lifex_BulbWarm", SG + "M_SGN_GlowWarm"],
    "glow": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_CounterGlow"],
    "signface": [SG + "M_SGN_GlowWhite"],
    "white": [FN + "M_Furn_White", PLZ + "M_PLZ_White"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"
NO_SHADOW = ("glass", "glow", "bulb", "signface")
WARM = (255, 214, 170)

# ------------------------------------------------------------------ route (from city_plan, no copied numbers)
def _ctr(a, b):
    return (a + b) / 2.0


AVE_X = [_ctr(a[0], a[1]) for a in CP.AVENUES]           # -17830, -29830, -41830, -53830
CROSS_Y = [_ctr(s[2], s[3]) for s in CP.CROSS_STREETS]   # 24000, 12000, 0, -12000, -24000, -36000
AE, AW = AVE_X[0], AVE_X[2]
CN, CS = CROSS_Y[1], CROSS_Y[3]
AXIS_Y = _ctr(CP.AXIS[2], CP.AXIS[3])
TERM_X = _ctr(CP.PASEO_WALK[0], CP.PASEO_WALK[1])         # promenade centre (-6330), clear of the podium face
PASEO_X = _ctr(CP.PASEO_ROAD[0], CP.PASEO_ROAD[1])        # tram median, for junction avoidance
WATER_TOL = 5.0

NODES = {
    "SW": {"x": AW, "y": CS, "kind": "corner", "ox": -1.0, "oy": -1.0, "hx": 550.0, "hy": 550.0},
    "SE": {"x": AE, "y": CS, "kind": "corner", "ox": 1.0, "oy": -1.0, "hx": 550.0, "hy": 550.0},
    "NE": {"x": AE, "y": CN, "kind": "corner", "ox": 1.0, "oy": 1.0, "hx": 550.0, "hy": 550.0},
    "NW": {"x": AW, "y": CN, "kind": "corner", "ox": -1.0, "oy": 1.0, "hx": 550.0, "hy": 550.0},
    "J": {"x": AE, "y": AXIS_Y, "kind": "junction", "ox": 0.0, "oy": 0.0, "hx": 600.0, "hy": 600.0},
    "T": {"x": TERM_X, "y": AXIS_Y, "kind": "terminus", "ox": 0.0, "oy": 0.0, "hx": 650.0, "hy": 750.0},
}


def _leg(lid, name, a, b):
    """A leg between two nodes; the straight run starts/ends at the node platforms' edges."""
    na, nb = NODES[a], NODES[b]
    yaw = math.degrees(math.atan2(nb["y"] - na["y"], nb["x"] - na["x"]))
    ln = math.hypot(nb["x"] - na["x"], nb["y"] - na["y"])
    key = "hx" if abs(nb["x"] - na["x"]) >= abs(nb["y"] - na["y"]) else "hy"
    return {"id": lid, "name": name, "a": a, "b": b, "ox": na["x"], "oy": na["y"],
            "yaw": yaw, "ln": ln, "a0": na[key], "a1": ln - nb[key]}


LEGS = [
    _leg("south", "south leg", "SW", "SE"),
    _leg("east_s", "east leg south", "SE", "J"),
    _leg("east_n", "east leg north", "J", "NE"),
    _leg("north", "north leg", "NE", "NW"),
    _leg("west", "west leg", "NW", "SW"),
    _leg("spur", "Paseo spur", "J", "T"),
]
LEG_BY_ID = {lg["id"]: lg for lg in LEGS}
# node -> [(leg id, "a" if the node is the leg origin else "b", direction yaw out of the node)]
INCIDENTS = {}
for _lg in LEGS:
    INCIDENTS.setdefault(_lg["a"], []).append((_lg["id"], "a", _lg["yaw"]))
    INCIDENTS.setdefault(_lg["b"], []).append((_lg["id"], "b", _lg["yaw"] + 180.0))

# deck cross-section (cm): v across the walkway (+ to the left of travel), z up from deck top
DECK_RISE = 1500.0        # deck top above the traced street median
SEG_LEN = 1200.0          # segment length along a leg
PAIR_EVERY = 2800.0       # portal leg-pair spacing along a leg
COL_V = 1320.0            # column centreline offset from the street centre (on the sidewalk)
MAX_LIGHTS = 12

# stair geometry
LAND_LEN = 700.0          # landing bay length along the leg
FLIGHT_VC = 1220.0        # flight band centre offset (sidewalk band)
FLIGHT_W = 230.0
LAND_OUT = 1340.0         # landing outer edge offset

# junction squares columns/stairs/kiosks must stay out of (street intersections on the route)
JUNCTIONS = [(ax, cy) for ax in AVE_X + [PASEO_X] for cy in CROSS_Y]
JUNC_HALF = 1700.0

LOG = []
COUNT = {}
SEQ = {"text": 0, "light": 0}
M = {}
MESH_H = {}
ZD = [CP.G + DECK_RISE]        # deck top z (set at run time from traced ground)
GMED = [CP.G]                  # traced street median ground z
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

SEG = {}        # leg id -> [{"u0","u1","built"}]
NODE_BUILT = {}
PAIRS = {}      # leg id -> [(u, gz_left, gz_right)]
TREES = {}      # leg id -> [(u, side)]
STAIRS = []     # chosen stair dicts
SUPPRESS = {}           # (leg id, segment index, side) -> landing u range (bed suppressed, rail spans kept)
STAIR_RANGES = {}       # leg id -> [(u0, u1, side)]
KIOSK_FOOT = []         # (x0, x1, y0, y1) kiosk footprints, for leg-pair avoidance


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


# ------------------------------------------------------------------ materials and meshes
def load_materials():
    """Existing materials only, first choice first. A missing key stops the run before
    anything is destroyed (RULES.md checklist item 8)."""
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
        raise RuntimeError(f"required asset missing: {TEXT_MAT}")
    for name, path in (("palm", MESH_PALM), ("shrub", MESH_SHRUB)):
        if not eal.does_asset_exist(path):
            raise RuntimeError(f"required mesh missing: {path}")
        bb = unreal.load_asset(path).get_bounding_box()
        h = bb.max.z - bb.min.z
        if h <= 0:
            raise RuntimeError(f"mesh {path} has no height in its bounds")
        MESH_H[name] = h
    log(f"materials: {len(M)} existing assets loaded, none created; palm {MESH_H['palm']:.0f} cm, "
        f"shrub {MESH_H['shrub']:.0f} cm at scale 1 (read from bounds)")


# ------------------------------------------------------------------ instancing (canopy-walk pattern)
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh) if isinstance(mesh, str) else mesh
    if sm is None:
        raise RuntimeError(f"mesh for {label} did not load")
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM, or PIE aborts
    for m_ in comp.get_materials():
        if m_ is None:
            continue
        try:
            base = m_.get_base_material()
        except Exception:  # noqa: BLE001
            base = None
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


_BB = {}


def mesh_bb(path):
    if path not in _BB:
        _BB[path] = unreal.load_asset(path).get_bounding_box()
    return _BB[path]


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    box/cyl take centre z plus full sizes; frames convert z0/z1 to centres."""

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

    def ell(self, label, mk, x, y, zc, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, zc, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, mk, path, x, y, z_floor, yaw=0.0, s=1.0):
        """A real project mesh, its lowest bound point on z_floor, scaled s (own materials when mk is None)."""
        bb = mesh_bb(path)
        if s < 0.01:
            return
        self._put(label, path, mk, xform(x, y, z_floor - bb.min.z * s, yaw, 0.0, 0.0, s, s, s))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=WARM):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items(), key=lambda kv: (kv[0][0], str(kv[0][2]))):
            shadow = not any(w in (mk or "") for w in NO_SHADOW)
            mname = mk if mk else "own"
            ism_actor(f"{label}_{mname}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      M[mk] if mk else None, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        bump("instances", n)
        bump("ism_actors", len(self.q))
        self.q, self.texts, self.lights = {}, [], []
        return n


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (+x local at yaw 0)."""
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
    try:
        c.set_editor_property("text_material", unreal.load_asset(TEXT_MAT))
    except Exception as e:  # noqa: BLE001
        log(f"  text material not set for {label}: {e}")
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + f"{label}_{SEQ['text']}")
    SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


_capped = [False]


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


def yaw_of(dx, dy):
    return math.degrees(math.atan2(dy, dx))


class Frame:
    """A local frame: lx forward, ly left, oz the deck/ground height the parts stand on.
    Parts take z0..z1 (heights above oz) unless *c (a centre height above oz)."""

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

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, lx, ly, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def mesh(self, label, mk, path, lx, ly, z_floor, yaw=0.0, s=1.0):
        x, y = self.world(lx, ly)
        self.b.mesh(label, mk, path, x, y, self.oz + z_floor, self.yaw + yaw, s)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=WARM):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)


def leg_frame(b, leg):
    return Frame(b, leg["ox"], leg["oy"], ZD[0], leg["yaw"])


def leg_point(leg, u, v):
    return rel(leg["ox"], leg["oy"], leg["yaw"], u, v)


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


def rects_overlap(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]


def in_junction(x, y, half=85.0):
    """True when a square of the given half-size at x, y touches a junction square."""
    sq = (x - half, x + half, y - half, y + half)
    for ax, cy in JUNCTIONS:
        if rects_overlap(sq, (ax - JUNC_HALF, ax + JUNC_HALF, cy - JUNC_HALF, cy + JUNC_HALF)):
            return True
    return False


def box_hits_junction(box):
    for ax, cy in JUNCTIONS:
        if rects_overlap(box, (ax - JUNC_HALF, ax + JUNC_HALF, cy - JUNC_HALF, cy + JUNC_HALF)):
            return True
    return False


# ------------------------------------------------------------------ small parts
def lantern_post(b, x, y, z0, tag, h=300.0):
    """A lantern post on a deck: slim stem, warm globe, cap (emissive, never a real light)."""
    b.cyl(tag + "post", "dark", x, y, z0 + h / 2.0, h, 6.0)
    b.ell(tag + "globe", "bulb", x, y, z0 + h + 12.0, 12.0, 12.0, 14.0)
    b.cyl(tag + "cap", "dark", x, y, z0 + h + 28.0, 6.0, 9.0)
    bump("lantern posts")


def festoon(b, x0, y0, z0, x1, y1, z1, sag=55.0, step=240.0):
    """A sagging wire with warm bulbs between two points (above head height).
    Positive pitch raises the +x (yaw) end, so pitch is +atan2(dz, run)."""
    ln = math.hypot(x1 - x0, y1 - y0)
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        hl = math.hypot(dx, dy)
        if hl < 0.5:
            continue
        b.box("fest_wire", "black", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, dz), 1.4, 1.4, math.degrees(math.atan2(dy, dx)),
              math.degrees(math.atan2(dz, hl)))
    for p in pts[1:-1]:
        b.cyl("fest_holder", "black", p[0], p[1], p[2] - 0.25, 3.5, 1.2)
        b.ell("fest_bulb", "bulb", p[0], p[1], p[2] - 7.0, 3.4, 3.4, 4.6)
    bump("festoon spans")


def build_bench(b, ox, oy, oz, yaw, tag):
    """A modern bench facing +x local (seat, backrest panel with steel cap, frame legs,
    armrests): solid-surface seat, dark metal frame."""
    f = Frame(b, ox, oy, oz, yaw)
    f.box(tag + "seat", "white", 0.0, 0.0, 42.0, 52.0, 48.0, 190.0)
    f.box(tag + "back", "dark", -27.0, 0.0, 52.0, 98.0, 10.0, 190.0)
    f.boxc(tag + "backcap", "steel", -27.0, 0.0, 102.0, 13.0, 194.0, 8.0)
    for ly in (-78.0, 78.0):
        f.box(tag + "leg", "dark", -2.0, ly, 0.0, 42.0, 40.0, 10.0)
        f.box(tag + "foot", "dark", -2.0, ly, 0.0, 5.0, 52.0, 16.0)
        f.box(tag + "arm", "dark", 0.0, ly * 1.18, 64.0, 70.0, 46.0, 8.0)
        f.box(tag + "armpost", "dark", 16.0, ly * 1.18, 42.0, 64.0, 8.0, 8.0)
    bump("benches")


def sign_board(b, cx, cy, zc, facing_yaw, w, h, text, size, tag):
    """Board box plus lit text just proud of its front face (never inside the board)."""
    b.box(tag + "board", "black", cx, cy, zc, 6.0, w, h, yaw=facing_yaw)
    r = math.radians(facing_yaw)
    b.text(tag + "txt", text, cx + math.cos(r) * 5.5, cy + math.sin(r) * 5.5, zc, facing_yaw, size, WARM)


def planter_palm(f, lx, ly, z0, rng, h=None):
    """A steel tree planter in a bed, with a real palm scaled from its bounds."""
    f.box("tree_planter", "dark", lx, ly, z0, z0 + 54.0, 176.0, 150.0)
    f.box("tree_soil", "soil", lx, ly, z0 + 54.0, z0 + 60.0, 150.0, 124.0)
    hh = h if h else rng.uniform(340.0, 440.0)
    f.mesh("palm", None, MESH_PALM, lx, ly, z0 + 60.0, yaw=rng.uniform(0.0, 360.0), s=hh / MESH_H["palm"])
    f.cyl("palm_uplight", "glow", lx, ly, z0 + 58.0, z0 + 63.0, 21.0)
    bump("deck palms")


def bed_shrubs(f, rng, u0, u1, side, tree_us):
    """Real shrub meshes along a bed (soil top at z 26 in the leg frame), with flower dots.
    Skips spots near a tree planter station on this side."""
    vc = side * 363.0
    u = u0 + 85.0
    while u < u1 - 55.0:
        if not any(side == ts and abs(u - tu) < 150.0 for (tu, ts) in tree_us):
            hh = rng.uniform(62.0, 92.0)
            f.mesh("shrub", None, MESH_SHRUB, u, vc, 26.0, yaw=rng.uniform(0.0, 360.0),
                   s=hh / MESH_H["shrub"])
            bump("shrubs")
            if rng.random() < 0.35:
                f.ell("flower", "flower", u + rng.uniform(-20.0, 20.0), vc + rng.uniform(-12.0, 12.0),
                      26.0 + hh * 0.62, 9.0, 9.0, 7.0)
                bump("flower clusters")
        u += rng.uniform(135.0, 170.0)


# ------------------------------------------------------------------ deck segments
def segment_box(leg, u0, u1):
    pts = [leg_point(leg, u, v) for u in (u0, u1) for v in (-520.0, 520.0)]
    return (min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts),
            ZD[0] - 185.0, ZD[0] + 140.0)


def build_segment(b, leg, idx, u0, u1, rng):
    f = leg_frame(b, leg)
    uc = (u0 + u1) / 2.0
    ln = u1 - u0
    tag = f"{leg['id']}{idx:02d}_"
    f.box(tag + "slab", "deck", uc, 0.0, -25.0, 0.0, ln, 980.0)
    for s in (1.0, -1.0):
        f.box(tag + "girder", "dark", uc, s * 450.0, -110.0, -25.0, ln, 50.0)
    # paving joints across the path every quarter segment (the segment seam gets the first)
    for k in range(4):
        ju = u0 + ln * k / 4.0
        if idx == 0 and k == 0:
            continue
        f.box(tag + "joint", "dark", ju + 5.0, 0.0, 0.0, 1.4, 10.0, 552.0)
    tree_us = TREES.get(leg["id"], [])
    for s in (1.0, -1.0):
        if (leg["id"], idx, s) in SUPPRESS:
            # stair bay: bed interrupted at the landing, but the rail runs on either side of it
            lu0, lu1 = SUPPRESS[(leg["id"], idx, s)]
            spans = []
            if lu0 > u0 + 5.0:
                spans.append((u0, lu0))
            if u1 > lu1 + 5.0:
                spans.append((lu1, u1))
            for (a_, b_) in spans:
                f.box(tag + "glass", "glass", (a_ + b_) / 2.0, s * 468.0, 12.0, 102.0, b_ - a_, 3.0)
                f.box(tag + "toprail", "steel", (a_ + b_) / 2.0, s * 468.0, 102.0, 112.0, b_ - a_, 14.0)
                for pu in (a_ + 4.0, b_ - 4.0):
                    f.box(tag + "post", "dark", pu, s * 468.0, 0.0, 112.0, 8.0, 8.0)
            continue
        f.box(tag + "bedge_in", "steel", uc, s * 288.0, 0.0, 34.0, ln, 24.0)
        f.box(tag + "soil", "soil", uc, s * 363.0, 0.0, 26.0, ln, 126.0)
        f.box(tag + "bedge_out", "steel", uc, s * 438.0, 0.0, 34.0, ln, 24.0)
        f.box(tag + "glass", "glass", uc, s * 468.0, 12.0, 102.0, ln, 3.0)
        f.box(tag + "toprail", "steel", uc, s * 468.0, 102.0, 112.0, ln, 14.0)
        for pu in (u0 + 40.0, uc):
            f.box(tag + "post", "dark", pu, s * 468.0, 0.0, 112.0, 8.0, 8.0)
        f.cyl(tag + "bollard", "black", uc, s * 288.0, 34.0, 94.0, 6.0)
        f.ell(tag + "bollard_globe", "bulb", uc, s * 288.0, 102.0, 9.0, 9.0, 10.0)
        f.cyl(tag + "bollard_cap", "dark", uc, s * 288.0, 111.0, 116.0, 5.0)
        bump("path bollards")
        bed_shrubs(f, rng, u0, u1, s, tree_us)
    # one bench every other segment, alternating sides, facing out over the street
    if idx % 2 == 0:
        s = 1.0 if (idx // 2) % 2 == 0 else -1.0
        if (leg["id"], idx, s) in SUPPRESS:
            s = -s
        if (leg["id"], idx, s) not in SUPPRESS:
            bx, by = leg_point(leg, u0 + ln * 0.35, s * 238.0)
            build_bench(b, bx, by, ZD[0], leg["yaw"] + s * 90.0, tag + "bench_")
    bump("deck segments")


def build_trees(b, leg):
    """Palm planters in the beds at the leg stations whose segment built and is not suppressed."""
    f = leg_frame(b, leg)
    segs = SEG.get(leg["id"], [])
    rng = random.Random(CP.seed("pbltx_trees_" + leg["id"]))
    for (u, s) in TREES.get(leg["id"], []):
        seg = next((sg for sg in segs if sg["u0"] - 1.0 <= u < sg["u1"] + 1.0), None)
        if seg is None or not seg["built"]:
            continue
        idx = segs.index(seg)
        if (leg["id"], idx, s) in SUPPRESS:
            continue
        if any(s == ss and u0 - 120.0 <= u <= u1 + 120.0 for (u0, u1, ss) in STAIR_RANGES.get(leg["id"], [])):
            continue
        planter_palm(f, u, s * 363.0, 26.0, rng)
        # two small shrubs flanking the planter (the bed loop leaves a gap at the station)
        for du in (-135.0, 135.0):
            f.mesh("shrub", None, MESH_SHRUB, u + du, s * 363.0, 26.0, yaw=rng.uniform(0.0, 360.0),
                   s=rng.uniform(55.0, 75.0) / MESH_H["shrub"])
            bump("shrubs")


def end_screen_segment(b, leg, u_screen, tag):
    """A finished glass end screen across a built segment end next to a gap."""
    f = leg_frame(b, leg)
    for s in (1.0, -1.0):
        f.box(tag + "post", "dark", u_screen, s * 468.0, 0.0, 112.0, 9.0, 9.0)
    f.box(tag + "glass", "glass", u_screen, 0.0, 12.0, 102.0, 3.0, 940.0)
    f.box(tag + "toprail", "steel", u_screen, 0.0, 102.0, 112.0, 14.0, 946.0)
    bump("end screens")


# ------------------------------------------------------------------ portal leg pairs
def build_pair(b, leg, u, gz_l, gz_r):
    f = leg_frame(b, leg)
    f.box("beam", "dark", u, 0.0, -170.0, -110.0, 64.0, 2740.0)
    for (v, gz) in ((COL_V, gz_l), (-COL_V, gz_r)):
        r0 = gz - ZD[0]
        f.box("plinth", "concrete", u, v, r0 - 12.0, r0 + 20.0, 150.0, 150.0)
        f.box("baseplate", "steel", u, v, r0 + 20.0, r0 + 34.0, 92.0, 92.0)
        f.cyl("column", "steel", u, v, r0 + 34.0, -170.0, 33.0)
        f.cyl("collar", "dark", u, v, r0 + 120.0, r0 + 152.0, 44.0)
        f.cyl("topcollar", "dark", u, v, -320.0, -288.0, 44.0)
        f.box("haunch", "dark", u, v - (95.0 if v > 0 else -95.0), -290.0, -170.0, 70.0, 190.0)
    bump("portal pairs")


def plan_pairs(clear, leg):
    """Footings for portal pairs along a leg: nominal every ~28 m, small shifts along the
    street allowed, never in a junction, a stair range or a kiosk footprint."""
    pairs = []
    segs = SEG.get(leg["id"], [])
    u = 1600.0
    while u < leg["ln"] - 1600.0:
        seg = next((sg for sg in segs if sg["u0"] - 1.0 <= u < sg["u1"] + 1.0), None)
        if seg is None or not seg["built"]:
            log(f"pair {leg['id']}@{u:.0f}: skipped (deck segment not built there)")
            u += PAIR_EVERY
            continue
        got = None
        for du in (0.0, -250.0, 250.0, -500.0, 500.0, -750.0, 750.0, -1100.0, 1100.0, -1400.0, 1400.0):
            uu = u + du
            if any(u0 - 150.0 <= uu <= u1 + 150.0 for (u0, u1, ss) in STAIR_RANGES.get(leg["id"], [])):
                continue
            lx, ly = leg_point(leg, uu, COL_V)
            rx, ry = leg_point(leg, uu, -COL_V)
            if in_junction(lx, ly) or in_junction(rx, ry) or keepout(lx, ly) or keepout(rx, ry):
                continue
            if any(x0 - 120.0 <= lx <= x1 + 120.0 and y0 - 120.0 <= ly <= y1 + 120.0
                   for (x0, x1, y0, y1) in KIOSK_FOOT):
                continue
            if any(x0 - 120.0 <= rx <= x1 + 120.0 and y0 - 120.0 <= ry <= y1 + 120.0
                   for (x0, x1, y0, y1) in KIOSK_FOOT):
                continue
            gl = land(clear, lx, ly)
            gr = land(clear, rx, ry)
            if gl is None or gr is None:
                continue
            if abs(gl - GMED[0]) > 350.0 or abs(gr - GMED[0]) > 350.0:
                continue
            if gl > ZD[0] - 900.0 or gr > ZD[0] - 900.0:
                continue
            bad = None
            for (cx, cy, gz) in ((lx, ly, gl), (rx, ry, gr)):
                why = clear.blocked_by(cx - 85.0, cx + 85.0, cy - 85.0, cy + 85.0,
                                       gz - 30.0, ZD[0] - 170.0, margin=30.0)
                if why:
                    bad = why
                    break
            if bad:
                continue
            bx = segment_box(leg, uu - 40.0, uu + 40.0)
            if clear.blocked_by(bx[0], bx[1], bx[2], bx[3], ZD[0] - 170.0, ZD[0] - 110.0, margin=20.0):
                continue
            got = (uu, gl, gr)
            break
        if got:
            pairs.append(got)
        else:
            log(f"pair {leg['id']}@{u:.0f}: no clear footing pair (span left longer)")
            bump("pairs skipped")
        u += PAIR_EVERY
    PAIRS[leg["id"]] = pairs
    return pairs


# ------------------------------------------------------------------ nodes (corners, junction, terminus)
def node_box(nid):
    n = NODES[nid]
    return (n["x"] - n["hx"] - 30.0, n["x"] + n["hx"] + 30.0, n["y"] - n["hy"] - 30.0, n["y"] + n["hy"] + 30.0,
            ZD[0] - 185.0, ZD[0] + 140.0)


def node_rail(b, nid, cx, cy, axis, lo, hi, off, tag):
    """Glass rail + top rail along one platform edge. axis 'x': runs along x at y=cy+off."""
    if lo > hi:
        lo, hi = hi, lo
    z = ZD[0]
    if axis == "x":
        b.box(tag + "_glass", "glass", (lo + hi) / 2.0, cy + off, z + 57.0, hi - lo, 3.0, 90.0)
        b.box(tag + "_rail", "steel", (lo + hi) / 2.0, cy + off, z + 107.0, hi - lo, 14.0, 10.0)
    else:
        b.box(tag + "_glass", "glass", cx + off, (lo + hi) / 2.0, z + 57.0, 3.0, hi - lo, 90.0)
        b.box(tag + "_rail", "steel", cx + off, (lo + hi) / 2.0, z + 107.0, 14.0, hi - lo, 10.0)


def node_post(b, nid, x, y, tag):
    b.box(tag + "_post", "dark", x, y, ZD[0] + 56.0, 9.0, 9.0, 112.0)


def bed_along_x(b, cx, cy, off_y, x0, x1, rng, tag):
    """A planted bed running along x at y=cy+off_y (width 126 soil, steel edgings)."""
    z = ZD[0]
    b.box(tag + "_soil", "soil", (x0 + x1) / 2.0, cy + off_y, z + 13.0, x1 - x0, 126.0, 26.0)
    for eo in (-75.0, 75.0):
        b.box(tag + "_edge", "steel", (x0 + x1) / 2.0, cy + off_y + eo, z + 17.0, x1 - x0, 24.0, 34.0)
    x = x0 + 85.0
    while x < x1 - 55.0:
        b.mesh("shrub", None, MESH_SHRUB, x, cy + off_y, z + 26.0, yaw=rng.uniform(0.0, 360.0),
               s=rng.uniform(62.0, 92.0) / MESH_H["shrub"])
        bump("shrubs")
        x += rng.uniform(135.0, 170.0)


def bed_along_y(b, cx, cy, off_x, y0, y1, rng, tag):
    z = ZD[0]
    b.box(tag + "_soil", "soil", cx + off_x, (y0 + y1) / 2.0, z + 13.0, 126.0, y1 - y0, 26.0)
    for eo in (-75.0, 75.0):
        b.box(tag + "_edge", "steel", cx + off_x + eo, (y0 + y1) / 2.0, z + 17.0, 24.0, y1 - y0, 34.0)
    y = y0 + 85.0
    while y < y1 - 55.0:
        b.mesh("shrub", None, MESH_SHRUB, cx + off_x, y, z + 26.0, yaw=rng.uniform(0.0, 360.0),
               s=rng.uniform(62.0, 92.0) / MESH_H["shrub"])
        bump("shrubs")
        y += rng.uniform(135.0, 170.0)


def build_corner(b, nid):
    n = NODES[nid]
    cx, cy, ox, oy = n["x"], n["y"], n["ox"], n["oy"]
    z = ZD[0]
    rng = random.Random(CP.seed("pbltx_" + nid))
    b.box(nid + "_slab", "deck", cx, cy, z - 12.5, 1100.0, 1100.0, 25.0)
    b.box(nid + "_girder", "dark", cx, cy + oy * 522.0, z - 67.5, 1060.0, 50.0, 85.0)
    b.box(nid + "_girder", "dark", cx + ox * 522.0, cy, z - 67.5, 50.0, 1060.0, 85.0)
    b.box(nid + "_girder", "dark", cx, cy - oy * 522.0, z - 67.5, 1060.0, 50.0, 85.0)
    b.box(nid + "_girder", "dark", cx - ox * 522.0, cy, z - 67.5, 50.0, 1060.0, 85.0)
    # beds along both outer edges, shortened in y/x so they butt the corner planter
    bed_along_y(b, cx, cy, ox * 420.0,
                min(cy - oy * 400.0, cy + oy * 270.0), max(cy - oy * 400.0, cy + oy * 270.0),
                rng, nid + "_bedx")
    bed_along_x(b, cx, cy, oy * 420.0,
                min(cx - ox * 400.0, cx + ox * 270.0), max(cx - ox * 400.0, cx + ox * 270.0),
                rng, nid + "_bedy")
    # corner planter with a palm
    f = Frame(b, cx, cy, z, 0.0)
    planter_palm(f, ox * 437.0, oy * 437.0, 26.0, rng, h=rng.uniform(380.0, 460.0))
    # rails on the two outer edges
    node_rail(b, nid, cx, cy, "x", cx - 550.0, cx + 550.0, oy * 532.0, nid + "_railx")
    node_rail(b, nid, cx, cy, "y", cy - 550.0, cy + 550.0, ox * 532.0, nid + "_raily")
    node_post(b, nid, cx + ox * 532.0, cy + oy * 532.0, nid + "_cp")
    node_post(b, nid, cx - ox * 532.0, cy + oy * 532.0, nid + "_cp")
    node_post(b, nid, cx + ox * 532.0, cy - oy * 532.0, nid + "_cp")
    # benches facing out over both streets
    build_bench(b, cx + ox * 238.0, cy - oy * 300.0, z, 0.0 if ox > 0 else 180.0, nid + "_benchx_")
    build_bench(b, cx - ox * 300.0, cy + oy * 238.0, z, 90.0 if oy > 0 else -90.0, nid + "_benchy_")
    # lantern posts on the outer corner and the two outer side corners, festoons along the edges
    cpx, cpy = cx + ox * 500.0, cy + oy * 500.0
    sx1, sy1 = cx + ox * 500.0, cy - oy * 500.0
    sx2, sy2 = cx - ox * 500.0, cy + oy * 500.0
    for (lx, ly) in ((cpx, cpy), (sx1, sy1), (sx2, sy2)):
        lantern_post(b, lx, ly, z, nid + "_lant")
    festoon(b, cpx, cpy, z + 300.0, sx1, sy1, z + 300.0)
    festoon(b, cpx, cpy, z + 300.0, sx2, sy2, z + 300.0)
    b.light(nid + "_light", cpx, cpy, z + 330.0, 600.0, 1700.0)
    bump("lookouts")


def build_junction(b):
    n = NODES["J"]
    cx, cy, z = n["x"], n["y"], ZD[0]
    rng = random.Random(CP.seed("pbltx_J"))
    b.box("J_slab", "deck", cx, cy, z - 12.5, 1200.0, 1200.0, 25.0)
    b.box("J_girder", "dark", cx - 572.0, cy, z - 67.5, 50.0, 1160.0, 85.0)
    b.box("J_girder", "dark", cx, cy + 572.0, z - 67.5, 1160.0, 50.0, 85.0)
    b.box("J_girder", "dark", cx, cy - 572.0, z - 67.5, 1160.0, 50.0, 85.0)
    bed_along_y(b, cx, cy, -420.0, cy - 490.0, cy + 490.0, rng, "J_bed")
    f = Frame(b, cx, cy, z, 0.0)
    planter_palm(f, -437.0, 437.0, 26.0, rng, h=410.0)
    planter_palm(f, -437.0, -437.0, 26.0, rng, h=390.0)
    node_rail(b, "J", cx, cy, "y", cy - 600.0, cy + 600.0, -532.0, "J_railw")
    for sy in (1.0, -1.0):
        node_rail(b, "J", cx, cy, "y", cy + sy * 490.0, cy + sy * 600.0, 532.0, "J_raile")
        node_post(b, "J", cx + 532.0, cy + sy * 490.0, "J_ep")
        node_post(b, "J", cx + 532.0, cy + sy * 600.0, "J_ep")
        node_post(b, "J", cx - 532.0, cy + sy * 600.0, "J_wp")
    node_post(b, "J", cx - 532.0, cy, "J_wp")
    build_bench(b, cx - 238.0, cy - 330.0, z, 0.0, "J_benchS_")
    build_bench(b, cx - 238.0, cy + 330.0, z, 0.0, "J_benchN_")
    # gateway sign on the west rail facing the spur arrivals
    for py in (-150.0, 150.0):
        b.box("J_signpost", "dark", cx - 500.0, cy + py, z + 100.0, 9.0, 9.0, 200.0)
    sign_board(b, cx - 500.0, cy, z + 185.0, 0.0, 340.0, 64.0, "THE MERIDIAN BELT", 17.0, "J_sign")
    for py in (-500.0, 500.0):
        lantern_post(b, cx - 500.0, cy + py, z, "J_lant")
    festoon(b, cx - 500.0, cy - 500.0, z + 300.0, cx - 500.0, cy + 500.0, z + 300.0)
    b.light("J_light", cx - 484.0, cy, z + 325.0, 600.0, 1700.0)
    bump("lookouts")


def build_terminus(b):
    n = NODES["T"]
    cx, cy, z = n["x"], n["y"], ZD[0]
    rng = random.Random(CP.seed("pbltx_T"))
    b.box("T_slab", "deck", cx, cy, z - 12.5, 1300.0, 1500.0, 25.0)
    b.box("T_girder", "dark", cx + 625.0, cy, z - 67.5, 50.0, 1460.0, 85.0)
    b.box("T_girder", "dark", cx, cy + 722.0, z - 67.5, 1260.0, 50.0, 85.0)
    b.box("T_girder", "dark", cx, cy - 722.0, z - 67.5, 1260.0, 50.0, 85.0)
    for sy in (1.0, -1.0):
        b.box("T_girder", "dark", cx - 622.0, cy + sy * 620.0, z - 67.5, 50.0, 260.0, 85.0)
    bed_along_y(b, cx, cy, 500.0, cy - 590.0, cy + 590.0, rng, "T_bed")
    f = Frame(b, cx, cy, z, 0.0)
    planter_palm(f, 500.0, 590.0, 26.0, rng, h=430.0)
    planter_palm(f, 500.0, -590.0, 26.0, rng, h=400.0)
    node_rail(b, "T", cx, cy, "y", cy - 750.0, cy + 750.0, 618.0, "T_raile")
    node_rail(b, "T", cx, cy, "x", cx - 650.0, cx + 650.0, 718.0, "T_railn")
    node_rail(b, "T", cx, cy, "x", cx - 650.0, cx + 650.0, -718.0, "T_rails")
    for sy in (1.0, -1.0):
        node_rail(b, "T", cx, cy, "y", cy + sy * 490.0, cy + sy * 750.0, -618.0, "T_railw")
        node_post(b, "T", cx - 618.0, cy + sy * 490.0, "T_wp")
    for (px, py) in ((cx + 618.0, cy + 718.0), (cx + 618.0, cy - 718.0), (cx - 618.0, cy + 718.0),
                     (cx - 618.0, cy - 718.0), (cx + 618.0, cy), (cx, cy + 718.0), (cx, cy - 718.0)):
        node_post(b, "T", px, py, "T_post")
    build_bench(b, cx + 300.0, cy - 380.0, z, 0.0, "T_benchS_")
    build_bench(b, cx + 300.0, cy + 380.0, z, 0.0, "T_benchN_")
    # overhead gateway sign facing the spur
    for py in (-150.0, 150.0):
        b.cyl("T_gpost", "dark", cx - 560.0, cy + py, z + 145.0, 290.0, 7.0)
    b.box("T_gbar", "steel", cx - 560.0, cy, z + 285.0, 10.0, 340.0, 10.0)
    sign_board(b, cx - 560.0, cy, z + 252.0, 180.0, 320.0, 58.0, "PASEO LOOKOUT", 19.0, "T_sign")
    for py in (-640.0, 640.0):
        lantern_post(b, cx + 560.0, cy + py, z, "T_lant")
    festoon(b, cx + 560.0, cy - 640.0, z + 300.0, cx + 560.0, cy + 640.0, z + 300.0)
    b.light("T_light", cx + 520.0, cy, z + 325.0, 650.0, 1800.0)
    bump("lookouts")


def build_node(b, nid):
    kind = NODES[nid]["kind"]
    if kind == "corner":
        build_corner(b, nid)
    elif kind == "junction":
        build_junction(b)
    else:
        build_terminus(b)


def node_screen(b, nid, dir_yaw):
    """Glass screen across a built node's edge toward a leg whose first segment did not build."""
    n = NODES[nid]
    cx, cy, z = n["x"], n["y"], ZD[0]
    r = math.radians(dir_yaw)
    dx, dy = math.cos(r), math.sin(r)
    if abs(dx) > abs(dy):
        ex = cx + (n["hx"] if dx > 0 else -n["hx"])
        b.box(nid + "_screen", "glass", ex, cy, z + 57.0, 3.0, 940.0, 90.0)
        b.box(nid + "_screenrail", "steel", ex, cy, z + 107.0, 14.0, 946.0, 10.0)
        for py in (-470.0, 470.0):
            b.box(nid + "_screenpost", "dark", ex, cy + py, z + 56.0, 9.0, 9.0, 112.0)
    else:
        ey = cy + (n["hy"] if dy > 0 else -n["hy"])
        b.box(nid + "_screen", "glass", cx, ey, z + 57.0, 940.0, 3.0, 90.0)
        b.box(nid + "_screenrail", "steel", cx, ey, z + 107.0, 946.0, 14.0, 10.0)
        for px in (-470.0, 470.0):
            b.box(nid + "_screenpost", "dark", cx + px, ey, z + 56.0, 9.0, 9.0, 112.0)
    bump("end screens")


# ------------------------------------------------------------------ stairs and kiosks
def stair_numbers(rise):
    n = max(8, int(math.ceil(rise / 17.5)))
    rise_step = rise / n
    run_step = rise_step / math.tan(math.radians(35.0))
    return n, rise_step, run_step, n * run_step


def stair_box(leg, u_c, e, s, gz_bot):
    run_est = 2850.0    # covers the flight, bottom slab and the entry sign past it
    u_lo = min(u_c - LAND_LEN / 2.0, u_c + e * (LAND_LEN / 2.0 + run_est + 300.0))
    u_hi = max(u_c + LAND_LEN / 2.0, u_c + e * (LAND_LEN / 2.0 + run_est + 300.0))
    pts = [leg_point(leg, u, v) for u in (u_lo, u_hi) for v in (s * 460.0, s * 1370.0)]
    return (min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts),
            gz_bot - 40.0, ZD[0] + 340.0)


def plan_stair(clear, leg, slot, u_nominal, pref_side):
    """Find a clear stair+landing on this leg: try shifts along the street, both sides,
    both descent directions. Returns the stair dict or None."""
    for du in (0.0, -1500.0, 1500.0, -3000.0, 3000.0, -4500.0, 4500.0):
        u_c = u_nominal + du
        for s in (pref_side, -pref_side):
            for e in (-1.0, 1.0):
                u_bot = u_c + e * 2700.0
                if u_bot < leg["a0"] + 200.0 or u_bot > leg["a1"] - 200.0:
                    continue
                if u_c - LAND_LEN / 2.0 < leg["a0"] + 100.0 or u_c + LAND_LEN / 2.0 > leg["a1"] - 100.0:
                    continue
                bx, by = leg_point(leg, u_bot, s * FLIGHT_VC)
                gz_bot = land(clear, bx, by)
                if gz_bot is None or keepout(bx, by) or abs(gz_bot - GMED[0]) > 350.0:
                    continue
                rise = ZD[0] - (gz_bot + 18.0)
                if not (1000.0 <= rise <= 1900.0):
                    continue
                n, rise_step, run_step, run = stair_numbers(rise)
                u_top = u_c + e * LAND_LEN / 2.0
                u_end = u_top + e * run
                if u_end < leg["a0"] + 200.0 or u_end > leg["a1"] - 200.0:
                    continue
                # bottom slab centre: its near edge butts the last tread edge (no coplanar overlap)
                u_b = u_end + e * (280.0 + run_step / 2.0 + 3.0)
                # supports under landing corners and flight thirds
                sup = []
                ok = True
                for (uu, vv) in ((u_c - 300.0, s * 1240.0), (u_c + 300.0, s * 1240.0),
                                 (u_top + e * run * 0.35, s * FLIGHT_VC), (u_top + e * run * 0.7, s * FLIGHT_VC)):
                    px, py = leg_point(leg, uu, vv)
                    gz = land(clear, px, py)
                    if gz is None or abs(gz - GMED[0]) > 400.0:
                        ok = False
                        break
                    sup.append((uu, vv, gz))
                if not ok:
                    continue
                box = stair_box(leg, u_c, e, s, gz_bot)
                if box_hits_junction(box):
                    continue
                why = clear.blocked_by(box[0], box[1], box[2], box[3], box[4], box[5], margin=30.0)
                if why:
                    continue
                st = {"slot": slot, "leg": leg["id"], "u_c": u_c, "e": e, "s": s, "gz_bot": gz_bot,
                      "rise": rise, "n": n, "rise_step": rise_step, "run_step": run_step, "run": run,
                      "u_top": u_top, "u_b": u_b, "sup": sup, "box": box, "kiosk": None}
                log(f"stair {slot}: landing centre u {u_c:.0f} on {leg['id']}, side {s:+.0f}, "
                    f"descends {'+' if e > 0 else '-'}u, rise {rise:.0f} cm in {n} steps")
                return st
    log(f"stair {slot}: no clear stair spot found on {leg['id']} (all tries blocked or off the street)")
    return None


def plan_kiosk(clear, leg, st):
    """A clear kiosk footprint on the sidewalk band past the stair foot."""
    e, s = st["e"], st["s"]
    for du in (750.0, 1250.0, 1750.0, 2250.0):
        u = st["u_b"] + e * du
        if u < leg["a0"] - 600.0 or u > leg["a1"] + 600.0:
            continue
        kx, ky = leg_point(leg, u, s * 1270.0)
        if keepout(kx, ky) or in_junction(kx, ky, half=200.0):
            continue
        bxx, byy = leg_point(leg, st["u_b"], s * FLIGHT_VC)
        front_yaw = yaw_of(bxx - kx, byy - ky)
        # the whole kiosk ensemble in its frame (lx -200..270 incl. menu/stools, ly -285..240 incl. planter)
        corners = [rel(kx, ky, front_yaw, lx, ly)
                   for lx in (-200.0, 270.0) for ly in (-285.0, 240.0)]
        fbox = (min(c[0] for c in corners), max(c[0] for c in corners),
                min(c[1] for c in corners), max(c[1] for c in corners))
        gzs = []
        ok = True
        for (lx, ly) in ((-140.0, 200.0), (140.0, 200.0), (-140.0, -250.0), (140.0, -250.0), (0.0, 0.0)):
            px, py = rel(kx, ky, front_yaw, lx, ly)
            gz = land(clear, px, py)
            if gz is None:
                ok = False
                break
            gzs.append(gz)
        if not ok or max(gzs) - min(gzs) > 60.0 or abs(sorted(gzs)[2] - GMED[0]) > 350.0:
            continue
        gz0 = min(gzs)
        why = clear.blocked_by(fbox[0], fbox[1], fbox[2], fbox[3], gz0 - 20.0, gz0 + 350.0,
                               margin=30.0)
        if why:
            continue
        st["kiosk"] = {"x": kx, "y": ky, "gz": gz0, "yaw": front_yaw, "u": u}
        KIOSK_FOOT.append(fbox)
        log(f"kiosk for stair {st['slot']}: at ({kx:.0f}, {ky:.0f}), ground {gz0:.0f}")
        return st["kiosk"]
    log(f"kiosk for stair {st['slot']}: no clear sidewalk spot past the stair foot; stair built without one")
    return None


def build_stair(b, leg, st):
    f = leg_frame(b, leg)
    s, e, u_c = st["s"], st["e"], st["u_c"]
    tag = st["slot"] + "_"
    gz_b = st["gz_bot"]
    # landing bay slab, girder and far girder over the outer sidewalk
    f.box(tag + "land_slab", "deck", u_c, s * 915.0, -25.0, 0.0, LAND_LEN, LAND_OUT - 490.0)
    f.box(tag + "land_girder", "dark", u_c, s * (LAND_OUT - 25.0), -110.0, -25.0, LAND_LEN, 50.0)
    f.box(tag + "land_girder2", "dark", u_c - e * 325.0, s * 915.0, -110.0, -25.0, 50.0, LAND_OUT - 490.0)
    # landing columns and flight support posts (grounds traced in planning)
    for (uu, vv, gz) in st["sup"][:2]:
        r0 = gz - ZD[0]
        f.box(tag + "landfoot", "concrete", uu, vv, r0 - 12.0, r0 + 18.0, 150.0, 150.0)
        f.cyl(tag + "landcol", "steel", uu, vv, r0 + 18.0, -110.0, 30.0)
    # flight: treads with equal risers from the landing edge down to the bottom slab
    n, rise_step, run_step, run = st["n"], st["rise_step"], st["run_step"], st["run"]
    for i in range(n):
        uu = st["u_top"] + e * (i + 0.5) * run_step
        top = -(i + 1) * rise_step
        f.box(tag + "tread", "deck", uu, s * FLIGHT_VC, top - 9.0, top, run_step + 6.0, FLIGHT_W)
    bump("stair treads", n)
    # stringers and handrails (positive pitch raises the +x end; sign set by descent direction)
    pitch = -e * math.degrees(math.atan2(st["rise"], run))
    slope_len = math.hypot(run, st["rise"]) + 80.0
    u_mid = st["u_top"] + e * run / 2.0
    z_mid = -st["rise"] / 2.0
    for dv in (-100.0, 100.0):
        f.box(tag + "stringer", "dark", u_mid, s * FLIGHT_VC + dv, z_mid - 113.0, z_mid - 3.0,
              slope_len, 16.0, pitch=pitch)
        f.box(tag + "handrail", "steel", u_mid, s * FLIGHT_VC + dv * 1.08, z_mid + 95.0, z_mid + 105.0,
              slope_len, 8.0, pitch=pitch)
        f.box(tag + "midrail", "steel", u_mid, s * FLIGHT_VC + dv * 1.08, z_mid + 50.0, z_mid + 56.0,
              slope_len, 6.0, pitch=pitch)
    for frac in (0.06, 0.38, 0.7, 0.97):
        i = min(n - 1, int(frac * n))
        uu = st["u_top"] + e * (i + 0.5) * run_step
        top = -(i + 1) * rise_step
        for dv in (-108.0, 108.0):
            f.box(tag + "railpost", "dark", uu, s * FLIGHT_VC + dv, top, top + 100.0, 8.0, 8.0)
    for (uu, vv, gz) in st["sup"][2:]:
        dist = e * (uu - st["u_top"])
        top = -dist * st["rise"] / run if run > 0 else 0.0
        r0 = gz - ZD[0]
        f.box(tag + "supfoot", "concrete", uu, vv, r0 - 10.0, r0 + 16.0, 130.0, 130.0)
        f.cyl(tag + "suppost", "steel", uu, vv, r0 + 16.0, top - 60.0, 11.0)
    # bottom slab
    r0b = gz_b - ZD[0]
    f.box(tag + "bottom", "concrete", st["u_b"], s * FLIGHT_VC, r0b - 12.0, r0b + 18.0, 560.0, 340.0)
    # landing rails: outer edge (stops at the flight corner post) and far edge
    uc_o = u_c - e * 10.0
    f.box(tag + "land_glass", "glass", uc_o, s * 1310.0, 12.0, 102.0, LAND_LEN - 20.0, 3.0)
    f.box(tag + "land_toprail", "steel", uc_o, s * 1310.0, 102.0, 112.0, LAND_LEN - 20.0, 14.0)
    f.box(tag + "land_glass2", "glass", u_c - e * 344.0, s * 880.0, 12.0, 102.0, 3.0, 790.0)
    f.box(tag + "land_toprail2", "steel", u_c - e * 344.0, s * 880.0, 102.0, 112.0, 14.0, 800.0)
    for (pu, pv) in ((u_c - e * 330.0, s * 1310.0), (u_c + e * 340.0, s * 1310.0),
                     (u_c - e * 340.0, s * 525.0), (u_c - e * 300.0, s * 1260.0)):
        f.box(tag + "landpost", "dark", pu, pv, 0.0, 112.0, 9.0, 9.0)
    # top sign on posts mounted on the far rail, facing the deck
    for du in (-70.0, 70.0):
        f.box(tag + "signpost", "dark", u_c - e * 300.0 + du, s * 1260.0, 0.0, 128.0, 8.0, 8.0)
    sx_, sy_ = leg_point(leg, u_c - e * 300.0, s * 1260.0)
    sign_board(b, sx_, sy_, ZD[0] + 150.0, leg["yaw"] - s * 90.0, 190.0, 44.0, "TO STREET", 15.0, tag + "topsign")
    # lantern + light at the landing far corner
    lx_, ly_ = leg_point(leg, u_c - e * 300.0, s * 1240.0)
    lantern_post(b, lx_, ly_, ZD[0], tag + "lant")
    b.light(tag + "light", lx_, ly_, ZD[0] + 320.0, 550.0, 1500.0)
    # entry sign at the foot, facing people arriving along the sidewalk
    for dv in (-95.0, 95.0):
        px, py = leg_point(leg, st["u_b"] + e * 330.0, s * FLIGHT_VC + dv)
        b.box(tag + "entrypost", "dark", px, py, gz_b + 100.0, 9.0, 9.0, 200.0)
    ex, ey = leg_point(leg, st["u_b"] + e * 338.0, s * FLIGHT_VC)
    face_yaw = leg["yaw"] if e > 0 else leg["yaw"] + 180.0
    sign_board(b, ex, ey, gz_b + 205.0, face_yaw, 300.0, 64.0,
               "THE BELT - " + st["slot"].upper(), 17.0, tag + "entrysign")
    bump("stairs")


def build_kiosk(b, leg, st, k):
    f = Frame(b, k["x"], k["y"], k["gz"], k["yaw"])
    tag = st["slot"] + "_kiosk_"
    f.box(tag + "plinth", "concrete", 0.0, 0.0, -14.0, 16.0, 360.0, 340.0)
    f.box(tag + "floor", "deck", 0.0, 0.0, 16.0, 24.0, 340.0, 320.0)
    for (px, py) in ((150.0, 140.0), (150.0, -140.0), (-150.0, 140.0), (-150.0, -140.0)):
        f.box(tag + "post", "dark", px, py, 24.0, 272.0, 12.0, 12.0)
    # back wall: warm glow panel, two shelves with bottles in front of it
    f.boxc(tag + "backglow", "glow", -141.0, 0.0, 160.0, 6.0, 268.0, 180.0)
    for z in (150.0, 200.0):
        f.box(tag + "shelf", "steel", -126.0, 0.0, z, z + 5.0, 26.0, 240.0)
        for j in range(6):
            f.cyl(tag + "bottle", ("bottle", "glow", "steel")[j % 3], -126.0, -100.0 + j * 40.0,
                  z + 5.0, z + 32.0, 4.5)
    # side walls: dark lower panel, glass above
    for sy in (1.0, -1.0):
        f.box(tag + "sidepanel", "dark", 0.0, sy * 140.0, 24.0, 96.0, 300.0, 8.0)
        f.box(tag + "sideglass", "glass", 0.0, sy * 140.0, 96.0, 244.0, 300.0, 3.0)
    # front serving hatch toward the stair: counter, stone top, open window, header beam
    f.box(tag + "counter", "dark", 132.0, 0.0, 24.0, 102.0, 36.0, 296.0)
    f.box(tag + "ctop", "deck", 126.0, 0.0, 102.0, 110.0, 58.0, 312.0)
    f.box(tag + "header", "dark", 150.0, 0.0, 244.0, 272.0, 12.0, 296.0)
    f.box(tag + "hatchglow", "glow", 148.0, 0.0, 238.0, 244.0, 5.0, 280.0)
    # roof and fascia sign
    f.box(tag + "roof", "dark", 0.0, 0.0, 272.0, 288.0, 380.0, 360.0)
    f.box(tag + "fascia", "steel", 186.0, 0.0, 258.0, 272.0, 8.0, 360.0)
    f.box(tag + "signboard", "black", 190.0, 0.0, 214.0, 266.0, 6.0, 300.0)
    f.text(tag + "sign", "BELT KIOSK " + st["slot"][-1].upper(), 196.5, 0.0, 240.0, 17.0, WARM)
    # lit menu board standing at the front corner (stands on the ground, face proud of its back panel)
    f.box(tag + "menuback", "dark", 215.0, 185.0, -6.0, 148.0, 8.0, 92.0)
    f.box(tag + "menuboard", "signface", 220.5, 185.0, 40.0, 138.0, 3.0, 76.0)
    for mz in (70.0, 90.0, 110.0):
        f.boxc(tag + "menuline", "dark", 223.0, 185.0, mz, 2.0, 58.0, 4.0)
    # stools on the sidewalk in front of the hatch (bases embedded in the ground)
    for ly in (-70.0, 70.0):
        f.cyl(tag + "stoolbase", "steel", 235.0, ly, -6.0, 6.0, 20.0)
        f.cyl(tag + "stoolstem", "steel", 235.0, ly, 6.0, 62.0, 4.0)
        f.cyl(tag + "stoolseat", "white", 235.0, ly, 62.0, 71.0, 27.0)
    # planter with a shrub beside the kiosk (embedded at its foot)
    f.box(tag + "planter", "planter", -20.0, -215.0, -14.0, 84.0, 300.0, 110.0)
    f.box(tag + "plansoil", "soil", -20.0, -215.0, 84.0, 90.0, 260.0, 76.0)
    f.mesh(tag + "planshrub", None, MESH_SHRUB, -20.0, -215.0, 90.0, yaw=40.0,
           s=75.0 / MESH_H["shrub"])
    f.light(tag + "light", 40.0, 0.0, 235.0, 500.0, 1000.0)
    bump("kiosks")


# ------------------------------------------------------------------ planning
def subdivide(leg):
    n = max(1, int(round((leg["a1"] - leg["a0"]) / SEG_LEN)))
    bounds = [leg["a0"] + (leg["a1"] - leg["a0"]) * i / n for i in range(n + 1)]
    return [{"u0": bounds[i], "u1": bounds[i + 1], "built": False} for i in range(n)]


def sample_ground(clear):
    vals = []
    for leg in LEGS:
        u = leg["a0"]
        while u <= leg["a1"]:
            x, y = leg_point(leg, u, 0.0)
            gz = land(clear, x, y)
            if gz is not None and not keepout(x, y):
                vals.append(gz)
            u += SEG_LEN
    for n in NODES.values():
        gz = land(clear, n["x"], n["y"])
        if gz is not None:
            vals.append(gz)
    if len(vals) < 20:
        raise RuntimeError(f"only {len(vals)} ground samples on the belt route: not building")
    vals.sort()
    GMED[0] = vals[len(vals) // 2]
    ZD[0] = GMED[0] + DECK_RISE
    log(f"route ground: {len(vals)} samples, median {GMED[0]:.0f}, range {vals[0]:.0f}..{vals[-1]:.0f}; "
        f"deck top at {ZD[0]:.0f} ({DECK_RISE:.0f} cm over the median)")


def run():
    load_materials()            # before anything is destroyed: a missing asset stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    sample_ground(clear)

    # segments and nodes first (decision only; claimed after stairs/kiosks are placed in plan)
    for leg in LEGS:
        SEG[leg["id"]] = subdivide(leg)
    for leg in LEGS:
        for i, sg in enumerate(SEG[leg["id"]]):
            bx = segment_box(leg, sg["u0"], sg["u1"])
            sg["built"] = clear.is_clear(bx[0], bx[1], bx[2], bx[3], bx[4], bx[5],
                                         what=f"{leg['id']} segment {i} ({sg['u0']:.0f}..{sg['u1']:.0f})")
    for nid in NODES:
        bx = node_box(nid)
        NODE_BUILT[nid] = clear.is_clear(bx[0], bx[1], bx[2], bx[3], bx[4], bx[5],
                                         what=f"node {nid} at ({NODES[nid]['x']:.0f}, {NODES[nid]['y']:.0f})")

    # tree stations (nominal, at the leg-pair rhythm, alternating sides by seed)
    for leg in LEGS:
        rng = random.Random(CP.seed("pbltx_treestations_" + leg["id"]))
        lst = []
        u = 1600.0
        while u < leg["ln"] - 1600.0:
            lst.append((u, 1.0 if rng.random() < 0.5 else -1.0))
            u += PAIR_EVERY
        TREES[leg["id"]] = lst

    # stairs: south leg, north leg, spur (exterior side first)
    south = LEG_BY_ID["south"]
    north = LEG_BY_ID["north"]
    spur = LEG_BY_ID["spur"]
    for (slot, leg, u_nom) in (("S1", south, south["ln"] * 0.38),
                               ("S2", north, north["ln"] * 0.60),
                               ("S3", spur, spur["ln"] * 0.52)):
        st = plan_stair(clear, leg, slot, u_nom, -1.0)
        if st:
            STAIRS.append(st)
            plan_kiosk(clear, leg, st)
            u_lo = min(st["u_c"] - LAND_LEN / 2.0, st["u_b"] - 300.0)
            u_hi = max(st["u_c"] + LAND_LEN / 2.0, st["u_b"] + 300.0)
            STAIR_RANGES.setdefault(leg["id"], []).append((u_lo, u_hi, st["s"]))
            for i, sg in enumerate(SEG[leg["id"]]):
                if sg["u1"] > st["u_c"] - LAND_LEN / 2.0 and sg["u0"] < st["u_c"] + LAND_LEN / 2.0:
                    SUPPRESS[(leg["id"], i, st["s"])] = (st["u_c"] - LAND_LEN / 2.0, st["u_c"] + LAND_LEN / 2.0)

    # portal pairs last on each leg (they must dodge stairs and kiosks)
    for leg in LEGS:
        plan_pairs(clear, leg)

    # claim every built box so this run's own later pieces do not overlap
    for leg in LEGS:
        for i, sg in enumerate(SEG[leg["id"]]):
            if sg["built"]:
                bx = segment_box(leg, sg["u0"], sg["u1"])
                clear.claim(bx[0], bx[1], bx[2], bx[3], bx[4], bx[5])
    for nid, built in NODE_BUILT.items():
        if built:
            bx = node_box(nid)
            clear.claim(bx[0], bx[1], bx[2], bx[3], bx[4], bx[5])
    for st in STAIRS:
        clear.claim(st["box"][0], st["box"][1], st["box"][2], st["box"][3], st["box"][4], st["box"][5])
    for (x0, x1, y0, y1) in KIOSK_FOOT:
        clear.claim(x0 - 10.0, x1 + 10.0, y0 - 10.0, y1 + 10.0, GMED[0] - 40.0, GMED[0] + 360.0)

    # ---- build
    b = Batch()
    for nid in NODES:
        if NODE_BUILT.get(nid):
            build_node(b, nid)
    for leg in LEGS:
        rng = random.Random(CP.seed("pbltx_segs_" + leg["id"]))
        for i, sg in enumerate(SEG[leg["id"]]):
            if sg["built"]:
                build_segment(b, leg, i, sg["u0"], sg["u1"], rng)
        build_trees(b, leg)
        for (u, gl, gr) in PAIRS.get(leg["id"], []):
            build_pair(b, leg, u, gl, gr)
    for st in STAIRS:
        # a stair only makes sense where its deck segment built
        leg_id = st["leg"]
        seg = next((sg for sg in SEG[leg_id]
                    if sg["u0"] - 1.0 <= st["u_c"] < sg["u1"] + 1.0), None)
        if seg is None or not seg["built"]:
            log(f"stair {st['slot']}: deck segment at its landing did not build; stair left out")
            continue
        build_stair(b, LEG_BY_ID[leg_id], st)
        if st["kiosk"]:
            build_kiosk(b, LEG_BY_ID[leg_id], st, st["kiosk"])

    # finished screens where a built piece ends next to a gap
    for leg in LEGS:
        segs = SEG[leg["id"]]
        for i, sg in enumerate(segs):
            if not sg["built"]:
                continue
            prev_built = NODE_BUILT.get(leg["a"], False) if i == 0 else segs[i - 1]["built"]
            if not prev_built:
                end_screen_segment(b, leg, sg["u0"], f"{leg['id']}{i:02d}_endscreen_")
            next_built = NODE_BUILT.get(leg["b"], False) if i == len(segs) - 1 else segs[i + 1]["built"]
            if not next_built:
                end_screen_segment(b, leg, sg["u1"], f"{leg['id']}{i:02d}_endscreen_")
    for nid, incs in INCIDENTS.items():
        if not NODE_BUILT.get(nid):
            continue
        for (leg_id, end, dir_yaw) in incs:
            segs = SEG[leg_id]
            first = segs[0]["built"] if end == "a" else segs[-1]["built"]
            if not first:
                node_screen(b, nid, dir_yaw)

    total_segs = sum(len(v) for v in SEG.values())
    built_segs = sum(1 for v in SEG.values() for sg in v if sg["built"])
    log(f"deck segments built: {built_segs}/{total_segs}; nodes built: "
        f"{sum(1 for v in NODE_BUILT.values() if v)}/{len(NODE_BUILT)}; stairs: {len(STAIRS)} planned")
    if total_segs and built_segs < 0.8 * total_segs:
        log("WARNING: under 80% of the belt segments built this run (see skip lines above); "
            "the built runs have finished end screens")
    b.flush()
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("spots not clear (Clearance.skipped): " + str(clear.skipped))
    if built_segs == 0:
        log("WARNING: no belt segment was clear this run; nothing was built")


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
