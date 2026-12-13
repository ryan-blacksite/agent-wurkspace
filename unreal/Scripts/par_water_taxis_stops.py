"""705. par_water_taxis_stops (prefix pwtsx_, folder City/Paradise/WaterTaxiLounges).

Job (unreal/Jobs/SWARM.md table row 705, word for word): "Water-taxi lounges at each taxi
stop: a covered pontoon with seats, a coffee window, planters, lamp posts and a map board |
pwtsx_ | City/Paradise/WaterTaxiLounges | | open".

Section that governs jobs 697-716 ("Passes on 630-661 and paradise layer 5 (670-716,
Dec 13)"), word for word: "697-716 are add-only hangouts for every family, with the same
rules as 650-669: own prefix and folder, city_clear.Clearance before every piece, stand on
clear.ground(x, y), skip and log where that finds nothing, invented names, no people, no
real brands, no browns on furniture, never Ryan's tower, clear of every earlier job's
pieces. The rideable ones (702 snorkel reef, 707 lagoon slides) must be usable: water the
user can actually swim in, a slide with a walkable launch. Anything in the bay stays clear
of every boat lane. Every RULES.md pass holds. No final pass."

What it builds, at each existing water-taxi stop (job 394, par_water_taxis.py, prefix
pwtx_): a lounge on the stop's open east deck (in the pwtx_ dock frame, deck top = the
sampled ground, normally DECK = WZ + 45):
- a covered seating pavilion: four posts and a white roof slab (x 170..640, z 232..242,
  dark fascia below its edges, a warm LED strip and four downlight pucks underneath),
  two facing sofas with cushions, backs, arms and throw pillows, a low table between them
  with a lantern and cups, two lounge chairs at the east end facing in, and a thin dark
  deck mat under the seating;
- a coffee window at the east end of the deck facing the seating: a counter with a dark
  kick and a white top, an espresso machine with group heads and a steam wand, a grinder,
  cup stacks, a glazed pastry case with cakes, a back shelf with cups behind the
  serving hatch, a hanging menu board ("COFFEE / OPEN ALL DAY", invented, no brands), its
  own fasciaed roof slab on posts (x 820..990), and three counter stools;
- a double-sided map board totem at the west entrance to the lounge ("BAY LINE MAP",
  route bands and stop dots, lit text both faces);
- two round shrub planters (the street-life round planter mesh and the exterior shrub
  mesh, reused under this prefix) flanking the entrance;
- three globe lamp posts along the deck edges (north pair between the existing shrub
  planters, one on the south edge), plus one warm shadowless point light under the
  seating roof and one at the coffee window.
Every element is checked with Clearance.is_clear on its own footprint before it is
queued; a blocked element is skipped and logged, and if the core (roof slab checked
with its posts, at least one sofa, and the table) is not clear the whole stop is
skipped so no fragments (a roof with no posts, seats with no cover) are ever left.
All checks for a stop run before anything is queued for it, then the lounge footprint
is claimed once, so this job's own later stops cannot land on it.

Where the stops are (found at run time, nothing guessed): job 394's stops are located
from its own lit name texts in the level (actors pwtx_<tag>_name at local (1050, 0) in
the dock frame, text yaw = dock yaw + 180; the pwtx_<tag>_kiosk text at local (-586, 0)
is the backup). That puts the lounge on the dock as built, including the two ship-
channel stops wherever job 394 actually placed them. Only if no pwtx_ stop text exists
at all (job 394 not run yet in this batch) does it fall back to job 394's planned
stops: the three fixed bay stops, and the two channel stops scanned on the channel
slopes (heading 40 deg, 13.5..17 deg off the centreline, radii 41500..47500) with
job 394's own keep-out / port / far-shore / shipping-lane and open-water checks; that
fallback is logged loudly, because the lounge then stands at the planned deck level
over open water until job 394 builds its dock under it.

Heights: standing surface is clear.ground(x, y) sampled on the deck (falling back to
DECK = -3705, tower_city_bay.WZ -3750 + 45, if the trace does not read the deck).
Clearance: city_clear.Clearance(own_prefix="pwtsx_", log=log, allow_water=True) - the
lounges stand on floating taxi decks, so the bay water must be allowed, but every real
obstacle (the pwtx_ kiosk, canopy, pylon, planters, lamps, rails, piles and moored
boats) still blocks through the normal per-piece checks, and every stop footprint is
checked against rw_keepout. Known limit, logged at run time: the two channel stops
sit at yaw 40 deg, where city_clear's axis-aligned boxes for the moored taxi hulls
conservatively cover the deck, so the seating core is blocked there and those stops
are skipped whole; the three bay stops (yaw 0 and 90 deg) build complete.

Safety: additions only. At the start it destroys only pwtsx_* actors and nothing
else; it never moves, hides, rescaled, re-materials or edits any other job's actor,
and deletes no assets. Nothing is hidden. Materials are reused from the bay and
street-life kits on main; the only new materials are a grey cushion fabric and a warm
LED flat, made in /Game/City/Paradise/WaterTaxiLounges. No people, no real brands,
invented names only ("BAY LINE MAP" is job 394's own line name), no browns on
furniture, point lights cast no shadows, and the script never saves.

Run in the live editor (PC session only):  py "Scripts/par_water_taxis_stops.py"
Log: par_water_taxis_stops.txt next to this script. Never saves. Safe to re-run:
destroys every pwtsx_* actor first, then rebuilds. Units are cm, z is up.
Model: Muse Ember 1.1 Free.
"""

import math
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import rw_keepout as RWK  # noqa: E402 -- import-safe: audits only as __main__

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "pwtsx_"
FOLDER = "City/Paradise/WaterTaxiLounges"
ASSETS = "/Game/City/Paradise/WaterTaxiLounges"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

WZ = -3750.0                    # bay water surface (tower_city_bay.WZ, as in par_water_taxis)
DECK = WZ + 45.0                # pwtx_ pontoon deck top
MARGIN = 50.0                   # cm clearance margin (the city_clear default)

