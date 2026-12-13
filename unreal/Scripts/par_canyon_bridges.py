"""par_canyon_bridges: canyon footbridges on the island's inland hills (job 868).

SWARM.md job table, row 868, word for word:
"| 868 | `par_canyon_bridges` | Canyon footbridges on the island's inland hills: a suspended
walkway across a ravine with lookouts and a tea hut (rideable: walkable) | `pcnbx_` |
`City/Paradise/CanyonBridges` |  | open |"

SWARM.md, "### Passes on 790-834 and paradise layer 9 (838-880, Dec 13)" (the section that
governs this job), word for word: "838-860 are photoreal passes on done scripts, all written by
Muse models, so SubQ Savant or Quinn take them, never a Muse worker. 861-880 are add-only
hangouts for every family, with the same rules as 739-758: own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where that
finds nothing, invented names, no people, no real brands, no browns on furniture, never Ryan's
tower, clear of every earlier job's pieces. The rideable ones (861 cascade pools, 863 sea caves
kayak, 865 bay view ferris, 868 canyon bridges, 873 climbing towers) must be usable by the user.
Anything in the bay stays clear of every boat lane. Every RULES.md pass holds. No final pass."

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of places to
hang out like clubs, bars, pubs, lounges rooftop views (like Athens!)..."

What it builds (label prefix pcnbx_, folder City/Paradise/CanyonBridges; engine shapes, existing
materials and the project's own palm/shrub/round-planter meshes only, no new assets): up to two
suspended canyon footbridges, each walkable end to end:
- a suspended walkway across a real traced ravine: pale stone deck slats (tops following a gentle
  sag between the two lookout decks), pitched steel bearers and cross beams underneath, stone edge
  beams, steel handrail posts with top and mid rails following the sag, outrigger brackets, and
  hangers up to two sagging main cables per side that run to steel anchor towers on the lookouts
  with backstay cables to concrete anchor blocks;
- a stone lookout platform at each end (foundation walls from below the lowest traced ground,
  concrete slab, a 110 cm-module paver field with granite coping, paneled glass rails with a gap
  at the bridge and at the access stair): stone benches facing across the ravine, a brass telescope
  at the view edge, long stone planters with real shrubs, lantern posts, warm point lights;
- a stone access stair with cheek walls and steel handrails up the back of each lookout, from the
  traced ground behind it to the deck (dropped, and logged, when the ground already meets the
  deck), and a lit invented-name sign over the west stair;
- a tea hut on the east lookout deck: stone plinth and step, black-metal posts, stone kneewalls,
  glass front and sides, a warm lit back panel, a dark roof slab with limestone fascia, a low tea
  table with cushions, teapot and cups, a hanging lantern, a palm in a round planter beside it,
  and its invented name lit on the front fascia, facing everyone arriving over the bridge.

Where (found at run time, nothing guessed in advance): the inland-hill blocks of the northern
slope districts (`outskirts_plan.district_blocks`) -- Hillside first (E-I x N6-N7, the terraced
hill district), then Wellness, then Northwest. Candidate bridge lines (four headings, 26 m and
34 m lookout-centre spans, five cross-offsets per block) are scored from traced ground only: both
ends dry land, the middle of the line at least 300 cm under the lower end (a real ravine, not a
uniform slope), quarter points dipped, ends within 500 cm of each other. The best-scoring lines
are then fully evaluated: dry traced ground at every sample under both lookout footprints (ground
range at most 650 cm, so the foundation walls can terrace into it), lookout deck tops (highest
ground + 8 cm) within 320 cm of each other, traced ground at least 90 cm under the sagging deck
over the span interior, a workable stair drop at the back of each lookout, the whole footprint --
stairs included -- inside the block's `EDGE_KEEP` interior and out of the River Walk keep-out, and
the whole site box clear under `city_clear.Clearance` (so every built villa, hangout and paradise
piece already there is never touched). If no line clears the preferred 450 cm ravine depth, lines
with at least 300 cm are tried before giving up. Built centres keep 90 m apart; everything
rejected is skipped and logged.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with pcnbx_, and nothing
  else. It never moves, hides, re-materials or deletes anything it did not make. Its "Removes" is
  nothing; it hides nothing. Materials and meshes are all checked before anything is destroyed.
- Every site is checked with `Clearance.is_clear` before anything is placed for it and claimed
  afterwards; each bridge is built into a throwaway Batch and merged only when complete, so a
  failure mid-bridge leaves nothing behind. Deck, stair and foundation heights come from traced
  ground only (`clear.ground`), never a guessed height. Repeated parts are instanced (one ISM
  actor per part, mesh and material).
- Units are centimetres, z is up. No two surfaces share a height over the same ground (pavers sit
  1 cm proud of their slab contact, soil under planter coping, deck tops stepped slat to slat).
  Walkable throughout: deck slat steps are a few cm, the sag is 70 cm over the whole span, stairs
  rise at most 21 cm a tread, and the bridge threshold meets each lookout deck at deck level.
  No people, no real brands, invented names only, no browns. Point lights cast no shadows; at
  most 12 in the run.

Run in the live editor (PC session only):
    py "Scripts/par_canyon_bridges.py"
Log: par_canyon_bridges.txt next to this script. Safe to re-run: same sites, same pieces.
Model: Muse Ember 1.1 Free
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
import outskirts_plan as OP  # noqa: E402 -- import-safe (plan constants only)

try:
    import rw_keepout as RWK  # noqa: E402 -- import-safe: defines rw_keepout()
except Exception:  # noqa: BLE001
    RWK = None

P = "pcnbx_"
FOLDER = "City/Paradise/CanyonBridges"

# ------------------------------------------------------------------ where: the inland-hill blocks
WATER_Z = -3750.0
DISTRICT_ORDER = ("hillside", "wellness", "northwest")
MAXB = 2                       # at most two bridges; the brief is plural, not a hillside of them
MIN_SPACING = 9000.0           # cm between built bridge centres
HEADINGS = (0.0, 90.0, 45.0, 135.0)
SPANS = ((3400.0, (0.0,)), (2600.0, (-400.0, 0.0, 400.0)))   # lookout-centre spans, along offsets
ACROSS = (-1800.0, -900.0, 0.0, 900.0, 1800.0)
DEPTH_MIN = 450.0              # preferred ravine depth under the span (cm, traced)
DEPTH_FLOOR = 300.0            # relaxed depth, only tried when nothing clears DEPTH_MIN
END_DIFF_PHASE1 = 500.0
QUARTER_DIP = 120.0

# ------------------------------------------------------------------ the bridge plan (cm)
A_LX, A_LY = 1100.0, 1700.0    # west lookout deck size (lx along the bridge, ly across)
B_LX, B_LY = 1500.0, 2300.0    # east lookout deck (bigger: it carries the tea hut)
LY_HALF = B_LY / 2.0           # overall footprint half-width for fit and clearance boxes
RANGE_MAX = 650.0              # max traced-ground range under one lookout plinth
DECK_DIFF_MAX = 320.0          # max lookout deck-top difference (the walkway stays gentle)
DECK_ABOVE_MAX = 8.0           # a deck top sits this far over its footprint's highest ground
FOUND_BELOW = 150.0            # foundation walls start this far under the lowest ground
SAG = 70.0                     # deck sag below the straight line between the decks, at mid-span
SLAT_W = 260.0                 # walkway width over the span
RAIL_LY = 118.0                # handrail line (on the edge beam)
CABLE_LY = 150.0               # main cable / hanger line
TOWER_LY = 190.0               # anchor tower post line
TOWER_H = 430.0                # anchor tower height over its deck
CABLE_END_H = 405.0            # main cable height over the deck at the inner edges
CABLE_DIP = 260.0              # main cable sag: mid cable sits 215 cm over the sagged mid deck
UNDER_DECK_MIN = 90.0          # traced ground must stay this far under the deck over the span interior
STAIR_W = 300.0
STAIR_RUN = 28.0               # tread depth along the slope
STAIR_RISE = 21.0              # target rise per tread
STAIR_MAX_DROP = 700.0
STAIR_A_LY = 0.0               # west lookout stair: centred on the back edge, under the sign
STAIR_B_LY = -520.0            # east lookout stair: south side, clear of the tea hut
MAX_LIGHTS = 12

NAMES = ["ELIA CANYON THREAD", "KITE GAP BRIDGE", "THEA RAVINE WALK"]
TEA_NAMES = ["THEA TEA HUT", "KIMA TEA HUT", "ELIA TEA HUT"]

# Existing materials only, first choice first. Every path below was checked under
# unreal/Content on this branch (RULES checklist item 8). A missing key stops the run
# before anything is destroyed.
MATS = {
    "limestone": ["/Game/City/RealBuildings/M_RBT_Limestone"],
    "stone": ["/Game/City/Plazas/M_PLZ_Stone"],
    "stonelight": ["/Game/City/Storefronts/M_SF_StoneLight"],
    "darkstone": ["/Game/City/RealBuildings/M_RB_DarkStone"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete"],
    "granite": ["/Game/City/RealBuildings/M_RB_PathGranite"],
    "glass": ["/Game/City/Storefronts/M_SF_Glass"],
    "roofglass": ["/Game/City/Rooftops/M_Roof_Glass"],
    "warm": ["/Game/City/Shops/M_SHOP_WarmGlass"],
    "blackmetal": ["/Game/City/Storefronts/M_SF_BlackMetal"],
    "steel": ["/Game/City/StreetLife/M_Lifex_BrushedSteel"],
    "brass": ["/Game/City/Storefronts/M_SF_BrassGold"],
    "cream": ["/Game/City/StreetLife/M_Lifex_UmbCream"],
    "navy": ["/Game/City/StreetLife/M_Lifex_UmbNavy"],
    "fabric": ["/Game/City/Furniture/M_Furn_White"],
    "marble": ["/Game/Materials/Exterior/M_Ext_BlackMarble"],
    "soil": ["/Game/City/StreetLife/M_Lifex_Soil"],
    "planter": ["/Game/City/StreetLife/M_Lifex_PlanterStone"],
    "bulb": ["/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "sign": ["/Game/City/RealBuildings/M_RBT_PavilionGlow"],
}
PALM = "/Game/Exterior/Props/SM_ext_palm"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"            # ~1 m strap-leaf shrub, pivot at the soil
ROUND_PLANTER = "/Game/City/StreetLife/SM_Lifex_RoundPlanter"  # foot z 0, rim top z 50, r 61
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

M = {}
LOG = []
COUNT = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

_light_capped = [False]


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. A key with nothing loadable stops the run before
    anything is destroyed (RULES checklist item 8)."""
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
    for path in (PALM, SHRUB, ROUND_PLANTER, TEXT_MAT):
        if not eal.does_asset_exist(path):
            raise RuntimeError(f"required asset missing: {path}")
    log(f"materials: {len(M)} existing assets loaded, none created; palm, shrub, planter and text present")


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
        raise RuntimeError(f"mesh for {label} did not load: {mesh}")
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)      # first: a failure below still leaves a pcnbx_ actor to clean up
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
    for _m in comp.get_materials():                                   # Map Check: ISM use flagged
        if _m is not None:
            base = _m.get_base_material()
            if base is not None and base.get_path_name() not in _flagged:
                _flagged.add(base.get_path_name())
                try:
                    mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                except Exception as e:  # noqa: BLE001
                    log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
            break
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("glow", "bulb", "sign", "warm", "glass")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and point lights.
    flush() makes one ISM actor per queue, then the signs and lights. A bridge builds into its
    own Batch and is merged into the main Batch only when complete."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def add(self, label, mesh, mk, t):
        self._put(label, mesh, mk, t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        """A box by centre height z and full sizes."""
        if min(sx, sy, sz) < 0.5:
            log(f"WARNING: degenerate box {label} at ({x:.0f},{y:.0f},{z:.0f}) {sx:.1f}x{sy:.1f}x{sz:.1f} skipped")
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        """A cylinder centred on x, y, z, its axis along local z before the turn."""
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            log(f"WARNING: degenerate cylinder {label} at ({x:.0f},{y:.0f},{z:.0f}) skipped")
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def seg(self, label, mk, p0, p1, r):
        """A cylinder stretched between two world points (cables, rails, backstays)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1.0 or r <= 0.3:
            return
        pitch = math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self._put(label, CYL, mk, xform((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0,
                                        (p0[2] + p1[2]) / 2.0, yaw, pitch, 0.0,
                                        r / 50.0, r / 50.0, ln / 100.0))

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
        for (label, mesh, mk), ts in sorted(self.q.items(),
                                            key=lambda kv: (kv[0][0], kv[0][1], kv[0][2] or "")):
            shadow = not any(w in (mk or "") for w in NO_SHADOW)
            ism_actor(f"{label}_{(mk or 'own')}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      M[mk] if mk is not None else None, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights queued")
        bump("instances", n)
        bump("ism_actors", len(self.q))
        self.q, self.texts, self.lights = {}, [], []
        return n


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces."""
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
    try:
        c.set_editor_property("text_material", unreal.load_asset(TEXT_MAT))
    except Exception as e:  # noqa: BLE001
        log(f"  text material not set for {label}: {e}")
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
        if not _light_capped[0]:
            _light_capped[0] = True
            log(f"  light cap reached ({MAX_LIGHTS}): the rest are emissive only")
        return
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
    """A local frame: lx along the bridge (+lx toward the east lookout), ly across, z absolute.
    Parts take z0..z1 (absolute heights) unless *c (a centre height)."""

    def __init__(self, b, ox, oy, yaw=0.0):
        self.b, self.ox, self.oy, self.yaw = b, ox, oy, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred at (lx, ly, zc); pitch 90 lays it along local x."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, zc, length, r, self.yaw + yaw, pitch, roll)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, zc, rx, ry, rz, self.yaw + yaw)

    def seg(self, label, mk, a, b, r):
        """A cylinder between two frame-local points ((lx, ly, z) each, z absolute)."""
        pa = self.world(a[0], a[1]) + (a[2],)
        pb = self.world(b[0], b[1]) + (b[2],)
        self.b.seg(label, mk, pa, pb, r)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, zc, intensity, radius, rgb)

    def mesh(self, label, mesh, mk, lx, ly, z, sx=1.0, sy=1.0, sz=1.0, yaw=0.0):
        """One instance of a real mesh whose pivot is at its base; z is the base height."""
        x, y = self.world(lx, ly)
        self.b._put(label, mesh, mk, xform(x, y, z, self.yaw + yaw, 0.0, 0.0, sx, sy, sz))

    def shrub(self, label, lx, ly, z, s=0.72):
        yaw = float((int(abs(lx) * 7) + int(abs(ly) * 13)) % 360)
        self.mesh(label, SHRUB, None, lx, ly, z, s, s, s, yaw=yaw)
        bump("shrubs")

    def palm(self, label, lx, ly, z, s=0.85):
        yaw = float((int(abs(lx) * 3) + int(abs(ly) * 11)) % 360)
        self.mesh(label, PALM, None, lx, ly, z, s, s, s, yaw=yaw)
        bump("palms")

    def sub(self, lx, ly, yaw=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.yaw + yaw)


