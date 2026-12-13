"""par_rooftop_lounge_gardens_west: west rooftop lounges with gardens (job 906 of the office swarm).

SWARM.md job table, row 906, word for word:
"| 906 | `par_rooftop_lounge_gardens_west` | West rooftop lounges with gardens: planted roofs with cabanas, a bar and sunset views over the water | `prlwx_` | `City/Paradise/WestRooftopLounges` |  | open |"

Governing text read in full: RULES.md (incl. the City build-out rules), the top-of-SWARM utopia
notes ("tons of places to hang out like clubs, bars, pubs, lounges rooftop views... just add that
stuff in everywhere"), "City build-out" (Dec 11: additions only, every spot checked with
city_clear.Clearance, stand on clear.ground / the traced roof, invented names, no people, no real
brands, no browns, real proportions), "Outside cleanup" (Dec 12: the look of the good side -
whites, greys, glass, brushed and dark metal) and "Wave 2 (Dec 12 night): jobs 80-111" (own prefix
and folder, Clearance(own_prefix=...) before every piece, skip and log where that finds nothing, the
bug and cleanup self-review passes, no final pass). This job's row lists no "Removes" and no
hide-not-delete actors, so this script hides nothing and destroys only its own `prlwx_` actors.

What it builds (label prefix prlwx_, folder City/Paradise/WestRooftopLounges; existing project
materials and engine shapes only, no new assets, one ISM actor per part+material across the job):
up to 4 planted rooftop lounge gardens, each a 20x14 m deck (16x12 m compact fallback) on a pale
jointed paver deck with a dark border course, glass balustrade round the edge (gate gap in the
north rail beside the bar), a long bar at the back/east edge (dark stone counter with marble top, steel fins and footrail,
stools facing it, a stocked back-bar with lit bottles and a lit invented-name sign band facing the
view), a lounge sofa facing the view with coffee table and fire table and armchairs facing back
across it, one or two cabanas at the west/front edge (black-metal posts, cream canvas roof, side
curtains, daybed with headboard, pillows and folded towel facing the view), long stone planter
troughs with soil and real shrub meshes along both sides, lawn strips with shrub tufts, square tree
planters with small crown trees at the west corners, a narrow reflecting water channel along the
west rail, festoon poles with sagging string lights and warm bulbs over the deck, and two warm
shadowless point lights. No people, no real brands, no browns.

Where (found at run time, nothing guessed in advance): "west" rooftops with a sunset view over
water exist only where the water is to the west - the western towers of the east pad (bay_slab_e,
x 24000..40000), whose west-facing roofs look over the bay toward the downtown shore at sunset
(the par_sunset_piers / par_sunset_amphitheaters west-facing reading). So the search is the two
western blocks of job 42's bayx_east_blocks.json (SW and NW, read at run time; the NE globe block
and SE block are not tried), on flat bxet_ roofs at least 14 m over the lot, found with downward
traces the way city_rooftops.py / hang_neon.py do (past HLOD stand-ins and hidden actors, 6 of 8
neighbours level). Every candidate footprint (20x14 m, then 16x12 m, centre-out offsets) must pass
all of, in order: a dense trace grid over the whole deck landing on a bxet_ roof at the one height
(parapets, tower walls, the catwalk deck and slab edges reject the spot); city_clear.Clearance
(allow_water=True, the hang_neon precedent - the whole pad sits inside city_clear's coarse
bay-water rectangle, and the dense-trace and view tests below are the real water guards) over the
footprint with a 4 m margin to 5.5 m over the deck; no already-dressed roof piece (hnex_, pdjx_,
ncwx_, nl334x_) within 4 m of the footprint at deck height; and an open fall-away view west - at
least 2 of 3 ground samples past the west rail at least 8 m below deck level (street, pad edge or
bay water), so a neighbouring tower or podium immediately west refuses the spot. At most two
lounges per block, centres at least 60 m apart (bxet_ is one ISM actor per part across all blocks,
so its label cannot tell two roofs apart; spacing and the per-block cap do that job). Each lounge
is queued into its own Batch, its validated box claimed, and the Batch merged only on success, so
a failed site is never half-built. Anything not validated is skipped and logged; if no roof
passes, the run ends cleanly having built nothing.

Rules this script keeps:
- Additions only. Materials and meshes are all loaded and checked before anything is destroyed, so
  a missing asset stops the run with a previous build intact. The only actors ever destroyed are
  prlwx_* from a previous run of this script. Nothing existing is moved, hidden, re-materialled
  or deleted; nothing is hidden.
- Every footprint is checked with city_clear.Clearance.is_clear before anything is placed for that
  site and claimed afterwards. Repeated parts are instanced (one ISM actor per part and material).
- Units are centimetres, z is up. Deck heights come from traced roof heights only, never a guessed
  height. Local frame: +lx is the view direction (west, toward the sunset over the bay), +ly along
  the deck. No two visible surfaces share a height over the same ground. Point lights cast no
  shadows and are capped (two per lounge).

Run in the live editor (PC session only, after jobs 42 bayx_east_streets, 43 bayx_east_towers and
69 neon_globe):
    py "Scripts/par_rooftop_lounge_gardens_west.py"
Log: par_rooftop_lounge_gardens_west.txt next to this script. Safe to re-run.
Model: Muse Ember 1.1 Free
"""
import json
import math
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import rw_keepout as RWK  # noqa: E402  (import-safe: defines rw_keepout(), audits only as __main__)

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary

P = "prlwx_"
FOLDER = "City/Paradise/WestRooftopLounges"
BLOCKS_JSON = os.path.join(HERE, "bayx_east_blocks.json")

# ------------------------------------------------------------------ search constants
TRACE_TOP = 30000.0         # roof scans trace from here (east-pad towers top out well below it)
STEP = 800.0                # scan lattice (8 m) over the two west blocks
INSET = 1600.0              # keep scan samples 16 m inside the block lines
FLAT_TOL = 60.0             # neighbours count as the same roof within this (cm)
FLAT_R = 320.0              # neighbour sampling radius for the flat test
FLAT_NEED = 6               # of the 8 neighbours
DENSE_TOL = 25.0            # dense validation grid height tolerance (cm)
MARGIN = 400.0              # keep 4 m clear of roof plant, parapets, cores, hatches, catwalk
CHECK_H = 550.0             # clearance height over the roof (tree crowns top out ~430 over deck)
ROOF_MIN_UP = 1400.0        # roof at least 14 m over the lot (the bxet_ podium terraces)
MAX_SITES = 4
MAX_PER_BLOCK = 2
MAX_LIGHTS = 8              # two per lounge
MIN_SEP = 6000.0            # lounge centres at least 60 m apart (a block is 62 x 60 m, so two can fit)

