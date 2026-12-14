"""Job 642, par_skybridge_lounges: glass skybridge lounges between paired towers downtown and on the Strip.

SWARM.md job 642, word for word:
"Glass skybridges between paired towers downtown and on the Strip: an enclosed bridge with a lounge, a bar,
sofas and a glass floor panel"

SWARM.md governing text for jobs 630-649 (Dec 13), word for word (relevant part):
"630-649 are new add-only hangouts for every family. Same rules as 550-569 and 573-592: your own prefix and
folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where that
finds nothing, invented names, no people, no real brands, no browns on furniture, never Ryan's tower, clear
of every earlier job's pieces. ... 642 bridges only towers that stand as a pair already; build the bridge,
never a tower."

What it builds and where (label prefix pgsbx_, folder City/Paradise/SkybridgeLounges):
- Up to four enclosed rectangular glass sky bridges with a lounge inside, downtown (city_plan grid) and on
  the Strip (outskirts_plan south district, rows S4-S6), picked alternating downtown/strip (aiming for two
  in each area) so both areas are served before any area gets a second bridge. It only ever bridges towers
  that already stand as a pair: no tower is built, moved or edited here.
- A pair qualifies when the two facing facades at bridge height are 25-60 m apart (strict pass) and both
  towers are tall (downtown >= 110 m, Strip >= 90 m). Bridge deck at 50-75% of the shorter tower. If fewer
  than three strict pairs exist city-wide, a logged fallback pass accepts pairs whose plan gap at the street
  is 25-60 m even when the towers set back with height (span at bridge height up to 90 m), the same fallback
  job 327 uses.
- Each bridge, distinct from job 327's arched bridges downtown: a flat-roofed rectangular glass tube (7.6 m
  wide, 3.2 m glass sides, steel mullions, stone sill, lit ceiling cove), a stone deck on deep steel edge
  girders with nodes, diagonals and cross beams underneath, dark portals flush in each tower wall, a framed
  glass floor panel at mid-span with a steel frame, etched strips and beams visible through it, a marble-top
  bar with fluted front, back bar with mirror, lit shelves, bottles, taps, stools and globe pendants along
  one side, real sofa and armchair lounge groups with coffee and side tables on a rug opposite, limestone
  planters with shrubs, warm shadowless point lights and an invented lounge name inside. No people, no real
  brands, no browns (soil is black stone, linen is teal).
- Towers are found at run time from actors already in the level. Downtown: towx_/hqk_/bldk_/entx_ actors
  grouped by city_plan block, facades from the parts present at bridge height, refined by line traces for
  towx_ towers (the proven job 327 method). Strip: out_south/strip_infill flush one district-wide ISM actor per
  part (checked in out_south.py run()), so a Strip tower's bounds cannot come from its actor: the tower
  body instances (tw_body/rt_body and their roofs/ends) are read instance by instance and grouped by the
  south-district block each instance centre falls in. The facade is then accepted ONLY from horizontal
  line traces at several heights and across the tube width (a curved or stepped hotel face that does not
  meet a flat portal within 200 cm is rejected and logged).
- Clear of earlier work: every bridge corridor is checked with city_clear.Clearance before anything is
  placed and claimed after; a corridor that overlaps an existing wsbx_ (job 327) or pskx_ (job 369) bridge
  or pool box is skipped and logged, and no tower block is used twice by this job.

Photoreal pass (job 681, Quinn / Qwen4-35B-A3B): edits this script in place; prefix, folder and placements
kept. What changed:
- Bugs (pass 1): the y-axis gap midpoint in probe_pair read the right tower's x-max (rb[1]) instead of its
  y-min (rb[2]), and corridor_box the same (hi[1] instead of hi[2]), so y-axis pairs traced from the wrong
  point and their corridors were never checked right; the run() corridor guard rejected every bridge (the
  corridor is 960 cm across by construction, under the old 1000 cm test) - it now checks the along-axis
  length only; the bar stools faced along the bar instead of at it (now yaw 90*side); the back-bar bottles
  used the teal linen fabric material - they now use the kit bottle-glass materials.
- Look (pass 2): back-bar bottles are the real lathed SM_Pskx_Bottle mesh (32 cm, pivot at the floor) in
  M_Pskx_BottleClear/Green/Blue instead of two cylinders; the sofa-group floor lamp is the real
  kt_furn_lamp_floor kit mesh in its kit materials instead of stacked cylinders (same spot, same footprint);
  the skylight strips get dark glazing bars on every other mullion line so the roof reads as a grid, not a
  sheet; the bar top gets a steel shaker, two filled tumblers and a leaning menu card at the bartender's
  end. No people, no brands, no browns; nothing existing is moved, hidden or deleted.

Safety: additions only. The only actors destroyed are this job's own pgsbx_* actors at the start
(idempotent re-run). Materials and project meshes are load-checked BEFORE that destroy, so a missing asset
stops the run with the old bridges still standing. Nothing existing is moved, hidden, re-materialed or
deleted; Ryan's tower is never a candidate (it is not a city_plan block and Clearance protects it).

Units are centimetres, z up. Run in the live editor (PC session only):
    py "Scripts/par_skybridge_lounges.py"
Log: par_skybridge_lounges.txt next to this script.
Model: Muse Ember 1.1 Free (original); photoreal pass job 681: Qwen4-35B-A3B (Quinn)
"""
import hashlib
import math
import os
import re
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import city_plan as CP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary

P = "pgsbx_"
FOLDER = "City/Paradise/SkybridgeLounges"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

# Real project meshes on main (every path verified under unreal/Content on this branch).
MESH_RUG = "/Game/Floors89/V2/SM_F89V2_rug_round"
MESH_GLOBE = "/Game/Floors89/V2/SM_F89V2_globe_pendant"
MESH_SOFA = "/Game/FurnitureHQ/kt_furn_sofa_lounge/kt_furn_sofa_lounge/StaticMeshes/kt_furn_sofa_lounge"
MESH_ARMCHAIR = "/Game/FurnitureHQ/kt_furn_armchair_lounge/StaticMeshes/kt_furn_armchair_lounge"
MESH_STOOL = "/Game/FurnitureHQ/bsl_floor9/SM_f9_stool_back"
MESH_SHRUB = "/Game/Exterior/Props/SM_ext_shrub"
MESH_BOTTLE = "/Game/City/Paradise/SkyPools/SM_Pskx_Bottle"      # 32 cm lathed bottle, pivot at the floor
MESH_LAMP = "/Game/FurnitureHQ/kt_furn_lamp_floor/kt_furn_lamp_floor/StaticMeshes/kt_furn_lamp_floor"
PROJECT_MESHES = (MESH_RUG, MESH_GLOBE, MESH_SOFA, MESH_ARMCHAIR, MESH_STOOL, MESH_SHRUB, MESH_BOTTLE, MESH_LAMP)

G = CP.G

# ------------------------------------------------------------------ the bridge section (cm, local to the deck)
HW = 380.0                 # half width of the tube (7.6 m across outside)
SIDE_H = 320.0             # glass side wall top (above the deck)
ROOF_TOP = 368.0           # crown of the flat roof (above the deck)
TRUSS_H = 200.0            # steel girder depth under the deck
BAY = 260.0                # target mullion spacing along the bridge
PANEL_L = 320.0            # glass floor panel length (along the bridge)
PANEL_W = 260.0            # glass floor panel width (across)

# ------------------------------------------------------------------ pair search
MAX_BRIDGES = 4
MIN_BRIDGES_WIDE = 3       # below this many strict pairs, the logged wide fallback runs
MIN_BASE_GAP = 800.0       # plan gap between the towers' bounds must leave a corridor to check
MAX_BASE_GAP = 12000.0
MIN_LAT = 2000.0           # lateral overlap of the two towers at the bridge line
MIN_GAP = 2500.0           # facing walls at bridge height: 25 m ...
MAX_GAP = 6000.0           # ... to 60 m (strict)
MAX_SPAN = 9000.0          # widest span accepted by the wide fallback
MIN_TOWER_H_DT = 11000.0   # downtown towers taller than 110 m
MIN_TOWER_H_STRIP = 9000.0  # Strip hotel towers taller than 90 m (they run 115-150 m)
EMBED = 20.0               # tube ends run this far into each tower wall, so no gap can open
STRIP_WALL_TOL = 200.0     # Strip facade spread across the tube width / height must stay within this

DT_PREFIXES = ("towx_", "hqk_", "bldk_", "entx_")
STRIP_PREFIXES = ("osoux_", "stix_")
# Strip hotel tower body parts (out_south.py hotel_tower / strip_infill.py resort_tower): read per
# instance, because those jobs flush one district-wide ISM actor per part, so actor bounds span the Strip.
STRIP_TOWER_KEYS = ("tw_body", "rt_body", "tw_roof", "rt_roof", "tw_end", "tw_terrace")
# Earlier bridges/pools this job must stay clear of (job 327 downtown arches, job 369 sky pools).
EARLIER_BRIDGE_PREFIXES = ("wsbx_", "pskx_")