def keepout(x, y):
    """True when x, y is inside the River Walk keep-out (never build there)."""
    if RWK is None:
        return False
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception:  # noqa: BLE001
        return False


def dry(clear, x, y):
    """Traced ground z at x, y when it is dry land well over the water, else None."""
    z = clear.ground(x, y)
    if z is None or z <= WATER_Z + 100.0:
        return None
    return z


# ------------------------------------------------------------------ small parts
def glass_rail_x(f, tag, ly, lx0, lx1, ztop, step=200.0, end_posts=True):
    """A paneled glass balustrade along local x at (ly): posts, shoe, glass per bay, top rail.
    Endpoints may be given either way round; end_posts=False leaves the corner posts to the
    perpendicular run that shares them (side rails), so no post is ever duplicated."""
    lx0, lx1 = min(lx0, lx1), max(lx0, lx1)
    if lx1 - lx0 < 40.0:
        return
    n = max(1, int(round((lx1 - lx0) / step)))
    bay = (lx1 - lx0) / n
    for i in range(n + 1):
        lx = lx0 + bay * i
        if end_posts or 0 < i < n:
            f.box(f"{tag}_post", "steel", lx, ly, ztop, ztop + 104.0, 8.0, 8.0)
        if i < n:
            f.box(f"{tag}_glass", "roofglass", lx + bay / 2.0, ly, ztop + 14.0, ztop + 102.0, bay - 10.0, 4.0)
    f.box(f"{tag}_shoe", "steel", (lx0 + lx1) / 2.0, ly, ztop, ztop + 12.0, lx1 - lx0, 10.0)
    f.box(f"{tag}_toprail", "steel", (lx0 + lx1) / 2.0, ly, ztop + 102.0, ztop + 110.0, lx1 - lx0, 10.0)


