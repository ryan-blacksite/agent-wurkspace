"""836 par_lagoon_pavilions (label prefix plgpx_, folder City/Paradise/LagoonPavilions).

SWARM.md job table, row 836, word for word:
"| 836 | `par_lagoon_pavilions` | Lagoon pavilions over the water: white pavilions on stilts with daybeds,
linked by walkways to the shore | `plgpx_` | `City/Paradise/LagoonPavilions` |  | open |"

Governing section (SWARM.md, "Passes on 752-789 and paradise layer 8 (797-837, Dec 13)", the part that
binds 818-837): add-only hangouts, own prefix and folder, `city_clear.Clearance` before every piece,
stand on `clear.ground(x, y)`, skip and log where that finds nothing, invented names, no people, no real
brands, no browns on furniture, never Ryan's tower, clear of every earlier job's pieces. Anything in
the bay stays clear of every boat lane. Every RULES.md pass holds (bug pass, cleanup pass, photoreal
bar, cross-check by another AI family). No final pass.

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of places to
hang out like clubs, bars, pubs, lounges rooftop views (like Athens!) ... all loaded with places to
hang out and enjoy the ambiance of that place while talking to others. This is a virtual world!"

What it builds and where (found at run time, nothing guessed in advance): up to three lagoon pavilion
groups on stilts over calm bay water, each tied to a shore by a plank walkway. One group is a flat spine
walkway (2.4 m wide, planked, railed, on pile bents) from an inclined root ramp landing on the traced
dry shore, with three white open pavilions off it: a front pavilion (7 m x 12 m deck) at the spine end
and one side pavilion (8 m x 6 m deck) on each side, joined to the spine by short cross walkways. Each
pavilion: white corner posts with steel shoes, a flat white roof slab on rafters over a dark shadow
band, glass wind screens on the water faces, steel rails elsewhere with a gap at its entry, two
daybeds with cushions, bolsters, throws and pillows facing the water, a stone side table with a glass,
pendant lamps under the roof, a coping-ringed planter with a real shrub, a lantern post, and a steel
ladder down into the water off its front edge. Piles run from every deck and walkway down past the
waterline to the traced bed (the par_lagoon_villas recipe: bed traces start just under the water and
ignore the water sheets; a shallow or missing trace falls back to deep piles, clamped). A lit sign
arch across the spine near the shore carries the group's invented name on both faces, and a festoon
strand crosses the front pavilion's glass. Deck top is 120 cm over the bay water (WZ -3750,
tower_city_bay.WZ), the same fixed over-water level as par_lagoon_villas; walkway and landing heights
come from traces at run time.

The three groups, each with its own along-shore offset search (300 cm steps) and shore-gap search:
  A "TERN SHOAL"    off the north bank of water B (shore face y 6500, yaw 90), preferred centre
                    (-800, 8850), west of par_overwater_dining B and south of par_lagoon_villas;
  B "GANNET SHOAL"  off the NW bank (shore face x -2500, yaw 0), preferred centre (-150, 22200),
                    north of par_floating_spas' Maren Cove deck and south of the north pad slab;
  C "MERLIN SHOAL"  off the north pad's south face (y 24000, yaw -90), preferred centre (7800, 21650),
                    east of par_floating_spas' Northlight deck and west of the port search box.
A candidate is refused (and logged) when: any of nine water samples does not trace bay water at
WZ +-80 cm; the traced bed at the centre stands over the water; any landing sample is not dry shore
level enough (spread over 60 cm) or its drop from deck level is outside -40..180 cm; any probe point
is in the River Walk keep-out (rw_keepout.py) or the ship-channel lane (city_ocean.py heading 40 deg,
half width 12 + falloff 10 deg from 400 m out, as par_floating_spas.py checks it); the deck or
walkway box touches a neighbouring job's exclusion rectangle; or any clearance box fails under
city_clear.Clearance (allow_water=True, as every over-water bay job from 29 on does, so the coarse
bay-water plan rectangles do not block but every real obstacle does): the whole-group deck box with
the usual 50 cm margin, the root-ramp box over the water at margin 0, and the landing plate box at
plate height with margin 0. The landing plate rests on the shore structure itself, so a blocker
naming that structure (wall, deck, slab, coping, paving, steps) is the support, not an obstacle;
posts, rails and furniture in the plate are refused and the along-shore search moves on. All three
boxes are checked first and claimed together after the group is built into its own batch (the
fix-job lesson: a claim made before a later check can block the job's own next piece). As on the bay
piers and par_floating_spas' gangways, the existing shore railing may still cross the ramp head where
it lands; this script touches nothing existing, so the PC opens a gate there if needed. A group with
no passing candidate is logged and skipped, and the run ends cleanly.

Helpers read and reused: city_clear.py (Clearance for every box; allow_water=True as above),
rw_keepout.py (rw_keepout on every candidate point), and the builders of par_lagoon_villas.py
(Batch/Frame instancing, deck planks, pile bents, glass screens, lantern posts, planters, festoon
strands, TextRender signs, shadowless lights, seabed traces) and par_floating_spas.py (bay siting:
water/shore/bed traces, ship lane, exclusion rectangles, check-then-claim-together). Every material
and mesh path reused was checked under unreal/Content/ on this branch before anything was destroyed;
new assets: none (existing materials and the project's real shrub mesh only, with a built fallback if
that mesh is missing at run time).

Safety: the ONLY actors ever destroyed are plgpx_* from a previous run of this script (destroyed
after every material/mesh is loaded, so a missing asset leaves the old build intact). Nothing
existing is moved, rotated, rescaled, re-materialled, hidden or deleted; nothing is hidden by this
job. No people, no real brands, no browns (weathered grey deck planks, white render, grey stone,
brushed and dark steel, cream and navy fabric only).

Run in the live editor (PC session only):  py "Scripts/par_lagoon_pavilions.py"
Log: par_lagoon_pavilions.txt next to this script. Never saves. Safe to re-run (destroys only
plgpx_* first). Units are cm, z is up.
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
import rw_keepout as RWK  # noqa: E402 -- import-safe: only defines the keep-out helper

P = "plgpx_"
FOLDER = "City/Paradise/LagoonPavilions"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
PL = "/Game/City/Plazas/"
# Existing materials only, first choice first (each path checked under unreal/Content/ on this branch).
# A key with no loadable path stops the run before anything is destroyed (RULES checklist item 8).
MATS = {
    "deck": ["/Game/Bay/MI_Bay_Boardwalk"],
    "deck_edge": ["/Game/Bay/M_Bay_Steel", LX + "M_Lifex_BrushedSteel"],
    "pile": ["/Game/Bay/M_Bay_ShipHull"],
    "steel": [LX + "M_Lifex_BrushedSteel", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "black": ["/Game/Materials/Exterior/M_Ext_Black", LX + "M_Lifex_Black"],
    "white": ["/Game/Bay/M_Bay_BoatWhite", PL + "M_PLZ_White"],
    "stone": [PL + "M_PLZ_Stone", SF + "MI_SF_Stone"],
    "coping": [PL + "M_PLZ_White"],
    "soil": [PL + "M_PLZ_Soil"],
    "glass": ["/Game/Bay/MI_Bay_GlassTeal", SF + "MI_SF_Glass"],
    "fabric": [LX + "M_Lifex_UmbCream"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "leaf": [LX + "M_Lifex_LeafA", LX + "M_Lifex_LeafB"],
    "bulb": [LX + "M_Lifex_BulbWarm", "/Game/City/Signage/M_SGN_GlowWarm"],
    "glow": ["/Game/City/Signage/M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "wire": [LX + "M_Lifex_Wire", LX + "M_Lifex_Black"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"   # the emissive copy of the engine text material (job 18)
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

WZ = -3750.0              # bay water surface (tower_city_bay.WZ)
DECK_Z = WZ + 120.0       # pavilion / walkway deck top: 1.2 m over the water
MARGIN = 50.0

# Group layout in the site frame (+lx offshore, +ly left along the shore, z up from DECK_Z):
SPINE_LX0, SPINE_LX1 = -1500.0, 900.0     # flat spine walkway (240 wide)
WALK_W = 240.0
FRONT = (900.0, 1600.0, -600.0, 600.0)          # front pavilion deck (lx0, lx1, ly0, ly1)
SIDE_LX = (-500.0, 300.0)                       # side pavilion decks: lx range, ly 500..1100 / -1100..-500
REAR_LX = -1700.0                               # gap datum: the shore face sits at REAR_LX - gap (the ramp top meets the spine at SPINE_LX0)
BOX_LX = (-1750.0, 1750.0)                      # whole-group clearance box
BOX_LY = (-1200.0, 1200.0)
CHECK_TOP = DECK_Z + 520.0                      # clearance top over the water (roof finials are tallest)

# Three groups: name, preferred centre, yaw (+lx faces the water), offshore unit, along axis,
# along-shore centre limits (keeping the group inside its shore stretch).
SITES = (
    ("north bank west cove", "TERN SHOAL", -800.0, 8850.0, 90.0, (0.0, 1.0), "x", (-1300.0, -300.0)),
    ("NW bank north cove", "GANNET SHOAL", -150.0, 22200.0, 0.0, (1.0, 0.0), "y", (21400.0, 23000.0)),
    ("north pad south cove", "MERLIN SHOAL", 7800.0, 21650.0, -90.0, (0.0, -1.0), "x", (7400.0, 8200.0)),
)
ALONG_SEQ = (0.0, 300.0, -300.0, 600.0, -600.0, 900.0, -900.0, 1200.0, -1200.0, 1500.0, -1500.0)
GAP_SEQ = (650.0, 350.0, 950.0, 1250.0)         # shore face to the group's rear edge (REAR_LX)
MIN_SPACING = 4500.0                            # centre-to-centre between this run's groups

# Keep-outs other jobs own (rect x0, x1, y0, y1, cm), from par_lagoon_villas.py / par_floating_spas.py:
# the deck and over-water walkway boxes must not touch them (the landing plate on the shore itself is
# checked separately). Rectangles are the neighbouring jobs' own siting rectangles, widened where
# their scripts widen them; the last four are par_floating_spas' built decks plus their gangways.
EXCL = (
    ("city_marina (job 29)", 6400.0, 17600.0, 5500.0, 12100.0),
    ("port_entry search (job 61)", 9000.0, 25000.0, 11000.0, 33000.0),
    ("par_island_clubs A", 12500.0, 18500.0, -8000.0, -3000.0),
    ("par_island_clubs B/C", 16000.0, 25500.0, -5000.0, 7000.0),
    ("par_party_barges", 18500.0, 24000.0, -9000.0, 7000.0),
    ("par_overwater_dining A", 24000.0, 27000.0, 21000.0, 24000.0),
    ("par_overwater_dining B", 1500.0, 3500.0, 8000.0, 11000.0),
    ("par_lagoon_villas lagoon", -1200.0, 5200.0, 10800.0, 17200.0),
    ("par_floating_cinema field", 10500.0, 17500.0, -3500.0, 3500.0),
    ("par_sunset_piers north", 19500.0, 24100.0, 7300.0, 9100.0),
    ("par_sunset_piers south", 19500.0, 24100.0, -6400.0, -4600.0),
    ("water taxi north", 6300.0, 9300.0, 14500.0, 17500.0),
    ("water taxi bayfront", 6700.0, 9700.0, -9100.0, -6100.0),
    ("water taxi harbour", 7100.0, 10100.0, 3100.0, 6100.0),
    ("bay pier 1", 6300.0, 10900.0, 1200.0, 2200.0),
    ("bay pier 2", 6300.0, 10200.0, -4800.0, -3800.0),
    ("swim platform west 1", 7400.0, 8800.0, -7600.0, -5800.0),
    ("swim platform west 2", 7400.0, 8800.0, -3400.0, -1600.0),
    ("swim platform west 3", 7400.0, 8800.0, 800.0, 2600.0),
    ("swim platform south 1", 8800.0, 10500.0, -8100.0, -6800.0),
    ("swim platform south 2", 13700.0, 15400.0, -8100.0, -6800.0),
    ("swim platform south 3", 18600.0, 20300.0, -8100.0, -6800.0),
    ("boat spot 13000,3500", 11500.0, 14500.0, 2000.0, 5000.0),
    ("boat spot 16500,-2500", 15000.0, 18000.0, -4000.0, -1000.0),
    ("boat spot 19000,11000", 17500.0, 20500.0, 9500.0, 12500.0),
    ("east pad slab (job 43)", 24000.0, 40000.0, -10000.0, 12000.0),
    ("north pad slab (job 46)", -4000.0, 9000.0, 24000.0, 40000.0),
    ("far-shore peninsula E", 22900.0, 41100.0, -11100.0, 13100.0),
    # (par_lagoon_villas' far-shore N rectangle is not reused: it would refuse GANNET SHOAL's whole
    # shore stretch against the north pad slab rectangle above, and the traced-water probes at every
    # deck corner are the real guard against coast terrain there.)
    ("par_floating_spas Maren deck+gangway", -2500.0, 0.0, 18400.0, 20600.0),
    ("par_floating_spas Alder deck+gangway", 4100.0, 6300.0, 6500.0, 9000.0),
    ("par_floating_spas Caldera deck+gangway", 6500.0, 9000.0, 3200.0, 5400.0),
    ("par_floating_spas Northlight deck+gangway", 4100.0, 6300.0, 21500.0, 24000.0),
)

# city_ocean.py's ship channel (cited, not imported: that script builds on import).
HC, HW, HF, R0 = 40.0, 12.0, 10.0, 40000.0

# A traced point is a buildable shore only if its actor label names ground and nothing else
# (as par_floating_spas.py reads landing ground; the landing plate rests on it).
GROUND_WORDS = ("deck", "paving", "pave", "paver", "sand", "beach", "lawn", "court", "plinth", "pad",
                "lot", "ground", "landscape", "terrain", "walk", "plaza", "floor", "slab",
                "boardwalk", "stone", "marble", "inlay", "coping", "asph", "road", "street")
BLOCK_WORDS = ("water", "roof", "podium", "glass", "umb", "cabana", "canopy", "pergola", "pavilion",
               "gazebo", "wall", "rail", "sign", "house", "gar_slab", "rt_deck", "htl_", "villa_body",
               "villa_core", "bc_house", "sofa", "chair", "lounger", "daybed", "table", "bench",
               "fire", "fountain", "lamp", "stool", "dj_", "curtain", "cushion", "pillow", "towel",
               "palm", "frond", "tree", "leaf", "shrub", "hedge", "bush", "flower", "topiary", "planter",
               "bar_counter", "bar_top", "bar_back", "counter", "tub", "slide", "flume", "river",
               "lagoon_water", "pool_water", "post", "bollard", "boat", "hull")

# The landing plate sits on the shore structure itself: a clearance blocker naming that structure is
# the support, not an obstacle. Anything else standing in the plate (posts, rails, furniture) refuses
# the candidate. "wall" is support here only at plate height on the traced shore surface.
SUPPORT_WORDS = ("wall", "deck", "slab", "coping", "pave", "paving", "steps", "walk", "asph", "road",
                 "street", "stone", "plinth")
HARD_BLOCK_WORDS = ("post", "rail", "tree", "palm", "bush", "shrub", "hedge", "lamp", "sign", "bench",
                    "table", "chair", "lounger", "daybed", "umbrella", "cabana", "house", "tower",
                    "villa", "hotel", "boat", "hull", "planter", "bollard", "water")

LOG = []
COUNT = {}
M = {}
REAL_SHRUB = [False]
_world = [None]
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

WARM_TEXT = unreal.Color(r=255, g=238, b=210, a=255)


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


# ------------------------------------------------------------------ loading (before any destroy)
def load_materials():
    """Existing materials only, first choice first. A key with nothing loadable stops the run
    before anything is destroyed (RULES checklist item 8)."""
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
    for path in (CUBE, CYL, SPHERE):
        if unreal.load_asset(path) is None:
            raise RuntimeError(f"missing engine mesh (should be on main): {path}")
    log(f"materials: {len(M)} existing assets loaded, none created")


def load_meshes():
    """The real shrub mesh when it exists (checked on disk on this branch); a missing mesh is logged
    and the planter builder falls back to a built shrub, so it only loses its upgrade."""
    REAL_SHRUB[0] = eal.does_asset_exist(SHRUB)
    if not REAL_SHRUB[0]:
        log(f"  note: shrub mesh missing ({SHRUB}): built shrubs used instead")
    else:
        log(f"real meshes: shrub loaded ({SHRUB})")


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
    sm = unreal.load_asset(mesh) if isinstance(mesh, str) else mesh
    if sm is None:
        raise RuntimeError(f"mesh for {label} did not load")
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below is still cleaned up on the next run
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
    if mat is not None:      # None keeps the mesh's own slot materials (the real shrub mesh)
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM
    try:
        slot_mats = comp.get_materials()          # Map Check: ISM use flagged on each base material
    except Exception:  # noqa: BLE001
        slot_mats = [mat] if mat is not None else []
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    for slot_mat in slot_mats:
        base = slot_mat.get_base_material() if slot_mat is not None and hasattr(slot_mat, "get_base_material") else None
        if base is None or base.get_path_name() in _flagged:
            continue
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("bulb", "wire", "led", "glow", "glass")


class Batch:
    """Queues instances by (part label, mesh, material key), plus its text signs and lights.
    flush() makes one ISM actor per queue. A group builds into its own Batch, merged only if it
    succeeds, so a failed group drops cleanly."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []
        self.warned = 0

    def _put(self, label, mesh, mk, t):
        if mk is None:       # a real kit mesh keeps its own slot materials
            mk = "-"
        elif mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        """A box centred on x, y, z with sizes sx, sy, sz (cm)."""
        if min(sx, sy, sz) < 0.5:
            if self.warned < 20:
                log(f"WARNING: degenerate box {label} at ({x:.0f},{y:.0f},{z:.0f}) "
                    f"{sx:.1f}x{sy:.1f}x{sz:.1f}, skipped")
            self.warned += 1
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, z0, z1, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder from z0 to z1 (its axis along local z before the turn)."""
        h = abs(z1 - z0)
        if h < 0.5 or r < 0.5:
            return
        self._put(label, CYL, mk, xform(x, y, (z0 + z1) / 2.0, yaw, pitch, roll, r / 50.0, r / 50.0, h / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.5:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, mesh, mk, x, y, z, yaw=0.0, s=1.0):
        """One instance of a real kit mesh (its own size/pivot, uniform scale about that pivot)."""
        if s < 0.01:
            return
        self._put(label, mesh, mk, xform(x, y, z, yaw, 0.0, 0.0, s, s, s))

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
        used = set()
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not label.startswith(NO_SHADOW)
            mname = mesh.rsplit("/", 1)[-1] if isinstance(mesh, str) else label
            base = f"{label}_{mname}" if mk == "-" else f"{label}_{mk}_{mname}"
            lab, k = base, 2
            while lab in used:
                lab = f"{base}_{k}"
                k += 1
            used.add(lab)
            ism_actor(lab, mesh, None if mk == "-" else M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []
        return n


_USED_LABELS = set()


def uniq(label):
    """A label that is unique in the run (a re-run destroys all plgpx_ actors first, so per-run is enough)."""
    n, k = label, 2
    while n in _USED_LABELS:
        n = f"{label}_{k}"
        k += 1
    _USED_LABELS.add(n)
    return n


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (its outward normal)."""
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
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    try:
        if eal.does_asset_exist(TEXT_MAT):
            c.set_editor_property("text_material", unreal.load_asset(TEXT_MAT))
    except Exception as e:  # noqa: BLE001
        log(f"  text material not set for {label}: {e}")
    a.set_actor_label(P + uniq(label))
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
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