# Job 394's planned stops, cited from par_water_taxis.py (used only as the fallback when
# no pwtx_ stop text is in the level yet). The dock frame is the same: local x along the
# dock, deck top at DECK, name pylon at local x 1050, ticket kiosk text at local x -586.
PYLON_X = 1050.0
KIOSK_TEXT_X = -586.0
STOP_ORDER = ("harbour", "bayfront", "north", "reach", "row")
KNOWN_NAMES = {
    "harbour": "HARBOUR STEPS",
    "bayfront": "BAYFRONT LANDING",
    "north": "NORTH BASIN",
    "reach": "CHANNEL REACH",
    "row": "MANSION ROW",
}
FIXED_STOPS = (
    ("harbour", "HARBOUR STEPS", 8600.0, 4600.0, 0.0),
    ("bayfront", "BAYFRONT LANDING", 8200.0, -7600.0, 0.0),
    ("north", "NORTH BASIN", 7800.0, 16000.0, 90.0),
)
HC = 40.0                       # ship-channel heading, degrees (city_ocean.HC, as in 394)
LANE_HALF = 12.0                # channel cut half width: the shipping lane
CH_OFFS = (13.5, 15.0, 17.0)    # deg off the centreline
CH_RADII = (41500.0, 43500.0, 45500.0, 47500.0)
CHANNEL_STOPS = (("reach", "CHANNEL REACH", -1.0), ("row", "MANSION ROW", 1.0))
PORT_EXCL = (9000.0, 25000.0, 11000.0, 33000.0)    # port search water + margin (job 61, as in 394)
FAR_E = (22900.0, 41100.0, -11100.0, 13100.0)      # far-shore east slab + apron + margin
FAR_N = (-5100.0, 10100.0, 22900.0, 41100.0)       # far-shore north slab + apron + margin

L = []
STAT = {}
TEXT_Q = []                     # (label, words, x, y, z, yaw, size, color)
LIGHT_Q = []                    # (label, x, y, z, intensity, radius)
WORLD = None
WATER_IGNORE = []               # the bay's water planes: seabed traces look through them


def log(msg):
    L.append(str(msg))
    print("[pwtsx] " + str(msg))


def count(key, n=1):
    STAT[key] = STAT.get(key, 0) + n


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw=0.0, pitch=0.0, sx=1.0, sy=None, sz=None, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]


