"""par_jazz_rooftops: rooftop jazz lounges downtown (job 835 of the office swarm).

SWARM.md job table, row 835, word for word:
"| 835 | `par_jazz_rooftops` | Rooftop jazz lounges downtown: a small stage, low sofas, a long bar, glass rails over the city | `pjrfx_` | `City/Paradise/RooftopJazz` |  | open |"

Governing text (SWARM.md, "Passes on 752-789 and paradise layer 8 (797-837, Dec 13)"), word for word:
"818-837 are add-only hangouts for every family, with the same rules as 739-758: own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where that finds
nothing, invented names, no people, no real brands, no browns on furniture, never Ryan's tower, clear of
every earlier job's pieces. ... Anything in the bay stays clear of every boat lane. Every RULES.md pass
holds. No final pass."

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of places to hang
out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai + Vegas + Miami + bougie Chicago +
Rodeo drive + Hawaii paradise ... all loaded with places to hang out and enjoy the ambiance of that place
while talking to others. This is a virtual world!"

What it builds (label prefix pjrfx_, folder City/Paradise/RooftopJazz, existing materials and the real
palm/leaf-card meshes only, nothing created and nothing saved): up to four rooftop jazz lounges on
downtown roofs, one per roof plane. Each venue (deck 22x15 m down to 14x12 m, either orientation):
- a pale paver deck on a dark sub-slab with a dark border course (top z 12, border top z 15: no two
  surfaces share a height) inside a glass balustrade with a gate gap on the north (+ly) edge;
- a small stage at the view (+lx) end: a skirted platform, a slatted timber-free backdrop screen with
  warm glow strips, a lit invented-name sign facing the audience, a drum kit, a double bass on a stand,
  two mic stands, two music stands and two speaker cabinets at the stage corners;
- low sofas and lounge chairs facing the stage with coffee and side tables;
- a long bar along the back edge: a finned dark-metal counter (pale stone top, brass footrail, warm LED
  strip under the overhang), stools facing it, a back bar behind (panel, three lit shelves with bottles,
  warm strips), taps, glasses and an ice bucket on the top, kegs and an ice chest in the bartender's gap;
- a fire bowl lounge in the back corner on decks 19 m and up (stone bowl, ember bed, flame cones,
  three stools facing the fire, the south side open to the room), four festoon poles with sagging warm bulb strings round the deck edge,
  two gate lanterns, and two
  planters with real palms (SM_ext_palm) and leaf-card shrubs;
- two shadowless warm point lights (bar light, stage light), a third (fire light) with the fire lounge. No people, no real brands, invented names
  only, no browns on furniture (slate/navy cushions, pale stone, black metal, steel; brass only in small
  fittings, as the earlier rooftop jobs do). No slides, so no Rides JSONs are needed.

Where (found at run time, nothing guessed): downtown roofs only, the way hang_rooftops.py (job 265)
finds them: real-building rooftop slabs (hqk_/bldk_/entx_ "_rooftop") and generated tower (towx_) roofs
on the downtown grid west of the Paseo, at least 15 m over the street, flat (six of eight neighbours at
the same height on the host's own surface). A venue spot is taken only when a dense trace grid over the
whole footprint (plus a 2 m ring outside it on towx_) lands on that host roof at one height, Clearance
(4 m margin) passes over the footprint, no rooftop plant/hatch sits within 4 m (low parapets and rails
may sit closer), no piece from an earlier rooftop-dressing job sits within 2 m, and the venue's own
furniture plan (layout_venue's rectangles) has no overlapping pieces and stays inside the rail line. One
venue per roof plane. Everything that does not validate is skipped and logged; a run with no qualifying
roof ends cleanly and builds nothing.

Safety: additions only. The only actors ever destroyed are pjrfx_* from a previous run of this script,
and that happens only after every material and mesh has loaded, so a missing asset leaves an old build
standing. Nothing existing is moved, hidden, re-materialled or deleted; nothing is hidden by this job.

Run in the live editor (PC session only):
    py "Scripts/par_jazz_rooftops.py"
Log: par_jazz_rooftops.txt next to this script. Safe to re-run (destroys only pjrfx_* first).
Units are centimetres, z is up.
Model: Muse Spark 1.3
"""

import math
import os
import random
import re
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import city_plan as CP  # noqa: E402

P = "pjrfx_"
FOLDER = "City/Paradise/RooftopJazz"

HT = "/Game/City/Hangout/Downtown/"
SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
PLZ = "/Game/City/Plazas/"
SG = "/Game/City/Signage/"