def glass_rail_y(f, tag, lx, ly0, ly1, ztop, step=200.0):
    """A paneled glass balustrade along local y at (lx)."""
    ly0, ly1 = min(ly0, ly1), max(ly0, ly1)
    if ly1 - ly0 < 40.0:
        return
    n = max(1, int(round((ly1 - ly0) / step)))
    bay = (ly1 - ly0) / n
    for i in range(n + 1):
        ly = ly0 + bay * i
        f.box(f"{tag}_post", "steel", lx, ly, ztop, ztop + 104.0, 8.0, 8.0)
        if i < n:
            f.box(f"{tag}_glass", "roofglass", lx, ly + bay / 2.0, ztop + 14.0, ztop + 102.0, 4.0, bay - 10.0)
    f.box(f"{tag}_shoe", "steel", lx, (ly0 + ly1) / 2.0, ztop, ztop + 12.0, 10.0, ly1 - ly0)
    f.box(f"{tag}_toprail", "steel", lx, (ly0 + ly1) / 2.0, ztop + 102.0, ztop + 110.0, 10.0, ly1 - ly0)


def lantern_post(f, tag, lx, ly, ztop):
    """A slim path lantern: foot disc, dark post, collar, glass lamp box, warm core, dark cap."""
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, ztop, ztop + 6.0, 9.0)
    f.cyl(f"{tag}_post", "blackmetal", lx, ly, ztop + 6.0, ztop + 152.0, 3.2)
    f.cyl(f"{tag}_collar", "blackmetal", lx, ly, ztop + 140.0, ztop + 152.0, 5.5)
    f.box(f"{tag}_glass", "glass", lx, ly, ztop + 152.0, ztop + 188.0, 20.0, 20.0)
    f.box(f"{tag}_core", "bulb", lx, ly, ztop + 156.0, ztop + 184.0, 11.0, 11.0)
    f.cyl(f"{tag}_cap", "blackmetal", lx, ly, ztop + 188.0, ztop + 196.0, 13.0)
    bump("lanterns")


def bench(f, tag, lx, ly, ztop, yaw=0.0):
    """A stone bench with a navy cushion and slatted back, facing local +lx turned yaw."""
    g = f.sub(lx, ly, yaw)
    g.box(f"{tag}_seat", "stonelight", 0.0, 0.0, ztop + 40.0, ztop + 48.0, 46.0, 200.0)
    g.box(f"{tag}_cushion", "navy", 2.0, 0.0, ztop + 48.0, ztop + 55.0, 42.0, 190.0)
    for sx in (-16.0, 16.0):
        for sy in (-82.0, 82.0):
            g.box(f"{tag}_leg", "blackmetal", sx, sy, ztop, ztop + 40.0, 10.0, 12.0)
    for sy in (-88.0, 88.0):
        g.box(f"{tag}_backpost", "blackmetal", -20.0, sy, ztop + 40.0, ztop + 102.0, 6.0, 8.0)
    g.box(f"{tag}_back1", "stone", -22.0, 0.0, ztop + 66.0, ztop + 80.0, 8.0, 200.0)
    g.box(f"{tag}_back2", "stone", -22.0, 0.0, ztop + 86.0, ztop + 100.0, 8.0, 200.0)
    bump("benches")


def telescope(f, tag, lx, ly, ztop, yaw=0.0):
    """A brass telescope on a post at the view edge, facing local +lx turned yaw."""
    g = f.sub(lx, ly, yaw)
    g.cyl(f"{tag}_foot", "blackmetal", 0.0, 0.0, ztop, ztop + 8.0, 24.0)
    g.cyl(f"{tag}_post", "blackmetal", 0.0, 0.0, ztop + 8.0, ztop + 125.0, 4.0)
    g.rod(f"{tag}_tube", "brass", 12.0, 0.0, ztop + 140.0, 72.0, 9.0, pitch=32.0)
    g.rod(f"{tag}_eye", "blackmetal", -18.0, 0.0, ztop + 122.0, 22.0, 5.0, pitch=32.0)
    bump("telescopes")


def planter_long(f, tag, lx0, lx1, ly, ztop):
    """A long stone planter along local x at (ly): stone box, coping frame, soil, shrubs."""
    ln = lx1 - lx0
    cx = (lx0 + lx1) / 2.0
    f.box(f"{tag}_stone", "stone", cx, ly, ztop, ztop + 52.0, ln, 90.0)
    f.box(f"{tag}_cope_n", "stonelight", cx, ly - 41.0, ztop + 52.0, ztop + 58.0, ln + 6.0, 8.0)
    f.box(f"{tag}_cope_s", "stonelight", cx, ly + 41.0, ztop + 52.0, ztop + 58.0, ln + 6.0, 8.0)
    f.box(f"{tag}_cope_w", "stonelight", lx0 - 1.0, ly, ztop + 52.0, ztop + 58.0, 8.0, 74.0)
    f.box(f"{tag}_cope_e", "stonelight", lx1 + 1.0, ly, ztop + 52.0, ztop + 58.0, 8.0, 74.0)
    f.box(f"{tag}_soil", "soil", cx, ly, ztop + 48.0, ztop + 55.0, ln - 8.0, 74.0)
    x = lx0 + 90.0
    while x <= lx1 - 80.0:
        f.shrub(f"{tag}_shrub", x, ly, ztop + 53.0, 0.72)
        x += 260.0
    bump("planters")


def palm_planter(f, tag, lx, ly, ztop):
    """A palm in the real round planter (rim top ztop+78 at this scale), soil under the rim."""
    rs = 95.0 / 61.0
    f.mesh(f"{tag}_pot", ROUND_PLANTER, "planter", lx, ly, ztop, rs, rs, rs)
    f.cyl(f"{tag}_soil", "soil", lx, ly, ztop + 70.0, ztop + 76.0, 82.0)
    f.palm(f"{tag}_palm", lx, ly, ztop + 74.0, 0.85)


