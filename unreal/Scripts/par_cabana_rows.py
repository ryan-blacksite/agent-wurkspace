"""par_cabana_rows: cabana rows round the biggest resort and apartment pools (job 583).

SWARM.md job table, row 583, word for word:
"Cabana rows round the biggest resort and apartment pools: white cabanas with curtains, daybeds,
ceiling fans, a service bar, palms" | `pcrx_` | `City/Paradise/CabanaRows` | open

Governing text, SWARM.md "More utopia (573-592, Dec 13): add-only", word for word (the parts that
bind this job): Ryan (Dec 13): "Apartments can't be normal apartments... absurd amenities like
lagunas/wave pools with beaches and water parks (that the user can actually go on)... And everything
beautiful!" Same rules as 550-569: additions only, your own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where that
finds nothing usable. Invented names, no people, no real brands, no browns on furniture, never
Ryan's tower, never inside another job's footprint, clear of every earlier hangout and paradise
job's pieces. 573, 574 and 583 join the apartment pool decks from the amenity jobs and 553's lazy
rivers without moving them. Every RULES.md pass holds. No final pass.

The city build-out and outside-cleanup rules behind that also hold: additions only (destroy only
your own prefix at the start, never move, hide, re-material or delete anything else, hide nothing),
real proportions, whites/greys/glass/dark metal with colour only in fabric and cushions, no browns
on furniture.

What it builds (label prefix pcrx_, folder City/Paradise/CabanaRows; existing materials and the
project's real palm/shrub meshes only, no new assets, nothing hidden, nothing removed but its own
pcrx_ actors):
Up to nine cabana rows - planned three at the Lagoon Resort, two in the Neighborhoods resort
apartments, two in Northwest, one Uptown and one in the Gardens - each row fronting an existing
pool and built on its own thin stone-and-paver deck laid on the pool deck it joins:
  - a row of six curtained cabanas (first choice; five, then four, are tried where six will not
    fit), each with white posts, a layered flat roof with black fascia, sheer side and back
    curtains with fold strips, gathered front curtains with tie-backs and a front valance, a
    daybed inside (frame, mattress, bolster, pillows, throw, towel roll, book and a side table
    with a drink), a ceiling fan under the roof, and a pair of loungers on a rug on the front
    deck facing the water;
  - a service bar at the end of the row: stone counter with a dark front panel and brass trim,
    pale top, a back-bar with a glass panel, two shelves of bottles and pendant globes under a
    canopy roof, stools on the front deck, an ice bucket, glasses and a till on the top, and the
    row's lit invented name on the counter front;
  - palm planters at the four row corners, shrub planters between the cabanas on the front edge,
    a festoon string on two poles along the front, a rear service runner, and two shadowless
    warm point lights per row.

Where (checked at run time, nothing guessed): at the start the script finds the water rectangles
of the pools already built by the resort and amenity jobs (every actor of those prefixes whose
label names water, instanced boxes read from their instance transforms). It then scans the target
districts' blocks (district_plan.theme_blocks for resort, neighborhoods, northwest, uptown,
gardens), keeping only blocks with a pool in or near them, and traces a 250 cm grid over each
block's buildable square (15 m EDGE_KEEP inside the block line), keeping only points that hit a
trusted dry surface (pool deck, paving, sand, lawn, plinth, lot pad, ground, landscape) - never
water, a roof, a wall, glass or another job's furniture. A row spot must have every grid point
under its deck (rim included) dry and level (ground range at most 60 cm), no pool-water rectangle
under or within the deck, its front edge within 25 m of a pool rectangle, no River Walk keep-out
point, and a clear city_clear box up to palm-crown height, cross-checked against
clear.ground(x, y) at the centre and inset corners; the front of the row faces the nearest pool.
The best spot per row is the pool-nearest passing spot (seeded tie-breaks, so a re-run picks the
same spots), so each row joins a big pool that is already there. If the level has no amenity or
resort water yet, the script falls back to the centre-out resort and neighborhoods blocks and
logs that the rows could not be ranked near a pool. A row that fits at none of the three sizes,
or in a district with no pool block, is logged and skipped; the run ends cleanly.

Safety: the only actors destroyed are pcrx_* from a previous run of this script (destroyed after
every material and mesh is loaded, so a missing asset leaves the old build intact). Nothing
existing is moved, hidden, re-materialled or deleted; nothing is hidden by this job. Repeated
parts are instanced (one InstancedStaticMeshComponent actor per part and material). Lights cast
no shadows. No people, no real brands, no browns on furniture.

Run in the live editor (PC session only, after the resort and amenity pool jobs in PC order):
    py "Scripts/par_cabana_rows.py"
Log: par_cabana_rows.txt next to this script. Safe to re-run (destroys only pcrx_* first).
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
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "pcrx_"
FOLDER = "City/Paradise/CabanaRows"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

LX = "/Game/City/StreetLife/"
PLZ = "/Game/City/Plazas/"
SFMI = "/Game/City/Storefronts/MI/"
SGT = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
# Existing materials only, first choice first. Every path was checked against unreal/Content on
# this branch. A key with no loadable path stops the run before anything is destroyed (item 8).
MATS = {
    "plinth": [PLZ + "M_PLZ_Stone", RB + "M_RB_PathGranite"],
    "plinth_cap": [RB + "M_RB_PathGranite", SFMI + "MI_SF_PaleStone"],
    "deck": [RB + "M_RB_Pavers", LX + "M_Lifex_PaverField"],
    "stone_white": [SFMI + "MI_SF_PaleStone", PLZ + "M_PLZ_White"],
    "white_panel": [PLZ + "M_PLZ_White", SFMI + "MI_SF_PaleStone"],
    "white_paint": [SFMI + "MI_SF_PaintCream", PLZ + "M_PLZ_White"],
    "black": [LX + "M_Lifex_Black", SFMI + "MI_SF_BlackMetal"],
    "dark_metal": [SFMI + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "brass": [SFMI + "MI_SF_BrassGold"],
    "glass": [SFMI + "MI_SF_Glass", RB + "M_RB_LobbySheen"],
    "table_top": [LX + "M_Lifex_TableTop", SFMI + "MI_SF_PaleStone"],
    "curtain": [LX + "M_Lifex_UmbCream", SFMI + "MI_SF_DimCurtain", SFMI + "MI_SF_ClothA"],
    "fabric_cream": [LX + "M_Lifex_UmbCream", SFMI + "MI_SF_AwningCream"],
    "fabric_teal": [LX + "M_Lifex_AwningTeal", SFMI + "MI_SF_AwningGreen"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy", SFMI + "MI_SF_PaintNavy"],
    "fabric_sage": [LX + "M_Lifex_UmbSage", SFMI + "MI_SF_PaintGreen"],
    "fabric_coral": [LX + "M_Lifex_AwningRed", LX + "M_Lifex_FlowerRed"],
    "cushion_white": [SFMI + "MI_SF_PaintCream", PLZ + "M_PLZ_White"],
    "towel_white": [SFMI + "MI_SF_PaintCream", LX + "M_Lifex_UmbCream"],
    "planter": [LX + "M_Lifex_PlanterStone", SFMI + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "leaf": [LX + "M_Lifex_LeafA", LX + "M_Lifex_LeafB"],
    "bark": [LX + "MI_Lifex_BarkDark", LX + "M_Lifex_Bark"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed", LX + "M_Lifex_FruitRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold", LX + "M_Lifex_FruitYellow"],
    "bulb": [LX + "M_Lifex_BulbWarm", SGT + "M_SGN_GlowWarm"],
    "glow": [SGT + "M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "wire": [LX + "M_Lifex_Wire", LX + "M_Lifex_Black"],
    "bottle_amber": [SFMI + "MI_SF_Bottle", SFMI + "MI_SF_Glass"],
    "bottle_green": [LX + "M_Lifex_FruitGreen", LX + "M_Lifex_LeafA"],
    "bottle_clear": [SFMI + "MI_SF_Glass", SFMI + "MI_SF_Panel_upper"],
}
MESH_PATHS = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
}
REAL = {}              # mesh key -> True, only the kit meshes that loaded
PALM_H = [950.0]       # SM_ext_palm height at scale 1 (from its bounds when it loads)
SHRUB_H = [100.0]      # SM_ext_shrub height at scale 1 (from its bounds when it loads)

ROW_NAMES = ["Lagoon Shade Row", "The Palm Cabana Row", "Coral Deck Cabanas", "Sandhaven Cabana Row",
             "The Drift Cabana Row", "Tidewater Shade Row", "Aerie Cabana Row", "Fern Court Cabanas",
             "The Long Shade Row", "Sereia Cabana Row", "Palm Court Cabanas", "The Slowwater Row"]
ACCENTS = ("fabric_teal", "fabric_navy", "fabric_sage", "fabric_coral")
BOTTLES = ("bottle_amber", "bottle_green", "bottle_clear")

# (district_plan key, rows planned there, most blocks scanned there)
TARGETS = [("resort", 3, 8), ("neighborhoods", 2, 6), ("northwest", 2, 6),
           ("uptown", 1, 4), ("gardens", 1, 4)]
# Prefixes whose water rectangles mark the pools this job joins: the amenity jobs (291-299,
# 360-368), the Lagoon Resort and its life/hangout layers, the lazy rivers (553) and the beach
# clubs' pools. Read-only; pcrx_ itself is never in it.
POOL_PREFIXES = ("amnwx_", "amnbx_", "amgdx_", "amhlx_", "amesx_", "amlkx_", "amupx_", "amdtx_",
                 "amwpx_", "amcpx_", "amfsx_", "ammkx_", "ammux_", "amcix_", "amrsx_", "amolx_",
                 "amtpx_", "amspx_", "rsrx_", "rsrl_", "hrsx_", "bchrx_", "bchbx_", "bchnx_",
                 "bchex_", "bchfx_", "bchcx_", "plrx_")

INNER_HALF = 3000.0      # buildable square half-size: 90 m block less OP.EDGE_KEEP a side
RIM = 150.0              # deck rim past the footprint, each side (checked and claimed too)
GRID = 250.0             # pre-scan grid pitch (cm)
MAX_RANGE = 60.0         # max ground height range under a deck (cm)
CHECK_H = 800.0          # clearance height over the deck (palm crowns are the tallest piece)
POOL_MAX_DIST = 2600.0   # a row's deck edge must sit this close to a pool rectangle (cm)
MAX_LIGHTS = 20

CAB_W = 340.0            # cabana width along the row (ly)
CAB_PITCH = 400.0        # cabana centre pitch (60 cm gaps between cabanas)
BAR_W = 520.0            # service bar width along the row
SITE_W = 880.0           # row deck depth (lx): rear walk, cabanas, front deck

LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0}
M = {}
POOL_RECTS = []          # (x0, x1, y0, y1) world rectangles of existing pool water
_world = [None]
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

# a traced point is a buildable surface only if its actor label names ground and nothing else.
# "pool" alone does not block: a pool *deck* actor (its top is the dry surface the row stands on)
# still reads dry, while every water surface still blocks on "water".
GROUND_WORDS = ("deck", "paving", "pave", "paver", "sand", "beach", "lawn", "court", "plinth", "pad",
                "lot", "ground", "landscape", "terrain", "walk", "plaza", "floor", "slab",
                "boardwalk", "stone", "marble", "inlay", "coping")
BLOCK_WORDS = ("water", "roof", "podium", "glass", "umb", "cabana", "canopy", "pergola", "pavilion",
               "gazebo", "wall", "rail", "sign", "house", "gar_slab", "rt_deck", "htl_", "villa_body",
               "villa_core", "bc_house", "sofa", "chair", "lounger", "daybed", "table", "bench",
               "fire", "fountain", "lamp", "stool", "dj_", "curtain", "cushion", "pillow", "towel",
               "palm", "frond", "tree", "leaf", "shrub", "hedge", "bush", "flower", "topiary", "planter",
               "bar_counter", "bar_top", "bar_back", "counter", "tub", "slide", "flume", "river",
               "lagoon_water", "pool_water")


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
    for path in (CUBE, CYL, SPHERE, CONE):
        if unreal.load_asset(path) is None:
            raise RuntimeError(f"missing engine mesh (should be on main): {path}")
    log(f"materials: {len(M)} existing assets loaded, none created")


def load_meshes():
    """The real kit meshes that exist. A missing one is logged and its builder falls back to a
    built piece, so a missing mesh only loses its upgrade, never the build."""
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


# ------------------------------------------------------------------ pool discovery (read-only)
def discover_pools():
    """World rectangles of every other job's pool water, so rows can be ranked by distance to a
    pool that already exists and turned to face its nearest edge. Read-only."""
    rects = []
    for a in ea.get_all_level_actors():
        label = a.get_actor_label()
        if not label.startswith(POOL_PREFIXES):
            continue
        low = label.lower()
        if "water" not in low and not ("pool" in low and "deck" not in low):
            continue
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            sm = c.static_mesh
            if sm is None or not c.is_visible():
                continue
            if isinstance(c, unreal.InstancedStaticMeshComponent):
                bb = sm.get_bounding_box()
                lo, hi = bb.min, bb.max
                corners = [unreal.Vector(x, y, z) for x in (lo.x, hi.x) for y in (lo.y, hi.y)
                           for z in (lo.z, hi.z)]
                try:
                    n = c.get_instance_count()
                except Exception:  # noqa: BLE001
                    continue
                step = 1
                if n > 400:                      # segments are ranking data only; subsample
                    step = int(math.ceil(n / 400.0))
                for i in range(0, n, step):
                    try:
                        t = c.get_instance_transform(i, True)
                        pts = [t.transform_location(p) for p in corners]
                    except Exception:  # noqa: BLE001
                        continue
                    rects.append((min(p.x for p in pts), max(p.x for p in pts),
                                  min(p.y for p in pts), max(p.y for p in pts)))
            else:
                try:
                    o, e = unreal.SystemLibrary.get_component_bounds(c)[:2]
                    rects.append((o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y))
                except Exception:  # noqa: BLE001
                    continue
    POOL_RECTS.extend(rects)
    log(f"existing pools found in level: {len(POOL_RECTS)} water rectangles"
        + (" (rows are turned to face the nearest one)" if rects
           else "; none found, rows fall back to centre-out blocks"))


def rect_dist(a, b):
    """(distance, closest point on b to a's centre) between rectangles a and b."""
    dx = max(b[0] - a[1], a[0] - b[1], 0.0)
    dy = max(b[2] - a[3], a[2] - b[3], 0.0)
    cx, cy = (a[0] + a[1]) / 2.0, (a[2] + a[3]) / 2.0
    return math.hypot(dx, dy), (min(max(cx, b[0]), b[1]), min(max(cy, b[2]), b[3]))


def rects_overlapping(x0, x1, y0, y1, grow=0.0):
    return [r for r in POOL_RECTS
            if r[0] - grow < x1 and r[1] + grow > x0 and r[2] - grow < y1 and r[3] + grow > y0]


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
    if mat is not None:      # None keeps the mesh's own slot materials (the real kit meshes)
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM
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
    return a


NO_SHADOW = ("glow", "bulb", "glass", "wire", "bottle", "lens")


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights that go
    with them. flush() makes one ISM actor per queue. A row builds into its own Batch, merged only
    if it succeeds."""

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

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def cone(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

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
        return n


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (the counter's front)."""
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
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
    except Exception as e:  # noqa: BLE001
        log(f"  text horizontal alignment not set for {label}: {e}")
    try:
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log(f"  text vertical alignment not set for {label}: {e}")
    mat = unreal.load_asset(TEXT_MAT)
    if mat is not None:
        try:
            c.set_editor_property("text_material", mat)
        except Exception as e:  # noqa: BLE001
            log(f"  note: text material not set for {label}: {e}")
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
        return
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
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
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward (toward the pool), ly left along the row, z up from oz.
    Parts take z0..z1 (bottom and top) unless named *c (a centre height)."""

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

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def cone(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw)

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


# ------------------------------------------------------------------ ground scan (dry surfaces only)
def trace_point(x, y, ignore):
    """(z, actor label) of the first hit straight down at (x, y), past HLOD stand-ins; (None, '')
    on no hit. Own actors are in the ignore list, so a re-run never traces its own deck."""
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(_world[0], unreal.Vector(x, y, 60000.0),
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
        if actor is not None and actor.get_class().get_name().startswith("Landscape"):
            return t[5].z, "landscape"
        return t[5].z, (actor.get_actor_label() if actor is not None else "")
    return None, ""


def is_dry(label):
    """True when a traced hit names a surface a row may stand on (never water, a roof, furniture)."""
    if label == "landscape":
        return True
    low = label.lower()
    if any(w in low for w in BLOCK_WORDS):
        return False
    return any(w in low for w in GROUND_WORDS)


def keepout(x, y):
    """True when x, y is inside the River Walk keep-out (never build there)."""
    if RWK is None:
        return False
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception:  # noqa: BLE001
        return False


def block_centre(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def snap_yaw(dx, dy):
    """Cardinal yaw facing direction (dx, dy): lx forward points that way."""
    if abs(dx) >= abs(dy):
        return 0.0 if dx >= 0 else 180.0
    return 90.0 if dy > 0 else -90.0


def aabb_half(w, d, yaw):
    """Axis-aligned half extents of a w (lx) x d (ly) rectangle turned by a cardinal yaw."""
    if int(round(yaw)) % 180 == 90:
        return d / 2.0, w / 2.0
    return w / 2.0, d / 2.0


def offs_list():
    return [i * GRID for i in range(-12, 13)]


def scan_blocks(blocks, ignore):
    """Trace the GRID over every block's buildable square once: {block: [(ix, iy, z, dry), ...]}."""
    cache = {}
    offs = offs_list()
    for block in blocks:
        cx, cy = block_centre(block)
        pts = []
        n_dry = 0
        for ix in offs:
            for iy in offs:
                z, label = trace_point(cx + ix, cy + iy, list(ignore))
                dry = z is not None and is_dry(label)
                pts.append((ix, iy, z, dry))
                if dry:
                    n_dry += 1
        cache[block] = pts
        log(f"scan {block}: {n_dry} of {len(pts)} grid points on dry buildable ground")
    return cache


def site_dims(n_cab):
    """(deck depth w, deck length d, occupied row length) for a row of n_cab cabanas plus its bar."""
    occ = n_cab * CAB_W + (n_cab - 1) * 60.0 + 60.0 + BAR_W
    return SITE_W, occ + 260.0, occ


def find_best_spot(clear, cache, blocks, w, d, district_key, seed_tag):
    """Best (block, cx, cy, yaw, mn, mx, aabb) for a w x d deck in this district's scanned blocks:
    every grid point under the deck (rim included) dry and level, clear of pool water, within
    POOL_MAX_DIST of a pool edge, clear of the River Walk keep-out and of city_clear, and agreeing
    with clear.ground() at the centre and inset corners. Pool-nearest passing spots win (bucketed
    by 7 m, then a seeded draw). Returns (spot or None, tally)."""
    tally = {}
    ew, ed = w + 2 * RIM, d + 2 * RIM
    tx, ty = DP.DISTRICTS[district_key]["centre"]
    best = None
    best_key = None
    rng = random.Random(OP.seed(seed_tag))
    for block in blocks:
        bx0, bx1, by0, by1 = OP.block(block)
        pool_rects = rects_overlapping(bx0, bx1, by0, by1, grow=4000.0)
        cxb, cyb = block_centre(block)
        pts = cache[block]
        for (ix, iy) in [(p[0], p[1]) for p in pts]:
            cx, cy = cxb + ix, cyb + iy
            # facing: toward the nearest pool edge, else toward the district centre
            if pool_rects:
                def _centre_dist(r):
                    px = min(max(cx, r[0]), r[1])
                    py = min(max(cy, r[2]), r[3])
                    return math.hypot(px - cx, py - cy), (px, py)
                nearest_pt = min((_centre_dist(r) for r in pool_rects), key=lambda t: t[0])[1]
                yaw = snap_yaw(nearest_pt[0] - cx, nearest_pt[1] - cy)
            else:
                yaw = snap_yaw(tx - cx, ty - cy)
            ahw, ahd = aabb_half(ew, ed, yaw)
            if abs(ix) + ahw > INNER_HALF - 100.0 or abs(iy) + ahd > INNER_HALF - 100.0:
                tally["footprint outside the buildable square"] = tally.get("footprint outside the buildable square", 0) + 1
                continue
            x0, x1, y0, y1 = cx - ahw, cx + ahw, cy - ahd, cy + ahd
            if pool_rects:
                if any(r[0] - 30.0 < x1 and r[1] + 30.0 > x0 and r[2] - 30.0 < y1 and r[3] + 30.0 > y0
                       for r in pool_rects):
                    tally["pool water under the deck"] = tally.get("pool water under the deck", 0) + 1
                    continue
                edge_dist = min(rect_dist((x0, x1, y0, y1), r)[0] for r in pool_rects)
                if edge_dist > POOL_MAX_DIST:
                    tally["too far from any pool"] = tally.get("too far from any pool", 0) + 1
                    continue
            else:
                edge_dist = 99999.0
            if keepout(cx, cy) or keepout(x0, y0) or keepout(x0, y1) or keepout(x1, y0) or keepout(x1, y1):
                tally["River Walk keep-out"] = tally.get("River Walk keep-out", 0) + 1
                continue
            zs, bad = [], None
            for (jx, jy, z, dry) in pts:
                if abs(jx - ix) <= ahw and abs(jy - iy) <= ahd:
                    if z is None:
                        bad = "no ground under the deck"
                        break
                    if not dry:
                        bad = "water, roof or furniture under the deck"
                        break
                    zs.append(z)
            if bad:
                tally[bad] = tally.get(bad, 0) + 1
                continue
            if len(zs) < 8:
                tally["too few ground samples"] = tally.get("too few ground samples", 0) + 1
                continue
            mn, mx = min(zs), max(zs)
            if mx - mn > MAX_RANGE:
                tally["ground varies over 60 cm"] = tally.get("ground varies over 60 cm", 0) + 1
                continue
            why = clear.blocked_by(x0, x1, y0, y1, mn - 80.0, mx + 12.0 + CHECK_H, margin=120.0)
            if why is not None:
                key = f"blocked by {why}"
                tally[key] = tally.get(key, 0) + 1
                continue
            agree = True
            for dx, dy in ((0.0, 0.0), (ahw - 250.0, ahd - 250.0), (-(ahw - 250.0), ahd - 250.0),
                           (ahw - 250.0, -(ahd - 250.0)), (-(ahw - 250.0), -(ahd - 250.0))):
                gz = clear.ground(cx + dx, cy + dy)
                if gz is None or gz < mn - 80.0 or gz > mx + 80.0:
                    agree = False
                    break
            if not agree:
                tally["city_clear ground disagrees with the scan"] = tally.get(
                    "city_clear ground disagrees with the scan", 0) + 1
                continue
            score = (int(edge_dist // 700.0), int(math.hypot(cx - cxb, cy - cyb) // 1500.0), rng.random())
            if best_key is None or score < best_key:
                best_key = score
                best = {"block": block, "cx": cx, "cy": cy, "yaw": yaw, "mn": mn, "mx": mx,
                        "aabb": (x0, x1, y0, y1), "pool_dist": edge_dist}
    return best, tally


# ------------------------------------------------------------------ small parts (all in a Frame)
def palm(f, rng, lx, ly, z0, h, uplight=True):
    """A palm: the real SM_ext_palm mesh scaled to h when it loads, else a slim ringed trunk with a
    crown of drooping fronds built from boxes."""
    if "palm" in REAL:
        s = h / PALM_H[0]
        f.mesh("palm", MESH_PATHS["palm"], None, lx, ly, z0, yaw=rng.uniform(0.0, 360.0), sx=s, sy=s, sz=s)
        if uplight:
            f.cyl("palm_uplight", "glow", lx, ly, z0 - 1.0, z0 + 4.0, 16.0)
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
        f.boxc("palm_frond", "leaf", cx, cy, top + 36.0 + math.sin(math.radians(p)) * l1 / 2.0, l1, 32.0, 2.5,
               yaw=a, pitch=p, roll=rl)
        ex = math.cos(math.radians(p)) * l1
        ez = top + 36.0 + math.sin(math.radians(p)) * l1
        cx, cy = rel(x, y, a, ex + math.cos(math.radians(p2)) * l2 / 2.0, 0.0)
        f.boxc("palm_frond", "leaf", cx, cy, ez + math.sin(math.radians(p2)) * l2 / 2.0, l2, 20.0, 2.5,
               yaw=a, pitch=p2, roll=rl)
    if uplight:
        f.cyl("palm_uplight", "glow", lx, ly, z0 - 1.0, z0 + 4.0, 16.0)
    bump("palms")


def shrub(f, rng, lx, ly, z0, h=95.0):
    """A clipped shrub: the real SM_ext_shrub mesh scaled to h when it loads, else layered clumps."""
    if "shrub" in REAL:
        s = h / SHRUB_H[0]
        f.mesh("shrub", MESH_PATHS["shrub"], None, lx, ly, z0, yaw=rng.uniform(0.0, 360.0), sx=s, sy=s, sz=s)
    else:
        f.ell("shrub", "leaf", lx, ly, z0 + h * 0.42, h * 0.55, h * 0.5, h * 0.45)
        f.ell("shrub", "leaf", lx + h * 0.3, ly + h * 0.18, z0 + h * 0.62, h * 0.36, h * 0.34, h * 0.32)
        f.ell("shrub", "leaf", lx - h * 0.32, ly - h * 0.15, z0 + h * 0.6, h * 0.34, h * 0.36, h * 0.3)
    bump("shrubs")


def palm_planter(f, rng, lx, ly):
    """A square stone planter with soil and a palm, at a row corner."""
    f.box("planter_lip", "planter", lx, ly, 0.0, 12.0, 84.0, 84.0)
    f.box("planter_body", "stone_white", lx, ly, 8.0, 58.0, 72.0, 72.0)
    f.box("planter_soil", "soil", lx, ly, 58.0, 66.0, 58.0, 58.0)
    palm(f, rng, lx, ly, 64.0, 640.0)
    bump("palm planters")


def shrub_planter(f, rng, lx, ly):
    """A low stone planter on the front edge between cabanas, with shrubs and flower heads."""
    f.box("planter_body", "stone_white", lx, ly, 0.0, 46.0, 54.0, 60.0)
    f.box("planter_soil", "soil", lx, ly, 46.0, 52.0, 42.0, 48.0)
    for dy in (-14.0, 14.0):
        shrub(f, rng, lx, ly + dy, 50.0, h=85.0)
    f.ell("planter_flower", "flower_white", lx - 12.0, ly, 118.0, 10.0, 10.0, 8.0)
    f.ell("planter_flower", "flower_gold", lx + 10.0, ly + 10.0, 112.0, 9.0, 9.0, 7.0)
    bump("shrub planters")


def lounger(f, lx, ly, cushion):
    """A pool lounger 176 long: feet toward +lx, stepped reclined back at -lx, a towel on the pad."""
    for u in (-68.0, 68.0):
        for v in (-24.0, 24.0):
            f.box("lounger_leg", "black", lx + u, ly + v, 0.0, 26.0, 6.0, 6.0)
    f.box("lounger_frame", "black", lx, ly, 26.0, 34.0, 176.0, 64.0)
    f.box("lounger_pad", cushion, lx + 6.0, ly, 34.0, 44.0, 164.0, 58.0)
    f.box("lounger_back", cushion, lx - 80.0, ly, 34.0, 62.0, 16.0, 58.0)
    f.box("lounger_back", cushion, lx - 92.0, ly, 58.0, 88.0, 14.0, 58.0)
    f.box("lounger_towel", "towel_white", lx + 34.0, ly, 44.0, 47.0, 100.0, 40.0)
    bump("loungers")


def festoon(f, p0, p1, sag=45.0):
    """A sagging festoon wire with warm bulbs between two frame-local points (lx, ly, lz)."""
    b = f.b
    w0 = f.at3(*p0)
    w1 = f.at3(*p1)
    ln = math.hypot(w1[0] - w0[0], w1[1] - w0[1])
    n = max(4, int(math.ceil(ln / 260.0)))
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        pts.append((w0[0] + (w1[0] - w0[0]) * t, w0[1] + (w1[1] - w0[1]) * t,
                    w0[2] + (w1[2] - w0[2]) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        hl = math.hypot(c[0] - a[0], c[1] - a[1])
        if hl < 0.5:
            continue
        b.box("festoon_wire", "wire", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, c[2] - a[2]), 1.4, 1.4, math.degrees(math.atan2(c[1] - a[1], c[0] - a[0])),
              -math.degrees(math.atan2(c[2] - a[2], hl)), 0.0)
    for p in pts[1:-1]:
        b.cyl("festoon_drop", "wire", p[0], p[1], p[2] - 6.0, 6.0, 1.6)
        b.ell("festoon_bulb", "bulb", p[0], p[1], p[2] - 11.0, 4.2, 4.2, 5.8, yaw=0.0)
    bump("festoon spans")


def lantern_post(f, lx, ly):
    f.cyl("lantern_base", "black", lx, ly, 0.0, 6.0, 14.0)
    f.cyl("lantern_pole", "black", lx, ly, 6.0, 168.0, 3.0)
    f.ell("lantern_globe", "bulb", lx, ly, 178.0, 11.0, 11.0, 12.0)
    f.cone("lantern_cap", "black", lx, ly, 186.0, 200.0, 17.0)
    bump("lanterns")


# ------------------------------------------------------------------ one cabana
def cabana(f, rng, ly_c, accent, idx):
    """One curtained cabana centred at ly_c: posts, layered roof, curtains, daybed, ceiling fan."""
    # feet and corner posts (front posts at lx +46, rear posts at lx -250)
    for px in (-250.0, 46.0):
        for py in (-158.0, 158.0):
            f.boxc("cab_foot", "black", px, ly_c + py, 2.0, 22.0, 22.0, 4.0)
            f.box("cab_post", "white_paint", px, ly_c + py, 0.0, 262.0, 12.0, 12.0)
    # front and rear beams between the posts
    f.box("cab_beam", "white_paint", 46.0, ly_c, 246.0, 262.0, 14.0, CAB_W)
    f.box("cab_beam", "white_paint", -250.0, ly_c, 246.0, 262.0, 14.0, CAB_W)
    # back curtain with vertical fold strips standing proud toward the daybed
    f.box("cab_back_curtain", "curtain", -252.0, ly_c, 8.0, 246.0, 4.0, 324.0)
    for k in range(8):
        fy = ly_c - 140.0 + k * 40.0
        f.box("cab_back_fold", "curtain", -246.0, fy, 12.0, 242.0, 6.0, 12.0)
    # side curtains with fold strips, just inside the side posts
    for sgn in (-1.0, 1.0):
        f.box("cab_side_curtain", "curtain", -100.0, ly_c + sgn * 160.0, 8.0, 246.0, 280.0, 3.0)
        for k in range(7):
            fx = -220.0 + k * 40.0
            f.box("cab_side_fold", "curtain", fx, ly_c + sgn * 155.0, 12.0, 242.0, 12.0, 7.0)
    # gathered front curtains at the opening corners, with accent tie-back bands
    for sgn in (-1.0, 1.0):
        f.box("cab_front_curtain", "curtain", 30.0, ly_c + sgn * 140.0, 8.0, 246.0, 44.0, 36.0)
        f.box("cab_tieback", accent, 30.0, ly_c + sgn * 140.0, 108.0, 126.0, 48.0, 40.0)
        for k in range(3):
            f.box("cab_front_fold", "curtain", 54.0, ly_c + sgn * 140.0 + (k - 1) * 12.0, 12.0, 242.0, 4.0, 8.0)
    # front valance hanging from the front beam, fold strips on its front face
    f.box("cab_valance", accent, 52.0, ly_c, 214.0, 250.0, 3.0, 332.0)
    for k in range(9):
        fy = ly_c - 144.0 + k * 36.0
        f.box("cab_valance_fold", accent, 56.0, fy, 216.0, 248.0, 3.0, 10.0)
    # layered roof: recessed ceiling panel, slab, black fascia all round, raised cap
    f.box("cab_ceiling", "fabric_cream", -102.0, ly_c, 252.0, 260.0, 330.0, 330.0)
    f.box("cab_roof", "white_panel", -102.0, ly_c, 262.0, 276.0, 392.0, 384.0)
    f.box("cab_fascia", "black", 88.0, ly_c, 254.0, 276.0, 8.0, 384.0)
    f.box("cab_fascia", "black", -298.0, ly_c, 254.0, 276.0, 8.0, 384.0)
    for sgn in (-1.0, 1.0):
        f.box("cab_fascia", "black", -104.0, ly_c + sgn * 188.0, 254.0, 276.0, 388.0, 8.0)
    f.box("cab_roofcap", "white_panel", -102.0, ly_c, 276.0, 284.0, 260.0, 260.0)
    f.box("cab_roofcap", "dark_metal", -102.0, ly_c, 284.0, 288.0, 272.0, 272.0)
    # ceiling fan: downrod, hub and four pitched blades over the daybed
    fan0 = rng.uniform(0.0, 90.0)
    f.cyl("fan_rod", "black", -100.0, ly_c, 228.0, 254.0, 2.5)
    f.cyl("fan_hub", "dark_metal", -100.0, ly_c, 218.0, 232.0, 9.0)
    for k in range(4):
        a = fan0 + k * 90.0
        bx, by = rel(0.0, 0.0, a, 52.0, 0.0)
        f.boxc("fan_blade", "white_panel", -100.0 + bx, ly_c + by, 226.0, 84.0, 17.0, 2.5, yaw=a, pitch=8.0)
    # daybed: legs, frame, mattress, bolster, pillows, throw, towel roll and a book
    for px in (-215.0, -45.0):
        for py in (-70.0, 70.0):
            f.box("bed_leg", "black", px, ly_c + py, 0.0, 14.0, 8.0, 8.0)
    f.box("bed_frame", "white_panel", -130.0, ly_c, 14.0, 32.0, 230.0, 176.0)
    f.box("bed_mattress", "cushion_white", -130.0, ly_c, 32.0, 50.0, 218.0, 166.0)
    f.box("bed_throw", accent, -45.0, ly_c, 50.0, 56.0, 54.0, 166.0)
    f.rod("bed_bolster", "cushion_white", -205.0, ly_c, 62.0, 150.0, 12.0, roll=90.0)
    for sgn in (-1.0, 1.0):
        f.boxc("bed_pillow", accent, -222.0, ly_c + sgn * 42.0, 72.0, 18.0, 68.0, 44.0)
    f.boxc("bed_pillow_flat", "fabric_cream", -175.0, ly_c - 30.0, 56.0, 44.0, 62.0, 12.0)
    f.rod("bed_towel", "towel_white", -45.0, ly_c + 30.0, 62.0, 80.0, 6.0, roll=90.0)
    f.box("bed_book", "dark_metal", -120.0, ly_c + 48.0, 50.0, 57.0, 32.0, 24.0)
    f.box("bed_book_pages", "towel_white", -120.0, ly_c + 48.0, 57.0, 59.0, 28.0, 20.0)
    # side table beside the daybed's front corner (clear of the gathered curtain), with a drink
    tx, ty = -30.0, ly_c + 115.0
    f.cyl("cab_table_foot", "black", tx, ty, 0.0, 6.0, 14.0)
    f.cyl("cab_table_stem", "black", tx, ty, 6.0, 50.0, 3.0)
    f.cyl("cab_table_top", "table_top", tx, ty, 50.0, 56.0, 24.0)
    f.cyl("cab_glass", "bottle_clear", tx + 8.0, ty - 6.0, 56.0, 68.0, 3.5)
    # front deck: rug and a pair of loungers facing the pool
    f.box("cab_rug", "fabric_cream", 185.0, ly_c, 0.0, 1.6, 240.0, 300.0)
    for sgn in (-1.0, 1.0):
        lounger(f, 185.0, ly_c + sgn * 40.0, "cushion_white" if idx % 2 else "fabric_cream")
    bump("cabanas")


# ------------------------------------------------------------------ the service bar
def service_bar(f, rng, ly_bar, name):
    """The row's service bar at its +ly end: stone counter facing the pool, glass-backed bar with
    bottles under a canopy roof, stools on the front deck, and the row name on the counter front."""
    # counter: black plinth, stone body, dark front panel proud of the body, pale top, brass trim
    f.box("bar_plinth", "black", 0.0, ly_bar, 0.0, 8.0, 140.0, 470.0)
    f.box("bar_body", "stone_white", 0.0, ly_bar, 8.0, 104.0, 150.0, 500.0)
    f.box("bar_front", "dark_metal", 80.0, ly_bar, 16.0, 94.0, 10.0, 470.0)
    f.box("bar_trim", "brass", 88.5, ly_bar, 96.0, 102.0, 3.0, 470.0)
    f.box("bar_top", "table_top", 5.0, ly_bar, 104.0, 112.0, 200.0, 540.0)
    f.rod("bar_footrail", "brass", 118.0, ly_bar, 30.0, 440.0, 2.5, roll=90.0)
    for dy in (-170.0, 0.0, 170.0):
        f.box("bar_rail_bracket", "brass", 102.0, ly_bar + dy, 27.0, 33.0, 36.0, 5.0)
    # back-bar: glass panel, uprights, two bottle shelves
    f.box("back_glass", "glass", -222.0, ly_bar, 40.0, 176.0, 4.0, 460.0)
    for sgn in (-1.0, 1.0):
        f.box("back_upright", "black", -205.0, ly_bar + sgn * 230.0, 0.0, 190.0, 10.0, 10.0)
    for shelf_z in (68.0, 132.0):
        f.box("back_shelf", "steel", -205.0, ly_bar, shelf_z, shelf_z + 6.0, 44.0, 480.0)
        n = 8
        for i in range(n):
            by = ly_bar - 210.0 + i * 60.0 + rng.uniform(-6.0, 6.0)
            bh = rng.uniform(26.0, 34.0)
            mk = BOTTLES[(i + int(shelf_z)) % len(BOTTLES)]
            f.cyl("back_bottle", mk, -205.0, by, shelf_z + 6.0, shelf_z + 6.0 + bh, 3.4)
            f.cyl("back_bottle_neck", mk, -205.0, by, shelf_z + 6.0 + bh, shelf_z + 14.0 + bh, 1.8)
    # canopy over the bar on black posts, layered roof like the cabanas
    for px in (-215.0, 75.0):
        for py in (-245.0, 245.0):
            f.box("bar_post", "black", px, ly_bar + py, 0.0, 262.0, 12.0, 12.0)
    f.box("bar_beam", "black", 69.0, ly_bar, 246.0, 262.0, 12.0, 502.0)
    f.box("bar_roof", "white_panel", -70.0, ly_bar, 262.0, 276.0, 360.0, 560.0)
    f.box("bar_fascia", "black", 104.0, ly_bar, 254.0, 276.0, 8.0, 560.0)
    f.box("bar_fascia", "black", -244.0, ly_bar, 254.0, 276.0, 8.0, 560.0)
    for sgn in (-1.0, 1.0):
        f.box("bar_fascia", "black", -72.0, ly_bar + sgn * 276.0, 254.0, 276.0, 352.0, 8.0)
    f.box("bar_roofcap", "white_panel", -70.0, ly_bar, 276.0, 284.0, 240.0, 320.0)
    f.box("bar_roofcap", "dark_metal", -70.0, ly_bar, 284.0, 288.0, 252.0, 332.0)
    # pendant globes over the counter from the front beam
    for dy in (-160.0, 0.0, 160.0):
        f.cyl("bar_pendant_rod", "black", 60.0, ly_bar + dy, 196.0, 246.0, 1.6)
        f.ell("bar_pendant", "bulb", 60.0, ly_bar + dy, 188.0, 9.0, 9.0, 11.0)
    # stools on the front deck in front of the counter
    for dy in (-150.0, 0.0, 150.0):
        f.cyl("bar_stool_foot", "dark_metal", 155.0, ly_bar + dy, 0.0, 8.0, 15.0)
        f.cyl("bar_stool_stem", "steel", 155.0, ly_bar + dy, 8.0, 64.0, 3.0)
        f.cyl("bar_stool_seat", "dark_metal", 155.0, ly_bar + dy, 64.0, 72.0, 21.0)
    # on the top: ice bucket, glasses, a till with a lit screen
    f.cyl("bar_bucket", "steel", 30.0, ly_bar + 180.0, 112.0, 132.0, 11.0)
    f.cyl("bar_bucket_rim", "steel", 30.0, ly_bar + 180.0, 132.0, 135.0, 12.0)
    f.cyl("bar_bucket_top", "dark_metal", 30.0, ly_bar + 180.0, 135.0, 136.0, 9.5)
    for i, dy in enumerate((-14.0, 0.0, 14.0)):
        f.cyl("bar_glass", "bottle_clear", 45.0, ly_bar + 120.0 + dy, 112.0, 112.0 + 10.0 + i, 3.2)
    f.box("bar_till", "dark_metal", -20.0, ly_bar - 190.0, 112.0, 134.0, 36.0, 30.0)
    f.box("bar_till_screen", "glow", -40.0, ly_bar - 190.0, 134.0, 160.0, 4.0, 34.0)
    # the row name on the counter front, 6 cm in front of the front panel face (lx 85)
    size = min(24.0, 430.0 / max(1.0, len(name) * 0.74))
    f.text("bar_name", name, 91.0, ly_bar, 56.0, size, (255, 238, 205))
    f.light("bar_light", 40.0, ly_bar, 210.0, 180.0, 1300.0)
    bump("service bars")


# ------------------------------------------------------------------ one whole row
def build_row(b, spot, n_cab, rng, name, accent):
    """The deck platform and one cabana row on it. spot carries the traced ground range; the deck
    top sits 12 cm over the highest ground under it, so the row reads as decking laid on the pool
    deck it joins and nothing floats or sinks."""
    w, d = spot["w"], spot["d"]
    _, _, occ = site_dims(n_cab)
    deck_top = spot["mx"] + 12.0
    f = Frame(b, spot["cx"], spot["cy"], deck_top, spot["yaw"])
    f.box("plinth", "plinth", 0.0, 0.0, (spot["mn"] - 80.0) - deck_top, -10.0, w + 2 * RIM, d + 2 * RIM)
    f.box("plinth_cap", "plinth_cap", 0.0, 0.0, -10.0, -6.0, w + 2 * RIM + 8.0, d + 2 * RIM + 8.0)
    f.box("deck", "deck", 0.0, 0.0, -5.5, 0.0, w, d)
    # rear service runner behind the cabanas
    f.box("rear_runner", accent, -346.0, 0.0, 0.0, 1.6, 150.0, occ - 60.0)
    f.box("rear_runner_inlay", "fabric_cream", -346.0, 0.0, 1.6, 2.4, 110.0, occ - 160.0)
    # the cabanas, then the service bar at the +ly end
    for i in range(n_cab):
        ly_c = -occ / 2.0 + CAB_W / 2.0 + i * CAB_PITCH
        cabana(f, rng, ly_c, accent, i)
    service_bar(f, rng, occ / 2.0 - BAR_W / 2.0, name)
    # corner palm planters, shrub planters between cabanas on the front edge
    for sgn in (-1.0, 1.0):
        palm_planter(f, rng, 330.0, sgn * (occ / 2.0 + 55.0))
        palm_planter(f, rng, -400.0, sgn * (occ / 2.0 + 55.0))
    for i in range(n_cab - 1):
        ly_b = -occ / 2.0 + CAB_W + 30.0 + i * CAB_PITCH
        shrub_planter(f, rng, 330.0, ly_b)
    # festoon poles along the front, the string between them and diagonals to cabana/bar corners
    for sgn in (-1.0, 1.0):
        f.cyl("festoon_base", "black", 350.0, sgn * (occ / 2.0 + 105.0), 0.0, 6.0, 13.0)
        f.cyl("festoon_pole", "black", 350.0, sgn * (occ / 2.0 + 105.0), 6.0, 330.0, 3.5)
        f.ell("festoon_finial", "brass", 350.0, sgn * (occ / 2.0 + 105.0), 334.0, 5.0, 5.0, 5.0)
    festoon(f, (350.0, -(occ / 2.0 + 105.0), 324.0), (350.0, occ / 2.0 + 105.0, 324.0), sag=50.0)
    festoon(f, (350.0, -(occ / 2.0 + 105.0), 324.0), (46.0, -occ / 2.0, 262.0), sag=30.0)
    festoon(f, (350.0, occ / 2.0 + 105.0, 324.0), (75.0, occ / 2.0 - 15.0, 262.0), sag=30.0)
    lantern_post(f, 340.0, -(occ / 2.0 - 40.0))
    lantern_post(f, 340.0, occ / 2.0 - 40.0)
    f.light("row_light", 330.0, 0.0, 285.0, 140.0, 1500.0)
    bump("cabana rows")
    return deck_top


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    load_materials()            # before anything is destroyed: a missing asset stops the run intact
    load_meshes()
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)     # the only actors this script ever destroys are its own pcrx_*
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    _world[0] = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    clear = CC.Clearance(own_prefix=P, log=log)
    own_now = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    discover_pools()

    # blocks to scan per district: those with a pool in or near them (all of them, centre-out, if
    # the level has no pool water yet - then only the resort and neighborhoods are scanned)
    names = ROW_NAMES[:]
    random.Random(OP.seed("par_cabana_rows-names")).shuffle(names)
    name_i = [0]

    def next_name():
        n = names[name_i[0] % len(names)]
        name_i[0] += 1
        return n

    scan_plan = {}   # district key -> [blocks to scan]
    tally_top = []
    for key, _rows, cap in TARGETS:
        blocks = DP.theme_blocks(key)
        centre = DP.DISTRICTS[key]["centre"]
        blocks.sort(key=lambda bl: math.hypot(block_centre(bl)[0] - centre[0],
                                              block_centre(bl)[1] - centre[1]))
        if POOL_RECTS:
            near = []
            for bl in blocks:
                x0, x1, y0, y1 = OP.block(bl)
                if rects_overlapping(x0, x1, y0, y1, grow=4000.0):
                    near.append(bl)
            scan_plan[key] = near[:cap]
            if not near:
                log(f"skip scan {key}: no existing pool in or near its blocks")
                SKIPPED.append(f"{key} (no pool)")
        else:
            scan_plan[key] = blocks[:cap] if key in ("resort", "neighborhoods") else []
            if not scan_plan[key]:
                log(f"skip scan {key}: no pool water in level to rank against (fallback scan)")
                SKIPPED.append(f"{key} (no pool in level)")
    all_blocks = []
    for key, _r, _c in TARGETS:
        all_blocks += scan_plan.get(key, [])
    log(f"scanning {len(all_blocks)} blocks: {', '.join(all_blocks) or 'none'}")
    cache = scan_blocks(all_blocks, own_now) if all_blocks else {}
    if POOL_RECTS:
        for key, _r, _c in TARGETS:
            log(f"district {key}: {len(scan_plan.get(key, []))} blocks scanned with pools nearby")

    merged = Batch()
    built = 0
    for key, n_rows, _cap in TARGETS:
        blks = scan_plan.get(key, [])
        for ri in range(n_rows):
            name = next_name()
            accent = ACCENTS[(built + ri) % len(ACCENTS)]
            placed = False
            for n_cab in (6, 5, 4):
                w, d, _occ = site_dims(n_cab)
                if not blks:
                    tally_top.append(f"{name}: no scanned blocks in {key}")
                    break
                spot, tally = find_best_spot(clear, cache, blks, w, d, key,
                                             f"par_cabana_rows-{key}-{ri}-{n_cab}")
                if spot is None:
                    detail = "; ".join(f"{k} ({v})" for k, v in
                                        sorted(tally.items(), key=lambda kv: -kv[1])[:3])
                    log(f"skip {name} ({n_cab} cabanas, {key}): no clear spot: {detail}")
                    continue
                x0, x1, y0, y1 = spot["aabb"]
                if not clear.is_clear(x0, x1, y0, y1, spot["mn"] - 80.0,
                                      spot["mx"] + 12.0 + CHECK_H, margin=120.0,
                                      what=f"{name} on {spot['block']}"):
                    continue
                spot["w"], spot["d"] = w, d
                rng = random.Random(OP.seed(f"par_cabana_rows-{spot['block']}-{spot['cx']:.0f}-"
                                            f"{spot['cy']:.0f}-{n_cab}"))
                row_batch = Batch()
                try:
                    deck_top = build_row(row_batch, spot, n_cab, rng, name, accent)
                except Exception as e:  # noqa: BLE001
                    log(f"FAILED building {name} on {spot['block']}, its pieces dropped: {e}\n"
                        f"{traceback.format_exc()[-1500:]}")
                    SKIPPED.append(name)
                    placed = True     # a builder fault is not a spot fault: do not retry smaller
                    break
                merged.merge(row_batch)
                # claim grown 200 cm past the deck so a later row cannot sit under a palm crown
                clear.claim(x0 - 200.0, x1 + 200.0, y0 - 200.0, y1 + 200.0,
                            spot["mn"] - 80.0, spot["mx"] + 12.0 + CHECK_H)
                built += 1
                placed = True
                log(f"built '{name}' ({n_cab} cabanas + service bar) on {spot['block']} at "
                    f"({spot['cx']:.0f},{spot['cy']:.0f}), deck z {deck_top:.0f}, yaw {spot['yaw']:.0f}, "
                    f"pool edge {spot['pool_dist']:.0f} cm away, ground {spot['mn']:.0f}..{spot['mx']:.0f}")
                break
            if not placed:
                SKIPPED.append(name)
                log(f"skip {name}: no row fits in {key} this run")

    pieces = merged.flush()
    log(f"instanced {pieces} pieces total")
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())) or "nothing"))
    log("skipped: " + (", ".join(SKIPPED) or "none")
        + f"; clearance-rejected final checks: {clear.skipped}")
    if tally_top:
        log("notes: " + "; ".join(tally_top))


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-2000:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(LOG) + "\n")
except Exception:  # noqa: BLE001
    pass