def ism_actor(label, sm, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    if sm is None:
        raise RuntimeError(f"mesh for {label} did not load")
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
    if mat is not None:
        comp.set_material(0, mat)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():
        if _m is not None:
            mel.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    if not shadow:
        comp.set_editor_property("cast_shadow", False)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("bulb", "led", "lens", "glow", "screen", "glass", "nav", "strip", "flag", "puck")
EMISSIVE = set()                # materials with an emissive term: their pieces cast no shadow either


class Batch:
    """Queues instances by (part, mesh, material); one ISM actor per queue at flush."""

    def __init__(self):
        self.q = {}
        self.warned = 0

    def _add(self, key, mesh, mat, t):
        mname = mat.get_name() if mat is not None else "-"
        self.q.setdefault((key, mesh, mname), (mesh, mat, []))[2].append(t)

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if sx < 0.5 or sy < 0.5 or sz < 0.5:
            if self.warned < 20:
                log(f"WARNING: degenerate box {key} at ({x:.0f},{y:.0f},{z:.0f}) {sx:.1f}x{sy:.1f}x{sz:.1f}, skipped")
            self.warned += 1
            return
        self._add(key, CUBE, mat, xform(x, y, z, yaw, pitch, sx / 100.0, sy / 100.0, sz / 100.0, roll))

    def cyl(self, key, mat, x, y, z, h, r, yaw=0.0, pitch=0.0, roll=0.0):
        if h < 0.5 or r < 0.5:
            return
        self._add(key, CYL, mat, xform(x, y, z, yaw, pitch, r / 50.0, r / 50.0, h / 100.0, roll))

    def ell(self, key, mat, x, y, z, rx, ry, rz, yaw=0.0):
        if rx < 0.5 or ry < 0.5 or rz < 0.5:
            return
        self._add(key, SPHERE, mat, xform(x, y, z, yaw, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, key, path, mat, t):
        self._add(key, path, mat, t)

    def flush(self):
        names = {}
        for (key, _mesh, _mname) in self.q:
            names[key] = names.get(key, 0) + 1
        n = 0
        for (key, mesh, mname), (_m, mat, ts) in self.q.items():
            label = key if names[key] == 1 else f"{key}_{mname}"
            ism_actor(label, mesh, mat, ts, shadow=not (key.startswith(NO_SHADOW) or mat in EMISSIVE))
            n += len(ts)
        log(f"instanced {n} pieces in {len(self.q)} actors")
        count("instances", n)
        count("ism_actors", len(self.q))
        self.q = {}
        return n


class Frame:
    """A local frame: +x along the pwtx_ dock to its pylon end, +y to its left, z from oz (deck top)."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw
        r = math.radians(yaw)
        self.c, self.s = math.cos(r), math.sin(r)

    def w(self, lx, ly):
        return self.ox + self.c * lx - self.s * ly, self.oy + self.s * lx + self.c * ly

    def box(self, key, mat, lx, ly, lz, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.w(lx, ly)
        self.b.box(key, mat, x, y, self.oz + lz, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def slab(self, key, mat, lx0, lx1, ly0, ly1, z0, z1):
        self.box(key, mat, (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0, (z0 + z1) / 2.0,
                 abs(lx1 - lx0), abs(ly1 - ly0), abs(z1 - z0))

    def cyl(self, key, mat, lx, ly, z0, z1, r):
        x, y = self.w(lx, ly)
        self.b.cyl(key, mat, x, y, self.oz + (z0 + z1) / 2.0, abs(z1 - z0), r, self.yaw)

    def ell(self, key, mat, lx, ly, lz, rx, ry, rz, yaw=0.0):
        x, y = self.w(lx, ly)
        self.b.ell(key, mat, x, y, self.oz + lz, rx, ry, rz, self.yaw + yaw)

    def mesh(self, key, mesh, mat, t):
        """A static-mesh instance at an already world-space transform t."""
        self.b.mesh(key, mesh, mat, t)

    def rod(self, key, mat, a, b, w, h=None):
        """A straight bar of square section w (x h) from local point a to b (each (lx, ly, lz))."""
        h = w if h is None else h
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
        self.box(key, mat, (a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0, (a[2] + b[2]) / 2.0,
                 ln, w, h, yaw, pitch)

    def tube(self, key, mat, a, b, r):
        """A round tube from local point a to b (each (lx, ly, lz))."""
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.5 or r < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(math.hypot(dx, dy), dz))
        x, y = self.w((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0)
        self.b.cyl(key, mat, x, y, self.oz + (a[2] + b[2]) / 2.0, ln, r, self.yaw + yaw, pitch)

    def text(self, label, words, lx, ly, lz, normal_deg, size, color):
        x, y = self.w(lx, ly)
        TEXT_Q.append((label, words, x, y, self.oz + lz, self.yaw + normal_deg, size, color))

    def aabb(self, lx0, lx1, ly0, ly1):
        pts = [self.w(a, b) for a in (lx0, lx1) for b in (ly0, ly1)]
        return min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)


WHITE_TEXT = unreal.Color(r=244, g=246, b=250, a=255)
AMBER_TEXT = unreal.Color(r=255, g=206, b=150, a=255)


# ------------------------------------------------------------------ materials
# key: (existing asset or None, fallback name, rgb, roughness, metallic, emissive)
MAT_SPEC = {
    "edge": ("/Game/Bay/M_Bay_Trim", "M_Pwtsx_Edge", (0.02, 0.02, 0.022), 0.50, 0.2, 0.0),
    "steel": ("/Game/Bay/M_Bay_Steel", "M_Pwtsx_Steel", (0.60, 0.61, 0.62), 0.30, 1.0, 0.0),
    "stainless": ("/Game/Bay/BoatsDetail/M_Boatd_Stainless", "M_Pwtsx_Stainless", (0.62, 0.63, 0.65), 0.25, 1.0, 0.0),
    "white": ("/Game/Bay/M_Bay_BoatWhite", "M_Pwtsx_White", (0.86, 0.87, 0.87), 0.30, 0.0, 0.0),
    "glass": ("/Game/Bay/M_Bay_BoatGlass", "M_Pwtsx_Glass", (0.02, 0.035, 0.06), 0.05, 0.3, 0.0),
    "dglass": ("/Game/Bay/MI_Bay_DarkGlass", "M_Pwtsx_DarkGlass", (0.02, 0.03, 0.04), 0.10, 0.2, 0.0),
    "navy": ("/Game/Bay/BoatsDetail/M_Boatd_GelNavy", "M_Pwtsx_Navy", (0.02, 0.05, 0.13), 0.15, 0.0, 0.0),
    "bulb": ("/Game/City/StreetLife/M_Lifex_BulbWarm", "M_Pwtsx_Bulb", (1.0, 0.75, 0.45), 0.40, 0.0, 12.0),
    "black": ("/Game/Materials/Exterior/M_Ext_Black", "M_Pwtsx_Black", (0.010, 0.010, 0.012), 0.50, 0.0, 0.0),
    "soil": ("/Game/City/Plazas/M_PLZ_Soil", "M_Pwtsx_Soil", (0.03, 0.025, 0.02), 0.95, 0.0, 0.0),
    "cushion": (None, "M_Pwtsx_Cushion", (0.70, 0.70, 0.68), 0.90, 0.0, 0.0),
    "led": (None, "M_Pwtsx_Led", (1.0, 0.62, 0.30), 0.50, 0.0, 10.0),
}


def make_mat(name, rgb, rough, metal, emit):
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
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
    M = {}
    reused = made = 0
    for key, (path, name, rgb, rough, metal, emit) in MAT_SPEC.items():
        mat = None
        if path and unreal.EditorAssetLibrary.does_asset_exist(path):
            mat = unreal.load_asset(path)
        if mat is None:
            if path:
                log(f"  material {key}: {path} missing, making {name}")
            mat = make_mat(name, rgb, rough, metal, emit)
            made += 1
        else:
            reused += 1
        if emit:
            EMISSIVE.add(mat)
        M[key] = mat
    log(f"materials: {reused} reused from the bay and street kits, {made} made in {ASSETS}")
    return M


# ------------------------------------------------------------------ meshes
MESH_PATHS = {
    "planter": "/Game/City/StreetLife/SM_Lifex_RoundPlanter",
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
}


def load_meshes():
    G = {}
    for key, path in MESH_PATHS.items():
        sm = unreal.load_asset(path)
        if sm is None:
            raise RuntimeError(f"mesh missing on main: {path} (needed by par_water_taxis_stops)")
        G[key] = sm
    log(f"meshes: {len(G)} loaded from the street-life and exterior kits")
    return G


# ------------------------------------------------------------------ finding the existing taxi stops
def _actor_text(a):
    """Best-effort read of a TextRenderActor's words ('' when it cannot be read)."""
    comp = getattr(a, "text_render", None)
    if comp is None:
        return ""
    for getter in ("editor", "attr"):
        try:
            v = comp.get_editor_property("text") if getter == "editor" else comp.text
        except Exception:  # noqa: BLE001
            continue
        if v:
            s = str(v).strip()
            if s and len(s) <= 60:
                return s
    return ""


def _centre_from_text(a, local_x, yaw_offset):
    """Dock centre (x, y, yaw) from a pwtx_ text actor at dock-local (local_x, 0)."""
    loc = a.get_actor_location()
    yaw = (float(a.get_actor_rotation().yaw) + yaw_offset) % 360.0
    r = math.radians(yaw)
    cx = float(loc.x) - (math.cos(r) * local_x)
    cy = float(loc.y) - (math.sin(r) * local_x)
    return cx, cy, yaw


def discover_stops():
    """The built pwtx_ taxi stops, from job 394's own name/kiosk texts. Read-only.

    Returns a list of dicts {tag, name, cx, cy, yaw, source}; empty when job 394 has
    not been run in this level yet (the caller then falls back to its planned stops).
    """
    actors = ea.get_all_level_actors()
    found = {}
    for a in actors:
        label = a.get_actor_label()
        if not label.startswith("pwtx_") or label.startswith(P):
            continue
        if label.endswith("_name"):
            tag = label[len("pwtx_"):-len("_name")]
            local_x, yaw_off = PYLON_X, -180.0
        elif label.endswith("_kiosk"):
            tag = label[len("pwtx_"):-len("_kiosk")]
            local_x, yaw_off = KIOSK_TEXT_X, 0.0
        else:
            continue
        if not tag or tag in found:
            continue
        try:
            cx, cy, yaw = _centre_from_text(a, local_x, yaw_off)
        except Exception as ex:  # noqa: BLE001
            log(f"stop text {label}: could not read its transform ({ex})")
            continue
        name = _actor_text(a) if label.endswith("_name") else ""
        if not name:
            name = KNOWN_NAMES.get(tag, tag.upper())
        found[tag] = {"tag": tag, "name": name, "cx": cx, "cy": cy, "yaw": yaw,
                      "source": label}
    stops = [found[t] for t in STOP_ORDER if t in found]
    stops += [found[t] for t in sorted(found) if t not in STOP_ORDER]
    for s in stops:
        log(f"found taxi stop {s['name']} ({s['tag']}) at ({s['cx']:.0f},{s['cy']:.0f}) "
            f"yaw {s['yaw']:.0f} from {s['source']}")
    missing = [t for t in STOP_ORDER if t not in found]
    if stops and missing:
        log(f"note: no pwtx_ stop found for {', '.join(missing)} (job 394 may have skipped "
            f"them); lounges are built only where a stop exists")
    return stops


# Fallback only (no pwtx_ stop in the level): job 394's own planned-stop checks.
def rects_overlap(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]


def trace_floor(x, y):
    """Seabed z at x, y traced down from just above the water with the water planes ignored."""
    r = unreal.SystemLibrary.line_trace_single(
        WORLD, unreal.Vector(x, y, WZ + 60.0), unreal.Vector(x, y, -20000.0),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, WATER_IGNORE, unreal.DrawDebugTrace.NONE, True)
    h = CC.hit_of(r)
    if h is None:
        return None
    t = h.to_tuple()
    if not t[0]:
        return None
    return t[5].z


def open_water(x0, x1, y0, y1, margin=200.0):
    """True when the footprint is over the bay's water with no dry ground above the waterline."""
    inside = any(x0 >= r[0] + margin and x1 <= r[1] - margin and y0 >= r[2] + margin and y1 <= r[3] - margin
                 for r in CC.WATER)
    if not inside:
        return False
    for dx in (x0, (x0 + x1) / 2.0, x1):
        for dy in (y0, (y0 + y1) / 2.0, y1):
            z = trace_floor(dx, dy)
            if z is not None and z > WZ - 10.0:
                return False
    return True


def fallback_stops():
    """Job 394's planned stops, for when none of its stops are in the level yet."""
    log("WARNING: no pwtx_ taxi stop found in the level; using job 394's planned stops. "
        "If job 394 has not run yet, these lounges stand at the planned deck level over "
        "open water until its dock is built under them")
    stops = [{"tag": t, "name": n, "cx": x, "cy": y, "yaw": yw, "source": "planned (job 394)"}
             for (t, n, x, y, yw) in FIXED_STOPS]
    probe = Frame(Batch(), 0.0, 0.0, DECK, 0.0)   # only for aabb() maths below
    for tag, name, side in CHANNEL_STOPS:
        done = False
        for r in CH_RADII:
            for off in CH_OFFS:
                ang = math.radians(HC + side * off)
                x, y = r * math.cos(ang), r * math.sin(ang)
                f = Frame(probe.b, x, y, DECK, HC)
                x0, x1, y0, y1 = f.aabb(140.0, 990.0, -350.0, 350.0)
                box = (x0, x1, y0, y1)
                if any(RWK.rw_keepout(dx, dy) for dx in (x0, x, x1) for dy in (y0, y, y1)):
                    continue
                if rects_overlap(box, PORT_EXCL) or rects_overlap(box, FAR_E) or rects_overlap(box, FAR_N):
                    continue
                if not open_water(x0, x1, y0, y1):
                    continue
                stops.append({"tag": tag, "name": name, "cx": x, "cy": y, "yaw": HC,
                              "source": "planned channel scan (job 394)"})
                done = True
                break
            if done:
                break
        if not done:
            log(f"{name}: no clear planned water on the channel slope; this stop is skipped")
    return stops


# ------------------------------------------------------------------ lounge pieces (dock-local, deck top z 0)
def post(f, M, key, lx, ly, size, top):
    f.box(key, M["white"], lx, ly, top / 2.0, size, size, top)
    f.cyl(key + "_foot", M["steel"], lx, ly, 0.0, 3.0, size + 3.0)


def roof_fascia(f, M, x0, x1, y0, y1):
    """Dark fascia strips hanging below a roof slab edge (slab bottom z 232)."""
    f.slab("roof_fascia", M["edge"], x0, x1, y0, y0 + 4.0, 226.0, 234.0)
    f.slab("roof_fascia", M["edge"], x0, x1, y1 - 4.0, y1, 226.0, 234.0)
    f.slab("roof_fascia", M["edge"], x0, x0 + 4.0, y0, y1, 226.0, 234.0)
    f.slab("roof_fascia", M["edge"], x1 - 4.0, x1, y0, y1, 226.0, 234.0)


def build_roof_west(f, M):
    for lx in (230.0, 600.0):
        for ly in (-205.0, 205.0):
            post(f, M, "lounge_post", lx, ly, 7.0, 232.0)
    f.slab("lounge_roof", M["white"], 170.0, 640.0, -280.0, 280.0, 232.0, 242.0)
    roof_fascia(f, M, 170.0, 640.0, -280.0, 280.0)
    f.slab("lounge_led", M["led"], 220.0, 590.0, -1.5, 1.5, 229.0, 232.0)
    for lx in (300.0, 500.0):
        for ly in (-140.0, 140.0):
            f.cyl("lounge_puck", M["bulb"], lx, ly, 228.0, 232.0, 6.0)
    count("roofs_west")


def build_roof_east(f, M):
    for ly in (-195.0, 195.0):
        post(f, M, "coffee_roof_post", 835.0, ly, 6.0, 232.0)
    f.slab("coffee_roof", M["white"], 820.0, 990.0, -210.0, 210.0, 232.0, 242.0)
    roof_fascia(f, M, 820.0, 990.0, -210.0, 210.0)
    f.slab("coffee_led", M["led"], 850.0, 960.0, -1.5, 1.5, 229.0, 232.0)
    count("roofs_east")


def build_sofa(f, M, side):
    """A two-seat lounge sofa at x 420, centred y = side*135, facing the table (side -1 south, +1 north)."""
    cy = side * 135.0
    f.box("sofa_base", M["edge"], 420.0, cy, 22.0, 220.0, 74.0, 44.0)
    f.box("sofa_kick", M["black"], 420.0, cy - side * 38.0, 9.0, 210.0, 3.0, 18.0)
    for lx in (368.0, 472.0):
        f.box("sofa_seat", M["cushion"], lx, cy, 47.0, 98.0, 64.0, 7.0)
        # positive roll turns local +y toward -z, so the top of a back tilts toward +y:
        # roll +8*side leans each back away from the table, onto its own side
        f.box("sofa_back", M["cushion"], lx, cy + side * 26.0, 68.0, 98.0, 14.0, 40.0, roll=8.0 * side)
    f.box("sofa_shell", M["white"], 420.0, cy + side * 34.0, 62.0, 220.0, 8.0, 52.0, roll=6.0 * side)
    for lx in (318.0, 522.0):
        f.box("sofa_arm", M["white"], lx, cy, 57.0, 16.0, 74.0, 26.0)
        f.box("sofa_armtop", M["edge"], lx, cy, 72.0, 18.0, 76.0, 4.0)
    f.box("sofa_pillow", M["navy"], 355.0, cy + side * 8.0, 64.0, 36.0, 13.0, 36.0, yaw=20.0 * side)
    count("sofas")


def build_table(f, M):
    f.box("table_top", M["white"], 420.0, 0.0, 40.0, 150.0, 75.0, 5.0)
    f.box("table_edge", M["steel"], 420.0, 0.0, 36.5, 154.0, 79.0, 3.0)
    f.cyl("table_stem", M["steel"], 420.0, 0.0, 5.0, 35.0, 4.0)
    f.cyl("table_foot", M["steel"], 420.0, 0.0, 0.0, 5.0, 28.0)
    # a lit lantern and two cups on the table
    f.cyl("table_lantern_base", M["edge"], 420.0, -18.0, 42.5, 44.5, 7.0)
    f.cyl("table_lantern", M["bulb"], 420.0, -18.0, 44.5, 58.0, 6.0)
    f.cyl("table_lantern_cap", M["edge"], 420.0, -18.0, 58.0, 60.0, 7.5)
    for (lx, ly) in ((385.0, 15.0), (455.0, -12.0)):
        f.cyl("table_cup", M["white"], lx, ly, 42.5, 49.5, 4.0)
    count("tables")


def build_chair(f, M, side):
    """A lounge chair at (600, side*125) facing the table."""
    cy = side * 125.0
    f.box("chair_base", M["edge"], 600.0, cy, 22.0, 66.0, 62.0, 44.0)
    f.box("chair_seat", M["cushion"], 600.0, cy, 47.0, 60.0, 56.0, 7.0)
    f.box("chair_back", M["cushion"], 600.0, cy + side * 22.0, 68.0, 62.0, 13.0, 40.0, roll=8.0 * side)
    f.box("chair_shell", M["white"], 600.0, cy + side * 30.0, 62.0, 66.0, 7.0, 52.0, roll=6.0 * side)
    for lx in (573.0, 627.0):
        f.box("chair_arm", M["white"], lx, cy, 57.0, 12.0, 62.0, 26.0)
        f.box("chair_armtop", M["edge"], lx, cy, 72.0, 14.0, 64.0, 4.0)
    count("chairs")


def build_coffee(f, M, tag):
    """The coffee window facing west (-x, toward the seating): counter, machine, pastry
    case, back shelf, hanging menu, and the two back posts that carry the coffee roof."""
    for ly in (-185.0, 185.0):
        post(f, M, "coffee_post", 975.0, ly, 6.0, 232.0)
    f.box("coffee_body", M["edge"], 950.0, 0.0, 51.0, 80.0, 350.0, 102.0)
    f.box("coffee_kick", M["black"], 907.5, 0.0, 9.0, 5.0, 354.0, 18.0)
    f.box("coffee_top", M["white"], 946.0, 0.0, 105.0, 84.0, 366.0, 6.0)
    f.box("coffee_shelf_front", M["steel"], 896.0, 0.0, 102.0, 20.0, 300.0, 4.0)
    # espresso machine on the south half of the top
    f.box("espresso_body", M["stainless"], 962.0, -85.0, 126.0, 44.0, 70.0, 36.0)
    f.box("espresso_top", M["black"], 962.0, -85.0, 146.0, 48.0, 74.0, 4.0)
    for ly in (-102.0, -68.0):
        f.box("espresso_head", M["black"], 939.0, ly, 124.0, 4.0, 14.0, 10.0)
    f.box("espresso_tray", M["steel"], 936.0, -85.0, 110.0, 8.0, 62.0, 4.0)
    f.tube("espresso_wand", M["stainless"], (942.0, -52.0, 130.0), (930.0, -30.0, 114.0), 1.6)
    # grinder and pitchers at the north end of the top
    f.cyl("grinder_body", M["black"], 968.0, 158.0, 108.0, 138.0, 11.0)
    f.cyl("grinder_hopper", M["edge"], 968.0, 158.0, 138.0, 150.0, 8.0)
    f.cyl("pitcher", M["stainless"], 930.0, 160.0, 108.0, 118.0, 6.0)
    # glazed pastry case on the north half: base, posts, glass top and front, cakes
    f.box("pastry_base", M["steel"], 935.0, 95.0, 112.0, 50.0, 110.0, 8.0)
    for lx in (915.0, 955.0):
        for ly in (45.0, 145.0):
            f.box("pastry_post", M["steel"], lx, ly, 132.0, 3.0, 3.0, 32.0)
    f.box("pastry_glass", M["glass"], 935.0, 95.0, 149.5, 44.0, 102.0, 3.0)
    f.box("pastry_glass_front", M["glass"], 914.0, 95.0, 132.0, 2.0, 102.0, 32.0)
    for i, ly in enumerate((62.0, 95.0, 128.0)):
        f.box("pastry_cake", M["white"] if i % 2 == 0 else M["cushion"], 935.0, ly, 121.0, 28.0, 20.0, 10.0)
    # cup stacks on the top
    f.cyl("cup_stack", M["white"], 928.0, -25.0, 108.0, 124.0, 6.0)
    f.cyl("cup_stack", M["white"], 928.0, -8.0, 108.0, 120.0, 5.0)
    # header beam between the back posts, a shelf behind the hatch, cups on it
    f.box("coffee_header", M["edge"], 975.0, 0.0, 225.0, 30.0, 370.0, 14.0)
    f.box("coffee_shelf", M["steel"], 972.0, 0.0, 158.0, 24.0, 320.0, 4.0)
    for ly in (-120.0, -60.0, 0.0, 60.0, 120.0):
        f.cyl("shelf_cup", M["white"], 970.0, ly, 160.0, 172.0, 5.0)
    # hanging menu board, its face toward the seating (-x)
    f.box("menu_board", M["edge"], 958.0, 0.0, 185.0, 6.0, 220.0, 44.0)
    f.box("menu_face", M["dglass"], 954.5, 0.0, 185.0, 3.0, 208.0, 36.0)
    for ly in (-80.0, 80.0):
        f.box("menu_hanger", M["steel"], 958.0, ly, 213.0, 3.0, 3.0, 14.0)
    f.text(f"{tag}_coffee", "COFFEE", 950.0, 0.0, 194.0, 180.0, 11.0, AMBER_TEXT)
    f.text(f"{tag}_coffee_open", "OPEN ALL DAY", 950.0, 0.0, 176.0, 5.0, WHITE_TEXT)
    count("coffees")


def build_stools(f, M):
    for ly in (-115.0, 0.0, 115.0):
        f.cyl("stool_seat", M["edge"], 860.0, ly, 61.0, 68.0, 18.0)
        f.cyl("stool_cushion", M["cushion"], 860.0, ly, 68.0, 71.0, 17.0)
        f.cyl("stool_stem", M["steel"], 860.0, ly, 6.0, 61.0, 3.5)
        f.cyl("stool_foot", M["steel"], 860.0, ly, 0.0, 5.0, 16.0)
    count("stools", 3)


def build_map_board(f, M, tag):
    """Double-sided wayfinding totem at the lounge entrance (x 155, across the deck)."""
    for ly in (-75.0, 75.0):
        f.box("map_post", M["steel"], 155.0, ly, 50.0, 8.0, 8.0, 100.0)
        f.cyl("map_base", M["edge"], 155.0, ly, 0.0, 3.0, 11.0)
    f.box("map_panel", M["edge"], 155.0, 0.0, 160.0, 8.0, 190.0, 120.0)
    f.box("map_cap", M["white"], 155.0, 0.0, 224.0, 14.0, 202.0, 8.0)
    f.box("map_face_w", M["dglass"], 149.5, 0.0, 160.0, 3.0, 176.0, 104.0)
    f.box("map_face_e", M["dglass"], 160.5, 0.0, 160.0, 3.0, 176.0, 104.0)
    bands = ((172.0, "navy"), (154.0, "led"), (136.0, "steel"))
    for zc, mk in bands:
        f.box("map_band", M[mk], 146.5, 0.0, zc, 3.0, 116.0, 8.0)
        f.box("map_band", M[mk], 163.5, 0.0, zc, 3.0, 116.0, 8.0)
    for ly in (-42.0, -14.0, 14.0, 42.0):
        f.box("map_dot", M["white"], 145.0, ly, 154.0, 2.0, 7.0, 7.0)
        f.box("map_dot", M["white"], 165.0, ly, 154.0, 2.0, 7.0, 7.0)
    f.text(f"{tag}_map_w", "BAY LINE MAP", 141.0, 0.0, 206.0, 180.0, 9.0, WHITE_TEXT)
    f.text(f"{tag}_map_w2", "EVERY 10 MIN", 141.0, 0.0, 120.0, 180.0, 5.0, AMBER_TEXT)
    f.text(f"{tag}_map_e", "BAY LINE MAP", 169.0, 0.0, 206.0, 0.0, 9.0, WHITE_TEXT)
    f.text(f"{tag}_map_e2", "EVERY 10 MIN", 169.0, 0.0, 120.0, 0.0, 5.0, AMBER_TEXT)
    count("map_boards")


def build_planter(f, M, G, lx, ly):
    rs = 55.0 / 61.0
    f.mesh("lounge_planter", MESH_PATHS["planter"], None,
           xform(*f.w(lx, ly), f.oz, f.yaw, 0.0, rs, rs, rs))
    f.cyl("planter_soil", M["soil"], lx, ly, 45.0 * rs, 47.0, 49.0)
    x, y = f.w(lx, ly)
    f.b.mesh("planter_shrub", MESH_PATHS["shrub"], None, xform(x, y, f.oz + 52.0, f.yaw, 0.0, 0.55, 0.55, 0.55))
    count("planters")


def build_lamp(f, M, lx, ly):
    f.cyl("lamp_base", M["edge"], lx, ly, 0.0, 3.0, 12.0)
    f.cyl("lamp_pole", M["steel"], lx, ly, 3.0, 300.0, 3.5)
    f.cyl("lamp_collar", M["edge"], lx, ly, 282.0, 290.0, 5.5)
    f.ell("lamp_globe", M["bulb"], lx, ly, 312.0, 15.0, 15.0, 17.0)
    f.cyl("lamp_cap", M["edge"], lx, ly, 329.0, 333.0, 7.0)
    f.ell("lamp_finial", M["edge"], lx, ly, 336.0, 4.0, 4.0, 4.0)
    count("lamps")


# ------------------------------------------------------------------ one stop
def chk(clear, f, lx0, lx1, ly0, ly1, z0, z1, what):
    x0, x1, y0, y1 = f.aabb(lx0, lx1, ly0, ly1)
    return clear.is_clear(x0, x1, y0, y1, f.oz + z0, f.oz + z1, margin=MARGIN, what=what)


def build_stop(b, M, G, clear, stop):
    """One lounge: check every element first, then queue the clear ones (or nothing at all)."""
    tag, name = stop["tag"], stop["name"]
    cx, cy, yaw = stop["cx"], stop["cy"], stop["yaw"]
    what = f"lounge {name} ({tag}) at ({cx:.0f},{cy:.0f})"
    # Ground first: the lounge stands on the pwtx_ deck. Sample a clear deck point.
    probe = Frame(b, cx, cy, DECK, yaw)
    gx, gy = probe.w(450.0, -250.0)
    gz = clear.ground(gx, gy)
    if gz is not None and abs(gz - DECK) <= 30.0:
        oz = gz
    else:
        oz = DECK
        log(f"{what}: ground trace at the sample point read {gz}, not the pwtx_ deck "
            f"(DECK {DECK:.0f}); standing the lounge at DECK")
    f = Frame(b, cx, cy, oz, yaw)
    # Keep-out guard over the whole lounge footprint (discovered stops already clear it).
    pts = [f.w(lx, ly) for lx in (140.0, 565.0, 990.0) for ly in (-350.0, 0.0, 350.0)]
    if any(RWK.rw_keepout(px, py) for px, py in pts):
        log(f"skip {what}: footprint inside the River Walk keep-out")
        return False
    # --- check everything before queueing anything
    ok = {}
    ok["sofa_s"] = chk(clear, f, 300, 540, -185, -90, 0, 95, f"{what} south sofa")
    ok["sofa_n"] = chk(clear, f, 300, 540, 90, 185, 0, 95, f"{what} north sofa")
    ok["table"] = chk(clear, f, 345, 495, -40, 40, 0, 60, f"{what} table")
    ok["chair_s"] = chk(clear, f, 565, 635, -165, -85, 0, 95, f"{what} south chair")
    ok["chair_n"] = chk(clear, f, 565, 635, 85, 165, 0, 95, f"{what} north chair")
    ok["rug"] = chk(clear, f, 300, 560, -210, 210, 0, 2, f"{what} deck mat")
    posts_ok = True
    for lx in (230.0, 600.0):
        for ly in (-205.0, 205.0):
            posts_ok = chk(clear, f, lx - 5, lx + 5, ly - 5, ly + 5, 0, 232,
                           f"{what} roof post ({lx:.0f},{ly:.0f})") and posts_ok
    roof_ok = chk(clear, f, 170, 640, -280, 280, 226, 242, f"{what} seating roof") and posts_ok
    ok["roof_west"] = roof_ok
    ok["coffee"] = chk(clear, f, 886, 990, -190, 190, 0, 232, f"{what} coffee window")
    for ly in (-185.0, 185.0):
        ok["coffee"] = chk(clear, f, 970, 980, ly - 5, ly + 5, 0, 232,
                           f"{what} coffee back post ({ly:.0f})") and ok["coffee"]
    eposts_ok = True
    for ly in (-195.0, 195.0):
        eposts_ok = chk(clear, f, 830, 840, ly - 5, ly + 5, 0, 232,
                        f"{what} coffee roof post ({ly:.0f})") and eposts_ok
    ok["roof_east"] = chk(clear, f, 820, 990, -210, 210, 226, 242, f"{what} coffee roof") and eposts_ok
    ok["stools"] = chk(clear, f, 840, 885, -135, 135, 0, 70, f"{what} coffee stools")
    ok["map"] = chk(clear, f, 140, 167, -105, 105, 0, 230, f"{what} map board")
    ok["planter_s"] = chk(clear, f, 120, 230, -345, -235, 0, 175, f"{what} south planter")
    ok["planter_n"] = chk(clear, f, 120, 230, 235, 345, 0, 175, f"{what} north planter")
    ok["lamp_n"] = chk(clear, f, 535, 565, 290, 320, 0, 340, f"{what} north lamp")
    ok["lamp_ne"] = chk(clear, f, 860, 900, 280, 320, 0, 340, f"{what} north-east lamp")
    ok["lamp_s"] = chk(clear, f, 535, 565, -320, -290, 0, 340, f"{what} south lamp")
    # --- core: a roof on its posts, at least one sofa and the table, or nothing at all
    if not (ok["roof_west"] and ok["table"] and (ok["sofa_s"] or ok["sofa_n"])):
        log(f"skip {what}: lounge core not clear (roof {ok['roof_west']}, table {ok['table']}, "
            f"sofas {ok['sofa_s']}/{ok['sofa_n']}); nothing built here")
        return False
    # --- queue the clear elements only
    build_roof_west(f, M)
    if ok["rug"]:
        f.slab("lounge_rug", M["edge"], 300.0, 560.0, -210.0, 210.0, 0.0, 1.6)
        count("rugs")
    if ok["sofa_s"]:
        build_sofa(f, M, -1.0)
    if ok["sofa_n"]:
        build_sofa(f, M, 1.0)
    build_table(f, M)
    if ok["chair_s"]:
        build_chair(f, M, -1.0)
    if ok["chair_n"]:
        build_chair(f, M, 1.0)
    if ok["coffee"]:
        build_coffee(f, M, tag)
        if ok["stools"]:
            build_stools(f, M)
        if ok["roof_east"]:
            build_roof_east(f, M)
    if ok["map"]:
        build_map_board(f, M, tag)
    if ok["planter_s"]:
        build_planter(f, M, G, 175.0, -290.0)
    if ok["planter_n"]:
        build_planter(f, M, G, 175.0, 290.0)
    if ok["lamp_n"]:
        build_lamp(f, M, 550.0, 305.0)
    if ok["lamp_ne"]:
        build_lamp(f, M, 880.0, 300.0)
    if ok["lamp_s"]:
        build_lamp(f, M, 550.0, -305.0)
    lx, ly = f.w(420.0, 0.0)
    LIGHT_Q.append((f"{tag}_lounge", lx, ly, oz + 215.0, 450.0, 600.0))
    if ok["coffee"]:
        lx, ly = f.w(905.0, 0.0)
        LIGHT_Q.append((f"{tag}_coffee_light", lx, ly, oz + 200.0, 300.0, 450.0))
    x0, x1, y0, y1 = f.aabb(140.0, 990.0, -350.0, 350.0)
    clear.claim(x0, x1, y0, y1, oz, oz + 355.0)
    complete = ok["roof_west"] and ok["coffee"] and ok["map"] and ok["table"]
    count("stops_built")
    if complete:
        count("stops_complete")
    log(f"{name}: lounge built at ({cx:.0f},{cy:.0f}) yaw {yaw:.0f} "
        f"({'complete' if complete else 'partial'}: coffee {ok['coffee']}, map {ok['map']}, "
        f"sofas {ok['sofa_s']}/{ok['sofa_n']}, chairs {ok['chair_s']}/{ok['chair_n']}, "
        f"planters {ok['planter_s']}/{ok['planter_n']}, lamps {ok['lamp_n']}/{ok['lamp_ne']}/{ok['lamp_s']})")
    return True


# ------------------------------------------------------------------ texts and lights
def spawn_texts():
    n = 0
    for label, words, x, y, z, yaw, size, color in TEXT_Q:
        try:
            a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                          unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
            c = a.text_render
            try:
                c.set_editor_property("text", words)
            except Exception:  # noqa: BLE001
                c.set_text(words)
            c.set_editor_property("world_size", float(size))
            c.set_editor_property("text_render_color", color)
            try:
                c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
                c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
            except Exception as e:  # noqa: BLE001
                log(f"  text alignment not set for {label}: {e}")
            a.set_actor_label(P + label)
            a.set_folder_path(FOLDER + "/Text")
            n += 1
        except Exception as e:  # noqa: BLE001
            log(f"text {label} not made: {e}")
    count("texts", n)


def spawn_lights():
    n = 0
    for label, x, y, z, inten, rad in LIGHT_Q:
        try:
            a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
            c = a.point_light_component
            c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
            c.set_editor_property("intensity", float(inten))
            c.set_editor_property("attenuation_radius", float(rad))
            c.set_editor_property("use_temperature", True)
            c.set_editor_property("temperature", 2700.0)
            c.set_editor_property("cast_shadows", False)
            a.set_actor_label(P + label)
            a.set_folder_path(FOLDER + "/Lights")
            n += 1
        except Exception as e:  # noqa: BLE001
            log(f"light {label} not made: {e}")
    count("lights", n)


# ------------------------------------------------------------------ run
def clear_old():
    mine = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in mine:
        ea.destroy_actor(a)
    return len(mine)


def main():
    global WORLD, WATER_IGNORE
    WORLD = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    WATER_IGNORE = [a for a in ea.get_all_level_actors() if "water" in a.get_actor_label().lower()]
    log(f"water surfaces ignored by the seabed traces: {len(WATER_IGNORE)}")
    # every asset is loaded and checked before anything is destroyed
    M = build_materials()
    G = load_meshes()
    n_old = clear_old()
    log(f"destroyed {n_old} {P}* actors (earlier run)")
    CLEAR = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    stops = discover_stops()
    if not stops:
        stops = fallback_stops()
    b = Batch()
    made = 0
    for stop in stops:
        if build_stop(b, M, G, CLEAR, stop):
            made += 1
    b.flush()
    spawn_texts()
    spawn_lights()
    log(f"made {made} of {len(stops)} water-taxi lounges "
        f"({STAT.get('stops_complete', 0)} complete, {made - STAT.get('stops_complete', 0)} partial; "
        f"the rest skipped and logged above)")
    for k in sorted(STAT):
        log(f"stat {k}: {STAT[k]}")


try:
    _base = os.path.splitext(__file__)[0]
except NameError:
    _base = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),
                         "Scripts", "par_water_taxis_stops")

try:
    main()
except Exception:  # noqa: BLE001
    L.append("ERROR:\n" + traceback.format_exc())
    print("[pwtsx] ERROR\n" + traceback.format_exc())
    raise
finally:
    with open(_base + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