# ------------------------------------------------------------------ tea hut
def build_tea_hut(f, tag, cx, cy, deck, name):
    """The tea hut on the east lookout: stone plinth, posts, kneewalls, glass, dark roof with
    limestone fascia, low tea table with cushions, hanging lantern, lit name facing the bridge
    arrival (local -lx). f is the bridge frame; cx, cy is the hut centre on the east deck."""
    g = f.sub(cx, cy)
    # plinth and the step up into it from the bridge side (-lx)
    g.box(f"{tag}_plinth", "stone", 0.0, 0.0, deck, deck + 14.0, 820.0, 1020.0)
    g.box(f"{tag}_step", "stonelight", -455.0, 0.0, deck, deck + 7.0, 90.0, 700.0)
    # corner posts
    for sx in (-325.0, 325.0):
        for sy in (-425.0, 425.0):
            g.box(f"{tag}_post", "blackmetal", sx, sy, deck + 14.0, deck + 255.0, 14.0, 14.0)
    # kneewalls: back (+lx), both sides, and a low front sill
    g.box(f"{tag}_knee_back", "stone", 355.0, 0.0, deck + 14.0, deck + 72.0, 50.0, 910.0)
    g.box(f"{tag}_knee_side_l", "stone", -10.0, -455.0, deck + 14.0, deck + 72.0, 710.0, 50.0)
    g.box(f"{tag}_knee_side_r", "stone", -10.0, 455.0, deck + 14.0, deck + 72.0, 710.0, 50.0)
    g.box(f"{tag}_sill", "stone", -355.0, 0.0, deck + 14.0, deck + 34.0, 50.0, 910.0)
    # glass: front and sides clear, back warm-lit so the hut glows from inside
    g.box(f"{tag}_glass_front", "glass", -325.0, 0.0, deck + 34.0, deck + 215.0, 6.0, 850.0)
    g.box(f"{tag}_glass_back", "warm", 325.0, 0.0, deck + 72.0, deck + 215.0, 6.0, 850.0)
    g.box(f"{tag}_glass_side_l", "glass", -10.0, -425.0, deck + 72.0, deck + 215.0, 650.0, 6.0)
    g.box(f"{tag}_glass_side_r", "glass", -10.0, 425.0, deck + 72.0, deck + 215.0, 650.0, 6.0)
    # beams at head height, then the roof slab with limestone fascia and an inset cap
    g.box(f"{tag}_beam_front", "blackmetal", -325.0, 0.0, deck + 215.0, deck + 235.0, 16.0, 880.0)
    g.box(f"{tag}_beam_back", "blackmetal", 325.0, 0.0, deck + 215.0, deck + 235.0, 16.0, 880.0)
    g.box(f"{tag}_beam_side_l", "blackmetal", 0.0, -425.0, deck + 215.0, deck + 235.0, 680.0, 16.0)
    g.box(f"{tag}_beam_side_r", "blackmetal", 0.0, 425.0, deck + 215.0, deck + 235.0, 680.0, 16.0)
    g.box(f"{tag}_fascia_front", "limestone", -445.0, 0.0, deck + 241.0, deck + 255.0, 30.0, 1120.0)
    g.box(f"{tag}_fascia_back", "limestone", 445.0, 0.0, deck + 241.0, deck + 255.0, 30.0, 1120.0)
    # side fascia runs butt between the front/back fascia inner faces (no shared corner tops)
    g.box(f"{tag}_fascia_side_l", "limestone", 0.0, -545.0, deck + 241.0, deck + 255.0, 860.0, 30.0)
    g.box(f"{tag}_fascia_side_r", "limestone", 0.0, 545.0, deck + 241.0, deck + 255.0, 860.0, 30.0)
    g.box(f"{tag}_roof", "darkstone", 0.0, 0.0, deck + 255.0, deck + 269.0, 920.0, 1120.0)
    g.box(f"{tag}_roofcap", "concrete", 0.0, 0.0, deck + 269.0, deck + 275.0, 760.0, 960.0)
    g.box(f"{tag}_vent", "blackmetal", 260.0, -320.0, deck + 275.0, deck + 305.0, 60.0, 60.0)
    g.box(f"{tag}_ventcap", "steel", 260.0, -320.0, deck + 305.0, deck + 311.0, 76.0, 76.0)
    # lit name on the front fascia, facing the bridge arrival (-lx)
    g.box(f"{tag}_signpanel", "darkstone", -463.0, 0.0, deck + 240.0, deck + 270.0, 6.0, 640.0)
    g.text(f"{tag}_sign", name, -470.0, 0.0, deck + 255.0, 30.0, (255, 214, 160), yaw=180.0)
    # interior: low marble table, four floor cushions, teapot and cups, hanging lantern
    g.box(f"{tag}_table_top", "marble", 0.0, 0.0, deck + 48.0, deck + 55.0, 150.0, 85.0)
    for sx in (-60.0, 60.0):
        for sy in (-30.0, 30.0):
            g.box(f"{tag}_table_leg", "blackmetal", sx, sy, deck + 14.0, deck + 48.0, 6.0, 6.0)
    for (px, py, mk) in ((-125.0, 0.0, "navy"), (125.0, 0.0, "cream"), (0.0, -115.0, "cream"), (0.0, 115.0, "navy")):
        g.box(f"{tag}_cushion", mk, px, py, deck + 14.0, deck + 27.0, 58.0, 58.0)
    g.cyl(f"{tag}_pot_body", "steel", 30.0, 0.0, deck + 55.0, deck + 68.0, 10.0)
    g.cyl(f"{tag}_pot_lid", "blackmetal", 30.0, 0.0, deck + 68.0, deck + 73.0, 6.0)
    for py in (-18.0, 18.0):
        g.cyl(f"{tag}_cup", "fabric", -25.0, py, deck + 55.0, deck + 61.0, 4.5)
    g.cyl(f"{tag}_lant_rod", "blackmetal", 0.0, 0.0, deck + 215.0, deck + 255.0, 1.5)
    g.cyl(f"{tag}_lant_cap", "blackmetal", 0.0, 0.0, deck + 207.0, deck + 215.0, 9.0)
    g.ell(f"{tag}_lant_globe", "bulb", 0.0, 0.0, deck + 195.0, 13.0, 13.0, 15.0)
    g.light(f"{tag}_light", 0.0, 0.0, deck + 190.0, 800.0, 1100.0)
    bump("tea huts")