# Existing materials only, first choice first. A key with nothing loadable stops the run before anything
# is destroyed (RULES checklist item 8). Every path below was checked under unreal/Content/ on this branch.
MATS = {
    "stone": [HT + "M_Hrtx_StonePale", SF + "MI_SF_PaleStone", PLZ + "M_PLZ_White"],
    "stone_mid": [HT + "M_Hrtx_StoneMid", SF + "MI_SF_Stone", PLZ + "M_PLZ_Concrete"],
    "deck_dark": [HT + "M_Hrtx_DarkStone", PLZ + "M_PLZ_Black"],
    "white": [HT + "M_Hrtx_White", PLZ + "M_PLZ_White"],
    "glass": [SF + "MI_SF_Glass"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_Black"],
    "dark": [SF + "MI_SF_BlackMetal", HT + "M_Hrtx_BlackMetal"],
    "steel": [HT + "M_Hrtx_Steel", LX + "M_Lifex_BrushedSteel"],
    "brass": [HT + "M_Hrtx_Brass", SF + "MI_SF_BrassGold"],
    "cushion": [HT + "M_Hrtx_FabricSlate", LX + "M_Lifex_Black"],
    "cream": [HT + "M_Hrtx_FabricWhite", PLZ + "M_PLZ_White"],
    "table_top": [LX + "M_Lifex_TableTop", HT + "M_Hrtx_StonePale"],
    "glow": [HT + "M_Hrtx_GlowWarm", SG + "M_SGN_GlowWarm"],
    "bulb": [LX + "M_Lifex_BulbWarm", HT + "M_Hrtx_GlowWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber", LX + "M_Lifex_BulbWarm"],
    "flame": [HT + "M_Hrtx_Flame", LX + "M_Lifex_BulbAmber"],
    "coal": [HT + "M_Hrtx_Coal", PLZ + "M_PLZ_Black"],
    "lantern": [HT + "M_Hrtx_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "soil": [HT + "M_Hrtx_Soil", LX + "M_Lifex_Soil"],
    "planter": [LX + "M_Lifex_PlanterStone", HT + "M_Hrtx_StoneMid"],
    "bottle": [SF + "MI_SF_Bottle"],
    "bottle_amber": [HT + "M_Hrtx_BottleAmber", SF + "MI_SF_Bottle"],
    "bottle_green": [HT + "M_Hrtx_BottleGreen", SF + "MI_SF_Bottle"],
    "leaf": [LX + "M_Lifex_LeafA"],
    "wire": [LX + "M_Lifex_Wire", LX + "M_Lifex_Black"],
    "bronze": [SF + "MI_SF_Bronze", SF + "MI_SF_BlackMetal"],
}

PALM = "/Game/Exterior/Props/SM_ext_palm"        # real palm, pivot at the base (~9.5 m at scale 1)
LEAF = "/Game/City/StreetLife/SM_Lifex_LeafA"     # leaf-card cluster mesh for the planter shrubs

LOG = []
COUNT = {}
SKIPPED = []
M = {}
PALM_OK = [False]
PALM_H = [950.0]      # palm height at scale 1, read from its bounds when it loads
LEAF_OK = [False]
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
CONE = "/Engine/BasicShapes/Cone"
SPHERE = "/Engine/BasicShapes/Sphere"

# Venue sizes (cm), deck (along lx by ly): largest first. The smallest deck is 14 x 12 m.
SIZES = [(2200.0, 1500.0), (1900.0, 1400.0), (1600.0, 1300.0), (1400.0, 1200.0)]
RAIL_IN = 32.0            # every furniture rectangle must stay this far inside the deck edge (the rail line)
STEP = 600.0              # roof scan lattice (6 m, the hang_rooftops way)
ROOF_MIN = 1500.0         # a roof must be at least this far above the street (15 m rule)
FLAT_TOL = 60.0           # neighbouring traces count as the same roof within this (cm)
FLAT_R = 320.0            # neighbour sampling radius for the flat test
FLAT_NEED = 6             # of the 8 neighbours
MARGIN = 400.0            # keep 4 m clear of rooftop plant, cranes, helipads and hatches
CHECK_H = 600.0           # clearance height over the roof (palm crowns top out at deck + ~500)
MAX_VENUES = 4
MAX_LIGHTS = 12           # three real lights per venue at most (bar, stage, fire)
REAL_PREFIXES = ("hqk_", "bldk_", "entx_")
ROOF_SURFACE = re.compile(r"_rooftop(_\d+)?$")
# Earlier jobs that dress roofs: a venue never lands within 2 m of one of their pieces.
DRESSED_PREFIXES = (
    "hrtx_", "hbzx_", "hrwx_", "hstx_", "hnex_", "hmrx_", "hbcx_", "hupx_", "hartx_", "hnwx_", "hnbx_",
    "hotx_", "hspx_", "hgdx_", "htpx_", "hwlx_", "hlkx_", "hcpx_", "hesx_", "hfsx_", "hmkx_",
    "hmux_", "hcnx_", "hrsx_",
    "amrx_", "amnwx_", "amnbx_", "amgdx_", "amhlx_", "amesx_", "amlkx_", "amupx_", "amdtx_", "amwpx_",
    "pskx_", "ptrx_", "pisx_", "pbgx_", "phlx_", "pftx_", "pgax_", "pzlx_", "pskbx_", "pbdx_", "pcwx_",
    "pcbx_", "pmgx_", "pnmx_", "paqx_", "pirx_", "pgkx_", "pbwx_", "padx_", "pbfx_", "pbsx_", "pbvx_",
    "plhx_", "pawx_", "prgx_", "prcx_", "prkx_", "pinfx_", "pdjx_", "prhtx_", "prtx_", "pprcx_",
    "prbqx_", "prcpx_", "prmgx_", "prtnx_", "prghx_", "psobx_", "prtkx_",
    "rtopx_",
)
NAMES = ["VELVET HOUR", "MOONRISE BRASS", "STARLIGHT JAZZ", "COPPER MOON"]


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. Raises before anything is destroyed when a key has
    nothing loadable (every path was checked under unreal/Content/ on this branch)."""
    for key, paths in MATS.items():
        for i, path in enumerate(paths):
            if eal.does_asset_exist(path):
                mat = unreal.load_asset(path)
                if mat is not None:
                    M[key] = mat
                    if i:
                        log(f"material {key}: first choice missing, using {path}")
                    break
        else:
            raise RuntimeError(f"no existing material for '{key}' (tried {', '.join(paths)})")
    log(f"materials: {len(M)} existing assets loaded, none created")
    PALM_OK[0] = eal.does_asset_exist(PALM)
    if PALM_OK[0]:
        try:
            bb = unreal.load_asset(PALM).get_bounding_box()
            PALM_H[0] = max(bb.max.z - bb.min.z, 1.0)
        except Exception as e:  # noqa: BLE001
            log(f"  note: palm bounds not read ({e}); assuming {PALM_H[0]:.0f} cm at scale 1")
        log(f"palm mesh: {PALM} ({PALM_H[0]:.0f} cm tall at scale 1)")
    else:
        log(f"  WARNING: palm mesh missing ({PALM}): planters get leaf-card shrubs only")
    LEAF_OK[0] = eal.does_asset_exist(LEAF)
    if not LEAF_OK[0]:
        log(f"  note: leaf-card mesh missing ({LEAF}): shrubs would be plain ellipsoids")


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()
_used_labels = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    sm = unreal.load_asset(mesh)
    if sm is None:
        raise RuntimeError(f"mesh not loadable: {mesh}")
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a pjrfx_ actor to clean up next run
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
    if mat is not None:            # None keeps the real palm mesh's own slot materials
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM
    base = mat.get_base_material() if mat is not None and hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("glow", "bulb", "lantern", "water", "glass", "bottle", "flame", "wire")


class Batch:
    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is None:             # a real kit mesh keeps its own slot materials
            mk = "-"
        elif mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, z0, z1, r, ry=None):
        """A cylinder centred on x, y between z0 and z1, its axis along local z."""
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or z1 - z0 < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, (z0 + z1) / 2.0, 0.0, 0.0, 0.0,
                                         r / 50.0, ry / 50.0, (z1 - z0) / 100.0))

    def rod(self, label, mk, x, y, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, zc, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def cone(self, label, mk, x, y, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if min(r, length) < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, zc, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, zc, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, zc, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, mesh_path, mk, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
        if min(abs(sx), abs(sy), abs(sz)) < 0.001:
            return
        self._put(label, mesh_path, mk, xform(x, y, z, yaw, pitch, roll, sx, sy, sz))

    def text(self, label, text, x, y, z, size, rgb, yaw=0.0):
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
            ism_actor(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      None if mk == "-" else M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []
        return n


def give_label(label):
    """A unique actor label with our prefix (a re-run destroys all pjrfx_ actors first)."""
    lab = P + label
    k = 2
    while lab in _used_labels:
        lab = P + f"{label}_{k}"
        k += 1
    _used_labels.add(lab)
    return lab


def text_now(label, text, x, y, z, yaw, size, rgb):
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_label(give_label(label))   # first: a failure below leaves a pjrfx_ actor to clean up next run
    a.set_folder_path(FOLDER + "/Signs")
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
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    bump("signs")


LIGHT_COUNT = [0]


def light_now(label, x, y, z, intensity, radius, rgb):
    if LIGHT_COUNT[0] >= MAX_LIGHTS:
        log(f"  light budget used up: {label} skipped")
        return
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    a.set_actor_label(give_label(label))
    a.set_folder_path(FOLDER + "/Lights")
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    c.set_editor_property("cast_shadows", False)
    LIGHT_COUNT[0] += 1
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: origin (ox, oy, oz), +lx toward yaw. box()/cyl() take local z0..z1 heights."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + z0, self.oz + z1, r, ry)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.rod(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def cone(self, label, mk, lx, ly, z0, z1, r, pitch=0.0):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, pitch)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def mesh(self, label, mesh_path, mk, lx, ly, zc, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
        x, y = self.world(lx, ly)
        self.b.mesh(label, mesh_path, mk, x, y, self.oz + zc, self.yaw + yaw, pitch, roll, sx, sy, sz)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, size, rgb, self.yaw + yaw)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)

    def seg(self, label, mk, p0, p1, r):
        """A rod between two local points (festoon wire convention)."""
        mx, my = (p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0
        mz = (p0[2] + p1[2]) / 2.0
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        d = math.sqrt(dx * dx + dy * dy + dz * dz)
        if d < 1.0:
            return
        self.rod(label, mk, mx, my, mz, d, r,
                 yaw=math.degrees(math.atan2(dy, dx)), pitch=math.degrees(math.asin(max(-1.0, min(1.0, dz / d)))))


# ------------------------------------------------------------------ venue layout (pure maths, no unreal)
# Every centre and size of one venue, derived from the deck size W x D alone. layout_venue() and
# venue_rects() read the same numbers the builders build from, so the plan check cannot drift from the
# build. Local frame: lx along the deck (+lx toward the stage end), ly across, z from the deck top.
def layout_venue(W, D):
    HW, HD = W / 2.0, D / 2.0
    bar_len = min(800.0, 0.55 * D)
    counter_cx = -HW + 300.0
    SD = min(460.0, 0.30 * W)          # stage depth
    SW = min(780.0, 0.62 * D)          # stage width
    stage_cx = HW - 60.0 - SD / 2.0
    lay = {
        "W": W, "D": D, "HW": HW, "HD": HD,
        "bar_len": bar_len,
        "counter_cx": counter_cx,
        "back_cx": counter_cx - 160.0,
        "stool_cx": counter_cx + 150.0,
        # Four stools on decks 13 m and up; on narrower decks the sofa row crowds the inner pair,
        # so the long bar gets the two outer stools only (logged at build time).
        "stool_lys": [f * bar_len for f in ((-0.34, -0.115, 0.115, 0.34) if W >= 1300.0
                                           else (-0.34, 0.34))],
        "keg_ly0": -bar_len / 2.0 + 85.0,
        "chest_ly": -bar_len / 2.0 + 215.0,
        "keg_cx": counter_cx - 82.0,
        "SD": SD, "SW": SW, "stage_cx": stage_cx,
        "stage_x0": stage_cx - SD / 2.0, "stage_x1": stage_cx + SD / 2.0,
        "backdrop_lx": HW - 55.0,
        "drums": (stage_cx + 40.0, SW * 0.22),
        "bass": (stage_cx + 40.0, -SW * 0.22),
        "mic_lys": (120.0, -120.0),
        "mic_lx": stage_cx - SD / 2.0 + 100.0,
        "spkrs": [(stage_cx - SD / 2.0 - 130.0, SW / 2.0 + 90.0),
                  (stage_cx - SD / 2.0 - 130.0, -SW / 2.0 - 90.0)],
        "gate_cy": -HD + 260.0,
        # Fire lounge only on decks 19 m and up: the bar and its stools leave no room for the bowl
        # on the smaller decks. Three stools (east, west, north: the south side stays open to the room).
        "fire": (-HW + 360.0, HD - 230.0) if W >= 1900.0 else None,
        "palm_ne": (HW - 320.0, HD - 140.0),
        "palm_sw": (-HW + 460.0, -HD + 115.0),
    }
    lay["rowA"] = lay["stage_x0"] - 320.0
    lay["rowB"] = lay["rowA"] - 480.0 if W >= 1900.0 else None
    lay["sign_w"] = min(620.0, SW * 0.8)
    # Gate on the +ly (north) rail near the back corner: the bar and its back bar fill the -lx edge,
    # so a gate there would open into the bartender. Lanterns flank the gate on the deck.
    lay["gate_lx"] = -HW + 400.0
    return lay


def venue_rects(lay):
    """Plan rectangles (name, lx0, lx1, ly0, ly1) of every piece that stands on the deck. Airspace pieces
    (backdrop screen above the deck, sign, festoon strings) are excluded on purpose: they hang over the
    deck by design. The stage platform is a low riser the audience furniture stands clear of."""
    out = []

    def R(name, cx, cy, hx, hy):
        out.append((name, cx - hx, cx + hx, cy - hy, cy + hy))

    R("bar counter", lay["counter_cx"], 0.0, 47.0, lay["bar_len"] / 2.0)
    R("back bar", lay["back_cx"] + 12.0, 0.0, 24.0, lay["bar_len"] / 2.0)
    R("keg", lay["keg_cx"], lay["keg_ly0"], 22.0, 22.0)
    R("keg", lay["keg_cx"], lay["keg_ly0"] + 52.0, 22.0, 22.0)
    R("ice chest", lay["keg_cx"], lay["chest_ly"], 30.0, 48.0)
    for i, ly in enumerate(lay["stool_lys"]):
        R(f"bar stool {i}", lay["stool_cx"], ly, 26.0, 26.0)
    R("stage", lay["stage_cx"], 0.0, lay["SD"] / 2.0, lay["SW"] / 2.0)
    for (lx, ly) in lay["spkrs"]:
        R("speaker", lx, ly, 36.0, 30.0)
    for row in (lay["rowA"], lay["rowB"]):
        if row is None:
            continue
        for s in (-1.0, 1.0):
            R("sofa", row, s * 118.0, 45.0, 108.0)
        R("coffee table", row + 185.0, 0.0, 65.0, 34.0)
        # The fire lounge takes the north side by row B (it only exists with row B), so row B's
        # north chair would sit in the fire stools: row B keeps the south chair only.
        sides = (-1.0,) if (row == lay["rowB"] and lay["fire"] is not None) else (-1.0, 1.0)
        for s in sides:
            R("lounge chair", row - 40.0, s * (lay["HD"] - 260.0), 48.0, 45.0)
    for s in (-1.0, 1.0):
        R("side table", lay["rowA"] + 260.0, s * 150.0, 26.0, 26.0)
    if lay["fire"] is not None:
        R("fire bowl", lay["fire"][0], lay["fire"][1], 72.0, 72.0)
        for (dx, dy) in ((150.0, 0.0), (-150.0, 0.0), (0.0, 150.0)):
            R("fire stool", lay["fire"][0] + dx, lay["fire"][1] + dy, 26.0, 26.0)
    R("palm planter NE", lay["palm_ne"][0], lay["palm_ne"][1], 75.0, 75.0)
    R("palm planter SW", lay["palm_sw"][0], lay["palm_sw"][1], 75.0, 75.0)
    for i, lx in enumerate((lay["gate_lx"] - 160.0, lay["gate_lx"] + 160.0)):
        R(f"gate lantern {i}", lx, lay["HD"] - 90.0, 26.0, 26.0)
    for i, (lx, ly) in enumerate(lay["pole_pts"]):
        R(f"festoon pole {i}", lx, ly, 20.0, 20.0)
    return out


def plan_ok(lay, name):
    """No two furniture rectangles overlap by more than half a centimetre, and every one stays inside the
    rail line. Returns (ok, why)."""
    HW, HD = lay["HW"], lay["HD"]
    rects = venue_rects(lay)
    for (nm, x0, x1, y0, y1) in rects:
        if x0 < -HW + RAIL_IN or x1 > HW - RAIL_IN or y0 < -HD + RAIL_IN or y1 > HD - RAIL_IN:
            return False, f"'{name}': {nm} at ({x0:.0f}..{x1:.0f}, {y0:.0f}..{y1:.0f}) crosses the rail line"
    for i in range(len(rects)):
        for j in range(i + 1, len(rects)):
            (na, ax0, ax1, ay0, ay1), (nb, bx0, bx1, by0, by1) = rects[i], rects[j]
            if min(ax1, bx1) - max(ax0, bx0) > 0.5 and min(ay1, by1) - max(ay0, by0) > 0.5:
                return False, f"'{name}': {na} overlaps {nb}"
    return True, ""


# layout extras that depend on nothing but W/D: lantern and festoon pole spots (kept out of the dict
# above so venue_rects reads them the same way the builders do)
def layout_extras(lay):
    HW, HD = lay["HW"], lay["HD"]
    lay["lantern_lxs"] = [lay["gate_lx"] - 160.0, lay["gate_lx"] + 160.0]
    lay["pole_pts"] = [(-HW + 120.0, -HD + 180.0), (-HW + 120.0, HD - 180.0),
                       (HW - 180.0, -HD + 180.0), (HW - 180.0, HD - 180.0)]
    return lay


# ------------------------------------------------------------------ shared part builders (z from the frame base)
def leaf_puffs(f, lx, ly, zc, r, seed=0, n=7):
    """A clipped shrub: a leaf-material core with leaf-card clusters round it."""
    rng = random.Random(seed)
    f.ell("shrub_core", "leaf", lx, ly, zc, r * 0.8, r * 0.8, r * 0.72)
    if LEAF_OK[0]:
        for _ in range(n):
            a = rng.uniform(0.0, 360.0)
            b = math.acos(rng.uniform(-1.0, 1.0))
            rr = r * rng.uniform(0.8, 1.0)
            px = rr * math.sin(b) * math.cos(math.radians(a))
            py = rr * math.sin(b) * math.sin(math.radians(a))
            pz = rr * math.cos(b) * 0.72
            s = rng.uniform(0.5, 0.7)
            f.mesh("shrub_leaf", LEAF, "leaf", lx + px, ly + py, zc + pz,
                   yaw=rng.uniform(0.0, 360.0), pitch=rng.uniform(-24.0, 24.0), roll=rng.uniform(-24.0, 24.0),
                   sx=s, sy=s, sz=s * 0.9)
        bump("shrub leaf cards", n)
    bump("shrubs")


def palm_planter(f, lx, ly, seed=0, size=170.0):
    """A square stone planter (walled ring round visible soil) with a real palm and shrub puffs."""
    pf = f.sub(lx, ly)
    hw = size / 2.0
    pf.box("planter_base", "stone_mid", 0.0, 0.0, 0.0, 14.0, size, size)
    for sy in (-1.0, 1.0):
        pf.box("planter_wall", "planter", 0.0, sy * (hw - 8.0), 14.0, 62.0, size, 16.0)
        pf.box("planter_wall", "planter", sy * (hw - 8.0), 0.0, 14.0, 62.0, 16.0, size - 32.0)
    pf.box("planter_soil", "soil", 0.0, 0.0, 52.0, 58.0, size - 32.0, size - 32.0)
    if PALM_OK[0]:
        s = 430.0 / PALM_H[0]
        pf.mesh("palm", PALM, None, 0.0, 0.0, 58.0, yaw=float((seed * 37) % 360), sx=s, sy=s, sz=s)
        pf.cyl("palm_uplight", "glow", 0.0, 0.0, 58.0, 63.0, 17.0)
        bump("palms real")
    else:
        leaf_puffs(pf, 0.0, 0.0, 110.0, 55.0, seed=seed)
    off = hw - 33.0
    for sx, sy in ((-off, -off), (off, -off), (-off, off), (off, off)):
        leaf_puffs(pf, sx, sy, 86.0, 30.0, seed=seed + int(sx + sy))
    bump("palm planters")


def lantern_post(f, lx, ly, h=300.0):
    """A slim gate lantern: black post, warm glass head, cap and finial. Emissive only, no light actor."""
    lf = f.sub(lx, ly)
    lf.cyl("lamp_base", "black", 0.0, 0.0, 0.0, 18.0, 15.0)
    lf.cyl("lamp_pole", "black", 0.0, 0.0, 18.0, h - 48.0, 4.5)
    lf.box("lamp_glow", "lantern", 0.0, 0.0, h - 42.0, h + 14.0, 19.0, 19.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            lf.box("lamp_post", "black", sx * 11.0, sy * 11.0, h - 42.0, h + 14.0, 4.0, 4.0)
    lf.box("lamp_cap", "black", 0.0, 0.0, h + 14.0, h + 34.0, 46.0, 46.0)
    lf.ell("lamp_finial", "brass", 0.0, 0.0, h + 41.0, 6.0, 6.0, 7.0)
    bump("gate lanterns")


def back_stool(f, lx, ly, yaw):
    """A bar/fire stool facing local +lx of its turn: slate seat, low back on the -lx side."""
    sf = f.sub(lx, ly, yaw)
    sf.cyl("stool_base", "dark", 0.0, 0.0, 0.0, 6.0, 19.0)
    sf.cyl("stool_post", "steel", 0.0, 0.0, 6.0, 66.0, 3.5)
    sf.cyl("stool_seat", "cushion", 0.0, 0.0, 66.0, 75.0, 21.0)
    sf.box("stool_back", "dark", -20.0, 0.0, 75.0, 104.0, 5.0, 40.0)
    for dy in (-14.0, 14.0):
        sf.box("stool_upright", "black", -18.0, dy, 72.0, 78.0, 4.0, 4.0)
    bump("stools")


def low_sofa(f, lx, ly, yaw=0.0, mk="cushion"):
    """A low two-seat sofa facing local +lx: dark base and back shell, slate cushions."""
    sf = f.sub(lx, ly, yaw)
    for dx in (-32.0, 32.0):
        for dy in (-88.0, 88.0):
            sf.box("sofa_leg", "black", dx, dy, 0.0, 12.0, 6.0, 6.0)
    sf.box("sofa_base", "dark", 0.0, 0.0, 12.0, 34.0, 84.0, 210.0)
    sf.box("sofa_back", "dark", -39.0, 0.0, 34.0, 78.0, 8.0, 210.0)
    for sy in (-100.0, 100.0):
        sf.box("sofa_arm", "dark", 0.0, sy, 34.0, 58.0, 84.0, 10.0)
    for sy in (-52.0, 52.0):
        sf.box("sofa_cushion", mk, 4.0, sy, 34.0, 50.0, 68.0, 92.0)
        sf.box("sofa_back_cushion", mk, -30.0, sy, 50.0, 76.0, 10.0, 88.0)
    sf.box("sofa_throw", "cream", 4.0, -52.0, 50.0, 55.0, 68.0, 40.0)
    bump("low sofas")


def lounge_chair(f, lx, ly, yaw=0.0, mk="cushion"):
    """A lounge chair facing local +lx: dark shell, slate seat and tilted back cushion, steel legs."""
    cf = f.sub(lx, ly, yaw)
    for dx in (-34.0, 34.0):
        for dy in (-32.0, 32.0):
            cf.box("chair_leg", "steel", dx, dy, 0.0, 16.0, 5.0, 5.0)
    cf.box("chair_seat_frame", "dark", 0.0, 0.0, 16.0, 30.0, 84.0, 80.0)
    cf.box("chair_cushion", mk, 2.0, 0.0, 30.0, 44.0, 76.0, 72.0)
    cf.box("chair_back", "dark", -40.0, 0.0, 30.0, 84.0, 8.0, 80.0)
    cf.box("chair_back_pad", mk, -33.0, 0.0, 44.0, 80.0, 8.0, 68.0)
    bump("lounge chairs")


def coffee_table(f, lx, ly):
    tf = f.sub(lx, ly)
    tf.box("coffee_top", "table_top", 0.0, 0.0, 40.0, 46.0, 124.0, 62.0)
    tf.box("coffee_shelf", "dark", 0.0, 0.0, 12.0, 16.0, 108.0, 48.0)
    for sx in (-50.0, 50.0):
        for sy in (-20.0, 20.0):
            tf.box("coffee_leg", "black", sx, sy, 0.0, 40.0, 5.0, 5.0)
    tf.cyl("coffee_glass", "glow", 20.0, -12.0, 46.0, 55.0, 3.0)
    tf.cyl("coffee_glass", "glow", -16.0, 10.0, 46.0, 55.0, 3.0)
    bump("coffee tables")


def side_table(f, lx, ly):
    tf = f.sub(lx, ly)
    tf.cyl("side_top", "table_top", 0.0, 0.0, 48.0, 53.0, 26.0)
    tf.cyl("side_stem", "black", 0.0, 0.0, 5.0, 48.0, 3.0)
    tf.cyl("side_foot", "brass", 0.0, 0.0, 0.0, 5.0, 17.0)
    tf.cyl("side_glass", "glow", 13.0, -11.0, 53.0, 62.0, 3.0)
    bump("side tables")


def fire_bowl(f, lx, ly):
    """A round stone fire bowl with an ember bed and flames, four stools facing the fire, one warm light."""
    ff = f.sub(lx, ly)
    ff.cyl("fire_outer", "stone_mid", 0.0, 0.0, 0.0, 26.0, 70.0)
    ff.cyl("fire_rim", "stone", 0.0, 0.0, 26.0, 33.0, 64.0)
    ff.cyl("fire_inner", "black", 0.0, 0.0, 33.0, 36.0, 52.0)
    ff.ell("fire_ember", "bulb_amber", 0.0, 0.0, 40.0, 38.0, 38.0, 10.0)
    for k in range(5):
        a = math.radians(k * 72.0 + 20.0)
        fx, fy = 24.0 * math.cos(a), 24.0 * math.sin(a)
        hh = 58.0 + (k * 29) % 22
        ff.cone("fire_flame", "flame", fx, fy, 38.0, 38.0 + hh, 9.0)
    ff.ell("fire_glow", "glow", 0.0, 0.0, 44.0, 46.0, 46.0, 16.0)
    ff.light("fire_light", 0.0, 0.0, 130.0, 520.0, 1200.0, (255, 172, 96))
    for (dx, dy, yaw) in ((150.0, 0.0, 180.0), (-150.0, 0.0, 0.0), (0.0, 150.0, 270.0)):
        back_stool(f, lx + dx, ly + dy, yaw)     # the sitter faces the fire; south side stays open
    bump("fire bowls")


def festoon_ly(f, lx, ly0, ly1, z, sag=40.0):
    """A sagging festoon string along ly at fixed lx: wire segments and warm bulbs."""
    span = abs(ly1 - ly0)
    n = max(6, int(span / 60.0))
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        pts.append((lx, ly0 + (ly1 - ly0) * t, z - sag * math.sin(math.pi * t)))
    for a, b in zip(pts[:-1], pts[1:]):
        f.seg("festoon_wire", "wire", a, b, 0.7)
    for i, p in enumerate(pts[1:-1]):
        f.ell("festoon_bulb", "bulb" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 7.0, 3.4, 3.4, 4.6)
        bump("festoon bulbs")


def festoon_lx(f, ly, lx0, lx1, z, sag=40.0):
    """A sagging festoon string along lx at fixed ly: wire segments and warm bulbs."""
    span = abs(lx1 - lx0)
    n = max(6, int(span / 60.0))
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        pts.append((lx0 + (lx1 - lx0) * t, ly, z - sag * math.sin(math.pi * t)))
    for a, b in zip(pts[:-1], pts[1:]):
        f.seg("festoon_wire", "wire", a, b, 0.7)
    for i, p in enumerate(pts[1:-1]):
        f.ell("festoon_bulb", "bulb" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 7.0, 3.4, 3.4, 4.6)
        bump("festoon bulbs")


def festoon_pole(f, lx, ly, h=318.0):
    pf = f.sub(lx, ly)
    pf.cyl("pole_base", "dark", 0.0, 0.0, 0.0, 8.0, 16.0)
    pf.cyl("pole", "black", 0.0, 0.0, 8.0, h - 12.0, 3.6)
    pf.cyl("pole_cap", "brass", 0.0, 0.0, h - 12.0, h, 6.0)
    bump("festoon poles")


# ------------------------------------------------------------------ the long bar
def build_bar(f, lay):
    """The long bar: finned dark-metal counter with stone top and LED strip, stools facing it, back bar
    with three lit bottle shelves, taps and glasses on the top, kegs and an ice chest behind."""
    cx, ln = lay["counter_cx"], lay["bar_len"]
    f.box("counter_plinth", "black", cx, 0.0, 0.0, 9.0, 62.0, ln - 8.0)
    f.box("counter_body", "dark", cx, 0.0, 9.0, 100.0, 70.0, ln)
    sy = -ln / 2.0 + 13.0
    while sy <= ln / 2.0 - 13.0:
        f.box("counter_slat", "bronze", cx + 36.5, sy, 9.0, 96.0, 3.0, 16.0)
        sy += 26.0
    f.box("counter_top", "table_top", cx, 0.0, 100.0, 108.0, 94.0, ln + 20.0)
    f.box("counter_led", "glow", cx + 41.0, 0.0, 96.0, 100.0, 6.0, ln - 20.0)
    f.rod("counter_rail", "brass", cx + 64.0, 0.0, 28.0, ln - 40.0, 3.0, roll=90.0)
    for by in (-ln / 4.0, 0.0, ln / 4.0):
        f.box("counter_bracket", "brass", cx + 49.0, by, 26.0, 31.0, 28.0, 4.0)
    for ly in lay["stool_lys"]:
        back_stool(f, lay["stool_cx"], ly, 180.0)      # facing the bar (-lx)
    for k in range(2):
        ty = -ln * 0.18 + k * ln * 0.36
        f.cyl("bar_tap", "brass", cx - 10.0, ty, 108.0, 132.0, 3.2)
        f.rod("bar_tap_spout", "brass", cx - 2.0, ty, 132.0, 16.0, 2.0, pitch=90.0)
    for k in range(4):
        f.cyl("bar_glass", "glow", cx + 18.0, -ln * 0.28 + k * ln * 0.18, 108.0, 118.0, 3.2)
    f.cyl("bar_bucket", "brass", cx + 24.0, ln * 0.30, 108.0, 132.0, 11.0)
    bx = lay["back_cx"]
    f.box("back_panel", "dark", bx, 0.0, 0.0, 212.0, 24.0, ln)
    f.box("back_top", "black", bx, 0.0, 212.0, 220.0, 30.0, ln + 16.0)
    f.box("back_top_glow", "glow", bx + 8.0, 0.0, 204.0, 209.0, 4.0, ln - 30.0)
    for sz in (70.0, 135.0, 185.0):
        f.box("back_shelf", "steel", bx + 24.0, 0.0, sz - 3.0, sz, 24.0, ln - 30.0)
        f.box("back_shelf_strip", "glow", bx + 34.0, 0.0, sz - 5.5, sz - 3.0, 3.0, ln - 40.0)
        nb = max(4, int((ln - 60.0) / 26.0))
        for i in range(nb):
            by = -(ln - 60.0) / 2.0 + (ln - 60.0) * i / max(1, nb - 1)
            bh = 19.0 + ((i * 37 + int(sz)) % 8)
            mk = "bottle_amber" if (i + int(sz)) % 3 == 0 else ("bottle_green" if (i + int(sz)) % 3 == 1 else "bottle")
            f.cyl("back_bottle", mk, bx + 24.0, by, sz, sz + bh * 0.72, 3.6)
            f.cyl("back_bottle_neck", mk, bx + 24.0, by, sz + bh * 0.72, sz + bh, 1.4)
    for dy in (0.0, 52.0):
        f.cyl("keg", "steel", lay["keg_cx"], lay["keg_ly0"] + dy, 0.0, 80.0, 22.0)
        f.cyl("keg_rim", "dark", lay["keg_cx"], lay["keg_ly0"] + dy, 80.0, 86.0, 17.0)
    f.box("ice_chest", "white", lay["keg_cx"], lay["chest_ly"], 0.0, 48.0, 52.0, 96.0)
    f.box("ice_chest_lid", "steel", lay["keg_cx"], lay["chest_ly"], 48.0, 54.0, 58.0, 102.0)
    f.light("bar_light", lay["stool_cx"] + 120.0, 0.0, 250.0, 560.0, 1300.0, (255, 205, 150))
    bump("jazz bars")


# ------------------------------------------------------------------ the stage and its instruments
def build_stage(f, lay, name):
    """The small stage: skirted platform, slatted backdrop with glow strips, lit name sign, drum kit,
    double bass, mic and music stands, and two speaker cabinets at the stage corners."""
    scx, SD, SW = lay["stage_cx"], lay["SD"], lay["SW"]
    f.box("stage_plinth", "black", scx, 0.0, 0.0, 8.0, SD, SW)
    f.box("stage_floor", "stone_mid", scx, 0.0, 8.0, 14.0, SD - 8.0, SW - 8.0)
    f.box("stage_edge", "brass", scx - SD / 2.0 + 4.0, 0.0, 14.0, 17.0, 8.0, SW - 8.0)
    s = f.sub(scx, 0.0, z=14.0)          # instruments stand on the stage top
    # backdrop: dark posts and a slatted screen behind the stage, glow strips between the slats
    blx = lay["backdrop_lx"] - scx
    for i in range(9):
        ly = -SW / 2.0 - 50.0 + (SW + 100.0) * i / 8.0
        s.box("backdrop_slat", "dark", blx, ly, 0.0, 286.0, 10.0, 22.0)
    s.box("backdrop_rail_top", "dark", blx, 0.0, 286.0, 298.0, 12.0, SW + 110.0)
    s.box("backdrop_rail_low", "dark", blx, 0.0, 20.0, 30.0, 12.0, SW + 110.0)
    for i in range(8):
        ly = -SW / 2.0 - 50.0 + (SW + 100.0) * (i + 0.5) / 8.0
        s.box("backdrop_glow", "glow", blx - 7.0, ly, 60.0, 260.0, 3.0, 8.0)
    for sx in (-1.0, 1.0):
        s.box("backdrop_post", "black", blx, sx * (SW / 2.0 + 55.0), 0.0, 300.0, 16.0, 16.0)
    # lit name sign on the backdrop, facing the audience (-lx)
    sw = lay["sign_w"]
    s.box("stage_sign_panel", "black", blx - 8.0, 0.0, 190.0, 252.0, 6.0, sw)
    s.box("stage_sign_trim", "glow", blx - 12.0, 0.0, 194.0, 199.0, 3.0, sw - 24.0)
    s.text("stage_sign", name, blx - 14.0, 0.0, 224.0, 30.0, (255, 226, 180), yaw=180.0)
    # drum kit at stage left, facing the audience: kick, snare, two toms, hats and two cymbals
    dx, dy = lay["drums"][0] - scx, lay["drums"][1]
    d = s.sub(dx, dy, 180.0)
    d.rod("kick", "bronze", 0.0, 0.0, 28.0, 52.0, 28.0, pitch=90.0)   # shell lying along local x
    d.rod("kick_front", "cream", 27.5, 0.0, 28.0, 3.0, 26.0, pitch=90.0)
    for sy in (-1.0, 1.0):
        d.cyl("kick_leg", "steel", 0.0, sy * 30.0, 0.0, 26.0, 2.0)
    d.cyl("snare", "steel", -52.0, -34.0, 52.0, 66.0, 18.0)
    for a in (20.0, 140.0, 260.0):
        r = math.radians(a)
        d.rod("snare_leg", "steel", -52.0 + 14.0 * math.cos(r), -34.0 + 14.0 * math.sin(r), 26.0, 52.0, 1.6)
    d.cyl("tom_high", "bronze", 6.0, 20.0, 62.0, 76.0, 14.0)
    d.cyl("tom_low", "bronze", 6.0, -4.0, 58.0, 78.0, 16.0)
    d.cyl("hat_stand", "steel", -52.0, 34.0, 0.0, 78.0, 1.8)
    d.cyl("hat", "brass", -52.0, 34.0, 78.0, 80.5, 17.0)
    for cxo, cyo, ch in ((-30.0, 44.0, 108.0), (30.0, -44.0, 118.0)):
        d.cyl("cymbal_stand", "steel", cxo, cyo, 0.0, ch, 1.8)
        d.cyl("cymbal", "brass", cxo, cyo, ch, ch + 2.5, 24.0)
    d.cyl("drum_throne", "cushion", -78.0, 0.0, 44.0, 52.0, 17.0)
    d.cyl("drum_throne_post", "steel", -78.0, 0.0, 0.0, 44.0, 2.5)
    bump("drum kits")
    # double bass at stage right, leaning back slightly, strings toward the audience
    bx, by = lay["bass"][0] - scx, lay["bass"][1]
    b = s.sub(bx, by, 180.0)
    b.ell("bass_lower", "bronze", 0.0, 0.0, 62.0, 34.0, 30.0, 42.0)
    b.ell("bass_upper", "bronze", 0.0, 0.0, 118.0, 26.0, 24.0, 30.0)
    b.box("bass_neck", "black", 0.0, 0.0, 140.0, 210.0, 7.0, 7.0, pitch=-8.0)
    b.box("bass_fingerboard", "black", 5.0, 0.0, 140.0, 205.0, 3.0, 8.0, pitch=-8.0)
    b.box("bass_scroll", "bronze", 0.0, 6.0, 210.0, 222.0, 10.0, 10.0)
    b.box("bass_bridge", "cream", 34.0, 0.0, 60.0, 78.0, 4.0, 20.0)
    b.rod("bass_endpin", "steel", 0.0, 0.0, 11.0, 22.0, 1.2)
    bump("double basses")
    # two mic stands at the front of the stage, booms toward the audience
    for ly in lay["mic_lys"]:
        m = s.sub(lay["mic_lx"] - scx, ly, 180.0)
        m.cyl("mic_base", "dark", 0.0, 0.0, 0.0, 5.0, 16.0)
        m.cyl("mic_pole", "steel", 0.0, 0.0, 5.0, 150.0, 1.8)
        m.rod("mic_boom", "steel", 18.0, 0.0, 152.0, 44.0, 1.6, pitch=-18.0)
        m.box("mic", "black", 38.0, 0.0, 141.0, 149.0, 14.0, 6.0)
        bump("mic stands")
    # two music stands behind the mics
    for ly in (60.0, -60.0):
        m = s.sub(lay["mic_lx"] - scx + 70.0, ly, 180.0)
        m.cyl("stand_base", "dark", 0.0, 0.0, 0.0, 4.0, 18.0)
        m.cyl("stand_pole", "steel", 0.0, 0.0, 4.0, 108.0, 1.6)
        m.box("stand_desk", "black", 6.0, 0.0, 108.0, 132.0, 3.0, 44.0, pitch=-24.0)
        m.box("stand_sheet", "white", 8.0, 0.0, 112.0, 128.0, 4.0, 36.0, pitch=-24.0)
        bump("music stands")
    # speaker cabinets at the stage front corners, on the deck, facing the audience
    for (lx, ly) in lay["spkrs"]:
        p = f.sub(lx, ly, 180.0)
        p.box("speaker_stand", "black", 0.0, 0.0, 0.0, 40.0, 44.0, 44.0)
        p.box("speaker_cab", "black", 0.0, 0.0, 40.0, 150.0, 60.0, 50.0)
        p.box("speaker_grille", "dark", -31.0, 0.0, 48.0, 142.0, 3.0, 44.0)
        p.box("speaker_glow", "glow", -32.0, 0.0, 134.0, 139.0, 2.0, 30.0)
        bump("speakers")
    f.light("stage_light", scx, 0.0, 330.0, 560.0, 1300.0, (255, 205, 150))
    bump("jazz stages")


# ------------------------------------------------------------------ one whole venue
def rail_round(f, HW, HD, gate_lx, gate_w=170.0):
    """A glass balustrade round the deck, inset 30 from the edge, sitting on the paver top (z 12) inside
    the border course, with a gate gap centred gate_lx on the +ly edge and warm caps at its sides."""
    x0, x1, y0, y1 = -HW + 30.0, HW - 30.0, -HD + 30.0, HD - 30.0
    gw0, gw1 = gate_lx - gate_w / 2.0, gate_lx + gate_w / 2.0
    posts = set()

    def seg(ax, ay, bx, by):
        length = math.hypot(bx - ax, by - ay)
        if length < 20.0:
            return
        n = max(1, int(length / 150.0))
        for i in range(n + 1):
            t = i / float(n)
            posts.add((round(ax + (bx - ax) * t, 1), round(ay + (by - ay) * t, 1)))
        mx, my = (ax + bx) / 2.0, (ay + by) / 2.0
        if abs(bx - ax) >= abs(by - ay):
            f.box("rail_shoe", "steel", mx, my, 12.0, 19.0, length - 10.0, 7.0)
            f.box("rail_glass", "glass", mx, my, 19.0, 112.0, length - 10.0, 2.5)
            f.box("rail_top", "steel", mx, my, 112.0, 119.0, length - 6.0, 7.0)
        else:
            f.box("rail_shoe", "steel", mx, my, 12.0, 19.0, 7.0, length - 10.0)
            f.box("rail_glass", "glass", mx, my, 19.0, 112.0, 2.5, length - 10.0)
            f.box("rail_top", "steel", mx, my, 112.0, 119.0, 7.0, length - 6.0)

    seg(x0, y0, x1, y0)
    seg(x1, y0, x1, y1)
    seg(x0, y0, x0, y1)
    seg(x0, y1, gw0, y1)          # north rail split round the gate gap
    seg(gw1, y1, x1, y1)
    for px, py in sorted(posts):
        f.box("rail_post", "steel", px, py, 12.0, 115.0, 5.0, 5.0)
    for gx in (gw0, gw1):
        f.box("rail_gate_cap", "glow", gx, y1, 115.0, 123.0, 9.0, 9.0)
    bump("glass rails")


def build_venue(b, cx, cy, z, yaw, W, D, name, idx):
    """Queue one whole jazz lounge into batch b (the caller merges or drops it). Frame origin at the
    deck centre on the roof, +lx toward the stage end, oz = roof top. Returns True when built."""
    lay = layout_extras(layout_venue(W, D))
    ok, why = plan_ok(lay, name)
    if not ok:
        log(f"  plan check failed for '{name}' ({W:.0f} x {D:.0f}): {why}; venue skipped")
        return False
    f = Frame(b, cx, cy, z, yaw)
    HW, HD = lay["HW"], lay["HD"]
    # deck: dark sub-slab, pale pavers (top z 12), dark border course on top at the edges (top z 15)
    f.box("deck_sub", "deck_dark", 0.0, 0.0, 0.0, 6.0, W, D)
    f.box("deck_pave", "stone", 0.0, 0.0, 6.0, 12.0, W - 4.0, D - 4.0)
    bw = 26.0
    for sy in (-1.0, 1.0):
        f.box("deck_border", "deck_dark", 0.0, sy * (HD - bw / 2.0), 12.0, 15.0, W, bw)
    for sx in (-1.0, 1.0):
        f.box("deck_border", "deck_dark", sx * (HW - bw / 2.0), 0.0, 12.0, 15.0, bw, D - 2.0 * bw)
    g = f.sub(0.0, 0.0, z=12.0)          # furniture stands on the paver tops (border tops sit 3 cm proud)
    build_bar(g, lay)
    if len(lay["stool_lys"]) < 4:
        log(f"  narrow deck ({W:.0f} x {D:.0f}): the long bar gets the two outer stools only")
    build_stage(g, lay, name)
    for row in (lay["rowA"], lay["rowB"]):
        if row is None:
            continue
        for s in (-1.0, 1.0):
            low_sofa(g, row, s * 118.0, yaw=0.0,
                     mk="cushion" if s > 0 else "cream")
        coffee_table(g, row + 185.0, 0.0)
        sides = (-1.0,) if (row == lay["rowB"] and lay["fire"] is not None) else (-1.0, 1.0)
        for s in sides:
            lounge_chair(g, row - 40.0, s * (HD - 260.0), yaw=0.0)
    for s in (-1.0, 1.0):
        side_table(g, lay["rowA"] + 260.0, s * 150.0)
    if lay["fire"] is not None:
        fire_bowl(g, lay["fire"][0], lay["fire"][1])
    else:
        log(f"  no fire lounge on the {W:.0f} x {D:.0f} deck (bar and gate leave no room)")
    palm_planter(g, lay["palm_ne"][0], lay["palm_ne"][1], seed=83500 + idx * 10 + 1, size=150.0)
    palm_planter(g, lay["palm_sw"][0], lay["palm_sw"][1], seed=83500 + idx * 10 + 2, size=150.0)
    for (lx, ly) in lay["pole_pts"]:
        festoon_pole(g, lx, ly)
    x0p, x1p = -HW + 120.0, HW - 180.0
    y0p, y1p = -HD + 180.0, HD - 180.0
    festoon_ly(g, x0p, y0p, y1p, 312.0, sag=45.0)     # the four sides of the pole rectangle
    festoon_ly(g, x1p, y0p, y1p, 312.0, sag=45.0)
    festoon_lx(g, y0p, x0p, x1p, 312.0, sag=45.0)
    festoon_lx(g, y1p, x0p, x1p, 312.0, sag=45.0)
    for lx in lay["lantern_lxs"]:
        lantern_post(g, lx, lay["HD"] - 90.0)
    rail_round(g, HW, HD, lay["gate_lx"])
    bump("jazz lounges")
    return True


# ------------------------------------------------------------------ roof finding (the hang_rooftops.py way)
_IGN = []


def hidden_actors():
    """Actors the roof traces look through: every actor whose meshes are all hidden (jobs hide old
    buildings and keep their collision on). Our own are all destroyed before the scan."""
    out = []
    for a in ea.get_all_level_actors():
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            out.append(a)
    return out


def roof_at(clear, x, y):
    """(top z, label of the actor hit) under (x, y): the same downward complex trace as
    Clearance.ground(), past World Partition HLOD stand-ins and hidden actors; this job's own pieces
    are all destroyed at the start. Roof finding traces from the sky by design (it must find roof
    tops, so the first hit has to be the roof itself, identified by actor label)."""
    ignore = list(_IGN)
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
        if actor is not None and ("HLOD" in actor.get_actor_label() or "HLOD" in actor.get_class().get_name()):
            ignore.append(actor)
            continue
        return t[5].z, (actor.get_actor_label() if actor is not None else "")
    return None, ""


def roof_class(label):
    """'real' for a real building's rooftop slab, 'towx' for a generated tower's own mesh, else None."""
    if label.startswith(REAL_PREFIXES) and ROOF_SURFACE.search(label):
        return "real"
    if label.startswith("towx_") and "beacon" not in label:
        return "towx"
    return None


def block_tag(label):
    """towx_B_N2_p0 -> B_N2 (the block tag inside a generated tower's label)."""
    rest = label[5:]
    return rest.split("_p")[0] if "_p" in rest else rest


def host_match(who, cluster):
    """True when a trace hit on `who` is the cluster host's own roof surface. towx_ matches need the "_"
    boundary (block B_N2 must not match B_N20_*); real buildings match their own rooftop slab label
    exactly, so a trace on a neighbour's same-height roof never counts as the host's."""
    if cluster["kind"] == "real":
        return who == cluster["label"]
    tag = "towx_" + cluster["tag"]
    return who == tag or who.startswith(tag + "_")


def scan(clear):
    """Flat roof points on the downtown grid, clustered by (host actor, height). Returns roof clusters with
    a bounding box (expanded by one lattice step: a flat point's roof extends past the sample)."""
    x0, x1 = -55330.0, -7330.0
    y0, y1 = -37500.0, 25500.0
    clusters = {}
    nx = int((x1 - x0) / STEP)
    ny = int((y1 - y0) / STEP)
    for i in range(nx):
        x = x0 + (i + 0.5) * STEP
        for j in range(ny):
            y = y0 + (j + 0.5) * STEP
            z, who = roof_at(clear, x, y)
            if z is None or z < CP.G + ROOF_MIN:
                continue
            kind = roof_class(who)
            if kind is None:
                continue
            probe = {"kind": kind, "label": who, "tag": block_tag(who) if kind == "towx" else ""}
            good = 0
            for k in range(8):
                a = math.radians(k * 45.0)
                zn, wn = roof_at(clear, x + FLAT_R * math.cos(a), y + FLAT_R * math.sin(a))
                if zn is not None and abs(zn - z) <= FLAT_TOL and host_match(wn, probe):
                    good += 1
            if good < FLAT_NEED:
                continue
            ckey = (who, kind, int(round(z / 100.0)))
            c = clusters.setdefault(ckey, {"label": who, "kind": kind,
                                            "tag": probe["tag"], "zs": [], "pts": []})
            c["zs"].append(z)
            c["pts"].append((x, y))
    out = []
    for c in clusters.values():
        xs = [p[0] for p in c["pts"]]
        ys = [p[1] for p in c["pts"]]
        zs = sorted(c["zs"])
        c["z"] = zs[len(zs) // 2]
        c["bbox"] = (min(xs) - STEP, max(xs) + STEP, min(ys) - STEP, max(ys) + STEP)
        c["npts"] = len(c["pts"])
        out.append(c)
    out.sort(key=lambda c: (-c["z"], c["label"]))
    log(f"roof clusters: {len(out)} flat roof planes (real slabs and tower roofs, >=15 m up)")
    for c in out[:40]:
        bb = c["bbox"]
        log(f"  roof {c['label']} [{c['kind']}] z {c['z']:.0f} ({(c['z'] - CP.G) / 100:.0f} m up), "
            f"{(bb[1] - bb[0]) / 100:.0f} x {(bb[3] - bb[2]) / 100:.0f} m traced, {c['npts']} flat points")
    return out


def clearance_ok(clear, cluster, cx, cy, z, w, d):
    """The 4 m clearance check over the venue box. For a generated tower, only the host tower's own pieces
    may block (its whole-tower bounding box covers its roof, the obs_deck.py precedent) - every other
    actor still blocks, and the protected areas / bay water always block."""
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2
    why = clear.blocked_by(x0, x1, y0, y1, z + 1, z + CHECK_H, margin=MARGIN)
    if why is None:
        return True, ""
    if cluster["kind"] != "towx":
        return False, why
    if why.startswith("protected"):
        return False, why
    accepted = ("towx_" + cluster["tag"], "towx_beacons")
    try:
        hits = clear._hits((x0, x1, y0, y1, z + 1, z + CHECK_H), MARGIN)  # noqa: SLF001 - obs_deck precedent
        labels = {clear.boxes[i][1] for i in hits if clear.boxes[i][0] is not None}
    except Exception as e:  # noqa: BLE001
        return False, f"towx exception unavailable ({e}); first blocker {why}"
    bad = sorted(lb for lb in labels if not any(lb == a or lb.startswith(a + "_") for a in accepted))
    if bad:
        return False, bad[0]
    return True, ""


def support_ok(clear, cluster, cx, cy, z, w, d):
    """Dense trace grid over the venue: every sample must land on the host roof at the one height. For
    towx_ towers a ring 2 m outside the venue is sampled too, so same-mesh clutter (penthouse, parapet,
    crane base) just outside the rail also rejects the spot (the 4 m margin cannot see inside one mesh)."""
    pts = []
    xs = []
    x = cx - w / 2 + 75
    while x <= cx + w / 2 - 74:
        xs.append(x)
        x += 150.0
    ys = []
    y = cy - d / 2 + 75
    while y <= cy + d / 2 - 74:
        ys.append(y)
        y += 150.0
    for gx in xs:
        for gy in ys:
            pts.append((gx, gy))
    per = []
    nxx = max(2, int(w / 150.0))
    nyy = max(2, int(d / 150.0))
    for i in range(nxx + 1):
        per.append((cx - w / 2 + 20 + (w - 40) * i / nxx, cy - d / 2 + 20))
        per.append((cx - w / 2 + 20 + (w - 40) * i / nxx, cy + d / 2 - 20))
    for j in range(nyy + 1):
        per.append((cx - w / 2 + 20, cy - d / 2 + 20 + (d - 40) * j / nyy))
        per.append((cx + w / 2 - 20, cy - d / 2 + 20 + (d - 40) * j / nyy))
    pts += per
    if cluster["kind"] == "towx":
        ap = 200.0
        for i in range(9):
            t = i / 8.0
            pts.append((cx - w / 2 - ap + (w + 2 * ap) * t, cy - d / 2 - ap))
            pts.append((cx - w / 2 - ap + (w + 2 * ap) * t, cy + d / 2 + ap))
            pts.append((cx - w / 2 - ap, cy - d / 2 - ap + (d + 2 * ap) * t))
            pts.append((cx + w / 2 - ap, cy - d / 2 - ap + (d + 2 * ap) * t))
    for (gx, gy) in pts:
        zn, who = roof_at(clear, gx, gy)
        if zn is None or abs(zn - z) > FLAT_TOL or not host_match(who, cluster):
            return False, (gx, gy, zn, who)
    return True, None


def dressed_near(clear, cx, cy, z, w, d):
    """An earlier rooftop-dressing job's piece within 2 m of the footprint (plan) at venue heights."""
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2
    q = (min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), z - 100.0, z + CHECK_H)
    for i in clear._hits(q, 200.0):  # noqa: SLF001 - the hang_rooftops precedent for roof checks
        lb = clear.boxes[i][1]
        if lb.startswith(P):
            continue
        if lb.startswith(DRESSED_PREFIXES):
            return lb
    return None


def try_venue(clear, cluster, w, d, tries=30):
    """Search centre-out inside the traced flat area for one validated spot. Returns (cx, cy) or None."""
    bb = cluster["bbox"]
    cx0, cx1 = bb[0] + w / 2, bb[1] - w / 2
    cy0, cy1 = bb[2] + d / 2, bb[3] - d / 2
    if cx1 < cx0 or cy1 < cy0:
        return None
    mx, my = (bb[0] + bb[1]) / 2, (bb[2] + bb[3]) / 2
    cands = []
    gx = cx0
    while gx <= cx1 + 1:
        gy = cy0
        while gy <= cy1 + 1:
            cands.append((math.hypot(gx - mx, gy - my), gx, gy))
            gy += 250.0
        gx += 250.0
    cands.sort()
    tried = 0
    for _dist, gx, gy in cands:
        if tried >= tries:
            break
        tried += 1
        ok, _why = clearance_ok(clear, cluster, gx, gy, cluster["z"], w, d)
        if not ok:
            continue
        if dressed_near(clear, gx, gy, cluster["z"], w, d):
            continue
        ok, _bad = support_ok(clear, cluster, gx, gy, cluster["z"], w, d)
        if not ok:
            continue
        return gx, gy
    return None


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    load_materials()          # a missing asset stops the run before anything is destroyed (old build stands)
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (nothing else touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    _IGN[:] = hidden_actors()
    log(f"roof traces look through {len(_IGN)} hidden actors (and HLOD stand-ins)")
    b = Batch()
    clusters = scan(clear)

    venues = 0
    for cluster in clusters:
        if venues >= MAX_VENUES:
            break
        name = NAMES[venues % len(NAMES)]
        found = None
        for (W, D) in SIZES:
            for (ww, dd) in ((W, D), (D, W)):
                spot = try_venue(clear, cluster, ww, dd)
                if spot:
                    found = (spot[0], spot[1], ww, dd)
                    break
            if found:
                break
        if not found:
            log(f"no validated spot on roof {cluster['label']} at z {cluster['z']:.0f}: skipped")
            continue
        cx, cy, w_used, d_used = found
        tmp = Batch()
        if not build_venue(tmp, cx, cy, cluster["z"], 0.0, w_used, d_used, name, venues):
            log(f"venue '{name}' on {cluster['label']}: plan check failed at build time; skipped")
            continue
        # claim the venue box before merging, so a later venue cannot overlap it
        clear.claim(cx - w_used / 2, cx + w_used / 2, cy - d_used / 2, cy + d_used / 2,
                    cluster["z"] + 1, cluster["z"] + CHECK_H)
        b.merge(tmp)
        venues += 1
        log(f"venue {venues}: '{name}' ({w_used / 100:.0f} x {d_used / 100:.0f} m) on {cluster['label']} "
            f"roof at ({cx:.0f},{cy:.0f},{cluster['z']:.0f}), {(cluster['z'] - CP.G) / 100:.0f} m over the street")

    b.flush()
    log("placed counts: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())) or "nothing"))
    if SKIPPED:
        log(f"skipped names with no roof: {SKIPPED}")
    log(f"venues built: {venues} (one per roof plane; a run with no qualifying roof builds nothing)")
    log(f"skipped {clear.skipped} spots that were not clear")


try:
    run()
except Exception:
    log("FAILED")
    log(traceback.format_exc())
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")
except Exception:  # noqa: BLE001
    pass
print("PAR_JAZZ_ROOFTOPS DONE")