SIZES = [(2000.0, 1400.0), (1600.0, 1200.0)]   # deck (w along lx/west, d along ly), full then compact
OFFSETS = [(0.0, 0.0), (400.0, 0.0), (-400.0, 0.0), (0.0, 400.0), (0.0, -400.0),
           (800.0, 0.0), (-800.0, 0.0), (0.0, 800.0), (0.0, -800.0),
           (1200.0, 0.0), (-1200.0, 0.0), (0.0, 1200.0), (0.0, -1200.0),
           (800.0, 800.0), (-800.0, -800.0), (800.0, -800.0), (-800.0, 800.0)]

NAMES = ["WESTLIGHT GARDEN", "SOLSTICE ROOF", "THE LOW SUN LOUNGE", "GOLDEN HOUR GARDEN"]

# Roofs in the Neon District already dressed by earlier jobs: a footprint with any of their pieces
# within 4 m at deck height is refused whole (the hang_neon / rooftop-DJ lounges, the catwalk, the
# night lights). The dense trace grid is the second guard (their thin decks fail the bxet_ test).
DRESSED_PREFIXES = ("hnex_", "pdjx_", "ncwx_", "nl334x_")
HOST_PREFIX = "bxet_"

# ------------------------------------------------------------------ materials (all checked under unreal/Content/)
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
SH = "/Game/City/Shops/"
RW = "/Game/City/RiverWalk/Life/"
RB = "/Game/City/RealBuildings/"
MATS = {
    "pave": PLZ + "M_PLZ_Stone",
    "pave_dark": PLZ + "M_PLZ_StoneDark",
    "concrete": PLZ + "M_PLZ_Concrete",
    "white": PLZ + "M_PLZ_White",
    "granite": RB + "M_RB_PathGranite",
    "lawn": RB + "M_RBT_Lawn",
    "blackmetal": SF + "M_SF_BlackMetal",
    "steel": LX + "M_Lifex_BrushedSteel",
    "brass": SF + "M_SF_BrassGold",
    "glass": SF + "M_SF_Glass",
    "warmglass": SH + "M_SHOP_WarmGlass",
    "amber": SF + "M_SF_Amber",
    "bottle": SF + "M_SF_Bottle",
    "bulb": LX + "M_Lifex_BulbWarm",
    "glow": SG + "M_SGN_GlowWarm",
    "cream": LX + "M_Lifex_UmbCream",
    "navy": LX + "M_Lifex_UmbNavy",
    "canvas": RW + "M_Rwx_CanvasWhite",
    "cushion": RW + "M_Rwx_CushionCharcoal",
    "cushion_white": RW + "M_Rwx_CushionWhite",
    "marble": RW + "M_Rwx_MarbleWhite",
    "planter": LX + "M_Lifex_PlanterStone",
    "soil": LX + "M_Lifex_Soil",
    "leaf": LX + "M_Lifex_Leaf",
    "leafb": LX + "M_Lifex_LeafA",
    "bark": LX + "M_Lifex_Bark",
    "water": PLZ + "M_PLZ_Water",
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

M = {}
LOG = []
COUNT = {}
LIGHTS = [0]
NO_SHADOW = ("glass", "warmglass", "amber", "bottle", "bulb", "glow", "water")


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials and meshes only. A missing path stops the run before any destroy."""
    for key, path in MATS.items():
        if not eal.does_asset_exist(path):
            raise RuntimeError(f"material {key}: asset missing on this branch: {path}")
        mat = unreal.load_asset(path)
        if mat is None:
            raise RuntimeError(f"material {key}: asset did not load: {path}")
        M[key] = mat
    for need in (CUBE, CYL, SPHERE):
        if unreal.load_asset(need) is None:
            raise RuntimeError(f"required engine mesh missing: {need}")
    if not eal.does_asset_exist(SHRUB) or unreal.load_asset(SHRUB) is None:
        raise RuntimeError(f"required shrub mesh missing: {SHRUB}")
    if not eal.does_asset_exist(TEXT_MAT) or unreal.load_asset(TEXT_MAT) is None:
        raise RuntimeError(f"required text material missing: {TEXT_MAT}")
    log(f"materials: {len(M)} existing materials loaded, none created; shrub mesh and text material present")


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(float(sx), float(sy), float(sz)))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        raise RuntimeError(f"mesh did not load: {mesh} (for {label})")
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a prlwx_ actor to clean up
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM
    for _m in comp.get_materials():
        if _m is not None:
            base = _m.get_base_material()
            if base is not None and base.get_path_name() not in _flagged:
                _flagged.add(base.get_path_name())
                try:
                    unreal.MaterialEditingLibrary.set_base_material_usage(
                        base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                except Exception as e:  # noqa: BLE001
                    log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


class Batch:
    """Queues instances by (part label, mesh, material key, shadow). flush() makes one ISM actor each."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        shadow = not any(w in (mk or "") for w in NO_SHADOW)
        self.q.setdefault((label, mesh, mk, shadow), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw=yaw, pitch=pitch, roll=roll,
                                         sx=sx / 100.0, sy=sy / 100.0, sz=sz / 100.0))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        """A cylinder centred on x, y, z, its axis along local z before the turn."""
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw=yaw, pitch=pitch, roll=roll,
                                        sx=r / 50.0, sy=ry / 50.0, sz=length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw=yaw, sx=rx / 50.0, sy=ry / 50.0, sz=rz / 50.0))

    def shrub(self, label, x, y, z, s=1.0, yaw=0.0):
        if s <= 0.0:
            return
        self._put(label, SHRUB, None, xform(x, y, z, yaw=yaw, sx=s))

    def seg(self, label, mk, p0, p1, r):
        """A thin cylinder stretched between two world points (a festoon wire)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1.0 or r <= 0.01:
            return
        pitch = math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self._put(label, CYL, mk, xform((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0,
                                        (p0[2] + p1[2]) / 2.0, yaw=yaw, pitch=pitch,
                                        sx=r / 50.0, sy=r / 50.0, sz=ln / 100.0))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts.extend(other.texts)
        self.lights.extend(other.lights)

    def flush(self):
        n = 0
        for (label, mesh, mk, shadow), ts in sorted(self.q.items(),
                                                    key=lambda kv: (kv[0][0], kv[0][1], kv[0][2] or "", kv[0][3])):
            short = mesh.rsplit("/", 1)[-1].replace("SM_", "").replace("BasicShapes", "shape")
            ism_actor(f"{label}_{(mk or 'own')}_{short}", mesh, M[mk] if mk is not None else None,
                      ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} sign(s); {len(self.lights)} light(s) queued")
        self.q, self.texts, self.lights = {}, [], []
        return n


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (west here)."""
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_label(P + label)   # first: a failure below still leaves a prlwx_ actor to clean up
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
        c.set_editor_property("vertical_alignment", unreal.HorizTextAligment.EVRTA_TEXT_CENTER)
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
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if LIGHTS[0] >= MAX_LIGHTS:
        log(f"  light budget used up: {label} skipped")
        return
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    a.set_actor_label(P + label)   # first: a failure below still leaves a prlwx_ actor to clean up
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
    LIGHTS[0] += 1
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward (toward the view, west at yaw 180), ly left, z absolute world."""

    def __init__(self, b, ox, oy, yaw=180.0):
        self.b, self.ox, self.oy, self.yaw = b, ox, oy, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred at (lx, ly, zc); pitch 90 lays it along local x, roll 90 along local y."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, zc, length, r, self.yaw + yaw, pitch, roll)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, zc, rx, ry, rz, self.yaw + yaw)

    def shrub(self, label, lx, ly, zc, s=1.0):
        x, y = self.world(lx, ly)
        self.b.shrub(label, x, y, zc, s, self.yaw)

    def text(self, label, text, lx, ly, zc, size, rgb):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, zc, self.yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, zc, intensity, radius, rgb)


# ------------------------------------------------------------------ roof finding
_IGNORE = []


def hidden_actors():
    """Actors the roof traces look through: every actor whose meshes are all hidden.

    Job 42 hid the old east-pad towers (bay_b1000-1022) in place; without this their tops would
    read as roofs over the new podium terraces (city_rooftops.py's rule)."""
    out = []
    for a in ea.get_all_level_actors():
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            out.append(a)
    return out


def roof_at(clear, x, y):
    """(top z, label of the actor hit) under (x, y): a downward complex trace past HLOD stand-ins."""
    ignore = list(_IGNORE)
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(clear.world, unreal.Vector(x, y, TRACE_TOP),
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
        if actor is not None and ("HLOD" in actor.get_actor_label()
                                  or "HLOD" in actor.get_class().get_name()):
            ignore.append(actor)
            continue
        return t[5].z, (actor.get_actor_label() if actor is not None else "")
    return None, ""


def load_blocks():
    """Job 42's block rectangles and lot height (read at run time; nominal fallback if unreadable)."""
    fallback = {
        "blocks": [
            {"name": "SW", "x0": 24600.0, "x1": 30800.0, "y0": -8000.0, "y1": -2000.0},
            {"name": "NW", "x0": 24600.0, "x1": 30800.0, "y0": 2000.0, "y1": 10000.0},
        ],
        "levels": {"lot_top": -3720.0},
    }
    try:
        with open(BLOCKS_JSON, "r") as fh:
            data = json.load(fh)
        blocks = [b for b in data["blocks"] if b["name"] in ("SW", "NW")]
        lot_z = float(data["levels"]["lot_top"])
        if not blocks:
            raise ValueError("no SW/NW blocks in json")
        log(f"blocks: read {BLOCKS_JSON} ({len(blocks)} west blocks, lot top {lot_z:.0f})")
        return blocks, lot_z
    except Exception as e:  # noqa: BLE001
        log(f"blocks: {BLOCKS_JSON} unreadable ({e}); using nominal SW/NW rectangles from job 42")
        return fallback["blocks"], fallback["levels"]["lot_top"]


def flat_candidates(block, lot_z):
    """Flat bxet_ sample points on one block: [(z, x, y, host label)]."""
    out = []
    nx = int((block["x1"] - block["x0"] - 2 * INSET) // STEP) + 1
    ny = int((block["y1"] - block["y0"] - 2 * INSET) // STEP) + 1
    for i in range(nx):
        for j in range(ny):
            x = block["x0"] + INSET + i * STEP
            y = block["y0"] + INSET + j * STEP
            if RWK.rw_keepout(x, y):
                continue
            z, who = roof_at(_CLEAR[0], x, y)
            if z is None or z < lot_z + ROOF_MIN_UP or not who.startswith(HOST_PREFIX):
                continue
            good = 0
            for k in range(8):
                a = math.radians(k * 45.0)
                zn, w2 = roof_at(_CLEAR[0], x + FLAT_R * math.cos(a), y + FLAT_R * math.sin(a))
                if zn is not None and abs(zn - z) <= FLAT_TOL and w2.startswith(HOST_PREFIX):
                    good += 1
            if good >= FLAT_NEED:
                out.append((z, x, y, who))
    return out


_CLEAR = [None]   # the run's Clearance, set in run() before flat_candidates is called


def dressed_boxes(clear):
    """Instance-level obstacle boxes of already-dressed Neon roofs, for the 4 m dressed check."""
    out = []
    for box, who in clear.boxes:
        if box is not None and who.startswith(DRESSED_PREFIXES):
            out.append((box, who))
    return out


def validate(clear, dressed, block, cx, cy, rz, w, d, what):
    """Full footprint test for one try. Returns a reason string, or None when the spot is good."""
    x0, x1, y0, y1 = cx - w / 2.0, cx + w / 2.0, cy - d / 2.0, cy + d / 2.0
    if x0 < block["x0"] or x1 > block["x1"] or y0 < block["y0"] or y1 > block["y1"]:
        return "outside its block"
    # dense trace grid: every sample on a bxet_ roof at the one height, inset 120 cm from the edge
    nx = max(3, int(round(w / 300.0)))
    ny = max(3, int(round(d / 300.0)))
    for i in range(nx):
        for j in range(ny):
            sx = x0 + 120.0 + (w - 240.0) * i / (nx - 1)
            sy = y0 + 120.0 + (d - 240.0) * j / (ny - 1)
            zn, w2 = roof_at(clear, sx, sy)
            if zn is None or abs(zn - rz) > DENSE_TOL or not w2.startswith(HOST_PREFIX):
                return f"dense trace at ({sx:.0f},{sy:.0f}) hits {w2 or 'nothing'} at {zn}"
    if not clear.is_clear(x0, x1, y0, y1, rz + 1.0, rz + CHECK_H, margin=MARGIN, what=what):
        return "blocked (see city_clear log line above)"
    # no dressed-roof piece within 4 m of the footprint at deck height
    for box, who in dressed:
        if (box[0] < x1 + MARGIN and box[1] > x0 - MARGIN and box[2] < y1 + MARGIN
                and box[3] > y0 - MARGIN and box[4] < rz + CHECK_H and box[5] > rz):
            return f"already dressed by {who}"
    # open fall-away to the west (sunset over the bay): at least 2 of 3 lines drop 8 m+
    views = 0
    for (sx, sy) in ((x0 - 2500.0, cy - d / 4.0), (x0 - 2500.0, cy + d / 4.0), (x0 - 5000.0, cy)):
        gz = clear.ground(sx, sy)   # from above: the highest surface west is what blocks the view
        if gz is None or gz <= rz - 800.0:
            views += 1
    if views < 2:
        return f"no open west view ({views}/3 lines fall away)"
    return None


def find_sites(clear, blocks, lot_z):
    """Validated lounge plans: [(cx, cy, rz, w, d, host, block name)], tallest roofs first."""
    dressed = dressed_boxes(clear)
    log(f"dressed-roof obstacle boxes (hnex_/pdjx_/ncwx_/nl334x_): {len(dressed)}")
    cands = []
    for b in blocks:
        found = flat_candidates(b, lot_z)
        log(f"block {b['name']}: {len(found)} flat bxet_ points at least {ROOF_MIN_UP / 100:.0f} m over the lot")
        for (z, x, y, who) in found:
            cands.append((z, x, y, who, b))
    cands.sort(key=lambda c: (-c[0], c[1], c[2]))   # tallest roofs first, then westernmost
    picks = []
    per_block = {}
    for (rz, x, y, who, b) in cands:
        if len(picks) >= MAX_SITES:
            break
        # no one-per-host rule: bxet_ is one ISM actor per part across all blocks, so its label
        # cannot tell two roofs apart; the 90 m spacing and per-block cap below do that job
        if per_block.get(b["name"], 0) >= MAX_PER_BLOCK:
            continue
        if any(math.hypot(x - p[0], y - p[1]) < MIN_SEP for p in picks):
            continue
        reasons = {}
        plan = None
        for (w, d) in SIZES:
            for (ox, oy) in OFFSETS:
                cx, cy = x + ox, y + oy
                if any(math.hypot(cx - p[0], cy - p[1]) < MIN_SEP for p in picks):
                    continue
                why = validate(clear, dressed, b, cx, cy, rz, w, d,
                               what=f"lounge garden at ({cx:.0f},{cy:.0f},{rz:.0f})")
                if why is None:
                    plan = (cx, cy, rz, w, d, who, b["name"])
                    break
                key = why.split(" at ")[0].split(" (")[0]
                reasons[key] = reasons.get(key, 0) + 1
            if plan is not None:
                break
        if plan is None:
            log(f"skip candidate on {who} at ({x:.0f},{y:.0f},{rz:.0f}): no valid footprint "
                f"({', '.join(f'{k} x{v}' for k, v in sorted(reasons.items())) or 'none tried'})")
            continue
        picks.append(plan)
        per_block[b["name"]] = per_block.get(b["name"], 0) + 1
        log(f"roof picked: {who} at ({plan[0]:.0f},{plan[1]:.0f},{rz:.0f}) deck {w:.0f} x {d:.0f} "
            f"on block {b['name']}")
    return picks


# ------------------------------------------------------------------ piece builders (local frame, +lx = west)
def build_deck(f, tag, w, d, rz):
    """Pale jointed pavers (tops rz+12) on a grout bed over a dark sub-slab, granite border 1 cm proud."""
    hw, hd = w / 2.0, d / 2.0
    f.box(f"{tag}_sub", "pave_dark", 0.0, 0.0, rz + 0.0, rz + 6.0, w, d)
    inw, ind = w - 44.0, d - 44.0
    f.box(f"{tag}_grout", "concrete", 0.0, 0.0, rz + 6.0, rz + 10.0, inw, ind)
    nx = max(1, int(round(inw / 110.0)))
    ny = max(1, int(round(ind / 110.0)))
    pw, pd = inw / nx, ind / ny
    for i in range(nx):
        for j in range(ny):
            f.box(f"{tag}_pave", "pave", -inw / 2.0 + pw * (i + 0.5), -ind / 2.0 + pd * (j + 0.5),
                  rz + 10.0, rz + 12.0, pw - 2.0, pd - 2.0)
    bw = 22.0   # dark granite border course, top 1 cm proud of the pavers, butted not overlapping
    f.box(f"{tag}_bord", "granite", 0.0, -hd + bw / 2.0, rz + 6.0, rz + 13.0, w, bw)
    f.box(f"{tag}_bord", "granite", 0.0, hd - bw / 2.0, rz + 6.0, rz + 13.0, w, bw)
    f.box(f"{tag}_bord", "granite", -hw + bw / 2.0, 0.0, rz + 6.0, rz + 13.0, bw, d - 2 * bw)
    f.box(f"{tag}_bord", "granite", hw - bw / 2.0, 0.0, rz + 6.0, rz + 13.0, bw, d - 2 * bw)
    bump("decks")


def build_rail(f, tag, w, d, deck):
    """Glass balustrade inset 14 cm from the deck edge.

    The gate gap is in the north rail near the east end: the east rail itself is backed by the
    back-bar unit, so guests enter beside it and walk in along the north side (clear of the
    square planter and the trough's west end at both deck sizes)."""
    inset = 14.0
    hw, hd = w / 2.0 - inset, d / 2.0 - inset
    gw = 85.0
    gate_cx = -hw + 320.0
    runs = [((-hw, -hd), (-hw, hd)),                                   # east (behind the back bar)
            ((-hw, hd), (gate_cx - gw, hd)), ((gate_cx + gw, hd), (hw, hd)),   # north, gate gap
            ((hw, hd), (hw, -hd)), ((-hw, -hd), (hw, -hd))]            # west, then south
    posts = set()
    for p0, p1 in runs:
        ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        if ln < 10.0:
            continue
        n = max(1, int(round(ln / 145.0)))
        pts = [(p0[0] + (p1[0] - p0[0]) * i / n, p0[1] + (p1[1] - p0[1]) * i / n) for i in range(n + 1)]
        for (px, py) in pts:
            key = (round(px), round(py))
            if key not in posts:
                posts.add(key)
                f.box(f"{tag}_rpost", "blackmetal", px, py, deck, deck + 112.0, 6.0, 6.0)
        for a, b in zip(pts[:-1], pts[1:]):
            mx, my = (a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0
            along_x = abs(b[0] - a[0]) > abs(b[1] - a[1])
            sx = abs(b[0] - a[0]) if along_x else 2.0
            sy = 2.0 if along_x else abs(b[1] - a[1])
            f.box(f"{tag}_rshoe", "blackmetal", mx, my, deck, deck + 13.0,
                  sx + 8.0 if along_x else 9.0, sy + 8.0 if not along_x else 9.0)
            f.box(f"{tag}_rglass", "glass", mx, my, deck + 13.0, deck + 104.0, sx, sy)
            f.box(f"{tag}_rtop", "steel", mx, my, deck + 104.0, deck + 111.0,
                  sx + 8.0 if along_x else 9.0, sy + 8.0 if not along_x else 9.0)
    for gx in (gate_cx - gw, gate_cx + gw):   # warm cap lights on the gate posts
        f.box(f"{tag}_rcap", "glow", gx, hd, deck + 112.0, deck + 120.0, 10.0, 10.0)
    bump("rails")


def bottle(f, tag, lx, ly, z0, mk):
    f.cyl(f"{tag}_bot", mk, lx, ly, z0, z0 + 24.0, 4.2)
    f.cyl(f"{tag}_neck", mk, lx, ly, z0 + 24.0, z0 + 31.0, 1.5)


def build_bar(f, tag, name, w, deck, compact):
    """Back bar on the east edge, counter with stools in front of it, sign band facing the view."""
    bar_len = 640.0 if compact else 840.0
    back_cx = -w / 2.0 + 80.0
    # back-bar unit: end panels, back panel, three shelves with lit bottles, top board, sign band
    for ey in (-(bar_len / 2.0 - 6.0), bar_len / 2.0 - 6.0):
        f.box(f"{tag}_bbend", "pave_dark", back_cx, ey, deck, deck + 218.0, 70.0, 12.0)
    f.box(f"{tag}_bbback", "pave_dark", back_cx - 30.0, 0.0, deck, deck + 218.0, 10.0, bar_len)
    f.box(f"{tag}_bbtop", "pave_dark", back_cx, 0.0, deck + 210.0, deck + 218.0, 70.0, bar_len + 10.0)
    bottle_mks = ("bottle", "amber", "warmglass")
    for si, lvl in enumerate((80.0, 134.0, 188.0)):
        f.box(f"{tag}_shelf", "steel", back_cx - 1.0, 0.0, deck + lvl - 5.0, deck + lvl, 48.0, bar_len - 24.0)
        f.box(f"{tag}_shelfglow", "glow", back_cx + 20.0, 0.0, deck + lvl - 10.0, deck + lvl - 6.0, 4.0, bar_len - 60.0)
        n = 7 if compact else 9
        for i in range(n):
            by = -(bar_len / 2.0 - 70.0) + (bar_len - 140.0) * i / max(1, n - 1)
            bottle(f, tag, back_cx + 2.0, by, deck + lvl, bottle_mks[(i + si) % 3])
    f.box(f"{tag}_signband", "pave_dark", back_cx + 20.0, 0.0, deck + 226.0, deck + 262.0, 8.0, bar_len + 40.0)
    f.box(f"{tag}_signtrim", "brass", back_cx + 20.0, 0.0, deck + 218.0, deck + 226.0, 9.0, bar_len + 40.0)
    f.text(f"{tag}_sign", name, back_cx + 26.5, 0.0, deck + 244.0,
           min(52.0, 560.0 / max(1, len(name))), (255, 214, 160))
    # counter: kick plinth, dark finned body, marble top, brass footrail on brackets
    ctr_cx = back_cx + 200.0
    f.box(f"{tag}_kick", "pave_dark", ctr_cx, 0.0, deck, deck + 10.0, 50.0, bar_len + 10.0)
    f.box(f"{tag}_ctrbody", "pave_dark", ctr_cx, 0.0, deck + 8.0, deck + 102.0, 62.0, bar_len + 30.0)
    f.box(f"{tag}_ctrtop", "marble", ctr_cx, 0.0, deck + 102.0, deck + 110.0, 86.0, bar_len + 56.0)
    fin_y = -bar_len / 2.0 + 20.0
    while fin_y <= bar_len / 2.0 - 20.0:
        f.box(f"{tag}_fin", "steel", ctr_cx + 33.5, fin_y, deck + 14.0, deck + 94.0, 5.0, 6.0)
        fin_y += 18.0
    f.rod(f"{tag}_footrail", "brass", ctr_cx + 48.0, 0.0, deck + 26.0, bar_len + 20.0, 2.0, roll=90.0)
    for by in (-bar_len / 2.0, 0.0, bar_len / 2.0):
        f.box(f"{tag}_bracket", "steel", ctr_cx + 40.0, by, deck + 23.0, deck + 29.0, 16.0, 4.0)
    # glasses and a bottle on the counter top
    for i, gy in enumerate((-bar_len / 4.0, -bar_len / 12.0, bar_len / 6.0)):
        f.cyl(f"{tag}_glass", "warmglass", ctr_cx + 15.0, gy, deck + 110.0, deck + 119.0, 3.2)
    bottle(f, tag, ctr_cx - 18.0, bar_len / 3.0, deck + 110.0, "bottle")
    f.cyl(f"{tag}_tray", "steel", ctr_cx + 18.0, bar_len / 3.0 + 34.0, deck + 110.0, deck + 112.0, 15.0)
    # stools facing the counter (backs to the view, -lx is the counter side)
    stool_lx = ctr_cx + 120.0
    stool_ys = (-140.0, 0.0, 140.0) if compact else (-300.0, -150.0, 0.0, 150.0, 300.0)
    for sy_ in stool_ys:
        f.cyl(f"{tag}_stoolbase", "blackmetal", stool_lx, sy_, deck, deck + 8.0, 15.0)
        f.cyl(f"{tag}_stoolped", "steel", stool_lx, sy_, deck + 8.0, deck + 56.0, 3.0)
        f.cyl(f"{tag}_stoolshell", "blackmetal", stool_lx, sy_, deck + 56.0, deck + 60.0, 21.0)
        f.cyl(f"{tag}_stoolseat", "cream", stool_lx, sy_, deck + 60.0, deck + 67.0, 20.0)
        for py in (-11.0, 11.0):   # back posts rising from the seat shell into the back panel
            f.box(f"{tag}_stoolpost", "steel", stool_lx + 15.0, sy_ + py, deck + 60.0, deck + 96.0, 3.5, 3.5)
        f.box(f"{tag}_stoolback", "blackmetal", stool_lx + 19.0, sy_, deck + 67.0, deck + 96.0, 4.0, 34.0)
        f.box(f"{tag}_stoolpad", "cushion", stool_lx + 16.5, sy_, deck + 70.0, deck + 93.0, 2.5, 30.0)
    bump("bars")
    return ctr_cx


def build_sofa(f, tag, lx, deck):
    """A three-seat sofa facing the view (+lx): plinth, base and back cushions, arms, pillows."""
    f.box(f"{tag}_sofa_plinth", "blackmetal", lx, 0.0, deck, deck + 16.0, 95.0, 238.0)
    f.box(f"{tag}_sofa_base", "cushion", lx + 3.0, 0.0, deck + 16.0, deck + 38.0, 88.0, 228.0)
    f.box(f"{tag}_sofa_back", "blackmetal", lx - 40.0, 0.0, deck + 16.0, deck + 92.0, 14.0, 238.0)
    for cy in (-74.0, 0.0, 74.0):
        f.box(f"{tag}_sofa_backcush", "cushion_white", lx - 33.0, cy, deck + 40.0, deck + 84.0, 12.0, 70.0)
        f.box(f"{tag}_sofa_seat", "cushion_white", lx + 8.0, cy, deck + 38.0, deck + 50.0, 72.0, 70.0)
    for ay in (-112.0, 112.0):
        f.box(f"{tag}_sofa_arm", "cushion", lx, ay, deck + 16.0, deck + 64.0, 92.0, 14.0)
    for py in (-62.0, 62.0):
        f.box(f"{tag}_sofa_pillow", "navy", lx - 22.0, py, deck + 50.0, deck + 78.0, 16.0, 42.0)
    bump("sofas")


def build_armchair(f, tag, lx, ly, deck):
    """An armchair facing back across the fire table (-lx), toward the sofa."""
    for dx in (-22.0, 22.0):
        for dy in (-22.0, 22.0):
            f.box(f"{tag}_chairleg", "steel", lx + dx, ly + dy, deck, deck + 18.0, 5.0, 5.0)
    f.box(f"{tag}_chair_base", "cushion", lx, ly, deck + 18.0, deck + 40.0, 58.0, 60.0)
    f.box(f"{tag}_chair_seat", "cushion_white", lx - 2.0, ly, deck + 40.0, deck + 50.0, 50.0, 52.0)
    f.box(f"{tag}_chair_back", "blackmetal", lx + 26.0, ly, deck + 18.0, deck + 84.0, 12.0, 60.0)
    f.box(f"{tag}_chair_pad", "cushion_white", lx + 19.0, ly, deck + 44.0, deck + 80.0, 4.0, 52.0)
    for ay in (-25.0, 25.0):
        f.box(f"{tag}_chair_arm", "cushion", lx, ly + ay, deck + 40.0, deck + 62.0, 58.0, 10.0)
    bump("armchairs")


def build_fire_table(f, tag, lx, deck):
    f.box(f"{tag}_fire_base", "pave_dark", lx, 0.0, deck, deck + 36.0, 92.0, 92.0)
    f.box(f"{tag}_fire_rim", "steel", lx, 0.0, deck + 36.0, deck + 40.0, 98.0, 98.0)
    f.box(f"{tag}_fire_ember", "glow", lx, 0.0, deck + 40.0, deck + 44.0, 64.0, 64.0)
    for ly in (-14.0, 0.0, 14.0):   # charred logs across the ember bed (dark stone, never brown)
        f.rod(f"{tag}_fire_log", "pave_dark", lx, ly, deck + 47.0, 60.0, 5.0, pitch=90.0)
    bump("fire_tables")


def build_cabana(f, tag, lx, ly, deck, sy_cab=290.0):
    """A cabana at the west/front edge: posts, beams, cream canvas roof, side curtains, daybed."""
    sx_cab = 340.0
    for dx in (-(sx_cab / 2.0 - 12.0), sx_cab / 2.0 - 12.0):
        for dy in (-(sy_cab / 2.0 - 12.0), sy_cab / 2.0 - 12.0):
            f.box(f"{tag}_cabpost", "blackmetal", lx + dx, ly + dy, deck, deck + 242.0, 9.0, 9.0)
    for dy in (-(sy_cab / 2.0 - 12.0), sy_cab / 2.0 - 12.0):
        f.box(f"{tag}_cabbeam", "steel", lx, ly + dy, deck + 228.0, deck + 242.0, sx_cab - 15.0, 9.0)
        curtain_lx = lx - (sx_cab / 2.0 - 12.0) + 85.0   # curtain from the east post, half the side
        f.box(f"{tag}_cabcurtain", "cream", curtain_lx, ly + dy, deck + 66.0, deck + 228.0, 170.0, 3.0)
    for dx in (-(sx_cab / 2.0 - 12.0), sx_cab / 2.0 - 12.0):
        f.box(f"{tag}_cabbeam", "steel", lx + dx, ly, deck + 228.0, deck + 242.0, 9.0, sy_cab - 15.0)
    f.box(f"{tag}_cabroof", "canvas", lx, ly, deck + 242.0, deck + 254.0, sx_cab + 30.0, sy_cab + 30.0)
    f.box(f"{tag}_cabfascia", "steel", lx, ly - sy_cab / 2.0 - 16.0, deck + 234.0, deck + 244.0, sx_cab + 30.0, 4.0)
    f.box(f"{tag}_cabfascia", "steel", lx, ly + sy_cab / 2.0 + 16.0, deck + 234.0, deck + 244.0, sx_cab + 30.0, 4.0)
    f.box(f"{tag}_cabfascia", "steel", lx - sx_cab / 2.0 - 16.0, ly, deck + 234.0, deck + 244.0, 4.0, sy_cab + 30.0)
    f.box(f"{tag}_cabfascia", "steel", lx + sx_cab / 2.0 + 16.0, ly, deck + 234.0, deck + 244.0, 4.0, sy_cab + 30.0)
    # daybed facing the view: plinth, frame, mattress, headboard at the back (-lx), pillows, towel
    f.box(f"{tag}_dayplinth", "blackmetal", lx, ly, deck, deck + 20.0, 240.0, 180.0)
    f.box(f"{tag}_dayframe", "white", lx, ly, deck + 20.0, deck + 36.0, 250.0, 190.0)
    f.box(f"{tag}_daymat", "cushion_white", lx, ly, deck + 36.0, deck + 48.0, 232.0, 172.0)
    f.box(f"{tag}_dayhead", "blackmetal", lx - 125.0, ly, deck + 20.0, deck + 92.0, 8.0, 190.0)
    f.box(f"{tag}_daypad", "cushion", lx - 119.0, ly, deck + 42.0, deck + 86.0, 4.0, 170.0)
    for py, mk in ((-42.0, "navy"), (42.0, "cream")):
        f.box(f"{tag}_daypillow", mk, lx - 82.0, ly + py, deck + 48.0, deck + 62.0, 38.0, 66.0)
    f.box(f"{tag}_daytowel", "cream", lx + 70.0, ly, deck + 48.0, deck + 52.0, 44.0, 90.0)
    # side table just outside the cabana's south/north side
    sty = ly + (sy_cab / 2.0 + 45.0) if ly <= 0.0 else ly - (sy_cab / 2.0 + 45.0)
    f.cyl(f"{tag}_cabtab", "white", lx + 40.0, sty, deck + 50.0, deck + 55.0, 26.0)
    f.cyl(f"{tag}_cabtabped", "steel", lx + 40.0, sty, deck + 6.0, deck + 50.0, 3.5)
    f.cyl(f"{tag}_cabtabbase", "blackmetal", lx + 40.0, sty, deck, deck + 6.0, 16.0)
    f.cyl(f"{tag}_cabglass", "warmglass", lx + 40.0, sty, deck + 55.0, deck + 64.0, 3.2)
    bump("cabanas")


def trough(f, tag, lx_c, ly, length, deck):
    """A long stone planter trough along lx: solid pot, soil proud of the rim, granite coping, shrubs."""
    f.box(f"{tag}_pot", "planter", lx_c, ly, deck, deck + 50.0, length, 110.0)
    f.box(f"{tag}_soil", "soil", lx_c, ly, deck + 34.0, deck + 53.0, length - 16.0, 90.0)
    for cy in (-49.0, 49.0):
        f.box(f"{tag}_coping", "granite", lx_c, ly + cy, deck + 50.0, deck + 56.0, length, 12.0)
    n = max(2, int(round(length / 170.0)))
    for i in range(n):
        sx_ = lx_c - length / 2.0 + length * (i + 0.5) / n
        sy_ = ly + (16.0 if i % 2 else -16.0)
        f.shrub(f"{tag}_shrub", sx_, sy_, deck + 53.0, s=0.72 + 0.07 * ((i * 37) % 3))
    bump("troughs")


def tree_planter(f, tag, lx, ly, deck):
    """A square stone planter with a small crown tree (trunk, two limbs, offset leaf clusters)."""
    f.box(f"{tag}_pot", "planter", lx, ly, deck, deck + 60.0, 150.0, 150.0)
    f.box(f"{tag}_soil", "soil", lx, ly, deck + 48.0, deck + 64.0, 126.0, 126.0)
    for dx, dy, sx_, sy_ in ((0.0, -68.0, 150.0, 14.0), (0.0, 68.0, 150.0, 14.0),
                             (-68.0, 0.0, 14.0, 122.0), (68.0, 0.0, 14.0, 122.0)):
        f.box(f"{tag}_rim", "granite", lx + dx, ly + dy, deck + 60.0, deck + 68.0, sx_, sy_)
    f.cyl(f"{tag}_trunk", "bark", lx, ly, deck + 58.0, deck + 215.0, 8.0)
    f.rod(f"{tag}_limb", "bark", lx + 18.0, ly, deck + 238.0, 95.0, 5.0, pitch=38.0)
    f.rod(f"{tag}_limb", "bark", lx, ly - 18.0, deck + 238.0, 95.0, 5.0, roll=-38.0)
    crown = [(0.0, 0.0, 300.0, 62.0), (55.0, 20.0, 275.0, 50.0), (-45.0, -30.0, 285.0, 54.0),
             (15.0, -55.0, 322.0, 48.0), (-20.0, 50.0, 332.0, 46.0)]
    for i, (dx, dy, cz, rr) in enumerate(crown):
        f.ell(f"{tag}_crown", "leaf" if i % 2 == 0 else "leafb", lx + dx, ly + dy, deck + cz,
              rr, rr * 0.9, rr * 0.62, yaw=i * 40.0)
    f.shrub(f"{tag}_shrub", lx - 34.0, ly + 30.0, deck + 64.0, s=0.5)
    bump("tree_planters")


def festoon_string(f, tag, a_lx, a_ly, b_lx, b_ly, z_top):
    """One sagging festoon string between two local points, warm bulbs hung below the wire."""
    ax, ay = f.world(a_lx, a_ly)
    bx, by = f.world(b_lx, b_ly)
    ln = math.hypot(bx - ax, by - ay)
    if ln < 50.0:
        return
    sag = min(55.0, ln * 0.025)
    nseg = max(6, int(round(ln / 160.0)))

    def pt(t):
        drop = sag * 4.0 * t * (1.0 - t)
        return (ax + (bx - ax) * t, ay + (by - ay) * t, z_top - drop)

    prev = pt(0.0)
    for i in range(1, nseg + 1):
        cur = pt(i / float(nseg))
        f.b.seg(f"{tag}_wire", "blackmetal", prev, cur, 1.1)
        prev = cur
    nb = max(2, int(round(ln / 55.0)))
    for j in range(1, nb):
        px, py, pz = pt(j / float(nb))
        f.b.cyl(f"{tag}_drop", "blackmetal", px, py, pz - 11.0, pz, 0.7)
        f.b.ell(f"{tag}_bulb", "bulb", px, py, pz - 14.5, 3.4, 3.4, 3.4)
    bump("festoon_strings")


def build_site(plan, name, idx):
    """Queue one lounge garden into a fresh Batch (merged by the caller only on success)."""
    cx, cy, rz, w, d, host, block_name = plan
    compact = (w < 1900.0)
    tag = f"site{idx}"
    b = Batch()
    f = Frame(b, cx, cy, 180.0)   # +lx = west, toward the sunset over the bay
    deck = rz + 12.0
    build_deck(f, tag, w, d, rz)
    build_rail(f, tag, w, d, deck)
    ctr_cx = build_bar(f, tag, name, w, deck, compact)
    # lounge group in the middle: sofa facing the view, coffee table, fire table, armchairs back
    sofa_lx = ctr_cx + (500.0 if compact else 640.0)
    build_sofa(f, tag, sofa_lx, deck)
    coffee_lx = sofa_lx + 200.0
    f.box(f"{tag}_coffeetop", "white", coffee_lx, 0.0, deck + 38.0, deck + 45.0, 105.0, 170.0)
    for dx in (-42.0, 42.0):
        for dy in (-72.0, 72.0):
            f.box(f"{tag}_coffeeleg", "blackmetal", coffee_lx + dx, dy, deck, deck + 38.0, 6.0, 6.0)
    f.cyl(f"{tag}_coffeetray", "steel", coffee_lx, -30.0, deck + 45.0, deck + 47.0, 16.0)
    f.cyl(f"{tag}_vase", "white", coffee_lx + 18.0, 38.0, deck + 45.0, deck + 58.0, 5.0)
    f.ell(f"{tag}_bloom", "leafb", coffee_lx + 18.0, 38.0, deck + 66.0, 11.0, 11.0, 9.0)
    f.box(f"{tag}_book", "navy", coffee_lx - 16.0, 44.0, deck + 45.0, deck + 48.5, 24.0, 32.0)
    f.box(f"{tag}_rug", "navy", sofa_lx + 230.0, 0.0, deck, deck + 2.5, 360.0, 300.0)
    fire_lx = sofa_lx + 380.0
    build_fire_table(f, tag, fire_lx, deck)
    if compact:
        build_armchair(f, tag, fire_lx + 130.0, 0.0, deck)
    else:
        build_armchair(f, tag, fire_lx + 130.0, -140.0, deck)
        build_armchair(f, tag, fire_lx + 130.0, 140.0, deck)
    # cabanas at the west/front edge, facing the view over the rail
    cab_lx = w / 2.0 - 350.0
    if compact:
        build_cabana(f, tag, cab_lx, -320.0, deck, sy_cab=280.0)
    else:
        build_cabana(f, tag, cab_lx, -400.0, deck)
        build_cabana(f, tag, cab_lx, 400.0, deck)
    # garden: troughs along both sides (south only when compact), lawn strips, tree planters
    trough_len = 850.0 if compact else 1100.0
    trough_cx = sofa_lx - 20.0
    if compact:
        trough(f, f"{tag}_trs", trough_cx, -(d / 2.0 - 125.0), trough_len, deck)
    else:
        trough(f, f"{tag}_trn", trough_cx, d / 2.0 - 125.0, trough_len, deck)
        trough(f, f"{tag}_trs", trough_cx, -(d / 2.0 - 125.0), trough_len, deck)
    lawn_len = 640.0 if compact else 800.0
    lawn_lys = (d / 2.0 - 250.0,) if compact else (d / 2.0 - 250.0, -(d / 2.0 - 250.0))
    for li, lly in enumerate(lawn_lys):
        f.box(f"{tag}_lawn", "lawn", sofa_lx, lly, deck, deck + 4.0, lawn_len, 100.0)
        for ey in (-53.0, 53.0):
            f.box(f"{tag}_lawnedge", "steel", sofa_lx, lly + ey, deck, deck + 6.0, lawn_len, 6.0)
        for si in range(3):
            f.shrub(f"{tag}_lawntuft", sofa_lx - lawn_len / 2.0 + lawn_len * (si + 0.5) / 3.0,
                    lly, deck + 4.0, s=0.45)
    tree_lx = w / 2.0 - 150.0
    if compact:
        tree_planter(f, f"{tag}_tree", tree_lx, d / 2.0 - 95.0, deck)
    else:
        tree_planter(f, f"{tag}_treen", tree_lx, d / 2.0 - 95.0, deck)
        tree_planter(f, f"{tag}_trees", tree_lx, -(d / 2.0 - 95.0), deck)
    # square shrub planters flanking the back bar
    bb_cx = -w / 2.0 + 80.0
    planter_ly = (640.0 / 2.0 + 140.0) if compact else (840.0 / 2.0 + 140.0)
    for py in (-planter_ly, planter_ly):
        plx = bb_cx + 90.0
        f.box(f"{tag}_sqpot", "planter", plx, py, deck, deck + 52.0, 150.0, 150.0)
        f.box(f"{tag}_sqsoil", "soil", plx, py, deck + 38.0, deck + 55.0, 126.0, 126.0)
        f.shrub(f"{tag}_sqshrub", plx, py, deck + 55.0, s=0.8)
        f.ell(f"{tag}_sqleaf", "leaf", plx + 12.0, py - 14.0, deck + 92.0, 40.0, 38.0, 28.0)
    # reflecting water channel along the west rail, between the cabanas
    pool_lx = w / 2.0 - 95.0
    pool_len = 460.0
    f.box(f"{tag}_poolbase", "white", pool_lx, 0.0, deck, deck + 8.0, 64.0, pool_len + 16.0)
    for px in (-27.0, 27.0):
        f.box(f"{tag}_poolrim", "granite", pool_lx + px, 0.0, deck + 8.0, deck + 24.0, 10.0, pool_len + 16.0)
    for py in (-(pool_len / 2.0 + 3.0), pool_len / 2.0 + 3.0):
        f.box(f"{tag}_poolrim", "granite", pool_lx, py, deck + 8.0, deck + 24.0, 64.0, 10.0)
    f.box(f"{tag}_poolwater", "water", pool_lx, 0.0, deck + 8.0, deck + 19.0, 44.0, pool_len - 4.0)
    bump("pools")
    # festoon poles at the corners and sagging strings over the deck
    pole_lx, pole_ly = w / 2.0 - 52.0, d / 2.0 - 60.0
    for px in (-pole_lx, pole_lx):
        for py in (-pole_ly, pole_ly):
            f.cyl(f"{tag}_pole", "blackmetal", px, py, deck, deck + 360.0, 3.2)
            f.cyl(f"{tag}_polebase", "blackmetal", px, py, deck, deck + 6.0, 14.0)
            f.ell(f"{tag}_polebulb", "bulb", px, py, deck + 364.0, 4.0, 4.0, 4.0)
    festoon_string(f, f"{tag}_fw", pole_lx, -pole_ly, pole_lx, pole_ly, deck + 358.0)
    festoon_string(f, f"{tag}_fd1", -pole_lx, pole_ly, pole_lx, -pole_ly, deck + 358.0)
    festoon_string(f, f"{tag}_fd2", -pole_lx, -pole_ly, pole_lx, pole_ly, deck + 358.0)
    # warm night light: one over the stools, one over the fire lounge
    f.light(f"{tag}_barlight", ctr_cx + 120.0, 0.0, deck + 250.0, 55.0, 1600.0)
    f.light(f"{tag}_loungelight", fire_lx, 0.0, deck + 230.0, 40.0, 1500.0)
    bump("sites")
    log(f"place {name}: lounge garden at ({cx:.0f},{cy:.0f},{rz:.0f}) on {host}, block {block_name}, "
        f"deck {w:.0f} x {d:.0f}")
    return b


# ------------------------------------------------------------------ run
def run():
    load_materials()   # raises before any destroy if a path is missing on this branch

    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")

    clear = CC.Clearance(own_prefix=P, allow_water=True, log=log)
    _CLEAR[0] = clear
    _IGNORE.extend([a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)])
    _IGNORE.extend(hidden_actors())
    log(f"roof traces look through {len(_IGNORE)} own/hidden actors")

    blocks, lot_z = load_blocks()
    picks = find_sites(clear, blocks, lot_z)
    log(f"validated {len(picks)} lounge-garden roof(s)")

    batch = Batch()
    built = 0
    for idx, plan in enumerate(picks):
        name = NAMES[idx % len(NAMES)]
        cx, cy, rz, w, d, host, block_name = plan
        try:
            site_batch = build_site(plan, name, idx)
        except Exception:  # noqa: BLE001 - a failed site is skipped whole, never half-built
            log(f"skip site {name} at ({cx:.0f},{cy:.0f}): build failed\n{traceback.format_exc()[-1200:]}")
            continue
        clear.claim(cx - w / 2.0, cx + w / 2.0, cy - d / 2.0, cy + d / 2.0,
                    rz + 1.0, rz + CHECK_H)
        batch.merge(site_batch)
        built += 1
    batch.flush()
    log(f"done: {built} lounge garden(s) built; placed: "
        + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())) or "nothing"))
    log(f"skipped {clear.skipped} spots that were not clear")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")

try:
    with open(os.path.join(HERE, "par_rooftop_lounge_gardens_west.txt"), "w") as fh:
        fh.write("\n".join(LOG) + "\n")
except Exception:  # noqa: BLE001
    pass