# ------------------------------------------------------------------ lookout shell and dressing
def build_shell(f, tag, cx, size_lx, size_ly, deck, zbot, dir_bridge, stair_ly):
    """Foundation walls, slab, paver field, granite coping and glass rails for one lookout.
    dir_bridge is +1 when the bridge leaves toward +lx (west lookout), -1 for the east lookout.
    The inner rail leaves the walkway gap; the outer rail leaves the access-stair gap."""
    hx, hy = size_lx / 2.0, size_ly / 2.0
    inner_lx = cx + dir_bridge * hx
    outer_lx = cx - dir_bridge * hx
    wall_top = deck - 38.0
    # perimeter foundation walls: the lx walls run the full width, the ly walls butt between them
    for lx in (outer_lx + dir_bridge * 60.0, inner_lx - dir_bridge * 60.0):
        f.box(f"{tag}_found", "stone", lx, 0.0, zbot, wall_top, 120.0, size_ly)
    for ly in (-(hy - 60.0), hy - 60.0):
        f.box(f"{tag}_found", "stone", cx, ly, zbot, wall_top, size_lx - 240.0, 120.0)
    bump("lookout foundations", 4)
    # slab and paver field (pavers sunk 1 cm into the slab top: no two faces share a height)
    f.box(f"{tag}_slab", "concrete", cx, 0.0, deck - 38.0, deck - 4.0, size_lx, size_ly)
    fw, fd = size_lx - 60.0, size_ly - 60.0
    nx = max(1, int(round(fw / 110.0)))
    ny = max(1, int(round(fd / 110.0)))
    pw, pd = fw / nx, fd / ny
    for i in range(nx):
        for j in range(ny):
            f.boxc(f"{tag}_paver", "stonelight", cx - fw / 2.0 + (i + 0.5) * pw, -fd / 2.0 + (j + 0.5) * pd,
                   deck - 2.5, pw - 2.0, pd - 2.0, 5.0)
    bump("pavers", nx * ny)
    # granite coping round the edge (2 cm proud of the pavers); side runs butt between the
    # outer and inner runs so no two tops share a corner; gaps at the walkway and the stair
    cope_top0, cope_top1 = deck - 8.0, deck + 2.0
    f.box(f"{tag}_cope_side_n", "granite", cx, hy - 15.0, cope_top0, cope_top1, size_lx - 60.0, 30.0)
    f.box(f"{tag}_cope_side_s", "granite", cx, -hy + 15.0, cope_top0, cope_top1, size_lx - 60.0, 30.0)
    f.box(f"{tag}_cope_out_n", "granite", outer_lx + dir_bridge * 15.0, (stair_ly + 185.0 + hy) / 2.0,
          cope_top0, cope_top1, 30.0, hy - stair_ly - 185.0)
    f.box(f"{tag}_cope_out_s", "granite", outer_lx + dir_bridge * 15.0, (-hy + stair_ly - 185.0) / 2.0,
          cope_top0, cope_top1, 30.0, hy + stair_ly - 185.0)
    f.box(f"{tag}_cope_in_n", "granite", inner_lx - dir_bridge * 15.0, (175.0 + hy) / 2.0,
          cope_top0, cope_top1, 30.0, hy - 175.0)
    f.box(f"{tag}_cope_in_s", "granite", inner_lx - dir_bridge * 15.0, -(175.0 + hy) / 2.0,
          cope_top0, cope_top1, 30.0, hy - 175.0)
    # glass rails, inset 45 cm from each edge, height 110 over the deck; the side runs leave
    # their corner posts to the inner/outer runs that share them
    rail_in_lx = inner_lx - dir_bridge * 45.0
    rail_out_lx = outer_lx + dir_bridge * 45.0
    glass_rail_y(f, f"{tag}_rail_in_n", rail_in_lx, 175.0, hy - 45.0, deck + 2.0)
    glass_rail_y(f, f"{tag}_rail_in_s", rail_in_lx, -hy + 45.0, -175.0, deck + 2.0)
    glass_rail_x(f, f"{tag}_rail_side_n", hy - 45.0, rail_out_lx, rail_in_lx, deck + 2.0, end_posts=False)
    glass_rail_x(f, f"{tag}_rail_side_s", -hy + 45.0, rail_out_lx, rail_in_lx, deck + 2.0, end_posts=False)
    glass_rail_y(f, f"{tag}_rail_out_n", rail_out_lx, stair_ly + 185.0, hy - 45.0, deck + 2.0)
    glass_rail_y(f, f"{tag}_rail_out_s", rail_out_lx, -hy + 45.0, stair_ly - 185.0, deck + 2.0)
    return inner_lx, outer_lx


def build_towers(f, tag, cx, size_lx, deck, dir_bridge):
    """The two steel anchor towers at the bridge mouth: posts, crossbeam, lanterns, backstay
    cables to concrete anchor blocks on the deck. Returns the tower lx line."""
    hx = size_lx / 2.0
    inner_lx = cx + dir_bridge * hx
    tower_lx = inner_lx - dir_bridge * 140.0
    anchor_lx = tower_lx - dir_bridge * 330.0
    for s in (1.0, -1.0):
        ly = s * TOWER_LY
        f.box(f"{tag}_twr_base", "concrete", tower_lx, ly, deck, deck + 10.0, 44.0, 44.0)
        f.box(f"{tag}_twr_post", "blackmetal", tower_lx, ly, deck + 10.0, deck + TOWER_H, 18.0, 18.0)
        f.box(f"{tag}_twr_cap", "steel", tower_lx, ly, deck + TOWER_H, deck + TOWER_H + 8.0, 26.0, 26.0)
        f.cyl(f"{tag}_twr_stem", "blackmetal", tower_lx, ly, deck + TOWER_H + 8.0, deck + TOWER_H + 16.0, 2.0)
        f.ell(f"{tag}_twr_lant", "bulb", tower_lx, ly, deck + TOWER_H + 26.0, 11.0, 11.0, 13.0)
        f.box(f"{tag}_anchor", "concrete", anchor_lx, ly, deck, deck + 55.0, 130.0, 90.0)
        f.box(f"{tag}_anchor_eye", "blackmetal", anchor_lx, ly, deck + 55.0, deck + 90.0, 30.0, 12.0)
        f.seg(f"{tag}_backstay", "blackmetal",
              (tower_lx, ly, deck + TOWER_H - 12.0), (anchor_lx, ly, deck + 88.0), 3.0)
        bump("backstays")
    f.box(f"{tag}_twr_beam", "blackmetal", tower_lx, 0.0, deck + TOWER_H - 18.0, deck + TOWER_H, 18.0, 2 * TOWER_LY + 30.0)
    bump("anchor towers", 2)
    return tower_lx


def build_lookout(f, tag, cx, size_lx, size_ly, deck, zbot, dir_bridge, stair_ly, kind, name, tea_name):
    """One lookout: shell, anchor towers, dressing (benches, telescope, planters, lanterns,
    sign on the west lookout, tea hut on the east), and its warm point light."""
    inner_lx, outer_lx = build_shell(f, tag, cx, size_lx, size_ly, deck, zbot, dir_bridge, stair_ly)
    build_towers(f, tag, cx, size_lx, deck, dir_bridge)
    face_yaw = 0.0 if dir_bridge > 0 else 180.0     # furnishings face the bridge/view (+dir)
    if kind == "A":
        bench(f, f"{tag}_bench_n", cx + 270.0, 460.0, deck, yaw=face_yaw)
        bench(f, f"{tag}_bench_s", cx + 270.0, -460.0, deck, yaw=face_yaw)
        telescope(f, f"{tag}_scope", cx + 320.0, -430.0, deck, yaw=face_yaw)
        planter_long(f, f"{tag}_planter_n", cx - 340.0, cx + 300.0, 680.0, deck)
        planter_long(f, f"{tag}_planter_s", cx - 340.0, cx + 300.0, -680.0, deck)
        lantern_post(f, f"{tag}_lant_on", cx - 380.0, 600.0, deck)
        lantern_post(f, f"{tag}_lant_os", cx - 380.0, -600.0, deck)
        # entry sign over the back stair, facing whoever climbs up to the deck
        sign_lx = outer_lx + dir_bridge * 70.0
        for sy in (-280.0, 280.0):
            f.box(f"{tag}_sign_post", "blackmetal", sign_lx, sy, deck, deck + 300.0, 12.0, 12.0)
        f.box(f"{tag}_sign_board", "darkstone", sign_lx, 0.0, deck + 222.0, deck + 288.0, 10.0, 560.0)
        out = -dir_bridge
        f.box(f"{tag}_sign_face", "sign", sign_lx + out * 6.0, 0.0, deck + 230.0, deck + 280.0, 2.0, 530.0)
        f.text(f"{tag}_sign", name, sign_lx + out * 9.0, 0.0, deck + 255.0, 30.0, (45, 32, 18),
               yaw=0.0 if out > 0 else 180.0)
        f.light(f"{tag}_light", cx, 0.0, deck + 300.0, 1200.0, 2400.0)
    else:
        bench(f, f"{tag}_bench_s", cx - 320.0, -520.0, deck, yaw=face_yaw)
        bench(f, f"{tag}_bench_n", cx - 320.0, 600.0, deck, yaw=face_yaw)
        telescope(f, f"{tag}_scope", cx - 620.0, -430.0, deck, yaw=face_yaw)
        planter_long(f, f"{tag}_planter_s", cx + 120.0, cx + 660.0, -980.0, deck)
        planter_long(f, f"{tag}_planter_n", cx - 660.0, cx - 180.0, 980.0, deck)
        lantern_post(f, f"{tag}_lant_os", cx + 680.0, -950.0, deck)
        lantern_post(f, f"{tag}_lant_in", cx - 680.0, 950.0, deck)
        palm_planter(f, f"{tag}_palm", cx - 580.0, -820.0, deck)
        build_tea_hut(f, f"{tag}_hut", cx + 260.0, 580.0, deck, tea_name)
        f.light(f"{tag}_light", cx - 200.0, -300.0, deck + 300.0, 1200.0, 2400.0)
    bump("lookouts")
    return inner_lx, outer_lx