DT_NAMES = ("STRATUS SKY LOUNGE", "MERIDIAN GLASS BAR", "HALCYON SKY BAR", "AURORA LINK LOUNGE")
STRIP_NAMES = ("VELVET HORIZON LOUNGE", "NEON STRATUS BAR", "SOLSTICE SKY BAR", "PALM SKY LOUNGE")

# Existing project materials only (all verified under unreal/Content on this branch); no new materials.
MAT_PATHS = {
    "glass": "/Game/City/Storefronts/MI/MI_SF_Glass",
    "glass_dark": "/Game/City/Enterable/M_Enterable_LobbyGlass",
    "skylight": "/Game/City/Rooftops/M_Roof_Glass",
    "steel": "/Game/City/StreetLife/M_Lifex_BrushedSteel",
    "dark": "/Game/City/Storefronts/M_SF_BlackMetal",
    "black": "/Game/Materials/Eli/M_Eli_MatteBlack",
    "stone": "/Game/City/StreetLife/M_Lifex_PaverField",
    "stone_light": "/Game/City/RealBuildings/M_RBT_Limestone",
    "concrete": "/Game/City/Plazas/M_PLZ_Concrete",
    "glow": "/Game/City/Signage/M_SGN_GlowWarm",
    "glow_white": "/Game/City/Signage/M_SGN_GlowWhite",
    "bulb": "/Game/City/StreetLife/M_Lifex_BulbWarm",
    "strip": "/Game/Materials/Exterior/M_Ext_WarmStrip",
    "leaf": "/Game/City/Plazas/M_PLZ_LeafA",
    "leaf2": "/Game/City/Plazas/M_PLZ_LeafB",
    "soil": "/Game/City/Plazas/M_PLZ_Black",
    "fabric": "/Game/City/Furniture/M_Furn_White",
    "leather": "/Game/City/Furniture/M_Furn_Black",
    "green": "/Game/Art/Gallery/Materials/MI_Linen_teal",
    "bottle_clear": "/Game/City/Paradise/SkyPools/M_Pskx_BottleClear",
    "bottle_green": "/Game/City/Paradise/SkyPools/M_Pskx_BottleGreen",
    "bottle_blue": "/Game/City/Paradise/SkyPools/M_Pskx_BottleBlue",
    "quartz": "/Game/City/Plazas/M_PLZ_White",
    "marble": "/Game/Materials/Exterior/M_Ext_BlackMarble",
}

L = []
COUNT = {}


def log(msg):
    L.append(str(msg))
    print(str(msg))


