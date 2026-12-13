"""716. par_tiki_huts_islands (label prefix ptkhx_, folder City/Paradise/TikiIslets).

Ryan's request, word for word (SWARM.md row 716): "Tiki-hut islets in the bay off the
resort beaches: small sand islets with a tiki hut bar, palms, hammocks, a boat dock".

Governing rules (SWARM.md "Passes on 630-661 and paradise layer 5 (670-716, Dec 13)":
697-716 are add-only hangouts: own prefix and folder, `city_clear.Clearance` before
every piece, stand on traced heights, skip and log where that finds nothing, invented
names, no people, no real brands, no browns on furniture, never Ryan's tower, clear of
every earlier job's pieces. Anything in the bay stays clear of every boat lane. Every
RULES.md pass holds (bug pass, cleanup pass, the photoreal bar). No final pass. Plus
the City build-out rules in RULES.md (additions only, destroy only your own prefix,
Clearance before every piece) and Ryan's utopia rule: every islet is a place to hang
out (a hut bar with stools, hammocks, a fire lounge, a daybed, string lights).

What it builds (runtime-checked, nothing guessed in advance): up to three small
tiki-hut islets in open water off the Lagoon Resort's sea side (south and west of the
resort blocks, district centre (-96000, -108000)), each about 34 x 22 m of dry sand
standing ~1 m over the water (WATER_Z -3750, sand top -3650) on fill run down to the
traced seabed:
  A KAI KOA MOTU, B HONU KAI MOTU, C NALU MOTU (first clear water found, centre-out).
Each islet: stepped sand tiers (submerged base, wet band, dry top) with an angular rock
ring under the waterline; a four-post tiki hut bar with a ridge thatch roof, a stone
counter with bamboo stools, a back shelf with lit bottles and a lit invented-name sign;
three palms and a planter shrub; two rope hammocks slung between carved posts; a fire
pit with stools; a daybed with an umbrella and a side table; warm string lights over
the east lounge lawn; lanterns; a short pile dock with rails, cleats and a lamp; one
7 m skiff moored alongside. Warm point lights (no shadows, 4 per islet), no people, no
real brands.

Method: Clearance(own_prefix="ptkhx_", allow_water=True) so the bay/sea water does not
block but every real obstacle does; every islet/dock/boat box is blocked_by-checked
first and claimed after. Seabed is traced from just above the water ignoring
water-surface actors (the port_entry/island_clubs recipe); a spot is open water only
when the trace hits below the water surface. Kept clear of the River Walk keep-out
(rw_keepout.py), the port search water and the far-shore slab water. Every reused mesh
and material path below was verified under unreal/Content/ on this branch before the
old build was touched, so a missing asset aborts before anything is destroyed.

Run in the live editor (PC session only): py "Scripts/par_tiki_huts_islands.py"
Log: par_tiki_huts_islands.txt next to this script. Safe to re-run (destroys only
ptkhx_ actors first).
Model: Muse Spark 1.3 Contributor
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
import rw_keepout as RWK  # noqa: E402

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

P = "ptkhx_"
FOLDER = "City/Paradise/TikiIslets"

WATER_Z = -3750.0
SAND_TOP = -3650.0
SEA_FALLBACK = -4550.0

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
CONE = "/Engine/BasicShapes/Cone"
SPHERE = "/Engine/BasicShapes/Sphere"

# Reused meshes/materials (every path verified under unreal/Content/ on this branch).
SAND = "/Game/Bay/M_Bay_Sand"
ROCK = "/Game/Bay/MI_Bay_Rock"
STONE = "/Game/Bay/MI_Bay_StoneWhite"
STONE_DK = "/Game/Bay/MI_Bay_Stone"
CONCRETE = "/Game/City/Plazas/M_PLZ_Concrete"
WHITE = "/Game/City/Plazas/M_PLZ_White"
SOIL = "/Game/City/Plazas/M_PLZ_Soil"
BLACK = "/Game/City/Plazas/M_PLZ_Black"
STEEL = "/Game/City/StreetLife/M_Lifex_BrushedSteel"
BRONZE = "/Game/City/StreetLife/M_Lifex_Bronze"
BRASS = "/Game/City/Storefronts/M_SF_BrassGold"
GLASS = "/Game/City/Storefronts/M_SF_Glass"
BULB = "/Game/City/StreetLife/M_Lifex_BulbWarm"
BULB_A = "/Game/City/StreetLife/M_Lifex_BulbAmber"
GLOW = "/Game/City/Signage/M_SGN_GlowWarm"
FLAME = "/Game/Materials/CEO/M_CEO_Flame"
THATCH = "/Game/City/StreetLife/M_Lifex_UmbCream"
THATCH_DK = "/Game/City/StreetLife/M_Lifex_UmbSage"
BAMBOO = "/Game/City/StreetLife/M_Lifex_Rattan"
CUSHION = "/Game/City/StreetLife/M_Lifex_UmbCream"
FABRIC = "/Game/City/StreetLife/M_Lifex_UmbSage"
HULL_W = "/Game/Bay/BoatsDetail/M_Boatd_GelWhite"
HULL_N = "/Game/Bay/BoatsDetail/M_Boatd_GelNavy"
HULL_GLASS = "/Game/Bay/BoatsDetail/M_Boatd_Glass"
HULL_DARK = "/Game/Bay/BoatsDetail/M_Boatd_Antifoul"
HULL_STEEL = "/Game/Bay/BoatsDetail/M_Boatd_Stainless"
FLOWER_R = "/Game/City/StreetLife/M_Lifex_FlowerRed"
FLOWER_G = "/Game/City/StreetLife/M_Lifex_FlowerGold"
PALM = "/Game/Exterior/Props/SM_ext_palm"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

L = []
CNT = {}
TEXTS = []  # (label, text, x, y, z, yaw, size)
LIGHTS = []  # (label, x, y, z, intensity, radius, (r, g, b))
M = {}
WORLD = None
WATER_IGNORE = []
CLEAR = None
LOG = os.path.splitext(__file__)[0] + ".txt"


def log(msg):
    L.append(str(msg))


def bump(key, n=1):
    CNT[key] = CNT.get(key, 0) + n


def tf(x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(sx / 100.0, sy / 100.0, sz / 100.0))


class Batch:
    """Queues instances by (part, mesh, material) and turns each queue into one ISM actor."""

    def __init__(self):
        self.q = {}
        self.warned = 0

    def add(self, key, mesh, mat, t):
        self.q.setdefault((key, mesh, mat), []).append(t)

    def _ok(self, key, *sizes):
        if min(sizes) < 0.3:
            if self.warned < 20:
                log("WARNING: degenerate %s (%s), skipped" % (key, ", ".join("%.1f" % s for s in sizes)))
            self.warned += 1
            bump("degenerate_skipped")
            return False
        return True

    def box(self, key, mat, x0, x1, y0, y1, z0, z1):
        x0, x1 = sorted((x0, x1))
        y0, y1 = sorted((y0, y1))
        z0, z1 = sorted((z0, z1))
        if self._ok(key, x1 - x0, y1 - y0, z1 - z0):
            self.add(key, CUBE, mat, tf((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0,
                                        x1 - x0, y1 - y0, z1 - z0))

    def obox(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if self._ok(key, sx, sy, sz):
            self.add(key, CUBE, mat, tf(x, y, z, sx, sy, sz, yaw, pitch, roll))

    def cyl(self, key, mat, x, y, z0, z1, d, d2=None, yaw=0.0):
        d2 = d if d2 is None else d2
        if self._ok(key, d, d2, z1 - z0):
            self.add(key, CYL, mat, tf(x, y, (z0 + z1) / 2.0, d, d2, z1 - z0, yaw))

    def cone(self, key, mat, x, y, z, r, h, yaw=0.0):
        if self._ok(key, r * 2.0, r * 2.0, h):
            self.add(key, CONE, mat, tf(x, y, z, r * 2.0, r * 2.0, h, yaw))

    def ell(self, key, mat, x, y, z, rx, ry, rz, yaw=0.0):
        if self._ok(key, rx * 2.0, ry * 2.0, rz * 2.0):
            self.add(key, SPHERE, mat, tf(x, y, z, rx * 2.0, ry * 2.0, rz * 2.0, yaw))

    def mesh(self, key, path, x, y, z, yaw, scale):
        self.add(key, path, None, tf(x, y, z, 100.0 * scale, 100.0 * scale, 100.0 * scale, yaw))

    def flush(self):
        mel = unreal.MaterialEditingLibrary
        so = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
        names = {}
        total = 0
        for (key, mesh, mat), ts in sorted(self.q.items()):
            names[key] = names.get(key, 0) + 1
            label = P + key + ("" if names[key] == 1 else "_%d" % names[key])
            sm = unreal.load_asset(mesh)
            if sm is None:
                log("mesh %s did not load: %s skipped" % (mesh, key))
                continue
            a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
            root = so.k2_gather_subobject_data_for_instance(a)[0]
            res = so.add_new_subobject(unreal.AddNewSubobjectParams(
                parent_handle=root, new_class=unreal.InstancedStaticMeshComponent,
                blueprint_context=None))
            handle = res[0] if isinstance(res, tuple) else res
            comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
            comp.set_static_mesh(sm)
            if mat is not None:
                comp.set_material(0, M[mat])
            a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
            for m_ in comp.get_materials():
                if m_ is not None:
                    mel.set_base_material_usage(m_.get_base_material(),
                                                unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
            comp.set_mobility(unreal.ComponentMobility.STATIC)
            comp.add_instances(list(ts), False, True)
            a.set_actor_label(label)
            a.set_folder_path(FOLDER)
            total += len(ts)
        log("par_tiki_huts_islands: %d instanced actors, %d instances" % (len(self.q), total))
        bump("instances", total)


B = Batch()


class Frame:
    """Local frame at (ox, oy) turned by yaw: lx forward, ly across."""

    def __init__(self, ox, oy, yaw):
        self.ox, self.oy, self.yaw = ox, oy, yaw
        self.c, self.s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def pt(self, lx, ly):
        return self.ox + self.c * lx - self.s * ly, self.oy + self.s * lx + self.c * ly

    def box(self, key, mat, lx0, lx1, ly0, ly1, z0, z1):
        x, y = self.pt((lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0)
        B.obox(key, mat, x, y, (z0 + z1) / 2.0, abs(lx1 - lx0), abs(ly1 - ly0),
               abs(z1 - z0), self.yaw)

    def obox(self, key, mat, lx, ly, z, sx, sy, sz, dyaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.pt(lx, ly)
        B.obox(key, mat, x, y, z, sx, sy, sz, self.yaw + dyaw, pitch, roll)

    def cyl(self, key, mat, lx, ly, z0, z1, d, d2=None):
        x, y = self.pt(lx, ly)
        B.cyl(key, mat, x, y, z0, z1, d, d2, self.yaw)

    def cone(self, key, mat, lx, ly, z, r, h, dyaw=0.0):
        x, y = self.pt(lx, ly)
        B.cone(key, mat, x, y, z, r, h, self.yaw + dyaw)

    def ell(self, key, mat, lx, ly, z, rx, ry, rz, dyaw=0.0):
        x, y = self.pt(lx, ly)
        B.ell(key, mat, x, y, z, rx, ry, rz, self.yaw + dyaw)

    def seg(self, key, mat, lx0, ly0, lx1, ly1, z, thick=3.0, tall=3.0):
        x0, y0 = self.pt(lx0, ly0)
        x1, y1 = self.pt(lx1, ly1)
        ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
        B.obox(key, mat, (x0 + x1) / 2.0, (y0 + y1) / 2.0, z,
               math.hypot(x1 - x0, y1 - y0), thick, tall, ang)

    def rod(self, key, mat, lx0, ly0, z0, lx1, ly1, z1, thick=4.0):
        """A straight square beam between two frame points at different heights."""
        x0, y0 = self.pt(lx0, ly0)
        x1, y1 = self.pt(lx1, ly1)
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        hl = math.hypot(dx, dy)
        ln = math.hypot(hl, dz)
        if ln < 0.5 or thick < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, hl)) if hl > 0.01 else (90.0 if dz > 0 else -90.0)
        B.obox(key, mat, (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0,
               ln, thick, thick, yaw, pitch)


def text(label, txt, x, y, z, yaw, size):
    TEXTS.append((label, txt, x, y, z, yaw, size))


def light(label, x, y, z, inten, radius, rgb=(255, 190, 130)):
    LIGHTS.append((label, x, y, z, inten, radius, rgb))


# ------------------------------------------------------------------ ground truth
def _trace_floor(x, y):
    r = unreal.SystemLibrary.line_trace_single(
        WORLD, unreal.Vector(x, y, -3000.0), unreal.Vector(x, y, -20000.0),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, WATER_IGNORE,
        unreal.DrawDebugTrace.NONE, True)
    h = CC.hit_of(r)
    if h is None:
        return None
    t = h.to_tuple()
    if not t[0]:
        return None
    return t[5].z


SEABED = {}
RAW_SEABED = {}


def raw_seabed(x, y):
    key = (int(round(x / 100.0)), int(round(y / 100.0)))
    if key not in RAW_SEABED:
        RAW_SEABED[key] = _trace_floor(x, y)
    return RAW_SEABED[key]


def seabed_at(x, y):
    key = (int(round(x / 100.0)), int(round(y / 100.0)))
    if key not in SEABED:
        z = _trace_floor(x, y)
        if z is None or z > WATER_Z - 50.0:
            bump("seabed_fallback")
            z = SEA_FALLBACK
        SEABED[key] = z
    return SEABED[key]


# ------------------------------------------------------------------ site search
# The Lagoon Resort district (job 198): ring 3 southwest, centre (-96000, -108000).
# Its sea side is south (past S10, y -118500) and west (past K, x -136330); the islets
# go in open water there, never on resort ground, never in a boat lane.
PORT_EXCL = (9000.0, 25000.0, 11000.0, 33000.0)      # port search water (job 61)
FAR_EXCL = (22900.0, 41100.0, -11100.0, 13100.0)     # far-shore east slab + apron + 5 m
RX, RY = 1700.0, 1100.0                              # dry sand ellipse half extents
DOCK_LEN, DOCK_W = 1200.0, 260.0
DOCK_X0 = RX - 200.0                                 # dock starts 2 m inside the sand
BOAT_L, BOAT_GAP = 700.0, 320.0


def rects_overlap(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]


def island_rect(cx, cy):
    m = 700.0
    return (cx - RX - m, cx + RX + m, cy - RY - m, cy + RY + m)


def dock_end(cx, cy, yaw):
    f = Frame(cx, cy, yaw)
    return f.pt(DOCK_X0 + DOCK_LEN, 0.0)


def dock_rect(cx, cy, yaw):
    ex, ey = dock_end(cx, cy, yaw)
    m = 550.0
    return (min(cx - RX, ex) - m, max(cx + RX, ex) + m,
            min(cy - RY, ey) - m, max(cy + RY, ey) + m)


def check_spot(cx, cy, yaw):
    pts = [(cx, cy), (cx - RX, cy - RY), (cx + RX, cy - RY),
           (cx - RX, cy + RY), (cx + RX, cy + RY)]
    ex, ey = dock_end(cx, cy, yaw)
    pts += [(ex, ey)]
    for (x, y) in pts:
        if RWK.rw_keepout(x, y):
            return False, "inside the River Walk keep-out at (%.0f, %.0f)" % (x, y)
    if rects_overlap(island_rect(cx, cy), PORT_EXCL):
        return False, "inside the port search water (job 61)"
    if rects_overlap(dock_rect(cx, cy, yaw), PORT_EXCL):
        return False, "dock reaches the port search water (job 61)"
    if rects_overlap(island_rect(cx, cy), FAR_EXCL):
        return False, "inside the far-shore slab water"
    if rects_overlap(dock_rect(cx, cy, yaw), FAR_EXCL):
        return False, "dock reaches the far-shore slab water"
    zb = raw_seabed(cx, cy)
    if zb is None:
        log("spot (%.0f, %.0f): no floor traced, building from the fallback depth" % (cx, cy))
    elif zb > WATER_Z - 150.0:
        return False, "not open water (traced %.0f, water %.0f)" % (zb, WATER_Z)
    f = Frame(cx, cy, yaw)
    bx, by = f.pt(DOCK_X0 + DOCK_LEN / 2.0, BOAT_GAP + 170.0)
    for (x0, x1, y0, y1, z0, z1, what) in (
            island_rect(cx, cy) + (SEA_FALLBACK - 200.0, SAND_TOP + 900.0, "islet"),
            dock_rect(cx, cy, yaw) + (WATER_Z - 200.0, SAND_TOP + 700.0, "dock"),
            (bx - 600.0, bx + 600.0, by - 600.0, by + 600.0,
             WATER_Z - 200.0, SAND_TOP + 500.0, "boat")):
        why = CLEAR.blocked_by(x0, x1, y0, y1, z0, z1, margin=50.0)
        if why is not None:
            return False, "%s blocked by %s" % (what, why)
    return True, "open water, seabed %.0f" % (zb if zb is not None else SEA_FALLBACK)


# Candidate probes on the resort's sea side: south past S10, west past K, and the
# corner between them. The checks (not the guesses) decide: only open water passes.
CANDIDATES = []
for _y in (-120500.0, -123500.0, -126500.0, -129500.0, -132500.0):
    for _x in (-134000.0, -130000.0, -126000.0, -122000.0, -118000.0, -114000.0,
               -110000.0, -106000.0, -102000.0, -98000.0, -94000.0):
        CANDIDATES.append((_x, _y))
for _x in (-138500.0, -141500.0, -144500.0):
    for _y in (-112000.0, -116000.0, -120000.0, -124000.0):
        CANDIDATES.append((_x, _y))

PLANS = [
    ("kaikoa", "KAI KOA MOTU", "KAI KOA TIKI", 0.0),
    ("honukai", "HONU KAI MOTU", "HONU TIKI", 90.0),
    ("nalu", "NALU MOTU", "NALU TIKI", 270.0),
]


# ------------------------------------------------------------------ small pieces
def palm(f, rng, lx, ly, scale=1.0):
    x, y = f.pt(lx, ly)
    B.mesh("palm", PALM, x, y, SAND_TOP, rng.uniform(0.0, 360.0),
           scale * rng.uniform(0.9, 1.05))
    bump("palms")


def shrub(f, rng, lx, ly, scale=0.8):
    x, y = f.pt(lx, ly)
    B.mesh("shrub", SHRUB, x, y, SAND_TOP, rng.uniform(0.0, 360.0),
           scale * rng.uniform(0.9, 1.1))
    bump("shrubs")


def planter(f, rng, lx, ly, size=260.0):
    h, t = 55.0, 18.0
    f.box("planter_wall", STONE, lx - size / 2.0, lx + size / 2.0, ly - size / 2.0,
          ly - size / 2.0 + t, SAND_TOP, SAND_TOP + h)
    f.box("planter_wall", STONE, lx - size / 2.0, lx + size / 2.0, ly + size / 2.0 - t,
          ly + size / 2.0, SAND_TOP, SAND_TOP + h)
    f.box("planter_wall", STONE, lx - size / 2.0, lx - size / 2.0 + t, ly - size / 2.0 + t,
          ly + size / 2.0 - t, SAND_TOP, SAND_TOP + h)
    f.box("planter_wall", STONE, lx + size / 2.0 - t, lx + size / 2.0, ly - size / 2.0 + t,
          ly + size / 2.0 - t, SAND_TOP, SAND_TOP + h)
    f.box("planter_soil", SOIL, lx - size / 2.0 + t, lx + size / 2.0 - t,
          ly - size / 2.0 + t, ly + size / 2.0 - t, SAND_TOP, SAND_TOP + h - 8.0)
    palm(f, rng, lx, ly, scale=0.75)
    bump("planters")


def lantern(f, lx, ly):
    f.box("lantern_base", BLACK, lx - 12.0, lx + 12.0, ly - 12.0, ly + 12.0, SAND_TOP,
          SAND_TOP + 6.0)
    f.box("lantern_glow", BULB, lx - 9.0, lx + 9.0, ly - 9.0, ly + 9.0, SAND_TOP + 6.0,
          SAND_TOP + 40.0)
    f.box("lantern_cap", BLACK, lx - 14.0, lx + 14.0, ly - 14.0, ly + 14.0,
          SAND_TOP + 40.0, SAND_TOP + 46.0)
    bump("lanterns")


def side_table(f, lx, ly):
    f.cyl("table_base", BLACK, lx, ly, SAND_TOP, SAND_TOP + 6.0, 55.0)
    f.cyl("table_post", STEEL, lx, ly, SAND_TOP + 6.0, SAND_TOP + 50.0, 7.0)
    f.cyl("table_top", STONE, lx, ly, SAND_TOP + 50.0, SAND_TOP + 56.0, 65.0)
    f.cyl("table_cup", HULL_GLASS, lx + 12.0, ly - 5.0, SAND_TOP + 56.0,
          SAND_TOP + 68.0, 8.0)
    bump("side_tables")


def umbrella(f, lx, ly):
    f.cyl("umbrella_base", CONCRETE, lx, ly, SAND_TOP, SAND_TOP + 10.0, 80.0)
    f.cyl("umbrella_pole", STEEL, lx, ly, SAND_TOP, SAND_TOP + 220.0, 6.0)
    f.cone("umbrella_top", THATCH, lx, ly, SAND_TOP + 231.0, 115.0, 42.0)
    f.cyl("umbrella_finial", WHITE, lx, ly, SAND_TOP + 250.0, SAND_TOP + 262.0, 5.0)
    bump("umbrellas")


def daybed(f, lx, ly, dyaw=0.0):
    g = Frame(*f.pt(lx, ly), (f.yaw + dyaw) % 360.0)
    g.box("bed_plinth", BLACK, -90.0, 90.0, -42.0, 42.0, SAND_TOP, SAND_TOP + 8.0)
    for a in (-78.0, 78.0):
        for b in (-32.0, 32.0):
            g.box("bed_foot", BLACK, a - 4.0, a + 4.0, b - 4.0, b + 4.0, SAND_TOP + 8.0,
                  SAND_TOP + 22.0)
    g.box("bed_base", CONCRETE, -105.0, 105.0, -52.0, 52.0, SAND_TOP + 22.0,
          SAND_TOP + 36.0)
    g.box("bed_mattress", CUSHION, -100.0, 100.0, -47.0, 47.0, SAND_TOP + 36.0,
          SAND_TOP + 54.0)
    g.box("bed_head", CONCRETE, -105.0, -93.0, -52.0, 52.0, SAND_TOP + 22.0,
          SAND_TOP + 66.0)
    g.box("bed_head_cush", THATCH_DK, -95.0, -85.0, -45.0, 45.0, SAND_TOP + 54.0,
          SAND_TOP + 70.0)
    g.box("bed_towel", WHITE, 10.0, 75.0, -32.0, 32.0, SAND_TOP + 54.0, SAND_TOP + 58.0)
    bump("daybeds")


def hammock(f, lx, ly, dyaw=0.0):
    """Two carved posts with a sagging rope hammock between them (along local x)."""
    g = Frame(*f.pt(lx, ly), (f.yaw + dyaw) % 360.0)
    for s in (-160.0, 160.0):
        g.cyl("hammock_post", BAMBOO, s, 0.0, SAND_TOP, SAND_TOP + 150.0, 14.0)
        g.cyl("hammock_band", BRASS, s, 0.0, SAND_TOP + 120.0, SAND_TOP + 128.0, 16.0)
        g.box("hammock_cap", BRONZE, s - 9.0, s + 9.0, -9.0, 9.0, SAND_TOP + 150.0,
              SAND_TOP + 156.0)
    # ropes from the post tops down to the fabric ends
    for s in (-160.0, 160.0):
        e = -110.0 if s < 0 else 110.0
        g.rod("hammock_rope", BAMBOO, s, 0.0, SAND_TOP + 146.0, e, 0.0,
              SAND_TOP + 96.0, 2.5)
    # fabric in three spans: the middle span hangs 12 cm lower (no shared top plane)
    g.box("hammock_fabric", FABRIC, -110.0, -36.0, -28.0, 28.0, SAND_TOP + 84.0,
          SAND_TOP + 96.0)
    g.box("hammock_fabric_mid", FABRIC, -36.0, 36.0, -30.0, 30.0, SAND_TOP + 72.0,
          SAND_TOP + 84.0)
    g.box("hammock_fabric", FABRIC, 36.0, 110.0, -28.0, 28.0, SAND_TOP + 84.0,
          SAND_TOP + 96.0)
    g.box("hammock_pillow", CUSHION, -90.0, -50.0, -20.0, 20.0, SAND_TOP + 96.0,
          SAND_TOP + 108.0)
    bump("hammocks")


def firepit(f, key, lx, ly):
    n = 10
    for k in range(n):
        a = 360.0 * k / n
        s = 0.9 + 0.12 * (k % 3)
        f.obox("fire_stone", STONE_DK, lx + math.cos(math.radians(a)) * 80.0,
               ly + math.sin(math.radians(a)) * 80.0, SAND_TOP + 12.0 * s, 48.0 * s,
               26.0, 24.0 * s, a + 90.0)
    f.cyl("fire_bowl", BLACK, lx, ly, SAND_TOP, SAND_TOP + 20.0, 115.0)
    f.cyl("fire_coal", BLACK, lx, ly, SAND_TOP + 20.0, SAND_TOP + 24.0, 90.0)
    for k in range(6):
        a = math.radians(60.0 * k)
        f.obox("fire_ember", BULB_A, lx + math.cos(a) * 30.0, ly + math.sin(a) * 30.0,
               SAND_TOP + 26.0, 18.0, 12.0, 5.0, dyaw=60.0 * k)
    f.cone("fire_flame", FLAME, lx, ly, SAND_TOP + 50.0, 18.0, 48.0)
    f.cone("fire_flame_b", FLAME, lx + 5.0, ly - 4.0, SAND_TOP + 66.0, 8.0, 26.0)
    bump("firepits")
    light("fire_%s" % key, *f.pt(lx, ly), SAND_TOP + 130.0, 40.0, 650.0,
          rgb=(255, 150, 80))


def string_lights(f, corners, pole_h=300.0):
    tops = []
    for (lx, ly) in corners:
        f.box("string_pole", BLACK, lx - 6.0, lx + 6.0, ly - 6.0, ly + 6.0, SAND_TOP,
              SAND_TOP + pole_h)
        tops.append((lx, ly, SAND_TOP + pole_h - 5.0))
        bump("string_poles")
    for i in range(len(tops)):
        ax, ay, az = tops[i]
        bx, by, bz = tops[(i + 1) % len(tops)]
        f.seg("string_wire", BLACK, ax, ay, bx, by, (az + bz) / 2.0 - 15.0,
              thick=2.0, tall=2.0)
        bump("string_wires")
        for t in (0.25, 0.5, 0.75):
            f.box("string_bulb", BULB, ax + (bx - ax) * t - 3.0, ax + (bx - ax) * t + 3.0,
                  ay + (by - ay) * t - 3.0, ay + (by - ay) * t + 3.0,
                  (az + bz) / 2.0 - 27.0, (az + bz) / 2.0 - 15.0)
            bump("string_bulbs")


def bottles(f, rng, a0, a1, z, b, n=6):
    mats = (BULB, HULL_GLASS, HULL_N, BULB_A)
    for i in range(n):
        t = a0 + (a1 - a0) * (i + 0.5) / n
        mat = mats[i % len(mats)]
        h = 24.0 + 9.0 * (i % 3)
        d = 7.0 + 2.0 * (i % 2)
        f.cyl("bottle", mat, b, t, z, z + h, d)
    bump("bottles", n)


def bar_counter(f, rng, lx, ly, length, name):
    half = length / 2.0
    f.box("bar_plinth", BLACK, lx - 34.0, lx + 34.0, ly - half - 6.0, ly + half + 6.0,
          SAND_TOP, SAND_TOP + 10.0)
    f.box("bar_base", BAMBOO, lx - 28.0, lx + 28.0, ly - half, ly + half,
          SAND_TOP + 10.0, SAND_TOP + 96.0)
    for i, sy in enumerate(range(int(-half + 20), int(half - 19), 26)):
        f.box("bar_slat", THATCH_DK, lx + 29.0, lx + 31.0, sy - 8.0, sy + 8.0,
              SAND_TOP + 10.0, SAND_TOP + 96.0)
    f.box("bar_top", STONE, lx - 38.0, lx + 38.0, ly - half - 10.0, ly + half + 10.0,
          SAND_TOP + 96.0, SAND_TOP + 104.0)
    f.box("bar_edge", BRASS, lx + 38.0, lx + 42.0, ly - half - 10.0, ly + half + 10.0,
          SAND_TOP + 96.0, SAND_TOP + 104.0)
    f.box("bar_led", GLOW, lx + 28.0, lx + 31.0, ly - half, ly + half,
          SAND_TOP + 88.0, SAND_TOP + 96.0)
    f.seg("bar_foot", STEEL, lx + 58.0, ly - half + 20.0, lx + 58.0, ly + half - 20.0,
          SAND_TOP + 22.0, thick=6.0, tall=6.0)
    n_st = max(3, int(length / 150.0))
    for i in range(n_st):
        sy = ly - half + 70.0 + i * ((length - 140.0) / max(1, n_st - 1))
        f.cyl("bar_stool_seat", CUSHION, lx + 92.0, sy, SAND_TOP + 60.0,
              SAND_TOP + 70.0, 42.0)
        f.cyl("bar_stool_post", STEEL, lx + 92.0, sy, SAND_TOP, SAND_TOP + 60.0, 6.0)
        f.cyl("bar_stool_ring", STEEL, lx + 92.0, sy, SAND_TOP + 20.0,
              SAND_TOP + 24.0, 24.0)
    bump("bars")
    # back shelf with lit bottles behind the counter
    f.box("bar_shelf_post", BLACK, lx - 150.0, lx - 140.0, ly - half, ly - half + 10.0,
          SAND_TOP, SAND_TOP + 240.0)
    f.box("bar_shelf_post", BLACK, lx - 150.0, lx - 140.0, ly + half - 10.0, ly + half,
          SAND_TOP, SAND_TOP + 240.0)
    f.box("bar_shelf_glass", GLASS, lx - 166.0, lx - 164.0, ly - half, ly + half,
          SAND_TOP + 115.0, SAND_TOP + 215.0)
    for z in (SAND_TOP + 115.0, SAND_TOP + 165.0, SAND_TOP + 215.0):
        f.box("bar_shelf", CONCRETE, lx - 164.0, lx - 126.0, ly - half, ly + half, z,
              z + 6.0)
        bottles(f, rng, ly - half + 25.0, ly + half - 25.0, z + 6.0, lx - 145.0, n=6)
    for s in (-1.0, 1.0):
        f.box("bar_sign_post", BLACK, lx - 58.0, lx - 50.0, ly + s * 236.0 - 4.0,
              ly + s * 236.0 + 4.0, SAND_TOP, SAND_TOP + 240.0)
    f.box("bar_sign_panel", BLACK, lx - 54.0, lx - 46.0, ly - 240.0, ly + 240.0,
          SAND_TOP + 192.0, SAND_TOP + 240.0)
    f.box("bar_sign_cap", BRASS, lx - 58.0, lx - 42.0, ly - 244.0, ly + 244.0,
          SAND_TOP + 240.0, SAND_TOP + 246.0)
    x, y = f.pt(lx - 44.0, ly)
    tag = name.lower().replace(" ", "_")
    text("sign_%s" % tag, name, x, y, SAND_TOP + 216.0, f.yaw, 26.0)
    bump("signs")
    light("bar_%s" % tag, *f.pt(lx, ly), SAND_TOP + 250.0, 55.0, 850.0)


def carved_post(f, lx, ly, h=300.0, face=False):
    f.cyl("hut_post", BAMBOO, lx, ly, SAND_TOP, SAND_TOP + h, 16.0)
    for k in range(3):
        f.cyl("hut_post_band", BRASS, lx, ly, SAND_TOP + 50.0 + 75.0 * k,
              SAND_TOP + 58.0 + 75.0 * k, 18.0)
    f.box("hut_post_cap", STONE, lx - 13.0, lx + 13.0, ly - 13.0, ly + 13.0,
          SAND_TOP + h, SAND_TOP + h + 10.0)
    if face:
        f.box("post_face", STONE, lx + 8.0, lx + 11.0, ly - 9.0, ly + 9.0,
              SAND_TOP + h - 110.0, SAND_TOP + h - 70.0)
        for s in (-1.0, 1.0):
            f.box("post_eye", BLACK, lx + 10.0, lx + 11.0, ly + s * 5.0 - 2.5,
                  ly + s * 5.0 + 2.5, SAND_TOP + h - 102.0, SAND_TOP + h - 94.0)
        f.box("post_mouth", BLACK, lx + 10.0, lx + 11.0, ly - 6.0, ly + 6.0,
              SAND_TOP + h - 108.0, SAND_TOP + h - 102.0)
    bump("hut_posts")


def hut_bar(f, rng, key, lx, ly, name):
    """A four-post tiki hut bar: carved posts, ridge thatch roof, counter, stools."""
    w, d = 560.0, 420.0
    for a in (-w / 2.0, w / 2.0):
        for b in (-d / 2.0, d / 2.0):
            carved_post(f, lx + a, ly + b, face=(a > 0))
    top = SAND_TOP + 300.0
    ridge = SAND_TOP + 380.0
    # ridge roof: two sloped thatch planes from the eaves to a ridge cap, open gables
    # with rafters at both ends (the tiki-bar precedent), fringe round all four eaves
    for s in (-1.0, 1.0):
        ang = math.degrees(math.atan2(80.0, d / 2.0))
        f.obox("hut_roof", THATCH, lx, ly + s * d / 4.0, (top + ridge) / 2.0,
               w + 120.0, d / 2.0 + 60.0, 12.0, roll=s * ang)
        f.obox("hut_batten", THATCH_DK, lx, ly + s * (d / 2.0 - 30.0), top + 14.0,
               w + 120.0, 18.0, 4.0, roll=s * ang)
    # perimeter beams on the post tops; the lantern wires hang from the cross beams
    for b in (-d / 2.0, d / 2.0):
        f.box("hut_beam", BAMBOO, lx - w / 2.0, lx + w / 2.0, ly + b - 6.0,
              ly + b + 6.0, top, top + 12.0)
    for a in (-w / 2.0 + 60.0, w / 2.0 - 60.0):
        f.box("hut_beam_cross", BAMBOO, lx + a - 6.0, lx + a + 6.0, ly - d / 2.0,
              ly + d / 2.0, top, top + 12.0)
    for ex in (lx - w / 2.0 - 60.0, lx + w / 2.0 + 60.0):
        for s in (-1.0, 1.0):
            f.rod("hut_gable_rafter", BAMBOO, ex, ly + s * (d / 2.0 + 55.0), top,
                  ex, ly, ridge - 4.0, 7.0)
    f.box("hut_ridge", THATCH_DK, lx - w / 2.0 - 60.0, lx + w / 2.0 + 60.0,
          ly - 30.0, ly + 30.0, ridge - 6.0, ridge + 8.0)
    f.box("hut_fringe", THATCH_DK, lx - w / 2.0 - 60.0, lx + w / 2.0 + 60.0,
          ly - d / 2.0 - 40.0, ly - d / 2.0 - 30.0, top - 34.0, top)
    f.box("hut_fringe", THATCH_DK, lx - w / 2.0 - 60.0, lx + w / 2.0 + 60.0,
          ly + d / 2.0 + 30.0, ly + d / 2.0 + 40.0, top - 34.0, top)
    for s in (-1.0, 1.0):
        f.box("hut_fringe_end", THATCH_DK, lx + s * (w / 2.0 + 60.0) - 5.0,
              lx + s * (w / 2.0 + 60.0) + 5.0, ly - d / 2.0 - 35.0,
              ly + d / 2.0 + 35.0, top - 34.0, top)
    bar_counter(f, rng, lx - 40.0, ly, 380.0, name)
    # lanterns hanging from the cross beams
    for a in (-w / 2.0 + 60.0, w / 2.0 - 60.0):
        f.cyl("hut_lantern_wire", BLACK, lx + a, ly, top - 22.0, top, 1.5)
        f.ell("hut_lantern", BULB, lx + a, ly, top - 30.0, 6.0, 6.0, 8.0)
    bump("hut_bars")


def build_sand(cx, cy, rng):
    zb = seabed_at(cx, cy)
    step = 850.0
    a, b = RX + 500.0, RY + 500.0
    nx = int(a / step)
    ny = int(b / step)
    for i in range(-nx, nx + 1):
        for j in range(-ny, ny + 1):
            x, y = cx + i * step, cy + j * step
            if ((x - cx) / a) ** 2 + ((y - cy) / b) ** 2 > 1.0:
                continue
            B.box("islet_fill", CONCRETE, x - step / 2.0, x + step / 2.0,
                  y - step / 2.0, y + step / 2.0, seabed_at(x, y) - 100.0,
                  WATER_Z - 130.0)
            bump("fill_cells")
    B.cyl("sand_base", SAND, cx, cy, WATER_Z - 150.0, WATER_Z - 120.0,
          (RX + 500.0) * 2.0, (RY + 500.0) * 2.0)
    B.cyl("sand_wet", SAND, cx, cy, WATER_Z - 130.0, WATER_Z - 30.0,
          (RX + 200.0) * 2.0, (RY + 200.0) * 2.0)
    B.cyl("sand_dry", SAND, cx, cy, WATER_Z - 40.0, SAND_TOP, RX * 2.0, RY * 2.0)
    # shallow beach shelves so the cay slopes into the water instead of a wall
    for i, (dx, dy, zt) in enumerate(((60.0, 40.0, SAND_TOP - 45.0),
                                     (120.0, 80.0, SAND_TOP - 75.0))):
        B.cyl("sand_beach_%d" % i, SAND, cx, cy, WATER_Z - 160.0, zt,
              (RX + dx) * 2.0, (RY + dy) * 2.0)
    bump("beach_shelves", 2)
    # angular rock ring under the waterline, tangent to the base ellipse
    n = 18
    for k in range(n):
        ang = 360.0 * k / n
        r = math.radians(ang)
        rr = 1.0 + rng.uniform(-0.06, 0.06)
        x = cx + math.cos(r) * (RX + 300.0) * rr
        y = cy + math.sin(r) * (RY + 300.0) * rr
        s = rng.uniform(0.85, 1.2)
        B.obox("sand_rock", ROCK, x, y, WATER_Z - 70.0 + rng.uniform(-20.0, 20.0),
               420.0 * s, 280.0 * s, 160.0 * s, ang + 90.0 + rng.uniform(-8.0, 8.0))
    bump("sand_rocks", n)
    log("sand: fill from seabed %.0f, dry top %.0f (water %.0f)" % (zb, SAND_TOP, WATER_Z))


def build_skiff(f, name):
    # 7 m skiff in the islet frame: bow toward +lx, waterline at WATER_Z
    bl, bw = BOAT_L, 260.0
    f.box("boat_hull", HULL_DARK, -bl / 2.0, bl / 2.0 - 100.0, -bw / 2.0, bw / 2.0,
          WATER_Z - 70.0, WATER_Z - 35.0)
    f.box("boat_topsides", HULL_W, -bl / 2.0, bl / 2.0 - 100.0, -bw / 2.0 - 8.0,
          bw / 2.0 + 8.0, WATER_Z - 35.0, WATER_Z + 60.0)
    f.box("boat_stripe", HULL_N, -bl / 2.0, bl / 2.0 - 100.0, -bw / 2.0 - 10.0,
          bw / 2.0 + 10.0, WATER_Z + 8.0, WATER_Z + 26.0)
    f.obox("boat_bow_a", HULL_W, bl / 2.0 - 30.0, bw / 4.0, WATER_Z + 12.0, 210.0,
           bw / 2.0, 95.0, dyaw=28.0)
    f.obox("boat_bow_b", HULL_W, bl / 2.0 - 30.0, -bw / 4.0, WATER_Z + 12.0, 210.0,
           bw / 2.0, 95.0, dyaw=-28.0)
    f.box("boat_deck", HULL_W, -bl / 2.0 + 15.0, bl / 2.0 - 110.0, -bw / 2.0 + 12.0,
          bw / 2.0 - 12.0, WATER_Z + 60.0, WATER_Z + 72.0)
    f.box("boat_console", BLACK, -60.0, 40.0, -50.0, 50.0, WATER_Z + 72.0,
          WATER_Z + 150.0)
    f.box("boat_console_glass", HULL_GLASS, 30.0, 40.0, -45.0, 45.0, WATER_Z + 150.0,
          WATER_Z + 200.0)
    f.box("boat_bench", HULL_W, -260.0, -140.0, -80.0, 80.0, WATER_Z + 72.0,
          WATER_Z + 110.0)
    f.box("boat_bench_cush", FABRIC, -258.0, -142.0, -78.0, 78.0, WATER_Z + 110.0,
          WATER_Z + 120.0)
    f.box("boat_motor", BLACK, -bl / 2.0 - 25.0, -bl / 2.0 + 10.0, -32.0, 32.0,
          WATER_Z - 15.0, WATER_Z + 70.0)
    for s in (-1.0, 1.0):
        f.box("boat_cleat", HULL_STEEL, 180.0, 215.0, s * 110.0 - 4.0, s * 110.0 + 4.0,
              WATER_Z + 72.0, WATER_Z + 80.0)
        f.cyl("boat_fender", HULL_W, -40.0, s * 148.0, WATER_Z + 25.0, WATER_Z + 75.0,
              14.0)
    f.box("boat_nav", BULB, bl / 2.0 - 110.0, bl / 2.0 - 100.0, -4.0, 4.0,
          WATER_Z + 72.0, WATER_Z + 80.0)
    x, y = f.pt(0.0, bw / 2.0 + 12.0)
    text("boat_%s" % name.lower().replace(" ", "_"), name, x, y, WATER_Z + 15.0,
         f.yaw + 90.0, 18.0)
    bump("boats")


def build_dock(f, yaw, boat_name):
    x0 = DOCK_X0
    x1 = DOCK_X0 + DOCK_LEN
    for s in (-1.0, 1.0):
        for px in range(int(x0), int(x1), 400):
            x, y = f.pt(float(px), s * (DOCK_W / 2.0 - 30.0))
            B.cyl("dock_pile", BLACK, x, y, seabed_at(x, y) - 50.0, SAND_TOP + 40.0,
                  32.0)
            bump("dock_piles")
    seg = 400.0
    px = x0
    while px < x1 - 1.0:
        qx = min(px + seg, x1)
        f.box("dock_deck", CONCRETE, px, qx, -DOCK_W / 2.0, DOCK_W / 2.0,
              SAND_TOP + 30.0, SAND_TOP + 42.0)
        px = qx
    for s in (-1.0, 1.0):
        f.box("dock_rail_top", STEEL, x0, x1, s * (DOCK_W / 2.0 - 8.0) - 2.0,
              s * (DOCK_W / 2.0 - 8.0) + 2.0, SAND_TOP + 122.0, SAND_TOP + 128.0)
        n = max(1, int(round((x1 - x0) / 200.0)))
        for k in range(n + 1):
            lx = x0 + (x1 - x0) * k / n
            f.box("dock_rail_post", STEEL, lx - 2.0, lx + 2.0,
                  s * (DOCK_W / 2.0 - 8.0) - 2.0, s * (DOCK_W / 2.0 - 8.0) + 2.0,
                  SAND_TOP + 42.0, SAND_TOP + 122.0)
    bump("dock_rails", 2)
    for s in (-1.0, 1.0):
        f.box("dock_cleat", HULL_STEEL, x0 + 500.0, x0 + 530.0, s * 100.0 - 12.0,
              s * 100.0 + 12.0, SAND_TOP + 42.0, SAND_TOP + 52.0)
    bump("dock_cleats", 2)
    f.cyl("dock_lamp_pole", BLACK, x1 - 100.0, 0.0, SAND_TOP + 42.0, SAND_TOP + 300.0,
          9.0)
    f.box("dock_lamp_head", BULB, x1 - 112.0, x1 - 88.0, -12.0, 12.0,
          SAND_TOP + 300.0, SAND_TOP + 318.0)
    f.box("dock_lamp_cap", BLACK, x1 - 116.0, x1 - 84.0, -14.0, 14.0,
          SAND_TOP + 318.0, SAND_TOP + 324.0)
    bump("dock_lamps")
    g = Frame(*f.pt(x0 + DOCK_LEN / 2.0, BOAT_GAP + 170.0), yaw)
    build_skiff(g, boat_name)
    light("dock_%s" % boat_name.lower().replace(" ", "_"), *f.pt(x1 - 100.0, 0.0),
          SAND_TOP + 318.0, 45.0, 700.0)
    bump("docks")


def build_islet(plan, cx, cy):
    key, islet_name, bar_name, yaw = plan
    log("islet %s (%s) at (%.0f, %.0f), yaw %.0f" % (key, islet_name, cx, cy, yaw))
    rng = random.Random(716000 + int(abs(cx)) + int(abs(cy)))
    build_sand(cx, cy, rng)
    f = Frame(cx, cy, yaw)
    hut_bar(f, rng, key, -450.0, 0.0, bar_name)
    hammock(f, 750.0, -550.0, dyaw=15.0)
    hammock(f, 850.0, 450.0, dyaw=-12.0)
    firepit(f, key, -250.0, 800.0)
    daybed(f, -1250.0, -550.0, dyaw=90.0)
    umbrella(f, -1250.0, -150.0)
    side_table(f, -1250.0, 150.0)
    string_lights(f, [(450.0, -650.0), (1150.0, -650.0), (1150.0, 650.0),
                      (450.0, 650.0)])
    for (px, py) in ((1350.0, -100.0), (-100.0, -850.0), (300.0, 850.0)):
        palm(f, rng, px, py)
    planter(f, rng, -700.0, 850.0)
    shrub(f, rng, 950.0, 550.0)
    shrub(f, rng, -1300.0, 500.0)
    lantern(f, 200.0, -700.0)
    lantern(f, -900.0, 700.0)
    for px in (-950.0, -550.0):
        f.box("welcome_post", BLACK, px, px + 14.0, 790.0, 806.0, SAND_TOP,
              SAND_TOP + 160.0)
    f.box("welcome_panel", BLACK, -960.0, -530.0, 785.0, 811.0, SAND_TOP + 160.0,
          SAND_TOP + 215.0)
    f.box("welcome_cap", BRASS, -964.0, -526.0, 781.0, 815.0, SAND_TOP + 215.0,
          SAND_TOP + 221.0)
    nx, ny = f.pt(-745.0, 816.0)
    text("welcome_%s" % key, islet_name, nx, ny, SAND_TOP + 187.0, yaw + 90.0, 30.0)
    bump("signs")
    light("welcome_%s" % key, *f.pt(-745.0, 800.0), SAND_TOP + 235.0, 50.0, 800.0)
    build_dock(f, yaw, "%s I" % islet_name)
    # flower dots round the hut posts
    for (fx, fy, fm) in ((-730.0, -260.0, FLOWER_R), (-170.0, 260.0, FLOWER_G),
                         (-730.0, 260.0, FLOWER_G), (-170.0, -260.0, FLOWER_R)):
        f.ell("hut_flower", fm, fx, fy, SAND_TOP + 7.0, 9.0, 9.0, 7.0)
    bump("flowers", 4)
    # claim the islet, dock and boat water so later islets keep clear
    zb = seabed_at(cx, cy)
    CLEAR.claim(*(island_rect(cx, cy) + (zb - 200.0, SAND_TOP + 900.0)))
    CLEAR.claim(*(dock_rect(cx, cy, yaw) + (WATER_Z - 200.0, SAND_TOP + 700.0)))
    bump("islets")
    log("built %s at (%.0f, %.0f)" % (islet_name, cx, cy))
    return True


# ------------------------------------------------------------------ spawn
def spawn_texts():
    mat = None
    if unreal.EditorAssetLibrary.does_asset_exist(TEXT_MAT):
        mat = unreal.load_asset(TEXT_MAT)
    else:
        log("text material %s missing: signs use the default text material" % TEXT_MAT)
    for (label, txt, x, y, z, yaw, size) in TEXTS:
        a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(float(x), float(y), float(z)),
                                       unreal.Rotator(roll=0.0, pitch=0.0, yaw=float(yaw)))
        a.set_actor_label(P + label)
        a.set_folder_path(FOLDER + "/Signs")
        c = a.text_render
        try:
            c.set_editor_property("text", txt)
        except Exception:  # noqa: BLE001
            c.set_text(txt)
        c.set_editor_property("world_size", float(size))
        c.set_editor_property("text_render_color", unreal.Color(r=255, g=236, b=205, a=255))
        try:
            c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
            c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
        except Exception as ex:  # noqa: BLE001
            log("text %s: alignment not set (%s)" % (label, ex))
        if mat is not None:
            c.set_editor_property("text_material", mat)
        try:
            c.set_editor_property("cast_shadow", False)
        except Exception:  # noqa: BLE001
            pass
    log("signs: %d lit invented-name text signs" % len(TEXTS))


def spawn_lights():
    for (label, x, y, z, inten, radius, rgb) in LIGHTS:
        lamp = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(float(x), float(y), float(z)))
        lamp.set_actor_label(P + label)
        lamp.set_folder_path(FOLDER + "/Lights")
        c = lamp.point_light_component
        try:
            c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
        except Exception:  # noqa: BLE001
            pass
        c.set_editor_property("intensity", float(inten))
        c.set_editor_property("attenuation_radius", float(radius))
        c.set_editor_property("light_color",
                              unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
        c.set_editor_property("cast_shadows", False)
    log("lights: %d warm point lights (no shadows)" % len(LIGHTS))


# ------------------------------------------------------------------ run
def find_water_spots(count):
    """Up to `count` open-water spots from CANDIDATES, each 4 km clear of the others."""
    found = []
    for (cx, cy) in CANDIDATES:
        if len(found) >= count:
            break
        if any(math.hypot(cx - fx, cy - fy) < 4000.0 for (fx, fy) in found):
            continue
        zb = raw_seabed(cx, cy)
        if zb is None:
            continue  # nothing traced: stay on the traced sea only
        if zb > WATER_Z - 150.0:
            continue  # land or shallow: not open water
        found.append((cx, cy))
    return found


def run():
    global WORLD, WATER_IGNORE, CLEAR
    for path in (SAND, ROCK, STONE, STONE_DK, CONCRETE, WHITE,
                 SOIL, BLACK, STEEL, BRONZE, BRASS, GLASS, BULB, BULB_A, GLOW,
                 FLAME, THATCH, THATCH_DK, BAMBOO, CUSHION, FABRIC, HULL_W, HULL_N,
                 HULL_GLASS, HULL_DARK, HULL_STEEL, FLOWER_R, FLOWER_G, PALM,
                 SHRUB):
        mat = unreal.load_asset(path)
        if mat is None:
            raise RuntimeError("missing reused asset: %s" % path)
        M[path] = mat
    log("reused %d existing meshes/materials, no new assets made" % len(M))
    WORLD = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    WATER_IGNORE = [a for a in eas.get_all_level_actors() if "water" in a.get_actor_label().lower()]
    CLEAR = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    removed = 0
    for a in list(eas.get_all_level_actors()):
        if a.get_actor_label().startswith(P):
            eas.destroy_actor(a)
            removed += 1
    log("removed %d old %s* actors (only %s* actors are ever destroyed; nothing is hidden)" % (removed, P, P))
    spots = find_water_spots(len(PLANS))
    log("open-water probe: %d candidate(s) traced, %d clear spot(s) off the resort sea side" % (len(CANDIDATES), len(spots)))
    built = []
    for plan, (cx, cy) in zip(PLANS, spots):
        key = plan[0]
        ok, why = check_spot(cx, cy, plan[3])
        if not ok:
            log("skip %s at (%.0f, %.0f): %s" % (key, cx, cy, why))
            bump("islets_skipped")
            continue
        log("islet %s at (%.0f, %.0f): %s" % (key, cx, cy, why))
        if build_islet(plan, cx, cy):
            built.append(plan[1])
    if len(built) < 2:
        log("ERROR: only %d islet(s) built (%s); job 716 asks for small islets (two or three)" % (len(built), ", ".join(built) or "none"))
    B.flush()
    spawn_texts()
    spawn_lights()
    log("islets built (%d): %s" % (len(built), ", ".join(built) or "none"))
    log("counts: %s" % dict(sorted(CNT.items())))
    log("nothing hidden; nothing removed except %s* actors from the previous run" % P)


try:
    run()
except Exception:  # noqa: BLE001
    log("FAILED:\n" + traceback.format_exc()[-2500:])
try:
    unreal.log("PTKHX " + " | ".join(L))
except Exception:  # noqa: BLE001
    pass
try:
    with open(LOG, "w", encoding="utf-8") as _f:
        _f.write("\n".join(L) + "\n")
except Exception:  # noqa: BLE001
    pass