# ------------------------------------------------------------------ access stairs
def build_stair(f, tag, back_lx, deck, stair, stair_ly, outward):
    """Stone treads down the back of a lookout from the deck to the traced ground behind it,
    with stepped cheek walls and a steel handrail each side. stair is the plan dict or None
    (ground already meets the deck: no stair pieces, logged at evaluation)."""
    if stair is None:
        return
    n, run, foot_z = stair["n"], stair["run"], stair["foot_z"]
    drop = deck - foot_z
    rise = drop / (n + 1.0)
    tread = run / n
    rail_pts = []
    for i in range(n):
        top = deck - (i + 1) * rise
        lx = back_lx + outward * (i + 0.5) * tread
        f.box(f"{tag}_tread", "stonelight", lx, stair_ly, top - 160.0, top, tread, STAIR_W)
        for s in (1.0, -1.0):
            f.box(f"{tag}_cheek", "stone", lx, stair_ly + s * (STAIR_W / 2.0 + 8.0),
                  top - 160.0, top + 24.0, tread, 16.0)
        rail_pts.append((lx, top))
    # landing slab at the foot, 2 cm proud of the traced ground, sunk well under it,
    # butted edge to edge against the last tread
    foot_lx = back_lx + outward * (run + 90.0)
    f.box(f"{tag}_landing", "stonelight", foot_lx, stair_ly, foot_z - 60.0, foot_z + 2.0, 180.0, STAIR_W + 120.0)
    for s in (1.0, -1.0):
        ly = stair_ly + s * (STAIR_W / 2.0 + 8.0)
        a = (back_lx - outward * 10.0, ly, deck + 100.0)
        b_pt = (back_lx + outward * (run + 30.0), ly, foot_z + 100.0)
        f.seg(f"{tag}_rail", "steel", a, b_pt, 3.0)
        for idx in (0, len(rail_pts) // 2, len(rail_pts) - 1):
            lx, top = rail_pts[idx]
            # the rail line runs from deck+100 at lx=back_lx to foot_z+100 at back_lx+run
            frac = (idx + 0.5) / float(n)
            rail_z = deck + 100.0 - drop * frac
            f.cyl(f"{tag}_railpost", "steel", lx, ly, top + 20.0, rail_z + 2.0, 3.0)
    bump("stairs")


# ------------------------------------------------------------------ the suspended span
def build_bridge(f, tag, plan):
    """Deck slats, bearers, cross beams, edge beams, handrails, hangers and main cables
    between the two lookout inner edges. Heights follow the sagged deck curve."""
    span = plan["span"]
    a_cx, b_cx = -span / 2.0, span / 2.0
    deck_a, deck_b = plan["deck_a"], plan["deck_b"]
    lx_a = a_cx + A_LX / 2.0            # west lookout inner edge
    lx_b = b_cx - B_LX / 2.0            # east lookout inner edge
    inner = lx_b - lx_a

    def deck_top(lx):
        t = (lx - lx_a) / inner
        return deck_a + (deck_b - deck_a) * t - SAG * 4.0 * t * (1.0 - t)

    def cable_z(lx):
        t = (lx - lx_a) / inner
        return deck_a + CABLE_END_H + ((deck_b + CABLE_END_H) - (deck_a + CABLE_END_H)) * t \
            - CABLE_DIP * 4.0 * t * (1.0 - t)

    # deck slats, stepped tops a few cm apart, butted edge to edge with a 3 cm overlap
    n = max(6, int(math.ceil(inner / 48.0)))
    seg = inner / n
    for i in range(n):
        lx = lx_a + (i + 0.5) * seg
        top = deck_top(lx)
        f.box(f"{tag}_slat", "stone", lx, 0.0, top - 9.0, top, seg + 3.0, SLAT_W)
        bump("deck slats")
        for s in (1.0, -1.0):
            f.box(f"{tag}_edgebeam", "granite", lx, s * RAIL_LY, top - 2.0, top + 7.0, seg + 1.0, 16.0)
        if i % 6 == 3:                  # cross beams under the deck, carrying the bearers
            f.box(f"{tag}_crossbeam", "blackmetal", lx, 0.0, top - 40.0, top - 23.0, 18.0, 290.0)
    # pitched bearers under both deck edges, boundary point to boundary point
    for s in (1.0, -1.0):
        for j in range(n):
            lx0, lx1 = lx_a + j * seg, lx_a + (j + 1) * seg
            z0, z1 = deck_top(lx0) - 16.0, deck_top(lx1) - 16.0
            ln = math.hypot(seg, z1 - z0)
            f.box(f"{tag}_bearer", "blackmetal", (lx0 + lx1) / 2.0, s * 100.0, (z0 + z1) / 2.0 - 7.0,
                  (z0 + z1) / 2.0 + 7.0, ln + 8.0, 12.0, yaw=0.0,
                  pitch=-math.degrees(math.atan2(z1 - z0, seg)))
    bump("bearers", 2 * n)
    # handrail posts, top and mid rails following the sag
    npost = max(3, int(round(inner / 210.0)))
    post_pts = []
    for i in range(npost + 1):
        t = i / float(npost)
        lx = lx_a + inner * t
        top = deck_top(lx)
        post_pts.append((lx, top))
        for s in (1.0, -1.0):
            f.cyl(f"{tag}_railpost", "steel", lx, s * RAIL_LY, top - 6.0, top + 106.0, 3.0)
            f.cyl(f"{tag}_railshoe", "blackmetal", lx, s * RAIL_LY, top - 6.0, top + 14.0, 5.0)
            bump("rail posts")
    for s in (1.0, -1.0):
        for dz, lab, r in ((109.0, "rail_top", 3.2), (56.0, "rail_mid", 2.0)):
            for (lx0, top0), (lx1, top1) in zip(post_pts, post_pts[1:]):
                f.seg(f"{tag}_{lab}", "steel", (lx0, s * RAIL_LY, top0 + dz), (lx1, s * RAIL_LY, top1 + dz), r)
            bump("rail spans", len(post_pts) - 1)
    # main cables: tower top -> inner edge -> sagging samples -> inner edge -> tower top, per side
    tower_a_lx = lx_a - 140.0
    tower_b_lx = lx_b + 140.0
    nsamp = 14
    for s in (1.0, -1.0):
        pts = [(tower_a_lx, s * TOWER_LY, deck_a + TOWER_H - 12.0)]
        for i in range(nsamp + 1):
            lx = lx_a + inner * i / nsamp
            pts.append((lx, s * CABLE_LY, cable_z(lx)))
        pts.append((tower_b_lx, s * TOWER_LY, deck_b + TOWER_H - 12.0))
        for p0, p1 in zip(pts, pts[1:]):
            f.seg(f"{tag}_cable", "blackmetal", p0, p1, 3.2)
        bump("cable spans", len(pts) - 1)
    # hangers down to outrigger brackets at the deck edge beams
    nhang = max(3, int(round(inner / 210.0)))
    for i in range(1, nhang):
        lx = lx_a + inner * i / float(nhang)
        top = deck_top(lx)
        cz = cable_z(lx)
        for s in (1.0, -1.0):
            f.cyl(f"{tag}_hanger", "blackmetal", lx, s * CABLE_LY, top - 14.0, cz - 3.0, 1.6)
            f.box(f"{tag}_bracket", "blackmetal", lx, s * 132.0, top - 20.0, top - 12.0, 26.0, 58.0)
            bump("hangers")
    f.light(f"{tag}_light", (lx_a + lx_b) / 2.0, 0.0, deck_top((lx_a + lx_b) / 2.0) + 280.0, 900.0, 1800.0)


def build_site(b, plan, tag, name, tea_name):
    f = Frame(b, plan["x"], plan["y"], plan["yaw"])
    span = plan["span"]
    a_cx, b_cx = -span / 2.0, span / 2.0
    build_lookout(f, tag + "a_", a_cx, A_LX, A_LY, plan["deck_a"], plan["zmin_a"] - FOUND_BELOW,
                  1.0, STAIR_A_LY, "A", name, tea_name)
    build_lookout(f, tag + "b_", b_cx, B_LX, B_LY, plan["deck_b"], plan["zmin_b"] - FOUND_BELOW,
                  -1.0, STAIR_B_LY, "B", name, tea_name)
    build_bridge(f, tag, plan)
    if plan["stair_a"] is not None:
        build_stair(f, tag + "sta_", a_cx - A_LX / 2.0, plan["deck_a"], plan["stair_a"], STAIR_A_LY, -1.0)
    if plan["stair_b"] is not None:
        build_stair(f, tag + "stb_", b_cx + B_LX / 2.0, plan["deck_b"], plan["stair_b"], STAIR_B_LY, 1.0)


# ------------------------------------------------------------------ siting: phase 1, ravine lines
def sample_rect(clear, x, y, yaw, cx_lx, size_lx, size_ly, nx=5, ny=5):
    """Traced ground over a lookout footprint rect; (zs, misses). Water counts as a miss."""
    zs, misses = [], 0
    for i in range(nx):
        lx = cx_lx - size_lx / 2.0 + 80.0 + (size_lx - 160.0) * i / max(1, nx - 1)
        for j in range(ny):
            ly = -size_ly / 2.0 + 80.0 + (size_ly - 160.0) * j / max(1, ny - 1)
            px, py = rel(x, y, yaw, lx, ly)
            z = dry(clear, px, py)
            if z is None:
                misses += 1
            else:
                zs.append(z)
    return zs, misses


def gen_candidates(clear, district):
    """Score candidate bridge lines in one district from traced ground: dry ends, a dipped
    middle, dipped quarters, ends at similar heights. Returns candidate dicts, best first."""
    out = []
    tried = 0
    for block_name in OP.district_blocks(district):
        bx0, bx1, by0, by1 = OP.block(block_name)
        bcx, bcy = (bx0 + bx1) / 2.0, (by0 + by1) / 2.0
        for yaw in HEADINGS:
            for span, alongs in SPANS:
                for along in alongs:
                    for across in ACROSS:
                        # approximate footprint (no stairs yet) must sit in the block interior
                        corners = [rel(bcx, bcy, yaw, along + lx, across + ly)
                                   for lx in (-span / 2.0 - A_LX / 2.0, span / 2.0 + B_LX / 2.0)
                                   for ly in (-LY_HALF, LY_HALF)]
                        if any(not (bx0 + OP.EDGE_KEEP <= px <= bx1 - OP.EDGE_KEEP and
                                    by0 + OP.EDGE_KEEP <= py <= by1 - OP.EDGE_KEEP) for (px, py) in corners):
                            continue
                        cx, cy = rel(bcx, bcy, yaw, along, across)
                        if keepout(cx, cy):
                            continue
                        tried += 1
                        zs = []
                        ok = True
                        for lx in (-span / 2.0, -span / 4.0, 0.0, span / 4.0, span / 2.0):
                            px, py = rel(cx, cy, yaw, lx, 0.0)
                            z = dry(clear, px, py)
                            if z is None:
                                ok = False
                                break
                            zs.append(z)
                        if not ok:
                            continue
                        za, zq1, zmid, zq2, zb = zs
                        depth = min(za, zb) - zmid
                        if depth < DEPTH_FLOOR or abs(za - zb) > END_DIFF_PHASE1:
                            continue
                        if min(za, zb) - max(zq1, zq2) < QUARTER_DIP:
                            continue
                        score = depth - 0.6 * abs(za - zb)
                        out.append({"x": cx, "y": cy, "yaw": yaw, "span": span,
                                    "block": (bx0, bx1, by0, by1),
                                    "label": f"{district} {block_name} yaw{yaw:.0f} span{span:.0f} "
                                             f"off({along:.0f},{across:.0f})",
                                    "depth1": depth, "score": score})
    out.sort(key=lambda c: (-c["score"], c["label"]))
    log(f"{district}: {tried} lines traced, {len(out)} with a ravine (depth >= {DEPTH_FLOOR:.0f} cm); "
        f"best: " + (", ".join(f"{c['label']} depth {c['depth1']:.0f}" for c in out[:3]) or "none"))
    return out


# ------------------------------------------------------------------ siting: phase 2, full evaluation
def stair_plan(clear, x, y, yaw, cx_lx, size_lx, deck, stair_ly, outward, label):
    """Stair geometry at the back of one lookout from traced ground. Returns a plan dict,
    None when the ground already meets the deck (no stair needed), or the string 'skip'
    when the back ground is unusable (caller rejects the site)."""
    back_lx = cx_lx + outward * size_lx / 2.0
    px, py = rel(x, y, yaw, back_lx + outward * 700.0, stair_ly)
    z1 = dry(clear, px, py)
    if z1 is None:
        log(f"skip {label}: no dry ground behind the lookout stair")
        return "skip"
    drop1 = deck - z1
    if drop1 < -30.0:
        log(f"skip {label}: ground behind the lookout rises {-drop1:.0f} cm over the deck")
        return "skip"
    if drop1 < 25.0:
        return None
    if drop1 > STAIR_MAX_DROP:
        log(f"skip {label}: stair drop {drop1:.0f} cm over the 700 cm sample is too much for one flight")
        return "skip"
    n1 = max(2, int(math.ceil(drop1 / STAIR_RISE)))
    px, py = rel(x, y, yaw, back_lx + outward * n1 * STAIR_RUN, stair_ly)
    foot_z = dry(clear, px, py)
    if foot_z is None:
        log(f"skip {label}: no dry ground at the stair foot")
        return "skip"
    drop = deck - foot_z
    if drop < 20.0:
        return None
    if drop > STAIR_MAX_DROP + 120.0:
        log(f"skip {label}: stair drop at the foot is {drop:.0f} cm, too much for one flight")
        return "skip"
    n = max(2, int(math.ceil(drop / STAIR_RISE)))
    return {"n": n, "run": n * STAIR_RUN, "foot_z": foot_z}


def evaluate(clear, cand, centres, min_depth):
    """Full site test for one candidate line. Returns a plan dict, or None (skip logged)."""
    x, y, yaw, span = cand["x"], cand["y"], cand["yaw"], cand["span"]
    label = cand["label"]
    bx0, bx1, by0, by1 = cand["block"]
    for (cx0, cy0, cname) in centres:
        if math.hypot(x - cx0, y - cy0) < MIN_SPACING:
            log(f"skip {label} at ({x:.0f}, {y:.0f}): within {MIN_SPACING:.0f} cm of {cname}")
            return None
    a_cx, b_cx = -span / 2.0, span / 2.0
    za, miss = sample_rect(clear, x, y, yaw, a_cx, A_LX, A_LY)
    zb, miss_b = sample_rect(clear, x, y, yaw, b_cx, B_LX, B_LY)
    miss += miss_b
    if miss:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): {miss}/50 lookout samples water or no ground")
        return None
    if max(za) - min(za) > RANGE_MAX or max(zb) - min(zb) > RANGE_MAX:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): lookout ground varies "
            f"{max(za) - min(za):.0f}/{max(zb) - min(zb):.0f} cm (max {RANGE_MAX:.0f})")
        return None
    deck_a, deck_b = max(za) + DECK_ABOVE_MAX, max(zb) + DECK_ABOVE_MAX
    if abs(deck_a - deck_b) > DECK_DIFF_MAX:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): lookout decks differ by "
            f"{abs(deck_a - deck_b):.0f} cm (max {DECK_DIFF_MAX:.0f})")
        return None
    lx_a, lx_b = a_cx + A_LX / 2.0, b_cx - B_LX / 2.0
    inner = lx_b - lx_a

    def deck_top(lx):
        t = (lx - lx_a) / inner
        return deck_a + (deck_b - deck_a) * t - SAG * 4.0 * t * (1.0 - t)

    # the ravine, traced under the deck line itself
    gz_mid = None
    for i in range(9):
        lx = lx_a + inner * i / 8.0
        px, py = rel(x, y, yaw, lx, 0.0)
        gz = dry(clear, px, py)
        if gz is None:
            log(f"skip {label} at ({x:.0f}, {y:.0f}): water or no ground under the span at lx {lx:.0f}")
            return None
        if i == 4:
            gz_mid = gz
        # interior samples only: at the two thresholds the deck meets its own lookout bank
        if 0 < i < 8 and deck_top(lx) - gz < UNDER_DECK_MIN:
            log(f"skip {label} at ({x:.0f}, {y:.0f}): ground only {deck_top(lx) - gz:.0f} cm under "
                f"the deck at lx {lx:.0f} (need {UNDER_DECK_MIN:.0f})")
            return None
    depth = min(deck_a, deck_b) - gz_mid
    if depth < min_depth:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): ravine depth {depth:.0f} cm under the decks "
            f"(need {min_depth:.0f})")
        return None
    stair_a = stair_plan(clear, x, y, yaw, a_cx, A_LX, deck_a, STAIR_A_LY, -1.0, label + " west stair")
    if stair_a == "skip":
        return None
    stair_b = stair_plan(clear, x, y, yaw, b_cx, B_LX, deck_b, STAIR_B_LY, 1.0, label + " east stair")
    if stair_b == "skip":
        return None
    # exact footprint, stairs included, must sit inside the block interior and out of the keep-out
    lx0 = a_cx - A_LX / 2.0 - (stair_a["run"] + 190.0 if stair_a else 0.0)
    lx1 = b_cx + B_LX / 2.0 + (stair_b["run"] + 190.0 if stair_b else 0.0)
    corners = [rel(x, y, yaw, lx, ly) for lx in (lx0, lx1) for ly in (-LY_HALF, LY_HALF)]
    for (px, py) in corners + [(x, y)]:
        if keepout(px, py):
            log(f"skip {label} at ({x:.0f}, {y:.0f}): footprint touches the River Walk keep-out")
            return None
        if not (bx0 + OP.EDGE_KEEP <= px <= bx1 - OP.EDGE_KEEP and
                by0 + OP.EDGE_KEEP <= py <= by1 - OP.EDGE_KEEP):
            log(f"skip {label} at ({x:.0f}, {y:.0f}): footprint (with stairs) leaves the block interior")
            return None
    wxs = [p[0] for p in corners]
    wys = [p[1] for p in corners]
    z0 = min(min(za), min(zb)) - FOUND_BELOW - 50.0
    if stair_a:
        z0 = min(z0, stair_a["foot_z"] - 100.0)
    if stair_b:
        z0 = min(z0, stair_b["foot_z"] - 100.0)
    z1 = max(deck_a, deck_b) + TOWER_H + 60.0
    box = (min(wxs), max(wxs), min(wys), max(wys), z0, z1)
    if not clear.is_clear(*box, 50.0, what=f"{label} canyon bridge"):
        return None
    return {"x": x, "y": y, "yaw": yaw, "span": span, "label": label,
            "deck_a": deck_a, "deck_b": deck_b, "zmin_a": min(za), "zmin_b": min(zb),
            "stair_a": stair_a, "stair_b": stair_b, "depth": depth, "box": box}