class Frame:
    """A local frame: lx forward (+lx toward the water), ly left, z up from oz; yaw is the heading.
    Parts take centre heights (lz) unless named z0/z1."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw
        r = math.radians(yaw)
        self.c, self.s = math.cos(r), math.sin(r)

    def world(self, lx, ly):
        return self.ox + self.c * lx - self.s * ly, self.oy + self.s * lx + self.c * ly

    def aabb(self, lx0, lx1, ly0, ly1):
        """Axis-aligned world box (x0, x1, y0, y1) of a local rectangle."""
        pts = [self.world(lx, ly) for lx in (lx0, lx1) for ly in (ly0, ly1)]
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        return min(xs), max(xs), min(ys), max(ys)

    def sub(self, lx, ly, yaw=0.0, dz=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + dz, self.yaw + yaw)

    def box(self, key, mk, lx, ly, lz, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(key, mk, x, y, self.oz + lz, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def slab(self, key, mk, lx0, lx1, ly0, ly1, z0, z1):
        self.box(key, mk, (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0, (z0 + z1) / 2.0,
                 abs(lx1 - lx0), abs(ly1 - ly0), abs(z1 - z0))

    def cyl(self, key, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cyl(key, mk, x, y, self.oz + z0, self.oz + z1, r)

    def ell(self, key, mk, lx, ly, lz, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(key, mk, x, y, self.oz + lz, rx, ry, rz, self.yaw + yaw)

    def rod(self, key, mk, a, c, w, h=None):
        """A straight bar of square section w (x h) from local point a to b (each (lx, ly, lz))."""
        h = w if h is None else h
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
        self.box(key, mk, (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
                 ln, w, h, yaw, pitch)

    def mesh(self, key, sm, mk, lx, ly, lz, yaw=0.0, s=1.0):
        """A real kit mesh at a local spot: lz is the height of its pivot."""
        x, y = self.world(lx, ly)
        self.b.mesh(key, sm, mk, x, y, self.oz + lz, self.yaw + yaw, s)

    def text(self, label, words, lx, ly, lz, normal_deg, size, color):
        """Text at a local spot facing normal_deg from the frame's forward (+lx is 0, toward shore -lx is 180).
        color is an unreal.Color; the batch queue carries an (r, g, b) tuple."""
        x, y = self.world(lx, ly)
        self.b.text(label, words, x, y, self.oz + lz, self.yaw + normal_deg, size, (color.r, color.g, color.b))

    def light(self, label, lx, ly, lz, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + lz, intensity, radius, rgb)


# ------------------------------------------------------------------ traces and keep-outs
def _hit_actor(t):
    if len(t) > 9 and isinstance(t[9], unreal.Actor):
        return t[9]
    return next((v for v in t if isinstance(v, unreal.Actor)), None)


def trace_point(x, y, z_top=60000.0):
    """(z, actor label) of the first hit straight down at (x, y), past HLOD stand-ins, or
    (None, '') on no hit. Used only to judge water and shore hits before anything is built."""
    ignore = []
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(_world[0], unreal.Vector(x, y, z_top),
                                                   unreal.Vector(x, y, -20000.0),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                                   True, ignore, unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None, ""
        t = h.to_tuple()
        if not t[0]:
            return None, ""
        actor = _hit_actor(t)
        if actor is not None and ("HLOD" in actor.get_actor_label()
                                  or "HLOD" in actor.get_class().get_name()):
            ignore.append(actor)
            continue
        if actor is not None and actor.get_class().get_name().startswith("Landscape"):
            return t[5].z, "landscape"
        return t[5].z, (actor.get_actor_label() if actor is not None else "")
    return None, ""


def floor_z(x, y, water_z):
    """Traced bed just below the water surface (the trace starts under the water, so the water
    sheet itself is never the hit). None on no hit. (par_lagoon_villas' seabed recipe.)"""
    r = unreal.SystemLibrary.line_trace_single(
        _world[0], unreal.Vector(x, y, water_z - 5.0), unreal.Vector(x, y, -20000.0),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
    h = CC.hit_of(r)
    if h is None:
        return None
    t = h.to_tuple()
    if not t[0]:
        return None
    return t[5].z


def is_shore(label):
    """True when a traced hit names a shore the landing plate may rest on (never water/furniture)."""
    if label == "landscape":
        return True
    low = label.lower()
    if any(w in low for w in BLOCK_WORDS):
        return False
    return any(w in low for w in GROUND_WORDS)


def keepout(x, y):
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception:  # noqa: BLE001
        return False


def in_shipping_lane(x, y):
    """city_ocean.py's channel: heading 40 deg, half width 12 deg + 10 deg falloff, from 400 m out."""
    if math.hypot(x, y) < R0:
        return False
    d = abs((math.degrees(math.atan2(y, x)) - HC + 180.0) % 360.0 - 180.0)
    return d <= HW + HF


def rects_overlap(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]


def landing_blocked(clear, land_box, landing_z):
    """Why the landing plate spot is blocked, or None. A blocker naming the shore structure the
    plate rests on (wall, deck, slab, coping, paving) is the support, not an obstacle; posts,
    rails and furniture in the plate refuse the candidate (logged by the caller)."""
    why = clear.blocked_by(*land_box, landing_z - 6.0, landing_z + 16.0, margin=0.0)
    if why is None:
        return None
    low = why.lower()
    if any(w in low for w in SUPPORT_WORDS) and not any(w in low for w in HARD_BLOCK_WORDS):
        return None
    return why


# ------------------------------------------------------------------ small parts (site frame, z from DECK_Z)
def lantern_post(f, lx, ly, h=205.0):
    g = f.sub(lx, ly)
    g.cyl("lamp_base", "black", 0.0, 0.0, 0.0, 2.5, 12.0)
    g.cyl("lamp_post", "black", 0.0, 0.0, 2.5, h, 2.6)
    g.cyl("lamp_collar", "steel", 0.0, 0.0, h - 6.0, h - 2.0, 4.0)
    g.cyl("glass_lamp", "bulb", 0.0, 0.0, h, h + 16.0, 5.5)
    for rx, ry in ((5.5, 0.0), (-5.5, 0.0), (0.0, 5.5), (0.0, -5.5)):
        g.box("lamp_rib", "black", rx, ry, h + 8.0, 1.1, 1.1, 16.0)
    g.cyl("lamp_cap", "black", 0.0, 0.0, h + 16.0, h + 17.5, 5.0)
    bump("lantern_posts")


def strand(f, a, c, top=252.0):
    """A festoon strand between two local points a and c (each (lx, ly)) sagging from height top."""
    ax, ay = f.world(*a)
    bx, by = f.world(*c)
    span = math.hypot(bx - ax, by - ay)
    sag = min(0.045 * span, 34.0)
    n = 12
    pts = []
    for j in range(n + 1):
        t = j / float(n)
        pts.append((ax + (bx - ax) * t, ay + (by - ay) * t, f.oz + top - sag * 4.0 * t * (1.0 - t)))
    f0 = Frame(f.b, 0.0, 0.0, 0.0)
    for j in range(n):
        (x0, y0, z0), (x1, y1, z1) = pts[j], pts[j + 1]
        f0.rod("wire", "wire", (x0, y0, z0), (x1, y1, z1), 0.7)
        if 0 < j < n:
            x, y, z = pts[j]
            f.b.ell("bulb", "bulb", x, y, z - 5.0, 3.0, 3.0, 4.2)
            f.b.cyl("bulb_socket", "black", x, y, z - 2.0, z + 0.6, 1.2)
            bump("string_bulbs")


def planter(f, lx, ly, r=42.0, tag=""):
    """A round stone planter with soil set below the rim and a real shrub on the soil."""
    g = f.sub(lx, ly)
    g.cyl("planter_pot", "stone", 0.0, 0.0, 0.0, 52.0, r)
    g.cyl("planter_rim", "coping", 0.0, 0.0, 52.0, 57.0, r + 2.0)
    g.cyl("planter_soil", "soil", 0.0, 0.0, 40.0, 46.0, r - 6.0)
    if REAL_SHRUB[0]:
        g.mesh("shrub", SHRUB, None, 0.0, 0.0, 46.0,
               yaw=float(sum(ord(ch) for ch in tag) % 360), s=0.42)
        bump("kit_shrub")
    else:
        g.ell("leaf_shrub", "leaf", 0.0, 0.0, 66.0, 19.0, 19.0, 21.0)
        g.ell("leaf_shrub", "leaf", -14.0, 8.0, 58.0, 13.0, 13.0, 14.0)
        g.ell("leaf_shrub", "leaf", 13.0, -9.0, 60.0, 12.0, 12.0, 13.0)
    bump("planters")


def daybed(f, lx, ly, face_yaw=0.0):
    """A daybed facing local +x of its subframe: steel frame, cream cushion, raised head cushion,
    navy bolster, throw and pillow. 200 long x 110 wide, cushion top 42 over the deck."""
    g = f.sub(lx, ly, face_yaw)
    for sx in (-85.0, 85.0):
        for sy in (-45.0, 45.0):
            g.box("daybed_leg", "steel", sx, sy, 11.0, 6.0, 6.0, 22.0)
    g.box("daybed_frame", "steel", 0.0, 0.0, 24.5, 196.0, 106.0, 5.0)
    g.box("daybed_pad", "fabric", 0.0, 0.0, 34.5, 190.0, 100.0, 15.0)
    g.box("daybed_head", "fabric", -68.0, 0.0, 62.0, 14.0, 96.0, 52.0, pitch=-18.0)
    g.ell("daybed_bolster", "fabric_navy", -48.0, 0.0, 54.0, 11.0, 42.0, 11.0)
    g.box("daybed_throw", "fabric_navy", 38.0, 0.0, 43.5, 84.0, 102.0, 3.0)
    g.box("daybed_pillow", "fabric", -30.0, 0.0, 49.0, 36.0, 54.0, 13.0, yaw=6.0)
    bump("daybeds")


def side_table(f, lx, ly):
    g = f.sub(lx, ly)
    g.cyl("side_top", "stone", 0.0, 0.0, 44.0, 47.0, 24.0)
    g.cyl("side_stem", "steel", 0.0, 0.0, 2.0, 44.0, 2.6)
    g.cyl("side_foot", "steel", 0.0, 0.0, 0.0, 2.0, 15.0)
    g.cyl("glass_drink", "glass", 8.0, -6.0, 47.0, 61.0, 3.5)


def rail_run(f, a, c, end_posts=True):
    """Top + mid rails, a shoe and posts between local points a and c (each (lx, ly)) on the deck.
    end_posts=False leaves the rail ends at the caller's corner posts (no duplicate post in the
    same spot); callers then add their own gap-edge posts where an entry ends."""
    ax, ay = a
    bx, by = c
    ln = math.hypot(bx - ax, by - ay)
    if ln < 30.0:
        return
    yaw = math.degrees(math.atan2(by - ay, bx - ax))
    mx, my = (ax + bx) / 2.0, (ay + by) / 2.0
    f.rod("rail_top", "steel", (ax, ay, 102.0), (bx, by, 102.0), 5.0, 4.0)
    f.rod("rail_mid", "steel", (ax, ay, 56.0), (bx, by, 56.0), 3.0, 3.0)
    f.box("rail_shoe", "steel", mx, my, 5.0, ln, 6.0, 10.0, yaw=yaw)
    n = max(1, int(math.ceil(ln / 550.0)))
    for i in range(n + 1):
        if not end_posts and (i == 0 or i == n):
            continue
        t = i / float(n)
        f.box("rail_post", "steel", ax + (bx - ax) * t, ay + (by - ay) * t, 51.0, 5.0, 5.0, 102.0)


def glass_edge(f, fixed, axis, lo, hi):
    """A glass wind screen along one deck edge: shoe, top rail and pane between local lo..hi.
    axis 'ly' runs along ly at fixed lx (a front edge); axis 'lx' runs along lx at fixed ly."""
    if hi - lo < 30.0:
        return
    mid = (lo + hi) / 2.0
    ln = hi - lo
    # interior posts only: the ends butt the pavilion's corner posts (or a caller's gap post),
    # so no second post stands in the same spot
    n = max(1, int(math.ceil(ln / 600.0)))
    if axis == "ly":
        f.box("glass_shoe", "steel", fixed, mid, 5.0, 6.0, ln, 10.0)
        f.box("glass_toprail", "steel", fixed, mid, 99.0, 5.0, ln, 5.0)
        f.box("glass_edge", "glass", fixed, mid, 53.0, 1.4, ln - 6.0, 87.0)
        for i in range(1, n):
            f.box("glass_post", "steel", fixed, lo + ln * i / float(n), 51.0, 5.0, 5.0, 102.0)
    else:
        f.box("glass_shoe", "steel", mid, fixed, 5.0, ln, 6.0, 10.0)
        f.box("glass_toprail", "steel", mid, fixed, 99.0, ln, 5.0, 5.0)
        f.box("glass_edge", "glass", mid, fixed, 53.0, ln - 6.0, 1.4, 87.0)
        for i in range(1, n):
            f.box("glass_post", "steel", lo + ln * i / float(n), fixed, 51.0, 5.0, 5.0, 102.0)


def swim_ladder(f, lx_edge, ly_c):
    """A steel ladder off a deck's front (+lx) edge down into the water: two rails outside the
    fascia, five open rungs, the rails running 60 cm under the water surface."""
    top = -4.0
    bot = -180.0                    # 60 cm under the water (water is -120 in this frame)
    for sy in (-25.0, 25.0):
        f.box("ladder_rail", "steel", lx_edge + 3.0, ly_c + sy, (top + bot) / 2.0, 4.0, 4.0, top - bot)
    for i in range(5):
        z = top - 20.0 - i * ((top - bot - 40.0) / 4.0)
        f.box("ladder_rung", "steel", lx_edge + 3.0, ly_c, z, 3.0, 50.0, 2.5)
    for z in (-16.0, -120.0):
        f.box("ladder_bracket", "steel", lx_edge + 1.0, ly_c, z, 26.0, 4.0, 4.0)
    bump("swim_ladders")


# ------------------------------------------------------------------ decks and piles
def pile_bent(f, lx, ly, bed_of):
    """One stilt pile with cap at a local point, run down past the waterline to the traced bed."""
    bot = bed_of(lx, ly)
    f.cyl("pile", "pile", lx, ly, bot, -14.0, 17.0)
    f.cyl("pile_cap", "black", lx, ly, -20.0, -12.0, 21.0)
    bump("piles")


def deck_floor(f, lx0, lx1, ly0, ly1):
    """Under-slab plus individual planks (top at frame z 0) over a pavilion deck."""
    f.slab("deck_slab", "deck_edge", lx0, lx1, ly0, ly1, -18.0, -4.0)
    n = 0
    px = lx0 + 10.75
    while px < lx1 - 10.0:
        mat = "deck_edge" if (n % 5 == 0) else "deck"
        f.box("deck_plank", mat, px, (ly0 + ly1) / 2.0, -2.0, 20.3, (ly1 - ly0) - 8.0, 4.0)
        px += 21.5
        n += 1
    bump("deck_planks", n)


def pavilion_piles(f, lx0, lx1, ly0, ly1, bed_of):
    xs = (lx0 + 45.0, (lx0 + lx1) / 2.0, lx1 - 45.0)
    ys = (ly0 + 45.0, (ly0 + ly1) / 2.0, ly1 - 45.0)
    for px in xs:
        for py in ys:
            pile_bent(f, px, py, bed_of)
    for py in (ly0 + 45.0, ly1 - 45.0):
        f.box("pile_beam", "pile", (lx0 + lx1) / 2.0, py, -24.0, (lx1 - lx0) + 90.0, 10.0, 12.0)
    f.box("pile_beam", "pile", (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0, -24.0, 10.0, (ly1 - ly0) + 90.0, 12.0)


# ------------------------------------------------------------------ the pavilion
def pavilion(f, rect, bed_of, tag, entry, ladder_gap=False):
    """One white open pavilion on the deck rect (lx0, lx1, ly0, ly1) in the site frame.
    entry: 'rear' = entry gap in the -lx edge (front pavilion, from the spine);
    'inner+'/'inner-' = entry gap in the ly edge facing the spine (side pavilions)."""
    lx0, lx1, ly0, ly1 = rect
    cx, cy = (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0
    dx, dy = lx1 - lx0, ly1 - ly0
    pavilion_piles(f, lx0, lx1, ly0, ly1, bed_of)
    deck_floor(f, lx0, lx1, ly0, ly1)
    # corner posts proud of the deck, steel shoes, finial caps on the roof corners
    for px in (lx0 + 30.0, lx1 - 30.0):
        for py in (ly0 + 30.0, ly1 - 30.0):
            f.box("pav_post", "white", px, py, 141.0, 14.0, 14.0, 282.0)
            f.box("pav_shoe", "steel", px, py, 2.5, 26.0, 26.0, 5.0)
            f.cyl("pav_finial", "steel", px, py, 294.0, 306.0, 4.5)
    # roof: dark shadow band, white slab with overhang, rafters under it
    f.box("roof_band", "black", cx, cy, 279.0, dx + 36.0, dy + 36.0, 6.0)
    f.box("roof_slab", "white", cx, cy, 288.0, dx + 72.0, dy + 72.0, 12.0)
    for tx in (lx0 - 33.0, lx1 + 33.0):
        f.box("roof_trim", "steel", tx, cy, 295.5, 6.0, dy + 72.0, 3.0)
    for ty in (ly0 - 33.0, ly1 + 33.0):
        f.box("roof_trim", "steel", cx, ty, 295.5, dx + 60.0, 6.0, 3.0)
    nx = max(2, int(dx / 160.0))
    for i in range(nx + 1):
        px = lx0 + 40.0 + (dx - 80.0) * i / float(nx)
        f.box("roof_rafter", "white", px, cy, 272.0, 10.0, dy + 16.0, 8.0)
    # front (+lx) edge: glass, with a ladder gap on the front pavilion
    glx = lx1 - 30.0
    if ladder_gap:
        glass_edge(f, glx, "ly", ly0 + 30.0, 340.0)
        f.box("glass_post", "steel", glx, 340.0, 51.0, 5.0, 5.0, 102.0)
        swim_ladder(f, lx1, 450.0)
    else:
        # ladder near the outer corner, with a matching gap in the front glass so the ladder lands on deck
        lad_ly = cy + (dy / 2.0 - 150.0) * (1.0 if cy > 0 else -1.0)
        glass_edge(f, glx, "ly", ly0 + 30.0, lad_ly - 110.0)
        glass_edge(f, glx, "ly", lad_ly + 110.0, ly1 - 30.0)
        f.box("glass_post", "steel", glx, lad_ly - 110.0, 51.0, 5.0, 5.0, 102.0)
        swim_ladder(f, lx1, lad_ly)
    # ly edges
    if entry == "rear":
        glass_edge(f, ly0 + 30.0, "lx", lx0 + 30.0, lx1 - 30.0)
        glass_edge(f, ly1 - 30.0, "lx", lx0 + 30.0, lx1 - 30.0)
        rail_run(f, (lx0 + 30.0, ly0 + 30.0), (lx0 + 30.0, -110.0), end_posts=False)
        rail_run(f, (lx0 + 30.0, 110.0), (lx0 + 30.0, ly1 - 30.0), end_posts=False)
        for gy in (-110.0, 110.0):
            f.box("rail_post", "steel", lx0 + 30.0, gy, 51.0, 5.0, 5.0, 102.0)
    else:
        inner_sign = 1.0 if entry == "inner+" else -1.0
        inner_ly = ly0 + 30.0 if inner_sign > 0 else ly1 - 30.0
        outer_ly = ly1 - 30.0 if inner_sign > 0 else ly0 + 30.0
        glass_edge(f, outer_ly, "lx", lx0 + 30.0, lx1 - 30.0)
        glass_edge(f, inner_ly, "lx", lx0 + 30.0, -200.0)
        glass_edge(f, inner_ly, "lx", 0.0, lx1 - 30.0)
        f.box("glass_post", "steel", -200.0, inner_ly, 51.0, 5.0, 5.0, 102.0)
        f.box("glass_post", "steel", 0.0, inner_ly, 51.0, 5.0, 5.0, 102.0)
        rail_run(f, (lx0 + 30.0, ly0 + 30.0), (lx0 + 30.0, ly1 - 30.0), end_posts=False)
    # daybeds facing the water (+lx), a side table between them, pendants over each
    bed_ly = (ly0 + dy * 0.25, ly1 - dy * 0.25) if dy > 900.0 else (cy - 140.0, cy + 140.0)
    for by in bed_ly:
        daybed(f, lx1 - 215.0, by, 0.0)
        f.rod("pendant_rod", "black", (lx1 - 215.0, by, 276.0), (lx1 - 215.0, by, 212.0), 1.6)
        f.ell("pendant_shade", "pile", lx1 - 215.0, by, 206.0, 13.0, 13.0, 7.0)
        f.ell("bulb_pendant", "bulb", lx1 - 215.0, by, 196.0, 4.5, 4.5, 5.0)
    side_table(f, lx1 - 215.0, cy)
    f.light(f"{tag}_light", cx, cy, 235.0, 260.0, 850.0)
    # planters at the rear corners, lantern at a front corner
    planter(f, lx0 + 85.0, ly0 + 95.0, r=40.0, tag=tag + "a")
    planter(f, lx0 + 85.0, ly1 - 95.0, r=40.0, tag=tag + "b")
    outer_ly = ly1 - 95.0 if cy > 0 else ly0 + 95.0
    lantern_post(f, lx1 - 85.0, outer_ly if entry != "rear" else ly0 + 95.0)
    bump("pavilions")
    log(f"  pavilion {tag}: deck {dx / 100:.0f} x {dy / 100:.0f} m at local ({cx:.0f},{cy:.0f}), "
        f"entry {entry}, 2 daybeds")


# ------------------------------------------------------------------ walkways
def spine_walkway(f, bed_of):
    """The flat spine: slab, planks, pile bents and rails with gaps at the side entries."""
    f.slab("spine_slab", "deck_edge", SPINE_LX0, SPINE_LX1, -WALK_W / 2.0, WALK_W / 2.0, -18.0, -4.0)
    n = 0
    px = SPINE_LX0 + 10.75
    while px < SPINE_LX1 - 10.0:
        f.box("spine_plank", "deck" if (n % 5) else "deck_edge", px, 0.0, -2.0, 20.3, WALK_W - 8.0, 4.0)
        px += 21.5
        n += 1
    bump("spine_planks", n)
    for bx in (-1380.0, -780.0, -180.0, 420.0, 820.0):
        for by in (-85.0, 85.0):
            pile_bent(f, bx, by, bed_of)
        f.box("pile_beam", "pile", bx, 0.0, -24.0, 10.0, WALK_W - 40.0, 12.0)
    for sy in (-1.0, 1.0):
        ly = sy * (WALK_W / 2.0 - 6.0)
        rail_run(f, (SPINE_LX0, ly), (-200.0, ly))
        rail_run(f, (0.0, ly), (SPINE_LX1, ly))
    bump("spine_walkways")


def cross_walkway(f, sign, bed_of):
    """A short cross walkway from the spine to a side pavilion (sign +1 = +ly side)."""
    ly0, ly1 = sign * (WALK_W / 2.0), sign * 500.0
    lo, hi = min(ly0, ly1), max(ly0, ly1)
    f.slab("cross_slab", "deck_edge", -200.0, 0.0, lo, hi, -18.0, -4.0)
    n = 0
    py = lo + 10.75
    while py < hi - 10.0:
        f.box("cross_plank", "deck" if (n % 5) else "deck_edge", -100.0, py, -2.0, 192.0, 20.3, 4.0)
        py += 21.5
        n += 1
    bump("cross_planks", n)
    for px in (-160.0, -40.0):
        pile_bent(f, px, sign * 310.0, bed_of)
    f.box("pile_beam", "pile", -100.0, sign * 310.0, -24.0, 200.0, 10.0, 12.0)
    for lx in (-195.0, -5.0):
        rail_run(f, (lx, sign * (WALK_W / 2.0)), (lx, sign * 500.0))
    bump("cross_walkways")


def root_ramp(f, face_lx, landing_rel, bed_of):
    """An inclined plank ramp from the traced shore landing up to the flat spine rear.
    The tread meets the spine top (frame z 0) at lx -1500 and rests on the shore plate at the face."""
    f.box("land_plate", "deck_edge", face_lx - 95.0, 0.0, landing_rel + 2.0, 200.0, 220.0, 12.0)
    x0, x1 = face_lx + 10.0, SPINE_LX0
    z0, z1 = landing_rel + 8.0, 0.0
    run, rise = x1 - x0, z1 - z0
    ln = math.hypot(run, rise)
    pitch = math.degrees(math.atan2(rise, run))
    mx, mz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    f.box("ramp_tread", "deck_edge", mx, 0.0, mz - 3.0, ln, 220.0, 6.0, pitch=pitch)
    nc = max(2, int(run / 28.0))
    for i in range(nc):
        t = (i + 0.5) / float(nc)
        f.box("ramp_cleat", "steel", x0 + run * t, 0.0, z0 + rise * t + 1.5, 10.0, 214.0, 3.0, pitch=pitch)
    for sy in (-95.0, 95.0):
        f.box("ramp_stringer", "pile", mx, sy, mz - 12.0, ln, 10.0, 14.0, pitch=pitch)
    for sy in (-104.0, 104.0):
        tops = []
        for t in (0.04, 0.36, 0.68, 0.97):
            lx = x0 + run * t
            tz = z0 + rise * t
            f.cyl("ramp_rail_post", "steel", lx, sy, tz - 2.0, tz + 100.0, 2.5)
            tops.append((lx, sy, tz + 100.0))
        f.rod("ramp_rail_top", "steel", tops[0], tops[-1], 5.0, 4.0)
        f.rod("ramp_rail_mid", "steel", (tops[0][0], sy, tops[0][2] - 46.0),
              (tops[-1][0], sy, tops[-1][2] - 46.0), 3.0, 3.0)
    mid_ty = z0 + rise * 0.5
    mid_lx = (x0 + x1) / 2.0
    for by in (-85.0, 85.0):
        pile_bent(f, mid_lx, by, bed_of)
    f.box("ramp_beam", "pile", mid_lx, 0.0, mid_ty - 20.0, 10.0, 190.0, 12.0)
    bump("root_ramps")


def sign_arch(f, lx, name, tag):
    """A low arch across the spine: two posts, a beam, and a lit name panel seen from both ways."""
    for sy in (-100.0, 100.0):
        f.box("arch_post", "pile", lx, sy, 116.0, 8.0, 8.0, 232.0)
        f.box("arch_shoe", "steel", lx, sy, 2.5, 22.0, 22.0, 5.0)
    f.box("arch_beam", "pile", lx, 0.0, 237.0, 10.0, 216.0, 10.0)
    f.box("arch_panel", "black", lx, 0.0, 204.0, 6.0, 196.0, 38.0)
    f.box("arch_backing", "steel", lx - 4.5, 0.0, 204.0, 3.0, 206.0, 44.0)
    f.box("led_strip", "glow", lx, 0.0, 184.0, 7.0, 180.0, 2.0)
    f.text(f"{tag}_arch_shore", name, lx - 6.8, 0.0, 204.0, 180.0, 13.0, WARM_TEXT)
    f.text(f"{tag}_arch_out", name, lx + 3.8, 0.0, 204.0, 0.0, 13.0, WARM_TEXT)
    f.light(f"{tag}_arch_light", lx, 0.0, 210.0, 220.0, 700.0)
    bump("sign_arches")


# ------------------------------------------------------------------ one group
def build_group(b, cx, cy, yaw, gap, landing_z, name, tag, bed_of):
    f = Frame(b, cx, cy, DECK_Z, yaw)
    landing_rel = landing_z - DECK_Z
    face_lx = REAR_LX - gap
    root_ramp(f, face_lx, landing_rel, bed_of)
    spine_walkway(f, bed_of)
    sign_arch(f, -1350.0, name, tag)
    cross_walkway(f, 1.0, bed_of)
    cross_walkway(f, -1.0, bed_of)
    pavilion(f, FRONT, bed_of, tag + "_front", "rear", ladder_gap=True)
    strand(f, (FRONT[1] - 30.0, FRONT[2] + 30.0), (FRONT[1] - 30.0, FRONT[3] - 30.0), top=252.0)
    pavilion(f, (SIDE_LX[0], SIDE_LX[1], 500.0, 1100.0), bed_of, tag + "_sidep", "inner+")
    pavilion(f, (SIDE_LX[0], SIDE_LX[1], -1100.0, -500.0), bed_of, tag + "_sidem", "inner-")
    bump("groups")
    log(f"group {name}: centre ({cx:.0f},{cy:.0f}) yaw {yaw:.0f}, shore gap {gap:.0f}, "
        f"landing z {landing_z:.0f}, deck top z {DECK_Z:.0f} (water {WZ:.0f})")


# ------------------------------------------------------------------ siting
def group_boxes(cx, cy, yaw, gap):
    """(deck_box, walk_box, land_box) world AABBs and the shore face lx for a candidate."""
    f = Frame(None, cx, cy, 0.0, yaw)
    face_lx = REAR_LX - gap
    deck_box = f.aabb(BOX_LX[0], BOX_LX[1], BOX_LY[0], BOX_LY[1])
    walk_box = f.aabb(face_lx, -1400.0, -140.0, 140.0)
    land_box = f.aabb(face_lx - 200.0, face_lx + 5.0, -110.0, 110.0)
    return f, face_lx, deck_box, walk_box, land_box


def try_candidate(clear, cx, cy, yaw, gap, built_centres):
    """Probe one candidate centre. Returns (landing_z, why): (z, "") on success, (None, reason)
    on refusal. Water at every sample, a dry level shore landing, and clear boxes are all required."""
    f, face_lx, deck_box, walk_box, land_box = group_boxes(cx, cy, yaw, gap)
    water_pts = [(1250.0, 0.0), (1250.0, 800.0), (1250.0, -800.0), (-100.0, 800.0), (-100.0, -800.0),
                 (700.0, 0.0), (-700.0, 0.0), (0.0, 1000.0), (0.0, -1000.0)]
    samples = [f.world(lx, ly) for (lx, ly) in water_pts]
    zs = []
    for (x, y) in samples:
        z, label = trace_point(x, y)
        if z is None:
            return None, f"no ground traced at ({x:.0f},{y:.0f})"
        if "water" not in label.lower():
            return None, f"not water at ({x:.0f},{y:.0f}): hits {label or 'nothing'}"
        if abs(z - WZ) > 80.0:
            return None, f"traced water z {z:.0f} is not the bay level {WZ:.0f} at ({x:.0f},{y:.0f})"
        zs.append(z)
    if max(zs) - min(zs) > 80.0:
        return None, f"water levels disagree ({min(zs):.0f}..{max(zs):.0f})"
    bed = floor_z(cx, cy, WZ)
    if bed is not None and bed > WZ - 5.0:
        return None, f"bed traced at {bed:.0f} is above the water at the centre (dry land or another deck)"
    for (bx, by) in built_centres:
        if math.hypot(cx - bx, cy - by) < MIN_SPACING:
            return None, "too close to another lagoon pavilion group this run"
    for (nm, ex0, ex1, ey0, ey1) in EXCL:
        rect = (ex0, ex1, ey0, ey1)
        if rects_overlap(deck_box, rect):
            return None, f"deck box overlaps {nm}"
        if rects_overlap(walk_box, rect):
            return None, f"walkway span overlaps {nm}"
    # the landing: dry shore at the plate centre and both plate edges, near-level, near deck height
    lzs = []
    land_pts = []
    for s in (-80.0, 0.0, 80.0):
        x, y = f.world(face_lx - 100.0, s)
        land_pts.append((x, y))
        z, label = trace_point(x, y)
        if z is None or not is_shore(label):
            return None, f"landing at ({x:.0f},{y:.0f}) is not dry shore: hits {label or 'nothing'}"
        lzs.append(z)
    if max(lzs) - min(lzs) > 60.0:
        return None, f"landing ground is not level ({min(lzs):.0f}..{max(lzs):.0f})"
    landing_z = lzs[1]
    drop = DECK_Z - landing_z
    if not (-40.0 <= drop <= 180.0):
        return None, f"landing drop {drop:.0f} cm outside -40..180"
    for (px, py) in samples + land_pts + [f.world(face_lx, 0.0)]:
        if keepout(px, py):
            return None, f"inside the River Walk keep-out at ({px:.0f},{py:.0f})"
        if in_shipping_lane(px, py):
            return None, f"inside the ship-channel lane at ({px:.0f},{py:.0f})"
    why = clear.blocked_by(*deck_box, WZ - 1500.0, CHECK_TOP, margin=MARGIN)
    if why is not None:
        return None, f"deck box blocked by {why}"
    gz0 = min(landing_z, DECK_Z) - 160.0
    gz1 = max(landing_z, DECK_Z) + 210.0
    why = clear.blocked_by(*walk_box, gz0, gz1, margin=0.0)
    if why is not None:
        return None, f"walkway box blocked by {why}"
    why = landing_blocked(clear, land_box, landing_z)
    if why is not None:
        return None, f"landing plate blocked by {why}"
    return landing_z, ""


# ------------------------------------------------------------------ run
def make_bed_of(cx, cy, yaw):
    """Pile bottoms (frame-relative z) at a deck-local point: 30 cm into the traced bed, clamped
    so a deep trace cannot make a silly pile; a shallow or missing trace piles deep."""
    f0 = Frame(None, cx, cy, 0.0, yaw)

    def bed_of(lx, ly):
        wx, wy = f0.world(lx, ly)
        fz = floor_z(wx, wy, WZ)
        if fz is None or fz > WZ - 100.0:
            fz = -4600.0
        return max(min(fz - 30.0 - DECK_Z, -140.0), -1150.0)

    return bed_of


def run():
    load_materials()            # before anything is destroyed: a missing asset stops the run intact
    load_meshes()
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)     # the only actors this script ever destroys are its own plgpx_*
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    _world[0] = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    # allow_water=True: this job stands on stilts over the bay, like jobs 29/372/397/398. It waives
    # only the coarse bay-water plan rectangles; the traced water, bed and dry-shore checks above
    # are the real water protection, and every real obstacle still blocks in is_clear.
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    merged = Batch()
    built = 0
    built_centres = []
    for (site_name, name, pcx, pcy, yaw, (ox, oy), along_axis, (alo, ahi)) in SITES:
        tag = f"g{built + 1}"
        placed = False
        for along in ALONG_SEQ:
            if placed:
                break
            for gap in GAP_SEQ:
                doff = gap - GAP_SEQ[0]
                if along_axis == "y":
                    cx, cy = pcx + ox * doff, pcy + along
                    centre_along = cy
                else:
                    cx, cy = pcx + along, pcy + oy * doff
                    centre_along = cx
                if not (alo <= centre_along <= ahi):
                    continue    # group would run off the end of this site's shore stretch
                landing_z, why = try_candidate(clear, cx, cy, yaw, gap, built_centres)
                if why:
                    log(f"skip '{name}' ({site_name}) candidate ({cx:.0f},{cy:.0f}) "
                        f"gap {gap:.0f}: {why}")
                    continue
                f, face_lx, deck_box, walk_box, land_box = group_boxes(cx, cy, yaw, gap)
                gz0 = min(landing_z, DECK_Z) - 160.0
                gz1 = max(landing_z, DECK_Z) + 210.0
                if not clear.is_clear(*deck_box, WZ - 1500.0, CHECK_TOP, margin=MARGIN,
                                      what=f"'{name}' pavilion group at ({cx:.0f},{cy:.0f})"):
                    continue
                if not clear.is_clear(*walk_box, gz0, gz1, margin=0.0,
                                      what=f"'{name}' walkway span"):
                    continue
                why = landing_blocked(clear, land_box, landing_z)
                if why is not None:
                    log(f"skip '{name}' landing plate at ({cx:.0f},{cy:.0f}): blocked by {why}")
                    continue
                sb = Batch()
                try:
                    build_group(sb, cx, cy, yaw, gap, landing_z, name, tag, make_bed_of(cx, cy, yaw))
                except Exception as e:  # noqa: BLE001
                    log(f"FAILED building '{name}', its pieces dropped: {e}\n{traceback.format_exc()[-1500:]}")
                    placed = True     # a builder fault is not a spot fault: do not retry elsewhere
                    break
                merged.merge(sb)
                clear.claim(*deck_box, WZ - 1500.0, CHECK_TOP)
                clear.claim(*walk_box, gz0, gz1)
                clear.claim(*land_box, landing_z - 6.0, landing_z + 16.0)
                built += 1
                built_centres.append((cx, cy))
                placed = True
                log(f"built '{name}' ({site_name}: 3 white pavilions on stilts, 6 daybeds, "
                    f"walkway to shore) at ({cx:.0f},{cy:.0f}), yaw {yaw:.0f}, water z {WZ:.0f}, "
                    f"deck top {DECK_Z:.0f}, shore gap {gap:.0f} cm to landing z {landing_z:.0f}")
                break
        if not placed:
            log(f"skip '{name}': no clear lagoon pavilion spot with a dry shore landing in the {site_name}")

    pieces = merged.flush()
    log(f"built {built} lagoon pavilion group(s), {pieces} instanced pieces total")
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())) or "nothing"))
    log(f"clearance-rejected final checks: {clear.skipped}")
    log("nothing hidden, no existing actor moved or removed; only plgpx_* actors from the previous run destroyed")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-2000:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(LOG) + "\n")
except Exception:  # noqa: BLE001
    pass