def count(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def hash01(text):
    """Stable 0..1 hash, so every run makes the same choices for the same pair."""
    return int(hashlib.md5(text.encode("utf-8")).hexdigest()[:8], 16) / 0xFFFFFFFF


# ------------------------------------------------------------------ instancing (the proven job 327 pattern)
_sds = [None]


def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def ism_actor(label, sm, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    if sm is None:
        raise RuntimeError(f"mesh for {label} did not load")
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    if _sds[0] is None:
        _sds[0] = unreal.get_editor_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                                            new_class=unreal.InstancedStaticMeshComponent,
                                                            blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    for i, m in enumerate(mat if isinstance(mat, (list, tuple)) else ([mat] if mat is not None else [])):
        if m is not None:
            comp.set_material(i, m)
    comp.set_editor_property("cast_shadow", shadow)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for m_ in comp.get_materials():
        if m_ is not None:
            mel.set_base_material_usage(m_.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


_BB = {}


def mesh_bounds(sm):
    """The static mesh's local bounding box (cached); a path is loaded once and must exist."""
    if isinstance(sm, str):
        bb = _BB.get(sm)
        if bb is None:
            a = unreal.load_asset(sm)
            if a is None:
                raise RuntimeError(f"mesh {sm} did not load")
            bb = a.get_bounding_box()
            _BB[sm] = bb
        return bb
    return sm.get_bounding_box()


class Batch:
    """Queues instances by (part, mesh, material); flush turns each queue into one ISM actor.

    One Batch per bridge, tagged, so a bridge that fails part-way never flushes half its pieces and actor
    labels stay unique across bridges."""

    def __init__(self, tag):
        self.q = {}
        self.tag = tag
        self.warned = 0

    @staticmethod
    def _mname(mat):
        mats = mat if isinstance(mat, (list, tuple)) else (mat,)
        return "-".join(m.get_name() if m is not None else "-" for m in mats)

    def _add(self, key, mesh, mat, t):
        self.q.setdefault((key, mesh, self._mname(mat)), (mat, []))[1].append(t)

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if abs(sx) < 0.4 or abs(sy) < 0.4 or abs(sz) < 0.4:
            if self.warned < 20:
                log(f"WARNING: degenerate box {key}{self.tag} at ({x:.0f},{y:.0f},{z:.0f}) "
                    f"{sx:.1f}x{sy:.1f}x{sz:.1f}, skipped")
            self.warned += 1
            return
        self._add(key, CUBE, mat, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, key, mat, x, y, z0, z1, r):
        h = abs(z1 - z0)
        if h < 0.4 or r < 0.4:
            return
        self._add(key, CYL, mat, xform(x, y, (z0 + z1) / 2.0, 0.0, 0.0, 0.0, r / 50.0, r / 50.0, h / 100.0))

    def ell(self, key, mat, x, y, z, rx, ry, rz, yaw=0.0):
        if rx < 0.4 or ry < 0.4 or rz < 0.4:
            return
        self._add(key, SPHERE, mat, xform(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, key, sm, mats, x, y, z, yaw=0.0, s=1.0, anchor="floor"):
        """A real project mesh at (x, y, z). anchor floor/top/centre puts its lowest/highest/middle point on z,
        so an asset's pivot never has to be guessed. s is one scale or (sx, sy, sz)."""
        bb = mesh_bounds(sm)
        sx, sy, sz = s if isinstance(s, (tuple, list)) else (s, s, s)
        if anchor == "floor":
            dz = -bb.min.z * sz
        elif anchor == "top":
            dz = -bb.max.z * sz
        else:
            dz = -(bb.min.z + bb.max.z) / 2.0 * sz
        if abs(sx) < 0.01 or abs(sy) < 0.01 or abs(sz) < 0.01:
            return
        self._add(key, sm, mats, xform(x, y, z + dz, yaw, 0.0, 0.0, sx, sy, sz))

    def flush(self):
        n = 0
        seen = {}
        for (key, mesh, mname), (mat, ts) in self.q.items():
            seen[key] = seen.get(key, 0) + 1
            label = f"{key}{self.tag}" if seen[key] == 1 else f"{key}{self.tag}_{mname}"
            ism_actor(label, mesh, mat, ts, shadow=not ("Glass" in mname or "Glow" in mname))
            n += len(ts)
        count("instances", n)
        count("ism_actors", len(self.q))
        self.q = {}
        return n


class Frame:
    """A local frame: +x forward along the bridge, +y to its left, z up from oz; yaw is its world heading."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw
        r = math.radians(yaw)
        self.c, self.s = math.cos(r), math.sin(r)

    def w(self, lx, ly):
        return self.ox + self.c * lx - self.s * ly, self.oy + self.s * lx + self.c * ly

    def sub(self, lx, ly, yaw=0.0, dz=0.0):
        x, y = self.w(lx, ly)
        return Frame(self.b, x, y, self.oz + dz, self.yaw + yaw)

    def box(self, key, mat, lx, ly, lz, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.w(lx, ly)
        self.b.box(key, mat, x, y, self.oz + lz, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def slab(self, key, mat, lx0, lx1, ly0, ly1, lz0, lz1):
        self.box(key, mat, (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0, (lz0 + lz1) / 2.0,
                 abs(lx1 - lx0), abs(ly1 - ly0), abs(lz1 - lz0))

    def cyl(self, key, mat, lx, ly, z0, z1, r):
        x, y = self.w(lx, ly)
        self.b.cyl(key, mat, x, y, self.oz + z0, self.oz + z1, r)

    def ell(self, key, mat, lx, ly, lz, rx, ry, rz, yaw=0.0):
        x, y = self.w(lx, ly)
        self.b.ell(key, mat, x, y, self.oz + lz, rx, ry, rz, self.yaw + yaw)

    def mesh(self, key, sm, mats, lx, ly, lz, yaw=0.0, s=1.0, anchor="floor"):
        x, y = self.w(lx, ly)
        self.b.mesh(key, sm, mats, x, y, self.oz + lz, self.yaw + yaw, s, anchor)


# ------------------------------------------------------------------ towers already in the level
def actor_box(a):
    org, ext = a.get_actor_bounds(False)
    return (org.x - ext.x, org.x + ext.x, org.y - ext.y, org.y + ext.y, org.z - ext.z, org.z + ext.z)


def is_hidden_actor(a):
    comps = a.get_components_by_class(unreal.StaticMeshComponent)
    return bool(comps) and not any(c.is_visible() for c in comps)


def block_patterns(blocks):
    out = {}
    for b in blocks:
        forms = sorted({b.lower(), b.lower().replace("-", ""), b.lower().replace("-", "_")})
        out[b] = [re.compile(r"(?<![a-z0-9])" + re.escape(f) + r"(?![a-z0-9])") for f in forms]
    return out


def scan_towers():
    """One entry per block that carries a tower: downtown blocks (city_plan) from towx_/hqk_/bldk_/entx_
    actors grouped by the block named in the label, and Strip blocks (outskirts south district) from
    osoux_/stix_ tower-body instances grouped by the block each centre falls inside (their labels name no
    block, and their actors span the whole district). trace_only towers (the Strip) have their facade taken
    from traces only, never from bounds."""
    towers = []
    pats = block_patterns(CP.blocks())
    groups = {}
    for a in ea.get_all_level_actors():
        label = a.get_actor_label()
        if not label.startswith(DT_PREFIXES) or is_hidden_actor(a):
            continue
        low = label.lower()
        block = None
        for b, ps in pats.items():
            if any(p.search(low) for p in ps):
                block = b
                break
        if block is None:
            continue
        try:
            box = actor_box(a)
        except Exception as ex:  # noqa: BLE001
            log(f"tower scan: bounds failed for {label}: {ex}")
            continue
        g = groups.setdefault(block, {"parts": [], "labels": set()})
        g["parts"].append((label, box))
        g["labels"].add(label)
    for block in sorted(groups):
        g = groups[block]
        box = (min(p[1][0] for p in g["parts"]), max(p[1][1] for p in g["parts"]),
               min(p[1][2] for p in g["parts"]), max(p[1][3] for p in g["parts"]),
               min(p[1][4] for p in g["parts"]), max(p[1][5] for p in g["parts"]))
        towers.append({"block": block, "area": "downtown", "box": box, "labels": g["labels"],
                       "parts": g["parts"], "rect": CP.block(block), "trace_only": False,
                       "trust_traces": any(lab.startswith("towx_") for lab in g["labels"]),
                       "prefixes": DT_PREFIXES})

    strip_blocks = OP.district_blocks("south")
    rects = {b: OP.block(b) for b in strip_blocks}

    def strip_block_of(cx, cy):
        for b, r in rects.items():
            if r[0] - 200.0 <= cx <= r[1] + 200.0 and r[2] - 200.0 <= cy <= r[3] + 200.0:
                return b
        return None

    # Instance by instance: one district-wide ISM actor per part carries every Strip hotel's tower bodies,
    # so group each body instance's own box by the block its centre falls in (the city_clear scan's method).
    sgroups = {}
    n_inst = 0
    for a in ea.get_all_level_actors():
        label = a.get_actor_label()
        prefix = next((p for p in STRIP_PREFIXES if label.startswith(p)), None)
        if prefix is None or is_hidden_actor(a):
            continue
        key = label[len(prefix):]
        if not any(key == k or key.startswith(k + "_") for k in STRIP_TOWER_KEYS):
            continue
        added = False
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            sm = c.static_mesh
            if sm is None:
                continue
            bb = sm.get_bounding_box()
            lo, hi = bb.min, bb.max
            mid = unreal.Vector((lo.x + hi.x) / 2.0, (lo.y + hi.y) / 2.0, (lo.z + hi.z) / 2.0)
            corners = [unreal.Vector(x, y, z) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]
            for i in range(c.get_instance_count()):
                t = c.get_instance_transform(i, True)
                ctr = t.transform_location(mid)
                block = strip_block_of(ctr.x, ctr.y)
                if block is None:
                    continue
                pts = [t.transform_location(p) for p in corners]
                box = (min(p.x for p in pts), max(p.x for p in pts), min(p.y for p in pts),
                       max(p.y for p in pts), min(p.z for p in pts), max(p.z for p in pts))
                g = sgroups.setdefault(block, {"parts": [], "labels": set()})
                g["parts"].append((label, box))
                g["labels"].add(label)
                n_inst += 1
                added = True
        if not added:
            # A tower body carried as a plain (non-instanced) actor: its own bounds are the part.
            try:
                box = actor_box(a)
            except Exception:  # noqa: BLE001
                continue
            if box[1] - box[0] > 20000.0 or box[3] - box[2] > 20000.0:
                continue                      # district-wide actor, not one block's tower
            block = strip_block_of((box[0] + box[1]) / 2.0, (box[2] + box[3]) / 2.0)
            if block is not None:
                g = sgroups.setdefault(block, {"parts": [], "labels": set()})
                g["parts"].append((label, box))
                g["labels"].add(label)
                n_inst += 1
    log(f"strip tower scan: {n_inst} tower-body instances grouped into {len(sgroups)} blocks")
    for block in sorted(sgroups):
        g = sgroups[block]
        box = (min(p[1][0] for p in g["parts"]), max(p[1][1] for p in g["parts"]),
               min(p[1][2] for p in g["parts"]), max(p[1][3] for p in g["parts"]),
               min(p[1][4] for p in g["parts"]), max(p[1][5] for p in g["parts"]))
        towers.append({"block": block, "area": "strip", "box": box, "labels": g["labels"],
                       "parts": g["parts"], "rect": rects[block], "trace_only": True,
                       "trust_traces": True, "prefixes": STRIP_PREFIXES})
    return towers


def earlier_bridge_boxes():
    """Bounds of every earlier skybridge/sky-pool actor (wsbx_/pskx_), so a new bridge never lands on one."""
    out = []
    for a in ea.get_all_level_actors():
        label = a.get_actor_label()
        if not label.startswith(EARLIER_BRIDGE_PREFIXES) or is_hidden_actor(a):
            continue
        try:
            out.append((label, actor_box(a)))
        except Exception:  # noqa: BLE001
            continue
    return out


def facing_candidate(t1, t2):
    """(gap, axis, left, right, lat0, lat1) when the two towers face each other across a street, else None."""
    x0, x1, y0, y1 = t1["box"][:4]
    X0, X1, Y0, Y1 = t2["box"][:4]
    best = None
    ov = min(y1, Y1) - max(y0, Y0)
    if ov >= MIN_LAT:
        if x1 <= X0:
            gap, left, right = X0 - x1, t1, t2
        elif X1 <= x0:
            gap, left, right = x0 - X1, t2, t1
        else:
            gap = None
        if gap is not None and MIN_BASE_GAP <= gap <= MAX_BASE_GAP:
            best = (gap, "x", left, right, max(y0, Y0), min(y1, Y1))
    ov = min(x1, X1) - max(x0, X0)
    if ov >= MIN_LAT:
        if y1 <= Y0:
            gap, left, right = Y0 - y1, t1, t2
        elif Y1 <= y0:
            gap, right, left = y0 - Y1, t1, t2
        else:
            gap = None
        if gap is not None and MIN_BASE_GAP <= gap <= MAX_BASE_GAP:
            if best is None or gap < best[0]:
                best = (gap, "y", left, right, max(x0, X0), min(x1, X1))
    return best


def own_actors():
    return [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]


def trace_wall(clear, x, y, z, dx, dy, dist, ignore):
    """First hit from (x, y, z) along (dx, dy): (point, actor label) or None."""
    r = unreal.SystemLibrary.line_trace_single(clear.world, unreal.Vector(x, y, z),
                                               unreal.Vector(x + dx * dist, y + dy * dist, z),
                                               unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
                                               unreal.DrawDebugTrace.NONE, True)
    h = CC.hit_of(r)
    if h is None:
        return None
    t = h.to_tuple()
    if not t[0]:
        return None
    a = t[9] if len(t) > 9 else None
    return t[5], (a.get_actor_label() if a is not None else "")


def trace_hit_ok(tower, hit):
    """Whether a traced facade hit really belongs to this tower."""
    pt, label = hit
    if tower["trace_only"]:
        r = tower["rect"]
        return (label.startswith(tower["prefixes"])
                and r[0] - 800.0 <= pt.x <= r[1] + 800.0 and r[2] - 800.0 <= pt.y <= r[3] + 800.0)
    return label in tower["labels"]


def tower_wall_dt(clear, tower, z, axis, lower, gx, gy, ignore):
    """Downtown facade at height z: the outer edge of every part present at z, refined by a trace for
    towx_ towers (whose skin has collision)."""
    idx = 0 if axis == "x" else 2
    wall = None
    for _, box in tower["parts"]:
        if box[4] <= z <= box[5]:
            v = box[idx + 1] if lower else box[idx]
            wall = v if wall is None else (max(wall, v) if lower else min(wall, v))
    if wall is None:
        wall = tower["box"][idx + 1] if lower else tower["box"][idx]
    if tower["trust_traces"]:
        dx, dy = (-1.0, 0.0) if axis == "x" else (0.0, -1.0)
        if not lower:
            dx, dy = -dx, -dy
        hit = trace_wall(clear, gx, gy, z, dx, dy, 15000.0, ignore)
        if hit is not None and trace_hit_ok(tower, hit):
            return hit[0].x if axis == "x" else hit[0].y
    return wall


def tower_lateral(tower, z, axis):
    """The tower's lateral extent (across the bridge) at height z, from the parts present there."""
    li = 2 if axis == "x" else 0
    lo = hi = None
    for _, box in tower["parts"]:
        if box[4] <= z <= box[5]:
            lo = box[li] if lo is None else min(lo, box[li])
            hi = box[li + 1] if hi is None else max(hi, box[li + 1])
    if lo is None:
        lo, hi = tower["box"][li], tower["box"][li + 1]
    return lo, hi


def probe_at(clear, axis, left, right, deck, lat, gx0, gy0, ignore):
    """Walls of the two towers over the whole bridge section at this deck height and lateral line:
    (facade gap, wall_lo, wall_hi, (left spread, right spread)) or None when a flat portal would not meet
    both facades cleanly."""
    walls = []
    spreads = []
    for tower, lower in ((left, True), (right, False)):
        if tower["trace_only"]:
            # Traces at three laterals across the tube width, five heights up the portal: all must hit
            # this tower and agree within STRIP_WALL_TOL, or a flat end would gap or poke through.
            per_z = []
            for dz in (-10.0, 80.0, 170.0, 260.0, 350.0):
                z = deck + dz
                hits = []
                for off in (-HW + 140.0, 0.0, HW - 140.0):
                    if axis == "x":
                        gx, gy = gx0, lat + off
                        dx, dy = (-1.0, 0.0) if lower else (1.0, 0.0)
                    else:
                        gx, gy = lat + off, gy0
                        dx, dy = (0.0, -1.0) if lower else (0.0, 1.0)
                    hit = trace_wall(clear, gx, gy, z, dx, dy, 15000.0, ignore)
                    if hit is None or not trace_hit_ok(tower, hit):
                        return None
                    hits.append(hit[0].x if axis == "x" else hit[0].y)
                if max(hits) - min(hits) > STRIP_WALL_TOL:
                    return None
                per_z.append(max(hits) if lower else min(hits))
            if max(per_z) - min(per_z) > STRIP_WALL_TOL:
                return None
            walls.append(max(per_z) if lower else min(per_z))
            spreads.append(max(per_z) - min(per_z))
        else:
            l_lo, l_hi = tower_lateral(tower, deck, axis)
            if not (l_lo + 50.0 <= lat - HW and lat + HW <= l_hi - 50.0):
                return None      # the tube's full width would not land on this tower at this height
            per_z = []
            dz = -20.0
            while dz <= 360.0 + 0.1:
                z = deck + dz
                lo, hi = tower_lateral(tower, z, axis)
                if not (lo + 50.0 <= lat - HW and lat + HW <= hi - 50.0):
                    return None
                if axis == "x":
                    gx, gy = gx0, lat
                else:
                    gx, gy = lat, gy0
                per_z.append(tower_wall_dt(clear, tower, z, axis, lower, gx, gy, ignore))
                dz += 40.0
            walls.append(max(per_z) if lower else min(per_z))
            spreads.append(max(per_z) - min(per_z))
    lf, rf = walls
    return rf - lf, lf - EMBED, rf + EMBED, (spreads[0], spreads[1])


def probe_pair(clear, cand):
    """Wall positions at bridge height from real parts/traces. None when the pair can never carry a bridge;
    a dict with `strict` True when the walls at bridge height are the 25-60 m the job asks for."""
    base_gap, axis, left, right, lat0, lat1 = cand
    lb, rb = left["box"], right["box"]
    if axis == "x":
        gx0, gy0 = (lb[1] + rb[0]) / 2.0, (lat0 + lat1) / 2.0
    else:
        # pass 1 fix: the gap midpoint on the y axis is between the left tower's y-max and the right
        # tower's y-min (rb[2]); rb[1] is the right tower's x-max and put the traces in the wrong place
        gx0, gy0 = (lat0 + lat1) / 2.0, (lb[3] + rb[2]) / 2.0
    gz_box = min(lb[4], rb[4])
    gz = clear.ground(gx0, gy0, z_top=G + 2000.0)
    if gz is None or not (gz_box - 3000.0 <= gz <= gz_box + 1500.0):
        gz = gz_box                      # street trace found nothing usable here; the towers' own bases stand
        # (a Strip tower body starts at its podium roof, about a podium height above the street: the
        # 3000 cm window above still accepts the real street trace on those blocks)
    min_h_dt = MIN_TOWER_H_STRIP if "strip" in (left["area"], right["area"]) else MIN_TOWER_H_DT
    h_lo, h_hi = lb[5] - gz, rb[5] - gz
    if h_lo <= min_h_dt or h_hi <= min_h_dt:
        return None
    ignore = own_actors()
    # Lateral lines to try: the overlap centre for downtown pairs; centre and offsets for pairs with a
    # traced Strip facade, whose tower slab may sit anywhere across its block.
    centre = (lat0 + lat1) / 2.0
    if left["trace_only"] or right["trace_only"]:
        lats = []
        for off in (0.0, -700.0, 700.0, -1400.0, 1400.0):
            lat = centre + off
            if lat0 + HW + 150.0 <= lat <= lat1 - HW - 150.0 and all(abs(lat - v) > 10.0 for v in lats):
                lats.append(lat)
    else:
        l_l0, l_l1 = tower_lateral(left, gz + 0.55 * min(h_lo, h_hi), axis)
        r_l0, r_l1 = tower_lateral(right, gz + 0.55 * min(h_lo, h_hi), axis)
        ov0, ov1 = max(l_l0, r_l0, lat0), min(l_l1, r_l1, lat1)
        if ov1 - ov0 < 2 * HW + 200.0:
            return None
        lats = [(ov0 + ov1) / 2.0]
    base = 0.52 + 0.16 * hash01(left["block"] + "|" + right["block"])
    fracs = []
    for f in (base, 0.55, 0.65, 0.75):
        if all(abs(f - v) > 0.01 for v in fracs):
            fracs.append(f)
    best = None
    for frac in fracs:
        deck = gz + frac * min(h_lo, h_hi)
        for lat in lats:
            got = probe_at(clear, axis, left, right, deck, lat, gx0, gy0, ignore)
            if got is None:
                continue
            gap, wall_lo, wall_hi, spread = got
            if gap < MIN_GAP or gap > MAX_SPAN:
                continue
            cand_ = {"axis": axis, "left": left, "right": right, "lat": lat, "ground": gz, "deck": deck,
                     "wall_lo": wall_lo, "wall_hi": wall_hi, "gap": gap, "frac": frac,
                     "h_lo": h_lo, "h_hi": h_hi, "base_gap": base_gap, "strict": gap <= MAX_GAP,
                     "spread": spread,
                     "area": "strip" if "strip" in (left["area"], right["area"]) else "downtown"}
            if cand_["strict"]:
                return cand_
            if best is None or gap < best["gap"]:
                best = cand_
    return best


def boxes_overlap(a, b, margin=0.0):
    return (a[0] - margin < b[1] and b[0] - margin < a[1] and a[2] - margin < b[3] and b[2] - margin < a[3]
            and a[4] < b[5] and b[4] < a[5])


def corridor_plan_box(pair):
    """Wall-to-wall plan+z box of the finished bridge (for overlap tests against earlier bridges)."""
    if pair["axis"] == "x":
        return (pair["wall_lo"], pair["wall_hi"], pair["lat"] - HW - 100.0, pair["lat"] + HW + 100.0,
                pair["deck"] - TRUSS_H - 60.0, pair["deck"] + ROOF_TOP + 60.0)
    return (pair["lat"] - HW - 100.0, pair["lat"] + HW + 100.0,
            pair["wall_lo"], pair["wall_hi"], pair["deck"] - TRUSS_H - 60.0, pair["deck"] + ROOF_TOP + 60.0)


def hits_earlier_bridge(pair, earlier):
    box = corridor_plan_box(pair)
    for label, eb in earlier:
        if boxes_overlap(box, eb, margin=100.0):
            return label
    return None


def choose_pairs(clear, towers, earlier, allow_wide=False):
    """Best non-overlapping tower pairs, taken alternating downtown/Strip so both areas are served.
    Strict pass: walls 25-60 m apart at bridge height. With allow_wide (only when the strict pass finds
    fewer than MIN_BRIDGES_WIDE) a pair whose plan gaps are 25-60 m counts too, even when the towers set
    back with height: the span at bridge height is then longer than the gap at the street."""
    cands = []
    for i, t1 in enumerate(towers):
        for t2 in towers[i + 1:]:
            cand = facing_candidate(t1, t2)
            if cand is None:
                continue
            if allow_wide and not (MIN_GAP <= cand[0] <= MAX_GAP):
                continue
            probed = probe_pair(clear, cand)
            if probed is not None and (probed["strict"] or allow_wide):
                if hits_earlier_bridge(probed, earlier):
                    continue
                cands.append(probed)
    cands.sort(key=lambda c: (not c["strict"], abs(c["gap"] - 4200.0), -min(c["h_lo"], c["h_hi"]),
                              c["left"]["block"], c["right"]["block"]))
    pools = {"downtown": [c for c in cands if c["area"] == "downtown"],
             "strip": [c for c in cands if c["area"] == "strip"]}
    chosen = []
    used = set()
    boxes = []
    idx = {"downtown": 0, "strip": 0}
    turn = "downtown"
    while len(chosen) < MAX_BRIDGES:
        pool = pools[turn]
        picked = None
        while idx[turn] < len(pool):
            c = pool[idx[turn]]
            idx[turn] += 1
            if c["left"]["block"] in used or c["right"]["block"] in used:
                continue
            box = corridor_plan_box(c)
            if any(boxes_overlap(box, other) for other in boxes):
                continue
            picked = c
            break
        if picked is not None:
            chosen.append(picked)
            used.add(picked["left"]["block"])
            used.add(picked["right"]["block"])
            boxes.append(corridor_plan_box(picked))
        turn = "strip" if turn == "downtown" else "downtown"
        if idx["downtown"] >= len(pools["downtown"]) and idx["strip"] >= len(pools["strip"]):
            break
    return chosen


# ------------------------------------------------------------------ interior furniture
def lounge_chair(g, M, lx, ly, mat):
    """A real lounge armchair (project mesh, faces +x of its sub-frame) with a drink table beside it."""
    c = g.sub(lx, ly, 0.0)
    c.mesh("armchair", MESH_ARMCHAIR, [mat], 0.0, 0.0, 2.0, 0.0, 1.0, "floor")
    ty = 44.0 if ly >= 0.0 else -44.0          # the table goes on the outside of the pair, never between them
    c.cyl("chair_table_base", M["steel"], -14.0, ty, 2.0, 4.5, 15.0)
    c.cyl("chair_table_stem", M["steel"], -14.0, ty, 4.5, 52.0, 2.0)
    c.cyl("chair_table_top", M["marble"], -14.0, ty, 52.0, 55.0, 15.0)
    c.cyl("chair_drink_glass", M["glass"], -14.0, ty, 55.0, 66.0, 3.5)


def side_table(g, M, lx, ly, h=55.0, r=28.0):
    g.cyl("table_base", M["dark"], lx, ly, 2.0, 5.0, r * 0.7)
    g.cyl("table_stem", M["steel"], lx, ly, 5.0, h - 4.0, 3.0)
    g.cyl("table_top", M["marble"], lx, ly, h - 4.0, h, r)
    g.cyl("table_candle_base", M["black"], lx, ly, h, h + 1.0, 5.0)
    g.cyl("table_candle", M["glow"], lx, ly, h + 1.0, h + 8.0, 3.0)


def sofa_group(g, M):
    """A real three-seat sofa facing the bar side, a coffee table in front of it, on a round rug."""
    g.mesh("rug", MESH_RUG, [M["green"]], 16.0, 0.0, 2.0, 0.0, 1.0, "floor")
    # kt_furn_sofa_lounge: 210 x 90 x 90, pivot at the floor, its seat faces +y at yaw 0, so -90 faces this frame +x
    g.mesh("sofa", MESH_SOFA, [M["fabric"]], 0.0, 0.0, 2.0, -90.0, 1.0, "floor")
    g.slab("coffee_table", M["marble"], 90.0, 148.0, -70.0, 70.0, 36.0, 40.0)
    g.slab("coffee_table_apron", M["dark"], 96.0, 142.0, -64.0, 64.0, 30.0, 36.0)
    for sx in (98.0, 138.0):
        for sy in (-60.0, 60.0):
            g.slab("coffee_table_leg", M["steel"], sx - 2.0, sx + 2.0, sy - 2.0, sy + 2.0, 2.0, 30.0)
    g.slab("coffee_table_shelf", M["dark"], 96.0, 142.0, -58.0, 58.0, 12.0, 15.0)
    g.slab("coffee_book", M["green"], 104.0, 126.0, -40.0, 4.0, 40.0, 44.0)
    g.slab("coffee_book2", M["quartz"], 106.0, 122.0, -34.0, -2.0, 44.0, 47.0)
    g.cyl("coffee_bowl", M["quartz"], 132.0, 36.0, 40.0, 48.0, 10.0)
    g.cyl("coffee_candle", M["glow"], 132.0, 36.0, 48.0, 54.0, 3.0)
    # pass 2: the real kit floor lamp (kt_furn_lamp_floor, 180 cm, pivot at the floor, kit materials)
    # in the same spot the cylinder stack was; the lounge is lit by the cove and downlights either way
    g.mesh("lamp", MESH_LAMP, None, -78.0, 132.0, 2.0, 0.0, 1.0, "floor")


def planter(g, M, lx, ly, w=120.0, d=60.0, h=52.0):
    """A limestone planter with a steel cap, black-stone soil and real shrubs."""
    g.slab("planter_front", M["stone_light"], lx - w / 2.0, lx + w / 2.0, ly - d / 2.0, ly - d / 2.0 + 5.0, 2.0, h)
    g.slab("planter_back", M["stone_light"], lx - w / 2.0, lx + w / 2.0, ly + d / 2.0 - 5.0, ly + d / 2.0, 2.0, h)
    for s in (-1.0, 1.0):
        xa = lx - w / 2.0 if s < 0 else lx + w / 2.0 - 5.0
        g.slab("planter_side", M["stone_light"], xa, xa + 5.0, ly - d / 2.0 + 5.0, ly + d / 2.0 - 5.0, 2.0, h)
    for d0, d1 in ((ly - d / 2.0, ly - d / 2.0 + 6.0), (ly + d / 2.0 - 6.0, ly + d / 2.0)):
        g.slab("planter_cap", M["steel"], lx - w / 2.0, lx + w / 2.0, d0, d1, h, h + 3.0)
    for x0, x1 in ((lx - w / 2.0, lx - w / 2.0 + 6.0), (lx + w / 2.0 - 6.0, lx + w / 2.0)):
        g.slab("planter_cap", M["steel"], x0, x1, ly - d / 2.0 + 6.0, ly + d / 2.0 - 6.0, h, h + 3.0)
    g.slab("planter_soil", M["soil"], lx - w / 2.0 + 5.0, lx + w / 2.0 - 5.0,
           ly - d / 2.0 + 5.0, ly + d / 2.0 - 5.0, 2.0, h - 4.0)
    for i, dx in enumerate((-w / 3.0, 0.0, w / 3.0)):
        g.mesh("planter_shrub", MESH_SHRUB, [M["leaf"] if i % 2 else M["leaf2"]],
               lx + dx, ly, h - 4.0, 40.0 * i, 0.55, "floor")


def bar_fitout(g, M, length, side):
    """A marble-topped bar against one glass side: fluted lit front, back bar with mirror, lit shelves,
    bottles and glassware, taps, an ice well, stools and globe pendants on a track."""
    x0, x1 = -length / 2.0, length / 2.0
    y_front = side * 150.0            # the customer side
    y_back = side * 220.0             # toward the glass; bartender gap runs to the back bar at ~315
    g.slab("bar_body", M["stone"], x0, x1, min(y_front, y_back), max(y_front, y_back), 2.0, 102.0)
    n_f = max(6, int(length / 16.0))
    for k in range(n_f):
        fx = x0 + 5.0 + k * (length - 10.0) / max(1, n_f - 1)
        g.slab("bar_flute", M["dark"], fx - 2.5, fx + 2.5, y_front - side * 4.0, y_front, 8.0, 96.0)
    g.slab("bar_front_glow", M["glow"], x0 + 4.0, x1 - 4.0, y_front - side * 1.5, y_front - side * 0.5, 34.0, 92.0)
    g.slab("bar_top", M["marble"], x0 - 6.0, x1 + 6.0, min(y_front, y_back) - 8.0,
           max(y_front, y_back) + 8.0, 102.0, 108.0)
    g.slab("bar_nosing", M["marble"], x0 - 6.0, x1 + 6.0, y_front - side * 10.0,
           y_front - side * 4.0, 108.0, 110.0)
    g.slab("bar_footrail", M["steel"], x0 + 4.0, x1 - 4.0, y_front - side * 26.0 - 2.0,
           y_front - side * 26.0 + 2.0, 22.0, 26.0)
    for k in range(4):
        fx = x0 + 12.0 + k * (length - 24.0) / 3.0
        g.slab("bar_footrail_bracket", M["steel"], fx - 2.0, fx + 2.0,
               min(y_front, y_front - side * 26.0), max(y_front, y_front - side * 26.0), 23.0, 25.0)
    # back bar against the glass: cabinet, top, mirror, lit shelves, bottles and glassware
    y_bb0, y_bb1 = side * 315.0, side * 345.0
    g.slab("backbar_cabinet", M["dark"], x0, x1, min(y_bb0, y_bb1), max(y_bb0, y_bb1), 2.0, 92.0)
    g.slab("backbar_top", M["marble"], x0 - 2.0, x1 + 2.0, y_bb0 - side * 6.0, y_bb1 + side * 2.0, 92.0, 98.0)
    g.slab("backbar_mirror", M["glass_dark"], x0 + 2.0, x1 - 2.0, side * (HW - 38.0), side * (HW - 35.0),
           98.0, 182.0)
    g.slab("backbar_panel", M["black"], x0, x1, side * (HW - 30.0), side * (HW - 27.0), 98.0, 184.0)
    for zs in (128.0, 176.0):
        g.slab("backbar_shelf", M["steel"], x0, x1, side * (HW - 52.0), side * (HW - 36.0), zs, zs + 3.0)
        g.slab("backbar_led", M["strip"], x0, x1, side * (HW - 37.0), side * (HW - 35.0), zs - 1.5, zs - 0.5)
        n_b = max(3, int(length / 90.0))
        for k in range(n_b):
            bx = x0 + 20.0 + k * (length - 40.0) / max(1, n_b - 1)
            # pass 2: the real lathed kit bottle (32 cm, pivot at the floor) in bottle-glass materials,
            # standing on the shelf; the old cylinders used the teal linen fabric on a bottle
            key = ("bottle_clear", "bottle_green", "bottle_blue")[(k + int(zs)) % 3]
            g.mesh("bottle", MESH_BOTTLE, [M[key]], bx, side * (HW - 44.0), zs + 3.0, 0.0, 1.0, "floor")
            if k % 2 == 0:
                g.cyl("glassware", M["glass"], bx + 12.0, side * (HW - 42.0), zs + 3.0, zs + 15.0, 2.6)
    # taps and an ice well on the bar top
    for tx in (x0 + 70.0, 0.0, x1 - 70.0):
        g.cyl("tap_base", M["steel"], tx, y_front + side * 30.0, 108.0, 112.0, 4.0)
        g.cyl("tap_column", M["steel"], tx, y_front + side * 30.0, 112.0, 132.0, 2.0)
        g.box("tap_handle", M["dark"], tx, y_front + side * 30.0, 138.0, 3.0, 3.0, 14.0, pitch=25.0)
    iw0, iw1 = sorted((y_front + side * 22.0, y_front + side * 52.0))
    g.slab("ice_well", M["black"], 46.0, 114.0, iw0 + 4.0, iw1 - 4.0, 108.0, 108.5)
    for yy0, yy1 in ((iw0, iw0 + 4.0), (iw1 - 4.0, iw1)):
        g.slab("ice_well_rim", M["steel"], 40.0, 120.0, yy0, yy1, 108.0, 108.6)
    for xx0, xx1 in ((40.0, 46.0), (114.0, 120.0)):
        g.slab("ice_well_rim", M["steel"], xx0, xx1, iw0 + 4.0, iw1 - 4.0, 108.0, 108.6)
    # pass 2: the bartender's tools on the top - a steel shaker, two filled tumblers, a leaning menu card
    g.cyl("shaker_body", M["steel"], x0 + 38.0, y_front + side * 30.0, 108.0, 124.0, 4.4)
    g.cyl("shaker_cap", M["dark"], x0 + 38.0, y_front + side * 30.0, 124.0, 128.0, 3.0)
    for k, (px2, py2) in enumerate(((x1 - 150.0, y_front + side * 24.0), (x1 - 126.0, y_front + side * 38.0))):
        g.cyl("tumbler", M["glass"], px2, py2, 108.0, 118.0, 3.6)
        g.cyl("tumbler_drink", M["bottle_green"] if k == 0 else M["bottle_blue"],
              px2, py2, 108.5, 116.0, 3.0)
    g.box("menu_card", M["dark"], x1 - 40.0, y_front - side * 2.0, 116.0, 17.0, 2.0, 16.0, pitch=-12.0)
    # a light track over the bar, hung from the ceiling, carrying the pendants; stools on the customer side
    y_track = side * 185.0
    g.slab("bar_light_track", M["steel"], x0, x1, y_track - 3.0, y_track + 3.0, 292.0, 296.0)
    n_st = max(2, int(length / 170.0))
    for k in range(n_st + 1):
        rx = x0 + 20.0 + k * (length - 40.0) / max(1, n_st)
        g.cyl("bar_track_rod", M["steel"], rx, y_track, 296.0, 308.0, 1.2)
    for k in range(n_st):
        sx = x0 + 30.0 + k * (length - 60.0) / max(1, n_st - 1)
        # pass 1 fix: the kit stool faces +x at yaw 0; turn it to face the bar (local +y * side),
        # not along the bar
        g.mesh("stool", MESH_STOOL, [M["leather"]], sx, y_front - side * 58.0, 2.0, 90.0 * side, 1.0, "floor")
    n_pd = max(2, int(length / 240.0))
    for k in range(n_pd):
        px = x0 + 20.0 + k * (length - 40.0) / max(1, n_pd - 1)
        g.mesh("pendant", MESH_GLOBE, None, px, y_track, 292.0, 0.0, 0.55, "top")


# ------------------------------------------------------------------ one bridge
def build_bridge(b, M, pair, name, idx):
    """Queue one bridge into batch b. Returns (name text placement) for the caller to spawn after flush."""
    axis = pair["axis"]
    yaw = 0.0 if axis == "x" else 90.0
    wall_lo, wall_hi = pair["wall_lo"], pair["wall_hi"]
    span = wall_hi - wall_lo
    f = Frame(b, wall_lo, pair["lat"], pair["deck"], yaw)
    n_bays = max(3, int(round(span / BAY)))
    bay = span / n_bays
    layout = hash01(name + "|layout")
    side = 1.0 if hash01(name + "|side") < 0.5 else -1.0
    bar_cx = span * (0.36 if layout < 0.5 else 0.64)
    panel_cx = span * (0.64 if layout < 0.5 else 0.36)
    px0, px1 = panel_cx - PANEL_L / 2.0, panel_cx + PANEL_L / 2.0
    py0, py1 = -PANEL_W / 2.0, PANEL_W / 2.0

    # ---- deck: slab in segments leaving the glass panel opening, edge beams, paving, thresholds
    f.slab("floor_slab_west", M["concrete"], 0.0, px0 - 16.0, -HW + 20.0, HW - 20.0, -28.0, 0.0)
    f.slab("floor_slab_east", M["concrete"], px1 + 16.0, span, -HW + 20.0, HW - 20.0, -28.0, 0.0)
    for s in (-1.0, 1.0):
        f.slab("floor_slab_side", M["concrete"], px0 - 16.0, px1 + 16.0,
               s * (PANEL_W / 2.0 + 16.0), s * (HW - 20.0), -28.0, 0.0)
        f.slab("edge_beam", M["dark"], 0.0, span, s * (HW - 20.0), s * HW, -56.0, 0.0)
    f.slab("paving_west", M["stone"], 40.0, px0 - 16.0, -HW + 12.0, HW - 12.0, -2.0, 2.0)
    f.slab("paving_east", M["stone"], px1 + 16.0, span - 40.0, -HW + 12.0, HW - 12.0, -2.0, 2.0)
    for s in (-1.0, 1.0):
        f.slab("paving_side", M["stone"], px0 - 16.0, px1 + 16.0,
               s * (PANEL_W / 2.0 + 16.0), s * (HW - 12.0), -2.0, 2.0)
    for i in range(1, int((span - 80.0) / 250.0) + 1):
        x = 40.0 + i * 250.0
        if x < span - 44.0 and not (px0 - 20.0 <= x <= px1 + 20.0):
            f.slab("paving_joint", M["dark"], x - 0.5, x + 0.5, -HW + 12.0, HW - 12.0, 1.6, 2.4)
    for s in (-1.0, 1.0):
        f.slab("paving_joint", M["dark"], 40.0, span - 40.0, s * (HW - 14.0), s * (HW - 12.0), 1.6, 2.4)
    for x0, x1 in ((4.0, 40.0), (span - 40.0, span - 4.0)):
        f.slab("entry_plate", M["steel"], x0, x1, -HW + 12.0, HW - 12.0, 2.0, 3.2)

    # ---- glass floor panel: steel frame proud of the paving, glass just above deck level, beams below
    for s in (-1.0, 1.0):
        f.slab("panel_frame_long", M["steel"], px0 - 16.0, px1 + 16.0,
               s * PANEL_W / 2.0, s * (PANEL_W / 2.0 + 16.0), 0.0, 5.0)
        f.slab("panel_glow_under", M["glow"], px0, px1,
               s * (PANEL_W / 2.0 + 16.0), s * (PANEL_W / 2.0 + 20.0), -14.0, -10.0)
        f.slab("panel_etch", M["glow_white"], px0 + 10.0, px1 - 10.0, s * 92.0, s * 98.0, 2.6, 3.1)
    for e0, e1 in ((px0 - 16.0, px0), (px1, px1 + 16.0)):
        f.slab("panel_frame_cross", M["steel"], e0, e1, py0, py1, 0.0, 5.0)
    f.slab("panel_glass", M["glass"], px0, px1, py0, py1, -4.0, 2.6)
    f.slab("panel_spine", M["dark"], px0, px1, -18.0, 18.0, -108.0, -64.0)
    for bx in (px0 + 40.0, panel_cx, px1 - 40.0):
        f.slab("panel_crossbeam", M["steel"], bx - 8.0, bx + 8.0, -HW + 40.0, HW - 40.0, -112.0, -68.0)
    for bx in (px0 + 40.0, panel_cx, px1 - 40.0):
        f.cyl("panel_uplight", M["glow"], bx, 0.0, -64.0, -58.0, 9.0)

    # ---- deck edge: stone fascia outside, black reveal
    for s in (-1.0, 1.0):
        f.slab("deck_fascia", M["stone_light"], 0.0, span, s * HW, s * (HW + 6.0), -52.0, 0.0)
        f.slab("deck_reveal", M["black"], 0.0, span, s * (HW + 6.0), s * (HW + 9.0), -44.0, -12.0)

    # ---- side walls: stone sill, two glass bands, steel midrail and head, mullions with black caps
    for s in (-1.0, 1.0):
        f.slab("sill", M["stone_light"], 0.0, span, s * (HW - 14.0), s * HW, 0.0, 12.0)
        f.slab("sill_trim", M["dark"], 0.0, span, s * (HW - 14.0), s * (HW - 4.0), 12.0, 18.0)
        f.slab("sill_cove", M["glow"], 8.0, span - 8.0, s * (HW - 16.0), s * (HW - 14.0), 2.4, 3.2)
        f.slab("midrail", M["steel"], 0.0, span, s * (HW - 10.0), s * (HW - 2.0), 158.0, 166.0)
        f.slab("head_channel", M["steel"], 0.0, span, s * (HW - 12.0), s * (HW - 2.0), 300.0, 312.0)
        for i in range(n_bays):
            f.slab("side_glass_low", M["glass"], i * bay + 4.0, (i + 1) * bay - 4.0,
                   s * (HW - 6.0), s * (HW - 3.0), 18.0, 158.0)
            f.slab("side_glass_up", M["skylight"], i * bay + 4.0, (i + 1) * bay - 4.0,
                   s * (HW - 6.0), s * (HW - 3.0), 166.0, 300.0)
        for i in range(n_bays + 1):
            x = i * bay
            f.slab("mullion", M["steel"], max(0.0, x - 4.0), min(span, x + 4.0),
                   s * (HW - 10.0), s * (HW - 2.0), 12.0, 312.0)
            f.slab("mullion_cap", M["black"], max(0.0, x - 2.0), min(span, x + 2.0),
                   s * (HW - 12.0), s * (HW - 10.0), 12.0, 312.0)

    # ---- flat roof: steel fascia, dark slab, skylight strips, lit ceiling cove and downlights
    for s in (-1.0, 1.0):
        f.slab("roof_fascia_side", M["dark"], 0.0, span, s * (HW - 4.0), s * (HW + 8.0), 324.0, 356.0)
        f.slab("skylight_strip", M["skylight"], 24.0, span - 24.0, s * 120.0, s * 280.0, 356.0, 358.5)
        f.slab("ceiling_cove", M["glow"], 8.0, span - 8.0, s * (HW - 52.0), s * (HW - 44.0), 302.0, 306.0)
    # pass 2: dark glazing bars over the skylight strips on every other mullion line, so the roof
    # reads as a grid of panes, not one sheet; bars sit 1 cm proud of the glass, bedded in the slab
    for i in range(2, n_bays, 2):
        x = i * bay
        for s in (-1.0, 1.0):
            f.slab("skylight_bar", M["dark"], x - 4.0, x + 4.0, s * 118.0, s * 282.0, 355.5, 359.5)
    for e0, e1 in ((0.0, 16.0), (span - 16.0, span)):
        f.slab("roof_fascia_end", M["dark"], e0, e1, -HW, HW, 324.0, 356.0)
    f.slab("roof_slab", M["black"], 16.0, span - 16.0, -HW + 8.0, HW - 8.0, 344.0, 356.0)
    f.slab("ceiling", M["stone_light"], 8.0, span - 8.0, -HW + 36.0, HW - 36.0, 306.0, 312.0)
    for i in range(n_bays):
        x = (i + 0.5) * bay
        f.cyl("downlight_trim", M["dark"], x, 0.0, 300.0, 306.0, 7.0)
        f.cyl("downlight", M["glow"], x, 0.0, 296.0, 300.0, 5.0)

    # ---- portals: dark frame flush inside each tower wall, steel jambs, lit exit sign
    for end in (0.0, span):
        xa, xb = (6.0, 26.0) if end == 0.0 else (span - 26.0, span - 6.0)
        for s in (-1.0, 1.0):
            f.slab("portal_post", M["dark"], xa, xb, s * (HW - 28.0), s * (HW - 14.0), 2.0, 312.0)
            f.slab("portal_jamb", M["steel"], xa, xb, s * (HW - 14.0), s * (HW - 9.0), 2.0, 304.0)
        f.slab("portal_header", M["dark"], xa, xb, -HW + 14.0, HW - 14.0, 292.0, 312.0)
        sx0, sx1 = (26.0, 32.0) if end == 0.0 else (span - 32.0, span - 26.0)
        f.slab("exit_sign", M["glow_white"], sx0, sx1, -55.0, 55.0, 268.0, 288.0)

    # ---- under-deck girders: deep edge beams, bottom chords, posts, alternating diagonals, cross beams.
    # pass 2 fix: the girder was one solid slab from -200 to -56, which swallowed the chord, posts and
    # diagonals whole (invisible, and it read as a steel block); it is now the top flange, the web opens
    # between it and the existing bottom chord, and the gussets and glow strip are moved onto the chord
    # faces so nothing floats. Same place, same depth envelope, same y bands.
    nodes = list(range(n_bays + 1))
    for s in (-1.0, 1.0):
        f.slab("girder", M["steel"], 0.0, span, s * (HW - 64.0), s * (HW - 36.0), -80.0, -56.0)
        f.slab("girder_chord", M["dark"], 0.0, span, s * (HW - 60.0), s * (HW - 40.0), -TRUSS_H, -176.0)
        f.slab("girder_glow", M["glow"], 24.0, span - 24.0, s * (HW - 40.0), s * (HW - 36.0), -190.0, -186.0)
        for i in nodes:
            x = min(span - 9.0, max(9.0, i * bay))
            f.slab("girder_post", M["steel"], x - 9.0, x + 9.0, s * (HW - 60.0), s * (HW - 40.0), -176.0, -56.0)
            f.slab("girder_gusset", M["dark"], x - 14.0, x + 14.0, s * (HW - 64.0), s * (HW - 59.0), -196.0, -174.0)
        rise = TRUSS_H - 80.0
        for k in range(n_bays):
            run = bay
            pitch = math.degrees(math.atan2(rise, run))
            ln = math.hypot(run, rise)
            cx = min(span - ln / 2.0, max(ln / 2.0, (k + 0.5) * bay))
            f.box("girder_diag", M["steel"], cx, s * (HW - 50.0), -176.0 + rise / 2.0,
                  ln, 14.0, 14.0, pitch=(1.0 if k % 2 == 0 else -1.0) * pitch)
    for i in nodes:
        x = min(span - 7.0, max(7.0, i * bay))
        f.slab("cross_beam", M["steel"], x - 7.0, x + 7.0, -HW + 36.0, HW - 36.0, -84.0, -28.0)
        if i % 2 == 0:
            f.slab("cross_brace", M["steel"], x - 7.0, x + 7.0, -HW + 36.0, HW - 36.0, -TRUSS_H + 20.0, -TRUSS_H + 38.0)

    # ---- warm lines along the deck edge, clear of the glass panel
    for s in (-1.0, 1.0):
        f.slab("edge_glow_west", M["glow"], 44.0, px0 - 24.0, s * (HW - 50.0), s * (HW - 46.0), 1.6, 6.0)
        f.slab("edge_glow_east", M["glow"], px1 + 24.0, span - 44.0, s * (HW - 50.0), s * (HW - 46.0), 1.6, 6.0)
        f.slab("edge_glow_side", M["glow"], px0 - 16.0, px1 + 16.0,
               s * (PANEL_W / 2.0 + 24.0), s * (PANEL_W / 2.0 + 28.0), 1.6, 6.0)

    # ---- the lounge bar and the name sign above its back bar
    bar_len = min(760.0, span * 0.38)
    bar_fitout(f.sub(bar_cx, 0.0, 0.0), M, bar_len, side)
    lounge_side = -side
    face = side * 90.0
    # lounge groups on the opposite side, kept clear of the glass panel footprint
    group_xs = [span * v for v in (0.18, 0.50, 0.82) if abs(span * v - panel_cx) > PANEL_L / 2.0 + 210.0]
    for k, gx in enumerate(group_xs):
        g = f.sub(gx, lounge_side * (HW - 165.0), face)
        if k % 2 == 0:
            sofa_group(g, M)
        else:
            for s in (-1.0, 1.0):
                lounge_chair(g, M, 6.0, s * 86.0, M["leather"] if s > 0 else M["fabric"])
            side_table(g, M, 6.0, 0.0)
    for ex in (170.0, span - 170.0):
        for py in (-HW + 80.0, HW - 80.0):
            planter(f, M, ex, py)
    # name panel mounted on the back bar's back panel, framed, lit backing, text facing the lounge
    ax0, ax1 = bar_cx - 260.0, bar_cx + 260.0
    f.slab("name_mount", M["dark"], ax0 + 20.0, ax1 - 20.0, side * (HW - 30.0), side * (HW - 26.0), 184.0, 232.0)
    for z0, z1 in ((232.0, 242.0), (268.0, 278.0)):
        f.slab("name_frame", M["dark"], ax0, ax1, side * (HW - 28.0), side * (HW - 24.0), z0, z1)
    for x0, x1 in ((ax0, ax0 + 10.0), (ax1 - 10.0, ax1)):
        f.slab("name_frame", M["dark"], x0, x1, side * (HW - 28.0), side * (HW - 24.0), 232.0, 278.0)
    f.slab("name_back", M["glow"], ax0 + 10.0, ax1 - 10.0, side * (HW - 27.5), side * (HW - 26.5), 242.0, 268.0)
    tx, ty = f.w(bar_cx, side * (HW - 31.0))
    text_info = (f"name_{idx}", name, tx, ty, pair["deck"] + 255.0, f.yaw - 90.0 * side, 34.0,
                 unreal.Color(r=255, g=232, b=196, a=255))
    count("bridge")
    count("bay", n_bays)
    log(f"bridge {name} [{pair['area']}]: {pair['left']['block']} to {pair['right']['block']} ({axis}), "
        f"span {span / 100.0:.1f} m, deck z {pair['deck']:.0f} ({pair['frac'] * 100.0:.0f}% of the shorter tower), "
        f"walls {wall_lo:.0f}..{wall_hi:.0f} (facade gap {pair['gap'] / 100.0:.1f} m, probe spread "
        f"{pair['spread'][0]:.0f}/{pair['spread'][1]:.0f} cm), {n_bays} bays, "
        f"bar x {bar_cx:.0f} side {side:+.0f}, glass panel x {panel_cx:.0f}, {len(group_xs)} lounge groups")
    return text_info


def point_light(label, x, y, z, cd, radius, color=(255, 214, 170)):
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    c.set_editor_property("intensity", cd)
    c.set_editor_property("attenuation_radius", radius)
    c.set_editor_property("light_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Lights")
    count("light")


def text_actor(label, text, x, y, z, yaw, size, color):
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", text)
    except Exception:  # noqa: BLE001
        c.set_text(text)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", color)
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log(f"  text alignment not set for {label}: {e}")
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Text")
    count("text")


# ------------------------------------------------------------------ run
def load_materials():
    out = {}
    for key, path in MAT_PATHS.items():
        if not unreal.EditorAssetLibrary.does_asset_exist(path):
            raise RuntimeError(f"material {path} does not exist")
        mat = unreal.load_asset(path)
        if mat is None:
            raise RuntimeError(f"material {path} did not load")
        out[key] = mat
    for path in PROJECT_MESHES:
        if not unreal.EditorAssetLibrary.does_asset_exist(path):
            raise RuntimeError(f"mesh {path} does not exist")
        mesh_bounds(path)
    log(f"materials: {len(out)} existing project materials and {len(PROJECT_MESHES)} project meshes loaded, none created")
    return out


def corridor_box(pair):
    """The clear-air corridor strictly between the two towers' bounds, through the bridge's height."""
    axis, lat = pair["axis"], pair["lat"]
    lo, hi = pair["left"]["box"], pair["right"]["box"]
    if axis == "x":
        return (lo[1] + 300.0, hi[0] - 300.0, lat - HW - 100.0, lat + HW + 100.0,
                pair["deck"] - TRUSS_H - 60.0, pair["deck"] + ROOF_TOP + 60.0)
    # pass 1 fix: the y-axis corridor runs from the left tower's y-max to the right tower's y-min
    # (hi[2]); hi[1] is the right tower's x-max and made the box wrong for every y-axis pair
    return (lat - HW - 100.0, lat + HW + 100.0, lo[3] + 300.0, hi[2] - 300.0,
            pair["deck"] - TRUSS_H - 60.0, pair["deck"] + ROOF_TOP + 60.0)


def run():
    # Load-check every asset BEFORE destroying anything of ours: a missing path stops the run clean.
    M = load_materials()

    gone = 0
    for a in [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]:
        ea.destroy_actor(a)
        gone += 1
    log(f"removed {gone} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    towers = scan_towers()
    earlier = earlier_bridge_boxes()
    log(f"towers found: {len(towers)} tower blocks "
        f"({sum(1 for t in towers if t['area'] == 'downtown')} downtown, "
        f"{sum(1 for t in towers if t['area'] == 'strip')} Strip); "
        f"{len(earlier)} earlier wsbx_/pskx_ bridge/pool actors kept clear of")

    pairs = choose_pairs(clear, towers, earlier)
    if len(pairs) < MIN_BRIDGES_WIDE:
        log(f"strict pair search found {len(pairs)} (wants {MIN_BRIDGES_WIDE} to {MAX_BRIDGES}): retrying with "
            f"the 25-60 m measured at the street, because some towers set back with height")
        pairs = choose_pairs(clear, towers, earlier, allow_wide=True)
    if not pairs:
        log("no tower pair qualifies in either area: nothing built")
        return
    areas = {p["area"] for p in pairs}
    if areas != {"downtown", "strip"}:
        log(f"WARNING: pairs found only in {sorted(areas)} area(s); the other area had no qualifying pair "
            f"(every candidate was probed from real traces/parts and rejected or blocked, see log)")

    built = 0
    name_idx = {"downtown": 0, "strip": 0}
    for i, pair in enumerate(pairs):
        names = DT_NAMES if pair["area"] == "downtown" else STRIP_NAMES
        name = names[name_idx[pair["area"]] % len(names)]
        name_idx[pair["area"]] += 1
        cb = corridor_box(pair)
        # pass 1 fix: the corridor is 2*(HW+100) = 960 cm across by construction, so only the
        # along-axis length is a meaningful minimum (the old 1000 cm width test rejected every bridge)
        along0, along1 = (cb[0], cb[1]) if pair["axis"] == "x" else (cb[2], cb[3])
        if along1 - along0 < 2000.0:
            log(f"skip bridge {name} ({pair['left']['block']}-{pair['right']['block']}): "
                f"corridor between tower bounds too short to check ({along0:.0f}..{along1:.0f})")
            continue
        if not clear.is_clear(cb[0], cb[1], cb[2], cb[3], cb[4], cb[5],
                              what=f"bridge {name} ({pair['left']['block']}-{pair['right']['block']})"):
            continue
        b = Batch(f"_{i}")
        text_info = build_bridge(b, M, pair, name, i)
        b.flush()
        text_actor(*text_info)
        claim_box = corridor_plan_box(pair)     # axis-aware: wall-to-wall along the bridge, lat across it
        clear.claim(claim_box[0] - 50.0, claim_box[1] + 50.0, claim_box[2] - 50.0, claim_box[3] + 50.0,
                    claim_box[4] - 50.0, claim_box[5] + 50.0)
        mid = (pair["wall_lo"] + pair["wall_hi"]) / 2.0
        for k in range(4):
            along = mid + (1.0 if k % 2 else -1.0) * min(600.0, pair["gap"] * 0.2)
            across = (1.0 if k // 2 else -1.0) * (HW - 200.0)
            x, y = (along, pair["lat"] + across) if pair["axis"] == "x" else (pair["lat"] + across, along)
            point_light(f"light_{i}_{k}", x, y, pair["deck"] + 270.0, 1400.0, 1100.0)
        for k in range(2):
            across = (1.0 if k else -1.0) * (HW - 220.0)
            x, y = (mid, pair["lat"] + across) if pair["axis"] == "x" else (pair["lat"] + across, mid)
            point_light(f"light_{i}_low{k}", x, y, pair["deck"] + 130.0, 800.0, 900.0)
        built += 1
    log(f"built {built} skybridge lounges ({COUNT.get('instances', 0)} instanced pieces in "
        f"{COUNT.get('ism_actors', 0)} ISM actors, {COUNT.get('light', 0)} lights, {COUNT.get('text', 0)} name texts); "
        f"clearance skipped {clear.skipped} blocked spot(s)")


def main():
    try:
        run()
    except Exception as e:  # noqa: BLE001
        log(f"FAILED: {e}\n{traceback.format_exc()}")
    try:
        with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as fh:
            fh.write("\n".join(L) + "\n")
    except Exception:  # noqa: BLE001
        pass
    unreal.log("PAR_SKYBRIDGE_LOUNGES " + " | ".join(L)[-1500:])


main()