def try_build(clear, main_batch, plan, built_idx):
    """Build one evaluated bridge into a throwaway Batch; merge and claim only on success."""
    tag = f"b{built_idx:02d}_"
    name = NAMES[built_idx % len(NAMES)]
    tea_name = TEA_NAMES[built_idx % len(TEA_NAMES)]
    local = Batch()
    snap = dict(COUNT)
    try:
        build_site(local, plan, tag, name, tea_name)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"bridge {name} FAILED during build, nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return False
    clear.claim(*plan["box"])
    main_batch.merge(local)
    bump("bridges")
    log(f"built {name} with {tea_name} at ({plan['x']:.0f}, {plan['y']:.0f}) yaw {plan['yaw']:.0f} "
        f"({plan['label']}; ravine {plan['depth']:.0f} cm deep, decks {plan['deck_a']:.0f}/{plan['deck_b']:.0f})")
    return True


# ------------------------------------------------------------------ run
def destroy_own():
    n = 0
    for a in list(ea.get_all_level_actors()):
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            n += 1
    log(f"destroyed {n} existing {P}* actors from earlier runs (own prefix only)")
    bump("destroyed", n)


def run():
    load_materials()            # before anything is destroyed: a missing asset stops the run
    destroy_own()
    clear = CC.Clearance(own_prefix=P, log=log)

    main_batch = Batch()
    centres = []
    all_cands = []
    built = 0

    def attempt(cand, min_depth):
        nonlocal built
        plan = evaluate(clear, cand, centres, min_depth)
        if plan is None:
            return False
        tag_idx = len(centres)
        if try_build(clear, main_batch, plan, tag_idx):
            centres.append((plan["x"], plan["y"], NAMES[tag_idx % len(NAMES)]))
            built += 1
            return True
        return False

    for district in DISTRICT_ORDER:
        if built >= MAXB:
            break
        cands = gen_candidates(clear, district)
        all_cands.extend(cands)
        for cand in cands:
            if built >= MAXB:
                break
            attempt(cand, DEPTH_MIN)

    if built < MAXB:
        # relaxed pass at the depth floor: every line again (a line's traced depth under the
        # decks can differ from its phase-1 centreline depth, so none is excluded by phase 1)
        log(f"relaxed pass: retrying {len(all_cands)} lines at the {DEPTH_FLOOR:.0f} cm depth floor")
        for cand in all_cands:
            if built >= MAXB:
                break
            attempt(cand, DEPTH_FLOOR)

    main_batch.flush()
    log(f"done: {built} canyon bridge(s) of {MAXB} wanted; {COUNT}")
    log(f"clearance skipped {clear.skipped} spot(s) in total")
    if not built:
        log("WARNING: no ravine line in the inland-hill blocks passed every check this run; nothing was built")


try:
    run()
except Exception:  # noqa: BLE001
    log("ERROR")
    log(traceback.format_exc())
with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print("PAR_CANYON_BRIDGES DONE")
